from django.conf import settings

from shop.models import Order
from shop.pricing import PricingService


def place_order(customer, cart) -> Order:
    return Order.objects.create(
        customer=customer,
        total_cents=cart.total_cents,
        currency=customer.default_currency,
    )


def order_total(order: Order) -> int:
    """Return the order total in cents, after discount and tax."""
    total = PricingService(order.region).total(order)
    return total
