# everything-claude-code（ECC）新人入门指南

> 图谱口径：1524 节点 / 2126 边 / 16 层 / 15 步 tour，分析基线 commit `1b3ccb85`（2026-11-20），570 个源文件入谱。所有事实带 `file:line` 锚，已逐条对源码核实。

## 1. 一页总览

affaan-m 的 Claude Code 配置与技巧聚合仓，自称 "The performance optimization system for AI agent harnesses. From an Anthropic hackathon winner."（README.md:35），README.md:20 标称 140K+ stars。它不是应用代码仓，而是**可安装的 Claude Code 插件包**（CLAUDE.md:8），同时以 npm 包 `ecc-universal` v1.10.0 分发，bin 暴露 `ecc`/`ecc-install`（package.json，指向 scripts/ecc.js 与 scripts/install-apply.js）。

内容规模（当前真相口径，WORKING-CONTEXT.md:13）："Public catalog truth is `47` agents, `79` commands, and `181` skills"——实测 agents/ 47 个 .md、commands/ 79 个、skills/ 181 个目录且均有 SKILL.md。仓内另有两处过期计数（第 8 节）。

双形态：① v1 主体 = 配置资产（skills/hooks/rules/commands/agents + Node 安装器）；② ecc2/ = Rust 重写的 "ECC 2.0 — Agentic IDE control plane"（ecc2/src/main.rs:15），WORKING-CONTEXT.md:16 明示 "still alpha rather than GA"。跨 harness：README.md:39 列 Claude Code/Codex/Cursor/OpenCode/Gemini 等，安装器有 7 个目标适配器（scripts/lib/install-targets/registry.js:9-17），仓内另有 .agents/.trae/.gemini 等八套适配面。

心智模型一句话：**契约（schemas+manifests）驱动安装管线，把 181 技能分发到 7 类 harness；hooks 门禁 + SQLite 状态 + skill-evolution 治理让技能"会自己变好"；ecc2 是这一切的 Rust 控制平面重写。**

## 2. 架构分层（16 层）

图谱 570 文件切 16 层，呈"门面→契约→运行时→资产→分发"五段纵深：

| 层 | 名称 | 文件 | 要点 |
|---|---|---|---|
| L01 | 根文档与仓库门面 | 34 | README/AGENTS/CLAUDE、三篇长指南、install 入口、lint 配置 |
| L02 | 契约与插件清单 | 24 | schemas/ 十份 Schema、manifests/ 三清单、hooks/hooks.json、.claude-plugin/ |
| L03 | CLI 入口与 CI 校验 | 40 | ecc 分派器、catalog/doctor/status、九个 ci/validate-* 校验器 |
| L04 | hooks 事件门禁 | 33 | scripts/hooks/ 33 个全生命周期钩子 |
| L05 | lib 核心库 | 27 | state-store（SQLite）、session 管理、hook-flags、utils |
| L06 | 安装管线与目标适配 | 17 | install-executor/lifecycle/state + install-targets 七适配器 |
| L07 | 技能进化与治理 | 10 | skill-evolution（tracker/health/versioning/dashboard/provenance）+ skill-improvement |
| L08 | ecc2 Rust v2 | 18 | clap 控制面、3249 行 manager、4359 行 TUI、worktree/observability |
| L09 | 元技能：治理与记忆 | 61 | skill-comply/ck/continuous-learning 等自我指涉技能 |
| L10 | 媒体创作技能 | 55 | remotion 28 规则、videodb、manim、fal.ai |
| L11 | Agent 工程技能 | 48 | harness 构建、自治循环、评测、人格锻造 |
| L12 | 语言框架与工程模式 | 68 | 多语言多框架模式与 TDD |
| L13 | 安全与合规技能 | 12 | security-review、HIPAA/医疗 PHI |
| L14 | 业务运营垂直技能 | 41 | 线索情报、关务物流、办公协同 |
| L15 | Claude Code 定制面 | 13 | .claude/ slash 命令、identity.json |
| L16 | 多 harness 适配面 | 69 | .agents（OpenCode 平装）、.trae、.gemini |

读法：L01-L02 讲"为什么与是什么"，L03-L07 是 Node 运行时，L08 是未来形态，L09-L14 是内容资产主体（约 285 文件占一半），L15-L16 是分发终点。枢纽佐证：scripts/lib/utils.js fanIn 18/fanOut 44（全仓复用最多的工具库）、hooks/hooks.json fanIn 12（门禁总注册表）、ecc2/src/session/store.rs fanOut 71（Rust 状态核心）。

