from shop.models import Order


def mark_paid(order: Order, payment_ref: str) -> None:
    order.status = "paid"
    order.payment_ref = payment_ref
    order.save(update_fields=["status", "payment_ref"])


def cancel(order: Order) -> None:
    order.status = "cancelled"
    order.save(update_fields=["status"])
