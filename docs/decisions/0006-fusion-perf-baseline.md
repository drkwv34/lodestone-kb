# Fusion search performance baseline

Measured on Linux 6.12.94+ x86_64, Python 3.12.3, `pytest -m perf`.

| ID | Target | Measured | Status |
|---|---|---|---|
| NFR-001 lexical fused search p95 at 20,000 records | <= 50 ms laptop / 150 ms GitHub runner | 2.692 ms | Met |
| NFR-002 heuristic-card ingest throughput excluding embeddings | >= 200 records/s | 81.333 records/s (20,000 files in 245.904 s) first measurement; 215.163 records/s (20,000 files in 92.953 s) after 64-file batches; 3029.522 records/s (20,000 files in 6.602 s) after bulk lexical writes | Met after 0013 |
| NFR-003 incremental no-change sync of 20,000 records | <= 10 s | 2.984 s | Met |

## Plan for NFR-002

Heuristic cards ran in a per-parent transaction with IDF lookups and optional section children even for heading-less text files. The first measurement was on a shared cloud VM, not a 2024-class laptop, and still wrote 20,000 heuristic cards.

Implemented without weakening the gate (see decision 0013):

1. Skip the child when a document is a single section so a plain `.txt` file stays one record.
2. Batch lexical commits every 64 files and snapshot `term_stats` for heuristic entity scoring.
3. Re-measured: 215.163 records/s on Linux 6.12.113+ x86_64, Python 3.12.3.
4. WAL `synchronous=NORMAL` is enabled; no separate ingest worker was required.
5. Bulk `executemany` inserts, in-memory `term_stats` aggregation, card-only
   FTS updates, and tokenizer reuse: 3029.522 records/s on Linux 6.12.115+
   x86_64, Python 3.12.3 (20,000 files in 6.602 s). The 200 records/s gate
   is unchanged. See decision 0013.
