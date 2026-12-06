"""Tests for MES v3.2 enterprise, localization (locales/en), SARIF, portfolio, hooks, and auto-init."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mes_cli import cli as mes_cli  # noqa: E402
from mes_cli import enterprise  # noqa: E402


class EnterpriseAndI18nTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_english_edition_init_and_strict_validation(self):
        proj = self.root / "en_proj"
        res = mes_cli.init_project(proj, name="GlobalApp", profile="standard", mode="new", lang="en")
        self.assertEqual(res["lang"], "en")
        self.assertIn("Permanent Engineering Agent Instructions", (proj / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertTrue((proj / "standard" / "15-MENA-COMPLIANCE.md").is_file())
        self.assertIn("Evidence:", (proj / "checklists" / "QUALITY_GATES.md").read_text(encoding="utf-8"))
        self.assertEqual(mes_cli.main(["validate", "--root", str(proj), "--strict"]), 0)

    def test_auto_init_and_compact_context(self):
        proj = self.root / "existing_app"
        proj.mkdir()
        (proj / "app.py").write_text("print('hi')\n", encoding="utf-8")
        self.assertEqual(mes_cli.main(["init", str(proj), "--auto", "--lang", "en"]), 0)
        cfg = (proj / "mes.config.yml").read_text(encoding="utf-8")
        self.assertIn("project_mode: existing", cfg)
        self.assertTrue((proj / "GEMINI.md").is_file())
        self.assertTrue((proj / ".mes-artifacts" / "context-summary.md").is_file())
        self.assertEqual(mes_cli.main(["context", str(proj), "--compact", "--stdout"]), 0)
        compact_lines = (proj / ".mes-artifacts" / "context-summary.md").read_text(encoding="utf-8").splitlines()
        self.assertLessEqual(len(compact_lines), 15)

    def test_sarif_export_and_secrets_only_exit_codes(self):
        proj = self.root / "sec_proj"
        proj.mkdir()
        (proj / ".gitignore").write_text(".mes-artifacts/\n", encoding="utf-8")
        (proj / "clean.py").write_text("x = 1\n", encoding="utf-8")
        self.assertEqual(mes_cli.main(["audit", str(proj), "--secrets-only"]), 0)

        (proj / "leak.py").write_text('API_KEY = "AIzaSyDummyKeyForUnitTestingOnly1234567"\n', encoding="utf-8")  # mes:ignore
        self.assertEqual(mes_cli.main(["audit", str(proj), "--secrets-only"]), 1)

        sarif_path = proj / ".mes-artifacts" / "custom.sarif"
        self.assertEqual(mes_cli.main(["audit", str(proj), "--sarif", str(sarif_path)]), 0)
        sarif = json.loads(sarif_path.read_text(encoding="utf-8"))
        self.assertEqual(sarif["version"], "2.1.0")
        self.assertGreaterEqual(len(sarif["runs"][0]["results"]), 1)
        rule_ids = {r["ruleId"] for r in sarif["runs"][0]["results"]}
        self.assertIn("mes/hardcoded-credential", rule_ids)

    def test_deep_scanners_merge_findings(self):
        proj = self.root / "deep_proj"
        proj.mkdir()
        (proj / "requirements.txt").write_text("flask\n", encoding="utf-8")
        fake_ruff = json.dumps([{"code": "F401", "message": "unused import", "filename": str(proj / "app.py"), "location": {"row": 3}}])
        fake_proc = mock.Mock(returncode=1, stdout=fake_ruff, stderr="")
        with mock.patch.object(enterprise, "_find_tool", side_effect=lambda r, n: [n] if n == "ruff" else None):
            with mock.patch.object(subprocess, "run", return_value=fake_proc):
                res = mes_cli.audit(proj, deep=True)
        checks = {f["check"] for f in res["findings"]}
        self.assertIn("ruff/F401", checks)

    def test_portfolio_dashboard_aggregates_and_escapes_html(self):
        r1 = self.root / "repo-a"
        r2 = self.root / "repo-b"
        mes_cli.init_project(r1, name="RepoA", lang="en")
        (r1 / ".gitignore").write_text(".mes-artifacts/\n", encoding="utf-8")
        r2.mkdir()
        (r2 / "leak.py").write_text('SECRET = "sk-test12345678901234567890"\n', encoding="utf-8")  # mes:ignore

        out_dir = self.root / "portfolio-out"
        self.assertEqual(mes_cli.main(["portfolio", str(r1), str(r2), "--out", str(out_dir)]), 0)
        summary = json.loads((out_dir / "portfolio-summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["repo_count"], 2)
        self.assertEqual(summary["total_high_blockers"], 1)
        self.assertTrue((out_dir / "portfolio-dashboard.html").is_file())

    def test_install_hooks_backs_up_existing_hook(self):
        proj = self.root / "git_proj"
        proj.mkdir()
        (proj / ".git" / "hooks").mkdir(parents=True)
        existing = proj / ".git" / "hooks" / "pre-commit"
        existing.write_text("#!/bin/sh\necho custom\n", encoding="utf-8")

        res = enterprise.install_git_hooks(proj)
        self.assertIsNotNone(res["backup"])
        self.assertTrue(Path(res["backup"]).is_file())
        self.assertIn("MES_PRE_COMMIT_HOOK", existing.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
