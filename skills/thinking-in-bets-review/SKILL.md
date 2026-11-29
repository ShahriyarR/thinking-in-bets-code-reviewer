---
name: thinking-in-bets-review
description: Use when reviewing a merge request, pull request, diff, or branch, especially when the author's description makes confident claims ("safe", "no behavior change", "tested locally"), when a change touches risky paths (money, data, auth, concurrency, migrations), or when someone asks for a "Thinking in Bets", probabilistic, or premortem-style code review.
---

# Thinking in Bets Code Review

## Overview

Every merge request is a **bet**: the author is wagering that the change is worth its risk across the futures it might meet. A review grades the *decision*, not the outcome. "It works on my machine" and "CI is green" are outcomes, and outcomes mix skill with luck.

Based on Annie Duke's *Thinking in Bets*. Principle-by-principle mapping and review questions: `principles.md`. Report shape: `report-template.md`.

**Core rule:** every finding carries a confidence and an impact, and every claim in the MR is treated as a bet the author has to back with evidence.

## Workflow

1. **Gather.** Read the diff, the MR description, commit messages, and the linked issue. If any of these is missing, record it under Reconnaissance. Then scan for overconfident and outcome-based language (paths are relative to this skill's directory):
   ```bash
   # branch
   git diff main...HEAD | python3 <skill-dir>/scripts/swear_jar.py - --text <description-file>
   # patch file
   python3 <skill-dir>/scripts/swear_jar.py change.diff --text <description-file>
   ```
   Hits are prompts for scrutiny, not findings. Diff line numbers refer to the new file.
2. **Name the bet.** One sentence: "This MR bets that ⟨benefit⟩ is worth ⟨risk/cost⟩." List the alternatives the author considered. None stated → ask.
3. **Claims ledger ("Wanna bet?").** Pull every factual claim from the description, comments, docstrings, and test names. For each: what in the diff backs it? Verdict: **Backed**, **Unbacked**, or **Contradicted** (quote the line).
4. **Resulting check.** Flag every argument from outcome ("tested locally", "worked last time", "no incidents so far"). Ask what the evidence would look like if the decision were bad but the outcome had been lucky.
5. **Premortem.** Assume it is six months later and this MR caused an incident. Write the three most likely incident headlines. Then backcast: what must be true for the bet to pay off?
6. **Findings as bets.** For each issue: confidence (10/30/50/70/90%), impact (low/medium/high/critical), evidence, and *what would change my mind*. Rank by confidence × impact. At 50% confidence or below, phrase it as a question. Low-impact issues go under "Nits" at any confidence.
7. **Precommitments (Ulysses contracts).** Propose guardrails that cap the downside if the bet loses: tests that pin the behavior, feature flags, idempotency keys, alerts, limits, rollback plans.
8. **Reconnaissance.** List what you did not check and which information would most change your verdict.
9. **Verdict as a bet.** "Merged as-is, I'd bet ~N% this ships without an incident." Give a second estimate that assumes every finding is fixed. Then: Approve / Request changes / Need information.

**Light mode:** use it when the swear jar is empty and the diff touches no risky path (money, data, auth, concurrency, migrations, public API). Run steps 2, 6, and 9 only.

## Tone (truthseeking group, CUDOS)

- Judge the code, not the author. Seniority and past incidents are not evidence (Universalism).
- Share the full reasoning behind each finding so the author can check it (Communism).
- Say when you have a stake: your own design, your team's module (Disinterestedness).
- Your own wording faces the same swear jar. Write "I'm ~70% sure this double-charges on timeout", not "this is obviously broken" (Organized Skepticism).
- Steelman first: state the strongest reason the author's approach could be right before arguing against it.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Findings with no confidence or impact | Every finding gets both. No exceptions for "obvious" ones. |
| Accepting "tests pass" as proof of a claim | Ask whether the tests could pass if the claim were false. Check for deleted or weakened tests. |
| False precision ("73.4%") | Use the buckets 10/30/50/70/90. |
| Nits drowning critical issues | Rank by expected cost. Low-impact items go under one "Nits" heading. |
| Skipping the premortem on "simple" diffs | Small diffs on risky paths are where luck hides. |
| A verdict without a number | The verdict is a bet. Give the odds. |
