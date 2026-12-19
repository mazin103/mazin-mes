#!/usr/bin/env python3
# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT
"""mes_validate.py — مُحقِّق MES v3.7 (مكتبة قياسية فقط).

يفحص: الملفات المطلوبة، الإعداد، الروابط النسبية، المعرّفات، التتبع، وبوابات الجودة
(G0..G10 بما فيها G3b وG4-UX وG4-UI وG5b وG5c وG8b)، وضوابط v3.7: قرارات المعمارية قبل الكود،
رموز التصميم (مسافات/حالات الأزرار)، مصادر الوثائق الحالية، ملفات المهام المنظمة، وسياسة الموافقات.
الاستخدام:
    python scripts/mes_validate.py [--root DIR] [--strict] [--template] [--json]
الخروج: 0 نجاح، 1 أخطاء، 2 خطأ استخدام.
"""
from __future__ import annotations

import argparse
import ast
import datetime
import json
import re
import sys
from pathlib import Path
from typing import Any

PROFILES = {"minimal": "L", "lite": "L", "standard": "S", "critical": "C"}
MODES = {"new", "existing", "feature", "bugfix", "refactor", "audit"}
GATE_ORDER = (
    "G0", "G1", "G2", "G3", "G3b",
    "G4", "G4-UX", "G4-UI",
    "G5", "G5b", "G5c",
    "G6", "G7", "G8", "G8b", "G9", "G10",
)
EXTENDED_GATES = {"G0", "G3b", "G4-UX", "G4-UI", "G5b", "G5c", "G8b"}
GATE_TOKEN_ALIASES = {"G5BE": "G5b", "G5FE": "G5b", "G5DB": "G5b"}
MES_TOOLING_SCRIPTS = {"scripts/mes.py", "scripts/mes_validate.py", "scripts/agent.py"}

CORE_FILES = [
    "README.md", "AGENTS.md", "VERSION", "CHANGELOG.md", "mes.config.yml",
    "checklists/QUALITY_GATES.md", "docs/PROJECT_BRIEF.md",
    "docs/PROJECT_STATUS.md", "docs/TRACEABILITY_MATRIX.md",
]
MINIMAL_FILES = ["AGENTS.md", "docs/GUARDRAILS.md", "mes.config.yml"]
STANDARD_FILES = ["docs/RISK_REGISTER.md", "docs/DECISION_LOG.md"]
FRAMEWORK_FILES = [
    "GOVERNANCE.md", "standard/14-REFERENCES.md", "standard/08-AI-AND-AGENTS.md",
    "playbooks/NEW_PROJECT.md", "docs/templates/REQUIREMENTS_SRS.md",
]

ID_RE = re.compile(r"\b((?:FR|NFR|BR|SEC|UC)-\d{3})\b")
GATE_ITEM_RE = re.compile(r"^- \[( |x|X)\] (G[0-9A-Za-z-]+)-(\d+) \[([LSC ]+)\](.*)$")
ANY_GATE_LINE_RE = re.compile(r"^- \[( |x|X)\] (G\S*)")
LINK_RE = re.compile(r"(?<!\!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
SOURCE_EXTS = {".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".dart"}
SOURCE_SKIP_DIRS = {
    ".git", "node_modules", ".mes-artifacts", "mes-artifacts", ".mes-venv",
    ".venv", "venv", "__pycache__", "dist", "build", ".next", ".dart_tool",
    "vendor", "target", "tests", "test", "docs", "locales", "skills",
    "antigravity-plugin", "cli-wrappers", "starter", "migrations",
}
IGNORE_LINK_DIRS = {
    ".git", "node_modules", ".mes-artifacts", "mes-artifacts", ".mes-venv", ".venv",
    "venv", "__pycache__", "dist", "build", ".next", ".dart_tool", "vendor", "target",
    "mes_cli", "antigravity-plugin", "cli-wrappers", "starter",
    # demo/ is the try-it sandbox and ships one deliberate broken link (documented in
    # demo/README.md) so `mes validate demo` has something to find. Running the validator
    # with --root demo still checks it, because the path then has no demo/ prefix.
    "demo",
}


class Report:
    """Collects validation errors, warnings, and informational lines."""

    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.info: list[str] = []

    def err(self, m: str) -> None:
        """Record a validation error."""
        self.errors.append(m)

    def warn(self, m: str) -> None:
        """Record a validation warning."""
        self.warnings.append(m)

    def ok(self, m: str) -> None:
        """Record a passed validation step."""
        self.info.append(m)


def _msg(lang: str, ar: str, en: str) -> str:
    """Return Arabic or English validator message based on project primary_language."""
    return en if lang == "en" else ar


def normalize_gate(g: str) -> str | None:
    """Normalize a gate label into canonical GATE_ORDER form or 'none'."""
    s = g.strip().upper()
    if s == "NONE":
        return "none"
    if s in GATE_TOKEN_ALIASES:
        return GATE_TOKEN_ALIASES[s]
    for canon in GATE_ORDER:
        if canon.upper() == s:
            return canon
    return None


def gate_rank(g: str) -> int:
    """Return ordinal position (-1 for 'none', 0..16 for GATE_ORDER, -99 invalid)."""
    canon = normalize_gate(g)
    if canon is None:
        return -99
    if canon == "none":
        return -1
    return GATE_ORDER.index(canon)


def gate_number(g: str) -> int:
    """Legacy-compatible gate rank/number helper for ordered gate comparisons."""
    canon = normalize_gate(g)
    if canon is None:
        return -1
    if canon == "none":
        return -1
    m = re.match(r"^G(\d+)", canon)
    return int(m.group(1)) if m else -1


def reached(current_gate: str, target_gate: str) -> bool:
    """Return True if current_gate has reached or passed target_gate in GATE_ORDER."""
    c_rank = gate_rank(current_gate)
    t_rank = gate_rank(target_gate)
    return c_rank >= 0 and t_rank >= 0 and c_rank >= t_rank


def parse_config(path: Path) -> dict[str, str]:
    """Parse flat key-value pairs and simple YAML lists from mes.config.yml."""
    cfg: dict[str, str] = {}
    current_list_key: str | None = None
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        if raw_line.strip().startswith("#") or not raw_line.strip():
            continue
        in_quote: str | None = None
        cleaned_chars: list[str] = []
        for ch in raw_line:
            if ch in ("'", '"'):
                in_quote = None if in_quote == ch else (ch if in_quote is None else in_quote)
            elif ch == "#" and in_quote is None:
                break
            cleaned_chars.append(ch)
        s = "".join(cleaned_chars).rstrip()
        if not s.strip():
            continue
        if s.lstrip().startswith("- ") and current_list_key:
            item = s.lstrip()[2:].strip().strip("\"'")
            prev = cfg.get(current_list_key, "")
            cfg[current_list_key] = f"{prev},{item}" if prev else item
            continue
        if ":" in s and not s.startswith((" ", "\t")):
            k, v = s.split(":", 1)
            key = k.strip()
            val = v.strip().strip("\"'")
            cfg[key] = val
            current_list_key = key if val == "" else None
        else:
            current_list_key = None
    return cfg


def strip_code_blocks(text: str) -> str:
    """Remove fenced Markdown code blocks to ignore example snippets."""
    return re.sub(r"```.*?```", "", text, flags=re.S)


def _hex_to_rgb(hx: str) -> tuple[int, int, int] | None:
    s = hx.strip().lstrip("#")
    if len(s) == 3 and re.fullmatch(r"[0-9a-fA-F]{3}", s):
        s = "".join(c * 2 for c in s)
    if len(s) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", s):
        return None
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def _rel_lum(rgb: tuple[int, int, int]) -> float:
    def lin(c: int) -> float:
        x = c / 255.0
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2])


