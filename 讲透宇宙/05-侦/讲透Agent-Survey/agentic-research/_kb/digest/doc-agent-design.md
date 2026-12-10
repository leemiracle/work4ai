---
unit: doc-agent-design
title: AGENT-DESIGN 骨架 v0.1
type: doc
source: AGENT-DESIGN.md
level: 工程
topics: [agent 设计维度, 逐项选择表, D1-D14 决策清单, 回填协议, 项目参照资产池, harness 选型, 框架对比, 书页出处锚]
related: [doc-agent-methodology, book-building-agentic-ai-systems, book-codex-cli-agentic-engineering, book-agentic-coding-claude-code, book-ai-security-engineering, book-agentic-mesh]
---
# Agent 设计「逐项选择」的 14 维度骨架（回填区尚空，无已选定方案）
给 agent 设计决策划了 D1–D14 的维度框架＋每维关键决策点＋主要来源书，并配一个本机实证资产池供「实际项目参照」。当前只是骨架：逐项选择表空置，没有任何可引用的选定结论。

## 根本价值
解决「agent 设计时该逐哪些项做选择、每项去看哪本书、参照哪个真项目」。独特之处是把**书证（书名 p.N 页锚）与机证（仓/文件路径）绑在同一张表**的回填协议——15 本逐章详解完成后按此协议定稿。价值在框架与口径，不在结论。

## 关键结论
- 状态＝骨架 v0.1，标题自述「逐项选择（全量档·骨架 v0.1）」（L1）；维度框架已立，「选定方案/理由/书页出处/项目参照」四列需 15 本逐章详解（books/*.md）完成后回填并定稿（L3）。
- 两条用户裁决均落在 2026-11-26：逐项选择各配一句话理由；必须结合各 agent 实际项目参考（L4）。
- 双轨出处格式：书证写「书名 p.N」（text/<id>.md 页锚）；项目参照写仓/文件路径（L5）。
- 维度清单 v0.1 从 15 本目录归纳、详解期可增补（L7）；从 D1 定位与任务边界（L11）到 D14 落地形态（L24）共 14 维。
- 每维挂主要来源书列（表头 L9）：D3 Agent Loop 与 Harness 对应 Codex CLI／Claude Code／Building（L13）；D8 安全与信任指定 AI Security Engineering 整本（L18）。
- D12 框架选择的候选谱＝自研 harness vs LangChain/CrewAI/AutoGen/SK/Strands/ADK（L22）。
- 逐项选择表（回填区）从标题到说明行之间没有任何已填表格行；填写口径＝每项含选定方案、一句话理由、书页出处、实际项目参照，参照 agent-repos 等本机资产实证（L26、L28）。
- 候选资产池六项：Claude Code 逆向（agent-loop/tools 80/权限/hooks/subagent/skills 一手机制）（L32）；agent-repos 2554 仓知识库＝DeepWiki 1325＋repo-docs 1198（L33）；讲透AgentEco 114 仓（L34）；本机 understand 图谱线（agentscope/camel/MetaGPT 等全链产物）（L35）；ZJU-REAL 30 仓（2026-11-26 新克隆，Easel/ClawGUI/HugAgentOS 等 GUI-Agent）（L36）；cs-ai-agent／dsh-superagent-prototype 本机实践（L37）。

## 去哪查
- L1-6 文首约定：骨架状态／两条用户裁决／双轨出处格式
- L7-25 设计维度清单：D1–D14 表（维度｜关键决策点｜主要来源书）
- L26-29 逐项选择表（回填区）：空置＋四列填法
- L30-37 实际项目参照系（候选资产池）：六项本机实证资产

## 何时来查
- 问「agent 设计要覆盖哪些决策维度／某维度主要看哪本书」→ 读 L9-24 维度表即可，不必读他处
- 要动笔回填逐项选择 → 先读 L3-5 口径（四列＋一句话理由令＋出处格式），再到 L30-37 挑项目参照
- 问「本机有哪些可当设计参照的实证资产」→ L30-37
- 要选型/审查的完整方法论 → 去 skill agent-methodology（或 doc-agent-methodology digest），本件只管维度框架与回填协议

## 局限与勘误
- 源件自述骨架阶段，逐项选择表空置，无任何已选定方案可引（L3、L26-28）；维度表本身「详解期可增补」也未定稿（L7）。
- 资产池计数（2554／1325＋1198／114／30 仓）为源件自报快照数字（L33-36），digest 未独立复核。
