# Repository file outside the diff (unchanged by this MR).
from decimal import Decimal

from shop.money import round_cents


def line_vat(net_cents: int, rate: Decimal) -> int:
    # Filed VAT must match the per-line rounding method registered with the
    # tax authority (TAX-9: half-even). Reconciled monthly against filings.
    return round_cents(Decimal(net_cents) * rate)
