"""Plot threshold tuning and the held-out effect of revealing a recipe card."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt


def figure(report, stem):
    policy = report["policy"]
    curve = policy["tuning_curve"]
    labels = [f'{row["cutoff"]:g}' if row["cutoff"] is not None else "Never" for row in curve]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.8, 4.25), layout="constrained")
    chosen = next(i for i, row in enumerate(curve) if row["cutoff"] == policy["cutoff"])
    counts = [row["solved"] for row in curve]
    bars = ax.bar(range(len(curve)), counts, color=["#08796d" if i == chosen else "#7d8998"
                                                    for i in range(len(curve))], width=.72)
    ax.bar_label(bars, padding=3, fontsize=8)
    ax.set(xticks=range(len(curve)), xticklabels=labels, ylim=(0, 26), ylabel="Tuning deliveries (out of 24)",
           title="Cutoff selection", xlabel="Minimum cosine to show a card")
    ax.tick_params(axis="x", labelrotation=35)
    data = report["by_score"]
    x = [r["score"] for r in data]
    changes = [r["delivery_change"] for r in data]
    bx.bar(x, changes, width=.09, color=["#08796d" if n >= 0 else "#a1502e" for n in changes])
    if policy["cutoff"] is not None:
        bx.axvline(policy["cutoff"], linestyle="--", color="#293545", linewidth=1.2)
    bx.axhline(0, color="#293545", linewidth=.8)
    bx.set(xticks=x, xticklabels=[f"{v:g}" for v in x], ylim=(-1.05, 1.05),
           xlabel="Menu-label cosine", ylabel="Held-out delivery change per trial",
           title="Showing the card vs. from scratch")
    bx.tick_params(axis="x", labelrotation=35)
    for plot in (ax, bx):
        plot.spines[["top", "right"]].set_visible(False)
        plot.set_axisbelow(True)
        plot.yaxis.grid(alpha=.2)
    fig.suptitle("Recipe relevance and similarity gating in Hell’s Kitchen", fontsize=15)
    for ext in ("pdf", "png"):
        fig.savefig(stem.with_suffix("." + ext), dpi=180, facecolor="white")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results",type=Path)
    parser.add_argument("stem",type=Path)
    args=parser.parse_args()
    figure(json.loads(args.results.read_text()), args.stem)
