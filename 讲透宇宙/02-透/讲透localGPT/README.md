# 讲透 localGPT

> PromtEngineer/localGPT —— 本地文档问答系统（Agentic RAG 双后端 + Next.js 前端，Ollama 本地推理 + LanceDB 向量库 + SQLite 会话）。
> 仓：`/usr-data/data2/repos/agent-repos/repo/agent/awesome-agents/repos/localgpt`（@4d41c7d1）

## 全链状态

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ 完成 | 仓内 `.understand-anything/knowledge-graph.json`：**313 节点 / 592 边 / 14 层 / 16 步 tour**，validator 0 issues 0 warnings，fingerprints 133 文件基线 |
| onboarding | ✅ 完成 | `onboarding/ONBOARDING.md`（8 节，不计空格 ~5500 字符，勘误 7 条） |
| explain | ✅ 完成 | `explain/` 6 篇（六节结构，每篇不计空格 2286-2801 字符；行号锚全量界内感知终验 44/44 无坏，关键锚内容抽验 12/12 命中） |
| 图谱副本归档 | ✅ 完成 | `graph/`：knowledge-graph.json + fingerprints.json + meta.json + validate-report.json（与仓内一致，@4d41c7d1） |

## explain 索引

1. `01-rag_system-main-入口与主配置.md` —— CLI 入口/PIPELINE_CONFIGS 四预设/工厂装配/CLI 双重断签
2. `02-rag_system-agent-loop-Agentic循环大脑.md` —— 分诊三级降级/语义缓存/17 参运行时覆盖/Verifier
3. `03-pipelines双管线与indexing七武器.md` —— 索引/检索双管线/条件装配/late_chunking 死键
4. `04-api_server-8001引擎与双后端互调.md` —— stdlib 路由/会话表三级回退/SSE 进度版/8000↔8001 互调
5. `05-backend-8000会话服务.md` —— 第一代路由链/cgi 雷/ChatDatabase 27 方法/裸导入约束
6. `06-前端数据层与对话组件.md` —— ChatAPI 双基址/流式清洗/对话四件套/sidebar mock 残留

## 勘误精选（源码实证）

1. **CLI 索引双重断裂**：`main.py:251` 单参构造（构造器要 3 必选参）必 TypeError；`main.py:261` 调的 `process_documents` 全仓不存在（正确入口 `run(file_paths=…)`）——CLI 索引是死路，正确装配在 `factory.py:80`。
2. **`late_chunking` 死键**：配置写 `late_chunking`（main.py:71/133），管线读 `latechunk`（indexing_pipeline.py:121、retrieval_pipeline.py:289）——配置档的迟分块永远关，唯一开关是 API `enable_latechunk` 参数。
3. **双基址硬编码**：前端 `api.ts:1` 走 8000、`api.ts:589` 流式硬编码 8001；且双后端互为客户端（server.py:594 委托 8001、api_server.py:187/346 反查 8000）。
4. **`import cgi` 雷**（backend/server.py:4）：Python 3.13 已移除该模块，新环境直接 ImportError。
5. **sidebar.tsx mock 残留**（L70-77/L161）：5 条假会话硬编码渲染，真实侧栏在 session-sidebar.tsx。
6. **types.ts 空壳**：全文 6 行 1 interface，类型主体在 `api.ts:16-77`。
7. **框架勘误**：双后端均为 stdlib `http.server`（api_server.py:115、server.py:2），无 Flask/FastAPI/Tornado。

## 分层速览（14 层）

L01 部署(24) · L02 前端配置(7) · L03 rag 骨架/CLI(16) · L04 ingestion(8) · L05 indexing(20) · L06 检索/Agent(24) · L07 utils·WatsonX(20) · L08 8001 API(11) · L09 backend(16) · L10 脚本运维(34) · L11 前端数据层(15) · L12 业务组件(16) · L13 UI 组件库(79) · L14 测试文档(23) —— 313/313 全入层单层无重复。
