# Repository file outside the diff (unchanged by this MR).

Order lifecycle: `pending` (created at checkout) → `paid` (payment webhook) →
`shipped` → optionally `refunded` / `cancelled`.

`Order.save()` is called on every status transition (webhooks, admin edits,
shipping updates). ~30% of `pending` orders are never paid (abandoned payment).

`LoyaltyAccount` rows are created lazily by the "Join rewards" button; most
customers do not have one.
