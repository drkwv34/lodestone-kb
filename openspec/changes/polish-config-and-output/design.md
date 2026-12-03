# Design

## Context

See proposal.md for motivation. `registry_text` loads TOML with `tomllib` and
re-emits every key as JSON-style assignments, dropping comments. `observe.scrub`
redacts any dict key matching `key|token|secret|password`, so `target_tokens`
becomes `[REDACTED]`. The notes plugin metadata has `path` and `plugin` only.
`report.md` puts `index_s` and `p50_ms` in the golden body. FTS `snippet()`
uses `'['` / `']'` as highlight markers. tomlkit is MIT and must pass
`pip-licenses --fail-on='GPL;AGPL'`. Modules stay at or below 500 lines.

## Goals / Non-Goals

**Goals:**
- Round-trip unrelated TOML comments and tables through source mutations.
- Secret-shaped log keys redact; chunk-size keys do not.
- Notes records carry `file://` URIs documented beside the files connector.
- Deterministic bench body and `--check` ignore wall-clock columns.
- Search snippet text is the source characters; style and offsets are separate.

**Non-Goals:**
- Preserving comments inside replaced `[[sources]]` / `[[projects]]` rows.
- Changing `config.redact` for `config show` (FR-005 AccessToken glob stays).
- Publishing to PyPI or tagging a release (separate change).
- Altering retrieval ranking or FTS tokenisation.

## Decisions

1. **tomlkit document patch, not a full rewrite.** Parse the existing file,
   replace `sources` and `projects` with arrays of tables built from the
   validated `Config`, dump the document. Alternative: regex-splice arrays;
   rejected as brittle. Alternative: keep `tomllib` round-trip; that is the
   bug. Keep the SPDX line if the original had one; tomlkit preserves
   leading comments.

2. **Secret key match is explicit globs.** Case-insensitive: `api_key*` prefix,
   `*secret*` substring, `*_token` suffix, exact `token`. Exclude names ending
   `_tokens` and exact `chars_per_token` before those rules. Duplicate the
   small predicate in `observe.py` (config and observe cannot import each
   other). Leave `config.redact` unchanged so FR-005 tests keep matching
   `AccessToken`.

3. **Notes URI uses `Path.resolve().as_uri()`.** Same `file://` form as
   `FilesConnector.read`. Stay under the 60-line plugin cap. Document in
   `docs/connectors.md` that plugin items SHOULD set `metadata.uri`.

4. **Timing section is markdown-only for NFR-005.** JSON may still store
   `p50_ms` / `index_seconds` for operators. `deterministic_body()` strips the
   header timestamp line and the `## Timing (non-deterministic)` section.
   `bench report --check PATH` compares that body to the rendered report and
   exits 1 on mismatch. Strategies table drops `index_s`; cost table drops
   latency columns (tokens/usd stay). p95/p99 move with p50 because they are
   wall-clock.

5. **Opaque FTS markers, then strip.** Use ASCII unit/record separators as
   snippet start/end marks, parse offsets, store raw text on `Hit.snippet` and
   `(start, end)` tuples on `Hit.highlights` (default empty). Human CLI prints
   a Rich `Text` with `bold` on those ranges. `--json` serialises raw snippet
   plus `highlights`. Optional `highlights` on evidence.v1 so fused JSON stays
   schema-valid. Grep/vec hits have empty highlights.

## Risks / Trade-offs

- [tomlkit dump reformats whitespace] → Assert comments and `[llm]` (or
  equivalent) tables survive, not byte-identity of the whole file.
- [tomlkit license] → MIT; licenses job already fails on GPL/AGPL only.
- [Rich markup vs tests] → Do not wrap snippet characters; tests read
  `Hit.snippet` / JSON, not ANSI.
- [evidence.v1 optional field] → Not required; empty default; extra still
  forbidden.
- [NFR-005 golden fixture] → Update `tests/fixtures/bench/report.md` to the
  new section layout.

## Migration Plan

1. Add tomlkit, ship snippet and report format changes together.
2. Existing workspaces keep comments on the next `source add`/`remove`.
3. Stored records from the notes plugin gain URIs on the next sync.
4. Rollback is revert; no schema migration.

## Open Questions

None.
