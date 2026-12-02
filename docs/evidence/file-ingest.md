# File ingest throughput

Branch: `perf/file-ingest`.
OpenSpec change: `speed-up-file-ingest`.
Base: `26767a26237f6f4711df9853c98067faae845687` (main, CI green).

Single-section `.txt` files persist one `doc` record. Lexical writes and
heuristic cards commit in batches of 64 files. Schema 4 marks leftover
duplicate-section parents pending. NFR-002 is asserted at >= 200 records/s.
ADR 0013; decision 0006 updated.

## OpenSpec (on the PR head, before archive)

```text
$ openspec --version
2.2.0

$ openspec validate speed-up-file-ingest --strict
Change 'speed-up-file-ingest' is valid
```

## Tests on base (must fail)

On `26767a26`, a heading-less `.txt` still inserts a child `section`. A
2,000-file corpus writes 4,000 records.

```text
$ python -m pytest -q tests/unit/test_txt_single_section_no_child.py::test_txt_single_section_no_child --tb=short
F
tests/unit/test_txt_single_section_no_child.py:19: in test_txt_single_section_no_child
    assert [(kind, parent_id) for kind, parent_id, _ext in rows] == [("doc", None)]
E   AssertionError: assert [('doc', None...'section', 1)] == [('doc', None)]
E     Left contains one more item: ('section', 1)
FAILED tests/unit/test_txt_single_section_no_child.py::test_txt_single_section_no_child
1 failed in 0.51s

$ python -m pytest -q tests/perf/test_ingest_throughput.py::test_nfr_002_ingest_throughput_ci_smoke --tb=short -s
NFR-002-smoke records_per_s=313.331 processed=2000 records=4000 elapsed_s=6.383 n=2000 machine=Linux 6.12.113+ x86_64 python 3.12.3
F
tests/perf/test_ingest_throughput.py:78: in test_nfr_002_ingest_throughput_ci_smoke
    assert records == SMOKE_N
E   assert 4000 == 2000
FAILED tests/perf/test_ingest_throughput.py::test_nfr_002_ingest_throughput_ci_smoke
1 failed in 6.58s
```

## Tests after the fix

```text
$ python -m pytest -q tests/unit/test_txt_single_section_no_child.py tests/perf/test_ingest_throughput.py::test_nfr_002_ingest_throughput_ci_smoke -s
NFR-002-smoke records_per_s=759.579 processed=2000 records=2000 elapsed_s=2.633 n=2000 machine=Linux 6.12.113+ x86_64 python 3.12.3
...
3 passed in 3.16s

$ python -m pytest -q tests/perf/test_ingest_throughput.py::test_nfr_002_ingest_throughput -m perf -s
NFR-002 records_per_s=215.163 processed=20000 records=20000 elapsed_s=92.953 machine=Linux 6.12.113+ x86_64 python 3.12.3
.
1 passed in 93.67s (0:01:33)
```

Default suite: 258 passed, coverage 91.86%.

## Local gates

```text
$ ruff check .
All checks passed!

$ mypy --strict src
Success: no issues found in 93 source files

$ lint-imports --config importlinter.ini
Contracts: 2 kept, 0 broken.

$ python scripts/check_modules.py
Module gate: 178 Python files <= 500 lines, all SPDX headers present

$ python -m pytest -q --cov=src/lodestone --cov-report=term-missing --cov-fail-under=85
258 passed, 6 deselected in 49.38s
Required test coverage of 85% reached. Total coverage: 91.86%
```

## PR CI

PR [#22](https://github.com/drkwv34/lodestone-kb/pull/22) head
`f3a5af4cbdae5aa623a15b5fbf6565a1a02d7783`.

```text
https://github.com/drkwv34/lodestone-kb/actions/runs/46786014209
conclusion: success (10/10 jobs, including macos-latest 3.12)
```

## Merge

Local `--no-ff` merge as Christian Agila, then pushed `origin/main`.

```text
$ git log -1 --format='%H %an <%ae> | %cn <%ce>'
3b372ce845accaa1a38ce95f3a8c6321107b5548 Christian Agila <87576768+drkwv34@users.noreply.github.com> | Christian Agila <87576768+drkwv34@users.noreply.github.com>

$ git log -1 --format=%B
Merge pull request #22 from drkwv34/perf/file-ingest
```

## Archive (on main)

```text
$ openspec archive speed-up-file-ingest --yes --skip-specs
Task status: ✓ Complete
Skipping spec updates (--skip-specs flag provided).
Change 'speed-up-file-ingest' archived as '2026-12-02-speed-up-file-ingest'.

$ ruff format .
360 files left unchanged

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

Main specs `fusion-search` and `chunkers-sources` received the delta (NFR-002 SHALL
>= 200; single-section skip; existing indexes stay searchable). Archive used
`--skip-specs` after those deltas were applied on main.

## Main CI

Post-archive push `0d5559032830e8b877f1e970dceb3f08e3ccb6da`.

```text
https://github.com/drkwv34/lodestone-kb/actions/runs/46786833562
conclusion: success (10/10 jobs, including macos-latest 3.12)
```
