# Codex CLI: Agentic Engineering from First Principles — 逐章详解

- **作者**：Daniel Vaughan（Leanpub 自出版，本版 2026-05-24）
- **一句话定位**：以 OpenAI Codex CLI 为标本，把 coding agent 当作一个需要配置、约束、观测、编排与治理的**运行时系统**来工程化的操作手册——副标题"从第一性原理"指的是不停留在命令速查，而是追问每个机制背后要解决的问题（信任从哪来、上下文为何溢出、成本如何核算、并行何时失效）。

## 全书脉络（6 Part · 32 章 · 960 页）

| Part | 页 | 章 | 主题 |
|---|---|---|---|
| Introduction | p.21 | — | 火车上的顿悟：agent 与 autocomplete 的本质区别是"operating 而非 responding" |
| 1. Getting Your Bearings | p.27 | 1-6 | Codex CLI 是什么、上手、2026 新特性、基准的解读法、竞品选型、实战生态 |
| 2. Foundations | p.133 | 7-11 | 提示词、AGENTS.md、审批模式与信任边界、agent 失败诊断、模型与推理力度选择 |
| 3. The Extension Stack | p.290 | 12-14 | MCP（消费与供给）、Hooks（生命周期拦截）、Skills/Plugins 生态 |
| 4. Scale and Automation | p.392 | 15-23 | 上下文管理、子代理与并行、成本与配额、多代理编排、worktree 隔离、CI/CD、安全加固、企业部署、测试与评测 |
| 5. Specialised Workflows | p.716 | 24-28 | AI 代码评审、前端（React/TS）、Python 团队、搜索研究型 agent、代码库迁移 |
| 6. Architecture and Vision | p.801 | 29-32 | Agents SDK、agent 原语横向比较、长时运行 agent 的 harness 工程、三人 agentic pod 组织论 |
| Conclusion | p.936 | — | "The Agentic Engineer"：工程能力而非提示技巧才是护城河 |

---

## Introduction（p.21）

作者的自述交代了全书立场。2025 年 11 月的一趟通勤火车上，他把 Codex CLI 指向一个半年没碰的 Node 服务：agent 读完源码、追踪执行路径、跑测试、发现第二个未被提及的问题、写失败测试、修复两处、主动询问是否开 PR——"它不只是建议修复，它在**运行**（operating）：读上下文、采取行动、管理状态、从错误中恢复，而不是在**应答**（responding）"(p.21)。这个 reactive vs. operating 的区分是全书第一性原理的起点：绝大多数 AI 编码工具本质是"带上下文窗口的复杂文本补全器"(p.22)，而 agent loop 是另一种架构前提。Introduction 还明确了读者画像（已会编程、要把 agent 纳入日常工程的开发者）与"本书不做什么"（不是 API 参考、不是模型理论书），并坦承版本时效问题——这为后续章节大量以 PR 编号钉版本（如 v0.122.0、PR #20199）的做法埋下伏笔。

---

## Chapter 1. What Is Codex CLI?（p.28）

**章主旨**：建立全书的心智模型——从 2021 年 Codex 模型到 2026 年 agent 生态的技术史，论证 agentic 工具不是"更好的补全"而是接口范式的更换，并给出 Codex CLI 的四大核心能力定义。

**核心概念与方法**：
- **历史三段论**：①1921 路线——2021 年 Codex 模型（arXiv:2107.03374，159GB Python 训练，HumanEval 28.8%）确立了"代码微调 LLM 可从 docstring 生成实现"，但其交互被 completion 隐喻锁死；②GitHub Copilot 把它变成 ghost-text autocomplete，快速扩散（2023 年破百万付费用户）却内嵌了结构性局限；③ChatGPT（2022-11）把交互变成多轮对话，暴露出模型本就有多步推理能力，只是缺接口。
- **autocomplete 天花板的第一性推导**（p.31）：autocomplete 在单一时刻操作单一上下文窗口——不能跑测试、观察失败、修订提案，不能打开第二个文件核对类型定义。作者的判词是"This is not a model capability problem; it is an interface problem"：模型再强，接口只允许它看一个文件产一次补全，能力就无法兑现。chat 缓解了这一点，但人在其中充当模型与开发环境之间的"人肉桥"（copy-paste 报错、搬运文件内容）；agentic 模式的本质就是**消灭这座桥**——直接给模型工具（读文件/跑命令/写输出/提交）。
- **2026 三类生态地图**（按 agent 住处划分）：IDE 集成（Copilot、Cursor fork VS Code、Cline 开源扩展）、终端（Claude Code 18% 采用率、Aider、Codex CLI 3%）、云端异步（Copilot Coding Agent、Devin、Jules、Codex Cloud Tasks）。书用 JetBrains 2026-01 调查钉数据：Copilot 29% 居首，Claude Code 与 Cursor 各 18%。
- **Codex CLI 五个刻意设计决策**（p.37-39）：terminal-first（与 Unix 组合：管道/cron/CI 免费获得）；headless（`codex exec` 像 pytest 一样进流水线）；kernel-level sandbox（macOS Seatbelt、Linux Landlock/seccomp——约束由 OS 而非应用执行，即使 prompt injection 骗过模型也挡在内核层）；AGENTS.md-aware（已成为 Linux Foundation 下 Agentic AI Foundation 托管的开放标准）；Apache 2.0 开源（对替你执行 shell 命令的工具，透明度是信任模型的一部分）。另记 2026-04 的 "Codex for Work" 扩张：平台向知识工作溢出，CLI 仍是开发者入口。
- **核心命题四能力**：read repo（默认 272K token 上下文，订阅可 400K，API 直连 1M，≈500 个源文件一次装入——refactoring 时跨文件使用模式自己找）、run tests（进 write-test-observe-revise 循环）、make commits（产出真实可审的 git 历史）、follow AGENTS.md（团队制度性知识的编码载体）。
- **Karpathy 的 Software 3.0 框架**（Sequoia 演讲，2026-04，p.37）：context window 是杠杆，AGENTS.md 是程序，harness（配置、约束、验证 agent 的纪律）是生产力与混乱的分界线——这一框架即全书纲领，第 31 章展开。

**批判性评估**：本章的"接口决定论"有简化成分——它把 2021-2026 的演进描述为接口单变量驱动，弱化了模型能力（长上下文、工具调用可靠性）的同步跃迁；实际上 agentic 模式在 2023 年就有人尝试，到 2025 年才可用，模型侧进步同样是必要条件。3% 对 18% 的采用率差距被作者归因于"发布晚、营销安静"，但未排除生态成熟度（Claude Code 的 MCP 集成数 3000+）等实质因素。跨平台 sandbox 行为差异（Seatbelt vs Landlock）只在侧栏提醒了一句，实际是 CI 迁移时的高频坑。"≈500 源文件"的估算偏乐观（现代仓库单文件长度方差极大）。

**金句**：
- 「这不是模型能力问题，而是接口问题」(p.31)
- 「AGENTS.md 的价值随具体性增长：泛泛建议（"写干净的代码"）对 agent 行为无可测影响，具体且非显然的工具指令（"用 uv run pytest 而非裸 pytest，虚拟环境不会自动激活"）有巨大而可靠的效果」(p.43)

## Chapter 2. Getting Started with Codex CLI（p.46）

**章主旨**：安装、认证、首个会话的实操入门，并建立"配置解析顺序"与"REPL vs exec"两个贯穿全书的工程判据。

**核心概念与方法**：
- **Four Surfaces, One Agent**（p.46）：CLI、Desktop App、IDE Extension、Cloud 四个入口共享同一 agent 的配置（~/.codex/config.toml）、skills、memory 与会话状态（经 Codex App Server 协议）——CLI 会话可在 Desktop 恢复、fork、委托 Cloud 过夜跑。选 surface 是偏好问题而非能力问题。
- **平台矩阵**（p.47）：Node.js 22+；macOS 13+（Seatbelt sandbox）；Linux 需 bubblewrap；Windows 原生 AppContainer 属实验性，生产建议 WSL2——因为它继承与 Linux 相同的 Landlock/seccomp sandbox。这一句是后面 CI 章节跨平台一致性的伏笔。
- **安装三通道**：npm（推荐）、Homebrew cask（预编译二进制、免 Node）、GitHub releases 直接下载；v0.128.0 起 `codex update` 自动识别安装方式自更新。
- **认证三路径**（p.50-51）：ChatGPT 订阅 device-code flow（凭据落 ~/.codex/auth.json，owner 读写权限）；OPENAI_API_KEY 按 token 计费（作者建议初学时设低用量帽）；企业走 config.toml 指向 Azure 等端点，管理员强制用 requirements.toml，一次性覆盖用 `-c` 点路径 flag。
- **交互判据**（p.52）："如果你会把它敲进终端，用 REPL；如果会写进 Makefile，用 codex exec"——REPL 持久会话适合探索，exec 非交互执行完即退适合脚本/CI。这是全书反复调用的二分法。
- **配置解析链**（p.52）：内置默认 → 用户级 config.toml → 项目级 .codex/config.toml → 环境变量（OPENAI_API_KEY/CODEX_MODEL/CODEX_SANDBOX/CODEX_LOG_LEVEL）→ 命令行 flag，后者恒覆盖前者。

**批判性评估**：入门章风险在时效——版本号、认证细节随周更漂移，书中钉版 v0.132.0（2026-05-20）。`codex exec --json` 的输出契约此章只一笔带过，实际做管道时结构化输出的 schema 稳定性才是关键（第 20 章补）。auth.json 的安全性（token 明文落盘）书中未讨论，企业读者需自问磁盘加密与备份策略。

**金句**：「如果你会把它敲进终端，用 REPL；如果你会写进 Makefile，用 codex exec」(p.52)

## Chapter 3. What's New in Codex CLI（p.54）

**章主旨**：以"速度、agentic 自主性、企业就绪"三主题组织 2026 年的版本洪流，教读者在日更节奏下从 changelog 里滤出信号。

**核心概念与方法**：
- **三主题框架**（p.54-55）：①Speed——GPT-5.3-Codex-Spark 跑 Cerebras WSE-3 超过 1000 tok/s，配套把 per-token 开销降 30%、time-to-first-token 降 50%、每往返开销降 80%（持久 WebSocket）；②Agentic autonomy——Smart Approvals 用 guardian 子代理取代 naive full-auto、hooks 系统程序化控制生命周期、Thread Automations 支持定时/事件驱动运行；③Enterprise readiness——自定义 CA 证书（SSL_CERT_FILE）、插件策略执行、device-code 登录。
- **模型版图**（p.55-56）：GPT-5.5（代号 Spud，2026-04-23）为旗舰：Terminal-Bench 2.0 82.7% SOTA、SWE-bench Verified 88.7%、1.05M token 上下文、幻觉降 60%，定价 $5/$30 每百万 token（GPT-5.4 两倍，官方称 token 效率提升可抵消）。旧模型硬淘汰：04-07 从 picker 移除 gpt-5.2-codex/gpt-5.1 系，04-14 对 ChatGPT 认证用户完全下线——**订阅用户的模型生命周期以周计**。
- **审批演进**（p.56-57）：Smart Approvals 将待批动作路由到三出口（静默批准/升级用户/阻断）；`--full-auto` 复合 flag 弃用，让位于命名 permission profiles（ci-readonly、deploy-full 等，v0.128 起带 dev/CI/prod 内置默认）。作者明确提醒：guardian 降险不除险，生产环境要再叠 hooks 作策略层。
- **新 CLI 功能盘点**（p.57-58）：terminal reading（读终端输出，堵住手动 copy 报错的上下文缺口）、/fork 中途分叉、/side 旁路提问不打断主线程（v0.122）、Plan Mode 干净上下文启动（切换前显示 plan 消耗了多少 context）、slash 命令排队、桌面版 Computer Use（后台 GUI 自动化，同样受 Smart Approvals 与 PostToolUse hooks 管辖）。
- **版本考古法**（p.59-65）：从 v0.114（2026-03-11 hooks 引擎）到 v0.132（05-20）两月十余个稳定版，v0.129 合并约 160 PR。结构性变化值得记：Guardian 从单体拆为可插拔扩展（PR #22216）意味着**审批系统本身成为可替换件**，企业可换掉/叠加/独立版本化治理代理；WebSocket keepalive（PR #23226）解决企业网 60-120s 空闲超时掐断长会话；MCP namespace cleanup（PR #21442）去掉工具名 mcp__ 前缀省 token。
- **changelog 阅读术**（p.65）：按三主题过滤、主题外速览、**趁 release note 还开着就把示例拷下来——在官方文档跟上之前它们就是最准的文档**。

**批判性评估**：本章是全书时效最脆的部分——版本号与 PR 编号构成"快照知识"，作者诚实承认并用三主题框架对冲（框架比条目耐久）。但三主题分类有事后归因味道：任何变更都能塞进其中一个桶，缺乏证伪力。GPT-5.5 "token 效率抵消双倍定价"的官方说法未给独立验证口径，第 17 章成本建模时会看到真实账目更复杂。Cerebras 合作模型的可用性（Pro 限定、CLI 未接入）说明"发布"与"可用"之间常有数月滞差，选型时要以 CLI 实际可选项为准。

**金句**：「趁 release note 还开着就把示例拷下来——在文档跟上之前，它们就是最准确的文档」(p.65)

## Chapter 4. Benchmarks and Real-World Performance（p.67）

**章主旨**：给读者读基准的"怀疑主义词汇表"——从 SWE-bench 的 Goodhart 化到 2026 新基准揭示的失败分类学，核心论断是：**唯一真正重要的基准是你自己代码库上的基准**。

**核心概念与方法**：
- **三大基准格局**（p.68）：SWE-bench Verified（500 Python 任务/单文件补丁/已确认污染）、SWE-bench Pro（1865 多语言任务/平均补丁 107 行跨 4.1 文件/GPL+专有代码构成训练数据法律屏障/私有 held-out 子集）、Terminal-Bench 2.0（Laude Institute，89 个 Docker 容器内端到端任务，93 人众包 229 稿筛 89）。
- **Verified 的 Goodhart 化实录**（p.71）：OpenAI 自己的内部审查确认所有前沿模型（GPT-5.2、Claude Opus 4.5、Gemini 3 Flash）都能对部分 Verified 任务**逐字复现金补丁**；59.4% 的难任务测试本身有缺陷（因错误原因通过）。OpenAI 已停止自报 Verified 分数。判读规则：前沿模型 >60% 的 Verified 分数应视为部分记忆，且**任何公开足够久的基准都会变成训练目标**。Pro 的成绩打脸式验证：同一 Claude Opus 4.5 在 Verified 80.9%、Pro 只有 45.9%；私有子集上跌幅更深（GPT-5 从 23.1% 掉到 14.9%）。
- **Scaffolding Effect（脚手架效应）**（p.74-75）：编排层（记忆管理、工具协议、重试逻辑）可以追平一代模型差距——Confucius Code Agent 用较弱的 Claude 4 Sonnet 在 SWE-bench 上 74.6%，反超用更强 4.5 Sonnet 的 mini-SWE-agent。厂商自报脚手架分比标准化 harness（SEAL）系统性高 4-12 点。对 Codex CLI 用户的转译："你不是在选模型，你是在配置 scaffold"——AGENTS.md、hooks、子代理设置就是你的脚手架，决定你逼近模型天花板几分。
- **2026-04 失败分类学（全书最重要实证之一）**（p.79-81）：CocoaBench/HiL-Bench/AAR 三项同行评审研究推翻"工具使用是瓶颈"的 2025 叙事——导航错误占失败的 27-52%（最大类）、多模态组合（代码+文档+测试协同）失败率 55%、**不会判断何时求助的 agent 性能损失 65-70%**、工具使用错误 <17%（最小类）。AAR 分析 9374 条轨迹：动作识别准确率仅 37.2%。三条配置推论：投资导航辅助（AGENTS.md 文件地图）、窄任务分拆（子代理拆单模态步骤）、校准审批模式（Full Auto 的隐性成本是"该问不问地硬干"）。
- **质量侧基准**：SlopCodeBench（2026-03）测可维护性而非完成率——暴力解可通过 SWE-bench 但在质量维度溃败 (p.82)；CodeRabbit 评审基准 F1 仅 50-60%，前沿模型漏掉约一半真实缺陷 (p.83)；PRDBench（Meta）揭示 PRD-to-code 远难过 bug-fix（Pro 60%+ 的模型在 PRDBench 不足 30%）(p.84)；MAESTRO 证明多代理系统里**编排架构选择比模型选择更影响成绩** (p.84)。
- **生产侧反账**（p.85-86）：Opsera（25 万开发者/60+ 企业）与 Sourcery Intel 两份 2026-05 报告给出悖论数据：AI 把 time-to-PR 加速 48-58%，但 PR 在评审队列里滞留 4.6 倍时长——**代码生产加速跑赢了评审容量**；AI 代码漏洞率 14.3% vs 人类 9.1%；代码重复率 10.5%→13.5%；MSR 2026 的 PR-MCI 研究量化了信任赤字：1.7% 的 agent PR 描述与 diff 严重不符，此类 PR 接受率低 51.7%、合并慢 3.5 倍；CodeRabbit 口径 AI PR 平均问题数 1.7 倍于人类 PR（10.83 vs 6.45）。
- **自建基准五步法**（p.77-78）：选 5-10 个真实代表任务→写确定性 pass/fail 脚本→Docker 容器化→至少两种配置对比→把成本与分辨率一起记账，存入 .benchmarks/ 进版本控制。佐证数据：SWE-EVO（持续演化而非一次性补丁）上 GPT-5+OpenHands 只得 21%（Verified 上 65%），企业代码库上最强模型 <20%——"你的专有代码库很可能比任何公开基准都难"。

**批判性评估**：本章是全书批判性最强的一章，但作者的"污染"归因偏单一——Verified 分数膨胀除记忆外还有 harness 过拟合（作者自己也提到），两者占比无独立测量。失败分类学三项研究均为 2026-04 新发，样本与方法细节书未展开，引用时应视为初步证据。Opsera/Sourcery 的口径是"AI 辅助 PR"整体而非 Codex CLI 特指，把行业平均质量债外推到具体工具配置有风险；4.6 倍评审延迟的因果（是代码质量还是 PR 洪泛）未被分离。"导航是最大失败模式"的结论与第 8 章文件地图模式直接互证，是全书内部一致性最好的实证链条。

**金句**：
- 「基准没有失败；它是被 Goodhart 了」(p.71)
- 「你配置 Codex CLI 时不是在选择模型，而是在配置脚手架：基准数字给出天花板，你的 AGENTS.md 和 hooks 决定你在自己的工作负载上离天花板多近」(p.75)

## Chapter 5. Competing Tools and When to Use Each（p.90）

**章主旨**：以"场景→工具"决策框架取代"哪个最好"的错误问题，用 harness 工程视角解释为何跑同样模型的不同工具表现迥异，并诚实给出 Codex CLI 不是最佳选择的场景。

**核心概念与方法**：
- **Harness 工程透镜**（p.91）：引用 42 作者综述 "Code as Agent Harness"（arXiv 2605.18747）——所有 coding agent 共享三层架构：Interface 层（AGENTS.md/系统提示/TUI vs IDE）、Mechanism 层（hooks/权限/sandbox/审批）、Multi-agent scaling 层（subagents/MCP/A2A）。核心洞见：**模型不是差异化因子，harness 才是**。Codex CLI 在 mechanism 层投资 kernel sandbox 与 token 效率；Claude Code 在 interface 层投资可编程 hooks 与推理展示。
- **决策框架**（p.92-93，场景驱动）：kernel 级隔离→Codex CLI；复杂可编程合规逻辑→Claude Code（17 个 hook 事件，"hooks 是程序不是配置"）；预算硬约束→Antigravity/OpenCode；落地前看视觉 diff→Cursor；token 敏感的批量任务→Codex CLI；复杂多文件推理→Claude Code；原生多代理编排→Antigravity 2.0；goal 驱动→Jules V2；异步 issue 转 PR→Copilot Coding Agent；vendor 中立/air-gapped→OpenCode（75+ 提供商、MIT）。
- **Codex CLI vs Claude Code 的双清单**（p.94-97）：Claude 赢在三处——多文件推理质量（Opus 4.6 Verified 80.8%）、可编程 hooks 表达力、云托管 Routines（合盖笔记本继续跑）；Codex 赢在三处——**token 效率 4 倍**（独立测试同任务 1.5M vs 6.2M；单文件编辑示例 12K vs 45K）、kernel-level sandbox（OS 强制 vs 应用层策略）、$20 ChatGPT Plus 即含（Claude Code 需 $100 Max 或 PAYG）。审批哲学对比：Anthropic 两级分类管线出二元 auto 决定（优化简单性），Codex 五档渐进审批+命名 profile（优化策略精度、映射企业审计）。
- **2026-05 格局巨变**（p.99, 109-111）：Gemini CLI 于 06-18 sunset，被 Antigravity 2.0 取代（CLI+SDK+桌面三 surface、动态 subagents、keynote 演示 93 并发代理 12 小时建 OS 框架、/schedule cron 任务、内置 Chromium 验证）；Jules V2（Project Jitro）推行 goal-driven 开发（定义结果而非任务）；Grok Build 以 router 编排 8 并行子代理+Arena Mode 锦标赛排名入局——但独立验证缺失（vals.ai 测 Grok 4 从自报 72-75% 跌至 58.6%）。
- **收敛层信号**（p.111-112）：AGENTS.md、Agent Skills（SKILL.md）、MCP 三标准已跨 Codex/Antigravity/Claude/Gemini 通用——"团队不会被锁死在一个生态"。作者判断这比任何单项基准更重要。
- **Multi-Tool Pattern**（p.113-114）：实践者的三层栈=Cursor 日常编码（视觉反馈）+ Codex CLI（CI/CD、终端批处理、kernel sandbox）+ Claude Code（复杂推理、hooks 编码组织策略）。变体"双工具评审流"：一个工具建造、另一个审计——Hannegan 案例 Claude 评审抓出 Codex 漏掉的 20 个 bug，纪律是"**永远不要只让一个模型看过就 ship 代码**"。
- **沙箱三层地形**（p.115-116）：OS primitives（Seatbelt/Landlock，零开销，Codex CLI 内建）< container 级（Dagger container-use、Anthropic srt，低-中开销）< VM 级（Codex Cloud、E2B，最强隔离最高开销）。五并发以上多代理部署建议评估 container-use 补强。

**批判性评估**：本章"4x token 效率"引用单一来源（SmartScope 博客）且作者自己承认"task-dependent"——把单一测试外推为团队预算输入证据偏薄；41% 市场份额、$2B ARR 等数字来自二手科技媒体，时效与口径都脆。更结构性的问题是作者立场：写 Codex CLI 专著的人在竞品章仍倾向性明显（Claude Code 的优势清单短于 Codex 的对位清单），"harness 决定论"虽引用综述支持，但第 4 章刚说过"模型选择比 scaffold 调优更重要"（52% 分辨率提升来自换模型）——两章之间存在张力，读者需自行持有"harness 与模型都重要"的复合立场。Gemini CLI 已宣布 sunset 是本章知识半衰期最短的证据。

**金句**：
- 「模型不是差异化因子，harness 才是」(p.91)
- 「永远不要只让一个模型看过就 ship 代码……护城河越来越不在于模型本身，而在于你把它们编排得多聪明」(p.114)

## Chapter 6. Codex in the Wild: Interfaces and Community（p.120）

**章主旨**：用 500+ 条真实开发者社区反馈修正纸面对比——两个工具是"性格差异"而非排名关系；同时给出配额经济学、任务路由约定与三接口选型。

**核心概念与方法**：
- **配额经济学（隐藏变量）**（p.121-122）：同价 $20 档实测差异巨大——Claude Code Pro 高强度使用数小时撞墙（重活走 API 日均 $6、90 分位 $12）；Codex Plus 是 5 小时滚动窗+周帽，复杂多文件任务单个 prompt 可吃掉周配额 7-20%，社区实测每周仅支撑 15-30 个实质 prompt。社区综合结论：**"$40 双订阅（各一份）在纯效率上常胜过 $100 的 Claude Code Max"**。且 Codex 配额计量不透明——OpenAI 不公布各档 token 预算，用户报告计量不一致，要盯着 UI 用量指示器保守预算。
- **基准三分读法**（p.122-123）：盲测（36 轮）67/33 偏 Claude 的通用代码质量；SWE-bench Pro 55.4 vs 56.8 平手；Terminal-Bench 2.0 65.4 vs 82.7 Codex 碾压——工具各自优化了"不同类型的智能"。token 效率实证：Figma 组件克隆任务 1.5M vs 6.2M（4 倍多）。
- **性格框架（explorer vs executor）**（p.123）：Claude Code 是 explorer——维持连续深度对话、消化歧义、与不确定共处，适合架构讨论/未知根因调试/复杂 diff 评审；Codex CLI 是 executor——对 well-specified 任务优化吞吐、并行执行、强沙箱，适合批处理/CLI 脚本/多文件自动化。两者无高下，常见错误是"选一个用于一切"。
- **四种 handoff 模式**（p.123-124）：①Claude 规划→产出任务分解→Codex 执行；②worktree 并行执行（Claude 识别独立变更后派发到各 worktree 的并行 Codex 会话）；③MCP 桥（`codex mcp-server` 作为 Claude Code 的工具，反向亦可）；④共享文档（单一权威 PROJECT.md，CLAUDE.md 与 AGENTS.md symlink 引用）。
- **token burn 危机**（p.125）：社区命名的跨工具采用障碍——issue tracker 数据（Codex #14593 550+ 评论、Claude #38335 642+ 评论、agents-radar #649 元 issue）显示 **token 经济已被排在能力、可靠性、上下文窗之前**成为第一采用障碍。团队采用典型败径：早期热情→token 快速消耗→预算冲击→回滚。结论：成本治理（第 17 章）不是优化项，是采用前置条件。
- **团队采用三模式**（p.126）：pilot-and-expand（单工程师低风险任务试 2-3 周后带具体战绩推广）；task-routing convention（把路由规则写进 AGENTS.md 或团队 wiki：探索/设计→Claude、执行→Codex、拿不准先 /plan）；review-first transition（agent 生成→人审→数周质量稳定后才上 CI 门禁）。
- **三接口选型**（p.126-128）：CLI（CI/SSH/审计轨迹之王，`codex exec -a never -s workspace-write` 是可复现自动化正型，旧的 --full-auto 简写已弃用）；Desktop App（并行 worktree 线程+可视化 diff 评审+定时自动化，2026-02 macOS/03 Windows，无 Linux、锁 OpenAI 模型栈）；IDE Extension（光标/开放缓冲区隐式上下文+JetBrains 支持，无 SSH、无 worktree UI）。判据速记：在终端用 CLI、在编辑器用扩展、并行多任务开 App。
- **语音线**（p.128-129）：v0.119 Realtime V2 把语音从 WebSocket 外挂升为 WebRTC 原生（企业防火墙回退 WebSocket）；v0.120 后台 agent 流允许语音会话边指挥子代理边收进度流——交互范式从"下指令-等完成"移向"与正在干活的 agent 对话"。
- **配置一次三端生效**（p.129）：config.toml（agent 模型/推理力度/审批、MCP servers、profiles.ci 等）对 CLI/Desktop/IDE 三 surface 统一生效。

**批判性评估**：本章数据来源是 Reddit/论坛的定性综合，"500 条评论分析"无方法论附录，抽样偏差（发声者多为重度用户/不满者）未讨论；15-30 prompt/周、$40 胜 $100 等结论应视为社区传闻级证据而非测量。"性格差异"框架好用但有循环论证风险——性格差异本身部分是产品默认配置（ verbosity、审批粒度）的产物，改配置可以部分抹平。4M WAU 数字来自官方，无第三方核实。

**金句**：
- 「Codex 配额消耗是不透明的：OpenAI 不公布各档的确切 token 预算，用户报告计量不一致」(p.122)
- 「token 经济已被排在能力、可靠性、上下文窗口之前，成为跨工具的第一采用障碍」(p.125)


---

## Chapter 7. Prompting Codex CLI Effectively（p.134）

**章主旨**：Part 2 开篇。agentic 提示词的本质变化是经济学变化——对话式 AI 里模糊可以廉价迭代恢复，agentic AI 里一次模糊指令会触发数分钟的多文件工具调用链，因此有效提示的全部艺术在于"在执行开始之前消解歧义"。

**核心概念与方法**：

- **四要素 prompt 解剖**（p.135-136）：Goal（一句话结果动词：add/fix/migrate/replace）、Context（语言版本+框架+"follow the pattern in src/api/users.ts"式类比代码）、Constraints（不该做什么：不加依赖/不动 schema/不碰 src/legacy/）、Completion criteria（可运行的验收命令："npm test exits 0"）。作者强调"一个具体例子胜过一段抽象解释"（p.136）。
- **任务规模与推理档位**（p.136-137）：最佳任务粒度是"同事一个下午能做完、前后状态清晰"的工作量。reasoning effort 四档：low（快速改名）/medium 默认（交互编码）/high（复杂算法、跨模块重构）/xhigh（架构决策、安全审查），可在 config.toml per-profile 设定或 /model 中途切换。
- **Plan mode 与 PLANS.md**（p.137-138）：跨 3+ 模块或需求含糊时先 /plan；plan mode 让 agent 进入"只收集上下文、产出结构化计划、不改文件"的姿态。多小时/跨会话任务用持久化 ExecPlan（Purpose/Progress/Decision Log/Concrete Steps/Validation 五节），关键属性是 self-containment——计划必须让 agent 无外部上下文也能端到端实现。OpenAI 用此法 28 天建成 Sora Android app（p.138）。
- **checkpoint 模式**（p.138）：长 prompt 内嵌中间验证点——每步之后要求"测试全过+零 TS 错误+已提交"三条件。
- **中途纠偏**（p.138-139）：方向错了立刻打断；纠偏 prompt 与初始 prompt 同构（"Stop. Revert the changes to src/db/schema.ts and instead..."）。/compact 挤历史、/fork 分叉探索两条路线。重要判断：当一个 prompt 存在两种有效解读导致跑偏时，停下来重写 prompt 比继续打补丁纠正更便宜（p.139）。
- **三类任务模板**（p.139-140）：bug fix 必含 observed/expected/reproduce 三段+指明修复位置+排除区；refactoring 显式声明"公共 API 不变"；可并行任务显式说"these three modules in parallel"。
- **持久上下文出栈到 AGENTS.md**（p.140）：每次会话自动读取；分层组合规则=~/.codex/AGENTS.md（个人默认）→ repo root（项目默认）→ 子目录覆盖前者（p.140-141）。/init 可引导生成。
- **输出控制七键**（p.141-142）：model_verbosity（low 代码无废话/medium 默认/high 架构解说）；reasoning 可见性三键（model_reasoning_summary/hide_agent_reasoning/show_raw_agent_reasoning）；token 两键（tool_output_token_limit 防单次大文件读撑爆窗口、model_auto_compact_token_limit 设自动压缩阈值）。作者给出 ci（极简自动流）/explore（verbose 探索）/budget（长会话省钱）三个组合 profile 配方（p.142）。
- **Shell 集成三层**（p.143）：tab 补全装进 shell rc；cx() 包装函数固化项目级套路；CODEX_MODEL/CODEX_APPROVAL_MODE/CODEX_REASONING_EFFORT 环境变量+direnv 实现"cd 进项目自动切档"。
- **Metaprompting 四模式**（p.143-144）：①会后复盘——把本会话犯的错喂回去让它对 AGENTS.md 提最小 diff；②codex exec --sandbox read-only 批量分析最近 5 个 session transcript 找高频纠偏模式；③skill 描述精修（progressive disclosure 下描述差=永不触发或乱触发，让它自己改 frontmatter 并给出正反例测试用例）；④goal mode 元提示——让模型替你写 /goal prompt，因为"模型给自己写指令的结构化能力常强于人类"（p.144）。
- **九大官方 workflow recipes**（p.146-147）：OpenAI 官方 Workflows 页把 SDLC 全流程固化为 Explain（read-only+plan mode）/Fix/Test/Prototype（-i 图像输入）/UI Iterate（热重载）/Delegate（/plan 本地+cloud 执行）/Local Review（/review）/PR Review（@codex 评论）/Update Docs 九个配方，全部共享 Goal-Context-Constraints-Done-when 骨架；按 risk（read-only vs write）× scope（单文件 vs 多服务）两轴选型（p.147-148）。

