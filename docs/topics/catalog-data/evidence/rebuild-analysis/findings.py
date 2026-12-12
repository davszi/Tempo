"""Count the catalog's short and redundant lines (read-only).

Usage, from the repository root:
    python docs/topics/catalog-data/evidence/rebuild-analysis/findings.py backend/tempo_demo.sqlite
Writes findings.json next to this script.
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
    L[lid] = dict(id=lid, fam=fid, par=par, name=name, mv=mv.split(), side=None)
children = defaultdict(list)
for l in L.values():
    if l['par']:
        children[l['par']].append(l['id'])
for l in L.values():
    l['leaf'] = l['id'] not in children
    l['side'] = fams[l['fam']][1]
    l['off'] = 0 if l['side'] == 'white' else 1
    l['san'], l['keys'] = replay(l['mv'])


def own(l, a, b):
    """Moves the family's side plays among plies a..b-1."""
    return sum(1 for i in range(a, b) if i % 2 == l['off'])


def ends_on_opponent(l):
    return (len(l['mv']) - 1) % 2 != l['off']


def lcp(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


by_fam = defaultdict(list)
for l in L.values():
    by_fam[l['fam']].append(l)
leaves = [l for l in L.values() if l['leaf']]

# Own moves a leaf adds after it splits from the closest other line of its family.
for l in leaves:
    split = max((lcp(l['mv'], o['mv']) for o in by_fam[l['fam']] if o['id'] != l['id']), default=0)
    l['new_own'] = own(l, split, len(l['mv']))

# A line whose end position another line reaches by a different move order.
prefixes = defaultdict(set)
for l in L.values():
    for i in range(1, len(l['mv']) + 1):
        prefixes[l['keys'][i]].add(' '.join(l['mv'][:i]))
transposed = [l for l in L.values() if prefixes[l['keys'][-1]] - {' '.join(l['mv'])}]

# Positions where a family prescribes more than one move for its own side.
forks = 0
for fid, ls in by_fam.items():
    off = 0 if fams[fid][1] == 'white' else 1
    nxt = defaultdict(set)
    for l in ls:
        for i in range(off, len(l['mv']), 2):
            nxt[' '.join(l['mv'][:i])].add(l['mv'][i])
    forks += sum(1 for v in nxt.values() if len(v) > 1)

short = [l for l in leaves if own(l, 0, len(l['mv'])) <= 4]


def family_summary(name):
    fid = next(f for f, (n, _) in fams.items() if n == name)
    lv = [l for l in by_fam[fid] if l['leaf']]
    return dict(lines=len(by_fam[fid]), leaves=len(lv), roots=sum(1 for l in by_fam[fid] if not l['par']),
                short_leaves=sum(1 for l in lv if own(l, 0, len(l['mv'])) <= 4),
                leaves_ending_on_opponent=sum(1 for l in lv if ends_on_opponent(l)),
                leaves_with_no_new_own_move=sum(1 for l in lv if l['new_own'] == 0))


out = dict(
    source=sys.argv[1],
    lines=len(L), families=len(fams), leaves=len(leaves), headings=len(L) - len(leaves),
    leaves_by_own_moves=dict(sorted(Counter(own(l, 0, len(l['mv'])) for l in leaves).items())),
    median_leaf_own_moves=sorted(own(l, 0, len(l['mv'])) for l in leaves)[len(leaves) // 2],
    leaves_ending_on_opponent=sum(1 for l in leaves if ends_on_opponent(l)),
    leaves_ending_on_opponent_by_side=dict(Counter(l['side'] for l in leaves if ends_on_opponent(l))),
    leaves_by_new_own_moves=dict(sorted(Counter(l['new_own'] for l in leaves).items())),
    leaves_with_no_new_own_move=sum(1 for l in leaves if l['new_own'] == 0),
    short_leaves=len(short), short_leaves_without_parent=sum(1 for l in short if not l['par']),
    lines_with_transposed_end=len(transposed), leaves_with_transposed_end=sum(1 for l in transposed if l['leaf']),
    own_move_forks=forks,
    headings_with_one_child=sum(1 for v in children.values() if len(v) == 1),
    families_detail={n: family_summary(n) for n in ('Caro-Kann Defense', 'Scotch Game')},
)
json.dump(out, open(os.path.join(HERE, 'findings.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
