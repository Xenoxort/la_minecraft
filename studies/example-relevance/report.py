"""Reconstruct the cutoff and summarize paired Minecraft outcomes."""
import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import mean, median

from study import TEST, TUNE, choose_budget, portfolio, select, verify
from analyze import contrast, need, read


def scores(rows):
    totals = Counter()
    status = Counter()
    for row in rows:
        totals.update(row["usage"])
        status.update(row["statuses"])
    successful = [row["elapsed"] for row in rows if row["full"]]
    return {"n":len(rows), "solved":len(successful), "shown":sum(r["shown"] for r in rows),
            "elapsed_mean":mean(r["elapsed"] for r in rows), "successful_median":median(successful) if successful else None,
            "successful_range":[min(successful),max(successful)] if successful else None,
            "attempts":sum(r["tests"] for r in rows), "usage":dict(totals), "statuses":dict(status),
            "mean_api_seconds":mean(r["mean_api_seconds"] for r in rows)}


def ranks(values):
    ordered = sorted(values)
    return [mean(i+1 for i,item in enumerate(ordered) if item==value) for value in values]


def rho(left, right):
    if len(set(left)) < 2 or len(set(right)) < 2:
        return None
    x, y = ranks(left), ranks(right)
    mx, my = mean(x), mean(y)
    return (sum((a-mx)*(b-my) for a,b in zip(x,y))
            / (sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y))**0.5)


def summary(root):
    bank = read(root/"bank.json")
    budget = choose_budget(root/"cal",bank)
    need(budget == read(root/"budget.json"), "Attempt budget differs from calibration")
    turns = budget["turns"]
    policy = select(root/"tune",bank,turns)
    need(policy == read(root/"policy.json"), "Held-out policy differs from frozen tuning optimum")
    tuning = verify(root/"tune",bank,"tune",turns)
    hold = verify(root/"test",bank,"test",turns,policy)

    def pairs(rows,seeds):
        idx={(r["seed"],r["arm"]):r for r in rows}
        return [{"seed":s, "score":idx[s,"always"]["cosine"], "overlap":idx[s,"always"]["overlap"],
                 "donor":idx[s,"always"]["donor"], "usefulness":idx[s,"always"]["count"]-idx[s,"solo"]["count"],
                 "seconds_saved":round(idx[s,"solo"]["elapsed"]-idx[s,"always"]["elapsed"],3),
                 "arms":{a:r for (seed,a),r in idx.items() if seed==s}}
                for s in seeds]

    test_pairs=pairs(hold,TEST)
    tune_pairs=pairs(tuning,TUNE)
    estimates={}
    for label,a,b,subset in (
        ("always_minus_solo","always","solo",test_pairs),
        ("gate_minus_solo","gate","solo",test_pairs),
        ("gate_minus_always","gate","always",test_pairs),
        ("near_always_minus_solo","always","solo",[p for p in test_pairs if p["overlap"]==2]),
        ("unrelated_always_minus_solo","always","solo",[p for p in test_pairs if p["overlap"]==0]),
        ("confirmed_minus_solo","confirmed","solo",[p for p in test_pairs if p["overlap"]==2]),
        ("confirmed_minus_always","confirmed","always",[p for p in test_pairs if p["overlap"]==2]),
        ("near_always_minus_unrelated","always","unrelated",[p for p in test_pairs if p["overlap"]==2]),
        ("same_target_unrelated_minus_solo","unrelated","solo",[p for p in test_pairs if p["overlap"]==2]),
        ("confirmed_minus_unrelated","confirmed","unrelated",[p for p in test_pairs if p["overlap"]==2]),
    ):
        estimates[label]={field:contrast([round(p["arms"][a][field]-p["arms"][b][field],3) for p in subset])
                          for field in ("count","elapsed")}
    groups=[{"score":score,"overlap2":sum(r["overlap"]==2 for r in test_pairs if r["score"]==score),
             "delivery_change":mean(r["usefulness"] for r in test_pairs if r["score"]==score),
             "seconds_saved":mean(r["seconds_saved"] for r in test_pairs if r["score"]==score)}
            for score in sorted({r["score"] for r in test_pairs})]
    correlations={name:{field:rho([p["score"] for p in data],[p[field] for p in data])
                        for field in ("overlap","usefulness","seconds_saved")}
                  for name,data in (("tuning",tune_pairs),("heldout",test_pairs))}
    leave_one_out = Counter()
    for dropped in TUNE:
        seeds = [seed for seed in TUNE if seed != dropped]
        curve = [portfolio(tuning, seeds, row["cutoff"]) for row in policy["tuning_curve"]]
        winner = min(curve, key=lambda row: (-row["solved"], row["shown"], row["mean_elapsed"]))
        leave_one_out[str(winner["cutoff"])] += 1
    return {"budget":budget,"policy":policy,"leave_one_out_cutoffs":dict(leave_one_out),
            "metrics":{a:scores([r for r in hold if r["arm"]==a])
                                                       for a in ("solo","always","gate","confirmed","unrelated")},
            "contrasts":estimates,"by_score":groups,"correlations":correlations,
            "heldout_policy_replay":portfolio(hold,TEST,policy["cutoff"]),
            "tuning":tune_pairs,"heldout":test_pairs}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    args=parser.parse_args()
    print(json.dumps(summary(args.root),indent=2,sort_keys=True))
