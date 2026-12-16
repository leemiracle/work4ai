#!/usr/bin/env python3
"""ai-10k star 补抓（ungh.cc 免限额通道，纯 curl/python 零 LLM token）
输入: ../ai-universe.tsv 中 stars_known 为空的 slug（core 优先）
输出: stars-au.tsv (slug<TAB>stars<TAB>pushedAt) · stars-au-miss.txt · stars-au.log
断点续跑：已有 slug 跳过。6 线程。"""
import json, subprocess, threading, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).parent
TODO_SRC = HERE / "ai-universe.tsv"
OUT = HERE / "stars-au.tsv"
MISS = HERE / "stars-au-miss.txt"
LOG = HERE / "stars-au.log"

def log(msg):
    with open(LOG, "a") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {msg}\n")

# 待抓清单：stars_known 空，core 信号优先
todo, done = [], set()
if OUT.exists():
    for line in OUT.open():
        c = line.rstrip("\n").split("\t")
        if len(c) >= 2 and c[1].isdigit():
            done.add(c[0])
with TODO_SRC.open() as f:
    next(f)
    for line in f:
        c = line.rstrip("\n").split("\t")
        if len(c) >= 5 and c[2] == "":
            if c[0] not in done:
                todo.append((c[0], c[4]))
todo.sort(key=lambda x: (0 if "core" in x[1] else 1,))
log(f"start: 待抓 {len(todo)} (已有 {len(done)})")
misses = []
lock = threading.Lock()
n = [0]

def fetch(slug):
    for attempt in range(3):
        r = subprocess.run(["curl", "-sL", "--max-time", "20", f"https://ungh.cc/repos/{slug}"],
                           capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
            if "repo" in d and d["repo"].get("stars") is not None:
                rec = f"{slug}\t{d['repo']['stars']}\t{d['repo'].get('pushedAt','')}\n"
                with lock:
                    with OUT.open("a") as f: f.write(rec)
                    n[0] += 1
                    if n[0] % 200 == 0: log(f"{n[0]}/{len(todo)} ok; miss={len(misses)}")
                return
            if r.stdout.strip() == "":
                time.sleep(1 + attempt); continue
            # 404 等结构性 miss
            break
        except json.JSONDecodeError:
            time.sleep(1 + attempt * 2)
    with lock:
        misses.append(slug)
        with open(MISS, "a") as f: f.write(slug + "\n")

with ThreadPoolExecutor(max_workers=6) as ex:
    list(ex.map(fetch, [s for s, _ in todo]))
log(f"DONE: ok={n[0]} miss={len(misses)} total={len(todo)}")
