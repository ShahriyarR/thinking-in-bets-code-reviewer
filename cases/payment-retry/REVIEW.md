# Sample review (produced with the skill)

This is the review a fresh agent wrote for `change.diff` + `MR_DESCRIPTION.md` while following
`skills/thinking-in-bets-review/SKILL.md` **v0.1** (before the impact scale, blast-radius step and steelman slot were added). It has been lightly condensed.

## The bet
This MR bets that fewer checkout failures from gateway timeouts are worth the risk of re-sending a money-moving call (`gateway.charge`) up to 3 times. It does so with no idempotency key and no filtering by failure type.

**Steelman:** timeouts on card charges are usually transient, and bounded retries with exponential backoff are a standard fix. If the gateway dedupes repeated charges, this is a reasonable small change.

**Alternatives considered:** none stated. Please add them. Options include an idempotency key, retrying only known-safe errors, checking charge status before a retry, an async retry queue, or a feature-flagged rollout.

## Claims ledger ("Wanna bet?")
| Claim (source) | Evidence in diff | Verdict |
|---|---|---|
| "This is a safe change" (description) | No idempotency key and no error filtering. The only new test is a single transient failure followed by success. | Unbacked |
| "No behavior change for successful payments" (description) | The success path looks the same, but no test pins `calls == 1` on success. | Unbacked (plausible) |
| "Fully backward compatible" (description) | `except Exception` replaces `except GatewayError`. The original error type and message are dropped (no `from`), and declines are retried. | Contradicted (`billing/charge.py:19-23`) |
| "Tested locally and it works" (description) | One happy-path test. | Unbacked (an outcome, not evidence) |
| "Obviously this will reduce failed checkouts" (description) | No metrics. Retrying a decline cannot reduce failures. | Unbacked |
| "Email retries went great, so the pattern is proven" (description) | A duplicate email is cheap. A duplicate charge is not. | Unbacked (the risk profiles differ) |
| "Retrying is always safe here; the gateway will never charge twice." (`billing/charge.py:14`) | No idempotency key, and no test for a charge that succeeds at the gateway but times out for us. | Contradicted: after a timeout, the first charge may have gone through |

## Resulting check
- **"Tested locally and it works."** It would pass the same way if the change were wrong. Local fakes never produce a charge that was processed and then timed out.
- **"Email retries went great."** That is one good outcome on a path that tolerates duplicates. We can't tell whether it was skill or luck, and the downside here is much larger.
- **Two failure-path tests were deleted and replaced by one happy-path test.** A green CI run now tells us less than it did before.

## Premortem: it's 6 months later and this caused an incident
1. **"Customers double-charged after gateway slowdown."** The gateway processes the charge but the response times out. We retry with no idempotency key. Only the last `result.id` is stored, so the extra charges are orphaned.
2. **"Hard declines hammered the gateway and flagged our merchant account."** Declines, fraud blocks, and programming errors are all retried 3 times.
3. **"Checkout latency and worker starvation during gateway outage."** Up to 7s of synchronous `time.sleep` runs on top of three gateway timeouts, with no jitter. The final sleep is wasted, since it happens right before the raise.

**For this bet to pay off, these must hold:** the gateway dedupes repeated charges, only transient errors are retried, the request path tolerates the extra latency, and the error type and logs stay useful to callers and on-call.

## Findings (ranked by confidence × impact)
### 1. Retry without an idempotency key can double-charge on timeout. Confidence ~70%, impact critical
`billing/charge.py:14-23`. A timeout means the outcome is unknown, and each retry may create a new charge. I'm not more sure because I haven't seen `billing/gateway.py`, and the gateway might dedupe.
**Would change my mind:** gateway docs or a contract test showing dedupe, plus a test where the charge succeeds server-side, the client sees a timeout, and the test asserts exactly one charge.
**Suggested change:** pass a stable idempotency key per order on every attempt.

### 2. `except Exception` retries non-retryable errors and hides the root cause. Confidence ~90%, impact high
`billing/charge.py:19-23`. Declines and bugs are retried, the original error is replaced with no `from`, and `log.exception` was downgraded to `log.warning` with no traceback.
**Would change my mind:** `GatewayError` is only raised for transient failures, and every caller treats the message as opaque.
**Suggested change:** retry only on a `TransientGatewayError`, use `raise ... from last_exc`, and log with `exc_info=True`.

### 3. Failure-path tests were deleted, and nothing tests the new risk. Confidence ~90%, impact high
`tests/test_charge.py`. The deleted tests checked that a failure records no Payment, raises, calls the gateway once, and logs. Nothing replaces them.
**Would change my mind:** the same behavior is covered somewhere else.
**Suggested change:** restore those tests, updated for retries, and add tests for retry exhaustion, for a decline being tried only once, and for the same idempotency key being sent on every attempt.

### 4. Synchronous backoff in the request path. Confidence ~70%, impact medium
`billing/charge.py:21`. The sleep blocks a worker exactly when the gateway is degraded, there is no jitter, and the final sleep is wasted.
**Would change my mind:** the charge runs in a background worker and gateway timeouts are short.
**Suggested change:** skip the sleep after the last attempt, add jitter, and cap the total time spent retrying.

### Nits (low impact, any confidence)
- Is 3 total attempts intended? `MAX_RETRIES = 3` means 2 retries. Consider `MAX_ATTEMPTS`, and log `attempt + 1`.
- `import time` is above `import logging`, which breaks isort order.
- "Annoys customers" should be replaced with a measured failure rate.

## Precommitments (guardrails)
- Send an idempotency key on every attempt, with a test asserting the key is the same across retries.
- Retry only a named transient exception class, with a test that a decline is tried exactly once.
- Put the retries behind a `PAYMENT_RETRY_ENABLED` kill switch and roll out gradually.
- Add a reconciliation alert that compares charges at the gateway with `Payment` rows per order.
- Cap the total time spent retrying, and add a metric for how often retries are exhausted.

## Reconnaissance: what I didn't check
- Gateway dedupe behavior and `billing/gateway.py`. This would change finding 1 if the gateway reliably dedupes.
- Callers of `charge_order` and how they use the error type. This would change finding 2.
- Timeout and failure-rate data, and the worker model. This would change finding 4.
- Whether the deleted tests are covered elsewhere. This would change finding 3.
- There are no commit messages or linked issue to read. I have no stake in this code.

## Verdict
Merged as-is, I'd bet ~35% this ships without an incident.
Assuming every finding above is fixed: ~85%.
**Decision:** Request changes
