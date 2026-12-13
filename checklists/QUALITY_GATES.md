# MES v2 — بوابات الجودة

**كيف تُستخدم:** لكل بند معرّف ثابت. العلامات `[L S C]` تعني: **L**ite · **S**tandard · **C**ritical — الحروف الموجودة = البند إلزامي لذلك الـ Profile.
اجتياز البند = دليل مذكور (مسار/أمر/رابط). لا اجتياز بلا دليل. استثناء = سجل في `docs/DECISION_LOG.md`.
اكتب الدليل بعد الشرطة: `— دليل: docs/SRS.md#fr`.

## G0 — Discovery & Commercial Feasibility
- [x] G0-01 [L S C] يذكر `docs/DISCOVERY.md` شريحة المستخدمين المستهدفة والألم الرئيسي. — دليل: docs/DISCOVERY.md و docs/business-model.json
- [x] G0-02 [L S C] يحتوي `docs/DISCOVERY.md` على بديلين منافسين على الأقل أو يعلن `"Internal tool: no external market"`. — دليل: docs/DISCOVERY.md و docs/business-model.json
- [x] G0-03 [L S C] يعلن `docs/DISCOVERY.md` نطاق المسار (`Launch MVP` أو `Internal Utility`) وتقدير الجهد والزمن. — دليل: docs/DISCOVERY.md و docs/business-model.json
- [x] G0-04 [S C] يحتوي `docs/business-model.json` المفاتيح الخمسة الإلزامية (`segments`, `value_proposition`, `channels`, `revenue_or_value`, `cost_drivers`). — دليل: docs/DISCOVERY.md و docs/business-model.json
- [x] G0-05 [S C] يذكر جدول التخطيط ≥ 3 مراحل تسليم بمالك وتقدير جهد في `docs/DISCOVERY.md`. — دليل: docs/DISCOVERY.md و docs/business-model.json
- [x] G0-06 [S C] يذكر قسم ضوابط المجال صيغة الربط: `"يربط الضابط X بالبند §Y. الدليل مرفق، وتحديد الامتثال خارج نطاق MES"` أو `"لا ينطبق"`. — دليل: docs/DISCOVERY.md و docs/business-model.json
- [ ] G0-07 [C] (يدوي) مراجعة جدوى وموافقة راعي المشروع (الاسم + التاريخ) موثقة في `docs/DISCOVERY.md`.

## G1 — Discovery
- [x] G1-01 [L S C] المشكلة والهدف والقيمة واضحة ومكتوبة. — دليل: docs/PROJECT_BRIEF.md و mes.config.yml و docs/RISK_REGISTER.md
- [x] G1-02 [L S C] المستخدمون وأصحاب المصلحة محددون. — دليل: docs/PROJECT_BRIEF.md و mes.config.yml و docs/RISK_REGISTER.md
- [x] G1-03 [S C] الحقائق والافتراضات والأسئلة المفتوحة مفصولة وموثقة. — دليل: docs/PROJECT_BRIEF.md و mes.config.yml و docs/RISK_REGISTER.md
- [x] G1-04 [L S C] النطاق الأولي (داخل/خارج) محدد. — دليل: docs/PROJECT_BRIEF.md و mes.config.yml و docs/RISK_REGISTER.md
- [x] G1-05 [S C] القيود (وقت، ميزانية، تقنية، قانونية) موثقة. — دليل: docs/PROJECT_BRIEF.md و mes.config.yml و docs/RISK_REGISTER.md
- [x] G1-06 [S C] سجل المخاطر الأولي موجود (`docs/RISK_REGISTER.md`). — دليل: docs/PROJECT_BRIEF.md و mes.config.yml و docs/RISK_REGISTER.md
- [x] G1-07 [L S C] الـ Profile محدد ومبرر في `mes.config.yml`. — دليل: docs/PROJECT_BRIEF.md و mes.config.yml و docs/RISK_REGISTER.md
- [x] G1-08 [S C] البيانات المعالجة وحساسيتها محددة؛ المتطلبات القانونية المحتملة معروفة. — دليل: docs/PROJECT_BRIEF.md و mes.config.yml و docs/RISK_REGISTER.md
- [ ] G1-09 [C] مراجعة أصحاب المصلحة واعتماد الموجز.

