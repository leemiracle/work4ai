# 05 backend/server.py —— 8000 会话服务与第一代路由

## 角色定位

`backend/`（server.py 1141 行 + database.py 691 行）是 localGPT 的**第一代服务**，如今退居会话中枢：监听 **8000**（server.py:1084 `PORT = 8000`），包揽会话 CRUD、消息历史、文件上传、索引元数据管理，并决定每个请求"直接 LLM 还是走 RAG"。目录里另有 ollama_client.py（自用 Ollama 封装）、simple_pdf_processor.py（轻量 PDF 链路）、chat_data.db（SQLite 会话库本体）。它是前端 `API_BASE_URL`（api.ts:1）的默认指向。

## 内部结构

`ChatHandler(http.server.BaseHTTPRequestHandler)`（L36）手写路由三分发：do_GET（L49：/health、/sessions、/sessions/cleanup、/models、/indexes）、do_POST（L84：/chat、/sessions、/indexes 及其子路径）、do_DELETE（L121）。三十多个 handle_* 方法中最有味道的是**聊天路由决策链**：`handle_session_chat`（L272）→ `_should_use_rag`（L342）→ `_load_document_overviews`（L368）+ `_route_using_overviews`（L440）用文档概览判断问题是否需要检索，`_simple_pattern_routing`（L506）做正则兜底 → 分流到 `_handle_direct_llm_query`（L554，本地直答）或 `_handle_rag_query`（L582，POST 到 8001）。

`ChatDatabase`（database.py:7）是 27 个方法的平铺式 DAO：sessions 族（create/get/update/delete/cleanup L108-243）、messages 族（add/get/history L157-218）、documents 族（L302-327）、indexes 族（create/list/link/delete/metadata L328-443）——索引元数据（vector_table_name 等）也住在这张 SQLite 里，这正是 8001 `_get_table_name_for_session` 反查的数据源。`generate_session_title`（L639）用首条消息前 50 字符截断起标题。

## 外部连接

- **对 8001 的委托**：`_handle_rag_query` 设 `rag_api_url = "http://localhost:8001/chat"`（server.py:594），索引文档与建索引同样转发（L709/L917）；
- **对 8000 的被依赖**：api_server.py:187/346 反查 `/sessions/{id}` 拿历史；
- 导入姿势是**裸相对导入**（L25 `from ollama_client import OllamaClient`、L26 `from database import db`）——backend 必须以自身目录为工作目录启动，`python backend/server.py` 从根目录跑会 ImportError；
- L17 `from rag_system.main import PIPELINE_CONFIGS`：第一代服务反过来引用第二代配置。

## 数据流

前端 POST `/sessions/{id}/messages` → handle_session_chat → 路由决策（概览/正则）→ 直答分支：本地 OllamaClient 生成；RAG 分支：组装 payload POST 8001/chat，回包连同来源/引用落 add_message（metadata 存检索证据）。上传：POST /sessions/{id}/upload → cgi.FieldStorage 解析 multipart（L660/844）→ 存 uploads/ → add_document_to_session 登记；PDF 走 handle_pdf_upload（L733）→ simple_pdf_processor。

## 设计决策

1. **两代路由并存**：backend 自己的 overview+pattern 路由（L342-553）与 rag_system Agent 的 triage（loop.py:171）是同一问题的两套实现——演进期共存，读码时注意别把两套 debug 日志混为一谈；
2. **会话与索引元数据同库**：SQLite 一张库管两类状态，8001 的会话表映射依赖它，跨服务数据契约藏在这里；
3. **标题生成零成本化**：不调 LLM 起标题，直接截断首条消息（L639）——务实省 token。

## 新人提示

三个坑先记：① **L4 `import cgi` 在 Python 3.13 已移除**（3.11 起弃用），新环境直接 ImportError——部署请锁 ≤3.12 或打补丁换 multipart 手搓/第三方库；② 裸导入意味着启动方式固定，参考 `run_system.py` 的 ServiceManager 或 docker-compose 的 workdir 设置；③ 改动 handle_* 路由时 do_GET/do_POST 的字符串匹配（L49-92）与前端 api.ts 的方法路径是三点对齐契约，漏一边就是 404。调试先 GET /health（L53）确认活性和模型连通，再查 chat_data.db 的 messages 表看路由决策是否落对分支。
