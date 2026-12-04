# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path

from lodestone.config import Config, Embed, Retrieval, Source
from lodestone.ingest.pipeline import FILE_BATCH_SIZE, sync
from lodestone.lanes.fts import search
from lodestone.storage.consistency import deep_errors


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


def test_short_txt_unique_token_ranks_first(database, tmp_path: Path) -> None:
    root = tmp_path / "docs"
    root.mkdir()
    (root / "note.txt").write_text("plain unique_token_zz body\n", encoding="utf-8")
    (root / "other.txt").write_text("unrelated filler text\n", encoding="utf-8")
    config = Config(
        sources=[Source(name="docs", kind="files", path=root)],
        retrieval=Retrieval(lanes=["fts_raw"]),
        embed=Embed(provider="none"),
    )
    sync(database, config)
    row = database.execute(
        "SELECT card_json, card_method, norm_text FROM records WHERE ext_id='note.txt'"
    ).fetchone()
    assert row is not None and row[0] and row[1] == "heuristic" and row[2]
    hits = search(database, "unique_token_zz", kinds=["doc"])
    assert hits[0].ext_id == "note.txt"


def test_nfr_006_three_hundred_file_batch_is_consistent(database, tmp_path: Path) -> None:
    root = tmp_path / "docs"
    root.mkdir()
    count = FILE_BATCH_SIZE + 44
    for index in range(count):
        (root / f"{index}.txt").write_text(
            f"document {index} token_{index % 50}\n", encoding="utf-8"
        )
    config = Config(
        sources=[Source(name="docs", kind="files", path=root)],
        retrieval=Retrieval(lanes=["fts_raw"]),
        embed=Embed(provider="none"),
    )
    report = sync(database, config)
    assert report.processed == count
    assert database.execute("SELECT count(*) FROM records WHERE tombstoned=0").fetchone() == (
        count,
    )
    assert deep_errors(database) == []
    second = sync(database, config)
    assert (second.processed, second.unchanged) == (0, count)
