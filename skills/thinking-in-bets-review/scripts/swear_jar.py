#!/usr/bin/env python3
"""Decision swear jar: flag overconfident and outcome-based language.

Scans the *added* lines of a unified diff, plus any free-text files (MR
description, commit messages), for phrases that signal non-probabilistic
thinking. Hits are prompts for reviewer scrutiny, not findings.

Usage:
    git diff main...HEAD | python3 swear_jar.py - [--text MR.md ...] [--json]
    python3 swear_jar.py change.diff --text MR_DESCRIPTION.md

Always exits 0: this is informational, not a gate.
"""
import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from typing import Iterable, List, Optional, Tuple

# category -> (regex, why it matters)
PATTERNS: List[Tuple[str, str, str]] = [
    # Overconfidence: certainty words that leave no room for being wrong.
    ("overconfidence", r"\balways\b", "Certainty word: under what conditions might it not hold?"),
    ("overconfidence", r"\bnever\b", "Certainty word: under what conditions might it not hold?"),
    ("overconfidence", r"\bobvious(ly)?\b", "'Obvious' skips the evidence. Spell it out."),
    ("overconfidence", r"\bclearly\b", "'Clearly' skips the evidence. Spell it out."),
    ("overconfidence", r"\bcertain(ly)?\b", "Certainty claim: what is the confidence, really?"),
    ("overconfidence", r"\bdefinitely\b", "Certainty claim: what is the confidence, really?"),
    ("overconfidence", r"\bguarantee(d|s)?\b", "Guarantee: what enforces it?"),
    ("overconfidence", r"\bimpossible\b", "Impossible: what makes it so?"),
    ("overconfidence", r"\bcan(no|')t (possibly )?(fail|happen|break)\b", "Can't fail: name the failure modes you ruled out."),
    ("overconfidence", r"\b100\s?%(?! of (traffic|users|requests|customers|the (traffic|users|fleet)))", "100%: nothing in production is 100%."),
    ("overconfidence", r"\btrivial\b", "'Trivial' changes are where luck hides."),
    ("overconfidence", r"\bjust works\b", "'Just works': under which conditions?"),
    ("overconfidence", r"\bshould be fine\b", "'Should be fine': hope, not evidence."),
    ("overconfidence", r"\bno risk\b", "No risk: what is the downside if this is wrong?"),
    ("overconfidence", r"\b(nobody|no one|everyone|everybody)\b", "Universal claim about people: what data shows it?"),
    # Unverified claims: assertions that need evidence in the diff.
    ("unverified-claim", r"\bsafe (change|to)\b|\bis safe\b", "Safety claim: which test or mechanism backs it?"),
    ("unverified-claim", r"\bzero[- ]downtime\b", "Zero-downtime claim: what about rolling deploys (old and new code at once), locks, and backfill time at production size?"),
    ("unverified-claim", r"\bonly used (for|by|in)\b|\bdead code\b|\bunused\b", "Usage claim: were all callers searched, including jobs, config, and tenant overrides?"),
    ("unverified-claim", r"\bno (other |side[- ])?effects?\b", "No-side-effect claim: who else calls the changed code?"),
    ("unverified-claim", r"\b\d+(\.\d+)?\s?x (faster|slower|speedup)\b", "Speedup claim: measured how, on what workload, how many runs?"),
    ("unverified-claim", r"\bno (behaviou?r|functional) changes?\b", "No behavior change: which test would fail if this were false?"),
    ("unverified-claim", r"\bbackwards?[- ]compatible\b", "Compatibility claim: what was checked (callers, schema, API contract)?"),
    ("unverified-claim", r"\bidempotent\b", "Idempotency claim: what enforces it?"),
    ("unverified-claim", r"\bthread[- ]safe\b", "Thread-safety claim: what enforces it?"),
    # Resulting: arguing from an outcome instead of the decision.
    ("resulting", r"\btested locally\b|\btested (on|in|with|against) (my|a) local\b|\bon my laptop\b", "Outcome, not evidence: what scenario, and could it pass if the change were wrong? Local scale is rarely production scale."),
    ("resulting", r"\bworks on my machine\b", "Outcome, not evidence."),
    ("resulting", r"\b(it|this) works\b", "Outcome, not evidence: under what conditions was it observed?"),
    ("resulting", r"\bwent (great|well|fine)\b", "Past outcome cited as precedent: was it skill or luck? Does the risk profile match?"),
    ("resulting", r"\b(ci|pipeline|build) (is )?(green|passe[sd])\b", "Green CI shows the tests passed, not that they cover this change."),
    ("resulting", r"\bnever had (a|any) (problem|issue)s?\b", "Absence of past incidents is weak evidence."),
    ("resulting", r"\bproven\b", "'Proven' by what? One good outcome is not proof."),
]

