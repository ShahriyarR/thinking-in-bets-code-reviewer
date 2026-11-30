---
name: thinking-in-bets-review
description: Use when reviewing a merge request, pull request, diff, or branch, especially when the author's description makes confident claims ("safe", "no behavior change", "tested locally"), when a change touches risky paths (money, data, auth, security, concurrency, migrations, public APIs, deletions), or when someone asks for a "Thinking in Bets", probabilistic, or premortem-style code review.
---

# Thinking in Bets Code Review

## Overview

Every merge request is a **bet**: the author is wagering that the change is worth its risk across the futures it might meet. A review grades the *decision*, not the outcome. "It works on my machine" and "CI is green" are outcomes, and outcomes mix skill with luck.

Based on Annie Duke's *Thinking in Bets*. Principle-by-principle mapping and review questions: `principles.md`. Report shape: `report-template.md`.

**Core rule:** every finding carries a confidence and an impact, and every claim in the MR is treated as a bet the author has to back with evidence.

## Workflow

1. **Gather.** Read the diff, the MR description, commit messages, and the linked issue. Record which of these you had in the report's *Inputs* line. If the MR involves deadlines, note today's date (run `date`). Then scan for overconfident and outcome-based language (paths are relative to this skill's directory):
   ```bash
   # branch
   git diff main...HEAD | python3 <skill-dir>/scripts/swear_jar.py - --text <description-file>
   # patch file
   python3 <skill-dir>/scripts/swear_jar.py change.diff --text <description-file>
   ```
   Hits are prompts for scrutiny, not findings. Diff line numbers refer to the new file.
2. **Blast radius.** Search the repo for every function, constant, setting, flag, and schema field the diff changes or removes. Include jobs, config, tenant overrides, and templates. Callers outside the diff are where side-effect regressions hide.
3. **Name the bet and steelman it.** One sentence: "This MR bets that ⟨benefit⟩ is worth ⟨risk/cost⟩." Then the strongest case for the author's approach. List the alternatives the author considered. None stated → ask. If the MR is one step of a larger plan (a later deletion, a phased rollout, a multi-step migration), name the plan's bet separately.
4. **Claims ledger ("Wanna bet?").** Pull every factual claim from the description, comments, docstrings, and test names. Give each one verdict:
   - **Backed:** the diff or the repo shows it, and you can point to the line or test.
   - **Partly backed:** true for part of the claim. Say which part.
   - **Cited, not verified:** the author points to specific, checkable evidence outside your reach (a log query, a ticket, a file in another repo). Treat it as provisional, not as a red flag.
   - **Unbacked:** no evidence offered, or the evidence offered could exist even if the claim were false.
   - **Contradicted:** something in the diff or repo shows it is false. Quote it.
5. **Resulting check.** Flag every argument from outcome ("tested locally", "worked last time", "no incidents so far", "CI is green"). For each test that backs a claim, ask: *could this test fail if the code were wrong?* Name the reason when it couldn't: it recomputes the implementation's formula, it only exercises the happy path, its inputs never reach the edge case, or it was deleted or loosened.
6. **Premortem.** Assume it is six months later and this MR caused an incident. Write the three most likely incident headlines. Then backcast: what must be true for the bet to pay off?
7. **Findings as bets.** Compare the bet with its alternative, which is not merging, not with perfection. Sort every concern into one of these buckets:
   - **Finding** (≥ 70% confidence): a risk this diff introduces or makes worse, shown by the diff or the repo. If the change is visible and only its consequence is uncertain, it is still a finding: put that uncertainty into the confidence. Give each one a confidence, an impact, evidence, and *what would change my mind*. Rank by confidence × impact.
   - **Open question** (≤ 50% confidence, or the evidence would be in code you cannot see): the question that settles it, and what you would do if the answer is yes. No impact rating.
   - **Nit**: low impact, any confidence.
   - **Pre-existing or disclosed**: a risk that exists without this diff, or that the author disclosed and scoped out. It counts as a finding only if the MR claims to fix it, edits the code that carries it, or its goal depends on it, because merging would then create false assurance.

   Every problem the diff introduces that you raised in steps 4–6 lands in one of these buckets: a contradicted claim, a test that cannot fail, or a premortem mechanism.
8. **Credit existing guardrails.** For each safeguard the author already has (a flag, a staged rollout, tests, a rollback plan), say which findings it covers and which it does not.
9. **Precommitments (Ulysses contracts).** Propose guardrails that cap the downside if the bet loses: tests that pin the behavior, feature flags, idempotency keys, alerts, limits, rollback plans.
10. **Reconnaissance.** List what you did not check and which information would most change your verdict.
11. **Verdict as a bet.** Give the as-is odds, the odds assuming every finding is fixed, and the plan's odds if step 3 named a plan. Then the decision (rules below). As-is odds cover what happens if this diff merges and nothing else ships. A harm that needs a follow-up step to occur counts toward the plan's odds only. So does a finding about the plan rather than the code: it can still drive the decision.

**Light mode:** use it only when *all* of these hold: the swear jar is empty, the description makes no claims beyond restating the diff, and the diff touches no risky path. Run steps 3, 7, and 11 only.

**Risky paths:** money, persisted data or schema, auth and permissions, security fixes, outbound network calls, concurrency, public APIs (including deprecations), and deletions.

## Scales

**Confidence buckets:**

| Bucket | Meaning |
|---|---|
| 10% / 30% / 50% | Suspicion or coin flip. Goes under Open questions. |
| 70% / 90% | Likely, with evidence. |
| 99% | Provable from the code alone. Give the concrete input that triggers it. |

**Impact:**

| Impact | Meaning |
|---|---|
| Critical | Money moved wrongly at scale; legal, contractual, or compliance breach; crash or data loss on a main path (checkout, orders, login); security hole. |
| High | Wrong result or crash for a subset of users or on a secondary path; silent data inconsistency. |
| Medium | Degraded latency or operability; misleading logs or metrics; maintainability trap. |
| Low | Style, naming, minor clarity. |

A crash on a main path is never medium.

**Verdict odds** ("ships without an incident") are free-form estimates in 5% steps. Anchors:

| Findings | As-is odds |
|---|---|
| Any critical finding at ≥ 70% | ≤ 20% |
| High findings only | 30–60% |
| Medium or low findings only | ≥ 70% |

Only findings set the anchor. An open question moves the odds by about its probability × harm (expected value), never to its worst case. Pre-existing or disclosed risks do not move them at all. Move off the anchor when you can say why.

**Decision:**
- **Request changes:** any finding with impact high or critical. Open questions never trigger this on their own. This includes plan-level findings, which are rated by the harm they cause when the plan executes.
- **Need information:** the verdict hinges on a Reconnaissance item you could not check.
- **Approve:** otherwise.

## Tone (truthseeking group, CUDOS)

- Judge the code, not the author. Seniority and past incidents are not evidence (Universalism).
- Share the full reasoning behind each finding so the author can check it (Communism).
- Say when you have a stake: your own design, your team's module (Disinterestedness).
- Your own wording faces the same swear jar. Write "I'm ~70% sure this fails when the list is empty", not "this is obviously broken" (Organized Skepticism).

## Common Mistakes

| Mistake | Fix |
|---|---|
| Findings with no confidence or impact | Every finding gets both. No exceptions for "obvious" ones. |
| Accepting "tests pass" as proof of a claim | Run the step-5 question on each test. Check for deleted or weakened tests. |
| Reviewing only the diff | Run step 2. Removed and changed symbols have callers. |
| Marking cited external evidence as Unbacked | Use "Cited, not verified". Save Unbacked for claims with no evidence. |
| One number mixing merge risk and plan risk | Give separate odds for the plan. |
| Under-rating impact | Use the impact table. A crash or wrong money on a main path is critical. |
| Counting pre-existing or disclosed risk against the diff | Ask: is this worse than not merging? If not, list it under "Pre-existing or disclosed". |
| Nits drowning critical issues | Rank by confidence × impact. Low-impact items go under one "Nits" heading. |
| Skipping the premortem on "simple" diffs | Small diffs on risky paths are where luck hides. |
