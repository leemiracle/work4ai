# -*- coding: utf-8 -*-
"""build_index.py — rfc-index.txt → L0 分片索引 / stats / index.jsonl

用法:
  python build_index.py --index data/rfc/rfc-index.txt \
      --out knowledge/rfc/index \
      [--selection knowledge/rfc/SELECTION.md]
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path


def parse_index(text):
    """rfc-index.txt 原文 → 结构化条目列表（含 Not Issued 行）。

    条目 = 行首数字开头的行 + 后续缩进续行；元数据在括号组 (Label: ...) 中。
    """
    raw_entries, cur = [], None
    for line in text.splitlines():
        if re.match(r'^\d{1,5} ', line):
            if cur:
                raw_entries.append(cur)
            cur = {'num': int(line.split()[0]), 'raw': line.strip()}
        elif cur is not None and line.startswith(' '):
            cur['raw'] += ' ' + line.strip()
    if cur:
        raw_entries.append(cur)

    out = []
    for e in raw_entries:
        raw = e['raw']

        def grab(label):
            # 新版索引关系标签无冒号：(Obsoletes RFC761)；Status/DOI 仍带冒号
            m = re.search(r'\(' + re.escape(label) + r':?\s*([^)]*)\)', raw)
            return m.group(1).strip() if m else ''

        body = re.sub(r'\([^)]*\)', '', raw).strip()
        body = re.sub(r'\s+', ' ', body)
        dm = re.search(r'([A-Z][a-z]+ \d{4})\.$', body)
        status = grab('Status')
        if not status and 'Not Issued' in body:
            status = 'NOT ISSUED'
        out.append({
            'num': e['num'],
            'citation': body,
            'date': dm.group(1) if dm else '',
            'status': status,
            'obsoletes': grab('Obsoletes'),
            'obsoleted_by': grab('Obsoleted by'),
            'updates': grab('Updates'),
            'updated_by': grab('Updated by'),
            'doi': grab('DOI'),
        })
    return out


def _compact(nums_str, cap=3):
    """RFC0761 → '761'；列表超 cap 截断为 '首项+n'。"""
    items = [x.strip().replace('RFC', '').lstrip('0') or '0'
             for x in nums_str.split(',') if x.strip()]
    if not items:
        return ''
    if len(items) > cap:
        return ','.join(items[:cap]) + f' +{len(items) - cap}'
    return ','.join(items)


def parse_selection(path):
    """SELECTION.md 表行 → {编号: analysis 文件名}。

    行格式: | NNNN | ... | rfcXXXX-slug.md |
    """
    sel = {}
    if not path:
        return sel
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        m = re.match(r'^\|\s*(\d{1,5})\s*\|', line)
        if not m:
            continue
        fm = re.search(r'(rfc\d{4,5}-[a-z0-9-]+\.md)', line)
        if fm:
            sel[int(m.group(1))] = fm.group(1)
    return sel


def write_shards(entries, outdir, selection=None):
    """每 500 号一个分片；selection 命中时输出解析链接列。"""
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    selection = selection or {}
    shard_size = 500
    files = []
    for i in range(0, len(entries), shard_size):
        chunk = entries[i:i + shard_size]
        lo, hi = chunk[0]['num'], chunk[-1]['num']
        name = f'INDEX-{lo:04d}-{hi:04d}.md'
        files.append(name)
        lines = [
            f'# RFC {lo:04d}–{hi:04d} 索引',
            '',
            f'> L0 机械层（生成物，勿手改）。共 {len(chunk)} 条。谱系列：Obs=取代谁，←=被谁取代。',
            '',
            '| # | 题录 | 状态 | 谱系 | 深度 |',
            '|---|---|---|---|---|',
        ]
        for e in chunk:
            lineage = ' '.join(x for x in [
                f"Obs:{_compact(e['obsoletes'])}" if e['obsoletes'] else '',
                f"←{_compact(e['obsoleted_by'])}" if e['obsoleted_by'] else '',
            ] if x)
            deep = (f'[解析](../analysis/{selection[e["num"]]})'
                    if e['num'] in selection else '')
            cit = e['citation'].replace('|', '\\|')
            lines.append(
                f"| {e['num']} | {cit} | {e['status']} | {lineage} | {deep} |")
        (outdir / name).write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return files


def write_stats(entries, outdir, issued_target=None):
    outdir = Path(outdir)
    status_ctr = Counter(e['status'] or '—' for e in entries)
    decade_ctr = Counter()
    for e in entries:
        ym = re.search(r'(\d{4})$', e['date'])
        if ym:
            decade_ctr[ym.group(1)[:3] + '0s'] += 1
        else:
            decade_ctr['未知'] += 1
    issued = sum(1 for e in entries if e['status'] != 'NOT ISSUED')
    lines = [
        '# RFC 索引统计（L0）', '',
        f'- 条目总数：**{len(entries)}**',
        f'- 已发布：**{issued}**（Not Issued 空洞：{len(entries) - issued}）',
    ]
    if issued_target is not None:
        lines.append(f'- 对账：issued.numbers 目标 {issued_target} → '
                     f'{"✅" if issued == issued_target else "❌ 不一致"}')
    lines += ['', '## 状态分布', '', '| 状态 | 数量 |', '|---|---|']
    for s, c in status_ctr.most_common():
        lines.append(f'| {s} | {c} |')
    lines += ['', '## 年代分布', '', '| 年代 | 数量 |', '|---|---|']
    for d in sorted(decade_ctr):
        lines.append(f'| {d} | {decade_ctr[d]} |')
    (outdir / 'stats.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--index', required=True, help='rfc-index.txt 路径')
    ap.add_argument('--out', required=True, help='输出目录')
    ap.add_argument('--selection', help='SELECTION.md（可选，生成深度列链接）')
    ap.add_argument('--issued-numbers', help='issued.numbers（可选，对账）')
    args = ap.parse_args()

    entries = parse_index(Path(args.index).read_text(encoding='utf-8'))
    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    with open(outdir / 'index.jsonl', 'w', encoding='utf-8') as f:
        for e in entries:
            f.write(json.dumps(e, ensure_ascii=False) + '\n')

    sel = parse_selection(args.selection)
    files = write_shards(entries, outdir, sel)
    issued_target = None
    if args.issued_numbers:
        issued_target = len(Path(args.issued_numbers).read_text().splitlines())
    write_stats(entries, outdir, issued_target)

    print(f'entries={len(entries)} shards={len(files)}'
          f' issued={sum(1 for e in entries if e["status"] != "NOT ISSUED")}'
          f' selection_links={len(sel)}')
    if issued_target is not None:
        issued = sum(1 for e in entries if e['status'] != 'NOT ISSUED')
        if issued != issued_target:
            msg = f'对账失败: issued {issued} != target {issued_target}'
            raise SystemExit(msg)


if __name__ == '__main__':
    main()
