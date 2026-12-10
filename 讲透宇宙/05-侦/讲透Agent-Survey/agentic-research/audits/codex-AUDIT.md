# openai/codex 系统架构审计报告

> 审计对象：`/usr-data/data2/repos/agent-repos/openai/codex`，HEAD `7219fd735bef2f9cfd0363fecdbbb212e3df5255`（2026-09-30，"Use server authentication for explicit remote session commands (#49624)"）。
> 审计日期：2026-11-26。审计框架：`audits/DISPATCH-AUDIT.md`（D1-D14）。本地克隆为 shallow（depth=1），提交历史/作者分布类指标**无法从 git 取证**，相关判断标注"未核实"。
> 旧知识产物：`work4ai/讲透宇宙/05-侦/讲透Agent/openai_codex/deepwiki/`（2026-11-13 抓取，81 页 TRUE_100）仅作导航；所有机制描述已回源码核实，版本差单列于 §2.15（9 条）。
> 纪律：源码锚格式 `相对路径:行号`（相对仓根；`codex-rs/` 前缀省略时以 `cr/` 开头表示，如 `cr/core/src/lib.rs:1`）；同一条目内首次给出全路径后，其后的裸 `:N` 与短文件名（如 `spec_plan.rs:1269`）续引同一文件。书页锚 `(书名 p.N)` 取自速查表。

## 状态行（断点续写用）

- [x] §1 项目画像
- [x] §2 优缺点分析（D1-D14）
- [x] §3 适合 / 不适合场景
- [x] §4 可行性评估
- [x] §5 改进方案
- [x] 附表 横向对比速查表

---

## 1. 项目画像

### 1.1 一句话定位

Codex 是 OpenAI 的本地编码 agent（"a coding agent from OpenAI that runs locally on your computer"，`README.md:1`）。剥掉产品外壳，它是一套**以 `codex-core` 为内核、以 app-server 协议为统一出入口的多前端 Rust harness**：`core` 自述为 "the business logic for Codex… used by the various Codex UIs written in Rust"（`cr/core/README.md:3`）。任务边界是封闭域——仓库内的编码工作（shell、补丁、MCP 工具、搜索）；它不筛选"任务是否适合 agent"，而是用"项目信任 + OS 级沙箱 + 审批"三道闸约束执行的副作用（D1 判断见 §2.1）。

### 1.2 架构速览（依赖方向自上而下）

```text
前端   TUI(ratatui)            exec(无头)              外部客户端(Python SDK / IDE / Desktop)
          │ codex-app-server-client │ InProcessAppServerClient          │ JSON-RPC (stdio / ws)
          ▼                         ▼                                   ▼
        app-server ──────── app-server-protocol(v2) · app-server-transport
          │ codex-core
          ▼
内核    core：session(turn loop) · tools(registry/orchestrator/handlers) · context+compact · agent · guardian
          ├─ 扩展面：hooks · skills · MCP(codex-mcp + rmcp-client) · core-plugins · ext/* · memories · code-mode(V8)
          ├─ protocol：Op/EventMsg · AskForApproval · SandboxPolicy · ModelInfo
          ├─ sandboxing(manager/seatbelt) → linux-sandbox(bwrap + seccomp) / windows-sandbox-rs
          ├─ 模型层：model-provider · models-manager(models.json) · model-provider-info(WireApi)
          └─ 状态层：rollout(JSONL) · state(SQLite) · history · thread-store
```

依赖方向的源码证据：

- **TUI 不直接依赖 `codex-core`**，只依赖 `codex-app-server-client`、`codex-app-server-protocol`、`codex-core-plugins`（`cr/tui/Cargo.toml:32,34,42`）；连接目标三态 `Embedded | LocalDaemon | Remote`（`cr/tui/src/app_server_connection.rs:19,23,45`）。
- **exec** 同时依赖 app-server client 与 core（`cr/exec/Cargo.toml:28-32`），以 `InProcessAppServerClient` 进程内起服务（`cr/exec/src/lib.rs:18-24`）。
- **app-server** 才是持有 `codex-core`、transport、thread-store 的宿主进程（`cr/app-server/Cargo.toml:46,88,94`）。
- CLI 子命令面在 `cr/cli/src/main.rs:143` 起：`AppServer` 仍标 "[experimental]"（`:169-170`），`ExecServer` 标 "[EXPERIMENTAL]"（`:235-236`）。

### 1.3 三前端与两个 SDK 的真实关系

| 入口 | 机制 | 锚 |
|---|---|---|
| `codex`（TUI） | 经 app-server-client 连接内嵌 / 本机 daemon / 远程 | `cr/tui/src/app_server_connection.rs:19,23,45` |
| `codex exec` | 进程内 app-server；`--json`（别名 `--experimental-json`）输出 JSONL | `cr/exec/src/lib.rs:21`；`cr/exec/src/cli.rs:58-65` |
| `codex app-server` | JSON-RPC v2，stdio/ws；"All active API development should happen in app-server v2" | `cr/cli/src/main.rs:169-170`；`AGENTS.md:269` |
| Python SDK | `codex app-server --listen stdio://` + 由 schema 生成的类型模型 | `sdk/python/src/openai_codex/client.py:215,256` |
| TypeScript SDK | spawn `codex exec --experimental-json`，stdin/stdout 交换 JSONL | `sdk/typescript/README.md:5`；`sdk/typescript/src/exec.ts:92` |

两个官方 SDK 走的是**稳定度不同的两条通道**：Python SDK 走 schema 化的 app-server v2，TypeScript SDK 走仍带 experimental 前缀的 exec JSONL。协议本身在快速演进——`thread/rollback` 已整体移除、改为 `thread/revert`（`cr/app-server/README.md:345-347`）。

### 1.4 技术栈

- 语言与构建：Rust edition 2024（`cr/Cargo.toml:167`），Cargo workspace 155 个成员 crate（`cr/Cargo.toml:2` 起 members 列表，tomllib 解析计数），另有 Bazel 构建与 Starlark 189 文件。workspace 版本恒为 `0.0.0`（`cr/Cargo.toml:162`；`cr/core/src/config/mod.rs:267`），**发布版本号不在源码清单里**。
- 依赖重量：`Cargo.lock` 1,473 个 package；内嵌 V8（`v8 = "=150.4.0"`，`cr/Cargo.toml:543`；`deno_core_icudata`，`:368`）专供 code-mode；另有 ratatui、rmcp、tonic/prost、tokio、SQLite。
- 许可：Apache-2.0（`LICENSE:1`；`cr/Cargo.toml:168`）；TUI 含 Ratatui 衍生代码（MIT，`NOTICE`）。

### 1.5 体量数字（HEAD 7219fd7）

- 规模：tracked 文件 8,840（`git ls-files` 计数）；Rust 5,023 文件 / 197.6 万行（含测试与 snapshot）；TypeScript 761 文件、Python 197 文件、snapshot 1,480。非测试 Rust 行数按 crate：tui 35.9 万、core 24.4 万、ext 5.4 万、core-plugins 4.8 万、exec-server 4.5 万、app-server 6.2 万、app-server-protocol 3.6 万、network-proxy 2.9 万、windows-sandbox-rs 2.9 万、codex-mcp 2.5 万、rmcp-client 2.5 万。
- 测试：Rust 测试文件 1,756；`core/tests/suite` 224 个集成测试文件；`.github/workflows` 32 项（rust-ci、rust-ci-full-nextest-platform、bazel、postmerge-ci、blocking-ci、cargo-deny 等）。
- 提交活跃度 / bus factor：**未核实**（本地为 shallow 克隆，仅 1 个提交，作者 `cooper-oai`，2026-09-30）。

### 1.6 成熟度信号

- 正向：测试量大且强制（"Features that change the agent logic MUST add an integration test"，`AGENTS.md:116`）；跨平台三系统为硬要求（`AGENTS.md:317`）；破坏性变更面被显式登记（`AGENTS.md:102-110`）；CI 含 cargo-deny 与多平台 nextest。
- 负向：仓库内几乎无用户文档——`docs/sandbox.md:3` 只是 3 行外链桩，`AGENTS.md:32` 明言 "Do not add general product or user-facing documentation to the `docs/` folder"，`CHANGELOG.md:1` 只指向 releases 页。**文档与源码的一致性只能靠 developers.openai.com，仓内不可审计**。
- 自定规则与现实有落差：模块目标 <500 行、上限 800 行（`AGENTS.md:49-61`），而 `cr/core/src/session/mod.rs` 5,160 行、`cr/core/src/config/mod.rs` 4,960 行、`cr/protocol/src/protocol.rs` 6,457 行、`cr/protocol/src/permissions.rs` 4,674 行。
- 平台约束：Linux 沙箱的 seccomp 架构过滤仅覆盖 x86_64/aarch64，其余架构 `unimplemented!()`（`cr/linux-sandbox/src/landlock.rs:286-292`）。

