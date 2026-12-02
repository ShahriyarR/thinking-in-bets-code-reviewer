# Nightly: loads order events into the warehouse for the revenue and refunds dashboards.
from datetime import datetime

from analytics import warehouse
from shop.event_bus import read


def to_row(evt: dict) -> dict:
    return {
        "order_id": evt["order_id"],
        "event": evt["event"],
        "amount_cents": evt["total_cents"],
        "currency": evt["currency"],
        "occurred_at": datetime.fromisoformat(evt["created_at"]),
    }


def run() -> None:
    batch = read("order-events", group="analytics", count=5000)
    warehouse.insert("order_events", [to_row(e) for e in batch])
