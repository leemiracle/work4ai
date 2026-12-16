# 03 · lib/planner.py — LLM 优先查询规划器与确定性护栏

## 角色定位
738 行的"检索策略大脑"：把自然语言话题翻译成 `QueryPlan`（子查询×权重×源权重×意图×新鲜度模式）。它决定检索广度与配比，是全链质量的第一个杠杆——planner 偷懒，后面 rerank 再强也救不回没抓到的证据。上游 pipeline.run(:222) 与宿主（--plan 外部计划），下游每个 fetcher 的 search_query/ranking_query。

## 内部结构
公开入口只有一个 `plan_query`（:82）；计划卫生层 `_sanitize_plan`（:201）+ `_normalize_subqueries`（:291）+ `_normalize_weights`（:305）+ `_trim_subqueries_for_depth`（:313）；确定性计划工厂 `_fallback_plan`（:378）；意图推断 `_infer_intent`（:462，比较/风险/how-to 等分类）及其派生 `_default_freshness`（:496）/`_default_cluster_mode`（:504）/`_default_source_weights`（:517）；查询改写 `_keyword_query`（:538）/`_ranking_query`（:563）；比较类专项 `_comparison_entities`（:577）/`_should_force_deterministic_plan`（:602）/`_intent_modifier_subqueries`（:627）；深度预算 `_max_subqueries`（:667）。

## 外部连接
调 providers.ReasoningClient.generate_json（:112）要模型输出 JSON 计划；读 schema.QueryPlan/SubQuery 类型；被 pipeline 以 `plan.notes` 里的 "fallback"/"deterministic" 字样推断 plan_source（pipeline.py:236-240）；`internal_subrun` 参数（:95）由竞品扇出子运行传入，用来关掉 LAW 7 噪音。

## 数据流
plan_query 分流（:82-148）：比较类强制确定性（:103-110 `_should_force_deterministic_plan` 命中→`_fallback_plan` note="deterministic-comparison-plan"）→ 其余组 prompt（`_build_prompt` :148，可拼 resolve 的 context）→ LLM 生成→`_sanitize_plan` 校验（子查询非空才采纳 :113-116）→ 任何 ValueError/KeyError/JSONDecodeError/OSError/HTTPError 落 fallback 并 stderr 报因（:118-125）→ 无 provider 时对宿主喊话 LAW 7（:126-148）后落 fallback。

## 设计决策
① **比较类走确定性**是质量兜底：LLM 对 "X vs Y" 类话题的子查询拆分不稳定，`_comparison_entities` 抽实体反而更准；② **LAW 7 stderr 喊话**（:126-148）是本仓最有性格的设计——引擎发现"宿主明明是 LLM 却不交计划"时，直接在日志里教育宿主"YOU ARE the planner"，注释点名 2026-04-19 Hermes Agent Use Cases 事故；③ **intent 驱动默认值**（freshness/cluster_mode/source_weights 全由 `_infer_intent` 派生）让 fallback 计划也有话题敏感性；④ 深度裁剪独立成函数（:313）便于 quick 档砍预算不砍语义。

## 新人提示
`_sanitize_plan`（:201）是外部与 LLM 计划的共用卫生层：校验子查询结构、归一权重（`_normalize_weights` :305）、按深度裁剪（`_trim_subqueries_for_depth` :313）；`--plan` 传入的计划同样过这里（pipeline.py:218），坏 schema 不会炸引擎只会静默降级。意图体系是 fallback 质量的根基：`_infer_intent`（:462）分比较/风险/how-to 等，派生 freshness（:496）/cluster_mode（:504）/源权重（:517）三默认。
调计划质量先看 stderr `[Planner] Plan:` 行（pipeline.py:255）确认 plan_source 与子查询数；改 `_max_subqueries`（:667）或 intent 表会影响所有话题的检索预算，跑 test_planner_v3.py + test_planner_quiet_mode.py。给宿主写新旗标时记得 `--plan` 通道（pipeline.py:218）与 `_sanitize_plan` 是同一 schema——外部计划也会被同一套卫生检查拦截，别绕过。
