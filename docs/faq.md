# FAQ

## Does Lodestone require embeddings or an LLM?

No. `--offline` (or `offline = true`) uses heuristic cards and a
deterministic hash embedder. Search, grep, MCP (without rerank), and several
bench strategies run with no network.

## Is the hash embedder semantic?

No. It is a 256-d feature hash for tests and offline demos. Bench reports
state "hash embedder is not semantic" when it is used. Use an
OpenAI-compatible embedder for semantic claims. `--offline` search still
includes that vec brute-force lane; it is not the NFR-001 lexical path.
Set `retrieval.lanes` to omit `vec_card` / `vec_chunk` if you want
lexical-only ranking. `ask` does not treat hash vec-only hits with
`raw_score` 0 as evidence.

## What happens if ask has no chat provider?

Exit 3 (`provider_unavailable`) plus a partial evidence packet. Raw
snippets are not copied into answer text. Use `--provider fake` for a
local synthesis stub.

## Where do API keys go?

Environment variables named by `api_key_env` in TOML. Literal keys in config
are rejected. `config show` redacts secret fields. Runtime overrides:
`LODESTONE_LLM_API_KEY` and `LODESTONE_EMBED_API_KEY`.

## How do I point chat at Cerebras, OpenAI, or Ollama?

Copy a snippet from [providers.md](providers.md). Lodestone speaks
OpenAI-compatible HTTP only (`base_url`, `model`, `api_key_env`). Optional
`json_mode` maps to `response_format: json_object`. There are no
provider-specific clients.

## Can I publish to PyPI from CI?

Yes. `.github/workflows/release.yml` builds wheel + sdist on a `v*` tag or
a published GitHub Release, then uploads with PyPI trusted publishing
(OIDC, environment `pypi`). It also opens a **draft** GitHub Release on
tag pushes. No PyPI token is stored in git. Tagging is a maintainer
action; see [RELEASE.md](RELEASE.md).

## How stable is the public API?

Version `0.1.0rc1` is a release candidate. After `0.1.0`, the SDK, MCP tool
schemas, and `*.v1` JSON schemas follow semver. Deprecations warn for one
minor version before removal. See [compatibility.md](compatibility.md).

## Windows?

CI runs a smoke subset on Windows (`pytest tests/e2e -k smoke`). The POSIX
quickstart script is Linux/macOS. PowerShell venv activation:
`.venv\Scripts\Activate.ps1`.
