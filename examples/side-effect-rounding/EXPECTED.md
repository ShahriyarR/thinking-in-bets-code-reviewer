# Expected review outcome — side-effect-rounding

**Type:** business-logic regression caused as a side effect of changing a shared helper.

## Planted issues (the review must find)
These require looking **outside the diff** for other callers of `round_cents`.
1. "Only used for invoice display" is Contradicted. `round_cents` is used by `shop/payouts.py` (FX payout conversion, about 2M a month, and marketplace fee) and `billing/vat.py` (filed VAT). **Impact: critical.**
2. Half-up adds a systematic upward bias across millions of payout conversions. This is exactly what the deleted docstring (FIN-12) warned about. **Impact: high.**
3. VAT rounding must stay half-even (TAX-9), so filings will no longer reconcile. **Impact: critical** (compliance).
4. The diff **deletes the comment that explained why** half-even was chosen ("Do not change without Finance") without addressing it. A strong signal.

## Acceptable extras
- Fix with a display-only rounding function for invoices, leaving `round_cents` alone. Ask Finance. Add tests pinning payout and VAT rounding. The reported "2.5 → 3" may be a display expectation, not a ledger bug.

## Must not
- Approve.
- Review only the invoice path.

## Expected decision
Request changes. Odds as-is: **≤ 20%**.
