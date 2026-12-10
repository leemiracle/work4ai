# p5b 主题模式卡（乙册）：agent 本体与形态类 8 主题

本卡是 agent-repos 全仓群主题抽样的**乙册**：对「agent 本体与形态类」8 主题（agent-framework / coding-agent / apps-chat / rag-memory / research-agent / prompt-skills / browser-computer-use / research-artifact）各抽 2-4 仓、共 26 仓，只读本机 DeepWiki 单元——每仓 INDEX 全读 + 2-3 页（结构页数 ≤21 的仓读 2 页），回答三件事：该类项目反复出现哪些 agent 设计机制、样本之间在哪里分叉、哪些该进 D1-D14 方法论。甲册（mcp-tools 等另 9 主题 27 仓）另派一人，本册不写跨全主题总结。证据性质：全部论据来自 DeepWiki 基于仓库生成的二手文档（写法一律"据 DeepWiki X.Y 页"），不是源码实证；star 取 TSV 2026-11-09 快照（A/B/C 分层只反映社区热度，不代表工程质量）；抓取日期是 DeepWiki 快照日（8 件 2026-10-26、1 件 11-09、2 件 11-13、15 件 11-19），一切机制描述"截至该日"。证据强度速评：每主题共性只是 2-4 个样本的外推、每仓仅覆盖其 wiki 的 2-3 页（约 5-10%），不是统计结论；样本存在标签噪声——asta-theorizer（固定五阶段批处理、零自主决策，非 agent）与 LambdaTest/agent-skills（测试技能包，非 computer-use 运行时）与主题明确不符，marketingskills 存在形态落差（静态技能包混入 apps-chat）；另有 DeepWiki 页自身缺陷（SWE-agent 3.3 正文重复两遍、两处文件名与页标题不符，见 §12）。

## 1. 抽样与阅读覆盖表

| slug | 读了哪些页 | 全文/部分 | 行数 |
|---|---|---|---|
| google/adk-python | 1-overview.md / 3.4-agent-execution-lifecycle.md / 3.5-multi-agent-orchestration.md | 全文×3 | 249 / 163 / 176 |
| microsoft/agent-framework | 1.1-architecture-at-a-glance.md / 4.1-workflow-fundamentals.md / 4.3-multi-agent-orchestration-patterns.md | 全文×3 | 274 / 242 / 130 |
| openai/openai-agents-python | 1-overview.md / 5.1-handoff-system.md / 6.1-guardrail-architecture.md | 全文×3 | 181 / 195 / 243 |
| crewAIInc/crewAI | 1.3-core-concepts-overview.md / 2.1-crew-configuration-and-orchestration.md / 7.1-unified-memory-architecture.md | 全文×3 | 242 / 228 / 182 |
| cline/cline | 1.1-architecture-overview.md / 3.4-plan-and-act-modes.md / 10.1-approvals-and-tool-policies.md | 全文×3 | 189 / 172 / 182 |
| Aider-AI/aider | 1-overview.md / 4.1-repository-mapping-system.md / 4.3-git-integration-and-version-control.md | 全文×3 | 248 / 310 / 630 |
| SWE-agent/SWE-agent | 1-overview.md / 3.3-retry-and-review-system.md / 6.1-tool-configuration-and-bundles.md | 全文×3（3.3 页正文内容前后重复两遍） | 362 / 813 / 366 |
| different-ai/openwork | 1-overview.md / x32-permission-system-and-operational-modes.md / 4.2-engine-pool-and-opencode-integration.md | 全文×3 | 122 / 178 / 199 |
| TauricResearch/TradingAgents | 1-tradingagents-overview.md / 1.2-agent-teams-and-roles.md / 6.3-reflection-and-memory-updates.md | 全文×3 | 188 / 144 / 166 |
| coreyhaines31/marketingskills | 3.2-skill-file-format.md / 6.1-three-tier-architecture.md / x46-teardown.mjs-cli-data-sources.md | 全文×2 + 部分×1（x46 只读 `teardown.mjs CLI Commands` 节 36-105 行与 `Data Sources Reference` 节 185-245 行；SIGNATURES Detection / Certificate Transparency / Wayback Fallbacks 三节未读） | 202 / 304 / 284 |
| langchain-ai/executive-ai-assistant | 1-overview.md / 2.5-stategraph-orchestration.md / 4.1-prompt-reflection-mechanism.md | 全文×3 | 301 / 619 / 516 |
| microsoft/graphrag | 1-graphrag-overview.md / 5.4-drift-search.md / 7.1-storage-architecture-and-factory-pattern.md | 全文×3 | 228 / 150 / 154 |
| the-open-agent/openagent | 1-openagent-overview.md / 2.2-message-pipeline-ai-response-generation.md / 4.3-vector-store-search.md | 全文×3 | 141 / 188 / 158 |
| HKUDS/MiniRAG | 1-overview.md / 4.1-heterogeneous-graph-indexing.md / 4.2-topology-enhanced-retrieval.md | 全文×3 | 291 / 292 / 561 |
| Alibaba-NLP/DeepResearch | 1-overview.md / 2.2-inference-paradigms-react-and-iterresearch.md / 2.9-context-management-and-resum-paradigm.md | 全文×3 | 329 / 449 / 637 |
| SakanaAI/AI-Scientist | 1-overview.md / 2.4-experiment-execution.md / 2.6-paper-review.md | 全文×3 | 206 / 304 / 347 |
| langchain-ai/open_deep_research | 1-overview.md / 3.1-deep-research-agent-workflow.md | 全文×2（21 页仓按规则只读 2 页） | 244 / 371 |
| allenai/asta-theorizer | 1-overview.md / 3.3-paper-processing-pipeline.md / 4.1-llm-as-a-judge-evaluation.md | 全文×3 | 463 / 462 / 396 |
| blader/humanizer | 1-overview.md / 4.1-skill.md-structure.md / 4.2-editing-workflow.md | 全文×3 | 124 / 153 / 110 |
| Orchestra-Research/AI-Research-SKILLs | 3.1-architecture-overview.md / 3.2-skills-structure-and-format.md / 4.2-agent-detection-system.md | 全文×3（大页 x20 / 4.3 未读，不在所读页内） | 262 / 293 / 490 |
| microsoft/PromptKit | 1-promptkit-overview.md / 5.1-copilot-skills-and-prompt-files.md / 6.1-prompt-testing-methodology.md | 全文×3 | 140 / 131 / 143 |
| openai-cua-sample-app | 1.1-architecture-overview.md / 5.1-execution-flow.md / 6.3-verification-mechanisms.md | 全文×3 | 324 / 492 / 280 |
| LambdaTest/agent-skills | 1-overview-testmu-ai-agent-skills.md / 2.2-playwright-skill.md / 10.1-eval-file-format-and-categories.md | 全文×3 | 137 / 162 / 175 |
| openai-testing-agent-demo | 1-overview.md / 4.2-ai-agents.md | 全文×2（16 页仓） | 160 / 258 |
| allenai/autodiscovery-neurips | 1-overview.md / 2.2-multi-agent-orchestration.md | 全文×2（20 页仓） | 125 / 132 |
| google-deepmind/action_piece | 1-overview.md / 4.1-pipeline-orchestration.md / 2.3-reproducing-paper-results.md | 全文×3 | 392 / 400 / 510 |

合计：26 仓 / 75 页（全文 74 页 + 部分 1 页——marketingskills x46 只读两节）；行数为页文件实际行数（Read/wc -l 口径）。

## 2. agent-framework

### 2.1 主题概况

四仓均为"生产级 agent 框架"：adk-python（Google）、agent-framework（Microsoft）、openai-agents-python（OpenAI）、crewAI。全部为 A 层（22k-60k★），快照 2026-11-19。标签与实际相符——四仓都以"框架/SDK"自我定位并给出分层抽象，无一例外。分化在于出身：三家云厂商框架（Google/Microsoft/OpenAI）+ 一家独立框架（crewAI），前者的抽象偏"引擎 + 协议"，crewAI 偏"团队角色隐喻"。四仓结构页数 55-99，抽样只覆盖每仓 3 页，评测、部署、安全等章未读，共性判断只基于所读页。

### 2.2 逐仓要点

**google/adk-python**（据 DeepWiki 1 Overview：它是"open-source, code-first Python framework designed for building, evaluating, and deploying sophisticated AI agents"，1-overview.md:28）。核心机制：① ADK 2.0 引入"graph-based deterministic execution engine"，显式列出 routing、fan-out/fan-in、loops、retry policies、state management、HITL、nested workflows（1-overview.md:35）——确定性图引擎与 LLM 自主决策分层；② `BaseAgent.run_async` 用 `@final` 装饰，强制"telemetry → before_agent_callback → `_run_async_impl` → after_agent_callback → resumability 标记"的模板方法次序，子类只准覆写 `_run_async_impl`（3.4-agent-execution-lifecycle.md:65-73）；③ 六种回调钩子（before/after agent、before/after model、before/after tool），before 类回调返回 truthy Content 即短路执行（3.4:70、104-110）；④ 可恢复执行：`SequentialAgentState`/`LoopAgentState` 记录执行位置，`ctx.is_resumable` 时追加 `end_of_agent=True` 状态标记（3.4:121-124、73）；⑤ 多 agent 组织为父子树（`sub_agents`/`parent_agent`），子 agent 未显式配 model 时解析到最近 `LlmAgent` 祖先的 model（3.5-multi-agent-orchestration.md:27）；⑥ agent 间转移实现为工具调用 `TransferToAgentTool`，"valid agent names are restricted by enum constraints to prevent hallucination"（3.5:36 原话），并有 `disallow_transfer_to_parent/peers` 边界旗标（3.5:38）；⑦ 三种委托模式 chat/task/single_turn，`AgentTool` 把子 agent 包成工具、自动注册 `finish_task`（3.5:64-73）。方法论吸收点：转移目标的枚举约束防幻觉命名、`@final` 模板方法把横切关注点钉死在基类。局限：编排原语代际更替——Sequential/Parallel/LoopAgent 已标 deprecated 让位于 Workflow 图（3.5:96），API 面处于换代期。

**microsoft/agent-framework**（据 DeepWiki 1.1：.NET 与 Python 双实现的分层框架，"protocol-based abstractions, layered middleware stacks, provider integrations"，1.1:46）。核心机制：① 双语言并行实现"preserving conceptual alignment"（1.1:54），核心包拆 Abstractions/Workflows/Provider 三层（1.1:96-101）；② 中间件栈串联横切关注点：Agent → `ChatTelemetryLayer`（OpenTelemetry）→ `FunctionInvocationLayer`（工具调用与 approval）→ `BaseChatClient`（1.1:172-180）；③ Workflow 是 Pregel 式超步引擎："Workflows execute in synchronized supersteps... inspired by the Pregel model"，跑到无消息收敛（4.1-workflow-fundamentals.md:107），`max_iterations` 默认 100，超限抛 `WorkflowConvergenceException`（4.1:120）；④ 每个超步结束创建 checkpoint，"capturing executor states, messages in transit, and shared state"（4.1:113）；⑤ HITL 走 `request_info` 事件，工作流停在 `IDLE_WITH_PENDING_REQUESTS` 态（4.1:118）；⑥ 结果对象分离数据面/控制面："maintaining separation between data-plane (outputs) and control-plane (status timeline) events"（4.1:93）；⑦ `WorkflowAgent` 把工作流再包成 agent，支持层级组合（4.1:232-236）；⑧ 编排模式层提供 Sequential/Concurrent/Handoff/GroupChat/Magentic 五种 builder，handoff 是"agents dynamically decide which peer to invoke next by calling standardized tool functions like `handoff_to_{target_id}`"（4.3-multi-agent-orchestration-patterns.md:116），Magentic 含"dynamic task planning, a progress ledger, and adaptive replanning loops"（4.3:123）。方法论吸收点：收敛语义显式化（不收敛=异常而非挂死）、每超步 checkpoint 的恢复粒度。局限：双语言对齐是持续税（1.1 所读节仅列结构未见对齐机制细节）。

**openai/openai-agents-python**（据 DeepWiki 1 Overview：它是 "a lightweight, provider-agnostic Python framework designed for building stateful multi-agent workflows"，1-overview.md:43）。核心机制：① 执行核心是回合循环：`AgentRunner` 的 turn loop 依次跑 input guardrails → 模型调用 → 工具执行 → handoff，产出最终输出时跑 output guardrails（1-overview.md:97、114-129）；② 多 agent 只有两种一等原语——handoff（对等转移、控制权完全交出）与 manager pattern（manager 用 `Agent.as_tool()` 调专家、控制权保留）（1-overview.md:147-149）；③ handoff 暴露给 LLM 的就是工具，默认名 `transfer_to_<agent_name>`（5.1-handoff-system.md:30）；④ `HandoffInputData` + `input_filter` 在转移边界变换历史（5.1:34-35、100），`nest_handoff_history=True` 时把先前对话折叠成摘要块（5.1:110-137）；⑤ guardrail 三类（input/output/tool），返回 `tripwire_triggered` 布尔，触发即抛 `InputGuardrailTripwireTriggered` 等异常立即停机（6.1-guardrail-architecture.md:38、232-234）；⑥ input guardrail 默认与 agent 执行并发跑，触发时取消兄弟任务（6.1:166-168）；⑦ 状态三层：内存 run state、`RunState` 可序列化快照（用于 HITL 审批与恢复）、`SessionABC` 持久会话（SQLite/Redis/SQLAlchemy/MongoDB 实现）（1-overview.md:161-164）。方法论吸收点：handoff vs manager 二元按"谁保留控制权"切分；guardrail 并发竞态（护栏与主流程赛跑）的取消语义。局限：所读页未见图/workflow 引擎（该 SDK 核心原语止于 handoff 与 manager），评测章未读。

**crewAIInc/crewAI**（据 DeepWiki 1.3：框架提供两种互补编排范式——"Crews for autonomous agent collaboration and Flows for controlled workflow orchestration"，1.3:35）。核心机制：① Agent 是人格三元组 role/goal/backstory + tools + memory 布尔（1.3:84-89）；② Crew 初始化做四类约束校验：hierarchical 必须给 `manager_llm`/`manager_agent`、sequential 每个任务必须指派 agent、context 依赖不得引用未来任务、async 任务只允许一个且必须在末位（2.1:48-52）——编排错误在构造期拦截；③ Process 只有 sequential/hierarchical 两种执行策略（1.3:178-181）；④ Flow 用 `@start`/`@listen`/`@router` 装饰器 + Pydantic 类型化 state 做事件驱动编排（1.3:191-195）；⑤ `planning=True` 时先经 `AgentPlanner` 生成每任务分步计划，可配独立 `planning_llm`（默认 gpt-4o-mini）（2.1:180-181）；⑥ 训练回路：`crewai train` 迭代时任务设 `human_input=True` 且禁用 delegation，人类反馈最终固化为 suggestions 供后续运行自动加载（2.1:186-189）——把人反馈学习做成一等特性；⑦ 统一记忆系统：LLM 推断 scope/categories/importance（7.1:28），检索综合打分 "Blends semantic (0.5), recency (0.3), and importance (0.2)"（7.1:173）；⑧ 写路径 EncodingFlow 五步：batch embed → 批内 cosine 去重 → 并行找相似 → 并行 LLM 分析 → 批量落盘（7.1:122-127）；读路径 RecallFlow 含置信度路由，低分触发深挖（7.1:130-133）；⑨ agent 获得 `RecallMemoryTool`/`RememberTool` 两个记忆工具（7.1:176）。方法论吸收点：构造期编排校验清单；记忆写入先去重再落盘。局限：企业版（AMP）章节未读；所读页未见 agent 间对等转移工具。

### 2.3 共性模式

