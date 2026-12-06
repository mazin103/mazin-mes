# Playbook — AI Feature / System

1. **Do we need a model?** Would a deterministic rule or search suffice? Weigh against cost and risk.
2. **Classify** (A0–A3, `standard/08`). Identify the decision influenced and the cost of an error.
3. **Data**: What is sent, where, retention, DPA, and impact assessment. Minimize and anonymize.
4. **AI System Card** (`docs/templates/AI_SYSTEM_CARD.md`): Purpose, usage boundaries, model/version, data, risks, and evaluation.
5. **AI Threat Model**: Injection (direct/indirect), data leakage, tool misuse, poisoning, cost exhaustion, and over-reliance.
6. **Permissions**: Least privilege, dedicated agent identity, sandbox, human approval for sensitive actions, rate/cost limits, and kill switch.
7. **Evaluation before building**: Golden set + success targets + Red-Team set.
8. **Implementation**: Input/output guardrails, structured output validation (Schema), and audit log.
9. **Testing**: Quality, safety, regression on model/prompt changes, performance, and cost.
10. **Gradual rollout** with quality/drift/incident monitoring, a user feedback channel, and human escalation.
11. **Compliance**: AI Act, privacy, and user disclosure.
12. **Model lifecycle**: Plan for version deprecation, replacement, and periodic re-evaluation.
