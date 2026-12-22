"""Depth-adjusted masters and online counts for CR12 (exploratory, 2026-12-07).

A line's per-move share is how many of the games at its family's first
position (the family root in cards.json) follow it, spread evenly over its
moves: (games at the line's end / games at the family root) ** (1 / plies
from root to end). A deep line that follows popular moves keeps a high
share even though few games reach its end. It is computed from the masters
counts for every line in final.csv, and from the online counts for the 221
lines kept for review and the 168 lines CR12 drops (online.json), after
fetching the 82 family roots.

Run from the repository root; writes mix.csv and mix.json.
"""
import csv
import json
import os
import statistics
import time

import masters
from masters import fetch
from online import CACHE as ONLINE_CACHE, URL as ONLINE_URL, token

HERE = os.path.dirname(os.path.abspath(__file__))


def share(n_end, n_root, plies):
    if plies <= 0 or n_root <= 0:
        return None
    return (max(n_end, 0.5) / n_root) ** (1 / plies)


def main():
    roots = json.load(open(os.path.join(HERE, 'cards.json'), encoding='utf-8'))['roots']
    online = json.load(open(ONLINE_CACHE, encoding='utf-8'))
    headers = None
    for moves in roots.values():
        key = ','.join(moves)
        if key not in online:
            headers = headers or {'Authorization': 'Bearer ' + token()}
            online[key] = fetch(ONLINE_URL + key, headers)
            time.sleep(1.0)
        masters.get(moves)
    masters.save()
    for r in csv.DictReader(open(os.path.join(HERE, 'final.csv'), encoding='utf-8')):
        key = ','.join(r['moves'].split())
        if r['decision'].startswith('drop') and key not in online:
            headers = headers or {'Authorization': 'Bearer ' + token()}
            online[key] = fetch(ONLINE_URL + key, headers)
            time.sleep(1.0)
    with open(ONLINE_CACHE, 'w', encoding='utf-8') as f:
        json.dump(online, f, sort_keys=True, separators=(',', ':'))

    out = []
    for r in csv.DictReader(open(os.path.join(HERE, 'final.csv'), encoding='utf-8')):
        if r['decision'].startswith('merge'):
            continue
        moves = r['moves'].split()
        root = roots[r['family']]
        plies = len(moves) - len(root)
        key, rkey = ','.join(moves), ','.join(root)
        m_end, m_root = masters.get(moves)['n'], masters.get(root)['n']
        o = online.get(key)
        out.append(dict(family=r['family'], line_id=int(r['line_id']), name=r['name'], decision=r['decision'],
                        own_moves=int(r['own_after']), plies_from_root=plies,
                        master_games=m_end, master_share=share(m_end, m_root, plies),
                        online_games=o['n'] if o else '', online_share=share(o['n'], online[rkey]['n'], plies) if o else ''))
    with open(os.path.join(HERE, 'mix.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        for o in out:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in o.items()})

    def q(xs):
        xs = [x for x in xs if x is not None and x != '']
        return [round(v, 3) for v in statistics.quantiles(xs, n=10, method='inclusive')] if len(xs) > 1 else xs
    groups = {}
    for o in out:
        g = 'review' if o['decision'].startswith('review') else 'keep' if o['decision'].startswith('keep') else o['decision'].split(' ')[0]
        groups.setdefault(g, []).append(o)
    summary = {g: dict(lines=len(v), master_share_deciles=q([o['master_share'] for o in v]),
                       online_share_deciles=q([o['online_share'] for o in v]))
               for g, v in sorted(groups.items())}
    with open(os.path.join(HERE, 'mix.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
