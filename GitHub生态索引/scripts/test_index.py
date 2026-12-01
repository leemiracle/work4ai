"""合成夹具单元测试。运行：python -m pytest "GitHub生态索引/scripts/test_index.py" -q（或直接 python 该文件）。"""
import datetime as dt
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gh_common  # noqa: E402
import fetch_explore  # noqa: E402
import fetch_awesome  # noqa: E402
import classify  # noqa: E402
import build_index  # noqa: E402
import render_docs  # noqa: E402
import query  # noqa: E402


def test_seeds_yaml_shape():
    cfg = gh_common.load_yaml(gh_common.BASE / "seeds.yaml")
    assert len(cfg["list_seeds"]) == 8, "清单型种子必须 8 个（spec D1）"
    assert len(cfg["subject_seeds"]) == 5, "主题型种子必须 5 个（spec D5）"
    assert cfg["subject_top_k"] == 150
    assert cfg["mirrors"][-1] == "https://github.com", "直连兜底必须排在镜像列表最后"
    assert cfg["explore_repo"] == "github/explore"


def test_write_and_iter_repos_roundtrip(tmp_path):
    rows = [
        {"id": 1, "full_name": "a/b", "stars": 5, "topics": ["x"], "seed_kind": ["list"]},
        {"id": 2, "full_name": "c/d", "stars": 0, "topics": [], "seed_kind": ["subject"]},
    ]
    p = tmp_path / "repos.jsonl.gz"
    assert gh_common.write_repos(rows, p) == 2
    assert [r["id"] for r in gh_common.iter_repos(p)] == [1, 2]


def test_gz_reproducible_atomic_and_json_gz_roundtrip(tmp_path):
    """终审：gz 头 mtime=0（两次写字节一致）；.tmp 原子替换后无残留、不污染 CWD；write_json_gz/read_json_gz 对称。"""
    import hashlib, time
    rows = [{"id": 1, "full_name": "a/b", "stars": 5, "topics": ["x"], "seed_kind": ["list"]}]
    p = tmp_path / "repos.jsonl.gz"
    gh_common.write_repos(rows, p); h1 = hashlib.sha256(p.read_bytes()).hexdigest()
    time.sleep(1.1)
    gh_common.write_repos(rows, p); h2 = hashlib.sha256(p.read_bytes()).hexdigest()
    assert h1 == h2 and p.read_bytes()[4:8] == b"\x00\x00\x00\x00"       # 可复现 + 头内 mtime 为 0
    j = tmp_path / "topics.json.gz"
    gh_common.write_json_gz({"a": 1, "t": "中文"}, j)
    assert gh_common.read_json_gz(j) == {"a": 1, "t": "中文"} and j.read_bytes()[4:8] == b"\x00\x00\x00\x00"
    jp = tmp_path / "x.json"; gh_common.write_json({"z": 1}, jp); assert jp.exists()
    assert sorted(x.name for x in tmp_path.iterdir()) == ["repos.jsonl.gz", "topics.json.gz", "x.json"]   # 无 .tmp 残留


def test_api_get_backoff_sequence_30_60(monkeypatch):
    """终审：二级限速无 Retry-After/Reset 头时指数退避 30 → 60（max_retry=3 最多退避 2 次，末次不睡）；120 需 max_retry=4。"""
    import io, json, urllib.error
    sleeps = []

    def mk(status, headers):
        return urllib.error.HTTPError("https://api.github.com/x", status, "x", headers,
                                      io.BytesIO(json.dumps({"message": "rate limit"}).encode()))
    monkeypatch.setattr(gh_common, "token", lambda: None)
    monkeypatch.setattr(gh_common.time, "sleep", lambda s: sleeps.append(s))
    monkeypatch.setattr(gh_common.urllib.request, "urlopen", lambda req, timeout=None: (_ for _ in ()).throw(mk(403, {})))
    with pytest.raises(RuntimeError, match="请求失败 3 次"):
        gh_common.api_get("/x", max_retry=3)
    assert sleeps == [30, 60]
    sleeps.clear()
    with pytest.raises(RuntimeError, match="请求失败 4 次"):
        gh_common.api_get("/x", max_retry=4)
    assert sleeps == [30, 60, 120]


def test_ledger_recovery_from_shards(tmp_path, monkeypatch):
    """终审：progress.json 缺失/损坏 → 由 shards 重建 completed（rows/total/kind/oversize/github_total），主题型 declared 可恢复，清单型留空待重探。"""
    import json as _json
    monkeypatch.setattr(fetch_awesome, "DATA", tmp_path)
    monkeypatch.setattr(fetch_awesome, "SHARDS", tmp_path / "shards")
    (tmp_path / "shards").mkdir()
    fetch_awesome.write_shard("awesome|100-199|*-*", "awesome", "list", 100, [{"id": 1}] * 100)
    fetch_awesome.write_shard("awesome|0-0|2020-01-01-2020-01-01", "awesome", "list", 5000, [{"id": 2}] * 100, oversize=True)
    fetch_awesome.write_shard("agent|subject|top150", "agent", "subject", 150, [{"id": 3}] * 150, github_total=24407)
    led = fetch_awesome.load_ledger()                                   # progress.json 不存在 → 恢复路径
    assert led["completed"]["awesome|100-199|*-*"] == {"rows": 100, "total": 100, "kind": "list"}
    assert led["completed"]["awesome|0-0|2020-01-01-2020-01-01"]["oversize"] is True and led["oversize"] == ["awesome|0-0|2020-01-01-2020-01-01"]
    assert led["completed"]["agent|subject|top150"] == {"rows": 150, "total": 150, "kind": "subject", "github_total": 24407}
    assert led["declared"] == {"agent": 150} and "awesome" not in led["declared"]   # 清单型 A 声称不可恢复 → 留空重探
    (tmp_path / "progress.json").write_text("{broken", encoding="utf-8")
    assert len(fetch_awesome.load_ledger()["completed"]) == 3          # 损坏 → 同样恢复
    (tmp_path / "progress.json").write_text(_json.dumps({"nope": 1}), encoding="utf-8")
    assert len(fetch_awesome.load_ledger()["completed"]) == 3          # 结构不合法 → 同样恢复
    (tmp_path / "progress.json").write_text(_json.dumps({"declared": {"awesome": 9}, "completed": {"k": {"rows": 1, "total": 1}}, "oversize": []}), encoding="utf-8")
    assert fetch_awesome.load_ledger()["declared"] == {"awesome": 9}  # 合法账本原样返回，不走恢复


def test_archive_state_moves_ledger_and_shards(tmp_path, monkeypatch):
    """终审：--fresh 归档 progress.json 与 shards/ 到 data/raw/archive-*/（不删），之后 load_ledger 得到空账本。"""
    monkeypatch.setattr(fetch_awesome, "DATA", tmp_path)
    monkeypatch.setattr(fetch_awesome, "SHARDS", tmp_path / "raw" / "shards")
    fetch_awesome.SHARDS.mkdir(parents=True)
    fetch_awesome.write_shard("awesome|100-199|*-*", "awesome", "list", 1, [{"id": 1}])
    fetch_awesome.save_ledger({"snapshot": "s", "declared": {}, "completed": {"awesome|100-199|*-*": {"rows": 1, "total": 1}}, "oversize": []})
    name = fetch_awesome.archive_state()
    assert name.startswith("archive-") and not fetch_awesome.SHARDS.exists() and not (tmp_path / "progress.json").exists()
    assert (tmp_path / "raw" / name / "progress.json").exists() and len(list((tmp_path / "raw" / name / "shards").glob("*.json"))) == 1
    assert fetch_awesome.load_ledger()["completed"] == {} and fetch_awesome.load_ledger()["declared"] == {}