## 3. 核心链路

### 3.1 安装管线

```
install.sh (:39 exec node install-apply.js；:3 自称 Legacy shell entrypoint)
 └→ scripts/install-apply.js 解析 --target/--profile/--modules/--with/--without（帮助文本 :24-49）
     └→ lib/install-manifests.js resolveInstallPlan
         └→ lib/install-targets/registry.js getInstallTargetAdapter → 七适配器
             claude-home(默认) / cursor-project / antigravity-project / codex-home
             / gemini-project / opencode-home / codebuddy-project
         └→ registry.js:52 planInstallTargetScaffold → adapter.planOperations 产文件操作序列
 └→ lib/install-executor.js 执行；lib/install-state.js 落 install-state（供 doctor/repair/uninstall 反查）
```

install.sh 只做 symlink 根解析 + 依赖自装（:20-23）+ MSYS2 路径转换（:27-31）。选择粒度三档：profile（5 档）→ modules（20 个）→ component（53 个 --with/--without 微调）。状态落 SQLite：scripts/lib/state-store/index.js:11 路径 `.claude/ecc/state.db`，驱动 sql.js（:9），wrapSqlJsDatabase 包装出 better-sqlite3 兼容 API（:26-29 注释记录 export() 隐式终止事务的坑）。

### 3.2 hooks 事件门禁

hooks/hooks.json 是唯一注册总表（:2 $schema 指向 claude-code-settings），实测 **31 条目**：PreToolUse 11 / PostToolUse 10 / Stop 6 / PreCompact·SessionStart·PostToolUseFailure·SessionEnd 各 1；30 条指向本地脚本、1 条 `npx block-no-verify@1.1.2`（:10，拦 --no-verify 绕过 git 钩子）。多数经 run-with-flags.js 包装（scripts/hooks/run-with-flags.js:5-7 用法：hookId+脚本+profilesCsv），由 lib/hook-flags.js isHookEnabled 做 profile 门控——hooks 按安装档位开关的实现。SessionStart 有 bootstrap 壳：session-start-bootstrap.js:6-17 注释记录 inline `node -e` 中 `!` 触发 bash history expansion 的事故，改为独立文件 + CLAUDE_PLUGIN_ROOT 多路径回退（:32-37 同认 `ecc` 与 legacy slug）。

### 3.3 技能生命周期

1. **执行追踪**：skill-evolution/tracker.js:23 append 到 `~/.claude/state/skill-runs.jsonl`，outcome 枚举 success/failure/partial（:7）。
2. **版本修订**：versioning.js:8-9 维护技能旁 `.versions/` 与 `.evolution/` 目录。
3. **健康度看板**：health.js 聚合成功率；dashboard.js:11 四面板 success-rate/failures/amendments/versions（sparkline+横条图）。
4. **CLI 出口**：scripts/skills-health.js（--dashboard/--panel/--json）。
5. **合规度量**（独立环）：skills/skill-comply 自动生成 spec 与三档严格度场景（SKILL.md:7 "supportive → neutral → competing"），跑 `claude -p` 抓 stream-json 轨迹、LLM 而非 regex 分类（:11）；scripts/parser.py:1 "Parse observation traces (JSONL) and compliance specs (YAML)"。

## 4. 关键子系统

### 4.1 ecc2（Rust v2，alpha）

栈：ecc2/Cargo.toml:2 包名 `ecc-tui` v0.1.0；ratatui 0.30 + crossterm 0.28（:12-13）、tokio、rusqlite bundled（:18）、git2 0.20（:21）、clap 4。控制面：main.rs:15 `#[command(name = "ecc", ... about = "ECC 2.0 — Agentic IDE control plane")]`，Commands 枚举（:43）含 Dashboard（:46）、Delegate（:61-62）、DrainInbox（:88），无参数默认进 Dashboard（:329）。体量：tui/dashboard.rs 4359 行（四窗格 TUI）、session/manager.rs 3249 行（会话生命周期策略链）、main.rs 2749、session/store.rs 1416、session/daemon.rs 1285、worktree/mod.rs 843；全仓 .rs 合计 15,513 行。导读用 research/ecc2-codebase-analysis.md（数字已过期，见第 8 节）。

### 4.2 scripts 工具链（v1 控制面）

