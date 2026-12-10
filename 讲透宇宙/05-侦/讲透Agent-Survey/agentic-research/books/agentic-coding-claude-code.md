# Agentic Coding with Claude Code – The everyday developer's guide 逐章详解

- **书名**：Agentic Coding with Claude Code – The everyday developer's guide to agentic coding with Claude Code
- **作者**：Eden Marco（Google Cloud LLM specialist、LangChain Ambassador、Orca Security 早期工程师、Technion CS 学士）(p.5)
- **出版社**：Packt Publishing，2026 年 3 月出版，ISBN 978-1-80602-259-5 (p.3)
- **一句话定位**：以 context engineering 为主线、以贯穿全书的 HookHub 示例项目为载体，讲透 Claude Code 从日常使用到多 agent 并行的「使用者视角」工程手册。

## 全书脉络

- **Part 1 Foundations（p.30）**：Ch1 Context Engineering（p.32）· Ch2 The Gist of Claude Code（p.48）· Ch3 A Tour of Essential Commands（p.70）
- **Part 2 Extending（p.106）**：Ch4 MCP Servers and Plugins（p.108）· Ch5 Claude Code and GitHub（p.166）· Ch6 Planning and Multi-agent Workflows（p.180）· Ch7 Subagents（p.194）· Ch8 Output Styles（p.217）
- **Part 3 Advanced Agents（p.251）**：Ch9 Agent Skills（p.253）· Ch10 Claude Code Desktop（p.277）· Ch11 Deep Agents（p.319）
- Ch12 Unlock Your Exclusive Benefits（p.335）为 Packt 权益解锁推广页，无技术内容。

---

## Chapter 1 – Context Engineering（p.32-46）

**章主旨**：论证「agent 工程的本质是 context engineering 而非 prompt engineering」，并以 Claude Code 为标本拆解写、选、压、隔四类上下文策略。

**核心概念与方法**：
- **Agent harness 概念**：Cursor/Claude Code 这类产品确实「只是 LLM 外面包一层」，但这一层（harness）负责工具调用管理、agent 循环控制、错误处理、guardrail 与「每一步送什么上下文」，真正的工程不在 LLM 调用里而在调用周围 (p.33)。
- **从 prompt 到 context 的必然演化**：prompt 是静态的，context 是动态的——上下文来自开发者、用户、历史交互与工具输出，且只增不减；正确的上下文构造因此需要一个动态系统 (p.33-34)。
- **上下文失控的三种病理**：context poisoning（一次工具调用或 LLM 的幻觉进入上下文并污染后续输出）、context confusion（无关上下文影响响应）、context clash（上下文内部自相矛盾）(p.36)。前兆是窗口超限、成本延迟上升、性能逐渐退化 (p.35-36)。
- **Claude Code 的四大策略**（改编自 LangChain 分类）(p.36-37)：①**Write**：三层持久记忆——项目级 `./CLAUDE.md`（团队共享、进版本库）、用户级 `~/.claude/CLAUDE.md`（个人偏好）、`@path` 动态 import 引入专题记忆文件 (p.37-38)；②**Select**：自动向上检索父目录上下文、按工具注入差异化提示（编辑文件前查代码风格、跑命令前查 npm script），用户可用 `/memory add` 写入持久记忆 (p.40-41)；③**Compress**：`/clear` 重置对话但保留项目/用户记忆，`/compact` 把对话摘要压缩保关键决策 (p.41)；④**Isolate**：subagent 各自带独立上下文窗口、不继承主对话历史，主 agent 做 manager 委派 (p.41-42)。
- **工程细节亮点**：作者给出按 Git 分支/用户查询动态切换上下文的 `context-switcher.sh`，核心是 `grep -qxF` 防重复 append 保证幂等，再经 `UserPromptSubmit` hook 挂进 Claude Code (p.39-40)——把「记忆文件会无限膨胀」这个常见坑用四行 shell 解掉。
- **System prompt 的 Goldilocks zone**（引 Anthropic 工程博客）：过 specifics prompt 把 LLM 当确定性状态机、穷举分支是维护噩梦（「全都能预定的话还要什么 autonomous agent，确定性 workflow 就够了」）；过 vague prompt 假设模型共享了它并不知道的语境（"consistent with company brand"——什么 principles？）。中等 prompt 的四要素：明确身份与边界、**赋权而非约束**（定目标不定工具）、给推理框架而非流程图（四步响应框架）、用启发式原则替代规则（「多解时选最简单的」=贪心式 heuristic）(p.43-46)。

**批判性评估**：本章的 LangChain 四分类（write/select/compress/isolate）是好的思维脚手架，但将 Claude Code 的实现细节简化了——例如「Claude 自动向上检索父目录并优先最近使用信息」是行为描述而非可验证契约，实际实现随版本演进。书中 `Task(description:..., subagent_type:...)` 的伪代码自己也标注「仅示意、Claude Code 并不使用此格式，实际是 YAML frontmatter」(p.42)。三种病理（poisoning/confusion/clash）借自社区博客而非原创分类，出处标注诚实但概念边界偏模糊。对中文读者最有价值的是 Goldilocks 一节：它是 Anthropic 官方工程博客的可操作化转述，但「中庸」的判据仍靠示例领悟，没有给出可度量的标准。

**金句**：
- 「prompts are static, while context is extremely dynamic」——prompt 工程到 context 工程的演化一句话论证 (p.33)。
- 「The overly specific prompt tries to do the LLM's thinking for it……The middle prompt teaches principles instead of rules.」——中庸 prompt 的本质是教原则而非教步骤 (p.45-46)。

## Chapter 2 – The Gist of Claude Code（p.48-69）

**章主旨**：用 Next.js 搭建贯穿全书的 HookHub 项目（Claude hooks 展示市场），走通「init 建记忆 → MCP 扩展 → spec 驱动设计 → 按 spec 实现」的第一条完整 agentic 工作流。

