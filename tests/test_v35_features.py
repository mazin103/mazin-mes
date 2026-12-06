"""Tests for MES v3.5.0 features: open skills, EARS/archive, outcome vocabulary, SHA-256 receipts & offline verify, fail-to-pass bugfix, and drift analyzer."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mes_cli import cli as mes_cli  # noqa: E402
from mes_cli import spec_ops  # noqa: E402
from mes_cli import v35_ops  # noqa: E402


class V35FeaturesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "app"
        mes_cli.init_project(self.root, name="V35Demo", profile="standard", mode="new", lang="en")
        (self.root / ".gitignore").write_text(".mes-artifacts/\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def _complete_g1(self):
        qg = self.root / "checklists" / "QUALITY_GATES.md"
        lines = []
        for ln in qg.read_text(encoding="utf-8").splitlines():
            if ln.startswith(("- [ ] G0-", "- [ ] G1-")):
                ln = ln.replace("- [ ] ", "- [x] ", 1) + " — Evidence: docs/PROJECT_BRIEF.md"
            lines.append(ln)
        qg.write_text("\n".join(lines) + "\n", encoding="utf-8")
        shutil.copy2(self.root / "docs" / "templates" / "DISCOVERY_BRIEF.md", self.root / "docs" / "DISCOVERY.md")
        d = self.root / "docs" / "DISCOVERY.md"
        d.write_text(re.sub(r"\bTODO\b", "Completed", d.read_text(encoding="utf-8")), encoding="utf-8")
        (self.root / "docs" / "business-model.json").write_text(
            json.dumps({"segments": ["devs"], "value_proposition": "speed", "channels": ["github"], "revenue_or_value": ["oss"], "cost_drivers": ["time"]}),
            encoding="utf-8",
        )
        for rel in ("docs/PROJECT_BRIEF.md", "docs/PROJECT_STATUS.md"):
            p = self.root / rel
            p.write_text(re.sub(r"\bTODO\b", "Completed", p.read_text(encoding="utf-8")), encoding="utf-8")

    def test_open_skills_pack_and_sync_agents_with_skills(self):
        skills_dir = REPO_ROOT / "skills"
        self.assertTrue(skills_dir.is_dir())
        skill_files = sorted(skills_dir.glob("*/SKILL.md"))
        self.assertGreaterEqual(len(skill_files), 5)
        for sf in skill_files:
            self.assertIn("Anti-Rationalization", sf.read_text(encoding="utf-8"))

        # init_project should NOT pollute new project with template skills/
        self.assertFalse((self.root / "skills").exists())
        sync_res = spec_ops.sync_agents(self.root, force=False, include_skills=True)
        self.assertTrue(any(p.startswith(".agents/skills/") for p in sync_res["created_or_updated"]))
        self.assertTrue((self.root / ".agents" / "skills" / "mes-bugfix" / "SKILL.md").is_file())

    def test_ears_spec_and_archive_lifecycle(self):
        res = spec_ops.create_spec(self.root, "Token Rotation", delta=True, priority="Must", ears=True)
        self.assertTrue(res["ears"])
        spec_path = Path(res["spec_file"])
        spec_txt = spec_path.read_text(encoding="utf-8")
        self.assertIn("WHEN <trigger event> THE SYSTEM SHALL", spec_txt)

        arch = spec_ops.archive_spec(self.root, "FR-001")
        self.assertTrue(arch["archived"])
        self.assertFalse(spec_path.exists())
        self.assertTrue(Path(arch["archived_file"]).is_file())
        self.assertIn("FR-001", (self.root / "docs" / "SPEC_ARCHIVE.md").read_text(encoding="utf-8"))
        self.assertIn("Archived", (self.root / "docs" / "TRACEABILITY_MATRIX.md").read_text(encoding="utf-8"))

    def test_gate_outcomes_hash_chain_receipts_and_offline_verify(self):
        self._complete_g1()
        # ACCEPTED-RISK without reason must fail
        with self.assertRaises(SystemExit):
            spec_ops.gate_advance(self.root, "G1", outcome="ACCEPTED-RISK", reason=None)

        rc, res = spec_ops.gate_advance(
            self.root, "G1", outcome="ACCEPTED-RISK", reason="Deferred synthetic load drill to staging G7"
        )
        self.assertEqual(rc, 0, res)
        self.assertEqual(res["outcome"], "ACCEPTED-RISK")
        self.assertTrue(Path(res["receipt"]["receipt_path"]).is_file())

        # Offline verify must pass initially
        v_rc, v_res = v35_ops.verify_receipts(self.root)
        self.assertEqual(v_rc, 0)
        self.assertEqual(v_res["status"], "ACCEPTED-RISK")

        # Tampering governed file after signoff must trigger DRIFT_DETECTED
        qg = self.root / "checklists" / "QUALITY_GATES.md"
        qg.write_text(qg.read_text(encoding="utf-8") + "\n# post-signoff tampering\n", encoding="utf-8")
        v2_rc, v2_res = v35_ops.verify_receipts(self.root)
        self.assertEqual(v2_rc, 1)
        self.assertEqual(v2_res["status"], "DRIFT_DETECTED")
        self.assertIn("checklists/QUALITY_GATES.md", v2_res["receipts"][0]["drifted_files"])

    def test_ssh_signed_receipt_if_ssh_keygen_available(self):
        ssh_keygen = shutil.which("ssh-keygen")
        if not ssh_keygen:
            self.skipTest("ssh-keygen not available")
        self._complete_g1()
        key_dir = Path(self.tmp.name) / "keys"
        key_dir.mkdir()
        priv = key_dir / "id_ed25519"
        proc = subprocess.run([ssh_keygen, "-t", "ed25519", "-N", "", "-f", str(priv)], capture_output=True, text=True)
        if proc.returncode != 0:
            self.skipTest("ssh-keygen key generation failed")
        pub_text = (key_dir / "id_ed25519.pub").read_text(encoding="utf-8").strip()
        allowed = key_dir / "allowed_signers"
        allowed.write_text(f"mes@example.com {pub_text}\n", encoding="utf-8")

        rc, res = spec_ops.gate_advance(self.root, "G1", outcome="VERIFIED", sign_key=priv)
        self.assertEqual(rc, 0, res)
        v_rc, v_res = v35_ops.verify_receipts(self.root, allowed_signers=allowed)
        self.assertEqual(v_rc, 0, v_res)
        self.assertTrue(v_res["receipts"][0]["signature_verified"])

    def test_bug_fail_to_pass_workflow_and_receipt(self):
        (self.root / "calc.py").write_text("def sub(a, b):\n    return a + b\n", encoding="utf-8")
        (self.root / "tests").mkdir(exist_ok=True)
        (self.root / "tests" / "test_calc.py").write_text(
            "import unittest\nfrom calc import sub\n\nclass T(unittest.TestCase):\n    def test_sub(self):\n        self.assertEqual(sub(5, 2), 3)\n",
            encoding="utf-8",
        )
        cmd = f'"{sys.executable}" -m unittest discover -s tests'
        a_rc, a_res = v35_ops.bug_assess(self.root, "Wrong subtraction operator", test_cmd=cmd, severity="S2")
        self.assertEqual(a_rc, 0, a_res)
        self.assertEqual(a_res["pre_fix_status"], "failed")
        bug_id = a_res["bug_id"]

        # Premature verify before fix must fail
        f_rc, f_res = v35_ops.bug_verify(self.root, bug_id)
        self.assertEqual(f_rc, 1)
        self.assertEqual(f_res["status"], "FAILED")

        # Apply fix -> bug verify passes with VERIFIED receipt
        (self.root / "calc.py").write_text("def sub(a, b):\n    return a - b\n", encoding="utf-8")
        p_rc, p_res = v35_ops.bug_verify(self.root, bug_id)
        self.assertEqual(p_rc, 0, p_res)
        self.assertEqual(p_res["status"], "VERIFIED")
        self.assertTrue(Path(p_res["receipt"]["receipt_path"]).is_file())

    def test_analyze_detects_spec_and_config_drift(self):
        # Clean project initially passes analyze
        c_rc, c_res = v35_ops.analyze_project(self.root)
        self.assertEqual(c_rc, 0, c_res)
        self.assertEqual(c_res["status"], "VERIFIED")

        # Add source code importing openai while has_ai_components: false + PII field while handles_personal_data: false
        (self.root / "src").mkdir(exist_ok=True)
        (self.root / "src" / "service.py").write_text("import openai\ndef lookup(national_id):\n    return national_id\n", encoding="utf-8")
        # Create an unregistered spec without SRS/Traceability row and without AC
        (self.root / "docs" / "specs").mkdir(parents=True, exist_ok=True)
        (self.root / "docs" / "specs" / "fr-099-orphan.md").write_text("# Orphan Spec\nFR-099 only.\n", encoding="utf-8")

        d_rc, d_res = v35_ops.analyze_project(self.root)
        self.assertEqual(d_rc, 1)
        self.assertEqual(d_res["status"], "DRIFT_DETECTED")
        checks = {f["check"] for f in d_res["findings"]}
        self.assertIn("ai-config-drift", checks)
        self.assertIn("privacy-config-drift", checks)
        self.assertIn("spec-srs-drift", checks)
        self.assertIn("missing-acceptance-criteria", checks)


if __name__ == "__main__":
    unittest.main()
