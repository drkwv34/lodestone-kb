# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from tests.e2e.test_lexical_cli import command
from tests.helpers import synced_workspace

QUERY = "ERR_MANIFEST_TIMEOUT"


@pytest.mark.parametrize(
    "prefix",
    [
        ["--json"],
        ["--offline"],
        ["--project", "default"],
        ["--db"],
    ],
)
def test_fr_051_root_flags_before_search(tmp_path: Path, prefix: list[str]) -> None:
    synced_workspace(tmp_path)
    args = list(prefix)
    if prefix == ["--db"]:
        db = tmp_path / "override.db"
        shutil.copy2(tmp_path / ".lodestone" / "index.db", db)
        args = ["--db", str(db)]
    result = command(tmp_path, *args, "search", QUERY)
    assert result.returncode == 0, result.stderr or result.stdout
