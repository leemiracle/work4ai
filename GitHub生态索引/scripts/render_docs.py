"""由 data/ 确定性渲染 01–04 四份 MD 与 README 统计块。只读 data/，不网络、不计算指标；渲染函数均为纯函数，文件 I/O 仅 load_pairs()/main()。"""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gh_common import BASE, DATA, log, read_json, read_json_gz, setup_stdout  # noqa: E402

NAV = "[README](README.md) · [01 赛道](01-awesome赛道全景.md) · [02 topic](02-topic全景与共现.md) · [03 对接](03-对接矩阵.md) · [04 角色](04-角色学习路径.md)"
FENCE = "`" * 3                                              # mermaid 围栏（不用字面量，避免闭合本文件代码块）


def fmt(n: int) -> str:
    return f"{int(n):,}"


def esc(s) -> str:
    return (s or "").replace("|", "\\|").replace("\n", " ").strip()


def nid(name: str) -> str:
    """mermaid 节点 id：非字母数字一律下划线（c++ / c# / machine-learning）。"""
    return re.sub(r"\W", "_", name, flags=re.ASCII)


def rel(p: str) -> str:
    """仓库相对路径 → Markdown 链接目标：空格编码为 %20（与仓库 linkcheck 的解码规则一致）。"""
    return p.replace(" ", "%20")


def ordered_tracks(S: dict) -> list[str]:
    """赛道渲染顺序：track_order（仓数降序）原序，兜底 other 置末；计数不变。"""
    order = [t for t in S["track_order"] if t != "other"]
    return (order + ["other"]) if "other" in S["track_order"] else order


def head(title: str, S: dict) -> str:
    st = S["stats"]
    gates_ok = S.get("gates_ok", True)                          # 旧 summary 无此键 → 视为通过（渲染层不猜门）
    banner = "" if gates_ok else f"> ⚠️ 门未过: {'; '.join(S.get('gate_reasons') or ['gates_ok=False'])}\n"
    return (f"# {title}\n\n"
            f"> 数据快照：{S['snapshot'][:10]} · 来源：GitHub Search API（13 种子：8 清单型全量 + 5 主题型 Top-150）· 模式：{S['mode']}\n"
            f"> 三重校验：A 声称 {fmt(S['A'])} · B 抓取 {fmt(S['B'])} · 漂移 {S['B'] - S['A']:+d}（{S['drift_ratio']:.3%}，门 2 <1% {'通过' if gates_ok else '未过'}）· "
            f"C 去重唯一 {fmt(S['C'])} · API 调用 {fmt(S['api_calls'])} 次\n"
            f"{banner}"
            f"> 规模：{fmt(st['repos'])} 仓（清单 {fmt(st['lists'])} · 仅主题 {fmt(st['subject_only'])}）· {fmt(st['topics'])} 个 topic（策展 {fmt(st['curated_topics'])} / explore 骨架 {fmt(st['explore_topics'])}）· 共现对 {fmt(st['cooccur_pairs'])}\n"
            f"> 导航：{NAV}\n")


def farm_tag(st: dict) -> str:
    """赛道标题后缀：仅当该赛道含农场签名仓（farm > 0）时标注，不影响计数。"""
    return f"（含农场签名 {fmt(st['farm'])}）" if st.get("farm", 0) > 0 else ""


def repo_table(rows: list[dict]) -> str:
    out = ["| # | 仓库 | ★ | 最近 push | 一句话 |", "|---:|---|---:|---|---|"]
    for i, r in enumerate(rows, 1):
        out.append(f"| {i} | [{r['full_name']}]({r['html_url']}) | {fmt(r['stars'])} | {r['pushed_at']} | {esc(r['description'])[:90]} |")
    return "\n".join(out) + "\n"


def target_links(targets: list[dict]) -> str:
    return " · ".join(f"[`{t['path']}`](../{rel(t['path'])})" for t in targets)


def targets_line(targets: list[dict]) -> str:
    return ("对接：" + target_links(targets) + "\n") if targets else ""


def render_01(S: dict) -> str:
    parts = [head("01 · awesome 赛道全景", S),
             f"按 {len(S['tracks'])} 个赛道归类（规则见 [`tracks.yaml`](tracks.yaml)：加权评分——仓库名关键词 +5 / 描述关键词 +3 / 每个被赛道拥有的 topic +2；overrides 绝对优先；平分按 priority；无信号 → other）。\n"]
    for tid in ordered_tracks(S):
        st = S["tracks"][tid]
        parts.append(f"## {st['name']} `{tid}` —— {fmt(st['count'])} 仓（清单 {fmt(st['lists'])}）{farm_tag(st)} · 总星 {fmt(st['stars_total'])} · "
                     f"近一年活跃 {fmt(st['active_1y'])} · 对接 {st['status']}\n")
        parts.append(targets_line(st["targets"]))
        parts.append(repo_table(st["top"]))
    return "\n".join(parts)


