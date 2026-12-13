# RepLLM: Toward Automatically Reproducing Network Research Results（SIGCOMM 2026）

- **作者**：Yining Jiang（一作，厦大硕士）等；向乔、宋庆禹为通讯（厦大 + 亿联 + 北邮 + 上交 + 清华）
- **出处**：SIGCOMM 2026，[arXiv:2509.21074](https://arxiv.org/abs/2509.21074)
- **来源说明**：本笔记基于 arXiv 全文（100,329 字符）通读撰写——含正文（动机/四个 agent 设计/实现/评估/消融）与附录（7 篇论文逐个复现分析）。骨干模型 Gemini-3.1-Pro-preview，每组实验重复 3 次取均值±标准差。

## 一句话与向外行解释

**一句话**：用四个分工明确的 LLM 智能体（解析/架构/生成/审计修复）+ 共享内存协调，把一篇网络系统论文自动变成能跑通并加载真实数据集的代码，人工校准后约两小时完成复现。

**向外行解释**：网络领域论文只有约 38% 开源了代码，别人想验证或对比就得从论文文字重新实现整个系统——平均每篇新论文要手工复现 2.29 个旧系统。RepLLM 像一个自动化的"论文翻译工厂"：先把论文拆成结构化索引，再画出系统架构图（DAG），然后按图逐模块写代码，最后在 Docker 沙箱里边跑边修。人只需要最后补一点论文里本来就没写清楚的细节。

## 问题：网络研究的复现危机

- **开源稀缺**（论文自测 2016–2025）：SIGCOMM 仅 **38.95%**、NSDI 仅 **37.37%** 论文提供作者开源实现。
- **复现负担**：59.68% 论文对比 ≥2 个既有系统，作者平均每篇手工复现 **2.29 个系统**；49.20% 复现 ≥1 个、26.65% 复现 ≥2 个。
- **为何现有 LLM 框架不行**（论文 §2.3 四条）：
  1. **泛化性差**：现有 paper-to-code 框架（NN 领域/生物医学/卫星网络）依赖硬编码领域 prompt（如严格定义 `nn.ReLU` 接口）；网络系统无统一编程范式，NetChain/GRoot/Teal 架构各异，语言横跨 Python/C++/Go/P4。
  2. **token 消耗失控**：AutoGen 广播式消息冗余；Claude Code CLI 朴素上下文追加，生成千行代码库耗 **>1000 万 token**（NetDice 实测约 9M 输入）。
  3. **内容提取低效**：长论文整体投喂易触发 "Lost in the Middle"；公式/算法/图表与正文引用链接的保留是瓶颈；无结构化 schema 时 LLM 会产出虚假文件引用、命名空间冲突、循环依赖。
  4. **验证机制缺失**：语法错误之外还有语义偏差（能跑但结果不对）；现有验证只针对单文件单测，缺仓库级依赖检查。

## 多智能体框架（§3–4）

四阶段流水线 + Shared Memory 协调，**关键设计是"确定性工作流 + 显式信息交换"**（与自由多智能体对话相对）：

| Agent | 职责 | 关键制品 |
|---|---|---|
| **CPA 内容解析** | MinerU 提取多模态内容（图表/算法/公式保 LaTeX），序列化为结构化 JSON | `paper.json` / `appendix.json` |
| **ADA 架构设计** | 把系统分解为操作步骤 DAG，定义步骤间 I/O 数据结构 | `arch.json`（步骤/依赖/数据 schema 映射/环境依赖） |
| **CGA 代码生成** | **schema-first, logic-second**：先写类型定义（TypedDict/struct/P4 header）作显式契约，再写逻辑 | `data_schema/` + `code/` |
| **ARA 审计修复** | 编排入口脚本→静态检查（Ruff）→Docker 沙箱执行→迭代修复（≤5 轮） | `entry_point_file` + 补丁 |

三个值得细读的机制：

1. **SCoT（Structured Chain-of-Thought）两阶段翻译**：自然语言 → 语言无关的结构化中间表示（类型化 I/O + 顺序/分支/循环）→ 目标语言代码。例子（Mininet 拓扑解析）刻意用 "Open topo_file for reading" 而非 `with open`/`ifstream`，把"做什么"与"怎么实现"解耦，降低单次推理负担；同时治愈长迭代中字段名/类型漂移的 I/O 漂移问题。
2. **Shared Memory 三层结构**（paper/arch/code）：文件系统实现、无状态 LLM API（每次调用显式组装上下文，宣称零 token 浪费）、惰性读取最新盘上内容防陈旧状态；`shared_memory/` 目录对代码生成 agent 不可见，防内部协调工件被误当源码。
3. **结构化输出解析协议**：`<json>/<file>/<patch>` 标签 + 字符级扫描器（引号外才认闭合标签）+ 渐进回退（标签→HTML 转义→围栏代码块→裸 JSON）；补丁事务性提交 + SHA-256 去重。

## 评估（§6 + 附录 A）

**7 篇代表性论文**：NCFlow(NSDI'21)、GRoot(SIGCOMM'20)、Rateless IBLT(SIGCOMM'24)、SelfStarter(NSDI'20)、NetDice(SIGCOMM'20)、Teal(SIGCOMM'23)、NetChain(NSDI'18)——覆盖 TE/DNS 验证/编码理论/配置挖掘/概率验证/网内系统，原实现语言 Python/C++/Go/P4（评测统一为 Python&P4 以消除语言方差）。

**代码级可靠性**：RepLLM 7/7 可执行且成功加载真实数据集；Standalone LLM 3 项失败（Rateless IBLT/Teal/NetChain）；Claude Code CLI 也可执行 7/7，但**数据加载保真度差**——典型如 NetChain 被做成纯 Python 状态机模拟，完全绕过 BMv2/Mininet。

**语义对齐（三 LLM 裁判：GPT-5.5/Gemini-3.1/DeepSeek-V4-Pro；Kendall W=0.747、ICC(3,k)=0.814）**：RepLLM 跨裁判均分 **6.18±0.24**（低方差）vs Standalone 5.40。**诚实注意**：Claude Code CLI medium 模式为 **6.34**、high 6.25，绝对分略高于 RepLLM——RepLLM 的优势不在分数而在数据集真实加载、token 效率与可重复稳定性。

**token 成本**：NetDice 上 RepLLM 958K 输入/558K 输出 vs Claude Code ~9M 输入（≈9.4×）；RepLLM 输出包含伪代码/架构/补丁/沙箱脚本等结构化中间制品（摘要称 token 消耗较 SOTA 降低"up to 10%"，对照正文数字疑为 10× 之笔误，引用时以正文实例为准）。

**复现校准成本**（关键表 5）：自动生成 38–84 分钟 + 人工修复 23–93 分钟 → **端到端 82–138 分钟**；修改行数 53–1535 行。人工修复的**大部分是论文根本没写的工件级细节**（如 NetChain 论文只给示意性包格式图，无字节级规范；性能分析脚本论文未附），**只有少数是语义错配**——这一发现本身是对"论文可复现性缺口"的量化诊断。

**复现质量分层**（附录 A 逐篇）：算法型系统（GRoot/IBLT/NetDice）人工校正后达到"近乎完美"（GRoot 匹配 benchmark 违规档案、NetDice 全部 11 测试通过）；工具依赖型（NCFlow/SelfStarter）接近官方总流量；硬件依赖型（Teal）在 B4/UsCarrier 忠实执行 FlowGNN-COMA-ADMM（Kdl/ASN2k 因无路径缓存+GPU 内存出局）；分布式运行时（NetChain）是**唯一真正端到端逼近 BMv2 部署**的方法（校正后修复生命周期管理与资源清理）。

**消融**（SelfStarter 上）：去掉 SCoT → 可跑但数据加载失败；用普通伪代码替代 → 双失败；去掉 Shared Memory → 双失败；去掉架构阶段 → 失败。

## 批判性评估（Reviewer#2 视角）

1. **"复现"的标准之争**：核心指标是"可执行+加载真数据集+语义对齐分"，而非"结果与论文一致"——后者仅在**允许人工修正**后才评估（GRoot 违规档案、NetDice 11 测试等）。摘要的"reproduce 95% of the original benchmarks"口径依赖人工校准环节，全自动部分达不到。"能跑"与"结果一致"之间的差距被诚实体现在校准成本表里，但标题的 "Automatically" 有营销成分。
2. **语义对齐分数反而输给 Claude Code medium（6.34 vs 6.18）**：论文的辩护是数据加载保真度与 token 成本，但绝对质量维度上通用 agent 已逼近甚至反超——领域专用框架的护城河正在变窄。
3. **基准选择偏乐观**：7 篇均为算法/软件可复现系统；硬件强依赖（FPGA/ASIC/真实队列）与闭源数据集论文被排除在外；LLM 裁判评估语义对齐存在自我偏好风险（虽做了三裁判一致性检验）。
4. **人工校准工作量未标准化**：修改 53–1535 行跨度巨大；NetChain 1174 行修改后还算"复现"吗？缺一个"什么算成功复现"的社区标准（这其实是论文可以顺势提出的贡献）。
5. **单骨干模型**：仅 Gemini-3.1-Pro；骨干敏感性未报告（GenCC 的经验表明小模型编译失败率天差地别）。

## 与知识库关联

- **TOPICS T6（运维演进）的最前沿样本**：网络研究自身的自动化——从手工复现（Yan & McKeown 的 "learning by reproducing" 传统）到 LLM 流水线，与 NetConf→NetBox→"网络即代码"的产业线汇合。
- **"LLM 生成网络系统代码"三样本对照**：GenCC（生成协议效用函数，测试床事后筛选）/ MeshAgent（约束引导+事前校验）/ RepLLM（DAG 分解+schema 契约+沙箱迭代）——三种把 LLM 输出约束到网络领域正确性空间的不同路线；RepLLM 的 schema-first 与 MeshAgent 的"不变量约束"、TraCT 的"数据 schema 显式契约"是同一设计哲学（**先把接口钉死，再让 LLM 填逻辑**）。
- **工程谱系**：SCoT 是对伪代码传统的语言无关化改造；Shared Memory 三层结构让人想起经典编译器 IR 分层；字符级扫描器+事务补丁是处理 LLM 不可靠输出的实用主义工程。
- **对我方工作流的直接启示**：本知识库的"精读→笔记→snowball"流水线与 RepLLM 的"解析→架构→生成→审计"同构——schema 化中间表示与确定性工作流优于自由多智能体对话，这一结论可迁移到任何长文档自动化任务。

## snowball 待读清单

Xiang et al. HotNets'23（同组前作，人工 prompt 复现 4 篇）、AutoReproduce（ACL'25，AI 实验复现）、Paper2Code（arXiv:2504.17192）、ChatDev（ACL'24）、SciCode（NeurIPS'24）、LEO-NET'25 案例研究、MinerU、评测对象七篇原文（NCFlow/GRoot/Rateless IBLT/SelfStarter/NetDice/Teal/NetChain）。
