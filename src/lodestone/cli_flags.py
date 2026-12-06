# SPDX-License-Identifier: Apache-2.0
"""Shared Typer subclass that injects root flags onto every subcommand."""

from __future__ import annotations

import inspect
from collections.abc import Callable
from pathlib import Path
from typing import Annotated, Any, TypeVar

import typer

F = TypeVar("F", bound=Callable[..., Any])
T = TypeVar("T")

JsonFlag = Annotated[bool, typer.Option("--json")]
OfflineFlag = Annotated[bool, typer.Option("--offline")]
ProjectFlag = Annotated[str | None, typer.Option("--project")]
DbFlag = Annotated[Path | None, typer.Option("--db", help="Override workspace.db_path.")]

_ROOT_INJECT: tuple[tuple[str, str, str, object, object], ...] = (
    ("_root_json", "json_output", "json", False, JsonFlag),
    ("_root_offline", "offline", "offline", False, OfflineFlag),
    ("_root_project", "project", "project", None, ProjectFlag),
    ("_root_db", "db", "db", None, DbFlag),
)


def attach_root_flags(fn: Callable[..., T]) -> Callable[..., T]:
    sig = inspect.signature(fn, eval_str=True)
    original_names = set(sig.parameters)
    extra: list[inspect.Parameter] = []
    injected: dict[str, str] = {}
    if "ctx" not in original_names:
        extra.append(
            inspect.Parameter(
                "ctx",
                inspect.Parameter.POSITIONAL_OR_KEYWORD,
                annotation=typer.Context,
            )
        )
    for injected_name, existing, root_key, default, annotation in _ROOT_INJECT:
        if existing in original_names:
            continue
        extra.append(
            inspect.Parameter(
                injected_name,
                inspect.Parameter.KEYWORD_ONLY,
                default=default,
                annotation=annotation,
            )
        )
        injected[injected_name] = root_key
    if not extra:
        return fn

    if extra[0].name == "ctx":
        parameters = extra[:1] + list(sig.parameters.values()) + extra[1:]
    else:
        parameters = [*sig.parameters.values(), *extra]
    new_sig = sig.replace(parameters=parameters)

    def wrapper(*args: Any, **kwargs: Any) -> T:
        bound = new_sig.bind_partial(*args, **kwargs)
        bound.apply_defaults()
        ctx = bound.arguments.get("ctx")
        getter = getattr(ctx, "get_parameter_source", None)
        finder = getattr(ctx, "find_root", None)
        if callable(getter) and callable(finder):
            root = finder()
            obj = getattr(root, "obj", None)
            if obj is None:
                obj = {}
                root.obj = obj
            for name, root_key in injected.items():
                source = getter(name)
                if source is not None and getattr(source, "name", None) == "COMMANDLINE":
                    obj[root_key] = bound.arguments[name]
        call = {name: bound.arguments[name] for name in original_names if name in bound.arguments}
        return fn(**call)

    wrapper.__name__ = fn.__name__
    wrapper.__doc__ = fn.__doc__
    wrapper.__module__ = fn.__module__
    wrapper.__qualname__ = fn.__qualname__
    wrapper.__signature__ = new_sig  # type: ignore[attr-defined]
    annotations: dict[str, object] = {}
    if sig.return_annotation is not inspect.Signature.empty:
        annotations["return"] = sig.return_annotation
    for param in parameters:
        if param.annotation is not inspect.Parameter.empty:
            annotations[param.name] = param.annotation
    wrapper.__annotations__ = annotations
    return wrapper


class InheritingTyper(typer.Typer):
    def command(self, *args: Any, **kwargs: Any) -> Callable[[F], F]:
        register = super().command(*args, **kwargs)

        def decorator(fn: F) -> F:
            decorated: F = register(attach_root_flags(fn))  # type: ignore[assignment]
            return decorated

        return decorator
