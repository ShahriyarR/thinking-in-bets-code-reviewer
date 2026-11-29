**Inputs:** description ✓ · diff ✓ · commit messages ✗ · linked issue ✗ · repo searched outside diff ✓ (only `context/shop/orders_lifecycle.md` exists; no real grep possible for callers of `Order.save`, `flags`, `place_order`)

Swear jar: empty (no overconfident wording). Not light mode: the diff touches money-like value (points as discounts), persisted data, and a public checkout API.

## The bet
This MR bets that a loyalty/points feature, gated to 5% of customers for two weeks, is worth the risk of adding balance-mutating code to the order-save path and the checkout endpoint.
**Steelman:** The feature is behind a flag with a small, time-boxed rollout; the code is small and readable; earning and redeeming are separated; every balance change writes a `LoyaltyEvent` ledger row, so there is an audit trail.
**Alternatives considered:** none stated — please add (e.g. award on the `paid` transition instead of any save; an explicit call in the payment webhook instead of a signal).
**Larger plan (if any):** 5% rollout for two weeks, presumably followed by wider rollout. Its bet: the problems will show up in the 5% before they matter. That only holds if the bugs below are observable and bounded. Several are silent (point inflation) and one is gated off the flag (redeem), so the rollout does not cap them.

## Blast radius
- `post_save` on `Order` (new receiver `award_loyalty`) → fires on every `Order.save()`: per `orders_lifecycle.md`, webhooks, admin edits, shipping updates, status transitions, plus `redeem_points` itself (`order.save()`). Also every code path I cannot see that saves orders.
- `LoyaltyAccount.objects.get(...)` → per `orders_lifecycle.md`, accounts are created lazily by "Join rewards"; most customers have none.
- `order.discount_cents` → modified in `redeem_points`; consumers (total computation, `start_payment`, refunds, invoices) not visible. Unknown whether total is recomputed from `discount_cents`.
- `checkout()` → now parses `redeem_points` from `request.POST`; the `loyalty` import is not in the diff hunk (the hunk begins at line 20, so the import may exist above, but it is not shown).
- `flags.enabled("loyalty", customer)` → checked in `award_points` only, not in `redeem_points` or `checkout`.

## Claims ledger ("Wanna bet?")
| Claim (source) | Evidence | Verdict |
|---|---|---|
| "customers earn 1 point per whole dollar spent" (description) | `total_cents // 100 * POINTS_PER_DOLLAR`; test 2599 → 25 | Partly backed: correct arithmetic for one call. But earned on the pre-discount `total_cents`? and repeatedly (see finding 1). |
| "Points are awarded automatically when an order is saved" (description) | `post_save` receiver | Backed as literally stated, and that is the bug: "when an order is saved" means every save, not once per purchase. |
| "can redeem points at checkout (1 point = 1 cent off)" (description) | `redeem_points`, `checkout` | Partly backed: works for a positive amount within balance; no cap against order total, and negative input is accepted (finding 3). |
| "Behind the `loyalty` feature flag" (description) | `flags.enabled` in `award_points` only | Partly backed / Contradicted for redeem: `redeem_points` and the checkout branch are not gated. |
| "rollout plan is 5% of customers for two weeks" (description) | no code or config in the diff | Unbacked (plan, not code; nothing enforces it). |
| "Unit tests for earning and redeeming" (description) | `tests/test_loyalty.py`, two tests | Partly backed: they exist, but see Resulting check. |

## Resulting check
- No outcome-based arguments ("tested locally" etc.) appear in the description.
- Test `test_award_points`: could it fail if the code were wrong? Only for the arithmetic. It calls `award_points` directly, once, with an account that exists. It never goes through the signal, never saves twice, and never uses a customer without an account. The two worst bugs (repeat awards, `DoesNotExist`) cannot fail it.
- Test `test_redeem_points`: could it fail if the code were wrong? It checks only the balance. It does not assert `discount_cents`, the `LoyaltyEvent`, `InsufficientPoints`, negative or zero values, or the interaction with the `post_save` award (which `order.save()` triggers). A wrong or missing discount would pass.
- No tests at all for `checkout()` or the signal wiring.

