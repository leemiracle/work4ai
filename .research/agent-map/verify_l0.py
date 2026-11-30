#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""真实门：L0-AGENTS.md 与 C:\workspace 顶层双向一致 + 紧凑门（≤150 行）。

用法：python verify_l0.py [--l0 L0-AGENTS.md] [--root C:/workspace] [--max-lines 150]
exit 0 = 通过；1 = 不一致或超行。
"""
import argparse
import re
import sys
from pathlib import Path

CJK = "\u4e00-\u9fff"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--l0", default=str(Path(__file__).with_name("L0-AGENTS.md")))
    ap.add_argument("--root", default="C:/workspace")
    ap.add_argument("--max-lines", type=int, default=150)
    a = ap.parse_args()
    text = Path(a.l0).read_text(encoding="utf-8")
    n = len(text.splitlines())

    # 只看表格行里的反引号 token，且形状像顶层名字（无内部路径）；排除「已不存在」与 hub 节
    body = re.sub(r"(?s)^## 已不存在.*?(?=^## |\Z)", "", text, flags=re.M)
    body = re.sub(r"(?s)^## hub.*?(?=^## )", "", body, flags=re.M)
    names = set()
    for line in body.splitlines():
        if not line.startswith("|"):
            continue
        for m in re.finditer(r"`([^`\n]+)`", line):
            s = m.group(1).strip()
            if s.endswith("/") and "/" not in s.rstrip("/"):
                names.add(s.rstrip("/"))
            elif "/" not in s and re.match(r"^[\w.\-" + CJK + r"]+$", s):
                names.add(s)
    # 入口列 / 说明里的仓内文件与子目录不是顶层条目
    skip = {"PROGRESS.md", "DECISIONS.md", "INDEX.md", "README.md", "METHOD.md", "META-RULES.md",
            "CLAUDE.md", "RESOURCE_INDEX.md", "00-executive-summary.md",
            "Hyperscan-原理详解.md", "exam-wave-22-eval-report.md", "aima", "bpf-developer-tutorial",
            "gltut", "lean-4.33.1-windows", "remote", "work4ai", "README"}
    table = names - skip
    table.add("AGENTS.md")  # AGENTS.md 自身是条目

    disk = {p.name for p in Path(a.root).iterdir()} - {"work4ai"}
    fiction = sorted(table - disk)   # 表有盘无 → 虚构
    missed = sorted(disk - table)    # 盘有表无 → 遗漏

    ok = n <= a.max_lines
    print(f"lines={n} (max {a.max_lines})", "OK" if ok else "FAIL")
    print(f"table entries={len(table)} disk entries={len(disk)}")
    if fiction:
        ok = False
        print("FICTION (in table, not on disk):", fiction)
    if missed:
        ok = False
        print("MISSED (on disk, not in table):", missed)
    print("bidirectional OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
