"""Acceptance tests for MES v3.7.0 guardrails: the eight practices from the reference workflow.

Each test maps to one practice: up-front architecture decisions, a design spec, current doc sources,
structured task briefs, decisions that stay with the human, approval for destructive actions, a
pre-ship review gate, and runtime-error triage into a fix task.
"""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mes_cli import blueprint  # noqa: E402
from mes_cli import cli as mes_cli  # noqa: E402
from mes_cli import errors_ops, guardrails, review, spec_ops, tasks  # noqa: E402
from mes_cli import validate as mes_validate  # noqa: E402


def _set_cfg(root: Path, **kv: str) -> None:
    """Set or append flat keys in mes.config.yml."""
    path = root / "mes.config.yml"
    text = path.read_text(encoding="utf-8")
    for key, value in kv.items():
        if re.search(rf"^{key}:", text, flags=re.M):
            text = re.sub(rf"^{key}:.*$", f"{key}: {value}", text, flags=re.M)
        else:
            text += f"\n{key}: {value}\n"
    path.write_text(text, encoding="utf-8")


class V37Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "app"
        mes_cli.init_project(self.root, name="GuardApp", profile="standard", mode="new", lang="en")
        (self.root / ".gitignore").write_text(".mes-artifacts/\n", encoding="utf-8")
        _set_cfg(self.root, mes_version="3.7.0")

    def tearDown(self):
        self.tmp.cleanup()

    def cfg(self) -> dict:
        return mes_validate.parse_config(self.root / "mes.config.yml")


class ArchitectureDecisionTests(V37Base):
    def test_architecture_decisions_before_code(self):
        cfg = self.cfg()
        findings = mes_validate.collect_v37_findings(self.root, "standard", "G3", cfg)
        self.assertTrue(any(f["code"] == "arch-missing" for f in findings))

        self.assertEqual(mes_cli.main(["arch", "init", str(self.root), "--name", "GuardApp"]), 0)
        decisions = json.loads((self.root / "docs" / "ARCHITECTURE_DECISIONS.json").read_text(encoding="utf-8"))
        self.assertIn("framework", decisions["decisions"])

        findings = mes_validate.collect_v37_findings(self.root, "standard", "G3", cfg)
        codes = {f["code"] for f in findings}
        self.assertIn("arch-framework-choice", codes)
        self.assertIn("arch-framework-date", codes)

        for key, entry in decisions["decisions"].items():
            entry.update({
                "choice": f"Chosen {key} for the pilot",
                "rationale": "Recorded before code so the agent builds from a known plan instead of choosing silently.",
                "decided_by": "Mazin",
                "decided_at": "2026-12-13",
                "status": "decided",
            })
        (self.root / "docs" / "ARCHITECTURE_DECISIONS.json").write_text(json.dumps(decisions), encoding="utf-8")
        self.assertEqual(mes_validate.collect_v37_findings(self.root, "standard", "G3", cfg), [])
        self.assertEqual(mes_cli.main(["arch", "check", str(self.root)]), 0)

    def test_architecture_gate_skipped_before_g3(self):
        findings = mes_validate.collect_v37_findings(self.root, "standard", "G2", self.cfg())
        self.assertEqual([f for f in findings if f["area"] == "architecture"], [])


class RuleLifecycleTests(V37Base):
    def test_new_rules_are_advisory_until_the_next_version(self):
        findings = mes_validate.collect_v37_findings(self.root, "standard", "G3", self.cfg())
        missing = [f for f in findings if f["code"] == "arch-missing"]
        self.assertTrue(missing)
        self.assertEqual(missing[0]["severity"], "warn")
        self.assertIn("advisory until v3.8.0", missing[0]["grace"])

        _set_cfg(self.root, mes_version="3.8.0")
        findings = mes_validate.collect_v37_findings(self.root, "standard", "G3", self.cfg())
        missing = [f for f in findings if f["code"] == "arch-missing"]
        self.assertEqual(missing[0]["severity"], "error")
        self.assertNotIn("grace", missing[0])

    def test_gate_item_lifecycle_window(self):
        self.assertEqual(mes_validate.gate_item_is_advisory("G3-10", {"mes_version": "3.7.0"}), ("3.7.0", "3.8.0"))
        self.assertIsNone(mes_validate.gate_item_is_advisory("G3-10", {"mes_version": "3.8.0"}))
        self.assertIsNone(mes_validate.gate_item_is_advisory("G1-01", {"mes_version": "3.7.0"}))

    def test_strict_mode_keeps_advisory_findings_as_warnings(self):
        report = mes_validate.Report()
        mes_validate.check_v37_guardrails(self.root, report, "standard", "G3", True, "en", self.cfg())
        self.assertEqual(report.errors, [])
        self.assertTrue(report.warnings)


