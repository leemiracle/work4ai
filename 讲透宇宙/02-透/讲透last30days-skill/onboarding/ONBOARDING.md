# last30days-skill 新人上手指南（ONBOARDING）

> 仓：`mvanhorn/last30days-skill` v3.3.2 @12215841 · 图谱 1067n/1751e/13 层/15 步 tour（仓内 .understand-anything/knowledge-graph.json）
> 口径：行号锚全部源码核实（2026-11-18）。

## 1. 项目定位：一句话与边界

**last30days 是一个"30 天舆论雷达" Claude Code skill**：给定任意话题，跨 Reddit/X/YouTube/TikTok/HN/Polymarket/GitHub 等 17 路（`pipeline.py:68-86` 清单）采集最近 30 天的帖子与互动数据，融合去重聚类重排后，把"结构化证据簇"交回宿主 LLM 做最终综合——**引擎管检索排序，宿主管推理成文**，这是全仓最重要的分工线（`SKILL.md:809` Step 0.75 标题即"YOU are the planner"）。

产品形态三层：`skills/last30days/SKILL.md`（1709 行 prompt 本体：工作流+OUTPUT CONTRACT+LAW 1-7）→ `scripts/last30days.py`（1036 行 CLI）→ `scripts/lib/`（约 70 模块引擎）。分发面覆盖 Claude Code 插件（`.claude-plugin/plugin.json`）、ClawHub、Gemini 扩展（`gemini-extension.json`）与 openclaw hooks（`hooks/hooks.json`）。

## 2. 仓库结构：13 层地图

图谱按"门面→封装→CI→skill 本体→主管道→数据源×3→凭据→数据模型→LLM 平面→出口→测试"分 13 层：L01-03 文档/多宿主封装/CI（README、.claude-plugin/、.github/workflows/），L04 skill 本体（SKILL.md、agents/openai.yaml），L05 CLI+编排（last30days.py、lib/pipeline.py、lib/planner.py），L06-08 十七路数据源（Reddit 七路、X 四通道、HN/Polymarket/GitHub 等），L09 凭据与运行时（chrome_cookies.py、env.py、http.py），L10/L11 数据模型与 LLM 平面（schema.py、fusion.py、rerank.py、cluster.py），L12/L13 出口投递与测试（render.py、store.py）。

测试密度是显著特征：216 个源文件里 107 个是测试/fixtures，每个 fetcher 与数据平面模块都有 `tests/test_*.py`，fixtures/ 存真实 API 响应样本（如 `fixtures/reddit_thread_sample.json`）支撑离线可复现。

## 3. 主链路数据流：从 CLI 到 Report

入口 `last30days.py:556 main()` → `build_parser()`（:238）定义 `--emit compact|json|context|md|html`（:241）、`--search/--quick/--deep`（:242-244）、`--plan`（:258 跳过内部 planner）、`--auto-resolve`（:272）等约 30 个旗标 → 调 `pipeline.run()`（`pipeline.py:175`）。

`run()` 内部顺序：深度档位 `DEPTH_SETTINGS`（:51-55：quick 6/15/12、default 12/40/40、deep 20/60/60）→ `available_sources()`（:100）按凭据筛源（Reddit 无 key 恒可用 :103；YouTube 靠 yt-dlp/yt-sc :108）→ 规划（外部 `--plan` 过 `_sanitize_plan` :218；否则 `planner.plan_query` :223）→ ThreadPoolExecutor 并行扇出（:335，`max_workers = max(4, min(16, stream_count))` :334）→ 每流 `_normalize_score_dedupe` 截 `per_stream_limit`（:411）→ Phase 2 实体补充搜索（:417）→ Phase 2b 瘦源简化重试（:436）→ `weighted_rrf` 融合（:459）→ `rerank.rerank_candidates` 重排（:460）→ `rerank.score_fun`（:468）→ Phase 3 GitHub 星标富化（:477）→ `cluster_candidates` 聚类（:483）→ 组装 `schema.Report`（:486）。

两个亮点：**429 共享熔断**——某源吃到 429 后写入 `rate_limited_sources`（:322），同源 pending futures 直接跳过防雪崩；**瞬时错误单次重试**——5xx 类 sleep(3) 后重试一次（:385-405）。

## 4. 规划器与预解析：LLM 优先+确定性兜底

`planner.py:82 plan_query` 是"优雅降级"教科书：比较类强制确定性计划（`_should_force_deterministic_plan` :602）；其余先试 LLM `generate_json`（:112），失败落 `_fallback_plan`（:378）并 stderr 报因（:118-125）。**LAW 7 警告**（:126-148）最有性格：既无 `--plan` 又无内部 provider 时，planner 对宿主 LLM 喊话"你就是 planner，自己生成计划传进来"——prompt 工程做进了引擎日志。

