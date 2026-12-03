# Spec Delta

## ADDED Requirements

### Requirement: Deterministic report body excludes wall-clock
`report.md` SHALL place `p50_ms` and `index_seconds` only under a
"Timing (non-deterministic)" section. That section SHALL be omitted from the
deterministic body and from `bench report --check`. NFR-005 SHALL cover
retrieval metrics (recall, MRR, nDCG), not wall-clock latency.

#### Scenario: Deterministic body ignores wall-clock
- **WHEN** two reports differ only in `p50_ms` and `index_seconds`
- **THEN** their deterministic bodies are identical and `--check` succeeds
