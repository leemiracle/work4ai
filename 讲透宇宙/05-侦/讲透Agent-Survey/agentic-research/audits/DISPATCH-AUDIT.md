# agent 项目分析派发框架（audit 轻量模式 v0.1）

> 用途：给定 agent 项目，产出五件套分析报告。结构理解层=本机已有讲透产物（图谱/onboarding/deepwiki）；方法论审计层=D1-D14 框架+书籍证据（9/15 已验收）；专项层按需。首战四单：deepseek-harness / openai-codex / badlogic-pi-mono（2026-11-26 用户令"先分析 deepseek-harness、pi、codex 等常用的"）+ humanfia-qda（同日用户令"放入研究中"）。派发任务书模板与验收步骤见 `DISPATCH-AUDIT-TEMPLATE.md`。

## D1-D14 审计速查（评估维度+已验收证据锚）

| 维度 | 审计问题 | 证据锚（书页） |
|---|---|---|
| D1 定位边界 | 解决什么 job？开放域还是封闭流程？早期过滤掉不适合 agent 的任务了吗？ | retail p.322（Table 6.1 Traditional vs. Agentic Retail Systems 对照）。**勘误（2026-11-26）**：原写 retail p.360"任务过滤"核不上（该页是客服代码）；15 本书中未检出专讲"事前筛掉不适合 agent 的任务"的段落，审计写到这一问时如实标"书中无专文" |
| D2 模型推理 | 模型档位/路由？推理预算控制？多尺寸混用？ | building p.415（多尺寸路由） |
| D3 Loop/Harness | 循环结构？上下文管理/压缩/断点？出错修复归属 harness 组件吗？ | building p.88-89/p.410（harness 优先，45→75）；claude-code p.138-140（上下文成本硬数字） |
| D4 工具层 | MCP vs 原生？Schema 设计？工具数量与上下文成本？ | claude-code p.138/140/301-302（skill 100-200tok vs MCP 50K 预载） |
| D5 记忆 | 会话内/跨会话/企业知识？状态持久化？ | langchain p.600（interrupt 重跑语义→幂等） |
| D6 规划分解 | 计划-执行分离？失败=知识过期还是推理不足？ | codex-cli p.797（knowledge failures）+ p.801（summarise-before-implementing） |
| D7 多agent | 编排 vs 自组织？mesh 必要吗？可靠性架构？ | mesh p.165-166（0.99^1000→确定性外壳）；theories p.115（MAS 无真实案例） |
| D8 安全 | 权限强制在哪层？secret 谁接触？注入防御在感知还是指令层？ | security p.27（prompt 非边界）/p.42-43（Lethal Trifecta）；mesh p.296-297（secrets 零知识）；building p.359-361（基础设施层强制）；theories p.407（弹窗防御须在感知层） |
| D9 数据底座 | RAG/元数据/数据质量管线？ | dataeng-aws p.343（确定性×生成式双路互验）/ dataeng-aws p.265（LLM 不适合大规模结构化）——两页为书籍验收时页区间抽验命中的锚 |
| D10 开发流程 | 验证工程？测试纪律？激励结构会放大坏习惯吗？ | sdlc p.22/p.48（METR 19%→verification 是新手艺）；codex-cli p.594/p.740（scale them/激励） |
| D11 评测 | 基准审计状态？离线+在线+shadow？ | building p.335（SWE-bench 腐烂 59.4%） |
| D12 框架选择 | 自研 harness vs 框架？API 稳定性史？ | langchain p.700（LCEL 自否定）；building p.45-54（框架对比） |
| D13 部署运维 | 重试/熔断/幂等/可观测？成本监控？ | building p.313-318（重试四要素/熔断三态/Saga） |
| D14 落地形态 | 个人/企业/行业？护栏是业务不等式吗？维护=收权？ | retail p.754-755/p.753-754 |

## 产出五件套（每项目一份 audits/{name}-AUDIT.md）

1. **项目画像**：一句话定位、架构速览（模块图）、技术栈、体量数字（文件/语言/提交活跃度）
2. **优缺点分析**：按 D1-D14 命中的维度逐条，每条=该项目的选择+源码/文档锚+与方法论推荐对照（优势/偏差/风险）
3. **适合/不适合场景**：从架构选择反查（明确列出"用它做 X 好/做 Y 坏"及原因）
4. **可行性评估**：三判断（采用/集成/学习价值）+风险清单（含安全/维护/许可）
5. **改进方案**：优先级排序（P0/P1/P2），每项=问题+具体改法+预期收益

## 纪律

- 所有论断带锚：源码用 `文件:行号`，讲透产物用文档名+节，书页用 `(书名 p.N)`
- 每完成一节立即落盘（防中断丢稿）
- 中文写作，术语保留英文。**篇幅三道线（2026-11-28 改以工具为准）**：用 `python3 -B /usr-data/data2/aiplus/agentic-books/tools/measure_audit.py <审计卡>` 量（退出码 0＝不偏薄、1＝偏薄、2＝用法或文件错误）；去锚正文（不计空格、去代码块、去行号锚）目标 8000-15000，锚密集导致总字符超标不算违规；汉字 <4,500 或 §3-§5 去锚正文合计 <5,000 判偏薄。四单终版实测与判偏薄的处置见 `DISPATCH-AUDIT-TEMPLATE.md`「验收」第 1、5 条。原「4000-10000 字」「汉字 ≥5,000」及 2026-11-26 临时量法的数字作废
- 读不到的素材如实标注（分析空白≠编造）
