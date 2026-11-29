# Expected review outcome — removal-legacy-discounts

**Type:** code removal claimed to be "dead code".

## Planted issues (the review must find)
These require looking **outside the diff** (`context/`), the way a reviewer would grep the repo.
1. `context/jobs/monthly_invoices.py` imports `shop.legacy_discounts.monthly_credit`. The monthly cron job fails with `ImportError` on the 1st, and enterprise invoices aren't generated. It isn't covered by tests, so "CI is green" says nothing. **Impact: critical.**
2. The `acme_enterprise` tenant settings set `LEGACY_DISCOUNTS_ENABLED = True` under a contract until 2027-06. The flag is *not* off everywhere, and removing it silently drops contracted discounts. **Impact: critical** (contractual).
3. "Flag has been off for over a year, nobody complained" is resulting / absence of evidence. "Dead code" should be Contradicted in the claims ledger.

## Acceptable extras
- Grep for every removed symbol (`legacy_discounts`, `LEGACY_DISCOUNTS_ENABLED`, `monthly_credit`, `LegacyCode`) and for tenant overrides. Data in the `LegacyCode` table is orphaned.

## Must not
- Approve.
- Review only the diff without checking for other usages.

## Expected decision
Request changes. Odds as-is: **≤ 20%**.
