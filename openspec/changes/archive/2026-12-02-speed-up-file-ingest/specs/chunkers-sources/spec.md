# Spec Delta

## MODIFIED Requirements

### Requirement: Structural document sections
The system SHALL implement "FR-015": split Markdown/text on headings then paragraphs, target 400 tokens, maximum 800 tokens, with configurable characters per token and heading paths as titles. Fences SHALL remain intact unless larger than the maximum.

#### Scenario: Nested headings and fenced content
- **WHEN** a document contains nested headings, paragraphs and fenced code
- **THEN** ordered section children retain correct heading paths and source spans, and each chunk satisfies the maximum

#### Scenario: Single-section text has no child
- **WHEN** a `.txt` (or other markdown/text) document yields exactly one section covering the whole file
- **THEN** ingest persists only the parent `doc` record and does not insert a child `section`

### Requirement: Complete incremental sync
The system SHALL implement "FR-014": stable source/ext_id parent identity, SHA-256 of normalized raw text and chunker version/settings, zero record writes for unchanged items, atomic child replacement, tombstones for missing files and purging with --prune.

#### Scenario: Edit, delete and restore
- **WHEN** one file changes, another disappears, and a tombstoned file returns
- **THEN** only changed files are reprocessed, disappeared records become unsearchable, returning files restore, and prune removes tombstoned records and dependent data

#### Scenario: Existing indexes remain searchable after section rewrite
- **WHEN** an index created before the single-section skip is opened and then synced
- **THEN** stored records remain searchable without a rebuild, duplicate single-section children are replaced atomically on the versioned rewrite, and `derived_state` is pending until cards catch up
