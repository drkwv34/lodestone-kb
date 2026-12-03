# Spec Delta

## ADDED Requirements

### Requirement: Search snippets stay unbracketed
Lexical snippets SHALL keep the source characters unchanged. Human search
output SHALL bold matching ranges without inserting markers. `--json` SHALL
emit the raw `snippet` plus `highlights` as character offsets. Square-bracket
term wrappers SHALL NOT appear in the snippet text.

#### Scenario: Plain snippet has no brackets
- **WHEN** a hit matches a query term
- **THEN** `snippet` does not wrap that term in square brackets and JSON
  `highlights` list the match offsets
