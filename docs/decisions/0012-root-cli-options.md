# 0012. Root CLI flags inherited by subcommands

## Status

Accepted.

## Context

FR-051 lists global `--json`, `--offline`, `--project`, and `--db`, but the
Typer callback only exposed `--version`. `lodestone --json search ...` exited
2. `--db` did not exist, so `workspace.db_path` could not be overridden from
the command line.

## Decision

The root callback stores `--json`, `--offline`, `--project`, and `--db` in
`ctx.obj`. Subcommands inherit those values unless the same option appears on
the subcommand argv (`ParameterSource.COMMANDLINE`), in which case the local
value wins. Per-command flags stay so options remain valid after the
subcommand name. `--db` is applied after config load and replaces
`workspace.db_path`.

## Consequences

- `lodestone --json|--offline|--project NAME|--db PATH search QUERY` exits 0
  in a synced workspace.
- `lodestone search --json QUERY` is unchanged.
- Help snapshots list `--db` on commands that open the database.
