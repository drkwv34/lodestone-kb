# SPDX-License-Identifier: Apache-2.0
"""Raw/title document frequencies and BM25 inverse document frequency."""

from __future__ import annotations

import math
import sqlite3

_idf_tables: dict[int, tuple[int, dict[str, int]]] = {}


def document_count(connection: sqlite3.Connection) -> int:
    cached = _idf_tables.get(id(connection))
    if cached is not None:
        return cached[0]
    row = connection.execute("SELECT value FROM meta WHERE key='record_count'").fetchone()
    return int(row[0]) if row else 0


def prime_idf_cache(connection: sqlite3.Connection) -> None:
    """Snapshot N and term_stats for a derived-card batch."""
    row = connection.execute("SELECT value FROM meta WHERE key='record_count'").fetchone()
    n = int(row[0]) if row else 0
    table = {
        str(term): int(df) for term, df in connection.execute("SELECT term, df FROM term_stats")
    }
    _idf_tables[id(connection)] = (n, table)


def clear_idf_cache(connection: sqlite3.Connection) -> None:
    _idf_tables.pop(id(connection), None)


def idf(connection: sqlite3.Connection, term: str) -> float:
    """Compute ln(1 + (N - df + .5) / (df + .5)) over active records."""
    cached = _idf_tables.get(id(connection))
    if cached is not None:
        n, table = cached
        df = table.get(term, 0)
        return math.log1p((n - df + 0.5) / (df + 0.5))
    row = connection.execute("SELECT df FROM term_stats WHERE term=?", (term,)).fetchone()
    df = int(row[0]) if row else 0
    return math.log1p((document_count(connection) - df + 0.5) / (df + 0.5))


def rare_terms(
    connection: sqlite3.Connection,
    tokens: list[str],
    threshold: float = 4.0,
    df_ratio: float | None = None,
) -> list[str]:
    """Select known terms by IDF, or a configured corpus-relative df threshold."""
    count = document_count(connection)
    result: list[str] = []
    for term in dict.fromkeys(tokens):
        row = connection.execute("SELECT df FROM term_stats WHERE term=?", (term,)).fetchone()
        if row and (
            (df_ratio is not None and int(row[0]) / max(count, 1) <= df_ratio)
            or (df_ratio is None and idf(connection, term) >= threshold)
        ):
            result.append(term)
    return result