- **ecc 分派器**：scripts/ecc.js（216 行）COMMANDS 表路由 install/plan/catalog/doctor/repair/status/sessions/uninstall 等（:8-50）。
- **诊断三件套**：catalog.js（组件浏览，family 别名表 :8-25）/ doctor.js（漂移诊断）/ repair.js（按 install-state 修复）。
- **编排线**：orchestrate-worktrees.js + orchestration-status.js + orchestrate-codex-worker.sh（package.json scripts 三入口），支撑多工作树多 agent 并行。
- **CI 校验**：scripts/ci/ 九件（validate-agents/commands/hooks/install-manifests/rules/skills + check-unicode-safety + validate-no-personal-paths + catalog.js）；package.json test 先 unicode 安全再串校验，coverage 用 c8 钉 80% 行覆盖。
- **hooks 运行时**：33 脚本覆盖格式化、类型检查、提交质量闸、成本追踪；治理审计 governance-capture.js:5-13 写 governance_events 表（五类事件 secret_detected/policy_violation/security_finding/approval_requested/hook_input_truncated），:17 需 ECC_GOVERNANCE_CAPTURE=1 开启。

## 5. 技能生态（181 技能）

**正典位置**：AGENTS.md:121-123 明文 skills/ 是 canonical workflow surface、新贡献先进 skills/、commands/ 仅作 legacy slash 兼容壳。实测 181 目录、181 个 SKILL.md。

