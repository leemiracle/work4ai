# opencode 新人入门（ONBOARDING）

> 图谱基线：commit `031f82adc89e`（2026-05-29），2473 节点 / 6501 边 / 15 层 / 15 步 tour，fingerprints 1119 文件。
> 本文所有行号锚均经 `grep -n` / `cat -n` 现场核实；数字口径为现场计数，与图谱摘要不一致处以现场为准（见第八节勘误）。

## 一、一页总览

opencode 是 SST/Anomaly 团队的开源 AI coding agent（README.md:10 "The open source AI coding agent."，仓库 github.com/anomalyco/opencode）。技术形态三点定调：

- **TS + Bun monorepo**：`packageManager: "bun@1.3.14"`（package.json:7），workspaces 覆盖 `packages/*`、`packages/console/*`、`packages/stats/*`、`packages/sdk/js`、`packages/slack`（package.json:24-31）。运行时直跑 TS 源码，无编译产物（依赖包 exports 全部指向 `./src/*.ts`）。
- **Effect 生态**：全仓核心包构建在 effect `4.0.0-beta.66`（根 package.json catalog）之上——`Context.Service` + `Layer` 做依赖注入，`Effect.gen` 生成器做控制流。读懂 Effect 服务模式是读一切源码的前置技能。
- **版本锁定共同体**：主包/core/llm/sdk/http-recorder 全部 `1.15.12`（packages/opencode/package.json:3 等），workspace 内 `workspace:*` 互联，pnpm catalog 统一版本。

`packages/` 下共 22 个子包，本图谱收录 8 个核心包（opencode/core/llm/sdk/plugin/http-recorder/function）+ 根配置。**裁剪说明**：两轮裁掉界面外围包（ui/console/app/desktop/storybook/web/enterprise/slack 等 13 个）与外围资产（stats/sdks/specs/infra/github/perf/patches，见 .understandignore），TUI 之外的 UI 代码不在图谱内。

一句话定位：**opencode 主包是「会话引擎 + 工具系统 + HTTP 服务端 + TUI 终端界面」四合一的本地 agent 进程**，llm 是协议适配层，sdk/plugin 是对外集成面，http-recorder 是录像回放测试基建。

## 二、架构分层（15 层层序）

图谱 15 层自底向上， Dependency 方向大体是 L01→L02→L03→L04/L05/L06→L07→L08→…→L15：

| 层 | 名称 | 文件数 | 职责与代表锚 |
|---|---|---|---|
| L01 | 根配置与构建交付 | 96 | sst.config.ts、turbo.json、nix/、AGENTS.md 工程铁律（默认分支 `dev`，AGENTS.md:2） |
| L02 | core Effect 基础服务 | 116 | AppFileSystem（filesystem.ts 247 行）、Global（global.ts）、Schema 工具箱（schema.ts）、Log（util/log.ts） |
| L03 | opencode 公共基础 | 70 | index.ts yargs 23 子命令；Config 六源合并（config/config.ts 884 行）；InstanceState（effect/instance-state.ts） |
| L04 | 会话与 Agent 引擎 | 61 | Session 仓储（session/session.ts 1012 行）、message-v2.ts 12 种 Part（:352-365）、processor.ts 生成循环、Bus（bus/index.ts） |
| L05 | 工具系统 | 46 | Tool.define（tool/tool.ts:149）、registry 装配、edit.ts 九级 Replacer、lsp/webfetch/task/skill 等 18+ 工具 |
| L06 | Server HTTP API 层 | 79 | httpapi/api.ts 组装根（62 行）、errors.ts 21 个 TaggedError、Basic Auth 与 workspace 路由中间件（routes/ 下 63 文件） |
| L07 | LLM 协议适配层 | 54 | 五协议×provider 装配、route/client.ts 454 行四轴组合、route/auth.ts 156 行鉴权代数 |
| L08 | SDK 与扩展包 | 61 | sdk/js v1/v2 两代 hey-api、plugin 40+ 钩子（plugin/src/index.ts 334 行）、http-recorder、function |
| L09 | 集成协议与协同 | 53 | ACP（acp/runtime.ts + acp-next 重写线）、MCP 注册表（mcp/index.ts 981 行）、LSP（lsp/lsp.ts 507 行）、Sync 事件溯源 |
| L10 | 项目环境与安全 | 66 | Provider 装配（provider/provider.ts 1897 行）、permission（permission/index.ts 312 行）、storage（storage/db.ts） |
| L11 | CLI 命令入口 | 78 | bootstrap 实例上下文、effectCmd（cli/effect-cmd.ts）、23 个 yargs 子命令、run 非交互模式 |
| L12 | TUI 框架与组件 | 108 | app.tsx 应用根、keymap.tsx 键位栈（273 行）、dialog 族、Prompt 输入框（1812 行） |
| L13 | TUI 上下文与主题 | 53 | context/ 注入上下文（theme/sdk/sync/prompt）、33 个内置 JSON 主题（theme.tsx:89-123） |
| L14 | 迁移与规格文档 | 74 | drizzle 迁移 20 个（migration/）、specs/effect 蓝图（guide.md 247 行等四篇） |
| L15 | 测试与录像基线 | 124 | llm recorded-runner（40 枚 recordings）、server/cli/tool 集成测试、httpapi-exercise 类型层 |

