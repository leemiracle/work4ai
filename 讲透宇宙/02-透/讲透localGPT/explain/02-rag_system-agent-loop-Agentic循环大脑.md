# 02 rag_system/agent/loop.py —— Agentic RAG 循环大脑

## 角色定位

`rag_system/agent/loop.py`（680 行）的 `Agent` 类（L13）是查询侧的**总指挥**：决定一个问题该走检索、闲聊还是图查询，管理语义缓存与会话历史，把检索管线、分解器、验证器装配成一台"每请求可重配"的机器。它让 localGPT 从"朴素 RAG"升级为"Agentic RAG"——区别不在模型而在编排：分诊（triage）+ 运行时覆盖（runtime override）+ 引用验证三件套。同目录 `verifier.py`（96 行）是它的质量闸门。

## 内部结构

`__init__`（L17-53）一次性装配全family：
- L24 `RetrievalPipeline(pipeline_configs, llm_client, ollama_config)`——注释明言"single, persistent retrieval pipeline"，一个 Agent 终身一条检索管线；
- L27 `Verifier(llm_client, gen_model)` + L28 `QueryDecomposer`；
- L31-34 语义缓存 `TTLCache(maxsize=100, ttl=300)`，阈值 `semantic_cache_threshold` 默认 0.98；
- L39 会话历史 `LRUCache(maxsize=100)`（内存态，重启即失）；
- L41-46 GraphRAG **条件装配**：配置开 `graph_strategy.enabled` 才挂 GraphQueryTranslator+GraphRetriever，否则打印 "GraphRAG disabled"——图谱能力是可选件；
- L49-53 从 `index_store/overviews/overviews.jsonl` 加载文档概览供快速路由。

主流程 `run`（L251，签名 17+ 参数）→ `_run_async`（L260）：先分诊（L282 `query_type = await self._triage_query_async(...)`），再 `_format_query_with_history` 拼上下文（L152），随后 L288-320 把请求级参数直接写进 `retrieval_pipeline.config`——`ai_rerank`/`retrieval_k`/`context_window_size`/`reranker_top_k`/`search_type`/`dense_weight` 全部运行时热改，ColBERT 兜底模型名在 L297-299。

## 外部连接

- 分诊链：`_triage_query_async`（L171）优先走 `_route_via_overviews`（L639）的概览路由，None 则 LLM fallback（L191，输出 JSON 判 rag_query/normal），解析失败默认 `rag_query`（L218）——**永不死机，最坏也是检索**；
- 验证链：`Verifier.verify_async`（verifier.py:24）用 few-shot fact-checker 提示词判 SUPPORTED/NOT_SUPPORTED，产出 `VerificationResult(is_grounded, reasoning, verdict, confidence_score)`（verifier.py:9-14）；verifier.py:21 注释钉版：同步 verify() 已删除，全仓统一 async；
- 上游消费方：`api_server.handle_chat`（api_server.py:144-160）把 HTTP body 里的开关逐个透传给 run；`backend/server.py` 经 8001 间接消费。

## 数据流

查询进入 `run` → 查语义缓存（`_find_in_semantic_cache` L125，cosine ≥0.98 即命中直接回缓存答案）→ 未命中走分诊 → 按类型分流（graph_query 走 L221 `_run_graph_query`；rag_query 走分解→检索→合成）→ 生成后 Verifier 核验 → `_cache_result`（L237）按 cache_scope（global/session）写缓存 → 流式模式下经 `event_callback` 逐事件推给 SSE。

## 设计决策

1. **分诊三级降级**（概览路由→LLM 判定→默认 rag_query）是可用性优先的取舍：路由组件挂了系统照常回答；
2. **参数面板化**：不做多 Agent 类，而是单 Agent + 17 个可覆盖参数，前端 ChatSettingsModal 直连——工程上极简，代价是 run 签名膨胀；
3. **缓存双作用域**（L36）global 跨会话复用答案、session 隔离防串台，语义阈值 0.98 收得很紧，宁可少命中不可错答；
4. **历史放内存 LRU**：换进程丢历史，会话历史真源在 backend 的 SQLite（`backend/database.py`），Agent 内的 history 只服务单次追问的上下文拼接。

## 新人提示

读这个文件先抓三条线：分诊（L171-218）、运行时覆盖（L288-320）、缓存（L125/232-249）。调试时分诊决策有现成日志（L283 `🎯 ROUTING DEBUG: Final triage decision`），grep 这个 emoji 就能看到每次请求走了哪条路。注意 `max_retries=1` 默认值（L251 签名尾部）——失败重试只有一次，别指望它自愈网络抖动；流式事件回调 `event_callback` 是 SSE 进度版 API（api_server_with_progress.py）的钩子，改事件结构两边要同步。
