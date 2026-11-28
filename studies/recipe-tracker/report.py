"""Independently reconstruct what the tracker knew and compare the live arms."""
import argparse
from collections import Counter
from functools import partial
import json
from pathlib import Path
from statistics import mean, median

from run_study import ARMS, design, fixture, manifest, relevance
from analyze import contrast, need, read, verify_batch
from diagnose import choose, matches, possible


def audit_step(trial, row, remaining):
    settings = trial.get("controller")
    if settings is None:
        need("assistance" not in row, "Unassisted trial received the tracker")
        return None
    candidates = sorted(remaining["o1"])
    ranks = choose(candidates, settings["reference"])
    fixed = [rank if all(candidate[i] == rank for candidate in candidates) else None
             for i, rank in enumerate(candidates[0])]
    board = {"count":len(candidates), "fixed":fixed, "recommended":list(ranks),
             "viable":[list(p) for p in candidates] if len(candidates) <= 12 else None}
    assistance = row["assistance"]
    need(assistance["board"] == board, "Candidate tracker saw more than the public log")
    proposed = assistance["proposed"]
    status = row["decision"]["status"]
    recommended = {"order":"o1", "ranks":list(ranks), "note":""}
    if settings["mode"] == "automatic" or len(candidates) == 1:
        policy = "automatic" if settings["mode"] == "automatic" else "forced"
        need(status == "tracker_" + policy and proposed is None and row["decision"]["reserved"] == 0,
             "Automatic craft used a model decision")
        action = recommended
    else:
        can_split = proposed and proposed["order"] == "o1" and len({
            matches(p, proposed["ranks"]) for p in candidates}) > 1
        policy = "replacement" if status == "completed" and not can_split else "model"
        action = recommended if policy == "replacement" else proposed
    need(row["action"] == action and assistance["policy"] == policy, "Tracker executed the wrong action")
    return "Candidate tracker (from current clues and feedback): " + json.dumps(board, separators=(",",":"))


def summarize(root, bank, phase):
    data = verify_batch(root, phase, plan=design(phase), manifest=manifest(phase),
                        fixture=partial(fixture, bank=bank, targets=relevance.plans(bank)), audit_step=audit_step)
    rows = []
    for row, _, _ in data:
        folder = root / row["folder"]
        trial = read(folder / "trial.json")
        trace = read(folder / "trace.json")
        events = (folder / "agents.log").read_text().splitlines()
        bench = [json.loads(line) for line in events if line.startswith('{"event":"bench_ready"')]
        need(len(bench) == 1 and bench[0]["player"] == trial["player"]
             and bench[0]["ms"] < trace["start"], "Trial clock started before the bench was verified")
        support = Counter(step["assistance"]["policy"] for step in trace["history"] if "assistance" in step)
        usage = row["usage"]
        first_changed = None
        if trial.get("controller", {}).get("reference") is not None:
            first = trace["history"][0]["assistance"]["board"]["recommended"]
            first_changed = tuple(first) != choose(possible(trial, "o1", {}), None)
        rows.append({**row, "support":dict(support), "retrieval":trial["retrieval"],
                     "retrieval_changed_first_recommendation":first_changed,
                     "tokens":usage.get("input",0)+usage.get("output",0),
                     "median_decision_seconds":median(step["decision_ms"]/1000 for step in trace["history"])})
    groups = {}
    for arm in ARMS:
        members = [row for row in rows if row["arm"] == arm]
        statuses = Counter()
        support = Counter()
        for row in members:
            statuses.update(row["statuses"])
            support.update(row["support"])
        groups[arm] = {
            "n":len(members), "solved":sum(row["full"] for row in members),
            "mean_elapsed":mean(row["elapsed"] for row in members),
            "mean_tests":mean(row["tests"] for row in members),
            "total_tests":sum(row["tests"] for row in members), "tokens":sum(row["tokens"] for row in members),
            "statuses":dict(statuses), "support":dict(support),
            "retrieval_changed_first_recommendation":sum(row["retrieval_changed_first_recommendation"] is True
                                                         for row in members),
        }
    pairs = {}
    if phase == "study":
        indexed = {(r["seed"],r["arm"]):r for r in rows}
        for treatment, control in (("tracker","solo"), ("tracker_retrieval","tracker"),
                                   ("tracker_retrieval","solo"), ("automatic","tracker_retrieval")):
            pairs[treatment+"_minus_"+control] = {field:contrast([
                round(indexed[s,treatment][field]-indexed[s,control][field],3) for s in relevance.TEST])
                for field in ("count","elapsed","tests","tokens")}
    return {"groups":groups, "contrasts":pairs, "trials":rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("bank",type=Path)
    parser.add_argument("--phase",choices=("probe","study"),default="study")
    args = parser.parse_args()
    print(json.dumps(summarize(args.root, read(args.bank), args.phase),indent=2,sort_keys=True))