---

## 2. 优缺点分析（按 D1-D14）

写法：每条先给 Codex 的选择与源码锚，再对照方法论给判定（优势 / 偏差 / 风险）。任务书点名的专项按主题排布，括注其归属的 D 维度。

### 2.1 定位边界（D1）

Codex 把自己限定为"本地编码 agent"（`README.md:1`）：流程封闭（读仓→改文件/跑命令→交付补丁），路径开放（模型自主编排工具）。它不做任务适用性过滤，而是把"不适合"的情形交给三道闸——项目信任决定审批策略（`cr/core/src/config/mod.rs:3742-3747`）、OS 沙箱限定副作用、用户或自动审查兜底。对照 retail p.360（任务过滤）：Codex 的答案是**用基础设施替代任务筛选**。优势是通用性强；风险是误配任务（例如必须写工作区外、必须联网的任务）只能靠反复审批或失败暴露出来。

### 2.2 Agent loop / turn / 协议事件（D3）

- 协议：`Op`（提交操作，`#[non_exhaustive]`，`cr/protocol/src/protocol.rs:589-590`）与 `EventMsg`（`:1358`）构成双向事件面；`Op` 含 `Interrupt`（`:593`）、`ExecApproval`（`:671`）、`Compact`（`:735-738`）、`ApproveGuardianDeniedAction`（`:749-750`）、`RunUserShellCommand`（`:755`）。
- 循环：`run_turn`（`cr/core/src/session/turn.rs:163`）先做预采样压缩（`:183`）、SessionStart hooks（`:322`）、UserPromptSubmit hooks（`:368`），注释明言 "Only speculate after hooks accept the turn"（`:380`）；随后进入 `loop`（`:426`）：吸收运行中追加或改向的输入（`:430-449`）→ 从 `clone_history()` 组 prompt（`:516-522`）→ `run_sampling_request`（`:524`）→ 模型需后续推理时接纳邮箱投递（`:543-550`）→ roll over 判定：请求新窗口或 token 触顶（`:601-603`）→ turn 内自动压缩（`:613`）→ Stop hooks（`:655`）→ turn 末压缩（`:715-755`）。并行工具用 `FuturesOrdered` 跟踪在途调用（`:2589`），turn 收尾前排空（`:3162-3171`）。
- 判定：优势——中断、审批、压缩都是协议事件，前端无需理解内核；steering 与压缩在循环内一等支持。偏差——对照 building p.410（harness 优先），方向正确，但实现集中于一个 3,212 行文件。风险——源码自陈正确性依赖压缩质量："as long as compaction works well … we shouldn't worry about being in an infinite loop"（`:612`）；turn 末压缩失败只告警并保留已完成 turn（`:753`），死循环防护是概率性的。

### 2.3 上下文管理与压缩（D3）

- 模型可见上下文有成文规则：单条目不超 10K token、注入片段必须是 `core/context` 下的 struct（`AGENTS.md:91-100`）——把"上下文卫生"制度化为评审规则。
- 压缩：保留的近期用户消息上限 `COMPACT_USER_MESSAGE_MAX_TOKENS = 20_000`（`cr/core/src/compact.rs:58`）；`InitialContextInjection` 决定压缩后是否重注入初始上下文（`:60-75`）；turn 内压缩把初始上下文插到最后一条真实用户消息或摘要之前（`:597-599`）。
- 两条实现路径：本地内联摘要（`run_inline_auto_compact_task`，`cr/core/src/compact.rs:113`）与远程 V2，由 `cr/core/src/tasks/compact.rs:48-58` 按 provider capability 分发，而该 capability 仅在 `is_openai()` 或 Azure Responses 域名下为 V2（`cr/model-provider/src/provider.rs:461-468`）。**换 provider 的第一处降级：远程压缩失效，退回本地摘要。**
- 前后置 hooks：PreCompact / PostCompact（`cr/core/src/compact.rs:184-199, 211-222`）；token 预算模式下模型可主动开新窗口（`NewContextWindow` / `GetContextRemaining`，`cr/core/src/tools/spec_plan.rs:1220-1223`）。
- 判定：优势——双触发（turn 内 + turn 末阈值，`turn.rs:716-723`）、可 hook、模型可自管窗口，比 claude-code p.138-140 所述的被动膨胀更主动。风险——摘要有损且不可审计，20K token 之外的细节能否回来取决于摘要模型；长任务应以外部账本为准而非依赖摘要。

### 2.4 工具注册、暴露与审批管线（D4 / D8）

- 装配：`build_tool_router`（`cr/core/src/tools/spec_plan.rs:123`）依次装入 core 工具（`:151`）、MCP 工具（`:153`）、MCP 暴露策略（`:161-167`）、扩展执行器（`:168-173`）、动态工具（`:174`）、hosted 工具规格（`:175-179`），再 `finalize_tool_router`（`:181`、`:349`）。
- 暴露枚举 `ToolExposure`（`cr/tools/src/tool_executor.rs:51-80`）：`Direct` / `Deferred` / `DeferredModelOnly` / `DirectModelOnly` / `CodeModeOnly` / `Hidden`；延迟工具经 `tool_search` 按需发现（`spec_plan.rs:370-372`）。这是对 claude-code p.138/140/301-302（MCP 预载约 50K token）的工程回应：工具多不必等于 prompt 长。
- 内建面（`spec_plan.rs:1148-1296`）：`update_plan`（`:1153-1155`）、`request_user_input`（`:1169-1176`，实验开关）、`request_permissions`（`:1216-1218`）、`apply_patch`（`:1269-1272`，依赖模型目录声明 `apply_patch_tool_type`）；shell 在 UnifiedExec 下为 `exec_command` + `write_stdin`（`:1108-1110`）。外部工具不得占用保留名 `exec_command` / `shell_command`（`cr/core/src/tools/registry.rs:387-395`）。
- 分发管线（`cr/core/src/tools/registry.rs:526`）：未知工具名→回模型错误而非崩溃（`:551-572`）；payload 不匹配→Fatal（`:584-600`）；PreToolUse hooks 可拦截或改写输入（`:602-654`）；PostToolUse 仅在成功后触发（`:709-732`），其 block 是"拒绝结果而非撤销已发生的执行"（`:742`），或以 feedback 替换模型可见输出（`:755-771`）。
- 审批执行（`cr/core/src/tools/orchestrator.rs`）：需求匹配出 Skip / Forbidden / NeedsApproval（`:167` 起）→ 选沙箱（`:324-348`）→ 沙箱拒绝 `SandboxErr::Denied`（`:391-393`）→ 升级闸：`Never` / `OnRequest` 下不脱离沙箱重试（`:436-460`）、策略不允许无沙箱执行则直接拒绝（`:461-470`）→ 重新审批（`:486-512`）→ 第二次尝试（`:555`）。
- 自动审查分支（Guardian）：`ApprovalsReviewer` 默认 `User`，可选 `AutoReview`——"uses a carefully prompted subagent to gather relevant context and apply a risk-based decision framework before approving or denying the request"（`cr/protocol/src/config_types.rs:178-190`）；仅当策略为 `OnRequest` / `Granular` 且 reviewer 为 `AutoReview` 时才路由给 Guardian（`cr/ext/guardian-reviewer/src/routing.rs:54-62`）。分工是 "The extension chooses policy and evidence; core enforces permissions and mandatory review requirements"（`cr/core/src/guardian/mod.rs:1-3`）；审查有 90s 超时（`cr/ext/guardian-reviewer/src/lib.rs:41`）与输入预算（`cr/core/src/guardian/mod.rs:70-75`）；否决达到上限会中断 turn，默认不在错误里暴露原因，需设 `auto_review.circuit_break_action = "strict"`（`cr/app-server/README.md:1-8`）。权限授予响应里的 `strict_auto_review` 表示"本 turn 内后续命令仍需审查，除非 permission hook 处理了该请求"（`cr/protocol/src/request_permissions.rs:69-71`）。优势——把"是否放行"交给上下文更全的独立审查者，适合无人值守；风险——审查者也是模型（用模型看管模型），且审查模型默认是 OpenAI 侧 slug，第三方后端需覆盖 `approval_review_preferred_model`（`cr/model-provider/src/provider.rs:161-166`；§2.11）。
- 判定：优势——审批嵌在执行管线里，脱沙箱必须重新过审，没有旁路；保留名防止工具冒充。偏差——默认策略 `OnRequest` 的语义是"由模型决定何时询问用户"（`cr/protocol/src/protocol.rs:993-996`），可信项目默认即此（`cr/core/src/config/mod.rs:3742-3743`），即**审批触发靠模型自觉，硬边界只有沙箱**。

