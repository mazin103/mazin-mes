"""اختبارات وحدة لـ scripts/mes_validate.py (تشغيل: python3 -m unittest discover -s tests)."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from bash_env import usable_bash

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "mes_validate.py"
IGNORE = shutil.ignore_patterns(".git", "__pycache__", "*.pyc")


def run(root: Path, *args: str):
    p = subprocess.run([sys.executable, "-I", str(SCRIPT), "--root", str(root), *args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout + p.stderr


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.proj = self.tmp / "p"
        shutil.copytree(ROOT, self.proj, ignore=IGNORE)
        # Overlay clean fresh starter skeleton so fresh-project tests match mes init output
        starter = ROOT / "starter"
        if starter.is_dir():
            for f in starter.rglob("*"):
                if f.is_file():
                    rel = f.relative_to(starter)
                    dst = self.proj / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, dst)
        for p in ("docs/SRS.md", "docs/ARCHITECTURE.md", "docs/DISCOVERY.md", "docs/business-model.json",
                  "docs/contracts-index.json", "docs/STRUCTURE_MAP.md", "docs/SYSTEM_GUIDE.md",
                  "docs/GLOSSARY.md", "docs/handover-manifest.json", "docs/COMMERCIAL_HANDOVER.md", "docs/USER_GUIDE.md"):
            fp = self.proj / p
            if fp.exists():
                fp.unlink()
        if (self.proj / "docs" / "specs").is_dir():
            shutil.rmtree(self.proj / "docs" / "specs")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def set_cfg(self, **kv):
        f = self.proj / "mes.config.yml"
        text = f.read_text(encoding="utf-8")
        for k, v in kv.items():
            import re
            text = re.sub(rf"^{k}:.*$", f"{k}: {v}", text, flags=re.M)
        f.write_text(text, encoding="utf-8")

    def test_template_mode_passes(self):
        code, out = run(ROOT, "--template")
        self.assertEqual(code, 0, out)

    def test_fresh_project_passes_at_g0_strict(self):
        code, out = run(self.proj, "--strict")
        self.assertEqual(code, 0, out)

    def test_invalid_profile_fails(self):
        self.set_cfg(profile="enterprise")
        code, out = run(self.proj)
        self.assertEqual(code, 1, out)
        self.assertIn("profile", out)

    def test_claiming_gate_without_checked_items_fails(self):
        self.set_cfg(current_gate="G1")
        code, out = run(self.proj)
        self.assertEqual(code, 1, out)
        self.assertIn("G1-01", out)

    def test_broken_link_detected(self):
        (self.proj / "docs" / "X.md").write_text("[x](nope.md)\n", encoding="utf-8")
        code, out = run(self.proj)
        self.assertEqual(code, 1, out)
        self.assertIn("رابط مكسور", out)

    def test_traceability_mismatch_detected(self):
        srs = self.proj / "docs" / "SRS.md"
        srs.write_text("| ID | x |\n|---|---|\n| FR-001 | a |\n| FR-002 | b |\n", encoding="utf-8")
        tr = self.proj / "docs" / "TRACEABILITY_MATRIX.md"
        tr.write_text(tr.read_text(encoding="utf-8") + "| FR-001 | a | Must | c | T-1 | 1 | مخطط |\n| FR-009 | z | Must | c | T-2 | 1 | مخطط |\n", encoding="utf-8")
        code, out = run(self.proj)
        self.assertEqual(code, 1, out)
        self.assertIn("FR-009", out)
        self.assertIn("FR-002", out)

    def test_duplicate_ids_detected(self):
        srs = self.proj / "docs" / "SRS.md"
        srs.write_text("| ID | x |\n|---|---|\n| FR-001 | a |\n| FR-001 | b |\n", encoding="utf-8")
        code, out = run(self.proj)
        self.assertEqual(code, 1, out)
        self.assertIn("مكرر", out)

    def test_lite_requires_fewer_files(self):
        self.set_cfg(profile="lite")
        (self.proj / "docs" / "RISK_REGISTER.md").unlink()
        code, out = run(self.proj)
        self.assertEqual(code, 0, out)

    def test_standard_requires_risk_register(self):
        (self.proj / "docs" / "RISK_REGISTER.md").unlink()
        code, out = run(self.proj)
        self.assertEqual(code, 1, out)

    def test_init_script_is_non_destructive(self):
        target = self.tmp / "t"
        target.mkdir()
        (target / "README.md").write_text("MINE", encoding="utf-8")
        bash = usable_bash()
        if not bash:
            self.skipTest("no usable bash on this platform")
        p = subprocess.run([bash, str(ROOT / "scripts" / "mes_init.sh"), str(target), "critical", "existing"],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual((target / "README.md").read_text(encoding="utf-8"), "MINE")
        cfg = (target / "mes.config.yml").read_text(encoding="utf-8")
        self.assertIn("profile: critical", cfg)
        self.assertIn("project_mode: existing", cfg)
        self.assertFalse((target / "docs" / "examples").exists())
        code, out = run(target)
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
