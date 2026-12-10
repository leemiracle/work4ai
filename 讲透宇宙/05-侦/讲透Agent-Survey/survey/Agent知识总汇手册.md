# Agent 知识总汇手册（人类易读版）

> **一句话**：本机从 2026-08 到 12-09 攒下的 agent 知识与仓库，散在五代资产、五处入口里；这份手册把它们收拢成一张图——**已经知道什么（十四条总律、D1–D14、46 条反模式）、仓库研究到哪一步（四档深度）、想学该怎么走（四段路径＋练习）、还缺什么**。
> **写给谁**：①要给自己的项目选型、搭 agent 的人；②想系统提升 agent 工程能力的人；③要接着做本机 agent 研究的人。
> **数据截止**：2026-12-09（各源件快照日期不一，见 §11）。所有计数取自同目录 `STATS.md`／`LAYERS.md` 的现算值；智能体入口是 skill `agent-atlas`，机读表是 `REPOS.tsv`／`UNITS.tsv`。
> **路径约定**：`work4ai/`＝`/data/usershare/ai/work4ai/`，`aiplus/`＝`/usr-data/data2/aiplus/`，`repos/`＝`/usr-data/data2/repos/`；`agentic-books/`＝`aiplus/agentic-books/`。

## 0 · 十分钟上手：你想做什么 → 去哪查

| 你的需求 | 已有的结论／入口 | 先读 |
|---|---|---|
| 判断「这件事该不该做成 agent」 | 先定档再立项：三层七特征定位器＋agent/workflow 分界判据 | 本文 §3 D1；`agentic-books/AGENT-METHODOLOGY.md` §2 D1 |
| 选框架（LangChain／crewAI／AutoGen／自研…） | 框架不是架构；原型期单 agent loop；选型先问三件事 | 本文 §3 D12；P3 三框架对照卡 `agentic-books/projects/p3-understand-framework-compare.md` |
| 搭或改造 coding agent／harness | 四份源码级审计（codex／deepseek-harness／pi-mono／qda）＋Claude Code 逆向 14 册＋harness 元规则 | `agentic-books/audits/CROSS-COMPARE.md`；`work4ai/讲透宇宙/01-学/讲透ClaudeCode-REA/`；skill `harness-engineering` |
| 按设计维度（D1–D14）横向比若干个仓 | 11 个对象已有逐维带锚对照；另 20 个框架／agent 只有仓一页，页内条目已按维度归类 | `SELECT-EVIDENCE.md`（选型证据索引） |
| 做记忆系统 | 记忆分层＋写入纪律；第六层 11 个记忆仓 | 本文 §3 D5；`work4ai/讲透宇宙/01-学/讲透Agent/讲透记忆/`；§6 第六层 |
| 工具层／MCP／A2A 协议 | 工具即契约＋延迟披露；MCP 生态全景；AAIF 组（7 仓，其中 5 仓图谱全链） | 本文 §3 D4；`…/讲透Agent/Agent框架案例/MCP协议生态全景/`；`work4ai/讲透宇宙/05-侦/讲透AAIF/` |
| 多智能体协作 | 能单就单；三种拓扑等预算一手实验 | 本文 §3 D7；`…/讲透Agent/多Agent协作全景综合-2026-08.md` |
| 评测与验收 | 断言哲学三档；judge 契约；13 仓能力卡 | 本文 §3 D11；`work4ai/讲透宇宙/05-侦/讲透Understand队列/CAPABILITY-INDEX.md` |
| 安全与权限 | prompt 之外强制；Lethal Trifecta 三查；四仓默认姿态盘点 | 本文 §3 D8、§5；`agentic-books/books/ai-security-engineering.md` |
| 查「某仓本机有没有、研究到哪一步」 | 四档深度机读表（深研／图谱／知识层／仅克隆） | `REPOS.tsv`、`LAYERS.md`；或直接问装了 skill `agent-atlas` 的 agent |
| 按主题深入（编码 agent／框架／上下文／工具协议／记忆／多智能体／自进化／技能／浏览器／RAG／Deep Research／评测安全／agent RL／运行时平台／本机实战） | 15 个主题分册，每篇：已知结论（带锚）／关键仓（现算）／按需求去哪读／未决 | `topics/README.md`，例：记忆 → `topics/T05-memory-state.md` |
| 深入看某一个具体的仓（openclaw／goose／browser-use／OpenHands／WeKnora／A2A…） | 47 篇仓一页，每页：为什么值得看／关键机制／已知问题与边界／去哪读 | `repo-pages/README.md`「按主题选页」 |
| 查某仓在知识图谱里有没有节点、代表概念是什么 | 核心 A/B 档 157 仓的对照：129 命中／28 未命中 | `KGLAB.tsv`；追问用 kglab MCP |
| 系统学 agent 工程（个人提升） | 四段路径＋每段练习 | 本文 §7 |
| 自进化／自改进 agent | 八层谱系＋RSI 四系统；闭环搜索范式 | `…/讲透Agent/自进化2.0-整体叠加.md`；`agentic-books/projects/p7-closed-loop-search-agent.md` |
| agent RL 训练 | GUI-Agent 训练流水线四冲程；八大开源 RL 项目 | `agentic-books/projects/p4b-zju-gui-agent-rl.md`；`…/讲透Agent/AgentRL生态深读/` |
| Deep Research 类产品 | Agent 循环×检索×综合成文 | `…/讲透Agent/讲透DeepResearch/`；§6 第十一层 |
| 本机跑 agent 舰队不踩坑 | 32 条编号条款＋shell 失败模式表 | `agentic-books/projects/p6-local-harness-lessons.md`；本文 §8 |
| 第三方 agent 说得对不对 | 两份核实账本（文心贴图评估、Claude 书籍详解评估） | `aiplus/research-direction/PR-wenxin-agent-eval.md`；`…/materials/claude-books-eval-20261124/` |

