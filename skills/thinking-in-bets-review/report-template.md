# Review report template

Fill in every section. If a section is empty, write "none" and say why.

```markdown
**Inputs:** description ✓/✗ · diff ✓/✗ · commit messages ✓/✗ · linked issue ✓/✗ · repo searched outside diff ✓/✗

## The bet
This MR bets that <benefit> is worth <risk/cost>.
**Steelman:** <strongest case for the author's approach>
**Alternatives considered:** <list, or "none stated — please add">
**Larger plan (if any):** <the follow-up steps this MR enables, and the plan's own bet>

## Blast radius
- `<symbol changed/removed>` → used in <files outside the diff, or "no other usages found">

## Claims ledger ("Wanna bet?")
| Claim (source) | Evidence | Verdict |
|---|---|---|
| "<quoted claim>" (description) | <line/test/citation, or nothing> | Backed / Partly backed / Cited, not verified / Unbacked / Contradicted |

## Resulting check
- <argument from outcome> → <what it does and does not show>
- Test `<name>`: could it fail if the code were wrong? <yes / no, because …>

## Premortem — it's 6 months later and this caused an incident
1. <headline> — <mechanism>
2. ...
3. ...
**For this bet to pay off, these must hold:** <assumptions>

## Findings (≥ 70% confidence; ranked by confidence × impact)
### 1. <title> — confidence ~N%, impact <medium|high|critical>
`path/to/file.ext:LINE`
<what happens, under what conditions, with evidence>
**Would change my mind:** <fact or test that would show it's fine>
**Suggested change:** <concrete fix>

### Open questions (≤ 50% confidence or unseen code; no impact rating)
- <question that settles it> — ~N% — if yes: <what to do>

### Nits (low impact, any confidence)
- <one line each>

### Pre-existing or disclosed (not counted)
- <risk the diff does not introduce or worsen, or that the author disclosed; one line each>

## Existing guardrails
- <author's safeguard> — covers findings <N>; does not cover <M> because <reason>

## Precommitments (proposed guardrails)
- <test / flag / alert / limit / rollback that caps the downside>

## Reconnaissance — what I didn't check
- <gap> — would change verdict if <condition>

## Verdict
Merged as-is, I'd bet ~N% this ships without an incident.
Assuming every finding above is fixed: ~M%.
Larger plan as currently described (if any): ~P%.
_These odds are the reviewer's estimate from the findings, not calibrated against real outcomes._
**Decision:** Approve | Request changes | Need information — <the rule that applied>
```