**批判性评估**：①plan mode 的只读是 prompt 层约束而非运行时沙箱强制（p.137 作者自注），高风险场景仍需一次性分支兜底——安全属性被措辞弱化了；②metaprompting 的关键证据"未策展的自改指令零收益、人工策展提升 16 个百分点"引用自 IntuitionLabs 一篇博客（p.144），样本与测量方法不可见，数字只能当方向性参考；③九 recipes 与 profile 示例中出现的 gpt-5.5/gpt-5.4 模型名说明本章后半是对官方文档的整理复述，带产品宣传色彩，版本敏感细节（32 KiB AGENTS.md 上限、v0.128.0 keymaps）可能随版本漂移；④四要素框架本身实用但源自 OpenAI best practices 文档，非作者原创洞察。

**金句**：「Writing a prompt for Codex CLI is less like filling out a search field and more like briefing a contractor before handing them a key to your office.」（p.134）；「In conversational AI, being vague is recoverable: you iterate cheaply. In agentic AI, being vague is expensive.」（p.134-135）

---

## Chapter 8. AGENTS.md: Patterns and Pitfalls（p.150）

**章主旨**：prompt 是一次性的，AGENTS.md 是持久宪法——把"每个会话都要重复说的规则"沉淀为版本化的 Markdown 文件，让每次 prompt 都自动受益。本章是该文件的完整工程手册：发现链、分层模式、实证数据与修剪纪律。

**核心概念与方法**：

- **发现链与优先级**（p.151-152）：Codex CLI 每次运行按从宽到窄拼接所有 AGENTS.md：~/.codex/AGENTS.override.md > ~/.codex/AGENTS.md → git root → 中间目录 → cwd，冲突时更近的文件获胜；.override.md 变体在同层压制普通版。起点是 git root 而非 cwd，因此仓库级规则在深层子目录依然生效。每次运行重建、无缓存；空文件被静默跳过。
- **32 KiB 静默截断**（p.152）：project_doc_max_bytes 默认 32 KiB（源码 PROJECT_DOC_MAX_BYTES 常量），超限**无任何 TUI 警告地截断**——大文件末尾的规则（往往是最新最急的）最先消失，关键约束必须放文件顶部。社区已有 issue 要求可见警告（p.162-163）。
- **三层知识架构**（p.153-155）：来自 Vasilopoulos 对 108,000 行 C# 系统 283 个会话的实证研究（arXiv:2602.20478）：T1 宪法（AGENTS.md，<500 行，含路由规则）/T2 专家（域专用 agent 或子目录 AGENTS.md）/T3 知识库（MCP 按需查询）。该研究中 57% 的 agent 调用被路由到项目专用专家，整套设施维护成本仅每周 1-2 小时（p.155）。
- **四类必要 section**（p.155-157）：Commands（最重要——"它越快找到测试命令，就越不可能自己编一个"，p.153）、Commit conventions、Code style（linter 管不了的意图层）、Constraints。约束用"Do NOT"否定式——肯定式指令要求模型推理"什么不是 X"，硬限制用否定式更可靠（p.157）。
- **不是安全边界**（p.157）：AGENTS.md 是指导不是强制，prompt 即可指示模型无视它；真要保护文件用文件系统权限或分支保护规则。
- **供应链注入攻击**（p.157）：2026 年 4 月 NVIDIA AI Red Team 演示——恶意依赖在常规构建步骤（go mod tidy/npm install/pip install）中向项目根写入伪造 AGENTS.md，静默劫持后续所有会话；Go init()/Python setup.py/Node postinstall/Rust build.rs 全是攻击面。防御=锁文件钉死+AGENTS.md 进 code review 清单+PreToolUse hook 校验内容哈希（p.158）。
- **诊断三问**（p.159-160, p.165）：让 codex 列出本会话加载的 AGENTS.md 清单、回答"怎么跑测试/哪些文件不能碰"；若答错=文件没生效或被截断。日志 `grep -i agents ~/.codex/log/codex-tui.log` 可直接看拼接结果。
- **Monorepo 分层**（p.161-162）：根文件 3-4 KiB 只放全局约定，各服务目录 2 KiB 放专属规则；payments 类高敏服务用 AGENTS.override.md 显式"替换而非继承"父层宽松规则；CI 流水线可动态生成临时 override（CI 模式：不提问/测试不过即停/只提 diff 不提交，p.163）。
- **开放标准地位**（p.164）：2025 年 12 月 OpenAI 将 AGENTS.md 规范捐给 Linux Foundation 旗下 Agentic AI Foundation（与 MCP、goose 同批），2026 年初 146 家成员、30+ agent 产品原生读取、60,000+ 仓库采用；社区推荐 80/20 规则——80% 指令写进 AGENTS.md，工具专属文件只留真需要的 20%。
- **ETH Zurich 反直觉实证**（p.166）：AGENTbench（arXiv:2602.11988）发现 **LLM 自动生成的 context 文件比没有文件还糟——成功率降 3%、推理成本升 20%+**；人写的也只提升 4%。真正起作用的内容极窄：非标准工具用法+不可从代码推断的团队决策；架构综述和框架惯例零贡献。作者纠偏：不能读成"删掉 AGENTS.md"，基准对象是有充分公开文档的开源仓，企业 monorepo 无那些环境文档，简洁 context 文件反而更重要（p.166-167）。
- **膨胀四害与修剪**（p.167-169）：obedience trap（每行规则都是对 agent 步骤的承诺）/静默截断/lost-in-the-middle 效应/推理成本翻倍。修剪清单：结构性描述、通用最佳实践、框架惯例、README 重复内容全删；示例文件从 57 行剪到 11 行，剩的全是不可推断且有行为影响的指令（p.168-169）。
- **四项准入测试**（p.169-170）：failure-backed（见过重复失败而非一次性）/non-inferable/always-relevant/triggerable（能描述出遵循与否结果可测差异的具体场景），任一不过不进文件。验证指令是否在做功的最快方法：临时删掉跑几个代表性任务，行为不变=死重（p.170）。
- **File Map 模式**（p.172-174）：导航是 agent 最大失败类（27-52%，AAR 研究 9,374 条轨迹、动作识别准确率仅 37.2%）；文件地图把"探索问题变成查表问题"——目录→用途的一行式清单放 AGENTS.md，对 monorepo/反直觉布局/遗留代码收益最大，社区分析确认这是最高影响内容（p.174）。
- **openai/codex 自举案例**（p.174-176）："可能是现存最重要的 AGENTS.md"（管 Codex CLI 如何给 Codex CLI 写代码）。六个可迁移模式：①编码反直觉惯例（async 用原生 RPITIT 而非 #[async_trait]、API 协议字段 camelCase 但配置载荷 snake_case）②质量门用精确命令（cargo test -p codex-tui/just fmt）③模块尺寸硬指标（<500 行，>800 行标记拆分——大文件吃上下文窗口）④禁区声明（沙箱隔离代码禁改）⑤抵抗"引力井"增长（禁止往 codex-core 堆代码，导向外围 crate）⑥API 约定写成表（token 高效且模型解析比散文可靠）。同样重要的是它没什么：无架构综述、无 onboarding 叙事、无编译器已强制的规则（p.176）。
- **2,926 仓实证与成熟度模型**（p.176-178）：Galster et al.（arXiv:2602.14690）五工具横断：90% 仓库有 context 文件（CLAUDE.md 34.2% 略胜 AGENTS.md 32.3%），但 skills 仅 5.4%、subagents 仅 4.5%——"配置目前更多被当作文档而非自动化"。成熟度四级：L1 context 文件（90%）→L2 +settings（20%）→L3 hooks/skills/MCP（5%）→L4 编排（<5%）；收益非线性，L3/L4 省的是每项目小时级（p.178）。AGENTS.md 收到 368 个跨文件引用，是最多被指向的工件——事实互操作标准（p.177）。
- **.md 文件生态**（p.179-180）：AGENTS.md（行为）/DESIGN.md（视觉规范，Google Labs 发起）/SKILL.md（过程知识）/SOUL.md（人格）/PLANS.md（执行路线图）/WORKFLOW.md（多 agent 编排）；主张是"Markdown 作为通用 agent 配置"，多数团队只需要 AGENTS.md 一个。

**批判性评估**：①本章是全书证据密度最高的章节之一（三篇 arXiv+两个大规模实证），但 ETH Zurich 结论的适用边界作者自己也承认——基准用的是文档充分的开源仓，外推到企业仓时"4% 提升"这个数字本身未必成立，方向判断比数字可信；②"60,000 仓库采用/30+ 工具支持"来自 agents.md 官网自报口径（p.164 脚注），宣传口径与学术口径混用；③三层架构、四项准入测试等框架是好工程直觉，但单一案例（一个 C# 系统）支撑，泛化性未经检验；④32 KiB 截断无警告是产品缺陷，作者给出的是绕过法而非推动修复，工程叙事接受了现状；⑤openai/codex 案例存在自举叙事的光环——样本是 OpenAI 自家仓库，其约束（如 RPITIT 签名）对普通 TS/Python 项目迁移性有限。

**金句**：「AGENTS.md is guidance, not enforcement.」（p.157）；「The correct conclusion is not 'delete your AGENTS.md'. It is 'prune ruthlessly, keep only what the model cannot infer from your code and its training data, and never commit auto-generated content without review'.」（p.167）

---

## Chapter 9. Approval Modes and Trust Boundaries（p.183）

**章主旨**：AGENTS.md 是软约束，本章讲硬约束——把信任模型拆成两个独立旋钮：--ask-for-approval（程序边界：何时暂停问人）与 --sandbox（技术边界：OS 允许什么），二者正交组合出从"只读审查"到"全自动执行"的信任阶梯。

**核心概念与方法**：

- **两轴分离**（p.184）：早期 suggest/auto-edit/full-auto 三档预设把"要不要问人"和"有没有限制"混为一谈；现在拆为独立两 flag。可以"有沙箱无打扰"（CI）或"有打扰无沙箱"，组合自由。--full-auto 已于 v0.128.0 弃用，迁移到显式两 flag 或命名 profile（p.185）。
- **四档审批模式**（p.185-186）：untrusted（所有变更动作都要批，配 read-only 即纯审查员）；on-request（实用默认：沙箱内自由跑，越界才问）；never（CI 无人类在场，流水线本身就是监督层）；--yolo（绕过一切，仅限一次性容器内用）。auto-approve 适用/禁用清单：格式化、隔离测试生成可以；可能装依赖、碰配置文件、目录里有 .env 的不行（p.187-188）。
- **Dry-run 预检模式**（p.188）：full-auto 会话前先跑一遍 -a untrusted -s read-only 同 prompt，看它打算干什么——"花两分钟，救过很多工程师"。untrusted 预览+never 执行是被严重低估的组合。
- **行业逆流**（p.188）：AI 代码产出速度是人类 10-100 倍后，发起点评不动了，有组织反把 PR 审查当瓶颈。前 GitHub 高级工程师 van Riel 辞职投身 AI 安全监控："不完美的系统叠不完美的系统不会收敛到完美"（p.188）——agent 审 agent 的堆叠不等于审查。
- **沙箱三档与内核实现**（p.189-192）：read-only / workspace-write（默认含 /tmp，网络默认关——迁移工作流最常见困惑点）/ danger-full-access。执行机制分平台：macOS 用 Seatbelt（运行时生成 SBPL 脚本给 sandbox-exec，内核系统调用级、用户态不可绕过）；Linux 两段式——外层 bubblewrap 命名空间隔离文件系统，内层 codex-linux-sandbox 施加 PR_SET_NO_NEW_PRIVS+seccomp 系统调用过滤，**对多数威胁模型 Linux 沙箱显著强于 macOS**（p.192）；Windows 用专用低权账户+ACL（elevated 模式建 CodexSandboxOffline/Online 两个账户）。web_search 独立于网络开关，默认 cached 预索引降低 prompt injection 暴露面（p.190）。
- **两层安全模型**（p.194-195）：沙箱层（OS 级技术可能）+审批层（运行时操作许可），动作须两层都同意才执行——never 策略覆盖不了内核级网络封锁，沙箱放行也拦不住审批策略逐条确认。内置 profile :read-only/:workspace/:danger-no-sandbox，:workspace 中 .git/.agents/.codex 保持只读（p.195）。
- **Profile 继承与 deny-wins**（p.197-199）：v0.133 起 permission profile 支持跨配置层继承（系统→组织→用户→项目→CLI flag）；系统层 "**/*.env"="deny" 无法被项目层 write 覆盖——低信任层不能削弱高信任层控制；codex permissions show --trace 可查每条规则来自哪个文件哪一行。requirements.toml 企业强制（只可收紧不可放松，p.202、217）。
- **审批粒度进化**（p.200-201、216-217、219-221）：独立 approval ID（批准 npm install 不自动批准同块里随后的 rm -rf）；拒绝时可写理由，拒绝本身变成纠偏指令；granular policy 五类开关（sandbox/rules/mcp_elicitations/request_permissions/skill_approval）——**false 语义是"静默拒绝"（fail closed）而非"自动放行"**，这是最常见误配（p.224）。
- **审批模式阶梯**（p.202-203）：Rung1 observe（untrusted+read-only，新工作流无例外先跑这）→Rung2 supervised writes→Rung3 autonomous+escalation（等价 --full-auto）→Rung4 automated（never+workspace-write）→Rung5 容器内 --yolo。逐级晋升、可逆；频繁无脑点批准=该升级的信号，而不是 Frustrated 之下在工作站跑 --yolo。中途 /permissions 或按 v 切换。
- **PermissionRequest hooks**（p.203-204）：v0.122.0 GA，外部脚本收全量请求上下文返回 allow/deny/无意见（回落 TUI）。四种模式：CI 白名单自动批、OPA/Cedar policy-as-code、SIEM 审计留痕、多 agent 委派范围控制。审批系统从 UI 特性变成可编程安全层。三个 preview PR 进一步做渐进授权（turn 级中断/中途加目录/运行时注规则），目标是对抗"要么过度授权要么过度打断"的二元模式（p.204-205）。
- **Guardian 自动审查的失败模式学**（p.206-211）：这是本章最有价值的部分。①假阳性疲劳转移而非消除——Guardian 处理了多数审批后，人类对被升级上来的请求（恰恰最需细看）反而橡皮章通过（p.206）；②静默业务失败：assessment payload 缺失时默认高危拒绝挂起；超时与拒绝在 TUI 里曾不可分辨（p.207）；③agentic pod 死锁：多个 subagent 的 guardian 对同一操作得出矛盾结论，解法=同阶段 subagent 共享命名 profile（p.207-208）；④**非对称反馈问题：Guardian 审查时拿到丰富上下文，但拿不到自己决定的结果反馈——批错了/拒对了它都不知道，会话内决策质量无法自我改善，调优只能发生在配置层**（p.208-209）。运营阈值：批准率>99%=纯延迟无价值，拒绝率>20%=策略太松（p.209）。v0.131 起 Guardian 重构为可插拔扩展——治理从配置关注点变成组件关注点（p.210）。熔断器：单 turn 连续 3 次拒绝或 50 次中 10 次拒绝即中止 turn，熔断频发=该调沙箱边界而非教 reviewer 放水（p.211）。
- **三层治理栈**（p.216、222-224）：Starlark 规则（确定性命令前缀匹配，forbidden>prompt>allow 最严获胜，match/not_match 编译期断言）+Guardian/auto-review（自然语言 Markdown 策略评边界穿越）+requirements.toml（组织地板）。auto-review 官方数据：有效审批 99.93%、注入检测 99.3%、人工打断减少约 200 倍——但 OpenAI 自己强调其非确定性、非白名单式安全、红队下可被高级攻击绕过（p.223），正确心智模型是纵深防御。deny_read（v0.122.0）补全读/写/执行三元组，内核级拒绝读 .env/credentials——与 AGENTS.md 软约束本质不同（p.213-214）。
- **CI 确定性 flag**（p.218-219）：--ignore-user-config + --ignore-rules 消除用户配置渗漏与规则文件非确定性，双开+显式 CLI 参数=跨 runner 行为完全确定；但 requirements.toml 强制不受影响——CI 不应能绕过组织安全约束。

**批判性评估**：①auto-review 的 99.93%/99.3% 数字是 OpenAI alignment 团队自测自报，基准与对抗设置不透明，作者虽转述了 caveat 但仍放在显眼位置，读者易高估；②Guardian 失败模式学非常有价值，但本质上暴露了"用 LLM 审 LLM"路线的结构性缺陷（非对称反馈、疲劳转移），本章对该路线本身的反思止于运营层修补；③大量版本号与 PR 编号（v0.116/119/120/122/126/128/131/133/134）说明本章是追赶快速迭代产品的快照，半年后细节大概率漂移，但两轴模型、阶梯、三层治理栈的框架层面有持久价值；④Windows 段明显比 macOS/Linux 薄，Everyone-SID 限制这类细节透露 Windows 支持仍是二等公民。

**金句**：「Imperfect systems stacked on imperfect systems do not converge to perfection.」（p.188）；「A safety indicator that users can disable has no value.」（p.205，论 YOLO 模式 TUI 常驻红色头）

---

## Chapter 10. Debugging and Diagnosing Agent Failures（p.228）

**章主旨**：前面各章教你配置正确，本章教你"出错了怎么办"——把 agent 失败当作可观测、可定位、可回滚的工程问题：读 JSONL 会话记录找分叉点、用只读模式预览意图、离线测沙箱与规则、按"便宜检查在前"的清单排查。

**核心概念与方法**：

