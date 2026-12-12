"""A CR12 rule mixing masters and online counts, relative to line length (2026-12-07).

Proposal for discussion, not accepted. For each of the 1,384 lines in
decisions.csv, at the end CR12 judges:

- typical count: the median count of all 1,384 lines with the same own
  moves (12 or more pooled), separately for masters (decisions.csv) and for
  online games without bullet (online_nobullet.json);
- a line passes a database when its count is at least SHARE of that
  database's typical count; it is played enough when it passes either
  database; a line whose name is on the joke list must reach JOKE_SHARE
  instead;
- order: protected trap keep; joke not played enough drop; fewer than 5 own
  moves extend if played enough (JOKE_SHARES compares joke bars at SHARE 0.05), else drop; otherwise keep if played
  enough, else drop. There is no "kept for review".

Writes mixed_rule.csv (every line, today's outcome and the new one for each
SHARE) and mixed_rule.json (summary). Run from the repository root after
online_nobullet.py. An optional argument is a suffix: with `_split` it reads
decisions_split.csv and writes mixed_rule_split.*; positions missing from
online_nobullet.json are then fetched with the token (added 2026-12-08).
"""
import collections
import csv
import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SUFFIX = sys.argv[1] if len(sys.argv) > 1 else ''
# A second argument `notraps` (2026-12-08) drops the protection of the four traps: they go
# through the rule like any line. Output names then end in SUFFIX + '_notraps'.
NOTRAPS = len(sys.argv) > 2 and sys.argv[2] == 'notraps'
OUT = SUFFIX + ('_notraps' if NOTRAPS else '')
SHARES = (0.02, 0.05, 0.10)
JOKE_SHARES = (0.05, 0.10, 0.25, 0.50)
JOKE_SHARE = 0.5  # used with SHARES; JOKE_SHARES are tried with SHARE 0.05
SHORT_OWN_MOVES = 5


def bucket(own):
    return min(own, 12)


def today(decision):
    return 'drop' if decision.startswith('drop') else 'extend' if decision == 'extend' else 'keep'


def main():
    from masters import fetch
    from online import token
    from online_nobullet import URL, load, save
    online = load()
    rows = list(csv.DictReader(open(os.path.join(HERE, f'decisions{SUFFIX}.csv'), encoding='utf-8')))
    missing = sorted({','.join(r['moves'].split()) for r in rows} - set(online))
    if missing:
        headers = {'Authorization': 'Bearer ' + token()}
        for key in missing:
            online[key] = fetch(URL + key, headers)
            time.sleep(1.0)
        save(online)
    for r in rows:
        r['own'] = int(r['own_moves'])
        r['m'] = int(r['master_games'])
        r['o'] = online[','.join(r['moves'].split())]['n']
    typical = {}
    for db in ('m', 'o'):
        groups = collections.defaultdict(list)
        for r in rows:
            groups[bucket(r['own'])].append(r[db])
        typical[db] = {b: statistics.median(v) for b, v in sorted(groups.items())}

    def outcome(r, share, joke_share=JOKE_SHARE):
        def passes(s):
            return any(r[db] >= s * typical[db][bucket(r['own'])] for db in ('m', 'o'))
        if r['decision'] == 'keep (protected: online trap)' and not NOTRAPS:  # the trap column marks named traps, not the four protected ones
            return 'keep'
        if r['joke'] == '1' and not passes(joke_share):
            return 'drop'
        if r['own'] < SHORT_OWN_MOVES:
            return 'extend' if passes(share) else 'drop'
        return 'keep' if passes(share) else 'drop'

    summary = dict(typical_master_games=typical['m'], typical_online_games=typical['o'], shares={})
    out = []
    for r in rows:
        o = dict(family=r['family'], line_id=int(r['line_id']), name=r['name'], own_moves=r['own'],
                 master_games=r['m'], online_games=r['o'], today=r['decision'])
        for s in SHARES:
            o[f'new_{s}'] = outcome(r, s)
        for j in JOKE_SHARES:
            o[f'joke_{j}'] = outcome(r, 0.05, j)
        out.append(o)
    for s in SHARES:
        moves = collections.Counter(f"{today(o['today']) if not o['today'].startswith('review') else 'review'} -> {o[f'new_{s}']}" for o in out)
        fam = {f: collections.Counter(o[f'new_{s}'] for o in out if o['family'] == f) for f in ('Caro-Kann Defense', 'Scotch Game')}
        summary['shares'][str(s)] = dict(outcomes=collections.Counter(o[f'new_{s}'] for o in out),
                                         from_today=dict(sorted(moves.items())), families=fam)
    jokes = [o for r, o in zip(rows, out) if r['joke'] == '1']
    summary['jokes_at_share_0.05'] = {str(j): dict(lines=len(jokes), **collections.Counter(o[f'joke_{j}'] for o in jokes)) for j in JOKE_SHARES}
    with open(os.path.join(HERE, f'mixed_rule{OUT}.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    with open(os.path.join(HERE, f'mixed_rule{OUT}.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
