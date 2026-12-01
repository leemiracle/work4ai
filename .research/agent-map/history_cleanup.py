#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""仓库历史清理（filter-repo）编排器 · 分档执行，最危险的一步由人逐条执行。

  --plan         打印测量 + 将执行的命令 + 影响面（只读）
  --preflight    检查协调前置条件 → exit 0/1（只读）
  --backup       bundle 全引用快照到 C:\workspace\work4ai-pre-rewrite-<ts>.bundle + md5 入账本（零风险）
  --execute H0   只做 H0：删 tmp_pack 垃圾 → reflog expire → gc --prune=now → 对比 count-objects

H1/H3 的 filter-repo 命令由 --plan 打印，不封装执行（spec §3 D1）。
"""
import argparse
import datetime as dt
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEDGER = ROOT / ".research/agent-map/history-cleanup-ledger.md"
DUMP_RE = r"(deepwiki/|repo-docs/|knowledge-graph|/understand/|wiki_full\.md|/onboarding/)"
BUNDLE_DIR = Path("C:/workspace")


def git(*a, check=True, timeout=900):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(a)} → {r.returncode}\n{r.stderr[-800:]}")
    return r.stdout.strip()


def count_objects():
    d = {}
    for line in git("count-objects", "-vH").splitlines():
        k, v = line.split(":", 1)
        d[k.strip()] = v.strip()
    return d


def plan():
    print("== 测量基线 ==")
    for k in ("count", "size", "in-pack", "size-pack"):
        print(f"  {k}: {count_objects().get(k)}")
    print("  HEAD:", git("rev-parse", "--short", "HEAD"), "origin/main:", git("rev-parse", "--short", "origin/main"))
    print("\n== 影响面 ==")
    print(git("worktree", "list"))
    print("  local branches:", git("branch", "--format=%(refname:short)").replace("\n", " "))
    print("  remote branches:", git("branch", "-r", "--format=%(refname:short)").replace("\n", " "))
    print("\n== 将执行（人在协调窗口内逐条跑）==")
    print("  H0: rm .git/objects/pack/tmp_pack_* ; git reflog expire --expire=now --all ; git gc --prune=now")
    print("  H1: git filter-repo --force --invert-paths --path-glob '*/node_modules/*'")
    print(f"  H3(+H1): git filter-repo --force --invert-paths --path-glob '*/node_modules/*' --path-regex '{DUMP_RE}'")
    print("        然后：从 bundle 克隆 git archive <pre-sha> -- <转储路径> | tar -x 回仓库 → git add -A → commit")
    print("  push: git push --force origin main  （之后所有 worktree 重建、所有会话 reset --hard origin/main）")


def preflight():
    ok = True
    def chk(cond, msg):
        nonlocal ok
        print(("  OK   " if cond else "  FAIL ") + msg)
        ok &= bool(cond)
    print("== preflight ==")
    # 其他 git 进程（Windows：tasklist）
    try:
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq git.exe"], capture_output=True, text=True, timeout=20).stdout
        n_git = max(0, len([l for l in out.splitlines() if "git.exe" in l]) - 1)
    except Exception:  # noqa: BLE001
        n_git = -1
    chk(n_git == 0, f"其他 git 进程 = {n_git}（-1=无法检测）")
    # worktree 状态
    wt = [l for l in git("worktree", "list", "--porcelain").splitlines() if l.startswith("worktree ")]
    chk(len(wt) == 1, f"worktree 数 = {len(wt)}（重写前须 remove 到只剩主树）")
    # tmp_pack 垃圾
    packs = ROOT / ".git/objects/pack"
    junk = list(packs.glob("tmp_pack_*")) if packs.exists() else []
    print(f"  info tmp_pack 垃圾 = {len(junk)}")
    # 磁盘余量
    free_gb = shutil.disk_usage(BUNDLE_DIR).free / 2**30
    chk(free_gb >= 5, f"C: 余量 {free_gb:.1f} GB（bundle 需 ≥ 1 GB，≥5 GB 为安）")
    # 远端 backup 分支
    rb = git("branch", "-r", "--format=%(refname:short)").split()
    bk = [b for b in rb if "/backup/" in b]
    chk(not bk, f"远端 backup 分支 = {bk or '无'}（脱敏规范要求重写前删除）")
    # 主树干净
    st = git("status", "--porcelain").splitlines()
    chk(not st, f"主树 dirty 行数 = {len(st)}")
    print("preflight", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def backup():
    ts = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    out = BUNDLE_DIR / f"work4ai-pre-rewrite-{ts}.bundle"
    print("bundling →", out)
    git("bundle", "create", str(out), "--all", timeout=3600)
    git("bundle", "verify", str(out), timeout=600)
    h = hashlib.md5()
    with open(out, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    size = out.stat().st_size / 2**20
    line = (f"| {ts} | `{out.name}` | {size:.0f} MB | `{h.hexdigest()}` | HEAD {git('rev-parse', '--short', 'HEAD')} | "
            f"回滚：`git clone {out} work4ai-restored` |\n")
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    hdr = "# 历史清理账本（filter-repo 前 bundle 快照 · 每行一个可回滚点）\n\n| 时间 | bundle | 大小 | md5 | 基线 HEAD | 回滚 |\n|---|---|---|---|---|---|\n"
    old = LEDGER.read_text(encoding="utf-8") if LEDGER.exists() else hdr
    if out.name not in old:
        LEDGER.write_text(old + line, encoding="utf-8")
    print(f"OK {size:.0f} MB md5 {h.hexdigest()}  → 账本 {LEDGER.name}")
    return 0


def execute_h0():
    before = count_objects()
    packs = ROOT / ".git/objects/pack"
    for p in (packs.glob("tmp_pack_*") if packs.exists() else []):
        p.unlink(missing_ok=True)
        print("removed", p.name)
    git("reflog", "expire", "--expire=now", "--all", timeout=1800)
    git("gc", "--prune=now", timeout=3600)
    after = count_objects()
    print("before:", {k: before[k] for k in ("count", "size", "in-pack", "size-pack")})
    print("after: ", {k: after[k] for k in ("count", "size", "in-pack", "size-pack")})
    return 0


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true")
    g.add_argument("--preflight", action="store_true")
    g.add_argument("--backup", action="store_true")
    g.add_argument("--execute", choices=["H0"])
    a = ap.parse_args()
    if a.plan:
        return plan() or 0
    if a.preflight:
        return preflight()
    if a.backup:
        return backup()
    if a.execute == "H0":
        return execute_h0()
    return 1


if __name__ == "__main__":
    sys.exit(main())