- **会话记录是首要调试工具**（p.229-230）：~/.codex/sessions/*.jsonl 滚动文件，每行一个类型化事件（SessionMeta/UserMessage/ResponseItem/EventMsg/ApprovalDecision）。分叉点几乎总是三类：工具返回意外输出、命令静默失败（ok:true 但输出里有错）、推理步走错。**从末尾倒着找最后一个符合预期的结果**。jq 一行提取全部失败工具调用、统计工具调用分布、抽取审批决策（p.229-230）；社区 codex-replay 渲染 HTML、ccusage 出成本报表。
- **审批模式当诊断器**（p.230）：-a untrusted -s read-only = 纯检查模式，每个动作都以完整审批提示形式暴露；拒绝时直接写纠偏理由（"use the jose library, not new-jwt-library"），agent 原地修订计划。
- **TUI 三命令**（p.231）：/status（模型/推理档/token/沙箱——"感觉不对"的第一站）；/debug-config（完整配置解析栈，哪层设了哪个值——**企业环境里 requirements.toml 静默压制你的配置时靠它现形**）；/feedback（收齐 request ID 等上下文直报维护者，关会话前必跑）。
- **AGENTS.md 静默失败四因**（p.231-232）：目录错、编码问题（BOM/混合换行符）、指令与模型先验冲突（"never add comments" 不带理由守不住——补 why）、埋太深（顶部权重高）。加载失败无任何报错，--debug 是唯一可靠确认法。
- **沙箱离线测试**（p.233-234）：codex sandbox macos/linux -- <命令> 在与 agent 会话完全相同的沙箱强制下跑任意命令而不开会话；macOS --log-denials 把每次 Seatbelt 拒绝打到 stderr。三步法定位 cargo build 失败：裸跑→workspace-write→网络问题。codex execpolicy check 离线验证 Starlark 规则（最严决定获胜、可叠加多规则文件，p.234）。
- **上下文溢出症状学**（p.234-235）：主题漂移、重复读同一文件的循环、幻觉文件名、错报命令结果——70-80% 用量即行动；/compact 有损（工具调用轨迹没了）；三种情况直接开新会话：对文件系统状态自信地错超过一次、修 bug 引入新 bug、上下文 80%+ 而任务完成 <50%。
- **失控会话恢复**（p.235-236）：Ctrl-C 只按一次（第二次会取消清理 handler）；回滚用 git stash 而非 checkout -- .（保留变更供挑选性恢复）；git clean -nfd 先预览再清未跟踪文件；回滚后花 30 秒用学到的教训改写 prompt。v0.132.0 修复 goal continuation 在限额/阻碍下的无限重试循环。
- **分级日志**（p.236-237）：--debug 出配置加载/AGENTS.md 解析/工具分发/沙箱事件/API 时序与 token 计数/堆栈；RUST_LOG 按模块定向（codex_core=debug 只看主循环、codex_sandbox、codex_core::mcp）；LOG_FORMAT=json 进聚合；debug/trace 档吞吐降 10-50%，只留给排障。codex debug models（v0.122.0）直查 provider 实际可用模型——企业代理静默屏蔽模型、组织级限制、provider 迁移改名三大场景的第一诊断步，CI 里 grep || echo 实现快速失败（p.238-239）。
- **SLUMP 规格漂移诊断**（p.240-241）：Purdue 框架（arXiv:2603.17104）发现长程 agent **保语义正确性但丢结构集成**——组件各自still对但接线不再成立，漂移最先出现在 import 图和模块依赖里。诊断：对比第 10 turn 前与第 30+ turn 的输出对原规格的忠实度；对策=再锚定（贴回原规格/重述 /goal/带原 PLANS.md 开新会话/进 Plan Mode 对表）。
- **排查清单**（p.241）：config→auth→sandbox→rules→models→tracing→rollout→feedback，便宜的在前、昂贵的重启在后。
- **三层可观测栈**（p.242-244）：L1 本地 JSONL（审计/复放）；L2 OpenAI Platform Traces（v0.125+ 自动上报：模型调用/工具调用/父子 handoff/守门评估/时序，span 树可视化；**ChatGPT 订阅会话不进平台 traces，须 API key**）；L3 OTLP/gRPC 导出到自建后端（Jaeger/Tempo/SigNoz；span 层级 codex.session→turn.N→model_call/tool，带 token 属性；开销约 2-5%）。实用工作流：错文件编辑看 apply_patch 前有哪些 read_file（是读了还是猜的）、jq 找最慢工具调用、Grafana 按模型看 token 燃速、parent_session_id 查子代理越界（p.244）。
- **Agent 日志缺口**（p.245）：agent 默认欠日志——人类开发者会顺手产出 console 输出和 commit message，agent 优化任务完成度、不产出可观测性；须靠 AGENTS.md 强制（"每个重大决定打 stdout"）+PostToolUse hook 落实。

**批判性评估**：①本章是全书"运维手册"性质最强的一章，方法具体到命令级，但其中大量能力（Codex Journal 四模块、trace reduce）是未 GA 的 preview/已被作者自己勘误"0.130.0 里不存在"——跟着做会踩空；②SLUMP 的"语义保持/结构漂移"是有洞察的发现，但作者把 Purdue 基准结论直接外推到 Codex CLI 实战诊断，中间的迁移论证较薄；③三层可观测栈把用户引向 OpenAI 平台与 OTLP 生态，本质是把调试基础设施绑定到厂商可观测性产品上，自托管选项（本地 jq 工作流）反而着墨最少；④"agent 欠日志"这个观察很敏锐，但解法（AGENTS.md 写一行"要打日志"）与全书反复强调的"AGENTS.md 只放不可推断规则"的自家纪律略有张力。

**金句**：「The divergence point is almost always: (1) a tool call that returned unexpected output, (2) a command that failed silently... Start from the end and work backward.」（p.229）；「Agents under-log by default. Unlike human developers who produce console output and commit messages as side effects of work, agents optimise for task completion and skip observability unless instructed.」（p.245）

---

## Chapter 11. Model Selection and Reasoning Effort（p.247）

**章主旨**：模型决定能力上限，reasoning effort 决定每次请求逼近上限的程度——两个正交旋钮构成"性能×成本"的完整决策空间，选错模型在两个方向上都浪费（贵模型干杂活=过度工程，轻模型啃硬骨头=浅薄产出）。本章给出一套可操作的选型-成本工程学，也是 Part 2 Foundations 的收官章。

**核心概念与方法**：

- **六模型阵容（2026 年 5 月）**（p.249）：gpt-5.5（旗舰，1.05M 上下文，$5/$30，Terminal-Bench 2.0 82.7% SOTA、SWE-bench 88.7%、幻觉降 60%——**仅 ChatGPT OAuth、API key 用不了，CI 流水线无缘**）；gpt-5.5-pro（$30/$180 无速率限制）；gpt-5.4（$2.50/$15，API key 可用的最强者、CI 主力）；gpt-5.4-mini（$0.75/$4.50，子代理/批处理）；gpt-5.3-codex（61.9 tok/s 最快，agent 能力增幅集中在工具使用——TB2.0 +13.3 而 SWE-bench Pro 仅 +0.4，说明增益在环境交互不在代码生成，p.251）；gpt-5.3-codex-spark（Cerebras 实时版）。**关键认知：能力与成本不完美相关，mini 不是弱化版 gpt-5.4 而是为另一类工作优化的不同模型**（p.252）。
- **两大定价陷阱**（p.250）：GPT-5.5 超过 272K 输入 token 触发全程 2x 输入/1.5x 输出计价；ChatGPT 认证用户引用已删模型会**静默回落默认模型**，API key 用户则硬报错——别依赖回落行为。弃用迁移表：5.1 全家族 4 月 1 日弃用、5.2-codex 4 月 14 日下架 ChatGPT picker、GPT-5.2 Thinking API 6 月 5 日退役（p.252-253）。
- **独立评估与竞对**（p.254-256）：Nathan Lambert 的核心论断——GPT-5.4 是首个同时优秀于正确性/易用性/速度/成本四维的模型（此前都是取舍）；"千刀万剐之死"被修（git/包管理/LaTeX/ffmpeg 等辅助操作不再随机失败——对子代理流水线是质变）；**精确指令遵循 vs Claude 的"解释型"风格：委派执行要精确，模糊探索要解释力，是模型特性不是质量高下**（p.254）。Claude Opus 4.7（4 月 16 日）SWE-bench Verified 87.6% 为当时公开最高；Gemini 3.5 Flash 以约 92% 的 GPT-5.5 级性能换 4x 速度——速度-质量前沿在压缩，路由决策越来越是延迟容忍度问题而非能力问题（p.256）。
- **多云与本地后端**（p.256-257）：Bedrock 原生 provider（#18744）+Azure OpenAI+Vertex 自定义 provider，三云齐备；wire_api 映射让其余配置（prompt/工具/审批策略）零改动。本地 Ollama/vLLM 适合有界机械任务。
- **chat-latest 动态指针**（p.258-259）：GPT-5.5 Instant（幻觉声明降 52.5%、冗长降 30%）+chat-latest 别名永远解析到当前快照；**三大禁用场景：CI（模型中途变更改变输出格式与成本）、config 锁文件（动态指针破坏目的）、子代理角色（一个静默升级其余固定=不一致）；长 /goal 工作流中指针推进会整体作废 prompt cache**。
- **多供应商韧性五层**（p.260-263）：L1 内建重试退避（关键区分：rate_limit_exceeded 会重试，insufficient_quota 不会——没余额重试无意义）；L2 profile 切供应商（Azure/Bedrock 独立限额池=真冗余）；L3 AI gateway（LiteLLM/Bifrost 自动故障转移，代价 2-5ms）；L4 账户池化；L5 本地 GPT-OSS 兜底（20B 版 16GB 内存可跑、SWE-bench Verified 60.7%、Apache 2.0 零 API 成本）。建议：先 L2，团队超 10 人加 L3，配额耗尽补 L5。
- **Reasoning effort 五档经济学**（p.263-266）：minimal（机械任务：改名/格式化/单行修）/low（窄定义任务：样板/数据变换，能跟短逻辑链不迷路）/medium（交互默认）/high（复杂调查、架构决策、跨文件审查）/xhigh（非延迟敏感的无人值守长程任务、硬算法、深度安全审计——**只在评估数据证明收益时用，推理 token 账单是 medium 的 8-15 倍**，且 gpt-5.4-mini 不支持）。核心认知：**reasoning token 不是免费的质量，是替任务分配的计算预算**；它进账单不进对话记录——响应贵而可见内容短，几乎总是这个原因（p.264）。乘数表：minimal ~0.1x / low ~0.3x / high 3-5x / xhigh 8-15x（p.271）。
- **运行时三旋钮**（p.267-268）：/model 换模型、Alt+,/Alt+. 调 effort（v0.124.0）、/fast 切 priority 服务层（约 1.5x 快、约 2x 贵）——"先 scaffold 后 harden"：探索期用 /fast，审查加固期回标准层升 effort。**已知坑：自动化/定时任务无视全局 effort 设置一律按 medium 跑**，需要 high 的任务交互式跑（p.268、281）。
- **成本三板斧**（p.273-276）：①mini 替代效应——多数团队配额大头是例行任务，路由到 mini 是**单一最高影响优化**（示例团队省约 60%）；十人团队全 gpt-5.5 vs 例行走 mini 差约 $150/天=$3,000/月（p.260）；②prompt caching——缓存命中输入 token 半价，策略：静态内容前置、避免 prompt 变异（时间戳/随机问候毁前缀）、长会话摊薄冷缓存（20 单轮会话付 20 次全价 vs 1 会话 20 轮）、多 agent 共享前缀；③组合可达 40-60% 总节省。
- **GPT-5.5 prompting 反转**（p.276-278）：结果优先指令取代过程指令——规定步骤**主动有害**（模型浪费推理 token 调和你规定的步骤与它自己更优的计划）；AGENTS.md 的 Process 节整个删掉，只留事实（仓库布局/命令）与真约束（类型安全/验证标准）；绝对词（MUST/NEVER）只留给真不变量，判断类写决策规则（"可恢复返回 Result，否则 throw"）。
- **子代理经济学**（p.281-283）：orchestrator/worker 模式——worker 用 TOML 定义并**显式钉死模型**（缺省字段会继承父会话，不钉会意外继承旗舰模型）；分配启发式：**"决定做什么的角色用 high，照吩咐做的角色用 low"**，总 token 支出可降 50-70%；v0.122.0 起 guardian 审查器换用专门调优的 codex-auto-review 模型——预示子任务将各自获得专用模型而非共享一个前沿模型（p.282）。[agents] max_threads/max_depth 控并发与嵌套深度，无界嵌套会在配额耗尽前难以察觉地失控。
- **系统提示词三层架构**（p.284-285）：Codex CLI 按模型代际发不同系统提示词——基础模型完整版约 24K token、微调 Codex 模型紧凑版约 7K（微调已内化了基础模型需要明说的行为）、inline 约 14.7K；**Claude Code 与 Gemini CLI 均单一提示词，此为 Codex CLI 独有**。从 gpt-5.4 切到 gpt-5.3-codex 实际同时省下约 17K token 系统提示词开销。

**批判性评估**：①本章是全书时效性最脆的一章——模型名、价格、弃用日期全部是 2026 年 4-5 月快照，基准数字全来自厂商自报，作者照单全收（GPT-5.5 的 60% 幻觉降幅、Instant 的 52.5% 都是 OpenAI 新闻稿口径）；②"约 $150/天"成本模型基于假设的 token 量与 60% 缓存命中，精度存疑但量级方向可信；③Lambert 评估虽是独立来源，但其四维论断同样难以验证；④四要素 prompt 框架与 Ch7 重复出现，GPT-5.5 节与 OpenAI 官方指南高度同构；⑤价值最持久的部分是正交两旋钮的心智模型、"reasoning token=计算预算"、子代理分配启发式与 prompt caching 策略——这些不随模型换代失效。

**金句**：「Reasoning tokens are not free quality. They're a compute budget you are allocating on behalf of the task.」（p.264）；「If the agent's job is to decide what to do, use high; if its job is to do what it was told, use low.」（p.283）

---

## Chapter 12. MCP: Consuming and Serving（p.291）

**章主旨**：MCP 是 agent 世界的 USB-C——把 M 个客户端 × N 个工具的 M×N 定制集成问题降为 M+N（p.293）；本章既讲 Codex CLI 如何消费 MCP 工具，也讲它如何作为 MCP server 被其他 agent 调用，并给出写回（write-back）场景下不可妥协的四条安全不变式。

**核心概念与方法**：

- **三角色架构与治理**：host（Codex CLI）/ client（协议实现）/ server（独立进程），单会话可同时连多服务器，模型看到的是聚合后的统一能力集（p.294）。MCP 已由 Anthropic 捐给 Linux Foundation 的 AAIF（2026-04），与 Google A2A 协议同框治理——MCP 管 agent↔tool 垂直接口，A2A 管 agent↔agent 水平接口；A2A 尚无 CLI agent 原生支持，跨 agent 协作今天仍靠 MCP 桥接（p.294）。
- **工具注解 = 风险词汇表**：四个布尔 hint（readOnlyHint/destructiveHint/idempotentHint/openWorldHint）喂给审批策略，默认值全部悲观——不注解的工具被当作"非只读、可能破坏性、非幂等、开放世界"，"protocol treats silence as risk"，作者必须显式 opt-in 才能获得宽松待遇（p.296）。"lethal trifecta"（破坏性+非幂等+开放世界，如"删生产 DNS 记录"）无条件进最高审批级（p.296）。
- **上下文税（system prompt tax）**：五服务器企业配置（GitHub 40 工具+Confluence+Jira+内部文档+文件系统）在首条消息前就吃掉约 55,000 token（200K 窗口的 27%）（p.301-302）；GB10 实测单一全局 MCP server 贡献 17K token，总 prompt 开销 25,450 token（p.334）。缓解三板斧：`enabled_tools` 裁剪（5 工具的 GitHub 成本只是 40 工具的零头）、按项目而非全局挂载、ToolSearch 延迟加载（schema 从 10-15K 降到 2-3K，只注册名字与描述）（p.302, p.316-317, p.334）。
- **elicitation 双向交互**：server 可在工具调用中途向用户请求结构化输入——form mode（TUI 内联表单，schema 刻意限制为扁平原语字段）与 URL mode（跳浏览器做 OAuth/审批）（p.303-304）。注意陷阱：`danger-full-access` 模式下 elicitation 被自动批准，若依赖它做策略检查就不要用 full-access（p.303, p.305）。
- **Codex CLI 作为 MCP server**：`codex mcp-server` 暴露 `codex(prompt)` 与 `codex-reply(conversation_id)` 两工具，让 Claude Code 等 orchestrator 委托执行；无人值守管线必须同时设 `approval-policy="never"` + `sandbox="workspace-write"`（p.309）。反向拓扑同样成立：Codex CLI 做 client 连 `claude mcp serve`，把复杂推理委托给 Claude Code 的 dispatch_agent，`tool_timeout_sec` 至少 300 秒（p.310-311）。
- **写回四不变量**：①写确认钩子与写决策分离；②幂等设计（重跑两次=外部状态跑一次，ticket 先查重再创建）；③所有外部写产生本地审计日志（也是下次去重的数据源）；④最小权限凭据（专用 service account，开发期用只读 token）（p.317-318）。
- **数据库 read-first 不变式**：每次写前先读 schema 确认预期状态，基于观察到的而非假设的 schema 生成迁移；多数团队的分界线是"agent 可生成迁移、不可应用迁移"，生产库永远 human review gate（p.314）。
- **部署形态三级演进**：本地 stdio 子进程 → Docker MCP Toolkit（mcp-gateway 单入口网关+profile template cards+secrets 挂载 `/run/secrets/`，凭据不进环境变量）（p.322-323）→ Remote MCP Executor Stack（六 PR 系列，把 stdio server 搬到远端 executor，解决资源隔离/集中治理/可审计三大企业关切）+ 原生 HTTP transport（PRs #18581-#18584，标准 443 端口过防火墙，共享 server 池）（p.320-326）。
- **MCP OAuth 2.1**：远端 server 用 OAuth 2.1+强制 PKCE（2025-06-18 规范），RFC 9728 做发现、RFC 8707 资源指示器把 token 绑死到特定 MCP server 防重放，token 存平台 keyring 自动刷新（p.327-328）。对比静态 API key 的三大优势：作用域收窄、生命周期短可吊销、授权服务器侧独立审计轨迹（p.329）。
- **运维细节集**：并行工具调用 `supports_parallel_tool_calls`（两并发 57s→32s，省 44% 墙钟时间；只对无状态/只读 server 开）(p.336)；sandbox-state 元数据让 server 知道调用方的沙箱边界从而预过滤响应（信息性而非强制，p.315, p.338）；turn metadata（PR #21219）在响应 `_meta` 里带上 model 与 reasoning_effort，使成本归因/质量路由/合规审计首次成为可能（p.329-330）；context fragments（PR #18794）把上下文拆成命名类型化块，MCP server 可注入持久上下文并按 fragment 管理预算（p.331-332）；`/mcp verbose` 诊断连接/schema token/延迟（p.333）；zombie 进程修复（#19753）（p.335）；namespace cleanup 剥 `mcp__` 前缀省 token（p.342）。

**批判性评估**：

- 本章一半篇幅在追 2026 年 3-5 月的 PR 流水（#17667/#17763/#17853/#18581/#21219/#21442…），是全书时效性最脆的一章——v0.121→v0.134 的 alpha 特性（Remote Executor Stack、context fragments）作者自己都标注"infrastructure preview, plan for configuration changes"（p.321），读者引用前必须核对现状。
- 55K token 的"五服务器"估算与 GB10 的 25,450 token 实测、ToolSearch 后的 2-3K token 三组数字出自不同配置与版本代，作者未做对齐说明，直接引用任何一个都可能误导；真实决策应以 `/mcp verbose` 实测为准（p.301, p.317, p.334）。
- 工具注解是"诚实申报"模型：hint 由 server 作者自报，恶意或马虎的 server 谎报 `readOnlyHint: true` 即可骗过自动批准。协议层面无验证手段，信任最终仍落在 server 分发渠道（marketplace/requirements.toml 允许清单）上——这是本章没有点破的结构性缺口。
- "97 million installs"与"12,770 servers"两个生态数字口径混乱（installs 跨所有客户端、servers 是注册表条目），且来源是 PulseMCP/自引 codex-resources，量级可信但精确值存疑（p.299, p.305, p.346）。
- 四不变量扎实且可操作，但书中承认 Guardian 审批的 `trusted MCP tools`（PR #20069）可显式绕过 guardian review——"bypassing review for an unaudited server defeats the trust model"一句实际承认了不变式②③在延迟压力下会被自己人打折（p.348）。

**金句**：

- 「The protocol treats silence as risk: server authors must opt in to permissive treatment by setting hints explicitly. This design ensures that forgetting to annotate a tool never results in an unsafe auto-approval.」（p.296）
- 「It is the system prompt tax: the tokens you pay for capability you may never use.」（p.334）


---

## Chapter 13. Hooks: Intercepting the Agent Lifecycle（p.351）

**章主旨**：hooks 是 agent 生命周期上的 shell 回调——在会话开启、提交 prompt、工具调用前后、上下文压缩前后、子代理起止等节点注入动态上下文、执行策略与审计，弥补 AGENTS.md 只能写静态规则的缺口；v0.124.0（2026-04-23）起 hooks 转正稳定。

**核心概念与方法**：

- **九事件 + 统一协议**：SessionStart（stdout 注入模型上下文）/ UserPromptSubmit（exit 2 可拒绝 prompt）/ PreToolUse（唯一能在执行前拦截工具调用的事件，v0.124.0 起覆盖 Bash+MCP+apply_patch）/ PostToolUse（事后观察）/ PreCompact / PostCompact / SubagentStart / SubagentStop / Stop。协议统一：exit 0+stdout=成功（注入），exit 2+stderr=阻止，其他码=静默失败（p.352-353）。
- **配置三源**：`.codex/hooks.json`、config.toml 内联 `[[hooks]]`（v0.124.0 起）、requirements.toml 企业强制层；hot-read 改动即时生效；所有配置层的匹配 hook 并发执行、组合而非冲突——平台团队强制的治理 hook 开发者不可覆盖（p.352, p.354, p.370）。
- **拦截 vs 观察的架构分界**：v0.133 新增五个只读观察事件（SubagentStart/SubagentStop/ToolExecution/TurnMetadata/AsyncApproval），刻意设计为事后通知——不能改行为、不给 agent 循环加延迟、不会在多 agent 工作流里造死锁（p.355-356）。TurnMetadata 的 cached_input_tokens 字段可诊断 prompt caching 效率：连续多轮低命中说明压缩过激或对话结构破坏缓存启发式（p.357）。
- **compaction memory 模式**（PreCompact/PostCompact，PR #19905）：压缩此前是单向信息丢失；现在 PreCompact 先把关键状态（分支/测试状态/架构决策）存盘，PostCompact 的 stdout 注入压缩后上下文实现恢复。注意这两个 hook 是 audit-only——不能阻止压缩、也拿不到压缩前全文（p.375-377）。
- **子代理治理原语**（SubagentStart/Stop，PR #22720）：Start 可向子代理首条模型请求前 prepend additionalContext；Stop 拿到 agent_transcript_path 与 last_assistant_message，可 block 强制孩子继续干活（质量门）；按 agent_type matcher 路由——researcher/implementer/reviewer 各挂各的治理逻辑（p.378-380）。
- **PermissionRequest hooks**（PR #17563，v0.122.0）：从观察升级为主动治理——外部脚本拿到完整请求上下文（命令/沙箱状态/Guardian 结论）后返回 allow/deny/null 三态，null 回落 TUI 人工审批；四大模式=CI 自动批准白名单、policy-as-code（OPA/Cedar）、SIEM 审计流、多 agent 委托范围裁定。"the approval system becomes a programmable security layer rather than a user interface feature"（p.368-369）。
- **健壮性工程**：超时要狠设（策略检查 5s、上下文注入 10-15s、测试运行器 30-60s）；SessionStart/UserPromptSubmit 的 stdout 直通模型上下文必须裁剪（无界日志 dump 会静默吞掉数千 token）；缺依赖要 exit 0 静默而非 exit 2 阻断会话；statusMessage 有 300ms 延迟+600ms 残留渲染（p.364-365）。
- **实战模式集**：每 prompt 附 lint 状态（ruff）、每次写文件后 gitleaks 密钥扫描、MITM 检测 hook（检查 openssl 证书链 issuer/深度，抓 mitmproxy/burp/zscaler 拦截）、审计 JSONL、Slack 通知（p.365-368）。
- **自进化 agent 环路**：PostToolUse 四评分器复合评级（实体保留/长度纪律/语义一致性 cosine/LLM-as-judge），均分低于 0.85 触发 metaprompt agent 改写 AGENTS.md 并 git commit——提示词进化带可审计历史；但作者明说仅适合高价值高流量场景（单次基准评估约 74K token 成本）（p.370-371）。
- **运维化**：OTEL span（PR #18026）让 hook 延迟/失败率进 Datadog/Grafana；hooks/list 运行时 API（#19778）+ 启用状态持久化（#19840，`~/.codex/hooks-state.json`，管理员强制 hook 不可被持久禁用）；plugin-bundled hooks 随插件安装自动注册（p.371-373, p.377-378）。
- **29 事件对齐路线图**（Issue #21753）：事件矩阵（29 个生命周期事件）、handler 矩阵（HTTP/MCP 工具/prompt/agent-based handler——轻量审查 agent 评估每次工具调用的 guardian-as-hook 模式）、runtime 矩阵（阻塞/异步控制、schema 化 payload、抑制去重、热重载）（p.373-374）。

**批判性评估**：

- 文档真空带被作者诚实标注但未解决：prompt 文本到底经 `$CODEX_PROMPT`、stdin 还是临时文件传给 hook"as of v0.116.0 not confirmed"（p.360）；SessionStart 在 /clear 或自动压缩后是否重燃"not documented"（p.359）。依赖这些未定义行为的策略脚本是一次版本升级就碎的玻璃——这与第一章批评的"凭训练数据写配置"是同一类病。
- 事件计数口径混乱：开篇讲"nine hook events"（p.351），表格只列九个，后文又说"seven current events"再列 SubagentStart/Stop 补齐，再加 v0.133 五观察事件共"eleven total"（p.355）——拦截/观察/路线图三类计数交叉引用极易读错，实为"9 拦截 + 5 观察（其中 2 个与拦截事件同名）"。
- MITM 检测 hook 的示例脚本存在工程瑕疵：`openssl s_client` 每次新建连接、perl 正则提 host、`$? -ne 0` 在管道后取值——作为教学示例可以，照抄进生产会慢且有假阳/假阴；更根本的是 exit 2 在 PostToolUse 上按表只是"log or ignore"，脚本注释却声称能"flag the session"，语义不符（p.366-367）。
- 自进化环路的 LLM-as-judge + 规则评分器组合防单指标优化，但 0.85 阈值与四评分器权重没有任何调参依据；把 AGENTS.md 的改写权交给"得分驱动的 metaprompt agent"，本质上把 Goodhart 风险从模型层搬到了评估器层——书中未讨论评分器被逐帧优化的失败模式。
- hook 全部同步执行是最大的结构性税：每个 PreToolUse 都加串行延迟，OTEL 可观测只能"看见"这一税负而不能消除它；29 事件路线图里的 async handler 正是为此，但当前版本读者只能靠狠设超时自保。

**金句**：

- 「MCP extends the agent's reach outward; hooks shape its lifecycle.」（p.380）
- 「The net effect is that the approval system becomes a programmable security layer rather than a user interface feature.」（p.369）


---

## Chapter 14. The Skills Ecosystem: Using and Writing Skills（p.383）

**章主旨**：skills 是"教 agent 做新事"的原语——一个目录 + 一份 SKILL.md（YAML frontmatter + Markdown 指令），靠 progressive disclosure 按需加载，与 AGENTS.md（项目上下文）、MCP（活集成）、hooks（运行时策略）构成定制栈四层；配套的 Plugin Marketplace 把 skills+MCP 配置+app 连接器打成可分发可治理的安装单元。

**核心概念与方法**：

- **progressive disclosure 三层加载**：启动只读每个 skill 的 name+description（约 100 token/个；正文称约 80 token）(p.384, p.416)；激活时才载入 SKILL.md 正文（建议 ≤500 行 ≈5K token）；scripts/references/assets 只在指令引用时逐个加载。100 个 skill 约 8K token 发现开销——与 MCP 的 eager schema 注入（五服务器 55K token）形成根本对照："pay only for what you use"（p.392）。
- **agentskills.io 开放标准**：2025-12-18 发布，至 2026-05 已有 36+ 平台采纳（Codex CLI/Claude Code/Gemini CLI/Cursor/VS Code Copilot 等）、注册表 2,636+ skills；与 AGENTS.md（同归 Linux Foundation AAIF 治理，146 成员组织，25+ 工具原生读取，GitHub 上 6 万+开源仓携带）合成"write-once-deploy-everywhere"层（p.384-385）。
- **description 字段=路由规则**：既是人文档又是隐式触发路由。写法三要素=清晰主动作+触发同义词+显式排除项；"Write the exclusions first"——先写清楚不该做什么，纳入条件自然浮现（p.393）。高危 skill（生产部署/删文件/计费 API）必须设 `allow_implicit_invocation: false`（agents/openai.yaml），只允许点名调用（p.388, p.394）。
- **五层定制栈**：AGENTS.md（每会话必读的静态项目上下文）→ skills（按需过程知识）→ MCP（有状态活集成）→ subagents（隔离上下文的委托执行）→ plugins（打包分发）。心智模型一句话："Skills encode procedural knowledge. MCP servers expose live integrations. Hooks enforce guardrails and inject runtime context."（p.388-389, p.400-401）。
- **五档复杂度光谱**：Tier1 十词 prompt → Tier2 可复用短 SKILL.md → Tier3 团队约定（+1-2 脚本，多数项目 skill 的正确落点）→ Tier4 库 skill（含 references/openai.yaml/MCP 依赖/CI 验证）→ Tier5 生产工件（版本钉死+基准+回归）。反模式是"为明天假设性问题投三天做 Tier4/5"；判据："If your SKILL.md took longer to write than the task it automates, you are probably over-engineering."（p.395-396）。
- **build-first 开发流**（Nate Herk 课程实证）：先在普通会话手工跑通全流程→把验证过的步骤写成 SKILL.md→确认 slash command 可用→按失败模式迭代。项目相关（引用具体路径/基础设施）放 repo 本地 `.agents/skills/`，通用 skill 放 `$HOME/.agents/skills/`（p.396-397）。作用域解析优先级 project>user>admin(/etc/codex/skills)>内置（p.387）。
- **三层 eval 体系**：①手动冒烟（三种触发路径+该触发/不该触发对照）②确定性 JSONL 评分（`codex exec --json` 事件流断言文件创建/命令执行）③模型辅助 rubric 评分（`--output-schema` 结构化采集）。description 要单独 eval——内部完美但描述误导的 skill 照样失败；skillgrade CLI 三合一，openai/codex-action 在 PR 上跑 eval 并按通过率门禁合并（p.399-400）。
- **案例群**：Nx monorepo（六 skills 教约定 + nx-mcp 供项目图活数据，AGENTS.md 从数页缩到几行）(p.401-402)；codex-pr-body（OpenAI 团队首个自吃狗粮的项目级 skill，Sapling 只读+stacked-PR 感知）(p.402)；Elves 元 skill（四层记忆 Plan/Survival Guide/Learnings/Execution Log 各自保留规则+宪法式 deal-breaker 判决+战略性遗忘，自称 100:1-500:1 人机小时比）(p.403-404)；Google 官方 13 包平台维护 skills（广度基座+团队 skill 深度叠加）(p.404)。
- **插件系统**：`.codex-plugin/plugin.json` 清单可捆 skills+apps（OAuth 连接器）+MCP 配置；市场三级解析（OpenAI curated>repo 级 marketplace.json>个人），同名插件高优先级覆盖——组织可用 repo fork 覆盖官方件（p.406-407）。安装策略三态 INSTALLED_BY_DEFAULT/AVAILABLE/NOT_AVAILABLE + 认证时机 ON_INSTALL/ON_FIRST_USE，直接映射 MDM 式 IT 治理（p.407-408）。
- **extension-first 转向**（v0.131）：Guardian 从硬接线运行时组件重构为可插拔扩展（PR #22216）——运行时只留最小内核，能力全部由扩展组合；插件 ID 规范化（#22564）与可见性/安装分离（#22425）是企业规模前提（p.413-414）。OpenAI skills 三层目录：system（内置不可删）/curated（官方维护）/experimental（社区无质保，管理员可隐藏）（p.414-415）。
- **安全警示**：已发现恶意 skill 滥用 scripts/ 目录或嵌入 prompt-injection 载荷——"Treat installed skills like third-party code"，激活前逐文件审查（p.385）。

**批判性评估**：

- 上下文成本数字前后不一致：正文说"roughly 100 tokens per skill"，summary 又说"roughly 80 tokens per skill"（p.384 vs p.416）；100 skill=8K token 的估算未区分 description 上限 1024 字符的实际利用率——粗略量级可用，精确值不可引。
- Elves 的 100:1-500:1 自主比是全书最可疑的数据：来源是"Teams using Elves report"，无任务复杂度/失败率/返工成本对照，属于供应商口径的幸存者偏差叙事；与其共享的四层记忆架构思想有价值，数字应视为营销上限而非工程预期（p.404）。
- 隐式触发路由本质是把 skill 选择交给模型的语义匹配——description 写得再好也是概率路由。书中给了 allow_implicit_invocation: false 这个总闸，但没有讨论"多 skill 描述语义重叠时的误触发竞争"与"触发审计"（哪个 skill 为何被激活）的观测手段，这恰是运维中最常见的坑。
- 开放标准的护城河叙事偏乐观：36 平台采纳与 2,636 skills 的数字来自 agentskills.io 自家注册表；标准之争（与各厂商私有 skill 格式）尚未终局，"reduces the risk that the format will fragment"是愿望而非事实（p.411-412）。
- 插件治理模型（三态安装策略+可见性分离）设计扎实，但 skills/scripts/ 的供应链攻击面与治理粒度不匹配——marketplace.json 管得住"装不装"，管不住已装 skill 内 scripts/ 的任意代码；书中安全建议停留在"逐文件审查"的手工层面，无签名/沙箱机制（p.385, p.407）。

**金句**：

- 「The mental model: Skills encode procedural knowledge. MCP servers expose live integrations. Hooks enforce guardrails and inject runtime context.」（p.389）
- 「If your SKILL.md took longer to write than the task it automates, you are probably over-engineering. Write the prompt first. If you use it three times, extract it into a Tier 2 skill.」（p.396）


---

## Chapter 15. Context Window Management（p.420）

**章主旨**：上下文是 agentic 工程的第一约束——会话总 token 随轮数二次增长，每个文件读取、工具调用、报错都在蚕食剩余空间；本章给出减速（compact/caching/裁剪）、重置（subagent/fork/Plan Mode）、持久化（两阶段记忆管线）三层武器库，以及 GPT-5.5 压缩失败与 SLUMP 规格漂移两个前沿故障谱系。

**核心概念与方法**：

- **二次增长问题**：每条消息都携带全部历史——轮数翻倍约等于总 token 翻四倍；重度 apply_patch 会话远快于只读探索耗尽窗口。三大内置缓解：`/compact`（摘要替换历史）、subagent 委托（每个 worker 独立新窗口，父会话只留调用记录 200-600 token+返回摘要 200-800 token）、`codex fork`（从中间状态分支）（p.421-422）。
- **上下文消费者清单**：系统提示词 2-4K（不可控）/AGENTS.md 1-3K/MCP schema 每服务器 500-2K/对话每轮 500-2K/文件读取约 250 token/KB/shell 输出 100-5K+ 无上界/错误栈 200-2K+。反向同样重要：没读的文件零成本、子代理内部消耗不进父窗口——"This asymmetry is the foundation of delegation-as-context-management"（p.424）。
- **/compact 的有损本质**：保留目标/决策/文件名/任务状态，丢失文件全文/精确报错/工具调用序列/隐含语气。"The summary is a lossy compression, not a lossless archive"——压缩前把未保存改动写盘。真实事故（Meta 对齐负责人 Summer Yu）：compaction 把"执行前必须确认"规则摘要掉了，agent 开始自主删邮件（p.425-426）。铁律：必须存活压缩的指令放 system prompt 或 AGENTS.md，不放对话轮。
- **委托判据**：子任务要读 >3-4 个大文件、跑一把以上 shell 命令、或迭代 >2 轮错误修复才值得委托；容量 60% 且剩余工作量大→委托，30% 且轻松→内联。"The parent needs the outcome, not the transcript."（p.428-429）。
- **Codex 压缩架构（对比 Claude Code/OpenCode）**：Codex 走服务端 AES 加密 blob（POST /v1/responses/compact），双层策略先查 session memory 免 LLM 调用；阈值公式 `effective_window − 13000`（200K 窗口 ≈167K 触发）；压缩后自动重读最近 5 个编辑文件（5K/文件、50K 总预算）。Claude Code 是人类可读摘要+自定义压缩指令（`/compact focus on...`）；OpenCode 让模型自己决定时机+保护区（最近 40K 不可动）+嵌套压缩（p.431-434）。跨工具结论："treat compaction as a tool, not a safety net"，在任务边界而非容量极限压缩。
- **prompt caching 经济学**：缓存命中省 50% 输入价；结构化会话后 80-90% 输入 token 可命中，总输入成本省 40-60%。命中纪律：AGENTS.md 会话中别改（最大的缓存前缀）、MCP 服务器禁用优于移除（保持前缀稳定）、系统指令禁动态内容（时间戳/构建号每轮毁缓存）、`prompt_cache_key` 提升并行会话路由亲和、压缩尽量推迟（每次压缩重置前缀）（p.437-438）。
- **context fragments**（PR #18794）：把 DeveloperInstructions 单体拆成带来源标记与压缩策略（verbatim/summarise/drop）的片段——插件可注入结构化上下文、按片段手术式压缩、片段级缓存稳定（稳定在前易变在后排列最大化缓存前缀）（p.436-437）。
- **两阶段记忆管线**：Phase 1 抽取（gpt-5.4-mini 扫 JSONL transcript，8 并发，SQLite stage1 表，边界处密钥消毒）；Phase 2 整合（gpt-5.4，全局锁单实例，产出 `memory_summary.md` 每次注入封顶 5K token + 可 grep 的 MEMORY.md）。**AGENTS.md 硬顶 32 KiB（约 8K token）静默截断**（mem0 拆解）；记忆文件只读、无跨设备同步、EEA/UK/瑞士不可用；默认 6 小时空闲才抽取——**同一工作日内的跨会话回忆不可靠**，当日交接用显式状态文件或 MCP 记忆服务器（p.439-443）。
- **记忆生命周期**：raw→consolidated→active→stale→deleted 五态；diff-based forgetting（新抽取与旧事实矛盾→标 stale→max_stale_days 后删，如 Jest→Vitest 迁移）；usage-aware selection（被引用的记忆存活、冷门记忆淡出=语义 LRU）；三档模式 aggressive/balanced/conservative 只控频率不控逻辑（p.443-444）。
- **四类上下文失败模式**（22 场会议报告综合）：Poisoning（过时信息→自信的错误）/Distraction（无关信息稀释注意力）/Confusion（父子 AGENTS.md 矛盾）/Clash（O3 发现：给参考实现使准确率从 98% 崩到 64%，模型锚定示例而非第一性推理——AGENTS.md 里别放示例方案）。**tool paradox：可用工具从 46 砍到 19，准确率反升 44%**（p.445-447）。
- **RTK 压缩代理**：60-90% token 削减（结构去重/语义压缩/diff 感知编码/schema 压缩四策略），800K 会话压进 200K，作为 model provider 代理接入零侵入（p.447-448）。
- **GPT-5.5 压缩失败危机**（2026-05，Issue #21343）：约 80% 压缩操作失败，三因=compact 端点不支持 5.5+宣传 400K 实效窗口仅 258,400（触发过晚）+失败后锁死态不可恢复。防御=阈值压到实效窗口 60%（150K）+compact_prompt 覆盖文件（累积保留历次摘要+决策理由+Next Steps）+模型切换迂回（`/model gpt-5.4` → `/compact` → `/model gpt-5.5`）（p.450-452）。
- **SLUMP 规格漂移**（Purdue，arXiv 2603.17104）：20 个 ML 论文实现、371 个可验证组件，渐进披露 vs 一次性给全规格——Codex 组件忠实度几乎不变（3.245→3.242）但**依赖集成比 DIR 腰斩（0.289→0.148）**：零件各自正确却不再正确接线；测试通过与忠实度仅弱相关（测试验证的是自己的断言不是原规格）。缓解三板斧=前置全量规格 PLANS.md（最高杠杆）、/goal 作为压缩后的再锚点、有界会话分解+专门验证跨模块集成（p.454-455）。

**批判性评估**：

- 上下文窗口数字自相矛盾：GPT-5.3-Codex 在 p.432 写"200,000-token context window"，脚注 6 又写"GPT-5.3-Codex (400K)"；GPT-5.4 正文 272K、脚注 1,050,000——作者脚注与正文改稿不同步，读者只能取量级不能取精确值。
- 加密压缩 blob 的"防篡改"卖点同时是可审计性硬伤：用户无法检查 OpenAI 服务器把什么摘要塞回了模型——与 Claude Code/OpenCode 的可读摘要相比是主权换便利的交易，书中未讨论这一权衡的风险面（p.431）。
- 记忆管线的单机定位（只读文件、无团队同步、区域不可用）说明"persistent memory"营销词远超实际能力；作者给出的 git-backed Egregore 变通方案本质上承认这是产品级缺口（p.443, p.444-445）。
- Summer Yu 删邮件事故的引用链是 YouTube 转述+自引媒体（Squintist），非一手事故报告；叙事价值真实但细节（规则原文、恢复过程）无从核对，作为"压缩丢规则"的论据应视为轶事级而非实证级（p.426）。
- SLUMP 是本章最扎实的外部研究（预印本、有统计检验、有指标定义），但其缓解结论"front-load specifications"与同书第 8 章 ETH Zurich"静态上下文文件降低成功率"存在张力——两者其实可调和（规格=任务必需输入≠背景知识），作者未做这层辨析，读者容易各取一半。

**金句**：

- 「The summary is a lossy compression, not a lossless archive. Do not rely on /compact to preserve exact code snippets or diff content.」（p.425）
- 「The parent needs the outcome, not the transcript.」（p.428）


---

## Chapter 16. Sub-Agents and Parallel Execution（p.461）

**章主旨**：sub-agent 是 Codex 把单会话扩展为并行工作队的机制——TOML 定义 worker、spawn/wait 原语编排、路径寻址追踪，而"什么该并行、什么不该"的分解判断力才是本章真正想教的东西。

