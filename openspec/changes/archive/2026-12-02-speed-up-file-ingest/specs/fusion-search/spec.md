# Spec Delta

## MODIFIED Requirements

### Requirement: NFR-002 ingest throughput
The system SHALL implement "NFR-002": heuristic-card ingest throughput excluding embeddings SHALL be >= 200 records/s on a 20,000-file synthetic corpus. A 2,000-file smoke in the default pytest run SHALL assert a proportional threshold. The 200 records/s assertion SHALL NOT be relaxed.

#### Scenario: Perf test prints throughput
- **WHEN** `pytest -m perf` runs the NFR-002 case
- **THEN** the measured records per second are printed

#### Scenario: Twenty-thousand file corpus meets the gate
- **WHEN** `pytest -m perf tests/perf/test_ingest_throughput.py` ingests a 20,000-file synthetic `.txt` corpus with heuristic cards and embeddings disabled
- **THEN** processed file count equals 20,000 and records per second is >= 200

#### Scenario: Default-suite two-thousand file smoke
- **WHEN** the default pytest run executes the unmarked smoke in `tests/perf/test_ingest_throughput.py` on a 2,000-file synthetic corpus
- **THEN** processed file count equals 2,000 and records per second meets the proportional threshold of 200 records/s
