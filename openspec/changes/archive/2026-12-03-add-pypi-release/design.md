# Design

## Context

See proposal.md for motivation. `.github/workflows/release.yml` already
builds wheel + sdist on `v*` tags, uploads artifacts, and opens a **draft**
GitHub Release. `tests/e2e/test_docs_packaging.py::test_release_workflow_has_no_pypi_publish`
asserts the file contains no `pypi` string. README and FAQ say PyPI is out
of scope. A pending trusted publisher already matches this workflow name
and environment `pypi`.

## Goals / Non-Goals

**Goals:**

- One workflow file named `release.yml` (publisher match) that builds and
  publishes on tag or published release.
- OIDC only; environment `pypi`; no stored token.
- Docs and tests describe the new path; existing draft GitHub Release on
  tag push stays.

**Non-Goals:**

- Tagging, creating a GitHub Release, or uploading to PyPI in this change.
- Changing package version (`0.1.0rc1` stays until a maintainer cut).
- TestPyPI, attestation extras, or a second workflow filename.

## Decisions

1. **Keep one `release.yml` and add a `pypi` job.** The pending publisher
   is bound to that filename. Splitting to `publish.yml` would miss the
   registration.
   Alternative: new workflow name — rejected.

2. **Triggers: `push.tags: ['v*']` and `release: types: [published]`.**
   Matches the maintainer setup. Tag push publishes immediately. Later
   converting the draft GitHub Release to published re-runs the job.
   Alternative: tag-only — rejected because the publisher was registered
   for both events.

3. **`skip-existing: true` on `pypa/gh-action-pypi-publish`.** A tag plus
   a later `published` event would otherwise fail on the second upload.
   Alternative: gate the pypi job on `github.event_name == 'push'` —
   rejected; the registered trigger includes published releases.

4. **Draft GitHub Release stays on tag pushes only**
   (`if: github.event_name == 'push'`). Publishing a GitHub Release from
   a `release: published` event would loop. Keep `contents: write` for
   that job; `pypi` job uses `id-token: write` only.

5. **Pin `pypa/gh-action-pypi-publish@release/v1`.** That is the action's
   documented rolling tag for trusted publishing. Do not vendor a PyPI
   token.

6. **Replace the negative packaging test** with assertions on triggers,
   `python -m build`, `pypa/gh-action-pypi-publish`, `id-token: write`,
   and `environment: pypi`. Add a README assertion for
   `pip install lodestone-kb`.

7. **Docs: user install is `pip install lodestone-kb`.** Source clone
   remains the contributor path. FAQ and architecture notes that forbid
   a PyPI job are updated. Decision 0014 records trusted publishing.

## Risks / Trade-offs

- [A `v*` tag immediately publishes] → This change never tags. RELEASE.md
  is explicit that the first upload is a maintainer action.
- [Pending publisher not yet verified] → First real tag is the
  verification; workflow shape matches the registered fields.
- [Draft GitHub Release plus PyPI on the same tag] → Intended: PyPI is
  the install source; GitHub Release stays draft until a human publishes.
- [macOS CI cancelled on main] → Not acceptable; re-run if cancelled.

## Migration Plan

Land on `main` after green PR CI. Do not tag. Maintainer later: set
version if needed, tag `v…`, confirm the `pypi` environment job, then
`pip install lodestone-kb`. Rollback: delete a bad GitHub tag; yank the
PyPI file if already uploaded.

## Open Questions

None.
