# Spec Delta

## ADDED Requirements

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
