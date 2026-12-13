#!/usr/bin/env python3
"""priority.py — 精读挑选打分与配额选取（纯逻辑，无网络）。

数据 schema（归一化论文记录）：
  {venue, year, title, authors[], citations, doi, abstract,
   arxiv_id, oa_pdf_url, source}

验证入口是 test_priority.py（TDD 金标准）：
  python tools/venues/test_priority.py   # exit 0 = 通过
"""
# ---- 默认关键词（权威来源是 venues.yaml 的 keywords:，这里只是兜底/测试用） ----
DEFAULT_KEYWORDS = [
    "llm", "large language model", "machine learning", "deep learning",
    "gpu", "ai cluster", "datacenter", "congestion", "scheduling",
    "telemetry", "rdma", "quic", "programmable", "p4", "sdn",
    "inference", "kv cache", "load balancing", "edge intelligence",
]

# ==== 用户调参区（学习模式贡献点）===========================================
# score() 是"哪些论文值得先读/先下"的唯一裁判。改这里 = 改语料形状。
# 现成旋钮：
#   KEYWORD_WEIGHT  关键词命中一次加多少分（vs 引用数）
#   YEAR_WEIGHT     按年乘子——新论文引用天然少，靠它补偿
KEYWORD_WEIGHT = 12
YEAR_WEIGHT = {2024: 1.0, 2025: 1.3, 2026: 1.6}


def score(paper, keywords=None):
    """精读优先级分数：越高越先下载/越靠前进 INDEX。

    默认策略：引用数 × 年份乘子 + 关键词加权。
    想改成纯引用数 → 删掉关键词项；想主题优先 → 调大 KEYWORD_WEIGHT。
    """
    keywords = keywords or DEFAULT_KEYWORDS
    cites = paper.get("citations") or 0
    year = paper.get("year") or 2024
    base = cites * YEAR_WEIGHT.get(year, 1.0)
    return base + KEYWORD_WEIGHT * keyword_hits(paper.get("title") or "", keywords)


# ============================================================================


def keyword_hits(title, keywords):
    """标题命中的不同关键词个数（大小写不敏感，同词只计一次）。"""
    t = title.lower()
    return sum(1 for kw in keywords if kw.lower() in t)


def select(papers, quotas, target=1000, keywords=None):
    """全局分数排序 + 每 venue 配额的贪心选取，凑满 target 为止。

    平分按 title 字典序破平——保证清单可复现（断点续传的前提）。
    quotas: {venue_key: 上限篇数}，未列出的 venue 上限 0。
    """
    keywords = keywords or DEFAULT_KEYWORDS
    ranked = sorted(
        papers,
        key=lambda p: (-score(p, keywords), p.get("title") or ""))
    picked, counts = [], {}
    for p in ranked:
        venue = p.get("venue") or "?"
        if counts.get(venue, 0) >= quotas.get(venue, 0):
            continue
        picked.append(p)
        counts[venue] = counts.get(venue, 0) + 1
        if len(picked) >= target:
            break
    return picked


def select_floored(papers, quotas, floors, target=1000, keywords=None):
    """两阶段选取：每个 venue 先保底 floors[venue] 篇（该 venue 内按分数），
    再全局按分数补齐到 target（受 quotas 上限约束）。

    保底解决"期刊引用积累慢 → 纯全局贪心颗粒无收"；上限解决
    "INFOCOM 体量淹没小会"。返回顺序：保底批在前，补齐批在后，
    批内均按分数降序。
    """
    keywords = keywords or DEFAULT_KEYWORDS
    ranked = sorted(
        papers,
        key=lambda p: (-score(p, keywords), p.get("title") or ""))
    counts, reserved, rest = {}, [], []
    for p in ranked:
        venue = p.get("venue") or "?"
        counts[venue] = counts.get(venue, 0) + 1
        if counts[venue] <= floors.get(venue, 0):
            reserved.append(p)
        else:
            rest.append(p)
    picked = list(reserved)
    if len(picked) >= target:
        return picked[:target]
    counts = {}
    for p in reserved:
        venue = p.get("venue") or "?"
        counts[venue] = counts.get(venue, 0) + 1
    for p in rest:
        venue = p.get("venue") or "?"
        if counts.get(venue, 0) >= quotas.get(venue, 0):
            continue
        picked.append(p)
        counts[venue] = counts.get(venue, 0) + 1
        if len(picked) >= target:
            break
    return picked


if __name__ == "__main__":
    print(__doc__)
