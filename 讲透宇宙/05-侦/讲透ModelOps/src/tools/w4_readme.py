#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""w4_readme.py — 组 README 四层入口生成器（T4 升级版，仍幂等）。

生成 $G/README.md：
  1 标题 → 2 引言 blockquote（3 行）→ 3 怎么用（两种读者，两条路）→
  4 状态表（全部现算，缺文件写「未生成」）→ 5 目录（静态代码块）→
  6 知识单元清单（DeepWiki／repo-docs，understand 全链单元追加状态）→
  7 understand 图谱与精讲（UNDERSTAND.md＋全链单元链接）→
  8 既有单元跨组引用 → 9 尾注（生成时间单独一行，幂等测试跳过该行）。

数据源：catalog.tsv（dw_status 分流）＋ $G/<unit>/{deepwiki/INDEX.md,
repo-docs/_filelist.txt,onboarding/ONBOARDING.md}＋ UNDERSTAND.md＋ $R/_kb/。
写盘前对全文应用 $R/tools/mirror-redact.tsv 替换表（制表符分隔「原文<TAB>替换」、
# 注释、按文件顺序字面替换，与 mirror_to_work4ai.sh 第 5 步同一套读法；表缺失则跳过）。
除尾注生成时间行外，重跑两次输出逐字节相同。Python 3.8 兼容，不联网。
"""

import argparse
import glob
import os
import re
import sys
import datetime

GROUP_NAME = '讲透ModelOps'
DW_PREFIX = '~/ai/work4ai/'
GRAPH_STATS_RE = re.compile(r'^\s*(\d+)\s*/\s*(\d+)\s*/\s*(\d+)\s*/\s*(\d+)')
SLUG_SHAPE_RE = re.compile(r'^[A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+$')
H2_RE = re.compile(r'^##\s')


def read_text(path):
    with open(path, 'rb') as fh:
        return fh.read().decode('utf-8', errors='replace')


def count_data_lines(path):
    """tsv 数据行数（去表头；行数口径与 kb_tool 一致）。"""
    if not os.path.isfile(path):
        return None
    text = read_text(path)
    lines = [l for l in text.split('\n') if l.strip() != '']
    return max(len(lines) - 1, 0)


def read_catalog(path):
    """catalog.tsv → 行字典列表（按表头名取列）。"""
    lines = [l for l in read_text(path).split('\n') if l.strip() != '']
    header = lines[0].split('\t')
    rows = []
    for line in lines[1:]:
        parts = line.split('\t')
        row = {}
        for i, name in enumerate(header):
            row[name] = parts[i] if i < len(parts) else ''
        rows.append(row)
    return rows


def dw_pages(unit):
    idx = os.path.join(unit, 'deepwiki', 'INDEX.md')
    if not os.path.isfile(idx):
        return 0
    head = read_text(idx)[:2000]
    m = re.search(r'结构\s*(\d+)\s*页', head)
    if m:
        return int(m.group(1))
    d = os.path.join(unit, 'deepwiki')
    return len([x for x in os.listdir(d) if x.endswith('.md') and x != 'INDEX.md'])


def rd_files(unit):
    fl = os.path.join(unit, 'repo-docs', '_filelist.txt')
    if os.path.isfile(fl):
        with open(fl, 'rb') as f:
            return sum(1 for _ in f)
    return 0


def has_onboarding(unit):
    return os.path.isfile(os.path.join(unit, 'onboarding', 'ONBOARDING.md'))


def count_reconciled(root):
    n = 0
    st_dir = os.path.join(root, 'dw-batch', 'status')
    if os.path.isdir(st_dir):
        for fn in sorted(os.listdir(st_dir)):
            fp = os.path.join(st_dir, fn)
            if not os.path.isfile(fp):
                continue
            try:
                with open(fp, 'rb') as f:
                    if b'reconciled' in f.readline():
                        n += 1
            except OSError:
                pass
    return n


def understand_stats(group_dir):
    """UNDERSTAND.md 表格现算：返回 (nodes_sum, edges_sum, graph_only)。

    nodes/edges＝全部行合计；graph_only＝「文档」列含「未做」的行数（仅图谱仓）。
    """
    nodes = 0
    edges = 0
    graph_only = 0
    path = os.path.join(group_dir, 'UNDERSTAND.md')
    if not os.path.isfile(path):
        return nodes, edges, graph_only
    for raw in read_text(path).split('\n'):
        s = raw.strip()
        if not s.startswith('|') or set(s) <= set('|-: '):
            continue
        cells = [c.strip() for c in s.strip('|').split('|')]
        if len(cells) < 3 or not SLUG_SHAPE_RE.match(cells[0]):
            continue
        m = GRAPH_STATS_RE.match(cells[2])
        if m:
            nodes += int(m.group(1))
            edges += int(m.group(2))
            if len(cells) > 3 and '未做' in cells[3]:
                graph_only += 1
    return nodes, edges, graph_only


def full_chain_units(group_dir):
    """有 onboarding/ONBOARDING.md 的单元目录（现算，排序）。"""
    units = []
    if os.path.isdir(group_dir):
        for name in sorted(os.listdir(group_dir)):
            if has_onboarding(os.path.join(group_dir, name)):
                units.append(name)
    return units


def fmt_bytes(n):
    return '%d B' % n


def load_redact_pairs(path):
    """读替换表：制表符分隔「原文<TAB>替换」，# 开头为注释，按文件顺序；表缺失返回 []。"""
    if not os.path.isfile(path):
        return []
    pairs = []
    for raw in read_text(path).split('\n'):
        line = raw.rstrip('\r')
        if line.strip() == '' or line.lstrip().startswith('#'):
            continue
        parts = line.split('\t')
        if len(parts) < 2 or parts[0] == '':
            continue
        pairs.append((parts[0], parts[1]))
    return pairs


