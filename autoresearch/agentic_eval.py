#!/usr/bin/env python3
"""Agentic comparison: plain reviewer vs. skill, each exploring a real (noisy) repo itself.

Unlike evaluate.py, reviewers get no curated context. Each run copies cases/_agentic_base plus
the case's agentic_repo/ overlay (the repo with the MR applied) into a fresh temp directory.
The reviewer gets the MR description and diff, plus read-only tools (Read, Grep, Glob), and must
find the evidence itself. Every tool call is logged.

Usage:
  python3 autoresearch/agentic_eval.py --reviewer plain --runs 3 --out autoresearch/runs/agentic-plain
  python3 autoresearch/agentic_eval.py --reviewer skill --runs 3 --out autoresearch/runs/agentic-skill
"""
import argparse
import concurrent.futures as cf
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import evaluate  # noqa: E402  (reuses judge, schema, scoring, swear jar)

BASE = ROOT / "cases" / "_agentic_base"
CASES = ["side-effect-rounding", "removal-legacy-discounts", "agentic-event-timestamp-format"]
# Files that hold the planted evidence. Opening one is a proxy for "found it".
EVIDENCE = {
    "side-effect-rounding": ["shop/payouts.py", "billing/vat.py"],
    "removal-legacy-discounts": ["jobs/monthly_invoices.py", "shop/settings/tenants/acme_enterprise.py"],
    "agentic-event-timestamp-format": ["analytics/ingest/order_events.py", "webhooks/order_webhooks.py", "docs/partners/webhooks.md"],
}
TOOLS = "Read,Grep,Glob"


def build_repo(case_id: str) -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="tib-agentic-"))
    shutil.copytree(BASE, tmp, dirs_exist_ok=True)
    shutil.copytree(ROOT / "cases" / case_id / "agentic_repo", tmp, dirs_exist_ok=True)
    return tmp


def user_prompt(case_dir: Path, with_jar: bool) -> str:
    desc = (case_dir / "MR_DESCRIPTION.md").read_text()
    diff = (case_dir / "change.diff").read_text()
    parts = ["The repository is checked out in the current directory with this merge request already applied. "
             "Use your read-only tools to explore it as needed.",
             "## MR description\n" + desc, "## Diff\n```diff\n" + diff + "```"]
    if with_jar:
        jar = evaluate.swear_jar.format_hits(evaluate.swear_jar.scan_text("MR_DESCRIPTION.md", desc)
                                             + evaluate.swear_jar.scan_diff(diff))
        parts.append("## swear_jar.py output (already run for you)\n```\n" + jar + "\n```")
    return "\n\n".join(parts)


def run_reviewer(case_id: str, reviewer: str, model: str):
    case_dir = ROOT / "cases" / case_id
    repo = build_repo(case_id)
    if reviewer == "plain":
        system = evaluate.PLAIN_SYSTEM + " You have read-only tools (Read, Grep, Glob) to explore the repository in the current directory."
    else:
        system = (HERE / "prompts" / "reviewer_system_agentic.md").read_text().replace("{SKILL}", evaluate.skill_bundle())
    cmd = ["claude", "-p", "--model", model, "--tools", TOOLS, "--allowedTools", TOOLS, "--disable-slash-commands",
           "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence", "--max-turns", "40",
           "--output-format", "stream-json", "--verbose", "--system-prompt", system]
    try:
        p = subprocess.run(cmd, input=user_prompt(case_dir, reviewer == "skill"), capture_output=True, text=True,
                           timeout=1200, cwd=repo)
    finally:
        pass
    calls, result, cost = [], None, 0.0
    for line in p.stdout.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "assistant":
            for c in e["message"]["content"]:
                if c.get("type") == "tool_use":
                    calls.append({"tool": c["name"], "input": c["input"]})
        elif e.get("type") == "result":
            result, cost = e.get("result"), float(e.get("total_cost_usd") or 0)
    shutil.rmtree(repo, ignore_errors=True)
    if not result:
        raise RuntimeError(f"no result: {p.stderr[-400:]}")
    return result, calls, cost, str(repo)


