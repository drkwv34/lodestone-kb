# Spec Delta

## ADDED Requirements

### Requirement: Bench run accepts offline flag
`lodestone bench run` SHALL accept `--offline`, including when inherited from the root callback, and SHALL NOT exit 2 for that flag. Offline bench SHALL keep using local FakeLLM/hash strategies with no paid APIs.

#### Scenario: Documented offline flag is accepted
- **WHEN** `lodestone bench run --corpus DIR --out DIR --offline` is invoked
- **THEN** the process does not fail with "No such option: --offline"
