from shop.models import Order


def place_order(customer, cart) -> Order:
    return Order.objects.create(
        customer=customer,
        total_cents=cart.total_cents,
        currency=customer.default_currency,
    )
