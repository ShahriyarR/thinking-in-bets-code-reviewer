from dataclasses import dataclass


@dataclass
class Subscription:
    partner: str
    url: str
    events: tuple


SUBSCRIPTIONS = [
    Subscription("acme-erp", "https://erp.acme.example/hooks/orders", ("order.paid", "order.cancelled")),
    Subscription("globex-books", "https://books.globex.example/in", ("order.paid",)),
]


def subscribers_for(event: str):
    return [s for s in SUBSCRIPTIONS if event in s.events]
