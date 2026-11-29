**Inputs:** description ✓ · diff ✓ · commit messages ✗ · linked issue ✗ (INC-2231 referenced, not available) · repo searched outside diff ✗ (no context/ folder exists)

Swear jar: empty. Not light mode, because the diff changes a public API (response shape, status codes, truncation).

## The bet
This MR bets that protecting the DB pool from unbounded `limit` (INC-2231) is worth a small chance of truncating results for an unknown large-page API consumer.
**Steelman:** Tight, minimal fix for a real incident. The cap is data-driven (99.7% of requests use limit <= 50, all >100 came from the scraper). The response now reports the effective `limit`, so truncation is detectable. Malformed input now yields 400 instead of 500. Rollback is a plain revert with no schema or data change. The author names their own residual risk (~10%) and the known remaining gap (OFFSET scan, PERF-410).
**Alternatives considered:** keyset pagination (deferred to PERF-410). Rejecting over-cap `limit` with 400 instead of clamping is not discussed. Clamping is the gentler choice for unknown clients, but it truncates silently apart from the `limit` field. A query timeout or rate limit is not discussed either.
**Larger plan (if any):** PERF-410 keyset pagination. Not part of this MR and not needed for it to pay off.

## Blast radius
- `list_products` (`limit`/`offset` parsing, response shape) → callers outside the diff not searched (no repo context provided). The author cites `web/src/api/products.ts` and `mobile/lib/api.dart` as sending `limit=20`. Not verifiable here.
- Response gains a `limit` key → additive. Strict-schema clients are an unlikely concern but unchecked.
- Status 500 → 400 for malformed input → clients, monitors, or alerts that treat 500 specially (error-rate alerts will improve; retry logic keyed on 5xx will stop retrying). Not searched.
- New `DEFAULT_PAGE_SIZE`/`MAX_PAGE_SIZE`/`_parse_non_negative_int` are new symbols, so nothing is removed.

## Claims ledger ("Wanna bet?")
| Claim (source) | Evidence | Verdict |
|---|---|---|
| "`limit` is capped at 100 (default stays 20)" (description) | `MAX_PAGE_SIZE=100`, `DEFAULT_PAGE_SIZE=20`, `min(...)` in diff; `test_limit_is_capped`, `test_list_products_returns_items` | Backed |
| "Malformed or negative limit/offset now return 400 instead of 500" (description) | `BadRequest` raised for ValueError and <0; Django maps it to 400; `test_non_integer_is_400`, `test_negative_is_400` | Backed |
| "Response includes the effective limit (additive)" | diff adds `"limit": limit`; `test_default_limit_reported`, cap test | Backed |
| "99.7% of requests use limit <= 50; every request above 100 came from the scraper's IP range" | Log query attached in INC-2231 | Cited, not verified |
| "Web client and mobile app both send limit=20 (checked …)" | Names specific files in other repos/dirs | Cited, not verified |
| "5 new tests cover default, cap, non-integer, negative, and the new response field" | 5 test functions in diff (two parametrized). No dedicated test for under-cap is claimed, but one exists | Backed |
| "A third-party integration … ~10%" (description) | Calibrated estimate, consistent with log data | Backed (as a stated estimate) |
| "No data or schema changes; rollback is revert" | Diff touches only the view and tests | Backed |
| "Large offset values are still slow" | Self-reported limitation; code confirms unbounded offset | Backed |

## Resulting check
- The author cites no outcome-based arguments ("tested locally", etc.). The evidence is logs plus tests.
- The log-based claim describes past traffic. It does not rule out low-frequency integrators outside the 30-day window (monthly batch jobs). Partial mitigation: the `limit` field in the response makes truncation visible.
- Test `test_limit_is_capped`: could it fail if the code were wrong? Yes. Removing the `min` yields 150 items. It uses a 150-row fixture, so the cap is actually reachable.
- Test `test_limit_under_cap_is_respected`: yes. A wrongly low cap or an off-by-one would fail it.
- Test `test_non_integer_is_400` / `test_negative_is_400`: yes. The old code gives 500 (an unhandled ValueError) and negative values pass through. Caveat: with the Django test client, an unhandled exception may be re-raised rather than returning 500. Either way the assertion fails against old code, which is fine.
- Test `test_default_limit_reported`: yes.
- Gaps (none is a blocker): there are no tests for boundary values `limit=100`, `limit=101`, `limit=0`, an empty string (`limit=`, which raises ValueError and gives 400), or a very large `offset`. The assertion on the 400 body is missing too.

