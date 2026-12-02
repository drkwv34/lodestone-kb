# 0013. File ingest throughput

## Status

Accepted.

## Context

Heuristic-card ingest of a 20,000-file `.txt` corpus wrote a duplicate child
`section` per file and committed `term_stats` per record. Decision 0006
recorded 81.333 records/s against NFR-002 (>= 200 records/s) and listed
skipping heading-less children and batched IDF reads.

## Decision

- `upsert` does not insert a `section` child when a non-code document yields
  a single chunk covering the whole file. `markdown.chunk` stays lossless.
- Lexical writes commit every 64 files. FTS and `term_stats` still update
  through existing triggers in that transaction.
- Heuristic cards run per file batch with a snapshot of `term_stats` for IDF.
- `markdown.VERSION` is `markdown-v2` so the next sync rewrites hashes.
- Schema 4 marks `doc` parents that still have exactly one `section` child
  as `derived_state='pending'` without deleting rows.
- WAL connections use `PRAGMA synchronous=NORMAL`.

## Consequences

- A plain `.txt` file is one `doc` record.
- Existing indexes remain searchable; the extra child disappears on the
  versioned rewrite.
- NFR-002 is asserted at >= 200 records/s. Measured on this change:
  215.163 records/s (20,000 files in 92.953 s).
- Crash-safety (NFR-006) is unchanged: a kill rolls back the open batch.
