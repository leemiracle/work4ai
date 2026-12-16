#!/usr/bin/env python3
# 名校课程目录 md 生成器（讲透名校课程/data/gen_catalog.py）
# 用法: python3 gen_catalog.py <school> <prefix...>   例: python3 gen_catalog.py STANFORD-CS "CS " --json stanford_courses.json
# 数据源 json: {"CS 106B": {title,desc,terms,units,...}, ...}
import json, re, sys, html

def numkey(k):
    m = re.search(r'(\d+)', k)
    return (int(m.group(1)) if m else 0, k)

def esc(s):
    return html.escape(s or '').replace('|', '\\|')

def table(rows):
    out = ['| 课程 | 名称 | 学分/学期 |', '|---|---|---|']
    for num, v in rows:
        meta = ' / '.join(x for x in [v.get('units',''), v.get('terms','')] if x)
        out.append(f"| {esc(num)} | {esc(v['title'])} | {esc(meta)} |")
    return '\n'.join(out)

def details(rows):
    out = []
    for num, v in rows:
        out.append(f"### {num} {esc(v['title'])}\n")
        meta = []
        if v.get('units'): meta.append(f"**学分**: {esc(v['units'])}")
        if v.get('terms'): meta.append(f"**学期**: {esc(v['terms'])}")
        if v.get('prereq') or v.get('prereqs'):
            p = v.get('prereq') or ', '.join(v.get('prereqs') or [])
            if p: meta.append(f"**先修**: {esc(str(p))}")
        if v.get('group'): meta.append(f"**分组**: {esc(v['group'])}")
        if meta: out.append(' · '.join(meta) + '\n')
        out.append(v.get('desc','').strip() + '\n')
    return '\n'.join(out)

def generate(json_path, prefixes, out_path, school_label, source_label):
    data = json.load(open(json_path))
    rows_all = []
    sections = []
    for pfx in prefixes:
        rows = sorted(((k, v) for k, v in data.items() if k.startswith(pfx)),
                      key=lambda kv: (numkey(kv[0]), kv[0]))
        rows_all += rows
        if rows:
            sections.append((pfx, rows))
    parts = [f"# {school_label} 课程全目录（{len(rows_all)} 门）\n",
             f"> 数据源：{source_label}；抓取 2026-11-22。官方描述原样收录，导读与核心课详解见文首。\n"]
    for pfx, rows in sections:
        parts.append(f"\n## {pfx.strip()} 全目录表（{len(rows)} 门）\n\n{table(rows)}\n")
    for pfx, rows in sections:
        parts.append(f"\n## {pfx.strip()} 逐课详解\n\n{details(rows)}")
    open(out_path, 'w').write('\n'.join(parts))
    print(f"{out_path}: {len(rows_all)} 门写入")

if __name__ == '__main__':
    base = '~/ai/work4ai/讲透宇宙/01-学/讲透名校课程'
    generate(f'{base}/data/stanford_courses.json', ['CS '], f'{base}/STANFORD-CS.md',
             '斯坦福大学 Computer Science（本科）', 'Stanford ExploreCourses 官方目录')
    generate(f'{base}/data/stanford_courses.json', ['MATH '], f'{base}/STANFORD-MATH.md',
             '斯坦福大学 Mathematics', 'Stanford ExploreCourses 官方目录')
    generate(f'{base}/data/mit_courses.json', ['6.'], f'{base}/MIT-EECS.md',
             'MIT EECS（Course 6）', 'MIT Catalog 官方目录 catalog.mit.edu/subjects/6')
    generate(f'{base}/data/mit_courses.json', ['18.'], f'{base}/MIT-MATH.md',
             'MIT Mathematics（Course 18）', 'MIT Catalog 官方目录 catalog.mit.edu/subjects/18')
