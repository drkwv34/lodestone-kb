# SPDX-License-Identifier: Apache-2.0
"""Shared CLI config loading and exit-code mapping."""

from __future__ import annotations

import json
import os
import sqlite3
from dataclasses import asdict
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as package_version
from pathlib import Path
from typing import Annotated, TypeVar

import typer

from lodestone.config import Config, ConfigError, Source, load_config
from lodestone.providers import OfflineError, ProviderError
from lodestone.storage.db import StorageError
from lodestone.workspace import source_list, update_source

ConfigOption = Annotated[Path, typer.Option("--config", "-c", help="Path to lodestone.toml.")]
DbOption = Annotated[Path | None, typer.Option("--db", help="Override workspace.db_path.")]


def _command_line(ctx: typer.Context, name: str) -> bool:
    source = ctx.get_parameter_source(name)
    return source is not None and source.name == "COMMANDLINE"


def inherit_bool(ctx: typer.Context, name: str, local: bool, root_key: str) -> bool:
    if _command_line(ctx, name):
        return local
    return bool((ctx.find_root().obj or {}).get(root_key) or local)


T = TypeVar("T")


def inherit_opt(ctx: typer.Context, name: str, local: T | None, root_key: str) -> T | None:
    if _command_line(ctx, name):
        return local
    root = (ctx.find_root().obj or {}).get(root_key)
    if root is None:
        return local
    return root  # type: ignore[no-any-return]


def inherit_flags(
    ctx: typer.Context,
    json_output: bool = False,
    offline: bool = False,
    project: str | None = None,
    db: Path | None = None,
) -> tuple[bool, bool, str | None, Path | None]:
    return (
        inherit_bool(ctx, "json_output", json_output, "json"),
        inherit_bool(ctx, "offline", offline, "offline"),
        inherit_opt(ctx, "project", project, "project"),
        inherit_opt(ctx, "db", db, "db"),
    )


def show_version(value: bool) -> None:
    if value:
        try:
            text = package_version("lodestone-kb")
        except PackageNotFoundError:
            text = "0.1.0rc1"
        typer.echo(text)
        raise typer.Exit(0)


Caught = (
    ConfigError,
    ValueError,
    ProviderError,
    OfflineError,
    OSError,
    sqlite3.Error,
    StorageError,
    KeyError,
)


def configuration(path: Path, db: Path | None = None) -> Config:
    try:
        cfg = load_config(path)
    except ConfigError as extra:
        typer.echo(f"Configuration error: {extra}", err=True)
        raise typer.Exit(2) from None
    if db is not None:
        cfg.workspace.db_path = Path(db).expanduser().resolve()
    return cfg


def fail(action: str, exc: BaseException) -> None:
    if isinstance(exc, (ConfigError, ValueError)):
        typer.echo(f"Configuration error: {exc}", err=True)
        raise typer.Exit(2) from None
    if isinstance(exc, (ProviderError, OfflineError)):
        typer.echo(f"Provider error: {exc}", err=True)
        raise typer.Exit(3) from None
    typer.echo(f"{action} error: {exc}", err=True)
    raise typer.Exit(1) from None


def mcp_command(
    ctx: typer.Context,
    config: ConfigOption = Path("lodestone.toml"),
    offline: Annotated[bool, typer.Option("--offline")] = False,
    db: DbOption = None,
) -> None:
    """Run the read-only MCP stdio server."""
    from lodestone.mcp_server import run_stdio

    _, offline, _, db = inherit_flags(ctx, offline=offline, db=db)
    try:
        run_stdio(configuration(config, db), offline=offline)
    except Caught as extra:
        fail("MCP", extra)


