#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""P0 盘点：C:\workspace 顶层条目 → inventory-2026-12.tsv

兼容 workspace 全景 v2 spec §4 的列（name|size|files|kind|last_commit|layer|depth_tier|status|note），
供 v2 复用；本脚本只产磁盘条目（墓碑行留 v2 P0 取证）。

- 只读；每个条目的体积/文件数/末次提交均有超时，超时标 [超时] 而非编造
- 大目录文件数上限 FILE_CAP，触顶标 [抽样]
- layer 预判来自 v2 spec §3；depth_tier 同；status 按末次修改 ≤30 天判活跃
用法：python inventory.py [--out inventory-2026-12.tsv] [--root C:/workspace]
"""
import argparse
import csv
import datetime as dt
import os
import re
import subprocess
import sys
from pathlib import Path

FILE_CAP = 20000          # 文件数触顶即抽样
DU_TIMEOUT = 25           # 秒
GIT_TIMEOUT = 8
ACTIVE_DAYS = 30

# v2 spec §3 预判 + 2026-12-01 P0 盘点修正（有 PROGRESS/DECISIONS/README 的自著知识库→B；
# 第三方教程/代码→C；空目录与散文件→E；工作业务数据→E 不入库）
LAYER = {}
for n in "rl rl-v2 model model-v2 ai-os ai agent-guide AI基础设施研究 AI编译器研究 AI学习路线_深度版 Paper2Agent agi-venture ai-atlas ai-os-dd ai-lab-landscape aiplugin-starkylin".split():
    LAYER[n] = "A"
for n in "essence growth-hub gongwen-mastery master-equivalent sci sci-os 政治 社科 自然科学 math exam harness-meta k8s network-private hpc".split():
    LAYER[n] = "B"
for n in "CNTK Foundations-of-LLMs cracking-the-data-science-interview earthly mips-sim aima-experiments gluon-api tvm-test kylinos phytium jetbra qiubaiying.github.io 图形学 compute-network".split():
    LAYER[n] = "C"
for n in "tools android-os gpu".split():
    LAYER[n] = "D"
for n in "analytics collaboration codegen cache custom-templates android-battery android-logs android-performance android-screenshots 诚泰--工程部 script-tools".split():
    LAYER[n] = "E"
LAYER.update({".mcp-data": "E", ".pytest_cache": "E", "ProgramData": "E", "conda.html": "E",
              "storyshi.ab": "E", "opencode-upgrade-2026-07-25.md": "E", "project-doc.md": "E", "AGENTS.md": "E",
              "_archive-2026-12": "E"})  # 2026-12-01 物理收编 ③ 隔离区


def run(cmd, cwd=None, timeout=GIT_TIMEOUT):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return r.returncode, (r.stdout or "").strip()
    except (subprocess.TimeoutExpired, OSError):
        return 124, ""


def size_mb(p: Path):
    rc, out = run(["du", "-sm", str(p)], timeout=DU_TIMEOUT)
    if rc != 0:
        return "[超时]"
    m = re.match(r"(\d+)", out)
    return f"{m.group(1)}" if m else "[超时]"


def count_files(p: Path, is_git: bool):
    if is_git:
        rc, out = run(["git", "ls-files"], cwd=str(p))
        if rc == 0:
            tracked = len([l for l in out.splitlines() if l.strip()])
            # 未跟踪也算，但封顶
            rc2, out2 = run(["git", "ls-files", "--others", "--exclude-standard"], cwd=str(p))
            others = len(out2.splitlines()) if rc2 == 0 else 0
            total = tracked + others
            return total, total >= FILE_CAP
    # 非 git：封顶计数
    n = 0
    for _, _, files in os.walk(p):
        n += len(files)
        if n >= FILE_CAP:
            return n, True
    return n, False


def last_commit(p: Path, is_git: bool):
    if not is_git:
        return ""
    rc, out = run(["git", "log", "-1", "--format=%cs"], cwd=str(p))
    return out if rc == 0 else ""


def dirty(p: Path, is_git: bool):
    if not is_git:
        return None
    rc, out = run(["git", "status", "--porcelain"], cwd=str(p), timeout=15)
    if rc != 0:
        return None
    return bool(out.strip())


def newest_mtime(p: Path):
    """目录：取自身 mtime（顶层增删）；文件：自身 mtime。不递归（太大）。"""
    try:
        return dt.date.fromtimestamp(p.lstat().st_mtime).isoformat()
    except OSError:
        return ""


def readme_title(p: Path):
    if p.is_file():
        return ""
    for name in ("README.md", "readme.md", "README.MD", "README", "Readme.md", "readme"):
        f = p / name
        if f.is_file():
            try:
                head = f.read_text(encoding="utf-8", errors="replace")[:4000]
            except OSError:
                return ""
            for line in head.splitlines():
                s = line.strip()
                if s.startswith("#"):
                    return s.lstrip("#").strip()[:80]
            return ""
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="C:/workspace")
    ap.add_argument("--out", default=str(Path(__file__).with_name("inventory-2026-12.tsv")))
    ap.add_argument("--exclude", nargs="*", default=["work4ai"])
    a = ap.parse_args()
    root = Path(a.root)
    rows = []
    names = sorted(e.name for e in root.iterdir())
    for name in names:
        if name in a.exclude:
            continue
        p = root / name
        kind = "file" if p.is_file() else ("symlink" if p.is_symlink() else "dir")
        is_git = kind == "dir" and (p / ".git").exists()
        lc = last_commit(p, is_git)
        d = dirty(p, is_git)
        mt = newest_mtime(p)
        status_ref = lc or mt
        try:
            age = (dt.date.today() - dt.date.fromisoformat(status_ref[:10])).days if status_ref else None
        except ValueError:
            age = None
        if age is None:
            status = "[待查]"
        elif age <= ACTIVE_DAYS:
            status = "活跃"
        elif d:
            status = "冻结(有未提交)"
        else:
            status = "冻结"
        if kind == "file":
            size, files, sampled = str(p.stat().st_size // 1024) + "KB", 1, False
        else:
            size, (files, sampled) = size_mb(p), count_files(p, is_git)
        layer = LAYER.get(name, "[待查]")
        depth = {"A": "full", "B": "full", "C": "full", "D": "full", "E": "appendix"}.get(layer, "[待查]")
        rows.append([name, size, f"{files}{' [抽样]' if sampled else ''}", f"{kind}{'/git' if is_git else ''}",
                     lc or mt, layer, depth, status, readme_title(p)])
    cols = ["name", "size", "files", "kind", "last_commit", "layer", "depth_tier", "status", "note"]
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(cols)
        w.writerows(rows)
    print(f"wrote {len(rows)} rows -> {a.out}")
    bad = [r for r in rows if "[待查]" in (r[5], r[6], r[7])]
    print(f"[待查] 残留: {len(bad)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
