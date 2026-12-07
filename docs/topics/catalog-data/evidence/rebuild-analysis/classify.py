"""Decide keep, extend or drop for every line left after trim and merge, from masters counts.

Usage, from the repository root, after rebuild.py:
    python docs/topics/catalog-data/evidence/rebuild-analysis/classify.py [CARDS SUFFIX]
Writes decisions.csv and classify.json next to this script. With CARDS (a file
next to this script) and SUFFIX, it reads that file instead of cards.json and
writes decisions{SUFFIX}.csv and classify{SUFFIX}.json, as split_cards.py needs. A position missing
from masters.json is fetched once (see masters.py).

Rules (thresholds are proposals, see the proposal record):
  protected online trap                        -> keep
  joke name and fewer than COMMON master games -> drop (joke line)
  under MIN own moves and COMMON+ games        -> extend (see finalize.py for how far)
  under MIN own moves and fewer games          -> drop (rare)
  MIN+ own moves and fewer than RARE games     -> review (rare at master level), kept
  otherwise                                    -> keep
"""
import csv
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import masters  # noqa: E402

MIN = 5        # own moves a line should give the player
COMMON = 100   # master games at a short line's end position to extend rather than drop it
RARE = 10      # master games below which a long line is flagged for review

# Joke names and modern novelty coinages rather than established theory, matched on name parts.
JOKE = {
    "Apocalypse Attack", "Hillbilly Attack", "Scorpion-Horus Gambit", "Scorpion-Grob Gambit", "Spike Variation",
    "Martian Gambit", "Alien Gambit", "Sodium Attack", "Monkey's Bum", "The Goblin", "Tarzan Attack",
    "Thunderbunny Variation", "Wuss Variation", "Horny Defense", "Mad Dog Attack", "Swiss Cheese Variation",
    "Nescafe Frappe Attack", "Kitchener Folly", "Fingerslip Variation", "Kahiko-Hula Gambit", "Keoni-Hiva Gambit",
    "Ekolu Variation", "Akahi Variation", "Alua Variation", "Regina-Nu Gambit", "Orthoschnapp Gambit",
    "Lusophobe Variation", "Gaw-Paw Variation", "Godiva Variation", "Duchamp Variation", "Celadon Variation",
    "Plasma Variation", "Hollywood Variation", "Dunworthy Variation", "Melbourne Shuffle Variation",
    "Inner Doll Defense", "Christiansen's Dream", "Long Whip", "Long Whip Defense", "Snake Variation",
    "Wasp Variation", "Horsefly Gambit", "Lion's Cave", "Pickler Gambit", "Prickly Pawn Pass System",
    "Amar Opening", "Ware Opening", "Ware Gambit", "Barnes Opening", "Grob Opening", "Grob Gambit",
    "Zaire Defense", "Kádas Opening", "Kádas Gambit", "Wayward Queen Attack", "Siroccopteryx",
    "Siroccopteryx Variation", "Quetzalcoatlus", "Quetzalcoatlus Gambit", "Rhamphorhynchus",
    "Rhamphorhynchus Variation", "Austriadactylus Western", "Bogolubovia", "Pteranodon", "Benoni Pteranodon",
    "Queen Pteranodon", "Benoni Quetzalcoatlus", "Raptor Variation",
}
# Short traps club players meet online, kept whatever their master counts (the owner, 2026-12-01).
PROTECT = ('Englund Gambit: Stockholm Variation', 'Italian Game: Jerome Gambit',
           'Latvian Gambit Accepted: Foltys Variation', 'Ruy Lopez: Halloween Attack')


def parts(name):
    return set(re.split(r': |, ', name))


CARDS, SUFFIX = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ('cards.json', '')
cards = json.load(open(os.path.join(HERE, CARDS), encoding='utf-8'))
rows = []
for c in cards['cards']:
    names = [c['name']] + c['aliases']
    m = masters.get(c['moves'])['n']
    root = cards['roots'][c['fam']]
    family_games = masters.get(root)['n'] if root else None
    joke = any(parts(n) & JOKE for n in names)
    trap = any(re.search(r'\b(Trap|Mate)\b', n) for n in names)
    short = c['own'] < MIN
    if c['name'] in PROTECT:
        decision = 'keep (protected: online trap)'
    elif joke and m < COMMON:
        decision = 'drop (joke line)'
    elif short and m >= COMMON:
        decision = 'extend'
    elif short:
        decision = 'drop (rare)'
    elif m < RARE:
        decision = 'review (rare at master level)'
    else:
        decision = 'keep'
    rows.append(dict(family=c['fam'], side=c['side'], line_id=c['line_id'], name=c['name'], own_moves=c['own'],
                     master_games=m, family_games=family_games,
                     per_1000=round(1000 * m / family_games, 2) if family_games else '',
                     joke=int(joke), trap=int(trap), decision=decision, also_names='; '.join(c['aliases']),
                     moves=' '.join(c['moves'])))
masters.save()
with open(os.path.join(HERE, f'decisions{SUFFIX}.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)


def summary(rs):
    return dict(lines=len(rs), decisions=dict(sorted(Counter(r['decision'] for r in rs).items())))


short_rows = [r for r in rows if r['own_moves'] < MIN]
games = sorted(r['master_games'] for r in short_rows)
out = dict(thresholds=dict(min_own_moves=MIN, common_games=COMMON, rare_games=RARE),
           catalog=summary(rows),
           families={f: summary([r for r in rows if r['family'] == f]) for f in ('Caro-Kann Defense', 'Scotch Game')},
           joke_named=sum(r['joke'] for r in rows),
           joke_named_kept=[r['name'] for r in rows if r['joke'] and not r['decision'].startswith('drop')],
           trap_named=sum(r['trap'] for r in rows),
           short=dict(lines=len(short_rows), decisions=dict(sorted(Counter(r['decision'] for r in short_rows).items())),
                      master_games_quartiles=[games[len(games) // 4], games[len(games) // 2], games[3 * len(games) // 4]]))
json.dump(out, open(os.path.join(HERE, f'classify{SUFFIX}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
