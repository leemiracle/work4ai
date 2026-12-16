# 03 · ecc2：Rust 重写的 Agentic IDE 控制平面

> 锚点基线 commit `1b3ccb85`。ecc2/ 是全仓的"第二代形态"：用 Rust 把 v1 的 Node 工具链重写为带 TUI 的会话编排控制平面。WORKING-CONTEXT.md:16 明示 "still alpha rather than GA"——当 v1 治理理念的 Rust 表达读。

## 一、角色定位

Cargo.toml:2-5 定义包名 `ecc-tui` v0.1.0，描述 "ECC 2.0 — Agentic IDE control plane with TUI dashboard"。它要解决的问题：**多个 agent 会话并行跑在不同 worktree 里，谁来分配任务、监测积压、合并结果？** v1 的答案是 Node 脚本群（第 4 篇），ecc2 编译成单二进制，统一在 `~/.claude/ecc2.db`（config/mod.rs:53-54）的 SQLite 上。技术栈（Cargo.toml:12-38）：ratatui 0.30+ crossterm 0.28；tokio full；rusqlite 0.32 bundled；git2 0.20；clap 4 derive；release 开 lto+strip（:41-44）。代码 15,513 行，三大件：dashboard.rs 4359、manager.rs 3249、main.rs 2749。模块树七个：comms/config/observability/session/tui/worktree/main.rs。

## 二、内部结构

### 2.1 main.rs：CLI 门面与 25+ 子命令

`#[command(name = "ecc", ...)]`（main.rs:15）。Commands 枚举（main.rs:43-262）四组：**生命周期**（Dashboard/Start/Stop/Resume/Sessions/Status）、**委派路由**（Delegate :61-73 派生；Assign :74-86 "Route work to an existing delegate when possible"；DrainInbox :87-99 limit=5 消化未读 handoff；AutoDispatch :100-110 跨 lead 扫 lead_limit=10）、**积压协调**（CoordinateBacklog :111-133，dispatch+rebalance 循环带 --until-healthy/--max-passes）、**worktree 治理**（WorktreeStatus/MergeWorktree/PruneWorktrees）及 Messages（:264-288，MessageKind 五种 Handoff/Query/Response/Completed/Conflict）。

隐藏命令 `RunSession`（:270-282，`#[command(hide = true)]`）是内部执行器——daemon 派生自身二进制跑会话。`WorktreePolicyArgs`（:21-41）是共享三态开关。无参数默认进 Dashboard（:329-331）。

### 2.2 session/manager.rs：3249 行编排策略核心

公开 API 覆盖全生命周期（manager.rs:18-1359）。AssignmentAction 四值（Spawned/ReusedIdle/ReusedActive/DeferredSaturated，main.rs:394-400 消费）体现分配策略：**先重用空闲 delegate，再重用活跃，饱和则延迟**。`run_session`（manager.rs:829-855）是状态守卫+命令构造：`build_agent_command`（:1131-1146）拼 `claude --print --name ecc-{session_id} {task}`，stdin 接 Stdio::null()。

**重要勘误**：CLI 帮助文本到处写 "Agent type (claude, codex, custom)"（main.rs:52-54 等十余处），但 `agent_program`（manager.rs:812-817）只认 `"claude"`，其他值直接 `anyhow::bail!("Unsupported agent type")`——codex/custom 是**未实现的宣称**，ecc2 只能编排 Claude Code 会话。

### 2.3 session/store.rs：1416 行 SQL 状态层 + DaemonActivity 策略信号

StateStore（store.rs:13）承载全部持久化，方法五组：会话 CRUD、消息（unread_task_handoff_*/mark_messages_read）、输出流、工具日志、daemon 活动。`DaemonActivity`（store.rs:18-100）是协调策略的"记忆"：`prefers_rebalance_first`（:42）依据近期 pass 效果决定下轮先 rebalance 还是先 dispatch；`dispatch_cooloff_active`（:57）防对饱和系统连续派发；`operator_escalation_required`（:94）标记需人工介入（daemon.rs:170-206 消费）。

### 2.4 runtime/output：同步 SQLite 的异步缝合

runtime.rs 的 `DbWriter`（runtime.rs:31-35）用 `mpsc::unbounded_channel` + 专属 `std::thread`（:33-36）把 SQLite 写从异步流隔离——tokio 任务通过 DbMessage 枚举（:18-29）带 oneshot ack 发给写线程，是 rusqlite 与 tokio 的经典缝合。output.rs 配 OUTPUT_BUFFER_LIMIT（dashboard.rs:17）做环形缓冲。

