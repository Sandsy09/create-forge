"""`list` -- the discovered engine catalogue, or the legacy template registry."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Literal

import typer
from rich.table import Table

from create_forge.commands import _output
from create_forge.compat import ENGINE_DISTRIBUTION, SUPPORTED_ENGINE_RANGE
from create_forge.registry import load_registry
from create_forge.spec import DESCRIPTOR_KIND

if TYPE_CHECKING:
    from collections.abc import Iterable


def _print_json(
    source: Literal["engine", "legacy"], rows: Iterable[tuple[str, str, str, str]]
) -> None:
    components = [
        {"id": component_id, "kind": kind, "name": name, "description": description}
        for component_id, kind, name, description in rows
    ]
    typer.echo(
        json.dumps(
            {"schema_version": 1, "source": source, "components": components},
            indent=2,
            ensure_ascii=True,
        )
    )


def _list_legacy_registry(*, as_json: bool) -> None:
    """Read the bundled Copier template registry for either output format."""
    try:
        registry = load_registry()
    except RuntimeError as exc:
        _output.err.print(f"[red]{exc}[/red]")
        raise typer.Exit(1) from exc
    if as_json:
        _print_json(
            "legacy",
            (
                (template.id, "template", template.name, template.description)
                for template in registry.templates
            ),
        )
        return

    table = Table(box=None, pad_edge=False)
    table.add_column("ID", style="bold")
    table.add_column("Name")
    table.add_column("Description", style="dim")
    table.add_column("Status")

    for template in registry.templates:
        marker = "" if template.status == "stable" else f"[yellow]{template.status}[/]"
        default = (
            " [dim](default)[/dim]" if template.id == registry.default_template else ""
        )
        table.add_row(
            template.id + default, template.name, template.description, marker
        )

    _output.console.print(table)


def list_templates(*, legacy: bool, as_json: bool = False) -> None:
    """Show the discovered engine catalogue, or the legacy template registry.

    ADR 0040 decisions 7/9 (CF-18.01): the default view is the engine's own
    discovered catalogue, grouped archetypes-then-capabilities-then-platforms
    and built only from `discover_components()` -- reading no component
    resource and naming no component id in shipped code. `list --legacy`
    reads the bundled registry. ADR 0066 adds JSON output to both routes.
    """
    if legacy:
        _list_legacy_registry(as_json=as_json)
        return

    try:
        from create_forge import engine, pipeline  # noqa: PLC0415
    except ImportError:
        _output.err.print(
            "[red]forge-template is not installed.[/red] create-forge "
            f"requires {ENGINE_DISTRIBUTION}{SUPPORTED_ENGINE_RANGE}; "
            "reinstall create-forge to restore it."
        )
        raise typer.Exit(3) from None

    try:
        catalogue = pipeline.discover_catalogue()
    except engine.EngineCompatibilityError as exc:
        _output.err.print(f"[red]{exc}[/red]")
        raise typer.Exit(3) from exc
    except engine.ForgeEngineError as exc:
        _output.err.print(f"[red]{engine.explain(exc)}[/red]")
        raise typer.Exit(1) from exc

    rows = [
        (descriptor.id, label, descriptor.name, descriptor.description)
        for kind, label in DESCRIPTOR_KIND.items()
        for descriptor in catalogue.of_kind(kind)
    ]
    if as_json:
        _print_json("engine", rows)
        return

    table = Table(box=None, pad_edge=False)
    table.add_column("ID", style="bold")
    table.add_column("Kind")
    table.add_column("Name")
    table.add_column("Description", style="dim")

    for row in rows:
        table.add_row(*row)

    _output.console.print(table)
