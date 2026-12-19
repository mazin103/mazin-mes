# دليل المستخدم النهائي — Mazin Engineering Standard (MES)

## 1. البدء السريع
- ثبّت عبر `pipx install .` أو شغّل مباشرةً `python -X utf8 scripts/mes.py --help`.
- ابدأ بمشروعك: `mes init ./my-app --profile standard --lang ar --auto`.

## 2. المهام اليومية
- أنشئ مواصفة بـ EARS: `mes spec new . "Feature Title" --ears --delta`.
- تحقّق من التزام البوابات: `mes gate status .` و`mes validate --root . --strict`.
- انتقل لبوابة مع إيصال: `mes gate advance . G0` ثم افحص دون اتصال `mes verify .`.
- أصلح الأخطاء بمنهجية: `mes bug assess . --title "..." --test-cmd "..."` ثم `mes bug verify . BUG-001`.

## 2ب. الضوابط الثمانية (v3.7) — بالأوامر
| تريد | الأمر |
|---|---|
| تثبيت قرارات المعمارية قبل الكود | `mes arch init .` ثم املأ `docs/ARCHITECTURE_DECISIONS.json` ثم `mes arch check .` |
| تصميم قبل الشاشات (مسافات/حالات أزرار/تباين) | `mes ui init .` ثم `mes ui check .` (يطبع نسبة تباين كل زوج ألوان) |
| وثائق حالية لا ذاكرة نموذج | `mes docs init .` ثم املأ `docs/doc-sources.json` ثم `mes docs check .` |
| مهمة منظمة للوكيل | `mes task new . "العنوان" --task "..."` ثم `mes agent run . --task TASK-001` |
| قرار يخصك أنت | `mes decision request . --question "..." --option A --option B` ثم `mes decision resolve DEC-001 --choice B --by "اسمك"` |
| فعل مدمِّر ينتظر موافقتك | `mes guard pending .` ثم `mes guard approve REQ-001 --by "اسمك"` |
| مراجعة قبل الدمج | `mes review . --base origin/main` |
| خطأ تشغيل يصبح إصلاحاً مقترحاً | `mes errors ingest . --file error.json` ثم `mes errors plan . ERR-xxxxxxxxxx` |

> القرار المعلّق `blocking` يمنع `mes gate advance` حتى تحسمه.
> الموافقة مربوطة بالفعل نفسه: صلاحية ٢٤ ساعة افتراضياً (`guard_approval_ttl_hours`) و**استخدام واحد**
> (`mes guard approve REQ-001 --by "اسمك" --uses 2` لزيادتها).
> درجات الخطر: `auto` يُنفَّذ ويُسجَّل، `notify` يُنفَّذ ويُبلَّغ، `approve` يُمنع حتى موافقتك.
> بنود وقواعد 3.7 الجديدة تحذير لا خطأ حتى ترفع `mes_version` إلى 3.8.0.

## 3. حل الأعطال الشائعة
- في حال فشل `mes verify`: راجع الملف المذكور في `drifted_files` وتأكد من إعادة التحقق قبل اعتماد التغيير.
- في حال ظهور أخطاء UTF-8 على Windows: شغّل بـ `python -X utf8`.
