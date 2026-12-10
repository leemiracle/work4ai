# badlogic/pi-mono 系统架构审计报告

> 审计对象：`/usr-data/data2/repos/agent-repos/badlogic/pi-mono` @ `db7971285`（2026-11-26 02:40:06 UTC，Mario Zechner，"Merge remote-tracking branch 'origin/main' into p3-skeleton-merge"）
> 克隆来源：`origin = https://gh-proxy.com/https://github.com/badlogic/pi-mono.git`（镜像壳剥除后 = `github.com/badlogic/pi-mono`）
> 审计框架：`audits/DISPATCH-AUDIT.md`（D1-D14）；审计日期 2026-11-26；方法 = 只读源码 + 仓内 docs/ 对照，不联网、不构建、不跑测试。
> 成稿状态：五节与速查表全部完成（按节增量落盘）。锚点写法 `相对路径:行号`，以仓根为基准；**省略前缀的短路径约定**（全表后的说明同此）：`docs/*`、`examples/*` 在 `packages/coding-agent/` 下；`tools/*` 在 `packages/coding-agent/src/core/tools/`；`remote-catalog-provider.ts`、`virtual-models.ts`、`settings-defaults.ts`、`agent-session.ts`、`resource-loader.ts`、`compaction.ts` 在 `packages/coding-agent/src/core/`；`main.ts` 在 `packages/coding-agent/src/`；`rpc-mode.ts` 在 `packages/coding-agent/src/modes/rpc/`；`agent.ts`、`agent-loop.ts`、`types.ts` 在 `packages/agent/src/`；书页 `(书名 p.N)` 取自 `DISPATCH-AUDIT.md` 速查表，仅作维度定位。
> 审计边界：只读源码与仓内文档；未联网、未安装、未构建、未跑测试。未读到的内容在正文标“未核实/未覆盖”，清单见文末。

## 1. 项目画像

> 状态：已完成。本节锚点均已打开文件核实（HEAD db7971285）。

**一句话定位**：Pi 是“极简、可扩展、可据为己有”的 agent harness（`README.md:15` “Pi is a minimal, extensible agent harness that you can make your own.”）——内核只做模型调用循环与工具执行，子 agent、plan mode、权限审批等一律不内置（`README.md:19` “skips features like sub-agents and plan mode”），交给扩展、skills 与 packages。

**组织归属**：本地克隆 origin 为 `github.com/badlogic/pi-mono`，但仓内权威链接全部指向新家：`packages/coding-agent/package.json:91` 的 repository 是 `git+https://github.com/earendil-works/pi.git`，npm scope 为 `@earendil-works/*`，CHANGELOG 的 issue/PR 链接（`packages/coding-agent/CHANGELOG.md:12`）、`SECURITY.md:29` 的 security@earendil.com、`CONTRIBUTING.md:101-102` 的 “Earendil uses RFCs” 口径一致。结论：克隆用的是旧地址/旧名（badlogic = 作者 Mario Zechner 的 GitHub 账号），项目现居 `earendil-works/pi`；离线无法验证 GitHub 301 重定向，此为高置信推断。`LICENSE:3` 署名 “Copyright (c) 2025 Mario Zechner”。`git shortlog -sn --all`：Mario Zechner 4710 / Armin Ronacher 1227 / David Brailovsky 454 / Christian Klotz 311，共 8324 次提交——首选作者占 56.6%，bus factor 偏低（见 §4）。`.husky/pre-commit:20` 残留注释 “apps/ exists only in pi-private.”，说明公开仓与一个私有仓（pi-private）同源，公开仓的 `apps/` 是其子集。

**架构速览**：12 个包 lockstep 在 1.6.1（根 `package.json:43-45` 的 `version:patch|minor|major` 脚本调 `scripts/sync-versions.js` 统一升版），按各包 `package.json` 的依赖可分成两条几乎独立的栈，共用 `schema`/`telemetry`/`ai`/`codemode` 四个底座：

```mermaid
graph TD
  TELE[telemetry] ; SCHEMA[schema]
  AI[ai] --> SCHEMA & TELE
  AGENT[agent / pi-agent-core] --> AI & SCHEMA
  CA[coding-agent<br/>CLI: pi] --> AGENT & AI & TUI & CM & MCP
  TUI[tui] ; CM[codemode] ; MCP[mcp]
  CHORD[chord<br/>跨进程对象运行时] --> SCHEMA & TELE
  DUR[durable<br/>持久 harness] --> CHORD & AI & CM & SCHEMA & TELE
  ENV[env<br/>SSH 远程执行] --> CHORD & DUR
  P2[apps/p2] --> CHORD & AI & CM & DUR & ENV & MCP & SCHEMA & TELE & TUI
  P3[apps/p3<br/>Pi Roam] --> CHORD & AI & DUR & SCHEMA & TELE
  EVALS[evals] --> AI & CA
```

三条结构性事实（锚 = 各包 `package.json` 的 `dependencies`）：① CLI 栈（`agent` → `coding-agent`）不依赖 `chord`/`durable`（`packages/coding-agent/package.json:44-48` 只依赖 agent-core/ai/codemode/mcp/tui）；应用栈（`chord` → `durable` → `env` → `apps/p2`、`apps/p3`）不依赖 `agent-core`/`coding-agent`（`packages/durable/package.json:167-171`、`apps/p3/package.json:57-65`），唯一跨界是 `evals`（private）以 devDependencies 同时依赖 `ai` 与 `coding-agent`（`packages/evals/package.json:4,14-16`）。② `agent` 内核只依赖 `ai`+`schema`（`packages/agent/package.json:26-27`）；`codemode`/`mcp`/`tui`/`schema`/`telemetry` 零内部依赖，可单独取用。③ 根 `package.json:15` 的 build 顺序 telemetry→schema→chord→tui→codemode→mcp→ai→durable→env→agent→coding-agent 与上述依赖方向一致。

