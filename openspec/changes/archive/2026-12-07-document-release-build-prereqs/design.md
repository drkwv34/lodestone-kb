# Design

## Context

See proposal.md. README clone install is `pip install -e '.[vec]'`.
CONTRIBUTING uses `pip install -e '.[dev,vec]'`, and `pyproject.toml`
lists `build` only in the `[dev]` extra. The "Verify a candidate locally"
block in `docs/RELEASE.md` currently starts with `lodestone --version` then
`python -m build`. Existing docs tests live in
`tests/e2e/test_docs_packaging.py`.

## Goals / Non-Goals

**Goals:**
- The RELEASE.md block runs on a README `[vec]` venv after one extra
  install line, without requiring the reader to switch extras first.
- A unit-style docs test extracts that block and fails on the current
  tree.

**Non-Goals:**
- Changing package extras, version, wheel filename, tags, or publish
  workflows.
- Running `python -m build` inside the default pytest suite.

## Decisions

1. **Install `build` with `pip install build` in the RELEASE block.**
   That is the smallest command that makes `python -m build` work on a
   README venv. Alternative: `pip install -e '.[dev,vec]'` in the block;
   rejected because it pulls the whole `[dev]` extra and contradicts the
   README clone extra. Alternative: change README to `.[dev,vec]`;
   rejected because user install from a clone should stay `[vec]`.

2. **Keep CONTRIBUTING on `.[dev,vec]` then `python -m build`.** Add one
   sentence that `[dev]` includes `build`. README stays on `.[vec]` and
   points to `[dev]` / `pip install build` for wheel verification via
   `docs/RELEASE.md`.

3. **Test in `tests/e2e/test_docs_packaging.py`.** Match the existing
   docs-packaging convention rather than adding `tests/docs/`. Parse the
   fenced shell block under "Verify a candidate locally" and assert a
   preceding `pip install` line that names `build` or `.[dev]`.

## Risks / Trade-offs

- [`pip install build` vs already having `[dev]`] → the extra line is
  idempotent; CONTRIBUTING venvs already satisfy it.
- [Block still includes `docker build`] → leave it; the documented
  manual check may skip Docker. The test does not execute the block.

## Migration Plan

Docs-only. Rollback is revert. No schema, version, or tag change.

## Open Questions

None.
