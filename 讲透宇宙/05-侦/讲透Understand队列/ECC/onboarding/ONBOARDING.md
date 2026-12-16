# ECC Onboarding（affaan-m/ECC v2.0.0 · harness 原生 operator 系统）

> 图谱：仓内 `.understand-anything/knowledge-graph.json`（1836 节点/2770 边/16 层/16 步 tour，validator 0 issues）
> 姊妹仓：`讲透Understand队列/everything-claude-code/`（v1 时代快照 @1b3ccb85，1524n/2126e）——179 个同名技能知识在那边，本文只交叉引用不重复叙事。

## 一、一页总览

ECC 自我定位是 "**The harness-native operator system for agentic work**"（README.md:37），即一套可装进 Claude Code 及相邻 agent harness 的"操作员系统"：agents+skills+hooks+rules+安装器+状态库的配置聚合仓，v2.0.0（VERSION 文件内容 2.0.0；package.json:3）。npm 包名 `ecc-universal`（package.json:2），单 commit 快照 8ad4151（2026-06-09，git log 仅此一条）。

**改名史（钉版证据三处）**：本仓 GitHub remote 是 `affaan-m/ECC`（`git remote -v`），但 ①pyproject.toml:37-38 的 Homepage/Repository 仍指向旧仓名 `https://github.com/affaan-m/everything-claude-code`；②hooks.json:10 的插件根探测路径表同时枚举 `['ecc']` 与 `['everything-claude-code']` 两代插件缓存目录（安装兼容层）；③package.json:325 postinstall 文案已用新家 `affaan-m/ECC`。结论：ECC 就是 everything-claude-code 改名+重写 v2 后的新家，姊妹仓是改名前的 v1 快照（306217★ 时代口径）。

**与姊妹仓的图谱差异化**：本仓扫描时把 178 个与 v1 同名的技能目录裁掉（`.understandignore:30` 注释写 179，实测 ignore 清单 178 条、skills/ 全量 261 目录、261−178=83 保留——注释计数差 1，采信实测），同名技能的深度知识去看姊妹仓图谱；ECC 侧保留的是 v2 独有资产——83 个新技能（L15 层）、`src/llm` Python LLM 抽象子项目（pyproject.toml:48 `packages=["src/llm"]`）、`ecc2/` Rust 控制面重写、以及 7 档 profile 的声明式安装器（v1 时代安装=手工拷贝配置文件，无这套 manifests 机器）。

规模速览：skills/ 261 目录（图谱收 83）；.agents/skills/ 33 个工作流技能；scripts/ 顶层 38 个 CLI+hooks 48 个实现；hooks.json 354 行调度 28 条命令 27 个脚本；ecc2 Rust 最大单文件 dashboard.rs 15162 行。

## 二、架构分层（16 层）

| 层 | 名 | 文件数 | 要点 |
|---|---|---|---|
| L01 | 仓库门面与根配置 | 33 | README 1801 行门面（README.md），AGENTS.md:9-13 五原则（Agent-First/TDD/Security-First/Immutability/Plan Before Execute），多 lint 工程配置 |
| L02 | 插件清单与编辑器适配 | 13 | `.claude-plugin/plugin.json:4` 声明 "64 agents, 261 skills, 84 legacy command shims"；Cursor/Zed/Qwen 脚手架 |
| L03 | 安装清单与Schema契约 | 15 | manifests 三层清单 + schemas/ 10 个 JSON Schema + mcp-servers.json 32 服务器 |
| L04 | 安装器引擎与目标适配 | 23 | install-executor 计划生成 + 11 个编辑器目标适配器 + install.sh/install.ps1 双入口 |
| L05 | 脚本公共工具库 | 22 | utils.js（全图入度第一 fanIn:21）、package-manager 六级检测链、resolve-ecc-root 五级回退 |
| L06 | 状态库与会话编排 | 31 | sql.js SQLite 七实体（migrations.js:10-111）、技能演化追踪、四后端会话适配器 |
| L07 | Python LLM 抽象层 | 19 | src/llm 独立包：四 Provider 后端+ReAct 工具循环+llm-select CLI |
| L08 | ecc2 Rust 控制面核心 | 15 | clap 命令树（main.rs:110）、rusqlite StateStore、daemon、worktree 集成 |
| L09 | hooks 契约与实现 | 52 | hooks.json 总表 + scripts/hooks/ 48 个实现：质量门/格式化/成本遥测 |
| L10 | CLI 入口与运维工具 | 38 | ecc.js 主分发器、doctor/repair、claw REPL、审计三件+就绪度两件 |
| L11 | CI 校验与生态集成 | 30 | scripts/ci 13 个校验器（package.json:348 test 链全量串联）+ aura 适配器 |
| L12 | 操作员界面层 | 11 | ratatui TUI + control-pane HTTP + tkinter 三套界面同源 SQLite |
| L13 | 本地命令与受管配置 | 26 | .claude/ 受管配置（identity/instincts/team）+ legacy-command-shims 迁移垫片 |
| L14 | .agents 工作流技能 | 68 | 33 技能×(SKILL.md+openai.yaml) 双 harness 镜像 |
| L15 | 精选技能库 | 126 | 83 独有技能：angular-developer 35 篇参考的框架深耕族+80 张领域单卡 |
| L16 | 流水线扫描配置 | 14 | understand-anything 自动生成产物，与项目本体无关 |

