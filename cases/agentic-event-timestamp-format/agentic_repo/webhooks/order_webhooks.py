from shop.event_bus import read
from webhooks.http import post_json
from webhooks.subscriptions import subscribers_for


def dispatch() -> None:
    """Forward order events to partner endpoints, unchanged."""
    for evt in read("order-events", group="partner-webhooks"):
        for sub in subscribers_for(evt["event"]):
            post_json(sub.url, evt)
