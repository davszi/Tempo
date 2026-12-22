"""Apply the proposed catalog rebuild rules to the seed catalog (read-only).

Per family: trim a learnable line's trailing opponent move; merge lines that
then repeat or start another line; give lines the same parent when they reach
the same position; add a heading where lines branch and no stored line ends.

Usage, from the repository root:
    python docs/topics/catalog-data/evidence/rebuild-analysis/rebuild.py backend/tempo_demo.sqlite
Writes, next to this script: cards.json (every line left after trim and merge,
with its moves, for the masters lookups), rebuild.json (counts per family and
for the catalog) and trees.json (the Caro-Kann and Scotch trees before and
after, as data for the page's drawings). An optional second argument is a
suffix for the three output names; a third argument `split` merges a
line only when its end is reached by the same moves or in case 1, 2 or 3a of
CR6, never in case 3b alone (both added 2026-12-08 for build_final.py).
"""
import json
import os
import sqlite3
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from board import replay, movetext, short_name as short, case  # noqa: E402

DRAW = ["Caro-Kann Defense", "Scotch Game"]
MIN = 5
OUT = sys.argv[2] if len(sys.argv) > 2 else ''
SPLIT = len(sys.argv) > 3 and sys.argv[3] == 'split'

db = sqlite3.connect(f'file:{sys.argv[1]}?mode=ro', uri=True)
fams = {f: (n, s) for f, n, s in db.execute('SELECT family_id, name, family_side FROM opening_families')}
L = {}
for lid, fid, par, name, mv in db.execute('SELECT line_id, family_id, parent_line_id, name, moves_uci FROM opening_lines'):
    L[lid] = dict(id=lid, fam=fid, par=par, name=name, mv=mv.split())
kids = defaultdict(list)
for l in L.values():
    if l['par']:
        kids[l['par']].append(l['id'])
for l in L.values():
    l['leaf'] = l['id'] not in kids
    l['san'], l['keys'] = replay(l['mv'])
EXPORT = []


