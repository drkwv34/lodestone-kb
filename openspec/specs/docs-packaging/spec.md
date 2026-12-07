# docs-packaging Specification

## Purpose

Publish accurate user guides, an offline first-search walkthrough, verified
wheel packaging, and labelled benchmark findings so a local install is usable
without paid APIs.

## Requirements

### Requirement: NFR-013 offline quickstart
The system SHALL provide `examples/quickstart.sh` that initialises a workspace,
registers a files source, syncs with `--offline`, and searches
`ERR_MANIFEST_TIMEOUT` without network or paid APIs. CI SHALL run the script.

#### Scenario: Quickstart script runs offline
- **WHEN** `examples/quickstart.sh` executes in a temporary directory with
  `lodestone` on PATH and no network
- **THEN** it exits 0 and the search output includes `ERR_MANIFEST_TIMEOUT`

### Requirement: NFR-016 user docs and link check
The repository SHALL contain README plus `docs/quickstart.md`,
`docs/concepts.md`, `docs/connectors.md`, `docs/mcp.md`, `docs/bench.md`,
`docs/privacy.md`, and `docs/faq.md`. CI SHALL check internal links in README
and those pages; external URLs MAY be skipped or mocked.

#### Scenario: Required pages exist and internal links resolve
- **WHEN** the docs link check runs over README and the required user guides
- **THEN** each required page exists and every relative markdown link resolves
  to a file in the repository

### Requirement: NFR-014 semver and module-size policy
Public Python, MCP, and JSON schemas SHALL follow semver. Deprecations SHALL
warn for one minor version before removal. Each Python module under `src/`,
`tests/`, and `scripts/` SHALL stay at or below 500 lines, enforced by the
existing module-size lint.

#### Scenario: Policy documented and modules stay under the cap
- **WHEN** contributors read the compatibility policy and CI runs the
  module-size lint
- **THEN** the policy states semver plus one-minor deprecation warnings, and
  every gated Python module is at most 500 lines

### Requirement: Verified wheel and sdist install
CI SHALL build a wheel and sdist, install `dist/*.whl` into a clean virtual
environment, and run the CLI (`init`, `doctor`, or equivalent smoke).

#### Scenario: Clean venv installs the wheel
- **WHEN** CI builds distributions and installs `dist/*.whl` into a new venv
- **THEN** the `lodestone` CLI runs successfully from that venv

### Requirement: Benchmark findings stay honest
`docs/benchmarks/` SHALL include synthetic offline results that were actually
measured, plus labelled instructions for real-embedder runs. When provider
keys are absent, `docs/benchmarks/FINDINGS.md` SHALL say
`status: not run - needs keys` for the real-embedder run. Numbers SHALL NOT
be invented. FINDINGS SHALL include a hypothesis table H1–H5 with status
held, not held, or not tested, citing only numbers from a run in this
workspace or already committed files.

#### Scenario: Real-embedder status is explicit
- **WHEN** `docs/benchmarks/FINDINGS.md` is read and no provider keys were
  available
- **THEN** the real-embedder section contains `status: not run - needs keys`
  and synthetic numbers match a recorded command transcript

#### Scenario: Hypotheses H1–H5 are labelled
- **WHEN** `docs/benchmarks/FINDINGS.md` is read
- **THEN** each of H1–H5 is marked held, not held, or not tested with a
  citation to committed numbers or an explicit not-tested reason

### Requirement: Package version 0.1.0rc1 and CLI --version
The installed package version SHALL be `0.1.0rc1`. `lodestone --version`
SHALL print that same version string.

#### Scenario: CLI version matches package metadata
- **WHEN** `lodestone --version` runs against an installed wheel or
  editable install
- **THEN** the printed version equals `importlib.metadata.version("lodestone-kb")`
  and both equal `0.1.0rc1`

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

### Requirement: Slack export helper accepts -o
The Slack export example SHALL accept `-o` as an alias of `--out`. Both forms SHALL write the same JSONL. `--help` SHALL list `-o`. `docs/connectors.md` SHALL document `-o`.

#### Scenario: Short out flag writes JSONL
- **WHEN** `examples/slack_export_to_jsonl.py` runs on the Slack export fixture with `-o PATH` and again with `--out PATH`
- **THEN** both exit 0 and each path contains valid FR-011 JSONL

#### Scenario: Help lists the short alias
- **WHEN** the example is invoked with `--help`
- **THEN** the help text includes both `-o` and `--out`

### Requirement: Local candidate verification installs build tools
The "Verify a candidate locally" shell block in `docs/RELEASE.md` SHALL
install a package that provides the `build` module before `python -m build`.
The block SHALL still install the wheel named
`lodestone_kb-0.1.0rc1-py3-none-any.whl`. README and CONTRIBUTING SHALL
state how a clone obtains that tool.

#### Scenario: Install step precedes python -m build
- **WHEN** the fenced shell block under "Verify a candidate locally" in
  `docs/RELEASE.md` is read
- **THEN** a `pip install` line that provides `build` (the `build` package
  or the `[dev]` extra) appears before `python -m build`, and the block
  names `lodestone_kb-0.1.0rc1-py3-none-any.whl`

#### Scenario: README and CONTRIBUTING name the same extras
- **WHEN** README.md and CONTRIBUTING.md are read
- **THEN** README clone install stays `pip install -e '.[vec]'` and
  CONTRIBUTING keeps `pip install -e '.[dev,vec]'` with `python -m build`,
  and both mention that `build` is in the `[dev]` extra

