"""Audit archived search decisions and simulate a public-feedback candidate tracker."""
import argparse
from collections import Counter
from functools import lru_cache
from itertools import product
import json
from pathlib import Path
import re
from statistics import mean


def load(path):
    return json.loads(path.read_text())


@lru_cache(maxsize=None)
def candidates_for(widths, total):
    return tuple(values for values in product(*(range(1, w + 1) for w in widths)) if sum(values) == total)


def matches(left, right):
    return sum(a == b for a, b in zip(left, right))


def rank_tuple(shelves, ingredients):
    return tuple(shelf.index(item) + 1 for shelf, item in zip(shelves, ingredients))


def confirmed_ranks(trial):
    text = trial["knowledge"].partition("Two choices are confirmed for the current order: ")[2]
    pairs = re.findall(r"shelf ([A-D])=([a-z_]+)", text)
    if text and len(pairs) != 2:
        raise ValueError("Could not parse the two declared ingredients")
    shelves = trial["public"]["shelves"]
    locks = {}
    for letter, item in pairs:
        index = ord(letter) - ord("A")
        locks[index] = shelves[index].index(item) + 1
    return locks


def possible(trial, order, locks):
    widths = tuple(map(len, trial["public"]["shelves"]))
    clue = trial["public"]["orders"][order]["sum"]
    return [p for p in candidates_for(widths, clue) if all(p[i] == rank for i, rank in locks.items())]


def audit(folder, prior=None):
    trial = load(folder / "trial.json")
    trace = load(folder / "trace.json")
    shelves = trial["public"]["shelves"]
    locks = confirmed_ranks(trial)
    truth = {id: rank_tuple(shelves, order["ingredients"]) for id, order in trial["orders"].items()}
    pending = {id: possible(trial, id, locks) for id in truth}
    if not all(solution in pending[id] for id, solution in truth.items()):
        raise ValueError(f"Public evidence conflicts with the trial solution in {folder}")
    initial = {id: len(rows) for id, rows in pending.items()}
    seen, counters, first_chance = set(), Counter(), {}
    examples = []
    first_anchor = None
    shown_prior = prior is not None and trial["retrieval"]["shown"]
    for step in trace["history"]:
        turn, action = step["turn"], step["action"]
        physical = step["outcome"] in ("tested", "delivered")
        forced = {id: rows[0] for id, rows in pending.items() if len(rows) == 1}
        if forced:
            counters["forced_turns"] += 1
            for id in forced:
                first_chance.setdefault(id, turn)
            if not physical:
                counters["forced_no_action"] += 1
            elif action["order"] not in forced:
                counters["forced_switched"] += 1
            elif tuple(action["ranks"]) != forced[action["order"]]:
                counters["forced_wrong"] += 1
            else:
                counters["forced_taken"] += 1
        if not physical:
            counters["no_physical_action"] += 1
            continue
        id, guess = action["order"], tuple(action["ranks"])
        candidates = pending[id]
        split = Counter(matches(row, guess) for row in candidates)
        hit = step["matches"]
        if hit != matches(guess, truth[id]) or hit not in split:
            raise ValueError(f"Inconsistent feedback at turn {turn} in {folder}")
        counters["tests"] += 1
        counters["nondiscriminating"] += len(split) == 1 and hit < len(guess)
        counters["informative_outside_candidates"] += guess not in candidates and len(split) > 1
        counters["duplicate"] += (id, guess) in seen
        seen.add((id, guess))
        if forced and (id not in forced or guess != forced[id]):
            examples.append({"turn": turn, "available": forced, "chosen_order": id, "guess": guess,
                             "note": action["note"], "feedback": hit})
        if prior is not None:
            if first_anchor is None:
                wrong = sum(g == p and p != t for g, p, t in zip(guess, prior, truth[id]))
                first_anchor = {"slots": matches(guess, prior), "wrong_slots": wrong, "guess": guess}
            if shown_prior:
                counters["archive_exact"] += guess == prior
                counters["archive_impossible_picks"] += sum(g == old and all(row[i] != g for row in candidates)
                                                           for i, (g, old) in enumerate(zip(guess, prior)))
        if step["outcome"] == "delivered":
            if hit != len(guess):
                raise ValueError(f"Wrong order credited in {folder}")
            del pending[id]
        else:
            pending[id] = [row for row in candidates if matches(row, guess) == hit]
    if sorted(set(truth) - set(pending)) != trace["done"]:
        raise ValueError(f"Replay does not match delivery record in {folder}")
    missed = {id: {"first_available_turn": first_chance[id], "ranks": truth[id]}
              for id in pending if id in first_chance}
    return {"seed": trial["seed"], "arm": trial["arm"], "folder": folder.name, "initial": initial,
            "delivered": len(trace["done"]), "counts": dict(counters), "missed_deliveries": missed,
            "retrieval": trial.get("retrieval"),
            "singletons_at_cutoff": [id for id, rows in pending.items() if len(rows) == 1],
            "forced_errors": examples, "first_anchor": first_anchor}


