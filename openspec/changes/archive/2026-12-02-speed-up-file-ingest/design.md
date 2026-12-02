# Design

## Context

See proposal.md for motivation. `upsert` currently opens one SQLite
transaction per file, always inserts every markdown chunk as a `section`
child (plain `.txt` becomes parent plus a duplicate child), and
`heuristic_card` issues one `term_stats` lookup per entity candidate.
Decision 0006 already names skip-empty-children and batched IDF reads.
NFR-006 requires FTS to commit with the record; NFR-002 must stay at
>= 200 records/s. Schema is at version 3; migrations are forward-only.
`markdown.VERSION` is `markdown-v1`; `CHUNKER_VERSION` is in the content
hash.

## Goals / Non-Goals

**Goals:**
- Persist no child when a non-code document yields one section covering
  the whole file.
- Commit lexical writes (records, FTS, `term_stats`) per batch of N files.
- Generate heuristic cards and IDF lookups per that same batch.
- Keep existing databases openable and searchable; rewrite duplicate
  children on the next versioned sync.
- Gate NFR-002 at 200 records/s without changing CI job count.

**Non-Goals:**
- Changing search ranking, fusion, or embeddings.
- Parallel SQLite writers or dropping FTS triggers.
- Weakening NFR-002, NFR-006, or the coverage gate.
- Configurable ingest batch size in TOML (constant is enough).

## Decisions

1. **Skip children in `upsert`, not in the chunker.** `markdown.chunk`
   stays lossless (join equals source) so FR-015 goldens and the property
   test remain. `upsert` omits children when `len(chunks) == 1` and the
   chunk span is the whole text (or the chunk text equals the parent
   text). Multi-heading and packed multi-chunk files still insert
   children. Alternative: return `[]` from the chunker; rejected because
   it would break lossless-join tests and hide the one logical section
   from other callers.

2. **Batch size N = 64 files.** `_sync_source` accumulates changed (and
   unchanged-id) parents, calling `upsert` inside one `connection`
   transaction every 64 discovered files, then `_finish_derived` for that
   batch. 64 keeps crash windows small, stays under the 500-line module
   budget, and is large enough to amortise fsync. Alternative: one
   transaction for the whole source; rejected because a mid-sync kill
   would roll back tens of thousands of files. Alternative: N=1
   (status quo); too slow.

3. **Keep FTS/`term_stats` triggers; batch commits only.** Triggers in
   `0002_lexical.sql` already maintain FTS and df inside the writer
   transaction. Batching commits cuts fsyncs without a rebuild path.
   Alternative: drop triggers and `INSERT` `term_stats` at batch end;
   more code and a consistency risk. Fallback if 200 records/s is still
   missed: `PRAGMA synchronous=NORMAL` (safe with existing WAL) recorded
   in the ADR, not a silent spec change.

4. **Cache IDF for a derived batch.** Load `meta.record_count` once and
   `term_stats` into a dict (or per-term memo on the connection) before
   scoring heuristic entities for the batch. `idf()` keeps the same
   formula. Alternative: one SQL round-trip per candidate (current);
   that is the measured hotspot after duplicate children.

5. **`markdown-v2` plus schema 4 pending marker.** Bump
   `markdown.VERSION` to `markdown-v2` so parent hashes change and the
   next sync deletes old children atomically (existing `DELETE FROM
   records WHERE parent_id=?`). Add `0004_single_section.sql` that sets
   `derived_state='pending'` on `doc` parents that have exactly one
   `section` child. Do not delete those children in the migration:
   un-synced indexes stay searchable. `SCHEMA_VERSION` becomes 4.
   Reindex `--lanes cards` still rebuilds from stored text.

6. **Tests split by marker.** `tests/perf/test_ingest_throughput.py`
   holds a `@pytest.mark.perf` 20,000-file case asserting >= 200
   records/s and an unmarked 2,000-file smoke with the same rate
   (proportional: same records/s, smaller N). Default pytest already
   excludes `perf`, so CI runs the smoke. Unit
   `test_txt_single_section_no_child` asserts a heading-less `.txt`
   yields one `doc` and zero `section` rows. Existing ingest assertions
   that counted a child for one-section files are updated.

7. **Decision 0006 updated; ADR 0013 records the ingest plan.** 0006
   stays the baseline table and is updated with the new measurement.
   0013 (next free number) records batch size, skip rule, and
   migration. No duplicate ADR numbers.

## Risks / Trade-offs

- [200 records/s still missed on this VM] → Print the measured rate;
  keep the assertion; try `synchronous=NORMAL` and larger N before
  stopping. Do not lower 200.
- [NFR-006 crash window grows to N files] → A kill still rolls back the
  open batch; committed batches have FTS rows. Pending cards still
  resume on the next sync.
- [Single-heading markdown loses a `section` child] → Parent `doc`
  remains searchable; neighbour expansion on sections only applies when
  multiple sections exist.
- [2,000-file smoke lengthens default pytest] → File bodies are one
  line; target ~10 s at 200 records/s. If CI time regresses badly, keep
  the smoke but do not drop it.
- [Module size] → Extract batch helpers into `ingest/batch.py` if
  `pipeline.py` would exceed 500 lines.

## Migration Plan

1. Ship schema 4 and `markdown-v2` together.
2. Opening an old database migrates, marks duplicate-child parents
   pending, and leaves rows in place.
3. Next `sync` rewrites those parents, drops the extra section, and
   completes cards.
4. Rollback is revert of the release; schema 4 databases refuse to open
   on older code (existing `check_version` behaviour).

## Open Questions

None. Batch size 64 and the skip-in-upsert rule are fixed above.
