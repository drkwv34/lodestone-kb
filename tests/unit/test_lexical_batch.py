# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from lodestone.storage.consistency import deep_errors
from lodestone.storage.db import SCHEMA_VERSION, schema_version
from lodestone.storage.lexical import NewRecord, insert_new_records


def test_nfr_006_bulk_insert_keeps_fts_and_term_stats(database) -> None:
    assert schema_version(database) == SCHEMA_VERSION
    database.execute("INSERT INTO sources(name,kind,config_json) VALUES('docs','files','{}')")
    source_id = int(database.execute("SELECT id FROM sources").fetchone()[0])
    now = "2026-01-01T00:00:00+00:00"
    rows = [
        NewRecord(
            source_id=source_id,
            ext_id=f"{index}.txt",
            kind="doc",
            title=f"{index}.txt",
            text=f"document {index} token_{index % 50}\n",
            context_prefix="",
            metadata_json="{}",
            content_hash=f"h{index}",
            created_at=now,
            updated_at=now,
            indexed_at=now,
        )
        for index in range(300)
    ]
    with database:
        ids = insert_new_records(database, rows)
    assert len(ids) == 300
    assert database.execute("SELECT count(*) FROM records WHERE tombstoned=0").fetchone() == (300,)
    assert database.execute("SELECT count(*) FROM records_fts").fetchone() == (300,)
    assert (
        int(database.execute("SELECT value FROM meta WHERE key='record_count'").fetchone()[0])
        == 300
    )
    assert deep_errors(database) == []
    hits = database.execute(
        "SELECT rowid FROM records_fts WHERE records_fts MATCH ?", ('"token_7"',)
    ).fetchall()
    assert hits


def test_card_only_update_skips_raw_fts(database, record_factory) -> None:
    record_id = record_factory("unique_raw_token other")
    before = dict(database.execute("SELECT term, df FROM term_stats"))
    traced: list[str] = []
    database.set_trace_callback(traced.append)
    database.execute(
        "UPDATE records SET card_json='{}', card_method='heuristic', "
        "norm_text='card body', derived_state='ok' WHERE id=?",
        (record_id,),
    )
    database.set_trace_callback(None)
    raw_fts = [
        query
        for query in traced
        if "records_fts" in query and "records_card_fts" not in query and "INSERT" in query
    ]
    assert raw_fts == []
    assert any("records_card_fts" in query for query in traced)
    assert dict(database.execute("SELECT term, df FROM term_stats")) == before
    assert database.execute(
        "SELECT rowid FROM records_fts WHERE records_fts MATCH ?", ('"unique_raw_token"',)
    ).fetchone() == (record_id,)
