import os
import sys
import tempfile
import unittest
from pathlib import Path

TEST_DATA = tempfile.mkdtemp(prefix="portfolio-tests-")
os.environ["DATA_DIR"] = TEST_DATA
os.environ["SECRET_KEY"] = "test-secret-key-for-unit-tests-only-12345"
os.environ["ADMIN_USERNAME"] = "test-admin"
os.environ["ADMIN_PASSWORD"] = "test-password"

sys.path.insert(0, str(Path(__file__).parent))
from app import app, connect_db  # noqa: E402


class PortfolioTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.client = app.test_client()
        with connect_db() as db:
            db.execute("DELETE FROM messages")
            db.execute("DELETE FROM projects")

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "ok")

    def test_contact_rejects_incomplete_data(self):
        response = self.client.post("/api/contact", json={"name": "Test"})
        self.assertEqual(response.status_code, 400)

    def test_contact_saves_valid_message(self):
        response = self.client.post("/api/contact", json={
            "name": "Test User",
            "email": "test@example.com",
            "subject": "Hello",
            "message": "A test message"
        })
        self.assertEqual(response.status_code, 200)
        with connect_db() as db:
            count = db.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
        self.assertEqual(count, 1)

    def test_admin_login_and_project_creation(self):
        response = self.client.post("/admin/login", data={
            "username": "test-admin",
            "password": "test-password"
        })
        self.assertEqual(response.status_code, 302)

        response = self.client.post("/admin/projects", data={
            "title": "Test project",
            "description": "A project created by the unit test",
            "technologies": "Python, Flask",
            "project_url": "https://example.com"
        })
        self.assertEqual(response.status_code, 302)

        response = self.client.get("/api/projects")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json[0]["title"], "Test project")

    def test_admin_dashboard_requires_login(self):
        response = self.client.get("/admin")
        self.assertEqual(response.status_code, 302)


if __name__ == "__main__":
    unittest.main()