def test_api_get_offline_403_classification(monkeypatch):
    """R6：api_get 离线行为——限速 403 睡后重试；非限速 403 立即三要素报错；末次尝试后不空睡。"""
    import io, json, urllib.error
    calls = {"n": 0, "sleeps": []}

    class Resp(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def mk(body: bytes, status: int, headers: dict):
        return urllib.error.HTTPError("https://api.github.com/x", status, "x", headers, io.BytesIO(body))

    monkeypatch.setattr(gh_common, "token", lambda: None)
    monkeypatch.setattr(gh_common.time, "sleep", lambda s: calls["sleeps"].append(s))

    def urlopen_rate_limited(req, timeout=None):
        calls["n"] += 1
        if calls["n"] == 1:
            raise mk(json.dumps({"message": "API rate limit exceeded"}).encode(), 403,
                     {"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": str(int(time.time()) + 1)})
        return Resp(json.dumps({"ok": 1}).encode())
    monkeypatch.setattr(gh_common.urllib.request, "urlopen", urlopen_rate_limited)
    assert gh_common.api_get("/x") == {"ok": 1} and calls["n"] == 2 and len(calls["sleeps"]) == 1

    def urlopen_forbidden(req, timeout=None):
        calls["n"] += 1
        raise mk(json.dumps({"message": "Resource not accessible by integration"}).encode(), 403, {})
    monkeypatch.setattr(gh_common.urllib.request, "urlopen", urlopen_forbidden)
    calls["n"] = 0
    with pytest.raises(RuntimeError, match="访问被拒"):
        gh_common.api_get("/x")
    assert calls["n"] == 1                                   # 立即报错，无重试

    def urlopen_500(req, timeout=None):
        calls["n"] += 1
        raise mk(b"", 500, {})
    monkeypatch.setattr(gh_common.urllib.request, "urlopen", urlopen_500)
    calls["n"] = 0; calls["sleeps"].clear()
    with pytest.raises(RuntimeError, match="请求失败 3 次"):
        gh_common.api_get("/x", max_retry=3)
    assert calls["n"] == 3 and len(calls["sleeps"]) == 2     # 末次尝试后不睡


SAMPLE_FM = """---
aliases: python3, python2, py
created_by: Guido van Rossum
display_name: Python
related: language, ruby
released: February 20, 1991
short_description: Python is a dynamically typed programming language.
topic: python
---
Here are 1,234 public repositories matching this topic...
"""


def test_parse_index_md_frontmatter():
    rec = fetch_explore.parse_index_md(SAMPLE_FM)
    assert rec == {"name": "python", "display_name": "Python",
                   "description": "Python is a dynamically typed programming language.",
                   "aliases": ["python3", "python2", "py"], "released": "February 20, 1991", "related": ["language", "ruby"]}
    legacy = "---\nname: py-legacy\ndescription: Old-style\naliases:\n  - a\n  - b\n---\nbody"
    rec2 = fetch_explore.parse_index_md(legacy)
    assert rec2["name"] == "py-legacy" and rec2["description"] == "Old-style" and rec2["aliases"] == ["a", "b"] and rec2["related"] == []


def test_collect_reads_every_topic_dir(tmp_path):
    d = tmp_path / "topics"
    for name in ("b-topic", "a-topic"):
        (d / name).mkdir(parents=True)
        (d / name / "index.md").write_text(SAMPLE_FM, encoding="utf-8")
    (d / "not-a-topic").write_text("skip", encoding="utf-8")       # 非目录条目必须跳过
    got = fetch_explore.collect(d)
    assert [g["dir"] for g in got] == ["a-topic", "b-topic"]        # 排序稳定
    assert all(g["name"] == "python" for g in got)
    # frontmatter 缺 topic/name → name 回落目录 slug（R7）
    d2 = tmp_path / "topics2"
    (d2 / "orphan").mkdir(parents=True)
    (d2 / "orphan" / "index.md").write_text("---\ndisplay_name: X\n---\nbody", encoding="utf-8")
    assert fetch_explore.collect(d2)[0]["name"] == "orphan"


def test_parse_index_md_edge_cases():
    assert fetch_explore.parse_index_md("") == {"name": None, "display_name": None, "description": None, "aliases": [], "released": "", "related": []}
    bad = "---\naliases: [unclosed\n---\nbody"
    assert fetch_explore.parse_index_md(bad)["name"] is None            # YAML 错误不抛，按空处理
    assert fetch_explore.parse_index_md("---\n- just\n- a list\n---\n")["name"] is None   # 非映射同样按空处理
    num = "---\ntopic: 2023\nreleased: 2014\nshort_description: d\n---\n"
    rec = fetch_explore.parse_index_md(num)
    assert rec["name"] == "2023" and isinstance(rec["name"], str) and rec["released"] == "2014"


def test_star_buckets_disjoint_and_cover():
    b = fetch_awesome.STAR_BUCKETS
    assert len(b) == 13 and b[0] == (10000, None) and b[-1] == (0, 0)
    for (lo1, hi1), (lo2, hi2) in zip(b, b[1:]):          # 下一桶的上界必须严格小于本桶下界 → 无重叠无缝隙
        assert lo1 == (hi2 + 1 if hi2 is not None else lo2)


def test_slice_query_syntax():
    S = fetch_awesome.Slice
    assert S("awesome", None, None, None, None).query() == "topic:awesome"
    assert S("awesome", 10000, None, None, None).query() == "topic:awesome stars:>=10000"
    assert S("awesome", 500, 999, None, None).query() == "topic:awesome stars:500..999"
    assert S("awesome", 0, 0, None, None).query() == "topic:awesome stars:0"
    s = S("awesome", 0, 0, dt.date(2015, 1, 1), dt.date(2015, 12, 31))
    assert s.query() == "topic:awesome stars:0 created:2015-01-01..2015-12-31"
    assert s.key == "awesome|0-0|2015-01-01-2015-12-31"
    assert S("awesome", 0, 0, dt.date(2015, 1, 1), None).query() == f"topic:awesome stars:0 created:2015-01-01..{dt.date.today()}"   # 仅 d1 → 上界 today
    assert S("awesome", 0, 0, None, dt.date(2015, 12, 31)).query() == "topic:awesome stars:0 created:2000-01-01..2015-12-31"      # 仅 d2 → 下界 DATE_MIN


def test_next_split_sequence():
    S = fetch_awesome.Slice
    root = S("awesome", None, None, None, None)
    subs = fetch_awesome.next_split(root)
    assert len(subs) == 13 and all(s.lo is not None for s in subs)       # 无 star 界 → 13 个 star 桶
    subs = fetch_awesome.next_split(S("awesome", 0, 0, None, None))
    assert len(subs) == 2 and subs[0].d1 == fetch_awesome.DATE_MIN and subs[1].d2 == dt.date.today()   # 桶内 → 日期二分（d2 物化为 today）
    assert fetch_awesome.next_split(S("awesome", 0, 0, dt.date(2015, 1, 1), dt.date(2015, 1, 1))) is None  # 单日不可再切
    # R18-1：today 固化进 ledger 并穿透 next_split → 同一 today 子片 key 确定（跨午夜重启不再重切出不同 key）
    s = S("awesome", 0, 0, None, None)
    frozen = [x.key for x in fetch_awesome.next_split(s, dt.date(2026, 12, 1))]
    assert frozen == [x.key for x in fetch_awesome.next_split(s, dt.date(2026, 12, 1))] and frozen[1].endswith("-2026-12-01")


def test_split_by_dates_no_gap_no_overlap():
    s = fetch_awesome.Slice("x", 0, 0, dt.date(2020, 1, 1), dt.date(2020, 12, 31))
    a, b = fetch_awesome.split_by_dates(s)
    assert a.d1 == s.d1 and b.d2 == s.d2 and a.d2 + dt.timedelta(days=1) == b.d1


def test_merge_unions_sources_and_ranks():
    a = fetch_awesome.to_record({"id": 1, "full_name": "o/r", "stargazers_count": 10, "topics": ["awesome"]}, "awesome", "list")
    b = fetch_awesome.to_record({"id": 1, "full_name": "o/r", "stargazers_count": 10, "topics": ["agent"]}, "agent", "subject", rank=3)
    fetch_awesome.merge(a, b)
    assert sorted(a["source_topics"]) == ["agent", "awesome"]
    assert sorted(a["seed_kind"]) == ["list", "subject"]
    assert a["subject_ranks"] == {"agent": 3}


def test_check_gates_three_doors():
    ok = {"A_declared": 50000, "B_harvested": 50010, "C_unique": 40000, "drift_ratio": 0.0002, "incomplete": []}
    assert fetch_awesome.check_gates(ok, 40000) == (True, [])
    bad = dict(ok, incomplete=["awesome|0-0|2020-01-01-2020-01-01"], drift_ratio=0.02)
    good, reasons = fetch_awesome.check_gates(bad, 39999)
    assert not good and any("门1" in r for r in reasons) and any("门2" in r for r in reasons) and any("门3" in r for r in reasons)
    good, reasons = fetch_awesome.check_gates(dict(ok, C_unique=50011, B_harvested=50000), 50011)   # 门3b：文件行数 = C 也拦 C > B
    assert not good and any("C > B" in r for r in reasons)


def test_build_outputs_incomplete_only_flags_ge_1pct(tmp_path, monkeypatch):
    import json as _json
    monkeypatch.setattr(fetch_awesome, "DATA", tmp_path)
    monkeypatch.setattr(fetch_awesome, "SHARDS", tmp_path / "shards")
    monkeypatch.setattr(gh_common, "DATA", tmp_path)          # write_repos/iter_repos 读的是 gh_common.DATA → 测试不得碰真实 repos.jsonl.gz
    (tmp_path / "shards").mkdir()
    led = {"declared": {"awesome": 1000}, "completed": {}}
    rows = [{"id": i, "full_name": f"o/r{i}", "stargazers_count": 1, "topics": []} for i in range(1000)]
    for key, n in (("awesome|100-199|*", 1000), ("awesome|200-499|*", 995), ("awesome|500-999|*", 980)):   # 0% / 0.5% / 2% drift
        _json.dump({"slice": key, "seed": "awesome", "kind": "list", "total": n, "items": rows[:n]}, open(fetch_awesome.shard_path(key), "w", encoding="utf-8"))
        led["completed"][key] = {"rows": n, "total": 1000}
    monkeypatch.setattr(fetch_awesome, "load_ledger", lambda: led)
    rc = fetch_awesome.build_outputs({"list_seeds": ["awesome"], "subject_seeds": []}, 0)
    m = _json.load(open(tmp_path / "fetch_manifest.json", encoding="utf-8"))
    assert m["incomplete"] == ["awesome|500-999|*"] and rc == 1        # 只有 ≥1% 的切片进 incomplete；A≠B 也触发门 2


def test_shard_path_windows_safe_and_bijective(tmp_path, monkeypatch):
    """切片 key 含 `|`/`*`（Windows 保留字符）→ 文件名必须百分号编码：无保留字符、可逆、不同 key 不碰撞。"""
    import urllib.parse
    monkeypatch.setattr(fetch_awesome, "SHARDS", tmp_path)
    keys = ["awesome|*-*|*-*", "awesome|100-199|*-*", "awesome|0-0|2015-01-01-2015-12-31", "agent|subject|top150"]
    names = [fetch_awesome.shard_path(k).name for k in keys]
    assert all(n.endswith(".json") and not set(n) & set('<>:"/\\|?*') for n in names)   # Windows 文件名保留字符全排除
    assert [urllib.parse.unquote(n[:-5]) for n in names] == keys                        # 双射：可逆
    assert len(set(names)) == len(keys) and fetch_awesome.shard_path(keys[0]).parent == tmp_path


def test_harvest_slice_oversized_is_probe_only(monkeypatch):
    calls = []
    def fake_search(q, page=1, per_page=100):
        calls.append(page)
        return {"total_count": 20355, "items": [{"id": page, "full_name": f"o/r{page}", "stargazers_count": 1, "topics": []}]}
    monkeypatch.setattr(fetch_awesome, "search_repositories", fake_search)
    monkeypatch.setattr(fetch_awesome.time, "sleep", lambda s: None)
    items, total = fetch_awesome.harvest_slice(fetch_awesome.Slice("awesome-list", None, None, None, None))   # full-cap, oversized
    assert total == 20355 and calls == [1]                                   # 只探针，不翻页
    calls.clear()
    items, total = fetch_awesome.harvest_slice(fetch_awesome.Slice("agent", None, None, None, None), max_pages=2)  # subject Top-K
    assert calls == [1, 2] and len(items) == 2                               # 显式限页的主题种子仍抓第 2 页
    calls.clear()
    def fake_search_small(q, page=1, per_page=100):                          # 真实 API 行为：满页 100、末页 50 → 两页共 150
        calls.append(page)
        n = max(0, min(per_page, 150 - (page - 1) * per_page))
        return {"total_count": 150, "items": [{"id": (page - 1) * per_page + i, "full_name": f"o/r{page}-{i}", "stargazers_count": 1, "topics": []} for i in range(n)]}
    monkeypatch.setattr(fetch_awesome, "search_repositories", fake_search_small)
    items, total = fetch_awesome.harvest_slice(fetch_awesome.Slice("topics", 100, None, None, None))              # ≤ CAP → 正常翻页
    assert calls == [1, 2] and len(items) == 150


def test_overlapping_slices_guard():
    """R18-1 门2 辅助：同种子清单型切片 star 区间与 created 区间同时相交即重叠（today 漂移重切 → 旧 shard 仍在 completed → B 重复计数）。"""
    ok = {
        "topics|*-*|*-*": {"rows": 427, "total": 427},                                  # ≤CAP 根直接成叶：lo/hi/d1/d2 全无界
        "awesome|100-199|*-*": {"rows": 50, "total": 50}, "awesome|200-499|*-*": {"rows": 10, "total": 10},   # star 桶互斥
        "awesome|500-*|*-*": {"rows": 30, "total": 30},                                  # 开上界桶与 0-0 桶互斥
        "awesome|0-0|2000-01-01-2013-06-15": {"rows": 900, "total": 900},               # 日期二分互补，不重叠
        "awesome|0-0|2013-06-16-2026-12-01": {"rows": 800, "total": 800},
        "agent|subject|top150": {"rows": 150, "total": 150, "kind": "subject"},         # 主题型不参与
    }
    assert fetch_awesome.overlapping_slices(ok) == []
    drift = dict(ok, **{"awesome|0-0|2000-01-01-2013-06-20": {"rows": 900, "total": 900}})   # 跨午夜重切：中点漂移 → 与两旧叶子相交
    hits = fetch_awesome.overlapping_slices(drift)
    assert len(hits) == 2 and all("awesome|0-0|2000-01-01-2013-06-20" in h for h in hits)
    assert fetch_awesome.parse_slice_key("awesome|10000-*|*-*") == ("awesome", 10000, None, None, None)
    assert fetch_awesome.parse_slice_key("agent|subject|top150") is None                  # 非清单型 key 不解析


def test_tracks_yaml_invariants():
    rules = classify.load_rules()
    assert set(rules.priority) == set(rules.tracks), "priority 与 tracks 必须一一对应"
    assert len(rules.priority) == len(rules.tracks) == len({t["id"] for t in rules.tracks.values()}), "priority/id 不得重复"
    assert rules.default == "other" and rules.default in rules.tracks
    assert set(rules.overrides.values()) <= set(rules.tracks), "overrides 只能指向已有赛道"
    dup_t = {t["id"]: [k for k, n in __import__("collections").Counter(t.get("topics") or []).items() if n > 1] for t in rules.tracks.values()}
    dup_k = {t["id"]: [k for k, n in __import__("collections").Counter(t.get("keywords") or []).items() if n > 1] for t in rules.tracks.values()}
    assert not {k: v for k, v in dup_t.items() if v}, f"topics 含重复标签（每个都会重复计分）: {dup_t}"
    assert not {k: v for k, v in dup_k.items() if v}, f"keywords 含重复模式: {dup_k}"
    assert rules.farm_track in rules.tracks, "farm_track 必须是已有赛道"
    seeds = gh_common.load_yaml(gh_common.BASE / "seeds.yaml")
    banned = set(seeds["list_seeds"]) | {"awesome-list"}
    offenders = {t["id"]: sorted(banned & set(t.get("topics") or [])) for t in rules.tracks.values()}
    offenders = {k: v for k, v in offenders.items() if v}
    assert not offenders, f"这些赛道的 topics 含种子标签（会吸走全部清单）: {offenders}"
    assert rules.other_gate == 0.10 and "other_gate" in rules.tracks_cfg, "tracks.yaml 顶层 other_gate=0.10（build_index 门阈值可配）"
    assert classify.Rules({"tracks": [], "priority": [], "default_track": "other", "other_gate": 0.25}).other_gate == 0.25
    assert classify.Rules({"tracks": [], "priority": [], "default_track": "other"}).other_gate == 0.10   # 缺省 10%


def test_build_index_refuses_when_gates_not_ok(monkeypatch):
    """终审：manifest gates_ok=False → build_index 三要素记日志并 exit 1，不写任何下游产物。"""
    real = build_index.read_json
    msgs = []
    monkeypatch.setattr(build_index, "setup_stdout", lambda: None)
    monkeypatch.setattr(build_index, "log", lambda m: msgs.append(m))
    monkeypatch.setattr(build_index, "read_json",
                        lambda p: {"snapshot": "2026-11-30T21:00:43Z", "gates_ok": False, "gate_reasons": ["门2: 漂移 2%"]}
                        if Path(p).name == "fetch_manifest.json" else real(p))
    monkeypatch.setattr(build_index, "write_json", lambda *a, **k: (_ for _ in ()).throw(AssertionError("门未过不得写产物")))
    monkeypatch.setattr(build_index, "write_json_gz", lambda *a, **k: (_ for _ in ()).throw(AssertionError("门未过不得写产物")))
    assert build_index.main() == 1
    assert any("gates_ok=False" in m and "门2: 漂移 2%" in m and "怎么修" in m for m in msgs)


def test_resolve_keyword_hijacks_fixed():
    """R11：劫持词收紧回归——design/profil/kernel/autonomous/network/maps/unity/electron/react 等不再误吸；覆盖缺口词能命中。
    Step 7 调优后两例期望值随之更新（规则有意为之）：design patterns → algorithms（软件设计桶）；GitHub Profile README → productivity-tools。"""
    rules = classify.load_rules()
    cases = {
        "x/awesome-design-patterns": ("design patterns for humans", "algorithms"),
        "x/profile-readme": ("GitHub Profile README", "productivity-tools"),
        "x/awesome-bash": ("bash shell scripting", "productivity-tools"),
        "x/awesome-go": ("A curated list of awesome Go frameworks, libraries and software", "lang-go"),
        "x/neural-net": ("neural network resources", "ml"),
        "x/linux-kernel": ("Linux kernel internals", "systems-arch"),
        "x/self-driving": ("autonomous driving", "robotics-embedded"),
        "x/awesome-electron": ("electron apps", "desktop"),
        "x/electron-microscopy": ("electron microscopy image processing", "cv"),
        "x/react-native-ui": ("react native components", "mobile"),
        "x/awesome-unity": ("unity assets", "game-dev"),
        "x/eval-harness": ("model evaluation benchmark", "mlops-infra"),
        "x/awesome-js-benchmarks": ("a curated list of JavaScript benchmarks", "lang-js-ts"),
    }
    for fn, (desc, want) in cases.items():
        got = classify.resolve_track({"full_name": fn, "topics": [], "description": desc}, rules)
        assert got == want, f"{fn}: {desc!r} → {got}, want {want}"


def test_tuning_round2_no_generic_hijacks():
    """R19：调优二轮——调优引入的泛标签（best-practices/stack/enterprise/foss/json/markdown…）已移除，不再吸走无关仓库；
    mlops 的 ml 已锚定（yaml/xml benchmarks 不再误入）。四条用例文本去掉了 ruling 原文里会触发其他赛道合法关键词的词（css/frontend/android/html），期望值不变。"""
    rules = classify.load_rules()
    cases = {
        "x/awesome-best-practices": ("protips and best practices", "other"),
        "x/compose-examples": ("compose examples", "other"),
        "x/case-studies": ("case studies for enterprise", "other"),
        "x/oh-my-foss": ("foss apps", "other"),
        "x/papers-we-love": ("papers from computer science conferences", "books-docs"),
        "x/awesome-benchmarks": ("yaml and xml benchmarks", "other"),
    }
    for fn, (desc, want) in cases.items():
        got = classify.resolve_track({"full_name": fn, "topics": [], "description": desc}, rules)
        assert got == want, f"{fn}: {desc!r} → {got}, want {want}"
    # topic 级：被移除的泛标签单独出现时不再归入任何赛道（fixtures 无描述，只验 topic 路由）
    removed = ["best-practices", "guidelines", "mvvm", "tree", "sort", "stack", "dictionary", "dict", "dictionaries",
               "json", "markdown", "web", "website", "websites", "github-pages",
               "enterprise", "foss", "analytics", "marketplace", "free-software",
               "pair-programming", "cursor", "skills", "backup", "server", "translation", "notes",
               "rtl", "wearable", "wearables", "hardware", "bluesky", "decentralized",
               "midi", "daw", "synth", "music-production", "vr", "augmented-reality", "virtual-reality",
               "json-schema", "w3c", "static-analysis", "payload", "ai-theory", "applied-ai", "matrix"]
    for tp in removed:
        assert classify.resolve_track({"full_name": "x/y", "topics": [tp], "description": ""}, rules) == "other", tp
    # 所有权迁移：edu 的 interview-preparation → algorithms；lang-js-ts 的 rollup → web3；books-docs 的 programming → edu（本就归 edu）
    assert classify.resolve_track({"full_name": "x/y", "topics": ["interview-preparation"], "description": ""}, rules) == "algorithms"
    assert classify.resolve_track({"full_name": "x/y", "topics": ["rollup"], "description": ""}, rules) == "web3"
    assert classify.resolve_track({"full_name": "x/y", "topics": ["programming"], "description": ""}, rules) == "edu-learning"


def test_resolve_priority_order():
    """R23 加权评分：overrides 绝对优先；关键词（名 +5 / 描述 +3）胜过单个 topic(+2)；两个被拥有的 topic 平分 → priority 先者；无信号 → other。"""
    rules = classify.load_rules()
    assert classify.resolve_track({"full_name": "sindresorhus/awesome", "topics": []}, rules) == "meta"       # 1 overrides 绝对优先
    r = {"full_name": "x/awesome-relay", "topics": ["web3", "security"], "description": "restaking protocol"}
    assert classify.resolve_track(r, rules) == "web3"                                                       # 2 描述关键词(+3)+自有 topic(+2)=5 胜过单个 topic(+2)
    r = {"full_name": "x/y", "topics": ["pytorch", "agent"], "description": ""}
    assert classify.resolve_track(r, rules) == "agent"                                                       # 3 两个被拥有的 topic 各 +2 平分 → priority 先者(agent)
    assert classify.resolve_track({"full_name": "x/awesome-cuda-kernels", "topics": [], "description": ""}, rules) == "dl-framework"  # 4 仓库名命中关键词 +5
    assert classify.resolve_track({"full_name": "x/z", "topics": [], "description": "zzz qqq"}, rules) == "other"  # 5 兜底


AUDIT = [  # Task 9 独立审计（seed 7）30 抽样中的 9 例误判 + 4 例预期迁移；记录取自 repos.jsonl.gz（描述/topics 原样），期望 = 审计员答案
    ("ChampyTech/github-profile-dashboard", "📝 A collection of useful links for exploring and managing your GitHub profile.", ["collection", "dashboard", "github", "github-profile", "github-profile-info", "links", "list", "lists", "management", "profile", "profile-management", "resources", "useful"], "productivity-tools"),
    ("xandie985/data-scientist-roadmap2024", "Here lies the resources and topics necessary for the role of Data Scientist and Machine Learning", ["data-science", "data-visualization", "devops", "docker", "grind75", "huggingface", "interview-preparation", "interview-questions", "leetcode", "llm", "machine-learning", "mlops", "python", "pytorch", "r", "resources", "sql", "statistics", "transformers"], "ml"),
    ("symbioticfi/awesome-relay", "Awesome symbiotic relay", ["awesome", "decentralized", "p2p", "security", "web3"], "web3"),
    ("ishandutta2007/Awesome-Environment-Variable-Managers", "Top Environment Variable Managers (Opensource)  Star if you like it! ", ["awesome-list", "configuration-management", "curated-list", "devops-tools", "dotenv", "environment-variables", "secrets-management"], "devops-cloud"),
    ("Mr-DS-ML-85/Awesome-Camera-Guide", "Camera Choice for Vlogging and Photography", ["awesome", "awesome-readme", "blog", "blogging", "camera", "camera-image", "canon", "guides", "help", "lens"], "media-creative"),
    ("MohamedAbdallah-14/awesome-claude-hooks", "Production-ready Claude Code hooks: security guards, quality gates, automation, context injection, and starter packs. Tested, auditable, copy-paste installable.", ["ai-coding", "anthropic", "automation", "awesome-list", "claude", "claude-code", "developer-tools", "devtools", "hooks", "security", "shell"], "agent"),
    ("parkjui92/awesome-research-stages", "연구 단계별 오픈소스 도구 모음 — 주제설정·선행연구·분석틀·데이터 분석·결론 (social science & policy research)", ["awesome-list", "causal-inference", "korean", "literature-review", "policy-research", "qualitative-research", "research-tools", "social-science"], "edu-learning"),
    ("tinyhref/firebase-alternatives", "A curated collection of the best alternatives to Firebase", ["alternative", "awesome", "firebase", "tinyhref"], "business-product"),
    ("CodesbyFebin/awesome-real-time-ai", "Real-time AI resources", ["awesome", "real-time-systems", "streaming"], "ai-llm"),
    ("Snailclimb/JavaGuide", "Java 面试 & 后端通用面试指南，覆盖计算机基础、数据库、分布式、高并发、系统设计与 AI 应用开发", ["agent", "ai", "context-engineering", "deepseek", "interview", "java", "mcp", "mysql", "redis", "redisson", "skills", "springai", "system-design"], "lang-jvm"),
    ("thedaviddias/Front-End-Checklist", "🗂 The essential checklist for modern web development, for humans and AI agents", ["ai-agent", "ai-agents", "checklist", "css", "front-end-developer-tool", "front-end-development", "frontend", "guidelines", "html", "javascript", "lists", "reference", "resources", "rules", "web-development"], "frontend"),
    ("analysis-tools-dev/static-analysis", "⚙️ A curated list of static analysis (SAST) tools and linters for all programming languages, config files, build tools, and more. The focus is on tools which improve code quality.", ["analysis", "awesome-list", "code-quality", "hacktoberfest", "linter", "sast", "static-analysis", "static-analyzers", "static-code-analysis"], "security"),
    ("kuchin/awesome-cto", "A curated and opinionated list of resources for Chief Technology Officers, with the emphasis on startups", ["architecture", "awesome", "awesome-list", "cto", "decision-making", "engineering-management", "hiring", "interviewing", "leadership", "management", "principles", "roadmap", "software-engineering", "startups"], "business-product"),
]


def test_audit_sample_routes():
    """R24：Task 9 独立审计（seed 7）的 9 例误判 + 4 例预期迁移，在加权评分 + 定向关键词下全部归位（awesome-relay 由 override 兜底：其真实描述无关键词，web3/security/p2p 三个 topic 平分）。"""
    rules = classify.load_rules()
    for fn, desc, topics, want in AUDIT:
        got = classify.resolve_track({"full_name": fn, "topics": topics, "description": desc}, rules)
        assert got == want, f"{fn}: → {got}, want {want}"


def test_farm_signatures_fallback_only():
    """R26：内容农场签名只在无任何 topic/关键词得分时兜底——带主题 topic 的农场仓按主题归类，无 topic 的才进 farm_track。"""
    rules = classify.load_rules()
    farm_desc = "Top Vision Language AI (Opensource)  Star if you like it! "
    assert classify.resolve_track({"full_name": "ishandutta2007/Awesome-Vision-Language-AI", "topics": ["computer-vision"], "description": farm_desc}, rules) == "cv"
    assert classify.resolve_track({"full_name": "ishandutta2007/Awesome-Restaurant-POS", "topics": [], "description": farm_desc}, rules) == "business-product"
    assert classify.resolve_track({"full_name": "ishandutta2007/Awesome-X", "topics": [], "description": "Top Construction Takeoff 🌟 Star if you like it! 🌟"}, rules) == "business-product"
    assert classify.resolve_track({"full_name": "x/y", "topics": [], "description": "nothing here"}, rules) == "other"


def test_topic_cap_three():
    """R26：每赛道最多计 3 个 topic——5 个 ai-llm 标签对 3 个 agent 标签是 6–6 平局（而非 10–6），按 priority → ai-llm；头部仓靠 override 到 agent。"""
    rules = classify.load_rules()
    r = {"full_name": "x/y", "topics": ["llm", "chatgpt", "gpt-4", "openai", "claude", "agent", "ai-agent", "mcp"], "description": ""}
    assert classify.resolve_track(r, rules) == "ai-llm"
    assert classify.resolve_track({"full_name": "Significant-Gravitas/AutoGPT", "topics": [], "description": ""}, rules) == "agent"


AUDIT2 = [  # Task 9 二轮审计（seed 7 补 3 例 + seed 99 5 例）；记录取自 repos.jsonl.gz（描述/topics 原样），期望 = 审计员答案（二选一时取首项）
    ("Machine-Learning-Tokyo/Deep_Reinforcement_Learning", "Resources, papers, tutorials", ["deep-reinforcement-learning", "reinforcement-learning", "resources"], "ml"),
    ("oskar-j/awesome-image-coloring", "A curated list of awesome AI-powered image coloring frameworks, libraries and software.", ["awesome-list", "deep-learning", "deep-neural-networks", "image-colorization"], "cv"),
    ("ishandutta2007/Awesome-Vaccine-Administration-Management", "Top Vaccine Administration Management (Opensource)  Star if you like it! ", ["awesome-list", "curated-list", "digital-adoption-platform", "digital-health", "fhir", "healthcare", "product-analytics", "usage-analytics", "user-adoption", "vaccine-management"], "bio-med"),
    ("ishandutta2007/Awesome-Vision-Language-AI", "Top Vision Language AI (Opensource)  Star if you like it! ", ["awesome-list", "computer-vision", "curated-list", "multimodal-ai", "multimodal-llm", "vision-language", "vision-language-models"], "ai-llm"),
    ("SecretFoundation/awesome-secret", "Curated list of Secret Network resources, both official and unofficial", ["awesome-list", "secret-network"], "web3"),
    ("ishandutta2007/Awesome-Workflow-Ai-Automation", "Top Workflow Ai Automation 🌟 Star if you like it! 🌟", ["ai-agents", "applied-ai", "automation", "awesome-list", "curated-list", "workflow-automation"], "agent"),
    ("Alan-8-bits/Age-of-Empires", "Game inspired by Age of Empires", ["interface", "list", "qtcreator", "vector"], "game-dev"),
    ("pieterjanscheir/awesome-belgian-law", "A curated list of websites, databases and tools for the Belgian legal and judicial sector", ["awesome", "awesome-list", "belgium", "courts", "justice", "law", "legal", "legal-tech"], "business-product"),
]


def test_audit_round2_routes():
    """R26：Task 9 二轮审计的 8 例（seed 7：3 / seed 99：5）在去重 + 农场兜底 + topic 上限 + 定向规则下全部归位。"""
    rules = classify.load_rules()
    for fn, desc, topics, want in AUDIT2:
        got = classify.resolve_track({"full_name": fn, "topics": topics, "description": desc}, rules)
        assert got == want, f"{fn}: → {got}, want {want}"


def test_topic_match_is_case_insensitive():
    rules = classify.load_rules()
    assert classify.resolve_track({"full_name": "x/y", "topics": ["PyTorch"], "description": ""}, rules) == "dl-framework"


def test_universe_map_targets_exist():
    umap = gh_common.load_yaml(gh_common.BASE / "universe_map.yaml")
    rules = classify.load_rules()
    import build_index
    root = gh_common.BASE.parent
    missing = [t["path"] for tid, ts in umap["tracks"].items() for t in ts if build_index.resolve_target(root, t["path"])[0] is None]
    assert not missing, f"universe_map 路径在当前布局与 讲透宇宙/ 下均不存在（目录改名或写错）: {missing}"
    unknown = set(umap["tracks"]) - set(rules.tracks)
    assert not unknown, f"universe_map 引用了 tracks.yaml 没有的赛道: {unknown}"
    for role in umap["roles"]:
        assert set(role["tracks"]) <= set(rules.tracks) and len(role["checkpoints"]) == 3


RECENT = f"{(dt.date.today() - dt.timedelta(days=10)).isoformat()}T00:00:00Z"
FIX = [
    {"id": 1, "full_name": "a/awesome-pytorch", "stars": 100, "description": "curated list", "topics": ["pytorch", "awesome"], "seed_kind": ["list"], "pushed_at": RECENT, "html_url": "u1"},
    {"id": 2, "full_name": "a/awesome-agent", "stars": 50, "description": "curated list", "topics": ["agent", "pytorch"], "seed_kind": ["list"], "pushed_at": "2020-01-01T00:00:00Z", "html_url": "u2"},
    {"id": 3, "full_name": "a/agent-fw", "stars": 10, "description": "an agent framework", "topics": ["agent"], "seed_kind": ["subject"], "pushed_at": RECENT, "html_url": "u3"},
]


def test_aggregate_topics_counts_top_and_curated():
    agg = build_index.aggregate_topics(FIX, {"agent": {"display_name": "Agent", "description": "d", "aliases": []}})
    by = {a["topic"]: a for a in agg}
    assert by["agent"]["repos"] == 2 and by["agent"]["stars"] == 60 and by["agent"]["top"][0] == "a/awesome-agent"
    assert by["agent"]["curated"] and by["agent"]["display_name"] == "Agent"
    assert by["pytorch"]["repos"] == 2 and not by["pytorch"]["curated"] and by["pytorch"]["by_kind"] == {"list": 2}


def test_cooccur_jaccard():
    pairs = build_index.cooccur(FIX, {"pytorch": 25, "agent": 30, "awesome": 40}, min_repos=20)
    assert pairs[0][:3] == ("agent", "pytorch", 1)           # 仅 a/awesome-agent 同时带 agent+pytorch
    assert abs(pairs[0][3] - 1 / 54) < 1e-9                   # jaccard = 1/(30+25-1)
    assert pairs[1][:3] == ("awesome", "pytorch", 1)


def test_track_stats_lists_subject_and_activity():
    stats = build_index.track_stats(FIX, classify.load_rules())
    assert stats["agent"]["count"] == 2 and stats["dl-framework"]["count"] == 1
    assert stats["agent"]["lists"] == 1 and stats["agent"]["subject_only"] == 1
    assert stats["agent"]["active_1y"] == 1                  # a/awesome-agent pushed 2020 → 不活跃


def test_track_stats_farm_count_and_snapshot_day():
    """R20：farm = 赛道内命中农场签名的仓数（名+描述），不改归类；active_1y 相对传入的快照日而非运行日。"""
    farm = {"id": 9, "full_name": "x/Awesome-POS", "stars": 1, "description": "Top Restaurant POS (Opensource)  Star if you like it! ",
            "topics": [], "seed_kind": ["list"], "pushed_at": RECENT, "html_url": "u9"}
    stats = build_index.track_stats(FIX + [farm], classify.load_rules())
    assert stats["business-product"]["farm"] == 1 and stats["business-product"]["count"] == 1   # 无 topic → 农场签名兜底进 farm_track
    assert stats["agent"]["farm"] == 0 and stats["agent"]["count"] == 2
    assert stats["business-product"]["top"][0]["full_name"] == "x/Awesome-POS"
    snap_day = dt.date.fromisoformat(RECENT[:10]) + dt.timedelta(days=400)   # 快照日比 push 晚 400 天 → 相对快照不活跃
    stats2 = build_index.track_stats(FIX + [farm], classify.load_rules(), today=snap_day)
    assert stats2["business-product"]["active_1y"] == 0 and stats2["agent"]["active_1y"] == 0


def test_universes_from_readme_bold_and_link():
    us = build_index.universes_from_readme(build_index.REPO_ROOT / "README.md")
    assert len(us) >= 40 and "讲透PyTorch" in us and "讲透Transformer" in us   # 粗体(A/B 节)与链接(C/D 节)两种格式都要收到
    assert "讲透KV Cache" in us and "讲透KV" not in us and "讲透AI for 职业" in us   # 终审：只按括号截断，不按空白截断
    assert not any(u.endswith(".md") for u in us)                                   # 链接到 .md 文件不算宇宙


def test_reverse_table_matches_path_segment():
    stats = {"dl-framework": {"count": 1, "targets": [{"path": "讲透模型/讲透PyTorch", "level": "deep"}]},
             "agent": {"count": 2, "targets": [{"path": "讲透Agent", "level": "deep"}, {"path": "前沿与媒体/08-x.md", "level": "topic"}]}}
    rev = build_index.reverse_table(stats, ["讲透PyTorch", "讲透Agent", "讲透法学"])
    assert rev == {"讲透PyTorch": ["dl-framework"], "讲透Agent": ["agent"], "讲透法学": []}
    rev2 = build_index.reverse_table({"agent": {"count": 2, "targets": [{"path": "讲透宇宙/01-学/讲透Agent", "level": "deep"}]}},
                                     ["讲透PyTorch", "讲透Agent"])
    assert rev2["讲透Agent"] == ["agent"]                      # 合并后的 讲透宇宙/0X-*/ 路径段同样匹配


def test_resolve_target_dual_layout(tmp_path, monkeypatch):
    """R28/R31：原路径存在 → 原样；不存在 → 讲透宇宙/ 递归找同名目录（全后缀优先，覆盖四段嵌套），再退回 讲透宇宙/*/<末段> 与 */<末段>；
    main_path 按 origin/main 树核对（None = 不在 main，仅提示；记到该段为止的前缀而非文件父目录）；main 树不可用 → missing_on_main 置空。"""
    root = tmp_path / "repo"
    for d in ("讲透宇宙/01-学/讲透Agent", "讲透宇宙/01-学/讲透模型/讲透PyTorch", "前沿与媒体", "工程化手册库"):
        (root / d).mkdir(parents=True)
    (root / "前沿与媒体" / "37-x.md").write_text("x", encoding="utf-8")
    (root / "讲透宇宙" / "01-学" / "讲透模型" / "讲透PyTorch" / "README.md").write_text("x", encoding="utf-8")
    assert build_index.resolve_target(root, "工程化手册库") == ("工程化手册库", None)       # 无 main 树 → main_path=None
    assert build_index.resolve_target(root, "讲透Agent") == ("讲透宇宙/01-学/讲透Agent", None)   # 旧路径不在此布局 → 讲透宇宙/ 下找到
    assert build_index.resolve_target(root, "讲透模型/讲透PyTorch")[0] == "讲透宇宙/01-学/讲透模型/讲透PyTorch"   # R31：四段嵌套，全后缀匹配
    assert build_index.resolve_target(root, "讲透PyTorch")[0] == "讲透宇宙/01-学/讲透模型/讲透PyTorch"          # R31：裸名无更近者 → 同一处
    assert build_index.resolve_target(root, "前沿与媒体/37-x.md") == ("前沿与媒体/37-x.md", None)
    assert build_index.resolve_target(root, "nope/zzz") == (None, None)
    tree = build_index.MainTree({"讲透宇宙/01-学/讲透Agent/README.md", "前沿与媒体/37-x.md", "工程化手册库/a.md",
                                 "code领域/x/README.md", "讲透宇宙/01-学/讲透模型/讲透PyTorch/README.md",
                                 "讲透宇宙/01-学/讲透Agent/Agent框架案例/ClaudeCode源码深读/01-x.md", "实例/用例库/a.md"})
    assert build_index.resolve_target(root, "讲透Agent", tree) == ("讲透宇宙/01-学/讲透Agent", "讲透宇宙/01-学/讲透Agent")
    assert build_index.resolve_target(root, "讲透模型/讲透PyTorch", tree) == ("讲透宇宙/01-学/讲透模型/讲透PyTorch", "讲透宇宙/01-学/讲透模型/讲透PyTorch")
    assert tree.lookup("前沿与媒体/37-x.md") == "前沿与媒体/37-x.md" and tree.lookup("工程化手册库") == "工程化手册库"
    assert tree.lookup("code-projects/体系结构实验室") is None                               # 未入库目标 → missing_on_main
    assert tree.lookup("讲透Agent/Agent框架案例") == "讲透宇宙/01-学/讲透Agent/Agent框架案例"   # R31：前缀到该段为止，不是 …/ClaudeCode源码深读
    assert tree.lookup("实例") == "实例" and tree.lookup("用例库") == "实例/用例库"             # R31：不是 实例/用例库
    # coverage：resolved 用于渲染（path 被改写为 resolved），declared 保留原文，targets_missing/_on_main 分开
    umap = {"tracks": {"agent": [{"path": "讲透Agent", "level": "deep"}, {"path": "nope/zzz", "level": "topic"},
                                 {"path": "讲透模型/讲透PyTorch", "level": "deep"}]}}
    stats = {"agent": {"count": 1, "name": "A"}}
    per, missing, missing_main = build_index.coverage(umap, stats, root, tree)
    assert per["agent"]["status"] == "✅" and [t["path"] for t in per["agent"]["targets"]] == ["讲透宇宙/01-学/讲透Agent", "讲透宇宙/01-学/讲透模型/讲透PyTorch"]
    assert per["agent"]["targets"][0]["declared"] == "讲透Agent" and per["agent"]["targets"][0]["main_path"] == "讲透宇宙/01-学/讲透Agent"
    assert missing == ["agent -> nope/zzz"] and missing_main == ["agent -> nope/zzz"]   # zzz 两处皆无（两表都进）
    # main 树不可用：不得把全部目标标为 missing_on_main；三要素记一行
    msgs = []
    monkeypatch.setattr(build_index, "log", lambda m: msgs.append(m))
    per2, missing2, missing_main2 = build_index.coverage(umap, stats, root, None)
    assert missing2 == ["agent -> nope/zzz"] and missing_main2 == [] and all(t["main_path"] is None for t in per2["agent"]["targets"])
    assert len(msgs) == 1 and all(k in msgs[0] for k in ("什么错", "为什么", "怎么修")) and "置空" in msgs[0]


def test_resolve_target_prefers_full_suffix_over_same_name_elsewhere(tmp_path):
    """R31：同名目录多处（讲透宇宙/02-透/讲透PyTorch 与 …/讲透模型/讲透PyTorch）→ 声明 讲透模型/讲透PyTorch 取全后缀匹配者；裸名取排序首个。"""
    root = tmp_path / "repo2"
    (root / "讲透宇宙" / "01-学" / "讲透模型" / "讲透PyTorch").mkdir(parents=True)
    (root / "讲透宇宙" / "02-透" / "讲透PyTorch").mkdir(parents=True)
    assert build_index.resolve_target(root, "讲透模型/讲透PyTorch")[0] == "讲透宇宙/01-学/讲透模型/讲透PyTorch"
    assert build_index.resolve_target(root, "讲透PyTorch")[0] == "讲透宇宙/01-学/讲透模型/讲透PyTorch"   # 排序首个（01-学 < 02-透）
    root3 = tmp_path / "repo3"
    (root3 / "讲透宇宙" / "02-透" / "讲透PyTorch").mkdir(parents=True)
    (root3 / "讲透宇宙" / "01-学" / "讲透模型" / "讲透PyTorch").mkdir(parents=True)
    assert build_index.resolve_target(root3, "讲透模型/讲透PyTorch")[0] == "讲透宇宙/01-学/讲透模型/讲透PyTorch"   # 与目录创建顺序无关
    # 讲透宇宙 外的目录仍走 */<末段> 退路
    (root3 / "top-cs-projects").mkdir()
    assert build_index.resolve_target(root3, "top-cs-projects")[0] == "top-cs-projects"


S_MINI = {"snapshot": "2026-12-01T00:00:00Z", "mode": "unauthenticated", "A": 100, "B": 100, "C": 80,
          "drift_ratio": 0.0, "api_calls": 12, "overlap": {"awesome&awesome-list": 60},
          "stats": {"repos": 80, "lists": 70, "subject_only": 10, "topics": 9, "curated_topics": 3,
                    "cooccur_pairs": 2, "explore_topics": 1200},
          "track_order": ["agent", "other"], "gaps": ["other"],
          "tracks": {"agent": {"id": "agent", "name": "AI Agent 与编排", "count": 50, "lists": 45, "stars_total": 999,
                               "active_1y": 40, "status": "✅", "targets": [{"path": "讲透Agent", "level": "deep"}],
                               "top": [{"full_name": "a/b", "stars": 5, "html_url": "https://github.com/a/b", "pushed_at": "2026-01-01", "description": "d|e"}]},
                     "other": {"id": "other", "name": "其他/待归类", "count": 30, "lists": 25, "stars_total": 1, "active_1y": 1,
                               "status": "❌", "targets": [], "top": []}},
          "universes": {"讲透Agent": ["agent"], "讲透法学": []},
          "roles": [{"id": "r", "name": "角色", "checkpoints": ["c1", "c2", "c3"],
                     "tracks": [{"id": "agent", "name": "AI Agent 与编排", "count": 50, "status": "✅",
                                 "targets": [{"path": "讲透Agent", "level": "deep"}],
                                 "top5": [{"full_name": "a/b", "stars": 5, "html_url": "https://github.com/a/b", "pushed_at": "2026-01-01", "description": "d"}]}]}]}


T_MINI = {"explore_total": 1200, "topics": [
    {"topic": "agent", "curated": True, "display_name": "Agent", "description": "d", "repos": 50, "stars": 999, "top": ["a/b"]},
    {"topic": "pytorch", "curated": False, "display_name": None, "description": None, "repos": 30, "stars": 500, "top": ["a/c"]},
    {"topic": "llm", "curated": False, "display_name": None, "description": None, "repos": 20, "stars": 100, "top": []}]}
PAIRS_MINI = [{"topic_a": "agent", "topic_b": "pytorch", "count": "1200", "jaccard": "0.3100"},
              {"topic_a": "agent", "topic_b": "llm", "count": "900", "jaccard": "0.1000"}]    # 仅第 1 对 J≥0.25 → mermaid 边


def test_render_head_has_triple_check_and_escapes_pipes():
    h = render_docs.head("01 · x", S_MINI)
    assert "A 声称 100 · B 抓取 100" in h and "C 去重唯一 80" in h and "= B 抓取" not in h   # 终审：A≈B 不写 "="
    assert "门 2 <1% 通过" in h and "门未过" not in h
    h_bad = render_docs.head("01 · x", {**S_MINI, "gates_ok": False, "gate_reasons": ["门2: 漂移 2%"]})
    assert "门 2 <1% 未过" in h_bad and "⚠️ 门未过: 门2: 漂移 2%" in h_bad                    # 门未过 → 横幅
    assert render_docs.esc("d|e") == "d\\|e"                       # 表格单元格里的竖线必须转义
    assert render_docs.nid("c++") == "c__" and render_docs.nid("machine-learning") == "machine_learning"


def test_render_all_docs_nonempty_and_links_relative():
    for text in (render_docs.render_01(S_MINI), render_docs.render_03(S_MINI), render_docs.render_04(S_MINI)):
        assert text.startswith("# 0") and "../讲透Agent)" in text
    assert "d\\|e" in render_docs.render_01(S_MINI)                       # 渲染结果里竖线必须已转义（不只是 esc 纯函数）
    assert "缺口清单" in render_docs.render_03(S_MINI) and "—（尚无 awesome 赛道对接）" in render_docs.render_03(S_MINI)
    assert "（无缺口）" in render_docs.render_03(S_MINI)                   # gaps=["other"] 被排除 → 显示"无缺口"
    assert "## 角色 `r`" in render_docs.render_04(S_MINI) and "c1；c2；c3" in render_docs.render_04(S_MINI)
    other_row = next(l for l in render_docs.render_03(S_MINI).splitlines() if "`other`" in l and l.startswith("|"))
    assert "—（兜底）" in other_row and "❌" not in other_row              # 终审：other 是兜底赛道，热力表不标 ❌


def test_render_farm_tag_only_when_positive():
    """R20：赛道标题/热力表仅当 farm>0 时附「（含农场签名 N）」；farm=0 或缺键不加。"""
    S_F = {**S_MINI, "tracks": {**S_MINI["tracks"], "agent": {**S_MINI["tracks"]["agent"], "farm": 7}}}
    assert "（含农场签名 7）" in render_docs.render_01(S_F) and "（含农场签名 7）" in render_docs.render_03(S_F)
    assert "含农场签名" not in render_docs.render_01(S_MINI) and "含农场签名" not in render_docs.render_03(S_MINI)
    assert render_docs.farm_tag({"farm": 0}) == "" and render_docs.farm_tag({}) == ""


def test_target_links_percent_encode_spaces_so_links_are_not_dead():
    """对接目标含空格（universe_map 的 前沿与媒体/15-AI for Science 专题.md 等）→ 链接目标必须 %20，否则 CommonMark 当纯文本。"""
    assert render_docs.rel("前沿与媒体/15-AI for Science 专题.md") == "前沿与媒体/15-AI%20for%20Science%20专题.md"
    S_SP = {**S_MINI, "tracks": {**S_MINI["tracks"], "agent": {**S_MINI["tracks"]["agent"],
                                "targets": [{"path": "前沿与媒体/15-AI for Science 专题.md", "level": "topic"}]}}}
    assert "(../前沿与媒体/15-AI%20for%20Science%20专题.md)" in render_docs.render_01(S_SP)   # targets_line
    assert "(../前沿与媒体/15-AI%20for%20Science%20专题.md)" in render_docs.render_03(S_SP)   # 热力表单元格
    assert "(../前沿与媒体/00-角色%20×%20专题推荐矩阵.md)" in render_docs.render_04(S_MINI)  # 静态链接也走 rel()


def test_render_02_is_pure_with_pairs_param_and_mermaid_edges_filtered_by_jaccard():
    text = render_docs.render_02(S_MINI, T_MINI, PAIRS_MINI)            # 纯函数：pairs 由调用方注入，函数内无文件 I/O
    assert text.startswith("# 02") and "| `agent` | Agent | 50 | d |" in text and "（显示 1 条）" in text
    assert "## 三、共现簇" in text and "| `agent` | `pytorch`(1,200, J=0.3100) · `llm`(900, J=0.1000) |" in text   # 共现簇表 + fmt 计数
    assert "（显示 3 个 topic）" in text and "（显示 1 对）" in text       # 截断计数标注
    assert "## 五、Top 40 topic 共现图" in text and render_docs.FENCE + "mermaid\ngraph LR" in text
    assert "agent[agent] --- pytorch[pytorch]" in text and "llm[llm]" not in text   # 仅 J≥0.25 的对成为 mermaid 边


def test_readme_block_has_triple_check_and_status_counts():
    blk = render_docs.readme_block(S_MINI)
    assert blk.startswith("<!-- STATS:START -->\n") and blk.endswith("<!-- STATS:END -->")
    assert "三重校验" in blk and "A 声称 100 ≈ B 抓取 100（漂移 0.000%，<1% 门通过）" in blk and "= B 抓取" not in blk
    assert "对接 1 ✅ / 0 🟡 / 0 ❌（不含 other 兜底）" in blk                    # Counter 计数：agent ✅；S_MINI 唯一 ❌ 是 other → 不计
    blk_bad = render_docs.readme_block({**S_MINI, "gates_ok": False, "gate_reasons": ["门2: A≠B"]})
    assert "⚠️ 门未过: 门2: A≠B" in blk_bad and "<1% 门未过" in blk_bad


def test_ordered_tracks_puts_other_last_and_readme_gap_count_excludes_other():
    assert render_docs.ordered_tracks({"track_order": ["other", "agent"], "tracks": {}}) == ["agent", "other"]
    assert render_docs.ordered_tracks({"track_order": ["b", "a"], "tracks": {}}) == ["b", "a"]       # 无 other → 原序
    assert "0 ❌（不含 other 兜底）" in render_docs.readme_block(S_MINI)                            # other 的 ❌ 不进 README 计数
    S_O = {**S_MINI, "track_order": ["other", "agent"]}                                           # 数据里 other 排前也要置末
    assert render_docs.render_01(S_O).index("`agent`") < render_docs.render_01(S_O).index("`other`")
    assert render_docs.render_03(S_O).index("`agent`") < render_docs.render_03(S_O).index("`other`")


def test_build_outputs_snapshot_from_shards_and_drifted(tmp_path, monkeypatch):
    """终审：manifest.snapshot = 各分片 fetched_at 最早值（非 now）；built_at 另记；drifted 收集 rows≠total 的清单切片（<1% 容忍）。"""
    import json as _json
    monkeypatch.setattr(fetch_awesome, "DATA", tmp_path)
    monkeypatch.setattr(fetch_awesome, "SHARDS", tmp_path / "shards")
    monkeypatch.setattr(gh_common, "DATA", tmp_path)
    (tmp_path / "shards").mkdir()
    rows = [{"id": i, "full_name": f"o/r{i}", "stargazers_count": 1, "topics": []} for i in range(1000)]
    led = {"declared": {"awesome": 2000}, "completed": {}}
    for key, n, t, at in (("awesome|100-199|*-*", 998, 1000, "2026-11-30T12:00:00Z"), ("awesome|200-499|*-*", 1000, 1000, "2026-11-30T10:00:00Z")):
        _json.dump({"slice": key, "seed": "awesome", "kind": "list", "total": t, "fetched_at": at, "items": rows[:n]},
                   open(fetch_awesome.shard_path(key), "w", encoding="utf-8"))
        led["completed"][key] = {"rows": n, "total": 1000}
    monkeypatch.setattr(fetch_awesome, "load_ledger", lambda: led)
    rc = fetch_awesome.build_outputs({"list_seeds": ["awesome"], "subject_seeds": []}, 5)
    m = _json.load(open(tmp_path / "fetch_manifest.json", encoding="utf-8"))
    assert rc == 0 and m["gates_ok"] is True and m["snapshot"] == "2026-11-30T10:00:00Z" and m["built_at"] >= m["snapshot"]
    assert m["drifted"] == [{"slice": "awesome|100-199|*-*", "rows": 998, "total": 1000}] and m["incomplete"] == []
    assert m["A_declared"] == 2000 and m["B_harvested"] == 1998 and m["C_unique"] == 1000    # 根探针 A=2000；同 id 去重 → C=1000，门3 过


def test_real_data_topics_gz_under_10mb_and_no_json():
    """R29：data/ 只保留 topics.json.gz（<10MB 红线），旧 topics.json 必须不存在。读真实 data/（只读）。"""
    assert not (gh_common.DATA / "topics.json").exists(), "旧 topics.json 仍在 data/，应 git rm 并删除"
    gz = gh_common.DATA / "topics.json.gz"
    assert gz.exists() and gz.stat().st_size < 10 * 2**20, f"topics.json.gz {gz.stat().st_size} B ≥ 10MB"
    T = gh_common.read_json_gz(gz)
    assert T["count"] == len(T["topics"]) and len(T["topics"]) > 1000


def test_real_query_topic_agent_majority_track():
    """终审：cmd_topic 所属赛道 = 多数票（平票按 priority），track_votes 入结果；真实数据 topic agent → agent。"""
    S, T, M = query.load()
    a = query.argparse.Namespace(name="agent", top=3)
    res = query.cmd_topic(a, S, T, M)
    assert res["track"]["id"] == "agent" and res["track_votes"]["agent"] == max(res["track_votes"].values())
    assert res["track"]["id"] in S["tracks"] and len(res["top_repos"]) == 3 and res["repos"] >= 100
    missing = query.cmd_topic(query.argparse.Namespace(name="zzz-no-such-topic", top=3), S, T, M)
    assert "error" in missing and "topics.json.gz" in missing["error"]


def test_query_find_track_by_id_or_name():
    S = {"tracks": {"agent": {"name": "AI Agent 与编排"}, "other": {"name": "其他/待归类"}}}
    assert query._find_track(S, "agent") == "agent"
    assert query._find_track(S, "AI Agent 与编排") == "agent"
    assert query._find_track(S, "nope") is None


def test_query_md_renders_error_and_track():
    assert "❌ x" in query.md({"error": "x", "suggestions": ["a"]})
    out = query.md({"name": "N", "id": "i", "rank": 1, "count": 5, "lists": 4, "stars_total": 9, "active_1y": 3,
                    "status": "✅", "targets": [{"path": "p"}],
                    "top": [{"full_name": "a/b", "stars": 1, "html_url": "u", "pushed_at": "2026-01-01", "description": "d"}]})
    assert "全站第 1" in out and "a/b" in out and "`p`" not in out and "对接: p" in out


def _run_cli(monkeypatch, argv, S, T, M):
    """stub load() 后跑 query.main()，返回 (exit code, stdout 文本)；全程零 data/ 访问。"""
    import io
    out = io.StringIO()
    monkeypatch.setattr(query, "load", lambda: (S, T, M))
    monkeypatch.setattr(query, "iter_repos", lambda: iter([]))
    monkeypatch.setattr(query, "setup_stdout", lambda: None)
    monkeypatch.setattr(query.sys, "argv", argv)
    monkeypatch.setattr(query.sys, "stdout", out)
    return query.main(), out.getvalue()


def test_query_exit_codes_empty_and_error(monkeypatch):
    S = dict(S_MINI); S["universes"] = {"讲透Agent": ["agent"]}
    T = {"topics": [{"topic": "agent", "repos": 2, "stars": 9, "curated": False, "display_name": None, "description": None, "top": ["a/b"]}]}
    M = {"snapshot": "2026-12-01T00:00:00Z", "mode": "unauthenticated", "A_declared": 1, "B_harvested": 1, "C_unique": 1,
         "drift_ratio": 0.0, "api_calls": 1, "elapsed_s": 1, "gates_ok": True, "gate_reasons": [], "incomplete": [], "oversize": [],
         "seeds": {"awesome": {"declared": 1, "slices": 1, "github_total": 1}}}
    monkeypatch.setattr(query, "load", lambda: (S, T, M))
    monkeypatch.setattr(query, "iter_repos", lambda: iter([]))
    monkeypatch.setattr(query.sys, "argv", ["query.py", "find", "zzz"])
    monkeypatch.setattr(query.sys, "stdout", __import__("io").StringIO())
    monkeypatch.setattr(query, "setup_stdout", lambda: None)                 # StringIO 无 reconfigure → 跳过 UTF-8 重配置
    assert query.main() == 1                                   # 空结果 → 1
    monkeypatch.setattr(query.sys, "argv", ["query.py", "map", "zzz"]);  assert query.main() == 1
    monkeypatch.setattr(query.sys, "argv", ["query.py", "track", "nope"]); assert query.main() == 1
    monkeypatch.setattr(query.sys, "argv", ["query.py", "track", "agent"]); assert query.main() == 0
    monkeypatch.setattr(query.sys, "argv", ["query.py", "--json", "track", "agent"]); assert query.main() == 0   # 前置 --json
    monkeypatch.setattr(query.sys, "argv", ["query.py", "track", "agent", "--top", "0"]); assert query.main() == 1  # --top 守卫


def test_query_stats_carries_gate_reasons_and_json_both_positions(monkeypatch):
    """stats 带 gate_reasons/incomplete（门未过时默认 Markdown 也给出为什么）；--json 放子命令前后都输出同一份合法 JSON。"""
    import json
    S, T = dict(S_MINI), {"topics": []}
    M = {"snapshot": "2026-12-01T00:00:00Z", "mode": "unauthenticated", "A_declared": 2, "B_harvested": 1, "C_unique": 1,
         "drift_ratio": 0.5, "api_calls": 1, "elapsed_s": 1, "gates_ok": False, "gate_reasons": ["门2: A 2 ≠ B 1"], "incomplete": ["awesome|0-0|x"],
         "oversize": [], "seeds": {"awesome": {"declared": 1, "slices": 1, "github_total": 1}}}
    rc, text = _run_cli(monkeypatch, ["query.py", "--json", "stats"], S, T, M)
    res = json.loads(text)
    assert rc == 0 and res["gates_ok"] is False and res["gate_reasons"] == ["门2: A 2 ≠ B 1"] and res["incomplete"] == ["awesome|0-0|x"]
    rc, text2 = _run_cli(monkeypatch, ["query.py", "stats", "--json"], S, T, M)
    assert rc == 0 and json.loads(text2) == res                           # 后置 --json 与前置等价
    rc, md_text = _run_cli(monkeypatch, ["query.py", "stats"], S, T, M)
    assert rc == 0 and "门2: A 2 ≠ B 1" in md_text and "awesome|0-0|x" in md_text


def test_query_not_found_errors_are_three_part(monkeypatch):
    """topic/track 未找到 → 三要素错误消息且保留 suggestions/ids；--top < 1 在 topic/find 同样被守卫。"""
    import json
    S, T, M = dict(S_MINI), {"topics": [{"topic": "agent", "repos": 2, "stars": 9, "curated": False, "display_name": None, "description": None, "top": ["a/b"]}]}, {"seeds": {}}
    rc, text = _run_cli(monkeypatch, ["query.py", "track", "nope", "--json"], S, T, M)
    res = json.loads(text)
    assert rc == 1 and all(k in res["error"] for k in ("什么错", "为什么", "怎么修")) and res["ids"] == ["agent", "other"]
    rc, text = _run_cli(monkeypatch, ["query.py", "topic", "agen", "--json"], S, T, M)
    res = json.loads(text)
    assert rc == 1 and "不在 topics.json" in res["error"] and res["suggestions"] == ["agent"]
    for argv in (["query.py", "topic", "agent", "--top", "0"], ["query.py", "find", "x", "--top", "-1"]):
        rc, text = _run_cli(monkeypatch, argv + ["--json"], S, T, M)
        assert rc == 1 and json.loads(text)["error"].startswith("什么错: --top 必须 ≥ 1")


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-q"]))