def render_02(S: dict, T: dict, pairs: list[dict]) -> str:
    parts = [head("02 · topic 全景与共现", S)]
    flag = "（不完整：走了 contents API 降级，仅目录名）" if T.get("explore_incomplete") else ""
    curated = [t for t in T["topics"] if t["curated"]][:60]
    parts.append(f"## 一、策展骨架（github/explore `topics/*/index.md`）：{fmt(T['explore_total'])} 条{flag}；下方为命中本快照的策展 topic（显示 {len(curated)} 条）\n")
    parts.append("| topic | 显示名 | 仓数 | 策展描述 |\n|---|---|---:|---|")
    parts += [f"| `{t['topic']}` | {esc(t['display_name'])} | {fmt(t['repos'])} | {esc(t['description'])[:80]} |" for t in curated]
    top = T["topics"][:200]
    parts.append(f"\n## 二、长尾 topic Top {len(top)}（按仓数；✅ = github/explore 策展）\n")
    parts.append("| # | topic | 仓数 | 总星 | 策展 | Top1 仓 |\n|---:|---|---:|---:|:-:|---|")
    parts += [f"| {i} | `{t['topic']}` | {fmt(t['repos'])} | {fmt(t['stars'])} | {'✅' if t['curated'] else ''} | {t['top'][0] if t['top'] else ''} |"
              for i, t in enumerate(top, 1)]
    nb: dict[str, list[str]] = {}
    for p in pairs:
        nb.setdefault(p["topic_a"], []).append(f"`{p['topic_b']}`({fmt(int(p['count']))}, J={p['jaccard']})")
        nb.setdefault(p["topic_b"], []).append(f"`{p['topic_a']}`({fmt(int(p['count']))}, J={p['jaccard']})")
    clusters = sorted(nb.items(), key=lambda kv: -len(kv[1]))[:80]
    parts.append(f"\n## 三、共现簇（仓数 ≥20 的 topic 两两共现；每 topic 前 5 邻居，按 count·Jaccard）（显示 {len(clusters)} 个 topic）\n")
    parts.append("| topic | 前 5 共现邻居 |\n|---|---|")
    parts += [f"| `{t}` | {' · '.join(v[:5])} |" for t, v in clusters]
    overlap = list(S["overlap"].items())[:40]
    parts.append(f"\n## 四、13 种子交叉表（同时命中两种子的仓数）（显示 {len(overlap)} 对）\n")
    parts.append("| 种子对 | 共同仓数 |\n|---|---:|")
    parts += [f"| `{k.replace('&', ' ∩ ')}` | {fmt(v)} |" for k, v in overlap]
    top40 = {t["topic"] for t in top[:40]}
    edges = [p for p in pairs if float(p["jaccard"]) >= 0.25 and p["topic_a"] in top40 and p["topic_b"] in top40]
    parts.append(f"\n## 五、Top 40 topic 共现图（mermaid，边 Jaccard ≥ 0.25，{len(edges)} 条）\n")
    parts.append(FENCE + "mermaid\ngraph LR\n" + "\n".join(f"  {nid(p['topic_a'])}[{p['topic_a']}] --- {nid(p['topic_b'])}[{p['topic_b']}]" for p in edges) + "\n" + FENCE + "\n")
    return "\n".join(parts)


def render_03(S: dict) -> str:
    parts = [head("03 · 对接矩阵：赛道 → 讲透宇宙 / 前沿专题", S),
             "覆盖状态由 `build_index.py` 实测（[`universe_map.yaml`](universe_map.yaml) 为唯一真值源）：✅ 有专属讲透/课程/实验目录 · 🟡 仅前沿专题或透视文件 · ❌ 仓库无去处 · —（兜底）other 赛道按定义不对接、不计缺口。\n",
             "## 一、赛道覆盖热力表\n", "| 赛道 | 仓数 | 总星 | 状态 | 对接目标 |\n|---|---:|---:|:-:|---|"]
    for tid in ordered_tracks(S):
        st = S["tracks"][tid]
        tg = target_links(st["targets"]) or "—"
        status = "—（兜底）" if tid == "other" else st["status"]   # other 是兜底赛道，"无对接"是定义而非缺口
        parts.append(f"| {st['name']} `{tid}`{farm_tag(st)} | {fmt(st['count'])} | {fmt(st['stars_total'])} | {status} | {tg} |")
    parts.append("\n## 二、缺口清单 Top 30（❌ 赛道，按仓数 × 总星）\n")
    gaps = [t for t in S["gaps"] if t != "other"][:30]
    parts += [f"- {S['tracks'][t]['name']} `{t}` —— {fmt(S['tracks'][t]['count'])} 仓 · 总星 {fmt(S['tracks'][t]['stars_total'])} · "
              f"代表：{', '.join(r['full_name'] for r in S['tracks'][t]['top'][:3])}" for t in gaps] or ["（无缺口）"]
    parts.append(f"\n## 三、反向表：{len(S['universes'])} 个讲透宇宙 ← 覆盖它的赛道\n")
    parts.append("| 宇宙 | 覆盖赛道 |\n|---|---|")
    for u, tids in S["universes"].items():
        parts.append(f"| {u} | {' · '.join(S['tracks'][t]['name'] for t in tids) or '—（尚无 awesome 赛道对接）'} |")
    return "\n".join(parts)


