# دليل المستخدم النهائي — Mazin Engineering Standard (MES)

## 1. البدء السريع
- ثبّت عبر `pipx install .` أو شغّل مباشرةً `python -X utf8 scripts/mes.py --help`.
- ابدأ بمشروعك: `mes init ./my-app --profile standard --lang ar --auto`.

## 2. المهام اليومية
- أنشئ مواصفة بـ EARS: `mes spec new . "Feature Title" --ears --delta`.
- تحقّق من التزام البوابات: `mes gate status .` و`mes validate --root . --strict`.
- انتقل لبوابة مع إيصال: `mes gate advance . G0` ثم افحص دون اتصال `mes verify .`.
- أصلح الأخطاء بمنهجية: `mes bug assess . --title "..." --test-cmd "..."` ثم `mes bug verify . BUG-001`.

## 3. حل الأعطال الشائعة
- في حال فشل `mes verify`: راجع الملف المذكور في `drifted_files` وتأكد من إعادة التحقق قبل اعتماد التغيير.
- في حال ظهور أخطاء UTF-8 على Windows: شغّل بـ `python -X utf8`.
