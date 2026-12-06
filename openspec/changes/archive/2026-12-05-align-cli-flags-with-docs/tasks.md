# Tasks

## 1. Slack export `-o` alias

- [x] 1.1 Add argparse `"-o", "--out"` on `examples/slack_export_to_jsonl.py` and verify `--help` lists both `-o` and `--out`.
- [x] 1.2 Confirm `docs/connectors.md` documents `-o` and add `tests/e2e/test_slack_export_example.py::test_short_out_flag_writes_jsonl` that runs the script with `-o` and `--out`, expects exit 0, and checks valid JSONL.

## 2. Shared root flags after every subcommand

- [x] 2.1 Add `attach_root_flags` and `InheritingTyper` in `cli_flags.py` so missing `--json`/`--offline`/`--project`/`--db` inherit into the root context, and verify `cli_flags.py` stays at or under 500 lines.
- [x] 2.2 Switch `cli.py` and `bench/cli.py` apps to `InheritingTyper` without per-command option copies, and verify `lodestone who-knows TOKEN --offline --json`, `lodestone recent --offline --limit 1`, `lodestone cost --offline`, and `lodestone stats --json` exit 0.
- [x] 2.3 Document after-subcommand flags, no-op combinations, and `mcp --help` as the non-blocking check in README and `docs/cli.md`; regenerate help snapshots; add `tests/e2e/test_cli_root_flags_position.py` parametrized over every `lodestone --help` subcommand × the four flags with exit 0 and equivalent before/after output.

## 3. Evidence and gates

- [x] 3.1 Record failing-on-base and passing-after output plus the five manual CLI cases in `docs/evidence/align-cli-flags-with-docs.md` and add a `docs/PROGRESS.md` row.
- [x] 3.2 Run `openspec validate align-cli-flags-with-docs --strict`, `ruff check .`, `ruff format`, `mypy --strict src`, `lint-imports --config importlinter.ini`, `python scripts/check_modules.py`, and `pytest -q --cov=src/lodestone --cov-report=term-missing --cov-fail-under=85`; verify all pass.

## Workflow follow-up

- Archive the change on `main` after merge.
- Run `ruff format` after archive before pushing.
- Confirm main CI is green on the post-archive push.