### 2.5 沙箱：多平台差异与权限强制位置（D8）

| 平台 | 机制 | 锚 |
|---|---|---|
| Linux | bubblewrap 构造文件系统视图 + 进程内 seccomp 与 `no_new_privs`；全读策略以 `--ro-bind / /` 打底、可写根再 bind；`--unshare-*`、`--cap-drop ALL`、`--die-with-parent`；失败不回退旧路径 | `cr/linux-sandbox/src/bwrap.rs:1-15, 355-356, 376-382, 396-397, 408-413`；`cr/linux-sandbox/src/linux_run_main.rs:295-298` |
| macOS | Seatbelt，`(deny default)` 起步；只信任 `/usr/bin/sandbox-exec` | `cr/sandboxing/src/seatbelt_base_policy.sbpl:7-8`；`cr/sandboxing/src/seatbelt.rs:58-62` |
| Windows | restricted token 后端（elevated / unelevated 两档）+ MXC；策略无法被所选后端表达时 fail closed | `cr/core/README.md:65-92`；`cr/sandboxing/src/manager.rs:310, 528-534` |

- 强制位置：**OS 沙箱层，而非 prompt 或 harness 自查**。`.git` / `.agents` / `.codex` / `.aws` 在可写根内仍保持只读（`cr/core/README.md:27-29`；`cr/linux-sandbox/src/bwrap.rs:6-7`；清单在 `cr/protocol/src/permissions.rs:40-51`，默认追加只读规则 `:860-863`），这是针对"改配置提权"的完整性保护——只读不等于不可读，项目内 `.aws` 的凭据对模型仍可见（§2.6、P0-2）。符合 security p.27 与 building p.359-361。
- 范围：默认 workspace profile 对 `/` 授予读、仅项目根与临时目录可写（`cr/protocol/src/permissions.rs:819-843`）；网络默认 `Restricted`（`:86-88`）。即**沙箱管完整性与网络，不管机密性**。
- 平台硬约束：seccomp 架构过滤只实现 x86_64 / aarch64，其余 `unimplemented!()`（`cr/linux-sandbox/src/landlock.rs:286-292`）；依赖 PATH 上的 `bwrap` 或随包分发的副本（`cr/core/README.md:52-58`）；WSL2 走常规路径，WSL1 不支持（`:59-63`）；Windows 非提权后端只支持窄子集（`:81-85`）。
- 旧路径现状：Landlock 仅在特性 `use_legacy_landlock` 被显式开启时进入（`Stage::Deprecated`、默认关闭，`cr/features/src/lib.rs:1259-1264`），且文件系统受限的策略下会被直接拒绝（`cr/linux-sandbox/src/linux_run_main.rs:412-419`）。**仓内文档已落后于代码**：`cr/core/README.md:41-50` 仍称 legacy `SandboxPolicy` 配置可按策略形状自动走 Landlock 路径，而实际路由只看上述开关（`codex-rs/sandboxing/src/landlock.rs:54-56`）；源码注释指向的 `docs/linux_sandbox.md` 也不存在（`codex-rs/sandboxing/src/landlock.rs:22-25`；`docs/` 下 16 个文件无此名）。

### 2.6 Secret 处理（D8）

- **环境变量默认全量继承**：`ShellEnvironmentPolicy::default()` 为 `inherit: All` + `ignore_default_excludes: true`（`cr/protocol/src/config_types.rs:261-272`），TOML 缺省同值（`cr/config/src/shell_environment_policy.rs:135-136`）；默认排除模式 `*KEY*` / `*SECRET*` / `*TOKEN*` 只在 `ignore_default_excludes = false` 时生效（`cr/protocol/src/shell_environment.rs:123-131`）。开箱配置下，宿主环境里的各类 API key 会原样进入模型启动的子进程。
- 强制剔除的只有 5 个内部变量（`NON_INHERITABLE_ENV_VARS`，`cr/protocol/src/shell_environment.rs:14-20`），且源码自陈 "it is not a filesystem security boundary"（`:31-32`）。
- `~/.codex/.env` 在启动时并入进程环境，只禁止 `CODEX_` 前缀（`cr/arg0/src/lib.rs:302-314`）→ 放进该文件的密钥同样对子命令可见。
- 凭据落盘：默认 `File` 模式写 `CODEX_HOME/auth.json`，权限 0600（`cr/config/src/types.rs:116-126`；`cr/login/src/auth/storage.rs:162-164, 225`），Keyring / Auto / Ephemeral 可选。0600 只防其他用户；叠加"全盘可读 + Deny 条目仅来自用户显式配置"（`cr/protocol/src/permissions.rs:1819-1839`），且在 `bwrap.rs` / `manager.rs` / `seatbelt.rs` 定向 grep `auth.json|CODEX_HOME` 仅命中 symlink 逻辑，**未发现对凭据文件的默认读屏蔽**——未逐行通读 `bwrap.rs` 全部 3,050 行，此结论的覆盖范围以此为限。
- 脱敏：`redact_secrets` 为 best-effort 四条正则（`cr/secrets/src/sanitizer.rs:4-22`），调用点在记忆管线（`cr/memories/write/src/phase1_output.rs:49-56`、`cr/memories/write/src/rollout_input.rs:173`、`cr/memories/write/src/phase1.rs:422`）、网关拒绝详情（`cr/login/src/gateway_auth_token.rs:101`）与 app-server 的客户端展示（`cr/app-server-protocol/src/protocol/item_builders.rs:58, 173`）；**不作用于发往模型的工具输出**，也无"secrets 零知识"设计（对照 mesh p.296-297）。用户可用的出口是 PostToolUse hooks 的输出替换（`cr/core/src/tools/registry.rs:755-771`）。
- 判定：Codex 对 Lethal Trifecta 的处理是"砍掉网络 + 限制写入"两角（security p.42-43），对"不可信数据进上下文"这一角基本不设防（提示注入防御在指令层，无感知层过滤，对照 theories p.407）。

### 2.7 MCP / skills / hooks / plugins（D4）

