#!/usr/bin/env python3
# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT
"""MES v3.7.0 — Unified Mazin Engineering Standard & Workbench CLI."""
from __future__ import annotations

import argparse
import html
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mes_cli import (
    __version__,
    blueprint,
    enterprise,
    errors_ops,
    guardrails,
    minimal_init,
    spec_ops,
    tasks,
    v35_ops,
    validate as mes_validate,
)
from mes_cli.resources import configure_utf8, resolve_mes_home

IGNORE = {
    ".git", ".mes-venv", ".mes-artifacts", "mes-artifacts", ".venv", "venv",
    "node_modules", "__pycache__", "dist", "build", ".next", ".dart_tool",
    "vendor", "target",
}

INIT_EXCLUDED_EXACT = {
    "LICENSE",
    "LICENSE_NOTE.md",
    "README.ar.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "MES_V1_ANALYSIS.md",
    "docs/MES_V1_ANALYSIS.md",
    "docs/MES_V3_ARCHITECTURE.md",
    "docs/MES_V3_2_SPEC.md",
    "docs/MES_V3_3_SPEC.md",
    "docs/SRS.md",
    "docs/ARCHITECTURE.md",
    "docs/DISCOVERY.md",
    "docs/business-model.json",
    "docs/contracts-index.json",
    "docs/STRUCTURE_MAP.md",
    "docs/SYSTEM_GUIDE.md",
    "docs/GLOSSARY.md",
    "docs/handover-manifest.json",
    "docs/COMMERCIAL_HANDOVER.md",
    "docs/USER_GUIDE.md",
    "docs/SPEC_ARCHIVE.md",
    "docs/MES_TEST_RESULTS.md",
    # MES's own decided state, not a starter: a new project records its own decisions.
    "docs/ARCHITECTURE_DECISIONS.json",
    "docs/doc-sources.json",
    "test-plan.json",
    "pyproject.toml",
    "requirements-dev.txt",
    "install.bat",
    "install.ps1",
    "install.sh",
    ".gitignore",
}

INIT_EXCLUDED_DIRS = {
    ".git", "__pycache__", ".mes-artifacts", "mes-artifacts", ".mes-venv",
    "tests", "mes_cli", "antigravity-plugin", "cli-wrappers", "locales", "skills", "starter",
    # The try-it sandbox (demo/) and its devcontainer carry a deliberate broken link for the
    # walkthrough, so they must never be copied into a real project.
    "demo", ".devcontainer",
}

PROFILES = ("minimal", "lite", "standard", "critical")
MODES = ("new", "existing", "feature", "bugfix", "refactor", "audit")
LANGS = ("ar", "en", "bilingual")

STACKS = {
    "python": {"files": ["pyproject.toml", "requirements.txt", "Pipfile", "poetry.lock", "uv.lock", "setup.py"], "tools": ["python", "pip"]},
    "javascript": {"files": ["package.json"], "tools": ["node"]},
    "typescript": {"files": ["tsconfig.json"], "tools": ["node"]},
    "flutter": {"files": ["pubspec.yaml"], "tools": ["flutter"]},
    "dart": {"files": ["pubspec.yaml"], "tools": ["dart"]},
    "php": {"files": ["composer.json"], "tools": ["php", "composer"]},
    "ruby": {"files": ["Gemfile"], "tools": ["ruby", "bundle"]},
    "rust": {"files": ["Cargo.toml"], "tools": ["rustc", "cargo"]},
    "go": {"files": ["go.mod"], "tools": ["go"]},
    "dotnet": {"files": ["*.csproj", "*.sln", "*.fsproj"], "tools": ["dotnet"]},
    "java-maven": {"files": ["pom.xml"], "tools": ["java", "mvn"]},
    "java-gradle": {"files": ["build.gradle", "build.gradle.kts", "gradlew", "gradlew.bat"], "tools": ["java", "gradle"]},
    "docker": {"files": ["Dockerfile", "compose.yaml", "docker-compose.yml", "compose.yml"], "tools": ["docker"]},
}

