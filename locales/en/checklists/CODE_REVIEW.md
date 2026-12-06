# Code Review Checklist

- [ ] CR-01 Solves the stated problem and meets acceptance criteria; no scope creep.
- [ ] CR-02 Logic is sound; edge cases and errors are properly handled.
- [ ] CR-03 Authentication and authorization are sound; inputs are validated; no injection vulnerabilities.
- [ ] CR-04 No secrets, real personal data, or sensitive logs.
- [ ] CR-05 Sufficient, meaningful tests (fail when behavior breaks).
- [ ] CR-06 Readable code, clear naming, reasonable function sizes; no dead code or misleading comments.
- [ ] CR-07 Reasonable performance (no N+1 queries, I/O loops, or excessive memory allocation); no premature optimization.
- [ ] CR-08 Backward compatibility and public contracts preserved; schema/migration changes are safe.
- [ ] CR-09 New dependencies are justified and vetted.
- [ ] CR-10 Logging and observability are sufficient without noise or data leaks.
- [ ] CR-11 Documentation and CHANGELOG updated.
- [ ] CR-12 (AI-generated code) Fully understood; referenced packages and APIs actually exist.

**Comment classification:** `blocking` prevents merge · `non-blocking` suggestion · `nit` minor detail · `question` inquiry.
