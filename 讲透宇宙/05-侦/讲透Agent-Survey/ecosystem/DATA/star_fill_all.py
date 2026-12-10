#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""补齐全部未知 star（210 仓）。通道：search API 多 user: 打包（≤5 org/请求，匿名 10/min 匀速）
+ 散仓 repos API 兜底。幂等：star-fill.tsv 已有 slug 跳过。输出 star-fill.tsv: slug\\tstars"""
import json, os, sys, time, urllib.request, urllib.parse, collections

HERE = os.path.dirname(os.path.abspath(__file__))
SCORED = os.path.join(HERE, 'repos-scored.tsv')
OUT = os.path.join(HERE, 'star-fill.tsv')
UA = {'User-Agent': 'star-fill', 'Accept': 'application/vnd.github+json'}

# 直连 opener：禁环境代理（clash 对 api.github.com 抖动是 ERR 主因，19:4x 实证 LEMA curl 直连 OK 而 urllib 走代理失败）
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with OPENER.open(req, timeout=25) as r:
                return json.load(r)
        except Exception as e:
            if i == tries - 1:
                print(f'ERR {url}: {e}', file=sys.stderr); return None
            time.sleep(8)

# 1) 未知 slug 清单
unknown = []
for line in open(SCORED, encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if p[0] == 'path': continue
    if p[5] in ('', '?') and p[13] == 'github.com':
        unknown.append(p[1])
byorg = collections.defaultdict(list)
for s in unknown:
    byorg[s.split('/')[0]].append(s)
print(f'unknown {len(unknown)} slugs / {len(byorg)} orgs', file=sys.stderr)

done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        q = line.split('\t')
        if len(q) == 2 and not q[1].startswith('ERR'):
            done.add(q[0]); done.add(q[1].strip() and q[0] or q[0])
# 简化: 重读精确
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        q = line.rstrip('\n').split('\t')
        if len(q) == 2 and not q[1].startswith('ERR'): done.add(q[0])
todo = [s for s in unknown if s not in done]
print(f'todo {len(todo)}', file=sys.stderr)

found = {}
big = [o for o, v in byorg.items() if len(v) >= 10]   # microsoft / openJiuwen-ai
small_orgs = sorted(o for o, v in byorg.items() if len(v) < 10)

with open(OUT, 'a') as f:
    def write(s, st):
        f.write(f'{s}\t{st}\n'); f.flush(); found[s] = st
    # 2) 大 org: search user:X 翻页
    for org in big:
        page = 1
        while page <= 5:
            q = urllib.parse.quote(f'user:{org}')
            d = get(f'https://api.github.com/search/repositories?q={q}&per_page=100&page={page}')
            if not d or not d.get('items'): break
            for it in d['items']:
                fn = it['full_name']
                if fn in todo: write(fn, it['stargazers_count'])
            if len(d['items']) < 100: break
            page += 1; time.sleep(6.5)
        time.sleep(6.5)
    # 3) 小 org: 5 org/请求打包
    for i in range(0, len(small_orgs), 5):
        grp = small_orgs[i:i+5]
        q = urllib.parse.quote(' '.join(f'user:{o}' for o in grp))
        d = get(f'https://api.github.com/search/repositories?q={q}&per_page=100')
        if d and d.get('items'):
            for it in d['items']:
                fn = it['full_name']
                if fn in todo: write(fn, it['stargazers_count'])
        time.sleep(6.5)
    # 4) 兜底: 仍缺的逐仓 repos API
    miss = [s for s in todo if s not in found]
    print(f'search 后仍缺 {len(miss)}，走 repos API', file=sys.stderr)
    for s in miss:
        d = get(f'https://api.github.com/repos/{s}')
        if d and 'stargazers_count' in d: write(s, d['stargazers_count'])
        else: f.write(f'{s}\tERR\n'); f.flush()
        time.sleep(6.5)
    print(f'DONE found={len(found)}/{len(todo)}', file=sys.stderr)
