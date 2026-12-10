---
unit: book-new-sdlc-vibe-coding
title: The New SDLC with Vibe Coding
type: book
source: books/new-sdlc-vibe-coding.md
level: 进阶
topics: [vibe coding 谱系, agentic engineering, context engineering, static/dynamic 上下文, Agent Skills 渐进披露, harness 六件套, tests 与 evals 双轨, 80% problem, token 经济 CapEx/OpEx, conductor/orchestrator 双模]
related: [book-agentic-coding-claude-code, book-codex-cli-agentic-engineering, book-building-agentic-ai-systems, card-p6-local-harness-lessons]
---
# 用「casual vibe coding ↔ disciplined agentic engineering」谱系重框整个 SDLC 的方法论短书
Addy Osmani 等（Google 系）2026-05，51 页 whitepaper、11 章详解＋批判评估＋尾部 12 条启示。给要判断「团队在谱系哪一档」的 agent 当判别框架：谱系表、harness 六件套、16 条三层落地清单可直接抄走。

## 根本价值
核心判别：不在用不用 AI，而在 AI 输出周围有多少结构、验证与人类判断（L5）。独特之处是**给了可操作的归因次序与投资方向**（Agent=Model+Harness，投资从模型层移到 harness 层），且逐章附批判评估——头牌数字地基软、Google 营销滑动、引文错位都被点破，可放心引用其框架而绕开其证据。

## 关键结论
- 谱系三档×六维度（Table 1）是全书被引最多的资产：意图规格/验证/代码库理解/错误处理/适用范围/风险画像三档并排；批判提醒是理想类型学，真实团队未必同档（L51、L55）。
- 验证双轨是谱系最大判别器：tests 验证确定性、evals 验证非确定轨迹；「没有 tests 与 evals，无论 prompt 多精巧，永远只是 vibe coding」（L52、L57、L195）。
- Context engineering 六类上下文＋static/dynamic 边界：static 恒在（贵且稀释信号）、dynamic 按需加载，边界当一等架构决策「像配置一样被评审与版本化」；Agent Skills 渐进披露三段式＝数十专长只付在用的成本（L66-68、L196-197）。
- Harness 六件套：指令规则文件／工具／沙箱／编排逻辑／Guardrails-Hooks（「应永不忘却常忘的事放这里」）／可观测性——「团队的表面积，不是模型厂商的」；硬证据＝Terminal Bench 2.0 只改 harness 模型零更换进 Top 5、LangChain 同基准 +13.7 分（批判：孤立案例无消融）（L104、L107-109）。
- 归因次序判词：「多数 agent 失败，诚实检视之下，是配置失败」——缺工具、模糊规则、缺 guardrail、噪声上下文，先查配置再怪模型（L111、L200）。
- Factory model：开发者主产物是产出代码的系统（规格+agents+质量门+反馈回路+guardrails），给成功判据而非逐步指令（L89、L201）。
- 80% problem：剩下 20%（edge case/集成/微妙正确性）吃掉全部判断力；AI 错误从语法错误演化为更隐蔽的概念性失败，「更难检出恰因代码看起来对」（L122）。
- token 经济：vibe coding 低 CapEx 高 OpEx（token burn/maintenance tax/安全修复），agentic engineering 反之；三杠杆＝高信号上下文、按需付费、按复杂度路由大小模型（批判：全章零数字）（L148-156）。
- 落地清单 16 条（个人六/领导者五/组织五）：最可抄＝「门槛设在 eval 而非 demo」「harness 当代码管（评审/版本化/具名 owner）」「显式区分原型与生产边界」（L167-171）。
- 三条耐久原则：Structure scales, vibes don't／AI 放大工程文化／人类角色演化非萎缩；终句「Generation is solved. Verification, judgment, and direction are the new craft.」——批判：生成未解决，成本移到验证侧（L182-186）；开篇 85%/41% 头牌数字引自统计聚合博客无方法学（L18、L23）。

## 去哪查
- L1-8 头部：作者与 Google 系列背景/一句话定位/全书脉络/页码口径
- L12-25 第 1 章 Introduction：三头牌数字、casual vs disciplined 区分
- L29-40 第 2 章 语法→意图：agent 定义（跑自己的循环）与五部件速览
- L44-57 第 3 章 vibe coding 词源（Karpathy 2025-02）与谱系表、验证双机制
- L61-74 第 4 章 Context Engineering：六类上下文、static/dynamic、渐进披露
- L77-93 第 5 章 新 SDLC：需求/设计/实现/测试/评审/维护逐阶段＋factory model
- L97-111 第 6 章 Harness Engineering：反直觉命题、六件套、Harness×SDLC、基准证据
- L115-126 第 7 章 双模角色（conductor/orchestrator）与 80% problem
- L130-142 第 8 章 实践：editor/terminal/background 三落点、Google Agents CLI
- L146-158 第 9 章 经济学：CapEx/OpEx、三条隐性负债、降 OpEx 三杠杆
- L162-173 第 10 章 Where to Start：三层 16 条行动清单
- L177-188 第 11 章 Conclusion：三条耐久原则与展望
- L192-205 尾部：对 Agent 设计的启示 12 条（每条带页锚）

## 何时来查
- 问「vibe coding 与 agentic engineering 怎么区分」→ L44-57 谱系表＋L167-169 清单
- 问「agent 出错怪模型还是配置、harness 建什么」→ L97-111＋L194-200
- 问「tests 与 evals 分工、evals 怎么当门禁」→ L52、L168（领导者第 2 条）
- 问「上下文/技能/token 成本怎么权衡」→ L61-74 ＋ L146-158

## 局限与勘误
- 证据弱点：METR -19% 与 25-39% 并置无调和（L85、L91）；harness 证据孤立无消融（L109）；经济学章零数字（L156）；「Generation is solved」属修辞夸张（L186）。
- 编辑硬伤：五/四部件不一致（L38）；Karpathy 术语出处与 endnote 不一致（L55）；C 编译器战果引注错位指向 Lawfare（L138-140）；注释 ¹⁴ 复用（L140）。
- 立场底色：vibe coding 妖魔化、agentic engineering 正统化（L23）；第 8 章 Google 产品贯穿、从分析滑向营销（L140）。
