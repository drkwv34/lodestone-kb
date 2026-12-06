# Design

## Context

See proposal.md. Root `--json` / `--offline` / `--project` / `--db` already
live on the Typer callback and in `ctx.obj`. `inherit_flags` copies them
into a command only when that command declares the option. Click then
rejects undeclared flags after the subcommand (`who-knows --offline`,
`stats --json`, `cost --offline`). `cli.py` is near the 500-line gate. Flag injection lives in
`lodestone.cli_flags` so `bench` can use the same Typer subclass without
importing `cli_support` (which pulls SDK/MCP). The Slack example uses
argparse with `--out` only.

## Goals / Non-Goals

**Goals:**
- One decorator (or Typer subclass that applies it) in `cli_flags.py`
  injects missing root flags on every command, including nested `config`,
  `source`, and `bench` commands, and writes COMMANDLINE values into the
  root `ctx.obj`.
- Existing per-command declarations stay; `inherit_flags` and local-wins
  precedence stay unchanged for search/sync/ask `--offline`.
- argparse `-o` / `--out` on the Slack example.

**Non-Goals:**
- Changing ranking, ask evidence, MCP stdio behaviour, or exit-code mapping.
- Making ignored flags change command output (for example `--json` on
  `stats`/`cost`, which already print JSON).
- Starting the MCP server in the position e2e test.

## Decisions

1. **Shared decorator, not per-command patches.** `attach_root_flags`
   inspects the callable signature and adds any of `json_output`, `offline`,
   `project`, and `db` that are missing, plus `typer.Context` when missing.
   A thin `InheritingTyper` in `lodestone.cli_flags` applies the decorator
   in `command()`. Apps in `cli.py` and `bench/cli.py` use that subclass.
   Alternative: hand-copy
   the four options onto every command; rejected because new commands would
   regress. Alternative: Click `ignore_unknown_options`; rejected because
   `--help` would not list the flags and typos would be swallowed.

2. **Injected COMMANDLINE values merge into `ctx.obj`.** The wrapper, on
   `ParameterSource.COMMANDLINE` for an injected name only, writes the
   value into `ctx.find_root().obj`. Commands that already declare the
   option keep today's `inherit_flags` path. A flag given both before and
   after still prefers the local COMMANDLINE value.

3. **Groups and long-running commands in tests.** `lodestone --help` lists
   `config`, `source`, and `bench` as groups and `mcp` as a stdio server.
   The e2e matrix uses `config show`, `source list`, and `bench synth` with
   a tiny `--out` so those names exit 0. `mcp` is invoked as `mcp --help`
   so the process does not block on stdin. README and `docs/cli.md` state
   this: `mcp` accepts the four flags after the name; they apply if the
   server is started, and `--help` is the non-blocking check.

4. **Documented no-ops.** Commands that do not consume a flag still accept
   it. `--offline` on `who-knows`/`recent`/`cost`/`stats`/`init` does not
   change output. `--json` on `cost`/`stats` (already JSON) and `init` is
   likewise a no-op. Docs list that explicitly.

5. **Slack `-o`.** `parser.add_argument("-o", "--out", ...)`. No other
   argparse flags change.

## Risks / Trade-offs

- [`cli.py` / `cli_support.py` over 500 lines] → keep the decorator in
  `cli_flags.py`; do not inline option blocks in `cli.py`.
- [bench importing `cli_support` breaks import-linter via SDK/MCP] →
  `cli_flags.py` imports only Typer.
- [Duplicate Click options if a command already declares `--json`] → skip
  names present on the original signature.
- [Help snapshots drift] → regenerate fixtures for commands whose `--help`
  gains injected options.
- [`functools.wraps` hiding new parameters from Typer] → set
  `__signature__` and `__annotations__` on the wrapper; verify with
  `who-knows --help` listing `--offline`.

## Migration Plan

No SQLite migration. `lodestone search --json QUERY` and
`lodestone --json search QUERY` stay valid. Rollback is revert.

## Open Questions

None.
