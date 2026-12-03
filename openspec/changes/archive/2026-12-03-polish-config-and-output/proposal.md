# Proposal

## Why

Source-registry writes re-emit the whole TOML file and drop comments; log
redaction treats chunk-size keys as secrets; the notes plugin omits `metadata.uri`;
bench reports mix wall-clock latency into the NFR-005 golden body; FTS snippets
wrap terms in square brackets that look like edits. These five output and config
gaps make local edits, logs, search, and bench checks harder to trust.

## What Changes

- Patch only `[[sources]]` / `[[projects]]` with tomlkit (pure-Python, MIT) so
  unrelated comments and tables stay in `lodestone.toml`.
- Anchor `observe.scrub` dict keys to `api_key*`, `*secret*`, `*_token`, and
  exact `token`; do not redact `*_tokens` or `chars_per_token`. `api_key_env`
  stays `[REDACTED]`.
- Fill plugin-demo `metadata.uri` with `file://...` the same way the files
  connector does; document it in the connectors guide.
- Move `p50_ms` / `index_seconds` (and sibling wall-clock columns) into a
  "Timing (non-deterministic)" markdown section excluded from the deterministic
  body and from `bench report --check`. Docs state NFR-005 covers retrieval
  metrics, not wall-clock.
- Human search prints the raw snippet with Rich bold on match ranges. `--json`
  keeps raw `snippet` text plus `highlights` as character offsets. No `[term]`
  wrappers.

## Capabilities

### New Capabilities

<!-- none -->

### Modified Capabilities

- `workspace-foundation`: FR-005 / log scrub MUST NOT treat chunk-size keys as
  secrets; `api_key_env` and other secret names still redact.
- `chunkers-sources`: FR-004 source mutations MUST preserve comments and
  unrelated tables; plugin notes items MUST set `metadata.uri` like files.
- `bench-formats-synth`: FR-076 / NFR-005 deterministic report body MUST exclude
  wall-clock timing; `--check` compares that body only.
- `fusion-search`: FR-042 snippets MUST be raw text; human output styles matches
  without mutating characters; JSON carries highlight offsets.

## Impact

`lodestone.config_io`, `lodestone.observe`, `examples/plugin_demo`,
`lodestone.bench.report` and `lodestone.bench.cli`, FTS snippet markers in
`lodestone.lanes.fts`, search CLI rendering, `pyproject.toml` (tomlkit),
`docs/connectors.md`, `docs/bench.md`, decision 0003, evidence and PROGRESS.
Tests named in the request must fail on this base and pass after. Licenses
gate must still pass (tomlkit MIT).
