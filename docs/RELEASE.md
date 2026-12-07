# Release checklist

Lodestone versions follow [PEP 440](https://packaging.python.org/en/latest/specifications/pep-0440/)
in package metadata and [semver](https://semver.org/) for public surfaces
after the first `0.1.0` release. See [compatibility.md](compatibility.md).

This tree is **`0.1.0rc1`**. The annotated git tag for that candidate is
**`v0.1.0-rc1`**. Merging the trusted-publisher workflow does **not** tag,
create a GitHub Release, or upload to PyPI. The first upload is a
maintainer action.

## Versioning

| Place | Form | Example |
|---|---|---|
| `src/lodestone/__init__.py` `__version__` | PEP 440 | `0.1.0rc1` |
| Wheel / PyPI name | PEP 440 | `lodestone_kb-0.1.0rc1-py3-none-any.whl` |
| Git tag | `v` + PEP 440 with a hyphen before `rc` | `v0.1.0-rc1` |
| CLI | `lodestone --version` | `0.1.0rc1` |

Hatch reads the version from `__version__`. After `0.1.0`, breaking changes
bump major (or the JSON schema suffix). Deprecations warn for one minor
version before removal.

## Trusted publishing

`.github/workflows/release.yml` runs on:

- a push of a tag matching `v*`
- a GitHub Release moving to **published**

It builds sdist + wheel, opens a **draft** GitHub Release on tag pushes,
and uploads to PyPI with `pypa/gh-action-pypi-publish` using OIDC
(`id-token: write`) and GitHub environment `pypi`. A second run for the
same version is skipped (`skip-existing`). Never put PyPI tokens in git.

The pending trusted publisher is project `lodestone-kb`, owner `drkwv34`,
repository `lodestone-kb`, workflow `release.yml`, environment `pypi`.
See [decision 0014](decisions/0014-trusted-pypi-publish.md).

## Cut a release (maintainer)

1. All Must requirements green; evidence in `docs/evidence/<feature>.md`.
2. `CHANGELOG.md` section matches what actually shipped.
3. `openspec validate --all --strict` passes.
4. Merge to `main` with `git merge --no-ff` after green PR CI (including
   macOS). Archive the OpenSpec change as a direct commit on `main`.
5. Wait for green push CI on that `main` commit, including macOS.
6. Set `__version__` if this cut is not the current string.
7. Create an annotated tag on that commit and push it:

```sh
git tag -a v0.1.0-rc1 -m "Lodestone 0.1.0rc1"
git push origin v0.1.0-rc1
```

The tag triggers `release.yml`. Confirm the `pypi` environment job
succeeds, then install with:

```sh
pip install lodestone-kb
```

Publishing the draft GitHub Release re-runs the workflow; the PyPI job
skips files that already exist.

## Verify a candidate locally

```sh
lodestone --version
pip install build
python -m build
pip install dist/lodestone_kb-0.1.0rc1-py3-none-any.whl
lodestone --version
docker build -t lodestone-mcp:0.1.0rc1 .
```

A clone installed with `pip install -e '.[vec]'` (README) does not include
the `build` module. `pip install build` supplies it. The `[dev]` extra in
`pyproject.toml` also includes `build`, so a CONTRIBUTING venv already has
it. The wheel name stays `lodestone_kb-0.1.0rc1-py3-none-any.whl`. Skip
`docker build` if Docker is not installed.
