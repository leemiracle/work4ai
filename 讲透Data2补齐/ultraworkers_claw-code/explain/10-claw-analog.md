# 10 · 精简 agent 线与 lib+bin 双靶：rust/crates/claw-analog

## 角色定位

`claw-analog` 是 claw-code 里的**独立精简 agent harness**：Cargo.toml 的自述是 "Minimal agent harness: tool loop with explicit permissions and workspace jail"（claw-analog/Cargo.toml:description），lib.rs 开篇同样自称 "Lean agent harness: tool loop, optional streaming, optional PermissionEnforcer"（claw-analog/src/lib.rs:1）。它不是 Claude Code 主 CLI 的移植或缩微——是平行的另一条产品线：一个只带 9 个工具、显式权限、工作区监禁的单二进制 agent，供脚本/CI/评测场景直接驱动，通过 NDJSON 事件流对外汇报（`--output-format json`）。

crate 形态是教科书式的 **lib+bin 双 target**：`[lib] name = "claw_analog"`（claw-analog/Cargo.toml:9-11）与 `[[bin]] name = "claw-analog"`（claw-analog/Cargo.toml:13-15）并存，main.rs 第一行点破关系："Binary wrapper for `claw_analog::run`"（claw-analog/src/main.rs:1）。最值得注意的形态细节在 claw-analog/src/main.rs:3-16：bin 以 `mod agents; mod config_cmd; mod doctor;` 三条声明把子模块**编进二进制自己**，同时又以 `use claw_analog::{load_analog_toml, AnalogConfig, ...}` 的**外部 crate 路径**消费同 crate 库面——agents.rs（489 行）/config_cmd.rs（144 行）/doctor.rs（733 行）只在 bin 侧存在，lib.rs（2944 行）独占库语义。这种混搭让子命令共享 bin 内部函数而不污染库 API。

## 内部结构

**main.rs（522 行）= CLI 壳 + 配置瀑布**。`RootCli`（claw-analog/src/main.rs:72-84）带 `args_conflicts_with_subcommands = true`（claw-analog/src/main.rs:78）。子命令四枚（claw-analog/src/main.rs:86-98）：`Doctor`（凭据/编译/配置体检）、`Config Validate`（解析 `.claw-analog.toml` 出合并预览、零 API）、`Complete`（四 shell 补全，claw-analog/src/main.rs:411-420）、`Agents`（多专用 sub-agent 顺序跑、共享基础会话）。run 模式的 `RunCli`（claw-analog/src/main.rs:121-177）旗子极密：`--permission`/`--preset`/`--lang`（en/ru 系统提示语言）/`--print-tools`（干跑打印有效工具表即退出）/`--session`（恢复用历史，claw-analog/src/main.rs:142）/`--save-session`（快照另存，claw-analog/src/main.rs:145）/`--no-runtime-enforcer`（claw-analog/src/main.rs:159，注明"路径仍监禁只是策略弱化"）/`--accept-danger-non-interactive`（claw-analog/src/main.rs:162）及六个资源上限。默认值在 claw-analog/src/main.rs:179-187：读 256KiB、24 轮、grep 200 行、glob 2000 路径、RAG 超时 30s、top-k 帽 32/绝对 256。

配置解析是三层瀑布 CLI > TOML > 推断：`merge_permission`（claw-analog/src/main.rs:256-277）里 preset 兜底规则是 **Implement→WorkspaceWrite、其余一律 ReadOnly**（claw-analog/src/main.rs:273-276）；`build_config`（claw-analog/src/main.rs:279-385）对每个字段做 `cli.x.or(file.x).unwrap_or(default)`。prompt 缺省从 stdin 读，空则报错（claw-analog/src/main.rs:461-477）。

