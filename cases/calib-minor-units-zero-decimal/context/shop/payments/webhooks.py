# Context file (outside the diff): shop/payments/webhooks.py (excerpt, unchanged by this MR)
from shop.payments.models import Payment
from shop.payments.money import from_minor_units


def handle_charge_refunded(event):
    charge = event["data"]["object"]
    payment = Payment.objects.get(stripe_payment_intent_id=charge["payment_intent"])
    # Stripe sends currency in lowercase, e.g. "jpy".
    payment.amount_refunded = from_minor_units(charge["amount_refunded"], charge["currency"])
    payment.save(update_fields=["amount_refunded"])
