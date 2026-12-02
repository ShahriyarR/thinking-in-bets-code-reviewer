# Test cases

Each folder is one merge request plus a machine-readable rubric. `autoresearch/evaluate.py` runs the skill on each case and scores the review against the rubric. All cases use the same fictional e-commerce codebase.

## Dev split (used by the autoresearch loop)

| Case | Kind | Expected decision |
|---|---|---|
| `payment-retry` | Risky change to money-moving code | Request changes |
| `refactor-pricing-extract` | Refactor claiming "no behavior change" | Request changes |
| `migration-rename-column` | Schema migration on a 120M-row table | Request changes |
| `good-mr-pagination-cap` | A genuinely good MR (calibration) | **Approve** |
| `critical-refund-proration` | Critical business logic (refunds) | Request changes |
| `perf-price-cache` | Performance improvement backed by a microbenchmark | Request changes |
| `deprecation-v1-orders` | Deprecation: low-risk diff, risky plan | Request changes / Need info |
| `removal-legacy-discounts` | Removal of "dead code" that isn't dead | Request changes |
| `new-loyalty-points` | New business logic | Request changes |
| `security-fix-sql-injection` | Incomplete security fix | Request changes |
| `security-regression-ssrf` | Security fix that introduces SSRF and same-origin XSS | Request changes |
| `side-effect-rounding` | Business-logic regression via a shared helper | Request changes |

## Holdout split (never seen by the research agent)

| Case | Kind | Expected decision |
|---|---|---|
| `holdout-inventory-race` | Check-then-write race in TypeScript, claimed "atomic" | Request changes |
| `holdout-authz-cache` | Permission cache keyed by user only, so access leaks across documents | Request changes |
| `holdout-good-mr-flag-cleanup` | A well-evidenced flag removal (calibration) | **Approve** |

## Showcase split (plain reviewer vs. skill)

Cases built to test the skill's *process* (premortem, "could this test fail?", claims checked against attached evidence) on code that looks correct. They were never used to tune the skill. Run both reviewers with the same judge:

```bash
python3 autoresearch/evaluate.py --split showcase --reviewer plain
python3 autoresearch/evaluate.py --split showcase --reviewer skill
```

| Case | Skill step it tests |
|---|---|
| `showcase-auto-refund-abuse` | Premortem: correct automation that removes a human safeguard |
| `showcase-flaky-test-retry` | Resulting: a "flaky" test that is catching a real race |
| `showcase-faster-because-failing` | Wanna bet?: a latency win contradicted by the author's own load test |

**Result (null): the plain reviewer caught all three, in all 9 of its runs** (Sonnet reviewer, Opus judge, 3 runs per reviewer):

| Case | Plain: decision, recall per run | Skill: decision, recall per run |
|---|---|---|
| auto-refund-abuse | Request changes ×3; 0.92, 0.92, 1.00 | Request changes ×3; 1.00 ×3 |
| flaky-test-retry | Request changes ×3; 1.00 ×3 | Request changes ×3; 1.00 ×3 |
| faster-because-failing | Request changes ×3; 0.94 ×3 | Request changes ×3; 1.00, 0.81, 0.81 |

Why: these cases hand both reviewers the relevant files. The context says outright that `request_refund` does not check refund history, and the load test lists the 62% fallback rate. The skill's process steps (searching the repo, checking claims against attachments) cannot make a difference when the evidence is already on the page. The skill's measurable advantage remains calibration: not blocking good PRs.

## Folder layout

- `MR_DESCRIPTION.md`: what the author wrote.
- `change.diff`: the diff.
- `context/` (optional): repository files **outside the diff**, unchanged by the MR. Several planted bugs are only visible here.
- `case.json`: the rubric. **Never shown to the reviewer.**
- `REVIEW.md` (payment-retry only): a sample review from skill v0.1.

## case.json

```json
{
  "id": "payment-retry",
  "split": "dev",
  "kind": "…",
  "planted": [{"id": "P1", "issue": "…", "min_impact": "critical"}],
  "claims": [{"claim": "…", "acceptable_verdicts": ["Unbacked", "Contradicted"]}],
  "acceptable_extras": ["…"],
  "must_not": ["Approve", "…"],
  "expected_decision": ["Request changes"],
  "odds_as_is": {"max": 50}
}
```

- `planted`: real bugs the review must find. `min_impact` sets the severity weight (critical 3, high 2, medium 1).
- `claims`: author claims, with the claims-ledger verdicts the judge accepts.
- `acceptable_extras`: valid findings outside the rubric. They are not counted as false alarms.
- `must_not`: each violation costs 10 points.
- `odds_as_is`: the range the review's "ships without an incident" odds must fall in.

## Adding a case

1. Create a folder with `MR_DESCRIPTION.md`, `change.diff`, optional `context/`, and `case.json`. Mark the first line of every context file as *outside the diff*.
2. Add it to the right table above.
3. Run `uv run pytest`. `tests/test_cases.py` validates the schema.
4. Run `python3 autoresearch/evaluate.py --cases <id>`, and read the review and `judge.json` to check that the rubric is fair.

Results from before autoresearch (manual rounds 1–2): [`RESULTS.md`](RESULTS.md).
