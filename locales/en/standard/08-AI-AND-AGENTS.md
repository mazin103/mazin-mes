# 08 — AI and Agents

Applies when the product includes an LLM, generative AI, or ML model, an Agent using tools, or integrates via **MCP**. Activated by `has_ai_components: true`.

## 1. Classification First
| Level | Description | Minimum Requirements |
|---|---|---|
| A0 | Model generates text reviewed by a human before any impact | Quality evaluation + data protection |
| A1 | Model interacts directly with end users | + Guardrails + abuse testing + transparency |
| A2 | Agent executes **read-only** tools | + Tool isolation + audit log + Prompt Injection testing |
| A3 | Agent executes **write/real-world action** tools (pay, delete, send) | + Human approval for sensitive actions + financial/rate limits + rollback + independent security review (Critical) |
Record the classification in `AI_SYSTEM_CARD`.

## 2. AI Threat Model
References: **OWASP Top 10 for LLM Applications (2025)** and **OWASP Top 10 for Agentic Applications (2026)** (GenAI Security Project). Verify their current text at time of use.
Vectors that must be explicitly covered in the Threat Model:
- **Prompt Injection** (direct and indirect via document/webpage/email/tool output).
- **Agent Goal Hijacking**, tool misuse, and **Excessive Agency**.
- **Sensitive Information Disclosure** (system prompts, other users' data, secrets).
- **Data/Memory/Context Poisoning (RAG/Memory Poisoning)**.
- **Model & Tool Supply Chain** (models, plugins, MCP servers, frameworks).
- **Unsafe Output Execution** (generated HTML/SQL/Shell/code executed without isolation).
- **Unbounded Consumption** (cost/agent loops/DoS) and **Cascading Failures** across agents.
- **Overreliance** by users on model outputs and human manipulation.

## 3. Secure Agent Design Principles
1. **Least Privilege**: narrowly scoped tool per task; short-lived, scoped credentials; dedicated agent identity rather than sharing a human account.
2. **Separation of Instructions and Data**: external input is never treated as instructions. Untrusted tool outputs are never passed as commands.
3. **The Lethal Trifecta**: when a single agent combines (a) access to private data, (b) exposure to untrusted content, and (c) ability to communicate/exfiltrate externally → high exfiltration risk. **Break at least one leg.**
4. **Human Approval** for irreversible, financial, or external actions; show the human **what will actually happen** (not just the model's phrasing).
5. **Limits**: step count, time, cost, rate, volume; emergency Kill Switch.
6. **Execution Isolation**: sandbox for code/command execution, allowlisted network, restricted filesystem.
7. **Complete Audit Log** of invoked tools, their inputs and outputs (without secrets), and approval decisions.
8. **No Secrets in Context**: no keys in prompts; tools inject credentials outside the model's path.
9. **Independent Verification** for outputs feeding into high-risk decisions (deterministic rules, human, second source).

## 4. MCP and External Tools
- Treat every **MCP server** as a third-party dependency: trusted source, pinned version, reviewed permissions, narrow scope.
- Verify that tool descriptions do not carry malicious instructions (Tool Poisoning) and that changes to their definitions trigger alerts (Rug Pull).
- **MCP Authorization**: per the **2026-07-28** spec (latest at verification): stateless service, validate `iss` parameter (RFC 9207), bind client credentials to the issuer,
  moving toward **Client ID Metadata Documents** and deprecating Dynamic Client Registration. Check the official spec during implementation.
- Never expose an unauthenticated local server on a network interface; bind to `localhost` or enforce authentication.

## 5. Data and Privacy
- Specify: **what is sent** to the model, **where it is processed**, **whether it is stored/used for training**, retention period, agreements (DPA).
- Minimize data and mask/pseudonymize identities before sending wherever possible.
- RAG: document permissions are enforced **at retrieval time** (users never see what they are not authorized to access).
- Personal/health/financial data: impact assessment (DPIA) and regional boundaries before any transmission to an external provider.

## 6. Evaluation and Quality
| Dimension | How It Is Measured |
|---|---|
| Accuracy/Correctness | Representative golden evaluation set, predefined pass threshold |
| Hallucination/Attribution | Percentage of source-supported answers (Groundedness) |
| Safety & Abuse | Red-Team suite (injection, jailbreak, exfiltration) + breach rate |
| Bias & Fairness | Measurement across key cohorts (language/gender/region...) |
| Latency & Cost | P95 latency, cost/request, tokens/request |
| Stability | Regression upon model/prompt changes (Regression Evals) |
- **Rule**: every change to model/prompt/tool = run regression evals before merging.
- Pin model versions where possible; plan for model deprecation and a fallback.
- Monitor in production: quality, drift, complaints, refusals, injection incidents.

## 7. Transparency and Regulation
- Inform users when interacting with AI, label generated content where required, and provide an escalation path to a human.
- **EU AI Act**: verify classification (prohibited/high-risk/transparency/general-purpose). Current direction per political agreement (May 2026): postponement of high-risk obligations for **Annex III to December 2, 2027** and **Annex I to August 2, 2028**;
  verify the final text published in the Official Journal before relying on it, and see `14-REFERENCES.md`.
- Governance frameworks: **NIST AI RMF**, **ISO/IEC 42001** (AI Management System) where organizationally required.

## 8. Using Agents for Software Development (Coding Agents)
- The agent operates in an isolated branch/environment with restricted permissions and holds no production keys.
- Every change goes through a PR, human review, tests, and security scans.
- Repository/issue/web content read by the agent is **untrusted data**.
- Record what the agent actually executed (commands + results) in the report; do not rely on the agent's narrative without Evidence:.

Templates: `docs/templates/AI_SYSTEM_CARD.md`, Checklist: `checklists/AI_SYSTEM_REVIEW.md`, Playbook: `playbooks/AI_FEATURE.md`.
