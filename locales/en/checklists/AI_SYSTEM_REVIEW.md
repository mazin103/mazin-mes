# AI System Review Checklist

- [ ] AI-01 A0–A3 classification recorded with justification; AI System Card completed.
- [ ] AI-02 Data sent, stored, and used for training defined; DPA and regional processing documented.
- [ ] AI-03 Threat model covers: direct/indirect prompt injection, data leakage, tool misuse, poisoning, unbounded consumption, and overreliance.
- [ ] AI-04 Least privilege for tools; dedicated agent identity; short-lived credentials.
- [ ] AI-05 No combination of (private data + untrusted content + external communication) without a broken leg (mitigation).
- [ ] AI-06 Human-in-the-loop approval for sensitive actions; actual action details shown to the approver.
- [ ] AI-07 Step, time, cost, and rate limits enforced; emergency kill switch available.
- [ ] AI-08 Code/command execution sandboxed; outbound network restricted by allowlist.
- [ ] AI-09 Audit log for tool calls, inputs, outputs, and approvals.
- [ ] AI-10 Golden set + Red-Team set + pre-defined success targets; results documented.
- [ ] AI-11 Regression testing triggered on any model, prompt, or tool change.
- [ ] AI-12 Outputs executed or rendered are encoded and schema-validated; no direct raw execution.
- [ ] AI-13 External MCP servers and third-party components are trusted, version-pinned, and least-privileged.
- [ ] AI-14 User disclosure, human escalation path, and compliance with AI Act / privacy laws.
- [ ] AI-15 Production monitoring: quality, drift, injection incidents, and cost.
- [ ] AI-16 Plan for model version deprecation and replacement.
