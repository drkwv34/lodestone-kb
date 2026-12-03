# SPDX-License-Identifier: Apache-2.0
"""Validated TOML registry updates; unrelated comments and tables are preserved."""

from __future__ import annotations

import os
import tempfile
import tomllib
from pathlib import Path
from typing import Any

import tomlkit
from tomlkit.items import AoT, Table

from lodestone.config import Config


def _table(data: dict[str, Any]) -> Table:
    table = tomlkit.table()
    for key, item in data.items():
        if item is None:
            continue
        table[key] = item
    return table


def _fill_table(table: Table, data: dict[str, Any]) -> None:
    for key in list(table.keys()):
        if key not in data or data[key] is None:
            del table[key]
    for key, item in data.items():
        if item is None:
            continue
        table[key] = item


def _sync_aot(document: tomlkit.TOMLDocument, key: str, rows: list[dict[str, Any]]) -> None:
    wanted = {str(row["name"]): row for row in rows}
    existing = document.get(key)
    if not isinstance(existing, AoT):
        items = tomlkit.aot()
        for row in rows:
            items.append(_table(row))
        document[key] = items
        return
    present: set[str] = set()
    remove: list[int] = []
    for index, table in enumerate(existing):
        name = str(table.get("name") or "")
        if name in wanted:
            _fill_table(table, wanted[name])
            present.add(name)
        else:
            remove.append(index)
    for index in reversed(remove):
        del existing[index]
    for row in rows:
        if str(row["name"]) not in present:
            existing.append(_table(row))


def registry_text(path: Path, config: Config) -> str:
    """Replace only source/project arrays; comments and other tables stay."""
    config.validate_registry()
    document = tomlkit.parse(path.read_text(encoding="utf-8"))
    _sync_aot(
        document,
        "sources",
        [source.model_dump(mode="json", exclude_none=True) for source in config.sources],
    )
    _sync_aot(
        document,
        "projects",
        [project.model_dump(mode="json") for project in config.projects],
    )
    result = document.as_string()
    if not result.endswith("\n"):
        result += "\n"
    Config.model_validate(tomllib.loads(result)).validate_registry()
    return result


def replace_config(path: Path, text: str) -> None:
    """Use a private sibling file and atomic rename, including on Windows."""
    descriptor, temporary = tempfile.mkstemp(prefix=".lodestone-", suffix=".toml", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)
