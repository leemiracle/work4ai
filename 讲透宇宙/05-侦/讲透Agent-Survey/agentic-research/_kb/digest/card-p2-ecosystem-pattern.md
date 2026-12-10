---
unit: card-p2-ecosystem-pattern
title: P2 agent-repos 生态模式卡
type: card
source: projects/p2-ecosystem-pattern-card.md
level: 工程
topics: [生态实证, agent-repos, 主题版图, 标签噪声, DeepWiki 覆盖, 代表仓深析, 平台化路线, D1-D14 映射, 抽样核实]
related: [card-p5-cross-topic-synthesis, card-p6-local-harness-lessons, audit-deepseek-harness, book-agentic-coding-claude-code]
---
# agent-repos 2543 仓生态模式卡（18 主题版图＋17 仓深析＋8 仓抽样核实＋D1-D14 映射）
2500+ agent 相关仓里反复出现的架构与工程模式，为 agent 方法论 D1-D14 提供生态层实证参照。全卡数字出自 TSV 现算、经主会话逐格复核。

## 根本价值
解决「按什么证据谈 agent 生态共识」：全量统计可复算（条件写在正文）＋主题级标签噪声逐类实测＋8 仓对页抽样核实＋D1-D14 全维度生态映射；验收当场揪出 openclaw 机制误写、就地更正 43 处。

## 关键结论
- 证据基座：主数据表 repos-scored.tsv 共 2554 行×14 列（L9）；统计口径 tier∈{A,B,C} 的 2543 行（L10）；star 分层 A（>10k）243／B（>1k）391／C 1909（L12）；dw 列 TRUE_100 1325／NOT_INDEXED 1211／NO_DATA 18（L14）；本仓群几乎没有 understand 图谱（graph 列仅 partial 4＋graph 3），架构证据＝DeepWiki 章节骨架＋readme_head、非代码级验证（L15）。
- 结构性总判断：「agent-repos」名下仓群 88% 不是 agent 仓，真正的 agent 框架/应用约 300 仓占 12%（L263）。
- 标签噪声是读这份数据的第一陷阱：rag-memory star 头名 JeecgBoot 48,334★ 实为 Vue 低代码平台（L121）；mcp-tools 类名与内容的一致性在 18 类中最差（L143）；eval-safety A 层几乎全军覆没、按 star 排序读头部会 100% 读错主题（L197）；science-bio A 层 4/5 误分（L260）。
- DeepWiki 收录偏食：mcp/skills 类覆盖 97%（L124）；research-artifact 仅 7%、全类无一个 A/B 仓，是结构性盲区（L258）；知识基础设施按社区热度加权，论文仓与个人仓必须自建知识资产（L340）。
- 未收录结构：1214 未收录＝全判定仓 47.9%，主体是大 org 长尾仓（NVIDIA 362／allenai 296）而非个人散仓（L347）；活跃≠被收录，未收录仓 45%（552 仓）2026 年仍活跃（L348）；收录转化率 ~0.04%/天、短窗重探零收益（L351）。
- 头部三种平台化路线：消息基础设施化（openclaw 393,384★，Gateway/Runtime/Channels/Extensions 分层、权限模型第一公民）（L235）；技能生态化 superpowers 与工作流编排化 dify 并列（L287）；A 层框架五差异化生存＝平台化/集成矩阵/垂直全栈/单点（L287）。
- D 维映射要点：生态里没有跑通的通用开放域 agent、成功者全部先收窄任务域（L310、L327）；deer-flow 硬边界规则＝App 可 import Harness、Harness 禁止反向依赖（L299）；D8 权限＝声明式规则＋可审计 Approval Token＋审计轨迹三件套（L317）。
- 抽样核实：8 仓中 6 支持、2 部分支持、0 不支持（L304）；两个跨类标签仓（deer-flow/claw-code）的架构证据反而 strongest——标签噪声不妨碍骨架证据可用（L304）。
- 验收质量：主会话用 python 现算 18 个主题类统计与卡内逐格一致（L380）；主要发现＝openclaw 行把页里没有的机制写成有（L382）；就地更正 43 处、P2 已验收（L384、L398）。

## 去哪查
- L5-27 0 头部：数据口径＋证据强度四级表
- L29-32 1 主题版图导读：统计条件与噪声预告
- L33-56 1.1 agent-framework（n=83，双编排范式）
- L56-78 1.2 coding-agent（n=70，2026 活跃 97%）
- L78-101 1.3 research-agent（n=50，覆盖 30% 全表最低档）
- L101-122 1.4 rag-memory（n=44，JeecgBoot 误分见 L121）
- L122-145 1.5 mcp-tools（n=371，覆盖 97%＋标签最重灾区）
- L145-166 1.6 infra-platform（n=171，dify 模板）
- L166-187 1.7 browser-computer-use（n=12）
- L187-207 1.8 eval-safety（n=195，A 层误分重灾区）
- L207-229 1.9 prompt-skills（n=24，哑铃形）
- L229-250 1.10 apps-chat（n=42，openclaw 消息基础设施化）
- L250-263 1.11 其余八类合观（1481 行占 58%，gpu 最大 n=376）
- L265-287 2 代表项目深析 17 项（openclaw/superpowers/claw-code 等）
- L289-304 3 抽样核实 8 仓表（支持/部分支持判定＋openclaw 更正）
- L306-323 4 生态→方法论映射表 D1-D14
- L325-341 5 对 Agent 设计的启示 15 条
- L343-363 6 盲区与局限（证据边界 8 条）
- L365-376 7 未覆盖项清单 10 条
- L378-398 验收记录（更正 43 处明细）

## 何时来查
- 问「某主题类（框架/coding/评测/RAG/MCP/平台）生态规模与反复模式」→ L29-263 对应节
- 问「哪条设计维度有生态级佐证」→ L306-323 D1-D14 表＋L325-341 启示 15 条
- 问「DeepWiki 覆盖结构/未收录仓/收录转化率」→ L14、L347-352
- 引用按主题切片或 star 排序的生态结论、或找头部代表仓架构关键词 → 先看 L121/L143/L197 噪声实例，再 L265-287 十七项深析

## 局限与勘误
- 本卡证据边界自认（L354-363）：章节骨架≠实现质量、零代码级验证、抽样核实只覆盖 8 仓×1-2 章、国产仓深析薄（仅 deepseek-harness 一家）、star 口径是 2026-10~11 快照、C 层 1909 仓标签一致性未验。
- 验收更正要点（L382-392）：openclaw durable ingress 原文无 exactly-once／nonce／bot 环路保护，实为重放缓存去重＋stall watchdog＋崩溃恢复清扫（L382）；dify wiki 全书无 DAG 字样（L389）；A 层 243 行分解＝TRUE_100 234＋NO_DATA 6＋NOT_INDEXED 3（L352、L392）。
- 未覆盖（L365-376）：browser-use 60 仓集群不在本 TSV、结论不外推；claude-code REA 逆向 14 册未与本卡交叉比对；HKUDS OpenHarness 等未深读。