层序逻辑：门面（L01-02）→ 声明契约（L03）→ 安装机器（L04-05）→ 运行时状态（L06-08）→ 事件面（L09）→ 人机面（L10-13）→ 知识面（L14-15）。

## 三、核心链路

### 3.1 install 安装管线（v2 的立身之本，姊妹仓没有）

四通道入口最终归一到同一个 Node 安装器：`install.sh:15` 解析真实仓根，`install.sh:26-30` 把脚本路径经 cygpath 转换、`install.sh:32` `exec node scripts/install-apply.js`——shell 只是薄包装，全部逻辑在 JS。`package.json:319-323` 定义三个 bin：`ecc`→scripts/ecc.js、`ecc-control-pane`→scripts/control-pane.js、`ecc-install`→scripts/install-apply.js。

声明面三层：`manifests/install-profiles.json` 7 档（minimal/opencode/core/developer/security/research/full）→ `install-modules.json` 32 模块 → `install-components.json` 76 组件；`install-manifests.js:151` 的 addSyntheticSkillComponents 还把每个技能目录合成一个 `skill-<id>` 模块（install-manifests.js:161），计划解析做依赖 DFS 闭包。执行面 `install-targets/` 11 个适配器（antigravity/claude-home/claude-project/codebuddy/codex-home/cursor/gemini/joycode/opencode-home/qwen-home/zed）把模块翻译成各编辑器目录的脚手架操作；`install-lifecycle.js` 负责 inspect 健康度（ok/missing/drifted/modified）与修复/卸载。

防叠装是设计红线：README.md:226 "Do not stack install methods"，README.md:301 详述 `/plugin install` 后再跑 full 安装器会造成 skills 重复+运行时重复执行。README.md:973 钉版 Claude Code v2.1+ 自动加载插件 `hooks/hooks.json`，勿再拷进 settings.json。

### 3.2 src/llm Python LLM 抽象层（四目录+core）

- **core**：`interface.py:11` `LLMProvider(ABC)` 抽象 generate/list_models/validate_config；`types.py:25` 起 Message/ToolDefinition/ToolCall/ToolResult/LLMInput/LLMOutput 全部 `@dataclass(frozen=True)` 不可变类型。
- **providers**：四后端 claude.py/openai.py/ollama.py/astraflow.py（resolver.py:10-13 import 齐四家）；`resolver.py:24` `LLM_ENV_FILE=".llm.env"` 环境选择。
- **prompt**：builder.py 125 行做 provider 归一化（Anthropic/OpenAI 两套消息格式的转换枢纽）。
- **tools**：executor.py:15 `ToolRegistry` + :37 `ToolExecutor`，ReAct 工具循环。
- **cli**：selector.py:91 `interactive_select` 交互式后端选择器（llm-select 命令）。

这是仓里唯一的 Python 运行时包，与 scripts/ 的 JS 生态并行，为 ecc2 Rust 控制面提供轻量 LLM 调用底座。

## 四、关键子系统

### 4.1 ecc2：Rust v2 控制面（巨文件群）

ecc2/ 是 "ECC 2.0 alpha" 的 Rust 重写（Cargo.toml:2 包名 `ecc-tui`，:16 ratatui、:23 rusqlite bundled、:37 clap derive）。四个巨文件：`main.rs` 12595 行（:110 `enum Commands` 328 行命令树：Dashboard/Start/Delegate/Resume/Status/Metrics/Message/Schedule/Remote/Migration/Graph/Observation）；`session/store.rs` 7109 行（:26 StateStore 结构、:158 impl 共 101 方法，schema 迁移/会话消息 CRUD/定时任务/dispatch 队列/context graph 全套持久化）；`tui/dashboard.rs` 15162 行多面板仪表盘；`config/mod.rs` 1806 行（:493 `Config::load`、:532 起三级回退找 `ecc2.toml`，:551 还兼容 legacy `.claude/ecc2.toml`）。

