"""اختبارات سلامة الوكيل المقيّد ومتعدد المزوّدين (scripts/agent.py)."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mes_cli import agent  # noqa: E402


class AgentSafetyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "src").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def test_rejects_path_escape_and_drive_prefixes(self):
        for bad in ("../outside.txt", "/etc/passwd", r"\Windows\win.ini", "C:escape.txt"):
            with self.assertRaises(ValueError, msg=bad):
                agent._safe_path(self.root, bad)

    def test_rejects_secret_files_and_extensions(self):
        for secret in (".env", ".env.production", "config/secrets/key.txt", "certs/server.pem", "certs/priv.key", "id_rsa"):
            with self.assertRaises(ValueError, msg=secret):
                agent._safe_path(self.root, secret)

    def test_allows_normal_source_file_with_credentials_in_name(self):
        p = agent._safe_path(self.root, "src/credentials_validator.py")
        self.assertEqual(p.name, "credentials_validator.py")

    def test_rejects_dependency_directory(self):
        with self.assertRaises(ValueError):
            agent._safe_path(self.root, "node_modules/pkg/index.js")

    def test_write_and_read_project_file(self):
        result = agent._write_file(self.root, "src/main.py", 'print("hello")\n')
        self.assertEqual(result["written"], "src/main.py")
        self.assertIn("hello", agent._read_file(self.root, "src/main.py")["content"])

    def test_first_update_creates_normalized_backup_even_with_backslashes(self):
        target = self.root / "src" / "main.py"
        target.write_text("old", encoding="utf-8")
        res = agent._write_file(self.root, r"src\main.py", "new")
        backup = self.root / ".mes-artifacts" / "backups" / "src__main.py.bak"
        self.assertTrue(res["backup_created"])
        self.assertEqual(backup.read_text(encoding="utf-8"), "old")
        self.assertEqual(target.read_text(encoding="utf-8"), "new")

    def test_checks_require_explicit_opt_in(self):
        res = agent._run_check(self.root, "pytest", allowed=False)
        self.assertEqual(res["status"], "approval_required")

    def test_resolve_project_python_prefers_project_venv(self):
        vpy = self.root / ".venv" / ("Scripts" if sys.platform == "win32" else "bin") / ("python.exe" if sys.platform == "win32" else "python")
        vpy.parent.mkdir(parents=True, exist_ok=True)
        vpy.write_text("", encoding="utf-8")
        self.assertEqual(Path(agent._resolve_project_python(self.root)), vpy)

    def test_resolve_provider_auto_detection(self):
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "test-gem"}, clear=True):
            prov, model, key, _ = agent.resolve_provider("auto", None, None)
            self.assertEqual(prov, "gemini")
            self.assertEqual(key, "test-gem")
            self.assertIn("gemini", model)
        with mock.patch.dict(os.environ, {"OPENAI_API_KEY": "test-oa"}, clear=True):
            prov, _, key, url = agent.resolve_provider("auto", None, None)
            self.assertEqual(prov, "openai")
            self.assertEqual(key, "test-oa")
            self.assertIn("openai.com", url)

    def test_mocked_gemini_tool_loop_writes_file(self):
        calls = [
            (None, [{"id": "c0", "name": "write_project_file", "args": {"path": "src/out.txt", "content": "done\n"}}],
             {"role": "model", "parts": [{"functionCall": {"name": "write_project_file", "args": {"path": "src/out.txt", "content": "done\n"}}}]},
             {"input_tokens": 10, "output_tokens": 5}),
            ("Completed cleanly.", [], {"role": "model", "parts": [{"text": "Completed cleanly."}]}, {"input_tokens": 10, "output_tokens": 4}),
        ]
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "fake-key", "PATH": os.environ.get("PATH", "")}, clear=True):
            with mock.patch.object(agent, "_step_gemini", side_effect=calls):
                rc = agent.run_agent(self.root, "Create src/out.txt", max_steps=5, allow_checks=False, provider="gemini")
        self.assertEqual(rc, 0)
        self.assertEqual((self.root / "src" / "out.txt").read_text(encoding="utf-8"), "done\n")
        runs_dir = self.root / ".mes-artifacts" / "agent-runs"
        self.assertEqual(len(list(runs_dir.glob("*.json"))), 1)

    def test_search_files_skips_secrets_and_finds_source(self):
        (self.root / "src" / "app.py").write_text("def verify_token():\n    return True\n", encoding="utf-8")
        (self.root / ".env").write_text("verify_token=secret\n", encoding="utf-8")
        res = agent._search_files(self.root, "verify_token")
        files = {m["file"] for m in res["matches"]}
        self.assertEqual(files, {"src/app.py"})

    def test_worktree_isolation_keeps_main_tree_clean(self):
        if not shutil.which("git"):
            self.skipTest("git not available")
        subprocess.run(["git", "init"], cwd=self.root, capture_output=True, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=self.root, capture_output=True, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=self.root, capture_output=True, check=True)
        (self.root / "src" / "base.txt").write_text("base\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.root, capture_output=True, check=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=self.root, capture_output=True, check=True)

        self.assertTrue(agent._git_status_diff(self.root)["is_git_repo"])
        calls = [
            (None, [{"id": "c0", "name": "write_project_file", "args": {"path": "src/wt_only.txt", "content": "isolated\n"}}],
             {"role": "model", "parts": [{"functionCall": {"name": "write_project_file", "args": {"path": "src/wt_only.txt", "content": "isolated\n"}}}]},
             {"input_tokens": 10, "output_tokens": 5}),
            ("Done in worktree.", [], {"role": "model", "parts": [{"text": "Done in worktree."}]}, {"input_tokens": 10, "output_tokens": 4}),
        ]
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "fake-key", "PATH": os.environ.get("PATH", "")}, clear=True):
            with mock.patch.object(agent, "_step_gemini", side_effect=calls):
                rc = agent.run_agent(self.root, "Create isolated file", max_steps=4, provider="gemini", worktree=True)
        self.assertEqual(rc, 0)
        self.assertFalse((self.root / "src" / "wt_only.txt").exists())
        wt_matches = list((self.root / ".mes-artifacts" / "worktrees").rglob("wt_only.txt"))
        self.assertEqual(len(wt_matches), 1)


if __name__ == "__main__":
    unittest.main()
