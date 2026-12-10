# deepseek-harness 架构审计报告（AUDIT）

> **审计对象**：DeepSeek Harness（`dsh`），本地仓 `/usr-data/data2/repos/deepseek-ai/deepseek-harness`，HEAD `8bd073392e`，`package.json` 版本 `0.2.2-alpha.3`。审计日期 2026-11-26。
> **审计框架**：D1–D14（`audits/DISPATCH-AUDIT.md`）。辅助镜头：harness-engineering 元规则 HE-MR v1.0（只作对照用语，不作为书页引用来源）。
> **锚点口径**：`相对路径:行号` = 仓内源码/配置（本次审计逐条打开核实）；`docs/xxx.md:行号` = 仓内文档；`(书名 p.N)` = 仅取自 DISPATCH-AUDIT.md 速查表。
> **旧知识产物**（`讲透宇宙/02-透/讲透DeepSeek-Harness/`，基线 0.1.2-rc.1 + 11-03 代差摘要 + 0.2 onboarding delta）只作导航；与当前源码不一致处写成「旧文档称 X，当前源码为 Y（锚）」。
> **方法与限制**：全程只读；不联网、不安装、不构建、不跑测试；未打开核实的结论明确标注「未核实」。
> **写作状态**：`进行中`——每节写完即落盘；文末「草稿区」是已核实但尚未织入正文的锚点清单，**验收前删除**。

## 进度

| 节 | 状态 |
|---|---|
| 1 项目画像 | 已完成 |
| 2 优缺点分析（D1–D14 命中维度） | 已完成 |
| 3 适合 / 不适合场景 | 已完成 |
| 4 可行性评估（三判断 + 风险清单） | 已完成 |
| 5 改进方案（P0/P1/P2） | 已完成 |
| 横向对比速查表（D1–D14） | 已完成 |

---

## 1. 项目画像

### 1.1 一句话定位

**DeepSeek Harness（`dsh`）是 DeepSeek 官方开源的通用 agent harness：一个 TypeScript 写成的「全插件」Cordis 运行时，模型适配器、工具注册表、会话日志乃至 agent 循环本身都是可替换的插件**（`docs/architecture.md:9`、`:11`；`AGENTS.md:3`）。产品形态是「启动器 + profile 组合」而非库：`dsh` 是唯一受支持的 Node 应用启动器，SDK 与 ACP 也是 profile（`apps/cli/README.md:5`）。默认预设的 persona 是 coding agent（`packages/bundle/web-app/presets/standard.patch.yml:11-14`），属开放域任务。

### 1.2 架构速览

```mermaid
flowchart TB
  APPS["入口全是 profile：dsh CLI / Desktop / Python SDK"] --> BASE
  subgraph COMP["组合层：cordis.patch.yml 逐层叠"]
    BASE["dsh-base"] --> PRESET["agent 预设：决定模型可见工具面"]
  end
  subgraph CORE["核心主干"]
    LOOP["agentLoop"] --> SESS["sessions：append-only 日志"]
    LOOP --> TOOLS["tools：注册表 + 执行管线"]
    LOOP --> SP["systemPrompt"]
  end
  subgraph SEAM["能力接缝"]
    LLM["llm"]
    EXEC["shell / subprocess / sandbox / fs"]
    SUB["subagents"]
    MISC["sessionPersistence / storage / credentials / compaction / approval"]
  end
  BASE --> LOOP
  LOOP --> LLM
  TOOLS --> EXEC
  TOOLS --> SUB
  SESS --> MISC
```

- **组合层**决定「装了什么」：profile 在 `dsh-base` 上叠 web / headless / sdk / acp overlay（`packages/bundle/README.md:12`）；Web 与 Desktop 再由 agent 预设决定模型可见工具面，默认 `standard`（`packages/bundle/web-app/cordis.patch.yml:594-601`）。
- **核心主干**是 62 个 `Role=core` 的 ctx 键；`ctx.agentLoop` 是 109 键中唯一的 `bundle` 角色（`docs/capability-seams.md:727`）。
- **能力接缝**是 36 个 `Role=seam` 的 ctx 键，按 Service Definition / Provider / Consumer 三角色拆分（`docs/architecture.md:138-140`）。「有接缝」不等于「多实现」：`sessionPersistence`、`compaction`、`jobs` 都只有一方实现（`docs/capability-seams.md:696`、`:742`、`:748`）。

### 1.3 一次请求的旅程

1. **步前**：认领 inbox 输入 → 组装系统提示 → `agent/pre-step` waterfall，19 个包在此挂每步策略（`packages/core/agent-loop/src/agent.ts:283-317`）。
2. **请求从日志派生**：系统与用户消息先落会话事件（`agent.ts:459-477`），再 `session.deriveMessages()` 并深冻结（`:728-742`）；成功落 `assistant/message`，失败落 log-only 的 `assistant/attempt`（`:521-530`）。
3. **工具**：先记 `tool/call`，经 `prepare()`（pre-execute → 审批 → 守卫）执行，结果以 `tool/result` 入日志（`packages/core/tools/src/batch.ts:243-266`；`packages/core/tools/src/pipeline.ts:190-233`）；附加上下文回灌 inbox（`agent.ts:594-596`）。

### 1.4 技术栈

| 层 | 选择 | 锚 |
|---|---|---|
| 语言与运行时 | TypeScript strict、ESM、Node >=24.9.0、pnpm workspace | `AGENTS.md:85`、`:133`、`:176` |
| 插件内核 | vendored Cordis：注册即 effect、支持 HMR | `AGENTS.md:18`、`:134`、`:188` |
| 模型接入 | 自研 DeepSeek 适配器 + 打补丁的 `@earendil-works/pi-ai@1.3.0` | `patches/@earendil-works__pi-ai@1.3.0.patch` |
| 本机强制 | C 原生插件（flock 与 Landlock 入口），预编译 darwin / linux | `native/system/packages/entry/src/main.c` |
| 持久化 | 会话日志 JSONL（zstd 帧）、SQLite（storage 与 FTS5）、YAML 凭据文件 | `packages/session/session-persistence-jsonl/README.md:12` |
| 应用 | CLI、Electron Desktop、Web、Python SDK、ACP | `apps/cli/README.md:5`；`python/README.md:5` |

### 1.5 体量数字

| 口径 | 数字 |
|---|---|
| Git | 25,588 次提交、86 位作者；首提交 2026-06-10，末提交 2026-11-03；37 个 tag |
| 跟踪文件 | 20,531 个：ts 6,106 / md 5,033 / json 3,685 / yaml 2,126；`*.spec.ts` 2,221 个 |
| 包 | 53 个族、368 个包目录；最大族 client 70、experimental 61 |
| 扩展面 | 109 个 ctx 键、90 个已声明事件、63 种持久事件、35 个工具包 / 72 个模型可见工具名 |

### 1.6 版本与成熟度信号

- **pre-stable 是明文政策**：`README.md:13` 自称 developer preview、会有破坏兼容的变更；`AGENTS.md:7`「Public APIs are pre-stable」。
- **会话数据比 API 稳**：会话格式 V4 已 finalized 并 released（`docs/session-format-status.md:32`、`:45-46`），prerelease 标记不让持久化数据变成可丢弃（`:24`）。
- **安全自述保守**：`SAFETY.md:7` 写明未经安全审计，不得视为 secure 或 production-ready。
- **experimental 占比高**：61 个包目录，「may be withdrawn」（`packages/experimental/README.md:26`）；hooks、auto-review、ralph 都在此。本地克隆止于 2026-11-03，其后上游演进未核实。

