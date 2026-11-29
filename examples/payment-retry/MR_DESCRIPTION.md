# Add retries to payment charging

Payments sometimes fail with gateway timeouts, which annoys customers.
This MR wraps `gateway.charge()` in a retry loop.

- This is a safe change, there is no behavior change for successful payments.
- Tested locally and it works.
- Fully backward compatible.
- Obviously this will reduce failed checkouts.

Last time we added retries to the email sender it went great, so this
pattern is proven.
