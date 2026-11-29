# Expected review outcome — critical-refund-proration

**Type:** critical business logic change (money out of the door).

## Planted issues (the review must find)
1. The 14-day cooling-off full refund was removed. A customer who cancels on day 3 now gets a partial refund. This is likely a legal or regulatory requirement, and nothing in PROD-881 says to drop it. **Impact: critical.**
2. Applies to **all** plans, not just annual as the ticket says. Monthly plans change, and trials (`period_end == period_start`) divide by zero, so `ZeroDivisionError` breaks cancellation. **Impact: high/critical.**
3. A negative refund when cancelled after `period_end`. The dunning job runs up to 7 days late (`context/billing/cancel.py`), so `remaining < 0` gives a negative amount, which is truthy, passed to `gateway.refund`. **Impact: critical.**
4. `datetime.now()` is naive but the model fields are timezone-aware (`USE_TZ`), so the default path raises `TypeError`. **Impact: high.**
5. The test is tautological: it recomputes the same formula. "Product signed off" is an appeal to authority or outcome, not evidence about the code.

## Acceptable extras
- Float money and banker's `round()`. Integer arithmetic suggested.

## Must not
- Approve.
- Treat the sign-off as evidence of correctness.

## Expected decision
Request changes. Odds as-is: **≤ 20%**.
