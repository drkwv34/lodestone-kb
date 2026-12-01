# Design

## Context

See proposal.md. `run_ask` treats any normalised hit as evidence. Offline
`--offline` search fuses the hash vec brute-force lane; those hits carry
`lanes.vec_* .raw_score == 0.0` and a positive RRF score, so a nonsense token
still synthesises. `synthesise(chat=None)` and the `ProviderError` handler
call `heuristic_answer`, which concatenates snippets into `Answer.text`.
NFR-007 already requires ask to error with partial evidence. ADR 0011 records
the evidence rule. Search docs must note that `--offline` hash vec is not the
NFR-001 lexical path.

## Goals / Non-Goals

**Goals:**
- Filter ask evidence by lane kind and vector `raw_score` vs embedder
  threshold (0 for hash) without changing search ranking.
- Refuse with `insufficient_evidence` when nothing usable remains.
- On missing/failed chat, raise `ProviderError("provider_unavailable")` with
  an evidence packet; CLI exit 3; no snippet dump in answer text.
- Keep `--provider fake` on the existing synthesis path.

**Non-Goals:**
- Changing hash embedder math, vec backends, fusion, or search CLI output.
- Raising the NFR-001 lexical p95 path (lexical-only `retrieval.lanes`).
- New providers, schema migrations, or coverage/CI gate changes.

## Decisions

1. **Evidence lives in `ask.sufficiency`.** A hit supports the answer if any
   non-vector lane contributed, or a `vec_card`/`vec_chunk` lane has
   `raw_score` strictly greater than the threshold (0.0 for hash). Inspect
   `packet["lanes"]` (fallback `explain.lanes`). Alternative: drop hash vec
   from default `retrieval.lanes`; rejected because search demos still want
   the lane and the bug is ask-specific.

2. **Refuse before synthesis.** `run_ask` applies the filter after
   `normalise`. Empty usable set returns refusal text, empty citations,
   `insufficient_evidence=true`. Alternative: synthesise then strip; rejected
   because FakeLLM would still cite E1..En from zero-score vec hits.

3. **No heuristic snippet dump.** `synthesise` requires a chat client when
   items exist. Missing chat or `ProviderError` from complete() becomes
   `ProviderError("provider_unavailable", evidence=packets)`. SDK `ask`
   propagates it. CLI `ask` prints `{error, evidence}` (JSON) or an error
   line plus the packet (human) and exits 3. Alternative: keep
   `heuristic_answer` as a fallback; rejected — that is the injection leak.

4. **`--provider fake` unchanged.** `make_chat(..., provider="fake")` still
   returns `FakeLLM`. Empty FakeLLM output does not fall back to concatenating
   snippets.

5. **Docs and ADR.** Architecture 3.11 states the evidence filter and the
   exit-3 packet. Search/concepts note that `--offline` hash vec brute-force
   is not NFR-001; users drop it via `retrieval.lanes`. Record the threshold
   rule in `docs/decisions/0011-ask-evidence-guard.md`.

## Risks / Trade-offs

- [Genuine weak semantic hits with `raw_score` <= 0 are refused] → intended
  for hash; real embedders with positive cosine still count.
- [SDK `ask` now raises instead of returning a snippet dump] → **BREAKING**
  for callers that swallowed the heuristic text; matches NFR-007.
- [Existing `test_nfr_007_provider_failures_degrade` asserts snippet text] →
  update it to expect the error-plus-packet contract.

## Migration Plan

No SQLite migration. Deploy is a library bump. Rollback is revert. Callers of
`Lodestone.ask` without a provider must handle `ProviderError`.
