# Error monitoring and its loop

> The goal: every runtime error arrives as a reproducible ticket, not as a log line nobody reads.

## 1) Where errors come from
| Source | How |
|---|---|
| Sentry / Bugsnag / GlitchTip | webhook or JSON export → `mes errors ingest . --file error.json --source sentry` |
| Server log | the last traceback → `mes errors ingest . --text "$(tail -n 40 app.log)" --source log` |
| A user report | the error text as it arrived → `--text` with `--environment production` |

## 2) What MES does with it
- **Normalize:** type, message, top frame (`file:line in function`), environment, release.
- **Stable fingerprint:** the same error never opens a second ticket; it increments `occurrences` and updates `last_seen`.
- **Severity guess:** S1–S4 as a starting point (override with `--severity`).
- **Fix planning:** `mes errors plan . ERR-xxxx` creates a structured task and a pull-request draft.

## 3) The full loop
```bash
mes errors ingest . --file error.json --source sentry
mes errors list .
mes errors plan . ERR-xxxx            # task + PR draft + branch name
git switch -c fix/err-xxxx
mes agent run . --task TASK-00N --worktree
mes bug assess . --title "..." --test-cmd "pytest -q tests/test_x.py"
mes bug verify . BUG-001
mes review .                          # the pre-merge gate
mes errors resolve . ERR-xxxx --note "fixed in #PR"
```

## 4) Rules
- No fix without a regression test that fails before it and passes after it.
- Never close an error without a written reason (`--status ignored` plus `--note`).
- Error payloads can carry personal data: scrub before storing or sharing them.
