# SPDX-License-Identifier: Apache-2.0
"""Local workspace and lexical commands; no provider credentials required."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.text import Text

from lodestone.bench.cli import bench_app
from lodestone.cli_flags import InheritingTyper
from lodestone.cli_support import (
    Caught,
    ConfigOption,
    DbOption,
    ask_command,
    configuration,
    fail,
    inherit_flags,
    mcp_command,
    show_version,
    source_add_command,
    source_remove_command,
    sources_list_command,
)
from lodestone.config import ConfigError, redact
from lodestone.ingest.reindex import reindex_workspace
from lodestone.lanes.fts import LaneName
from lodestone.lanes.scope import parse_metadata
from lodestone.observe import configure_logging
from lodestone.ops import run_doctor
from lodestone.providers import OfflineError, ProviderError
from lodestone.storage.db import SCHEMA_VERSION, StorageError
from lodestone.workspace import (
    cost_workspace,
    get_workspace,
    grep_workspace,
    initialise,
    recent_workspace,
    search_result,
    stats_workspace,
    sync_workspace,
    who_knows_workspace,
)

configure_logging()

app = InheritingTyper(no_args_is_help=True, help="Lodestone local knowledge workspace.")
config_app = InheritingTyper(no_args_is_help=True)
app.add_typer(config_app, name="config")


@app.callback()
def _root(
    ctx: typer.Context,
    version: Annotated[
        bool, typer.Option("--version", callback=show_version, is_eager=True)
    ] = False,
    json_output: Annotated[bool, typer.Option("--json")] = False,
    offline: Annotated[bool, typer.Option("--offline")] = False,
    project: Annotated[str | None, typer.Option("--project")] = None,
    db: Annotated[Path | None, typer.Option("--db")] = None,
) -> None:
    """Lodestone local knowledge workspace."""
    ctx.obj = {"json": json_output, "offline": offline, "project": project, "db": db}


source_app = InheritingTyper(no_args_is_help=True)
app.add_typer(source_app, name="source")
source_app.command("add")(source_add_command)
source_app.command("list")(sources_list_command)
source_app.command("remove")(source_remove_command)
app.command("mcp")(mcp_command)
app.command("ask")(ask_command)
app.add_typer(bench_app, name="bench")


@app.command()
def init(path: Annotated[Path, typer.Argument()] = Path(".")) -> None:
    """Create a configuration and current-schema database, preserving existing data."""
    try:
        already = initialise(path)
    except ConfigError as exc:
        typer.echo(f"Configuration error: {exc}", err=True)
        raise typer.Exit(2) from None
    except (OSError, sqlite3.Error, StorageError) as exc:
        typer.echo(f"Initialisation error: {exc}", err=True)
        raise typer.Exit(1) from None
    typer.echo(
        "already initialised"
        if already
        else f"Initialised lodestone.toml and database schema {SCHEMA_VERSION}"
    )


@config_app.command("show")
def config_show(
    ctx: typer.Context,
    config: ConfigOption = Path("lodestone.toml"),
    db: DbOption = None,
) -> None:
    """Show resolved configuration as JSON with secret fields redacted."""
    _, _, _, db = inherit_flags(ctx, db=db)
    typer.echo(json.dumps(redact(configuration(config, db).model_dump(mode="json")), indent=2))


@app.command()
def doctor(
    ctx: typer.Context,
    config: ConfigOption = Path("lodestone.toml"),
    deep: Annotated[bool, typer.Option("--deep")] = False,
    offline: Annotated[bool, typer.Option("--offline")] = False,
    db: DbOption = None,
) -> None:
    """Probe runtime, schema, sqlite-vec, providers, and optional consistency."""
    _, offline, _, db = inherit_flags(ctx, offline=offline, db=db)
    cfg = configuration(config, db)
    report = run_doctor(cfg, deep=deep, offline=offline)
    for line in report.lines:
        typer.echo(line)
    for error in report.errors:
        typer.echo(f"ERROR: {error}", err=True)
    if report.errors:
        raise typer.Exit(1)


@app.command()
def sync(
    ctx: typer.Context,
    config: ConfigOption = Path("lodestone.toml"),
    project: Annotated[str | None, typer.Option()] = None,
    source: Annotated[list[str] | None, typer.Option()] = None,
    prune: Annotated[bool, typer.Option()] = False,
    provider: Annotated[str | None, typer.Option(help="fake or config.")] = None,
    refresh_cards: Annotated[bool, typer.Option("--refresh-cards")] = False,
    offline: Annotated[bool, typer.Option("--offline")] = False,
    db: DbOption = None,
) -> None:
    """Sync files and thread JSONL sources; optionally purge missing items."""
    _, offline, project, db = inherit_flags(ctx, offline=offline, project=project, db=db)
    cfg = configuration(config, db)
    try:
        report = sync_workspace(
            cfg,
            sources=source,
            project=project,
            prune=prune,
            provider=provider,
            refresh_cards=refresh_cards,
            offline=offline,
        )
    except ValueError as exc:
        typer.echo(f"Configuration error: {exc}", err=True)
        raise typer.Exit(2) from None
    except (ProviderError, OfflineError) as exc:
        typer.echo(f"Provider error: {exc}", err=True)
        raise typer.Exit(3) from None
    except (OSError, sqlite3.Error, StorageError) as exc:
        typer.echo(f"Sync error: {exc}", err=True)
        raise typer.Exit(1) from None
    typer.echo(json.dumps(asdict(report)))


@app.command()
def cost(
    ctx: typer.Context,
    config: ConfigOption = Path("lodestone.toml"),
    db: DbOption = None,
) -> None:
    """Summarise llm_log rows per operation using the configured price table."""
    _, _, _, db = inherit_flags(ctx, db=db)
    cfg = configuration(config, db)
    try:
        typer.echo(json.dumps(cost_workspace(cfg), indent=2))
    except (OSError, sqlite3.Error, StorageError) as exc:
        typer.echo(f"Cost error: {exc}", err=True)
        raise typer.Exit(1) from None


@app.command("get")
def get_record_cmd(
    ctx: typer.Context,
    ref: Annotated[str, typer.Argument(help="Record id or ext_id.")],
    config: ConfigOption = Path("lodestone.toml"),
    source: Annotated[str | None, typer.Option()] = None,
    json_output: Annotated[bool, typer.Option("--json")] = False,
    db: DbOption = None,
) -> None:
    """Return raw text beside the stored card so claims stay checkable."""
    json_output, _, _, db = inherit_flags(ctx, json_output, db=db)
    cfg = configuration(config, db)
    try:
        view = get_workspace(cfg, ref, source)
    except KeyError as exc:
        typer.echo(f"Get error: {exc}", err=True)
        raise typer.Exit(1) from None
    except (OSError, sqlite3.Error, StorageError) as exc:
        typer.echo(f"Get error: {exc}", err=True)
        raise typer.Exit(1) from None
    if json_output:
        typer.echo(json.dumps(view, indent=2))
        return
    typer.echo(str(view["raw_text"]))
    if view["card"] is not None:
        typer.echo(json.dumps(view["card"], indent=2))


@app.command()
def search(
    ctx: typer.Context,
    query: Annotated[str, typer.Argument(help="Words, quoted phrases, trailing prefix * or grep.")],
    config: ConfigOption = Path("lodestone.toml"),
    project: Annotated[str | None, typer.Option()] = None,
    lane: Annotated[
        LaneName | None, typer.Option(help="One lane; omit to fuse available lanes.")
    ] = None,
    source: Annotated[list[str] | None, typer.Option(help="Source name; repeatable.")] = None,
    kind: Annotated[list[str] | None, typer.Option(help="Record kind; repeatable.")] = None,
    author: Annotated[list[str] | None, typer.Option(help="Author; repeatable.")] = None,
    since: Annotated[str | None, typer.Option(help="Inclusive updated_at lower bound.")] = None,
    until: Annotated[str | None, typer.Option(help="Inclusive updated_at upper bound.")] = None,
    meta: Annotated[list[str] | None, typer.Option(help="Metadata key=value; repeatable.")] = None,
    limit: Annotated[int, typer.Option(min=1)] = 10,
    json_output: Annotated[bool, typer.Option("--json")] = False,
    offline: Annotated[bool, typer.Option("--offline")] = False,
    explain: Annotated[bool, typer.Option("--explain")] = False,
    no_decay: Annotated[bool, typer.Option("--no-decay")] = False,
    regex: Annotated[bool, typer.Option("--regex")] = False,
    rerank: Annotated[bool, typer.Option("--rerank")] = False,
    provider: Annotated[str | None, typer.Option(help="fake or config.")] = None,
    db: DbOption = None,
) -> None:
    """Fuse available lanes, or search one lane when --lane is set."""
    json_output, offline, project, db = inherit_flags(ctx, json_output, offline, project, db)
    cfg = configuration(config, db)
    try:
        result = search_result(
            cfg,
            query,
            project=project,
            lane=lane,
            sources=source,
            kinds=kind,
            authors=author,
            since=since,
            until=until,
            metadata=parse_metadata(meta),
            limit=limit,
            offline=offline,
            decay=not no_decay,
            explain=explain,
            regex=regex,
            rerank=rerank or None,
            provider=provider,
        )
    except Caught as exc:
        fail("Search", exc)
    hits = result.hits
    if json_output:
        payload: dict[str, object] = {
            "lane": result.lane or lane or "fused",
            "hits": result.packets or [asdict(hit) for hit in hits],
            "notices": result.notices,
        }
        if explain and not result.packets:
            payload["explain"] = [
                {"id": hit.id, "lane": hit.lane, "rank": rank, "score": hit.score}
                for rank, hit in enumerate(hits, start=1)
            ]
        typer.echo(json.dumps(payload))
        return
    for notice in result.notices:
        typer.echo(f"notice: {notice}")
    if not hits:
        if not result.notices:
            typer.echo("No matches.")
        return
    for rank, hit in enumerate(hits, start=1):
        typer.echo(f"{rank}. {hit.source}/{hit.ext_id} [{hit.kind}] ({hit.lane}, {hit.score:.6f})")
        if explain:
            packet = result.packets[rank - 1] if rank - 1 < len(result.packets) else None
            detail = packet.get("explain") if isinstance(packet, dict) else None
            if isinstance(detail, dict):
                lanes = detail.get("lanes")
                lane_map = lanes if isinstance(lanes, dict) else {}
                parts = [
                    f"{name} r={info.get('rank')} c={info.get('contribution', 0):.4f}"
                    for name, info in lane_map.items()
                    if isinstance(info, dict)
                ]
                typer.echo(
                    f"   explain: {' '.join(parts)} decay={detail.get('decay_factor')} "
                    f"final={detail.get('final')}"
                )
            else:
                typer.echo(f"   explain: lane={hit.lane} rank={rank} score={hit.score:.6f}")
        snippet = Text(hit.snippet)
        for start, end in hit.highlights:
            if 0 <= start < end <= len(hit.snippet):
                snippet.stylize("bold", start, end)
        Console(highlight=False).print(Text.assemble("   ", snippet))


@app.command()
def grep(
    ctx: typer.Context,
    pattern: Annotated[str, typer.Argument()],
    config: ConfigOption = Path("lodestone.toml"),
    project: Annotated[str | None, typer.Option()] = None,
    regex: Annotated[bool, typer.Option("--regex")] = False,
    path_glob: Annotated[str | None, typer.Option("--path-glob")] = None,
    context: Annotated[int, typer.Option(min=0)] = 2,
    limit: Annotated[int, typer.Option(min=1)] = 20,
    json_output: Annotated[bool, typer.Option("--json")] = False,
    db: DbOption = None,
) -> None:
    """Search raw record text with a literal or regex pattern."""
    json_output, _, project, db = inherit_flags(ctx, json_output, project=project, db=db)
    cfg = configuration(config, db)
    try:
        result = grep_workspace(
            cfg,
            pattern,
            regex=regex,
            project=project,
            path_glob=path_glob,
            context=context,
            limit=limit,
        )
    except Caught as exc:
        fail("Grep", exc)
    if json_output:
        typer.echo(json.dumps({"matches": result.matches, "notices": result.notices}))
        return
    for notice in result.notices:
        typer.echo(f"notice: {notice}")
    if not result.matches:
        typer.echo("No matches.")
        return
    for match in result.matches:
        typer.echo(f"{match['record_id']} {match['uri']}:{match['line']}: {match['text']}")


@app.command("who-knows")
def who_knows_cmd(
    ctx: typer.Context,
    topic: Annotated[str, typer.Argument()],
    config: ConfigOption = Path("lodestone.toml"),
    project: Annotated[str | None, typer.Option()] = None,
    limit: Annotated[int, typer.Option(min=1)] = 5,
    json_output: Annotated[bool, typer.Option("--json")] = False,
    db: DbOption = None,
) -> None:
    """Rank authors of records matching a topic."""
    json_output, _, project, db = inherit_flags(ctx, json_output, project=project, db=db)
    cfg = configuration(config, db)
    try:
        people = who_knows_workspace(cfg, topic, project=project, limit=limit)
    except Caught as exc:
        fail("Who-knows", exc)
    payload = [asdict(person) for person in people]
    if json_output:
        typer.echo(json.dumps({"people": payload}))
        return
    if not payload:
        typer.echo("No authors.")
        return
    for rank, person in enumerate(payload, start=1):
        typer.echo(
            f"{rank}. {person['author']} ({person['score']:.4f}) records={person['records']}"
        )


@app.command()
def recent(
    ctx: typer.Context,
    config: ConfigOption = Path("lodestone.toml"),
    project: Annotated[str | None, typer.Option()] = None,
    since: Annotated[str | None, typer.Option()] = None,
    limit: Annotated[int, typer.Option("--limit", "--n", min=1)] = 10,
    json_output: Annotated[bool, typer.Option("--json")] = False,
    db: DbOption = None,
) -> None:
    """List the most recently updated records."""
    json_output, _, project, db = inherit_flags(ctx, json_output, project=project, db=db)
    cfg = configuration(config, db)
    try:
        result = recent_workspace(cfg, project=project, since=since, limit=limit)
    except Caught as exc:
        fail("Recent", exc)
    if json_output:
        typer.echo(json.dumps({"hits": result.packets or [asdict(hit) for hit in result.hits]}))
        return
    if not result.hits:
        typer.echo("No records.")
        return
    for rank, hit in enumerate(result.hits, start=1):
        typer.echo(f"{rank}. {hit.source}/{hit.ext_id} [{hit.kind}] {hit.updated_at}")


@app.command()
def stats(
    ctx: typer.Context,
    config: ConfigOption = Path("lodestone.toml"),
    db: DbOption = None,
) -> None:
    """Show record, source and query-log counts."""
    _, _, _, db = inherit_flags(ctx, db=db)
    cfg = configuration(config, db)
    try:
        typer.echo(json.dumps(stats_workspace(cfg), indent=2))
    except Caught as exc:
        fail("Stats", exc)


@source_app.command("sync")
def source_sync(
    ctx: typer.Context,
    name: Annotated[str | None, typer.Argument()] = None,
    config: ConfigOption = Path("lodestone.toml"),
    project: Annotated[str | None, typer.Option()] = None,
    prune: Annotated[bool, typer.Option()] = False,
    provider: Annotated[str | None, typer.Option()] = None,
    refresh_cards: Annotated[bool, typer.Option("--refresh-cards")] = False,
    offline: Annotated[bool, typer.Option("--offline")] = False,
    db: DbOption = None,
) -> None:
    """Sync one source, or all sources in the selected project."""
    sync(
        ctx,
        config=config,
        project=project,
        source=[name] if name is not None else None,
        prune=prune,
        provider=provider,
        refresh_cards=refresh_cards,
        offline=offline,
        db=db,
    )


@app.command()
def reindex(
    ctx: typer.Context,
    config: ConfigOption = Path("lodestone.toml"),
    lanes: Annotated[list[str] | None, typer.Option("--lanes")] = None,
    offline: Annotated[bool, typer.Option("--offline")] = False,
    db: DbOption = None,
) -> None:
    """Rebuild derived data from stored text without contacting sources."""
    _, offline, _, db = inherit_flags(ctx, offline=offline, db=db)
    cfg = configuration(config, db)
    try:
        report = reindex_workspace(cfg, lanes=lanes or ["vec"], offline=offline)
    except ValueError as exc:
        typer.echo(f"Configuration error: {exc}", err=True)
        raise typer.Exit(2) from None
    except (ProviderError, OfflineError) as exc:
        typer.echo(f"Provider error: {exc}", err=True)
        raise typer.Exit(3) from None
    except (OSError, sqlite3.Error, StorageError) as extra:
        typer.echo(f"Reindex error: {extra}", err=True)
        raise typer.Exit(1) from None
    typer.echo(json.dumps(report))
