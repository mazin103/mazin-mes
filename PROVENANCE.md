# Provenance / إثبات المصدر

| | |
| --- | --- |
| Author | Mazin Mohamed |
| Copyright | (c) 2026 Mazin Mohamed |
| License | MIT, see [LICENSE](https://github.com/mazin103/mazin-mes/blob/main/LICENSE) |
| Release | v3.6.0 |
| Repository | https://github.com/mazin103/mazin-mes |

## كيف تتأكد إن النسخة اللي معاك هي نسختي

1. الـtag: `git log -1 v3.6.0` بيوريك الكوميت اللي اتبنى عليه الإصدار.
2. بصمة الأرشيف: نفّذ الأمر ده على نفس الـtag

   ```
   git archive --format=tar.gz --prefix=mes/ v3.6.0 | sha256sum
   ```

   وقارن الناتج بالبصمة المنشورة في صفحة الإصدار وفي `PROVENANCE.sha256`.
3. ملف `PROVENANCE.sha256.ots` (لو موجود) هو بصمة زمنية موثّقة على البصمة نفسها، تتأكد منها بـ `ots verify`.

## معنى ده إيه

البصمة بتثبت إن المحتوى ده بالظبط كان موجود في التاريخ ده. مش بديل عن إيداع رسمي لحق المؤلف
في جهاز الملكية الفكرية (EGIPA) في مصر، وده اختياري وبيدي شهادة إيداع بتاريخ.