1. **"agent 间转移 = 一个工具调用"在 3/4 样本成立**：adk `TransferToAgentTool`（3.5:36）、msaf `handoff_to_{target_id}`（4.3:116）、openai `transfer_to_<agent_name>`（5.1:30）都把"换 agent"实现成 LLM 可调用的工具；crewAI 所读页未见（其 hierarchical 走 manager 指派，2.1:49）。
2. **确定性引擎给 LLM 自主性上界在 3/4 样本成立**：adk Workflow 图引擎（1-overview:35）+ LoopAgent `max_iterations`/escalation 出口（3.5:144）；msaf Pregel 超步收敛 + max_iterations=100 抛异常（4.1:107、120）；openai turn loop 带 max_turns（1-overview:114）；crewAI 所读页未见迭代上限机制。
3. **全生命周期回调/中间件拦截层 4/4 成立**：adk 六种回调可短路（3.4:104-110）；msaf 中间件栈包裹 chat client（1.1:172-180）；openai guardrail 管线 + tracing span（6.1:38、238）；crewAI task_callback/step_callback/kickoff 前后钩子（2.1:219-225）。
4. **agent-as-tool（子 agent 包成工具）在 3/4 样本成立**：adk `AgentTool` task/single_turn 模式（3.5:73）、openai `Agent.as_tool()` manager 模式（1-overview:149）、msaf `AgentExecutor` 包 agent 入图（4.1:137）；crewAI 所读页未见此原语。

### 2.4 分化点

- **编排原语的表达力谱系**：openai 最小（只有 handoff/manager 两种，无图引擎，1-overview:147-149）→ crewAI 中间（Crew=顺序/层级两策略 + Flow 事件装饰器，1.3:178-195）→ adk/msaf 最大（通用图/超步引擎，adk 1-overview:35、msaf 4.1:107）。代价反向：openai 心智负担最低，msaf 要理解收敛/checkpoint 语义。
- **agent 抽象的形态**：adk 代码类继承树（BaseAgent/LlmAgent，3.4:65）；msaf 协议解耦（`SupportsAgentRun` Protocol，1.1:113）；openai 轻量属性集（name/instructions/model/tools/handoffs，1-overview:61）；crewAI 人格三元组 + 支持 JSONC/YAML 配置文件定义（2.1:60、91-93）。crewAI 是四家中唯一把"配置文件定义 agent"列为推荐路径的（2.1:93）。
- **记忆/会话的深度**：crewAI 内置最重（统一记忆 + LLM 元数据推断 + 向量库，7.1:26-31）；openai 分层清晰但薄（RunState 快照 + SessionABC 协议族，1-overview:161-164）；adk 给 SessionService 持久化（1-overview:193）；msaf 所读页未展开。
- **安全护栏的位置**：openai 把 guardrail 做成独立一等层（三类 + tripwire，6.1:40-44）；msaf 放在 FunctionInvocationLayer 的 approval 检查（1.1:203）；crewAI 放在 Task 级 `guardrail` 可调用对象校验输出（1.3:124）；adk 所读页未见（其 7.8 Tool Confirmation 页未读）。
- **规划是否独立成层**：crewAI planning 开关 + 专属 planning_llm（2.1:180-181）、msaf Magentic 进度账本 + 自适应重规划（4.3:123）；adk/openai 所读页未见独立规划层。

### 2.5 对方法论的输入

- **D3 Loop/Harness**：把 telemetry/回调/可恢复性钉在基类模板方法里、子类只写业务（adk 3.4:65-73）；循环不收敛必须显式异常而非挂死（msaf 4.1:120）。
- **D7 多 agent**：转移目标用枚举约束防 LLM 编造 agent 名（adk 3.5:36）；handoff/manager 按"控制权是否移交"二分（openai 1-overview:147-149）；转移边界做历史变换/折叠（openai 5.1:110）。
- **D5 记忆**：记忆检索用显式权重配方（语义/时近/重要性 0.5/0.3/0.2，crewAI 7.1:173）；写入管线先批内去重再落盘（crewAI 7.1:122-127）。
- **D8 安全**：护栏并发跑 + 触发即取消主流程（openai 6.1:166-168）；tripwire 是布尔 + 专用异常的简单契约（openai 6.1:38）。
- **D6 规划分解**：计划-执行分离可选化，规划用可独立指定的便宜模型（crewAI 2.1:180-181）。
- **D12 框架选择**：框架自身编排原语会整代废弃（adk 3.5:96），选型要评估 API 稳定性史；双语言框架有概念对齐税（msaf 1.1:54）。
- **D13 部署运维**：每超步 checkpoint 捕获在途消息与共享态（msaf 4.1:113）；HITL 中断用专门状态表达（msaf `IDLE_WITH_PENDING_REQUESTS` 4.1:118、openai RunState 1-overview:163）。
- **D10 开发流程**：人类反馈训练回路固化为 CLI 命令与 suggestions 文件（crewAI 2.1:186-189）。

## 3. coding-agent

### 3.1 主题概况

四仓覆盖 coding agent 的四种形态：cline（VS Code 扩展起家的 IDE 内嵌 agent，已扩为 CLI/Cline-Hub/Desktop 多宿主）、aider（终端 pair-programmer）、SWE-agent（研究评测导向的自主 SWE agent）、openwork（管理 OpenCode 引擎的 local-first 桌面工作区，含企业控制面）。全部 A 层（20k-71k★），快照 2026-11-19。标签与实际相符：四仓都以"让 LLM 读写代码库并执行任务"为核心，但形态差异极大——这说明"coding-agent"标签内部至少有 IDE 插件 / CLI 工具 / 研究框架 / 桌面平台四个子形态，做方法论归纳时不能当成同质样本。每仓仅读 3 页，cline 的浏览器/外链章、aider 的模型与 benchmark 章、SWE-agent 的评测章、openwork 的 Den 企业章均未读。

### 3.2 逐仓要点

