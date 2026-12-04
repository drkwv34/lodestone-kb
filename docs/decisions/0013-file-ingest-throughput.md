# 0013. File ingest throughput

## Status

Accepted.

## Context

Heuristic-card ingest of a 20,000-file `.txt` corpus wrote a duplicate child
`section` per file and committed `term_stats` per record. Decision 0006
recorded 81.333 records/s against NFR-002 (>= 200 records/s) and listed
skipping heading-less children and batched IDF reads.

A later measurement on 4 vCPU after the 64-file trigger-preserving batch was
117.417 records/s, again below the floor. A 2,000-file profile spent most of
the time in ~22 `execute` calls per file, card-column UPDATEs that rebuilt
raw FTS, and a fresh in-memory tokenizer database per term.

## Decision

- `upsert` does not insert a `section` child when a non-code document yields
  a single chunk covering the whole file. `markdown.chunk` stays lossless.
- File ingest commits every 256 files. New single-section documents insert
  records and FTS with `executemany`. Document-frequency deltas are
  aggregated in memory and applied with one `term_stats` upsert plus one
  `record_count` bump. Changed files and documents with children still use
  `upsert`.
- Schema 5 splits raw FTS/`record_terms` updates from card FTS: a card-only
  UPDATE does not rebuild title/text FTS. A one-row `lexical_batch.deferred`
  flag, flipped inside the writer transaction, disables per-row FTS and
  `term_stats` triggers during bulk inserts. Persisted triggers cannot see
  TEMP tables, so the flag lives in `main`.
- Heuristic cards run per file batch with a snapshot of `term_stats` for IDF
  and are written with `executemany`. Short documents still get heuristic
  cards; the tokenizer reuses one in-memory FTS5 connection.
- `markdown.VERSION` is `markdown-v2` so the next sync rewrites hashes.
- Schema 4 marks `doc` parents that still have exactly one `section` child
  as `derived_state='pending'` without deleting rows.
- WAL connections use `PRAGMA synchronous=NORMAL`.

## Consequences

- A plain `.txt` file is one `doc` record.
- Existing indexes remain searchable; the extra child disappears on the
  versioned rewrite.
- NFR-002 is asserted at >= 200 records/s. Measured after bulk writes:
  3029.522 records/s (20,000 files in 6.602 s) on Linux 6.12.115+ x86_64,
  Python 3.12.3. The 200 records/s assertion is unchanged.
- Crash-safety (NFR-006): a kill rolls back the open 256-file batch; every
  committed non-tombstoned record has an FTS row.
