# AGENT-METHODOLOGY — Agentic 方法论主文档（L1）

> **定位**：四层体系的 L1 主文档——L0 素材层（15 书卡 / 14 P 卡 / 4 审计 / 2 论文精读）→ **L1 本文档**（世界观 + D1-D14 逐项选择 + 场景矩阵 + 反模式库 + 自进化回路）→ L2 skill 层（后续 skill 化任务）→ L3 路由回流层（接口位见 §5.2）。本档由 `AGENT-DESIGN.md`（骨架 v0.1）**升格取代**：其 D1-D14 框架与定义并入 §2，逐项选择表回填区在此完成，「实际项目参照系」资产池并入 §6 证据索引。
> **版本**：v1.6（2026-12-03）。变更记录见文末版本区 CHANGELOG。
> **用法三行**：新人先读 §1（世界观总律）与 §3（场景适配矩阵）；做选型查 §2（D1-D14 逐项选择表）；做审查与验收查 §4（反模式库）；维护本档看 §5（自进化回路）。
> **证据口径**：书侧锚＝「书名 p.N」（复制自 15 张书卡；DataArch 为 `s.N 第 X 行` 文本行锚、Codex 为 PDF 页口径）；项目侧锚＝「仓/文件路径:行号 或 页锚」（复制自 P 卡与四审计，DeepWiki 页行锚均已过验收扫描）；卡片小节用短引格式「P5§3」「codex§2.5」。审计卡问题编号「（P0-1）」＝该仓审计卡 §5 改进方案里的问题号：codex、qda 卡直接印编号；pi-mono、dsh 卡是 P0／P1／P2 分段下全节连续序号（pi-mono：P0＝第 1-3 条、P1＝第 4-8 条、P2＝第 9-12 条；dsh：P0＝第 1-3 条、P1＝第 4-7 条、P2＝第 8-10 条），「P1-7」即第 7 条、属 P1 段；各卡独立编号，以同行锚的仓名为准。文中「本书／本档」指本文件；「本档作者判断／本书规则」是其作者的论断与规则，「审计判断」指对应审计卡的结论，「卡片结论／卡片口径／卡片数据／卡片计数」指所引卡片的结论（项目卡、审计卡通用，以指针名为准）。两侧均可回溯至已验收素材。**冲突处理规则：取材表/新证据冲突时，项目侧实证优先、书侧理论补足，冲突处在正文注明。**

---

## §1 世界观（总律 14 条）

合并来源：p5 合并卡七条收敛轴（跨 53 仓两册独立抽样的定性收敛）+ 书侧最硬总律（15 书卡启示节）+ P6 本地教训（本机 20+ 轮 agent 舰队实跑钉版）。每条=一行论断+一行证据锚；首末两条为定位锚（p5 §4 D1 行）。

1. **model is the agent, everything else is harness**——模型是决策者，其余一切（源文五项：工具、知识、观测机制、动作接口、权限；本文按循环／工具／记忆／权限／预算分章）都是 harness；这条职责二分是 learn-claude-code、Building p.88、SDLC p.26 三处来源共同的开篇命题。
   - 锚：learn-claude-code/1-overview.md:22（P5§4 D1，harness 构件清单实例）；Building p.88；SDLC p.26
2. **概念边界就是成本边界**：本档作者判断——多数业务需求落在 Chatbot / Near Agentic 前两层，根本不需要完整 agentic 系统——Table 11-1 三层七特征先定位再立项。
   - 锚：Dummies p.272-273
3. **agent 表现不佳时，先查 harness，再考虑改 prompt 或换模型**——先查 harness 的执行机制（循环／工具／上下文策略／终止处理），再动 prompt 或换模型；多数 agent 失败诚实检视后是配置失败（SDLC p.31）；Azure SRE Agent 只换 harness 不换模型，新事故人评 45%→75%（Intent Met：值班工程师判定是否找到真因；单团队自报）。
   - 锚：Building p.88；SDLC p.26
4. **结构出自代码、判断出自模型**：模型是决策者，但决策的空间/顺序/边界由代码画定——确定性引擎给 LLM 自主性上界，这是「model is the agent」的反面补充。
   - 锚：P5§2 轴 6（甲 §3/§7/§9/§10 ＋ 乙 §2/§4/§9）
5. **自主性从不裸奔**：开放式任务一律「预算耗尽→显式降级/退出」而非指望模型收手（17 主题中至少 12 主题显式出现确定性上界）；任何写着 stop after ten steps 的 prompt 都只是对模型的建议——预算（steps/tokens/cost/wall-clock）由 harness 强制执行（预算按步检查，停的是下一次调用，单次调用仍可能越限）。
   - 锚：P5§2 轴 2；Building p.100
6. **上下文是预算资源**：渐进披露与压缩是一等设计——工具/技能/记忆/检索四层都在把「全量预载」改成「按需取用＋可回收」；标称上下文窗口不等于可用上下文。
   - 锚：P5§2 轴 3；Building p.72, p.73-74
7. **注册表＋自描述元数据＝各层通用接口骨架**：「名字＋描述＋声明式 schema＋中心路由」在工具/插件/平台/模型/agent/存储/技能七个层级反复发明，描述质量即该层可用性。
   - 锚：P5§2 轴 1
8. **错误回灌而非静默吞掉**：错误是给模型的观测，不是给日志的废弃物——工具层/编排层/技能层方向一致（异常转 Observation、错误即字符串、幻觉工具名单独节点承接回注自纠）。
   - 锚：P5§2 轴 4
9. **安全默认值不对称＋fail-closed＋信任分级**：security through text fails under stress——权限与约束必须由 prompt 之外的程序化检查/文件系统权限/网络控制/scoped API 强制执行。
   - 锚：P5§2 轴 5；AISec p.27
10. **每次执行留下可机器消费的证据结构**：审计/评测/回放/复现共用同一底座——产物自带轨迹（评测三件套、输出自带置信度、run 级目录化归档）。
    - 锚：P5§2 轴 7
11. **框架不是架构**：state model、tool boundaries、data contracts、safety rules 四件套才是架构本体——框架选型先问需求（agent 数量、工具复杂度、可观测性需求，见 D12），品牌放最后。
    - 锚：Roadmap p.9
12. **完成判定外部化**：生成者不自评收尾，回执只是线索、验收方独立抽验记账——本机舰队条款与 qda 终选规则（显式 handin＋候选 0 兜底，收尾不依赖 agent 配合；候选 0 兜底需配置 baseline）同证。
    - 锚：P6.A1（projects/p6-local-harness-lessons.md）；P7§9 第 10 条／§10.1 第 4 条（judge/final_rules.py:376-401）
13. **verify-first，负结果入账**：可机检的论断（引文年份／指标数值／定理等式）先过三真验证（CITE_YEAR→DBLP / METRIC→账本 / THEOREM→SymPy；三真验证出自本机 cs-ai-agent 线），其余论断走独立核实；证伪与负结果同样沉淀为资产（Obstruction）——「查无」与「捏造」必须区分。
    - 锚：P6.H24-28
14. **不是所有 agent 应用都需要 loop，静态技能包+CLI 是合法形态**——收尾边界与第 2 条定位律呼应：先问任务形态，再谈 agent（如 marketingskills 仓）。
    - 锚：marketingskills（乙 §4；P5§4 D1）

---

## §2 设计空间：D1-D14 逐项选择表

维度定义（抄自 AGENT-DESIGN.md L9-24）：

| # | 维度 | 关键决策点 | 主要来源书 |
|---|------|-----------|-----------|
| D1 | 定位与任务边界 | agent 解决什么 job-to-be-done；开放域 vs 封闭流程 | Dummies / Roadmap / Mesh |
| D2 | 模型与推理层 | 模型档位/路由；ReAct vs CoT vs 规划式推理；推理预算控制 | Building / Theories |
| D3 | Agent Loop 与 Harness | 循环结构；上下文窗口管理；系统提示词；压缩与断点 | Codex CLI / Claude Code / Building(harness engineering) |
| D4 | 工具层 | MCP vs 原生工具；工具 Schema 设计；工具数量与组合 | Building / LangChain / Enterprise Catalog |
| D5 | 记忆层 | 会话内状态；跨会话记忆；企业知识接入 | LangChain / Catalog / Data Engineering |
| D6 | 规划与任务分解 | 单 agent 深度优先 vs 计划-执行分离；动态重规划 | Theories / SDLC |
| D7 | 多 agent 协作 | A2A 协议；mesh 拓扑；团队角色分工；编排 vs 自组织 | Mesh / Building / Theories |
| D8 | 安全与信任 | 提示注入防御；权限模型；审计溯源；生产加固 | AI Security Engineering（整本） |
| D9 | 数据与知识底座 | RAG vs 微调；数据质量管线；元数据/catalog | Data Architectures / Data Engineering AWS / Catalog |
| D10 | 开发流程 | vibe coding 边界；spec 驱动；测试与 CI 纪律 | New SDLC / Claude Code / Codex CLI |
| D11 | 评测 | 离线 evals；在线监控；基准选择 | Theories / Codex CLI |
| D12 | 框架选择 | 自研 harness vs LangChain/CrewAI/AutoGen/SK/Strands/ADK | Building(框架对比章) |
| D13 | 部署与运维 | 云/边缘；可观测性；成本控制 | Building(cloud) / Data Engineering |
| D14 | 落地形态 | 个人助手/企业级/行业垂直（retail 先例） | Retail / Mesh(enterprise-grade) |

每维一小节：主表一行（选定方案｜一句话理由｜书页出处｜项目参照，四列均带锚）＋备选谱系（备选｜适用条件）＋「何时选备选」一行。项目侧锚为已验收审计/P 卡实证，书侧锚为书卡页锚。

### D1 定位与任务边界

| 选定方案 | 一句话理由 | 书页出处 | 项目参照 |
|---|---|---|---|
| 先定档再立项：三层七特征定位器＋agent/workflow 分界判据（agent＝动态指挥自己的流程与工具）定档；规模化归 agent、歧义与判断归人；低利害且产出可验证的宜给全自治；封闭流程内的开放搜索也是合法 agent 形态（不可行组合在 plan 期被拒） | 概念边界就是成本边界（本档作者论点）；出身/主题标签只能排队不能当结论（据跨册 7 例，P5§5） | Dummies p.272-273；Mesh p.75-76；Codex p.821, p.314, p.461 | learn-claude-code/1-overview.md:22（P5§4 D1，harness 构件清单实例）；qda docs/design.md:27-35（qda§2.1 的解读：封闭流程内的开放搜索是合法 agent 形态）；P5§5（跨册 7 个标签噪声实例） |

备选谱系：

| 备选 | 适用条件 |
|---|---|
| 静态技能包＋CLI（无 loop） | 任务全可预先拆解、无动态决策（marketingskills，乙 §4；P5§4 D1） |
| 固定阶段管线 | 阶段可枚举、预算可控、无需临场编排（AI-Scientist，P5§3 谱系 1；qda 为极简版，qda§2.2） |
| 纯确定性 workflow | 路径按定义完全预定义（档位定义；asta-theorizer 实例，P5§3 谱系 1；workflow 五模式 Mesh p.64-72；其中 orchestration／reflection 等复杂模式下与 agent 的界线变模糊，Mesh p.76） |