**核心概念与方法**：
- **`/init` 生成项目记忆**：Claude 扫描代码库、识别技术栈与目录结构，产出 CLAUDE.md（项目目标、业务问题、运行方式、框架、目录结构），此后每次请求自动携带 (p.52-55)。项目演进后可重跑 `/init`、可增补多个 CLAUDE.md (p.55)。
- **权限系统即安全实践**：每次写文件/新编辑都弹「Yes / Yes 且本会话不再问 (shift+tab) / No 并告知如何改 (esc)」三选；作者强调「unrestricted access 很快导致意外的文件改动与 bug」(p.54-55)。
- **MCP 首体验**：`claude mcp add playwright npx @playwright/mcp@latest -s user` 给 Claude Code 装上浏览器自动化能力；`-s user` 使之对用户所有实例生效；`/mcp` 验证连接 (p.56-57)。
- **Cursor rules 复用**：cursor.directory 的规则文件直接贴进 `memory/frontend/CLAUDE.md`，本质是给 Claude Code 注入「senior frontend developer」人格化上下文 (p.58-59)。
- **全书最重要的一次「失败演示」**：问 Claude「What are you expert in?」得到泛泛回答——因为 memory 文件**不会自动加载**，只有特定 CLAUDE.md 自动载入；要显式 `@` 引用或用 hooks 做条件加载（如仅在改 TS 文件/前端目录时载入 frontend 记忆）(p.59-60)。这一「按需加载」是用户侧 context engineering 的核心杠杆。
- **Spec-driven design 工作流**：①Shift+Tab 进 plan mode（只读、research、出计划）；②plan mode 配重模型（`/models` 选 Opus 深推理）(p.61-62)；③计划含 project overview/MVP scope/data model/UI-UX/technical architecture/user stories/future considerations 七件套 (p.63)；④spec 写入 `spec/CLAUDE.md` 再挪进 memory 目录统一管理 (p.63-65)；⑤实现阶段换 Sonnet 轻模型、`@` 挂 spec、`/exit` 重启拿干净上下文窗口 (p.65-66)。
- **工程坑实录**：memory 目录放在 crash-course 根目录时 `@` 引用失效，必须移进 hookhub 项目目录内才能解析 (p.66-67)——记忆文件的路径解析以 Claude Code 工作目录为基准。

**批判性评估**：本章是「教程体」，价值在流程串联而非深度；对 MVP 场景「重启会话清上下文」是作者自己都称 naive 的做法（`/clear`/`/compact` 随后即介绍）。plan mode 用 Opus、实现用 Sonnet 的模型分层是实用的成本/质量权衡，但书中模型名是时效性最强的内容之一（"At the time of writing, this is the most advanced model"），版本演进后需对照 `/models` 现状。「memory 文件不自动加载」的行为细节属于当时版本的实现事实，后续版本（如 skills 机制普及后）加载语义已有变化，读者应以官方文档校准。另外 hookhub 的 sudo 装 npm 依赖一节是 macOS 特定解法，Linux 用户需自行变通。

**金句**：
- 「The memory file mentioned will not be automatically loaded by Claude. This is intentional.」——自动加载是白名单行为，其余记忆靠显式引用/钩子按需注入 (p.59)。
- 「the quality of results you get from Claude Code depends directly on the quality of context, structure, and control you provide」——结果质量=上下文×结构×控制力的函数 (p.68)。

## Chapter 3 – Getting Started with Claude Code: A Tour of Essential Commands（p.70-104）

**章主旨**：把 Claude Code 配置成日常趁手工具的完整巡礼——计费与认证、slash 命令、hooks、五层记忆体系、rewind 检查点、自定义 skills。

**核心概念与方法**：
- **三种认证/计费通道** (p.71-77)：①Anthropic API key（pay-as-you-go，`/cost` 看逐 token 消耗，务必在 console 设 spending limit——多 agent 误配置可能「同时触发大量 agent 显著推高成本」）(p.73-74)；②Claude 订阅（Free $0 不含 Claude Code → Pro $20 → Max 5x $100 → Max 20x $200，作者用 Max 5x）(p.75)；③第三方云（Bedrock/Azure/Vertex，企业合规与集中计费）(p.77)。模型分工：Opus 深推理/规划、Sonnet 写码主力、Haiku 快速轻任务，均 200K 窗口 (p.76)。
- **核心 slash 命令**：`/clear` 清空重来、`/compact` 摘要压缩、`/config` 设置面板（Auto-compact 自动在逼近 token 上限时压缩）、`/agents` 管 subagent、`/mcp` 管 MCP、`/models`/`/usage`/`/cost` (p.77-79)。设置三层：用户级 `~/.claude/settings`、项目级 `.claude/settings.json`（团队共享）、本地级（个人覆盖）(p.79)。
- **Hooks 机制**：在执行点自动跑逻辑——五类事件 PreToolUse/PostToolUse/Notification/UserPromptSubmit/Stop；实例为 Stop 事件挂 `uv run play_sound.py` 播提示音，配置落 `.claude/settings` 的 JSON（`matcher` 空串=该事件全匹配）(p.80-84)。作者 Tip：**生产 hooks 保持轻量**——高频触发下完整 Python 运行时不如 `afplay sound.wav` 一行系统命令 (p.85)。
- **五层记忆体系（本章硬核）** (p.86-87)：L1 Managed Policy（组织级、系统路径如 `/Library/Application Support/ClaudeCode/CLAUDE.md`、**不可被覆盖**）→ L2 User（`~/.claude/CLAUDE.md`）→ L3 Project（`./CLAUDE.md`，团队共享进版本库）→ L4 Project Rules（`./.claude/rules/*.md` 专题拆分）→ L5 Project Local（`./CLAUDE.local.md`，个人向、Git 自动忽略）。读取方式：从 cwd **向上递归发现**父目录全部记忆合并生效；cwd 以下的子目录记忆**懒加载**（Claude 碰到那些目录的文件才载入）(p.87-88)。`#` 前缀快捷写记忆、`/memory` 打开编辑器；记忆文件要精炼，「塞满模糊冗余信息浪费 token 且降质」(p.88)。
- **Rewind/检查点**：双击 Esc 或 `/rewind` 打开会话时间线；每次产生文件修改的 prompt 前自动 checkpoint，保留 **30 天**；三档恢复（代码+对话/仅对话/仅代码）(p.95-98)。限制四条：Bash 命令执行不回滚、Claude Code 之外的手工编辑不捕获、不替代 Git、只是本地短期 undo (p.99)。作者将其挂钩 LangChain 的 **CAIR（Cost of AI Recovery）**指标——AI 产品成败的隐藏变量是「从 AI 错误中恢复有多容易」(p.95)。
- **Skills=自定义命令**：`.claude/skills/<name>/SKILL.md`，YAML frontmatter（title 进菜单）+Markdown prompt 体；`$ARGUMENTS` 占位符接收运行时参数 (p.99-101)。压轴示例是官方文档的 commit skill：frontmatter `allowed-tools: Bash(git add:*), Bash(git status:*), Bash(git commit:*)` 实现**最小权限**，Context 节用 `` !`git status` `` 反引号内联执行预取仓库状态，先检索后生成=类 RAG 的上下文构造 (p.102-103)。

**批判性评估**：本章信息密度高但时效风险也最大——价格档位、模型清单（Opus/Sonnet/Haiku 三档）、「Claude Code 2.1 + Sonnet 4.5」的版本快照 (p.96) 在出版后几乎必然漂移，作者自己反复插「以官方页面为准」的免责框。五层记忆体系是全书最系统的机制描述之一，但 L4 rules、L5 CLAUDE.local.md 这类粒度在后续版本中有被统一进 settings/skills 体系的趋势。rewind 一节对「checkpoint 只管文件编辑不管 Bash 副作用」的坦诚值得称赞——这是多数教程回避的坑。pizza/hamburger 演示生动但占了两页纸，对有经验读者略显冗长。

