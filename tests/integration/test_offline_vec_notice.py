# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path

from tests.e2e.test_lexical_cli import command
from tests.helpers import synced_workspace


def test_offline_sync_and_search_has_no_vec_mismatch_notice(tmp_path: Path) -> None:
    synced_workspace(tmp_path)
    searched = command(tmp_path, "search", "ERR_MANIFEST_TIMEOUT", "--offline")
    assert searched.returncode == 0, searched.stderr
    assert "model/dim mismatch" not in searched.stdout
    reindexed = command(tmp_path, "reindex", "--lanes", "vec", "--offline")
    assert reindexed.returncode == 0, reindexed.stderr
    again = command(tmp_path, "search", "ERR_MANIFEST_TIMEOUT", "--offline")
    assert again.returncode == 0, again.stderr
    assert "model/dim mismatch" not in again.stdout
    assert "model/dim mismatch" not in again.stderr