## 1 · 全景：这些知识是怎么攒起来的

五代资产，各有入口，此前互不打通：

| 代 | 时间 | 做了什么 | 入口 | 规模 |
|---|---|---|---|---|
| G1 讲透系 | 2026-08 | 「直觉→数学→代码→不足→应用」讲透 Agent 主线 00–05、设计总纲、工程 Checklist、四部曲（Prompt→Context→Loop→Harness→Graph）、五个实战案例、五篇全景综合、Claude Code 逆向 14 册 | `work4ai/讲透宇宙/01-学/讲透Agent/` 及同层各讲透目录 | 52 个知识单元；多数章节配本机跑通的实验 |
| G2 agent-kb | 2026-09～10 | anthropics／allenai／huggingface 三 org 知识库 | `work4ai/agent-kb/` | 782 仓（295 仓有 DeepWiki 知识层） |
| G3 生态普查 | 2026-10～11-13 | agent-repos 2549 仓综合报告（18 主题）；AgentEco／AAIF／browser-use／HKUDS 各组；201 仓×十二层；harness 80 仓×七层 | `repos/agent-repos/SYNTHESIS/`；`aiplus/agent/`；`aiplus/harness/` | 核心仓 1,203 个 + 相邻仓 826 个（`REPOS.tsv` 现算） |
| G4 图谱与能力卡 | 2026-11-20～12-07 | understand 图谱队列；每仓能力卡；跨仓复现模式 | `work4ai/讲透宇宙/05-侦/讲透Understand队列/CAPABILITY-INDEX.md` | 有图谱的仓 219 个；能力卡 13 仓 |
| G5 方法论 | 2026-11-25～12-07 | 15 本书逐章详解、14 张项目模式卡、4 份源码级审计、2 篇论文精读 → AGENT-METHODOLOGY v1.6 → 三个 skill → 回流账本 | `aiplus/agentic-books/`（导航 `agentic-books/_kb/`） | 41 个知识单元，源件约 2.9 MB |

**本包补的缺口**：跨代统一入口（这张表＋`UNITS.tsv`）、仓库统一机读表（`REPOS.tsv`，把 201／80／264／2549 四张清单按 slug 打通）、统一深度口径（§6）、智能体路由（skill `agent-atlas`）、15 个按主题纵向展开的分册（`topics/`）、47 篇仓一页（`repo-pages/`，覆盖有深资产但没有导航页的仓）、仓表与知识图谱的对照表（`KGLAB.tsv`）、以及把 G5 知识包首次镜像进 work4ai。

## 2 · 我们已经知道的：十四条总律

> 转述自 `agentic-books/AGENT-METHODOLOGY.md` §1（v1.6，L14–L41，每条在原文带书页锚与项目锚）。这里只留一句话，引用前回原文。

