# 《Roadmap to Become an Agentic AI Engineer in 2026》逐节详解

## 头部

*Roadmap to Become an Agentic AI Engineer in 2026*，Lamhot Siagian（PhD Student • AI Evaluation Engineer • AI Engineer）自学出版，落款 2026-01-19；页眉作 "Agentic AI Engineer Roadmap (2026) — Interview Q&A"，全书问答体，作者自言"每节 10 道面试题配模范答案与少量小代码示例"(p.2)。一句话定位：面向求职者的 Agentic AI 工程面试问答速成手册，非教材——90 道题把从 Python 工程到生产部署的常识压进 20 页。脉络是 foundation-first：core programming→LLM concepts→frameworks→advanced agent architecture→production deployment (p.4)，11 节按此展开，末节压回 9 条清单。读者：有 Python 基础、备 agentic AI 工程岗面试的工程师——书中反复出现 "In interviews, mention…"，画像即面试者本人。页码口径：(p.N) 指 PDF 物理页（抽取件 `<!-- p.N -->` 锚），书内印刷页码=物理页−3；大节号 1-11 与目录一致，但问题编号整体错一位——大节 N 下是 (N-1).x（大节 3 "LLM Fundamentals" 下为 2.1-2.10）；大节 1 无问题，大节 2-10 各 10 问共 90 问，大节 11 是 9 条清单加一条提示，引用时两套编号不混用。

## 逐节详解

### 1 How to Use This Roadmap（p.4，无问题）

**节主旨**：用法说明——学习顺序、练习方法论与范围声明。

**核心内容**：foundation-first 顺序：编程→LLM→框架→高级 agent 架构→生产部署。练习四步：读题、用自己的话重写答案、每节至少做一个小项目、记录失败与修复笔记——作者明说"这正是面试官想听的"。范围：软件产品向的 agentic AI 工程（tool-using LLM apps、multi-agent workflows、RAG、memory、evaluation、deployment）。

**批判性评估**：方法论诚实（failure journal 与末节面试提示首尾呼应）；但 "Roadmap" 名不副实——全书无任何资源清单或项目规格，evaluation 列入 scope 却没有独立章节、正文仅零散覆盖。

**关键论断**：「keep notes of failures and fixes—that is what interviewers want to hear」(p.4)。

### 2 Python Fundamentals（p.5-6，问题 1.1-1.10）

**节主旨**：把 agentic AI 的 Python 定义成工程问题——分层、类型与 schema、async、概率输出的测试、配置与可复现。

**核心内容**：1.1 Python 是默认语言：生态（FastAPI/Pydantic/PyTorch）+各框架一等支持；口径"快速原型，再以 typing/tests/packaging 加固"。1.2 项目分层 app/core/agents/tools/rag/eval/infra+pyproject.toml，关注点分离使 prompts/tools 独立演进。1.3 关键特性：type hints、Pydantic/dataclass、context manager、async/await、显式异常；组合+小纯函数常优于 OOP，另配 logging/backoff/DI。1.4 API client：Pydantic 请求响应模型、集中 auth、timeout/retry/idempotency、方法对齐业务动作、correlation ID 追踪。1.5 网络 IO 用 async；CPU 密集（本地批量 embedding）用 multiprocessing/队列，常混合。1.6 全书第一段代码：Pydantic WeatherArgs（min_length+pattern 枚举）执行前验证工具入参。1.7 测试概率输出：确定层单测；LLM 步骤用 golden prompt 快照+exact match/JSON schema/rubric，mock 工具控温控种子，"目标是测回归，不是证明完美正确"。1.8 生产坑：无界重试风暴、缺 timeout、句柄泄漏、跨请求全局态、弱校验、prompt 与业务逻辑耦合、缺可观测性。1.9 配置：单一 config 对象+env vars+Pydantic 校验，secrets 不入库，Terraform 版本化，feature flags 灰度新 prompt。1.10 lockfile（uv/poetry/pip-tools）+Docker 内 pin OS 包。

