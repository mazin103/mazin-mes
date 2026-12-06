# Playbook — New Project

**Goal:** Move from an idea to a running product with minimal risk. **Round 1 = analysis and planning only, with no product code.**

## Steps
1. **Select the Profile** (`standard/01-PROFILES.md`) and record it in `mes.config.yml`.
2. **G1 Discovery**: Complete `docs/PROJECT_BRIEF.md`. Separate facts, assumptions, and open questions. Analyze users and stakeholders. Create an initial `docs/RISK_REGISTER.md`.
3. **Rapid Feasibility**: Alternatives (buy/build/integrate), rough operating cost, legal/privacy risks, and external dependencies.
4. **G2 Requirements**: SRS from `docs/templates/REQUIREMENTS_SRS.md`, MVP scope and non-goals, acceptance criteria, and initial traceability.
5. **G3 Architecture**: Alternatives + ADRs + C4 + trust boundaries + initial Threat Model + data design.
6. **G4 Design**: Flows, states, RTL, and accessibility.
7. **Present foundations for approval** (≤ 2-page summary + required decisions) **before** writing product code.
8. **Phased plan** with gates and exit criteria per phase, starting with a thin vertical slice (Walking Skeleton) from UI to deployment.
9. After approval: **G5** incrementally (small slices), CI from day one, and tests alongside features.
10. **G6→G8** then release. Then **G9/G10**.

## Round 1 Deliverables
Understanding summary · Facts/Assumptions/Questions · Stakeholders · MVP & out-of-scope · Initial requirements · Risks · Architecture alternatives · Plan & gates · Decisions requiring approval.

## Common Pitfalls
- Starting to code before agreeing on acceptance criteria.
- Choosing Microservices/K8s "for the future."
- Leaving security, privacy, and backups until after launch.
- Assuming language, region, or currency without asking.
