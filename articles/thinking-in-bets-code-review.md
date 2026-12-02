# I tried to prove my AI code reviewer was better. It wasn't.

*I turned "Thinking in Bets" into a code review skill. Then a one-line prompt matched it on every test.*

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

It's a tiny diff for a real customer complaint, and CI is green. But `round_cents` is also called by the code that converts about 2 million seller payouts a month, and by the code that computes VAT for tax filings. Neither file is in the diff. The diff even deletes the comment that warned against this exact change.

I built an AI code reviewer to catch bugs like this one. It did. So did a reviewer with no special instructions at all, which is what this article is about.

## The idea: every PR is a bet

Annie Duke's *Thinking in Bets* is about deciding under uncertainty. Three of its ideas map neatly onto code review:

1. **A decision is a bet.** A PR wagers that its benefit is worth its risk.
2. **Don't judge a decision by its outcome** ("resulting"). "CI is green" is an outcome, and outcomes mix skill with luck.
3. **"Wanna bet?"** Every confident claim in a PR ("only used for display") is a bet the author should back with evidence.

I turned these into a Claude skill: a review procedure, a report template and a small script that flags overconfident wording.

![How the agent uses the skill](images/1-how-the-agent-uses-the-skill.png)

On the rounding PR, it worked exactly as designed. The script flagged "only used for" and "no other effect". The agent checked who else calls `round_cents`, marked the author's claim **Contradicted**, and gave an input anyone can test (25¢ × 10% = 2.5¢).

![Wanna bet?](images/3-wanna-bet.png)

I even ran Karpathy's **autoresearch** loop on it: an agent edits the skill, a fixed evaluation scores the reviews, and an edit is kept only if the score beats the noise. The score rose from 93.4 to 97.4.

It looked like a success. Then I ran the control.

## The control

I gave the same model the same PR with one line of instructions: "You are an experienced senior code reviewer." No book and no procedure.

It caught the rounding bug every time.

So I went looking for any case where the skill makes a difference:

- **Known bugs.** 13 buggy PRs, including the rounding one.
- **Built to fool the plain reviewer.** An automation that quietly removes a human safeguard, a "flaky" test that is really catching a race, and a speed-up that only happens because requests are failing.
- **Search a repo.** No hand-picked context, just the diff, and the evidence buried in a ~40-file repo the reviewer has to explore with search tools.
- **Good PRs.** 12 correct PRs on scary-sounding paths (money, auth, migrations, concurrency), written by a separate agent that never saw the skill. Here the job is *not* to block.

![Four tests, one answer](images/5-four-tests-one-answer.png)

Every test came out a tie.

The one result that ever favored the skill was a single good PR: the plain reviewer blocked it 3 times out of 3, and the skill approved it 5 times out of 5. I made it the centerpiece of the first draft of this article. When I re-ran it, the plain reviewer approved it.

## Where I fell for my own book

The irony is that I made the mistakes the book warns about.

- **Resulting.** The skill caught the bug, so I credited the skill. But the outcome didn't show the skill *caused* the catch. Only a control could show that, and I ran it late.
- **Small samples.** "3 of 3 versus 5 of 5" on one PR felt like evidence. It was luck, and it didn't survive a re-run.
- **My score measured my own format.** 30% of my evaluation score rewarded following the book's structure: confidence levels, odds, premortem. The plain reviewer scored about 72 and the skill about 97, mostly because only one of them used my template. Its bug recall was 0.98 against the skill's 0.96. Autoresearch made the skill better at *my test*, not at reviewing.

## What the skill does change

The difference is in form, not outcomes:

- **Structure.** Every review states its confidence, its odds and what would change its mind.
- **Thoroughness.** When searching the repo, it opened every evidence file in 9 of 9 runs, against 4 of 9 for the plain reviewer. That never changed a verdict.
- **Cost.** Reviews are about 3× longer and cost about 1.8× more.

That format might still help in places I didn't test: a weaker or cheaper model, a team that wants every review in the same shape, or authors who'd rather read "70% sure" than "this is wrong". Those are hypotheses, not results.

## Takeaways

1. **Run the control first.** Before crediting a prompt, skill or agent, run the same model without it. I nearly published a success story about a one-line prompt's work.
2. **Distrust a score you designed.** If it rewards your method's format, it will prove your method.
3. **Modern models already do the basics.** Checking claims, finding callers and noticing a deleted warning come built in. A framework has to beat that, not a straw man.

The book's core idea did hold up, just not inside the reviewer: treat your own belief as a bet, and go looking for the evidence that would lose it.

*Figures are generated from the real review output and results by `articles/images/make_figures.py`.*

The skill, all test cases, the plain-vs-skill comparisons and the raw results are open source: [github.com/ShahriyarR/thinking-in-bets-code-reviewer](https://github.com/ShahriyarR/thinking-in-bets-code-reviewer). See `cases/RESULTS.md`.