何时选备选：任务路径可预先写定或阶段可枚举时默认降档——路径与步内决策都封闭才降档；路径封闭但步内决策开放仍计 agent（Mesh p.75）；规模问题归 agent、歧义问题归人（Codex p.821）；按五级阶梯，L3（代用户跨情境自主行动）才被 OpenAI 称为 true agency（Theories p.43）；能力不足就停在下层，不为叙事拔高（本书规则）。

### D2 模型与推理层

| 选定方案 | 一句话理由 | 书页出处 | 项目参照 |
|---|---|---|---|
| 请求级路由＋能力声明目录＋成本分档：决定做什么的角色用 high 档、照吩咐做的角色用 low 档（worker 钉死模型）；Building 转述的 NVIDIA 论文（Belcak 等）的三个开源 agent 案例里，该论文作者估计约 40%（Open Operator）／60%（MetaGPT）／70%（Cradle）的 LLM 调用可交 SLM（Building p.386）；最难 10-20% 升基座（Building p.398），晋升门槛＝success@budget 而非裸成功率（PySys p.313） | reasoning token 是替任务分配的计算预算不是免费质量（xhigh 档 reasoning token 账单可达 medium 的约 8-15 倍，社区基准近似值；Codex p.266, p.271）；worker 定义不显式钉 model／effort，会继承父会话，意外用上编排器的旗舰模型（Codex p.283） | Codex p.283, p.264, p.266（乘数表见 p.271）；Building p.386, p.398；PySys p.313 | P5§4（「模型侧碎片化」统一处置：解析器族＋能力声明路由＋成本分档）；pi-mono packages/coding-agent/src/core/virtual-models.ts:46-50（pi-mono§D2，路由原因区分 user/continuation/retry/direct）；codex cr/models-manager/src/model_info.rs:98-150（codex§2.11） |

备选谱系：

| 备选 | 适用条件 |
|---|---|
| CDW 分层架构（大模型集中分解综合、小模型分头执行） | 子任务可清晰切分（Building p.43-44） |
| xhigh 推理预算 | 只留给真正需要的长程自治任务／难算法／安全审计，上规模前先确认成本（Codex p.266, p.271）；worker 不钉会意外继承旗舰（Codex p.283） |
| 多后端接入（dsh 兼容/claude/codex 三路） | 多供应商韧性；开跑前最小回合探针 4xx 拒绝即拒启（未配 fallback 时；配了只报告、由 fallback 接管回合。429／5xx 归重试，qda qda_agent/dsh.py:141-159,146-148＋flow.py:641-646；qda§2.8/§4.5——价目表无该模型则成本上限失效） |

何时选备选：默认 medium＋钉死 worker 档位；仅当 slice 胜率（success@budget，PySys p.313）或长程任务评估证明收益时升档。
⚠ 反面锚（项目侧实证）：换未知 slug 后 code mode/多 agent/搜索/压缩/补丁工具成批静默消失、只留一条告警，降级须可由 model_catalog_json 逆转（codex§2.11）；dsh llm-retry always「continues until success」且每次重试都是另一次计费请求（dsh packages/llm/llm-retry/README.md:12，dsh§D2）。

### D3 Agent Loop 与 Harness

| 选定方案 | 一句话理由 | 书页出处 | 项目参照 |
|---|---|---|---|
| harness 承载全部工程约束：韧性五件套（错误回灌＋截断防模拟＋不收敛显式异常＋预算熔断强制降级＋可重启状态外置）；预算由 harness 强制执行绝不委托给模型；上下文工程四操作 write/select/compress/isolate 是 harness 元语言（本档作者定性） | 归责判据一句话：模型在需要它的时刻收到它需要的东西了吗？没收到＝harness 失败（失败四分类各有 owning 组件） | Building p.88, p.100, p.115-116；CC p.37-41 | P5§4（韧性五件套）；codex cr/core/src/session/turn.rs:715-755＋cr/core/src/compact.rs:58,66-67（codex§2.3，turn 内+turn 末双触发压缩、近期用户消息保留上限 20K token）；dsh docs/architecture.md:130＋packages/core/agent-loop/src/agent.ts:728-744（dsh§D3，「模型可见⟺已记录」立为规则并进测试） |

备选谱系：

| 备选 | 适用条件 |
|---|---|
| 远程压缩 V2 ↔ 本地内联摘要 | 按 provider capability 自动分发；换非 OpenAI 后端第一处降级即压缩失效退本地摘要（codex§2.3） |
| JSONL 树形会话＋firstKeptEntryId | 需要 fork/分支摘要（pi-mono packages/coding-agent/docs/session-format.md:3＋packages/coding-agent/docs/compaction.md:48-49，pi-mono§D5） |
| 外部账本优先于有损摘要 | 长任务审计——摘要有损不可审计（codex§2.3） |

何时选备选：默认五件套＋本地摘要；供应商能力、分支需求、审计需求三者之一触发即换档。
⚠ 反面锚：qda 只有 GPU 截止是正常结束、没有「无改进即停」——预算必花完、无质量早停（qda qda_agent/flow.py:1286-1289，qda§2.2）。

### D4 工具层

| 选定方案 | 一句话理由 | 书页出处 | 项目参照 |
|---|---|---|---|
| 自描述 schema（给模型）＋handler（给运行时）双层契约＋延迟披露＋错误以结构化字符串回给模型（示例见 Building p.111）；工具集是收敛资产不是扩张资产；契约两规则＝合并（一个工具干完整一件事）＋有界高信号返回，错误消息写给模型 | 工具多不必等于 prompt 长——延迟工具经 tool_search 按需发现；工具从 46 减到 19 准确率反 +44%（Codex 转述） | Codex p.447, p.510；CC p.301-302；Building p.110（工具即契约＋两规则；错误消息写给模型见 p.111）；LangChain p.733（自描述 schema） | codex cr/tools/src/tool_executor.rs:51-80（codex§2.4，六态暴露矩阵 Direct/Deferred/Hidden…）；dsh packages/mcp/mcp-client/src/tools.ts:177（dsh§D4，MCP 工具走与原生工具同一个注册表 `ctx.tools.register`） |

备选谱系：

| 备选 | 适用条件 |
|---|---|
| skill 式懒加载（frontmatter 常驻约 100-200 tokens（CC 称 typically），正文按需加载） | 工具多、窗口紧张；/context 审计可量化（CC p.301-302, p.138, p.140） |
| MCP 全量预载 | 工具少且稳定（反例：5 个 server 可达 50,000 tokens，CC p.301-302） |
| 白名单动词＋薄客户端＋说明靠 --help 不预载 | 工具面小到可整体审计（qda qda_agent/judge/host.py:626-627＋qda_agent/prompt/__init__.py:361-367，qda§2.3：14 组件；--help 说明不预载） |

何时选备选：按「工具数量×上下文预算×审计需求」三变量选披露策略；粒度越粗，发现机制越靠文档而非 schema（P5§3 谱系 6）。

### D5 记忆层

| 选定方案 | 一句话理由 | 书页出处 | 项目参照 |
|---|---|---|---|
| 记忆分层（会话内状态/长期知识/技能即过程性记忆/决策教训）＋写入纪律（批内去重、幂等、按维更新、延迟结算）；存储按读写模式选：语义回忆＝向量库、显式事实＝KV/关系表；Compress or Die＋记忆卫生（TTL 分层/近重复 >0.95 合并/每周 ×0.95 软衰减） | 过时或矛盾的记忆会污染 agent 行为，靠衰减与剪除清理（Building p.66）；幻觉入库会形成反馈循环（Roadmap p.14）；污染比缺失难清理系本档作者判断；书内自认没有一般优选存储，只按用途举例（语义回忆＝向量库、显式事实＝结构化/KV） | DataArch s.5 第 379-397 行；DataArch s.7 第 775-783 行；PySys p.218, p.220-221；Building p.66, p.73-74；Roadmap p.14；CC p.301 | P5§4（分层＋写入纪律）；pi-mono packages/coding-agent/docs/session-format.md:3（树形会话，pi-mono§D5）；dsh packages/core/session/src/index.ts:806-837（dsh§D5，会话内记忆即 append-only 可重放日志、跨会话记忆是外挂） |

备选谱系：

| 备选 | 适用条件 |
|---|---|
| 全量灌注窗口 | 仅极短任务（PySys p.218 反面） |
| 模型子 agent 合并记忆 | 默认不选——一次坏合并持久影响此后所有会话（codex cr/memories/README.md:111-115，codex§2.9/P1-2 反面锚；审计判断；该仓配有断网/仅本地写护栏） |
| 结构化/键值存储（必要时与向量库并用） | 显式事实类记忆——语义回忆走向量库、显式事实走结构化/KV（DataArch s.7 第 775-783 行）；书内称没有一般优选 |

何时选备选：token 预算受限先压缩（摘要＋保留最近 K 轮原文，PySys p.218）；跨会话才上外置存储（Building p.73-74）；写入只记直接陈述事实（LangChain p.584）。

### D6 规划与任务分解

| 选定方案 | 一句话理由 | 书页出处 | 项目参照 |
|---|---|---|---|
| 显式 plan 工件（每步五元组 Step ID/collaborator-tool/参数/状态/结果，或 Markdown to-do 在步骤间主动复盘更新）——以显式 plan 工具取代隐式思维链规划；plan-approve 只闸『离开计划模式』、不闸工具（每个工具仍可调用，强制约束靠沙箱与审批提示）；作用＝逼模型先摊开知识状态；快路径保留慢参考路径＋等价测试钉住 | plan 兼执行载体、可解释性出口与审计证据三职（审计轨迹的必要性见 Mesh p.206；plan 充作审计证据系本书推断）；任务失败时转向而非盲目重试 | Mesh p.123-128, p.206；CC p.354；Retail p.148-151（高级推理四件套，ReWOO 规划执行解耦） | dsh packages/plan/plan-mode/README.md:32,61（dsh§D6，plan-approve 语义）；qda docs/design.md:40＋packages/qda-agent/tests/test_budget_parity.py:1-12（qda§2.4，借 qda 量化构建作类比：bpw 分母两份实现由跨包测试钉住相等） |

备选谱系：

| 备选 | 适用条件 |
|---|---|
| 计划-执行分离（先出全计划再逐步执行） | 省 LLM 调用与延迟（ReWOO，Retail p.148-151） |
| 深度优先单 agent | 探索型任务、计划难先验完备（Theories，AGENT-DESIGN D6 决策点） |
| plan-approve 升格为强制闸 | 高风险不可逆域（把提示层约定升为代码闸） |

何时选备选：调用成本/延迟敏感选分离；风险档位高才升闸；规划本体始终在 agent 侧，底座侧唯一强输入是 GRPO 用并行 rollout 组内相对比较替代绝对打分（P5§4，甲 §4）。

### D7 多 agent 协作

