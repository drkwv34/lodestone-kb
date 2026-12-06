# Spec Delta

## MODIFIED Requirements

### Requirement: FR-051 CLI polish
The system SHALL implement "FR-051" for non-bench, non-MCP, non-ask commands: `search`, `grep`, `get`, `who-knows`, `recent`, and `stats` have consistent help and human/`--json` output; exit 0 on success, 1 runtime, 2 usage/config, 3 provider error. The root callback SHALL accept `--json`, `--offline`, `--project`, and `--db`, stored for subcommands. A local option SHALL win when given. `--db` SHALL override `workspace.db_path`. The flags SHALL also be accepted after the subcommand.

#### Scenario: Help snapshots
- **WHEN** each of those commands is invoked with `--help`
- **THEN** the help text matches the stored snapshot

#### Scenario: Commands succeed in a workspace
- **WHEN** a fixture workspace is synced offline
- **THEN** `search`, `grep`, `get`, `who-knows`, `recent`, and `stats` exit 0

#### Scenario: Root flags before search
- **WHEN** `lodestone --json search QUERY`, `lodestone --offline search QUERY`,
  `lodestone --db PATH search QUERY`, or `lodestone --project NAME search QUERY`
  runs in a synced workspace
- **THEN** each invocation exits 0

#### Scenario: Root flags after every subcommand
- **WHEN** each subcommand listed by `lodestone --help` runs in a synced
  workspace with `--json`, `--offline`, `--project NAME`, or `--db PATH`
  after the subcommand, using a fixture invocation that exits
- **THEN** each invocation exits 0 and stdout plus stderr match the same
  flag given before the subcommand