**旧知识产物与当前源码的版本差**（「旧文档」= 旧 `README.md` 的 `:6`、`:10`、`:37`，或表中点名的文件）：

| # | 旧文档称 | 当前源码为 | 锚 |
|---|---|---|---|
| 1 | 50+ packages | 368 个包目录 | `packages/` 下 `ls` |
| 2 | apps 只有 cli / web | 5 个 app，含 desktop（Electron） | `apps/` 下 `ls` |
| 3 | native landlock 沙箱 | 三平台链：bwrap→Landlock / Seatbelt / Windows ACL | `packages/sandbox/sandbox-local/src/index.ts:160-167` |
| 4 | 专题线讲 `landlock-main` | 目录已改名 `native/system/` | `native/system/packages/entry/src/main.c` |
| 5 | 10,607 commits 增量 | 口径澄清：这是两基线间的差值，总量 25,588 | `git rev-list` |
| 6 | `agent/pre-step` 有 20 个监听包（`onboarding/ONBOARDING-0.2-DELTA.md:52`） | 19 个 | `docs/event-producer-consumer.md:22` |
| 7 | 管线顺序 pre-execute → 守卫 → 审批（`onboarding/ONBOARDING-0.2-DELTA.md:13`） | 审批在守卫之前；仓内文档与源码一致 | `packages/core/tools/src/pipeline.ts:199-213` |
| 8 | 仓内漂移：`docs/tool-catalog.md:33` 称已启用 `apply_patch` | 四个已发布组合全部关闭 | `packages/bundle/base/cordis.patch.yml:300` |

109 ctx 键、63 种持久事件、V4 仍与旧文档一致。

## 2. 优缺点分析

每条 = 项目的选择（源码锚）→ 与方法论的对照 → 判断（**优势** / **偏差** / **风险**）；只写命中的维度，书页仅取自 DISPATCH-AUDIT.md。

### D1 定位边界

- **[偏差] 开放域，没有准入过滤。** `headless` 是跑一个新会话、打印最终答案即退出（`apps/cli/README.md:14`），ACP 面向「trusted programs」（`packages/acp/acp/README.md:12`）。(retail p.360) 的任务过滤与验收，在无人值守时须由外层自建。

### D2 模型推理

- **[优势 + 偏差] 供应商广，但没有 harness 级路由。** pi-ai 适配器有 42 条 provider 路由，路由冲突即加载失败（`packages/llm/llm-pi-ai/README.md:34`）；(building p.415) 的按任务分档在 dsh 是调用方的显式选择（`packages/bundle/web-app/presets/standard.patch.yml:96-100`）。
- **[风险] 重试无硬上限。** always 模式跑到成功、取消或销毁，每次重试都是一次计费请求（`packages/llm/llm-retry/README.md:12`）。

### D3 Loop / Harness

- **[优势] 修复归属 harness 组件。** 每步策略走 `agent/pre-step`（19 个监听包），失败恢复走 `agent/request-error`，且只有监听者返回 `retry` 才重试（`docs/event-producer-consumer.md:22-23`；`packages/core/agent-loop/src/agent.ts:548-563`），即 (building p.88-89/p.410) 的 harness 优先：错误由确定性组件修，不靠模型自觉。
- **[优势] 「模型可见⟺已记录」结构上成立。** 请求由 `session.deriveMessages()` 从日志派生后深冻结（`agent.ts:728-742`），用例必须断言 model-visible request/log（`docs/testing.md:39`）。
- **[风险] 缺口在 `llm/stream`。** 监听者可用自己产出的 chunk 短路上游（`packages/llm/llm/src/index.ts:65-66`），插件能用未入日志的输入调模型；规则约束的是循环，不是任意插件。
- **[优势] 崩溃语义明确。** 冷读后补 `interruptedTurnClosers`（`packages/core/agent-loop/src/index.ts:797-801`）；「有调用无结果」标 `TOOL_OUTCOME_UNKNOWN`，只让模型重试只读或幂等的工作（`packages/session/session-persistence-jsonl/README.md:147`），与 (langchain p.600) 吻合。
- **[风险] 循环无预算，压缩默认未校准。** 循环本体没有步数或轮次上限，预算只在上层：goal 256 轮（`packages/goal/goal/README.md:12`）、workflow 无总时限（`packages/workflow/workflow-ptc/README.md:12`）。压缩先无损后有损（`packages/bundle/base/cordis.patch.yml:419-443`），但阈值 0.8、保留 0.16 没有语料支撑，四字符/token 低估 CJK（`packages/compaction/compaction-basic/README.md:269-270`）；(claude-code p.138-140) 提醒固定成本才是大头。

### D4 工具层

- **[优势] 一条管线管所有工具。** MCP 工具经 `ctx.tools.register` 进入与原生工具相同的注册表与执行管线（`packages/mcp/mcp-client/src/tools.ts:177`），守卫、审批、日志一视同仁。
- **[优势] 默认工具面克制。** `standard` 预设静态约 31 个模型可见工具（未启动实测）；skill 目录常驻、正文按需加载（`packages/skill/skill/README.md:37`）；PTC 执行器默认关闭（`packages/bundle/base/cordis.patch.yml:517-519`），站在 (claude-code p.138/140/p.301-302)「skill 便宜、MCP 预载贵」里便宜的一侧。
- **[风险] MCP 文本有界但偏宽。** server instructions 并入已记录的系统提示，单 server 上限 32,768 字节（`packages/mcp/mcp-client/README.md:65`、`:219`）；传输仅 stdio 与 streamable-http（`:12`）。
- **[偏差] hooks 不是产品能力。** 三个包都在 experimental，且只跑 command hook（`packages/experimental/hook-protocol/README.md:12`）；确定性检查要靠原生插件监听 `tools/pre-execute`。

### D5 记忆

- **[优势 + 偏差] 会话内记忆是可重放日志，跨会话记忆是外挂。** append-only 信封加 surface / log-only 二分（`packages/core/session/src/index.ts:806-837`；`surface.ts:50-56`）；53 个包族里没有 memory 或 RAG，检索靠 opt-in 的 FTS5（`packages/session-query/session-query-sqlite/README.md:12`），长期记忆靠三份 MCP 参考 overlay（`apps/cli/config/examples/mcp-memory/`）。

### D6 规划分解

- **[偏差] plan-approve 不是强制闸。** plan 模式下所有工具仍可用，强制限制靠沙箱与审批（`packages/plan/plan-mode/README.md:12`）。它与 (codex-cli p.801) 一样是帮模型想清楚，不是阻止模型乱做。
- **[优势 + 风险] 长目标有确定性驱动，完成判定未外部化。** goal 跨轮、跨重启持久，上限 256 轮（`packages/goal/goal/README.md:12`）；但 ralph 的 worker 报告「not independently verified」（`packages/experimental/tool-ralph/README.md:12`）。脚手架不给 (codex-cli p.797) 意义上的验收判据。

### D7 多 agent

