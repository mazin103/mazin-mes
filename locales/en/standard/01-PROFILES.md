# 01 — Profiles: Risk-Based Proportionality

## How to Choose
Ask in order; the first "Yes" determines the Profile:

1. Does it touch **money, health, physical safety, official identity, or personal data at scale**, or is it explicitly regulated? → **Critical**
2. Does it have **real users** beyond the developer, data others rely on, or will it be publicly deployed? → **Standard**
3. Otherwise (experiment, personal tool, throwaway prototype) → **Lite**

When in doubt, choose the higher profile. Changing the Profile is a decision recorded in `docs/DECISION_LOG.md`. **Upgrading is mandatory** once a project exceeds its current level's criteria.

## Level 0 — Minimal (the first five minutes)
`mes init . --minimal` (or `--profile minimal`) writes five files only: a short `AGENTS.md`, a short `docs/GUARDRAILS.md`, `.github/workflows/mes-review.yml`, `mes.config.yml`, and the `.mes-artifacts/` line in `.gitignore`. No gates and no full document set, and `mes validate --strict` passes on the first run.

It is an **on-ramp, not a delivery level**: it records no gates (the validator rejects any `current_gate` other than `none` at this profile), and upgrading to Lite or Standard is mandatory before real users, personal data, authentication, or payments. Upgrading deletes nothing: `mes init . --profile standard` adds the full set next to the existing files.

## What Changes Across Levels

| Area | Lite | Standard | Critical |
|---|---|---|---|
| Required Gates | G1, G5, G6, G8* | G1–G8 (+G9 post-launch) | All G1–G10 |
| Project Brief | Short paragraph | Full | Full + stakeholder review |
| SRS & Acceptance Criteria | List of stories/requirements | Full SRS | SRS + formal review + mandatory traceability |
| Architecture | Paragraph + simple diagram | Document + C4 L1–L2 + ADRs | + C4 L3 + independent architecture review |
| Threat Model | Concise risk list | STRIDE for key flows | Comprehensive STRIDE + independent security review |
| ASVS 5.0 Baseline | L1 (advisory) | L1 mandatory, L2 for sensitive areas | L2 mandatory, L3 for critical components |
| Testing | Critical paths | Full pyramid + core E2E | + Independent Performance/Recovery/Security testing |
| Accessibility | Basic check | WCAG 2.2 AA + automated & manual testing | + Independent audit |
| CI | lint + test | + typecheck + security + build | + blocking policies + signing/provenance |
| SBOM / Supply Chain | lockfile | SBOM + dependency scanning | + documented SLSA target + signing |
| SLO & Observability | None | Published SLO + basic alerts | SLO + error budget + tested alerts |
| Backups | As needed | Scheduled + restore test | Approved RPO/RTO + periodic DR drills |
| Production Approval | Owner | Owner | Dual approval (owner + independent reviewer) |
| Postmortem | Optional | For Sev1/Sev2 incidents | For every impactful incident |

\* Lite: G8 means a "shortened launch checklist" when releasing to any external user.

## Immediate Upgrade Triggers
Upgrade the Profile immediately if:
- Authentication, payments, or personal data are added → at least Standard.
- Storage of health/financial/identity data or processing children's data is added → Critical.
- Other parties depend operationally on the system (SLA) → Standard+.
- An AI agent with permission to execute real actions (pay, delete, send) is added → at least Standard + `standard/08`.

## Examples
> An internal tool to convert CSV files used by a single developer: **Lite**.
> A small retail inventory-management app: **Standard** (real users and operational data; upgrades to **Critical** if it processes payments or sensitive regulated data).
> A small e-commerce store: **Standard** (upgrades to Critical if it stores payment cards itself — and it is better not to).
