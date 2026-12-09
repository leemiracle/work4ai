#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""xref_anchor_check.py — 经验卡的跨文件行锚检查。

用法：python3 -B xref_anchor_check.py [--width 600] [--show] <卡.md> [<卡.md> …]

卡的 front-matter 里有 `line_root: /绝对目录`；正文锚写在全角方括号里：
〔<相对路径>:L<n>〕 或 〔<相对路径>:L<a>-<b>〕（ASCII 冒号；相对路径以 /
开头时按绝对路径处理）。**一个〔〕内可以有逗号分隔的多个锚**（ASCII `,` 或
中文 `，`），后面的项可省略路径（沿用本括号内前一项的路径），也可各自带路径
（例：〔PROGRESS.md:L18-19, L39〕）。解析顺序＝normpath(join(line_root, 相对路径))。

逐项解析、逐项检查、逐项各输出一行：文件存在；a ≥ 1；n ≤ 文件行数；a ≤ b。
每锚一行 `OK|FAIL\\t<卡文件名>\\t<相对路径>:L…\\t<被引首行字节数>`，
FAIL 行末尾带原因（NO_FILE／OUT_OF_RANGE(max=<行数>)／BAD_RANGE）；
括号里解析不了的项（既不是 `路径:L<n>[-<m>]` 也不是 `L<n>[-<m>]`）输出
`WARN\\t<卡文件名>\\tUNPARSED\\t<原文>`；是 `L<n>` 形但本括号内没有可沿用的路径 →
`WARN\\t<卡文件名>\\tNO_PATH\\t<原文>`；两者都不算 FAIL。
末行 `ANCHOR result=PASS|FAIL total=<n> fail=<m> cards=<k>`；有 FAIL → 退出码 1。

行数口径与 aiplus/tools/kb_tool.py v1.2 一致（split_lines 照抄）。
兼容 Python 3.8 与 3.12，仅标准库，不联网。
"""

import argparse
import os
import re
import sys

# 正文锚：一个〔…〕内可以有逗号分隔（ASCII／中文逗号）的多个锚
BRACKET_RE = re.compile(r'〔([^〔〕]+)〕')
COMMA_SPLIT_RE = re.compile(r'[,，]')
# 单项：带路径 `路径:L<a>[-<b>]` 或省略路径 `L<a>[-<b>]`（沿用括号内前一项路径）
ITEM_PATH_RE = re.compile(r'^(.+):L(\d+)(?:-(\d+))?$')
ITEM_BARE_RE = re.compile(r'^L(\d+)(?:-(\d+))?$')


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


def parse_front_matter(text):
    """首行 --- 到下一个 --- 行之间按 key: value 解析；无合法 front-matter 返回 {}。"""
    lines = text.split('\n')
    if not lines or lines[0].strip() != '---':
        return {}
    fm = {}
    for raw in lines[1:]:
        if raw.strip() == '---':
            return fm
        if ':' in raw:
            key, _, value = raw.partition(':')
            fm[key.strip()] = value.strip()
    return {}  # 未闭合的 front-matter 视为缺失


def line_body(raw):
    return raw[:-1] if raw.endswith('\n') else raw


def clip(text, width):
    if len(text) > width:
        return text[:width] + '…[截]'
    return text


# ---------- 检查 ----------

def parse_brackets(text):
    """扫正文里的〔…〕，返回 (锚项列表, WARN 列表)。

    锚项 = (相对路径, a, b)；一个括号内逗号分隔多项，省略路径的项沿用本括号内
    前一项的路径。WARN 项 = (code, 原文)：code=UNPARSED（既不是 `路径:L<n>[-<m>]`
    也不是 `L<n>[-<m>]`）或 NO_PATH（`L<n>` 形但括号内没有可沿用的路径）。
    """
    items = []
    warns = []
    for bm in BRACKET_RE.finditer(text):
        cur_path = None
        for raw in COMMA_SPLIT_RE.split(bm.group(1)):
            item = raw.strip()
            if item == '':
                continue
            pm = ITEM_PATH_RE.match(item)
            if pm:
                cur_path = pm.group(1)
                items.append((cur_path, int(pm.group(2)),
                              int(pm.group(3)) if pm.group(3) else None))
                continue
            sm = ITEM_BARE_RE.match(item)
            if sm:
                if cur_path is None:
                    warns.append(('NO_PATH', item))
                    continue
                items.append((cur_path, int(sm.group(1)),
                              int(sm.group(2)) if sm.group(2) else None))
                continue
            warns.append(('UNPARSED', item))
    return items, warns


def check_card(card_path, width, show):
    """返回 (输出行列表, 锚总数, FAIL 数)。"""
    card_name = os.path.basename(card_path)
    out = []
    text = read_text(card_path)
    fm = parse_front_matter(text)
    line_root = fm.get('line_root', '')

    if not line_root:
        out.append('WARN\t%s\tNO_LINE_ROOT' % card_name)
        return out, 0, 0

    anchors, warns = parse_brackets(text)
    for code, raw_item in warns:
        out.append('WARN\t%s\t%s\t%s' % (card_name, code, raw_item))
    if not anchors:
        out.append('WARN\t%s\tNO_ANCHORS' % card_name)
        return out, 0, 0

    total = 0
    nfail = 0
    for rel, a, b in anchors:
        disp = '%s:L%d' % (rel, a) if b is None else '%s:L%d-%d' % (rel, a, b)
        if rel.startswith('/'):
            target = os.path.normpath(rel)
        else:
            target = os.path.normpath(os.path.join(line_root, rel))
        total += 1

        slines = None
        if not os.path.isfile(target):
            out.append('FAIL\t%s\t%s\t-\tNO_FILE' % (card_name, disp))
            nfail += 1
            continue
        slines = split_lines(read_text(target))
        n_lines = len(slines)

        if a < 1 or (b is not None and a > b):
            out.append('FAIL\t%s\t%s\t-\tBAD_RANGE' % (card_name, disp))
            nfail += 1
            continue
        end = b if b is not None else a
        if end > n_lines:
            out.append('FAIL\t%s\t%s\t-\tOUT_OF_RANGE(max=%d)'
                       % (card_name, disp, n_lines))
            nfail += 1
            continue

        first = line_body(slines[a - 1])
        out.append('OK\t%s\t%s\t%d' % (card_name, disp,
                                       len(first.encode('utf-8'))))
        if show:
            for no in range(a, end + 1):
                out.append('   L%d: %s' % (no, clip(line_body(slines[no - 1]),
                                                    width)))
    return out, total, nfail


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            try:
                stream.reconfigure(encoding='utf-8')
            except Exception:
                pass
    parser = argparse.ArgumentParser(
        prog='xref_anchor_check.py',
        description='经验卡的跨文件行锚检查（〔path:L<n>〕 形式）')
    parser.add_argument('--width', type=int, default=600, help='--show 行截断宽度')
    parser.add_argument('--show', action='store_true', help='OK 行下打印被引行')
    parser.add_argument('cards', nargs='+', metavar='卡.md')
    args = parser.parse_args(argv)

    all_out = []
    total = 0
    nfail = 0
    for card in args.cards:
        out, t, f = check_card(card, args.width, args.show)
        all_out.extend(out)
        total += t
        nfail += f

    for line in all_out:
        sys.stdout.write(line + '\n')
    result = 'FAIL' if nfail else 'PASS'
    sys.stdout.write('ANCHOR result=%s total=%d fail=%d cards=%d\n'
                     % (result, total, nfail, len(args.cards)))
    return 1 if nfail else 0


if __name__ == '__main__':
    sys.exit(main())
