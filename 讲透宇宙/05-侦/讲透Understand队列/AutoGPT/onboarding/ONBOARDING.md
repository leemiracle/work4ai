# AutoGPT 仓库入门手册（understand 图谱版）

> 图谱基线：commit `ef477ae4b9ea1d6f06807306ed0fde80dbd615a3`（2026-04-09），6285 节点 / 14331 边 / 16 层 / 16 步 tour；分析文件 1464（`.understand-anything/meta.json`）。
> 本文所有行号锚均用 `grep -n` / `wc -l` 现场核实，非心算。

## 1. 一页总览

AutoGPT 是"自主 agent 始祖"的双代并存仓库：**2023 年爆红的 original_autogpt 经典版**与**新一代可视化工作流平台 autogpt_platform** 同仓共治。根 README 定位一句话——"a powerful platform that allows you to create, deploy, and manage continuous AI agents"（`README.md:16`），自托管免费、云托管 beta 候补（`README.md:19-20`）。

**双 LICENSE 血统切割**是本仓最重要的法律事实：`autogpt_platform/` 目录内一切代码走 **Polyform Shield License**（限制性），目录外一切走 **MIT**（`LICENSE:2-4`）。也就是说 classic 一代（original_autogpt/forge/benchmark/前端）MIT 开放，平台新代是商业保护许可——`autogpt_platform/LICENSE.md` 独立成文。读代码、抄代码、做二次分发前必须先过这条线。

双代之上还有第三层"基因"：`CLAUDE.md` 只有一行 `@AGENTS.md`（`CLAUDE.md:1`），把 AI 协作规范收敛到单一文件；`.claude/skills/` 下有 orchestrate 舰队脚本与 vercel-react 45 条前端规则（图谱 L1，85 文件）——用 AI 协作开发 agent 的仓库自己也长出了 AI 原生工程实践。

**裁剪说明**：本图谱按 40 批预算收敛，frontend 991 个 Next.js 文件被 `.understandignore` 裁掉留待增补轮（`.understandignore:21`），benchmark/CI 同裁；保 backend 核心 + classic 双代 + skills。实测 frontend 目录现存 1343 个文件（不含 node_modules），与 ignore 注释里"991"的口径差异属目录演进，增补轮以现场计数为准。

## 2. 架构分层（16 层全景）

图谱把 1464 个分析文件归入 16 层，自顶向下是"治理 → 平台 → 数据 → 服务 → 接口 → 智能体 → 积木 → 执行 → 集成 → 演进 → 质量 → 一代 SDK → 一代活化石"：

| 层 | 名称 | 文件数 | 一句话 |
|---|---|---|---|
| L1 | 根治理与AI协作规范 | 85 | README/CLAUDE.md/AGENTS.md + pre-commit/gitleaks 门禁 + .claude/skills |
| L2 | 平台编排与基础设施 | 88 | docker-compose 双文件拉起应用进程与 Supabase 全家桶 |
| L3 | 共享库与工作流模板 | 33 | autogpt_libs 前后端共享图模型；graph_templates 预置工作流 |
| L4 | 数据模型与持久层 | 52 | backend/data 按 Prisma 拆领域访问层 |
| L5 | 后端服务入口与构建 | 31 | app.py 装配 + rest/ws/exec/scheduler 等六入口 |
| L6 | API 路由层 | 110 | v1 特性模块树：store/library/admin/executions/chat/mcp |
| L7 | Copilot 智能体引擎 | 159 | 平台内嵌 LLM copilot：会话/权限/限流/prompting/工具 |
| L8 | Blocks 引擎核心 | 21 | Block 基类 + basic/agent/ai_* 核心块 |
| L9 | Blocks 第三方集成 | 288 | 40+ 家服务商成品块（本层最大） |
| L10 | 执行编排与运行时 | 50 | executor 图执行引擎 + scheduler + monitoring |
| L11 | 集成连接与通用工具 | 86 | integrations OAuth + util 59 个工具 |
| L12 | 数据库迁移与快照 | 251 | Prisma migrations 双轨 + snapshots 基线（本层次大） |
| L13 | 分析报表视图 | 28 | analytics/queries 的 Looker 视图 SQL |
| L14 | 测试负载与工程脚本 | 63 | load-tests + 数据工厂 + linter 门禁 |
| L15 | Forge agent 工厂 | 172 | classic 一代 SDK：Agent 工厂/组件/协议/LLM 封装 |
| L16 | Original AutoGPT | 93 | 2023 原始自主循环 + 7 种 prompt 策略 |

