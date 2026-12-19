# Mazin Engineering Standard (MES) & Workbench v3.6

**[English README](README.md)** · **[دليل المساهمة](CONTRIBUTING.md)** · **[سجل التغييرات](CHANGELOG.md)** · **[الترخيص (MIT)](LICENSE)**

**إطار عمل هندسي موحّد ومنصة أدوات محلية (بنسختين كاملتين: العربية والإنجليزية)** مصمم للمطورين الأفراد، وشركات البرمجة، ووكلاء الذكاء الاصطناعي (**Antigravity، Claude Code، Cursor، GitHub Copilot، Codex، Gemini CLI**، ووكيل مدمج متعدد المزوّدين، وحزمة `skills/` مفتوحة، مع 17 بوابة `G0..G10` تشمل `G3b, G4-UX, G4-UI, G5b, G5c, G8b` ورسائل تحقق ثنائية اللغة) دون أي اعتماديات تشغيل خارجية.

![استعراض أوامر MES v3.5](docs/assets/mes-demo.svg)

---

## جرّبه من المتصفح

دون تثبيت ودون حساب: افتح <https://codespaces.new/mazin103/mazin-mes> لتحصل على حاوية بايثون فيها
MES مثبَّت من هذا المستودع نفسه (`pip install -e .`)، فيُخبرك `mes --version` بالالتزام الذي تنظر إليه.

```bash
mes --version
mes validate demo     # مشروع العرض يفشل في فحص واحد حقيقي، وهذا مقصود
cat demo/README.md    # مسار من خمس خطوات: أصلح السبب، اجتز G0، ثم تحقق من الإيصال
```

---

## التثبيت والتشغيل السريع
### ١) التثبيت من PyPI
```bash
# تثبيت أداة CLI مباشرة عبر pipx (Python 3.10+ دون اعتماديات خارجية)
pipx install mazin-mes

# لو عايز آخر كوميت بدل الإصدار المنشور، ثبّت من GitHub:
# pipx install "git+https://github.com/mazin103/mazin-mes.git"
```

### ١-ب) التثبيت بضغطة واحدة / سطر واحد من GitHub
```powershell
# Windows (سطر واحد يحمّل الحزمة ويفكها ويثبّت الأوامر العالمية + إضافة Antigravity)
$d="$env:USERPROFILE\.local\share\mes-src"; $z="$env:TEMP\mes.zip"; Invoke-WebRequest "https://github.com/mazin103/mazin-mes/archive/refs/heads/main.zip" -OutFile $z; Remove-Item $d -Recurse -Force -EA 0; Expand-Archive $z "$env:TEMP\mes_x" -Force; Move-Item (Get-ChildItem "$env:TEMP\mes_x" | Select-Object -First 1).FullName $d; & "$d\install.ps1"
```
```bash
# macOS / Linux (سطر واحد للتحميل والتثبيت الكامل)
mkdir -p "$HOME/.local/share" && curl -fsSL "https://github.com/mazin103/mazin-mes/archive/refs/heads/main.tar.gz" | tar -xz -C "$HOME/.local/share" && mv "$HOME/.local/share/"*-main "$HOME/.local/share/mes-src" 2>/dev/null || true && bash "$HOME/.local/share/mes-src/install.sh"
```

### ٢) التثبيت بالنقر المزدوج أو من المجلد المحلي (CLI + إضافة Antigravity)
- **Windows (نقر مزدوج مباشر):** بعد فك الضغط انقر نقراً مزدوجاً على **`install.bat`** (أو شغّل `.\install.ps1` في PowerShell).
- **macOS / Linux:** `bash install.sh`
- **عبر Python محلياً:** `pipx install .` أو `pip install -e .` (يوفّر `mes`، `mazin-mes`، `mes-init`، `mes-validate`).

### ٣) أسرع بداية: خمسة ملفات (`--minimal`)

```bash
mes init ./my-app --minimal --lang ar
mes validate --root ./my-app
```

يكتب فقط `AGENTS.md` و`docs/GUARDRAILS.md` و`.github/workflows/mes-review.yml` و`mes.config.yml` وسطر `.mes-artifacts/` في `.gitignore`، ويعدّي التحقق من أول مرة. والترقية لاحقاً (`mes init ./my-app --profile standard`) تضيف المجموعة الكاملة بجانبها دون حذف أي منها.