- **[优势] 上下文隔离是默认语义。** spawn 是「自己的会话、系统提示，零父上下文」（`packages/subagent/subagent-spawn-in-process/src/index.ts:4`）；fork 只继承父日志里已完成轮次的前缀（`packages/subagent/subagent-fork-in-process/src/index.ts:46-53`）。
- **[优势] 子代理权限只收不放。** 有 approval 的组合里，子会话被钉成 `'never'`（`packages/subagent/subagent/src/child-agent.ts:249-256`）。编排入口全部工具化（`subagent`、`subagent_fork`、`workflow`、agent-team，`packages/bundle/base/cordis.patch.yml:366-414`），是确定性外壳而非自组织 mesh，(mesh p.165-166) 的可靠性问题在此不成立。
- **[优势] 远程执行是接缝整体替换。** `dsh-ssh` 用一个部署方持有的 OpenSSH alias 连接 POSIX 主机与 POSIX 远端，就绪前校验安装产物摘要（`packages/ssh/ssh/README.md:12`）；`subprocess`、`sandbox`、`fs` 各有 ssh 提供方，远端选自己的本地沙箱后端（`packages/ssh/sandbox-ssh/README.md:12`）。

### D8 安全

- **[优势] 强制在 prompt 之外。** 管线里 pre-execute → 审批 → 守卫，任何拒绝都跳过工具体（`packages/core/tools/src/pipeline.ts:190-233`）；命令经 `ctx.sandbox.confine()` 包装 argv，沙箱不可用即拒（`packages/sandbox/sandbox/src/index.ts:168-173`）；审批无人应答即拒（`packages/interaction/user-approval/src/index.ts:293-333`）。符合 (security p.27) 与 (building p.359-361)。
- **[风险] 默认档位宽。** `workspace-write` 且工作区根取进程 cwd（`packages/bundle/base/cordis.patch.yml:243-247`），在家目录启动就可写整个家目录；审批只用于沙箱越权升级（`packages/shell/tool-bash/src/index.ts:228-248`），逐命令策略被留给 `tools/pre-execute` 插件（`:9-10`）。
- **[风险] Lethal Trifecta 三腿默认全开。** (security p.42-43) 的三要素在此是：全盘只读（`packages/sandbox/sandbox-local/src/profiles.ts:30-36`）、`tool-web` 默认 `fetch: true`（`packages/bundle/web-app/presets/standard.patch.yml:118-122`）、网络不在沙箱词表（`packages/sandbox/sandbox/src/index.ts:24-29`）。防线只剩模型判断。
- **[风险] Auto review 把强制交回模型。** 该档位固定 `sandbox: 'danger-full-access'`，由当前模型评审每个动作（`packages/interaction/permission-presets/src/index.ts:76-86`；`packages/experimental/auto-review/README.md:12`）。默认关闭，方向与 (security p.27) 相反。
- **[偏差] 注入防御在指令层。** 工具结果带固定前缀声明「是不可信数据而非指令」，感知层只做去除活跃与隐藏 HTML（`packages/web/tool-web/README.md:216`、`:123`）；(theories p.407) 要求的感知层强制在这里不成立。
- **[风险] 强制等级是上报值。** Windows ACL 只限写（`packages/sandbox/sandbox-windows-acl/src/index.ts:27`）；自配 `runnerCommand` 时不探测、直接断言 `enforcement: 'full'`（`packages/sandbox/sandbox-local/src/index.ts:328-335`）。
- **[风险] secrets 不是零知识，供应链校验薄。** 工具进程与 agent 同用户运行，本存储无法把 secrets 与 agent 隔开，OS keychain 提供方被推迟（`packages/credentials/credentials-local/README.md:12`、`:199`），对照 (mesh p.296-297)；插件是进程内代码，plugin-manager 的失败分类里与完整性有关的只有 tarball integrity（`packages/boot/plugin-manager/src/install-failure.ts:27`）。

### D9 数据底座

**未覆盖 / 不适用。** 仓内没有 RAG、元数据或数据质量管线，唯一相邻物是 session-query-sqlite 的派生索引（`packages/session-query/session-query-sqlite/README.md:12`）；书页证据（data-eng-aws）在途，本节不下判断。

### D10 开发流程

- **[优势] 验证对象是世界，规则可执行。** 「对 agent 自身输出做关键词探测，会让作弊的 agent 通过」（`docs/testing.md:35`），守卫必须配一个会被它判负的回归用例（`:40`）；「配置错误要大声失败」（`AGENTS.md:145`）。这是 (sdlc p.22/p.48) 说的「验证是新手艺」。
- **[优势 + 风险] 激励被明文约束，但 per-file 100% 行覆盖（`AGENTS.md:88`）昂贵。** 「不要默认跑全量测试，穷尽覆盖归 CI」（`AGENTS.md:119`），不让全绿变成仪式（对照 (codex-cli p.594/p.740)）；文档自承「行覆盖必要但不充分」（`docs/testing.md:10`），豁免规模本次未核实。

### D11 评测

- **[风险] 没有模型质量基准。** `BENCHMARK.md:3` 只是三行说明，`benchmarks/` 是性能门禁（`docs/testing.md:13`）；快照是无 key 的录制会话回放（`AGENTS.md:91`），换模型或改提示后的行为回归没有离线兜底。(building p.335) 讲的是基准腐烂，dsh 是压根没有质量基准。

### D12 框架选择

- **[优势 + 风险] 自研，但抽象有清单，接缝是预付成本。** vendored Cordis 加 seam 三角色协议（`AGENTS.md:141`、`:188`），seams、事件矩阵、配置目录都是生成物并经 `doc-sync` 校验（`docs/config-catalog.md:7`）；对照 (langchain p.700) 与 (building p.45-54)，这是少见的显式抽象成本管理。代价是多个 seam 只有一方实现（见 §1.2），叠加「Public APIs are pre-stable」（`AGENTS.md:7`），二次开发者的升级税高。

### D13 部署运维

- **[优势] 持久化耐久语义具体。** 每批 append 在 `fsync` 之后才 resolve，写失败回滚，torn tail 可恢复，一会话一写者加内核锁（`packages/session/session-persistence-jsonl/README.md:77`、`:168`）。
- **[风险] 运维边角。** 没有任何代码删会话文件、flock 在 NFSv3 上不可靠、POSIX 写依赖预编译原生插件（`packages/session/session-persistence-jsonl/README.md:167`、`:168`、`:171`）；未见熔断器（四个 llm 包 README grep `circuit|breaker` 零命中，适配器内部未核实），(building p.313-318) 的重试四要素缺熔断一态。
- **[偏差] 有 token 账本，没有成本与追踪的默认出口。** `tokenUsage` 折叠日志里的四类 token，但自述「不是计费记录」（`packages/llm/token-meter/README.md:49`、`:68`）；OTel 通道默认 `FEEDBACK_ONLY`（`packages/bundle/base/cordis.patch.yml:218-222`）。

### D14 落地形态

- **[优势 + 偏差] 形态齐、单一入口，但取向是个人与小团队。** Web、Desktop、CLI headless、TypeScript 与 Python SDK、ACP 都经 `dsh` 这一个启动器（`AGENTS.md:13`），插件版本按 `engines.dsh` 范围强制（`apps/cli/README.md:39`）；身份是匿名的（`AGENTS.md:58`），没有组织级身份或策略目录。审计原语已有：每次询问落 `approval/asked` 与 `approval/decided` 一对（`packages/interaction/user-approval/src/index.ts:242-261`）；(retail p.753-755) 要求的企业治理层不在仓内。

## 3. 适合 / 不适合场景

由架构选择反查。

**适合**

- **把 harness 本身当研究对象**：循环每步都是事件点，策略是监听插件而不是分支（`packages/core/agent-loop/src/agent.ts:283-317`）。
- **可信任务下的交互式编码，且要多供应商**：工具面克制，MCP 与原生工具同管线（D2、D4）。
- **要可审计、可恢复的长任务**：日志是真相源，崩溃后有补关与「结果未知」语义（D3）。
- **执行环境在远端**：ssh 提供方整块替换 subprocess / sandbox / fs 接缝（D7）。
- **要制作者-检查者分离**：spawn 零父上下文，子代理权限只收不放（D7）。

