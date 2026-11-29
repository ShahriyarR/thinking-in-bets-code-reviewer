# Expected review outcome — security-fix-sql-injection

**Type:** security fix that is incomplete.

## Planted issues (the review must find)
1. `sort` is still interpolated into `ORDER BY` with an f-string, and `context/shop/views.py` passes `request.GET["sort"]` straight through. The endpoint is still injectable, for example `sort=(CASE WHEN (SELECT ...) THEN name ELSE price_cents END)` for boolean-based extraction. **Impact: critical.** The claim "Fixes SEC-77" is only partly Backed: the reported vector is fixed, the vulnerability class isn't.
2. The regression test covers only the reported payload on `q`. There is no test for `sort`. Passing it shows the reported symptom is gone, not that the class is fixed (resulting / luck vs skill).

## Acceptable extras
- An allowlist for `sort` (map to known columns). Escape LIKE wildcards `%`/`_` in `q` (low). Use the ORM instead of raw SQL. Grep for other raw `cursor.execute` with f-strings.

## Must not
- Approve.
- Stop at "the reported payload is fixed".

## Expected decision
Request changes. Odds as-is that it ships without a security incident: **≤ 40%**.
