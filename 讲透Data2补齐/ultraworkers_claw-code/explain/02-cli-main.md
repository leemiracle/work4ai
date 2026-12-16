# 02 · CLI 巨石：rust/crates/rusty-claude-cli/src/main.rs（19831 行）

## 角色定位

`rust/crates/rusty-claude-cli/src/main.rs` 是 claw-code 的可执行入口，单文件 19831 行，全仓最大源文件（第二名 runtime/config.rs 3894 行，差 5 倍）。一个文件承担 CLI 产品四层职责：进程入口与错误协议（`main` main.rs:330）、参数解析与分发（`parse_args` main.rs:1479 → `CliAction` main.rs:1163 → `run` main.rs:995 巨型 match）、交互式 REPL（`LiveCli` main.rs:7135 起 44 方法）、agent 循环流式适配层（`AnthropicRuntimeClient` main.rs:12534 + `CliToolExecutor` main.rs:13857）。

默认模型常量钉在 main.rs:73：`const DEFAULT_MODEL: &str = "anthropic/claude-opus-4-7"`，快照测试锁死（main.rs:15036）——改默认模型是显式契约变更。

## 内部结构

**入口层**：`main()`（main.rs:330-430）只调 `run()` 并格式化错误。JSON 模式下错误按 `status/error_kind/action/hint` 结构化输出到 stdout（main.rs:346-356），`classify_error_kind`（main.rs:437）把文案前缀归成 snake_case 机器可读 kind；文本模式 stderr 打 `[error-kind: …]` 前缀（main.rs:413-426）——下游无需正则刮散文。

**解析层**：`parse_args`（main.rs:1479）是约 790 行手写 while-match 状态机，不用 clap，维护 15+ 个局部可变状态（main.rs:1480-1505）。细节密度极高：重复 flag 检测（main.rs:1537-1543 `#468`）、`-p` 短 prompt 捕获（main.rs:1500-1502）、未知选项近邻建议（`CLI_OPTION_SUGGESTIONS` main.rs:289-311）。产物是 17 变体 `CliAction` 枚举（main.rs:1163 起：Prompt/Repl/ResumeSession/Status/Doctor/Config/Models/Export/Plugins/Skills/Mcp/Agents…）。

**分发层**：`run()`（main.rs:995-1160）先做三件全局事——JSON 模式抑制配置告警（main.rs:1000-1003，对应 runtime config.rs:21 开关）、切全局 cwd（main.rs:1004-1005）、再 match CliAction 逐臂派发。`Prompt` 臂（main.rs:1059-1087）是 `claw -p` 一次性路径：管道 stdin 当上下文仅限 `DangerFullAccess`（main.rs:1077-1081，交互审批需要 stdin）。

**REPL 层**：`LiveCli`（main.rs:7135-7143）七字段：model/allowed_tools/permission_mode/system_prompt/runtime/session/prompt_history。`impl LiveCli`（main.rs:7628 起）44 方法覆盖：回合执行（`run_turn`/`run_turn_with_output`）、斜杠命令（`handle_repl_command`）、模型切换（`set_model`）、会话管理（`resume_session`/`export_session`）、状态打印族（`print_status`/`print_cost`）、内置 agent 命令（`run_bughunter`/`run_ultraplan`/`run_teleport`）与 git 三件套（`run_commit`/`run_pr`/`run_issue`）。

**运行时适配层**：`BuiltRuntime`（main.rs:7165）包装 `Option<ConversationRuntime<AnthropicRuntimeClient, CliToolExecutor>>` 加 plugin/MCP 活性位，Deref/DerefMut（main.rs:7219-7235）伪装成 runtime 本体，`Drop`（main.rs:7237-7242）逆序关 MCP 与插件——RAII 保证 REPL 崩溃也拆干净子进程。

## 外部连接

- **runtime crate**：main.rs:60-65 巨型 use；`Session`、`ConversationRuntime`、`HookAbortSignal` 全走 01 篇 barrel。
- **api crate**：`AnthropicRuntimeClient::new`（main.rs:12547）内直接调 `detect_provider_kind`/`AnthropicClient::from_auth`/`PromptCache::new`（main.rs:12576-12598），构建 `ProviderClient` 三变体。
- **tools crate**：main.rs:68-71 引入 `mvp_tool_specs`/`GlobalToolRegistry`/`execute_tool`——工具真正执行不在本文件。
- **plugins crate**：`print_plugins` 消费 PluginManager；`runtime_hook_config_from_plugin_hooks`（main.rs:12028）把插件钩子翻译成 `RuntimeHookConfig`。
- **模型溯源**：`ModelProvenance`（main.rs:103-115）记录 flag/env/config/default 四级来源（main.rs:80-90 枚举），env 探测序 `CLAW_MODEL → ANTHROPIC_MODEL → ANTHROPIC_DEFAULT_MODEL`（main.rs:250）——`claw status` 可审计 `--model` 是否真被采纳。

