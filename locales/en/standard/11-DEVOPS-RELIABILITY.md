# 11 — DevOps and Reliability (SRE)

## Environments
| Environment | Purpose | Data |
|---|---|---|
| Local/Dev | Development | Synthetic |
| Test/CI | Automated testing | Synthetic, ephemeral |
| Staging | Production-like rehearsal | Anonymized/synthetic |
| Production | End users | Real, maximum protection |
Separate accounts and credentials across environments. No connections from staging/dev to production databases.

## Minimum CI/CD Pipeline (Standard)
```
commit → lint → typecheck → unit → build → integration → SAST/SCA/secrets → SBOM
      → (artifact signed) → deploy staging → smoke/E2E → [approval] → deploy prod → smoke → monitor
```
- Every step is blocking. A green build alone does not mean security readiness.
- **IaC** (Terraform/OpenTofu/Pulumi, etc.) reviewed as code; `plan` is reviewed before `apply`.
- **Build once, deploy many**: the exact same artifact across environments.
- Deployment strategies: Rolling / Blue-Green / Canary based on risk, with **Feature Flags** to decouple deployment from release.

## Containers
Minimal updated base images, non-root user, no secrets in the image, vulnerability scanning, digest pinning, resource limits, health/readiness probes.

## Observability
Three pillars + events: **Metrics, Logs, Traces** (OpenTelemetry as the open standard), with correlation IDs. Dashboards: health, RED (Rate/Errors/Duration) for services, USE (Utilization/Saturation/Errors) for resources.

## SLI / SLO / Error Budget
- **SLI**: User experience measurement (successful request ratio, latency < threshold).
- **SLO**: Target (e.g., 99.9% success over 30 days). **Error budget** = 100% − SLO, governing release velocity vs. stability.
- Alert on **burn rate** and user-facing symptoms, not on every raw metric.
- Template: `docs/templates/SLO.md`.

## Reliability and Recovery
- Approved **RPO/RTO**; tested backups; periodic DR drills (Critical).
- Failure mode analysis: for every component, define what happens when it fails, how it is detected, and how it recovers.
- Load shedding, rate limits, backpressure, timeouts, retries with backoff, idempotency.
- **Rollback**: written and tested plan; data changes are designed to be reversible or safe to roll forward.

## Cost (FinOps)
Resource tagging, budgets and alerts, periodic review, right-sizing, cost estimation for every major feature.

## Sustainability
Reasonable resource measurement and usage, shutting down unused environments, avoiding excessive storage/transfer.

## Operational Readiness Checklist
`checklists/OPERATIONAL_READINESS.md`.
