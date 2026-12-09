#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kb_digest_dump.py — digest 验收打印：把「## 关键结论」每条结论引用的源件行整行打出来。

用法：
  python3 -B kb_digest_dump.py [--root $R] [--units $R/_kb/units.tsv]
      (--id UID [--id UID2 ...] | --all) [--width 600] [--max-range 12] [--map]

对每个 id：读 _kb/digest/<id>.md 与 units.tsv 指到的源件；首行
`== <uid> src=<path> src_lines=<n> digest_bytes=<b>`；逐条目打印 `### <条目全文>`
与其行锚（正则与 kb_tool.py 的 ANCHOR_RE 相同）所引的整行。退出码恒 0。

行锚口径与 aiplus/tools/kb_tool.py v1.2 一致（split_lines / ANCHOR_RE /
extract_h2_section / scan_headings 照抄）。兼容 Python 3.8 与 3.12，仅标准库。
"""

import argparse
import os
import re
import sys

FENCE_RE = re.compile(r'^(`{3,}|~{3,})')
HEADING_RE = re.compile(r'^(#{1,3}) (.*)$')
# 与 kb_tool.py v1.2 的 ANCHOR_RE 相同
ANCHOR_RE = re.compile(r'(?<![A-Za-z0-9_])L(\d+)(?:-(\d+))?(?![A-Za-z0-9])')
MAP_LINE_RE = re.compile(r'^- (L(\d+)(?:-\d+)?)(?=\s|$)')


# ---------- 基础 IO（照抄 aiplus/tools/kb_tool.py v1.2） ----------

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


def scan_headings(lines):
    """[(line_no, level, text)]，1-based；围栏代码块内的不算（H1-H3）。"""
    headings = []
    fence = None
    for i, raw in enumerate(lines):
        body = raw[:-1] if raw.endswith('\n') else raw
        fm = FENCE_RE.match(body)
        if fence is not None:
            if fm and fm.group(1)[0] == fence:
                fence = None
            continue
        if fm:
            fence = fm.group(1)[0]
            continue
        hm = HEADING_RE.match(body)
        if hm:
            headings.append((i + 1, len(hm.group(1)), hm.group(2).strip()))
    return headings


def extract_h2_section(text, title):
    """「## <title>」一节的各行（不含标题行自身），到下一个 ## 标题行为止。"""
    sec = []
    in_sec = False
    for raw in text.split('\n'):
        stripped = raw.strip()
        if not in_sec:
            if stripped == '## ' + title:
                in_sec = True
            continue
        if stripped.startswith('## '):
            break
        sec.append(raw)
    return sec


def resolve_path(root, path):
    path = path.strip()
    if os.path.isabs(path):
        return os.path.normpath(path)
    return os.path.normpath(os.path.join(root, path))


def load_units(units_path):
    units = []
    with open(units_path, 'r', encoding='utf-8') as fh:
        for raw in fh:
            line = raw.rstrip('\n').rstrip('\r')
            if line.strip() == '':
                continue
            parts = line.split('\t')
            if len(parts) < 4:
                continue
            units.append({'id': parts[0], 'path': parts[2]})
    return units


# ---------- 打印 ----------

def line_body(raw):
    return raw[:-1] if raw.endswith('\n') else raw


def dump_line(raw, no, width):
    body = line_body(raw)
    nbytes = len(body.encode('utf-8'))
    shown = body
    truncated = ''
    if len(shown) > width:
        shown = shown[:width]
        truncated = '…[截]'
    return '   L%d(%dB): %s%s' % (no, nbytes, shown, truncated)


