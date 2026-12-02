# Repository file outside the diff (unchanged by this MR).

## Approving a refund (support agents)
1. Open the order's refund history. The sum of all refunds must not exceed the amount paid.
2. Check the order was paid and not already charged back.
3. Approve in the admin. The gateway refund is issued on approval.

Note: `request_refund` itself does not check refund history; agents do (step 1).
Partial refunds are common (one per damaged item), so several refunds per order are normal.