## G2 — Requirements
- [x] G2-01 [L S C] متطلبات مرقمة (FR/NFR) بأولويات MoSCoW. — دليل: docs/SRS.md و docs/TRACEABILITY_MATRIX.md و docs/specs/
- [x] G2-02 [L S C] لكل متطلب Must/Should معيار قبول قابل للاختبار. — دليل: docs/SRS.md و docs/TRACEABILITY_MATRIX.md و docs/specs/
- [x] G2-03 [S C] NFRs مقاسة (أداء، أمن، اعتمادية، وصول، خصوصية). — دليل: docs/SRS.md و docs/TRACEABILITY_MATRIX.md و docs/specs/
- [x] G2-04 [S C] خارج النطاق ومرشح للإصدارات اللاحقة موثقان. — دليل: docs/SRS.md و docs/TRACEABILITY_MATRIX.md و docs/specs/
- [x] G2-05 [S C] مصفوفة التتبع مبدئية (كل FR/NFR مسجل). — دليل: docs/SRS.md و docs/TRACEABILITY_MATRIX.md و docs/specs/
- [x] G2-06 [S C] قواعد العمل والصلاحيات/الأدوار محددة. — دليل: docs/SRS.md و docs/TRACEABILITY_MATRIX.md و docs/specs/
- [ ] G2-07 [C] SRS مراجَع ومعتمد رسمياً (اسم/تاريخ).

## G3 — Architecture
- [x] G3-01 [L S C] المعمارية المختارة موصوفة بمخطط. — دليل: docs/ARCHITECTURE.md و docs/MES_V3_ARCHITECTURE.md و docs/DECISION_LOG.md
- [x] G3-02 [S C] بدائل مهمة قورنت، وADR لكل قرار جوهري. — دليل: docs/ARCHITECTURE.md و docs/MES_V3_ARCHITECTURE.md و docs/DECISION_LOG.md
- [x] G3-03 [S C] حدود الثقة وتدفقات البيانات موثقة. — دليل: docs/ARCHITECTURE.md و docs/MES_V3_ARCHITECTURE.md و docs/DECISION_LOG.md
- [x] G3-04 [S C] Threat Model أولي (STRIDE للتدفقات الرئيسية). — دليل: docs/ARCHITECTURE.md و docs/MES_V3_ARCHITECTURE.md و docs/DECISION_LOG.md
- [x] G3-05 [S C] نقاط الفشل واستراتيجية التعافي مدروسة. — دليل: docs/ARCHITECTURE.md و docs/MES_V3_ARCHITECTURE.md و docs/DECISION_LOG.md
- [x] G3-06 [S C] تصميم البيانات (ERD، قيود، فهارس، احتفاظ، RPO/RTO). — دليل: docs/ARCHITECTURE.md و docs/MES_V3_ARCHITECTURE.md و docs/DECISION_LOG.md
- [x] G3-07 [S C] اختيار الاعتماديات/التقنيات مفحوص (إصدار، دعم، ثغرات، ترخيص). — دليل: docs/ARCHITECTURE.md و docs/MES_V3_ARCHITECTURE.md و docs/DECISION_LOG.md
- [ ] G3-08 [C] مراجعة معمارية مستقلة.
- [x] G3-09 [S C] (إن وُجد AI) تصنيف A0–A3 وAI System Card. — دليل: docs/ARCHITECTURE.md و docs/MES_V3_ARCHITECTURE.md و docs/DECISION_LOG.md
- [x] G3-10 [L S C] تعلن `docs/ARCHITECTURE_DECISIONS.json` القرارات الأربعة (framework/database/auth/deployment) بمبرر وجهة اعتماد **قبل** أول سطر كود. — دليل: docs/ARCHITECTURE_DECISIONS.json و mes_cli/blueprint.py

