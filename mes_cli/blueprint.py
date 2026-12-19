# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT

"""Up-front blueprint checks: architecture decisions, design tokens, and current doc sources.

These are the three artifacts an agent cannot invent for itself: which stack and data/auth/deploy
choices the project runs on, which visual system screens must follow, and where the *current*
documentation for each dependency comes from. Each check is implemented once in
``scripts/mes_validate.py`` so the CLI and the gate validator cannot disagree.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

from mes_cli import validate as mes_validate
from mes_cli.resources import resolve_mes_home

ARCH_DECISIONS = Path("docs") / "ARCHITECTURE_DECISIONS.json"
DESIGN_TOKENS = Path("docs") / "design-tokens.json"
DOC_SOURCES = Path("docs") / "doc-sources.json"
ARCH_DECISION_KEYS = ("framework", "database", "auth", "deployment")


def _findings(area: str, root: Path) -> list[dict[str, str]]:
    """Run the single area check and return its bilingual findings."""
    if area == "architecture":
        return mes_validate.check_arch_decisions(root)
    if area == "design-tokens":
        return mes_validate.check_design_tokens_scale(root)
    if area == "doc-sources":
        return mes_validate.check_doc_sources(root)
    raise ValueError(f"Unknown blueprint area: {area}")


def report(area: str, root: Path) -> dict[str, Any]:
    """Return the pass/issues report for one blueprint area."""
    findings = _findings(area, root.resolve())
    errors = [f["en"] for f in findings if f["severity"] == "error"]
    warnings = [f["en"] for f in findings if f["severity"] != "error"]
    return {
        "area": area,
        "status": "issues" if errors else "pass",
        "errors": errors,
        "warnings": warnings,
        "findings": findings,
    }


def architecture_summary(root: Path) -> list[dict[str, str]]:
    """Return one row per required architecture decision with its chosen option and approver."""
    path = root.resolve() / ARCH_DECISIONS
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []
    decisions = data.get("decisions") if isinstance(data, dict) else None
    if not isinstance(decisions, dict):
        return []
    rows: list[dict[str, str]] = []
    for key in ARCH_DECISION_KEYS:
        entry = decisions.get(key) if isinstance(decisions.get(key), dict) else {}
        rows.append({
            "decision": key,
            "choice": str(entry.get("choice", "")).strip(),
            "status": str(entry.get("status", "decided")).strip(),
            "decided_by": str(entry.get("decided_by", "")).strip(),
            "decided_at": str(entry.get("decided_at", "")).strip(),
        })
    return rows


def contrast_report(root: Path) -> list[dict[str, Any]]:
    """Return every declared colour pair with its computed WCAG contrast ratio and verdict."""
    path = root.resolve() / DESIGN_TOKENS
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []
    pairs = ((data.get("colors") or {}).get("pairs") or []) if isinstance(data, dict) else []
    rows: list[dict[str, Any]] = []
    for pair in pairs if isinstance(pairs, list) else []:
        if not isinstance(pair, dict):
            continue
        kind = str(pair.get("kind", "normal")).lower()
        minimum = 3.0 if kind in ("large", "ui") else 4.5
        ratio = mes_validate.contrast_ratio(str(pair.get("fg", "")), str(pair.get("bg", "")))
        rows.append({
            "name": str(pair.get("name", "")),
            "kind": kind,
            "ratio": round(ratio, 2) if ratio is not None else None,
            "minimum": minimum,
            "passes": bool(ratio is not None and ratio >= minimum),
        })
    return rows


def _template(name: str) -> dict[str, Any] | None:
    """Load one JSON template shipped with MES, if present."""
    path = resolve_mes_home() / "docs" / "templates" / name
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def scaffold_architecture(root: Path, project: str | None = None) -> dict[str, Any]:
    """Create docs/ARCHITECTURE_DECISIONS.json from the MES template without overwriting."""
    target = root.resolve() / ARCH_DECISIONS
    if target.is_file():
        return {"created": False, "path": str(target), "reason": "already exists"}
    data = _template("architecture-decisions.json") or {"schema": "mes-architecture-decisions/v1", "decisions": {}}
    data.setdefault("schema", "mes-architecture-decisions/v1")
    data["project"] = project or root.resolve().name
    data["updated_at"] = date.today().isoformat()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"created": True, "path": str(target), "next": "fill each decision, then run: mes arch check ."}


def scaffold_doc_sources(root: Path, project: str | None = None) -> dict[str, Any]:
    """Create docs/doc-sources.json, pre-seeded with the project's declared runtime dependencies."""
    target = root.resolve() / DOC_SOURCES
    if target.is_file():
        return {"created": False, "path": str(target), "reason": "already exists"}
    deps = mes_validate.declared_runtime_dependencies(root.resolve())
    sources = [
        {
            "name": dep,
            "version": "",
            "docs_url": "",
            "retrieved_via": "mcp",
            "checked_at": date.today().isoformat(),
        }
        for dep in deps
    ]
    data: dict[str, Any] = {
        "schema": "mes-doc-sources/v1",
        "project": project or root.resolve().name,
        "policy": "Resolve current documentation before writing a third-party API call; never rely on model memory.",
        "checked_at": date.today().isoformat(),
        "sources": sources,
    }
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {
        "created": True,
        "path": str(target),
        "seeded_dependencies": deps,
        "next": "fill version + docs_url per source, then run: mes docs check .",
    }


def scaffold_design_tokens(root: Path, project: str | None = None) -> dict[str, Any]:
    """Create docs/design-tokens.json from the MES template without overwriting."""
    target = root.resolve() / DESIGN_TOKENS
    if target.is_file():
        return {"created": False, "path": str(target), "reason": "already exists"}
    data = _template("design-tokens.json") or {"schema": "mes-design-tokens/v1"}
    data.setdefault("schema", "mes-design-tokens/v1")
    data["project"] = project or root.resolve().name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {
        "created": True,
        "path": str(target),
        "next": "set brand colours, spacing and button states, then: mes ui check .",
    }
