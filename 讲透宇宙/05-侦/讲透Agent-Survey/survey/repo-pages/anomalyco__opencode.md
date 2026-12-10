# anomalyco/opencode（仓一页）

> ★ 226512 · 深度 A · 图谱 3688 节点／8395 边 · 知识层 60 页 · 克隆 symlink
> **一句话定位**：sst/opencode 的产品化 fork——十周分化窗内把"单进程 coding agent"重构为"协议分层的多代际产品平台"：schema/protocol/server 独立成包、V1/V2 双轨并存、Effect 类型级装配（onboarding/ONBOARDING.md L7、L19）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **fork 差异真 diff 实证**：与上游 sst/opencode@031f82a 逐包比对，+1139 ts/11 新包/session SQL 表移入 core/acp-next 收敛为 acp/——新包数已回源码核（12-10）：与上游 packages/ 逐目录比对得 11，取 README（README.md L22；onboarding/ONBOARDING.md L15）。
- **LayerNode 类型级 DAG**（effect/layer-node.ts 333 行，上游无）：把 Effect Layer 从"运行时组合"升级为"可静态推理的装配图"，是 fork 最核心的架构语言（onboarding/ONBOARDING.md L63）。
- **自研 llm 协议栈替代 Vercel AI SDK**：@opencode-ai/llm 依赖仅 5 项、零 @ai-sdk；native 优先+ai-sdk 兜底（onboarding/ONBOARDING.md L13、L55）。
- **V1/V2 双轨五处活标本**：V2 自命名空间重导出（core 166 处）/v1 config 迁移层 17 文件/SDK 双代/38 个可重写迁移树/auth 双轨——换代中期的架构考古现场（onboarding/ONBOARDING.md L75-L87）。
- **直接为国产模型生态做的适配**：GLM-5.2 三拼写变体识别（transform.ts:725），测试面覆盖 zai-org/zai-coding-plan 等五种 provider 前缀（onboarding/ONBOARDING.md L73）。

## 2 · 关键机制
- **Route 四轴组合**：原生栈 route/client.ts 定义 Route=Protocol×Endpoint×Auth×Transport(或 Framing) 不可变组合，compile 产出 prepared 传输流水线；六种线协议中 openai-compatible-chat 整链复用 OpenAIChat.protocol 仅改 route id（onboarding/ONBOARDING.md L55）。
- **schema 事件内核 29 域**：独立 schema 包是新契约层，event-manifest.ts 聚合 29 个域的事件 Definitions 为单一 Manifest；core/src/event.ts（638 行）据此实现 PubSub+SQLite 双通道（onboarding/ONBOARDING.md L69）。
- **protocol v2 61 端点**：17 个路由组，grep HttpApiEndpoint 分方法统计=61 端点（5 delete+33 get+1 patch+21 post+1 put）；session 组独占 17 端点覆盖全生命周期（含 durable admit/revert 三步/events SSE）（onboarding/ONBOARDING.md L71）。
- **V2 会话引擎两层协作**：core 领域层 runner/llm.ts（文件头 43-91 行带勾选框设计清单，"保持编排角色不重建巨石"）+opencode 产品层 prompt.ts（1631 行）四入口 Input Schema；processor.ts Result 三态 "compact"/"stop"/"continue"+DOOM_LOOP_THRESHOLD=3 熔断（同名工具+JSON.stringify 相等输入连续三次）（onboarding/ONBOARDING.md L52-L53）。
- **location-services 位置级服务全集**：locationServices=LayerNode.group 汇聚 36 个服务 node（现场计数；图谱摘要 37 属约数），buildLocationServiceMap 为每个 Location.Ref 实例化整套服务——多位置工作区服务隔离（onboarding/ONBOARDING.md L65）。
- **迁移树可重写**：migration/ 38 个迁移动态 import；引擎三分支（空库走全量基线/已有 session 表走增量/非空无表 die）；applyOnly 兼容旧 Drizzle 日记一次性播种（onboarding/ONBOARDING.md L85）。
- **beta.ts 自举管线**：opencode 用 opencode/gpt-5.3-codex 修自己的合并冲突；build.ts 三道生成后补丁未命中即 throw 防漂移（README.md L32）。

## 3 · 已知问题与边界
- **scanner @opencode-ai/* 全盲**：importMap 691/1286 非空但 @opencode-ai 目标=0——AST 重扫是唯一可靠来源；7 包 `./*` 通配 exports 直通 src 也是静态分析盲区（README.md #1 L28；onboarding/ONBOARDING.md L91）。
- **死资产四枚全被 fork 继承**（跨仓血缘）：copilot-gpt-5.txt 零引用/plan-reminder-anthropic.txt 硬编码 aidencline 路径渡十周海/plan-enter.txt 死但 plan_enter 权限名活/dfdf=worktree 落盘事故备注（README 口径，ONBOARDING L118 另说并存）（README.md #2 L29）。
- **口径漂移八处**：新包数 README 作 11、ONBOARDING 作 12（已裁决取 11：后者多算上游已有的 effect-drizzle-sqlite、script，漏了 tui）/+795→+1139/29→28 域/cache_control 6→8 等（README.md #3 L30；onboarding/ONBOARDING.md L15）。
- **#db 死配置**：packages/opencode/package.json:25 的 #db 条件导入映射目标不存在+零引用（README.md #4 L31）。
- **图谱收录口径**：仅 13 个 workspace 包 1286 文件，UI/TUI/Desktop 外围包不在图谱内，读界面代码须直接进源码（onboarding/ONBOARDING.md L17）。
- **DeepWiki 页数两口径**：INDEX 头自述「结构 49 页」，REPOS.tsv dw_pages=60，引言块采后者（讲透宇宙/05-侦/讲透AI-10K/anomalyco__opencode/deepwiki/INDEX.md L4）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透Understand队列/opencode-anomalyco/onboarding/ONBOARDING.md（8 节+差异速查附录 51 锚，16 步 tour 三档） |
| fork 增量与上游对照 | 同目录 explain/01-fork增量总览.md、README.md「fork 差异实证」节 |
| 类型级 DAG | 同目录 explain/02-LayerNode类型级DAG.md |
| LLM 协议层 | 同目录 explain/04-llm自研协议层.md、05-protocol-v2与HttpApi.md |
| 可复用模式 | 同目录 CAPABILITY.md（22 条 a6/b4/c3/d4/e5；上游同源资产在上游仓卡内萃取） |
| 章节全貌 | 讲透宇宙/05-侦/讲透AI-10K/anomalyco__opencode/deepwiki/INDEX.md |
| 图谱元信息 | /usr-data/data2/repos/agent-repos/repo/agent/product/opencode/.understand-anything/meta.json（commit 1ec6bdc8、1286 文件） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：讲透宇宙/05-侦/讲透Understand队列/opencode-anomalyco/{README.md、onboarding/ONBOARDING.md、CAPABILITY.md}；讲透宇宙/05-侦/讲透AI-10K/anomalyco__opencode/deepwiki/INDEX.md；图谱 meta.json。共 5 件。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）；源件内嵌的仓内源码锚（如 `layer-node.ts`、`transform.ts:725`）系原写手逐条回源核实，本页照抄未重验。转述声明：未重跑任何基准。
