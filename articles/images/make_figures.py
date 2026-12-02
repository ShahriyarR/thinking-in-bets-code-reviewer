#!/usr/bin/env python3
"""Generate the article figures as SVG, then render 2x PNGs with headless Chrome.

Usage: python3 articles/images/make_figures.py
Every quoted string comes from a real review of cases/side-effect-rounding (skill v0.3)
or cases/good-mr-pagination-cap.
"""
import html
import subprocess
from pathlib import Path

OUT = Path(__file__).resolve().parent
W = 1456
FONT = "-apple-system, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'SF Mono', Menlo, Consolas, monospace"

INK, MUTED, LINE, CARD, BG = "#1F2328", "#59636E", "#D0D7DE", "#F6F8FA", "#FFFFFF"
BLUE, PURPLE, ORANGE, GREEN, RED, AMBER = "#0969DA", "#8250DF", "#BC4C00", "#1A7F37", "#CF222E", "#9A6700"
TINT = {BLUE: "#DDF4FF", PURPLE: "#FBEFFF", ORANGE: "#FFF1E5", GREEN: "#DAFBE1", RED: "#FFEBE9", AMBER: "#FFF8C5", MUTED: "#F6F8FA"}


def esc(s):
    return html.escape(s, quote=False)


def wrap(text, width_px, size, char=0.53):
    """Greedy word wrap using an average glyph width estimate."""
    max_chars = max(8, int(width_px / (size * char)))
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Svg:
    def __init__(self, height):
        self.h = height
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    def rect(self, x, y, w, h, fill=CARD, stroke=LINE, r=10, sw=1.5):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def text(self, x, y, s, size=17, color=INK, weight=400, anchor="start", family=FONT, italic=False):
        style = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}"{style}>{esc(s)}</text>')

    def para(self, x, y, s, width, size=17, color=INK, weight=400, lh=1.35, italic=False, family=FONT):
        lines = wrap(s, width, size)
        for i, line in enumerate(lines):
            self.text(x, y + i * size * lh, line, size, color, weight, italic=italic, family=family)
        return len(lines) * size * lh

    def arrow(self, x1, y1, x2, y2, color=MUTED, sw=2.5):
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}" marker-end="url(#ah)"/>')

    def svg(self):
        defs = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                f'<path d="M0,0 L10,5 L0,10 z" fill="{MUTED}"/></marker></defs>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{int(self.h)}" viewBox="0 0 {W} {int(self.h)}">'
                f'<rect width="100%" height="100%" fill="{BG}"/>{defs}{"".join(self.parts)}</svg>')


def title(s, t, sub=None):
    s.text(40, 64, t, 34, INK, 700)
    if sub:
        s.text(40, 100, sub, 19, MUTED)


# ---------------------------------------------------------------- fig 1: how the skill is loaded
def fig_loading():
    s = Svg(540)
    title(s, "How the coding agent picks up the skill", "From a pull request to a review: the skill is just files the agent loads and follows.")
    boxes = [
        (BLUE, "1  A PR arrives", ["“Fix invoice rounding (SUPPORT-3021)”", "3-line diff, confident description, test updated, CI green."]),
        (PURPLE, "2  The skill triggers", ["Its description says:", "“Use when reviewing a merge request… when the description makes confident claims… money…”"]),
        (ORANGE, "3  The agent loads it", ["SKILL.md: the 11-step workflow and the scales", "principles.md: 14 ideas from the book", "report-template.md: slots to fill"]),
        (AMBER, "4  It runs the swear jar", ["2 hits in the description:", "“only used for” → were all callers searched?", "“no other effect” → who else calls it?"]),
        (GREEN, "5  The review", ["Works the 11 steps and fills every slot of the template.", "Result: Request changes, ~5% odds as-is."]),
    ]
    bw, gap, top, bh = 246, 36, 150, 280
    for i, (color, head, lines) in enumerate(boxes):
        x = 40 + i * (bw + gap)
        s.rect(x, top, bw, bh, TINT[color], color)
        s.add(f'<rect x="{x}" y="{top}" width="{bw}" height="8" rx="4" fill="{color}"/>')
        s.text(x + 18, top + 46, head, 20, color, 700)
        y = top + 84
        for ln in lines:
            y += s.para(x + 18, y, ln, bw - 36, 16, INK) + 8
        if i < len(boxes) - 1:
            s.arrow(x + bw + 4, top + bh / 2, x + bw + gap - 4, top + bh / 2)
    s.para(40, 478, "In Claude Code the skill loads when its description matches the task. In the evaluation harness the same three files are given to the model up front. Either way, the agent follows the same workflow and template.", W - 80, 16, MUTED, italic=True)
    return s