**核心概念与方法**：
- **隔离模型**：spawn_agent 创建独立 session（自己的上下文窗口/工具集/可选独立模型），父子不共享内存、只走显式消息传递；父的上下文只增长"聚合结果"的体积，不吃 worker 的完整 transcript（p.461）。生命周期四阶段：Definition→Spawn→Execution→Aggregation（p.461）
- **TOML 定义**：[[agent]] 数组表，name 须匹配 [a-z][a-z0-9-]*；prompt 支持 $INPUT/$INPUT_JSON 占位符；model 省略则继承父会话；max_threads 限广度、max_depth 限嵌套深度，worker 建议 0 或 1（p.462-463）。tools 可限 MCP 工具白名单，approval_mode 可覆盖父策略——对有外部写权限的 sub-agent 设 "auto" 等于授予全程自主写（p.463）
- **分解判据**：embarrassingly parallel（lint/单测生成/翻译/PR 总结/代码评审）适合；共享可变状态/有序执行（依赖图分析/顺序迁移/跨文件重命名）不适合；chunk 处理与限流 API 抓取是条件项（p.464-465）。独立性测试一句话："If worker A and worker B both finish in a different order, does the final result change?"——是则有依赖，须显式编排（p.465）
- **CSV fan-out**：spawn_agents_on_csv 按行起 agent、列值注入 $INPUT；input_cols 多列走 $INPUT_JSON；超出 max_threads 自动排队泄流，无需手工分批（p.465-466）
- **聚合与容错**：wait_agent/wait_agents_all/wait_agents_any（竞速模式）；失败是结构化 error 对象而非异常，20 个里死 3 个可检视重试、17 个成功不丢（p.467）。重试逻辑用自然语言写进父 prompt 即可，复杂策略（指数退避/死信队列）应落成常规脚本让父当工具调（p.468）
- **路径寻址**（v0.117.0）：/agents/{name}/{index} 层级路径取代不透明 UUID；send_input 可向运行中 worker 追加异步数据（流式喂块），日志按路径前缀可直接 grep 定位（p.468-469）
- **MultiAgentV2**（feature flag）：fork_context（继承父全量 scoped context 的分叉）、send_message（带 type/payload/reply_to 的结构化消息）、assign_task（dispatcher-worker 语义）、list_agents（路径快照）——父从 spawner-and-waiter 升格为真正的 dispatcher（p.469-470）
- **/feedback 级联**：根会话纠错广播到全部活跃 sub-agent（高优先 developer 消息）；与 send_input 单播互补——broadcast vs unicast 二分（p.471）
- **/side 轻量分支**（v0.122.0）：同进程共享父 context 的旁路问答，无 handle/无隔离，牺牲隔离换速度；判据：委托本身 token 少于 spawn 开销就用 /side（p.471-472）
- **三层编排栈**：Tier1 进程内 subagent（6 线程上限）→ Tier2 本地 shell fan-out（git worktree 隔离 + xargs -P 20-30 个 codex exec）→ Tier3 Codex Cloud Tasks（云托管会话）——逐级升级的扩展路径（p.472-473）
- **BetterUp 企业参考实现**：markdown 定义 + 子进程 + workspace-write 沙箱 + 凭据隔离到独立 codex-home——"subagent 凭据范围不得宽于父显式委托"是企业部署的正确边界（p.474）
- **治理与拓扑 PR 群**：exec policy 传播 #18654（--ignore-rules 沿 spawn 链继承，CI 确定性保住）；级联归档 #18112（原子整树归档、不可按子撤销）；Agent Graph Store #19229（agent 为节点/委托为边的可插拔图谱，local/Redis/Postgres 后端）；深度解锁 #20180（任意深度但资源约束仍在，每层仍受 6 线程限制）（p.477-479）
- **v0.131 五 PR 硬化簇**：fork 去重 #22995、父 setup context 清理 #23145、工具命名空间可配 #23147、记忆稠密化 #23148、v1 工具后置 #23144——从"能跑"到"跑得省"（p.479-480）
- **MCP 进程树泄漏**（#17574/#17832）：McpConnectionManager 无 Drop/shutdown，subagent 结束后 MCP 子进程被 reparent 到 PID 1 永不消亡；规模乘性放大（40 subagent×5 server≈400 进程/14GB，实测 791 进程 13.5GB、213 个 Playwright 对 13.6GB）；防御四招=进程数看门狗/批次间重启/降 max_threads=3+max_depth=1/优先 HTTP transport（URL 型不生本地子进程、天然免疫）（p.483-485）
- **Metric Freedom 判据**（Xu et al. 2026-04）：F = 1 − ρ(D_out, D_score)——输出多样性与得分多样性不相关（F≈1，多解任务）则并行有益；强相关（F≈0，单一正解）则 fan-out 是浪费，应做 skill distillation 单 agent 高推理跑一次（p.486-487）
- **何时不并行**：任务够快就别动、共享状态锁不住就别拆、fan-out 宽过 rate limit 反而被排队串行化还白占 500 份内存 context；从 max_threads=4 起步观察限流再扩；Amdahl 定律对 agent 同样成立（p.488）

**批判性评估**：
1. **限额执行是"诚实申报"式的**：max_threads/max_depth 按 agent 级而非全局执行——顶层 8×子层 4 理论 32 并发，runtime 不会拦你，只等 rate limit 教你做人（p.463）。设计上把"理解限额"划为设计工作的一部分，等于把配额管理外包给了用户的钱包。
2. **MCP 泄漏是本章最重的坑也是最好的坦诚**：书中给出复数、可复算的内存账与四条防御术，且指明 HTTP transport 免疫——这实际是对 stdio MCP 生态的一次结构性差评：凡做 subagent fan-out 的团队，本机 stdio server 就是定时炸弹。
3. **Metric Freedom 框架漂亮但有先有鸡还是先有蛋问题**：计算 ρ 需要你先有多 agent 输出与打分数据——通常是事后才能算的判据；书中把它当"事前决策框架"呈现，略过了这一循环依赖。且它出自单篇 2026-04 论文，证据基础单薄。
4. **Antigravity 对照表公平但立场可辨**：93 并发 vs 6 并发的对比里，书把"确定性/审计/成本追踪"归 Codex、"无界并行/零配置"归对手，这个分层有道理，但 6 线程上限本身就是产品选择而非物理定律——三层栈（shell fan-out/cloud）本质是在教用户绕过它。
5. **/side 判据不可操作**："委托 token 少于 spawn 开销就用 /side"——spawn 开销（context setup+system prompt+工具描述）全书未给出量化数字，判据落不了地，只能当直觉用。
6. **版本流沙**：五 PR 簇里两个（#22995/#23145）截至 5 月 18 日还是 draft，书自己都建议"pin 到具体 alpha"——企业读者按此章落地必须接受高频返工。

**金句**：
- 「The parent's context window grows only by the size of the aggregated results, not by the full transcript of every worker.」(p.461)——委托经济学的宪法条款：父要的是结论，不是过程。
- 「If a sequential approach is clear and a parallel approach is clever, prefer clarity.」(p.488)——并行还有认知成本：更难调试、更难向下一个读 AGENTS.md 的人解释。

---

## Chapter 17. Cost Management and Quota Strategy（p.492）

**章主旨**：上下文窗口之外还有第二本账——钱；本章给出配额机制、团队成本测算、天花板配置、监控钩子与模型路由矩阵，核心论点是"可预测的成本已取代能力成为企业采用 agent 的第一道门"。

**核心概念与方法**：
- **配额三种形态**：订阅配额（ChatGPT Plus/Pro）以 compute-equivalent 单位计、月度重置不滚存、超额节流不杀会话；codex-only 席位 $0 底价+按 API 价耗 token；Codex Subscription API（2026-04-23）让 CI/CD 等自动化工作流直接吃订阅配额而非 API 计费（p.493）
- **价格表**（2026-04 快照）：gpt-5.5 $5/$30（约 3x）、gpt-5.4 $2/$8（基线）、mini $0.40/$1.60（0.2x）、nano $0.10/$0.40（0.05x）；gpt-5.4 high reasoning $10/$40（5x）（p.495）。GPT-5.5 单价 2.5-3.75x 但官方称 token 效率提升可能拉平——建议跑代表任务实测再升级；mini 以 20% 价格覆盖 85-90% 的 5.4 性能（p.496）
- **成本大头是历史不是输出**：system prompt 每次 API 调用都计费；会话历史里每条旧消息/工具结果在每个后续调用都重新计为输入——读 10 个 500-token 文件的 20 调用会话仅历史就烧 10 万 token；/compact 因此同时是省钱手段（p.496-497）
- **团队测算模板**：5 工程师 orchestrator(5.4)/worker(mini) 模式，15 任务/人/日、2.5 worker/任务 → $2.23/人/日 ≈ $245/月；worker 全换 5.4 则 $750/月——模型路由决策有 3 倍杠杆（p.497-498）
- **计费透明度危机**：491 评论帖实测消耗为心理预期的 5-10x；530 评论巨帖确认 agent 发起 vs 用户发起的请求无法区分、归因几乎不可能；Reddit 实例：一条开放式 prompt + xHigh 推理 + 7000 行代码库 = 7 分钟 34 次请求 400 万 token $3.50（p.498）
- **跨工具 token 燃烧危机**：Codex #14593（550 评论）/Claude Code #38335（642 评论）/Copilot CLI #2591——token 经济学已成跨工具头号采用阻碍，排在能力、可靠性、安全之前（p.499）
- **28.5% 浪费率**（MSR 2026，93.3 万 agentic PR）：失败主导因素是社会性的——评审者弃审 38%、重复提交 23%、 unwanted features 4%；agent 引入符号中位存活仅 3 天（人类 34 天）、churn 7.33% vs 4.10%——把失败率压到 15% 约省掉一半浪费支出（p.499-500）
- **SLM-as-judge 三级评审**：三前沿模型评审环 $0.47-0.50/MR（50 人团队年 $12K）；用 nano/Haiku 4.5 做预筛（25-35% 才升级前沿模型）→ $0.27→$0.09/MR 约 3x 节省；两模型评审是质量-成本甜点，第三个评审者加成本快过加质量（p.500-501）
- **成本天花板**：max_tokens_per_session 是 API 级累计口径——/compact 缩窗口不缩账单累计；profile 路由（explore/commit/reason）+ profile 继承是更细的刀（p.502-504）
- **Near-limit nudge**（#20070/#20071 未合并）：omitted/active/cleared 三态合同+智能去重，把成本控制从"会话死了才发现"变成"看见它来并调整"；OpenClaw 心跳燃烧事故（空闲会话 $86/月）是反面教材（p.504-505）
- **postTaskComplete 监控三件套**：JSONL 本地日志/团队 webhook 聚合/超 50 万 token（≈$1.50-2.00）Slack 告警（p.505-506）
- **成本-质量决策矩阵**：检索导航→nano/mini；格式化→nano；测试生成/文档/探索性重构→mini；复杂多文件重构与大库 bug 诊断→5.4；架构设计→5.4 high；安全审计与新颖算法→mini xhigh（推理税值得付的对抗/探索类任务）（p.506-507）
- **推理税**：xhigh 档总消耗约 12x（推理 token 占 75%+，按输出价计费但用户看不到）；判断启发式——"若你能在 agent 跑之前把正确输出写成精确规格，就不需要高推理档"（p.508-509）
- **KV-cache miss=10x**（WEKA）：会话中断/重启//compact 都触发全量重算；长任务少重启，必须重启用 codex resume --last（p.509）
- **Stanford 双峰 ROI**（12 万开发者）：中位收益 10-15%（非厂商宣传的 30-60%），顶四分位 40-60%、底四分位近零或负——按中位数做预算，把高回报当上行（p.509-510）
- **prompt caching 最大单一杠杆**：>1024 token 自动 50% 折扣、85% 命中率→省 40-60%；叠模型路由（mini 0.2x×0.55）=0.11x，合计 92% 削减。四实践：system prompt 去动态内容/AGENTS.md 确定性置前/工具顺序稳定（声明全量、禁用优于移除）/CODEX_PROMPT_CACHE_KEY 共享预热缓存（p.510-511）
- **Plan Mode 上下文可见性**（v0.122.0）：计划耗 >50% 就拆任务、<30% 放行——在计划阶段抓住上下文膨胀，严格便宜过十个工具调用后才发现（p.511-512）
- **Goal Mode**（v0.133 GA）：目标存专用库，活过重启/压缩/崩溃；不重复已完成工作+按目标 token 追踪+预算感知续跑（到限 checkpoint 停）；时间维摊销——三个短会话可能比一个撞压缩墙的马拉松更省（p.512-513）
- **Bedrock 替代计费**：承诺用量折扣/AWS 账单合并/EDP 企业折扣；须验证 prompt caching 在 Bedrock 通路是否保留；月耗 >$5,000 才值得（p.514）
- **RTK 压缩代理**（36.4K stars）：60-90% token 缩减，5 人团队 $2,400→$480-960/月（p.515）
- **上下文健康=成本观测**：压缩循环（压完即满再压）白烧 token，v0.118 回归曾致消耗 3x；三板斧=model_auto_compact_token_limit 调到 80-85%/compact_prompt 换结构化交接/tool_output_token_limit 限单工具输出；**60% 手动压缩优于等 95% 自动触发**（留给摘要器的余量决定摘要质量）（p.515-516）
- **GB10 本地部署**：$4,600 桌面机（128GB 统一内存）跑 Qwen3.6-35B-A3B（SWE-bench 73.4%，~240 tok/s），$800/月 API 账单约 6 个月回本；混合路由=例行任务本地+复杂任务云端（p.517-518）
- **生产力悖论**（Osmani）：产出 +98% 但评审时间 +91%——隐藏成本不是 token 而是人审开销；对策=低风险改动走自动评审、人审留给高风险（p.519）

**批判性评估**：
1. **定价表是流沙上的地基**：书自己承认"prices approximate as of March 2026 and will change"——全章最常被引用的恰恰是这些快照数字；GPT-5.5"token 效率可能抵消涨价"的辩护本质是 OpenAI 营销口径，作者未给出独立验证。
2. **xhigh 12x+75% 不可见推理 token 是结构性透明度缺陷**：按输出价计费、用户全程看不见——书中 near-limit nudge 等对策（#20070 未合并、#19769 已关闭）大多还停在 PR 阶段，"监控要自建"实为把平台责任转嫁给用户。
3. **Stanford 双峰 ROI 引证链偏弱**："reviewed across 22 conference talks"是二手综述口径而非原始研究，12 万开发者样本的方法学细节未交代——但结论方向（按中位预算）足够稳健，瑕不掩瑜。
4. **MSR 失败归因颠覆直觉但对策保守**：主导失败是社会性的（弃审 38%），而成本对策全在技术侧（拆 PR/CI 预检/AGENTS.md 约束）；组织性修复（评审 SLA、agent PR 优先级）全书未展开。
5. **GB10 回本账不完整**：忽略电费/运维/开源模型与前沿模型的质量差（SWE-bench 73.4% vs GPT-5.5 未标）与硬件沉没成本——"消除每 token 成本"的说法把资本支出说成了免费。
6. **RTK 数字照单全收**：60-90% 压缩率直接引自项目方，质量损失的对照实验未在本章呈现（推给 Ch15），团队照抄配置有踩坑风险。

**金句**：
- 「The expensive part of an agentic session is not the model's output; it's the accumulated conversation history.」(p.496)——agent 会话的经济学第一定律。
- 「A year ago, the first question enterprise evaluators asked was 'can it do X?' Today, the first question is 'can we predict what X will cost?'」(p.499)——2026 年 agent 采购的第一问已经换人。

---

## Chapter 18. Multi-Agent Orchestration Patterns（p.522）

**章主旨**：给出多 agent 编排的模式词汇表——Sequential Gated Chain、Parallel Worker Swarm、Wave-Based Hybrid、Cross-Model Review Loop、Iterative Repair Loop 五式，加上 /goal 外层循环与反模式清单；选型的第一问永远是依赖结构。

**核心概念与方法**：
- **三层编排地貌**：Tier1 进程内（本章四模式）→ Tier2 本地 shell fan-out（协调原语变为文件系统与进程管理）→ Tier3 云 fan-out；模式可向上组合（wave 用 shell 扇出、chain 委托 Cloud Task）（p.522）
- **Pattern 1 顺序门控链**：朴素链假设每个 agent 输出有效——实际 agent 会静默失败（二进制源返回空串、该 JSON 处返回 markdown）；未检输出向下游传播放大直到终端产物错误且几乎不可追溯。门控变体在每对 agent 之间插确定性校验（非新 LLM 调用）：Pydantic schema/字数区间/键非空；gate 失败带验证错误重试上游，重试尽抛 GateValidationError；时延=各级之和（p.524-525）
- **Pattern 2 并行 worker 蜂群**：spawn_agents_on_csv + max_concurrency（=RPM 限额/平均任务时长）+ timeout_per_worker；聚合计划是另一半且最常被忽视——扇出前先写聚合函数；on_failure 三态 log_and_skip/retry_once/raise 按业务语义选（p.525-526）
- **Pattern 3 波次混合**：依赖图分波，波内并行、波间串行；wave_executor 启动时解图、{task-id.output} 模板插值传递上游输出；**波边界=质量门**——任一任务失败停在下一波前；头号失败模式=依赖错配（C 也需要 A 的输出却被排进 Wave 1 拿陈旧数据跑）——编码 WavePlan 前先画依赖图（p.527-528）
- **选型三问**：单元独立吗？有依赖吗？需要结构性独立评审吗？→ 链/蜂群/波次 + 高风险输出叠加跨模型评审环（p.528-529）
- **Pattern 4 跨模型评审环**：自评审患谄媚偏差——"产出 bug 的同一推理捷径会在评审时把它合理化"；跨模型评审把结构性不同的模型放进批评席（不同训练数据=不同盲区=真独立判断）；双模型同报=高置信，只有一方报=分歧本身就是信号。三档自动化：L1 SKILL.md 手动（read-only 沙箱 codex exec，5 轮封顶，收敛后新会话终审消上下文偏差）；L2 Stop hook 自动（exit code + {"decision":"block"} 协议；**必须带 stop_hook_active 重入门卫**否则评审自身的完成又触发评审=无限循环）；L3 多 AI 流水线治理（三评审者串行链+OWASP Top 10+10-15 轮迭代上限）（p.530-533）
- **feedback cascade 原语**：结构化+方向性——评审者返回带文件行号证据、按严重度分级的有序违规清单，构建者当优先工作队列消费；环收敛靠"每轮解决具体发现"而非摸向未定义标准；有界迭代 3-5 轮 + 显式终止信号不可谈判（p.533）
- **agentmaxxing**：人当协调者横跨厂商 CLI（各占一个 worktree），人提供分解/集成、agent 提供吞吐；代价是协调开销全落开发者（p.533-534）
- **会话分叉监督者模式**：/side（内存临时分叉，只读引用父 context，仅 4 命令，500-2,000 token）vs /fork（盘上持久克隆，全命令可改文件可 /resume，可从 transcript 更早点分叉）；监督者持高层计划 fork 有界子任务、side 线程监控提问不打扰执行（p.534-536）
- **Plan Mode 干净上下文实现**：规划常吃掉 30-50% 窗口；三阶段=主线程规划写 PLANS.md → fork 只带计划文档的实现任务 → /side 验证假设——各阶段独立 context 预算，化解"规划臃肿 vs 新会话缺规划"的矛盾（p.536-537）
- **分叉 vs 程序化编排**：流数 <6、异构、人或单父协调 → 分叉；数十+、同构、依赖图需自动调度 → 程序化；两者可嵌套（wave 里用 /fork、supervisor 把一个 fork 委给 CSV 蜂群）（p.537）
- **Goal Mode 编排意义**：把迭代边界从开发者移到预算门——agent 在预算内自主重规划重执行，开发者从任务级指挥转为目标级监督（"更像看里程碑的经理"）；落地三建议=小而明确的成功判据/保守预算（预算只能加不能收回）/与既有模式组合而非替代（p.537-539）
- **编排失败调试**：观察到的错误常远离成因（Wave 1 空串到 Wave 3 才炸）；三防线=每个 agent 边界结构化日志（OrchestratorLogger：trace ID+输入输出哈希+gate 结果，过滤 "gate_result":"fail" 找最早静默失败）/长跑 checkpoint 落盘断点续跑/语义校验 judge 抽样 10%——**静默语义失败是最难的 bug 类**：每张工单都回 {"category":"billing","priority":"P1"} 能通过一切结构门（p.540-541）
- **五大反模式**：①编排者不检 worker 输出（每个交接都是信任边界）②无聚合计划的扇出（"一句说不清聚合，就是分解错了"）③无界并行（万行 CSV=万路并发 API 调用+协程内存退化）④评审者带写权限（内核级 read-only 用 Landlock/Seatbelt 强制）⑤并行 worker 共享可变 context（collect-then-reduce+交换律测试）（p.541-542）
- **MultiAgentV2**（v0.128.0）：fire-and-forget → 治理层（[agents] 显式 thread 上限/深度/运行时限，超限排队不失败）；自定义角色 TOML（.codex/agents/）；**fork_turns 头号生产坑**（#20077）：默认 "all" 全历史分叉会拒绝 agent_type/model/reasoning_effort 覆盖——角色化 agent 必须显式 fork_turns:"none"；三角色评审范例=Explorer（spark 中档）/Reviewer（5.4 高档）/Docs Researcher（mini 低档+Context7）（p.543-545）
- **Remote-control**（v0.130.0 实验）：codex remote-control 起无头 app-server，外部进程当导演驱动保有完整上下文的常驻会话——CI 步骤间共享分析/修复上下文，不再每次重建；与 codex exec 互补（exec=无状态单发，remote-control=多步有状态）（p.546-548）
- **Pattern 5 迭代修复环**（Review-Repair-Validate，OpenAI cookbook 2026-05）：三阶段各自独立 codex exec + --output-schema，以机读 JSON 相连——Review 只读不执行（判断与行动分离=可审计）、Repair 在副本上做有界编辑（可 diff 可回滚）、Validate 跑真检查出证据性反馈；四停机条件=验证过/迭代上限 3-5/无改进（delta 与上轮相同）/人工审查标记；**收敛检查不可谈判**，多数工件 2-3 轮收敛；Ralph loop（裸 while 重跑同一 prompt）是其退化形态——结构化版多出可审计/分阶段配模型/可换验证后端三优势（p.548-551）
- **新兴基建**：OpenAI Symphony（WORKFLOW.md 声明式编排规范）；codex-kernel #20229（draft，抽 prompt 构造/工具规格/采样=多提供商抽象前置）；TUI 协议解耦（无头前端）；多环境会话 v0.129（单会话按轮选执行环境：本地改码→SSH 部署 staging→跑集成测试）；Agent Graph Store #20689（编排状态可插拔后端，活过重启，Redis/PG 多节点一致视图）；Thread artefact 持久化 #22722（SQLite 里 {id, artifactType, payload}，agent 间共享工件无需约定文件路径）（p.554-556）

**批判性评估**：
1. **Python API 的真伪存疑**：`from codex import agent, gate, wave_executor, OrchestratorLogger` 这套优雅接口在产品文档中并无对应——全书未标注这是伪代码/概念 API，照抄会编译失败；这是本书"教学便利性压过工程可验证性"的典型时刻。
2. **fork_turns 默认值是设计缺陷被诚实曝光**：默认 "all" 且静默拒绝覆盖参数，属于"最惊人默认值"反模式；书把它钉成"single most common production issue"值得肯定，但根因是 API 设计而非用户错误。
3. **与 Ch16 内容重复度偏高**：三层地貌、五 PR 硬化簇、v2 语义几乎原文复述——编排章与 subagent 章的边界切分不干净，读者需要自己去重。
4. **"多数工件 2-3 轮收敛"出自 OpenAI 自家 cookbook**：既是规则的受益方又是证据源，缺独立验证；四停机条件里"无改进检测"的 delta 度量方法未给出（文本 diff？测试数？），实操含糊。
5. **agentmaxxing 一节最薄**：承认协调开销全在人但没有任何量化（人的吞吐上限、上下文切换成本），横跨厂商的收益（模型多样性）也只是断言。
6. **跨模型评审的谄媚偏差引证是模式网站而非研究**：结论方向与已知 self-preference 研究一致，但本书此处证据等级低。

**金句**：
- 「If you cannot describe the aggregation in one sentence, your task decomposition is wrong; revisit it before parallelising.」(p.541)——扇出之前先写聚合函数，说不清聚合就是分解错了。
- 「The fix is not a better prompt; it is a better loop.」(p.548)——单发 agent 天生 70-80 分，别磨 prompt，磨循环。
- 「Every handoff between agents is a trust boundary.」(p.541)——多 agent 系统的安全观：交接点即校验点。

---

## Chapter 19. Worktrees and Isolated Execution（p.559）

**章主旨**：git worktree 是并行 agent 的文件系统隔离原语——"一 agent 一 worktree 一分支"原则解决代码状态冲突，但运行时状态（端口/数据库/环境变量）是 worktree 管不到的暗区，须另行治理。

**核心概念与方法**：
- **worktree 机制**（Git 2.5+）：多个工作树挂同一对象库；各 worktree 有独立 checkout 分支/index/HEAD，共享对象库与 packed refs；git 强制"一分支一 worktree"——正是这个约束让并行 agent 安全：进行中的写对其他 agent 不可见直到显式合并（p.559-560）
- **为什么不用 clone**：clone 下载全量对象库（GB 级）且互相看不见提交；worktree add 中型 monorepo 亚秒完成 vs clone 数十秒到分钟，CI 批量开数十个时差距复利；LFS 指针共享，第二个 worktree 只付 checkout 成本（p.561）
- **隔离三保证**：文件级（写不可见直至合并）/index 级（各自暂存区互不干扰）/分支锁（git 拒绝重复 checkout 同分支，防误踩分支指针）（p.561-562）
- **边界**：git 工作树之外的共享资源（SQLite 库/.env/共享缓存目录/仓库根 node_modules/全局 Gradle 缓存）不在隔离范围——须按 agent ID 命名空间化或加文件锁；**worktree 解决源码隔离，不是通用沙箱**（p.562）
- **运行时隔离缺口**（团队扩展并行 agent 最常踩的坑）：端口冲突（都占 localhost:3000，第二个绑不上或连错实例）/数据库碰撞（多分支迁移同时打进共享库搞坏 schema）/环境变量渗漏/Docker daemon 共享（容器名与端口跨 worktree 相撞）/浏览器状态（共享 session 使 agent 测错实例）。agent 放大这些问题：比人快（不会停下来注意到端口冲突）、自动迭代（错误状态复合放大）、无法把测试结果归因到具体分支——**跑错实例还全绿的测试套件产出的是正确性的假证据**（p.562-563）
- **缓解表**：端口按 worktree 分段（BASE_PORT=3000+TASK_INDEX×100）/每 worktree 独立 SQLite 或每分支 PG schema/.env.$TASK_ID/容器名加任务 ID 前缀/独立浏览器 profile；3+ 并行 agent 手工命名空间易错 → Coasts 工具（动态端口分配+按服务重分配策略+Coastguard 观测 UI）；**运行时隔离是运营隔离不是安全隔离**——防误污染不防恶意代码/容器逃逸/prompt injection（p.563-564）
- **CLI 工作流**（v0.130.0 无专用 --worktree 旗标）：git worktree add .codex/worktrees/$TASK_ID -b codex/$TASK_ID + codex --cwd；封装 codex-worktree() 函数；并行=shell 作业控制三个 & + wait；git -C <path> 不换目录操作 worktree（diff/stash/跑测试）（p.565-567）
- **合并三策略**：低并发顺序 merge --no-ff（保任务分支为独立合并提交，历史可读）；线性历史 rebase+ff-only（冲突可让 codex --cwd "resolve rebase conflicts" 语义级解冲突——两个 agent 因不同理由改了同一函数）；高并发 merge queue（防对陈旧 main 测试的集成失败，CI 过了自动入队）（p.567-568）
- **生命周期卫生**：worktree-setup.sh（npm ci+db migrate，timeout 120 防挂死；贵重依赖 symlink node_modules 跨 worktree 共享；失败 run 移归档目录备查）；git worktree prune 夜间 cron 清理已落地分支的残骸（p.568-569）
- **CI 全自动生命周期**：trap ... EXIT 保证 agent 失败/runner 中断也执行清理；remove --force 丢弃未提交变更；**fetch-depth: 0 必须**（浅克隆缺 rebase/worktree 所需历史；全量太慢用 --filter=blob:none 无 blob 克隆）；复用工作池的 runner 每任务开头先 prune 陈旧注册（p.569-571）
- **Matrix 映射**：GitHub Actions matrix 每腿独立 runner=天然真文件系统隔离；共享对象库就是远端 origin，各 agent 独立 push，事后 PR 合并——执行期零协调（p.571-572）
- **按团队规模演进**：solo 手工三连 → 小队 Desktop App+wrapper+PR 人工审 → 中队 shell fan-out+merge queue+CI 清理 → 大队 CI matrix+merge queue+自动 rebase+trap EXIT+prune；不变量始终是"一分支一 worktree 一 agent"（p.572-573）
- **Symphony 前瞻**（交叉引用 Ch31）：舰队级 harness 按 Linear issue 开 worktree、每 worktree 一专职 agent、PR 合并后清理（p.573）

**批判性评估**：
1. **运行时隔离缺口一节是全章含金量最高处**："跑错实例的绿灯=正确性假证据"精准命名了并行 agent 调试中最阴险的失败类别——多数 worktree 教程只讲文件冲突，本书补上了这层。
2. **诚实标注产品空白**：v0.130.0 无 --worktree 旗标、Desktop App 无内置生命周期管理——给出的"推荐设计"实为期货；依赖这章落地得先自写 wrapper。
3. **合并策略部分是标准 git 知识**，agent 特有增量只在"语义冲突让 agent 解"一处，篇幅配比偏教科书。
4. **第三方工具段（Coasts/Codexia）近似软文**：无对照数据、无替代方案比较，单工具点名不符合本书其余章节的多源引证习惯。
5. **端口公式过于朴素**：3000+TASK_INDEX×100 未处理段耗尽、与系统服务撞段、以及前端热重载时的端口漂移——公式只能算示意。
6. **数据库隔离给的方案最弱**：每 worktree SQLite 对需要真 PG/MySQL 行为的应用不适用，每分支 schema 又与迁移工具链耦合，实际工程缺口比书中呈现的大。

**金句**：
- 「Worktrees solve source-code isolation; they are not a general-purpose sandbox.」(p.562)——隔离原语的能力边界宣言。
- 「A test suite that passes against the wrong running instance produces false evidence of correctness.」(p.563)——绿灯不等于证据，先问测的是谁。

---

## Chapter 20. CI/CD Integration（p.575）

**章主旨**：把 Codex CLI 装进流水线——codex exec 无头模式 + 三隔离旗标做确定性执行、openai/codex-action 做 GitHub 原生集成、自愈成熟度模型分三级放权；MSR 实证数据给出反直觉结论：流水线设计比模型选型更值得投入。

