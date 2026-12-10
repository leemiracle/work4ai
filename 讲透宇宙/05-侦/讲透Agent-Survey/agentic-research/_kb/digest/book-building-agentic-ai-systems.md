---
unit: book-building-agentic-ai-systems
title: Building Agentic AI Systems (2nd ed)
type: book
source: books/building-agentic-ai-systems.md
level: 进阶
topics: [agent harness 工程, MCP 架构与安全, A2A 协议 Agent Card, context rot 与压缩, 执行环与预算控制, SWE-bench 基准腐烂, SLM 模型路由, Kubernetes 分布式部署, LLM-as-judge 校准, EU AI Act 治理]
related: [book-agentic-coding-claude-code, card-p1-claudecode-rea-harness, audit-codex, book-agentic-mesh, doc-agent-methodology]
---
# 「agent＝模型＋harness」工程蓝图详解（MCP/A2A 协议→部署→评估→治理，13 章带批判评估）
Biswas & Talukdar（Packt 2026-10 二版）逐章精读卡。给要设计/排障 agent 系统的 agent 当导航：Ch3 harness 章与 Ch10 评估章证据密度最高，协议章（Ch4-8）可当 MCP/A2A 带版本号速查。

## 根本价值
把 2025-2026 新兴实践（harness engineering、MCP/A2A 开放协议、托管平台、基准审计）拼成「单体内功→横向协议→纵向生产化」主线，且**逐章保留厂商自报口径的限定语**。独特资产：Azure SRE「只换 harness 不换模型 45%→75%」归因范式、SWE-bench Verified 腐蚀实录、A2A v1.0 与 0.3 版本断层披露。

## 关键结论
- 总纲（Ch3）：agent＝模型供智能＋harness 供能动性；七组件（从 prompt 组装到 tracer）补齐模型六缺口；「agent 表现不佳先查 harness，再考虑改 prompt 或换模型」（L60-61、L74）。
- 预算铁律：「模型数不了自己的步数、看不见时钟——任何写着 stop after ten steps 的 prompt 都只是对模型的建议」；「不带工具调用的完成响应只是模型声称做完」（L63-64）。
- 修复归责判据：「模型在需要它的时刻收到它需要的东西了吗？没收到＝harness 失败；收到还搞错＝模型失败」（L70）。
- Context rot（Ch2）：标称窗口≠可用窗口，1M 窗口约 256K 起衰减、占 25-30% 即触发压缩；迭代中途增删工具使 KV-cache 全失效（L45、L47）。
- Ch5：「function calling 是 misnomer」——模型从不执行工具，只输出结构化调用意图，执行责任在 harness（L103）。
- MCP 攻击面六类（Ch6）：CVE-2025-6514（CVSS 9.6 命令注入）、tool poisoning、token 集中暴露；防御总纲＝假设外部 MCP 链上任何组件都可能被攻陷（L115-116）；官方 registry 只验证发布者身份、不审查代码（L120）。
- A2A（Ch7）：a2a.proto 是唯一规范性定义；Agent Card 的 skill **无输入 schema**＝「自然语言契约」，对端只能概率性匹配（L138、L141、L148）。
- 部署（Ch9）：distributed monolith 反模式；「CPU 是 agent 的糟糕信号」——自定义在途请求指标才触发扩容（L175、L179）。
- 评估（Ch10）：SWE-bench Verified 发布到 2026-02 被停报仅约 18 个月，死因＝最常失败的 27.6% 题里至少 59.4% 的测试本身有缺陷＋训练污染，官方估计 Pro 也有约 30% 问题（L207；L214 为简写）——「任何基准分声明都应附带基准审计状态」（L207、L214）；LLM-as-judge 须配 Cohen's kappa（L210）。
- 治理（Ch11）：Replit 删生产库立论；「行为边界必须在基础设施层强制，不能指望 agent 自觉」（L230、L237）；Agentic Cascade 未给检测机制（L246）。
- SLM（Ch12）：窄任务经微调/蒸馏+guided decoding，token 成本低 10-100 倍（L264、L267）；「schema 合法≠参数正确」（L271、L288）；减幻觉靠检索接地+弃答训练而非聚焦训练（L275、L289）。
- 尾部 15 条启示含「按请求级路由模型尺寸」「编排者只装协调逻辑」（L319-333）。

## 去哪查
- L1-5 书目信息：二版定位与一句话总纲
- L7-17 全书脉络：五 Part 页码表＋Foreword 论点
- L23-37 Ch1 Foundations：三波史观／六特质四能力／框架六强横评
- L39-53 Ch2 Cognitive Architecture：三层记忆／context rot／Reflexion、ToT
- L55-74 Ch3 Agent Harnesses ★：七组件／执行环／预算／失败四分类
- L80-93 Ch4 Interoperability：五协议画像／协议栈三层论
- L94-109 Ch5 MCP Architecture：三原语按控制者分类／生产化四件套
- L110-125 Ch6 MCP Practice：六攻击面／三拓扑／案例
- L130-148 Ch7 A2A Fundamentals：Agent Card／八态任务生命周期
- L149-164 Ch8 Building with A2A：版本断层／四框架集成／三工作流模式
- L170-196 Ch9 Deploying：事件驱动解耦／K8s 落位／可靠性模式
- L198-223 Ch10 Evaluation ★：四族指标／三大基准／生产评估四层
- L225-256 Ch11 Responsible AI：RLHF/GRPO/CAI／HITL 设计／监管地图
- L262-289 Ch12 SLM：边缘部署／成本算术／混合架构
- L291-313 Ch13 Future：各章一句话教训／研究前沿四题
- L317-333 对 Agent 设计的启示（15 条带页锚）

## 何时来查
- 问「agent 出错怎么归因、harness 七组件」→ 先读本 digest，再读 L60-70
- 问「MCP/A2A 协议结构、版本差异、安全分层」→ L94-125、L130-164
- 问「评估指标、基准可信度、judge 校准」→ L198-223
- 问「扩容信号、模型路由、治理合规」→ L170-196、L262-289、L225-256

## 局限与勘误
- 源件未见「回执/验收记录」节；详解正文自带逐章批判段。
- 数据多为厂商自报（作者两次自注 one team's account；Ch12 开篇 Note 明示不构成背书），45%→75% 等方向可信、幅度需独立复现（L72、L268、L280）。
- 书内已知硬伤（详解点出）：Ch2 章末 Answers 与正文自相矛盾（78.6%→97.1% vs 93.2%/94.7%），以正文为准（L51）；MCP 示例代码与官方 python-sdk 实际 API 有出入（L107）；RBAC 示例把 token 塞工具参数是被详解警告的反模式（L107）；Ch8 医疗预授权示例用 LLM 回复文本解析做授权门、示范了自己警告的反模式（L162）；A2A 两个「八月」易混（L146）；价格快照半衰期以月计（L281）。
