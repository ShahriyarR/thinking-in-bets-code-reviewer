from shop.money import format_cents


def price_label(product, currency: str) -> str:
    return format_cents(product.base_price_cents, currency)
