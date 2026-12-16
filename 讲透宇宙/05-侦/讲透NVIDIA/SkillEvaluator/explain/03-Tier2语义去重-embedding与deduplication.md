# 03 · Tier 2 语义去重：embedding 5 件 + deduplication 8 件

> 对象：`src/skillevaluator/embedding/`（5 文件）与 `src/skillevaluator/deduplication/`（8 文件）。行号锚 2026-11 快照核实。

## 角色定位

Tier 2 回答一个 Tier 1 无法回答的问题：**技能内部（以及技能之间）有没有语义重复的内容**。agent 技能的上下文窗口是稀缺资源——SKILL.md 与 references/ 里的重复段落会稀释注意力、抬高 token 成本。本层用"嵌入向量粗筛 + LLM 精判"两级流水线：向量聚类找出疑似重复簇（便宜、高召回），LLM 只对簇做裁决（贵、高精度）。两个子包分工：embedding/ 负责"文本→向量"与跨技能目录管理；deduplication/ 负责"文件→块→簇→裁决"的编排。

## 内部结构（带行号）

**embedding/client.py**（410 行）：`EmbeddingClient`（`src/skillevaluator/embedding/client.py:97`）是 OpenAI 兼容客户端——`embed`（:163）批量请求、`embed_single`（:243）单条、`embed_chunked`（:247）超限文本自动切块。切块策略两级：`_split_by_headings`（:352）按 markdown 标题边界优先，`_fixed_size_chunks`（:374）定长+重叠回退；多块向量 `_average_pool`（:387）平均池化回单向量。质量护栏：`validate_embedding_vector`（:42）维度一致性与上限校验（首个向量定基准维度，后续不符即 SimilarityConfigError）、`normalize_embedding_vector`（:58）归一化、`unit_vector_similarity`（:81）余弦。

**embedding/registry.py**（1120 行）：`EmbeddingRegistry`（`src/skillevaluator/embedding/registry.py:171`）管 inter-skill 对比——`build_from_directory`（:201）扫目录建索引、`find_duplicates`（:279）阈值筛重复对、`query`/`query_entry`（:316/:349）新技能对目录查询、`save_catalog`/`load_catalog`（:384/:431）持久化（`_fingerprint`:532 内容指纹 + `_client_provider`:536/_client_endpoint_fingerprint:544 provider+endpoint 指纹，换模型/端点加载旧 catalog 直接拒绝）。`classify`（:115）把相似度分数映射到（label, Severity）二元组；`SimilarityMatch.from_score`（:146）构造匹配记录。

**embedding 其余**：`extractor.py` 的 `ContentEntry`（:48）统一 skill/rule/workflow 三类内容为带 source 的条目（`extract_from_skill`:105/`extract_from_rule`:128/`extract_from_workflow`:154/`discover_and_extract`:183），`_ExtractionBudget`（:72）字节预算防超限读取；`limits.py` 的 `validate_max_entries`（:9）与 `validate_max_scalar_comparisons`（:14）把规模上限（SIMILARITY_MAX_ENTRIES 等，源自 constants.py）变成显式错误。

**deduplication 编排**：`intra_skill_validator.py:88` `IntraSkillValidator`（继承 ValidatorBase）的 `validate`（:111）六步流水线——①`collect_files` 收集（`utils/skill_collector.py` 643 行：跳过 evals/results 工件、拒绝 symlink）；②`chunk_file` 分块（`utils/chunker.py:51`，语言分治：`chunk_markdown`:66 段落+标题感知、`chunk_python`:170 **AST 抽 docstring 与函数/类签名**（:174 docstring）、`chunk_shell`:224），块数超 CONTENT_DEDUP_MAX_CHUNKS 即刻 CRITICAL 终止；③批量嵌入（CONTENT_DEDUP_EMBEDDING_BATCH_SIZE 分批，随后**标量工作量预算**：C(n,2)×维度 超 CONTENT_DEDUP_MAX_SCALAR_COMPARISONS 也终止）；④`build_clusters` 聚类（`intra_skill/semantic_clustering.py:64`，`UnionFind`:34 单连通并查集，默认阈值 0.80，簇数超 CONTENT_DEDUP_MAX_LLM_CLUSTERS 终止）；⑤每簇并发 LLM 分析（`intra_skill_validator.py:283` 起 `analyze_one` 线程池；`intra_skill/llm_analyzer.py:74` `analyze_cluster` 出 verdict+confidence，:96 `verdict_to_severity` 映射五级）；⑥汇成报告。过滤琐碎：`_is_comment_or_config_line`（:46）、`_chunk_is_short_config`（:56）、`_is_trivial_intra_file_duplicate`（:76）。

