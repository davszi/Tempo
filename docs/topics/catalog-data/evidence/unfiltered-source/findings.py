"""Count the short and redundant lines of a catalog source, before the rules (read-only, no network).

Usage, from the repository root:
    python docs/topics/catalog-data/evidence/unfiltered-source/findings.py
Writes findings.json next to this script: the counts of ../rebuild-analysis/findings.py and the move-order
cases of ../rebuild-analysis/transpositions.py on the whole opening list, which the app's catalog is built from.
It first repeats them on the list of 2026-12-08 and stops if they differ from that analysis.
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median_low

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from backend import catalog_build as cb  # noqa: E402
from backend import catalog_rules as rules  # noqa: E402

ORDER = ("1", "2", "3a", "3b")


def lcp(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def count(families, lines):
    by_fam = defaultdict(list)
    routes = defaultdict(lambda: defaultdict(set))  # position -> route to it -> families that contain it
    for l in lines:
        l["off"] = 0 if families[l["fam"]]["side"] == "white" else 1
        l["own"] = cb.own_count(len(l["mv"]), l["off"])
        by_fam[l["fam"]].append(l)
        for i in range(1, len(l["mv"]) + 1):
            routes[l["keys"][i]][tuple(l["mv"][:i])].add(l["fam"])
    leaves = [l for l in lines if l["leaf"]]
    opponent = [l for l in leaves if (len(l["mv"]) - 1) % 2 != l["off"]]
    no_new = 0
    for ls in by_fam.values():
        ordered = sorted(ls, key=lambda l: l["mv"])  # the closest other line is a neighbour in move order
        for k, l in enumerate(ordered):
            if l["leaf"]:
                split = max((lcp(l["mv"], o["mv"]) for o in ordered[max(k - 1, 0):k] + ordered[k + 1:k + 2]), default=0)
                no_new += not any(i % 2 == l["off"] for i in range(split, len(l["mv"])))
    transposed, cases, leaf_cases, same_family = [], Counter(), Counter(), 0
    for l in lines:
        mine = tuple(l["mv"])
        others = {r: f for r, f in routes[l["keys"][-1]].items() if r != mine}
        if others:
            transposed.append(l)
            worst = max((cb.case(l["mv"], list(r), l["off"]) for r in others), key=ORDER.index)  # as transpositions.py
            cases[worst] += 1
            leaf_cases[worst] += l["leaf"]
            same_family += any(l["fam"] in f for f in others.values())
    stage = Counter()
    for fid, ls in by_fam.items():  # the merge step of the import tool, by what makes a line merge
        off = ls[0]["off"]
        items = []
        for l in ls:
            if l["leaf"]:
                t = len(l["mv"]) - ((len(l["mv"]) - 1) % 2 != off)
                if t:
                    items.append(dict(mv=l["mv"][:t], keys=l["keys"]))
                else:
                    stage["no own move at all"] += 1
        kept, merged = cb.covers(items, off)
        stage["kept"] += len(kept)
        for it, _end, _cover in merged:
            n = len(it["mv"])
            found = {"same" if o["mv"][:i] == it["mv"] else cb.case(it["mv"], o["mv"][:i], off)
                     for o in kept for i in range(1, len(o["mv"]) + 1) if o["keys"][i] == it["keys"][n]}
            stage["same moves" if "same" in found else "case " + min(found, key=ORDER.index)] += 1
    return dict(
        lines=len(lines), families=len(families), leaves=len(leaves),
        leaves_by_own_moves=dict(sorted(Counter(l["own"] for l in leaves).items())),
        median_leaf_own_moves=median_low(sorted(l["own"] for l in leaves)),
        leaves_ending_on_opponent=len(opponent),
        leaves_ending_on_opponent_by_side=dict(sorted(Counter(families[l["fam"]]["side"] for l in opponent).items())),
        leaves_with_no_new_own_move=no_new, short_leaves=sum(l["own"] <= 4 for l in leaves),
        lines_with_transposed_end=len(transposed), leaves_with_transposed_end=sum(l["leaf"] for l in transposed),
        transposed_by_case=dict(sorted(cases.items())),
        transposed_leaves_by_case=dict(sorted(leaf_cases.items())), transposed_in_own_family=same_family,
        trim_and_merge=dict(sorted(stage.items())))


def growth(families, lines, dropped=()):
    """Lines that CR13 grew, those that had lost their last move to CR4, and those that grew with another one."""
    masters = cb.Counts(cb.DATA / "masters.json", rules.MASTERS_URL)
    online = cb.Counts(cb.DATA / "online.json", rules.ONLINE_URL)
    cards, by_fam = [], defaultdict(list)
    for l in lines:
        by_fam[l["fam"]].append(l)
    for fid in sorted(families):
        cards += cb.trim_and_merge(families[fid], by_fam[fid], [])
    tm, to = cb.classify(cards, masters, online)
    grown = [c for c in cards if c["outcome"] == "extend"]
    trimmed = {c["id"]: len(c["raw"]) for c in grown}
    for c in grown:
        cb.extend(c, families[c["fam"]]["side"], masters, online, tm, to)
    grown = [c for c in grown if c["own"] >= rules.SHORT_OWN_MOVES and c["id"] not in dropped]
    lost = [c for c in grown if len(c["src"]) > trimmed[c["id"]]]
    changed = [c for c in lost if cb.normal(c["raw"])[trimmed[c["id"]]] != c["src"][trimmed[c["id"]]]]
    return dict(lines=len(grown), lost_last_move=len(lost), grew_with_another=len(changed))


def main():
    old = count(*cb.read_source(cb.FILTERED_SOURCE))
    old["grown"] = growth(*cb.read_source(cb.FILTERED_SOURCE))
    if old["grown"] != dict(lines=238, lost_last_move=99, grew_with_another=57):  # the rebuild record, section 3.6
        sys.exit(f"grown lines differ from the rebuild record: {old['grown']}")
    routes = json.loads((HERE.parent / "rebuild-analysis" / "transpositions.json").read_text(encoding="utf-8"))["all_routes"]
    if (old["transposed_by_case"], old["transposed_leaves_by_case"]) != (routes["lines_by_case"], routes["learnable_lines_by_case"]):
        sys.exit("the move-order cases differ from the rebuild analysis")
    was = json.loads((HERE.parent / "rebuild-analysis" / "findings.json").read_text(encoding="utf-8"))
    for key in was.keys() & old.keys():
        mine = json.loads(json.dumps(old[key]))
        if mine != was[key] and key != "lines":
            sys.exit(f"{key}: {mine} here, {was[key]} in the rebuild analysis")
    now = count(*cb.source_from_list())
    now["grown"] = growth(*cb.source_from_list(), rules.OWNER_DROPPED_LINES)
    text = json.dumps(dict(whole_list=now, list_of_2026_12_08=old), ensure_ascii=False, indent=1)
    (HERE / "findings.json").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
