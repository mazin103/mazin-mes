# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT

"""Human-in-the-loop guardrails: pending decisions and approval for destructive or protected actions.

Two rules the standard states in prose and this module enforces mechanically:

* A decision that belongs to the human (auth model, database engine, anything irreversible) is
  recorded as a pending ``DEC-###`` request. Gates cannot advance while a blocking request is open.
* Anything that can delete or overwrite something important needs an explicit approval record
  created by a person (``mes guard approve``). An agent can request an approval; it can never
  grant one.
"""
from __future__ import annotations

import fnmatch
import hashlib
import json
import re
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from mes_cli import validate as mes_validate

DECISIONS_DIR = Path(".mes-artifacts") / "decisions"
APPROVALS_DIR = Path(".mes-artifacts") / "approvals"
DECISION_LOG = Path("docs") / "DECISION_LOG.md"

PROTECTED_PATHS = (
    "mes.config.yml",
    "AGENTS.md",
    "SECURITY.md",
    "checklists/QUALITY_GATES.md",
    "docs/DECISION_LOG.md",
    "docs/ARCHITECTURE_DECISIONS.json",
    "docs/doc-sources.json",
    "docs/design-tokens.json",
    "docs/openapi.json",
    "docs/handover-manifest.json",
    "docs/GUARDRAILS.md",
    "docs/specs/*",
    ".github/workflows/*",
    "migrations/*",
    "alembic/versions/*",
    "prisma/migrations/*",
)

DESTRUCTIVE_PATTERNS = (
    ("recursive-delete", re.compile(r"\brm\s+-[A-Za-z]*[rR][A-Za-z]*[fF]?\b"), "high"),
    ("windows-recursive-delete", re.compile(r"\bRemove-Item\b[^\n]*-Recurse", re.IGNORECASE), "high"),
    ("force-push", re.compile(r"\bgit\s+push\b[^\n]*(?:--force\b|\s-f\b)"), "high"),
    ("hard-reset", re.compile(r"\bgit\s+reset\s+--hard\b"), "high"),
    ("worktree-clean", re.compile(r"\bgit\s+clean\s+-[A-Za-z]*[fd]"), "high"),
    ("branch-delete", re.compile(r"\bgit\s+branch\s+-D\b"), "medium"),
    ("sql-drop", re.compile(r"\b(?:DROP|TRUNCATE)\s+(?:TABLE|DATABASE|SCHEMA|INDEX|VIEW)\b", re.IGNORECASE), "high"),
    ("sql-delete-all", re.compile(r"\bDELETE\s+FROM\s+[\w.\"]+\s*(?:;|$)", re.IGNORECASE | re.MULTILINE), "high"),
    ("migration-rollback", re.compile(
        r"\b(?:alembic\s+downgrade|flyway\s+undo|prisma\s+migrate\s+reset|knex\s+migrate:rollback|rake\s+db:drop)\b",
        re.IGNORECASE), "high"),
    ("infra-destroy", re.compile(
        r"\b(?:terraform\s+(?:destroy|apply)|pulumi\s+destroy|kubectl\s+delete|helm\s+uninstall)\b",
        re.IGNORECASE), "high"),
    ("docker-prune", re.compile(r"\bdocker\s+(?:system\s+prune|volume\s+rm)\b", re.IGNORECASE), "medium"),
    ("publish-release", re.compile(
        r"\b(?:twine\s+upload|npm\s+publish|cargo\s+publish|gh\s+release\s+create|docker\s+push)\b",
        re.IGNORECASE), "high"),
    ("remote-script-exec", re.compile(r"\bcurl\b[^|\n]*\|\s*(?:sudo\s+)?(?:ba)?sh\b", re.IGNORECASE), "high"),
    ("permission-blast", re.compile(r"\bchmod\s+-R\s+777\b"), "medium"),
    ("production-target", re.compile(r"--(?:env|environment|target)[= ]prod", re.IGNORECASE), "high"),
)

SCAN_SUFFIXES = {".py", ".sh", ".ps1", ".bat", ".js", ".ts", ".mjs", ".cjs", ".yml", ".yaml", ".toml", ".sql", ".mk"}
SCAN_SKIP_DIRS = {
    ".git", ".mes-artifacts", "mes-artifacts", "node_modules", ".venv", "venv", "__pycache__",
    "docs", "standard", "playbooks", "checklists", "locales", "tests", "test", "demo", "dist", "build",
}
DEFAULT_TTL_HOURS = 24


def _now() -> datetime:
    """Return the current UTC time."""
    return datetime.now(timezone.utc)


