"""Every scenario is a structured test case: inputs + a case.json rubric."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "cases"
sys.path.insert(0, str(ROOT / "skills" / "thinking-in-bets-review" / "scripts"))
import swear_jar  # noqa: E402

CASE_DIRS = sorted(p for p in CASES.iterdir() if p.is_dir() and not p.name.startswith("_"))
IMPACTS = {"low", "medium", "high", "critical"}
DECISIONS = {"Approve", "Request changes", "Need information"}
VERDICTS = {"Backed", "Partly backed", "Cited, not verified", "Unbacked", "Contradicted"}


def load(d: Path) -> dict:
    return json.loads((d / "case.json").read_text())


@pytest.mark.parametrize("d", CASE_DIRS, ids=lambda p: p.name)
def test_case_has_inputs_and_rubric(d):
    for name in ("MR_DESCRIPTION.md", "change.diff", "case.json"):
        assert (d / name).is_file(), f"{d.name} is missing {name}"
    assert not (d / "EXPECTED.md").exists(), "rubrics live in case.json"


@pytest.mark.parametrize("d", CASE_DIRS, ids=lambda p: p.name)
def test_case_json_schema(d):
    c = load(d)
    assert c["id"] == d.name
    assert c["split"] in {"dev", "holdout", "showcase", "agentic", "calibration"}
    assert c["kind"]
    ids = [p["id"] for p in c["planted"]]
    assert len(ids) == len(set(ids))
    for p in c["planted"]:
        assert p["min_impact"] in IMPACTS and p["issue"]
    for cl in c["claims"]:
        assert cl["claim"] and set(cl["acceptable_verdicts"]) <= VERDICTS
    assert c["must_not"]
    assert set(c["expected_decision"]) <= DECISIONS and c["expected_decision"]
    rng = c["odds_as_is"]
    assert set(rng) <= {"min", "max"} and rng
    assert all(0 < v < 100 for v in rng.values())


@pytest.mark.parametrize("d", CASE_DIRS, ids=lambda p: p.name)
def test_good_mrs_have_no_planted_bugs_and_expect_approve(d):
    c = load(d)
    if c["expected_decision"] == ["Approve"]:
        assert c["planted"] == [] and "min" in c["odds_as_is"]
    else:
        assert c["planted"], "a case that expects changes must plant at least one bug"


@pytest.mark.parametrize("d", CASE_DIRS, ids=lambda p: p.name)
def test_diff_parses(d):
    diff = (d / "change.diff").read_text()
    assert diff.startswith("diff --git ")
    assert re.findall(r"^diff --git a/(\S+) b/", diff, re.M)
    swear_jar.scan_diff(diff)


@pytest.mark.parametrize("d", CASE_DIRS, ids=lambda p: p.name)
def test_context_files_marked_outside_diff(d):
    ctx = d / "context"
    if not ctx.exists():
        pytest.skip("no context")
    for f in ctx.rglob("*"):
        if f.is_file():
            assert "outside the diff" in f.read_text().splitlines()[0], f


def test_splits():
    splits = [load(d)["split"] for d in CASE_DIRS]
    assert splits.count("holdout") >= 3
    assert splits.count("dev") >= 10
    holdout = [load(d) for d in CASE_DIRS if load(d)["split"] == "holdout"]
    assert any(c["expected_decision"] == ["Approve"] for c in holdout), "holdout needs a calibration case"


def test_readme_lists_every_case():
    readme = (CASES / "README.md").read_text()
    for d in CASE_DIRS:
        assert f"`{d.name}`" in readme, d.name


@pytest.mark.parametrize("name", ["good-mr-pagination-cap", "holdout-good-mr-flag-cleanup"])
def test_good_mr_descriptions_avoid_swear_jar_overconfidence(name):
    hits = swear_jar.scan_text("MR", (CASES / name / "MR_DESCRIPTION.md").read_text())
    assert not [h for h in hits if h.category == "overconfidence"]