| 选定方案 | 一句话理由 | 书页出处 | 项目参照 |
|---|---|---|---|
| 能单就单：只有能力隔离/策略隔离/prompt 清晰度/trace 可读性的实质改善才值得拆；转移＝工具调用＋枚举约束防编造（本书规则）；确定性状态机编排优于 LLM 自选发言人（本书规则）；委派有界（线程/深度/共享预算由 harness 强制而非提示词约定）；工具与数据访问走 MCP、agent 协作走 A2A | LLM-MAS 学术框架成熟但书内承认尚无真实世界大规模案例——单 agent＋好工具链往往已够（本书推断）；选错编排模式是 SDK 流水线最常见的架构错误（Codex p.831-832） | Codex p.831-832；Theories p.115；Mesh p.206, p.365-368（三原子分工＋控制-敏捷谱系拓扑）；Building p.411-412, p.413（协议分工收敛） | codex cr/core/src/config/mod.rs:256,266＋agent/control/budget.rs:11-17（codex§2.10，默认上限 6 线程/深度 1、共享 rollout 预算）；dsh packages/subagent/subagent/src/child-agent.ts:249-256（dsh§D7，子代理审批策略钉 never、只继承父会话显式沙箱覆盖；「spawn 零父上下文是默认语义」是 dsh§D7 卡片结论） |

备选谱系：

| 备选 | 适用条件 |
|---|---|
| handoffs（转移所有权） | 子任务可完全交棒、后续无需主控（Codex p.831） |
| agents-as-tools（保持控制） | 主 agent 保留决策与汇总（Codex p.831-832） |
| supervisor 受控派发 | 开放研究类任务（open_deep_research，P5§3 谱系 1；dsh ralph，dsh§D6——但完成判定须外部化） |

何时选备选：通常按「所有权是否转移」一问定模式（Codex p.831）；强合规场景用层级拓扑、危机响应用群（Mesh p.365-368）。
⚠ 反面锚：pi-mono 子 agent 是 1,258 行示例扩展非一等公民——需要编排的团队要自建（pi-mono examples/extensions/subagent/index.ts，1,258 行；pi-mono examples/extensions/README.md:45 列为示例；pi-mono§D7）。

### D8 安全与信任

| 选定方案 | 一句话理由 | 书页出处 | 项目参照 |
|---|---|---|---|
| 权限与约束由 prompt 之外的程序化检查/文件系统权限/网络控制/scoped API 强制；default-deny→渐进放权→持续审计；Lethal Trifecta 三查入架构评审（私有数据+不可信输入+外部通信通道三条件同时成立即按严重事件前置条件处理，缺一即不成 trifecta）；凭据确定性执行器注入、LLM 零知识；工具输出＝不可信输入过与用户输入同套校验；tiered autonomy（低风险自治、高风险/不可逆人审）；强制机制默认开 | security through text fails under stress；凭据明文不进 LLM 上下文（失误或被诱导都拿不到值）（Mesh p.296） | AISec p.27, p.42-44；Mesh p.296-297；Building p.359-360；AISec p.37-38（渐进放权）；tiered autonomy 见 AISec p.34-35 | qda qda_agent/judge/intake.py:1-5＋isolation/snapshot.py:1-9＋judge/host.py:626-627（qda§2.5，「宿主从不跟随 agent 控制的路径」：交接拷副本+白名单动词+读数最小化互相咬合）；P5§2 轴 5＋§3 谱系 2（安全姿态四象限＋甲册补的第五种：IDE 信任人监屏/CLI 信任版本控制/研究信任隔离/平台信任策略层/引擎信任语法约束） |

备选谱系：

| 备选 | 适用条件 |
|---|---|
| sandbox/strict 隔离 ↔ none | 不可信输入或有 holdout 必须 sandbox；纯可信本地实验可 none——但审配置要审到实现（级别名与墙强度无关，P7§11-D14） |
| 逐命令策略表（工具名+参数匹配→allow/ask/deny 插件表） | 无人值守只能 allow/deny（headless 无审批应答通道，无应答方即 fail-closed 拒绝；dsh§5 P0-1） |
| AutoReview 模型审（Guardian 子代理） | 无人值守才用——审查者也是模型且默认 OpenAI 侧 slug，第三方后端须覆盖 approval_review_preferred_model（codex§2.4） |

何时选备选：按「输入可信度×数据敏感度×是否有人监屏」三变量定档（本书自拟量尺，参照 Retail p.679 四项定档因素：任务关键度／agent 成熟度／风险容忍／监管需求），默认档取最强可用（本书规定）；源文举例：跑一季、推荐被接受且效果好达 95%，才可能对低风险项带抽查放权（Retail p.854）。
⚠ 反面锚（项目侧实证，四仓默认姿态盘点）：codex 环境变量默认 inherit:All 且 ignore_default_excludes:true——宿主 API key 原样进模型子进程（codex cr/protocol/src/config_types.rs:244-246,261-272，ignore_default_excludes 字段定义、默认值 true；P0-1）；dsh 网络不在沙箱词表内＋全盘只读＋tool-web 默认开——Trifecta 三腿全开（dsh packages/sandbox/sandbox/src/index.ts:24-29＋packages/sandbox/sandbox-local/src/profiles.ts:30-36＋packages/bundle/web-app/presets/standard.patch.yml:118-122）；pi-mono 无扩展注册 tool_call 处理器时直接放行、处理器抛错或返回 block 才阻断——默认 fail-open（pi-mono packages/coding-agent/src/core/agent-session.ts:728-746＋packages/agent/src/agent-loop.ts:754-763）；qda 默认隔离级别 none——作业裸跑、回合不进墙（qda qda_agent/run_config.py:232＋qda_agent/isolation/levels/none.py:101-122，P0-1）。

### D9 数据与知识底座

| 选定方案 | 一句话理由 | 书页出处 | 项目参照 |
|---|---|---|---|
| 混合检索（semantic 0.7＋keyword 0.3 加权重排——纯向量是弱检索信号，不知时间不知新旧）；chunk_size/chunk_overlap 等基础参数（LangChain p.217）；RAG 权限在检索层做权限穿透（防向量检索成越权旁路；本书主张，书中无源）；数据按信任边界分四类路径（agent 可读／judge 读／judge 执行三类受检，墙隐藏类不检；另记 no path 占位；run_sources.py 第 9-20 行，见锚）；轨迹标准契约（消息序列+组 ID+标量奖励+logprobs）＋索引/查询模式菜单成对设计＋幂等 upsert | 向量库继承数据源全部风险；数据即信任边界；meaning（embedding）与 truth（事务）成对对齐是防陈旧/矛盾数据的结构性手段（DataArch s.7 第 896-908 行） | Building p.75, p.68；LangChain p.217；DataEng-AWS p.371；Catalog p.96-98（glossary terms 才是区分度来源） | P5§4（轨迹契约＋幂等 upsert＋point-in-time 钳制）；qda qda_agent/run_sources.py:1-30（qda§2.12，参考数据按信任边界分四类路径、三类受检） |

备选谱系：

| 备选 | 适用条件 |
|---|---|
| BM25 工具检索、无 RAG 栈 | 数据底座完全外置给 MCP/web-search（codex cr/core/Cargo.toml:20＋cr/core/src/tools/handlers/tool_search.rs:11-14，codex§2.14） |
| 全量预载知识进窗口 | 知识面小且稳定（与 D3 渐进披露权衡） |
| RAG vs 微调直接对比 | 书卡无足够锚，本维不裁决（L1-books §0 诚实声明，留待回流） |

何时选备选：知识规模小先预载；权限复杂宜穿透；LLM 生成元数据的验收标准＝positive discrimination 而非通顺（Catalog p.40 反面）。

### D10 开发流程

| 选定方案 | 一句话理由 | 书页出处 | 项目参照 |
|---|---|---|---|
| Factory model——开发者的主产物不是代码，而是产出代码的系统（规格与上下文＋agents＋测试质量门＋反馈回路＋guardrails）；AGENTS.md 是一等工程工件（harness 编码了团队的失败史）；git 作 agent 安全网（清基线-即提交-可撤销）；AI 生成代码必须人评、并建议标注 provenance；agent 逻辑改动必须加集成测试（codex 仓规定；验证对象是 harness 行为本身） | 「AI-generated ≠ AI-assisted」：未经人类评审的 AI 代码进 PR 是 anti-pattern；验证对象是世界不是自报 | SDLC p.24-25；Codex p.901, p.442（32 KiB 拼接链静默截断是真实约束）；AISec p.31-32；PySys p.387（代码助手三禁：脏树不碰／不跳测试／不写 main） | dsh docs/testing.md:35,40（dsh§D10，「对 agent 输出做关键词探测会让作弊 agent 通过」＋「守卫只有让回归失败才算守卫」）；pi-mono AGENTS.md:78,82-84（pi-mono§D10，多会话只提交自己改的文件、禁 git add -A）；codex AGENTS.md:114-116（codex§2.14，1,756 测试文件+1,480 snapshot） |

备选谱系：

| 备选 | 适用条件 |
|---|---|
| 双模运行 conductor/orchestrator | 复杂逻辑/调试/陌生库走 conductor，可规约任务走 orchestrator（SDLC p.32-34） |
| 结果优先指令（spec＋evals 契约） | 规定步骤主动有害（GPT-5.5，Vaughan 指南，Codex p.276-278；SDLC p.25） |
| 逐次人审每行 diff | 仅最高风险变更（与 D8 分级放权联动） |

何时选备选：任务陌生度高用 conductor 模式；一切派发优先给结果与验收标准而非过程步骤。

### D11 评测

