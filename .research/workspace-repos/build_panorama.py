#!/usr/bin/env python3
"""从 inventory TSV + ghosts TSV + results/*.json 生成本地仓库全景的总表/附录/历史去向（幂等，按标记注释替换）。
坏卡（json.loads 失败）响亮退出：[卡损坏] <文件>: <原因> 到 stderr，exit 1——不会把损坏卡静默渲染成空行。"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

RESEARCH = Path(__file__).resolve().parent
PANORAMA = RESEARCH.parents[1] / "本地仓库全景-Cworkspace迭代索引.md"
T_START, T_END = "<!-- table:start -->", "<!-- table:end -->"
A_START, A_END = "<!-- appendix:start -->", "<!-- appendix:end -->"
G_START, G_END = "<!-- ghosts:start -->", "<!-- ghosts:end -->"
S_START, S_END = "<!-- assets:start -->", "<!-- assets:end -->"   # §3b 可合并资产表：标记已就位，生成器逻辑下轮刷新补
ESSENCE_MAX, ACTION_MAX = 120, 60
LAYER_NAME = {"A": "A · 自有 AI/研究项目", "B": "B · 自有知识库", "C": "C · 外部参考库",
              "D": "D · 基建/工具/工作目录", "墓碑": "墓碑 · 已收编 / 已删除 / 去向不明"}


def cut(s: str, n: int) -> str:
    s = (s or "").replace("|", "｜").replace("\n", " ").strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def read_tsv(p: Path) -> list[dict]:
    lines = p.read_text(encoding="utf-8").splitlines()
    hdr = lines[0].split("\t")
    return [dict(zip(hdr, l.split("\t"))) for l in lines[1:] if l.strip()]


def build_tables(rows: list[dict], results: Path) -> tuple[str, str]:
    card: dict[str, dict] = {}
    for p in results.glob("*.json"):
        try:
            card[p.stem] = json.loads(p.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            # 坏卡不得静默成 {}（否则总表出一行空本质而绿灯）；SystemExit(字符串) 由解释器打到 stderr 并以 1 退出
            raise SystemExit(f"[卡损坏] {p.name}: {e}；修复后重跑或先跑 validate_cards.py")
    by_layer: dict[str, list[str]] = {k: [] for k in "ABCD"}
    tomb: list[str] = []
    apx: list[str] = []
    for r in rows:
        b = card.get(r["name"], {}).get("基本信息", {}) or {}
        if r["depth_tier"] == "tombstone":
            tomb.append(f"| 墓碑 | **{r['name']}** | {cut(b.get('一句话本质', ''), ESSENCE_MAX)} | → {r['fate']} | {r['status']} |")
            continue
        if r["depth_tier"] == "appendix":
            apx.append(f"| `{r['name']}` | {r['kind']} | {r['size']} / {r['files']} 文件 | {cut(r['note'] or '—', 80)} |")
            continue
        action = cut(card.get(r["name"], {}).get("与work4ai关系", {}).get("建议动作", "⏳ 待补"), ACTION_MAX)
        by_layer[r["layer"]].append(
            f"| {r['layer']} | **{r['name']}** | {cut(b.get('一句话本质', ''), ESSENCE_MAX)} | {action} | {r['status']} |")
    out = ["| 层 | 条目 | 一句话本质 | 建议动作 | 状态 |", "|---|---|---|---|---|"]
    for L in "ABCD":
        if by_layer[L]:
            out += [f"| **{LAYER_NAME[L]}** | | | | |"] + by_layer[L]
    out += [f"| **{LAYER_NAME['墓碑']}** | | | | |"] + tomb
    apx_out = ["| 条目 | kind | 规模 | 说明 |", "|---|---|---|---|"] + apx
    return "\n".join(out), "\n".join(apx_out)


def build_ghosts(ghosts: Path) -> str:
    if not ghosts.exists():
        return "（ghosts TSV 不存在）"
    out = ["| 已消失名字 | 去向 | 证据 |", "|---|---|---|"]
    out += [f"| {r['name']} | {r['fate']} | {cut(r.get('evidence', ''), 80)} |" for r in read_tsv(ghosts)]
    return "\n".join(out)


def splice(text: str, start: str, end: str, block: str) -> str:
    i, j = text.find(start), text.find(end)
    if i < 0 or j < 0 or j < i:
        raise SystemExit(f"标记缺失或顺序错误：{start!r} / {end!r}")
    return text[: i + len(start)] + "\n" + block + "\n" + text[j:]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tsv", type=Path, default=RESEARCH / "inventory-2026-12.tsv")
    ap.add_argument("--ghosts", type=Path, default=RESEARCH / "ghosts-2026-12.tsv")
    ap.add_argument("--results", type=Path, default=RESEARCH / "results")
    ap.add_argument("--panorama", type=Path, default=PANORAMA)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    table, apx = build_tables(read_tsv(a.tsv), a.results)
    ghosts = build_ghosts(a.ghosts)
    if a.dry_run:
        print(table); print(); print(apx); print(); print(ghosts); return 0
    text = a.panorama.read_text(encoding="utf-8")
    for s, e, blk in ((T_START, T_END, table), (A_START, A_END, apx), (G_START, G_END, ghosts)):
        text = splice(text, s, e, blk)
    # 全景文件为 LF 行尾（core.autocrlf=input）；Windows 默认 write_text 会写成 CRLF，显式保持 LF 以守住 §6 字节不变
    a.panorama.write_text(text, encoding="utf-8", newline="\n")
    print(f"spliced into {a.panorama.name}: 总表 {table.count(chr(10) + '| ')} 行 / 附录 {apx.count(chr(10) + '| `')} 行 / 去向 {ghosts.count(chr(10) + '| ')} 行")
    return 0


if __name__ == "__main__":
    sys.exit(main())