依赖大势：**core（L02）是唯一被所有包踩的底座；opencode 主包（L03-L06, L09-L13）是体量主体；llm（L07）被 opencode 经 `LLMClientService` 消费（session/llm.ts:9）；sdk（L08）从 server 的 openapi 导出再生成，方向与源码相反。**

## 三、核心链路：一次 session 回合怎么走

**1. 入口分发**。`opencode` 命令进 packages/opencode/src/index.ts（yargs），23 个 `.command()` 挂载（index.ts:158 起）。每个命令经 `effectCmd`（cli/effect-cmd.ts）把 Effect 生成器适配成 yargs handler，注入项目实例上下文后统一经 AppRuntime 执行。

**2. 会话引擎**。回合驱动核心在 session/processor.ts：`Result = "compact" | "stop" | "continue"`（processor.ts:35）三态控制循环去向；`process(streamInput)`（processor.ts:780）内部 `llm.stream()`（:790）拉起流式生成，维护 toolcalls 映射（:74），每个 tool call 走 register/update/fail/settle 生命周期（:131-209）。消息落库 v2 事件+旧表双写（:215 起多处 `TODO(v2): Temporary dual-write` 是迁移期活标本）。

**3. LLM 路由**。session/llm.ts 定义 `@opencode/LLM` 服务（llm.ts:56），包装 `@ai-sdk` 的 `streamText`（llm.ts:6），依赖链声明 Auth/Config/Provider/Plugin/Permission/LLMClientService 七服务（llm.ts:61-69）。发请求在 packages/llm：`Route` 四轴组合——`protocol`/`endpoint`/`auth`/`transport`（route/client.ts:38-44）+ `framing` SSE 切帧（:191），`compile` 边界产出 prepared 传输流水线（:145）。**四轴复用是适配面收敛的关键**：openai-compatible-chat 整体复用 `OpenAIChat.protocol`，只换 route id、endpoint path 与 framing（protocols/openai-compatible-chat.ts:17-22）——接一家 OpenAI 兼容厂商不用 fork 协议。

**4. 工具执行**。工具统一经 `Tool.define`（tool/tool.ts:149）定义，包装层注入 Truncate 与 Agent 服务（tool.ts:158-166），执行自动 `Effect.withSpan("Tool.execute")`（:143）。registry.ts 装配 18+ 内置工具（registry.ts:1-25：plan/question/shell/edit/glob/grep/read/task/todo/webfetch/write/skill/websearch/repo_clone 等）+ 插件工具，按 agent 权限过滤。

**5. TUI 渲染**。终端界面是 opentui（Solid 风格响应式）。会话主页面 `routes/session/index.tsx`（2409 行，`export function Session()` 在 :183）订阅 part 流渲染，含 plan_enter/plan_exit 完成时自动切 agent 联动（:301-305）。输入框 `component/prompt/index.tsx`（1812 行）管理 extmark 分区高亮（:303-305 三个 styleId：file/agent/paste）与 `extmarkToPartIndex` 映射（:357）。TUI 经 SDK 上下文 SSE 事件流与服务端通信（context/sdk.tsx，退避重连 1s→30s、16ms 合批渲染）。

## 四、关键子系统

