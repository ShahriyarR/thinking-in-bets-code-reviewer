# Fix N+1 queries in order history

## Problem
`GET /api/me/orders` and the account "My orders" page are slow for customers with
many items per order. Sentry performance shows the N+1 pattern clearly: for a full
page of 20 orders the endpoint runs 1 query for orders, 1 per order for
`shipping_address`, 1 per order for `items`, and 1 per item for `product`. A typical
page is 60-90 queries; p95 for the endpoint is 1.4s (Sentry transaction
`/api/me/orders`, last 14 days).

## Change
Add `select_related("shipping_address")` and `prefetch_related("items__product")` to
the history queryset. `serialize_order` already only uses `order.items.all()` and
`item.product`, so the prefetch cache is actually used (no `.filter()` on the related
manager that would bypass it). `OrderItem.Meta.ordering` still applies to the
prefetched items, so item order in the response is unchanged.

## Evidence
- New test pins the query count at 3 for 5 orders x 2 items (orders+address join,
  items, products). On `main` the same test runs 21 queries.
- Added a test for an order with no shipping address (nullable FK, LEFT JOIN).
- Local, seeded customer with 20 orders / 70 items: 84 queries / 310ms -> 3 queries / 28ms
  (django-debug-toolbar).
- Response JSON for that customer is byte-identical before and after (diffed with `jq -S`).

## Risk
Low. Read-only change to one queryset. Memory per request goes up slightly because all
items and products for the page are loaded at once, but it's bounded by the page size
(20 orders).
