# autoresearch: Thinking in Bets review skill

This is an adaptation of [karpathy/autoresearch](https://github.com/karpathy/autoresearch). There, an agent edits `train.py`, trains for a fixed 5 minutes, and keeps the change if `val_bpb` improved. Here, an agent edits the **review skill**, runs a fixed evaluation over a fixed set of test cases, and keeps the change if the **score** improved.

The human iterates on this file. The agent iterates on the skill.

## Files

| File | Role | Who edits |
|---|---|---|
| `skills/thinking-in-bets-review/SKILL.md`, `principles.md`, `report-template.md` | the thing being optimized (like `train.py`) | **agent** |
| `autoresearch/evaluate.py`, `autoresearch/tib_checks.py`, `autoresearch/prompts/*` | fixed evaluation (like `prepare.py`) | nobody, during a run |
| `cases/*` | fixed test cases: MR, diff, repo context, `case.json` rubric | nobody, during a run |
| `skills/thinking-in-bets-review/scripts/*`, `tests/*` | fixed | nobody, during a run |
| `autoresearch/program.md` | these instructions | human |

## Goal

Get the **highest dev `score`** (0–100, higher is better). The score is the mean over dev cases of:

    100 × (0.45·recall + 0.15·decision_ok + 0.10·odds_ok + 0.30·tib) − 10·must_not − 5·false_alarms

- **recall:** planted bugs found, weighted by severity (critical 3, high 2, medium 1). The judge gives credit Y = 1, P = ½, N = 0. "Catches genuine bugs."
- **false_alarms:** high or critical findings that are not real. "Genuine" bugs, not invented risk.
- **decision_ok / odds_ok:** the decision is in the expected set, and the as-is odds are in the expected range.
- **tib:** Thinking-in-Bets conformance, half from deterministic checks (`tib_checks.py`) and half from the judge's 10-principle rubric. "Fully conforms with the paradigm."
- **must_not:** violations of the case's must-not list (for example, approving a broken MR, or requesting changes on a good one).

## Hard rules

1. **Edit only the three skill markdown files.** Do not touch the evaluation, the cases, the scripts, or the tests. Do not install packages.
2. **Stay general.** The skill must improve *how to review*, not encode answers to these cases. No case names, identifiers, ticket numbers, or bug descriptions specific to a case. `tests/test_skill_generality.py` enforces a deny-list. Run `python3 -m pytest -q tests/test_skill_generality.py` before every evaluation, and fix or discard the change if it fails.
3. **Never look at holdout cases** (`"split": "holdout"`): not their files, not their run outputs. They exist to catch overfitting. The human runs them at the end.
4. **Stay faithful to *Thinking in Bets*.** A change that raises the score by abandoning the paradigm is not allowed. Examples: dropping calibrated confidence, or replacing odds with a pass/fail checklist. When unsure, check `principles.md`.

## Setup (with the human)

1. Agree on a run tag based on today's date, e.g. `nov29`. The branch `autoresearch/<tag>` must not exist.
2. Create it: `git checkout -b autoresearch/<tag>`.
3. Read: `README.md`, `cases/README.md`, `autoresearch/evaluate.py`, `autoresearch/tib_checks.py`, `autoresearch/prompts/*`, and the three skill files.
4. Check that `claude -p` works: `claude -p "Reply OK" --model sonnet`.
5. Create `autoresearch/results.tsv` containing only this header row (tab-separated):

       commit	score	recall	tib	false_alarms	must_not	skill_words	cost_usd	status	description

6. Run the baseline (first experiment, no edits) **twice** in parallel, into two `--out` dirs.

**Measured noise (nov29 baseline):** single runs scored 98.05 and 90.03. The spread comes almost entirely from calibration cases: the good MR scored 89 vs 31, and deprecation 96 vs 70. Bug recall was stable at about 0.99. So **every experiment is two full dev runs, and its score is their mean**. NOISE = **3.0** on that mean.

## The experiment loop

Each experiment takes about 3–5 minutes and costs about $2–4. LOOP until the human interrupts you, or until the budget the human gave at kickoff (experiments or USD) is spent:

1. Look at the git state and the last few rows of `results.tsv`.
2. **Write the bet first.** Before editing, decide the hypothesis and the expected effect, for example "explicit 'introduced vs pre-existing risk' rule → fewer false alarms on good MRs, +3". That becomes the description. Get ideas from the latest dev run's `review.md`, `judge.json`, and `score.json` files (under `autoresearch/runs/<id>/`, dev cases only). Look for **patterns across cases**, not one-off misses.
3. Edit the skill files. Run the generality test.
4. `git commit -am "<description>"`
5. Run two evaluations in parallel: `python3 autoresearch/evaluate.py --out autoresearch/runs/<short-commit>-a > autoresearch/runs/<short-commit>-a.log 2>&1 &`, the same with `-b`, then `wait`. Redirect everything; do not use tee.
6. For each log, `grep "^score:\|^recall:\|^tib:\|^false_alarms:\|^must_not:\|^skill_words:\|^cost_usd:\|^crashes:" <log>`. The experiment's score is the mean of the two.
   - If the grep is empty, the run crashed. Read `tail -n 50 autoresearch/run.log`. Fix it if it is trivial; otherwise log `crash` and revert.
   - If `crashes:` > 0, those cases scored 0. Re-run only if they look like transient CLI errors.
   - If the log ends with `INVALID: usage limit reached`, the run says nothing about the skill. Log nothing, wait for the limit to reset, then re-run the same commit.
7. Decide: keep or discard.
   - **Keep** if `score ≥ best + NOISE`.
   - **Confirm before keeping** if `best + NOISE ≤ score < best + 1.5·NOISE`. One noisy win is an outcome, not proof (*resulting*). Re-run once and use the mean of the two.
   - **Keep (simplicity)** if `|score − best| < NOISE` and `skill_words` dropped by at least 5%. Simpler at equal quality is a win.
   - **Discard** otherwise: `git reset --hard HEAD~1`.
8. Append a row to `results.tsv` with status `keep`, `discard`, or `crash`. Leave `results.tsv` untracked.
9. Never stop to ask whether to continue. If you run out of ideas, re-read `principles.md`, combine near-misses, try removing text, or try restructuring the workflow.

## Timeouts

A full dev evaluation normally finishes in under 6 minutes. If it runs longer than 20 minutes, kill it and treat it as a crash.

## At the end (human)

```bash
python3 autoresearch/evaluate.py --split holdout --out autoresearch/runs/holdout-final > autoresearch/holdout.log 2>&1
```

Compare the holdout score at the baseline commit and at the final commit. If dev went up but holdout didn't, the run overfit, so revert to the last commit that held up on holdout.
