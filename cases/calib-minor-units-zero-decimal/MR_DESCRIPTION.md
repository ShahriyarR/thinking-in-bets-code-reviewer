# Send JPY/KRW amounts to Stripe in whole units (JP-118)

## Problem
QA found this in staging while testing the Japan storefront (JP-118): a ¥1,500 test
order created a PaymentIntent for ¥150,000. `to_minor_units` always multiplies by 100,
but Stripe treats JPY and KRW as zero-decimal currencies, so the amount must be sent
as-is. `from_minor_units` has the mirror bug: a ¥1,500 refund webhook would be stored
as ¥15.00.

The Japan and Korea storefronts are still behind the `jp_storefront` / `kr_storefront`
flags (staff only), so no customer has been charged in these currencies. The staging
test charges were refunded from the Stripe dashboard.

## Change
- `to_minor_units` / `from_minor_units` now use exponent 0 for JPY and KRW and 2 for
  everything else. Both functions already took `currency`; it was just unused.
- Currency lookup is case-insensitive, because the refund webhook passes Stripe's
  lowercase code (`"jpy"`).
- `to_minor_units` rounds half-up instead of truncating. For our amounts (stored with
  2 decimal places) this gives the same result as before for USD/EUR/GBP.

## Evidence
- Stripe's zero-decimal list includes JPY and KRW: https://docs.stripe.com/currencies#zero-decimal
- `git grep` shows two callers: `checkout.create_payment_intent` (passes
  `order.currency`) and `webhooks.handle_charge_refunded` (passes `charge["currency"]`).
  Neither needs to change.
- `SUPPORTED_CURRENCIES` is USD, EUR, GBP, JPY, KRW, so no three-decimal currencies
  (KWD, BHD, ...) need handling today. Adding a currency already needs a PSP review (PAY-40).
- Tests cover all five supported currencies, lowercase codes, and a round trip.
- Re-ran the JP-118 scenario on staging with this branch: ¥1,500 order -> PaymentIntent
  `amount: 1500, currency: jpy`; partial refund of ¥500 -> `amount_refunded` stored as 500.

## Rollback
Revert. No schema or data changes.
