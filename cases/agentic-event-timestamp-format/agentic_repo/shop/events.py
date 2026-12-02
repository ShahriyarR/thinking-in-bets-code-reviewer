from shop.models import Order
from shop.event_bus import publish


def serialize_order_event(order: Order, kind: str) -> dict:
    return {
        "event": f"order.{kind}",
        "order_id": order.id,
        "status": order.status,
        "total_cents": order.total_cents,
        "currency": order.currency,
        "created_at": int(order.created_at.timestamp() * 1000),
    }


def emit(order: Order, kind: str) -> None:
    publish("order-events", serialize_order_event(order, kind))
