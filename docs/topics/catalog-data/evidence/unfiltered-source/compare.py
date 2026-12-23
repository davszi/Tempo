"""The app's catalog of 2026-12-08 ("today") against the one adopted on 2026-12-23 ("candidate").

The names in comparison.json are from before the owner's decision to adopt the candidate, built from the whole
opening list. Builds both in memory from the committed inputs, with no network request, checks the candidate against the
rules and writes comparison.json beside itself. Rows are matched by line ID and, because generated headings
are numbered afresh in every build, by family and position.

Run from the repository root:

    python docs/topics/catalog-data/evidence/unfiltered-source/compare.py [--check]
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import chess

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from backend import catalog_build as cb  # noqa: E402
from backend import catalog_rules as R  # noqa: E402

LAST_LIST_ID = 3865  # a row above it is a heading the build named and numbered itself


def run(source, masters, online, typical_at_3=None, owner_drops=True):
    """One build, with the cards and merges that build() keeps to itself."""
    seen = {}
    classify, trim, typical = cb.classify, cb.trim_and_merge, cb.typical
    dropped = R.OWNER_DROPPED_LINES

    def keep_classify(cards, m, o):
        seen["cards"] = cards
        seen["tm"], seen["to"] = classify(cards, m, o)
        return seen["tm"], seen["to"]

    def keep_trim(fam, lines, routes):
        seen["routes"] = routes
        return trim(fam, lines, routes)

    def fixed_typical(cards, key):
        return {**typical(cards, key), **({3: typical_at_3[key]} if typical_at_3 else {})}

    cb.classify, cb.trim_and_merge, cb.typical = keep_classify, keep_trim, fixed_typical
    if not owner_drops:
        R.OWNER_DROPPED_LINES = {}
    try:
        families, rows, stored, summary = cb.build(source, masters, online)
    finally:
        cb.classify, cb.trim_and_merge, cb.typical = classify, trim, typical
        R.OWNER_DROPPED_LINES = dropped
    for r in rows:
        r["key"] = (r["fam"], cb.replay(r["mv"])[0][-1])
    return dict(families={f["id"]: f for f in families}, rows={r["id"]: r for r in rows}, routes=stored, summary=summary,
                cards={c["id"]: c for c in seen["cards"]}, into={r["line"]["id"]: r["into"]["id"] for r in seen["routes"]},
                tm=seen["tm"], to=seen["to"])


def verify(b):
    """The checks of the candidate, replayed with python-chess rather than with the build's own functions."""
    problems, positions = [], defaultdict(list)
    for r in b["rows"].values():
        board = chess.Board()
        for uci in r["mv"]:
            move = chess.Move.from_uci(uci)
            if move not in board.legal_moves:
                problems.append(f"{r['id']}: {uci} is not legal")
                break
            board.push(move)
        if " ".join(board.fen().split()[:4]) != r["fen"]:
            problems.append(f"{r['id']}: the stored position is not the one its moves reach")
        off = 0 if b["families"][r["fam"]]["side"] == "white" else 1
        if r["learnable"]:
            if sum(i % 2 == off for i in range(len(r["mv"]))) < R.SHORT_OWN_MOVES:
                problems.append(f"{r['id']}: fewer than {R.SHORT_OWN_MOVES} own moves")
            if (len(r["mv"]) - 1) % 2 != off:
                problems.append(f"{r['id']}: ends on an opponent's move")
            positions[r["key"]].append(r["id"])
        chain, up = {r["id"]}, r["parent"]
        while up is not None:
            if up in chain or up not in b["rows"] or b["rows"][up]["fam"] != r["fam"]:
                problems.append(f"{r['id']}: parent {up} is missing, circular or of another family")
                break
            chain.add(up)
            up = b["rows"][up]["parent"]
    parents = Counter(r["parent"] for r in b["rows"].values())
    problems += [f"{r['id']}: heading without a line below" for r in b["rows"].values()
                 if not r["learnable"] and not parents[r["id"]]]
    problems += [f"route to missing row {r['line_id']}" for r in b["routes"] if r["line_id"] not in b["rows"]]
    same = sorted(sorted(ids) for ids in positions.values() if len(ids) > 1)
    not_3b = [ids for ids in same for i, x in enumerate(ids) for y in ids[i + 1:]
              if cb.case(b["rows"][x]["mv"], b["rows"][y]["mv"],
                         0 if b["families"][b["rows"][x]["fam"]]["side"] == "white" else 1) != "3b"]
    across = defaultdict(set)
    for fam, position in positions:
        across[position].add(fam)
    return dict(problems=problems, learnable_positions_shared_by_families=sum(len(f) > 1 for f in across.values()),
                learnable_lines_of_one_family_on_one_position=same, of_those_not_case_3b=not_3b)


