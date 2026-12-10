---
unit: book-agentic-coding-claude-code
title: Agentic Coding with Claude Code
type: book
source: books/agentic-coding-claude-code.md
level: 进阶
topics: [Claude Code, context engineering, MCP 上下文污染, subagents, agent skills, progressive disclosure, hooks, output styles, Git worktree 并行, deep agents, 三盒模型, GitHub Actions 集成]
related: [card-p1-claudecode-rea-harness, card-p6-local-harness-lessons, book-roadmap-agentic-ai-engineer-2026, book-codex-cli-agentic-engineering, doc-agent-methodology]
---
# Claude Code 使用者视角工程手册逐章详解（context engineering 主线＋12 章机制拆解＋14 条设计启示）
Eden Marco（Packt 2026-03）全书 377 页的逐章精读卡。给要设计/审计 agent harness 的 agent 当导航：每章＝章主旨／机制细节／批判性评估／金句，机制层（五层记忆、四原语对比、三盒模型）可直接引用。

## 根本价值
把「agent 工程的本质是 context engineering 而非 prompt engineering」论证成体系：Ch1 四操作（write/select/compress/isolate）是全书元语言，后续一切特性（CLAUDE.md、skills、subagents、compact）都是其具体化。独特之处＝**量化实测与正反对照实验**：MCP 上下文污染 20%→2.4% 的治理数字、无 CLAUDE.md 破坏外部 API 契约的失败演示，比同类教程的书架描述硬。

## 关键结论
- 上下文失控三病理：context poisoning（幻觉/工具输出污染后续）、confusion（无关上下文）、clash（内部自相矛盾），前兆＝窗口超限/成本上升/性能渐退（L24）。
- 五层记忆体系：Managed Policy（不可覆盖）→User→Project→Project Rules→Project Local；cwd 向上递归合并、向下懒加载（L62）。
- Ch2 关键行为事实：memory 文件**不自动加载**是白名单设计，其余记忆靠 `@` 显式引用或 hooks 条件注入——「按需加载」是用户侧 context engineering 核心杠杆（L44、L51）。
- MCP 实测：4 个 server 未写 prompt 即吃近 50% 窗口；`--strict-mcp-config` 后占比 20%→2.4%（L81）；四大局限＝污染（58 工具≈5.5 万 token）／ping-pong／native tongue／schema 不述用法（L82）；CodeMode 用代码调 MCP 更优（L83、L90）。
- MCP 安全钉版：server 以用户权限本地跑代码，须当第三方依赖对待——审源码、选可信维护者、不提权（L79）。
- subagent＝上下文单向阀：spawn 时全新 context、结束只回一条浓缩响应，试错 token 全部隔离；description 字段是拼接进主 agent 决策回路的注入点，第三方定义＝供应链注入通道（L136、L139、L147、L252）。
- 四原语对比（表 9.1）：skill 常驻仅 100-200 tokens vs 5 个 MCP server 首条 prompt 前可吃 50,000 tokens；name+description 完全决定技能选择（L175、L179、L184）。
- 并行纪律：任务独立才可并行（全栈特性是典型反例）；同分支多实例自认 inherently fragile，工业标准是 worktree 隔离（L118-120）。
- 何时不该并行五反例：紧耦合／共享状态／小任务／高协调成本／探索性工作——「不确定性被并行乘法放大」（L203、L210）。
- deep agent 四构件＝规划工具＋子代理＋文件系统＋大型 system prompt；三盒模型：红圈（选进上下文）尽量小且完全覆盖绿圈（真正所需）（L221-226、L233）。
- 尾部 14 条设计启示：上下文是质量上界、能力定义必须懒加载、工件落盘消息走摘要、system prompt 是认知基线非操作手册、harness 工程是当前创新前沿（L244-257）。

## 去哪查
- L1-6 书目信息：作者／出版社／ISBN／一句话定位
- L8-15 全书脉络：三 Part 分章页码表
- L17-33 Ch1 Context Engineering：四操作／三病理／Goldilocks prompt 区
- L35-52 Ch2 The Gist：HookHub 起步／spec 工作流／memory 不自动加载
- L54-70 Ch3 Commands：slash 命令／hooks 五事件／五层记忆／skills
- L72-90 Ch4 MCP Servers and Plugins：架构 1:1 client／污染实测／四局限／CodeMode／plugins
- L92-108 Ch5 GitHub：@claude 修 issue／无 CLAUDE.md 失败案例／修复闭环
- L110-126 Ch6 Planning and Multi-agent：plan mode 只读约束／并行判据
- L128-148 Ch7 Subagents：单向阀机制／tool pollution／Infinite Agentic Loop 元提示词
- L150-168 Ch8 Output Styles：system prompt 指令段替换／YAML 即协议／status line 读 JSONL 转录
- L170-190 Ch9 Agent Skills：progressive disclosure／opinionated workflows／四原语对比表
- L192-210 Ch10 Desktop：worktree 六步模型／云端 background agents／五反例
- L212-234 Ch11 Deep Agents：分类学／shallow 天花板 context rot／四大构件／三盒模型／五要诀
- L236-238 Ch12 Packt 权益页（无技术内容）
- L242-257 对 Agent 设计的启示（14 条带页锚）
- 尾注（L261）：页锚口径与版本时效声明

## 何时来查
- 问「Claude Code 记忆/技能/subagent/MCP 机制与选型」→ 先读本 digest，再读 L62、L175-184、L136-139
- 问「MCP 上下文污染怎么量化和治理」→ L81-86
- 问「多 agent 并行判据、worktree 实操」→ L118-120、L200-210
- 问「deep agent 定义与四构件、三盒模型」→ L212-234

## 局限与勘误
- 尾注自述（L261）：页码为文本层 `<!-- p.N -->` 锚、与印刷页码有系统性偏移；书中行为基于写作时 Claude Code 版本，特性演化快、落地前须对照官方文档复核。
- 源件未见「回执／验收记录」节（库内其他书详解多带主会话验收段），抽验只能回对详解正文与原书。
- 详解批判自曝的时效/风险点：模型清单与价格强时效（L59、L66）；Ch1 Task 伪代码原书自标注仅示意（L29）；插件 uninstall 截稿时是坏的（L86）；Ch5 对照实验略有偏置（L101、L104）；Infinite Agentic Loop 成本未量化（L144）。
