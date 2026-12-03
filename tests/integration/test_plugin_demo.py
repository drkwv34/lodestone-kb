# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json
from importlib.metadata import EntryPoint
from pathlib import Path

from lodestone.config import Config, Source
from lodestone.ingest.pipeline import sync

DEMO = Path(__file__).resolve().parents[2] / "examples/plugin_demo"


def test_notes_uri_populated(database, tmp_path: Path, monkeypatch) -> None:
    monkeypatch.syspath_prepend(str(DEMO))
    entry = EntryPoint(
        name="notes",
        value="lodestone_plugin_demo:NotesConnector",
        group="lodestone.connectors",
    )
    monkeypatch.setattr(
        "lodestone.connectors.plugins.entry_points",
        lambda group=None: [entry] if group == "lodestone.connectors" else [],
    )
    notes = tmp_path / "notes"
    notes.mkdir()
    note = notes / "hello.note"
    note.write_text("plugin unique token lodestone\n", encoding="utf-8")
    config = Config(sources=[Source(name="notes", kind="notes", path=notes)])
    report = sync(database, config)
    assert report.processed >= 1
    row = database.execute(
        "SELECT metadata_json FROM records WHERE kind='doc' AND ext_id='hello.note'"
    ).fetchone()
    assert row is not None
    metadata = json.loads(row[0])
    uri = str(metadata.get("uri") or "")
    assert uri.startswith("file://")
    assert "hello.note" in uri