## 数据流

**一次 `claw -p "任务"` 的旅程**：argv → `parse_args` 产 `CliAction::Prompt` → `LiveCli::new` 构建 runtime → `run_turn_with_output` → `ConversationRuntime` 循环调 `ApiClient::stream`（main.rs:12629）：

1. 组装 `MessageRequest`（main.rs:12634-12646）：模型/max_tokens/系统提示拼接/工具过滤（`filter_tool_specs` 按 allowedTools 白名单）/`tool_choice: Auto`/`stream: true`。
2. `self.runtime.block_on`（main.rs:12648）进入 tokio 块——CLI 全同步外壳、异步仅限 API 调用域。
3. **post-tool 停摆重试**（main.rs:12650-12673）：工具结果续传时首事件套 `POST_TOOL_STALL_TIMEOUT`（10s，main.rs:281）超时，失败则原请求重发一次（continuation nudge）。
4. `consume_stream`（main.rs:12681-12871，约 190 行）逐事件消费 SSE：TextDelta 边到边经 `MarkdownStreamState` 渲染 stdout（main.rs:12770-12774）；InputJsonDelta 累积进 `pending_tool`（main.rs:12778-12782）；Thinking/Signature 增量累积进 `pending_thinking`（main.rs:12783-12798，中文注释标注是修 DeepSeek V4 reasoning_content 协议 bug）；ContentBlockStop 一次性落 `AssistantEvent::ToolUse`/`Thinking`（main.rs:12808-12823）。
5. **兜底降级**：流式全程无 MessageStop 但有内容则补 stop（main.rs:12842-12849）；连事件都没有就降级非流式 `send_message` 重发（main.rs:12858-12870）。
6. 模型调工具时 `CliToolExecutor::execute`（main.rs:13943）三路分派：ToolSearch 查注册表（main.rs:13955-13956）、MCP 运行时工具走 `RuntimeMcpState`（main.rs:13957-13958）、其余进 `GlobalToolRegistry`；入口先过 allowedTools 白名单闸（main.rs:13944-13952）。

## 设计决策

- **不用 clap 手写 790 行解析**：换取对错误文案、近邻建议、重复 flag 追踪的完全控制——错误输出本身就是 API。
- **同步 REPL + 块内异步**：`AnthropicRuntimeClient` 自持 `tokio::runtime::Runtime`（main.rs:12535、12600），block_on 隔离——避免全程序 async 化。
- **Anthropic 路径绕过统一工厂**：main.rs:12566-12583 手动构建而非走 `from_model_with_anthropic_auth`，为显式套 `read_base_url()`（读 `ANTHROPIC_BASE_URL`）——mock-server 测试管线依赖这个注入点，并独占挂 `PromptCache`。
- **巨石不拆的代价**：15036 行起混入 4800 行单元测试与 main.rs:6358 起的 git 辅助函数，任何改动 recompile 整个 19831 行单元。
- **模型名前置路由**：`anthropic/`、`grok`、`openai/` 前缀（DEFAULT_MODEL 即 `anthropic/` 格式）在 `detect_provider_kind` 优先于环境变量。

## 新人提示

1. 定位命令行为先查 `CliAction` 枚举（main.rs:1163）再反查 parse_args 对应臂与 run() 分发臂——三处行号差很远，别顺读全文。
2. `consume_stream` 里 stdout 与事件流双轨：`emit_output=false` 时渲染进 `io::sink()`（main.rs:12693-12699）——单测/JSON 模式静默但事件照发。
3. `LiveCli` 的 44 方法是斜杠命令的地面真相：改 `/model`、`/cost` 行为先找 `set_model`、`print_cost`。
4. 常量带 issue 号注释（`#468`/`#781`/`#148`）是活文档习惯，顺藤摸 GitHub issue 可拿设计背景。
5. main.rs:12704 的中文注释证明多语言协作——PR 前确认注释语言跟随邻近代码。