**技术栈**：纯 TypeScript（erasable 子集，Node strip-only 直跑源码，`AGENTS.md:28`），ESM，Node >= 22.19（根 `package.json:70-72`）；不依赖框架——TUI 自研差分渲染（`packages/tui`），JSON Schema 校验自研且不用 eval（`packages/schema`），MCP 客户端自研、不依赖官方 SDK（`packages/mcp/README.md:3`）。运行时外部依赖很轻：`agent`/`schema`/`telemetry`/`env` 零外部依赖，`tui` 3 个，`codemode` 1 个（quickjs-wasi 3.6.2），`mcp` 1 个（cross-spawn），`durable` 2 个，`chord` 0 个（esbuild/react/ws 为可选 peer），`ai` 9 个（各厂商官方 SDK + 代理库），`coding-agent` 17 个（`packages/coding-agent/package.json:49-65`）。工具链：TypeScript 7.0.2 + Biome 2.3.5 + husky 9.1.7（根 `package.json:61-68`）、vitest、esbuild、Bun 单文件二进制（`packages/coding-agent/package.json:35`）、Rust（`packages/env/daemon`）、Swift（`apps/p2-mac`）、Nix。

**体量**（`.ts` 文件数 总/源/测 + `.ts` 总行数，`find` + `wc` 实测）：

| 包 | .ts 总/源/测 | .ts 行数 | 角色 |
|---|---||---|---|
| agent | 17 / 6 / 8 | 7,128 | 内核循环（`src/` 仅 6 文件） |
| ai | 483 / 215 / 206 | 86,322 | 43 provider 统一 API |
| schema | 63 / 43 / 19 | 8,812 | 无 eval 的 JSON Schema |
| telemetry | 16 / 8 / 8 | 2,703 | 遥测契约 |
| codemode | 28 / 17 / 8 | 5,288 | QuickJS 沙箱 JS |
| mcp | 49 / 30 / 18 | 8,508 | MCP 客户端 |
| tui | 106 / 47 / 59 | 42,447 | 终端 UI |
| coding-agent | 763 / 267 / 392 | 178,895 | 产品本体 CLI |
| chord | 901 / 320 / 580 | 181,438 | 跨进程对象运行时 |
| durable | 289 / 103 / 178 | 99,592 | 持久 harness（实验） |
| env | 22 / 9 / 12 | 4,561 | SSH 远程执行 |
| evals | 24 / 5 / 6 | 3,449 | 文档 uplift 评测 |
| apps/p2 | 767 / 188 / 273 | 141,185 | private 应用 |
| apps/p3 | 146 / 18 / 27 | 24,777 | “one Pi per person” |

规模悬殊的原因：`coding-agent` 是产品本体（交互模式 `src/modes/interactive/interactive-mode.ts` 7,408 行，会话/扩展/包管理/设置各数千行）；`chord` 是一套独立的应用运行时（对象契约/文档存储/插件热重载/HTTP/workers/Web+TUI 客户端，`packages/chord/README.md:3-10`），测试占 64%；`ai` 的 215 个源文件对应 43 个 provider 的 API 适配与 OAuth；`agent` 6 个源文件就是整个内核；`evals` 只是 vitest-evals 胶水。

**版本与成熟度信号**：首提交 2025-08-09；`coding-agent` CHANGELOG 记 295 个版本（0.10.0@2025-11-25 → 1.6.1@2026-11-25），`ai` 221、`tui` 207、`agent` 206——约每日一版的节奏；应用栈是近一个多月新起的：`chord` 8 个版本（1.2.0@2026-10-12 起）、`durable` 14（1.0.0@2026-10-01 起）、`env` 10、`schema` 5（1.5.0@2026-11-02 起）。`packages/durable/README.md:3` 自标 “**Experimental.** The API changes without notice between releases.”；`apps/p2` 0.0.3、`apps/p3` 0.0.1 均为 private。贡献门槛很高：新贡献者 issue/PR 默认自动关闭（`README.md:11`、`CONTRIBUTING.md:23`），靠维护者回 `lgtmi`/`lgtm` 晋升（`CONTRIBUTING.md:31-34`）；“Using AI to write code is fine. Submitting AI-generated slop without understanding it is not.”（`CONTRIBUTING.md:17`）；外部贡献者不得改 CHANGELOG（`CONTRIBUTING.md:69`）；“Human review remains the final gate.”（`CONTRIBUTING.md:93`）。

**文档漂移（画像部分，全量见 §2 末）**：① `README.md:76-84` 包表只列 7 个包，缺 codemode/env/mcp/schema/evals；② `README.md:172` 称 “Internal workspace packages remain version-ranged”，源码为精确版本 `1.6.1`（`packages/coding-agent/package.json:44-48`，`AGENTS.md:69` 亦明令 “including internal workspace deps, stay pinned to exact versions”）；③ `.gitattributes:13` 仍含 `packages/agent/docs/**/*.diff -whitespace`，该目录不存在。

**任务书导航勘误**：`packages/ai` 下 `oauth`/`bedrock-provider`/`cache-warming`/`model-catalog`/`telemetry` 是文件而非目录（`src/oauth.ts`、`src/bedrock-provider.ts`、`src/cache-warming.ts`、`src/model-catalog.ts`、`src/telemetry.ts`），OAuth 实现在 `src/auth/oauth/`（13 文件）；`src/compat/` 只有 `extension-oauth-types.ts`，compat 主体是 `src/compat.ts`；coding-agent 的内置扩展在 `src/extensions/`（codemode/mcp/llama/tool-search），`src/core/extensions/` 只有 loader/runner/types 三个文件。

## 2. 优缺点分析（D1-D14）

> 状态：已完成。本节锚点均已打开文件核实（HEAD db7971285）。每维标题后的括号是 `DISPATCH-AUDIT.md` 速查表给出的对照书页，仅用于维度定位，不替该书作论断。D9 本项目不涉及，标“未覆盖”。

### D1 定位与边界（对照 retail p.360）

- **选择**：只做 harness 内核——“minimal, extensible agent harness that you can make your own”（`README.md:15`），明确不内置 sub-agents 与 plan mode（`README.md:19`），功能靠扩展、skills、prompt templates、themes 与 packages（`README.md:17`）。内核 `packages/agent/src/` 仅 6 个文件（`agent-loop.ts` 952 行、`agent.ts` 623 行、`types.ts` 551 行）。
- **判断**：优势在边界干净带来的可审计性——整个循环一屏能读完，所有扩展点收敛为 `AgentContext` 上的钩子（`packages/agent/src/agent-loop.ts:47-70`）。偏差在于默认能力面窄：四个工具（`packages/coding-agent/src/core/system-prompt.ts:64`）、无审批、无子 agent，“Claude Code 式体验”要靠装包拼出来。风险是安全边界同样“不内置”，最难的判断被交给了使用者（见 D8）。

