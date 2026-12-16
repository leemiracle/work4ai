#!/usr/bin/env python3
# CMU 课程数据抓取：ScottyLabs 单课端点号段扫描（catalog.cmu.edu 域名 2026-11 已不解析）
# 端点：https://course.apis.scottylabs.org/course/{dept}-{num}  200=有课 / 500 NotFoundError=无此课
# 断点续跑：已写入 raw/cmu_courses.jsonl 的课程号跳过；出错号段重跑即补。
# 用法：nohup python3 fetch_cmu.py > raw/cmu_fetch.log 2>&1 &   （pid 见 raw/cmu_fetch.pid）
import json, os, subprocess, sys, time, threading
import concurrent.futures as cf

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, 'raw')
JSONL = os.path.join(RAW, 'cmu_courses.jsonl')
MISSES = os.path.join(RAW, 'cmu_misses.txt')
PREFIXES = ['21', '15', '10', '11', '16', '17', '05', '18', '36', '14']
WORKERS = 12
lock = threading.Lock()
done_ids, miss_ids = set(), set()
if os.path.exists(JSONL):
    for l in open(JSONL):
        try:
            done_ids.add(json.loads(l)['courseID'])
        except Exception:
            pass
if os.path.exists(MISSES):
    miss_ids = set(x.strip() for x in open(MISSES) if x.strip())
stats = {'hit': 0, 'miss': 0, 'err': 0}

def fetch(num):
    """返回 (num, kind, payload)；kind ∈ hit/miss/err"""
    for attempt in range(3):
        try:
            r = subprocess.run(['curl', '-sk', '--max-time', '20', '-w', '\n--CODE--%{http_code}',
                                f'https://course.apis.scottylabs.org/course/{num}'],
                               capture_output=True, text=True)
            body, _, code = r.stdout.rpartition('\n--CODE--')
            if code == '429':
                time.sleep(45 * (attempt + 1))
                continue
            if code == '200' and body.strip().startswith('{'):
                d = json.loads(body)
                if d.get('courseID'):
                    return num, 'hit', d
            if code == '500' and 'NotFoundError' in body:
                return num, 'miss', None
            if code in ('', '000', '502', '503', '504'):
                time.sleep(2 + 3 * attempt)
                continue
            return num, 'miss', None  # 其他 4xx 也视为无此课
        except Exception:
            time.sleep(2 + 3 * attempt)
    return num, 'err', None

def work(num):
    res = fetch(num)
    with lock:
        n, kind, payload = res
        stats[kind] += 1
        if kind == 'hit':
            with open(JSONL, 'a') as f:
                f.write(json.dumps(payload, ensure_ascii=False) + '\n')
            done_ids.add(n)
        elif kind == 'miss':
            miss_ids.add(n)
            with open(MISSES, 'a') as f:
                f.write(n + '\n')
    return res

def main():
    open(os.path.join(RAW, 'cmu_fetch.pid'), 'w').write(str(os.getpid()))
    todo = [f'{p}-{n:03d}' for p in PREFIXES for n in range(100, 1000)
            if f'{p}-{n:03d}' not in done_ids and f'{p}-{n:03d}' not in miss_ids]
    print(f'[start {time.strftime("%H:%M:%S")}] 已有 {len(done_ids)} 门 / 已知无课 {len(miss_ids)} / 待扫 {len(todo)}', flush=True)
    t0 = time.time()
    errs = []
    with cf.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for i, (n, kind, payload) in enumerate(ex.map(work, todo), 1):
            if kind == 'err':
                errs.append(n)
            if i % 500 == 0:
                print(f'  {i}/{len(todo)}  hit={stats["hit"]} miss={stats["miss"]} err={stats["err"]}  {time.time()-t0:.0f}s', flush=True)
    print(f'[done {time.strftime("%H:%M:%S")}] hit={stats["hit"]} miss={stats["miss"]} err={stats["err"]} 用时 {time.time()-t0:.0f}s', flush=True)
    if errs:
        open(os.path.join(RAW, 'cmu_errors.txt'), 'a').write('\n'.join(errs) + '\n')
        print('出错重试清单:', errs, flush=True)

if __name__ == '__main__':
    main()