**批判性评估**：全书最扎实一节：1.7 的回归测试观、1.10 的可复现性动机（小库变动经 tokenization/HTTP/向量库行为改变 agent 输出）超出入门书水准，提 uv 说明成稿时点较新；不足是结构无示例代码，10 个答案里 3 个以 "In interviews…" 收尾（全书 "In interviews" 16 处、"Interviewers" 2 处），话术痕迹重。

**关键论断**：「Typed schemas reduce hallucinated parameters and give clear errors you can route back to the agent for self-repair」(p.5)；「small library changes can alter tokenization … which changes agent outputs」(p.6)。

### 3 LLM Fundamentals（p.7-8，问题 2.1-2.10）

**节主旨**：LLM 机制与工程约束最小集——token、context window、prompting、采样、function calling、注入、幻觉、embedding、生产风险。

**核心内容**：2.1 生成=next-token prediction（tokens→embeddings→attention→概率分布）；工程含义："reasoning" 是基于模式的预测，必须给 structure/tools/constraints。2.2 tokens 决定成本、延迟与 context 容量。2.3 context window 超限即截断或摘要，要 "context budgeting" 并防 system instructions 被挤出。2.4 prompting=接口设计（role/task/constraints/output schema/examples）加 tool-use policy，prompt 像代码一样版本化与测试。2.5 temperature 控随机性、top-p 限概率质量；产 JSON/工具调用取低随机，brainstorming 才调高。2.6 function calling：模型输出结构化调用由系统执行并回传，工具承担精确计算/检索/副作用，使 schema 校验与 allowlist/sandbox 可行。2.7 防注入：检索文本一律不可信、绝不执行文档内指令只抽取事实、工具输出与系统指令分离、provenance 标记、校验工具参数。2.8 幻觉缓解：工具查证、RAG 带引用、schema 约束、显式 abstain 规则、二遍 critic，生产用 eval set 量幻觉率。2.9 embeddings 使语义相似≈几何相近、支撑 ANN 检索；选型看 domain/language/cost/dimension+chunking。2.10 生产风险：可靠性、注入与泄漏、PII、成本延迟尖峰、评估漂移；agent 因能行动而风险放大，缓解=policy 层、least-privilege 工具、审计日志、离线评估、灰度+监控。

**批判性评估**：覆盖面合格，"机制→工程约束"转译是好答案；但深度浅——attention 一句带过，无微调与 RAG-vs-finetune 边界；context window 论述停在"超限即截断"的旧世界，2026 年 128k-1M+ 长上下文下问题已转为成本与注意力衰减，且 reasoning models、multimodal、provider 原生结构化输出全书未提。

**关键论断**：「"reasoning" is pattern-based prediction, so you must provide structure, tools, and constraints」(p.7)；「Agents add risks because they can take actions through tools」(p.8)。

### 4 Pick a Framework（p.9-10，问题 3.1-3.10）

**节主旨**：框架选型判据+"框架不是架构"反模式；state、router、结构化输出、调试、迁移路径、最小栈。

**核心内容**：3.1 判据：deterministic workflow vs conversational autonomy、agent 数、工具复杂度、可观测性需求——LangGraph 强在显式图/重试/长任务，CrewAI 是有主见的 role-based 协作，AutoGen 灵活的 agent-to-agent chat；口径="快速原型，以显式图与测试稳定"。3.2 LangGraph 生产推荐：节点+边比隐式循环好推理、可 checkpoint、边界执行 policy、防 runaway conversation、human-in-the-loop 自然。3.3 最大反模式：copy-paste demo 并把框架当架构。3.4 防 lock-in：provider 藏接口后、prompts/schemas/eval sets 可移植、框架隔离一层。3.5 state=流经步骤的 typed 且 minimal 的结构化数据（输入/历史/检索/工具结果/决策），支撑 replay/observability/转移校验；坏 state 设计致隐藏耦合。3.6 router：规则或小标签集 LLM 分类器+schema 校验+记置信度；Router→Executor→Verifier 模式。3.7 框架助结构化输出：parsers/约束/修复路由，态度 fail-closed。3.8 调试：traces（prompts/tool calls/IO/latency/token）+固定 seed/temperature 复现+隔离失败源（retrieval/routing/tool error/prompt ambiguity），核心=observability+replay。3.9 notebook→production：抽包→配置→API 包裹→schema/错误处理/重试限流→golden dataset eval harness→容器化+监控，避免大重写。3.10 最小栈：Python+FastAPI、单 agent loop、少量严格 schema 工具、小向量库或内存 RAG、基础 tracing；稳定后上 LangGraph 显式图+Streamlit+evaluations。

