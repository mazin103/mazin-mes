"""Tests for MES v3.3.0 features (all 10 roadmap items)."""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mes_cli import agent  # noqa: E402
from mes_cli import cli as mes_cli  # noqa: E402
from mes_cli import enterprise  # noqa: E402
from mes_cli import validate as mes_validate  # noqa: E402
from bash_env import usable_bash


class V33FeaturesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _init_git(self, repo: Path) -> None:
        subprocess.run(["git", "init"], cwd=repo, capture_output=True, check=True)
        subprocess.run(["git", "config", "user.email", "ci@example.com"], cwd=repo, capture_output=True, check=True)
        subprocess.run(["git", "config", "user.name", "CI"], cwd=repo, capture_output=True, check=True)

    def test_deepseek_provider_retry_and_token_usage(self):
        with mock.patch.dict(os.environ, {"DEEPSEEK_API_KEY": "ds-test"}, clear=True):
            prov, model, key, url = agent.resolve_provider("deepseek", None, None)
            self.assertEqual(prov, "deepseek")
            self.assertEqual(model, "deepseek-chat")
            self.assertEqual(key, "ds-test")
            self.assertIn("api.deepseek.com", url)

        # Test HTTP 429 retry + recovery
        err_429 = urllib.error.HTTPError("https://example.com", 429, "Too Many Requests", {"Retry-After": "0"}, io.BytesIO(b"rate limit"))
        ok_resp = mock.MagicMock()
        ok_resp.read.return_value = json.dumps({"ok": True}).encode("utf-8")
        ok_resp.__enter__.return_value = ok_resp
        with mock.patch.object(agent.urllib.request, "urlopen", side_effect=[err_429, ok_resp]) as uo:
            with mock.patch.object(agent.time, "sleep"):
                res = agent._http_json("https://example.com", {"a": 1}, {})
        self.assertEqual(res, {"ok": True})
        self.assertEqual(uo.call_count, 2)

    def test_hardlink_blocked_by_safe_path(self):
        proj = self.root / "hl_proj"
        proj.mkdir()
        outside = self.root / "outside.txt"
        outside.write_text("secret", encoding="utf-8")
        linked = proj / "alias.txt"
        try:
            os.link(outside, linked)
        except OSError:
            self.skipTest("Hardlinks unsupported on this filesystem")
        with self.assertRaises(ValueError):
            agent._safe_path(proj, "alias.txt")

    def test_worktree_list_diff_apply_cleanup_lifecycle(self):
        if not shutil.which("git"):
            self.skipTest("git not available")
        proj = self.root / "wt_proj"
        proj.mkdir()
        self._init_git(proj)
        (proj / "app.py").write_text("x = 1\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=proj, capture_output=True, check=True)
        subprocess.run(["git", "commit", "-m", "initial"], cwd=proj, capture_output=True, check=True)

        calls = [
            (None, [{"id": "c0", "name": "write_project_file", "args": {"path": "feature.py", "content": "y = 2\n"}}],
             {"role": "assistant", "content": None, "tool_calls": [{"id": "c0", "type": "function", "function": {"name": "write_project_file", "arguments": '{"path":"feature.py","content":"y = 2\\n"}'}}]},
             {"input_tokens": 100, "output_tokens": 25}),
            ("Finished feature.py", [], {"role": "assistant", "content": "Finished feature.py"}, {"input_tokens": 50, "output_tokens": 10}),
        ]
        with mock.patch.dict(os.environ, {"DEEPSEEK_API_KEY": "fake-ds", "PATH": os.environ.get("PATH", "")}, clear=True):
            with mock.patch.object(agent, "_step_openai_chat", side_effect=calls):
                rc = agent.run_agent(proj, "Add feature.py", provider="deepseek", worktree=True)
        self.assertEqual(rc, 0)

        listing = agent.list_agent_worktrees(proj)
        self.assertEqual(len(listing["worktrees"]), 1)
        run_id = listing["worktrees"][0]

        diff_info = agent.diff_agent_worktree(proj, run_id)
        self.assertIn("feature.py", diff_info["worktree_status"])

        applied = agent.apply_agent_worktree(proj, run_id)
        self.assertIn("mes-agent-", applied["applied_branch"])
        self.assertTrue((proj / "feature.py").is_file())

        cleaned = agent.cleanup_agent_worktrees(proj, remove_all=True)
        self.assertEqual(cleaned["removed"], [run_id])
        self.assertEqual(agent.list_agent_worktrees(proj)["worktrees"], [])

        # Verify token usage logged in agent-runs/*.json
        run_log = json.loads(next((proj / ".mes-artifacts" / "agent-runs").glob("*.json")).read_text(encoding="utf-8"))
        self.assertEqual(run_log["token_usage"]["input_tokens"], 150)
        self.assertEqual(run_log["token_usage"]["output_tokens"], 35)

    def test_entropy_ignore_and_git_history_audit(self):
        if not shutil.which("git"):
            self.skipTest("git not available")
        proj = self.root / "sec_hist"
        proj.mkdir()
        self._init_git(proj)
        (proj / ".gitignore").write_text(".mes-artifacts/\n", encoding="utf-8")
        # Line with high-entropy string WITHOUT API_KEY name
        (proj / "cfg.py").write_text('VAL = "aB3dE7gH9jK2mN5pQ8rS1tU4vW6xY9zA"\n', encoding="utf-8")  # mes:ignore
        res_ent = mes_cli.audit(proj, secrets_only=True)
        self.assertTrue(any(f["check"] == "high-entropy-secret" for f in res_ent["findings"]))

        # Suppress with # mes:ignore
        (proj / "cfg.py").write_text('VAL = "aB3dE7gH9jK2mN5pQ8rS1tU4vW6xY9zA"  # mes:ignore\n', encoding="utf-8")
        self.assertEqual(len(mes_cli.audit(proj, secrets_only=True)["findings"]), 0)

        # Commit a leaked key then remove it in next commit -> --git-history must catch it
        (proj / "leak.py").write_text('TOKEN = "ghp_123456789012345678901234567890123456"\n', encoding="utf-8")  # mes:ignore
        subprocess.run(["git", "add", "."], cwd=proj, capture_output=True, check=True)
        subprocess.run(["git", "commit", "-m", "oops"], cwd=proj, capture_output=True, check=True)
        (proj / "leak.py").write_text('TOKEN = ""\n', encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=proj, capture_output=True, check=True)
        subprocess.run(["git", "commit", "-m", "remove leak"], cwd=proj, capture_output=True, check=True)

        hist_res = mes_cli.audit(proj, secrets_only=True, git_history=True)
        self.assertTrue(any(f["check"].startswith("git-history/") for f in hist_res["findings"]))

    def test_expanded_deep_scanners_and_portfolio_history(self):
        proj = self.root / "rust_proj"
        proj.mkdir()
        (proj / "Cargo.toml").write_text('[package]\nname="x"\nversion="0.1.0"\n', encoding="utf-8")
        fake_cargo = json.dumps({"vulnerabilities": {"list": [{"advisory": {"id": "RUSTSEC-2026-0001", "title": "Memory issue"}}]}})
        fake_proc = mock.Mock(returncode=1, stdout=fake_cargo, stderr="")
        with mock.patch.object(enterprise, "_find_tool", side_effect=lambda r, n: [n] if n == "cargo" else None):
            with mock.patch.object(subprocess, "run", return_value=fake_proc):
                res = mes_cli.audit(proj, deep=True)
        self.assertTrue(any(f["check"] == "cargo-audit/RUSTSEC-2026-0001" for f in res["findings"]))

        out_dir = self.root / "pf"
        s1 = enterprise.portfolio_scan([proj], out_dir, mes_cli.audit, mes_cli.score)
        s2 = enterprise.portfolio_scan([proj], out_dir, mes_cli.audit, mes_cli.score)
        self.assertEqual(s1["trend_delta"], 0.0)
        self.assertEqual(s2["trend_delta"], 0.0)
        self.assertEqual(len(Path(s2["history_jsonl"]).read_text(encoding="utf-8").splitlines()), 2)

    def test_validator_checks_real_test_id_at_g6_and_yaml_lists(self):
        proj = self.root / "g6_proj"
        mes_cli.init_project(proj, name="G6App", profile="lite", mode="new", lang="en")
        cfg = proj / "mes.config.yml"
        cfg.write_text(cfg.read_text(encoding="utf-8") + "tags:\n  - api\n  - mena\n", encoding="utf-8")
        parsed = mes_validate.parse_config(cfg)
        self.assertEqual(parsed["tags"], "api,mena")

        # Validate blueprints included in repo!
        mena_bp = REPO_ROOT / "docs" / "examples" / "blueprints" / "mena-invoice-api"
        rtl_bp = REPO_ROOT / "docs" / "examples" / "blueprints" / "rtl-web-starter"
        self.assertEqual(mes_cli.main(["validate", "--root", str(mena_bp), "--strict"]), 0)
        self.assertEqual(mes_cli.main(["validate", "--root", str(rtl_bp), "--strict"]), 0)

        # Phantom Test ID at G6 must fail
        (proj / "docs" / "SRS.md").write_text("| ID | Desc |\n|---|---|\n| FR-001 | Auth |\n", encoding="utf-8")
        (proj / "docs" / "TRACEABILITY_MATRIX.md").write_text(
            "| Requirement ID | Summary | Priority | Component | Test ID | Release | Status |\n"
            "|---|---|---|---|---|---|---|\n"
            "| FR-001 | Auth | Must | src/a.py | T-999 | 1.0 | Done |\n",
            encoding="utf-8",
        )
        (proj / "tests").mkdir()
        (proj / "tests" / "test_a.py").write_text("def test_other(): pass\n", encoding="utf-8")
        code, rep, _, _ = mes_validate.validate_project(proj, strict=False, template=False)
        # At G0 it passes; at G6 it must reject phantom T-999
        self.assertEqual(code, 0)
        import re as _re
        cfg.write_text(_re.sub(r"^current_gate:\s*\S+", "current_gate: G6", cfg.read_text(encoding="utf-8"), flags=_re.M), encoding="utf-8")
        code_g6, rep_g6, _, _ = mes_validate.validate_project(proj, strict=False, template=False)
        self.assertEqual(code_g6, 1)
        self.assertTrue(any("T-999" in e for e in rep_g6.errors))

    def test_bash_init_script_supports_english_locale(self):
        bash = usable_bash()
        if not bash:
            self.skipTest("no usable bash on this platform")
        target = self.root / "bash_en"
        target.mkdir()
        p = subprocess.run(
            [bash, str(REPO_ROOT / "scripts" / "mes_init.sh"), str(target), "standard", "new", "en"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("primary_language: en", (target / "mes.config.yml").read_text(encoding="utf-8"))
        self.assertIn("Permanent Engineering Agent Instructions", (target / "AGENTS.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