def dump_anchor(disp, a, b, slines, width, max_range):
    """单个行锚的整行打印（含越界与宽区间压缩）。"""
    total = len(slines)
    out = []
    if b is None:
        if a < 1 or a > total:
            out.append('   %s OUT_OF_RANGE' % disp)
        else:
            out.append(dump_line(slines[a - 1], a, width))
        return out
    if a > b:
        out.append('   %s BAD_RANGE' % disp)
        return out
    k = b - a + 1
    if k > max_range:
        out.append('   [%s 宽区间 %d 行，只印首尾]' % (disp, k))
        for no in (a, b):
            if no < 1 or no > total:
                out.append('   L%d OUT_OF_RANGE' % no)
            else:
                out.append(dump_line(slines[no - 1], no, width))
        return out
    for no in range(a, b + 1):
        if no < 1 or no > total:
            out.append('   L%d OUT_OF_RANGE' % no)
        else:
            out.append(dump_line(slines[no - 1], no, width))
    return out


def dump_one(uid, unit_path, digest_path, root, width, max_range, want_map):
    src = resolve_path(root, unit_path)
    slines = split_lines(read_text(src)) if os.path.isfile(src) else []
    dtext = read_text(digest_path)
    sys.stdout.write('== %s src=%s src_lines=%d digest_bytes=%d\n'
                     % (uid, unit_path, len(slines), os.path.getsize(digest_path)))
    for raw in extract_h2_section(dtext, '关键结论'):
        if not raw.startswith('- '):
            continue
        item = raw[2:].rstrip('\n').rstrip('\r')
        sys.stdout.write('### %s\n' % item)
        for m in ANCHOR_RE.finditer(item):
            a = int(m.group(1))
            b = int(m.group(2)) if m.group(2) else None
            for line in dump_anchor(m.group(0), a, b, slines, width, max_range):
                sys.stdout.write(line + '\n')
    if want_map:
        heading_nos = set(hl for hl, _lvl, _t in scan_headings(slines))
        for raw in extract_h2_section(dtext, '去哪查'):
            mm = MAP_LINE_RE.match(raw)
            if mm is None:
                continue
            start = int(mm.group(2))
            flag = 'MAP OK' if start in heading_nos else 'MAP NOT_HEADING'
            sys.stdout.write('%s\t%s\n' % (raw.rstrip('\n').rstrip('\r'), flag))


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            try:
                stream.reconfigure(encoding='utf-8')
            except Exception:
                pass
    default_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    parser = argparse.ArgumentParser(
        prog='kb_digest_dump.py',
        description='digest 验收打印：把关键结论引用的源件行整行打出来')
    parser.add_argument('--root', default=default_root, help='语料根（默认脚本上上级）')
    parser.add_argument('--units', default=None,
                        help='units.tsv 路径（默认 <root>/_kb/units.tsv）')
    parser.add_argument('--id', dest='ids', action='append', default=[],
                        help='单元 id（可多次）')
    parser.add_argument('--all', action='store_true', help='处理 units.tsv 全部 id')
    parser.add_argument('--width', type=int, default=600, help='整行截断宽度（字符）')
    parser.add_argument('--max-range', dest='max_range', type=int, default=12,
                        help='区间行数超过该值只印首尾')
    parser.add_argument('--map', action='store_true',
                        help='另打印「## 去哪查」行段并标注起点是否标题行')
    args = parser.parse_args(argv)

    root = os.path.abspath(args.root)
    units_path = args.units or os.path.join(root, '_kb', 'units.tsv')
    units = load_units(units_path)
    digest_dir = os.path.join(os.path.dirname(os.path.abspath(units_path)),
                              'digest')

    if args.all:
        ids = [u['id'] for u in units]
    else:
        ids = list(args.ids)
    if not ids:
        parser.error('需要 --id UID 或 --all')

    by_id = dict((u['id'], u) for u in units)
    for uid in ids:
        if uid not in by_id:
            sys.stdout.write('!! unknown id: %s\n' % uid)
            continue
        digest_path = os.path.join(digest_dir, uid + '.md')
        if not os.path.isfile(digest_path):
            sys.stdout.write('!! digest missing: %s\n' % digest_path)
            continue
        dump_one(uid, by_id[uid]['path'], digest_path, root,
                 args.width, args.max_range, args.map)
    return 0


if __name__ == '__main__':
    sys.exit(main())
