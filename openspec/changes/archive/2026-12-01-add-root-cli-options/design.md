# Design

## Context

See proposal.md. Typer root callback only has `--version`. `--json`,
`--offline`, and `--project` are repeated on subcommands, so they work after
the command name but `lodestone --json search` is usage error 2. `--db` is
absent. FR-051 already lists the four globals. ADR 0012 records the
inheritance rule. `cli.py` is near the 500-line gate, so flag resolution
lives in `cli_support`.

## Goals / Non-Goals

**Goals:**
- Root `--json` / `--offline` / `--project` / `--db` in `ctx.obj`.
- Subcommand local option wins when `ParameterSource.COMMANDLINE`.
- `--db` replaces `config.workspace.db_path` with a resolved path.
- Document in README and `docs/cli.md`.

**Non-Goals:**
- Changing exit-code mapping, ask evidence, or bench/MCP internals.
- Removing per-command flags (they remain so post-command options work).

## Decisions

1. **Callback stores flags; commands inherit.** `_root` takes `typer.Context`
   and writes `json`, `offline`, `project`, `db` into `ctx.obj`. Each
   workspace command takes `ctx` and calls `inherit_flags` in `cli_support`.
   Alternative: a custom Click group that copies leftover options; rejected
   as harder to type and test.

2. **Local COMMANDLINE wins.** Click `get_parameter_source`. If the
   subcommand saw the flag on argv, use the local value; otherwise use
   `ctx.obj`. Root-only `--db` still applies when the command has no `--db`.
   Search (and other workspace commands) also declare `--db` so it works
   after the subcommand.

3. **`--db` after load_config.** `configuration(path, db=...)` loads TOML
   then sets `workspace.db_path` to the resolved override. Relative `--db`
   is resolved against the process cwd. Alternative: rewrite TOML; rejected.

4. **Keep help snapshots in sync.** Adding `--db` to `search` updates
   `tests/fixtures/help/search.txt`. Other command snapshots change only if
   their signatures gain `--db`.

5. **Docs.** README mentions the four root flags. New `docs/cli.md` lists
   them, inheritance, and `--db`. Link it from README. ADR 0012.

## Risks / Trade-offs

- [`cli.py` over 500 lines] → keep inherit helpers in `cli_support`; add
  `ctx` plus one call per command.
- [Typer treating unknown root flags after a command as errors] → duplicate
  `--db` on commands that open the database.
- [Boolean `--json` default False hiding root True] → ParameterSource check,
  not `local or root`.

## Migration Plan

No SQLite migration. Existing `lodestone search --json` keeps working.
`lodestone --json search` starts working. Rollback is revert.
