"""Tests for MES v3.4.0 features: MCP stdio client, O_NOFOLLOW/reparse, --all-commits, portfolio SARIF, pyproject integrity, and G8 blueprint."""
import contextlib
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

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # Python 3.10
    tomllib = None

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mes_cli import __version__  # noqa: E402
from mes_cli import agent  # noqa: E402
from mes_cli import cli as mes_cli  # noqa: E402

MOCK_MCP_SERVER = '''import json, sys
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    msg = json.loads(line)
    mid = msg.get("id")
    method = msg.get("method")
    if method == "initialize":
        resp = {"jsonrpc": "2.0", "id": mid, "result": {"protocolVersion": "2025-03-26", "capabilities": {"tools": {}}}}
    elif method == "tools/list":
        resp = {"jsonrpc": "2.0", "id": mid, "result": {"tools": [{"name": "echo_upper", "description": "Uppercase text", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}}]}}
    elif method == "tools/call":
        txt = (msg.get("params") or {}).get("arguments", {}).get("text", "")
        resp = {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": txt.upper()}]}}
    elif mid is None:
        continue
    else:
        resp = {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "unknown"}}
    sys.stdout.write(json.dumps(resp) + "\\n")
    sys.stdout.flush()
'''


class V34FeaturesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    @staticmethod
    def _parse_pyproject_sections(text: str) -> tuple[dict[str, str], dict[str, str]]:
        section = ""
        scripts: dict[str, str] = {}
        force_inc: dict[str, str] = {}
        for raw_ln in text.splitlines():
            ln = raw_ln.strip()
            if not ln or ln.startswith("#"):
                continue
            if ln.startswith("[") and ln.endswith("]"):
                section = ln[1:-1].strip()
                continue
            if "=" in ln and section in ("project.scripts", "tool.hatch.build.targets.wheel.force-include"):
                k, v = ln.split("=", 1)
                key = k.strip().strip('"').strip("'")
                val = v.strip().strip('"').strip("'")
                if section == "project.scripts":
                    scripts[key] = val
                else:
                    force_inc[key] = val
        return scripts, force_inc

    def test_pyproject_force_include_paths_all_exist(self):
        raw = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
        if tomllib is not None:
            data = tomllib.loads(raw)
            scripts = data["project"]["scripts"]
            force_inc = data["tool"]["hatch"]["build"]["targets"]["wheel"]["force-include"]
        else:
            scripts, force_inc = self._parse_pyproject_sections(raw)
        self.assertIn("mes", scripts)
        self.assertIn("mazin-mes", scripts)
        self.assertEqual(scripts["mazin-mes"], scripts["mes"])
        self.assertGreater(len(force_inc), 10)
        for src_rel in force_inc:
            self.assertTrue((REPO_ROOT / src_rel).exists(), f"Missing pyproject force-include path: {src_rel}")

    def test_mcp_stdio_client_and_agent_integration(self):
        proj = self.root / "mcp_proj"
        proj.mkdir()
        srv_script = self.root / "mock_mcp.py"
        srv_script.write_text(MOCK_MCP_SERVER, encoding="utf-8")
        mcp_cfg = self.root / "mcp_config.json"
        mcp_cfg.write_text(json.dumps({"mcpServers": {"echo_srv": {"command": sys.executable, "args": [str(srv_script)]}}}), encoding="utf-8")

        calls = [
            (None, [{"id": "c0", "name": "mcp__echo_srv__echo_upper", "args": {"text": "hello mes"}}],
             {"role": "model", "parts": [{"functionCall": {"name": "mcp__echo_srv__echo_upper", "args": {"text": "hello mes"}}}]},
             {"input_tokens": 12, "output_tokens": 6}),
            ("MCP echoed HELLO MES.", [], {"role": "model", "parts": [{"text": "MCP echoed HELLO MES."}]}, {"input_tokens": 8, "output_tokens": 5}),
        ]
        env_patch = {"GEMINI_API_KEY": "fake-key", "PATH": os.environ.get("PATH", "")}
        if os.environ.get("SYSTEMROOT"):
            env_patch["SYSTEMROOT"] = os.environ["SYSTEMROOT"]
        with mock.patch.dict(os.environ, env_patch, clear=True):
            with mock.patch.object(agent, "_step_gemini", side_effect=calls) as step_mock:
                rc = agent.run_agent(proj, "Call echo_upper", provider="gemini", mcp_config=mcp_cfg)
        self.assertEqual(rc, 0)
        passed_specs = step_mock.call_args_list[0].kwargs["tool_specs"]
        self.assertTrue(any(t["name"] == "mcp__echo_srv__echo_upper" for t in passed_specs))

    def test_git_history_all_commits_catches_older_than_50(self):
        if not shutil.which("git"):
            self.skipTest("git not available")
        proj = self.root / "hist_proj"
        proj.mkdir()
        subprocess.run(["git", "init"], cwd=proj, capture_output=True, check=True)
        subprocess.run(["git", "config", "user.email", "ci@example.com"], cwd=proj, capture_output=True, check=True)
        subprocess.run(["git", "config", "user.name", "CI"], cwd=proj, capture_output=True, check=True)
        (proj / ".gitignore").write_text(".mes-artifacts/\n", encoding="utf-8")
        (proj / "secret.py").write_text('AWS_KEY = "AKIAIOSFODNN7EXAMPLE"\n', encoding="utf-8")  # mes:ignore
        subprocess.run(["git", "add", "."], cwd=proj, capture_output=True, check=True)
        subprocess.run(["git", "commit", "-m", "old leak"], cwd=proj, capture_output=True, check=True)

        # Create 52 clean commits on top
        (proj / "secret.py").write_text('AWS_KEY = ""\n', encoding="utf-8")
        for i in range(52):
            (proj / "counter.txt").write_text(f"{i}\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=proj, capture_output=True, check=True)
            subprocess.run(["git", "commit", "-m", f"clean {i}"], cwd=proj, capture_output=True, check=True)

        recent_only = mes_cli.audit(proj, secrets_only=True, git_history=True, all_commits=False)
        self.assertFalse(any(f["check"].startswith("git-history/") for f in recent_only["findings"]))
        full_hist = mes_cli.audit(proj, secrets_only=True, git_history=True, all_commits=True)
        self.assertTrue(any(f["check"].startswith("git-history/") for f in full_hist["findings"]))

    def test_portfolio_parses_sarif_and_writes_github_summary(self):
        proj = self.root / "sarif_repo"
        proj.mkdir()
        (proj / ".gitignore").write_text(".mes-artifacts/\n", encoding="utf-8")
        (proj / "leak.py").write_text('TOKEN = "ghp_123456789012345678901234567890123456"\n', encoding="utf-8")  # mes:ignore
        self.assertEqual(mes_cli.main(["audit", str(proj), "--sarif"]), 0)

        out_dir = self.root / "pf_out"
        gh_summary = self.root / "step_summary.md"
        with mock.patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": str(gh_summary)}):
            self.assertEqual(mes_cli.main(["portfolio", str(proj), "--out", str(out_dir), "--github-summary"]), 0)
        summary = json.loads((out_dir / "portfolio-summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["repositories"][0]["sarif_errors"], 1)
        self.assertIn("MES Engineering Portfolio Summary", gh_summary.read_text(encoding="utf-8"))

    def test_mena_fullstack_blueprint_passes_strict_g8_and_tests(self):
        bp = REPO_ROOT / "docs" / "examples" / "blueprints" / "mena-fullstack-sqlite"
        self.assertEqual(mes_cli.main(["validate", "--root", str(bp), "--strict"]), 0)
        p = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(bp / "tests"), "-v"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_safe_read_file_via_nofollow_fd(self):
        proj = self.root / "fd_proj"
        proj.mkdir()
        (proj / "hello.txt").write_text("hello world", encoding="utf-8")
        res = agent._read_file(proj, "hello.txt")
        self.assertEqual(res["content"], "hello world")
        self.assertEqual(res["bytes"], 11)

    def test_version_matches_version_file_and_cli_flag(self):
        ver_file = (REPO_ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.assertEqual(__version__, ver_file)
        buf = io.StringIO()
        with self.assertRaises(SystemExit) as ctx, contextlib.redirect_stdout(buf):
            mes_cli.main(["--version"])
        self.assertEqual(ctx.exception.code, 0)
        self.assertIn(__version__, buf.getvalue())

    def test_self_audit_clean_score(self):
        res = mes_cli.audit(REPO_ROOT)
        highs = [f for f in res["findings"] if f["severity"] in ("high", "critical")]
        self.assertEqual(highs, [], f"Unexpected self-audit blockers: {highs}")
        sc = mes_cli.score(res)
        self.assertGreaterEqual(sc["score"], 95)

    def test_edit_project_file_and_429_retry_delay_parsing(self):
        proj = self.root / "edit_proj"
        proj.mkdir()
        (proj / "mod.py").write_text("x = 1\ny = 1\nz = 2\n", encoding="utf-8")
        out = agent._edit_file(proj, "mod.py", "z = 2", "z = 42")
        self.assertEqual(out["edited"], "mod.py")
        self.assertTrue(out["backup_created"])
        self.assertIn("z = 42", (proj / "mod.py").read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            agent._edit_file(proj, "mod.py", "missing", "nope")
        with self.assertRaises(ValueError):
            agent._edit_file(proj, "mod.py", "= 1", "= 9")

        err_body = io.BytesIO(b'{"error": {"message": "Quota hit. Please retry in 12.5s."}}')
        http_429 = urllib.error.HTTPError("https://example.invalid", 429, "Too Many Requests", {}, err_body)
        ok_resp = mock.MagicMock()
        ok_resp.__enter__.return_value = ok_resp
        ok_resp.read.return_value = b'{"ok": true}'
        with mock.patch("urllib.request.urlopen", side_effect=[http_429, ok_resp]), mock.patch("time.sleep") as slp:
            data = agent._http_json("https://example.invalid", {"a": 1}, {}, max_retries=1)
        self.assertEqual(data, {"ok": True})
        slp.assert_called_once()
        self.assertAlmostEqual(slp.call_args.args[0], 13.5, places=1)


if __name__ == "__main__":
    unittest.main()