1. **model is the agent, everything else is harness**——模型是决策者，循环／工具／记忆／权限／预算都是 harness。
2. **概念边界就是成本边界**——多数业务需求落在 Chatbot／Near Agentic 前两层，不需要完整 agentic 系统。
3. **agent 表现不佳时，先查 harness**，再考虑改 prompt 或换模型；多数失败诚实检视后是配置失败。
4. **结构出自代码、判断出自模型**——确定性引擎给 LLM 的自主性画上界。
5. **自主性从不裸奔**——开放式任务一律「预算耗尽→显式降级/退出」，预算由 harness 强制，不指望模型收手。
6. **上下文是预算资源**——渐进披露与压缩是一等设计；标称窗口不等于可用窗口。
7. **注册表＋自描述元数据＝各层通用接口骨架**——工具／插件／平台／模型／agent／存储／技能七层反复发明，描述质量即该层可用性。
8. **错误回灌而非静默吞掉**——错误是给模型的观测，不是给日志的废弃物。
9. **安全默认值不对称＋fail-closed＋信任分级**——security through text fails under stress。
10. **每次执行留下可机器消费的证据结构**——审计／评测／回放／复现共用同一底座。
11. **框架不是架构**——state model、tool boundaries、data contracts、safety rules 四件套才是本体。
12. **完成判定外部化**——生成者不自评收尾，回执只是线索，验收方独立抽验。
13. **verify-first，负结果入账**——可机检的论断先过验证器；「查无」与「捏造」必须区分。
14. **不是所有 agent 应用都需要 loop**——静态技能包＋CLI 是合法形态；先问任务形态，再谈 agent。

另有七条**跨生态收敛轴**（53 仓／17 主题两册独立抽样各自出现，见 `agentic-books/_kb/digest/card-p5-cross-topic-synthesis.md`）：接口骨架、确定性上界、上下文预算、错误回灌、安全默认、结构-判断分工、产物自带轨迹——与上面第 4–10 条互相印证。

## 3 · 方法论速查：做选型问 D1–D14

> 「默认」是对 `AGENT-METHODOLOGY.md` §2 各维主表的压缩转述（L68–L296），**强度词与限定条件以原文为准**；「换档」取自各维「何时选备选」。要写进设计文档的论断，回原文取锚。

| 维度 | 默认选什么 | 何时换档 | 深读 |
|---|---|---|---|
| D1 定位与任务边界 | 先定档再立项：三层七特征定位器＋agent/workflow 分界判据；规模化归 agent、歧义与判断归人；低利害且产出可验证的才给全自治 | 路径可预先写定或阶段可枚举 → 降为静态技能包＋CLI／固定阶段管线／纯 workflow | 主文档 L68–L82 |
| D2 模型与推理层 | 请求级路由＋成本分档：决定做什么的角色用 high 档，照吩咐做的用 low 档，worker 钉死模型 | 仅当 slice 胜率（success@budget）或长程评估证明收益才升档 | L84–L99 |
| D3 Loop 与 Harness | harness 承载全部工程约束：韧性五件套（错误回灌＋截断防模拟＋不收敛显式异常＋预算熔断强制降级＋可重启状态外置）；预算不委托给模型 | 供应商能力、分支需求、审计需求之一触发 | L101–L116 |
| D4 工具层 | 自描述 schema＋handler 双层契约＋延迟披露＋错误以结构化字符串回给模型；工具集是收敛资产 | 按「工具数量×上下文预算×审计需求」选披露策略 | L118–L132 |
| D5 记忆层 | 记忆分层＋写入纪律；语义回忆走向量库、显式事实走 KV/关系表；Compress or Die＋记忆卫生 | 预算受限先压缩；跨会话才上外置存储；模型子 agent 合并记忆默认不选 | L134–L148 |
| D6 规划与分解 | 显式 plan 工件（每步五元组或 Markdown to-do，步骤间复盘更新），取代隐式思维链规划 | 成本/延迟敏感选计划-执行分离；探索型用深度优先单 agent；高风险不可逆域才升强制闸 | L150–L164 |
| D7 多智能体 | 能单就单：只有能力隔离／策略隔离／prompt 清晰度／trace 可读性的实质改善才值得拆；委派有界 | 按「所有权是否转移」定 handoffs／agents-as-tools／supervisor | L166–L181 |
| D8 安全与信任 | 约束落在 prompt 之外；default-deny→渐进放权→持续审计；Lethal Trifecta 三查；凭据 LLM 零知识 | 按「输入可信度×数据敏感度×是否有人监屏」定档，默认取最强 | L183–L198 |
| D9 数据与知识底座 | 混合检索（semantic 0.7＋keyword 0.3）；检索层做权限穿透；数据按信任边界分类；轨迹契约＋幂等 upsert | 知识面小先预载；底座完全外置时可无 RAG 栈；RAG vs 微调本维不裁决 | L200–L214 |
| D10 开发流程 | Factory model：主产物是「产出代码的系统」；AGENTS.md 是一等工件；AI 生成代码必须人评 | 任务陌生度高用 conductor 模式；派发优先给结果与验收标准 | L216–L230 |
| D11 评测 | 外置确定性验证 ≈ 代码化断言 > 内置 LLM 判定；judge 契约；验证按风险分层；AL0–AL3；验收方自身也要验；量值不手算 | 无世界状态可断言时才降到 LLM 判定并明示风险 | L232–L246 |
| D12 框架选择 | 原型期单 agent loop（裸 SDK／自研 harness）；先问三件事（确定性 workflow 还是自主对话／几个 agent／工具多复杂），品牌放最后 | 流程稳定要 replay 选显式图；云绑定按云站队；嵌入产品只取内核 | L248–L263 |
| D13 部署与运维 | 钉版本 never latest；lineage 五项；幂等键＋Saga 补偿；多供应商韧性五层；可观测 day zero | 延迟预算／数据驻留／成本曲线之一触发即离开纯云 API | L265–L280 |
| D14 落地形态 | 采用走 checklist：五维 readiness＋四阶段 pilot 当立项评审表 | 按「用户数×治理需求×延迟预算」定形态；研究者工作站是合法极小形态 | L282–L296 |