### 2.5 tui/：4359 行 dashboard 与全键盘控制台

`Dashboard` 结构（dashboard.rs:41）持有 StateStore、Config、output broadcast、未读计数、worktree 健康映射（:54-66）。四窗格 Pane 枚举（:93-98）：**Sessions/Output/Metrics/Log**。渲染函数群（:208-569）含 render_split_diff_output（:414）；diff 预算 6/80 行（:35-36）。app.rs 事件循环（app.rs:14-75）：`event::poll(250ms)` 轮询，键位 30+——Tab 切窗格、n 新会话、a 分配、b/B rebalance、m/M 合并、p/t/w 三策略开关、s/u 停止恢复。widgets.rs（281 行）提供 TokenMeter/BudgetState——成本治理在 TUI 是一等公民（config/mod.rs:32-33）。

### 2.6 comms 与 observability

comms/mod.rs 五类 MessageType（TaskHandoff/Query/Response/Completed/Conflict，:8-19）——Conflict（"two agents editing the same file"，:18）是多 worktree 并行编辑的显式建模。observability/mod.rs 的 `compute_risk`（:56-100）是**启发式风险评分**：base_tool_risk+file_sensitivity+blast_radius+irreversibility 四维累加 clamp 到 [0,1]，按 RiskThresholds 三档（config/mod.rs:15-19）映射 SuggestedAction（Allow/Review/RequireConfirmation/Block）。

### 2.7 worktree/：git2 封装

worktree/mod.rs 提供 create_for_session/diff_summary/merge_readiness/merge_into_base（:37-309）；默认根 `/tmp/ecc-worktrees`（config/mod.rs:55），上限 6（:57）。

## 三、外部连接

**被编排者**：claude CLI（manager.rs:814）——`--print` 非交互模式。**与 v1 关系**：共享 `~/.claude/` 命名空间但数据库分家（v1 `.claude/ecc/state.db` 的 sql.js，ecc2 `.claude/ecc2.db` 的 rusqlite）——**两代状态互不兼容**。research/ecc2-codebase-analysis.md 数字过期（记 4417 行、ratatui 0.29，实际 15,513 行、0.30——先对 Cargo.toml）。

## 四、数据流

```
ecc start --task "..."
  → create_session（manager.rs:18）→ insert_session(Pending) → 可选建 worktree
  → spawn 隐藏子命令 RunSession（main.rs:270）→ run_session（manager.rs:829）
      → claude --print --name ecc-{id} {task}
      → DbWriter 线程持续 append_output_line（runtime.rs:31）
      → 退出 → update_state(Completed|Failed)
编排面：unread_task_handoff_targets（store.rs:689）
  → assign_session：重用 idle/active delegate 或 spawn；饱和则留 inbox
  → coordinate_backlog 循环 dispatch↔rebalance 直至 healthy/max-passes
  → daemon 心跳（30s）auto_merge/auto_prune/auto_dispatch
TUI：250ms 轮询 draw + tick() 刷新
```

## 五、设计决策

1. **SQLite 单文件状态总线**：会话、消息、输出、工具日志、daemon 活动全在一个 ecc2.db——CLI 子命令、daemon、TUI 三种进程形态共享真相源。
2. **分配优先重用而非生成**：ReusedIdle/ReusedActive 排在 Spawned 语义前（main.rs:394-400），配合 DeferredSaturated 控制并行爆炸——默认 max_parallel_sessions=8（config/mod.rs:56）。
3. **daemon 的自适应节律**：DaemonActivity 记近期 pass 效果，prefers_rebalance_first/dispatch_cooloff_active（store.rs:42/:57）让协调循环有短期记忆，不是 dumb cron。
4. **同步 SQLite 的异步缝合**：DbWriter 专属线程+mpsc（runtime.rs:31-60）是 rusqlite 生态标准答案。
5. **alpha 的诚实边界**：agent 类型只实现 claude（manager.rs:812-817）；codex/custom 宣称超前于实现。

## 六、新人提示

- 构建运行：`cd ecc2 && cargo build --release`，无参数 `./ecc` 进 TUI；按 `?` 看键位。
- 别信帮助文本的 codex/custom：agent_program 只认 claude。
- 读码顺序：Commands 枚举 → 六态状态机（session/mod.rs:26-32）→ manager.rs 策略群 → dashboard.rs。
- 调试：`sqlite3 ~/.claude/ecc2.db` 查 sessions/messages/output_lines。
