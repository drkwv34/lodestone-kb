# SPDX-License-Identifier: Apache-2.0
from lodestone.lanes.fts import search


def test_plain_snippet_has_no_brackets(database, record_factory) -> None:
    record_factory("ERR_MANIFEST_TIMEOUT occurs when restoring a checkpoint.")
    hits = search(database, "ERR_MANIFEST_TIMEOUT", lane="fts_raw")
    assert hits
    snippet = hits[0].snippet
    assert "[ERR_MANIFEST_TIMEOUT]" not in snippet
    assert "ERR_MANIFEST_TIMEOUT" in snippet
    highlights = list(getattr(hits[0], "highlights", ()))
    assert highlights
    start, end = highlights[0]
    assert snippet[start:end] == "ERR_MANIFEST_TIMEOUT"
