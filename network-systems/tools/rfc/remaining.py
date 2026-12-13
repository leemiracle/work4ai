#!/usr/bin/env python3
"""列出 SELECTION 中尚未完成深度解析的 RFC 编号。"""
import re
import glob
import os

BASE = os.path.join(os.path.dirname(__file__), '..', '..', 'knowledge', 'rfc')


def main():
    sel = []
    sel_path = os.path.join(BASE, 'SELECTION.md')
    for line in open(sel_path, encoding='utf-8'):
        for m in re.finditer(r'rfc(\d{3,4})-', line):
            sel.append(int(m.group(1)))
    done = set()
    for f in glob.glob(os.path.join(BASE, 'analysis', '*.md')):
        name = os.path.basename(f)
        m = re.match(r'rfc0*(\d+)-', name)
        if m:
            done.add(int(m.group(1)))
    remaining = [n for n in dict.fromkeys(sel) if n not in done]
    print('sel total:', len(dict.fromkeys(sel)), '| done:', len(done & set(sel)), '| remaining:', len(remaining))
    print(remaining)


if __name__ == '__main__':
    main()
