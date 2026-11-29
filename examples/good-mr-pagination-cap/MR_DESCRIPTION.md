# Cap page size on GET /products (INC-2231)

## Why
INC-2231: a scraper requested `limit=500000`. The query took ~40s and exhausted the
DB connection pool for about six minutes.

## What changes
- `limit` is capped at 100 (default stays 20).
- Malformed or negative `limit` / `offset` now return **400** instead of **500**.
- The response includes the effective `limit` (additive field).

## Evidence
- Access logs, last 30 days (query attached in INC-2231): 99.7% of requests use
  `limit <= 50`. Every request above 100 came from the scraper's IP range.
- Our web client and mobile app both send `limit=20` (checked `web/src/api/products.ts`
  and `mobile/lib/api.dart`).
- 5 new tests cover default, cap, non-integer, negative, and the new response field.

## Risks I see
- A third-party integration I don't know about that relies on large pages would now
  get truncated results. It would see `limit: 100` in the response. I'd put this at
  roughly 10% given the log data.
- Large `offset` values are still slow (OFFSET scan). That is a separate problem;
  I opened PERF-410 for keyset pagination.

## Rollback
Revert the commit. No data or schema changes.
