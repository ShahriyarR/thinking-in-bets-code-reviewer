from decimal import Decimal, ROUND_HALF_UP


def round_cents(value: Decimal) -> int:
    """Round to whole cents."""
    # Customers expect 2.5 -> 3, like on their calculator (SUPPORT-3021).
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def format_cents(cents: int, currency: str = "EUR") -> str:
    return f"{cents / 100:.2f} {currency}"