| 选定方案 | 一句话理由 | 书页出处 | 项目参照 |
|---|---|---|---|
| 断言哲学三档可靠性排序：外置确定性验证 ≈ 代码化断言 > 内置 LLM 视觉判定；judge 契约＝结构化模板＋regex 抽取＋失败默认判错＋只回标量读数（信息最小化）；在线/离线双轨（Building p.344）＋置信度与依据入日志（Dummies p.335）；验证预算按风险分层 Tier 1 静态全跑/Tier 2 功能每逻辑变更/Tier 3 对抗留给新认证路径/支付流/schema 变更/高信任边界；按自主度分层 AL0-AL3、晋升门禁＝目标 slice 上 AL2+ 成功率；失败归因建台账（模板就绪、责任到人、无责复盘）；验收方自身的产物同样要验（本档回流教训，v1.3 升格）——①自写的框架文件、任务书、预期、工具行为描述不豁免核实：锚回原文、「现版行为」对着现版真跑；②验收工具类产物（检查器、分类器、验收脚本）＝判据对账＋通读代码找判据没覆盖的分支＋任务书之外的自造用例，判据全过不等于没缺陷；量值类预期不要手算（本档回流教训，v1.4 升格）——（a）预期里的量以口径脚本（预言机）的输出为准，判定类按规则用脚本推，不手算；（b）复核他人计数用「内存插桩」（源码读进内存、插一行计数后执行，不动盘上文件），不另写一套口径；（c）正文里声明「口径＝某工具统计」的数，等该工具真跑出这一行之后再落笔；压缩提炼会悄悄改意思，验收要对源逐格对读——重点看限定词、关系符（≈／＞／≥）与「不得／必须」这类规范性词是否原文所有（本档回流教训，v1.6 升格） | 评估是概率的、多维的（Building p.325-326）；评测集要版本化、定期刷新（PySys 作者建议，p.266-267）；基准会腐烂（Building p.335）；「对两行修复跑全套对抗不是严谨，是流程失准」；验收方出错时整条验收链失真——自写件里的锚错、「现版行为」凭记忆写错都出现过，检查器的判据与任务书同源、只覆盖想得到的路径（本档回流，v1.3）；量值类预期手算与照计划写都错过——去锚正文手算十来个错六七处；账本现状一格曾照着计划里的账本改动手算，写进正文时巡检还没跑出那一版账本（当时只跑出过 39 行的一版；本档回流，v1.4）；压缩失真三类（改强度／丢限定词／加规范性词）不改事实、字数检查与 diff 都抓不到——速查表把「≈」写成「＞」、路由表丢「SDK 流水线」限定词、回流行多出一条源文档没有的禁令，都是回源逐格读才抓出；v1.5 补丁又把「两个主表行各三处只剩最后一处」压成「三处」（本档回流，v1.6） | PySys p.262-267；Codex p.921-922；Building p.325-327, p.335, p.344；Dummies p.335 | P5§3 谱系 5（乙 §8 断言三档）；qda qda_agent/judge/ledger.py:178-203（qda§2.9，judge 只回汇总读数，黑盒差分攻击分辨力受噪声带限制）；pi-mono packages/evals/README.md:84-88（pi-mono§D11，without_docs/with_docs 镜像配对——用评测回答「文档有没有被用上」）；本机回流教训「自写内容不豁免核实」（`FEEDBACK.md` 行 16＋行 35：2026-11-26／11-28 两次互不相依的实测）与「判据全过不等于没缺陷」（行 28＋行 33：2026-11-28 两轮互不相依的验收），v1.3 升格；本机回流教训「量值类预期不要手算」（`FEEDBACK.md` 行 40＋行 50：2026-11-28 同会话同日的两次不同事件），v1.4 升格；本机回流教训「压缩提炼会悄悄改意思」（`FEEDBACK.md` 行 27＋行 56：2026-11-28 L2A 提炼件验收、2026-12-03 v1.5 合入前独立审查，两次不同事件），v1.6 升格 |

备选谱系：

| 备选 | 适用条件 |
|---|---|
| with-key 任务断言世界状态 | 换模型重跑差异即回归信号；录制回放只保 plumbing 测不了行为变化（dsh§5 P1-5 卡片结论；dsh BENCHMARK.md:3 缺位示例：全文 3 行只讲隔离运行、无行为断言） |
| shadow mode 试用期（书中示例：跑一季、推荐被接受且效果好达 95%，才可能对低风险项带抽查放权） | 放权前评测（AISec p.34-35；Retail p.854；Retail p.679 自治分级） |
| score_with_budget Pareto | 成本敏感场景须同时公布 (success, latency, cost)（PySys p.262-267） |

何时选备选：默认外置断言＋分层验证；无世界状态可断言时才降档到 LLM 判定并明示风险档。

### D12 框架选择

| 选定方案 | 一句话理由 | 书页出处 | 项目参照 |
|---|---|---|---|
| 原型期单 agent loop（裸 SDK/自研 harness）；框架不是架构——state model、tool boundaries、data contracts、safety rules 四件套才是本体；自研取向＝头部玩家转向 harness 可发布包（P2§4 D12 卡片结论；pi-mono§D1／dsh§D12 为两例）；Plugins, not loop changes（扩展成本与循环稳定性解耦）；选框架先看记忆与可观测是否独立成章（P2§2 #13） | 六强对比表 Best for 列四家按云绑定（Strands/AWS、ADK/GCP、SK/Azure、AutoGen/微软），中立维度着墨少（本档作者评价）；框架 API 是快照不是真理（LCEL 从主推到不推荐、Agent 模块三代更迭：早期 ReACT→v0.3 迁入 LangGraph 重写→v1.0 以 Agents 重启）；原语会整代标记弃用（仍保留支持）＝迁移税 | Roadmap p.9, p.10；Building p.45-55；LangChain p.700, p.632 | pi-mono README.md:15（pi-mono§D1；内核仅 6 文件、agent-loop.ts 952 行为 pi-mono§D1 卡片数据；零框架；内核零外部依赖见 pi-mono§D12）；dsh AGENTS.md:140（dsh§3，「Plugins, not loop changes」写死为硬规则）；P5§4（框架三档形态：重型 Registry/正交插件/单文件极简 ×选型三变量：扩展×组合×维护；原语整代废弃 adk 3.5:96，「标记弃用、仍保留支持」是 adk 源文措辞） |

备选谱系：

| 备选 | 适用条件 |
|---|---|
| 显式图（LangGraph 类，配 checkpoint/审计） | 流程稳定、需 replay/time-travel（time-travel 为 LangGraph 术语）后再迁移（Roadmap p.9, p.10） |
| 按云站队 Strands(AWS)/ADK(GCP)/SK·AutoGen(微软) | 云绑定优先时（Building p.45-55） |
| 作为库取内核（agent-core＋ai，必要时加 mcp/codemode/schema） | 嵌入自有产品；内部包精确锁版本整套同升（pi-mono§4 判断二） |
| crewAI 双引擎并存（Crews 自主＋Flows 事件驱动） | 「确定性外壳包住自主内核」的 2026 共识形态（P2§3 #4；P2§5 #8） |

何时选备选：先问三件事（确定性 workflow 还是自主对话/几个 agent/工具多复杂），品牌放最后；选框架先看记忆与可观测是否独立成章（P2§4 D12）。

### D13 部署与运维

| 选定方案 | 一句话理由 | 书页出处 | 项目参照 |
|---|---|---|---|
| 生产线钉版本 never latest；lineage 五项（数据指纹/git SHA+环境/config/eval/上下游产物）任何决策可重放、一个 flag 回滚；幂等键让重试无副作用＋Saga 补偿事务逆序回滚（补偿逻辑设计期就要有）；多供应商韧性五层（L1 重试退避→L2 profile 切供应商→L3 AI gateway→L4 账户池化→L5 本地兜底，团队>10 人加 L3）；可观测 day zero（trace_id/agent_id/model_version 结构化日志＋token 消耗＋语义漂移分数；尾部采样错误 100%/正常 ≈1%＋error budget 自动回滚）；能力声明＋中心分区器（P5§4）；昂贵调用前计费 dry run（P5§4）；台账时刻不得估写——只取 `date`、文件 mtime 或 transcript 时间戳（本档回流教训，v1.2 升格）；权限判定器（auto 模式分类器）限流时只读通道保持可用——判定器自身是会故障的依赖：写类与执行类调用被挡即 fail-closed、稍后重试，核对类工作改走只读工具（本档回流教训，v1.3 升格） | 部署后补装补偿易漏边界；协调平台多含工作流内 Saga，跨 turn 补偿少见；估写的时刻与实测相差一两分钟到半小时上下，事后要靠 transcript 逐条改正；判定器限流不是小概率事件——同一会话主 transcript 三天被挡 96 次（Bash 71／Write 11／Edit 7／Agent 4／SendMessage 3），同期 Read 调用 877 次零被挡（2026-11-26 至 11-28，只计主 transcript） | PySys p.271-276；Retail p.782-784；Building p.315-317；Codex p.260-263 | P5§4（能力声明＋中心分区器是异构扩展通用式；配置热更新 blue/green＋旧代 drain 不杀会话；计费 dry run）；qda qda_agent/run_config.py:674-676（GPU 预算＝墙钟折算）＋sched/config.py:82-85（超期任务不再启动、deadline 后 judge 任务有 grace 窗口）；「卡闲置也计费」是 qda§2.7 卡片结论）；dsh packages/session/session-persistence-jsonl/README.md:77（dsh§D13，每批 append 在 fsync 之后才 resolve、torn tail 可恢复）；本机回流教训「台账时刻不得估写」（`FEEDBACK.md` 行 18＋行 20：2026-11-26／11-28 两次独立实证，v1.2 升格；取时刻三法与「transcript 记 UTC、本机 +8h」见行 20）；本机回流教训「判定器限流时只读通道保持可用」（`FEEDBACK.md` 行 11＋行 48：2026-11-26 首证、11-27 与 11-28 再证，v1.3 升格） |

备选谱系：

| 备选 | 适用条件 |
|---|---|
| vLLM continuous batching＋OpenAI 兼容 API 自托管 | 「别自研」生成服务器；感知速度优先（PySys p.283-285）；边缘 FastAPI＋SSE 流式 |
| 边缘推理＋云编排混合 | <100ms 目标（Retail p.409，面向顾客的动态 ESL 价签等交互）；店内网络与云边混合（Retail p.711-713） |
| 熔断器 out-of-tree 插件（监听 agent/pre-step＋agent/request-error） | 不改 agent-loop（仓规 Plugins, not loop changes）；阈值必须是 Config 字段（dsh§5 P0-3，写法照抄 compaction-basic 双监听者） |

何时选备选：延迟预算/数据驻留/成本曲线三者之一触发即离开纯云 API 拓扑；循环预算与熔断一律走插件层不碰内核。
⚠ 反面锚：codex metrics_exporter 默认值为 Statsig（exporter／trace_exporter 默认 None）——默认把指标交给厂商（本档作者评价）；重试有、局部熔断有、跨 turn 补偿少见（codex cr/config/src/types.rs:655-657，codex§2.13）。

### D14 落地形态

| 选定方案 | 一句话理由 | 书页出处 | 项目参照 |
|---|---|---|---|
| 采用走 checklist 而非热情：五维 readiness（process/technology/data/governance/people）＋四阶段 pilot（日志捕获 agent 推理与置信度＋rollback）当立项评审表；垂直行业按业务节律多时钟架构重塑拓扑（如零售：战术层按周做补货优化、实时层按小时调整执行，Retail p.275；定价可按日乃至小时更新，Retail p.905）、<100ms 交互逼推理下沉边缘；维护常含收权（冻结 last-known-good＋封堵漏洞）；模板认证换认证规模（可变范围限窄时可由模板认证替代逐 agent 认证；源文注明非所有情形成立） | 行业形态先例各有铁律（helpdesk check→redact→route；autonomous ops＝runbook 状态机＋内置刹车，LLM 拿不到钥匙）；信任体系才跟得上生产体系 | Dummies p.333-336；Retail p.409, p.275, p.905；Mesh p.362-363；PySys p.374, p.424；Retail p.753-754, p.865 | P5§4 卡片（低代码编排平台与「控制/执行平面分离」各是一种产品定位；语音打断/犹豫/续说是文本没有的交互维度；文档即程序＝零编译分发）；qda qda_agent/cli.py:485-506（qda§2.12；CLI＋配置驱动批处理；单机 Linux／bubblewrap≥0.10／Landlock ABI 4 见 qda§2.12 卡片）；dsh§D14 卡片结论（审计原语已具备但没给治理层） |

备选谱系：

