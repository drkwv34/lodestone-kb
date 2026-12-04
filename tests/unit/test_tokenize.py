# SPDX-License-Identifier: Apache-2.0
import sqlite3

from lodestone.tokenize import TOKENIZER, tokenize


def test_fr_030_unicode_identifier_tokenization() -> None:
    assert tokenize("ERR_MANIFEST_TIMEOUT CKPT_PREFETCH camelCase v2.1 foo-bar") == [
        "err_manifest_timeout",
        "ckpt_prefetch",
        "camelcase",
        "v2",
        "1",
        "foo-bar",
    ]
    assert tokenize("Café cafe\u0301 NAÏVE Ελληνικά 東京") == [
        "cafe",
        "cafe",
        "naive",
        "ελληνικά",
        "東京",
    ]
    assert tokenize("\x00\" : * ' ") == []


def test_tokenizer_reuse_matches_fresh_connection() -> None:
    text = "ERR_MANIFEST_TIMEOUT foo-bar Café"
    reused = tokenize(text)
    connection = sqlite3.connect(":memory:")
    try:
        connection.execute(f'CREATE VIRTUAL TABLE tokens USING fts5(text, tokenize="{TOKENIZER}")')
        connection.execute("CREATE VIRTUAL TABLE vocabulary USING fts5vocab(tokens, instance)")
        connection.execute("INSERT INTO tokens VALUES (?)", (text,))
        fresh = [
            row[0] for row in connection.execute("SELECT term FROM vocabulary ORDER BY offset")
        ]
    finally:
        connection.close()
    assert reused == fresh
    assert tokenize("CKPT_PREFETCH") == ["ckpt_prefetch"]
    assert tokenize(text) == reused
