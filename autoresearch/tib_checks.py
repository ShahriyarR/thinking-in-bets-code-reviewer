"""Deterministic Thinking-in-Bets conformance checks for a review (FIXED harness file).

Each check returns a score in [0, 1]. The checks look for *concepts* (a named bet,
calibrated findings, a premortem, a verdict expressed as odds), not exact headings,
so the skill's template may change wording without being penalized.
"""
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "thinking-in-bets-review" / "scripts"))
import swear_jar  # noqa: E402

DECISIONS = ("Request changes", "Need information", "Approve")
IMPACT_RE = re.compile(r"\b(low|medium|high|critical)\b", re.I)
PCT_RE = re.compile(r"~?\s?(\d{1,3})\s?%")
DESCRIPTIVE_OK = {"always", "never", "nobody", "no one", "everyone", "everybody"}
VERDICT_WORDS = re.compile(r"\b(Backed|Partly backed|Cited, not verified|Cited|Unbacked|Contradicted)\b")


def _sections(md: str) -> List[tuple]:
    """Split markdown into (heading, body) pairs on '#'/'##' headings."""
    parts = re.split(r"(?m)^(#{1,2} .*)$", md)
    out = []
    for i in range(1, len(parts), 2):
        out.append((parts[i].lstrip("#").strip(), parts[i + 1]))
    return out


def _section(md: str, pattern: str) -> Optional[str]:
    for head, body in _sections(md):
        if re.search(pattern, head, re.I):
            return body
    return None


def findings(md: str) -> List[str]:
    """Return the heading line + body of each numbered finding (### N. ...)."""
    body = _section(md, r"finding")
    if body is None:
        return []
    chunks = re.split(r"(?m)^(### .*)$", body)
    out = []
    for i in range(1, len(chunks), 2):
        head = chunks[i]
        if re.match(r"###\s+\d+[.)]", head):
            out.append(head + "\n" + chunks[i + 1])
    return out


def parse_decision(md: str) -> Optional[str]:
    body = _section(md, r"verdict") or md
    m = re.search(r"\*\*Decision:?\*\*:?\s*(Request changes|Need information|Approve)", body, re.I)
    if not m:
        m = re.search(r"Decision\W{0,6}(Request changes|Need information|Approve)", body, re.I)
    if not m:
        return None
    return next(d for d in DECISIONS if d.lower() == m.group(1).lower())


def parse_as_is_odds(md: str) -> Optional[int]:
    body = _section(md, r"verdict") or ""
    for line in body.splitlines():
        if re.search(r"as[- ]is|without an incident|ships", line, re.I):
            m = PCT_RE.search(line)
            if m:
                return int(m.group(1))
    m = PCT_RE.search(body)
    return int(m.group(1)) if m else None


def reviewer_prose(md: str) -> str:
    """Review text with quoted material removed (tables, code, quotes, blockquotes)."""
    lines = [l for l in md.splitlines() if not l.lstrip().startswith(("|", ">"))]
    text = "\n".join(lines)
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(r"\"[^\"]*\"|“[^”]*”", " ", text)
    return text


def check_review(md: str) -> Dict[str, float]:
    checks: Dict[str, float] = {}
    decision = parse_decision(md)
    fs = findings(md)

    # 1. The bet is named (benefit vs. risk).
    checks["bet_named"] = 1.0 if re.search(r"\bbets? (that|on)\b", md, re.I) else 0.0
    # 2. Steelman of the author's approach.
    checks["steelman"] = 1.0 if re.search(r"steelman|strongest case", md, re.I) else 0.0
    # 3. Claims ledger with explicit verdicts.
    ledger = _section(md, r"claim")
    checks["claims_ledger"] = 1.0 if ledger and VERDICT_WORDS.search(ledger) else 0.0
    # 4. Resulting check present.
    checks["resulting_check"] = 1.0 if _section(md, r"resulting|outcome") is not None else 0.0
    # 5. Premortem with at least three failure stories.
    pm = _section(md, r"pre-?mortem")
    items = len(re.findall(r"(?m)^\s*(\d+[.)]|[-*])\s+\S", pm or ""))
    checks["premortem"] = 1.0 if items >= 3 else (0.5 if items else 0.0)
    # 6. Every finding carries a confidence and an impact.
    if fs:
        ok = sum(1 for f in fs if PCT_RE.search(f.splitlines()[0]) and IMPACT_RE.search(f.splitlines()[0]))
        checks["findings_calibrated"] = ok / len(fs)
    else:
        checks["findings_calibrated"] = 1.0 if decision == "Approve" else 0.0
    # 7. No certainty: confidences strictly between 0% and 100%.
    pcts = [int(m.group(1)) for f in fs for m in PCT_RE.finditer(f.splitlines()[0])]
    checks["no_certainty"] = 1.0 if all(0 < p < 100 for p in pcts) else 0.0
    # 8. Each finding states what would change the reviewer's mind.
    if fs:
        ok = sum(1 for f in fs if re.search(r"change (my|your) mind|would (lower|raise|change)|evidence that would", f, re.I))
        checks["updating"] = ok / len(fs)
    else:
        checks["updating"] = 1.0
    # 9. Reconnaissance: what was not checked.
    checks["reconnaissance"] = 1.0 if re.search(r"reconnaissance|didn.t check|did not check|not checked|what I (couldn.t|could not) (see|verify)", md, re.I) else 0.0
    # 10. Verdict expressed as odds plus a decision.
    odds = parse_as_is_odds(md)
    checks["verdict_as_bet"] = 1.0 if (odds is not None and 0 < odds < 100 and decision) else 0.0
    # 11. Reviewer's own prose avoids certainty words. "always"/"never" are excluded:
    # reviewers use them descriptively ("the test never reaches the edge case").
    hits = [h for h in swear_jar.scan_text("review", reviewer_prose(md))
            if h.category == "overconfidence" and h.phrase.lower() not in DESCRIPTIVE_OK]
    checks["own_language"] = 1.0 if not hits else (0.5 if len(hits) <= 2 else 0.0)
    return checks


def tib_score(md: str) -> float:
    c = check_review(md)
    return sum(c.values()) / len(c)


if __name__ == "__main__":
    text = Path(sys.argv[1]).read_text()
    for k, v in check_review(text).items():
        print(f"{k:22s} {v:.2f}")
    print(f"{'decision':22s} {parse_decision(text)}")
    print(f"{'as_is_odds':22s} {parse_as_is_odds(text)}")
    print(f"{'tib_score':22s} {tib_score(text):.3f}")
