# sst/opencode（仓一页）

> ★ 225657 · 深度 A · 图谱 2473 节点／6501 边 · 知识层 73 页 · 克隆 shallow
> **一句话定位**：SST/Anomaly 的开源 AI coding agent（"The open source AI coding agent."）——「会话引擎+工具系统+HTTP 服务端+TUI 终端界面」四合一本地 agent 进程；TS+Bun monorepo，构建在 effect 4.0.0-beta.66 之上；是 anomalyco/opencode 产品化 fork 的上游（onboarding/ONBOARDING.md L8、L10、L11、L16）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **Effect 服务模式的教科书仓**：Context.Service+Layer 依赖注入+Effect.gen 控制流，读懂 Effect 服务模式是读一切源码的前置技能；core（L02）是唯一被所有包踩的底座（onboarding/ONBOARDING.md L11、L40）。
- **edit.ts 九级渐进 Replacer**（全仓最精巧工程）：SimpleReplacer→LineTrimmed→BlockAnchor→WhitespaceNormalized→IndentationFlexible→EscapeNormalized→TrimmedBoundary→ContextAware→MultiOccurrence 兜底，把「模糊意图」渐进驯化为「可靠编辑」（onboarding/ONBOARDING.md L56）。
- **openai-compatible 家族免 fork 量产**：9 家 profile 各只有 provider 名+baseURL 两字段，deepseek/togetherai 各一行完成接入——协议本体零 fork（onboarding/ONBOARDING.md L70）。
- **cache-policy 三断点经济学**：auto 在最后工具定义/最后 system part/最后 user message 三处断点，注释写明 Anthropic 5m-cache 写 1.25x、读 0.1x，单次复用回本（onboarding/ONBOARDING.md L60）。
- **doom-loop 熔断**：同名工具+JSON.stringify 相等输入连续三次判定（processor.ts:425-448）（README.md L36）。

## 2 · 关键机制
- **会话三态循环**：session/processor.ts 的 `Result = "compact" | "stop" | "continue"` 控制循环去向；process(streamInput) 内 llm.stream() 拉起流式生成，每个 tool call 走 register/update/fail/settle 生命周期；消息落库 v2 事件+旧表双写——源码待办标记注明 v2，迁移期活标本（onboarding/ONBOARDING.md L46）。
- **Route 四轴组合**：protocol/endpoint/auth/transport（client.ts:38-44）+framing SSE 切帧，compile 产出 prepared 传输流水线（onboarding/ONBOARDING.md L48；README.md L34）。
- **permission 三级裁决**：ruleset 通配评估 evaluate()→ask() 交互授权（Deferred 把 Effect 挂起等用户裁决）→PermissionTable 持久化，always 被记忆；应答词表三个 `["once", "always", "reject"]`（onboarding/ONBOARDING.md L58）。
- **overflow 续命链**：COMPACTION_BUFFER=20_000 触发 compaction；厂商超限报错用 19 条正则统一识别（error.ts:24-44），改编自 badlogic/pi-mono（onboarding/ONBOARDING.md L64、L72）。
- **workspace 平铺桶导出**：core/opencode 的 exports 都是 `{ "./*": "./src/*.ts" }` 子路径直映射源码，无编译产物；core 无顶层 index barrel（onboarding/ONBOARDING.md L78）。
- **session_entry 两周改名史**：04-13 创建、04-27 改名 session_message（建新表+DROP，无数据搬运 INSERT 弃旧建新）；迁移目录名是 Slug.create 随机产物，时间线看目录前缀时间戳（onboarding/ONBOARDING.md L84）。
- **TUI**：会话主页面 routes/session/index.tsx 2409 行订阅 part 流渲染；输入框 prompt/index.tsx 1812 行管理 extmark 分区高亮（file/agent/paste 三个 styleId）（onboarding/ONBOARDING.md L52）。

## 3 · 已知问题与边界
- **死资产三枚**：copilot-gpt-5.txt（provider() 走通用 gpt 分支永不选中）/plan-reminder-anthropic.txt L10 硬编码 /Users/aidencline/.claude/plans//plan-enter.txt 零消费但 plan_enter 权限名四处硬残留（agent.ts:114/:138+run.ts:379+session/index.tsx:302）——别误以为该工具仍存在（README.md #2 L23；onboarding/ONBOARDING.md L98-L101）。
- **本机跑前须改的三处**：硬编码开发者路径 /home/thdxr（drizzle.config.ts:8 与 script/trace-imports.ts:5）；opencode.nix:14 写 node-modules.nix、磁盘实际 node_modules.nix（onboarding/ONBOARDING.md L103、L105）。
- **workspace exports scanner 全盲**：桶导出+sdk 实体在 packages/sdk/js（无 package.json）——AST 重扫补齐 400+ 条（README.md #1 L22）。
- **口径漂移族**：工具 15→满配 18（13 无条件+5 门控）/Replacer 十级→9 级/主题 34→33/route 64→63/cassette 7-23→45 枚（README 未写口径；12-10 回源码核：llm 包 recordings 实有 40 枚、11 子目录，全仓三个 recordings 目录合计 45）（README.md #4 L25）。
- **录像两代命名断代**：golden 传 id 优先于标题（README.md #5 L26）；40 枚磁带中 23 枚因命名世代差不被回放（现场计数口径；onboarding/ONBOARDING.md L74、L109）——12-10 回源码核（静态推导）：遗留 **25**（活跃 15、缺失 28），两源的 23、30 都不成立（explain/09-http-recorder与录像.md L24）。
- **图谱收录口径**：15 层只收 8 个核心包 1119 文件，TUI 外的 UI 代码（ui/console/app/desktop 等 13 包）不在图谱内（onboarding/ONBOARDING.md L14）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透Understand队列/opencode/onboarding/ONBOARDING.md（8 节 105 锚，15 步 tour 三档） |
| 会话引擎 | 同目录 explain/01-会话与回合引擎.md |
| LLM 路由 | 同目录 explain/02-LLM路由与协议复用.md |
| 工具系统 | 同目录 explain/03-工具系统.md（含九级 Replacer） |
| Effect 基础设施 | 同目录 explain/05-Effect基础设施.md |
| 可复用模式 | 同目录 CAPABILITY.md（22 条 a6/b5/c3/d3/e5） |
| 章节全貌 | 讲透宇宙/01-学/讲透Agent/讲透AgentEco/sst_opencode/deepwiki/INDEX.md（结构 72 页） |
| 图谱元信息 | /usr-data/data2/repos/agent-repos/repo/agent/awesome-agents/repos/opencode/.understand-anything/meta.json（commit 031f82a、1119 文件） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：讲透宇宙/05-侦/讲透Understand队列/opencode/{README.md、onboarding/ONBOARDING.md、explain/09-http-recorder与录像.md、CAPABILITY.md}；讲透宇宙/01-学/讲透Agent/讲透AgentEco/sst_opencode/deepwiki/INDEX.md；图谱 meta.json。共 6 件。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）；源件内嵌的仓内源码锚（如 `processor.ts:35`）系原写手逐条回源核实，本页照抄未重验。转述声明：未重跑任何基准。
