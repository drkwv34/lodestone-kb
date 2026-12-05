# Tasks

## 1. Ask llm_log writes

- [x] 1.1 Bind `chat.log` in `run_ask` so each complete() inserts an `llm_log` row via `storage.costs.log_call` (planner, synthesis, sufficiency), skip the insert when the connection is read-only, and set `AskCost.usd` from the configured price table; verify a unit test that a FakeLLM synthesis on a writable connection yields `COUNT(*) FROM llm_log > 0` and that `open_readonly` does not raise.
- [x] 1.2 Open a writable database in `Lodestone.ask` when `readonly` is false, commit after the pipeline, keep `open_readonly` when `readonly` is true; verify CLI `ask --provider fake` then `cost` shows `total.calls >= 1` and `in_tokens > 0`.

## 2. Regression test and docs

- [x] 2.1 Add `tests/e2e/test_cli_cost.py::test_ask_fake_records_llm_log_and_cost` that inits a workspace, syncs, runs `lodestone ask --provider fake --json`, asserts `cost` JSON `calls >= 1` and `in_tokens > 0`, and `SELECT COUNT(*) FROM llm_log > 0`; verify the test fails on unfixed code and passes after 1.1–1.2.
- [x] 2.2 Write `docs/evidence/ask-llm-cost.md` with failing-on-base and passing-after output, add a PROGRESS row; verify those files exist.

## 3. Gates

- [x] 3.1 Run `openspec validate log-ask-llm-cost --strict`, `ruff check .`, `ruff format`, `mypy --strict src`, `lint-imports --config importlinter.ini`, `python scripts/check_modules.py`, and `pytest -q --cov=src/lodestone --cov-report=term-missing --cov-fail-under=85`; verify all pass.

## Workflow follow-up

- Archive `log-ask-llm-cost` on main after merge as a direct commit.
- Run `ruff format` after archive before pushing main.
- Confirm main CI is green on the post-archive push.
