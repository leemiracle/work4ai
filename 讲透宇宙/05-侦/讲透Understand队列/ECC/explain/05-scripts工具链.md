# 05 · scripts 工具链——归一化、审计与状态推导的 CLI 族

## 一、角色定位

scripts/ 是 ECC 的 JS 工具面（顶层 38 个 CLI+lib/ 公共库），干三件事：**归一化**（各家 harness 的 MCP/会话配置翻成 ecc 自有规范形）、**审计**（对仓与运行面体检评分）、**状态推导**（从 git/文件事实确定性算结论而非存储结论）。总入口 `ecc`（scripts/ecc.js，package.json:320）分发 18 个子命令（ecc.js:10-80 COMMANDS 表：install/plan/catalog/consult/control-pane/list-installed/doctor/repair/auto-update/status/platform-audit/security-ioc-scan/sessions/work-items/session-inspect/loop-status/uninstall）。

## 二、内部结构

### 2.1 mcp-inventory：三 reader+canonical 归一

`scripts/lib/mcp-inventory/readers/` 三家各读各的：claude-code.js（73 行，:52 readClaudeCodeMcp 合并 user 级与 project 级两 scope，:27 readMcpServersBlock+:10 mapClaudeServer）、codex.js（82）、opencode.js（73）。canonical-mcp.js（284 行）归一三家记录：:3 `MCP_SCHEMA_VERSION='ecc.mcp.v1'`、:148 `buildSignature({transport,command,args,url})` 跨 harness 去重键、:157 注释 "Normalize a single raw server entry (from any reader) to ecc.mcp.v1 shape"、:187 打 signature。产出可跨 harness 对账的 MCP 目录（含密钥脱敏），供 32 服务器清单与审计消费。

### 2.2 审计三件+就绪度两件

- **harness-audit.js**（1082 行）：12 类能力 rubric（:7-20 CATEGORIES：Tool Coverage/Context Efficiency/Quality Gates/Memory Persistence/Eval Coverage/Security Guardrails/Cost Efficiency/GitHub/Vercel/Netlify/Cloudflare/Fly），RUBRIC_VERSION '2026-05-19'（:22）；内置五部署商探测 PROVIDERS（:24 起按 vercel.json/.vercel 等探测）。
- **platform-audit.js**（751 行）：`ecc.platform-audit.v1`（:13），审 GitHub 队列/discussions/roadmap/release/security 证据，依赖 lib/github-discussions.js。
- **discussion-audit.js**（350 行）：`ecc.discussion-audit.v1`（:13），DEFAULT_DISCUSSION_FIRST 讨论优先的运营审计。
- **就绪度两件**：observability-readiness.js（462）+ operator-readiness-dashboard.js（1191，:8 `ecc.operator-readiness-dashboard.v1`，:9 阈值 maxOpenPrs/maxOpenIssues=20），后者组合 platform-audit 的 buildReport（:7）；package.json:335 `operator:dashboard` 直启。

### 2.3 worktree 八态机（状态推导哲学的最纯样本）

`scripts/lib/worktree-lifecycle/lifecycle.js`（192 行）：:16-25 `STATES` 冻结八态 MAIN/DETACHED/DIRTY/CONFLICT/MERGE_READY/MERGED/STALE/IDLE；:7-15 注释逐态给 git 事实定义（dirty="never auto-GC"、merged="ahead==0 safe to clean"、stale="salvage candidate, never a blind delete"）；:27 `classifyWorktree(facts)` 决策序：isMain→MAIN（:28）、无分支→DETACHED（:32）、dirty→DIRTY（:36）、ahead==0→MERGED（:44）、conflict→CONFLICT（:48）、按时限二分 `nowMs-lastCommitMs>staleThresholdMs` 则 STALE 否则 MERGE_READY（:55-57），兜底 IDLE；:5 `DEFAULT_STALE_MS` 7 天。**状态不存储每次重算**——同哲学在 ecc2 Rust 侧会话状态机与 install lifecycle 九态回响。

### 2.4 session-adapters：四后端+canonical+registry

任务书称"三件套"，实测 `scripts/lib/session-adapters/` 是**四后端适配器**+规范层：claude-history.js（160）/dmux-tmux.js（90）/codex-worktree.js（355）/opencode.js（319），registry.js:35-42 `createDefaultAdapters` 组装；canonical-session.js（644）定义 `ecc.session.v1`+`ecc.session.recording.v1` 双版本（:7-8）与录制目录 `os.tmpdir()/ecc-session-recordings`（:9）。ecc.js 的 sessions/session-inspect/loop-status 三子命令是消费面。