## 4 · 真正的选型变量：六条分化谱系与场景落点

生态里反复发明的是 §2 的收敛轴，**真正把项目区分开的是六条谱系**（主文档 §3①，L304–L311；来源 P5 合并卡）：

| 谱系 | 两端 | 怎么选 |
|---|---|---|
| 自主性 | 自主工具循环 ↔ 纯确定性；中间档 supervisor 受控派发／固定阶段管线 | 任务开放、判定可外置、预算充足选 A；阶段可枚举、出错代价高选 B |
| 安全姿态 | IDE 派信任人监屏 ↔ 研究派信任隔离（另有 CLI 派／平台派／引擎派） | 开发者在环可随时接管选 A；不可信输入、无人值守选 B |
| 动作表达力 | 代码即动作 ↔ 结构化调用 | 表达力与组合空间优先选 A；动作面要可枚举审计选 B |
| 编排表达力-成本 | 最小原语 ↔ 通用图引擎 | 心智负担与迁移税敏感选 A；复杂依赖图选 B |
| 断言哲学 | 外置确定性验证 ↔ 内置 LLM 判定 | 世界状态可机器判定选 A；只有主观质量可判才接受 B |
| 工具粒度 | 函数级 ↔ 进程级 CLI 即工具（第四种：文档级技能） | schema 可全量预载选 A；工具面要整体审计选 B |

场景落点（主文档 §3② 十七行里挑最常用的，L315–L331）：

| 场景 | 推荐形态 | 谁在这里翻车 |
|---|---|---|
| 可信开发者本地仓内编码迭代 | CLI/IDE 派 coding agent（一内核多前端） | 拿 coding agent 做企业 RAG 问答 |
| 不可信输入×私有数据×无人值守 | 研究派隔离：judge 隔离＋宿主不跟随 agent 路径 | 默认配置 Trifecta 三腿全开的 harness |
| 路径可预定义的业务流程 | workflow 五模式（chaining／routing／parallelization／orchestration／reflection） | 把 ReAct 循环包装成 deliberative agent |
| 原型／MVP | 单 agent loop 裸 SDK | demo copy-paste 进生产（四件套缺位） |
| 强机密／合规环境 | 钉版本＋审计留痕＋自托管；遥测默认关 | 指标默认外发厂商、凭据明文落盘 |
| 中文／JSON 密集长上下文 | 校准 token 估算口径＋更早压缩 | chars/4 低估导致压缩触发过晚 |
| 复盘「agent 为什么这样做」 | 「模型可见⟺已记录」的日志派生请求 | 靠有损摘要审计长任务 |
| 无头批处理需人工审批 | 先补审批应答通道，或降级 allow/deny 策略表 | 无应答通道、fail-closed 即拒 |

## 5 · 反模式：46 条里先记这 24 条

> 全量 46 条见 `AGENT-METHODOLOGY.md` §4（L337–L405，每条带锚与规避法）或 skill `agent-methodology`。这里按四类各挑高频致命的。

**设计类**：用 prompt 当安全边界 · demo 代码 copy-paste 进生产 · 把模型当系统（新模型＝更强 agent）· 无实质收益拆多 agent · 出身／主题分类当结论用 · 章节骨架≠实现质量（DeepWiki 可能把愿景写成现实）· 记忆系统选型按文档密度。

**实现类**：MCP 全量预载工具定义（5 个 server 可占 50,000 tokens）· 迭代中途动态增删工具表 · 环境变量默认全量继承进模型子进程 · 凭据明文落盘且无读屏蔽 · 无处理器即放行（fail-open）· 循环零预算＋always 重试无上限 · token 估算 chars/4 对 CJK／JSON 低估 · 幻觉写进长期记忆 · 强制机制默认关闭（安全开关倒置）· 网络不在沙箱词表内 · bash 工具无默认超时。