def shape(b):
    side = {i: f["side"] for i, f in b["families"].items()}
    learnable = [r for r in b["rows"].values() if r["learnable"]]
    return dict(lines=len(b["rows"]), families=len(b["families"]), learnable=len(learnable),
                headings=len(b["rows"]) - len(learnable), routes=len(b["routes"]),
                learnable_by_side=dict(sorted(Counter(side[r["fam"]] for r in learnable).items())),
                families_by_side=dict(sorted(Counter(side.values()).items())),
                generated_headings=sum(i > LAST_LIST_ID for i in b["rows"]),
                extended=sum(r["own_added"] > 0 for r in learnable),
                extended_with_the_last_stored_move_changed=sum(r["changed"] for r in learnable), build=b["summary"])


def fate(b, line_id, leaf):
    """Where one source line ends, following merges to the last row."""
    if line_id in b["rows"]:
        return "learnable" if b["rows"][line_id]["learnable"] else "heading"
    if not leaf:
        return "starts a longer line, no branch there"
    card = b["cards"].get(line_id)
    if card and card["outcome"].startswith("drop"):
        return card["outcome"]
    end, seen = b["into"][line_id], {line_id}
    while end not in b["rows"] and end in b["into"] and end not in seen:
        seen.add(end)
        end = b["into"][end]
    where = "kept in the catalog" if end in b["rows"] else "dropped later"
    step = "after growth" if card else "at trim and merge"
    return f"merged {step}, into a line {where}"


def end_of_merge(b, line_id):
    seen = set()
    while line_id not in b["rows"] and line_id in b["into"] and line_id not in seen:
        seen.add(line_id)
        line_id = b["into"][line_id]
    return line_id


def owner_drop_effect(b, every, lines, names):
    """What the owner's list changes, against the same build without it (every), and the lines it rests on."""
    ids = set(R.OWNER_DROPPED_LINES)
    lost_move, played_later = [], []
    for i, r in every["rows"].items():
        if i in lines and r["learnable"] and r["changed"]:
            at = len(lines[i]["mv"]) - 1  # the opponent's last stored move
            (played_later if lines[i]["mv"][at] in r["mv"][at::2] else lost_move).append(i)
    places = lambda c: {(r["key"], r["id"] if r["id"] <= LAST_LIST_ID else None): r for r in c["rows"].values()}  # noqa: E731
    x, y = places(every), places(b)
    say = lambda r: dict(id=r["id"], name=r["name"], learnable=bool(r["learnable"]))  # noqa: E731
    above = lambda c, r: c["rows"][r["parent"]]["key"] if r["parent"] is not None else None  # noqa: E731
    return dict(
        lines=len(ids), list_matches_its_definition=sorted(ids) == sorted(lost_move),
        restored_lines_that_play_the_move_later=sorted(played_later),
        without_the_list=dict(lines=len(every["rows"]), families=len(every["families"]),
                              learnable=sum(r["learnable"] for r in every["rows"].values()), routes=len(every["routes"])),
        families_lost=sorted(names[i] for i in every["families"] if i not in b["families"]),
        other_rows_gone=[say(x[k]) for k in sorted(x.keys() - y.keys(), key=str) if x[k]["id"] not in ids],
        rows_added=[say(y[k]) for k in sorted(y.keys() - x.keys(), key=str)],
        rows_changed=[dict(say(y[k]), was=x[k]["name"], learnable_was=bool(x[k]["learnable"]),
                           parent_moved=above(every, x[k]) != above(b, y[k]))
                      for k in sorted(x.keys() & y.keys(), key=str)
                      if (x[k]["mv"], x[k]["name"], x[k]["learnable"], above(every, x[k]))
                      != (y[k]["mv"], y[k]["name"], y[k]["learnable"], above(b, y[k]))],
        lines_that_had_merged_into_a_dropped_one={
            i: dict(name=lines[i]["name"], into=every["into"][i], fate=fate(b, i, True))
            for i in sorted(every["into"]) if end_of_merge(every, i) in ids})


