"""Regression tests reproducing BUG-001 (gate skipping) and BUG-002 (EN validator footer) via MES bugfix workflow."""
from __future__ import annotations

import json
import re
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
from mes_cli import validate as mes_validate  # noqa: E402


class V36BugfixRegressionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_bug001_cannot_skip_prerequisite_gates_on_advance(self) -> None:
        mes_cli.init_project(self.root, name="SeqApp", profile="standard", mode="new", lang="en")
        (self.root / "docs" / "PROJECT_BRIEF.md").write_text("# Brief\nReady.\n", encoding="utf-8")
        (self.root / "docs" / "PROJECT_STATUS.md").write_text("# Status\nReady.\n", encoding="utf-8")
        (self.root / "docs" / "RISK_REGISTER.md").write_text("| ID | Risk | Mit |\n|---|---|---|\n| R1 | x | y |\n", encoding="utf-8")
        (self.root / "docs" / "DECISION_LOG.md").write_text("| ID | D |\n|---|---|\n| A1 | b |\n", encoding="utf-8")
        (self.root / "docs" / "SRS.md").write_text("| ID | Desc |\n|---|---|\n| FR-001 | Core |\n", encoding="utf-8")
        (self.root / "docs" / "TRACEABILITY_MATRIX.md").write_text(
            "| Req | Summary | Priority | Component | Test ID | Release | Status |\n"
            "|---|---|---|---|---|---|---|\n"
            "| FR-001 | Core | Must | src/a.py | test_fr001 | 1.0 | Done |\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "ARCHITECTURE.md").write_text("# Arch\nMonolith.\n", encoding="utf-8")
        (self.root / "docs" / "DISCOVERY.md").write_text(
            "# Discovery\n## Competitors\n| C | N |\n|---|---|\n| A | 1 |\n| B | 2 |\n\n"
            "## Delivery Roadmap\n| P | E |\n|---|---|\n| P1 | 1w |\n| P2 | 1w |\n| P3 | 1w |\n\n"
            "## Domain\nOutside MES scope.\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "business-model.json").write_text(
            json.dumps({"segments": ["s"], "value_proposition": "v", "channels": ["c"], "revenue_or_value": ["r"], "cost_drivers": ["d"]}),
            encoding="utf-8",
        )
        (self.root / "docs" / "contracts-index.json").write_text(
            json.dumps({
                "schema": "mes-contracts-index/v1",
                "standalone": False,
                "versioning_policy": "SemVer 2.0.0",
                "deprecation_notice_days": 90,
                "error_format": "RFC9457",
                "integrations": [
                    {
                        "name": "CoreService",
                        "direction": "outbound",
                        "protocol": "HTTPS/JSON",
                        "timeout_ms": 5000,
                        "retry_policy": "exponential-backoff-max-3",
                        "idempotent": True,
                    }
                ],
                "auth_boundaries": {"strategy": "token", "rate_limit_rpm": 60},
                "plugins_and_extensions": [{"name": "default", "manifest_schema": "v1"}],
            }),
            encoding="utf-8",
        )
        (self.root / "docs" / "UX_RESEARCH.md").write_text(
            "# UX Research\n## Top Tasks\n"
            "| Task | User Role | Context & Goal | Error & Recovery Path |\n"
            "|---|---|---|---|\n"
            "| Sign in | User | Auth | Retry |\n"
            "| Create | Editor | Save | Validate |\n"
            "| Export | Admin | CSV | Fallback |\n\n"
            "## Information Architecture\n- Root -> Dashboard\n\n"
            "## Empty, Error, Loading & Offline States\nAll 4 states defined.\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "ux-metrics.json").write_text(json.dumps({"participants_count": 4, "task_completion_pct": 90, "sus_score": 80}), encoding="utf-8")
        (self.root / "docs" / "UX_UI_SPEC.md").write_text(
            "# UI Spec\ndefault hover focus-visible disabled loading\n"
            "Arabic BiDi: dir=\"rtl\", lang=\"ar\", Intl, CLDR formatting.\n"
            "Empty, error, loading, offline states documented.\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "design-tokens.json").write_text(
            json.dumps({
                "colors": {"pairs": [{"name": "p", "fg": "#111827", "bg": "#FFFFFF", "kind": "normal"}]},
                "typography": {"body_font_px": 16},
                "touch_target_px": 44,
                "budgets": {"lcp_max_ms": 1800, "inp_max_ms": 120, "cls_max": 0.04},
            }),
            encoding="utf-8",
        )
        # Pre-check G0..G5 manually while current_gate is still 'none'
        qg = self.root / "checklists" / "QUALITY_GATES.md"
        lines = []
        for ln in qg.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^- \[ \] (G[0-9A-Za-z-]+)-(\d+)(.*)$", ln)
            if m and mes_validate.gate_rank(mes_validate.normalize_gate(m.group(1))) <= mes_validate.gate_rank("G5"):
                lines.append(f"- [x] {m.group(1)}-{m.group(2)}{m.group(3)} — Evidence: docs/PROJECT_STATUS.md")
            else:
                lines.append(ln)
        qg.write_text("\n".join(lines) + "\n", encoding="utf-8")

        rc_jump, res_jump = spec_ops.gate_advance(self.root, "G5")
        self.assertEqual(rc_jump, 1, res_jump)
        self.assertFalse(res_jump["advanced"])

    def test_bug002_english_validator_stdout_has_zero_arabic_chars(self) -> None:
        mes_cli.init_project(self.root, name="LangEnApp", profile="standard", mode="new", lang="en")
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "mes.py"), "validate", "--root", str(self.root), "--strict"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        has_arabic = any("\u0600" <= ch <= "\u06ff" for ch in proc.stdout)
        self.assertFalse(has_arabic, f"Unexpected Arabic text in --lang en output:\n{proc.stdout}")


if __name__ == "__main__":
    unittest.main()
