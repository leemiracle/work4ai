#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""w4_link_check.py — 组 README 相对链接检查。

用法：python3 -B w4_link_check.py <README.md>

抽正文里所有 `](相对路径)` 形式的链接（去掉 `#锚点`、忽略 http(s)://），
逐个检查文件／目录是否存在（相对 README 所在目录）；锚文本形如
`[x](a/b/README.md)` 也算。输出每条坏链一行，末行
`LINKS total=<n> broken=<m>`；broken>0 退出码 1。

兼容 Python 3.8 与 3.12，仅标准库，不联网。
"""

import argparse
import os
import re
import sys

LINK_RE = re.compile(r'\]\(([^)]+)\)')


def read_text(path):
    with open(path, 'rb') as fh:
        data = fh.read()
    return data.decode('utf-8', errors='replace')


def collect_targets(text):
    """正文里 `](target)` 的目标：去 #锚点、忽略外链与纯锚点链接。"""
    targets = []
    for m in LINK_RE.finditer(text):
        target = m.group(1).strip()
        if target.startswith(('http://', 'https://')):
            continue
        if '#' in target:
            target = target.split('#', 1)[0].strip()
        if target == '':
            continue  # 纯 #锚点（同文件内跳转）
        targets.append(target)
    return targets


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            try:
                stream.reconfigure(encoding='utf-8')
            except Exception:
                pass
    parser = argparse.ArgumentParser(
        prog='w4_link_check.py', description='组 README 相对链接检查')
    parser.add_argument('readme', metavar='README.md')
    args = parser.parse_args(argv)

    readme = os.path.abspath(args.readme)
    base = os.path.dirname(readme)
    text = read_text(readme)
    targets = collect_targets(text)
    broken = 0
    for target in targets:
        if not os.path.exists(os.path.join(base, target)):
            sys.stdout.write('BROKEN\t%s\n' % target)
            broken += 1
    sys.stdout.write('LINKS total=%d broken=%d\n' % (len(targets), broken))
    return 1 if broken else 0


if __name__ == '__main__':
    sys.exit(main())
