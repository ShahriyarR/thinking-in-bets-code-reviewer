from datetime import datetime

from shop.event_bus import read


def feed_item(evt: dict) -> dict:
    return {
        "title": f"Order {evt['order_id']} {evt['status']}",
        "amount": evt["total_cents"] / 100,
        "at": evt["created_at"] / 1000,
    }


def poll() -> list:
    return [feed_item(e) for e in read("order-events", group="mobile-feed")]
