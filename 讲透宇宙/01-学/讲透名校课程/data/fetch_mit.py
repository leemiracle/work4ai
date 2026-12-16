#!/usr/bin/env python3
# MIT 课程数据抓取（讲透名校课程/data/fetch_mit.py）
# 数据源：MIT Course Catalog 官方目录 catalog.mit.edu/subjects/{slug}/（服务端渲染，courseblock 块齐全）
#   slug：6=EECS（Course 6，计算机/AI 所在系），18=Mathematics；联合课 [J] 的描述写作
#   "See description under subject X"——X 落在其他系页，脚本自动补抓那些系页取回真实描述。
# 通道：curl -sk 直连（本机 CA 证书过老）。
# 产物：data/mit_courses.json            {课号: {title,desc,prereq,terms,units,level,offered,group,joint,equiv,reqs}}
#       data/mit_alias_targets.json     [J] 联合课在主开课系的记录（code/title/desc/prereq/group/dept）
#       data/raw/mit_subj_{slug}.html   原始页
import json, os, re, subprocess, sys, time
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, 'raw')
MAIN = ['6', '18']


def fetch(slug):
    f = os.path.join(RAW, f'mit_subj_{slug}.html')
    if os.path.exists(f) and os.path.getsize(f) > 20_000:
        return open(f, errors='ignore').read()
    subprocess.run(['curl', '-skL', '--max-time', '120', '-H', 'User-Agent: Mozilla/5.0',
                    f'https://catalog.mit.edu/subjects/{slug}/', '-o', f], check=True)
    time.sleep(1)
    return open(f, errors='ignore').read()


def clean(s):
    return re.sub(r'\s+', ' ', s or '').strip()


def parse(h):
    out, group = [], ''
    for el in BeautifulSoup(h, 'lxml').select('h2.sectionhead, div.courseblock'):
        if el.name == 'h2':
            group = clean(el.get_text(' '))
            continue
        t = el.select_one('h4.courseblocktitle strong')
        if not t:
            continue
        full = clean(t.get_text(' '))
        m = re.match(r'(\S+(?:-\S+)?)\s*(.*)', full)
        code, title = m.group(1), m.group(2).strip()
        joint = title.startswith('[J]')
        title = title[3:].strip() if joint else title
        terms = clean(el.select_one('span.courseblockterms').get_text(' ')) if el.select_one('span.courseblockterms') else ''
        lm = re.match(r'(U|G)\b', terms)
        level = lm.group(1) if lm else ''
        prereq = clean(el.select_one('span.courseblockprereq').get_text(' ')) if el.select_one('span.courseblockprereq') else ''
        prereq = re.sub(r'^Prereq:\s*', '', prereq)
        prereq = '' if prereq == 'None' else prereq
        hours = clean(el.select_one('span.courseblockhours').get_text(' ')) if el.select_one('span.courseblockhours') else ''
        hm = re.match(r'([\d-]+)\s*units?(?:\.\s*(.*))?', hours)
        units = hm.group(1) if hm else hours
        reqs = hm.group(2).strip() if hm and hm.group(2) else ''
        opt = el.select_one('span.courseblockoptional')
        equiv = re.findall(r'title="([^"]+)"', str(opt)) if opt else []
        d = el.select_one('p.courseblockdesc')
        out.append({'code': code, 'title': title, 'desc': clean(d.get_text(' ')) if d else '', 'prereq': prereq,
                    'terms': terms, 'units': units, 'reqs': reqs, 'level': level, 'group': group,
                    'joint': joint, 'equiv': equiv})
    return out


def main():
    os.makedirs(RAW, exist_ok=True)
    rows = {}
    for slug in MAIN:
        for r in parse(fetch(slug)):
            r['offered'] = 'Not offered' not in r['terms']
            rows.setdefault(r['code'], r)          # 同号取首见（如 6.S193 与 6.S193-6.S198 区间条目并存）
    # 联合课：补抓主开课系页面
    alias = {}
    for k, v in list(rows.items()):
        m = re.match(r'See description under subject\s+([\dA-Za-z.]+)', v['desc'])
        if m:
            alias[k] = m.group(1).rstrip('.')
    slugs = sorted(set(t.split('.')[0].lower() for t in alias.values()) - set(MAIN))   # 12.620→12, IDS.136→ids, 21H.191→21h
    targets = {}
    for slug in slugs:
        try:
            for r in parse(fetch(slug)):
                r['dept'] = slug
                targets.setdefault(r['code'].rstrip('J'), r)
        except Exception as e:
            print('补抓失败', slug, e, file=sys.stderr)
    got = sum(1 for t in alias.values() if t.rstrip('J') in targets)
    print(f'MIT 主库 {len(rows)} 门（6: {sum(k.startswith("6.") for k in rows)} / 18: {sum(k.startswith("18.") for k in rows)}）'
          f'；联合课 {len(alias)} 门，补抓 {len(slugs)} 个系页，取回描述 {got}/{len(alias)}')
    miss = sorted(t for t in set(alias.values()) if t.rstrip('J') not in targets)
    if miss:
        print('  未取回:', miss[:30])
    json.dump(rows, open(os.path.join(BASE, 'mit_courses.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump({k: targets.get(v.rstrip('J')) for k, v in alias.items()},
              open(os.path.join(BASE, 'mit_alias_targets.json'), 'w'), ensure_ascii=False, indent=1)
    from collections import Counter
    print('  层级:', Counter(v['level'] for v in rows.values()), '| 本学年不开:', sum(not v['offered'] for v in rows.values()),
          '| 无描述:', [k for k, v in rows.items() if len(v['desc']) < 15][:10])


if __name__ == '__main__':
    main()
