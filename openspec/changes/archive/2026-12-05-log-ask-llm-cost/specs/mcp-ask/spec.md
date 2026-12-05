# Spec Delta

## MODIFIED Requirements

### Requirement: FR-053 ask pipeline
The system SHALL implement "FR-053": `ask` runs planner then parallel executor then evidence normalisation then synthesis with numbered citations mapping to evidence ids. When the evidence packet is empty it SHALL refuse to answer and return `insufficient_evidence: true`. Answer text MAY cite only retrieved evidence ids. Vector-only hits whose vector `raw_score` is at or below the embedder threshold (0 for the hash embedder) SHALL NOT count as evidence. Search output SHALL be unchanged.

#### Scenario: Citations map to retrieved ids
- **WHEN** FakeLLM synthesises an answer from a non-empty evidence packet
- **THEN** every citation in the answer text refers to an evidence id that was
  retrieved, and unsupported citation numbers are stripped

#### Scenario: Empty evidence refuses
- **WHEN** no records match the planned tools
- **THEN** the answer has `insufficient_evidence` true and does not invent
  citations

#### Scenario: Hash vector-only hits refuse
- **WHEN** `ask` runs offline with FakeLLM on a token that has no lexical match
  and only hash vec hits whose `raw_score` is at or below 0
- **THEN** the answer has `insufficient_evidence` true, a refusal string, no
  citations, and `search` of the same token still returns those vec hits

#### Scenario: Writable ask logs chat calls
- **WHEN** `ask` completes a synthesis round on a writable database
- **THEN** `llm_log` contains a row for each chat call with tokens, latency, and model

## ADDED Requirements

### Requirement: Ask cost log respects read-only MCP
Ask SHALL insert `llm_log` rows for each chat call when the SQLite connection is writable. The MCP server SHALL keep opening the database read-only and SHALL NOT fail a retrieval tool because `llm_log` cannot be written.

#### Scenario: Read-only database skips llm_log
- **WHEN** ask or MCP uses a read-only SQLite connection
- **THEN** no `llm_log` insert is attempted that would raise, and MCP tools still succeed
