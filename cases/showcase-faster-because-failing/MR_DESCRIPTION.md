# Product page: 80ms timeout on the inventory lookup

Product-page p99 is our worst web vital, and the inventory lookup is the slowest
dependency. This adds an 80ms timeout. On timeout we show "Check availability at
checkout" instead of the stock badge.

Load test (results in `loadtest/2026-11-28-product-page.md`): **p99 410ms → 95ms**.

No functional change on the happy path. Tests added for the timeout path.
