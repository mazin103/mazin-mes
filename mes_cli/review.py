# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT

"""Pre-ship review gate: standards validation, secrets, tests and a diff review in one record.

``mes review`` is what CI runs on every pull request and what ``mes release-check`` requires before
a release. It answers three questions with evidence: does the project still pass its own standard,
do the tests actually run green, and does the change itself look safe to merge.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mes_cli import guardrails, v35_ops
from mes_cli import validate as mes_validate

REVIEW_JSON = Path(".mes-artifacts") / "review.json"
REVIEW_MD = Path(".mes-artifacts") / "review.md"
MAX_DIFF_BYTES = 2_000_000
PLACEHOLDER_PATHS = ("docs/templates/", "locales/", "starter/", "playbooks/", "standard/", "checklists/")
CLI_PATHS = ("mes_cli/cli.py", "scripts/", "__main__.py", "_cli.py")
RISKY_ADDITIONS = (
    ("debug-statement", re.compile(r"^\+\s*(?:breakpoint\(|pdb\.set_trace\(|console\.log\(|debugger;)")),
    ("debug-print", re.compile(r"^\+\s*print\(")),
    ("todo-added", re.compile(r"^\+\s*.*\b(?:TODO|FIXME|XXX)\b")),
    ("test-skip-added", re.compile(r"^\+\s*.*(?:@pytest\.mark\.skip|@unittest\.skip|\.skip\()")),
)


def _git(root: Path, *args: str) -> str:
    """Run a read-only git command in the project and return stdout (empty on failure)."""
    if not (root / ".git").exists():
        return ""
    try:
        proc = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=120, shell=False)
    except (OSError, subprocess.SubprocessError):
        return ""
    return proc.stdout if proc.returncode == 0 else ""


def changed_files(root: Path, base: str = "HEAD") -> list[str]:
    """List files changed against a git base (working tree included)."""
    root = root.resolve()
    names: set[str] = set()
    for args in (
        ("diff", "--name-only", base),
        ("diff", "--name-only", "--cached", base),
        ("ls-files", "--others", "--exclude-standard"),
    ):
        for line in _git(root, *args).splitlines():
            line = line.strip()
            if line:
                names.add(line)
    return sorted(names)


def _worktree_state(root: Path) -> dict[str, Any]:
    """Return a fingerprint of the working tree, so a review can be matched to the files it saw."""
    status = _git(root, "status", "--porcelain")
    diff = _git(root, "diff", "HEAD")
    digest = hashlib.sha256()
    digest.update(status.encode("utf-8", "replace"))
    digest.update(b"\0")
    digest.update(diff.encode("utf-8", "replace"))
    return {"dirty": bool(status.strip()), "fingerprint": digest.hexdigest()[:16]}


def _is_cli_file(rel: str) -> bool:
    """Return whether a path is a CLI entry point, where print() is product output."""
    return rel.startswith(CLI_PATHS) or rel.endswith(CLI_PATHS)


def _is_placeholder_file(rel: str) -> bool:
    """Return whether a path is a template/placeholder file where TODO markers are expected."""
    return rel.startswith(PLACEHOLDER_PATHS) or "template" in rel.lower()


def _is_test_path(rel: str) -> bool:
    """Return whether a path looks like a test file."""
    lowered = rel.lower()
    return ("test" in lowered and (lowered.endswith((".py", ".js", ".ts", ".tsx", ".dart", ".go", ".rs"))
                                   or "/tests/" in f"/{lowered}"))


def _is_source_path(rel: str) -> bool:
    """Return whether a path looks like production source code."""
    return rel.endswith((".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".dart", ".php", ".rb", ".java", ".cs"))


def review_diff(root: Path, files: list[str], base: str = "HEAD") -> list[dict[str, str]]:
    """Review the actual diff for risky additions and unprotected changes to governed files."""
    root = root.resolve()
    findings: list[dict[str, str]] = []
    diff = _git(root, "diff", base)
    if len(diff) > MAX_DIFF_BYTES:
        diff = diff[:MAX_DIFF_BYTES]
    current_file = ""
    added_by_file: dict[str, list[str]] = {}
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:]
            continue
        for name, pattern in RISKY_ADDITIONS:
            if name == "todo-added" and _is_placeholder_file(current_file):
                break
            if name == "debug-print" and (_is_cli_file(current_file) or _is_test_path(current_file)):
                break
            if pattern.search(line):
                findings.append({
                    "severity": "warning",
                    "check": name,
                    "message": "risky line added",
                    "file": current_file,
                    "text": line[1:].strip()[:160],
                })
                break
        if line.startswith("+") and not line.startswith("+++"):
            added_by_file[current_file] = added_by_file.get(current_file, []) + [line]

    for rel in files:
        if _is_source_path(rel) and not _is_test_path(rel):
            touched_tests = [f for f in files if _is_test_path(f)]
            if not touched_tests:
                findings.append({
                    "severity": "warning",
                    "check": "test-coverage",
                    "message": "source changed without a test change in the same diff",
                    "file": rel,
                    "text": "",
                })
        protected = guardrails.protected_by(root, rel)
        if protected and not guardrails.find_approval(root, path=rel):
            if protected["tier"] == "approve":
                findings.append({
                    "severity": "warning",
                    "check": "protected-path",
                    "message": (
                        f"governance file changed ({protected['pattern']}); confirm a human approved it "
                        "with `mes guard approve`"
                    ),
                    "file": rel,
                    "text": "",
                })
            else:
                findings.append({
                    "severity": "notice",
                    "check": "notify-tier",
                    "message": f"agent-maintained file changed ({protected['pattern']}); recorded, no approval needed",
                    "file": rel,
                    "text": "",
                })
        added = added_by_file.get(rel, [])
        if len(added) > 400:
            findings.append({
                "severity": "warning",
                "check": "large-change",
                "message": f"{len(added)} added lines in one file; split the change or justify the size",
                "file": rel,
                "text": "",
            })
    return findings


def run_review(
    root: Path,
    base: str = "HEAD",
    test_cmd: str | None = None,
    skip_tests: bool = False,
    issue_receipt: bool = True,
) -> tuple[int, dict[str, Any]]:
    """Run the full review gate and write .mes-artifacts/review.json plus review.md."""
    root = root.resolve()
    started = datetime.now(timezone.utc)
    worktree = _worktree_state(root)
    blockers: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    notices: list[dict[str, str]] = []
    steps: dict[str, Any] = {}

    if not (root / "mes.config.yml").is_file():
        return 1, {
            "status": "failed",
            "error": f"mes.config.yml not found in {root}",
            "blockers": [],
            "warnings": [],
            "steps": {},
        }

    code, report, profile, gate = mes_validate.validate_project(root, strict=True, template=False)
    steps["standard"] = {
        "exit_code": code,
        "errors": report.errors[:40],
        "warnings": report.warnings[:40],
        "profile": profile,
        "gate": gate,
    }
    for message in report.errors:
        blockers.append({
            "severity": "error", "check": "mes-standard", "message": message, "file": "mes.config.yml", "text": "",
        })

    from mes_cli import cli as mes_cli  # local import keeps the CLI free to import this module

    audit_result = mes_cli.audit(root, secrets_only=True)
    secrets = [f for f in audit_result.get("findings", []) if f.get("severity") in ("high", "critical")]
    steps["secrets"] = {"checked": audit_result.get("scanned_files", 0), "findings": len(secrets)}
    for finding in secrets:
        blockers.append({
            "severity": "error",
            "check": finding.get("check", "secrets"),
            "message": finding.get("message", "secret finding"),
            "file": finding.get("file", ""),
            "text": "",
        })

    if skip_tests:
        steps["tests"] = {"status": "skipped", "reason": "--skip-tests"}
    else:
        try:
            test_code, record = mes_cli.run_test_command(root, test_cmd)
        except SystemExit as exc:
            steps["tests"] = {"status": "not-configured", "reason": str(exc)}
            warnings.append({
                "severity": "warning", "check": "tests", "message": f"no test command: {exc}",
                "file": "test-plan.json", "text": "",
            })
        else:
            steps["tests"] = {
                "status": record["status"],
                "command": record["command"],
                "returncode": record["returncode"],
                "duration_s": record["duration_s"],
            }
            if record.get("error"):
                steps["tests"]["error"] = record["error"]
            if test_code != 0:
                blockers.append({
                    "severity": "error",
                    "check": "tests",
                    "message": (
                        f"test command could not start: {record['error']}"
                        if record.get("error") else f"test command failed: {record['command']}"
                    ),
                    "file": ".mes-artifacts/test-run.json",
                    "text": (record.get("stdout_tail") or record.get("error") or "")[-400:],
                })

    files = changed_files(root, base)
    diff_findings = review_diff(root, files, base)
    for finding in diff_findings:
        if finding["severity"] == "error":
            blockers.append(finding)
        elif finding["severity"] == "warning":
            warnings.append(finding)
        elif finding["severity"] == "notice":
            notices.append(finding)
    steps["diff"] = {
        "base": base,
        "changed_files": files,
        "findings": len(diff_findings),
        "warnings": len(warnings),
        "notices": len(notices),
    }

    status = "passed" if not blockers else "failed"
    result: dict[str, Any] = {
        "status": status,
        "project": str(root),
        "git_head": guardrails.git_head(root),
        "worktree": worktree,
        "base": base,
        "profile": profile,
        "gate": gate,
        "reviewed_at": started.isoformat(),
        "changed_files": files,
        "steps": steps,
        "blockers": blockers,
        "warnings": warnings,
        "notices": notices,
        "receipt": None,
    }
    if status == "passed" and issue_receipt:
        result["receipt"] = v35_ops.write_gate_receipt(
            root, "REVIEW", outcome="VERIFIED", record_type="review",
            extra={"git_head": result["git_head"], "base": base, "tests": steps.get("tests", {}).get("status"),
                   "changed_files": len(files), "warnings": len(warnings), "notices": len(notices)},
        )

    out_json = root / REVIEW_JSON
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = [
        "# MES Review Gate",
        "",
        f"- Status: **{status.upper()}**",
        f"- Reviewed at: {result['reviewed_at']}",
        f"- Profile / gate: `{profile}` / `{gate}`",
        f"- Base: `{base}` · changed files: {len(files)}",
        f"- Standard: {'pass' if code == 0 else f'{len(report.errors)} errors'}",
        f"- Secrets: {len(secrets)} high/critical",
        f"- Tests: {steps.get('tests', {}).get('status', 'not run')}",
        "",
        "## Blockers",
    ]
    lines += [f"- **{b['check']}** — {b['message']} (`{b['file']}`)" for b in blockers] or ["- None"]
    lines += ["", "## Warnings"]
    lines += [f"- `{w['check']}` — {w['message']} (`{w['file']}`)" for w in warnings] or ["- None"]
    lines += ["", "## Notices"]
    lines += [f"- `{n['check']}` — {n['message']} (`{n['file']}`)" for n in notices] or ["- None"]
    lines += ["", "> Automated review only. A human still approves the merge and the release."]
    (root / REVIEW_MD).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return (0 if status == "passed" else 1), result


def review_status(root: Path) -> dict[str, Any]:
    """Report whether a passing review exists for the current commit."""
    root = root.resolve()
    data = guardrails.read_json(root / REVIEW_JSON) or {}
    head = guardrails.git_head(root)
    worktree = _worktree_state(root)
    if not data:
        return {"present": False, "current": False, "reason": "no review recorded; run `mes review .`"}
    head_ok = head is None or data.get("git_head") == head
    recorded_tree = data.get("worktree")
    tree_ok = (not isinstance(recorded_tree, dict)
               or recorded_tree.get("fingerprint") == worktree["fingerprint"])
    fresh = data.get("status") == "passed" and head_ok and tree_ok
    if fresh:
        reason = "review matches the current commit"
    elif not head_ok:
        reason = "review is stale or failed; re-run `mes review .`"
    else:
        reason = ("the working tree changed after this review (uncommitted edits or new files); "
                  "re-run `mes review .`")
    return {
        "present": True,
        "current": fresh,
        "status": data.get("status"),
        "reviewed_at": data.get("reviewed_at"),
        "git_head": data.get("git_head"),
        "head_now": head,
        "worktree_dirty": worktree["dirty"],
        "reason": reason,
    }
