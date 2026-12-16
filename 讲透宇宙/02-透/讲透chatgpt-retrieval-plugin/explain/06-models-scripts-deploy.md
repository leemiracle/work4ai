# 06 · 词汇表、入库脚本与部署基座：全链的两侧端点

## 角色定位

本篇串起链路两端：入口端 `models/`（66+34 行的两个小文件是全仓所有模块 import 的公共词汇）与 `scripts/`（把外部数据灌进向量库的三条批量通道），再加部署基座（Dockerfile/docker compose 矩阵/SQL 迁移/四平台文档）。它们单独都不「核心」，但改任何一侧都会波及 16 个 provider——词汇表是编译期契约，脚本是数据来源契约。

## 内部结构

- **models/models.py**（66 行 11 模型）：`Source` 枚举仅 email/file/chat 三值（L6-9）；`DocumentMetadata` 五字段（L12-17）；`DocumentChunkMetadata` 只追加 document_id（L20-21）；`DocumentChunk` 四元组 id/text/metadata/embedding（L24-28）；`DocumentChunkWithScore` 加 score（L31-32）；`Document`（L35-38）与内部态 `DocumentWithChunks`（L41-42）；**`DocumentMetadataFilter` 六维**（L45-51：document_id/source/source_id/author/start_date/end_date）是每个 provider 都要翻译一遍的过滤 DSL；`Query` 默认 `top_k=3`（L54-57）；`QueryWithEmbedding`（L60-61）与 `QueryResult`（L64-66）闭合查询链。
- **models/api.py**（34 行 6 DTO，L11-33）：Upsert/Query/Delete 三对请求响应，纯薄壳。
- **scripts/ 三族**：`process_json.py`（115 行，`main` 在 L109-115 起 argparse，--filepath/--datastore/--custom_metadata/--screen_for_pii/--extract_metadata 五参）、`process_jsonl.py` 逐行版（main L107）、`process_zip.py` 解压路由版（`process_file_dump` L19 起）。共同模式：构造 Document → PII 闸门（检出即跳过并记 skipped_files）→ LLM 元数据抽取 → `datastore.upsert`。
- **SQL 迁移**（examples/providers/supabase/migrations/20230414142107_init_pg_vector.sql）：`create extension vector` → documents 表（id 主键/gen_random_uuid、source/source_id/content/document_id/author/url/created_at、`embedding vector(256)` 注释明示维度可改）→ 五索引（四 btree+created_at 用 brin）→ **`alter table documents enable row level security`** → `match_page_sections` 存储过程（in_embedding/in_match_count 默认 3/四个 `%%` 模糊参数/±infinity 日期界）。
- **部署基座**：两阶段 Dockerfile（poetry export→python:3.10，CMD 一个端口表达式 `${PORT:-${WEBSITES_PORT:-8080}}` 通吃 Heroku/Azure/Fly）；Makefile 仅 heroku-push；examples/docker 四套 compose（qdrant 版 L2-15 用 `build:` 把本插件 server 与 qdrant v1.0.3 组网成 retrieval-app 双服务）。

## 外部连接

models 被 server/services/datastore/scripts/tests 五方 import——pydantic v1 语法（parse_raw/.dict()）贯穿；迁移 SQL 与 pgvector 家族的 `rpc("match_page_sections")` 参数一一对应（`pgvector_datastore.py:106-135`）；RLS 开启把「supabase 用 service role key 绕过 RLS」的选择（`supabase_datastore.py:13-14`）从便利变成必要——anon key 会被 RLS 挡在门外；scripts 复用 services 全套（file 抽取/PII/元数据），与 server 端点走同一条 DataStore.upsert。

## 数据流

词汇链：API DTO ↔ 域模型 ↔ chunk 模型三级同构，字段零转换。脚本链：外部文件 → 抽取/构造 Document →（可选 PII 跳过、元数据增强）→ upsert 幂等入库。迁移链：SQL 建 schema → provider 按表结构读写 → match_page_sections 库内检索。

## 设计决策

1. **过滤 DSL 只六维**：所有后端对齐同一组过滤字段的成本极低，但表达力有限（无数值范围、无任意字段）——后来者普遍在此扩列。
2. **top_k 默认 3 写死在模型层**：客户端可覆写，但「小默认」暗示检索插件面向「取几条证据给模型」而非大规模召回。
3. **迁移即文档**：pgvector 家族没有 ORM/alembic，一张 SQL 迁移就是表结构与检索函数的唯一事实源，索引类型（brin 管时间范围）是给过滤查询的明确提示。
4. **RLS 默认开**：迁移主动 enable row level security，把「anon key 受 RLS、service key 全权」的安全模型立起来。
5. **一个端口表达式三平台**：Dockerfile CMD 不做平台判断，靠环境变量优先级链兜住三家云的端口约定。
6. seed.sql 是空占位——官方示例承认「种子数据读者自备」。

## 新人提示

改过滤字段 = 改 models.py + 16 个 provider + 迁移 SQL + 测试，一次公关；灌数据优先 scripts/process_jsonl（最简单可观测）；起本地全栈用 examples/docker/qdrant（server+库一次起，documents.json 就是现成测试载荷）；换嵌入维度记得三处同步：env、迁移 vector(N)、已建索引重建；RLS 报权限错先想 key 选型再看策略表。