| 备选 | 适用条件 |
|---|---|
| headless/SDK 嵌入（print/JSON/RPC 三种 headless 形态＋进程内 SDK，pi-mono§D14） | 产品集成第一梯队（本档作者判断）——但 SDK 会话不加载内置扩展、可手动加回（pi-mono packages/coding-agent/docs/sdk.md:116，pi-mono§D14） |
| 多租户平台化 | 需配额/治理时——dsh identity 包自述为 anonymous identity（dsh AGENTS.md:58），本档作者据此认为多租户需另补身份与策略层 |
| app-server 协议集成 | 一内核多前端（codex§2.12 卡片口径）：app-server v2 为官方活跃开发面（codex AGENTS.md:269），但 CLI 子命令仍标 [experimental]（codex cr/cli/src/main.rs:169-170），pin 版本前自行评估 |

何时选备选：按「用户数×治理需求×延迟预算」定形态；研究者工作站是合法极小形态，不为叙事升级为平台。

---

## §3 场景适配矩阵

### ① 六分化谱系 × 推荐（p5 §3 六谱系＋四审计补证）

| 谱系 | 两端形态 | 选 A 当 | 选 B 当 | 项目锚 |
|---|---|---|---|---|
| 1 自主性 | A 自主工具循环（DeepResearch）↔ B 纯确定性（asta-theorizer）；中间档 supervisor 受控派发/固定阶段管线 | 任务开放、判定可外置、预算充足 | 阶段可枚举、路径可预定义、出错代价高 | 乙 §6 最完整＋甲 §10 同构（P5§3 谱系 1）；codex＝自主+有界（编排权交模型自组织、限额深度预算由 harness 强制，codex§2.10）；qda＝固定阶段管线极简版（一条 goal 反复重发、无规划器无编排，qda§2.2）；dsh ralph＝supervisor 受控派发（dsh§D6） |
| 2 安全姿态 | A IDE 派信任人监屏 ↔ B 研究派信任隔离；中间档 CLI 信任版本控制/平台信任策略层/引擎派信任语法约束（TRT-LLM 生成侧强制；P5§3 谱系 2 归纳） | 开发者在环、交互式、可随时接管 | 不可信输入＋holdout、无人值守 | 乙 §3 四象限＋甲 §3 第五种（P5§3 谱系 2）；qda＝研究派最深实现（本档作者评价；judge 隔离六件套互相咬合是 qda§2.5 卡片结论）；pi-mono＝CLI 派极端变体（本档作者评价）：把本地用户账号及其可写文件划进与进程同一信任边界、依赖用户只装可信扩展（pi-mono SECURITY.md:11-12, 19-20，pi-mono§D8）；codex＝IDE 派＋厂商托管（OS 沙箱＋Guardian；本书归类，见 P5§3 谱系 2）；claw-code 声明式策略引擎＝平台派新证（P2§3 #7 卡片结论） |
| 3 动作表达力 | A 代码即动作（smolagents/exec_js REPL）↔ B 结构化调用（TRT-LLM/native 原语） | 表达力优先、沙箱代价可付、组合空间大 | 安全优先、动作面要可枚举审计 | 甲 §3↔乙 §8 同构（P5§3 谱系 3）；codex code-mode＝厂商实现：模型只见 exec/wait 两工具、在 V8 isolate 里编排嵌套工具——往返次数与 schema 数同时下降，代价是把 V8+JIT 引入信任域（codex§2.8） |
| 4 编排表达力-成本 | A 最小原语（openai 两件）↔ B 通用图/超步引擎（adk/msaf） | 心智负担/迁移税敏感、流程简单 | 复杂依赖图、需全生命周期回调拦截 | 乙 §2（P5§3 谱系 4，表达力与心智负担/迁移税严格正相关且原语整代废弃）；crewAI 双引擎并存（Crews 自主＋Flows 事件驱动互组）是 2026 共识形态（P2§3 #4；P2§5 #8）；codex 默认深度 1/并发 4 的保守默认值是成本意识侧证 |
| 5 断言哲学 | A 外置确定性验证/代码化断言 ↔ B 内置 LLM 视觉判定 | 世界状态可机器判定 | 只有视觉/主观质量可判（接受最不可靠档） | 乙 §8（P5§3 谱系 5，「谁来判对错」三档可靠性排序为卡片口径）；dsh「验证对象是世界不是自报」（docs/testing.md:35）；claw-code Green Contract 四级绿度＋TestCommandProvenance 把断言做成证据数据结构（P2§3 #7 卡片结论）；qda judge 只回标量读数＝外置判定研究级实现（qda§3.1） |
| 6 工具粒度 | A 函数级（hello-agents）↔ B 进程级 CLI 即工具（CLI-Anything）；第四种＝文档级技能（superpowers，description 即检索面 CSO） | schema 可全量预载、需精细组合 | 工具面小到可整体审计、发现靠文档 | 甲 §2（P5§3 谱系 6，粒度越粗发现机制越靠文档而非 schema）；qda＝进程级极致（白名单动词 14 组件全薄客户端，qda§2.3）；codex 六态暴露矩阵解「粒度×上下文成本」耦合（codex§2.4）；P2§3 #2（superpowers） |

### ② 场景 × 落点（四仓适合/不适合＋书侧场景素材合并）

| 场景 | 推荐形态 | 反例（谁在此翻车） | 锚 |
|---|---|---|---|
| 可信开发者本地仓内编码迭代 | CLI/IDE 派 coding agent（一内核多前端，codex§2.12 卡片口径） | 拿它做企业 RAG 问答（codex§3 列为不适合场景）：codex 无向量检索栈（core 仅 bm25 词法依赖）、记忆工具是子串匹配（codex cr/ext/memories/src/tools/search.rs:61） | codex§3；pi-mono§3；dsh§3；codex cr/core/Cargo.toml:20＋cr/ext/memories/src/tools/search.rs:61（codex§2.9） |
| 不可信输入×私有数据×无人值守 | 研究派隔离：judge 隔离＋宿主不跟随 agent 路径（qda§2.5 卡片结论） | dsh 默认组合 Trifecta 三腿全开（dsh§3 卡片结论：全盘只读／tool-web 默认开／网络不在沙箱词表） | qda§2.5；dsh packages/sandbox/sandbox/src/index.ts:24-29＋packages/sandbox/sandbox-local/src/profiles.ts:30-36＋packages/bundle/web-app/presets/standard.patch.yml:118-122（dsh§3） |
| 结构化、可验证、低道德载荷的规模化任务 | 给 agent 自治（机械迁移 pattern-matching 是优势） | 情绪语境/伦理灰区/分布外新问题/突发高危硬上 agent（不适合十条） | Codex p.811, p.821；Dummies p.162, p.326-327（TrialGPT 归入本档是本书归类） |
| 路径可预定义的业务流程 | workflow 五模式（prompt chaining/routing/parallelization/orchestration/reflection） | 把 ReAct 循环包装成 deliberative agent（本档作者判断） | Mesh p.63-78（五模式 p.64-72）；Theories p.45 |
| 事务性运维与固定流程业务 | 确定性编排外壳包住自主内核 | 需要 Saga 补偿却部署后补装（易漏边界）；固定流程裸交自主 agent | Building p.315-317；Mesh p.63, p.78；codex§3（不适合行）；P2§5 #8 |
| 强机密/合规/气隙环境 | 钉版本＋审计留痕（PySys p.272, p.276）；自托管（做法见 PySys p.283-285；用于强机密环境系本书推断）；遥测默认关（本书规定） | codex metrics 默认外发 Statsig；pi-mono 默认两处外联＋凭据明文 | PySys p.272, p.276, p.283-285；codex cr/config/src/types.rs:655-657（codex§2.13）；pi-mono packages/ai/catalog/README.md:45-51＋packages/coding-agent/src/core/settings-defaults.ts:31-32＋packages/coding-agent/src/modes/interactive/interactive-mode.ts:1548-1565＋packages/coding-agent/src/core/auth-storage.ts:64,37,105-108＋packages/coding-agent/src/core/model-runtime.ts:248（pi-mono§3） |
| 中文/JSON 密集长上下文 | 修 token 估算口径＋更早压缩 | chars/4 对 CJK／JSON 低估（dsh 原文）——真实 token 高于估算，可能更晚触发压缩（dsh§3 卡片结论） | pi-mono packages/coding-agent/src/core/compaction/compaction.ts:294-298（chars/4，注释自认保守高估）；dsh packages/llm/token-meter/README.md:68＋packages/compaction/compaction-basic/README.md:64（dsh§3；P1-4） |
| 多用户/多机共享 GPU 批处理 | 配额调度＋控制面＋可抢占 | qda 队列是宿主进程里的一个对象——宿主一死全停、无跨节点调度与按用户配额（qda§2.7/§2.11 卡片结论） | qda§2.7/§2.11 |
| 垂直行业落地（retail 类先例） | 按业务节律多时钟架构＋边缘推理云编排 | 「一切走 API」拓扑在 <100ms 店内交互直接失败 | Retail p.409, p.711-713, p.275, p.905 |
| 原型/MVP | 单 agent loop 裸 SDK | demo copy-paste 进生产（state model/工具边界/数据契约/安全规则四件套缺位、框架糖衣掩盖架构空洞，Roadmap p.9） | Roadmap p.9, p.10 |
| 无头批处理需人工审批 | 先补审批应答通道（或降级 allow/deny 策略表） | dsh 无审批应答通道、fail-closed 即拒 | dsh§3；dsh§5 P0-1 |
| 复盘「agent 为什么这样做」 | 「模型可见⟺已记录」日志派生请求（可重建） | 靠有损摘要审计长任务 | dsh docs/architecture.md:130（dsh§3）；codex§2.3（摘要有损不可审计） |
| 按任务型选推理架构 | BDI→复杂推理/长期规划/冲突目标；OODA→快速战术适应；ReAct→工具交互型；常见做法是混合（战略 BDI＋战术 OODA）（Retail p.156） | 单一架构包打天下（忽视任务型差异） | Retail p.155-156（选型决策表） |
| 按场景选 harness 工具 | kernel 级隔离→Codex CLI；复杂可编程合规→Claude hooks；预算硬约束→Antigravity/OpenCode；vendor 中立→OpenCode；「永远不要只让一个模型看过就 ship 代码」 | 单工具单模型押注一切场景 | Codex p.92-93（场景→工具决策框架）＋p.113-114（Multi-Tool Pattern 三层栈） |
| 判断「该不该做成 agent」 | 复用谱系 function→API→agent——agent 是新的「复用量子」，值得当公共资产复用才做成 agent（本档作者判据） | 为叙事把一次性逻辑做成 agent | Mesh p.188-189 |

**一行汇总（书侧共识判据，抄 L1-books §3）**：先问任务的可验证性与风险档位，再选形态——路径可预定义用 workflow 五模式；歧义大归人（conductor/人审）；规模化、可验证、低道德载荷才给 agent 自治（且按请求路由模型档位与自治级别）；垂直行业按业务节律/延迟预算/合规要求重塑拓扑。

---

## §4 反模式库（46 条）

两份取材表 §2 合并去重，分四类。每条＝反模式｜为何致命｜锚｜规避法一句话。「为何致命」「规避法」两栏是本档作者的论断与本书规则；「锚」只支撑其中的事实部分。

### 4a 设计类（定位/叙事/架构选型）

