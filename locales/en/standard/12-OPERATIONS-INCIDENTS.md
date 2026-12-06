# 12 — Operations and Incident Management

## Incident Roles
| Role | Responsibility |
|---|---|
| Incident Commander (IC) | Leads, decides, and coordinates; does not perform hands-on technical fixes |
| Operations/Tech Lead | Diagnosis and remediation |
| Communications | Updates to users/management on a defined cadence |
| Scribe | Chronological log of events and decisions |
In small teams one person may hold multiple roles, but always name the roles explicitly.

## Severity
| Level | Criteria | Response |
|---|---|---|
| Sev1 | Total outage / data loss or leak / active security breach | Immediate, IC assigned, updates every 30 minutes |
| Sev2 | Severe degradation of a core function | Within 1 hour |
| Sev3 | Limited impact / workaround available | Business hours |
| Sev4 | Observation / improvement | Scheduled |

## Incident Lifecycle
**Detect → Triage & Classify → Contain/Mitigate (priority: stop the bleeding, not root-cause analysis) → Fix → Verify → Close → Postmortem.**

## Security/Privacy Incidents
Isolate without destroying evidence, revoke potentially compromised secrets, assess data scope, **notify authorities and affected individuals within legal deadlines** (e.g., 72 hours in Egypt and GDPR), document every step, and involve legal counsel. EU CRA: reporting obligations for covered products (see References).

## Blameless Postmortem
- Within 5 business days of a major incident. Focuses on **systems and processes**, not individuals.
- Contents: summary, impact, timeline, root cause and contributing factors (5 Whys/Fishbone), what went well, what failed, **corrective actions with owner and due date**.
- Template: `docs/templates/INCIDENT_POSTMORTEM.md`. Track corrective actions to closure.

## Runbooks
For every alert or known scenario: symptoms, diagnosis, action, escalation, verification, rollback. Template: `docs/templates/RUNBOOK.md`. Rehearse in Game Days.

## On-Call
Clear schedule, sustainable load limits, structured handoff, low-noise alerting (every alert must be actionable).

## Change Management
Small frequent changes are better than large infrequent ones; freeze windows when needed; change log linked to incidents.

## Routine Maintenance
Security patches, secret and certificate rotation (with pre-expiration alerts), restore testing, access reviews, cost reviews, orphaned resource cleanup.

## Decommissioning (End of Life)
Decommissioning plan: user notice, data export/migration, secure deletion per retention policy, revocation of secrets, DNS records, and resources.
