# Release Readiness Checklist

- [ ] REL-01 Release version and build/commit SHA documented (SemVer).
- [ ] REL-02 Release scope and Release Notes approved.
- [ ] REL-03 Acceptance criteria met; no unaccepted S1/S2 defects.
- [ ] REL-04 Required tests passing (outputs attached).
- [ ] REL-05 Security scan results reviewed; SBOM attached.
- [ ] REL-06 Environment configuration and secrets verified (compared against Staging).
- [ ] REL-07 Migrations reviewed and tested; zero-downtime compatible or maintenance window announced.
- [ ] REL-08 Fresh backup taken; restore tested per Profile.
- [ ] REL-09 Health checks, dashboards, alerts, and SLOs active.
- [ ] REL-10 Rollback plan written with clear decision criteria (when to roll back, who decides).
- [ ] REL-11 Feature flags / progressive rollout configured where needed.
- [ ] REL-12 Support and incident response owner assigned; user communications ready.
- [ ] REL-13 Production release approval documented (name, role, and date).
- [ ] REL-14 Post-deployment smoke tests and intensive monitoring scheduled.
- [ ] REL-15 Compliance: legally required notices, licenses, and approvals satisfied.