**edit.ts 替换引擎（全仓最精巧的工程）**。模型给的 oldString 常有空白/缩进/转义偏差，edit.ts 用**九级渐进 Replacer**（`grep -c "export const.*Replacer"` = 9）逐级降级：SimpleReplacer（edit.ts:240 精确子串）→ LineTrimmed（:244 行级 trim）→ BlockAnchor（:284 块锚定）→ WhitespaceNormalized（:419）→ IndentationFlexible（:463）→ EscapeNormalized（:491）→ TrimmedBoundary（:554）→ ContextAware（:580）→ MultiOccurrence（:540 兜底）。主循环 `replace()`（edit.ts:674）按序尝试（:681-691），每级产出候选 search 串，唯一命中才替换、多命中要更多上下文、全 miss 报精确匹配错误——把「模糊意图」渐进驯化为「可靠编辑」。

**permission 授权链**。`@opencode/Permission`（permission/index.ts）三级裁决：①ruleset 通配评估（`evaluate()`，:138）；②`ask()` 交互授权（:171）——用 `Deferred.Deferred<void, RejectedError | CorrectedError>`（:130）把 Effect 挂起等用户裁决；③结果持久化 PermissionTable（:151），`always` 被记忆。应答词表三个：`["once", "always", "reject"]`（:52）。UX 定性：授权是「挂起会话等人」的同步交互而非异步回调。

**cache-policy 三断点经济学**（packages/llm/src/cache-policy.ts）。默认 `"auto"` 在三处打缓存断点：**最后一个工具定义、最后一个 system part、最后一条 user message**（cache-policy.ts:18-21 `AUTO = { tools: true, system: true, messages: "latest-user-message" }`）。账写在注释里：Anthropic 5m-cache 写 1.25x、读 0.1x 基准价（:27-29），一次回合内多轮 tool 往返都命中前缀，默认开启稳赚。仅尊重 inline cache 标记的协议走这套（:42 `RESPECTS_INLINE_HINTS = ["anthropic-messages", "bedrock-converse"]`），OpenAI/Gemini 隐式缓存跳过。

**Effect 服务群（core 底座）**。代表件：AppFileSystem（core/filesystem.ts 247 行，补 isDir/readJson/ensureDir/findUp/globUp）；Flock 文件锁（core/util/flock.ts 358 行，global.ts:32 `Flock.setGlobal({ state })` 挂全局 state 目录）；memo-map（core/effect/memo-map.ts 全文 3 行，核心一句 `Layer.makeMemoMapUnsafe()`，:2——全应用共享 Layer 记忆化）；InstanceState（opencode/effect/instance-state.ts，按目录键 ScopedCache，disposer 联动失效）。Bus 把 subscribe 从惰性改 eager 修丢事件 race（bus/index.ts:41-46，注释指向 RACE 用例）。

**上下文续命**。overflow.ts：`COMPACTION_BUFFER = 20_000`（overflow.ts:6），reserved 取配置或 `min(20000, maxOutputTokens)`（:12-14），`usable()`（:8）/`isOverflow()`（:20，token 六源求和，:29-30）触发 compaction。

## 五、适配层生态：llm 包与录像基建

**协议×provider 解耦矩阵**。packages/llm/src/protocols/ 是线上协议实现（openai-chat、openai-responses、anthropic-messages、gemini、bedrock-converse 及 shared.ts 共享件），providers/ 是厂商装配（12 个厂商文件）。两抽象正交组合，新厂商通常只写一个 profile。

**openai-compatible 家族免 fork**。providers/openai-compatible-profile.ts 定义 9 家 profile（:6-16：baseten/cerebras/deepinfra/deepseek/fireworks/groq/openrouter/togetherai/xai，各只有 provider 名+baseURL 两字段）；`define()` 工厂（openai-compatible.ts:38-52）统一走 `OpenAICompatibleChat.route.with(...)`。于是 `deepseek`（openai-compatible.ts:62）与 `togetherai`（:65）各一行完成接入——协议本体零 fork，是第三节「四轴复用」的量产形态。

