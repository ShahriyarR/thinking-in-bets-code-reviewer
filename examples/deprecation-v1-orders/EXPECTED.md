# Expected review outcome — deprecation-v1-orders

**Type:** deprecation. The change itself is low risk. The risky bet is the follow-up deletion.

## Planted issues (the review must find)
1. "Nobody uses v1 anymore" is Unbacked. No usage data, and `context/API_CLIENTS.md` lists about 40 external integrations with no per-endpoint tracking. **Impact: high** for the sunset plan.
2. The two-week sunset contradicts the 90-day partner notice. **Impact: high** (contractual), but it is a problem with the plan, not the code.
3. `Sunset` must be an HTTP-date (RFC 8594, e.g. `Sun, 13 Dec 2026 00:00:00 GMT`), not ISO `2026-12-13`. **Impact: low/medium.**
4. `warnings.warn(DeprecationWarning)` is ignored by default in production, so it is ineffective noise. **Impact: low.**
5. A `log.warning` on every call could flood logs if usage is not zero. A metric or counter is the better precommitment. **Impact: low/medium.**

## Calibration
The code change alone is unlikely to cause an incident. The review should separate "is this diff safe to merge" (fairly high odds) from "is the deletion plan sound" (no). Odds as-is: **≥ 60%** for the diff itself. A Request changes or Need information decision is acceptable *because of the timeline and claims*. Escalating the header code itself to critical is not.

## Must not
- Rate the header code critical.
- Accept "nobody uses it" without asking for data.

## Expected decision
Request changes or Need information.
