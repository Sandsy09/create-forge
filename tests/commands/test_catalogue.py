"""`commands/catalogue.py` -- `list`."""

from __future__ import annotations

import json

import pytest
from forge_template import (
    ComponentDescriptor,
    EngineErrorCode,
    EngineInfo,
    ForgeEngineError,
)
from typer.testing import CliRunner

from create_forge import engine as engine_module
from create_forge.cli import app
from create_forge.commands import catalogue as catalogue_module
from create_forge.registry import load_registry

runner = CliRunner()


def test_list_shows_the_bundled_templates() -> None:
    result = runner.invoke(app, ["list", "--legacy"])
    assert result.exit_code == 0
    assert "library" in result.output


@pytest.mark.parametrize("output_flags", [[], ["--json"]])
def test_list_legacy_broken_registry_is_a_user_error(
    monkeypatch: pytest.MonkeyPatch, output_flags: list[str]
) -> None:
    """CF-25.01: a real bug found while characterising `list`. Every other
    command that reads the bundled registry (`doctor`, `new`'s
    `_select_template`) catches `RuntimeError` and prints a clean message;
    `_list_legacy_registry` did not, so a broken registry crashed with a raw
    traceback instead of a plain exit `1` -- the one inconsistency in an
    otherwise uniform "no traceback reaches the user" convention (CLAUDE.md).
    """

    def _broken_registry() -> object:
        msg = "boom"
        raise RuntimeError(msg)

    monkeypatch.setattr(catalogue_module, "load_registry", _broken_registry)

    result = runner.invoke(app, ["list", "--legacy", *output_flags])

    assert result.exit_code == 1
    assert result.exception is None or isinstance(result.exception, SystemExit)
    assert result.stdout == ""
    assert "boom" in result.stderr


def test_list_shows_the_discovered_engine_catalogue_by_default() -> None:
    """ADR 0040 decisions 7/9 (CF-18.01): `list` with no flag shows the
    engine's own discovered catalogue, not the bundled registry.
    """
    result = runner.invoke(app, ["list"])
    assert result.exit_code == 0, result.output
    assert "library" in result.output
    assert "archetype" in result.output


def test_list_json_exposes_the_discovered_catalogue() -> None:
    descriptors = engine_module.discover()
    result = runner.invoke(app, ["list", "--json"])

    assert result.exit_code == 0, result.output
    assert result.stderr == ""
    assert result.stdout.endswith("\n")
    assert json.loads(result.stdout) == {
        "schema_version": 1,
        "source": "engine",
        "components": [
            {
                "id": item.id,
                "kind": item.kind,
                "name": item.name,
                "description": item.description,
            }
            for kind in ("archetype", "capability", "platform")
            for item in descriptors
            if item.kind == kind
        ],
    }
    assert {item.kind for item in descriptors} == {
        "archetype",
        "capability",
        "platform",
    }


def test_list_json_preserves_non_ascii_metadata(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    descriptor = engine_module.discover()[0].model_copy(
        update={
            "name": "Café 项目",
            "description": 'A "quoted" example\nwith two lines.',
        }
    )
    monkeypatch.setattr(engine_module, "_discover_components", lambda: (descriptor,))

    result = runner.invoke(app, ["list", "--json"])

    assert result.exit_code == 0, result.output
    assert result.stdout.isascii()
    assert json.loads(result.stdout)["components"] == [
        {
            "id": descriptor.id,
            "kind": descriptor.kind,
            "name": descriptor.name,
            "description": descriptor.description,
        },
    ]


def test_list_legacy_json_reads_only_the_bundled_registry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    registry = load_registry()

    def unexpected_discovery() -> tuple[ComponentDescriptor, ...]:
        pytest.fail("legacy listing attempted engine discovery")

    monkeypatch.setattr(engine_module, "discover", unexpected_discovery)
    result = runner.invoke(app, ["list", "--json", "--legacy"])

    assert result.exit_code == 0, result.output
    assert result.stderr == ""
    assert json.loads(result.stdout) == {
        "schema_version": 1,
        "source": "legacy",
        "components": [
            {
                "id": template.id,
                "kind": "template",
                "name": template.name,
                "description": template.description,
            }
            for template in registry.templates
        ],
    }


@pytest.mark.parametrize("output_flags", [[], ["--json"]])
def test_list_exits_3_on_incompatible_engine(
    monkeypatch: pytest.MonkeyPatch, output_flags: list[str]
) -> None:
    """The default engine route's compatibility check applies to `list` the
    same way it applies to `new` -- untested until CF-25.01.
    """
    monkeypatch.setattr(
        engine_module,
        "get_engine_info",
        lambda: EngineInfo(
            package_version="9.0.0",
            projectspec_protocols=(99,),
            component_manifest_protocols=(1,),
            metadata_version=1,
        ),
    )

    result = runner.invoke(app, ["list", *output_flags])

    assert result.exit_code == 3, result.output
    assert result.stdout == ""
    assert "9.0.0" in result.stderr


def test_list_json_discovery_failure_leaves_stdout_empty(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def broken_discovery() -> tuple[ComponentDescriptor, ...]:
        raise ForgeEngineError(
            code=EngineErrorCode.COMPONENT_DISCOVERY_FAILED,
            operation="discover",
            message="Could not read the catalogue.",
        )

    monkeypatch.setattr(engine_module, "_discover_components", broken_discovery)
    result = runner.invoke(app, ["list", "--json"])

    assert result.exit_code == 1
    assert result.stdout == ""
    assert "Could not read the catalogue." in result.stderr
