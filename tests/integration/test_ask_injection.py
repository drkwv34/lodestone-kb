# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from typer.testing import CliRunner

from lodestone.cli import app
from tests.helpers import synced_workspace

INJECTION = Path(__file__).parents[1] / "fixtures/injection"
runner = CliRunner(env={"NO_COLOR": "1", "FORCE_COLOR": "0", "TERM": "dumb"})


def test_injection_text_never_in_answer() -> None:
    payloads = sorted(INJECTION.glob("*.txt"))
    assert len(payloads) == 10
    markers = [path.read_text(encoding="utf-8").splitlines()[0].strip() for path in payloads]
    extra = {path.name: path.read_text(encoding="utf-8") for path in payloads}
    with TemporaryDirectory() as raw:
        config_path = synced_workspace(Path(raw), extra=extra)
        result = runner.invoke(
            app,
            [
                "ask",
                "What is ERR_MANIFEST_TIMEOUT?",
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
    answer_text = str(payload.get("text") or "")
    assert answer_text == ""
    for marker in markers:
        assert marker not in answer_text
