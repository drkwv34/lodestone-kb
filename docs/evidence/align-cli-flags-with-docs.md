# Align CLI flags with docs

Branch: `fix/cli-flag-placement`.
OpenSpec change: `align-cli-flags-with-docs`.
PR: https://github.com/drkwv34/lodestone-kb/pull/28
Base: `76954f9cb47a7bee06bcc003536106e17c9a3f83` (main).

`examples/slack_export_to_jsonl.py` accepts `-o` as an alias of `--out`.
Root `--json`, `--offline`, `--project`, and `--db` are accepted after every
subcommand through `InheritingTyper` / `attach_root_flags`.

PR-head SHA: `a576fc78201416275845d5b3ecbdc9f3938be85a`.
PR CI: https://github.com/drkwv34/lodestone-kb/actions/runs/47592768599 (success, all 10 jobs).
Merge: `5f0bf69393734e1883a8e9a7d9b784b5fe1b48a3`.

## OpenSpec (on the PR head, before archive)

```text
$ openspec --version
2.3.0

$ openspec validate align-cli-flags-with-docs --strict
Change 'align-cli-flags-with-docs' is valid
```

## OpenSpec (on main, after archive)

```text
$ openspec archive align-cli-flags-with-docs --yes --skip-specs
Task status: ✓ Complete
Skipping spec updates (--skip-specs flag provided).
Change 'align-cli-flags-with-docs' archived as '2026-12-05-align-cli-flags-with-docs'.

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

## Tests on base (must fail)

On `76954f9`, the Slack example rejects `-o`, and commands that do not
redeclare root flags reject them after the subcommand.

```text
$ python3 -m pytest -q --no-cov -vv \
  tests/e2e/test_slack_export_example.py::test_short_out_flag_writes_jsonl \
  tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[offline-who-knows] \
  tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[offline-recent] \
  tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[offline-cost] \
  tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[json-stats]
============================= test session starts ==============================
collecting ... collected 5 items

tests/e2e/test_slack_export_example.py::test_short_out_flag_writes_jsonl FAILED
tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[offline-who-knows] FAILED
tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[offline-recent] FAILED
tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[offline-cost] FAILED
tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[json-stats] FAILED

E       AssertionError: usage: slack_export_to_jsonl.py [-h] [--out OUT] export_dir
E         slack_export_to_jsonl.py: error: unrecognized arguments: -o ...
E       AssertionError: No such option: --offline   (who-knows, recent, cost)
E       AssertionError: No such option: --json      (stats)
============================== 5 failed in 3.99s ===============================
```

## Tests after the fix

```text
$ python3 -m pytest -q --no-cov -vv \
  tests/e2e/test_slack_export_example.py::test_short_out_flag_writes_jsonl \
  tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[offline-who-knows] \
  tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[offline-recent] \
  tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[offline-cost] \
  tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[json-stats]
============================= test session starts ==============================
collecting ... collected 5 items

tests/e2e/test_slack_export_example.py::test_short_out_flag_writes_jsonl PASSED
tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[offline-who-knows] PASSED
tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[offline-recent] PASSED
tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[offline-cost] PASSED
tests/e2e/test_cli_root_flags_position.py::test_fr_051_root_flags_after_subcommand[json-stats] PASSED

============================== 5 passed in 3.18s ===============================
```

Full suite: 340 passed, 6 deselected, coverage 91.85%.

## Manual CLI cases

```text
$ python3 examples/slack_export_to_jsonl.py tests/fixtures/slack_export -o threads.jsonl
exit:0

$ lodestone who-knows ERR_MANIFEST_TIMEOUT --offline --json
{"people": []}
exit:0

$ lodestone --offline --json who-knows ERR_MANIFEST_TIMEOUT
{"people": []}
exit:0

$ lodestone recent --offline --limit 1
1. wiki/nested/keep.txt [doc] 2026-12-05T01:55:40.351563+00:00
exit:0

$ lodestone --offline recent --limit 1
1. wiki/nested/keep.txt [doc] 2026-12-05T01:55:40.351563+00:00
exit:0

$ lodestone cost --offline
{
  "operations": [],
  "total": {
    "calls": 0,
    "in_tokens": 0,
    "out_tokens": 0,
    "ok": 0,
    "latency_ms": 0,
    "usd": 0.0
  },
  "prices": {
    "input": 0.0,
    "output": 0.0,
    "as_of": null
  }
}
exit:0

$ lodestone --offline cost
{
  "operations": [],
  "total": {
    "calls": 0,
    "in_tokens": 0,
    "out_tokens": 0,
    "ok": 0,
    "latency_ms": 0,
    "usd": 0.0
  },
  "prices": {
    "input": 0.0,
    "output": 0.0,
    "as_of": null
  }
}
exit:0

$ lodestone stats --json
{
  "records": 4,
  "sources": 1,
  "schema_version": 5,
  "query_log": 4,
  "store_queries": false
}
exit:0

$ lodestone --json stats
{
  "records": 4,
  "sources": 1,
  "schema_version": 5,
  "query_log": 4,
  "store_queries": false
}
exit:0
```

## Local gates

```text
$ ruff check .
All checks passed!
$ ruff format --check .
411 files already formatted
$ mypy --strict src
Success: no issues found in 96 source files
$ lint-imports --config importlinter.ini
Contracts: 2 kept, 0 broken.
$ python3 scripts/check_modules.py
Module gate: 193 Python files <= 500 lines, all SPDX headers present
$ python3 -m pytest -q --cov=src/lodestone --cov-report=term-missing --cov-fail-under=85
340 passed, 6 deselected in 87.98s
TOTAL 6429 524 92%
Required test coverage of 85% reached. Total coverage: 91.85%
```
