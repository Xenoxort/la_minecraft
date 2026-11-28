"""Run the live candidate tracker comparison on the archived held-out kitchens."""
import argparse
from functools import partial
from importlib.util import module_from_spec, spec_from_file_location
from itertools import permutations
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "recipe-transfer"))
sys.path.insert(0, str(ROOT / "example-relevance"))
from analyze import need, read
from diagnose import rank_tuple
from run import run_phase

spec = spec_from_file_location("relevance", ROOT / "example-relevance" / "study.py")
relevance = module_from_spec(spec)
spec.loader.exec_module(relevance)

ARMS = ("solo", "tracker", "tracker_retrieval", "automatic")
STARTER = relevance.CAL[0]
TURNS = 6


def design(phase):
    if phase == "probe":
        return [(STARTER, arm) for arm in ARMS]
    if phase != "study":
        raise ValueError(f"Unknown phase {phase}")
    orders = list(permutations(ARMS))
    random.Random(31957).shuffle(orders)
    return [(seed, arm) for seed, group in zip(relevance.TEST, orders) for arm in group]


def manifest(phase):
    return {"phase": phase, "turns": TURNS, "cases": [list(cell) for cell in design(phase)]}


def fixture(seed, arm, lane, attempt, phase, material, *, bank, targets):
    description = relevance.fixture(seed, "solo", lane, attempt, "test", {}, bank=bank, targets=targets, turns=TURNS)
    description["require_bench_ready"] = True
    description["arm"] = arm
    description["player"] = f"U{seed}{ARMS.index(arm)}{attempt}"
    if arm == "solo":
        return description
    retrieved_id, score = relevance.lookup(description["public"]["menu_tags"],
                                           [{"id": item["id"], "menu_tags": item["menu_tags"]} for item in bank])
    archived = next(entry for entry in bank if entry["id"] == retrieved_id)
    reference = rank_tuple(description["public"]["shelves"], archived["ingredients"]) if arm != "tracker" else None
    description["controller"] = {"mode": "automatic" if arm == "automatic" else "guided",
                                 "reference": list(reference) if reference is not None else None}
    need(score == description["retrieval"]["cosine"], "The public retrieval score drifted")
    return description


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("bank", type=Path)
    parser.add_argument("--phase", default="study", choices=("probe", "study"))
    parser.add_argument("--archive", type=Path, default=Path("/tmp/tracker-world"))
    parser.add_argument("--key", type=Path, default=Path("/tmp/tracker-keys.json"))
    parser.add_argument("--servers", type=int, default=3)
    parser.add_argument("--lanes", type=int, default=6)
    args = parser.parse_args()
    bank = read(args.bank)
    all_targets = relevance.plans(bank)

    def write_recipes(folder, cells):
        entries = {f"target_{seed}": {key: all_targets[seed][key] for key in ("ticket", "food", "ingredients")}
                   for seed, _ in cells}
        return relevance.write_pack(folder, entries)

    run_phase(args, design(args.phase), manifest(args.phase), {},
              partial(fixture, bank=bank, targets=all_targets), write_recipes)


if __name__ == "__main__":
    main()