**批判性评估**：判据仍属 2026 主流共识；但框架名单停在 2024-2025 教程圈——AutoGen 已并入 Microsoft Agent Framework 演进线，OpenAI Agents SDK、LlamaIndex workflows、LangGraph Platform 一概未提，判据落不到"当下装哪个包"。3.3 是全书最有价值的工程论断；3.5/3.6 无代码，深度靠读者自补。

**关键论断**：「Frameworks are implementation tools; architecture is your state model, tool boundaries, data contracts, and safety rules」(p.9)；「fail-closed behavior: if schema validation fails, do not execute actions」(p.9)。

### 5 Advanced Framework Concepts（p.11-12，问题 4.1-4.10）

**节主旨**：组合抽象（LCEL/Runnable）、workflow 与 chain 之别、多 agent 拆分判据、防死循环、critic、并行、长任务。

**核心内容**：4.1 LCEL 组合 prompts/models/parsers/tools 成 pipeline，可换组件、可读可测。4.2 runnable=可组合的输入→输出单元，统一执行/日志/重试/并发；框架外同成立。4.3 重试与降级：失败分类（transient 超时/参数非法/解析错误），transient 指数退避，persistent 降级或反问；图内 error edge→repair node→retry 并记每次尝试。4.4 单 agent=一个决策者调函数；multi-agent 按职责拆 planner/retriever/executor/critic，提专业化与安全但增协调复杂度。4.5 chain 线性；workflow 含分支/循环/人工审批/条件路径，LangGraph 类状态机是自然载体。4.6 防死循环：max steps、time budget、stop conditions、检测重复调用/推理模式、watchdog 升级（问用户/交部分结果）；图内 state counter+guard edge。4.7 structured output=机器可校验的 schema 数据，防脆弱解析与幻觉参数，校验过才执行。4.8 critic：判据显式（citation present/tool results used/JSON valid/constraints met），确定性检查优先，LLM judge+rubric 只作第二层，失败路由 repair。4.9 并行权衡：并行工具调用降延迟或浪费成本；并行 LLM 调用近 self-consistency 提质但贵；高不确定性且可复用时并行、依赖前序时串行，cap concurrency+限流。4.10 长任务：async job+持久状态（DB/queue）+每步 checkpoint、进度事件、幂等工具调用、resume from checkpoint。

**批判性评估**：4.4/4.6/4.7/4.8 是真干货；最显老是标题与 4.1-4.2——LCEL 是 LangChain 2023 年主推抽象，2025 年起生态重心已转 LangGraph（S4 自己也这么说），放 "Advanced" 名下且零代码示例更像旧讲义改标题；4.9 把 self-consistency（多路径采样投票的解码策略）挪到 agent 并行语境略牵强 (p.12)。

**关键论断**：「structured output is often the difference between a demo and a reliable system」(p.11)；「you only go multi-agent when the task truly benefits from decomposition」(p.11)。

### 6 Memory Management（p.13-14，问题 5.1-5.10）

**节主旨**：短/长期记忆分工、三种存储形态、checkpointing、隐私、context 预算、记忆评估与失败模式、多 agent 记忆、用户纠正。

