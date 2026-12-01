# Proposal

## Why

`ask` treats any fused hit as evidence, so the offline hash vec lane (brute-force,
`raw_score` 0.0, not semantic) makes nonsense queries look supported. With no
chat provider, synthesis concatenates those snippets into `Answer.text`, which
violates NFR-007 (error plus partial evidence) and copies untrusted retrieval
into the answer.

## What Changes

- Count a hit as ask evidence only when it has a lexical (or grep/who-knows/recent)
  contribution, or a vector contribution with `raw_score` above the embedder
  threshold (0 for the hash embedder). Vector-only hash hits at or below 0 do
  not count. Search ranking and CLI search output stay unchanged.
- When no usable evidence remains, `ask` returns `insufficient_evidence: true`,
  a refusal string, and no citations.
- When usable evidence exists but chat is missing or the provider fails, `ask`
  raises `provider_unavailable` (CLI exit 3) with a partial evidence packet.
  It MUST NOT copy raw snippets into `Answer.text`. `--provider fake` is
  unchanged.
- Document CLI exit 3 for this path. Note in search docs that `--offline`
  includes the hash vec brute-force lane, which is not the NFR-001 path, and
  that `retrieval.lanes` can drop it.

## Capabilities

### New Capabilities

<!-- none -->

### Modified Capabilities

- `mcp-ask`: FR-053 evidence sufficiency (hash/zero-score vec-only hits are
  not evidence); NFR-007 ask path (no provider or provider failure exits 3
  with a partial evidence packet and no raw-snippet answer); FR-056 injection
  payloads MUST NOT appear in answer text when chat is absent.

## Impact

`lodestone.ask.sufficiency`, `lodestone.ask.pipeline`, `lodestone.ask.synthesis`,
CLI `ask` error mapping, SDK `Lodestone.ask` (raises `ProviderError` instead of
returning a heuristic dump), NFR-007 unit test, architecture 3.11 / CLI exit
notes, ADR 0011. Search, fusion, and hash embedder scoring are not changed.
No schema migration. No coverage or CI gate changes.
