# Proposal

## Why

FR-051 already names global `--json`, `--offline`, `--project`, and `--db`,
but `@app.callback()` only exposes `--version`. `lodestone --json search ...`
exits 2. `--db` does not exist, so callers cannot override
`workspace.db_path` from the command line.

## What Changes

- Add root-level `--json`, `--offline`, `--project`, and `--db` on the Typer
  callback, stored in `ctx.obj`.
- Subcommands inherit those values. A local option still works and wins when
  given. The same flags are accepted after the subcommand.
- `--db` overrides `workspace.db_path` after config load.
- Update README and add `docs/cli.md`. ADR 0012.

## Capabilities

### New Capabilities

<!-- none -->

### Modified Capabilities

- `rerank-sdk-cli`: FR-051 global CLI flags (`--json`, `--offline`,
  `--project`, `--db`) on the root callback, inherited by subcommands.

## Impact

`lodestone.cli` callback and command option wiring, `cli_support`
inheritance helpers, help snapshots if `--db` is added to `search`, README
and `docs/cli.md`. No schema migration. No coverage or CI gate changes.
No change to search ranking or ask evidence rules.
