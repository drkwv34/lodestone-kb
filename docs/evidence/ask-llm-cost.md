# Ask LLM cost log

Branch: `cursor/fix-ask-llm-cost-log-345a`.
OpenSpec change: `log-ask-llm-cost`.
Base: `8926998450ce231c9d113a0fea8f2a2b28eed8e2`.

`ask` writes planner and synthesis chat calls to `llm_log`, including
`--provider fake`. `lodestone cost` sums those rows. MCP keeps a read-only
database and does not insert.

## OpenSpec (on the PR head, before archive)

```text
$ openspec --version
2.3.0

$ openspec validate log-ask-llm-cost --strict
Change 'log-ask-llm-cost' is valid
```

## Tests on base (must fail)

On `8926998`, `ask --provider fake` returns `cost.in_tokens > 0` but inserts
no `llm_log` rows. `lodestone cost` reports `total.calls == 0`.

```text
$ python3 -m pytest -q tests/e2e/test_cli_cost.py::test_ask_fake_records_llm_log_and_cost --no-cov -vv
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- /usr/bin/python3
cachedir: .pytest_cache
hypothesis profile 'default'
rootdir: /agent/repos/lodestone-kb
configfile: pyproject.toml
plugins: cov-7.1.0, hypothesis-6.170.28, anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 1 item

tests/e2e/test_cli_cost.py::test_ask_fake_records_llm_log_and_cost FAILED [100%]

=================================== FAILURES ===================================
____________________ test_ask_fake_records_llm_log_and_cost ____________________

    def test_ask_fake_records_llm_log_and_cost(tmp_path: Path) -> None:
        ...
        summary = json.loads(cost.stdout)
>       assert summary["total"]["calls"] >= 1
E       assert 0 >= 1

tests/e2e/test_cli_cost.py:32: AssertionError
=========================== short test summary info ============================
FAILED tests/e2e/test_cli_cost.py::test_ask_fake_records_llm_log_and_cost
============================== 1 failed in 1.25s ===============================
```

Manual CLI on base: `COUNT(*) FROM llm_log` is 0 after `ask --provider fake`.

## Tests after the fix

```text
$ python3 -m pytest -q tests/e2e/test_cli_cost.py::test_ask_fake_records_llm_log_and_cost tests/unit/test_ask.py --no-cov -vv
tests/e2e/test_cli_cost.py::test_ask_fake_records_llm_log_and_cost PASSED
tests/unit/test_ask.py::test_fr_054_planner_fallback_on_malformed_plan PASSED
tests/unit/test_ask.py::test_fr_053_citations_only_retrieved_ids PASSED
tests/unit/test_ask.py::test_fr_053_empty_evidence_refuses PASSED
tests/unit/test_ask.py::test_fr_053_sdk_ask_with_fake_provider PASSED
tests/unit/test_ask.py::test_fr_026_ask_writable_logs_llm_and_readonly_skips PASSED
tests/unit/test_ask.py::test_fr_055_adversarial_sufficiency_terminates PASSED
7 passed in 1.06s
```

Full default pytest: 271 passed, coverage 91.78% (>= 85%).
`openspec validate log-ask-llm-cost --strict`: Change is valid.

CLI after the fix: `ask --provider fake` then `cost` reports `total.calls` 2
(`planner` + `synthesis`) and `SELECT COUNT(*) FROM llm_log` is 2.

## PR head CI

- PR: https://github.com/drkwv34/lodestone-kb/pull/26
- Head SHA: `37351539ed8a96ee6c88bfa4116b187606f29e51`
- Run: https://github.com/drkwv34/lodestone-kb/actions/runs/47460183800
- Conclusion: success (10/10 jobs, including `test (macos-latest, 3.12)`)
- Earlier implementation SHA `ca903d22e03cee35d7fce7afb1e4ded8d0044c56` was also
  success: https://github.com/drkwv34/lodestone-kb/actions/runs/47459809279

## Merge

```text
$ git merge --no-ff cursor/fix-ask-llm-cost-log-345a -m "Merge pull request #26 from drkwv34/cursor/fix-ask-llm-cost-log-345a"
Merge made by the 'ort' strategy.
```

Merge commit: `984b6f236c8a533d084a1d3e0fc67d6cf9b32d70`
Author and committer: Christian Agila `<87576768+drkwv34@users.noreply.github.com>`
Message is exactly one line: `Merge pull request #26 from drkwv34/cursor/fix-ask-llm-cost-log-345a`

## Archive (on main)

```text
$ openspec archive log-ask-llm-cost --yes
Task status: ✓ Complete

Specs to update:
  mcp-ask: update
  providers-distillation: update
Applying changes to openspec/specs/mcp-ask/spec.md:
  + 1 added
  ~ 1 modified
Applying changes to openspec/specs/providers-distillation/spec.md:
  ~ 1 modified
Totals: + 1, ~ 2, - 0, → 0
Specs updated successfully.
Change 'log-ask-llm-cost' archived as '2026-12-05-log-ask-llm-cost'.
```

Archive commit: `b97043a20d72a75356124a41ea91903581012cf5`

Main post-archive CI: https://github.com/drkwv34/lodestone-kb/actions/runs/47460655647
Conclusion: success (10/10 jobs, including `test (macos-latest, 3.12)`; none cancelled).

`$ openspec validate --all --strict` on main: 16 passed, 0 failed.
