#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""补齐 ars2 轮新仓 star（HKUDS/prompt/ghidra）。匿名核心 API 60/hr，30 仓 6.5s 匀速。
幂等：已有结果跳过。输出 star-ars2.tsv: slug\\tstars"""
import json, time, urllib.request, os, sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'star-ars2.tsv')
SLUGS = []
for n in ['AI-Researcher','AI-Trader','AgentPilot','AgentSpace','Auto-Deep-Research','AutoSwarm',
          'ClawTeam','ClawWork','CLI-Anything','DeepCode','DeepTutor','FastCode','LightRAG',
          'MiniRAG','OpenHarness','Paper2Slides','PhoneCLI','RAG-Anything','ViMax','Vibe-Trading',
          'VideoAgent','VideoRAG','nanobot']:
    SLUGS.append(f'HKUDS/{n}')
SLUGS += ['elder-plinius/CL4R1T4S','f/prompts.chat','jujumilk3/leaked-system-prompts',
          'asgeirtj/system_prompts_leaks','NationalSecurityAgency/ghidra',
          'NVIDIA/When2Call','NVIDIA/halos-outside-in-safety','allenai/asta-bench-leaderboard',
          'allenai/panda','microsoft/dstoolkit-mlops-v2']

done = {}
if os.path.exists(OUT):
    for line in open(OUT):
        p = line.split('\t')
        if len(p) == 2: done[p[0]] = p[1].strip()

with open(OUT, 'a') as f:
    for s in SLUGS:
        if s in done:
            print(f'skip {s}', file=sys.stderr); continue
        url = f'https://api.github.com/repos/{s}'
        req = urllib.request.Request(url, headers={'User-Agent': 'star-fetch', 'Accept': 'application/vnd.github+json'})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                st = json.load(r).get('stargazers_count', -1)
            f.write(f'{s}\t{st}\n'); f.flush()
            print(f'{s} -> {st}', file=sys.stderr)
        except Exception as e:
            f.write(f'{s}\tERR:{e}\n'); f.flush()
            print(f'{s} ERR {e}', file=sys.stderr)
        time.sleep(6.5)
print('DONE', file=sys.stderr)
