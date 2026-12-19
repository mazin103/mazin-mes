# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT

"""Structured task briefs: context, task, constraints and output shape before an agent starts.

A vague instruction ("make it better") leaves the agent to invent scope. A brief records what
already exists, what is wanted, what is forbidden and what the finished artifact looks like, so
the same text can be reviewed by a human and handed to any agent provider.
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Any

TASKS_DIR = Path(".mes-artifacts") / "tasks"
REQUIRED_SECTIONS = ("Context", "Task", "Constraints", "Output shape")
OPTIONAL_SECTIONS = ("Done when",)
STATUSES = ("open", "in-progress", "done", "dropped")


def tasks_dir(root: Path) -> Path:
    """Return the task-brief directory for a project."""
    return root.resolve() / TASKS_DIR


def _next_id(root: Path) -> str:
    """Return the next free TASK-### identifier."""
    existing: list[int] = []
    folder = tasks_dir(root)
    if folder.is_dir():
        for path in folder.glob("TASK-*.md"):
            match = re.match(r"TASK-(\d+)", path.stem)
            if match:
                existing.append(int(match.group(1)))
    return f"TASK-{(max(existing) + 1) if existing else 1:03d}"


def new_task(
    root: Path,
    title: str,
    task: str,
    context: str = "",
    constraints: str = "",
    output_shape: str = "",
    done_when: str = "",
    requested_by: str = "human",
    status: str = "open",
) -> dict[str, Any]:
    """Write a structured task brief and return its id, path and prompt preview."""
    if status not in STATUSES:
        raise ValueError(f"Invalid status '{status}'. Choose one of: {', '.join(STATUSES)}.")
    if not title.strip() or not task.strip():
        raise ValueError("A task brief needs a title and a non-empty Task section.")
    root = root.resolve()
    task_id = _next_id(root)
    folder = tasks_dir(root)
    folder.mkdir(parents=True, exist_ok=True)
    body = [
        f"# {task_id} — {title.strip()}",
        "",
        f"- id: {task_id}",
        f"- status: {status}",
        f"- requested_by: {requested_by.strip() or 'human'}",
        f"- created_at: {date.today().isoformat()}",
        "",
        "## Context",
        (context.strip() or "TODO: what already exists, what was tried, and the exact files or systems involved."),
        "",
        "## Task",
        task.strip(),
        "",
        "## Constraints",
        (constraints.strip() or "TODO: what is forbidden (scope, files, dependencies, data, spending)."),
        "",
        "## Output shape",
        (output_shape.strip() or "TODO: what the finished work looks like (files, commands, tests, report)."),
        "",
        "## Done when",
        (done_when.strip() or "TODO: the check that proves it is finished."),
        "",
    ]
    path = folder / f"{task_id}.md"
    path.write_text("\n".join(body), encoding="utf-8")
    return {
        "id": task_id,
        "path": str(path),
        "status": status,
        "next": f"mes task lint . && mes agent run . --task {task_id}",
    }


def parse_task(text: str) -> dict[str, Any]:
    """Parse a task brief into metadata plus its ``##`` sections."""
    meta: dict[str, str] = {}
    sections: dict[str, str] = {}
    current = ""
    for line in text.splitlines():
        heading = re.match(r"^##\s+(.+?)\s*$", line)
        if heading:
            current = heading.group(1).strip()
            sections[current] = ""
            continue
        if not current:
            bullet = re.match(r"^-\s*([a-z_]+)\s*:\s*(.*)$", line.strip())
            if bullet:
                meta[bullet.group(1)] = bullet.group(2).strip()
            continue
        sections[current] += line + "\n"
    return {
        "meta": meta,
        "sections": {k: v.strip() for k, v in sections.items()},
        "title": next((ln[2:].strip() for ln in text.splitlines() if ln.startswith("# ")), ""),
    }


def find_task(root: Path, task_id: str) -> Path:
    """Resolve a task id (``TASK-001`` or ``1``) to its brief file."""
    folder = tasks_dir(root)
    candidate = task_id.strip().upper()
    if not candidate.startswith("TASK-"):
        candidate = f"TASK-{candidate.zfill(3)}"
    path = folder / f"{candidate}.md"
    if not path.is_file():
        raise FileNotFoundError(f"Task brief not found: {path}")
    return path


def lint_tasks(root: Path) -> dict[str, Any]:
    """Check every task brief for the four required sections and leftover placeholders."""
    folder = tasks_dir(root)
    if not folder.is_dir():
        return {"checked": 0, "issues": [], "status": "pass"}
    issues: list[dict[str, str]] = []
    files = sorted(folder.glob("TASK-*.md"))
    for path in files:
        parsed = parse_task(path.read_text(encoding="utf-8", errors="replace"))
        for section in REQUIRED_SECTIONS:
            body = parsed["sections"].get(section, "").strip()
            if not body:
                issues.append({"task": path.stem, "issue": f"missing or empty section '{section}'"})
            elif body.startswith("TODO"):
                issues.append({"task": path.stem, "issue": f"section '{section}' is still a TODO placeholder"})
        if parsed["meta"].get("status") not in STATUSES:
            issues.append({"task": path.stem, "issue": f"invalid status '{parsed['meta'].get('status')}'"})
    return {"checked": len(files), "issues": issues, "status": "issues" if issues else "pass"}


def list_tasks(root: Path) -> list[dict[str, str]]:
    """List task briefs with id, title, status and path."""
    folder = tasks_dir(root)
    if not folder.is_dir():
        return []
    rows: list[dict[str, str]] = []
    for path in sorted(folder.glob("TASK-*.md")):
        parsed = parse_task(path.read_text(encoding="utf-8", errors="replace"))
        title = parsed["title"]
        prefix = f"{path.stem} — "
        rows.append({
            "id": path.stem,
            "title": title[len(prefix):] if title.startswith(prefix) else title,
            "status": parsed["meta"].get("status", ""),
            "requested_by": parsed["meta"].get("requested_by", ""),
            "path": str(path),
        })
    return rows


def render_prompt(root: Path, task_id: str) -> str:
    """Render a task brief as a labelled prompt block for an agent run."""
    path = find_task(root, task_id)
    parsed = parse_task(path.read_text(encoding="utf-8", errors="replace"))
    lines = [f"STRUCTURED TASK {path.stem} — {parsed['title']}",
             f"(requested_by: {parsed['meta'].get('requested_by', 'human')})"]
    for section in REQUIRED_SECTIONS + OPTIONAL_SECTIONS:
        body = parsed["sections"].get(section, "").strip()
        if body:
            lines.append("")
            lines.append(f"{section.upper()}:")
            lines.append(body)
    return "\n".join(lines)


def set_status(root: Path, task_id: str, status: str) -> dict[str, Any]:
    """Update the status line of a task brief."""
    if status not in STATUSES:
        raise ValueError(f"Invalid status '{status}'. Choose one of: {', '.join(STATUSES)}.")
    path = find_task(root, task_id)
    text = path.read_text(encoding="utf-8")
    updated = re.sub(r"^- status:.*$", f"- status: {status}", text, count=1, flags=re.M)
    path.write_text(updated, encoding="utf-8")
    return {"id": path.stem, "status": status, "path": str(path)}