def contrast_ratio(fg_hex: str, bg_hex: str) -> float | None:
    """Compute WCAG 2.2 relative luminance contrast ratio for two Hex colors."""
    c1, c2 = _hex_to_rgb(fg_hex), _hex_to_rgb(bg_hex)
    if c1 is None or c2 is None:
        return None
    l1, l2 = _rel_lum(c1), _rel_lum(c2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def check_files(root: Path, rep: Report, profile: str, template: bool, lang: str) -> None:
    """Verify required core, standard, and template-mode files exist."""
    need = list(MINIMAL_FILES) if profile == "minimal" else list(CORE_FILES)
    if profile in ("standard", "critical"):
        need += STANDARD_FILES
    if template:
        need += FRAMEWORK_FILES
    missing = [f for f in need if not (root / f).exists()]
    for f in missing:
        rep.err(_msg(lang, f"ملف مطلوب غير موجود: {f}", f"Required file missing: {f}"))
    if not missing:
        rep.ok(_msg(lang, f"الملفات المطلوبة ({len(need)}) موجودة", f"All {len(need)} required files present"))


def check_config(cfg: dict[str, str], rep: Report) -> tuple[str, str, str]:
    """Validate mes.config.yml values and return (profile, canonical_gate, lang)."""
    lang = cfg.get("primary_language", "ar").strip().lower()
    if lang not in ("ar", "en", "bilingual"):
        lang = "ar"
    profile = cfg.get("profile", "").lower()
    if profile not in PROFILES:
        rep.err(_msg(lang, f"profile غير صالح '{profile}' (المسموح: minimal/lite/standard/critical)", f"Invalid profile '{profile}' (allowed: minimal/lite/standard/critical)"))
        profile = "standard"
    mode = cfg.get("project_mode", "").lower()
    if mode not in MODES:
        rep.err(_msg(lang, f"project_mode غير صالح '{mode}'", f"Invalid project_mode '{mode}'"))
    raw_gate = cfg.get("current_gate", "none")
    canon_gate = normalize_gate(raw_gate)
    if canon_gate is None:
        rep.err(_msg(lang, f"current_gate غير صالح '{raw_gate}' (المسموح: none أو G0..G10)", f"Invalid current_gate '{raw_gate}' (allowed: none or G0..G10)"))
        canon_gate = "none"
    if profile == "minimal" and canon_gate != "none":
        rep.err(_msg(
            lang,
            f"بروفايل minimal لا يسجّل بوابات ({canon_gate}) — ارقِ إلى lite أو standard أولاً: mes init . --profile standard",
            f"profile 'minimal' cannot record gates ({canon_gate}) — raise the profile first: mes init . --profile standard",
        ))
    for k in ("has_ai_components", "handles_personal_data"):
        if cfg.get(k, "").lower() not in ("true", "false"):
            rep.err(_msg(lang, f"{k} يجب أن يكون true أو false", f"{k} must be true or false"))
    return profile, canon_gate, lang


def check_links(root: Path, rep: Report, lang: str) -> None:
    """Verify relative Markdown links resolve cleanly inside root."""
    bad = 0
    count = 0
    for md in root.rglob("*.md"):
        if any(p in md.parts for p in IGNORE_LINK_DIRS):
            continue
        text = strip_code_blocks(md.read_text(encoding="utf-8", errors="replace"))
        for target in LINK_RE.findall(text):
            if re.match(r"^(https?:|mailto:|#|tel:)", target):
                continue
            count += 1
            path = target.split("#", 1)[0]
            if not path:
                continue
            if not (md.parent / path).exists():
                bad += 1
                rep.err(_msg(lang, f"رابط مكسور في {md.relative_to(root)}: {target}", f"Broken link in {md.relative_to(root)}: {target}"))
    if not bad:
        rep.ok(_msg(lang, f"الروابط النسبية سليمة ({count} رابطاً)", f"Relative links valid ({count} links)"))


def table_ids(path: Path) -> list[str]:
    """Extract requirement IDs from the first column of Markdown tables."""
    ids: list[str] = []
    for line in strip_code_blocks(path.read_text(encoding="utf-8")).splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and ID_RE.fullmatch(cells[0]):
                ids.append(cells[0])
    return ids


def _collect_test_corpus(root: Path) -> tuple[bool, str]:
    test_dirs = [root / d for d in ("tests", "test") if (root / d).is_dir()]
    if not test_dirs:
        return False, ""
    chunks: list[str] = []
    for td in test_dirs:
        for p in td.rglob("*"):
            if not p.is_file() or "__pycache__" in p.parts or p.suffix == ".pyc":
                continue
            chunks.append(p.name)
            try:
                if p.stat().st_size <= 500_000:
                    chunks.append(p.read_text(encoding="utf-8", errors="ignore"))
            except OSError:
                continue
    return bool(chunks), "\n".join(chunks)


def check_traceability(root: Path, rep: Report, current_gate: str, strict: bool, lang: str) -> None:
    """Verify SRS <-> Traceability Matrix IDs and real Test IDs after G6."""
    trace = root / "docs/TRACEABILITY_MATRIX.md"
    srs = root / "docs/SRS.md"
    t_ids = table_ids(trace) if trace.exists() else []
    for d in sorted({i for i in t_ids if t_ids.count(i) > 1}):
        rep.err(_msg(lang, f"معرّف مكرر في مصفوفة التتبع: {d}", f"Duplicate ID in traceability matrix: {d}"))
    past_g2 = reached(current_gate, "G2")
    if past_g2 and not srs.exists():
        rep.err(_msg(lang, "docs/SRS.md غير موجود رغم تجاوز G2", "docs/SRS.md missing after advancing past G2"))
        return
    if not srs.exists():
        rep.ok(_msg(lang, "لا SRS بعد (مقبول قبل G2)", "No SRS yet (allowed before G2)"))
        return
    s_ids = table_ids(srs)
    for d in sorted({i for i in s_ids if s_ids.count(i) > 1}):
        rep.err(_msg(lang, f"معرّف مكرر في SRS: {d}", f"Duplicate ID in SRS: {d}"))
    for i in sorted(set(t_ids) - set(s_ids)):
        rep.err(_msg(lang, f"{i} في مصفوفة التتبع وغير معرَّف في SRS", f"{i} present in traceability matrix but undefined in SRS"))
    for i in sorted(set(s_ids) - set(t_ids)):
        fn = rep.err if past_g2 else rep.warn
        fn(_msg(lang, f"{i} معرَّف في SRS وغير موجود في مصفوفة التتبع", f"{i} defined in SRS but missing from traceability matrix"))
    if reached(current_gate, "G6"):
        has_tests, corpus = _collect_test_corpus(root)
        if not has_tests:
            rep.err(_msg(lang, "مجلد الاختبارات tests/ أو test/ غير موجود أو فارغ رغم تجاوز G6", "tests/ or test/ directory missing or empty after G6"))
        for line in trace.read_text(encoding="utf-8").splitlines():
            if line.startswith("|"):
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if cells and ID_RE.fullmatch(cells[0]):
                    test_ref = cells[4].strip("` ") if len(cells) > 4 else ""
                    if not test_ref:
                        rep.err(_msg(lang, f"{cells[0]} بلا Test ID بعد تجاوز G6", f"{cells[0]} is missing a Test ID after G6"))
                    elif has_tests:
                        tokens = [t.strip("` ,;") for t in re.split(r"[\s,;]+", test_ref) if t.strip("` ,;")]
                        if not any(tok in corpus for tok in tokens):
                            rep.err(_msg(lang, f"{cells[0]} يشير إلى Test ID غير موجود في الاختبارات: {test_ref}", f"{cells[0]} references missing Test ID: {test_ref}"))
    if not rep.errors:
        rep.ok(_msg(lang, f"التتبع متسق (SRS: {len(s_ids)} · Trace: {len(t_ids)})", f"Traceability consistent (SRS: {len(s_ids)} · Trace: {len(t_ids)})"))


def _declared_extended_gates(root: Path) -> set[str]:
    qg = root / "checklists/QUALITY_GATES.md"
    if not qg.is_file():
        return set()
    found: set[str] = set()
    for line in qg.read_text(encoding="utf-8", errors="replace").splitlines():
        m = GATE_ITEM_RE.match(line)
        if m:
            canon = normalize_gate(m.group(2))
            if canon in EXTENDED_GATES:
                found.add(canon)
    return found


def _read_test_plan(root: Path) -> tuple[Path | None, dict[str, Any] | None]:
    for cand in (root / "test-plan.json", root / "docs" / "test-plan.json"):
        if cand.is_file():
            try:
                data = json.loads(cand.read_text(encoding="utf-8"))
                return cand, (data if isinstance(data, dict) else None)
            except Exception:
                return cand, None
    return None, None


def load_testing_matrix(root: Path) -> dict[str, Any]:
    """Load standard/testing-matrix.json from project root or packaged MES framework."""
    pkg_file = Path(__file__).resolve().parents[1] / "standard" / "testing-matrix.json"
    pkg_data = json.loads(pkg_file.read_text(encoding="utf-8")) if pkg_file.is_file() else {}
    proj_file = root / "standard" / "testing-matrix.json"
    if proj_file.is_file():
        data = json.loads(proj_file.read_text(encoding="utf-8"))
        if not data.get("test_types") and pkg_data.get("test_types"):
            data["test_types"] = pkg_data["test_types"]
        return data
    if pkg_data:
        return pkg_data
    return {"system_types": {}, "test_types": [], "known_capabilities": ["browser", "shell", "network", "device"]}


def should_skip_gate_item(root: Path, canon_gate: str, item_id: str, cfg: dict[str, str], profile: str = "standard") -> bool:
    """Return True when a conditional gate item does not apply per config flags or test-plan.json."""
    has_ui = cfg.get("has_ui", "true").lower() != "false"
    has_be = cfg.get("has_backend", "true").lower() != "false"
    has_fe = cfg.get("has_frontend", "true").lower() != "false"
    has_db = cfg.get("has_database", "true").lower() != "false"
    if canon_gate in ("G4-UX", "G4-UI") and not has_ui:
        return True
    if canon_gate == "G5b":
        up = item_id.upper()
        if up.startswith("G5BE") and not has_be:
            return True
        if up.startswith("G5FE") and not has_fe:
            return True
        if up.startswith("G5DB") and not has_db:
            return True
    if canon_gate == "G6":
        _, tp = _read_test_plan(root)
        tests_obj = (tp or {}).get("tests") if isinstance((tp or {}).get("tests"), dict) else {}
        sys_type = str((tp or {}).get("system_type", "")).strip()
        roles_cnt = int((tp or {}).get("roles_count", 0) or 0) if str((tp or {}).get("roles_count", 0)).isdigit() else 0
        has_roles = bool((tp or {}).get("has_roles")) or roles_cnt > 1

        def _na(tid: str) -> bool:
            if isinstance(tests_obj.get(tid), dict) and str(tests_obj[tid].get("status", "")).lower() == "not_applicable":
                return True
            if sys_type:
                mat = load_testing_matrix(root)
                na_map = (mat.get("system_types") or {}).get(sys_type, {}).get("not_applicable", {})
                if tid in na_map:
                    return True
            return False

        up = item_id.upper()
        if up == "G6-06" and (not has_ui or _na("accessibility")):
            return True
        if up == "G6-10" and ((tp is None and not has_be) or (tp is not None and not has_roles) or _na("rbac")):
            return True
        if up == "G6-12" and (profile != "critical" and (tp is None or "uat" not in tests_obj) or _na("uat")):
            return True
        if up == "G6-15" and (not has_be or _na("contract")):
            return True
        if up in ("G6-16", "G6-17") and (not has_ui or _na("cross-browser")):
            return True
        if up == "G6-19" and _na("compatibility"):
            return True
    return False


def check_gates(root: Path, rep: Report, profile: str, current_gate: str, strict: bool, lang: str, cfg: dict[str, str]) -> None:
    """Verify QUALITY_GATES.md IDs, evidence strings, and gate completion up to current_gate."""
    f = root / "checklists/QUALITY_GATES.md"
    if not f.exists():
        return
    letter = PROFILES[profile]
    cur_rank = gate_rank(current_gate)
    seen: set[str] = set()
    total = done = 0

    for line in f.read_text(encoding="utf-8").splitlines():
        raw_gate_line = ANY_GATE_LINE_RE.match(line)
        m = GATE_ITEM_RE.match(line)
        if raw_gate_line and not m:
            rep.err(_msg(lang, f"صيغة بند بوابة غير صالحة: {line}", f"Malformed gate checklist item: {line}"))
            continue
        if not m:
            continue
        checked = m.group(1) != " "
        gate_token, num_part, letters, rest = m.group(2), m.group(3), m.group(4), m.group(5)
        item = f"{gate_token}-{num_part}"
        canon_gate = normalize_gate(gate_token)
        if canon_gate is None:
            rep.err(_msg(lang, f"بوابة غير معروفة في البند: {item}", f"Unknown gate token in checklist item: {item}"))
            continue
        if item in seen:
            rep.err(_msg(lang, f"معرّف بند مكرر في البوابات: {item}", f"Duplicate gate item ID: {item}"))
        seen.add(item)
        if letter not in letters.split():
            continue
        if should_skip_gate_item(root, canon_gate, item, cfg, profile):
            continue
        if checked and ("دليل" not in rest and "evidence" not in rest.lower()):
            (rep.err if strict else rep.warn)(_msg(lang, f"{item} مُعلَّم منجزاً بلا «دليل»/Evidence", f"{item} checked without 'Evidence:'"))
        item_rank = gate_rank(canon_gate)
        if cur_rank >= 0 and item_rank <= cur_rank:
            total += 1
            advisory = gate_item_is_advisory(item, cfg)
            if checked:
                done += 1
            elif advisory:
                rep.warn(_msg(
                    lang,
                    f"{item} بند جديد في v{advisory[0]} ولم يُنجز بعد — تحذير حتى v{advisory[1]}، وبعدها يصبح إلزامياً",
                    f"{item} is new in v{advisory[0]} and not done yet - a warning until v{advisory[1]}, then it is mandatory",
                ))
            else:
                rep.err(_msg(lang, f"{item} إلزامي لـ {profile} و{current_gate} مُعلَن اجتيازها لكنه غير منجز", f"{item} is mandatory for {profile} at {current_gate} but unchecked"))

    if total:
        rep.ok(_msg(lang, f"بنود البوابات المطلوبة حتى {current_gate}: {done}/{total}", f"Required gate items up to {current_gate}: {done}/{total}"))
    elif cur_rank < 0:
        rep.ok(_msg(lang, "لا بوابة مُجتازة بعد (none)", "No gate passed yet (none)"))


def _read_json_obj(path: Path, rep: Report, lang: str) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            rep.err(_msg(lang, f"{path.name} يجب أن يكون كائن JSON", f"{path.name} must be a JSON object"))
            return None
        return data
    except Exception as exc:
        rep.err(_msg(lang, f"خطأ JSON في {path.name}: {exc}", f"Invalid JSON in {path.name}: {exc}"))
        return None


def _md_data_rows(text: str, heading_pattern: str) -> int:
    lines = text.splitlines()
    in_section = False
    rows = 0
    for ln in lines:
        if ln.startswith("## "):
            in_section = bool(re.search(heading_pattern, ln, re.IGNORECASE))
            continue
        if in_section and ln.startswith("|") and not re.match(r"^\|\s*[-:]+", ln):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if any(cells) and not re.match(r"^(المنافس|Competitor|المرحلة|Phase|المهمة|Task|ID)$", cells[0], re.IGNORECASE):
                rows += 1
    return rows


def check_extended_gates(root: Path, rep: Report, profile: str, current_gate: str, strict: bool, lang: str, cfg: dict[str, str]) -> None:
    """Validate G0, G3b, G4-UX, G4-UI, G5b, G5c, and G8b machine-checkable artifacts."""
    declared = _declared_extended_gates(root)
    ver_str = cfg.get("mes_version", "3.0.0").strip()
    is_v36_plus = tuple(int(x) for x in re.findall(r"\d+", ver_str)[:2] or [3, 0]) >= (3, 6)
    if not declared and not is_v36_plus:
        return

    def enabled(gate_name: str) -> bool:
        return reached(current_gate, gate_name) and (gate_name in declared or is_v36_plus)

    has_ui = cfg.get("has_ui", "true").lower() != "false"
    has_be = cfg.get("has_backend", "true").lower() != "false"
    has_fe = cfg.get("has_frontend", "true").lower() != "false"
    has_db = cfg.get("has_database", "true").lower() != "false"

    # G0: Discovery Brief + Business Model JSON
    if enabled("G0"):
        disc = root / "docs/DISCOVERY.md"
        if not disc.is_file():
            rep.err(_msg(lang, "G0: docs/DISCOVERY.md غير موجود", "G0: docs/DISCOVERY.md is missing"))
        else:
            dtxt = disc.read_text(encoding="utf-8", errors="replace")
            if strict and re.search(r"\bTODO\b|\{\{", dtxt):
                rep.err(_msg(lang, "G0: docs/DISCOVERY.md يحتوي TODO غير مملوء", "G0: docs/DISCOVERY.md still contains TODO placeholders"))
            if "internal tool: no external market" not in dtxt.lower():
                comp_rows = _md_data_rows(dtxt, r"Competitors|المنافسون|البدائل")
                if comp_rows < 2:
                    rep.err(_msg(lang, f"G0: قسم المنافسين في docs/DISCOVERY.md يحتوي {comp_rows} صفوف فقط (المطلوب ≥ 2)", f"G0: Competitors table in docs/DISCOVERY.md has {comp_rows} rows (requires >= 2)"))
            min_road = 3 if profile in ("standard", "critical") else 1
            road_rows = _md_data_rows(dtxt, r"Delivery Plan|Roadmap|خطة|التقدير")
            if road_rows < min_road:
                rep.err(_msg(lang, f"G0: خطة التقدير والمراحل تتطلب ≥ {min_road} صفوف (الموجود {road_rows})", f"G0: Delivery roadmap requires >= {min_road} rows (found {road_rows})"))
            has_domain = ("خارج نطاق MES" in dtxt) or ("outside mes scope" in dtxt.lower()) or ("لا ينطبق" in dtxt) or ("n/a" in dtxt.lower())
            if not has_domain:
                rep.err(_msg(lang, "G0: صيغة ربط ضوابط المجال/الإخلاء مطلوبة في docs/DISCOVERY.md", "G0: Domain controls disclaimer phrasing missing in docs/DISCOVERY.md"))
        if profile in ("standard", "critical"):
            bm = root / "docs/business-model.json"
            if not bm.is_file():
                rep.err(_msg(lang, "G0: docs/business-model.json غير موجود لـ Standard/Critical", "G0: docs/business-model.json missing for Standard/Critical"))
            else:
                bdata = _read_json_obj(bm, rep, lang)
                if bdata is not None:
                    for key in ("segments", "value_proposition", "channels", "revenue_or_value", "cost_drivers"):
                        if not bdata.get(key):
                            rep.err(_msg(lang, f"G0: المفتاح '{key}' مفقود أو فارغ في docs/business-model.json", f"G0: key '{key}' missing or empty in docs/business-model.json"))

    # G3b: Extensibility & Integration Contracts
    if enabled("G3b"):
        ci = root / "docs/contracts-index.json"
        if not ci.is_file():
            rep.err(_msg(lang, "G3b: docs/contracts-index.json غير موجود", "G3b: docs/contracts-index.json missing"))
        else:
            cdata = _read_json_obj(ci, rep, lang)
            if cdata is not None:
                if not cdata.get("versioning_policy"):
                    rep.err(_msg(lang, "G3b: versioning_policy مفقود في docs/contracts-index.json", "G3b: versioning_policy missing in docs/contracts-index.json"))
                integs = cdata.get("integrations")
                if not cdata.get("standalone") and (not isinstance(integs, list) or not integs):
                    rep.err(_msg(lang, "G3b: integrations فارغ وstandalone غير مفعّل في docs/contracts-index.json", "G3b: integrations empty and standalone not true in docs/contracts-index.json"))
                elif isinstance(integs, list):
                    for idx, it in enumerate(integs):
                        if not isinstance(it, dict) or not all(k in it for k in ("name", "direction", "protocol", "timeout_ms", "retry_policy")):
                            rep.err(_msg(lang, f"G3b: عنصر تكامل رقم {idx} ناقص الحقول", f"G3b: integration #{idx} missing required keys"))
                        elif not isinstance(it.get("timeout_ms"), (int, float)) or it["timeout_ms"] <= 0:
                            rep.err(_msg(lang, f"G3b: timeout_ms يجب أن يكون > 0 للتكامل {it.get('name')}", f"G3b: timeout_ms must be > 0 for {it.get('name')}"))
                if profile in ("standard", "critical") and "RFC" not in str(cdata.get("error_format", "")).upper():
                    rep.err(_msg(lang, "G3b: error_format يجب أن يذكر RFC9457", "G3b: error_format must reference RFC9457"))

    # G4-UX: Research, IA, and SUS quantitative threshold
    if enabled("G4-UX") and has_ui:
        uxr = root / "docs/UX_RESEARCH.md"
        if not uxr.is_file():
            rep.err(_msg(lang, "G4-UX: docs/UX_RESEARCH.md غير موجود", "G4-UX: docs/UX_RESEARCH.md missing"))
        else:
            utxt = uxr.read_text(encoding="utf-8", errors="replace")
            if strict and re.search(r"\bTODO\b|\{\{", utxt):
                rep.err(_msg(lang, "G4-UX: docs/UX_RESEARCH.md يحتوي TODO", "G4-UX: docs/UX_RESEARCH.md contains TODO placeholders"))
            if _md_data_rows(utxt, r"Top Tasks|المهام الرئيسية") < 3:
                rep.err(_msg(lang, "G4-UX: جدول Top Tasks يتطلب ≥ 3 مهام", "G4-UX: Top Tasks table requires >= 3 tasks"))
            if not re.search(r"(Information Architecture|بنية المعلومات)", utxt, re.IGNORECASE):
                rep.err(_msg(lang, "G4-UX: قسم بنية المعلومات (IA) مفقود", "G4-UX: Information Architecture section missing"))
        if profile in ("standard", "critical"):
            uxm = root / "docs/ux-metrics.json"
            if not uxm.is_file():
                rep.err(_msg(lang, "G4-UX: docs/ux-metrics.json غير موجود", "G4-UX: docs/ux-metrics.json missing"))
            else:
                udata = _read_json_obj(uxm, rep, lang)
                if udata is not None:
                    sus = udata.get("sus_score")
                    if not isinstance(sus, (int, float)) or sus < 68 or sus > 100:
                        rep.err(_msg(lang, f"G4-UX: قيمة sus_score ({sus}) يجب أن تكون بين 68 و100", f"G4-UX: sus_score ({sus}) must be between 68 and 100"))
                    comp = udata.get("task_completion_pct")
                    if not isinstance(comp, (int, float)) or comp < 80:
                        rep.err(_msg(lang, f"G4-UX: task_completion_pct ({comp}) يجب أن يكون ≥ 80", f"G4-UX: task_completion_pct ({comp}) must be >= 80"))
                    min_p = 5 if profile == "critical" else 3
                    parts = udata.get("participants_count", 0)
                    if not isinstance(parts, int) or parts < min_p:
                        rep.err(_msg(lang, f"G4-UX: عدد المشاركين ({parts}) أقل من المطلوب ({min_p})", f"G4-UX: participants_count ({parts}) below required ({min_p})"))

    # G4-UI: Design tokens (WCAG contrast, font/touch, Core Web Vitals) & Interactive States
    if enabled("G4-UI") and has_ui:
        dt = root / "docs/design-tokens.json"
        if not dt.is_file():
            rep.err(_msg(lang, "G4-UI: docs/design-tokens.json غير موجود", "G4-UI: docs/design-tokens.json missing"))
        else:
            ddata = _read_json_obj(dt, rep, lang)
            if ddata is not None:
                pairs = (ddata.get("colors") or {}).get("pairs")
                if not isinstance(pairs, list) or not pairs:
                    rep.err(_msg(lang, "G4-UI: colors.pairs مفقود أو فارغ في design-tokens.json", "G4-UI: colors.pairs missing or empty in design-tokens.json"))
                else:
                    for pair in pairs:
                        if not isinstance(pair, dict):
                            continue
                        ratio = contrast_ratio(str(pair.get("fg", "")), str(pair.get("bg", "")))
                        kind = str(pair.get("kind", "normal")).lower()
                        min_r = 3.0 if kind in ("large", "ui") else 4.5
                        if ratio is None or ratio < min_r:
                            rep.err(_msg(lang, f"G4-UI: تباين اللون '{pair.get('name')}' ({ratio and round(ratio, 2)}) أقل من WCAG {min_r}:1", f"G4-UI: contrast for '{pair.get('name')}' ({ratio and round(ratio, 2)}) below WCAG {min_r}:1"))
                typo = ddata.get("typography") or {}
                if not isinstance(typo.get("body_font_px"), (int, float)) or typo["body_font_px"] < 16:
                    rep.err(_msg(lang, "G4-UI: body_font_px يجب أن يكون ≥ 16", "G4-UI: body_font_px must be >= 16"))
                tt = ddata.get("touch_target_px")
                if not isinstance(tt, (int, float)) or tt < 24:
                    rep.err(_msg(lang, "G4-UI: touch_target_px يجب أن يكون ≥ 24", "G4-UI: touch_target_px must be >= 24"))
                if profile in ("standard", "critical"):
                    b = ddata.get("budgets") or {}
                    if not isinstance(b.get("lcp_max_ms"), (int, float)) or b["lcp_max_ms"] > 2500:
                        rep.err(_msg(lang, "G4-UI: budgets.lcp_max_ms يجب أن يكون ≤ 2500", "G4-UI: budgets.lcp_max_ms must be <= 2500"))
                    if not isinstance(b.get("inp_max_ms"), (int, float)) or b["inp_max_ms"] > 200:
                        rep.err(_msg(lang, "G4-UI: budgets.inp_max_ms يجب أن يكون ≤ 200", "G4-UI: budgets.inp_max_ms must be <= 200"))
                    if not isinstance(b.get("cls_max"), (int, float)) or b["cls_max"] > 0.1:
                        rep.err(_msg(lang, "G4-UI: budgets.cls_max يجب أن يكون ≤ 0.1", "G4-UI: budgets.cls_max must be <= 0.1"))
        uispec = root / "docs/UX_UI_SPEC.md"
        if not uispec.is_file():
            rep.err(_msg(lang, "G4-UI: docs/UX_UI_SPEC.md غير موجود", "G4-UI: docs/UX_UI_SPEC.md missing"))

    # G5b: Conditional Layer Implementation (Backend / Frontend / Real Database)
    if enabled("G5b"):
        if has_be:
            oa = root / "docs/openapi.json"
            if not oa.is_file():
                rep.err(_msg(lang, "G5b: docs/openapi.json غير موجود مع تفعيل has_backend", "G5b: docs/openapi.json missing while has_backend is enabled"))
            else:
                odata = _read_json_obj(oa, rep, lang)
                if odata is not None:
                    if not str(odata.get("openapi", "")).startswith("3."):
                        rep.err(_msg(lang, "G5b: حقل openapi يجب أن يبدأ بـ 3.", "G5b: openapi version must start with '3.'"))
                    paths = odata.get("paths") or {}
                    if not isinstance(paths, dict) or not paths:
                        rep.err(_msg(lang, "G5b: كائن paths في docs/openapi.json فارغ", "G5b: paths in docs/openapi.json must be non-empty"))
                    sec = ((odata.get("components") or {}).get("securitySchemes")) or {}
                    if not sec:
                        rep.err(_msg(lang, "G5b: components.securitySchemes مفقود في docs/openapi.json", "G5b: components.securitySchemes missing in docs/openapi.json"))
        if has_fe:
            fb = root / "docs/frontend-budget.json"
            if not fb.is_file():
                rep.err(_msg(lang, "G5b: docs/frontend-budget.json غير موجود مع تفعيل has_frontend", "G5b: docs/frontend-budget.json missing while has_frontend is enabled"))
            else:
                fdata = _read_json_obj(fb, rep, lang)
                if fdata is not None:
                    browsers = fdata.get("browsers") or []
                    if not isinstance(browsers, list) or len(browsers) < 2:
                        rep.err(_msg(lang, "G5b: frontend-budget.json يتطلب ≥ 2 متصفحات", "G5b: frontend-budget.json requires >= 2 browsers"))
                    mx, meas = fdata.get("max_initial_bundle_kb"), fdata.get("measured_initial_bundle_kb")
                    if not isinstance(mx, (int, float)) or not isinstance(meas, (int, float)) or meas > mx:
                        rep.err(_msg(lang, "G5b: حجم حزمة الواجهة المقاس يتجاوز السقف المعلن", "G5b: measured_initial_bundle_kb exceeds max_initial_bundle_kb"))
        if has_db:
            mig_dirs = [root / d for d in ("migrations", "alembic/versions", "prisma/migrations") if (root / d).is_dir()]
            has_mig = any(any(p.is_file() for p in md.rglob("*")) for md in mig_dirs)
            if not has_mig:
                rep.err(_msg(lang, "G5b: مجلد migrations/ فارغ أو غير موجود مع تفعيل has_database", "G5b: migrations/ missing or empty while has_database is enabled"))
            if profile in ("standard", "critical") and not (root / "docs/DB_PERFORMANCE.md").is_file():
                rep.err(_msg(lang, "G5b: docs/DB_PERFORMANCE.md مطلوب لـ Standard/Critical", "G5b: docs/DB_PERFORMANCE.md required for Standard/Critical"))

    # G5c: System Understanding (Structure Map, System Guide, Glossary, Public Docstrings)
    if enabled("G5c"):
        smap = root / "docs/STRUCTURE_MAP.md"
        sguide = root / "docs/SYSTEM_GUIDE.md"
        gloss = root / "docs/GLOSSARY.md"
        if not smap.is_file():
            rep.err(_msg(lang, "G5c: docs/STRUCTURE_MAP.md غير موجود", "G5c: docs/STRUCTURE_MAP.md missing"))
        else:
            map_text = smap.read_text(encoding="utf-8", errors="replace")
            is_mes_repo = (root / "mes_cli").is_dir() and (root / "starter").is_dir()
            source_files: list[Path] = []
            for p in sorted(root.rglob("*")):
                if not p.is_file() or p.suffix.lower() not in SOURCE_EXTS:
                    continue
                rel = p.relative_to(root)
                if any(part in SOURCE_SKIP_DIRS for part in rel.parts):
                    continue
                rel_posix = rel.as_posix()
                if not is_mes_repo and rel_posix in MES_TOOLING_SCRIPTS:
                    continue
                source_files.append(p)
            for sf in source_files:
                rel_s = sf.relative_to(root).as_posix()
                if rel_s not in map_text and sf.name not in map_text:
                    rep.err(_msg(lang, f"G5c: الملف الرئيسي '{rel_s}' غير مذكور في docs/STRUCTURE_MAP.md", f"G5c: primary source file '{rel_s}' not listed in docs/STRUCTURE_MAP.md"))
                if sf.suffix.lower() == ".py":
                    try:
                        tree = ast.parse(sf.read_text(encoding="utf-8", errors="replace"))
                        for node in tree.body:
                            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
                                if ast.get_docstring(node) is None:
                                    rep.err(_msg(lang, f"G5c: الدالة/الصنف العام '{node.name}' في {rel_s} بلا docstring", f"G5c: public symbol '{node.name}' in {rel_s} lacks a docstring"))
                    except SyntaxError as exc:
                        rep.err(_msg(lang, f"G5c: خطأ نحوي في {rel_s}: {exc}", f"G5c: syntax error in {rel_s}: {exc}"))
        if not sguide.is_file():
            rep.err(_msg(lang, "G5c: docs/SYSTEM_GUIDE.md غير موجود", "G5c: docs/SYSTEM_GUIDE.md missing"))
        else:
            sg_txt = sguide.read_text(encoding="utf-8", errors="replace")
            if strict and re.search(r"\bTODO\b|\{\{", sg_txt):
                rep.err(_msg(lang, "G5c: docs/SYSTEM_GUIDE.md يحتوي TODO", "G5c: docs/SYSTEM_GUIDE.md contains TODO placeholders"))
            for kw_pat, label_ar, label_en in [
                (r"(Tech Choice|Stack Rationale|اختيار اللغة|اختيار التقنيات)", "قسم شرح اختيار اللغة والتقنيات", "Tech/language choice section"),
                (r"(Runtime Flow|Execution Flow|تدفق التشغيل)", "قسم تدفق التشغيل", "Runtime flow section"),
                (r"(Quick Run|Zero-to-Run|التشغيل من الصفر)", "قسم التشغيل من الصفر بأمر واحد", "Zero-to-run command section"),
            ]:
                if not re.search(kw_pat, sg_txt, re.IGNORECASE):
                    rep.err(_msg(lang, f"G5c: {label_ar} مفقود في docs/SYSTEM_GUIDE.md", f"G5c: {label_en} missing in docs/SYSTEM_GUIDE.md"))
        if not gloss.is_file():
            rep.err(_msg(lang, "G5c: docs/GLOSSARY.md غير موجود", "G5c: docs/GLOSSARY.md missing"))

    # G8b: Commercial Handover & Post-Launch Analytics
    if enabled("G8b"):
        hm = root / "docs/handover-manifest.json"
        if not hm.is_file():
            rep.err(_msg(lang, "G8b: docs/handover-manifest.json غير موجود", "G8b: docs/handover-manifest.json missing"))
        else:
            hdata = _read_json_obj(hm, rep, lang)
            if hdata is not None:
                ug_rel = str(hdata.get("user_guide_path", "")).strip()
                if not ug_rel or not (root / ug_rel).is_file():
                    rep.err(_msg(lang, f"G8b: user_guide_path غير موجود فعلياً: '{ug_rel}'", f"G8b: user_guide_path does not resolve to an existing file: '{ug_rel}'"))
                for key in ("repo_and_env_guide", "license", "support_contact"):
                    if not hdata.get(key):
                        rep.err(_msg(lang, f"G8b: المفتاح '{key}' مفقود في handover-manifest.json", f"G8b: key '{key}' missing in handover-manifest.json"))
                if profile in ("standard", "critical"):
                    if not hdata.get("license_inventory"):
                        rep.err(_msg(lang, "G8b: license_inventory مفقود لـ Standard/Critical", "G8b: license_inventory missing for Standard/Critical"))
                    an = hdata.get("analytics") or {}
                    metrics = an.get("metrics") or []
                    if not isinstance(metrics, list) or len(metrics) < 3 or an.get("privacy_reviewed") is not True:
                        rep.err(_msg(lang, "G8b: analytics.metrics (<3) أو privacy_reviewed غير مكتمل", "G8b: analytics requires >= 3 metrics and privacy_reviewed=true"))
        if profile in ("standard", "critical"):
            ch = root / "docs/COMMERCIAL_HANDOVER.md"
            if not ch.is_file():
                rep.err(_msg(lang, "G8b: docs/COMMERCIAL_HANDOVER.md غير موجود", "G8b: docs/COMMERCIAL_HANDOVER.md missing"))
            else:
                ch_txt = ch.read_text(encoding="utf-8", errors="replace")
                if not ("خارج نطاق MES" in ch_txt or "outside mes scope" in ch_txt.lower() or "does not certify legal compliance" in ch_txt.lower() or "لا يثبت امتثالاً قانونياً" in ch_txt):
                    rep.err(_msg(lang, "G8b: عبارة إخلاء الامتثال القانوني مطلوبة في docs/COMMERCIAL_HANDOVER.md", "G8b: legal compliance disclaimer missing in docs/COMMERCIAL_HANDOVER.md"))


def check_test_plan(root: Path, rep: Report, profile: str, current_gate: str, strict: bool, lang: str, cfg: dict[str, str]) -> None:
    """Validate adaptive test-plan.json against system_type, agent_capabilities, and G6 evidence/handoff rules."""
    tp_path, _ = _read_test_plan(root)
    ver_str = cfg.get("mes_version", "3.0.0").strip()
    is_v36_plus = tuple(int(x) for x in re.findall(r"\d+", ver_str)[:2] or [3, 0]) >= (3, 6)
    g6_reached = reached(current_gate, "G6")
    if tp_path is None:
        if g6_reached and is_v36_plus and profile in ("standard", "critical"):
            rep.err(_msg(lang, "G6: ملف خطة الاختبار التكيفية test-plan.json مفقود", "G6: adaptive test-plan.json is missing for Standard/Critical"))
        return

    tp = _read_json_obj(tp_path, rep, lang)
    if tp is None:
        return
    matrix = load_testing_matrix(root)
    sys_types = dict(matrix.get("system_types") or {})
    custom_types = tp.get("custom_system_types")
    if isinstance(custom_types, dict):
        sys_types.update(custom_types)
    sys_type = str(tp.get("system_type", "")).strip()
    if sys_type not in sys_types:
        rep.err(_msg(lang, f"test-plan: نوع النظام '{sys_type}' غير معرف في مصفوفة الاختبار", f"test-plan: unknown system_type '{sys_type}'"))
        return

    caps_raw = tp.get("agent_capabilities")
    if not isinstance(caps_raw, list) or not all(isinstance(c, str) for c in caps_raw):
        rep.err(_msg(lang, "test-plan: الحقل agent_capabilities يجب أن يكون قائمة نصية مصرّح بها يدوياً", "test-plan: agent_capabilities must be a list of declared capability strings"))
        return
    declared_caps = {c.strip().lower() for c in caps_raw if c.strip()}

    sys_spec = sys_types[sys_type]
    mandatory = list(sys_spec.get("mandatory_standard") or [])
    if profile == "critical":
        for m_id in sys_spec.get("mandatory_critical") or []:
            if m_id not in mandatory:
                mandatory.append(m_id)
    roles_raw = tp.get("roles_count", 0)
    has_roles = bool(tp.get("has_roles")) or (isinstance(roles_raw, int) and roles_raw > 1)
    if has_roles:
        for r_id in sys_spec.get("conditional_roles_mandatory") or []:
            if r_id not in mandatory:
                mandatory.append(r_id)
    mandatory_set = set(mandatory)

    na_reasons = dict(sys_spec.get("not_applicable") or {})
    type_meta = {t["id"]: t for t in (matrix.get("test_types") or []) if isinstance(t, dict) and "id" in t}
    tests_obj = tp.get("tests")
    if not isinstance(tests_obj, dict):
        rep.err(_msg(lang, "test-plan: الكائن 'tests' مطلوب في test-plan.json", "test-plan: 'tests' object is required in test-plan.json"))
        return

    # Explicitly record matrix-defined non-applicable test types with stated rationale
    for na_id, na_why in na_reasons.items():
        if na_id not in mandatory_set:
            rep.ok(_msg(lang, f"غير منطبق ({na_id}): {na_why}", f"Not applicable ({na_id}): {na_why}"))

    for tid, entry in tests_obj.items():
        if tid not in type_meta:
            rep.err(_msg(lang, f"test-plan: نوع اختبار غير معروف '{tid}'", f"test-plan: unknown test type '{tid}'"))
            continue
        if not isinstance(entry, dict):
            rep.err(_msg(lang, f"test-plan: إدخال '{tid}' يجب أن يكون كائن JSON", f"test-plan: test entry '{tid}' must be a JSON object"))
            continue
        status = str(entry.get("status", "applicable")).strip().lower()
        mode = str(entry.get("mode", "")).strip().lower()
        ev_ref = str(entry.get("evidence_ref", "")).strip()
        handoff = str(entry.get("handoff_note", "")).strip()
        reason = str(entry.get("reason", "")).strip()

        if status == "not_applicable":
            if tid in mandatory_set:
                rep.err(_msg(lang, f"test-plan: لا يمكن تعطيل نوع الاختبار الإلزامي '{tid}' لنظام '{sys_type}'", f"test-plan: mandatory test '{tid}' cannot be marked not_applicable for '{sys_type}'"))
            elif not reason:
                rep.err(_msg(lang, f"test-plan: علامة not_applicable للنوع '{tid}' تتطلب ذكر سبب في 'reason'", f"test-plan: not_applicable for '{tid}' requires a non-empty reason"))
            elif tid not in na_reasons:
                rep.ok(_msg(lang, f"غير منطبق ({tid}): {reason}", f"Not applicable ({tid}): {reason}"))
            continue

        if mode not in ("agent", "manual"):
            rep.err(_msg(lang, f"test-plan: قيمة mode للنوع '{tid}' يجب أن تكون agent أو manual", f"test-plan: mode for '{tid}' must be 'agent' or 'manual'"))
            continue

        tmeta = type_meta[tid]
        caps_by_sys = tmeta.get("capabilities_by_system") or {}
        req_caps = caps_by_sys.get(sys_type, tmeta.get("required_capabilities") or [])
        if mode == "agent":
            for cap in req_caps:
                if cap.lower() not in declared_caps:
                    rep.err(_msg(
                        lang,
                        f"test-plan: الاختبار '{tid}' بوضع agent يتطلب قدرة '{cap}' غير مصرّح بها في agent_capabilities",
                        f"test-plan: test '{tid}' uses mode='agent' without declared '{cap}' in agent_capabilities",
                    ))
        elif mode == "manual":
            if not handoff:
                rep.err(_msg(lang, f"test-plan: الاختبار اليدوي '{tid}' يتطلب handoff_note واضحة", f"test-plan: manual test '{tid}' requires a non-empty handoff_note"))
            else:
                rep.warn(_msg(lang, f"تسليم يدوي للاختبار '{tid}': {handoff}", f"Manual test handoff for '{tid}': {handoff}"))

        if g6_reached:
            if not ev_ref and not handoff:
                rep.err(_msg(lang, f"G6: الاختبار المنطبق '{tid}' بلا evidence_ref وبلا handoff_note", f"G6: applicable test '{tid}' lacks both evidence_ref and handoff_note"))
            elif mode == "agent" and not ev_ref:
                rep.err(_msg(lang, f"G6: الاختبار '{tid}' (mode=agent) يتطلب evidence_ref", f"G6: agent test '{tid}' requires evidence_ref"))
            elif ev_ref and ("/" in ev_ref or ev_ref.endswith((".md", ".json", ".txt", ".xml"))) and not ev_ref.startswith(("http://", "https://")):
                if not (root / ev_ref).is_file():
                    rep.err(_msg(lang, f"G6: ملف الدليل المرجعي غير موجود للاختبار '{tid}': {ev_ref}", f"G6: evidence_ref file not found for '{tid}': {ev_ref}"))

    for req_id in mandatory:
        if req_id not in tests_obj:
            rep.err(_msg(lang, f"test-plan: نوع الاختبار الإلزامي '{req_id}' مفقود لنظام '{sys_type}' ({profile})", f"test-plan: mandatory test '{req_id}' missing for '{sys_type}' ({profile})"))

    # Block G6 closure if a recorded subprocess test-run failed
    tr_path = root / ".mes-artifacts" / "test-run.json"
    if g6_reached and tr_path.is_file():
        tr = _read_json_obj(tr_path, rep, lang)
        if tr is not None and (tr.get("status") != "passed" or tr.get("returncode", 1) != 0):
            rep.err(_msg(lang, f"G6: آخر تشغيل مسجل للاختبارات فاشل (returncode={tr.get('returncode')})", f"G6: latest recorded test-run failed (returncode={tr.get('returncode')})"))


def check_placeholders(root: Path, rep: Report, current_gate: str, strict: bool, lang: str) -> None:
    """Ensure core milestone artifacts contain no leftover TODO/template variables."""
    if gate_rank(current_gate) < gate_rank("G1"):
        return
    targets = {
        "G1": ["docs/PROJECT_BRIEF.md", "docs/PROJECT_STATUS.md"],
        "G2": ["docs/SRS.md"],
        "G3": ["docs/ARCHITECTURE.md"],
    }
    for g, files in targets.items():
        if not reached(current_gate, g):
            continue
        for rel in files:
            p = root / rel
            if p.exists() and re.search(r"\bTODO\b|\{\{", p.read_text(encoding="utf-8")):
                (rep.err if strict else rep.warn)(_msg(lang, f"{rel} يحتوي TODO/متغيرات غير مملوءة بعد تجاوز {g}", f"{rel} still contains TODO/unfilled placeholders after {g}"))
    cfg_text = (root / "mes.config.yml").read_text(encoding="utf-8")
    if re.search(r"^project_name:\s*TODO\s*$", cfg_text, re.M):
        (rep.err if strict else rep.warn)(_msg(lang, "project_name في mes.config.yml لا يزال TODO", "project_name in mes.config.yml is still TODO"))


ARCH_DECISION_KEYS = ("framework", "database", "auth", "deployment")

# Rule lifecycle: a rule introduced in one release is advisory (warning) until the release named
# here, then it becomes an error. The same shape serves every future rule, so a new check never
# breaks a build the day it ships (ESLint changes its recommended set only in major releases;
# Ruff ships new rules in opt-in preview first).
RULE_LIFECYCLE = {
    "arch-": ("3.7.0", "3.8.0"),
    "tokens-": ("3.7.0", "3.8.0"),
    "docs-sources-": ("3.7.0", "3.8.0"),
    "guardrails-": ("3.7.0", "3.8.0"),
}

# Gate items follow the same lifecycle: an unchecked item introduced in 3.7.0 is a warning until
# the project adopts 3.8.0, so upgrading MES never turns an existing project red overnight.
GATE_ITEM_LIFECYCLE = {
    "G3-10": ("3.7.0", "3.8.0"),
    "G4-UI-08": ("3.7.0", "3.8.0"),
    "G5-11": ("3.7.0", "3.8.0"),
    "G5-12": ("3.7.0", "3.8.0"),
    "G5-13": ("3.7.0", "3.8.0"),
    "G5-14": ("3.7.0", "3.8.0"),
    "G9-08": ("3.7.0", "3.8.0"),
}
DOC_SOURCE_MAX_AGE_DAYS = 180
TASK_REQUIRED_SECTIONS = ("context", "task", "constraints", "output shape")
GUARDRAIL_SECTION_PATTERNS = (
    (r"protected\s+paths?|المسارات\s+المحمية", "protected paths", "المسارات المحمية"),
    (r"approv(?:er|al)\s*owners?|approvers|جهات?\s+الموافقة|مالك\s+الموافقة", "approval owners", "جهات الموافقة"),
    (r"destructive", "destructive actions", "الأفعال المدمِّرة"),
)
PLACEHOLDER_VALUES = {"", "todo", "tbd", "undecided", "n/a", "..."}


def _finding(code: str, area: str, severity: str, ar: str, en: str) -> dict[str, str]:
    """Build one bilingual finding record shared by the validator and the CLI checks."""
    return {"code": code, "area": area, "severity": severity, "ar": ar, "en": en}


def _iso_date_ok(value: Any, max_age_days: int | None = None) -> tuple[bool, str]:
    """Return whether value is an ISO date and, when asked, how many days old it is."""
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value.strip()):
        return False, ""
    try:
        parsed = datetime.date.fromisoformat(value.strip())
    except ValueError:
        return False, ""
    age = (datetime.date.today() - parsed).days
    if max_age_days is not None and age > max_age_days:
        return False, str(age)
    return True, str(age)


