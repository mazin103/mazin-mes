# Data & Database Design

## 1. Data Requirements & Sources
## 2. Data Classification & Sensitivity
| Data | Category | Lawful Basis | Retention |
|---|---|---|---|
## 3. ERD
```mermaid
erDiagram
  USER ||--o{ ORDER : places
```
## 4. Entities
| Entity | Purpose | Key Fields | PK/FK/UNIQUE/CHECK | Sensitivity |
|---|---|---|---|---|
## 5. Relationships & Constraints
## 6. Indexes & Critical Queries
| Query | Index | Frequency | Target Latency |
|---|---|---|---|
## 7. Transactions & Concurrency (Isolation Level, Locks, Idempotency)
## 8. Migrations
> expand → migrate → contract; for each migration: rollback, performance impact, execution window.
## 9. Backup & Restore
- RPO: · RTO: · Frequency: · Encryption: · Location: · Last Restore Test:
## 10. Retention, Deletion & Export
## 11. Access Control & Auditing
## 12. Decisions & Risks
