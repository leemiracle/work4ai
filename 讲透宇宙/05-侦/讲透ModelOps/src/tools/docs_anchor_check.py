#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""docs_anchor_check.py — 文档行锚回源打印＋支撑度体检（model-ops T8；2026-12-10）。

ONBOARDING／explain 文档里的行锚逐个回源：解析锚（全锚／短锚）、解析路径、
打印被引源码行，并做支撑度启发体检。/tmp/mo-docs-anchor-dump3.py 的产品化。

锚的写法：
  全锚  `src/.../x.py:21`／`src/.../x.py:757-763`（路径相对仓根）；
  短锚  `:43`／`:30-32` 归属＝同一文档行里它左边最近的路径提及（可不带行号）；
        同一行左边没有路径 ⇒ 沿用上一文档行的路径并标 CARRIED；
        上下文都没有 ⇒ ORPHAN。
  `xx.py:21` 紧贴路径的全锚不会被重复当短锚解析。

判定五档：OK／NOFILE（路径在仓里找不到）／OOB（a<1 或 b>行数 或 a>b，写出行数）／
CARRIED（沿用上一行路径，仍打印源码行）／ORPHAN（找不到归属路径）。
行数口径＝wc -l（末行无换行不算一行）。

支撑度体检（启发式，只标记不判死）：上下文取「从上一个锚的末尾、或最靠近本锚的
）／；／。 到本锚之间」的文字（上限 --support-len，超过截靠本锚一侧）；抽其中反引号
标识符（`name`／`Class.method`／`x.y`，长度>=3，本身是路径的除外）；有标识符而它们的
最末段（按 . 切）一个都不出现在被引行里（单行锚看该行 ±1 行，区间锚看全区间）⇒ 判定
后追加 UNSUPPORTED 并列出标识符。

用法：python3 -B tools/docs_anchor_check.py --repo <仓根> <md> [<md> ...]
        [--width 170] [--from <行>] [--to <行>] [--support-len 60]

