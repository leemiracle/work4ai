#!/usr/bin/env python3
"""Assemble KGLAB.tsv from chunk source files (pipe-delimited, 9 fields per line).

chunk source line: slug|depth|in_kglab|kglab_slug|graph_nodes_edges|dw_pages|n_concepts|top3|note
  - empty fields allowed; kglab_slug '=' means same as slug
Reads only; writes /usr-data/data2/aiplus/agent-survey/KGLAB.tsv (overwrite).
"""
import glob
import os
import sys

WORK = '/tmp/kglab_work_20261210'
OUT = '/usr-data/data2/aiplus/agent-survey/KGLAB.tsv'
HEADER = ['slug', 'depth', 'in_kglab', 'kglab_slug', '图谱节点与边', 'DeepWiki 页数', 'ABOUT 概念数', '代表概念', '备注']

wl = {}
order = []
with open(os.path.join(WORK, 'worklist_numbered.tsv'), encoding='utf-8') as f:
    next(f)
    for line in f:
        p = line.rstrip('\n').split('\t')
        wl[p[1]] = p
        order.append(p[1])

rows = {}
dups = []
files = sorted(glob.glob(os.path.join(WORK, 'chunk-*.psv')))
for fn in files:
    with open(fn, encoding='utf-8') as f:
        for ln, line in enumerate(f, 1):
            line = line.rstrip('\n')
            if not line.strip() or line.startswith('#'):
                continue
            parts = line.split('|')
            if len(parts) != 9:
                sys.exit(f'BAD FIELD COUNT {len(parts)} at {fn}:{ln}: {line[:120]}')
            slug, depth, ink, kslug, graph, dw, ncon, top3, note = [x.strip() for x in parts]
            if slug not in wl:
                sys.exit(f'UNKNOWN SLUG at {fn}:{ln}: {slug}')
            if depth != wl[slug][2]:
                sys.exit(f'DEPTH MISMATCH at {fn}:{ln}: {slug} given {depth} expected {wl[slug][2]}')
            if ink not in ('Y', 'N', 'alias'):
                sys.exit(f'BAD in_kglab at {fn}:{ln}: {ink}')
            if kslug == '=':
                kslug = slug
            for v in (slug, depth, ink, kslug, graph, dw, ncon, top3, note):
                if '\t' in v or '\n' in v:
                    sys.exit(f'TAB/NEWLINE in field at {fn}:{ln}')
            if ink == 'N' and (kslug or graph or ncon or top3):
                sys.exit(f'N row with hit fields at {fn}:{ln}')
            if slug in rows:
                dups.append(slug)
            rows[slug] = [slug, depth, ink, kslug, graph, dw, ncon, top3, note]

if dups:
    sys.exit(f'DUP ROWS: {dups}')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('\t'.join(HEADER) + '\n')
    for slug in order:
        if slug in rows:
            f.write('\t'.join(rows[slug]) + '\n')

from collections import Counter
c = Counter(r[2] for r in rows.values())
print(f'chunks={len(files)} rows={len(rows)}/{len(order)} in_kglab={dict(c)}')
print('Y by depth:', dict(Counter(r[1] for r in rows.values() if r[2] == 'Y')))
print('alias by depth:', dict(Counter(r[1] for r in rows.values() if r[2] == 'alias')))
print('N by depth:', dict(Counter(r[1] for r in rows.values() if r[2] == 'N')))
missing = [s for s in order if s not in rows]
print('not yet done:', len(missing), missing[:12])
