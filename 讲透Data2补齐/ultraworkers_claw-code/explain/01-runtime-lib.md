# 01 · runtime crate 根与 barrel 中枢：rust/crates/runtime/src/lib.rs

## 角色定位

`rust/crates/runtime/src/lib.rs` 只有 207 行，却是整个 claw-code 二进制的"宪法文件"。crate 级文档（lib.rs:1-5）自述其领地：会话持久化（session persistence）、权限评估（permission evaluation）、提示词组装（prompt assembly）、MCP 管道（MCP plumbing）、工具侧文件操作与驱动交互/单轮对话的核心会话循环（core conversation loop）。在知识图谱中它是本仓被引用最密集的文件节点（70 条边直接挂靠，全仓第一梯队；任务书标注 pagerank #4），原因很简单：CLI 巨石 `rusty-claude-cli/src/main.rs` 的全部 `use runtime::…` 语句都落在它 re-export 的符号上。

它的工程身份是 **barrel 模块**（re-export 中转层）：L7-54 声明 47 个子模块（含 `#[cfg(test)]` 的 `trust_resolver`），L56-199 用约 40 组 `pub use` 把各子模块的公共类型整批搬运到 crate 根命名空间。读者在 main.rs:60-65 看到的那个庞大的 `use runtime::{…}` 清单，每一项都能在 lib.rs 的 re-export 段找到出处。

## 内部结构

文件三段式，无任何逻辑代码：

**模块声明段（lib.rs:7-54）**：47 个 `mod`/`pub mod`。可见性分两档——`pub mod`（如 `bash_validation` lib.rs:9、`branch_lock` lib.rs:11、`g004_conformance` lib.rs:17）允许外部走全路径 `runtime::session_control::…`；私有 `mod`（如 `session` lib.rs:40、`config` lib.rs:13、`conversation` lib.rs:15）则只能经 barrel 消费。这张可见性表本身就是一张"哪些子系统愿意暴露内部路径"的声明图。

**re-export 段（lib.rs:56-199）**：按子模块逐组搬运。规模最大的一组是 config（lib.rs:67-77，一次性导出 33 个类型：`ConfigLoader`/`RuntimeConfig`/全部 `Mcp*` 配置族/`CLAW_SETTINGS_SCHEMA_NAME`）；session 组（lib.rs:174-177）导出 `Session`/`ConversationMessage`/`ContentBlock`/`SessionFork` 等 8 个类型；conversation 组（lib.rs:82-86）导出 agent 循环四件套 `ConversationRuntime`/`ApiClient`/`ToolExecutor`/`AssistantEvent`——这四型正是 main.rs:7166 泛型 `ConversationRuntime<AnthropicRuntimeClient, CliToolExecutor>` 的来源。

**测试基础设施（lib.rs:201-207）**：`test_env_lock()` 用 `OnceLock<Mutex<()>>` 提供进程级互斥锁，供修改环境变量的测试串行化——与 api crate client.rs:164 的 `env_lock()` 同款模式（跨 crate 复制的惯用法）。

另有一处极易看漏的语义细节：lib.rs:43 `pub use session_control::SessionStore;` 夹在模块声明中间而非集中放在 re-export 段——阅读时别按行号区间推断结构，`mod` 与 `pub use` 在此文件是交错排列的。

## 外部连接

- **rusty-claude-cli**：最大消费者。main.rs:60-65 一口气引入 30+ 个 barrel 符号；`LiveCli`（main.rs:7135）持有的 `BuiltRuntime`/`SessionHandle`/`PluginRegistry` 全部经此通道。
- **api crate 反向依赖**：providers/mod.rs:406 出现 `runtime::ModelFamilyIdentity`——api 依赖 runtime 的 Cargo 反向边（prompt.rs 组导出 `ModelFamilyIdentity` lib.rs:148），两个 crate 互相依赖，barrel 是环的入口。
- **tools crate**：`stream_with_provider`（tools/src/lib.rs:5234）消费 `ProviderClient` 之外的 `AssistantEvent` 族。
- **plugins crate**：注意——runtime 的 Cargo.toml:11 声明了 `plugins = { path = "../plugins" }` 依赖，但 `grep plugins:: rust/crates/runtime/src/` 零命中。这是"声明依赖未接线"的勘误级事实：依赖只在 Cargo.toml 层存在，src 层零引用（详见 06 篇）。
- 图谱批回执：lib.rs 节点 70 条邻接边全仓最高，但它 1 条边也不是"代码调用"——全部是 `pub use` 汇聚出的符号依赖，这正是 barrel 文件的图谱指纹。

## 数据流

barrel 本身无运行时数据流，但它决定了三个跨子系统数据流的**类型路由**：

1. **对话主流**：`Session`（经 lib.rs:174）↔ `ConversationRuntime`（经 lib.rs:82）↔ CLI。每条消息以 `ConversationMessage` 为载体，内部装 `ContentBlock` 四变体（session.rs:33-52：Text/Thinking/ToolUse/ToolResult）。
2. **配置流**：`ConfigLoader`（经 lib.rs:67）产出的 `RuntimeConfig` 被 `RuntimeFeatureConfig`（lib.rs:74）视图化后，喂给 hooks/plugins/MCP/sandbox 四个子系统的开关判断——config.rs pagerank #3 的地位由这条供给链撑起。
3. **MCP 流**：`McpServerManager` + `McpStdioProcess`（经 lib.rs:117-125，一次性导出 25 个 JSON-RPC 类型）构成 main.rs:7158 `RuntimeMcpState` 的全部字段类型。

## 设计决策

- **barrel 而非拆 crate**：47 个子系统（session/MCP/权限/sandbox/policy/recovery…）塞进一个 crate，靠 lib.rs 统一门面。代价是编译单元巨大（runtime 是 rust workspace 的依赖汇聚点），收益是消费方 main.rs 的 use 语句稳定——子模块内部重组不影响外部。
- **可见性即 API 契约**：`session` 是私有 mod 但全量 re-export，外部拿不到 `runtime::session::Session` 路径只能拿 `runtime::Session`——路径被刻意锁死在 crate 根，防止消费者绕过 barrel 建立脆弱路径依赖。
- **cfg(test) 例外**：`trust_resolver`（lib.rs:51-52、192）只对测试可见，barrel 里也挂了 cfg 门——测试专用符号不污染正式 API 面。
- **中文注释已渗入核心文件**：本文件无中文，但 main.rs:12704 出现中文注释（"累积 reasoning_content 到 Thinking 块"）——该仓是多语言协作的活体样本，读源码时别假设注释语言统一。

## 新人提示

1. 找符号出处别全文 grep：先查 lib.rs:56-199 的 re-export 段定位子模块，再进子文件——比直接搜 main.rs 快一倍。
2. lib.rs 不是文档中心但 crate doc（L1-5）是全仓最好的子系统清单速查表，5 行覆盖 47 模块。
3. 改动子模块公共类型时必须同步改 barrel，否则下游编译错误会指向 main.rs 而非真实病灶（经典 barrel 追责陷阱）。
4. 图谱上 lib.rs 的高中心性是"符号汇聚"不是"逻辑汇聚"——分析架构时请穿透它看 47 个子模块的真实分层（session 持久化层 / conversation 循环层 / mcp\* 协议层 / policy+permission 治理层）。
5. 注意 `#[cfg(test)]` 交错的 mod 声明（lib.rs:51-52）：贡献 PR 时若在 trust_resolver 加非测试代码会静默不编译。
