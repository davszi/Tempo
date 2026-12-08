"""Recompute parents and headings on the lines the accepted rules keep (2026-12-08).

CR10 says headings are computed again after CR12 to CR14 drop or extend
lines. This takes the learnable lines of extend_online_floor0.05_drop_split.csv
(the case split of CR6, the mixed CR12 at 5% with jokes at 10%, CR13 with
the online fallback, lines that cannot reach 5 own moves dropped, CR14),
each with its moves after extension, and writes a temporary catalog with
them and the seed's heading rows whose moves start at least one of them.
Each row's parent is the longest row of its family whose moves it starts
with, so every heading row kept has a row below it and only the learnable
lines are leaves. rebuild.py then runs on that catalog with the suffix
_final and the case split of CR6: its trim and merge find nothing more to do except lines that an
extension made redundant, and it computes position parents (CR9) and
headings (CR10) as for the seed.

Run from the repository root after extend_online.py 0.05 drop _split:
    python docs/topics/catalog-data/evidence/rebuild-analysis/build_final.py backend/tempo_demo.sqlite
Writes cards_final.json, rebuild_final.json, trees_final.json and
final_summary.json (every count from today's catalog to the rebuilt one, for
the catalog and for the Caro-Kann and the Scotch); the temporary catalog is
deleted. The tree step makes a case-3b line whose end
lies on another learnable line's route an inner node or a duplicate of
that line's end; the owner decided on 2026-12-08 to keep such lines
learnable, so they are added back to cards_final.json with
"inner_transposition": the line whose route reaches their end.
"""
import csv
import os
import sqlite3
import subprocess
import sys
import tempfile
import json
from collections import Counter

from board import replay, case

HERE = os.path.dirname(os.path.abspath(__file__))
# A second argument, such as _notraps, reads the outputs of that variant and adds it to every
# output name (2026-12-08).
V = sys.argv[2] if len(sys.argv) > 2 else ''


