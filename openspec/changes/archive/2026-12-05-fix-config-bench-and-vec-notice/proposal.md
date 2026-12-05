# Proposal

## Why

Three CLI/config mismatches remain. `config show` redacts numeric chunking
keys (`target_tokens`, `max_tokens`, `chars_per_token`) as `[REDACTED]`.
README documents `lodestone bench run ... --offline` but `bench run` rejects
`--offline` with exit 2. After `sync --offline` (hash embedder, dim 256),
fused `search` reports a false `vec_chunk` model/dim mismatch that
`reindex --lanes vec --offline` does not clear.

## What Changes

- Keep numeric chunking/tokenization keys visible in every redaction path
  used by `config show`; continue redacting `api_key_env` and real secrets.
- Accept `--offline` on `bench run`, inherited from the root callback.
- Compare vec lane model/dim against the active embedder per lane
  (`vec_card` vs `vec_chunk`); do not treat missing chunk embeddings as a
  mismatch when card embeddings match hash/256.

## Capabilities

### New Capabilities

<!-- none -->

### Modified Capabilities

- `rerank-sdk-cli`: FR-051 `config show` SHALL not redact chunk token fields.
- `bench-formats-synth`: `bench run` SHALL accept `--offline` as documented.
- `vector-lanes`: mismatch notices SHALL use the active embedder and the
  lane's embedding kinds, not the whole embeddings table.

## Impact

`lodestone.config.redact`, `lodestone.observe.secret_field`, CLI `config show`,
`lodestone.bench.cli` `run`, `lodestone.lanes.vec` / `storage.embeddings`
counts, tests under `tests/e2e/test_config_show_redaction.py`,
`tests/e2e/test_cli_bench_flags.py`, and
`tests/integration/test_offline_vec_notice.py`. Evidence and PROGRESS. No
schema migration. No coverage or CI gate changes.
