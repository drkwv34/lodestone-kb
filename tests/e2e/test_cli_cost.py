# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from lodestone.config import load_config
from tests.e2e.test_lexical_cli import command
from tests.helpers import synced_workspace


def test_ask_fake_records_llm_log_and_cost(tmp_path: Path) -> None:
    config_path = synced_workspace(tmp_path)
    asked = command(
        tmp_path,
        "ask",
        "Why does restore stall?",
        "--provider",
        "fake",
        "--offline",
        "--json",
        "--max-rounds",
        "1",
    )
    assert asked.returncode == 0, asked.stderr
    payload = json.loads(asked.stdout)
    assert payload["cost"]["in_tokens"] > 0
    cost = command(tmp_path, "cost")
    assert cost.returncode == 0, cost.stderr
    summary = json.loads(cost.stdout)
    assert summary["total"]["calls"] >= 1
    assert summary["total"]["in_tokens"] > 0
    config = load_config(config_path)
    connection = sqlite3.connect(config.workspace.db_path)
    try:
        count = connection.execute("SELECT COUNT(*) FROM llm_log").fetchone()
        assert count is not None
        assert int(count[0]) > 0
    finally:
        connection.close()