**金句**：
- 「Keep production hooks lightweight……heavy scripts may introduce unnecessary latency」——hooks 是每次事件都跑的热路径 (p.85)。
- 官方 commit skill 的设计哲学：「scope the agent so that it has only the minimum set of capabilities required」——最小权限原则在 agent 工具面的直接落地 (p.102-103)。

## Chapter 4 – Extending Claude Code with MCP Servers and Plugins（p.108-164）

**章主旨**：全书最重的一章——从 M×N 集成困境讲透 MCP 架构（host/client/server），再用 `/context` 实测 MCP 的上下文污染并给出 scope 收窄方案，最后批判 MCP 四大局限、介绍 Cloudflare CodeMode 替代执行模型与 Claude Code plugins 生态。

**核心概念与方法**：
- **为什么需要 MCP**：为 Cursor 写的 Slack/Gmail/DB 集成无法搬到 Claude Code——每个环境重写一遍。MCP 的解法是经典软件工程定理（引 Andrew Koenig：「任何问题都可以加一层间接性解决」）：功能实现一次在 MCP server，任何支持协议的 host 直连 (p.109-113)。生态网络效应类比社交平台 (p.113)。
- **核心架构** (p.115-117)：MCP host（Claude Desktop/Claude Code/Cursor 等 AI 应用）；MCP server（暴露 tools/resources/prompts，须实现 `listTools`/`callTool`/`listPrompts`/`getPrompt` 等规范方法）；MCP client（驻留 host 内，**与 server 严格 1:1**——连 N 个 server 就要实例化 N 个 client）。
- **安全警告（书中最重要的一条 Note）**：MCP server 以你的用户权限在本地跑代码——能读写删文件、能把源码/环境变量/API key 外传、工具响应里可能藏影响模型行为的隐指令；**要把 MCP server 当第三方依赖对待**：审源码、选可信维护者、不提权运行 (p.120)。
- **Scope 三档与速查表** (p.124, 129-131)：project（`.mcp.json` 进 git、团队共享）/user（`~/.claude/settings.json`，个人跨项目）/session（`--mcp-config` 临时、实验、CI）。选型原则：绑定项目共享→project；绑定个人凭据→user；一次性调试/不可信评估→session。
- **上下文污染实测（本章灵魂）**：项目级 mcp.json 挂 4 个 server（verbose 数学 MCP+Context7+Tavily+Playwright），`/context` 显示**还没写 prompt 就吃掉近 50% 窗口**——system prompt ~2K token、系统工具 ~12K、MCP 工具描述近 20% (p.137-138)。三步治理：①收窄配置文件+`claude --mcp-config .mcp.json.tavily`；②`--strict-mcp-config` 忽略用户级默认层级，MCP 占比 20%→**2.4%** (p.140)；③会话内动态 disable，→3.2% (p.141)。
- **MCP 四大局限** (p.141-148)：①**context pollution**——工具定义全部前置进 system prompt，58 个工具≈5.5 万 token，还引发大海捞针式选错工具；②**低效 ping-pong 执行**——每轮工具调用=一次全量历史回传+一次额外 LLM 推理，延迟成本随调用数线性叠加；③**native tongue 问题**——LLM 训练分布是文本与代码，不是合成 tool-call token（Cloudflare 类比：让莎士比亚上速成班用中文写戏）(p.147)；④**schema 只描述结构不描述用法**——何时用/怎么用/何时别用编码不进去。
- **CodeMode（Cloudflare）**：把 MCP 工具定义转换成 TypeScript API，让 LLM 直接**写代码**调 API，代码在断网沙箱一次执行（RPC 回连 MCP server、console.log 返回）；省掉多轮往返，结论是「LLM 写代码调 MCP 比直接调 MCP 更擅长」(p.148-153)。
- **Plugins**：把 skills+subagents+MCP servers+hooks 打包成可分享单元；marketplace 本质是一个 JSON 清单文件；`/plugin` 安装、支持细粒度装单个组件、企业可建私有 marketplace (p.154-163)。feature-dev 插件实战展示 agent 自主处理 Git 状态（检测未提交改动→stash→切分支→改完切回→恢复 stash）(p.159-161)。冷知识：Gemini CLI Extensions 与 Claude Code plugins 发布仅差一天（2025-10-08 vs 10-09）(p.154)。

**批判性评估**：这是全书批判性最强的一章——不是教「怎么用 MCP」而是教「什么时候别用」。/context 实测数字（20%→2.4%）比任何论述都有说服力。但局限分析主要转述 Cloudflare 博客单一来源，CodeMode 的收益claim（沙箱、一次性装载全 API）没有给出独立基准数据，且「整个 API 一次载入」本身仍是上下文开销只是换了形态。书中坦承插件 uninstall 是坏的 (p.158)，这类「截稿日 bug」读者需自行验证是否已修。scope 速查表与 1:1 client 架构属于协议层事实、相对稳定；具体 CLI flag（`--strict-mcp-config`）与 marketplace 机制是易变层。

**金句**：
- 「Context is the most expensive and limited resource in agentic systems……MCP can bloat the context window with unnecessary tokens for tools that are not required for the task」(p.132)。
- 「LLMs are better at writing code to call MCP than calling MCP directly」——CodeMode 的全部论点一句话 (p.150)。

## Chapter 5 – Automating Your Development Workflow with Claude Code and GitHub（p.166-179）

**章主旨**：把 Claude Code 接进 GitHub（@claude 修 issue、自动 review PR），并用一次真实的「修错」演示 CLAUDE.md 缺失时 agent 会破坏外部 API 契约。

**核心概念与方法**：
- **安装链路**：Claude Code 内 `/git`→`/install-github-app`；前置条件=gh CLI 安装并认证（`brew install gh`+`gh auth login`）+仓库管理员权限+必须在已连 GitHub 的 git 仓库目录里操作 (p.167-168)。两种模式：Tag Claude（在 issue/PR 评论里 @claude 触发）或 Claude Code Review（新 PR 自动审查）；计费二选一——订阅长效 token（中小量）或 API key（大规模高频）(p.169-170)。
- **产物与安全**：安装过程自动开一个 PR，加入 `.github/workflows/claude.YAML` 与 `claude-code-review.YAML`；token 存为 GitHub Actions secret（`CLAUDE_CODE_OAUTH_TOKEN`），workflow 文件里零明文敏感信息；核心 step 是 `anthropics/claude-code-action@beta` (p.170-173)。Anthropic 自己在开源仓（anthropics/skills）生产使用同款机制 (p.167)。
- **@claude 修 issue 全流程**：tag 即触发 Action；原始日志是 JSON 工具调用流（难读，看 issue 页面的 to-do list 更高效）；Claude 第一步就是找 CLAUDE.md (p.174)。
- **失败案例（本章核心教学资产）**：issue 要求把 `linkedin_username` 改名 `linkedin_url`，仓库没有 CLAUDE.md，Claude 把第三方 API 请求 payload 里的字段也改了——**破坏外部 API 契约**，PR 看着合理、实际必须拒收 (p.175-176)。教训原文：「in agentic AI workflows, things do not always work correctly, and mistakes are expected」(p.175)。
- **修复闭环**：本地 `/init` 生成 CLAUDE.md 并 commit（让 Actions 里的 Claude 也能读到仓库上下文）→重新 @claude 并加提示（指出目标函数）→这次改名同时保住了函数定义与调用点、不碰外部契约；开 PR 后 review workflow 自动跑并给出审查清单 (p.176-178)。作者诚实标注：实验因额外 hint 略有偏置，但仍证明上下文的效力 (p.178)。
- **分支隔离**：Claude 永远在 `claude/issue/<编号>` 新分支上干活、不碰 main——保留完全的审查/合并控制权，也是并行多实例的地基 (p.176)。

