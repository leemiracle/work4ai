# Agentic AI 网络运维教程（JSAC'26 综述）——From Large AI Models to Agentic AI

## 元信息

- **论文**：From Large AI Models to Agentic AI: A Tutorial on Future Intelligent Communications
- **venue**：IEEE JSAC 2026（DOI 10.1109/jsac.2026.3660010；本库语料 jsac/2026 第 23 篇；Crossref 引用 59 / S2 引用 105，2026-10 口径）
- **本地 PDF**：`data/venues/pdf/jsac/2026/0023-from-large-ai-models-to-agentic-ai-a-tutorial-on-future-inte.pdf`——实为 arXiv:2505.22311v1 预印本（2025-05-28），34 页；⚠️ 文件名截断出的 "Network Operations" 非实际副题，正式副题是 **Intelligent Communications**（本笔记按实际内容写）
- **作者**：Feibo Jiang（湖南师大）、Cunhua Pan（东南大学）、Li Dong、Kezhi Wang（Brunel）、Octavia A. Dobre、Merouane Debbah；JSAC 正式版作者列表另有调整（增 Pietro Michiardi，元数据口径）〔V〕
- **代码**：github.com/jiangfeibo/ComAgent（作者自建 CommLLM/ComAgent 框架）
- **消歧**：综述蓝本 [25] 是 Jiang et al. "LLM enhanced multi-agent systems for 6G communications"（IEEE Wireless Communications 31(6), 2024）；与总目录里已核验的 **ComLLM（arXiv:2604.07148，实为 MEC 任务卸载）是两篇不同论文**，勿混
- **读法**：综述型索引（非单点深读）——通读摘要/引言/全节标题，精读 §IV（Agentic 系统设计）、§V.A.4（LAM×网管）、§V.B.3（Agentic×网管优化）、§VI（挑战）四节；正式版与 v1 的差异（S2 摘要显示正式版新增 world model 组件论述）未读，见原文
- **定位**：6G/无线通信学派的 LAM→Agentic AI 全谱系教程，是"通信视角 Agent 化"的地图，而非网络运维（本库 T6 意义）的系统综述

## 一句话与向外行解释

**一句话**：一篇 34 页的 6G 学派总览——从 Transformer/ViT/MoE 等模型组件讲到 LLM/LRM 分类、再讲到"知识库+规划器+工具+记忆"五模块 Agentic 架构（以作者 CommLLM 为蓝本），最后按六类 LAM 场景+五类 Agentic 场景收纳文献并开列挑战清单。

**向外行**：这份教程像一张"从大模型到智能体"的演进地图：先是把 AI 大模型的积木（Transformer、扩散模型、MoE）讲一遍，再把单个大模型升级成会查资料、会拆任务、会调工具、会记经验的"智能体班组"，并宣称 6G 网络的运维、优化、安全都将由这样的班组接管。注意它的战场是无线通信（6G/RAN/语义通信），数据中心和企业网的运维只是地图边缘一小块。

## 谱系地图（本综述怎么切分 LAM→Agentic AI）

**纵向六阶段史观**（§I.B，模型为中心）：Emergence（2018 BERT/GPT-1）→ Initial（2020 GPT-3/T5）→ Mature（2022 GPT-3.5/Claude/SAM）→ Multimodal（2023 GPT-4/Gemini）→ Reasoning（2024 o1、2025 DeepSeek R1）→ **Agentic**（AutoGPT/BabyAGI/OpenAgents 起步，2025 R1 类 LRM"officially ushering in the era of Agentic AI"）。

**横向四层技术栈**（§II–§IV，教程主干）：
1. **组件层**（§II.A）：Transformer/ViT/VAE/Diffusion/DiT/MoE；
2. **模型层**（§II.B）：LLM/LVM/LMM/LRM/轻量 LAM 五类及通信适用性；
3. **训练层**（§III）：通信数据集构建 + internal learning（pretraining/fine-tuning/alignment）+ external learning（RAG/KG，Table IV 给出五方法目标/数据/代价对比）；
4. **Agent 层**（§IV）：LAM 为推理引擎，加 knowledge base/planner/tools/memory 四外设 → 单/多智能体交互 → CommLLM 多智能体架构。

**场景收口**（§V）：LAM 六场景（语义通信/IoT/边缘智能/**网络设计与管理**/安全隐私/资源分配）+ Agentic 五场景（无线通信/语义通信/**网管优化**/网络安全/UAV）——加粗两项是与本库最相关的两节，下文精读。

