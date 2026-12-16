# chatgpt-retrieval-plugin ONBOARDING（图谱导览）

> 图谱基线：246 节点 / 476 边 / 14 层 / 16 步 tour @commit b28ddce5，fingerprints 113 文件，validator 0 issues。
> 本地仓：`/usr-data/data2/repos/agent-repos/openai/chatgpt-retrieval-plugin`，图谱在 `.understand-anything/knowledge-graph.json`。

## 1. 项目定位：ChatGPT 插件时代的官方检索后端参照系

这是 OpenAI 2023 年 3 月随 ChatGPT Plugins 一起开源的**官方 Retrieval Plugin 参考实现**：一个 FastAPI 服务，把「私人文档 → 嵌入 → 向量库 → 语义检索」做成可插拔后端的标准件，ChatGPT 通过插件协议只调用 `POST /query`。它的历史价值在于**定义了 RAG 后端的接口范式**：Document/DocumentChunk/DocumentMetadataFilter 这套词汇、模板方法式 DataStore 抽象、「向量库厂商各自提交 provider」的生态打法（Pinecone/Weaviate/Milvus/Qdrant/Redis/Azure/Supabase/Mongo 都在此仓合流）。今天读它就是读「向量数据库春秋战国」的活化石：README 644 行各厂商接入说明并列，`datastore/providers/` 下 16 个实现是 16 种接入姿态样本。

## 2. 技术栈与运行形态

Python 3.10 + FastAPI 0.92 + pydantic v1（`pyproject.toml` 锁 `pydantic ^1.10.5`，全仓都是 `parse_raw/.dict()` 旧式 API）+ openai 0.27（`openai.Embedding.create` 老 SDK，`services/openai.py:32`）。嵌入默认 `text-embedding-3-large` 降维 256（`services/openai.py:8-9`，`.env.example` 同款默认）。双入口写在 `pyproject.toml` 的 scripts：`start=server.main:start`（生产 8000 口，uvicorn reload=True）与 `dev=local_server.main:start`（本地 3333 口）。交付形态是两阶段 Dockerfile：poetry 导出 requirements → python:3.10 镜像 uvicorn 起 `${PORT:-${WEBSITES_PORT:-8080}}`（Dockerfile 末行 CMD，一个端口表达式兼容 Heroku/Azure/Fly 三平台）。

## 3. 目录速览（对应图谱 14 层）

核心六件：`server/main.py`（生产入口）、`.well-known/`（插件契约，仅 /query）、`models/`（数据词汇表 11+6 模型）、`datastore/`（抽象+工厂+16 后端）、`services/`（六处理服务）、`tests/`（16 provider 对应测试）。外围五族：`local_server/`（3333 口调试变体）、`examples/`（鉴权四变体+memory 示例+四套 compose+五份 notebook）、`scripts/`（json/jsonl/zip 三族入库 CLI）、`docs/`（四平台部署+14 份 setup）、构建四件（pyproject/Dockerfile/Makefile/.env.example）。

## 4. 核心链路：一次 upsert 与一次 query 怎么走

**写入**：`POST /upsert-file`（`server/main.py:47-71`）→ `services/file.py` 按 mimetype 路由六类抽取器（pdf/docx/pptx/csv/txt/md，`services/file.py:49-85`）→ `DataStore.upsert` 模板方法（`datastore/datastore.py:18-42`）先 `asyncio.gather` 按 document_id 并发删旧再插新（重复提交幂等）→ `services/chunks.py` 用 tiktoken cl100k_base 按 200 token 窗口切块、块内最后标点处截断（`services/chunks.py:16-22` 常量、67-78 标点逻辑），chunk_id 形如 `{doc_id}_{i}`（L139）→ 按 128/批嵌入后委托子类 `_upsert`。

**查询**：`POST /query` → `DataStore.query`（`datastore/datastore.py:53-65`）自动把 Query 注水成 QueryWithEmbedding → 子类 `_query` 做各库近邻检索与六维过滤（`models/models.py:45-51`）→ 收敛回 `QueryResult`。

**工厂**：`DATASTORE` 环境变量在 `datastore/factory.py:9-76` 的 15 个 case 间延迟 import 路由（只装一个后端依赖即可跑）；redis/azurecosmosdb 走异步工厂 `init()/create()`（`factory.py:35-44`）。

## 5. Provider 矩阵：三层继承的教科书

16 个实现分三组，展示三种复用深度：