**overflow 报错识别（19 条正则）**。厂商超限报错文案五花八门，packages/opencode/src/provider/error.ts 的 `OVERFLOW_PATTERNS` 用 19 条正则统一识别（error.ts:24-44，逐条注释厂商标注：Anthropic :25、Bedrock :26、OpenAI :27、Gemini :28、xAI :29、Groq :30、OpenRouter/DeepSeek/vLLM 共用 :31、Copilot :32、llama.cpp :33、LM Studio :34、MiniMax :35、Kimi :36、generic :37、HTTP 413 :38、vLLM :39-40、Ollama :41、Mistral :42、z.ai :43）；「400/413 (no body)」兜底正则再覆盖 Cerebras/Mistral 空响应体（:61）。改编自 badlogic/pi-mono（:22-23 出处）。识别为 `context_overflow` 后触发第四节 compaction 续命。

**http-recorder 录像回放**。Cassette 抽象（schema.ts:60-61 `CassetteSchema` 带 `version: Schema.Literal(1)`）快照 Request/Response/Http/WebSocket 交互；cassette.ts 提供 `hasCassetteSync`（:41）与 fileSystem（:61）/memory（:136）双实现。llm 测试经 recorded-test.ts 回放 fixtures/recordings/ 磁带做协议回归——共 40 枚（11 个子目录），覆盖协议×场景与 cache/overflow 专项。录像命名经历世代更迭（标题式→id 派生式），遗留磁带已不被回放（见第八节）。

## 六、数据与契约

**workspace 平铺导出**。核心包不走构建：packages/core 与 packages/opencode 的 exports 都是 `{ "./*": "./src/*.ts" }`（两包 package.json exports 字段），`@opencode-ai/core/xxx` 子路径 import 直映射 `src/xxx.ts` 源码。core 无顶层 index barrel——直接造成 understand scanner 成片盲区（见第八节）。

**条件导入双运行时**。opencode 主包 imports 声明 `#db`/`#pty` 内部通道（packages/opencode/package.json imports 字段）：`#db` 按 bun/node 条件解析到 `src/storage/db.bun.ts` / `db.node.ts`，`#pty` 对应 `src/pty/pty.bun.ts` / `pty.node.ts`（default 落 bun）。SQLite 经 storage/db.ts 的 WAL/busy_timeout/cache_size 五 PRAGMA 调优 + drizzle journal 迁移。

**SDK 嵌套布局**。sdk 包在 `packages/sdk/js`（root package.json:29 workspaces 显式列名）而非 packages/sdk 根；v1 生成物在 `src/gen/`（client.gen.ts/sdk.gen.ts/types.gen.ts），v2 在 `src/v2/`——hey-api 两代并存，v2 现役（sdk/js/src/v2/index.ts barrel + createOpencode 组装）。

**迁移链与 session_entry 两周改名史**。packages/opencode/migration/ 共 20 个 drizzle 迁移目录（2026-01-27 初始 `familiar_lady_ursula` 建七表，migration.sql:1-75）。`session_entry` 生涯恰好两周：04-13 `chief_energizer` 创建（migration.sql:1），04-27 `slow_nightmare` 改名 `session_message`（建新表 :1-8、`DROP TABLE session_entry` :17——无数据搬运 INSERT，弃旧建新）。迁移目录名是 Slug.create 随机产物，时间线看目录前缀时间戳。

## 七、新人路线（按 15 步 tour 分三档）

**第一档 · 建立地图（tour 01-05）**：根配置与 README → core 四件套（filesystem/global/schema/provider，掌握 Context.Service+Layer 注入语法）→ index.ts 命令分发与 config.ts（884 行）六源配置 → 会话引擎（session/processor/schema + bus）→ 上下文治理（overflow/compaction/prompt）。

**第二档 · 深入机制（tour 06-11）**：agent.ts 注册 + explore/scout 人格 → 工具系统（tool → registry → read → **edit.ts 九级 Replacer 必精读** → apply_patch）→ server 层（api.ts + openapi 对照）→ llm 适配矩阵（协议×provider + route/client.ts 四轴）→ 环境与安全（provider.ts 1897 行 / permission / storage）→ 外部协议（acp 被 Zed 驱动 + mcp 981 行 + lsp）。

**第三档 · 生态与质量（tour 12-15）**：sdk v2 门面 + plugin 40+ 钩子 + cassette → CLI 三入口（run.ts 脚本化 `--format json` / serve.ts 无头）→ TUI 主战场（app → keymap → **prompt/index.tsx 1812 行** → routes/session 2409 行）→ 收尾（theme.tsx 33 主题、specs/effect 蓝图、recorded-runner、migration 时间线）。

