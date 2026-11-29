import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "autoresearch"))
import tib_checks  # noqa: E402

FIX = ROOT / "tests" / "fixtures" / "reviews"
RC = (FIX / "request_changes.md").read_text()
APPROVE = (FIX / "approve.md").read_text()

MINIMAL_BAD = """# Review
Looks good to me, this is obviously fine and definitely safe.

## Findings
### 1. Rename variable
Use a better name.

**Decision:** Approve
"""


def test_parse_decision_and_odds_from_real_reviews():
    assert tib_checks.parse_decision(RC) == "Request changes"
    assert tib_checks.parse_decision(APPROVE) == "Approve"
    assert tib_checks.parse_as_is_odds(RC) == 5
    assert tib_checks.parse_as_is_odds(APPROVE) == 85


def test_findings_are_extracted():
    fs = tib_checks.findings(RC)
    assert len(fs) >= 5
    assert all(f.startswith("### ") for f in fs)


def test_real_reviews_score_high():
    assert tib_checks.tib_score(RC) > 0.85
    assert tib_checks.tib_score(APPROVE) > 0.85


def test_unstructured_review_scores_low():
    checks = tib_checks.check_review(MINIMAL_BAD)
    assert checks["bet_named"] == 0
    assert checks["premortem"] == 0
    assert checks["findings_calibrated"] == 0
    assert checks["verdict_as_bet"] == 0
    assert checks["own_language"] < 1
    assert tib_checks.tib_score(MINIMAL_BAD) < 0.3


def test_certainty_is_penalized():
    md = RC.replace("confidence ~99%", "confidence 100%", 1)
    assert tib_checks.check_review(md)["no_certainty"] == 0


def test_descriptive_never_is_not_overconfidence():
    md = APPROVE + "\nThe test never reaches the empty-input branch.\n"
    assert tib_checks.check_review(md)["own_language"] == tib_checks.check_review(APPROVE)["own_language"]


def test_quoted_claims_do_not_count_against_reviewer():
    prose = tib_checks.reviewer_prose('| "This is obviously safe" | none | Unbacked |\nThe author wrote `definitely`.')
    assert "obviously" not in prose and "definitely" not in prose
