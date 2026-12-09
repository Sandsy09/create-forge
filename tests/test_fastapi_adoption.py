"""Exercise the real FastAPI descriptor through interactive CLI selection."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest
import questionary
from typer.testing import CliRunner

from create_forge import engine, lifecycle, staging
from create_forge.cli import app
from create_forge.config import UserConfig
from tests.installed_client import ENGINE_VERSION

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path


def test_interactive_fastapi_selection_records_the_documentation_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    for field in UserConfig.model_fields:
        monkeypatch.delenv(f"FORGE_{field.upper()}", raising=False)
    monkeypatch.setattr(
        staging,
        "create_uv_lock",
        lambda directory: (directory / "uv.lock").write_text(
            "version = 1\n", encoding="utf-8"
        ),
    )
    monkeypatch.setattr(lifecycle, "finalise_project", lambda directory: ())

    archetypes = [
        descriptor for descriptor in engine.discover() if descriptor.kind == "archetype"
    ]
    fastapi = next(
        descriptor for descriptor in archetypes if descriptor.id == "fastapi"
    )
    (option,) = fastapi.options
    assert (option.name, option.type, option.default) == (
        "enable_docs",
        "boolean",
        True,
    )

    def select(
        message: str, *, choices: Sequence[questionary.Choice], **_kwargs: object
    ) -> SimpleNamespace:
        assert message == "What are you building?"
        offered = [choice.value for choice in choices]
        assert offered == archetypes
        return SimpleNamespace(ask=lambda: offered[archetypes.index(fastapi)])

    def confirm(message: str, *, default: bool, **_kwargs: object) -> SimpleNamespace:
        assert message == option.description
        assert default is True
        return SimpleNamespace(ask=lambda: False)

    monkeypatch.setattr(questionary, "select", select)
    monkeypatch.setattr(questionary, "confirm", confirm)
    destination = tmp_path / "weather-api"

    result = CliRunner().invoke(
        app,
        [
            "new",
            "Weather API",
            "--path",
            str(destination),
            "--no-capabilities",
            "--no-platforms",
            "--data",
            "license=mit",
            "--data",
            "project_description=Weather service",
        ],
    )
    assert result.exit_code == 0, result.output
    document = json.loads(
        (destination / ".forge" / "generation.json").read_text(encoding="utf-8")
    )
    assert document["provider"]["version"] == ENGINE_VERSION
    assert document["spec"]["components"]["archetype"] == "fastapi"
    assert document["spec"]["component_options"]["fastapi"]["enable_docs"] is False
    assert (destination / "src" / "weather_api" / "app.py").is_file()
