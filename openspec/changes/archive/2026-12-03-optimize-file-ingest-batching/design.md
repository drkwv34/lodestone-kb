# Design

## Context

See proposal.md for motivation. Decision 0013 commits every 64 files and leaves
FTS/`term_stats` on per-row triggers. `upsert` still SELECTs the parent id after
each INSERT; `_write` UPDATEs card columns and the current `records_au` trigger
deletes and reinserts raw FTS and `record_terms` even when title/text did not
change. `tokenize()` opens a new `:memory:` FTS5 database per call. Schema is 4;
migrations are forward-only. There is no `storage/sqlite.py` or top-level
`lexical/` package; SQLite lives in `lodestone.storage.db` and FTS maintenance
belongs beside it. Import-linter still forbids storage importing ingest. NFR-002
stays >= 200 records/s. NFR-006 still requires FTS in the same committed
transaction as the record.

## Goals / Non-Goals

**Goals:**
- File batches of 256 files (512 only if 256 misses ~350 records/s on this host).
- One Python `executemany` each for new records, FTS, card FTS, and card updates.
- In-memory df aggregation per batch, one `term_stats` upsert, one `record_count`
  bump.
- Card-only updates must not rebuild raw FTS or churn `term_stats`.
- Reuse the tokenizer connection; skip redundant IDF/tokenize work on short docs
  when it cannot change the card.
- Keep `upsert()` for single-item and changed-file paths so threads, plugins,
  and tests stay correct.

**Non-Goals:**
- Parallel SQLite writers, dropping FTS5, or a TOML batch-size setting.
- Changing fusion, embeddings, or the files-connector jail.
- Weakening NFR-002, NFR-006, or the 85% coverage gate.
- Editing existing migration files.

## Decisions

1. **New module `lodestone.storage.lexical`.** Batch SQL (defer flag, bulk
   insert, FTS `executemany`, vocab read, df upsert) lives in storage so ingest
   and distill call down. Alternative: put SQL in `ingest/pipeline.py`; rejected
   because the module is already 454 lines and storage owns the SQLite file.
   Alternative: a top-level `lodestone.lexical` package; rejected, it would need
   a new import-linter layer and duplicates `storage`.

2. **Persisted one-row `lexical_batch` flag, flipped inside the writer
   transaction.** SQLite persisted triggers resolve unqualified names in
   `main`, so a TEMP table is invisible and raises `no such table:
   main._lexical_batch`. Schema 5 creates `lexical_batch(deferred)` with a
   single 0 row. Batch writers set `deferred=1` inside the same transaction as
   the bulk inserts and restore `0` before commit; a kill rolls the flag back
   with the batch. `open_database` also resets it to 0. Alternative: TEMP
   table; rejected, triggers cannot see it. Alternative: `meta` key;
   equivalent, a dedicated one-row table is simpler for the WHEN clause.

3. **Schema 5 recreates triggers with `WHEN deferred=0` and splits UPDATEs.**
   Add `0005_batch_lexical.sql` (do not edit 0001–0004). Drop `records_ai`,
   `records_ad`, `records_au`. Recreate insert/delete triggers that no-op when
   deferred. Replace the single UPDATE trigger with:
   - raw FTS + `record_terms` + `record_count` only when `title`, `text`, or
     `tombstoned` change;
   - card FTS only when `norm_text` changes.
   `record_terms_ai`/`ad` stay but are unused during deferred batches because
   Python writes `term_stats` directly (disable those two with the same WHEN,
   or insert `record_terms` after df upsert using a path that does not fire
   per-term df updates). Alternative: keep 0013's "triggers always on"; that is
   the measured bottleneck.

4. **New-file bulk path; `upsert()` for changes.** For each file batch, one
   `SELECT` of existing `(ext_id, id, content_hash, tombstoned)` for the batch
   keys. Unchanged ids are collected with no writes. New items: deferred
   `executemany` INSERT, `RETURNING` or a follow-up `SELECT id, ext_id WHERE
   ext_id IN (...)`, FTS `executemany`, vocab `SELECT DISTINCT doc, term`,
   in-memory df dict, `INSERT INTO term_stats ... ON CONFLICT DO UPDATE SET
   df=df+excluded.df`, `record_terms` `executemany`, `record_count += N`.
   Changed items keep today's `upsert(..., autocommit=False)` with triggers on.
   Alternative: one transaction for the whole source; rejected, a kill would
   roll back tens of thousands of files.

5. **Cards after lexical write, bulk UPDATE.** Prime IDF from the just-written
   batch (same snapshot as 0013). `pending_card_work` loads all batch parents in
   one query and `card_cache` keys in one `IN` query. Heuristic cards stay
   in-process. `commit_generated_card` gains an `executemany` of
   `(card_json, card_method, norm_text, id)` plus cache upserts. Because of
   decision 3, those UPDATEs only maintain card FTS. Alternative: bake cards
   into the first INSERT using pre-batch IDF; rejected, entity IDF would ignore
   the current batch's df.

6. **Short-doc heuristic = same card, less work.** Keep `heuristic_card`
   output for goldens (`test_fr_021_*`). Reuse a thread-local tokenizer
   connection in `tokenize.py` (DELETE+INSERT on one FTS table instead of
   connect/close). Cache `_token(term)` per call. If a short doc (< 800 chars)
   has 0–1 entity candidates after the existing filters, skip IDF sort. Do not
   skip card writes for `doc`. Alternative: skip cards on short files; rejected,
   `fts_card` and card tests require them.

7. **`FILE_BATCH_SIZE = 256`.** Matches the specified 256–512 window, keeps the
   NFR-006 crash window bounded, and stays under SQLite's bind limit for `IN`
   lists. If the 20k run is still under ~350 records/s after the SQL/tokenize
   work, raise the constant to 512 without a config key. Alternative: 64
   (status quo); not enough to amortise commit and vocab work.

8. **Tests and evidence.** Existing
   `tests/perf/test_ingest_throughput.py::test_nfr_002_ingest_throughput` already
   fails on this base (117.417 records/s). Keep the 200 records/s assertion.
   Add unit coverage for bulk term_stats vs `doctor --deep`, card-only UPDATE
   not rewriting raw FTS, and tokenizer reuse. Paste cProfile before/after and
   `pytest -m perf tests/perf/test_ingest_throughput.py -s` in
   `docs/evidence/ingest-batching.md`. Update 0013 with the new strategy and
   0006's measured row. Do not lower any threshold.

## Risks / Trade-offs

- [350 records/s still missed] → Raise batch size to 512, then cache
  `FilesConnector.jailed_path` root resolution only if SQL/tokenize are already
  cheap; never lower 200.
- [Deferred path forgets FTS] → TEMP flag defaults to 0; `deep_errors` still
  checks FTS and sampled `term_stats`; crash tests stay in the default suite.
- [Card-only trigger split misses a text change] → `ON CONFLICT` parent replace
  still updates `title`/`text` and fires the raw trigger; bulk new inserts write
  FTS explicitly.
- [Module size] → `storage/lexical.py` and, if needed, `ingest/batch.py` keep
  every module <= 500 lines.
- [Tokenizer reuse differs from unicode61] → Same tokenizer string and FTS5
  vocab query; goldens and lexical tests guard it.

## Migration Plan

1. Ship schema 5 with the new triggers. Opening an old database migrates
   in place; no row rewrite.
2. New code uses the bulk path on file sources; existing indexes remain
   searchable.
3. Rollback is revert of the release; schema 5 databases refuse to open on
   older code (`check_version`).

## Open Questions

None. Batch size 256, TEMP defer flag, and schema 5 trigger split are fixed
above.
