# مراقبة الأخطاء وحلقتها (Error monitoring)

> الهدف: كل خطأ في التشغيل يصل كتذكرة قابلة للتكرار، لا كسطر في سجل يمر دون أثر.

## 1) من أين تصل الأخطاء
| المصدر | الطريقة |
|---|---|
| Sentry / Bugsnag / GlitchTip | Webhook أو تصدير JSON → `mes errors ingest . --file error.json --source sentry` |
| سجل الخادم | آخر traceback → `mes errors ingest . --text "$(tail -n 40 app.log)" --source log` |
| تقرير مستخدم | نص الخطأ كما وصلك → `--text` مع `--environment production` |

## 2) ماذا يفعل MES بالخطأ
- **تطبيع:** النوع، الرسالة، أعلى إطار (`file:line in function`)، البيئة، الإصدار.
- **بصمة ثابتة:** نفس الخطأ لا يُنشئ تذاكر مكررة؛ يزيد `occurrences` ويحدّث `last_seen`.
- **تقدير خطورة:** S1–S4 كبداية (يمكن تجاوزه بـ`--severity`).
- **تخطيط الإصلاح:** `mes errors plan . ERR-xxxx` يُنشئ مهمة منظمة + مسودة Pull Request.

## 3) الحلقة الكاملة
```bash
mes errors ingest . --file error.json --source sentry
mes errors list .
mes errors plan . ERR-xxxx            # TASK + مسودة PR + اسم الفرع
git switch -c fix/err-xxxx
mes agent run . --task TASK-00N --worktree
mes bug assess . --title "..." --test-cmd "pytest -q tests/test_x.py"
mes bug verify . BUG-001
mes review .                          # بوابة ما قبل الدمج
mes errors resolve . ERR-xxxx --note "أُصلح في #PR"
```

## 4) قواعد
- لا إصلاح بلا اختبار انحدار يفشل قبل الإصلاح وينجح بعده.
- لا تُغلق خطأً بلا سبب مكتوب (`--status ignored` + `--note`).
- بيانات الخطأ قد تحمل بيانات شخصية: نظّفها قبل حفظها أو مشاركتها.
