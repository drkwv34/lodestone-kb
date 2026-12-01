# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from lodestone.cli import app
from tests.helpers import synced_workspace

runner = CliRunner(env={"NO_COLOR": "1", "FORCE_COLOR": "0", "TERM": "dumb"})


def test_missing_key_returns_error_with_evidence(tmp_path: Path) -> None:
    config_path = synced_workspace(tmp_path)
    result = runner.invoke(
        app,
        [
            "ask",
            "Why does restore stall?",
            "--offline",
            "--json",
            "--max-rounds",
            "1",
            "--config",
            str(config_path),
        ],
    )
    assert result.exit_code == 3, result.output
    payload = json.loads(result.stdout)
    assert payload["error"] == "provider_unavailable"
    assert payload.get("evidence")
    assert not payload.get("text")
    blob = json.dumps(payload.get("evidence"), default=str)
    assert "ERR_MANIFEST_TIMEOUT" in blob or "manifest" in blob.lower()