**流程类**：PR 描述写于实现之前 · 逐次 HITL 审批不分级（第 10–15 次后 consent fatigue）· 完成判定未外部化（worker 自报即完成）· 文档落后源码成系统性漂移。

**评价类**：LLM 审 LLM（同模型自查互评）· 引用已腐烂基准分数当门禁 · 逐次关键词探测当守卫（守卫只有让回归失败才算守卫）。

**四仓默认姿态盘点**（§2 D8 的反面锚，L198）：codex 环境变量默认全量继承；dsh 网络不在沙箱词表＋全盘只读＋tool-web 默认开；pi-mono 无扩展注册时直接放行；qda 默认隔离级别 none——**四个头部项目默认都不是最安全档**，拿来即用前先审配置。

## 6 · 仓库版图：研究到哪一步了

深度口径（四档，详见 `REPOS.tsv` 的 `depth` 列）：

| 档 | 含义 | 怎么认 |
|---|---|---|
| **A 深研** | 有源码级审计卡／模式卡／论文精读，或能力卡（CAPABILITY.md） | `deep_units` 列非空，或 `extras` 含 capability |
| **B 图谱** | 有 understand 图谱（多带 onboarding＋explain） | `graph` 列为 DONE／YES／graph |
| **C 知识层** | 有 DeepWiki 全量知识层或 repo-docs 兜底，在盘可读 | `dw`=TRUE_100 或 `dw_pages`>0 |
| **D 仅克隆** | 只有克隆、软链或一行清单 | 其余 |

**总账**（`STATS.md` 现算，2026-12-10）：机读仓表共 2,029 仓——核心 1,203（A 52／B 106／C 928／D 117）＋相邻 826（B 101／C 365／D 360）。按 star 看：star≥1 万的 422 仓里深研 16、图谱 122、仅知识层 284、仅克隆 0。

**十二层**（层名沿用 `aiplus/agent/README.md`；每层完整仓表见 `LAYERS.md`）：

| 层 | 仓数 | A | B | C | D | 代表仓（按 star） | 相关深研资产 |
|---|---|---|---|---|---|---|---|
| L1 框架 | 32 | 2 | 6 | 24 | 0 | langchain · autogen · crewAI · llama_index · langgraph · agno · dspy · agentscope · smolagents | P3 对照卡（agentscope／camel／MetaGPT 图谱全链） |
| L2 编码 Agent | 18 | 3 | 4 | 11 | 0 | opencode · claude-code · codex · gemini-cli · OpenHands · cline · goose · aider | 四审计（codex／dsh／pi-mono／qda）· Claude Code 逆向 14 册 · 能力卡（claude-code／opencode×2） |
| L3 Computer Use | 17 | 0 | 6 | 11 | 0 | browser-use · agent-browser · UI-TARS-desktop · playwright-mcp · cua · page-agent · Open-AutoGLM | browser-use 七仓图谱全链 · 实战案例 Open-AutoGLM |
| L4 MCP 与协议 | 18 | 0 | 2 | 16 | 0 | awesome-mcp-servers · context7 · chrome-devtools-mcp · github-mcp-server · composio · fastmcp · A2A | AAIF 全链（A2A／MCP／agents.md／agentgateway／agent-router）· MCP 协议生态全景 |
| L5 RAG 与检索 | 17 | 1 | 2 | 14 | 0 | firecrawl · markitdown · Scrapling · ragflow · crawl4ai · LightRAG · WeKnora · graphrag | HKUDS 线（RAG-Anything 图谱）· WeKnora 图谱 · 讲透 RAG |
| L6 记忆与状态 | 11 | 0 | 0 | 11 | 0 | claude-mem · mem0 · mempalace · TencentDB-Agent-Memory · beads · letta · MemOS | 讲透记忆 · Agent 记忆系统案例 · memory-fleet 三仓知识层 |
| L7 评测观测与安全 | 11 | 0 | 1 | 10 | 0 | strix · litellm · langfuse · promptfoo · SkillSpector · opik · deepeval · ragas | verifier-engineering 模式库 · 讲透 Loop 验证阶梯 |
| L8 多智能体 | 10 | 1 | 0 | 9 | 0 | MetaGPT · wshobson/agents · ChatDev · rowboat · hive | 多 Agent 全景综合（13 节点一手实验）· P3 卡 |
| L9 工作流平台 | 18 | 0 | 0 | 18 | 0 | n8n · dify · open-webui · langflow · lobehub · LibreChat | AutoGPT／openwork 图谱＋能力卡 |
| L10 技能与学习资源 | 19 | 0 | 7 | 12 | 0 | anthropics/skills · awesome-llm-apps · addyosmani/agent-skills · hello-agents · agents-course | 讲透 Skills（E1–E3）· 能力卡（ECC／everything-claude-code／prompts.chat） |
| L11 垂直领域 | 18 | 0 | 4 | 14 | 0 | TradingAgents · deer-flow · DeepTutor · Vibe-Trading · gpt-researcher · RD-Agent | 讲透 DeepResearch · 性能优化 Agent 与 Prover 数学 Agent 两个实战案例 |
| L12 运行时基建 | 13 | 0 | 0 | 13 | 0 | openinterpreter · OpenCLI · screenpipe · coder · dagger · E2B · CubeSandbox | 能力卡（openclaw／hermes-agent／firecrawl）· harness 线 80 仓 |