## Premortem — it's 6 months later and this caused an incident
1. "Customers' point balances are in the millions; accounts mint points from every order edit" — `post_save` has no `created` check or idempotency; each webhook, shipping update, admin edit and the `redeem_points` save awards `total // 100` points again. Points redeem as cents, so this is direct money.
2. "Checkout and payment webhooks return 500 for customers who are in the loyalty flag" — `LoyaltyAccount.DoesNotExist` raised inside `post_save` for the majority without an account; it propagates out of `Order.save()`. A post_save failure after the row is written leaves the order partly processed (and `notify_warehouse`, registered first, may already have run).
3. "Exploit: negative `redeem_points` raises balance and shrinks discount; double-submit races redeem the same points twice; orders never paid keep their redeemed points" — no validation, no locking, no transaction, no restore on abandonment (about 30% of pending orders are never paid), cancel, or refund.
**For this bet to pay off, these must hold:** order saves happen once per purchase (false per lifecycle doc); every flagged customer has an account (false per lifecycle doc); input is trusted (false for a public POST); the 5% cohort surfaces problems before scale (not for the ungated redeem path or silent inflation).

## Findings (ranked by confidence × impact)
### 1. Points are awarded on every `Order.save()`, including pending, unpaid, refunded and cancelled orders — confidence ~99%, impact critical
`shop/signals.py:+13` (`award_loyalty`), `shop/loyalty.py:+14`
The receiver ignores `created`, and `award_points` has no idempotency check. `orders_lifecycle.md` says `save()` runs on every status transition and admin/shipping edit, so one $100 order yields 100 points at checkout, again at `paid`, again at `shipped`, and so on. `redeem_points` calls `order.save()`, so redeeming also awards points. Points are awarded on `pending` orders, of which about 30% are never paid. No claw back on `refunded`/`cancelled`. Points are worth cents, so this is direct, compounding financial loss.
**Would change my mind:** evidence that `Order.save()` is called exactly once per order, which the lifecycle doc contradicts.
**Suggested change:** award only on the transition to `paid`, keyed idempotently (unique constraint on `(order, kind="earn")` on `LoyaltyEvent`, checked inside a transaction); reverse on refund/cancel.

### 2. `LoyaltyAccount.objects.get` crashes for customers without an account — confidence ~99%, impact critical
`shop/loyalty.py:+16` and `:+22`
Per the lifecycle doc, accounts are created lazily and most customers have none. For any flagged customer without an account, `award_points` raises `DoesNotExist` inside the `post_save` signal, which breaks every `Order.save()` (checkout, payment webhook, shipping) for that customer. Trigger: a flagged customer who never clicked "Join rewards" places an order. `redeem_points` has the same crash (as a 500 on checkout rather than `InsufficientPoints`). The tests always create the account, so they cannot show this.
**Would change my mind:** a signal or middleware that creates accounts for all customers, not visible in the diff or lifecycle doc.
**Suggested change:** `filter(...).first()` and return if none (earning is for members only, or create at first earn deliberately); for redeem, raise `InsufficientPoints`. Add a test for a customer with no account.

### 3. `redeem_points` accepts negative values and has no cap; checkout parses unvalidated input — confidence ~99%, impact critical
`shop/loyalty.py:+21-+25`, `shop/api/checkout.py:+23-+25`
`points = int(request.POST.get("redeem_points", 0))` can be negative. `if points:` is truthy for -500, `points > balance` is false, so `balance -= -500` adds 500 points while `discount_cents` goes down (raising the price). Combined with finding 1 this is an easy self-serve points mint, and a mismatch between ledger and discount. There is also no cap against the order total (discount can exceed total, so a negative or zero amount to pay), and `int("abc")` returns a 500 (`ValueError`). Not gated by the flag, so customers outside the 5% who have an account can redeem.
**Would change my mind:** validation upstream that I cannot see (a form or serializer); the diff reads `request.POST` directly.
**Suggested change:** require `1 <= points <= min(balance, order.total_cents // POINT_VALUE_CENTS)`, handle `ValueError` with a 400, and check the flag.

### 4. Redeem is not atomic or concurrency-safe, and deducts points before payment succeeds — confidence ~90%, impact high
`shop/loyalty.py:+20-+31`, `shop/api/checkout.py:+23`
Read-modify-write on `account.balance` without `select_for_update` or a transaction: two concurrent checkouts both read 500 and both redeem 500 (double spend), and the later `save()` can also overwrite a concurrent award. Balance, order discount and ledger event are three separate writes with no transaction, so a failure between them leaves them inconsistent. Points are deducted and the discount applied at order creation (`pending`), before `start_payment`; ~30% of pending orders are abandoned, so customers lose points with no restore (or the order is abandoned and the discount later reapplied on a new order, depending on how `place_order` works, which I cannot see).
**Would change my mind:** the view being wrapped in `ATOMIC_REQUESTS` and balances protected elsewhere (still does not fix the abandonment case).
**Suggested change:** `transaction.atomic()` with `select_for_update()` on the account; use `F()` expressions; redeem when payment is confirmed or restore points on cancel/expiry.