三个读图要点：①L9+L12 合计 539 文件占全图三分之一强——**平台的心智重量在"生态块"与"schema 演进"**，不在算法；②classic 两代（L15+L16）共 265 文件完整保留，是对照研究的活样本；③治理文档与历史入口各自成层。

## 3. 核心链路：一张 block 图是怎么跑起来的

平台一切业务归结为一句话：**用户在 builder 里拖出图 → REST API 落库入队 → executor 按拓扑逐节点跑 Block → 事件总线把进度推回 WebSocket**。

**第一步：API 收图与触发**。`backend/api/rest_api.py:386` 把 `features/v1.py:175` 的 `v1_router` 挂到 `/api` 前缀，`AgentServer`（`rest_api.py:501`）由 `rest.py:17` 的 `main()` 拉起 uvicorn。执行请求投递 RabbitMQ，路由键 `GRAPH_EXECUTION_ROUTING_KEY = "graph_execution.run"` 定义在 `executor/utils.py:733`，队列客户端工厂在 `util/clients.py:93`（Sync/Async 双栈）。

**第二步：executor 消费**。`executor/manager.py:1714` 的 `ExecutionManager(AppProcess)` 在 `manager.py:1760` 起线程消费；拿到图走 `execute_graph()`（`manager.py:204`）→ `on_graph_execution()`（`manager.py:924`）→ `_on_graph_execution`（`manager.py:1126`），节点调度用 `ExecutionQueue[NodeExecutionEntry]`（`manager.py:1169` 实例化，类定义 `data/execution.py:1204`）。模块头 docstring（`manager.py:1-31`）自带架构图：集群锁 `ClusterLock`（`manager.py:120`）防重复执行、AutoMod 输入/输出双审核、dry-run 用 LLM 模拟器 `simulate_block`（`manager.py:455`）。

**第三步：Block 执行**。单节点由 `execute_node()`（`manager.py:217`）驱动：验证输入 → 解密取凭据 → 实例化 Block 跑 `run()` → 释放凭据。Block 根类型是 `blocks/_base.py:456` 的 `class Block(ABC, Generic[...])`（799 行，含 BlockSchema/成本/webhook 全家），抽象方法 `async def run` 在 `_base.py:561`。**`blocks/block.py` 不是基类所在地**——仅 95 行，装的是"代码字符串动态装新 Block"的 `BlockInstallationBlock`（`block.py:19`），头注警告允许远程代码执行、仅开发用（`block.py:1-4` 头注）。注册表靠 `blocks/__init__.py:31` 的 `load_all_blocks()` 扫目录、`importlib.import_module` 触发类定义再收集子类（`blocks/__init__.py:79`），全仓 484 个 Block 子类由此进表。

**第四步：事件回推**。节点输出经 `send_execution_update`（`manager.py:2317`，异步版 `:2313`）发布到 Redis 事件总线——`data/event_bus.py:100` 的 `RedisEventBus` / `:135` 的 `AsyncRedisEventBus`。`api/ws_api.py:429` 的 `WebsocketServer(AppProcess)` 起两个 worker 监听 `"*"` 频道：执行事件广播给订阅客户端（`ws_api.py:100-106`），通知事件推给对应用户；客户端经 `handle_subscribe`（`ws_api.py:174`）订阅 `subscribe_graph_exec`（`ws_api.py:218`）——快照目录的 `sub` 基线即此订阅的响应样本（§8）。

