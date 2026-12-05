# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path

from tests.e2e.test_lexical_cli import command


def test_bench_run_accepts_offline_flag(tmp_path: Path) -> None:
    synth = tmp_path / "synth"
    out = tmp_path / "run"
    generated = command(
        tmp_path, "bench", "synth", "--seed", "2", "--threads", "4", "--out", str(synth)
    )
    assert generated.returncode == 0, generated.stderr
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
    assert ran.returncode == 0, ran.stderr + ran.stdout
    assert "No such option: --offline" not in ran.stderr
    assert (out / "report.md").is_file()
