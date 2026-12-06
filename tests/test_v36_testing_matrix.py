"""Tests for MES v3.6.0 Phase 7 & 8 adaptive test-plan, 19 test types, capabilities, and subprocess runner."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mes_cli import cli as mes_cli  # noqa: E402
from mes_cli import spec_ops  # noqa: E402
from mes_cli import validate as mes_validate  # noqa: E402


def _set_cfg(root: Path, **updates: str) -> None:
    cfg = root / "mes.config.yml"
    lines = cfg.read_text(encoding="utf-8").splitlines()
    out: list[str] = []
    seen: set[str] = set()
    for line in lines:
        if ":" in line and not line.startswith((" ", "\t", "#")):
            k = line.split(":", 1)[0].strip()
            if k in updates:
                out.append(f"{k}: {updates[k]}")
                seen.add(k)
                continue
        out.append(line)
    for k, v in updates.items():
        if k not in seen:
            out.append(f"{k}: {v}")
    cfg.write_text("\n".join(out) + "\n", encoding="utf-8")


class V36TestingMatrixTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        mes_cli.init_project(self.root, name="MatrixApp", profile="standard", mode="new", lang="en")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_testing_matrix_covers_all_19_types(self) -> None:
        mat = mes_validate._impl.load_testing_matrix(REPO_ROOT)
        ids = {t["id"] for t in mat.get("test_types") or []}
        expected_19 = {
            "e2e", "rbac", "realistic-data", "uat", "oat", "smoke", "regression",
            "integration", "contract", "performance", "dast", "accessibility",
            "cross-browser", "l10n-rtl", "migration-backup", "recovery",
            "concurrency", "usability", "compatibility",
        }
        self.assertEqual(ids, expected_19)

    def test_web_app_requires_rbac_e2e_and_marks_compatibility_na(self) -> None:
        _set_cfg(self.root, current_gate="G6")
        (self.root / "docs" / "TEST_RESULTS.md").write_text("# Results\nok\n", encoding="utf-8")
        # Missing rbac when roles_count == 2 -> must fail
        tp = {
            "system_type": "web-app",
            "roles_count": 2,
            "agent_capabilities": ["browser", "shell"],
            "tests": {
                "e2e": {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""},
                "smoke": {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""},
                "regression": {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""},
                "accessibility": {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""},
                "cross-browser": {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""},
                "usability": {"status": "applicable", "mode": "manual", "evidence_ref": "", "handoff_note": "UX team review"},
            },
        }
        (self.root / "test-plan.json").write_text(json.dumps(tp), encoding="utf-8")
        rep = mes_validate.Report()
        mes_validate._impl.check_test_plan(self.root, rep, "standard", "G6", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertTrue(any("'rbac'" in e for e in rep.errors), rep.errors)
        # compatibility is recorded in info as Not applicable (never silently ignored)
        self.assertTrue(any("Not applicable (compatibility)" in m for m in rep.info), rep.info)

        # Add rbac -> passes check_test_plan cleanly (manual usability emits warning, 0 errors)
        tp["tests"]["rbac"] = {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""}
        (self.root / "test-plan.json").write_text(json.dumps(tp), encoding="utf-8")
        rep2 = mes_validate.Report()
        mes_validate._impl.check_test_plan(self.root, rep2, "standard", "G6", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertEqual(rep2.errors, [], rep2.errors)
        self.assertTrue(any("Manual test handoff for 'usability'" in w for w in rep2.warnings), rep2.warnings)

    def test_cli_tool_adapts_requirements_and_drops_browser_e2e(self) -> None:
        _set_cfg(self.root, current_gate="G6")
        (self.root / "docs" / "TEST_RESULTS.md").write_text("# Results\nok\n", encoding="utf-8")
        tp = {
            "system_type": "cli-tool",
            "roles_count": 1,
            "agent_capabilities": ["shell"],
            "tests": {
                "smoke": {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""},
                "regression": {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""},
                "compatibility": {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""},
            },
        }
        (self.root / "test-plan.json").write_text(json.dumps(tp), encoding="utf-8")
        rep = mes_validate.Report()
        mes_validate._impl.check_test_plan(self.root, rep, "standard", "G6", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertEqual(rep.errors, [], rep.errors)
        self.assertTrue(any("Not applicable (e2e)" in m for m in rep.info), rep.info)
        self.assertTrue(any("Not applicable (cross-browser)" in m for m in rep.info), rep.info)

    def test_capability_gate_and_missing_evidence_handoff_fail(self) -> None:
        _set_cfg(self.root, current_gate="G6")
        (self.root / "docs" / "TEST_RESULTS.md").write_text("# Results\nok\n", encoding="utf-8")
        # Agent without browser tries mode=agent for e2e -> MUST fail
        tp = {
            "system_type": "web-app",
            "roles_count": 1,
            "agent_capabilities": ["shell"],
            "tests": {
                "e2e": {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""},
                "smoke": {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""},
                "regression": {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""},
                "accessibility": {"status": "applicable", "mode": "manual", "evidence_ref": "", "handoff_note": "QA team NVDA"},
                "cross-browser": {"status": "applicable", "mode": "manual", "evidence_ref": "", "handoff_note": "QA Safari/Edge"},
                "usability": {"status": "applicable", "mode": "manual", "evidence_ref": "", "handoff_note": "UX SUS"},
            },
        }
        (self.root / "test-plan.json").write_text(json.dumps(tp), encoding="utf-8")
        rep_bad = mes_validate.Report()
        mes_validate._impl.check_test_plan(self.root, rep_bad, "standard", "G6", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertTrue(any("browser" in e for e in rep_bad.errors), rep_bad.errors)

        # Switch e2e to manual with handoff_note -> accepted with visible warning
        tp["tests"]["e2e"] = {"status": "applicable", "mode": "manual", "evidence_ref": "", "handoff_note": "QA Playwright team runs E2E"}
        (self.root / "test-plan.json").write_text(json.dumps(tp), encoding="utf-8")
        rep_ok = mes_validate.Report()
        mes_validate._impl.check_test_plan(self.root, rep_ok, "standard", "G6", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertEqual(rep_ok.errors, [], rep_ok.errors)
        self.assertTrue(any("e2e" in w for w in rep_ok.warnings), rep_ok.warnings)

        # Remove both evidence_ref and handoff_note on smoke at G6 -> MUST fail
        tp["tests"]["smoke"] = {"status": "applicable", "mode": "agent", "evidence_ref": "", "handoff_note": ""}
        (self.root / "test-plan.json").write_text(json.dumps(tp), encoding="utf-8")
        rep_no_ev = mes_validate.Report()
        mes_validate._impl.check_test_plan(self.root, rep_no_ev, "standard", "G6", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertTrue(any("smoke" in e for e in rep_no_ev.errors), rep_no_ev.errors)

    def test_subprocess_test_run_blocks_g6_on_failure(self) -> None:
        _set_cfg(self.root, current_gate="G6")
        (self.root / "docs" / "TEST_RESULTS.md").write_text("# Results\nok\n", encoding="utf-8")
        tp = {
            "system_type": "cli-tool",
            "roles_count": 1,
            "agent_capabilities": ["shell"],
            "test_command": f'"{sys.executable}" -c "import sys; sys.exit(1)"',
            "tests": {
                "smoke": {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""},
                "regression": {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""},
                "compatibility": {"status": "applicable", "mode": "agent", "evidence_ref": "docs/TEST_RESULTS.md", "handoff_note": ""},
            },
        }
        (self.root / "test-plan.json").write_text(json.dumps(tp), encoding="utf-8")
        rc_fail, res_fail = mes_cli.run_test_command(self.root)
        self.assertEqual(rc_fail, 1)
        self.assertEqual(res_fail["status"], "failed")
        self.assertTrue((self.root / ".mes-artifacts" / "test-run.json").is_file())

        rep_fail = mes_validate.Report()
        mes_validate._impl.check_test_plan(self.root, rep_fail, "standard", "G6", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertTrue(any("returncode=1" in e for e in rep_fail.errors), rep_fail.errors)

        # Now run passing command -> G6 check passes
        rc_ok, res_ok = mes_cli.run_test_command(self.root, cmd_override=f'"{sys.executable}" -c "print(\'PASS\')"')
        self.assertEqual(rc_ok, 0)
        self.assertEqual(res_ok["status"], "passed")
        rep_ok = mes_validate.Report()
        mes_validate._impl.check_test_plan(self.root, rep_ok, "standard", "G6", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertEqual(rep_ok.errors, [], rep_ok.errors)


if __name__ == "__main__":
    unittest.main()
