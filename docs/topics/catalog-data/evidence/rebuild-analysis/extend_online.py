"""CR13 extension that falls back to online moves (2026-12-07, proposal).

The owner chose on 2026-12-07 to extend along online moves where master
games run out. This takes the lines mixed_rule.py extends at share 5% with
joke share 10% (column joke_0.1 of mixed_rule.csv) and extends them as
extend.py's hybrid rule does, with one change: at each step, when the
masters position has fewer games than the rule needs, the step follows the
online database without bullet instead (online_nobullet.json). The online
bar is the masters bar times the ratio of the typical online to the typical
masters count for lines with the same own moves (mixed_rule.json), so both
databases ask for the same count relative to a typical line of that length.
The main-move share and the cap are unchanged. An extended line whose end
lies on another learnable line of its family is merged into it, as in
extend.py.

extend.py runs its whole analysis when imported, so its extend() is
repeated here with the fallback added. Run from the repository root after
mixed_rule.py; missing online positions are fetched with the token as in
online.py. Writes extend_online.csv and extend_online.json.
"""
import csv
import json
import os
import sys
import time
from collections import Counter, defaultdict

import masters
from board import replay
from masters import fetch
from online import token
from online_nobullet import URL, load, save

HERE = os.path.dirname(os.path.abspath(__file__))
NMIN, SHARE = 50, 0.5
FLOOR, FLOOR_NMIN, CAP = 5, 10, 10
COLUMN = 'joke_0.1'
# Variant 2 (python extend_online.py 0.05): below FLOOR the online bar is this share
# of the typical online count for the line's own moves, the CR12 pass bar of
# mixed_rule.py, instead of FLOOR_NMIN times the ratio. Outputs get the suffix _floor<share>.
FLOOR_SHARE = float(sys.argv[1]) if len(sys.argv) > 1 else None
# With a second argument 'drop' (owner's decision of 2026-12-08), an extended
# line that cannot reach FLOOR own moves is dropped; suffix _drop is added.
DROP_SHORT = len(sys.argv) > 2 and sys.argv[2] == 'drop'
# A third argument (added 2026-12-08), such as _split, reads cards_split.json and
# mixed_rule_split.* and is appended to the output names.
IN = sys.argv[3] if len(sys.argv) > 3 else ''
# A fourth argument, such as _notraps, picks mixed_rule{IN}{MIX}.* and is appended to the outputs.
MIX = sys.argv[4] if len(sys.argv) > 4 else ''
SUFFIX = (f'_floor{sys.argv[1]}' if FLOOR_SHARE else '') + ('_drop' if DROP_SHORT else '') + IN + MIX

summary = json.load(open(os.path.join(HERE, f'mixed_rule{IN}{MIX}.json'), encoding='utf-8'))
TM = {int(k): v for k, v in summary['typical_master_games'].items()}
TO = {int(k): v for k, v in summary['typical_online_games'].items()}
online = load()
headers = None
fetched = 0


def online_get(moves):
    global headers, fetched
    key = ','.join(moves)
    if key not in online:
        headers = headers or {'Authorization': 'Bearer ' + token()}
        online[key] = fetch(URL + key, headers)
        fetched += 1
        if fetched % 50 == 0:
            save(online)
            print(fetched, 'online positions fetched', flush=True)
        time.sleep(1.0)
    return online[key]


def ratio(own):
    b = min(max(own, 3), 12)
    return TO[b] / TM[b]


