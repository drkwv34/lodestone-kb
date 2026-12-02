# Proposal

## Why

Heuristic-card ingest of a 20,000-file `.txt` corpus currently writes a
duplicate child `section` per file (40,000 records) and commits plus updates
`term_stats` per record. Measured NFR-002 throughput is 81.333 records/s
against a target of >= 200 records/s (decision 0006). The gate must not be
relaxed; ingest must stop emitting redundant children and batch lexical
writes and heuristic cards.

## What Changes

- Skip child `section` rows when a document yields a single section (plain
  `.txt` and other one-chunk docs stay one `doc` record).
- Batch parent/child inserts, FTS, and `term_stats` maintenance per
  transaction of N files instead of one commit per record.
- Batch heuristic-card generation and `term_stats` IDF reads used by entity
  scoring across that same batch.
- Assert NFR-002 at >= 200 records/s on a 20,000-file synthetic corpus
  (`pytest -m perf`); run a 2,000-file smoke in the default suite with a
  proportional threshold. Record measured numbers honestly if 200 records/s
  is missed; do not weaken the assertion.
- Keep existing indexes readable. Bump the markdown chunker version so the
  next sync rewrites hashes and drops duplicate children; mark affected
  parents `derived_state='pending'` via a forward-only migration if section
  identity changes.
- Update decision 0006 with the new measurement (or add the next free ADR).

## Capabilities

### New Capabilities

<!-- none -->

### Modified Capabilities

- `fusion-search`: NFR-002 SHALL achieve (not only measure) >= 200 records/s
  heuristic-card ingest excluding embeddings on the 20,000-file corpus, with
  a 2,000-file default-suite smoke.
- `chunkers-sources`: FR-015/FR-014 SHALL not persist a child `section` when
  the document is a single section; multi-section and packed multi-chunk docs
  still emit children; existing indexes remain searchable until the next
  versioned rewrite.

## Impact

`lodestone.ingest.pipeline` upsert/sync batching, markdown chunker version,
`lodestone.distill` heuristic IDF lookups, `lodestone.storage` terms and a
new numbered migration, tests under `tests/perf/test_ingest_throughput.py`
and a unit test for single-section `.txt`, `docs/decisions/0006` (and 0013
if a new ADR is required), evidence and PROGRESS. No search ranking change
beyond fewer duplicate section rows. NFR-006 stays: FTS rows still commit in
the same transaction as their records. Coverage and CI job set are unchanged
except the 2,000-file smoke running in the default pytest invocation.
