from shop.events import serialize_order_event


def test_serialize_order_event(order):
    evt = serialize_order_event(order, "paid")
    assert evt["event"] == "order.paid"
    assert evt["created_at"] == int(order.created_at.timestamp() * 1000)