def render_04(S: dict) -> str:
    parts = [head("04 · 角色学习路径", S),
             "按角色分流：每角色 3–5 个赛道 × 每赛道 Top 5 列表 + 对接篇目 + 3 条能力检查点（角色定义见 `universe_map.yaml` 的 `roles:`）。",
             f"回写 [`前沿与媒体/00-角色 × 专题推荐矩阵`](../{rel('前沿与媒体/00-角色 × 专题推荐矩阵.md')})。\n"]
    for role in S["roles"]:
        parts.append(f"## {role['name']} `{role['id']}`\n")
        parts.append("**能力检查点**：" + "；".join(role["checkpoints"]) + "\n")
        for tr in role["tracks"]:
            parts.append(f"### {tr['name']} `{tr['id']}` —— {fmt(tr['count'])} 仓 · 对接 {tr['status']}\n")
            parts.append(targets_line(tr["targets"]))
            parts.append(repo_table(tr["top5"]))
    return "\n".join(parts)


def readme_block(S: dict) -> str:
    st = S["stats"]
    cnt = Counter(t["status"] for t in S["tracks"].values())
    gaps_n = sum(1 for tid, t in S["tracks"].items() if tid != "other" and t["status"] == "❌")   # ❌ 不含 other 兜底（与 03 缺口清单同口径）
    gate = "" if S.get("gates_ok", True) else f" ⚠️ 门未过: {'; '.join(S.get('gate_reasons') or ['gates_ok=False'])}"
    return (f"<!-- STATS:START -->\n"
            f"> **数据快照 {S['snapshot'][:10]}**（{S['mode']} · API {fmt(S['api_calls'])} 次）：{fmt(st['repos'])} 仓去重入库——"
            f"清单型 8 种子全量 + 主题型 5 种子 Top-150；{fmt(st['topics'])} 个 topic（策展 {fmt(st['curated_topics'])}）；"
            f"**三重校验** A 声称 {fmt(S['A'])} ≈ B 抓取 {fmt(S['B'])}（漂移 {S['drift_ratio']:.3%}，<1% 门{'通过' if S.get('gates_ok', True) else '未过'}）· C 唯一 {fmt(S['C'])}（跨种子重叠为预期，见 02 §四）。"
            f"对接 {cnt['✅']} ✅ / "
            f"{cnt['🟡']} 🟡 / {gaps_n} ❌（不含 other 兜底），"
            f"缺口清单见 [03](03-对接矩阵.md)。{gate}\n<!-- STATS:END -->")


def load_pairs() -> list[dict]:
    """唯一的 data/ 读取点（仅 main 调用）：共现对 CSV → list[dict]，供 render_02 以纯函数消费。"""
    with open(DATA / "topic_cooccur.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> int:
    setup_stdout()
    S = read_json(DATA / "index_summary.json")
    T = read_json_gz(DATA / "topics.json.gz")
    for name, text in [("01-awesome赛道全景.md", render_01(S)), ("02-topic全景与共现.md", render_02(S, T, load_pairs())),
                       ("03-对接矩阵.md", render_03(S)), ("04-角色学习路径.md", render_04(S))]:
        text = text.rstrip("\n") + "\n"                             # 统一恰一个结尾换行（与 03 的 parts 拼接方式无关）
        (BASE / name).write_text(text, encoding="utf-8", newline="\n")     # 显式 LF：工作树与提交 blob 一致（Windows 默认会写 CRLF）
        log(f"写入 {name} ({len(text):,} chars)")
    readme = BASE / "README.md"
    txt = readme.read_text(encoding="utf-8")
    if "<!-- STATS:START -->" not in txt or "<!-- STATS:END -->" not in txt:    # 直接查标记，而不是比较替换前后（幂等重跑会误报）
        log("什么错: README 缺少 STATS 标记 为什么: <!-- STATS:START/END --> 不存在 怎么修: 恢复标记后重跑")
        return 1
    new = re.sub(r"<!-- STATS:START -->.*?<!-- STATS:END -->", lambda m: readme_block(S), txt, count=1, flags=re.S)
    readme.write_text(new, encoding="utf-8", newline="\n")
    log("README 统计块已回填")
    return 0


if __name__ == "__main__":
    sys.exit(main())
