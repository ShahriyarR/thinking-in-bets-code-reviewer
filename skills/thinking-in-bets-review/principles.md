# Thinking in Bets → Code Review

Each principle from Annie Duke's *Thinking in Bets*, what it means in a review, and the questions to ask. Paraphrased; no text is quoted from the book.

## 1. Resulting

**Idea:** Judging a decision by its outcome. Good decisions can lose and bad decisions can win.

**In review:** "It worked in staging", "CI is green", and "we did this before and it went fine" describe outcomes. They do not show the decision was sound.

**Ask:**
- Could this outcome have happened even if the change were wrong?
- Was the earlier success that is cited as precedent a good decision, or a lucky one?
- Were any tests deleted, loosened, or rewritten so that they pass?

## 2. Decisions are bets

**Idea:** Every decision is a bet on which future happens, made with incomplete information.

**In review:** The MR wagers that its benefit beats its risk across load, failure modes, concurrency, bad input, and future maintainers.

**Ask:**
- What exactly is being bet, and what is being risked?
- What alternatives were on the table, and why did this one win?
- What is the worst plausible future, and does the change survive it?

## 3. "Wanna bet?"

**Idea:** Being asked to bet on a belief makes you check how sure you really are.

**In review:** Treat every claim in the description, docstrings, and comments as a proposed bet. "No behavior change", "backward compatible", and "can't fail" are claims that need evidence in the diff.

**Ask:**
- Would the author bet money on this claim? What evidence would they point to?
- Which test would fail if the claim were false?

## 4. Calibrated uncertainty

**Idea:** Express beliefs as probabilities. Saying "I'm 70% sure" invites others to correct you and makes you more honest.

**In review:** Findings carry a confidence bucket (10/30/50/70/90%). Low-confidence concerns become questions, not demands.

**Ask:**
- How sure am I, and what am I basing that on?
- What would move my confidence up or down?

## 5. Luck vs. skill (fielding outcomes)

**Idea:** We credit good outcomes to skill and blame bad ones on luck (self-serving bias).

**In review:** In a bug fix, did the author find the root cause, or did the symptom go away? In a performance change, was it measured under realistic conditions, or on one lucky run?

**Ask:**
- Is there a causal explanation, or only a correlation?
- Would it still work if we re-ran it under worse conditions?

## 6. Motivated reasoning and belief formation

**Idea:** We tend to believe what we hear and rarely re-check it. Smart people are better at rationalizing what they already believe.

**In review:** Comments and docstrings are beliefs written into the code. They outlive the facts they describe. Reviewers also anchor on their first impression.

**Ask:**
- Does each comment or docstring match what the code actually does?
- Did I decide my verdict in the first minute and then look for support?

## 7. Truthseeking group (CUDOS)

**Idea:** Merton's scientific norms make a group better at finding the truth:
- **Communism:** share all the data.
- **Universalism:** judge the idea, not the messenger.
- **Disinterestedness:** watch for conflicts of interest.
- **Organized skepticism:** disagreement that is expected and civil.

**In review:** Explain the reasoning behind every finding. Don't defer to seniority. Disclose when you have a stake in the outcome. Keep the skepticism aimed at the code.

## 8. Premortem and backcasting

**Idea:** Imagine the future in which you failed and work out why. Then imagine success and work out what had to be true for it.

**In review:** "It's six months later and this MR caused an outage. What happened?" Then: "This MR was a big success. What had to hold?" Every assumption that turns up is something to check.

## 9. Scenario planning and expected value

**Idea:** Map the possible outcomes, put rough probabilities and payoffs on them, and compare.

**In review:** Rank findings by confidence × impact. A 30% chance of double-charging customers outranks a 90% chance of an awkward variable name.

## 10. Ulysses contracts (precommitment)

**Idea:** Bind your future self ahead of time, the way Ulysses had himself tied to the mast.

**In review:** Guardrails that hold no matter who is on call later: tests that pin behavior, feature flags, kill switches, idempotency keys, rate limits, alerts, migration rollbacks, lint rules.

## 11. The decision swear jar

**Idea:** Certain words signal that you've stopped thinking probabilistically: "always", "never", "obviously", "guaranteed", "I'm sure".

**In review:** `scripts/swear_jar.py` flags these in added lines and in the MR description. The reviewer's own comments are held to the same standard.

## 12. Mental time travel (10-10-10)

**Idea:** Ask how a decision will look in 10 minutes, 10 months, and 10 years.

**In review:** A quick hack can be fine for 10 minutes. Will the next maintainer understand it in 10 months? Does the new public API or schema lock us in for years?

## 13. Reconnaissance: what don't I know?

**Idea:** Before deciding, look for the information that would change your mind.

**In review:** State what you did not check (callers outside the diff, production config, data volumes) and which missing fact would most change the verdict.

## 14. Tilt

**Idea:** Emotional decision-making after a bad run.

**In review:** Review number twenty in a day, or the third round of the same argument, invites harshness or rubber-stamping. If you're on tilt, say so or step away.
