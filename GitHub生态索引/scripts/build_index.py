"""由 data/ 确定性计算：L1 topic 聚合与共现 → L2 赛道归类 → L3 覆盖实测 → L4 角色视图。

写 topics.json.gz / topic_cooccur.csv / index_summary.json；不渲染 MD（见 render_docs.py）。
exit 0 = 全过；1 = manifest 门未过（gates_ok=False）、universe_map 有路径在本分支布局下不存在，或 other 赛道占比 ≥ other_gate。
对接目标按双布局解析（R28）：universe_map 写的是 origin/main 重组后的路径或本分支旧路径皆可——
原路径存在即用；否则到 讲透宇宙/ 递归找同名目录（全后缀匹配优先，覆盖 讲透宇宙/01-学/讲透模型/讲透PyTorch 四段路径），再退回 讲透宇宙/*/<末段> 与 */<末段>；
并核对 origin/main 树是否有去处（missing_on_main 仅提示，不拦；main 树不可用时置空）。
"""
from __future__ import annotations

import csv
import datetime as dt
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classify  # noqa: E402
from gh_common import (BASE, DATA, iter_repos, load_yaml, log, read_json, setup_stdout, write_json,  # noqa: E402
                       write_json_gz)

COOC_MIN_REPOS = 20
COOC_MAX_PAIRS = 3000
REPO_ROOT = BASE.parent
UNIVERSE_RE = re.compile(r"\*\*(讲透[^*]+?)\*\*|\]\((?:\./)?(讲透[^/)#]+)")
MAIN_REF = "origin/main"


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


def is_farm(r, rules) -> bool:
    """内容农场签名（tracks.yaml farm_signatures）命中仓库名或描述——只计数不改归类（归类侧仅作无信号兜底）。"""
    hay = f"{(r.get('full_name') or '').split('/', 1)[-1]} {(r.get('description') or '')}"
    return any(sig.search(hay) for sig in rules.farm_sigs)


def track_stats(repos, rules, today=None):
    """每赛道：仓数 / 清单型数 / 总星 / 近一年活跃（相对 today=快照日，而非运行日）/ 农场签名数 / Top15。"""
    groups: dict[str, list] = defaultdict(list)
    for r in repos:
        groups[classify.resolve_track(r, rules)].append(r)
    out = {}
    for tid, t in rules.tracks.items():
        rs = sorted(groups.get(tid, []), key=lambda r: (-r["stars"], r["full_name"]))
        lists = sum(1 for r in rs if "list" in r["seed_kind"])
        out[tid] = {"id": tid, "name": t["name"], "count": len(rs), "lists": lists, "subject_only": len(rs) - lists,
                    "stars_total": sum(r["stars"] for r in rs), "active_1y": sum(1 for r in rs if is_active(r, today)),
                    "farm": sum(1 for r in rs if is_farm(r, rules)),
                    "top": [{"full_name": r["full_name"], "stars": r["stars"], "description": r.get("description"),
                             "pushed_at": (r.get("pushed_at") or "")[:10], "topics": r.get("topics") or [],
                             "html_url": r["html_url"]} for r in rs[:15]]}
    return out


def universes_from_readme(readme: Path) -> list[str]:
    """根 README §一 A–D：粗体 **讲透X** 与链接 (讲透X) 两种格式都收；名字截到首个全角/半角括号（不按空白截——「讲透KV Cache」「讲透AI for 职业」含空格），排除 .md 文件名。"""
    text = readme.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"^## 一、.*?(?=^## 二、)", text, re.S | re.M)
    out: list[str] = []
    for a, b in UNIVERSE_RE.findall(m.group(0) if m else ""):
        n = re.split(r"[（(]", a or b)[0].strip()
        if n and not n.endswith(".md") and n not in out:
            out.append(n)
    return out


# ---------- R28：双布局目标解析 ----------

class MainTree:
    """origin/main 的路径集合 + 派生索引（目录集合、路径段 → 排序首个所在前缀），加载一次供全部目标复用。"""

    def __init__(self, entries: set[str]):
        self.files = entries
        self.dirs = {e.rsplit("/", 1)[0] for e in entries if "/" in e}
        self.seg_first: dict[str, str] = {}
        for e in sorted(entries):
            segs = e.split("/")
            for i, s in enumerate(segs):
                self.seg_first.setdefault(s, "/".join(segs[:i + 1]))   # 记到该段为止的前缀（讲透Agent/Agent框架案例 → …/讲透Agent/Agent框架案例），而非文件父目录

    def lookup(self, path: str) -> str | None:
        """main 侧去处：path 本身（文件）/ path/README.md / path 为目录 任一存在 → path；否则按末段取排序首个，返回含该段的前缀；无 → None。"""
        if path in self.files or f"{path}/README.md" in self.files or path in self.dirs:
            return path
        last = path.rstrip("/").split("/")[-1]
        return self.seg_first.get(last)