**定时侧**：`executor/scheduler.py:475` 的 `Scheduler(AppService)` 基于 APScheduler，`GraphExecutionJobArgs.cron`（`scheduler.py:426`）接 cron 表达式，`CronTrigger.from_crontab("0 9 * * 1")`（`scheduler.py:581`）为内置系统任务示例；到期后同样入 execution queue，与手动触发殊途同归。

## 4. 关键子系统

### 4.1 Copilot：内嵌智能体（L7，159 文件）
`copilot/sdk/service.py` 单文件 **2513 行**（wc -l 实测），会话编排核心：流式重试、上下文压缩（`_reduce_context`：首次重试 LLM 摘要压缩 transcript，再失败丢弃重建，`service.py:305-330`）、`_StreamContext`（`service.py:277`）把 970 行的 `stream_chat_completion_sdk` 拆出可测状态对象。权限闸在 `copilot/permissions.py:355` 的 `apply_tool_permissions`。工具面现场计数：`copilot/tools/` 75 个 py、38 个 `class *Tool(BaseTool)`（含测试；剔 test 后 37），另加 SDK 内建 `Read/Write/Edit/Glob/Grep` 与常驻 `Task/Agent/WebSearch/TodoWrite`（`sdk/tool_adapter.py:599-601`）——L7 描述"76 个工具"是含 E2B 桥接与内建的宽口径，引用注意。

### 4.2 Blocks 生态（L8/L9，309 文件）
核心层 `basic.py:81` 的 `StoreValueBlock` 起步，`agent.py:33` 的 `AgentExecutorBlock` 把整个智能体封装成块——递归组合的极致。生态最重是 Google Sheets：`blocks/google/sheets.py` 单文件 **6531 行**、**36 个 Block 子类**（grep 实测；任务书"41"口径偏大），从 `GoogleSheetsReadBlock`（`sheets.py:257`）到 `GoogleSheetsSetPublicAccessBlock`（`sheets.py:6398`）。生态尽头是 MCP：`blocks/mcp/block.py`（259 行）把任意 MCP server 的工具动态生成为块，`_auto_lookup_credential`（`block.py:195`）自动匹配凭据。模型面 `blocks/llm.py`：`LlmModel` 全模型枚举 + 元类 `LlmModelMeta`（`llm.py:151`），枚举成员实测 105 个（OpenAI/Anthropic/Groq/Ollama/OpenRouter 多厂商）。

### 4.3 两套迁移体系（L12，251 文件）
`backend/migrations/` 下 **131 个时间戳目录**（现场计数），双轨演进：业务表演进走 Prisma migration（里程碑如 `20241212141024_agent_store_v2`），Supabase infra 由 `db/docker/docker-compose.yml` 的**13 服务本地栈**承载（studio/kong/auth/rest/realtime/storage/imgproxy/meta/functions/analytics/db/vector/supavisor）。顶层 `autogpt_platform/docker-compose.yml` 定义 **19 个服务**（rest_server/executor/copilot_executor/websocket_server/scheduler_server/notification_server/database_manager + redis/rabbitmq/clamav/frontend/kong/migrate + Supabase 五件，现场计数）——L2 描述写"20 个"，实测 19。

### 4.4 商业化地基（credits 计费）
`data/credit.py`（1340 行）实现余额-扣费-退款事务语义：`spend_credits` 两处定义（`credit.py:111` 接口、`:598` 实现），原子性靠 PostgreSQL 行级锁 `(SELECT balance FROM "UserBalance" ... FOR UPDATE)`（`credit.py:294`），注释 `credit.py:376-380` 专论"为什么必须 FOR UPDATE"；退款走 `CreditTransactionType.REFUND`（`credit.py:742`）并触发 REFUND_REQUEST/PROCESSED 通知（`credit.py:706/773`）。对应表在 `schema.prisma` 的 `CreditTransaction`（`:779`）/`UserBalance`（`:1241`）/`PlatformCostLog`（`:825`）。

