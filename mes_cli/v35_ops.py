# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT

"""MES v3.5.0 extensions: gate outcomes, signed receipts, offline verify, fail-to-pass bugfix, and drift analyzer."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mes_cli import validate as mes_validate

GATE_OUTCOMES = ("VERIFIED", "PARTIAL", "ACCEPTED-RISK")
BUG_SEVERITIES = ("S1", "S2", "S3", "S4")

AI_CODE_RE = re.compile(
    r"(?:^|\s)(?:import\s+(?:openai|anthropic)|from\s+(?:openai|anthropic|google\.genai)|generativelanguage\.googleapis\.com|mcpServers)",
    re.MULTILINE,
)
PII_CODE_RE = re.compile(r"\b(?:national_id|passport_no|passport_number|iban|date_of_birth|ssn)\b", re.IGNORECASE)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _git_head(root: Path) -> str | None:
    git_exe = shutil.which("git")
    if not git_exe or not (root / ".git").exists():
        return None
    proc = subprocess.run([git_exe, "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, shell=False)
    return proc.stdout.strip() if proc.returncode == 0 else None


def _collect_governed_hashes(root: Path) -> dict[str, str]:
    candidates = [
        root / "mes.config.yml",
        root / "checklists" / "QUALITY_GATES.md",
        root / "docs" / "SRS.md",
        root / "docs" / "TRACEABILITY_MATRIX.md",
        root / "docs" / "PROJECT_STATUS.md",
        root / "docs" / "DISCOVERY.md",
        root / "docs" / "business-model.json",
        root / "docs" / "contracts-index.json",
        root / "docs" / "UX_RESEARCH.md",
        root / "docs" / "ux-metrics.json",
        root / "docs" / "design-tokens.json",
        root / "docs" / "UX_UI_SPEC.md",
        root / "docs" / "openapi.json",
        root / "docs" / "frontend-budget.json",
        root / "docs" / "DB_PERFORMANCE.md",
        root / "docs" / "STRUCTURE_MAP.md",
        root / "docs" / "SYSTEM_GUIDE.md",
        root / "docs" / "GLOSSARY.md",
        root / "docs" / "handover-manifest.json",
        root / "docs" / "COMMERCIAL_HANDOVER.md",
        root / "docs" / "USER_GUIDE.md",
        root / "test-plan.json",
        root / "docs" / "test-results.json",
        root / ".mes-artifacts" / "test-run.json",
    ]
    specs_dir = root / "docs" / "specs"
    if specs_dir.is_dir():
        candidates.extend(sorted(p for p in specs_dir.glob("*.md") if p.is_file()))
    hashes: dict[str, str] = {}
    for p in candidates:
        if p.is_file():
            hashes[p.relative_to(root).as_posix()] = _sha256_bytes(p.read_bytes())
    return hashes


def _sign_payload_ssh(payload_hash: str, sign_key: Path) -> str:
    ssh_keygen = shutil.which("ssh-keygen")
    if not ssh_keygen:
        raise RuntimeError("ssh-keygen is required for --sign-key SSH signatures.")
    if not sign_key.is_file():
        raise RuntimeError(f"Signing key not found: {sign_key}")
    with tempfile.TemporaryDirectory() as td:
        msg_file = Path(td) / "receipt.sha256"
        msg_file.write_text(payload_hash + "\n", encoding="utf-8")
        proc = subprocess.run(
            [ssh_keygen, "-Y", "sign", "-f", str(sign_key), "-n", "mes-receipt", str(msg_file)],
            capture_output=True, text=True, shell=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"ssh-keygen sign failed: {proc.stderr.strip() or proc.stdout.strip()}")
        sig_file = Path(str(msg_file) + ".sig")
        return sig_file.read_text(encoding="utf-8")


def _verify_payload_ssh(payload_hash: str, sig_text: str, allowed_signers: Path, signer_identity: str = "*") -> bool:
    ssh_keygen = shutil.which("ssh-keygen")
    if not ssh_keygen or not allowed_signers.is_file():
        return False
    identities: list[str] = []
    if signer_identity != "*":
        identities.append(signer_identity)
    for ln in allowed_signers.read_text(encoding="utf-8", errors="replace").splitlines():
        s = ln.strip()
        if s and not s.startswith("#"):
            identities.append(s.split()[0])
    with tempfile.TemporaryDirectory() as td:
        sig_file = Path(td) / "receipt.sha256.sig"
        sig_file.write_text(sig_text, encoding="utf-8")
        for ident in dict.fromkeys(identities):
            proc = subprocess.run(
                [ssh_keygen, "-Y", "verify", "-f", str(allowed_signers), "-I", ident, "-n", "mes-receipt", "-s", str(sig_file)],
                input=payload_hash + "\n", capture_output=True, text=True, shell=False,
            )
            if proc.returncode == 0:
                return True
    return False


def write_gate_receipt(
    root: Path,
    target_id: str,
    outcome: str = "VERIFIED",
    reason: str | None = None,
    sign_key: Path | None = None,
    record_type: str = "gate",
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Write a hash-chained (and optionally SSH-signed) MES gate or bugfix receipt."""
    root = root.resolve()
    out_upper = outcome.upper()
    if out_upper not in GATE_OUTCOMES:
        raise ValueError(f"Invalid outcome '{outcome}'. Choose one of: {', '.join(GATE_OUTCOMES)}.")
    if out_upper == "ACCEPTED-RISK" and not (reason and reason.strip()):
        raise ValueError("--reason is mandatory when outcome is ACCEPTED-RISK.")

    receipts_dir = root / ".mes-artifacts" / "receipts"
    receipts_dir.mkdir(parents=True, exist_ok=True)
    chain_path = receipts_dir / "chain.jsonl"

    prev_hash = "GENESIS"
    if chain_path.is_file():
        lines = [ln for ln in chain_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if lines:
            prev_hash = json.loads(lines[-1]).get("receipt_sha256", "GENESIS")

    payload: dict[str, Any] = {
        "schema": "mes-receipt/v1",
        "record_type": record_type,
        "target_id": target_id,
        "outcome": out_upper,
        "reason": reason.strip() if reason else None,
        "issued_at": datetime.now(timezone.utc).isoformat(),
        "git_head": _git_head(root),
        "prev_receipt_sha256": prev_hash,
        "files_sha256": _collect_governed_hashes(root),
    }
    if extra:
        payload["details"] = extra

    receipt_hash = _sha256_bytes(_canonical_json(payload).encode("utf-8"))
    receipt_doc = dict(payload)
    receipt_doc["receipt_sha256"] = receipt_hash
    if sign_key is not None:
        receipt_doc["ssh_signature"] = _sign_payload_ssh(receipt_hash, sign_key)

    receipt_file = receipts_dir / f"{target_id}.json"
    receipt_file.write_text(json.dumps(receipt_doc, indent=2, ensure_ascii=False), encoding="utf-8")
    with chain_path.open("a", encoding="utf-8") as cf:
        cf.write(json.dumps({"target_id": target_id, "record_type": record_type, "outcome": out_upper, "receipt_sha256": receipt_hash}) + "\n")

    return {"receipt_path": str(receipt_file), "receipt_sha256": receipt_hash, "outcome": out_upper}


def verify_receipts(
    root: Path,
    target: str | None = None,
    allowed_signers: Path | None = None,
) -> tuple[int, dict[str, Any]]:
    """Verify SHA-256 chain integrity, post-signoff file drift, and optional SSH signatures offline."""
    root = root.resolve()
    receipts_dir = root / ".mes-artifacts" / "receipts"
    if not receipts_dir.is_dir():
        return 1, {"status": "MISSING", "verified": False, "message": "No receipts directory found.", "receipts": []}

    chain_path = receipts_dir / "chain.jsonl"
    chain_entries: list[dict[str, Any]] = []
    if chain_path.is_file():
        for ln in chain_path.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                chain_entries.append(json.loads(ln))

    expected_prev: dict[str, str] = {}
    prev = "GENESIS"
    latest_gate_target: str | None = None
    for entry in chain_entries:
        tid = entry.get("target_id")
        if tid:
            expected_prev[tid] = prev
            if entry.get("record_type", "gate") == "gate":
                latest_gate_target = tid
        prev = entry.get("receipt_sha256", prev)

    if target:
        cand = receipts_dir / f"{target}.json"
        files = [cand] if cand.is_file() else []
    else:
        files = sorted(p for p in receipts_dir.glob("*.json") if p.is_file())

    if not files:
        return 1, {"status": "MISSING", "verified": False, "message": f"No matching receipts found for '{target or '*'}'.", "receipts": []}

    current_hashes = _collect_governed_hashes(root)
    results: list[dict[str, Any]] = []
    overall_ok = True
    any_partial = False
    any_accepted = False

    for rf in files:
        doc = json.loads(rf.read_text(encoding="utf-8"))
        recorded_hash = doc.get("receipt_sha256", "")
        ssh_sig = doc.get("ssh_signature")
        core = {k: v for k, v in doc.items() if k not in ("receipt_sha256", "ssh_signature")}
        recomputed = _sha256_bytes(_canonical_json(core).encode("utf-8"))
        tid = doc.get("target_id", rf.stem)
        hash_ok = recomputed == recorded_hash
        chain_ok = (tid not in expected_prev) or (doc.get("prev_receipt_sha256") == expected_prev[tid])

        # Only enforce disk-file equality on the latest gate receipt (earlier gates legitimately change when later gates advance)
        drifted_files: list[str] = []
        check_disk = (doc.get("record_type") == "gate" and (latest_gate_target is None or tid == latest_gate_target))
        if check_disk:
            for rel, old_digest in (doc.get("files_sha256") or {}).items():
                if current_hashes.get(rel) != old_digest:
                    drifted_files.append(rel)

        sig_ok: bool | None = None
        if allowed_signers is not None:
            sig_ok = bool(ssh_sig) and _verify_payload_ssh(recorded_hash, ssh_sig, allowed_signers)

        rec_ok = hash_ok and chain_ok and not drifted_files and (sig_ok is not False)
        if not rec_ok:
            overall_ok = False
        outcome = doc.get("outcome", "VERIFIED")
        if outcome == "PARTIAL":
            any_partial = True
        elif outcome == "ACCEPTED-RISK":
            any_accepted = True

        results.append({
            "target_id": tid,
            "record_type": doc.get("record_type"),
            "outcome": outcome,
            "reason": doc.get("reason"),
            "hash_intact": hash_ok,
            "chain_intact": chain_ok,
            "drifted_files": drifted_files,
            "signature_verified": sig_ok,
            "status": (outcome if rec_ok else ("DRIFT_DETECTED" if drifted_files and hash_ok else "INVALID")),
        })

    if not overall_ok:
        final_status = "DRIFT_DETECTED" if any(r["drifted_files"] for r in results) else "INVALID"
    elif any_partial:
        final_status = "PARTIAL"
    elif any_accepted:
        final_status = "ACCEPTED-RISK"
    else:
        final_status = "VERIFIED"

    return (0 if overall_ok else 1), {"status": final_status, "verified": overall_ok, "receipts": results}


def _split_cmd(cmd: str) -> list[str]:
    parts = shlex.split(cmd, posix=(os.name != "nt"))
    return [p.strip('"').strip("'") for p in parts if p]


def _purge_bytecode(root: Path) -> None:
    """Drop stale __pycache__ dirs so a post-fix test run cannot import a pre-fix .pyc.

    Python validates cached bytecode on source mtime (1s granularity) plus size, so a
    fix that keeps the same byte length within the same second would otherwise reuse
    the stale module and the fail-to-pass verification would lie.
    """
    for d in root.rglob("__pycache__"):
        if any(part in (".git", ".mes-venv", "node_modules", ".venv") for part in d.parts):
            continue
        shutil.rmtree(d, ignore_errors=True)


def _test_env() -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def bug_assess(
    root: Path,
    title: str,
    test_cmd: str | None = None,
    severity: str = "S2",
    allow_unreproduced: bool = False,
) -> tuple[int, dict[str, Any]]:
    """Record a defect and verify reproduction test failure prior to fixing."""
    root = root.resolve()
    sev = severity.upper()
    if sev not in BUG_SEVERITIES:
        raise ValueError(f"Invalid severity '{severity}'. Choose from {', '.join(BUG_SEVERITIES)}.")

    bugs_dir = root / ".mes-artifacts" / "bugs"
    bugs_dir.mkdir(parents=True, exist_ok=True)
    existing_nums = []
    for p in bugs_dir.glob("BUG-*.json"):
        m = re.match(r"BUG-(\d+)\.json$", p.name)
        if m:
            existing_nums.append(int(m.group(1)))
    bug_id = f"BUG-{max(existing_nums, default=0) + 1:03d}"

    default_cmd = f'"{sys.executable}" -m unittest discover -s tests' if (root / "tests").is_dir() else f'"{sys.executable}" -m unittest'
    chosen_cmd = test_cmd or default_cmd
    cmd_parts = _split_cmd(chosen_cmd)
    if not cmd_parts:
        raise ValueError("Empty --test-cmd.")

    _purge_bytecode(root)
    proc = subprocess.run(cmd_parts, cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, shell=False, env=_test_env())
    pre_failed = proc.returncode != 0
    status = "REPRODUCED_FAILING" if pre_failed else ("UNREPRODUCED_ALLOWED" if allow_unreproduced else "NOT_REPRODUCED")

    record = {
        "bug_id": bug_id,
        "title": title,
        "severity": sev,
        "test_cmd": chosen_cmd,
        "pre_fix_status": "failed" if pre_failed else "passed",
        "pre_fix_returncode": proc.returncode,
        "status": status,
        "assessed_at": datetime.now(timezone.utc).isoformat(),
    }
    (bugs_dir / f"{bug_id}.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    (bugs_dir / f"{bug_id}.md").write_text(
        f"# {bug_id}: {title}\n\n"
        f"- **Severity:** `{sev}`\n"
        f"- **Status:** `{status}`\n"
        f"- **Reproduction Command:** `{chosen_cmd}`\n"
        f"- **Pre-Fix Exit Code:** `{proc.returncode}`\n\n"
        "## Root Cause Notes\n- Document root cause and sibling checks before running `mes bug verify`.\n",
        encoding="utf-8",
    )
    ok = pre_failed or allow_unreproduced
    return (0 if ok else 1), {**record, "stderr_tail": proc.stderr[-800:], "stdout_tail": proc.stdout[-800:]}


def bug_verify(root: Path, bug_id: str, test_cmd: str | None = None, sign_key: Path | None = None) -> tuple[int, dict[str, Any]]:
    """Re-run reproduction tests post-fix and issue a VERIFIED fail-to-pass receipt."""
    root = root.resolve()
    norm_id = bug_id.upper()
    bug_json = root / ".mes-artifacts" / "bugs" / f"{norm_id}.json"
    if not bug_json.is_file():
        raise SystemExit(f"Bug record not found: {bug_json}")

    record = json.loads(bug_json.read_text(encoding="utf-8"))
    chosen_cmd = test_cmd or record["test_cmd"]
    _purge_bytecode(root)
    proc = subprocess.run(_split_cmd(chosen_cmd), cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, shell=False, env=_test_env())
    post_passed = proc.returncode == 0

    strict_ok = True
    if (root / "mes.config.yml").is_file():
        cfg = mes_validate.parse_config(root / "mes.config.yml")
        if cfg.get("project_name", "").strip().upper() not in ("", "TODO"):
            code, _, _, _ = mes_validate.validate_project(root, strict=True, template=False)
            strict_ok = code == 0

    if not post_passed or not strict_ok:
        outcome = "FAILED"
    elif record.get("pre_fix_status") == "failed":
        outcome = "VERIFIED"
    else:
        outcome = "PARTIAL"

    record["post_fix_status"] = "passed" if post_passed else "failed"
    record["post_fix_returncode"] = proc.returncode
    record["strict_validation_ok"] = strict_ok
    record["status"] = outcome
    record["verified_at"] = datetime.now(timezone.utc).isoformat()
    bug_json.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")

    receipt_info: dict[str, Any] | None = None
    if outcome in ("VERIFIED", "PARTIAL"):
        receipt_info = write_gate_receipt(
            root, norm_id, outcome=outcome,
            reason=None if outcome == "VERIFIED" else "Pre-fix failure was skipped via --allow-unreproduced",
            sign_key=sign_key, record_type="bugfix",
            extra={"bug_id": norm_id, "test_cmd": chosen_cmd, "fail_to_pass": outcome == "VERIFIED"},
        )

    return (0 if outcome in ("VERIFIED", "PARTIAL") else 1), {
        **record,
        "receipt": receipt_info,
        "stdout_tail": proc.stdout[-800:],
        "stderr_tail": proc.stderr[-800:],
    }


def analyze_project(root: Path) -> tuple[int, dict[str, Any]]:
    """Analyze drift across specs, traceability, receipts, and config flags."""
    root = root.resolve()
    findings: list[dict[str, str]] = []

    cfg: dict[str, str] = {}
    if (root / "mes.config.yml").is_file():
        cfg = mes_validate.parse_config(root / "mes.config.yml")

    specs_dir = root / "docs" / "specs"
    srs_text = (root / "docs" / "SRS.md").read_text(encoding="utf-8", errors="replace") if (root / "docs" / "SRS.md").is_file() else ""
    tr_text = (root / "docs" / "TRACEABILITY_MATRIX.md").read_text(encoding="utf-8", errors="replace") if (root / "docs" / "TRACEABILITY_MATRIX.md").is_file() else ""

    specs_checked = 0
    if specs_dir.is_dir():
        for sp in sorted(p for p in specs_dir.glob("*.md") if p.is_file()):
            specs_checked += 1
            txt = sp.read_text(encoding="utf-8", errors="replace")
            rel = sp.relative_to(root).as_posix()
            ids = sorted(set(re.findall(r"\bFR-\d{3}\b", txt)))
            for fid in ids:
                if fid not in srs_text:
                    findings.append({"severity": "high", "check": "spec-srs-drift", "message": f"{fid} appears in {rel} but is missing from docs/SRS.md", "file": rel})
                if fid not in tr_text:
                    findings.append({"severity": "high", "check": "spec-trace-drift", "message": f"{fid} appears in {rel} but is missing from docs/TRACEABILITY_MATRIX.md", "file": rel})
            has_ac = bool(re.search(r"\bAC-\d+|WHEN\s+.+\s+SHALL\b|Given\s+.+When\s+", txt, re.IGNORECASE | re.DOTALL))
            if not has_ac:
                findings.append({"severity": "medium", "check": "missing-acceptance-criteria", "message": f"No testable Given/When/Then or EARS acceptance criteria in {rel}", "file": rel})

    # Config vs code drift (AI components & personal data)
    skip = {".git", ".venv", "venv", "node_modules", "__pycache__", ".mes-artifacts", "tests", "docs", "locales", "skills", "antigravity-plugin", "scripts", "mes_cli"}
    ai_hits: list[str] = []
    pii_hits: list[str] = []
    for p in root.rglob("*"):
        if not p.is_file() or any(part in skip for part in p.parts):
            continue
        if p.suffix.lower() not in (".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".dart", ".php", ".cs"):
            continue
        try:
            body = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        rel = p.relative_to(root).as_posix()
        if AI_CODE_RE.search(body):
            ai_hits.append(rel)
        if PII_CODE_RE.search(body):
            pii_hits.append(rel)

    if cfg.get("has_ai_components", "").lower() == "false" and ai_hits:
        findings.append({
            "severity": "medium",
            "check": "ai-config-drift",
            "message": f"Code uses AI/LLM/MCP SDKs ({ai_hits[0]}) while mes.config.yml has has_ai_components: false",
            "file": "mes.config.yml",
        })
    if cfg.get("handles_personal_data", "").lower() == "false" and pii_hits:
        findings.append({
            "severity": "medium",
            "check": "privacy-config-drift",
            "message": f"Code handles PII-like fields ({pii_hits[0]}) while mes.config.yml has handles_personal_data: false",
            "file": "mes.config.yml",
        })

    # Receipt verification drift check if receipts exist
    receipts_dir = root / ".mes-artifacts" / "receipts"
    receipt_summary: dict[str, Any] | None = None
    if receipts_dir.is_dir() and any(receipts_dir.glob("*.json")):
        v_code, receipt_summary = verify_receipts(root)
        if v_code != 0:
            findings.append({
                "severity": "high",
                "check": "receipt-drift",
                "message": f"Offline receipt verification status: {receipt_summary['status']}",
                "file": ".mes-artifacts/receipts",
            })

    has_blockers = any(f["severity"] in ("high", "critical") for f in findings)
    status = "DRIFT_DETECTED" if findings else "VERIFIED"
    return (1 if has_blockers else 0), {
        "status": status,
        "specs_checked": specs_checked,
        "ai_source_files": ai_hits[:10],
        "pii_source_files": pii_hits[:10],
        "receipt_verification": receipt_summary,
        "findings": findings,
    }