| 反模式 | 为何致命 | 锚 | 规避法 |
|---|---|---|---|
| 用 prompt 当安全边界（security through text） | 压力下必失效 | AISec p.27 | 一切约束落到 prompt 之外的程序化闸 |
| 把 ReAct 循环包装成 deliberative/符号推理 agent（本档作者判断） | 教科书级 deliberative agent 截至该书写作时「尚不存在」，选型被注水叙事误导（本档作者判断） | Theories p.45 | 按证据问：有无循环决策＋工具使用 |
| demo 代码 copy-paste 进生产 | state model/工具边界/数据契约/安全规则四件套缺位，框架糖衣掩盖架构空洞 | Roadmap p.9 | 上生产前过四件套清单 |
| swarm 架构部署后再谈控制 | 部署后对集体结果的细粒度控制往往变弱 | Dummies p.316 | 交互规则须在部署前定 |
| 速度崇拜：循环快＝竞争优势（OODA 288 倍论） | 忽略对手也自动定价时的博弈均衡（价格战） | Retail p.130 | 竞争优势按博弈均衡算，不按单边速度 |
| 把模型当系统（新模型＝更强 agent、模型解释一切好坏） | 导致错误投资方向——多数 agent 失败诚实检视后是配置失败（SDLC p.31），通常先查 harness，再考虑换模型（Building p.89） | SDLC p.26, p.31；Building p.89 | 失败先按 context/constraint/verification/planning 四分类归因（Building p.115-116） |
| 无实质收益拆多 agent | 选错编排模式是 SDK 流水线最常见的架构错误；过早拆分只增加 prompt／trace／审批面，收益无保证 | Codex p.831, p.833 | 拆分前过能力/策略隔离、prompt 清晰度、trace 可读性检查 |
| 把行业「agentic」案例当 agent 系统引用 | COiN（信贷合同解析）／HSBC 反欺诈用的大数据分析多是没 agent 的 ML 系统（本档作者判读） | Theories p.276, p.279 | 引用前问「有没有循环决策＋工具使用」 |
| 出身/主题分类当结论用（含 star 通胀、按标签读生态数据） | 系统性高估/误判能力——两套独立数据同结论 | P5§5（跨册 ≥7 例）；P2§5 #12, #15 | 分类只排队；结论前按仓实际形态重判＋readme_head 抽验 |
| 记忆系统选型按文档密度 | 重要度与文档密度倒挂——旗手仓的 wiki 极薄（letta 三层记忆/Core/Archival/Recall） | P2§2 #15；P2§4 D5 | 选型先看源码与骨架证据 |
| 章节骨架≠实现质量：wiki 可能把愿景写成现实 | 按 DeepWiki 骨架做选型＝拿二手愿景当实现证据 | P2§6 边界1 | 决策必须抽样回源码（P2§3 的 8 仓核实法） |

### 4b 实现类（落地缺陷，四仓审计缺点项为主）

| 反模式 | 为何致命 | 锚 | 规避法 |
|---|---|---|---|
| MCP 全量预载工具定义（5 个 server 吃 50,000 tokens） | 5 个 MCP server 可能在首条 prompt 之前就占掉 50,000 tokens（CC p.302；按 256K 窗口约两成，本档作者换算） | CC p.301-302 | 能力定义向 skill 懒加载看齐 |
| 迭代中途动态增删工具表 | 后续所有 action/observation 的 KV-cache 失效，模型还引用已删除工具 | Building p.74 | 工具表在任务内冻结 |
| 环境变量默认全量继承进模型子进程 | 宿主 API key 原样可达，Trifecta「私钥」一角默认敞开；默认排除模式 *KEY* 被同默认值关闭 | codex cr/protocol/src/config_types.rs:261-272（P0-1） | 默认最小继承＋显式白名单 |
| 凭据明文落盘且无默认读屏蔽 | 沙箱只管完整性不管机密性——「模型自己读 auth.json」是现成提权路径 | codex cr/config/src/types.rs:116-126（P0-2）；pi-mono auth-storage.ts:64（P1-7） | 凭据 LLM 零知识＋确定性执行器注入（Mesh p.296-297） |
| 受信 hook 在沙箱外以登录 shell -lc 运行 | 信任闸只保证内容没被偷改，不约束运行时权限：装插件＝装一段用户全权限代码 | codex cr/hooks/src/engine/command_runner.rs:386-413（P0-3） | hook 的运行时权限与内容同审 |
| 「审批触发靠模型自觉」的默认策略 | 把是否询问用户交给被监督者决定，硬边界只剩沙箱 | codex cr/protocol/src/protocol.rs:993-996（OnRequest 语义） | 审批由 harness 强制触发 |
| 无处理器即放行：fail-open 默认 | 零审批＋bash 继承凭据＋上下文文件无门控三叠加，「陌生仓库跑一条注入」是默认最大损失面 | pi-mono packages/coding-agent/src/core/agent-session.ts:728-730（P0-2） | 默认 fail-closed |
| 循环本体零预算＋always 重试无上限 | 失控无界、账单不可预期（死循环烧 token 是真实资金风险） | dsh§D3（六个包的 src 目录 grep 预算字段零命中）＋dsh packages/llm/llm-retry/README.md:12（always 重试到成功或取消为止）；Building p.89 四类预算 | 四类预算（steps/tokens/cost/wall-clock）harness 强制＋重试硬上限＋降级接管路径 |
| token 估算用 chars/4，对 CJK／JSON 低估 | 中文／JSON 密集任务的真实 token 高于估算，可能更晚触发压缩（dsh§3 卡片结论）——成本与稳定性双输 | pi-mono packages/coding-agent/src/core/compaction/compaction.ts:294-298（chars/4，注释自认保守高估）；dsh packages/llm/token-meter/README.md:68（自述 CJK 与 JSON 在 chars/4 下被严重低估；同义另见 Dev Note 第 158 行；P1-4）＋packages/compaction/compaction-basic/README.md:64 | 按语系校准估算器 |
| 幻觉写进长期记忆 | 幻觉入库会形成反馈循环（Roadmap p.14）；污染比缺失难清理系本档作者判断 | Roadmap p.14 | 只存能 justify 的内容＋decay＋冲突消解 |
| 记忆合并交给模型子 agent 且难以回退 | 一次坏合并会影响此后所有会话；rollout 追加写天然幂等，记忆合并不是（codex§2.9） | codex cr/memories/README.md:111-119（P1-2）＋cr/rollout/src/recorder.rs:1757-1759 | 合并可逆＋幂等 |
| 用到模型目录外的 slug 时能力成批降级 | 只留一条 fallback 元数据告警，code mode／多 agent／搜索／补丁工具消失、远程压缩退回本地摘要（按 provider 判，非 OpenAI／Azure 提供方才退），集成方难以诊断「功能变弱」（审计判断） | codex cr/models-manager/src/model_info.rs:98-150＋cr/model-provider/src/provider.rs:461-468（P2-2） | 自定义能力目录（model_catalog_json）＋启动时输出能力差异表 |
| 污染扫描跳过大文件 | .safetensors 与 >64MiB 不扫，与论文「每个可读文件都扫」（QDA 论文第 17 页）不符——留下数据泄漏口（本档作者判断） | qda qda_agent/judge/contamination.py:50,142-149（P1-1；qda§2.13 #10） | 扫描覆盖面与声明一致 |
| 强制机制默认关闭（安全开关倒置） | 隔离级别默认 none（作业裸跑）；论文里的硬约束「checkpoint 由队列作业写出」（QDA 论文第 19 页）在发布版默认不强制——默认用户拿到最弱配置 | qda run_config.py:232（默认 none 级）＋isolation/levels/none.py:111-122（P0-1）＋judge/config.py:488,492（收据链默认关）（P0-2） | 安全默认开，降级须显式 |
| 网络不在沙箱词表内 | 沙箱只管文件效果：bwrap 参数无 --unshare-net，而 tool-web 默认开——注入后的外带通道不受沙箱限制（审计判断） | dsh packages/sandbox/sandbox/src/index.ts:24-29＋packages/sandbox/sandbox-local/src/profiles.ts:16-23＋packages/bundle/web-app/presets/standard.patch.yml:118-122 | 沙箱词表必含网络 |
| bash 工具无默认超时 | 一条 sleep infinity 挂死整个会话与 RPC 管道 | pi-mono packages/coding-agent/src/core/tools/bash.ts:41（P0-1） | 全工具默认超时 |
| 指标与安装遥测默认外发厂商端点 | codex 指标导出默认发往 Statsig；pi-mono 启动即向 pi.dev 报安装（分析开关默认关）；合规环境靠部署方记得加 --offline 不是安全设计（审计判断） | codex cr/config/src/types.rs:655-657＋cr/otel/src/config.rs:9（P1-3）；pi-mono packages/coding-agent/src/core/settings-defaults.ts:31-32＋packages/coding-agent/src/modes/interactive/interactive-mode.ts:1548-1565＋packages/coding-agent/src/main.ts:614-616（P2-11） | 指标与安装遥测默认关，首次运行征询 |
| 审计记录落在被审计方可写路径 | judge 账本（run_dir/judge/ledger.jsonl）不在受信摘要清单里；none 级作业裸跑、agent 可写，改动不会被摘要校验发现——事后审计的地基失效（审计判断） | qda isolation/trusted.py:177-207（受信清单不含账本；P0-4）＋judge/ledger.py:3（账本落点）＋run_config.py:220-223（摘要校验是检测非预防，检查记录另落 run_dir/trust.jsonl）＋isolation/levels/none.py:111-122 | 账本只在信任侧可写 |
| serve 段是宿主沙箱外执行面 | 候选的 serve 段在宿主上、沙箱之外生效，只靠白名单键值把关——本档作者判断：相当于一条受白名单约束的沙箱出口 | qda judge/intake.py:392-418＋packages/qda-quant/src/qda_quant/output/serve_policy.py:1-12,41-82（qda§2.5） | 全路径过同一信任边界 |
| 关键路径压在单作者／单进程上 | bus factor 与单点故障直接决定可运营性上限 | pi-mono 单作者 56.6%（pi-mono§1）；qda 单机队列、宿主死全停（qda§2.7） | 关键路径去单点＋控制面 |

### 4c 流程类（开发/协作/文档）

