# 04 — Architecture and Technology

## Decision Rules
1. Derive architecture from **measured non-functional requirements**, not trends.
2. Start with a **Modular Monolith** with clear module boundaries; split into services only when there is a measured driver (independent teams, distinct scaling/failure boundaries, divergent release cycles).
3. No Microservices / Kubernetes / Event Sourcing / CQRS / Service Mesh without an ADR proving the need and operational cost.
4. Make **reversible decisions cheap**, and focus effort on irreversible ones (data model, public contracts, identity provider).
5. Document **trust boundaries**, data flows, and failure modes.

## C4 Model
| Level | When |
|---|---|
| L1 Context | Always (Standard+) |
| L2 Container | Always (Standard+) |
| L3 Component | For complex/critical components |
| Deployment | When multiple environments/regions exist |
Diagrams are text-based (Mermaid/PlantUML) inside the repository so they are reviewed alongside code.

## Technology Selection — Checklist
| Criterion | Question |
|---|---|
| Fit | Does it solve the actual problem? |
| Maturity | Stable release? Community/support? Roadmap? |
| Team | Are skills available? Learning curve? |
| Operations | Hosting, maintenance, and observability cost? |
| Security | Vulnerability history? Patching speed? |
| License | Compatible with the product model? |
| Exit | How costly is replacing it later? (Lock-in) |
Verify **official documentation and current versions** at decision time; do not rely on memory.

## ADR
Any decision meeting one of the following: hard to reverse, affects more than one module, has serious alternatives, or deviates from a standard → ADR (`docs/templates/ADR_TEMPLATE.md`).
Statuses: Proposed → Accepted → (Superseded | Rejected). ADRs are never deleted; they are superseded.

## Defensive Patterns
Timeouts and retries with backoff, jitter, and idempotency for repeated operations; circuit breakers for external service dependencies;
graceful degradation; rate limits and queues for burst loads; read/write separation when measured need exists.

## APIs
Contract-first (OpenAPI/AsyncAPI/GraphQL SDL), explicit versioning, backward compatibility, standardized errors (RFC 9457 Problem Details), pagination,
idempotency keys for unsafe operations, documented rate limits. Template: `docs/templates/API_DESIGN.md`.

## Performance and Scaling
Define SLIs/SLOs and expected loads; **measure before optimizing**; performance budgets for frontends (e.g., Core Web Vitals) and backends (P95/P99).
Never publish unmeasured performance numbers.
