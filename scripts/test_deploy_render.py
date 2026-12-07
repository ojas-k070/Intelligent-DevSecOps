import io
import unittest
from unittest.mock import Mock, call

from deploy_render import DeployError, deploy


class DeploymentTest(unittest.TestCase):
    def setUp(self):
        self.render = Mock()
        self.render.previous_live.return_value = {"id": "dep-previous"}
        self.render.request.return_value = {"id": "dep-candidate"}
        self.output = io.StringIO()
        self.revision = "a" * 40

    def test_deploys_and_verifies_the_exact_commit(self):
        deploy(self.render, self.revision, self.output)
        self.render.request.assert_called_once_with("/deploys", {"commitId": self.revision})
        self.render.wait_live.assert_called_once_with("dep-candidate")
        self.render.verify.assert_called_once_with("dep-candidate", self.revision)
        self.assertEqual(self.output.getvalue(), "")

    def test_a_failed_build_is_never_promoted_or_rolled_back(self):
        self.render.wait_live.side_effect = DeployError("build failed")
        with self.assertRaisesRegex(DeployError, "build failed"):
            deploy(self.render, self.revision, self.output)
        self.render.request.assert_called_once()
        self.render.verify.assert_not_called()

    def test_unhealthy_release_restores_previous_release(self):
        self.render.request.side_effect = [{"id": "dep-candidate"}, {"id": "dep-rollback"}]
        self.render.verify.side_effect = [DeployError("wrong commit served"), None]
        with self.assertRaisesRegex(DeployError, "wrong commit served"):
            deploy(self.render, self.revision, self.output)
        self.render.request.assert_has_calls([
            call("/deploys", {"commitId": self.revision}),
            call("/rollback", {"deployId": "dep-previous"}),
        ])
        self.render.verify.assert_has_calls([
            call("dep-candidate", self.revision), call("dep-rollback", None),
        ])
        self.assertEqual(self.output.getvalue(), "rollback=restored\n")

    def test_rollback_failure_is_reported(self):
        self.render.request.side_effect = [{"id": "dep-candidate"}, DeployError("rollback rejected")]
        self.render.verify.side_effect = DeployError("unhealthy")
        with self.assertRaisesRegex(DeployError, "unhealthy"):
            deploy(self.render, self.revision, self.output)
        self.assertEqual(self.output.getvalue(), "rollback=failed\n")

    def test_rehearsal_refuses_to_deploy_a_different_commit(self):
        with self.assertRaisesRegex(DeployError, "exact commit"):
            deploy(self.render, self.revision, self.output, rehearsal=True)
        self.render.request.assert_not_called()

    def test_rehearsal_rolls_back_the_already_live_commit(self):
        self.render.previous_live.return_value["commit"] = {"id": self.revision}
        self.render.request.side_effect = [{"id": "dep-candidate"}, {"id": "dep-rollback"}]
        with self.assertRaisesRegex(DeployError, "deliberately rejected"):
            deploy(self.render, self.revision, self.output, rehearsal=True)
        self.render.verify.assert_has_calls([
            call("dep-previous", self.revision),
            call("dep-candidate", self.revision),
            call("dep-rollback", self.revision),
        ])
        self.assertEqual(self.output.getvalue(), "rollback=restored\n")