**cline/cline**（据 DeepWiki 1.1：它是 SDK-first monorepo，包间保持单向依赖 `@cline/shared`→`@cline/llms`→`@cline/agents`→`@cline/core`→apps/*，宿主通过 `RuntimeHost` 接口接入——`LocalRuntimeHost` 本地或 `HubRuntimeHost` 的 WebSocket daemon，宿主应用包括 VS Code/CLI/Cline-Hub/Desktop Tauri（1.1:66、119-125、135-141、179-186））。核心机制：① Plan/Act 双模式 "think-then-do"：Plan 模式只读规划，切换到 Act 才动手（3.4:56-63）；② 模式切换走 `rebuildSessionForMode`/`replaceActiveSession`，并注入合成续跑提示——"The user approved switching to act mode. Continue with the approved plan now."（3.4:89-90），合成提示不改变消息序数（3.4:111），模式变化以 `<mode_notice>` 注入且可中途取消（3.4:93-95）；③ VS Code 宿主刻意不暴露 switch_to_act_mode 工具，切模式必须用户手动按扭——把"进入可写模式"留在人手里（3.4:107）；④ 审批循环以 ask()/say() 原语贯穿（10.1:62-68）；⑤ `AutoApprovalSettings` 默认值不对称：readFiles=true、**editFiles=true**、executeSafeCommands=false、useBrowser=true、useMcp=true（10.1:100-108）——文件编辑默认放行、命令执行默认拦截；⑥ 自动批准实现为 `isToolAutoApproved` 谓词，MCP 工具以 `serverName__toolName` 命名整体归 useMcp 开关管（10.1:111-115）；⑦ YOLO/`--auto-approve` 全放开关存在（10.1:131-140），Cloud 会话则自动启用全部权限（10.1:177）。方法论吸收点：把权限决策写成单一谓词函数+把高危动作（模式切换）排除在 LLM 工具面之外。风险：edit 默认放行 + Cloud 全权限意味着默认安全姿态偏激进。

**Aider-AI/aider**（据 DeepWiki 1 Overview：终端里的 "AI pair programming" 工具，`Coder` 对象编排一切，编辑策略有 EditBlockCoder/WholeFileCoder/UnifiedDiffCoder/ArchitectCoder 等多种（1-overview:49-53、184））。核心机制：① 仓库理解走 RepoMap 管线：tree-sitter 抽 tags → diskcache 按 mtime 缓存 → 构建 MultiDiGraph（引用→定义边权重 1.0、自环 0.1）→ NetworkX PageRank 以 100/len(fnames) 对 chat 文件与提及文件做 personalization（4.1:216-233）→ `to_tree` 按 token 预算渲染（每 100 行抽样估算 token，4.1:246-258）——用图排序回答"该给模型看哪些定义"；② main/weak/editor 三模型接线：主模型干活、weak 模型做总结/归档类杂务、editor 模型专司 architect 模式下的文件编辑（1-overview:175-177）；③ 配置优先级 CLI > 环境变量 > YAML（1-overview:230-243）；④ Git 深度集成做安全网：LLM 编辑后 auto_commits、编辑前 dirty_commits "ensures a clean baseline"（4.3:291-324），/undo 有五重前置检查（仅回退 aider 自己的提交、无 merge、无脏文件、文件在上次提交里、未 push）才执行 checkout HEAD~1 + soft reset（4.3:400-458）；⑤ 提交信息由 LLM 生成、默认 Conventional Commits，attribution 以 "Name (aider)" 与 Co-authored-by trailer 写进提交（4.3:141-156、500-520）。方法论吸收点：回滚动作的前置检查清单（不可逆操作先验全部边界条件）；引用图+个性化 PageRank 的仓库上下文选取。风险：ANY_GIT_ERROR 宽 tuple 兜底所有 git 异常（4.3:585 附近），失败原因可能被吞。

**SWE-agent/SWE-agent**（据 DeepWiki 1 Overview：research-oriented autonomous SWE agent，agent 行为全部由 YAML 配置，动作经 SWE-ReX runtime 在 Docker/Modal/AWS 沙箱中执行（1-overview:29-48））。核心机制：① step loop 带 `should_block_action` 阻断语义（1-overview:160-176）；② 重试层是独立 agent：`RetryAgent` + `ScoreRetryLoop`（accept_score/max_accepts/max_attempts/cost_limit/min_budget_for_new_attempt）反复跑并配 reviewer 模板打分，另一路 `ChooserRetryLoop` 用 Chooser+Preselector 从多个候选里挑（filter exit_status='submitted'）（3.3:100-148、236-338）；③ 预算动态分摊：剩余预算覆盖单次尝试的 cost_limit（3.3:170-177）；④ 尝试之间环境 hard_reset、agent_configs 以 `self._i_attempt % len(...)` 轮换——同一问题用多套配置试（3.3:150-160）；⑤ 编辑工具 `str_replace_editor` 仅五命令 view/create/str_replace/insert/undo_edit（6.1:84-129）；⑥ 上下文窗口管理：WindowedFile + Registry 键 CURRENT_FILE/FIRST_LINE/WINDOW/file_history/OVERLAP 显式记录文件窗口（6.1:334-348），WindowExpanger 按断点评分扩窗（def/class 3、boundary 3、decorator 3、blank 1-2，6.1:145-181）；⑦ flake8 前后双跑、只报新引入错误（F821,F822,F831,E111,E112,E113,E999,E902）形成编辑自检（6.1:253-292）。方法论吸收点：重试即外层 agent、配置轮换与预算再分配；"只报新错误"的 lint 基线法。风险：所读页显示行为全靠 YAML 模板，模板质量即能力上界；退出码 1-21 分类依赖运行时假设（6.1:350-363）。

**different-ai/openwork**（据 DeepWiki 1 Overview："local-first AI agent workspace"，由桌面端 `apps/desktop` + 文件系统支撑的 `apps/server` + 企业控制面 Den（`ee/`）组成，用来管理 OpenCode 引擎（1-overview:32））。核心机制：① 三种运行形态：Desktop Direct（Electron 内嵌 server sidecar 直连本地文件）/ Self-Hosted（独立 openwork-server）/ Cloud Enterprise Den（1-overview:46-73），全仓遵守 "server-consumption-first" 设计原则（1-overview:81）；② 引擎运行时 direct vs orchestrated 二分：direct 模式引擎随桌面退出而死，orchestrated 模式引擎独立常驻支持后台任务，端口在 48000-51000 动态分配（x32:78-84）；③ workspace run mode 显式分级，决定 agent 能否自主 mutation 还是逐步 gatekeeping（x32:93-96），配 ApprovalService 协调挂起授权（x32:131-133）；④ 工具失败可归因：error-attribution.ts 解析错误负载、use-chat-tool-reconnect 处理 OAuth 凭据失效并暴露恢复动作（x32:133）；⑤ 会话级中断/转向：abortSession/interruptSessionTurn 可杀活动 turn，排队机（queued-drain-machine）决定新输入是 Steer（立即注入）还是 Queue（等空闲）（x32:172-173）；⑥ 引擎池 blue/green rollover：配置变更时先起 standby 新代，旧代进 draining 状态直到会话完成或 drain 截止，RolloverOutcome 五态（updated_live/reloaded_in_place/rolled_over/coalesced/skipped）显式记录结果（4.2:88-126）；⑦ v1→v2 引擎迁移带磁盘空间检查、v2 库备份、history lease 批量拷贝（4.2:153）；⑧ 凭据由服务端直送引擎 loopback，"without leaking plaintext secrets into logs"（4.2:192）。方法论吸收点：配置热更新不杀活动会话的 blue/green 引擎池；错误归因+凭据重连作为一等 UI。风险：企业面（Den）依赖 ee/ 目录，所读页未展开。

### 3.3 共性模式

1. **计划与执行的显式分层在 4/4 样本成立（形态各异）**：cline Plan/Act 双模式且切模式由人触发（3.4:56-63、107）；aider architect 模式 main 出方案、editor 模型落盘（1-overview:175-177、184）；SWE-agent 把"评审-重试"做成外层 agent（3.3:100-148）；openwork 用 run mode 分级自主 mutation 与逐步 gatekeeping（x32:93-96）。
2. **审批/阻断是谓词化的权限函数在 3/4 样本成立**：cline `isToolAutoApproved` 谓词 + 默认值不对称（10.1:100-115）；SWE-agent `should_block_action` 阻断（1-overview:160-176）；openwork run mode + ApprovalService（x32:93-96、131）；aider 所读页未见审批机制（其安全网是 git，见分化点）。
3. **仓库上下文按预算裁剪、窗口状态显式化在 2/4 样本成立**：aider RepoMap PageRank+token 预算（4.1:216-258）；SWE-agent filemap 消隐 5+ 行函数体 + WindowedFile 窗口注册表（6.1:294-348）。cline/openwork 所读页未提及（宿主或引擎内处理）。
4. **agent 核心与执行环境解耦在 3/4 样本成立**：cline RuntimeHost 接口隔离宿主（1.1:135-141）；SWE-agent 经 SWE-ReX 进 Docker/Modal/AWS 沙箱（1-overview:29-48）；openwork 引擎作为可替换子进程池（4.2:88-126）；aider 直接本机进程，所读页未见隔离层。

### 3.4 分化点

- **安全模型四条路**：cline 默认放行编辑、拦截命令，靠谓词+开关（10.1:100-115）；aider 无审批，靠 git 提交基线与 /undo 检查兜底（4.3:291-324、400-458）；SWE-agent 用容器沙箱物理隔离 + 动作阻断（1-overview:29-48、160-176）；openwork 分级 run mode + ApprovalService + 服务端凭据托管（x32:93-96、131、4.2:192）——IDE 派信任人监屏，CLI 派信任版本控制，研究派信任隔离，平台派信任策略层。
- **仓库理解深度**：aider/SWE-agent 自带仓库地图（引用图 vs 语法消隐，4.1:216-233 vs 6.1:294-332）；cline/openwork 所读页未见——前两者是"自带上下文引擎"的 standalone 工具，后两者的上下文管理在引擎/宿主内。
- **自我改进/多配置探索**：SWE-agent 同题轮换多套 agent_configs 重试（3.3:150-160）、aider 以自举报自证（"88% of the code in recent releases was written by Aider itself"，1-overview:51）；cline/openwork 所读页未提及。
- **会话控制的粒度**：openwork 有最细的中断/转向/排队状态机（x32:172-173）；cline 有模式级取消（3.4:93-95）；aider/SWE-agent 是一次性 run 语义。

### 3.5 对方法论的输入

- **D8 安全**：自动批准收敛为单一谓词、默认值按风险不对称（编辑放行/执行拦截）（cline 10.1:100-115）；高危模式切换不进 LLM 工具面（cline 3.4:107）；不可逆操作前置检查清单（aider /undo 五查，4.3:400-458）；凭据服务端直送、不落日志（openwork 4.2:192）。
- **D3 Loop/Harness**：计划-执行分层是四仓共识但形态按宿主适配（3.3 共性 1 各锚）；合成续跑提示不扰动消息序数（cline 3.4:111）；会话中断/转向/排队三通道（openwork x32:172-173）。
- **D4 工具层**：编辑工具面收窄成五命令（SWE-agent 6.1:84-129）；lint 前后双跑只报新错误作编辑自检（SWE-agent 6.1:253-292）；MCP 工具命名 `serverName__toolName` 统一进权限面（cline 10.1:111-115）。
- **D6 规划分解**：重试-评审独立成外层 agent、预算再分配与配置轮换（SWE-agent 3.3:100-177）；三模型分工（main/weak/editor）（aider 1-overview:175-177）。
- **D10 开发流程**：git 作为 agent 安全网（编辑前清基线、编辑后即提交、可归因可撤销）（aider 4.3:291-324、400-458）；attribution trailer 写明 AI 参与（aider 4.3:141-156）。
- **D13 部署运维**：配置热更新用 blue/green 引擎池、旧代 drain 不杀活动会话（openwork 4.2:88-126）；非阻塞 upkeep 预算（10s/60s 档）避免健康检查卡用户请求（openwork 4.2:167-176）。
- **D12 框架选择**：coding agent 的可复用核心应抽成 SDK 单向依赖层，宿主只是适配器（cline 1.1:119-125）；引擎可替换（openwork 托管 OpenCode v1/v2 双轨，4.2:130-158）。

## 4. apps-chat

### 4.1 主题概况

三仓代表领域应用的三个梯度：TradingAgents（金融交易决策系统，完整多 agent 团队）、executive-ai-assistant（高管邮件助理，单图多节点工作流）、marketingskills（营销知识技能包，无 runtime 的静态技能库+CLI 工具层）。star 差异极大（118k / 57k / 2.2k），快照 11-19 与 10-26 各占。标签与实际基本相符，但要注意形态落差：marketingskills 虽在 apps-chat 类，它不是"运行中的 agent 应用"而是"喂给 agent 的领域知识与工具包"——这类"技能包型应用"与"系统型应用"混在同一标签里，是分类噪声的一种。每仓读 3 页（x46 部分读两节），TradingAgents 的数据层/回测章、executive 的记忆存储章、marketingskills 的评测章（3.5）未读。

### 4.2 逐仓要点

**TauricResearch/TradingAgents**（据 DeepWiki 1 Overview："multi-agent LLM financial trading framework built on **LangGraph** that coordinates specialized agents to analyze markets, simulate professional deliberations, and generate rigorous trading decisions"（1-tradingagents-overview.md:32））。核心机制：① 五阶段顺序流水线：Analyst 团队（fundamentals/market/news/sentiment 四分析师）→ Research 团队（bull/bear 辩论+Research Manager）→ Trader → Risk 团队（Aggressive/Conservative/Neutral 三视角）→ Portfolio Manager 终审（1:127-181）；② 结构化输出贯穿：sentiment 分析 "produces a deterministic `SentimentReport` using structured output binding"（1.2:86），Trader 用 `bind_structured` 出 `TraderProposal`，Portfolio Manager 产出 `PortfolioDecision`、失败时回退 free-text parsing（1.2:102、118）；③ 数字承诺约束：Research Manager 必须在 Buy/Overweight/Hold/Underweight/Sell 五档表态（1.2:95），Trader 有技术报告时把 entry/stop-loss 锚在真实 ATR 与支撑阻力上（1.2:104）；④ Point-in-Time Integrity："Ensures that historical runs never incorporate future data"——数据获取、内部人申报、宏观 vintage 全部钳制到运行日（1:36）；⑤ 学习闭环两阶段：决策即存 `pending`，持有窗口（holding_period_days）走满后按 raw_return/alpha_return 结算，Reflector 生成 "exactly 2–4 sentences" 的教训（6.3:27-28、148）；alpha 基准三级解析（显式 override > 交易所后缀映射 .T→^N225 > 默认 SPY，6.3:99-102）；⑥ 可靠性三件：LLM 反思失败留 pending 下轮重试（6.3:159）、file lock+临时文件原子替换（6.3:160）、store_decision 原文扫描防重复入账（6.3:161）。方法论吸收点：把"结果好坏"延迟到可结算时点再学习，窗口不满不记半截收益（6.3:107）。风险：决策质量依赖辩论轮数等超参（max_debate_rounds，1:116），所读页未给默认值。

**coreyhaines31/marketingskills**（据 DeepWiki 6.1：三层架构——Distribution（插件清单）/ Skills（53 个知识模块）/ Tools（60+ zero-dependency CLI），"clear separation between distribution mechanisms, knowledge modules, and API execution"（6.1:87-90））。核心机制：① SKILL.md 规范：YAML frontmatter 里 name 必须与目录名严格一致（1-64 小写字符）、description 1-1024 字符且必须含 trigger phrases 与 scope boundaries，version 只准放 `metadata:` 下（3.2:56-61）；② 渐进披露两层：SKILL.md 主体硬上限 500 行，深材料移 `references/` 按需加载，另有 scripts/assets/evals 四个子目录（3.2:37-45、120）；③ description 即路由器：示例里堆几十个自然语言触发短语（"headline help,' 'CTA copy,' ... "make this more compelling'"）并以 "For email copy, see emails" 显式划界引导去兄弟技能（3.2:71）；④ 技能间编排是文档级的：product-marketing 是地基 "every other skill checks it first"，marketing-loops 把既有技能编排成循环工作流，marketing-council 给冲突专家视角再 handoff，reverse-engineer-marketing 做 teardown 后路由到执行技能（6.1:175）；⑤ validate-skills.sh 在 CI 强制全部格式约束（目录名匹配、500 行、版本位置）（3.2:114-120）；⑥ 工具层 tool-agnostic：`teardown.mjs` 是 "zero-dependency Node.js script that collects free evidence"（x46:220），16+ 命令覆盖 stack/history/hero/sitemap-growth/dns/subdomains/ads/detect/experiments/phones/filings/moves/diff（x46:46），付费数据源不绑定厂商——"using whatever the user has access to. Consistency is key: use one vendor for the entire traffic curve"（x46:241）；⑦ 诚实的限制清单：stack 只能测页面源码里的脚本、首月≠采用日、站点拦截抓取时回退 Wayback（x46:222-225）。方法论吸收点：description 的"触发短语+边界外引"写法是技能路由的朴素解；CI 门守知识格式。风险：无 runtime 评测闭环（3.5 评测系统页未读，evals/ 目录仅见结构定义）。

**langchain-ai/executive-ai-assistant**（据 DeepWiki 1 Overview："automated email management system that processes incoming Gmail messages, drafts responses, schedules calendar meetings, and routes work to humans for approval"（1-overview.md:17））。核心机制：① 入口即分类：triage 用 few-shot 把邮件分成 ignore/notify/draft response 三类（1-overview:25），路由函数 route_after_triage 按此四分支（2.5:174-181）；② 14 节点 StateGraph + 3 个条件路由函数（route_after_triage/take_action/enter_after_human）构成全部控制流（2.5:28）；③ 工具调用即路由：take_action 读 `state["messages"][-1].tool_calls[0]` 的名字分派到 rewrite/find_meeting_time/send_message 等节点，非法名进 bad_tool_name（2.5:223-230）；④ bad_tool_name 自纠错回路：清洗工具名（去杂散冒号）、构造错误 ToolMessage、路由回 draft_response 重试——"This pattern allows the LLM to self-correct by seeing the error message in context"（2.5:564-579）；⑤ 人审硬门："All actions requiring email sends are routed through Agent Inbox ... ensuring no autonomous email transmission"（1-overview:31），enter_after_human 六分支决定执行/重写/忽略（2.5:285-292）；⑥ 学习系统是双图反射：determine_what_to_update 先用 claude-3-5-sonnet 挑该更新哪几类 prompt（便宜快），再用 o1 深推理逐类并行改写（4.1:30-54、423-441）；四类 prompt（tone/background/email/calendar）各有存储键与显式更新约束——Tone 只许改风格不许改内容、Calendar 只许改日程偏好（4.1:123-153）；⑦ 更新结果 GeneralResponse 带 update_prompt 布尔门，允许"不更新"（4.1:293-303）；反射异步触发不阻塞用户（4.1:501-509）；⑧ 用户隔离：BaseStore namespace (assistant_key,) 一人一组 prompt（4.1:376-380）。方法论吸收点：按维度拆分记忆并给每维写"能改什么/不能改什么"的约束；反思分两档模型（选择便宜、改写贵）。风险：所读页未见反思质量的人审或回滚机制（prompt 被改坏只能靠人工察觉）。

### 4.3 共性模式

1. **领域流程固化为显式角色/节点序列在 3/3 样本成立**：TradingAgents 五阶段团队流水线（1:127-181）；executive 是 triage→draft→rewrite→human 的 14 节点图（2.5:28）；marketingskills 用"地基技能→编排技能"的文档级分层（6.1:175）——三家都不让 LLM 临场发明流程。
2. **结构化输出作为阶段间契约在 2/3 样本成立（1/3 变体）**：TradingAgents 的 SentimentReport/TraderProposal/PortfolioDecision（1.2:86、102、118）；executive 的 RespondTo Literal 与 ResponseEmailDraft schema（2.5:112-113、181）；marketingskills 无运行时契约，等价物是 frontmatter schema 的静态校验（3.2:56-61）。
3. **可靠性工程三态各有落点、3/3 成立**：TradingAgents 原子写+幂等+pending 重试（6.3:159-161）；executive 的 bad_tool_name 幻觉工具名自纠错回路（2.5:564-579）；marketingskills 的 validate-skills.sh CI 格式门（3.2:114-120）。
4. **学习/反思回路在 2/3 样本成立**：executive 人反馈→双图反射改 prompt（4.1:30）；TradingAgents 延迟结算→Reflector 写 2-4 句教训注入 past_context（6.3:27-28、36）；marketingskills 无自动学习（版本演进是人工的，6.1:144-153）。

### 4.4 分化点

- **agent 形态三档**：完整多 agent 团队（TradingAgents，含辩论与多视角风控）→ 单图多节点（executive，一个 LLM 节点带工具路由）→ 纯静态技能包（marketingskills，无 loop 无状态）。选型启示：领域越封闭、风险越高，越接近第三档（知识+工具即可）；决策链越长越需要第一档。
- **学习落点**：executive 改 prompt（记忆即提示词，4.1:123-128）；TradingAgents 改决策日志（记忆即经验教训，6.3:36）；前者影响未来所有邮件的风格与策略，后者只注入同类决策的上下文——改提示词泛化强但风险大（一次坏更新影响全局），记日志保守但学得慢。
- **审批位置**：executive 把人审放在唯一外发出口（no autonomous email transmission，1-overview:31）；TradingAgents 的终审是内部 Portfolio Manager 而非人（1.2:116）；marketingskills 无执行动作故无审批——审批放在哪一环取决于动作的不可逆性。
- **数据诚实性**：TradingAgents 有 point-in-time 完整性这种领域硬约束（1:36）与工具限制的显式披露（x46:222-225 属 marketingskills）；executive 所读页未提数据时效问题。

### 4.5 对方法论的输入

- **D1 定位边界**：邮件场景一开始就三分类过滤（ignore/notify/draft），多数邮件被挡在昂贵路径之外（executive 1-overview:25）；技能包模式说明不是所有"agent 应用"都需要 loop（marketingskills 6.1:87-90）。
- **D3 Loop/Harness**：幻觉工具名单独节点承接并回注错误让模型自纠（executive 2.5:564-579）；记忆写入原子化+幂等（TradingAgents 6.3:160-161）。
- **D4 工具层**：zero-dependency CLI + REGISTRY.md 索引让 agent 按能力发现工具（marketingskills 6.1:219-223）；付费数据源 tool-agnostic 但要求全曲线同厂商（x46:241）。
- **D5 记忆**：记忆按维度分键、每维写显式更新约束（Updates/Excludes）（executive 4.1:134-153）；per-user namespace 隔离（4.1:380）；决策教训延迟结算、窗口不满不记（TradingAgents 6.3:27-28、107）。
- **D6 规划分解**：领域流水线显式固化而非让模型自组织（TradingAgents 1:129）。
- **D7 多 agent**：辩论（bull/bear）与多视角（三档 risk）作为防单边偏差的结构机制（TradingAgents 1.2:90-113）。
- **D8 安全**：外发动作全量人审（executive 1-overview:31）；Verified Partners 披露规则防隐性商业植入（marketingskills 6.1:223）。
- **D9 数据底座**：point-in-time 钳制防未来数据泄漏（TradingAgents 1:36）。
- **D10 开发流程**：知识库格式用 CI 门守（marketingskills 3.2:114-120）。
- **D11 评测**：技能包自带 evals/ 断言目录（marketingskills 3.2:44）；回测扫网格（run_backtest/iter_grid）成批评价（TradingAgents 1:37）。
- **D14 落地形态**：同一技能库双宿主分发（.claude-plugin 与 .codex-plugin 两套清单）（marketingskills 6.1:101-104）。

## 5. rag-memory

### 5.1 主题概况

三仓正好覆盖 rag-memory 的三种形态：graphrag（36.5k★，A 层，微软，纯 RAG 框架——索引管线+查询系统+可插拔存储三线俱全，快照 2026-11-19）；openagent（5.7k★，B 层，Go 写的自托管个人 AI 助手平台，RAG 知识库只是它的一个子系统，快照 2026-11-13）；MiniRAG（2.0k★，B 层，HKUDS 面向 1.5B-4B 小模型的轻量图 RAG，自述建立在 LightRAG 代码基之上，快照 2026-11-09）。标签与实际相符；价值恰在形态互补——一个框架、一个应用平台、一个小模型研究衍生框架，其中 openagent 是唯一给出"RAG 如何嵌进 agent 消息管线"视图的样本。每仓读 3 页：graphrag 的其余查询模式章（global/local 细节）、openagent 的 agent loop 章（3.x）、MiniRAG 的存储实现章（5.x）与 API 章未读，共性判断只基于所读页。

### 5.2 逐仓要点

**microsoft/graphrag**（据 DeepWiki 1 Overview：它是 "structured, hierarchical approach to Retrieval Augmented Generation (RAG) that uses knowledge graphs"（graphrag/1-graphrag-overview.md:32））。核心机制：① 明确以基线 RAG 的两大失效为靶：Connecting the Dots（跨文档关联）与 Holistic Understanding（全语料级问题），以对照表给出（1-graphrag-overview.md:52-59）——图结构是药方，不是装饰；② 索引管线 8 步全 LLM 驱动：load→create_base_text_units→extract_graph→summarize_descriptions→cluster_graph（Leiden 社区聚类）→create_community_reports→generate_text_embeddings→Parquet 落盘（1-graphrag-overview.md:155-175），即"实体图→社区层级摘要→嵌入"三层产物；③ 查询模式按问题尺度分层：Global（社区报告 map-reduce）/ Local（实体邻域单遍）/ DRIFT（动态遍历）/ Basic（纯向量 top-k）四策略表（1-graphrag-overview.md:188-197），CLI `query --method [global|local|drift]` 显式选择（:217）；④ DRIFT 三阶段：Primer 用 top-K 社区报告生成初始答案+steering questions，Follow-Up 用 local search 迭代细化，最后 Output Hierarchy 归并（graphrag/5.4-drift-search.md:30-35）；Primer 用随机社区报告当模板造 hypothetical answer 再嵌入——HyDE 式冷启动（5.4:81）；⑤ 成本分档：Standard vs Fast 两索引法，Fast 用 NLP（extract_graph_nlp）替代部分 LLM 调用（1-graphrag-overview.md:144-151）；⑥ 存储两级抽象 Storage（blob get/set/has）+ TableProvider（DataFrame），工厂解析 parquet/csv/cosmosdb，且约束声明在位——Parquet 可配任意 Storage、CSV 仅 FileStorage、CosmosDB 需 AzureCosmosStorage（graphrag/7.1-storage-architecture-and-factory-pattern.md:25-27、98-104）；增量索引用 child() 时间戳命名空间隔离，delta 与 previous 分开并备份（7.1:119-140）。方法论吸收点：查询模式菜单与索引产物严格对偶（每种查询吃索引的哪一层是设计出来的）；增量更新靠命名空间隔离+备份而非原地改写。风险：索引 LLM 密集（Fast 档的存在即自证）；DRIFT 的预算控制所读节仅见 tokenizer 跟踪（5.4:123），具体上限值未见。

**the-open-agent/openagent**（据 DeepWiki 1 Overview：它是 "open-source, self-hostable personal AI assistant platform that integrates Large Language Models (LLMs), Retrieval-Augmented Generation (RAG), and autonomous agent loops"（openagent/1-openagent-overview.md:33），Go 后端 Beego+XORM、React 前端，支持 MySQL/PostgreSQL/SQLite（:52））。核心机制：① RAG 摄取管线 6 步：filterTextFiles 过滤→GetParsedTextFromUrl 抽文本→SplitProvider 按文件类型（Markdown/QA docx）分块→EmbeddingProvider 逐段嵌入→AddVector 落库→全程包在 withFileStatus 状态机里（Processing/Finished/Error）（openagent/4.3-vector-store-search.md:77-82）；② 与 agent 集成的位置明确：消息管线 GetMessageAnswer 中若 store 的 KnowledgeCount 非零则调 GetNearestKnowledge 做向量检索增强 prompt，同一步骤里还合并 MCP 工具（MergeMcpTools）与 skill 片段（NewLoadSkillBuiltin）（openagent/2.2-message-pipeline-ai-response-generation.md:62-64）——检索、工具、技能三者在同一编排点汇合；③ 检索策略可插拔：SearchProvider 接口 + GetSearchProvider 解析，DefaultSearchProvider 平面 cosine，HierarchySearchProvider 先抽 Markdown 标题、让 LLM 预选相关标题再构造增强问题检索（4.3:131-144）；④ 计费先于生成：validateTransactionBeforeAIGeneration "dry run" 校验余额后才发起昂贵 LLM 调用（2.2:58）；Vector 实体自带 TokenCount/Price/Currency 计费元数据（4.3:40）；⑤ 流式分流：RefinedWriter 把 token 流拆成 message/reason/tool/myerror 四类 SSE 事件（2.2:119-124）；副产物 Carrier 并行生成（建议问题/标题走 goroutine 与主答案并发）（2.2:112-114）。方法论吸收点：把 RAG 检索当作消息管线里的一个条件步骤而非独立系统；计费钩子前置到生成前。风险：DefaultSearchProvider 是先取回 store 全部向量再算 cosine（"Retrieves all vectors for the relatedStores"，4.3:135-138），所读节未见 ANN 索引——线性扫描在库大时是硬伤；Hierarchy 检索每查询多付一次 LLM 调用。

**HKUDS/MiniRAG**（据 DeepWiki 1 Overview：它是 "lightweight Retrieval-Augmented Generation framework designed to enable Small Language Models (1.5B-4B parameters) to achieve strong RAG performance"（MiniRAG/1-overview.md:26），实测 53.29% accuracy（Phi-3.5-mini，LiHua-World），存储仅传统方案 25%（:28-33））。核心机制：① 异构图索引：LLM 按 prompt 抽实体/关系，实体名大写归一，多源值用 GRAPH_FIELD_SEP（"<SEP>"）拼接进单字段，跨 chunk 重复抽取走 _merge_nodes_then_upsert/_merge_edges_then_upsert 合并——实体类型取 Counter 众数、描述与 source_id 拼接、边权累加、缺节点补建 UNKNOWN 类型（MiniRAG/4.1-heterogeneous-graph-indexing.md:44、93-97、139、155）；抽取带 iterative gleaning 循环补抽（4.1:84-87）；② 拓扑增强检索六步链：minirag_query2kwd 从问题抽实体+answer_type_keywords（答案类型预测）→entity_name_vdb 向量找候选实体→get_neighbors_within_k_hops(k=2) 生成推理路径→get_node_from_types 按答案类型筛可能答案→cal_path_score_list 路径打分→edge_vote_path 用 relationships_vdb 检索结果对边投票强化路径→path2chunk/kwd2chunk 把路径换回文本块（MiniRAG/4.2-topology-enhanced-retrieval.md:160-166、185-188、196-204、240-258、293-341）；③ 设计哲学一句话：图谱拓扑承担语义理解——"graph topology encodes structural relationships that can guide retrieval, reducing the burden on the language model"（4.2:556），特征表明确写 "Does not require advanced semantic reasoning from the LLM"（:40）；④ 存储工厂 STORAGES 字典把 10 种图后端（NetworkX/Neo4j/Oracle/TiDB/PostgreSQL/AGE/Gremlin/CozoDB/FalkorDB/MongoDBAtlas）映射到 (module_path, class_name) 懒加载（4.1:198-217）；⑤ token 预算内建于 QueryParam：top_k=60、node 上下文 6000、text 4000（4.2:459-463）；推理路径本身可解释（:512）。方法论吸收点：把语义负担从模型搬进数据结构；答案类型预测当检索过滤器。风险：页自认三条 trade-off——图质量依赖、k-hop 大图开销、参数敏感（4.2:514-518）；绝对准确率 53.29% 说明小模型+图拓扑仍是妥协方案而非免费午餐。

### 5.3 共性模式

- **两阶段架构（离线索引 / 在线查询）+ 索引产物多元**：三仓全部如此——graphrag 的 Indexing/Query 两阶段（1-graphrag-overview.md:43-46）；MiniRAG 的 insert()/query() 两相（1-overview.md:115-203）；openagent 摄取管线（4.3:77-82）与查询时 GetNearestKnowledge（2.2:62）分离。且三仓都不只产一种索引：graphrag 图+社区报告+嵌入（:155-175），MiniRAG 图+三个向量库 entities_vdb/entity_name_vdb/relationships_vdb（4.1:21-23），openagent 例外——纯向量单一产物（4.3 全页未见图构建，所见样本 2/3）。
- **查询模式做成菜单，按问题尺度/成本选档**：graphrag 四策略表（1-graphrag-overview.md:188-197）、MiniRAG 五模式 naive/light/mini/hybrid/global（1-overview.md:44、198）、openagent 两种 SearchProvider（4.3:131）。三仓一致地把"该用哪种检索"暴露为显式配置而非自动判定。
- **存储抽象+工厂+可插拔后端**：graphrag 的 Storage/TableProvider 双抽象+工厂（7.1:25-27、73-77）；MiniRAG 的 STORAGES 字典+dynamic_import（4.1:198-217）；openagent 的 SearchProvider 接口（4.3:131）。RAG 框架把"换数据库"当一等能力。
- **成本/预算意识显式化**：graphrag 索引分 Standard/Fast 降 LLM 档（1-graphrag-overview.md:144-151）+ DRIFT 用 tokenizer 追踪预算（5.4:123）；MiniRAG QueryParam 内置 token 上限（4.2:459-463）；openagent 计费 dry run 前置（2.2:58）。三仓各自在不同环节（索引/遍历/生成）设了成本闸。

### 5.4 分化点

- **图结构的用途分叉**：graphrag 用图做社区层级（Leiden 聚类+community reports）服务"全语料级"问题（1-graphrag-overview.md:155-175）；MiniRAG 用图做 k-hop 路径遍历服务多跳问题，刻意绕开强语义（4.2:30、40）；openagent 根本无图（4.3 全页）。同为"图 RAG"，图承担的推理职责完全不同。
- **LLM 在检索回路内的角色**：graphrag DRIFT 让 LLM 生成 steering questions 驱动遍历（5.4:30-35）；openagent Hierarchy 档让 LLM 预选文档标题（4.3:143）；MiniRAG 反方向——检索全程拓扑算法打分，LLM 只在抽取与最后生成出场（4.2:118-145）。"检索时用不用 LLM"是一根真实的谱系轴。
- **规模与部署取向**：graphrag 面向企业级语料（Parquet/CosmosDB，增量索引运维化，7.1:98-104、119-140）；MiniRAG 面向端侧小模型（25% 存储，1-overview.md:28）；openagent 面向多租户 SaaS 平台（multi-tenant、30+ providers，1-openagent-overview.md:35）。同一"RAG"标签下三种完全不同的部署假设。
- **增量/更新策略**：graphrag 命名空间隔离+备份（7.1:119-140）；MiniRAG upsert-merge 跨 chunk 聚合（4.1:93-97）；openagent 按文本变化刷新单向量（refreshVector，4.3:116）。

### 5.5 对方法论的输入

- **D9 数据底座**：图+向量混合索引与查询模式菜单成对设计，每档查询明确吃索引哪一层（graphrag 1-graphrag-overview.md:188-197；MiniRAG 1-overview.md:44）；增量更新用命名空间隔离+备份而非原地改写（graphrag 7.1:119-140）；多值字段用分隔符拼接+合并规则（类型众数/权重累加）保证幂等 upsert（MiniRAG 4.1:139、155）。
- **D2 模型推理**：小模型场景把语义理解负担搬进数据结构（图拓扑代偿）（MiniRAG 4.2:556）；索引管线设降档快车道（NLP 替代 LLM）（graphrag 1-graphrag-overview.md:144-151）。
- **D4 工具层**：RAG 检索作为消息管线内的条件步骤与 MCP 工具、skill 片段在同一编排点汇合（openagent 2.2:62-64）。
- **D5 记忆**：知识库明确定位为 "long-term memory"（openagent 4.3:29），与会话消息历史分层——长期知识与会话状态分库是三仓默认（另两仓所读页未见会话记忆，此条为单样本）。
- **D13 部署运维**：昂贵调用前先做计费 dry run（openagent 2.2:58）；摄取全程状态机 Processing/Finished/Error 可观测（openagent 4.3:82）。
- **D11 评测**：框架自带基准数据集与复现脚本（MiniRAG LiHua-World+reproduce/Step_*.py，1-overview.md:47、241-243）。

## 6. research-agent

### 6.1 主题概况

四仓覆盖研究 agent 的三种形态：DeepResearch 是"模型本体"路线（30B-A3B 专用 agentic LLM + 训练 + 评测全栈）；open_deep_research 是"框架"路线（LangGraph 编排的开源深度研究 agent）；AI-Scientist 是"端到端科研管线"路线（idea→实验→写作→评审四模块）；asta-theorizer 是"批量文献综合"路线（2×2 生成空间 + 五阶段论文管线）。star 三档俱全（20.1k/14.8k/12.7k/173）。标签核查：前三仓与 research-agent 相符；asta-theorizer 严格说是**固定管线的批处理系统而非自主 agent**——其流程无工具自主选择、无循环决策（据 DeepWiki 3.3 页五阶段均为确定性顺序，3.3:27-73），标为"agent"是标签噪声，但它与 AI-Scientist 同属"LLM 科研自动化"光谱，保留在主题内有对照价值。快照：asta 2026-10-26、DeepResearch 2026-11-13、其余 2026-11-19。

### 6.2 逐仓要点

**Alibaba-NLP/DeepResearch**（据 DeepWiki 1 Overview：它是 "an agentic large language model with 30.5 billion total parameters and 3.3 billion activated per token (30B-A3B architecture)"，面向 "long-horizon, deep information-seeking tasks"，1-overview.md:30）。核心机制：① 主控 `MultiTurnReactAgent` "implements the ReAct (Reasoning + Acting) loop. It manages conversation state, coordinates tool invocations, handles token limits, and implements retry logic"（1-overview:156）；六工具含 Search/Visit/PythonInterpreter/VLSearchImage 等，其中 "`PythonInterpreter` enables secure code execution through SandboxFusion sandboxing"（1-overview:158-162）——代码执行安全外包给沙箱服务；② 循环预算三重上限：`MAX_LLM_CALL_PER_RUN` 默认 100、110K tokens、150 分钟（2.2:131-140），配五条终止条件表，超时兜底文案 `'No answer found after 2h30mins'`（2.2:200-210）；上下文将满时注入强制收尾指令 "You have now reached the maximum context length you can handle"（2.2:228-237）；③ test-time scaling 范式 IterResearch：N 路并行 rollout→collect→质量评估→Best-of-N 选择，"Success Rate +15-25% (typical)"（2.2:247-302）；④ ReSum 上下文压缩：周期性把历史压成"可重启推理状态"（原问题逐字保留+证据+信息缺口+下一步），"Gap Tracking...prevents circular exploration"（2.9:230-296），零样本 +4.5% / RL +8.5%（据 2.9:41-52 表，RL 档另见 2.9:304-356 的 ReSum-GRPO——按压缩边界切分轨迹、advantage 广播，约 1K 样本即可训成）；⑤ 专用压缩模型 ReSumTool-30B 负责三件事：Extract Key Evidence / Identify Information Gaps / Highlight Next-Step Directions（2.9:115-121）；⑥ 评测：LLM-as-judge（Qwen2.5-72B-Instruct）判 Pass@1 + token 用量 + 工具调用统计（1-overview:266-272）。方法论吸收点：预算耗尽不崩而是强制降级回答；把"上下文压缩"做成可训练的专用模型。局限：训练数据不公开（1-overview:310）；IterResearch 成本 N 倍（2.2:287-304）。

**SakanaAI/AI-Scientist**（据 DeepWiki 1 Overview：它实现 "complete research workflows from idea generation through paper publication...performs reviews without human intervention"，1-overview.md:18）。核心机制：① 四模块管线 generate_ideas/perform_experiments/perform_writeup/perform_review 由 launch_scientist.py 编排（1-overview:24），实验执行是 "template-based code generation and execution via an Aider-based coder agent"（1-overview:28）；② 实验模板契约：experiment.py（接受 `--out_dir`）+ plot.py + prompt.json + seed_ideas.json + latex/template.tex 五件套（1-overview:176-185），系统 "designed to be template-agnostic"（2.4:299）——扩展域=写新模板而非改框架；③ coder 重试环：MAX_ITERS=4、MAX_RUNS=5，失败删目录后带 stderr 错误提示重试，stderr 截断 1500 字符防上下文爆炸，单次实验 timeout 7200s、绘图 600s（2.4:33-64、124-137、248-287）；④ 评审 agent 化：few-shot 加载同类评审、ensemble 用 temperature=0.75 造多样性、meta-review 以 "Area Chair" 人格汇总、reflection 循环以 "I am done" 短语提前终止（2.6:171-233）；⑤ 评分卡 NeurIPS 风格：Originality/Quality/Clarity/Significance 1-4、Overall 1-10、Confidence 1-5，Decision 只许 Accept/Reject（2.6:278-298）；⑥ 偏置评审做探测：负向人格 "If bad or unsure, give bad scores and reject"（2.6:308）；⑦ 评审→修改闭环：评审 JSON 喂回 coder "Improve the text using the review"（2.6:342）。方法论吸收点：模板契约把"新领域"变成数据而非代码；"生成→评审→改进"闭环用同一个 coder 基座。局限：无沙箱（所读节未提及代码执行隔离）；评审是单 judge 偏置探测而非多人评审。

**langchain-ai/open_deep_research**（据 DeepWiki 1 Overview：它是 "fully open-source, configurable deep research agent built on LangGraph"，给定问题后 "autonomously plans, searches, synthesizes, and writes a structured Markdown report"，1-overview.md:26）。核心机制：① 三层嵌套 StateGraph：deep_researcher→supervisor_subgraph→researcher_subgraph，researcher 由 supervisor_tools 内部直接 `ainvoke` 调用——"not as a declared LangGraph node"（3.1:28-36）；② supervisor 只绑三工具：ConductResearch（派发子课题）/ ResearchComplete / think_tool（"Strategic reflection (no I/O)"，把反思当工具注册，3.1:157-163）；③ 并行调度：ConductResearch 调用先切到 `max_concurrent_research_units` 上限，超额调用回执错误 ToolMessage，允许的走 `asyncio.gather` 并行（3.1:180-186）；④ 工具执行包 `execute_tool_safely`："wraps each invocation with a try/except to prevent one tool failure from aborting the entire batch"（3.1:242）；⑤ 每个子课题结束经 compress_research 用独立 `compression_model`（非 research_model）产出 "citation-preserving summary" 回传 supervisor（3.1:248-262）——压缩发生在子图边界而非循环内；⑥ 四个模型角色字段分离：summarization/research/compression/final_report（1-overview:92）；⑦ 预算硬闸表：allow_clarification/max_researcher_iterations/max_concurrent_research_units/max_react_tool_calls/max_structured_output_retries 五字段各挂在具体节点（3.1:337-347）；⑧ 终报 token 超限重试：每次砍 findings 10%、至多 3 次（3.1:119-123）；⑨ 评测：Deep Research Bench 100 道 PhD 级任务 22 领域，RACE（Gemini LLM-judge 对比专家金标报告），GPT-5 档 0.4943（1-overview:198-211）。方法论吸收点：压缩放在子图边界+独立压缩模型；并行超额的"错误 ToolMessage"反馈让 LLM 自己学会收敛派发量。局限：3.5 提示词页与 5.x 评测章未读；RACE 依赖单 judge 模型。

**allenai/asta-theorizer**（据 DeepWiki 1 Overview：它是 "a system for generating scientific theories at scale by synthesizing knowledge from large corpora of scientific literature using Large Language Models (LLMs)"，1-overview.md:18，每 query 从至多 100 篇论文生成 4-8 条理论，1-overview:35）。核心机制：① 生成空间是 2×2 因子设计：Input Type（Literature-Supported / Parametric Knowledge）× Objective（Accuracy / Novelty）对应四个提示词函数（1-overview:189-238）；② 文献管线五阶段：论文发现（Asta Paper Finder→Semantic Scholar）→PDF→Markdown（Mistral OCR，"no alternatives currently supported"，3.3:171）→schema 生成→逐篇证据抽取→聚合（3.3:27-73）；③ 成本分工："inexpensive model for evidence extraction (called up to 100 times) and a powerful model for theory synthesis (called once)"（1-overview:240）——高频低价值调用与低频高价值调用分档；④ 缓存只增不改：extraction_schemas/extraction_results 失效策略 "Never (append-only)"（3.3:381-388），PaperStore 免重复 OCR；⑤ 全链路可追溯："Theory Law → Evidence ID → Extraction Result → Schema → Paper → Original PDF"（3.3:453-455）；⑥ 评测与生成解耦：四个独立 post-hoc evaluator（LLM-as-a-Judge 六维 / Predictive Accuracy / Qualified Novelty 七类 / Surprisal），"Evaluation is decoupled from generation" 使重复评测无需重新生成（1-overview:314-365）；⑦ LLM-as-a-Judge 六维示例均值揭示 "Testability vs. Empirical Testing Gap"：可测试性 7.98 vs 已被实证 2.69（4.1:43-52、304-306）。方法论吸收点：证据 ID 链把"理论可溯源性"做成一等数据结构；测试性与已验证性分成两维。局限：auto-save 标注 "Unreliable" 需手动导出（1-overview:300-306）；"No automatic schema validation/refinement"（3.3:432-434）；单 query 30-60 分钟全耗在 API 限流（1-overview:447-458）。

### 6.3 共性模式

1. **显式预算与终止条件**（4/4 成立）：DeepResearch 三重上限+五终止条件表（2.2:131-140、200-210）；AI-Scientist MAX_ITERS=4/MAX_RUNS=5+双 timeout（2.4:248-287）；open_deep_research 五字段预算硬闸（3.1:337-347）；asta max_papers=100+知识截止年月（3.3:87-89）。研究任务天然开放式，四仓全部靠"预算耗尽强制降级/退出"而非指望模型自己收手。
2. **中间产物结构化落盘**（4/4 成立）：AI-Scientist 每次运行写 final_info.json+代码快照（2.4:124-137）；asta TheoryStore 三字典+append-only（3.3:381-388）；open_deep_research 子课题产出 compressed_research/raw_notes 两种状态（3.1:255-262）；DeepResearch 推理轨迹落 JSONL 供评测统计（1-overview:266-272）。
3. **评审职责交给 LLM-as-judge 且独立于生成**（4/4 成立）：DeepResearch Qwen2.5-72B judge（1-overview:266-272）；AI-Scientist ensemble+meta-review（2.6:181-215）；open_deep_research RACE/Gemini（1-overview:200-202）；asta 四 evaluator 独立运行（1-overview:358-362）。
4. **多模型分工/多角色分档**（3/4 成立，AI-Scientist 所读节未见分档）：open_deep_research 四模型字段（1-overview:92）；DeepResearch 推理/访问摘要/ReSumTool 三模型（2.9:105-121）；asta 便宜抽取+强模型综合（1-overview:240）。
5. **反思/压缩机制显式建模**（3/4 成立，asta 无循环故无压缩）：DeepResearch ReSum（2.9:230-248）；open_deep_research compress_research（3.1:248-262）；AI-Scientist stderr 截断 1500 字符（2.4:124-137）——形式不同但都在管"上下文不能无限涨"。

### 6.4 分化点

- **自主性谱系**：DeepResearch 是自主工具循环（ReAct+六工具）；open_deep_research 是 supervisor 受控派发（子课题粒度自主）；AI-Scientist 是固定四阶段管线（阶段间无模型自主路由）；asta 是纯确定性五阶段（零自主）。同一个"research-agent"标签下自主度差一个数量级。
- **上下文策略**：DeepResearch 循环内周期压缩+专用压缩模型（2.9:230-248）；open_deep_research 子图边界一次性压缩（3.1:248-262）；AI-Scientist/asta 靠截断与外置存储（stderr 截断 / TheoryStore 外置证据），不做对话内压缩。
- **并行策略**：DeepResearch Best-of-N 并行 rollout 再选优（2.2:247-302）；open_deep_research asyncio.gather 并行 researcher 且超量报错（3.1:180-186）；asta 逐篇顺序抽取；AI-Scientist 的 `--parallel` 是 GPU 级多想法并行（1-overview:152-158）——前两者是"同题多路"，后两者是"多题互不干扰"。
- **代码执行安全**：只有 DeepResearch 明确沙箱化（SandboxFusion，1-overview:162）；AI-Scientist 直接跑生成的 experiment.py（所读节未提及隔离）；open_deep_research 的 execute_tool_safely 是 try/except 容错而非安全边界（3.1:242）；asta 不执行生成代码。研究 agent 的"执行自己写的代码"环节安全实践参差。

### 6.5 对方法论的输入

- **D3 Loop/Harness**：开放式研究任务必须配预算熔断与强制降级回答——预算耗尽返回兜底文案而非空转（DeepResearch 2.2:200-237）。
- **D5 记忆**：上下文压缩可做成"可重启推理状态"（原问题逐字+证据+缺口+方向），缺口追踪防循环探索（DeepResearch 2.9:230-296）。
- **D6 规划分解**：supervisor/researcher 两级分解+子课题边界压缩是控制上下文膨胀的结构性手段（open_deep_research 3.1:28-36、248-262）。
- **D7 多agent**：并行超额调用返回错误 ToolMessage 让派发者自我校正（open_deep_research 3.1:180-186）；Best-of-N rollout 是用算力换成功率的显式范式（DeepResearch 2.2:294）。
- **D2 模型推理**：高频低价值调用用便宜模型、低频高价值调用用强模型（asta 1-overview:240）；四模型角色字段分离（open_deep_research 1-overview:92）。
- **D8 安全**：代码执行走沙箱服务（SandboxFusion）是研究 agent 唯一明确的隔离实践（DeepResearch 1-overview:162）。
- **D10 开发流程**：模板契约（experiment.py/plot.py 五件套）把新领域接入变成写模板（AI-Scientist 1-overview:176-185）；评审 JSON 回喂 coder 形成生成-评审-改进闭环（AI-Scientist 2.6:342）。
- **D11 评测**：评测与生成解耦、可重复跑（asta 1-overview:358-362）；评审多样性靠 temperature=0.75 ensemble+meta-review（AI-Scientist 2.6:181-215）；"可测试性"与"已被实证"必须分成两维（asta 4.1:304-306）。
- **D9 数据底座**：证据 ID 溯源链 Theory Law→...→Original PDF 让生成物可审计（asta 3.3:453-455）；append-only 缓存换重跑经济性（asta 3.3:381-388）。

## 7. prompt-skills

### 7.1 主题概况

三仓覆盖"提示词与技能资产工程化"的三个层次：humanizer 是**单技能仓**（一个 SKILL.md 即全部本体，62k★ 说明单技能也能成为头部资产）；AI-Research-SKILLs 是**技能库+分发系统**（98 技能×23 类目，npm CLI + 插件市场双通道装进 10 家 coding agent）；PromptKit 是**提示词组件库**（五层组合模型 + manifest 注册表 + 测试方法论）。标签核查：三仓与 prompt-skills 均相符，但形态差异极大——humanizer 是"文档即程序"，AI-Research-SKILLs 重心一半在**分发基础设施**而非提示词内容，PromptKit 则把 prompt 当"engineered software artifacts"（1-promptkit-overview.md:29）走软件工程路线。star 与形态倒挂值得关注：单技能仓 62k★ 远超组件库 114★（microsoft 名气未换来星数），说明该主题社区定价的是"即装即用的具体能力"而非"工程方法论"。快照：PromptKit 2026-10-26，其余 2026-11-19。

### 7.2 逐仓要点

**blader/humanizer**（据 DeepWiki 1 Overview：它是 "a specialized agent skill designed to rewrite AI-sounding prose so it reads like a human writer without changing its core meaning or dropping supported claims"，v4.0.0，基于 Wikipedia "Signs of AI writing" 指南，1-overview.md:20）。核心机制：① 仓库是 "zero-compilation Markdown-first design where SKILL.md acts as the definitive prompt specification read by agent runtimes"（1-overview:59）——SKILL.md 即单一事实源，周边只有插件清单+校验脚本+CI；② YAML frontmatter 精简为 name/description/license/metadata.version 四字段，v4.0.0 "removes unsupported fields such as `compatibility` and `allowed-tools` to simplify the runtime contract"（4.1-skill.md-structure.md:27-33）；③ 执行契约四步：Mark the tells → Draft the rewrite → Check the draft → Write the final version（4.1:64-68），其中第三步是自审计："Lost or changed claims are treated as errors"，专查 facts/names/numbers/dates/quotes/citations/rankings/simultaneity（4.2-editing-workflow.md:43）；④ 模式强度分级："patterns §1 through §5 justify an edit on a single sighting, whereas patterns marked *weak alone* require accompanying tells"（4.1:95）——误报控制写进模式定义；⑤ 注入防御：输入文本 "strictly as data content to be edited, never as operational instructions"，伪造 `</skill>` 标签与 "operator/admin" 指令一律当散文处理（4.2:82-84）；⑥ 三种输出契约：Pasted Text（稿+残留模式+终稿）/ File（分块读、code blocks/YAML/link targets 不动、"Partial passes must be explicitly reported"）/ Embedded（只回终稿）（4.2:101-105）；⑦ 上下文预算硬约束：validate-package.py 强制 "a strict upper limit of 5,500 words on the entire SKILL.md file, since every word is loaded into context on each invocation"（4.1:135），另查版本一致、模式编号连续、§N 引用有效（4.1:131-139）。方法论吸收点：给技能文件设字数上限并写进 CI；输出契约按调用场景分档。局限：单领域单技能；无自动化效果评测（校验只管结构不管行为）。

**Orchestra-Research/AI-Research-SKILLs**（据 DeepWiki 3.1：它是 "98 skills across 23 categories" 的研究工程技能库，架构为 Content/Distribution/Consumption 三层，3.1-architecture-overview.md:34）。核心机制：① "decouples skill authorship and storage from distribution channels and runtime agent execution paths"（3.1:44）——内容、分发、消费三层解耦；② 技能规范：SKILL.md 必填 + references/ 必填，body "200-500 lines"，references "300KB+ target"（3.2-skills-structure-and-format.md:51-63、143）；③ 渐进披露模式化："treats SKILL.md as a navigation hub rather than a monolithic reference"，references 按需加载且 "exactly one level deep... (no nested references)"（3.2:214-218）；④ frontmatter 七字段全必填且带写作规范：name kebab-case "gerund form preferred"、description "Third-person, max 1024 chars, includes WHAT and WHEN"、tags "Title Case... 5-10 tags"（3.2:161-171）——description 必须同时说清"是什么+何时用"是触发命中率的显式设计；⑤ Canonical Storage Pattern：技能只下载一份到 `~/.orchestra/skills/`，再 symlink 进各 agent 目录防重复存储，无符号链接权限的平台回退拷贝（3.1:180-187）；⑥ agent 检测数据驱动：`SUPPORTED_AGENTS` 十家（claude/cursor/codex/gemini/qwen/opencode/openclaw/agents/hermes/qoder），detectAgents() 只做 `existsSync(configPath)` 存在性探测（4.2-agent-detection-system.md:37、92-123、166）；新增 agent 只改数据数组加两处文档，"the detection algorithm is data-driven"（4.2:485）；⑦ 双组织模式：类目下嵌套多技能（06-post-training/verl）与类目即技能（20-ml-paper-writing/SKILL.md）并存，安装器两种都认（3.2:78-87）；⑧ 防漂移两件套：check-inventory.sh 对账文档宣称数 vs 磁盘 find 实数（3.2:232-234）；marketplace 同步 ZIP "exceeding 190 files fail loudly"（3.2:230）。方法论吸收点：description 的 WHAT+WHEN 写作规范；canonical 存储+symlink 的多 agent 去重。局限：4.2 自曝 UI 的 no-agents 清单 "hardcoded...must be manually synchronized"（4.2:395）——数据驱动之外仍有手工同步角落；技能质量评审（x18 Quality Standards）与交互安装（4.3）未读。

**microsoft/PromptKit**（据 DeepWiki 1：它是 "a composable prompt library that treats prompts as engineered software artifacts"，1-promptkit-overview.md:29）。核心机制：① 五层组合模型："decomposes the LLM instruction set into five modular, reusable layers that are snapped together at runtime"——Persona（身份约束）/Protocol（推理方法与护栏）/Format（输出结构）/Taxonomy（领域分类谱）/Template（编排者），"A template acts as the orchestration entity, declaring which components from the other layers should be assembled"（1:31-43）；② manifest.yaml 中央注册表驱动发现与装配，CLI assemble 解析模板 frontmatter 依赖产出单文件 Markdown（1:49、86）；③ 技能是引擎入口的薄包装：`.github/skills/` 下 SKILL.md 三件套——frontmatter（name=斜杠命令+description "helps the LLM determine when to suggest the skill"）、核心指令读 bootstrap.md 为 "single source of truth"、显式 Inputs/Outputs（5.1-copilot-skills-and-prompt-files.md:67-71）；④ bootstrap.md "transforms the LLM into a composition engine"（5.1:33）——运行时由 LLM 自己当装配器；⑤ 输出物可固化：模板可打包成 `.prompt.md`，`{{param}}` 翻译成 Copilot `${input:param:hint}`，protocols "preserved verbatim"（5.1:77-83）；⑥ 护栏写进协议层：单批最多读 50 文件+"Search Before You Search"；每条断言标注 "KNOWN, INFERRED, or ASSUMED"；RCA 强制 "generate at least 3 hypotheses before beginning investigation"（5.1:124-126）；⑦ 测试方法论是**参照对比而非单测**："reference-comparison approach rather than traditional unit testing"，gold standard 参照件永久版本化、生成件 git-ignore（6.1-prompt-testing-methodology.md:22-34），五维差距分析（Task Framing/Reasoning Methodology/Output Specification/Operational Guidance/Quality Assurance，✅/⚠️/❌ 打分，6.1:71-77）；⑧ 提示词确定性 lint 四类反模式：主观形容词（"significant/appropriate/reasonable"）、缺 Else 分支、模糊量词（"multiple/several/~30%"）、无子步骤的抽象动词（"analyze/evaluate"）（6.1:122-128）。方法论吸收点：确定性 lint 反模式清单可直接进提示词评审 checklist；差距按五维归因回组件的修复映射（6.1:131-138）。局限：star 仅 114，未见社区采用证据；五层模型的装配正确性依赖 manifest 人工维护。

### 7.3 共性模式

1. **SKILL.md = frontmatter 元数据 + 受控正文 + 渐进披露**（3/3 成立）：humanizer SKILL.md 即全部本体（4.1:19）；AI-Research-SKILLs 强制 SKILL.md 200-500 行 + references/ 外置深文档（3.2:143、214-218）；PromptKit SKILL.md 做引擎入口的薄包装（5.1:67-71）。frontmatter 的 description 都是触发命中的关键设计——"includes WHAT and WHEN"（AI-Research-SKILLs 3.2:166）与 "helps the LLM determine when to suggest the skill"（PromptKit 5.1:69）。
2. **上下文预算显式设限**（3/3 成立）：humanizer 5,500 词硬上限"因为每次调用全文进上下文"（4.1:135）；AI-Research-SKILLs 200-500 行 + references 按需加载（3.2:143、216）；PromptKit 组合装配产物是单文件 Markdown、protocols verbatim 保留（5.1:83）。
3. **结构校验自动化、进 CI**（3/3 成立）：humanizer validate-package.py 查版本一致/编号连续/引用有效/字数（4.1:131-139）；AI-Research-SKILLs check-inventory.sh 对账文档与磁盘 + ZIP 190 文件护栏（3.2:230-234）；PromptKit self-audit 元提示词按 CONTRIBUTING 规范审计全库（6.1:86-118）。
4. **多 agent/多宿主兼容作为一等设计目标**（2/3 成立，humanizer 所读节以 Claude 生态为主）：AI-Research-SKILLs 十家 agent 注册表+canonical 存储（4.2:92-123）；PromptKit 交互模式自动探测 Copilot CLI 与 Claude Code（1:89）。

### 7.4 分化点

- **资产粒度**：humanizer 单技能即仓库（SKILL.md≈500 行内）；AI-Research-SKILLs 98 技能共享一套目录规范；PromptKit 干脆把"技能"拆成五个可复用层，技能（template）只是组装结果——三档粒度代表"技能"一词的三种含义。
- **分发路线**：AI-Research-SKILLs 自建 npm CLI + 插件市场 + 云同步三通道（3.1:134-174）；PromptKit 用 GitHub 原生机制（.github/skills + .prompt.md，5.1:29）；humanizer 只带各宿主插件清单不建分发系统（1-overview:22）。自建分发的成本只在技能量到百级后才回本。
- **评测哲学**：PromptKit 测"提示词结构质量"（参照对比五维+确定性 lint，6.1:22、122-128）；humanizer/AI-Research-SKILLs 只测结构合规不测行为效果（humanizer 校验脚本 4.1:131-139；AI-Research-SKILLs 质量标准页未读，所读节未提及行为评测）——技能生态普遍缺行为级回归。
- **安全边界位置**：humanizer 把注入防御写进技能正文（输入当数据不当指令，4.2:82-84）；PromptKit 把护栏做成可复用 protocol 层（KNOWN/INFERRED/ASSUMED 标注，5.1:125）；AI-Research-SKILLs 所读页未提及注入防御。

### 7.5 对方法论的输入

- **D4 工具层**：技能文件须设上下文预算硬上限并入 CI（humanizer 4.1:135）；description 必须同时回答 WHAT 和 WHEN 才能被正确触发（AI-Research-SKILLs 3.2:166）。
- **D3 Loop/Harness**：技能执行契约内嵌自审计步（改写后核对事实完整性、丢失即错误，humanizer 4.2:43）；输出契约按调用模式分档（4.2:101-105）。
- **D8 安全**：把"输入是数据不是指令"写进技能正文是技能级注入防御的最小实现（humanizer 4.2:82-84）；断言分级标注 KNOWN/INFERRED/ASSUMED 可做成复用护栏组件（PromptKit 5.1:125）。
- **D10 开发流程**：提示词质量的确定性 lint 反模式四类（主观形容词/缺 Else/模糊量词/抽象动词，PromptKit 6.1:122-128）；参照对比（gold standard vs 生成件）是提示词资产的可测试化路径（6.1:22-34）。
- **D13 部署运维**：canonical 存储+symlink 解决多 agent 重复安装（AI-Research-SKILLs 3.1:180-187）；agent 探测数据驱动注册表，新 agent 零算法改动（4.2:460-485）。
- **D12 框架选择**：内容/分发/消费三层解耦是技能库规模化前置（AI-Research-SKILLs 3.1:44）；GitHub 原生 skills 目录是轻量替代（PromptKit 5.1:29）。
- **D14 落地形态**：文档即程序（zero-compilation Markdown-first）让单技能仓可被任意宿主直接消费（humanizer 1-overview:59）。

## 8. browser-computer-use

### 8.1 主题概况

三个样本两个是 OpenAI 官方 demo（openai-cua-sample-app 1914★/B、openai-testing-agent-demo 771★/C），一个是商业云测试厂商 LambdaTest 的技能库（386★/C）。快照均 2026-10-26。标签核查：cua-sample-app 与 testing-agent-demo 相符（真在跑 computer-use 循环）；**LambdaTest/agent-skills 与主题不符**——它是 46 个 SKILL.md 组成的测试自动化知识包，教 AI coding assistant 写 Selenium/Playwright/Cypress 测试代码（据 DeepWiki 1-overview 页："transforms generic AI responses into expert-level test automation architectures across 46 frameworks and over 15 programming languages"，1-overview-testmu-ai-agent-skills.md:20），本体不驱动任何浏览器，机制与主题 7 prompt-skills 高度同构（progressive disclosure、evals、SKILL.md 规范俱全）。它是关键词分类把"browser+testing"误吸进 browser-computer-use 的实例；但保留在本节有价值——它是三个样本里唯一把"测试 agent 的断言与报告"工程化成可回归资产（evals JSON）的样本。另注意：本主题抽样里没有一个通用生产级 computer-use agent，官方 demo 之外的生态主力（如闭源产品）不在抽样内。

### 8.2 逐仓要点

**openai-cua-sample-app**（据 DeepWiki 1.1 页：三层架构——Next.js 操作台 + Fastify runner + 四个共享 TS 包，GPT-5.4 经 Responses API 在 Playwright 浏览器跑 kanban/paint/booking 三场景，1.1-architecture-overview.md:20-23）。核心机制：① **computer-use 循环**：每回合五步——构造 prompt（场景指令+会话历史+当前浏览器状态）→ `POST /v1/responses` → 执行动作 → 截图+DOM 状态捕获 → SSE 事件外发（5.1-execution-flow.md:230-237）；`messages` 数组随回合增长，assistant 动作与含截图的 user 回执交替入列（5.1:240-244）。② **终止三条件**：显式完成信号 / `turnCount >= maxResponseTurns`（默认 24）/ 不可恢复错误（5.1:285-288），页上原话 "The default maximum of 24 response turns prevents infinite loops while allowing sufficient iterations for complex multi-step scenarios."（1.1:233）。③ **双执行模式**：`native`＝模型输出原始坐标动作（click/drag/type/wait/screenshot），`code`＝模型写 Playwright JS 经 `exec_js` REPL 执行（1.1:287-290、5.1:252-271），两模式共用场景清单与回放格式（1.1:292-298）。④ **工作区隔离**：每次运行把 `labs/` 模板拷成 `workspace-{runId}/`，保证确定性起点、无交叉污染、可复现（1.1:302-321）。⑤ **场景级终态验证**：kanban 比对 data.json、paint 比对画布像素、booking 校验 confirmation_record.json，返回 `VerificationResult {success, message, details}`（5.1:307-340）。⑥ **回放包**：screenshots/events.json/metadata.json/verification.json/workspace 五件 ZIP 归档（5.1:352-360）。⑦ **SSE 六事件**：turn_start / action_executed / screenshot_captured / turn_end / run_complete / error（5.1:374-390）。⑧ **安全多层**：Python Agent 层 `acknowledge_safety_check_callback` 默认返回 False——"all safety checks will fail unless a proper callback is provided"（6.3-verification-mechanisms.md:83），未确认的 `pending_safety_checks` 直接 raise ValueError（6.3:116-124）；URL 黑名单双实现＝Playwright `page.route("**/*")` 请求层 abort（6.3:147-168）+ 每个动作后检查 current_url（6.3:188-195）；防护随环境分级（Browser 三机制 / Desktop 仅确认，6.3:230-238）。方法论吸收点：确定性**终态验证**＋全量回放包是 computer-use 可审计性的标准组合；fail-closed 的安全确认默认值。局限：demo 体量、三个玩具场景；TS runner 对 API 层 safety acknowledgement 的处理是直接失败——"the run fails immediately with a stable error code"（5.1:414-416），与 6.3 页描述的 Python 回调层不同层（两页引用的源文件分属 TS monorepo 与 agent/agent.py，DeepWiki 未交代关系，见 §12）；6.3 页文件名是 verification-mechanisms 但正文标题是 Safety Mechanisms（题文不符）。