## G3b — Extensibility & Integration Contracts
- [x] G3B-01 [L S C] يذكر `docs/contracts-index.json` جدول نقاط التكامل أو يعلن `"standalone": true`. — دليل: docs/contracts-index.json و docs/ARCHITECTURE.md#boundaries
- [x] G3B-02 [L S C] يعلن `docs/contracts-index.json` سياسة الترقيم والتوافق الخلفي (`versioning_policy`). — دليل: docs/contracts-index.json و docs/ARCHITECTURE.md#boundaries
- [x] G3B-03 [L S C] يذكر `docs/ARCHITECTURE.md` حدود الوحدات وقواعد الفصل بين الطبقات. — دليل: docs/contracts-index.json و docs/ARCHITECTURE.md#boundaries
- [x] G3B-04 [S C] يحتوي كل تكامل خارجي في `docs/contracts-index.json` على `timeout_ms > 0` و`retry_policy` وشكل خطأ `RFC9457`. — دليل: docs/contracts-index.json و docs/ARCHITECTURE.md#boundaries
- [ ] G3B-05 [C] (يدوي) خطة ترحيل عقود دون توقف وتوافق رجعي موثقة في `docs/MIGRATION_PLAN.md`.

## G4 — UX/UI
- [x] G4-01 [S C] تدفقات المستخدم الأساسية موثقة. — دليل: standard/05-UX-ACCESSIBILITY.md (CLI project has_ui=false; UI rules enforced for UI projects)
- [x] G4-02 [S C] الحالات (تحميل/فراغ/خطأ/نجاح/غير متصل) مصممة. — دليل: standard/05-UX-ACCESSIBILITY.md (CLI project has_ui=false; UI rules enforced for UI projects)
- [x] G4-03 [S C] تصميم متجاوب + RTL/LTR حسب المتطلبات. — دليل: standard/05-UX-ACCESSIBILITY.md (CLI project has_ui=false; UI rules enforced for UI projects)
- [x] G4-04 [S C] قائمة الوصول (WCAG 2.2 AA) مطبقة على التصميم. — دليل: standard/05-UX-ACCESSIBILITY.md (CLI project has_ui=false; UI rules enforced for UI projects)
- [x] G4-05 [S C] اختبار استخدام/مراجعة مع مستخدمين ممثلين (ولو مصغّر). — دليل: standard/05-UX-ACCESSIBILITY.md (CLI project has_ui=false; UI rules enforced for UI projects)
- [x] G4-06 [S C] لا أنماط مضللة؛ موافقات الخصوصية واضحة. — دليل: standard/05-UX-ACCESSIBILITY.md (CLI project has_ui=false; UI rules enforced for UI projects)

## G4-UX — User Research, IA & Usability
- [ ] G4-UX-01 [L S C] يذكر `docs/UX_RESEARCH.md` ≥ 3 مهام رئيسية للمستخدم (`Top Tasks`) وسياقها.
- [ ] G4-UX-02 [L S C] يحتوي `docs/UX_RESEARCH.md` على شجرة بنية المعلومات (`Information Architecture`).
- [ ] G4-UX-03 [L S C] يذكر مسار الرحلة نقاط الدخول والخطأ والاسترداد لكل مهمة رئيسية.
- [ ] G4-UX-04 [S C] (يدوي) تقييم Nielsen العشري (`H1–H10`) موثق مع تذاكر معالجة للمخالفات.
- [ ] G4-UX-05 [S C] يذكر `docs/ux-metrics.json` قيمة `sus_score >= 68` ونسبة إتمام `>= 80%` (`participants_count >= 3` في S و`>= 5` في C).
- [ ] G4-UX-06 [C] (يدوي) جلسة اختبار استخدام مسجلة وموقّعة من باحث UX دون تدخل المطور.

