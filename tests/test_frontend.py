import unittest

from fastapi.testclient import TestClient

import api


class TestFrontendServing(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(api.app)

    def tearDown(self):
        self.client.close()

    def test_homepage_is_served_by_fastapi(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response.headers.get("content-type", ""))
        self.assertIn("DIVE AI", response.text)

    def test_frontend_assets_are_served(self):
        checks = (
            ("/script.js", "firebaseConfig"),
            ("/style.css", "body"),
            ("/profile.html", "Privacy &amp; permissions"),
        )
        for path, expected in checks:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertIn(expected, response.text)


if __name__ == "__main__":
    unittest.main()
