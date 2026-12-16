# 01 · lib/pipeline.py — v3 编排主管道

## 角色定位
1138 行的引擎心脏：把"一个话题+一份配置"变成一份 `schema.Report`。它是唯一直接 import 全部 30+ 数据源与数据平面模块的地方（:13-47 的巨型 import 块就是依赖清单），上游是 `last30days.py` CLI 与 `fanout.py` 竞品扇出，下游消费它的只有渲染器（render.py）与 store 持久化。读通此文件=掌握全仓骨架。

## 内部结构
顶层常量三组：`DEPTH_SETTINGS`（:51-55）定义 quick/default/deep 三档（per_stream_limit/pool_limit/rerank_limit = 6/15/12、12/40/40、20/60/60）；`SEARCH_ALIAS`（:57-64）把 hn/bsky/web 等别名归一到内名；`MAX_SOURCE_FETCHES = {"x": 2}`（:66）给 X 源设抓取上限。函数面：`available_sources`（:100）按凭据实况筛源，`diagnose`（:141）环境诊断，`run`（:175-489）主编排 315 行，其余 `_retrieve_stream`（:844）单流抓取、`_run_supplemental_searches`（:595）实体补充、`_retry_thin_sources`（:743）瘦源重试、`_normalize_score_dedupe`（:502）流内三连、`_finalize_items_by_source`（:524）出口整理、`_warnings`（:555）质量告警。

## 外部连接
被 last30days.py:556 main() 直接调用；调用 planner.plan_query（:222）、providers.resolve_runtime/mock_runtime（:200/:204）、fusion.weighted_rrf（:459）、rerank.rerank_candidates/score_fun（:460/:468）、cluster.cluster_candidates（:483）；对 github 模块有三处特殊耦合：project/person 模式预跑（:284-313）+ Phase 3 星标富化（:477）+ 重试跳过集（:435）。

## 数据流
`run()` 主线：mock 分支走 `MOCK_AVAILABLE_SOURCES`（:68-86）；真跑先 `normalize_requested_sources`+`dates.get_date_range(lookback_days=30)`（:196-197）→ 规划（外部 `--plan` 过 `_sanitize_plan` :218，否则 planner :223）→ grounding 安全网（:243-248，planner 漏配也强补）→ GitHub 专属模式预跑 → ThreadPoolExecutor 扇出（:335，`max(4,min(16,stream_count))` :334）→ as_completed 收流：429 入 `rate_limited_sources` 共享熔断（:322/:378-382），5xx 瞬时错 sleep(3) 重试一次（:385-405）→ 每流归一化打分去重后截 `per_stream_limit`（:411）→ Phase 2/2b 补充与重试 → 有产出的源清除错误标记（:454-456）→ RRF 融合 → 重排 → 聚类 → Report（:486）。

## 设计决策
① **429 共享熔断**优于每流独立重试：线程安全 set+lock（:322）让同源 pending 任务零成本跳过；② **错误清零规则**（:454-456）"部分成功≠失败"——一个源在子查询 A 429 但 B 成功，不出现在 errors_by_source，渲染横幅因此更诚实；③ **Planner trace 永远开**（:253-271）写 stderr 不污染 stdout，注释点名 2026-04-19 Hermes 事故——检索广度失败必须默认可见；④ `plan_source` 塞进 `bundle.artifacts`（:275）供渲染层发 DEGRADED 横幅，是 LAW 7 的引擎侧埋点。

## 新人提示
调试顺序：先 `--diagnose`（:141）看源可用性，再读 stderr 的 [Planner] 行（:255）确认计划来源（llm/deterministic/external），最后看 errors_by_source。"为什么某源没数据"三查：available_sources 凭据门（:100）、MAX_SOURCE_FETCHES 上限（:66）、429 熔断（:378）。改 DEPTH_SETTINGS 数值会同时影响所有源的成本曲线，动之前跑 tests/test_pipeline_v3.py。
