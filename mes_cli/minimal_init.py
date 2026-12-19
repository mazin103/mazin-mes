# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT
"""Minimal init mode: five files instead of a full project scaffold.

`mes init --minimal` (or `--profile minimal`) exists so a developer sees MES value
in under five minutes: the agent rules, the guardrails, the review workflow, the
config, and the artifact ignore line. Everything else (brief, SRS, gates,
checklists, templates) stays out of the project until the profile is raised.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from mes_cli import __version__

PROFILE = "minimal"
MINIMAL_FILES = (
    "AGENTS.md",
    "docs/GUARDRAILS.md",
    ".github/workflows/mes-review.yml",
    "mes.config.yml",
    ".gitignore",
)
AGENTS_MARKER = "<!-- mes:minimal -->"
GITIGNORE_LINE = ".mes-artifacts/"


def _yaml_scalar(value: str) -> str:
    """Return a YAML-safe scalar, quoting only when the text needs it."""
    text = str(value).strip()
    needs_quotes = (
        text == ""
        or text[0] in "-?:,[]{}#&*!|>'\"%@`"
        or text[-1] == " "
        or any(ch in text for ch in (": ", " #", "\n"))
    )
    if needs_quotes:
        return '"' + text.replace('"', '\\"') + '"'
    return text


def _config_yml(project_label: str, mode: str, lang: str) -> str:
    """Render the minimal mes.config.yml body."""
    return (
        "# MES — إعداد المشروع (وضع minimal). يقرؤه الوكيل وسكربت التحقق scripts/mes_validate.py\n"
        "# MES project config (minimal mode), read by the agent and by scripts/mes_validate.py\n"
        f"mes_version: {__version__}\n"
        f"project_name: {_yaml_scalar(project_label)}\n"
        "# profile: minimal | lite | standard | critical — minimal scaffolds 5 files only;\n"
        "# raise the profile before real users: mes init . --profile standard\n"
        f"profile: {PROFILE}\n"
        "# current_gate: none — minimal mode records no gates; gates start at lite\n"
        "current_gate: none\n"
        "# project_mode: new | existing | feature | bugfix | refactor | audit\n"
        f"project_mode: {mode}\n"
        "# has_ai_components: true | false\n"
        "has_ai_components: false\n"
        "# handles_personal_data: true | false\n"
        "handles_personal_data: false\n"
        "# primary_language: ar | en | bilingual\n"
        f"primary_language: {lang}\n"
    )


def _agents_md(project_label: str, lang: str) -> str:
    """Render the short AGENTS.md for a minimal project."""
    if lang == "en":
        body = (
            f"# AGENTS.md — {project_label}\n\n"
            f"{AGENTS_MARKER}\n"
            "Minimal MES setup: five files, no gate ceremony. Read this before you touch code.\n\n"
            "## Rules\n"
            "1. Read `docs/GUARDRAILS.md` before any destructive or irreversible action "
            "(delete, migrate, force-push, publish).\n"
            "2. Do not change `mes.config.yml` (profile, gate, flags) without a named human approval.\n"
            "3. Run `mes validate --root .` before you call a task done, and show its output.\n"
            "4. Write generated artifacts only under `.mes-artifacts/`, and never commit them.\n"
            "5. Stay inside the task scope. If the task needs a wider change, stop and ask.\n\n"
            "## Commands\n"
            "- `mes validate --root .` — structure, config, and link checks\n"
            "- `mes doctor .` — environment and tooling check\n"
            "- `mes audit .` — secret scan\n\n"
            "## Growing up\n"
            "`mes init . --profile standard` adds the full set (brief, SRS, traceability, "
            "quality gates) next to these files; nothing here is deleted.\n"
        )
    else:
        body = (
            f"# AGENTS.md — {project_label}\n\n"
            f"{AGENTS_MARKER}\n"
            "تهيئة MES المصغّرة: خمسة ملفات بلا مراسم بوابات. اقرأ هذا قبل أن تلمس الكود.\n\n"
            "## القواعد\n"
            "1. اقرأ `docs/GUARDRAILS.md` قبل أي فعل مدمِّر أو غير قابل للتراجع "
            "(حذف، ترحيل، force-push، نشر).\n"
            "2. لا تعدّل `mes.config.yml` (البروفايل، البوابة، الأعلام) بدون موافقة إنسان باسمه.\n"
            "3. شغّل `mes validate --root .` قبل أن تُعلن انتهاء مهمة، واعرض نتيجته.\n"
            "4. اكتب المخرجات المولَّدة تحت `.mes-artifacts/` فقط، ولا تُرفعها للمستودع.\n"
            "5. الزم نطاق المهمة. لو احتاجت المهمة تغييراً أوسع، توقّف واسأل.\n\n"
            "## الأوامر\n"
            "- `mes validate --root .` — فحص البنية والإعداد والروابط\n"
            "- `mes doctor .` — فحص البيئة والأدوات\n"
            "- `mes audit .` — فحص الأسرار\n\n"
            "## الترقية لاحقاً\n"
            "`mes init . --profile standard` يضيف المجموعة الكاملة (الموجز، SRS، التتبع، بوابات "
            "الجودة) بجانب هذه الملفات؛ لا يُحذف شيء منها.\n"
        )
    return body


def _guardrails_md(project_label: str, lang: str) -> str:
    """Render the short project guardrails file for a minimal project."""
    if lang == "en":
        body = (
            f"# GUARDRAILS — {project_label}\n\n"
            "Short version. The full policy is `standard/` inside the MES framework.\n\n"
            "## Never without a named human approval\n"
            "- Deleting files or data, `DROP`/`TRUNCATE`, unconditional `DELETE`, rolling back a migration\n"
            "- `git push --force`, `git reset --hard`, `git clean`, deleting a branch\n"
            "- Publishing: `twine upload`, `npm publish`, `gh release create`\n"
            "- Anything that touches production\n\n"
            "## Always\n"
            "- Record who approved what, in the task or the pull request\n"
            "- Say which destructive command you ran and why, in the pull request description\n"
            "- Stop and ask when the work grows past the task scope\n"
        )
    else:
        body = (
            f"# GUARDRAILS — {project_label}\n\n"
            "نسخة مختصرة. السياسة الكاملة في مجلد `standard/` داخل إطار MES.\n\n"
            "## لا يحدث أبداً بدون موافقة إنسان باسمه\n"
            "- حذف ملفات أو بيانات، `DROP`/`TRUNCATE`، `DELETE` بلا شرط، تراجع عن ترحيل\n"
            "- `git push --force`، `git reset --hard`، `git clean`، حذف فرع\n"
            "- النشر: `twine upload`، `npm publish`، `gh release create`\n"
            "- أي فعل على بيئة الإنتاج\n\n"
            "## دائماً\n"
            "- سجّل من وافق على ماذا، في المهمة أو في طلب الدمج\n"
            "- اذكر أي أمر مدمِّر شغّلته ولماذا، في وصف طلب الدمج\n"
            "- توقّف واسأل عندما يتجاوز العمل نطاق المهمة\n"
        )
    return body


def _review_workflow() -> str:
    """Render the generated GitHub Actions workflow that reviews every pull request."""
    return (
        "# Generated by `mes init --minimal`.\n"
        "# Runs the MES validator on every pull request; no release or publish steps.\n"
        "name: MES Review\n"
        "\n"
        "on:\n"
        "  pull_request:\n"
        "\n"
        "permissions:\n"
        "  contents: read\n"
        "\n"
        "jobs:\n"
        "  mes-validate:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - uses: actions/checkout@v4\n"
        "      - uses: actions/setup-python@v5\n"
        "        with:\n"
        '          python-version: "3.12"\n'
        "      - name: Install MES\n"
        '        run: python -m pip install --upgrade "mazin-mes>=3.6,<4"\n'
        "      - name: Validate the project against MES\n"
        "        run: mes validate --root .\n"
    )


def _gitignore_body() -> str:
    """Render the .gitignore body created when a project has none."""
    return (
        "# MES generated artifacts\n"
        f"{GITIGNORE_LINE}\n"
    )


def init_minimal(
    target: Path,
    name: str | None = None,
    mode: str = "new",
    lang: str = "ar",
) -> dict[str, Any]:
    """Scaffold the five-file minimal MES setup into target, non-destructively."""
    target_resolved = target.expanduser().resolve()
    target_resolved.mkdir(parents=True, exist_ok=True)
    project_label = name or target_resolved.name
    copied = skipped = updated = 0

    def write_new(rel: str, content: str) -> None:
        nonlocal copied, skipped
        dest = target_resolved / rel
        if dest.exists():
            skipped += 1
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")
        copied += 1

    write_new("mes.config.yml", _config_yml(project_label, mode, lang))
    write_new("docs/GUARDRAILS.md", _guardrails_md(project_label, lang))
    write_new(".github/workflows/mes-review.yml", _review_workflow())

    agents_path = target_resolved / "AGENTS.md"
    if not agents_path.exists():
        agents_path.write_text(_agents_md(project_label, lang), encoding="utf-8")
        copied += 1
    else:
        existing = agents_path.read_text(encoding="utf-8", errors="replace")
        if AGENTS_MARKER in existing:
            skipped += 1
        else:
            addition = _agents_md(project_label, lang).split(AGENTS_MARKER, 1)[1].lstrip("\n")
            agents_path.write_text(existing.rstrip("\n") + "\n\n" + AGENTS_MARKER + "\n" + addition, encoding="utf-8")
            updated += 1

    gitignore_path = target_resolved / ".gitignore"
    if not gitignore_path.exists():
        gitignore_path.write_text(_gitignore_body(), encoding="utf-8")
        copied += 1
    else:
        text = gitignore_path.read_text(encoding="utf-8", errors="replace")
        if GITIGNORE_LINE in {line.strip() for line in text.splitlines()}:
            skipped += 1
        else:
            gitignore_path.write_text(text.rstrip("\n") + "\n" + GITIGNORE_LINE + "\n", encoding="utf-8")
            updated += 1

    return {
        "target": str(target_resolved),
        "copied": copied,
        "skipped": skipped,
        "updated": updated,
        "profile": PROFILE,
        "mode": mode,
        "lang": lang,
        "minimal": True,
        "files": list(MINIMAL_FILES),
    }