def declared_runtime_dependencies(root: Path) -> list[str]:
    """Collect declared runtime dependency names from pyproject.toml, package.json, or requirements.txt."""
    raw_names: list[str] = []
    pyproject = root / "pyproject.toml"
    if pyproject.is_file():
        text = pyproject.read_text(encoding="utf-8", errors="replace")
        match = re.search(r"^dependencies\s*=\s*\[(.*?)\]", text, re.S | re.M)
        if match:
            raw_names.extend(re.findall(r"[\"']([^\"']+)[\"']", match.group(1)))
    package = root / "package.json"
    if package.is_file():
        try:
            pkg = json.loads(package.read_text(encoding="utf-8"))
            if isinstance(pkg, dict) and isinstance(pkg.get("dependencies"), dict):
                raw_names.extend(str(k) for k in pkg["dependencies"])
        except Exception:
            pass
    requirements = root / "requirements.txt"
    if requirements.is_file():
        for line in requirements.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line or line.startswith(("#", "-", "git+", "http")):
                continue
            raw_names.append(line)
    names: list[str] = []
    for raw in raw_names:
        base = re.split(r"[<>=!~;\[\s]", raw.strip(), 1)[0].strip().lower().replace("_", "-")
        if base and base not in names:
            names.append(base)
    return names


