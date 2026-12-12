#!/usr/bin/env python
"""Audit dump v2: summary + every inner line anchor in the summary with the referenced source line(s).
usage: dump2.py <repo> <part.json> [--maxsrc N] [--only substr] [--nohead]
"""
import sys, json, re, os
repo, part = sys.argv[1], sys.argv[2]
maxsrc = 10; only = None; nohead = False
args = sys.argv[3:]
if '--maxsrc' in args: maxsrc = int(args[args.index('--maxsrc')+1])
if '--only' in args: only = args[args.index('--only')+1]
if '--nohead' in args: nohead = True
ENDS = '--ends' in args
IDENT = re.compile(r'[A-Za-z_][A-Za-z0-9_]*')
ANCH = re.compile(r'(?<![A-Za-z0-9_])L(\d+)(?:-(\d+))?')
def code_like(t):
    return len(t) >= 4 and (('_' in t) or (re.search(r'[a-z]', t) and re.search(r'[A-Z]', t[1:])) or t.isupper()) and not re.match(r'^L\d', t)
cache = {}
def lines(rel):
    if rel not in cache:
        cache[rel] = open(os.path.join(repo, rel), encoding='utf-8', errors='replace').read().split('\n')
    return cache[rel]
d = json.load(open(part, encoding='utf-8'))
FL = ('file:', 'config:', 'document:', 'service:')
for n in d['nodes']:
    if only and only not in n['id']: continue
    fp = n['filePath']; ls = lines(fp)
    lr = n.get('lineRange')
    print('=' * 100)
    print(f"[{n['type']}] …{n['id'].split(':')[-1]}  {fp.split('/')[-1]}:{lr[0] if lr else ''}-{lr[1] if lr else ''}")
    print('  S:', n['summary'])
    # inner anchors: all L-anchors; show referenced lines (truncate)
    seen = set()
    for m in ANCH.finditer(n['summary']):
        a = int(m.group(1)); b = int(m.group(2)) if m.group(2) else a
        key = (a, b)
        if key in seen or lr and a == lr[0] and b == lr[1]: continue
        seen.add(key)
        ctx_l = n['summary'][max(0, m.start()-28):m.start()]
        if b - a > 12:
            print(f"  ⚑ …{ctx_l}L{a}-{b}  (span {b-a+1} lines)")
            continue
        ks = [a, b] if (b > a and ENDS) else list(range(a, b + 1))
        for k in ks:
            tag = f"L{a}-{b}" if (b > a and ENDS) else f"L{k}"
            if 1 <= k <= len(ls):
                print(f"  ⚑ …{ctx_l}{tag} → {k}| {ls[k-1].strip()[:150]}")
            else:
                print(f"  ⚑ …{ctx_l}{tag} → OUT OF FILE (len {len(ls)})")
    if n['id'].startswith(FL) or nohead: continue
    a0, b0 = int(lr[0]), int(lr[1])
    src = ls[a0-1:b0]
    head = []
    for i, l in enumerate(src):
        s = l.rstrip()
        if not s.strip(): continue
        if len(head) >= maxsrc: break
        head.append(f"{a0+i:5d}| {s[:150]}")
    print('\n'.join('  ' + h for h in head))
    rng = '\n'.join(src)
    abs_ = [t for t in dict.fromkeys(IDENT.findall(n['summary'])) if code_like(t) and re.search(r'\b' + re.escape(t) + r'\b', rng) is None]
    if abs_: print('  ⚠ identifiers in summary but NOT in node range:', ', '.join(abs_))
