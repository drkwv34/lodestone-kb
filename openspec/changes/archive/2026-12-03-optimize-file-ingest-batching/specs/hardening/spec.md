# Spec Delta

## ADDED Requirements

### Requirement: Batched lexical file ingest
File ingest SHALL commit 256 to 512 files per transaction. Each batch SHALL bulk-insert records, FTS rows, and cards, aggregate term_stats in memory, and apply one SQL document-frequency upsert plus one record_count update. Unchanged files SHALL produce no record writes.

#### Scenario: Bulk batch keeps FTS and term_stats consistent
- **WHEN** more than 256 new `.txt` files are ingested with embeddings disabled
- **THEN** every non-tombstoned record has an FTS row, `term_stats` df matches a recount sample, and `doctor --deep` reports no consistency errors

#### Scenario: Unchanged files skip writes
- **WHEN** a source is synced twice with no file edits
- **THEN** the second sync performs no INSERT, UPDATE, or DELETE on `records`

### Requirement: Short-document heuristic cards stay equivalent
Default heuristic cards for short documents SHALL still be written for configured kinds. Reduced token or IDF work SHALL NOT change golden heuristic cards or raw FTS title/text ranking.

#### Scenario: Short text files still get heuristic cards
- **WHEN** a one-line `.txt` file is ingested with cards enabled and no chat provider
- **THEN** the parent `doc` stores a heuristic card and `norm_text`, and a raw FTS query for a unique token in the file still ranks that document first

#### Scenario: Entity IDF order is unchanged
- **WHEN** heuristic entities are scored on text that contains both a rare and a common candidate
- **THEN** the rare candidate still ranks first

## MODIFIED Requirements

### Requirement: NFR-006 crash-safe ingest
Ingest SHALL commit records and their FTS rows in the same transaction so a process kill mid-sync never leaves a non-tombstoned record without its FTS row. An in-flight file batch SHALL roll back together. Pending derived data SHALL be completed on the next sync. `doctor --deep` SHALL report that consistency.

#### Scenario: SIGKILL injection over 50 iterations
- **WHEN** ingest is SIGKILL'd at random points across 50 iterations
- **THEN** recovered databases have an FTS row for every non-tombstoned record

#### Scenario: Kill during a multi-file batch
- **WHEN** ingest is killed after some files in an open 256–512 file transaction have been written in memory
- **THEN** the recovered database contains none of that batch's records, or all of them with matching FTS rows