def version_tuple(value: str) -> tuple[int, ...]:
    """Return a comparable numeric tuple for a MES version string."""
    return tuple(int(x) for x in re.findall(r"\d+", str(value))[:3])


def _lifecycle_for(code: str) -> tuple[str, str] | None:
    """Return the (introduced, block_from) lifecycle for a rule code, if it has one."""
    for prefix, window in RULE_LIFECYCLE.items():
        if code.startswith(prefix):
            return window
    return None


def apply_rule_lifecycle(findings: list[dict[str, str]], project_version: str) -> list[dict[str, str]]:
    """Downgrade errors from rules the project has not yet adopted to advisory warnings."""
    current = version_tuple(project_version)
    out: list[dict[str, str]] = []
    for finding in findings:
        window = _lifecycle_for(finding.get("code", ""))
        if window and finding.get("severity") == "error":
            since, block_from = window
            if current < version_tuple(block_from):
                finding = dict(finding)
                finding["severity"] = "warn"
                finding["grace"] = f"advisory until v{block_from}"
                finding["en"] = f"{finding['en']} (advisory until v{block_from})"
                finding["ar"] = f"{finding['ar']} (تحذير حتى v{block_from})"
                finding["since"] = since
        out.append(finding)
    return out


def gate_item_is_advisory(item_id: str, cfg: dict[str, str]) -> tuple[str, str] | None:
    """Return (since, block_from) when a new gate item is still advisory for this project."""
    window = GATE_ITEM_LIFECYCLE.get(item_id)
    if not window:
        return None
    if version_tuple(cfg.get("mes_version", "3.0.0")) < version_tuple(window[1]):
        return window
    return None


