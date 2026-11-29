import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
sys.path.insert(0, str(ROOT / "skills" / "thinking-in-bets-review" / "scripts"))
import swear_jar  # noqa: E402

SCENARIOS = sorted(p for p in EXAMPLES.iterdir() if p.is_dir())
REQUIRED = ("MR_DESCRIPTION.md", "change.diff", "EXPECTED.md")


def test_all_scenarios_are_listed_in_readme():
    readme = (EXAMPLES / "README.md").read_text()
    for scenario in SCENARIOS:
        assert f"`{scenario.name}`" in readme, scenario.name


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda p: p.name)
def test_scenario_has_required_files(scenario):
    for name in REQUIRED:
        assert (scenario / name).is_file(), f"{scenario.name} is missing {name}"


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda p: p.name)
def test_expected_states_decision_and_odds(scenario):
    text = (scenario / "EXPECTED.md").read_text()
    assert "## Expected decision" in text
    assert re.search(r"Odds as-is[^*]*\*\*[≤≥] ?\d+%\*\*", text), "EXPECTED.md must give an odds range"
    assert "## Must not" in text


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda p: p.name)
def test_diff_is_parseable(scenario):
    diff = (scenario / "change.diff").read_text()
    assert diff.startswith("diff --git ")
    files = set(re.findall(r"^diff --git a/(\S+) b/", diff, re.M))
    assert files, "diff touches no files"
    swear_jar.scan_diff(diff)  # must not raise


@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda p: p.name)
def test_context_files_are_marked_as_outside_the_diff(scenario):
    context = scenario / "context"
    if not context.exists():
        pytest.skip("no context")
    for f in context.rglob("*"):
        if f.is_file():
            assert "outside the diff" in f.read_text().splitlines()[0], f


def test_good_mr_description_has_empty_swear_jar():
    text = (EXAMPLES / "good-mr-pagination-cap" / "MR_DESCRIPTION.md").read_text()
    assert swear_jar.scan_text("MR", text) == []


@pytest.mark.parametrize("scenario", [
    "payment-retry", "refactor-pricing-extract", "migration-rename-column",
    "perf-price-cache", "deprecation-v1-orders", "removal-legacy-discounts",
    "side-effect-rounding",
])
def test_overconfident_descriptions_fill_the_swear_jar(scenario):
    text = (EXAMPLES / scenario / "MR_DESCRIPTION.md").read_text()
    assert swear_jar.scan_text("MR", text), f"{scenario}: expected swear-jar hits"