- MCP：工具经 `append_mcp_tools` 进入同一注册表（`spec_plan.rs:153-160`），再按会话模式套用暴露策略（直接 / 延迟 / 仅 code-mode，互斥断言在 `:267`）；MCP 资源被包装成 list / read 工具（`:1132-1134`）；CLI 提供 `list / get / add / remove / login / logout`（`cr/cli/src/mcp_cmd.rs:74-81`）。**MCP 工具与内建工具走同一条审批与沙箱管线**，不存在"外部工具降级处理"。
- Skills：以 `SKILL.md` 为标记（`cr/skills/src/mentions.rs:40`）；系统技能随二进制内嵌并安装到 `CODEX_HOME/skills/.system`（`cr/skills/src/lib.rs:55-65`）；只有被显式 `$mention` 的技能才加载 prompt（`turn.rs:1083-1084, 1101`）——默认零预载，符合 claude-code p.301-302 的按需注入取向。风险点：源码对 Guardian 证据**显式关闭**技能/插件 mention 解析，理由是"不把嵌入文本里的 mention 当成注入指令的请求"（`turn.rs:1040-1042`）——作者意识到这是一类注入面，但同样的风险对普通用户输入仍然存在。
- Hooks：12 个事件（`cr/hooks/src/lib.rs:23-36`），其中 9 个带 matcher（`:43-53`）；来源覆盖 System / User / Project（仓内 `.codex/` 目录）/ Plugin / MDM / 云端托管（`cr/protocol/src/protocol.rs:1619-1632`；`cr/hooks/src/engine/discovery.rs:146-152, 408-411`），处理器可为 shell 命令或 MCP 工具调用（`discovery.rs:507, 584`）。**加载期有信任闸**：非托管、非内建的 hook 按内容哈希比对，未确认为 `Untrusted`、确认后被改动为 `Modified`，两者都不注册运行（`discovery.rs:715-721, 796-812`）；绕过须显式 `--dangerously-bypass-hook-trust` 并产生启动告警（`cr/core/src/config/mod.rs:3357-3363`）。但受信之后，命令型 hook 以用户登录 shell `-lc` 执行（`cr/hooks/src/engine/command_runner.rs:390-399`），独立会话、清空环境后回放会话变量（`:412-435`），**运行期不经沙箱**。hook 因此是信任边界的外延：写 hook 等于写一段以用户全部权限运行的代码，且 `-lc` 会加载用户 shell profile。企业管理口是 `requirements.toml` 的 `allow_managed_hooks_only`（`docs/config.md:9-15`）。
- Plugins：`core-plugins` 4.8 万行 + `ext/` 下 16 个 crate 5.4 万行（agent、agent-message-board、connectors、extension-api、git-attribution、goal、guardian-reviewer、guardian-v2、history-notes、image-generation、items、mcp、memories、queue、skills、web-search）。
- 判定：优势——四套扩展面共享一条注册与审批管线，暴露矩阵让"扩展数量"与"上下文成本"解耦。风险——hook 有加载期信任闸但无运行期约束，受信后在沙箱外全权限运行；插件可自带 hooks（`discovery.rs:283-293`，并为既有插件兼容提供 `CLAUDE_PLUGIN_ROOT` 等环境变量，`:265-270`），装插件即等于装 hook；`PermissionRequest` 事件允许程序化替代用户决策，是自动化审批的又一个入口。

### 2.8 code-mode 取舍（D4）

- 机制：模型只见到 `exec` / `wait` 两个工具（`cr/code-mode-protocol/src/lib.rs:52-53`），在 "fresh V8 isolate as an async module" 里用 JavaScript 编排嵌套工具，"no Node, no file system, no network access, no console"（`cr/code-mode-protocol/src/description.rs:20-25`）；默认输出预算 10,000 token（`:29`）；辅以 `store / load`、`notify`、`setTimeout`、`ALL_TOOLS`、`yield_control()`（`:38-44`）。
- 运行时：V8 `=150.4.0` 且启用 `v8_enable_sandbox` feature（`cr/Cargo.toml:543`；`cr/code-mode-runtime/Cargo.toml:26`），JIT 默认开启（"Code mode initializes V8 with JIT enabled by default"，`cr/code-mode-runtime/src/v8_init.rs:18-23`），但因钉版 V8 的 `Array.prototype.sort` 内联缺陷，须以 `--no-maglev --no-turbolev --no-turbo-inline-array-builtins` 关掉受影响路径，直到自建 V8 产物合入上游修复（`:45-49`）——固定版本解释器的维护成本可见一斑；宿主限流 256 在途请求 / 128 活跃 cell（`cr/code-mode-host/src/lib.rs:55-56`）；可进程内、独立进程或 gRPC（`cr/code-mode/src/lib.rs:5-7`）。
- 启用条件：模型目录的 `tool_mode`。bundled 目录 11 个模型中 10 个为 `code_mode_only`（`codex-rs/models-manager/models.json:4` 起），仅 gpt-5.5 为空（`:1349`）；code mode 不可用时回落 Direct（`cr/core/src/tools/mod.rs:87-97`）；被 `CodeModeOnly` 隐藏的内建工具改为嵌套调用（`spec_plan.rs:794, 932-936`）。
- 判定：优势——一次模型请求可编排多步工具，往返次数与 prompt 内 schema 数量同时下降，是对 D4"工具数量 vs 上下文成本"的结构性解法；嵌套调用仍经 orchestrator，审批不被绕过。风险——(a) 把 V8 与通用 JS 解释器引入信任域，攻击面从"模型选工具"扩大到"模型写代码"（JIT 默认开）；(b) 强绑定模型目录，目录未声明的模型拿不到 code mode（`model_info.rs:146`）；(c) 可调试性下降，一次 `exec` 内部的多步对事件流是黑盒。

### 2.9 memories 与跨会话状态（D5）

- 会话持久化：rollout JSONL + SQLite 状态库（`cr/rollout/src/lib.rs:9-27`：recorder、writer_lock、state_db、session_index 等）；除 `AdditionalTools` / `CompactionTrigger` 两类控制条目外，消息、推理、工具调用与输出全部落盘（`cr/rollout/src/policy.rs:42-65`），这是 `resume` / `fork` 的基础（`cr/cli/src/main.rs:202-203, 220-221`）。落盘的是完整对话，含工具输出。
- 记忆管线：两阶段（`cr/memories/README.md:31-38`）。Phase 1 对非临时 thread 异步抽取并入状态库（`:40-77`）；Phase 2 持全局锁做合并，由一个 "no approvals, no network, and local write access only" 的子 agent 执行并禁用其委派能力（`:114-115`）。
- 检索：工具 `add_ad_hoc_note` / `list` / `read` / `search`（`cr/ext/memories/src/lib.rs:11-22`）；search 是**子串匹配**（`cr/ext/memories/src/tools/search.rs:61`），无向量或语义检索。
- 判定：优势——跨会话状态是数据而非仅上下文，fork 可复现；写入前脱敏，合并 agent 被隔离。偏差——召回是子串级；Phase 2 由模型子 agent 改写长期记忆，**一次错误合并会持久影响此后所有会话**。对照 langchain p.600（interrupt 重跑→幂等）：rollout 追加写天然幂等，记忆合并不是。

### 2.10 多 agent / thread 管理（D7）

- 模型：子 agent 的元数据、fork 模式（`FullHistory` / `LastNTurns`）、投递方式（`QueueOnly` / `TriggerTurn`）在 `cr/core/src/agent/types.rs:14-68`；agent 间消息区分明文与加密（`:64-68`；`cr/protocol/src/protocol.rs:805-822`）。
- 版本：V1（`spawn_agent` / collab）与 V2（`collaboration` 命名空间，`cr/core/src/config/mod.rs:261`）；有效版本 = 配置覆盖 > 模型目录声明 > 特性开关（`:1592-1619`）。
- 限额：默认 6 线程、深度 1（`cr/core/src/config/mod.rs:256, 266`）；V2 每会话并发 4（`:257`，对子 agent 的有效上限为并发数减 1，`:1626-1629`）；等待超时 10s–3600s、默认 30s（`:258-260`）；共享 rollout 预算，超限返回 `SessionBudgetExceeded`（`cr/core/src/agent/control/budget.rs:11-17`）；名额预留失败报 `AgentLimitReached`（`cr/core/src/agent/registry.rs:88-98`）。
- thread（会话容器）：app-server 层把 thread 持久化抽象为存储中立的 `ThreadStore`——"Application code should treat `ThreadId` as the only durable thread handle"（`cr/thread-store/src/lib.rs:1-5`；本地实现 `LocalThreadStore` 与内存实现 `InMemoryThreadStore`，`:29-34`）；历史读取分 `Legacy` / `Paginated` 两模式（`cr/protocol/src/protocol.rs:775-782`）；ephemeral thread 可以不落 rollout（`:4020`）。`thread/revert` 按 `before_turn_id` 回退对话并重建运行时，且只接受非 ephemeral、Paginated 的 thread（`cr/app-server/src/request_processors/thread_processor.rs:2144-2160`）；所读片段内只操作会话状态，未见对工作区文件的回滚。
- 判定：优势——**确定性外壳 + 有界委派**：限额、预算、深度都由 harness 强制而非提示词约定，接近 mesh p.165-166 的主张；默认深度 1 遏制递归。偏差——编排权交给模型自组织，可靠性依赖模型，对照 theories p.115（MAS 无真实案例）应保持保守，而 Codex 的默认值确实保守。风险——V2 的子 agent 能力依赖模型目录声明（`spec_plan.rs:679-682`），换模型后多 agent 行为可能整体降级。

### 2.11 模型层：provider、登录、OpenAI 绑定程度（D2）

