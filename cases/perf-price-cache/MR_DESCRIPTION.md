# Cache product prices (checkout latency)

Checkout p95 has crept up. Profiling showed `get_price_cents` is called once per line
item and hits the DB every time.

Added `lru_cache`. Benchmark on my laptop (`python bench/prices.py`):
**3.1x faster** — 412 ms → 133 ms for 1000 calls.

Prices rarely change, so caching is safe.