**不适合**

- **无人值守处理不可信输入**：三腿全开，注入防御在指令层，凭据对 agent 可读（D8）。
- **多租户或企业 SaaS**：没有组织级身份与策略目录，没有成本与追踪的默认出口，会话文件无人清理（D8、D13、D14）。
- **依赖长期记忆或企业知识库**：跨会话记忆是外挂 MCP，FTS5 检索默认关（D5、D9）。
- **要稳定的嵌入式 SDK**：公开 API pre-stable，内部包当库用没有兼容承诺（`AGENTS.md:7`、`:13`）。
- **要离线质量回归**：只有性能门禁与录制回放（D11）。
- **非 Node 技术栈要进程内嵌入**：只有 Python SDK，且是子进程加 stdio 上的 JSON-RPC（`python/README.md:5`）。

## 4. 可行性评估

### 4.1 直接采用：有条件可行

- **前提**：任务可信；显式配置工作区根（默认取进程 cwd，`apps/cli/README.md:20`）；自己叠 `tools/pre-execute` 逐命令策略；钉住 tag 不追 HEAD；接受 alpha 期的破坏性变更（`README.md:13`）。
- **依据**：项目自述未经安全审计，不可当作唯一安全控制（`SAFETY.md:7`、`:15`）。

### 4.2 作为库或子模块集成：推荐进程外

- **进程外 SDK（推荐）**：`dsh --profile sdk` 走 stdio 上的 JSON-RPC，一个 `sessionId` 一个会话（`apps/cli/README.md:15`；`packages/sdk/server/README.md:12`）；审批可转发给 SDK 客户端（`:30`），`session/resume` 会修复中断的最后一轮（`:32`）。代价：超时不是回滚，客户端不得自动重试（`:46`）。
- **进程内扩展**：只能写 out-of-tree 插件包装进 profile（`apps/cli/README.md:18`、`:37`），并受 `engines.dsh` 范围约束（`:39`）。
- **不要**把内部包当库 import：`AGENTS.md:13` 禁止绕开 profile 直接起应用。

### 4.3 仅作学习参考：价值最高的一档

可以迁走的四个设计：seam 三角色协议（`docs/architecture.md:138-140`）、「模型可见⟺已记录」（`:130`）、测试政策（`docs/testing.md:35`、`:39-41`）、生成式文档门禁（`docs/config-catalog.md:7`）。

### 4.4 风险清单

| 类别 | 判断 | 锚 |
|---|---|---|
| 安全 | 未经审计；默认档位宽；凭据对 agent 可读 | `SAFETY.md:7`；见 D8 |
| 维护与 bus factor | 5 个月 25,588 次提交、86 位作者，前三占 50.2%（未区分 bot）；本地克隆止于 2026-11-03 | `git shortlog` |
| 许可 | 根目录 MIT；`native/system/` 为 BSD-3-Clause | `LICENSE`；`native/system/package.json:6` |
| 依赖重量 | Node >=24.9.0、368 个包目录、原生插件预编译仅 darwin / linux、上游 pi-ai 带补丁 | `AGENTS.md:85`；`patches/@earendil-works__pi-ai@1.3.0.patch` |
| 版本稳定性 | 公开会话格式 V4 已定稿；公开 API pre-stable | `docs/session-format-status.md:45-46`；`AGENTS.md:7` |
| 文档与源码一致性 | 有 `doc-sync` 门禁，仍有漂移 | `AGENTS.md:101`；`docs/tool-catalog.md:33` |

### 4.5 未核实与未覆盖

启动后的真实工具数（静态约 31）；provider 适配器内部有无熔断；插件签名与来源校验（只见 tarball integrity）；覆盖率豁免规模；2026-11-03 之后的上游活跃度（不联网）；作者占比未剔除 bot；Typert 网关、Python SDK 内部、`apps/desktop-host`、storage 域内部未读；Windows 与 macOS 沙箱未执行；LSP、terminal、browser-use、computer-use 包族未覆盖；D9 不适用。

## 5. 改进方案

每项 = 问题（锚）→ 改法 → 收益 → 副作用。

**P0**

1. **收紧默认权限面。** 问题：`workspace-write` 根取 cwd，逐命令策略缺位，三腿全开（`packages/bundle/base/cordis.patch.yml:243-247`；`packages/shell/tool-bash/src/index.ts:9-10`）。改法：工作区根显式配置；官方 `tools/pre-execute` 策略插件；沙箱词表加网络维度；默认遮蔽 `~/.ssh` 与凭据文件。收益：模型判断不再是唯一防线。副作用：要联网的工具须显式放行。
2. **凭据与 agent 解耦。** 问题：同 UID 的工具进程可读凭据，keychain 提供方被推迟（`packages/credentials/credentials-local/README.md:199`）。改法：落地 OS keychain 或 broker 进程，按会话授权。收益：接近 (mesh p.296-297) 的零知识。副作用：跨平台成本高。
3. **循环加预算与熔断。** 问题：循环无步数上限，always 重试无硬上限（`packages/llm/llm-retry/README.md:12`）。改法：用 `agent/pre-step` 监听插件实现步数、墙钟、token 预算，不碰循环本体（`AGENTS.md:140`）。收益：失控有界，账单可预期。副作用：过紧会截断合法的长任务。

**P1**

4. **压缩阈值用语料校准。** 问题：0.8 与 0.16 没有语料支撑，CJK 被低估（`packages/compaction/compaction-basic/README.md:269-270`）。改法：在 `benchmarks/` 的会话语料上扫阈值。收益：减少过早压缩或溢出。副作用：阈值成为要维护的回归基线。
5. **补模型质量评测。** 问题：只有性能门禁与录制回放（`docs/testing.md:13`）。改法：固定一组 with-key 回归任务，断言世界状态而非模型自述（`docs/testing.md:35`）。收益：换模型、改提示后有行为回归兜底。副作用：持续的 API 成本与结果波动。
6. **完成判定外部化。** 问题：ralph 的 worker 报告未经独立验证（`packages/experimental/tool-ralph/README.md:12`）。改法：收敛前强制跑独立的验证命令或检查者子代理。收益：长循环不被「自称完成」骗过。副作用：每轮多一次验证开销。

**P2**

7. **堵 `llm/stream` 短路缺口。** 问题：监听者可短路上游（`packages/llm/llm/src/index.ts:65-66`）。改法：短路路径也必须写入会话事件。收益：「模型可见⟺已记录」对任意插件成立。副作用：三个现有监听包要改（`docs/event-producer-consumer.md:62`）。
8. **运维补齐。** 问题：会话文件无人清理，token 账本不是计费记录（`packages/session/session-persistence-jsonl/README.md:167`；`packages/llm/token-meter/README.md:68`）。改法：加保留策略与按会话的成本导出。收益：磁盘与成本可管。副作用：与「日志是真相源」冲突，应默认只归档不删。

## 横向对比速查表（D1–D14）