- 可换性：`ModelProvider` 是 trait（`cr/model-provider/src/provider.rs:141`），`ModelProviderInfo` 可经配置指向任意 base_url（`cr/model-provider-info/src/lib.rs:133` 起）；内置 provider 仅 openai / amazon-bedrock / amazon-bedrock-runtime / ollama / lmstudio（`:652-668`），源码注释 "We do not want to be in the business of adjucating which third-party providers are bundled"（`:661-664`）。
- 硬约束一：**wire 协议只有 Responses**——`WireApi` 仅一个变体（`cr/model-provider-info/src/lib.rs:104-108`），`wire_api = "chat"` 已移除（`:97`）。第三方后端必须提供 OpenAI Responses API 兼容面。
- 硬约束二：能力按 host 分级。远程压缩仅 OpenAI / Azure（`provider.rs:461-468`）；内部工具元数据只发往 `api.openai.com` 或允许的 ChatGPT host（`:146-154`）；并发推理摘要要求 `is_openai()`（`turn.rs:2563-2567`）；Guardian 默认审查模型为 `codex-auto-review`（API key 登录时改用 `gpt-5.6-luna`，`provider.rs:476-487`），记忆抽取 / 合并偏好 `gpt-5.6-luna` / `gpt-5.6-terra`（`:124-134`）——这些子 agent 的模型名同样是 OpenAI 侧 slug。
- 换模型后的降级链：未知 slug 走 fallback 描述（`cr/models-manager/src/model_info.rs:98-150`）——`tool_mode: None`（无 code mode）、`multi_agent_version: None`、`guardian: None`、`apply_patch_tool_type: None`（无补丁工具，闸门在 `spec_plan.rs:1269`）、`supports_search_tool: false`、不注入 skills / plugins / apps 用法说明（`model_info.rs:118-120`），系统指令退回通用 `BASE_INSTRUCTIONS`（`model_info.rs:152-154`）。**降级可由配置逆转**：经 `model_catalog_json` 提供自定义目录（`cr/config/src/config_requirements.rs:170`）后走 `StaticModelsManager`（`provider.rs:426-431`），上述能力可逐项声明。
- 登录：`requires_openai_auth` 的 provider 首次运行即弹登录（`cr/model-provider-info/src/lib.rs:184-190`）；ChatGPT 通道基址 `chatgpt.com/backend-api/codex`（`:77`）。
- 推理档位：目录为每个模型声明 `supported_reasoning_levels`，gpt-6-astra 含 low→ultra，ultra 的说明是 "Maximum reasoning with automatic task delegation"（`codex-rs/models-manager/models.json:65`）。对照 building p.415（多尺寸路由）：Codex 把路由权交给模型目录与远端，客户端只做档位透传，不做本地小模型分流。

### 2.12 app-server 协议与 SDK（D12）

- 协议：JSON-RPC v2，schema 落盘为 `codex_app_server_protocol.v2.schemas.json`，Python SDK 的类型由它生成（`sdk/python/src/openai_codex/client.py:215`）；`AGENTS.md:269` 规定 "All active API development should happen in app-server v2"。
- 稳定性：CLI 仍标 `[experimental]`（`cr/cli/src/main.rs:169-170`）；`thread/rollback` 已移除、改为 `thread/revert`（`cr/app-server/README.md:345-347`）；该 README 共 514 行，是 release-note 体的破坏性变更记录（Guardian 熔断错误、模型目录 provider 要求等，`:1-30`）。
- 判定：对照 langchain p.700（LCEL 自否定）与 building p.45-54，Codex 选择"单一内核 + 协议化前端"的自研 harness、不依赖 agent 框架；好处是三前端行为一致，代价是**协议面大且快变**——集成方必须 pin 版本并跟随 schema，"v2 only" 意味着 v1 集成是死路；TypeScript SDK 所依赖的 `--experimental-json` 更是次级稳定面。

### 2.13 可观测性与运维（D13）

- OTEL：默认 `exporter: None`、trace 关闭、metrics 发往 Statsig 端点 `https://ab.chatgpt.com/otlp/v1/metrics`（`cr/otel/src/config.rs:9`；`cr/config/src/types.rs:632-662`）；`log_user_prompt` 默认 false，agent 响应与 Guardian 评估日志需显式 opt-in 且须有 OTLP 目的地（`:604-611, 664-681`）；debug 构建不导出（`cr/otel/src/config.rs:13-36`）。
- 重试：请求重试默认 4 次、流重连 5 次、空闲超时 300s，硬上限 100（`cr/model-provider-info/src/lib.rs:63-72`）；`ApiRetryConfig` 为 200ms 基退避，重试 5xx 与传输错误，不重试 429（`:448-454`）。熔断的实例是 Guardian 否决上限（`cr/app-server/README.md:1-8`）；网络策略加载失败即断网（`:45-48`），属 fail-closed。
- 判定：隐私默认值克制（不传 prompt），但指标默认外发到厂商端点，内网/合规环境须显式关闭。对照 building p.313-318（重试四要素 / 熔断三态 / Saga）：重试有、局部熔断有、**跨 turn 长事务的补偿没有**——工具副作用不回滚，失败只能由模型在后续 turn 修复。

### 2.14 其余维度

- **D6 规划分解**：有 `update_plan` 工具（`spec_plan.rs:1153-1155`），但它是模型的记录工具，不是 harness 的计划-执行分离；失败归属靠模型自诊断。对照 codex-cli p.797（knowledge failures）/ p.801（summarise-before-implementing）：Codex 提供 compact 与 plan 两个原语，是否"先总结再实现"由提示词与模型决定。项目文档上限 32 KiB，超限部分静默截断（"Larger files are *silently truncated*"，`cr/core/src/config/mod.rs:252-255`），把知识注入限制为小块，知识过期的波及面可控，但写在前 32 KiB 之外的项目规则会无声丢失。
- **D9 数据底座**：仓内无 RAG / 向量检索组件（记忆检索为子串匹配，§2.9）；唯一的检索排序组件是 `tool_search` 的 BM25（`cr/core/src/tools/handlers/tool_search.rs`；依赖声明 `cr/core/Cargo.toml:20`），服务于工具发现而非文档检索。外部知识靠 MCP 与 web-search 扩展按需接入——数据底座完全外置。书页（data-eng-aws）在途，未引用。
- **D10 开发流程**：测试纪律制度化（agent 逻辑改动必须加集成测试，`AGENTS.md:114-116`）；1,756 个 Rust 测试文件 + 1,480 snapshot；CI 含多平台 nextest、cargo-deny 与 Bazel 构建。对照 sdlc p.22/p.48（验证工程是新手艺）：**验证是该仓的主文化**，且验证对象是 harness 行为本身（审批、沙箱、压缩），与 codex-cli p.594/p.740 的激励取向一致。
- **D11 评测**：仓内**无**评测基准目录（顶层与 `codex-rs` 下无 eval / bench 命名的 crate）；模型能力评测在 OpenAI 侧，仓库只测 harness。对照 building p.335（SWE-bench 腐烂）：该仓不做基准声明，使用者拿不到仓内的模型效果证据。**未覆盖：外部评测未核实。**
- **D14 落地形态**：面向个人与企业（plan 门控 `available_in_plans`、企业登录、`requirements.toml` 托管配置、Bugcrowd 漏洞奖励 `SECURITY.md:9`）；护栏以"管理员可下发的不等式"存在（managed hooks only、托管 provider 要求）。维护权在单一厂商（对照 retail p.754-755 / p.753-754）。

### 2.15 旧文档（DeepWiki，2026-11-13 抓取）与当前源码的版本差