**训练层要点**（§III，Table IV 速记）：internal learning 三步（pretraining 无监督/全参数、fine-tuning 监督/任务参数、alignment RL/偏好参数）vs external learning 两路（RAG 检索+ICL、KG 图推理）——时间复杂度标 High/Medium/Medium/Low/Medium，各自缺点（对齐代价高、检索次优、高质量图难构造）。这张表是综述里少有的横向对比产物，可直接当本库"给网络 agent 补知识"的选型速查。

**切分方式评价**：按"模型能力→场景"组织而非按"网络功能面（配置/诊断/数据面/传输）"组织——导致同类系统工作被拆散在能力标签下；且场景谱系止于无线生态。这是与本库 T6 演进视角（CLI→API→SoT→NaC→遥测→agentic）最大的坐标系差异：同一批工作（NetLLM/MeshAgent 前置），本库按"运维能力外置"排队，综述按"模型智能等级"排队。

## 核心技术节精读

### 1. §IV Agentic AI 系统架构（五模块 + CommLLM 三模块）

- **机制**：LAM 作中央推理引擎；planner 用 LRM（o1/R1）+ CoT/ToT/GoT/Plan-and-Solve 做任务分解；knowledge base 向量（RAG）+图（KG）双形态；tools 分通用/通信专用（信道模型、波束成形、资源分配算法）/AI 三类，经 ACP 协议调用；memory 短期（相似经验局部优化）+长期（相异经验全局策略更新）。作者 CommLLM 架构三模块：**MDR**（secure agent 过滤恶意输入→向量检索→condensate agent 压缩→inference agent 语义重构）、**MCP**（多规划 agent 并行出候选任务链）、**MER**（evaluation agents 多维排序 + reflexion agents 查短期记忆找逻辑断点 + refinement agents 用长期记忆重写计划，回喂 MCP 迭代）。交互分类：单 agent（任务推理/因果逻辑优化）、多 agent（无序互补/有序互补/对抗协作）。
- **证据**：全节为**架构描述与文献转述，无任何性能数字/消融/评测**——MDR-MCP-MER 环的收益论证停留在机制合理性层面（v1 内未见实验节）。
- **局限**：作者自己在 §IV.D Lessons Learned 承认：多 agent 协作复杂、任务规划不稳定、知识库检索低效、工具集成灵活性有限——等于架构图与可靠性之间没有桥。

### 2. §V.A.4 LAMs for Network Design and Management（最贴本库 T6 的一节）

- **机制**：按"意图翻译→配置生成→算法生成"三级收纳：ChatNet（自然语言→网络语言）、NetLM（意图→可执行策略，多模态表示+知识空间）、HotNets'23 代码生成（LLM 直接产图操作代码）、knowledge-free 网管（CoT+ICL+多模型协作免场景建模）、NetLLM（多模态编码器+任务头统一适配）、跨域切片编排、NADA（LLM 设计 ABR 算法的状态模型与网络结构，覆盖 4G/5G/卫星）。
- **证据**：每篇引用 2–4 句定性转述（"significantly enhances efficiency"句式），无统一基准、无数字对照——tutorial 选材而非评测。
- **局限**：八篇工作全部一笔带过；没有触及 NetConf/YANG/gNMI/SoT 这些 T6 主干设施，"网络设计与管理"实际只覆盖意图接口层。

### 3. §V.B.3 Agentic AI for Network Management and Optimization

- **机制**：网管自动化三线——多 agent 生成式协作（边缘网络任务分解 [165]）、LLM 做 6G 网络健康评估与故障诊断 [166]、Digital Twin 网络 RRM 优化 [175]；网管优化三线——**WirelessAgent** [176]（感知/记忆/规划/行动四模块自治无线 agent）、RL 资源配置 [177]、**O-RAN** 场景 LLM agent 实时调资源 [178]。安全侧（§V.B.4）有 SAGIN 零信任下的 LLM-SA 多 agent 态势感知 [181]。
- **证据**：同为文献转述级；WirelessAgent/O-RAN 条目无量化收益引用。
- **局限**：全部场景是无线/RAN；本库意义的有线网运维（数据中心配置漂移、训练集群 RCA）零覆盖——RCA 一词仅出现在 [166] 转述里。

### 4. §VI 挑战与方向（综述的"诚实清单"，最有引用价值的一节）