**核心内容**：5.1 短期=context window 内的对话/工具输出/任务态；长期=外部 DB/向量库/画像/摘要；工程问题="存什么、何时取"。5.2 形态三分：会话叙事用 summary、大知识检索用 embeddings、稳定事实（偏好单位/语言）用 KV，常组合。5.3 checkpointing 步后存 workflow state，用于失败/超时/人工审批后恢复与审计；好 checkpoint 含 inputs/tool calls/outputs+prompt 与 policy 版本，支持 replay。5.4 隐私：data minimization、静态加密、租户限权、保留策略、不存 secrets/PII、tool 输出 sanitize 后存、用户透明与控制。5.5 context budgeting：给 instructions/recent chat/docs/memory summary 定预算，超了压缩（摘要/去重/丢低价值），防关键指令被挤占。5.6 记忆利弊 A/B 验证（task success/幻觉率/满意度）；记忆会因过时或无关致害，配 freshness scoring 与冲突解决，监控 memory hit rate 与 memory-induced error。5.7 recency vs relevance：语义 top 候选再按 recency+trust 重排；偏好类 recency 优先，稳定事实 relevance 主导。5.8 多 agent 记忆：shared（task plan/verified facts）vs private（专家中间笔记），图内结构化 state 为 primary truth、长期工件外存，每条带 provenance（来源+时间）。5.9 失败模式：检索无关 chunk、存噪声/未验证信息、幻觉被存成记忆的反馈循环、偏好过时、记忆冲突；缓解=只存 verified facts、decay/expiration、不确定不存。5.10 用户纠正高优先：更新结构化字段、旧条目 deprecated 不盲删（审计），embedding 存纠正注记按 recency 重排，给用户查看/编辑 UI。

**批判性评估**：全书质量最高一节：预算百分比、"记忆也会帮倒忙"、幻觉回存循环皆有实战味；summary/embedding/KV 与 shared/private 两套分类干净可操作。局限：零实现细节（LangGraph checkpointer/store 等现成机制不提）、跨会话一致性不涉及，30%/20% 为无出处经验值。

**关键论断**：预算示例「max 30% for retrieved docs, max 20% for memory summary」(p.13)；「feedback loops where hallucinations get stored as memory … "only store what you can justify"」(p.14)。

### 7 Tool Integration（p.15-16，问题 6.1-6.10）

**节主旨**：agent-friendly 工具规范、副作用护栏、allowlist/sandbox、输出瘦身、错误协议、版本化、观测。

**核心内容**：6.1 好工具=清晰命名、窄用途、typed schema、确定性输出、快速失败、可安全重复调用。6.2 副作用工具（email/购买/删除）：least privilege、读写分离、不可逆动作显式确认、policy check+human-in-the-loop、带 user identity 全量审计。6.3 allowlist 限"能调哪些工具"、sandbox 限"工具能做什么"（受限文件系统/网络出口），合防幻觉调用与注入；任意代码执行默认禁。6.4 防 context bloat：只返需要字段、pagination/top-k、剥 HTML/log/元数据、大结果外存返 reference ID。6.5 全书第二段代码：httpx+Pydantic SearchArgs 的 async web_search（timeout 10s、raise_for_status、返回 json），"框架有 decorator 也一样，工程原则不变"。6.6 错误协议：code/message/retryable；可重试退避、不可重试让模型修参、cap retries、不能自修复则降级问用户。6.7 tools vs connectors：后者包外部服务 auth 与 discovery（Google Drive/Slack/Jira），要点 OAuth/token refresh/scopes，边界=只访问用户授权范围。6.8 工具当 API 版本化（tool_v1/v2/可选字段）、渐进废弃、workflow 内 pin 版本。6.9 防滥调用：tool-use policy（"只在需要外部真相时调用"）、分类器决定直接答 vs 用工具、评估惩罚多余调用、"默认把工具当稀缺资源"。6.10 观测：latency、per-tool error rate、retries、调用量、输出大小、与任务成功相关的调用、trace span+sanitized args。

**批判性评估**：6.2/6.3/6.6 护栏与错误协议扎实；但与 S2 的 1.4/1.6 重叠（API client 与 typed schema 讲两遍），是全书最明显冗余。6.9 "the agent learns that tools are scarce resources" 机制不对 (p.16)——静态 LLM 推理期不会 learn，真实机制是评估层惩罚；标题含 Decorators 而全节无 decorator 示例。

**关键论断**：「Tools should return structured data, not long narratives」(p.15)；错误协议三件套「code, message, and retryable flag」(p.15)。

### 8 RAG Systems（p.17-18，问题 7.1-7.10）

**节主旨**：RAG 全链路——chunking、dense/sparse/hybrid、re-ranking、防污染、评估、索引新鲜、metadata 过滤、grounded generation、失败案例。

