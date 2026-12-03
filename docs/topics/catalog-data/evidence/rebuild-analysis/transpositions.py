"""Split the catalog's transposed lines by whose moves differ (read-only).

A transposed line is one whose end position another line reaches by a
different move order: the 228 lines of findings.json. Each pair of a line and
one other route to its end position is put in one case, from the line's
family side (the player) and the other side (the opponent):

    case 1: the player's moves are the same, in the same order; the opponent's differ
    case 2: the opponent's moves are the same, in the same order; the player's differ
    case 3: both differ, split by the first ply where the routes part:
        3a: the player's move parts them, so the player reaches the other
            route only by choosing it
        3b: the opponent's move parts them, so the opponent can lead the
            player onto it, and the player's own moves on it differ

The two subsequences cannot both be the same, because the routes differ. In
case 1 the routes always part on an opponent's move, in case 2 on a player's
move. Seen from the other side, 1 and 2 swap, and 3a and 3b swap.

Usage, from the repository root:
    python docs/topics/catalog-data/evidence/rebuild-analysis/transpositions.py backend/tempo_demo.sqlite
Writes transpositions.json next to this script.
"""
import json
import os
import sqlite3
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from board import replay  # noqa: E402

db = sqlite3.connect(f'file:{sys.argv[1]}?mode=ro', uri=True)
fams = {f: (n, s) for f, n, s in db.execute('SELECT family_id, name, family_side FROM opening_families')}
L = {}
for lid, fid, par, name, mv in db.execute('SELECT line_id, family_id, parent_line_id, name, moves_uci FROM opening_lines'):
    L[lid] = dict(id=lid, fam=fid, name=name, mv=mv.split())
has_child = {par for (par,) in db.execute('SELECT parent_line_id FROM opening_lines WHERE parent_line_id IS NOT NULL')}
for l in L.values():
    l['leaf'] = l['id'] not in has_child
    l['off'] = 0 if fams[l['fam']][1] == 'white' else 1
    l['san'], l['keys'] = replay(l['mv'])

# Every route (a line's first i moves) to every position, with the families whose lines contain it.
routes = defaultdict(dict)
for l in L.values():
    for i in range(1, len(l['mv']) + 1):
        routes[l['keys'][i]].setdefault(tuple(l['mv'][:i]), set()).add(l['fam'])


ORDER = {'1': 0, '2': 1, '3a': 2, '3b': 3}


def case(mine, other, off):
    """Case of the pair from the side that plays plies off, off+2, ..."""
    if mine[off::2] == other[off::2]:
        return '1'
    if mine[1 - off::2] == other[1 - off::2]:
        return '2'
    first = next(i for i, (a, b) in enumerate(zip(mine, other)) if a != b)
    return '3a' if first % 2 == off else '3b'


def san_of(seq):
    names, _ = replay(list(seq))
    out = []
    for i, n in enumerate(names):
        out.append(f'{i // 2 + 1}.{n}' if i % 2 == 0 else n)
    return ' '.join(out)


pairs = []
for l in L.values():
    mine = tuple(l['mv'])
    for other, other_fams in sorted(routes[l['keys'][-1]].items()):
        if other == mine:
            continue
        pairs.append(dict(
            line_id=l['id'], leaf=l['leaf'], family=fams[l['fam']][0], side=fams[l['fam']][1],
            same_family=l['fam'] in other_fams, same_length=len(other) == len(mine),
            case=case(mine, other, l['off']), case_other_side=case(mine, other, 1 - l['off']),
            same_own_moves_reordered=sorted(mine[l['off']::2]) == sorted(other[l['off']::2]),
            line=san_of(mine), other_route=san_of(other),
        ))

lines = defaultdict(list)
for p in pairs:
    lines[p['line_id']].append(p)


def worst(ps, key='case'):
    """A line's case: the highest among its other routes, in the order 1, 2, 3a, 3b."""
    return max((p[key] for p in ps), key=ORDER.get)