def ask_command(
    ctx: typer.Context,
    question: Annotated[str, typer.Argument()],
    config: ConfigOption = Path("lodestone.toml"),
    project: Annotated[str | None, typer.Option()] = None,
    max_rounds: Annotated[int | None, typer.Option("--max-rounds")] = None,
    provider: Annotated[str | None, typer.Option(help="fake or config.")] = None,
    offline: Annotated[bool, typer.Option("--offline")] = False,
    json_output: Annotated[bool, typer.Option("--json")] = False,
    db: DbOption = None,
) -> None:
    """Answer a question with citations from retrieved evidence."""
    from lodestone.sdk import Lodestone

    json_output, offline, project, db = inherit_flags(ctx, json_output, offline, project, db)
    try:
        answer = Lodestone(configuration(config, db), offline=offline).ask(
            question, project=project, max_rounds=max_rounds, provider=provider
        )
    except ProviderError as extra:
        payload = {
            "error": "provider_unavailable",
            "evidence": list(getattr(extra, "evidence", []) or []),
        }
        if json_output:
            typer.echo(json.dumps(payload, indent=2, default=str))
        else:
            typer.echo("error: provider_unavailable", err=True)
            typer.echo(json.dumps({"evidence": payload["evidence"]}, indent=2, default=str))
        raise typer.Exit(3) from extra
    except Caught as extra:
        fail("Ask", extra)
    if json_output:
        typer.echo(json.dumps(asdict(answer), indent=2))
        return
    typer.echo(answer.text)
    if answer.insufficient_evidence:
        typer.echo("insufficient_evidence: true")


def source_add_command(
    ctx: typer.Context,
    name: Annotated[str, typer.Argument()],
    path: Annotated[Path, typer.Option("--path")],
    kind: Annotated[str, typer.Option()] = "files",
    include: Annotated[list[str] | None, typer.Option()] = None,
    exclude: Annotated[list[str] | None, typer.Option()] = None,
    max_file_bytes: Annotated[int, typer.Option(min=1)] = 1024 * 1024,
    project: Annotated[str | None, typer.Option()] = None,
    config: ConfigOption = Path("lodestone.toml"),
    db: DbOption = None,
) -> None:
    """Register a files or threads source and include it in the selected project."""
    _, _, project, db = inherit_flags(ctx, project=project, db=db)
    configuration(config, db)
    try:
        from lodestone.connectors.files import validate_patterns

        validate_patterns((include or []) + (exclude or []))
        if kind == "files" and not path.is_dir():
            raise ValueError("files source path must be a directory")
        if kind == "threads" and not path.is_file():
            raise ValueError("threads source path must be a file")
        try:
            relative = Path(os.path.relpath(path.resolve(), config.resolve().parent))
        except ValueError:
            relative = path.resolve()
        source = Source(
            name=name,
            kind=kind,
            path=relative,
            include=include or [],
            exclude=exclude or [],
            max_file_bytes=max_file_bytes,
        )
        update_source(config, name, source=source, project=project)
    except ValueError as exc:
        typer.echo(f"Configuration error: {exc}", err=True)
        raise typer.Exit(2) from None
    except (OSError, sqlite3.Error, StorageError) as exc:
        typer.echo(f"Source error: {exc}", err=True)
        raise typer.Exit(1) from None
    typer.echo(f"Added source: {name}")


def sources_list_command(
    ctx: typer.Context,
    config: ConfigOption = Path("lodestone.toml"),
    project: Annotated[str | None, typer.Option()] = None,
    db: DbOption = None,
) -> None:
    """List sources in the selected project as JSON."""
    _, _, project, db = inherit_flags(ctx, project=project, db=db)
    cfg = configuration(config, db)
    try:
        typer.echo(json.dumps(source_list(cfg, project)))
    except ValueError as exc:
        typer.echo(f"Configuration error: {exc}", err=True)
        raise typer.Exit(2) from None


def source_remove_command(
    ctx: typer.Context,
    name: Annotated[str, typer.Argument()],
    config: ConfigOption = Path("lodestone.toml"),
    project: Annotated[str | None, typer.Option()] = None,
    db: DbOption = None,
) -> None:
    """Remove a source, its memberships and all indexed records and derived data."""
    _, _, project, db = inherit_flags(ctx, project=project, db=db)
    configuration(config, db)
    try:
        update_source(config, name, project=project)
    except ValueError as exc:
        typer.echo(f"Configuration error: {exc}", err=True)
        raise typer.Exit(2) from None
    except (OSError, sqlite3.Error, StorageError) as exc:
        typer.echo(f"Source error: {exc}", err=True)
        raise typer.Exit(1) from None
    typer.echo(f"Removed source: {name}")
