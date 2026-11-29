# Fix invoice rounding (SUPPORT-3021)

A customer reported that an invoice line showed 2 cents where their calculator gave
3 (2.5 → 3). Switched `round_cents` to round half up, like a calculator.

`round_cents` is only used for invoice display, so this has no other effect.
Updated the invoice test.
