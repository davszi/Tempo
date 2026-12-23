"""Name each opening family's main line (the line Learning teaches first).

A family already in main_lines.csv keeps its row while its main line is still
learnable with the same moves: a new catalog does not change what an opening
teaches first. Only the other families are named by the rule; --all names
every family again.

Rule decided by the project member on 2026-12-09 ("Book, then masters"):
  book    status AGREE or PARTIAL: the learnable line that follows the book
          line furthest (by board position, so transpositions count).
  rival   status DISAGREE: the rival book line masters play most, compared by
          the per-move master games at the position where the rivals diverge;
          then its catalog line as for book.
  masters status NOT_IN_CATALOG, NONE or NOT_RESEARCHED: from the family's first position,
          at each split follow the move with the most master games at that
          position, until a learnable line ends.
Ties among lines that follow a book line equally far are settled by the same
masters walk, started at the deepest book position they reach.

Inputs: backend/catalog_data/catalog.sqlite (read-only), book_lines.py, the import
tool's master counts backend/catalog_data/masters.json (read only; top five
moves per position). A position missing there, or where no candidate move is
among its top five, is looked up in masters_extra.json in this folder. With
--fetch it is then asked once from the public Lichess masters explorer (no
token) and stored there. Without an answer the split falls back to the stored
master_games of the candidate lines and is flagged; the missing positions are
printed.

Run from the repository root:
    python docs/topics/learning-redesign/evidence/main-lines/main_lines.py
Writes main_lines.csv and main_lines_summary.json beside this file.
With --fetch-splits FAMILY..., it only fills masters_extra.json for the
opponent splits of those families (see that block below) and writes nothing else.
"""
import collections
import csv
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from book_lines import BOOK  # noqa: E402
from minichess import Board, san_to_uci  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
DB = os.path.join(ROOT, 'backend', 'catalog_data', 'catalog.sqlite')
CACHE = os.path.join(ROOT, 'backend', 'catalog_data', 'masters.json')
OUT = os.path.join(HERE, 'main_lines.csv')
EXTRA = os.path.join(HERE, 'masters_extra.json')
URL = 'https://explorer.lichess.ovh/masters?topGames=0&moves=30&play='


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


# ---------- positions ----------
def key(b):
    ep = b.ep
    if ep:  # keep the en-passant square only when a capture is possible
        d = -1 if b.turn == 'w' else 1
        if not any(b.b.get((ep[0] + dx, ep[1] + d)) == b.turn + 'P' for dx in (-1, 1)):
            ep = None
    return (tuple(sorted(b.b.items())), b.turn, tuple(sorted(b.castle)), ep)


def replay(uci):
    """Position keys after 0..n plies and SAN of each move."""
    b = Board(); ks = [key(b)]; sans = []
    for u in uci:
        sans.append(b.push_uci(u)); ks.append(key(b))
    return ks, sans


def fmt_san(sans):
    return ' '.join((f'{i // 2 + 1}.' if i % 2 == 0 else '') + s for i, s in enumerate(sans))


# ---------- masters counts ----------
# The explorer writes castling as king-takes-rook (e1h1); the catalog writes
# e1g1. Map the four castling strings when reading (a rook or queen move with
# these squares does not occur in these opening positions).
CASTLE = {'e1h1': 'e1g1', 'e1a1': 'e1c1', 'e8h8': 'e8g8', 'e8a8': 'e8c8'}


def norm(d):
    for e in d.values():
        e['moves'] = [[CASTLE.get(m[0], m[0])] + list(m[1:]) for m in e['moves']]
    return d


CACHE_D = norm(json.load(open(CACHE, encoding='utf-8')))
EXTRA_D = norm(json.load(open(EXTRA, encoding='utf-8'))) if os.path.exists(EXTRA) else {}
NET = dict(fetched=0, failed=0)


def save_extra():
    with open(EXTRA, 'w', encoding='utf-8') as f:
        json.dump(EXTRA_D, f, sort_keys=True, separators=(',', ':'))


