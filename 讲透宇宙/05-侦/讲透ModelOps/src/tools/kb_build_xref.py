#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kb_build_xref.py — 跨线指针索引：生成 _kb/XREF.tsv 与 _kb/REPO-INDEX.tsv。

输入：
  1. <root>/_kb/xref-rules.tsv        人工规则（xid/kind/family/name/path/note）
  2. <root>/_kb/xref-family-rules.tsv family 判定规则（order/scope/regex/family）
  3. <work4ai>/讲透总索引-deepwiki检索表.md 「## 主表」节的单元行
  4. <root>/catalog.tsv                仓清单（按表头名取列）
  5. <work4ai>/讲透宇宙/05-侦/讲透ModelOps/UNDERSTAND.md understand 表格行

输出：UTF-8、制表符分隔、带表头、末尾换行，同输入必同输出（幂等）。
退出码：XREF 有 missing 或主表行数 <160、或 REPO-INDEX 行数 != catalog 数据行数 → 1。

行数口径与 aiplus/tools/kb_tool.py 一致（split_lines/count_lines 照抄自该文件 v1.2）。
兼容 Python 3.8 与 3.12，仅标准库，不联网。
"""

import argparse
import os
import re
import sys

UNDERSTAND_REL = os.path.join('讲透宇宙', '05-侦', '讲透ModelOps', 'UNDERSTAND.md')
INDEX_MD_NAME = '讲透总索引-deepwiki检索表.md'
DW_PREFIX = '~/ai/work4ai/'

XREF_HEADER = ['xid', 'kind', 'domain', 'family', 'name', 'slug', 'path',
               'exists', 'entry', 'size', 'note']
REPO_HEADER = ['slug', 'family', 'subfamily', 'name', 'kind', 'stars', 'license',
               'pushed_at', 'archived', 'local_status', 'dw_status', 'dw_unit',
               'graph', 'understand', 'unit_dir', 'docs']

# 检索表单元格里「[单元名](讲透宇宙/… )后缀」的链接
LINK_RE = re.compile(r'\[([^\]]+)\]\((讲透宇宙/[^)]+)\)([^|]*)')
# UNDERSTAND 图谱列开头的 181 / 403 / 14 / 14
GRAPH_STATS_RE = re.compile(r'^\s*(\d+)\s*/\s*(\d+)\s*/\s*(\d+)\s*/\s*(\d+)')
# 「N 篇」计数
PIAN_RE = re.compile(r'(\d+)\s*篇')
# 反引号 token
BACKTICK_RE = re.compile(r'`([^`]+)`')
# owner/repo 形状
SLUG_SHAPE_RE = re.compile(r'^[A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+$')


# ---------- 基础 IO（口径照抄 aiplus/tools/kb_tool.py v1.2） ----------

def read_text(path):
    with open(path, 'rb') as fh:
        data = fh.read()
    return data.decode('utf-8', errors='replace')


def split_lines(text):
    """按 \\n 切分、保留行尾；len() 与 nl -ba 行数一致（末行无换行也算一行）。"""
    if text == '':
        return []
    parts = text.split('\n')
    lines = [p + '\n' for p in parts[:-1]]
    if parts[-1] != '':
        lines.append(parts[-1])
    return lines


def count_lines(text):
    if text == '':
        return 0
    return text.count('\n') + (0 if text.endswith('\n') else 1)


def sanitize(field):
    return str(field).replace('\t', ' ').replace('\r', ' ').replace('\n', ' ')


def write_tsv(path, header, rows):
    out = ['\t'.join(header)]
    for row in rows:
        out.append('\t'.join(sanitize(f) for f in row))
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        fh.write('\n'.join(out) + '\n')


def read_tsv_rows(path):
    """读带表头的 tsv：返回 (header_list, rows=list-of-list，短行补空)。"""
    lines = read_text(path).split('\n')
    lines = [l for l in lines if l.strip() != '']
    if not lines:
        return [], []
    header = lines[0].split('\t')
    rows = []
    for line in lines[1:]:
        parts = line.split('\t')
        if len(parts) < len(header):
            parts = parts + [''] * (len(header) - len(parts))
        rows.append(parts[:len(header)])
    return header, rows


def table_cells(line):
    """markdown 表格行 → 内容单元格列表（去首尾竖线、去空白）。"""
    s = line.strip()
    if s.startswith('|'):
        s = s[1:]
    if s.endswith('|'):
        s = s[:-1]
    return [c.strip() for c in s.split('|')]


# ---------- 检索表主表 ----------

def parse_main_table(index_md_path):
    """「## 主表」节（到下一个 ## 为止）里含 ](讲透宇宙/ 链接的表格行。

    返回 [(domain, unit_name, path, suffix, slug, pages_str)]，保持原顺序。
    """
    rows = []
    in_sec = False
    for raw in split_lines(read_text(index_md_path)):
        body = raw[:-1] if raw.endswith('\n') else raw
        s = body.strip()
        if not in_sec:
            if s.startswith('## 主表'):
                in_sec = True
            continue
        if s.startswith('## '):
            break
        if not s.startswith('|'):
            continue
        if set(s) <= set('|-: '):
            continue  # 分隔行
        cells = table_cells(s)
        hit = None
        for cell in cells:
            m = LINK_RE.search(cell)
            if m:
                hit = m
                break
        if hit is None:
            continue
        unit_name = hit.group(1)
        path = hit.group(2)
        suffix = hit.group(3).strip()
        domain = cells[0] if cells else ''
        slug = cells[2] if len(cells) > 2 else ''
        pages = cells[3] if len(cells) > 3 else ''
        rows.append((domain, unit_name, path, suffix, slug, pages))
    return rows


# ---------- family 判定 ----------

def load_family_rules(path):
    header, rows = read_tsv_rows(path)
    idx = {name: i for i, name in enumerate(header)}
    text_rules = []
    domain_rules = []
    for row in rows:
        scope = row[idx['scope']]
        item = (int(row[idx['order']]), row[idx['regex']], row[idx['family']])
        if scope == 'text':
            text_rules.append(item)
        elif scope == 'domain':
            domain_rules.append(item)
    text_rules.sort(key=lambda t: t[0])
    domain_rules.sort(key=lambda t: t[0])
    return text_rules, domain_rules


def pick_family(text_rules, domain_rules, unit_name, slug, domain):
    hay = (unit_name + ' ' + slug).lower()
    for _order, pattern, family in text_rules:
        if re.search(pattern, hay):
            return family
    for _order, pattern, family in domain_rules:
        if re.fullmatch(pattern, domain):
            return family
    return ''


# ---------- 人工规则行的 entry / size ----------

def entry_size_for(path):
    """返回 (entry, size)：目录→README.md/INDEX.md/README 第一个存在者、一级子目录数；
    文件→自身、字节数；不存在→('', 0)。"""
    if os.path.isdir(path):
        entry = ''
        for name in ('README.md', 'INDEX.md', 'README'):
            if os.path.exists(os.path.join(path, name)):
                entry = os.path.join(path, name)
                break
        size = 0
        try:
            size = len([x for x in os.listdir(path)
                        if os.path.isdir(os.path.join(path, x))])
        except OSError:
            size = 0
        return entry, size
    if os.path.isfile(path):
        return path, os.path.getsize(path)
    return '', 0


# ---------- UNDERSTAND.md 表格 ----------

def parse_understand(path):
    """返回 {slug: (understand, unit_dir, docs)}。"""
    result = {}
    if not os.path.isfile(path):
        return result
    for raw in split_lines(read_text(path)):
        body = raw[:-1] if raw.endswith('\n') else raw
        s = body.strip()
        if not s.startswith('|') or set(s) <= set('|-: '):
            continue
        cells = table_cells(s)
        if len(cells) < 6:
            continue
        slug = cells[0]
        if not SLUG_SHAPE_RE.match(slug):
            continue
        understand = ''
        m = GRAPH_STATS_RE.match(cells[2])
        if m:
            understand = '%dn/%de' % (int(m.group(1)), int(m.group(2)))
        docs = ''
        if '未做' in cells[3]:
            docs = 'graph-only'
        else:
            counts = [int(x) for x in PIAN_RE.findall(cells[3])]
            if counts:
                docs = 'onboarding+explain%d' % max(counts)
        unit_dir = ''
        if '待建' not in cells[5]:
            bt = BACKTICK_RE.search(cells[5])
            if bt:
                unit_dir = bt.group(1).strip().rstrip('/')
        result[slug] = (understand, unit_dir, docs)
    return result


# ---------- 主流程 ----------

def build_xref(root, work4ai):
    xref_path = os.path.join(root, '_kb', 'XREF.tsv')
    index_md = os.path.join(work4ai, INDEX_MD_NAME)
    rules_path = os.path.join(root, '_kb', 'xref-rules.tsv')
    family_path = os.path.join(root, '_kb', 'xref-family-rules.tsv')

    text_rules, domain_rules = load_family_rules(family_path)
    dw_rows = parse_main_table(index_md)

    rows = []
    seen_xid = set()
    missing = 0

    for domain, unit_name, path, suffix, slug, pages in dw_rows:
        base = unit_name[2:] if unit_name.startswith('讲透') else unit_name
        xid = 'dw-' + base
        n = 2
        while xid in seen_xid:
            xid = 'dw-%s-%d' % (base, n)
            n += 1
        seen_xid.add(xid)
        family = pick_family(text_rules, domain_rules, unit_name, slug, domain)
        exists = 1 if os.path.exists(os.path.join(work4ai, path)) else 0
        if not exists:
            missing += 1
        rows.append([xid, 'deepwiki-unit', domain, family, unit_name, slug,
                     path, str(exists), path, pages, suffix])

    _hdr, rule_rows = read_tsv_rows(rules_path)
    for parts in rule_rows:
        xid, kind, family, name, path, note = parts
        exists = 1 if os.path.exists(path) else 0
        if not exists:
            missing += 1
        entry, size = entry_size_for(path)
        rows.append([xid, kind, '', family, name, '', path, str(exists),
                     entry, str(size), note])

    write_tsv(xref_path, XREF_HEADER, rows)
    sys.stdout.write('XREF rows=%d missing=%d\n' % (len(rows), missing))
    return len(dw_rows), missing


def build_repo_index(root, work4ai):
    out_path = os.path.join(root, '_kb', 'REPO-INDEX.tsv')
    catalog_path = os.path.join(root, 'catalog.tsv')
    understand_map = parse_understand(os.path.join(work4ai, UNDERSTAND_REL))

    header, cat_rows = read_tsv_rows(catalog_path)
    idx = {name: i for i, name in enumerate(header)}

    rows = []
    n_understand = 0
    for parts in cat_rows:
        def col(name):
            return parts[idx[name]] if name in idx and idx[name] < len(parts) else ''
        dw_unit = col('dw_unit')
        if dw_unit.startswith(DW_PREFIX):
            dw_unit = dw_unit[len(DW_PREFIX):]
        graph = 'Y' if col('graph').strip() != '' else ''
        understand, unit_dir, docs = understand_map.get(col('slug'), ('', '', ''))
        if understand:
            n_understand += 1
        rows.append([col('slug'), col('family'), col('subfamily'), col('name'),
                     col('kind'), col('stars'), col('license'), col('pushed_at'),
                     col('archived'), col('local_status'), col('dw_status'),
                     dw_unit, graph, understand, unit_dir, docs])

    write_tsv(out_path, REPO_HEADER, rows)
    sys.stdout.write('REPO-INDEX rows=%d understand=%d\n'
                     % (len(rows), n_understand))
    return len(rows), len(cat_rows)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            try:
                stream.reconfigure(encoding='utf-8')
            except Exception:
                pass
    default_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    parser = argparse.ArgumentParser(
        prog='kb_build_xref.py',
        description='生成 _kb/XREF.tsv（跨线指针）与 _kb/REPO-INDEX.tsv（仓索引）')
    parser.add_argument('--root', default=default_root, help='语料根（默认脚本上上级）')
    parser.add_argument('--work4ai', default='~/ai/work4ai',
                        help='work4ai 根')
    args = parser.parse_args(argv)

    root = os.path.abspath(args.root)
    work4ai = os.path.abspath(args.work4ai)

    dw_count, missing = build_xref(root, work4ai)
    repo_rows, catalog_rows = build_repo_index(root, work4ai)

    fail = (missing > 0) or (dw_count < 160) or (repo_rows != catalog_rows)
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
