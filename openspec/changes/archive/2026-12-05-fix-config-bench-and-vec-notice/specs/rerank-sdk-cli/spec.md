# Spec Delta

## ADDED Requirements

### Requirement: Config show keeps chunk token fields
`lodestone config show` SHALL redact `api_key_env` and other secret fields as `[REDACTED]` and SHALL NOT redact numeric chunking or tokenization keys such as `target_tokens`, `max_tokens`, and `chars_per_token`.

#### Scenario: CLI keeps chunk token fields
- **WHEN** `lodestone config show` runs on a default workspace
- **THEN** JSON `chunks.target_tokens`, `chunks.max_tokens`, and `chunks.chars_per_token` are numbers and `api_key_env` values remain `[REDACTED]`
