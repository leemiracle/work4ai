# 03 rag_system/pipelines + indexing —— 双管线与索引七武器

## 角色定位

`pipelines/` 是 rag_system 的双骨干：`indexing_pipeline.py`（358 行）负责"文档进、向量出"的写路径，`retrieval_pipeline.py`（572 行）负责"查询进、答案出"的读路径。`indexing/` 目录七个模块是写路径的武器库——嵌入工厂、LanceDB 存储、迟分块、上下文富化、图抽取、多模态、概览页。图谱中它们横跨 L05/L06 两层，是整个系统技术密度最高的区域。

## 内部结构

**IndexingPipeline** 构造器（L14-130）是典型的条件装配工厂：
- 分块器双路（L29-49）：`chunker_mode == "docling"` 时 try DoclingChunker（token 级、overlap_sentences=1、tokenizer 跟随嵌入模型），异常回退 MarkdownRecursiveChunker（min_chunk_size 取 overlap 与 chunk_size//4 的较小者）——高recall 分块不可用时优雅降级；
- dense 存储链（L60-83）：`retriever_configs.setdefault("dense", {}).setdefault("enabled", True)` 默认开；db 路径三键兼容（db_path/lancedb_path/lancedb_uri，缺则 KeyError L70-73）→ `LanceDBManager(db_path)` → `VectorIndexer(manager)` → `select_embedder` 嵌入（默认回退 BAAI/bge-small-en-v1.5）→ `EmbeddingGenerator(batch_size=50)`；
- 可选件三连：graph 开则 GraphExtractor（L85-89）；contextual_enricher 开则 ContextualEnricher，enrichment 模型四级 fallback（L94-99：前端 enrich_model → enrichment_model_name → ollama enrichment_model → generation_model）；**OverviewBuilder 无条件装配**（L108-116，注释 "always enabled for triage routing"——用 qwen3:0.6b 看每篇文档前 5 个 chunk 生成概览，供 Agent 分诊路由）；
- latechunk 可选（L121-129）：初始化失败自动禁用不炸全局。

`run(file_paths=None, *, documents=None)`（L131）带 back-compat shim：documents 是老调用方的别名（L137-138），backend 的 index builder 靠它续命。

**RetrievalPipeline**（retrieval_pipeline.py:43 起）是九个 `_get_*` 惰性装配器（L66-163：db_manager/text_embedder/dense/bm25/graph/reranker/ai_reranker/sentence_pruner）+ `_get_surrounding_chunks_lancedb` 上下文窗口扩展（L170）+ `_synthesize_final_answer`（L219）+ `run`（L259）。

## 外部连接

- 上游：factory.py:80 三参装配 IndexingPipeline；Agent.__init__（loop.py:24）持有一条持久 RetrievalPipeline；
- `select_embedder`（representations.py）按命名约定分派：模型名含 `/` 或 `http` 开头走 QwenEmbedder(HF 直载)，否则走 OllamaEmbedder——一个函数承担整个嵌入后端选择；
- `embedders.py` 双类：LanceDBManager（L8，get_table/create_table(mode="overwrite")）与 VectorIndexer（L21，index(table, chunks, embeddings) 批量写入）。

## 数据流

索引：run() 逐文件 → DocumentConverter 归一 Markdown → chunker 分块 → （可选）ContextualEnricher 批量补上下文 → EmbeddingGenerator 批量嵌入 → VectorIndexer 写 LanceDB 表；latechunk 开启时（L283-304）额外对全文档编码后按 span 切向量，写 `_lc` 后缀表；OverviewBuilder 产出 overviews.jsonl 供查询侧分诊。

## 设计决策

1. **一切可选件 try/except 降级**：Docling/latechunk 初始化失败都只打 warning 关功能，不让单点依赖炸掉整条索引——本地环境依赖杂多，这是务实取舍；
2. **db 路径三键兼容**（L64-73）暴露配置代际迁移痕迹：lancedb_uri（老）→ lancedb_path → db_path（新），老配置仍能跑；
3. **OverviewBuilder 无条件启用**说明分诊路由是架构一等公民，不是锦上添花；
4. **写读两条管线共享 config 字典**，Agent 的运行时覆盖直接改 RetrievalPipeline.config——灵活但线程安全性靠"单 Agent 单管线"的串行假设。

## 新人提示

**重磅勘误：`late_chunking` 是死键**。main.py:71（default 档）/L133（fast 档）在 `retrieval` 下写 `"late_chunking": {"enabled": True...}`，但两条管线读的键都是 `latechunk`（indexing_pipeline.py:121、retrieval_pipeline.py:289），API 侧 setdefault 的也是 `latechunk`（api_server.py:269/550/611）——配置档声称开启的迟分块实际永远 False，唯一有效开关是 API 的 `enable_latechunk` 请求参数。调试"为什么 latechunk 表没生成"先查这里。另外读 indexing_pipeline 时注意 L51 的键名双轨：`config.get("retrievers") or config.get("retrieval", {})`——两条键路径都认，但键名拼写必须精确是 `latechunk`。
