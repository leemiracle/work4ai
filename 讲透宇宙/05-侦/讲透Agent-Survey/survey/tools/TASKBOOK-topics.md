# TASKBOOK · 主题分册（topics/，15 篇；2026-12-09 精简档）

> 派发：主会话（glm-5.4）规划，两个写作工人（glm-5.3）分 A／B 组执行。任务书原文即本文件。

## 0. 一句话

给 15 个 agent 主题各写一页**导航型分册**，放 `/usr-data/data2/aiplus/agent-survey/topics/`：这个主题**本机已经知道什么**（带可回源的锚）、**关键仓有哪些且研究到哪一步**（仓表现算）、**该去哪读**、**还有什么没解决**。只转述本机已有材料，**不做新研究**。

## 1. 硬约束

1. **只读来源白名单**（§4），不联网、不 clone、不跑任何脚本；只写两处：`topics/T*.md`（你组的文件）与 `tools/_progress-topics-<A|B>.txt`（进度行）。不动别人的文件、不动根下任何机算件与种子。
2. **每条结论必须带锚**。锚两种写法：①源件锚——`<相对路径> L起-止` 或 `<相对路径> §节名`（行号用 `grep -n` 或 Read 工具的真实行号；节名须是源件里真有的标题）；②digest 锚——`_kb/digest/<id>.md L<n>`，必须标明是 digest。数字、引语照原文；源件没有的写「源件未说明」，不编。**一条结论里有几个分句，每个分句各挂各的锚。**
3. 《Agent知识总汇手册》与本任务书都是转述件，**只能用来定位，不能当锚**——结论的锚要挂到它们指向的源件（书卡／审计／讲透文档／组 README）或该单元的 digest。
4. **关键仓表一律现算**：从 `/usr-data/data2/aiplus/agent-survey/REPOS.tsv` 取（制表符分隔，第 1 列 `slug`、第 4 列 `stars`、第 21 列 `depth`、第 22 列 `deep_units`、第 15 列 `w4ai_unit`、第 6 列 `layer12`、第 7 列 `topic18`、第 8 列 `hlayer7`），用 `awk -F'\t'` 按条件筛，不手抄、不估。表里每行的 ★ 与深度必须能在 `REPOS.tsv` 里原样找到。
5. **篇幅**：每篇 6–12KB（用 `wc -c` 现数）；禁出现「待补」「TODO」「FIXME」。
6. **每写完一篇立即用 Write 落盘**，再用 Bash 往进度文件追加一行（`date '+%F %T'` 现取｜文件名｜字节｜锚数）。组内按编号顺序写。
7. 被限流打断后继续前先 `ls topics/`：自己组里已落盘且完好的不重写。
8. 长行源件（`AGENT-METHODOLOGY.md`、P 卡、审计卡）用 `sed -n 'Np'` 整行打印，别用 `cut -c` 截断——关键句常在行尾。读大件先 `grep -n '^#'` 取章节地图，再按行段 Read。
9. 超过 30 分钟没落第一篇 → 用 SendMessage 向 main 报一句进度。

## 2. 每篇的固定结构（五节，顺序与标题不许改）

```
# T<NN> · <主题名>（agent 知识分册）

> **一句话定位**：这个主题在 agent 版图里是什么、本机研究到哪一步（档位数字取自 `REPOS.tsv`／`STATS.md` 现算）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么
- **<结论一句>**（<锚>）
<6–12 条；先放最硬、最可迁移的；每条带锚>

## 2 · 关键仓（<N> 个，数据取自 REPOS.tsv）
| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
<8–20 行；★ 与深度照 REPOS.tsv；「一句话定位」凭你读到的材料写，没材料就写「仅知识层，未读」；「去哪读」写 deep_units 里的卡名，或 w4ai_unit 的最后两段，或「仅 DeepWiki：<讲透单元>」>

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读
| 你要… | 读什么 | 为什么是它 |
|---|---|---|
<5–10 行；覆盖入门／选型／动手／深挖四类需求>

## 4 · 未决与盲区
- <哪些仓只有知识层、哪条结论只有单一出处、源件自己标的未核实项、口径陷阱>
<3–8 条>

## 5 · 口径
- 本页数字来源：`REPOS.tsv`（<筛选条件>）、`STATS.md`／`LAYERS.md`。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（标「digest」的是二手导航，回源件再引用）。
- 转述声明：结论转述自上述源件，未重跑任何基准。
```

