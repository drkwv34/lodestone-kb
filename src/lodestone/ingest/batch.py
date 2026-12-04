# SPDX-License-Identifier: Apache-2.0
"""Prepare file items and bulk-insert new single-section documents."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass

from lodestone.chunking import Chunk, code, markdown
from lodestone.config import Chunks
from lodestone.connectors.files import CODE_KINDS, RawItem
from lodestone.ingest.hashing import CHUNKER_VERSION, content_hash
from lodestone.storage.lexical import NewRecord, insert_new_records, parent_index


@dataclass(frozen=True)
class PreparedFile:
    item: RawItem
    digest: str
    outline: str
    children: list[Chunk]
    is_code: bool


def single_section_covers_file(children: list[Chunk], text: str) -> bool:
    return len(children) == 1 and children[0].start == 0 and children[0].end == len(text)


def file_digest(item: RawItem, chunks: Chunks, chunker_version: str = CHUNKER_VERSION) -> str:
    version = chunker_version + ":" + item.kind_hint + ":" + chunks.model_dump_json()
    return content_hash(item.text, version)


def prepare_file(
    item: RawItem, chunks: Chunks, *, chunker_version: str = CHUNKER_VERSION
) -> PreparedFile:
    version = chunker_version + ":" + item.kind_hint + ":" + chunks.model_dump_json()
    digest = content_hash(item.text, version)
    is_code = item.kind_hint in CODE_KINDS
    outline = code.outline(item.text, item.kind_hint) if is_code else ""
    children = (
        code.chunk(item.text, item.kind_hint, item.title, chunks)
        if is_code
        else markdown.chunk(item.text, item.title, chunks)
    )
    if not is_code and single_section_covers_file(children, item.text):
        children = []
    return PreparedFile(item, digest, outline, children, is_code)


def existing_parents(
    connection: sqlite3.Connection, source_id: int, ext_ids: list[str]
) -> dict[str, tuple[int, str, int]]:
    return parent_index(connection, source_id, ext_ids)


def insert_plain_docs(
    connection: sqlite3.Connection,
    source_id: int,
    prepared: list[PreparedFile],
    now: str,
) -> list[int]:
    rows = [
        NewRecord(
            source_id=source_id,
            ext_id=item.item.ext_id,
            kind="doc",
            title=item.item.title,
            text=item.item.text,
            context_prefix=item.outline,
            metadata_json=json.dumps(item.item.metadata),
            content_hash=item.digest,
            created_at=item.item.updated_at.isoformat(),
            updated_at=item.item.updated_at.isoformat(),
            indexed_at=now,
        )
        for item in prepared
    ]
    return insert_new_records(connection, rows)
