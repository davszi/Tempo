"""Extend the lines classify.py marked 'extend', under two stopping rules, and write the final catalog.

Usage, from the repository root, after classify.py:
    python docs/topics/catalog-data/evidence/rebuild-analysis/extend.py [CARDS SUFFIX]
Writes natural.csv (the natural-stop test), final.csv (every line with its
final decision and moves) and extend.json (the counts) next to this script.
With CARDS and SUFFIX, as for classify.py, it reads that file and
decisions{SUFFIX}.csv and writes natural, final and extend with the suffix.

Both rules follow the most-played masters move at each step and always end a
line on the player's own move.
  natural stop (tested 2026-12-01): stop when a position has fewer than NMIN
    games, or on the player's move when the top move has less than SHARE of
    them; at most CAP_NATURAL own moves.
  hybrid (chosen 2026-12-01): first reach FLOOR own moves, stopping only when a
    position has fewer than 10 games; beyond FLOOR, continue as the natural
    stop does; at most CAP own moves.
An extended line whose end position lies on another kept line of its family is
merged into that line.
"""
import csv
import json
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import masters  # noqa: E402
from board import replay  # noqa: E402

NMIN, SHARE, CAP_NATURAL = 50, 0.5, 12
FLOOR, FLOOR_NMIN, CAP = 5, 10, 10

CARDS, SUFFIX = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ('cards.json', '')
cards = {c['line_id']: c for c in json.load(open(os.path.join(HERE, CARDS), encoding='utf-8'))['cards']}
decisions = {int(r['line_id']): r for r in csv.DictReader(open(os.path.join(HERE, f'decisions{SUFFIX}.csv'), encoding='utf-8'))}


def extend(c, floor, cap):
    """Return (moves, own moves, added moves as text, why it stopped)."""
    off = 0 if c['side'] == 'white' else 1
    mv, own, added, why = list(c['moves']), c['own'], [], 'cap'
    while own < cap:
        p = masters.get(mv)
        need = FLOOR_NMIN if own < floor else NMIN
        if p['n'] < need or not p['moves']:
            why = 'rare position'
            break
        uci, san, games = p['moves'][0]
        if len(mv) % 2 == off:  # the player's move
            if own >= floor and games < SHARE * p['n']:
                why = 'no main move'
                break
            own += 1
        mv.append(uci)
        added.append((len(mv) - 1, san))
    if (len(mv) - 1) % 2 != off:  # never end on the opponent's move
        mv.pop()
        added.pop()
    text = []
    for k, (i, san) in enumerate(added):
        n = i // 2 + 1
        text.append(f'{n}.{san}' if i % 2 == 0 else (f'{n}…{san}' if k == 0 else san))
    return mv, own, ' '.join(text), why


# The natural-stop test.
natural = []
for lid, d in decisions.items():
    if d['decision'] == 'extend':
        c = cards[lid]
        _, own, text, why = extend(c, 0, CAP_NATURAL)
        natural.append(dict(family=c['fam'], line_id=lid, name=c['name'], own_before=c['own'], own_natural=own,
                            stop=why, master_games=d['master_games'], natural_extension=text))
with open(os.path.join(HERE, f'natural{SUFFIX}.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(natural[0]))
    w.writeheader()
    w.writerows(natural)

# The hybrid rule and the final catalog.
rows = []
for lid, c in cards.items():
    d = decisions[lid]
    r = dict(family=c['fam'], side=c['side'], line_id=lid, name=c['name'], decision=d['decision'],
             own_before=c['own'], own_after=c['own'], master_games=int(d['master_games']), extension='', stop='',
             also_names='; '.join(c['aliases']), moves=list(c['moves']))
    if r['decision'] == 'extend':
        r['moves'], r['own_after'], r['extension'], r['stop'] = extend(c, FLOOR, CAP)
    rows.append(r)
masters.save()

kept = [r for r in rows if not r['decision'].startswith('drop')]
for r in kept:
    r['keys'] = replay(r['moves'])[1]
on_path = defaultdict(set)
for r in kept:
    for k in r['keys'][1:]:
        on_path[(r['family'], k)].add(r['line_id'])
name = {r['line_id']: r['name'] for r in rows}
merged = set()
for r in sorted(kept, key=lambda r: r['line_id']):
    if r['decision'] != 'extend':
        continue
    others = on_path[(r['family'], r['keys'][-1])] - {r['line_id']} - merged
    if others:
        r['decision'] = 'merge (extension reaches ' + name[min(others)].split(': ', 1)[-1] + ')'
        merged.add(r['line_id'])
for r in rows:
    r.pop('keys', None)
    r['moves'] = ' '.join(r['moves'])
with open(os.path.join(HERE, f'final{SUFFIX}.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)


def learnable(rs):
    return [r for r in rs if not r['decision'].startswith(('drop', 'merge'))]


def summary(rs):
    ls = sorted(r['own_after'] for r in learnable(rs))
    return dict(lines=len(rs), learnable=len(ls), under_floor=sum(1 for x in ls if x < FLOOR),
                median_own_moves=ls[len(ls) // 2],
                decisions=dict(sorted(Counter(r['decision'].split(' (')[0] for r in rs).items())))


def cut_to_cap(r):
    """The moves of a learnable line cut after its CAP-th own move (a what-if, not applied)."""
    off = 0 if r['side'] == 'white' else 1
    mv, own = r['moves'].split(), 0
    for i in range(len(mv)):
        if i % 2 == off:
            own += 1
            if own == CAP:
                return tuple(mv[:i + 1])
    return tuple(mv)


over_cap = [r for r in learnable(rows) if r['own_after'] > CAP]
cut_groups = Counter((r['family'], cut_to_cap(r)) for r in over_cap)
nat_own = sorted(r['own_natural'] for r in natural)
ext = [r for r in rows if r['decision'] == 'extend']
out = dict(
    rules=dict(natural=dict(min_games=NMIN, main_move_share=SHARE, cap=CAP_NATURAL),
               hybrid=dict(floor=FLOOR, floor_min_games=FLOOR_NMIN, min_games=NMIN, main_move_share=SHARE, cap=CAP)),
    natural=dict(lines=len(natural), own_moves=dict(sorted(Counter(nat_own).items())), median_own_moves=nat_own[len(nat_own) // 2],
                 stops=dict(sorted(Counter(r['stop'] for r in natural).items())),
                 under_5=sum(1 for x in nat_own if x < 5), over_5=sum(1 for x in nat_own if x > 5),
                 total_own_moves=sum(nat_own), total_own_moves_at_5=sum(max(5, r['own_before']) for r in natural)),
    hybrid=dict(lines=len(ext), own_moves=dict(sorted(Counter(r['own_after'] for r in ext).items())),
                stops=dict(sorted(Counter(r['stop'] for r in ext).items())), merged_after_extension=len(merged)),
    catalog=summary(rows),
    families={f: summary([r for r in rows if r['family'] == f]) for f in ('Caro-Kann Defense', 'Scotch Game')},
    learnable_by_own_moves=dict(sorted(Counter(r['own_after'] for r in learnable(rows)).items())),
    learnable_over_cap=len(over_cap),
    cut_to_cap_what_if=dict(plies_removed=sum(len(r['moves'].split()) - len(cut_to_cap(r)) for r in over_cap),
                            lines_that_become_duplicates=sum(n - 1 for n in cut_groups.values()),
                            by_family=dict(Counter(r['family'] for r in over_cap).most_common())),
    fetched_now=masters.fetched,
)
json.dump(out, open(os.path.join(HERE, f'extend{SUFFIX}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