class DesignSpecTests(V37Base):
    def test_design_tokens_spacing_and_button_states(self):
        _set_cfg(self.root, has_ui="true")
        cfg = self.cfg()
        (self.root / "docs" / "design-tokens.json").write_text(json.dumps({
            "colors": {"pairs": [{"name": "body", "fg": "#111827", "bg": "#FFFFFF", "kind": "normal"}]},
            "typography": {"body_font_px": 16},
            "touch_target_px": 44,
        }), encoding="utf-8")
        findings = mes_validate.collect_v37_findings(self.root, "standard", "G4-UI", cfg)
        codes = {f["code"] for f in findings}
        self.assertIn("tokens-spacing", codes)
        self.assertIn("tokens-buttons", codes)

        (self.root / "docs" / "design-tokens.json").write_text(json.dumps({
            "colors": {"pairs": [{"name": "body", "fg": "#111827", "bg": "#FFFFFF", "kind": "normal"}]},
            "typography": {"body_font_px": 16},
            "touch_target_px": 44,
            "spacing": {"base_px": 4, "scale": [4, 8, 12, 16, 24]},
            "radius": {"sm": 4, "md": 8},
            "components": {"buttons": {"primary": {
                "states": ["default", "hover", "focus-visible", "disabled", "loading"],
            }}},
        }), encoding="utf-8")
        findings = mes_validate.collect_v37_findings(self.root, "standard", "G4-UI", cfg)
        self.assertEqual([f for f in findings if f["area"] == "design-tokens"], [])
        self.assertEqual(mes_cli.main(["ui", "check", str(self.root)]), 0)
        ratios = blueprint.contrast_report(self.root)
        self.assertTrue(ratios and ratios[0]["passes"])


class DocSourceTests(V37Base):
    def test_doc_sources_coverage_and_staleness(self):
        _set_cfg(self.root, has_ai_components="true")
        (self.root / "pyproject.toml").write_text(
            '[project]\nname = "demo"\ndependencies = [\n  "requests>=2.31",\n  "flask",\n]\n', encoding="utf-8")
        cfg = self.cfg()
        findings = mes_validate.collect_v37_findings(self.root, "standard", "G5", cfg)
        self.assertTrue(any(f["code"] == "docs-sources-missing" for f in findings))

        self.assertEqual(mes_cli.main(["docs", "init", str(self.root)]), 0)
        data = json.loads((self.root / "docs" / "doc-sources.json").read_text(encoding="utf-8"))
        self.assertEqual([s["name"] for s in data["sources"]], ["requests", "flask"])

        findings = mes_validate.collect_v37_findings(self.root, "standard", "G5", cfg)
        codes = {f["code"] for f in findings}
        self.assertIn("docs-sources-url-0", codes)

        data["sources"] = [
            {"name": "requests", "version": "2.32", "docs_url": "https://requests.readthedocs.io/",
             "retrieved_via": "web", "checked_at": "2026-12-13"},
            {"name": "flask", "version": "3.1", "docs_url": "https://flask.palletsprojects.com/",
             "retrieved_via": "web", "checked_at": "2020-01-01"},
        ]
        (self.root / "docs" / "doc-sources.json").write_text(json.dumps(data), encoding="utf-8")
        findings = mes_validate.collect_v37_findings(self.root, "standard", "G5", cfg)
        self.assertEqual([f for f in findings if f["severity"] == "error" and f["area"] == "doc-sources"], [])
        self.assertTrue(any(f["code"] == "docs-sources-stale-1" for f in findings))

    def test_doc_sources_apply_to_standard_projects_without_an_ai_component(self):
        # Regression: G5-11 is an [S C] item, but the check only ran when has_ai_components was true.
        self.assertEqual(self.cfg().get("has_ai_components"), "false")
        findings = mes_validate.collect_v37_findings(self.root, "standard", "G5", self.cfg())
        self.assertTrue(any(f["code"] == "docs-sources-missing" for f in findings), findings)

        critical = mes_validate.collect_v37_findings(self.root, "critical", "G5", self.cfg())
        self.assertTrue(any(f["code"] == "docs-sources-missing" for f in critical), critical)

    def test_doc_sources_stay_out_of_scope_for_a_lite_project_without_ai(self):
        findings = mes_validate.collect_v37_findings(self.root, "lite", "G5", self.cfg())
        self.assertEqual([f for f in findings if f["area"] == "doc-sources"], [])