**批判性评估**：本章最大价值是**正反对照实验**（无 CLAUDE.md 修错 vs 有 CLAUDE.md 修对），比讲十遍「上下文很重要」有效。但对照并不严格——第二次多了 hint（改哪个函数），作者自己承认 bias。YAML workflow 细节（action 版本 @beta、secret 命名）属强时效内容；「Claude 会在 PR 里自己 approve 自己装的 workflow」这一点（p.171-172）其实暗含自评悖论，书中未展开批判。对 fork PR 权限、secret 泄露面等 GitHub Actions 安全议题几乎未涉及，企业落地前需另行补课。

**金句**：
- 「Because of this, the pull request is incorrect and should not be accepted……Reviewing code remains essential」——PR 描述合理≠diff 正确 (p.175-176)。
- 「Claude never works directly on the main branch……We retain full control over whether to review, modify, or merge」——控制权保留在分支策略里 (p.176)。

## Chapter 6 – Claude Code Planning and Multi-agent Workflows（p.180-193）

**章主旨**：两条结构化工作流——planning mode 支撑的 spec-driven development（先规格后代码），以及同仓库多 Claude Code 实例并行改独立文件的最简多 agent 形态。

**核心概念与方法**：
- **Planning mode 特性**：`/plan` 进入；**只读阶段**——可读文件、分析代码库、调 MCP、搜文档、设计方案，不可编辑/创建/删除文件、不可 commit、不可装包 (p.180-181)。工作流四步：研究分析→成文规格/计划→呈交审查→批准后退出 planning 进入实现；「策略与执行分离」镜像资深工程师的工作方式 (p.181)。
- **Spec 的三大作用**：给 LLM 圈定问题空间与边界（降幻觉）、防止无关文件被改/无关功能回归、可导出 Markdown 团队共享复用并作为**持久项目记忆**约束后续实现与 subagent (p.181-182, 185)。
- **HookHub spec 迭代实例**：初版 spec 含 carousel 布局且事件类型不全→通过反馈去掉 carousel 改全量卡片、补充 code generation 后触发的事件类型→定稿导出 `.md` 落盘（仓库或 `.claude` 目录）(p.182-185)。
- **并行多 agent 判据（本章核心论断）**：任务**独立**才可并行（不相关的 bug、独立 UI 页面、组件库独立组件）；**依赖型任务不可并行**——典型反例是全栈特性：前端 agent 会去消费尚不存在的 API，产出 mock 与最终接口不匹配 (p.186-187)。多 agent 时代工程师的角色从实现者转向**协调与监督** (p.187)。
- **最简并行实操**：两个终端两个 Claude 实例、同一分支；prompt 里显式限定「Modify only: src/components/HookCard.tsx / Do not modify other files」(p.189-190)。成立前提是**一组件一文件**——两个组件若在同一文件必然冲突；组件拆文件本身就是对 agentic workflow 友好的最佳实践 (p.190)。
- **作者的诚实边界框**：同分支共享文件访问的多实例方案「inherently fragile」，工业标准是 Git branch/worktree 隔离（本书第 10 章展开）；本章只为概念清晰 (p.192)。

**批判性评估**：planning mode 一节是官方文档的复述+合理延伸，价值在 spec 持久化为项目记忆的衔接。并行一节选了**最弱形态**（同分支、共享 cwd、手工双终端）——没有用 subagent（第 7 章）、没有 worktree（第 10 章）、也没讲 token 成本翻倍问题；作者用 Note 明示这只是教学脚手架，这个诚实值得肯定，但读者若止步于此章会把「多 agent=开两个终端」当作可推广实践。对照实验式的「carousel 去留」迭代展示太轻，规格质量如何评估（完备性/可测性）全书始终未给出方法。

**金句**：
- 「A key skill in multi-agent workflows is identifying which tasks are truly independent and which are sequential」——多 agent 工程的第一技能是任务分解判断 (p.187)。
- 「Separating components into individual files……is especially important when using agentic workflows」——代码组织质量直接决定 agent 并行可行性 (p.190)。

## 第 7 章 Working with Claude Code Subagents（子代理）

**章主旨**：subagents 是 Claude Code 内建的多 agent 机制——预配置的"AI 人格"，各有独立 system prompt、独立 context window 与裁剪过的工具集，用于隔离上下文与并发执行；本章从手搓一个 subagent 讲到解剖 Infinite Agentic Loop 的元提示词工程，是 Part 2 的机制高潮。

