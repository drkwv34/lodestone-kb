# Tasks

## 1. Evidence filter

- [x] 1.1 Filter ask evidence in `ask/sufficiency.py` so vector-only hits with `raw_score` <= threshold (0 for hash) do not count; lexical, grep, who-knows, and recent hits still count; verify a unit helper treats `vec_card` `raw_score` 0.0 as non-evidence and `fts_raw` as evidence.
- [x] 1.2 Apply the filter in `run_ask` before synthesis; empty usable set returns refusal text, no citations, `insufficient_evidence=true`; verify `tests/unit/test_ask_sufficiency.py::test_no_evidence_token_refuses` (`ask ZZZXQ_NO_EVIDENCE_TOKEN_12345 --provider fake --offline --json` has `insufficient_evidence` true) and that `search` of the same token still returns hits.

## 2. Provider error path

- [x] 2.1 Stop `synthesise` / `run_ask` from concatenating snippets when chat is None or `complete` raises; raise `ProviderError("provider_unavailable")` with a partial evidence packet; `--provider fake` still synthesises; verify `tests/unit/test_ask_no_provider.py::test_missing_key_returns_error_with_evidence` exits 3 with `provider_unavailable` and evidence, and that `test_nfr_007_provider_failures_degrade` expects the error-plus-packet contract.
- [x] 2.2 Map that error in CLI `ask` to exit 3 (JSON `{error, evidence}` when `--json`) and never copy retrieved text into answer text; verify `tests/integration/test_ask_injection.py::test_injection_text_never_in_answer` using `tests/fixtures/injection/`.

## 3. Docs and gates

- [x] 3.1 Record the threshold rule in `docs/decisions/0011-ask-evidence-guard.md`, note CLI exit 3, update architecture 3.11, and note in search docs that `--offline` hash vec brute-force is not NFR-001 (`retrieval.lanes` can drop it); verify ADR number is 0011 and the docs mention exit 3 and `retrieval.lanes`.
- [x] 3.2 Run `openspec validate fix-ask-evidence-guard --strict`, ruff, mypy --strict, import-linter, module-size gate, and pytest with coverage >= 85%.

## Workflow follow-up

- Archive the change on main after merge as a direct commit.
- Do not archive from the feature branch.