class StructuredTaskTests(V37Base):
    def test_structured_task_brief_sections(self):
        self.assertEqual(mes_cli.main([
            "task", "new", str(self.root), "Add health endpoint",
            "--task", "Add GET /health returning 200 with no dependencies",
            "--context", "app.py exists and serves one route",
            "--constraints", "no new dependencies, no schema change",
            "--output-shape", "endpoint plus one test",
            "--done-when", "pytest tests/test_health.py passes",
        ]), 0)
        brief = self.root / ".mes-artifacts" / "tasks" / "TASK-001.md"
        self.assertTrue(brief.is_file())
        lint = tasks.lint_tasks(self.root)
        self.assertEqual(lint["status"], "pass", lint)
        prompt = tasks.render_prompt(self.root, "TASK-001")
        for section in ("CONTEXT:", "TASK:", "CONSTRAINTS:", "OUTPUT SHAPE:"):
            self.assertIn(section, prompt)

        broken = brief.read_text(encoding="utf-8").split("## Constraints")[0]
        brief.write_text(broken, encoding="utf-8")
        self.assertEqual(mes_cli.main(["task", "lint", str(self.root)]), 1)
        findings = mes_validate.check_task_briefs(self.root)
        self.assertTrue(any(f["code"].endswith("constraints") for f in findings))


class DecisionTests(V37Base):
    def test_pending_decision_blocks_gate_advance(self):
        res = guardrails.request_decision(
            self.root, "Which auth model?", ["Session cookies", "JWT"], recommended="JWT", requested_by="agent",
        )
        self.assertEqual(res["id"], "DEC-001")
        self.assertIn("--choice B", res["resolve_command"])
        self.assertEqual(len(guardrails.pending_blocking(self.root)), 1)

        code, advance = spec_ops.gate_advance(self.root, "G1")
        self.assertEqual(code, 1)
        self.assertTrue(any("DEC-001" in b for b in advance["blockers"]), advance["blockers"])

        with self.assertRaises(ValueError):
            guardrails.resolve_decision(self.root, "DEC-001", "magic", "Mazin")

        guardrails.resolve_decision(self.root, "DEC-001", "B", "Mazin", rationale="stateless API")
        self.assertEqual(guardrails.pending_blocking(self.root), [])
        code, advance = spec_ops.gate_advance(self.root, "G1")
        self.assertFalse(any("DEC-001" in b for b in advance["blockers"]))

    def test_decision_requires_two_options(self):
        with self.assertRaises(ValueError):
            guardrails.request_decision(self.root, "Ship it?", ["yes"])