SECRET_PATTERNS = [
    ("hardcoded-credential", re.compile(r"(?i)(api[_-]?key|secret|password|passwd|token|auth[_-]?token)\s*[:=]\s*[\"'][^\"'\r\n]{8,}[\"']")),
    ("private-key-material", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("known-token-prefix", re.compile(r"\b(?:AIza[0-9A-Za-z\-_]{35}|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{36}|AKIA[0-9A-Z]{16})\b")),
]

SENSITIVE_FILENAMES = {".env", ".env.local", ".env.production", ".env.staging", "id_rsa", "id_ed25519"}
SENSITIVE_SUFFIXES = (".pem", ".key", ".p12", ".pfx", ".kdbx")


def files_under(root: Path):
    """Yield regular files under root excluding ignored build/cache/venv directories."""
    for p in root.rglob("*"):
        if any(part in IGNORE for part in p.parts):
            continue
        if p.is_file():
            yield p


def detect(root: Path) -> dict[str, Any]:
    """Detect language stacks, JS framework hints, manifests, and mes.config.yml."""
    if not root.exists() or not root.is_dir():
        raise SystemExit(f"Project directory not found: {root}")
    names = {p.name for p in files_under(root)}
    stacks: list[str] = []
    for stack, spec in STACKS.items():
        if any((n in names if "*" not in n else any(Path(x).match(n) for x in names)) for n in spec["files"]):
            stacks.append(stack)
    hints: list[str] = []
    pkg = root / "package.json"
    if pkg.exists():
        try:
            data = json.loads(pkg.read_text(encoding="utf-8"))
            deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
            for lib, label in [
                ("next", "Next.js"), ("react", "React"), ("vue", "Vue"),
                ("svelte", "Svelte"), ("@angular/core", "Angular"),
                ("express", "Express"), ("vite", "Vite"),
            ]:
                if lib in deps:
                    hints.append(label)
        except Exception:
            pass
    if "flutter" in stacks:
        stacks = [s for s in stacks if s != "dart"]
    if "typescript" in stacks and "javascript" not in stacks:
        stacks.insert(0, "javascript")

    mes_cfg = None
    cfg_path = root / "mes.config.yml"
    if cfg_path.is_file():
        mes_cfg = mes_validate.parse_config(cfg_path)

    all_exact_manifests = {x for v in STACKS.values() for x in v["files"] if "*" not in x}
    manifests = sorted(n for n in names if n in all_exact_manifests or n.endswith((".csproj", ".sln", ".fsproj")))
    return {
        "project": str(root.resolve()),
        "stacks": stacks,
        "framework_hints": hints,
        "manifests": manifests,
        "mes_config": mes_cfg,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


def tool_status(stacks: list[str]) -> list[dict[str, Any]]:
    """Check local availability of expected toolchain executables for detected stacks."""
    wanted: list[str] = []
    for stack in stacks:
        for tool in STACKS.get(stack, {}).get("tools", []):
            if tool not in wanted:
                wanted.append(tool)
    return [{"tool": t, "available": bool(shutil.which(t)), "path": shutil.which(t)} for t in wanted]


def _yarn_modern(root: Path) -> bool:
    return (root / ".yarnrc.yml").exists()


def prepare(root: Path, install: bool) -> dict[str, Any]:
    """Build lockfile-aware dependency plan and execute installs only when install=True."""
    info = detect(root)
    stacks = info["stacks"]
    commands: list[dict[str, Any]] = []

    def add(label: str, argv: list[str], cwd: Path = root, note: str = "") -> None:
        commands.append({"label": label, "command": argv, "cwd": str(cwd), "note": note})

    if "python" in stacks:
        if (root / "uv.lock").exists() and shutil.which("uv"):
            add("Python dependencies", ["uv", "sync"], note="Uses existing uv lockfile")
        elif (root / "poetry.lock").exists() and shutil.which("poetry"):
            add("Python dependencies", ["poetry", "install"], note="Uses existing Poetry lockfile")
        elif (root / "Pipfile.lock").exists() and shutil.which("pipenv"):
            add("Python dependencies", ["pipenv", "sync"], note="Uses existing Pipenv lockfile")
        elif (root / "requirements.txt").exists():
            vpy = (root / ".venv" / "Scripts" / "python.exe") if sys.platform == "win32" else (root / ".venv" / "bin" / "python")
            add("Create project virtual environment", [sys.executable, "-m", "venv", ".venv"])
            add("Python dependencies", [str(vpy), "-m", "pip", "install", "-r", "requirements.txt"], note="Installs only into the project .venv")
        elif (root / "pyproject.toml").exists() and shutil.which("uv"):
            add("Python project dependencies", ["uv", "sync"], note="Uses pyproject.toml and uv")
        else:
            info.setdefault("notes", []).append("Python manifest detected; no unambiguous lockfile/install command selected.")

    if "javascript" in stacks:
        if (root / "pnpm-lock.yaml").exists() and shutil.which("pnpm"):
            add("Node dependencies", ["pnpm", "install", "--frozen-lockfile", "--ignore-scripts"])
        elif (root / "yarn.lock").exists() and shutil.which("yarn"):
            argv = ["yarn", "install", "--immutable", "--mode=skip-builds"] if _yarn_modern(root) else ["yarn", "install", "--frozen-lockfile", "--ignore-scripts"]
            add("Node dependencies", argv)
        elif ((root / "bun.lockb").exists() or (root / "bun.lock").exists()) and shutil.which("bun"):
            add("Node dependencies", ["bun", "install", "--frozen-lockfile", "--ignore-scripts"])
        elif (root / "package-lock.json").exists() and shutil.which("npm"):
            add("Node dependencies", ["npm", "ci", "--ignore-scripts"])
        elif (root / "package.json").exists():
            info.setdefault("notes", []).append("package.json found without a lockfile; create and review a lockfile before automated installation.")

    if "flutter" in stacks:
        add("Flutter dependencies", ["flutter", "pub", "get"])
    elif "dart" in stacks:
        add("Dart dependencies", ["dart", "pub", "get"])

    if "php" in stacks and (root / "composer.lock").exists():
        add("PHP dependencies", ["composer", "install", "--no-interaction", "--no-scripts", "--no-plugins"], note="Scripts and plugins disabled for safer first pass")
    if "ruby" in stacks and (root / "Gemfile.lock").exists():
        add("Ruby dependencies", ["bundle", "check"], note="Read-only check; run bundle install manually if needed")
    if "rust" in stacks:
        add("Rust dependency fetch", ["cargo", "fetch"])
    if "go" in stacks:
        add("Go dependency download", ["go", "mod", "download"])
    if "dotnet" in stacks:
        sln = next((p for p in root.glob("*.sln")), None)
        proj = sln or next(iter(root.glob("*.csproj")), None)
        if proj:
            add(".NET restore", ["dotnet", "restore", str(proj)])
    if "java-maven" in stacks and shutil.which("mvn"):
        add("Maven dependency resolution", ["mvn", "-B", "-DskipTests", "dependency:go-offline"])
    if "java-gradle" in stacks:
        wrapper = (root / "gradlew.bat") if (sys.platform == "win32" and (root / "gradlew.bat").exists()) else (root / "gradlew")
        if wrapper.exists():
            add("Gradle dependency resolution", [str(wrapper), "dependencies"])
        elif shutil.which("gradle"):
            add("Gradle dependency resolution", ["gradle", "dependencies"])
    if "docker" in stacks and shutil.which("docker"):
        compose = next((n for n in ["compose.yaml", "compose.yml", "docker-compose.yml"] if (root / n).exists()), None)
        if compose:
            add("Docker Compose configuration check", ["docker", "compose", "-f", compose, "config", "--quiet"], note="Validates config; does not start containers")

    statuses = tool_status(stacks)
    missing = [x["tool"] for x in statuses if not x["available"]]
    results: list[dict[str, Any]] = []
    if install:
        for item in commands:
            exe = item["command"][0]
            if not (Path(exe).is_absolute() and Path(exe).exists()) and not shutil.which(exe):
                results.append({**item, "status": "skipped", "reason": f"Required executable not found: {exe}"})
                continue
            try:
                proc = subprocess.run(item["command"], cwd=item["cwd"], text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=1800)
                results.append({
                    **item,
                    "status": "passed" if proc.returncode == 0 else "failed",
                    "returncode": proc.returncode,
                    "stdout": proc.stdout[-3000:],
                    "stderr": proc.stderr[-3000:],
                })
            except subprocess.TimeoutExpired:
                results.append({**item, "status": "timeout", "reason": "Command exceeded 30-minute limit"})
    else:
        results = [{**x, "status": "planned"} for x in commands]

    return {
        "detection": info,
        "tools": statuses,
        "missing_tools": missing,
        "install_requested": install,
        "tasks": results,
        "safety": "No install command runs unless --install is supplied. No global/system package installation is performed.",
    }


def _should_skip_init(rel_posix: str, parts: tuple[str, ...]) -> bool:
    if any(p in INIT_EXCLUDED_DIRS for p in parts) or rel_posix.endswith(".pyc"):
        return True
    if rel_posix in INIT_EXCLUDED_EXACT or rel_posix.startswith(("docs/examples/", "docs/assets/", "docs/specs/")):
        return True
    return False


def _starter_readme(project_label: str, lang: str) -> str:
    if lang == "en":
        return (
            f"# {project_label}\n\n"
            f"Project initialized with **Mazin Engineering Standard (MES) v{__version__}**.\n\n"
            "## Quick Start\n"
            "- Configure `project_name` and `profile` in [`mes.config.yml`](mes.config.yml).\n"
            "- Fill out [`docs/PROJECT_BRIEF.md`](docs/PROJECT_BRIEF.md) before advancing `G1`.\n"
            "- Follow agent rules in [`AGENTS.md`](AGENTS.md) and quality gates in [`checklists/QUALITY_GATES.md`](checklists/QUALITY_GATES.md).\n"
            "- Validate anytime with `mes validate --root . --strict`.\n"
        )
    return (
        f"# {project_label}\n\n"
        f"مشروع مُهيَّأ وفق **Mazin Engineering Standard (MES) v{__version__}**.\n\n"
        "## البدء السريع\n"
        "- راجع إعدادات المشروع في [`mes.config.yml`](mes.config.yml) وحدّد `project_name`.\n"
        "- املأ موجز المشروع في [`docs/PROJECT_BRIEF.md`](docs/PROJECT_BRIEF.md).\n"
        "- اتبع تعليمات الوكيل في [`AGENTS.md`](AGENTS.md) وبوابات الجودة في [`checklists/QUALITY_GATES.md`](checklists/QUALITY_GATES.md).\n"
        "- للتحقق من المشروع: `mes validate --root . --strict`.\n"
    )


def init_project(
    target: Path,
    name: str | None = None,
    profile: str = "standard",
    mode: str = "new",
    lang: str = "ar",
    src: Path | None = None,
    minimal: bool = False,
) -> dict[str, Any]:
    """Scaffold MES non-destructively into target using Arabic starter or English locale."""
    if minimal:
        profile = minimal_init.PROFILE
    if profile not in PROFILES:
        raise SystemExit(f"Invalid profile: {profile}")
    if mode not in MODES:
        raise SystemExit(f"Invalid mode: {mode}")
    if lang not in LANGS:
        raise SystemExit(f"Invalid language: {lang}")
    if profile == minimal_init.PROFILE:
        return minimal_init.init_minimal(target, name=name, mode=mode, lang=lang)

    src_resolved = (src or resolve_mes_home()).resolve()
    target_resolved = target.expanduser().resolve()
    if target_resolved == src_resolved:
        raise SystemExit("Source and target directories cannot be identical.")

    target_resolved.mkdir(parents=True, exist_ok=True)
    readme_existed = (target_resolved / "README.md").exists()
    cfg_existed = (target_resolved / "mes.config.yml").exists()
    copied = 0
    skipped = 0

    en_locale_dir = src_resolved / "locales" / "en"
    use_en_locale = lang == "en" and en_locale_dir.is_dir()

    for item in sorted(src_resolved.rglob("*")):
        if not item.is_file():
            continue
        rel = item.relative_to(src_resolved)
        rel_posix = rel.as_posix()
        if _should_skip_init(rel_posix, rel.parts):
            continue
        if rel_posix == "README.md" and not readme_existed:
            continue

        # Prefer English localized docs when --lang en; otherwise clean starter skeleton when present
        src_file = item
        starter_candidate = src_resolved / "starter" / rel
        if use_en_locale:
            localized = en_locale_dir / rel
            if localized.is_file():
                src_file = localized
        elif starter_candidate.is_file():
            src_file = starter_candidate

        dest = target_resolved / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            skipped += 1
        else:
            shutil.copy2(src_file, dest)
            copied += 1

    # Also copy any English-only files present in locales/en that might not be matched above
    if use_en_locale:
        for item in sorted(en_locale_dir.rglob("*")):
            if not item.is_file():
                continue
            rel = item.relative_to(en_locale_dir)
            dest = target_resolved / rel
            if not dest.exists():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(item, dest)
                copied += 1

    project_label = name or target_resolved.name
    if not readme_existed:
        (target_resolved / "README.md").write_text(_starter_readme(project_label, lang), encoding="utf-8")
        copied += 1

    cfg_path = target_resolved / "mes.config.yml"
    if cfg_path.is_file() and not cfg_existed:
        text = cfg_path.read_text(encoding="utf-8")
        text = re.sub(r"^profile:\s*.*$", f"profile: {profile}", text, flags=re.M)
        text = re.sub(r"^project_mode:\s*.*$", f"project_mode: {mode}", text, flags=re.M)
        text = re.sub(r"^primary_language:\s*.*$", f"primary_language: {lang}", text, flags=re.M)
        if name:
            text = re.sub(r"^project_name:\s*.*$", f"project_name: {name}", text, flags=re.M)
        cfg_path.write_text(text, encoding="utf-8")

    return {"target": str(target_resolved), "copied": copied, "skipped": skipped, "profile": profile, "mode": mode, "lang": lang}


HIGH_ENTROPY_TOKEN_RE = re.compile(r"""["']([A-Za-z0-9_+/=-]{24,})["']""")


def _shannon_entropy(s: str) -> float:
    if not s:
        return 0.0
    freq: dict[str, int] = {}
    for ch in s:
        freq[ch] = freq.get(ch, 0) + 1
    n = len(s)
    return -sum((c / n) * math.log2(c / n) for c in freq.values())


def _is_ignored_line(lines: list[str], idx0: int) -> bool:
    if "mes:ignore" in lines[idx0]:
        return True
    if idx0 > 0 and "mes:ignore" in lines[idx0 - 1]:
        return True
    return False


def _scan_text_secrets(content: str, rel_posix: str) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    lines = content.splitlines()
    for idx, line in enumerate(lines):
        if _is_ignored_line(lines, idx):
            continue
        matched = False
        for check_name, pat in SECRET_PATTERNS:
            if pat.search(line):
                found.append({
                    "severity": "high",
                    "check": check_name,
                    "message": "Possible hard-coded credential or private key; verify manually",
                    "file": rel_posix,
                    "line": idx + 1,
                })
                matched = True
                break
        if matched:
            continue
        for m in HIGH_ENTROPY_TOKEN_RE.finditer(line):
            tok = m.group(1)
            if "/" in tok or " " in tok or tok.startswith("http"):
                continue
            has_digit = any(c.isdigit() for c in tok)
            has_upper = any(c.isupper() for c in tok)
            has_lower = any(c.islower() for c in tok)
            if has_digit and has_upper and has_lower and _shannon_entropy(tok) >= 4.5:
                found.append({
                    "severity": "high",
                    "check": "high-entropy-secret",
                    "message": "High-entropy token literal detected; use env/secrets manager or '# mes:ignore' if non-secret",
                    "file": rel_posix,
                    "line": idx + 1,
                })
                break
    return found


def _scan_git_history(root: Path, max_commits: int | None = 50) -> list[dict[str, Any]]:
    git_exe = shutil.which("git")
    if not git_exe or not (root / ".git").is_dir():
        return []
    argv = [git_exe, "log", "-p", "--no-color", "--diff-filter=AM"]
    if max_commits is not None:
        argv.insert(3, f"-n{max_commits}")
    proc = subprocess.run(
        argv,
        cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120, shell=False,
    )
    if proc.returncode != 0:
        return []
    findings: list[dict[str, Any]] = []
    commit = "HEAD"
    cur_file = "."
    for line in proc.stdout.splitlines():
        if line.startswith("commit "):
            commit = line.split()[1][:10]
        elif line.startswith("+++ b/"):
            cur_file = line[6:]
        elif line.startswith("+") and not line.startswith("+++") and "mes:ignore" not in line:
            added = line[1:]
            for check_name, pat in SECRET_PATTERNS:
                if pat.search(added):
                    findings.append({
                        "severity": "high",
                        "check": f"git-history/{check_name}",
                        "message": f"Secret pattern found in git history at commit {commit}",
                        "file": cur_file,
                    })
                    break
    return findings


def audit(root: Path, deep: bool = False, secrets_only: bool = False, git_history: bool = False, all_commits: bool = False) -> dict[str, Any]:
    """Run MES compliance validation, secret scanning, and optional deep ecosystem scanners."""
    findings: list[dict[str, Any]] = []
    if not root.exists() or not root.is_dir():
        raise SystemExit(f"Project directory not found: {root}")
    fs = list(files_under(root))
    rels = {p.relative_to(root).as_posix() for p in fs}
    det = detect(root)

    has_mes_cfg = (root / "mes.config.yml").is_file()
    mes_validation: dict[str, Any] | None = None
    if not secrets_only:
        if has_mes_cfg:
            code, rep, profile, gate_label = mes_validate.validate_project(root, strict=False, template=False)
            g_summary = []
            try:
                g_summary = spec_ops.gate_status(root)["gates"]
            except Exception:
                g_summary = []
            mes_validation = {
                "exit_code": code,
                "profile": profile,
                "gate": gate_label,
                "gates": g_summary,
                "errors": rep.errors,
                "warnings": rep.warnings,
            }
            for err in rep.errors:
                findings.append({"severity": "medium", "check": "mes-standard", "message": err, "file": "mes.config.yml"})
            for warn in rep.warnings:
                findings.append({"severity": "low", "check": "mes-standard", "message": warn, "file": "mes.config.yml"})
        else:
            doc_checks = [
                (("README.md",), "Project README is missing"),
                (("docs/PROJECT_BRIEF.md", "docs/PRODUCT_BRIEF.md"), "Project/Product brief is missing"),
                (("docs/ARCHITECTURE.md",), "Architecture document is missing"),
                (("docs/templates/SECURITY_THREAT_MODEL.md", "docs/THREAT_MODEL.md", "SECURITY.md"), "Security/Threat model doc is missing"),
            ]
            for candidates, msg in doc_checks:
                if not any(c in rels for c in candidates):
                    findings.append({"severity": "medium", "check": "documentation", "message": msg, "file": candidates[0]})

    scan_exts = {".py", ".js", ".ts", ".tsx", ".jsx", ".json", ".yml", ".yaml", ".env", ".toml", ".ini", ".cfg", ".sh", ".ps1"}
    for p in fs:
        rel_posix = p.relative_to(root).as_posix()
        low_name = p.name.lower()
        if low_name in SENSITIVE_FILENAMES or low_name.startswith(".env.") or low_name.endswith(SENSITIVE_SUFFIXES):
            findings.append({"severity": "high", "check": "sensitive-file", "message": "Sensitive environment/key file present in project tree; keep out of VCS", "file": rel_posix})
            continue
        if p.suffix.lower() not in scan_exts:
            continue
        try:
            if p.stat().st_size > 1_000_000:
                continue
            content = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        findings.extend(_scan_text_secrets(content, rel_posix))

    if git_history:
        findings.extend(_scan_git_history(root, max_commits=None if all_commits else 50))

    if not secrets_only and ".gitignore" not in rels:
        findings.append({"severity": "low", "check": "repository", "message": "No .gitignore found", "file": ".gitignore"})

    scanners: list[dict[str, Any]] = []
    if deep and not secrets_only:
        deep_findings, scanners = enterprise.run_deep_scanners(root, det["stacks"])
        findings.extend(deep_findings)

    return {
        "project": str(root.resolve()),
        "scanned_files": len(fs),
        "findings": findings,
        "stack_detection": det,
        "mes_validation": mes_validation,
        **({"deep_scanners": scanners} if deep else {}),
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


def score(result: dict[str, Any]) -> dict[str, Any]:
    """Compute heuristic 0-100 quality score from audit findings."""
    deductions = {"critical": 30, "high": 20, "medium": 8, "low": 3}
    total = max(0, 100 - sum(deductions.get(x["severity"], 0) for x in result["findings"]))
    return {"score": total, "max_score": 100, "interpretation": "heuristic; not certification", "findings_count": len(result["findings"])}


def save_report(root: Path, result: dict[str, Any]) -> tuple[Path, Path]:
    """Save Markdown and JSON audit reports under .mes-artifacts/."""
    out = root / ".mes-artifacts"
    out.mkdir(exist_ok=True)
    result["quality"] = score(result)
    json_path = out / "audit-report.json"
    md_path = out / "audit-report.md"
    json_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    mv = result.get("mes_validation")
    gate_line = f"MES Gate: `{mv['gate']}` (profile=`{mv['profile']}`)" if mv else "MES config: not initialized (`mes init`)"
    lines = [
        "# MES Audit Report",
        "",
        f"- Project: `{result['project']}`",
        f"- Files scanned: {result['scanned_files']}",
        f"- Detected stacks: {', '.join(result['stack_detection']['stacks']) or 'Unknown'}",
        f"- {gate_line}",
        f"- Quality heuristic: **{result['quality']['score']}/100**",
        "",
        "## Findings",
    ]
    if not result["findings"]:
        lines.append("No findings from automated checks.")
    for f in result["findings"]:
        lines.append(f"- **{f['severity'].upper()}** [`{f['check']}`] — {f['message']} (`{f['file']}`)")
    if mv and mv.get("gates"):
        lines += ["", "## Gates Overview"]
        lines.extend(f"- `{g['gate']}`: {g['ready']}/{g['total']}" for g in mv["gates"])
    lines += ["", "> Preliminary automated review only; does not replace human security review or MES gate evidence."]
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return md_path, json_path


def render_dashboard_html(result: dict[str, Any], quality: dict[str, Any]) -> str:
    """Render an XSS-escaped HTML quality dashboard from audit and score outputs."""
    esc = lambda v: html.escape(str(v), quote=True)
    stacks_str = ", ".join(result["stack_detection"]["stacks"]) or "Unknown"
    mv = result.get("mes_validation")
    gate_badge = f"{mv['profile']} / {mv['gate']}" if mv else "No mes.config.yml"
    rows = "".join(
        f"<tr>"
        f"<td><span class='sev sev-{esc(f['severity'])}'>{esc(f['severity'].upper())}</span></td>"
        f"<td><code>{esc(f['check'])}</code></td>"
        f"<td>{esc(f['message'])}</td>"
        f"<td><code>{esc(f['file'])}</code></td>"
        f"</tr>"
        for f in result["findings"]
    )
    if not rows:
        rows = "<tr><td colspan='4'>No findings reported.</td></tr>"
    gate_pills = ""
    if mv and mv.get("gates"):
        gate_pills = "<p><strong>Gates:</strong> " + " · ".join(
            f"<code>{esc(g['gate'])} ({esc(g['ready'])}/{esc(g['total'])})</code>" for g in mv["gates"]
        ) + "</p>\n"
    return (
        "<!doctype html>\n"
        "<html lang='en'>\n"
        "<head>\n"
        "<meta charset='utf-8'>\n"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>\n"
        f"<title>MES v{__version__} Engineering Dashboard</title>\n"
        "<style>\n"
        "body{font-family:system-ui,-apple-system,sans-serif;max-width:1040px;margin:2rem auto;padding:0 1rem;color:#111827;background:#f9fafb;}\n"
        ".cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem;margin:1rem 0 1.5rem;}\n"
        ".card{background:#fff;border:1px solid #e5e7eb;border-radius:8px;padding:1rem;}\n"
        ".card h3{margin:0 0 .25rem;font-size:.85rem;color:#4b5563;text-transform:uppercase;}\n"
        ".card p{margin:0;font-size:1.25rem;font-weight:600;}\n"
        "table{width:100%;border-collapse:collapse;background:#fff;border:1px solid #e5e7eb;}\n"
        "th,td{text-align:left;padding:.65rem .75rem;border-bottom:1px solid #e5e7eb;vertical-align:top;}\n"
        "th{background:#f3f4f6;font-size:.85rem;}\n"
        ".sev{display:inline-block;padding:.15rem .45rem;border-radius:4px;font-size:.75rem;font-weight:700;}\n"
        ".sev-critical,.sev-high{background:#fee2e2;color:#991b1b;}\n"
        ".sev-medium{background:#fef3c7;color:#92400e;}\n"
        ".sev-low{background:#e0f2fe;color:#075985;}\n"
        "</style>\n"
        "</head>\n"
        "<body>\n"
        f"<h1>MES v{__version__} Engineering Dashboard</h1>\n"
        f"<p>Project: <code>{esc(result['project'])}</code></p>\n"
        f"{gate_pills}"
        "<div class='cards'>\n"
        f"<div class='card'><h3>Heuristic Score</h3><p>{esc(quality['score'])}/100</p></div>\n"
        f"<div class='card'><h3>MES Profile / Gate</h3><p>{esc(gate_badge)}</p></div>\n"
        f"<div class='card'><h3>Detected Stacks</h3><p>{esc(stacks_str)}</p></div>\n"
        f"<div class='card'><h3>Files Scanned</h3><p>{esc(result['scanned_files'])}</p></div>\n"
        "</div>\n"
        "<table><thead><tr><th>Severity</th><th>Check</th><th>Finding</th><th>File</th></tr></thead>"
        f"<tbody>{rows}</tbody></table>\n"
        "<p><small>Preliminary heuristic only; not a security certification or MES gate approval.</small></p>\n"
        "</body>\n</html>\n"
    )


def _resolve_test_executable(token: str) -> str:
    """Return a runnable program for the first token of a test command.

    A test plan may say ``python`` where only ``python3`` is installed (or the reverse on Windows).
    Falling back to the interpreter that runs mes keeps ``mes review`` reporting instead of dying
    with FileNotFoundError on a machine where the declared name is simply not on PATH.
    """
    if shutil.which(token):
        return token
    if Path(token).name.lower() in ("python", "python3", "python.exe", "python3.exe"):
        return sys.executable
    return token


def run_test_command(root: Path, cmd_override: str | None = None) -> tuple[int, dict[str, Any]]:
    """Run declared or explicit test command via stdlib subprocess and persist .mes-artifacts/test-run.json."""
    root = root.resolve()
    cmd_str = (cmd_override or "").strip()
    if not cmd_str:
        for cand in (root / "test-plan.json", root / "docs" / "test-plan.json"):
            if cand.is_file():
                try:
                    tp = json.loads(cand.read_text(encoding="utf-8"))
                    cmd_str = str(tp.get("test_command", "")).strip()
                    break
                except Exception:
                    pass
    if not cmd_str:
        raise SystemExit("No test command supplied (--cmd) and test_command not set in test-plan.json.")
    raw_tokens = shlex.split(cmd_str, posix=(os.name != "nt"))
    argv = [
        (t[1:-1] if len(t) >= 2 and t[0] == t[-1] and t[0] in ('"', "'") else t)
        for t in raw_tokens
    ]
    if argv:
        argv[0] = _resolve_test_executable(argv[0])
    started = time.monotonic()
    error = ""
    try:
        proc = subprocess.run(argv, cwd=root, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", shell=False)
        returncode, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
    except OSError as exc:
        # A missing interpreter or an unreadable working directory is a blocker with a reason, not a
        # traceback out of the review gate.
        error = f"{type(exc).__name__}: {exc}"
        returncode, stdout, stderr = 127, "", ""
    elapsed = round(time.monotonic() - started, 3)
    record = {
        "command": cmd_str,
        "argv": argv,
        "returncode": returncode,
        "status": "passed" if returncode == 0 else "failed",
        "duration_s": elapsed,
        "stdout_tail": "\n".join(stdout.splitlines()[-30:]),
        "stderr_tail": "\n".join(stderr.splitlines()[-30:]),
        "executed_at": datetime.now(timezone.utc).isoformat(),
    }
    if error:
        record["error"] = f"could not run `{cmd_str}`: {error}"
    out_dir = root / ".mes-artifacts"
    out_dir.mkdir(exist_ok=True)
    out_file = out_dir / "test-run.json"
    out_file.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    record["artifact"] = str(out_file)
    return (0 if returncode == 0 else 1), record


def main(argv: list[str] | None = None) -> int:
    """Parse CLI arguments and dispatch MES Workbench subcommands."""
    configure_utf8()
    p = argparse.ArgumentParser(prog="mes", description=f"MES v{__version__} — Unified Engineering Standard & Workbench CLI")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("init", help="Non-destructively initialize MES in a project")
    a.add_argument("path", type=Path)
    a.add_argument("--name", default=None, help="Project name")
    a.add_argument("--profile", default="standard", choices=PROFILES)
    a.add_argument("--minimal", action="store_true", help="Five-file setup (same as --profile minimal)")
    a.add_argument("--mode", default="new", choices=MODES)
    a.add_argument("--lang", default="ar", choices=LANGS)
    a.add_argument("--auto", action="store_true", help="Auto-detect existing project mode, sync adapters, and generate context")

    v = sub.add_parser("validate", help="Run MES standard validator")
    v.add_argument("path", nargs="?", type=Path, default=None)
    v.add_argument("--root", type=Path, default=None)
    v.add_argument("--strict", action="store_true")
    v.add_argument("--template", action="store_true")
    v.add_argument("--json", action="store_true")

    d = sub.add_parser("detect", help="Detect tech stacks, frameworks, and tools")
    d.add_argument("path", type=Path)

    pr = sub.add_parser("prepare", help="Plan or execute lockfile-safe dependency resolution")
    pr.add_argument("path", type=Path)
    pr.add_argument("--install", action="store_true", help="Actually execute planned install commands")

    doc = sub.add_parser("doctor", help="Inspect Python/Git/agent tools and project config health")
    doc.add_argument("path", nargs="?", type=Path, default=None)

    sa = sub.add_parser("sync-agents", help="Sync AGENTS.md / CLAUDE.md / Cursor / Copilot / GEMINI.md")
    sa.add_argument("path", type=Path)
    sa.add_argument("--force", action="store_true", help="Overwrite existing adapter files")
    sa.add_argument("--skills", action="store_true", help="Also copy open Agent Skills into .agents/skills/")

    gt = sub.add_parser("gate", help="Inspect or enforce state-machine quality gate transitions")
    gtsub = gt.add_subparsers(dest="gate_cmd", required=True)
    gts = gtsub.add_parser("status", help="Show per-gate checklist progress")
    gts.add_argument("path", type=Path)
    gta = gtsub.add_parser("advance", help="Advance current_gate in mes.config.yml with verified hash-chained receipt")
    gta.add_argument("path", type=Path)
    gta.add_argument("target_gate", help="Target gate (e.g. G0, G1..G3, G3b, G4, G4-UX, G4-UI, G5, G5b, G5c, G6..G8, G8b, G9, G10)")
    gta.add_argument("--outcome", default="VERIFIED", choices=v35_ops.GATE_OUTCOMES)
    gta.add_argument("--reason", default=None, help="Documented reason (mandatory for ACCEPTED-RISK)")
    gta.add_argument("--sign-key", type=Path, default=None, help="Optional SSH Ed25519 private key to sign receipt")

    sp = sub.add_parser("spec", help="Manage tracked specifications, delta specs, EARS criteria, and archive")
    spsub = sp.add_subparsers(dest="spec_cmd", required=True)
    spn = spsub.add_parser("new", help="Create a tracked spec or delta spec and register FR-### ID")
    spn.add_argument("path", type=Path)
    spn.add_argument("title", help="Feature or change title")
    spn.add_argument("--delta", action="store_true", help="Use brownfield Delta Spec template")
    spn.add_argument("--ears", action="store_true", help="Include EARS (WHEN/IF/WHILE) acceptance criteria")
    spn.add_argument("--priority", default="Must", choices=("Must", "Should", "Could", "Wont"))
    spa = spsub.add_parser("archive", help="Archive completed spec/delta into docs/specs/archive/ and SPEC_ARCHIVE.md")
    spa.add_argument("path", type=Path)
    spa.add_argument("target", help="Spec filename or FR-### ID")

    vf = sub.add_parser("verify", help="Verify offline SHA-256 chain and optional SSH signatures on gate/bug receipts")
    vf.add_argument("path", type=Path)
    vf.add_argument("target", nargs="?", default=None, help="Optional gate or bug ID (e.g. G1, BUG-001)")
    vf.add_argument("--allowed-signers", type=Path, default=None, help="SSH allowed_signers file for signature verification")

    bg = sub.add_parser("bug", help="Run fail-to-pass defect assessment and verification workflow")
    bgsub = bg.add_subparsers(dest="bug_cmd", required=True)
    bga = bgsub.add_parser("assess", help="Record defect and confirm failing reproduction test before fixing")
    bga.add_argument("path", type=Path)
    bga.add_argument("--title", required=True, help="Short defect description")
    bga.add_argument("--test-cmd", default=None, help="Reproduction test command (shell=False)")
    bga.add_argument("--severity", default="S2", choices=v35_ops.BUG_SEVERITIES)
    bga.add_argument("--allow-unreproduced", action="store_true", help="Allow assessment even if reproduction test does not fail initially")
    bgv = bgsub.add_parser("verify", help="Re-run reproduction test after fix and issue VERIFIED bugfix receipt")
    bgv.add_argument("path", type=Path)
    bgv.add_argument("bug_id", help="Defect ID (e.g. BUG-001)")
    bgv.add_argument("--test-cmd", default=None, help="Override reproduction test command")
    bgv.add_argument("--sign-key", type=Path, default=None, help="Optional SSH Ed25519 private key to sign receipt")

    an = sub.add_parser("analyze", help="Analyze spec, traceability, receipt, and config-vs-code drift")
    an.add_argument("path", type=Path)

    ctx = sub.add_parser("context", help="Generate token-efficient progressive context summary")
    ctx.add_argument("path", type=Path)
    ctx.add_argument("--stdout", action="store_true", help="Print context summary to stdout")
    ctx.add_argument("--compact", action="store_true", help="Generate ultra-compact solo summary")

    sc = sub.add_parser("score", help="Print heuristic quality score and optional quality ratchet")
    sc.add_argument("path", type=Path)
    sc.add_argument("--save-baseline", action="store_true", help="Save .mes-artifacts/baseline.json")
    sc.add_argument("--ratchet", action="store_true", help="Fail if score regresses below saved baseline")

    au = sub.add_parser("audit", help="Run security hygiene + MES compliance audit (JSON or SARIF)")
    au.add_argument("path", type=Path)
    au.add_argument("--deep", action="store_true", help="Run available read-only ecosystem scanners")
    au.add_argument("--secrets-only", action="store_true", help="Fast secret/sensitive-file check (exits 1 if high/critical found)")
    au.add_argument("--git-history", action="store_true", help="Scan recent git commit diffs for leaked secrets")
    au.add_argument("--all-commits", action="store_true", help="With --git-history, scan full commit history instead of last 50 commits")
    au.add_argument("--sarif", nargs="?", const=".mes-artifacts/audit.sarif", default=None, help="Write SARIF 2.1.0 output to file")
    au.add_argument("--format", default="json", choices=("json", "sarif"))

    pf = sub.add_parser("portfolio", help="Aggregate scores and gates across multiple repositories")
    pf.add_argument("paths", nargs="+", type=Path, help="Repository directories (or parent directories with --discover)")
    pf.add_argument("--discover", action="store_true", help="Discover immediate child subdirectories as repositories")
    pf.add_argument("--out", type=Path, default=Path(".mes-artifacts"), help="Output directory for portfolio artifacts")
    pf.add_argument("--github-summary", action="store_true", help="Emit Markdown summary (and append to GITHUB_STEP_SUMMARY if set)")

    hk = sub.add_parser("install-hooks", help="Install pre-commit Git hook for secret & MES validation")
    hk.add_argument("path", type=Path)

    for cmd_name, help_txt in [
        ("report", "Write audit-report.md and audit-report.json in .mes-artifacts/"),
        ("dashboard", "Write XSS-safe dashboard.html in .mes-artifacts/"),
        ("release-check", "Verify audit blockers, strict MES gate validation, and quality ratchet"),
    ]:
        q = sub.add_parser(cmd_name, help=help_txt)
        q.add_argument("path", type=Path)

    tr = sub.add_parser("test-run", help="Execute declared test command via stdlib subprocess and record JSON result")
    tr.add_argument("path", type=Path)
    tr.add_argument("--cmd", dest="test_cmd", default=None, help="Explicit test command (defaults to test_command in test-plan.json)")

    bp = sub.add_parser(
        "arch", help="Check or scaffold the up-front architecture decisions (framework/database/auth/deployment)",
    )
    bpsub = bp.add_subparsers(dest="arch_cmd", required=True)
    bpc = bpsub.add_parser("check", help="Validate docs/ARCHITECTURE_DECISIONS.json")
    bpc.add_argument("path", nargs="?", type=Path, default=Path("."))
    bpi = bpsub.add_parser("init", help="Create docs/ARCHITECTURE_DECISIONS.json from the MES template")
    bpi.add_argument("path", nargs="?", type=Path, default=Path("."))
    bpi.add_argument("--name", default=None, help="Project name recorded in the file")

    uicmd = sub.add_parser("ui", help="Check the design spec: tokens, contrast, spacing and button states")
    uisub = uicmd.add_subparsers(dest="ui_cmd", required=True)
    uichk = uisub.add_parser("check", help="Validate docs/design-tokens.json and report contrast ratios")
    uichk.add_argument("path", nargs="?", type=Path, default=Path("."))
    uiini = uisub.add_parser("init", help="Create docs/design-tokens.json from the MES template")
    uiini.add_argument("path", nargs="?", type=Path, default=Path("."))
    uiini.add_argument("--name", default=None, help="Project name recorded in the file")

    dcmd = sub.add_parser("docs", help="Check that each dependency has a current documentation source")
    dsub = dcmd.add_subparsers(dest="docs_cmd", required=True)
    dchk = dsub.add_parser("check", help="Validate docs/doc-sources.json coverage and freshness")
    dchk.add_argument("path", nargs="?", type=Path, default=Path("."))
    dini = dsub.add_parser("init", help="Create docs/doc-sources.json seeded with declared dependencies")
    dini.add_argument("path", nargs="?", type=Path, default=Path("."))
    dini.add_argument("--name", default=None, help="Project name recorded in the file")

    tk = sub.add_parser("task", help="Structured task briefs: context, task, constraints, output shape")
    tksub = tk.add_subparsers(dest="task_cmd", required=True)
    tkn = tksub.add_parser("new", help="Create a structured task brief")
    tkn.add_argument("path", type=Path)
    tkn.add_argument("title")
    tkn.add_argument("--task", dest="task_body", required=True, help="What is wanted (Task section)")
    tkn.add_argument("--context", default="", help="What already exists")
    tkn.add_argument("--constraints", default="", help="What is forbidden")
    tkn.add_argument("--output-shape", default="", help="What the finished work looks like")
    tkn.add_argument("--done-when", default="", help="The check that proves it is finished")
    tkn.add_argument("--requested-by", default="human")
    tkl = tksub.add_parser("lint", help="Check every task brief for missing sections")
    tkl.add_argument("path", nargs="?", type=Path, default=Path("."))
    tkls = tksub.add_parser("list", help="List task briefs")
    tkls.add_argument("path", nargs="?", type=Path, default=Path("."))

    dec = sub.add_parser("decision", help="Decisions that belong to the human, recorded and blocking")
    decsub = dec.add_subparsers(dest="decision_cmd", required=True)
    decr = decsub.add_parser("request", help="Record a pending decision with at least two options")
    decr.add_argument("path", type=Path)
    decr.add_argument("--question", required=True)
    decr.add_argument("--option", action="append", required=True, help="Repeat once per option")
    decr.add_argument("--recommended", default=None)
    decr.add_argument("--context", default="")
    decr.add_argument("--requested-by", default="agent")
    decr.add_argument("--non-blocking", action="store_true", help="Do not block gate advancement")
    decl = decsub.add_parser("list", help="List decisions (default: pending)")
    decl.add_argument("path", nargs="?", type=Path, default=Path("."))
    decl.add_argument("--status", default="pending", choices=("pending", "resolved", "all"))
    decs = decsub.add_parser("resolve", help="Record the human's choice")
    decs.add_argument("path", type=Path)
    decs.add_argument("decision_id")
    decs.add_argument("--choice", required=True)
    decs.add_argument("--by", required=True)
    decs.add_argument("--rationale", default="")

    gd = sub.add_parser("guard", help="Approval gate for destructive actions and protected files")
    gdsub = gd.add_subparsers(dest="guard_cmd", required=True)
    gdchk = gdsub.add_parser("check", help="Decide whether an action or protected-path write is allowed")
    gdchk.add_argument("path", type=Path)
    gdchk.add_argument("--action", default="", help="Command or action text to classify")
    gdchk.add_argument("--file", dest="target_file", default=None, help="Relative path being written")
    gdreq = gdsub.add_parser("request", help="Record an approval request for a human")
    gdreq.add_argument("path", type=Path)
    gdreq.add_argument("--action", required=True)
    gdreq.add_argument("--reason", default="")
    gdreq.add_argument("--file", dest="target_file", default=None)
    gdreq.add_argument("--requested-by", default="agent")
    gdapp = gdsub.add_parser("approve", help="Human approval (or --deny) for a pending request")
    gdapp.add_argument("path", type=Path)
    gdapp.add_argument("request_id")
    gdapp.add_argument("--by", required=True, help="Name of the person approving")
    gdapp.add_argument("--note", default="")
    gdapp.add_argument("--deny", action="store_true")
    gdapp.add_argument("--uses", type=int, default=None, help="How many times this approval may be used (default 1)")
    gdpen = gdsub.add_parser("pending", help="List approval requests awaiting a human")
    gdpen.add_argument("path", nargs="?", type=Path, default=Path("."))
    gdscan = gdsub.add_parser("scan", help="Scan scripts and workflows for destructive command literals")
    gdscan.add_argument("path", nargs="?", type=Path, default=Path("."))

    rv = sub.add_parser("review", help="Pre-ship review gate: standard, secrets, tests and diff in one record")
    rv.add_argument("path", nargs="?", type=Path, default=Path("."))
    rv.add_argument("--base", default="HEAD", help="Git base to diff against (for CI: origin/main)")
    rv.add_argument("--cmd", dest="test_cmd", default=None, help="Override the declared test command")
    rv.add_argument("--skip-tests", action="store_true")
    rv.add_argument("--no-receipt", action="store_true", help="Do not write the hash-chained REVIEW receipt")

    er = sub.add_parser("errors", help="Triage runtime errors into a fix task and a pull-request draft")
    ersub = er.add_subparsers(dest="errors_cmd", required=True)
    ering = ersub.add_parser("ingest", help="Ingest an error payload (JSON) or a raw traceback")
    ering.add_argument("path", type=Path)
    ering.add_argument("--file", dest="error_file", type=Path, default=None)
    ering.add_argument("--text", dest="error_text", default=None)
    ering.add_argument("--source", default="generic", help="Where the report came from (sentry, webhook, log)")
    ering.add_argument("--environment", default="")
    ering.add_argument("--release", default="")
    ering.add_argument("--severity", default=None, choices=errors_ops.SEVERITIES)
    erl = ersub.add_parser("list", help="List triaged errors")
    erl.add_argument("path", nargs="?", type=Path, default=Path("."))
    erl.add_argument("--status", default=None, choices=errors_ops.STATUSES)
    erp = ersub.add_parser("plan", help="Create a structured fix task and PR draft for an error")
    erp.add_argument("path", type=Path)
    erp.add_argument("error_id")
    erp.add_argument("--owner", default="agent")
    erp.add_argument("--branch", default=None)
    err = ersub.add_parser("resolve", help="Mark an error fixed or ignored")
    err.add_argument("path", type=Path)
    err.add_argument("error_id")
    err.add_argument("--note", default="")
    err.add_argument("--status", default="fixed", choices=errors_ops.STATUSES)

    ag = sub.add_parser("agent", help="Run bounded autonomous AI engineering agent & worktree tools")
    agsub = ag.add_subparsers(dest="agent_cmd", required=True)
    ar = agsub.add_parser("run", help="Analyze and work on a project using configured LLM provider")
    ar.add_argument("path", type=Path)
    ar.add_argument("--goal", required=True, help="Scoped engineering goal")
    ar.add_argument("--provider", default="auto", choices=("auto", "gemini", "deepseek", "openai", "anthropic", "openai-compatible"))
    ar.add_argument("--model", default=None)
    ar.add_argument("--base-url", default=None)
    ar.add_argument("--max-steps", type=int, default=12)
    ar.add_argument("--allow-checks", action="store_true", help="Allow allowlisted local checks")
    ar.add_argument("--worktree", action="store_true", help="Run agent edits inside an isolated git worktree")
    ar.add_argument("--mcp-config", type=Path, default=None, help="Optional mcp_config.json path for allowlisted stdio MCP tools")
    ar.add_argument("--task", default=None, help="Structured task brief id (e.g. TASK-001) from `mes task new`")

    agl = agsub.add_parser("list", help="List isolated agent worktrees and recent run logs")
    agl.add_argument("path", type=Path)

    agd = agsub.add_parser("diff", help="Show git diff for an isolated agent worktree")
    agd.add_argument("path", type=Path)
    agd.add_argument("run_id", nargs="?", default=None)

    aga = agsub.add_parser("apply", help="Merge an isolated agent worktree branch into current HEAD")
    aga.add_argument("path", type=Path)
    aga.add_argument("run_id", nargs="?", default=None)

    agc = agsub.add_parser("cleanup", help="Remove isolated agent worktrees")
    agc.add_argument("path", type=Path)
    agc.add_argument("run_id", nargs="?", default=None)
    agc.add_argument("--all", action="store_true", help="Remove all agent worktrees")

    args = p.parse_args(argv)

    if args.cmd == "init":
        chosen_mode = args.mode
        if args.auto and args.path.is_dir():
            has_files = any(True for _ in files_under(args.path))
            if has_files and chosen_mode == "new":
                chosen_mode = "existing"
        res = init_project(args.path, name=args.name, profile=args.profile, mode=chosen_mode, lang=args.lang, minimal=args.minimal)
        if res.get("minimal"):
            print(
                f"Minimal setup: {res['copied']} files created, {res['updated']} updated, {res['skipped']} skipped. "
                f"Profile={res['profile']} Mode={res['mode']} Lang={res['lang']}"
            )
            print("Next: run mes validate --root . — add the full standard later with: mes init . --profile standard")
            return 0
        print(f"Initialized {res['copied']} files (skipped {res['skipped']}). Profile={res['profile']} Mode={res['mode']} Lang={res['lang']}")
        if args.auto:
            spec_ops.sync_agents(args.path, force=False)
            det = detect(args.path)
            au_res = audit(args.path)
            ctx_path, _ = spec_ops.build_context_summary(args.path, det, au_res, compact=False)
            print(f"Auto-synced agent adapters & generated context: {ctx_path}")
        print("Next: fill docs/PROJECT_BRIEF.md and run: mes validate --root . --strict")
        return 0

    if args.cmd == "validate":
        target = args.root or args.path or Path(".")
        v_argv = ["--root", str(target)]
        if args.strict:
            v_argv.append("--strict")
        if args.template:
            v_argv.append("--template")
        if args.json:
            v_argv.append("--json")
        return mes_validate.main(v_argv)

    if args.cmd == "doctor":
        print(json.dumps(spec_ops.doctor(args.path), indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "sync-agents":
        print(json.dumps(spec_ops.sync_agents(args.path, force=args.force, include_skills=args.skills), indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "gate":
        if args.gate_cmd == "status":
            print(json.dumps(spec_ops.gate_status(args.path), indent=2, ensure_ascii=False))
            return 0
        if args.gate_cmd == "advance":
            code, res = spec_ops.gate_advance(
                args.path, args.target_gate, outcome=args.outcome, reason=args.reason, sign_key=args.sign_key
            )
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return code
        return 0

    if args.cmd == "spec":
        if args.spec_cmd == "new":
            res = spec_ops.create_spec(args.path, args.title, delta=args.delta, priority=args.priority, ears=args.ears)
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return 0
        if args.spec_cmd == "archive":
            res = spec_ops.archive_spec(args.path, args.target)
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return 0
        return 0

    if args.cmd == "verify":
        code, res = v35_ops.verify_receipts(args.path, target=args.target, allowed_signers=args.allowed_signers)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return code

    if args.cmd == "bug":
        if args.bug_cmd == "assess":
            code, res = v35_ops.bug_assess(
                args.path, args.title, test_cmd=args.test_cmd, severity=args.severity, allow_unreproduced=args.allow_unreproduced
            )
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return code
        if args.bug_cmd == "verify":
            code, res = v35_ops.bug_verify(args.path, args.bug_id, test_cmd=args.test_cmd, sign_key=args.sign_key)
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return code
        return 0

    if args.cmd == "analyze":
        code, res = v35_ops.analyze_project(args.path)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return code

    if args.cmd == "portfolio":
        repo_list: list[Path] = []
        for pth in args.paths:
            if args.discover and pth.is_dir():
                repo_list.extend(sorted(c for c in pth.iterdir() if c.is_dir() and not c.name.startswith(".")))
            else:
                repo_list.append(pth)
        summary = enterprise.portfolio_scan(repo_list, args.out, audit, score)
        if args.github_summary:
            md_summary = enterprise.format_portfolio_markdown(summary)
            gh_step = os.environ.get("GITHUB_STEP_SUMMARY")
            if gh_step:
                with Path(gh_step).open("a", encoding="utf-8") as sf:
                    sf.write(md_summary)
            summary_md_path = args.out / "portfolio-summary.md"
            summary_md_path.write_text(md_summary, encoding="utf-8")
            print(md_summary)
        else:
            print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "install-hooks":
        print(json.dumps(enterprise.install_git_hooks(args.path), indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "test-run":
        rc, res = run_test_command(args.path, cmd_override=args.test_cmd)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return rc

    if args.cmd == "agent":
        from mes_cli import agent as mes_agent
        if args.agent_cmd == "run":
            if args.max_steps < 1 or args.max_steps > 40:
                raise SystemExit("--max-steps must be between 1 and 40")
            return mes_agent.run_agent(
                args.path,
                args.goal,
                max_steps=args.max_steps,
                allow_checks=args.allow_checks,
                provider=args.provider,
                model=args.model,
                base_url=args.base_url,
                worktree=args.worktree,
                mcp_config=args.mcp_config,
                task=args.task,
            )
        if args.agent_cmd == "list":
            print(json.dumps(mes_agent.list_agent_worktrees(args.path), indent=2, ensure_ascii=False))
            return 0
        if args.agent_cmd == "diff":
            print(json.dumps(mes_agent.diff_agent_worktree(args.path, args.run_id), indent=2, ensure_ascii=False))
            return 0
        if args.agent_cmd == "apply":
            print(json.dumps(mes_agent.apply_agent_worktree(args.path, args.run_id), indent=2, ensure_ascii=False))
            return 0
        if args.agent_cmd == "cleanup":
            print(json.dumps(mes_agent.cleanup_agent_worktrees(args.path, args.run_id, remove_all=args.all), indent=2, ensure_ascii=False))
            return 0
        return 0

    if args.cmd == "arch":
        if args.arch_cmd == "init":
            print(json.dumps(blueprint.scaffold_architecture(args.path, args.name), indent=2, ensure_ascii=False))
            return 0
        res = blueprint.report("architecture", args.path)
        res["decisions"] = blueprint.architecture_summary(args.path)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["status"] == "pass" else 1

    if args.cmd == "ui":
        if args.ui_cmd == "init":
            print(json.dumps(blueprint.scaffold_design_tokens(args.path, args.name), indent=2, ensure_ascii=False))
            return 0
        res = blueprint.report("design-tokens", args.path)
        res["contrast"] = blueprint.contrast_report(args.path)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["status"] == "pass" else 1

    if args.cmd == "docs":
        if args.docs_cmd == "init":
            print(json.dumps(blueprint.scaffold_doc_sources(args.path, args.name), indent=2, ensure_ascii=False))
            return 0
        res = blueprint.report("doc-sources", args.path)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["status"] == "pass" else 1

    if args.cmd == "task":
        if args.task_cmd == "new":
            print(json.dumps(tasks.new_task(
                args.path, args.title, args.task_body, context=args.context, constraints=args.constraints,
                output_shape=args.output_shape, done_when=args.done_when, requested_by=args.requested_by,
            ), indent=2, ensure_ascii=False))
            return 0
        if args.task_cmd == "lint":
            res = tasks.lint_tasks(args.path)
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return 0 if res["status"] == "pass" else 1
        print(json.dumps(tasks.list_tasks(args.path), indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "decision":
        if args.decision_cmd == "request":
            print(json.dumps(guardrails.request_decision(
                args.path, args.question, args.option, recommended=args.recommended,
                blocking=not args.non_blocking, context=args.context, requested_by=args.requested_by,
            ), indent=2, ensure_ascii=False))
            return 0
        if args.decision_cmd == "resolve":
            print(json.dumps(guardrails.resolve_decision(
                args.path, args.decision_id, args.choice, args.by, rationale=args.rationale,
            ), indent=2, ensure_ascii=False))
            return 0
        status = None if args.status == "all" else args.status
        print(json.dumps(guardrails.list_decisions(args.path, status), indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "guard":
        if args.guard_cmd == "check":
            res = guardrails.check(args.path, action=args.action, path=args.target_file)
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return 0 if res["allowed"] else 1
        if args.guard_cmd == "request":
            print(json.dumps(guardrails.request_approval(
                args.path, args.action, reason=args.reason, requested_by=args.requested_by, path=args.target_file,
            ), indent=2, ensure_ascii=False))
            return 0
        if args.guard_cmd == "approve":
            print(json.dumps(guardrails.approve(
                args.path, args.request_id, args.by, note=args.note, deny=args.deny, max_uses=args.uses,
            ), indent=2, ensure_ascii=False))
            return 0
        if args.guard_cmd == "pending":
            print(json.dumps(guardrails.pending_requests(args.path), indent=2, ensure_ascii=False))
            return 0
        print(json.dumps(guardrails.scan(args.path), indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "review":
        from mes_cli import review as mes_review
        code, res = mes_review.run_review(
            args.path, base=args.base, test_cmd=args.test_cmd,
            skip_tests=args.skip_tests, issue_receipt=not args.no_receipt,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return code

    if args.cmd == "errors":
        if args.errors_cmd == "ingest":
            if args.error_file is not None:
                raw = args.error_file.read_text(encoding="utf-8", errors="replace")
            elif args.error_text is not None:
                raw = args.error_text
            else:
                raw = sys.stdin.read()
            try:
                payload: Any = json.loads(raw)
            except json.JSONDecodeError:
                payload = raw
            print(json.dumps(errors_ops.ingest_error(
                args.path, payload, source=args.source, environment=args.environment,
                release=args.release, severity=args.severity,
            ), indent=2, ensure_ascii=False))
            return 0
        if args.errors_cmd == "plan":
            print(json.dumps(errors_ops.plan_fix(args.path, args.error_id, owner=args.owner, branch=args.branch),
                             indent=2, ensure_ascii=False))
            return 0
        if args.errors_cmd == "resolve":
            print(json.dumps(errors_ops.resolve_error(args.path, args.error_id, note=args.note, status=args.status),
                             indent=2, ensure_ascii=False))
            return 0
        print(json.dumps(errors_ops.list_errors(args.path, args.status), indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "detect":
        info = detect(args.path)
        info["tools"] = tool_status(info["stacks"])
        print(json.dumps(info, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "prepare":
        result = prepare(args.path, args.install)
        out = args.path / ".mes-artifacts"
        out.mkdir(exist_ok=True)
        target = out / "prepare-report.json"
        target.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        print(f"\nSaved: {target}")
        if args.install and any(x["status"] in {"failed", "timeout"} for x in result["tasks"]):
            return 1
        return 0

    if args.cmd == "audit":
        result = audit(args.path, deep=args.deep, secrets_only=args.secrets_only, git_history=args.git_history, all_commits=args.all_commits)
        if args.sarif is not None or args.format == "sarif":
            sarif_doc = enterprise.build_sarif(result)
            sarif_str = json.dumps(sarif_doc, indent=2, ensure_ascii=False)
            if args.sarif is not None:
                sarif_path = Path(args.sarif)
                if not sarif_path.is_absolute():
                    sarif_path = args.path / sarif_path
                sarif_path.parent.mkdir(parents=True, exist_ok=True)
                sarif_path.write_text(sarif_str, encoding="utf-8")
                print(str(sarif_path))
            else:
                print(sarif_str)
        else:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        if args.secrets_only and any(f["severity"] in ("high", "critical") for f in result["findings"]):
            return 1
        return 0

    result = audit(args.path)
    quality = score(result)

    if args.cmd == "context":
        ctx_path, ctx_text = spec_ops.build_context_summary(args.path, result["stack_detection"], result, compact=args.compact)
        print(ctx_text if args.stdout else str(ctx_path))
        return 0

    if args.cmd == "score":
        mv = result.get("mes_validation")
        gate_info = f" | profile={mv['profile']} gate={mv['gate']}" if mv else ""
        print(f"MES heuristic score: {quality['score']}/100 ({quality['findings_count']} findings){gate_info}")
        if args.save_baseline or args.ratchet:
            r_res = spec_ops.save_or_check_ratchet(args.path, quality, result["findings"], save=args.save_baseline, check=args.ratchet)
            print(json.dumps(r_res, indent=2, ensure_ascii=False))
            if args.ratchet and not r_res.get("passed", True):
                return 1
        return 0

    if args.cmd == "report":
        md_path, _ = save_report(args.path, result)
        print(md_path)
        return 0

    if args.cmd == "dashboard":
        out = args.path / ".mes-artifacts"
        out.mkdir(exist_ok=True)
        target = out / "dashboard.html"
        target.write_text(render_dashboard_html(result, quality), encoding="utf-8")
        print(target)
        return 0

    if args.cmd == "release-check":
        blockers = [f for f in result["findings"] if f["severity"] in ("high", "critical")]
        strict_failed = False
        if (args.path / "mes.config.yml").is_file():
            strict_code, strict_rep, _, _ = mes_validate.validate_project(args.path, strict=True, template=False)
            if strict_code != 0:
                strict_failed = True
                for err in strict_rep.errors:
                    blockers.append({"severity": "high", "check": "mes-validate-strict", "message": err, "file": "mes.config.yml"})
        r_res = spec_ops.save_or_check_ratchet(args.path, quality, result["findings"], save=False, check=True)
        ratchet_failed = r_res.get("ratchet") == "checked" and not r_res.get("passed", True)
        if ratchet_failed:
            blockers.append({"severity": "high", "check": "quality-ratchet", "message": "Score regressed below saved .mes-artifacts/baseline.json", "file": ".mes-artifacts/baseline.json"})
        from mes_cli import review as mes_review
        review_res = mes_review.review_status(args.path)
        review_failed = not review_res.get("current")
        if review_failed:
            blockers.append({
                "severity": "high",
                "check": "review-gate",
                "message": review_res.get("reason", "review missing or stale"),
                "file": ".mes-artifacts/review.json",
            })
        blocked = bool(blockers) or strict_failed or ratchet_failed or review_failed
        verdict = (
            "BLOCKED — resolve high-severity, strict MES, review-gate, or ratchet findings."
            if blocked else
            "PRELIMINARY PASS — human approval and project-specific tests still required."
        )
        print("RELEASE REVIEW: " + verdict)
        for b in blockers[:10]:
            print(f" - [{b['check']}] {b['message']} ({b['file']})")
        print("Verify tests, build, backups, rollback, privacy, licensing, monitoring, and deployment approval before release.")
        return 1 if blocked else 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
