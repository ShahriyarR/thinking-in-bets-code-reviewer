# thinking-in-bets-code-reviewer

An AI code / merge request reviewer skill based on Annie Duke's *Thinking in Bets*.

Most reviews say "this is wrong" or "LGTM". This one treats every merge request as a **bet**:
the author is wagering that the change's benefit is worth its risk, across futures nobody can
fully see. So the review grades the **decision**, not the outcome. "Tested locally" and
"CI is green" are outcomes, and outcomes mix skill with luck.

## What a review contains

| Section | Principle from the book |
|---|---|
| **The bet**: what is wagered, and against which alternatives | Decisions are bets |
| **Claims ledger**: every claim in the MR marked Backed / Unbacked / Contradicted | "Wanna bet?" |
| **Resulting check**: arguments from outcome called out | Resulting |
| **Premortem**: three most likely incident headlines, plus backcasting | Premortem / backcasting |
| **Findings** with confidence (10–90%), impact, and *what would change my mind* | Calibrated uncertainty, expected value |
| **Precommitments**: guardrails that cap the downside | Ulysses contracts |
| **Reconnaissance**: what the reviewer did not check | "What don't I know?" |
| **Verdict as a bet**: "I'd bet ~N% this ships without an incident" | Thinking in bets |

**The percentages are estimates, not measurements.** The finding confidences and the verdict odds are the model's own judgment, guided by anchor tables in `SKILL.md` (for example, any likely critical finding means ≤20% odds). They have never been checked against what real PRs did after merging. The test harness only checks that the odds fall in a range set by hand for each case. Calibrating them would mean logging the odds for every merged PR and comparing them with later reverts and incidents, over a few hundred PRs.

The tone follows Merton's CUDOS norms, which the book uses to describe a truthseeking group:
critique the code, not the author.

A bundled script, `swear_jar.py`, mechanically flags overconfident language ("always",
"obviously", "guaranteed"), unverified claims ("no behavior change", "backward compatible"),
and resulting ("tested locally", "went great last time"). It scans added diff lines and the
MR description.

## Layout

```
skills/thinking-in-bets-review/
  SKILL.md            # the skill: workflow, tone, common mistakes
  principles.md       # 14 principles from the book mapped to review questions
  report-template.md  # the output shape
  scripts/swear_jar.py
cases/                  # 15 test cases (12 dev + 3 holdout): MR, diff, context, case.json rubric
autoresearch/           # karpathy-style improvement loop: program.md, evaluate.py, tib_checks.py
tests/                  # swear_jar + scenario structure tests
.claude-plugin/plugin.json
```

## Install

**As a Claude Code plugin:** add this repository as a plugin marketplace source, or copy the
skill into your personal skills directory:

```bash
cp -r skills/thinking-in-bets-review ~/.claude/skills/
```

Then ask: *"Review this MR using thinking in bets"* or *"Do a premortem review of my branch"*.

## Run the swear jar yourself

```bash
git diff main...HEAD | python3 skills/thinking-in-bets-review/scripts/swear_jar.py - --text MR_DESCRIPTION.md
```

Add `--json` for machine-readable output. The script always exits 0, because it is a prompt
for scrutiny, not a gate.

## Development

```bash
uv run pytest
```

## Improving the skill: autoresearch

`autoresearch/` adapts [karpathy/autoresearch](https://github.com/karpathy/autoresearch) to this skill. In the original, an agent edits `train.py` and keeps the change if `val_bpb` improves. Here, an agent edits the skill's markdown files and keeps the change if a fixed evaluation's **score** improves.

| autoresearch | Here |
|---|---|
| `train.py` (agent edits) | `skills/thinking-in-bets-review/*.md` |
| `prepare.py` (fixed) | `autoresearch/evaluate.py`, `tib_checks.py`, `prompts/`, `cases/` |
| `val_bpb` | **score** 0–100: severity-weighted bug recall, decision and odds accuracy, Thinking-in-Bets conformance (deterministic checks plus an LLM judge), minus penalties for false alarms and must-not violations |
| keep / `git reset` | keep if the mean of 2 runs beats the best by the measured noise; otherwise reset |
| `results.tsv` | same, untracked |
| `program.md` | `autoresearch/program.md` (human-edited) |

Overfitting guards:
- three **holdout** cases the agent never sees
- `tests/test_skill_generality.py`, a deny-list of case-specific terms in the skill

Each evaluation runs the reviewer and the judge headlessly (`claude -p`, no tools). One dev run takes about 2–3 minutes and costs about $1.7.

```bash
python3 autoresearch/evaluate.py --cases good-mr-pagination-cap   # one case
python3 autoresearch/evaluate.py                                   # dev split
python3 autoresearch/evaluate.py --split holdout                   # final check
```

To start a research run, open Claude Code in this repo and say: *"read autoresearch/program.md and kick off a new experiment"*.

## Status

v0.3, the result of autoresearch run `nov29`:

- **Dev score:** 93.4 → 97.4.
- **Holdout score:** 94.3 → 96.7. The unseen good MR went from 89 to 100.
- **Skill size:** 4% longer than v0.2 (2,670 vs 2,564 words), and 5% shorter than the first version that improved the score.

The gains are in calibration (bug recall was already about 0.97). The details, a per-experiment log and the open issues are in [`cases/RESULTS.md`](cases/RESULTS.md).

## License

MIT
