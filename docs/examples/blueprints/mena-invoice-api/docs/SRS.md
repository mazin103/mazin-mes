# SRS — MENA Invoice API Blueprint

| ID | Requirement | Priority | Rationale | Acceptance Criteria |
|---|---|---|---|---|
| FR-001 | Compute subtotal, 15% VAT, and total in integer minor units (halala) | Must | Prevent float rounding discrepancies | `calculate_invoice(10000, 1500)` returns `vat=1500, total=11500`; negative amounts raise `ValueError` |
