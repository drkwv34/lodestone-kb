# File ingest batching

Branch: `perf/ingest-batch-throughput`.
OpenSpec change: `optimize-file-ingest-batching`.
Base: `2c8090325a536cf7862941cd8e96df107486bb23` (main, CI green).

File ingest commits 256 files per transaction. New single-section documents
use `executemany` for records and FTS, aggregate `term_stats` in memory, and
apply one document-frequency upsert. Card-only updates no longer rebuild raw
FTS. The tokenizer reuses one in-memory FTS5 connection. NFR-002 stays at
>= 200 records/s. Schema 5. ADR 0013 updated; decision 0006 measurement
updated.

## OpenSpec (on the PR head, before archive)

```text
$ openspec --version
2.3.0

$ openspec validate optimize-file-ingest-batching --strict
Change 'optimize-file-ingest-batching' is valid
```

## Profile on base (2,000 files)

```text
BASELINE_SMOKE processed=2000 elapsed=7.050s rate=283.669 rec/s
ncalls  tottime  cumtime  filename
44078   4.119    4.119    {method 'execute' of 'sqlite3.Connection' objects}
4000    0.059    2.036    lodestone/tokenize.py:9(tokenize)
2000    0.021    2.258    lodestone/distill/heuristic.py:92(heuristic_card)
2000    0.023    1.365    lodestone/ingest/pipeline.py:66(upsert)
```

## Tests on base (must fail)

On `2c809032`, 20,000 one-line `.txt` files ingest below 200 records/s.

```text
$ python -m pytest -m perf tests/perf/test_ingest_throughput.py::test_nfr_002_ingest_throughput -s --tb=short
NFR-002 records_per_s=117.417 processed=20000 records=20000 elapsed_s=170.333 machine=Linux 6.12.115+ x86_64 python 3.12.3
F
tests/perf/test_ingest_throughput.py:68: in test_nfr_002_ingest_throughput
    assert rate >= NFR_002_MIN_RECORDS_PER_S
E   assert 117.4169693798789 >= 200.0
FAILED tests/perf/test_ingest_throughput.py::test_nfr_002_ingest_throughput
1 failed in 171.97s (0:02:51)
```

## Profile after (2,000 files)

```text
AFTER_SMOKE processed=2000 elapsed=1.128s rate=1772.337 rec/s
ncalls  tottime  cumtime  filename
12136   0.121    0.121    {method 'execute' of 'sqlite3.Connection' objects}
64      0.080    0.080    {method 'executemany' of 'sqlite3.Connection' objects}
4000    0.026    0.143    lodestone/tokenize.py:24(tokenize)
```

cProfile adds overhead versus the unmarked smoke below.

## Tests after the fix

```text
$ python -m pytest tests/perf/test_ingest_throughput.py::test_nfr_002_ingest_throughput_ci_smoke -s
NFR-002-smoke records_per_s=3232.460 processed=2000 records=2000 elapsed_s=0.619 n=2000 machine=Linux 6.12.115+ x86_64 python 3.12.3
.
1 passed in 0.79s

$ python -m pytest -m perf tests/perf/test_ingest_throughput.py -s
NFR-002 records_per_s=3029.522 processed=20000 records=20000 elapsed_s=6.602 machine=Linux 6.12.115+ x86_64 python 3.12.3
.
1 passed, 1 deselected in 7.29s
```

Default suite: 269 passed, coverage 91.76%.

## Local gates

```text
$ ruff check .
All checks passed!

$ ruff format --check .
386 files already formatted

$ mypy --strict src
Success: no issues found in 95 source files

$ lint-imports --config importlinter.ini
Contracts: 2 kept, 0 broken.

$ python scripts/check_modules.py
Module gate: 186 Python files <= 500 lines, all SPDX headers present

$ python -m pytest -q --cov=src/lodestone --cov-report=term-missing --cov-fail-under=85
269 passed, 6 deselected in 54.90s
Required test coverage of 85% reached. Total coverage: 91.76%

$ openspec validate optimize-file-ingest-batching --strict
Change 'optimize-file-ingest-batching' is valid
```

PR [#25](https://github.com/drkwv34/lodestone-kb/pull/25) head `55af470`. CI:
https://github.com/drkwv34/lodestone-kb/actions/runs/47242624241 — success, all 10 jobs
(lint-type, test 3.11/3.12/3.13, macOS 3.12, Windows smoke, openspec, licenses, build, docker).

Merged locally with `--no-ff` as Christian at `f3b0f55079a7477d6262c8ddc8e2d578521a3ba2`.
Message: `Merge pull request #25 from drkwv34/perf/ingest-batch-throughput`.

## OpenSpec (on main after archive)

```text
$ TZ=America/Guayaquil openspec archive optimize-file-ingest-batching --yes --skip-specs
Task status: ✓ Complete
Skipping spec updates (--skip-specs flag provided).
Change 'optimize-file-ingest-batching' archived as '2026-12-03-optimize-file-ingest-batching'.

$ openspec validate --all --strict
✓ spec/beir-adapter
✓ spec/bench-agentic-advise
✓ spec/bench-formats-synth
✓ spec/chunkers-sources
✓ spec/docs-packaging
✓ spec/fusion-search
✓ spec/hardening
✓ spec/lexical-search
✓ spec/mcp-ask
✓ spec/mcp-container
✓ spec/providers-distillation
✓ spec/repository-gates
✓ spec/rerank-sdk-cli
✓ spec/threads-bursts
✓ spec/vector-lanes
✓ spec/workspace-foundation
Totals: 16 passed, 0 failed (16 items)
```

Main post-archive push `46329fb`. CI:
https://github.com/drkwv34/lodestone-kb/actions/runs/47244730119 — success, all 10 jobs
including macOS. No cancelled jobs.

