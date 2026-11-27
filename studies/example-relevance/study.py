"""Run recipe overlap and cosine-gated example retrieval in Minecraft."""
import argparse
from collections import Counter
from functools import partial
from importlib.util import module_from_spec, spec_from_file_location
from itertools import permutations, product
from pathlib import Path
import random
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "recipe-transfer"))
from analyze import contrast, need, read, verify_batch
from run import run_phase
from scenario import STUDENT, TICKETS, dump, write_pack

TUNE = tuple(range(9100, 9124))
TEST = tuple(range(9140, 9164))
CAL = tuple(range(9180, 9186))
PROBE = 9189
SHELVES = (
    ("carrot", "apple", "beetroot", "wheat", "potato", "beetroot_seeds"),
    ("kelp", "sweet_berries", "melon_slice", "cocoa_beans", "egg", "glow_berries"),
    ("sugar", "red_mushroom", "brown_mushroom", "honeycomb", "pumpkin_seeds", "vine"),
    ("dandelion", "poppy", "blue_orchid", "allium", "azure_bluet", "cornflower"),
)
TAXONOMY = ("region", "market", "season", "station", "festival", "supplier", "menu", "service")
ARMS = ("probe", "cal", "solo", "always", "gate", "confirmed", "unrelated")
STEP = 15
MAX_TOKENS = 2500


def make_bank(root):
    spec = spec_from_file_location("worked_study", ROOT / "worked-examples" / "study.py")
    worked = module_from_spec(spec)
    spec.loader.exec_module(worked)
    width = read(root / "difficulty.json")["width"]
    need(width == 6, "Donor bank was recorded in a different pantry")
    rows = worked.verify(root / "donors", "donors", width)
    astra = [(row, recipes) for row, recipes, _ in rows if row["arm"] == "astra"]
    bank = []
    for i, (row, recipes) in enumerate(astra):
        order = "o" + str(i % 4 + 1)
        source = read(root / "donors" / row["folder"] / "trial.json")
        recipe = recipes[order]
        bank.append({"id": f"bank{ i+1 }", "seed": row["seed"], "order": order, "turn": recipe["turn"],
                     "food": source["orders"][order]["food"], "ingredients": recipe["ingredients"],
                     "menu_tags": [f"{tag}-{i+11}" for tag in TAXONOMY]})
    return bank


def rich(phase, level, replicate):
    offset = int(phase == "test")
    quota = (0, 0, 1, 1, 2, 2, 3, 3)[level - 1]
    return (replicate + offset) % 3 < quota


def plans(bank):
    need(len(bank) == 8 and len({repr(row["ingredients"]) for row in bank}) == 8, "Invalid verified bank")
    groups = (("tune", TUNE), ("test", TEST), ("cal", CAL), ("probe", (PROBE,)))
    used = {tuple(row["ingredients"]) for row in bank}
    used_targets = {}
    for phase, seeds in groups:
        scored = [(level, repeat) for level, repeat in product(range(1, 9), range(3))]
        random.Random(77019 + seeds[0]).shuffle(scored)
        for i, seed in enumerate(seeds):
            rng = random.Random(seed * 631)
            level, repeat = scored[i]
            example = bank[(seed + repeat) % len(bank)]
            keep = set(rng.sample(range(4), 2)) if rich(phase, level, repeat) else set()
            while True:
                ingredients = tuple(
                    prior if j in keep else rng.choice([v for v in shelf if v != prior])
                    for j, (shelf, prior) in enumerate(zip(SHELVES, example["ingredients"])))
                if ingredients not in used:
                    break
            used.add(ingredients)
            actual_tags = set(rng.sample(example["menu_tags"], level))
            tags = [tag if tag in actual_tags else f"{category}-{seed}"
                    for category, tag in zip(TAXONOMY, example["menu_tags"])]
            while True:
                shelves = [rng.sample(s, len(s)) for s in SHELVES]
                rank_sum = sum(shelf.index(item) + 1 for shelf, item in zip(shelves, ingredients))
                if 12 <= rank_sum <= 16:
                    break
            used_targets[seed] = {"menu_tags": tags, "shelves": shelves, "sum": rank_sum,
                                  "ingredient_overlap": len(keep), "donor": example["id"],
                                  "food": example["food"], "ingredients": list(ingredients),
                                  "ticket": TICKETS[len(used_targets)]}
    return used_targets


