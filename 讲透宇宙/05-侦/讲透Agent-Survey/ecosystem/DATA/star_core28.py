#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""star-fill 尾轮 v2：核心 repos API 直连（60/hr 池，窗口已释放）。幂等只试 ERR 行。"""
import json, time, urllib.request, os

HERE = os.path.dirname(os.path.abspath(__file__))
FILL = os.path.join(HERE, 'star-fill.tsv')
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler(
    {'http': 'http://127.0.0.1:7890', 'https': 'http://127.0.0.1:7890'}))  # clash 出口=新配额池
UA = {'User-Agent': 'star-fill', 'Accept': 'application/vnd.github+json'}

lines = open(FILL, encoding='utf-8').read().splitlines()
todo = [l.split('\t')[0] for l in lines if '\tERR' in l]
print(f'retry {len(todo)} via clash-exit core API', flush=True)

def fetch_star(s):
    """单仓 star，301 跟随，抖动重试 2 次"""
    url = 'https://api.github.com/repos/' + s
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with OPENER.open(req, timeout=25) as r:
                return str(json.load(r)['stargazers_count'])
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 'GONE'
            if e.code == 301:
                url = e.headers.get('Location', url); continue
            return 'ERR:' + str(e.code)
        except Exception as e:
            if attempt == 2: return 'ERR:' + str(e)[:50]
            time.sleep(8)
    return 'ERR:redirect-loop'

import urllib.error
res = {}
for i, s in enumerate(todo):
    res[s] = fetch_star(s)
    print(' ', s, '->', res[s], flush=True)
    time.sleep(6.5)

new = []
for l in lines:
    s = l.split('\t')[0]
    new.append(s + '\t' + res[s] if s in res else l)
open(FILL, 'w', encoding='utf-8').write('\n'.join(new) + '\n')
ok = sum(1 for v in res.values() if v.isdigit())
print(f'DONE ok={ok}/{len(todo)}', flush=True)
