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
