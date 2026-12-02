import json

from django.core.cache import cache


def publish(stream: str, payload: dict) -> None:
    """Append to a Redis stream. Consumers read with their own consumer group."""
    cache.client.get_client().xadd(stream, {"data": json.dumps(payload)})


def read(stream: str, group: str, count: int = 100) -> list:
    client = cache.client.get_client()
    entries = client.xreadgroup(group, group, {stream: ">"}, count=count)
    return [json.loads(fields[b"data"]) for _, msgs in entries for _, fields in msgs]
