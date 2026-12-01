# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from lodestone.cli_support import configuration, inherit_bool, inherit_flags, inherit_opt
from lodestone.workspace import initialise

COMMANDLINE = SimpleNamespace(name="COMMANDLINE")
DEFAULT = SimpleNamespace(name="DEFAULT")


class _Ctx:
    def __init__(self, sources: dict[str, object], obj: dict[str, object] | None) -> None:
        self._sources = sources
        self.obj = obj

    def get_parameter_source(self, name: str) -> object | None:
        return self._sources.get(name)

    def find_root(self) -> _Ctx:
        return self


def test_fr_051_inherit_local_commandline_wins() -> None:
    ctx = _Ctx(
        {"json_output": COMMANDLINE, "offline": DEFAULT, "project": COMMANDLINE},
        {"json": True, "offline": True, "project": "root", "db": Path("root.db")},
    )
    assert inherit_bool(ctx, "json_output", local=False, root_key="json") is False
    assert inherit_bool(ctx, "offline", local=False, root_key="offline") is True
    assert inherit_opt(ctx, "project", "local", "project") == "local"
    json_output, offline, project, db = inherit_flags(
        _Ctx(
            {"json_output": DEFAULT},
            {"json": True, "offline": True, "project": "root", "db": Path("root.db")},
        ),
        False,
        False,
        None,
        None,
    )
    assert json_output is True
    assert offline is True
    assert project == "root"
    assert db == Path("root.db")


def test_fr_051_db_override_replaces_workspace_path(tmp_path: Path) -> None:
    initialise(tmp_path)
    override = tmp_path / "custom.db"
    cfg = configuration(tmp_path / "lodestone.toml", override)
    assert cfg.workspace.db_path == override.resolve()