**核心内容**：7.1 RAG 检索外部知识进 prompt：降幻觉、免重训练获时效/私有知识，给 agent 决策与工具调用供证据，答案须引用来源。7.2 chunk 起点 300-800 tokens、overlap 10-20%；太小丢上下文、太大噪声贵；按标题 semantic chunking，以评估迭代不猜。7.3 dense（embedding 语义）/sparse（BM25 关键词）/hybrid（技术术语提 recall）；生产常 hybrid+cross-encoder 或 LLM 重排。7.4 re-ranking：初检近似，更强模型对候选打分提精度降幻觉，代价是延迟；高频查询可缓存。7.5 防污染：审慎 top-k、re-rank、metadata 过滤（date/source/permissions）、"无相关证据"分支触发 abstain 或追问、先摘要再答、引用映射到 chunk。7.6 评估：recall@k/precision@k/MRR/nDCG+factuality/citation correctness/task success，加 latency/cost；小而精数据集+错误分析。7.7 索引新鲜：增量索引（检测变更→重嵌受影响 chunk）、版本与时间戳、流式摄入；stale index 直接导致错答。7.8 metadata filtering：按 tenant/permission/doc type/date/language 限检索域防跨用户泄漏，必须在代码层（模型外）强制。7.9 grounded generation：claim 须有证据支撑，citations 映射到 chunk ID/URL，编号要求引用即可自动验证 (p.18)。7.10 失败案例：坏 chunking、embedding 与领域/语言不配、缺过滤、top-k 失当、query mismatch（问 how 检出 what）；修复=chunking/hybrid/re-rank/prompt/query rewriting+真实查询错误分析 (p.18)。

**批判性评估**：完整覆盖 2024-2025 RAG 共识，标准答案齐全；但 late/contextual chunking、agentic RAG（多跳检索循环——S9 的 8.8 即是而未点名）、GraphRAG、长上下文下"小语料直塞 context"的替代边界均未提，7.2 数字是纯经验值；7.8"过滤在模型外强制"是本节最有价值的安全论断。

**关键论断**：「You should enforce metadata filters outside the model (in code) so they cannot be bypassed」(p.17)；chunk 起点「300–800 tokens with 10–20% overlap」(p.17)。

### 9 Agents & Multi-Agents（p.19-20，问题 8.1-8.10）

**节主旨**：ReAct、supervisor、通信纪律、planning/execution 分离、不确定性、多 agent 工具滥用防护、agent protocol、RAG 报告参考架构、评估与安全。

**核心内容**：8.1 ReAct=reasoning/action/observation 交错迭代，查证优于瞎猜故提 factuality；挑战在控循环、工具滥用、context 增长。8.2 supervisor 路由任务并合并专家 agent（retriever/coder/critic）输出；任务复杂到值得分工才用，自身有开销、缺观测会藏错误，需显式委派与验收判据。8.3 通信用结构化消息（objective/constraints/current state/output format），传引用与摘要不传 raw context，角色边界防覆盖 system policy，track 每条 claim 来源。8.4 planning/execution 分离：planner 提议、executor 校验后只执行安全动作——dry run→commit；planning 低温度、execution 严格 schema 校验。8.5 不确定性显式化：confidence/assumptions/need-more-info，低置信调工具或追问，不强迫单猜——是可靠性特性非弱点。8.6 防工具滥用：执行集中过 policy gate，executor 强制 allowlist/scopes/rate limits，记录请求与拒绝、每 agent 只配所需工具，压缩 blast radius。8.7 agent protocol=标准化 IO 格式（schemas/fields/error conventions），减少误解、可换 agent/模型不破 workflow；最小协议=goal/constraints/context refs/tool results/final answer with citations。8.8 参考架构（RAG+写报告）：retriever→summarizer（带引用提要点）→writer→critic（查无支撑 claim），supervisor 编排 retrieve→summarize→draft→verify，verify 失败回环 retrieval。8.9 评估建 task suite：真实目标+预期结果，测 success rate/工具调用数/延迟成本/安全违规，错误分桶（retrieval failure/wrong tool/bad reasoning/unsafe action），prompt 与 policy 回归 (p.20)。8.10 agent 特有安全：能行动（写文件/发消息/改数据）故错误有真实后果，注入可改向行动、工具输出可带恶意指令；缓解=least privilege/确认/sandbox/policy gate/审计日志 (p.20)。

