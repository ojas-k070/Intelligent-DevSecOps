"""Read CI/CD workflow status from the configured GitHub repository."""

import os
import re

import requests


STEPS = (
    ("Build", "Build Docker image", "build-and-verify"),
    ("Security", "Check container security requirements", "build-and-verify"),
    ("Test", "Test the running application", "build-and-verify"),
    ("Deployment", "Deploy and verify the release", "deploy"),
    ("Rollback", "Verify rollback outcome", "deploy"),
)


class PipelineError(Exception):
    """A GitHub error that can be shown in the dashboard."""


def fetch_github(path, params=None, *, field):
    repository = os.environ.get("PIPELINE_GITHUB_REPOSITORY", "").strip()
    if not re.fullmatch(r"[A-Za-z0-9-]+/(?!\.{1,2}$)[A-Za-z0-9_.-]+", repository):
        raise PipelineError("Set PIPELINE_GITHUB_REPOSITORY to owner/repository.")

    headers = {"Accept": "application/vnd.github+json"}
    token = os.environ.get("PIPELINE_GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        response = requests.get(
            f"https://api.github.com/repos/{repository}/actions/{path}",
            params=params,
            headers=headers,
            timeout=6,
        )
        response.raise_for_status()
        records = response.json()[field]
        if not isinstance(records, list):
            raise ValueError("Expected a list")
    except requests.HTTPError as error:
        if error.response.status_code in (403, 429):
            raise PipelineError("GitHub denied access or rate-limited the request. Check token access and try again later.") from error
        if error.response.status_code == 404:
            raise PipelineError("GitHub could not find this workflow or run. Check the repository, token access, and that the workflow has been pushed.") from error
        raise PipelineError("GitHub could not return pipeline data.") from error
    except (requests.RequestException, ValueError, KeyError, TypeError) as error:
        raise PipelineError("GitHub could not return pipeline data.") from error
    return repository, records


def recent_runs():
    repository, runs = fetch_github("workflows/ci.yml/runs", {"per_page": 10}, field="workflow_runs")
    return [
        {
            "id": run["id"],
            "number": run["run_number"],
            "attempt": run["run_attempt"],
            "commit": run["head_sha"],
            "branch": run["head_branch"],
            "event": run["event"],
            "rehearsal": run.get("display_title") == "Rollback rehearsal",
            "status": run["conclusion"] or run["status"],
            "createdAt": run["created_at"],
            "url": f"https://github.com/{repository}/actions/runs/{int(run['id'])}",
        }
        for run in runs
    ]


def run_stages(run_id, attempt):
    _, jobs = fetch_github(f"runs/{run_id}/attempts/{attempt}/jobs", field="jobs")
    jobs_by_name = {job["name"]: job for job in jobs}
    stages = []
    for label, step_name, job_name in STEPS:
        job = jobs_by_name.get(job_name, {})
        step = next((step for step in job.get("steps", []) if step["name"] == step_name), None)
        if step:
            state = step["conclusion"] or step["status"]
        else:
            state = "unavailable"
            if job.get("conclusion") == "skipped":
                state = "skipped"
            elif job.get("status") in ("queued", "in_progress", "waiting", "pending"):
                state = "pending"
        stages.append({"name": label, "status": state})
    return stages
