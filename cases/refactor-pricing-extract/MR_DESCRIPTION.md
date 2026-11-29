# Extract pricing into PricingService

`order_total()` in `checkout.py` was getting hard to read. This MR moves subtotal,
discount and tax calculation into a small `PricingService` class so we can reuse it
in the upcoming quotes feature.

Pure refactor. No behavior change.

The existing tests were moved to `test_pricing.py` with only import changes, and they
all pass unchanged, which proves behavior is preserved.
