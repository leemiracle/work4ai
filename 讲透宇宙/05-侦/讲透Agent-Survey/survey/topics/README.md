# 主题分册（15 篇）· 按主题深入

> **一句话**：《Agent知识总汇手册》是横切总览；这里是按主题的纵向分册——每篇固定五节：**我们已经知道什么**（带可回源的锚）／**关键仓**（★ 与研究深度取自 `REPOS.tsv` 现算）／**按需求去哪读**／**未决与盲区**／**口径**。只转述本机已有材料，不做新研究。
> 数据截止 2026-12-09。锚有两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（标「digest」的是二手导航，回源件再引用）。各篇第 5 节写了锚根路径约定。
> 15 篇合计 156762 字节、568 个锚。机检：`python3 tools/build_landscape.py --check-topics`（结构／篇幅／仓表行回表／锚越界），现行 `PASS FAIL=0`。

## 怎么选篇

| 你要… | 读 |
|---|---|
| 选或搭一个 coding agent／harness | T01；上下文与压缩看 T03；工具与协议看 T04 |
| 选 agent 框架、决定循环与编排放哪层 | T02（三框架源码对照）；要拆多 agent 先看 T06 |
| 做记忆系统 | T05（本机最薄的主题，先看它的「未决」） |
| 接 MCP／A2A、设计工具 schema | T04 |
| 做 skills 生态或提示词工程 | T08 |
| 做浏览器／电脑操作 agent | T09 |
| 做 RAG 或检索底座 | T10 |
| 做 Deep Research 类产品或垂直 agent | T11 |
| 做评测、可观测、安全审计 | T12；四仓默认安全姿态见手册 §5 |
| 训练 agent（agentic RL） | T13（本机 A 档最密的主题） |
| 选运行时／沙箱／工作流平台 | T14 |
| 自己搭 agent、跑舰队、回流教训 | T15 ＋ skill `harness-engineering` |

## 十五篇一览

<!-- AUTO-TABLE-BEGIN（由 topics/_INDEX.tsv 生成；改分册后重跑 --check-topics 再刷新本表） -->
| # | 主题 | 行数 | 字节 | 锚数 | 关键仓行 | 机检 WARN |
|---|---|---|---|---|---|---|
| T01 | [编码 agent 与 harness](T01-coding-agent-harness.md) | 76 | 11790 | 60 | 20 | 0 |
| T02 | [agent 框架与编排](T02-frameworks-orchestration.md) | 76 | 10538 | 41 | 20 | 0 |
| T03 | [上下文工程与压缩](T03-context-engineering.md) | 69 | 9550 | 39 | 13 | 0 |
| T04 | [工具层与 MCP／A2A 协议](T04-tools-mcp-a2a.md) | 75 | 11187 | 41 | 18 | 0 |
| T05 | [记忆与状态](T05-memory-state.md) | 67 | 8868 | 36 | 12 | 0 |
| T06 | [多智能体协作](T06-multi-agent.md) | 70 | 10071 | 58 | 13 | 0 |
| T07 | [规划与自进化](T07-planning-selfevolution.md) | 63 | 10987 | 43 | 8 | 0 |
| T08 | [Skills 与提示词工程](T08-skills-prompting.md) | 74 | 11009 | 42 | 19 | 0 |
| T09 | [浏览器与计算机使用 agent](T09-browser-computer-use.md) | 76 | 10973 | 21 | 20 | 3 |
| T10 | [RAG 与检索底座](T10-rag-retrieval.md) | 73 | 8785 | 29 | 17 | 0 |
| T11 | [Deep Research 与垂直领域 agent](T11-deep-research-vertical.md) | 74 | 9544 | 33 | 18 | 0 |
| T12 | [评测、可观测与安全](T12-eval-observability-security.md) | 77 | 9845 | 30 | 20 | 2 |
| T13 | [agent RL 训练](T13-agent-rl-training.md) | 80 | 12434 | 25 | 20 | 4 |
| T14 | [运行时沙箱与工作流平台](T14-runtime-sandbox-workflow.md) | 77 | 10858 | 33 | 20 | 0 |
| T15 | [本机实战自建 agent 与舰队运维](T15-local-practice-fleet.md) | 65 | 10323 | 37 | 7 | 1 |
<!-- AUTO-TABLE-END -->

## 哪里薄、哪里厚（写作工人自报＋独立审查结论）

- **最薄＝T05 记忆**：L6 层 11 仓全部只有知识层，头部仓 mem0／letta／MemOS 本机没有一手核对——选型结论不可下，只能给「去哪读」。
- 次薄：T06 多智能体（13 仓 12 个 C）、T04 工具协议（18 行 16 个 C）、T02 框架（20 行 14 个 C，langchain 只有图谱没有精读）、T08 技能（19 行 11 个 C）、T11（A 档 0）、T14（两张清单 31 仓 0A0B，唯一深资产是 openclaw）。
- **厚**：T01（四审计＋Claude Code 逆向＋13 仓能力卡）、T03（四 harness 的压缩机制一手实证＋讲透 Context 八个实验）、T07（一手实验＋QDA）、T13（ZJU-REAL 23 仓 A 档＋AgentRL 生态深读）、T15（两本「宪法」＋回流账本）。

## 验收（2026-12-09）

- **机检**：`--check-topics` → `PASS FAIL=0 WARN=10 files=15`（WARN 全是路径简写与节名区间写法，人工看过，内容无误）。
- **独立审查（逐锚语义）**：T09–T15 抽 114 条——支撑 82／部分 26／不支撑 2／证据不足 4，P0 4／P1 3／P2 23，全部处置；其中 T15 的 5 处 PROGRESS 锚审查员按规则未读，由主会话逐行复核，全部支撑。T01–T08 抽 139 条——支撑 126／部分 12／不支撑 1，P0 9（8 条内容写错，集中在 T07 的枚举名）／P1 7／P2 20。两份意见共 23 条 P0／P1、43 条 P2 已全部发回原工人逐条处置，主会话抽验处置结果全部成立。
- **主会话**：两组工人自报的 15 条「最有把握」锚逐条回源，15/15 支撑；T01、T13、T15 通读。
- 写作期纠正过两类系统性问题：digest 锚后面跟了 digest 行内引用的「源件行号」（对 digest 越界，T01–T03 共 11 处）；《Agent知识总汇手册》只能定位不能当锚。

## 口径

- ★ 与深度档照 `REPOS.tsv`（A 深研／B 图谱／C 知识层／D 仅克隆或清单）；仓表按各篇第 5 节写的条件筛选，多数篇受 20 行上限所限只列 ★ 最高的一部分。
- 主题标签（`topic18`）是关键词分类，只用来排队，不用来下结论。
- 结论转述自源件，未重跑任何基准；C 档仓的「一句话定位」多转述自 DeepWiki 知识层（二手文档）。

## 维护

- 改了分册：重跑 `python3 tools/build_landscape.py --check-topics`，再照 `topics/_INDEX.tsv` 刷新上表。
- 新增主题：在 `tools/TASKBOOK-topics.md` 的清单里加一行，照五节结构写，再往 `seed/units-seed.tsv` 登记。
