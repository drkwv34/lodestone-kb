# 0014. Trusted PyPI publish from release.yml

## Status

Accepted.

## Context

Architecture ADR-011 left PyPI uploads to a manual owner step. The
release-candidate slot shipped `0.1.0rc1` with a tag-triggered draft
GitHub Release and no publish job. A pending PyPI trusted publisher is
now registered for project `lodestone-kb`, owner `drkwv34`, repository
`lodestone-kb`, workflow `release.yml`, environment `pypi`.

## Decision

`.github/workflows/release.yml` publishes sdist and wheel through
`pypa/gh-action-pypi-publish` using OIDC (`id-token: write`) and GitHub
environment `pypi`. Triggers are tags matching `v*` and a published
GitHub Release. Tag pushes still open a draft GitHub Release. No PyPI
token is stored in git. Tagging remains a maintainer action; landing
this workflow does not tag or upload.

This supersedes ADR-011's "no automatic PyPI publishing" note: the
irreversible step is now pushing a `v*` tag (or publishing a GitHub
Release), not a separate twine command.

## Consequences

- `pip install lodestone-kb` is the documented user install.
- A mistaken tag publishes; yank on PyPI if needed.
- Republish of the same version is skipped (`skip-existing`).