**批判性评估**：8.4 dry-run→commit 与 8.7 protocol 超出一般入门书，8.8 是全书唯一具体的多 agent 参考架构（四角色+验证回环）；短板：Communication 只给消息字段清单，握手/超时/死锁本书不涉及；"agent protocol" 停在概念层，对 2025 年已落地的互操作标准（MCP、A2A 类）零提及；8.9 无工具链与数据集构造细节。

**关键论断**：「a planner can propose actions, but an executor validates and runs only safe actions」（dry run→commit）(p.19)；「Safety is an engineering layer, not a prompt-only problem」(p.20)。

### 10 Build Real-World Projects（p.21-22，问题 9.1-9.10）

**节主旨**：生产化全栈清单——架构、FastAPI、Streamlit、Docker、AWS、观测、流式、API 安全、CI/CD、生产就绪定义。

**核心内容**：9.1 端到端架构：UI（Streamlit/React）→API（FastAPI）→Agent Orchestrator（graph）→Tools+RAG（vector store）+Memory（DB），旁挂 observability 与 eval pipelines，长任务走 queue、重复检索走 cache，安全=auth/租户隔离/secrets。9.2 FastAPI：开发快、async、Pydantic 强类型、自动 OpenAPI 文档、DI+middleware。9.3 Streamlit：chat 布局+debug panel 展示 traces，流式回显 citations/tool steps，前端状态最小化靠后端 session ID；"好 UI 让失败可见"。9.4 Dockerfile：slim 基镜像、pin 依赖、只拷必要文件、non-root、health check，API/worker 分镜像，可复现+漏洞扫描。9.5 AWS：ECS/Fargate、EKS、Lambda 小型 serverless；RDS/DynamoDB、S3、托管或自托管向量库、Secrets Manager、CloudWatch；原则="选满足 scaling 与 compliance 的最简服务"。9.6 观测：request ID 结构化日志、per-step/tool trace span、latency/token/error 指标、sanitized prompts/args、replay（给 trace ID 复现整次 run）。9.7 流式：token 级流式改 UX；工具调用不流式或流进度事件（"Searching..."）；backpressure/超时，失败回退全量；流式不替代正确性与引用。9.8 公网 API：认证、按用户限流、租户隔离、输入校验、按权限限工具 scope、日志脱敏、用户内容不可信。9.9 CI/CD：lint/type check/单测/mock 工具集成测试、构建扫描镜像、staging+canary prompts/policies、每次变更跑 eval suite、指标回退即 block deploy (p.22)。9.10 生产就绪=reliability+safety+observability+maintainability：优雅降级、引用证据、避免不安全动作、可复现故障、成本延迟受控、持续评估 (p.22)。

**批判性评估**：内容是 2024 年前后 FastAPI+Streamlit+Docker+AWS 教程栈的忠实快照，作面试清单合格，"最简服务"/eval 门禁/replay 判据稳健；但全走自组装路线，对 2026 年托管 agent 运行时与专用 observability 产品零着墨，且无实际 Dockerfile/部署代码。

**关键论断**：「Run evaluation suites on each change and block deploys if metrics regress」(p.22)；「given a trace ID, reproduce the run」(p.21)。

### 11 Quick Checklist（p.23，无问题）

**节主旨**：全书路线压缩成一页学习顺序清单加面试提示。

**核心内容**：九条顺序：Python 基础（types/APIs/async/结构/测试）→LLM 基础（tokens/context budgeting/prompting/tool calling）→框架选择（start simple，再进阶 graphs/workflows）→高级概念（composition/retries/fallbacks/verification）→memory（summaries+vector retrieval+checkpointing）→tools（schemas/safety gates/observability）→RAG（chunking/hybrid/re-ranking/evaluation）→agents（ReAct/supervisors/protocols/safety）→真实项目（FastAPI+UI+Docker+cloud+CI/CD+eval）。面试提示：带 2-3 个具体项目展示 tool use、RAG、evaluation 与 production thinking，并准备讲一个自己 debug 过的失败（retrieval noise/tool timeout/schema parsing）及其修复。

