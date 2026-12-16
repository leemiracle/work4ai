# 05 · lib/fusion.py — 加权倒数排名融合（weighted RRF）

## 角色定位
207 行的跨源汇流点：pipeline 有多少个（子查询,源）流，就有多少份各自为政的排名表；weighted_rrf 把它们熔成一个全局候选池，同时守住去重、作者多样性与源多样性三条底线。没有它，"Reddit 第 1 名"和"HN 第 1 名"永远无法同台比较。上游 pipeline.run(:453)，下游 rerank。

## 内部结构
常量三枚：`RRF_K = 60`（:10，Cormack et al. 2009 标准平滑常数）、`_DIVERSITY_RELEVANCE_THRESHOLD = 0.25`（:38）、`_MAX_ITEMS_PER_AUTHOR = 3`（:40）；工具层 `_candidate_sort_key`（:13）、`_normalize_url`（:17）、`candidate_key`（:31）、`_extract_author`（:43）、`_apply_per_author_cap`（:51）、`_diversify_pool`（:74）；主函数 `weighted_rrf`（:110-207）。

## 外部连接
输入 `streams: dict[(label, source), list[SourceItem]]` 正是 RetrievalBundle 的第一个口袋 items_by_source_and_query（schema.py:161）；读 QueryPlan.subqueries 的 weight 与 plan.source_weights；产出 list[Candidate] 交 rerank.rerank_candidates（pipeline.py:454）继续加 LLM 分；pool_limit 由 DEPTH_SETTINGS（pipeline.py:51-55）按档位注入。

## 数据流
`weighted_rrf` 主线：按（子查询,源）遍历流 → 每条 item 算 key（URL 归一化优先，无 URL 退 source:item_id，:31-35）→ 分数 = `weight/(RRF_K+rank)`（:127），其中 weight=子查询权重×源权重（:124）→ 新 key 建 Candidate（带 provenance 溯源 metadata，:152-158）；旧 key 累加 rrf_score、追加 subquery_labels/native_ranks/sources/source_items（跨源同故事合并）→ 全部熔完排序（_candidate_sort_key :13，rrf_score→local_relevance→freshness 级联）→ `_apply_per_author_cap`（同作者至多 3 条）→ `_diversify_pool` 保每源最少在场 → 截 pool_limit。

## 设计决策
① **RRF 而非分数加权**：各源 relevance 分制不可通约（Reddit 的 0.8 和 YouTube 的 0.8 无互信基础），排名倒数天然免量纲；K=60 压平头部差异，防止单流霸榜；② **URL 归一化做主键**（:17-29）：小写+剥 www./old./m. 前缀+去 utm_* 追踪参数+去尾斜杠——同一故事在移动版/桌面版/带追踪码的 URL 下才算同一条；③ **单作者上限 3**（:40）针对"某大 V 刷屏吞掉整个池"的退化场景，且保优不保先（按质量序截断）；④ **每源最少保留**（:74，阈值 0.25）给冷门源留席位——弱源的一条高质量证据不该被强源洪流冲掉。

## 新人提示
溯源查证走 Candidate.metadata["provenance"]（:152-158）：每个流命中记 source/subquery_label/native_rank/item_id 四元组，"这条为什么排前面"一查便知；`seen_source_items`（:120）按（source,item_id）对做 O(1) 二次去重，防同一 item 跨子查询流重复挂到同一候选。
"为什么这条 Reddit 帖排在 HN 帖前面"——看 Candidate.native_ranks 与 subquery_labels 还原它的每个流名次与权重；"为什么两条明显相同的没合并"——多半是 URL 归一化没覆盖的变体（如 amp. 前缀），改 `_normalize_url` 要配 tests/test_fusion_v3.py 用例。调 RRF_K 影响头部集中度：K 小=更信第一名，K 大=更平均主义。pool_limit 不在本文件：它由 pipeline 的 DEPTH_SETTINGS（pipeline.py:51-55，quick 15/default 40/deep 60）按档位注入，改池大小去档位表改，别在融合层硬编码。排序键是四级级联（`_candidate_sort_key` :13：rrf_score→local_relevance→freshness→源标签+标题），并列时用源名与标题兜底保证输出确定性——同输入必同序，测试才可复现。