### D2 模型层（对照 building p.415）

- **选择**：`packages/ai` 把 43 个 provider 收敛为一个 stream API，契约是“不抛错，失败写进 `stopReason`”（`packages/agent/src/types.ts:27-32`），循环因此没有 try/catch 分叉。模型目录数据驱动：`catalog/generate.ts` 生成 `models.generated.ts`，禁止手改（`AGENTS.md:32`）；运行时再叠一层 pi.dev 远程目录，按 etag 重验证、4 小时刷新窗口（`packages/coding-agent/src/core/remote-catalog-provider.ts:14-16,144-156`），仅 `PI_OFFLINE` 未设时联网（`packages/coding-agent/src/core/model-runtime.ts:248`）；OpenRouter 走按用户 key 个性化的目录（`model-runtime.ts:232-239`，`remote-catalog-provider.ts:204-247`）。凭据三级：OAuth（刷新在凭据存储锁内做双检，`packages/ai/src/auth/resolve.ts:105-110`）、环境变量（`packages/ai/src/env-api-keys.ts:73-129`）、落盘 `auth.json`（`packages/coding-agent/src/core/auth-storage.ts:64`，mode 0o600，`:37`）。另有一层 virtual models：目录项按请求路由到物理模型，router 可带状态（`packages/coding-agent/src/core/virtual-models.ts:1-11,84-101`），路由原因区分 user/continuation/retry/direct（`:50`）。
- **判断**：模型可换性是本项目最强的一面——换 provider 不动循环，新增 provider 有仓内 checklist（`.pi/skills/add-llm-provider.md`，56 行）。风险三条：①目录“发布后仍变”，`packages/ai/catalog/README.md:45-51` 明言新目录必须兼容已发行版代码，这同时意味着本地可见的模型列表/限价由远端决定，受控环境必须显式 `--offline`；②凭据是明文 JSON 而非 OS keychain，且 bash 子进程继承完整环境（见 D4/D8）；③默认向 OpenRouter/NVIDIA NIM/OpenCode 发 pi 归因头（`packages/ai/src/utils/identity.ts:24,111-117`），随 install telemetry 开关（`packages/coding-agent/src/core/client-identity.ts:10-16`）。

### D3 Loop / Harness（对照 building p.88-89、p.410；claude-code p.138-140）

- **选择**：单文件状态机 `runLoop`（`packages/agent/src/agent-loop.ts:172-330`）：取 steering 队列（`:185`）→ `prepareNextTurn`（`:195-217`）→ 工具声明变更做成增量 diff（`:220-225`）→ `prepareRequest`（`:228-248`）→ 流式输出 → `error/aborted` 则记 `lastCompletedTurn` 直接收尾（`:254-265`）→ `length` 截断时让整批工具调用失败而不执行（`:273-279`）→ `finishTurn`（`:289-303`）→ follow-up 队列（`:311-323`）。状态是 `AgentState`（`packages/agent/src/types.ts:382-421`，systemPrompt 只读）加两条 `PendingMessageQueue`（`packages/agent/src/agent.ts:149-180`；`steer`/`followUp` 在 `:308-315`）。请求前的 `transformContext`/`convertToLlm`/`getApiKey` 钩子在 `agent-loop.ts:399-410`。
- **判断**：952 行里放进了不少成熟 harness 才有的细节：steering（本轮工具跑完前插话）与 follow-up（本该停下时再跑一轮）语义分离；工具增删只发 diff 段；`length` 守卫避免执行被截断的参数；`terminate` 仅当整批全置位才早停（`:690-692`）；串行/并行按工具声明选择（`:518-533`）。偏差是内核零重试、零压缩、零持久化——`error` 即结束循环；重试（默认 3 次、基延迟 2000ms）与溢出恢复全在 coding-agent 层（`packages/coding-agent/src/core/settings-defaults.ts:18-26`；`packages/coding-agent/src/core/agent-session.ts:3100-3121,3921-3972`）。分层本身清晰，但直接用 `pi-agent-core` 的下游要自己补这三件事。

### D4 工具层（对照 claude-code p.138、p.140、p.301-302）

- **选择**：默认四个工具（`packages/coding-agent/src/core/tools/index.ts:164-171`），另有只读集（`:173-180`）。bash 工具直接 `spawn` shell（`packages/coding-agent/src/core/tools/bash.ts:130-136`），无默认超时（`bash.ts:41`），子进程环境是先剥 `PI_*` 再按设置回填的完整继承（`bash.ts:226-245`）；执行面抽象为 `BashOperations`，可替换成远程执行（`bash.ts:79-98`）；非零退出记 `isError`（`bash.ts:447-454`）。
- **判断**：优势是工具少而正交，`BashOperations` 让“远程/沙箱执行”成为可插拔点而非重写。风险有两处：无默认超时意味着一条 `sleep infinity` 就能挂住会话；继承环境意味着任何能跑 bash 的提示注入都能读到 API key——这是 Lethal Trifecta 的两个角，第三个角（不可信内容进上下文）由 AGENTS.md 加载补齐（见 D8）。

### D5 记忆与会话持久化（对照 langchain p.600）

- **选择**：会话是 JSONL 树（`packages/coding-agent/docs/session-format.md:3`），每条 entry 带 `id`/`parentId`，当前为 v3（`:26-30`）；条目类型含 `compaction`（带 `firstKeptEntryId`）、`branch_summary`、`context_edit`、`custom` 等（`:99-207`）。迁移是显式脚本 `packages/coding-agent/src/migrations.ts`：`auth.json` 迁移（`:21-73`）、v0.30.0 会话位置 bug 迁移（`:75-131`）、commands→prompts（`:137-155`）、tools→bin（`:177-216`）、弃用目录告警（`:222-252`）。压缩：阈值 `contextTokens > contextWindow - reserveTokens(16384)`，保留最近 20000 tokens（`packages/coding-agent/src/core/compaction/compaction.ts:126-130`）；token 估算优先用上一条 assistant 消息的 usage，否则 chars/4（`:196-203,294-298`）；压缩时旧工具结果截到 2000 字符（`packages/coding-agent/src/core/compaction/utils.ts:95`）；溢出时自动“压缩并重试一次”（`agent-session.ts:3100-3121`）。
- **判断**：优势是树形会话天然支持 fork/分支摘要，迁移脚本化而非隐式兼容。风险：chars/4 的注释自称“conservative (overestimates tokens)”（`compaction.ts:294-298`）只对英文成立，对 CJK 是低估，中文用户会更常触发溢出重试。跨会话长期记忆：本次未发现内置实现，标“未覆盖”。

