# Tencent/WeKnora（仓一页）

> ★ 37342 · 深度 B · 图谱 — 节点／— 边 · 知识层 91 页 · 克隆 symlink
> **一句话定位**：腾讯开源企业级 LLM 知识管理框架（Go+Gin 后端+Vue3/TDesign 前端+Python docreader 解析）——三大核心能力：RAG 快速问答、ReAct Agent 智能推理（MCP 工具/沙箱/网络搜索）、Wiki 模式（Agent 从原始文档自治生成互链知识库），可完全私有化部署（README.md L11-L14；onboarding/ONBOARDING.md L7-L9）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **洋葱架构+dig 依赖注入的 Go 工程范本**：依赖从外向内 handler→application→repository，内核是零反向依赖的领域类型层 internal/types（全仓扇入最高）；装配中枢 container.go 全仓扇出最高（818 条依赖边）（README.md L50；onboarding/ONBOARDING.md L13、L45）。
- **RAG 问答管线做成插件化 chat_pipeline**：检索→重排→引用装配→生成各为独立插件，重排复合打分 0.6 模型+0.3 召回+0.1 来源+MMR 选 TopK——可直接借鉴的检索工程细节密度高（onboarding/ONBOARDING.md L57-L74）。
- **出厂六个内置智能体**（config/builtin_agents.yaml）：快速问答/智能推理/数据分析师/维基问答/维基修订/技能安装器（onboarding/ONBOARDING.md L9）。
- **多端一体**：Vue3 管理台/weknora CLI/Wails 桌面/微信小程序/Chrome 插件全部只经统一 HTTP API 表面进后端（onboarding/ONBOARDING.md L11-L13）。

## 2 · 关键机制
- **RAG 问答生命周期**：认证中间件（Bearer JWT 与 X-API-Key 三通道，middleware/auth.go 829 行）→common.go 组装模型/历史/记忆→search.go KB+Web 并发（按物理 embedding 模型分组共享查询向量，低召回触发查询扩展）→rerank.go 12 步 passage 清洗→references.go 编码为防注入 tool_result→context_template.yaml 拼装流式生成（onboarding/ONBOARDING.md L45、L57-L74）。
- **ReAct 循环三文件分工**：engine.go Execute→executeLoop→runReActIteration 驱动 Think（think.go 双解码器分流思考与答案）→Act（act.go 串行或 errgroup 并行、栅栏保序）→Observe（observe.go 压缩调度、结果按预算裁剪）循环，达迭代上限由 finalize.go 合成收尾（onboarding/ONBOARDING.md L80）。
- **检索底座三件**：keywords_vector_hybrid_indexer.go 默认混合引擎；registry.go 双映射+singleflight 防惊群；factory.go 处理 env 与 DB VectorStore 双路径；internal/types retriever.go 枚举 11 种检索引擎（onboarding/ONBOARDING.md L76、L51）。
- **会话级沙箱**：sandbox/session_manager.go 为每租户会话维持持久远程沙箱；shell_exec.go 在会话独占沙箱以 root 跑 Bash（黑名单+输出上限）；url_guard.go 出网前做 SSRF 与 L7 网络策略校验（onboarding/ONBOARDING.md L49）。
- **Agent 引擎工厂**：agent_service.go 扇出 416，按 AgentConfig 组装工具、MCP 目录与沙箱工具；access/knowledgebase.go 按归属→组织分享→共享 Agent 三级解析 KB 访问（onboarding/ONBOARDING.md L47）。
- **模型接入收敛**：models/chat/remote_api.go 是 OpenAI 兼容主干，provider.go 收敛二十余家厂商差异；跨会话长期记忆五类（profile/preference/fact/task/interest）（onboarding/ONBOARDING.md L51、L7）。
- **多源接入**：datasource/connector.go 定义 Connector/StreamingConnector，im/adapter.go 支撑 10 个 IM 适配器（飞书/GitLab/Notion/语雀/钉钉等）（onboarding/ONBOARDING.md L53、L7）。

## 3 · 已知问题与边界
- **REPOS.tsv 图谱列空**：引言块照写「—」，但 README L9 载明图谱实有 12951 节点/112010 边/12 层/15 步导览（commit 5c5d46d9，v0.8.0）——用图前先对仓内 .understand-anything/ 现状。
- **UI 库勘误钉版**：前端是腾讯 TDesign 而非 Element Plus（onboarding/ONBOARDING.md L9）。
- **DeepWiki mermaid 空块**：DeepWiki 页面中 mermaid 图块为空（div 内图表不进正文文本流，转换已知限制），文字无损（README.md L68）。
- **图谱裁剪口径**：.understandignore 裁掉 1125 个 *_test.go、docs/、migrations/（269 个 SQL）等——图谱覆盖 2112 个核心源码文件；dangling 边仅指向被裁剪文件属预期（README.md L69-L70）。
- **wiki_ingest 架构纠偏**：PG 持久队列取代 Redis list——旧方案在 4 万文档规模被 24h TTL 逐出，把「应存活」的数据放进了「可丢」的存储；Redis 只留锁/墓碑/配额等短期标记（explain/explain-10-wiki-ingest.md L36）。
- **DeepWiki 页数两口径**：README 状态表「90/90 页」，REPOS.tsv dw_pages=91，引言块采后者。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/02-透/讲透WeKnora/onboarding/ONBOARDING.md（8 节，12 层架构+两条数据流主线，15 分钟读完） |
| RAG/检索 | 同目录 explain/explain-05-chat-pipeline-search.md、explain-06-hybrid-retriever.md |
| Agent/沙箱 | 同目录 explain/explain-07-agent-engine.md、explain-09-sandbox.md、explain-08-mcp-manager.md |
| Wiki/模型网关 | 同目录 explain/explain-10-wiki-ingest.md、explain-11-models-chat.md |
| 章节全貌 | 同目录 deepwiki/INDEX.md（15 章 90 页：3.3 Agent 系统/11.1 GraphRAG/11.6 混合检索…） |
| 端侧优化方案 | 同目录 优化方案-端侧SQLite与全局搜索.md |
| 图谱 | 仓内 .understand-anything/knowledge-graph.json（12951 节点@5c5d46d9）——README.md L25 |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列；图谱列空照写「—」）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/02-透/讲透WeKnora/{README.md、onboarding/ONBOARDING.md、explain/explain-10-wiki-ingest.md（节选）}；§4 其余 explain 篇名经 README 目录表转述。共 3 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `middleware/auth.go`）系原写手逐条回源核实，本页照抄未重验。转述声明：未重跑任何基准。