另有两张专项清单：**harness 线 80 仓×七层**（`aiplus/harness/`；AgentHarness×24／DSH 生态×15／方法论×12／评测 Harness×10／专用 Harness×12／CI-CD×4／归档注意×3）与 **agent-repos 18 主题版图**（`repos/agent-repos/SYNTHESIS/REPORT.md`；其中真正的 agent 框架／应用约 300 仓，其余是 LLM 系统栈与学习材料）。

## 7 · 个人能力提升：四段路径

> 顺序照 `agentic-books/_kb/` 的「该怎么学 agent 工程」路线，接上 G1 讲透系与本机实战。每段末尾给一个**输出倒逼输入**的练习——做完练习再进下一段。

**第 0 段 · 入门（通识与采用）**
读：`…/讲透Agent/00-为什么需要Agent.md` → `01-经典Agent范式对比.md` → `02-工具调用工程.md`；书卡 `agentic-books/books/agentic-ai-for-dummies.md`、`agentic-books/books/roadmap-agentic-ai-engineer-2026.md`。
练习：把 `…/讲透Agent/实战案例-RL领域Agent/`（892 行纯标准库）跑起来，画出它的四层记忆与三个进化环。

**第 1 段 · 上手 harness（本机可跑）**
读：`…/讲透Agent/实践阶梯/`（L1→L5 端侧事实记忆 Agent）→ 四部曲 `讲透Prompt`／`讲透Context`／`讲透Loop`／`讲透Harness`（每章实验自己跑一遍）→ 书卡 `agentic-coding-claude-code.md` → skill `harness-engineering`（元规则 MR-0～MR-8）→ `Agent工程实战Checklist-2026-08.md`。
练习：①复现「讲透 Harness」E1（naive vs 最小 harness 的幻觉式完成对照）；②给自己每天用的 coding agent 写一个 skill 并测触发率（「讲透 Skills」E1 的做法）。

**第 2 段 · 架构（怎么设计一个 agent 系统）**
读：`AGENT-METHODOLOGY.md` §1–§4 → 书卡 `building-agentic-ai-systems.md`、`mastering-langchain-langgraph.md`、`agentic-mesh.md` → 四份审计 `agentic-books/audits/`＋横向对比 → `work4ai/讲透宇宙/01-学/讲透ClaudeCode-REA/`（Claude Code 内部）→ `…/讲透Agent/Agent设计总纲-2026-08.md`。
练习：用 skill `agent-project-audit` 的五件套，审计一个你没读过的 agent 仓（先例：四单审计）。

**第 3 段 · 前沿（按方向专精）**

| 方向 | 读什么 |
|---|---|
| 自进化／RSI | `…/讲透Agent/自进化2.0-整体叠加.md` → `持续进化全景综合-2026-08.md` → P7 闭环搜索卡（qda） |
| 多智能体 | `多Agent协作全景综合-2026-08.md` → D7 → P4a 四仓平台卡 |
| 评测与验证器 | D11 → `aiplus/research-direction/verifier-engineering/` → `CAPABILITY-INDEX.md` |
| agent RL | `…/讲透Agent/AgentRL生态深读/` → P4b GUI-Agent 训练线 → `aiplus/rl/PROGRESS.md` |
| 安全 | 书卡 `ai-security-engineering.md` → D8 → REA 第 06 册（权限沙箱） |
| 工具与协议 | `Agent工具设计-五类六原则-深读卡.md` → MCP 协议生态全景 → AAIF 组 |

练习：走一遍回流回路——把自己的一条教训记进 `agentic-books/FEEDBACK.md`，再去找它的二次实证（协议见 skill `agent-methodology` 的 `references/self-evolution.md`）。

