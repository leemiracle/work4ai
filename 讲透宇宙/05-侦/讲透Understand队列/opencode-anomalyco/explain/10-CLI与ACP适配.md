# 10 · CLI 与 ACP 适配：命令面、codex patch 移植与远程工作台

> CLI 是 opencode 的主入口，ACP 是它被编辑器（Zed）收编的通道。本篇讲 `cli/` 命令面、`run` 的交互运行时、`acp/` 适配层、`patch/` 的 Rust 同源移植，以及 `script/run-workspace-server` 这个"本地装远程"调试工作台。

## 一、角色定位

`packages/opencode/src/cli/` 是 yargs 命令树：cmd/ 下 26 个入口文件 + debug/run 两个目录（account/acp/agent/attach/cmd/db/export/generate/github 三件套/import/mcp/models/plug/providers/pr/run/serve/session/stats/tui/uninstall/upgrade/web），其中最重的两个是 `run.ts`（1011 行）与 `tui.ts`（内部再借 `run/` 目录 37 个文件撑起交互运行时：footer.*、scrollback.*、runtime.*、session-*、theme、trace 等）。`acp/` 12 个文件（agent/config-option/content/directory/error/event/permission/profile/service/session/tool/usage）把 opencode 包成 ACP（Agent Client Protocol）服务；`patch/index.ts`（686 行）是 OpenAI codex Rust `apply_patch` 的 TypeScript 同源移植。与上游对照：上游有 `acp/` 与 `acp-next/` 两代，fork 只剩 `acp/` 一代——收敛完成。

## 二、内部结构

### 2.1 run 命令：三形态一入口

`opencode run` 在一个 handler 里分三路：① `--attach` 连既有 server（run.ts:938-941，attachSDK 定义于 run.ts:349）；② 交互本地态 `runInteractiveLocalMode`——虚拟域 SDK 直驱进程内 server（runtime.ts:735-784，08 篇已拆）；③ 非交互执行：同样构造进程内 fetchFn 后 `await execute(sdk)`（run.ts:943-956）。`runMini` 把 handler 暴露给程序化调用（run.ts:977-990）。非交互形态还预注入 deny 规则：question/plan_enter/plan_exit 全禁（run.ts:430-448）——没有人在终端前，ask 即死锁，不如直接 deny。`run/` 子目录是交互态的全部血肉：runtime.ts（814 行）管会话解析与流式 UI，footer.* 五件（body/menu/permission/prompt/question）管底部交互条，scrollback.* 三件管回滚缓冲，session-replay 支持回放（配合 demo 模式）。

### 2.2 ACP 适配层

`cli/cmd/acp.ts` 启动 ACP 服务：`effectCmd` 定义命令（acp.ts:9-11），设 `OPENCODE_CLIENT = "acp"` 标记客户端类型（acp.ts:23），先 `Server.listen` 起真 HTTP server 再用 SDK 连自己（acp.ts:25-30），然后 stdout 接 `ndJsonStream`、stdin 接 `AgentSideConnection`（acp.ts:3、32-40）——ACP 是 stdio 上的 JSON-RPC，编辑器进程做 client。`ACPProfile.mark/measure` 打点启动性能（acp.ts:22、25）。

`acp/service.ts` 是协议翻译层：从 `@agentclientprotocol/sdk` 导入 25 个类型（Initialize/NewSession/Prompt/ForkSession/LoadSession/ResumeSession/SetSessionModel/SetSessionMode/Authenticate 等，service.ts:1-43），把 ACP 会话语义映射到 opencode 的 SDK v2 客户端。12 文件分工：content.ts 做 prompt 内容到 parts 的转换（并识别 `zed://` 协议 URI，content.ts:173——Zed 侧传资源的光路）；directory.ts 管 cwd 会话目录缓存（SynchronizedRef）；usage.ts 算 token 限额与会话成本；permission.ts 双向翻译权限询问；event.ts 把内部事件翻译成 ACP notification。`profile.ts` 的打点 + `error.ts` 的 ACP 错误码，构成对编辑器宿主的完整礼仪。

### 2.3 patch/：codex Rust 同源移植

