# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

from tests.e2e.test_lexical_cli import command
from tests.helpers import synced_workspace

FLAGS = ("json", "offline", "project", "db")


def subcommands_from_help() -> list[str]:
    result = subprocess.run(
        ["lodestone", "--help"],  # noqa: S607
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    names: list[str] = []
    in_commands = False
    for line in result.stdout.splitlines():
        if "Commands" in line and "─" in line:
            in_commands = True
            continue
        if in_commands and "╰" in line:
            break
        if not in_commands:
            continue
        match = re.match(r"│ ([a-z][a-z0-9-]*)  ", line)
        if match:
            names.append(match.group(1))
    assert names, result.stdout
    for required in ("who-knows", "recent", "cost", "stats"):
        assert required in names, names
    return names


def leaf_args(name: str, workspace: Path) -> list[str]:
    mapping: dict[str, list[str]] = {
        "mcp": ["--help"],
        "ask": ["Why does restore stall?", "--provider", "fake"],
        "init": [],
        "doctor": [],
        "sync": [],
        "cost": [],
        "get": ["manifest.md"],
        "search": ["ERR_MANIFEST_TIMEOUT"],
        "grep": ["ERR_MANIFEST_TIMEOUT"],
        "who-knows": ["manifest"],
        "recent": ["--limit", "1"],
        "stats": [],
        "reindex": ["--lanes", "fts"],
        "config": ["show"],
        "source": ["list"],
        "bench": ["synth", "--threads", "1", "--out", str(workspace / "bench-synth")],
    }
    return mapping[name]


def flag_argv(flag: str, workspace: Path) -> list[str]:
    if flag == "json":
        return ["--json"]
    if flag == "offline":
        return ["--offline"]
    if flag == "project":
        return ["--project", "default"]
    override = workspace / "override.db"
    source = workspace / ".lodestone" / "index.db"
    if source.is_file() and not override.is_file():
        shutil.copy2(source, override)
    return ["--db", str(override)]


@pytest.fixture(scope="module")
def seed_workspace(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("seed")
    synced_workspace(root)
    return root


@pytest.mark.parametrize("name", subcommands_from_help())
@pytest.mark.parametrize("flag", FLAGS)
def test_fr_051_root_flags_after_subcommand(
    tmp_path: Path, seed_workspace: Path, name: str, flag: str
) -> None:
    workspace = tmp_path / "ws"
    shutil.copytree(seed_workspace, workspace)
    extra = flag_argv(flag, workspace)
    leaf = leaf_args(name, workspace)
    before = command(workspace, *extra, name, *leaf)
    after = command(workspace, name, *leaf, *extra)
    assert before.returncode == 0, before.stderr or before.stdout
    assert after.returncode == 0, after.stderr or after.stdout
    assert after.stdout == before.stdout
    assert after.stderr == before.stderr
