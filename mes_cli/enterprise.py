# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT

"""Enterprise & workflow extensions: SARIF 2.1.0, deep ecosystem scanners, portfolio trends, and Git hooks."""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from mes_cli import __version__

SARIF_SCHEMA = "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json"

SEVERITY_TO_SARIF = {
    "critical": "error",
    "high": "error",
    "medium": "warning",
    "low": "note",
}


def build_sarif(audit_res: dict[str, Any], tool_version: str = __version__) -> dict[str, Any]:
    """Convert an MES audit dictionary into a valid SARIF v2.1.0 document."""
    rules_map: dict[str, dict[str, Any]] = {}
    results: list[dict[str, Any]] = []

    for f in audit_res.get("findings", []):
        rule_id = f"mes/{f.get('check', 'general')}"
        level = SEVERITY_TO_SARIF.get(f.get("severity", "medium").lower(), "warning")
        if rule_id not in rules_map:
            rules_map[rule_id] = {
                "id": rule_id,
                "name": f.get("check", "general"),
                "shortDescription": {"text": f"MES check: {f.get('check', 'general')}"},
                "defaultConfiguration": {"level": level},
            }
        uri = str(f.get("file", ".")).replace("\\", "/") or "."
        loc: dict[str, Any] = {"physicalLocation": {"artifactLocation": {"uri": uri}}}
        if isinstance(f.get("line"), int) and f["line"] >= 1:
            loc["physicalLocation"]["region"] = {"startLine": f["line"]}
        results.append({
            "ruleId": rule_id,
            "level": level,
            "message": {"text": str(f.get("message", ""))},
            "locations": [loc],
        })

    return {
        "$schema": SARIF_SCHEMA,
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "Mazin Engineering Standard (MES)",
                        "version": tool_version,
                        "informationUri": "https://github.com/mazin-mes/mazin-engineering-standard",
                        "rules": list(rules_map.values()),
                    }
                },
                "results": results,
            }
        ],
    }


def _find_tool(root: Path, name: str) -> list[str] | None:
    """Return executable argv prefix in project venv if present, else global PATH."""
    for venv_dir in (".venv", "venv"):
        candidate = (root / venv_dir / "Scripts" / f"{name}.exe") if sys.platform == "win32" else (root / venv_dir / "bin" / name)
        if candidate.is_file():
            return [str(candidate)]
    found = shutil.which(name)
    return [found] if found else None


