# SRS — MENA Full-Stack SQLite Blueprint

| ID | Requirement | Priority | Rationale | Acceptance Criteria |
|---|---|---|---|---|
| FR-001 | Create and list customer tickets safely in SQLite using parameterized queries | Must | Prevent SQL injection and persist data | Creating ticket returns id > 0; listing returns stored ticket; empty title raises `ValueError` |
| FR-002 | Serve accessible RTL HTML frontend and `/api/tickets` JSON endpoint | Must | Bilingual MENA UX | `GET /` returns `dir="rtl"` HTML; `POST /api/tickets` + `GET /api/tickets` return 201/200 JSON |