def check_arch_decisions(root: Path) -> list[dict[str, str]]:
    """Validate docs/ARCHITECTURE_DECISIONS.json: framework, database, auth and deployment decided before code."""
    path = root / "docs" / "ARCHITECTURE_DECISIONS.json"
    if not path.is_file():
        return [_finding(
            "arch-missing", "architecture", "error",
            "G3: docs/ARCHITECTURE_DECISIONS.json غير موجود — قرارات framework/database/auth/deployment تُثبَّت قبل أول سطر كود",
            "G3: docs/ARCHITECTURE_DECISIONS.json is missing - framework/database/auth/deployment must be fixed before code",
        )]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [_finding("arch-json", "architecture", "error",
                         f"G3: JSON غير صالح في docs/ARCHITECTURE_DECISIONS.json: {exc}",
                         f"G3: invalid JSON in docs/ARCHITECTURE_DECISIONS.json: {exc}")]
    if not isinstance(data, dict) or not isinstance(data.get("decisions"), dict):
        return [_finding("arch-shape", "architecture", "error",
                         "G3: docs/ARCHITECTURE_DECISIONS.json يجب أن يحوي كائن `decisions`",
                         "G3: docs/ARCHITECTURE_DECISIONS.json must contain a `decisions` object")]
    decisions = data["decisions"]
    out: list[dict[str, str]] = []
    for key in ARCH_DECISION_KEYS:
        entry = decisions.get(key)
        if not isinstance(entry, dict):
            out.append(_finding(f"arch-{key}-missing", "architecture", "error",
                                f"G3: القرار `{key}` غير معلن في docs/ARCHITECTURE_DECISIONS.json",
                                f"G3: decision `{key}` is not declared in docs/ARCHITECTURE_DECISIONS.json"))
            continue
        status = str(entry.get("status", "decided")).strip().lower()
        if status == "deferred":
            if not str(entry.get("deferred_reason", "")).strip():
                out.append(_finding(f"arch-{key}-deferred", "architecture", "error",
                                    f"G3: القرار `{key}` مؤجل بلا سبب مذكور في `deferred_reason`",
                                    f"G3: decision `{key}` is deferred without a `deferred_reason`"))
            continue
        if status not in ("decided", "proposed"):
            out.append(_finding(f"arch-{key}-status", "architecture", "error",
                                f"G3: حالة القرار `{key}` غير صالحة '{status}' (decided أو deferred)",
                                f"G3: decision `{key}` has invalid status '{status}' (decided or deferred)"))
            continue
        if status == "proposed":
            out.append(_finding(f"arch-{key}-proposed", "architecture", "warn",
                                f"G3: القرار `{key}` ما زال `proposed` — يحتاج اعتماد إنسان قبل البناء عليه",
                                f"G3: decision `{key}` is still `proposed` - a human must approve it before code relies on it"))
        choice = str(entry.get("choice", "")).strip()
        if choice.lower() in PLACEHOLDER_VALUES:
            out.append(_finding(f"arch-{key}-choice", "architecture", "error",
                                f"G3: خيار `{key}` فارغ أو TODO", f"G3: decision `{key}` has an empty or TODO choice"))
        if len(str(entry.get("rationale", "")).strip()) < 20:
            out.append(_finding(f"arch-{key}-rationale", "architecture", "error",
                                f"G3: القرار `{key}` بلا مبرر كافٍ (`rationale` ≥ 20 حرفاً)",
                                f"G3: decision `{key}` needs a `rationale` of at least 20 characters"))
        if not str(entry.get("decided_by", "")).strip():
            out.append(_finding(f"arch-{key}-owner", "architecture", "error",
                                f"G3: القرار `{key}` بلا `decided_by` (من اعتمده؟)",
                                f"G3: decision `{key}` has no `decided_by` (who approved it?)"))
        if not _iso_date_ok(entry.get("decided_at"))[0]:
            out.append(_finding(f"arch-{key}-date", "architecture", "error",
                                f"G3: `decided_at` للقرار `{key}` يجب أن يكون تاريخاً ISO (YYYY-MM-DD)",
                                f"G3: decision `{key}` needs `decided_at` as an ISO date (YYYY-MM-DD)"))
    return out