def apply_redact(text, pairs):
    """按文件顺序逐条字面替换（不做正则）。"""
    for a, b in pairs:
        text = text.replace(a, b)
    return text


def build(root, group, out_path):
    gen = datetime.datetime.now().strftime('%Y-%m-%d')

    rows = read_catalog(os.path.join(root, 'catalog.tsv'))
    new_units = [r for r in rows if r['dw_status'] in ('TRUE_100', 'REPO_DOCS')]
    old_units = [r for r in rows if r['dw_status'] in ('EXISTS', 'EXISTS_OLD')]
    no_dw = [r for r in rows if r['dw_status'] == 'NOT_INDEXED']
    n_slug_unique = len({r['slug'].strip().lower() for r in rows if r['slug'].strip()})
    n_true = sum(1 for r in new_units if r['dw_status'] == 'TRUE_100')
    n_repo = sum(1 for r in new_units if r['dw_status'] == 'REPO_DOCS')
    n_reconciled = count_reconciled(root)

    # ---------- 状态表现算 ----------
    manual = os.path.join(root, '模型操作手册.md')
    if os.path.isfile(manual):
        manual_stat = fmt_bytes(os.path.getsize(manual))
        manual_h2 = sum(1 for l in read_text(manual).split('\n') if H2_RE.match(l))
    else:
        manual_stat = '未生成'
        manual_h2 = 0

    cards = sorted(glob.glob(os.path.join(root, 'research', '*.md')))
    if cards:
        card_bytes = sum(os.path.getsize(c) for c in cards)
        card_stat = '%d 卡 · %s' % (len(cards), fmt_bytes(card_bytes))
    else:
        card_stat = '未生成'

    digest_n = len(glob.glob(os.path.join(root, '_kb', 'digest', '*.md')))
    kb_index_rows = count_data_lines(os.path.join(root, '_kb', 'INDEX.tsv'))
    xref_rows = count_data_lines(os.path.join(root, '_kb', 'XREF.tsv'))
    repo_rows = count_data_lines(os.path.join(root, '_kb', 'REPO-INDEX.tsv'))
    chain_units = full_chain_units(group)
    u_nodes, u_edges, u_graph_only = understand_stats(group)

    L = []
    # 1 标题
    L.append('# ' + GROUP_NAME + ' · 模型操作知识库（DeepWiki／repo-docs／understand 图谱／智能体导航）')
    L.append('')
    # 2 引言 blockquote（3 行）
    L.append('> 建组 2026-11-28 · 最近更新 %s。' % gen)
    L.append('> 范围：「模型操作」清单（另一 AI 汇编 314 条 → 核实 %d 唯一 slug）：'
             '本线新抓 DeepWiki %d 仓＋repo-docs 兜底 %d 仓，'
             '另 %d slug 复用 work4ai 既有单元（跨组引用，见 §3）。'
             % (n_slug_unique, n_true, n_repo, len(old_units)))
    L.append('> 定位：六族模型操作知识一处收齐——`src/research/` 七张深研卡＋'
             '`src/模型操作手册.md` 人读手册＋`_kb/` 智能体导航（units／INDEX／digest／'
             'XREF／REPO-INDEX）。')
    L.append('')
    # 3 怎么用
    L.append('## 怎么用（两种读者，两条路）')
    L.append('')
    L.append('| 读者 | 路径 |')
    L.append('|---|---|')
    if os.path.isfile(manual):
        L.append('| 人 | `src/模型操作手册.md`（%d 节）→ 学习路径 `_kb/learning-path.md` |'
                 % manual_h2)
    else:
        L.append('| 人 | `src/模型操作手册.md`（未生成）→ 学习路径 `_kb/learning-path.md` |')
    L.append('| 智能体 | `_kb/INDEX.tsv`（或本机路由 skill `model-research-kb`）→ '
             '`_kb/digest/<id>.md` → 源件行区间 |')
    L.append('')
    # 4 状态表
    L.append('## 状态表')
    L.append('')
    L.append('| 产物 | 状态 | 规模 |')
    L.append('|---|---|---|')
    L.append('| 人类手册 `src/模型操作手册.md` | %s | %s |'
             % ('✅' if os.path.isfile(manual) else '未生成', manual_stat))
    L.append('| 深研卡 `src/research/*.md` | %s | %s |'
             % ('✅' if cards else '未生成', card_stat))
    L.append('| 知识库 `_kb/` | %s | digest %d 份 · INDEX.tsv %s |'
             % ('✅' if digest_n else '未生成', digest_n,
                '%d 行' % kb_index_rows if kb_index_rows is not None else '未生成'))
    L.append('| 跨线指针 `_kb/XREF.tsv` | %s | %s |'
             % ('✅' if xref_rows is not None else '未生成',
                '%d 行' % xref_rows if xref_rows is not None else '未生成'))
    L.append('| 仓索引 `_kb/REPO-INDEX.tsv` | %s | %s |'
             % ('✅' if repo_rows is not None else '未生成',
                '%d 行' % repo_rows if repo_rows is not None else '未生成'))
    L.append('| understand 图谱 | %s | 全链 %d 仓 · 仅图谱 %d 仓 · '
             '合计节点 %dn／边 %de（`UNDERSTAND.md` 现加） |'
             % ('✅' if chain_units else '未生成', len(chain_units),
                u_graph_only, u_nodes, u_edges))
    L.append('| DeepWiki／repo-docs | ✅ | TRUE_100 %d · REPO_DOCS %d · '
             'NOT_INDEXED 且无 docs %d · EXIT1（已终判）%d→0 |'
             % (n_true, n_repo, len(no_dw), n_reconciled))
    L.append('')
    # 5 目录（静态）
    L.append('## 目录')
    L.append('')
    L.append('```')
    L.append('README.md · UNDERSTAND.md')
    L.append('_kb/          units.tsv · SECTIONS.tsv · INDEX.tsv · XREF.tsv · '
             'REPO-INDEX.tsv · learning-path.md · digest/<id>.md')
    L.append('src/          research/ · experience/ · tools/ · 模型操作手册.md · '
             'catalog.tsv · ERRATA-FORMAL.md · PROGRESS.md · PLAN-*.md · '
             'TASKBOOK-*.md · NOTES-*.md')
    L.append('<org>_<name>/  deepwiki/ · repo-docs/ · onboarding/ · explain/')
    L.append('```')
    L.append('')
    # 6 知识单元清单
    L.append('## 1. 知识单元清单（DeepWiki／repo-docs）')
    L.append('')
    L.append('| 单元 | slug | 产物 | 状态 |')
    L.append('|---|---|---|---|')
    for r in sorted(new_units, key=lambda x: x['dw_unit']):
        u = r['dw_unit']
        if r['dw_status'] == 'TRUE_100':
            prod, st = 'DeepWiki %d 页' % dw_pages(u), '✅100%'
        else:
            prod, st = 'repo-docs %d 文件' % rd_files(u), 'docs'
        if has_onboarding(u):
            prod = prod + ' / 图谱精讲'
            st = st + '＋understand'
        rel = os.path.relpath(u, group)
        L.append('| [%s](%s) | %s | %s | %s |'
                 % (os.path.basename(u), rel, r['slug'], prod, st))
    L.append('')
    # 7 understand 图谱与精讲
    L.append('## 2. understand 图谱与精讲')
    L.append('')
    L.append('图谱 JSON 落各仓 `.understand-anything/`（本地克隆里），本目录只放文档；'
             '仓级明细见 [UNDERSTAND.md](UNDERSTAND.md)。全链单元（ONBOARDING＋explain 齐备）：')
    L.append('')
    for name in chain_units:
        L.append('- [%s](%s/)' % (name, name))
    L.append('')
    # 8 既有单元跨组引用
    L.append('## 3. 既有单元跨组引用')
    L.append('')
    L.append('catalog 的 EXISTS／EXISTS_OLD 行——只列路径不复制内容（正文在这些单元所在组）。')
    L.append('')
    L.append('| name | slug | 单元路径 | 来源 |')
    L.append('|---|---|---|---|')
    for r in sorted(old_units, key=lambda x: x['dw_unit']):
        src = '旧名单元' if r['dw_status'] == 'EXISTS_OLD' else '既有'
        L.append('| %s | %s | %s | %s |' % (r['name'], r['slug'], r['dw_unit'], src))
    L.append('')
    # 9 尾注
    L.append('> 生成时间 %s · 生成命令 `python3 %s`（幂等重跑；除本行外两次输出逐字节相同）'
             % (gen, os.path.abspath(__file__)))
    L.append('> 镜像同步：在活语料根执行 `bash tools/mirror_to_work4ai.sh --regen-readme`'
             '（语料根＝`src/` 所镜像的源头目录）')
    L.append('> 镜像内 `src/tools/` 是脱敏后的参考副本（本地路径已按替换表改写），不可直接运行')
    L.append('> 深研卡见 `src/research/`；形式勘误见 `src/ERRATA-FORMAL.md`；'
             '台账见 `src/PROGRESS.md`')
    L.append('')

    # 写盘前全文应用替换表（与 mirror_to_work4ai.sh 第 5 步同一套读法）
    redact_pairs = load_redact_pairs(os.path.join(root, 'tools',
                                                   'mirror-redact.tsv'))
    body = apply_redact('\n'.join(L) + '\n', redact_pairs)
    tmp = out_path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='') as f:
        f.write(body)
    os.replace(tmp, out_path)
    print('[ok] %s 写入(%d 行)：新单元 %d + 跨组引用 %d + understand 全链 %d'
          % (out_path, len(L), len(new_units), len(old_units), len(chain_units)))


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            try:
                stream.reconfigure(encoding='utf-8')
            except Exception:
                pass
    default_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    default_group = os.path.join('~/ai/work4ai', '讲透宇宙',
                                 '05-侦', GROUP_NAME)
    parser = argparse.ArgumentParser(
        prog='w4_readme.py', description='组 README 四层入口生成器（幂等）')
    parser.add_argument('--root', default=default_root, help='语料根（默认脚本上上级）')
    parser.add_argument('--group', default=default_group, help='work4ai 组目录')
    parser.add_argument('--out', default=None, help='输出 README 路径（默认 <group>/README.md）')
    args = parser.parse_args(argv)

    root = os.path.abspath(args.root)
    group = os.path.abspath(args.group)
    out_path = os.path.abspath(args.out) if args.out else os.path.join(group, 'README.md')
    build(root, group, out_path)
    return 0


if __name__ == '__main__':
    sys.exit(main())