def choose(candidates, prior):
    def score(guess):
        split = Counter(matches(row, guess) for row in candidates)
        collisions = sum(n * n for hits, n in split.items() if hits != len(guess))
        return collisions, -(matches(guess, prior) if prior else 0), guess
    return min(candidates, key=score)


def simulate(initial, feedback, turns, prior=None):
    """The policy sees the initial set and a feedback function. Only feedback sees the answer."""
    candidates = initial
    steps = []
    for turn in range(1, turns + 1):
        guess = choose(candidates, prior)
        hit = feedback(guess)
        remaining = [row for row in candidates if matches(row, guess) == hit]
        if not remaining:
            raise ValueError("Invalid feedback or constraints")
        steps.append({"turn": turn, "guess": guess, "hits": hit, "candidates_left": len(remaining)})
        if hit == len(guess):
            break
        candidates = remaining
    return {"solved": steps[-1]["hits"] == len(steps[-1]["guess"]), "attempts": len(steps), "steps": steps}


def delivered_folders(root):
    return sorted(path.parent for path in root.glob("*/complete.json"))


def pool(rows):
    stats = {}
    for arm in sorted({row["arm"] for row in rows}):
        selected = [row for row in rows if row["arm"] == arm]
        counts = Counter()
        for row in selected:
            counts.update(row["counts"])
        anchors = [r["first_anchor"] for r in selected if r["first_anchor"] is not None]
        stats[arm] = {"trials": len(selected), "orders_delivered": sum(r["delivered"] for r in selected),
                      "trials_with_skipped_forced_delivery": sum(bool(r["missed_deliveries"]) for r in selected),
                      "skipped_forced_deliveries": sum(len(r["missed_deliveries"]) for r in selected),
                      "trials_with_singleton_at_cutoff": sum(bool(r["singletons_at_cutoff"]) for r in selected),
                      "counts": dict(counts),
                      "first_mean_prior_slots": mean(r["slots"] for r in anchors) if anchors else None,
                      "first_mean_wrong_prior_slots": mean(r["wrong_slots"] for r in anchors) if anchors else None}
    return stats


def summarize_simulations(rows):
    return {arm: {"n": len(cells), "solved": sum(row["solved"] for row in cells),
                  "attempts_total": sum(row["attempts"] for row in cells),
                  "mean_attempts": mean(row["attempts"] for row in cells)}
            for arm, cells in rows.items()}


def report(worked, relevance):
    bank = {row["id"]: row["ingredients"] for row in load(relevance / "bank.json")}
    worked_rows = [audit(folder) for folder in delivered_folders(worked / "students")]
    relevance_rows, simulated = [], []
    for folder in delivered_folders(relevance / "test"):
        trial = load(folder / "trial.json")
        shelves = trial["public"]["shelves"]
        archived = rank_tuple(shelves, bank[trial["retrieval"]["donor"]])
        relevance_rows.append(audit(folder, archived))
        if trial["arm"] not in ("solo", "confirmed"):
            continue
        solution = rank_tuple(shelves, trial["orders"]["o1"]["ingredients"])
        turns = trial["duration"] // trial["step"]

        def feedback(guess):
            return matches(solution, guess)

        initial = possible(trial, "o1", {})
        runs = {"feedback_only": simulate(initial, feedback, turns),
                "archive_tiebreak": simulate(initial, feedback, turns, prior=archived)}
        locks = confirmed_ranks(trial)
        confirmed_start = None
        if locks:
            restricted = possible(trial, "o1", locks)
            confirmed_start = len(restricted)
            runs["confirmed_locks"] = simulate(restricted, feedback, turns)
        simulated.append({"seed": trial["seed"], "subset": trial["arm"], "initial": len(initial),
                          "overlap": trial["retrieval"]["overlap"],
                          "confirmed_initial": confirmed_start, "runs": runs})

    all_recipes = [row for row in simulated if row["subset"] == "solo"]
    pair_subset = [row for row in simulated if row["subset"] == "confirmed"]
    summarize = {}
    disjoint = [row for row in all_recipes if not row["overlap"]]
    for name, rows in (("all_recipes", all_recipes), ("confirmed_subset", pair_subset),
                       ("zero_overlap_subset", disjoint)):
        arms = rows[0]["runs"]
        summarize[name] = summarize_simulations({arm: [r["runs"][arm] for r in rows] for arm in arms})
    return {"worked": {"arms": pool(worked_rows), "trials": worked_rows},
            "relevance": {"arms": pool(relevance_rows), "trials": relevance_rows},
            "simulation": {"summaries": summarize, "trials": simulated}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("worked", type=Path)
    parser.add_argument("relevance", type=Path)
    args = parser.parse_args()
    print(json.dumps(report(args.worked, args.relevance), indent=2, sort_keys=True))
