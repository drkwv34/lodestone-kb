# Spec Delta

## ADDED Requirements

### Requirement: Trusted PyPI publish from release.yml
`.github/workflows/release.yml` SHALL build an sdist and wheel, then publish
them with `pypa/gh-action-pypi-publish` using OIDC (`id-token: write`) and
GitHub environment `pypi`. The workflow SHALL run on tags matching `v*` and
on a published GitHub Release. The workflow SHALL NOT store a PyPI token.

#### Scenario: Release workflow publishes with trusted publisher
- **WHEN** `.github/workflows/release.yml` is read
- **THEN** it triggers on `v*` tags and `release: types: [published]`,
  runs `python -m build`, uses `pypa/gh-action-pypi-publish`, sets
  `id-token: write`, and names environment `pypi`

### Requirement: README documents pip install lodestone-kb
README SHALL document `pip install lodestone-kb` as the user install
command. Contributor source installs MAY remain documented as an
alternative. README SHALL NOT state that PyPI publishing is out of scope.

#### Scenario: README shows the PyPI install command
- **WHEN** README.md is read
- **THEN** it contains `pip install lodestone-kb` as an install command
  and does not list automatic PyPI publishing as out of scope

## MODIFIED Requirements

### Requirement: Changelog and release checklist
`CHANGELOG.md` SHALL follow Keep a Changelog and include a `0.1.0rc1`
section listing shipped work. `docs/RELEASE.md` SHALL describe how to tag
a release, how semver applies after `0.1.0`, and that a matching tag or
published GitHub Release publishes to PyPI through the trusted publisher
on `release.yml`. Merging this change SHALL NOT tag, create a GitHub
Release, or upload artifacts to PyPI.

#### Scenario: Release docs exist without a publish step
- **WHEN** `CHANGELOG.md` and `docs/RELEASE.md` are read
- **THEN** the changelog has a `0.1.0rc1` section and the release guide
  states that tagging `v*` or publishing a GitHub Release uploads to PyPI
  via OIDC, and that the first upload is a maintainer action not performed
  by merging this change
