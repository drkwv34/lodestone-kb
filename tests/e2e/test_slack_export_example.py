# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
EXPORT = ROOT / "tests/fixtures/slack_export"
SCRIPT = ROOT / "examples/slack_export_to_jsonl.py"


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603
        [sys.executable, str(SCRIPT), *args],
        check=False,
        capture_output=True,
        text=True,
    )


def _jsonl(path: Path) -> list[object]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def test_short_out_flag_writes_jsonl(tmp_path: Path) -> None:
    help_text = _run("--help")
    assert help_text.returncode == 0, help_text.stderr
    assert "-o" in help_text.stdout
    assert "--out" in help_text.stdout
    short_out = tmp_path / "short.jsonl"
    long_out = tmp_path / "long.jsonl"
    short = _run(str(EXPORT), "-o", str(short_out))
    long = _run(str(EXPORT), "--out", str(long_out))
    assert short.returncode == 0, short.stderr
    assert long.returncode == 0, long.stderr
    short_rows = _jsonl(short_out)
    long_rows = _jsonl(long_out)
    assert short_rows
    assert short_rows == long_rows
    for row in short_rows:
        assert isinstance(row, dict)
        assert "thread_id" in row
        assert isinstance(row["messages"], list)
