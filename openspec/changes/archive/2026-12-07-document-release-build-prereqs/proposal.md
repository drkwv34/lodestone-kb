# Proposal

## Why

`docs/RELEASE.md` section "Verify a candidate locally" runs `python -m build`
as the first packaging step. A clone installed per the README
(`pip install -e '.[vec]'`) does not include the `build` module, so that
block fails with `No module named build`. The local verification steps
must work on that venv without implying a different extra.

## What Changes

- Add an install step that provides the `build` packaging tool in the
  "Verify a candidate locally" shell block of `docs/RELEASE.md` before
  `python -m build` (for example `pip install build`, which matches the
  `build` package already listed in the `[dev]` extra in `pyproject.toml`).
- Keep the documented wheel name `lodestone_kb-0.1.0rc1-py3-none-any.whl`.
- Align README and CONTRIBUTING so a reader can tell which extra supplies
  `build` versus the README clone extra `[vec]`.
- Add a docs-packaging test that extracts that shell block and asserts an
  install step providing `build` precedes `python -m build`.
- Do not change the package version, create or move tags, or publish.

## Capabilities

### New Capabilities

<!-- none -->

### Modified Capabilities

- `docs-packaging`: local candidate verification SHALL install a tool that
  provides the `build` module before running `python -m build`, and SHALL
  keep the documented wheel name `lodestone_kb-0.1.0rc1-py3-none-any.whl`.

## Impact

`docs/RELEASE.md`, README, CONTRIBUTING, `tests/e2e/test_docs_packaging.py`,
`docs/evidence/release-build-prereqs.md`, and a `docs/PROGRESS.md` row.
No runtime code, version, extras, tags, or publish workflow changes.
