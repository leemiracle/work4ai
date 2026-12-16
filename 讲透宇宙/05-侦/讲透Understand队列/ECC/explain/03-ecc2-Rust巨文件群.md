# 03 · ecc2——Rust 控制面巨文件群：v1 到 v2 的四倍膨胀

## 一、角色定位

`ecc2/` 是 "ECC 2.0" 的 Rust 控制面重写，Cargo 自述 "Agentic IDE control plane with TUI dashboard"（ecc2/Cargo.toml:5）。管理 agent 会话全生命周期：启动/委托/恢复、worktree 调度、决策日志、context graph、定时任务、远程 dispatch、成本遥测+ratatui 仪表盘。包名 `ecc-tui` version 0.1.0（Cargo.toml:2-3）——两代同名同版本，膨胀全发生在 0.1.0 内部。

规模对比（两仓 `wc -l` 实测）：本仓 52141 行 vs 姊妹仓 v1 15513 行（3.4×）。四大巨文件：**dashboard.rs 15162**（v1 4359，3.5×）、**main.rs 12595**（v1 2749，4.6×）、**manager.rs 8190**（v1 3249，2.5×）、**store.rs 7109**（v1 1416，5.0×）。任务书"manager 4 倍演进"实测 2.5 倍，4.6× 是 main.rs——口径以本表为准。

## 二、内部结构

### 2.1 main.rs 12595 行：六棵命令树+一个 1398 行 match

命令面由 **6 个 clap::Subcommand enum** 组成（onboarding 所称"七命令树"及含 Metrics/Observation 的清单均与实测不符）：顶层 `Commands`（main.rs:110-438，328 行，**32 个命令**：会话面 15 如 Start/Delegate/Resume/Sessions/Status/Team/Dashboard、多 agent 协调 8 如 Assign/DrainInbox/AutoDispatch/Rebalance*、worktree 治理 5 如 MergeWorktree/MergeQueue/PruneWorktrees、迁移调度 3=Migrate/Schedule/Remote、遥测 1=ExportOtel）+ 五棵子命令树 `MessageCommands`（main.rs:441）、`ScheduleCommands`（:468）、`RemoteCommands`（:518）、`MigrationCommands`（:616）、`GraphCommands`（:740）。

`async fn main`（main.rs:1349）极薄：tracing → `Cli::parse()` → `Config::load()` → `StateStore::open` → `match cli.command`（main.rs:1359）——巨型 match 铺到 :2757 闭合（**1398 行**，任务书称 1411，实测为准），"Some(Commands::" 全文 92 处。None arm 落 Dashboard（:1360），裸跑 `ecc2`=开 TUI。其余约 9800 行是 handler 与内嵌测试（如 main.rs:4544）。

### 2.2 session/store.rs 7109 行：StateStore 持久化中枢

`pub struct StateStore`（store.rs:26）包 rusqlite Connection，`impl StateStore`（store.rs:158）从 :159 `open` 起 **92 个 pub fn**——schema 迁移、表 CRUD、定时任务、dispatch 队列、context graph 全在一个 impl。`open` 先 `PRAGMA foreign_keys = ON`（store.rs:161）再建 16 张 `CREATE TABLE IF NOT EXISTS`（store.rs:171-382），覆盖会话域（sessions/messages/session_output/session_board/session_profiles/tool_log）、决策（decision_log）、图谱（context_graph 三表+connector_checkpoints）、调度（pending_worktree_queue/scheduled_tasks/remote_dispatch_requests）、运维（conflict_incidents/daemon_activity）。store.rs:5139/5190/5701 另有三处不带 IF NOT EXISTS 的 `CREATE TABLE sessions`——是 `#[cfg(test)]` 迁移测试（:5132/:5695）复现旧 schema 再断言 open() 自动迁移，grep 计数别混入。

### 2.3 session/manager.rs 8190 行：会话编排引擎

全文件 108 个函数（45 pub）。两个入口级守护：`enforce_session_heartbeats`（manager.rs:787）与 `enforce_budget_hard_limits`（manager.rs:1177）——main.rs 的 sync_runtime_session_metrics 在多数命令路径调用。**v1→v2 最有故事的一处**：`agent_program`（manager.rs:2329-2345）现经 `HarnessKind` 分派四种 harness 二进制 Claude/Codex/OpenCode/Gemini（:2341-2344），且优先读 `cfg.harness_runner` 可配置 program（:2332-2338）。姊妹仓 v1 的 agent_program（其 manager.rs:812-817）**只认 claude 其余 bail** 而 CLI 已宣传 "claude, codex, custom"——姊妹仓钉版的"agent 类型宣称超前"勘误在 v2 真实修复（manager.rs:4544/:4562 回归测试）。会话启动走 spawn_claude_code（manager.rs:2733）。

