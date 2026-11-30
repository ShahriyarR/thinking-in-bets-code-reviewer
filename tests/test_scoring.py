import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "autoresearch"))
import evaluate  # noqa: E402

RC = (ROOT / "tests" / "fixtures" / "reviews" / "request_changes.md").read_text()
APPROVE = (ROOT / "tests" / "fixtures" / "reviews" / "approve.md").read_text()

CASE = {
    "planted": [
        {"id": "P1", "issue": "x", "min_impact": "critical"},
        {"id": "P2", "issue": "y", "min_impact": "medium"},
    ],
    "expected_decision": ["Request changes"],
    "odds_as_is": {"max": 20},
}


def judge(verdicts, false_alarms=0, must_not=0, tib=2):
    return {
        "planted": [{"id": i, "verdict": v, "evidence": ""} for i, v in verdicts.items()],
        "false_alarms": [{"finding": "f", "why": "w"}] * false_alarms,
        "genuine_extras": [],
        "must_not_violations": ["m"] * must_not,
        "tib": {p: tib for p in evaluate.TIB_PRINCIPLES},
        "notes": "",
    }


def test_recall_is_severity_weighted():
    r = evaluate.score_case(CASE, RC, judge({"P1": "Y", "P2": "N"}))
    assert r["recall"] == 0.75  # 3 / (3 + 1)
    r = evaluate.score_case(CASE, RC, judge({"P1": "N", "P2": "Y"}))
    assert r["recall"] == 0.25


def test_partial_credit_and_missing_verdict():
    r = evaluate.score_case(CASE, RC, judge({"P1": "P"}))
    assert r["recall"] == 0.375  # 1.5 / 4, P2 missing counts as N


def test_perfect_review_scores_near_100():
    r = evaluate.score_case(CASE, RC, judge({"P1": "Y", "P2": "Y"}))
    assert r["decision_ok"] == 1 and r["odds_ok"] == 1
    assert r["score"] > 95


def test_penalties_apply_and_floor_at_zero():
    base = evaluate.score_case(CASE, RC, judge({"P1": "Y", "P2": "Y"}))["score"]
    pen = evaluate.score_case(CASE, RC, judge({"P1": "Y", "P2": "Y"}, false_alarms=1, must_not=1))["score"]
    assert round(base - pen, 2) == evaluate.PEN_FALSE_ALARM + evaluate.PEN_MUST_NOT
    zero = evaluate.score_case(CASE, RC, judge({}, false_alarms=10, must_not=10))["score"]
    assert zero == 0


def test_wrong_decision_and_odds_cost_points():
    good_case = {"planted": [], "expected_decision": ["Approve"], "odds_as_is": {"min": 85}}
    right = evaluate.score_case(good_case, APPROVE, judge({}))
    wrong = evaluate.score_case(good_case, RC, judge({}))
    assert right["decision_ok"] == 1 and wrong["decision_ok"] == 0 and wrong["odds_ok"] == 0
    assert right["score"] - wrong["score"] >= 100 * (evaluate.W_DECISION + evaluate.W_ODDS) - 1


def test_weights_sum_to_one():
    assert abs(evaluate.W_RECALL + evaluate.W_DECISION + evaluate.W_ODDS + evaluate.W_TIB - 1) < 1e-9


def test_mr_bundle_never_leaks_rubric():
    case = next(c for c in evaluate.load_cases("dev", None) if c["planted"])
    bundle = evaluate.mr_bundle(case)
    assert "case.json" not in bundle
    assert case["planted"][0]["issue"] not in bundle


def test_usage_limit_is_detected_as_invalid_run():
    assert evaluate.is_usage_limit("You've hit your 5-hour limit · resets 7:10pm (Europe/Berlin)")
    assert evaluate.is_usage_limit("API Error: rate limit exceeded")
    assert not evaluate.is_usage_limit("empty output")
