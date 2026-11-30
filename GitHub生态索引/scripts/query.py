"""agent CLI：只读 data/，零网络。默认 Markdown；--json 输出 JSON。

  python scripts/query.py topic agent --top 10        # topic 统计 + Top 仓 + 所属赛道 + 对接目标
  python scripts/query.py track agent --top 15        # 赛道摘要 + Top N 列表（接受 id 或中文名）
  python scripts/query.py find "cuda kernel" --top 30 # 名称+描述 正则搜索，按星降序
  python scripts/query.py map 讲透Agent               # 反向：哪些赛道对接该宇宙/路径
  python scripts/query.py stats                       # manifest 三重校验与规模
  python scripts/query.py --json stats                # --json 子命令前后均可（根解析器与各子解析器都注册）
exit 0 = 有结果；1 = 无结果（含 find 零命中 / map 零对接）/参数错。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classify  # noqa: E402
from gh_common import DATA, iter_repos, read_json, read_json_gz, setup_stdout  # noqa: E402


def load():
    return (read_json(DATA / "index_summary.json"), read_json_gz(DATA / "topics.json.gz"), read_json(DATA / "fetch_manifest.json"))


def _find_track(S, key):
    return key if key in S["tracks"] else next((k for k, v in S["tracks"].items() if v["name"] == key), None)


def cmd_topic(a, S, T, M):
    if a.top < 1:
        return {"error": f"什么错: --top 必须 ≥ 1 为什么: 传入 {a.top} 怎么修: 使用正整数"}
    t = next((x for x in T["topics"] if x["topic"] == a.name), None)
    if not t:
        return {"error": f"什么错: topic 不存在 为什么: {a.name} 不在 topics.json.gz 怎么修: 从 suggestions 选一个",
                "suggestions": [x["topic"] for x in T["topics"] if a.name in x["topic"]][:10]}
    rules = classify.load_rules()
    recs = sorted((r for r in iter_repos() if a.name in (r.get("topics") or [])), key=lambda r: -r["stars"])
    votes = Counter(classify.resolve_track(r, rules) for r in recs)   # 多数票决定所属赛道（不再只看星最高的 1 仓）；平票按 priority
    tid = min(votes, key=lambda x: (-votes[x], rules.priority.index(x))) if votes else None
    st = S["tracks"].get(tid) if tid else None
    return {**t, "github_total": (M["seeds"].get(a.name) or {}).get("github_total"),
            "track": {"id": tid, "name": st["name"], "status": st["status"], "targets": [x["path"] for x in st["targets"]]} if st else None,
            "track_votes": dict(votes.most_common()),
            "top_repos": [{"full_name": r["full_name"], "stars": r["stars"], "description": r.get("description"), "html_url": r["html_url"]}
                          for r in recs[: a.top]]}


def cmd_track(a, S, T, M):
    if a.top < 1:
        return {"error": f"什么错: --top 必须 ≥ 1 为什么: 传入 {a.top} 怎么修: 使用正整数"}
    tid = _find_track(S, a.id)
    if not tid:
        return {"error": f"什么错: 赛道不存在 为什么: {a.id} 既不是赛道 id 也不是中文名 怎么修: 从 ids 选一个", "ids": list(S["tracks"])}
    st = S["tracks"][tid]
    return {**st, "top": st["top"][: a.top], "rank": S["track_order"].index(tid) + 1}


def cmd_find(a, S, T, M):
    if a.top < 1:
        return {"error": f"什么错: --top 必须 ≥ 1 为什么: 传入 {a.top} 怎么修: 使用正整数"}
    try:
        rx = re.compile(a.pattern, re.I)
    except re.error as e:
        return {"error": f"什么错: 正则非法 为什么: {e} 怎么修: 修正正则或改用普通关键词"}
    out = [{"full_name": r["full_name"], "stars": r["stars"], "description": r.get("description"), "html_url": r["html_url"],
            "topics": r.get("topics") or []}
           for r in iter_repos() if rx.search(f"{r['full_name']} {r.get('description') or ''}")]
    out.sort(key=lambda r: -r["stars"])
    return {"pattern": a.pattern, "count": len(out), "results": out[: a.top]}


def cmd_map(a, S, T, M):
    key = a.name.strip("/")
    hits = [{"universe": u, "track": tid, "name": S["tracks"][tid]["name"], "status": S["tracks"][tid]["status"]}
            for u, tids in S["universes"].items() if u == key for tid in tids]
    for tid, st in S["tracks"].items():
        for t in st["targets"]:
            p = t["path"]
            if (key in p.split("/") or p == key) and not any(h["track"] == tid and h["universe"] == p for h in hits):
                hits.append({"universe": p, "track": tid, "name": st["name"], "status": st["status"]})
    return {"query": a.name, "hits": hits}


def cmd_stats(a, S, T, M):
    keys = ("snapshot", "built_at", "mode", "A_declared", "B_harvested", "C_unique", "drift_ratio", "api_calls", "elapsed_s", "gates_ok",
            "gate_reasons", "incomplete", "drifted", "oversize")   # 门未过时带出为什么；incomplete = 漂移 ≥1% 的切片；drifted = 行数≠total 的清单切片（<1% 容忍）
    return {k: M.get(k) for k in keys} | {"stats": S["stats"], "seeds": M["seeds"]}


def _cell(s) -> str:
    return (s or "")[:90].replace("|", "\\|")


def md(res: dict) -> str:
    if "error" in res:
        extra = res.get("suggestions") or res.get("ids")
        return f"❌ {res['error']}" + (f"\n提示: {extra[:15]}" if extra else "")
    L = []
    if "top_repos" in res:                                                                   # topic
        tr = res.get("track") or {}
        votes = res.get("track_votes") or {}
        L += [f"## topic `{res['topic']}` — {res['repos']:,} 仓入快照 · 总星 {res['stars']:,}"
              + (f" · GitHub 全量 {res['github_total']:,}" if res.get("github_total") else ""),
              (f"策展: {res['display_name']} — {res['description']}" if res.get("curated") else "（非 github/explore 策展 topic）"),
              f"赛道: {tr.get('name')} `{tr.get('id')}` {tr.get('status')} → {' · '.join(tr.get('targets') or []) or '—'}"
              + (f"（多数票: {' · '.join(f'{k} {v}' for k, v in votes.items())}）" if votes else ""),
              "", "| # | 仓库 | ★ | 一句话 |", "|---:|---|---:|---|"]
        L += [f"| {i} | [{r['full_name']}]({r['html_url']}) | {r['stars']:,} | {_cell(r.get('description'))} |" for i, r in enumerate(res["top_repos"], 1)]
    elif "rank" in res:                                                                      # track
        L += [f"## 赛道 {res['name']} `{res['id']}` — 全站第 {res['rank']} · {res['count']:,} 仓（清单 {res['lists']:,}）· "
              f"总星 {res['stars_total']:,} · 近一年活跃 {res['active_1y']:,} · 对接 {res['status']}",
              ("对接: " + " · ".join(t["path"] for t in res["targets"])) if res["targets"] else "",
              "", "| # | 仓库 | ★ | 最近 push | 一句话 |", "|---:|---|---:|---|---|"]
        L += [f"| {i} | [{r['full_name']}]({r['html_url']}) | {r['stars']:,} | {r['pushed_at']} | {_cell(r.get('description'))} |" for i, r in enumerate(res["top"], 1)]
    elif "pattern" in res:                                                                   # find
        L = [f"## find `{res['pattern']}` — 命中 {res['count']:,} 仓，按星 Top {len(res['results'])}", "",
             "| # | 仓库 | ★ | 一句话 |", "|---:|---|---:|---|"]
        L += [f"| {i} | [{r['full_name']}]({r['html_url']}) | {r['stars']:,} | {_cell(r.get('description'))} |" for i, r in enumerate(res["results"], 1)]
    elif "hits" in res:                                                                      # map
        L = [f"## map `{res['query']}` — {len(res['hits'])} 条对接"] + [f"- [{h['status']}] {h['name']} `{h['track']}` → {h['universe']}" for h in res["hits"]]
    else:                                                                                    # stats
        L = [f"## stats — 快照 {res['snapshot'][:10]} · {res['mode']}",
             f"- 三重校验: A {res['A_declared']:,} / B {res['B_harvested']:,} / C {res['C_unique']:,} · 漂移 {res['drift_ratio']:.3%} · gates_ok={res['gates_ok']}",
             f"- API {res['api_calls']:,} 次 · {res['elapsed_s']:,}s · oversize {len(res['oversize'])}"]
        L += [f"- 种子 {k}: declared {(v['declared'] or 0):,} · {v['slices']} 片" for k, v in res["seeds"].items()]
        L += [f"- 规模: {res['stats']}"]
        if res.get("gate_reasons"):
            L.append("- ❌ 门未过: " + "；".join(res["gate_reasons"]))
        if res.get("incomplete"):
            L.append(f"- incomplete 切片 {len(res['incomplete'])} 个: " + ", ".join(res["incomplete"][:10]))
        if res.get("drifted"):
            L.append(f"- drifted 切片 {len(res['drifted'])} 个（行数≠total_count，<1% 容忍）: "
                     + ", ".join(f"{d['slice']} {d['rows']}/{d['total']}" for d in res["drifted"][:10]))
    return "\n".join(L)


def main() -> int:
    setup_stdout()
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="输出 JSON（默认 Markdown）")   # SUPPRESS：子解析器否则会以默认值 False 覆盖根解析器已解析的前置 --json（Python 3.14.2 实测）
    ap = argparse.ArgumentParser(prog="query.py", description="GitHub生态索引 查询（只读 data/，零网络）")
    ap.add_argument("--json", action="store_true", help="输出 JSON（默认 Markdown）；子命令前后均可")   # 根解析器也注册 → `--json stats` 与 `stats --json` 等价
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("topic", parents=[common]); p.add_argument("name"); p.add_argument("--top", type=int, default=10); p.set_defaults(fn=cmd_topic)
    p = sub.add_parser("track", parents=[common]); p.add_argument("id"); p.add_argument("--top", type=int, default=15); p.set_defaults(fn=cmd_track)
    p = sub.add_parser("find", parents=[common]); p.add_argument("pattern"); p.add_argument("--top", type=int, default=30); p.set_defaults(fn=cmd_find)
    p = sub.add_parser("map", parents=[common]); p.add_argument("name"); p.set_defaults(fn=cmd_map)
    p = sub.add_parser("stats", parents=[common]); p.set_defaults(fn=cmd_stats)
    a = ap.parse_args()
    S, T, M = load()
    res = a.fn(a, S, T, M)
    print(json.dumps(res, ensure_ascii=False, indent=1) if a.json else md(res))
    empty = (res.get("count") == 0) or (res.get("hits") == [])        # find 零命中 / map 零对接 → 按「无结果」exit 1（grep 惯例）
    return 1 if (isinstance(res, dict) and ("error" in res or empty)) else 0


if __name__ == "__main__":
    sys.exit(main())