def check_design_tokens_scale(root: Path) -> list[dict[str, str]]:
    """Validate the design-spec extras in design-tokens.json: spacing scale, radius and button states."""
    path = root / "docs" / "design-tokens.json"
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []
    if not isinstance(data, dict):
        return []
    out: list[dict[str, str]] = []
    spacing = data.get("spacing")
    scale = spacing.get("scale") if isinstance(spacing, dict) else None
    if not isinstance(scale, list) or len(scale) < 4 or not all(isinstance(x, (int, float)) for x in scale):
        out.append(_finding("tokens-spacing", "design-tokens", "error",
                            "G4-UI: `spacing.scale` مطلوب كقائمة ≥ 4 أرقام (سلم المسافات قبل أي شاشة)",
                            "G4-UI: `spacing.scale` must list at least 4 numeric steps (spacing before screens)"))
    elif scale != sorted(scale):
        out.append(_finding("tokens-spacing-order", "design-tokens", "error",
                            "G4-UI: `spacing.scale` يجب أن يكون تصاعدياً",
                            "G4-UI: `spacing.scale` must be ascending"))
    radius = data.get("radius")
    if not isinstance(radius, dict) or not radius:
        out.append(_finding("tokens-radius", "design-tokens", "error",
                            "G4-UI: `radius` مطلوب (حدود الزوايا) في design-tokens.json",
                            "G4-UI: `radius` (corner radii) is required in design-tokens.json"))
    components = data.get("components")
    buttons = components.get("buttons") if isinstance(components, dict) else None
    if not isinstance(buttons, dict) or not buttons:
        out.append(_finding("tokens-buttons", "design-tokens", "error",
                            "G4-UI: `components.buttons` مطلوب مع أنواع الزر وحالاته",
                            "G4-UI: `components.buttons` is required with button variants and states"))
    else:
        for variant, spec in buttons.items():
            states = spec.get("states") if isinstance(spec, dict) else None
            lowered = [str(s).strip().lower() for s in states] if isinstance(states, list) else []
            if "default" not in lowered or len(set(lowered)) < 4:
                out.append(_finding(f"tokens-button-{variant}", "design-tokens", "error",
                                    f"G4-UI: الزر `{variant}` يحتاج `default` و≥ 4 حالات (hover/focus-visible/disabled/loading)",
                                    f"G4-UI: button variant `{variant}` needs `default` plus at least 4 states (hover/focus-visible/disabled/loading)"))
    return out


