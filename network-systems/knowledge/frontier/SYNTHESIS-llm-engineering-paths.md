# 综述笔记：LLM 进入网络系统的五条工程化路线（2024–2026）

> 合成自五份精读笔记：[netllm-sigcomm24](papers/netllm-sigcomm24.md)、[meshagent-sigmetrics26](papers/meshagent-sigmetrics26.md)、[gencc-llm-cc.md](papers/gencc-llm-cc.md)、[repllm-sigcomm26](papers/repllm-sigcomm26.md)、[opsharness-rca.md](papers/opsharness-rca.md)。核心问题：**LLM 输出不可靠，如何让它在网络这种"正确性刚性"领域落地？** 五篇论文代表五种答案。

## 1. 五路线对照总表

| 路线 | 代表论文 | 正确性约束方式 | 数据需求 | 输出保证 | 延迟对策 |
|---|---|---|---|---|---|
| **低秩适配**（把 LLM 训成决策器） | NetLLM（SIGCOMM'24） | networking head 构造性保证输出合法（结构内枚举） | 离线 RL/模仿数据 | 构造式（不可能非法） | 0.5–1B 小模型即平台 |
| **约束引导**（事前拦截） | MeshAgent（SIGMETRICS'26） | 领域不变量→约束，同时引导生成与校验 + 弃答 | 少量样本提取不变量 | 校验式 + 可弃答 | — |
| **测试床筛选**（事后淘汰） | GenCC（arXiv:2603.10357） | 真实测试床评估 + evolve 进化选择（最差连接反馈） | 每函数 10 次×30s 实测 | 竞争式（差的被淘汰） | 离线生成，不在线 |
| **Schema-first 翻译** | RepLLM（SIGCOMM'26） | 结构化中间表示（paper.json/arch.json）+ 静态检查 + 沙箱迭代修复 | 论文本身 | 编译/运行时验证 | 离线 |
| **外部 Harness 沉淀** | OpsHarness（arXiv:2608.25661） | 复用通用 agent，系统经验放 harness（idea-card + 双门验证防过拟合） | 自身轨迹（自进化） | 双门验证 + 经验库 | — |

## 2. 横向洞察

### 2.1 约束注入的位置谱系：事前 → 事中 → 事后
- **事前**（MeshAgent 的不变量约束、RepLLM 的 schema）：生成前收窄搜索空间；
- **事中**（NetLLM 的构造性 head）：结构上不可能出错——最强但最不灵活；
- **事后**（GenCC 的测试床淘汰、OpsHarness 的双门验证）：生成后筛选，保真度最高、成本也最高。
实践中三者组合使用：GenCC 的 evolve 本质是"事前参考 + 事后筛选"的混合；OpsHarness 的双门是"事后验证 + 前例沉淀（变相事前）"。

### 2.2 反直觉发现汇编（各笔记批判节提炼）
1. **多给信息可能有害**（GenCC）：one-shot 喂参考函数反而最差最不稳；
2. **裸通用 agent 可能胜过精心造的专用 agent**（OpsHarness）：裸 Codex 45% vs OpenRCA 的 RCA-Agent 32%——差异化在外部 harness 而非 agent 本体；
3. **语义分未必赢**（RepLLM）：跨裁判对齐分 6.18 低于 Claude Code medium 的 6.34，其真正优势在数据加载保真与 token 效率（9.4×）；
4. **预训练知识是泛化根源**（NetLLM）：GENET 场景胜 MPC；从零训练的同架构反而差；
5. **能力有硬门槛**（GenCC）：20B 开源模型 ~80% 输出编译失败——约束路线救不了模型能力不足。

### 2.3 一条统一的设计原则
五篇共同指向 TAOUP（书 10）的**策略机制分离**新形态：LLM 是"策略生成器"（慢、聪明、不可靠），传统机制是"正确性执行器"（快、笨、可靠）。成功的系统都把两者之间的**接口**做成一等公民：NetLLM 的 head、MeshAgent 的约束语言、GenCC 的效用函数黑盒接口、RepLLM 的中间表示、OpsHarness 的 idea-card——**接口设计的质量决定 LLM 能力的转化率**。

### 2.4 与零信任架构（书 12）的同构
MeshAgent 的弃答机制与 ZTNA 的"不信任、持续验证"同构：把 LLM 输出当作不可信的工作负载，验证后放行。这条同构提示：零信任的 PDP/PEP 词汇表可以直接用来规范"LLM 输出治理"的架构讨论。

## 3. 开放问题

1. 五路线尚无统一 benchmark（GenCC 的测试床能否泛化为"网络 LLM 能力基准"？）；
2. 自进化（OpsHarness）与约束沉淀（MeshAgent）能否合并——进化的终点是否就是不变量集；
3. 在线场景（<100ms 决策）仍只有 NetLLM/Trailblazer 的"小模型+规则分工"一条路；
4. 多智能体协作（RepLLM 四 agent）的失败模式分析在该领域几乎空白。

## 4. 阅读顺序建议

MeshAgent（最清晰的约束方法论）→ GenCC（最小的完整闭环样本）→ RepLLM（规模化工程实践）→ OpsHarness（经验沉淀视角）→ NetLLM（适配技术底座）。
