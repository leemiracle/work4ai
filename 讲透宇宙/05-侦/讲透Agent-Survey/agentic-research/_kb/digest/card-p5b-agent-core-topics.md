---
unit: card-p5b-agent-core-topics
title: P5b agent 本体类 8 主题（乙册）
type: card
source: projects/p5b-agent-core-topics-card.md
level: 工程
topics: [agent 生态抽样, agent 框架, coding agent 安全, 图 RAG 检索, 研究 agent 预算, 技能工程, 断言哲学, LLM-as-judge, 标签噪声, DeepWiki 二手文档]
related: [card-p5a-substrate-topics, card-p5-cross-topic-synthesis, doc-agent-methodology]
---
# agent 本体与形态侧 8 主题 26 仓抽样精读卡（需求视角）
§2-§9 每主题五小节（概况／逐仓要点／共性／分化／D 输入），尾部跨主题对照表＋D1-D14 输入清单。给选框架、写 coding/研究/computer-use agent、做技能资产的 agent 当机制字典。

## 根本价值
解决「agent 本体 26 仓逐个读太贵」：每仓只读 2-3 页 DeepWiki 精页，压成逐仓要点＋按成立仓数计数的共性；论据全为 DeepWiki 二手文档、锚指页文件行号非源码行号（L3）；673 锚经主会话验收 0 错行 0 捏造 0 缺页（L439）。

## 关键结论
- §2 框架：「agent 间转移＝一个工具调用」adk/msaf/openai 三框架独立收敛、crewAI 走 manager 指派是唯一例外（L56）；确定性引擎给自主性上界 3/4、全生命周期回调拦截 4/4（L57-58）；编排原语整代废弃（adk Sequential/Parallel/LoopAgent 已 deprecated），押注单一框架 API 有迁移税（L46、L358）。
- §3 coding-agent 安全模型四条路：IDE 派信任人监屏／CLI 派信任版本控制／研究派信任隔离／平台派信任策略层（L105）；cline 审批默认不对称——文件编辑默认放行、命令执行默认拦截（L88）。
- §3 代表机制：aider 用引用图＋个性化 PageRank 的 RepoMap 选仓库上下文、/undo 前五重前置检查才回滚（L90）；SWE-agent 把重试-评审做成外层 agent、同题轮换多套 agent_configs（L92）。
- §4 apps-chat：领域流程固化为显式角色/节点、不让 LLM 临场发明流程 3/3（L136）；executive 反思改 prompt 无回滚、一次坏更新影响全局（L144、L360）；TradingAgents 教训延迟结算、窗口不满不记（L128）。
- §5 rag-memory：三仓一致把「该用哪种检索」暴露为显式配置而非自动判定（L179）；openagent 默认检索取回全部向量再算 cosine、未见 ANN 索引（L172）；MiniRAG 把语义负担从模型搬进图拓扑（L174）。
- §6 research-agent：显式预算与终止 4/4——预算耗尽强制降级而非指望模型收手（L217）；评审交给 LLM-as-judge 且独立于生成 4/4（L219）；同标签自主度差一个数量级（L225）。
- §7 prompt-skills：SKILL.md＝frontmatter＋受控正文＋渐进披露 3/3（L258）；star-形态倒挂——单技能仓 62k★ 远超组件库 114★，社区定价「即装即用能力」而非方法论（L246）；技能生态普遍缺行为级回归（L267）。
- §8 browser-computer-use：断言哲学三档——外置确定性终态验证／内置 LLM 视觉判定／生成确定性断言，可靠性外置≈代码化＞视觉判定（L303、L426）；安全确认默认 fail-closed——默认回调 False 则全部检查失败（L288）。
- §9 research-artifact：autodiscovery 用确定性状态机＋显式失败预算编排、优于 LLM 自选发言人（L325、L345）；action_piece 复现三件套＝逐字脚本＋参数分级＋seed 影响清单（L327、L348）；两仓机制层不可比、系出身分类（L338）。
- 标签噪声 3 例（不符 2＋落差 1）：asta-theorizer 固定五阶段批处理零自主决策非 agent（L203、L394）；LambdaTest 是测试技能包非 computer-use 运行时（L284、L394）；marketingskills 静态技能包混入 apps-chat（L394）。§11 D1-D14 十四维乙册均有输入（L369）。

## 去哪查
- L1-4 文首：乙册口径与证据声明
- L5-37 §1 抽样与阅读覆盖表：26 仓所读页与行数
- L38-78 §2 agent-framework：adk／msaf／openai-agents／crewAI
- L80-118 §3 coding-agent：cline／aider／SWE-agent／openwork
- L120-160 §4 apps-chat：TradingAgents／marketingskills／executive
- L162-197 §5 rag-memory：graphrag／openagent／MiniRAG
- L199-240 §6 research-agent：DeepResearch／AI-Scientist／open_deep_research／asta-theorizer
- L242-278 §7 prompt-skills：humanizer／AI-Research-SKILLs／PromptKit
- L280-315 §8 browser-computer-use：cua-sample-app／testing-agent-demo／LambdaTest
- L317-352 §9 research-artifact：autodiscovery-neurips／action_piece
- L354-365 §10 乙册跨主题对照表：8 行主题×D 维×警惕点
- L367-384 §11 给 AGENT-METHODOLOGY 的输入清单：D1-D14 逐条带来源锚
- L386-396 §12 未核实与局限
- L398-433 回执：字数／覆盖／最有价值 3／最站不住 2
- L435-446 验收记录：锚扫／引语／对账／更正

## 何时来查
- 问「agent 框架选型／coding agent 安全模型」→ L38-118
- 问「研究 agent 预算终止与评审」→ L199-240
- 问「技能资产工程化」→ L242-278
- 问「某 D 维度的本体侧证据」→ L367-384，再按主题号回节

## 局限与勘误
- §12 自陈（L386-396）：大量机制章未读——adk 7.8 Tool Confirmation 缺读影响 D8 判断（L390）；DeepWiki 页缺陷——SWE-agent 3.3 正文重复两遍、两处文件名与页标题不符、cua 6.3 的 Python/TS 双实现关系未交代（L392）；小样本（每仓 2-3 页）＋star/快照日不齐（L396）。
- 回执最站不住 2 处（L429-431）：去锚口径超标约一倍（未注水）；§8/§9 含标签噪声样本、共性多处依赖单页，外推力最弱。
- 验收记录（L435-446）：673 锚 OK 666＋2 特例、引语 135 条含 2 真偏差已更正（L439-440）；篇幅超带预报后按现状收、就地更正 3 处（L442、L444）；结论＝通过、带篇幅注明（L446）。