**两种形态**：① 纯文档型（多数）：SKILL.md 讲 When to Use / How It Works / Examples；② 文档+脚本型：如 ck（Context Keeper，origin: community、author sreedhargs89，skills/ck/SKILL.md:7-10），实现在 skills/ck/commands/*.mjs——shared.mjs 是 fanIn 7 枢纽（readProjects/writeProjects/resolveContext/today 被各命令复用）；skill-comply 带 scripts/parser.py + tests/。最大样本 remotion-video-creation：SKILL.md + 28 条 rules/*.md + assets/*.tsx 示例，展示"技能=文档+规则库"的扩展形态。

**镜像树**：.agents/skills/ 是 OpenCode 平装镜像（34 目录），**实测 10 个 SKILL.md 与正典 md5 漂移**（claude-api/dmux-workflows/eval-harness/exa-search/fal-ai-media/frontend-slides/mcp-server-patterns/strategic-compact/tdd-workflow/video-editing），另有 2 个正典文件镜像缺失（security-review/cloud-infrastructure-security.md、strategic-compact/suggest-compact.sh）。镜像不是字节拷贝而是第二真相源——改技能须双写，这正是漂移来源。

**导出面**：agent.yaml（gitagent 清单，spec_version 0.1.0）skills 收 134 项（自述 "manifest coverage expands"，:5）；.claude-plugin/plugin.json:3-5 则 `"skills": ["./skills/"]` 整目录挂载。

## 6. 数据与契约

| 契约 | 位置 | 内容 |
|---|---|---|
| 组件清单 | manifests/install-components.json | 53 组件（baseline:rules、lang:typescript、framework:react 等） |
| 模块清单 | manifests/install-modules.json | 20 模块（rules-core/agents-core/hooks-runtime/security/orchestration 等） |
| 档位清单 | manifests/install-profiles.json | 5 profile：core（6 模块）/developer（默认 9）/security/research/full |
| Schema | schemas/ | 10 份：ecc-install-config/hooks/install-components/install-modules/install-profiles/install-state/package-manager/plugin/provenance/state-store |
| hooks 注册表 | hooks/hooks.json | 31 条目 / 7 类事件 / 30 本地脚本 + 1 npx |
| MCP | .mcp.json | 6 服务器：github@2025.4.8 / context7@2.1.4 / exa(http) / memory@2026.1.26 / playwright@0.0.69 / sequential-thinking@2025.12.18，npx 固定版本 |
| 状态实体 | scripts/lib/state-store/schema.js:8-15 | 六实体 session/skillRun/skillVersion/decision/installState/governanceEvent，Ajv 校验 |
| 插件清单 | .claude-plugin/plugin.json | name ecc / v1.10.0 / homepage ecc.tools，agents 数组 38 项 |
| gitagent 导出 | agent.yaml | 134 skills + commands，model preferred claude-opus-4-6（:7） |

设计哲学：**配置即数据**——改安装行为先改契约，`npm run catalog:sync`（scripts/ci/catalog.js --write）对账，CI 校验器守一致性。

## 7. 新人路线（15 步 tour 三档）

**30 分钟档（tour 1-4：心智模型）**
① README.md 前 50 行 + CLAUDE.md 全文；② WORKING-CONTEXT.md:9-16 Current Truth（47/181/79、ecc slug、2.0 alpha）；③ the-shortform-guide.md（skills 正典/commands legacy）+ RULES.md（Must/Must Never 红线）+ SOUL.md；④ manifests/install-profiles.json 五档 + hooks/hooks.json 头 50 行。

**2 小时档（tour 5-11：安装与治理链）**
⑤ scripts/ecc.js COMMANDS + install-apply.js 帮助文本，`npx ecc catalog`；⑥ scripts/ci/ 九校验器 + package.json test；⑦ 精读三 hook：session-start-bootstrap.js（bootstrap 壳的历史坑）、pre-bash-commit-quality.js、governance-capture.js；⑧ state-store/index.js（sql.js 包装）+ utils.js；⑨ registry.js → claude-home.js 看 planOperations；⑩ skill-evolution/tracker.js + dashboard.js，跑 skills-health.js --dashboard；⑪ ecc2/：Cargo.toml + main.rs + research 报告。

**半天档（tour 12-15：资产与分发终点）**
⑫ skills/remotion-video-creation/（最大技能）；⑬ skill-comply/SKILL.md + parser.py（元技能）；⑭ ck/commands/shared.mjs + tdd-workflow/SKILL.md；⑮ 分发终点：.agents/skills/ 镜像、.claude/commands/ 三 slash 模板（add-language-rules/database-migration/feature-development）、.trae/install.sh、.gemini/GEMINI.md——闭环"契约→管线→各 harness 落地"。

## 8. 坑与勘误（分析期钉版）

1. **计数三口径打架**：plugin.json:5 写 "38 agents, 156 skills, 72 legacy command shims"；.gemini/GEMINI.md:9 写 "36 specialized agents, 142 skills, and 68 commands"；WORKING-CONTEXT.md:13 与 AGENTS.md:3 均为 47/181/79。实测磁盘 181/47/79，**WORKING-CONTEXT 是唯一活口径**。
2. **hooks 数量漂移**：图谱 tour 称 "27 个钩子"，实测 hooks.json 31 条目（30 本地 + 1 npx）。
3. **ecc-tools.json 是外部服务产物**：generatedBy "ecc-tools"（.claude/ecc-tools.json:4）、generatedAt 2026-03-20，对应 README.md:10 的 GitHub App（marketplace/ecc-tools）；仓内无脚本生成它，是 App 落盘的安装指纹，勿当代码资产维护。
4. **charts.md 坏链**：skills/remotion-video-creation/rules/charts.md:20 链接 `assets/charts/bar-chart.tsx`，实际文件是 rules/assets/charts-bar-chart.tsx（命名展平），链接不可解析。
5. **suggest-compact 命名漂移**：SKILL.md:33/49/53 三处写 `suggest-compact.js` 且配 node 命令，磁盘真身是 bash 脚本 suggest-compact.sh（:1 `#!/bin/bash`）；.agents 镜像里该脚本整个缺失——照抄配置会 file not found。
6. **宣称三步流 vs 零提取**：skills/continuous-learning/SKILL.md:26-31 宣称 Stop 钩子做 Session Evaluation→Pattern Detection→Skill Extraction；scripts/hooks/evaluate-session.js 实测只数 user 消息（:85 正则计数）、达阈值后仅 log 两行提示（:95-98）——提取靠模型看到日志自觉执行，脚本零提取逻辑。
7. **ratatui 与研究报告过期**：research/ecc2-codebase-analysis.md:10/113 记 ratatui 0.29，Cargo.toml:12 已是 0.30；报告 :5 "Total Lines: 4,417 across 15 .rs files" vs 当前实测 15,513 行——报告是早期快照，引用前先对 Cargo.toml。
8. **CJS 盲区**：scripts/ 全 CommonJS（registry.js:63 module.exports、utils.js:6-10 require 风格），tree-sitter 对 CJS 命名导出提取有限——**读 scripts 代码直接读源文件，勿依赖图谱函数级节点**（file 级节点与 imports 边可靠）。
9. **镜像树治理债**：.agents/skills 10 个 SKILL.md 漂移 + 2 文件缺失（第 5 节），修技能记得双写，否则 OpenCode 用户拿旧版。

---

*生成于 2026-11-20，understand 流水线 ONBOARDING 写手；锚点均按 commit 1b3ccb85 源码核实。*