def run_deep_scanners(root: Path, stacks: list[str]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Run available read-only ecosystem scanners across Python, JS, Rust, Go, Flutter, and .NET."""
    findings: list[dict[str, Any]] = []
    scanner_status: list[dict[str, Any]] = []

    def exec_cmd(name: str, cmd: list[str]) -> tuple[int, str, str] | None:
        try:
            proc = subprocess.run(
                cmd, cwd=root, capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=120, shell=False,
            )
            return proc.returncode, proc.stdout, proc.stderr
        except Exception as exc:
            scanner_status.append({"scanner": name, "status": "error", "detail": str(exc)})
            return None

    if "python" in stacks:
        for tool_name, cmd_args in (
            ("ruff", ["check", "--output-format", "json", "."]),
            ("bandit", ["-q", "-f", "json", "-r", ".", "-x", ".venv,venv,node_modules,dist,build,.mes-artifacts"]),
            ("mypy", ["--no-error-summary", "--show-column-numbers", "."]),
            ("pip-audit", ["-f", "json"]),
        ):
            exe = _find_tool(root, tool_name)
            if not exe:
                scanner_status.append({"scanner": tool_name, "status": "unavailable"})
                continue
            res = exec_cmd(tool_name, [*exe, *cmd_args])
            if res is None:
                continue
            rc, out, _ = res
            scanner_status.append({"scanner": tool_name, "status": "ran", "returncode": rc})
            if tool_name == "ruff":
                try:
                    for item in json.loads(out or "[]"):
                        filename = item.get("filename", ".")
                        try:
                            rel = str(Path(filename).resolve().relative_to(root.resolve())).replace("\\", "/")
                        except Exception:
                            rel = filename
                        loc = item.get("location") or {}
                        findings.append({
                            "severity": "low",
                            "check": f"ruff/{item.get('code', 'lint')}",
                            "message": item.get("message", "Ruff lint finding"),
                            "file": rel,
                            **({"line": int(loc["row"])} if isinstance(loc.get("row"), int) else {}),
                        })
                except Exception:
                    pass
            elif tool_name == "bandit":
                try:
                    for item in (json.loads(out or "{}")).get("results", []):
                        sev = str(item.get("issue_severity", "MEDIUM")).lower()
                        norm_sev = sev if sev in ("high", "medium", "low") else "medium"
                        findings.append({
                            "severity": norm_sev,
                            "check": f"bandit/{item.get('test_id', 'sec')}",
                            "message": item.get("issue_text", "Bandit security finding"),
                            "file": str(item.get("filename", ".")).replace("\\", "/"),
                            **({"line": int(item["line_number"])} if isinstance(item.get("line_number"), int) else {}),
                        })
                except Exception:
                    pass
            elif tool_name == "mypy" and rc != 0:
                for line in out.splitlines()[:25]:
                    m = re.match(r"^([^:]+):(\d+):(?:\d+:)?\s*error:\s*(.+)$", line)
                    if m:
                        findings.append({
                            "severity": "medium",
                            "check": "mypy",
                            "message": m.group(3).strip(),
                            "file": m.group(1).replace("\\", "/"),
                            "line": int(m.group(2)),
                        })
            elif tool_name == "pip-audit":
                try:
                    data = json.loads(out or "{}")
                    deps = data.get("dependencies", data) if isinstance(data, dict) else data
                    if isinstance(deps, list):
                        for pkg in deps[:25]:
                            for vuln in pkg.get("vulns") or []:
                                findings.append({
                                    "severity": "high",
                                    "check": f"pip-audit/{vuln.get('id', 'CVE')}",
                                    "message": f"Vulnerable package {pkg.get('name')}=={pkg.get('version')}",
                                    "file": "requirements.txt",
                                })
                except Exception:
                    pass

    if "javascript" in stacks and (root / "package-lock.json").is_file():
        npm_exe = _find_tool(root, "npm")
        if npm_exe:
            res = exec_cmd("npm-audit", [*npm_exe, "audit", "--json"])
            if res is not None:
                rc, out, _ = res
                scanner_status.append({"scanner": "npm-audit", "status": "ran", "returncode": rc})
                try:
                    vulns = (json.loads(out or "{}")).get("vulnerabilities") or {}
                    for pkg_name, info in list(vulns.items())[:25]:
                        sev = str(info.get("severity", "moderate")).lower()
                        norm_sev = "high" if sev in ("critical", "high") else ("medium" if sev == "moderate" else "low")
                        findings.append({
                            "severity": norm_sev,
                            "check": "npm-audit",
                            "message": f"Dependency vulnerability in {pkg_name} (severity: {sev})",
                            "file": "package-lock.json",
                        })
                except Exception:
                    pass
        else:
            scanner_status.append({"scanner": "npm-audit", "status": "unavailable"})

    if "rust" in stacks:
        cargo_exe = _find_tool(root, "cargo")
        if cargo_exe:
            res = exec_cmd("cargo-audit", [*cargo_exe, "audit", "--json"])
            if res is not None:
                rc, out, _ = res
                scanner_status.append({"scanner": "cargo-audit", "status": "ran", "returncode": rc})
                try:
                    for vuln in ((json.loads(out or "{}")).get("vulnerabilities") or {}).get("list", [])[:25]:
                        adv = vuln.get("advisory") or {}
                        findings.append({
                            "severity": "high",
                            "check": f"cargo-audit/{adv.get('id', 'RUSTSEC')}",
                            "message": adv.get("title", "Rust crate vulnerability"),
                            "file": "Cargo.lock",
                        })
                except Exception:
                    pass
        else:
            scanner_status.append({"scanner": "cargo-audit", "status": "unavailable"})

    if "go" in stacks:
        govuln = _find_tool(root, "govulncheck")
        if govuln:
            res = exec_cmd("govulncheck", [*govuln, "./..."])
            if res is not None:
                rc, out, _ = res
                scanner_status.append({"scanner": "govulncheck", "status": "ran", "returncode": rc})
                if rc != 0:
                    findings.append({"severity": "high", "check": "govulncheck", "message": (out.splitlines()[0] if out else "Go vulnerability detected"), "file": "go.mod"})
        else:
            scanner_status.append({"scanner": "govulncheck", "status": "unavailable"})

    if "flutter" in stacks or "dart" in stacks:
        fl_exe = _find_tool(root, "flutter" if "flutter" in stacks else "dart")
        if fl_exe:
            res = exec_cmd("flutter-analyze", [*fl_exe, "analyze", "--no-pub"])
            if res is not None:
                rc, out, _ = res
                scanner_status.append({"scanner": "flutter-analyze", "status": "ran", "returncode": rc})
                if rc != 0:
                    for line in out.splitlines()[:15]:
                        if "error -" in line or "warning -" in line:
                            findings.append({"severity": "medium", "check": "flutter-analyze", "message": line.strip(), "file": "pubspec.yaml"})
        else:
            scanner_status.append({"scanner": "flutter-analyze", "status": "unavailable"})

    if "dotnet" in stacks:
        dn_exe = _find_tool(root, "dotnet")
        if dn_exe:
            res = exec_cmd("dotnet-vulnerable", [*dn_exe, "list", "package", "--vulnerable", "--format", "json"])
            if res is not None:
                rc, out, _ = res
                scanner_status.append({"scanner": "dotnet-vulnerable", "status": "ran", "returncode": rc})
                try:
                    data = json.loads(out or "{}")
                    for proj in data.get("projects", []):
                        for fw in proj.get("frameworks", []):
                            for pkg in fw.get("topLevelPackages", []):
                                for vuln in pkg.get("vulnerabilities", []):
                                    findings.append({
                                        "severity": "high",
                                        "check": "dotnet-vulnerable",
                                        "message": f"{pkg.get('id')} ({vuln.get('severity', 'High')})",
                                        "file": proj.get("path", "."),
                                    })
                except Exception:
                    pass
        else:
            scanner_status.append({"scanner": "dotnet-vulnerable", "status": "unavailable"})

    return findings, scanner_status


def _parse_sarif_counts(sarif_path: Path) -> dict[str, Any]:
    if not sarif_path.is_file():
        return {"sarif_available": False, "sarif_results": 0, "sarif_errors": 0, "sarif_warnings": 0}
    try:
        doc = json.loads(sarif_path.read_text(encoding="utf-8"))
        results = [r for run in (doc.get("runs") or []) for r in (run.get("results") or [])]
        errors = sum(1 for r in results if r.get("level") == "error")
        warnings = sum(1 for r in results if r.get("level") == "warning")
        return {"sarif_available": True, "sarif_results": len(results), "sarif_errors": errors, "sarif_warnings": warnings}
    except Exception:
        return {"sarif_available": True, "sarif_results": 0, "sarif_errors": 0, "sarif_warnings": 0}


def format_portfolio_markdown(summary: dict[str, Any]) -> str:
    """Render portfolio summary as Markdown suitable for GitHub Step Summary."""
    lines = [
        "## MES Engineering Portfolio Summary",
        "",
        f"- **Repositories:** {summary['repo_count']} | **Average Score:** {summary['average_score']}/100 (trend: {summary['trend_delta']}) | **High Blockers:** {summary['total_high_blockers']}",
        "",
        "| Repository | Score | Profile / Gate | Stacks | Findings | SARIF |",
        "|---|---|---|---|---|---|",
    ]
    for x in summary.get("repositories", []):
        sarif_cell = f"{x['sarif_results']} (err:{x['sarif_errors']})" if x.get("sarif_available") else "No"
        lines.append(
            f"| `{x['name']}` | {x['score']}/100 | {x['profile']} / {x['gate']} | "
            f"{', '.join(x['stacks']) or 'Unknown'} | {x['findings_count']} (high:{x['high_blockers']}) | {sarif_cell} |"
        )
    return "\n".join(lines) + "\n"


def portfolio_scan(
    roots: list[Path],
    out_dir: Path,
    audit_fn: Callable[[Path], dict[str, Any]],
    score_fn: Callable[[dict[str, Any]], dict[str, Any]],
) -> dict[str, Any]:
    """Aggregate scores, gates, stacks, blockers, SARIF counts, and trend history across repositories."""
    repos: list[dict[str, Any]] = []
    for r in roots:
        resolved = r.expanduser().resolve()
        if not resolved.is_dir():
            continue
        res = audit_fn(resolved)
        q = score_fn(res)
        mv = res.get("mes_validation") or {}
        high_cnt = sum(1 for f in res["findings"] if f["severity"] in ("high", "critical"))
        sarif_info = _parse_sarif_counts(resolved / ".mes-artifacts" / "audit.sarif")
        repos.append({
            "name": resolved.name,
            "path": str(resolved),
            "score": q["score"],
            "findings_count": q["findings_count"],
            "high_blockers": high_cnt,
            "profile": mv.get("profile", "unconfigured"),
            "gate": mv.get("gate", "N/A"),
            "stacks": res["stack_detection"]["stacks"],
            **sarif_info,
        })

    avg_score = round(sum(x["score"] for x in repos) / len(repos), 1) if repos else 0.0
    total_blockers = sum(x["high_blockers"] for x in repos)

    out_dir.mkdir(parents=True, exist_ok=True)
    history_path = out_dir / "portfolio-history.jsonl"
    prev_avg: float | None = None
    if history_path.is_file():
        lines = [ln for ln in history_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if lines:
            try:
                prev_avg = float(json.loads(lines[-1]).get("average_score"))
            except Exception:
                prev_avg = None

    trend_delta = round(avg_score - prev_avg, 1) if prev_avg is not None else 0.0
    now_iso = datetime.now(timezone.utc).isoformat()
    with history_path.open("a", encoding="utf-8") as hf:
        hf.write(json.dumps({"timestamp": now_iso, "repo_count": len(repos), "average_score": avg_score, "total_high_blockers": total_blockers}) + "\n")

    summary = {
        "generated_at": now_iso,
        "repo_count": len(repos),
        "average_score": avg_score,
        "trend_delta": trend_delta,
        "total_high_blockers": total_blockers,
        "repositories": repos,
    }

    json_path = out_dir / "portfolio-summary.json"
    html_path = out_dir / "portfolio-dashboard.html"
    json_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    esc = lambda v: html.escape(str(v), quote=True)
    trend_badge = f"+{trend_delta}" if trend_delta > 0 else str(trend_delta)
    rows = "".join(
        f"<tr>"
        f"<td><strong>{esc(x['name'])}</strong><br><small><code>{esc(x['path'])}</code></small></td>"
        f"<td>{esc(x['score'])}/100</td>"
        f"<td>{esc(x['profile'])} / {esc(x['gate'])}</td>"
        f"<td>{esc(', '.join(x['stacks']) or 'Unknown')}</td>"
        f"<td>{esc(x['findings_count'])} (high: {esc(x['high_blockers'])})</td>"
        f"<td>{esc(str(x['sarif_results']) + ' (err:' + str(x['sarif_errors']) + ')') if x['sarif_available'] else 'No'}</td>"
        f"</tr>"
        for x in repos
    ) or "<tr><td colspan='6'>No repositories scanned.</td></tr>"

    html_text = (
        "<!doctype html>\n<html lang='en'>\n<head>\n<meta charset='utf-8'>\n"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>\n"
        f"<title>MES v{__version__} Portfolio Dashboard</title>\n"
        "<style>body{font-family:system-ui,-apple-system,sans-serif;max-width:1120px;margin:2rem auto;padding:0 1rem;background:#f9fafb;color:#111827;}"
        ".cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem;margin:1rem 0 1.5rem;}"
        ".card{background:#fff;border:1px solid #e5e7eb;border-radius:8px;padding:1rem;}"
        ".card h3{margin:0 0 .25rem;font-size:.85rem;color:#4b5563;text-transform:uppercase;}"
        ".card p{margin:0;font-size:1.35rem;font-weight:700;}"
        "table{width:100%;border-collapse:collapse;background:#fff;border:1px solid #e5e7eb;}"
        "th,td{text-align:left;padding:.75rem;border-bottom:1px solid #e5e7eb;vertical-align:top;}"
        "th{background:#f3f4f6;}</style>\n</head>\n<body>\n"
        f"<h1>MES v{__version__} Engineering Portfolio Dashboard</h1>\n"
        "<div class='cards'>\n"
        f"<div class='card'><h3>Repositories</h3><p>{esc(len(repos))}</p></div>\n"
        f"<div class='card'><h3>Average Score</h3><p>{esc(avg_score)}/100 ({esc(trend_badge)})</p></div>\n"
        f"<div class='card'><h3>High Blockers</h3><p>{esc(total_blockers)}</p></div>\n"
        "</div>\n"
        "<table><thead><tr><th>Repository</th><th>Score</th><th>Profile / Gate</th><th>Stacks</th><th>Findings</th><th>SARIF</th></tr></thead>"
        f"<tbody>{rows}</tbody></table>\n</body>\n</html>\n"
    )
    html_path.write_text(html_text, encoding="utf-8")
    return {**summary, "summary_json": str(json_path), "dashboard_html": str(html_path), "history_jsonl": str(history_path)}


def install_git_hooks(root: Path) -> dict[str, Any]:
    """Install a non-destructive pre-commit hook running secret audit and MES validation."""
    root = root.resolve()
    git_dir = root / ".git"
    if not git_dir.is_dir():
        raise SystemExit(f"Not a git repository (missing .git): {root}")
    hooks_dir = git_dir / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    hook_path = hooks_dir / "pre-commit"
    marker = "# MES_PRE_COMMIT_HOOK"

    backed_up = None
    if hook_path.exists():
        existing = hook_path.read_text(encoding="utf-8", errors="replace")
        if marker not in existing:
            backup_path = hooks_dir / "pre-commit.mes-bak"
            if not backup_path.exists():
                backup_path.write_text(existing, encoding="utf-8")
            backed_up = str(backup_path)

    hook_body = (
        "#!/usr/bin/env sh\n"
        f"{marker}\n"
        "set -e\n"
        "if command -v mes >/dev/null 2>&1; then\n"
        "  mes audit . --secrets-only >/dev/null\n"
        "  if [ -f mes.config.yml ]; then\n"
        "    mes validate --root . >/dev/null\n"
        "  fi\n"
        "elif [ -f scripts/mes_validate.py ] && [ -f mes.config.yml ]; then\n"
        "  python3 scripts/mes_validate.py --root .\n"
        "fi\n"
    )
    hook_path.write_text(hook_body, encoding="utf-8", newline="\n")
    try:
        os.chmod(hook_path, 0o755)
    except OSError:
        pass
    return {"hook_installed": str(hook_path), "backup": backed_up}
