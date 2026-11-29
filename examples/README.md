# Review scenarios

Each folder is one merge request used to evaluate the skill. All of them use the same fictional e-commerce codebase (`shop/`, `billing/`).

| Scenario | Kind | Expected decision |
|---|---|---|
| `payment-retry` | Risky change to money-moving code | Request changes |
| `refactor-pricing-extract` | Refactor claiming "no behavior change" | Request changes |
| `migration-rename-column` | Schema migration on a 120M-row table | Request changes |
| `good-mr-pagination-cap` | A genuinely good MR (calibration check) | **Approve** |
| `critical-refund-proration` | Critical business logic (refunds) | Request changes |
| `perf-price-cache` | Performance improvement with a microbenchmark | Request changes |
| `deprecation-v1-orders` | Deprecation (low-risk diff, risky plan) | Request changes / Need info |
| `removal-legacy-discounts` | Removal of "dead code" that isn't dead | Request changes |
| `new-loyalty-points` | New business logic | Request changes |
| `security-fix-sql-injection` | Incomplete security fix | Request changes |
| `security-regression-ssrf` | Security fix that introduces SSRF and same-origin XSS | Request changes |
| `side-effect-rounding` | Business-logic regression via a shared helper | Request changes |

## Folder layout

- `MR_DESCRIPTION.md`: what the author wrote.
- `change.diff`: the diff.
- `context/` (optional): repository files **outside the diff**, unchanged by the MR. Treat this folder as the rest of the repo, the place a reviewer would grep. Several planted issues are only visible from here.
- `EXPECTED.md`: the grading rubric. It lists the planted issues the review must find, acceptable extras, what the review must not do, the expected decision, and the expected odds range. **Never show this file to the agent doing the review.**
- `REVIEW.md` (optional): a sample review produced with the skill.

## Running an evaluation

1. Give a fresh agent the skill (`skills/thinking-in-bets-review/`) plus a scenario's `MR_DESCRIPTION.md`, `change.diff`, and `context/`. Do not give it `EXPECTED.md`.
2. Save its review.
3. Grade the review against `EXPECTED.md`:
   - **Planted issues found:** each planted issue is found with at least the stated impact.
   - **Must-not violations:** count any.
   - **Decision:** it matches the expected decision.
   - **Odds:** they fall inside the stated range.
4. To measure what the skill adds, run the same scenario without the skill as a baseline.

`tests/test_scenarios.py` checks that every scenario is well-formed and that the swear jar runs on it.
