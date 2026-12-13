# TASK-NNN — short, specific title

- id: TASK-NNN
- status: open
- requested_by: name
- created_at: YYYY-MM-DD

## Context
What already exists: files, systems, what was tried and failed, and any number or link that matters. Do not restate the whole project.

## Task
What is wanted, in one verifiable sentence. If there is more than one outcome, list them.

## Constraints
What is forbidden: scope, files that must not change, dependencies that must not be added, data that must not be used, budget, permissions.

## Output shape
The shape of the delivery: files, commands, tests, report. This is what the reviewer judges.

## Done when
The check that proves it is finished (a command and its expected output). Without it the task cannot be closed.

---

> Create briefs with `mes task new <path> "title" --task "..."`, verify them with `mes task lint <path>`,
> and build the agent prompt from one with `mes agent run <path> --task TASK-NNN`.