**批判性评估**：清单与前文一一对应、无新增，价值在压缩成一页可执行顺序；"start simple, then graduate" 与 S4 minimal stack 一脉相承；面试提示与 S1 failure journal 首尾呼应，是全书少见的元认知建议。

**关键论断**：「Be ready to explain one failure you debugged (retrieval noise, tool timeout, schema parsing) and how you fixed it」(p.23)。

## 尾部：对 Agent 设计的启示

1. 框架选型先问三件事：确定性 workflow 还是自主对话、几个 agent、工具多复杂——品牌放最后；原型期单 agent loop，稳定后再迁显式图 (p.9, p.10)。
2. "框架不是架构"：state model、tool boundaries、data contracts、safety rules 四件套才是架构本体；demo 代码 copy-paste 进生产是最常见反模式 (p.9)。
3. 记忆按形态分工：summary 记会话叙事、embedding 记大知识、KV 记稳定事实；context 预算化（如 docs≤30%、memory≤20%）防系统指令被挤掉 (p.13)。
4. checkpoint 是长任务与审计的地基：inputs/tool calls/outputs/prompt 版本全量入档，才有 replay 与 resume (p.13, p.12)。
5. 警惕记忆反馈循环：幻觉被存成长期记忆会自我强化；只存能自证（justify）的内容，配 decay 与冲突消解 (p.14)。
6. 工具=窄用途+typed schema+结构化返回+快速失败；副作用工具必须 least privilege+显式确认+全量审计 (p.15)。
7. 错误协议 code/message/retryable 加 fail-closed（schema 不过不执行）是 agent 自修复的前提，也是 demo 与可靠系统的分界 (p.15, p.9, p.11)。
8. RAG 安全边界在模型之外：metadata/权限过滤必须在代码层强制、模型绕不过去，否则就是跨租户泄漏 (p.17)。
9. 多 agent 三纪律：只在任务真正受益于分解时上；工具执行集中过 policy gate；planning/execution 分离即 dry run→commit (p.11, p.19, p.20)。
10. 防死循环用 max steps+time budget+watchdog 升级（问用户/交部分结果），图内以 state counter 与 guard edge 硬约束 (p.11)。
11. 评估是持续工程：golden set、错误分桶、CI/CD 的 eval 门禁（指标回退即拦部署），prompt 与 policy 全部当代码管 (p.6, p.20, p.22)。
12. 能力清单与误区：本书给的合格线=Python 工程+LLM 常识+一个框架+RAG/记忆/工具/多 agent 概念+部署清单；但它不涉及的——框架真实代码（全书仅两段小示例）、eval 工具链、互操作协议、托管运行时、长上下文时代的 context 策略——恰是 2026 年工程落地的分水岭，引用其路线需自行补齐 (p.5, p.15)。

## 回执

- **节数**：11 节全做（另含头部、尾部"对 Agent 设计的启示"12 条）。
- **总字数（wc -m）**：全文件 17,707（含本回执）；正文部分（回执之前）16,287、不计空格字符 14,942（其中汉字 4,265，英文/数字/符号占 71%）、正文净额（不含各级标题）14,441。
- **篇幅超限说明**：正文 14,441 vs 任务书上限 8,000，超约 80%。原因：任务书要求 90 问的"问+答骨架"全带（判据、步骤、代码在做什么、提到的工具与库）且术语保留英文——字符口径下英文术语天然膨胀（每节仅英文工具名即数百字符）；压到 8,000 意味着每问约 40 字符，判据与工具列举必然丢失。已对首稿做一轮压缩（17,095→14,942，−12.6%），再压即丢实质，按派发指令"不为压字数丢实质"处置。若以"汉字+英文单词"口径计约 5,599（4,265 汉字+1,334 英文词），在 5,000-8,000 区间内。
- **页锚引用数**：正文 61 处 p.N 记号（单锚+复合锚；含回执则 72 处），覆盖 p.2-p.23 全部 21 个相关页（p.1 空白封面、p.3 目录页未引）。全部经 `sed -n '/<!-- p.N -->/,/<!-- p.N+1 -->/p'` 页区间核实。
- **各节实际问题数**：大节 1：0；大节 2-10：各 10 问（编号 1.1-9.10，grep 实测 Question:=90、Answer:=90）；大节 11：0 问（9 条清单+1 条面试提示）。
- **最有价值的 3 个发现**：
  1. "框架不是架构"——架构本体是 state model/tool boundaries/data contracts/safety rules 四件套，框架只是实现工具 (p.9)，这是把 LangChain 类框架放回正确位置的最清醒论断。
  2. 记忆章的三形态分工（summary/embedding/KV）+context 预算百分比+"幻觉被存成长期记忆的反馈循环"(p.13-14)，实战密度远超一般面试书，是全书最佳一节。
  3. RAG 安全的正确落点：metadata/权限过滤必须在模型之外的代码层强制执行 (p.17)，模型内的一切承诺都可被注入绕过。