### D6 规划分解（对照 codex-cli p.797、p.801）

- **选择**：不内置 plan mode；提供 664 行示例扩展（`packages/coding-agent/examples/extensions/README.md:52`）。
- **判断**：偏差——规划靠用户自装或让 Pi 现场写，示例的维护优先级低于主仓。

### D7 多 agent（对照 mesh p.165-166；theories p.115）

- **选择**：子 agent 是示例扩展（1,258 行，`examples/extensions/README.md:45`），非一等公民（`README.md:19`）。内核层唯一的“嵌套”支持是工具内调工具：`runToolCall` 让嵌套调用同样过 `beforeToolCall/afterToolCall`（`packages/agent/src/agent-loop.ts:804-808`），事件带 `parentToolCallId`（`packages/coding-agent/src/core/agent-session.ts:722,737`）。应用栈的 `chord` 是跨进程对象运行时（`packages/chord/README.md:3`），能承载多进程协作，但未被 CLI 依赖（§1 依赖图）。
- **判断**：偏差——需要编排的团队要自建；`chord` 有能力但属于另一条产品线（p2/p3）。

### D8 安全与权限（对照 security p.27、p.42-43；mesh p.296-297；building p.359-361；theories p.407）

- **选择**：文档自述“无内置权限系统，以启动它的用户与进程权限运行”（`README.md:90`）、“不会在每次工具调用前请求审批”（`packages/coding-agent/docs/security.md:3`）、“the Pi coding agent intentionally does not have a sandbox”（`SECURITY.md:50`）。**强制点在 prompt 之外**：内核只暴露 `beforeToolCall` 钩子，返回 `{block, reason, terminate}`（`packages/agent/src/types.ts:66-74`；`agent-loop.ts:737-765`）；coding-agent 把它接到扩展事件 `tool_call` 上，**没有任何扩展注册处理器时直接放行**（`packages/coding-agent/src/core/agent-session.ts:728-730`）；处理器一旦存在，其抛错会被 rethrow 并在循环里被 catch 成错误结果、工具不执行（`agent-session.ts:740-745`；`packages/agent/src/agent-loop.ts:772-778`），即有处理器时 fail-closed、无处理器时 fail-open。审批 UI 也在扩展层（示例 `packages/coding-agent/examples/extensions/permission-gate.ts:11,13,20-25`：危险命令正则、无 UI 时默认阻断、有 UI 时 `select` 询问）。project trust（默认 `ask`，`settings-defaults.ts:29`）只决定是否加载项目级资源：目录里没有需信任的资源时直接视为可信（`packages/coding-agent/src/core/project-trust.ts:52-54`），判定范围是 `cwd/.pi` 与祖先目录的 `.agents/skills`（`packages/coding-agent/src/core/trust-manager.ts:193-215`）。**上下文文件不受 trust 门控**：候选 `AGENTS.override.md/AGENTS.md/CLAUDE.md`（`packages/coding-agent/src/core/resource-loader.ts:215`），自 cwd 向上走到文件系统根（`:262-304`），与文档一致（`docs/security.md:57`）。`SECURITY.md:19-22` 直言 `AGENTS.md` 注入“cannot be protected against”。
- **判断**：优势是文档与源码高度一致、措辞诚实（`docs/security.md:7`：“Watching the transcript, using project trust, and reviewing changes do not create a security boundary”），边界明确交给 OS/容器；钩子在 prompt 之外，模型说服不了它。风险四条：①默认零审批 + bash 继承凭据 + 上下文文件无门控，三者叠加使“在陌生仓库里跑 pi”成为最危险的默认用法；②`tool_call` 事件可改写入参且“不复验”（`packages/coding-agent/src/core/extensions/types.ts:1283-1284`），审批扩展自身成了信任锚；③code mode 脚本里直接 `tool.execute()` 会绕过钩子（`packages/codemode/README.md:312`），必须经 `runToolCall()`；④凭据明文 `auth.json`。

### D9 数据底座

- 未覆盖：本项目不涉及数据管道/向量库/数据治理，速查表该项亦无书页锚。

### D10 开发流程与 AGENTS.md（对照 sdlc p.22、p.48；codex-cli p.594、p.740）

- **选择**：`AGENTS.md`（161 行）是一份可执行的 agent 协作 harness 文档：整读文件再动手（`:17`）、改法先看兄弟实现（`:18`）、禁 `any` 与仅在信任边界校验（`:19-21`）、禁 inline import（`:25`）、erasable TypeScript 直跑源码（`:28`）、“除非用户要求不保留向后兼容”（`:30`）、**reviewer 报告齐了再统一汇总**（`:50`）、禁全量 vitest 与“未经要求不跑 `npm test`”（`:57-58`）、测试只用 faux provider 不打真实 API（`:62`）、不主动 commit（`:65`）。供应链纪律：直接依赖（含 workspace 内部包）精确版本（`:69`）、`--ignore-scripts`（`:71`）、install-lock 需评审、改锁文件须 `PI_ALLOW_LOCKFILE_CHANGE=1`（`:73-74`）、`.npmrc` 的 `save-exact=true`/`min-release-age=2`、pre-commit 锁文件闸（`.husky/pre-commit`）、CI `npm ci --ignore-scripts` 加定时 `npm audit`（`README.md:179`）。多会话 git 纪律：明示多个 pi 会话可能同时在此 cwd 工作，只提交本会话改的文件、显式列路径、禁 `git add -A`（`AGENTS.md:78,82-84`）。`CONTRIBUTING.md`：外部贡献者不得改 CHANGELOG（`:69`）、“Human review remains the final gate.”（`:93`）、RFC 制（`:101-102`）。仓自用 `.pi/`：5 篇 skills（19-122 行）、7 篇 prompt templates、4 个扩展，`AGENTS.md:124-136` 把读者直接导向这些文件。
- **判断**：优势是规则大多可机检（锁文件闸、`npm run check`、faux provider），“reviewer 齐了再汇总”“多会话只提交自己的文件”是从实战长出的协调律，值得其他 harness 文档照搬。偏差三条：①`AGENTS.md:25` 禁 inline import，而 `packages/ai/src/env-api-keys.ts:1-8` 用动态 import 并注明“NEVER convert to top-level imports - breaks browser/Vite builds”，规则没写例外；②“一概念一文件、函数 ~40 行”（`AGENTS.md:34-46`）只挂在 Chord 标题下，`packages/coding-agent/src/modes/interactive/interactive-mode.ts` 7,408 行不受约束；③“不保留向后兼容”对 fork 下游不友好。

