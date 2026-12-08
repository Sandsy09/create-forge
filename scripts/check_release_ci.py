"""Require protected CI evidence for the commit dispatched for release."""

from __future__ import annotations

import json
import os
import subprocess
from typing import Any

WORKFLOW = ".github/workflows/ci.yml"
REQUIRED_CHECK = "All checks passed"


class EvidenceError(Exception):
    """The release is missing trusted CI evidence."""


def _records(endpoint: str, key: str) -> list[dict[str, Any]]:
    result = subprocess.run(  # noqa: S603 - fixed executable and API arguments
        ["gh", "api", "--paginate", "--slurp", endpoint],  # noqa: S607
        check=True,
        capture_output=True,
        encoding="utf-8",
    )
    pages: list[dict[str, list[dict[str, Any]]]] = json.loads(result.stdout)
    return [record for page in pages for record in page[key]]


def _require_ci(repo: str, sha: str) -> str:
    actions = f"repos/{repo}/actions"
    workflow_file = WORKFLOW.rsplit("/", 1)[1]
    runs = _records(
        f"{actions}/workflows/{workflow_file}/runs"
        f"?branch=main&event=push&head_sha={sha}&per_page=100",
        "workflow_runs",
    )
    if not runs:
        raise EvidenceError(f"No protected CI push run on main for {sha}.")

    run = max(runs, key=lambda run: run["run_number"])
    run_id, attempt = run["id"], run["run_attempt"]
    label = f"CI run {run_id}, attempt {attempt}"
    expected_run = {
        "path": WORKFLOW,
        "head_branch": "main",
        "event": "push",
        "head_sha": sha,
    }
    if any(run[key] != value for key, value in expected_run.items()):
        raise EvidenceError(f"{label} does not match protected CI on main for {sha}.")
    if (run["status"], run["conclusion"]) != ("completed", "success"):
        raise EvidenceError(
            f"{label} must succeed for {sha} "
            f"(status {run['status']}, conclusion {run['conclusion']})."
        )

    jobs = _records(
        f"{actions}/runs/{run_id}/attempts/{attempt}/jobs?per_page=100", "jobs"
    )
    checks = [job for job in jobs if job["name"] == REQUIRED_CHECK]
    if len(checks) != 1:
        raise EvidenceError(f'{label} must contain exactly one "{REQUIRED_CHECK}" job.')
    check = checks[0]
    expected_job = {
        "run_id": run_id,
        "run_attempt": attempt,
        "head_sha": sha,
        "status": "completed",
        "conclusion": "success",
    }
    if any(check[key] != value for key, value in expected_job.items()):
        raise EvidenceError(f'{label} lacks a matching successful "{REQUIRED_CHECK}".')
    return f'{label} passed "{REQUIRED_CHECK}" for {sha}.'


def main() -> int:
    """Check the dispatch ref and its CI evidence, failing closed on errors."""
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        print("::error::Dispatch releases from main.")
        return 1
    try:
        message = _require_ci(os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_SHA"])
    except EvidenceError as exc:
        print(
            f"::error::{exc} Wait for or rerun main's CI, then dispatch Release again."
        )
        return 1
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError, TypeError):
        print(
            "::error::Could not verify GitHub Actions CI evidence. Retry the release."
        )
        return 1
    print(message)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