**lib.rs（2944 行）= 循环引擎**。入口 `pub async fn run`（claw-analog/src/lib.rs:1220）：canonicalize 工作区（L1224）→ 非交互权限闸（L1225-1228）→ `resolve_model_alias`（L1229）→ `ProviderClient::from_model`（L1230）→ RAG 使能判定（L1232）→ `tool_definitions`（L1242）→ `system_prompt` 组装（L1244-1250）→ 会话引导（L1255-1258，有 session_path 走 `session_bootstrap_messages` 否则单条 user 消息）。主循环 `for turn in 0..config.max_turns`（L1284）：组 `MessageRequest`（L1288-1295）→ 流式（`stream_to_message_response`）或阻塞两路（L1298-1313）→ stderr 打 turn 摘要（L1315-1319）→ JSON 模式下写 `assistant_turn` 事件含完整 usage 四元组（L1322 起）。事件协议锚在两个常量：`NDJSON_SCHEMA = "claw-analog-ndjson"`（claw-analog/src/lib.rs:239）与 `ANALOG_DEFAULT_MODEL = "sonnet"`（claw-analog/src/lib.rs:244）——模型别名解析后走 claw-code 的 api provider 层，所以它天然多供应商。

**工具集是自有的 9 件套**（与 tools crate 的 12 件 mvp 集不同源不同名）：`build_policy`（claw-analog/src/lib.rs:870-881）给 read_file/list_dir/glob_workspace/grep_workspace/grep_search/**git_diff**（L877）/**git_log**（L878）/retrieve_context 七件挂 ReadOnly，write_file 挂 WorkspaceWrite（L880）。`tool_definitions`（claw-analog/src/lib.rs:883 起）逐一给 JSON schema；其中 **git_diff 定义在 L956、git_log 在 L971——这是 claw-analog 自己的 snake_case 独立实现，不是移植**：dispatch 臂 `"git_diff" =>`（claw-analog/src/lib.rs:2156）先过 `enforce_tool`（L2157），再验 `rev_range` 走 `is_safe_git_rev_range`（L2166-2172），拼 `git diff --no-color --no-ext-diff`（L2180-2183）+ `context_lines` 钳 0-100（L2187-2190）+ 可选 `--cached` + 路径逐条 `validate_rel_path`（L2199-2210），最后 `run_git_capped`（L2213）限流执行；`"git_log" =>` 臂（claw-analog/src/lib.rs:2216）把 max_count 缺省 20 上钳 50（L2220-2225）、输出格式钉 `%h %s`（L2245 附近）。安全边界做得很硬：rev-range 白名单式校验 + 相对路径校验 + 输出截断三重防护。

**权限与门禁**：claw-analog/src/lib.rs:24-26 直接 `use runtime::permission_enforcer::{EnforcementResult, PermissionEnforcer}`——**复用 runtime 的执法器而非重写**（07 篇的同一份代码）；`pub use runtime::PermissionMode`（L25）把它再转卖出去。`enforce_non_interactive_permission_rules`（claw-analog/src/lib.rs:30-50）是自己的独有闸：DangerFullAccess/Allow 且 stdin 非 TTY 且未显式 `--accept-danger-non-interactive` 时直接拒绝（L37-47），Prompt 无 TTY 打警告（L49-55）。会话持久化 `session_save`（claw-analog/src/lib.rs:580）写 `SessionFile`（版本+workspace+model+preset+messages）并 `atomic_write`（L598）防半截文件。文件头 `#![forbid(unsafe_code)]`（claw-analog/src/lib.rs:2）整 crate 禁 unsafe。

**测试**（claw-analog/src/lib.rs:2277 起）：`session_save_and_resume_appends_prompt`（L2436）测恢复追加、`print_tools_dry_run_lists_read_only_tools`（L2550）测干跑清单、infer_preset 三测（L2625/L2637/L2646）、git 双臂真实仓库测试（L2692 起：测试内真 init git 仓、add/commit/modify，再 `dispatch_tool("git_log", ...)` L2698 与 `dispatch_tool("git_diff", ...)` L2713 断言输出含 "initial"）、NDJSON 协议测（L2899 断言 schema 常量）。

## 外部连接

- **runtime crate**：enforcer/policy/PermissionMode 三件全从 runtime 来（claw-analog/src/lib.rs:24-26）——权限语义与主 CLI 完全同源，这是"精简但同等安全"的关键依赖边。
- **api crate**：ProviderClient/MessageRequest/StreamEvent 全家（claw-analog/src/lib.rs:14-21），模型别名、max_tokens 查表（L1226 附近的 `max_tokens_for_model`）都走 api。
- **claw-rag-service**：`resolve_rag_base_url`（claw-analog/src/main.rs:343 调用）+ run 里 rag_enabled（L1232）+ retrieve_context 工具（L879 挂 ReadOnly）——把 12 篇的 RAG 服务作为可选附件挂进循环，超时与 top-k 帽在 claw-analog/src/main.rs:344-349 控制。
- **mock-anthropic-service**（dev-dependency）：测试用确定性 mock 服务跑全循环，不烧真 API。
- **how_to_run.md**（仓根）：claw-analog/src/main.rs:1 与 `--session` 帮助文本（claw-analog/src/main.rs:140-141）都点名引用——文档即接口。

## 数据流

一次 `claw-analog --workspace . --permission workspace-write "修这个 bug"` 的生命周期：

1. claw-analog/src/main.rs:389 解析 CLI → 配置瀑布（L256-385）合成 `AnalogConfig`。
2. claw-analog/src/main.rs:512 调 `claw_analog::run(config, &mut stdout)`。
3. run（claw-analog/src/lib.rs:1220）建 client/工具表/系统提示（工具表按 permission_mode 过滤，L1242）。
4. JSON 模式先发 `run_start` 事件（L1266-1282，含 schema/model/permission/preset/session/rag_enabled 十字段）。
5. 每轮（L1284 起）：模型回复 → 文本 delta 实时流出（Rich 直写 stdout；Json 发 `assistant_text_delta`）→ tool_use 块进 `dispatch_tool`（git_diff 臂 L2156/git_log 臂 L2216 等九臂）→ enforcer 先行（L2157 模式）→ 工具结果作为 ToolResult 消息回灌 → 下一轮。
6. 快照点触发 `session_save`（L580）原子落盘；恢复时 `session_bootstrap_messages`（L1256）把历史+新 prompt 拼成消息序列。
7. 事件消费者（脚本/CI）按 NDJSON 行解析 turn_start/assistant_turn/assistant_text_delta，stderr 的人类可读诊断与 stdout 的机器流严格分离（claw-analog/src/main.rs:155 帮助文本明言）。

## 设计决策

- **bin 挂 mod + 外部引 lib 的双消费**：agents/config_cmd/doctor 只属 bin（claw-analog/src/main.rs:3-5），lib 面保持纯净的 `run`+配置+常量；想给库加子命令的人会被迫想清楚"这是库语义还是 CLI 语义"。
- **权限三闸纵深**：非交互门禁（claw-analog/src/lib.rs:30）→ enforcer 策略（复用 runtime）→ 工具级路径监禁/rev-range 校验/输出截断——同一信念在三层各挡一次，单层失守不致全域沦陷。
- **git 工具自研而非移植**：主工具层的 bash 是全能力 shell；claw-analog 不给 bash，只给白名单化的 git_diff/git_log 两窗（参数钳制+安全 rev 校验+capped 输出），把"模型能干的坏事"从命令空间层面收窄——这是它与主 CLI 哲学分歧的最大单点。
- **事件协议常量化**（L239）+ schema 字段钉在 run_start（L1271）：消费者可以按 schema 字符串分版本解析，演进不破机。
- **atomic_write 会话快照**（L598）：会话文件永远完整，进程被杀最多丢最近一轮。
- **默认即安全**：preset 未指定时权限兜底 ReadOnly（claw-analog/src/main.rs:273-276）、非 TTY 拒危险档（claw-analog/src/lib.rs:37）——危险操作需要两处显式 opt-in 才可能发生。

## 新人提示

- 改工具行为先读 dispatch 九臂（L2156 区域为 git 双臂样板）：**每个臂的第一行都是 enforce_tool**（L2157），新臂漏掉这行等于绕过权限层——测试未必兜得住。
- `--no-runtime-enforcer`（claw-analog/src/main.rs:158-160）只弱化策略层，路径监禁仍在；安全评审时别把这两层混为一谈。
- run（L1220）与 session_save（L580）是批回执钉过的两个地标，读循环从 L1220 向下、读持久化从 L580 向下即可覆盖主干；长 match 对应 dispatch_tool 九臂（L2156 起），不在 lib.rs 头部。
- git 测试用例（L2692-2725）真跑 git 命令，CI 缺 git 时失败不代表逻辑坏——先查环境再查代码。
- doctor.rs（733 行）是排查首选：`claw-analog doctor` 自检凭据、`cargo check`、配置合并预览与可选 TCP ping（claw-analog/src/main.rs:88 帮助文本）。