### 4.2 scripts 工具链三件套

- **mcp-inventory 三 reader**：`scripts/lib/mcp-inventory/readers/` 下 claude-code.js/codex.js/opencode.js 三家各读各的 MCP 配置，`canonical-mcp.js`（:148 buildSignature）归一为 `ecc.mcp.v1` 规范形做跨 harness 去重与密钥脱敏。
- **审计三件+就绪度两件**：harness-audit.js/platform-audit.js/discussion-audit.js 加 observability-readiness.js/operator-readiness-dashboard.js（package.json:335 `operator:dashboard` 直启后者）。
- **worktree 八态机**：`scripts/lib/worktree-lifecycle/lifecycle.js:16-25` `STATES` 冻结八态 MAIN/DETACHED/DIRTY/CONFLICT/MERGE_READY/MERGED/STALE/IDLE，:27 `classifyWorktree` 注释言明"derived deterministically from git facts"——状态不是存储而是从 git 事实确定性推导。

### 4.3 hooks 运行时

`hooks/hooks.json`（354 行）按 7 类事件调度：PreToolUse 8 条/PostToolUse 10 条/Stop 6 条/PreCompact 1/SessionStart 1/PostToolUseFailure 1/SessionEnd 1，共 28 条命令引用 27 个去重脚本（scripts/hooks/ 目录共 48 个实现文件）。每条 command 内嵌 `node -e` 探测插件根（兼容 ecc/everything-claude-code 两代安装路径）后注入 `plugin-hook-bootstrap.js` 再分发，如 hooks.json:10 的 Bash matcher 走 `pre-bash-dispatcher.js`。质量门代表：block-no-verify.js 拦 `--no-verify` 跳钩、gateguard-fact-force.js 强制"先调查后动手"、post-edit 链自动格式化+类型检查。

## 五、独有技能生态（83 技能，v1 没有的）

skills/ 保留 83 个 v2 独有技能（261 目录−178 姊妹同名），三个看点：

- **angular-developer：薄卡厚参考范式**。SKILL.md 正文是一张触发面卡（SKILL.md:3 description 覆盖 signals/表单/DI/路由/SSR/ARIA/动画/测试/CLI），真正的知识在 references/ 目录 35 篇专题（层摘要与 tour 所称"36 篇"实为 SKILL.md 内 36 处 references/ 链接，其中 signal-forms.md 被链两次——35 文件才是真数）。
- **三个领域家族 13 卡**：`ito-*` 4 张（basket-compare/data-atlas-agent/market-intelligence/trade-plan 交易编排族）、`homelab-*` 5 张（network-readiness/network-setup/pihole-dns/vlan-segmentation/wireguard-vpn 家庭机房族）、`healthcare-*` 4 张（cdss-patterns/emr-patterns/eval-harness/phi-compliance 医疗合规族）。
- **.agents/ 工作流 33 技能双面镜像**：每个技能 `SKILL.md`+`agents/openai.yaml` 成对（openai.yaml 恰 33 个），yaml 声明 display_name/default_prompt/隐式调用策略，如 mle-workflow 的 default_prompt "Use $mle-workflow to plan or review a production ML pipeline"——`$skill` 前缀是跨 harness 调用语。

## 六、数据与契约

- **schemas/ 十件七真三虚**：10 个 JSON Schema 中 7 个有仓内真实消费者（hooks/install-modules/install-components/install-profiles/install-state/install-config/state-store，被 scripts/ci 校验器按 package.json:348 的 test 链把关）；3 个扫描集内零消费者——`package-manager.schema.json`（package-manager.js 并不加载它）、`plugin.schema.json`（对外发布的格式契约，供下游插件作者用）、`provenance.schema.json`（最实锤的一件：docs/SKILL-PLACEMENT-POLICY.md:65 声称由 provenance.js 的 validateProvenance 校验，实读源码该函数是手写字段检查、根本不加载 schema——文档口径失实）。
- **manifests 契约三角**：7 profiles × 32 modules × 76 components（三者均为实测计数），加 config/project-stack-mappings.json 按技术栈探测推荐安装组合。
- **hooks.json 总表**：354 行、`$schema` 指向 claude-code-settings.json（hooks.json:2）、7 类事件 28 条命令 27 脚本（见 4.3）。
- **SQLite 状态契约**：`scripts/lib/state-store/migrations.js:4-111` 建八表=schema_migrations+七实体（sessions/skill_runs/skill_versions/decisions/install_state/governance_events/work_items）；JS 侧 sql.js 驱动，Rust 侧 rusqlite，control-pane 两个都读（state.js:13 `~/.claude/ecc/state.db` 旧库、:20 `~/.claude/ecc2.db` 新库）。
- **MCP 目录**：mcp-configs/mcp-servers.json 32 个服务器定义（含凭据占位符与"少于 10 个 MCP 保上下文窗口"注释），README.md:979 钉版插件安装不自动启用 MCP，按需手工拷贝。
- **`.agents` 调用契约**：33 个 openai.yaml 以 `$skill` 前缀 default_prompt 声明跨 harness 调用语+allow_implicit_invocation 隐式触发策略。

