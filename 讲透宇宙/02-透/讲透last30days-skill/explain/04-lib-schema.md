# 04 · lib/schema.py — v3 数据模型全家与序列化

## 角色定位
319 行却定义了整个引擎的"通用语"：17 路异构源的 payload 最终都被压成 `SourceItem`，一切下游模块（normalize/fusion/rerank/cluster/render/store）只认这套类型。它是数据平面与采集平面之间的防火墙——fetcher 可以千奇百怪，出了 normalize 之门必须说 schema 话。

## 内部结构
工具函数 `_drop_none`（:9，递归剥 None）/`_first_non_none`（:24）；七个 dataclass：`ProviderRuntime`（:32，planner/rerank 模型 pin）、`SubQuery`（:42，label/search_query/ranking_query/weight/sources）、`QueryPlan`（:59，intent/freshness_mode/cluster_mode/source_weights/notes）、`SourceItem`（:72）、`Candidate`（:98）、`Cluster`（:126）、`Report`（:143）、`RetrievalBundle`（:161，items_by_source_and_query+errors_by_source+artifacts 三口袋）；反序列化族 to_dict（:175）/provider_runtime_from_dict（:180）/subquery_from_dict（:189）/query_plan_from_dict（:199）/source_item_from_dict（:211）/candidate_from_dict（:236）/cluster_from_dict（:263）/report_from_dict（:275）；查询辅助 candidate_sources（:295）/candidate_source_label（:301）/candidate_best_published_at（:306）/candidate_primary_item（:313）。

## 外部连接
被 pipeline.py 整块 import（pipeline.py:13-47）；normalize 的十二个归一化器产出 SourceItem；signals.annotate_stream 回填 SourceItem 的四个信号字段（:92-96 注释明示 local_relevance/freshness/engagement_score/source_quality 是"构造后回填"）；fusion 把多个 SourceItem 合成 Candidate（fusion.py:129-152）；store/store.py 的 persist_report 经 to_dict 序列化整棵 Report。

## 数据流
生命周期四跳：**SourceItem**（采集+归一化后，含 author/container/date_confidence/engagement dict/relevance_hint/why_relevant）→ **Candidate**（fusion 后，带 rrf_score/native_ranks/subquery_labels/source_items 多源归并 + rerank_score/fun_score/cluster_id 预留槽）→ **Cluster**（聚类后，candidate_ids+representative_ids+uncertainty 单源/薄证据标记）→ **Report**（终局，连同 query_plan/items_by_source/errors_by_source/warnings/artifacts 打包）。RetrievalBundle 是 run() 期间的临时蓄水池，不进 Report 主体但 artifacts（grounding 溯源+plan_source）会带出去。

## 设计决策
① **信号字段三态设计**（None=未打分）配合"构造后回填"（:92-96），让采集层零负担、打分层可插拔；② **Cluster 构造器强校验**（:139-141，representative_ids 不是 candidate_ids 子集直接 ValueError）把不变式做进类型而非测试；③ **date_confidence 三档**（high/med/low）承认社交源时间戳天然不可信，让 relevance 打分能给"低置信时间"降权而不是装作精确；④ 正反双向序列化（to_dict+from_dict 族）支撑 `--emit json` 与跨进程/落盘往返，Report 是唯一全量可往返的类型。

## 新人提示
加字段先想清楚它属于哪一跳：采集期信息进 SourceItem.metadata（dict 万金油），跨模块信号走显式字段；改 Candidate 字段名要同步 fusion.py:129 构造点、rerank/score_fun 读写点、render 渲染点和 to_dict——tests/test_schema_v3.py 会抓序列化往返断裂。candidate_key（fusion.py:31）以 URL 归一化为主键，动它等于换去重语义。
