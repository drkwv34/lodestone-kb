# Config show, bench --offline, and vec notice

Branch: `cursor/fix-cli-config-bench-vec-345a`.
OpenSpec change: `fix-config-bench-and-vec-notice`.
Base: `65619f077cfa7ae2f035168152cfd59e8bae0124` (main after `log-ask-llm-cost`).

`config show` keeps numeric chunking keys. `bench run` accepts `--offline`.
After `sync --offline`, fused search does not report a false `vec_chunk`
model/dim mismatch.

## OpenSpec (on the PR head, before archive)

```text
$ openspec --version
2.3.0

$ openspec validate fix-config-bench-and-vec-notice --strict
Change 'fix-config-bench-and-vec-notice' is valid
```

## Tests on unfixed code (must fail)

On main `65619f0`, the three regressions fail as specified.

```text
$ python3 -m pytest -q --no-cov -vv \
  tests/e2e/test_config_show_redaction.py::test_config_show_cli_keeps_chunk_token_fields \
  tests/e2e/test_cli_bench_flags.py::test_bench_run_accepts_offline_flag \
  tests/integration/test_offline_vec_notice.py::test_offline_sync_and_search_has_no_vec_mismatch_notice
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- /usr/bin/python3
cachedir: .pytest_cache
hypothesis profile 'default'
rootdir: /agent/repos/lodestone-kb
configfile: pyproject.toml
plugins: cov-7.1.0, hypothesis-6.170.28, anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 3 items

tests/e2e/test_config_show_redaction.py::test_config_show_cli_keeps_chunk_token_fields FAILED [ 33%]
tests/e2e/test_cli_bench_flags.py::test_bench_run_accepts_offline_flag FAILED [ 66%]
tests/integration/test_offline_vec_notice.py::test_offline_sync_and_search_has_no_vec_mismatch_notice FAILED [100%]

=================================== FAILURES ===================================
________________ test_config_show_cli_keeps_chunk_token_fields _________________

    def test_config_show_cli_keeps_chunk_token_fields(tmp_path: Path) -> None:
        assert command(tmp_path, "init").returncode == 0
        shown = command(tmp_path, "config", "show")
        assert shown.returncode == 0, shown.stderr
        payload = json.loads(shown.stdout)
        chunks = payload["chunks"]
>       assert chunks["target_tokens"] == 400
E       AssertionError: assert '[REDACTED]' == 400

tests/e2e/test_config_show_redaction.py:16: AssertionError
_____________________ test_bench_run_accepts_offline_flag ______________________

    def test_bench_run_accepts_offline_flag(tmp_path: Path) -> None:
        ...
        ran = command(
            tmp_path,
            "bench",
            "run",
            "--corpus",
            str(synth),
            "--out",
            str(out),
            "--offline",
            "--strategies",
            "bm25-chunks",
            "--k",
            "3",
        )
>       assert ran.returncode == 0, ran.stderr + ran.stdout
E       AssertionError: Usage: lodestone bench run [OPTIONS]
E         Try 'lodestone bench run --help' for help.
E         ╭─ Error ──────────────────────────────────────────────────────────────────────╮
E         │ No such option: --offline                                                    │
E         ╰──────────────────────────────────────────────────────────────────────────────╯
E
E       assert 2 == 0

tests/e2e/test_cli_bench_flags.py:30: AssertionError
___________ test_offline_sync_and_search_has_no_vec_mismatch_notice ____________

    def test_offline_sync_and_search_has_no_vec_mismatch_notice(tmp_path: Path) -> None:
        synced_workspace(tmp_path)
        searched = command(tmp_path, "search", "ERR_MANIFEST_TIMEOUT", "--offline")
        assert searched.returncode == 0, searched.stderr
>       assert "model/dim mismatch" not in searched.stdout
E       AssertionError: assert 'model/dim mismatch' not in 'notice: vec...OTHER-42. \n'
E
E         'model/dim mismatch' is contained here:
E           notice: vec_chunk skipped: embeddings model/dim mismatch; reindex --lanes vec

tests/integration/test_offline_vec_notice.py:14: AssertionError
=========================== short test summary info ============================
FAILED tests/e2e/test_config_show_redaction.py::test_config_show_cli_keeps_chunk_token_fields
FAILED tests/e2e/test_cli_bench_flags.py::test_bench_run_accepts_offline_flag
FAILED tests/integration/test_offline_vec_notice.py::test_offline_sync_and_search_has_no_vec_mismatch_notice
============================== 3 failed in 2.00s ===============================
```

## Tests after the fix

```text
$ python3 -m pytest -q --no-cov -vv \
  tests/e2e/test_config_show_redaction.py::test_config_show_cli_keeps_chunk_token_fields \
  tests/e2e/test_cli_bench_flags.py::test_bench_run_accepts_offline_flag \
  tests/integration/test_offline_vec_notice.py::test_offline_sync_and_search_has_no_vec_mismatch_notice
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- /usr/bin/python3
cachedir: .pytest_cache
hypothesis profile 'default'
rootdir: /agent/repos/lodestone-kb
configfile: pyproject.toml
plugins: cov-7.1.0, hypothesis-6.170.28, anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 3 items

tests/e2e/test_config_show_redaction.py::test_config_show_cli_keeps_chunk_token_fields PASSED [ 33%]
tests/e2e/test_cli_bench_flags.py::test_bench_run_accepts_offline_flag PASSED [ 66%]
tests/integration/test_offline_vec_notice.py::test_offline_sync_and_search_has_no_vec_mismatch_notice PASSED [100%]

============================== 3 passed in 2.62s ===============================
```

Full default pytest: 274 passed, coverage 91.80% (>= 85%).
`openspec validate fix-config-bench-and-vec-notice --strict`: Change is valid.

## PR head CI

- PR: https://github.com/drkwv34/lodestone-kb/pull/27
- Head SHA: `7cc9115d4f5105ef5b1df5d119264905a5b10647`
- Run: https://github.com/drkwv34/lodestone-kb/actions/runs/47461699011
- Conclusion: success (10/10 jobs, including macOS 3.12)

## Merge and archive

- Merge: `17bae807208e3ba9dc2512fb053064bde45fd9a8`
  `Merge pull request #27 from drkwv34/cursor/fix-cli-config-bench-vec-345a`
- Archive: `openspec/changes/archive/2026-12-05-fix-config-bench-and-vec-notice`
  commit `28415032a5710337ace69a77ec8cd6398c3de4dd`
- `openspec validate --all --strict` on main after archive: 16 passed, 0 failed

Main post-archive CI: https://github.com/drkwv34/lodestone-kb/actions/runs/47462130989
Conclusion: success (10/10 jobs, including `test (macos-latest, 3.12)`; none cancelled).
