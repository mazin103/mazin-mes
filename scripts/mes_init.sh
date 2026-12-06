#!/usr/bin/env bash
# mes_init.sh — يضيف MES إلى مشروع دون الكتابة فوق ملفات موجودة.
# الاستخدام: scripts/mes_init.sh <مجلد_المشروع> [lite|standard|critical] [new|existing] [ar|en]
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${1:-}"
PROFILE="${2:-standard}"
MODE="${3:-new}"
LANG_CHOICE="${4:-ar}"

if [[ -z "$TARGET" ]]; then
  echo "الاستخدام: $0 <مجلد_المشروع> [lite|standard|critical] [new|existing] [ar|en]" >&2; exit 2
fi
case "$PROFILE" in lite|standard|critical) ;; *) echo "profile غير صالح: $PROFILE" >&2; exit 2;; esac
case "$MODE" in new|existing|feature|bugfix|refactor|audit) ;; *) echo "mode غير صالح: $MODE" >&2; exit 2;; esac
case "$LANG_CHOICE" in ar|en|bilingual) ;; *) echo "lang غير صالح: $LANG_CHOICE" >&2; exit 2;; esac

mkdir -p "$TARGET"
TARGET="$(cd "$TARGET" && pwd)"
CFG_EXISTED=0
[[ -e "$TARGET/mes.config.yml" ]] && CFG_EXISTED=1
if [[ "$TARGET" == "$SRC" ]]; then echo "المصدر والهدف متطابقان." >&2; exit 2; fi

copied=0; skipped=0
while IFS= read -r -d '' f; do
  rel="${f#"$SRC"/}"
  case "$rel" in docs/examples/*|docs/assets/*|docs/specs/*|docs/SRS.md|docs/ARCHITECTURE.md|docs/DISCOVERY.md|docs/business-model.json|docs/contracts-index.json|docs/STRUCTURE_MAP.md|docs/SYSTEM_GUIDE.md|docs/GLOSSARY.md|docs/handover-manifest.json|docs/COMMERCIAL_HANDOVER.md|docs/USER_GUIDE.md|docs/SPEC_ARCHIVE.md|docs/MES_TEST_RESULTS.md|test-plan.json|LICENSE|LICENSE_NOTE.md|README.ar.md|CONTRIBUTING.md|SECURITY.md|MES_V1_ANALYSIS.md|docs/MES_V1_ANALYSIS.md|docs/MES_V3_ARCHITECTURE.md|docs/MES_V3_2_SPEC.md|docs/MES_V3_3_SPEC.md|pyproject.toml|requirements-dev.txt|install.bat|install.ps1|install.sh|.gitignore|.mes-artifacts/*|mes-artifacts/*|.mes-venv/*|tests/*|mes_cli/*|antigravity-plugin/*|cli-wrappers/*|locales/*|skills/*|starter/*) continue;; esac
  src_file="$f"
  if [[ "$LANG_CHOICE" == "en" && -f "$SRC/locales/en/$rel" ]]; then
    src_file="$SRC/locales/en/$rel"
  elif [[ "$LANG_CHOICE" != "en" && -f "$SRC/starter/$rel" ]]; then
    src_file="$SRC/starter/$rel"
  fi
  dest="$TARGET/$rel"
  mkdir -p "$(dirname "$dest")"
  if [[ -e "$dest" ]]; then
    skipped=$((skipped+1)); echo "تخطي (موجود): $rel"
  else
    cp -p "$src_file" "$dest"; copied=$((copied+1))
  fi
done < <(find "$SRC" -type f -not -path '*/.git/*' -not -name '*.pyc' -not -path '*/__pycache__/*' -print0)

if [[ "$LANG_CHOICE" == "en" && -d "$SRC/locales/en" ]]; then
  while IFS= read -r -d '' f; do
    rel="${f#"$SRC/locales/en"/}"
    dest="$TARGET/$rel"
    mkdir -p "$(dirname "$dest")"
    if [[ ! -e "$dest" ]]; then
      cp -p "$f" "$dest"; copied=$((copied+1))
    fi
  done < <(find "$SRC/locales/en" -type f -print0)
fi

CFG="$TARGET/mes.config.yml"
if [[ -f "$CFG" && "$CFG_EXISTED" -eq 0 ]]; then
  sed -i.bak -E "s/\r$//; s/^profile: .*/profile: $PROFILE/; s/^project_mode: .*/project_mode: $MODE/; s/^primary_language: .*/primary_language: $LANG_CHOICE/" "$CFG" && rm -f "$CFG.bak"
fi
chmod +x "$TARGET/scripts/mes_init.sh" "$TARGET/scripts/mes_validate.py" 2>/dev/null || true

echo "تم: نُسخ $copied ملفاً، وتُخطّي $skipped. Profile=$PROFILE Mode=$MODE Lang=$LANG_CHOICE"
echo "الخطوة التالية: املأ docs/PROJECT_BRIEF.md ثم شغّل: python3 scripts/mes_validate.py"
