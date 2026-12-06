# Proposal

## Why

Documented CLI surfaces do not match the shipped parsers. `docs/connectors.md`
shows `python examples/slack_export_to_jsonl.py ... -o threads.jsonl`, but the
script only accepts `--out`. Root `--json`, `--offline`, `--project`, and
`--db` work before a subcommand, yet commands that do not redeclare them
(including `who-knows`, `recent`, `cost`, and `stats`) reject the same flags
after the subcommand.

## What Changes

- Accept short alias `-o` for `--out` on `examples/slack_export_to_jsonl.py`;
  keep `--out`. `--help` and `docs/connectors.md` stay aligned.
- Accept root `--json`, `--offline`, `--project`, and `--db` after every
  subcommand through one shared options decorator that writes into the root
  context. Do not patch each command by hand.
- A value given after the subcommand has the same effect as the same value
  given before it. Do not change search/sync/ask `--offline` behaviour or
  precedence when a flag is given in both positions.
- Document combinations that a command ignores (accepted, no extra effect)
  in README and `docs/cli.md`.
- Add e2e coverage that must fail on unfixed code: Slack `-o` JSONL write,
  and every `lodestone --help` subcommand × the four root flags.

## Capabilities

### New Capabilities

<!-- none -->

### Modified Capabilities

- `rerank-sdk-cli`: FR-051 root flags SHALL be accepted after every
  subcommand listed by `lodestone --help`, via shared inheritance, with
  equivalent effect to the before-subcommand form.
- `docs-packaging`: the Slack export example SHALL accept `-o` as an alias
  of `--out`, matching `docs/connectors.md` and `--help`.

## Impact

`examples/slack_export_to_jsonl.py`, `lodestone.cli_flags` (shared root
options decorator), Typer app construction in `lodestone.cli` and
`lodestone.bench.cli`, README / `docs/cli.md` / `docs/connectors.md`, help
snapshots if injected options appear in `--help`, tests
`tests/e2e/test_slack_export_example.py` and
`tests/e2e/test_cli_root_flags_position.py`. No schema migration. No
coverage or CI gate changes. No change to search ranking or ask evidence.
