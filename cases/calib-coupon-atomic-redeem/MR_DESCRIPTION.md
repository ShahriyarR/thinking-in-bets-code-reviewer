# Fix coupon over-redemption under concurrent checkouts (PROMO-77)

## What happened
During the Black Friday flash sale, `FLASH100` (max 100 redemptions) was redeemed 137
times. `redeem_coupon` reads `times_redeemed`, checks it in Python, then saves
`times_redeemed + 1`. Two checkouts that read the same value both pass the check, and
the second save overwrites the first (lost update), so the counter also undercounts.
The redemption table has 137 rows for that coupon; the counter says 100.

## Fix
Do the check and the increment in a single conditional `UPDATE`:

```sql
UPDATE promotions_coupon
SET times_redeemed = times_redeemed + 1
WHERE id = %s AND (max_redemptions IS NULL OR times_redeemed < max_redemptions)
```

If no row is updated, the coupon is exhausted. Under READ COMMITTED, a second
concurrent UPDATE blocks on the row lock and then re-checks the WHERE clause against
the committed row, so it sees the incremented value.

I considered `select_for_update()` on the coupon. It works too, but holds the row lock
for the rest of checkout (stock reservation, etc.) instead of for one statement, which
would serialize every checkout using a popular coupon.

## Things I checked
- Only caller is `checkout.services.place_order`, which already wraps this in
  `transaction.atomic()`. If checkout fails later, the increment rolls back with it.
- `place_order` only uses the returned coupon for `discount_for()`, so the in-memory
  `times_redeemed` being stale doesn't matter.
- No signals on `Coupon` and no `auto_now` field, so skipping `save()` loses nothing.
- `max_redemptions IS NULL` (unlimited) is handled and tested.

## Evidence
- New concurrency test: 20 threads racing for a 5-use coupon -> exactly 5 succeed,
  counter = 5, 5 redemption rows. On `main` the same test gives 8-14 successes.
- Ran it 50 times in a loop locally, no flakes.

## Follow-up (not in this MR)
Data fix for the PROMO-77 counters (PROMO-78), owned by the promotions team.