`resolve.py` 实现 SKILL.md Steps 0.5/0.55 引擎侧：预解析 subreddit（:83）、X handle（:98）、GitHub 用户（:121）与仓库（:142），`canonicalize_github_repos`（:219）做"集成仓→正主仓"规范化。`competitors.py` 镜像该模式做竞品实体发现，`fanout.py` 用 ThreadPoolExecutor 对主题+竞品并行扇出各自 Report。

## 5. 数据源与凭据：17 路通道的降级哲学

Reddit 七路互补（L06 层）：官方 API `reddit.py`、无 key 公共 JSON `reddit_public.py`、RSS `reddit_rss.py`、old.reddit listing `reddit_listing.py`、shreddit HTML `reddit_shreddit.py`、keyless 与线程富化 `reddit_enrich.py`——**没 API key 也能跑通是明确设计目标**。X 四通道（`bird_x`/`xai_x`/`xurl_x`/`xquik`），`MAX_SOURCE_FETCHES = {"x": 2}`（`pipeline.py:66`）设每源上限。

凭据面明星 `chrome_cookies.py`：Keychain 取 Chrome Safe Storage 口令（:36）→ PBKDF2 派生 AES key（:74）→ AES-GCM 解密 v10 cookie（:85），入口 `extract_chrome_cookies_macos`（:277）——免 API key 复用本机浏览器会话。`safari_cookies.py`/`cookie_extract.py`（分派）/`env.py`（30+ 环境变量）/`setup_wizard.py` 补全凭据面。

## 6. 数据模型与融合排序：schema→fusion→rerank→cluster

`schema.py` 定义 v3 数据类全家：`SourceItem`（:72，信号字段 :92-96 由 `signals.annotate_stream` 构造后回填）→ `Candidate`（:98，含 rerank_score/fun_score/cluster_id）→ `Cluster`（:126，构造器强校验 representative_ids ⊆ candidate_ids :139-141）→ `Report`（:143）→ `RetrievalBundle`（:161）；序列化入口 `to_dict`（:175）。

`fusion.py` 是加权 RRF（Cormack 2009，`RRF_K = 60` :10）：`weighted_rrf`（:110）按 `weight/(RRF_K+rank)` 累加（:127），weight=子查询权重×源权重（:124）；URL 归一化去重（`_normalize_url` :17 剥 www/old/m 与 utm 参数）、单作者上限 3（:40）、每源最少保留（`_diversify_pool` :74，阈值 0.25 :38）。之后 `rerank.py:78` LLM 打分+降权低置信，haystack 实体校验防编造（:266-267）；`cluster.py:91` Jaccard 实体重叠+leader 贪心聚类+MMR 选代表。

## 7. 输出契约与持久化：LAW 体系和 SQLite 累积

`render.py`（1779 行）执行 SKILL.md 的 OUTPUT CONTRACT：首行徽章强制（`_render_badge` :48）、`END-OF-CANONICAL-OUTPUT` 边界（`_render_canonical_boundary` :352）、降级运行横幅（`_render_degraded_run_warning` :455，读 `bundle.artifacts["plan_source"]`，是 LAW 7 的渲染侧兜底）。三口径渲染：`render_compact`（:95）/`render_full`（:788）/`render_context`（:932）+ 多实体对比脚手架（`render_comparison_multi` :574）。

`store.py`（991 行）是 SQLite 累积库：WAL 并发（`_connect` :188/:193）+ FTS5 全文检索（porter+unicode61 :95）；六张表 topics/research_runs/findings/finding_sightings/settings/schema_version（:42-164）；`compute_topic_delta`（:555）算运行间增量，`get_daily_cost`（:717）记 token 成本。其上 `watchlist.py`（订阅+webhook 投递）与 `briefing.py`（晨报）。

## 8. 新人上手路径与坑

**推荐阅读序**（=图谱 tour 15 步主干）：`README.md` → `SKILL.md:107`（OUTPUT CONTRACT）→ `last30days.py:556` → `pipeline.py:175` → `planner.py:82` → 任一 fetcher（建议 `reddit_public.py` 最短）→ `schema.py` → `fusion.py` → `render.py:95` → `store.py`。

**跑起来**：`uv run pytest`（CI 全量 `.github/workflows/validate.yml`）；`--diagnose`（:247）环境体检；`--mock`（:246，走 `_mock_stream_results` pipeline.py:1051）离线全链。

**四个坑**：① 别改 SKILL.md 的 LAW 位置——v3.0.6/3.0.7 合规失败都因 LAW 埋太深出上下文（`SKILL.md:1353` 明言已上移）；② `--plan` 计划仍过 `_sanitize_plan`（pipeline.py:218），schema 错会静默落 fallback；③ X 源 per-source cap=2（pipeline.py:66）；④ store 以 URL 去重，改 `candidate_key`（fusion.py:31）影响历史对账。