**能力自评（能做到才算过）**：我能说清一个需求该不该做成 agent（D1）· 能给一个 agent 仓审出默认安全姿态的三处风险（D8）· 能为一个失败案例归因到 harness 五层之一（harness-engineering MR-0.3）· 能写出「断言世界状态」而不是「断言自报」的验收（D11）· 能判断一份 agent 调研材料的数字口径（全量还是批内）。

## 8 · 本机实战坑精选

> 出处：P6 卡（`agentic-books/projects/p6-local-harness-lessons.md`，A–J 十节 32 条）与各线台账。挑最容易再犯的 18 条。

**完成与验收**
1. 生成者不自评收尾：子代理回执只是线索，主会话独立抽验后才记账；回执数字要和盘上对账。
2. 判据全过不等于没缺陷：检查器的判据与任务书同源，只覆盖想得到的路径——验收工具类产物要另造用例。
3. 量值类预期不要手算：以口径脚本的输出为准；「产物已存在」的判据必须非空＋内容校验（空壳被 `[ -f ]` 骗过 17/17）。
4. 压缩提炼会悄悄改意思：「≈」写成「＞」、丢限定词、多出规范性词——字数检查与 diff 都抓不到，要逐格回源读整行。
5. 自写内容不豁免核实：自己写的任务书锚、「现版行为」描述，同样回原文对真跑。

**派发与任务书**
6. 写完一节立即落盘（1308／1302 击杀下多次救场）；模板落仓内不放 `/tmp`（`/tmp` 会被清空）。
7. 任务书里的路径先 `ls` 核实；引用数字先问「全量还是批内口径」；派发前跑「批号并集＝全集」断言。
8. 1302 ≠ 1308：1302 瞬时限流 sleep 45–60 秒重试；1308 五小时墙落 checkpoint 等恢复。严禁一律重试或一律放弃。
9. 被限流杀死的子代理：先查盘（死前常已落盘）→ 再复活（保留 transcript）；**用户亲手停掉的不复活，重派先问**。

**并发与多实例**
10. 跨实例互斥用「444 只读锁＋台账公告栏」，比 flock 可靠（flock 不跨会话可见）。
11. 共享目录下一切 `pkill -f` 必带路径限定，且模式串不能出现在自己命令行里（自匹配自杀出过多次）。
12. 全舰队子代理并发 ≤2（共享账户）；长跑工人 30 分钟要报进度。

**知识与口径**
13. 出身／主题标签只能排队不能当结论：盘点第一步按仓实际形态重判（跨册 ≥7 例标签噪声）。
14. DeepWiki 是二手文档：锚是页文件行号不是源码行号；章节骨架可能把愿景写成现实，结论回源码。
15. 文档宣称 vs 实现的差集是审计金矿：声明面 grep、消费面 grep、差集定性（死资产／幻觉模块／计数口径）。
16. 改名仓会留空壳：旧 slug 的产物目录可能只剩空目录，判「有产物」必须非空＋内容校验；改名仓的新家要重新进线（五个改名新家重进后全部收录）。

** harness 自身的成本**
17. auto 权限模式每次工具调用多一次分类器调用；判定器限流时写类与执行类调用被挡、Read 不受影响——核对类工作改走只读通道。
18. 硬化默认值之前先审默认值：四个头部 harness 的默认安全姿态都不是最强档（§5 末）。

## 9 · 知识怎么保持新鲜：自进化回路

这套知识不是静态文档，带一条回流回路（`AGENT-METHODOLOGY.md` §5，L409–L439）：

1. **记账**：任何 agent 线发现新教训或推翻旧条款，在 `agentic-books/FEEDBACK.md` 末尾追加一行（日期｜线/仓｜教训｜证据｜类型｜建议落点｜状态）。
2. **巡检**：`agentic-books/tools/feedback_patrol.py` 只出报告、不改账本；按（日期，线/仓）数独立实证。
3. **升格**：`待证`（一次实证）→ `已升格`（≥2 次独立实证，写进主文档对应节，版本 +1）→ `已退役`（被否定，保留证据）。
4. **蒸馏**：违反成本高的条款优先工具化（检查器、lint）。
5. **打包**：知识要给智能体用，走 `agentic-books/KB-PACKAGE-SPEC.md`（索引机算＋每单元一份 digest＋路由 skill，`aiplus/tools/kb_tool.py check` 验收）。

v1.2–v1.6 五个版本全部来自这条回路（台账时刻不得估写／自写内容不豁免核实／判据全过不等于没缺陷／判定器限流走只读／量值不手算／补丁写前断言／压缩会改意思——七条教训经二次实证升格）。

