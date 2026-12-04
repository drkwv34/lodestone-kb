# SPDX-License-Identifier: Apache-2.0
"""Bulk record, FTS, and term_stats writes for file ingest batches."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass


@dataclass(frozen=True)
class NewRecord:
    source_id: int
    ext_id: str
    kind: str
    title: str
    text: str
    context_prefix: str
    metadata_json: str
    content_hash: str
    created_at: str
    updated_at: str
    indexed_at: str


def ensure_lexical_control(connection: sqlite3.Connection) -> None:
    """Reset the schema 5 defer flag if a previous writer left it set."""
    connection.execute("UPDATE lexical_batch SET deferred=0")


@contextmanager
def deferred_lexical(connection: sqlite3.Connection) -> Iterator[None]:
    """Skip per-row FTS and term_stats triggers for the wrapped writes."""
    connection.execute("UPDATE lexical_batch SET deferred=1")
    try:
        yield
    finally:
        connection.execute("UPDATE lexical_batch SET deferred=0")


def parent_index(
    connection: sqlite3.Connection, source_id: int, ext_ids: Sequence[str]
) -> dict[str, tuple[int, str, int]]:
    """Map parent ext_id to (id, content_hash, tombstoned) for a batch."""
    if not ext_ids:
        return {}
    placeholders = ",".join("?" * len(ext_ids))
    return {
        str(ext_id): (int(record_id), str(digest), int(tombstoned))
        for ext_id, record_id, digest, tombstoned in connection.execute(
            "SELECT ext_id, id, content_hash, tombstoned FROM records WHERE "  # noqa: S608
            f"source_id=? AND parent_id IS NULL AND ext_id IN ({placeholders})",
            (source_id, *ext_ids),
        )
    }


def insert_new_records(connection: sqlite3.Connection, rows: Sequence[NewRecord]) -> list[int]:
    """Insert new live records with bulk FTS and one term_stats upsert.

    Caller must hold the writer transaction. Rows must not already exist.
    """
    if not rows:
        return []
    with deferred_lexical(connection):
        connection.executemany(
            "INSERT INTO records(source_id,ext_id,kind,title,text,context_prefix,"
            "metadata_json,content_hash,created_at,updated_at,indexed_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            [
                (
                    row.source_id,
                    row.ext_id,
                    row.kind,
                    row.title,
                    row.text,
                    row.context_prefix,
                    row.metadata_json,
                    row.content_hash,
                    row.created_at,
                    row.updated_at,
                    row.indexed_at,
                )
                for row in rows
            ],
        )
        source_id = rows[0].source_id
        ext_ids = [row.ext_id for row in rows]
        placeholders = ",".join("?" * len(ext_ids))
        by_ext = {
            str(ext_id): int(record_id)
            for record_id, ext_id in connection.execute(
                f"SELECT id, ext_id FROM records WHERE source_id=? AND ext_id IN ({placeholders})",  # noqa: S608
                (source_id, *ext_ids),
            )
        }
        ordered_ids = [by_ext[row.ext_id] for row in rows]
        connection.executemany(
            "INSERT INTO records_fts(rowid, title, text) VALUES (?, ?, ?)",
            [
                (record_id, row.title, row.text)
                for record_id, row in zip(ordered_ids, rows, strict=True)
            ],
        )
        connection.executemany(
            "INSERT INTO records_card_fts(rowid, norm_text) VALUES (?, ?)",
            [(record_id, "") for record_id in ordered_ids],
        )
        _apply_term_stats(connection, ordered_ids)
        return ordered_ids


def _apply_term_stats(connection: sqlite3.Connection, record_ids: Sequence[int]) -> None:
    if not record_ids:
        return
    connection.execute("CREATE TEMP TABLE IF NOT EXISTS _lexical_ids(id INTEGER PRIMARY KEY)")
    connection.execute("DELETE FROM _lexical_ids")
    connection.executemany("INSERT INTO _lexical_ids(id) VALUES (?)", [(i,) for i in record_ids])
    pairs = list(
        connection.execute(
            "SELECT DISTINCT v.doc, v.term FROM records_vocab v "
            "JOIN _lexical_ids i ON i.id=v.doc WHERE v.col IN ('title', 'text')"
        )
    )
    df: dict[str, int] = {}
    for _doc, term in pairs:
        key = str(term)
        df[key] = df.get(key, 0) + 1
    connection.executemany(
        "INSERT INTO record_terms(record_id, term) VALUES (?, ?)",
        [(int(doc), str(term)) for doc, term in pairs],
    )
    if df:
        connection.executemany(
            "INSERT INTO term_stats(term, df) VALUES (?, ?) "
            "ON CONFLICT(term) DO UPDATE SET df=df+excluded.df",
            list(df.items()),
        )
    connection.execute(
        "UPDATE meta SET value=CAST(CAST(value AS INTEGER)+? AS TEXT) WHERE key='record_count'",
        (len(record_ids),),
    )
