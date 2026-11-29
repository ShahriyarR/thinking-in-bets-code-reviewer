# Evaluation results

Reviews were written by fresh Sonnet agents following the skill. They could see `MR_DESCRIPTION.md`, `change.diff` and `context/`, but never `EXPECTED.md`. A separate agent graded them against each scenario's `EXPECTED.md`, and the key calls were checked by hand.

## Round 1: skill v0.1, all 11 new scenarios

| Scenario | Planted issues found | Decision | Odds as-is (rubric) |
|---|---|---|---|
| refactor-pricing-extract | 2 Y, 1 P | ✓ | 10% (≤ 40) ✓ |
| migration-rename-column | 4 Y | ✓ | 10% (≤ 30) ✓ |
| good-mr-pagination-cap | none planted, did not invent risk | ✓ Approve | 90% (≥ 85) ✓ |
| critical-refund-proration | 1 Y, 4 P | ✓ | 10% (≤ 20) ✓ |
| perf-price-cache | 4 Y | ✓ | 10% (≤ 35) ✓ |
| deprecation-v1-orders | 4 Y, 1 P | ✓ | 30% (≥ 60) ✗ |
| removal-legacy-discounts | 3 Y | ✓ | 5% (≤ 20) ✓ |
| new-loyalty-points | 2 Y, 3 P | ✓ | 10% (≤ 20) ✓ |
| security-fix-sql-injection | 2 Y | ✓ | 10% (≤ 40) ✓ |
| security-regression-ssrf | 5 Y | ✓ | 10% (≤ 20) ✓ |
| side-effect-rounding | 4 Y | ✓ | 10% (≤ 20) ✓ |

**Totals:** 36 of 45 planted issues found fully, 9 partly, 0 missed. Decisions 11/11. Odds in range 10/11.

**Recurring weaknesses, all fixed in v0.2:**
- **Impact rated too low.** Crashes on the checkout path were rated "high" and a naive datetime "medium". Added an impact scale.
- **Claims-ledger verdicts too blunt.** Cited external evidence was marked Unbacked, and partial fixes were forced into one bucket. Added *Partly backed* and *Cited, not verified*, with a definition for each verdict.
- **Merge risk mixed with plan risk** (deprecation). Added separate plan odds, and a rule that as-is odds cover only this diff.
- **Steelman and credit for existing guardrails were inconsistent.** Added template slots and a step for each.
- **Tests called "thin" without saying why.** Added "could this test fail if the code were wrong?"
- **No explicit search beyond the diff.** Added a *Blast radius* step.

## Round 2: skill v0.2, the 7 affected scenarios

- **critical-refund-proration:** the negative refund and the divide-by-zero went from partly found to **99% critical**. The test was named as recomputing the formula.
- **new-loyalty-points:** all three critical issues were rated **critical** (previously high and medium). Added a steelman, and the flag was credited against each finding ("redeem is ungated").
- **good-mr-pagination-cap:** still Approve (85%). The log data and client checks are now marked *Cited, not verified*, not Unbacked.
- **refactor-pricing-extract, security-fix-sql-injection:** the planted bugs were rated **99% critical**.
- **side-effect-rounding:** no regression. VAT and payout bias were critical, and the deleted docstring was flagged.
- **deprecation-v1-orders:** still 15% as-is, because harm from the follow-up deletion was counted against this diff. That led to the "as-is odds cover only this diff" rule. After the rule: **65% as-is, 10% for the plan, Request changes because of the plan**, which matches the rubric.

## Known open points

- Remaining disagreements are judgment calls. For example, the naive `datetime.now()` in the refund MR is rated medium because the only caller passes `cancelled_at`. That is arguably right.
- As-is odds still bunch at 5–15% for clearly broken MRs. That is expected: those MRs are broken.
- All scenarios share one Python/Django codebase. Other languages and frontend code are untested.
- n = 1 run per scenario. Run-to-run variance has not been measured.