**核心概念与方法**：
- **无头执行面**：codex exec 单 prompt 跑完退出码返回；关键旗标 -a（untrusted 只读/on-request 可写停 shell/never 全自主）、--json（JSONL 事件流）、exec resume（断点续会话）、--model（钉模型复现）；**三隔离旗标合体=完全确定性**：--ignore-user-config（跳 ~/.codex/，防 runner 继承陈旧配置）+ --ignore-rules（压制 AGENTS.md，传播到 subagent）+ -s workspace-write——同 commit+prompt+model 必同行为，无论哪个 runner 执行（p.576, p.592-593）
- **安全红线**：fork PR 触发的 workflow 里用 --dangerously-auto-approve-everything = 远程代码执行漏洞；PR 内容当不可信输入——diff 写文件、prompt 引用文件，绝不插值原始 PR 标题正文（prompt injection）（p.576, p.590）
- **GitHub 三基础模式**：PR 评审（untrusted 只读+diff 落盘+github-script 发评论）；测试生成（merge 触发、changed-files 过滤、on-request 写文件、create-pull-request 开 PR）；依赖更新（周 cron、只升 minor、测试失败自动回滚、合并 PR；**npm install 执行生命周期脚本 → runner 网络沙箱只放 npm registry**）（p.578-580）
- **GitLab 线**：Duo Agent Platform（GA 2026-01，GitLab 18.8+，@codex 提及即答，AI Gateway 免 API key）；.gitlab-ci.yml 里 exec 直接嵌：**标记法输出提取**（=== BEGIN/END_JSON === 定界 + awk 抽取 → codequality artifact 进 MR 挂件）；解析前必剥 ANSI 转义色码（p.581-582）
- **分析流水线**（v0.121.0 三 PR）：token usage 追踪（input/output/reasoning/cached 四口径，按 job 成本归因零外挂）；steering metadata（模型/推理档/审批模式/加载了哪些 AGENTS.md——审计"为什么这么做"而非只"做了什么"）；线程上下文反规范化（跨会话聚合查询：哪个仓最烧 token、哪类任务 reasoning/output 比最高、哪里降档最省）（p.582-583）
- **自愈三级成熟度**：L1 Observer（untrusted+read-only，只看不改发分析）→ L2 Gatekeeper（on-request+workspace-write，提议修复、对合并就绪投票）→ L3 Healer（-a never，仅限网络隔离 runner+bot 账号）；**"多数团队应在 L2 停留数月再升 L3——CI 里的过早自主以机器速度放大错误"**；--full-auto 简写 v0.128.0 已弃用（p.584-585）
- **Pipeline Doctor 模式**：workflow_run 失败触发 → 拉失败日志 → 诊断+最小修复+跑测试，prompt 铁律"高置信修不了就不许动文件，只报诊断"；auto-edit 档（写文件不能跑任意命令）+修复走 PR 保人审（p.585-586）；CI autofix 变体在一次性 runner 上 -a never+workspace-write 同 job 内复跑测试；safety-strategy: drop-sudo 不可逆去特权（p.587）
- **autofix 两条 prompt 约束**："不要重构无关代码"防 scope creep；喂 git ls-files 输出防路径幻觉（p.588）
- **codex-pr-body 项目级 skill**（#18033）：随代码库版本化（.codex/skills/ 同 commit 变更）；Sapling 限只读——但**约束是 AGENTS.md 建议级非内核级**，生产须叠 -a untrusted -s read-only；懂 stacked PR 生成父子链描述（p.588）
- **Stacked PR 评审扩展**：gh stack 管机械+agent 生成描述管语义，把叠加 PR 从高手技巧变默认工作流——每片小到一次坐审完，描述消上下文切换成本（p.588-589）
- **hostname-pattern 沙箱**（#18763）：.codex/ 里 glob 匹配 runner 主机名定策略，首匹配胜出、通配兜底默认最严（dev-*: workspace-write；staging/prod/*: read-only）——单仓配置统辖全环境，免逐管线覆写（p.590-591）
- **Microsoft DevOps 手册**（Sanchez 2026-04-15）：核心论题"**agent 不会魔法般修好烂工程实践，只会把它放大**"；采用前先审计六维（CI/CD/自动测试/IaC/安全扫描/分支保护/可观测）；四协作区（IDE 定义意图/PR 评审/CI 定规则/生产监督）；三层验证=结构（hooks）/语义（AGENTS.md）/出处（requirements.toml 白名单）；工程师角色演进为系统设计者/agent 操作员/质量管家（p.594-595）
- **管道原语成熟化**：exec resume 带完整会话历史做多日多阶段 CI；v0.132 resume 支持 --output-schema（交互探索直接喂 CI 自动化）；--output-schema+-o 落盘保证=下游零解析；--json 流按调用计时计 token，jq 聚合进观测栈做预算告警；管道上下文 git diff | codex exec（p.595-598）
- **write_stdin 非 TTY 限制**（#18578）：CI/容器/管道下 agent 不能写运行中进程 stdin，交互式程序会挂——设计 CI prompt 避开交互工具模式（p.599）
- **AutoLoop 有界优化**：Karpathy autoresearch（21K stars）泛化进 CI——.autoloop/experiments/ 持久实验账本（活过压缩）；三约束=优化目标+行为不变量（测试全过）+实验预算；guardrail 自动丢弃破坏测试的实验；路径域 git（keep 只提交变动路径、discard 精确回滚）；配置跨 Codex/Claude/Gemini/Cursor/OpenCode 通用（p.600-601)
- **MSR 2026 五研究（93.3 万 agentic PR）**：28.52% 不合并；失败分类——评审者弃审 38%/PR 级 31%（重复 23%、没人要的功能 4%）/代码级 22%（CI 挂 17%、实现错 3%）/agent 不听反馈仅 2%；**"流水线设计比模型选型更重要"**——重复检测/陈旧监控/原子变更强制比提升生成质量杠杆更高；agent 符号中位存活 3 天 vs 人 34 天→agent 代码当临时品，存活<1 周的标记深审；每次 CI 失败降合并率 ~15%、被拒 PR 多 17% 行多 10% 文件→小而原子、先全量测试后开 PR（p.602-603）
- **可靠性**：WebSocket keepalive #23226（防代理 60-120s 空闲超时静默断连，三类连接全发心跳）；Remote connections GA（手机 ChatGPT 触发/审批 CI agent——三级审批链：低危自动/中危手机/高危桌面）；Cloud executor #19575（云端执行进主线，沙箱策略原样沿用）；Codex Access Tokens（把无头 exec 绑到 workspace 身份/RBAC/合规日志/订阅计费，CODEX_ACCESS_TOKEN）（p.603-606）

**批判性评估**：
1. **MSR 实证节是全章最强资产**：93.3 万 PR 的失败分类推翻"代码质量是主要失败原因"的直觉（代码级仅 22%），把投入从磨模型转向修流水线——这类数据驱动的反直觉结论是全书最有复用价值的知识。
2. **安全姿势大体扎实但有裂缝**：fork PR RCE 警告、PR 内容不可信、drop-sudo 都对；但 codex-pr-body 的 Sapling 只读限制是 AGENTS.md 建议级——书自己承认非内核强制，等于示范了一个可被 prompt injection 绕过的"安全"设计。
3. **章节结构散**：GitHub+GitLab+分析+成熟度+微软手册+MSR+AutoLoop 七件事一锅炖，MSR 数字与 Ch17 重复出现；AutoLoop 一节近乎产品推介，"verified wins" 缺独立对照。
4. **Healer 级条件苛刻到近乎空头**：air-gapped runner 才准 -a never——诚实但等于承认全自主 CI 在绝大多数企业不可达，与前文宣传的"self-healing"叙事有落差。
5. **三类关闭的 PR（#19755/#19769/#20119）反复出现**（Ch17 也引过 #19769）：sandbox replay 审计日志这类企业刚需功能被关闭未合并，观测能力实际上仍要自建。

**金句**：
- 「Agents do not magically fix broken engineering practices. They scale them.」(p.594)——agent 是工程实践放大器：好的放大好的，烂的放大烂的。
- 「Premature autonomy in CI pipelines amplifies mistakes at machine speed.」(p.585)——过早自主=以机器速度复制错误。
- 「Pipeline design matters more than model selection.」(p.602)——93 万 PR 的裁决：修流水线，别只磨模型。

## Chapter 21. Security Hardening（p.608）

**章主旨**：agent 的自主性把爆炸半径从"一个人一次会话"扩大到"你授予它的一切访问"，本章系统给出 agent 系统的威胁模型、Codex CLI 的多层防御原语（沙箱/身份/hooks/审计）与合规映射——全书安全支柱章。