`patch/index.ts` 头部即自白："Core types matching the Rust implementation"（index.ts:12）。类型面照搬 codex-rs 的 apply_patch：Hunk 三型 add/delete/update（index.ts:19-22）、UpdateFileChunk 带 change_context/is_end_of_file（L24-29）、错误枚举 **ParseError/IoError/ComputeReplacements/ImplicitInvocation**（L48-53）——这是 OpenAI codex CLI Rust 源里的变体名，连 `MaybeApplyPatch` 的 Body/ShellParseError/PatchParseError/NotApplyPatch 四态都一并移植（L55-60）。连 Unicode 标点归一都有 Rust 对应物的注释（"like Rust's normalize_unicode"，L417）。消费方是 `tool/apply_patch.ts`：`Patch.parsePatch` 解析（apply_patch.ts:41），空 patch `"*** Begin Patch\n*** End Patch"` 明确拒绝"patch rejected: empty patch"（apply_patch.ts:49-50）。这个工具让模型用 codex 风格的定制 patch 格式（非标准 unified diff）一次性表达多文件增删改。

### 2.4 run-workspace-server：本地装远程

`packages/opencode/script/run-workspace-server`（bun 脚本，无扩展名）是个控制平面调试工作台：头部注释说明要先在 `.opencode/opencode.jsonc` 挂 debug-workspace-plugin，再跑本脚本（L6-12）。机制是**文件驱动的模拟远程**：状态文件 `/tmp/opencode-workspace-dev-data.json`（L17），250ms 轮询（L18）；`readSnapshot` 用"读 mtime → 读内容 → 再读 mtime"双读一致性防半写（L36-60）；`startDevServer` 以 `bun run dev serve --port N` 起子进程，`XDG_DATA_HOME=/tmp/data` 隔离数据目录（L62-75）；主循环 race"子进程退出"与"状态文件 mtime 变化的重启信号"（L87-95）。效果：改一个 JSON 文件即可热重启"远程"工作区，调试 control-plane 的多工作区逻辑而无需真机器。

## 三、外部连接

- run/tui 共用 08 篇的会话引擎与 09 篇的工具注册表；tui 的 transport 二选一（外部 URL vs 虚拟域 + createWorkerFetch）在 tui.ts:238-249。
- ACP 层站在 SDK v2 之上（service.ts 引 `@opencode-ai/sdk/v2` 的 OpencodeClient），与 web/tui 是平级客户端；`zed://` URI 处理是 Zed 集成的直接证据。
- patch/ 被 apply_patch 工具与 revert/snapshot 复用；`@pierre/diffs` 等依赖补丁生态在 patches/ 目录还有运行时 patch（12 篇）。
- run-workspace-server 依赖 control-plane 的 debug-workspace-plugin 与 adapters 注册（plugin/index.ts:30 的 registerAdapter）。

## 四、数据流（编辑器里的一次对话）

Zed 启动 `opencode acp --cwd <dir>` → initialize 握手（版本、方法集）→ newSession → 用户输入经 ndJsonStream 进 stdin → ACPEvent/service 翻译成 SDK prompt 调用 → 会话引擎跑工具循环（08 篇）→ 流式 delta 翻译回 ACP notification 写 stdout → 权限询问经 permission.ts 变成 ACP 的 permission/request，Zed 弹 UI，应答回流。整个链路里 opencode 自己既是 HTTP server（供 SDK）又是 ACP server（供编辑器），双重身份一层翻译。

## 五、设计决策与批判

1. **ACP 起真 server 再自连**（acp.ts:25-30）而非复用虚拟域：编辑器宿主可能需要 attach/多路复用，真端口换来了可观测与可注入；代价是启动更重——所以有 ACPProfile 打点盯着。
2. **patch 移植而非发明**：codex 的 patch 格式已被大量模型训练数据覆盖，移植 = 白捡模型熟练度；688 行里连错误变体名都不改，是最聪明的"低创造性"工程。
3. **run-workspace-server 的文件协议**土但可靠：mtime 双读 + race 重启，零依赖零守护进程；JSON 手改即生效，比 socket 调试台更适合"人肉驱动"。
4. **非交互 deny 三连**（run.ts:430-448）与 ACP 的权限翻译形成对照：管道模式靠规则预置，编辑器模式靠人机回路——同一权限系统两种终端形态。

## 六、新人提示

- 调 ACP 用 Zed 直接挂 `opencode acp`，stdin/stdout 的 ndJson 可用 `tee` 抓包；`OPENCODE_CLIENT=acp` 会影响部分分支逻辑，测试别漏设。
- 写 apply_patch 的测试用例时记住格式是 codex 方言（`*** Begin Patch`/`*** Update File:`），不是 git diff；空 patch 有专门错误文案（apply_patch.ts:49-50）。
- run/ 目录的 footer/scrollback 是 solid 渲染件，改 UI 先看 runtime.ts 的 boot/queue 两段再动 shims。
- run-workspace-server 忘挂 debug-workspace-plugin 会静默空转——头部注释（L6-12）是唯一文档。