## 3. 十五个主题与分组

| 编号 | 文件名 | 主题 | 仓表筛选提示（`REPOS.tsv`） |
|---|---|---|---|
| T01 | `T01-coding-agent-harness.md` | 编码 agent 与 harness | `layer12`=L2编码Agent；加 A 档里的 openclaw／ECC／hermes-agent／claw-code／opencode 两份 |
| T02 | `T02-frameworks-orchestration.md` | agent 框架与编排 | `layer12`=L1框架 |
| T03 | `T03-context-engineering.md` | 上下文工程与压缩 | 按 slug：openai/codex、deepseek-ai/deepseek-harness、earendil-works/pi、anthropics/claude-code、ultraworkers/claw-code |
| T04 | `T04-tools-mcp-a2a.md` | 工具层与 MCP／A2A 协议 | `layer12`=L4MCP协议；AAIF 组（a2aproject/A2A、modelcontextprotocol/modelcontextprotocol、agentgateway/agentgateway、theagentrouter/agent-router、agentsmd/agents.md、aaif-goose/goose） |
| T05 | `T05-memory-state.md` | 记忆与状态 | `layer12`=L6记忆状态；加 letta-ai/letta、libingzheren/Jev-Mem |
| T06 | `T06-multi-agent.md` | 多智能体协作 | `layer12`=L8多智能体；加 crewAIInc/crewAI、microsoft/autogen、agno-agi/agno |
| T07 | `T07-planning-selfevolution.md` | 规划、推理与自进化 | 按 slug：humanfia/qda、Significant-Gravitas/AutoGPT、ZJU-REAL/HugAgentOS、FoundationAgents/MetaGPT |
| T08 | `T08-skills-prompting.md` | 技能（Skills）生态与提示词工程 | `layer12`=L10技能资源；加 obra/superpowers、f/prompts.chat、affaan-m/ECC |
| T09 | `T09-browser-computer-use.md` | 浏览器与计算机使用 agent | `layer12`=L3ComputerUse；`slug` 以 `browser-use/` 开头 |
| T10 | `T10-rag-retrieval.md` | RAG 与检索底座 | `layer12`=L5RAG检索；加 HKUDS/LightRAG、Tencent/WeKnora |
| T11 | `T11-deep-research-vertical.md` | Deep Research 与垂直领域 agent | `layer12`=L11垂直领域 |
| T12 | `T12-eval-observability-security.md` | 评测、可观测与安全 | `layer12`=L7评测观测；`hlayer7`=L4评测Harness |
| T13 | `T13-agent-rl-training.md` | agent RL 训练 | `topic18`=agent-rl-training（verl-tool／uni-agent／AReaL／TTRL／AgentGym-RL／AWorld-RL）；加 microsoft/agent-lightning、ZJU-REAL/* |
| T14 | `T14-runtime-sandbox-workflow.md` | 运行时、沙箱与工作流平台 | `layer12`=L12运行时基建 与 L9工作流平台；加 openclaw/openclaw |
| T15 | `T15-local-practice-fleet.md` | 本机实战：自建 agent 与舰队运维 | 仓表不适用；表改列 `UNITS.tsv` 里 `kind=selfbuilt` 的 7 个项目（第 2 列 kind） |

**分组**：工人 A 写 T01–T08（8 篇）；工人 B 写 T09–T15（7 篇）。

## 4. 来源白名单（按主题取 3–6 个；括号里是「先读哪个」）

**根（现算件，每篇都要用）**：`/usr-data/data2/aiplus/agent-survey/{REPOS.tsv, LAYERS.md, STATS.md, UNITS.tsv, W4AI-UNITS.tsv, Agent知识总汇手册.md}`。

**方法论知识包**（根 `/usr-data/data2/aiplus/agentic-books/`；大件先读对应 digest）：
- `AGENT-METHODOLOGY.md`（T01–T14 都要读对应 D 维那一小节；T01 读 D3/D10，T03 读 D3/D5，T04 读 D4，T05 读 D5，T06 读 D7，T07 读 D1/D2/D6，T08 读 D4，T09 读 D8，T10 读 D9，T11 读 D14，T12 读 D8/D11，T13 读 D2/D9，T14 读 D13）
- `_kb/digest/*.md`（41 份，每份 ≤6KB，是进源件的入口）；源件 `audits/{codex,deepseek-harness,pi-mono,qda}-AUDIT.md` 与 `audits/CROSS-COMPARE.md`（T01、T03、T12 重点）；`projects/p*.md`（P1 Claude Code harness 清单、P2 生态模式、P3 三框架对照、P4a/P4b ZJU、P5 合并卡、P6 本机坑、P7 QDA、P8/P9 MiniMind、P10a/P10b Liquid4All）；`books/*.md`（15 书卡，按主题取 1–2 本）；`FEEDBACK.md`、`FEEDBACK-PROMOTE.md`（T15）
- DeepSeek 全栈蒸馏：`/usr-data/data2/repos/deepseek-ai/distilled/METHODOLOGY.md`（T01、T07）

**work4ai 组索引与讲透入口**（根 `/data/usershare/ai/work4ai/`）：
- `讲透宇宙/05-侦/讲透Understand队列/CAPABILITY-INDEX.md`（T01、T08、T14）及该目录下各仓 `README.md`／`CAPABILITY.md`
- `讲透宇宙/05-侦/讲透{AAIF,browser-use,HKUDS,ai-trending}/README.md`、`讲透宇宙/05-侦/讲透prompt/`（T04、T09、T10、T08、T01）
- `讲透宇宙/02-透/讲透{DeepSeek-Harness,goose,A2A,WeKnora,modelcontextprotocol}/README.md` 与 `讲透DeepSeek-Harness/onboarding/*.md`
- 顶层组 `讲透{minimind-panorama,Liquid4All,mapping-networks,mem-bench,SWE-agent,agent-projects…}/README.md`（T05、T11、T13）
- 讲透系（根 `/data/usershare/ai/work4ai/讲透宇宙/01-学/`）：`讲透Agent/README.md` 及其下 `讲透Skills/README.md`、`讲透记忆/README.md`、`讲透RAG/README.md`、`讲透DeepResearch/README.md`、`AgentRL生态深读/README.md`、`多Agent协作全景综合-2026-08.md`、`自进化2.0-整体叠加.md`、`持续进化全景综合-2026-08.md`、`Agent工具设计-五类六原则-深读卡.md`、`Agent设计总纲-2026-08.md`、`讲透多Agent协作/README.md`；`讲透Agent/讲透Context/README.md`（四部曲之二，E1–E8 实验全跑通）与 `讲透Context/00-开场白：窗口即预算.md`（策展篇，该目录无 README）、`讲透Loop/README.md`、`讲透Prompt/README.md`；`讲透ClaudeCode-REA/README.md`
- `透视GitHub-Harness高星仓库全景.md`（T01、T14）

**生态综合**（根 `/usr-data/data2/repos/agent-repos/SYNTHESIS/`）：`REPORT.md`、`REPRESENTATIVE.md`、`BLINDSPOTS.md`（各篇按需）。

**本机实战线**（仅 T15）：`/usr-data/data2/aiplus/agent/README.md`、`/usr-data/data2/aiplus/agent/PROGRESS.md`、`/usr-data/data2/aiplus/harness/PROGRESS.md`、`/usr-data/data2/aiplus/impersonator/README.md`、`~/.claude/skills/harness-engineering/SKILL.md`、`~/.claude/skills/agent-methodology/SKILL.md`。

**不在白名单**：任何仓的源码目录、`drafts/`、`text/`、各线 `_` 开头的文件、联网。

## 5. 回执（最后一条消息里写）

1. 你写的每个文件：路径、`wc -c` 字节、`wc -l` 行数、锚数（`grep -o 'L[0-9]' | wc -l` 现数）、关键仓表行数。
2. 每篇 1 条你最有把握的结论＋它的锚（主会话抽验用）。
3. 哪些主题材料薄、你只写了「仅知识层，未读」的仓大约多少。
4. 任务书里说不通的地方（没有写「无」）。