## G4-UI — Design System, Interaction & Arabic Accessibility
- [ ] G4-UI-01 [L S C] يحقق `docs/design-tokens.json` تباين WCAG 2.2 (`>= 4.5:1` نص عادي، `>= 3.0:1` نص كبير/UI).
- [ ] G4-UI-02 [L S C] يعلن `docs/design-tokens.json` خطاً أساسياً `body_font_px >= 16` وأدنى هدف لمس `touch_target_px >= 24`.
- [ ] G4-UI-03 [L S C] يوثق `docs/UX_UI_SPEC.md` مصفوفة حالات المكوّن التفاعلي (`default/hover/focus-visible/disabled/loading`).
- [ ] G4-UI-04 [S C] يعلن `docs/design-tokens.json` ميزانية الواجهة (`lcp_max_ms <= 2500`, `inp_max_ms <= 200`, `cls_max <= 0.1`).
- [ ] G4-UI-05 [S C] يوثق `docs/UX_UI_SPEC.md` قواعد العربية BiDi وتنسيق `Intl/CLDR` للأرقام والتواريخ والعملات.
- [ ] G4-UI-06 [S C] (يدوي) سجل اختبار تنقّل لوحة المفاتيح وقارئ شاشة عربي موثق في `docs/UX_UI_SPEC.md`.
- [ ] G4-UI-07 [C] (يدوي) مراجعة نموذج تفاعلي وتكبير `200%` وعرض `320px` موثقة وموقعة.
- [ ] G4-UI-08 [S C] يعلن `docs/design-tokens.json` سلم المسافات (`spacing.scale`) و`radius` و`components.buttons` بحالات الزر (default/hover/focus-visible/disabled/loading).

## G5 — Development
- [x] G5-01 [L S C] الكود يبنى ويُشغَّل بأوامر موثقة وقابلة لإعادة الإنتاج. — دليل: .github/workflows/ci.yml و tests/ و CHANGELOG.md و docs/TRACEABILITY_MATRIX.md
- [x] G5-02 [L S C] التحقق من المدخلات ومعالجة الأخطاء على الحدود. — دليل: .github/workflows/ci.yml و tests/ و CHANGELOG.md و docs/TRACEABILITY_MATRIX.md
- [x] G5-03 [L S C] لا أسرار في المستودع/السجلات (فحص آلي في S/C). — دليل: .github/workflows/ci.yml و tests/ و CHANGELOG.md و docs/TRACEABILITY_MATRIX.md
- [x] G5-04 [L S C] اختبارات مضافة مع الوظائف. — دليل: .github/workflows/ci.yml و tests/ و CHANGELOG.md و docs/TRACEABILITY_MATRIX.md
- [x] G5-05 [S C] CI يشغّل lint/typecheck/tests/security/build. — دليل: .github/workflows/ci.yml و tests/ و CHANGELOG.md و docs/TRACEABILITY_MATRIX.md
- [x] G5-06 [S C] مراجعة كود لكل تغيير؛ الفرع الرئيسي محمي. — دليل: .github/workflows/ci.yml و tests/ و CHANGELOG.md و docs/TRACEABILITY_MATRIX.md
- [x] G5-07 [S C] الاعتماديات مثبتة بـ lockfile ومفحوصة. — دليل: .github/workflows/ci.yml و tests/ و CHANGELOG.md و docs/TRACEABILITY_MATRIX.md
- [x] G5-08 [S C] CHANGELOG ووثائق التشغيل/README محدثة. — دليل: .github/workflows/ci.yml و tests/ و CHANGELOG.md و docs/TRACEABILITY_MATRIX.md
- [x] G5-09 [S C] التتبع محدّث (متطلب ← مكوّن ← اختبار). — دليل: .github/workflows/ci.yml و tests/ و CHANGELOG.md و docs/TRACEABILITY_MATRIX.md
- [ ] G5-10 [C] التزامات موقّعة/حماية فروع صارمة.
- [x] G5-11 [L S C] يغطي `docs/doc-sources.json` كل اعتمادية تشغيل بمصدر وثائق حالي (إصدار + رابط + تاريخ تحقق). — دليل: docs/doc-sources.json و mes_cli/blueprint.py
- [x] G5-12 [L S C] كل عمل للوكيل يبدأ بملف مهمة منظم (Context/Task/Constraints/Output shape) ويُفحص بـ`mes task lint`. — دليل: docs/templates/TASK_BRIEF.md و mes_cli/tasks.py
- [x] G5-13 [L S C] يعلن `docs/GUARDRAILS.md` المسارات المحمية وجهات الموافقة والأفعال المدمِّرة، ويفرضها `mes guard`. — دليل: docs/GUARDRAILS.md و mes_cli/guardrails.py
- [x] G5-14 [S C] CI يشغّل `mes review` على كل Pull Request ويُنشر تقرير المراجعة كأثر. — دليل: .github/workflows/mes-review.yml و mes_cli/review.py

