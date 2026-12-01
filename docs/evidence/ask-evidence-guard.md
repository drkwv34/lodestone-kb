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
concatenates snippets into `Answer.text`. `lodestone --json search` is not
part of this change.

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

- PR: (filled after open)
- Head SHA: (filled after push)
- Run: (filled after CI)
- Conclusion: (filled after CI)
