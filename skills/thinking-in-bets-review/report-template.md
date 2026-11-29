# Review report template

Fill in every section. If a section is empty, say "none" and why.

```markdown
## The bet
This MR bets that <benefit> is worth <risk/cost>.
Alternatives considered: <list, or "none stated — please add">.

## Claims ledger ("Wanna bet?")
| Claim (source) | Evidence in diff | Verdict |
|---|---|---|
| "<quoted claim>" (description) | <test/line, or nothing> | Backed / Unbacked / Contradicted |

## Resulting check
- <argument from outcome> → <what it does and does not show>

## Premortem — it's 6 months later and this caused an incident
1. <headline> — <mechanism>
2. ...
3. ...
**For this bet to pay off, these must hold:** <assumptions>

## Findings (ranked by confidence × impact)
### 1. <title> — confidence ~N%, impact <low|medium|high|critical>
`path/to/file.ext:LINE`
<what happens, under what conditions, with evidence>
**Would change my mind:** <fact or test that would show it's fine>
**Suggested change:** <concrete fix>

### Nits (low impact, any confidence)
- <low-impact items, one line each>

## Precommitments (guardrails)
- <test / flag / alert / limit / rollback that caps the downside>

## Reconnaissance — what I didn't check
- <gap> — would change verdict if <condition>

## Verdict
Merged as-is, I'd bet ~N% this ships without an incident.
Assuming every finding above is fixed: ~M%.
**Decision:** Approve | Request changes | Need information
```
