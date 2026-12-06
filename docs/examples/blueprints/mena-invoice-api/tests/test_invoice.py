"""Tests for MENA Invoice API Blueprint (Traceability: T-001)."""
import sys
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from invoice import calculate_invoice  # noqa: E402


class InvoiceTests(unittest.TestCase):
    def test_t001_minor_unit_vat_calculation(self):
        # Test ID: T-001 (FR-001)
        res = calculate_invoice(10000, vat_bps=1500, currency="SAR")
        self.assertEqual(res["vat_minor"], 1500)
        self.assertEqual(res["total_minor"], 11500)
        with self.assertRaises(ValueError):
            calculate_invoice(-1)


if __name__ == "__main__":
    unittest.main()
