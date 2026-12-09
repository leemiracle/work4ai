"""种子抓取：清单型递归切片全量 + 主题型 Top-K；断点续传；按 id 去重；多种子三重校验 → repos.jsonl.gz + fetch_manifest.json。

搜索 API 单查询最多 1,000 条（第 10 页后拒绝）：total_count > 1000 的切片先按 star 桶切，桶内仍 >1000 再按 created 日期二分。
切片 key 确定性（seed|lo-hi|d1-d2），完成即落盘 shard 并登记 progress.json；重启跳过已完成切片。磁盘为唯一真值源。
progress.json 丢失/损坏时由 data/raw/shards/*.json 重建账本（清单种子的根探针 A 声称不可恢复 → 重新探针）。
`--fresh`：把 progress.json 与 shards/ 归档到 data/raw/archive-<时间戳>/ 后从零抓取。

用法：python scripts/fetch_awesome.py [--fresh]
"""
from __future__ import annotations

import argparse
import datetime as dt
import math
import shutil
import sys
import time
import urllib.parse
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gh_common import (CALLS, DATA, SHARDS, QueryInvalid, RateLimited, interval, iter_repos, load_yaml, log,  # noqa: E402
                       mode, now_iso, read_json, search_repositories, setup_stdout, write_json, write_repos)
import gh_common  # noqa: E402

CAP = 1000
PER_PAGE = 100
STAR_BUCKETS: list[tuple[int, int | None]] = [
    (10000, None), (5000, 9999), (2000, 4999), (1000, 1999), (500, 999), (200, 499), (100, 199),
    (50, 99), (20, 49), (10, 19), (5, 9), (1, 4), (0, 0),
]
DATE_MIN = dt.date(2000, 1, 1)
FIELDS = ("id", "full_name", "stargazers_count", "forks_count", "description", "topics", "language",
          "archived", "created_at", "pushed_at", "html_url")


@dataclass(frozen=True)
class Slice:
    seed: str
    lo: int | None          # star 下界（含）；None = 无界
    hi: int | None          # star 上界（含）；None = 无上界
    d1: dt.date | None
    d2: dt.date | None

    @property
    def key(self) -> str:
        f = lambda v: "*" if v is None else str(v)  # noqa: E731
        return f"{self.seed}|{f(self.lo)}-{f(self.hi)}|{f(self.d1)}-{f(self.d2)}"

    def query(self) -> str:
        q = f"topic:{self.seed}"
        if self.lo is not None:
            q += f" stars:>={self.lo}" if self.hi is None else (f" stars:{self.lo}" if self.lo == self.hi else f" stars:{self.lo}..{self.hi}")
        if self.d1 or self.d2:
            q += f" created:{self.d1 or DATE_MIN}..{self.d2 or dt.date.today()}"
        return q

    @property
    def is_root(self) -> bool:
        return self.lo is None and self.hi is None and self.d1 is None and self.d2 is None


def split_by_stars(s: Slice) -> list[Slice]:
    return [replace(s, lo=lo, hi=hi) for lo, hi in STAR_BUCKETS]


def split_by_dates(s: Slice, today: dt.date | None = None) -> list[Slice] | None:
    """二分 [d1,d2]；单日窗口返回 None（不可再切）。"""
    today = today or dt.date.today()
    d1, d2 = s.d1 or DATE_MIN, s.d2 or today
    if d1 >= d2:
        return None
    mid = d1 + (d2 - d1) // 2
    return [replace(s, d1=d1, d2=mid), replace(s, d1=mid + dt.timedelta(days=1), d2=d2)]


def next_split(s: Slice, today: dt.date | None = None) -> list[Slice] | None:
    """给定 >CAP 的切片：无 star 界 → star 桶；否则 → 日期二分。today 由调用方固化自 ledger（跨午夜重启子片 key 稳定），None = 当天。"""
    if s.lo is None and s.hi is None:
        return split_by_stars(s)
    return split_by_dates(s, today)


def slim(item: dict) -> dict:
    """只留需要的字段：shard 体积从 ~3KB/条 降到 ~400B/条。"""
    return {k: item.get(k) for k in FIELDS} | {"license": (item.get("license") or {}).get("spdx_id")}


