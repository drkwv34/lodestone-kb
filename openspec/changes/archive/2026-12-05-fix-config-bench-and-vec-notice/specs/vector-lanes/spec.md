# Spec Delta

## MODIFIED Requirements

### Requirement: Model and dimension mismatch
The system SHALL treat embeddings whose model or dimension does not match the active embedder for that lane as missing, emit a notice, and skip that vec lane until `reindex --lanes vec` rebuilds them. A lane SHALL NOT report a model/dim mismatch when it has no stored rows of its own kinds (for example `vec_chunk` while only `vec_card` hash/256 rows exist after `--offline` sync). Offline/hash mode SHALL compare against the hash embedder model and dimension.

#### Scenario: Mismatch notice
- **WHEN** stored embeddings use a different model or dimension than the current embedder
- **THEN** vec lanes are skipped with a notice until reindexed

#### Scenario: Offline hash card rows do not mismatch vec_chunk
- **WHEN** `sync --offline` writes hash/256 card embeddings and no chunk embeddings exist
- **THEN** fused `search` does not emit `vec_chunk skipped: embeddings model/dim mismatch`, and `reindex --lanes vec --offline` leaves that notice absent
