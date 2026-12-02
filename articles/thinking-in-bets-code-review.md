# The 3-line PR that broke the tax filings

*An AI code reviewer that thinks in bets, and why "catching the bug" is only half the job.*

---

Here is a pull request. Would you approve it?

> **Fix invoice rounding (SUPPORT-3021)**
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

I turned these into a Claude skill: a step-by-step review procedure plus a report template. Here is how the model actually reasoned through this PR. Everything quoted below is from its real output.

## How the reviewer thought

**1. Name the bet, and steelman it first.**

> This MR bets that making a customer's displayed invoice line match their calculator (2.5 → 3) is worth changing the rounding mode of a shared money helper.
> **Steelman:** The customer complaint is real, and half-up is what most people expect on a displayed invoice.

It starts by stating the author's case at its strongest, before looking for problems.

**2. "Wanna bet?": check every claim.**

| Claim | Evidence | Verdict |
|---|---|---|
| "`round_cents` is only used for invoice display" | `vat.py:10`, `payouts.py:8` and `payouts.py:12` also call it | **Contradicted** |
| "so this has no other effect" | VAT, payout and fee results change on exact-half values | **Contradicted** |

The description's central claim is checked against the repo, not taken on trust.

**3. Blast radius: who else calls the changed code?**

> `round_cents` → `billing/invoices.py` (display), `billing/vat.py` (filed VAT), `shop/payouts.py` (~2M conversions/month) *(condensed)*

This step is mandatory. Side-effect regressions live in the files a diff *doesn't* show.

**4. Resulting check: could the test fail if the code were wrong?**

> Only for the display path. The expected value was edited from `"0.02"` to `"0.03"` to match the new behavior. No test pins payout, fee or VAT rounding.

"The test passes" is an outcome. The real question is whether the test *could* have failed.

**5. Premortem: it's six months later and this caused an incident. What happened?**

> 1. "Filed VAT no longer reconciles with tax-authority registration"
> 2. "Seller payouts drift upward and marketplace fees are overcharged"

**6. Findings come with confidence and a concrete input.**

> **VAT rounding now diverges from the registered half-even method — confidence ~90%, impact critical.**
> `net_cents=25`, `rate=0.10` gives 2.5, which was 2 and is now 3. My doubt is only whether the comment still reflects the current registration.
> **Would change my mind:** confirmation from Tax that the registered method has changed.

The confidence isn't 100%. The model says exactly where its doubt is and what evidence would change its mind. That's the book's point: express beliefs as probabilities, so others know how to correct you.

**7. The verdict is a bet.**

> Merged as-is, I'd bet ~5% this ships without an incident.
> Assuming every finding above is fixed: ~90%.
> **Decision:** Request changes.

The fix it proposed keeps `round_cents` half-even and adds a display-only helper for invoices. It also asked for exact-half tests on the VAT and payout paths, which "would fail against this diff".

## The honest part: a plain AI reviewer catches it too

I ran the same model with no skill, just "you are a senior code reviewer", four times. It requested changes in all four runs. Modern LLMs are good at noticing a deleted "Do not change without Finance" comment.

So the bug alone doesn't justify the skill. **The other half of the job does.**

I gave both reviewers a genuinely good PR: a page-size cap with an incident link, log data, client checks, boundary tests and a rollback plan.

- **Plain reviewer:** *Request changes* in 3 of 3 runs. The blocker each time was how `BadRequest` becomes a 400. Is the project's Django version new enough? Does some middleware change it? Is the error body HTML instead of JSON? Reasonable questions, but mostly about code it couldn't see, on a change that is trivial to revert.
- **Thinking-in-bets reviewer:** *Approve* in every run. The same doubt became an **open question** (≤50% confidence, no impact rating, never blocks), and the as-is odds stayed at 85–90%.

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

The skill, the 15 test cases and the autoresearch harness are open source: [github.com/ShahriyarR/thinking-in-bets-code-reviewer](https://github.com/ShahriyarR/thinking-in-bets-code-reviewer). This PR is the `side-effect-rounding` case.