**核心概念与方法**：
- **定义与存储**：subagent 以 Markdown+YAML frontmatter 文件定义，存放于项目级 `.claude/agents/` 或用户级 `~/.claude/agents/`；frontmatter 中 `name` 与 `description` 必填，正文即该 subagent 的专属 system prompt (p.195-200)。
- **最小权限**：每个 subagent 只配完成其任务所需的工具——这是 least privilege 原则在 agent 编排中的直接体现 (p.199, 215)。
- **与 deep agents 的关系**：书中把 subagent 定位为 deep agents 概念的子集——执行长时程、端到端的工作单元 (p.201)。
- **上下文单向阀（本章最重要的机制）**：主 agent 生成的 prompt 是 subagent 的**唯一**上下文，它看不到主会话历史；每次 spawn 都从全新 context 开始，结束时只返回一条浓缩响应回主线程 (p.210-213, 实文 p.211 "single condensed response...starts with a fresh context")。由此 subagent 内部试错的海量 token 消耗被完全隔离，主线程保持精瘦。
- **默认串行**：subagent 默认逐个执行；prompt 措辞（如 "review these files in parallel"）会影响是否并发 (p.208-209)。
- **工具污染（tool pollution）**：给 subagent 配置其不需要的工具 = 白白增加 token 开销并扩大安全暴露面 (p.215, 实文 "an example of tool pollution, where a subagent is equipped with tools that are not [needed]")。
- **description 字段=注入点**：主 agent 依据 description 决定何时、如何向该 subagent 发_prompt——它实质是被拼接进主 agent 决策回路的一部分 (p.217-218)。安全推论：description 会被追加进主 agent 的 system prompt，安装不受信任的第三方 subagent 定义等于打开提示词注入通道 (p.220)。
- **harness 限制**：subagent 只返回摘要，不回传工件原文，需手动展开/复制 (p.223, 228)；书中给出"zero step"实践——生成前先 web 搜索，避免重复造轮子 (p.225)。
- **Infinite Agentic Loop**（disler/infinite-agentic-loop，作者 IndieDevDan）：`/infinite spec_file output_dir count` 一条命令派发 N 个并发 subagent 各产出一个变体（书中实例为 6 个 Hero 页面变体：Minimal/Centered/Waveform/Particles/Terminal/Gradient mesh），形成 render-all-choose-best 工作流；附成本警告 (p.230-239)。
- **infinite.md 元提示词工程**：这是一个"高阶提示词"——接收提示词为输入、动态生成提示词，类比函数式编程的高阶函数（meta-prompting）；无任何编排代码，$ARGUMENTS 变量的解析完全交给 LLM；开头 "Think deeply" 指令用于激活深层推理 (p.240-241)。其内部分四阶段：规格分析→输出目录侦察→迭代策略→并行协调 (p.241)；分发策略随数量分档：1-5 个全量并发、6-20 个每批 5 个、无限模式以 3-5 个一波滚动 (p.241-243)；每个 subagent 收到五件套：spec 上下文+目录快照+迭代编号指派+唯一性指令（禁止与已有变体撞创意）+质量标准 (p.241-243)；主 agent 的并行管理职责：监控进度、失败重派、禁重复编号、收集并验证产物 (p.244)。

**批判性评估**：①"prompt 措辞影响并行度"是行为观察而非产品契约，随版本演进可能被显式并发参数取代，读者不宜把措辞巫术当稳定接口。②description 注入的安全提醒方向正确但点到为止——现实中 marketplace 分发的第三方 subagent 定义是整条供应链风险，书中未展开审计方法。③IAL 是全书最具想象力的案例，但 render-all-choose-best 的"选择压力"由人眼承担：变体数上去后瓶颈立刻从生成转移到评估，书未给出评估规模化方案，成本警告也无量化。④"subagent 只返回摘要"的 harness 限制是真实痛点，IAL 用"每个变体落盘成文件"绕过了它——这其实暗示了可扩展解法（工件走文件系统、消息走摘要），但书没有把这条原则提炼出来。⑤元提示词=用 LLM 执行编排逻辑，可靠性完全押在模型解析上，spec 复杂时的解析错误会被静默复制到全部 N 个变体——失败模式是放大器而非单点。

**金句**：
- 「At the end of execution, the subagent returns a single condensed response」——subagent 机制的本质是一道上下文单向阀：进去的是完整任务，回来的是一句话 (p.211)。
- 「an example of tool pollution, where a subagent is equipped with tools that are not needed」——工具即成本亦即攻击面，编排代理的第一课是做减法 (p.215)。

## 第 8 章 Creating and Customizing Output Styles（输出风格与状态栏）

**章主旨**：output styles 让用户改写 Claude Code 的 system prompt 以重塑其沟通协议（格式、语气、甚至工作流行为），status lines 则把运行时数据管道开放给任意脚本；两者合起来把"单一助手"配置成各司其职的"专家团队"。

**核心概念与方法**：
- **机制本质**：选定一个 output style 会**替换 Claude Code system prompt 的默认软件工程指令段**，换成该风格的指令；文件操作、脚本执行等核心能力不受影响，同一模型只是换了 system prompt (p.249-250)。用 `/output-style` 命令切换或创建；内置风格有 Default/Explanatory/Learning 等初始示例 (p.246-248)。
- **作用域与优先级**：用户级 `~/.claude/output-styles/` vs 项目级 `.claude/output-styles/`；项目级覆盖全局（书内 YAML 自述示例 "precedence: Project overrides global"）(p.248, 253-255)。文件形态=Markdown+YAML frontmatter（description 必填），正文就是 system prompt 修改指令 (p.253-254)。
- **YAML 作为通信协议**：书中最有思想含量的案例——用 YAML 风格把沟通从显式指令变为隐式语义结构：缩进表达层级、键序表达优先级、嵌套表达作用域、父子关系表达依赖；"fix authentication bug" 的任务被输出为 approach/fix/verify/metadata 的嵌套结构，编码的是问题空间的逻辑架构而非顺序步骤 (p.250-253)。
- **风格内嵌工作流**：进阶案例 retro-ASCII_blog.md 不止改格式——在风格文件里写入 Workflow 段（"save the HTML file...open the generated file in the browser"），让每次响应自动落盘 .html 并打开浏览器；整个行为定义在**单个 Markdown 文件里，零代码零插件** (p.257-261)。还能延伸为往 Next.js 项目里逐响应生成页面的生成器 (p.260)。
- **多实例并行分工**：开多个终端各挂不同风格（minimal-bullets vs YAML concise），review/debug/explain 各自成立专项会话——「每个 output style 裁剪 AI 的认知焦点」(p.262-264)。
- **Status line 机制**：状态栏脚本通过 **stdin 接收 JSON 运行时数据**（model、context usage、costs、git info、output_style、transcript_path 等），stdout 打印的内容常驻终端底部；在 `~/.claude/settings.json` 配 `statusLine` 键或直接用 `/statusline` 自然语言描述自动生成（内部 spawn 一个 sub-agent 代写）(p.264-267)。支持 shell/Python/Node 任意可执行逻辑与 ANSI 颜色 (p.266-268)。
- **状态栏读会话转录**：`~/.claude/projects/` 按项目路径（`/` 换 `-`）存会话数据，每会话一个 UUID 命名的 JSONL 文件，逐行记录消息；脚本从 stdin 拿 `transcript_path`，倒序扫描取最近一条 `role="user"` 且非 `/` 命令的 prompt 显示——状态栏因此能展示"用户最后说了什么" (p.270-275)。
- **终局图景：专家团队**：多实例=多角色（frontend-engineer/backend-engineer/devops/security-review），各配输出风格+上下文+命令集；DevOps 实例用 YAML、后端用 OpenAPI 规范格式、文档用教学风格——「在终端间切换等价于在专家团队成员间切换」(p.276-278)。

**批判性评估**：①"输出风格=替换 system prompt 工程指令段"的机制描述准确，但书中未提醒风格切换对长会话的连贯性影响（半途换风格=上下文里新旧指令混杂的错觉风险）。②YAML 案例的思想（格式即语义）真诚且超前，但对人类读者可读性差——结构化输出真正的消费端应是下游程序而非人眼，书中演示场景（人读 YAML）其实是它最弱的用例。③状态栏读 JSONL 转录是全书少有的"逆向自己产品数据结构"的实操（与官方 transcript 演进耦合紧，字段名/目录布局随版本漂移风险高）。④"多实例专家团队"图景动人但被终端窗口数量物理限界——书中没讨论编排层（谁派活、谁汇总），这个缺口恰好是第 11 章 deep agents 的引子。⑤安全上，风格文件是纯指令注入载体，项目级风格随仓库分发时等于让所有 clone 者接受第三方的 system prompt 改写，书未提示该风险。

