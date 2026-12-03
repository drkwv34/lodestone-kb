# Config and output polish

Branch: `fix/config-and-output-polish`.
OpenSpec change: `polish-config-and-output`.
Base: `854e4e84b5d3e5f981df14beeff1ba99db02b393` (main, CI green).

Source mutations keep TOML comments and unrelated tables. Log scrubbing
leaves chunk-size keys visible. The notes plugin stores `file://` URIs.
Bench wall-clock columns sit under Timing (non-deterministic). Search
snippets stay unbracketed; JSON carries highlight offsets.

## OpenSpec (on the PR head, before archive)

```text
$ openspec --version
2.3.0

$ openspec validate polish-config-and-output --strict
Change 'polish-config-and-output' is valid
```

## Tests on base (must fail)

On `854e4e84`, `registry_text` re-emits the whole file, `target_tokens` is
redacted, notes metadata has no URI, bench goldens include `p50_ms` /
`index_s`, and FTS snippets wrap terms in `[brackets]`.

```text
$ python3 -m pytest -q \
  tests/unit/test_config_io.py::test_source_add_preserves_comments_and_tables \
  tests/unit/test_redaction.py::test_chunk_sizes_not_redacted \
  tests/integration/test_plugin_demo.py::test_notes_uri_populated \
  tests/unit/test_bench_report.py::test_deterministic_body_identical_across_runs \
  tests/unit/test_snippet_highlight.py::test_plain_snippet_has_no_brackets \
  --no-cov
FFFFF                                                                    [100%]
=================================== FAILURES ===================================
________________ test_source_add_preserves_comments_and_tables _________________
E       assert '# keep this comment' in '# SPDX-License-Identifier: Apache-2.0\n"schema_version" = 1\n"workspace" = { ...
FAILED tests/unit/test_config_io.py::test_source_add_preserves_comments_and_tables
________________________ test_chunk_sizes_not_redacted _________________________
E       AssertionError: assert '[REDACTED]' == 400
FAILED tests/unit/test_redaction.py::test_chunk_sizes_not_redacted
___________________________ test_notes_uri_populated ___________________________
E       assert False
E        +  where False = ''.startswith('file://')
FAILED tests/integration/test_plugin_demo.py::test_notes_uri_populated
________________ test_deterministic_body_identical_across_runs _________________
E       AssertionError: assert '## Timing (non-deterministic)' in '# Lodestone bench report\n...
FAILED tests/unit/test_bench_report.py::test_deterministic_body_identical_across_runs
______________________ test_plain_snippet_has_no_brackets ______________________
E       AssertionError: assert '[ERR_MANIFEST_TIMEOUT]' not in '[ERR_MANIFEST_TIMEOUT] occurs when restoring a checkpoint.'
FAILED tests/unit/test_snippet_highlight.py::test_plain_snippet_has_no_brackets
5 failed in 0.67s
```

## Tests after the fix

```text
$ python3 -m pytest -q \
  tests/unit/test_config_io.py::test_source_add_preserves_comments_and_tables \
  tests/unit/test_redaction.py::test_chunk_sizes_not_redacted \
  tests/integration/test_plugin_demo.py::test_notes_uri_populated \
  tests/unit/test_bench_report.py::test_deterministic_body_identical_across_runs \
  tests/unit/test_snippet_highlight.py::test_plain_snippet_has_no_brackets \
  tests/unit/test_report.py::test_fr_076_report_golden_stable \
  --no-cov
......                                                                   [100%]
6 passed in 0.31s

$ python3 -m pytest -q --cov=src/lodestone --cov-report=term-missing --cov-fail-under=85
263 passed, 6 deselected in 50.91s
Required test coverage of 85% reached. Total coverage: 91.65%
```

## Local gates

```text
$ ruff check .
All checks passed!

$ ruff format --check .
372 files already formatted

$ mypy --strict src
Success: no issues found in 93 source files

$ lint-imports --config importlinter.ini
Contracts: 2 kept, 0 broken.

$ python3 scripts/check_modules.py
Module gate: 183 Python files <= 500 lines, all SPDX headers present

$ python3 scripts/check_links.py
Link check: 9 pages, internal targets exist

$ openspec validate polish-config-and-output --strict
Change 'polish-config-and-output' is valid
```

tomlkit 0.15.3 is MIT. CI `pip-licenses --fail-on='GPL;AGPL'` runs in a clean
venv; this machine's user site has unrelated LGPL packages that are not
project dependencies.
