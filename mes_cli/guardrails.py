# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT

"""Human-in-the-loop guardrails: pending decisions and risk-tiered approval for agent actions.

Two rules the standard states in prose and this module enforces mechanically:

* A decision that belongs to the human (auth model, database engine, anything irreversible) is
  recorded as a pending ``DEC-###`` request. Gates cannot advance while a blocking request is open.
* Every guarded action is classified into one of three tiers before it runs:

  ``auto``    reversible, in scope, small blast radius - runs, and the decision is logged.
  ``notify``  notable but reversible - runs, and the human is told (review shows it as a warning).
  ``approve`` irreversible, high impact, or a governance file - blocked until a named person
              approves that exact action.

Tiering follows the risk of the individual action rather than one policy for the whole agent, so a
human is asked about the decisions that are actually theirs instead of rubber-stamping every write.
An approval is bound to the exact action (actor, tool, target, normalised parameters, timestamp,
expiry, single use) so it cannot be replayed for a different one.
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
GUARD_LOG = Path(".mes-artifacts") / "guard-log.jsonl"
DECISION_LOG = Path("docs") / "DECISION_LOG.md"

TIERS = ("auto", "notify", "approve")

# Governance files: the human owns them, so an agent needs an approval to touch them.
PROTECTED_APPROVE = (
    "mes.config.yml",
    "AGENTS.md",
    "SECURITY.md",
    "checklists/QUALITY_GATES.md",
    "docs/DECISION_LOG.md",
    "docs/ARCHITECTURE_DECISIONS.json",
    "docs/GUARDRAILS.md",
    "docs/specs/*",
    ".github/workflows/*",
    "migrations/*",
    "alembic/versions/*",
    "prisma/migrations/*",
)

# Descriptive artifacts the agent is expected to keep current: record the change, do not block it.
PROTECTED_NOTIFY = (
    "docs/doc-sources.json",
    "docs/design-tokens.json",
    "docs/openapi.json",
    "docs/handover-manifest.json",
    "docs/TRACEABILITY_MATRIX.md",
    "docs/PROJECT_STATUS.md",
)

DESTRUCTIVE_PATTERNS = (
    ("recursive-delete", re.compile(r"\brm\s+-[A-Za-z]*[rR][A-Za-z]*[fF]?\b"), "approve"),
    ("windows-recursive-delete", re.compile(r"\bRemove-Item\b[^\n]*-Recurse", re.IGNORECASE), "approve"),
    ("force-push", re.compile(r"\bgit\s+push\b[^\n]*(?:--force\b|\s-f\b)"), "approve"),
    ("hard-reset", re.compile(r"\bgit\s+reset\s+--hard\b"), "approve"),
    ("worktree-clean", re.compile(r"\bgit\s+clean\s+-[A-Za-z]*[fd]"), "approve"),
    ("branch-delete", re.compile(r"\bgit\s+branch\s+-D\b"), "notify"),
    ("sql-drop", re.compile(r"\b(?:DROP|TRUNCATE)\s+(?:TABLE|DATABASE|SCHEMA|INDEX|VIEW)\b", re.IGNORECASE), "approve"),
    ("sql-delete-all", re.compile(r"\bDELETE\s+FROM\s+[\w.\"]+\s*(?:;|$)", re.IGNORECASE | re.MULTILINE), "approve"),
    ("migration-rollback", re.compile(
        r"\b(?:alembic\s+downgrade|flyway\s+undo|prisma\s+migrate\s+reset|knex\s+migrate:rollback|rake\s+db:drop)\b",
        re.IGNORECASE), "approve"),
    ("infra-destroy", re.compile(
        r"\b(?:terraform\s+(?:destroy|apply)|pulumi\s+destroy|kubectl\s+delete|helm\s+uninstall)\b",
        re.IGNORECASE), "approve"),
    ("docker-prune", re.compile(r"\bdocker\s+(?:system\s+prune|volume\s+rm)\b", re.IGNORECASE), "notify"),
    ("publish-release", re.compile(
        r"\b(?:twine\s+upload|npm\s+publish|cargo\s+publish|gh\s+release\s+create|docker\s+push)\b",
        re.IGNORECASE), "approve"),
    ("remote-script-exec", re.compile(r"\bcurl\b[^|\n]*\|\s*(?:sudo\s+)?(?:ba)?sh\b", re.IGNORECASE), "approve"),
    ("permission-blast", re.compile(r"\bchmod\s+-R\s+777\b"), "notify"),
    ("production-target", re.compile(r"--(?:env|environment|target)[= ]prod", re.IGNORECASE), "approve"),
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


def _rel_posix(path: str | Path, root: Path | None = None) -> str:
    """Normalise a path to a root-relative POSIX string without eating a leading dot in a name.

    ``str.lstrip("./")`` strips every leading ``.`` and ``/`` character, so ``.github/workflows/ci.yml``
    collapsed to ``github/workflows/ci.yml`` and never matched its protected pattern. Strip only
    complete ``./`` segments, so a dot-prefixed directory name survives.
    """
    candidate = Path(path)
    if root is not None and candidate.is_absolute():
        try:
            candidate = candidate.resolve().relative_to(root.resolve())
        except (OSError, ValueError):
            pass
    posix = candidate.as_posix()
    while posix.startswith("./"):
        posix = posix[2:]
    return posix.lstrip("/")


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


def _log_decision(root: Path, entry: dict[str, Any]) -> None:
    """Append one guard decision to the audit log (actor, tier, target, outcome, timestamp)."""
    root = root.resolve()
    path = root / GUARD_LOG
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {"at": _now().isoformat(), **entry}
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def policy(root: Path) -> dict[str, Any]:
    """Return the effective guard policy: defaults overridden by mes.config.yml."""
    cfg: dict[str, str] = {}
    cfg_path = root.resolve() / "mes.config.yml"
    if cfg_path.is_file():
        cfg = mes_validate.parse_config(cfg_path)
    mode = (cfg.get("guard_mode") or "enforce").strip().lower()
    if mode not in ("enforce", "warn", "off"):
        mode = "enforce"
    approve_extra = [p.strip() for p in (cfg.get("guard_protected_paths") or "").split(",") if p.strip()]
    notify_extra = [p.strip() for p in (cfg.get("guard_notify_paths") or "").split(",") if p.strip()]
    ttl_raw = (cfg.get("guard_approval_ttl_hours") or "").strip()
    ttl = int(ttl_raw) if ttl_raw.isdigit() and int(ttl_raw) > 0 else DEFAULT_TTL_HOURS
    return {
        "mode": mode,
        "approve_paths": list(PROTECTED_APPROVE) + approve_extra,
        "notify_paths": list(PROTECTED_NOTIFY) + notify_extra,
        "approval_ttl_hours": ttl,
    }


def fingerprint(text: str) -> str:
    """Return a short stable fingerprint for an action string."""
    normalized = re.sub(r"\s+", " ", text.strip().lower())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:12]


def classify_action(action: str) -> list[dict[str, str]]:
    """Return the destructive patterns an action string matches, with the tier each one needs."""
    matches: list[dict[str, str]] = []
    for name, pattern, tier in DESTRUCTIVE_PATTERNS:
        found = pattern.search(action or "")
        if found:
            matches.append({"pattern": name, "tier": tier, "match": found.group(0)[:120]})
    return matches


def tier_for_action(action: str) -> str:
    """Return the tier an action string needs (approve wins over notify, auto when nothing matches)."""
    matches = classify_action(action)
    if any(m["tier"] == "approve" for m in matches):
        return "approve"
    if matches:
        return "notify"
    return "auto"


def protected_by(root: Path, rel_path: str) -> dict[str, str] | None:
    """Return the protected-path pattern a relative path matches and the tier it needs."""
    rel = _rel_posix(rel_path, root)
    pol = policy(root)
    for pattern in pol["approve_paths"]:
        if fnmatch.fnmatch(rel, pattern) or rel == pattern:
            return {"pattern": pattern, "tier": "approve"}
    for pattern in pol["notify_paths"]:
        if fnmatch.fnmatch(rel, pattern) or rel == pattern:
            return {"pattern": pattern, "tier": "notify"}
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
    """Return whether an approval is approved, unexpired and not used up."""
    if record.get("status") != "approved":
        return False
    if int(record.get("uses", 0)) >= int(record.get("max_uses", 1)):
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
    rel = _rel_posix(path, root) if path else None
    for record in _approvals(root):
        if not _is_live(record):
            continue
        if action_fp and record.get("fingerprint") == action_fp:
            return record
        record_path = str(record.get("path", "")).strip()
        if rel and record_path and _rel_posix(record_path, root) == rel:
            return record
    return None


def _consume(root: Path, record: dict[str, Any]) -> None:
    """Count one use of an approval so a single-use authorisation cannot be replayed."""
    record["uses"] = int(record.get("uses", 0)) + 1
    record["last_used_at"] = _now().isoformat()
    _write_json(root.resolve() / APPROVALS_DIR / f"{record['id']}.json", record)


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
    tier: str | None = None,
    max_uses: int = 1,
) -> dict[str, Any]:
    """Record a pending approval request (idempotent per action fingerprint) and return it."""
    root = root.resolve()
    action_fp = fingerprint(action)
    for record in _approvals(root):
        if record.get("status") == "pending" and record.get("fingerprint") == action_fp:
            return record
    resolved_tier = tier or tier_for_action(action)
    if resolved_tier not in TIERS or resolved_tier == "auto":
        resolved_tier = "approve"
    request_id = _next_request_id(root)
    record = {
        "id": request_id,
        "tier": resolved_tier,
        "action": action.strip(),
        "fingerprint": action_fp,
        "params_sha256": hashlib.sha256(action.strip().encode("utf-8")).hexdigest()[:16],
        "tool": "mes-guard",
        "path": _rel_posix(path, root) if path else "",
        "reason": reason.strip(),
        "requested_by": requested_by.strip() or "agent",
        "created_at": _now().isoformat(),
        "status": "pending",
        "decided_by": "",
        "decided_at": "",
        "note": "",
        "expires_at": "",
        "uses": 0,
        "max_uses": max(1, int(max_uses)),
    }
    _write_json(root / APPROVALS_DIR / f"{request_id}.json", record)
    _log_decision(root, {"tier": resolved_tier, "target": record["path"] or record["action"],
                         "decision": "requested", "request_id": request_id, "actor": record["requested_by"]})
    return record


def approve(
    root: Path,
    request_id: str,
    by: str,
    note: str = "",
    deny: bool = False,
    max_uses: int | None = None,
) -> dict[str, Any]:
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
        "uses": 0,
        "max_uses": max(1, int(max_uses if max_uses is not None else record.get("max_uses", 1))),
    })
    _write_json(path, record)
    _log_decision(root, {"tier": record.get("tier", "approve"), "target": record.get("path") or record.get("action"),
                         "decision": "denied" if deny else "approved", "request_id": record["id"],
                         "actor": by.strip()})
    return record


def pending_requests(root: Path) -> list[dict[str, Any]]:
    """List approval requests still waiting for a human."""
    return [r for r in _approvals(root) if r.get("status") == "pending"]


def check(root: Path, action: str = "", path: str | None = None, actor: str = "cli") -> dict[str, Any]:
    """Decide whether an action or protected-path write is allowed under the guard policy."""
    root = root.resolve()
    pol = policy(root)
    matches = classify_action(action) if action else []
    protected = protected_by(root, path) if path else None
    tiers = [m["tier"] for m in matches] + ([protected["tier"]] if protected else [])
    tier = "approve" if "approve" in tiers else ("notify" if tiers else "auto")
    if pol["mode"] == "off":
        return {"allowed": True, "mode": "off", "tier": "auto", "matches": [], "protected_path": None}
    if tier == "auto":
        return {"allowed": True, "mode": pol["mode"], "tier": "auto", "matches": [], "protected_path": None}

    approval = find_approval(root, action=action or None, path=path)
    result: dict[str, Any] = {
        "allowed": True,
        "mode": pol["mode"],
        "tier": tier,
        "matches": matches,
        "protected_path": protected["pattern"] if protected else None,
        "approval": approval.get("id") if approval else None,
    }
    consumed = False
    if approval:
        # A passing check spends the approval it relied on. Approvals are single use by default, so
        # without this a second identical check stayed allowed forever and the use counter never moved.
        if tier == "approve" and pol["mode"] == "enforce":
            _consume(root, approval)
            consumed = True
        result["remaining_uses"] = max(0, int(approval.get("max_uses", 1)) - int(approval.get("uses", 0)))
        result["notice"] = (
            f"covered by approval {approval['id']}; this use is spent"
            if consumed else f"covered by approval {approval['id']}"
        )
    elif tier == "notify":
        result["notice"] = "notify tier: allowed, and the change is recorded for the human"
    elif pol["mode"] == "enforce":
        result["allowed"] = False
        result["reason"] = "approve tier without a recorded human approval"
    else:
        result["notice"] = "guard_mode is not enforce: the action is allowed but recorded"
    _log_decision(root, {"tier": tier, "target": _rel_posix(path, root) if path else action.strip(),
                         "decision": "allowed" if result["allowed"] else "blocked", "actor": actor,
                         "approval": result.get("approval"), **({"consumed": True} if consumed else {})})
    return result


def guard_write(root: Path, rel_path: str, kind: str = "write", requested_by: str = "mes-agent") -> dict[str, Any]:
    """Gate an agent write to a protected path, creating an approval request when needed."""
    root = root.resolve()
    rel_path = _rel_posix(rel_path, root)
    protected = protected_by(root, rel_path)
    if protected is None:
        return {"allowed": True, "path": rel_path, "tier": "auto"}
    approval = find_approval(root, path=rel_path)
    if approval:
        _consume(root, approval)
        _log_decision(root, {"tier": protected["tier"], "target": rel_path, "decision": "allowed",
                             "actor": requested_by, "approval": approval["id"]})
        return {"allowed": True, "path": rel_path, "tier": protected["tier"], "approval": approval["id"],
                "protected_by": protected["pattern"]}
    if protected["tier"] == "notify":
        _log_decision(root, {"tier": "notify", "target": rel_path, "decision": "allowed", "actor": requested_by})
        return {
            "allowed": True,
            "path": rel_path,
            "tier": "notify",
            "protected_by": protected["pattern"],
            "notice": (
                "notify tier: the write is recorded in .mes-artifacts/guard-log.jsonl "
                "and shows up in `mes review`"
            ),
        }
    record = request_approval(
        root,
        action=f"{kind} protected path: {rel_path}",
        reason=f"{kind} on {rel_path}",
        requested_by=requested_by,
        path=rel_path,
        tier="approve",
    )
    pol = policy(root)
    if pol["mode"] != "enforce":
        return {
            "allowed": True,
            "path": rel_path,
            "tier": "approve",
            "protected_by": protected["pattern"],
            "request_id": record["id"],
            "warning": "guard_mode is not enforce; the write was allowed but the request is recorded",
        }
    return {
        "allowed": False,
        "status": "approval_required",
        "path": rel_path,
        "tier": "approve",
        "protected_by": protected["pattern"],
        "request_id": record["id"],
        "how_to_approve": f'mes guard approve {record["id"]} --by "<your name>"',
        "note": (
            "A governance file cannot be changed by an agent alone. The human runs the approve command, "
            "then the write can be retried once."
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
            for name, pattern, tier in DESTRUCTIVE_PATTERNS:
                if pattern.search(line):
                    findings.append({
                        "file": rel.as_posix(),
                        "line": number,
                        "pattern": name,
                        "tier": tier,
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
