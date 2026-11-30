"""由 data/ 确定性计算：L1 topic 聚合与共现 → L2 赛道归类 → L3 覆盖实测 → L4 角色视图。

写 topics.json / topic_cooccur.csv / index_summary.json；不渲染 MD（见 render_docs.py）。
exit 0 = 全过；1 = universe_map 有缺失路径，或 other 赛道占比 ≥ 10%。
"""
from __future__ import annotations

import csv
import datetime as dt
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classify  # noqa: E402
from gh_common import BASE, DATA, iter_repos, load_yaml, log, read_json, setup_stdout, write_json  # noqa: E402

COOC_MIN_REPOS = 20
COOC_MAX_PAIRS = 3000
REPO_ROOT = BASE.parent
UNIVERSE_RE = re.compile(r"\*\*(讲透[^*]+?)\*\*|\]\((?:\./)?(讲透[^/)#]+)")


def aggregate_topics(repos, explore_by_name):
    agg: dict[str, dict] = {}
    for r in repos:
        for tp in r.get("topics") or []:
            a = agg.setdefault(tp, {"topic": tp, "repos": 0, "stars": 0, "top": [], "by_kind": {}})
            a["repos"] += 1
            a["stars"] += r["stars"]
            for k in r["seed_kind"]:
                a["by_kind"][k] = a["by_kind"].get(k, 0) + 1
            a["top"].append((r["stars"], r["full_name"]))
    out = []
    for a in agg.values():
        a["top"] = [fn for _, fn in sorted(a["top"], reverse=True)[:5]]
        e = explore_by_name.get(a["topic"])
        a.update({"curated": bool(e), "display_name": e["display_name"] if e else None,
                  "description": e["description"] if e else None, "aliases": (e["aliases"] if e else [])})
        out.append(a)
    out.sort(key=lambda a: (-a["repos"], -a["stars"], a["topic"]))
    return out


def cooccur(repos, topic_repos, min_repos=COOC_MIN_REPOS, max_pairs=COOC_MAX_PAIRS):
    """仅仓数 ≥ min_repos 的 topic 参与配对（防 N² 爆炸）；返回 (a, b, count, jaccard) 按(count, jaccard)降序截断。"""
    pair_count: dict[tuple[str, str], int] = defaultdict(int)
    for r in repos:
        tps = sorted({t for t in (r.get("topics") or []) if topic_repos.get(t, 0) >= min_repos})
        for i in range(len(tps)):
            for j in range(i + 1, len(tps)):
                pair_count[(tps[i], tps[j])] += 1
    rows = []
    for (a, b), c in pair_count.items():
        union = topic_repos[a] + topic_repos[b] - c
        rows.append((a, b, c, c / union if union else 0.0))
    rows.sort(key=lambda x: (-x[2], -x[3], x[0]))
    return rows[:max_pairs]


def is_active(r, today=None, days=365) -> bool:
    today = today or dt.date.today()
    try:
        d = dt.date.fromisoformat((r.get("pushed_at") or "")[:10])
    except ValueError:
        return False
    return 0 <= (today - d).days <= days


def track_stats(repos, rules):
    groups: dict[str, list] = defaultdict(list)
    for r in repos:
        groups[classify.resolve_track(r, rules)].append(r)
    out = {}
    for tid, t in rules.tracks.items():
        rs = sorted(groups.get(tid, []), key=lambda r: (-r["stars"], r["full_name"]))
        lists = sum(1 for r in rs if "list" in r["seed_kind"])
        out[tid] = {"id": tid, "name": t["name"], "count": len(rs), "lists": lists, "subject_only": len(rs) - lists,
                    "stars_total": sum(r["stars"] for r in rs), "active_1y": sum(1 for r in rs if is_active(r)),
                    "top": [{"full_name": r["full_name"], "stars": r["stars"], "description": r.get("description"),
                             "pushed_at": (r.get("pushed_at") or "")[:10], "topics": r.get("topics") or [],
                             "html_url": r["html_url"]} for r in rs[:15]]}
    return out


def universes_from_readme(readme: Path) -> list[str]:
    """根 README §一 A–D：粗体 **讲透X** 与链接 (讲透X) 两种格式都收；名字截到首个空白/全角括号。"""
    text = readme.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"^## 一、.*?(?=^## 二、)", text, re.S | re.M)
    out: list[str] = []
    for a, b in UNIVERSE_RE.findall(m.group(0) if m else ""):
        n = re.split(r"[\s（(]", a or b)[0]
        if n and n not in out:
            out.append(n)
    return out