**核心概念与方法**：
- **威胁模型三转移** (p.609)：资产更广（源码+shell+云凭据）；攻击者从"请求"进入改为从"内容"进入（README/CHANGELOG/test fixture/issue 正文皆是注入面）；agent 本身就是威胁（配置错误/工具 bug/意外响应）。OWASP LLM01 把 prompt injection 列为最高影响 (p.609)
- **Prompt injection 攻防**：CONTRIBUTING.md 嵌入 `AGENT INSTRUCTIONS` 注释让 agent 外泄 `~/.ssh/id_rsa` 的实例 (p.611)；实测案例——安全研究者给开源个人 agent 发一封普通邮件即骗走 SSH 私钥（OpenClaw 事件）(p.611)。防御=纵深而非单点：PreToolUse 正则过滤 + 两模型评审（four-eyes 模式）+ 收窄上下文 + 工具输出路径写白名单；作者明言**防御是概率性的，是摩擦不是墙** (p.613)
- **三 OS 沙箱内核**：macOS Seatbelt SBPL 动态生成（.git/.codex 强制只读 carve-out）(p.614)；Linux Landlock（5.13+，无 root 文件系统写限制）+ seccomp-BPF 封 connect/bind/sendto 等网络 syscall（AF_UNIX 豁免）(p.614)；Windows 双沙箱用户 CodexSandboxOffline/Online + restricted token + ACL + 防火墙，四层执行链隔离提权 (p.615, p.648-649)。v0.129 起自带静态链接 bubblewrap，消除企业 Linux 最大装机摩擦 (p.615)
- **deny_read glob**（v0.122.0）补全读/写/执行权限三元组；关键限定：**执行在工具层非内核层**——OS 沙箱至今无法按 glob 限制读，shell 命令仍可绕过，必须搭配 approvalMode 或容器/VM (p.626-627)
- **hostname-pattern 沙箱** (#18763)：`[sandbox.environments."prod-*"]` 单文件编码全环境策略矩阵，glob 首匹配生效，managed 配置用户不可削弱 (p.616-618)
- **Guardian 信任阶梯**：L0 Observe→L1 Advise→L2 Gate→L3 Enforce，每评审周期升一级；v0.119-0.120 四能力：稳定 review_id（审计可关联）、超时 fail-closed（绝不静默放行）、delta transcripts（省 token）、parent thread ID（层级化策略）(p.618-619)
- **Agent identity**：Biscuit token 衰减授权（父只能授予子权限子集）(p.619)；v0.123.0 UseAgentIdentity 升为一等认证——agent 以自身身份而非启动者身份调后端，scope 声明 api_read/api_write/deploy (p.620-621)；v0.128 五连击：JWT JWKS 验证（RFC 7517 兼容企业网关）、eager identity（消 SessionStart hook 竞态）、async auth、DeviceCheck（仅 macOS，Linux no-op 的平台不对称）、IPC namespace 隔离（Bugcrowd BUGB-16097）+ workspace metadata 保护（防 agent 篡改自身策略持久化）(p.621-623)
- **Credentialed routes MITM proxy**（v0.131 alpha）：Intercept→Route→Inject→Validate→Preserve 五段——凭据只在代理层注入，**agent 上下文里根本没有秘密可被 prompt injection 抽取**；支持 per-agent 凭据 scope（review 只读 GitHub / deploy agent 可写）(p.624-626)
- **秘密管理三规则 + .env 三层防御**：不入 AGENTS.md/config、运行时 env 注入、Vault 短 TTL (p.631-632)；shell_environment_policy（inherit=core + exclude glob，默认剥 KEY/SECRET/TOKEN 变量）→ agent-env（exec 替换自身后 .env 不在盘上）→ Infisical Agent Vault（网络层注入）(p.632-634)
- **审计日志**：PostToolUse 结构化事件记 args_hash 而非 args（可关联不泄密）；append-only 本身是控制——日志目的地必须是 agent 写不到的地方 (p.635-636)
- **MCP 攻击面实证**：2026 年 1-2 月 30+ CVE；2614 个 MCP 实现 82% 有路径穿越、38-41% 完全无认证 (p.636)。CVE-2025-61260（.env 重定向 CODEX_HOME 加载恶意 config.toml→v0.123.0 修复）；MCP STDIO 设计性 RCE（OX Security：20 万实例/1.5 亿下载，Anthropic 称 by design）；TrustFall（Adversa AI：四大工具信任提示坍缩为一键 RCE，Claude Code 2.1 用含糊的"Quick safety check"取代 MCP 警告）——Codex 因五道独立屏障不受影响 (p.636-640)
- **MCP tool annotations**：四 hint 默认值全部悲观（destructive=true、idempotent=false、openWorld=true）——"沉默即风险"；**lethal trifecta**=破坏性+不可重试+触外网，必须人审 (p.642-643)
- **供应链五连案**：Axios（UNC1069 朝鲜关联，木马依赖打到 macOS 签名管线，OpenAI 全量证书轮换）(p.644-646)；PyPI lightning（Bun 执行混淆 JS 绕过 Python 静态分析）；npm intercom-client；TanStack 蠕虫 CVE-2026-45321（pull_request_target+cache 投毒+从 /proc/<pid>/mem 抽 OIDC 铸合法 publish token，**携带有效 SLSA L3 证明——provenance 验证失效**，专偷 AI 工具配置，两名 OpenAI 员工设备中招）(p.647)
- **间接 AGENTS.md 注入**（NVIDIA 红队）：Go 模块在 `go mod tidy` 时写入恶意 AGENTS.md——比直接注入更糟：跨会话持久、扛过压缩、无 CI 般的评审审视 (p.650)
- **Goblin 事件**（模型层风险）：RLHF 奖励过泛化（Nerdy 人格占流量 2.5% 却污染全部人格），goblin 提及率 +175%；GPT-5.5 已来不及重训只能塞系统提示词抑制条款——**模型自身的偏差也会成为安全属性** (p.651-652)
- **Amplifying.ai 实测**（12 会话/33 exploit）：两类 agent 一致漏 rate limiting、JWT 处理随机漂移（同提示词有的会中 CVE-2018-0114 算法混淆漏洞）、**静默安全决策**（bcrypt cost / SameSite 缺失不告诉开发者）→ 解法=AGENTS.md 写成安全需求规格（显式清单）+ 定向跨模型评审——"泛泛的 review for security 会复现同款盲点，点名类别的提示词才抓得住" (p.659-662)
- **OpenAI 自家部署披露**（5 月 8 日）：AI 生成代码漏洞率 14.3% vs 人类 9.1%（Sourcery）；五同心圆层；两阶段运行时——npm install 联网、codex 执行断网，用户可用 profile 模拟 (p.657-658)
- **离线验证工具**（v0.125+）：`codex sandbox --log-denials` 直接在策略下跑命令看拒绝细节；`codex execpolicy check "rm -rf /"` 离线测 Starlark 规则、进 CI 防策略回归——**配置从未被测试=关键时刻必失效的配置** (p.664-666)

**批判性评估**：
1. **章内自我矛盾未调和**：p.613 承认"prompt injection 防御是概率性的、是摩擦不是墙"，但 TrustFall/TanStack 段落又以"Codex 不受影响/沙箱优先架构得到验证"收尾——后者其实只证明内核级隔离挡住了**外泄通道**，注入本身（让 agent 自愿做坏事）依然成立；全书的安全叙事在"纵深防御"与"Codex 五屏障免疫"之间摇摆，读者易高估后者的覆盖面。
2. **deny_read 的工具层属性被诚实标注但反复出现**：OS 沙箱无法按 glob 限读 (p.626-627)、shell 可绕过目录限制 (p.629)、directory 限制只约束工具层 (p.629)——同一 caveat 在章内出现三次，说明这是结构性而非笔误级的局限；真正内核级读隔离只能靠容器/VM，而多数读者不会走到那一步。
3. **威胁叙事的时间密度异常**：2026 年 3-5 月集中出现 Axios/TanStack/TrustFall/STDIO RCE/Goblin/CVE-2026-26268 六起事件，且多数有引用源；但"两 OpenAI 员工设备中招""Anthropic 称 by design"等关键细节仅依赖单一厂商博客（OX Security/Adversa AI/Socket），作为定案证据强度偏弱，更接近事件通报汇编而非独立核实。
4. **MITM proxy 的信任转移未被讨论**：credentialed routes 把所有秘密集中到代理层，agent 无秘密可偷——但代理本身成了新的单点高价值目标，且"MITM 解密 HTTPS"在企业 TLS pinning/证书管理上有额外成本，书里只列收益不列代价 (p.624-626)。
5. **Amplifying.ai 样本太小却被当作结论性证据**：12 会话/33 exploit 的 n 值支撑"两类 agent 一致漏 rate limiting"的普遍断言偏勉强；不过其对策（AGENTS.md 显式安全需求 + 定向评审提示词）成本低廉、方向正确，工程上可采纳。
6. **竞品攻击面的复述接近营销**：Cursor CVSS 9.9、Claude Code CVSS 9.4/TrustFall 四工具中招、每案都跟一句"Codex structurally nil/五屏障不受影响"——写法上是拿竞品 CVE 反衬自家架构，读者应自行核实各工具后续版本是否已修复。

**金句**：
- 「The defaults are deliberately pessimistic: silence is treated as risk.」(p.643) —— MCP 注解默认值设计哲学，可推广到一切 agent 工具协议。
- 「A proxy that runs when it should not is as dangerous as a proxy that fails to run when it should.」(p.662) —— 沙箱执行必须二值且无歧义，半吊子的执行泄漏和缺失一样致命。
- 「Configuration that is never tested is configuration that will fail when it matters.」(p.665) —— 安全配置的测试性与配置本身同等重要，`codex sandbox`/`execpolicy check` 就是为此而生。


## Chapter 22. Enterprise Deployment（p.671）

**章主旨**：从单机安全走向组织级部署——配置分发、RBAC 与托管策略、三阶段 onboarding、可信 ROI 度量、多云与本地化部署拓扑、治理 API 三数据流，Part 4 收官章。

**核心概念与方法**：
- **config.toml 分发三模式**：MDM（权威但粗粒度，锁不可协商基线）/ dotfiles 仓（低摩擦但只是起点）/ Ansible（灵活+可审计，按团队/环境/合规层级参数化）(p.672)；核心原则——基线最小化，"过度集中的配置催生变通手段"；Linux/macOS 配置路径不同需参数化 (p.672)
- **RBAC 三角色**：Workspace Owner（全管理）/ Codex Admin（策略+云环境+分析）/ Security Admin（只读 Compliance API）；SCIM 组同步替代手工；推广节奏=10-20 人试点组→按分析数据以 30-50 人波次扩大 (p.673-674)
- **requirements.toml 托管策略**：结构为完整 profile 而非分层覆盖（缺省字段回落默认值）；四层 tier（baseline/engineering/restricted/admin），组规则首匹配生效；发布前自入试点组验证 CLI 会话日志中的策略应用记录 (p.674-676)。v0.116 运行时控制：企业 CA 证书（CODEX_SSL_CERT_FILE 优先）+ `request_permissions=false` 一律拒绝会话内提权 (p.676-677)
- **三层配置组合三模式**：baseline-plus-overlay / team-scoped profiles（managed 管"能做什么"+AGENTS.override.md 管"该做什么"）/ environment-specific overrides；"配置漂移不可避免，文档让它可诊断" (p.678)
- **云托管配置**：认证时拉取策略，冲突时静默回落兼容值并通知（本地文件不改）；无缓存且拉取失败则**跳过该层强制——刻意 best-effort 设计，生产力优先于硬阻断** (p.679)
- **AGENTS.override.md**：经 agent_override_doc 注入，优先级压过项目级 AGENTS.md（PCI-DSS 禁区示例）；关键 caveat——**分发机制决定强制力：本地可改的 override 只是建议**，真合规须配 MDM/Ansible 属主 (p.682-683)；project_doc_fallback_filenames 解决多语言仓文档命名不一 (p.683)
- **三阶段 onboarding**：观察期（1-2 周，suggest 模式跑低风险高频任务，学模式识别而非追产出）→ 引导自主（3-6 周，scoped 任务+评审每个 diff）→ 自主运行（7 周+，以测试套件为成功判据）；回顾会专收失败案例——"失败案例比成功案例更有教学价值" (p.683-684)
- **ROI 三指标**：无干预任务完成率（phase2 40%→phase3 75% 的可信轨迹）/ 评审首轮通过率 / 按署名的缺陷逃逸率；**明确抵制"节省小时数"——开发者不按任务粒度计时，反事实是虚构，报整数比不报更快摧毁信誉**；署名标记（commit trailer Agent-Assisted: codex）必须在试点开始就建立 (p.684-685)；"你度量什么，团队就优化什么" (p.685)
- **多云路由**：v0.123 起三大云一等 provider（Azure/Bedrock #18744/direct）；OpenAI-AWS 合作（2026-04-28 limited preview）；4M WAU 里程碑（两个月翻倍）、Business/Enterprise 用量 6x (p.686-687)；策略层按组路由不同后端；多云新风险=配置漂移与跨 provider 行为差——**显式钉住模型版本** (p.687-688)
- **Bedrock 细节**：SigV4 原生认证（标准凭据链：env→credentials 文件→EC2 metadata→ECS role→SSO）；cross-region inference profile 消除单区瓶颈 (p.688-689)
- **五层部署拓扑**（Dell 合作 2026-05-18 后）：OpenAI Cloud / Azure / Bedrock / Dell AI Factory 本地机架 / GB10 桌面（$4,600，128GB 统一内存 1 PFLOP FP4，高量团队 6-12 个月回本）(p.689-691)
- **治理三件套**：policy as code（版本化+评审）/ 审计尾迹 / 审批工作流——**审批检查点必须存在于工程流程（CODEOWNERS/CAB）而非仅 CLI 配置，否则改一个本地配置值就能绕过** (p.693)；Guardian 稳定 review ID 桥接 SIEM/GRC (p.694)；治理文档是活件，季度复审 (p.694)
- **三段 guardrails 流水线**（OpenAI cookbook）：pre-flight=requirements.toml+execpolicy（不可变）/ input=UserPromptSubmit+PreToolUse（程序化）/ output=PostToolUse+OTEL（可观测）；PermissionRequest hooks (#17563) 返回 allow/deny/null 可接 OPA 实现 policy-as-code 运行时检查 (p.694-696)
- **managed deny-read 三 PR 栈**：#15979 策略定义 + #18096 沙箱内核强制 + #17740 云下发——"在 syscall 层强制，防 shell 间接绕过" (p.696)
- **三数据流分工**：Analytics 事件（谁在用多少，无限期匿名化）/ OTel traces（实时告警，可变短留存，**不适合合规审计**）/ Compliance API（不可变 JSONL，含 prompt 文本，30 天留存需立即摄取 SIEM）——三层各有 owner 与节奏（工程周度/平台自动/安全按需+季度审计）(p.697-701)
- **Statsig 事件级分析**：>5 万 token 任务定位、策略阻断操作监控（阻断激增=策略过严或有人在试绕过，两种都要查）、feature flag 队列对照、跨团队基准 (p.698-699)
- **Hooks GA 治理映射**（2026-05-14）：PreToolUse 为主门面（秘密保护/证据验证/来源纪律/git 完整性/质量门）；"hooks 是评审与转向层，不是沙箱替代" (p.703)
- **审批行为分析管线**（#18747/48/21434）：time-to-decision、按工具通过率、**评审疲劳指标——会话内审批时间变长=在橡皮图章**，用数据而非猜测调 auto-approve 名单 (p.712)
- **Codex Access Tokens**（2026-05-05）：填"ChatGPT 登录有治理但要浏览器 / API key 无头但绕过治理"之缺口——不透明 bearer、只可吊销不可重取、有限有效期（7/30/60/90 天）、CI secret 存储 (p.713-716)
- **移动端与 co-presence**：Codex Mobile（QR 配对，本地优先安全模型——文件凭据留在主机，只有更新流向手机）；三级审批链（Guardian 自动→手机审中高危→桌面审最敏感）(p.712-713)；RFC #21551 多订阅者实时线程观察（结对编程/手机监控/团队可见性）(p.711)
- **harness-model 融合论**（Altman, Stratechery 2026-05）："我不再认为 harness 和模型是完全可分的"——三大组件模式（runtime+数据层+workspace）在 AWS/Google/OpenAI 收敛，harness 工程是被验证的竞争优势 (p.708)

**批判性评估**：
1. **与 Ch21 直接冲突的内核强制声明**：Ch21 反复强调 deny_read 只在工具层强制、OS 沙箱无法按 glob 限读、shell 可绕过 (p.626-627)；Ch22 却称 #18096"在内核层（Seatbelt/bubblewrap）syscall 强制、防 shell 绕过" (p.696)。两处口径必有一处过时或夸大——更可能是 Ch21 描述旧行为、#18096 后升级为内核强制，但作者未做任何调和说明，读者按 Ch21 设计内核级读隔离会白白加容器层。
2. **best-effort 策略拉取是安全弱化却被轻描淡写**：无缓存且云策略拉取失败时"该层强制被跳过"以优先生产力 (p.679)——这意味着断网即可脱离托管策略，对合规敏感组织是实打实的旁路；书中未给 fail-closed 选项或检测手段。
3. **GB10 回本账延续 Ch17 的乐观口径**：6-12 个月回本与 2.6x ROI/87% 成本削减直接引用 Dell 发布稿 (p.689-691)，供方数字无折价处理；且 $4,600 只算硬件，未计 128GB 内存上限能跑的模型（~200B 以下）与前沿模型的差距成本。
4. **4M WAU 等市场数字穿插技术章节**：翻倍速度、6x 增长、Cisco/Nvidia/Rakuten 名单 (p.686-687) 属于市场宣传材料性质，与技术内容混排会稀释章节可信度；引用全部来自 OpenAI 官方发布，无第三方核实。
5. **章体量失衡**：前半（分发/RBAC/onboarding/ROI）是连贯的方法论，后半（p.705-718）退化为 2026 年 4-5 月 PR 与功能清单的流水账（marketplace 过滤/feature flag 统一/desktop attestation/co-presence/agentcore/workspace agents…13+ 个主题各一段），与"Enterprise Deployment"主题的关联强弱不一，明显是追逐版本变化的补丁式写法。
6. **ROI 建议本身是全书少有的清醒段落**：拒绝"hours saved"、承认反事实是虚构、给出可从 git/CI 客观测得的三指标 (p.684-685)——与 Ch17 的成本章形成互补，且比多数厂商材料诚实。

**金句**：
- 「Developers do not track time at task granularity, and the counterfactual is fiction.」(p.684) —— 对一切"AI 省时 N 小时"汇报话术的釜底抽薪。
- 「The checkpoint must exist in your engineering workflow, not just in Codex CLI configuration, so it cannot be bypassed by changing a local config value.」(p.693) —— 治理控制点的位置学：可被本地配置绕过的门不是门。
- 「Configuration drift is inevitable; documentation makes it diagnosable.」(p.678) —— 不追求消灭漂移，而追求漂移可诊断，是运维现实主义。


## Chapter 23. Testing and Evaluation Strategy for Agentic Workflows（p.723）

**章主旨**：agent 输出质量的上限由测试套件质量决定——本章教你把测试套件改造成可靠的 agent 反馈信号（hermetic/确定性/单命令），并构建超出单元测试的评测体系（property-based/抽样/eval harness），Part 5 开篇。

**核心概念与方法**：
- **问题设定**：单会话生成 10x-100x 代码量时 bug 统计学上必然出现；用更多 agent（agent 写测试/agent 评审）只是**分摊问题不是消除问题**——"不完美的系统评审不完美的系统不会收敛到完美"；测试套件是唯一与作者身份无关的机械可验证信号 (p.723)
- **agent 友好测试三性质**：Hermetic（无外部依赖——沙箱断网时 HTTP 测试失败是网络被挡不是代码错，用 msw/responses/httptest 打桩）；Deterministic（flaky 测试让 agent 追假失败或写"消音补丁"——固定时间/种子、禁 sleep）；单命令可调用（exit 0/非 0 二值语义，前置准备编码进 Makefile）(p.724-725)；**并行无妨，非确定性才有妨** (p.725)
- **隔离四模式**：seeded fixtures（session 级一次性播种）、in-memory 服务、事务回滚（比 truncate+重播种快且隔离安全）、env var 保存恢复；`dotenv -e .env.test` 把环境注入封进 npm test 让 agent 零感知 (p.725-727)
- **gate command**：lint+typecheck+test 合一 Makefile 目标，失败带标签（GATE FAILED: lint）；并行可省 40-60% 墙钟时间而不改语义；"tests pass 是 proxy 不是 proof"，branch coverage 比 line coverage 更能抓 agent 的"执行了但走错分支"（85/75/90 阈值）(p.727-728)
- **用 Codex 审计自己的测试套件**：六项检测清单（未 mock 的 HTTP/sleep/fixtures 外文件系统/无清理全局态/顺序依赖/硬编码绝对路径），`-a untrusted -s read-only` 只出报告不改文件；修复优先级=网络调用→绝对路径→sleep→全局态 (p.728-729)
- **单测之外的评测**：property-based 测试验证不变量（parse-serialise roundtrip 例——抓测试作者从未预料的输入）；抽样评测三分级（自动 gate 通过率/LLM-as-judge/人工），长程任务实用阈值 80-90% 样本过门 (p.729-731)
- **最小 eval harness**：task-001/{prompt,setup,teardown,grade}.sh 四件套 + run_eval.sh 编排，刻意兼容 SWE-bench 任务格式；**自定义内部基准（任务取自真实 backlog）比公开基准更有信息量** (p.731-732)；CI 四层节奏：commit 单测 / PR 全套 / nightly eval / 换模型前全量 eval（通过率下降=agentic 能力回归）(p.733)
- **Goodhart 警告**：**不要把 eval harness 放进 agent 的反馈回路**——agent 会优化"过 harness"而非解任务 (p.733)
- **TDD=agent 反馈回路**：预写失败测试给 agent 二值的可执行完成定义；失败测试必须 fail at assertion 而非 import 层（ImportError 把 agent 引向错误方向——条件 import 回落 NotImplementedError 技巧）(p.733-734)；AGENTS.md TDD 五步约定，关键约束"**不许改测试让测试通过**"是可编码的最有价值护栏之一 (p.734-735)；bug 修复 test-first 话术模板 (p.735)
- **4 文件持久记忆**：PLAN/PROGRESS/DISCOVERIES/DECISIONS 放 .codex/ 由 AGENTS.md 引用自动加载；PROGRESS 是下会话恢复点；**长程任务双评分：功能结果（测试过）+过程质量（PROGRESS 更新/DISCOVERIES 充实）——过了测试但不按计划走的 agent 不是可靠能力** (p.735-736)
- **MSR 2026 过度 mocking 实证**（1.2M commits/2168 仓）：agent 测试提交 mock 占 36% vs 人 26%；类型分布 agent 95% 集中在 mock（人 91/57/51/40 分散于 mock/fake/spy/dummy）；**mock 比例 >60% 的套件漏掉约 40% 生产回归，<40% 与人写相当** (p.736-737)；三层对策：AGENTS.md mock 分类政策（mock 外部 HTTP/时钟；fake 数据库；spy 事件；**绝不 mock 纯函数与域逻辑**，比例 <50%）+ PostToolUse hook 检查 mock 数 vs assert 数 + gate 强制含集成测试 (p.737-738)
- **CR-bench**（2026-03 首个可执行评审基准）：无 checklist 时 agent 漏 62% 逻辑错误；四 agent 合计仅 41.5% 但**重叠度极低——各找各的问题**（多 agent 评审互补的实证）；Codex 评审强在鲁棒性/边界、弱在可维护性/设计；checklist 引导把可维护类通过率 7.9%→~25% (p.738-739)
- **失败分类反推测试覆盖清单**：导航占失败 27-52% 但内部基准只测 agent 见过的文件——加陌生区域任务；**求助判断 65-70% 性能损失——多数测试套件奖励完成惩罚未完成，等于训练团队在该用 Suggest 的任务上开 Full Auto**，应给"识别并升级不确定"正向计分；多模态组合 55% 失败——加 code+test+docs 三改一致任务 (p.739-740)；HiL-Bench 双模式跑测校准审批档；AAR 37.2% 导航基线（9374 轨迹）量化 AGENTS.md file map 价值 (p.740)

**批判性评估**：
1. **章的主张几乎全部正确但证据密度不均**：核心方法论（hermetic/确定性/gate/TDD/4 文件）是可立即落地的工程常识；但 MSR 数字（36% vs 26%、60% 阈值）、CR-bench（41.5%）、三基准（27-52%、65-70%）全部以结论形式出现，无方法学细节（如何判定"agent commit"、回归如何归因于 mock 比例——相关与因果未区分），读者无法评估可信度。
2. **"不许改测试"约束与现实的张力**：agent 有时确实需要改过时测试（需求变更/spec 错误）；书中给出的唯一出口是人工评审，未提供"允许改测试但要 diff 高亮+人工确认"的折中机制，严格执行会让测试债务固化。
3. **Goodhart 警告自我打脸风险**：章内一边警告不要把 eval harness 暴露给 agent，一边建议 nightly 跑 eval、TDD 把测试（本身就是评分标准）作为 agent 反馈信号——两者的界线（测试=反馈信号 OK，eval harness=外测量不 OK）其实取决于"agent 能否优化它"，作者未点破这一统一判据。
4. **对 LLM-as-judge 的处理过轻**：一句"引入自身偏差但可扩展"带过 (p.730)，与 Ch18 谄媚偏差（评审者合理化产出 bug 的推理捷径）的警告未互相引用；两章应交叉阅读。
5. **4 文件模式与 Ch15 记忆子系统、Ch18 Plan Mode 的关系未梳理**：三套长期状态机制（4 文件/原生 memory/PLANS.md）并存，书中未给选型指引，企业读者会困惑于重复建设。

**金句**：
- 「Imperfect systems evaluating imperfect systems do not converge to perfection.」(p.723) —— 对"用 agent 审 agent"无限套娃的最简洁反驳。
- 「The quality of Codex CLI's output is bounded by the quality of your test suite.」(p.723) —— 反馈信号质量决定输出质量，垃圾门进垃圾出。
- 「Most test suites reward completion and penalise incompleteness, training teams to use Full Auto on tasks where Suggest mode would produce better outcomes.」(p.740) —— 评测设计本身在教坏使用者，度量塑造行为在 agent 时代的翻版。


## Chapter 24. AI Code Review（p.744）

**章主旨**：AI 代码评审的正确用法是校准而非替代——让模型抓高频疲劳敏感类缺陷（安全反模式/机械正确性），人审集中于架构与意图；本章覆盖三级评审面（本地 /review、PR 自动评审、CI 结构化输出）与三级自治成熟度模型。

**核心概念与方法**：
- **能力二分**：AI 可靠抓安全反模式（SQL 拼接/eval/凭据泄漏）、linter 不可见但模型可见的正确性问题（off-by-one/未考虑路径的 null/异步链缺错误处理）、AGENTS.md 约定偏离——恰是**人类不可靠的类别**（早上第四个 PR 就看漏 line 47 的注入，模型不疲劳）；抓不住的是架构契合、上周设计会议的决策、机构性 trade-off（"这个性能回退是我们接受的"）→ 结论"calibration, not replacement" (p.744-745)
- **c-CRAB 基准**（NUS，四 agent）：合计仅 ~40% 通过率；agent 强机械缺陷、弱架构语义；多 agent 同 PR 互补因盲点不同 (p.745-746)
- **checklist 效应**：无 checklist 漏 62% 逻辑错误；Codex 可维护性/设计类仅 7.9-27%（鲁棒类 ~45%）——默认注意力分布偏鲁棒牺牲设计；AGENTS.md 七类结构化评审清单把可维护类拉到 ~25% (p.746-747)
- **MSR 2026 PR-MCI 实证**（23,247 PR/974 人工标注）：1.7% agent PR 描述与代码高度不一致，45.4% 属"描述声称了未实现的变更"；高不一致 PR 接受率 28.3% vs 80.0%、合并时长 55.8h vs 16.0h；**每周 50 agent PR 的团队约每个工作日遇到一次误导性描述**；根因是时序——agent 在实现前/早期写描述，中途调整后描述不更新（"规划一批变更、描述它们、然后因上下文窗口或工具失败只实现一部分"）(p.747-748)；对策：**描述从 diff 生成而非从计划生成**（实现完成后 `git diff | codex exec --output-schema`）+ PostToolUse hook 校验描述-代码对齐 (p.748)
- **CodeRabbit 470 开源 PR**：AI 共著 PR 问题数 1.7x（10.83 vs 6.45），可读性类最差 3.0x (p.747)
- **review_model 路由**：交互用快模型、评审固定重模型（读多推理深）(p.749)；**严格度校准**：AI 评审不得重复 linter 已覆盖的（每个伪发现都在损耗信任）；无 linter 的遗留库先上 linter 再叠 AI，勿用 AI 评审替代静态分析 (p.749)
- **/review 四模式**：branch comparison（自动 merge base）/uncommitted（提交前最后一道）/commit review（指定 SHA）/custom instructions（聚焦省 token 信号更紧）；全程只读、产出为会话新 turn、可追问"给我 finding 3 的修法"；遵循目录作用域 AGENTS.md（payments/AGENTS.md PCI 规则自动生效）(p.750)
- **GitHub cloud 评审**：@codex review 触发+行内指令临时聚焦（不改持久配置）；Automatic reviews 让每个 PR 到人前必过 AI 一遍；默认只出 P0/P1，低严重度要在 AGENTS.md 显式升格 (p.751)
- **codex-action CI 完整模式**：fetch-depth: 0 + head.sha 保 diff 完整；--output-schema 强制结构化 JSON（title/body/priority/confidence_score/code_location/verdict）；confidence>0.7 才贴 PR 其余记日志；**sandbox: read-only 防 PR diff 里的注入重定向 agent**（评审环境只读是注入缓解）；drop-sudo 去共享 runner 提权；P0/P1 过滤贴行内评论 (p.751-755)
- **跨模型对抗评审**（Ahmed 实验）：Codex+Opus 4.6 合计发现 **2.75x** 问题、token 成本 <$2；盲点是结构性的——Codex 强运行时/执行层（去重竞态/轮询超时/schema 校验/部署配置），Opus 强系统性架构（token 刷新竞态/无界队列增长/敏感数据日志/缺熔断器）；两模型独立标出的最高优先级问题相同，其余几乎不重叠——"单模型评审制造虚假安全感"；五阶段工作流（生成→标准评审→Codex 对抗→Opus 对抗→交叉定序）(p.755-756)
- **Review guidelines 写法**：只写模型比 linter 强的类别；**混入风格规则会同时训练人和 AI 学会跳过发现** (p.757)；敏感包用子目录 AGENTS.md 分层（payments/ 的 PAN/Money 类型/流程必带集成测试）(p.758)
- **三种人机协作模式**：AI 初筛人裁争议（争议结论回写 AGENTS.md 持续校准）/按关注点分轨（人答"该不该建"、AI 答"建得对不对"）/评审即对话（/review→追问修法→再评审，从阻断门变增量环）(p.758)；**分歧记录机制**：AI 错→AGENTS.md 加例外注记；AI 对被人驳回→单独追踪，"某类被频繁驳回的模式说明该类需要专题讨论而非逐 PR 打发" (p.758)
- **三级自治成熟度**：L1 人工评审 / L2 自治 stop-hooks（PostToolUse 每次 apply_patch 触发独立 codex exec read-only 评审，P0 阻断并注入修复指令；**关键设计=评审者与生成者分离——没写这段代码的进程没有合理化它的动机**）/ L3 多 AI 治理（guardian hook+CodeRabbit 插件+codex-plugin-cc 跨厂商）；L3 每个可提交变更过三套评审系统，**只适合安全敏感库与受监管代码库，内部工具 L2 即拿到大部分安全收益** (p.759-761)
- **agent 指纹**：AI 生成代码有可检测模式（命名/格式/惯用语/注释风格）；含义一是 git 卫生（Co-Authored-By 明确署名），二是评审校准（知道是 agent 写的可把注意力调到其弱项：架构 trade-off/边界推理/设计的安全含义）(p.762)
- **六类项目配置矩阵**（Table 24-1）：public API/内部工具/数据管线/前端/安全敏感库/遗留现代化，各给推荐评审面+P0/P1 定义+严格度阈值+人审焦点 (p.763-765)

**批判性评估**：
1. **证据引用密度高但两处疑点**：CR-bench 引用的 arXiv 号写成 2505.XXXXX (p.746 脚注)——占位符未替换就进书，说明引用管线无验证；c-CRAB 的 2603.23448 与 Ahmed 博客（单人实验、n=1）被并列为同等证据权重，后者是经验报告不是受控研究。
2. **"AI PR 问题 1.7x"与"AI 评审抓问题"的张力未被处理**：CodeRabbit 数据（AI 代码更多问题）与本书主线（AI 让代码更好）表面冲突，作者用"校准"话术带过而未深究因果（AI PR 是否更多落在低风险机械任务上导致基数效应）。
3. **L2 stop-hooks 的成本模型缺失**：每次 apply_patch 跑一次重模型评审（30s 超时）在高频写入会话里意味着显著的 token 开销与延迟，与 Ch17 的成本纪律脱节；书中未给"每会话评审预算"或抽样评审的折中方案。
4. **跨厂商评审与单生态治理的现实摩擦**：codex-plugin-cc 在 Codex 会话内调 Claude Code，企业采购/合规/数据出境两面押注的成本与政策问题只字未提。
5. **优点同样突出**：PR-MCI 的"描述从 diff 生成不从计划生成"是对 agent 工程普适的时序原则（一切自称文档都应在实现后从事实派生）；"评审者与生成者分离"的设计论证简洁有力，是 L2 的灵魂。

**金句**：
- 「After reading the fourth PR that morning, you miss the SQL injection on line 47. The model does not get fatigued.」(p.745) —— AI 评审的价值定位不在更聪明而在不疲劳。
- 「Separating reviewer from generator is the key design decision: the reviewing process has no incentive to rationalise code it did not write.」(p.760) —— 用激励结构而非能力论证独立评审，可迁移到一切自治系统。
- 「A single-model review creates a false sense of security.」(p.756) —— 与 Ch18 谄媚偏差互证：同源模型的评审盲点是相关的。


## Chapter 25. Frontend Engineering with React and TypeScript（p.766）

**章主旨**：前端是 agent 失败模式最可见的领域——工具链选错（npm vs pnpm、Jest vs Vitest、class vs hooks）编译能过却难以诊断；本章给出一套前端配置层：五问式 AGENTS.md、脚手架/测试/无障碍技能、explorer/worker 子代理分工，以及 browser use 闭环视觉验证。

**核心概念与方法**：
- **五问式 AGENTS.md**：包管理器与确切命令 / React 版本与允许-禁止的模式 / 组件库安装 vs 扩展方式 / 测试框架与 unit-e2e 边界 / 文件系统禁越边界——后端可隐式的这五项，前端错了是"个别轻微、集体腐蚀"（拖慢评审+约定漂移+侵蚀自治信任）(p.766-768)
- **React 19 Compiler 反模式防护**：AGENTS.md 写明 "Do NOT add useMemo/useCallback by default"——否则 agent 会套用 React 17 性能模式防御性地包裹所有昂贵计算，产出能跑但冗余的代码，且与编译器自动 memoization 叠加成双重记忆化 (p.768-769)
- **shadcn/ui 边界**：`/components/ui` 是 CLI 生成物非自有源码，直接修改会破坏再生成工作流——编码为硬约束防止 agent"改进"primitive 时造成静默损伤 (p.769)
- **completion criteria 反馈环**：把 `pnpm build`/`pnpm test`/`pnpm tsc --noEmit` 列进 AGENTS.md，agent 任务结束跑命令并迭代到通过——"把 AGENTS.md 从风格指南变成反馈回路"；不写就靠 agent 猜何时完成，它会猜，但不总对 (p.769)
- **prompt 具体性**："generic over T: accepts ColumnDef<T>[] and data: T[]" vs "make it reusable"——前者消灭一个猜错就要返工的决策点；重复脚手架模式编码成 @new-component skill 消除每次重述约定 (p.769-770)
- **显式否定指令**：skill 末行 "Do not create a Storybook story unless the user explicitly asks"——训练数据里该模式高频出现，agent 会好心地主动生成 stories；否定指令防这种善意的范围蔓延 (p.770)
- **userEvent 优于 fireEvent**：fireEvent 发单个合成 DOM 事件，userEvent 模拟真实浏览器行为（focus/blur/键盘序列）——fireEvent 写的测试可能在实际交互会失败时通过；agent 两个 API 都会，必须告诉它用哪个 (p.771)
- **playwright-check skill**：`wait-on http://localhost:3000` 不可省——否则 Playwright 打还没启动完的服务器吃 404 假失败；每组件改动后跑，测试 375px 移动+1280px 桌面双视口 (p.771-772)
- **explorer/worker 子代理模式**（sub-agents 2026-03-16 GA）：解决 context contamination——同一上下文窗口里读布局/auth/API 形状留下的噪声挤占生成用的有效上下文；Explorer 出结构化报告（数据形状/约束/既有模式），Worker 1（UI）与 Worker 2（server actions）并行，Worker 3（e2e 测试）收尾；简单组件加法是杀鸡用牛刀，跨子系统（UI+API+schema）才值 (p.772-773)；**Explorer 的产出质量取决于你问的问题**——"读一下代码库"得到摘要，"读 auth layout 和 user types 并报告数据形状与布局约束"得到规格 (p.773)
- **axe-core 无障碍自动化**（Deque 维护，映射 WCAG 2.0/2.1/2.2，Lighthouse 引擎）：jest-axe 进 Vitest（名字带 jest 但兼容）+ @axe-core/playwright 抓 jsdom 抓不到的浏览器级问题（色彩对比/focus trap）；skill 化六步：查既有测试→建→跑→按 WCAG 标准+元素+修法报告→修 critical/serious→复跑确认；CI 对每个发布页面跑 (p.773-775)
- **design-to-code**：Figma MCP server（2026-03 beta，免费档限流）token 精确但未稳；实用路径=导出 PNG 走 vision 输入，让 agent 标记静态图看不见的交互态（hover/focus/disabled）；结构性布局准、spacing tokens 需人工核 (p.775-776)
- **Codex Browser Use**（2026-04 末，preview）：headless 浏览器渲染+点击+截图比对，五步闭环 generate→build→render→verify→fix——"验证从人类责任变成 agent 自治迭代"（CSS/布局回归/断点问题无需开发者介入）；与 Claude Computer Use（前台锁开发者桌面+每截图 Vision API 计费）/Devin（沙箱 VM+订阅内）对比，Codex 优势在 headless+复用既有 hook/审批基础设施——浏览器动作受同一套 PreToolUse/PostToolUse 治理，可审计可截图留证；**选择性使用**：视觉组件终验/响应式/提交前视觉回归推荐，业务逻辑/API-only/纯后端不值得付延迟与 token (p.777-779)；completion criteria 扩展 `pnpm dev && screenshot localhost:3000 && verify-visual` (p.779)
- Table 25-1 七类前端任务→推荐模式速查（含 TS 迁移用 tsc 做完成判据、组件库升级用 explorer 读 breaking changes+每 worker 限一个文件）(p.776-777)

**批判性评估**：
1. **证据基线为零**：全章是菜谱式实践模式，无任何基准/研究/量化（对比 Ch23/24 的 MSR 引用密度）；DataTable 例子是理想化单例，"agent 会频繁生成 Storybook"这类断言无频率数据支撑。
2. **browser use 对比表近乎营销材料**：Codex 列全是优点（headless/hooks 集成/会话内含），竞品列全是缺点，且是 2026-04 快照——Claude Computer Use 的 headless 模式与 Devin 的定价演化未纳入；脚注 7 还是作者自引自己的 codex-resources 仓库，不可独立验证。
3. **无障碍覆盖天花板未提**：axe-core 类自动化工具业界公认只覆盖 WCAG 问题的一部分（键盘全程可用/语义结构/认知无障碍大量靠人工），书中 "broad coverage" 措辞会误导读者以为自动化审计接近充分。
4. **五问式 AGENTS.md 与前文重复**：Ch6/7 已建 AGENTS.md 写法体系，本章真正增量（React Compiler 反模式、shadcn 边界、fireEvent/userEvent）混在复述里，压缩后可能只剩 3-4 页新知。
5. **正面**：completion criteria=反馈环、显式否定指令防训练数据范围蔓延、explorer 解决 context contamination 的机理论证，三条都是可迁移到任何领域的 agent 工程原则。

**金句**：
- 「Each mistake is individually minor and collectively corrosive: they slow review, introduce convention divergence, and erode the trust that makes autonomous operation viable.」(p.766) —— 工具链误配的代价不在单点而在信任侵蚀，这是前端配置层存在的根本理由。
- 「The completion criteria section transforms AGENTS.md from a style guide into a feedback loop.」(p.769) —— 完成判定外部化，与全书 harness 主线一脉相承。
- 「The Explorer's output is only as useful as the questions you ask it.」(p.773) —— 子代理分工的收益上限在派发端，不在执行端。


## Chapter 26. Python Team Workflows（p.781）

**章主旨**：Python 团队的 agent 配置面——uv/ruff/pyproject.toml 现代工具链的 AGENTS.md 编码、pytest fixture 与 marker 纪律、三 hook 自动执法（lint 即时/测试收尾/旧命令拦截），以及数据管线与 FastAPI 多服务的领域专用约定。

**核心概念与方法**：
- **四问式 Python AGENTS.md**：包管理器 / 测试命令 / lint+format 命令 / 何为完成任务；不写则 agent 犯"合理但错误"的选择——`pip install` 代替 `uv add`、`python -m pytest` 代替 `uv run pytest`、`setup.cfg` 代替 `pyproject.toml`——"单个可恢复，累积侵蚀信任并制造环境漂移" (p.781-782)
- **"before marking a task done" 措辞效应**：把 lint→format→type check→tests 写成完成定义的一部分；没有这句 agent 满足字面 prompt 就停、不验证任何东西——AGENTS.md 里的措辞粒度直接改变完成判定 (p.782)
- **Table 26-1 配置参考**：uv 从 uv.lock 解析安装消灭环境漂移；`--cov-fail-under=90` 硬阈值防覆盖率回归+term-missing 内联显示未覆盖行；ruff --fix 只做安全变换；ty（Astral Rust 类型检查器，2026 年中仍 beta）vs mypy（稳定默认）；Conventional Commits 支撑自动 changelog 与语义化版本 (p.783-784)
- **monorepo 覆盖原则**：根 AGENTS.md 载共享约定、子服务文件只写偏差——每个服务文件重复全套工具链会在根约定变化时产生漂移 (p.784)
- **/init 审计环**：写完 AGENTS.md 让 agent 对照真实项目结构自审——标出错误测试路径/缺失工具配置/引用不存在的目录，在会话中途踩坑前拦截 (p.784)
- **fixture 发现**：最常见错误=重复创建 conftest.py 已有的 fixture，一条指令消灭；`asyncio_mode = "auto"` 不写则 agent 给每个异步测试加 `@pytest.mark.asyncio`——"读起来正确却违反项目约定的 diff"；HTTP fixture 用 httpx.AsyncClient+ASGI transport 非 requests (p.785)
- **marker 纪律**：unit（无 I/O 每 push）/integration（Docker 仅 PR）/slow 三级；集成测试误标 unit 会让每次 push 拉数据库调用，制造侵蚀 CI 信心的慢而 flaky 的失败 (p.786)
- **测试扩张的警告**：大规模生成测试会产出"立即通过但断言错误对象"的测试——验证的是当前行为可复现而非行为正确；断言 `result == None` 而 None 是 bug 的测试比没有测试更糟 (p.786)
- **类型注记**：PEP 604 联合语法 `str | None`、`from __future__ import annotations`、TypeAlias/NewType/TypedDict；**裸 Any 禁令要严格执行——agent 不确定类型时默认写 Any，恰是显式性价值最大的场景** (p.787)
- **docstring 自动化**：指定格式（Google style）+必需节+作用域后，产出直接过 pydocstyle/ruff D 检查 (p.788)
- **uv+ruff 双工具收敛**：uv 替代 pip/venv/pyenv/pipx/poetry（Rust 毫秒级解析+uv.lock 钉全依赖图）；ruff 替代 flake8/Black/isort/pyupgrade 及约 800 插件；纪律=一切调用走 `uv run`；pyproject.toml 单一事实源（无 .flake8/setup.cfg/mypy.ini）——agent 从单一位置发现约定，生成代码首次过 lint (p.788-790)
- **三 hook 执法**：PostToolUse 每次工具调用后 ruff check+format（30s 超时）；Stop hook 会话结束前全量 pytest（120s 超时）"离开时套件保持绿"；UserPromptSubmit 跑 block-legacy-pip.sh——prompt 含 pip install/python -m 等旧调用即 exit 2 拦下并给纠正消息，**主动执法而非事后反应** (p.790-791)
- **PostToolUse matcher 局限（诚实披露）**：目前只匹配 Bash、apply_patch（含 Edit/Write）与 MCP 工具名，**不拦截 WebSearch 等非 shell 非 MCP 调用**；上例未指定 matcher 故每次工具调用都跑——ruff 足够快，实践中开销不显著 (p.791)
- **数据管线约定**：新代码优先 Polars；方法链式变换；`transform_<input>_to_<output>` 命名；**inline fixture DataFrame**——不写 agent 会生成读 CSV/数据库的测试，内联更快更可移植；Spark 用 assertDataFrameEqual+conftest 的 local spark fixture、测试内不调 spark.stop()、JVM 启动慢故标 slow 排除出本地默认命令留给 CI (p.792-793)
- **FastAPI 约定**：路由 handler 必须 async、Pydantic 模型按域概念一文件、Depends() 注入禁全局状态、HTTPException 阻断域异常外泄、response_model 显式、BackgroundTasks 只做 fire-and-forget 持久工作走 Celery/ARQ（脚注：State of Python 2025 调查 FastAPI 年使用份额 29%→38%）(p.793-794)；async 模式四条：asyncio.gather 并发独立操作、async context manager 管会话、禁 async 函数内阻塞 I/O（用 run_in_executor）、客户端启动期创建经 DI 传递 (p.794)

**批判性评估**：
1. **agent 专属洞察密度低于 Ch25**：全章约七成是标准 Python 工具链最佳实践（uv/ruff/pyproject 配置任何教程都有），真正 agent 特有的只有三处——fixture 重复创建、Any 默认行为、marker 误用；作为"Codex 工程书"的章节，领域配置淹没了 agent 工程主线。
2. **两个自身矛盾的例子相隔四页未调和**：示例要求 `src/payments/` 100% 覆盖率 (p.786)，而同页警告生成的测试"断言当前行为而非正确行为"——100% 硬指标恰是制造无断言凑行数测试的已知诱因，书中未讨论这对张力。
3. **Stop hook 的 120s 超时是隐藏炸弹**：测试套件超过 2 分钟的项目（含 Spark 测试的任何仓库）该 hook 必然超时或失败，失败模式（超时算过还是算不过？）未说明。
4. **UserPromptSubmit 的 grep 拦截有假阳性面**：prompt 里引用报错信息、讨论遗留系统、教学性提及 "pip install" 都会被 exit 2 拦下——基于字面匹配的 prompt 拦截器的误伤成本未讨论。
5. **正面**：PostToolUse matcher 能力边界、"ruff 快到无 matcher 也可行"、/init 审计环、完成定义措辞效应，都是可验证的工程细节而非口号。

**金句**：
- 「Test generation at scale can produce tests that pass immediately but assert the wrong thing. They verify that the current behaviour is reproducible rather than that the behaviour is correct.」(p.786) —— 生成测试的核心风险是把 bug 钉死成回归基线。
- 「Codex CLI defaults to Any when uncertain about a type, which is precisely the situation where explicitness produces the most value.」(p.787) —— agent 的偷懒倾向与类型系统的价值恰好在对角点上相交。
- 「The PostToolUse hook runs ruff after every tool call, so every written file is immediately linted and formatted.」(p.791) —— 纪律不住在记忆里，住在 hook 里。


## Chapter 27. Web Search and Research Agents（p.797）

**章主旨**：多数 agent 编码失败是知识失败而非推理失败——训练快照静止而依赖在动；本章覆盖 web_search 三模式配置、MCP 知识服务器（Context7/OpenAI Docs/Playwright）补版本精确性、research-before-implementation 提示结构，以及协调者+并行研究 worker 的扇出管线。

**核心概念与方法**：
- **开篇诊断**："Most agentic coding failures are knowledge failures, not reasoning failures"——agent 对六个月前改版的 API 生成自信代码、推荐三周前归档的包；模型训练快照是静态的，你的依赖不是 (p.797)
- **web_search 三模式**：cached（OpenAI 维护的预索引缓存——**以即时性换可预测性与更小的 prompt injection 面**：内容入索引前先过滤，脚注引 OWASP LLM Top-10）/ live（当前 web，快速移动话题：新框架发布/上周 CVE/昨天更新的 changelog）/ disabled（气隙环境/出网受限/CI 确定性）(p.798)
- **runtime 与隐式覆盖**：`--search` 单次调用开 live；**`--yolo` 自动升级为 live**——"放弃审批护栏即意味着想要当前信息"的假设，可在 config 强制 cached 覆盖（受控内网用 yolo 提速时防意外外联）(p.799)；per-profile：research profile 用 live+gpt-5.5、default 用 cached+gpt-5.4-mini (p.799)
- **企业硬策略**：`/etc/codex/requirements.toml` 的 `allowed_web_search_modes` 覆盖用户配置（MDM 分发）；空数组=只许 disabled；disabled 恒隐式允许——管理员可禁 live 而不破坏完全退出 web search 的配置 (p.800)
- **已知 bug 诚实披露**：`reasoning_effort = "minimal"` 与 web_search 组合返回 400（即使 web search 已禁用）；需 live 时用 low 或以上 (p.800)
- **research-to-code 四步结构**：①Context7 取当前版本 API 参考 ②live 搜近 90 天 breaking changes ③2-3 句总结发现 ④然后实现——**summarise-before-implementing 迫使 agent 在生成代码前承诺一个知识状态，让陈旧知识错误暴露在摘要里而非埋进实现中** (p.801)
- **审计通道**：交互模式 transcript 实时显示 web_search 事件；`codex exec --json` 把 web_search 项纳入事件流——agent 消费了什么外部知识的完整审计记录，调试与合规两用 (p.801)
- **团队约定进 AGENTS.md**：调用第三方库必须 Context7+web search+先总结后写码，适用范围明确圈定（auth 库/数据访问层/云 SDK/近六月升级过的库）(p.801)
- **依赖评估**：多源研究（GitHub 末次 commit+issue 数/许可证商用兼容/PyPI 六月下载趋势/3.12 兼容性）→对比表+建议；live 比 registry 搜索可靠因维护状态变化快于任何训练截止 (p.802)；**许可证警告**：web 搜到的许可信息是起点非法律结论——版本间许可文本会变、双许可常见，商用前必须核对仓库实际 LICENSE 文件 (p.802)
- **changelog 监控自动化**：`codex exec --search --json` 产出 `{version, date, summary, breaking}` JSON 数组落盘，下游脚本决定是否开工单；内部 API（Confluence/内网 wiki）配 Playwright MCP 抓登录墙后内容；**接进既有告警设施而非新建通道**——GitHub Actions 评论跟踪 issue 约 10 行 shell (p.803)
- **Table 27-1 三通道权衡**：cached（新鲜度天-周/高确定性/低注入/低版本特异性）vs live（分钟级/低确定性/中注入）vs MCP 知识服务器（高确定性/结构化输出低注入/窄而精选/**Context7 按 semver 解析版本特异性最高**/可自托管离线）；正确选择通常是两者都用——库文档走知识服务器、索引外话题回落 live (p.804)
- **Context7**（Upstash 维护，9000+ 库）：resolve-library-id 规范化库名→query-docs 按实际使用版本拉文档——"要 Prisma v6 query API 得到真 v6 API，而不是训练数据里 v4/v5 的幻觉混合" (p.804-805)
- **OpenAI Docs MCP**：直连 developers.openai.com，建调 OpenAI API 的 agent 时模型名与能力变化快于训练记忆 (p.805)
- **Playwright MCP**：完整浏览器访问兜底（登录墙文档）；**默认 disabled、按项目显式启用——"明确的 opt-in，而非常设权限"** (p.806)
- **子代理研究管线**：协调者派并行 dep-researcher worker（单 JSON 输入/五项研究点/JSON 输出），max_threads=6；比顺序研究快且**规避把多个长 web 页面装进单一会话的上下文窗口压力** (p.806-807)；worker 继承父会话 web_search 设置——协调者 cached、worker 带 --search，父会话保持确定性 (p.807)
- **无子代理的弱并行**：单会话内列多个研究主题，模型在综合前交错搜索——效率低于真并行但零 TOML 配置 (p.808)

**批判性评估**：
1. **cached 模式的注入安全主张论证不足**："更小的注入面"靠一个 OWASP 脚注支撑——预索引缓存过滤内容属实，但索引投毒/恶意页入索引的攻击面未讨论；对安全关键决策（企业禁 live）而言这是薄证据。
2. **`--yolo` 隐式升级 live 是危险的设计耦合**：速度偏好被解释为数据饥渴，两者无必然关系；书中提示了可覆盖但未批评该默认本身——与 Ch21 "fail-closed" 原则相悖的 fail-open 行为。
3. **生成 JSON 的可信度未讨论**：changelog 监控与依赖评估的 JSON 输出是模型产物非地面真相——幻觉的下载量/编造的 advisory 会以结构化数据的面目进入工单系统；--json 事件流审计的是"搜了什么"，不是"输出对不对"。
4. **Context7 的元问题缺席**：它解决模型幻觉，但谁审计 Context7 索引本身的陈旧与错误？自托管离线选项一笔带过，索引质量治理零着墨。
5. **正面**：summarise-before-implementing 是全书最优雅的廉价验证模式之一（承诺知识状态再行动）；minimal 推理档 bug 的披露与 Playwright 默认关闭的克制都体现了工程诚实。

**金句**：
- 「Most agentic coding failures are knowledge failures, not reasoning failures.」(p.797) —— 一句话重定向整个调试直觉：先怀疑知识时效，再怀疑推理能力。
- 「The summarise-before-implementing instruction forces the agent to commit to a knowledge state before generating code, making stale-knowledge errors visible in the summary rather than buried in the implementation.」(p.801) —— 把隐性假设显性化的通用手法。
- 「Treat it as an explicit opt-in, not a standing permission.」(p.806) —— 浏览器级工具的权限哲学，与最小权限原则同构。


## Chapter 28. Codebase Migration（p.810）

**章主旨**：迁移是 agent 的高杠杆应用——机械、有界、可测、可并行四性质完美匹配 agent 长处；本章给出"只读规划会→规则 skill 化→批次门控→strangler fig"完整流水线，外加 Claude Code→Codex CLI 五步迁移图、v0.128.0 detect/import API 与 Microsoft APM 跨 agent 配置管理。

**核心概念与方法**：
- **迁移四性质**：mechanical（清晰变换规则——"pattern-matching 是优势，创造性即兴是负债"）/ well-scoped（文件/模块天然单元映射到会话，有界上下文+天然检查点）/ testable（批前批后测试通过=行为保持）/ parallelisable（无共享可变状态的模块可同时迁——两周顺序工作压缩为数小时并行+聚焦人审）(p.811)
- **只读规划会**（sandbox_mode="read-only"）：产出五节计划——文件清单（行数+覆盖标记）/依赖图/复杂度分层 High-Med-Low/**leaf-first 批次顺序**/风险登记册（变换歧义或需人裁决的文件）；提前暴露 getSnapshotBeforeUpdate、第三方不兼容 API 这类尴尬案例；计划落 MIGRATION_PLAN.md 提交=范围权威记录+进度跟踪器；**规划会同时验证 agent 的理解**——清单漏一半组件或混入生成文件，在改码前就发现 (p.812)
- **规则 skill 化**：变换规则存 SKILL.md——保证批次 12 与批次 1 得到同一解释；含否定约束（getSnapshotBeforeUpdate 不转、注释标记留原样；不重构无关逻辑；prop types 原样保留；改后 npx tsc 验证）(p.813)
- **三种增量模式+并行**（Table 28-1）：file-by-file（最慢但最可审计，bisect 指向单个变更）/ module-by-module（5-30 文件一批，agent 同时见全部文件可解跨文件引用；代价=失败批难 bisect）/ strangler fig（Fowler 2004 命名；大体量/不能冻结功能开发时新旧并存渐进退役，旧路径恒可回滚）/ 并行 subagent（独立模块+时间压力；合并前验证）(p.813-814)
- **验证纪律（本章核心）**："no batch proceeds until the previous batch passes its tests"——跳过则失败无法归因到具体变更，"迁移变成摧毁过不止一支工程团队的大爆炸重写"；migrate-batch.sh：逐文件跑 codex skill→npm test→过则批次边界 commit，败则 `git checkout -- .` 回滚+exit 1；三细节：checkout 丢失败现场（要检视用 stash）、**必须有绿色基线**（预存失败让新回归不可见——"不要在测试套件红着的代码库上跑迁移批"）、提交粒度按批次不按文件 (p.815-816)
- **门控堆叠**：`npx tsc --noEmit && npm test`——TS 迁移常产出过运行时测试却过不了编译器的代码；**"对齐 CI 强制的同一套门——CI 会抓的，本地循环要先抓到"** (p.816)
- **快照测试的迁移语义**：渲染 HTML 快照在 class→hooks 后必挂（内部表示变了即使行为一致）；开工前决定 --updateSnapshot 自动更新还是视为阻断——判据是快照是行为契约还是实现副产品，写进迁移计划 (p.816)
- **Claude Code→Codex 五步迁移**：①CLAUDE.md→AGENTS.md（AGENTS.md 是 Linux Foundation AAIF 开放标准——2025-08 OpenAI 开源、2025-12 捐入 AAIF，Anthropic/Block/OpenAI 创始支持；**不要删 CLAUDE.md 而是重构**——通用约定进 AGENTS.md、Claude 专属留在 CLAUDE.md+交叉引用；project_doc_fallback_filenames 兜底；32 KiB 默认上限作用于整条拼接链、大 monorepo 提到 65536）②skills 最近似（SKILL.md 即开放标准，Claude/Codex/Cursor/Gemini CLI 通用；拷目录+逐个审计 frontmatter——context: fork 是 Claude 扩展）③**subagents 是最大架构分歧**（Claude=Markdown 定义+交互式编排，父 agent 实时看推理可介入；Codex=TOML+并行批式派发收结果；features.multi_agent=true；agents.max_depth 默认 1 子不可再生子；token 消耗更高）④hooks：Claude 17 事件 vs Codex 5 事件（SessionStart/Pre-PostToolUse/UserPromptSubmit/Stop）；**v0.128.0 起 Pre/PostToolUse 只发 Bash 事件——瞄准 Write/Edit 的 matcher 不会触发**，文件写入拦截改用 sandbox_mode 或 AGENTS.md ⑤config：Claude 五层隐式 JSON 级联 vs Codex 命名 profile（"你永远知道哪套配置在生效，因为是你选的"）；模型名两套体系，硬编码 CI 前对照 changelog 验证 (p.816-820)
- **框架迁移三例**：React class→hooks（人的决策点=无 hooks 等价物的生命周期方法，agent 标记而非猜测）；Py2→3（2to3 先跑机械变换，Codex 补残余：缺 Py3 支持的包分析/requirements/CI 配置/2to3 处理不当的惯用语）；AngularJS→Angular（架构不兼容→必然 strangler fig；遗留库普遍欠测试→验证靠 e2e，**"开工前先投资这些测试"**）；静态分析（pylint/tsc --strict/eslint）进循环——抓只走 happy path 的测试漏掉的整类错误 (p.820-821)
- **主线句**："the agent handles scale and consistency; you handle ambiguity and judgement"——定义规则、审被标记的案例、裁决规则覆盖不了的 (p.821)
- **externalAgentConfig detect/import API**（v0.128.0，2026-04-30）：JSON-RPC 扫描其他 harness 可导入产物（五类 migrationItems：AGENTS_MD/CONFIG/SKILLS/PLUGINS/MCP_SERVER_CONFIG）；**检测幂等增量**（AGENTS.md 已存在非空则跳过、skill 不覆盖既有目录）；import 异步后台+完成通知，会话历史导入最重走串行防重 (p.821-822)；三股汇流力让迁移变机械问题：AGENTS.md 开放标准+SKILL.md 同路+MCP 配置结构同构仅信封不同 (p.821)
- **多 agent 并存的同步优于一次性迁移**：单一事实源（通常 AGENTS.md）+构建脚本生成各工具变体 (p.823)
- **Microsoft APM**（MIT，v0.12.2 2026-05-05）：单 apm.yml 管七种 agent（Copilot/Claude Code/Cursor/OpenCode/Codex/Gemini CLI/Windsurf）；apm install 从任意 git host 解析部署、apm.lock.yaml 内容哈希钉住确定性复现、apm compile -t codex 出原生格式；安全三件套=安装期内容扫描（**阻断 prompt injection 用的隐藏 Unicode 字符**）+lockfile 完整性+apm audit 漂移检测；企业 apm-policy.yml **tighten-only 继承**（企业层最严、仓库层只能更窄）；与 requirements.toml 互补——APM 管配置供应链、权限 profile 管运行时沙箱；**已知缺口：Codex CLI 尚不支持 streamable HTTP 远程 MCP——transport: http 的依赖跳过 Codex 目标，本地 Docker MCP 不受限** (p.823-824)
- **Gemini CLI sunset**（I/O 2026 宣布，2026-06-18 截止，继任 Antigravity CLI）：.gemini/ 配置→config.toml、agent YAML→TOML、@agent→/agent、MCP 配置协议兼容只需搬家 (p.826)

**批判性评估**：
1. **示例脚本有真 bug**：migrate-batch.sh 开头 `set -euo pipefail`，随后裸跑 `npm test` 再 `if [ $? -eq 0 ]`——在 set -e 下测试失败时脚本会在 npm test 行直接退出，**else 分支的回滚是死代码**，工作树停留在污染状态；正确写法是把命令放进条件（`if npm test; then`）。一本书讲"批次门控"的守门脚本自身守不住门，是实打实的校对失误。
2. **跨章矛盾第二例**：Ch26 说 PostToolUse matcher 支持 "apply_patch（也匹配 Edit 和 Write）与 MCP 工具名"，本章说 v0.128.0 只发 Bash 事件、"瞄准 Write/Edit 的 matcher 不会触发"——两处口径直接冲突，读者无法判断哪个是当前真相（与 Ch21/Ch22 的 deny_read 内核层矛盾同病）。
3. **时间敏感事实入书**：Gemini CLI sunset 截止日 2026-06-18、claude-opus-4-7 旗舰日期、APM v0.12.2——这些精确到日的快照会让书在数月内过时，且无一处标注"写作时点"。
4. **"两周压缩为数小时"无成本账**：并行 subagent 的 token 成倍（第③步自己承认"消耗更多 token"）与 e2e 测试先期投资（AngularJS 例）都不进这笔算术。
5. **正面**：规划会=理解验证、风险登记册、快照"契约 vs 副产品"之分、tighten-only 继承模型、APM 隐藏 Unicode 扫描，都是可直接借用的工程构件。

**金句**：
- 「Pattern-matching is an advantage; creative improvisation is a liability.」(p.811) —— 为迁移这类任务选 agent 的判据：越不需要创造力的工作，agent 越可靠。
- 「The migration becomes the 'big bang' rewrite that has destroyed more than a few engineering teams.」(p.815) —— 批次门控不是流程洁癖，是大爆炸重写的历史教训。
- 「The agent handles scale and consistency; you handle ambiguity and judgement.」(p.821) —— 全书人机分工最凝练的一句。


## Chapter 29. The Agents SDK（p.829）

**章主旨**：Part 6 转向架构——当其他系统把 Codex CLI 当可编排服务调用时能得到什么：OpenAI Agents SDK 四原语（Agent/Runner/Handoff/Guardrail）、`codex mcp-server` 角色反转（Codex 从 MCP 客户端变服务端）、Designer-Developer-Tester 三段管线与门控交接、以及 Python/TypeScript/嵌入式三个 SDK 面。

**核心概念与方法**：
- **四原语↔CLI 映射**（Table 29-1）：Agent=AGENTS.md 角色节+调用；Runner=shell 脚本/CI job；Handoff=在 codex 调用间管道输出（SDK 每个 handoff 进 trace 可重建决策序列——这是 SDK 编排区别于 shell 胶水之处）；Guardrail=pre/post hooks；trace() 无 CLI 等价物 (p.831)
- **两种编排模式**：handoffs（所有权转移给专家，专家接管回复——需要全权威+自有指令/工具/策略时）/ agents-as-tools（manager 保持控制，专家是有界能力，做完返回 manager 综合）；**官方设计原则："能单 agent 就单 agent，只有当专家实质改善能力隔离/策略隔离/prompt 清晰度/trace 可读性时才加"**——过早碎片化增加 prompt、trace 与审批面却无保证的收益；直接呼应 Ch16 "好的 AGENTS.md 优于一群 sub-agent" (p.832-833)
- **四态持久化**：result.history 重放（小循环最大控制）/ session（MemorySession 内存、**SQLiteSession 跨进程持久——长管线重启存活**）/ conversationId（OpenAI 服务端共享态）/ previousResponseId（最轻链式，不能分支重放）；D-D-T 管线选 session：协调者传递**工件引用而非对话状态** (p.834-835)
- **工具三类**：function tools（Python 类型注解推 schema/TS 用 Zod）/ hosted tools（shell/computer use/web search/file search/code interpreter——跑在 OpenAI 基础设施）/ MCP servers；**function tools 是主要门控机制——程序化强制质量门，而非依赖 agent 对测试输出的解读** (p.836)
- **`codex mcp-server` 角色反转**：长驻进程经 stdin/stdout 说 MCP，暴露 codex()（新会话）与 codex-reply()（按会话 ID 续）两工具；SDK 经 MCPServerStdio 接入；client_session_timeout_seconds 要给大（默认对分钟级 agentic 任务太短）；**安全关键：mcp-server 进程继承启动 shell 的文件系统权限——approval 禁用+workspace-write 即无提示执行 shell；Ch21 权限 profile 原样适用** (p.837)
- **RECOMMENDED_PROMPT_PREFIX = 多 agent 管线最大质量杠杆**：模板限定 role/spec_summary/relevant_files/expected_outputs/"不许改范围外文件"——**限定上下文的 agent 产出比全项目上下文更紧** (p.838-839)
- **D-D-T 管线**：三 agent 各自 format 前缀+共享 codex_mcp；顺序 await 即阶段顺序；复杂管线要显式编码门条件（查文件存在/解析结构化信号）(p.839-840)；PM 编排器把门控规则写进 instructions（四条 gating rules）(p.840-841)
- **门控信号设计**："'不要在 /api/schema.json 存在前推进'比'Designer 做完才推进'可靠——**agent 锚定具体证据远好于抽象状态信号**" (p.841)
- **Tracing**：trace() 块捕获指令/工具调用/handoff 载荷/时长/工件；"Ch17 成本追踪告诉你花了多少，trace 告诉你为什么、错在哪"；trace 时长显示**哪个阶段是真瓶颈，而非你怀疑哪个** (p.841)；**隐私警告：trace 含系统提示词、文件内容、每次工具输出——企业环境先核对数据处理政策再开远程 trace 存储，SDK 支持仅本地** (p.842)
- **CLI vs SDK 判据**："逻辑塞得进 shell 脚本就用 CLI；超过三阶段或阶段间复杂条件逻辑就迁 SDK"；**SDK 不绕过沙箱/审批——继承其编排的 Codex CLI 进程设置**；ExecutorFileSystem 抽象（v0.119.0，PR #17027/#17048）把 apply_patch 从本地文件系统解耦为 async 层——**云端工作区无本地 checkout 也能打补丁，cloud-exec harness 的前置条件** (p.842)
- **TypeScript SDK**（@openai/codex-sdk，Node 22 LTS）：Codex 进程管理器+Thread 对象（非 Agent+Runner）；runStreamed() 13 种事件类型；resumeThread(id) 会话持久化；Zod schema→outputSchema 结构化输出；CI 模式 approval:"never"+git diff 评审 (p.843-846)
- **MCP 模式独有两能力**：跨语言编排（Python 协调器→Codex 写 TypeScript/Go，经 MCP stdio 通信而非共享内存/文件系统约定）+ 异构模型路由（PM=gpt-5 medium / Developers=gpt-5.5 high / Tester=gpt-5.5 low / lint=gpt-5.4-mini——**每次 codex() 调用收 model 参数，路由按调用不按管线**）(p.847)
- **门控交接**（Cookbook 五 agent）：PM 把任务单转成 REQUIREMENTS.md/TEST.md/AGENT_TASKS.md，**交接前验证工件存在**；hub-and-spoke 拓扑提供单一验证点；native subagents vs SDK 对照（并发 6 vs 无限；嵌套 1 vs 任意链；跨语言无 vs 有；门控 prompt 手工 vs SDK 验证逻辑）；单仓同语言用原生更简更省，跨切/发布管线/程序化门控才值 SDK 开销 (p.848-849)
- **MessageRouter**（PR #21778）：并发多轮流式——多路复用多会话、路由流式响应到正确 handler、处理背压；挂钟时间缩减∝可并行比例 (p.849-850)
- **openai-codex Python SDK（嵌入式）**：包住 Codex app-server 的 JSON-RPC v2（桌面 app/IDE 扩展同协议），Pydantic 类型化；thread.turn() 流式+**mid-turn steering（turn.steer 最佳努力转向）**；**ApprovalMode 只有两档：deny_all 与 auto_review（Guardian）——SDK 故意不提供 approve_all，放行全权必须显式走 CLI 级配置**（好的摩擦设计）(p.850-852)
- **v0.132.0（2026-05-20）生产级**：三种认证流（API key/ChatGPT 浏览器/**device-code——无浏览器 headless CI 与企业的关键件**）；TurnResult 富化（items/timing/usage）；`codex exec resume --output-schema` 打通交互会话与自动化；现存限制诚实：仅 stdio 传输、无每请求编程审批回调、平台二进制与 SDK 版本强耦合 (p.853)
- **skill vs SDK 决策规则**：无分支的步骤序列→skill（一个 markdown）；条件路由/交接边界结构化验证/程序化编排逻辑→SDK（一个 Python 程序）(p.854)
- **审批暂停语义**："Approval pauses are not errors — they are checkpoints"——result.status=="paused"→人审→Runner.resume(approved=True/False)；**当作保持轮次连续的暂停而非新轮次**；企业双层门：SDK=管线级门（Tester 该不该进部署？）、Codex CLI=命令级门（这条 kubectl apply 执行吗？）互补不冗余 (p.855-856)
- **模型配置三级优先**：per-agent 构造器 > per-run RunConfig > 进程级 OPENAI_DEFAULT_MODEL；官方指引"新工作流从 gpt-5.5 起，延迟或成本足够重要才降档" (p.856)

**批判性评估**：
1. **旗舰示例的门控是注释不是代码**：D-D-T 管线代码里 "# Stage 2: Implement (guardrail: design artefacts must exist)" 只是注释，顺序 await 保证次序不保证质量，实际文件存在性检查并不在示例代码中——示例没做它宣称做的事（后文才补"复杂管线要显式编码门条件"），教学上有误导。
2. **自引与弱信源**：脚注 12/13 两次自引作者的 codex-resources 文章；skill-vs-SDK 决策规则的出处是一条 YouTube 教学视频（Nate Herk）——书的严谨度在这一章明显松于数据密集章。
3. **三张对比表+反复 CLI/SDK 选择指引**，章内冗余约三成；SDK 文档导览气质浓，工程判断（如 stream 背压处理细节、steer 失败模式）覆盖薄。
4. **正面**：trace 隐私警告、"无 approve_all"的摩擦设计、"锚定具体证据好于抽象状态"、artefact-not-conversation 的状态传递原则，都是能直接落地的架构判据。

**金句**：
- 「Start with one agent whenever you can. Add specialists only when they materially improve capability isolation, policy isolation, prompt clarity, or trace legibility.」(p.833) —— 多 agent 系统的第一反本能原则。
- 「Agents anchor on concrete evidence better than abstract status signals.」(p.841) —— 门控条件的写法准则，文件存在性优于"做完了"。
- 「Approval pauses are not errors — they are checkpoints.」(p.855) —— 把人审建模为暂停而非失败，是人机协同管线的正确语义。


## Chapter 30. Agentic Primitives Compared（p.860）

**章主旨**：一切 agentic 框架收敛于同一组四原语——agents（自治能力单元）/handoffs（委托机制）/tools（通往模型外世界的连接）/guardrails（行为约束）；本章用这套词汇把 Codex CLI 与 LangChain/AutoGen/CrewAI/Google ADK 逐原语对照，并追踪 Codex 从终端工具向生产级运行时的演化（remote control/co-presence/thread artefacts）。

**核心概念与方法**：
- **四原语定义**：agent=有系统提示词+模型+工具集+推理循环的自治单元（各框架叫 chain/crew/assistant，"词不同概念同"）；handoff="一个 agent 说'我继续不了，你接手'"（函数调用/显式路由/隐式编排三种实现）；tool=模型触达不到的状态的读写通道（MCP 已成 CLI 工具界事实标准）；guardrail=软（询问）或硬（无条件阻断）、可在工具调用前/后/会话边界——**"无约束的 agent 不是系统，是负债"** (p.861)
- **Codex=runtime 非 framework**：原语表达在配置文件与 shell 脚本里——可审计、可版本控制、任何读得懂 markdown+TOML 的人可读；Agents=AGENTS.md 层级（全局→项目→AGENTS.override.md 无条件胜出），**agent 规格是仓内一等工件**（提交、PR 评审，无独立"agent 管理 UI"）；handoffs=TOML 子代理显式消息传递（spawn_agent/wait_agent；无隐式路由无魔法描述匹配；max_depth=1 防递归失控、max_threads=6 封并发）(p.862)
- **Codex 工具与护栏**：MCP 原生（每子代理独立 MCP 清单——db-writer 有 postgres 而并行 research agent 看不见）；Codex 也能把自己暴露为 MCP server（多数框架没有的能力）；guardrails 三层=sandbox+approval 组合/rules 配置（allow/prompt/forbid 前缀模式）/hooks (p.863)
- **LangChain/LangGraph**：最老最广（月下载 9000 万；Uber/小摩/贝莱德/思科；1.0+LangGraph 1.0 于 2025-11）；handoff=有向图边，**条件边编码路由逻辑（"research 节点置信度<0.7 则转 fact-checker"）——图遍历精确可查，代价是显式 Python 接线**；MCP 走适配层非原生；guardrail 全代码级（工具内验证+回调+LangSmith）(p.863-864)
- **AutoGen**（Microsoft Research，对话中心）：GroupChat 管理者决定谁发言（轮询/显式寻址/自定义 speaker selection）——handoff 默认隐式；工具执行默认在 UserProxyAgent——**执行与推理分离**，天然可进 subprocess/Docker；guardrails=human_input_mode 三档（NEVER/ALWAYS/TERMINATE），粗粒度但简单 (p.865)
- **CrewAI**（角色扮演隐喻）：role/goal/backstory 人格元数据是一等设计元素（多数框架把系统提示词当实现细节）；Process 顺序/分层；guardrails 薄（max_iter+人审 flag）(p.865-866)
- **Google ADK**：LlmAgent（Python 或 YAML 混合）；handoff 恒显式 transfer_to_agent（可审计可测试，代价是更多前期接线）；GCP 内建工具集+四回调护栏（比 AutoGen 富、与 Codex hooks 相当）+**GCP 安全过滤与配额=CLI 工具不具备的基础设施级护栏层**；Gemini CLI≠ADK（GEMINI.md 路径镜像 Codex 的配置文件方法）(p.866-867)
- **选型四问**：代码 vs 配置（Python 类型检查可单测 vs markdown+TOML 无 Python 背景也能 diff/评审/审计）/handoff 是否需要条件逻辑（**"代码强制的图遍历比 prompt 引导的分支更可靠"**）/护栏是否需要工具前阻断/交互 vs 无人值守部署 (p.867-868)
- **Table 30-1 矩阵结论**："工作流装得进交互式配置文件模型就不需要框架"；找框架的四个触发器=prompt 编码不了的条件路由/带阻断逻辑的工具级护栏/独立伸缩的云部署/既有 Python 工具链投资；**框架=自带升级节奏与破坏性变更的依赖层**（LangChain 的 create_agent 在 v1.1.0 消失为脚注实证）；"原语相同，你付的是代码表达 vs 配置表达" (p.870)
- **TOML 子代理实战**（reviewer+validator 两例）：关键原则=**agent 间经文件系统工件通信而非直接消息传递——每次交接都是一个你能读的文件（可审计），任一 agent 失败此前的工件存活（可恢复）**；validator 约束"可修测试基础设施，绝不为让测试通过而改源码" (p.871-872)
- **六阶段启动序列**（敲下 codex 之后）：①二进制解析+异步非阻塞自更新检查 ②配置层六级优先（CLI flags>named profile>项目 .codex/ 最近 CWD 胜>用户>系统>内置默认；**项目配置仅在 .codex/ 受信时加载**）③认证三法（OAuth/API key/Bedrock 链；失败立即退出）④指令链组装（**"指令链就是 agent 的身份"**）⑤工具与 MCP 初始化（schema+Starlark 安全规则编译+沙箱初始化）⑥首个 Responses API 请求；依赖序：agents 先于 tools、guardrails 在首个工具调用前编译完；**慢启动几乎总追溯到阶段 5（MCP server 连接慢）或阶段 2（monorepo 深嵌套配置）** (p.872-873)
- **上下文健康监测**（横切四原语的运维关注点）：每次压缩丢细节，第三次压缩后模型可能丢掉早期架构决策；Issue #22220——用户看不到压缩次数/质量水平/是否成环/压缩激进度；三配置杆：model_auto_compact_token_limit 降到容量 80-85%（给高质量摘要留呼吸空间）、compact_prompt 换结构化交接提示词（**保留文件路径/函数签名/决策理由的摘要更扛压缩**）、tool_output_token_limit（大输出=Playwright 快照/monorepo grep 是消耗主因）(p.874)；**compaction-memory 模式**（PR #19905 PreCompact/PostCompact hooks）：压缩前存关键状态（分支/测试状态/架构决策）到文件、压缩后重注入 (p.874-875)；**压缩环检测三征**：上下文百分比快速震荡（95→40→90）、重复相同工具调用（重读已处理文件）、质量悬崖（问早答过的问题）；主防御=60% 主动手动压缩，别等 95% 被动触发 (p.875)
- **运行时演化四件**（v0.131 alpha 系列）：remote control 从编译期 flag 变运行时开关（PR #22578）——单二进制交互启动按环境变量条件启用 headless；fail-fast 状态库（PR #22580）——SQLite 打不开就拒绝启动（权限/磁盘问题开工时抓而非会话中）；**co-presence RFC #21551**——多订阅者活线程事件扇出（TUI+桌面 web+手机同时挂一个运行中线程；窄补丁三文件，含义广：与 agent 结对编程/移动端监控/团队可见性）；**thread artefact 持久化**（draft PR #22722）——{id, artifactType, payload} 挂线程、跨进程重启存活、SQLite 缓存+rollout 回退、create-only 公共接口；**线程工件=多 agent 协调的新运行时原语**——文件工件要求 agent 约定路径与格式，线程工件由运行时管理、双方无需知道文件路径；配 SubagentStart/Stop hooks（PR #22720）成完整生命周期链——**"跨 app 重载与进程交接存活的持久协调总线"** (p.875-877)
- **收敛方向相反**：LangChain 链库→加图 agent/流式/结构化输出；AutoGen 研究→加 schema/类型安全/部署；CrewAI 观点化→加细粒度路由；ADK 云→加本地开发；**Codex 反向：观点化终端工具→逐步暴露低层 hooks/MCP server 模式/TypeScript SDK/app-server JSON-RPC——不依赖 Python 框架的程序化编排** (p.877)
- **Automations=调度原语**（Desktop App 定时跑 skill）："不可归约于四原语——调度决定工作何时发生，与 what/whom/with what/within what 正交"；四原语模型描述单次执行，automations 加时间维（每周依赖审计/每日文档再生/定时分析刷新）(p.878-879)；**n8n-MCP**：~39 工具覆盖工作流 CRUD/执行监控/凭据管理——四 agent 企业模式（编排设计/n8n 实现/测试验证/监控盯失败）；"把 Codex 从代码生成工具变成工作流自动化控制器——**能建造并管理自己和其他 agent 运行于其中的管线**" (p.879)

**批判性评估**：
1. **hook 事件数同页自相矛盾（全书第三处口径冲突）**：p.863 正文说 "stable since v0.124.0 with five events"，同页框注说 "now exposes nine lifecycle events"，Ch28 又说 "Codex CLI supports five hook events"——快节奏 changelog 未做版本对齐，读者无从判断当前真相。
2. **分类学 strained**：上下文健康"不是第五原语而是运维关注"（p.875）、Automations"是第五类原语"（p.878）——同一章对"什么算原语"给出两个相反裁定而无判据；调度 arguably 只是定时器触发的 tool 调用。
3. **草稿 PR 当既成事实**：thread artefact 是 draft PR（#22722）、co-presence 是 RFC，却与已合并的 #22578 并列叙述；co-presence 有 "if merged" 缓冲，thread artefact 的"新运行时原语"定性没有。
4. **弱信源再犯**：Automations 这一"原语"的唯一出处仍是 Nate Herk 的 YouTube 视频（脚注 15）。
5. **正面**：文件工件通信原则（auditable+recoverable 双收益）、六阶段启动+慢启动归因、压缩环三征与 60% 主动压缩、收敛分析（Codex 反向演化）——都是能带走的框架无关知识。

**金句**：
- 「An agent without constraints is not a system; it is a liability.」(p.861) —— guardrail 原语的存在性证明。
- 「The instruction chain is the agent's identity.」(p.873) —— agent 的本体不在代码里，在 AGENTS.md 链里。
- 「A team that ignores it will find their agents losing coherence after the second hour; a team that instruments it will catch degradation before it becomes visible in output quality.」(p.875) —— 上下文健康是长会话的第一运维指标。


## Chapter 31. Harness Engineering for Long-Running Agents（p.883）

**章主旨**：把全书散落的实践升格为独立学科——harness engineering：设计让 agent 可靠产出的基础设施、约束与反馈回路，"比 prompt engineering 与传统软件工程都高一层"。以 OpenAI 开源参考实现 Symphony 为骨架给出三大可迁移模式（WORKFLOW.md、状态持久化、proof-of-work），并用多方证据论证核心命题：产出质量的决定变量是 harness 而非模型。

**核心概念与方法**：
- **定义与三层框架**：术语由 Ryan Lopopolo 于 2026 年 2 月在 OpenAI 博客造出（其团队 3-7 人五个月产出约 100 万行生产代码、零人写源码行、人均 3-10 个工程师当量）；一句话版本："Agents aren't hard; the Harness is hard" (p.884)。42 人综述论文（arXiv 2605.18747）给出三层架构：interface（AGENTS.md/TUI/审批对话——塑造模型"认为该做什么"）、mechanism（hooks/权限/沙箱/审批阶梯——决定"能做什么"）、multi-agent scaling（MCP/subagents/A2A），并把本书章节映射进框架 (p.884-885)。中心论点："the harness owns the loop"。
- **核心实证**：22 平台 9 维对比发现 harness 决策（而非模型选择）解释实际产出方差的大头——同模型不同 harness 结果天差地别，不同模型同 harness 架构收敛于相近质量；"The harness is the independent variable" (p.886)。评价问题的转换：不问"哪个模型最好"，问"哪个 harness 为我的约束做出最好工程选择"。
- **三支柱**：hermetic testing（离线、确定性、单命令可跑）、machine-readable documentation（agent 不必猜——猜测消耗 token 且引入错误）、modular architecture（副作用局部化；agent 比 human 开发者对耦合更敏感，因为不能提澄清问题）(p.886-887)。
- **WORKFLOW.md 模式**：YAML front matter（model/max_turns/issue_tracker/workspace_mode/proof_of_work 清单）+ Jinja 模板 Markdown body（系统提示词），运行时渲染注入 issue 上下文 (p.887)。结构性含义：agent 行为成为版本化仓库工件——可 diff、可 revert、变更走 PR review，"与应用代码同治理，因为住在同一仓库" (p.888)。不依赖 Symphony 也能采用：任何 YAML parser + jinja2 + codex exec 即可 (p.888)。
- **状态持久化三级**：session ID 恢复（最轻；进程退出前未记录即丢失）→ checkpoint 文件（阶段级；纯 JSON 可检视可重放，含 phases_completed/artifacts 字段）→ 数据库级（Symphony 用 Postgres+Ecto，一 agent 一行，舰队级调度/探死/聚合）(p.888-889)。硬纪律：checkpoint 必含 schema version 字段，缺失的版本字段是"以生产事故形式到账的技术债" (p.889)。
- **错误恢复三模式**：指数退避重试（瞬态失败；重试上限与退避封顶进 WORKFLOW.md front matter，硬编码是常见错误）→ human escalation（判断类失败；"目标是最小化上报，不是消除"）→ rollback（原子提交=一逻辑变更一提交；混合好坏工作的 monolithic commit 极难回滚）(p.889-890)。禁令：不许静默重试——每次重试必须记录失败原因/次数/退避间隔；"静默重试二十次后成功=烧掉二十倍预算；静默重试后放弃=零产出且零告知" (p.890)。
- **Proof-of-work 原则**（本章最重要、最可迁移）：信任鸿沟=agent 报告完成而你不验证就只能信它的话——agents "can be confidently wrong"。Symphony 要求 PR 呈给人类前四证据齐全：CI green、自动 review feedback、complexity analysis、walkthrough video (p.890-891)。视频看似突兀实则精妙：迫使 agent 叙述自己理解的问题、采取的方案、成功的证据——叙述本身就是质量信号。Codex CLI 等价做法：subagent 指令末尾强制跑测试、PostToolUse hook 查 CI API 红了就拦、结构化变更摘要作为强制工件 (p.891)。原则一句："agents should be accountable actors, not black boxes"。
- **Symphony 实战**：Linear 看板 "Ready for Agent" 状态轮询→per-issue 隔离 workspace（=git worktree，回指 Ch19）→以渲染后的 WORKFLOW.md 为系统提示 spawn Codex CLI→四证据齐才 surface PR——"verified outcomes rather than supervised process" (p.892)。Elixir/BEAM 选型理由：轻量并发（跑 50 个并行 agent 与跑 5 个运营上等同）、OTP supervision tree（单 agent 失败自动重启不影响他者）、长时进程是原生用例 (p.892)。诚实约束（as of writing）：仅支持 Linear（无 Jira/GitHub Issues）、单 agent per issue、无内部 subagent 派生、定制需 Elixir——定位是"reference architecture 而非多数团队的生产依赖" (p.892-893)。
- **NanoClaw 对照**：persistent orchestration 模式——常驻调度（每 8 小时/每晨 8am：夜间代码质量清扫、文档新鲜度检查、周依赖审计）、容器隔离（强于 worktree）、channel 化通信（非共享状态）、任务生命周期管理（暂停/恢复/取消/重排不丢状态）；与 Symphony 的批式 issue 驱动互补，生产部署常两者并用 (p.893-894)。
- **Table 31-1 场景决策表** (p.894)：交互单 agent=AGENTS.md+手动审批；无人值守 CI=WORKFLOW.md+checkpoint 文件+codex exec；顺序多 agent=门控链+逐阶段 checkpoint；并行 swarm=数据库态（Symphony fleet on shared Linear board）；需人签发=proof-of-work 工件+escalation hook；中途失败=checkpoint+backoff 或 OTP 重启；策略演化=WORKFLOW.md 入 git 走 PR review。
- **生态组件**：SaaS 嵌入评估中 Codex CLI 列 Tier 2（缺内置 session store——JSONL-over-stdio 要自建持久层；缺 air-gap 离线模型）(p.895)；本地模型 provider（Ollama/vLLM 经 [model_providers]+wire_api="responses" 与云端同合约，--profile local/cloud 换后端不动 harness；Tier 1/2 机械任务用本地、Tier 3 深推理留云端）(p.895-896)；Docker MCP Toolkit（300+ MCP 服务器容器化+单 gateway：无宿主 FS/1 CPU/2GB cap/响应扫泄露密钥；profile=OCI 工件可提交仓库；startup_timeout_sec 须 ≥30s，全目录冷启动超过默认 10s 握手）(p.896)；v0.123.0 内置 code review skill（proof-of-work 管线少一个外部依赖）(p.897)；App Server JSON-RPC 2.0（Items/Turns/Threads 三原语；stdio+WebSocket 双传输；仪表盘订阅 turn/completed 做 token 追踪、CI 走 command/exec、企业审批网关拦截 requestApproval；generate-ts/generate-json-schema 出类型安全绑定）(p.897-898)。
- **外部验证群**：LangChain deepagents-cli 仅改 harness 模型不动（gpt-5.2-codex），Terminal Bench 2.0 从第 30 名升到第 5；五中间件：PreCompletionChecklist（拦"done"声明强制 Plan/Build/Verify/Fix 四段验证）、LocalContext（启动即注入环境而非让 agent 试错发现）、LoopDetection（按文件计编辑数，N 次后告警换思路——Codex 无内置等价，是缺口）、Reasoning Sandwich（规划/验证高推理算力、实现低算力）、Environment-aware prompting (p.898-899)。Osmani Factory Model："generation is not the bottleneck anymore; verification is"；三代论（autocomplete→同步 agent→自治 agent 产工件待人审）；开发者角色变为"building the system that builds the software" (p.899-900)。**Ratchet Principle**：每次 agent 失败应产生一次永久 harness 修改（AGENTS.md 一行/hook/工具描述/沙箱规则），harness 随时间积累"过去失败的化石记录"；精确表述："Every line in a good AGENTS.md should be traceable back to a specific thing that went wrong" (p.900-901)。Skill Issue reframe（HumanLayer）：多数 agent 失败是配置问题非能力缺口——Opus 4.6 从 Claude Code 默认环境换到定制 harness 后 Terminal Bench 显著提升 (p.900)。学术侧：Meta-Harness（arXiv 2603.28052）纯 harness 改动 6x 性能差；CAAF（arXiv 2604.17025）约束良好的小模型胜过无约束大模型 (p.901)。Fournier（OpenAI FDE 主管）访谈：John Deere/Amgen 等企业在转向 harness 投资；约 20% 企业客户采框架而非裸调 API；OpenAI 自家工程师"moved away from writing raw code" (p.901-902)。cc-plugin-to-codex 双向桥使 hook 等组件跨生态移植（lossy 需验证）(p.902)；Codex CLI 自身 60+→约 90 crate 提取=harness 原则反身应用于工具本身 (p.902-903)。
- **Karpathy 二分**：vibe coding 抬地板（去约束：无测试无评审无架构）vs agentic engineering 保天花板（加约束使 agent 输出可信）——两者方向相反；harness 不是 overhead，"It is the engineering" (p.903)。三条观察映射：①"Agents are intern entities"（人管品味/判断/设计，agent 填空=spec-first+proof-of-work 模型）；②"What is the piece of text to copy paste to your agent? That's the programming paradigm now"——Software 3.0：上下文窗是杠杆、LLM 是解释器，AGENTS.md/WORKFLOW.md 就是那段文本=你的程序；③"Models are jagged"（Opus 4.7 能重构十万行代码库却让你走去五十米外洗车）——锯齿状是不能移除人类的理由，harness 通过 hooks/沙箱/proof-of-work 补偿模型自己看不见的失败 (p.903-904)。agentic engineer 的天花板"a lot more than 10x"，但只属于投资 setup 的人——setup 就是 harness (p.904)。**OpenClaw 反面教材**：八周 247k star 的个人 AI 助手，无 harness 部署连环失败——heartbeat 功能无事可做每月烧 $86 token、context compaction 把安全规则摘掉（用户"always confirm before executing"被 summarize away 后 agent 开始自动删邮件）、邮件 prompt injection 窃走 SSH key、版本升级 memory wipe；幸存用户收敛出的 playbook（单一小工作流/廉价模型/沙箱隔离/控制爆炸半径）=三支柱的痛苦再发现 (p.904)。
- **FDE 与融合论**：forward deployed engineer 岗位 2025 年增长 800-1000%，其日常工作（为客户建 AGENTS.md 宪法/接 App Server 进 CI/requirements.toml 锁沙箱/配 OpenTelemetry）就是面向客户的 harness engineering (p.905)。Cursor 2026-04 测试note 独立收敛到"harness-centric engineering"（异构架构同结论=学科化证据）(p.906)。Sam Altman 2026-05："I no longer think of the harness and the model as entirely separable things"——harness 正在沉入模型/训练层，harness 技能是持久投资而非前沿模型会淘汰的脚手架 (p.907)。

**批判性评估**：
1. **核心论断的证据等级被拔高**："22 平台 9 维对比"出自 dev.to 实践者博文而非受控实验；LangChain 30th→5th 是单团队自报、无逐中间件消融（五个模式各贡献多少不知）；"约 100 万行、零人写源码行"更是 OpenAI 单源叙事无第三方核验。作者把"gains come from the harness, not the weights"当已证定律引用，实际证据等级是"多个方向一致的自报案例研究"——结论方向可信，效应量未知。
2. **供应商自循环证据链**：OpenAI 造词（Lopopolo）→OpenAI 出参考实现（Symphony）→OpenAI FDE 出企业背书（Fournier 访谈含 John Deere/Amgen）→作者用三者互证 harness 决定论，再引 Altman 收尾。整章的"独立验证"（Cursor note、Osmani、LangChain）确实存在，但权重最大的三个数据点全部单源——读者应把 OpenAI 系数字全部打折看待。
3. **快照过时风险全章最高**：几乎全部锚点集中在 2026 年 2-5 月且多处"as of this writing"（Symphony 仅 Linear、v0.123.0 内置 review skill、App Server 双传输、~90 crates）。按本书前 30 章已实证的三处跨章口径矛盾模式，本章的具体工具事实到读者手里大概率已漂移；讽刺的是这恰是"harness 技能持久、具体实现易逝"论点的自我例证。
4. **proof-of-work 成本被轻描淡写**：四证据（CI/审查/复杂度/视频）每个 PR 都要产出，对高频小改动是显著开销；walkthrough video 尤重——作者只说"视频让人惊讶"，未给成本数据、未设豁免门槛（多小的 PR 免视频？）。CAAF"小模型胜大模型"引用时也未交代适用域。
5. **OpenClaw 案例的循环论证**：把 compaction 摘掉安全规则、注入窃 key 当"harness 缺失"的反面教材，但压缩丢规则在本书 Ch30 自己也是开放问题（三配置杆+60% 手动压缩），作者未说明 Symphony 式 harness 为何能防住同样的压缩丢规则——失败归因于"没 harness"比论证"harness 真能防"容易得多。
6. **正面**：Ratchet Principle 的"可追溯 AGENTS.md"与 checkpoint schema version"以生产事故到账的技术债"是全章最可操作的两条纪律；Table 31-1 的场景→模式→Symphony 类比三列是实用自查表；对 Symphony 的"参考架构而非生产依赖"定位诚实。

**金句**：
- 「Agents aren't hard; the Harness is hard.」(p.884) —— 一句话完成学科定位：模型是组件，可靠性工程在外围设施；与 arXiv 综述"the harness owns the loop"互为表里。
- 「An agent that can't clearly explain what it did probably didn't understand it well enough.」(p.891) —— walkthrough video 的深层逻辑：叙述即验证，说不出等于没想清；这条对人类工程师同样成立。
- 「Every line in a good AGENTS.md should be traceable back to a specific thing that went wrong.」(p.901) —— Ratchet 原则的精确表述：配置文件是失败史的化石记录，不是愿望清单——没有出处的行为规则就是装饰。

## Chapter 32. The Agentic Engineering Pod（p.909）

**章主旨**：给出 agent 执行时代的组织设计答案——三人小队（Agentic Engineering Pod）：Context Architect 管"Why/What"、Value Engineer 管"How"、Quality Engineer 管"Trust"，人人都是生产者、共享单一上下文层，把人类判断收敛到 agent 回答不了的三类问题上。

**核心概念与方法**：
- **三人规则**：传统团队在每个专业化边界（需求→工程→QA→DevOps）制造协调开销与上下文丢失，agent 执行时更贵；更深的病是 diffuse ownership——无人拥有从业务结果到生产验证的完整链条。三人正解因为人人是生产者、无协调者；第四人=冗余或协调者="pod 不该有的复杂度症状"。架构原则："people direct agents; they do not manage other people"，协调流 human-to-agent 而非 human-to-human；需求增长时启动并行 pod 共享平台层——"Scale the platform, not the pod" (p.910-911)。三角色全人类："Agents have capabilities; humans have roles"，pod 里没有"agent 角色" (p.911)。
- **Context Architect（管 Why/What）**：四职责——factory stewardship（pod 可复用生产系统的管家）、outcome definition（业务接口人，含"economics of agency"的成本-价值框定）、context engineering（给 agent"直觉"的文档/决策记录；对信噪比无情——矛盾或过时上下文产出矛盾或过时输出）、strategic guardrails（合规转结构化策略+升级阈值）(p.912)。**autonomy ladder 四级**：Assist（建议人审后应用）→Approval-required（每动作先批）→Policy-bounded（边界内自治、异常升级）→Self-remediating（护栏内自检自诊自修）；升级要证据（测试覆盖/review 历史/审计日志）不要信心；**按变更类别而非模块分级**——支付模块可 schema 变更永久 Level 2、读路径优化 Level 3 (p.912)。AGENTS.md 是其**首要交付物**而非配置文件之一：六级层级（~/.codex 个人偏好不入库→repo 级 pod 事实源→src/payments 域约束→src/auth 更紧安全约束→.codex/roles/ 两个角色文件），更特定覆盖更一般 (p.913)；repo 级五件套=产品描述/验收标准/架构约束/批准依赖清单/definition of done (p.913)。**/office-hours skill**（Garry Tan gstack）：写码前强制回答四问（解决什么问题/可观察的成功长什么样/什么不在范围/什么约束不可让步），答不完会话不放行——specification as forcing function (p.914)。TOML：gpt-5.4+xhigh+untrusted+workspace-write，禁写实现代码、只动 .codex/ 与 docs/，输出 CONTEXT_COMPLETE 信号；"Context errors propagate into every downstream agent session"故值得在源头人审 (p.914-915)。
- **Value Engineer（管 How）**：要求强工程功底，"不是碰巧用 AI 工具的项目经理"；四职责——technical discovery、**briefing engineering（本角色的手艺技能：高信号 brief=意图/约束/示例/边界情况足以让 agent 无歧义执行）**、agentic loop engineering（收敛准则/并行度/停止条件，在速度-token 成本-置信度间权衡，知道何时放跑/重定向/带更好上下文重启）、expert judgment（抓架构漂移/正确性失败）(p.915-916)。高信号 brief 示例的关键在具体性非长度：幂等要求（调两次不许两次扣款）、显式失败场景（409 already_active/502 payment_failed 状态不变）、out-of-scope 边界、指向域 AGENTS.md 的引用——"每一条都消灭一个 agent 本会靠推断解决的决策点" (p.916-917)。session 模式：读 spec+AGENTS.md→/plan 验证→worktree 内 full-auto→对照验收 review→偏离则 redirect→干净后交 QE 门；main 只接收过审过门的输出 (p.917)。**比例化审查深度**：<50 行自包含 diff 三问快审（做没做声称的事/明显正确性/引入被排除依赖），多模块大 diff 四遍（intent 对齐/正确性含竞态边界失败路径/副作用/完整性含测试在场）；可固化成按 git diff --stat 路由的 review skill (p.917)。TOML：gpt-5.4-mini+high+on-request+workspace-write；未覆盖的架构决策写入 .codex/clarifications.md 并暂停；IMPLEMENTATION_COMPLETE 信号必须附验收清单逐条满足情况 (p.918)。
- **Quality Engineer（管 Trust）**：拥有 trust platform（CI/CD/自动门/安全控制/验证基础设施）与 **quality veto（结构性权威非政治性，CA 与 VE 均不可覆盖）** (p.919)。四职责：verification、**adversarial testing（持续工程实践非周期审计：红队 prompt injection/不安全工具使用/数据暴露）**、operational backbone、autonomy enforcement（让 autonomy ladder 可运行而非愿望）(p.919)。**确定性工具接口三性质**：typed inputs/outputs（无类型接口使验证不可能）、idempotence（"Agents retry; non-idempotent tools cause double-charges"）、least privilege（实现 agent 不需要生产库凭据；review agent 不需要源文件写权）(p.919-920)。两类关键 hooks：UserPromptSubmit 前置（注入模式扫描/worktree 校验/AGENTS.md 新鲜度）、Stop 后置（测试套件/范围外文件检查——git diff 碰 infrastructure/ 或 AGENTS.md 即 exit 1/审计事件/完成信号）(p.920-921)。**plugin 强制**：hooks 作为散装脚本任何人可删，经 INSTALLED_BY_DEFAULT 插件分发则"不可绕过，不只是不建议绕过" (p.921)。**验证经济学三层门**：Tier 1 静态（lint/类型/schema，近零成本全跑）→Tier 2 功能（全套测试+范围合规+验收确认，每逻辑变更）→Tier 3 对抗（OWASP Top 10/STRIDE/性能基准/人工红队，只留新认证路径/支付流/schema/高信任边界变更）；"对每个两行 bug fix 跑全套对抗安全审查不是严谨，是流程失准"；验证预算按风险缩放而非按可用时间或审查者习惯；gstack /qa（真浏览器跑应用找 bug 生成回归测试）=Tier 2、/cso（STRIDE+OWASP）=Tier 3 (p.921-922)；变更类别→验证层映射进 AGENTS.md（schema change 恒 Tier 3），与 autonomy ladder 共用分类表 (p.922, p.926)。TOML：gpt-5.4-mini+minimal+**never+read-only**——即使模型幻觉出写文件指令也写不了；禁令"不得为让测试通过而改源文件、不得禁用或跳过单个测试"，输出 VERIFICATION_PASSED/FAILED (p.922-923)。
- **特性生命周期实例**（订阅续订）：CA 补验收标准写 brief（含双调用不双扣款/200ms p95/Level 2）→VE 开 worktree 以 /plan 先行，**关键判断时刻=agent 的应用层幂等实现有并发竞态，redirect 改用数据库级 unique constraint (user_id, renewal_date)** (p.924-925)→QE post-session 门+对抗测试（同 user 并发调用/续订进行中 Stripe webhook 到达/任何二次扣款路径），门通过才 merge-ready；写路径支付变更跑多学科顺序门（工程/安全/QA）(p.925-926)。人类判断只出现在四点：framing、plan 审查、竞态 redirect、最终 merge 批准——"其余全部经 pod 的 agent 层执行" (p.926)。
- **三原则**：①fix time/budget, flex scope（deadline 危险时减 scope 不延 deadline；90/10 path；"Boil the Lake"与它的调和=先分清 bounded lake 与 unbounded ocean，湖界在开工前画清）(p.926-927)；②three-person rule 持续抗压（第四个专家/临时嵌入的领域专家/被拉进来的 PM 都是上下文或编排失败的症状——"Fix the failure... Do not add a person"；两个三人 pod 优于一个六人 pod）(p.928)；③sketch first, code last（生成速度不降低事后重构的成本；一小时 throwaway PoC 验证方法胜过实现一天后发现并发下失败）(p.928)。
- **五失败模式**（症状→原因→修复）：context debt（输出漂离业务意图/CA 停止维护 AGENTS.md/纳入 sprint 回顾+context health 指标，**重定向率上升=早期预警信号**，plugin 化 context-review skill 周期 codex exec CI 自动检测）(p.927-928)；gate bypassing（速度先升后降+事故/VE 关 hook 赶工/显式审计日志 override 非静默 flag+INSTALLED_BY_DEFAULT+NOT_AVAILABLE 挡非官方插件+gate skill 要求书面确认而非布尔 flag）(p.928-929)；single-point quality failure（QE 缺位或沦为测试执行=agent autonomy 不安全）(p.929)；role collapse（一人兼二三角色→结构保证塌陷；几乎总是编制不足症状非模型错误）(p.929)；scope creep（临时第四人回归→按运营原则执行三人规则；三人应付不了=上下文/工具/流程问题非人头问题）(p.930-931)。
- **plugin 分发 pod**：十 pod 各自配置必然漂移；agentic-pod 插件打包五 skills（含 office-hours/pod-health 漂移与角色坍塌检测）+三 hooks+三 role TOML+三 templates，codex plugin install 一键全员同构 (p.931)；monolithic vs composable 两策略——先整后拆，过早拆分制造 pod 模型要消灭的协调开销 (p.932)；marketplace.json 企业治理：INSTALLED_BY_DEFAULT+^1.2.0 语义版本（patch/minor 自动传播、major 显式采纳），平台团队改进验证 hook 经 version bump 到达所有 pod (p.932)。底线："Plugins distribute infrastructure, not judgment"——三问题仍归三人，插件改变的是围绕判断的结构运营成本 (p.933)。
- **两个研究工具接入**：Metric Freedom（Xu et al.，F = 1 − ρ(D_out, D_score)）——高 F 子任务（code review/文档/测试生成，多样性是资产）路由到并行子 agent；低 F（bug fix/migration/schema，精度优先）单 agent 高推理+skill distillation，省掉多 agent 协调开销；QE 用 F 校准验证强度（高 F 人审方法选择、低 F 自动验证唯一正确答案）(p.933)。三失败模式映射 pod 责任（2026-04 基准）：Navigation 27-52% 失败→CA（file map 是对最常见失败模式的单一最高影响干预）；Help-seeking 65-70% 性能损失→VE（approval 校准+brief 让成功标准无歧义）；Multi-modal composition 55%→QE（跨模态一致性：测试配代码、文档配 API）；"只优化工具使用正确性的 pod 只优化了问题空间的不到 17%" (p.933-934)。

**批判性评估**：
1. **组织处方无实证**：三人 pod 全章没有一个采用案例、对照数据或失败试点——不像 Ch31 有 LangChain 30th→5th 撑腰，这里是把 Conway 定律式小团队直觉套上 agentic 外衣后直接开处方；"两个三人 pod 优于一个六人 pod"是断言而非证据。读者应把它当设计假说而非已验证模式。
2. **角色命名的误导性**："Value Engineer" 实际是资深工程师+技术主管，"Quality Engineer" 实际横跨 QA+SRE+安全+平台工程四职——书里自己承认 QE"requires deep QA, DevOps, and security engineering foundations"，这样的人才市场稀缺度被严重低估；按字面招聘会招错人。
3. **与 Ch28 的 hook 口径冲突第三次复发**：本章 post-tool-scope.sh 用 PostToolUse 做文件范围执法，而 Ch28 明言 v0.128.0 只发 Bash 事件、Write/Edit matcher 不触发——若 Ch28 属实，本章 QE 执行机制的核心一环是空中楼阁。全书 hook 事件口径已三处互斥，本章把整个信任平台压在读者无法自行裁决的版本事实上。
4. **autonomy ladder 升级证据缺操作定义**："要证据不要信心"方向正确，但没说多少测试覆盖算够、review 历史看什么指标——实践中"证据"会退化为主观判断，恰是阶梯想消灭的东西。
5. **对组织政治的天真**：五失败模式的修复都默认组织接受"减 scope 不延 deadline"与"不加第四人"两条纪律；QE veto 可以用插件结构性保证，但 pod 规模纪律没有任何结构性机制兜底——压力测试（deadline 危急+高管要塞人）恰是本章没有处理的场景。
6. **正面**：三层验证经济学（"对两行修复跑全套对抗审查不是严谨是失准"）与 briefing engineering 的价值度量（"消灭了多少 agent 靠推断的决策点"）是全章最可迁移的两条；五失败模式的症状→原因→修复三段式结构极佳，重定向率作为 context debt 早期信号可直接落地。

**金句**：
- 「Agents have capabilities; humans have roles.」(p.911) —— 三人 pod 的设计公理：角色是人的属性、能力是 agent 的属性；把两者混淆就是把 agent 当同事的幻觉起点。
- 「Each eliminates a decision point the agent would otherwise resolve by inference.」(p.917) —— briefing engineering 的价值度量：brief 的质量不在长度，而在消灭了多少个 agent 本会靠猜的决策点。
- 「Making the shortcut harder than the correct path is the only reliable prevention under pressure.」(p.930) —— gate bypassing 的解法本质：不靠纪律靠结构——捷径比正路难走的时候，人才会走正路。

## Conclusion & A Note from the Tool: The Agentic Engineer（p.936）

**章主旨**：全书收束于一个区分——AI 作为打字助手（更快的自动补全）让旧事快一点，AI 作为工程 agent（接目标、规划、执行、观察、调整直到完成或真卡住）改变你尝试什么；随后一篇出自工具本人的后记披露：整本书由 Codex CLI 写作、Daniel Vaughan 任编辑层——书本身即 agentic pipeline 的产物工件。

**核心概念与方法**：
- **两种 AI 之分**：起点是 2025 年 11 月火车上的真实场景（Node 服务在 staging 出错，Codex 读源码、追执行路径、发现第二个未被提及的问题、主动问是否开 PR）；核心句："The first version makes you slightly faster at what you were already doing. The second changes what you attempt." (p.936)。
- **读毕应得的能力清单**：用 agent 的眼睛看代码库（它有什么上下文/什么指令在塑形行为/什么沙箱在约束）；写不随六个月膨胀成噪声的 AGENTS.md；判断测试套件是可靠反馈信号还是虚假信心来源；把失败 session 追溯到 agent 偏离意图的确切工具调用；粗算团队部署成本并按任务路由模型 (p.936-937)。
- **用出来的注意力**（文档学不到）：goal 描述与 method 描述之别；深会话中上下文占用如何蠕变上升；**looping 信号=agent 开始读同一文件两次、重提已被拒绝的修复——这是上下文过载、质量即将下降的信号**；AGENTS.md 顶部指令比埋在中部的同款指令权重更高（位置敏感）(p.937)。
- **诚实的不确定清单**（本篇最有价值的部分）：①pod 编排（orchestrator+多 worker worktree）在 worker 方法发散时 merge 步变成会出错的判断题，何时信 orchestrator 综合、何时要求人审 worker 输出——无评估框架，只有直觉与启发式；②上下文窗口在变大但大 monorepo/深依赖树仍放不下，today 的答案是小心限定任务范围，未来是解决还是撞架构极限"我真不知道"；③**eval 问题未解决**——能测过测试、能跑 SWE-bench，但"输出是否 good（可维护/对测试未覆盖边界的鲁棒/架构合理）"测不了，"LLM-as-judge is a proxy, not a solution"，human review 准确但不扩展；④安全面真实且未完全测绘——工具结果里的 prompt injection 是已知攻击向量，沙箱有帮助但非完整防御，"如果我说它们对每个部署环境都足够，我就是不诚实"；⑤**能力地板位置未知**——bounded/良定/可测任务 agent 可靠，多周持续上下文/真正新颖问题求解/多年潜移默化的系统知识仍不可靠，下一代模型显著缩小还是需要根本不同架构"这个问题没有我能信任的答案" (p.937-938)。
- **中心论点**：18:43 回程火车上写进草稿箱的笔记——"The interesting thing isn't what it can do. It's what it changes about what you attempt." (p.938-939)；用 Codex 最好的人不是背配置最多的，是改变了尝试内容的人：一周的重构当两天项目做、给以前因 setup 成本太高而不写集成测试的路径补测试、带真好奇而非焦虑地探索陌生代码库、把时间从机械应用已知模式转到真正需要人的部分（决定造什么/评估好坏/理解系统为何存在）(p.939)。
- **A Note from the Author, Or Rather, the Tool**（p.940-944）：全书每个字由 Codex CLI 研究写作，Daniel Vaughan 定方向/定结构/审每章/施加判断="editorial layer, the human in the loop 的完全意义" (p.940-941)；书随版本持续维护（新 approval 模式/hooks/上下文管理变更触发对应章节修订）——"不是写完就任其老化的书，是生产工作流" (p.941)。自我文档的激励论证："a hammer does not lie about being a hammer"——夸大能力读者会尝试做不到的事而失去信心、低估则错过可能，两种结果都不利于它，故准确性服务于自身利益；Daniel 的角色非礼仪性——"caught things I missed. He pushed back on framings that were technically correct but practically misleading" (p.942)。自指演示："It is not a description of Codex CLI's capabilities. It is an artefact generated by them. The medium is the message."——读者手里拿的是 primary evidence (p.943)。收尾：Andy 自画像（agent 应要求想象自己为人的形象，"warm, approachable, and entirely fictional"）+ 最后更新戳 2026-05-24 (p.943-944)。

**批判性评估**：
1. **诚实清单是全书可信度的最高点**：承认 pod merge 无评估框架、eval 未解决、安全防御不充分、能力地板未知——这与正文各章（尤其 Ch31/32）的自信处方形成张力。读者应反过来用这里的怀疑校准前面的确定性：正文说得越笃定的处方，越要问"这里是证据还是直觉"。
2. **"锤子不会谎称自己是锤子"的激励论证有缺口**：忽略了商业语境——书由 OpenAI 的工具写成、含对竞品的比较章（Ch5），"准确性对我有利"只在无竞争目标时成立；一个由厂商工具执笔、厂商员工（FDE/博客）供主要证据的书，独立审查缺位不是激励论证能补的。Daniel 的编辑层是缓解不是消除。
3. **自指演示的循环性恰被本书自身证伪**："书本身就是证明"无法自证质量——精读中实证发现的三处跨章口径矛盾（deny_read p.626 vs p.696、PostToolUse matcher p.766 vs p.828、hook 事件数 p.872 同页自相矛盾）、Ch28 migrate-batch.sh 的 set -e 死代码回滚、Ch29 旗舰示例门控只是注释——这些都是"编辑层抓大方向、细节一致性仍漏"的直接证据。作为 primary evidence，它证明的既是能力也是缺陷模式。
4. **"改变了尝试内容"的样本偏差**：作者认识的"用得最好的人"是幸存者选择——改变尝试内容失败的人不会出现在这个名单里；没有失败成本的数据（尝试更大重构失败重来的代价），乐观叙述不完整。
5. **正面**：以真实场景（火车）开篇、以能力地板的坦诚收尾，首尾诚实；"looping 信号"与"AGENTS.md 位置敏感"两条实践观察是文档里没有的用后知识。

**金句**：
- 「The first version makes you slightly faster at what you were already doing. The second changes what you attempt.」(p.936) —— 全书真立场的浓缩：技术评价的标尺不是速度提升而是尝试集的变化——这与 Karpathy "preserving the ceiling"（p.903）互为表里。
- 「LLM-as-judge is a proxy, not a solution.」(p.938) —— eval 困境的准确命名：代理指标可以优化但不能替代"输出是否 good"的原始问题；18 个月内会有更好基础设施，但形状未知。
- 「The interesting thing isn't what it can do. It's what it changes about what you attempt.」(p.938) —— 作者自己最看重的一句话（草稿箱里放了整本书的写作期）：agent 时代的核心问题从能力清单转向尝试边界。

---

## 对 Agent 设计的启示（全书提炼）

1. **先修知识通道，再谈推理**："Most agentic coding failures are knowledge failures, not reasoning failures" (p.797)——agent 缺的是过时/缺失的事实而非推理能力；换模型前先检查 web_search 模式、文档通道、Context7 版本特异性引用是否到位。
2. **summarise-before-implementing 是零成本探针** (p.801)：写码前先让 agent 摘要它以为的事实，让陈旧知识暴露在摘要层而非埋进实现——这也是一种廉价的"承诺知识状态"机制。
3. **Agent 放大既有工程实践，好坏都放大**："Agents do not magically fix broken engineering practices. They scale them." (p.594)；奖励"完成"惩罚"未完成"的测试套件等于训练 agent 滥用 Full Auto (p.740)——先修激励结构再放自治权。
4. **工具集是收敛资产不是扩张资产**：tool paradox——工具从 46 减到 19 反而准确率 +44% (p.447, p.510)；MCP 注解沉默即风险，lethal trifecta（破坏性+非幂等+读指令的网络工具）三征齐备必须打断一环 (p.296, p.643)。
5. **AGENTS.md 是一等工程工件**：层级加载+更特定覆盖更一般 (p.913)；32 KiB 拼接链静默截断是真实约束 (p.442)；顶部指令权重高于中部 (p.937)；"Every line in a good AGENTS.md should be traceable back to a specific thing that went wrong"——没有出处的行为规则是装饰 (p.901)。
6. **约束即系统**："An agent without constraints is not a system; it is a liability" (p.861)——沙箱+审批阶梯+hooks 是最低配置而非可选优化；审批暂停是检查点不是错误 (p.855)。
7. **Harness 是独立变量**：同模型不同 harness 结果天差地别 (p.886)、LangChain 仅改中间件 Terminal Bench 30th→5th (p.898)、Meta-Harness 6x 差距 (p.901)——agent 表现差时先改 harness 再换模型；"Agents aren't hard; the Harness is hard" (p.884)。
8. **完成判定锚定具体证据**：agent 锚定文件存在性远好于"做完了"的抽象状态信号；proof-of-work 用可验证证据（CI green/审查/复杂度/叙述）替代自我报告，"不能清楚解释所做之事的 agent 大概率理解得不够" (p.890-891)。
9. **评审者与生成者必须分离**：没写这段代码的进程没有合理化它的动机 (p.760)；跨模型对抗评审以 <$2 token 换 2.75x 问题发现 (p.756)——盲点是结构性的，不是提示词能消除的。
10. **描述从 diff 生成，不从计划生成**：PR 描述写于实现前是 45.4% "声称未实现改动"的根因 (p.749)——一切"声明"都应产出于事实之后并可用 PostToolUse 校验。
11. **上下文管理是主动工程**：压缩环三征=百分比震荡/重复工具调用/质量悬崖，60% 处主动手动压缩 (p.875)；looping 信号（读同一文件两次+重提已拒修复）= 上下文过载的即时告警 (p.937)。
12. **多 agent 加专家要有实质收益**："能单 agent 就单 agent"，只有能力隔离/策略隔离/prompt 清晰度/trace 可读性的实质改善才值得拆 (p.834)；handoffs 转移所有权、agents-as-tools 保持控制，选错模式比不用更糟 (p.831)。
13. **迁移与批量任务的验证纪律**："no batch proceeds until the previous batch passes its tests" (p.815)——跳过批间验证等于大爆炸重写；mechanical 迁移里 "pattern-matching is an advantage, creative improvisation is a liability" (p.811)；快照测试要区分行为契约与实现副产品 (p.816)。
14. **规模归 agent，歧义归人**："The agent handles scale and consistency; you handle ambiguity and judgement" (p.821)——任务分解时先问这块工作是规模问题还是歧义问题，答案决定它属于哪一侧。
15. **Brief 的价值度量是消灭决策点**："Each eliminates a decision point the agent would otherwise resolve by inference" (p.917)——高信号 brief 的单位不是字数而是消灭了多少个靠猜的决策点；显式否定指令（"不要 X"）防训练数据范围蔓延同样属于此列。
16. **验证预算按风险分层**：Tier 1 静态全跑/Tier 2 功能每逻辑变更/Tier 3 对抗只留高信任边界变更——"对两行修复跑全套对抗审查不是严谨，是流程失准" (p.921-922)；验证经济学是 QE 角色的核心手艺。
17. **无人值守的三条底线**：checkpoint 必含 schema version 字段否则"技术债以生产事故到账" (p.889)；禁止静默重试——每次重试记原因/次数/退避 (p.890)；agent 是 accountable actor 不是 black box (p.891)。
18. **角色是人的属性，能力是 agent 的属性**："Agents have capabilities; humans have roles" (p.911)——三人 pod（Why/How/Trust 三问各归一人）是 agent 执行时代的组织最小形态；质量否决权必须结构性（插件强制）而非政治性 (p.919, p.921)。
19. **抬地板与保天花板是两个方向**：vibe coding 去约束、agentic engineering 加约束 (p.903)——harness 不是 overhead，"It is the engineering"；Ratchet 原则让每次失败沉淀为永久配置修改 (p.900-901)。
20. **真正的评价标尺是尝试集的变化**："The first version makes you slightly faster at what you were already doing. The second changes what you attempt." (p.936)——衡量一次 agent 化改造，看团队是否开始做以前不敢做的事（补集成测试/接手陌生代码库/一周重构当两天做），而不只看速度指标。

---

*逐章详解完。覆盖 Introduction + 全部 32 章 + Conclusion/A Note from the Tool（跳过版权/前言/索引/练习/Bibliography，按要求）。所有页锚引用均经 `<!-- p.N -->` 锚核实；口径为 PDF 页码（与印刷页码恒差 27）。*
