# Tasks

## 1. Tests that fail on the base

- [ ] 1.1 Add `tests/unit/test_txt_single_section_no_child.py` with `test_txt_single_section_no_child` that syncs one heading-less `.txt` and asserts one `doc` row and zero `section` children; verify the test fails on this base.
- [ ] 1.2 Add `tests/perf/test_ingest_throughput.py` with a `@pytest.mark.perf` 20,000-file case asserting `processed == 20000` and `records/s >= 200`, plus an unmarked 2,000-file smoke with the same records/s threshold; verify both fail on this base (rate and/or extra records).

## 2. Single-section skip, version, and migration

- [ ] 2.1 In `upsert`, skip inserting `section` children when the non-code document yields a single chunk covering the whole file; bump `markdown.VERSION` to `markdown-v2`; verify `test_txt_single_section_no_child` passes and multi-heading files still get children.
- [ ] 2.2 Add `src/lodestone/storage/migrations/0004_single_section.sql` that sets `derived_state='pending'` on `doc` parents with exactly one `section` child without deleting rows; bump `SCHEMA_VERSION` to 4; verify migration tests and that an old-shape index remains searchable then drops the extra child on the next sync.
- [ ] 2.3 Update ingest assertions that counted a duplicate child for one-section files; verify `tests/integration/test_ingest.py` and related lexical counts pass.

## 3. Batched writes and heuristic cards

- [ ] 3.1 Batch lexical `upsert` commits every 64 files in `_sync_source` (FTS/`term_stats` still via existing triggers in the same transaction); verify a 64+-file sync still has an FTS row for every non-tombstoned record.
- [ ] 3.2 Run `_finish_derived` per file batch with a batched `term_stats` IDF cache for heuristic entity scoring; verify heuristic cards still write and `test_nfr_002_ingest_throughput_ci_smoke` plus the 20k perf case pass at >= 200 records/s.
- [ ] 3.3 If 200 records/s is still missed, apply WAL-safe `PRAGMA synchronous=NORMAL` (and/or extract `ingest/batch.py` to stay under 500 lines) without lowering the assertion; verify the printed rate and that modules stay <= 500 lines.

## 4. Decisions, evidence, and gates

- [ ] 4.1 Update `docs/decisions/0006-fusion-perf-baseline.md` with the new NFR-002 measurement and add `docs/decisions/0013-file-ingest-throughput.md` (next free number, no duplicates) for batch size, skip rule, and migration; verify both files exist and 0013 is unused elsewhere.
- [ ] 4.2 Paste measured `pytest -m perf tests/perf/test_ingest_throughput.py` output into `docs/evidence/file-ingest.md` and add a PROGRESS row; verify the evidence file contains the printed records/s line.
- [ ] 4.3 Run `ruff check .`, `ruff format`, `mypy --strict src`, `lint-imports`, `python scripts/check_modules.py`, `pytest -q --cov=src/lodestone --cov-fail-under=85`, and `openspec validate speed-up-file-ingest --strict`; verify all pass.

## Workflow follow-up

- Archive `speed-up-file-ingest` on main after merge as a direct commit.
- Run `ruff format` after archive before pushing main.
- Confirm main CI including macOS is green on the post-archive push.
