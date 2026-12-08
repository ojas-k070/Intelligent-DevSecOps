"""Verify the pipeline API with representative GitHub Actions responses."""

import io
import json
import os
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import requests

from app import app
from database import get_db
from modules.auth import authenticate, register_user


class PipelineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with app.app_context():
            cls.admin_headers = {"Authorization": f"Bearer {authenticate('admin', 'admin123')}"}
            register_user("pipeline-test-user", "pipeline-test-password")
            token = authenticate("pipeline-test-user", "pipeline-test-password")
            cls.user_headers = {"Authorization": f"Bearer {token}"}

    def setUp(self):
        self.client = app.test_client()
        self.addCleanup(patch.stopall)
        patch("api_routes._scan_service", None).start()
        patch.dict(os.environ, {
            "PIPELINE_GITHUB_REPOSITORY": "example/devsecops",
            "PIPELINE_GITHUB_TOKEN": "test-token",
        }).start()
        self.github = patch("modules.pipeline.requests.get").start()

    def test_pipeline_requires_admin(self):
        self.assertEqual(self.client.get("/api/v2/pipeline/runs").status_code, 401)
        response = self.client.get("/api/v2/pipeline/runs", headers=self.user_headers)
        self.assertEqual(response.status_code, 403)
        self.github.assert_not_called()

    def test_recent_runs(self):
        self.github.return_value.json.return_value = {"workflow_runs": [{
            "id": 42, "run_number": 7, "run_attempt": 2, "head_sha": "a" * 40,
            "head_branch": "main", "event": "push", "conclusion": "failure",
            "status": "completed", "created_at": "2026-01-01T00:00:00Z",
        }]}
        response = self.client.get("/api/v2/pipeline/runs", headers=self.admin_headers)
        self.assertEqual(response.status_code, 200)
        run = response.json["data"]["runs"][0]
        self.assertEqual(run["attempt"], 2)
        self.assertEqual(run["status"], "failure")
        self.assertEqual(run["url"], "https://github.com/example/devsecops/actions/runs/42")
        self.assertNotIn("test-token", response.get_data(as_text=True))
        self.assertEqual(self.github.call_args.kwargs["headers"]["Authorization"], "Bearer test-token")

    def test_failure_and_successful_rollback_are_separate(self):
        def step(name, conclusion):
            return {"name": name, "status": "completed", "conclusion": conclusion}

        self.github.return_value.json.return_value = {"jobs": [
            {"name": "build-and-verify", "steps": [
                step("Build Docker image", "success"),
                step("Check container security requirements", "success"),
                step("Test the running application", "success"),
            ]},
            {"name": "deploy", "steps": [
                step("Deploy and verify the release", "failure"),
                step("Verify rollback outcome", "success"),
            ]},
        ]}
        response = self.client.get("/api/v2/pipeline/runs/42/attempts/2", headers=self.admin_headers)
        self.assertEqual(response.status_code, 200)
        stages = response.json["data"]["stages"]
        self.assertEqual(
            {stage["name"]: stage["status"] for stage in stages},
            {"Build": "success", "Security": "success", "Test": "success",
             "Deployment": "failure", "Rollback": "success"},
        )
        self.assertTrue(self.github.call_args.args[0].endswith("/runs/42/attempts/2/jobs"))

    def test_unconfigured_and_rate_limited(self):
        with patch.dict(os.environ, {"PIPELINE_GITHUB_REPOSITORY": ""}):
            response = self.client.get("/api/v2/pipeline/runs", headers=self.admin_headers)
        self.assertEqual(response.status_code, 503)
        self.assertIn("PIPELINE_GITHUB_REPOSITORY", response.json["message"])
        self.github.assert_not_called()

        self.github.return_value.raise_for_status.side_effect = requests.HTTPError(
            response=Mock(status_code=429)
        )
        response = self.client.get("/api/v2/pipeline/runs", headers=self.admin_headers)
        self.assertEqual(response.status_code, 503)
        self.assertIn("rate-limited", response.json["message"])

    def test_file_upload_without_openrouter(self):
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": ""}):
            response = self.client.post(
                "/api/v2/scan",
                headers=self.admin_headers,
                data={"mode": "upload", "file": (io.BytesIO(b"print('demo')\n"), "demo.py")},
            )
        self.assertEqual(response.status_code, 201, response.json)
        result = response.json["data"]
        self.assertIn("Static analysis reported", result["executiveSummary"])
        report = self.client.get("/" + result["reportPath"])
        self.assertEqual(report.status_code, 200)
        self.assertIn(b"OpenRouter is not configured", report.data)
        report.close()

    def test_scan_rejects_session_for_missing_account(self):
        user = register_user("removed-scan-user", "local-test-password")
        token = authenticate(user["username"], "local-test-password")
        db = get_db()
        db.execute("DELETE FROM users WHERE id = ?", (user["id"],))
        db.commit()
        response = self.client.post(
            "/api/v2/scan",
            headers={"Authorization": f"Bearer {token}"},
            data={"mode": "upload", "file": (io.BytesIO(b"print('demo')\n"), "demo.py")},
        )
        self.assertEqual(response.status_code, 401)

    def test_pasted_code_recovers_from_invalid_ai_findings(self):
        with (
            patch.dict(os.environ, {"OPENROUTER_API_KEY": "test-key"}),
            patch(
                "modules.ai_analyzer.AISecurityAnalyzer._call_ai",
                return_value='{"analyzed_vulnerabilities": ["unexpected plain text"]}',
            ) as provider,
        ):
            response = self.client.post("/analyze", json={"mode": "paste", "code": "print(42)"})
        provider.assert_called_once()
        self.assertEqual(response.status_code, 200, response.json)
        self.assertIn("Static analysis reported", response.json["executive_summary"])
        report = self.client.get("/" + response.json["report_path"])
        self.assertEqual(report.status_code, 200)
        self.assertIn(b"No replacement code was generated", report.data)
        report.close()

    def test_javascript_upload_retries_when_ai_omits_remediation(self):
        initial = json.dumps({
            "analyzed_vulnerabilities": [{
                "category": "Hardcoded Secrets",
                "line_number": 1,
                "recommendation": "Read the value from the environment.",
            }],
            "secure_code": "",
        })
        corrected = json.dumps({"secure_code": "var demoToken = process.env.DEMO_TOKEN;\n"})
        with (
            patch.dict(os.environ, {"OPENROUTER_API_KEY": "test-key"}),
            patch("modules.ai_analyzer.AISecurityAnalyzer._call_ai", side_effect=[initial, corrected]) as provider,
        ):
            response = self.client.post(
                "/api/v2/scan",
                headers=self.admin_headers,
                data={"mode": "upload", "file": (io.BytesIO(b"var demoToken = 'sample';\n"), "demo.js")},
            )
        self.assertEqual(response.status_code, 201, response.json)
        self.assertEqual(provider.call_count, 2)
        self.assertIn("javascript", provider.call_args_list[0].args[0])
        report = self.client.get("/" + response.json["data"]["reportPath"])
        self.assertEqual(report.status_code, 200)
        self.assertIn(b"DEMO_TOKEN", report.data)
        self.assertNotIn(b"No replacement code was generated", report.data)
        report.close()

    def test_node_upload_uses_static_findings_when_ai_provides_no_fix(self):
        source = b"var password = 'example-password-only';\nmodule.exports = { password };\n"
        for ai_response in (requests.Timeout(), '{"analyzed_vulnerabilities": [], "secure_code": ""}'):
            with (
                self.subTest(ai_response=ai_response),
                patch.dict(os.environ, {"OPENROUTER_API_KEY": "test-key"}),
                patch("modules.ai_analyzer.AISecurityAnalyzer._call_ai", side_effect=[ai_response]),
            ):
                response = self.client.post(
                    "/analyze", data={"mode": "upload", "file": (io.BytesIO(source), "demo.js")},
                )
                self.assertEqual(response.status_code, 200, response.json)
                report = self.client.get("/" + response.json["report_path"])
                self.assertEqual(report.status_code, 200)
                self.assertIn(b"PASSWORD", report.data)
                self.assertNotIn(b"No replacement code was generated", report.data)
                report.close()

    def test_repository_scan_does_not_wait_for_ai(self):
        def populate_repository(_url, target):
            root = Path(target)
            root.mkdir()
            (root / "demo.py").write_text("print('demo')\n", encoding="utf-8")

        payload = {"mode": "github", "github_url": "https://github.com/example/demo.git"}
        with (
            patch.dict(os.environ, {"OPENROUTER_API_KEY": "test-key"}),
            patch("app.git.Repo.clone_from", side_effect=populate_repository),
            patch("modules.ai_analyzer.requests.post") as provider,
        ):
            guest = self.client.post("/analyze", json=payload)
            member = self.client.post("/api/v2/scan", json=payload, headers=self.admin_headers)
        self.assertEqual(guest.status_code, 200, guest.json)
        self.assertEqual(member.status_code, 201, member.json)
        self.assertIn("across 1 files", guest.json["executive_summary"])
        self.assertIn("across 1 files", member.json["data"]["executiveSummary"])
        provider.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
