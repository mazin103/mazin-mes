# 00 — Principles

| # | Principle | Practical Meaning | How It Is Verified |
|---|---|---|---|
| P1 | Analysis Before Execution | Understand the problem and constraints before writing code | Presence of G1/G2 with evidence |
| P2 | Proportionality | Depth follows risk (Profiles) | `mes.config.yml` + documented decision |
| P3 | Appropriate Simplicity | Simplest solution that meets requirements; no premature complexity | ADR comparing alternatives |
| P4 | Security and Privacy by Design | Threats and data are analyzed early, not bolted on at the end | Threat Model + G7 review |
| P5 | Evidence Before Claims | No "done" without command output, file, or link | Status report with accurate statuses |
| P6 | Traceability | Every requirement has a design and a test | `TRACEABILITY_MATRIX` + validator |
| P7 | Documented, Reviewable Decisions | Why we chose it, and what we rejected | ADR / Decision Log |
| P8 | Automation First | What can be checked automatically is not left to human memory | CI runs the checks |
| P9 | Reversibility | Every risky change has a safe exit | Rollback plan |
| P10 | Professional Honesty | Report what was not verified, and report failures | Mandatory "Not Verified" section |
| P11 | Human-in-the-Loop for Critical Actions | Explicit approval for irreversible actions | Permissions matrix |
| P12 | Continuous Improvement | Measure, review, and pay down debt | G10 + Tech Debt Register |

## Core Distinction: Fact / Assumption / Recommendation / Question
Every analysis document distinguishes between:
- **Fact**: Verified by a source, command, or inspection.
- **Assumption**: Plausible but unconfirmed — has an owner and a verification method.
- **Recommendation**: Reasoned engineering opinion.
- **Open Question**: Needs a decision or information, with the impact of not knowing stated.

## What MES Does Not Do
- It does not impose full documentation on a ten-line script.
- It does not replace specialized legal or compliance counsel.
- It does not treat passing an automated scan as proof of security.
