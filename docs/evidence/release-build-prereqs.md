# Release local candidate build tools

Branch: `docs/release-build-prereqs`.
OpenSpec change: `document-release-build-prereqs`.
Base: `98e4c78e17ec44944a1b51afd3c4d7fa6d019492` (`main`).

`docs/RELEASE.md` "Verify a candidate locally" now runs `pip install build`
before `python -m build` so a README clone (`pip install -e '.[vec]'`) can
follow the block. Wheel name stays `lodestone_kb-0.1.0rc1-py3-none-any.whl`.
This change does not tag, create a GitHub Release, or upload to PyPI.

## Tests on base (must fail)

Test added against unfixed `docs/RELEASE.md` on
`98e4c78e17ec44944a1b51afd3c4d7fa6d019492`:

```text
$ python -m pytest -q \
  tests/e2e/test_docs_packaging.py::test_release_verify_candidate_installs_build \
  --no-cov
F                                                                        [100%]
=================================== FAILURES ===================================
_________________ test_release_verify_candidate_installs_build _________________

    def test_release_verify_candidate_installs_build() -> None:
        release = (ROOT / "docs/RELEASE.md").read_text(encoding="utf-8")
        block = _release_verify_candidate_shell_block(release)
        lines = [line.strip() for line in block.splitlines() if line.strip() and not line.strip().startswith("#")]
        build_indexes = [index for index, line in enumerate(lines) if "python -m build" in line]
        assert build_indexes, block
        first_build = build_indexes[0]
        preceding = lines[:first_build]
>       assert any(_pip_install_provides_build(line) for line in preceding), block
E       AssertionError: lodestone --version
E         python -m build
E         pip install dist/lodestone_kb-0.1.0rc1-py3-none-any.whl
E         lodestone --version
E         docker build -t lodestone-mcp:0.1.0rc1 .
E
E       assert False
E        +  where False = any(<generator object test_release_verify_candidate_installs_build.<locals>.<genexpr> at 0x7f046cdc8450>)

tests/e2e/test_docs_packaging.py:184: AssertionError
=========================== short test summary info ============================
FAILED tests/e2e/test_docs_packaging.py::test_release_verify_candidate_installs_build
1 failed in 0.56s
```

## Tests after (must pass)

```text
$ python -m pytest -q \
  tests/e2e/test_docs_packaging.py::test_release_verify_candidate_installs_build \
  --no-cov
.                                                                        [100%]
1 passed in 0.16s
```

Local `pytest -q --cov=src/lodestone --cov-fail-under=85`: 342 passed,
6 deselected, 91.85% coverage.
`openspec validate document-release-build-prereqs --strict`: valid.
This change does not tag or upload.

## README venv (skip docker)

Clean venv, `pip install -e '.[vec]'`, then the RELEASE.md block without
`docker build`:

```text
$ python -c "import build"
ModuleNotFoundError: No module named 'build'

$ lodestone --version
0.1.0rc1

$ pip install build
Successfully installed build-1.6.1 packaging-26.4 pyproject_hooks-1.3.3

$ python -m build
Successfully built lodestone_kb-0.1.0rc1.tar.gz and lodestone_kb-0.1.0rc1-py3-none-any.whl

$ pip install dist/lodestone_kb-0.1.0rc1-py3-none-any.whl
Successfully installed lodestone-kb-0.1.0rc1

$ lodestone --version
0.1.0rc1
```

Wheel file: `dist/lodestone_kb-0.1.0rc1-py3-none-any.whl`.
Each command in the skipped-docker block exited 0.

PR: https://github.com/drkwv34/lodestone-kb/pull/29

## OpenSpec (on the PR head, before archive)

```text
$ openspec --version
2.3.0

$ openspec validate document-release-build-prereqs --strict
Change 'document-release-build-prereqs' is valid
```

## Merge and archive

PR: https://github.com/drkwv34/lodestone-kb/pull/29
Head SHA: `b7ff81b6bad0d6d402b142a315f3a4ed9142e0e7`
PR CI: https://github.com/drkwv34/lodestone-kb/actions/runs/47728043765
conclusion: success (10/10 jobs, including macOS)

```text
$ openspec validate document-release-build-prereqs --strict
Change 'document-release-build-prereqs' is valid
```

Local `--no-ff` merge:

```text
Merge pull request #29 from drkwv34/docs/release-build-prereqs
```

Merge SHA: `9878b0df60d5575bfe3bf44fdaeb13b037f6c810`
Archive: `openspec/changes/archive/2026-12-07-document-release-build-prereqs/`
Archive SHA: `183585f6ac2c42528ea099f236b35b61481fb10b`
`openspec validate --all --strict`: 16 passed, 0 failed.
Main post-archive CI: https://github.com/drkwv34/lodestone-kb/actions/runs/47728647836
conclusion: success (10/10 jobs, including macOS, head `2c867447446e93f396db84a59bf19b16b99aba51`)
This change does not tag or upload.