### ٤) الاستخدام خلال 30 ثانية
```bash
# تهيئة ذكية تلقائية (بالعربية أو الإنجليزية --lang en) مع مزامنة الوكلاء وبناء السياق
mes init ./my-app --name "My App" --profile standard --lang ar --auto

# فحص الجاهزية وكشف التقنيات ومعاينة خطة الاعتماديات
mes doctor ./my-app
mes detect ./my-app
mes prepare ./my-app              # معاينة فقط؛ أضف --install للتنفيذ

# إنشاء مواصفة متتبَّعة أو تفاضلية بصيغة EARS ثم أرشفتها، وتثبيت خطاف الحماية
mes spec new ./my-app "OAuth Login" --delta --ears
mes spec archive ./my-app FR-001
mes install-hooks ./my-app

# ملخص السياق المضغوط وبوابات الجودة بإيصالات مشفرة ومفردات (VERIFIED / ACCEPTED-RISK)
mes context ./my-app --compact --stdout
mes gate status ./my-app
mes gate advance ./my-app G1 --outcome VERIFIED
mes verify ./my-app

# مسار إصلاح الأخطاء (fail-to-pass) وتشغيل الاختبارات ومحلل الانحراف بين المواصفة والكود
mes bug assess ./my-app --title "Fix edge case" --test-cmd "python -m unittest"
mes bug verify ./my-app BUG-001
mes test-run ./my-app --cmd "python -m unittest discover -s tests"
mes analyze ./my-app

# التدقيق العميق + كامل تاريخ Git + تصدير SARIF 2.1.0 + خط الأساس + اللوحة + المحافظ المتعددة
mes audit ./my-app --deep --git-history --all-commits --sarif
mes score ./my-app --save-baseline
mes report ./my-app
mes dashboard ./my-app
mes release-check ./my-app
mes portfolio ./projects --discover --github-summary

# تشغيل الوكيل المقيّد (مع خوادم MCP اختيارية) في شجرة معزولة ثم معاينة ودمج التغييرات
mes agent run ./my-app --goal "Implement FR-001 with tests" --provider gemini --worktree --mcp-config mcp_config.json --allow-checks
mes agent run ./my-app --task TASK-001 --worktree   # البرومبت يُبنى من ملف مهمة منظم

# ضوابط 3.7: قرارات قبل الكود، تصميم قبل الشاشات، وثائق حالية، مهام منظمة، قرارات للإنسان، موافقات، مراجعة، وأخطاء
mes arch init ./my-app && mes docs init ./my-app && mes ui init ./my-app
mes arch check ./my-app && mes docs check ./my-app && mes ui check ./my-app
mes task new ./my-app "أضف نقطة صحة" --task "GET /health يرجع 200" --context "app.py فيه مسار واحد" \
  --constraints "بلا اعتماديات جديدة" --output-shape "نقطة + اختبار" --done-when "pytest tests/test_health.py"
mes decision request ./my-app --question "أي نموذج مصادقة؟" --option "جلسات" --option "JWT"
mes guard check ./my-app --action "alembic downgrade -1"   # يخرج 1 حتى يوافق إنسان
mes review ./my-app --base origin/main                     # ما يشغّله CI على كل Pull Request
mes errors ingest ./my-app --file error.json --source sentry && mes errors plan ./my-app ERR-xxxxxxxxxx
mes agent diff ./my-app
mes agent apply ./my-app
mes agent cleanup ./my-app --all
```

---

## كيف تختار الـ Profile
| Profile | متى | مثال |
|---|---|---|
| **Minimal** | أول خمس دقائق في أي مشروع: قواعد الوكيل والضوابط وفحص طلبات الدمج | ٥ ملفات بلا بوابات — مدخل لا مستوى تسليم؛ ارقِ قبل أي مستخدم حقيقي |
| **Lite** | تجربة/سكربت/أداة شخصية بلا بيانات حساسة | محوّل ملفات لمطوّر واحد |
| **Standard** | منتج له مستخدمون حقيقيون | متجر صغير، SaaS داخلي |
| **Critical** | مال/صحة/هوية/بيانات شخصية واسعة/تنظيم | بوابة مدفوعات، تطبيق مالي |
> التفاصيل وقواعد الترقية الفورية: [`standard/01-PROFILES.md`](standard/01-PROFILES.md).

## خريطة الحزمة
| المسار | المحتوى |
|---|---|
| [`mes_cli/`](mes_cli/__init__.py) | حزمة Python المعيارية الموحّدة (`cli.py`, `agent.py`, `spec_ops.py`, `enterprise.py`, `validate.py`, `resources.py`, `init_cli.py`) |
| [`locales/en/`](locales/en/AGENTS.md) | الطبعة الإنجليزية الكاملة من MES (`mes init --lang en`) |
| [`AGENTS.md`](AGENTS.md) | **نواة** تعليمات الوكيل + ملفات التكيّف (`CLAUDE.md`، `.cursor/rules/mes.mdc`، `.github/copilot-instructions.md`) |
| [`mes.config.yml`](mes.config.yml) | Profile والبوابة الحالية والوضع واللغة |
| [`standard/`](standard/00-PRINCIPLES.md) | المعيار المفصّل (18 ملفاً تشمل الوحدات 00–15 والقاموس و[`testing-matrix.json`](standard/testing-matrix.json)) |
| [`playbooks/`](playbooks/NEW_PROJECT.md) | 7 أدلة عمل (جديد، قائم، ميزة، إصلاح، هيكلة/ترحيل، تدقيق أمني، ميزة AI) |
| [`checklists/`](checklists/QUALITY_GATES.md) | 9 قوائم فحص تشمل 17 بوابة (`G0–G10`) و`DoD` والإطلاق والأمن والوصول والخصوصية و`AI` والجاهزية |
| [`docs/`](docs/PROJECT_BRIEF.md) | وثائق المشروع، 38 قالباً بصيغ Markdown/JSON (`docs/templates/` تشمل `test-plan.json` و`test-results.json`)، والنماذج في [`docs/examples/blueprints/`](docs/examples/blueprints/mena-fullstack-sqlite/README.md) |
| [`prompts/`](prompts/01_START_NEW_PROJECT.md) | أوامر جاهزة: بدء، مشروع قائم، تدقيق، مراجعة، تقرير |
| `tests/` | اختبارات المُحقِّق، سلامة الوكيل، المؤسسات، وWorkbench |
| [`GOVERNANCE.md`](GOVERNANCE.md) · [`CHANGELOG.md`](CHANGELOG.md) · [`MIGRATION_FROM_V1.md`](MIGRATION_FROM_V1.md) | حوكمة الإطار والتغييرات والترحيل |

## اختبارات الحزمة نفسها
```bash
python -m compileall -q mes_cli scripts tests
python -X utf8 scripts/mes.py validate --root . --template
python -X utf8 -m unittest discover -s tests -v
```

## الترخيص
رخصة **MIT** — انظر [`LICENSE`](LICENSE).
