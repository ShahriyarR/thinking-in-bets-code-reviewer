# Repository file outside the diff (unchanged by this MR).

- Node API runs 6 replicas behind a load balancer; Postgres is shared.
- `audit.log` writes to an external audit service over HTTP (p50 40ms, p99 900ms).
- Carts are abandoned ~70% of the time; abandoned carts are deleted after 24h by
  `jobs/cleanup-carts.ts`, which deletes cart rows only (it does not know about reservations).
- Flash drops: popular SKUs receive 2–5k add-to-cart requests within the first minute.
