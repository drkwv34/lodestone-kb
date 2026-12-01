# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from lodestone.ask.executor import EvidenceItem
from lodestone.ask.sufficiency import is_supporting_evidence
from lodestone.cli import app
from tests.helpers import synced_workspace

runner = CliRunner(env={"NO_COLOR": "1", "FORCE_COLOR": "0", "TERM": "dumb"})
NO_EVIDENCE = "ZZZXQ_NO_EVIDENCE_TOKEN_12345"


def _item(*, lanes: dict[str, object], score: float = 0.01) -> EvidenceItem:
    return EvidenceItem(
        label="E1",
        record_id=1,
        score=score,
        source="wiki",
        kind="doc",
        title="t",
        uri="",
        snippet="snippet",
        updated_at="",
        packet={"lanes": lanes, "score": score},
    )


def test_vector_only_zero_score_is_not_evidence() -> None:
    vec_zero = _item(lanes={"vec_card": {"rank": 1, "raw_score": 0.0, "score": 0.0}})
    lexical = _item(lanes={"fts_raw": {"rank": 1, "raw_score": 4.2, "score": 4.2}})
    mixed = _item(
        lanes={
            "fts_card": {"rank": 2, "raw_score": 1.0, "score": 1.0},
            "vec_card": {"rank": 1, "raw_score": 0.0, "score": 0.0},
        }
    )
    semantic = _item(lanes={"vec_chunk": {"rank": 1, "raw_score": 0.31, "score": 0.31}})
    assert is_supporting_evidence(vec_zero) is False
    assert is_supporting_evidence(lexical) is True
    assert is_supporting_evidence(mixed) is True
    assert is_supporting_evidence(semantic) is True


def test_no_evidence_token_refuses(tmp_path: Path) -> None:
    config_path = synced_workspace(tmp_path)
    args = [
        "ask",
        NO_EVIDENCE,
        "--provider",
        "fake",
        "--offline",
        "--json",
        "--max-rounds",
        "1",
        "--config",
        str(config_path),
    ]
    asked = runner.invoke(app, args)
    assert asked.exit_code == 0, asked.output
    payload = json.loads(asked.stdout)
    assert payload["insufficient_evidence"] is True
    assert payload["citations"] == []
    searched = runner.invoke(
        app,
        ["search", NO_EVIDENCE, "--offline", "--json", "--config", str(config_path)],
    )
    assert searched.exit_code == 0, searched.output
    hits = json.loads(searched.stdout)["hits"]
    assert hits
    assert any(
        isinstance(hit, dict)
        and any(
            name.startswith("vec_") and float(info.get("raw_score") or 0) <= 0
            for name, info in (hit.get("lanes") or {}).items()
            if isinstance(info, dict)
        )
        for hit in hits
    )
