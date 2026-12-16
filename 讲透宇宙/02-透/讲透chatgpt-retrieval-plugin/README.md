# 讲透 chatgpt-retrieval-plugin

> openai/chatgpt-retrieval-plugin —— ChatGPT 插件时代的官方检索后端参照系（FastAPI + 20 向量库 provider 生态 + tiktoken 切块 + OpenAI 嵌入）。
> 本地仓：/usr-data/data2/repos/agent-repos/openai/chatgpt-retrieval-plugin（commit b28ddce5，2026-11-13）

## 状态（2026-11-13 ✅ understand 全链完成）

| 步骤 | 状态 | 产物 |
|---|---|---|
| understand 中文图谱 | ✅ | 仓内 `.understand-anything/knowledge-graph.json`（**246 节点/476 边/14 层/16 步 tour**，validator 0 issues，fingerprints 113 基线@b28ddce5） |
| onboarding | ✅ | [onboarding/ONBOARDING.md](onboarding/ONBOARDING.md)（4983 字 8 节，行号锚 30+；副本在仓内 .understand-anything/ONBOARDING.md） |
| explain 系列 | ✅ | [explain/](explain) 6 篇（2035-2815 字/篇，六节结构，35 个行号锚界内全过+内容抽验 5/5 命中） |

## explain 索引（6 篇，按数据流主线排序）

| # | 篇 | 对象 |
|---|---|---|
| 01 | [01-server-main.md](explain/01-server-main.md) | server/main.py：鉴权骨架、双 /query 与 /sub 子应用、startup 注入 |
| 02 | [02-datastore-core.md](explain/02-datastore-core.md) | DataStore 模板方法（幂等删旧+嵌入注水）与 15 路 match/case 工厂 |
| 03 | [03-providers-sql.md](explain/03-providers-sql.md) | SQL/pgvector 家族：PGClient 五操作、match_page_sections 下推、两种客户端哲学 |
| 04 | [04-services-pipeline.md](explain/04-services-pipeline.md) | services 六件套：token 级切块、嵌入批处理、文件抽取、PII 闸门 |
| 05 | [05-plugin-contract.md](explain/05-plugin-contract.md) | 插件契约面：.well-known 仅 /query、鉴权四变体、memory 记忆示例 |
| 06 | [06-models-scripts-deploy.md](explain/06-models-scripts-deploy.md) | 词汇表 11 模型、scripts 三族入库通道、docker/SQL 迁移部署基座 |

## 本轮沉淀的勘误（对直觉/批产物的修正，均源码实证）

- **factory 报错文案滞后**：`factory.py:77-81` 只列 9 个后端名，实际 15 路 case 可路由；pgvector 不在 case 表里——它是 postgres/supabase 的基座，不是可选后端。
- **README「20 向量库」口径与代码不符**：当前仅 16 个 provider 文件/15 路可路由（历史 provider 已删）。
- **weaviate「三种鉴权」不成立**：本 commit `_build_auth_credentials`（`weaviate_datastore.py:137-150`）只按 WCS 域名二分——weaviate.network→API key（缺 key 报错）、其余→无鉴权；测试三个用例正是这两分支的三种状态，无 OIDC 分支。
- **PII 是闸门不是脱敏**：`screen_text_for_pii` 返回 bool（`pii_detection.py:5`、28-31），调用方检出即整篇跳过（`process_zip.py:56-64`）；仓内无任何脱敏改写代码。
- **元数据抽取硬编码 gpt-4**：`extract_metadata.py:31-35` 模型名写死、deployment_id 行被注释——官方示例的半成品处。
- **同步嵌入阻塞事件循环**：`get_embeddings` 同步函数在 async `DataStore.query` 里直调（`datastore.py:59`），openai 0.27 无 async 接口的历史局限。
- **迁移主动开 RLS**：supabase pg_vector 迁移 `alter table documents enable row level security`——anon key 会被挡，service role key 全权（`supabase_datastore.py:13-14` 注释明示可绕）。
- local_server 的 FileResponse 对 yaml/png 也统一 `media_type="text/json"`（`local_server/main.py:44-60`），能用但不严谨。
- `seed.sql` 是空占位；`.env.example` 要求 Azure 场景 `OPENAI_EMBEDDING_BATCH_SIZE=1`（默认 128），配错 400。
