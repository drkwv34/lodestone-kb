# Proposal

## Why

A pending PyPI trusted publisher is already configured for project
`lodestone-kb` (owner `drkwv34`, workflow `release.yml`, environment
`pypi`). The tree still ships a tag-only draft GitHub Release and tells
users the package is not on PyPI. The remaining gap is the publish job
plus install docs so a maintainer tag can release without embedding a
token.

## What Changes

- Extend `.github/workflows/release.yml` to run on `v*` tags **or** a
  published GitHub Release, build sdist + wheel, and publish with
  `pypa/gh-action-pypi-publish` using OIDC (`id-token: write`) and
  environment `pypi`.
- Keep the existing draft GitHub Release on tag pushes so artifacts stay
  reviewable; republish on `release: published` is idempotent
  (`skip-existing`).
- Document `pip install lodestone-kb` as the user install in README (and
  matching guides). Source / editable install remains the contributor path.
- Update `docs/RELEASE.md`, FAQ, and architecture notes that currently
  forbid a PyPI job. This change does **not** tag, create a GitHub
  Release, or upload to PyPI.

## Capabilities

### New Capabilities

- (none)

### Modified Capabilities

- `docs-packaging`: release workflow SHALL publish to PyPI via trusted
  publishing; README SHALL document `pip install lodestone-kb`. The
  previous "no PyPI publish step" requirement is replaced.

## Impact

`.github/workflows/release.yml`, README, `docs/RELEASE.md`, `docs/faq.md`,
`docs/quickstart.md`, architecture/bootstrap notes, packaging tests that
assert the workflow contains no `pypi` string, CHANGELOG, PROGRESS,
evidence. No Python runtime API change. No version bump. No tag.
