#!/usr/bin/env python3
"""Generate the article figures (neobrutalist style) as SVG, then render 2x PNGs with headless Chrome.

Usage: python3 articles/images/make_figures.py
Every quoted string comes from a real review of cases/side-effect-rounding (skill v0.3).
Figure 5's numbers come from cases/RESULTS.md.
"""
import html
import subprocess
from pathlib import Path

OUT = Path(__file__).resolve().parent
W = 1456

HEAVY = "'Arial Black', 'Helvetica Neue', Arial, sans-serif"
BODY = "'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "Menlo, 'SF Mono', Consolas, monospace"

BLACK, WHITE, CREAM = "#111111", "#FFFFFF", "#FFF4E0"
YELLOW, PINK, CYAN, LIME, ORANGE, RED, LILAC = "#FFD60A", "#FF7AB6", "#4DD9FF", "#A6FF5C", "#FF9F45", "#FF4D4D", "#C4A7FF"
STROKE, SHADOW = 4, 8


def esc(s):
    return html.escape(s, quote=False)


def wrap(text, width_px, size, char):
    max_chars = max(6, int(width_px / (size * char)))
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

    def card(self, x, y, w, h, fill=WHITE, shadow=SHADOW, rot=0):
        t = f' transform="rotate({rot} {x + w / 2} {y + h / 2})"' if rot else ""
        self.add(f'<g{t}><rect x="{x + shadow}" y="{y + shadow}" width="{w}" height="{h}" fill="{BLACK}"/>'
                 f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{BLACK}" stroke-width="{STROKE}"/></g>')

    def text(self, x, y, s, size=22, color=BLACK, family=BODY, weight=700, anchor="start", rot=0, cx=None, cy=None):
        t = f' transform="rotate({rot} {cx} {cy})"' if rot else ""
        self.add(f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
                 f'fill="{color}" text-anchor="{anchor}"{t}>{esc(s)}</text>')

    def para(self, x, y, s, width, size=22, color=BLACK, family=BODY, weight=600, lh=1.3, char=0.55, anchor="start"):
        lines = wrap(s, width, size, char)
        for i, ln in enumerate(lines):
            self.text(x, y + i * size * lh, ln, size, color, family, weight, anchor)
        return len(lines) * size * lh

    def heading(self, x, y, s, size=26, color=BLACK, anchor="start"):
        self.text(x, y, s.upper(), size, color, HEAVY, 900, anchor)

    def sticker(self, x, y, w, h, label, fill, size=30, sub=None, rot=-4, color=BLACK):
        cx, cy = x + w / 2, y + h / 2
        self.add(f'<g transform="rotate({rot} {cx} {cy})">'
                 f'<rect x="{x + SHADOW}" y="{y + SHADOW}" width="{w}" height="{h}" fill="{BLACK}"/>'
                 f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{BLACK}" stroke-width="{STROKE}"/>'
                 f'<text x="{cx}" y="{cy + (size * 0.35 if not sub else -2)}" font-family="{HEAVY}" font-size="{size}" font-weight="900" fill="{color}" text-anchor="middle">{esc(label.upper())}</text>'
                 + (f'<text x="{cx}" y="{cy + size * 0.95}" font-family="{BODY}" font-size="{int(size * 0.62)}" font-weight="800" fill="{color}" text-anchor="middle">{esc(sub)}</text>' if sub else "")
                 + "</g>")

    def arrow(self, x1, y, x2):
        """Chunky horizontal arrow."""
        self.add(f'<line x1="{x1}" y1="{y}" x2="{x2 - 18}" y2="{y}" stroke="{BLACK}" stroke-width="8"/>'
                 f'<path d="M{x2 - 24},{y - 16} L{x2},{y} L{x2 - 24},{y + 16} z" fill="{BLACK}"/>')

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{int(self.h)}" viewBox="0 0 {W} {int(self.h)}">'
                f'<rect width="100%" height="100%" fill="{CREAM}"/>{"".join(self.parts)}</svg>')


def title(s, t, sub=None, tag=None):
    if tag:
        s.card(40, 34, len(tag) * 15 + 36, 44, YELLOW, 5)
        s.text(58, 65, tag.upper(), 20, BLACK, HEAVY, 900)
        y = 136
    else:
        y = 92
    s.heading(40, y, t, 46)
    if sub:
        s.text(40, y + 44, sub, 22, BLACK, BODY, 600)


