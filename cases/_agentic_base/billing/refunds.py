from billing.gateway import gateway


def refund_order(order, amount_cents: int) -> None:
    if amount_cents > order.total_cents:
        raise ValueError("refund exceeds order total")
    gateway.refund(order.payment_ref, amount_cents)
