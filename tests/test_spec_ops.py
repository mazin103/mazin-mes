"""Tests for MES v3.1 spec-driven, gate state-machine, context, sync, doctor, and ratchet features."""
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mes_cli import cli as mes_cli  # noqa: E402
from mes_cli import spec_ops  # noqa: E402


class SpecOpsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "proj"
        mes_cli.init_project(self.root, name="SpecOpsApp", profile="standard", mode="new", lang="en")

    def tearDown(self):
        self.tmp.cleanup()

    def test_english_init_sets_language_and_english_readme(self):
        readme = (self.root / "README.md").read_text(encoding="utf-8")
        cfg = (self.root / "mes.config.yml").read_text(encoding="utf-8")
        self.assertIn("Quick Start", readme)
        self.assertIn("primary_language: en", cfg)

    def test_doctor_and_sync_agents(self):
        doc = spec_ops.doctor(self.root)
        self.assertIn("python", doc)
        self.assertTrue(doc["project_sync"]["AGENTS.md"])
        self.assertFalse(doc["project_sync"]["GEMINI.md"])

        sync_res = spec_ops.sync_agents(self.root, force=False)
        self.assertIn("GEMINI.md", sync_res["created_or_updated"])
        self.assertTrue((self.root / "GEMINI.md").is_file())
        self.assertEqual(mes_cli.main(["validate", "--root", str(self.root), "--strict"]), 0)

    def test_spec_new_and_delta_preserve_traceability(self):
        r1 = spec_ops.create_spec(self.root, "OAuth Login", delta=False, priority="Must")
        r2 = spec_ops.create_spec(self.root, "Rate Limit Patch", delta=True, priority="Should")
        self.assertEqual(r1["req_id"], "FR-001")
        self.assertEqual(r2["req_id"], "FR-002")
        self.assertTrue(Path(r1["spec_file"]).is_file())
        self.assertIn("Delta Spec", Path(r2["spec_file"]).read_text(encoding="utf-8"))
        self.assertEqual(mes_cli.main(["validate", "--root", str(self.root), "--strict"]), 0)

    def test_gate_status_and_state_machine_advance(self):
        status = spec_ops.gate_status(self.root)
        self.assertEqual(status["current_gate"], "none")
        g1 = next(g for g in status["gates"] if g["gate"] == "G1")
        self.assertGreater(g1["total"], 0)
        self.assertEqual(g1["ready"], 0)

        # Advancing without evidence must fail
        rc_fail, res_fail = spec_ops.gate_advance(self.root, "G1")
        self.assertEqual(rc_fail, 1)
        self.assertFalse(res_fail["advanced"])

        # Complete G0 + G1 items with English "Evidence:" and valid docs
        qg = self.root / "checklists" / "QUALITY_GATES.md"
        lines = []
        for line in qg.read_text(encoding="utf-8").splitlines():
            if line.startswith(("- [ ] G0-", "- [ ] G1-")):
                line = line.replace("- [ ] ", "- [x] ", 1) + " — Evidence: docs/PROJECT_BRIEF.md"
            lines.append(line)
        qg.write_text("\n".join(lines) + "\n", encoding="utf-8")

        shutil.copy2(self.root / "docs" / "templates" / "DISCOVERY_BRIEF.md", self.root / "docs" / "DISCOVERY.md")
        d = self.root / "docs" / "DISCOVERY.md"
        d.write_text(re.sub(r"\bTODO\b", "Target segment and plan", d.read_text(encoding="utf-8")), encoding="utf-8")
        (self.root / "docs" / "business-model.json").write_text(
            json.dumps({"segments": ["devs"], "value_proposition": "speed", "channels": ["github"], "revenue_or_value": ["oss"], "cost_drivers": ["time"]}),
            encoding="utf-8",
        )
        for rel in ("docs/PROJECT_BRIEF.md", "docs/PROJECT_STATUS.md"):
            p = self.root / rel
            p.write_text(re.sub(r"\bTODO\b", "Done", p.read_text(encoding="utf-8")), encoding="utf-8")

        rc_ok, res_ok = spec_ops.gate_advance(self.root, "G1")
        self.assertEqual(rc_ok, 0, res_ok)
        self.assertTrue(res_ok["advanced"])
        self.assertEqual(res_ok["current_gate"], "G1")

    def test_context_summary_and_quality_ratchet(self):
        spec_ops.create_spec(self.root, "Audit Trail", delta=True)
        (self.root / ".gitignore").write_text(".mes-artifacts/\n", encoding="utf-8")
        self.assertEqual(mes_cli.main(["context", str(self.root)]), 0)
        ctx = (self.root / ".mes-artifacts" / "context-summary.md").read_text(encoding="utf-8")
        self.assertIn("SpecOpsApp", ctx)
        self.assertIn("fr-001-audit-trail.md", ctx)

        # Save baseline at score 100
        self.assertEqual(mes_cli.main(["score", str(self.root), "--save-baseline"]), 0)
        baseline = json.loads((self.root / ".mes-artifacts" / "baseline.json").read_text(encoding="utf-8"))
        self.assertEqual(baseline["score"], 100)
        self.assertEqual(mes_cli.main(["score", str(self.root), "--ratchet"]), 0)

        # Introduce medium finding (missing .gitignore) -> score drops below baseline -> ratchet fails
        (self.root / ".gitignore").unlink()
        self.assertEqual(mes_cli.main(["score", str(self.root), "--ratchet"]), 1)
        self.assertEqual(mes_cli.main(["release-check", str(self.root)]), 1)


if __name__ == "__main__":
    unittest.main()
