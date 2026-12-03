# Tasks

## 1. Tests that fail on the base

- [x] 1.1 Add `tests/unit/test_config_io.py::test_source_add_preserves_comments_and_tables` that writes a commented TOML with an extra table, runs `source add`, and asserts the comment and table remain; verify the test fails on this base.
- [x] 1.2 Add `tests/unit/test_redaction.py::test_chunk_sizes_not_redacted` that asserts `target_tokens` / `chars_per_token` stay visible and `api_key_env` is `[REDACTED]`; verify the test fails on this base.
- [x] 1.3 Add `tests/integration/test_plugin_demo.py::test_notes_uri_populated` that syncs a `*.note` file and asserts `metadata.uri` is a `file://` URI; verify the test fails on this base.
- [x] 1.4 Add `tests/unit/test_bench_report.py::test_deterministic_body_identical_across_runs` that varies only `p50_ms` / `index_seconds` and asserts identical deterministic bodies; verify the test fails on this base.
- [x] 1.5 Add `tests/unit/test_snippet_highlight.py::test_plain_snippet_has_no_brackets` that searches a known term and asserts the snippet text has no `[term]` wrappers; verify the test fails on this base.

## 2. Config registry, redaction, and plugin URI

- [x] 2.1 Add MIT `tomlkit` to project dependencies and rewrite `registry_text` to patch only `[[sources]]` / `[[projects]]`; verify `test_source_add_preserves_comments_and_tables` passes and `pip-licenses` still accepts the tree.
- [x] 2.2 Anchor `observe.scrub` dict keys to `api_key*`, `*secret*`, `*_token`, and exact `token`, excluding `*_tokens` and `chars_per_token`; verify `test_chunk_sizes_not_redacted` passes and existing log redaction tests still pass.
- [x] 2.3 Set notes plugin `metadata.uri` via `Path.resolve().as_uri()`, keep the plugin at most 60 lines, and document the `file://` field in `docs/connectors.md`; verify `test_notes_uri_populated` passes.

## 3. Bench timing and snippet highlights

- [x] 3.1 Move wall-clock `p50_ms` / `index_seconds` (and sibling latency columns) into a "Timing (non-deterministic)" markdown section, exclude it from the deterministic body and `bench report --check`, update the report fixture and `docs/bench.md` for NFR-005 retrieval metrics; verify `test_deterministic_body_identical_across_runs` and `test_fr_076_report_golden_stable` pass.
- [x] 3.2 Parse FTS snippet markers into raw text plus highlight offsets, print human snippets with Rich bold without changing characters, emit `--json` `snippet` plus `highlights`; verify `test_plain_snippet_has_no_brackets` passes.

## 4. Docs, evidence, and gates

- [x] 4.1 Update decision 0003 so registry writes keep comments, add `docs/evidence/config-and-output.md` and a PROGRESS row; verify those files exist.
- [x] 4.2 Run `ruff check .`, `ruff format`, `mypy --strict src`, `lint-imports`, `python scripts/check_modules.py`, `pytest -q --cov=src/lodestone --cov-fail-under=85`, and `openspec validate polish-config-and-output --strict`; verify all pass.

## Workflow follow-up

- Archive `polish-config-and-output` on main after merge as a direct commit.
- Run `ruff format` after archive before pushing main.
- Confirm main CI including macOS is green on the post-archive push.