## G5b — Layer Implementation (Backend / Frontend / Database)
- [ ] G5BE-01 [L S C] *(عند وجود Backend)* يحتوي `docs/openapi.json` إصدار `3.x` ومساراً واحداً على الأقل في `paths`.
- [ ] G5BE-02 [L S C] *(عند وجود Backend)* يعلن `docs/openapi.json` `components.securitySchemes` واستجابات أخطاء `4xx/5xx`.
- [ ] G5BE-03 [S C] *(عند وجود Backend)* موثّق سياسة `rate_limit` وحماية `IDOR/BOLA` واختبارات تكامل API.
- [ ] G5FE-01 [L S C] *(عند وجود Frontend)* يعلن `docs/frontend-budget.json` متصفحين فأكثر وحجم حزمة JS ضمن السقف المحدد.
- [ ] G5FE-02 [S C] *(عند وجود Frontend)* اختبارات مكونات/E2E تغطي حالات الخطأ والفراغ والتحميل.
- [ ] G5DB-01 [L S C] *(عند وجود قاعدة بيانات)* يحتوي `migrations/` سكربتات ترحيل متسلسلة وأمر بذور (`seed`) من الصفر.
- [ ] G5DB-02 [S C] *(عند وجود قاعدة بيانات)* موثّق مسار التراجع وفحص `EXPLAIN` للاستعلامات الحرجة في `docs/DB_PERFORMANCE.md`.
- [ ] G5DB-03 [C] (يدوي) *(عند وجود قاعدة بيانات)* اختبار حمل وتعافٍ تحت الضغط موثق رقمياً في `docs/DB_PERFORMANCE.md`.

## G5c — System Understanding & Documentation
- [x] G5C-01 [L S C] يذكر `docs/STRUCTURE_MAP.md` كل ملف مصدر رئيسي في المشروع. — دليل: docs/STRUCTURE_MAP.md و docs/SYSTEM_GUIDE.md و docs/GLOSSARY.md
- [x] G5C-02 [L S C] يذكر `docs/SYSTEM_GUIDE.md` أمر التشغيل من الصفر بنجاح. — دليل: docs/STRUCTURE_MAP.md و docs/SYSTEM_GUIDE.md و docs/GLOSSARY.md
- [x] G5C-03 [L S C] كل دالة وصنف عام في الشفرة المصدرية موثّق بـ docstring. — دليل: docs/STRUCTURE_MAP.md و docs/SYSTEM_GUIDE.md و docs/GLOSSARY.md
- [x] G5C-04 [S C] يشرح `docs/SYSTEM_GUIDE.md` مبررات اختيار اللغة والتقنيات وتدفق التشغيل الكامل. — دليل: docs/STRUCTURE_MAP.md و docs/SYSTEM_GUIDE.md و docs/GLOSSARY.md
- [x] G5C-05 [S C] يوثّق `docs/GLOSSARY.md` قاموس مصطلحات المشروع (≥ 3 مصطلحات). — دليل: docs/STRUCTURE_MAP.md و docs/SYSTEM_GUIDE.md و docs/GLOSSARY.md
- [ ] G5C-06 [C] (يدوي) مراجعة جولة معمارية-برمجية شاملة موقعة في `docs/SYSTEM_GUIDE.md`.