def summary(select):
    chosen = {lid: [p for p in ps if select(p)] for lid, ps in lines.items()}
    chosen = {lid: ps for lid, ps in chosen.items() if ps}
    leaves = {lid: ps for lid, ps in chosen.items() if L[lid]['leaf']}
    return dict(
        lines=len(chosen),
        lines_by_case=dict(sorted(Counter(worst(ps) for ps in chosen.values()).items())),
        learnable_lines=len(leaves),
        learnable_lines_by_case=dict(sorted(Counter(worst(ps) for ps in leaves.values()).items())),
        lines_by_case_from_other_side=dict(sorted(Counter(worst(ps, 'case_other_side') for ps in chosen.values()).items())),
        pairs=sum(len(ps) for ps in chosen.values()),
        pairs_by_case=dict(sorted(Counter(p['case'] for ps in chosen.values() for p in ps).items())),
        pairs_3b_with_the_same_own_moves_reordered=sum(
            1 for ps in chosen.values() for p in ps if p['case'] == '3b' and p['same_own_moves_reordered']),
    )


examples = {}
for c in ('1', '2', '3a', '3b'):
    same = [p for p in pairs if p['same_family'] and p['case'] == c and p['leaf']]
    same.sort(key=lambda p: (len(p['line']), p['line_id'], p['other_route']))
    examples[c] = same[:3]

# ---- After trimming (added 2026-12-03). cards.json, written by rebuild.py, holds the lines left after
# trim and merge with their trimmed moves. Every other learnable line was merged. For each merged line,
# every route along a kept line of its family to the merged line's trimmed end is classified: the same
# moves, or case 1, 2, 3a or 3b. A merged line reachable only through case-3b routes would stay under
# the case split. Lines kept that way could in turn absorb others; that second-order effect is not
# computed.

cards = json.load(open(os.path.join(HERE, 'cards.json'), encoding='utf-8'))['cards']
kept_ids = {c['line_id'] for c in cards}
kept_routes = defaultdict(lambda: defaultdict(list))  # family name -> position -> [route]
for c in cards:
    _, keys = replay(c['moves'])
    for i in range(1, len(c['moves']) + 1):
        kept_routes[c['fam']][keys[i]].append(tuple(c['moves'][:i]))


def after_trim(select=None):
    kinds, only_3b = Counter(), []
    learnable = 0
    for l in L.values():
        family = fams[l['fam']][0]
        if not l['leaf'] or (select and family != select):
            continue
        learnable += 1
        if l['id'] in kept_ids:
            continue
        t = len(l['mv'])
        while t and (t - 1) % 2 != l['off']:
            t -= 1
        mine = tuple(l['mv'][:t])
        found = {'same' if r == mine else case(mine, r, l['off'])
                 for r in kept_routes[family].get(l['keys'][t], [])}
        kind = next((k for k in ('same', '1', '2', '3a', '3b') if k in found), 'no kept route')
        kinds[kind] += 1
        if kind == '3b':
            r = sorted(kept_routes[family][l['keys'][t]])[0]
            only_3b.append(dict(line_id=l['id'], family=family, name=l['name'], line=san_of(mine), other_route=san_of(r)))
    merged = sum(kinds.values())
    return dict(learnable=learnable, merged=merged, left=learnable - merged,
                merged_through=dict(sorted(kinds.items())),
                left_with_case_split=learnable - merged + kinds['3b'],
                only_3b=sorted(only_3b, key=lambda p: (p['family'], p['line_id'])))


out = dict(
    source=sys.argv[1],
    definition='A line is counted under the highest case among its other routes; a pair is one line and one other route to its end position.',
    all_routes=summary(lambda p: True),
    other_route_in_same_family=summary(lambda p: p['same_family']),
    pairs_of_different_length=sum(1 for p in pairs if not p['same_length']),
    examples_same_family_learnable=examples,
    after_trim=dict(
        definition=('The 505 learnable lines that rebuild.py merges after trimming, by the best route along a kept '
                    'line to their trimmed end: the same moves, then case 1, 2, 3a, 3b; a line counted under 3b is '
                    'reachable only through case-3b routes and would stay under the case split.'),
        whole_catalog=after_trim(),
        **{name: after_trim(name) for name in ('Caro-Kann Defense', 'Scotch Game')},
    ),
)
json.dump(out, open(os.path.join(HERE, 'transpositions.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ('examples_same_family_learnable', 'all_routes', 'other_route_in_same_family')}, ensure_ascii=False, indent=1))
for c, ps in examples.items():
    for p in ps:
        print(c, p['family'], p['side'], '|', p['line'], '|', p['other_route'])
