# Changelog

يتبع [Keep a Changelog](https://keepachangelog.com/) و[Semantic Versioning](https://semver.org/). ترتيب زمني عكسي.

## [Unreleased]
### Added
- **وضع تهيئة مصغّر `mes init --minimal` (أو `--profile minimal`):** كان `mes init` ينسخ نحو ١٢٢ ملفاً حتى في Lite، وهو أكبر عائق تبنٍّ. الوضع الجديد يكتب خمسة ملفات فقط: `AGENTS.md` قصير (أو مقطع يُضاف لملف موجود دون المساس بمحتواه)، `docs/GUARDRAILS.md` مختصر، `.github/workflows/mes-review.yml` يشغّل `mes validate` على كل طلب دمج، `mes.config.yml` ببروفايل `minimal`، وسطر `.mes-artifacts/` في `.gitignore`. لا قوالب ولا بوابات ولا workflows إصدار أو نشر، ويعدّي `mes validate --strict` من أول مرة.
- **بروفايل `minimal` في المحقّق:** يقبل الملفات الثلاثة الأساسية فقط (`AGENTS.md`، `docs/GUARDRAILS.md`، `mes.config.yml`) بدل تسعة، ويرفض تسجيل أي بوابة (`current_gate` غير `none`) حتى تُرقّى التهيئة — فالمصغّر مدخل لا مستوى تسليم. الوضع الافتراضي `mes init` لم يتغيّر.

## [3.6.3] - 2026-12-07
### Changed
- **نشر PyPI عبر الـworkflow:** نسخة 3.6.2 اترفعت بـ`twine` من جهاز محلي، فصفحة PyPI عرضت تحذير «Loss of provenance» لأن الحزمة مفيهاش إثبات إنها اتبنت من الريبو. 3.6.3 اتنشرت من `.github/workflows/release-pypi.yml` بـTrusted Publishing، فالحزمة بقت موقّعة بـattestation والتحذير اترفع. مفيش أي تغيير في الكود ولا في السلوك.

## [3.6.2] - 2026-12-07
### Fixed
- **روابط نسبية في وصف PyPI:** وصف المشروع على PyPI كان يحوي روابط Markdown نسبية — ومنها `README.ar.md` — فتنكسر عند العرض لأن PyPI يحوّلها إلى `pypi.org/project/mazin-mes/...`. صارت كلها روابط مطلقة إلى GitHub، والشعار إلى `raw.githubusercontent.com`.

## [3.6.1] - 2026-12-06
إصلاحات استقرار كشفها تشغيل مصفوفة CI كاملة (Ubuntu و Windows × Python 3.10/3.12/3.13):

### Fixed
- **`scripts/mes_init.sh` كان يتجاهل البروفايل والمود:** ملف `starter/mes.config.yml` يأتي بنهايات سطور CRLF، والشرط الذي يعدّل الإعداد كان يعتمد على `grep '^profile: standard$'` فلا يتحقق أبداً. النتيجة: `mes_init.sh <dir> critical existing` يكتب `standard` و`new` بصمت. الإصلاح يعيد الكتابة كلما كان الإعداد منسوخاً جديداً ويتعامل مع CRLF.
- **`mes bug verify` كان قد يعلن FAILED بعد إصلاح صحيح:** تشغيل ما قبل الإصلاح يترك `__pycache__`، وإصلاح بنفس حجم الملف في نفس الثانية يعيد استخدام الوحدة القديمة. صار يمسح البايت كود قبل كل تشغيل ولا يكتبه (`PYTHONDONTWRITEBYTECODE`).
- **رابط مكسور في كل مشروع جديد:** `PROVENANCE.md` كان يشير إلى `LICENSE` وهو ملف لا يُنسخ إلى المشاريع، فكان `validate --strict` يفشل في كل مشروع مُهيَّأ. صار الرابط مطلقاً.
- **اختبارات `mes_init.sh` على Windows:** كانت تعتمد على `bash` من `PATH` وهو مشغّل WSL، فيفشل بدون توزيعة لينكس. صارت تختار Git Bash متحققاً منه وتتخطى بصراحة عند غيابه.
- **`ci.yml`:** خطوة بناء الـwheel صارت تعمل بـ`bash` على ويندوز، وأسماء الاختبارات الفاشلة تظهر الآن كتعليقات على الكوميت.

### Changed
- نشر PyPI صار يدوياً (`workflow_dispatch`) حتى يُنشأ حساب PyPI مع 2FA وtrusted publisher، فلا يظهر فحص فاشل مع كل وسم إصدار.

## [3.6.0] - 2026-12-06
توسيع بوابات الجودة (`G0, G3b, G4-UX, G4-UI, G5b, G5c, G8b`) وترقية محرك التحقق المسبق وتكافؤ اللغتين:

### Added & Changed
- **ترقية المُحقِّق (`scripts/mes_validate.py` و`mes_cli/spec_ops.py`):**
  - اعتماد الحالة الابتدائية الصريحة `current_gate: none` والتمييز الكامل عن بوابة `G0`، مع سلسلة الترتيب الكاملة (`G0 < G1 < G2 < G3 < G3b < G4 < G4-UX < G4-UI < G5 < G5b < G5c < G6 < G7 < G8 < G8b < G9 < G10`).
  - دعم معرّفات البوابات الفرعية (`G4-UI-01`, `G3B-01`, `G8B-04`, `G5B-01`, `G5C-01`, `G4-UX-01`) ورفض البنود المشوهة أو المجهولة صراحةً.
  - إخراج رسائل `mes validate` بالإنجليزية عند ضبط `primary_language: en` وبالعربية عند `ar`/`bilingual`.
- **7 بوابات جديدة مع قوالب Markdown/JSON بالعربية والإنجليزية وفحص `stdlib`:**
  - `G0` (`DISCOVERY_BRIEF.md` + `business-model.json`)، `G3b` (`contracts-index.json`)، `G4-UX` (`UX_RESEARCH.md` + `ux-metrics.json` مع عتبة `SUS >= 68`)، `G4-UI` (`design-tokens.json` بحساب تباين WCAG 2.2 آلياً + `UX_UI_SPEC.md`)، `G5b` (`openapi.json`, `frontend-budget.json`, `migrations/`, `DB_PERFORMANCE.md`)، `G5c` (`STRUCTURE_MAP.md`، `SYSTEM_GUIDE.md`، `GLOSSARY.md`، وفحص docstrings للدوال العامة)، و`G8b` (`handover-manifest.json`, `USER_GUIDE.md`, `COMMERCIAL_HANDOVER.md`).
- **الاختبار التكيفي وكتالوج الـ19 نوعاً (`test-plan.json` و`standard/testing-matrix.json`):**
  - مصفوفة انطباق حسب `system_type` (`web-app`, `api-service`, `cli-tool`, `mobile-app`, `library`, `data-pipeline`)، والـ`Profile`، وقدرات الوكيل المصرّح بها يدوياً (`agent_capabilities`: `browser`, `shell`, `network`, `device`).
  - بنود `G6-10..G6-20` + قوالب `test-plan.json` و`test-results.json` و`TEST_RESULTS.md`، وأمر `mes test-run` (مكتبة `stdlib` عبر `subprocess`) الذي يوثّق رمز الخروج في `.mes-artifacts/test-run.json` ويمنع إغلاق `G6` عند الفشل.
- **فصل قوالب البداية (`starter/`) وتطبيق MES على نفسه (`G8b`):** مواصفات متتبَّعة (`FR-001..FR-007`) وتوثيق docstrings لجميع الدوال العامة.

## [3.5.0] - 2026-12-06
ترقية المزايا التنافسية عالية الأثر استناداً إلى تحليل أدوات Spec-Driven Engineering (دون أي اعتماديات خارجية):

### Added
- **حزمة المهارات المفتوحة (`skills/`) وجداول Anti-Rationalization:**
  - `5` مهارات قياسية بصيغة `SKILL.md` (`mes-project-init`, `mes-quality-gates`, `mes-bugfix`, `mes-security-review`, `mes-code-review`) متوافقة مع أدوات الوكلاء ومزامنة `--skills` في `mes sync-agents`.
  - إضافة جداول **Anti-Rationalization** ثنائية اللغة ومخرجات الحالات الرسمية (`VERIFIED` / `PARTIAL` / `ACCEPTED-RISK`).
- **إيصالات البوابات المتسلسلة والتحقق دون اتصال (`mes gate advance --outcome ...` و`mes verify`):**
  - دعم الحالات الرسمية (`VERIFIED` / `PARTIAL` / `ACCEPTED-RISK --reason "..."`) في الانتقال بين البوابات.
  - كتابة إيصال مشفّر بسلسلة `SHA-256` (`prev_receipt_sha256` + تجزئة الملفات المحكومة + توقيع `SSH Ed25519` اختياري عبر `--sign-key`) تحت `.mes-artifacts/receipts/`، والتحقق منه محلياً عبر `mes verify [--allowed-signers ...]`.
- **مسار إصلاح الأخطاء `fail-to-pass` (`mes bug assess` / `mes bug verify`):**
  - إثبات فشل اختبار إعادة الإنتاج قبل التعديل (`assess`) ثم إثبات نجاحه واجتياز التحقق بعد التعديل (`verify`) مع إصدار إيصال موثّق.
- **مواصفات EARS وأرشفة التغييرات (`mes spec new --ears` و`mes spec archive`):**
  - توليد معايير قبول بصيغة EARS (`WHEN ... SHALL` / `IF ... THEN`) وتحديث قوالب `DELTA_SPEC.md` و`REQUIREMENTS_SRS.md`، مع أمر أرشفة يدمج المواصفة المكتملة في `docs/SPEC_ARCHIVE.md`.
- **محلل الانحراف (`mes analyze`):**
  - كشف الانحراف والتناقض بين المواصفات (`docs/specs/`) ومصفوفة التتبع، وإيصالات البوابات، وتعارض إعدادات `mes.config.yml` (`has_ai_components` / `handles_personal_data`) مع الكود الفعلي.
- **توافق Python 3.10 وأمر `mazin-mes`:**
  - حماية `tomllib` في الاختبارات على Python 3.10، وإضافة الأمر غير المتعارض `mazin-mes`، وأداة `edit_project_file`، ودعم قراءة مهلة `429` من جسم استجابة API.

## [3.4.0] - 2026-12-05
استكمال التحسينات المحلية المتقدمة في الأمان وMCP والتقارير والمشاريع المرجعية:

### Added
- **عميل MCP عبر `stdio` (`mes_cli/mcp_client.py`)**: دعم تشغيل واستدعاء أدوات خوادم MCP خارجية داخل `mes agent run --mcp-config <path>` بالمكتبة القياسية فقط.
- **تحصين القراءة والتدقيق العميق**:
  - فحص نقاط إعادة التوجيه في Windows (`FILE_ATTRIBUTE_REPARSE_POINT`) وفتح الملفات بـ `os.O_NOFOLLOW` لمنع TOCTOU.
  - خيار `mes audit --git-history --all-commits` لفحص كامل تاريخ الالتزامات.
- **تكامل SARIF وGitHub Summary في `mes portfolio`**:
  - قراءة ملفات `.mes-artifacts/audit.sarif` وإحصاء النتائج/الأخطاء، وخيار `--github-summary` لكتابة ملخص Markdown إلى `GITHUB_STEP_SUMMARY`.
- **مشروع مرجعي متكامل (`docs/examples/blueprints/mena-fullstack-sqlite/`)**:
  - تطبيق Full-Stack (SQLite + HTTP API + واجهة عربية RTL/WCAG) مجتاز حتى البوابة `G8` مع اختبارات وحدة وتكامل.
- **اختبارات سلامة الحزمة (`tests/test_v34_features.py`)**: التحقق من وجود جميع مسارات `pyproject.toml` واختبار MCP و`--all-commits` و`G8` blueprint.

## [3.3.0] - 2026-12-05
تنفيذ جميع نقاط النضج الهندسي والأمني (v3.3.0) وتحقيق الجاهزية عبر جميع المحاور:

### Added
- **دعم مزوّد DeepSeek وإدارة دورة حياة Worktree:**
  - مزوّد `deepseek` مدمج (`DEEPSEEK_API_KEY`، نموذج `deepseek-chat`)، مع إعادة المحاولة الآلية (`429`/`5xx` Exponential Backoff)، وتتبع استهلاك التوكنات في `.mes-artifacts/agent-runs/`.
  - أوامر إدارة الوكيل المعزول: `mes agent list`، `mes agent diff`، `mes agent apply`، و`mes agent cleanup`.
  - منع الروابط الصلبة (`st_nlink > 1`) في `_safe_path`.
- **تعزيز محرك التدقيق والماسحات:**
  - كشف الأسرار عالية العشوائية (**Shannon Entropy**)، دعم استثناء `# mes:ignore`، وفحص تاريخ التزامات Git عبر `mes audit --git-history`.
  - توسيع `mes audit --deep` ليشمل `pip-audit`، `mypy`، `cargo audit`، `govulncheck`، `flutter analyze`، و`dotnet list package --vulnerable`.
  - سجل تطور تاريخي (`portfolio-history.jsonl`) ومؤشر الاتجاه (`trend_delta`) وحالة `SARIF` في `mes portfolio`.
- **تشديد المُحقِّق ودعم Bash:**
  - التحقق الفعلي من وجود `Test ID` داخل ملفات `tests/` بعد تجاوز `G6` في `mes_validate.py`، ودعم قوائم YAML متعددة الأسطر.
  - دعم اللغة الإنجليزية (`en`) في `scripts/mes_init.sh`.
- **مشاريع مرجعية واختبار بناء الحزمة:**
  - إضافة مشروعين مرجعيين في `docs/examples/blueprints/` (`mena-invoice-api` و`rtl-web-starter`).
  - اختبار بناء وتثبيت حزمة Wheel (`python -m build && pip install dist/*.whl`) داخل `.github/workflows/ci.yml`.

## [3.2.0] - 2026-12-05
ترقية شاملة تغلق فجوات المحاور الخمسة (المطورون، الشركات، الذكاء الاصطناعي، الشرق الأوسط وشمال أفريقيا، والعالمية).

### Added
- **طبعة إنجليزية كاملة (`locales/en/`)**: ترجمة كاملة لكل الوحدات المعيارية (`standard/`، `playbooks/`، `checklists/`، `prompts/`، `docs/templates/`، `AGENTS.md`) مع تفعيلها تلقائياً عند `mes init --lang en`.
- **تصدير SARIF v2.1.0 وفحص عميق (`mes audit --sarif` / `--deep`)**: دعم GitHub Code Scanning وتشغيل ماسحات البيئة المتاحة (`ruff`, `bandit`, `npm audit`) بشكل قراءة فقط.
- **لوحة المحافظ متعددة المستودعات (`mes portfolio`)**: تجميع حالة البوابات والنتائج عبر عدة مستودعات في `portfolio-summary.json` و`portfolio-dashboard.html`.
- **تحسينات المطور الفردي**: `mes init --auto`، `mes context --compact`، و`mes install-hooks` لتثبيت خطاف `pre-commit` يمنع تسريب الأسرار.
- **تطوير الوكيل المقيّد (`mes_cli/agent.py`)**: أدوات `search_project_files` و`git_status_diff`، عزل `--worktree` عبر `git worktree`، حقن السياق التلقائي، وسجل تدقيق JSON في `.mes-artifacts/agent-runs/`.
- **الامتثال الإقليمي للشرق الأوسط وشمال أفريقيا**: `standard/15-MENA-COMPLIANCE.md` وقالب `docs/templates/MENA_COMPLIANCE_CHECKLIST.md`.
- **جاهزية النشر والتعاون**: `CONTRIBUTING.md`، سير عمل `.github/workflows/mes-security-sarif.yml`، و`.github/workflows/release-pypi.yml`.

## [3.1.0] - 2026-12-05
ترقية جاهزة للنشر العام على GitHub واستلهام أفضل ممارسات أدوات Spec-Driven Engineering (`spec-kit`، `prospec`، `specs-cli`، `spec-kitty`، ومزامنة `agents.md`).

### Added
- **تغليف Python قياسي (`pyproject.toml` + `mes_cli/`)**: تثبيت عالمي عبر `pipx install .` أو `pip install -e .` مع أوامر `mes`، `mes-init`، `mes-validate`.
- **أوامر Spec-Driven الجديدة:**
  - `mes doctor`: فحص الأدوات ووكلاء البرمجة وبيئة المفاتيح وحالة مزامنة المشروع.
  - `mes sync-agents`: مزامنة غير تدميرية لـ `AGENTS.md` و`CLAUDE.md` و`.cursor/rules/mes.mdc` و`.github/copilot-instructions.md` و`GEMINI.md`.
  - `mes gate status` و`mes gate advance`: بوابات جودة كآلة حالة صارمة تمنع الترقية دون أدلة (`دليل` أو `Evidence:`) ونجاح `--strict`.
  - `mes spec new [--delta]`: توليد مواصفات مرقّمة (`FR-###`) وقالب `docs/templates/DELTA_SPEC.md` مع تحديث `SRS.md` و`TRACEABILITY_MATRIX.md` تلقائياً.
  - `mes context`: توليد ملخص سياق تدريجي موفّر للتوكنات في `.mes-artifacts/context-summary.md`.
  - `mes score --save-baseline / --ratchet`: خط أساس لمنع تراجع الجودة في `score` و`release-check`.
- **نشر عام وتجربة GitHub:** رخصة `LICENSE` (MIT)، توثيق إنجليزي `README.md` + عربي `README.ar.md`، رسم توضيحي `docs/assets/mes-demo.svg`، وCI عبر منصتَي Ubuntu وWindows في `.github/workflows/ci.yml`.
- **إضافة Antigravity ومثبّتات محمولة:** خالية من أي مسارات شخصية (`install.ps1`، `install.sh`، و`antigravity-plugin/`).

## [3.0.0] - 2026-12-05
دمج معيار MES v2.0.0 مع بيئة العمل التنفيذية (**MES Engineering Workbench v3.0**) في منصة موحّدة.

### Added
- **واجهة CLI موحّدة (`scripts/mes.py`)**:
  - `init`، `validate`، `detect` (13 بيئة + تلميحات أُطُر JS)، `prepare` (تخطيط اعتماديات واعٍ بملفات القفل مع `--install` صريح)،
  - `audit` (فحص الأسرار والملفات الحساسة + اتساق معيار MES)، `score`، `report`، `dashboard`، `release-check`.
- **وكيل هندسي مستقل مقيّد (`scripts/agent.py`)** بدون اعتماديات إلزامية خارج المكتبة القياسية:
  - دعم مزوّدين متعددين: `gemini`، `openai`، `anthropic`، و`openai-compatible` (نقاط نهاية محلية مثل Ollama/vLLM).
  - عزل كامل داخل جذر المشروع، نسخ احتياطية ذرية لأول تعديل تحت `.mes-artifacts/backups/`، وحماية المسارات الحساسة.
  - فحوص جودة مسموحة فقط عند تمرير `--allow-checks`: `pytest`، `unittest`، `ruff`، `mypy`، `bandit`، `pip-audit`، `mes-validate`.
- توثيق القرار المعماري للترقية في `docs/MES_V3_ARCHITECTURE.md`.

### Fixed & Security
- **إصلاح XSS في `dashboard.html`**: تمرير كل الحقول عبر `html.escape(..., quote=True)`.
- **تحصين `_safe_path` و`_write_file`**: رفض مسارات Windows المطلقة/الرمزية، تطبيع فواصل النسخ الاحتياطي، وحجب مقاطع الأسرار والامتدادات الحساسة (`.env*`، `.pem`، `.key`، `.p12`، `.pfx`، `id_rsa*`) دون حجب ملفات الكود العادية.
- **عزل بيئة الفحوص**: تشغيل فحوص الوكيل باستخدام `.venv` الخاص بالمشروع الهدف عند وجوده.
- **توافق UTF-8 على Windows**: في `mes_validate.py`، `mes.py`، `agent.py`، و`tests/test_validate.py`.

## [2.0.0] - 2026-12-05
إعادة بناء شاملة بعد تحليل v1.0.0 (انظر `docs/MES_V1_ANALYSIS.md`).

### Added
- **نظام Profiles** (Lite / Standard / Critical) لتناسب العمق مع المخاطر — `standard/01-PROFILES.md`.
- **المعيار المفصّل** في `standard/` (15 وحدة): المبادئ، دورة الحياة والبوابات، المتطلبات، المعمارية، UX/Accessibility،
  الممارسات الهندسية، الأمن، الذكاء الاصطناعي والوكلاء، الاختبار، البيانات والخصوصية، DevOps/SRE، التشغيل والحوادث، التوثيق، المراجع.
- **Playbooks** لسبعة أنماط عمل: مشروع جديد، مشروع قائم، ميزة، إصلاح عيب، إعادة هيكلة/ترحيل، تدقيق أمني، ميزة ذكاء اصطناعي.
- **مقاطع تكيّف** لأدوات الوكلاء: `CLAUDE.md`، `.github/copilot-instructions.md`، `.cursor/rules/mes.mdc`.
- **أتمتة**: `scripts/mes_validate.py`، `scripts/mes_init.sh`، وCI في `.github/workflows/mes-validate.yml`.
- **`mes.config.yml`**: إعداد قابل للقراءة آلياً (profile، البوابة الحالية، الوضع).
- قوالب جديدة: PRD، API Design، UX Spec، SLO، Runbook، Postmortem، Migration Plan، Privacy/DPIA، AI System Card، Status Report،
  Risk Register، Decision Log، Tech Debt Register.
- قوائم مراجعة جديدة: Definition of Done، Code Review، Accessibility، Privacy، AI System، Operational Readiness.
- `prompts/`: أوامر جاهزة (بدء مشروع، مشروع قائم، تدقيق، مراجعة، تقرير حالة).
- `docs/examples/`: مثال مكتمل يوضح شكل الوثائق الجيدة.
- `standard/14-REFERENCES.md`: مراجع مع حالة التحقق وتاريخه.
- حوكمة الإطار نفسه: `GOVERNANCE.md`.

### Changed
- `AGENTS.md` أُعيد تنظيمه: نواة مختصرة + إحالة للتفاصيل (Progressive Disclosure) + أنماط عمل + مصفوفة موافقات ثلاثية المستويات.
- `QUALITY_GATES.md`: معرّفات ثابتة لكل بند، وتحديد المنطبق لكل Profile، وشرط الدليل.
- جميع القوالب: حقول حالة وتاريخ ومالك، وأمثلة، وربط بالمعرّفات.
- بوابة الاكتشاف أصبحت متناسبة (لا تُفرض كاملة على إصلاح عيب صغير).

### Fixed
- `README.md` v1 كان يشير إلى مجلد `scripts/` غير موجود؛ أصبح موجوداً ومختبراً.
- `TRACEABILITY_MATRIX` v1 لم تكن قابلة للتحقق آلياً؛ أصبحت كذلك.

### Security
- إضافة ضوابط OWASP Top 10:2025 وASVS 5.0 وسلسلة التوريد وحماية الوكلاء من Prompt Injection وإساءة استخدام الأدوات/MCP.

## [1.0.0] - 2026-12-05
- إصدار أولي: تعليمات الوكيل وقوالب التحليل والمعمارية والاختبار والأمن والإطلاق.
