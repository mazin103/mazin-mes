"""اختبارات وضع التهيئة المصغّر: mes init --minimal (خمسة ملفات فقط).

تشغيل: python3 -m unittest discover -s tests
"""
import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "mes_validate.py"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mes_cli import cli as mes_cli
from mes_cli import minimal_init


def validate(proj: Path, *args: str):
    p = subprocess.run(
        [sys.executable, "-I", str(VALIDATOR), "--root", str(proj), *args],
        check=False, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return p.returncode, p.stdout + p.stderr


def tree(proj: Path) -> list[str]:
    return sorted(p.relative_to(proj).as_posix() for p in proj.rglob("*") if p.is_file())


class MinimalInitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_generates_exactly_five_files(self):
        proj = self.root / "app"
        res = mes_cli.init_project(proj, name="Tiny App", profile="minimal", mode="new", lang="en")
        self.assertTrue(res["minimal"])
        self.assertEqual(res["copied"], 5)
        self.assertEqual(res["profile"], "minimal")
        self.assertEqual(tree(proj), sorted(minimal_init.MINIMAL_FILES))

    def test_all_five_expected_paths_exist(self):
        proj = self.root / "app"
        mes_cli.init_project(proj, name="Tiny App", profile="minimal", lang="en")
        for rel in (
            "AGENTS.md",
            "docs/GUARDRAILS.md",
            ".github/workflows/mes-review.yml",
            "mes.config.yml",
            ".gitignore",
        ):
            self.assertTrue((proj / rel).is_file(), rel)
        self.assertIn(".mes-artifacts/", (proj / ".gitignore").read_text(encoding="utf-8").splitlines())

    def test_validate_passes_for_minimal_project(self):
        for lang in ("en", "ar"):
            with self.subTest(lang=lang):
                proj = self.root / f"app-{lang}"
                mes_cli.init_project(proj, name="Tiny App", profile="minimal", lang=lang)
                code, out = validate(proj, "--strict")
                self.assertEqual(code, 0, out)
                self.assertIn("profile=minimal", out.replace("بروفايل=minimal", "profile=minimal"))

    def test_no_release_or_pypi_workflows_and_no_unneeded_templates(self):
        proj = self.root / "app"
        mes_cli.init_project(proj, name="Tiny App", profile="minimal", lang="en")
        workflows = sorted(p.name for p in (proj / ".github" / "workflows").iterdir())
        self.assertEqual(workflows, ["mes-review.yml"])
        body = (proj / ".github/workflows/mes-review.yml").read_text(encoding="utf-8")
        self.assertIn("mes validate", body)
        for word in ("pypi", "twine", "trusted publishing", "gh release", "npm publish"):
            self.assertNotIn(word, body.lower())
        for unwanted in ("checklists", "standard", "playbooks", "docs/templates", "prompts", "skills", "demo"):
            self.assertFalse((proj / unwanted).exists(), unwanted)

    def test_minimal_flag_and_profile_alias_match(self):
        flagged = self.root / "flagged"
        profiled = self.root / "profiled"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(mes_cli.main(["init", str(flagged), "--minimal", "--lang", "en"]), 0)
            self.assertEqual(mes_cli.main(["init", str(profiled), "--profile", "minimal", "--lang", "en"]), 0)
        self.assertEqual(tree(flagged), tree(profiled))
        self.assertEqual(len(tree(flagged)), 5)

    def test_existing_agents_md_is_extended_not_replaced(self):
        proj = self.root / "app"
        proj.mkdir()
        original = "# My project rules\n\n- keep the diff small\n"
        (proj / "AGENTS.md").write_text(original, encoding="utf-8")
        res = mes_cli.init_project(proj, name="Tiny App", profile="minimal", lang="en")
        text = (proj / "AGENTS.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith(original.rstrip("\n")))
        self.assertIn(minimal_init.AGENTS_MARKER, text)
        self.assertIn("mes validate", text)
        self.assertEqual(res["updated"], 1)
        self.assertEqual(len(tree(proj)), 5)

        again = mes_cli.init_project(proj, name="Tiny App", profile="minimal", lang="en")
        self.assertEqual((proj / "AGENTS.md").read_text(encoding="utf-8"), text)
        self.assertEqual(again["updated"], 0)
        self.assertEqual(again["copied"], 0)

    def test_gitignore_line_added_once(self):
        proj = self.root / "app"
        proj.mkdir()
        (proj / ".gitignore").write_text("node_modules/\n", encoding="utf-8")
        mes_cli.init_project(proj, name="Tiny App", profile="minimal", lang="en")
        lines = (proj / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn("node_modules/", lines)
        self.assertEqual(lines.count(".mes-artifacts/"), 1)
        mes_cli.init_project(proj, name="Tiny App", profile="minimal", lang="en")
        lines = (proj / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines.count(".mes-artifacts/"), 1)

    def test_minimal_keeps_existing_config(self):
        proj = self.root / "app"
        proj.mkdir()
        (proj / "mes.config.yml").write_text("profile: lite\nproject_name: Mine\n", encoding="utf-8")
        res = mes_cli.init_project(proj, name="Tiny App", profile="minimal", lang="en")
        self.assertEqual((proj / "mes.config.yml").read_text(encoding="utf-8"), "profile: lite\nproject_name: Mine\n")
        self.assertEqual(res["skipped"], 1)

    def test_minimal_cannot_record_a_gate(self):
        proj = self.root / "app"
        mes_cli.init_project(proj, name="Tiny App", profile="minimal", lang="en")
        cfg = proj / "mes.config.yml"
        cfg.write_text(cfg.read_text(encoding="utf-8").replace("current_gate: none", "current_gate: G5"), encoding="utf-8")
        code, out = validate(proj)
        self.assertEqual(code, 1, out)
        self.assertIn("minimal", out)

    def test_standard_init_is_unchanged(self):
        proj = self.root / "full"
        res = mes_cli.init_project(proj, name="Full App", profile="standard", mode="new", lang="en")
        self.assertFalse(res.get("minimal", False))
        self.assertEqual(res["profile"], "standard")
        self.assertGreater(res["copied"], 50)
        self.assertTrue((proj / "checklists/QUALITY_GATES.md").is_file())
        self.assertTrue((proj / "docs/PROJECT_BRIEF.md").is_file())
        self.assertGreater(len(tree(proj)), 100)


if __name__ == "__main__":
    unittest.main()