def extend(c):
    """Return (moves, own moves, added moves as text, why it stopped, steps from online)."""
    off = 0 if c['side'] == 'white' else 1
    mv, own, added, why, steps_online = list(c['moves']), c['own'], [], 'cap', 0
    while own < CAP:
        need = FLOOR_NMIN if own < FLOOR else NMIN
        p, src = masters.get(mv), 'masters'
        if p['n'] < need or not p['moves']:
            p, src = online_get(mv), 'online'
            if FLOOR_SHARE and own < FLOOR:
                need = FLOOR_SHARE * TO[min(max(own, 3), 12)]
            else:
                need = need * ratio(own)
            if p['n'] < need or not p['moves']:
                why = 'rare position'
                break
        uci, san, games = p['moves'][0]
        if len(mv) % 2 == off:
            if own >= FLOOR and games < SHARE * p['n']:
                why = 'no main move'
                break
            own += 1
        mv.append(uci)
        added.append((len(mv) - 1, san, src))
    if (len(mv) - 1) % 2 != off:
        mv.pop()
        added.pop()
    text = []
    for k, (i, san, src) in enumerate(added):
        n = i // 2 + 1
        t = f'{n}.{san}' if i % 2 == 0 else (f'{n}…{san}' if k == 0 else san)
        text.append(t + ('*' if src == 'online' else ''))
    return mv, own, ' '.join(text), why, sum(1 for a in added if a[2] == 'online')


def main():
    cards = {c['line_id']: c for c in json.load(open(os.path.join(HERE, f'cards{IN}.json'), encoding='utf-8'))['cards']}
    new = {int(r['line_id']): r[COLUMN] for r in csv.DictReader(open(os.path.join(HERE, f'mixed_rule{IN}{MIX}.csv'), encoding='utf-8'))}
    rows = []
    for lid, c in cards.items():
        r = dict(family=c['fam'], side=c['side'], line_id=lid, name=c['name'], outcome=new[lid], own_before=c['own'],
                 own_after=c['own'], extension='', stop='', steps_online=0, moves=list(c['moves']))
        if r['outcome'] == 'extend':
            r['moves'], r['own_after'], r['extension'], r['stop'], r['steps_online'] = extend(c)
            if DROP_SHORT and r['own_after'] < FLOOR:
                r['outcome'] = 'drop (cannot reach the floor)'
        rows.append(r)
    save(online)
    masters.save()

    kept = [r for r in rows if not r['outcome'].startswith('drop')]
    for r in kept:
        r['keys'] = replay(r['moves'])[1]
    on_path = defaultdict(set)
    for r in kept:
        for k in r['keys'][1:]:
            on_path[(r['family'], k)].add(r['line_id'])
    name = {r['line_id']: r['name'] for r in rows}
    merged = set()
    for r in sorted(kept, key=lambda r: r['line_id']):
        if r['outcome'] != 'extend':
            continue
        others = on_path[(r['family'], r['keys'][-1])] - {r['line_id']} - merged
        if others:
            r['outcome'] = 'merge (extension reaches ' + name[min(others)].split(': ', 1)[-1] + ')'
            merged.add(r['line_id'])
    for r in rows:
        r.pop('keys', None)
        r['moves'] = ' '.join(r['moves'])
    with open(os.path.join(HERE, f'extend_online{SUFFIX}.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    ext = [r for r in rows if r['outcome'] == 'extend' or r['outcome'].startswith('merge')]
    learn = [r for r in rows if r['outcome'] in ('keep', 'extend')]
    own = sorted(r['own_after'] for r in learn)

    def fam(f):
        return dict(Counter(r['outcome'].split(' (')[0] for r in rows if r['family'] == f))
    out = dict(column=COLUMN, floor_share=FLOOR_SHARE, drop_short=DROP_SHORT,
               dropped_short=sum(1 for r in rows if r['outcome'] == 'drop (cannot reach the floor)'), extended=len(ext), merged_after_extension=len(merged),
               extended_using_online=sum(1 for r in ext if r['steps_online']),
               stops=dict(sorted(Counter(r['stop'] for r in ext).items())),
               extended_own_moves=dict(sorted(Counter(r['own_after'] for r in ext).items())),
               learnable=len(learn), learnable_under_5=sum(1 for x in own if x < FLOOR), median_own_moves=own[len(own) // 2],
               learnable_by_own_moves=dict(sorted(Counter(own).items())),
               families={f: fam(f) for f in ('Caro-Kann Defense', 'Scotch Game')},
               fetched_now=fetched, masters_fetched_now=masters.fetched)
    with open(os.path.join(HERE, f'extend_online{SUFFIX}.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
