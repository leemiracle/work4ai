#!/usr/bin/env python3
# 斯坦福课程数据抓取（讲透名校课程/data/fetch_stanford.py）
# 数据源：Stanford ExploreCourses print 视图——单页返回一次检索的全部结果（含官方描述）。
#   注意：必须同时带 view=catalog 与 descriptions=on，否则 print 页只有课号/标题没有描述（2026-11-22 实测）。
#   分页视图每页仅 10 条且 q=CS 共 38 页 / q=MATH 共 14 页，逐页抓极易漏（死机前两轮都只抓了 17/4 页）。
# 通道：curl -sk（本机 CA 证书过老）+ Cookie jsenabled=1（绕 JS 挑战页）。
# 产物：data/stanford_courses.json  {课号: {title,desc,terms,units,prereq,level,last_offered,repeat,ug_reqs,url}}
#       data/raw/print_{Q}.html 原始页（NVMe，防 /tmp 死机丢失）
import json, os, re, subprocess, sys
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, 'raw')
QUERIES = ['CS', 'MATH']          # 主课程号前缀（空格分隔）：CS → Computer Science，MATH → Mathematics
KEEP_PREFIX = ('CS ', 'MATH ')


def fetch(q, extra=''):
    """extra 形如 '&filter-academiclevel-UG=on'；原始页缓存于 raw/（已含描述则复用）"""
    tag = '_' + extra.split('-')[-1].split('=')[0] if extra else ''
    f = os.path.join(RAW, f'print_{q}{tag}.html')
    if os.path.exists(f) and b'courseDescription' in open(f, 'rb').read(6_000_000):
        return open(f, errors='ignore').read()
    url = (f'https://explorecourses.stanford.edu/print?q={q}&view=catalog&descriptions=on'
           f'&page=0&filter-coursestatus-Active=on{extra}&catalog=')
    subprocess.run(['curl', '-skL', '--max-time', '180', '-H', 'Cookie: jsenabled=1', '-H', 'User-Agent: Mozilla/5.0',
                    url, '-o', f], check=True)
    return open(f, errors='ignore').read()


def levels(q):
    """官方学术层级（UG/GR 互斥且并集=全量，2026-11-22 实测 CS 152+221=373）"""
    lv = {}
    for name, extra in (('UG', '&filter-academiclevel-UG=on'), ('GR', '&filter-academiclevel-GR=on')):
        for r in parse(fetch(q, extra)):
            lv.setdefault(r['number'], name)
    return lv


def parse(h):
    out = []
    for b in BeautifulSoup(h, 'lxml').select('div.searchResult'):
        n, t = b.select_one('span.courseNumber'), b.select_one('span.courseTitle')
        if not n:
            continue
        attrs, repeat = {}, ''
        for a in b.select('div.courseAttributes'):
            for piece in re.sub(r'\s+', ' ', a.get_text(' ', strip=True)).split('|'):
                piece = piece.strip()
                m = re.match(r'([A-Za-z][A-Za-z ]{1,20}):\s*(.*)$', piece)
                if m:
                    attrs[m.group(1)] = m.group(2).strip()
                elif piece.lower().startswith('repeatable'):
                    repeat = piece
        d = b.select_one('div.courseDescription')
        desc = re.sub(r'\s+', ' ', d.get_text(' ', strip=True)) if d else ''
        num = re.sub(r'\s+', ' ', n.get_text(' ', strip=True)).rstrip(':').strip()
        m = re.search(r'(?:Prerequisites?|Pre-requisites?|Recommended|Corequisites?)\s*:.*', desc)
        out.append({
            'number': num,
            'title': re.sub(r'\s+', ' ', t.get_text(' ', strip=True)) if t else '',
            'desc': desc,
            'terms': attrs.get('Terms', ''),
            'units': attrs.get('Units', ''),
            'prereq': m.group(0)[:400] if m else '',
            'last_offered': attrs.get('Last offered', ''),
            'ug_reqs': attrs.get('UG Reqs', ''),
            'repeat': repeat,
        })
    return out


def main():
    merged, seen_all = {}, {}
    for q in QUERIES:
        rows = parse(fetch(q))
        seen_all[q] = rows
        kept = [r for r in rows if r['number'].startswith(KEEP_PREFIX)]
        lv = levels(q)
        print(f'q={q}: 检索结果 {len(rows)} 条，主课号 CS/MATH {len(kept)} 条；层级 UG {sum(v == "UG" for v in lv.values())} / GR {sum(v == "GR" for v in lv.values())}')
        for r in kept:
            code = re.sub(r'\s+', '', r['number'])
            r['url'] = ('https://explorecourses.stanford.edu/search?view=catalog&filter-coursestatus-Active=on'
                        f'&page=0&q={code}')
            r['level'] = lv.get(r['number'], 'UG' if r['number'] < '200' else '?')
            r['offered_now'] = not r['last_offered']
            merged[r['number']] = r
    os.makedirs(RAW, exist_ok=True)
    json.dump(seen_all, open(os.path.join(RAW, 'stanford_search_parsed.json'), 'w'), ensure_ascii=False, indent=0)
    old_p = os.path.join(BASE, 'stanford_courses.json')
    if os.path.exists(old_p):
        old = json.load(open(old_p))
        lost = sorted(set(old) - set(merged))
        gained = sorted(set(merged) - set(old))
        print(f'对比旧库: 旧 {len(old)} 门 → 新 {len(merged)} 门；新增 {len(gained)}；旧有新无 {len(lost)}: {lost}')
        v1 = os.path.join(RAW, 'stanford_courses.v1.json')
        if not os.path.exists(v1):
            os.replace(old_p, v1)
    json.dump(merged, open(old_p, 'w'), ensure_ascii=False, indent=1)
    from collections import Counter
    print('落盘', old_p, len(merged), '门 |',
          Counter(re.match(r'[A-Z]+', k).group(0) for k in merged), '| 层级', Counter(v['level'] for v in merged.values()),
          '| 无描述:', [k for k, v in merged.items() if len(v['desc']) < 20])


if __name__ == '__main__':
    main()
