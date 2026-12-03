# PyPI trusted publish

Branch: `feat/pypi-release`.
OpenSpec change: `add-pypi-release`.
Base: post-archive `main` after polish-config-and-output
(`456cab29ec8afc52518751692373487ef1829c5e`).

`.github/workflows/release.yml` builds sdist + wheel on a `v*` tag or a
published GitHub Release and uploads with `pypa/gh-action-pypi-publish`
(OIDC, environment `pypi`). README documents `pip install lodestone-kb`.
This change does not tag, create a GitHub Release, or upload to PyPI.

## OpenSpec (on the PR head, before archive)

```text
$ openspec --version
2.3.0

$ openspec validate add-pypi-release --strict
Change 'add-pypi-release' is valid
```

## Tests on base (must fail)

On the post-archive tree, `release.yml` has no PyPI job and README still
lists automatic PyPI publishing as out of scope.

```text
$ python3 -m pytest -q \
  tests/e2e/test_docs_packaging.py::test_release_workflow_publishes_with_trusted_publisher \
  tests/e2e/test_docs_packaging.py::test_readme_documents_pip_install_lodestone_kb \
  --no-cov
FF                                                                       [100%]
FAILED tests/e2e/test_docs_packaging.py::test_release_workflow_publishes_with_trusted_publisher
FAILED tests/e2e/test_docs_packaging.py::test_readme_documents_pip_install_lodestone_kb
```

`test_release_workflow_publishes_with_trusted_publisher` misses
`pypa/gh-action-pypi-publish`.
`test_readme_documents_pip_install_lodestone_kb` still sees
"automatic PyPI publishing are out of scope".

## Tests after (must pass)

```text
$ python3 -m pytest -q \
  tests/e2e/test_docs_packaging.py::test_release_workflow_publishes_with_trusted_publisher \
  tests/e2e/test_docs_packaging.py::test_readme_documents_pip_install_lodestone_kb \
  --no-cov
..                                                                       [100%]
2 passed in 0.18s
```

Local `pytest -q --cov=src/lodestone --cov-fail-under=85`: 264 passed,
91.65% coverage. `openspec validate add-pypi-release --strict` is valid.
This change does not tag or upload.

## Merge and archive

PR: https://github.com/drkwv34/lodestone-kb/pull/24
Head SHA: `4cc58589656c3e4d033090d977f32c30b969b6f6`
PR CI: https://github.com/drkwv34/lodestone-kb/actions/runs/47011479262
conclusion: success (10/10 jobs, including macOS)

```text
$ openspec validate add-pypi-release --strict
Change 'add-pypi-release' is valid
```

Local `--no-ff` merge:

```text
Merge pull request #24 from drkwv34/feat/pypi-release
```

Merge SHA: `d8ebb7a0ae3d08b273d68e303aee6b50ddb672c1`
Archive: `openspec/changes/archive/2026-12-03-add-pypi-release/`
Archive SHA: `8575ab7425c2a6fab7b9d81de49b57445c6a42d5`
`openspec validate --all --strict`: 16 passed, 0 failed.
Main post-archive CI: https://github.com/drkwv34/lodestone-kb/actions/runs/47012022060
conclusion: success (10/10 jobs, including macOS). No tag, GitHub Release, or PyPI upload was created.
