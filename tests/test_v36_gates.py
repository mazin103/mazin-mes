"""Acceptance and regression tests for MES v3.6.0 extended gates (G0, G3b, G4-UX, G4-UI, G5b, G5c, G8b) and prerequisites."""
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
from mes_cli import validate as mes_validate  # noqa: E402


def _check_gate_items(root: Path, prefixes: tuple[str, ...], evidence: str = "docs/PROJECT_BRIEF.md"):
    qg = root / "checklists" / "QUALITY_GATES.md"
    lines = []
    for ln in qg.read_text(encoding="utf-8").splitlines():
        if any(ln.startswith(f"- [ ] {p}") for p in prefixes):
            ln = ln.replace("- [ ] ", "- [x] ", 1) + f" — Evidence: {evidence}"
        lines.append(ln)
    qg.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _set_cfg(root: Path, **kv: str):
    p = root / "mes.config.yml"
    txt = p.read_text(encoding="utf-8")
    for k, v in kv.items():
        if re.search(rf"^{k}:", txt, flags=re.M):
            txt = re.sub(rf"^{k}:.*$", f"{k}: {v}", txt, flags=re.M)
        else:
            txt += f"\n{k}: {v}\n"
    p.write_text(txt, encoding="utf-8")


class V36GatesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "app"
        mes_cli.init_project(self.root, name="GateV36App", profile="standard", mode="new", lang="en")
        (self.root / ".gitignore").write_text(".mes-artifacts/\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_prereq_none_initial_gate_subgate_ids_and_ordering(self):
        # 1) Initial state must be explicit 'none', never failing G0-01 prematurely
        cfg = mes_validate.parse_config(self.root / "mes.config.yml")
        self.assertEqual(cfg["current_gate"], "none")
        code, rep, _, cur = mes_validate.validate_project(self.root, strict=True, template=False)
        self.assertEqual(code, 0, rep.errors)
        self.assertEqual(cur, "none")

        # 2) Sub-gate IDs like G4-UI-01, G3B-01, G8B-04 and malformed tokens must be checked, never ignored
        qg = self.root / "checklists" / "QUALITY_GATES.md"
        txt = qg.read_text(encoding="utf-8")
        self.assertIn("G4-UI-01", txt)
        self.assertIn("G3B-01", txt)
        self.assertIn("G8B-04", txt)
        qg.write_text(txt + "\n- [ ] G99-01 [S] Invalid gate item\n", encoding="utf-8")
        c_bad, r_bad, _, _ = mes_validate.validate_project(self.root, strict=True, template=False)
        self.assertEqual(c_bad, 1)
        self.assertTrue(any("Unknown gate" in e or "G99-01" in e for e in r_bad.errors))

        # 3) Ordering: G0 < G3 < G3b < G4 < G4-UX < G4-UI < G5 < G5b < G5c < G8b
        self.assertLess(mes_validate.gate_rank("none"), mes_validate.gate_rank("G0"))
        self.assertLess(mes_validate.gate_rank("G3"), mes_validate.gate_rank("G3b"))
        self.assertLess(mes_validate.gate_rank("G3b"), mes_validate.gate_rank("G4"))
        self.assertLess(mes_validate.gate_rank("G4"), mes_validate.gate_rank("G4-UX"))
        self.assertLess(mes_validate.gate_rank("G4-UX"), mes_validate.gate_rank("G4-UI"))
        self.assertLess(mes_validate.gate_rank("G5"), mes_validate.gate_rank("G5b"))
        self.assertLess(mes_validate.gate_rank("G5b"), mes_validate.gate_rank("G5c"))
        self.assertLess(mes_validate.gate_rank("G8"), mes_validate.gate_rank("G8b"))

        # English project must emit English validator messages when failing
        _set_cfg(self.root, current_gate="G0")
        c_en, r_en, _, _ = mes_validate.validate_project(self.root, strict=True, template=False)
        self.assertEqual(c_en, 1)
        self.assertTrue(any("Required" in e or "missing" in e.lower() or "unchecked" in e for e in r_en.errors))

    def test_g0_discovery_gate_negative_and_positive(self):
        rc_bad, _ = spec_ops.gate_advance(self.root, "G0")
        self.assertEqual(rc_bad, 1)

        _check_gate_items(self.root, ("G0-",), "docs/DISCOVERY.md")
        shutil.copy2(self.root / "docs" / "templates" / "DISCOVERY_BRIEF.md", self.root / "docs" / "DISCOVERY.md")
        disc = self.root / "docs" / "DISCOVERY.md"
        disc.write_text(re.sub(r"\bTODO\b", "Validated Value", disc.read_text(encoding="utf-8")), encoding="utf-8")
        # Missing business-model.json must fail in Standard
        rc_no_bm, _ = spec_ops.gate_advance(self.root, "G0")
        self.assertEqual(rc_no_bm, 1)

        shutil.copy2(self.root / "docs" / "templates" / "business-model.json", self.root / "docs" / "business-model.json")
        rc_ok, res_ok = spec_ops.gate_advance(self.root, "G0")
        self.assertEqual(rc_ok, 0, res_ok)
        self.assertEqual(res_ok["current_gate"], "G0")

    def test_g3b_contracts_gate_negative_and_positive(self):
        _set_cfg(self.root, current_gate="G3")
        _check_gate_items(self.root, ("G0-", "G1-", "G2-", "G3-", "G3B-"), "docs/contracts-index.json")
        (self.root / "docs" / "contracts-index.json").write_text(json.dumps({"versioning_policy": "SemVer", "integrations": []}), encoding="utf-8")
        code_bad, rep_bad, _, _ = mes_validate.validate_project(self.root, strict=True, template=False)
        self.assertEqual(code_bad, 1)

        _set_cfg(self.root, current_gate="G3b")
        (self.root / "docs" / "SRS.md").write_text("| ID | Description |\n|---|---|\n| FR-001 | Init |\n", encoding="utf-8")
        (self.root / "docs" / "TRACEABILITY_MATRIX.md").write_text("| Requirement ID | Desc | Prio | Comp | Test ID | Rel | St |\n|---|---|---|---|---|---|---|\n| FR-001 | Init | Must | app | T-1 | 1 | ok |\n", encoding="utf-8")
        (self.root / "docs" / "DISCOVERY.md").write_text("## Competitors\n| Comp | Str | Gap |\n|---|---|---|\n| A | 1 | 2 |\n| B | 1 | 2 |\n## Roadmap\n| P | O | D | E |\n|---|---|---|---|\n| 1 | a | b | c |\n| 2 | a | b | c |\n| 3 | a | b | c |\noutside MES scope\n", encoding="utf-8")
        (self.root / "docs" / "business-model.json").write_text(json.dumps({"segments": ["x"], "value_proposition": "y", "channels": ["z"], "revenue_or_value": ["r"], "cost_drivers": ["c"]}), encoding="utf-8")
        for rel in ("docs/PROJECT_BRIEF.md", "docs/PROJECT_STATUS.md"):
            (self.root / rel).write_text("Clean documented brief\n", encoding="utf-8")
        (self.root / "docs" / "ARCHITECTURE.md").write_text("# Arch\n## Boundaries\nModules isolated.\n", encoding="utf-8")
        (self.root / "docs" / "contracts-index.json").write_text(
            json.dumps({"standalone": True, "versioning_policy": "SemVer 2.0.0", "error_format": "RFC9457", "integrations": []}),
            encoding="utf-8",
        )
        code_ok, rep_ok, _, _ = mes_validate.validate_project(self.root, strict=True, template=False)
        self.assertEqual(code_ok, 0, rep_ok.errors)

    def test_g4_ux_research_and_sus_threshold(self):
        # Test UX threshold check directly via current_gate = G4-UX
        _check_gate_items(self.root, ("G0-", "G1-", "G2-", "G3-", "G3B-", "G4-", "G4-UX-"), "docs/UX_RESEARCH.md")
        _set_cfg(self.root, current_gate="G4-UX", has_ui="true")
        (self.root / "docs" / "UX_RESEARCH.md").write_text(
            "## Top Tasks\n| T | U | G | E |\n|---|---|---|---|\n| T1 | u | g | e |\n| T2 | u | g | e |\n| T3 | u | g | e |\n## Information Architecture\n- Root\n",
            encoding="utf-8",
        )
        # SUS below 68 must fail
        (self.root / "docs" / "ux-metrics.json").write_text(json.dumps({"participants_count": 4, "task_completion_pct": 90, "sus_score": 55}), encoding="utf-8")
        c_fail, r_fail, _, _ = mes_validate.validate_project(self.root, strict=True, template=False)
        self.assertEqual(c_fail, 1)
        self.assertTrue(any("sus_score" in e for e in r_fail.errors))

        # SUS >= 68 succeeds for G4-UX artifact check
        (self.root / "docs" / "ux-metrics.json").write_text(json.dumps({"participants_count": 4, "task_completion_pct": 90, "sus_score": 76}), encoding="utf-8")
        rep = mes_validate.Report()
        mes_validate._impl.check_extended_gates(self.root, rep, "standard", "G4-UX", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertFalse(any("G4-UX" in e for e in rep.errors), rep.errors)

    def test_g4_ui_design_tokens_wcag_contrast(self):
        _set_cfg(self.root, current_gate="G4-UI", has_ui="true")
        (self.root / "docs" / "UX_UI_SPEC.md").write_text("# UI Spec\nstates: default hover focus-visible disabled loading\nIntl CLDR RTL\n", encoding="utf-8")
        # Low contrast (#CCCCCC on #FFFFFF ~ 1.6:1) must fail WCAG
        bad_tokens = {
            "colors": {"pairs": [{"name": "muted", "fg": "#CCCCCC", "bg": "#FFFFFF", "kind": "normal"}]},
            "typography": {"body_font_px": 16},
            "touch_target_px": 44,
            "budgets": {"lcp_max_ms": 2000, "inp_max_ms": 150, "cls_max": 0.05},
        }
        (self.root / "docs" / "design-tokens.json").write_text(json.dumps(bad_tokens), encoding="utf-8")
        rep_bad = mes_validate.Report()
        mes_validate._impl.check_extended_gates(self.root, rep_bad, "standard", "G4-UI", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertTrue(any("G4-UI" in e and "contrast" in e.lower() for e in rep_bad.errors), rep_bad.errors)

        # Good contrast (#111827 on #FFFFFF > 17:1) must pass G4-UI
        bad_tokens["colors"]["pairs"][0]["fg"] = "#111827"
        (self.root / "docs" / "design-tokens.json").write_text(json.dumps(bad_tokens), encoding="utf-8")
        rep_ok = mes_validate.Report()
        mes_validate._impl.check_extended_gates(self.root, rep_ok, "standard", "G4-UI", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertFalse(any("G4-UI" in e for e in rep_ok.errors), rep_ok.errors)

    def test_g5b_conditional_layers_be_fe_db(self):
        _set_cfg(self.root, current_gate="G5b", has_backend="true", has_frontend="true", has_database="true")
        # Missing openapi/frontend-budget/migrations must fail
        rep_bad = mes_validate.Report()
        mes_validate._impl.check_extended_gates(self.root, rep_bad, "standard", "G5b", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertGreaterEqual(len([e for e in rep_bad.errors if "G5b:" in e]), 3)

        # Populate valid layer artifacts
        shutil.copy2(self.root / "docs" / "templates" / "openapi.json", self.root / "docs" / "openapi.json")
        shutil.copy2(self.root / "docs" / "templates" / "frontend-budget.json", self.root / "docs" / "frontend-budget.json")
        (self.root / "migrations").mkdir(exist_ok=True)
        (self.root / "migrations" / "001_init.sql").write_text("CREATE TABLE items(id INT);\n", encoding="utf-8")
        shutil.copy2(self.root / "docs" / "templates" / "DB_PERFORMANCE.md", self.root / "docs" / "DB_PERFORMANCE.md")
        rep_ok = mes_validate.Report()
        mes_validate._impl.check_extended_gates(self.root, rep_ok, "standard", "G5b", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertFalse(any("G5b:" in e for e in rep_ok.errors), rep_ok.errors)

    def test_g5c_structure_map_docstrings_and_guide(self):
        _set_cfg(self.root, current_gate="G5c", has_ui="false", has_backend="false", has_frontend="false", has_database="false")
        (self.root / "src").mkdir(exist_ok=True)
        (self.root / "src" / "app.py").write_text("def run_app():\n    return 'ok'\n", encoding="utf-8")
        (self.root / "docs" / "STRUCTURE_MAP.md").write_text("| File | Role |\n|---|---|\n", encoding="utf-8")
        (self.root / "docs" / "SYSTEM_GUIDE.md").write_text("## Tech Choice\nPython.\n## Runtime Flow\n1. Run\n## Quick Run\npython src/app.py\n", encoding="utf-8")
        (self.root / "docs" / "GLOSSARY.md").write_text("| Term | Def |\n|---|---|\n| A | a |\n", encoding="utf-8")

        # Must fail on BOTH missing STRUCTURE_MAP entry AND missing docstring
        rep_bad = mes_validate.Report()
        mes_validate._impl.check_extended_gates(self.root, rep_bad, "standard", "G5c", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertTrue(any("src/app.py" in e and "STRUCTURE_MAP" in e for e in rep_bad.errors), rep_bad.errors)
        self.assertTrue(any("run_app" in e and "docstring" in e for e in rep_bad.errors), rep_bad.errors)

        # Fix docstring and STRUCTURE_MAP -> passes G5c cleanly (ignoring earlier gates not populated in this unit check)
        (self.root / "src" / "app.py").write_text('def run_app():\n    """Run application."""\n    return "ok"\n', encoding="utf-8")
        (self.root / "docs" / "STRUCTURE_MAP.md").write_text("| File | Role |\n|---|---|\n| `src/app.py` | Main entry |\n", encoding="utf-8")
        rep_ok = mes_validate.Report()
        mes_validate._impl.check_extended_gates(self.root, rep_ok, "standard", "G5c", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertFalse(any("G5c:" in e for e in rep_ok.errors), rep_ok.errors)

    def test_g8b_commercial_handover_and_analytics(self):
        _set_cfg(self.root, current_gate="G8b")
        (self.root / "docs" / "handover-manifest.json").write_text(json.dumps({"user_guide_path": "docs/MISSING.md"}), encoding="utf-8")
        rep_bad = mes_validate.Report()
        mes_validate._impl.check_extended_gates(self.root, rep_bad, "standard", "G8b", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertTrue(any("user_guide_path" in e for e in rep_bad.errors), rep_bad.errors)

        (self.root / "docs" / "USER_GUIDE.md").write_text("# User Guide\nUsage steps.\n", encoding="utf-8")
        (self.root / "docs" / "COMMERCIAL_HANDOVER.md").write_text("# Handover\nSLA 24h. Legal compliance is outside MES scope.\n", encoding="utf-8")
        (self.root / "docs" / "handover-manifest.json").write_text(
            json.dumps({
                "user_guide_path": "docs/USER_GUIDE.md",
                "repo_and_env_guide": "README.md",
                "license": "MIT",
                "license_inventory": ["MIT"],
                "support_contact": "team@example.com",
                "analytics": {"metrics": ["dau", "errors", "retention"], "privacy_reviewed": True},
            }),
            encoding="utf-8",
        )
        rep_ok = mes_validate.Report()
        mes_validate._impl.check_extended_gates(self.root, rep_ok, "standard", "G8b", True, "en", mes_validate.parse_config(self.root / "mes.config.yml"))
        self.assertFalse(any("G8b:" in e for e in rep_ok.errors), rep_ok.errors)


if __name__ == "__main__":
    unittest.main()
