# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path

from lodestone.config import Config, Source
from lodestone.ingest.pipeline import sync


def test_txt_single_section_no_child(database, tmp_path: Path) -> None:
    root = tmp_path / "docs"
    root.mkdir()
    (root / "note.txt").write_text("plain heading-less body token\n", encoding="utf-8")
    config = Config(sources=[Source(name="docs", kind="files", path=root)])
    assert sync(database, config).processed == 1
    rows = list(database.execute("SELECT kind, parent_id, ext_id FROM records ORDER BY id"))
    assert [(kind, parent_id) for kind, parent_id, _ext in rows] == [("doc", None)]
    assert rows[0][2] == "note.txt"
    assert database.execute("SELECT count(*) FROM records WHERE kind='section'").fetchone() == (0,)


def test_fr_015_multi_heading_still_emits_section_children(database, tmp_path: Path) -> None:
    root = tmp_path / "docs"
    root.mkdir()
    (root / "guide.md").write_text("# Guide\nintro\n## Install\nsteps\n", encoding="utf-8")
    config = Config(sources=[Source(name="docs", kind="files", path=root)])
    assert sync(database, config).processed == 1
    children = list(
        database.execute(
            "SELECT kind, seq, title FROM records WHERE parent_id IS NOT NULL ORDER BY seq"
        )
    )
    assert [row[0] for row in children] == ["section", "section"]
    assert [row[2] for row in children] == ["Guide", "Guide > Install"]
