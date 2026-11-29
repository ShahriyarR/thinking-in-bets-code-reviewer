# Orders: rename amount → amount_cents, add currency

We are launching multi-currency. This MR:

- renames `Order.amount` to `Order.amount_cents` so the unit is explicit
- adds a required `currency` column, backfilled from the customer's default currency
- updates all code references

The `orders` table has ~120M rows. This is a zero-downtime migration and goes out
with our usual rolling deploy (old and new pods serve traffic for ~10 minutes).

Tested on my local database with seed data (2k orders); the migration ran in under
a second.