# ---------------------------------------------------------------- fig 2: the 11 steps on this PR
STEPS = [
    (BLUE, "Gather", "1", "Gather", "Reconnaissance",
     "Read the description and diff. The swear jar flagged “only used for” and “no other effect”. Noted that commit messages and the ticket were missing."),
    (BLUE, "Gather", "2", "Blast radius", "What don’t I know?",
     "Searched every caller of round_cents: invoices.py (display), vat.py (filed VAT), and payouts.py twice (FX conversion and fee split)."),
    (PURPLE, "Frame", "3", "Name the bet, steelman it", "Decisions are bets · CUDOS",
     "“This MR bets that making a customer’s invoice line match their calculator is worth changing the rounding mode of a shared money helper.” Steelman: the complaint is real, and the patch is tiny and revertible."),
    (ORANGE, "Test the claims", "4", "Claims ledger", "“Wanna bet?”",
     "“only used for invoice display” → Contradicted (vat.py, payouts.py). “no other effect” → Contradicted. The deleted FIN-12 docstring → Partly backed, and the PR doesn’t answer it."),
    (ORANGE, "Test the claims", "5", "Resulting check", "Resulting: outcome ≠ decision",
     "Could the updated test fail if the code were wrong? Only for display: its expected value was edited from 0.02 to 0.03. No test pins VAT or payout rounding."),
    (ORANGE, "Test the claims", "6", "Premortem", "Premortem and backcasting",
     "Six months later: “Filed VAT no longer reconciles.” “Seller payouts drift upward.” “Invoice and filing disagree.”"),
    (GREEN, "Decide", "7", "Sort concerns into buckets", "Calibration · expected value",
     "Findings: VAT ~90% critical, payouts ~90% critical, guard removed ~90% medium. Open questions: other callers? display vs charge? negative amounts?"),
    (GREEN, "Decide", "8", "Credit existing guardrails", "Truthseeking group",
     "The invoice test covers display only. The “Do not change without Finance” docstring was the guardrail, and this PR deletes it."),
    (GREEN, "Decide", "9", "Precommitments", "Ulysses contracts",
     "Exact-half tests for VAT and payouts “that would fail against this diff”. A separate display-only helper. Finance as code owner of money.py."),
    (GREEN, "Decide", "10", "Reconnaissance", "What would change my mind?",
     "Callers beyond these files? Is TAX-9 still the registered method? FX-rate precision: changes how often, not the direction."),
    (GREEN, "Decide", "11", "Verdict as a bet", "Thinking in bets",
     "“Merged as-is, I’d bet ~5% this ships without an incident. Fixed: ~90%.” → Request changes."),
]


def fig_pipeline():
    rows = []
    for color, phase, n, name, principle, did in STEPS:
        lines = len(wrap(did, 880, 17))
        rows.append(max(92, 30 + lines * 23 + 14))
    s = Svg(170 + sum(rows) + 12 * len(rows) + 70)
    title(s, "The 11 steps, applied to one PR", "Left: the skill’s step and the book principle behind it. Right: what the agent actually did on the rounding PR.")
    y = 140
    s.text(110, y, "SKILL STEP", 14, MUTED, 700)
    s.text(470, y, "WHAT THE AGENT DID", 14, MUTED, 700)
    y += 18
    last_phase = None
    for (color, phase, n, name, principle, did), h in zip(STEPS, rows):
        s.rect(40, y, W - 80, h, BG, LINE, 10, 1.2)
        s.add(f'<rect x="40" y="{y}" width="10" height="{h}" rx="4" fill="{color}"/>')
        if phase != last_phase:
            s.add(f'<text x="{W - 52}" y="{y + 26}" font-family="{FONT}" font-size="13" font-weight="700" fill="{color}" text-anchor="end">{esc(phase.upper())}</text>')
            last_phase = phase
        s.add(f'<circle cx="84" cy="{y + 34}" r="18" fill="{TINT[color]}" stroke="{color}" stroke-width="2"/>')
        s.text(84, y + 40, n, 16, color, 700, "middle")
        s.text(116, y + 34, name, 19, INK, 700)
        s.text(116, y + 60, principle, 15, MUTED, italic=True)
        s.para(470, y + 32, did, 880, 17, INK)
        y += h + 12
    s.para(40, y + 26, "Quotes are from the agent’s real review. The order matters: claims are tested against the repo (steps 2–6) before any finding is rated (step 7).", W - 80, 15, MUTED, italic=True)
    return s