## 外部连接

- **上游**：CLI 三入口 `similarity-check`（`src/skillevaluator/cli.py:2515`）、`context-optimization-check`（:2586）、`dedup-scan`（:2616）与 `tier2 PATH` 工作流（:2751）。
- **tier2/commands.py**：三入口全经 `_guarded_result`（`src/skillevaluator/tier2/commands.py:20`）包装——意外异常降级为 mark_scan_incomplete 而非崩溃，SDK 异常体（可能含响应数据/凭据）不进日志；`run_similarity_check`:43/`run_context_optimization_check`:79/`run_dedup_scan`:97。
- **LLM 层**：LLMClient 与 provider 解析来自 `src/skillevaluator/inference/client.py:343` 与 `provider_config.py`（EMBEDDING_DEFAULT_NVIDIA 等 :88-90）。
- **validators**：IntraSkillValidator 经 `validators/__init__.py:42` 惰性再导出，避免付费依赖污染 Tier 1 导入链。

## 数据流

`skillevaluator tier2 ./skill` 的旅程：CLI 收参→`run_tier2_workflow`（`src/skillevaluator/tier_workflows.py:122`）先本地校验（provider 配置、catalog 指纹——**花钱前**拒绝无效输入）→intra 臂：collect→chunk→embed→cluster→LLM 逐簇裁决→Finding（category=CONTENT_DEDUP）；inter 臂（--catalog 时）：EmbeddingRegistry.load_catalog→query_entry 对比→SimilarityMatch 列表；两臂结果 extend 进同一 ValidationResult，stages 元数据分别记录 intra_skill/catalog_comparison 状态（`src/skillevaluator/tier_workflows.py:162`）。`SimilarityMatch.from_score`（`src/skillevaluator/embedding/registry.py:146`）构造 inter 臂的匹配记录。

## 设计决策

1. **两级漏斗省钱**：向量聚类是 O(n²) 但单价近乎为零；LLM 只看簇（远少于对数）。三道预算闸（chunks/scalar/clusters）在每一步之前封顶，宁可 CRITICAL 终止也不烧钱失控。
2. **"LLM 挂了≠内容重复"**：analyze_one 的异常返回 (cluster, None, diagnostic)——missing evidence 不折算成 finding（`intra_skill_validator.py:277` 注释明言），且结果 mark_scan_incomplete。
3. **标题边界优先的切块**：markdown 标题天然是语义单元边界，比滑窗切块的向量更纯；池化平均保留整体语义。
4. **catalog 指纹锁**：save/load 双端记录 provider+endpoint+模型指纹，防止"跨模型比向量"这种静默无效对比（`registry.py:536`）。
5. **AST 而非正则解析 Python**：chunk_python 用 ast 模块抽 docstring+签名，注释/装饰器噪声不进语义层。

## 新人提示

- 调阈值从默认 0.80（intra）与 0.75（inter）出发；阈值过高漏报、过低把 LLM 预算烧在琐碎簇上。
- 看结果先看 stages：catalog_comparison=skipped 说明没给 --catalog，不是没查。
- ContentChunk 的 text 是裁决单元；想复现某个 finding，用 metadata 里的 chunk 定位回源文件。
- 扩展新文件类型的分块：在 chunker.py 加 chunk_xxx 并在 chunk_file（:51）分派，记得配套 tests/deduplication/ 的围栏用例。
- 别绕过 tier2/commands.py 直接调 IntraSkillValidator——会失去 _guarded_result 的崩溃降级与日志脱敏。
