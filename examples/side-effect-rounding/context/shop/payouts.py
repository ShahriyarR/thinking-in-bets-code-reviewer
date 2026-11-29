# Repository file outside the diff (unchanged by this MR).
from decimal import Decimal

from shop.money import round_cents


def convert_payout(amount_cents: int, fx_rate: Decimal) -> int:
    """Convert a seller payout into the seller's currency. ~2M conversions/month."""
    return round_cents(Decimal(amount_cents) * fx_rate)


def split_marketplace_fee(total_cents: int, fee_rate: Decimal):
    fee = round_cents(Decimal(total_cents) * fee_rate)
    return total_cents - fee, fee
