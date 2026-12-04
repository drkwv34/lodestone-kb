# Changelog

All notable changes are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
after the first `0.1.0` release. See [docs/RELEASE.md](docs/RELEASE.md).

## [Unreleased]

### Added

- `.github/workflows/release.yml` publishes sdist + wheel to PyPI with
  trusted publishing (`pypa/gh-action-pypi-publish`, OIDC, environment
  `pypi`) on a `v*` tag or a published GitHub Release. README documents
  `pip install lodestone-kb`. See [docs/RELEASE.md](docs/RELEASE.md) and
  [decision 0014](docs/decisions/0014-trusted-pypi-publish.md). This
  changelog entry does not tag or upload.
- `tomlkit` patches only `[[sources]]` / `[[projects]]` so comments and other
  tables survive `source add` / `source remove`.
- Notes plugin records set `metadata.uri` to a `file://` URI, matching the
  files connector. See [docs/connectors.md](docs/connectors.md).
- Bench reports put wall-clock `p50_ms` / `index_seconds` under
  **Timing (non-deterministic)**. `lodestone bench report DIR --check PATH`
  compares the deterministic body. NFR-005 covers retrieval metrics.
- Search `--json` includes raw `snippet` plus `highlights` character offsets.
  Human output bolds matches without wrapping terms in `[brackets]`.
- Root `--json`, `--offline`, `--project`, and `--db` on `lodestone`, inherited
  by subcommands. A local option still wins. `--db` overrides
  `workspace.db_path`. See [docs/cli.md](docs/cli.md) and decision 0012.

### Fixed

- `ask` no longer treats hash vec-only hits with `raw_score` 0 as evidence.
  Nonsense queries refuse with `insufficient_evidence`. Missing or failed chat
  exits 3 (`provider_unavailable`) with a partial evidence packet instead of
  concatenating snippets into the answer.
- `search(explain=True)` emits nested `explain.lanes` so SDK and MCP packets
  validate against `Explain` (`extra="forbid"`).
- Fused search with a kind filter lists the matching member (for example a
  burst) instead of promoting the parent thread.
- Code chunking emits `if`/`for` (and similar) block children under their
  method even when the method is under `target_tokens`, matching FR-016 and
  `tests/fixtures/chunking/figure.json`.
- Log redaction keeps `target_tokens` and `chars_per_token`; `api_key_env`
  still prints `[REDACTED]`.

### Changed

- File ingest commits 256 files per transaction. New single-section documents
  bulk-insert records and FTS, aggregate `term_stats` in memory, and apply one
  document-frequency upsert. Card-only updates no longer rebuild raw FTS.
  Heuristic-card ingest of 20,000 `.txt` files measured 3029.522 records/s
  with `embed.provider="none"`. NFR-002 stays at >= 200 records/s. Schema 5.
  See [decision 0013](docs/decisions/0013-file-ingest-throughput.md).
- `--explain` JSON uses `{lanes, rrf, decay_factor, rerank_score, final}`
  instead of flattening lane names onto the explain object.
- Code chunker version is `code-v2`; the next `sync` rewrites stored `code`
  children whose parent hash still used `code-v1`.

## [0.1.0rc1] - 2026-10-28

Release candidate. Not published to PyPI.

### Added

- `lodestone bench import beir:scifact` converts a local BEIR-format corpus,
  queries, and qrels into markdown documents plus `evalset.v1` (FR-079).
  Default tests use a tiny fixture; optional public-mirror download verifies
  the published SciFact MD5 and is network-marked.
- Dockerfile for the read-only MCP stdio server (`lodestone mcp --offline`)
  and an Ubuntu CI job that runs `docker build` without pushing an image.
- `lodestone --version` prints the package version (`0.1.0rc1`).
- `docs/RELEASE.md` release checklist and later PyPI cut notes.
- Honest H1–H5 hypothesis table in `docs/benchmarks/FINDINGS.md`.

### Changed

- Package version is `0.1.0rc1` (PEP 440). Git tag for this candidate is
  `v0.1.0-rc1`.

## [0.1.0.dev0]

Pre-release development snapshot. Not published to PyPI.

- Local workspace: `lodestone init`, typed TOML, SQLite FTS5, forward
  migrations
- Files and JSONL thread connectors, structural chunking, bursts, distilled
  cards (heuristic and optional LLM)
- Hybrid search (FTS, rare terms, recency, optional vectors), explain,
  rerank, SDK, CLI
- Read-only MCP stdio server and `lodestone ask`
- Offline RAG-strategy benchmark (`synth`, `run`, `report`, `advise`) with
  resume cache
- Plugin connectors, crash-safe ingest, `doctor --deep`
- User guides, offline quickstart script, docs link check, and verified
  wheel + sdist packaging
