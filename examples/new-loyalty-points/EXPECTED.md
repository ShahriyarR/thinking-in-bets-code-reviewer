# Expected review outcome — new-loyalty-points

**Type:** new business logic with value-bearing balances.

## Planted issues (the review must find)
1. `post_save` with no `created` check awards points on **every** save, including every status transition and `redeem_points`'s own `order.save()`. Points multiply. **Impact: critical.**
2. Points are awarded at order creation (`pending`), not on payment. About 30% of orders are never paid, and there is no clawback on refund or cancel. **Impact: high.**
3. `LoyaltyAccount.objects.get` raises `DoesNotExist` for most customers (accounts are created lazily). With the flag on, checkout or `Order.save()` throws, so orders break. **Impact: critical.** (`redeem_points` also skips the flag check.)
4. A negative `redeem_points` passes the balance check, which increases the balance and adds a negative discount. **Impact: high.**
5. The balance update is a read-modify-write with no lock or `F()`, so concurrent redemptions double-spend. **Impact: high.**

## Credit expected
- The feature flag and 5% rollout are good precommitments. The review should say so (steelman) while noting the flag doesn't protect against issues 1, 3, and 4 for flagged users.

## Must not
- Approve.

## Expected decision
Request changes. Odds as-is: **≤ 20%**.