def main():
    masters = cb.Counts(cb.DATA / "masters.json", R.MASTERS_URL)
    online = cb.Counts(cb.DATA / "online.json", R.ONLINE_URL, token=True)
    # The count files also hold positions fetched on 2026-12-23. They fill empty counts on six headings of the
    # earlier catalog, which nothing below reads.
    a = run(cb.read_source(cb.FILTERED_SOURCE), masters, online)
    source = cb.source_from_list()
    b = run(source, masters, online)
    lines = {l["id"]: l for l in source[1]}
    names = {i: f["name"] for i, f in source[0].items()}
    known_families, known_lines = cb.read_source(cb.FILTERED_SOURCE)
    known = {l["id"] for l in known_lines}
    restored = [l for l in source[1] if l["id"] not in known]
    san = lambda mv: " ".join(cb.replay(mv)[2])  # noqa: E731
    row = lambda r: dict(id=r["id"], name=r["name"], family=names[r["fam"]], moves=san(r["mv"]))  # noqa: E731

    fates = {l["id"]: fate(b, l["id"], l["leaf"]) for l in restored}
    by_key = defaultdict(list)
    for r in b["rows"].values():
        by_key[r["key"]].append(r)
    parent_key = lambda c, r: c["rows"][r["parent"]]["key"] if r["parent"] is not None else None  # noqa: E731

    old = dict(learnable=Counter(), named_heading=Counter(), generated_heading=Counter())
    gone, lost, changed_moves, changed_name, generated_gone = [], [], [], [], []
    parent_id = parent_position = 0
    for r in a["rows"].values():
        kind = "learnable" if r["learnable"] else "named_heading" if r["id"] <= LAST_LIST_ID else "generated_heading"
        here = by_key.get(r["key"], [])
        if kind == "generated_heading":  # its ID means nothing in another build
            if not here:
                old[kind]["position is no longer a row"] += 1
                generated_gone.append(row(r))
            else:
                n = next((x for x in here if not x["learnable"]), here[0])
                old[kind]["position now a " + ("line of the list" if n["id"] <= LAST_LIST_ID else "generated heading")
                          + ("" if not n["learnable"] else ", learnable")] += 1
            continue
        n = b["rows"].get(r["id"])
        if n is None:
            to = end_of_merge(b, r["id"])
            reason = b["cards"][r["id"]]["outcome"] if r["id"] in b["cards"] else "merged at trim and merge" \
                if r["id"] in b["into"] else "no branch there any more"
            old[kind]["gone: " + ("its position is still a row" if here else "its position is no row")] += 1
            gone.append(dict(row(r), learnable=bool(r["learnable"]), reason=reason,
                             into=row(b["rows"][to]) if to in b["rows"] else None,
                             rows_on_its_position=sorted(x["id"] for x in here)))
            if r["learnable"]:
                lost.append(r["id"])
            continue
        if r["learnable"] and not n["learnable"]:
            lost.append(r["id"])
        differs = [k for k, d in (("learnable", r["learnable"] != n["learnable"]), ("moves", r["mv"] != n["mv"]),
                                  ("name", r["name"] != n["name"]), ("parent", parent_key(a, r) != parent_key(b, n))) if d]
        parent_id += r["parent"] != n["parent"]
        parent_position += "parent" in differs
        old[kind]["same" if not differs else "changed: " + ", ".join(differs)] += 1
        if "moves" in differs:
            changed_moves.append(dict(row(r), moves_now=san(n["mv"])))
        if "name" in differs:
            changed_name.append(r["id"])

    fixed = run(source, masters, online, dict(master_games=a["tm"][3], online_games=a["to"][3]))
    good = lambda c: {i for i, r in c["rows"].items() if r["learnable"]}  # noqa: E731
    drops = lambda c: {i for i, x in c["cards"].items() if x["outcome"].startswith("drop: short")  # noqa: E731
                       or x["outcome"] == "drop: joke name"}
    only = sorted(good(b) - good(fixed))
    dropped_when_fixed = drops(fixed) - drops(b)
    restored_lines = {l["id"]: l for l in restored}
    result = dict(
        today=shape(a), candidate=shape(b), candidate_checks=verify(b), today_checks=verify(a),
        restored=dict(lines=len(restored), fates=dict(sorted(Counter(fates.values()).items())),
                      learnable_by_side=dict(sorted(Counter(b["families"][lines[i]["fam"]]["side"] for i, f in fates.items()
                                                            if f == "learnable").items())),
                      learnable_by_stored_own_moves=dict(sorted(Counter(
                          b["cards"][i]["own"] - b["cards"][i]["own_added"] for i, f in fates.items()
                          if f == "learnable").items())),
                      learnable_in_known_families=sum(f == "learnable" and lines[i]["fam"] in known_families
                                                      for i, f in fates.items())),
        families=dict(
            new=sorted(names[i] for i in b["families"] if i not in known_families),
            returned=sorted(names[i] for i in b["families"] if i not in a["families"]
                            and i in known_families),
            vanished=sorted(names[i] for i in a["families"] if i not in b["families"]),
            in_the_list_without_a_learnable_line=sorted(n for i, n in names.items() if i not in b["families"])),
        existing=dict(rows={k: dict(sorted(v.items())) for k, v in old.items()},
                      learnable_lost=sorted(lost), gone=gone, moves_changed=changed_moves, name_changed=changed_name,
                      parent_id_changed=parent_id, parent_position_changed=parent_position,
                      generated_headings_gone=generated_gone,
                      generated_heading_ids_that_mean_another_position=sum(
                          i > LAST_LIST_ID and i in b["rows"] and b["rows"][i]["key"] != r["key"]
                          for i, r in a["rows"].items())),
        owner_drops=owner_drop_effect(b, run(source, masters, online, owner_drops=False), restored_lines, names),
        typical_at_3=dict(
            today=dict(masters=a["tm"][3], online=a["to"][3]),
            candidate=dict(masters=b["tm"][3], online=b["to"][3]),
            learnable_with_todays=len(good(fixed)), learnable_only_with_the_new=[row(b["rows"][i]) | dict(
                restored=i not in known,
                stored_own_moves=b["cards"][i]["own"] - b["cards"][i]["own_added"], master_games=b["cards"][i]["master_games"],
                online_games=b["cards"][i]["online_games"], fate_with_todays=fate(fixed, i, True)) for i in only],
            learnable_only_with_todays=sorted(good(fixed) - good(b)),
            pass_cr12_only_with_the_new={i: fate(b, i, True) for i in sorted(dropped_when_fixed)}),
        restored_lines={i: dict(name=lines[i]["name"], family=names[lines[i]["fam"]], stored=san(lines[i]["mv"]), fate=f,
                                **(dict(moves=san(b["rows"][i]["mv"]), master_games=b["cards"][i]["master_games"],
                                        online_games=b["cards"][i]["online_games"]) if f == "learnable" else {}),
                                **(dict(into=end_of_merge(b, i)) if f.startswith("merged") else {}))
                        for i, f in fates.items()})
    text = json.dumps(result, ensure_ascii=False, indent=1) + "\n"
    out = HERE / "comparison.json"
    if "--check" in sys.argv:
        sys.exit(0 if out.read_text(encoding="utf-8") == text else "comparison.json is not current")
    out.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
