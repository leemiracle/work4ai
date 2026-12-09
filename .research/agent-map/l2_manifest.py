#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""L2 铺开：给每个 讲透*/README.md 在 H1 后幂等插入「智能体清单」块（实测数字，非模板）。

块内容按宇宙实测：md 数 / 总文件 / 00 章链接（仅存在者）/ 子家族数 / experiments py 数 / 看板存在。
标记：<!-- L2-MANIFEST:START ... --> … <!-- L2-MANIFEST:END -->；重跑替换不叠加。

用法：
  python l2_manifest.py --dry-run [--limit 3]     # 只打印将要写入的块
  python l2_manifest.py --apply                   # 写入全部 讲透*/README.md
  python l2_manifest.py --check                   # 校验：块存在且数字与实测一致，否则 exit 1
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]   # work4ai/
START = "<!-- L2-MANIFEST:START"
END = "<!-- L2-MANIFEST:END -->"
PAT = re.compile(r"<!-- L2-MANIFEST:START.*?" + re.escape(END), re.S)


def measure(d: Path):
    md = total = 0
    for p in d.rglob("*"):
        if p.is_file():
            total += 1
            if p.suffix.lower() == ".md":
                md += 1
    ch00 = sorted(p.name for p in d.glob("00-*.md"))
    subs = sorted(p.name for p in d.iterdir() if p.is_dir() and (p / "README.md").exists())
    exp = d / "experiments"
    exp_py = len(list(exp.rglob("*.py"))) if exp.exists() else 0
    dash = any(d.rglob("dashboard.html"))
    return dict(md=md, total=total, ch00=ch00, subs=subs, exp_py=exp_py, dash=dash)


def render(d: Path, m) -> str:
    hot = "本 README 篇目表"
    if m["ch00"]:
        hot += " + " + " / ".join(f"[{n}]({n})" for n in m["ch00"][:4])
    warm = f"正文 {m['md']} 篇 md（目录共 {m['total']} 文件）"
    cold = []
    if m["exp_py"]:
        cold.append(f"`experiments/` {m['exp_py']} 个 py")
    if m["dash"]:
        cold.append("HTML 看板")
    cold.append("五幕「直觉」节")
    line2 = f"🌤 {warm}，任务命中才读 · ❄️ 勿默认读：{' / '.join(cold)}。"
    if m["subs"]:
        shown = "、".join(m["subs"][:6]) + (f" 等 {len(m['subs'])} 个" if len(m["subs"]) > 6 else "")
        line2 += f" 子家族 {len(m['subs'])}（各读其 README）：{shown}。"
    return (f"{START} (l2_manifest.py 2026-12-01) -->\n"
            f"> **智能体清单 L2**：🔥 先读 {hot}。\n> {line2}\n"
            f"{END}")


def upsert(text: str, block: str) -> str:
    if PAT.search(text):
        return PAT.sub(lambda _: block, text, count=1)
    lines = text.split("\n")
    i = 0
    if lines and lines[0].lstrip("﻿").startswith("---"):
        i = 1
        while i < len(lines) and not lines[i].startswith("---"):
            i += 1
        i += 1
    after_fm = i                      # frontmatter 之后的位置（无 H1 时的插入点）
    while i < len(lines) and not lines[i].startswith("# "):
        i += 1
    if i >= len(lines):
        lines[after_fm:after_fm] = [block, ""]
        return "\n".join(lines)
    lines[i + 1:i + 1] = ["", block]
    return "\n".join(lines)


EXCLUDE_PARTS = {".git", ".claude", "code领域", "code-projects", ".research", "node_modules", "top-cs-projects"}
STUB_MD = 2   # md ≤ 2 且无 00 章 = 骨架占位，不插块（父家族 README 已列；插了只是样板）


def discover():
    """结构无关：任何父目录名以「讲透」开头的 README.md（兼容根级 讲透X/ 与 讲透宇宙/0X/讲透X/ 两种布局）。"""
    out = []
    for p in ROOT.rglob("README.md"):
        parts = p.relative_to(ROOT).parts   # 相对路径：worktree 本身位于 .claude/worktrees/ 下，绝对路径会误触排除
        if len(parts) < 2 or not parts[-2].startswith("讲透"):
            continue
        if any(x in EXCLUDE_PARTS for x in parts[:-1]):
            continue
        out.append(p)
    return sorted(out)


def is_stub(m) -> bool:
    return m["md"] <= STUB_MD and not m["ch00"]


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--apply", action="store_true")
    g.add_argument("--check", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    readmes = discover()
    if a.limit:
        readmes = readmes[: a.limit]
    stale, written, errors = [], 0, []
    stubs = 0
    for rm in readmes:
        try:
            m = measure(rm.parent)
            block = render(rm.parent, m)
            text = rm.read_text(encoding="utf-8")
        except Exception as e:  # noqa: BLE001
            errors.append((rm, str(e)))
            continue
        if a.dry_run:
            print(f"=== {rm.parent.name}: md={m['md']} total={m['total']} ch00={len(m['ch00'])} subs={len(m['subs'])} exp_py={m['exp_py']}")
            try:
                print(upsert(text, block).split("\n")[0])
                print(block, "\n")
            except Exception as e:  # noqa: BLE001
                errors.append((rm, str(e)))
            continue
        if is_stub(m):
            stubs += 1
            if a.dry_run:
                print(f"=== {rm.parent.name}: STUB (md={m['md']}) skip\n")
                continue
            if PAT.search(text):          # 骨架不应带块（曾是非骨架后缩水）→ 摘除
                if a.check:
                    stale.append(rm.parent.name + " (stub has block)")
                    continue
                rm.write_text(PAT.sub("", text).replace("\n\n\n", "\n\n"), encoding="utf-8")
                written += 1
            continue
        if a.check:
            cur = PAT.search(text)
            if not cur or cur.group(0) != block:
                stale.append(rm.parent.name)
            continue
        try:
            new = upsert(text, block)
        except Exception as e:  # noqa: BLE001
            errors.append((rm, str(e)))
            continue
        if new != text:
            rm.write_text(new, encoding="utf-8")
            written += 1
    if errors:
        print("ERRORS:", errors)
    if a.check:
        print(f"checked={len(readmes)} stubs={stubs} stale={len(stale)}", stale[:10])
        return 1 if stale or errors else 0
    if a.apply:
        print(f"apply: readmes={len(readmes)} stubs={stubs} written={written} errors={len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
