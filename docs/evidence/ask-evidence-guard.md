# Ask evidence guard

Branch: `cursor/fix-ask-evidence-guard-e142`.
OpenSpec change: `fix-ask-evidence-guard`.
Base: `e95ae2ea12ba937e0b4086b3d30c2e833a77e65e`.

Vector-only hash hits with `raw_score` 0.0 no longer count as ask evidence.
Missing or failed chat exits 3 with `provider_unavailable` and a partial
evidence packet. Search ranking is unchanged. ADR 0011.

## OpenSpec (on the PR head, before archive)

```text
$ openspec --version
2.2.0

$ openspec validate fix-ask-evidence-guard --strict
Change 'fix-ask-evidence-guard' is valid
```

## Tests on base (must fail)

On `e95ae2ea`, offline fused search of `ZZZXQ_NO_EVIDENCE_TOKEN_12345` returns
vec_card hits with `raw_score` 0.0; `ask --provider fake --offline --json`
sets `insufficient_evidence` false and cites E1–E3. `ask` without a provider
concatenates snippets into `Answer.text`.

```text
SEARCH hits 3
 hit id 7 score 0.01639344262295082 lanes {'vec_card': {'rank': 1, 'raw_score': 0.0, ...}}
ASK insufficient False
ASK text[:200] 'The retrieved records support this answer [E1] [E2] [E3].'
NO PROVIDER insufficient False
NO PROVIDER text[:300] 'sounds good, thanks\nThe manifest [restore] timeout is a common topic...'
```

## Tests after the fix

```text
$ python3 -m pytest -q \
    tests/unit/test_ask_sufficiency.py \
    tests/unit/test_ask_no_provider.py \
    tests/integration/test_ask_injection.py \
    tests/unit/test_degrade.py::test_nfr_007_provider_failures_degrade \
    --no-cov
......                                                                   [100%]
6 passed
```

Full default pytest: 246 passed, coverage 91.82% (>= 85%).
`openspec validate fix-ask-evidence-guard --strict`: Change is valid.

## PR head CI

- PR: https://github.com/drkwv34/lodestone-kb/pull/20
- Head SHA: `cfcbf657bd31bfcf56cf591e10e99b67d3a7c1d8`
- Run: https://github.com/drkwv34/lodestone-kb/actions/runs/46551021371
- Conclusion: success (10/10 jobs, including `test (macos-latest, 3.12)`)

## Merge

```text
$ git merge --no-ff cursor/fix-ask-evidence-guard-e142 -m "Merge pull request #20 from drkwv34/cursor/fix-ask-evidence-guard-e142"
Merge made by the 'ort' strategy.
```

Merge commit: `77c8602f30a00c86b337c846c333cc01bc8437d1`
Author and committer: Christian Agila `<87576768+drkwv34@users.noreply.github.com>`
Message is exactly one line: `Merge pull request #20 from drkwv34/cursor/fix-ask-evidence-guard-e142`

## Archive (on main)

```text
$ openspec archive fix-ask-evidence-guard --yes
Task status: ✓ Complete

Specs to update:
  mcp-ask: update
Applying changes to openspec/specs/mcp-ask/spec.md:
  + 1 added
  ~ 2 modified
Totals: + 1, ~ 2, - 0, → 0
Specs updated successfully.
Change 'fix-ask-evidence-guard' archived as '2026-12-01-fix-ask-evidence-guard'.

$ openspec validate --all --strict
✓ spec/beir-adapter
✓ spec/bench-agentic-advise
✓ spec/bench-formats-synth
✓ spec/chunkers-sources
✓ spec/docs-packaging
✓ spec/fusion-search
✓ spec/hardening
✓ spec/lexical-search
✓ spec/mcp-ask
✓ spec/mcp-container
✓ spec/providers-distillation
✓ spec/repository-gates
✓ spec/rerank-sdk-cli
✓ spec/threads-bursts
✓ spec/vector-lanes
✓ spec/workspace-foundation
Totals: 16 passed, 0 failed (16 items)
```