# ---------------------------------------------------------------- fig 3: one claim, checked
def fig_claim():
    s = Svg(720)
    title(s, "“Wanna bet?”: one claim, checked against the repo", "The agent treats the PR description as a bet the author has to back with evidence.")
    # claim card
    s.rect(40, 150, 360, 300, TINT[AMBER], AMBER)
    s.text(62, 186, "THE CLAIM (PR DESCRIPTION)", 13, AMBER, 700)
    s.para(62, 224, "“round_cents is only used for invoice display, so this has no other effect.”", 316, 21, INK, 600)
    s.rect(62, 362, 316, 66, BG, AMBER, 8, 1.2)
    s.text(78, 390, "swear jar: unverified-claim ×2", 15, AMBER, 700)
    s.text(78, 414, "“Were all callers searched?”", 15, INK)
    s.arrow(404, 300, 470, 300)
    # callers
    s.text(480, 166, "BLAST RADIUS: EVERY CALLER OF round_cents", 13, MUTED, 700)
    callers = [
        (GREEN, "✓", "billing/invoices.py · render_line_total", "Invoice display. Consistent with the claim."),
        (RED, "✗", "billing/vat.py · line_vat", "Filed VAT. Must be half-even (TAX-9), reconciled monthly."),
        (RED, "✗", "shop/payouts.py · convert_payout, split_marketplace_fee", "~2M payout conversions a month. Half-even on purpose (FIN-12)."),
    ]
    y = 184
    for color, mark, where, what in callers:
        s.rect(480, y, 560, 84, TINT[color], color, 10, 1.4)
        s.text(504, y + 50, mark, 30, color, 700)
        s.text(546, y + 34, where, 14, INK, 700, family=MONO)
        s.text(546, y + 62, what, 16, INK)
        y += 100
    s.arrow(1046, 300, 1094, 300)
    # verdict
    s.rect(1100, 150, 316, 300, TINT[RED], RED, 10, 2)
    s.text(1258, 196, "LEDGER VERDICT", 13, RED, 700, "middle")
    s.add(f'<rect x="1130" y="214" width="256" height="58" rx="8" fill="{RED}"/>')
    s.text(1258, 252, "CONTRADICTED", 26, "#FFFFFF", 800, "middle")
    s.para(1124, 306, "Two of three callers move money or file tax. The description’s central claim is false.", 270, 16, INK)
    # concrete input strip
    s.rect(40, 492, W - 80, 190, CARD, LINE)
    s.text(64, 530, "THE CONCRETE INPUT THE AGENT GAVE (TO MAKE THE FINDING TESTABLE)", 13, MUTED, 700)
    s.text(64, 580, "net 25¢ × VAT 10% = 2.5¢", 26, INK, 700, family=MONO)
    s.rect(560, 548, 250, 56, TINT[GREEN], GREEN, 8)
    s.text(685, 584, "half-even → 2¢  (registered)", 17, GREEN, 700, "middle")
    s.rect(830, 548, 250, 56, TINT[RED], RED, 8)
    s.text(955, 584, "half-up → 3¢  (this PR)", 17, RED, 700, "middle")
    s.para(64, 640, "Finding: “VAT rounding now diverges from the registered half-even method”. Confidence ~90%, impact critical. Would change my mind: confirmation from Tax that the registered method has changed.", W - 130, 17, INK)
    return s


