"""Smoke-test the public HTTP endpoints of the running container."""

import json
import os
import time
import unittest
from urllib.error import URLError
from urllib.request import urlopen


BASE_URL = os.environ.get("CI_APP_URL", "http://127.0.0.1:18080").rstrip("/")


class ContainerSmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        deadline = time.monotonic() + 45
        while True:
            try:
                with urlopen(f"{BASE_URL}/health", timeout=2):
                    return
            except (URLError, OSError):
                if time.monotonic() >= deadline:
                    raise
                time.sleep(1)

    def test_health_returns_ok(self):
        with urlopen(f"{BASE_URL}/health", timeout=5) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(json.load(response), {"status": "ok"})

    def test_home_serves_rebranded_ui(self):
        with urlopen(f"{BASE_URL}/", timeout=5) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.headers.get_content_type(), "text/html")
            self.assertIn(b"<title>Intelligent DevSecOps", response.read())


if __name__ == "__main__":
    unittest.main(verbosity=2)