### 4.5 安全与 HTTP 防线
`util/request.py` 是统一 HTTP 层：SSRF 防线内建私网黑名单与 DNS 重绑定校验；`util/encryption.py` 管凭据加密落 Supabase；`util/file.py` 的 `store_media_file` 主通道带病毒扫描（clamav 呼应）。

## 5. 双代对照：classic 两代的形态学

**Forge（L15）是"SDK 化重构"**：`forge/agent/forge_agent.py:52` 的 `class ForgeAgent(ProtocolAgent, BaseAgent)` 是官方示例 agent，组装靠组件系统——`components/` 下 19 个子包、25 个 `class *Component`（grep 实测）。`agent_protocol/agent.py`（277 行）对接 AgentProtocol 标准暴露 HTTP API。最有教学价值的是 **watchdog 组件**（`components/watchdog/watchdog.py`）：`after_parse` 检测"无命令/重复命令"时 `self.event_history.rewind()`（`watchdog.py:59`）回卷事件历史、切 `big_brain=True` 换 SMART_LLM 重想，再 `raise ComponentSystemError`（`watchdog.py:63`）触发组件管线整体重试——组件系统"错误即回滚信号"的活标本。LLM 层 `forge/llm/providers/schema.py` 定义 27 个类型覆盖消息族/工具调用/预算用量。

**Original AutoGPT（L16）是"活化石"**：`autogpt/app/main.py:68` 的 `run_auto_gpt` 与 `:287` 的 `while True` 主循环，就是当年"设定目标后自主思考-执行-再思考"的现场。`autogpt/agents/agent.py:128` 的 `class Agent(BaseAgent[AnyActionProposal], Configurable[AgentSettings])` 以类型联合 `AnyActionProposal`（`agent.py:74-99`）接入 **7 种 prompt 策略**：one_shot / lats / plan_execute / reflexion / rewoo / tree_of_thoughts / multi_agent_debate（`agents/prompt_strategies/` 实测 8 个 py 含 base.py）——prompt 工程博物馆名不虚传。

**对照结论**：classic 的智能在"策略层"（prompt/组件/watchdog 兜底），platform 的智能在"结构层"（图编排/Block 组合/AutoMod 双审核 + 计费约束）。两代间的桥是 `autogpt_libs`——前后端共享图模型库（L3），与 classic 无依赖（§6 跨包根实测）。

**汉化注释证据链**：本工作树大量平台文件带中文注释（`executor/manager.py` 205 行含 CJK、`app.py` 72 行、`blocks/llm.py` 44 行），但 `git status` 实测 **161 个文件为未提交修改**（`git show HEAD:app.py` 首三行无中文）——中文注释是本地增补产物非上游内容，读上游或提 PR 须以 HEAD 为准。
## 6. 数据与契约

### 6.1 schema.prisma：唯一真相源
`backend/schema.prisma` 现场计数 **40 个 model**（`grep -c "^model "`）：账号域 `User`（`:17`）/`Profile`（`:875`）；图域 `AgentGraph`（`:278`）/`AgentNode`（`:469`）/`AgentNodeLink`（`:501`）/`AgentBlock`（`:522`）；执行域 `AgentGraphExecution`（`:552`）/`AgentNodeExecution`（`:601`）/`PendingHumanReview`（`:671`）；商店域 `StoreListing`（`:1037`）/`StoreListingVersion`（`:1071`）/`UnifiedContentEmbedding`（`:1150`）；计费域四表（`:779-1241`）；OAuth 域五表 `OAuthApplication`（`:1264`）到 `OAuthRefreshToken`（`:1346`）——平台自带完整 OAuth provider 实现，不只是消费方。

### 6.2 跨包根三映射：autogpt / forge / backend
本仓 Python import 根有三个互不可见的"根"：`autogpt`→`classic/original_autogpt/autogpt/`、`forge`→`classic/forge/forge/`、`backend`→`autogpt_platform/backend/backend/`，另有 `autogpt_libs` 桥接前后端。图谱 imports 边现场统计：**跨包根 import 共 200 条**——original→forge **191 条**（一代壳重度依赖 forge SDK，如 `from forge.config.ai_profile import AIProfile` 13 处），backend→libs 9 条；**platform 与 classic 之间零 import**——双代在依赖层面彻底切割，只共享 git 仓与治理文档。

