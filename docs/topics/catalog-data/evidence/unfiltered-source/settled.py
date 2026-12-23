"""What the rebuild settles for the whole opening list while online counts are missing.

The unfiltered source (backend.catalog_build --from-list) needs online-games counts that
backend/catalog_data/online.json lacks and that the Lichess explorer gives only with a personal token.
This script runs the build's own steps and stops each line where the first missing count decides. It
invents no count: a typical online count with a missing member raises when it is used.

Run from the repository root (reads only tracked files, no network); it writes settled.json beside itself:

    python docs/topics/catalog-data/evidence/unfiltered-source/settled.py [--check]
"""
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from backend import catalog_build as cb  # noqa: E402
from backend import catalog_rules as R  # noqa: E402


class Missing(Exception):
    """The next step needs a count that no file holds."""


class Unknown:
    """A typical count with a missing member."""
    def __mul__(self, _other):
        raise Missing("typical online count")
    __rmul__ = __mul__


class Known(cb.Counts):
    def get(self, moves):
        key = ",".join(moves)
        if key not in self.data:
            raise Missing(f"{self.path.stem}:{key}")
        return self.data[key]


def merged_cards(families, lines):
    by_family, routes, cards = defaultdict(list), [], []
    for l in lines:
        by_family[l["fam"]].append(l)
    for fid in sorted(families):
        cards += cb.trim_and_merge(families[fid], by_family[fid], routes)
    return cards, routes


def typical_known(cards):
    groups = defaultdict(list)
    for c in cards:
        groups[min(c["own"], R.TYPICAL_POOL_FROM)].append(c["online_games"])
    return {b: Unknown() if None in v else statistics.median(v) for b, v in sorted(groups.items())}


# A line's outcome in the build and the state this script gives it.
OUTCOME = {"keep": "kept", "extend": "extended", "drop": "drop"}


def restored_headings(families, lines, old, masters, online, today):
    """Build with today's learnable lines and the restored lines that only start longer ones: no count is
    missing then, and the difference is what restored names do to the headings of today's tree."""
    read = cb.read_source
    cb.read_source = lambda _path: (families, [l for l in lines if l["id"] in old or not l["leaf"]])
    try:
        _, rows, _, _ = cb.build(None, masters, online)
    finally:
        cb.read_source = read
    learnable = lambda rs: {(l["id"], " ".join(l["mv"])) for l in rs if l["learnable"]}  # noqa: E731
    heads = [l for l in rows if not l["learnable"]]
    generated = lambda rs: sum(1 for l in rs if not l["learnable"] and l["id"] > max(old))  # noqa: E731
    return dict(same_learnable_lines=learnable(rows) == learnable(today), headings=len(heads),
                generated_headings_today=generated(today), generated_headings=generated(rows),
                headings_named_by_a_restored_line=sum(l["id"] <= max(old) and l["id"] not in old for l in heads))


