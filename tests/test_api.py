import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        app.state.allowed_root = self.root
        app.state.scans.clear()
        self.client = TestClient(app)

    def make_repo(self, name="repo"):
        path = self.root / name
        path.mkdir()
        return path

    def scan(self, path):
        return self.client.post("/scan", json={"path": str(path)})

    def test_success_and_report_retrieval(self):
        repo = self.make_repo()
        (repo / "README.md").write_text("hello", encoding="utf-8")
        response = self.scan(repo)
        self.assertEqual(response.status_code, 201)
        scan_id = response.json()["scan_id"]
        self.assertEqual(response.json()["report"]["root_files"]["readme"], "README.md")
        self.assertEqual(self.client.get(f"/scan/{scan_id}").status_code, 200)
        self.assertIn("Repo health", self.client.get(f"/scan/{scan_id}/report").json()["report"]["formatted_report"])

    def test_invalid_and_missing_directories(self):
        self.assertEqual(self.scan(self.root / "missing").status_code, 400)
        file_path = self.root / "file.txt"
        file_path.write_text("x", encoding="utf-8")
        self.assertEqual(self.scan(file_path).status_code, 400)

    def test_missing_path_and_unknown_fields_are_rejected(self):
        self.assertEqual(self.client.post("/scan", json={}).status_code, 422)
        self.assertEqual(self.client.post("/scan", json={"path": str(self.root), "extra": 1}).status_code, 422)

    def test_empty_repository(self):
        response = self.scan(self.make_repo())
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["report"]["file_statistics"]["files"], 0)

    def test_outside_allowed_root_is_forbidden(self):
        other = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, other)
        self.assertEqual(self.scan(other).status_code, 403)

    def test_git_unavailable_is_reported_without_failure(self):
        repo = self.make_repo()
        (repo / ".git").mkdir()
        with patch("git_files.git_program", return_value=None), patch("checks.git_program", return_value=None):
            response = self.scan(repo)
        self.assertEqual(response.status_code, 201)
        self.assertFalse(response.json()["report"]["git"]["installed"])

    def test_security_and_duplicate_findings_hide_secret_values(self):
        repo = self.make_repo()
        secret = "top-secret-token-value"
        (repo / ".env").write_text(f"API_KEY={secret}", encoding="utf-8")
        (repo / "one.txt").write_text("same bytes", encoding="utf-8")
        (repo / "two.txt").write_text("same bytes", encoding="utf-8")
        response = self.scan(repo)
        self.assertEqual(response.status_code, 201)
        self.assertIn("Sensitive environment file", response.text)
        self.assertIn(["one.txt", "two.txt"], response.json()["report"]["duplicate_groups"])
        self.assertNotIn(secret, response.text)

    def test_unknown_scan_id(self):
        self.assertEqual(self.client.get("/scan/not-a-scan").status_code, 404)


if __name__ == "__main__":
    unittest.main()
