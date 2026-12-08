"""Exercise the protected CI check used by the release workflow."""

from __future__ import annotations

import json
import subprocess
from unittest.mock import Mock

import pytest
import yaml

import check_release_ci
from check_workflows import WORKFLOW_DIR

SHA = "a" * 40
REPO = "example/create-forge"
RUN = {
    "id": 42,
    "run_number": 18,
    "run_attempt": 2,
    "path": ".github/workflows/ci.yml",
    "head_branch": "main",
    "event": "push",
    "head_sha": SHA,
    "status": "completed",
    "conclusion": "success",
}
CHECK = {
    "name": "All checks passed",
    "run_id": 42,
    "run_attempt": 2,
    "head_sha": SHA,
    "status": "completed",
    "conclusion": "success",
}


def response(*pages: object) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(["gh"], 0, stdout=json.dumps(pages))


@pytest.fixture
def gh(monkeypatch: pytest.MonkeyPatch) -> Mock:
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setenv("GITHUB_REPOSITORY", REPO)
    monkeypatch.setenv("GITHUB_SHA", SHA)
    runner = Mock()
    monkeypatch.setattr(subprocess, "run", runner)
    return runner


def test_release_accepts_success_for_dispatched_sha_and_attempt(
    gh: Mock, capsys: pytest.CaptureFixture[str]
) -> None:
    gh.side_effect = [
        response({"workflow_runs": [RUN]}),
        response({"jobs": [{"name": "Dependency audit"}]}, {"jobs": [CHECK]}),
    ]
    assert check_release_ci.main() == 0
    commands = [call.args[0] for call in gh.call_args_list]
    assert commands == [
        [
            "gh",
            "api",
            "--paginate",
            "--slurp",
            f"repos/{REPO}/actions/workflows/ci.yml/runs"
            f"?branch=main&event=push&head_sha={SHA}&per_page=100",
        ],
        [
            "gh",
            "api",
            "--paginate",
            "--slurp",
            f"repos/{REPO}/actions/runs/42/attempts/2/jobs?per_page=100",
        ],
    ]
    assert f'CI run 42, attempt 2 passed "All checks passed" for {SHA}' in (
        capsys.readouterr().out
    )


@pytest.mark.parametrize(
    "overrides",
    [
        {"head_sha": "b" * 40},
        {"head_branch": "release-candidate"},
        {"event": "pull_request"},
        {"event": "workflow_dispatch"},
        {"path": ".github/workflows/runner-canary.yml"},
        {"status": "in_progress", "conclusion": None},
        {"conclusion": "failure"},
        {"conclusion": "cancelled"},
    ],
)
def test_release_rejects_wrong_or_unsuccessful_run(
    gh: Mock, overrides: dict[str, object]
) -> None:
    gh.return_value = response({"workflow_runs": [RUN | overrides]})
    assert check_release_ci.main() == 1
    gh.assert_called_once()


def test_release_rejects_missing_push_run(
    gh: Mock, capsys: pytest.CaptureFixture[str]
) -> None:
    gh.return_value = response({"workflow_runs": []})
    assert check_release_ci.main() == 1
    assert "No protected CI push run" in capsys.readouterr().out
    gh.assert_called_once()


def test_release_rejects_older_success_when_newest_run_failed(gh: Mock) -> None:
    newer = RUN | {"id": 43, "run_number": 19, "conclusion": "failure"}
    gh.return_value = response({"workflow_runs": [RUN, newer]})
    assert check_release_ci.main() == 1
    gh.assert_called_once()


@pytest.mark.parametrize(
    "jobs",
    [
        [],
        [CHECK | {"name": "All checks passed (canary)"}],
        [CHECK, CHECK],
        [CHECK | {"run_id": 41}],
        [CHECK | {"run_attempt": 1}],
        [CHECK | {"head_sha": "b" * 40}],
        [CHECK | {"conclusion": "skipped"}],
        [CHECK | {"conclusion": "cancelled"}],
        [CHECK | {"conclusion": "failure"}],
    ],
)
def test_release_requires_the_successful_aggregate_job(
    gh: Mock, jobs: list[dict[str, object]]
) -> None:
    gh.side_effect = [response({"workflow_runs": [RUN]}), response({"jobs": jobs})]
    assert check_release_ci.main() == 1


def test_release_fails_when_actions_api_is_unavailable(
    gh: Mock, capsys: pytest.CaptureFixture[str]
) -> None:
    gh.side_effect = subprocess.CalledProcessError(1, ["gh"])
    assert check_release_ci.main() == 1
    assert "Could not verify GitHub Actions CI evidence" in capsys.readouterr().out


def test_release_ref_must_be_main(gh: Mock, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GITHUB_REF", "refs/heads/release-candidate")
    assert check_release_ci.main() == 1
    gh.assert_not_called()


def test_release_and_dry_run_require_evidence_and_audit() -> None:
    workflows = {
        name: yaml.safe_load((WORKFLOW_DIR / f"{name}.yml").read_text(encoding="utf-8"))
        for name in ("ci", "release")
    }
    jobs = workflows["release"]["jobs"]
    evidence = jobs["ci-evidence"]
    assert evidence["permissions"] == {"actions": "read", "contents": "read"}
    assert "if" not in evidence
    assert "if" not in jobs["audit"]
    assert "if" not in jobs["release"]
    assert set(jobs["release"]["needs"]) == {"audit", "ci-evidence"}
    assert jobs["publish"]["needs"] == "release"
    assert any(
        step.get("run") == "python3 scripts/check_release_ci.py"
        for step in evidence["steps"]
    )
    assert (
        workflows["ci"]["jobs"]["all-green"]["name"] == check_release_ci.REQUIRED_CHECK
    )
