# Tasks

## 1. Release workflow

- [x] 1.1 Extend `.github/workflows/release.yml` to trigger on `v*` tags and
      `release: types: [published]`, build sdist + wheel, keep the draft
      GitHub Release on tag pushes, and add a `pypi` job with
      `pypa/gh-action-pypi-publish@release/v1`, `id-token: write`,
      environment `pypi`, and `skip-existing`. Verify
      `python -c` / file read shows those keys and `permissions.id-token`.
- [x] 1.2 Replace `test_release_workflow_has_no_pypi_publish` with a test
      that fails on current main and passes after 1.1 (triggers, build,
      action name, `id-token: write`, environment `pypi`). Verify
      `pytest tests/e2e/test_docs_packaging.py::test_release_workflow_publishes_with_trusted_publisher`.

## 2. Install and release docs

- [x] 2.1 Document `pip install lodestone-kb` as the user install in
      README.md; drop "automatic PyPI publishing are out of scope". Verify
      README contains the pip command and no longer lists PyPI publishing
      as out of scope.
- [x] 2.2 Update `docs/RELEASE.md`, `docs/faq.md`, `docs/quickstart.md`,
      and architecture/bootstrap notes so they describe trusted publishing
      instead of forbidding a PyPI job. Add `docs/decisions/0014-trusted-pypi-publish.md`.
      Verify the release guide names OIDC / environment `pypi` and FAQ no
      longer says the workflow does not publish.
- [x] 2.3 Add a README assertion (same packaging test module) that
      `pip install lodestone-kb` is documented. Verify
      `pytest tests/e2e/test_docs_packaging.py::test_readme_documents_pip_install_lodestone_kb`.

## 3. Changelog and evidence

- [x] 3.1 Add CHANGELOG Unreleased notes, `docs/evidence/pypi-release.md`,
      and a PROGRESS row. Verify those files exist and mention trusted
      publishing without claiming a tag was pushed.
- [x] 3.2 Run `ruff check .`, `ruff format --check .`, `mypy --strict src`,
      `pytest tests/e2e/test_docs_packaging.py -q`, and
      `openspec validate add-pypi-release --strict`. Verify all pass.

## Workflow follow-up

- Do not tag, create a GitHub Release, or upload to PyPI from this change.
- Archive on `main` after the local `--no-ff` merge of the pull request.
