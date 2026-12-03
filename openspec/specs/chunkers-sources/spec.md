# chunkers-sources Specification

## Purpose
Define structural Markdown and code chunks, incremental file synchronization,
source management, project isolation, and environment-based secret configuration.

## Requirements

### Requirement: Structural document sections
The system SHALL implement "FR-015": split Markdown/text on headings then paragraphs, target 400 tokens, maximum 800 tokens, with configurable characters per token and heading paths as titles. Fences SHALL remain intact unless larger than the maximum.

#### Scenario: Nested headings and fenced content
- **WHEN** a document contains nested headings, paragraphs and fenced code
- **THEN** ordered section children retain correct heading paths and source spans, and each chunk satisfies the maximum

#### Scenario: Single-section text has no child
- **WHEN** a `.txt` (or other markdown/text) document yields exactly one section covering the whole file
- **THEN** ingest persists only the parent `doc` record and does not insert a child `section`

### Requirement: Coarse-to-fine code chunks
The system SHALL implement "FR-016" and "FR-010" code kinds with regex tables for py/js/ts/go/java/c/cpp/rs, signature outlines on code_file parents, and code children refined from class/struct through function/method to blocks. Detected blocks under a method SHALL become children even when that method is under `target_tokens`. Outlines SHALL omit block-level symbols.

#### Scenario: Oversized class and method
- **WHEN** a class contains a method whose if/for blocks exceed the chunk target together
- **THEN** deterministic ordered code chunks preserve the original text and enclosing symbol context

#### Scenario: Figure fixture under default limits
- **WHEN** `tests/fixtures/chunking/figure.code` is chunked as Python with default `target_tokens` and `max_tokens`, titled `processor`
- **THEN** the ordered `{title, text}` chunks equal `tests/fixtures/chunking/figure.json`, including `processor > Processor > run > if` and `processor > Processor > run > for`

#### Scenario: Chunker version rewrite
- **WHEN** an already-ingested code file is synced after the code chunker version changes
- **THEN** the parent `content_hash` changes, children are replaced atomically, and `derived_state` is pending until cards/embeddings catch up

### Requirement: Complete incremental sync
The system SHALL implement "FR-014": stable source/ext_id parent identity, SHA-256 of normalized raw text and chunker version/settings, zero record writes for unchanged items, atomic child replacement, tombstones for missing files and purging with --prune.

#### Scenario: Edit, delete and restore
- **WHEN** one file changes, another disappears, and a tombstoned file returns
- **THEN** only changed files are reprocessed, disappeared records become unsearchable, returning files restore, and prune removes tombstoned records and dependent data

#### Scenario: Existing indexes remain searchable after section rewrite
- **WHEN** an index created before the single-section skip is opened and then synced
- **THEN** stored records remain searchable without a rebuild, duplicate single-section children are replaced atomically on the versioned rewrite, and `derived_state` is pending until cards catch up

### Requirement: Source management
The system SHALL implement "FR-004" with source add/list/remove/sync and TOML registry persistence; removing a source SHALL purge records, FTS entries, embeddings and term contributions while retaining correct shared term frequencies.

#### Scenario: Remove one of two sources
- **WHEN** a source is removed
- **THEN** its configuration and project memberships disappear and shared term statistics count only retained records

### Requirement: Project scope
The system SHALL implement "FR-003": named source sets, a configurable default project, and --project scoping for search, sync and source commands. Explicit source filters SHALL intersect the selected project.

#### Scenario: Query isolated projects
- **WHEN** 200 generated queries run across disjoint projects
- **THEN** each result belongs to a source in the selected project, with filters applied before limits

### Requirement: Environment secret overrides
The system SHALL implement "FR-005": LODESTONE_LLM_API_KEY and LODESTONE_EMBED_API_KEY override configured secret environment references at runtime, without persistence; config show SHALL recursively redact keys matching key/token/secret.

#### Scenario: Secret override and safe output
- **WHEN** secret overrides are set and config show or source mutations run
- **THEN** runtime secret lookup sees the override and neither configuration output nor persisted TOML contains its value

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