def check_doc_sources(root: Path) -> list[dict[str, str]]:
    """Validate docs/doc-sources.json: every declared dependency has a current documentation source."""
    path = root / "docs" / "doc-sources.json"
    if not path.is_file():
        return [_finding(
            "docs-sources-missing", "doc-sources", "error",
            "G5: docs/doc-sources.json غير موجود — الوكيل يحتاج مصدر الوثائق الحالي لكل اعتمادية بدل ذاكرة النموذج",
            "G5: docs/doc-sources.json is missing - the agent needs a current doc source per dependency instead of model memory",
        )]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [_finding("docs-sources-json", "doc-sources", "error",
                         f"G5: JSON غير صالح في docs/doc-sources.json: {exc}",
                         f"G5: invalid JSON in docs/doc-sources.json: {exc}")]
    if not isinstance(data, dict) or not isinstance(data.get("sources"), list):
        return [_finding("docs-sources-shape", "doc-sources", "error",
                         "G5: docs/doc-sources.json يجب أن يحوي قائمة `sources`",
                         "G5: docs/doc-sources.json must contain a `sources` list")]
    out: list[dict[str, str]] = []
    covered: list[str] = []
    for idx, entry in enumerate(data["sources"]):
        if not isinstance(entry, dict):
            out.append(_finding(f"docs-sources-entry-{idx}", "doc-sources", "error",
                                f"G5: العنصر {idx} في `sources` ليس كائناً",
                                f"G5: `sources` entry {idx} is not an object"))
            continue
        name = str(entry.get("name", "")).strip().lower().replace("_", "-")
        if name:
            covered.append(name)
        else:
            out.append(_finding(f"docs-sources-name-{idx}", "doc-sources", "error",
                                f"G5: العنصر {idx} بلا `name`", f"G5: `sources` entry {idx} has no `name`"))
        url = str(entry.get("docs_url", "")).strip()
        if not url.startswith(("https://", "http://")):
            out.append(_finding(f"docs-sources-url-{idx}", "doc-sources", "error",
                                f"G5: المصدر `{name or idx}` بلا `docs_url` صالح",
                                f"G5: source `{name or idx}` has no valid `docs_url`"))
        if not str(entry.get("version", "")).strip():
            out.append(_finding(f"docs-sources-version-{idx}", "doc-sources", "error",
                                f"G5: المصدر `{name or idx}` بلا `version` (أي إصدار وثائقه؟)",
                                f"G5: source `{name or idx}` has no `version` (which release do the docs describe?)"))
        fresh, age = _iso_date_ok(entry.get("checked_at"), DOC_SOURCE_MAX_AGE_DAYS)
        if not fresh:
            if age:
                out.append(_finding(f"docs-sources-stale-{idx}", "doc-sources", "warn",
                                    f"G5: المصدر `{name or idx}` قديم ({age} يوماً) — أعد التحقق من الوثائق الحالية",
                                    f"G5: source `{name or idx}` is {age} days old - re-check the current docs"))
            else:
                out.append(_finding(f"docs-sources-date-{idx}", "doc-sources", "error",
                                    f"G5: `checked_at` للمصدر `{name or idx}` يجب أن يكون تاريخاً ISO",
                                    f"G5: source `{name or idx}` needs `checked_at` as an ISO date"))
    declared = declared_runtime_dependencies(root)
    missing = [d for d in declared if d not in covered]
    if missing:
        listed = ", ".join(missing[:8]) + ("…" if len(missing) > 8 else "")
        out.append(_finding("docs-sources-coverage", "doc-sources", "error",
                            f"G5: اعتماديات بلا مصدر وثائق في docs/doc-sources.json: {listed}",
                            f"G5: dependencies without a doc source in docs/doc-sources.json: {listed}"))
    return out


