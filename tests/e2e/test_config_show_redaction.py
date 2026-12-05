# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json
from pathlib import Path

from tests.e2e.test_lexical_cli import command


def test_config_show_cli_keeps_chunk_token_fields(tmp_path: Path) -> None:
    assert command(tmp_path, "init").returncode == 0
    shown = command(tmp_path, "config", "show")
    assert shown.returncode == 0, shown.stderr
    payload = json.loads(shown.stdout)
    chunks = payload["chunks"]
    assert chunks["target_tokens"] == 400
    assert chunks["max_tokens"] == 800
    assert chunks["chars_per_token"] == 4
    embed = payload["embed"]
    assert embed["api_key_env"] == "[REDACTED]"
    llm = payload.get("llm")
    if isinstance(llm, dict):
        assert llm["api_key_env"] == "[REDACTED]"
