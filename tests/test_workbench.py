"""اختبارات بيئة العمل الموحّدة MES v3 (scripts/mes.py)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import mes  # noqa: E402


class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_detect_multi_stack_and_js_hints(self):
        (self.root / "requirements.txt").write_text("pytest\n", encoding="utf-8")
        (self.root / "package.json").write_text(json.dumps({"dependencies": {"react": "^19.0.0", "next": "^15.0.0"}}), encoding="utf-8")
        info = mes.detect(self.root)
        self.assertIn("python", info["stacks"])
        self.assertIn("javascript", info["stacks"])
        self.assertIn("React", info["framework_hints"])
        self.assertIn("Next.js", info["framework_hints"])

    def test_prepare_dry_run_does_not_execute_install(self):
        (self.root / "requirements.txt").write_text("pytest\n", encoding="utf-8")
        plan = mes.prepare(self.root, install=False)
        self.assertFalse(plan["install_requested"])
        self.assertTrue(any(t["status"] == "planned" for t in plan["tasks"]))
        self.assertFalse((self.root / ".venv").exists())

    def test_audit_detects_secret_and_dashboard_escapes_xss(self):
        (self.root / "app.py").write_text('API_KEY = "supersecretvalue123"\n', encoding="utf-8")  # mes:ignore
        (self.root / ".env").write_text("DB_PASS=12345\n", encoding="utf-8")

        res = mes.audit(self.root)
        checks = {f["check"] for f in res["findings"]}
        self.assertIn("hardcoded-credential", checks)
        self.assertIn("sensitive-file", checks)

        # Ensure XSS payload in finding message/file is HTML-escaped
        res["findings"].append({"severity": "high", "check": "xss-test", "message": "<img src=x onerror=alert(1)>", "file": "<script>alert(1)</script>.py"})
        html_out = mes.render_dashboard_html(res, mes.score(res))
        self.assertNotIn("<script>alert(1)</script>", html_out)
        self.assertNotIn("<img src=x onerror=alert(1)>", html_out)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html_out)

    def test_unified_init_validate_and_release_check(self):
        proj = self.root / "app"
        res = mes.init_project(proj, name="My App", profile="standard", mode="new")
        self.assertEqual(res["profile"], "standard")
        self.assertGreater(res["copied"], 50)
        self.assertEqual(mes.main(["validate", "--root", str(proj), "--strict"]), 0)
        self.assertEqual(mes.main(["score", str(proj)]), 0)
        self.assertEqual(mes.main(["report", str(proj)]), 0)
        self.assertTrue((proj / ".mes-artifacts" / "audit-report.md").is_file())
        self.assertEqual(mes.main(["dashboard", str(proj)]), 0)
        self.assertTrue((proj / ".mes-artifacts" / "dashboard.html").is_file())
        # Adding a hardcoded secret must block release-check
        (proj / "leak.py").write_text('TOKEN = "ghp_123456789012345678901234567890123456"\n', encoding="utf-8")  # mes:ignore
        self.assertEqual(mes.main(["release-check", str(proj)]), 1)


if __name__ == "__main__":
    unittest.main()
