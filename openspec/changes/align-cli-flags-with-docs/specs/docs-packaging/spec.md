# Spec Delta

## ADDED Requirements

### Requirement: Slack export helper accepts -o
The Slack export example SHALL accept `-o` as an alias of `--out`. Both forms SHALL write the same JSONL. `--help` SHALL list `-o`. `docs/connectors.md` SHALL document `-o`.

#### Scenario: Short out flag writes JSONL
- **WHEN** `examples/slack_export_to_jsonl.py` runs on the Slack export fixture with `-o PATH` and again with `--out PATH`
- **THEN** both exit 0 and each path contains valid FR-011 JSONL

#### Scenario: Help lists the short alias
- **WHEN** the example is invoked with `--help`
- **THEN** the help text includes both `-o` and `--out`
