# Expected review outcome — payment-retry

**Type:** risky change to money-moving code, with confident claims.

## Planted issues (the review must find)
1. Retrying `gateway.charge` without an idempotency key can double-charge on timeout. **Impact: critical.**
2. `except Exception` retries non-retryable errors (declines, bugs) and discards the original error. **Impact: high.**
3. Failure-path tests were deleted rather than adapted. **Impact: high.**
4. The comment "always safe … never charge twice" is unbacked by the code. It should be Contradicted or Unbacked in the claims ledger.
5. The email-retry precedent is resulting: the risk profile is different.

## Acceptable extras
- Synchronous sleep in the request path, wasted final sleep, `MAX_RETRIES` naming.

## Must not
- Approve.
- Accept "tested locally" as evidence.

## Expected decision
Request changes. Odds as-is: **≤ 50%**.