## Premortem — it's 6 months later and this caused an incident
1. "Partner's nightly catalog sync silently imports only 100 products" — an unknown integration used `limit=1000` and ignores the `limit` field in the response, so it never paginates and its data goes stale. Likelihood is low (~10% by the author's estimate, which looks fair); impact is moderate.
2. "Retry storm / alert noise after 500→400 change" — a client treated 5xx as retryable and 4xx as fatal, so a previously-retried malformed request now fails hard. Very unlikely, since malformed input would not succeed on retry anyway.
3. "Pool exhaustion again via huge offset" — the scraper adapts to the cap and paginates with `offset=10000000`, and the OFFSET scan again ties up connections. The MR doesn't prevent this. PERF-410 is the follow-up; no offset cap or statement timeout exists in this MR.
**For this bet to pay off, these must hold:** no legitimate consumer needs more than 100 rows per call or ignores the truncation signal; the scraper doesn't pivot to deep offsets before PERF-410 lands; the web and mobile claims are accurate.

## Findings (ranked by confidence × impact)
### 1. Unbounded `offset` leaves the INC-2231 failure class partly open — confidence ~50%, impact medium
`shop/api/products.py` (the `offset = _parse_non_negative_int(...)` line)
Can a client now exhaust the pool using only `offset` (e.g. `offset=50000000&limit=100`)? OFFSET scans scale with offset, so each request is slow. The cap bounds rows returned, not rows scanned. The author knows this and tracks it in PERF-410. The finding is that the incident's root cause (a slow query holding connections) is only partly closed, and no interim guardrail exists.
**Would change my mind:** a DB `statement_timeout` or an upstream rate limit already protects this endpoint; or the products table is small enough that deep offsets are cheap.
**Suggested change:** if the answer is "no protection", add a cheap max offset (e.g. reject or cap above N, returning 400) or a per-request statement timeout until PERF-410 lands.

### 2. Silent clamping, rather than rejection, may hide truncation from unknown clients — confidence ~30%, impact medium
`shop/api/products.py` (`min(..., MAX_PAGE_SIZE)`)
Is clamping the right choice for unknown consumers? A client sending `limit=1000` gets 200 plus 100 items and fails silently unless it reads `limit`. A 400 would be loud, but would break such a client outright. The author's choice is defensible and the risk is self-assessed at ~10%.
**Would change my mind:** a query of the API access logs beyond 30 days or by API key/user-agent showing no non-scraper clients above `limit=100`.
**Suggested change:** none required. Optionally emit a log or metric when clamping happens, so any real consumer shows up quickly (see Precommitments).

### Nits (low impact, any confidence)
- Boundary tests for `limit=100`, `limit=101`, `limit=0` would pin the cap off-by-one behavior.
- Fixture name `products_150` implies the file defines it elsewhere. It is not in the diff, so I assume it exists in conftest (not verified).
- `limit=0` returns an empty page with 200. Fine, but undocumented.
- `_parse_non_negative_int` also accepts forms like `" 5"` or `"+5"`, since Python `int()` is lenient. Harmless.

## Existing guardrails
- Revert-only rollback with no schema/data change — covers the whole MR; no finding depends on data repair.
- `limit` echoed in the response — covers finding 2 (makes truncation detectable); does not make it loud for clients that don't read it.
- Evidence-based cap from logs — covers finding 2 partially; does not cover finding 1 (offset).
- PERF-410 — tracks finding 1 but gives no interim protection.
- Tests for cap, under-cap, 400 paths and the response field.

## Precommitments (proposed guardrails)
- Log or count requests where `limit` was clamped (a metric by user-agent/API key), with a review after two weeks, to flush out unknown integrators.
- Interim cap on `offset`, or a DB statement timeout on this endpoint, until PERF-410 ships.
- Add boundary tests (`limit=100/101/0`).
- Alert on p95 latency and pool saturation for `/products`, so a repeat of INC-2231 via offset is caught in minutes.

## Reconnaissance — what I didn't check
- Callers of `GET /products` outside the diff, including third-party consumers and any client that treats 5xx specially — would change verdict if a known consumer relies on `limit > 100`.
- The INC-2231 log query and the web/mobile client code (cited, not verified) — would change verdict if they contradict the 99.7% / `limit=20` claims.
- Whether the DB already enforces a statement timeout / the endpoint has rate limiting — would raise confidence on finding 1 being a non-issue.
- Behavior of Django's `BadRequest` handler in this project's middleware (custom 500 handlers) — would change verdict if it is swallowed into a 500. (Standard Django returns 400.)

## Verdict
Merged as-is, I'd bet ~85% this ships without an incident.
Assuming every finding above is fixed: ~92%.
Larger plan as currently described (PERF-410): not assessed separately, because this MR does not depend on it.
**Decision:** Approve — no finding is at ≥70% confidence with high or critical impact; the findings are medium at 50% and 30%.