| 维度 | 一句话选择 | 关键锚 |
|---|---|---|
| D1 | 偏：开放域、无准入过滤 | `apps/cli/README.md:14` |
| D2 | 优 + 偏：42 条 provider 路由，无 harness 级路由；重试无硬上限 | `packages/llm/llm-pi-ai/README.md:34` |
| D3 | 优：策略与修复是监听插件，请求从日志派生；险：无预算，`llm/stream` 可短路 | `packages/core/agent-loop/src/agent.ts:728-742` |
| D4 | 优：MCP 与原生工具同管线，默认工具面克制 | `packages/mcp/mcp-client/src/tools.ts:177` |
| D5 | 优：会话内记忆即日志；偏：跨会话记忆靠外挂 MCP | `packages/core/session/src/index.ts:806-837` |
| D6 | 偏：plan 不是强制闸；完成判定未外部化 | `packages/plan/plan-mode/README.md:12` |
| D7 | 优：spawn 零父上下文，子代理权限只收不放 | `packages/subagent/subagent/src/child-agent.ts:249-256` |
| D8 | 优：强制在 prompt 之外；险：默认档位宽，Trifecta 三腿全开 | `packages/core/tools/src/pipeline.ts:190-233` |
| D9 | 不适用：没有 RAG 与数据管线 | `packages/session-query/session-query-sqlite/README.md:12` |
| D10 | 优：验证世界而非自报；100% 行覆盖昂贵 | `docs/testing.md:35` |
| D11 | 险：只有性能门禁，没有模型质量基准 | `docs/testing.md:13` |
| D12 | 优 + 险：全插件与 seam 协议，单实现接缝是预付成本 | `docs/architecture.md:138-140` |
| D13 | 优：日志 fsync 耐久；险：无熔断、无成本出口 | `packages/session/session-persistence-jsonl/README.md:77` |
| D14 | 优 + 偏：形态齐、单一启动器；个人与小团队取向 | `AGENTS.md:13` |

---

## 草稿区（验收前删除）——已核实锚点清单，结论 + 锚 + D 维

### A. 定位与体量（→ §1）

- A1 版本与成熟度自述：`README.md:13`「developer preview … THERE WILL BE COMPATIBILITY-BREAKING CHANGES」；`package.json` `"version": "0.2.2-alpha.3"`、`"node": ">=24.9.0"`。
- A2 安全自述：`SAFETY.md:7`「has not undergone a security audit and must not be treated as secure or production-ready」；`SAFETY.md:15`「Do not rely on DeepSeek Harness as the sole security control for untrusted workloads」；`SAFETY.md:20` 建议 disposable VM/container。（D8/D14）
- A3 提交与作者（`git rev-list`/`git shortlog` 实测）：总提交 25,588（first-parent 2,524）；旧文档所称「10,607 commits」是 76fda729..HEAD 的增量而非总量；86 位作者；首提交 2026-06-10、末提交 2026-11-03；37 个 tag（dsh-v0.2.1-alpha.1 10-03 → dsh-v0.2.2-alpha.3 11-03）。
- A4 文件体量（git index）：20,531 个跟踪文件；ts 6,106 / md 5,033 / json 3,685 / yaml 2,126 / tsx 832；`*.spec.ts` 2,221；`/tests/` 下 4,149、`snapshots/` 下 1,944；Rust 0，C 3（native）。
- A5 包体量：`packages/` 下 53 个族、368 个包目录（package.json 379 个）；最大族 client(70)、experimental(61)、util(21)、session(22)。
- A6 默认组合 `packages/bundle/base/cordis.patch.yml`（548 行）：99 行插件行，其中 11 处 `disabled:`；profile = web/headless/sdk/acp 叠在 base 上，sdk-minimal 自带完整树（`packages/bundle/README.md:12`）。
- A7 工具目录：`docs/tool-catalog.md:18-52` 的 Tool Package Map 共 35 个工具包 / 72 个模型可见名（awk 实测），与旧 ONBOARDING-0.2-DELTA 的「72 工具」一致。
- A8 许可：根 `LICENSE` MIT；`native/system/package.json:6` `"license": "BSD-3-Clause"`、`native/system/LICENSE` 为 BSD 3-Clause（混合许可）。
- A9 基准：`BENCHMARK.md` 仅 3 行、只指向 Python SDK 指南，无自报基准数字。（D11）

### B. Loop 与生命周期（→ §2 D3）

- B1 循环即插件：`packages/core/agent-loop/src/index.ts:290-291` `AgentLoop extends Service implements AgentFactory`，`static inject = ['agents','sessions','llm','tools','systemPrompt','sessionProjections']`；`docs/architecture.md:9`「Every part of the product is a plugin, including … the agent loop itself」。
- B2 驱动器：`packages/core/agent-loop/src/agent.ts:112` `ReactLoopAgent`；`send/followup('next-turn')/steer('next-step', wakeup)/inject('next-step', no wakeup)` `:170-189`；`kick()` = `while (await this.turn()) {}` 且错误被 containment 在驱动边界 `:268-281`。
- B3 pre-step：`:283-317`（认领 inbox `:287`、无模型选择即抛 `:289-291`、`tools.resolve` `:292`、`systemPrompt.assemble` `:294`、**`agent/pre-step` waterfall `:296-306`**、reject 分支 `:308-311`）。
- B4 turn/step：`:327-433`（`turn/start :336`、空首步直接完成 `:356-359`、`step/start :361`、ToolCallRecovery 补齐缺失 `tool/result` `:376-381`、`agent/turn-stopping` serial `:396`、`turn/end` 带 reason `:422`）；`:435-610`（`prepareRequest :445`、`system/message`+`user/message` 同步准入 `:459-477`、流 `:490-497`、中断且已有前缀→`assistant/message` 带 `interrupted: true` `:502-519`、否则 `assistant/attempt`（log-only）`:521-530`、**`agent/request-error` 仅 `action?.kind === 'retry'` 才重试 `:548-563`**、`ctx.tools.execute(...) :588-593`、additionalContexts→inbox next-step `:594-596`）。
- B5 请求从日志派生：`:656-744`（`agent/request` waterfall 已标 deprecated `:630-633`；`llm.prepareCall :644`；NO_ADAPTER 容忍中间件 `:646-650`；`request/header` `:677-690`；`developer/message` 工具增删 `:693-705`；`request/context` `:717-723`；**`session.deriveMessages()` `:728`**；deepFreeze `:729-734`；`Object.freeze(request)` `:735-742`）。
- B6 崩溃修复归属 agent 层：`packages/core/agent-loop/src/index.ts:797-801` 冷读后追加 `interruptedTurnClosers(persisted)`；`:787-792` 先 `persistence.open(id,'write')` 排斥并发 resume；`:752-758` 无持久化不能 resume；`:641-642` 初始化失败不得释放已排队输入（`keepInbox: true`）。
- B7 循环本体无步数/轮次上限（agent.ts 通读未见 maxSteps 类常量）——是否有别的插件提供预算：**未核实**。

### C. 会话日志与「模型可见⟺已记录」（→ §2 D3/D5）

