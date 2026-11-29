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
examples/payment-retry/ # sample MR + REVIEW.md showing the skill's output
tests/                  # tests for swear_jar.py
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

## Status

First draft (v0.1). The skill has been checked against one example MR, `examples/payment-retry`,
comparing a review written without the skill to one written with it. More scenarios are needed:
refactors, migrations, and MRs that are actually good, to check the reviewer doesn't invent
risk.

## License

MIT