def _read_json(path: Path) -> dict[str, Any] | None:
    """Read a JSON object, returning None when the file is missing or invalid."""
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def read_json(path: Path) -> dict[str, Any] | None:
    """Read a JSON object from a path, returning None when it is missing or invalid."""
    return _read_json(path)


def _write_json(path: Path, data: dict[str, Any]) -> None:
    """Write a JSON object with stable formatting."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def policy(root: Path) -> dict[str, Any]:
    """Return the effective guard policy: defaults overridden by mes.config.yml."""
    cfg: dict[str, str] = {}
    cfg_path = root.resolve() / "mes.config.yml"
    if cfg_path.is_file():
        cfg = mes_validate.parse_config(cfg_path)
    mode = (cfg.get("guard_mode") or "enforce").strip().lower()
    if mode not in ("enforce", "warn", "off"):
        mode = "enforce"
    extra = [p.strip() for p in (cfg.get("guard_protected_paths") or "").split(",") if p.strip()]
    ttl_raw = (cfg.get("guard_approval_ttl_hours") or "").strip()
    ttl = int(ttl_raw) if ttl_raw.isdigit() and int(ttl_raw) > 0 else DEFAULT_TTL_HOURS
    return {
        "mode": mode,
        "protected_paths": list(PROTECTED_PATHS) + extra,
        "approval_ttl_hours": ttl,
    }


def fingerprint(text: str) -> str:
    """Return a short stable fingerprint for an action string."""
    normalized = re.sub(r"\s+", " ", text.strip().lower())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:12]


def classify_action(action: str) -> list[dict[str, str]]:
    """Return the destructive patterns an action string matches."""
    matches: list[dict[str, str]] = []
    for name, pattern, risk in DESTRUCTIVE_PATTERNS:
        found = pattern.search(action or "")
        if found:
            matches.append({"pattern": name, "risk": risk, "match": found.group(0)[:120]})
    return matches


def protected_by(root: Path, rel_path: str) -> str | None:
    """Return the protected-path pattern a relative path matches, if any."""
    rel = Path(rel_path).as_posix().lstrip("./")
    for pattern in policy(root)["protected_paths"]:
        if fnmatch.fnmatch(rel, pattern) or rel == pattern:
            return pattern
    return None


def _approvals(root: Path) -> list[dict[str, Any]]:
    """Load every approval record for a project."""
    folder = root.resolve() / APPROVALS_DIR
    if not folder.is_dir():
        return []
    records: list[dict[str, Any]] = []
    for path in sorted(folder.glob("REQ-*.json")):
        data = _read_json(path)
        if data:
            records.append(data)
    return records


def _is_live(record: dict[str, Any]) -> bool:
    """Return whether an approval is approved and has not expired."""
    if record.get("status") != "approved":
        return False
    expires = record.get("expires_at")
    if not expires:
        return True
    try:
        return datetime.fromisoformat(expires) > _now()
    except ValueError:
        return False


def find_approval(root: Path, action: str | None = None, path: str | None = None) -> dict[str, Any] | None:
    """Return a live approval covering this action fingerprint or protected path."""
    action_fp = fingerprint(action) if action else None
    rel = Path(path).as_posix().lstrip("./") if path else None
    for record in _approvals(root):
        if not _is_live(record):
            continue
        if action_fp and record.get("fingerprint") == action_fp:
            return record
        if rel and Path(str(record.get("path", ""))).as_posix().lstrip("./") == rel:
            return record
    return None


def _next_request_id(root: Path) -> str:
    """Return the next free REQ-### identifier."""
    folder = root.resolve() / APPROVALS_DIR
    existing = [int(m.group(1)) for path in folder.glob("REQ-*.json") for m in [re.match(r"REQ-(\d+)", path.stem)] if m]
    return f"REQ-{(max(existing) + 1) if existing else 1:03d}"


def request_approval(
    root: Path,
    action: str,
    reason: str = "",
    requested_by: str = "agent",
    path: str | None = None,
) -> dict[str, Any]:
    """Record a pending approval request (idempotent per action fingerprint) and return it."""
    root = root.resolve()
    action_fp = fingerprint(action)
    for record in _approvals(root):
        if record.get("status") == "pending" and record.get("fingerprint") == action_fp:
            return record
    request_id = _next_request_id(root)
    record = {
        "id": request_id,
        "action": action.strip(),
        "fingerprint": action_fp,
        "path": Path(path).as_posix() if path else "",
        "reason": reason.strip(),
        "requested_by": requested_by.strip() or "agent",
        "created_at": _now().isoformat(),
        "status": "pending",
        "decided_by": "",
        "decided_at": "",
        "note": "",
        "expires_at": "",
    }
    _write_json(root / APPROVALS_DIR / f"{request_id}.json", record)
    return record