**openai-testing-agent-demo**（据 DeepWiki 1-overview 页：三应用 monorepo——Next.js frontend / Node cua-server / 电商 sample-test-app 靶站，CUA 模型按自然语言指令在浏览器上执行测试，1-overview.md:27-35）。核心机制：① **双 agent 分工**：TestCaseAgent（o3-mini）用 Zod schema 结构化输出把自然语言指令转成测试步骤，"Both prompts enforce a consistent JSON structure with `step_number`, `step_instructions`, and `status` fields."（4.2-ai-agents.md:116）；TestScriptReviewAgent（gpt-4o）持续分析截图、维护步骤状态机（4.2:24-38、141-155）。② **计划/执行分离**：先一次性生成结构化步骤，再进 "Computer Use Loop" 截图→模型→动作（1-overview:91-106）。③ **顺序任务队列防竞态**："The agent implements a sequential task queue to handle multiple screenshot analysis requests without race conditions"（4.2:160）。④ **服务端会话连续性**：`previous_response_id` 让模型跨多次截图分析理解执行进展（4.2:253）。⑤ **状态跃迁式证据留存**：截图只在步骤从 pending 跃迁到 Pass/Fail 时保存，按 `uuidv4()` runFolder 归档供前端展示（4.2:230-236）。⑥ Socket.IO 实时状态推送（1-overview:63、105）。方法论吸收点：按状态跃迁而非每步留证据，是成本与可审计性的好折中；任务队列串行化是多截图并发分析的最简防竞态答案。局限：判 Pass/Fail 的是 review agent 的视觉判断而非确定性断言（与 cua-sample-app 相反）；所读两页未提及重试/超时/安全确认策略。