class GuardTests(V37Base):
    def test_guard_tiers_auto_notify_approve(self):
        self.assertEqual(guardrails.check(self.root, action="pytest -q")["tier"], "auto")
        notify = guardrails.check(self.root, action="docker system prune -f")
        self.assertTrue(notify["allowed"])
        self.assertEqual(notify["tier"], "notify")
        self.assertIn("notice", notify)
        self.assertEqual(guardrails.check(self.root, action="rm -rf build/")["tier"], "approve")
        self.assertEqual(guardrails.check(self.root, path="mes.config.yml")["tier"], "approve")
        maintained = guardrails.check(self.root, path="docs/doc-sources.json")
        self.assertTrue(maintained["allowed"])
        self.assertEqual(maintained["tier"], "notify")
        log = (self.root / ".mes-artifacts" / "guard-log.jsonl").read_text(encoding="utf-8")
        entries = [json.loads(line) for line in log.strip().splitlines()]
        self.assertEqual(len(entries), 4, entries)
        self.assertEqual({e["tier"] for e in entries}, {"notify", "approve"})

    def test_guard_write_tiers_and_single_use_approval(self):
        notify_write = guardrails.guard_write(self.root, "docs/design-tokens.json", kind="write_project_file")
        self.assertTrue(notify_write["allowed"])
        self.assertEqual(notify_write["tier"], "notify")
        gate = guardrails.guard_write(self.root, "mes.config.yml", kind="write_project_file")
        self.assertFalse(gate["allowed"])
        self.assertEqual(gate["tier"], "approve")
        record = guardrails.approve(self.root, gate["request_id"], "Mazin", note="reviewed the gate change")
        self.assertEqual(record["max_uses"], 1)
        self.assertTrue(guardrails.guard_write(self.root, "mes.config.yml")["allowed"])
        replay = guardrails.guard_write(self.root, "mes.config.yml")
        self.assertFalse(replay["allowed"], "a single-use approval must not authorise a second write")

    def test_approval_does_not_cover_a_different_action(self):
        guardrails.request_approval(self.root, "alembic downgrade -1", reason="revert last migration")
        guardrails.approve(self.root, "REQ-001", "Mazin")
        self.assertTrue(guardrails.check(self.root, action="alembic downgrade -1")["allowed"])
        other = guardrails.check(self.root, action="rm -rf /data")
        self.assertFalse(other["allowed"], "an approval for one action must not authorise another")

    def test_guard_blocks_destructive_and_protected_actions(self):
        denied = guardrails.check(self.root, action="rm -rf build/")
        self.assertFalse(denied["allowed"])
        self.assertEqual(denied["matches"][0]["pattern"], "recursive-delete")
        self.assertTrue(guardrails.check(self.root, action="pytest -q")["allowed"])

        request = guardrails.request_approval(
            self.root, "rm -rf build/", reason="clean stale build", requested_by="agent",
        )
        self.assertEqual(request["id"], "REQ-001")
        self.assertFalse(guardrails.check(self.root, action="rm -rf build/")["allowed"])
        guardrails.approve(self.root, "REQ-001", "Mazin", note="build is disposable")
        allowed = guardrails.check(self.root, action="rm -rf build/")
        self.assertTrue(allowed["allowed"])
        self.assertEqual(allowed["approval"], "REQ-001")

        gate = guardrails.guard_write(self.root, "mes.config.yml", kind="write_project_file")
        self.assertFalse(gate["allowed"])
        self.assertEqual(gate["status"], "approval_required")
        self.assertIn("mes guard approve", gate["how_to_approve"])
        self.assertTrue(guardrails.guard_write(self.root, "app/main.py")["allowed"])
        guardrails.approve(self.root, gate["request_id"], "Mazin")
        self.assertTrue(guardrails.guard_write(self.root, "mes.config.yml")["allowed"])

    def test_dot_prefixed_governance_paths_stay_protected(self):
        # Regression: lstrip("./") ate the leading dot, so .github/workflows/* never matched and the
        # agent could rewrite CI without an approval.
        for rel in (".github/workflows/ci.yml", "./.github/workflows/ci.yml"):
            protected = guardrails.protected_by(self.root, rel)
            self.assertIsNotNone(protected, rel)
            self.assertEqual(protected["tier"], "approve")
            self.assertEqual(protected["pattern"], ".github/workflows/*")

        absolute = str(self.root / ".github" / "workflows" / "release.yml")
        self.assertEqual(guardrails.protected_by(self.root, absolute)["tier"], "approve")
        self.assertEqual(guardrails.check(self.root, path=".github/workflows/ci.yml")["tier"], "approve")

        gate = guardrails.guard_write(self.root, ".github/workflows/ci.yml", kind="write_project_file")
        self.assertFalse(gate["allowed"])
        self.assertEqual(gate["status"], "approval_required")
        guardrails.approve(self.root, gate["request_id"], "Mazin", note="CI change reviewed")
        self.assertTrue(guardrails.guard_write(self.root, ".github/workflows/ci.yml")["allowed"])

    def test_guard_check_spends_a_single_use_approval(self):
        # Regression: check() looked the approval up but never spent it, so an approved force-push
        # stayed allowed on every later check and the use counter stayed at zero.
        request = guardrails.request_approval(self.root, "git push --force", reason="rewrite the feature branch")
        guardrails.approve(self.root, request["id"], "Mazin")
        first = guardrails.check(self.root, action="git push --force")
        self.assertTrue(first["allowed"])
        self.assertEqual(first["remaining_uses"], 0)
        record_path = self.root / ".mes-artifacts" / "approvals" / f"{request['id']}.json"
        self.assertEqual(json.loads(record_path.read_text(encoding="utf-8"))["uses"], 1)

        second = guardrails.check(self.root, action="git push --force")
        self.assertFalse(second["allowed"], "a spent approval must not authorise the same action twice")
        self.assertEqual(mes_cli.main(["guard", "check", str(self.root), "--action", "git push --force"]), 1)

    def test_multi_use_approval_is_spent_one_use_at_a_time(self):
        request = guardrails.request_approval(self.root, "docker push registry/app:1", reason="publish the image")
        guardrails.approve(self.root, request["id"], "Mazin", max_uses=2)
        self.assertTrue(guardrails.check(self.root, action="docker push registry/app:1")["allowed"])
        self.assertTrue(guardrails.check(self.root, action="docker push registry/app:1")["allowed"])
        self.assertFalse(guardrails.check(self.root, action="docker push registry/app:1")["allowed"])

    def test_guard_scan_finds_destructive_literals(self):
        script = self.root / "ops"
        script.mkdir()
        (script / "deploy.sh").write_text("#!/bin/sh\nDROP TABLE users;\n", encoding="utf-8")
        res = guardrails.scan(self.root)
        self.assertTrue(any(f["pattern"] == "sql-drop" for f in res["findings"]))
        self.assertEqual(mes_cli.main(["guard", "check", str(self.root), "--action", "git push --force"]), 1)

    def test_guard_mode_warn_does_not_block(self):
        _set_cfg(self.root, guard_mode="warn")
        res = guardrails.check(self.root, action="git reset --hard")
        self.assertTrue(res["allowed"])
        self.assertEqual(res["tier"], "approve")
        self.assertIn("not enforce", res["notice"])


