"""Deploy a tested Git revision to Render and verify the public service."""

import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class DeployError(Exception):
    pass


class Render:
    def __init__(self, service_id, url, token):
        if not re.fullmatch(r"srv-[a-z0-9]+", service_id):
            raise DeployError("Invalid Render service ID.")
        if not re.fullmatch(r"https://[a-z0-9-]+\.onrender\.com", url):
            raise DeployError("Use the HTTPS onrender.com service URL.")
        if not token:
            raise DeployError("Save a replacement RENDER_API_KEY in GitHub Actions secrets.")
        self.api = f"https://api.render.com/v1/services/{service_id}"
        self.url = url
        self.token = token

    def request(self, path, body=None):
        request = Request(
            self.api + path,
            data=json.dumps(body).encode() if body is not None else None,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
        )
        try:
            with urlopen(request, timeout=15) as response:
                return json.load(response)
        except HTTPError as error:
            raise DeployError(f"Render API returned HTTP {error.code} for {path}.") from error
        except (URLError, OSError, ValueError) as error:
            raise DeployError(f"Render API request failed for {path}.") from error

    def previous_live(self):
        deploys = self.request("/deploys?limit=20")
        return next((row["deploy"] for row in deploys if row["deploy"]["status"] == "live"), None)

    def wait_live(self, deployment_id):
        deadline = time.monotonic() + 480
        last_status = None
        while time.monotonic() < deadline:
            status = self.request(f"/deploys/{deployment_id}")["status"]
            if status != last_status:
                print(f"Render deploy {deployment_id}: {status}", flush=True)
                last_status = status
            if status == "live":
                return
            if status in {"deactivated", "build_failed", "update_failed", "canceled", "pre_deploy_failed"}:
                raise DeployError(f"Render did not promote deploy {deployment_id} ({status}).")
            time.sleep(5)
        raise DeployError(f"Timed out waiting for Render deploy {deployment_id}.")

    def verify(self, deployment_id, revision=None):
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            try:
                request = Request(
                    f"{self.url}/health?deploy={deployment_id}",
                    headers={"Cache-Control": "no-cache"},
                )
                with urlopen(request, timeout=8) as response:
                    if (
                        response.status == 200
                        and json.load(response).get("status") == "ok"
                        and (revision is None or response.headers.get("X-Release-Commit") == revision)
                    ):
                        return
            except (URLError, OSError, ValueError):
                pass
            time.sleep(3)
        raise DeployError("Public health verification failed for the active deploy.")


def deploy(render, revision, output, *, rehearsal=False):
    previous = render.previous_live()
    if rehearsal:
        if not previous or (previous.get("commit") or {}).get("id") != revision:
            raise DeployError("Rehearsal requires this exact commit to be live before it starts.")
        render.verify(previous["id"], revision)
        print("Rollback rehearsal: redeploying the already-healthy commit.")
    candidate = render.request("/deploys", {"commitId": revision})
    if rehearsal and candidate["id"] == previous["id"]:
        raise DeployError("Render did not create a separate deploy for the rehearsal.")
    render.wait_live(candidate["id"])
    try:
        render.verify(candidate["id"], revision)
        if rehearsal:
            raise DeployError("Rehearsal: deliberately rejected the healthy candidate to exercise rollback.")
    except DeployError:
        if not previous:
            print("No previous live deploy is available for rollback.")
            raise
        try:
            rollback = render.request("/rollback", {"deployId": previous["id"]})
            render.wait_live(rollback["id"])
            render.verify(rollback["id"], revision if rehearsal else None)
        except DeployError as rollback_error:
            print(f"Rollback failed: {rollback_error}", file=sys.stderr)
            output.write("rollback=failed\n")
        else:
            print("Rollback restored the previous healthy release.")
            output.write("rollback=restored\n")
        raise
    print(f"Render deploy {candidate['id']} is healthy and serves {revision}.")


def main():
    revision = os.environ.get("GITHUB_SHA", "")
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise DeployError("Expected a full Git commit SHA.")
    render = Render(
        os.environ.get("RENDER_SERVICE_ID", ""),
        os.environ.get("RENDER_SERVICE_URL", ""),
        os.environ.get("RENDER_API_KEY", ""),
    )
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        deploy(render, revision, output, rehearsal=os.environ.get("RENDER_ROLLBACK_REHEARSAL") == "true")


if __name__ == "__main__":
    try:
        main()
    except DeployError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