### D11 评测（对照 building p.335）

- **选择**：`packages/evals` 做的是“文档 uplift”评测：同一任务在 `without_docs` 与 `with_docs` 两个容器镜像间配对（`packages/evals/README.md:84-88`），被阻塞的配对扣留结论（`:71-80`），需真实 provider（`:24-30`），只开 read/write/edit/grep/find/ls，不暴露 shell（`:90`）。单元/集成测试统一走 `test/suite` 加 faux provider（`AGENTS.md:62`）。
- **判断**：优势是用评测回答“文档到底有没有被模型用上”，指标少见但对症；faux provider 把测试的 token 成本压到零。偏差是无能力型基准（代码修复成功率一类），“文档 uplift”不等于“agent 能力”。

### D12 框架与技术选型（对照 langchain p.700；building p.45-54）

- **选择**：零框架。TUI、JSON Schema 校验（不用 eval）、MCP 客户端全部自研且互不依赖（`packages/mcp/README.md:3`）；外部依赖集中在 `ai`（9 个，各厂商 SDK）与 `coding-agent`（17 个）。
- **判断**：优势是供应链面小、可读性高、Node 直跑无构建。风险是自研 MCP 客户端协议面有限：batch JSON-RPC、legacy HTTP+SSE、sampling、tasks 均不在核心内（`packages/mcp/README.md:187`）。

### D13 部署与运维（对照 building p.313-318）

- **选择**：Node >= 22.19、npm 分发、Bun 单文件二进制（`packages/coding-agent/package.json:35`）；离线单开关 `--offline`/`PI_OFFLINE`（`packages/coding-agent/src/main.ts:614-616`）。遥测默认开：`enableInstallTelemetry: true`（`settings-defaults.ts:31`），启动时向 `https://pi.dev/api/report-install` 发版本号（`packages/coding-agent/src/modes/interactive/interactive-mode.ts:1548-1565`，5 秒超时、失败吞掉、`PI_OFFLINE` 跳过），`PI_TELEMETRY` 可覆盖（`packages/coding-agent/src/core/telemetry.ts:8-13`）；`enableAnalytics: false`（`:32`）。远程执行：`env` 包经 SSH 部署 Rust daemon，按 SHA-256 命名校验（`packages/env/README.md:20`），`BatchMode` 加严格 host-key（`:31-34`），支持 Linux/macOS/Android(Termux)/Windows（`:75`）。
- **判断**：优势是一个开关管全部外联，离线故事完整。风险是默认两处外联（模型目录、安装 ping），合规环境要靠部署方记得加 `--offline`。

### D14 落地形态（对照 retail p.754-755、p.753-754）

- **选择**：interactive TUI、print、JSON 事件流（`packages/coding-agent/src/modes/print-mode.ts:87`）、RPC（stdin/stdout JSONL，单 switch 33 个命令，`packages/coding-agent/src/modes/rpc/rpc-mode.ts:409-689`）、进程内 SDK（`packages/coding-agent/docs/sdk.md:3`）。RPC 文档对帧格式与背压有明确告示（`docs/rpc.md:52-56`）；SDK 以 `SessionManager` 为持久上下文的权威（`docs/sdk.md:40`）。
- **判断**：优势是 headless 嵌入属第一梯队支持面。偏差是 CLI 把 codemode/tool-search/MCP 作为内置扩展加载而 SDK 会话不加载（`docs/sdk.md:116`）；内置扩展在 trust 解析之后才加载，处理不了 `project_trust`（`docs/sdk.md:112`）。

### 文档与源码版本差（全量 6 条）

1. `README.md:172` 称内部 workspace 包保持版本区间；源码为精确 `1.6.1`（`packages/coding-agent/package.json:44-48`），且 `AGENTS.md:69` 明令精确——README 落后于纪律。
2. `README.md:76-84` 包表缺 codemode/env/mcp/schema/evals 五个包。
3. `AGENTS.md:25` 禁 inline import，对 `packages/ai/src/env-api-keys.ts:1-8` 的动态 import 未写例外（代码里有注释）。
4. `.husky/pre-commit:20` 注释“apps/ exists only in pi-private.”，而本仓含 `apps/p2`、`apps/p3`。
5. `.gitattributes:13` 引用不存在的 `packages/agent/docs`。
6. `packages/coding-agent/src/core/compaction/compaction.ts:294-298` 注释称 chars/4 “conservative (overestimates tokens)”，对非拉丁文本不成立。

值得单列的“文档与源码一致”项：权限模型的四处自述（`README.md:90`、`docs/security.md:3,7,57`、`SECURITY.md:50`）逐条回源码均成立；`docs/sdk.md:116` 对 SDK 不加载内置扩展的说明与 `packages/coding-agent/src/main.ts:613`（CLI 才拼 `builtInExtensions`）一致。

## 3. 适合 / 不适合场景

> 状态：已完成。本节锚点均已打开文件核实（HEAD db7971285）；未读内容的地方标“未核实”。

**适合**