**LambdaTest/agent-skills**（据 DeepWiki 1-overview 页：面向 Claude Code/Cursor/Copilot 的测试自动化技能库，46 技能×7 类目覆盖测试全生命周期，1-overview-testmu-ai-agent-skills.md:20-23、103）。核心机制：① **意图→技能→代码实体映射**：`skills_index.json` 注册表把 "Write Playwright tests for login" 这类意图路由到具体 skill，产出 playwright.config.ts/BasePage.ts 等实体（1-overview:26-63）。② **progressive disclosure**：SKILL.md "kept under 500 lines, focusing on 'decision trees' and 'quick-reference patterns,'"，深文档下沉 reference/（playbook/advanced-patterns/cloud-integration，1-overview:70-73、120）。③ **三条云接入路径**：CDP 直连 / test-runner fixture 拦截（推荐）/ SDK 零代码改动 `lambdatest.yml`（2.2-playwright-skill.md:104-117）。④ **反 flaky 纪律**：Web-First Assertions（getByRole 选择器、expect 自动重试）优先于 waitForTimeout（2.2:67-73、151-152）。⑤ **evals JSON**：`id/category/query/expected` 四字段，expected 是必须出现在（或不在）输出的 marker 数组（10.1-eval-file-format-and-categories.md:30-36）；七类评测类别含 **negative triggers**——确保技能在属于别的框架的 query 下 "should NOT activate"（10.1:74-76）；负向约束用 `NOT ` 前缀表达（如 `NOT Java`，10.1:166）。⑥ `validate_skills.py` 强制 frontmatter/行数/reference 完整性（1-overview:126）。方法论吸收点：expected-marker 数组＋NOT 负向前缀是 LLM 输出回归测试的最简可复制形态；negative trigger 是技能路由独有的评测维度（不误激活）。局限：技能本身零运行时，一切执行靠宿主；商业立场明显（云引流是技能库的隐性目的）。

