import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "thinking-in-bets-review" / "scripts" / "swear_jar.py"
EXAMPLE = ROOT / "cases" / "payment-retry"

sys.path.insert(0, str(SCRIPT.parent))
import swear_jar  # noqa: E402

DIFF = """\
diff --git a/app.py b/app.py
--- a/app.py
+++ b/app.py
@@ -10,4 +10,5 @@ def f():
     keep = 1
-    # this should be fine
+    # this will never fail
+    x = 2
     other = 3
+    # obviously correct
"""


def test_added_lines_track_new_line_numbers():
    lines = list(swear_jar.added_lines(DIFF))
    assert lines == [
        ("app.py", 11, "    # this will never fail"),
        ("app.py", 12, "    x = 2"),
        ("app.py", 14, "    # obviously correct"),
    ]


def test_removed_lines_are_not_scanned():
    phrases = [h.phrase.lower() for h in swear_jar.scan_diff(DIFF)]
    assert "should be fine" not in phrases
    assert "never" in phrases
    assert "obviously" in phrases


def test_deleted_file_is_skipped():
    diff = "--- a/old.py\n+++ /dev/null\n@@ -1 +0,0 @@\n-always\n"
    assert swear_jar.scan_diff(diff) == []


def test_text_categories():
    hits = swear_jar.scan_text("MR.md", "No behavior change. Tested locally. Guaranteed.")
    cats = {h.category for h in hits}
    assert cats == {"unverified-claim", "resulting", "overconfidence"}


import pytest  # noqa: E402


@pytest.mark.parametrize("text,phrase", [
    ("This is a zero-downtime migration.", "zero-downtime"),
    ("Tested on my local database.", "tested on my local"),
    ("Benchmark on my laptop", "on my laptop"),
    ("Prices rarely change, so caching is safe.", "is safe"),
    ("3.1x faster", "3.1x faster"),
    ("Nobody uses v1 anymore", "nobody"),
    ("round_cents is only used for invoice display", "only used for"),
    ("so this has no other effect", "no other effect"),
    ("Dead code.", "dead code"),
])
def test_claims_found_by_scenarios(text, phrase):
    phrases = [h.phrase.lower() for h in swear_jar.scan_text("x", text)]
    assert phrase in phrases


def test_rollout_percentage_is_not_overconfidence():
    assert swear_jar.scan_text("x", "at 100% of traffic since September") == []
    assert swear_jar.scan_text("x", "this is 100% safe")


def test_word_boundaries_avoid_false_positives():
    assert swear_jar.scan_text("x", "nevertheless the alwaysOnTop flag") == []


def test_cli_on_example_flags_key_claims():
    out = subprocess.run(
        [sys.executable, str(SCRIPT), str(EXAMPLE / "change.diff"),
         "--text", str(EXAMPLE / "MR_DESCRIPTION.md"), "--json"],
        capture_output=True, text=True, check=True,
    )
    hits = json.loads(out.stdout)
    phrases = {h["phrase"].lower() for h in hits}
    assert {"safe change", "tested locally", "obviously", "went great", "never", "always"} <= phrases
    code_hits = [h for h in hits if h["source"] == "billing/charge.py"]
    assert code_hits and all(h["line"] == 14 for h in code_hits)


def test_cli_empty_jar_message():
    out = subprocess.run(
        [sys.executable, str(SCRIPT), "-"], input="", capture_output=True, text=True, check=True,
    )
    assert "Swear jar is empty" in out.stdout