### 2.5 公共底座 utils.js 与 package-manager

scripts/lib/utils.js（641 行）是全图入度第一的公共库（fanIn 21）；package-manager.js 的 `getPackageManager`（:164）走**六级检测链**（:151-157 注释钉版）：env CLAUDE_PACKAGE_MANAGER → 项目 .claude/package-manager.json → package.json packageManager 字段 → lockfile（DETECTION_PRIORITY pnpm>bun>yarn>npm，:56-57）→ 全局 ~/.claude/package-manager.json → 默认 npm 零子进程。热路径用 :92 detectFromLockFile/:107 detectFromPackageJson。

## 三、外部连接

- package.json 挂载：:333 harness:audit、:335 operator:dashboard、:340 platform:audit；bin 三件（:319-323）。
- lib/github-discussions.js 被 platform/discussion/operator-readiness 三脚本共用——审计族共享数据面。
- mcp-inventory 与 mcp-configs/mcp-servers.json（32 服务器）对账；session-adapters 与 SQLite state-store（ecc.js status/sessions）互通。
- worktree-lifecycle 与 ecc2 Rust 侧 worktree/mod.rs 语义对应（JS 分类机 vs Rust 队列）。

## 四、数据流

```
MCP 面: readers(claude-code|codex|opencode) → raw records
        → canonical-mcp normalize(:157) → ecc.mcp.v1 + buildSignature(:148) 去重/脱敏 → MCP 目录
审计面: harness-audit(12 rubric+5 provider 探测)
        platform-audit ─┬→ github-discussions lib
        discussion-audit┘
        → operator-readiness-dashboard 组合 platform 报告 + 阈值 → 面板
会话面: claude-history|dmux-tmux|codex-worktree|opencode (registry 组装)
        → canonical-session (ecc.session.v1) → sessions/session-inspect/loop-status CLI
worktree: git facts → classifyWorktree(lifecycle.js:27) → 八态 (无存储, 每次重算)
包管理: getPackageManager 六级链(utils 消费方遍布 scripts)
```

## 五、设计决策

1. **canonical 层而非统一配置**：不改写各家原生配置，只在读取侧归一成 ecc.*.v1（mcp :3/session :7-8/platform-audit :13 各有 SCHEMA_VERSION）——版本化规范形让跨 harness 对账可演化。
2. **signature 去重键**（canonical-mcp.js:148）：transport+command+args+url 组合签名，同一服务器在三家写法撞出同一键。
3. **状态推导不存储**（lifecycle.js:7 "derived deterministically from git facts"）：杜绝"存的状态与事实漂移"；代价是每次分类跑 git，CLI 场景可接受。
4. **审计 rubric 版本化**（harness-audit.js:22）：评分口径可追溯。
5. **package-manager 六级链+热路径分离**（package-manager.js:151/:92/:107）：全链含配置回退，detectFromLockFile 单函数给高频调用。
6. **共享 lib 而非复制**：github-discussions 一份三审计消费；utils.js fanIn 21 是"读它等于读了半个 scripts/"的根据。

## 六、新人提示

1. 加新 harness 的 MCP 支持：readers/ 加一文件（照 opencode.js 抄）→canonical-mcp 不用动（只认 reader 输出结构）。
2. session-adapters 是四件不是三件（registry.js:35-42 实测），加第五家照 createDefaultAdapters 注册。
3. worktree 八态的语义细节在 :7-15 注释里（如 dirty 永不自动 GC、stale 是打捞候选不是盲删目标）——改分类逻辑先读注释，那是行为契约。
4. 审计跑法：`npm run harness:audit`/`platform:audit`/`operator:dashboard`；operator-readiness 组合了 platform 报告，单独跑它就能看到大部分。
5. ecc.js 只是分发器（spawnSync 子脚本，ecc.js:1-5 require 极少）——找子命令实现直接看 COMMANDS 表里 script 字段指向的文件。
6. classifyWorktree 的 stale 阈值可传参覆盖（:27 options.staleThresholdMs），默认 7 天（:5）；测试时把 nowMs/staleThresholdMs 都注入，别真等一周。