def main():
    masters = Known(cb.DATA / "masters_unfiltered.json", R.MASTERS_URL)
    online = Known(cb.DATA / "online.json", R.ONLINE_URL)
    old_families, old_lines = cb.read_source(cb.SOURCE)
    families, lines = cb.source_from_list()
    old = {l["id"] for l in old_lines}
    old_cards, _ = merged_cards(old_families, old_lines)
    old_masters, old_online = cb.classify(old_cards, masters, online)
    old_outcome = {c["id"]: c["outcome"] for c in old_cards}
    _, today, _, _ = cb.build(cb.SOURCE, masters, online)
    today_rows, today = today, {l["id"]: l for l in today if l["learnable"]}

    cards, routes = merged_cards(families, lines)
    for c in cards:
        c["master_games"] = masters.get(c["raw"])["n"]
        c["online_games"] = online.data.get(",".join(c["raw"]), {}).get("n")
    tm, to = cb.typical(cards, "master_games"), typical_known(cards)

    result, missing = {}, {",".join(c["raw"]) for c in cards if c["online_games"] is None}
    first_step = set()
    for c in cards:
        off = 0 if families[c["fam"]]["side"] == "white" else 1
        b = min(c["own"], R.TYPICAL_POOL_FROM)
        share = R.JOKE_SHARE if cb.name_parts(c["name"]) & R.JOKE_NAMES else R.PLAYED_SHARE
        if c["master_games"] >= share * tm[b]:
            played = True
        elif isinstance(to[b], Unknown):
            played = None
        else:
            played = c["online_games"] >= share * to[b]
        row = dict(name=c["name"], restored=c["id"] not in old, own_moves=c["own"],
                   master_games=c["master_games"], online_games=c["online_games"])
        if c["own"] >= R.SHORT_OWN_MOVES:
            row["state"] = "kept" if played else "dropped"
        elif played is False:
            row["state"] = "dropped"
        elif played is None:
            row["state"] = "open: played enough or not"
            if c["online_games"] is not None:
                row["played_when_typical_online_is_at_most"] = c["online_games"] / share
        else:
            grown = dict(c, raw=list(c["raw"]))
            try:
                cb.extend(grown, families[c["fam"]]["side"], masters, online, tm, to)
            except Missing as e:
                assert not str(e).startswith("masters"), f"a master count is missing: {e}"
                row["state"] = "played enough, may not reach 5 own moves"
                row["stops_at"] = str(e)
                if str(e).startswith("online:"):  # the moves grown so far are the key of the missing count
                    so_far = str(e).split(":", 1)[1].split(",")
                    first_step.add(",".join(so_far))
                    row["own_moves_so_far"] = cb.own_count(len(so_far), off)
                    if row["own_moves_so_far"] >= R.SHORT_OWN_MOVES:
                        row["state"] = "extended, end open"
            else:
                row["state"] = "extended" if grown["own"] >= R.SHORT_OWN_MOVES else "dropped: cannot reach the floor"
                c["mv"] = cb.normal(grown["raw"])
                c["keys"] = cb.replay(c["mv"])[0]
                row["moves"], row["final_own_moves"] = " ".join(c["mv"]), grown["own"]
        result[c["id"]] = row

    # Where a grown restored line meets a line that players can learn today (CR14, then CR5 to CR7).
    for c in cards:
        row = result[c["id"]]
        if not (row["restored"] and row["state"] == "extended"):
            continue
        off = 0 if families[c["fam"]]["side"] == "white" else 1
        end, at = c["keys"][-1], {k: i for i, k in enumerate(c["keys"])}
        row["ends_on_learnable_today"], row["covers_learnable_today"] = [], []
        for t in today.values():
            if t["fam"] != c["fam"]:
                continue
            keys = cb.replay(t["mv"])[0]
            if end in keys[1:]:
                row["ends_on_learnable_today"].append(t["id"])
            elif keys[-1] in at:
                i = at[keys[-1]]
                if c["mv"][:i] == t["mv"] or cb.case(t["mv"], c["mv"][:i], off) != "3b":
                    row["covers_learnable_today"].append(t["id"])

    by_id = {l["id"]: l for l in lines}
    restored = [l for l in lines if l["id"] not in old]
    merged = {r["line"]["id"]: r["into"]["id"] for r in routes}
    state = lambda flag: dict(sorted(Counter(r["state"] for r in result.values() if r["restored"] == flag).items()))  # noqa: E731
    known_open = sorted(i for i, r in result.items() if not r["restored"]
                        and r["state"] not in ("kept", "dropped", "extended", "dropped: cannot reach the floor"))
    settled_extended = [i for i, r in result.items() if r["restored"] and r["state"].startswith("extended")]
    summary = dict(
        source=dict(lines=len(lines), families=len(families), restored_lines=len(restored),
                    new_families=sorted(f["name"] for i, f in families.items() if i not in old_families),
                    without_a_longer_line=sum(l["leaf"] for l in lines),
                    restored_that_start_a_longer_line=sum(not l["leaf"] for l in restored)),
        after_trim_and_merge=len(cards),
        restored_merged_by_trim_and_merge=sum(i not in old for i in merged),
        restored_merged_into_a_known_line=sum(i not in old and j in old for i, j in merged.items()),
        known_lines_merged_that_were_not_before=sorted({c["id"] for c in old_cards} & set(merged)),
        restored_cards_by_own_moves=dict(sorted(Counter(r["own_moves"] for r in result.values() if r["restored"]).items())),
        typical_master_games=dict(before=dict(sorted(old_masters.items())), now=dict(sorted(tm.items()))),
        typical_online_games=dict(before=dict(sorted(old_online.items())),
                                  now={b: None if isinstance(v, Unknown) else v for b, v in to.items()}),
        restored_lines=state(True), known_lines=state(False),
        known_lines_open=known_open,
        settled_known_lines_with_another_cr12_outcome=sorted(
            i for i, r in result.items() if not r["restored"] and i not in known_open
            and OUTCOME[old_outcome[i].split(":")[0]] != r["state"].split(":")[0].replace("dropped", "drop")
            and not (old_outcome[i] == "extend" and r["state"] == "dropped: cannot reach the floor")),
        grown_restored_ending_on_a_learnable_line=sum(bool(r.get("ends_on_learnable_today")) for r in result.values()),
        learnable_lines_a_grown_restored_line_covers=sorted(
            {i for r in result.values() if not r.get("ends_on_learnable_today")
             for i in r.get("covers_learnable_today", [])}),
        new_families_with_an_extended_line=sorted(
            {families[by_id[i]["fam"]]["name"] for i in settled_extended if by_id[i]["fam"] not in old_families}),
        families_dropped_today_with_an_extended_line=sorted(
            {families[by_id[i]["fam"]]["name"] for i in settled_extended
             if by_id[i]["fam"] in old_families and by_id[i]["fam"] not in {t["fam"] for t in today.values()}}),
        restored_extended_by_side=dict(sorted(Counter(families[by_id[i]["fam"]]["side"]
                                                      for i in settled_extended).items())),
        restored_cards_by_side=dict(sorted(Counter(families[by_id[i]["fam"]]["side"]
                                                   for i, r in result.items() if r["restored"]).items())),
        todays_tree_with_restored_headings=restored_headings(families, lines, old, masters, online, today_rows),
        online_positions_missing=dict(to_decide_cr12=len(missing), further_first_growth_steps=len(first_step - missing)))
    text = json.dumps(dict(summary=summary, lines={i: result[i] for i in sorted(result) if result[i]["restored"]
                                                   or i in known_open},
                           merged_restored={i: dict(name=by_id[i]["name"], into=merged[i], into_name=by_id[merged[i]]["name"])
                                            for i in sorted(merged) if i not in old},
                           online_positions_missing=sorted(missing | first_step)),
                      ensure_ascii=False, indent=1) + "\n"
    out = HERE / "settled.json"
    if "--check" in sys.argv:
        sys.exit(0 if out.read_text(encoding="utf-8") == text else "settled.json is not current")
    out.write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
