#!/usr/bin/env python3
"""fetch_citations.py — 为 258 篇精选 RFC 抓取 Semantic Scholar 引用论文群。

主通道: DOI:10.17487/RFC{N} -> citations 端点(引用该RFC的论文, 含abstract)
兜底:   S2 标题检索(仅记录命中数, 具体经典论文由人工核验)
输出:   knowledge/rfc/papers/data/rfcNNNN.json
限速:   2.5s 间隔 + 429 指数退避(尊重 Retry-After); 断点续跑(已存在即跳过)
"""
import json
import os
import re
import time
import urllib.request
import urllib.error
import urllib.parse

BASE = os.path.join(os.path.dirname(__file__), '..', '..', 'knowledge', 'rfc')
DATA_DIR = os.path.join(BASE, 'papers', 'data')
S2 = 'https://api.semanticscholar.org/graph/v1'
FIELDS = 'title,year,citationCount,venue,externalIds,abstract,authors.name'
SLEEP = 2.5
MAX_RETRY = 6


def http_json(url, tries=MAX_RETRY):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'rfc-kb/1.0'})
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = min(60, (2 ** i) * 3)
                try:
                    ra = e.headers.get('Retry-After')
                    if ra:
                        wait = max(wait, int(ra))
                except Exception:
                    pass
                print(f'  429 -> sleep {wait}s', flush=True)
                time.sleep(wait)
                continue
            print(f'  HTTP {e.code} @ {url[:80]}', flush=True)
            return None
        except Exception as e:
            print(f'  ERR {e} @ {url[:80]}', flush=True)
            time.sleep(SLEEP)
    return None


def load_selection():
    nums = []
    for line in open(os.path.join(BASE, 'SELECTION.md'), encoding='utf-8'):
        for m in re.finditer(r'rfc(\d{3,4})-', line):
            nums.append(int(m.group(1)))
    return sorted(dict.fromkeys(nums))


def load_titles():
    """RFC num -> title (from index.jsonl citation string)."""
    titles = {}
    with open(os.path.join(BASE, 'index', 'index.jsonl'), encoding='utf-8') as f:
        for line in f:
            try:
                rec = json.loads(line)
            except Exception:
                continue
            cit = rec.get('citation', '')
            m = re.match(r'\d+\s+(.+?)\.\s', cit)
            if m:
                titles[rec['num']] = m.group(1)
    return titles


def batch_check(nums):
    """一次 POST batch 探测哪些 RFC DOI 在 S2 有记录。返回 (present, missing)。"""
    present, missing = [], []
    for i in range(0, len(nums), 200):
        chunk = nums[i:i + 200]
        ids = json.dumps([f'DOI:10.17487/RFC{n}' for n in chunk]).encode()
        url = f'{S2}/paper/batch?fields=title,citationCount'
        for attempt in range(MAX_RETRY):
            try:
                req = urllib.request.Request(
                    url, data=ids, method='POST',
                    headers={'Content-Type': 'application/json',
                             'User-Agent': 'rfc-kb/1.0'})
                with urllib.request.urlopen(req, timeout=60) as r:
                    res = json.loads(r.read().decode('utf-8'))
                for n, p in zip(chunk, res):
                    if p and p.get('paperId'):
                        present.append((n, p['citationCount']))
                    else:
                        missing.append(n)
                break
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    wait = min(60, (2 ** attempt) * 3)
                    print(f'  batch 429 -> {wait}s', flush=True)
                    time.sleep(wait)
                    continue
                print(f'  batch HTTP {e.code}', flush=True)
                missing.extend(chunk)
                break
            except Exception as e:
                print(f'  batch ERR {e}', flush=True)
                time.sleep(SLEEP)
                missing.extend(chunk)
                break
        time.sleep(SLEEP)
    return present, missing


def main():
    nums = load_selection()
    os.makedirs(DATA_DIR, exist_ok=True)
    todo = [n for n in nums
            if not os.path.exists(os.path.join(DATA_DIR, f'rfc{n}.json'))]
    if not todo:
        print('all done already');  return
    present, missing = batch_check(todo)
    print(f'S2 DOI present: {len(present)}, missing: {len(missing)}', flush=True)
    # missing: 直接落盘标记(交给 Crossref 通道人工处理), 不烧 S2 限额
    for n in missing:
        out = os.path.join(DATA_DIR, f'rfc{n}.json')
        if not os.path.exists(out):
            with open(out, 'w', encoding='utf-8') as f:
                json.dump({'rfc': n, 'mode': 'no-s2-doi',
                           'note': 'S2 无 DOI 记录; 走 Crossref(curated+verify)'},
                          f, ensure_ascii=False, indent=1)
    done = 0
    for n, _cnt in present:
        out = os.path.join(DATA_DIR, f'rfc{n}.json')
        if os.path.exists(out):
            done += 1
            continue
        url = (f'{S2}/paper/DOI:10.17487/RFC{n}/citations'
               f'?fields={FIELDS}&limit=500')
        data = http_json(url)
        time.sleep(SLEEP)
        if data is None or 'data' not in data:
            with open(out, 'w', encoding='utf-8') as f:
                json.dump({'rfc': n, 'mode': 'fetch-failed'}, f, indent=1)
            print(f'rfc{n}: fetch failed', flush=True)
            continue
        cits = []
        for c in data.get('data', []):
            p = c.get('citingPaper') or {}
            cits.append({
                'title': p.get('title'),
                'year': p.get('year'),
                'citationCount': p.get('citationCount'),
                'venue': p.get('venue'),
                'paperId': p.get('paperId'),
                'arxiv': (p.get('externalIds') or {}).get('ArXiv'),
                'doi': (p.get('externalIds') or {}).get('DOI'),
                'abstract': (p.get('abstract') or '')[:1200],
            })
        cits = [c for c in cits if c['title'] and c['citationCount'] is not None]
        cits.sort(key=lambda c: -(c['citationCount'] or 0))
        rec = {'rfc': n, 'mode': 'doi-citations', 'total_returned': len(cits),
               'top': cits[:30]}
        with open(out, 'w', encoding='utf-8') as f:
            json.dump(rec, f, ensure_ascii=False, indent=1)
        done += 1
        top = cits[0] if cits else {}
        print(f'rfc{n}: {len(cits)} cits, top="{(top.get("title") or "?")[:50]}"'
              f' ({top.get("citationCount")})', flush=True)
    print(f'\nDONE {done}/{len(present)} fetched; '
          f'{len(missing)} no-s2-doi (crossref route)', flush=True)


if __name__ == '__main__':
    main()
