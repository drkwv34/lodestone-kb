# 0011. Ask evidence guard and provider-unavailable exit

## Status

Accepted.

## Context

Offline fused search includes the hash vec brute-force lane. Those hits have
`raw_score` 0.0 (the embedder is not semantic) but a positive RRF score, so
`ask` treated a nonsense query as supported. With no chat provider, synthesis
concatenated retrieved snippets into `Answer.text`, which leaked untrusted
content and did not match NFR-007 (`ask` errors with partial evidence).

## Decision

Vector-only hits count as ask evidence only when their vector `raw_score` is
strictly greater than the embedder threshold (0 for hash). Lexical, grep,
who-knows, and recent contributions still count. Search ranking is unchanged.

When no usable evidence remains, `ask` returns `insufficient_evidence: true`,
a refusal string, and no citations.

When usable evidence exists and chat is missing or fails, `ask` raises
`provider_unavailable`. The CLI exits 3 and emits a partial evidence packet.
It does not copy raw snippets into answer text. `--provider fake` still
synthesises.

`--offline` hash vec brute-force is not the NFR-001 lexical path. Operators
drop it with `retrieval.lanes`.

## Consequences

- `ask ZZZXQ_NO_EVIDENCE_TOKEN_12345 --provider fake --offline --json` refuses.
- `ask` without a chat key exits 3 with `error: provider_unavailable` and
  evidence, including when injection fixtures are the retrieved text.
- SDK `Lodestone.ask` raises `ProviderError` on that path instead of returning
  a heuristic dump.