COMPILED = [(cat, re.compile(rx, re.IGNORECASE), why) for cat, rx, why in PATTERNS]

HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


@dataclass
class Hit:
    source: str
    line: int
    category: str
    phrase: str
    why: str
    text: str


def scan_line(source: str, line_no: int, text: str) -> List[Hit]:
    hits = []
    for cat, rx, why in COMPILED:
        m = rx.search(text)
        if m:
            hits.append(Hit(source, line_no, cat, m.group(0), why, text.strip()))
    return hits


def added_lines(diff: str) -> Iterable[Tuple[str, int, str]]:
    """Yield (path, new_line_number, text) for each added line in a unified diff."""
    path: Optional[str] = None
    new_line = 0
    for raw in diff.splitlines():
        if raw.startswith("+++ "):
            target = raw[4:].strip()
            path = None if target == "/dev/null" else re.sub(r"^b/", "", target)
            continue
        if raw.startswith("--- ") or raw.startswith("diff --git"):
            continue
        m = HUNK_RE.match(raw)
        if m:
            new_line = int(m.group(1))
            continue
        if path is None:
            continue
        if raw.startswith("+"):
            yield path, new_line, raw[1:]
            new_line += 1
        elif raw.startswith("-") or raw.startswith("\\"):
            continue
        else:
            new_line += 1


def scan_diff(diff: str) -> List[Hit]:
    hits: List[Hit] = []
    for path, line_no, text in added_lines(diff):
        hits.extend(scan_line(path, line_no, text))
    return hits


def scan_text(source: str, text: str) -> List[Hit]:
    hits: List[Hit] = []
    for i, line in enumerate(text.splitlines(), start=1):
        hits.extend(scan_line(source, i, line))
    return hits


def format_hits(hits: List[Hit]) -> str:
    if not hits:
        return "Swear jar is empty: no overconfident or outcome-based language found."
    out = ["Decision swear jar: {} hit(s). These are prompts for scrutiny, not findings.".format(len(hits))]
    for h in hits:
        out.append("{}:{} [{}] \"{}\" -> {}\n    {}".format(h.source, h.line, h.category, h.phrase, h.why, h.text))
    return "\n".join(out)


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("diff", nargs="?", help="Unified diff file, or '-' for stdin. Omit to scan only --text files.")
    p.add_argument("--text", action="append", default=[], help="Free-text file to scan (MR description, commit log). Repeatable.")
    p.add_argument("--json", action="store_true", help="Emit JSON instead of text.")
    args = p.parse_args(argv)

    hits: List[Hit] = []
    for path in args.text:
        with open(path, encoding="utf-8") as f:
            hits.extend(scan_text(path, f.read()))
    if args.diff:
        diff = sys.stdin.read() if args.diff == "-" else open(args.diff, encoding="utf-8").read()
        hits.extend(scan_diff(diff))

    if args.json:
        print(json.dumps([asdict(h) for h in hits], indent=2))
    else:
        print(format_hits(hits))
    return 0


if __name__ == "__main__":
    sys.exit(main())