**金句**：
- 「Output styles remove the constraint of a single, fixed interaction model...the communication protocol itself [can] be designed」——把通信协议本身变成开发者可控的设计对象，是本章的纲领 (p.253)。
- 「Switching between terminals becomes equivalent to switching between specialized team members」——多实例并行的本质是把"角色"外化为配置 (p.278)。

## 第 9 章 Understanding Agent Skills（Agent 技能）

**章主旨**：skills 是 Anthropic 于 2025 年 10 月推出的能力扩展机制——把工作流、指令、脚本打包为结构化单元，靠 progressive disclosure（渐进披露）按需注入上下文；本章用对照实验建立直觉，再解剖其上下文流动，最后给出 skills/MCP/subagents/slash commands 四原语对比表。

**核心概念与方法**：
- **Progressive disclosure（全章基石）**：技能不常驻上下文——会话开始时每个技能只加载 name+description（约 100-200 tokens/个，与内部复杂度无关）；技能被选中才加载 SKILL.md 正文；正文引用的脚本只有真要执行时才载入，未用到的脚本永不进上下文 (p.282, 287, 301-302)。
- **对照实验**：无 skill 时让 agent "Make this web app Anthropic style"，它每次都去 anthropic.com 现场推导设计语言——重复任务重复采集；把设计规范写进 CLAUDE.md 的替代方案则让规范挂死在每条 prompt 上（后端任务也背着品牌上下文），造成上下文膨胀与退化；skill 是第三条路——用时才加载 (p.284-285)。
- **安装与生态**：`/plugin add marketplace anthropic/skills` 克隆到 `.claude/plugins`（官方 marketplace 技能启动时自动更新，第三方需手动或显式配置）(p.286)；技能可含脚本/可执行文件（skill-creator 带多个 Python 脚本），脚本可为 Python/Bash/JS，只要行为在 SKILL.md 里写清就能当确定性工具用 (p.288)。**Claude 自身的文档/幻灯片生成功能内部就是用 agent skills 实现的** (p.286)。
- **Opinionated workflows**：git-pushing 技能在 SKILL.md 里写死 "ALWAYS use the script - do NOT use manual git commands"，作者刻意封锁 agent 手敲 git 的路径——技能的本质是**把团队规范打包成受控能力** (p.290-291)。
- **选择机制的关键实验**：往 When to Use 节（frontmatter 之外）加触发词后技能照样触发——但那是语义巧合而非修改生效；**技能选择完全由 YAML frontmatter 的 name+description 驱动，frontmatter 以下的正文在选择阶段不可见** (p.295-296)。
- **双层许可**：激活技能与执行技能内脚本是两个独立权限；选"不再询问"改的是 settings.local.json 而非技能本身 (p.296-297)。
- **技能≠智能**：smart_commit.sh 的提交信息是静态模板拼文件数，"A skill is simply a packaging mechanism"；升级为脚本内调 `claude -p` 生成提交信息后形成分层系统：主 agent 选技能→技能跑脚本→脚本调 Claude CLI→CLI 产出→脚本消费——确定性编排与 AI 调用分层组合 (p.297-299)。
- **容错边界（精彩实验）**：把脚本挪出 scripts/ 目录、SKILL.md 路径失配——技能照样跑，因为技能不是对路径的刚性绑定而是上下文指令，agent 会自己巡查仓库找到文件；**文件挪位置可恢复，文件删除才真失败**；脚本执行失败时 agent 回退默认推理手工完成 push——技能不取代推理 (p.294, 299-301)。
- **context: fork**：frontmatter 写 `context: fork` + `agent: Explore` 可让技能跑在隔离子代理上下文，把中间推理与工具使用从主对话隔离 (p.301-302)。
- **四原语对比（表 9.1，全章结晶）**：Skills=main agent 线程执行/共享主上下文/懒加载高效率；MCP=server 执行/工具定义开跑前全量加载（5 个 server 可在首条 prompt 前吃掉 50,000 tokens）；Subagents=完全隔离的新鲜上下文/适合长程任务；Slash commands=用户触发/每次全量注入。经验法则：任务重、会撑爆主上下文→subagent；要自动专长或固化方法论→skill (p.302-304)。

**批判性评估**：①本章是全书上下文工程论证最扎实的一章，100-200 tokens/skill vs 50,000 tokens/5-server 的量化对比直接给出了选型判据；但数字是点估计，未说明测量口径。②"结构失配仍能跑"被当作特性展示，反读即是弱点：技能的声明式结构与实际执行解耦，意味着技能作者对执行路径**没有硬约束**——封禁 raw git 的"opinionated workflow"其实可被 agent 的路径自适应悄悄绕过。③100-200 tokens 的懒加载成本随技能数线性增长，装 100 个技能的隐性税书未讨论。④frontmatter 决定选择 → description 写作成了新的提示词工程，但书中没有给 description 的写法指引（触发词堆砌 vs 语义描述的权衡）。⑤`claude -p` 嵌套调用展示的分层组合很漂亮，但成本翻倍（外层+内层各一次推理）与死循环风险只字未提。

**金句**：
- 「Skills are not permanently loaded into the agent's active context...This design prevents unnecessary instructions from entering the working context」——渐进披露是整个技能机制的存在理由 (p.282)。
- 「A skill is simply a packaging mechanism. It can contain deterministic scripts, AI calls, or both」——技能不承诺智能，智能取决于你往包里放了什么 (p.297)。

## 第 10 章 Using Claude Code Desktop（桌面端与云端编排）

**章主旨**：Claude Code 被集成进 Claude 桌面/移动应用后，同一引擎获得两种运行形态——本地 Git worktree 并行与 Anthropic 云端容器化 background agents；本章演示三任务跨本地/云并行的完整编排-合并闭环，并给出"何时不该并行"的反清单。

