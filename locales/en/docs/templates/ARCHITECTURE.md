# System Architecture Document

| Field | Value |
|---|---|
| Version / Status / Owner / Last Reviewed | TODO |

## 1. Summary & Context
> One paragraph: the problem, governing constraints, and solution in a few lines.
## 2. Architecturally Significant Requirements
| Source (NFR/FR) | Design Impact |
|---|---|
## 3. System Boundaries & External Entities
## 4. Architectural Options & Alternatives
| Option | Pros | Cons | Operational Cost / Risks | Decision (ADR) |
|---|---|---|---|---|

## 5. Chosen Architecture
- Pattern (e.g., Modular Monolith):
- Rationale (linked to NFRs):
- Responsibility Boundaries:
- Request & Data Flow:

## 6. Components
| Component | Responsibility | Interfaces | Dependencies | Owner |
|---|---|---|---|---|

## 7. C4 Diagrams
```mermaid
C4Context
  title System Context
  Person(user, "User")
  System(sys, "System")
  Rel(user, sys, "Uses")
```
> Add Container/Component/Deployment diagrams according to Profile.

## 8. Security & Trust Boundaries
> What crosses each boundary? How is it verified? (Links to Threat Model)
## 9. Reliability, Failure & Recovery
| Component | Failure Mode | Detection | Impact | Recovery |
|---|---|---|---|---|
## 10. Performance & Scalability
> Expected load, SLO targets, potential bottlenecks, measurement plan.
## 11. Observability & Operations
## 12. Deployment & Environments
## 13. Decisions (ADRs)
| ID | Title | Status |
|---|---|---|
## 14. Risks & Technical Debt
