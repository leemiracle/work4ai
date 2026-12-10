# T06 · 多智能体协作（agent 知识分册）

> **一句话定位**：什么时候值得把一个任务拆给多个 agent——三轴决策（上下文共享×拓扑×跨组织协议）×四层评估×六失败模式防御；本机有全景综合（13 节点等预算实测）＋P3 三框架编排对照＋四 harness 的多 agent 姿态审计；`REPOS.tsv` 现筛 L8多智能体 10 仓加 crewAI／autogen／agno 共 13 仓。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **通信是三个独立决策不是一个**：transport（怎么传）× protocol（说什么语言：A2A/MCP/ACP/ANP）× topology（谁连谁）；拓扑选错，换协议救不回来（`讲透宇宙/01-学/讲透Agent/多Agent协作全景综合-2026-08.md §0 L26`）。
- **MCP 与 A2A 是互补层不是竞争**：MCP=agent↔工具（垂直集成），A2A=agent↔agent（水平协作：Agent Cards＋六态 Task 生命周期＋SSE 流）；压扁两层要么撑死要么稀释（`多Agent协作全景综合-2026-08.md §0 L28`）。
- **何时多 Agent 真优于单 Agent——信息增量判据**：协作必须引入生成时不可获得的新信息（执行反馈／工具验证=是；同模型自我审查／同文本辩论=否）；等思考预算下单 Agent 常持平更好（`多Agent协作全景综合-2026-08.md §0 L29`）；方法论层的同款结论：「能单就单」（`AGENT-METHODOLOGY.md §2 D7 L170`）。
- **79% 失败源于规范与协调，不是模型能力**：MAST（κ=0.88，1600+ 轨迹）失败三族十四模式——系统设计缺陷／agent 间失配（言行失配 13.2%、任务脱轨 7.4%）／验证缺失（错误验证 9.1%）（`多Agent协作全景综合-2026-08.md §0 L30`）。
- **等预算实测的反直觉主结果**：独立采样（无通信）12/12 全胜，辩论 9/12 最差；辩论修订轮增益=0 且 33% 输出是「抄袭」（认知投降 17%＋权威收敛 17%），修订轮甚至降低多样性（3/3→2/3）还更错（`多Agent协作全景综合-2026-08.md §0 L34`）。
- **层级的价值是预算自适应不是能力上限**：manager 拓扑 316 toks/solved vs indep 1364 vs debate 4239——三拓扑效率差 13 倍，manager 自适应早停是优势来源（`多Agent协作全景综合-2026-08.md §2.2 L86`）。
- **表面正确率会掩盖协作崩坏**：illusory coordination——自适应 MAS 表面精度高，内部 Role-Alignment 崩坏，Acc 与 R 相关系数≈0；60% 失败来自角色不 adhering＋误通信（`多Agent协作全景综合-2026-08.md §2.3 L90`）。
- **共享内存的传播半径最大**：blackboard 中一个坏写入同时落在每个 agent 上（不像链式衰减）；MetaGPT pub/sub 比全广播省一半 token，代价是多一个 broker（`多Agent协作全景综合-2026-08.md §1.1 L43-48`）。
- **O(N²) 通信链路是 Brooks 定律的 AI 版**：每个链路都是幻觉／误解／死锁的潜在入口——3 个笨 Agent 的协作常不如 1 个聪明 Agent＋好 prompt（`讲透多Agent协作/README.md L31-33`）。
- **三框架编排三范式（源码级）**：agentscope pipeline 是句法糖非执行引擎；camel 协议对象持拓扑、唯一把失败恢复当一等公民；MetaGPT 拓扑=cause_by 消息路由表、无主消息只 warning 静默丢（`_kb/digest/card-p3-understand-framework-compare.md L20`，digest）。
- **verifier 不是银弹**：显式 verifier 的系统（MetaGPT/ChatDev）总失败更少，但 ChatDev 国际象棋「通过全部检查但接受非法走法」（`多Agent协作全景综合-2026-08.md §2.3 L92`）。
- **dsh 的多 agent 姿态＝确定性外壳**：spawn 是 own session, own system prompt, zero parent context；子会话审批策略钉成 never（仅委派时刻成立、不是全程不变量，子会话其后的切换事件仍优先）；编排靠入口全部工具化，没有 agent 间自由对话（`audits/deepseek-harness-AUDIT.md L164-166`）。
- **决策速查已成一棵树**：验证器可靠且便宜（数学/代码）→独立并行＋验证器仲裁（协作结构是负资产）；预算敏感简单题多→层级 manager＋replan cap；需交叉验证→辩论仅在异构参与者时有意义；跨组织→A2A＋SERIALIZABLE 状态层＋hop 上限（`多Agent协作全景综合-2026-08.md §6 L185-192`）。

## 2 · 关键仓（13 个，数据取自 REPOS.tsv）

| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
| FoundationAgents/MetaGPT | 71267 | A | SOP 结构化流水线＋预算纪律（max_budget 默认 10 美元熔断）；安全与工程质量三仓最差（`_kb/digest/card-p3-understand-framework-compare.md L24、L26`，digest） | card-p3-understand-framework-compare |
| microsoft/autogen | 61800 | C | 微软多 agent 对话框架；图谱列未成（`STATS.md L132`） | 仅 DeepWiki：讲透AgentEco/microsoft_autogen |
| crewAIInc/crewAI | 60832 | C | 双编排引擎：Crews 自主协作＋Flows 事件驱动（`SYNTHESIS/REPRESENTATIVE.md L67`） | 讲透agent-projects/crewAI |
| agno-agi/agno | 43180 | C | Learning Machine→AgentOS Runtime→Company OS 三级递进（个人→运行时→组织 OS）（`SYNTHESIS/REPRESENTATIVE.md L73`） | 讲透agent-projects/agno |
| wshobson/agents | 42461 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/wshobson_agents |
| OpenBMB/ChatDev | 34740 | C | 软件公司多角色模拟；verifier 反例样本（国际象棋非法走法通过全部检查，`多Agent协作全景综合-2026-08.md L92`） | 仅 DeepWiki：讲透Agent/OpenBMB_ChatDev |
| jnMetaCode/agency-agents-zh | 22048 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/jnMetaCode_agency-agents-zh |
| rowboatlabs/rowboat | 18194 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/rowboatlabs_rowboat |
| cft0808/edict | 17062 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/cft0808_edict |
| aden-hive/hive | 11160 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Harness/aden-hive_hive |
| OpenBMB/ToolBench | 5769 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/OpenBMB_ToolBench |
| OpenBMB/AgentVerse | 5164 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/OpenBMB_AgentVerse |
| THUDM/AgentTuning | 1508 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/THUDM_AgentTuning |

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 入门：什么时候值得多 Agent | `讲透多Agent协作/README.md L27-46` | Brooks AI 版 O(N²) 诅咒＋单 Agent 三极限 vs 多 Agent 四收益 |
| 入门：三轴决策框架 | `多Agent协作全景综合-2026-08.md §1 L39-71` | 上下文共享×拓扑六模式×A2A 协议栈，各带失败指纹 |
| 选型：一棵决策树带走 | `多Agent协作全景综合-2026-08.md §6 L185-192` | 验证器／预算／交叉验证／跨组织四分支速查 |
| 选型：编排框架三范式 | `_kb/digest/card-p3-understand-framework-compare.md L20` | pipeline 句法糖 vs 协议对象拓扑 vs 路由表的源码级差异 |
| 动手：评估别只看正确率 | `多Agent协作全景综合-2026-08.md §2 L75-93` | 四层评估＋等预算设计（固定外生信息只变架构） |
| 动手：失败防御六模式 | 同上 `§3 L96-112` | 并发冲突／错误级联／同质趋同／互相扯皮／循环失控／认知投降，全配解法 |
| 深挖：等预算实测细节 | 同上 `§5 L142-184` | 13 节点三拓扑 470 事件轨迹＋三条实践结论＋文献对位 |
| 深挖：Agent 社会与经济 | 同上 `§4 L113-141` | Agentopia／Moltbook／Vending-Bench／Pinchwork／RentAHuman 四旗舰 |
| 方法论对位：D7 | `AGENT-METHODOLOGY.md §2 D7 L166-181` | 「能单就单」主表＋pi-mono 1258 行反面锚 |

## 4 · 未决与盲区

- 13 仓里 12 仓仅 C 知识层（`STATS.md L39`：L8多智能体 A1／C9，加 crewAI／autogen／agno 均 C）——只有 MetaGPT 过了源码级深研。
- 等预算实验域窄：13 节点 C500 × Prover-V2-7B × lean 4.21（数学定理证明单域），外推到通用任务未验证（`多Agent协作全景综合-2026-08.md L20`）。
- 「辩论增益=0」结论限定同模型场景——决策速查明示辩论在异构参与者（不同模型/工具/信息）时仍有意义（`多Agent协作全景综合-2026-08.md L59、L191`）。
- 讲透多Agent协作单元 status=in_progress（`讲透多Agent协作/README.md L13、L21`），五幕未完，引用先 `ls` 核对落盘情况。
- MAST「79% 非模型因」等文献结论为 2026-08-27 websearch 一手核实后转述，本机未复现（`多Agent协作全景综合-2026-08.md §7 L197-207`）。
- autogen 图谱列未成（`STATS.md L132`），微软系多 agent 线缺一手图谱。

## 5 · 口径

- 本页数字来源：`REPOS.tsv`（第 6 列 layer12=L8多智能体 10 仓，＋任务书指定 crewAIInc/crewAI／microsoft/autogen／agno-agi/agno（三仓属 L1框架）；共 13 行按第 4 列 ★ 降序）、`STATS.md L39`、`LAYERS.md L164-175`。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（标「digest」的是二手导航，回源件再引用）。锚根路径：`AGENT-METHODOLOGY.md`、`_kb/digest/` 以 `/usr-data/data2/aiplus/agentic-books/` 为根；`SYNTHESIS/` 以 `/usr-data/data2/repos/agent-repos/` 为根；`STATS.md`／`LAYERS.md` 以 `/usr-data/data2/aiplus/agent-survey/` 为根；`audits/` 以 `/usr-data/data2/aiplus/agentic-books/` 为根；`多Agent协作全景综合-2026-08.md`／`讲透多Agent协作/`／`讲透宇宙/01-学/讲透Agent/` 下其余相对路径以 `/data/usershare/ai/work4ai/讲透宇宙/01-学/讲透Agent/` 为根；再其余相对路径以 `/data/usershare/ai/work4ai/` 为根。
- 转述声明：结论转述自上述源件，未重跑任何基准；仓表 ★ 与深度照抄 `REPOS.tsv` 第 4/21 列。