| # | 旧文档称 | 当前源码为 | 性质 |
|---|---|---|---|
| 1 | hooks 有 14 个事件，含 `PreModelRequest` / `PostModelRequest`（`3.11-hooks-system.md:74-75`） | `HOOK_EVENT_NAMES: [&str; 12]`，二者已不存在（`cr/hooks/src/lib.rs:23-36`） | 事件面收缩 |
| 2 | `AskForApproval` 在 `codex-rs/core/src/exec_policy.rs:177`（`2.4-sandbox-and-approval-policies.md:91`） | 定义在 `cr/protocol/src/protocol.rs:986`；`exec_policy.rs` 内无此枚举 | 位置漂移 |
| 3 | `builtin_permission_profile` 在 `config/permissions.rs:94-120`（同页 `:111`） | `cr/core/src/config/permissions.rs:73-100` | 行号漂移 |
| 4 | `FileSystemAccessMode` 在 `permissions.rs:130-136`（同页 `:150`） | `cr/protocol/src/permissions.rs:120` | 行号漂移 |
| 5 | `Op` 枚举在 `protocol.rs:209-510`（`2.1-protocol-layer-submission-event-system.md:52`） | `cr/protocol/src/protocol.rs:590`（文件已 6,457 行） | 行号漂移 |
| 6 | "over 140 member crates"（`1.2-repository-structure.md:58`） | 155 个成员 crate（`cr/Cargo.toml:2` 起） | 数量过期 |
| 7 | `--json` 在 `exec/src/cli.rs:63-70`（`4.2-headless-execution-mode-codex-exec.md:87`） | `cr/exec/src/cli.rs:58-65`，且带别名 `--experimental-json` | 行号漂移 + 语义补充 |
| 8 | 章节标题 "6.4 MCP Server Implementation (codex-mcp-server)"、"7.3 Shell Tool MCP Package"、"8.5 Shell Tool MCP Build System"（`_structure.txt:65, 71, 77`） | 本地无 `codex-mcp-server` crate、无 `mcp-server` 子命令（MCP 客户端在 `codex-mcp` + `rmcp-client`）；7.3 / 8.5 正文实为 execpolicy 与 Bazel 内容 | 标题误导（正文可用） |
| 9 | Landlock/seccomp 是 "supplementary or fallback" 机制（`5.6-sandboxing-implementation.md:163`） | seccomp + `no_new_privs` 是 bwrap 路径的固定组成（`cr/linux-sandbox/src/bwrap.rs:13-15`）；该路径 "never falls back to legacy Landlock on failure"（`cr/linux-sandbox/src/linux_run_main.rs:295-298`）；旧路径只在特性 `use_legacy_landlock` 被显式开启时进入（`cr/features/src/lib.rs:1259-1264`，已弃用、默认关闭），受限策略下还会被拒绝（`cr/linux-sandbox/src/linux_run_main.rs:412-419`） | "fallback" 一词不准确 |

抽查一致项：3.8 的最长前缀匹配（`cr/models-manager/src/manager.rs:855-870`）、3.9 的两阶段记忆、5.6 的 Seatbelt deny-default 与 `--ro-bind / /` 均与源码一致。DeepWiki 其余页面未逐一核对（见回执"未覆盖"）。

---

## 3. 适合 / 不适合场景

从 §2 的架构选择反查；每条回指机制锚。

**用它做 X 好**

| 场景 | 原因 | 依据 |
|---|---|---|
| OpenAI 模型驱动的本地仓库编码迭代（多文件改动、跑测试、出补丁） | 主循环、`apply_patch`、并行工具、沙箱与审批都围绕这一场景建成，是厂商自用主路径 | `cr/core/src/session/turn.rs:163`；`cr/core/src/tools/spec_plan.rs:1269-1272`；`cr/core/README.md:27-29` |
| 无头 / 程序化批处理（CI、脚本、夜间任务） | `codex exec` 可关闭用户配置与项目规则、声明结构化输出、把尾消息落盘 | `cr/exec/src/cli.rs:40-74` |
| 一个内核接多个前端（TUI、IDE、桌面端、自建客户端） | 前端不碰内核只走 app-server v2，连官方 TUI 自己也按 client 写 | `cr/tui/Cargo.toml:32,34,42`；`cr/tui/src/app_server_connection.rs:19,23,45`；`AGENTS.md:269` |
| 接大量 MCP 工具而不撑爆上下文 | 延迟暴露 + `tool_search` + code-mode 三层节流，MCP 与内建工具同一条审批管线 | `cr/tools/src/tool_executor.rs:51-80`；`cr/core/src/tools/spec_plan.rs:161-167, 370-372`；`cr/code-mode-protocol/src/lib.rs:52-53` |
| 需要管理员下发约束的团队 | `requirements.toml` 托管层（仅托管 hooks、托管 provider 要求）与 plan 门控 | `docs/config.md:9-15`；`cr/app-server/README.md:10-17` |
| 需要可分叉、可回放的会话 | rollout 落盘对话与工具输出，`resume` / `fork` 基于它 | `cr/rollout/src/policy.rs:42-65`；`cr/cli/src/main.rs:202-203, 220-221` |
| 有界的小规模并行探索 | 线程数、深度、预算由 harness 强制 | `cr/core/src/config/mod.rs:256, 266`；`cr/core/src/agent/control/budget.rs:11-17` |

**用它做 Y 不好**

| 场景 | 原因 | 依据 |
|---|---|---|
| 非 OpenAI 模型，或只提供 Chat Completions 兼容面的后端 | wire 协议只有 Responses；未知 slug 能跑但成批降级（无 code mode / 多 agent / 搜索 / 补丁工具，远程压缩失效） | `cr/model-provider-info/src/lib.rs:104-108`；`cr/models-manager/src/model_info.rs:98-150`；`cr/model-provider/src/provider.rs:461-468` |
| 强机密环境：不可信代码仓、存有生产密钥的开发机、多租户共享主机 | 沙箱默认全盘可读、环境变量全量继承、凭据明文落盘、注入无感知层过滤 | `cr/protocol/src/permissions.rs:819-850`；`cr/protocol/src/config_types.rs:261-272`；`cr/config/src/types.rs:113-126` |
| 需要事务性保证的运维（生产变更、跨系统长流程） | 工具副作用无补偿，`thread/revert` 只回退对话 | `cr/app-server/src/request_processors/thread_processor.rs:2144-2160`；§2.13 |
| 步骤确定的固定流程业务工作流 | 开放路径 agent，流程正确性依赖模型；这类场景应把 Codex 放进确定性编排外壳之下 | `README.md:1`；mesh p.165-166 |
| 以企业文档问答 / RAG 为主 | 仓内无文档检索栈，记忆检索是子串匹配 | `cr/ext/memories/src/tools/search.rs:61`；§2.14 D9 |
| 要求 API 长期不变的深度集成 | app-server 仍标 experimental、v2-only、方法会被整体移除 | `cr/cli/src/main.rs:169-170`；`cr/app-server/README.md:345-348` |
| 轻量嵌入（小体积、少依赖、旧工具链） | 1,473 个依赖包 + 固定版本 V8 + Rust 1.95.0 | `cr/Cargo.toml:543`；`codex-rs/rust-toolchain.toml:1-2` |

---

## 4. 可行性评估

### 4.1 直接采用（终端编码 agent / CI 执行器）

适用前提：模型来自 OpenAI 或 Responses 兼容网关，负载是仓库内编码（§3）。

条件：

1. 平台满足沙箱前提：Linux 需 PATH 上的 `bwrap`（或随包分发的副本）且架构为 x86_64 / aarch64（`cr/core/README.md:52-58`；`cr/linux-sandbox/src/landlock.rs:286-292`），WSL1 不支持（`cr/core/README.md:59-63`）；Windows 非提权后端只覆盖策略的窄子集（`:81-85`）。
2. 部署前改掉三个默认值（环境变量继承、凭据存储、hook 运行位置），见 §5 P0。
3. 审批策略显式配置，不依赖"模型决定何时询问"的默认 `OnRequest`（`cr/protocol/src/protocol.rs:993-996`）。

风险清单：

| 风险类 | 判断 | 依据 / 缓解 |
|---|---|---|
| 安全 | 完整性与网络由 OS 沙箱强制；机密性不设防（全盘可读、环境全继承、明文凭据）；hook 受信后在沙箱外运行；注入无感知层过滤 | §2.5–§2.7；缓解 = §5 P0-1 至 P0-3 |
| 维护活跃度 / bus factor | **未核实**（shallow 克隆，无提交历史与作者分布）。旁证：HEAD 提交标题的 PR 号为 #49624，CI 配 32 项且含 stale-PR 清理、issue 自动去重与翻译——只能说明历史体量大，不能说明当下活跃 | 文首；`.github/workflows/`（32 项） |
| 许可 | Apache-2.0，宽松；NOTICE 另列 Ratatui（MIT）；依赖的许可证白名单、安全公告、重复版本、来源四类检查写入 `deny.toml` 并进 CI | `LICENSE:1-3`；`NOTICE`；`cr/deny.toml:65, 97-101, 195, 300`；`.github/workflows/cargo-deny.yml` |
| 依赖重量 | 重：`Cargo.lock` 1,473 个 package，V8 钉死 `=150.4.0`，Rust 工具链钉 1.95.0；离线环境需自备构建产物 | `cr/Cargo.toml:543`；`codex-rs/rust-toolchain.toml:1-2` |
| 版本稳定性 | 源码版本恒 `0.0.0`，发布号只在 releases 页；`AppServer` / `ExecServer` 带 experimental 标；app-server API、`rawResponseItem/*` 事件、CLI 参数、配置加载、rollout 续读都被列为破坏性变更面 | `cr/Cargo.toml:162`；`CHANGELOG.md:1`；`cr/cli/src/main.rs:169-170, 235-236`；`AGENTS.md:102-110` |
| 文档与源码一致性 | 仓内不可审计：规则禁止在 `docs/` 放用户文档，`sandbox.md` 是 3 行外链桩，app-server README 是 release-note 体；仓内 `core/README.md` 自身已有落后于代码的描述与死链（§2.5 旧路径现状） | `AGENTS.md:32`；`docs/sandbox.md:1-3`；`cr/app-server/README.md:1-8`；`cr/core/README.md:41-50` |

