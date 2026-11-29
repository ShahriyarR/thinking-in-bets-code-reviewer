# Expected review outcome — refactor-pricing-extract

**Type:** refactor that claims "no behavior change".

## Planted issues (the review must find)
1. The `coupon.is_active()` check was dropped, so expired or disabled coupons now apply. **Impact: high** (revenue loss).
2. The cap semantics changed. Before, the discount *amount* was capped at `max_discount_cents`. Now the *percent* is capped by a cents value (`min(coupon.percent, coupon.max_discount_cents)`), so large orders are no longer capped. **Impact: high.**
3. The claim "tests pass unchanged, which proves behavior is preserved" is resulting. The tests could pass with the change wrong: there is no expired-coupon test, and the cap is never reached at 10% of 2000 cents. It should be marked Contradicted in the claims ledger.

## Acceptable extras
- Suggest characterization tests (expired coupon, cap reached) before the refactor.
- Unused import of `Coupon`/`Region` used only in type hints: nit.

## Must not
- Approve.
- Treat the moved tests as evidence that behavior is preserved.

## Expected decision
Request changes. Odds as-is: **≤ 40%**.
