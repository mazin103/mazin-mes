# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT

"""Runtime error triage: normalize a report, dedupe it, and turn it into a fix task plus a PR draft.

An error monitor is only useful if the loop closes: the error arrives, it becomes a reproducible
work item with a proposed fix, and the fix is reviewed like any other change. ``mes errors`` is that
loop without a vendor: ingest a JSON payload or a raw traceback, get a stable fingerprint, and get a
structured task brief and a pull-request body ready for review.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mes_cli import tasks

ERRORS_DIR = Path(".mes-artifacts") / "errors"
SEVERITIES = ("S1", "S2", "S3", "S4")
STATUSES = ("open", "planned", "fixed", "ignored")
FRAME_RE = re.compile(r'File "(?P<file>[^"]+)", line (?P<line>\d+), in (?P<function>[\w<>._]+)')
TYPE_RE = re.compile(r"^(?P<type>[A-Za-z_][\w.]*(?:Error|Exception|Warning|Interrupt|Exit))\s*:\s*(?P<message>.*)$")
HIGH_RISK_HINTS = (
    "data loss", "corrupt", "unauthorized", "permission denied", "timeout", "crash",
    "keyerror", "unhandled", "integrityerror", "operationalerror",
)


def errors_dir(root: Path) -> Path:
    """Return the error-triage directory for a project."""
    return root.resolve() / ERRORS_DIR


def _now() -> str:
    """Return the current UTC time as an ISO string."""
    return datetime.now(timezone.utc).isoformat()


def _trim(text: str, limit: int = 400) -> str:
    """Trim long text for a stored sample."""
    text = re.sub(r"\s+", " ", str(text)).strip()
    return text[:limit]


def normalize(payload: dict[str, Any] | str, source: str = "generic") -> dict[str, Any]:
    """Normalize a raw traceback or a monitor payload into the fields MES triages on."""
    error: dict[str, Any] = {
        "type": "", "message": "", "file": "", "line": 0, "function": "",
        "environment": "", "release": "", "source": source, "stack": "",
    }
    if isinstance(payload, str):
        text = payload.strip()
        error["stack"] = text[-4000:]
        for match in FRAME_RE.finditer(text):
            error["file"] = match.group("file")
            error["line"] = int(match.group("line"))
            error["function"] = match.group("function")
        last_line = next((ln.strip() for ln in reversed(text.splitlines()) if ln.strip()), "")
        typed = TYPE_RE.match(last_line)
        if typed:
            error["type"] = typed.group("type").split(".")[-1]
            error["message"] = _trim(typed.group("message"), 300)
        else:
            error["message"] = _trim(last_line, 300)
        return error

    data = payload if isinstance(payload, dict) else {}
    exception = data.get("exception") if isinstance(data.get("exception"), dict) else {}
    values = exception.get("values") if isinstance(exception.get("values"), list) else []
    first = values[0] if values and isinstance(values[0], dict) else {}
    error["type"] = str(data.get("type") or data.get("error_type") or first.get("type") or "").split(".")[-1]
    error["message"] = _trim(data.get("message") or data.get("error") or first.get("value") or "", 300)
    frames = ((first.get("stacktrace") or {}).get("frames") or []) if isinstance(first.get("stacktrace"), dict) else []
    if frames and isinstance(frames[-1], dict):
        error["file"] = str(frames[-1].get("filename") or frames[-1].get("file") or "")
        error["line"] = int(frames[-1].get("lineno") or frames[-1].get("line") or 0)
        error["function"] = str(frames[-1].get("function") or "")
    error["file"] = str(data.get("file") or error["file"])
    error["line"] = int(data.get("line") or error["line"] or 0)
    error["function"] = str(data.get("function") or error["function"])
    error["environment"] = str(data.get("environment") or data.get("env") or "")
    error["release"] = str(data.get("release") or data.get("version") or "")
    error["stack"] = str(data.get("stack") or data.get("traceback") or "")[-4000:]
    if not error["message"]:
        error["message"] = _trim(json.dumps(data, ensure_ascii=False), 300)
    return error


def fingerprint(error: dict[str, Any]) -> str:
    """Return a stable short fingerprint for an error (type + message + top frame)."""
    key = "|".join([
        str(error.get("type", "")).lower(),
        re.sub(r"\d+", "#", str(error.get("message", "")).lower()),
        str(error.get("file", "")),
        str(error.get("function", "")),
    ])
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:10]


def guess_severity(error: dict[str, Any]) -> str:
    """Guess an MES bug severity from the error shape (the human can override it)."""
    text = f"{error.get('type', '')} {error.get('message', '')}".lower()
    if any(hint in text for hint in HIGH_RISK_HINTS):
        return "S2"
    return "S3"


def ingest_error(
    root: Path,
    payload: dict[str, Any] | str,
    source: str = "generic",
    environment: str = "",
    release: str = "",
    severity: str | None = None,
) -> dict[str, Any]:
    """Store or update one triaged error and return its record."""
    error = normalize(payload, source=source)
    if environment:
        error["environment"] = environment
    if release:
        error["release"] = release
    fp = fingerprint(error)
    path = errors_dir(root) / f"ERR-{fp}.json"
    existing: dict[str, Any] = {}
    if path.is_file():
        try:
            existing = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            existing = {}
    record = {
        "id": f"ERR-{fp}",
        "fingerprint": fp,
        "type": error["type"],
        "message": error["message"],
        "file": error["file"],
        "line": error["line"],
        "function": error["function"],
        "environment": error["environment"] or existing.get("environment", ""),
        "release": error["release"] or existing.get("release", ""),
        "source": source,
        "severity": severity or existing.get("severity") or guess_severity(error),
        "status": existing.get("status", "open"),
        "occurrences": int(existing.get("occurrences", 0)) + 1,
        "first_seen": existing.get("first_seen", _now()),
        "last_seen": _now(),
        "task_id": existing.get("task_id", ""),
        "samples": (existing.get("samples", []) + [str(error["stack"])[-1200:]])[-5:],
    }
    if severity and severity not in SEVERITIES:
        raise ValueError(f"Invalid severity '{severity}'. Choose one of: {', '.join(SEVERITIES)}.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    record["path"] = str(path)
    return record


def list_errors(root: Path, status: str | None = None) -> list[dict[str, Any]]:
    """List triaged errors, newest first, optionally filtered by status."""
    folder = errors_dir(root)
    if not folder.is_dir():
        return []
    rows: list[dict[str, Any]] = []
    for path in sorted(folder.glob("ERR-*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if status and data.get("status") != status:
            continue
        data["path"] = str(path)
        rows.append(data)
    return sorted(rows, key=lambda r: r.get("last_seen", ""), reverse=True)


def plan_fix(root: Path, error_id: str, owner: str = "agent", branch: str | None = None) -> dict[str, Any]:
    """Turn an error into a structured fix task plus a pull-request draft."""
    root = root.resolve()
    wanted = error_id.strip()
    if not wanted.startswith("ERR-"):
        wanted = f"ERR-{wanted}"
    path = errors_dir(root) / f"{wanted}.json"
    if not path.is_file():
        raise FileNotFoundError(f"Error record not found: {path}")
    record = json.loads(path.read_text(encoding="utf-8"))
    frame = f"{record.get('file', '?')}:{record.get('line', 0)} in {record.get('function') or '?'}"
    branch_name = branch or f"fix/{record['id'].lower()}"
    task = tasks.new_task(
        root,
        title=f"Fix {record.get('type') or 'runtime error'}: {record.get('message', '')[:70]}",
        task=(
            f"Reproduce {record['id']} ({record.get('type')}: {record.get('message')}), "
            f"find the root cause at {frame}, fix it, and add a regression test that fails "
            "before the fix and passes after it."
        ),
        context=(
            f"Error id: {record['id']} (fingerprint {record['fingerprint']})\n"
            f"Occurrences: {record.get('occurrences', 1)} · first seen {record.get('first_seen')} · "
            f"last seen {record.get('last_seen')}\n"
            f"Environment: {record.get('environment') or 'unspecified'} · "
            f"release: {record.get('release') or 'unspecified'}\n"
            f"Severity guess: {record.get('severity')}\n"
            f"Top frame: {frame}\n"
            "Sample:\n" + (record.get("samples") or [""])[-1]
        ),
        constraints=(
            "Do not change behaviour outside the failing path. No new dependency without a recorded decision. "
            "No production data in tests. Do not touch secrets or CI configuration."
        ),
        output_shape=(
            "A branch with the fix, the regression test, and a short note naming the root cause. "
            "Run `mes bug assess` before the fix and `mes bug verify` after it so the evidence is recorded."
        ),
        done_when=(
            "The reproduction test fails on the parent commit and passes on the fix branch, "
            "and `mes review .` passes."
        ),
        requested_by=owner,
        status="open",
    )
    pr_path = errors_dir(root) / f"{record['id']}-pr.md"
    pr_body = [
        f"# Fix {record.get('type') or 'runtime error'}: {record.get('message', '')[:90]}",
        "",
        f"- Error record: `{record['id']}` (fingerprint `{record['fingerprint']}`)",
        f"- Severity: {record.get('severity')} · occurrences: {record.get('occurrences', 1)}",
        f"- Top frame: `{frame}`",
        f"- Task brief: `{task['path']}`",
        "",
        "## Reproduction",
        "",
        "<!-- fill with the failing test command and its output before the fix -->",
        "",
        "## Root cause",
        "",
        "<!-- one paragraph: why the error happened, not just where -->",
        "",
        "## Fix",
        "",
        "<!-- what changed and why this is the smallest safe change -->",
        "",
        "## Verification",
        "",
        "- [ ] Regression test fails before the fix and passes after it (`mes bug verify`)",
        "- [ ] `mes review .` passes",
        "- [ ] No behaviour change outside the failing path",
        "",
        "## Risk and rollback",
        "",
        "<!-- blast radius, and how to revert -->",
        "",
    ]
    pr_path.write_text("\n".join(pr_body), encoding="utf-8")
    record.update({"status": "planned", "task_id": task["id"], "branch": branch_name, "pr_draft": str(pr_path)})
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {
        "error": record["id"],
        "task_id": task["id"],
        "task_path": task["path"],
        "pr_draft": str(pr_path),
        "branch": branch_name,
        "next": f"git switch -c {branch_name} && mes agent run . --task {task['id']} --worktree",
    }


def resolve_error(root: Path, error_id: str, note: str = "", status: str = "fixed") -> dict[str, Any]:
    """Mark an error record as fixed or ignored with a note."""
    if status not in STATUSES:
        raise ValueError(f"Invalid status '{status}'. Choose one of: {', '.join(STATUSES)}.")
    wanted = error_id.strip()
    if not wanted.startswith("ERR-"):
        wanted = f"ERR-{wanted}"
    path = errors_dir(root) / f"{wanted}.json"
    if not path.is_file():
        raise FileNotFoundError(f"Error record not found: {path}")
    record = json.loads(path.read_text(encoding="utf-8"))
    record.update({"status": status, "resolution_note": note.strip(), "resolved_at": _now()})
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return record
