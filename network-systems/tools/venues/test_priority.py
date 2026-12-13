#!/usr/bin/env python3
"""test_priority.py — priority.score/select 的 TDD 测试。

运行：python tools/venues/test_priority.py（exit 0 = 全过）
也兼容 pytest（函数名 test_*）。
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from priority import keyword_hits, score, select  # noqa: E402
from priority import select_floored  # noqa: E402

KEYWORDS = ["llm", "rdma", "congestion"]


def P(title, venue="infocom", year=2025, citations=0):
    """测试用论文记录（与管线归一化 schema 一致的最小集）。"""
    return {
        "title": title, "venue": venue, "year": year,
        "citations": citations, "authors": [], "doi": None,
        "abstract": None, "arxiv_id": None, "oa_pdf_url": None,
    }


def test_keyword_hits_counts_distinct_case_insensitive():
    assert keyword_hits("LLM Scheduling for RDMA Fabrics", KEYWORDS) == 2
    assert keyword_hits("A Study of Buffers", KEYWORDS) == 0
    # 同一关键词多次出现只计一次（distinct）
    assert keyword_hits("rdma and RDMA and rdma", KEYWORDS) == 1


def test_score_keyword_beats_plain_at_same_citations():
    a = P("Generic Routing Study", citations=10)
    b = P("LLM-driven Congestion Control", citations=10)
    assert score(b, KEYWORDS) > score(a, KEYWORDS)


def test_score_recency_weight_favors_new():
    old = P("T", year=2024, citations=20)
    new = P("T", year=2026, citations=20)
    assert score(new, KEYWORDS) > score(old, KEYWORDS)


def test_select_quota_prevents_venue_flood():
    papers = [P(f"infocom-{i}", "infocom", citations=100 - i) for i in range(50)]
    papers += [P(f"sigcomm-{i}", "sigcomm", citations=10) for i in range(5)]
    got = select(papers, quotas={"infocom": 10, "sigcomm": 5}, target=15)
    venues = [p["venue"] for p in got]
    # 即使 infocom 分数全面碾压，sigcomm 的 5 个配额也不被挤占
    assert venues.count("sigcomm") == 5, venues


def test_select_stops_at_target():
    papers = [P(f"p{i}", "nsdi", citations=i) for i in range(30)]
    got = select(papers, quotas={"nsdi": 100}, target=10)
    assert len(got) == 10


def test_select_floored_guarantees_each_venue_presence():
    # 高分 venue 论文足够淹没全局 target，但保底机制仍给低分 venue 留出席位
    papers = [P(f"infocom-{i}", "infocom", citations=100 - i) for i in range(40)]
    papers += [P(f"ton-{i}", "ton", citations=1) for i in range(10)]
    got = select_floored(papers, quotas={"infocom": 40, "ton": 10},
                         floors={"infocom": 5, "ton": 4}, target=20)
    venues = [p["venue"] for p in got]
    assert venues.count("ton") == 4, venues
    assert venues.count("infocom") == 16, venues


def test_select_deterministic_on_ties():
    papers = [P("B tie"), P("A tie"), P("C tie")]
    r1 = select(list(papers), quotas={"infocom": 3}, target=3)
    r2 = select(list(reversed(papers)), quotas={"infocom": 3}, target=3)
    assert [p["title"] for p in r1] == [p["title"] for p in r2]


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items())
             if n.startswith("test_") and callable(f)]
    fails = 0
    for name, fn in tests:
        try:
            fn()
            print(f"PASS {name}")
        except AssertionError as exc:
            fails += 1
            print(f"FAIL {name}: {exc}")
    print(f"--- {len(tests) - fails}/{len(tests)} passed ---")
    sys.exit(1 if fails else 0)
