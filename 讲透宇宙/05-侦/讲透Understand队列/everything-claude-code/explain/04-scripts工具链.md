# 04 · scripts 工具链：ecc 派发器、诊断三件套与 CI 校验防线

> 锚点基线 commit `1b3ccb85`。scripts/ 是 v1 控制面：CLI 派发器带十个子命令、tmux 多 agent 编排线、九个 CI 校验器。npm 包 `ecc-universal` v1.10.0 的两个 bin（`ecc`/`ecc-install`）都指向这里（package.json bin）。

## 一、角色定位

scripts 工具链是 v1 的**神经系统**：用户入口（ecc CLI）、资产浏览（catalog）、健康诊断（doctor/repair）、状态查询（status/sessions）、多 agent 编排（orchestrate 三件套）、守门员（scripts/ci/ 九校验器，`npm test` 主体）。工程判断：**配置资产仓比应用代码更需要工具链**——181 技能/53 组件/20 模块的清单一旦失配，安装管线会静默错装。

## 二、内部结构

### 2.1 ecc.js：216 行的 spawnSync 派发器

scripts/ecc.js 不是函数路由而是**进程路由**：COMMANDS 表（ecc.js:7-52）映射十个子命令到子脚本，`runCommand`（:148-186）用 `spawnSync(process.execPath, [脚本, ...args])` 起子进程，透传 stdout/stderr 与退出码（maxBuffer 10MB，:161）。子命令：install/plan/catalog/list-installed/doctor/repair/status/sessions/session-inspect/uninstall。

`resolveCommand`（:103-146）的智能路由很克制：无参数→help；首参 `-` 开头或 legacy 语言名（:5/:131）→ 隐式路由 install——`npx ecc typescript` 用法的兼容层；其余未知命令报错。

### 2.2 catalog.js：清单浏览器

186 行三视图：profiles/components/show。核心是 FAMILY_ALIASES 复数/缩写别名表（catalog.js:9-23：baselines→baseline 等 13 项），`normalizeFamily`（:43-50）先查别名再放行。数据来自 lib/install-manifests.js 的三个 list 函数（:3-7），组件的 targets 是**动态推导**——取其 modules 的 targets 交集（install-manifests.js:136-144），不是手写冗余。`show` 下钻到模块级显示 default/cost/stability（:123-132）。

### 2.3 doctor.js + repair.js：漂移诊断与修复对

doctor.js（111 行）薄壳：`buildDoctorReport`（lib/install-lifecycle.js:898-944）发现当前上下文的 install-state 文件 → analyzeRecord 逐条比对 → 汇总四计数。**退出码语义**：有任何 error 或 warning 就 exit 1（doctor.js:96/:104）——可直接挂 CI。repair.js（98 行）调 `repairInstalledStates` 重建漂移文件，`--dry-run` 先看计划（repair.js:9-13）。修复双模式（install-lifecycle.js:946-960）：legacy 或"应从记录操作修复"走 recorded 路线，否则按 manifest 重算。

### 2.4 status.js 与会话线

status.js（177 行）查 SQLite 状态库：active sessions、最近 skill runs、install health、pending governance events（status.js:6-10）。sessions-cli.js（178 行）列/查会话；session-inspect.js（150 行）从 dmux 或 Claude 历史产出**规范会话快照**，目标语法 `claude:latest`/`claude:<id|alias>`（session-inspect.js:22-23）。

### 2.5 编排线：tmux + worktree + Markdown 协调文件

三件套（package.json scripts 三个入口 orchestrate:status/orchestrate:worker/orchestrate:tmux）：

- **orchestrate-worktrees.js**（108 行）：输入 plan.json，占位符模板 `{worker_name}/{worker_slug}/{worktree_path}/{branch_name}/{task_file}/{handoff_file}/{status_file}`（:11-15）；默认干跑，`--execute` 真执行，`--write-only` 只物化文件（:19-26）。逻辑在 lib/tmux-worktree-orchestrator.js（:6-10）。
- **lib/orchestration-session.js**（299 行）：编排状态**快照收集器**，三层手写 Markdown 解析：`parseWorkerStatus`（:58-90）正则匹配 `- State: xxx` 字段；`parseSection`（:20-44）按 `## Heading` 或 `**Heading**` 切节；`parseWorkerTask`/`parseWorkerHandoff`（:92-105）取五节内容。协调目录约定：每 worker 一目录，必含 status.md/task.md/handoff.md 三件（:115-129）。`listTmuxPanes`（:157-216）spawnSync tmux 查窗格；`buildSessionSnapshot`（:226-245）把 pane title 对上 worker slug 完成关联。
- **orchestration-status.js**（62 行）与 orchestrate-codex-worker.sh：只读状态渲染与 worker 侧脚本。

