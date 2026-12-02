# Add (customer_id, created_at DESC) index on orders

The "My orders" page (`customers/views.py::order_history`) filters orders by customer
and sorts by `created_at DESC`. For customers with a lot of orders Postgres currently
uses the FK index on `customer_id` and then sorts, and the page is slow for our bigger
B2B accounts (some have 40k+ orders).

This adds a composite index that matches the query exactly.

The migration uses `AddIndexConcurrently` with `atomic = False`, so it doesn't lock
the orders table for writes. Safe to run during the day. No application code changes,
just the index + the model `Meta` so `makemigrations` stays clean.

Tested locally against a restored snapshot (~38M rows): index build took about 6 minutes,
and `EXPLAIN` for the history query switches to an index scan on the new index.
