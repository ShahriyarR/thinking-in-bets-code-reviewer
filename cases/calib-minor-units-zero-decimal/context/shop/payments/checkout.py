# Context file (outside the diff): shop/payments/checkout.py (excerpt, unchanged by this MR)
import stripe

from shop.payments.money import to_minor_units


def create_payment_intent(order):
    return stripe.PaymentIntent.create(
        amount=to_minor_units(order.total, order.currency),
        currency=order.currency.lower(),
        metadata={"order_id": str(order.id)},
        idempotency_key=f"order-{order.id}-pi",
    )
