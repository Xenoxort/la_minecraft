"""Plot live student outcomes and the physical attempts consumed per kitchen."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt

ARMS = ("solo", "tracker", "tracker_retrieval", "automatic")
LABELS = ("Luna alone", "Luna +\ntracker", "Luna + tracker\n+ retrieval", "Automatic\ntracker + retrieval")
COLORS = ("#667385", "#419488", "#08786f", "#b2653b")


def render(report, stem):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.4, 4.1), layout="constrained")
    summary = [report["groups"][arm] for arm in ARMS]
    deliveries = [g["solved"] for g in summary]
    times = [g["mean_elapsed"] for g in summary]
    ax.bar_label(ax.bar(range(4), deliveries, color=COLORS, width=.64), padding=4, fontsize=9)
    bx.bar_label(bx.bar(range(4), times, color=COLORS, width=.64),
                 labels=[f"{value:.1f} s" for value in times], padding=4, fontsize=9)
    count = summary[0]["n"]
    ax.set(ylim=(0, count + 2), yticks=range(0, count + 1, 6), ylabel=f"Verified deliveries out of {count}", title="Completion by six attempts")
    bx.set(ylim=(0, 98), ylabel="Mean seconds through finish or cutoff", title="Wall-clock time")
    for plot in (ax, bx):
        plot.set(xticks=range(4), xticklabels=LABELS)
        plot.spines[["right", "top"]].set_visible(False)
        plot.set_axisbelow(True)
        plot.yaxis.grid(alpha=.18)
    fig.suptitle("Recipe tracking and retrieval in live Minecraft kitchens", fontsize=15)
    for ext in ("pdf", "png"):
        fig.savefig(stem.with_suffix("." + ext), dpi=180, facecolor="white")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render(json.loads(args.report.read_text()), args.output)