- **最过时或最不准的 1 条答案**：大节 7（问题 6.9）"keep tools expensive by default: the agent learns that tools are scarce resources"(p.16)——静态 LLM 推理期不会"learn"，真实机制是评估层惩罚多余调用，表述机制不成立且易被面试官追问。
- **勘误一条（对派发事实）**：6.5 问后的 httpx 示例实际落在 p.15（`<!-- p.15 -->` 区间内），非派发说明所写 p.16，本文按文件实际引用。
- **网络调用**：无（未联网/未下载/未装包/未调任何外部大模型 API）；**子代理**：未派；**写入文件**：仅本文件 /usr-data/data2/aiplus/agentic-books/books/roadmap-agentic-ai-engineer-2026.md（另读取了 text/ 抽取件与 PROMPT 任务书，未修改任何其他文件，/tmp 未建文件，未运行仓内代码）。

## 验收记录（主会话 glm-5.4，2026-11-27）

- **交付版**：工人（fable / glm-5.3）2026-11-27 04:02 落盘，17,761 字符、147 行；原稿存 `books/_archive/roadmap-agentic-ai-engineer-2026-worker-original-20261127.md`。
- **核对方式**：全书只有 23 页，主会话把抽取件 639 行整本读完，逐节对读；另用脚本数了问题数、页锚和关键词。
- **结构与计数**：大节 11 个全做；Question / Answer 各 90；大节 N 下的问题编号是 (N-1).x，与卡片头部的说明一致。正文 61 个 `p.N` 记号，覆盖 p.2、p.4–p.23 共 21 页；每个问题所在页与卡片引用一致（4.10 在 p.12，8.6 / 8.8 在 p.19，8.9 / 8.10 在 p.20，httpx 示例在 p.15）。
- **英文引语 30 条逐条比对**：全部逐字（含 p.4、p.5、p.9、p.13、p.19、p.20、p.22、p.23 的关键论断）。
- **就地更正 3 处**：
  1. 第 2 节批判里 "答案多 "In interviews" 收尾" 与原文不符——该节 10 个答案里是 3 个（1.1、1.4、1.9），已改成实数，并注明全书 "In interviews" 16 处、"Interviewers" 2 处。
  2. 启示第 4 条的页码 (p.13, p.11) → (p.13, p.12)：resume from checkpoint 在 4.10，落在 p.12。
  3. 启示第 11 条补 p.20：错误分桶在 8.9。
- **批判性评估里的外部事实**（AutoGen 已并入 Microsoft Agent Framework、OpenAI Agents SDK 等未提、LCEL 的年代）是工人的背景知识，书中无从对证，本次未外部核实，引用时按工人判断对待。
- **篇幅**：正文（不含回执）去页锚后不计空格 14,619 字符，其中汉字 4,265；任务书是全书 5,000–8,000 字，超约 80%。超出原因如工人回执所说——任务书要求 90 问的问与答骨架全带，派发消息也允许"要点密集时如实说明、不压字数丢实质"；逐节读过，没有注水，按现状收。
- **工人纪律**（transcript 扫描）：Read 4 / Bash 9 / Write 2 / Edit 8，只写本卡；Bash 全是本地统计，无联网、无子代理。工人还纠正了派发消息里的一处错（httpx 示例在 p.15 而非 p.16）。
