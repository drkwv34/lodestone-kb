# Design

## Context

See proposal.md. `run_ask` accumulates `AskCost` from `ChatResult` but never
calls `storage.costs.log_call`. `Lodestone.ask` always opens
`open_readonly`, so even a bound `chat.log` could not insert. Ingest already
binds `chat.log` / embedder log onto `log_call` and `lodestone cost` already
summarises `llm_log`. MCP tools do not call `ask`; they open `mode=ro` with
`query_only=ON`. Schema already has `llm_log`. Import-linter: `ask` sits with
`workspace` above `storage`.

## Goals / Non-Goals

**Goals:**
- Persist every `chat.complete` from the ask pipeline (`planner`, `synthesis`,
  `sufficiency`) into `llm_log` on a writable connection, including FakeLLM.
- Open a writable database for CLI/SDK `ask` when `readonly` is false; commit
  those rows so `lodestone cost` sees them.
- On read-only connections (MCP / `Lodestone(..., readonly=True)`), skip
  inserts instead of raising `OperationalError`.
- Price `AskCost.usd` from `config.llm.prices` so the returned cost object
  matches the log.

**Non-Goals:**
- Schema migration, new `op` names beyond the existing chat `op=` values.
- Logging search/rerank/embed from MCP or from ask's retrieval tools.
- Changing MCP tool set or opening MCP read-write.
- Weakening coverage or CI jobs.

## Decisions

1. **Writable connection in `Lodestone.ask` unless `readonly=True`.** CLI
   `ask` uses `Lodestone(config)` with default `readonly=False`, so it should
   call `open_database` and commit after the pipeline. Alternative: write
   from CLI only; rejected because the SDK is the shared facade and tests
   go through it. Alternative: keep readonly and open a second writer;
   rejected, two connections for one ask is extra locking for no gain.

2. **Bind `chat.log` to `log_call` in `run_ask`.** Wrap the existing
   callback, insert `(op, model, in_tokens, out_tokens, latency_ms, ok)`,
   and swallow `sqlite3.OperationalError` / `sqlite3.DatabaseError` when the
   connection is read-only (`query_only` or `mode=ro`). Alternative: only
   bind in the SDK; rejected because `bench.strategies.agentic` and unit
   tests call `run_ask` directly. Alternative: log only `synthesis`;
   rejected — FR-026 is every LLM call, and planner/sufficiency are chat.

3. **Do not bind when chat is None.** Missing provider still raises
   `provider_unavailable` with no log rows, matching NFR-007.

4. **MCP unchanged.** `create_server` keeps `Lodestone(..., readonly=True)`
   and `open_readonly`. If `ask` is ever invoked there, the swallow path
   applies. No MCP write tools.

5. **`AskCost.usd` from the price table.** After the round loop, set
   `cost.usd = usd(in_tokens, out_tokens, config.llm.prices)` (default
   `Prices()` when `llm` is None). Default prices are 0, so FakeLLM usd
   stays 0 unless the workspace TOML sets prices.

## Risks / Trade-offs

- [CLI ask now takes a write lock on the SQLite file] → same as `sync`;
  WAL already in use; MCP remains `mode=ro`.
- [Unit tests that pass `open_readonly` into `run_ask`] → inserts are
  skipped; CLI e2e covers the write path.
- [Failed chat attempts also emit `chat.log` on the HTTP client] → those
  rows are logged with `ok=false`, matching ingest/embed.

## Migration Plan

No SQLite migration. Deploy is a library bump. Rollback is revert.
Existing empty `llm_log` tables start receiving ask rows on the next
writable `ask`.