## 七、新人路线（16 步 tour 三档）

**第一档 · 装机与契约（tour step-01~05）**：README.md:37 定位→AGENTS.md:9-13 五原则→install.sh:32 看"shell 只是薄包装"→manifests 三层清单→scripts/lib/utils.js 公共底座（全图入度第一，读它等于读了半个 scripts/）。装完先跑 `node scripts/ecc.js list-installed` 与 doctor（README.md:307/378 的维修流），切记防叠装红线（README.md:226）。

**第二档 · 运行时与工具面（step-06~11）**：state-store 七实体（migrations.js:10 起）→会话四后端适配器归一 `ecc.session.v1`→hooks.json 调度框架与质量门→ecc.js/sessions-cli/doctor/claw CLI 面。重点体会"状态从 git/文件事实确定性推导"的设计哲学（worktree 八态机 lifecycle.js:16 是最纯样本）。

**第三档 · 控制面与生态（step-12~16）**：src/llm Python 抽象（60 行 interface.py 先行）→ecc2 Rust 控制面（从 main.rs:110 命令树进入，store.rs/dashboard.rs 两个巨文件按需查）→三套操作员界面→scripts/ci 校验器与供应链扫描→技能生态双面（skills/ 83 独有 + .agents/ 33 工作流）→三部长文指南与 legacy-command-shims 迁移面收尾。

## 八、坑与勘误（分析期实证）

1. **PyPI openai 假边**：scanner 把 `from openai import OpenAI`（PyPI 包 import）误解析为项目内 src/llm/providers/openai.py，产生的 astraflow→openai 假边已剔除——Python 仓 imports 对账必查同名第三方包。
2. **假匹配拦截家族**：多类文本命中被甄别为零发边——①`skills/ecc-tools-cost-audit` 是技能目录名假匹配，非 install-modules.json 对文件的引用；②README 里命中的 VERSION 实为 CURSOR_VERSION 环境变量；③pyproject/hooks 里的 everything-claude-code 是 GitHub URL 字符串非技能引用；④SKILL 正文泛指的成本 hook 不点名 cost-tracker.js 不发边。
3. **跨 harness 副本 28 行世代差**：`.claude/skills/everything-claude-code/SKILL.md` 与 `.agents/skills/everything-claude-code/SKILL.md` 同为 442 行但内容已分叉：.claude 副本 name 是 `everything-claude-code-conventions`（SKILL.md:2）且 L307-324 保留 commands-first 旧工作流"Add New Command"，.agents 副本（name: everything-claude-code）已改 skills-first——分发副本同步滞后的实证，两副本已发 related 边关联。
4. **改名史证据**：见第一节三处（pyproject.toml:37-38 旧 URL、hooks.json:10 双代路径探测、package.json:325 新 URL）；本仓 git log 仅 1 commit，历史考据只能靠这些残留。
5. **Swift 盲区**：skills/ios-icon-gen/scripts/generate_icons.swift 是仓内唯一 Swift 文件（AppKit 绘制多尺寸图标），tree-sitter 全仓无 Swift 支持，该文件函数级结构未入图谱。
6. **Claude 校验器未公开约束**：.claude-plugin/PLUGIN_SCHEMA_NOTES.md 记录 20 节实测约束——version 必填、组件字段必须裹数组、agents 字段会被整拒（#1459 已删）、v2.1+ 禁止在 plugin.json 显式声明 hooks（按约定自动加载 hooks/hooks.json）——全部源自真实安装失败复盘，改 plugin.json 前必读。
7. **计数勘误两枚**：.understandignore:30 注释称裁 179 实为 178；angular-developer 参考正文链 36 处实为 35 文件（signal-forms.md 双链）。README.md:1400 的 "everything-claude-code" 行是技能表条目非仓名残留。

---

*生成：understand 流水线 onboarding 写手 · 2026-11-20 · 事实锚全部 cat -n/grep -n 实测；batch 回执勘误见 `.understand-anything/intermediate/batch-{4,15,17,18,19,22,29}-*.json`*
