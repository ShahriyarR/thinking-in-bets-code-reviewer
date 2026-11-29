"""Overfitting guard for autoresearch: the skill must teach *how to review*, not the answers.

The research agent may read dev-case results to find failure patterns. This test fails if
case-specific identifiers or bug descriptions leak into the skill files.
"""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL_FILES = sorted((ROOT / "skills" / "thinking-in-bets-review").glob("*.md"))

# Identifiers, ticket numbers and bug mechanisms that appear in the test cases.
DENY = [
    r"round_cents", r"half[- ]even", r"half[- ]up", r"\bVAT\b", r"payout",
    r"legacy_discount", r"LEGACY_DISCOUNTS", r"monthly_credit", r"acme",
    r"NEW_CHECKOUT", r"ttl_cache", r"can_access", r"reserveStock", r"\bk6\b",
    r"loyalty", r"coupon", r"cooling[- ]off", r"prorat", r"dunning",
    r"flash[- ]sale", r"lru_cache", r"169\.254", r"\bIMDS", r"SSRF", r"avatar",
    r"RFC ?8594", r"Sunset header", r"RenameField", r"AlterField", r"amount_cents",
    r"double[- ]charg", r"gateway", r"ORDER BY", r"ILIKE",
    r"\b(PROD|SEC|INC|FIN|TAX|SALES|SUPPORT|PERF|CHK)-\d+",
]


@pytest.mark.parametrize("path", SKILL_FILES, ids=lambda p: p.name)
def test_skill_files_contain_no_case_specific_terms(path):
    text = path.read_text()
    hits = [rx for rx in DENY if re.search(rx, text, re.I)]
    assert not hits, f"{path.name} mentions case-specific terms: {hits}"


@pytest.mark.parametrize("path", SKILL_FILES, ids=lambda p: p.name)
def test_skill_files_do_not_name_cases(path):
    text = path.read_text()
    for case in (ROOT / "cases").glob("*/case.json"):
        cid = json.loads(case.read_text())["id"]
        assert cid not in text, f"{path.name} names test case {cid}"