def check_guardrails_doc(root: Path) -> list[dict[str, str]]:
    """Validate docs/GUARDRAILS.md: protected paths, approval owners and destructive actions are declared."""
    path = root / "docs" / "GUARDRAILS.md"
    if not path.is_file():
        return [_finding(
            "guardrails-missing", "guardrails", "error",
            "G5: docs/GUARDRAILS.md غير موجود — المسارات المحمية وجهات الموافقة والأفعال المدمِّرة يجب أن تكون معلنة",
            "G5: docs/GUARDRAILS.md is missing - protected paths, approval owners and destructive actions must be declared",
        )]
    text = path.read_text(encoding="utf-8", errors="replace")
    out: list[dict[str, str]] = []
    for pattern, label_en, label_ar in GUARDRAIL_SECTION_PATTERNS:
        if not re.search(pattern, text, re.IGNORECASE):
            out.append(_finding(f"guardrails-{label_en.replace(' ', '-')}", "guardrails", "error",
                                f"G5: قسم «{label_ar}» مفقود في docs/GUARDRAILS.md",
                                f"G5: '{label_en}' section missing in docs/GUARDRAILS.md"))
    if "mes guard" not in text:
        out.append(_finding("guardrails-command", "guardrails", "error",
                            "G5: docs/GUARDRAILS.md يجب أن يذكر أوامر `mes guard` التي تفرض السياسة",
                            "G5: docs/GUARDRAILS.md must reference the `mes guard` commands that enforce the policy"))
    return out


def check_task_briefs(root: Path) -> list[dict[str, str]]:
    """Validate structured task briefs in .mes-artifacts/tasks/ (Context, Task, Constraints, Output shape)."""
    tasks_dir = root / ".mes-artifacts" / "tasks"
    if not tasks_dir.is_dir():
        return []
    out: list[dict[str, str]] = []
    for task_file in sorted(tasks_dir.glob("TASK-*.md")):
        text = task_file.read_text(encoding="utf-8", errors="replace")
        sections: dict[str, str] = {}
        current = ""
        for line in text.splitlines():
            if line.startswith("## "):
                current = line[3:].strip().lower()
                sections[current] = ""
            elif current:
                sections[current] += line + "\n"
        for required in TASK_REQUIRED_SECTIONS:
            body = sections.get(required, "").strip()
            if not body or body.lower() in PLACEHOLDER_VALUES:
                out.append(_finding(f"task-{task_file.stem}-{required.replace(' ', '-')}", "tasks", "warn",
                                    f"مهمة {task_file.stem}: القسم «{required}» فارغ أو مفقود — استخدم `mes task new`",
                                    f"task {task_file.stem}: section '{required}' is empty or missing - use `mes task new`"))
    return out


def collect_v37_findings(root: Path, profile: str, current_gate: str, cfg: dict[str, str]) -> list[dict[str, str]]:
    """Collect v3.7 guardrail findings for the gates the project has reached."""
    version = cfg.get("mes_version", "3.0.0").strip()
    numbers = [int(x) for x in re.findall(r"\d+", version)[:2]]
    if tuple(numbers or [3, 0]) < (3, 7):
        return []
    has_ui = cfg.get("has_ui", "true").lower() != "false"
    findings: list[dict[str, str]] = []
    if reached(current_gate, "G3"):
        findings.extend(check_arch_decisions(root))
    if reached(current_gate, "G4-UI") and has_ui:
        findings.extend(check_design_tokens_scale(root))
    if reached(current_gate, "G5"):
        # G5-11 is an [S C] gate item: current doc sources are required for standard and critical
        # projects whether or not they ship an AI component, plus for any project that declares one.
        if profile in ("standard", "critical") or cfg.get("has_ai_components", "false").lower() == "true":
            findings.extend(check_doc_sources(root))
        if profile in ("standard", "critical"):
            findings.extend(check_guardrails_doc(root))
        findings.extend(check_task_briefs(root))
    return apply_rule_lifecycle(findings, version)


def check_v37_guardrails(root: Path, rep: Report, profile: str, current_gate: str, strict: bool, lang: str, cfg: dict[str, str]) -> None:
    """Report v3.7 guardrail findings (up-front blueprint, current docs, approvals) through the Report."""
    for finding in collect_v37_findings(root, profile, current_gate, cfg):
        text = _msg(lang, finding["ar"], finding["en"])
        grace = bool(finding.get("grace"))
        if finding.get("severity") == "error" or (strict and finding.get("severity") == "warn" and not grace):
            rep.err(text)
        else:
            rep.warn(text)


def validate_project(root: Path, strict: bool = False, template: bool = False) -> tuple[int, Report, str, str]:
    """Run all MES validation checks and return (exit_code, Report, profile, current_gate)."""
    root = root.resolve()
    rep = Report()
    cfg_path = root / "mes.config.yml"
    if not cfg_path.exists():
        rep.err(f"mes.config.yml not found in {root}")
        return 2, rep, "standard", "none"
    cfg = parse_config(cfg_path)
    profile, current_gate, lang = check_config(cfg, rep)
    check_files(root, rep, profile, template, lang)
    check_links(root, rep, lang)
    if not template:
        check_traceability(root, rep, current_gate, strict, lang)
        check_gates(root, rep, profile, current_gate, strict, lang, cfg)
        check_extended_gates(root, rep, profile, current_gate, strict, lang, cfg)
        check_v37_guardrails(root, rep, profile, current_gate, strict, lang, cfg)
        check_test_plan(root, rep, profile, current_gate, strict, lang, cfg)
        check_placeholders(root, rep, current_gate, strict, lang)
    return (1 if rep.errors else 0), rep, profile, current_gate


def main(argv: list[str]) -> int:
    """CLI entrypoint for mes_validate."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="MES v3 validator")
    ap.add_argument("--root", default=".", help="Project root directory")
    ap.add_argument("--strict", action="store_true", help="Treat warnings as errors")
    ap.add_argument("--template", action="store_true", help="MES framework template mode: skip live project state checks")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    code, rep, profile, current_gate = validate_project(root, strict=a.strict, template=a.template)
    if code == 2:
        print(rep.errors[0], file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps({"errors": rep.errors, "warnings": rep.warnings, "ok": rep.info, "profile": profile, "gate": current_gate}, ensure_ascii=False, indent=2))
    else:
        for m in rep.info:
            print(f"✔ {m}")
        for m in rep.warnings:
            print(f"⚠ {m}")
        for m in rep.errors:
            print(f"✘ {m}")
        lang_mode = parse_config(root / "mes.config.yml").get("primary_language", "ar").lower()
        if lang_mode == "en":
            print(f"\nResult: {len(rep.errors)} errors, {len(rep.warnings)} warnings — profile={profile} gate={current_gate}")
        elif lang_mode == "ar":
            print(f"\nالنتيجة: {len(rep.errors)} أخطاء، {len(rep.warnings)} تحذيرات — profile={profile} gate={current_gate}")
        else:
            print(f"\nResult / النتيجة: {len(rep.errors)} errors, {len(rep.warnings)} warnings — profile={profile} gate={current_gate}")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