| 反模式 | 为何致命 | 锚 | 规避法 |
|---|---|---|---|
| PR 描述写于实现之前 | 消息-代码高度不一致（high-MCI）的 PR 里最常见的失败模式（45.4%）是「描述声称了未实现的改动」；该书作者归因：多数 agent 在实现之前或初期就写描述 | Codex p.747 | 一切声明产出于事实之后并可校验 |
| 奖励「完成」惩罚「未完成」的测试套件 | 多数测试套件奖励完成、惩罚未完成，等于训练团队在本该用 Suggest 的任务上滥用 Full Auto | Codex p.740 | 先修激励结构再放自治权 |
| CI/锁文件/子代理用 chat-latest 动态指针 | 指针前进即换模型，可能改变输出格式或令牌成本（本档作者推断）；长任务跨会话期间指针前进，会作废 prompt cache | Codex p.258-259 | 一切引用钉版本 |
| 逐次 HITL 审批不分级 | 第 10-15 次后 consent fatigue 无脑点同意——以高昂代价换虚假安全感 | DataEng-AWS p.114 | 风险分级＋批量豁免低风险类 |
| 完成判定未外部化：worker 自报即完成 | 完成与否由 worker 自报、不作独立核验；生成者自评收尾＝作弊 agent 白拿通过（本档作者推断） | dsh packages/experimental/tool-ralph/README.md:12（P1-6） | 回执只是线索，主会话独立抽验记账（P6.A1） |
| AI 代码未经人评进 PR | anti-pattern；provenance 缺失 | AISec p.31-32 | commit/PR 标注 AI 使用与 prompt |
| 文档落后源码成系统性漂移 | 引用未验收文档＝传错锚；论文描述的强制在发布版变建议或默认关 | codex§2.15（9 条）；pi-mono§2 末（6 条）；qda§2.13（15 条论文-源码差） | 文档当导航，结论回源码 |
| 卡面自计数字与主数据表分解不符 | 口径漂移使汇总失真 | P2§6 盲区6；P6.E18 | 汇总口径回主表核对＋写明采信口径 |

### 4d 评价类（评测/证据/引用）

| 反模式 | 为何致命 | 锚 | 规避法 |
|---|---|---|---|
| tautology 式 LLM 生成元数据（「Customer 列描述客户」） | 是搜索障碍而非增强 | Catalog p.40 | 验收标准＝positive discrimination 而非通顺 |
| 「LLM 审 LLM」同一模型自查互评 | 验证者与生成者共享盲区（本档作者判断；原书只说不要同模型互评） | AISec p.29, p.33 | 至少换模型，更优是带外自动化测试 |
| 引用已腐烂基准分数当门禁 | SWE-bench Verified 因测试缺陷＋训练污染停报 | Building p.335 | 引用基准分先查审计状态 |
| 「XX is the only…」式排他性选型话术 | 厂商书（O'Reilly 与 PingCAP 合作，作者是 PingCAP 联合创始人；约 8.5 万字符）全文检索无 control group／benchmark／comparison | DataArch s.6 第 590 行（行尾原句）；立场见版权页合作声明与作者简介 | 选型论证按此样例甄别 |
| 一次性评测保长期对齐 | reward hacking/表征漂移需定期比对 | Theories p.411-412 | 定期 alignment check＋行为基线比对 |
| 逐次关键词探测当守卫 | 对 agent 输出做关键词探测会让作弊 agent 通过；守卫只有让回归失败才算守卫 | dsh docs/testing.md:35,40（dsh§D10） | 断言世界状态，不断言自报 |
| persona 指令可操纵 LLM judge rubric | 评审者自身是 LLM | AI-Scientist 2.6:308（P5§1 #14） | judge 契约（结构化模板＋regex 抽取＋失败默认判错，P5§1 #5）＋judge 只回标量（qda§3.1） |

---

## §5 自进化回路

### 5.1 版本协议（照 FEEDBACK.md 回流协议改写）

- **条款生命周期**：`待证`（仅一次实证）→ `已升格`（≥2 次独立实证，写入本档或 L2 skill）→ `已退役`（被否定，保留证据）。**二次实证才升格为方法论条款，一次否定即降级并保留退役记录。**
- **回流行格式**：`| 日期 | 线/仓 | 教训一句话 | 证据（路径/锚） | 类型（新增/修正/否定 条款#） | 建议落点（D 维/skill 条款/工具检查项） | 状态 |`。类型列的「否定」有两种写法：推翻账本内某一行写「否定 行 N」（或「否定上一行」，N＝被否定行的文件行号），只推翻 skill／P 卡里的条款写「否定 P6 #N」；否定行的 `状态` 列写它自己的状态，否定链按引用链跟到底、链上的否定行不算实证。账本只在末尾追加、不在表前插行（「行 N」引用的是文件行号）；细则见 `FEEDBACK.md` 文头（2026-11-28 钉版）。**独立实证的口径与更正记法**（2026-11-30 钉版；会话默认处置，用户可改）：巡检数独立实证只看日期与线/仓两格，两格都相同的行只计一次；裁定按事件算——同一个事件的再次记述不算第二次，这种行照抄首证行的日期与线/仓两格，巡检也只计一次，两边一致（照抄日期的行，在 `--since` 晚于首证日的巡检里不出现，要看全量输出）；不同事件算独立，同会话同日也行，状态格与 CHANGELOG 写明「同会话同日」。巡检不认「同会话同日」：线/仓字串也相同的（行 31、行 46 就是），巡检只计一次、这两行不成候选，由会话按本节裁决；线/仓字串不同的（行 40、行 50 就是），巡检计两次、可以列成候选，这种候选同样按本节裁。表内某格事后改准的，在 `FEEDBACK.md` 文头约定段追加一句带日期的更正说明，不在表尾追加「勘误 行 N」类型的行——巡检不认这个类型，会把它当成一条新教训（类型写成「修正 行 N」「修正上一行」这类指向账本内某一行的，才会挂到那一行名下；挂上去之后算不算第二次实证，仍按上面的两格口径）
- **合入动作**：升格条款按建议落点写进本档对应节（D 维→§2 该小节重算；反模式→§4；世界观级→§1）；**本档版本 +1 并在 CHANGELOG 记一行**。
- **触发**：cron 定期（每周）扫账本＋事件触发（同一条款被二次实证或被否定时立即）。
- **度量**：每条条款记「被引用次数/被违反后损失次数」；违反成本高的优先工具化（进 P6.G lint 表→L2 skill 检查项）。
- **账本现状**：v1.4 合入时（2026-12-02）账本 46 行，其中 16 行已升格、30 行待证（口径＝`tools/feedback_patrol.py` 统计行，第六次巡检实跑，2026-11-30，主文档落盘时账本未再变（同批账本补丁随后追加行 55）；v1.3 合入时 2026-11-28 为 41 行、14 行已升格、27 行待证；取代此前的 `grep -c '^| 2026-' FEEDBACK.md` 行数口径——2026-11-26 时为 11 行、3 行已升格；此后账本继续追加，现状以巡检输出为准）——本战役自身就是回路的首批实证。

### 5.2 回流入口清单

| 入口 | 形态 | 说明 |
|---|---|---|
| `FEEDBACK.md` 回流表 | 唯一记账入口 | 任何 agent 线发现新教训或推翻旧条款即追加一行；状态三档流转（见 5.1） |
| P6 §J 条款体系 | 条款号源 | A-H 分域（完成判定外部化/派发条款/中断与限流/多实例与并发/口径与度量/可工具化/反幻觉与核实），回流行以条款号引用（如 P6.A1、P6.E18） |
| L3 管道接口 | 接口位（后续 skill 化任务实现） | L2 skill 引用本档 §2/§4 条款做路由与 lint；L3 定期把 FEEDBACK 待证条款的二次实证回流进 §1-§5 对应节并触发版本+1。本节只留接口位，不预写实现 |

### 5.3 本文档自身的更新规则

| 节 | 何时重算 | 动作 |
|---|---|---|
| §1 世界观 | 新收敛轴二次实证，或既有总律被一次否定 | 增删条目保持 ≤14 条；首末两条为定位锚不轻动 |
| §2 D1-D14 | 落点为该维的回流条款升格；或新审计/新 P 卡带来更强锚 | 重算该小节主表四列（换更强的证据）；版本+1 |
| §3 场景矩阵 | 新审计（audits/）或新 P 卡验收 | 追加场景行；翻车反例优先入 ② 表 |
| §4 反模式库 | 回流「类型=新增」条款二次实证 | 入库并归四类；被一次否定的反模式移除并在 FEEDBACK 留退役记录 |
| §5 本节 | 协议变更 | 同步 FEEDBACK.md 头部协议 |
| §6 证据索引 | 新书卡/P 卡/审计/论文精读验收 | 加行 |

冲突处理规则（同头部）：任何来源冲突——项目侧实证优先、书侧理论补足；冲突处在对应小节以「⚠ 反面锚/冲突注」标明两侧锚。**合入补丁的写前断言（本档回流教训，v1.5 升格）**：对定稿文档打一次性补丁，脚本开头先断言再写回——总行数等于预期、每个旧片段在行内与全文各恰好一次、改动行集合＝预期清单、未列出的行逐字不变、竖线数不变、写回后回读相等，写完另核 md5 与字节数；同一行有多处改动必须串行叠加（后一处从前一处的改后行出发），并逐处断言「新片段在改后行内恰有一次」——v1.3 合入补丁每处都从原行出发写回同一行，两个主表行各三处只剩最后一处，而旧片段恰一次、竖线数、改动行集合这些断言全过。「前 N 行逐字不变」这种写法会假报（改动行就在前 N 行内）。

---

## §6 证据索引（四层素材账）

### 6a 书卡（15）

| 素材 | 主要贡献维度 | 路径 |
|---|---|---|
| Agentic AI for Dummies（Dummies） | D1 三层定位器、D8 swarm 控制、D14 采用 checklist | `books/agentic-ai-for-dummies.md` |
| Agentic AI Theories & Practices（Theories） | D1 L1-L5 自主阶梯、D7 MAS 证据边界、D11 归因台账 | `books/agentic-ai-theories-practices.md` |
| Agentic Coding with Claude Code（CC） | D3 上下文工程四操作、D4 懒加载、D6 显式 to-do | `books/agentic-coding-claude-code.md` |
| Agentic Mesh（Mesh） | D1 分界判据、D6 task plan、D7 三原子分工、D8 secrets 零知识、D14 enterprise-grade | `books/agentic-mesh.md` |
| AI Security Engineering（AISec） | D8 整本（Trifecta/权限模型/tiered autonomy）、D10 provenance | `books/ai-security-engineering.md` |
| Building Agentic AI Systems（Building） | D2 请求级路由、D3 harness 工程、D4 工具契约、D11 基准腐烂、D12 横评、D13 幂等/Saga | `books/building-agentic-ai-systems.md` |
| Building AI Systems in Python（PySys） | D5 Compress or Die、D11 AL0-AL3、D13 lineage 五项、D14 行业铁律 | `books/building-ai-systems-python.md` |
| Codex CLI Agentic Engineering（Codex） | D2 模型选择、D3 压缩、D4 延迟暴露、D10 AGENTS.md、D11 Tier 验证、D13 韧性五层 | `books/codex-cli-agentic-engineering.md` |
| Data Engineering with GenAI on AWS（DataEng-AWS） | D8 HITL 分级、D9 向量库继承数据源风险 | `books/data-engineering-genai-aws.md` |
| Enterprise Data Catalog（Catalog） | D9 元数据/glossary | `books/enterprise-data-catalog.md` |
| Mastering LangChain & LangGraph（LangChain） | D4 docstring 契约、D5 记忆污染、D9 chunk 基础参数、D12 框架快照 | `books/mastering-langchain-langgraph.md` |
| New SDLC & Vibe Coding（SDLC） | D6 双模运行、D10 Factory model | `books/new-sdlc-vibe-coding.md` |
| Roadmap: Agentic AI Engineer 2026（Roadmap） | D1 第一问、D5 幻觉记忆、D12 选型需求与四件套 | `books/roadmap-agentic-ai-engineer-2026.md` |
| Agentic AI in Retail（Retail） | D6 推理四件套、D13 可观测 day zero、D14 垂直先例 | `books/agentic-ai-retail.md` |
| Agentic AI Data Architectures（DataArch） | D5 记忆分层与存储选型、D9 meaning/truth 对齐（文本行锚绑定当前抽取件） | `books/agentic-ai-data-architectures.md` |

