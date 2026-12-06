# CLI flags

Root flags live on `lodestone` itself and are stored for subcommands:

```sh
lodestone --json search "ERR_MANIFEST_TIMEOUT"
lodestone --offline search "ERR_MANIFEST_TIMEOUT"
lodestone --project default search "ERR_MANIFEST_TIMEOUT"
lodestone --db /path/to/index.db search "ERR_MANIFEST_TIMEOUT"
```

`--json`, `--offline`, `--project`, and `--db` are also accepted after every
subcommand (`lodestone who-knows TOPIC --offline --json`,
`lodestone search --json QUERY`). A value after the subcommand has the same
effect as the same value before it. A local option wins when the flag is given
in both positions.

Commands that do not consume a flag still accept it with no extra effect:
`--offline` on `init`, `who-knows`, `recent`, `cost`, and `stats`; `--json` on
`init`, `cost`, and `stats` (`cost` and `stats` already print JSON). Nested
groups from `lodestone --help` take the flags after the leaf
(`lodestone config show --json`, `lodestone source list --offline`,
`lodestone bench synth --json`).

`mcp` is a stdio server. The four flags are accepted after `mcp` and apply if
the server is started; `lodestone mcp --help` is the non-blocking check that
the parser accepts them.

`--db` overrides `workspace.db_path` after `lodestone.toml` is loaded. Relative
paths resolve against the process working directory.

`--version` still prints the package version and exits 0.
