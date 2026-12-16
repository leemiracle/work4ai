# localGPT 新人导航（ONBOARDING）

> 仓库：PromtEngineer/localGPT（@4d41c7d1）｜图谱：313 节点 / 592 边 / 14 层 / 16 步 tour（validator 0 issues，fingerprints 133 文件基线）
> 本文所有行号锚均从源码逐条核实，可直接 `sed -n 'X,Yp'` 复验。

## 1. 一句话定位

localGPT 是 PromtEngineer（Generative AI / LangChain 课程作者）的**本地文档问答系统**：文档与模型全程不出本机（Ollama 本地推理 + LanceDB 本地向量库 + SQLite 本地会话），用一条** Agentic RAG** 管线（查询分诊 → 分解/HyDE 变换 → 混合检索 → AI 重排 → 引用验证）替代朴素 RAG 的"一把梭"。它不是产品，更像作者课程的工程化实验场——同一系统里并排放着第一代 backend 与第二代 rag_system 两套实现。

## 2. 技术栈与三段式架构

- **rag_system/**（Python）：第二代 Agentic RAG 引擎。stdlib `http.server` 起服务（`rag_system/api_server.py:115` 的 `AdvancedRagApiHandler(BaseHTTPRequestHandler)`），监听 **8001**（`api_server.py:743` `start_server(port=8001)`）。
- **backend/**（Python）：第一代会话服务，同样 stdlib `http.server`（`backend/server.py:2`），监听 **8000**（`server.py:1084` `PORT = 8000`），负责会话 CRUD/历史/文件上传，RAG 查询委托给 8001。
- **src/**（Next.js 15 + TS + Tailwind + shadcn/ui 风格组件）：前端，默认模型 `llama3.2:latest`（`src/lib/api.ts:148`）。
- 部署：docker-compose 四服务（frontend/backend/rag-api/ollama）或 local-ollama 外置模型双栈；模型后端可切 IBM WatsonX（`rag_system/factory.py:15` 按 `LLM_BACKEND` 分流）。

## 3. 目录速览（对应图谱 14 层）

| 区块 | 路径 | 内容 |
|---|---|---|
| 部署层 | `docker-compose*.yml`、`Dockerfile.*`、`start-docker.sh` | 三容器编排 |
| CLI 入口 | `rag_system/main.py`(369 行)、`factory.py`(81 行) | 主配置 + 菜单 + 工厂 |
| 摄取 | `rag_system/ingestion/` | DocumentConverter / DoclingChunker / MarkdownRecursiveChunker |
| 索引 | `rag_system/indexing/` | representations(嵌入工厂)/embedders(LanceDB)/latechunk/contextualizer/graph_extractor/multimodal/overview_builder |
| 检索 | `rag_system/retrieval/`、`rerankers/`、`agent/`、`pipelines/` | 变换器/双检索器/重排剪枝/Agent 循环/两条管线 |
| 双 API | `rag_system/api_server*.py`、`backend/` | 8001 引擎 + 8000 会话 |
| 前端 | `src/lib`、`src/components` | ChatAPI 数据层 + 业务组件 + 24 个 UI 原子件 |
| 运维 | `run_system.py`、`system_health_check.py` 等 | 服务管理 + 八项体检 |

## 4. 核心数据流

**索引流**（POST /index）：
`api_server.py:132` → `handle_index` → `factory.py:80` `IndexingPipeline(config, llm_client, llm_config)`（正确三参）→ `IndexingPipeline.run(file_paths=…)`（`pipelines/indexing_pipeline.py:131`）→ DocumentConverter 归一为 Markdown → DoclingChunker token 级分块（默认 chunk_size 1500/overlap 200，`indexing_pipeline.py:24-25`，前端可覆盖）→ `select_embedder` 嵌入 → `VectorIndexer.index(table, chunks, embeddings)`（`indexing/embedders.py:30`）写 LanceDB。

**查询流**（POST /chat/stream）：
`api_server.py:130` → Agent.run（`agent/loop.py:251`，17+ 个可覆盖开关）→ `_triage_query_async` 分诊（`loop.py:171`：先试概览路由 `loop.py:639`，失败走 LLM fallback，再失败默认 `rag_query`，`loop.py:218`）→ RetrievalPipeline.run（`pipelines/retrieval_pipeline.py:259`）内部按需装配 dense/BM25/graph 三路检索与重排剪枝（`retrieval_pipeline.py:84-163`）→ `_synthesize_final_answer`（L219）→ Verifier 引用核验（`agent/verifier.py:24` few-shot fact-checker，输出 SUPPORTED/NOT_SUPPORTED + confidence）。

## 5. 双后端契约与前端接线

- **8000 ↔ 8001 互为客户端**：backend 收到聊天时调 8001 的 RAG 能力（`backend/server.py:594` `rag_api_url = "http://localhost:8001/chat"`）；反过来 rag_api 应答时要查会话历史，调 8000（`api_server.py:187` `backend_url = f"http://localhost:8000/sessions/{session_id}"`，L346 同）。
- **前端双基址硬编码**：`src/lib/api.ts:1` `API_BASE_URL = 'http://localhost:8000'`（会话 CRUD/上传/模型列表全走它），而**流式聊天**单独硬编码 8001（`api.ts:589` `fetch('http://localhost:8001/chat/stream'`）。换机器部署这两处都得改。
- ChatAPI 是前端唯一后端通道（约 20 个方法，`api.ts:85-441`），检索开关参数逐项透传（`api.ts:580-587`：retrieval_k/search_type/dense_weight/force_rag/provence_prune 等）。

## 6. 关键设计决策

1. **零重量级 web 框架**：两个后端都是 stdlib `http.server` + `urlparse` 手写路由（`api_server.py:126-141`），没有 Flask/FastAPI/Tornado——本地工具的极简取舍，代价是 multipart/流式全手搓（SSE 在 `api_server_with_progress.py:29` 手写 `ServerSentEventsHandler`）。
2. **模型分层**：主力 qwen3:8b、轻量路由 qwen3:0.6b（`main.py:34-35`）；嵌入/重排/视觉用 HF 权重直载（`main.py:48-51`：Qwen3-Embedding-0.6B 1024 维、answerai-colbert-small-v1、Qwen-VL-Chat、bge-reranker-base 兜底）；云端可切 WatsonX 且**轻量模型选了日语 granite-8b-japanese**（`main.py:43`）。
3. **嵌入工厂按命名约定分派**：`select_embedder`（`indexing/representations.py`）对含 `/` 或 `http` 开头的模型名走 QwenEmbedder(HF)，否则按 Ollama tag 走 OllamaEmbedder。
4. **每次请求可重配管线**：Agent.run 的 decompose/ai_rerank/verify/retrieval_k/search_type 等开关逐请求覆盖（`loop.py:251`），前端设置面板直连这些参数——不需要重启换检索策略。
5. **语义缓存**：阈值 0.98（`main.py:108`），命中判断在 `loop.py:125`，支持全局/会话两级作用域。

## 7. 已知缺陷与勘误（源码实证，工程必读）

1. **CLI 索引路径双重断裂**：`main.py:251` `IndexingPipeline(PIPELINE_CONFIGS[config_mode])` 只传 1 参，而构造器要求 3 必选参（`indexing_pipeline.py:14`）→ 必 TypeError；即使修好，`main.py:261` 调的 `process_documents()` 方法**全仓不存在**（正确入口是 `run(file_paths=…)`，`indexing_pipeline.py:131`，`process_documents` 全仓唯一出现就是这处调用）。CLI 的 run_indexing 是死路，索引实际只能走 API/前端链路（factory.py:80 才是正确装配）。
2. **backend 对 Python 版本敏感**：`server.py:4` `import cgi`——cgi 在 Python 3.11 弃用、**3.13 已移除**，新环境直接 ImportError；且 `server.py:25` `from ollama_client import …` 是裸导入，backend 只能以自身目录为工作目录启动。
3. **sidebar.tsx 是模板残留**：`src/components/ui/sidebar.tsx:70-77` 硬编码 5 条 mock 假会话（"React Component Help" 等），L161 直接渲染；真实会话侧栏是 `session-sidebar.tsx`。读代码时别被它误导。
4. **api_server_with_progress.py 与 api_server.py 并存**：前者是 SSE 进度增强版（`/progress`、`/stream` 路由，L253-255），但 docker-compose 跑的是哪个要看 `Dockerfile.rag-api` 的 ENTRYPOINT——两份代码有分叉风险。
5. **前端参数拼写**：`api.ts:587` `provence_prune`（普罗旺斯？疑为 provenance/prune 的拼写事故），后端需按同拼写接参。
6. **`late_chunking` 是死键**：`main.py:71/133` 在 `retrieval` 下写 `late_chunking`，但两条管线读的键都是 `latechunk`（`indexing_pipeline.py:121`、`retrieval_pipeline.py:289`），API 侧 setdefault 的也是 `latechunk`（`api_server.py:269/550`）——配置档声称开启的迟分块实际永远 False，唯一有效开关是 API 的 `enable_latechunk` 参数。
7. **types.ts 是空壳**：`src/lib/types.ts` 全文 6 行仅 1 个 AttachedFile interface；ChatMessage/ChatSession 等类型主体全在 `api.ts:16-77`，按文件名找类型会扑空。

## 8. 新人上手路径

1. `python -m rag_system.main` 走 CLI 菜单熟悉概念，但**索引请走前端或 curl POST /index**（理由见第 7 节第 1 条）。
2. 顺着图谱 tour 16 步走：部署(L02)→CLI(L03)→摄取(L04)→索引(L05)→检索/Agent(L06)→8001(L08)→8000(L09)→前端(L11-13)。
3. 跑 `python system_health_check.py` 八项体检（导入/配置/Agent/嵌入/数据库/样例查询）验证环境。
4. 读 `Documentation/` 12 篇文档对照源码（prompt_inventory.md 的提示词清单尤其值得先看）。
5. 改动检索策略从 `PIPELINE_CONFIGS`（`main.py:58`）入手——四套预设 default/fast/balanced/indexing 是所有管线的唯一配置源。