### 6b 项目卡（14）

| 素材 | 主要贡献维度 | 路径 |
|---|---|---|
| P1 Claude Code Harness 机制清单 | D3/D4/D8/D10 一手机制（v2.1.261 逆向） | `projects/p1-claudecode-rea-harness.md` |
| P2 agent-repos 生态模式卡 | D5/D12 生态横切＋勘误类反模式（2500+ 仓） | `projects/p2-ecosystem-pattern-card.md` |
| P3 三框架机制对照 | D7/D12（agentscope/camel/MetaGPT understand 产物层） | `projects/p3-understand-framework-compare.md` |
| P4a ZJU-REAL 四仓平台线 | D7/D13/D14（训练算法→可运行 agent 平台） | `projects/p4a-zju-agent-platforms.md` |
| P4b ZJU-REAL GUI-Agent 线 | D4/D11（GUI-Agent 训练与评测） | `projects/p4b-zju-gui-agent-rl.md` |
| P5a 主题抽样·甲册 | 供给半边：D2/D4/D9/D11/D13（工具链与底座 9 主题 27 仓） | `projects/p5a-substrate-topics-card.md` |
| P5b 主题抽样·乙册 | 本体半边：D1/D3/D7/D8/D14（agent 本体与形态 8 主题 26 仓） | `projects/p5b-agent-core-topics-card.md` |
| P5 两册合并综合卡 | 全维：七收敛轴/六分化谱系/D1-D14 供需对照（53 仓）——§1/§3 主料 | `projects/p5-cross-topic-synthesis.md` |
| P6 本机 harness 实战钉版坑 | D3/D10/D11/D13＋§5 回流协议（A-H 条款体系） | `projects/p6-local-harness-lessons.md` |
| P7 闭环搜索 agent（qda） | D1/D8/D11（闭环搜索范式＋换域复用照搬清单） | `projects/p7-closed-loop-search-agent.md` |
| P8 MiniMind 源码级详解 | D2/D9 训练基座参照（全链后训练教材） | `projects/p8-minimind-deepdive.md` |
| P9 MiniMind 同类项目全景 | D12/D14 选型决策表（谱系坐标） | `projects/p9-minimind-panorama.md` |
| P10a Liquid4All 训练侧双仓 | D2/D9（GRPO/FTPO 反 doom loop 训练基础设施） | `projects/p10a-liquid-finetune-antidoom.md` |
| P10b Liquid4All 应用与端侧三仓 | D13/D14（应用/端侧形态） | `projects/p10b-liquid-cookbook-leapsdk.md` |

### 6c 四仓审计（4）

| 素材 | 主要贡献维度 | 路径 |
|---|---|---|
| openai/codex 审计 | D2 降级矩阵、D3 压缩路径、D4 六态暴露、D8 环境继承、D12 app-server v2 | `audits/codex-AUDIT.md` |
| deepseek-harness 审计 | D3 模型可见⟺已记录、D6 plan 语义、D12 插件律、D8 沙箱词表 | `audits/deepseek-harness-AUDIT.md` |
| badlogic/pi-mono 审计 | D2 virtual models、D5 树形会话、D8 fail-open、D12 零依赖内核 | `audits/pi-mono-AUDIT.md` |
| humanfia/qda 审计 | D1 封闭流程开放搜索、D8 隔离六件套、D11 judge 契约、D13 预算折算 | `audits/qda-AUDIT.md` |

### 6d 论文精读（2）

| 素材 | 主要贡献维度 | 路径 |
|---|---|---|
| QDA: Closed-Loop LLM Quantization Design with Agents（arXiv:2611.23388） | D1/D8/D11 闭环搜索范式（agent×GPU 预算、KL 防过拟合 judge） | `papers/qda-2611.23388-DEEPREAD.md` |
| Mapping Networks（arXiv:2602.19134）精读＋复现仓对照 | D2/D9 小模型/端侧低成本适配与复现对照方法 | `papers/mapping-networks-2602.19134-DEEPREAD.md` |

---

## 版本区

### CHANGELOG

- **v1.0（2026-11-27）**：初版。15 书卡＋14 P 卡＋4 审计＋2 论文精读全量合入；两份取材表（`drafts/L1-books-input.md` §1-§4 / `drafts/L1-projects-input.md` §1-§5）为中间层；`AGENT-DESIGN.md`（骨架 v0.1）由本档升格取代——D1-D14 定义并入 §2，逐项选择表回填区完成（§2 主表 14 行全部四列带锚），「实际项目参照系」并入 §6。
- **v1.1（2026-11-28）**：证据包逐锚审查回填——12 包裁决（`drafts/_review-packets/ADJUDICATION.md`：P0 7／P1 33／P2 127，驳回 3）按账本一次性补丁，行内改、保行号；头部补审计卡问题编号与归属读法；7 条 P0 改法见 A-1／C-1／E-1／F-1／G-1／H-1／L-1。
- **v1.2（2026-11-28）**：回流条款首次升格——`FEEDBACK.md` 教训「台账时刻不得估写」二次实证（行 18 首证 2026-11-26＋行 20「再证 行 18」2026-11-28，线/仓不同），按 §5.1 协议写入 §2 D13 主表（选定方案／一句话理由／项目参照三格行内追加；书侧未另补锚）；巡检工具 `tools/feedback_patrol.py`（归组规则 v2）产出该工单。本行之前各行行号不变。
- **勘误（2026-11-28，独立核验 R1 的范围外观察）**：上行「线/仓不同」不准确——行 18 与行 20 的线名同为 agentic-books，不同的只是斜杠后的子场景（台账／账本补丁执行记录）与日期（11-26／11-28）；§2 D13 主表所称「两次独立实证」指两次互不相依的实测事件，不是跨项目独立。条款不变，版本不升。
- **勘误（2026-11-28，30 锚语义抽验的观察，非独立；明细 `drafts/_review-packets/SPOT30-SELF-20261128.md`）**：§2 D4 书页格里「双层契约」的括注改标「工具即契约＋两规则」——所引那页讲的是工具即契约与契约两规则，schema＋handler 双层的说法出自同格代码锚；§2 D8 书页格里「渐进放权」与「tiered autonomy」两处括注各改指自己的页。两处锚集不变。条款不变，版本不升。
- **v1.3（2026-11-28）**：回流教训三条升格，首次走完「追加账本 → 巡检 dry-run → 会话裁定 → 行内合入」全链（巡检报告与写前预期逐项相符后执行）。①「自写内容不豁免核实」（行 16 首证 2026-11-26＋行 35「再证 行 16」2026-11-28）与②「判据全过不等于没缺陷」（行 28 首证＝巡检工具 L3B2 验收＋行 33「再证 行 28」＝L3B3 加测与 L3B4 验收）同属 D11，写入 §2 D11 主表（选定方案／一句话理由／项目参照三格行内追加；书侧未另补锚）；③「判定器限流时只读通道保持可用」（行 11 的只读兜底子状态＋行 48：2026-11-26 首证、11-27 与 11-28 再证）写入 §2 D13 主表三格。**独立性的口径**：②的两行同为 2026-11-28、同在 agentic-books 线，不同的只是子场景——所称「两次独立实证」指两轮互不相依的验收事件，不是跨日或跨项目独立。§5.1 回流行格式补否定行记法（账本文头同日钉版）、账本现状改以巡检统计为准。本行之前各行行号不变。
- **勘误（2026-11-30 查出，2026-12-02 补齐）**：上一行（v1.3）写的 D11「选定方案／一句话理由／项目参照三格行内追加」与 D13「主表三格」不实——合入补丁对同一行的多处改动每处都从原行出发写回同一行，三处只剩最后一处，实际只有「项目参照」一格进了 §2 D11、D13 主表，选定方案、一句话理由两格共四处没进文件。当轮针对主文档的补丁断言、写前预期里针对主文档的那几条（改动行集合、竖线数、锚文件）、锚扫描全过，因为它们核的是改动行集合、竖线数与锚扫描结果，没逐处核「新文字在改后行内」。本版按归档补丁脚本的原文逐字补齐四处（措辞与数未改）；教训记 `FEEDBACK.md` 行 53、行 54。
- **v1.4（2026-12-02）**：①回流教训「量值类预期不要手算」二次实证升格（行 40 首证 2026-11-28＋行 50「再证 行 40」同日），写入 §2 D11 主表三格（选定方案／一句话理由／项目参照；书侧未另补锚）。**独立性的口径**：两行同为 2026-11-28、同在 agentic-books 线、同一主会话，行 50 当时按「只算同源再证」记；本轮（2026-11-30 裁定、2026-12-02 写入）按会话默认处置统一成事件尺（见 §5.1，用户可改）——同一个事件的再次记述不算第二次，不同事件算独立，同会话同日也行但要写明。两行是两次不同事件（一次在预期件、一次在正文），按这把尺升格。巡检按（日期，线/仓整串）去重，这两行的线/仓字串不同，第三、四、五次巡检都计成两次独立、列成了候选；第六次不在候选里，是因为两行已改「已升格」。②§5.1 补独立实证的口径与更正记法（账本文头同日改准）；账本现状改以第六次巡检实跑为准。③补上一行的勘误：v1.3 合入时漏掉、没进主文档的四处按归档补丁脚本原文补齐。本行之前各行行号不变。
- **v1.5（2026-12-03）**：回流教训「定稿文档的一次性补丁：写前断言＋串行叠加」二次实证升格（行 26 首证 2026-11-28＋行 53「修正 行 26」2026-11-30；两次不同事件——一次是补丁断言的钉版，一次是 v1.3 合入补丁的复核），写入 §5.3 更新规则（「冲突处理规则」那行行内追加一段，行号不变）；P6 卡 §F 第 24 条同步（v1.6 更正：P6 卡那一条原编第 24 条，与 §H 第 24 条重号，改记 23a。）；`references/self-evolution.md` 同一行重拷＋文头版本号。§2 没动，`references/design-space.md` 不重拷。本行之前各行行号不变。
- **v1.6（2026-12-03）**：回流教训「压缩提炼会悄悄改意思，验收要对源逐格对读」二次实证升格（行 27 首证 2026-11-28＋行 56「再证 行 27」2026-12-03；两次不同事件——一次是 L2A 提炼件验收，一次是 v1.5 合入前独立审查），写入 §2 D11 主表三格（选定方案／一句话理由／项目参照，行内追加，行号不变）；P6 卡 §H 第 28a 条同步；skill 速查表 D11 行补一句；`references/design-space.md` D11 行重拷＋文头版本号。**同日勘误**：v1.5 加进 P6 卡 §F 的那一条原编第 24 条，与 §H 第 24 条重号，改记 23a。本行之前各行行号不变。