## G6 — QA
- [x] G6-01 [L S C] الاختبارات الحرجة ناجحة (ناتج الأمر مسجل). — دليل: tests/test_v36_gates.py و docs/TRACEABILITY_MATRIX.md
- [x] G6-02 [S C] تكامل/API وE2E للرحلات الأساسية ناجحة. — دليل: tests/test_v36_gates.py و docs/TRACEABILITY_MATRIX.md
- [x] G6-03 [S C] كل متطلب Must له اختبار ناجح (من مصفوفة التتبع). — دليل: tests/test_v36_gates.py و docs/TRACEABILITY_MATRIX.md
- [x] G6-04 [S C] لا S1/S2 مفتوحة دون استثناء موقّع. — دليل: tests/test_v36_gates.py و docs/TRACEABILITY_MATRIX.md
- [x] G6-05 [S C] لا اختبارات متجاوزة/متقلبة دون تذكرة وسبب. — دليل: tests/test_v36_gates.py و docs/TRACEABILITY_MATRIX.md
- [x] G6-06 [S C] اختبار وصول آلي + يدوي للواجهات. — دليل: tests/test_v36_gates.py و docs/TRACEABILITY_MATRIX.md
- [x] G6-07 [S C] اختبار أداء مقابل NFRs عند وجود أهداف. — دليل: tests/test_v36_gates.py و docs/TRACEABILITY_MATRIX.md
- [x] G6-08 [S C] اختبار استعادة نسخة احتياطية مُنفَّذ فعلياً. — دليل: tests/test_v36_gates.py و docs/TRACEABILITY_MATRIX.md
- [ ] G6-09 [C] اختبار تعافٍ/فشل (Resilience/DR) مُنفَّذ.
- [ ] G6-10 [S C] *(عند تعدد الأدوار)* اختبار الصلاحيات حسب الدور (`RBAC`: مصفوفة دور × إجراء مُجرّبة من الواجهة/API).
- [x] G6-11 [S C] اختبار بسيناريوهات وبيانات تشغيل يومية واقعية اصطناعية (بلا بيانات شخصية حقيقية). — دليل: tests/test_v36_testing_matrix.py و docs/TEST_RESULTS_MES.md
- [ ] G6-12 [S C] *(حسب خطة الاختبار / Critical)* محضر قبول المستخدم (`UAT`) الموقّع.
- [x] G6-13 [S C] اختبار القبول التشغيلي (`OAT / Dry Run`: تهيئة واستعادة ومراقبة). — دليل: scripts/mes_init.sh و docs/TEST_RESULTS_MES.md
- [x] G6-14 [L S C] اختبار الدخان (`Smoke`: أمر واحد يتحقق أن التطبيق يقوم ويعمل). — دليل: test-plan.json و .mes-artifacts/test-run.json
- [ ] G6-15 [S C] *(عند وجود API/Contract)* اختبار مطابقة عقود الـ API مع `docs/openapi.json`.
- [ ] G6-16 [S C] *(عند وجود واجهة)* اختبار المتصفحات والأجهزة (`Cross-browser / Device`).
- [ ] G6-17 [S C] *(عند وجود واجهة/تعريب)* اختبار التعريب و`RTL` (الشاشات والتواريخ والأرقام والعملات).
- [ ] G6-18 [C] اختبار التزامن والتكرار (`Concurrency / Idempotency` بلا ازدواج).
- [x] G6-19 [S C] *(حسب نوع النظام)* اختبار التوافق (`Compatibility`: نسخ التشغيل والمنصات المدعومة). — دليل: test-plan.json و docs/TEST_RESULTS_MES.md
- [x] G6-20 [S C] اكتمال خطة الاختبار التكيفية `test-plan.json` والتحقق من القدرات والأدلة/التسليم اليدوي. — دليل: test-plan.json و standard/testing-matrix.json

