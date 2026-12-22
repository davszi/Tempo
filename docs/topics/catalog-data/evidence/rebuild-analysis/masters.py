"""Cached Lichess masters-explorer counts for the catalog rebuild analysis.

masters.json maps a comma-separated UCI move list to {"n": games reaching the
position, "moves": [[uci, san, games], ...]} for its five most-played moves.
The explorer's masters database needed no token on 2026-12-01; its Lichess
online-games database answered 401 without one.

Run it, from the repository root, to fill the cache for every line in cards.json:
    python docs/topics/catalog-data/evidence/rebuild-analysis/masters.py
Other scripts import get() and save(); a position missing from the cache is
fetched once, one request per second, and added.
"""
import json
import os
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'masters.json')
URL = 'https://explorer.lichess.ovh/masters?topGames=0&moves=5&play='
_cache = json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}
fetched = 0


def fetch(url, headers=None):
    """One explorer answer as {"n": games, "moves": [[uci, san, games], ...]}.

    Retries six times; waits 65 s after HTTP 429 (rate limit). online.py uses
    it too, with its own URL and token header."""
    for _ in range(6):
        try:
            request = urllib.request.Request(url, headers={'User-Agent': 'tempo-catalog-analysis', **(headers or {})})
            r = json.load(urllib.request.urlopen(request, timeout=30))
            return dict(n=r['white'] + r['draws'] + r['black'],
                        moves=[(m['uci'], m['san'], m['white'] + m['draws'] + m['black']) for m in r['moves']])
        except urllib.error.HTTPError as e:
            if e.code == 401:
                raise RuntimeError('explorer answered 401: no valid token') from e
            print('HTTP', e.code, 'waiting', flush=True)
            time.sleep(65 if e.code == 429 else 5)
        except OSError as e:
            print('network error, retrying:', type(e).__name__, flush=True)
            time.sleep(10)
    raise RuntimeError(f'explorer did not answer for {url}')


def get(moves):
    global fetched
    key = ','.join(moves)
    if key not in _cache:
        _cache[key] = fetch(URL + key)
        fetched += 1
        if fetched % 50 == 0:
            save()
            print(fetched, 'positions fetched', flush=True)
        time.sleep(1.0)
    return _cache[key]


def save():
    with open(CACHE, 'w', encoding='utf-8') as f:
        json.dump(_cache, f, sort_keys=True, separators=(',', ':'))


if __name__ == '__main__':
    cards = json.load(open(os.path.join(HERE, 'cards.json'), encoding='utf-8'))
    for moves in [c['moves'] for c in cards['cards']] + [v for v in cards['roots'].values() if v]:
        get(moves)
    save()
    print('cache holds', len(_cache), 'positions;', fetched, 'fetched now')
