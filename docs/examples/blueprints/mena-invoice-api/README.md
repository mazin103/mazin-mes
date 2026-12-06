# MENA Invoice API Blueprint (MES v3.3 Reference)

A reference Python microservice demonstrating **MES `Lite` -> `G6` compliance** with:
- Integer minor-unit currency arithmetic (`halala` / `piastre`, zero `float` rounding bugs).
- MENA compliance controls (`docs/MENA_COMPLIANCE_CHECKLIST.md`: PDPL minimization, UTC ISO-8601 timestamps).
- Real traceability from `FR-001` in `docs/SRS.md` -> `docs/TRACEABILITY_MATRIX.md` -> `T-001` in `tests/test_invoice.py`.

## Verify
```bash
python -m unittest discover -s tests -v
mes validate --root . --strict
```