class ReviewGateTests(V37Base):
    def _git_repo(self) -> None:
        for args in (["init", "-q"], ["config", "user.email", "t@example.com"],
                     ["config", "user.name", "Tester"], ["add", "-A"], ["commit", "-qm", "init"]):
            subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def _cmd(self, exit_code: int) -> str:
        return f'"{sys.executable}" -c "import sys; sys.exit({exit_code})"' 

    def test_review_gate_passes_and_records_receipt(self):
        self._git_repo()
        code, res = review.run_review(self.root, test_cmd=self._cmd(0))
        self.assertEqual(code, 0, res["blockers"])
        self.assertEqual(res["status"], "passed")
        self.assertIsNotNone(res["receipt"])
        self.assertTrue((self.root / ".mes-artifacts" / "review.json").is_file())
        self.assertTrue((self.root / ".mes-artifacts" / "review.md").is_file())
        status = review.review_status(self.root)
        self.assertTrue(status["present"])
        self.assertTrue(status["current"])

        stale = json.loads((self.root / ".mes-artifacts" / "review.json").read_text(encoding="utf-8"))
        stale["git_head"] = "deadbeef"
        (self.root / ".mes-artifacts" / "review.json").write_text(json.dumps(stale), encoding="utf-8")
        self.assertFalse(review.review_status(self.root)["current"])

    def test_review_gate_blocks_on_failing_tests(self):
        code, res = review.run_review(self.root, test_cmd=self._cmd(3))
        self.assertEqual(code, 1)
        self.assertEqual(res["status"], "failed")
        self.assertIsNone(res["receipt"])
        self.assertTrue(any(b["check"] == "tests" for b in res["blockers"]))

    def test_review_reports_a_test_command_that_cannot_start(self):
        # Regression: subprocess.run raised FileNotFoundError out of `mes review` instead of a blocker.
        self._git_repo()
        (self.root / "test-plan.json").write_text(
            json.dumps({"test_command": "mes-no-such-interpreter -m unittest discover -s tests"}), encoding="utf-8")
        code, res = review.run_review(self.root)
        self.assertEqual(code, 1)
        self.assertEqual(res["status"], "failed")
        blocker = next(b for b in res["blockers"] if b["check"] == "tests")
        self.assertIn("could not start", blocker["message"])
        self.assertIn("mes-no-such-interpreter", blocker["message"])
        self.assertIn("error", res["steps"]["tests"])

    def test_python_alias_resolves_to_the_running_interpreter(self):
        with mock.patch.object(mes_cli.shutil, "which", return_value=None):
            self.assertEqual(mes_cli._resolve_test_executable("python"), sys.executable)
            self.assertEqual(mes_cli._resolve_test_executable("python3"), sys.executable)
            self.assertEqual(mes_cli._resolve_test_executable("node"), "node")
        with mock.patch.object(mes_cli.shutil, "which", return_value="/usr/bin/python"):
            # a name that does resolve on PATH is passed through untouched
            self.assertEqual(mes_cli._resolve_test_executable("python"), "python")

    def test_test_plan_saying_python_runs_when_only_python3_is_installed(self):
        (self.root / "test-plan.json").write_text(
            json.dumps({"test_command": 'python -c "import sys; sys.exit(0)"'}), encoding="utf-8")
        with mock.patch.object(mes_cli.shutil, "which", return_value=None):
            code, record = mes_cli.run_test_command(self.root)
        self.assertEqual(code, 0, record)
        self.assertEqual(record["argv"][0], sys.executable)

    def test_review_reports_notify_tier_notices(self):
        # Regression: notice findings were counted but never surfaced in review.json or review.md.
        self._git_repo()
        (self.root / "docs" / "doc-sources.json").write_text(json.dumps({"sources": []}), encoding="utf-8")
        _, res = review.run_review(self.root, test_cmd=self._cmd(0))
        notices = [n for n in res["notices"] if n["check"] == "notify-tier"]
        self.assertTrue(notices, res)
        self.assertEqual(notices[0]["file"], "docs/doc-sources.json")
        self.assertEqual(res["steps"]["diff"]["notices"], len(res["notices"]))
        self.assertIn("## Notices", (self.root / ".mes-artifacts" / "review.md").read_text(encoding="utf-8"))

    def test_review_is_stale_after_uncommitted_changes(self):
        # Regression: freshness compared only git HEAD, so uncommitted edits still counted as reviewed.
        self._git_repo()
        code, res = review.run_review(self.root, test_cmd=self._cmd(0))
        self.assertEqual(code, 0, res["blockers"])
        self.assertTrue(review.review_status(self.root)["current"])

        (self.root / "late_change.py").write_text("VALUE = 1\n", encoding="utf-8")
        status = review.review_status(self.root)
        self.assertFalse(status["current"], status)
        self.assertTrue(status["worktree_dirty"])
        self.assertIn("working tree", status["reason"])

    def test_review_diff_flags_risky_additions(self):
        (self.root / ".gitignore").write_text(".mes-artifacts/\n", encoding="utf-8")
        findings = review.review_diff(self.root, ["mes.config.yml"])
        self.assertTrue(any(f["check"] == "protected-path" for f in findings))