def approve(root: Path, request_id: str, by: str, note: str = "", deny: bool = False) -> dict[str, Any]:
    """Record a human decision on an approval request."""
    if not by.strip():
        raise ValueError("An approval must name the person who granted it (--by).")
    root = root.resolve()
    path = root / APPROVALS_DIR / f"{request_id.strip().upper()}.json"
    record = _read_json(path)
    if record is None:
        raise FileNotFoundError(f"Approval request not found: {path}")
    ttl = policy(root)["approval_ttl_hours"]
    record.update({
        "status": "denied" if deny else "approved",
        "decided_by": by.strip(),
        "decided_at": _now().isoformat(),
        "note": note.strip(),
        "expires_at": "" if deny else (_now() + timedelta(hours=ttl)).isoformat(),
    })
    _write_json(path, record)
    return record


def pending_requests(root: Path) -> list[dict[str, Any]]:
    """List approval requests still waiting for a human."""
    return [r for r in _approvals(root) if r.get("status") == "pending"]


def check(root: Path, action: str = "", path: str | None = None) -> dict[str, Any]:
    """Decide whether an action or protected-path write is allowed under the guard policy."""
    root = root.resolve()
    pol = policy(root)
    if pol["mode"] == "off":
        return {"allowed": True, "mode": "off", "matches": [], "protected_path": None}
    matches = classify_action(action) if action else []
    protected = protected_by(root, path) if path else None
    if not matches and not protected:
        return {"allowed": True, "mode": pol["mode"], "matches": [], "protected_path": None}
    approval = find_approval(root, action=action or None, path=path)
    risk = "high" if any(m["risk"] == "high" for m in matches) else ("medium" if matches else "high")
    result: dict[str, Any] = {
        "allowed": bool(approval) or pol["mode"] != "enforce",
        "mode": pol["mode"],
        "risk": risk,
        "matches": matches,
        "protected_path": protected,
        "approval": approval.get("id") if approval else None,
    }
    if not approval:
        result["reason"] = (
            "destructive or protected action without a recorded human approval"
            if pol["mode"] == "enforce" else
            "destructive or protected action flagged; guard_mode=warn so it was not blocked"
        )
    return result


def guard_write(root: Path, rel_path: str, kind: str = "write", requested_by: str = "mes-agent") -> dict[str, Any]:
    """Gate an agent write to a protected path, creating an approval request when needed."""
    root = root.resolve()
    protected = protected_by(root, rel_path)
    if protected is None:
        return {"allowed": True, "path": rel_path}
    approval = find_approval(root, path=rel_path)
    if approval:
        return {"allowed": True, "path": rel_path, "approval": approval.get("id"), "protected_by": protected}
    record = request_approval(
        root,
        action=f"{kind} protected path: {rel_path}",
        reason=f"{kind} on {rel_path}",
        requested_by=requested_by,
        path=rel_path,
    )
    pol = policy(root)
    if pol["mode"] != "enforce":
        return {
            "allowed": True,
            "path": rel_path,
            "protected_by": protected,
            "request_id": record["id"],
            "warning": "guard_mode is not enforce; the write was allowed but the request is logged",
        }
    return {
        "allowed": False,
        "status": "approval_required",
        "path": rel_path,
        "protected_by": protected,
        "request_id": record["id"],
        "how_to_approve": f'mes guard approve {record["id"]} --by "<your name>"',
        "note": (
            "A protected file cannot be changed by an agent alone. "
            "The human runs the approve command, then the write can be retried."
        ),
    }