def lookup(menu_tags, public_bank):
    # Binary feature vectors have unit weights and eight nonzero coordinates each.
    target = set(menu_tags)
    def cosine(entry):
        tags = set(entry["menu_tags"])
        return len(target & tags) / (len(target)*len(tags))**0.5
    nearest = min(public_bank, key=lambda entry: (-cosine(entry), entry["id"]))
    return nearest["id"], cosine(nearest)


def retrieve(target, bank):
    public = [{"id": row["id"], "menu_tags": row["menu_tags"]} for row in bank]
    return lookup(target["menu_tags"], public)


def full_design(phase, targets):
    if phase == "probe":
        return [(PROBE, "probe")]
    if phase == "cal":
        return [(s, "cal") for s in CAL]
    if phase == "tune":
        return [(s, arm) for s in TUNE for arm in (("solo","always") if s % 2 else ("always","solo"))]
    order = list(permutations(("solo","always","gate"))) * 4
    random.Random(90218).shuffle(order)
    plan = []
    for seed, seq in zip(TEST, order):
        plan.extend((seed, arm) for arm in seq)
        if targets[seed]["ingredient_overlap"] == 2:
            controls = ("confirmed", "unrelated")
            plan.extend((seed, arm) for arm in controls[::1 if seed % 2 else -1])
    return plan


def configuration(phase, turns, plan):
    return {"phase": phase, "turns": turns, "cases": [list(pair) for pair in plan]}


def fixture(seed, arm, lane, attempt, phase, material, *, bank, targets, turns):
    target = targets[seed]
    selected, similarity = retrieve(target, bank)
    if arm == "unrelated":
        # This diagnostic selects a known disjoint card. The cosine policy never uses this control.
        disjoint = [row for row in bank if all(a != b for a,b in zip(row["ingredients"], target["ingredients"]))]
        source = min(disjoint, key=lambda row: row["id"])
        selected, similarity = lookup(target["menu_tags"], [source])
    else:
        source = next(row for row in bank if row["id"] == selected)
    shared = [j for j, pair in enumerate(zip(source["ingredients"], target["ingredients"])) if pair[0] == pair[1]]
    if arm == "unrelated":
        need(not shared and similarity == 0, "Unrelated control shares features")
    else:
        need(selected == target["donor"] and len(shared) == target["ingredient_overlap"], "Invalid similarity scenario")
    threshold = material.get("cutoff")
    expose = arm in ("always", "confirmed", "unrelated") or arm == "gate" and threshold is not None and similarity >= threshold
    note = ""
    if expose:
        ingredients = ", ".join(f"shelf {letter}={item}" for letter,item in zip("ABCD",source["ingredients"]))
        note = "A previous kitchen verified this archived recipe: " + ingredients + ". The current order may differ."
        if arm == "confirmed":
            note += " Two choices are confirmed for the current order: " + ", ".join(
                f"shelf {'ABCD'[i]}={source['ingredients'][i]}" for i in shared) + "."
    x = 64 + lane*80
    return {"seed": seed, "arm": arm, "model": STUDENT, "player": f"V{seed}{ARMS.index(arm)}{attempt}",
            "slot": MAX_TOKENS, "decision_budget_ms": 11500, "knowledge": note, "scripted": phase == "probe",
            "step": 6 if phase=="probe" else STEP,
            "duration": 30 if phase=="probe" else STEP * turns, "stock_shelves": [list(s) for s in SHELVES],
            "public": {"shelves": target["shelves"], "menu_tags": target["menu_tags"],
                       "orders": {"o1": {"food": target["food"], "sum": target["sum"]}}},
            "orders": {"o1": {k: target[k] for k in ("food","ticket","ingredients")}},
            "positions": {"home":[x,65,0], "table":[x+1,65,-1], "outbox":[x-1,65,1]},
            "retrieval": {"donor": selected, "cosine": similarity, "overlap": len(shared), "shown": expose}}


