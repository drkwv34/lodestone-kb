# CLI flags

Root flags live on `lodestone` itself and are stored for subcommands:

```sh
lodestone --json search "ERR_MANIFEST_TIMEOUT"
lodestone --offline search "ERR_MANIFEST_TIMEOUT"
lodestone --project default search "ERR_MANIFEST_TIMEOUT"
lodestone --db /path/to/index.db search "ERR_MANIFEST_TIMEOUT"
```

`--json`, `--offline`, `--project`, and `--db` are also accepted after the
subcommand (`lodestone search --json QUERY`). A local option wins when it is
present on the command line.

`--db` overrides `workspace.db_path` after `lodestone.toml` is loaded. Relative
paths resolve against the process working directory.

`--version` still prints the package version and exits 0.