- **机制**：LAM 四挑战（通信数据更新不及时→continual learning；推理不足→process-based reward/long-chain reasoning/RL-driven training；不可解释→神经符号/因果学习；部署难→剪枝/量化/KD）+ **Agentic 四挑战**（通信知识库覆盖不足→**Agentic RAG** [200]；扩展性差（集中式控制高并发下瓶颈/死锁、单 agent 故障级联）→分布式分层架构+联邦/群体智能；控制机制复杂→**MCP/A2A/ACP 三协议栈**；评估难→从 outcome 转向 **process-oriented 评估** + LAM-as-evaluator）。
- **证据**：挑战刻画本身是综述中信息密度最高的部分（级联失败、静态评测掩盖过程缺陷等论断具体可操作）；对策仍为文献指引级。
- **局限**：挑战与正文乐观叙事存在落差（正文宣称 R1"officially ushering"Agentic 时代，挑战节承认规划不稳定/级联失败）；未给出挑战的量化严重度排序。

## 与本库 frontier 体系的对接

| 本库锚点 | 在综述坐标系的落点 | 判定 |
|---|---|---|
| netllm-sigcomm24.md | §V.A.4 引 [144]，归入"网络设计与管理的 LAM 应用" | **已覆盖且被收纳**——综述确认 NetLLM 是该谱系节点；但综述按模型能力切分，NetLLM 的"冻结底座+任务头"方法论意义（机制/策略分离）不被其坐标系表达 |
| meshagent-sigmetrics26.md | 其前置 HotNets'23 代码生成 [142] 被引（MSR 同组）；MeshAgent 本身不在 v1（时间晚于 2025-05） | **谱系前史已覆盖**：综述把"LLM 生成网管代码"认作独立子线，MeshAgent 的约束+弃答是这条线的可靠性升级——综述缺这一步 |
| gencc-llm-cc.md | 不在引用列表；综述无拥塞控制/数据面条目 | **空白**：综述的"网络优化"全部是控制面/资源面，数据面毫秒级决策（CC）被其分类法系统性遗漏 |
| genai-agents-satellite-jsac24.md | 同类工作（UAV [182–185]、卫星建模）被引，该文本身未在 v1 引用列表 | **半覆盖**：NTN 场景有位置（UAV 五篇），"LLM 建模+RL 求解"两段式路线未被显式命名 |
| opsharness-rca.md | 不存在对应类目；最接近的是 §VI.B.1 Agentic RAG 与 §IV.A.5 memory 模块 | **最大空白**：综述的知识库/记忆是静态构造物，"从诊断轨迹自进化+验证晋升"的经验闭环（harness 观点）在其分类法里无处安放 |
| frontier 总目录 ../LLM-x-NETWORKING.md | 综述 ≈ 其"三、无线/6G×LLM"节的扩写版；而本目录一/二节（LLM for Networking 系统线、Networking for LLM）在综述中各只占一角/完全缺席 | 综述与本库**互补大于重叠**：它补无线/语义通信/UAV/协议栈（MCP/A2A/ACP），我们补有线系统线（Mooncake/HPN/Minder/RepLLM 一族全不在其视野） |
| TOPICS T6（意图与自动化） | §V.A.4 的意图翻译三级 + §VI.B.3 协议栈，恰是 T6 阶梯（CLI→API→SoT→NaC→遥测）之后的下一级候选：**NaC→Agentic** | 综述可为 T6 提供"第五级：agentic 运维"的外部文献支撑，但其无线偏向需在引用时标注 |

**结论**：综述分类里我们已覆盖"LLM 适配网络任务"（NetLLM）与"代码/算法生成"（经 MeshAgent 前置）两子线；缺（a）数据面 agentic 化、（b）自进化运维经验闭环、（c）协议互操作层（MCP/A2A/ACP/ANP）、（d）过程导向评估方法——后两者综述自己开出而本库尚无对应笔记。

## 批判性评估（Reviewer#2 视角）

1. **选材偏倚——通信学派自引圈**：核心架构 CommLLM/ComAgent 是第一作者自家工作 [25]，应用节高频引用 Niyato/Debbah 生态（[165][168][169] 等）；网管节 12+ 篇引用中无线占绝对多数，有线/数据中心运维文献为零。"Network Operations" 若按文件名期待，会严重落空。
2. **证据等级全转述**：全教程无一处自做实验；应用节通篇"significantly enhance/improve"定性句式，无统一基准与数字——作为 tutorial 可接受，作为"practical guidance"（摘要自许）则名不副实。
3. **乐观叙事与挑战节自相矛盾**：§I 宣称 2025 已"officially ushering in the era of Agentic AI"，§IV.D/§VI.B.2 却承认规划不稳定、集中式控制死锁、单点级联失败——负面证据被推迟到末章，正文未同步降温。
4. **系统性漏线**：拥塞控制/数据面决策（GenCC 类）缺席；评测基准专节缺位（只引 [206][207]）；微调路线仅 NetLLM 一例代表；对 agent 工具链的 prompt injection 攻击面只在 LAM 安全节侧面带过——恰是 agentic 落地最险处。
5. **时效风险**：v1 快照于 2025-05，MCP/A2A 生态彼时刚起步；正式版（JSAC'26）摘要显示已增 world model 组件，结构与 v1 有实质差异——引用时应以正式版为准〔V〕。