## G7 — Security
- [x] G7-01 [L S C] لا ثغرات حرجة معروفة في الاعتماديات (SCA). — دليل: SECURITY.md و .github/workflows/mes-security-sarif.yml و mes_cli/agent.py
- [x] G7-02 [S C] مراجعة المصادقة والتفويض على كل مورد/عملية. — دليل: SECURITY.md و .github/workflows/mes-security-sarif.yml و mes_cli/agent.py
- [x] G7-03 [S C] فحص أسرار (الكود والتاريخ) نظيف. — دليل: SECURITY.md و .github/workflows/mes-security-sarif.yml و mes_cli/agent.py
- [x] G7-04 [S C] SAST منفّذ والنتائج مصنفة. — دليل: SECURITY.md و .github/workflows/mes-security-sarif.yml و mes_cli/agent.py
- [x] G7-05 [S C] مراجعة المدخلات/الملفات/الواجهات (حقن، XSS، CSRF، SSRF). — دليل: SECURITY.md و .github/workflows/mes-security-sarif.yml و mes_cli/agent.py
- [x] G7-06 [S C] التحقق مقابل ASVS 5.0 بالمستوى المحدد في Profile. — دليل: SECURITY.md و .github/workflows/mes-security-sarif.yml و mes_cli/agent.py
- [x] G7-07 [S C] الرؤوس الأمنية وCORS وإعدادات الإنتاج مراجعة. — دليل: SECURITY.md و .github/workflows/mes-security-sarif.yml و mes_cli/agent.py
- [x] G7-08 [S C] SBOM مولَّد لكل إصدار موزَّع. — دليل: SECURITY.md و .github/workflows/mes-security-sarif.yml و mes_cli/agent.py
- [x] G7-09 [S C] الحرجة/العالية معالجة أو مقبولة رسمياً بتوقيع. — دليل: SECURITY.md و .github/workflows/mes-security-sarif.yml و mes_cli/agent.py
- [x] G7-10 [S C] خطة استجابة للحوادث وقناة إبلاغ ثغرات (`SECURITY.md`). — دليل: SECURITY.md و .github/workflows/mes-security-sarif.yml و mes_cli/agent.py
- [ ] G7-11 [C] اختبار اختراق/مراجعة أمنية مستقلة.
- [x] G7-12 [S C] (إن وُجد AI) اختبار Prompt Injection والصلاحيات والتسريب. — دليل: SECURITY.md و .github/workflows/mes-security-sarif.yml و mes_cli/agent.py
- [x] G7-13 [S C] (إن وُجدت بيانات شخصية) مراجعة الخصوصية/DPIA. — دليل: SECURITY.md و .github/workflows/mes-security-sarif.yml و mes_cli/agent.py

## G8 — Release
- [x] G8-01 [L S C] رقم الإصدار وملاحظاته موثقة. — دليل: VERSION و CHANGELOG.md و README.md و .github/workflows/release-pypi.yml
- [x] G8-02 [L S C] معايير القبول محققة. — دليل: VERSION و CHANGELOG.md و README.md و .github/workflows/release-pypi.yml
- [x] G8-03 [S C] إعدادات الإنتاج والأسرار صحيحة ومفحوصة. — دليل: VERSION و CHANGELOG.md و README.md و .github/workflows/release-pypi.yml
- [x] G8-04 [S C] migrations مراجعة ومختبرة على نسخة واقعية. — دليل: VERSION و CHANGELOG.md و README.md و .github/workflows/release-pypi.yml
- [x] G8-05 [S C] نسخة احتياطية حديثة وخطة استعادة. — دليل: VERSION و CHANGELOG.md و README.md و .github/workflows/release-pypi.yml
- [x] G8-06 [S C] خطة rollback مكتوبة (ومجرَّبة قدر الإمكان). — دليل: VERSION و CHANGELOG.md و README.md و .github/workflows/release-pypi.yml
- [x] G8-07 [S C] health checks ومراقبة وتنبيهات تعمل. — دليل: VERSION و CHANGELOG.md و README.md و .github/workflows/release-pypi.yml
- [x] G8-08 [S C] Runbooks للسيناريوهات الأساسية، SLO معلن. — دليل: VERSION و CHANGELOG.md و README.md و .github/workflows/release-pypi.yml
- [x] G8-09 [S C] المسؤول عن الدعم والتصعيد محدد. — دليل: VERSION و CHANGELOG.md و README.md و .github/workflows/release-pypi.yml
- [x] G8-10 [S C] اختبارات ما بعد النشر (smoke) محددة. — دليل: VERSION و CHANGELOG.md و README.md و .github/workflows/release-pypi.yml
- [x] G8-11 [L S] موافقة النشر الإنتاجي موثقة (مالك). — دليل: VERSION و CHANGELOG.md و README.md و .github/workflows/release-pypi.yml
- [ ] G8-12 [C] موافقتان (مالك + مراجع مستقل).