# ---------------------------------------------------------------- 1: how the agent uses the skill
def fig_uses_skill():
    s = Svg(580)
    title(s, "How the agent uses the skill", "No magic: three markdown files and one script.", tag="the setup")
    cards = [
        (PINK, "1 · Trigger", ["Skill description matches the PR:", "“reviewing a merge request… confident claims… money”"]),
        (CYAN, "2 · Load", ["SKILL.md → the steps", "principles.md → the book", "template → the slots"]),
        (YELLOW, "3 · Swear jar", ["“only used for”", "“no other effect”", "→ who else calls it?"]),
        (LIME, "4 · Review", ["Fills every slot.", "Ends with a bet on the outcome."]),
    ]
    w, gap, top, h = 296, 58, 240, 280
    for i, (fill, head, lines) in enumerate(cards):
        x = 40 + i * (w + gap)
        s.card(x, top, w, h, fill)
        s.heading(x + 22, top + 52, head, 27)
        s.add(f'<line x1="{x}" y1="{top + 76}" x2="{x + w}" y2="{top + 76}" stroke="{BLACK}" stroke-width="{STROKE}"/>')
        y = top + 118
        for ln in lines:
            y += s.para(x + 22, y, ln, w - 44, 22, BLACK, BODY, 700) + 10
        if i < len(cards) - 1:
            s.arrow(x + w + 12, top + h / 2, x + w + gap - 4)
    return s