# ---------------------------------------------------------------- fig 4: buckets to verdict
def fig_buckets():
    s = Svg(1010)
    title(s, "Every concern goes into exactly one bucket. Only findings can block.", "Step 7 of the skill. This structure, not a paragraph of advice, is what made the reviewer calibrated.")
    buckets = [
        (RED, "FINDINGS", "≥ 70% · rated by impact · can block", [
            ("VAT rounding diverges from the registered method", "~90% · critical"),
            ("Payouts and fees biased upward at scale", "~90% · critical"),
            ("“Do not change without Finance” guard removed", "~90% · medium")]),
        (AMBER, "OPEN QUESTIONS", "≤ 50% or unseen code · never block", [
            ("Other callers in jobs or templates?", "~50%"),
            ("Does display match what is charged?", "~30%"),
            ("Negative amounts: −2.5 → −3 intended?", "~30%")]),
        (MUTED, "NITS", "low impact · any confidence", [
            ("New comment explains the customer, not the trade-off", "")]),
        (GREEN, "PRE-EXISTING", "or disclosed · not counted", [
            ("none identified", "")]),
    ]
    bw, gap, top = 322, 22, 150
    for i, (color, head, sub, items) in enumerate(buckets):
        x = 40 + i * (bw + gap)
        s.rect(x, top, bw, 420, TINT[color], color, 12, 1.8)
        s.text(x + 20, top + 40, head, 20, color, 800)
        s.text(x + 20, top + 66, sub, 15, MUTED)
        y = top + 92
        for what, conf in items:
            lines = wrap(what, bw - 64, 16)
            h = 24 + len(lines) * 21 + (24 if conf else 0)
            s.rect(x + 16, y, bw - 32, h, BG, color, 8, 1)
            s.para(x + 32, y + 28, what, bw - 64, 16, INK)
            if conf:
                s.text(x + 32, y + 28 + len(lines) * 21 + 4, conf, 15, color, 700)
            y += h + 12
    # verdict panel
    vy = 610
    s.rect(40, vy, W - 80, 360, CARD, LINE)
    s.text(64, vy + 42, "FROM BUCKETS TO A VERDICT (THE SKILL’S RULES)", 13, MUTED, 700)
    rules = [
        ("Any critical finding at ≥ 70%", "→ as-is odds anchor ≤ 20%"),
        ("Open questions move odds by probability × harm", "→ never to their worst case"),
        ("Any finding with high or critical impact", "→ Request changes"),
    ]
    y = vy + 84
    for a, b in rules:
        s.text(64, y, a, 18, INK, 600)
        s.text(560, y, b, 18, INK)
        y += 38
    # odds bar
    bx, by, bwid = 64, vy + 236, 1000
    s.text(bx, by - 22, "Odds this ships without an incident", 16, MUTED, 600)
    s.add(f'<rect x="{bx}" y="{by}" width="{bwid}" height="22" rx="11" fill="#EAEEF2"/>')
    for pct, color, label in [(5, RED, "~5% as-is"), (90, GREEN, "~90% with fixes")]:
        cx = bx + bwid * pct / 100
        s.add(f'<circle cx="{cx}" cy="{by + 11}" r="15" fill="{color}" stroke="#FFFFFF" stroke-width="3"/>')
        s.text(cx, by + 62, label, 17, color, 700, "middle")
    s.text(bx, by + 98, "0%", 14, MUTED)
    s.text(bx + bwid, by + 98, "100%", 14, MUTED, anchor="end")
    s.add(f'<rect x="1110" y="{vy + 200}" width="282" height="110" rx="10" fill="{RED}"/>')
    s.text(1251, vy + 244, "DECISION", 14, "#FFE3E0", 700, "middle")
    s.text(1251, vy + 284, "Request changes", 26, "#FFFFFF", 800, "middle")
    return s


# ---------------------------------------------------------------- fig 5: same doubt, two reviewers
def fig_contrast():
    s = Svg(670)
    title(s, "The other half: a good PR, the same kind of doubt", "Page-size cap with incident link, log data, boundary tests and a rollback plan. Both reviewers wondered the same thing.")
    s.rect(40, 140, W - 80, 76, TINT[AMBER], AMBER)
    s.text(W / 2, 186, "“Does BadRequest really become a 400 on this Django setup?”", 22, INK, 700, "middle")
    lanes = [
        (RED, "Plain reviewer (same model, no skill)", "Treated it as a blocker. One review’s heading: “Must verify before merge”.", "Request changes", "3 of 3 runs"),
        (GREEN, "Thinking-in-bets reviewer", "Filed it as an open question: “~5%, since the new tests would likely fail otherwise”. Open questions never block.", "Approve · ~85% odds", "5 of 5 runs"),
    ]
    y = 250
    for color, who, how, verdict, runs in lanes:
        s.rect(40, y, W - 80, 160, BG, color, 12, 2)
        s.add(f'<rect x="40" y="{y}" width="12" height="160" rx="5" fill="{color}"/>')
        s.text(76, y + 44, who, 21, color, 800)
        s.para(76, y + 84, how, 820, 18, INK)
        s.arrow(930, y + 80, 1010, y + 80)
        s.add(f'<rect x="1020" y="{y + 40}" width="372" height="80" rx="10" fill="{color}"/>')
        s.text(1206, y + 78, verdict, 24, "#FFFFFF", 800, "middle")
        s.text(1206, y + 106, runs, 15, "#FFFFFF", 600, "middle")
        y += 186
    s.para(40, 640, "The skill didn’t ignore the doubt. It weighed it: probability × harm, using the PR’s own tests as evidence.", W - 80, 17, MUTED, italic=True)
    return s


FIGS = {
    "1-skill-loading": fig_loading,
    "2-eleven-steps": fig_pipeline,
    "3-wanna-bet-claim": fig_claim,
    "4-buckets-to-verdict": fig_buckets,
    "5-same-doubt-two-reviewers": fig_contrast,
}

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def main():
    for name, fn in FIGS.items():
        svg = fn()
        path = OUT / f"{name}.svg"
        path.write_text(svg.svg())
        png = OUT / f"{name}.png"
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                        f"--window-size={W},{int(svg.h)}", f"--screenshot={png}", path.as_uri()],
                       check=True, capture_output=True, timeout=60)
        print(f"{png.name}: {W}x{int(svg.h)} @2x")


if __name__ == "__main__":
    main()