每锚一行：`<判定>\t<文档名>:L<文档行>\t<路径>:<a>[-<b>]\t<锚左边40字符上下文（反引号去掉）>`
下面缩进打印被引源码行（`行号: 整行`，截到 --width 尾加 `…[截]`；空行不印；区间超 12 行
只印首尾＋`… (N lines)`）。每份 md 各自小结；末行
`DOCS-ANCHOR result=PASS|FAIL files=<f> total=<n> nofile=<a> oob=<b> orphan=<c> carried=<d> unsupported=<e>`；
nofile+oob+orphan>0 ⇒ FAIL 且退出码 1（UNSUPPORTED／CARRIED 不计入 FAIL）。
只读；Python 3.8 兼容、仅标准库；同输入同输出。
"""
import argparse
import os
import re
import sys

PATH_RE = re.compile(
    r'(?:\.github/|\.ai/|src/|tests/|tests_v1/|scripts/|examples/|data/|'
    r'docker/|requirements/|)'
    r'[A-Za-z0-9_.\-./]+\.(?:py|md|yaml|yml|json|txt|sh|toml|in|cjs|ru|cu|jsonl)'
    r'(?![A-Za-z0-9_])'
    r'|Makefile|Dockerfile[\w.]*|LICENSE|CLAUDE\.md|\.env\.local'
    r'|\.pre-commit-config\.yaml|MANIFEST\.in|pyproject\.toml|readme')
LINE_RE = re.compile(r':(\d+)(?:-(\d+))?')
IDENT_RE = re.compile(r'`([A-Za-z_][A-Za-z0-9_.]{2,})`')
SEPS = ('）', '；', '。')
SKIP_DIRS = ('.git', '__pycache__', '.understand-anything', 'node_modules')


class Resolver(object):
    """路径提及 → 仓内相对路径：精确 → 后缀 → basename（各按字典序，确定性）。"""

    def __init__(self, repo):
        self.files = []
        for root, dirs, fs in os.walk(repo):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in fs:
                self.files.append(
                    os.path.relpath(os.path.join(root, f), repo))
        self.exact = set(self.files)

    def resolve(self, p):
        if p in self.exact:
            return p
        suf = sorted(x for x in self.files if x.endswith('/' + p))
        if suf:
            return suf[0]
        base = p.split('/')[-1]
        cand = sorted(x for x in self.files if x.split('/')[-1] == base)
        if cand:
            return cand[0]
        cand = sorted(x for x in self.files
                      if x.split('/')[-1].lower() == base.lower())
        if cand:
            return cand[0]
        return None


def wc_l(lines_list):
    if lines_list and lines_list[-1] == '':
        return len(lines_list) - 1
    return len(lines_list)


def support_segment(row, anchor_start, prev_end, cap):
    start = prev_end
    for sep in SEPS:
        k = row.rfind(sep, 0, anchor_start)
        if k >= 0:
            start = max(start, k + 1)
    seg = row[start:anchor_start]
    if cap and len(seg) > cap:
        seg = seg[-cap:]
    return seg


def support_idents(seg):
    out = []
    for m in IDENT_RE.finditer(seg):
        t = m.group(1)
        if PATH_RE.fullmatch(t):
            continue
        out.append(t)
    return out


def truncate(text, width):
    if len(text) > width:
        return text[:width] + '…[截]'
    return text


class Checker(object):

    def __init__(self, repo, width=170, support_len=60):
        self.repo = repo
        self.width = width
        self.support_len = support_len
        self.resolver = Resolver(repo)
        self.cache = {}

    def lines_of(self, f):
        if f not in self.cache:
            with open(os.path.join(self.repo, f), encoding='utf-8',
                      errors='replace') as fh:
                self.cache[f] = fh.read().split('\n')
        return self.cache[f]

    def show_lines(self, L, a, b):
        out = []
        if b - a <= 12:
            for i in range(a, b + 1):
                t = L[i - 1]
                if not t.strip():
                    continue
                out.append('  %d: %s' % (i, truncate(t, self.width)))
        else:
            for i in (a, b):
                out.append('  %d: %s' % (i, truncate(L[i - 1], self.width)))
            out.append('  … (%d lines)' % (b - a + 1))
        return out

    def check_support(self, L, a, b, idents):
        """全部标识符的最末段都不在被引行（单行 ±1 行／区间全区间）⇒ 返回标识符表。"""
        if not idents:
            return None
        if a == b:
            lo, hi = max(1, a - 1), min(len(L), a + 1)
            seg = '\n'.join(L[lo - 1:hi])
        else:
            seg = '\n'.join(L[a - 1:b])
        for t in idents:
            if t.split('.')[-1] in seg:
                return None
        return idents

    def emit(self, judgment, docname, ln, path, a, b, ctx40, file_lines=None,
             src=None):
        rng = '%d' % a if a == b else '%d-%d' % (a, b)
        line = '%s\t%s:L%d\t%s:%s\t%s' % (judgment, docname, ln, path, rng,
                                          ctx40.replace('`', ''))
        if file_lines is not None:
            line += '\t(file %d lines)' % file_lines
        print(line)
        for s in (src or []):
            print(s)


def process_md(chk, md, lo, hi):
    docname = os.path.basename(md)
    with open(md, encoding='utf-8', errors='replace') as fh:
        rows = fh.read().split('\n')
    counts = {'total': 0, 'full': 0, 'ok': 0, 'nofile': 0, 'oob': 0,
              'carried': 0, 'orphan': 0, 'unsupported': 0}
    carry = None
    for ln, row in enumerate(rows, 1):
        if ln < lo or ln > hi:
            continue
        paths = [(m.start(), m.end(), m.group(0))
                 for m in PATH_RE.finditer(row)]
        full = []
        for s, e, p in paths:
            m = LINE_RE.match(row, e)
            if m:
                full.append((s, e, int(m.group(1)),
                             int(m.group(2) or m.group(1)), p, m.end()))
        taken = [(s, e) for s, e, _, _, _, _ in full]
        prev_end = 0

        def anchor_ctx(s):
            return row[max(0, s - 40):s]

        # —— 全锚（路径紧贴 :N），路径序 ——
        for s, e, a, b, p, mend in full:
            counts['total'] += 1
            counts['full'] += 1
            f = chk.resolver.resolve(p)
            ctx40 = anchor_ctx(s)
            if f is None:
                chk.emit('NOFILE', docname, ln, p, a, b, ctx40)
                counts['nofile'] += 1
            else:
                L = chk.lines_of(f)
                n = wc_l(L)
                if a < 1 or b > n or a > b:
                    chk.emit('OOB', docname, ln, f, a, b, ctx40, file_lines=n)
                    counts['oob'] += 1
                else:
                    _finish_ok(chk, docname, ln, f, a, b, ctx40, False,
                               support_segment(row, s, prev_end,
                                               chk.support_len), counts)
            carry = f
            prev_end = mend

        # —— 短锚（:N），位置序；跳过已被全锚占用的 ——
        for m in LINE_RE.finditer(row):
            s = m.start()
            if any(ps <= s < pe or (ps < s and s < pe + 1
                                    and row[pe:s].strip() == '')
                   for ps, pe in taken):
                continue
            if any(ps < s < pe for ps, pe, _ in paths):
                continue
            a = int(m.group(1))
            b = int(m.group(2) or a)
            left = [p for ps, pe, p in paths if pe <= s]
            ctx40 = anchor_ctx(s)
            counts['total'] += 1
            if left:
                p = left[-1]
                f = chk.resolver.resolve(p)
                if f is None:
                    chk.emit('NOFILE', docname, ln, p, a, b, ctx40)
                    counts['nofile'] += 1
                    carry = None
                else:
                    L = chk.lines_of(f)
                    n = wc_l(L)
                    if a < 1 or b > n or a > b:
                        chk.emit('OOB', docname, ln, f, a, b, ctx40,
                                 file_lines=n)
                        counts['oob'] += 1
                    else:
                        _finish_ok(chk, docname, ln, f, a, b, ctx40, False,
                                   support_segment(row, s, prev_end,
                                                   chk.support_len), counts)
                    carry = f
            else:
                if carry is None:
                    chk.emit('ORPHAN', docname, ln, '-', a, b, ctx40)
                    counts['orphan'] += 1
                else:
                    L = chk.lines_of(carry)
                    n = wc_l(L)
                    if a < 1 or b > n or a > b:
                        chk.emit('OOB', docname, ln, carry, a, b, ctx40,
                                 file_lines=n)
                        counts['oob'] += 1
                    else:
                        _finish_ok(chk, docname, ln, carry, a, b, ctx40, True,
                                   support_segment(row, s, prev_end,
                                                   chk.support_len), counts)
            prev_end = m.end()
    print('-- 小结 %s: total=%d full=%d ok=%d nofile=%d oob=%d carried=%d '
          'orphan=%d unsupported=%d' % (docname, counts['total'],
                                        counts['full'], counts['ok'],
                                        counts['nofile'], counts['oob'],
                                        counts['carried'], counts['orphan'],
                                        counts['unsupported']))
    return counts


def _finish_ok(chk, docname, ln, f, a, b, ctx40, carried, seg, counts):
    """文件在、界内：打印源码行＋支撑度体检，判定 OK／CARRIED（可加 UNSUPPORTED）。"""
    L = chk.lines_of(f)
    src = chk.show_lines(L, a, b)
    idents = support_idents(seg)
    missed = chk.check_support(L, a, b, idents)
    judgment = 'CARRIED' if carried else 'OK'
    if carried:
        counts['carried'] += 1
    else:
        counts['ok'] += 1
    if missed:
        judgment += ' UNSUPPORTED ' + ','.join(missed)
        counts['unsupported'] += 1
    chk.emit(judgment, docname, ln, f, a, b, ctx40, src=src)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description='文档行锚回源打印＋支撑度体检（只读）')
    ap.add_argument('--repo', required=True, help='仓根（路径相对它）')
    ap.add_argument('mds', nargs='+', help='要检查的 md 文档')
    ap.add_argument('--width', type=int, default=170, help='源码行截宽')
    ap.add_argument('--from', dest='from_l', type=int, default=1,
                    help='只处理文档的该行起')
    ap.add_argument('--to', dest='to_l', type=int, default=10 ** 9,
                    help='只处理文档到该行')
    ap.add_argument('--support-len', dest='support_len', type=int, default=60,
                    help='支撑度上下文段长度上限')
    args = ap.parse_args(argv)

    chk = Checker(args.repo, width=args.width, support_len=args.support_len)
    tot = {'total': 0, 'nofile': 0, 'oob': 0, 'orphan': 0, 'carried': 0,
           'unsupported': 0}
    for md in args.mds:
        c = process_md(chk, md, args.from_l, args.to_l)
        for k in tot:
            tot[k] += c[k]
    bad = tot['nofile'] + tot['oob'] + tot['orphan']
    result = 'FAIL' if bad > 0 else 'PASS'
    print('DOCS-ANCHOR result=%s files=%d total=%d nofile=%d oob=%d '
          'orphan=%d carried=%d unsupported=%d'
          % (result, len(args.mds), tot['total'], tot['nofile'], tot['oob'],
             tot['orphan'], tot['carried'], tot['unsupported']))
    return 1 if bad > 0 else 0


if __name__ == '__main__':
    sys.exit(main())
