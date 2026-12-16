# 讲透 claw-code（ultraworkers/claw-code）

> Claude Code 开源复刻：Rust 内核（11 crate workspace v0.1.3）+ Python 移植层（大半为 TS 归档占位桩）。194,966★。全链完成于 2026-11-22（f22 轮，从认领到收官 ~2.5h）。

## 全链状态

| 环节 | 状态 | 产物 |
|---|---|---|
| deepwiki | ✅ TRUE_100 | `deepwiki/`（INDEX+全页） |
| understand 图谱 | ✅ 1880n/3041e/16 层/16 步 tour，validator 0 issues | 仓内 `.understand-anything/knowledge-graph.json` @08106b0c，fingerprints 276 |
| onboarding | ✅ 5992 字 8 节 47 锚 | `onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇 27k+38k 字符，338 file:line 锚+397 上下文锚 | `explain/01-12` |
| 锚终验 | ✅ **940/940 好 0 坏**（anchor_verify 独立跑） | — |

批分析：21 批/48 分片，4 并发 36 分钟（含 Rust 跨 crate use 重扫、C 类盲区七类甄别）。merge 1880n/3041e 仅 17 条 tested_by 孤儿边安全网 drop、零悬空。

## 核心勘误与甄别（源码实证，行号锚全核实）

1. **插件契约是主动拒绝非兼容（勘误级）**：`plugins/src/lib.rs:1689-1745` `detect_claude_code_manifest_contract_gaps` 在 serde 反序列化前拒绝 Claude Code 的 skills/mcpServers/agents/commands-globs/SessionStart 字段并给迁移指引——claw 只认目录布局（plugin.json 双定位 L1747-1763）、只支持三钩子（PreToolUse/PostToolUse/PostToolUseFailure）+结构化 commands。
2. **crates.io 陷阱**：`cargo install claw-code` 装到的是废弃 stub，正名 `agent-code`（README:117-119）。
3. **三代 workspace 形态考古**：会话快照实证 v0.1.0 2 成员→6 成员→当前 11 crate 通配 v0.1.3；core/tool-exec/mcp-client 消失于重构。
4. **src/ 大半是 TS 归档占位桩**：29 个同构 `__init__.py` 元数据桩（`_archive_helper.py:9-17` load_archive_metadata 导入期副作用）；`src/task.py` 是破损自引用壳（运行时 ImportError）；`parity_audit.py:8` 的 ARCHIVE_ROOT 指向不存在的 archive/ 目录——移植未完成的诚实标记。
5. **死资产**：runtime/Cargo.toml:11 声明 plugins path 依赖但 src 零引用（grep "plugins::" 零命中）；test_isolation.rs 零消费（ROADMAP #41）；claw-rag db.rs truncate_index `#[allow(dead_code)]`。
6. **同名异物**：`api::ApiClient`（lib.rs:22 别名→AnthropicClient）≠ runtime 的 ApiClient trait；PluginManager 双定义是 Registry 纯转发（L1169-1174）。
7. **claw-rag 维度口径**：embed.rs:31 注释 1536 维 vs 实现 DIM=16（L104）；truncate_snippet 双处重复实现。
8. **PermissionMode 隐式契约**：permissions.rs:8-15 靠枚举声明序派生 Ord 支撑 enforcer 的 >= 判定。
9. **main.rs:12704 起中文注释**：修 DeepSeek V4 reasoning_content 协议 bug 的 thinking 累积逻辑（多语言实证）。
10. **批回执锚也会错（流程教训）**：批 17 回执的 GIT_TOOLS 五工具锚被 explain 写手按"锚必须源码核实"铁律抓出不可复现（全 workspace 零命中），真身是 claw-analog 的 git_diff/git_log（lib.rs:956/971）。

## 复刻对照价值

对 Claude Code 逆向（讲透ClaudeCode-REA）的互补样本：一个 195k★ 社区复刻项目如何取舍原版契约（拒 fields / 认 layout）、如何管理移植未完成态（占位桩+parity 账本）、以及 Rust 巨石 REPL（main.rs 19831 行 LiveCli 44 方法）的极限形态。
