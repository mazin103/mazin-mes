"""Minor-unit currency invoice calculator (MENA compliant, zero floats)."""
from __future__ import annotations

from datetime import datetime, timezone


def calculate_invoice(subtotal_minor: int, vat_bps: int = 1500, currency: str = "SAR") -> dict[str, object]:
    """Calculate VAT and total using integer minor units and basis points (1500 bps = 15.00%)."""
    if not isinstance(subtotal_minor, int) or isinstance(subtotal_minor, bool) or subtotal_minor < 0:
        raise ValueError("subtotal_minor must be a non-negative integer.")
    if not isinstance(vat_bps, int) or isinstance(vat_bps, bool) or vat_bps < 0 or vat_bps > 10000:
        raise ValueError("vat_bps must be between 0 and 10000.")
    vat_minor = (subtotal_minor * vat_bps + 5000) // 10000
    return {
        "currency": currency,
        "subtotal_minor": subtotal_minor,
        "vat_minor": vat_minor,
        "total_minor": subtotal_minor + vat_minor,
        "issued_at_utc": datetime.now(timezone.utc).isoformat(),
    }
