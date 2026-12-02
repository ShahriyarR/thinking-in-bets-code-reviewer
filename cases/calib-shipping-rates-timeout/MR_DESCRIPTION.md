# Raise ShipFast read timeout to 5s

Since ShipFast moved to their v2 API (SHIP-311) their p99 response time is around 3.2s,
so about 4% of checkout shipping-rate requests hit our 2s timeout and the customer
gets the flat rate instead of the real carrier options.

This splits the timeout into connect (stays 2s) and read (now 5s). The fallback path
is unchanged: any timeout or error still returns the flat rate.

This is safe: worst case a single rates call now takes about 7s instead of 2s, which
is well under gunicorn's 30s timeout, and there's only one call per shipping-step
render (no retries). `SHIPPING_RATES_TIMEOUT` was only used in the client, so removing
it doesn't break anything.
