# 04 rag_system/api_server*.py —— 8001 RAG 引擎与双后端互调

## 角色定位

`rag_system/api_server.py`（756 行）是第二代 RAG 引擎的 HTTP 门面，监听 **8001**（L743 `def start_server(port=8001)`）；`api_server_with_progress.py`（442 行）是它的 SSE 进度增强分身。两者与 backend（8000）构成 localGPT 的双后端宇宙：**8001 管推理，8000 管会话，且互为 HTTP 客户端**。理解这对端口关系是读懂本仓部署与调试的钥匙。

## 内部结构

框架是最朴素的 stdlib：`class AdvancedRagApiHandler(http.server.BaseHTTPRequestHandler)`（L115），手写 `urlparse` 路由：
- do_POST（L126-134）：`/chat` → handle_chat、`/chat/stream` → handle_chat_stream、`/index` → handle_index，其余 404；
- do_GET（L138-142）：`/models` → handle_models，其余 404。

`handle_chat`（L145）把 body 里的 RAG 开关逐个取出透传：`compose_sub_answers`/`query_decompose`/`ai_rerank`/`context_expand`/`verify`，加上后续的 retrieval 参数——HTTP 层就是 Agent.run 参数面板的镜像。索引端点 handle_index（L501）有多条配置覆盖路径，`enable_latechunk` 参数在 L514 读取、L549-553 写入 `retrievers.latechunk.enabled`。

两个辅助函数值得注意：`_get_table_name_for_session`（L71）实现 session→index→vector_table_name 三级解析，任一环失败都回退到 `PIPELINE_CONFIGS["default"]["storage"]["text_table_name"]`（text_pages_v3）——会话隔离是尽力而为，不是硬约束；`send_json_response`（L734）统一带 CORS `Access-Control-Allow-Origin: *`。启动用 `ReusableTCPServer(allow_reuse_address=True)`（L745-746）避免重启时 address in use。

progress 版（api_server_with_progress.py）：`ServerSentEventsHandler`（L29）维护 SSE 连接池（add/remove/broadcast 类方法），`RealtimeProgressTracker` 把索引进度推给连接方；路由多出 GET `/progress`（状态查询）与 `/stream`（SSE 长连接），POST `/index` 换成 `handle_index_with_progress`（L253-270）。

## 外部连接

- **反向依赖 8000**：应答聊天前要拿会话历史，`backend_url = f"http://localhost:8000/sessions/{session_id}"`（L187，L346 同）——8001 没有自己的会话存储，会话真源在 backend 的 SQLite；
- 正向被 8000 依赖：backend/server.py:594 `rag_api_url = "http://localhost:8001/chat"` 委托 RAG 查询，L709/917 委托索引；
- 前端直连：src/lib/api.ts:589 流式聊天硬编码 `http://localhost:8001/chat/stream`。

## 数据流

聊天：POST /chat/stream → handle_chat_stream → （查 8000 拿历史）→ Agent.run(event_callback=…) → 逐事件写 SSE chunk 响应。索引：POST /index → factory.get_indexing_pipeline（正确三参装配）→ IndexingPipeline.run → 进度版经 RealtimeProgressTracker 广播到 /stream 连接。

## 设计决策

1. **零框架**：两个 stdlib http.server 而非 Flask/FastAPI——本地单用户工具的极简主义，代价是 CORS/multipart/SSE 全手搓；
2. **会话表三级回退**（L71-113）把"会话→专属向量表"做成软映射：索引元数据缺失就落到共享默认表，宁可答错表不拒绝服务；
3. **双文件分叉演进**：progress 版不是替换而是并存副本，`__main__` 各自独立——部署跑哪个取决于启动命令/Dockerfile ENTRYPOINT，两份代码已出现功能差（chat/stream 只在老版）；
4. **CORS 全开**（`*`）：本地开发友好，公网部署即隐患。

## 新人提示

调试顺序建议：先 curl `POST :8001/models` 验证引擎活着，再 `POST :8001/index` 建索引，最后走 /chat/stream。**8001 不会独立工作**——会话查询反依赖 8000（L187），两个服务必须同时在位，单独起 rag-api 会在带 session_id 的请求上 requests.get 超时。两个文件改动要双向同步检查（尤其 handle_chat 的参数面板）；SSE 调试用 progress 版的 GET /progress 查状态快照比盯 /stream 直观。