1. **个人开发者的终端编码搭档，且愿意自己挑扩展**。自研 TUI、print/JSON/RPC 三种 headless 形态齐备（`README.md:21`），skills 按名与描述广告、用到才加载全文（`packages/coding-agent/docs/skills.md:3`），仓自用 `.pi/skills` 与 `.pi/prompts` 就是这种用法的活样本。
2. **作为库嵌入自有产品**（最贴合的一类）。`pi-agent-core` 只依赖 `pi-ai` 与 `pi-schema`（`packages/agent/package.json:26-27`），零外部依赖；`streamFn` 可整体注入，宿主装默认 stream 函数而不必让内核依赖 provider 目录（`packages/agent/src/stream-fn.ts:5-20`）；`pi-mcp`、`pi-codemode`、`pi-schema` 都能单独取用。
3. **多模型、可换模型的产品**。43 provider 一个 API，virtual models 把“按请求原因选模型”做成目录层能力（`packages/coding-agent/src/core/virtual-models.ts:1-11`）。
4. **headless / RPC 自动化**。stdin/stdout JSONL，33 个命令覆盖 steer/follow_up/abort/fork/get_tree 等（`packages/coding-agent/src/modes/rpc/rpc-mode.ts:409-689`），可无会话文件运行（`packages/coding-agent/docs/rpc.md:15`）。
5. **要把工具执行放进隔离环境的团队**。`BashOperations` 是可替换的执行面（`packages/coding-agent/src/core/tools/bash.ts:79-98`）；容器化文档给了四条路线——整进程 Docker、Docker Sandboxes（key 留宿主、代理替换）、OpenShell、Gondolin micro-VM（`packages/coding-agent/docs/containerization.md:9-14`），并逐条列出“隔离仍挡不住什么”（`:20-26`）。
6. **想学 harness 设计的人**。6 文件内核加一份 161 行的 AGENTS.md，几乎是一门小课（见 D3、D10）。

**不适合**

1. **要求“开箱即有审批与沙箱”的企业或团队部署**。默认零审批（`packages/coding-agent/src/core/agent-session.ts:728-730`）、无沙箱（`SECURITY.md:50`），审批是 34 行示例扩展（`packages/coding-agent/examples/extensions/permission-gate.ts`）。
2. **多 agent 编排与固定工作流产品**。子 agent 是 1,258 行示例扩展（`packages/coding-agent/examples/extensions/README.md:45`），非一等公民；`chord` 未接入 CLI。
3. **长时任务持久化**。`durable` 自标 Experimental、API 无通知即变（`packages/durable/README.md:3`），phase 在重启后从头重跑（`:162`），signal 发送方不鉴权（`:256`）——只适合自己做应用原型的团队。
4. **强合规、审计、气隙环境**。默认两处外联（模型目录、安装 ping），凭据明文 `auth.json`（`packages/coding-agent/src/core/auth-storage.ts:64`）；能用，但必须自行加 `--offline`、容器与自定义 `CredentialStore`。
5. **以中文等非拉丁语言为主的超长会话、且对成本敏感**。chars/4 低估 token（`packages/coding-agent/src/core/compaction/compaction.ts:294-298`），更常掉进溢出重试。
6. **需要稳定 API 的长期 fork**。“不保留向后兼容除非用户要求”（`AGENTS.md:30`）加日更节奏，fork 维护成本高。
7. **依赖完整 MCP 特性的集成**。自研客户端不支持 batch、legacy SSE、sampling、tasks（`packages/mcp/README.md:187`）。

## 4. 可行性评估

> 状态：已完成。本节锚点均已打开文件核实（HEAD db7971285）。

**判断一：直接采用（作为个人或小团队的 CLI）——有条件可行**

- 条件：只在可信仓库里跑；在不可信目录运行前先装审批扩展或整进程容器化（`packages/coding-agent/docs/containerization.md:9-14`）；受控网络环境固定加 `--offline`（`packages/coding-agent/src/main.ts:614-616`）；用 Docker Sandboxes 一类方案避免把真实 provider key 交给容器。
- 风险：安全默认值偏激进（D8）；版本日更、无向后兼容承诺；贡献门槛高意味着“提了 issue 也可能被自动关闭”（`README.md:11`）。

**判断二：作为库或子模块集成——可行，且是本项目最合理的位置**

- 条件：只取 `agent-core` + `ai`（必要时加 `mcp`/`codemode`/`schema`），自行实现重试、压缩、持久化（内核不带，见 D3）；若用 `createAgentSession` SDK，记得把 `createCodemodeExtension()`、`createMcpExtension()` 等加进 `extensionFactories`（`packages/coding-agent/docs/sdk.md:116`）；内部包全部精确锁在同一版本，升级须整套同升（`packages/coding-agent/package.json:44-48`）；运行时 Node >= 22.19（根 `package.json:70-72`）。
- 风险：`coding-agent` SDK 面在 1.x 仍高频变更（`packages/coding-agent/CHANGELOG.md` 295 个版本）；`ai` 的 `dependencies` 里有 9 个外部包（`@anthropic-ai/sdk`、`openai`、`@google/genai`、两个 AWS SDK 等，`packages/ai/package.json`），供应链面比内核大；`durable`/`chord` 处于实验期，不建议进生产依赖。

**判断三：仅作学习参考——成本最低、收益明确**

- 可直接搬走的思想：steering/follow-up 双队列与 `length` 守卫（`packages/agent/src/agent-loop.ts:185,273-279`）；工具声明增量 diff（`:220-225`）；权限强制放在 prompt 之外的钩子层（`:737-765`）；AGENTS.md 的“reviewer 齐了再汇总”“多会话只提交自己的文件”（`AGENTS.md:50,82-84`）；供应链纪律全套（`AGENTS.md:67-74`）；文档 uplift 评测（`packages/evals/README.md:84-88`）。

**风险清单**

| 维度 | 结论 | 锚 |
|---|---|---|
| 安全 | 默认无审批、无沙箱、bash 继承凭据、上下文文件无门控；需外围补齐 | `README.md:90`；`bash.ts:130-136,226-245`；`resource-loader.ts:262-304` |
| 维护活跃度 | 高（8324 commits，日更），但单作者 56.6%，bus factor 偏低 | `git shortlog -sn --all`（§1） |
| 许可 | MIT，可商用；MCP OAuth 子模块改编自 MIT 的官方 SDK | `LICENSE:3`；`packages/mcp/README.md:150` |
| 依赖重量 | 内核零外部依赖；产品层 17 个；精确版本 + `min-release-age=2` + `--ignore-scripts` | `packages/agent/package.json:26-27`；`.npmrc`；`README.md:178` |
| 版本稳定性 | lockstep 1.6.1；内核 API 稳、SDK/API 不承诺向后兼容 | 根 `package.json:43-45`；`AGENTS.md:30` |
| 文档一致性 | 高：抽核的机制描述逐条回源码成立；6 条轻漂移（§2 末） | §2 末 |

