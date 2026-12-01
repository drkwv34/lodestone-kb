# Root CLI options

Branch: `cursor/feat-root-cli-options-e142`.
OpenSpec change: `add-root-cli-options`.
Base: `9c5ac1ae381eb1350e5194ae3956a038441a48e5` (main after ask evidence guard).

Root `--json`, `--offline`, `--project`, and `--db` are stored in `ctx.obj`.
Subcommands inherit them; a local option still wins. `--db` overrides
`workspace.db_path`. ADR 0012.

## OpenSpec (on the PR head, before archive)

```text
$ openspec --version
2.2.0

$ openspec validate add-root-cli-options --strict
Change 'add-root-cli-options' is valid
```

## Tests on base (must fail)

On `9c5ac1a`, root `--json` / `--offline` / `--project` / `--db` before
`search` exit 2 (`No such option`).

```text
BASE args=['--json', 'search', 'ERR_MANIFEST_TIMEOUT'] exit=2
No such option: --json (Possible options: --version)
BASE args=['--offline', 'search', 'ERR_MANIFEST_TIMEOUT'] exit=2
No such option: --offline
BASE args=['--project', 'default', 'search', 'ERR_MANIFEST_TIMEOUT'] exit=2
No such option: --project
BASE args=['--db', '.../index.db', 'search', 'ERR_MANIFEST_TIMEOUT'] exit=2
No such option: --db
```

## Tests after the fix

```text
$ python3 -m pytest -q tests/e2e/test_cli_global_flags.py tests/unit/test_cli_inherit.py
....                                                                 [100%]
4 passed

AFTER args=['--json', 'search', 'ERR_MANIFEST_TIMEOUT'] exit=0
AFTER args=['--offline', 'search', 'ERR_MANIFEST_TIMEOUT'] exit=0
AFTER args=['--project', 'default', 'search', 'ERR_MANIFEST_TIMEOUT'] exit=0
AFTER args=['--db', '.../index.db', 'search', 'ERR_MANIFEST_TIMEOUT'] exit=0
```

Full suite: 252 passed, coverage 91.85%.

## PR CI (head `b668d43`)

https://github.com/drkwv34/lodestone-kb/actions/runs/46552698040 — conclusion **success** (10/10 including macOS).

## Merge

`b3a0c5b080f885c11fc3a92a5056c9ea1f34a733` — `Merge pull request #21 from drkwv34/cursor/feat-root-cli-options-e142`