def harvest_slice(s: Slice, max_pages: int = CAP // PER_PAGE) -> tuple[list[dict], int]:
    """抓一个切片：探针与首页合一；返回 (items, total_count)。页数 = min(ceil(min(total,CAP)/100), max_pages)。
    满页上限（max_pages >= CAP//PER_PAGE）且 total > CAP → 只探针不翻页：调用方只需 total_count 做切片决策，翻页白费 9 次调用（R10）。"""
    q = s.query()
    page1 = search_repositories(q, page=1, per_page=PER_PAGE)
    total = int(page1.get("total_count", 0))
    items = [slim(it) for it in page1.get("items", [])]
    if total > CAP and max_pages >= CAP // PER_PAGE:
        return items, total
    pages = min(math.ceil(min(total, CAP) / PER_PAGE), max_pages)
    for p in range(2, pages + 1):
        time.sleep(interval())
        items += [slim(it) for it in search_repositories(q, page=p, per_page=PER_PAGE).get("items", [])]
    return items, total


def to_record(raw: dict, seed: str, kind: str, rank: int | None = None) -> dict:
    return {
        "id": raw["id"], "full_name": raw["full_name"], "stars": raw.get("stargazers_count") or 0,
        "forks": raw.get("forks_count") or 0, "description": raw.get("description"), "topics": raw.get("topics") or [],
        "language": raw.get("language"), "license": raw.get("license"), "archived": bool(raw.get("archived")),
        "created_at": raw.get("created_at"), "pushed_at": raw.get("pushed_at"), "html_url": raw.get("html_url"),
        "source_topics": [seed], "seed_kind": [kind], "subject_ranks": ({seed: rank} if rank is not None else {}),
    }


def merge(existing: dict, rec: dict) -> dict:
    """按 id 合并：source_topics / seed_kind 并集，subject_ranks 合并。"""
    for k in ("source_topics", "seed_kind"):
        for v in rec[k]:
            if v not in existing[k]:
                existing[k].append(v)
    existing["subject_ranks"].update(rec["subject_ranks"])
    return existing


def empty_ledger() -> dict:
    return {"snapshot": now_iso(), "declared": {}, "completed": {}, "oversize": []}


def recover_ledger_from_shards() -> tuple[dict, int, int]:
    """progress.json 不可用 → 由 data/raw/shards/*.json 重建 completed（每个分片自带 slice/kind/total/items/fetched_at）。

    可恢复：rows/total/kind/oversize/github_total，以及主题型的 declared（= Top-K 实际目标数，与分片 total 相同）。
    不可恢复：清单型的 declared（根探针 total_count）→ 留空，由 run_list_seed 的 setdefault 在本次运行重新探针。
    返回 (ledger, 恢复分片数, 需重探针的清单种子数)。
    """
    led = empty_ledger()
    n = 0
    list_seeds: set[str] = set()
    for sp in sorted(SHARDS.glob("*.json")) if SHARDS.exists() else []:
        try:
            shard = read_json(sp)
            items = shard["items"]
            key = shard.get("slice") or urllib.parse.unquote(sp.stem)
            total = int(shard.get("total", len(items)))
            kind = shard.get("kind", "list")
        except (ValueError, OSError, KeyError, TypeError) as e:
            log(f"什么错: 分片 {sp.name} 不可读 为什么: {e.__class__.__name__}: {e} 怎么修: 删除该分片后重跑续传（该切片将重抓）")
            continue
        m: dict = {"rows": len(items), "total": total, "kind": kind}
        if shard.get("oversize"):
            m["oversize"] = True
            led["oversize"].append(key)
        if "github_total" in shard:
            m["github_total"] = shard["github_total"]
        if kind == "subject":
            led["declared"].setdefault(shard.get("seed", key.split("|")[0]), total)
        else:
            list_seeds.add(shard.get("seed", key.split("|")[0]))
        led["completed"][key] = m
        n += 1
    return led, n, len(list_seeds)


def load_ledger() -> dict:
    """读 progress.json；缺失或解析失败 → 从分片重建并三要素记日志。磁盘为唯一真值源。"""
    p = DATA / "progress.json"
    if p.exists():
        try:
            led = read_json(p)
            if isinstance(led, dict) and isinstance(led.get("completed"), dict) and isinstance(led.get("declared"), dict):
                return led
            why = "结构不合法（需 declared/completed 两个映射）"
        except (ValueError, OSError) as e:
            why = f"解析失败 {e.__class__.__name__}: {e}"
    else:
        why = "文件不存在"
    led, n, n_probe = recover_ledger_from_shards()
    log(f"什么错: progress.json 不可用（{why}） 为什么: 账本被删/损坏/首次运行 怎么修: 已从 {n} 个分片重建 completed；"
        f"{n_probe} 个清单种子的根探针（A 声称）不可恢复，本次运行重新探针；主题型 declared 已由分片恢复")
    return led


def save_ledger(led: dict) -> None:
    write_json(led, DATA / "progress.json")


def archive_state() -> str:
    """--fresh：progress.json 与 shards/ 整体挪到 data/raw/archive-<UTC 时间戳>/（不删，便于回溯/对比），返回归档目录名。"""
    name = f"archive-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}"
    dest = DATA / "raw" / name
    dest.mkdir(parents=True, exist_ok=True)
    moved = []
    for src in (DATA / "progress.json", SHARDS):
        if src.exists():
            shutil.move(str(src), str(dest / src.name))
            moved.append(src.name)
    log(f"--fresh: 已归档 {', '.join(moved) or '（无旧状态）'} → data/raw/{name}/")
    return name


def shard_path(key: str) -> Path:
    """切片 key → shard 文件路径。key 含 `|`/`*`（Windows 文件名保留字符，直接落盘 OSError 22）→ 百分号编码：双射、确定性、跨平台。"""
    return SHARDS / f"{urllib.parse.quote(key, safe='')}.json"


def write_shard(s_key: str, seed: str, kind: str, total: int, items: list[dict], **extra) -> None:
    """分片自带 slice/seed/kind/total/fetched_at/items；extra（oversize / github_total）一并落盘，供账本恢复时原样读回。"""
    write_json({"slice": s_key, "seed": seed, "kind": kind, "total": total, "fetched_at": now_iso(), "items": items} | extra,
               shard_path(s_key))


def run_list_seed(seed: str, led: dict, today: dt.date | None = None) -> None:
    today = today or dt.date.today()
    # 栈 LIFO：13 个 star 桶按 STAR_BUCKETS 逆序出栈（0★ 桶先、10000+ 桶最后）；日期子片同样后半段先出
    stack = [Slice(seed, None, None, None, None)]
    while stack:
        s = stack.pop()
        if s.key in led["completed"]:
            continue
        items, total = harvest_slice(s)
        if s.is_root:
            led["declared"].setdefault(seed, total)             # 根探针 = 该种子的 A 声称；根永不进 completed、每次重启都重测，B 已冻结故 A 只取首次
            log(f"[{seed}] 根探针 total_count={total}")
        if total <= CAP:
            complete = len(items) == total
            if not complete and total and abs(len(items) - total) / total >= 0.01:
                raise RuntimeError(f"什么错: 切片 {s.key} 行数 {len(items)} ≠ total_count {total} 为什么: 翻页漂移 ≥1% 怎么修: 直接重跑 fetch_awesome.py 续传该切片")
            elif len(items) != total:
                log(f"警告: 切片 {s.key} 行数 {len(items)} ≠ total_count {total} (漂移 <1%, 容忍)")
            write_shard(s.key, seed, "list", total, items)
            led["completed"][s.key] = {"rows": len(items), "total": total}
            log(f"完成 {s.key} rows={len(items)}")
            save_ledger(led)
        else:
            subs = next_split(s, today)
            if subs is None:                                   # 单日窗口仍 >1000：R10 后只拿到首页（≤100 条），标 oversize 如实记录
                write_shard(s.key, seed, "list", total, items, oversize=True)
                led["completed"][s.key] = {"rows": len(items), "total": total, "oversize": True}
                led["oversize"].append(s.key)
                log(f"OVERSIZE {s.key} total={total} 仅取前 {len(items)}")
                save_ledger(led)
            else:
                log(f"切片 {s.key} total={total} > {CAP} → {len(subs)} 子片")
                stack.extend(subs)
        time.sleep(interval())


def run_subject_seed(topic: str, top_k: int, led: dict) -> None:
    """主题型：按星取 Top-K。A 声称 = 实际目标数 min(total, top_k)（否则门 2 必败：topic 总数 2 万 vs 只抓 150）；总数另存 github_total。"""
    key = f"{topic}|subject|top{top_k}"
    if key in led["completed"]:
        return
    items, total = harvest_slice(Slice(topic, None, None, None, None), max_pages=math.ceil(top_k / PER_PAGE))
    items = items[:top_k]
    write_shard(key, topic, "subject", len(items), items, github_total=total)
    led["declared"][topic] = len(items)
    led["completed"][key] = {"rows": len(items), "total": len(items), "github_total": total, "kind": "subject"}
    log(f"完成 {key} rows={len(items)} (topic 总数 {total})")
    save_ledger(led)
    time.sleep(interval())                                     # 主题种子之间同样守间隔（实跑 fetch.log:298 曾 403）


def parse_slice_key(key: str) -> tuple[str, int | None, int | None, dt.date | None, dt.date | None] | None:
    """`seed|lo-hi|d1-d2` → (seed, lo, hi, d1, d2)，`*` = 无界；非清单型 key（如主题型 `agent|subject|top150`）返回 None。"""
    try:
        seed, stars, dates = key.split("|")
        lo_s, hi_s = stars.split("-")
        lo, hi = (None if lo_s == "*" else int(lo_s)), (None if hi_s == "*" else int(hi_s))
        if dates in ("*", "*-*"):
            d1 = d2 = None
        elif dates.startswith("*-"):
            d1, d2 = None, dt.date.fromisoformat(dates[2:])
        elif dates.endswith("-*"):
            d1, d2 = dt.date.fromisoformat(dates[:-2]), None
        else:
            d1, d2 = dt.date.fromisoformat(dates[:10]), dt.date.fromisoformat(dates[11:])
        return seed, lo, hi, d1, d2
    except ValueError:
        return None


def overlapping_slices(completed: dict) -> list[str]:
    """门2 辅助：同一种子的清单型切片，star 区间与 created 区间同时相交即重叠。
    today 漂移导致重切时，旧 shard 仍在 completed → build_outputs 把 B 重复计数；这里把重叠对列为门禁理由。"""
    leaves: dict[str, list[tuple]] = {}
    for key, m in completed.items():
        if m.get("kind") == "subject":
            continue
        parsed = parse_slice_key(key)
        if parsed is None:
            continue
        seed, lo, hi, d1, d2 = parsed
        leaves.setdefault(seed, []).append((key, lo if lo is not None else 0, hi if hi is not None else math.inf,
                                            d1 or dt.date.min, d2 or dt.date.max))
    hits = []
    for items in leaves.values():
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a, b = items[i], items[j]
                if a[1] <= b[2] and b[1] <= a[2] and a[3] <= b[4] and b[3] <= a[4]:
                    hits.append(f"{a[0]} ∩ {b[0]}")
    return hits


def check_gates(m: dict, file_rows: int) -> tuple[bool, list[str]]:
    reasons = []
    if m["incomplete"]:
        reasons.append(f"门1: {len(m['incomplete'])} 个切片行数≠total_count: {m['incomplete'][:3]}")
    if m["drift_ratio"] >= 0.01:
        reasons.append(f"门2: 漂移 {m['drift_ratio']:.2%} ≥ 1% (A={m['A_declared']} B={m['B_harvested']})")
    if m["C_unique"] != file_rows:
        reasons.append(f"门3: 文件行数 {file_rows} ≠ C {m['C_unique']}")
    if m["C_unique"] > m["B_harvested"]:
        reasons.append("门3: C > B（去重后不可能多于去重前）")
    return (not reasons), reasons


def build_outputs(cfg: dict, elapsed_s: int) -> int:
    led = load_ledger()
    repos: dict[int, dict] = {}
    B = 0
    overlap: dict[str, int] = {}
    fetched_at: list[str] = []
    drifted: list[dict] = []
    for key in led["completed"]:
        p = shard_path(key)
        if not p.exists():                                    # 登记 completed 却无分片 → 三要素报错，不让 FileNotFoundError 裸栈
            raise RuntimeError(f"什么错: 切片 {key} 已登记 completed 但分片缺失 {p.name} 为什么: data/raw/shards 被删/移动而 progress.json 未同步 怎么修: 删除 progress.json 中该键后重跑续传")
        shard = read_json(p)
        rows = len(shard["items"])
        B += rows
        kind = shard["kind"]                                  # 整片同 kind，提到行循环外
        if shard.get("fetched_at"):
            fetched_at.append(shard["fetched_at"])
        if kind == "list" and not shard.get("oversize") and rows != shard["total"]:
            drifted.append({"slice": key, "rows": rows, "total": shard["total"]})   # 翻页期间仓被删/改名：<1% 容忍（≥1% 另进 incomplete）
        for i, raw in enumerate(shard["items"]):
            rec = to_record(raw, shard["seed"], kind, rank=(i + 1 if kind == "subject" else None))
            repos[raw["id"]] = merge(repos[raw["id"]], rec) if raw["id"] in repos else rec
    for r in repos.values():                                   # 种子交叉表：两两共同命中数
        sts = sorted(r["source_topics"])
        for i in range(len(sts)):
            for j in range(i + 1, len(sts)):
                k = f"{sts[i]}&{sts[j]}"
                overlap[k] = overlap.get(k, 0) + 1
    C = write_repos(sorted(repos.values(), key=lambda r: (-r["stars"], r["full_name"])))
    file_rows = sum(1 for _ in iter_repos())
    seeds_all = list(cfg["list_seeds"]) + list(cfg["subject_seeds"])
    A = sum(led["declared"].get(s, 0) for s in seeds_all)       # 清单型 = 根探针 total_count；主题型 = Top-K 实际目标数
    per_seed = {}
    for s in seeds_all:
        metas = [m for k, m in led["completed"].items() if k.startswith(s + "|")]
        per_seed[s] = {"declared": led["declared"].get(s), "slices": len(metas),
                       "github_total": next((m["github_total"] for m in metas if "github_total" in m), led["declared"].get(s))}
    incomplete = []
    for k, m in led["completed"].items():
        if m.get("oversize") or m.get("kind") == "subject":
            continue
        if m["rows"] != m["total"] and m["total"] and abs(m["rows"] - m["total"]) / m["total"] >= 0.01:
            incomplete.append(k)
    # snapshot = 最早分片的抓取时刻（数据真实起点；UTC）；built_at = 本文件生成时刻。续传重跑只改 built_at，snapshot 随数据走
    snapshot = min(fetched_at) if fetched_at else now_iso()
    manifest = {
        "snapshot": snapshot, "built_at": now_iso(), "mode": mode(), "cap": CAP,
        "A_declared": A, "B_harvested": B, "C_unique": C, "drift_B_minus_A": B - A,
        "drift_ratio": (abs(B - A) / A) if A else 1.0,
        "seeds": per_seed,
        "overlap": dict(sorted(overlap.items(), key=lambda kv: -kv[1])),
        "incomplete": incomplete, "drifted": drifted,
        "oversize": led.get("oversize", []), "api_calls": CALLS["n"], "elapsed_s": elapsed_s,
    }
    manifest["gates_ok"], manifest["gate_reasons"] = check_gates(manifest, file_rows)
    overlapped = overlapping_slices(led["completed"])          # 跨午夜重切会让旧 shard 与新叶子范围重叠 → B 重复计数，按门2 拦
    if overlapped:
        manifest["gate_reasons"].append(f"门2: 切片范围重叠 {len(overlapped)} 对: {overlapped[:3]}")
        manifest["gates_ok"] = False
    write_json(manifest, DATA / "fetch_manifest.json")
    log(f"manifest: snapshot={snapshot} A={A} B={B} C={C} drift={manifest['drift_ratio']:.3%} incomplete={len(manifest['incomplete'])} "
        f"drifted={len(drifted)} oversize={len(manifest['oversize'])} calls={CALLS['n']} elapsed={elapsed_s}s gates_ok={manifest['gates_ok']}")
    if not manifest["gates_ok"]:
        log(f"什么错: 三重校验未通过 为什么: {'; '.join(manifest['gate_reasons'])} 怎么修: 重跑 fetch_awesome.py 续传；oversize 见 manifest.oversize")
        return 1
    return 0


def main() -> int:
    setup_stdout()
    ap = argparse.ArgumentParser(prog="fetch_awesome.py", description="种子抓取（递归切片 · 断点续传 · 三重校验）")
    ap.add_argument("--fresh", action="store_true",
                    help="从零抓取：先把 data/progress.json 与 data/raw/shards/ 归档到 data/raw/archive-<时间戳>/（不删，可回溯）")
    args = ap.parse_args()
    t0 = time.time()
    cfg = load_yaml(gh_common.BASE / "seeds.yaml")
    SHARDS.mkdir(parents=True, exist_ok=True)
    if args.fresh:
        archive_state()
    led = load_ledger()
    n_done = len(led["completed"])
    log(f"模式: {mode()} 间隔 {interval()}s 已完成切片: {n_done}")
    if n_done:
        log(f"RESUME: 复用 {n_done} 个已完成切片（磁盘为唯一真值源）")
    today = dt.date.today()
    led.setdefault("today", today.isoformat())                  # R18-1：today 固化进 ledger——日期二分中点随 today 变，跨午夜重启会重切出不同 key
    today = dt.date.fromisoformat(led["today"])
    save_ledger(led)
    try:
        for seed in cfg["list_seeds"]:
            run_list_seed(seed, led, today)
        for t in cfg["subject_seeds"]:
            run_subject_seed(t, int(cfg["subject_top_k"]), led)
    except RateLimited as e:
        save_ledger(led)
        log(str(e))
        return 2
    except (QueryInvalid, RuntimeError) as e:                    # 422/漂移≥1%/分片缺失等三要素错误 → 保账本、打消息、exit 1（不裸栈）
        save_ledger(led)
        log(str(e))
        return 1
    save_ledger(led)
    return build_outputs(cfg, int(time.time() - t0))


if __name__ == "__main__":
    sys.exit(main())