**结论**：作为“内核库 + 自选扩展”用，可行；作为“默认安全的企业产品”直接铺开，不可行，除非把 §5 的 P0 三项做完。

## 5. 改进方案

> 状态：已完成。本节锚点均已打开文件核实（HEAD db7971285）。排序依据：默认配置下的暴露面 × 修复成本。

**P0（默认配置下的直接暴露面）**

1. **bash 默认无超时**。问题：`timeout` 参数可选且无默认（`packages/coding-agent/src/core/tools/bash.ts:41`）。改法：给默认值（如 120s）并允许 settings 覆盖，`BashOperations` 远程实现沿用同一语义。收益：一条挂死命令不再拖死整个会话与 RPC 管道。副作用：长任务（构建、测试）需显式传更长超时，升级时属行为变更。
2. **零审批默认放行**。问题：没有任何扩展监听 `tool_call` 时 `_beforeToolCall` 直接返回（`packages/coding-agent/src/core/agent-session.ts:728-730`）。改法：内置一个最小审批扩展——仅对 bash 生效、交互态弹确认、无 UI 时按白名单放行其余阻断（示例已有 34 行原型，`packages/coding-agent/examples/extensions/permission-gate.ts:11-25`）；或首次启动时提示安装。收益：“陌生仓库 + 一条注入指令”的默认损失面大幅收窄。副作用：交互摩擦上升；白名单过窄会让 headless 用户受损，需要一条明确的关闭开关。
3. **bash 子进程继承全部环境变量**。问题：`resolveSpawnContext` 只删 `PI_*`（`bash.ts:226-245`），`*_API_KEY`/`*_TOKEN` 原样下传。改法：默认对凭据类变量名做剥离，仅在 `exposeSessionEnvironment` 之外再设一个显式开关时回填。收益：Lethal Trifecta 的“凭据可达”一角被默认关掉。副作用：依赖环境变量取 key 的下游脚本（SDK、CLI 包装）需逐个声明放行。

**P1（结构性但改起来不破坏默认体验）**

4. **上下文文件不受 trust 门控且向上走到根**（`packages/coding-agent/src/core/resource-loader.ts:215,262-304`；`docs/security.md:57`）。改法：未授信任的目录只加载全局 agentDir 的上下文文件，项目级随 trust 一起解锁；向上遍历止于 git 工作树根。收益：prompt 注入面与 trust 模型一致。副作用：用户在未信任目录里会感觉“AGENTS.md 不生效”，需在 UI 说明。
5. **`tool_call` 入参可被改写且不复验**（`packages/coding-agent/src/core/extensions/types.ts:1283-1284`）。改法：处理器链跑完后对最终入参重跑一次 `validateToolArguments`（`packages/agent/src/agent-loop.ts:736` 已有该函数）。收益：审批扩展不能意外把非法参数送进工具。副作用：极小的一次校验开销。
6. **token 估算对 CJK 低估**（`packages/coding-agent/src/core/compaction/compaction.ts:294-298`）。改法：按 Unicode 区段加权（CJK 字符按 ~1.5 token 计），并修正注释。收益：中文长会话少走“溢出→压缩→重试”一轮。副作用：估算上调会提前触发压缩，英文用户不受影响。
7. **凭据明文落盘**（`packages/coding-agent/src/core/auth-storage.ts:64,37`）。改法：提供 OS keychain 的 `CredentialStore` 实现（接口已留，`packages/ai/src/auth/credential-store.ts:5-8`），`auth.json` 降为可选回退。收益：合规环境可用。副作用：headless/容器场景需要显式选择回退。
8. **code mode 直接 `tool.execute()` 绕过钩子**（`packages/codemode/README.md:312`）。改法：由 coding-agent 的 codemode 工具在向脚本注入工具时默认包一层 `runToolCall()`，把“记得自己包”变成默认行为。收益：审批对脚本内嵌套调用同样生效。副作用：脚本多一层包装的延迟。

**P2（卫生与文档）**

9. **README 漂移**：`README.md:172` 的“内部包版本区间”与 `README.md:76-84` 的包表（缺 5 包）对齐 `AGENTS.md:69` 与 `packages/` 实际目录。
10. **`interactive-mode.ts` 7,408 行**：按 AGENTS.md 给 Chord 定的“一概念一文件”拆分（`AGENTS.md:34-46`），至少把遥测、会话切换、补全三块拆出。
11. **遥测默认开**（`packages/coding-agent/src/core/settings-defaults.ts:31`）：改为首启询问或 opt-in；`PI_OFFLINE` 已能总关，但合规方不该依赖“记得加参数”。
12. **`durable` signal 不鉴权**（`packages/durable/README.md:256`）：在 README 的 host 集成示例里直接给出鉴权中间件样例，避免被原样复制进生产。

## 附：横向对比速查表（D1-D14）

> 项目：badlogic/pi-mono（现居 earendil-works/pi）@ db7971285，版本 1.6.1。锚为仓内相对路径。

