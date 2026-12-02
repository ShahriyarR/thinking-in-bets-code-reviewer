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

## Autoresearch run `nov29`

Setup: reviewer Sonnet, judge Opus, 12 dev cases, 3 holdout cases. Each experiment is the mean of 2 full dev runs. Keep if the mean beats the best by NOISE = 3.0 (measured from the baseline); a tie is kept only if the skill is at least 5% shorter. The full log is in `autoresearch/results.tsv` (untracked).

| # | Commit | Dev score (runs) | Words | Status | Hypothesis (the bet) |
|---|---|---|---|---|---|
| 0 | e03d1d0 | 93.44 (98.05, 90.03, 92.23) | 2564 | baseline | v0.2. Recall about 0.99; all the variance is calibration: good MR 89/31/58, deprecation 96/70/75 |
| 1 | 0e5b287 | 95.83 (95.02, 96.65) | 2717 | discard | Judge the bet against *not merging*, not perfection. Pre-existing or disclosed risk is not counted. Speculation is weighed by expected value |
| 2 | 9108ec0 | 91.96 (94.14, 89.78) | 2770 | discard | + an uncertain consequence stays a finding; problems raised earlier must become findings. **One run approved an incomplete security fix as "pre-existing"** |
| 3 | dead2b5 | 95.36 (97.90, 92.82) | 2816 | discard | + pre-existing risk counts if the MR claims to fix it, edits it, or depends on it (false assurance) |
| 4 | a023c5b | **97.03** (96.46, 96.81, 97.82) | 2812 | **keep** | The same rules as output buckets: findings ≥70%, open questions ≤50% (no impact, never block), nits, pre-existing. Confirmed by a third run |
| 5 | 2691290 | 97.18 (96.28, 98.09) | 2862 | discard | + impact is the harm *if true* (uncertainty only in confidence); money-equivalents count as money. Fixed loyalty (93→99), but within noise |
| 6 | 2332c3a | 97.29 (97.22, 97.37) | 2900 | discard | + exp5, + the pre-change code is evidence about unseen code. No false alarms or must-not violations, but within noise and longer |
| 7 | 0cf05a9 | **97.43** (97.74, 97.13) | **2670** | **keep** | exp6's rules with the redundant Common Mistakes table and repetition removed: −5% words at equal score (simplicity) |

### Holdout (never seen by the loop)

| Skill | Holdout score (runs) | Must-not violations | Unseen good MR |
|---|---|---|---|
| v0.2 baseline (e03d1d0) | 94.27 (94.27, 94.27) | 1 per run | 89.2 / 89.2 |
| final (0cf05a9) | **96.72** (97.86, 95.58) | 0 | **100 / 100** |

The improvement carries over in the same direction as dev (calibration), so there is no sign of overfitting.

### What the loop learned

1. **Bug-finding was already saturated.** Recall was about 0.96–0.99 throughout. The gains came from **calibration**: not inventing or inflating risk on good changes, and not letting speculation drive the verdict.
2. **The fixes that worked come straight from the book.**
   - Compare the bet with its alternative (not merging), not with perfection.
   - Weigh uncertain findings by expected value, not by worst case.
   - A pre-existing risk counts again when the MR *claims* to fix it, because merging would create false assurance.
   - Uncertainty belongs in confidence, never also discounted from impact.
3. **Structure beat prose.** The same rules failed as a paragraph (exp1–3) and worked as separate template buckets (exp4). Reviewers follow the slots they fill in.
4. **Noise is the main obstacle.** Single runs of the same skill differed by 8 points. Without the 2-run mean and the third-run tie-break, exp1 or exp3 would have been kept on luck.

### Open issues and next hypotheses

