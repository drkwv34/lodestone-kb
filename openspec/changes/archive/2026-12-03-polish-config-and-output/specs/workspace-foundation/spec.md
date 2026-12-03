# Spec Delta

## ADDED Requirements

### Requirement: Log redaction excludes chunk-size keys
Structured log scrubbing SHALL redact dict keys matching `api_key*`, `*secret*`,
`*_token`, or the exact name `token` (case-insensitive), and SHALL leave
`target_tokens`, other `*_tokens` names, and `chars_per_token` unredacted.
`api_key_env` SHALL still become `[REDACTED]`.

#### Scenario: Chunk sizes stay visible
- **WHEN** a log payload contains `target_tokens`, `chars_per_token`, and
  `api_key_env`
- **THEN** the chunk-size fields keep their values and `api_key_env` is
  `[REDACTED]`
