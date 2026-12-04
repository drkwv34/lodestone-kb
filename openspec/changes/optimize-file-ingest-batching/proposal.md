# Proposal

## Why

Heuristic-card ingest of 20,000 one-line `.txt` files with `embed.provider="none"`
is 117.417 records/s on this 4 vCPU host, below the NFR-002 floor of 200
records/s. Decision 0013 batched 64 files and kept per-row FTS/`term_stats`
triggers; a 2,000-file profile still spends most of the time in ~22 SQLite
`execute` calls per file, card-column `UPDATE`s that rebuild raw FTS, and a
fresh in-memory tokenizer database per term. The 200 records/s gate must not be
relaxed.

## What Changes

- Raise the file ingest transaction from 64 files to 256–512 files.
- Insert records, FTS rows, and heuristic cards with `executemany` instead of
  one statement per file.
- Aggregate `term_stats` document-frequency deltas in memory for the batch and
  apply them with one SQL upsert (plus a single `record_count` bump).
- Skip redundant per-file hash lookups, `SELECT id` round-trips, commits, and
  re-reads; load existing parents for the batch in one query.
- Avoid rebuilding raw FTS/`record_terms` when only card columns change.
- Cheapen default heuristic-card work for short documents (reuse the tokenizer;
  skip extra IDF/tokenize passes that cannot change the card) without changing
  golden cards or raw FTS ranking.
- Keep NFR-002 at >= 200 records/s; target >= 350 records/s in development so
  the gate has margin. Do not change CI job count or the coverage floor.
- Update decision 0013 (and the 0006 measurement row) because the write
  strategy changes.

## Capabilities

### New Capabilities

<!-- none -->

### Modified Capabilities

- `hardening`: file ingest SHALL batch lexical writes (records, FTS, cards,
  `term_stats`) per transaction of 256–512 files using bulk inserts and
  in-memory df aggregation; NFR-006 SHALL still guarantee that a kill never
  leaves a non-tombstoned record without its FTS row (the open batch rolls
  back together). NFR-002 in `fusion-search` is unchanged and is not relaxed.

## Impact

`lodestone.ingest.pipeline` batching, a new `lodestone.storage.lexical` helper
(there is no `storage/sqlite.py`; writes live in `storage/db.py` and
migrations), `distill/apply.py` and `distill/heuristic.py` for batched card
writes and short-doc work, `tokenize.py` connection reuse, a forward-only
schema 5 migration that splits FTS vs card-update triggers, tests under
`tests/perf/test_ingest_throughput.py` plus lexical/crash coverage, decisions
0006 and 0013, evidence and PROGRESS. Search ranking on raw FTS stays the
same. SQLite writes remain single-threaded. Coverage and CI jobs stay as they
are.