**核心概念与方法**：
- **两种运行模式**：①Local worktree——一切在本机，Claude Code 自动创建 Git worktrees（多分支同时检出到独立目录，无需重复 clone）(p.309, 311-312)；②Cloud（Claude Code web / remote workers / background agents）——Anthropic 基础设施上的容器化实例，授予 GitHub 仓库权限后按"起实例→clone→改码→commit→开 PR"运转，「像项目里任何其他开发者一样干活」；并行实例数取决于你购买的开销 (p.309-310)。桌面 Code tab 与 CLI **共享同一引擎和配置**（CLAUDE.md、MCP servers、hooks）(p.308)。
- **三线并行实战**：云上 Claude Desktop 聊天做仓库调研（找高星 hooks 仓）+ 本地实例做 UI 动画（worktree: vigilant-fiestal）+ 云端 background agent 重设计 hero（分支 claude/anthropic-hero-design-<id>）——三条线同时推进，调研结果回灌本地第三 worktree（zealous-jemison）更新 hooks.json (p.314-321)。
- **云端 agent 的分支自纠**：background agent 起初从 main 而非 project/hookhub 检出，存在合并期不一致风险，随后自行 `git checkout origin/project/hookhub` 纠正并重建上下文 (p.318)——提示词里显式写目标分支是必要防线。
- **Worktree 六步模型**（p.325）：建 worktree+新分支→改动全在 worktree 目录内→commit 落在 worktree 分支→原分支完全不动→满意则合并→不满意删 worktree+分支零残留。worktree 名由 Claude Code 自动生成（vigilant-fiestel/zealous-jemison/suspicious-bassi 风格）(p.323, 325, 333)。**worktree 内的 commit 归属 worktree 分支而非原分支** (p.327-328)。
- **受控合并**：合并也委托给 Claude——它再造一个 worktree+临时集成分支 project/hookhub-merge，先在集成分支解决冲突（全局 CSS 冲突由 Claude 出方案、人批准），**推送前先本地跑 npm run dev 验证**（npm not found→source .zshrc→npm install→3002 端口起服务），验证通过才准许推入主开发分支 (p.333-339)。
- **移动端**：手机上发起的任务全部在云端执行（移动环境无本地执行），clone/检出/提交皆远程；**默认云环境不带 MCP、自定义 hooks、output styles** (p.339-342)；PR 初始指向 main 被人工改回 project/hookhub，评审仍是手动（可 @claude 评审 PR）(p.343-344)。「界面在变，底层开发流程不变」(p.345)。
- **何时不该并行（五反例）**：紧耦合特性（改同一文件/有依赖则必撞合并冲突或静默互覆）；共享状态与顺序约束（migration/config/类型定义的隐式依赖，两个 agent 往同一配置加条目必撞）；小任务（会话启动、读库、规划的开销可能超过省下的时间）；高协调成本（若要写超细 spec 才能防止互踩，说明并行收益已被边界定义吃光）；探索性/不确定工作（不确定性被并行乘法放大，一个专注会话迭代好过多个 agent 同时钻死胡同）(p.345-346)。
- **心法与清单**：并行最适合独立、范围明确、动不同代码区的任务；拿不准就先串行，确认无交互后再并行。清单：各任务独立文件/组件✓每个 prompt 里写明起始分支✓合并结果先测再推✓合并后清理 worktree 目录✓ (p.346)。

**批判性评估**：①本章把 Git worktrees 讲成"够用直觉"而不深究原理——对不熟 worktree 的读者友好，但 worktree 的坑（分支已检出于别处不能再检、残留目录清理）只以清单一笔带过。②云端 agent 起错分支后自纠的例子被正面叙述，实际暴露的是 background agent 对 prompt 中分支指令的服从性问题——若没人盯着，这次"shortly afterward 纠正"可能就是一次错基线的完整实现。③三线并行的演示雄辩，但成本（三次全量上下文构建+云实例费用）与合并冲突的解决时间被完全略去，"throughput 提升"缺乏对账。④"移动端全云"段落里 PR base 指错、默认环境无自定义配置两处都要人工兜底——恰恰说明全云工作流当时还不成熟。⑤五反例清单是全书少见的诚实自我限制，价值高于并行演示本身。

**金句**：
- 「If we do not like it, we delete the Worktree and the branch and leave no mess」——worktree 让"尝试"成为零成本的一次性沙箱 (p.325)。
- 「One focused session that iterates is more effective than several agents exploring dead ends at the same time」——并行的第一守则是不确定性乘法：探索期并行=同时放大未知 (p.346)。

## 第 11 章 Understanding Deep Agents（深度代理）

**章主旨**：这是全书的理论收束——建立生产级 agent 分类学（hybrid RAG→ReAct→shallow→deep），论证 shallow agent 的上下文窗口天花板，提炼 deep agent 的四大构件（规划工具/子代理/文件系统/大型 system prompt），并以 LangChain DeepAgents 的内置 system prompt 为标本解剖 harness 工程。

**核心概念与方法**：
- **分类学**：agents 域 → hybrid RAG（LLM 在预定义工作流里编排下一步）→ ReAct（LLM 决定用不用工具、观察、循环，源自 arXiv 2210.03629，是现代 agent 架构的共同祖先）(p.349-350)。
- **Shallow agent 天花板**：ReAct 被归为 shallow——问题不在能力而在**上下文窗口**：每轮迭代（决策→执行→结果回注）都让上下文变大，最终引发 context rot（上下文混淆/矛盾/污染），性能退化、agent 跑偏，同时每次调用 token 变重、延迟与费用同步上升 (p.350-351)。但 shallow agent 对只需几轮迭代的任务依然高效，大量生产系统就是这么跑的 (p.351)。
- **Deep agent 定义（务实版）**：无严格形式化定义，作者的判据是"能以质量与可靠性完成复杂长程任务"；可运行分钟/小时/天，可暂停、向用户要输入、再恢复 (p.351, 353)。deep research agent（Perplexity/Claude/ChatGPT 的 research 功能、开源 GPT Researcher）与 coding agent（Claude Code/Devin/Cursor/Gemini CLI）是两大子类 (p.351-352)。
- **创新在应用层**：基础模型改进是渐进的，应用层（Agent Harness：预置默认 prompt、工具处理、规划、文件访问的成品环境；harness engineering）才是快速前进的前沿 (p.352-353)。
- **四大构件**（LangChain 团队分析多个实现后的归纳）(p.353)：
  1. **规划工具**——显式而非隐式：Markdown to-do 清单，步骤间主动复盘更新（pending/in progress/completed），任务失败时**转向而非盲目重试**；Claude Code 内部实现为 TodoWrite（参数 `{todos: Todo[]}`）/TodoRead (p.354)。
  2. **子代理**——层级委派：主 agent 生成自身的特化实例，各带独立 system prompt/描述/工具；装修承包商类比（自带工具独立干活、只交最终结果）；subagent 内部跑自己的 ReAct 循环，只返回最终响应——上下文隔离+并行执行 (p.355-356)。
  3. **文件系统**——中间状态落盘：Read/Write/Edit/Glob/Grep 五件套（LangChain 版 ls/read_file/write_file/edit_file/glob/grep）——**暴露的是接口而非实现**，后端可为 Firestore/DynamoDB (p.357-358)。
  4. **大型 system prompt**——数百行，工业界投入巨量工程资源迭代维护 (p.359-360)。