def main():
    seed = sqlite3.connect(f'file:{sys.argv[1]}?mode=ro', uri=True)
    fam_id = {n: f for f, n, _ in seed.execute('SELECT family_id, name, family_side FROM opening_families')}
    seed_rows = list(seed.execute('SELECT line_id, family_id, parent_line_id, name, eco, moves_uci FROM opening_lines'))
    has_child = {p for _, _, p, _, _, _ in seed_rows if p}
    final = [r for r in csv.DictReader(open(os.path.join(HERE, f'extend_online_floor0.05_drop_split{V}.csv'), encoding='utf-8'))
             if r['outcome'] in ('keep', 'extend')]
    eco = {lid: e for lid, _, _, _, e, _ in seed_rows}
    rows = {}
    for r in final:
        rows[int(r['line_id'])] = dict(fam=fam_id[r['family']], name=r['name'], eco=eco[int(r['line_id'])], mv=r['moves'].split())
    learn_moves = {(v['fam'], tuple(v['mv'])) for v in rows.values()}
    by_fam = {}
    for v in rows.values():
        by_fam.setdefault(v['fam'], []).append(v['mv'])
    for lid, fid, _, name, e, mv in seed_rows:
        mv = mv.split()
        if lid in has_child and lid not in rows and (fid, tuple(mv)) not in learn_moves \
                and any(m[:len(mv)] == mv and len(m) > len(mv) for m in by_fam.get(fid, [])):
            rows[lid] = dict(fam=fid, name=name, eco=e, mv=mv)

    def parent(lid):
        v = rows[lid]
        best = None
        for o, w in rows.items():
            if o != lid and w['fam'] == v['fam'] and len(w['mv']) < len(v['mv']) and v['mv'][:len(w['mv'])] == w['mv']:
                if best is None or len(w['mv']) > len(rows[best]['mv']):
                    best = o
        return best

    # moves_uci is not unique here: trimming within a family (CR2) can give two lines of
    # different families the same moves, which CR16 forbids; they are counted, not resolved.
    seen = {}
    clashes = []
    for lid, v in sorted(rows.items()):
        k = ' '.join(v['mv'])
        if k in seen:
            clashes.append((seen[k], lid))
        seen.setdefault(k, lid)
    print('rows sharing moves with a row of another family:', clashes, flush=True)
    tmp = tempfile.mkdtemp()
    path = os.path.join(tmp, 'final.sqlite')
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE opening_families (family_id INTEGER PRIMARY KEY, name TEXT, family_side TEXT)')
    db.execute('CREATE TABLE opening_lines (line_id INTEGER PRIMARY KEY, family_id INTEGER, parent_line_id INTEGER, '
               'name TEXT, eco TEXT, moves_uci TEXT)')
    used = {v['fam'] for v in rows.values()}
    families = list(seed.execute('SELECT family_id, name, family_side FROM opening_families'))
    print('families with no learnable line left:', [n for f, n, _ in families if f not in used], flush=True)
    db.executemany('INSERT INTO opening_families VALUES (?, ?, ?)', [f for f in families if f[0] in used])
    db.executemany('INSERT INTO opening_lines VALUES (?, ?, ?, ?, ?, ?)',
                   [(lid, v['fam'], parent(lid), v['name'], v['eco'], ' '.join(v['mv'])) for lid, v in sorted(rows.items())])
    db.commit()
    db.close()
    heads = len(rows) - len(final)
    print(len(final), 'learnable lines and', heads, 'seed headings written', flush=True)
    try:
        subprocess.run([sys.executable, os.path.join(HERE, 'rebuild.py'), path, '_final' + V, 'split'], check=True)
    finally:
        os.remove(path)
        os.rmdir(tmp)
    stats = os.path.join(HERE, f'rebuild_final{V}.json')
    data = json.load(open(stats, encoding='utf-8'))
    data['source'] = 'temporary catalog written by build_final.py'
    with open(stats, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    keep_3b(final)
    summarize()


def keep_3b(final):
    out = os.path.join(HERE, f'cards_final{V}.json')
    data = json.load(open(out, encoding='utf-8'))
    kept = {c['line_id'] for c in data['cards']}
    by_fam = {}
    for r in final:
        by_fam.setdefault(r['family'], []).append(r)
    added = []
    for r in sorted(final, key=lambda r: int(r['line_id'])):
        if int(r['line_id']) in kept:
            continue
        mv, off = r['moves'].split(), 0 if r['side'] == 'white' else 1
        end = replay(mv)[1][-1]
        for o in sorted(by_fam[r['family']], key=lambda o: int(o['line_id'])):
            if o is r or int(o['line_id']) not in kept:
                continue
            om = o['moves'].split()
            keys = replay(om)[1]
            if end in keys[1:]:
                i = keys.index(end)
                if om[:i] != mv and case(mv, om[:i], off) == '3b':
                    added.append(dict(fam=r['family'], side=r['side'], line_id=int(r['line_id']), name=r['name'],
                                      own=int(r['own_after']), moves=mv, aliases=[], inner_transposition=int(o['line_id'])))
                break
    data['cards'] += added
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    print('case-3b lines kept learnable:', len(added), '; learnable lines:', len(data['cards']), flush=True)



def summarize():
    rd = lambda n: json.load(open(os.path.join(HERE, n), encoding='utf-8'))  # noqa: E731
    seed, final_stats, findings = rd('rebuild.json'), rd(f'rebuild_final{V}.json'), rd('findings.json')
    cards_split = rd('cards_split.json')['cards']
    dec = {int(r['line_id']): r for r in csv.DictReader(open(os.path.join(HERE, 'decisions_split.csv'), encoding='utf-8'))}
    mixed = {int(r['line_id']): r for r in csv.DictReader(open(os.path.join(HERE, f'mixed_rule_split{V}.csv'), encoding='utf-8'))}
    ext = {int(r['line_id']): r for r in csv.DictReader(open(os.path.join(HERE, f'extend_online_floor0.05_drop_split{V}.csv'), encoding='utf-8'))}
    cards = rd(f'cards_final{V}.json')['cards']

    def scope(fam):
        inside = (lambda f: True) if fam is None else (lambda f: f == fam)
        ids = [c['line_id'] for c in cards_split if inside(c['fam'])]
        s = dict(before=seed['catalog']['before'] if fam is None else seed['families'][fam]['before'],
                 roots=seed['catalog']['roots_before'] if fam is None else seed['families'][fam]['roots_before'])
        s['after_trim'] = len(ids)
        s['merged_trim'] = s['before'] - s['after_trim']
        c = dict(protected=0, keep=0, extend=0, drop_joke=0, drop_short=0, drop_rare=0)
        for i in ids:
            o = mixed[i]['joke_0.1']
            if dec[i]['decision'] == 'keep (protected: online trap)' and not V:
                c['protected'] += 1
            elif o == 'drop':
                c['drop_joke' if dec[i]['joke'] == '1' else 'drop_short' if int(dec[i]['own_moves']) < 5 else 'drop_rare'] += 1
            else:
                c[o] += 1
        s.update(c)
        e = [ext[i] for i in ids]
        s['extended'] = sum(1 for r in e if r['outcome'] == 'extend' or r['outcome'].startswith('merge'))
        s['extended_online'] = sum(1 for r in e if int(r['steps_online']) and (r['outcome'] == 'extend' or r['outcome'].startswith('merge')))
        s['drop_floor'] = sum(1 for r in e if r['outcome'] == 'drop (cannot reach the floor)')
        s['merged_ext'] = sum(1 for r in e if r['outcome'].startswith('merge'))
        learn = [x for x in cards if inside(x['fam'])]
        s['learnable_before_tree'] = sum(1 for r in e if r['outcome'] in ('keep', 'extend'))
        s['kept_3b'] = sum(1 for x in learn if 'inner_transposition' in x)
        s['merged_tree'] = s['learnable_before_tree'] - len(learn)
        s['learnable'] = len(learn)
        own = sorted(x['own'] for x in learn)
        s['median'] = own[len(own) // 2]
        s['under_5'] = sum(1 for x in own if x < 5)
        st = final_stats['catalog'] if fam is None else final_stats['families'][fam]
        s['new_heads'], s['transp'] = st['new_heads'], st['transp']
        assert s['after_trim'] == s['protected'] + s['keep'] + s['extend'] + s['drop_joke'] + s['drop_short'] + s['drop_rare']
        assert s['extend'] == s['extended'] + s['drop_floor']
        assert s['learnable'] == s['after_trim'] - s['drop_joke'] - s['drop_short'] - s['drop_rare'] - s['drop_floor']             - s['merged_ext'] - s['merged_tree']
        return s

    fams_all = {c['fam'] for c in cards_split}
    out = dict(catalog=scope(None), families={f: scope(f) for f in ('Caro-Kann Defense', 'Scotch Game')},
               families_before=findings['families'], families_after=len({x['fam'] for x in cards}),
               families_dropped=sorted(fams_all - {x['fam'] for x in cards}),
               learnable_by_own_moves=dict(sorted(Counter(x['own'] for x in cards).items())))
    with open(os.path.join(HERE, f'final_summary{V}.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1), flush=True)


if __name__ == '__main__':
    main()