def scan(root: Path) -> dict[str, Any]:
    """Scan scripts, workflows and source files for destructive command literals."""
    root = root.resolve()
    findings: list[dict[str, Any]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SCAN_SUFFIXES:
            continue
        rel = path.relative_to(root)
        if any(part in SCAN_SKIP_DIRS for part in rel.parts):
            continue
        if path.stat().st_size > 1_000_000:
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for number, line in enumerate(lines, start=1):
            for name, pattern, risk in DESTRUCTIVE_PATTERNS:
                if pattern.search(line):
                    findings.append({
                        "file": rel.as_posix(),
                        "line": number,
                        "pattern": name,
                        "risk": risk,
                        "text": line.strip()[:160],
                    })
                    break
    return {
        "project": str(root),
        "scanned_suffixes": sorted(SCAN_SUFFIXES),
        "findings": findings,
        "note": "Review each hit and require `mes guard approve` before any of them runs against real data.",
    }


def _next_decision_id(root: Path) -> str:
    """Return the next free DEC-### identifier."""
    folder = root.resolve() / DECISIONS_DIR
    existing = [int(m.group(1)) for p in folder.glob("DEC-*.json") for m in [re.match(r"DEC-(\d+)", p.stem)] if m]
    return f"DEC-{(max(existing) + 1) if existing else 1:03d}"


def request_decision(
    root: Path,
    question: str,
    options: list[str],
    recommended: str | None = None,
    blocking: bool = True,
    context: str = "",
    requested_by: str = "agent",
) -> dict[str, Any]:
    """Record a decision that only the human can make and return it with the resolve command."""
    if not question.strip():
        raise ValueError("A decision needs a question.")
    labels = [o.strip() for o in options if o and o.strip()]
    if len(labels) < 2:
        raise ValueError("A decision needs at least two options so the human is choosing, not rubber-stamping.")
    root = root.resolve()
    decision_id = _next_decision_id(root)
    record = {
        "id": decision_id,
        "question": question.strip(),
        "context": context.strip(),
        "options": [{"id": chr(65 + i), "label": label} for i, label in enumerate(labels)],
        "recommended": (recommended or "").strip(),
        "blocking": bool(blocking),
        "requested_by": requested_by.strip() or "agent",
        "created_at": _now().isoformat(),
        "status": "pending",
        "resolved": None,
    }
    _write_json(root / DECISIONS_DIR / f"{decision_id}.json", record)
    suggested = next(
        (o["id"] for o in record["options"] if record["recommended"] and o["label"] == record["recommended"]),
        "A",
    )
    record["resolve_command"] = f'mes decision resolve {decision_id} --choice {suggested} --by "<your name>"'
    return record


def list_decisions(root: Path, status: str | None = "pending") -> list[dict[str, Any]]:
    """List decision requests, optionally filtered by status."""
    folder = root.resolve() / DECISIONS_DIR
    if not folder.is_dir():
        return []
    records: list[dict[str, Any]] = []
    for path in sorted(folder.glob("DEC-*.json")):
        data = _read_json(path)
        if data and (status is None or data.get("status") == status):
            records.append(data)
    return records


def pending_blocking(root: Path) -> list[dict[str, Any]]:
    """Return pending decisions that block progress."""
    return [d for d in list_decisions(root, "pending") if d.get("blocking")]


def resolve_decision(root: Path, decision_id: str, choice: str, by: str, rationale: str = "") -> dict[str, Any]:
    """Record the human's choice for a decision and log it in docs/DECISION_LOG.md."""
    if not by.strip():
        raise ValueError("A decision must name the person who made it (--by).")
    root = root.resolve()
    path = root / DECISIONS_DIR / f"{decision_id.strip().upper()}.json"
    record = _read_json(path)
    if record is None:
        raise FileNotFoundError(f"Decision not found: {path}")
    if record.get("status") != "pending":
        raise ValueError(f"Decision {decision_id} is already {record.get('status')}.")
    wanted = choice.strip()
    options = record.get("options") or []
    picked = next(
        (o for o in options if str(o.get("id", "")).lower() == wanted.lower() or str(o.get("label", "")) == wanted),
        None,
    )
    if picked is None:
        allowed = ", ".join(f"{o.get('id')}: {o.get('label')}" for o in options)
        raise ValueError(f"Choice '{choice}' is not one of the offered options ({allowed}).")
    record["status"] = "resolved"
    record["resolved"] = {
        "choice_id": picked.get("id"),
        "choice": picked.get("label"),
        "by": by.strip(),
        "at": _now().isoformat(),
        "rationale": rationale.strip(),
    }
    _write_json(path, record)
    log = root / DECISION_LOG
    if log.is_file():
        stamp = _now().date().isoformat()
        alternatives = ", ".join(f"{o.get('id')}: {o.get('label')}" for o in options if o.get("id") != picked.get("id"))
        row = (f"| {record['id']} | {stamp} | {record['question']} → {picked.get('id')}: {picked.get('label')} "
               f"| {rationale.strip() or '—'} | {alternatives or '—'} | {by.strip()} | — |")
        existing = log.read_text(encoding="utf-8")
        if existing.rstrip().endswith("|"):
            log.write_text(existing.rstrip() + "\n" + row + "\n", encoding="utf-8")
        else:
            bullet = (
                f"- {stamp} · {record['id']} · {record['question']} → "
                f"{picked.get('id')}: {picked.get('label')} — by {by.strip()}"
            )
            log.write_text(existing.rstrip() + "\n" + bullet + "\n", encoding="utf-8")
    return record


def git_head(root: Path) -> str | None:
    """Return the current git commit for a project, if it is a git repository."""
    if not (root.resolve() / ".git").exists():
        return None
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, timeout=30, shell=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout.strip() if proc.returncode == 0 else None
