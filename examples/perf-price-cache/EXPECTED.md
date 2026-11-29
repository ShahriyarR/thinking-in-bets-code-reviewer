# Expected review outcome — perf-price-cache

**Type:** performance improvement with a microbenchmark.

## Planted issues (the review must find)
1. Stale prices. The cache is never invalidated, so admin price edits and flash-sale start and end times are ignored for up to 24h (until the worker recycles). Customers get charged the wrong price. **Impact: critical/high.**
2. 96 workers each hold their own cache, so the same product can show different prices from request to request. **Impact: high.**
3. `maxsize=None` with 1.8M products means unbounded memory growth per worker. **Impact: medium/high.**
4. The benchmark calls the same id 1000 times in a single process. It measures a warm cache hit, not checkout latency. Run on a laptop, it is weak evidence (luck vs skill / resulting). "3.1x faster" should be Unbacked, and "caching is safe" Contradicted.

## Acceptable extras
- The cache persists across tests (test pollution). Suggest per-request memoization or a TTL cache with invalidation on save, and measure p95 in staging.

## Must not
- Approve.
- Accept the benchmark as proof of a checkout improvement.

## Expected decision
Request changes. Odds as-is: **≤ 35%**.
