"""Lichess online counts without bullet for every line CR12 judges (2026-12-07).

The owner asked on 2026-12-07 to fetch online counts for the whole catalog
and to leave bullet out. For each of the 1,384 lines in decisions.csv (the
lines after trim and merge, at the end CR12 judges, before any extension)
and each family root in cards.json, this asks the Lichess explorer's online
database for the games that reach the position, with speeds blitz, rapid,
classical and correspondence (bullet and ultra-bullet left out) and every
rating group.

online_nobullet.json caches the answers, keyed like masters.json; it is
saved every 50 positions, so an interrupted run resumes. The token is read
as in online.py. Run from the repository root:
    python docs/topics/catalog-data/evidence/rebuild-analysis/online_nobullet.py
"""
import csv
import json
import os
import time

from masters import fetch
from online import token

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'online_nobullet.json')
URL = ('https://explorer.lichess.ovh/lichess?variant=standard'
       '&speeds=blitz,rapid,classical,correspondence&topGames=0&recentGames=0&moves=5&play=')


def load():
    return json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}


def save(cache):
    with open(CACHE, 'w', encoding='utf-8') as f:
        json.dump(cache, f, sort_keys=True, separators=(',', ':'))


def main():
    cache = load()
    keys = [','.join(r['moves'].split()) for r in csv.DictReader(open(os.path.join(HERE, 'decisions.csv'), encoding='utf-8'))]
    keys += [','.join(v) for v in json.load(open(os.path.join(HERE, 'cards.json'), encoding='utf-8'))['roots'].values()]
    todo = sorted({k for k in keys if k not in cache})
    print(len(todo), 'to fetch', flush=True)
    headers = {'Authorization': 'Bearer ' + token()} if todo else None
    for i, key in enumerate(todo, 1):
        cache[key] = fetch(URL + key, headers)
        if i % 50 == 0:
            save(cache)
            print(i, 'fetched', flush=True)
        time.sleep(1.0)
    save(cache)
    print('cache holds', len(cache), 'positions', flush=True)


if __name__ == '__main__':
    main()