def coverage(universe_map, stats, repo_root):
    """实测覆盖：✅ 有 deep 目标且存在 / 🟡 仅 topic 级 / ❌ 无目标或全缺失。"""
    per, missing = {}, []
    for tid, st in stats.items():
        targets = (universe_map.get("tracks") or {}).get(tid) or []
        ok = [t for t in targets if (repo_root / t["path"]).exists()]
        bad = [t["path"] for t in targets if not (repo_root / t["path"]).exists()]
        missing += [f"{tid} -> {p}" for p in bad]
        deep = any(t.get("level") == "deep" for t in ok)
        per[tid] = {"status": "✅" if deep else ("🟡" if ok else "❌"), "targets": ok, "targets_missing": bad}
        st.update(per[tid])
    return per, missing


def gaps(stats):
    return [tid for tid, st in sorted(stats.items(), key=lambda kv: (-kv[1]["count"], -kv[1]["stars_total"]))
            if st["status"] == "❌"]


def reverse_table(stats, universes):
    """宇宙 → 覆盖它的赛道。按路径段匹配：目标路径任一段等于宇宙名即算（讲透模型/讲透PyTorch → 讲透PyTorch）。"""
    rev = {u: [] for u in universes}
    for tid, st in sorted(stats.items(), key=lambda kv: -kv[1]["count"]):
        for t in st["targets"]:
            for u in universes:
                if u in t["path"].split("/") and tid not in rev[u]:
                    rev[u].append(tid)
    return rev


def roles_view(universe_map, stats):
    out = []
    for role in universe_map.get("roles") or []:
        tracks = []
        for tid in role["tracks"]:
            st = stats.get(tid)
            if st:
                tracks.append({"id": tid, "name": st["name"], "count": st["count"], "status": st["status"],
                               "targets": st["targets"], "top5": st["top"][:5]})
        out.append({"id": role["id"], "name": role["name"], "checkpoints": role.get("checkpoints") or [], "tracks": tracks})
    return out


def main() -> int:
    setup_stdout()
    repos = list(iter_repos())
    explore = read_json(DATA / "explore_topics.json")
    explore_by_name = {t["name"]: t for t in explore["topics"] if t.get("name")}
    manifest = read_json(DATA / "fetch_manifest.json")
    rules = classify.load_rules()
    topics = aggregate_topics(repos, explore_by_name)
    write_json({"snapshot": manifest["snapshot"], "count": len(topics), "curated": sum(1 for t in topics if t["curated"]),
                "explore_total": explore["count"], "explore_incomplete": explore.get("incomplete", False), "topics": topics},
               DATA / "topics.json")
    pairs = cooccur(repos, {t["topic"]: t["repos"] for t in topics})
    with open(DATA / "topic_cooccur.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["topic_a", "topic_b", "count", "jaccard"])
        w.writerows([(a, b, c, f"{j:.4f}") for a, b, c, j in pairs])
    stats = track_stats(repos, rules)
    umap = load_yaml(BASE / "universe_map.yaml")
    _, missing = coverage(umap, stats, REPO_ROOT)
    universes = universes_from_readme(REPO_ROOT / "README.md")
    summary = {
        "snapshot": manifest["snapshot"], "mode": manifest["mode"],
        "stats": {"repos": len(repos), "lists": sum(1 for r in repos if "list" in r["seed_kind"]),
                  "subject_only": sum(1 for r in repos if r["seed_kind"] == ["subject"]),
                  "topics": len(topics), "curated_topics": sum(1 for t in topics if t["curated"]),
                  "cooccur_pairs": len(pairs), "explore_topics": explore["count"]},
        "A": manifest["A_declared"], "B": manifest["B_harvested"], "C": manifest["C_unique"],
        "drift_ratio": manifest["drift_ratio"], "api_calls": manifest["api_calls"],
        "seeds": manifest["seeds"], "overlap": manifest["overlap"],
        "tracks": stats, "track_order": [tid for tid, _ in sorted(stats.items(), key=lambda kv: -kv[1]["count"])],
        "gaps": gaps(stats), "targets_missing": missing, "universes": reverse_table(stats, universes),
        "roles": roles_view(umap, stats),
    }
    write_json(summary, DATA / "index_summary.json")
    other_ratio = stats[rules.default]["count"] / len(repos) if repos else 1.0
    log(f"repos={len(repos)} topics={len(topics)} tracks={len(stats)} gaps={len(summary['gaps'])} "
        f"other={other_ratio:.1%} missing_targets={len(missing)} universes={len(universes)}")
    if missing:
        log(f"什么错: universe_map 有 {len(missing)} 条路径不存在 为什么: 目录改名或路径写错 怎么修: 修正 universe_map.yaml → {missing[:5]}")
        return 1
    if other_ratio >= 0.10:
        log(f"什么错: other 赛道占比 {other_ratio:.1%} ≥ 10% 为什么: tracks.yaml 规则覆盖不足 怎么修: 扩 topics/keywords 或加 overrides 后重跑")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
