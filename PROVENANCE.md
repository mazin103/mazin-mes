# Provenance / إثبات المصدر

| | |
| --- | --- |
| Author | Mazin Mohamed |
| Copyright | (c) 2026 Mazin Mohamed |
| License | MIT, see [LICENSE](https://github.com/mazin103/mazin-mes/blob/main/LICENSE) |
| Release | v3.6.3 (latest) |
| Repository | https://github.com/mazin103/mazin-mes |

## كيف تتأكد إن النسخة اللي معاك هي نسختي

1. الـtag: `git log -1 <tag>` بيوريك الكوميت اللي اتبنى عليه الإصدار (استخدم وسم الإصدار اللي في صفحة Releases).
2. بصمة الأرشيف: نفّذ الأمر ده على نفس الـtag

   ```
   git archive --format=tar.gz --prefix=mes/ <tag> | sha256sum
   ```

   وقارن الناتج بالبصمة المكتوبة في صفحة الإصدار نفسه. `PROVENANCE.sha256` هو بصمة الإصدار الأول v3.6.0،
   والبصمة الزمنية `PROVENANCE.sha256.ots` تخصها هي.
3. ملف `PROVENANCE.sha256.ots` (لو موجود) هو بصمة زمنية موثّقة على البصمة نفسها، تتأكد منها بـ `ots verify`.

## معنى ده إيه

البصمة بتثبت إن المحتوى ده بالظبط كان موجود في التاريخ ده. مش بديل عن إيداع رسمي لحق المؤلف
في جهاز الملكية الفكرية (EGIPA) في مصر، وده اختياري وبيدي شهادة إيداع بتاريخ.