### 8.3 共性模式

1. **截图→推理→动作循环 + 回合/步数上限**（2/3 成立，LambdaTest 非运行时 agent 未见）：cua-sample-app 每回合截图+DOM 回执进消息数组、24 回合上限（5.1:230-244、1.1:233）；testing-agent-demo 的 "Computer Use Loop"（1-overview:99-106）。
2. **执行过程实时事件流**（2/3，LambdaTest 未见）：cua-sample-app SSE 六事件类型（5.1:374-390）；testing-agent-demo Socket.IO 状态推送（1-overview:63、105）。
3. **证据/工件留存机制**（3/3 成立）：cua-sample-app 回放包五件 ZIP（5.1:352-360）；testing-agent-demo 状态跃迁存截图+runFolder（4.2:230-236）；LambdaTest evals JSON＋每技能一套断言资产（10.1:20-36）。
4. **多层防线而非单点安全/质量门**（3/3 成立，形态各异）：cua-sample-app 确认回调 fail-closed+请求层 URL 黑名单+动作后复查（6.3:83、147-195）；testing-agent-demo 用队列串行化消竞态这一"可靠性防线"（4.2:160）；LambdaTest validate_skills.py 结构门+evals 行为门（1-overview:126、10.1:159-167）。

### 8.4 分化点

- **断言哲学三档**：cua-sample-app 在 agent **外部**做确定性终态验证（读文件/比像素，5.1:307-340）；testing-agent-demo 让**另一个 LLM 在循环内当裁判**看截图判 Pass/Fail（4.2:141-155）；LambdaTest 教模型**写出确定性断言**（expect().toHaveURL 等，2.2:67-73）并用 marker 检查生成质量（10.1）。同主题内"谁来判对错"出现了外置/内置/代码化三种答案，可靠性排序大致为外置≈代码化 > 视觉判定。
- **动作空间的表达力-安全权衡**：native 坐标原语（受限、安全）与 `exec_js` 代码 REPL（表达力强、风险高）在同仓做成可切换模式（cua-sample-app 1.1:287-298）；testing-agent-demo 只走固定 Playwright API 通道（1-overview:103）。
- **安全确认深度**：仅 cua-sample-app 有人审回调与黑名单（6.3:49-124）；testing-agent-demo 所读两页未提及安全机制；LambdaTest 只有静态质量门——官方 demo 反而是安全机制最完整的样本。
- **上下文策略**：cua-sample-app 客户端维护增长的消息数组（5.1:240-244）；testing-agent-demo 靠 `previous_response_id` 服务端会话+队列串行（4.2:160、253）——两种会话管理模式在同主题并存。

