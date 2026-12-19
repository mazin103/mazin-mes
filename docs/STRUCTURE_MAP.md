# خريطة هيكل المشروع (`Structure Map`) — Mazin Engineering Standard (MES)

> تغطي هذه الخريطة كل ملف برمجي رئيسي في `mes_cli/` و`scripts/`.

| الملف | الدور والوحدة | المدخلات والمخرجات |
|---|---|---|
| `mes_cli/__init__.py` | تعريف الحزمة ورقم الإصدار (`__version__`) | يُصدّر `__version__` |
| `mes_cli/cli.py` | الموزّع الموحد لـ 20+ أمراً، تهيئة المشاريع، الكشف، التدقيق، التقارير واللوحة | معاملات CLI ← JSON / HTML / MD |
| `mes_cli/validate.py` | غلاف الحزمة فوق المحقّق المستقل | يستدعي `scripts/mes_validate.py` |
| `mes_cli/spec_ops.py` | آلة حالة البوابات (`GATE_ORDER`)، توليد المواصفات (`--ears`/`--delta`/أرشفة)، `sync-agents`, `context`, `doctor`, `ratchet` | ملفات `docs/`, `checklists/` ← حالة وملخصات |
| `mes_cli/v35_ops.py` | إيصالات البوابات المتسلسلة (`SHA-256`/`Ed25519`)، `mes verify`، مسار العيوب (`bug assess/verify`)، ومحلل الانحراف (`analyze`) | مستندات ومخرجات اختبار ← إيصالات JSON |
| `mes_cli/enterprise.py` | تصدير `SARIF 2.1.0`، الماسحات العميقة، لوحة المحافظ متعددة المستودعات، وخطافات Git | مخرجات تدقيق ← SARIF / Portfolio HTML |
| `mes_cli/agent.py` | الوكيل الهندسي المقيّد متعدد المزودين مع `edit_project_file` وعزل `git worktree` | هدف المشروع + Env Keys ← تعديلات معزولة + سجل |
| `mes_cli/mcp_client.py` | عميل `JSON-RPC 2.0` عبر `stdio` لخوادم MCP الخارجية | `mcp_config.json` ← أدوات MCP مضافة للوكيل |
| `mes_cli/blueprint.py` | فحوص المخطط المسبق: قرارات المعمارية، رموز التصميم، ومصادر الوثائق الحالية | `docs/ARCHITECTURE_DECISIONS.json` · `design-tokens.json` · `doc-sources.json` ← تقرير فحص |
| `mes_cli/tasks.py` | ملفات المهام المنظمة (`Context/Task/Constraints/Output shape`) وبناء برومبت الوكيل منها | `.mes-artifacts/tasks/TASK-*.md` ← برومبت منظم |
| `mes_cli/guardrails.py` | الموافقة البشرية: قرارات معلّقة تمنع البوابات، مسارات محمية، وأفعال مدمِّرة | `mes.config.yml` + `.mes-artifacts/{decisions,approvals}` ← allow/deny |
| `mes_cli/review.py` | بوابة ما قبل الدمج: تحقق + أسرار + اختبارات + مراجعة الفرق، بإيصال موقّع | جذر المشروع ← `.mes-artifacts/review.{json,md}` وإيصال `REVIEW` |
| `mes_cli/errors_ops.py` | توجيه أخطاء التشغيل: تطبيع، بصمة ثابتة، خطورة، مهمة إصلاح ومسودة PR | تقرير خطأ (JSON أو traceback) ← `.mes-artifacts/errors/ERR-*.json` |
| `mes_cli/resources.py` | تحديد جذر موارد الحزمة (`MES_HOME` / `bundled`) وضبط UTF-8 | البيئة ← مسار الموارد الموثوق |
| `mes_cli/init_cli.py` | نقطة الدخول الموضعية لأمر `mes-init` | مسار الهدف + خيارات ← استدعاء `init_project` |
| `mes_cli/minimal_init.py` | وضع التهيئة المصغّر (`mes init --minimal` / `--profile minimal`): خمسة ملفات فقط | مسار الهدف + اللغة ← `AGENTS.md`، `docs/GUARDRAILS.md`، `.github/workflows/mes-review.yml`، `mes.config.yml`، سطر `.gitignore` |
| `scripts/mes.py` | مشغّل CLI مباشر من نسخة المستودع دون تثبيت | `sys.argv` ← `mes_cli.cli.main` |
| `scripts/agent.py` | مشغّل مباشر للوكيل من مجلد `scripts/` | `sys.argv` ← `mes_cli.agent.run_agent` |
| `scripts/mes_validate.py` | المُحقِّق المستقل الشامل للبوابات `none` و`G0..G10` (`G3b, G4-UX, G4-UI, G5b, G5c, G8b`) | جذر المشروع ← تقرير نجاح/أخطاء ثنائي اللغة |
