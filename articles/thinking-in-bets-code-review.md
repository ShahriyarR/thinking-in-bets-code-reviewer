# The 3-line PR that broke the tax filings

*An AI code reviewer that thinks in bets, and why "catching the bug" is only half the job.*

---

Here is a pull request. Would you approve it?

> **Fix invoice rounding (SUPPORT-3021)**
>
> A customer saw 2 cents where their calculator gave 3 (2.5 → 3). Switched `round_cents` to round half up, like a calculator. `round_cents` is only used for invoice display, so this has no other effect. Updated the invoice test.

```diff
-from decimal import Decimal, ROUND_HALF_EVEN
+from decimal import Decimal, ROUND_HALF_UP

 def round_cents(value: Decimal) -> int:
-    """Round to whole cents. Half-even on purpose: unbiased over millions of
-    payout conversions (FIN-12). Do not change without Finance."""
-    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_EVEN))
+    """Round to whole cents."""
+    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
```

It's a real customer complaint and a tiny diff. The test is updated and CI is green.

But `round_cents` is also called by the code that converts about 2 million seller payouts a month, and by the code that computes VAT for tax filings. The tax authority expects half-even rounding there. Neither file is in the diff. And the diff deletes the one comment that warned against exactly this change.

This is the trickiest of the 15 test cases I built for my reviewer skill. The bug isn't in the diff, the description confidently says it doesn't exist, and the test was edited so that it passes.

## The idea: every PR is a bet

Annie Duke's *Thinking in Bets* is about making decisions under uncertainty. Three of its ideas map directly onto code review:

1. **A decision is a bet**, not a certainty. A PR bets that its benefit is worth its risk.
2. **Don't judge a decision by its outcome** ("resulting"). "Tested locally" and "CI is green" are outcomes, and outcomes mix skill with luck.
3. **"Wanna bet?"** When someone states a belief, ask what they would wager on it. Every confident claim in a PR is a bet the author has to back with evidence.

I turned these into a Claude skill: a step-by-step review procedure plus a report template. Here is how a coding agent actually used it on this PR. Everything quoted is from its real output.

## How the agent uses the skill

![How the agent uses the skill](images/1-how-the-agent-uses-the-skill.png)

There's no magic here. The skill is three markdown files and a small script:

- **The description** decides *when* the skill loads.
- **The workflow** decides the *order* the agent thinks in.
- **The template** decides the *shape* of the answer.

The script (a "swear jar" for overconfident wording) flagged the PR's two riskiest words before the agent had read a line of code.

## How the reviewer thought

![The review in 4 moves](images/2-review-in-4-moves.png)

The skill has more steps than this, including a premortem, a search for every caller, and proposed guardrails. These four moves carry the idea. The order matters: claims are tested before any finding is rated, so the verdict is built on evidence, not first impressions.

**"Wanna bet?": the claim is checked, not trusted.**

![Wanna bet?](images/3-wanna-bet.png)

The agent didn't argue with the author. It asked who else calls `round_cents`, found that two of the three callers move money or file tax, and marked the claim **Contradicted**. Then it gave a concrete input (25¢ × 10% = 2.5¢) that anyone can test.

**Resulting check: could the test have failed?**

> Only for the display path. The expected value was edited from `"0.02"` to `"0.03"` to match the new behavior. No test pins payout, fee or VAT rounding.

"The test passes" is an outcome. The real question is whether the test *could* have failed.

**Every concern goes into one bucket, and only findings can block.**

![Only findings can block](images/4-only-findings-can-block.png)

No finding claims 100%. The agent says where its doubt is ("only whether the comment still reflects the current registration") and what would change its mind ("confirmation from Tax that the registered method has changed"). That's the book's point: state beliefs as probabilities, so others know how to correct you.

Its proposed fix keeps `round_cents` half-even, adds a display-only helper for invoices, and adds exact-half tests on the VAT and payout paths that "would fail against this diff".

## The honest part: a plain AI reviewer catches it too

I ran the same model with no skill, just "you are a senior code reviewer", four times. It requested changes in all four runs. Modern LLMs are good at noticing a deleted "Do not change without Finance" comment.

Then I tried to build a bug the plain reviewer would miss. I wrote six scenarios for it. In three, the reviewer got the relevant files. In the other three, it got only the diff and had to search a noisy 40-file repo itself. The plain reviewer found the bug every time. The skill made the agent more thorough (it opened every evidence file in 9 of 9 searching runs, against 4 of 9 without it), but that never changed a verdict.

So the bug alone doesn't justify the skill. **The other half of the job does.** I gave both reviewers a genuinely good PR: a page-size cap with an incident link, log data, client checks, boundary tests and a rollback plan.

![Same doubt, two reviewers](images/5-same-doubt-two-reviewers.png)

The plain reviewer's blockers were reasonable questions: is the Django version new enough, does some middleware change the 400, is the error body HTML instead of JSON? But they were mostly about code it couldn't see, on a change that is trivial to revert. The thinking-in-bets reviewer asked the same question, weighed it at ~5% because the PR's own tests would fail otherwise, and approved.

A reviewer that blocks everything is as useless as one that approves everything. You stop listening to both. Calibration is what makes the "Request changes" on the rounding PR mean something.

## What made it work

I didn't hand-tune the skill. I adapted Karpathy's **autoresearch** loop: an agent edits the skill, a fixed evaluation scores reviews against 12 test cases, and a change is kept only if the score beats the measured noise. Three held-out cases checked that the gains generalized.

- **Score:** 93.4 → 97.4 on the dev cases, 94.3 → 96.7 on the held-out cases.
- **Bug recall:** about 97% throughout. The gains were all in **calibration**.

The rules the loop kept read like the book:

- Judge a PR against the alternative of **not merging**, not against perfection.
- Weigh an uncertain concern by its **expected value** (probability × harm), not its worst case.
- A pre-existing risk counts again when the PR **claims to fix it**, because merging would create false assurance.
- Put uncertainty into **confidence**, never also into impact.

One more lesson: the same rules failed when written as a paragraph, and worked once the report template gave each kind of concern its own slot. Models follow the structure they fill in.

## Takeaways

1. **Treat claims as bets.** "Only used for display" is a claim you can check with a grep.
2. **Ask whether the test could have failed**, not whether it passed.
3. **Calibrate in both directions.** A reviewer earns its "no" by knowing when to say "yes".

*Figures are generated from the real review output by `articles/images/make_figures.py`.*

The skill, the test cases, the plain-vs-skill comparisons and the autoresearch harness are open source: [github.com/ShahriyarR/thinking-in-bets-code-reviewer](https://github.com/ShahriyarR/thinking-in-bets-code-reviewer). This PR is the `side-effect-rounding` case.
