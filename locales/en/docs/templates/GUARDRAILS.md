# Guardrails

> This policy is **enforced** by the commands `mes guard` and `mes decision`. The file declares it; the checks compare against it.

## Protected paths
| Path | Why it is protected | Who approves |
|---|---|---|
| `mes.config.yml` | sets the profile, the gate and project limits | project owner |
| `checklists/QUALITY_GATES.md` | no gate item is marked done without evidence | project owner |
| `docs/DECISION_LOG.md` | the decision and exception log | project owner |
| `docs/ARCHITECTURE_DECISIONS.json` | architecture decided before code | project owner |
| `docs/doc-sources.json` | the current documentation source per dependency | project owner |
| `docs/design-tokens.json` | the approved design system | project owner |
| `migrations/*` | schema changes are hard to undo | project owner + data owner |
| `.github/workflows/*` | the CI gate itself | project owner |

An agent never writes a protected path on its own: the write returns `approval_required` with a request id, and the human runs
`mes guard approve REQ-001 --by "name"`.

## Approval owners
| Name | Role | Approves |
|---|---|---|
| TODO | project owner | everything above, plus architecture decisions |
| TODO | data owner | migrations and data deletion |

## Destructive actions
Always an approval request: deleting files or data, `DROP/TRUNCATE`, `DELETE` without a condition, migration rollback,
`git push --force`, `git reset --hard`, `git clean`, branch deletion, `terraform destroy/apply`, `kubectl delete`,
`docker system prune`, publishing (`twine upload` / `npm publish` / `gh release create`), `curl | sh`, and anything aimed at production.

## Risk tiers
| Tier | When | What happens |
|---|---|---|
| `auto` | Reversible, in scope, small blast radius (read, edit a source file, run a test) | Runs, and the decision is logged to `.mes-artifacts/guard-log.jsonl` |
| `notify` | Notable but reversible (delete a branch, `docker system prune`, edit `docs/doc-sources.json` or `design-tokens.json`) | Runs, is logged, and shows up as a warning in `mes review` |
| `approve` | Irreversible or high impact (delete data, roll back a migration, `force-push`, publish, production) or a governance file | **Blocked** until a named person approves that exact action |

An approval is bound to the action itself: actor, tool, target, parameter hash (`params_sha256`), timestamp,
expiry (24 hours by default) and **a single use** (`--uses` to allow more). An approval for
`alembic downgrade -1` does not authorise `rm -rf /data`, and it cannot be replayed.

`guard_mode` is the escape hatch only: `enforce` (default, applies the tiers) / `warn` (downgrades `approve` to `notify`) / `off`.

## Commands
```bash
mes guard check . --action "alembic downgrade -1"     # allowed? (exits 1 when blocked)
mes guard request . --action "..." --reason "..."    # an agent asks for approval
mes guard approve REQ-001 --by "name" --note "..."   # a human approves (--deny to refuse)
mes guard pending .                                  # what is waiting for a human
mes guard scan .                                     # where destructive commands live in scripts and CI
mes decision request . --question "..." --option A --option B
mes decision resolve DEC-001 --choice B --by "name"
```
