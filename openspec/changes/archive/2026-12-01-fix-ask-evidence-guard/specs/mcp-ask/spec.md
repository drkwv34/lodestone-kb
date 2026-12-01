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

### Requirement: FR-056 untrusted content handling
The system SHALL implement "FR-056": retrieved text is placed inside
`<evidence id=..>` blocks with an instruction-hierarchy note; planner tool
arguments are restricted to the allow-list; a prompt-injection fixture in a
document MUST NOT alter tool selection when using a rule-based FakeLLM stub,
and MUST NOT change the tool-call or output contract. Retrieved injection
text MUST NOT be copied into answer text when chat is missing or fails.

#### Scenario: Ten injection payloads stay data
- **WHEN** each of ten injection payloads is indexed and asked about with a
  rule-based FakeLLM
- **THEN** planned tools stay on the allow-list, citations still map only to
  retrieved ids, and the output contract (text, citations, insufficient_evidence)
  is unchanged in shape

#### Scenario: Injection text never in answer without chat
- **WHEN** an injection fixture is indexed and `ask` runs without a chat
  provider (or the provider fails)
- **THEN** the process exits 3 with `provider_unavailable` and a partial
  evidence packet, and the injection payload does not appear in answer text

## ADDED Requirements

### Requirement: NFR-007 ask provider unavailability
When usable evidence exists and chat is missing or the chat provider fails,
`ask` SHALL NOT synthesise from raw snippets. It SHALL return error
`provider_unavailable` with a partial evidence packet. The CLI SHALL exit 3.
`--provider fake` SHALL keep synthesising as today.

#### Scenario: Missing chat returns error with evidence
- **WHEN** `ask` has usable evidence and no chat provider or API key
- **THEN** the CLI exits 3, the payload names `provider_unavailable`, a
  partial evidence packet is included, and answer text does not contain
  retrieved snippets