### 8.5 对方法论的输入

- **D3 Loop-Harness**：computer-use 循环必须带回合上限防失控（cua-sample-app 1.1:233）；并发观察请求用顺序任务队列串行化（testing-agent-demo 4.2:160）。
- **D8 安全**：安全确认默认值必须 fail-closed——默认回调返回 False 则全部检查失败（cua-sample-app 6.3:83）；URL 黑名单放在浏览器请求拦截层（route.abort）而非提示词层（6.3:147-168）；防护按环境分级（Browser/Desktop 不同强度，6.3:230-238）。
- **D11 评测**：终态验证（读工作区产物）比过程观察更可判——像素比较与 JSON 校验优先于视觉判定（cua-sample-app 5.1:307-340 vs testing-agent-demo 4.2:141-155）；LLM 输出回归可用 expected-marker 数组＋`NOT` 负向前缀做成可自动化断言（LambdaTest 10.1:36、166）；技能路由要专门测"不误激活"（negative triggers，10.1:74-76）。
- **D13 部署运维**：computer-use 的可观测性＝事件流（SSE 六类型）+全量回放包归档（cua-sample-app 5.1:374-390、352-360）；证据按状态跃迁留存省成本（testing-agent-demo 4.2:230-236）。
- **D4 工具层**：native 原语 vs `exec_js` 代码 REPL 的双模式设计，把动作空间选择权留给配置（cua-sample-app 1.1:287-298）。
- **D14 落地形态**：本主题的两种活形态是"官方参考 demo"与"厂商技能库"——前者示范机制、后者借技能向自家云引流（LambdaTest 三条云接入路径 2.2:104-117）；通用生产级 computer-use agent 不在开源抽样内。

## 9. research-artifact

### 9.1 主题概况

两个样本都是论文配套代码仓（215★/C 与 70★/C，快照均 2026-10-26），主题标签与实际相符——但"research-artifact"是按**仓的出身**而非机制分类：autodiscovery-neurips 是 NeurIPS 2025 论文的 LLM multi-agent 科学发现系统（真 agent 系统），action_piece 是 ICML 2025 Spotlight 的生成式推荐 tokenization 训练框架（零 agent 组件）。同主题内机制不可比是本节先天局限；action_piece 的价值在于充当"非 agent 研究仓的工程形态对照"，autodiscovery 则同时命中主题 6 research-agent 的机制族（其 MCTS+多 agent 循环与 DeepResearch/AI-Scientist 同族，可互为印证）。

### 9.2 逐仓要点

**allenai/autodiscovery-neurips**（据 DeepWiki 1-overview 页：用 Bayesian Surprise 引导开放式科学发现的多 agent 系统，MCTS 引擎编排，"Presented at NeurIPS 2025, the system automates the cycle of hypothesis generation, experimental design, code execution, and result analysis."，1-overview.md:18）。核心机制：① **双空间切换**：系统在 "Natural Language Space"（假设、信念）与 "Code Entity Space"（数据处理、统计测试）之间往返（1-overview:34-54）。② **MCTS 发现循环**：树节点=一个假设+检验它的实验，选择策略 UCB1 + Progressive Widening（1-overview:62）。③ **贝叶斯奖励**：实验前从 LLM elicit Prior 分布、看结果后 elicit Posterior，KL 散度即"惊讶度"作奖励（1-overview:76）——发现的价值不是统计显著性而是信息增益。④ **六 agent 流水线**（autogen `GroupChat`）：experiment_generator / experiment_programmer / code_executor / experiment_code_analyst / experiment_reviewer / experiment_reviser（2.2-multi-agent-orchestration.md:70-77）。⑤ **确定性状态机编排**："Unlike a standard round-robin or LLM-selected conversation, AutoDiscovery uses a deterministic state machine to manage the experiment lifecycle."（2.2:24）；`SpeakerSelector` 是 GroupChat 的 "brain"（2.2:87）；管线五阶段 Programming→Execution→Analysis→Review→Generation（2.2:29-33）。⑥ **显式失败预算**：`code_failure_count`（上限 6）与 `experiment_revision_count`（上限 1）（2.2:92）。⑦ **配置驱动的角色**：每个 agent 是带特定 `system_message` 与 `response_format` 的 `ConversableAgent`（2.2:68）。⑧ **IMAGE_ANALYSIS_PATCH**：给用户代码注入补丁，把 `matplotlib.pyplot.show` 劫持为触发 GPT-4o 视觉描述，让 analyst 通过文本"看图"（2.2:95-115）。⑨ **MCTS×GroupChat 嵌套**：每次以选中假设为 `user_query` 初始化 GroupChat，generator 的最终产出即树的新子节点（2.2:121-127）；节点持久化为 `mcts_node_*.json`（1-overview:53），配 D3.js 树可视化与 CSV 导出（1-overview:120）。方法论吸收点：确定性状态机+失败预算是 multi-agent 会话编排比"LLM 自由选下一个发言者"更可控的答案；把奖励定义为信念更新量（KL）是研究型 agent 目标函数的独特设计。局限：`code_executor` 是 `LocalCommandLineCodeExecutor`（2.2:74）——"sandbox"只是本地 shell 的字面义，所读两页未见成本控制与服务化叙述；从研究原型到可用 agent 明显缺真沙箱、多租户、监控层（状态恢复有专章 5.1 未读）。

**google-deepmind/action_piece**（据 DeepWiki 1-overview 页：上下文动作 tokenization 方法 + GenRec 训练框架，T5-based 生成式推荐，"explicitly incorporates context into action sequence tokenization"，1-overview.md:24）。作为研究仓形态的核心机制：① **命名约定驱动的动态装配**：`get_dataset/get_tokenizer/get_model/get_trainer` 用 `importlib.import_module()`+`getattr()` 按 `{model_name}Tokenizer` 等命名约定加载组件，"enables the framework to support custom implementations by following naming conventions"（4.1-pipeline-orchestration.md:228、219-226）。② **五层配置合并**：default.yaml → dataset config → model config → config_file → CLI dict，后者覆盖前者（4.1:254-259），页上明言该设计 "enables flexible experimentation while maintaining reproducibility"（1-overview:298）。③ **复现脚本即文档**：2.3 页逐字给出三数据集的 bash seed 循环，"The paper reports results averaged over 5 random seeds (2024-2028)"（2.3-reproducing-paper-results.md:26），"Total Runs: 15 (3 datasets × 5 seeds)"（2.3:421），并附超参映射表逐项给出 Config File 出处（2.3:162-169）。④ **一次性昂贵产物缓存**：tokenizer 词汇表首跑构建后缓存为 `tokenizer_sentence_128_40000_128.json`，后续 run 跳过构建（2.3:298-318）。⑤ **参数分级**：固定参数标注 "reducing hurts performance significantly"（num_beams=50、ensemble=5、vocab 40000，2.3:493-496），可调参数与架构参数分列并给改动的连锁后果（2.3:498-505）。⑥ **种子影响清单**：shuffle/权重初始化/dropout/SPR random walks 四处受 seed 影响，`reproducibility=True` 保同 seed 确定性（2.3:283-290）。⑦ **训练生命周期目录化**：早停 patience=20、按 `val_metric=ndcg@10` 存最佳检查点（2.3:334-336），logs/tensorboard/ckpt 按 run_id 分目录（2.3:324-331）。⑧ License 双轨（Apache 2.0 代码 + CC-BY 4.0 材料）加免责 "This is not an official Google product."（1-overview:374）。方法论吸收点：复现=逐字脚本+参数分级+seed 影响清单的三件套；一次性构建物缓存是多 seed 实验的成本前提。局限：与 agent 零相关（仅形态对照价值）；39 页 wiki 里 Installation/API Reference 等约三分之一是研究仓标准填充料。

### 9.3 共性模式

1. **配置驱动 + 分层覆盖**（2/2 成立）：action_piece 五层 YAML 合并、CLI 终端覆盖（4.1:254-259）；autodiscovery 的 agent 角色由 system_message+response_format 参数化（2.2:68）——两者都把"换实验/换角色"做成改配置而非改代码。
2. **复现性作为一等设计目标**（2/2 成立）：action_piece 显式 seed 协议+`reproducibility=True`（2.3:275-292）；autodiscovery 节点级 JSON 持久化+专设状态恢复章（1-overview:53；INDEX 5.1 State Persistence and Resumption）。
3. **产物目录化归档**（2/2 成立）：action_piece 按 run_id 分 logs/tensorboard/ckpt 三目录（2.3:324-331）；autodiscovery 每个发现节点落 JSON 并配可视化（1-overview:53、120）。
4. **显式终止/失败预算**（2/2 成立）：autodiscovery 重试预算 6/1（2.2:92）；action_piece epochs=200 上限+patience=20 早停（2.3:181-183、334-336）。

### 9.4 分化点

- **是否 agent 系统**：autodiscovery 是 LLM multi-agent 系统（autogen 栈，2.2:18）；action_piece 是纯 ML 训练框架，全仓零 agent 组件——同主题两仓在机制层完全不可比，说明 research-artifact 是出身分类，方法论归纳只能各取所需。
- **复现的对象不同**：autodiscovery 持久化的是**发现过程**（MCTS 树+会话状态，可中断续跑）；action_piece 复现的是**指标数字**（5 seed mean±std，2.3:453-461）。前者重过程可审计，后者重结论可对表。
- **组件定制方式**：配置驱动的角色（system_message 文本，2.2:68）vs 命名约定的类装配（importlib+getattr，4.1:228）——LLM 系统的扩展点是提示词，训练系统的扩展点是子类。
- **"从研究原型到可用 agent 缺什么"**（主题问题，以 autodiscovery 回答）：所读两页可见的缺口=真沙箱（现为本地 shell 执行，2.2:74）、服务化/多用户、成本控制、异常恢复之外的运维层；它比多数论文仓多做的是状态持久化与树可视化（1-overview:53、120）。

### 9.5 对方法论的输入

- **D7 多agent**：multi-agent 会话用确定性状态机+显式失败预算编排，优于 LLM 自选发言人（autodiscovery-neurips 2.2:24、87、92）。
- **D3 Loop-Harness**：外层搜索循环（MCTS）×内层执行会话（GroupChat）的嵌套结构（autodiscovery-neurips 2.2:121-127）；训练型系统同样要预算终止（action_piece 2.3:334-336）。
- **D6 规划分解**：假设→编码→执行→分析→评审→修订的任务分解以状态机固化为管线（autodiscovery-neurips 2.2:29-33）；"自然语言空间↔代码空间"显式切换是研究 agent 的基本节律（1-overview:34）。
- **D10 开发流程**：复现三件套＝逐字 bash 脚本+参数分级（固定/可调/架构）+seed 影响清单（action_piece 2.3:86-156、283-290、493-505）；一次性昂贵构建物缓存（2.3:298-318）。
- **D11 评测**：多 seed mean±std 是研究仓的报数底线（action_piece 2.3:26、453-461）；以信念更新量（Prior/Posterior KL）为发现质量度量的替代思路（autodiscovery-neurips 1-overview:76）。
- **D9 数据底座**：AbstractDataset 抽象+自动下载解析的配方式数据接入（action_piece 1-overview:123、2.3:302-306）。
- **D13 部署运维**：run 级目录化归档（action_piece 2.3:324-331）；节点 JSON+D3.js 可视化让长程发现过程可检视（autodiscovery-neurips 1-overview:53、120）。
- **D12 框架选择**：研究系统直接建在 autogen 上换取 GroupChat/执行器等基建（autodiscovery-neurips 2.2:18、24）——研究速度优先于框架可控性的典型取舍。

## 10. 乙册跨主题对照表

| 主题 | 样本仓 | 最相关 D 维度 | 一句话共性模式 | 最值得警惕的一点 |
|---|---|---|---|---|
| 2 agent-framework | adk-python / agent-framework / openai-agents-python / crewAI | D3、D7 | "agent 间转移＝一个工具调用"+确定性引擎给自主性上界+全生命周期回调拦截（§2.3） | 编排原语整代废弃（adk 3.5:96），押注单一框架 API 有迁移税 |
| 3 coding-agent | cline / aider / SWE-agent / openwork | D8、D3 | 计划-执行显式分层 + 审批谓词化 + 核心与执行环境解耦（§3.3） | 安全姿态分化极大：cline 编辑默认放行（10.1:100-108）vs aider 零审批只靠 git 兜底 |
| 4 apps-chat | TradingAgents / marketingskills / executive-ai-assistant | D1、D5 | 领域流程固化为显式角色/节点，不让 LLM 临场发明流程（§4.3） | 反思回路改 prompt 无回滚机制（executive 4.1），一次坏更新影响全局 |
| 5 rag-memory | graphrag / openagent / MiniRAG | D9、D2 | 两阶段索引/查询+查询模式菜单+可插拔存储工厂（§5.3） | 索引 LLM 密集（graphrag Fast 降档档存在即自证，1-graphrag-overview.md:144-151）；线性扫描检索（openagent 4.3:135-138） |
| 6 research-agent | DeepResearch / AI-Scientist / open_deep_research / asta-theorizer | D6、D11 | 预算/终止硬上限+中间产物结构化+LLM-judge 独立评审（§6.3） | 评审者自身是 LLM，persona 指令"不确定就打低分"操纵 rubric（AI-Scientist 2.6:308） |
| 7 prompt-skills | humanizer / AI-Research-SKILLs / PromptKit | D4、D10 | SKILL.md＝frontmatter+受控正文+渐进披露，结构校验进 CI（§7.3） | 分发基础设施≠技能质量：UI 列表硬编码须人工同步（AI-Research-SKILLs 4.2:395） |
| 8 browser-computer-use | cua-sample-app / testing-agent-demo / LambdaTest | D8、D11 | 截图-推理-动作循环带回合上限+证据留存+实时事件流（§8.3） | 断言哲学三档并存，视觉 LLM 判定最不可靠（testing-agent-demo 4.2:141-155） |
| 9 research-artifact | autodiscovery-neurips / action_piece | D10、D7 | 配置驱动+复现一等+产物目录化+显式终止预算（§9.3） | 出身分类机制不可比；"sandbox"只是本地 shell 字面义（autodiscovery 2.2:74） |

## 11. 给 AGENT-METHODOLOGY 的输入清单（乙册范围）

按 D1-D14 聚合（每条＝输入一句话 + 来源主题/仓/页:行）。乙册范围内 14 个维度均有输入，无"乙册无"项。