# ---------------------------------------------------------------- 2: the review in 4 moves
def fig_four_moves():
    s = Svg(700)
    title(s, "The review in 4 moves", "Each move is an idea from Thinking in Bets. Each line is condensed from the agent’s review.", tag="the skill")
    moves = [
        (PINK, "1 · Name the bet", "Is matching a customer’s calculator worth changing a shared money helper?"),
        (YELLOW, "2 · Wanna bet?", "“Only used for invoice display” → CONTRADICTED by vat.py and payouts.py."),
        (CYAN, "3 · Could the test fail?", "No. Its expected value was edited from 0.02 to 0.03 to match the change."),
        (LIME, "4 · Bet on the outcome", "~5% this ships without an incident as-is. ~90% once fixed."),
    ]
    w, h, gx, gy, top = 660, 200, 56, 40, 230
    for i, (fill, head, line) in enumerate(moves):
        x = 40 + (i % 2) * (w + gx)
        y = top + (i // 2) * (h + gy)
        s.card(x, y, w, h, fill)
        s.heading(x + 28, y + 58, head, 32)
        s.para(x + 28, y + 118, line, w - 60, 27, BLACK, BODY, 700)
    return s


# ---------------------------------------------------------------- 3: wanna bet on one claim
def fig_wanna_bet():
    s = Svg(820)
    title(s, "Wanna bet?", "The PR description is a bet. The agent checks it against the repo.", tag="the claim")
    # claim sticker
    s.card(40, 236, 380, 250, YELLOW, rot=-2)
    s.add(f'<g transform="rotate(-2 230 361)">')
    s.text(66, 282, "THE PR SAYS:", 20, BLACK, HEAVY, 900)
    s.para(66, 330, "“round_cents is only used for invoice display.”", 330, 30, BLACK, BODY, 800, char=0.52)
    s.add("</g>")
    s.arrow(440, 361, 520)
    # callers
    s.heading(536, 250, "Who else calls it?", 24)
    rows = [
        (LIME, "✓", "invoices.py", "display"),
        (RED, "✗", "vat.py", "tax filings"),
        (RED, "✗", "payouts.py", "2M payouts / month"),
    ]
    y = 272
    for fill, mark, f, what in rows:
        s.card(536, y, 500, 74, fill if fill == LIME else PINK, 6)
        s.text(562, y + 50, mark, 34, BLACK, HEAVY, 900)
        s.text(612, y + 47, f, 24, BLACK, MONO, 700)
        s.text(1012, y + 47, what, 22, BLACK, BODY, 800, "end")
        y += 92
    # stamp
    s.sticker(1086, 300, 330, 120, "Contradicted", RED, 34, rot=-8, color=WHITE)
    s.text(1250, 486, "2 of 3 callers move", 21, BLACK, BODY, 800, "middle")
    s.text(1250, 514, "money or file tax.", 21, BLACK, BODY, 800, "middle")
    # concrete input
    s.card(40, 580, W - 88, 190, WHITE)
    s.heading(68, 628, "The concrete input the agent gave", 22)
    s.text(68, 712, "25¢ × 10% = 2.5¢", 44, BLACK, MONO, 800)
    s.sticker(620, 664, 330, 70, "half-even → 2¢", LIME, 26, rot=0)
    s.sticker(1000, 664, 330, 70, "this PR → 3¢", PINK, 26, rot=0)
    return s


# ---------------------------------------------------------------- 4: only findings can block
def fig_buckets():
    s = Svg(920)
    title(s, "Only findings can block", "Every concern goes into exactly one bucket. Then the odds follow.", tag="the verdict")
    buckets = [
        (PINK, "Findings", "≥70% · can block", [("VAT ≠ registered method", "90% · CRITICAL"), ("Payouts biased upward", "90% · CRITICAL"), ("Finance guard deleted", "90% · MEDIUM")]),
        (YELLOW, "Open questions", "≤50% · never block", [("Other callers?", "50%"), ("Display ≠ charge?", "30%"), ("Negative amounts?", "30%")]),
        (WHITE, "Nits", "low impact", [("Comment explains the customer, not the trade-off", "")]),
        (LIME, "Pre-existing", "not counted", [("none", "")]),
    ]
    w, gap, top, h = 320, 26, 236, 370
    for i, (fill, head, sub, items) in enumerate(buckets):
        x = 40 + i * (w + gap)
        s.card(x, top, w, h, fill)
        s.heading(x + 20, top + 46, head, 26)
        s.text(x + 20, top + 76, sub, 19, BLACK, BODY, 700)
        y = top + 100
        for it, tag in items:
            lines = wrap(it, w - 64, 19, 0.56)
            ih = 22 + len(lines) * 25 + (28 if tag else 0)
            s.add(f'<rect x="{x + 18}" y="{y}" width="{w - 36}" height="{ih}" fill="{WHITE}" stroke="{BLACK}" stroke-width="3"/>')
            s.para(x + 32, y + 31, it, w - 64, 19, BLACK, BODY, 700, 1.33, 0.56)
            if tag:
                s.text(x + 32, y + 31 + len(lines) * 25 + 4, tag, 18, BLACK, HEAVY, 900)
            y += ih + 14
    # odds bar
    by = 700
    s.heading(40, by, "Odds it ships without an incident", 24)
    s.add(f'<rect x="48" y="{by + 38}" width="900" height="40" fill="{BLACK}"/>'
          f'<rect x="40" y="{by + 30}" width="900" height="40" fill="{WHITE}" stroke="{BLACK}" stroke-width="{STROKE}"/>')
    for pct, fill, label in [(5, PINK, "~5% as-is"), (90, LIME, "~90% fixed")]:
        cx = 40 + 900 * pct / 100
        s.add(f'<rect x="{cx - 18}" y="{by + 22}" width="36" height="56" fill="{fill}" stroke="{BLACK}" stroke-width="{STROKE}"/>')
        s.text(max(cx, 40) if pct < 50 else cx, by + 120, label, 24, BLACK, HEAVY, 900, "start" if pct < 50 else "middle")
    s.text(40, by + 160, "0%", 18, BLACK, BODY, 700)
    s.text(940, by + 160, "100%", 18, BLACK, BODY, 700, "end")
    s.sticker(1030, by - 10, 370, 150, "Request changes", RED, 32, sub="2 critical findings", rot=-5, color=WHITE)
    return s


# ---------------------------------------------------------------- 5: same doubt, two reviewers
def fig_four_tests():
    """Numbers from cases/RESULTS.md (showcase, agentic, calibration sections)."""
    tests = [
        ("Known bugs", "13 buggy PRs, incl. the rounding one", "26/26", "26/26", "blocked"),
        ("Built to fool it", "3 PRs designed for the plain reviewer to miss", "9/9", "9/9", "blocked"),
        ("Search a repo", "Only the diff; evidence hidden in ~40 files", "9/9", "9/9", "blocked"),
        ("Good PRs", "12 correct PRs on scary paths: don’t block", "36/36", "36/36", "approved"),
    ]
    top, rh, gap = 300, 128, 28
    s = Svg(top + len(tests) * (rh + gap) + 170)
    title(s, "Four tests, one answer", "Same model, same judge. Plain = a one-line “senior code reviewer” prompt.", tag="the results")
    cx = {"plain": 840, "skill": 1140}
    s.heading(cx["plain"] + 130, top - 26, "Plain", 28, anchor="middle")
    s.heading(cx["skill"] + 130, top - 26, "With skill", 28, anchor="middle")
    for i, (head, sub, plain, skill, verb) in enumerate(tests):
        y = top + i * (rh + gap)
        s.card(40, y, 760, rh, WHITE)
        s.heading(68, y + 56, head, 32)
        s.text(68, y + 96, sub, 23, BLACK, BODY, 700)
        s.sticker(cx["plain"], y + 12, 260, rh - 24, plain, LIME, 34, sub=verb, rot=-3)
        s.sticker(cx["skill"], y + 12, 260, rh - 24, skill, LIME, 34, sub=verb, rot=3)
    y = top + len(tests) * (rh + gap) + 6
    s.card(40, y, W - 88, 96, YELLOW)
    s.text(W / 2 - 4, y + 60, "What the skill did change: reviews ~3× longer, cost ~1.8× higher.", 30, BLACK, BODY, 800, "middle")
    return s


FIGS = {
    "1-how-the-agent-uses-the-skill": fig_uses_skill,
    "2-review-in-4-moves": fig_four_moves,
    "3-wanna-bet": fig_wanna_bet,
    "4-only-findings-can-block": fig_buckets,
    "5-four-tests-one-answer": fig_four_tests,
}

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def main():
    for old in list(OUT.glob("*.svg")) + list(OUT.glob("*.png")):
        old.unlink()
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
