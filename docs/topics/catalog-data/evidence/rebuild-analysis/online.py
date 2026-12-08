"""Lichess online-games counts for the lines CR12 keeps for review (2026-12-07).

The owner asked on 2026-12-07 that CR12 also check general online games. This
fetches, for each of the 221 lines that final.csv keeps as "review (rare at
master level)", the number of games in the Lichess explorer's online
database (all speeds, all rating groups: the explorer's defaults) that reach
the line's end position, and splits them by count and by own moves.

The explorer's online database needs a personal token. It is read from
%USERPROFILE%/.lichess-token (or LICHESS_TOKEN), sent only to
explorer.lichess.ovh and never written out.

online.json caches the answers, keyed like masters.json. Run from the
repository root:
    python docs/topics/catalog-data/evidence/rebuild-analysis/online.py
It writes online_review.csv (one row per line) and online_review.json (the
summary). A cached position is not fetched again.
"""
import csv
import json
import os
import statistics
import time

from masters import fetch

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'online.json')
URL = 'https://explorer.lichess.ovh/lichess?variant=standard&topGames=0&recentGames=0&moves=5&play='
CUTS = (100, 1000, 10000)


def token():
    path = os.path.join(os.path.expanduser('~'), '.lichess-token')
    value = open(path, encoding='ascii').read().strip() if os.path.exists(path) else os.environ.get('LICHESS_TOKEN', '')
    if not value:
        raise SystemExit('no token: write it to ~/.lichess-token or set LICHESS_TOKEN')
    return value


def main():
    cache = json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}
    rows = [r for r in csv.DictReader(open(os.path.join(HERE, 'final.csv'), encoding='utf-8'))
            if r['decision'] == 'review (rare at master level)']
    headers = None
    fetched = 0
    for r in rows:
        key = ','.join(r['moves'].split())
        if key not in cache:
            headers = headers or {'Authorization': 'Bearer ' + token()}
            cache[key] = fetch(URL + key, headers)
            fetched += 1
            if fetched % 25 == 0:
                print(fetched, 'fetched', flush=True)
            time.sleep(1.0)
    with open(CACHE, 'w', encoding='utf-8') as f:
        json.dump(cache, f, sort_keys=True, separators=(',', ':'))

    out = []
    for r in rows:
        n = cache[','.join(r['moves'].split())]['n']
        out.append(dict(family=r['family'], line_id=int(r['line_id']), name=r['name'],
                        own_moves=int(r['own_after']), master_games=int(r['master_games']), online_games=n))
    out.sort(key=lambda o: (-o['online_games'], o['line_id']))
    with open(os.path.join(HERE, 'online_review.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    def split(group):
        counts = [o['online_games'] for o in group]
        return dict(lines=len(group),
                    online_quartiles=[int(q) for q in statistics.quantiles(counts, n=4, method='inclusive')] if len(counts) > 1 else counts,
                    zero=sum(c == 0 for c in counts),
                    **{f'at_least_{c}': sum(x >= c for x in counts) for c in CUTS})

    depth = {'5-6 own moves': [o for o in out if o['own_moves'] <= 6],
             '7-8 own moves': [o for o in out if 7 <= o['own_moves'] <= 8],
             '9 or more own moves': [o for o in out if o['own_moves'] >= 9]}
    families = sorted({o['family'] for o in out}, key=lambda f: (-sum(o['family'] == f for o in out), f))
    summary = dict(all=split(out),
                   by_own_moves={k: split(v) for k, v in depth.items()},
                   by_family={f: split([o for o in out if o['family'] == f]) for f in families[:6]},
                   fetched_now=fetched)
    with open(os.path.join(HERE, 'online_review.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary['all']), '\nfetched now:', fetched)


if __name__ == '__main__':
    main()
