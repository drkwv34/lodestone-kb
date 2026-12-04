# SPDX-License-Identifier: Apache-2.0
"""Unicode tokenization using the same unicode61 rules as the persistent FTS index."""

from __future__ import annotations

import sqlite3
from threading import local

TOKENIZER = "unicode61 remove_diacritics 2 tokenchars '_-'"
_TLS = local()


def _tokenizer() -> sqlite3.Connection:
    cached = getattr(_TLS, "connection", None)
    if isinstance(cached, sqlite3.Connection):
        return cached
    connection = sqlite3.connect(":memory:")
    connection.execute(f'CREATE VIRTUAL TABLE tokens USING fts5(text, tokenize="{TOKENIZER}")')
    connection.execute("CREATE VIRTUAL TABLE vocabulary USING fts5vocab(tokens, instance)")
    _TLS.connection = connection
    return connection


def tokenize(text: str) -> list[str]:
    """Return lowercase tokens in input order, preserving identifiers and hyphens.

    Let SQLite own Unicode folding and diacritic handling rather than approximating
    unicode61 with Python's different Unicode database. No persistent on-disk state.
    """
    connection = _tokenizer()
    connection.execute("DELETE FROM tokens")
    connection.execute(
        "INSERT INTO tokens VALUES (?)",
        (text.replace("\x00", " ").encode("utf-8", errors="replace").decode("utf-8"),),
    )
    return [row[0] for row in connection.execute("SELECT term FROM vocabulary ORDER BY offset")]