def process(fid):
    side = fams[fid][1]; off = 0 if side == 'white' else 1
    own = lambda n: sum(1 for i in range(n) if i % 2 == off)
    ls = sorted((l for l in L.values() if l['fam'] == fid), key=lambda l: l['mv'])
    leaves = [l for l in ls if l['leaf']]
    for l in leaves:
        n = len(l['mv'])
        while n and (n - 1) % 2 != off: n -= 1
        l['t'] = n
    # A line is covered when its (trimmed) end position lies inside a longer kept line of the
    # family, whatever the move order. Longest lines are decided first, so a line is only ever
    # covered by a line that stays; ties go to the alphabetically first move list.
    covered = {}
    inside = defaultdict(list)
    for l in sorted(leaves, key=lambda l: (-l['t'], l['mv'])):
        end = l['keys'][l['t']]
        cands = inside.get(end, [])
        if SPLIT:
            mine = l['mv'][:l['t']]
            cands = [(o, i) for o, i in cands if o['mv'][:i] == mine or case(mine, o['mv'][:i], off) != '3b']
        if cands:
            covered[l['id']] = cands[0][0]
            continue
        for i, k in enumerate(l['keys'][1:l['t']], 1):
            inside[k].append((l, i))
    active = [l for l in leaves if l['id'] not in covered]
    cnt = Counter(); preds = defaultdict(set); info = {}; ply = {'S': 0}
    for l in active:
        for i in range(l['t']):
            e = (l['keys'][i], l['keys'][i + 1])
            cnt[e] += 1; preds[e[1]].add(e[0]); info.setdefault(e, (l, i)); ply[e[1]] = i + 1
    # Parent of a position: the predecessor most lines come through; ties go to the
    # alphabetically first move order, so the result does not depend on set ordering.
    def route(p, q):
        line, i = info[(p, q)]
        return ' '.join(line['mv'][:i + 1])
    par = {q: min(ps, key=lambda p: (-cnt[(p, q)], route(p, q))) for q, ps in preds.items()}
    leaf_end = {l['keys'][l['t']] for l in active}
    ch = defaultdict(list)
    for q, p in par.items(): ch[p].append(q)
    # a position whose onward route was re-parented elsewhere is a dead end: prune it
    changed = True
    while changed:
        changed = False
        for p in list(ch):
            for q in list(ch[p]):
                if not ch.get(q) and q not in leaf_end:
                    ch[p].remove(q); changed = True
    def canon(q):
        path = []
        while q != 'S': path.append(q); q = par[q]
        return set(path) | {'S'}
    alt = {}
    for q, ps in preds.items():
        if len(ps) > 1:
            cp = canon(q); notes = []
            for p in sorted(ps - {par[q]}, key=lambda p: route(p, q)):
                l, i = info[(p, q)]
                j = max(k for k in range(i + 1) if l['keys'][k] in cp)
                notes.append(movetext(l['san'], j, i + 1))
            alt[q] = notes
    ends = defaultdict(list)
    for l in ls:
        k = l['keys'][l['t']] if l['leaf'] else l['keys'][len(l['mv'])]
        if k in ply: ends[k].append(l)
    kept = lambda q: q == 'S' or len(ch[q]) != 1

    def edge_moves(a, bq):
        chain = []; q = bq
        while q != a: chain.append(q); q = par[q]
        chain.reverse()
        l, i = info[(par[chain[0]], chain[0])]
        # canonical moves along the chain
        sans = []
        for q in chain:
            l2, i2 = info[(par[q], q)]; sans.append((i2, l2['san'][i2]))
        out = []
        for k, (i2, s) in enumerate(sans):
            n = i2 // 2 + 1
            out.append(f'{n}.{s}' if i2 % 2 == 0 else (f'{n}…{s}' if k == 0 else s))
        return ' '.join(out), chain

    status = {}
    def build(a):
        node = dict(key=a, children=[])
        for c in sorted(ch[a], key=lambda q: -len(subtree_leaves(q))):
            q = c
            while not kept(q): q = ch[q][0]
            moves, chain = edge_moves(a, q)
            child = build(q)
            child['moves'] = moves
            child['via'] = [l for k in chain[:-1] for l in ends.get(k, [])]
            child['alt'] = [n for k in chain for n in alt.get(k, [])]
            node['children'].append(child)
        return node
    memo = {}
    def subtree_leaves(q):
        if q not in memo:
            memo[q] = [q] if not ch[q] else [x for c in ch[q] for x in subtree_leaves(c)]
        return memo[q]
    root = build('S')
    while len(root['children']) == 1 and root['children'][0]['children']:
        c = root['children'][0]; c['moves'] = (root.get('moves', '') + ' ' + c['moves']).strip(); root = c
    root['is_root'] = True

    # name nodes, decide leaf statuses
    cards = []; new_heads = 0
    def finish(n, parent_label):
        here = ends.get(n['key'], [])
        if not n['children']:
            prim = sorted([l for l in here if l['leaf'] and l['id'] not in covered] or [l for l in here if l['leaf']], key=lambda l: (len(l['mv']), l['id']))
            p = prim[0]
            n['line'] = p; n['own'] = own(ply[n['key']])
            n['aliases'] = [l for l in prim[1:] + n.get('via', []) if l['leaf']]
            st = 'short' if n['own'] < MIN else ('trim' if p['t'] < len(p['mv']) else 'keep')
            status[p['id']] = (st, None)
            for a in n['aliases']: status[a['id']] = ('merge', short(p['name']))
            n['label'] = short(p['name']); cards.append(n)
            EXPORT.append(dict(fam=fams[fid][0], side=side, line_id=p['id'], name=p['name'], own=n['own'],
                               moves=p['mv'][:ply[n['key']]] if p['keys'][p['t']] == n['key'] else p['mv'][:p['t']],
                               aliases=[a['name'] for a in n['aliases']]))
        else:
            heads = [l for l in here if not l['leaf']] + [l for l in n.get('via', []) if not l['leaf']]
            n['aliases'] = [l for l in here + n.get('via', []) if l['leaf']]
            if n.get('is_root'):
                n['label'] = fams[fid][0]; n['new'] = False
            elif heads:
                n['label'] = short(sorted(heads, key=lambda l: len(l['mv']))[-1]['name']); n['new'] = False
            else:
                sub = set(subtree_leaves(n['key']))
                desc = [short(L_['name']).replace(',', '').split() for L_ in active if L_['keys'][L_['t']] in sub]
                com = []
                for ws in zip(*desc):
                    if len(set(ws)) > 1: break
                    com.append(ws[0])
                lab = ' '.join(com)
                if not lab or lab == parent_label:
                    i = ply[n['key']] - 1; l_, _ = info[(par[n['key']], n['key'])]
                    lab = 'after ' + (f'{i // 2 + 1}.' if i % 2 == 0 else f'{i // 2 + 1}…') + l_['san'][i]
                n['label'] = lab
                n['new'] = True
            for c in n['children']: finish(c, n['label'])
            # merged leaf lines whose end is this heading: covered by the lines below
            first_leaf = n
            while first_leaf['children']: first_leaf = first_leaf['children'][0]
            for a in n['aliases']:
                status[a['id']] = ('merge', 'lines under ' + n['label'])
        if parent_label and n['label'].startswith(parent_label + ', '):
            n['label'] = n['label'][len(parent_label) + 2:]
    finish(root, None)
    def count_new(n):
        return (1 if n.get('new') else 0) + sum(count_new(c) for c in n['children'])
    for lid, o in covered.items(): status[lid] = ('merge', short(o['name']))
    for l in leaves: status.setdefault(l['id'], ('merge', '?'))
    c = Counter(s for s, _ in status.values())
    stats = dict(before=len(leaves), roots_before=sum(1 for l in ls if not l['par']),
                 merged=c['merge'], after=len(cards), short=sum(1 for n in cards if n['own'] < MIN),
                 transp=len(alt), new_heads=count_new(root), trimmed=c['trim'])
    stats['after_min'] = stats['after'] - stats['short']
    return root, status, stats, ls, own