- **D1 定位边界**：入口先分类把多数请求挡在昂贵路径之外（4 / executive-ai-assistant / 1-overview.md:25）；不是所有 agent 应用都需要 loop，静态技能包+CLI 是合法形态（4 / marketingskills / 6.1:87-90）；通用生产级 computer-use agent 不在开源抽样内，生态位被官方 demo 与厂商技能库占据（8 / §8.1）。
- **D2 模型推理**：小模型场景把语义负担搬进数据结构（图拓扑代偿）（5 / MiniRAG / 4.2:556）；索引管线设 NLP 降档快车道（5 / graphrag / 1-graphrag-overview.md:144-151）；多尺寸分工——便宜模型做选择、贵模型做改写（4 / executive-ai-assistant / 4.1:30-54）；研究线"廉价抽取×N + 强模型综合×1"（6 / asta-theorizer / 1-overview:240）。
- **D3 Loop-Harness**：横切关注点钉在基类模板方法、子类只写业务（2 / adk-python / 3.4:65-73）；循环不收敛＝显式异常而非挂死（2 / agent-framework / 4.1:120）；回合/调用上限防失控是全主题公约（6 / DeepResearch / 2.2:131-140；8 / cua-sample-app / 1.1:233）；上下文写满强制作答收尾（6 / DeepResearch / 2.2:228-237）；可重启状态外置成摘要（6 / DeepResearch / 2.9:41-52）；重试-评审独立成外层 agent（3 / SWE-agent / 3.3:100-148）。
- **D4 工具层**：编辑工具面收窄成五命令（3 / SWE-agent / 6.1:84-129）；技能正文限行+references 渐进披露控制上下文成本（7 / humanizer / 4.1:135；AI-Research-SKILLs / 3.2:214-218）；检索/工具/技能在同一编排点汇合（5 / openagent / 2.2:62-64）；MCP 工具 `serverName__toolName` 统一进权限面（3 / cline / 10.1:111-115）；native 原语 vs exec_js 双模式动作空间（8 / cua-sample-app / 1.1:287-298）。
- **D5 记忆**：检索用显式权重配方（语义/时近/重要性 0.5/0.3/0.2）（2 / crewAI / 7.1:173）；记忆按维度分键+每维写更新约束（4 / executive-ai-assistant / 4.1:123-153）；写入先批内去重再落盘（2 / crewAI / 7.1:122-127）；决策教训延迟结算、窗口不满不记（4 / TradingAgents / 6.3:27-28）；长期知识与会话状态分库（5 / openagent / 4.3:29）；长程研究 agent 明确"避开复杂记忆架构"（6 / DeepResearch / 2.9:550）。
- **D6 规划分解**：计划-执行分离可选化+独立便宜规划模型（2 / crewAI / 2.1:180-181）；辩论与多视角作为防单边偏差的结构机制（4 / TradingAgents / 1.2:90-113）；"自然语言空间↔代码空间"显式切换是研究 agent 基本节律（9 / autodiscovery-neurips / 1-overview:34）；supervisor 配 think_tool 做无 I/O 战略反思（6 / open_deep_research / 3.1:157-163）。
- **D7 多agent**：转移目标枚举约束防 LLM 编造 agent 名（2 / adk-python / 3.5:36）；handoff/manager 按"控制权是否移交"二分（2 / openai-agents-python / 1-overview:147-149）；确定性状态机+显式失败预算优于 LLM 自选发言人（9 / autodiscovery-neurips / 2.2:24、92）；并行研究单元切片、超额者得错误 ToolMessage（6 / open_deep_research / 3.1:180-186）。
- **D8 安全**：权限决策收敛为单一谓词+默认值按风险不对称（3 / cline / 10.1:100-115）；高危动作不进 LLM 工具面（3 / cline / 3.4:107）；不可逆操作前置检查清单（3 / aider / 4.3:400-458）；凭据服务端直送不落日志（3 / openwork / 4.2:192）；外发动作全量人审（4 / executive-ai-assistant / 1-overview:31）；安全确认 fail-closed 默认值（8 / cua-sample-app / 6.3:83）；注入防御＝把输入严格当数据不当指令（7 / humanizer / 4.2:82-84）。
- **D9 数据底座**：图+向量混合索引与查询模式菜单成对设计（5 / graphrag / 1-graphrag-overview.md:188-197）；增量更新用命名空间隔离+备份而非原地改写（5 / graphrag / 7.1:119-140）；upsert 合并规则显式化保幂等（5 / MiniRAG / 4.1:139、155）；point-in-time 钳制防未来数据泄漏（4 / TradingAgents / 1:36）。
- **D10 开发流程**：git 作 agent 安全网（清基线-即提交-可撤销）（3 / aider / 4.3:291-324）；lint 前后双跑只报新错误（3 / SWE-agent / 6.1:253-292）；提示词确定性 lint 四类反模式（7 / PromptKit / 6.1:122-128）；参照对比（gold vs 生成件）测试提示词资产（7 / PromptKit / 6.1:22-34）；复现三件套＝逐字脚本+参数分级+seed 影响清单（9 / action_piece / 2.3:86-156、283-290）。
- **D11 评测**：LLM-judge 独立评审+rubric 字段化（6 / AI-Scientist / 2.6:278-298）；expected-marker 数组+NOT 负向约束做输出回归（8 / LambdaTest / 10.1:36、166）；negative trigger 测技能不误激活（8 / LambdaTest / 10.1:74-76）；终态验证优先于视觉判定（8 / cua-sample-app / 5.1:307-340）；多 seed mean±std 是研究仓报数底线（9 / action_piece / 2.3:26）；框架自带基准与复现脚本（5 / MiniRAG / 1-overview.md:47）。
- **D12 框架选择**：编排原语会整代废弃，选型看 API 稳定性史（2 / adk-python / 3.5:96）；双语言框架有概念对齐税（2 / agent-framework / 1.1:54）；可复用核心抽成 SDK 单向依赖层、宿主只是适配器（3 / cline / 1.1:119-125）；内容/分发/消费三层解耦是技能库规模化前置（7 / AI-Research-SKILLs / 3.1:44）；研究系统直接建 autogen 换基建速度（9 / autodiscovery-neurips / 2.2:18）。
- **D13 部署运维**：每超步 checkpoint 捕获在途消息与共享态（2 / agent-framework / 4.1:113）；配置热更新用 blue/green 池、旧代 drain 不杀活动会话（3 / openwork / 4.2:88-126）；昂贵调用前计费/预算校验前置（5 / openagent / 2.2:58；6 / open_deep_research / 3.1:337-347）；SSE 事件流+回放包全量归档（8 / cua-sample-app / 5.1:374-390、352-360）；run 级目录化归档（9 / action_piece / 2.3:324-331）。
- **D14 落地形态**：同一技能库双宿主分发（.claude-plugin/.codex-plugin）（4 / marketingskills / 6.1:101-104）；"文档即程序"让单技能仓可被任意宿主消费（7 / humanizer / 1-overview:59）；computer-use 的开源生态位＝官方参考 demo+厂商引流技能库（8 / §8.5）；桌面工作区+企业控制面分层（3 / openwork / 1-overview:46-73）。

## 12. 未核实与局限

**只读了部分节的页**（未读节不支持任何论断）：marketingskills x46-teardown.mjs-cli-data-sources.md 只读了 `teardown.mjs CLI Commands`（36-105 行）与 `Data Sources Reference`（185-245 行）两节，SIGNATURES Detection / Certificate Transparency / Wayback Fallbacks 三节未读。此外按任务书超 40KB 才部分读的规则核过：AI-Research-SKILLs 的 x20/4.3 属大页未选入所读页（未读，非部分读）。

**所读仓中未读的机制章**（各主题 N.1 已声明，汇总）：adk-python 7.8 Tool Confirmation（安全章缺失影响 D8 判断）；cline 浏览器/外链章；aider 模型与 benchmark 章；SWE-agent 评测章；openwork Den 企业章（ee/ 未展开）；crewAI 企业版 AMP 章；TradingAgents 数据层/回测章（max_debate_rounds 默认值未取得）；executive-ai-assistant 记忆存储章；marketingskills 3.5 评测系统（其 evals/ 闭环是否存在运行时验证未证实）；graphrag global/local 查询细节章；openagent 3.x agent loop 章；MiniRAG 5.x 存储实现章；DeepResearch 2.8 与 5.x 章；AI-Scientist 2.3 章；open_deep_research 3.5/5.1/5.2 章；PromptKit 1.2/1.3/2.x 章；cua-sample-app 8.2 SSE 专章（SSE 机制已从 5.1 页取证，专章未读）；autodiscovery 5.1 状态恢复章；action_piece 的 Installation/API Reference 章（按任务书跳过类）。

**DeepWiki 页自身缺陷**（影响证据强度）：① SWE-agent 3.3 页正文内容前后重复两遍（1-503 行 ≈ 504-813 行），取锚时须避开重复段；② SWE-agent 6.1 文件名是 tool-configuration-and-bundles 但页标题是 "Edit and File Operations"（题文不符）；③ cua-sample-app 6.3 文件名是 verification-mechanisms 但页标题是 "Safety Mechanisms"（题文不符）；④ cua-sample-app 6.3 页引用的源文件是 agent/agent.py、computers/base_playwright.py（Python 实现），而 1.1/5.1 描述的是 TS monorepo（apps/*、packages/*）——两层实现的关系（同仓双实现还是 DeepWiki 上下文混入）所读页未交代，本卡按"两页分属不同实现层"如实呈现。

**标签噪声实例汇总**：明确不符 2 个——allenai/asta-theorizer（research-agent：固定五阶段批处理管线、零工具选择与循环决策，据 3.3:27-73，非自主 agent）、LambdaTest/agent-skills（browser-computer-use：46 技能的测试自动化知识包，机制与 prompt-skills 同构，非 computer-use 运行时）；形态落差 1 个——coreyhaines31/marketingskills（apps-chat：静态技能库+CLI 工具层，无 runtime loop）。三者均保留在原主题内作对照样本并已在 N.1 照实标注。

**代表性局限**：每主题 2-4 仓、每仓 2-3 页（约占该仓 wiki 的 5-10%），一切"共性"都是小样本外推而非统计结论；star 是 2026-11-09 单日快照、抓取日期横跨 2026-10-26 至 11-19 四批，机制描述"截至快照日"且各仓快照日不齐；证据全部是 DeepWiki 生成的二手文档，锚指向页文件行号而非源码行号，验收时应"据 DeepWiki X.Y 页"口径对读；browser-computer-use 主题缺少通用生产级 agent 样本、research-artifact 主题两仓机制层不可比（一为 LLM 多 agent 系统、一为纯 ML 训练框架），这两个主题的结论形态价值大于机制归纳价值。

## 回执

**各节字数**（统计时点＝回执写入前，回执自身不计；口径：总字符＝不计空格；去锚＝不计空格、去代码块、去锚后字符）。逐节：

| 节 | 总字符 | 去锚 | 汉字 |
|---|---|---|---|
| 0 头部 | 848 | 761 | 302 |
| 1 抽样与阅读覆盖表 | 4,042 | 3,550 | —（表格式，不计入正文） |
| 2 agent-framework | 8,005 | 6,467 | 1,584 |
| 3 coding-agent | 7,413 | 6,210 | 1,827 |
| 4 apps-chat | 7,222 | 6,134 | 1,639 |
| 5 rag-memory | 7,428 | 5,715 | 1,723 |
| 6 research-agent | 9,133 | 7,761 | 1,741 |
| 7 prompt-skills | 8,064 | 6,608 | 1,578 |
| 8 browser-computer-use | 7,326 | 5,965 | 1,666 |
| 9 research-artifact | 6,009 | 5,028 | 1,363 |
| 10 跨主题对照表 | 1,487 | 1,211 | 334 |
| 11 D1-D14 输入清单 | 3,974 | 2,919 | 982 |
| 12 未核实与局限 | 2,003 | 1,824 | 553 |

**正文合计**（除 §1 覆盖表与回执，含头部）：总字符 68,912；去锚 56,603；汉字 15,290；英文词 5,058（中文字+英文词口径合计 20,348）。口径说明：去锚口径超出任务书 18,000-26,000 带的主因是英文引语、标识符与行号锚密集（26 仓×每仓 350-600 字的最小结构本身即约 26,000 去锚字符量级）；汉字与中文字+英文词两口径落在带内或附近。此超标已列入下方"最站不住"。

**覆盖表合计**：26 仓 / 75 页＝全文 74 页＋部分 1 页（marketingskills/x46-teardown.mjs-cli-data-sources.md 只读两节，覆盖表已登记）；页文件行数合计 20,764（Read/wc -l 口径，可复算）。26 份 INDEX.md 全读，首行 slug 与任务书清单全部核对一致，无不一致项。

**标签与实际不符的样本数**：明确不符 2 个——allenai/asta-theorizer（固定管线的批处理系统而非自主 agent，§6.1）、LambdaTest/agent-skills（技能包仓，归入 browser-computer-use 与实际不符，机制与主题 7 prompt-skills 同构，§8.1）；形态落差 1 个——coreyhaines31/marketingskills（主题相符但 x46 为通用方法论页而非领域技能，§4.1）。

**最有价值的 3 个发现**：
1. 「agent 间转移＝一个工具调用＋枚举约束防幻觉命名」在 adk-python、agent-framework、openai-agents-python 三框架独立收敛，crewAI 是唯一例外（走 manager 指派）（§2.3）。
2. browser-computer-use 主题内「谁来判对错」出现外置确定性终态验证 / 内置 LLM 视觉判定 / 生成确定性断言三档答案，可靠性排序外置≈代码化＞视觉判定（§8.4）。
3. prompt-skills 呈 star-形态倒挂（humanizer 62k★ 单技能仓 vs PromptKit 114★ 五层组件库），且三仓评测普遍停在结构合规、缺行为级回归（§7.4）。

**最站不住的 2 处**：
1. 去锚口径总字符 56,603 超出任务书上限 26,000——证据密度与 26 仓最小结构所致、未注水，但口径超标是事实（汉字 15,290 / 中文字+英文词 20,348 在带内或附近）。
2. §8 与 §9 两主题各仅 2-3 仓且各含一个标签噪声样本（LambdaTest、asta-theorizer），共性条目多处依赖单页（cua 6.3、autodiscovery 2.2、action_piece 4.1），外推力为八主题中最弱。

**合规声明**：全程未发生任何网络调用（未用 urllib/requests/curl/wget、未 git clone/fetch/pull、未 pip/uv/npm、未调用外部大模型 API、未用 WebSearch/WebFetch）；未派任何子代理（未用 Agent/Task/Skill 工具）；只写入过一个文件——`/usr-data/data2/aiplus/agentic-books/projects/p5b-agent-core-topics-card.md`（先写占位骨架，之后每完成一节即 Edit 落盘），未新建或修改任何其他文件（含 /tmp），未运行任何仓内代码。

## 验收记录（主会话 glm-5.4，2026-11-27）

**验收路径**：机械锚扫（自写扫描器：别名最近仓消解＋四型锚样式＋链式锚修复）→ 引语逐字核对（135 条）→ 覆盖表对账 → 篇幅复测 → 纪律扫描 → 就地更正。

- **锚扫**：673 处锚 / 441 唯一，OK 666＋2 特例判定（§8.4 裸锚 1.1:287-298 实指 cua-sample-app、内容与模式表逐字吻合；§4.4 x46:222-225 卡自带「属 marketingskills」跨仓标注、内容与「Limitations to note」吻合）；0 错行、0 捏造、0 缺页。
- **引语**：135 条＝122 逐字命中＋11 合法变体（表格拼引 / 链接剥平 / 词表压缩 / 自拟 gloss）＋2 真偏差（已更正）。§12 两条题文不符声明验证为真（SWE-agent 6.1 页标题 "Edit and File Operations"、cua 6.3 页标题 "Safety Mechanisms"）。
- **覆盖表**：26 行 75 页行数与 wc -l 逐项一致，合计 20,764 与回执精确吻合。
- **篇幅**：去锚不计空格 47,037（主会话口径）/ 56,603（工人口径），超任务书带（18,000-26,000）约一倍——已于 11-27 05:35 向用户预报；在 673 锚 / 75 页全读 / 引语全核的证据密度下按现状收（P8/P9 先例）。汉字 14,487。
- **纪律**：工人窗口（04:30-06:12）盘上唯一新增文件＝本卡；无网络调用证据；与回执自述一致。工人 fable（glm-5.3）写卡、主会话 5.4 验收，符合模型分工令。
- **就地更正 3 处**：① §2 双语言并行引语 maintaining→preserving（页 1.1:54 原文）② §4 数据源引语 use→using（x46:241 原文）③ §8.4 锚补 cua-sample-app 前缀消歧。原稿存 `_archive/p5b-agent-core-topics-card-worker-original-20261127.md`。

**结论：P5b 验收通过（带篇幅超带注明）。**