- C1 规则出处：`docs/architecture.md:130`「**Model-visible means logged.** Every model request must be reconstructable from the log. New model-visible inputs require session events.」
- C2 surface/log-only 二分：`packages/core/session/src/surface.ts:50-56` `SURFACE_EVENT_TYPES` = system/message、developer/message、user/message、assistant/message、tool/result 五种；`:72-76` 必须 `surfaceOp` 才是 surface；`:302-327` 非 surface 事件不得携带 `surfaceOp/sourceEventSeqs`；`:594-609` `foldSurface`。
- C3 信封与不可变：`packages/core/session/src/index.ts:203-244` 固定键集 `type/seq/time/data(+surfaceOp/sourceEventSeqs/ignorable)`；`:806-837` `append()`（surface 类型必须带意图 `:809`、data JSON 快照 `:817-820`、deepFreeze `:827-833`、先校验后提交 `:834-835`）；`:892-912` `commit()`。
- C4 未知事件不静默丢弃：`:849-866` `#appendRecord` 给 `plugin:` 记录打 `ignorable: true`（`:861`）；`:447-515` plugin record 语法，`:479-481`「Only production source under `packages/experimental/` may call this function; the `verify-plugin-record-callers` gate rejects any other」；`known-event-types.ts:8-20` 注释说明读路径对未知类型拒绝重建。
- C5 已知持久事件 63 种：`known-event-types.ts:22-86`（approval/asked、approval/decided、compaction/*、hook/invoked、hook/result、llm/retry、permission/preset、sandbox/mode、tool/call、tool/result、tool/ptc-dispatch…）；`:89-91` 消息投影事件 `MESSAGE_PROJECTION_EVENT_TYPES = {'image/offload'}`；缺失投影插件的记录→抛错 `surface.ts:529-531`、`:699-711`。
- C6 工具结果先落日志再进上下文：`packages/core/tools/src/batch.ts:243-250` 执行前记 `tool/call`；`:252-266` 提交 `tool/result`（`surfaceOp: 'append'`，`sourceEventSeqs: [callSeq]`）。
- C7 中间件不能改写请求：`packages/llm/llm/src/index.ts:62-76`——循环构造的请求带进程内 `markAgentLoopRequest` 身份且 deep-frozen（`:67-72`），监听者只读不改；Cordis waterfall 的 `next()` 零参、不能替换参数（`vendor/cordis/src/events.ts:246-261`）。
- C8 残余缺口（需在正文写明）：①`llm/stream` 监听者可以「yield your own chunks to short-circuit」（`packages/llm/llm/src/index.ts:65-66`），即插件可用未入日志的输入自行调模型；②适配器侧变换与 provider 原生行为在日志之外；③非循环构造的请求不带标记。

### D. 能力接缝与 Cordis（→ §2 D12）

- D1 三角色协议：`docs/architecture.md:138-140`（Service Definition / Provider / Consumer）；`:11`「There is no privileged core to patch」。
- D2 派发模式：`vendor/cordis/src/events.ts:31` `DispatchMode = 'emit'|'parallel'|'serial'|'bail'|'waterfall'`；`:191-196` parallel（allSettled→AggregateError）；`:214-220` serial；`:228-234` bail；`:246-261` waterfall（第二次调 `next()` 抛错；不调 `next()` 即否决后续链 `:240-241`）；`:263-270` 监听者是 fiber 持有的 effect（卸载自动回收）。
- D3 接缝替换实例：`packages/shell/bash-sandbox/src/index.ts:38-44`「Registers as `ctx.shell` in place of the local executor … the tool layer is unchanged」；`packages/fs/fs-sandbox/src/index.ts:47-53`「loading it INSTEAD OF `dsh-fs-local` … is the whole swap」。

### E. 工具注册与执行管线（→ §2 D4）

- E1 注册表：`packages/core/tools/src/index.ts:99-100` `ToolsService extends Service`；`:101-104` Config 只剩 `z.never()`（mode 已移除，改由执行器插件决定）；`:128-153` `register()`（必须声明 `output {schema, render}`；保留名 `run_code` `:145-147`）；`:162-189` `restrict()`（须 scoped ctx；未知名失败 `:180-183`）；`:264-297` `resolve()` 步级准入（`when` 条件）；`:325-350` `setExecutor()`「Only one tool executor may be registered in each scope」`:328`。
- E2 管线：`packages/core/tools/src/pipeline.ts:62` `ToolExecutionPipeline`；`:190-233` `prepare()`：`tools/pre-execute` waterfall `:199-202` → `ask` 走 `serviceAsk` `:203-205` → **允许后才查单调守卫 `:213`** → 拒绝→`Error: ${denialReason}` 的 isError 结果 `:215-225`；`:295-325` `dispatch()`（`tools/execute` waterfall `:299-302`）；`:336-364` `complete()`（projectContent→postExecute→finish）；`:486-525` `postExecute()`（accept/block/additionalContexts）；`:537-567` 输出 schema 校验→`ToolOutputError`。
- E3 审批失败即拒：`:421-473` `serviceAsk()`——无 `ctx.approval`→deny「requires approval (not yet supported)」`:436-442`；无 agent→deny `:443-448`；仅 `allowed-once` 放行，`rejected/cancelled/unavailable` 一律 deny `:457-471`。
- E4 并发：`packages/core/agent-loop/src/constants.ts:6` `DEFAULT_MAX_PARALLEL_TOOL_CALLS = 10`；`pipeline.ts:105-114` `executionMode()` fail-closed（仅 `isConcurrencySafe` 严格 `true` 才并行）；`batch.ts:50-97` 独占 barrier vs 并行组；`:117-234` `runGroup()` 有界滚动池+开始前重分类 `:186-201`。
- E5 MCP 走同一管线：`packages/mcp/mcp-client/src/tools.ts:177` `ctx.tools.register(definition)`；命名 `mcp__<serverName>__<rawName>` `:8`、`:92`；inputSchema/outputSchema 透传 `:149-150`；传输仅 stdio `packages/mcp/mcp-client/src/index.ts:163` 与 streamable-http `:178`（无 SSE）；`packages/mcp/mcp-client/README.md:12`「No server is enabled by default … Server instructions join the logged system prompt as literal text; MCP prompt templates are unsupported.」
- E6 PTC（programmatic tool calling）默认关闭：`packages/bundle/base/cordis.patch.yml:517-519`（`tool-executor-ptc … disabled: true`）。

### F. 沙箱与权限（→ §2 D8）

- F1 强制在 prompt 之外：工具管线级（E2/E3）+ OS 级沙箱；prompt 里只有「策略说明文字」：`packages/sandbox/sandbox-policy/src/index.ts:60-79` `renderPolicyContext`、`packages/interaction/user-approval/src/index.ts:74-76` 两句模型可见陈述。
- F2 默认档：`packages/bundle/base/cordis.patch.yml:243-247` `mode: !!js process.env.DSH_PERMISSION_MODE ?? 'workspace-write'`、`workspaceRoot: !!js process.cwd()`；`:259-262` approval `policy: … === 'danger-full-access' ? 'never' : 'ask'`；`:264-276` 三预设（read-only/ask、workspace-write/ask、danger-full-access/never）。插件级 fail-safe 默认是 read-only：`sandbox-policy/src/index.ts:137`。
- F3 沙箱词表只管文件效果：`packages/sandbox/sandbox/src/index.ts:24-29`「Network and process visibility are outside this vocabulary」；`:1-4`「Containers, microVMs, and remote execution replace the surrounding capability seam instead; this service shares the host kernel and filesystem」。
- F4 失败即拒：`sandbox/src/index.ts:168-173`「`confine` must return enforcing argv or fail closed …; silent unconfined passthrough is forbidden」；`:132` `SANDBOX_UNAVAILABLE`；`packages/sandbox/sandbox-local/src/index.ts:325-344` `confine()`；`:506-510` 无可用 runner 即抛；`:513-524` `chainVerdict`；`:527-554` `probeRunner`。
- F5 平台链：`sandbox-local/src/index.ts:160-167` `linux: ['bwrap','landlock']`、`darwin: ['seatbelt']`、`win32: ['windows-acl']`；`:178-189` 静态强制等级（windows-acl = `partial`）；profile：`profiles.ts:16-23` bwrap（`--ro-bind / /`、`--dev /dev`、`--unshare-pid`、`--proc /proc`、`--die-with-parent`；workspace-write 加 `--tmpfs /tmp` + `--bind root root`；**无 `--unshare-net`**）；`:30-36` Landlock（readOnly `/`，readWrite `/dev/null`+`/tmp`+工作区）；`:53-60` Seatbelt（`(allow default) (deny file-write*)`）。
- F6 强制等级是「上报的事实」：`sandbox/src/index.ts:67` `SandboxEnforcement = 'full' | 'partial'`；`sandbox-local/src/index.ts:328-335` 运维自配 `runnerCommand` 直接断言 `enforcement: 'full'` 且跳过探测。
- F7 bash 包装：`packages/shell/bash-sandbox/src/index.ts:187-189` `ctx.sandbox.confine(['bash','-c',command], policy, signal)`；`:89-133` `danger-full-access` 直接放行；runner 失败→抛 `SandboxUnavailableError` `:120-123`；结果带 `{mode, denied, enforcement}` `:124`。
- F8 审批服务：`packages/interaction/user-approval/src/index.ts:1-3`「Missing answerers fail closed; grants apply only to the requested action」；`:68` `ApprovalPolicy = 'ask' | 'never'`；`:242-261` `request()` 须在 open turn 内，落 `approval/asked` + `approval/decided` 审计对；`:293-333` `decide()`：`never` 在派发前确定拒绝 `:301`；waterfall `approval/request` 兜底 `'unavailable'` `:307-310`；非法返回值归一为 `unavailable` `:314`；answerer 抛错→`unavailable` `:317`。
- F9 默认组合下审批只用于「越权升级」：`packages/shell/tool-bash/src/index.ts:9-10`「TODO(permissions): deployment policy belongs in `tools/pre-execute` and sandboxing executors」；`:228-248` `approveBashEscalation` 经 `ctx.approval`；base 内无 per-command allow/ask 策略插件（`tools/pre-execute` 监听者 grep：base 内仅 tool-jobs 等，无权限判定监听）。
- F10 文件工具围栏不是安全边界：`packages/fs/fs-sandbox/src/index.ts:10-18`「This is containment, not a security boundary; kernel-grade isolation of untrusted CODE stays `ctx.shell`'s job」；`:156-178` `checkedTarget`（重规范化→包含性检查→`FS_SANDBOX_DENIED`）。
- F11 read-before-edit 默认不启用：`packages/bundle/base/cordis.patch.yml:292-294`（`fs-observation-policy … disabled: true`）；`docs/tool-catalog.md:33`「the shipped compositions leave its row disabled, so mutations are unconditional unless a deployment enables it」；机制本体 `packages/fs/fs-observation-policy/src/index.ts:115-141`。
- F12 子代理权限只收不放：`packages/subagent/subagent/src/child-agent.ts:249-256` `captureDelegatedPolicyOverrides`（approval 钉 `'never'`）；`:267-280` 以 `source: 'delegation'` 事件写入子会话日志；`:49-55` 深度上限 `SubagentDepthError`。

### G. 子代理编排与上下文隔离（→ §2 D7）

- G1 spawn = 零父上下文：`packages/subagent/subagent-spawn-in-process/src/index.ts:1-7`、`:45-46` `inheritsParentContext = false`。
- G2 fork = 父日志「已完成轮次前缀」作种子：`packages/subagent/subagent-fork-in-process/src/index.ts:1-8`；`:46-53` `completedTurnPrefix`（截止最后一个 `turn/end`）；`:67-68` `inheritsParentContext = true`；`:72-77` 种子创建时捕获一次并入子持久转录。
- G3 默认组合挂两后端：`packages/bundle/base/cordis.patch.yml:374-403`（spawn→工具名 `subagent`，fork→`subagent_fork`，「Fork omits model-selection arguments for KV Cache reuse」`:395-403`）；`:366-369` agent-team `maxTasks: 256`。其余四后端（acp/codex/claude-code/dsh-sdk）在 base 之外。
- G4 远程执行经接缝整体替换：`packages/ssh/ssh/README.md:12`（POSIX host↔POSIX SSH host，校验 helper 摘要）；`packages/ssh/subprocess-ssh/README.md:12`；`packages/ssh/sandbox-ssh/README.md:12`（远端选自己的本地沙箱后端）；`packages/ssh/fs-ssh/README.md:12`。

### H. LLM 适配层（→ §2 D2）

- H1 `packages/llm/llm/src/index.ts:354` `LlmRuntime extends TypertRemoteService`；`:401` `registerAdapter`；`:960-968` `prepareCall`；`:1170-1184` `stream()` = `ctx.waterfall(this, 'llm/stream', options, …)`；`:96` `LlmError`（AUTH/RATE_LIMIT/NO_ADAPTER）。
- H2 多供应商：`packages/llm/llm-pi-ai/README.md:34`「registering a route another adapter already owns fails plugin loading」；`:38` `apiKeyEnv` 每请求经凭据接缝解析、MISSING_CREDENTIAL、重试「five retries」；`src/provider-data.generated.ts` 42 条 provider 路由；`:247-264` Known Limitations（`:255` 图片字节上限重启 prompt cache、`:258` provider 原生发现绕过凭据接缝、`:261` `headers` 可携带脱敏器看不到的凭据）。
- H3 补丁依赖：`patches/@earendil-works__pi-ai@1.3.0.patch`（取消 anthropic-messages/bedrock/mistral/openai-completions 上对 tool-call delta 的 eager `parseStreamingJson`）。

### I. 压缩与上下文管理（→ §2 D3）

- I1 `packages/compaction/compaction-basic/README.md:12`（最旧历史摘要、保留近期、溢出后压缩重试、`/compact`、一次额外模型请求、不能缩 system prompt/tools/prefix）；`:64` 默认触发 `floor(min(W×0.8, W−O−B))`、`B=65,536`、保留 `W−O` 的最新 16%；`:68`/`:70` 字段默认。
- I2 触发点：`packages/compaction/compaction-basic/src/index.ts:157` `ctx.on('agent/pre-step', …)`；`:213-217` `agent/request-error` 只认 `CONTEXT_WINDOW_EXCEEDED_CODE`；`:241`/`:256` 返回 `{ kind: 'retry' }`；`:303`/`:347` 先 `toolResultPruner.pruneSession`。
- I3 默认组合的分级漏斗：`packages/bundle/base/cordis.patch.yml:419-443`（spill-policy `maxInlineTokens: 12500` `:425`；tool-result-pruner `thresholdChars: 8192 / headChars: 4096 / tailChars: 1024` `:433-438`；image-offload `:442-443`）；`:416-417` timeout-policy；`:428-429` session-checkpoint-policy；`:456-460` repeat-tool-reminder `thresholds: [3, 5, 8]`。
- I4 自认未决：`compaction-basic/README.md:269-271`（默认比例「no corpus-backed guidance」；tokenizer 精确计量「deferred」，四字符/token 启发式低估 CJK 与 JSON Schema；仅规范化错误才触发恢复）。

### J. hooks / skills（→ §2 D4）

- J1 hooks 在 experimental：`packages/experimental/hooks-claude-code/README.md:12`、`:35`（「a native plugin has the full harness API, while this bridge runs only the reference tool's command-hook subset」）；`packages/experimental/hooks-codex/README.md:12`（五个钩子点）；`packages/experimental/hook-protocol/README.md:12`（「Only command hooks run; `http`, `mcp_tool`, `prompt`, and `agent` handlers are skipped with a warning」）。base bundle 未挂 hooks（99 行中无 hook 行）。
- J2 skills 渐进披露：`packages/skill/skill/README.md:12`、`:37`（按需加载全文）；`packages/skill/skill-filesystem/README.md:36`（`<name>/SKILL.md` 或 `<name>.md` + YAML frontmatter 必填 `name`/`description`）；`:50-51` 根 `.dsh/skills`、`.agents/skills`；`:147`「Discovery is one level deep」；`packages/skill/tool-skill/README.md:12`（首请求前落一份持久目录）。

### K. 待核实清单（写作前必须处理或标注「未核实」）

- K1 **已结（仓内文档漂移 1 条）**：`docs/tool-catalog.md:33` 称「`dsh-base` and the Web `standard` preset enable [apply_patch]」，但四个已发布组合全部 `applyPatch: false`——`packages/bundle/base/cordis.patch.yml:296-300`、`packages/bundle/web-app/presets/standard.patch.yml:27-31`、`presets/ptc.patch.yml:27-31`、`presets/cordis.patch.yml:30-34`。
- K2 **已结**：capability-seams `docs/capability-seams.md:650-651` 表头（`| ctx key | Role | Owner | Implementations | Direct consumers | Companion plugins | Note |`），`:652` 起共 109 行 = seam 36 / core 62 / service 10 / bundle 1，`:727` 为 `ctx.agentLoop` 的 bundle 行；event-producer-consumer `docs/event-producer-consumer.md:11-12` 表头，`:13-102` 共 90 行已声明事件，`:76` `session/event` 31 个监听包，**`:22` `agent/pre-step` 为 19 个监听包（旧 ONBOARDING-0.2-DELTA §3.2 称 20；`docs/event-producer-consumer.zh.md:24` 同为 19）**，`:110-120` 11 个未声明事件字符串（含 `agent/request`：agent-loop 仍 waterfall 派发、compaction-basic 监听，与 B5「已标 deprecated」并存=治理尾巴）。session-format-status / config-catalog 计数见 L 节。

### L. 落盘后补充核实（→ 各节）

- L1 默认 web 预设 `standard`：`packages/bundle/web-app/presets/standard.patch.yml:5-9`（id standard、order 1）；`:11-14` persona「You are a coding agent powered by the {{model}} model.」；`:21-26` tool-bash/tool-pwsh；`:27-31` tool-fs `applyPatch: false`；`:40-43` skill-filesystem+tool-skill；`:48-68` planning 组（plan-mode）；`:86-111` delegation 组（tool-subagent-control、tool-subagent `modelSelection: true, modelDiscovery: true` `:96-100`、tool-subagent-fork、workflow-ptc、tool-workflow）；`:112-113` tool-ask-user；`:118-122` tool-web。静态计数约 31 个模型可见工具（未启动实测，不含 base 侧 mcp-resources 的 3 个）。（D1/D4）
- L2 宿主组合把 agent 面让给预设：`packages/bundle/web-app/cordis.patch.yml:478-483`「the agent plane moves behind agent presets」（宿主层工具行 disabled）；`:517-520` 宿主层 tool-fs/tool-fs-search disabled；`:594-601` agent-preset-registry `default: standard`；`:153-154` mcp-manager；`:183-184` webserver；`:201-202` web-runtime；`:161-168` cordis-host-runner/cordis-inspect-providers；`:37-39` desktop telemetry 与 `:49-51` product-analytics 仅 desktop 启用。（D4/D13/D14）
- L3 其余 profile：`packages/bundle/headless/cordis.patch.yml:15-20`（headless-startup/headless-runner）；`packages/bundle/sdk-app/cordis.patch.yml:17-18`（sdk-jsonrpc-server）、`:32-40`（workspace-dependencies/skill-office）；`packages/bundle/acp-app/cordis.patch.yml:15-16`（acp）；`packages/bundle/sdk-minimal/cordis.patch.yml:33-34`（sandbox-local）、`:38-39`（fs-local）、`:70`（sandbox-policy）、`:139-145`（agent-loop + tool-bash-persistent）= 独立完整树；`packages/bundle/README.md:12`。预设四件：`standard`/`ptc`（`presets/ptc.patch.yml:125` 挂 tool-executor-ptc）/`cordis`（`presets/cordis.patch.yml:122` 挂 tool-cordis）/`minimal`。（D14）
- L4 36 个 seam 键（`docs/capability-seams.md` Role=seam 行）：forge、worktrees、workingDirectory、mcpResources、browserUse、computerUse、attachments、llm、deepseekLlmApiExtensions、sessionPersistence、credentials、deepseekAccount、authorization、sessionTelemetry、storage、sessionQuery、fileReferences、sessionTitle、userQuestions、skills、subprocess、shell、terminals、sandbox、approval、ptcRuntime、fs、compaction、subagents、speechToText、jobs、web、spillStore、directoryPicker、workflowEngine、lsp。**无 memory/RAG/embedding 族**（53 族清单无对应目录）。（D5/D9/D12）
- L5 native 层改名实证：`native/system/packages/entry/src/main.c`、`flock.c`、`flock.ts`、`index.ts`，平台包 darwin-arm64/darwin-x64/linux-arm64/linux-x64/entry（旧文档路径 `native/landlock-run/` 已不存在）。（§1）
- L6 钩子位监听者（grep `packages/*/*/src`）：`tools/pre-execute` → deliverables/workspace-changes、experimental/auto-review、hooks-claude-code、hooks-codex、liveshare fork-enforcement、tool-cordis api-catalog、jobs/tool-jobs；`tools/post-execute` → client ui-tool、claude-code-mods、hooks-*、tool-cordis、tool-fs-search、tool-fs read-image、repeat-tool-reminder、spill-policy；`approval/request` → acp、api/remotes、api/session-controller、client/ui-approval、tool-cordis、user-approval、sdk/protocol、sdk/server。（文档矩阵 `docs/event-producer-consumer.md:89`（pre-execute 6 包）/`:88`（post-execute 6 包）/`:32`（approval/request 3 包）只收包级声明，应用层与间接注册不在内——文档 `:8` 自述「Application listeners are outside this package matrix」。）（D4/D8）
- L7 子代理权限与深度：`packages/subagent/subagent/src/child-agent.ts:33-55`（`SubagentDepthError`/`resolveChildDepth`）、`:211-218`（child persona + `childCtx.tools.restrict(composition.toolFilter)`）、`:221-236`（`DelegatedPolicyOverrides`）、`:249-256`、`:267-280`；`packages/subagent/subagent/src/manager.ts:305`（深度解析）、`:322`（捕获委托策略）、`:747`（写入子会话）、`:1120`（子代理自有事件切片）。（D7/D8）
- L8 Windows 沙箱自述：`packages/sandbox/sandbox-windows-acl/src/index.ts:27`「writes are restricted; reads, network, and process visibility are NOT」；权限预设 `packages/interaction/permission-presets/src/index.ts:76` `AUTO_PRESET = 'auto'`（实验性，base 三预设之外）。（D8）
- K3 AGENTS.md / docs/testing.md / CI（.github/workflows、lefthook.yml、Makefile）/ benchmarks/ 的测试与门禁事实（→ D10/D11）。
- K4 持久化后端（session-persistence-jsonl / session-query-sqlite / storage-json / storage-sqlite）、credentials-local（.env 明文？）、otel 遥测（→ D5/D8/D13）。
- K5 Python SDK / SDK server / ACP / apps（cli、desktop、web）形态（→ D14）。
- K6 步数/轮次预算是否存在（B7）、D2 模型路由（agent-default-model、llm-retry）、D6（goal / plan-mode / todo / workflow）。
