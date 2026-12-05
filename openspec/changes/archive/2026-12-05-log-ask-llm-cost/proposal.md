# Proposal

## Why

`ask` returns `cost {in_tokens, out_tokens, usd}` from chat/synthesis calls, but
those calls never insert into `llm_log`. After `lodestone ask --provider fake`,
`lodestone cost` reports zero calls and `SELECT COUNT(*) FROM llm_log` stays 0.
FR-026 already requires every LLM call to be logged so cost can summarise
per-operation totals from the price table.

## What Changes

- Persist every chat/synthesis (and planner/sufficiency) call that `ask` makes
  as an `llm_log` row, including `--provider fake`.
- Keep MCP's SQLite connection read-only: never insert `llm_log` when the
  database is opened with `mode=ro` / `query_only`.
- `lodestone cost` continues to summarise `llm_log` and therefore includes
  ask rows once they are written.
- Add `tests/e2e/test_cli_cost.py::test_ask_fake_records_llm_log_and_cost`
  covering `calls >= 1`, `in_tokens > 0`, and `COUNT(*) > 0`.

## Capabilities

### New Capabilities

<!-- none -->

### Modified Capabilities

- `providers-distillation`: FR-026 cost accounting SHALL cover ask pipeline
  chat calls (planner, synthesis, sufficiency), not only ingest/embed.
- `mcp-ask`: FR-053 ask SHALL write those `llm_log` rows on a writable
  workspace connection; MCP read-only connections SHALL NOT attempt writes.

## Impact

`lodestone.sdk.Lodestone.ask` (writable connection unless `readonly=True`),
`lodestone.ask.pipeline` (bind chat log → `storage.costs.log_call`), CLI
`ask`/`cost`, MCP stays read-only. Tests under `tests/e2e/test_cli_cost.py`.
Evidence and PROGRESS. No schema migration. No coverage or CI gate changes.