- **Untrusted input in visible code demoted to an open question** (holdout inventory race, both baseline and final). The reviewer suspects validation exists in unseen code. Candidate rule: user input reaching a sink with no visible validation is a finding, and possible upstream validation only lowers its confidence. It must be tested with **new** holdout cases, because this one has now informed the hypothesis.
- **Impact hedging** (exp5's rule) helped its target cases but needs more runs to show a gain above noise.
- **The dev metric is near its ceiling** (97.4/100). Further progress needs harder cases: more languages, frontend code, subtler good MRs.

Total cost of the run: about $40 in `claude -p` calls (reviewer plus judge).

## Showcase: trying to make the plain reviewer miss (null result)

Three cases built to need the skill's process: a premortem on correct automation, "could this test fail?" on a retried test, and checking a latency claim against the author's own load test. The plain reviewer (same model, no skill) caught every planted mechanism and requested changes in 9/9 runs. The skill matched it, with no meaningful difference in recall. See the table in `cases/README.md`.

What this does and does not show: with **curated context**, a strong model finds these bugs without help. Untested: an agentic setting where the reviewer has to *find* the relevant files in a larger repo itself, which is where a mandatory blast-radius search could matter.

## Agentic: reviewers search a noisy repo themselves (null result)

No curated context: each reviewer got the PR plus read-only Read, Grep and Glob over a ~40-file repo, with the evidence hidden among unrelated code. That includes a new case (`agentic-event-timestamp-format`) where nothing in the diff hints at the other consumers.

- **Both reviewers:** requested changes in 9/9 runs, with recall 0.95 (plain) vs 0.93 (skill). The skill's lower number is one severity label it applied by its own scale.
- **Plain reviewer:** searched unprompted. Its first grep on the event case was `created_at|serialize_order_event|order_feed|feed_item`.
- **Skill:** opened every evidence file in 9/9 runs, against 4/9 for the plain reviewer, at about 1.7× the cost.

**Conclusion across 6 targeted scenarios, curated and agentic:** we found no case where the same model misses a bug without the skill and catches it with the skill. The difference the data supports is **calibration**: the plain reviewer blocked a good PR in 3/3 runs, while the skill approved it in 5/5 runs. Plus the structure of the review: confidence, odds, what would change my mind, and a consistent process.

## Calibration test: do reviewers block good PRs?

The last claimed advantage was calibration: on `good-mr-pagination-cap`, the plain reviewer blocked 3/3 and the skill approved 5/5 (earlier runs). This test checks that claim on 12 new good PRs (`calibration` split, written by an agent that never saw the skill) and re-runs both reviewers on all 15 dev and holdout cases. Sonnet reviewer, Opus judge, 2026-12-02.

**Result (null): neither reviewer blocked any of the 12 new good PRs.**

| | Plain | Skill |
|---|---|---|
| New good PRs, approved | **36/36** | **36/36** |
| False alarms / must-not violations (judge) | 0 / 0 | 0 / 0 |
| Old good PRs (pagination, flag cleanup), approved | 3/4 (flag cleanup blocked once) | 4/4 |
| Bad PRs (13), requested changes | 26/26 | 26/26 |
| Bug recall on the 15 old cases | 0.98 | 0.96 |
| Median review length (calibration) | 405 words | 1,245 words |
| Cost, 36 calibration reviews incl. judge | $2.95 | $5.22 |

- **The original calibration result did not replicate.** The plain reviewer approved `good-mr-pagination-cap` in both runs today. Across all good-PR runs today, plain blocked 1 of 40 and the skill 0 of 40. That is too small a difference to claim.
- **The skill is not worse at catching bugs either.** Both reviewers blocked every bad PR. The skill's lower recall comes mostly from `holdout-inventory-race`, where it rated the race lower than the rubric.
- **The skill costs about 1.8× as much and writes about 3× as much.**

**Conclusion across all tests** (showcase, agentic, calibration): with this model, the skill neither catches more bugs nor blocks fewer good PRs than a one-line "senior code reviewer" prompt. Its effects are on the review's form: a fixed structure, stated confidence, odds, and what would change its mind. Whether that form is worth 3× the reading is a question these tests can't answer.

Reproduce:

```bash
python3 autoresearch/evaluate.py --split calibration --reviewer plain
python3 autoresearch/evaluate.py --split calibration --reviewer skill
```