### 6.3 stdlib 命名碰撞
`classic/forge/forge/` 下有 `json/` 与 `logging/` 两个目录，`autogpt_platform/autogpt_libs/autogpt_libs/logging/`、`backend/backend/util/json.py` 同病——四处与 stdlib 同名的自有模块。`import json` 的解析结果取决于 sys.path 顺序；任何"字符串匹配 import"的静态分析在此大量误报（图谱批产物已甄别剔除一批假边，见 §8）。

### 6.4 契约面：providers 与凭据
`backend/integrations/providers.py:15` 的 `class ProviderName(str, Enum)` 实测 **44 个枚举成员**（ANTHROPIC/GITHUB/GOOGLE/NOTION/TWITTER…），`_missing_` 钩子（`providers.py:70`）接受任意字符串——**开放枚举**，自定义 provider 名不写代码也能过校验。但 `integrations/oauth/` 真正落地 OAuth 流程的只有 8 家（discord/github/google/notion/reddit/todoist/twitter + base.py）。L11"27 家 OAuth"与 L7"76 工具"同属宽口径，引用前先现场计数。

### 6.5 凭据与数据模型核心
`data/model.py`（961 行）承载 `User`/`BlockSecret`/五类凭据模型（OAuth2/APIKey/密码/Host 作用域）；`data/graph.py`（1783 行）是图 CRUD 与校验核心：`validate_graph`（`graph.py:671`）管结构/凭据/循环检测，`validate_graph_execution_permissions`（`:1385`）管执行前权限。配置中枢 `util/settings.py`（759 行）：`Config(BaseSettings)`（`:65`）/`Secrets`（`:561`）/`Settings` 单例（`:740`）。

## 7. 新人路线（按 16 步 tour 分三档）

**第一档·建立地形感（step 01-06）**：读 `README.md` + `AGENTS.md` 过双代与协作契约（01）；看 `autogpt_platform/docker-compose.yml` 数 19 个服务理解部署拓扑（02）；过 `autogpt_libs` 与 `graph_templates/`（4 个开箱模板：3 Discord + 1 Medium，现场 ls 计数）（03）；读 `schema.prisma` 40 model 建立数据心智（04）；过六入口（`app.py`/`rest.py`/`ws.py`/`exec.py`/`scheduler.py`/`notification.py`）理解"同一代码按进程角色裁剪"（05）；沿 `rest_api.py:386` → `features/v1.py:175` 走路由树（06）。

**第二档·吃透执行内核（step 07-11）**：从 `blocks/_base.py:456` 的 Block ABC 到 `basic.py`/`agent.py` 核心块（07）；挑 `blocks/twitter/`、`blocks/github/`、`blocks/mcp/block.py` 各读一家看生态模式（08）；精读 §3 executor 五文件（09）；进 Copilot 读 `sdk/service.py`（分段读，2513 行）与 `permissions.py`（10）；以 `data/credit.py` FOR UPDATE 事务串联计费闭环（11）。

**第三档·历史与外围（step 12-16）**：扫 `migrations/` 里程碑 + `analytics/queries/` 14 个 SQL（12-13）；压测与数据工厂（13）；下 classic：`forge_agent.py` 组件组装 → `watchdog.py` rewind → `providers/schema.py`（14）；`original_autogpt/app/main.py:287` 主循环 + 任选两个 prompt 策略对比（15）；收尾读 `.claude/skills/orchestrate` 看 AI 协作基因（16）。
## 8. 坑与勘误

新人最常踩的坑按危险度排序，全部经现场核实：

**① 工作树非上游（最高优先级）**：本地检出带 161 个未提交修改文件（`git status --porcelain` 计数），大量中文注释是增补产物（§5 证据链）。看架构可以，**对照上游或提 PR 前必须 `git show HEAD:<path>` 对齐**。