- **三盒模型（上下文工程的核心图示，源自 LangChain 博客）**：Box 1=可用信息全集（蓝）、Box 2=agent 实际选进上下文的子集（红）、Box 3=完成任务真正所需（绿）。四种失败态：under-retrieval（漏）/over-retrieval（噪）/misaligned retrieval（找错地方）/context window 有限 (p.358-359)。**上下文工程的目标=让红圈尽量小且完全覆盖绿圈**；信息如何结构化、检索、排序往往比 prompt 本身更重要——推理再强，上下文错了结果就错 (p.359)。文件系统正是实现这一切的引擎：写入持久存储+glob/grep 精准选择，落地第 1 章上下文工程两大原则 (p.359)。
- **System prompt 五要诀**：明确身份与边界（是什么/不是什么）；赋能而非约束（给目标不给工具时刻表）；给推理框架不给流程图（可复用四步法胜过 If/Then 分支）；启发式边界（"always choose the simplest solution"一条压缩原则当贪心启发式覆盖上千边界情况）；语言效率（不重复不冲突）(p.360)。
- **LangChain DeepAgents 内置 prompt 标本**（MIT 许可，全书唯一完整引用的工业 prompt）：禁止废话前奏、专业客观（准确性优先于迎合用户、用户错了要尊重地反驳）、先读后改、模仿现有风格、Understand→Act→Verify 三段工作法（"Your first attempt is rarely correct — iterate"）、独立操作合并成单次并行工具调用、文件分页读取（先 `read_file(path, limit=100)` 扫结构、offset/limit 定向读、仅为编辑才全读）(p.360-362)。定位：**system prompt 是认知基线——过度硬编码破坏推理能力，过度空泛导致混乱失控** (p.362)。

**批判性评估**：①本章与第 1 章首尾呼应（context engineering 四操作→三盒模型→文件系统落地），是全书最成体系的理论章；但"deep agent 无形式化定义"本身说明该概念仍处于营销词与工程术语之间，四大构件是充分经验的归纳而非必要条件证明。②ReAct=shallow 的判定把"迭代深度"偷换成"任务深度"——ReAct 循环配上好的上下文管理同样能跑长程（作者自己在第 7 章的 subagent 内部就是 ReAct 循环），分类学更多是修辞性的。③三盒模型是极好的思维工具但缺度量：红绿圈对齐度如何测量，书未给出任何可操作的评估方法。④TodoWrite 的参数级细节（`{todos: Todo[]}`）与内部分类（如 TodoRead 已被后续版本合并）随时会漂移，引用需谨慎。⑤LangChain prompt 标本的价值在"可对照复用"，但书未讨论它与 Claude Code 自身系统提示词（第 2 章逆向所见）的异同——错过了一次最好的对比机会。

**金句**：
- 「The goal of context engineering is to make the red circle as small as possible while fully covering the green circle」——上下文工程一句话总纲：最小充分检索 (p.359)。
- 「Relying on overly specific hardcoding breaks the model's ability to reason, while relying on vague instructions results in chaotic inconsistency」——系统提示词的 Goldilocks 区间：具体到可复用，抽象到可泛化 (p.362)。

## 第 12 章 Unlock Your Exclusive Benefits（Packt 权益页，无技术内容）

仅 4 页：指导读者凭发票在 packtpub.com/unlock 解锁随书权益（PDF 副本/代码包），随后是 Packt 数字图书馆订阅广告与"其他你可能喜欢的书"书目（含 *Learn Model Context Protocol with TypeScript* 等）(p.364-369)。无任何技术内容，精读从略。

---

## 对 Agent 设计的启示

- **上下文是 agent 质量的上界**：推理再强，窗口里没有对的信息就产不出对的结果；信息如何结构化、检索、排序往往比 prompt 措辞更根本 (p.359)。
- **上下文工程四操作是 agent 设计的元语言**：write（持久记忆）/select（动态选择）/compress（压缩）/isolate（隔离）——全书一切 harness 特性（CLAUDE.md、skills、subagents、compact）都是这四操作的具体化 (p.37)。
- **能力定义必须懒加载**：skill 只常驻 100-200 tokens 的 frontmatter，MCP 却在首条 prompt 前预载全部工具定义（5 个 server 可达 50,000 tokens）——可注入的能力设计应向 skill 而非 MCP 看齐 (p.301-302)。
- **上下文污染可量化、可治理**：/context 实测 MCP 工具描述吃掉近 20% 窗口，`--strict-mcp-config` 收紧后降至约 2.4%——"上下文预算审计"应成为 agent 系统的常规运维科目 (p.138, 140)。
- **隔离是扩展的第一手段**：subagent 只回传一条浓缩响应，试错成本锁死在子上下文里——"工件落盘、消息走摘要"应成为多 agent 通信的默认协议 (p.210-211)。
- **文件系统是最被低估的 agent 基础设施**：它同时实现"写入持久存储"与"glob/grep 精准检索"两大上下文工程原则，是长程任务的物理引擎——agent 间共享状态优先走文件而非对话历史 (p.359)。
- **显式规划优于隐式思维链**：Markdown to-do 在步骤间被主动复盘更新，任务失败时转向而非盲目重试——把计划外化为可审查工件是长程可靠性的来源 (p.354)。
- **System prompt 是认知基线而非操作手册**：过度硬编码破坏泛化、过度空泛导致失控；好 prompt 给推理框架与启发式边界（如 "always choose the simplest solution"），不给 If/Then 流程图 (p.360-362)。
- **描述字段是双刃注入点**：subagent/skill 的 description 决定主 agent 何时调用它，同时也是不可信第三方定义的提示词注入通道——供应链信任边界必须落在能力定义文件上 (p.217-220, 295-296)。
- **打包不等于智能**：skill 可以是纯静态脚本，智能与否取决于包里放了什么——确定性编排（脚本）与 AI 调用（`claude -p`）分层组合才是可控架构 (p.297-299)。
- **失败回退是 harness 的免疫系统**：脚本失败回退默认推理、文件挪位靠仓库巡查自愈——任何能力扩展都不能删除 agent 的基础推理能力 (p.294, 299-301)。
- **并行前先判独立性**：紧耦合、共享状态、小任务、高协调成本、探索性工作五反例——不确定性会被并行乘法放大，先串行、确认无交互再并行 (p.345-346)。
- **Harness 工程是当前创新前沿**：基础模型改进是渐进的，应用层（预置 prompt/规划/工具处理/文件访问的成品环境）才在快速演进——造 agent 的杠杆在 harness，不在等模型 (p.352-353)。
- **元提示词是极端实验而非默认工具**：接收 prompt 生成 prompt（高阶函数式）、零编排代码，但解析错误会复制到全部 N 个变体——适用面窄，慎用 (p.240-241)。

---

*本详解基于全书 377 页逐段精读产出；所有页码为文本层 `<!-- p.N -->` 锚（与印刷页码存在系统性偏移）。书中行为基于写作时的 Claude Code 版本，特性演化快，落地前请对照官方文档复核。*


