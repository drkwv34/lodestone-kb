# Tasks

## 1. Docs alignment

- [x] 1.1 Add `pip install build` before `python -m build` in the
      "Verify a candidate locally" shell block in `docs/RELEASE.md`, keep
      `lodestone_kb-0.1.0rc1-py3-none-any.whl`, and verify the block still
      names that wheel.
- [x] 1.2 State in README and CONTRIBUTING that `build` is in the `[dev]`
      extra (README clone install stays `pip install -e '.[vec]'`;
      CONTRIBUTING stays `pip install -e '.[dev,vec]'` then
      `python -m build`) and verify both files mention `[dev]` and `build`.

## 2. Docs test

- [x] 2.1 Add `test_release_verify_candidate_installs_build` in
      `tests/e2e/test_docs_packaging.py` that extracts the "Verify a
      candidate locally" shell block and asserts a `pip install` providing
      `build` precedes `python -m build`; verify it fails on unfixed
      RELEASE.md and passes after 1.1.

## 3. Evidence and gates

- [x] 3.1 Record failing-on-base and passing-after output plus the
      README-venv manual check in
      `docs/evidence/release-build-prereqs.md` and add a
      `docs/PROGRESS.md` row.
- [x] 3.2 Run `openspec validate document-release-build-prereqs --strict`,
      `ruff check .`, `ruff format`, `mypy --strict src`,
      `lint-imports --config importlinter.ini`,
      `python scripts/check_modules.py`, and
      `pytest -q --cov=src/lodestone --cov-report=term-missing --cov-fail-under=85`;
      verify all pass.

## Workflow follow-up

- Archive the change on `main` after merge.
- Run `ruff format` after archive before pushing.
- Confirm main CI is green on the post-archive push.