- **SQL 家族（垂直继承）**：`pgvector_datastore.py` 定义 `PGClient` 抽象（五操作，L24 起）+ `PgVectorDataStore` 基座（查询统一委托 `match_page_sections` 存储过程，`pgvector_datastore.py:130`）；`postgres_datastore.py` 换 psycopg2 直连、`supabase_datastore.py` 换 supabase-py REST 链式 builder（service role key 可绕 RLS，`supabase_datastore.py:28-33`）。pgvector **不在 factory 的 case 表里**——它是基座不是可选后端（常见误读，README 的「20 向量库」口径含历史 provider）。
- **Milvus→Zilliz（水平换连接）**：`zilliz_datastore.py` 全文 68 行，只覆写 `_create_connection` 与 `_create_index`（AUTOINDEX+IP 度量，`zilliz_datastore.py:58-63`）就把自建 Milvus（605 行，全仓最大 provider）换成云服务。
- **独立实现**：chroma 嵌入式双模式要清洗元数据 None；redis 类方法 `init()` 先校验 RediSearch/RedisJSON 模块再建 Tag/Text/Numeric/Vector 四类索引（`redis_datastore.py:89`）；weaviate 鉴权只按 WCS 域名二分（`weaviate_datastore.py:137-150`：weaviate.network→API key 缺即报错，否则无鉴权——本 commit **没有** OIDC 分支，测试 `test_build_auth_credentials` 三个用例就是这两分支的三种状态）；azuresearch 把六维过滤翻成 OData 字符串（`azuresearch_datastore.py:225` 起）并支持向量/混合/语义三检索模式。

## 6. 关键设计决策（含可批判处）

1. **最小攻击面**：对外契约只有 `POST /query`（`.well-known/openapi.yaml` paths 节仅此一条），upsert/delete 是运维私有端点；`BEARER_TOKEN` 未设置直接在导入期 assert 崩溃（`server/main.py:23-24`）——fail-fast 而非静默无鉴权。
2. **/sub 子应用**：为产出「只含查询」的独立 OpenAPI schema 挂了 sub_app（`server/main.py:37-44`、106-122）——两份 /query 并存的根因，读代码时别找错。
3. **嵌入模型耦合**：查询与写入都走 OpenAI 嵌入（老 SDK `openai.Embedding.create`），Azure 走 deployment_id 分支（`services/openai.py:28-34`，`.env.example` 注明 Azure 批量须设 1）；tenacity 三次随机退避（L12）。
4. **PII 是闸门不是脱敏**：`screen_text_for_pii` 返回 bool（`services/pii_detection.py:5`、28-31 只回 True/False），调用方检出即整篇跳过（`scripts/process_zip/process_zip.py:56-64`）——仓内**没有**脱敏改写逻辑。
5. **元数据抽取硬编码 gpt-4**：`services/extract_metadata.py:31-35` 模型名写死，deployment_id 参数行被注释——官方示例也留了半成品。
6. **同步嵌入调用阻塞事件循环**：get_embeddings 是同步函数却在 async query 里直调（`datastore.py:59`）——0.27 SDK 无 async 接口的历史局限。

## 7. 测试与部署

测试矩阵 16 个 provider 一一对应，多数需真实实例凭据，用确定性 one-hot 嵌入断言命中与排序；**postgres 与 supabase 用例完全同构**（各 13 用例），是三层继承语义一致性的回归保障；weaviate 测试最全（538 行，鉴权构造三用例 + 专属 docker-compose）。本地起栈首选 `examples/docker/`（qdrant 示例把插件 server 与向量库双服务组网，附演示载荷）；supabase 的 pg_vector 迁移建 documents 表+五索引，正是 postgres/supabase provider 依赖的表结构（seed.sql 空占位）。部署四平台文档中 heroku.md 105 行最详尽（Makefile heroku-push 走 docker buildx）。

## 8. 上手路径与勘误清单

**建议路线**：README → `models/models.py`（11 个模型 66 行，10 分钟读完）→ `server/main.py` → `datastore/datastore.py + factory.py`（抽象与路由全貌）→ 挑一个熟悉的后端 provider 精读（推荐 supabase：95 行看全 REST 链式客户端如何映射五操作）→ `examples/memory` 看插件怎么「记住」对话。

**勘误（源码实证，防后来者踩同坑）**：
- factory.py:77-81 的报错文案只列 9 个后端名，实际 15 路 case——文案滞后，别按报错提示选值。
- README 宣称的向量库数量（20+）与当前代码 16 个 provider 文件/15 路可路由不一致（历史 provider 已删）。
- weaviate「三种鉴权」在本 commit 不成立（仅 WCS→API key / 非 WCS→None 两分支）。
- `screen_text_for_pii` 名字里的 screen 是「筛查」：返回 bool 检出即跳过，不是脱敏。
- `local_server/main.py:47` 给 logo/openapi 的 FileResponse 也统一 `media_type="text/json"`（yaml/png 都按 JSON MIME 发）。
- `.env.example` 要求 Azure 场景 `OPENAI_EMBEDDING_BATCH_SIZE` 设 1（默认 128），配错会 400。