**② scanner 跨包根盲区全家**：图谱 imports 边跨包根 200 条（orig→forge 191 + backend→libs 9，脚本实测），tree-sitter/朴素 import 解析对三根映射天然水土不服；批产物补扫甄别出**五型假边**：外部 SDK 同名自环（`from anthropic import` 误连本地 `anthropic.py`）、`TYPE_CHECKING` 导入、stdlib `json`/`logging` 与 `forge.json`/`forge.logging` 同名碰撞、外部包名与本地文件同名（elevenlabs/gtts）、`from backend.util import json,text` 双重解析误连包 init。自写静态分析先过这五关。

**③ twitter DM 僵尸代码**：`blocks/twitter/direct_message/direct_message_lookup.py`（201 行）与 `manage_direct_message.py`（260 行）**整体被注释禁用、零活代码**——头注 `# Todo : Add new Type support...`（`direct_message_lookup.py:1`），禁用原因是 DM API 需 Pro/Enterprise 计划（`direct_message_lookup.py:21`）。别当活实现参考。

**④ forge Dockerfile 双重损坏**：`classic/forge/Dockerfile:23` `COPY pyproject.toml poetry.lock* /app/`——但 `classic/forge/pyproject.toml` **不存在**（ls 实测）；`:40` 的 `CMD ... classic/original_autogpt/__main__.py` 路径也错（真入口在 `classic/original_autogpt/autogpt/__main__.py`）。实际不可构建，历史遗物。

**⑤ AGENTS.md ticket 残留**：`AGENTS.md:69` 末尾粘着 `codex/open-1668-resume-dropped-runs`——Linear ticket 分支名被编辑事故粘进正文，读时忽略、清理时顺手删。

**⑥ snapshots sub 双家族**：`backend/snapshots/`（57 个基线）里 `sub` 前缀是**两套语义**：`sub` 是 WebSocket `subscribe_graph_execution` 响应基线（文件头 `"method": "subscribe_graph_execution"` 可证），`sub_pagination`/`sub_success` 是商店提审（store submissions）列表基线，`unsub` 归后者家族——按前缀猜语义必错。同目录还有**孤儿快照**：部分基线全仓源码已无按名引用（测试改名遗留），仅存档。

**⑦ j2 legacy 模板**：`classic/forge/forge/llm/prompting/gpt-3.5-turbo/*.j2` 是 Jinja2 模板家族（`role_selection.j2` extends `expert.j2`），gpt-3.5-turbo 时代产物，与现行 ChatPrompt 并存不交叉——考古价值大于工程价值。

**⑧ 图谱口径 vs 现场计数勘误表**（引用任何数字前先重数）：

| 项 | 图谱/任务书口径 | 现场实测 | 锚 |
|---|---|---|---|
| 顶层 compose 服务数 | 20 | **19** | `autogpt_platform/docker-compose.yml` |
| Copilot 工具数 | 76 | **38 个 Tool 类**+SDK 内建 9 | `copilot/tools/` 计数 |
| OAuth 提供商 | 27 家 | **枚举 44 / 落地 8** | `integrations/providers.py:15` |
| Google Sheets Block | 41 | **36** | `blocks/google/sheets.py` |
| frontend 裁剪数 | 991 | **1343**（不含 node_modules） | `.understandignore:21` |
| 跨包根 imports | 190 | **191（orig→forge）** | 图谱边统计 |

**⑨ 命名陷阱两则**：`blocks/block.py` 不是 Block 基类（基类在 `_base.py:456`）；`forge/forge/json`、`forge/forge/logging` 是自有模块非 stdlib（§6.3）。

**⑩ 双 LICENSE 红线再强调**：往 `autogpt_platform/` 抄 MIT 仓代码或反向搬运都涉许可冲突，改动前读 `LICENSE:2-4` 与 `autogpt_platform/LICENSE.md`。

---
*生成于 understand 流水线 onboard 轮，图谱 6285n/14331e@ef477ae4；行号锚全部 grep/wc 现场核实于 2026-11-21。*
