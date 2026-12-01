# Tasks

## 1. Root flags

- [x] 1.1 Add `--json`, `--offline`, `--project`, and `--db` to `@app.callback()`, store them in `ctx.obj`, and resolve inheritance (local COMMANDLINE wins) plus `--db` override of `workspace.db_path` in `cli_support`; verify `lodestone --help` lists the four flags.
- [x] 1.2 Wire `ctx` into workspace subcommands so they inherit root flags and still accept the options after the subcommand; verify `tests/e2e/test_cli_global_flags.py` parametrized `lodestone --json search ...`, `--offline`, `--db <path>`, `--project` all exit 0.

## 2. Docs and gates

- [x] 2.1 Document the four root flags, inheritance, and `--db` in README and `docs/cli.md`, and record the decision in `docs/decisions/0012-root-cli-options.md`; verify ADR number is 0012 and `docs/cli.md` is linked.
- [x] 2.2 Run `openspec validate add-root-cli-options --strict`, ruff, mypy --strict, import-linter, module-size gate, and pytest with coverage >= 85%.

## Workflow follow-up

- Archive the change on main after merge as a direct commit.
- Do not archive from the feature branch.
