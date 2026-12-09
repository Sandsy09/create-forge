"""FastAPI generation and HTTP smoke from the installed candidate wheel."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from tests.installed_client import ENGINE_VERSION, assert_success, run

if TYPE_CHECKING:
    from pathlib import Path

    from tests.installed_client import InstalledClient

pytestmark = pytest.mark.e2e


def test_installed_fastapi_catalogue_generation_and_smoke(
    installed_client: InstalledClient, tmp_path: Path
) -> None:
    console = str(installed_client.console)
    listing = run([console, "list", "--json"], tmp_path, env=installed_client.env)
    assert_success(listing, "list the installed provider catalogue")
    catalogue = json.loads(listing.stdout)
    assert (catalogue["schema_version"], catalogue["source"]) == (1, "engine")
    (service,) = [item for item in catalogue["components"] if item["id"] == "fastapi"]
    assert (service["kind"], service["name"]) == ("archetype", "FastAPI Service")

    project = tmp_path / "weather-api"
    generated = run(
        [
            console,
            "new",
            "Weather API",
            "--archetype",
            service["id"],
            "--yes",
            "--no-capabilities",
            "--no-platforms",
            "--component-option",
            "fastapi.enable_docs=false",
            "--path",
            str(project),
            "--data",
            "license=mit",
        ],
        tmp_path,
        env=installed_client.env,
    )
    assert_success(generated, "generate a FastAPI service with documentation disabled")
    recorded = json.loads(
        (project / ".forge" / "generation.json").read_text(encoding="utf-8")
    )
    assert recorded["provider"] == {
        "distribution": "forge-template",
        "version": ENGINE_VERSION,
    }
    assert recorded["spec"]["components"]["archetype"] == "fastapi"
    assert recorded["spec"]["component_options"]["fastapi"]["enable_docs"] is False
    assert (project / "uv.lock").is_file()

    # The generated suite issues HTTP requests to /health and the three
    # documentation routes through FastAPI's TestClient.
    check = run(
        [str(installed_client.uv), "run", "--locked", "poe", "check"],
        project,
        env=installed_client.env,
        timeout=600,
    )
    assert_success(check, "run the generated FastAPI service's checks")
