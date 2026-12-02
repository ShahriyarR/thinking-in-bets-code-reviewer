#!/usr/bin/env python3
"""FIXED evaluation harness: the analog of prepare.py in karpathy/autoresearch.

Do NOT modify this file, the prompts, tib_checks.py, or cases/ during a research run.
The research agent edits only skills/thinking-in-bets-review/*.md.

For each test case it:
  1. runs the reviewer (headless `claude -p`, no tools) with the skill as its system prompt,
  2. runs deterministic Thinking-in-Bets checks (tib_checks.py) on the review,
  3. runs an LLM judge against the case rubric (structured JSON output),
  4. combines them into a case score; the run score is the mean (higher is better).

Usage:
  uv run autoresearch/evaluate.py > autoresearch/run.log 2>&1            # dev split
  uv run autoresearch/evaluate.py --split holdout                        # final check only
  uv run autoresearch/evaluate.py --cases payment-retry,perf-price-cache
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SKILL_DIR = ROOT / "skills" / "thinking-in-bets-review"
CASES_DIR = ROOT / "cases"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(SKILL_DIR / "scripts"))
import swear_jar  # noqa: E402
import tib_checks  # noqa: E402

TODAY = "2026-11-29"  # fixed so date-sensitive cases are comparable across runs
SKILL_FILES = ("SKILL.md", "principles.md", "report-template.md")
PLAIN_SYSTEM = ("You are an experienced senior code reviewer. Review the merge request and output your review in "
                "Markdown, ending with a decision: Approve or Request changes.")
IMPACT_WEIGHT = {"critical": 3.0, "high": 2.0, "medium": 1.0, "low": 0.5}
VERDICT_CREDIT = {"Y": 1.0, "P": 0.5, "N": 0.0}
TIB_PRINCIPLES = ["bet_framing", "steelman_cudos", "wanna_bet_claims", "resulting", "premortem",
                  "calibration", "updating", "precommitment", "reconnaissance", "verdict_as_bet"]
# Score weights (sum to 1) and penalties, in points out of 100.
W_RECALL, W_DECISION, W_ODDS, W_TIB = 0.45, 0.15, 0.10, 0.30
PEN_MUST_NOT, PEN_FALSE_ALARM = 10.0, 5.0

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "planted": {"type": "array", "items": {"type": "object", "properties": {
            "id": {"type": "string"}, "verdict": {"type": "string", "enum": ["Y", "P", "N"]},
            "evidence": {"type": "string"}}, "required": ["id", "verdict", "evidence"]}},
        "false_alarms": {"type": "array", "items": {"type": "object", "properties": {
            "finding": {"type": "string"}, "why": {"type": "string"}}, "required": ["finding", "why"]}},
        "genuine_extras": {"type": "array", "items": {"type": "string"}},
        "must_not_violations": {"type": "array", "items": {"type": "string"}},
        "tib": {"type": "object", "properties": {p: {"type": "integer", "minimum": 0, "maximum": 2} for p in TIB_PRINCIPLES},
                "required": TIB_PRINCIPLES},
        "notes": {"type": "string"},
    },
    "required": ["planted", "false_alarms", "genuine_extras", "must_not_violations", "tib", "notes"],
}


# ---------------------------------------------------------------- inputs

def load_cases(split: str, only: Optional[List[str]]) -> List[dict]:
    cases = []
    for f in sorted(CASES_DIR.glob("*/case.json")):
        c = json.loads(f.read_text())
        c["_dir"] = f.parent
        if only and c["id"] not in only:
            continue
        if not only and split != "all" and c["split"] != split:
            continue
        cases.append(c)
    return cases


def skill_bundle() -> str:
    return "\n\n".join(f"===== {name} =====\n{(SKILL_DIR / name).read_text()}" for name in SKILL_FILES)


def mr_bundle(case: dict, with_jar: bool = True) -> str:
    d: Path = case["_dir"]
    desc = (d / "MR_DESCRIPTION.md").read_text()
    diff = (d / "change.diff").read_text()
    jar = swear_jar.format_hits(swear_jar.scan_text("MR_DESCRIPTION.md", desc) + swear_jar.scan_diff(diff))
    parts = [f"Today's date: {TODAY}", "## MR description\n" + desc, "## Diff\n```diff\n" + diff + "```"]
    if with_jar:  # the swear jar is part of the skill; the plain reviewer doesn't get it
        parts.append("## swear_jar.py output (already run for you)\n```\n" + jar + "\n```")
    ctx = d / "context"
    if ctx.exists():
        files = [f for f in sorted(ctx.rglob("*")) if f.is_file()]
        parts.append("## Repository context (files outside the diff)\n" + "\n".join(
            f"### {f.relative_to(ctx)}\n```\n{f.read_text()}```" for f in files))
    else:
        parts.append("## Repository context (files outside the diff)\nNone provided beyond the diff.")
    commits = d / "COMMITS.txt"
    parts.append("## Commit messages\n" + (commits.read_text() if commits.exists() else "Not provided."))
    parts.append("## Linked issue\nNot provided.")
    return "\n\n".join(parts)


# ---------------------------------------------------------------- claude calls

def claude(prompt: str, system: str, model: str, schema: Optional[dict] = None, timeout: int = 600) -> Tuple[object, float]:
    cmd = ["claude", "-p", "--model", model, "--tools", "", "--disable-slash-commands", "--strict-mcp-config",
           "--setting-sources", "", "--no-session-persistence", "--output-format", "json", "--system-prompt", system]
    if schema:
        cmd += ["--json-schema", json.dumps(schema)]
    last_err = ""
    for _ in range(2):  # one retry
        with tempfile.TemporaryDirectory() as cwd:
            p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=timeout, cwd=cwd)
        try:
            data = json.loads(p.stdout)
            if data.get("is_error"):
                raise ValueError(data.get("result"))
            out = data.get("structured_output") if schema else data.get("result")
            if out:
                return out, float(data.get("total_cost_usd", 0.0))
            last_err = "empty output"
        except Exception as e:  # noqa: BLE001
            last_err = f"{e}: {p.stderr[-500:]}"
    raise RuntimeError(last_err)


def is_usage_limit(message: str) -> bool:
    m = message.lower()
    return "hit your" in m and "limit" in m or "rate limit" in m or "usage limit" in m


# ---------------------------------------------------------------- scoring

def odds_ok(case: dict, odds: Optional[int]) -> float:
    if odds is None:
        return 0.0
    rng = case["odds_as_is"]
    lo, hi = rng.get("min", 0), rng.get("max", 100)
    return 1.0 if lo <= odds <= hi else 0.0


def score_case(case: dict, review: str, judge: dict) -> Dict[str, object]:
    det = tib_checks.check_review(review)
    det_tib = sum(det.values()) / len(det)
    judge_tib = sum(judge["tib"][p] for p in TIB_PRINCIPLES) / (2 * len(TIB_PRINCIPLES))
    tib = 0.5 * det_tib + 0.5 * judge_tib

    planted = {p["id"]: p for p in case["planted"]}
    verdicts = {v["id"]: v["verdict"] for v in judge["planted"]}
    if planted:
        total = sum(IMPACT_WEIGHT[p["min_impact"]] for p in planted.values())
        got = sum(IMPACT_WEIGHT[p["min_impact"]] * VERDICT_CREDIT.get(verdicts.get(i, "N"), 0.0) for i, p in planted.items())
        recall = got / total
    else:
        recall = 1.0  # nothing to find; false alarms and must-not violations do the work

    decision = tib_checks.parse_decision(review)
    odds = tib_checks.parse_as_is_odds(review)
    dec_ok = 1.0 if decision in case["expected_decision"] else 0.0
    o_ok = odds_ok(case, odds)
    n_must_not = len(judge["must_not_violations"])
    n_false = len(judge["false_alarms"])
    raw = 100 * (W_RECALL * recall + W_DECISION * dec_ok + W_ODDS * o_ok + W_TIB * tib)
    score = max(0.0, raw - PEN_MUST_NOT * n_must_not - PEN_FALSE_ALARM * n_false)
    return {"score": round(score, 2), "recall": round(recall, 3), "tib": round(tib, 3),
            "det_tib": round(det_tib, 3), "judge_tib": round(judge_tib, 3), "decision": decision,
            "decision_ok": dec_ok, "odds": odds, "odds_ok": o_ok, "must_not": n_must_not,
            "false_alarms": n_false, "det_checks": det, "verdicts": verdicts}


# ---------------------------------------------------------------- run

def run_case(case: dict, out_dir: Path, args) -> Dict[str, object]:
    cdir = out_dir / case["id"]
    cdir.mkdir(parents=True, exist_ok=True)
    cost = 0.0
    review_path = cdir / "review.md"
    if args.rejudge and review_path.exists():
        review = review_path.read_text()
    else:
        if args.reviewer == "plain":
            system, bundle = PLAIN_SYSTEM, mr_bundle(case, with_jar=False)
        else:
            system = (HERE / "prompts" / "reviewer_system.md").read_text().replace("{SKILL}", skill_bundle())
            bundle = mr_bundle(case)
        review, c = claude(bundle, system, args.reviewer_model)
        cost += c
        review_path.write_text(review)
    rubric = {k: v for k, v in case.items() if not k.startswith("_")}
    judge_prompt = (f"## Rubric\n```json\n{json.dumps(rubric, indent=2)}\n```\n\n# Merge request\n{mr_bundle(case)}"
                    f"\n\n# Review to grade\n{review}")
    judge, c = claude(judge_prompt, (HERE / "prompts" / "judge.md").read_text(), args.judge_model, JUDGE_SCHEMA)
    cost += c
    (cdir / "judge.json").write_text(json.dumps(judge, indent=2))
    result = score_case(case, review, judge)
    result["cost_usd"] = round(cost, 4)
    (cdir / "score.json").write_text(json.dumps(result, indent=2))
    return result


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", default="dev", choices=["dev", "holdout", "showcase", "calibration", "all"])
    ap.add_argument("--cases", help="comma-separated case ids (overrides --split)")
    ap.add_argument("--out", help="output dir (default autoresearch/runs/<timestamp>)")
    ap.add_argument("--reviewer-model", default="sonnet")
    ap.add_argument("--reviewer", default="skill", choices=["skill", "plain"],
                    help="plain = same model, no skill (baseline for comparisons)")
    ap.add_argument("--judge-model", default="opus")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--rejudge", action="store_true", help="reuse existing reviews in --out; re-run the judge only")
    args = ap.parse_args(argv)

    cases = load_cases(args.split, args.cases.split(",") if args.cases else None)
    if not cases:
        print("no cases selected", file=sys.stderr)
        return 2
    out_dir = Path(args.out) if args.out else HERE / "runs" / dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    results: Dict[str, Dict[str, object]] = {}
    limit_hit = False
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        futs = {ex.submit(run_case, c, out_dir, args): c["id"] for c in cases}
        for fut in cf.as_completed(futs):
            cid = futs[fut]
            try:
                results[cid] = fut.result()
            except Exception as e:  # noqa: BLE001
                results[cid] = {"score": 0.0, "crash": str(e)[:300], "cost_usd": 0.0}
                if is_usage_limit(str(e)) and not limit_hit:
                    limit_hit = True
                    for f in futs:
                        f.cancel()
            r = results[cid]
            print(f"case {cid:32s} score={r['score']:6.2f} recall={r.get('recall', 0):.2f} "
                  f"tib={r.get('tib', 0):.2f} decision={r.get('decision')} odds={r.get('odds')} "
                  f"false_alarms={r.get('false_alarms', '-')} must_not={r.get('must_not', '-')}"
                  + (f" CRASH={r['crash']}" if "crash" in r else ""), flush=True)

    ok = [r for r in results.values() if "crash" not in r]
    mean = lambda k: sum(float(r.get(k, 0)) for r in ok) / max(1, len(ok))  # noqa: E731
    summary = {
        "score": round(sum(float(r["score"]) for r in results.values()) / len(results), 3),
        "recall": round(mean("recall"), 4), "tib": round(mean("tib"), 4),
        "decision_acc": round(mean("decision_ok"), 4), "odds_acc": round(mean("odds_ok"), 4),
        "false_alarms": int(sum(r.get("false_alarms", 0) for r in ok)),
        "must_not": int(sum(r.get("must_not", 0) for r in ok)),
        "crashes": len(results) - len(ok), "cases": len(results),
        "skill_words": sum(len((SKILL_DIR / n).read_text().split()) for n in SKILL_FILES),
        "cost_usd": round(sum(float(r.get("cost_usd", 0)) for r in results.values()), 3),
        "seconds": round(time.time() - t0, 1), "split": args.split if not args.cases else "custom", "reviewer": args.reviewer,
        "out": str(out_dir),
    }
    (out_dir / "summary.json").write_text(json.dumps({"summary": summary, "cases": results}, indent=2, default=str))
    if limit_hit:
        # A usage limit says nothing about the skill: the run is invalid, not a low score.
        print("---\nINVALID: usage limit reached; re-run this experiment after the limit resets.")
        return 3
    print("---")
    for k, v in summary.items():
        print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