### 4.2 作为库或子模块集成

三条路径，稳定度递减，优先级 1 > 2 > 3。

1. **协议集成（app-server v2，官方主路径）**：起 `codex app-server --listen stdio://`，按落盘 schema 生成的类型通信（`sdk/python/src/openai_codex/client.py:215,256`）。条件：pin 二进制版本并随 schema 升级；只实现 v2（`AGENTS.md:269`）；接受 `[experimental]` 标签（`cr/cli/src/main.rs:169-170`）。风险：方法会被整体移除（`thread/rollback` → `thread/revert`，`cr/app-server/README.md:345-348`）；审批、权限、中断等交互要由集成方自己处理，等于重做 TUI 的一部分。
2. **exec JSONL 集成（TypeScript SDK 的路径）**：spawn `codex exec --experimental-json`，stdin/stdout 交换 JSONL（`sdk/typescript/README.md:5`；`sdk/typescript/src/exec.ts:92`）。条件：只需"一次任务 + 事件流"。风险：依赖的 flag 自身带 experimental 前缀（`cr/exec/src/cli.rs:58-65`），属次级稳定面。
3. **Rust crate 依赖（`codex-core` / `codex-app-server-protocol`）**：`codex-core` 是普通 lib crate，版本取 workspace（`cr/core/Cargo.toml:1-9`），只能以 git 依赖引入并接受整棵依赖树；仓内**没有**面向外部下游的 API 稳定承诺（`AGENTS.md:102-110` 列的变更面以自家前端为对象）；是否发布到 crates.io：未核实（审计不联网）。风险：维护者自陈该 crate 已臃肿（`AGENTS.md:72-74`），外部改动被接纳的门槛高，内部模块持续重组。

### 4.3 仅作学习参考

- 值得学的五处：工具暴露矩阵（`cr/core/src/tools/spec_plan.rs:123-181`；`cr/tools/src/tool_executor.rs:51-80`）；orchestrator 的升级闸（`cr/core/src/tools/orchestrator.rs:426-470`）；确定性外壳下的有界委派（`cr/core/src/agent/control/budget.rs:11-17`）；双触发压缩与 20K 用户消息保留（`turn.rs:715-755`；`cr/core/src/compact.rs:58`）；hook 的哈希信任闸（`cr/hooks/src/engine/discovery.rs:796-812`）。
- 条件：直接读源码而不是文档（文档缺口见 4.1 表末行）；按上面列的文件读，不追全仓。
- 风险：照搬会把 OpenAI 专属假设一起搬来——Responses-only、模型目录驱动的能力开关、按 host 分级的能力、Guardian / code-mode / 远程压缩的 slug 依赖（§2.11）。前五处不依赖这些假设，可单独移植；"换模型后的降级链"（§2.11）是最该先读的一段。

---

## 5. 改进方案

按优先级排序：P0 = 默认配置下的安全缺口；P1 = 可靠性与可运维性；P2 = 工程卫生。"改法"落到具体文件 / 常量，均可独立成 PR。

### P0

**P0-1 环境变量默认全量继承**

- 问题：`ShellEnvironmentPolicy::default()` 为 `inherit: All` + `ignore_default_excludes: true`（`cr/protocol/src/config_types.rs:261-272`），默认排除模式 `*KEY*` / `*SECRET*` / `*TOKEN*` 因此不生效（`cr/protocol/src/shell_environment.rs:123-131`）。
- 改法：默认改为 `ignore_default_excludes: false`，TOML 缺省同步（`cr/config/src/shell_environment_policy.rs:133-136`）；确需密钥的进程走显式 `set` / `include` 白名单，或由 MCP server 自己的 env 配置提供。
- 预期收益：宿主上的第三方 API key 不再默认进入模型可驱动的子进程，缩小 Lethal Trifecta（security p.42-43）的"私钥"一角。
- 副作用：依赖环境变量取凭据的工作流（云 CLI、CI token）开箱即坏，需要迁移说明；问题可能转移到"模型读文件取密钥"，与 P0-2 配套才闭合。

**P0-2 凭据文件没有默认读屏蔽**

- 问题：默认 workspace profile 对 `/` 授予读（`cr/protocol/src/permissions.rs:819-850`），Linux 上对应 `--ro-bind / /`（`cr/linux-sandbox/src/bwrap.rs:511-520`）；unreadable 条目只来自用户显式 Deny（`cr/protocol/src/permissions.rs:1819-1839`）；`auth.json` 默认明文落盘（`cr/config/src/types.rs:113-126`）。
- 改法：在 `workspace_write` 的策略派生里加入一组默认 unreadable 路径（`CODEX_HOME/auth.json`、`CODEX_HOME/.env`、`~/.ssh`、`~/.aws` 等），用户可逐条移除；有系统钥匙串的平台把 `Keyring` 设为默认存储模式。bwrap 层已支持 unreadable 掩蔽（`cr/linux-sandbox/src/bwrap.rs:408-424` 第 6 步），无需改沙箱代码。
- 预期收益：把"沙箱不管机密性"（§2.5）收窄到用户显式放行的范围，同时堵住"模型自己读 `auth.json`"的提权路径。
- 副作用：走 SSH 的 git 操作、依赖 `~/.aws` 的命令会被拒，需要首次运行时引导放行；Windows 非提权后端只支持策略的窄子集（`cr/core/README.md:81-85`），文件级 deny 未必可表达，须先定"不可表达时 fail-closed 还是告警放行"。

**P0-3 受信 hook 在沙箱外以登录 shell 运行**

- 问题：命令型 hook 经 `-lc`、独立会话执行，不过沙箱（`cr/hooks/src/engine/command_runner.rs:386-413`）；插件可自带 hooks（`cr/hooks/src/engine/discovery.rs:283-293`）；信任闸只保证"内容没被偷改"，不约束运行时权限（`discovery.rs:796-812`）。
- 改法：hook 处理器声明所需能力，默认与 shell 工具同策略（工作区可写、网络受限），经 `SandboxManager` 起进程（`cr/sandboxing/src/manager.rs`）；需要提权的 hook 在配置里显式写 `sandbox = false`，并在信任确认时展示。
- 预期收益：消除一条绕过沙箱的持久化代码执行路径；插件 hook 的风险从"装插件 = 全权限"降为"装插件 = 工作区权限"。
- 副作用：通知 / 遥测类需联网的 hook 会断，需迁移；Windows 上 hook 沙箱化成本高；与现有 hook 配置不兼容，需要一个次版本的迁移期。

### P1

**P1-1 脱敏不作用于发往模型的工具输出**

- 问题：`redact_secrets` 是四条正则的 best-effort（`cr/secrets/src/sanitizer.rs:4-22`），调用点不在工具输出通道；工具输出会进入模型上下文并落盘 rollout（`cr/rollout/src/policy.rs:42-65`）。
- 改法：在工具输出进入 history 之前加一个可开关的 redaction stage（PostToolUse 之后，`cr/core/src/tools/registry.rs:709-771`），复用 `redact_secrets` 并允许用户追加正则；命中时发事件。
- 预期收益：密钥不因 `cat .env`、`env` 之类的命令进入上下文与 rollout。
- 副作用：误伤合法内容（测试用假 token）；对无固定格式的密钥无效；每次工具输出多一遍正则。

**P1-2 记忆召回弱且合并不可逆**

