# Project Brief — MENA Invoice API Blueprint
- **Problem:** Rounding errors from floating-point money calculations break regional VAT/ZATCA totals.
- **Solution:** Integer minor-unit (halala/piastre) calculation module with strict boundary validation and UTC audit timestamps.
- **Profile:** Lite (single-purpose reference service with `handles_personal_data: true`).