### 2.4 tui/dashboard.rs 15162 行：单文件仪表盘

`Dashboard` 结构（dashboard.rs:82）+ `impl Dashboard`（dashboard.rs:504）+ 渲染族 render（dashboard.rs:636）/render_header（:672）/render_sessions（:704）/render_output（:828）/render_split_diff_output（:949）——无 draw_ 前缀。tui 模块另有 app.rs（事件循环 `tui::app::run`，被 main.rs:1361 调用）、widgets.rs 382 行。

### 2.5 config/mod.rs 1806 行：分层 toml 合并

`Config::load`（config/mod.rs:492-501）收集全局+项目两组路径，`load_from_paths`（config/mod.rs:503-520）**分层合并**：default 序列化成 toml::Value（:506）后逐文件 merge（:511-515），后写覆盖——default → global → project。全局含 legacy `~/.claude/ecc2.toml`（:531-537 排前）与新路径（:539-548 去重）；项目路径从 CWD **逐级向上遍历父目录**（:550-561）——monorepo 子目录能找到仓库级配置。v1 仅 205 行，8.8× 增长就是这套合并+harness runner 配置面。

### 2.6 其余模块

daemon.rs 1322（v1 1285 几乎没长）、worktree/mod.rs 2672（v1 843，3.2×）、notifications.rs 635、observability/mod.rs 423（ExportOtel 消费端）、session/runtime.rs 379、output.rs 172、comms/mod.rs 156。

## 三、外部连接

- **依赖面**（Cargo.toml）：ratatui+crossterm（:16-17）、tokio full（:20）、rusqlite bundled（:23）、git2 ssh（:26）、ureq（:34）、clap 4 derive（:37）；vendored-openssl feature（:11-12）。
- **与 JS/Python 生态**：ecc2 独立二进制不依赖 scripts/，但共享状态契约——JS 侧 state-store（sql.js）与 Rust StateStore 读写同构 schema，control-pane（package.json:321）两边都读；与 src/llm 零依赖，LLM 能力经 spawn 外部 agent 进程（manager.rs:2733）。

## 四、数据流

```
ecc2 <cmd> → Cli::parse → Config::load (config/mod.rs:492 分层合并)
  → StateStore::open (store.rs:159): PRAGMA+16 表+旧 schema 迁移
  → match cli.command (main.rs:1359-2757)
      Start/Delegate/Resume → manager.rs agent_program(:2329)→spawn_claude_code(:2733)→写 sessions
      协调族 → 读 sessions+conflict_incidents 重排
      worktree 族 → pending_worktree_queue → worktree/mod.rs git2
      Dashboard|None → tui::app::run → render_* 读 StateStore
  收尾: heartbeats(manager.rs:787)+budget(:1177)
```

## 五、设计决策

1. **巨文件而非巨目录**：main.rs 一个 match 吃掉全部命令分发（main.rs:1359-2757）——单 commit 快照里是单人高速演化的化石层，协作必同文件冲突。
2. **配置分层合并**：default→global→project（config/mod.rs:506-515）保每键有默认、用户只写增量——与 manifests 三级声明（04 篇）同构的"渐进定制"哲学；schema 演进则走 open() 自动迁移（无版本表，测试 store.rs:5132/:5695 复现），比 JS 侧 migrations.js 显式版本表轻但回退无防护。
3. **agent_program 可配置化修复 v1 债**：v1"宣称 codex/custom 实则 bail"，v2 用 harness_runner 配置+四 harness 枚举+回归测试还清（manager.rs:2329-2345/:4544/:4562）。另：同步 ureq 而非 reqwest，省 async 依赖树。

## 六、新人提示

1. 入口顺序读：main.rs:110 命令清单 → main.rs:1359 match arm → 挑简单命令（Status :1829）追到 store.rs——别从 dashboard.rs 开始，15162 行会淹死你。
2. 加命令三步：Commands 加变体（main.rs:110）→ match 加 arm（:1359）→ 写 handler；子命令照 MessageCommands（main.rs:441）抄一棵新树。
3. 数表先分运行时与 #[cfg(test)]：16 张表是 store.rs:171-382；:5139 起是迁移测试复现；`cargo test` 会跑巨量内嵌测试，按模块过滤 `cargo test session::store`。
4. 渲染 bug 认 render_* 前缀（dashboard.rs:636 起）无 draw_*；状态机看 store.rs:5125 附近 "Invalid session state transition" 断言。
5. 两仓行号不可复用（v1 对照数字是姊妹仓独立实测）；引用 v1 勘误前先查 v2 是否已修。
