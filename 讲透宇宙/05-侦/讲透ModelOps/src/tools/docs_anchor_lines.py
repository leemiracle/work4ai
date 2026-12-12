#!/usr/bin/env python3
"""打印文档里每个「路径:行号」锚所指的源码整行，供主会话整行对读（机器闸只查路径存在与界内，查不出「锚指到别的行」）。

用法：
  python3 -B docs_anchor_lines.py <仓根> <md> [--around 90] [--max-lines 4] [--only 子串] [--from N] [--to N]
    --around N   每个锚左右各打印 N 个字符的文档原文（默认 90）
    --max-lines K 锚行段不超过 K 行时整段打印，否则只打首 2 行与末 1 行（默认 4）
    --only 子串  只打印路径含该子串的锚
    --from/--to  只打印文档第 N 行到第 M 行里的锚
锚正则与 DOCS 任务书机械闸同款：带扩展名路径 + 无扩展名的 Makefile／VERSION／docker/*/Dockerfile。
退出码恒 0；越界锚以 `!! OOB` 标出。
"""
import os
import re
import sys

PAT = re.compile(r"`?((?:[\w./\-]+\.(?:py|pyi|md|jinja|yml|yaml|toml|sh|json|cff|in|txt|cfg|ini|proto|h|cc|cu|js|ts|rs|go|java))|Makefile|VERSION|docker/[\w\-]+/Dockerfile):(\d+)(?:-(\d+))?")


def opt(name, default):
    return type(default)(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    repo, md = args[0], args[1]
    around = opt("--around", 90)
    max_lines = opt("--max-lines", 4)
    only = opt("--only", "")
    lo = opt("--from", 1)
    hi = opt("--to", 10 ** 9)
    doc = open(md, encoding="utf-8").read().split("\n")
    cache = {}

    def lines(f):
        if f not in cache:
            cache[f] = open(os.path.join(repo, f), encoding="utf-8", errors="replace").read().split("\n")
        return cache[f]

    k = 0
    for d, text in enumerate(doc, 1):
        if d < lo or d > hi:
            continue
        for m in PAT.finditer(text):
            rel, a, b = m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))
            if only and only not in rel:
                continue
            k += 1
            ctx = text[max(0, m.start() - around):m.end() + 30]
            print("[%d] #%d %s:%d-%d  (doc L%d)" % (k, k, rel, a, b, d))
            print("     文: …%s…" % ctx.strip())
            fp = os.path.join(repo, rel)
            if not os.path.isfile(fp):
                print("     !! NOFILE")
                continue
            L = lines(fp)
            n = len(L) - (1 if L and L[-1] == "" else 0)
            if a < 1 or b > n or a > b:
                print("     !! OOB (file %d lines)" % n)
                continue
            show = list(range(a, b + 1))
            if len(show) > max_lines:
                show = show[:2] + [None] + show[-1:]
            for i in show:
                print("     %s| %s" % ("      …" if i is None else "%6d" % i, "" if i is None else L[i - 1][:200]))
    print("TOTAL anchors printed: %d" % k)


if __name__ == "__main__":
    main()