def fetch(moves):
    """One explorer answer. Uses curl (system certificate store) because this
    machine's Python certificate bundle failed verification on 2026-12-09;
    falls back to urllib when curl is missing. Certificates are verified."""
    url = URL + ','.join(moves)
    for attempt in range(4):
        try:
            if shutil.which('curl'):
                p = subprocess.run(['curl', '-s', '-S', '-f', '-A', 'tempo-main-lines-analysis', '-w', '\n%{http_code}', url],
                                   capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
                body, _, code = p.stdout.rpartition('\n')
                if code == '401':
                    return None
                if p.returncode != 0 or code != '200':
                    raise urllib.error.HTTPError(url, int(code or 0), p.stderr.strip(), None, None)
                r = json.loads(body)
            else:
                req = urllib.request.Request(url, headers={'User-Agent': 'tempo-main-lines-analysis'})
                r = json.load(urllib.request.urlopen(req, timeout=30))
            time.sleep(1.0)
            return dict(n=r['white'] + r['draws'] + r['black'],
                        moves=[[m['uci'], m['san'], m['white'] + m['draws'] + m['black']] for m in r['moves']])
        except urllib.error.HTTPError as e:
            if e.code == 401:
                return None  # would need a token: never use one
            print('HTTP', e.code, 'for', url, flush=True)
            time.sleep(65 if e.code == 429 else 5)
        except OSError as e:
            print('network error', type(e).__name__, 'for', url, flush=True)
            time.sleep(5)
    return None


def counts(prefixes, cand, allow_fetch=True):
    """Per-move master games at a position for the candidate moves.

    prefixes: move lists that reach the position (the explorer counts by
    position, so any of them gives the same answer). Returns (dict move->games
    or None, source) where source is 'cache', 'extra', 'fetched' or None."""
    keys = [','.join(p) for p in prefixes]
    for k in keys:
        e = CACHE_D.get(k)
        if e is not None:
            listed = {m[0]: m[2] for m in e['moves']}
            if any(c in listed for c in cand):
                floor = min(listed.values()) if len(listed) >= 5 else 0
                # unlisted candidates have at most the 5th count: treat as -1 below it
                return {c: listed.get(c, -1) for c in cand}, 'cache', floor
    for k in keys:
        e = EXTRA_D.get(k)
        if e is not None:
            listed = {m[0]: m[2] for m in e['moves']}
            return {c: listed.get(c, 0) for c in cand}, 'extra', None
    if not allow_fetch:
        return None, None, None
    e = fetch(prefixes[0]) if '--fetch' in sys.argv else None
    if e is None:
        NET['failed'] += 1
        print('no master count for', keys[0], flush=True)
        return None, None, None
    NET['fetched'] += 1
    EXTRA_D[keys[0]] = e
    save_extra()
    norm({keys[0]: e})
    print('fetched', NET['fetched'], keys[0], flush=True)
    listed = {m[0]: m[2] for m in e['moves']}
    return {c: listed.get(c, 0) for c in cand}, 'fetched', None


def top_rank(prefixes, move):
    """Rank of move among the cached masters moves (1 = most played), or None."""
    for d in (CACHE_D, EXTRA_D):
        for p in prefixes:
            e = d.get(','.join(p))
            if e is not None:
                order = [m[0] for m in sorted(e['moves'], key=lambda m: -m[2])]
                if not order:
                    return 'no master games', '-'
                return (order.index(move) + 1 if move in order else f'>{len(order)}'), order[0]
    return None, None


# ---------- catalog ----------
con = sqlite3.connect('file:' + DB.replace('\\', '/') + '?mode=ro', uri=True)
FAMS = con.execute('select family_id, name, family_side from opening_families order by family_id').fetchall()
ROWS = con.execute('select line_id, family_id, parent_line_id, name, moves_uci, master_games, learnable '
                   'from opening_lines order by family_id, line_id').fetchall()
N_LEARN = sum(1 for r in ROWS if r[6] == 1)
assert len(FAMS) == 101, len(FAMS)
assert N_LEARN == 1466, N_LEARN
assert set(BOOK) == {f[0] for f in FAMS}, set(BOOK) ^ {f[0] for f in FAMS}


class Line:
    def __init__(self, r):
        self.id, self.fid, self.parent, self.name, mv, self.mg, self.learn = r
        self.uci = mv.split() if mv else []
        self.ks, self.sans = replay(self.uci)
        self.idx = {}
        for i, k in enumerate(self.ks):
            self.idx.setdefault(k, i)
        self.final = self.ks[-1]


LINES = [Line(r) for r in ROWS]
FAM = collections.defaultdict(list)
for l in LINES:
    FAM[l.fid].append(l)


# ---------- optional: counts for the Batching walk (not part of a normal run) ----------
# python main_lines.py --fetch-splits "Caro-Kann Defense" "Alekhine Defense"
# For every split of the named families' learnable lines where the opponent
# (the side not learning the family) chooses among two or more catalog moves,
# store the explorer's per-move counts in masters_extra.json when neither the
# masters cache lists every catalog move there nor masters_extra.json already
# holds the position. Then exit without writing the CSV. A normal run reads
# masters_extra.json only where the cache has no answer, so these entries do
# not change its outputs (checked on 2026-12-09: main_lines.csv byte-identical).
if '--fetch-splits' in sys.argv:
    names = sys.argv[sys.argv.index('--fetch-splits') + 1:]
    assert names and set(names) <= {f[1] for f in FAMS}, names
    for fid, name, side in FAMS:
        if name not in names:
            continue
        opp_ply = 0 if side == 'black' else 1  # parity of the plies the opponent plays
        kids = collections.defaultdict(set)
        for l in FAM[fid]:
            if l.learn == 1:
                for i, u in enumerate(l.uci):
                    kids[tuple(l.uci[:i])].add(u)
        for p in sorted(kids, key=lambda p: (len(p), p)):
            if len(p) % 2 != opp_ply or len(kids[p]) < 2:
                continue
            k = ','.join(p)
            listed = {m[0] for m in CACHE_D.get(k, {'moves': []})['moves']}
            if kids[p] <= listed or k in EXTRA_D:
                continue
            e = fetch(list(p))
            if e is None:
                NET['failed'] += 1
                print('failed', name, k, flush=True)
                continue
            NET['fetched'] += 1
            EXTRA_D[k] = e
            save_extra()
            norm({k: e})
            print('fetched', name, k, flush=True)
    print('network:', NET)
    sys.exit(0)


# ---------- the masters walk ----------
def walk(start, alive, prefix, notes, rank_fetch=False):
    """From position `start` (reached by `prefix`), follow the most-played
    master move among the moves the alive learnable lines continue with,
    until one of them ends. Returns the chosen line and the walk's moves."""
    pos, moves = start, list(prefix)
    for _ in range(200):
        alive = [l for l in alive if pos in l.idx]
        assert alive, 'walk lost all lines'
        enders = [l for l in alive if l.final == pos]
        if enders:
            pick = sorted(enders, key=lambda l: (l.uci != moves, l.id))[0]
            more = sorted({l.id for l in alive if l.final != pos})
            if more:
                notes.append(f'stop: walk stopped at line {pick.id}, which other learnable lines continue ({len(more)} lines)')
            if pick.uci != moves:
                notes.append(f'transposition: line {pick.id} reaches the end of the walk by another move order')
            return pick, moves
        nxt = collections.defaultdict(list)
        for l in alive:
            nxt[l.uci[l.idx[pos]]].append(l)
        prefixes = [moves] + sorted({tuple(l.uci[:l.idx[pos]]) for l in alive} - {tuple(moves)})
        prefixes = [list(p) for p in prefixes]
        cand = sorted(nxt)
        if len(cand) == 1:
            m = cand[0]
            rank, top = top_rank(prefixes, m)
            if rank is None and rank_fetch:
                counts(prefixes, [m])
                rank, top = top_rank(prefixes, m)
            if rank not in (None, 1):
                notes.append(f'note: ply {len(moves) + 1}: the only catalog move {m} is masters rank {rank} at that position (top {top})')
        else:
            c, src, _ = counts(prefixes, cand)
            if c is None:
                c = {mv: max(l.mg or 0 for l in nxt[mv]) for mv in cand}
                notes.append(f'masters fallback: ply {len(moves) + 1}, masters count unavailable; fell back to stored master_games of candidate lines')
            elif src != 'cache':
                notes.append(f'cache miss: split at ply {len(moves) + 1} decided by a public explorer answer (masters_extra.json)')
            best = max(c.values())
            tied = sorted(mv for mv in cand if c[mv] == best)
            if len(tied) > 1:
                notes.append(f'tie: ply {len(moves) + 1}, equal master games for {tied}; took the first by UCI')
            m = tied[0]
        l0 = nxt[m][0]
        pos = l0.ks[l0.idx[pos] + 1]
        moves.append(m)
        alive = [l for l in alive if pos in l.idx]
    raise RuntimeError('walk did not end')


def family_start(fid):
    ls = FAM[fid]
    pre = []
    for i in range(min(len(l.uci) for l in ls)):
        mv = {l.uci[i] for l in ls}
        if len(mv) != 1:
            break
        pre.append(mv.pop())
    ks, _ = replay(pre)
    return ks[-1], pre


def follow_book(fid, uci, notes):
    """Learnable line that follows the book line `uci` furthest."""
    bk, _ = replay(uci)
    n = len(uci)
    learn = [l for l in FAM[fid] if l.learn == 1]
    cov = {l.id: max(k for k in range(n + 1) if bk[k] in l.idx) for l in learn}
    K = max(cov.values())
    cand = [l for l in learn if cov[l.id] == K]
    if K == n:
        cls = 'AGREE'
    elif any(l.final == bk[K] for l in cand):
        cls = 'PARTIAL'
    else:
        cls = 'NOT_IN_CATALOG'
    sub = []
    line, _ = walk(bk[K], cand, uci[:K], sub, rank_fetch=True)
    i = line.idx[bk[K]]
    if line.uci[:i] != uci[:K]:
        sub = [x for x in sub if not x.startswith('transposition')]
        notes.append(f'transposition: line {line.id} reaches book ply {K} by another move order')
    notes += sub
    return line, K, n, cls


def pick_rival(rivals, notes):
    """Rival masters play most, decided at each position where rivals diverge."""
    group = list(rivals)
    while len(group) > 1:
        lcp = []
        for i in range(min(len(r['cmp']) for r in group)):
            mv = {r['cmp'][i] for r in group}
            if len(mv) != 1:
                break
            lcp.append(mv.pop())
        by = collections.defaultdict(list)
        for r in group:
            assert len(r['cmp']) > len(lcp), f"rival {r['name']} ends where rivals diverge"
            by[r['cmp'][len(lcp)]].append(r)
        c, src, _ = counts([lcp], sorted(by))
        if c is None:
            notes.append('masters fallback: rival comparison, masters count unavailable; kept the first-listed rival')
            return group[0], None
        shown = ', '.join(f"{by[m][0]['name'] if len(by[m]) == 1 else m}={c[m] if c[m] >= 0 else 'below top 5'}" for m in sorted(by, key=lambda m: -c[m]))
        notes.append(f'note: rival split after {len(lcp)} plies, master games per move: {shown}')
        if src != 'cache':
            notes.append(f'cache miss: rival split after {len(lcp)} plies decided by a public explorer answer (masters_extra.json)')
        best = max(c.values())
        tied = sorted(m for m in by if c[m] == best)
        if len(tied) > 1:
            notes.append(f'tie: rival split, equal master games for {tied}; took the first by UCI')
        group = by[tied[0]]
    return group[0], c


# ---------- run ----------
EARLIER = {}
if os.path.exists(OUT) and '--all' not in sys.argv:
    with open(OUT, encoding='utf-8', newline='') as f:
        EARLIER = {int(r['family_id']): r for r in csv.DictReader(f)}
LEARNABLE = {l.id: l for l in LINES if l.learn == 1}
rows, named = [], []
for fid, fname, side in FAMS:
    old = EARLIER.get(fid)
    if old and int(old['main_line_id']) in LEARNABLE:
        line = LEARNABLE[int(old['main_line_id'])]
        if line.fid == fid and fmt_san(line.sans) == old['main_line_san']:
            rows.append(old)
            continue
    named.append(fid)
    b = BOOK[fid]
    st = b['status']
    notes = []
    learn = [l for l in FAM[fid] if l.learn == 1]
    assert learn, fid
    cov_s = book_san = rival_name = ''
    if st in ('AGREE', 'PARTIAL'):
        rule = 'book'
        uci = san_to_uci(b['san']).split()
        line, K, n, cls = follow_book(fid, uci, notes)
        cov_s, book_san = f'{K}/{n}', b['san']
        if cls != st:
            notes.append(f'status check: research says {st}, catalog now gives {cls}')
        if K < n:
            notes.append(f'partial coverage: catalog follows {K} of {n} book plies')
    elif st == 'DISAGREE':
        rule = 'rival'
        rv = []
        for r in b['rivals']:
            u = san_to_uci(r['san']).split()
            cmp_ = san_to_uci(r['order2']).split() if r.get('order2') else u
            if r.get('order2'):
                assert replay(u)[0][-1] == replay(cmp_)[0][-1], r['name']
            rv.append(dict(name=r['name'], san=r['san'], uci=u, cmp=cmp_))
        win, _ = pick_rival(rv, notes)
        rival_name = win['name']
        best = None
        for u in [win['uci']] + ([win['cmp']] if win['cmp'] != win['uci'] else []):
            sub = []
            res = follow_book(fid, u, sub)
            if best is None or res[1] > best[0][1]:
                best = (res, sub)
        (line, K, n, cls), sub = best
        notes += sub
        cov_s, book_san = f'{K}/{n}', win['san']
        if K < n:
            notes.append(f'partial coverage: catalog follows {K} of {n} plies of the winning rival')
    else:
        rule = 'masters'
        start, pre = family_start(fid)
        line, _ = walk(start, learn, pre, notes)
    own = (len(line.uci) + 1) // 2 if side == 'white' else len(line.uci) // 2
    rows.append(dict(family_id=fid, family_name=fname, family_side=side, status=st, rule_used=rule,
                     rival_chosen=rival_name, book_line_san=book_san,
                     main_line_id=line.id, main_line_name=line.name, main_line_san=fmt_san(line.sans),
                     plies=len(line.uci), own_moves=own, book_plies_covered=cov_s,
                     main_line_master_games=line.mg if line.mg is not None else '',
                     flags=' | '.join(x for x in notes if not x.startswith('note: ')),
                     notes=' | '.join(x[6:] for x in notes if x.startswith('note: '))))


with open(OUT, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)

summary = dict(
    inputs=dict(catalog='backend/catalog_data/catalog.sqlite', catalog_sha256=sha256(DB), families=len(FAMS),
                lines=len(ROWS), learnable_lines=N_LEARN,
                masters_cache='backend/catalog_data/masters.json',
                masters_cache_sha256=sha256(CACHE), masters_cache_positions=len(CACHE_D),
                masters_extra_positions=len(EXTRA_D)),
    network=NET,
    counts_per_rule=dict(collections.Counter(r['rule_used'] for r in rows)),
    counts_per_status=dict(collections.Counter(r['status'] for r in rows)),
    families_per_flag_kind=dict(collections.Counter(
        k for r in rows for k in sorted({x.split(':')[0] for x in r['flags'].split(' | ') if x}))),
    flagged=[dict(family_id=r['family_id'], family_name=r['family_name'], rule_used=r['rule_used'],
                  main_line_id=r['main_line_id'], flags=r['flags']) for r in rows if r['flags']],
)
with open(os.path.join(HERE, 'main_lines_summary.json'), 'w', encoding='utf-8') as f:
    json.dump(summary, f, indent=1, ensure_ascii=False)

assert len(rows) == len(FAMS)
print('named in this run:', len(named), 'families; kept:', len(rows) - len(named))
print('rules:', summary['counts_per_rule'], '| network:', NET, '| flagged families:', len(summary['flagged']))
