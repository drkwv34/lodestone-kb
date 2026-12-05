# Design

## Context

See proposal.md. `config show` calls `config.redact`, which matches `/key|token|secret/`
and therefore redacts `target_tokens`. `observe.secret_field` already skips
`chars_per_token` and `*_tokens`. `bench run` has no `--offline` option, so the
README command exits 2. `lanes.vec.search` treats `COUNT(*) FROM embeddings > 0`
plus zero matching rows for the lane as mismatch; after offline sync only
`kind=card, model=hash, dim=256` rows exist, so `vec_chunk` is a false mismatch.
Reindex rewrites the same card rows and does not create chunk kinds for a
docs-only corpus.

## Goals / Non-Goals

**Goals:**
- One secret-field rule used by `config.redact` and log scrubbing.
- `bench run --offline` and root `--offline bench run` accepted.
- Per-lane mismatch: only when that lane's kinds exist with the wrong model/dim
  versus the active embedder (hash when offline).

**Non-Goals:**
- Changing default chunk sizes or embedding math.
- Inventing chunk embeddings for corpora without section/code/burst records.
- Weakening coverage or CI jobs.

## Decisions

1. **Skip chunk-size keys in `config.redact`.** `redact()` uses a `secret_field`
   helper that ignores `chars_per_token` and `*_tokens` while still matching
   `AccessToken` and `api_key_env`. `observe.secret_field` already skipped those
   keys; it stays in `observe.py` because `config` and `observe` share an
   import-linter layer and cannot import each other. Alternative: special-case
   three keys in `redact` only; rejected because other `*_tokens` keys would
   still redact.

2. **Add `--offline` on `bench run` and inherit from root.** Wrap `run_bench`
   in `offline_scope`. The runner already uses hash/FakeLLM; the flag is the
   documented contract plus a network guard. Alternative: tell users to pass
   root `--offline` only; rejected, README puts the flag after `run`.

3. **Per-lane embedding counts.** If matching (model, dim, lane kinds) is
   zero: mismatch only when some rows exist for those kinds with another
   model/dim; otherwise skip without a mismatch notice (empty kinds, or
   "unavailable" only when the embeddings table is empty). Alternative: drop
   `vec_chunk` from default fused lanes when no chunks exist; rejected as a
   larger retrieval-config change.

## Risks / Trade-offs

- [Silent skip of vec_chunk on docs-only corpora] → intended; card lane still
  runs. Real model/dim drift on chunk rows still notices.
- [`config show` now prints token counts] → they are not secrets.

## Migration Plan

No SQLite migration. Deploy is a library bump. Rollback is revert.