class ErrorTriageTests(V37Base):
    TRACEBACK = (
        'Traceback (most recent call last):\n'
        '  File "app/orders.py", line 88, in apply_discount\n'
        '    total = price / count\n'
        'ZeroDivisionError: division by zero\n'
    )

    def test_error_ingest_dedupe_and_fix_plan(self):
        first = errors_ops.ingest_error(self.root, self.TRACEBACK, source="log", environment="staging")
        self.assertEqual(first["type"], "ZeroDivisionError")
        self.assertEqual(first["file"], "app/orders.py")
        self.assertEqual(first["function"], "apply_discount")
        second = errors_ops.ingest_error(self.root, self.TRACEBACK, source="log")
        self.assertEqual(second["id"], first["id"])
        self.assertEqual(second["occurrences"], 2)
        self.assertEqual(len(errors_ops.list_errors(self.root)), 1)

        plan = errors_ops.plan_fix(self.root, first["id"])
        self.assertTrue(Path(plan["task_path"]).is_file())
        self.assertTrue(Path(plan["pr_draft"]).is_file())
        self.assertIn("--task", plan["next"])
        self.assertEqual(tasks.lint_tasks(self.root)["status"], "pass")
        self.assertEqual(errors_ops.list_errors(self.root)[0]["status"], "planned")

        errors_ops.resolve_error(self.root, first["id"], note="fixed in #12")
        self.assertEqual(errors_ops.list_errors(self.root)[0]["status"], "fixed")

    def test_error_ingest_from_monitor_payload(self):
        payload = {
            "exception": {"values": [{
                "type": "KeyError",
                "value": "'tenant_id'",
                "stacktrace": {"frames": [{"filename": "app/api.py", "lineno": 42, "function": "handler"}]},
            }]},
            "environment": "production",
            "release": "2.0.1",
        }
        record = errors_ops.ingest_error(self.root, payload, source="sentry")
        self.assertEqual(record["type"], "KeyError")
        self.assertEqual(record["file"], "app/api.py")
        self.assertEqual(record["environment"], "production")
        self.assertEqual(record["severity"], "S2")


if __name__ == "__main__":
    unittest.main()