## snowball 待读清单（从综述参考文献挑 7 条进本库）

1. **[142] Mani et al., HotNets'23** "Enhancing network management using code generated by LLMs"——MeshAgent 团队前置作，网管代码生成路线起点；补 meshagent 笔记的谱系前史，MSR 视角。
2. **[146] He et al., HotNets'24** "Designing network algorithms via LLMs"（NADA）——LLM 自动设计 ABR 算法（4G/5G/卫星），与 GenCC 构成"LLM 生成算法"的无线/有线双样本。
3. **[143] Lee et al.** "LLMs for knowledge-free network management"（arXiv:2410.17259）——免场景知识的 CoT+ICL+多模型协作，直接对话 T6"无先验运维"问题。
4. **[176] WirelessAgent**（arXiv:2505.01074）——感知/记忆/规划/行动四模块无线网管 agent，综述 §V.B.3 主推样本，可与 OpsHarness/MeshAgent 做三路线对照。
5. **[166] Long et al., IEEE Network'24** "6G comprehensive intelligence: network operations and optimization based on LLMs"——综述引用中最贴"网络运维"（健康评估/故障诊断/资源调度）的一条，Niyato 圈外视角。
6. **[104] Ehtesham et al.** "A survey of agent interoperability protocols: MCP/ACP/A2A/ANP"（arXiv:2505.02279）——协议层地图，为 T6 补"agentic 时代的工具栈分层"（对标 Netmiko→NAPALM→Nornir 的下一层）。
7. **[200] Singh et al.** "Agentic RAG: A survey"（arXiv:2501.09136）——综述开出的头号知识药方；与 semantic-caching-infocom26（缓存侧）和 OpsHarness（进化侧）构成知识基础设施三角。

（备选：[25] CommLLM/IEEE Wireless Comm'24——若深挖综述蓝本架构本身再读；[169] LLM agents as 6G orchestrator——物理层自动化两段式范例。）

## 实验扩展设计（挂 labs，E 级草案）

**草案 A · E6.8「意图→配置翻译的过程导向评估」**（挂 labs/T6-automation-labs.md，纯本机）：
- **动机**：综述 §VI.B.4 判决"静态数据集+outcome 单指标无法评估 agent"→ 设计轨迹级指标的最小可行实验。
- **设计**：用 T6 已有 mock gNMI/YANG 环境，取 20 条意图查询（E6.1 的 openconfig-interfaces 模型域），让本地/白名单 LLM 走"检索 schema→生成配置→自检"三步；度量从 outcome（最终配置 diff 正确率）扩展到 **process**（每步 schema 合法率、工具/检索调用错误率、修复环次数、**弃答率**——借 MeshAgent 的 selective prediction 口径）。
- **对照**：裸 LLM vs +RAG（Agentic RAG [200] 的最小版）两配置；验证综述"知识覆盖不足→检索增益"论断在本库语料上是否成立。产出止于机制观察级，符合远程算力禁令。

**草案 B · E2.x「知识库增量性对诊断 agent 的边际收益」**（挂 T2 或独立，与 opsharness 笔记联动）：
- **动机**：综述 §VI.B.1"知识库静态覆盖不足是 Agentic 落地首障" + OpsHarness 的自进化主张——两者都假设"知识增量有收益"，但均未给边际曲线。
- **设计**：用公开 RCA 数据集（如 OpenRCA 子集）固定 agent 骨干，横轴为注入的历史案例数 k（0/8/32/128），纵轴 top-1/top-3；观察增益是线性、饱和还是倒 U（知识噪声反噬）——为"该微调、该检索还是该进化"提供本库自己的判据。

---

*依据：arXiv:2505.22311v1 全文 34 页（pypdf 抽取 204,684 字符，摘要至结论通读 + §II/III 结构扫描 + 四节精读）；venue 元数据 data/venues/metadata/jsac-2026.jsonl#225 与 s2 侧车（引用数、正式版摘要）；锚点笔记 5 份 + LLM-x-NETWORKING.md + T6 主题文件。未读部分：§II–III 正文细节、正式版与 v1 差异。*