## G8b — Commercial Handover & Post-Launch
- [x] G8B-01 [L S C] يحتوي `docs/handover-manifest.json` مفاتيح (`user_guide_path` لملف موجود، `repo_and_env_guide`, `license`, `support_contact`). — دليل: docs/handover-manifest.json و docs/USER_GUIDE.md و docs/COMMERCIAL_HANDOVER.md
- [x] G8B-02 [L S C] يوجد دليل المستخدم النهائي (`docs/USER_GUIDE.md`) يشرح التشغيل والأعطال الشائعة. — دليل: docs/handover-manifest.json و docs/USER_GUIDE.md و docs/COMMERCIAL_HANDOVER.md
- [x] G8B-03 [L S C] يعلن `docs/handover-manifest.json` رخصة المشروع وجرد تراخيص الطرف الثالث (`license_inventory` / SPDX). — دليل: docs/handover-manifest.json و docs/USER_GUIDE.md و docs/COMMERCIAL_HANDOVER.md
- [x] G8B-04 [S C] يوثّق `docs/COMMERCIAL_HANDOVER.md` اتفاقية الدعم/الصيانة مع إخلاء المسؤولية: `"خارج نطاق MES"`. — دليل: docs/handover-manifest.json و docs/USER_GUIDE.md و docs/COMMERCIAL_HANDOVER.md
- [x] G8B-05 [S C] يعلن `docs/handover-manifest.json` ≥ 3 مؤشرات قياس بعد الإطلاق (`analytics.metrics`) مع `privacy_reviewed: true`. — دليل: docs/handover-manifest.json و docs/USER_GUIDE.md و docs/COMMERCIAL_HANDOVER.md
- [x] G8B-06 [S C] (يدوي) عرض تقديمي/مادة تسويقية متطابقة مع الميزات الفعلية دون وعود غير منفذة. — دليل: docs/handover-manifest.json و docs/USER_GUIDE.md و docs/COMMERCIAL_HANDOVER.md
- [ ] G8B-07 [C] (يدوي) محضر استلام تجاري وقانوني موقّع من العميل والمستشار القانوني.

## G9 — Operations
- [ ] G9-01 [S C] الصحة والأخطاء والأداء تُراقب مقابل SLO.
- [ ] G9-02 [S C] الحوادث موثقة مع Postmortem للمهمة.
- [ ] G9-03 [S C] النسخ الاحتياطية تُختبر دورياً.
- [ ] G9-04 [S C] التحديثات الأمنية والاعتماديات تُدار دورياً.
- [ ] G9-05 [S C] تدوير الأسرار/الشهادات مجدول.
- [ ] G9-06 [C] تدريب DR دوري، ومراجعة صلاحيات دورية.
- [ ] G9-07 [S C] التكلفة تُراقب ضمن الميزانية.
- [ ] G9-08 [S C] كل خطأ تشغيل يمر عبر `mes errors` إلى مهمة إصلاح ومسودة PR قبل الإغلاق (`docs/templates/ERROR_MONITORING.md`).

## G10 — Improvement
- [ ] G10-01 [S C] ملاحظات المستخدمين جُمعت وحُللت.
- [ ] G10-02 [S C] مؤشرات النجاح (Brief §4) قيست ورُوجعت.
- [ ] G10-03 [S C] سجل الدين التقني والمخاطر محدّث.
- [ ] G10-04 [S C] مؤشرات DORA/الجودة رُوجعت لتحسين العملية.
- [ ] G10-05 [S C] خارطة الطريق التالية معتمدة.
- [ ] G10-06 [C] مراجعة سنوية للامتثال والمعايير المرجعية.
