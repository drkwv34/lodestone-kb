# Tasks

## 1. Schema 5 and bulk lexical writes

- [x] 1.1 Add `src/lodestone/storage/migrations/0005_batch_lexical.sql` that
      drops `records_ai`/`records_ad`/`records_au`, recreates insert/delete
      triggers that no-op when `TEMP _lexical_batch.deferred=1`, splits UPDATE
      into raw FTS/`record_terms` vs card FTS, and disables per-term
      `term_stats` triggers while deferred; bump `SCHEMA_VERSION` to 5 in
      `db.py`; create the TEMP flag table in `open_database`. Verify
      `tests/integration/test_migrations.py` still pass and a schema 4 file
      opens as version 5.
      Implemented with a persisted one-row `lexical_batch` flag instead of
      TEMP: persisted triggers resolve names in `main`. `open_database`
      resets the flag; it is not created at open.
- [x] 1.2 Add `src/lodestone/storage/lexical.py` with defer context, bulk
      record insert, FTS `executemany`, in-memory df aggregation, one
      `term_stats` upsert, `record_terms` `executemany`, and one
      `record_count` bump. Verify a unit test inserts >256 rows in one
      deferred transaction and `deep_errors` is empty.
- [x] 1.3 Add a unit test that a card-only UPDATE does not rewrite raw FTS
      `term_stats` df. Verify the test fails on schema 4 behaviour and passes
      after 1.1.

## 2. File ingest batching and card writes

- [x] 2.1 Set `FILE_BATCH_SIZE` to 256 and flush new files through
      `storage.lexical` (one existing-parent SELECT, unchanged skip, bulk new
      inserts, `upsert` only for changed items) inside one writer
      transaction. Verify `test_fr_014_resync_zero_writes_and_single_file_edit`
      still passes and a 300-file sync has FTS for every live record.
- [x] 2.2 Batch `_finish_derived` / `pending_card_work` / card_cache lookups
      and `executemany` card plus cache writes for the file batch. Verify a
      one-line `.txt` stores `card_method='heuristic'` and `norm_text`, and
      `test_fr_021_golden_heuristic_cards` still passes.
- [x] 2.3 Extract helpers if `pipeline.py` or `apply.py` would exceed 500
      lines. Verify `python scripts/check_modules.py` passes.

## 3. Tokenizer reuse and short-doc heuristic

- [x] 3.1 Reuse a thread-local FTS5 tokenizer connection in `tokenize.py`
      and cache `_token` per `entities_of` call; skip IDF sort when a short
      doc has 0–1 entity candidates. Verify `test_fr_021_entities_rank_by_idf`
      and golden heuristic cards pass, and tokenize output matches a fresh
      connection for hyphenated identifiers.
- [x] 3.2 Add `test_fr_030`/ingest coverage that a unique token in a short
      `.txt` still ranks that doc first on `fts_raw` after batched ingest.
      Verify the test passes.

## 4. Throughput evidence and decisions

- [x] 4.1 Run `pytest -m perf tests/perf/test_ingest_throughput.py -s` and a
      cProfile of the 2,000-file path; keep the 200 records/s assertion; if
      the 20k rate is under ~350 records/s, raise `FILE_BATCH_SIZE` to 512
      and re-measure without lowering the gate. Verify both NFR-002 tests
      pass and the 20k printed rate is >= 200.
- [x] 4.2 Update `docs/decisions/0013-file-ingest-throughput.md` with the
      bulk/executemany/`term_stats` strategy and batch size; update
      `docs/decisions/0006-fusion-perf-baseline.md` with the new NFR-002
      measurement; write `docs/evidence/ingest-batching.md` with before/after
      profiles and pasted pytest output; add a PROGRESS row. Verify those
      files exist and contain the printed `records_per_s` line.
- [x] 4.3 Run `ruff check .`, `ruff format`, `mypy --strict src`,
      `lint-imports --config importlinter.ini`,
      `python scripts/check_modules.py`,
      `pytest -q --cov=src/lodestone --cov-report=term-missing --cov-fail-under=85`,
      and `openspec validate optimize-file-ingest-batching --strict`. Verify
      all pass.

## Workflow follow-up

- Archive `optimize-file-ingest-batching` on main after merge as a direct commit.
- Run `ruff format` after archive before pushing main.
- Confirm main CI including macOS is green on the post-archive push.