### 5. Earning is computed on `total_cents`, which may or may not be net of the redeemed discount, and re-evaluates on later saves — confidence ~50%, impact high
Does `order.total_cents` include `discount_cents`? If not, customers earn points on money they did not pay, and redeem-then-earn loops produce net-positive returns (spend 100 points, earn 25 on a 2599 order, etc.). If total is recomputed after the discount, then the award amount changes between saves.
**Would change my mind:** `Order.total_cents` definition showing it is net of discounts.
**Suggested change:** earn on the paid amount net of discount, once, at payment.

### 6. Redeem path and checkout branch ignore the feature flag — confidence ~90%, impact high
`shop/loyalty.py:+20`, `shop/api/checkout.py:+23`
The 5% rollout is the author's main guardrail but it covers only earning. A kill-switch (turning off the flag) leaves redeeming live for anyone with a balance, which would make an incident harder to stop.
**Suggested change:** gate `redeem_points` and the checkout branch with the same flag; ignore the field when off.

### 7. Possible missing import in `checkout.py` — confidence ~30%, impact critical
Is `from shop import loyalty` present in `checkout.py`? The diff adds no import and `loyalty.redeem_points` is used. If absent, any checkout with `redeem_points` set raises `NameError`. Hunks start at line 20, so an import above is possible; but the tests never touch checkout, so nothing would have caught it.
**Would change my mind:** seeing the import in the file's head.
**Suggested change:** add the import and a checkout-level test.

### Nits (low impact, any confidence)
- `POINT_VALUE_CENTS` is applied on redeem but `POINTS_PER_DOLLAR` earn math hard-codes 100 cents per dollar; name a constant.
- Redeem issues `order.save()` after `account.save()`; with the signal, the order of events is hard to follow.
- Order of `notify_warehouse` and `award_loyalty` receivers matters if the latter raises (finding 2).

## Existing guardrails
- Feature flag `loyalty` — covers finding 1 and 2 blast radius only for earning on the 5% cohort; does not cover findings 3, 4, 6 (redeem is ungated) or any silent point inflation within the cohort (it inflates, it does not contain).
- 5% for two weeks — limits customer count but not per-customer loss; point inflation is silent until redemption, and points may outlast the rollout window.
- `LoyaltyEvent` ledger — helps reconstruct and repair balances (covers part of 1, 3), but does not prevent loss.
- Unit tests — cover only arithmetic; do not cover findings 1–4.

## Precommitments (proposed guardrails)
- Unique constraint on `LoyaltyEvent(order, kind)` for `earn` (and one `redeem` per order) to make awards idempotent.
- Tests: save the same order three times and assert one award; customer without account; negative, zero, over-balance and over-total redemption; discount asserted; concurrent redeem.
- Apply the flag to redeem and checkout; kill-switch also disables redeem.
- Alert on `sum(earn)` per day against sum of paid order totals // 100; alert on negative-delta anomalies or balances above a threshold.
- A max redeem per order (e.g. cap at 50% of total) and a daily per-account cap.
- Backfill/reconciliation script that rebuilds balances from the ledger.

## Reconnaissance — what I didn't check
- Implementation of `place_order`, `start_payment`, `Order.total_cents` and how `discount_cents` feeds totals — would change verdict on finding 5 and on how bad finding 4 is.
- Whether `checkout.py` imports `loyalty` — would change finding 7.
- Whether any middleware or signal creates `LoyaltyAccount` for all customers — would downgrade finding 2.
- Whether input validation exists upstream of `checkout` — would downgrade finding 3.
- How the `flags.enabled` rollout is bucketed (stable per customer?) — matters for the 5% cohort.
- Refund/cancel code: whether points are restored or clawed back.
- Commit messages and linked issue (not provided).

## Verdict
Merged as-is, I'd bet ~5% this ships without an incident.
Assuming every finding above is fixed: ~75%.
Larger plan as currently described (5% for two weeks, then wider): ~15%, because the rollout does not gate redeem, and inflation is silent so two weeks may show nothing.
**Decision:** Request changes — findings 1, 2 and 3 are ≥70% confidence at critical impact.

