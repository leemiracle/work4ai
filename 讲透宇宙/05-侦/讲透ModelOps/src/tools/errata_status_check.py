#!/usr/bin/env python3
"""errata_status_check.py — ERRATA-FORMAL 第 9 节:原清单"更新状态"列 vs pushed_at 全量对照。

输入:_source/original-list.md(431 行起合并表)+ catalog.tsv
输出:_raw/a2/status-check.tsv(声明 | name | slug | pushed_at | archived | 判定)
判定:声明含 2026-11 且 pushed_at∈2026-11 → ✅
      声明含 2026-11 但 archived=1 或停更≥6个月(pushed_at<2026-05-28) → ❌
      声明含 2026-11、早于 2026-11 但 6 个月内 → ⚠️
      其它声明(稳定/活跃/2026 新/维护中)不逐行,只计数。
"""
import csv, os, re, datetime

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = datetime.date(2026, 11, 28)
CUTOFF_6M = (TODAY - datetime.timedelta(days=183)).isoformat()  # 2026-05-29


def norm(s):
    return re.sub(r'\s+', ' ', s).strip().lower()


def main():
    # catalog: name(ci) -> (slug, pushed_at, archived)
    cat = {}
    with open(os.path.join(M, 'catalog.tsv'), newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            cat[norm(r['name'])] = (r['slug'], r['pushed_at'], r['archived'])

    # 原清单表格行(431 行后)
    src = os.path.join(M, '_source', 'original-list.md')
    rows = []
    with open(src) as f:
        for ln, line in enumerate(f, 1):
            if ln < 431:
                continue
            parts = [p.strip() for p in re.split(r'\s{4,}', line.rstrip('\n')) if p.strip()]
            if len(parts) >= 4 and parts[0] not in ('项目', '表格') and ln >= 431:
                rows.append((ln, parts))

    matched, unmatched = [], []
    for ln, parts in rows:
        proj, claim = parts[0].strip(), parts[-1].strip()
        cands = [proj]
        # 拆 "/"(如 "GPTQ / AutoGPTQ"),先整串后拆分
        cands += [x.strip() for x in proj.split('/') if x.strip()]
        hit = None
        for c in cands:
            k = norm(c).rstrip('（同上）').strip()
            for kk in (k, norm(c)):
                if kk in cat:
                    hit = (c, cat[kk])
                    break
            if hit:
                break
        if hit:
            name, (slug, pa, arch) = hit
            verdict = ''
            if '2026-11' in claim:
                if pa.startswith('2026-11'):
                    verdict = 'OK_11'
                elif arch == '1' or (pa and pa < CUTOFF_6M):
                    verdict = 'BAD'
                else:
                    verdict = 'WARN_6M'
            matched.append((ln, proj, name, slug, pa, arch, claim, verdict))
        else:
            unmatched.append((ln, proj, claim))

    out = os.path.join(M, '_raw', 'a2', 'status-check.tsv')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['line', 'orig_project', 'matched_name', 'slug', 'pushed_at',
                    'archived', 'claim', 'verdict'])
        for m in matched:
            w.writerow(m)
        for ln, proj, claim in unmatched:
            w.writerow([ln, proj, '', '', '', '', claim, 'NO_MATCH'])
    from collections import Counter
    cv = Counter(m[7] or 'other_claim' for m in matched)
    print('声明行(>=4列):', len(rows), ' 匹配:', len(matched), ' 未匹配:', len(unmatched))
    print('判定分布:', dict(cv))
    print('--- 声明 2026-11 但判定非 OK_11 的行 ---')
    for m in matched:
        if m[7] in ('BAD', 'WARN_6M'):
            print(m)
    print('--- 未匹配样例(前 15) ---')
    for u in unmatched[:15]:
        print(u)


if __name__ == '__main__':
    main()
