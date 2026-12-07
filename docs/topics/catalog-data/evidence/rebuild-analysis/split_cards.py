"""Add the lines the move-order split of CR6 would keep to the lines left after trim and merge (read-only).

transpositions.json (after_trim.whole_catalog.only_3b) lists the learnable lines that rebuild.py merges
but that can be reached only through a case-3b route, so CR6 would keep them. This script writes
cards_split.json: cards.json with those lines added as cards, with their trimmed moves, and their
names removed from the alias lists of the lines they had merged into. Among themselves the added
lines merge as CR5 to CR7 say: longest first (ties: alphabetically first moves), a line whose end
position is on an added line's route through the same moves or case 1, 2 or 3a becomes that line's
alias. classify.py and extend.py then
run on it with the suffix _split:

Usage, from the repository root, after rebuild.py and transpositions.py:
    python docs/topics/catalog-data/evidence/rebuild-analysis/split_cards.py backend/tempo_demo.sqlite
    python docs/topics/catalog-data/evidence/rebuild-analysis/classify.py cards_split.json _split
    python docs/topics/catalog-data/evidence/rebuild-analysis/extend.py cards_split.json _split
"""
import json
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

cards = json.load(open(os.path.join(HERE, 'cards.json'), encoding='utf-8'))
only_3b = json.load(open(os.path.join(HERE, 'transpositions.json'), encoding='utf-8'))['after_trim']['whole_catalog']['only_3b']
db = sqlite3.connect(f'file:{sys.argv[1]}?mode=ro', uri=True)
added = []
for e in only_3b:
    name, moves, side = db.execute(
        '''SELECT o.name, o.moves_uci, f.family_side FROM opening_lines o JOIN opening_families f USING (family_id)
           WHERE o.line_id = ?''', (e['line_id'],)).fetchone()
    off = 0 if side == 'white' else 1
    mv = moves.split()
    n = len(mv)
    while n and (n - 1) % 2 != off:
        n -= 1
    added.append(dict(fam=e['family'], side=side, line_id=e['line_id'], name=name,
                      own=sum(1 for i in range(n) if i % 2 == off), moves=mv[:n], aliases=[]))
# Merge the added lines among themselves (CR5 to CR7).
sys.path.insert(0, HERE)
from board import case, replay  # noqa: E402

kept_added, on_route = [], {}
for a in sorted(added, key=lambda a: (-len(a['moves']), a['moves'])):
    off = 0 if a['side'] == 'white' else 1
    keys = replay(a['moves'])[1]
    host = next((h for h, route in on_route.get((a['fam'], keys[-1]), [])
                 if route == tuple(a['moves']) or case(tuple(a['moves']), route, off) != '3b'), None)
    if host:
        host['aliases'].append(a['name'])
        continue
    kept_added.append(a)
    for i in range(1, len(a['moves']) + 1):
        on_route.setdefault((a['fam'], keys[i]), []).append((a, tuple(a['moves'][:i])))
names = {a['name'] for a in added}
for c in cards['cards']:
    c['aliases'] = [a for a in c['aliases'] if a not in names]
cards['cards'] = cards['cards'] + sorted(kept_added, key=lambda c: c['line_id'])
json.dump(cards, open(os.path.join(HERE, 'cards_split.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(len(added), 'lines restored,', len(added) - len(kept_added), 'of them merged among themselves;', len(cards['cards']), 'cards')
