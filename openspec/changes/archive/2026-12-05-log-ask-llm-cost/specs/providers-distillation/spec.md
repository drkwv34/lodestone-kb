# Spec Delta

## MODIFIED Requirements

### Requirement: Cost accounting
The system SHALL implement "FR-026": every LLM call is logged with tokens in/out, latency and model, including chat calls made by `ask` (planner, synthesis, and sufficiency) and `--provider fake`; `lodestone cost` summarises per operation from a configurable price table.

#### Scenario: Totals match the log
- **WHEN** cost is summarised over arbitrary `llm_log` rows
- **THEN** reported totals equal the sum of those rows

#### Scenario: Ask fake provider records llm_log
- **WHEN** `lodestone ask` runs with `--provider fake` against a writable workspace
- **THEN** at least one `llm_log` row is inserted with `in_tokens` greater than 0 and `lodestone cost` reports `total.calls` greater than or equal to 1
