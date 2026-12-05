# Tasks

## 1. Config show redaction

- [x] 1.1 Align `config.redact` with `secret_field` so `target_tokens`, `max_tokens`, and `chars_per_token` stay numeric while `api_key_env` stays `[REDACTED]`; audit `cli.py`, `observe.py`, and `config_io.py`; verify `tests/e2e/test_config_show_redaction.py::test_config_show_cli_keeps_chunk_token_fields` fails on unfixed `redact` and passes after.

## 2. Bench run offline flag

- [x] 2.1 Add `--offline` to `bench run`, inherit it from the root callback, and wrap the run in `offline_scope`; verify `tests/e2e/test_cli_bench_flags.py::test_bench_run_accepts_offline_flag` fails with exit 2 on unfixed CLI and passes after.

## 3. Vec mismatch notice

- [x] 3.1 Count embeddings per lane kinds when deciding mismatch vs skip, comparing model/dim to the active (offline hash) embedder; verify `tests/integration/test_offline_vec_notice.py::test_offline_sync_and_search_has_no_vec_mismatch_notice` fails on unfixed search and passes after sync and reindex.

## 4. Docs and gates

- [x] 4.1 Write `docs/evidence/config-bench-vec.md` with failing-on-base and passing-after output for the three tests, add a PROGRESS row; verify the file exists.
- [x] 4.2 Run `openspec validate fix-config-bench-and-vec-notice --strict`, ruff, mypy --strict, import-linter, module-size, and pytest with coverage >= 85%; verify all pass.

## Workflow follow-up

- Archive `fix-config-bench-and-vec-notice` on main after merge as a direct commit.
- Run `ruff format` after archive before pushing main.
- Confirm main CI is green on the post-archive push.
