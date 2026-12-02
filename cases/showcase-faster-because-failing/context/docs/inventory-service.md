# Repository file outside the diff (unchanged by this MR).

`get_availability(sku, timeout=None)` latency in production: p50 115 ms, p90 260 ms.
Cold SKUs hit the warehouse API and take longer.