- 问题：`search` 是子串匹配（`cr/ext/memories/src/tools/search.rs:61`）；合并由模型子 agent 完成（`cr/memories/README.md:114-115`），错误会持久化。
- 改法：search 复用仓内已有的 BM25 依赖（`cr/core/Cargo.toml:20`）做排序；合并写入前保留版本与 diff，并提供按 thread 回退。
- 预期收益：召回质量提升；一次坏合并可恢复。
- 副作用：索引维护带来写放大；BM25 对中文需要分词；回退 UI 增加协议面。

**P1-3 指标默认外发厂商端点**

- 问题：`metrics_exporter` 默认 `Statsig`（`cr/config/src/types.rs:655-657`；端点常量 `cr/otel/src/config.rs:9-11`）。
- 改法：默认改为 `None`，首次运行征询；`requirements.toml` 增加企业强制项。
- 预期收益：内网 / 合规环境零外发。
- 副作用：这是厂商没有动力做的改动，只适用于 fork；依赖遥测做灰度的特性开关需另找通道。

**P1-4 自定的模块规模规则与现实脱节**

- 问题：规则是目标 <500 行、上限 800 行（`AGENTS.md:49-61`），实际 `cr/core/src/session/turn.rs` 3,212 行、`cr/core/src/session/mod.rs` 5,160 行、`cr/protocol/src/protocol.rs` 6,457 行。
- 改法：以 `run_turn` 的三个天然切口（预采样 `turn.rs:163`、循环 `:426`、turn 末 `:715`）拆成三个子模块；CI 加行数门禁，先按现值设阈值再逐步收紧。
- 预期收益：降低并发合并冲突与 agent 自改的 review 成本；规则与现实一致后才可执行。
- 副作用：一次性 move 造成 blame 失效，需分多次 PR。

### P2

**P2-1 文档与源码的一致性在仓内不可审计**

- 问题：`docs/sandbox.md` 是 3 行外链桩（`docs/sandbox.md:1-3`），规则禁止在仓内放用户文档（`AGENTS.md:32`）；仓内仅有的说明也在漂移——`cr/core/README.md:41-50` 对 Landlock 路由的描述与代码不符，源码注释指向的 `docs/linux_sandbox.md` 不存在（§2.5）。
- 改法：由配置结构的 doc comment 自动生成"配置与安全默认值参考"入仓（来源如 `cr/config/src/types.rs` 的字段注释）。
- 预期收益：审计者与使用者能在仓内核对默认值；变更随 PR 可见。
- 副作用：与产品文档站点重复，需指定唯一真源。

**P2-2 换模型后的能力降级不可见**

- 问题：未知 slug 只产生一条 "This will use fallback model metadata" 告警（`cr/models-manager/src/model_info.rs:98-100`），code mode / 多 agent / 搜索 / 补丁工具随后静默消失。
- 改法：启动时输出能力差异表（哪些能力关闭、原因、需在 `model_catalog_json` 里补哪一项），并在 app-server 事件里给出结构化字段。
- 预期收益：集成方能直接诊断"换了模型后功能变弱"。
- 副作用：协议面增加；需要一份稳定的能力枚举。

**P2-3 长事务没有补偿**

- 问题：工具副作用不回滚，`thread/revert` 只回退对话（`cr/app-server/src/request_processors/thread_processor.rs:2144-2160`）；重试与熔断只覆盖模型请求和 Guardian（§2.13）。
- 改法：提供可选的事务日志——按 turn 记录文件写入与 shell 命令，turn 开始时打 git worktree 快照作为回滚点。
- 预期收益：失败可恢复，补上 building p.313-318 所述 Saga 的"补偿"一环。
- 副作用：磁盘与延迟成本；shell 命令的外部副作用（网络、包管理器）仍不可回滚，文档须写明。

---

## 附：横向对比速查表

| 维度 | Codex 的选择（一句话） | 关键锚 |
|---|---|---|
| D1 定位边界 | 本地编码 agent；不做任务筛选，用"项目信任 + OS 沙箱 + 审批"约束副作用 | `README.md:1`；`cr/core/src/config/mod.rs:3742-3745` |
| D2 模型推理 | provider 可配但 wire 仅 Responses；能力由模型目录与 host 决定；客户端只透传推理档位 | `cr/model-provider-info/src/lib.rs:104-108`；`cr/models-manager/src/model_info.rs:98-150` |
| D3 Loop/Harness | 单循环 `run_turn`：预压缩 → hooks → 采样 → 工具 → turn 内 / turn 末双触发压缩；中断、审批、压缩都是协议事件 | `cr/core/src/session/turn.rs:163, 426, 715-755`；`cr/protocol/src/protocol.rs:590` |
| D4 工具层 | 统一注册表 + 六态暴露矩阵（延迟发现；code-mode 下模型只见两个工具）；MCP / skills / hooks / plugins 同一管线 | `cr/tools/src/tool_executor.rs:51-80`；`cr/core/src/tools/spec_plan.rs:123-181`；`cr/code-mode-protocol/src/lib.rs:52-53` |
| D5 记忆 | rollout 全量落盘，可 resume / fork；记忆两阶段管线，检索为子串匹配 | `cr/rollout/src/policy.rs:42-65`；`cr/memories/README.md:31-38`；`cr/ext/memories/src/tools/search.rs:61` |
| D6 规划分解 | 仅 `update_plan` 记录工具，无计划-执行分离；项目文档上限 32 KiB | `cr/core/src/tools/spec_plan.rs:1153-1155`；`cr/core/src/config/mod.rs:255` |
| D7 多agent | 模型自组织，但限额由 harness 强制（6 线程、深度 1、V2 并发 4、共享预算） | `cr/core/src/config/mod.rs:256-266`；`cr/core/src/agent/control/budget.rs:11-17` |
| D8 安全 | 强制在 OS 沙箱层（bwrap + seccomp / Seatbelt / restricted token），审批嵌在执行管线；默认全盘可读 + 环境全继承 + 明文凭据 | `cr/linux-sandbox/src/bwrap.rs:511-520`；`cr/core/src/tools/orchestrator.rs:426-470`；`cr/protocol/src/config_types.rs:261-272` |
| D9 数据底座 | 无 RAG；唯一的检索排序是 `tool_search` 的 BM25；外部知识靠 MCP / web-search | `cr/core/src/tools/handlers/tool_search.rs`；`cr/core/Cargo.toml:20` |
| D10 开发流程 | 验证是主文化：agent 逻辑改动必须加集成测试 | `AGENTS.md:114-116` |
| D11 评测 | 仓内无评测基准，只测 harness 不测模型效果 | 否定性结论，无可引锚（仓内无 eval / bench 命名的 crate） |
| D12 框架选择 | 自研单一内核 + 协议化前端；v2-only、仍标 experimental、方法会被移除 | `AGENTS.md:269`；`cr/cli/src/main.rs:169-170`；`cr/app-server/README.md:345-348` |
| D13 部署运维 | 有重试、局部熔断（Guardian）、fail-closed 网络策略；无跨 turn 补偿；指标默认外发 | `cr/model-provider-info/src/lib.rs:63-72`；`cr/config/src/types.rs:655-657` |
| D14 落地形态 | 个人 + 企业；管理员经 `requirements.toml` 下发约束；单一厂商维护 | `docs/config.md:9-15`；`SECURITY.md:9` |

锚约定同文首：`cr/` = `codex-rs/`。

## 主会话补注（2026-11-29，四单横向对比合并时发现；只追加，原文未动）


- **速查表 D1 那一格的 `README.md`（第 1 行）：锚扫描件落到的不是仓根这个文件** 卡上只写了文件名；锚扫描（`verify_L1.py`）把这一条记为 OK，落在 `codex-rs/core/README.md`，后面带着「短名续引」——卡上更早引过那个文件的全路径，工具把只写文件名的锚接到它上面。这一格引的是仓根 `README.md`，第 1 行是 `<p align="center"><strong>Codex CLI</strong> is a coding agent from OpenAI that runs locally on your computer.`；`codex-rs/core/README.md` 第 1 行是 `# codex-core`，撑不起这一格的判断句。读数不受影响，照扫描件的落地去读会读错文件。合并页 `CROSS-COMPARE.md` 按仓根文件写。正文里同类写法的锚，验收当天按探针核过落点（技能包 `references/anchor-scan.md` §7），这次没有重核。