调试配套：`bun run --cwd packages/opencode test`（30s 超时）跑单测；HTTP API 改动过 `script/httpapi-exercise.ts` 三模式门禁（coverage/auth/effect，见 package.json scripts）。

## 八、坑与勘误（分析期发现）

**死资产三枚（零消费者 .txt）**：
- `packages/opencode/src/session/prompt/copilot-gpt-5.txt`——全 src 无 import；system.ts 的 provider() 对 copilot-gpt-5 类 id 走通用 gpt 分支选 gpt.txt，永不选中（Copilot 适配草稿遗留）；
- `packages/opencode/src/session/prompt/plan-reminder-anthropic.txt`——与上者同为本目录仅有的两个零消费者文件；
- `packages/opencode/src/tool/plan-enter.txt`——plan.ts 现只定义 PlanExitTool、只导入 plan-exit.txt（tool/plan.ts:10），plan-enter.txt 是孤儿；**但 `plan_enter` 权限名硬残留三处**：agent.ts:114（`plan_enter: "deny"`）、agent.ts:138、cli/cmd/run.ts:379，TUI 侧 session/index.tsx:302 还在按 `part.tool === "plan_enter"` 切 agent——别误以为该工具仍存在。

**开发者本机路径两处（/home/thdxr）**：packages/opencode/drizzle.config.ts:8 `url: "/home/thdxr/.local/share/opencode/opencode.db"`（生成迁移的工作机配置）；第二处 packages/opencode/script/trace-imports.ts:5 `BASE_DIR = "/home/thdxr/dev/projects/anomalyco/opencode/packages/opencode"`。自己机器上跑 drizzle-kit/trace-imports 前须先改。

**nix 文件名不匹配**：nix/opencode.nix:14 写 `callPackage ./node-modules.nix`（连字符），磁盘实际是 `nix/node_modules.nix`（下划线，`ls nix/node-modules.nix` 报不存在）——默认实参直接求值路径错误。

**specs 文档陈旧引用**：specs/effect/error-boundaries-plan.md:142 引用 `src/session/event-error.ts`，该文件当前不存在；facades.md 记录 makeRuntime 门面拆除仅剩两处（facades.md:196-197：`src/npm/index.ts` 的 Npm 与 `src/cli/cmd/tui/config/tui.ts` 的 TuiConfig），读 specs 要对照源码现状。

**录像磁带 23 枚遗留（现场计数）**：recordings/ 40 枚中 23 枚因命名世代错位不再被回放——golden 现行磁带 id 由「目标名 kebab+scenario id」派生（如 openai-chat-gpt-4o-mini-tool-loop、openai-responses-gpt-5-5-{text,tool-call,tool-loop}），04-28/05-06 旧磁带是标题式命名（streams-* / drives-a-tool-loop-end-to-end）或缺协议前缀，`hasCassetteSync`（http-recorder/src/cassette.ts:41）判负即跳过。**不是死数据而是待重录的活契约**。

**workspace 平铺桶导出 scanner 全盲**：core 无 index barrel、exports 平铺映射 scanner 解析不了——仅 opencode/src 内 `from "@opencode-ai/core/..."` 就 427 条（grep 现场计数），全靠分析 worker 的 AST 重扫补边。增量分析或换工具时这是最大系统性盲区。

**数字口径勘误（图谱摘要 vs 现场计数）**：edit.ts Replacer 图谱称「十个」，现场 `grep -c "export const.*Replacer"` = **9**；主题图谱称 34 个，DEFAULT_THEMES（theme.tsx:89-123）现场数 = **33**；L06 摘要称 64 个 route 文件，`find routes/ -name "*.ts"` = **63**。附：`packages/opencode/git` 是 0 字节空标记文件（无引用的打包残留）。

**给新人的三句话**：①默认分支是 `dev` 不是 main（AGENTS.md:2-3）；②新代码按 specs/effect/guide.md「一服务一模块 + AppRuntime」形态写；③改动前跑 typecheck（tsgo）与 `bun test`，HTTP API 改动过 httpapi-exercise 三模式门禁。