def load_main_tree(repo_root: Path, ref: str = MAIN_REF) -> MainTree | None:
    """`git ls-tree -r <ref> --name-only` → MainTree（加载一次）。命令失败（无远程/非 git/超时）→ None，跳过 main 侧核对（仅提示项）。"""
    try:
        r = subprocess.run(["git", "-c", "core.quotepath=false", "-C", str(repo_root), "ls-tree", "-r", ref, "--name-only"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        log(f"什么错: 读取 {ref} 树失败 为什么: {e.__class__.__name__}: {e} 怎么修: 跳过 missing_on_main 核对（仅提示项）")
        return None
    if r.returncode != 0:
        log(f"什么错: 读取 {ref} 树失败 为什么: {(r.stderr or '').strip()[:160]} 怎么修: git fetch origin 后重跑；本次跳过 missing_on_main 核对")
        return None
    return MainTree(set(r.stdout.splitlines()))


_UNIVERSE_DIR_CACHE: dict[str, dict[str, list[str]]] = {}


def universe_dirs(repo_root: Path) -> dict[str, list[str]]:
    """讲透宇宙/ 下全部目录名 → 相对路径列表（排序），每个 repo_root 只走一次树（R31：嵌套四段路径 讲透宇宙/01-学/讲透模型/讲透PyTorch 用 glob 讲透宇宙/*/<名> 够不着）。"""
    key = str(repo_root)
    if key not in _UNIVERSE_DIR_CACHE:
        index: dict[str, list[str]] = {}
        top = repo_root / "讲透宇宙"
        if top.is_dir():
            for dirpath, dirnames, _files in os.walk(top):
                dirnames.sort()
                rel = Path(dirpath).relative_to(repo_root).as_posix()
                index.setdefault(Path(dirpath).name, []).append(rel)
        _UNIVERSE_DIR_CACHE[key] = index
    return _UNIVERSE_DIR_CACHE[key]


def resolve_target(repo_root: Path, path: str, main_tree: MainTree | None = None) -> tuple[str | None, str | None]:
    """(resolved_path, main_path)。

    (a) repo_root/path 存在 → resolved = path（本分支旧布局原样命中）；
    (b) 否则到 讲透宇宙/ 递归找名为 <末段> 的目录（讲透模型/讲透PyTorch → 讲透宇宙/01-学/讲透模型/讲透PyTorch）：
        优先相对路径以 "/<path>" 结尾者（全后缀匹配），否则排序首个（裸名 讲透PyTorch → 同一处）；
        再退回 glob `讲透宇宙/*/<末段>`、`*/<末段>`（文件型目标 / 讲透宇宙 外）→ 排序首个存在者（相对路径）；都没有 → None（进 targets_missing，exit 1）。
    (c) main_path：origin/main 树中的去处（见 MainTree.lookup）；main_tree 为 None 或树中无 → None（进 targets_missing_on_main，仅提示）。
    """
    if (repo_root / path).exists():
        resolved: str | None = path
    else:
        last = path.rstrip("/").split("/")[-1]
        resolved = None
        cands = universe_dirs(repo_root).get(last, [])
        full = next((c for c in cands if c.endswith("/" + path)), None)   # 全后缀优先：同名目录多处时取与声明路径同尾者
        if full or cands:
            resolved = full or cands[0]
        else:
            for pat in (f"讲透宇宙/*/{last}", f"*/{last}"):
                for hit in sorted(repo_root.glob(pat)):
                    resolved = hit.relative_to(repo_root).as_posix()
                    break
                if resolved:
                    break
    main_path = main_tree.lookup(path) if main_tree is not None else None
    return resolved, main_path


def coverage(universe_map, stats, repo_root, main_tree: MainTree | None = None):
    """实测覆盖：✅ 有 deep 目标且存在 / 🟡 仅 topic 级 / ❌ 无目标或全缺失。

    每个目标记 path=resolved（渲染与 query 一律用它）、declared=universe_map 原文、main_path=origin/main 去处。
    targets_missing = 本布局无去处的路径（exit 1）；targets_missing_on_main = main 树无去处的路径（合并前提示，不拦）。
    main 树不可用（git 失败）→ targets_missing_on_main 置空并三要素记一行，不把全部目标误标为缺失。
    """
    per, missing, missing_main = {}, [], []
    check_main = main_tree is not None
    if not check_main:
        log(f"什么错: {MAIN_REF} 树不可用，未核对对接目标在 main 的去处 为什么: git ls-tree 失败（无远程/非 git/超时） 怎么修: git fetch origin 后重跑；本次 targets_missing_on_main 置空")
    for tid, st in stats.items():
        targets = (universe_map.get("tracks") or {}).get(tid) or []
        ok, bad, bad_main = [], [], []
        for t in targets:
            resolved, main_path = resolve_target(repo_root, t["path"], main_tree)
            if check_main and main_path is None:
                bad_main.append(t["path"])                      # 对全部目标核对 main 去处（含本布局已缺失者）
            if resolved is None:
                bad.append(t["path"])
                continue
            ok.append({**t, "path": resolved, "declared": t["path"], "main_path": main_path})
        missing += [f"{tid} -> {p}" for p in bad]
        missing_main += [f"{tid} -> {p}" for p in bad_main]
        deep = any(t.get("level") == "deep" for t in ok)
        per[tid] = {"status": "✅" if deep else ("🟡" if ok else "❌"), "targets": ok, "targets_missing": bad}
        st.update(per[tid])
    return per, missing, missing_main


def gaps(stats):
    return [tid for tid, st in sorted(stats.items(), key=lambda kv: (-kv[1]["count"], -kv[1]["stars_total"]))
            if st["status"] == "❌"]


def reverse_table(stats, universes):
    """宇宙 → 覆盖它的赛道。按路径段匹配：目标路径任一段等于宇宙名即算（讲透PyTorch 在 讲透模型/ 或 讲透宇宙/0X-*/ 下都认得）。"""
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
    if not manifest.get("gates_ok", False):                      # 门未过 → 下游不再 build/render（README 刷新纪律）
        log(f"什么错: fetch_manifest gates_ok=False 为什么: {'; '.join(manifest.get('gate_reasons') or [])} "
            f"怎么修: 先重跑 fetch_awesome.py 续传至门过，再 build/render")
        return 1
    snapshot = manifest["snapshot"]
    today = dt.date.fromisoformat(snapshot[:10])                 # 活跃度相对快照日，而非运行日（重跑不漂移）
    topics = aggregate_topics(repos, explore_by_name)
    write_json_gz({"snapshot": snapshot, "count": len(topics), "curated": sum(1 for t in topics if t["curated"]),
                   "explore_total": explore["count"], "explore_incomplete": explore.get("incomplete", False), "topics": topics},
                  DATA / "topics.json.gz")
    pairs = cooccur(repos, {t["topic"]: t["repos"] for t in topics})
    with open(DATA / "topic_cooccur.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["topic_a", "topic_b", "count", "jaccard"])
        w.writerows([(a, b, c, f"{j:.4f}") for a, b, c, j in pairs])
    stats = track_stats(repos, rules, today)
    umap = load_yaml(BASE / "universe_map.yaml")
    main_tree = load_main_tree(REPO_ROOT)
    _, missing, missing_main = coverage(umap, stats, REPO_ROOT, main_tree)
    universes = universes_from_readme(REPO_ROOT / "README.md")
    summary = {
        "snapshot": snapshot, "built_at": manifest.get("built_at"), "mode": manifest["mode"],
        "stats": {"repos": len(repos), "lists": sum(1 for r in repos if "list" in r["seed_kind"]),
                  "subject_only": sum(1 for r in repos if r["seed_kind"] == ["subject"]),
                  "topics": len(topics), "curated_topics": sum(1 for t in topics if t["curated"]),
                  "cooccur_pairs": len(pairs), "explore_topics": explore["count"],
                  "farm_total": sum(st["farm"] for st in stats.values())},
        "A": manifest["A_declared"], "B": manifest["B_harvested"], "C": manifest["C_unique"],
        "drift_ratio": manifest["drift_ratio"], "api_calls": manifest["api_calls"],
        "gates_ok": manifest.get("gates_ok"), "gate_reasons": manifest.get("gate_reasons") or [],
        "drifted": manifest.get("drifted") or [],
        "seeds": manifest["seeds"], "overlap": manifest["overlap"],
        "tracks": stats, "track_order": [tid for tid, _ in sorted(stats.items(), key=lambda kv: -kv[1]["count"])],
        "gaps": gaps(stats), "targets_missing": missing, "targets_missing_on_main": missing_main,
        "main_ref": MAIN_REF if main_tree is not None else None,
        "universes": reverse_table(stats, universes),
        "roles": roles_view(umap, stats),
    }
    write_json(summary, DATA / "index_summary.json")
    other_ratio = stats[rules.default]["count"] / len(repos) if repos else 1.0
    log(f"repos={len(repos)} topics={len(topics)} tracks={len(stats)} gaps={len(summary['gaps'])} "
        f"other={other_ratio:.1%} missing_targets={len(missing)} missing_on_main={len(missing_main)} "
        f"universes={len(universes)} farm_total={summary['stats']['farm_total']}")
    if missing_main:
        log(f"什么错: {len(missing_main)} 条对接目标在 {MAIN_REF} 树中无去处（合并后将成为死链） 为什么: 目标目录未入库/已改名/属未合并分支 "
            f"怎么修: 合并前核对 universe_map.yaml → {missing_main[:5]}")
    if missing:
        log(f"什么错: universe_map 有 {len(missing)} 条路径在本分支布局下不存在 为什么: 目录改名或路径写错 怎么修: 修正 universe_map.yaml → {missing[:5]}")
        return 1
    if other_ratio >= rules.other_gate:
        log(f"什么错: other 赛道占比 {other_ratio:.1%} ≥ {rules.other_gate:.0%} 为什么: tracks.yaml 规则覆盖不足 怎么修: 扩 topics/keywords 或加 overrides 后重跑（或在 tracks.yaml 调 other_gate）")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
