from shop.orders import mark_paid


def test_mark_paid(order):
    mark_paid(order, "pi_123")
    assert order.status == "paid"