**本包的维护**：数据变了（新克隆、新 DeepWiki、新 understand 图谱）→ 重跑 `python3 aiplus/agent-survey/tools/build_landscape.py`（五件机算件自动刷新）→ 手册里引用的数字对着 `STATS.md` 改 → 按镜像 README 的同步命令刷 work4ai。新增知识单元：在 `aiplus/agent-survey/seed/units-seed.tsv` 加一行。主题分册改完跑 `python3 aiplus/agent-survey/tools/build_landscape.py --check-topics`（末行应为 `TOPICS CHECK result=PASS`）；仓一页改完跑 `--check-repo-pages`（引言块事实与仓表逐字比对，末行应为 `REPO-PAGES CHECK result=PASS`）；`KGLAB.tsv` 不随机算刷新，核心 A/B 档集合变了按 `tools/TASKBOOK-kglab.md` 重查。

## 10 · 盲区与下一步

**已知的盲区**（均有台账实证）：

- **深研覆盖极薄**：2,029 仓里深研档只有 52 个（2.6%），图谱档 207 个（10.2%）；64% 的仓只有 DeepWiki 知识层（1,293 个），24% 只有克隆或一行清单（477 个）。十二层里有四层（记忆／多智能体／工作流平台／运行时基建）一个图谱档都没有——记忆层的 11 个仓（mem0、letta、MemOS 等）全部停在知识层。
- **高星仓缺的是图谱，不是克隆**：star≥1 万的仓里「只有克隆」的已是 0 个（改名旧 slug 归并后）；但 422 个里仍有 289 个没有源码图谱（清单见 `STATS.md` 缺口②）——n8n、dify、open-webui、langflow 这些平台型大仓都在里面。
- **图谱队列欠账**：A 层 understand 队列 264 行里 DONE 119／DOING 7／TODO 138（2026-12-09 盘上值；队列状态会滞后——`REPOS.tsv` 以盘上图谱文件为准，有 98 行队列写 TODO／NO 而图谱实际已建成（其中 2 行仅有能力索引的记录））；agent 线 201 仓里无图谱 164 个，其中巨仓 63 个占码文件 88%。
- **知识图谱不含卡片研究**：核心 A/B 档 157 仓里 28 个在 kglab 只是空壳，全是只有审计卡／模式卡覆盖的 A 档研究仓（ZJU-REAL 一族、qda、pi、Liquid4All）——kglab 的覆盖跟着 DeepWiki／understand 走。
- **DeepWiki 不收录的群体**：research-artifact 类覆盖率仅 7%，收录决定权在对方后台（约 0.04%/天缓慢转化，短窗重探无收益）；understand 图谱是他们唯一的知识源。
- **标签噪声**：18 主题是关键词规则分类，单仓标签要看 README 原文。
- **知识的时效**：G1 讲透系是 2026-08 快照、三镜全景是 2026-08-15 快照、SYNTHESIS 是 2026-11-09 快照——引用前看日期。

**下一步（三档，做完一档报一次）**：

| 档 | 做什么 | 需要你定的事 |
|---|---|---|
| 精简 | 约 15 个主题分册（每主题：已知结论／关键仓／去哪读／未决）→ 入 `_kb` 索引 → skill 盲测 | 是否现在排 |
| 全量 | Top 50–100 仓逐仓 digest；D1–D14 速查扩到 20+ 框架；与 kglab 知识图谱联动 | 需点名 |
| 修盲区 | 高星 D 档仓优先补知识层；agent 线无图谱仓按档位推进 understand | understand 档位仍待裁决 |

## 11 · 口径与局限

- **只汇总、不新增研究**：本手册转述各源件结论，没有重跑任何基准；数字凡标「转述」的，引用前回源件核对。
- **深度档是机器判定的**：A＝被审计卡／模式卡／论文精读覆盖或有能力卡；B＝图谱状态为 DONE／YES／graph 或本地存在 `knowledge-graph.json`；C＝DeepWiki TRUE_100 或扫描到知识层页；D＝其余。D 档里可能混有「其实被别的线读过」的仓——本机的 agent 仓散在多条线，**清单不保证穷尽**。
- **star 不同源**：201 仓与 harness 80 仓为 2026-11-13 实查，agent-repos 为 2026-10-30～11-09 快照，a-tier 队列取其自带值；`stars_src` 列记来源。
- **主题分类是关键词规则**，对交叉领域仓有约 ±10% 噪声。
- **两个「讲透Agent」**：`01-学/讲透Agent/` 是教程与实战（本手册所称 G1），`05-侦/讲透Agent/` 是 179 个仓的 DeepWiki 知识层——查的时候别走错。
- **work4ai 是公开镜像**：镜像件已脱敏（绝对路径、内网地址）；skills 目录只在本机，镜像里只列名字。