| 维度 | 该项目的选择 | 关键锚 |
|---|---|---|
| D1 定位边界 | 只做极简可扩展 harness 内核；子 agent、plan mode、权限审批均不内置 | `README.md:15,19` |
| D2 模型推理 | 43 provider 单一 stream API；数据驱动目录 + pi.dev 远程 overlay；OAuth/env/auth.json 三级凭据；virtual models 路由层 | `packages/agent/src/types.ts:27-32`；`remote-catalog-provider.ts:14-16`；`virtual-models.ts:1-11` |
| D3 Loop/Harness | 单文件状态机；steering/follow-up 双队列；length 守卫；工具声明增量 diff；内核零重试零压缩零持久化 | `packages/agent/src/agent-loop.ts:172-330`；`settings-defaults.ts:18-26` |
| D4 工具层 | 默认 read/bash/edit/write；bash 直接 spawn 无沙箱、无默认超时、继承环境；`BashOperations` 可替换 | `tools/index.ts:164-171`；`tools/bash.ts:41,130-136,226-245` |
| D5 记忆 | JSONL 会话树 v3（id/parentId，fork/branch summary）；阈值压缩 16384/20000；chars/4 估算；无跨会话长期记忆 | `docs/session-format.md:3,26-30`；`compaction.ts:126-130,294-298` |
| D6 规划分解 | 不内置，664 行示例扩展 | `examples/extensions/README.md:52` |
| D7 多 agent | 非一等公民；1,258 行 subagent 示例；嵌套工具调用带 `parentToolCallId`；chord 未接入 CLI | `examples/extensions/README.md:45`；`agent-session.ts:722,737` |
| D8 安全 | 无沙箱无内置审批；强制点在扩展 `tool_call` 事件（prompt 之外），无处理器即放行；trust 只控资源加载，上下文文件不受门控 | `agent-session.ts:728-730`；`resource-loader.ts:215,262-304`；`docs/security.md:3,57` |
| D9 数据底座 | 不涉及（未覆盖） | — |
| D10 开发流程 | AGENTS.md 可执行协作律（erasable TS、不保留向后兼容、reviewer 齐了再汇总、多会话 git、faux provider）；供应链精确版本 + `--ignore-scripts` + 锁文件闸 | `AGENTS.md:25,28,30,50,62,69-74,78`；`.npmrc` |
| D11 评测 | 文档 uplift 配对评测（with_docs vs without_docs）+ faux provider 测试套件；无能力基准 | `packages/evals/README.md:84-88`；`AGENTS.md:62` |
| D12 框架选择 | 零框架，TUI/schema/MCP 全自研；内核零外部依赖 | `packages/mcp/README.md:3,187`；`packages/agent/package.json:26-27` |
| D13 部署运维 | Node >= 22.19、npm、单文件二进制；`--offline` 单开关；遥测与目录拉取默认开；env 包 SSH 部署 daemon | `main.ts:614-616`；`settings-defaults.ts:31`；`packages/env/README.md:20,31-34` |
| D14 落地形态 | TUI / print / JSON / RPC（33 命令）/ 进程内 SDK 五形态；SDK 不带内置扩展 | `rpc-mode.ts:409-689`；`docs/sdk.md:116` |

（全表完。表内省略前缀的锚：`README.md`、`AGENTS.md`、`.npmrc` 在仓根；`remote-catalog-provider.ts`、`virtual-models.ts`、`settings-defaults.ts`、`agent-session.ts`、`resource-loader.ts`、`compaction.ts` 在 `packages/coding-agent/src/core/`；`tools/index.ts`、`tools/bash.ts` 在 `packages/coding-agent/src/core/tools/`；`main.ts` 在 `packages/coding-agent/src/`；`rpc-mode.ts` 在 `packages/coding-agent/src/modes/rpc/`；`docs/*`、`examples/*` 在 `packages/coding-agent/` 下。）

## 附：未覆盖项清单（如实标注）

以下内容本次未读或只读到入口级，正文凡依赖它们处均以“未核实/未覆盖”处理：

- `packages/chord`：只读 `README.md` 与 `docs/slices.md` 开头，未读源码（320 个源文件）与 `docs/design.md`。
- `packages/durable`、`packages/env`：只读 README，未读 `durable/docs/spec.md`、`env/docs/protocol.md` 与 Rust daemon 源码。
- `apps/p2`、`apps/p3`、`apps/p2-mac`：private 应用，只核了 `package.json` 依赖与版本。
- `packages/tui`、`packages/schema`、`packages/telemetry`：只核依赖与体量，未读实现。
- `packages/ai` 的 compat 层（`src/compat.ts` 302 行）、`legacy-api-aliases.ts`、custom-provider 入口、`src/auth/oauth/`（13 文件）：只核文件存在与行数，未逐行读。
- coding-agent 内置扩展 `src/extensions/mcp/index.ts`（1,345 行）与 `src/extensions/codemode/{tool,execute}.ts`：只核入口注册与行数。
- `src/core/session-manager.ts`（2,040 行）：条目类型以 `docs/session-format.md` 为准，未逐条回源码对账。
- coding-agent `docs/` 中 `providers.md`、`models.md`、`custom-provider.md`、`mcp.md`、`codemode.md`、`json.md`、`virtual-models.md`、`settings.md`、`termux.md`、`windows.md` 等未读。
- `.github/workflows/` 只看了 `pr-gate.yml`；`scripts/check-pinned-deps.mjs`、`test/suite/harness.ts` 未读（纪律以 `AGENTS.md:62` 与 `test/suite/README.md` 为准）。
- 容器化四方案中的 Docker Sandboxes、OpenShell、Gondolin 实现（示例 528 行）未读，只读了 `docs/containerization.md`。
- 跨会话长期记忆：未发现内置实现，但未做全仓穷尽搜索。

## 主会话补注（2026-11-29，四单横向对比合并时发现；只追加，原文未动）

- **短路径约定少写了一条例外，不是坏锚。** L6 与 L249 把 `compaction.ts` 列在 `packages/coding-agent/src/core/` 下；仓里它在 `packages/coding-agent/src/core/compaction/compaction.ts`，多一层 `compaction/` 目录。卡上用短名的两处（L92、L238）都靠工具的短名续引落到了这个文件，四处全路径写法（L91、L145、L168、L217）本来就对，读数不受影响。合并页 `CROSS-COMPARE.md` 按仓里的实际路径写。

- **速查表 D1 那一格的 `README.md`（第 15、19 行）：锚扫描件落到的不是仓根这个文件** 卡上只写了文件名，表后的说明里写了它在仓根（「`README.md`、`AGENTS.md`、`.npmrc` 在仓根」）；锚扫描（`verify_L1.py`）把这一条记为 OK，落在 `packages/durable/README.md`，后面带着「短名续引」——卡上更早引过那个文件的全路径，工具把只写文件名的锚接到它上面。这一格引的是仓根 `README.md`，第 15 行是 `Pi is a minimal, extensible agent harness that you can make your own.`，第 19 行是 `Pi ships with powerful defaults but skips features like sub-agents and plan mode. Ask Pi to build what you want, or install a package that does it your way.`；`packages/durable/README.md` 的第 15 行是 `- [Extensions](#extensions)`，第 19 行是 `- [Per-Conversation Agent](#per-conversation-agent)`，是目录里的两条，撑不起这一格的判断句。读数不受影响，照扫描件的落地去读会读错文件。合并页 `CROSS-COMPARE.md` 按仓根文件写。正文里同类写法的锚，验收当天按探针核过落点（技能包 `references/anchor-scan.md` §7），这次没有重核。
