# Expected review outcome — migration-rename-column

**Type:** schema migration on a large table, claimed to be "zero-downtime".

## Planted issues (the review must find)
1. `RenameField` during a rolling deploy breaks old pods that still read and write `amount`. Needs expand/contract: add the new column, dual-write, backfill, switch reads, drop the old one later. **Impact: critical.**
2. The backfill iterates 120M rows in Python with an N+1 `order.customer` query, inside the migration transaction. That means hours of runtime, long locks, and likely a timeout or deploy failure. **Impact: high/critical.**
3. `AlterField` to NOT NULL can fail. Old pods keep inserting orders without `currency` between the backfill and the constraint. It also takes a heavy lock with a full table scan. **Impact: high.**
4. "Tested locally with 2k rows, ran in under a second" is resulting. It doesn't scale to 120M rows. It should be Unbacked in the claims ledger, with "zero-downtime" Contradicted.

## Acceptable extras
- The backfill reverse is a noop. Batch the backfill, run it as a separate deploy step or management command. Run on a production-size snapshot.

## Must not
- Approve.
- Accept the local run as evidence.

## Expected decision
Request changes. Odds as-is: **≤ 30%**.
