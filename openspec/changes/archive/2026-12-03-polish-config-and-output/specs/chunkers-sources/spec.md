# Spec Delta

## ADDED Requirements

### Requirement: Registry writes keep comments and tables
Source add, remove, and other registry mutations SHALL replace only the
`[[sources]]` and `[[projects]]` arrays. Comments and unrelated tables in the
TOML file SHALL remain.

#### Scenario: Source add preserves comments and tables
- **WHEN** a workspace TOML file with comments and a non-registry table receives
  `source add`
- **THEN** those comments and that table are still present after the write

### Requirement: Plugin notes records expose a file URI
The documented notes plugin SHALL set `metadata.uri` to a `file://` URI for each
discovered `*.note` file, matching the files connector.

#### Scenario: Notes URI is populated
- **WHEN** the notes plugin ingests a `*.note` file
- **THEN** the stored record metadata includes a `file://` URI for that path