def setup(bank, phase, turns):
    targets = plans(bank)
    plan = full_design(phase, targets)
    manifest = configuration(phase, turns, plan)
    make = partial(fixture, bank=bank, targets=targets, turns=turns)
    return targets, plan, manifest, make


def verify(root, bank, phase, turns, material=None):
    _, plan, manifest, make = setup(bank, phase, turns)
    rows = verify_batch(root, phase, material, plan=plan, manifest=manifest, fixture=make)
    data = []
    for row, _, _ in rows:
        folder = root / row["folder"]
        spec = read(folder / "trial.json")
        trace = read(folder / "trace.json")
        data.append({**row, **spec["retrieval"], "mean_api_seconds": mean(t["decision_ms"]/1000 for t in trace["history"])})
    return data


def choose_budget(root, bank):
    rows = verify(root, bank, "cal", 8)
    wins = sum(r["full"] for r in rows)
    return {"turns": 10 if wins <= 1 else 6 if wins >= 5 else 8, "calibration_wins": wins}


def portfolio(rows, seeds, threshold):
    index = {(r["seed"],r["arm"]):r for r in rows}
    picked = [index[s,"always"] if threshold is not None and index[s,"always"]["cosine"] >= threshold
              else index[s,"solo"] for s in seeds]
    return {"cutoff": threshold, "solved": sum(r["full"] for r in picked),
            "shown": sum(r["shown"] for r in picked),
            "mean_elapsed": round(mean(r["elapsed"] for r in picked), 3)}


def select(root, bank, turns):
    rows = verify(root,bank,"tune",turns)
    curve = [portfolio(rows,TUNE,n/8) for n in range(1,9)] + [portfolio(rows,TUNE,None)]
    best = min(curve,key=lambda r: (-r["solved"],r["shown"],r["mean_elapsed"]))
    return {"cutoff": best["cutoff"], "tuning_curve": curve}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sp = p.add_subparsers(dest="command",required=True)
    bank = sp.add_parser("bank")
    bank.add_argument("source",type=Path)
    bank.add_argument("output",type=Path)
    run = sp.add_parser("run")
    run.add_argument("root",type=Path)
    run.add_argument("bank",type=Path)
    run.add_argument("--phase",required=True,choices=("probe","cal","tune","test"))
    run.add_argument("--budget",type=Path)
    run.add_argument("--policy",type=Path)
    run.add_argument("--archive",type=Path,default=Path("/tmp/relevance-world"))
    run.add_argument("--key",type=Path,default=Path("/tmp/relevance-keys.json"))
    run.add_argument("--servers",type=int,default=3)
    run.add_argument("--lanes",type=int,default=6)
    for name in ("budget","select"):
        cmd = sp.add_parser(name)
        cmd.add_argument("root",type=Path)
        cmd.add_argument("bank",type=Path)
        cmd.add_argument("output",type=Path)
        if name=="select":
            cmd.add_argument("budget",type=Path)
    a = p.parse_args()
    if a.command=="bank":
        dump(a.output,make_bank(a.source))
        return
    bank = read(a.bank)
    if a.command in ("budget","select"):
        value = choose_budget(a.root,bank) if a.command=="budget" else select(a.root,bank,read(a.budget)["turns"])
        if a.output.exists():
            need(read(a.output)==value,"Frozen configuration differs")
        else:
            dump(a.output,value)
        print(value,flush=True)
        return
    if (a.phase in ("tune","test")) != bool(a.budget) or (a.phase=="test") != bool(a.policy):
        p.error("Tuning needs its calibrated budget and test needs both budget and frozen policy")
    turns = read(a.budget)["turns"] if a.budget else 8
    material = read(a.policy) if a.policy else {}
    targets, plan, manifest, make = setup(bank,a.phase,turns)
    def write(folder, plan):
        entries = {f"target_{s}":{k:targets[s][k] for k in ("food","ticket","ingredients")} for s,_ in plan}
        return write_pack(folder,entries)
    run_phase(a,plan,manifest,material,make,write)


if __name__ == "__main__":
    main()