def tool_stats(calls, repo: str, case_id: str) -> dict:
    import os
    roots = {repo, os.path.realpath(repo), "/private" + repo if repo.startswith("/var/") else repo}

    def inside(path: str) -> bool:
        return any(path == r or path.startswith(r + "/") for r in roots)

    def rel(path: str) -> str:
        for r in roots:
            if path.startswith(r + "/"):
                return path[len(r) + 1:]
        return path
    reads = [rel(c["input"].get("file_path", "")) for c in calls if c["tool"] == "Read"]
    greps = [c["input"].get("pattern", "") for c in calls if c["tool"] == "Grep"]
    escaped = [c for c in calls
               if any(str(v).startswith("/") and not inside(str(v)) for k, v in c["input"].items() if k in ("file_path", "path"))]
    ev = EVIDENCE[case_id]
    return {"calls": len(calls), "reads": len(reads), "greps": len(greps), "grep_patterns": greps[:12],
            "files_read": reads, "evidence_opened": [f for f in ev if f in reads],
            "escaped_repo": len(escaped)}


def judge(case_id: str, review: str, model: str):
    case_dir = ROOT / "cases" / case_id
    case = json.loads((case_dir / "case.json").read_text())
    overlay = case_dir / "agentic_repo"
    evidence = "\n".join(f"### {f.relative_to(overlay)}\n```\n{f.read_text()}```"
                         for f in sorted(overlay.rglob("*")) if f.is_file())
    prompt = (f"## Rubric\n```json\n{json.dumps(case, indent=2)}\n```\n\n# Merge request\n## Description\n"
              f"{(case_dir / 'MR_DESCRIPTION.md').read_text()}\n## Diff\n```diff\n{(case_dir / 'change.diff').read_text()}```\n"
              f"## Repository files relevant to the rubric (ground truth; the reviewer had to find these itself)\n{evidence}\n\n"
              f"# Review to grade\n{review}")
    out, cost = evaluate.claude(prompt, (HERE / "prompts" / "judge.md").read_text(), model, evaluate.JUDGE_SCHEMA)
    return out, cost, case


def one(case_id: str, reviewer: str, i: int, args) -> dict:
    d = Path(args.out) / f"{case_id}-{i}"
    d.mkdir(parents=True, exist_ok=True)
    review, calls, cost, repo = run_reviewer(case_id, reviewer, args.reviewer_model)
    (d / "review.md").write_text(review)
    stats = tool_stats(calls, repo, case_id)
    (d / "tools.json").write_text(json.dumps({"stats": stats, "calls": calls}, indent=2))
    j, jcost, case = judge(case_id, review, args.judge_model)
    (d / "judge.json").write_text(json.dumps(j, indent=2))
    s = evaluate.score_case(case, review, j)
    row = {"case": case_id, "run": i, "decision": s["decision"], "recall": s["recall"], "verdicts": s["verdicts"],
           "must_not": s["must_not"], "false_alarms": s["false_alarms"], "cost_usd": round(cost + jcost, 3), **stats}
    (d / "score.json").write_text(json.dumps(row, indent=2))
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reviewer", choices=["plain", "skill"], required=True)
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--cases", default=",".join(CASES))
    ap.add_argument("--out", required=True)
    ap.add_argument("--reviewer-model", default="sonnet")
    ap.add_argument("--judge-model", default="opus")
    ap.add_argument("--jobs", type=int, default=5)
    args = ap.parse_args()
    jobs = [(c, i) for c in args.cases.split(",") for i in range(1, args.runs + 1)]
    rows = []
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        futs = {ex.submit(one, c, args.reviewer, i, args): (c, i) for c, i in jobs}
        for f in cf.as_completed(futs):
            c, i = futs[f]
            try:
                r = f.result()
            except Exception as e:  # noqa: BLE001
                r = {"case": c, "run": i, "crash": str(e)[:300]}
            rows.append(r)
            print(json.dumps({k: r.get(k) for k in ("case", "run", "decision", "recall", "verdicts", "calls", "greps",
                                                    "evidence_opened", "escaped_repo", "cost_usd", "crash")}), flush=True)
    Path(args.out, "summary.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