### 2.6 scripts/ci/：九件校验器

`npm test` 串行链（package.json test）：check-unicode-safety → validate-agents → validate-commands → validate-rules → validate-skills → validate-hooks → validate-install-manifests → validate-no-personal-paths → catalog:check → tests/run-all.js。**validate-install-manifests.js** 五重检查：①三清单过 Ajv schema（:77-82）；②模块依赖存在+禁自依赖（:99-108）；③模块 paths 必须真实存在且**不得被两模块重复认领**（:110-130 claimedPaths——"一个目录只属一个模块"的物理约束）；④五个必需 profile 硬编码清单（:135）存在且不引未知/重复模块（:137-162），**full 必须覆盖全部模块**（:164-172）；⑤组件 id 前缀与 family 匹配（:19-24/:182-188）+引用合法（:190-202）。check-unicode-safety.js（246 行）排头位——先防不可见 Unicode 注入；catalog.js CI 版（648 行）带 `--write` 再生成（catalog:sync）。coverage 用 c8 钉 80% 四维（package.json coverage）。

## 三、外部连接

ecc.js 派发的十个子脚本独立成进程，共享 scripts/lib/ 库群。编排线横向依赖系统 tmux 与 git worktree。CI 校验器被 GitHub Actions 与本地 npm test 双入口消费。与 ecc2（第 3 篇）是**替代而非调用**关系：ecc2 用 Rust 重写了 sessions/orchestration 职责，但 tmux 线仍有独有价值（ecc2 只管自己的 worktree，tmux 线可编排任意命令）。

## 四、数据流

```
npx ecc <cmd>
  → ecc.js resolveCommand（语言/flag 隐式路由 install）
  → spawnSync 子脚本（ecc.js:154-163）
      ├─ install → install-apply.js（第 1 篇管线）
      ├─ catalog → lib/install-manifests → manifests/*.json（只读）
      ├─ doctor → buildDoctorReport → ecc-install-state.json → issues
      ├─ repair → repairInstalledStates（--dry-run 出计划）
      ├─ status/sessions → lib/state-store → ~/.claude/ecc/state.db
      └─ session-inspect → dmux/Claude 历史 → 规范快照 JSON
编排（独立于 ecc）：plan.json → orchestrate-worktrees --execute
  → tmux session + N worktree + N worker 目录（status/task/handoff.md）
  → orchestration-session.collectSessionSnapshot → orchestration-status 渲染
CI：npm test → 9 校验器串行 → tests/run-all.js
```

## 五、设计决策

1. **spawnSync 子进程派发而非函数路由**：每子命令独立进程，崩溃互不传染、退出码语义直接；代价是每次多一个 Node 启动（~50ms 级）。
2. **doctor/repair 依赖 install-state 而非重扫磁盘**：真相源是安装时落盘的 operations 记录，比对"记录 vs 现状"能发现手工删除/篡改——"managed files" 语义的实现。
3. **Markdown 作为多 agent 协调协议**：status/task/handoff 三件套做 worker 通信，agent 可读、人类可审计、git 可 diff。代价是 299 行里近一半在写 Markdown 解析器。
4. **CI 五重清单校验先于功能测试**：路径独占与 full 全覆盖是数据完整性不变量，坏了会让安装管线静默错装——排在 tests/run-all.js 之前短路失败。
5. **双 catalog**：scripts/catalog.js（人用）与 scripts/ci/catalog.js（CI 用，能 --write）共享数据源但职责分离——浏览工具不该有写权限。

## 六、新人提示

- 上手顺序：`npx ecc catalog profiles` → `npx ecc catalog components --family language` → `npx ecc plan --profile core --dry-run` → `npx ecc install` → `npx ecc doctor`。
- 改 manifests/ 后本地跑 `npm run catalog:sync && npm test`，五重校验拦路径冲突、断依赖、full 缺模块。
- 编排线跑前确认 tmux 在 PATH：listTmuxPanes 对 ENOENT 返回空数组（orchestration-session.js:176-180），**静默降级**成 sessionActive: false，别误判会话死了。
- doctor 的 exit 1 包含 warning 级（doctor.js:96），CI 只想拦 error 需用 --json 解析。
- session-inspect 的 `claude:` 前缀读 Claude Code 历史，`dmux:` 读 dmux 工具——快照 schema 统一。