def before_tree(fid, status, ls, own):
    by = {l['id']: l for l in ls}
    ch = defaultdict(list)
    for l in ls: ch[l['par']].append(l)
    def mk(l, plen):
        n = dict(label=short(l['name']), moves=movetext(l['san'], plen, len(l['mv'])), children=[], full_name=l['name'], full_moves=movetext(l['san'], 0, len(l['mv'])))
        if l['leaf']:
            st, into = status[l['id']]
            n['st'] = st; n['own'] = own(len(l['mv']))
            n['cut'] = len(l['mv']) - l['t'] == 1 and st != 'keep'
            n['line_id'] = l['id']
            if st == 'merge': n['merged_into'] = into
        else:
            kids_ = sorted(ch[l['id']], key=lambda c: c['mv'])
            n['children'] = [mk(c, len(l['mv'])) for c in kids_]
        return n
    roots = sorted(ch[None], key=lambda l: l['mv'])
    # family node at the longest prefix shared by every root
    k = min(len(l['mv']) for l in roots)
    while k and len({tuple(l['mv'][:k]) for l in roots}) > 1: k -= 1
    r0 = roots[0]
    root = dict(label=fams[fid][0], moves=movetext(r0['san'], 0, k), children=[mk(l, k) for l in roots], is_root=True, roots=len(roots))
    return root


def after_tree(root):
    def conv(n):
        m = dict(label=n['label'], moves=n.get('moves', ''), new=n.get('new'), is_root=n.get('is_root'),
                 also_via=n.get('alt', []), children=[conv(c) for c in n['children']])
        al = [short(a['name']) for a in n.get('aliases', [])]
        m['also_names'] = al
        if not n['children']:
            m['own'] = n['own']; m['line_id'] = n['line']['id']
        return m
    return conv(root)



def json_tree(n):
    """Keep only what the drawings need."""
    keep = ('label', 'moves', 'full_name', 'full_moves', 'line_id', 'st', 'merged_into', 'own', 'cut', 'new',
            'is_root', 'roots', 'also_via', 'also_names')
    out = {k: n[k] for k in keep if k in n and n[k] not in (None, [], False)}
    out['children'] = [json_tree(c) for c in n['children']]
    return out


ROOTS = {}
for fid_ in fams:
    mvs = [l['mv'] for l in L.values() if l['fam'] == fid_]
    k = min(map(len, mvs))
    while k and len({tuple(m[:k]) for m in mvs}) > 1:
        k -= 1
    ROOTS[fams[fid_][0]] = mvs[0][:k]
tot = Counter(); per_family = {}; trees = {}
for fid in fams:
    root, status, stats, ls, own = process(fid)
    for k, v in stats.items():
        tot[k] += v
    per_family[fams[fid][0]] = dict(side=fams[fid][1], **stats)
    if fams[fid][0] in DRAW:
        trees[fams[fid][0]] = dict(side=fams[fid][1], before=json_tree(before_tree(fid, status, ls, own)),
                                   after=json_tree(after_tree(root)))
MEANING = dict(before='learnable lines now', roots_before='lines without a parent now', merged='lines merged away',
               trimmed='kept lines that lose their last move', after='lines after trim and merge',
               short='of those, under 5 own moves', after_min='of those, at least 5 own moves',
               transp='positions reached by two move orders', new_heads='new headings')
json.dump(dict(cards=EXPORT, roots=ROOTS), open(os.path.join(HERE, f'cards{OUT}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(dict(source=sys.argv[1], min_own_moves=MIN, meaning=MEANING, catalog=dict(tot), families=per_family),
          open(os.path.join(HERE, f'rebuild{OUT}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(trees, open(os.path.join(HERE, f'trees{OUT}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('catalog', dict(tot))
for n in DRAW:
    print(n, per_family[n])
print('lines exported', len(EXPORT))
