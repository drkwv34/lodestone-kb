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

Filled after the pull request head is green.

## Merge

Filled after the local `--no-ff` merge.
