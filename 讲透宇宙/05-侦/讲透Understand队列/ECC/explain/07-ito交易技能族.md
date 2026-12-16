# 07 · ito 交易技能族——六卡一链的"非建议性"预测市场工作流

## 一、角色定位

`ito-*` 四张卡是 ECC v2 独有技能里唯一的"商业联动"家族：它们把一套预测市场（prediction market）研究工作流以公开 teaser 技能的形式装进 harness，为独立的 Itô 篮子业务导流。出身文档 `docs/releases/2.0.0-rc.1/ito-prediction-market-skill-pack.md:3-11` 说得直白：ECC 是开源 agent-harness 底座、ECC Tools 是托管 GitHub App/Pro 面、Itô 是另一家预测市场篮子生意——三者靠"分发"连接而非股权或账务合并。README.md:141 是门面上的同款口径：六个技能"add public, non-advisory market/basket workflows while keeping live Itô API access gated and separate from ECC Tools billing"。

注意口径修正：常被称作"ito 四件"，但发布文档的 Included Skills 表（ito-prediction-market-skill-pack.md:15-22）实列 **6 张**——`ito-market-intelligence`/`ito-basket-compare`/`ito-trade-planner`/`ito-data-atlas-agent` 加上不带前缀的 `prediction-market-oracle-research` 与 `prediction-market-risk-review`。四张 `ito-*` 是 Itô 品牌面，两张 `prediction-market-*` 是通用能力面。

## 二、内部结构

六张卡全是最朴素的"单 SKILL.md 无脚本"形态（`find skills/ito-* -type f` 实测每目录仅 1 文件；行数 `wc -l` 实测 60-67 行）：

| 技能 | 行数 | 职责 |
|---|---|---|
| ito-trade-planner | 67 | 手动交易计划工作表 |
| ito-basket-compare | 63 | 篮子 vs 用户知识库对比 |
| ito-data-atlas-agent | 63 | 后台研究 agent 架构设计 |
| ito-market-intelligence | 60 | 市场/场所/流动性情报简报 |
| prediction-market-risk-review | 60 | 五门禁风险审查（门卫卡） |
| prediction-market-oracle-research | 63 | 预测市场当数据源/oracle 信号 |

每张卡都是同一套骨架：frontmatter（`origin: ECC` 标记，如 ito-trade-planner/SKILL.md:4）→ Guardrails → Workflow/Modes → Useful Skill Chains → Output Contract。分卡看要点：

- **ito-market-intelligence** 是入口卡。SKILL.md:12-13 自我定位 "public teaser skill"——默认只用公开源，Itô 数据调用必须 `ITO_API_KEY` 门控且用户显式要求（:28-29）。工作流核心是跨场所归一化：把 Polymarket/Kalshi/Itô 的事件、标的、流动性、费率、结算规则、数据延迟差异拉平（:30-31），Guardrails 还强制"事实/市场隐含信号/模型解读"三分离（:22）。
- **ito-basket-compare** 是对比卡，三种模式（SKILL.md:26-46）：vs 知识库（把篮子标的映射到用户笔记里的论断/来源/不确定性/过期假设）、vs 组合笔记（标出集中度/相关性/叙事重复暴露）、vs 财务上下文（只收用户主动提供的约束，缺了就问而不是猜）。
- **ito-data-atlas-agent** 是唯一的"设计卡"——不执行只画架构，四车道模式（SKILL.md:27-36）：research collector（公开 web/X/GitHub/场所文档）→ basket drafter（产出候选标的+权重+规则）→ risk reviewer（查数据新鲜度/结算歧义/合规/prompt-injection 暴露）→ human editor（人审通过/驳回/调整）。工作流第 4 条钉死"Produce editable parameters rather than executable orders"（:43）。
- **ito-trade-planner** 是终点卡但刻意"非执行"：SKILL.md:12-13 "intentionally non-executing"。它最特别的资产是**语言白名单**（:43-58）：允许说 "manual planning worksheet"/"questions to answer before acting"，禁说 "best trade"/"guaranteed"/"risk-free"/"optimal size"——把合规边界直接编码进措辞层。
- **prediction-market-risk-review** 是全族门卫（SKILL.md:9-11：任何工作流碰到场所认证/组合数据/自动化/可执行工具之前必须过）。五道审查门（:15-47）：Advice Boundary / Venue And Regulatory / Data Quality / Security / Privacy；输出契约（:49-57）是 scope、pass/warn/fail、blocked actions、required mitigations、safe next step 五段式。
- **prediction-market-oracle-research** 服务企业向：把预测市场当决策智能信号源。SKILL.md:19-20 是族内唯一二次跳转安全条款——链上或执行挂钩系统必须先跑 `llm-trading-agent-security` 才能授写权限。

## 三、外部连接

全族的正式链路在发布文档 :68-74 钉版：`deep-research` → `x-api` 或 `exa-search` → `ito-market-intelligence` → `ito-basket-compare` → `prediction-market-risk-review` → `ito-trade-planner`；企业场景把 trade-planner 换成 oracle-research（:76-78）。上游消费 `x-api`（社交信号）与 `exa-search`/`deep-research`（源发现），这解释了为何 x-api 也在 ECC 独有保留集里。

治理面有三层外部锚：①`docs/architecture/platform-value-loop.md` 的 "Ito Example" 节（:66-88）给出安全公开面（:72-79，五条只读能力）与门控面（:81-86，实时数据/账户态/API 回测/一切 `ITO_API_KEY` 工作流）的二分，:88 是硬边界一句话"do not place trades, do not provide investment advice, do not expose private strategy, and do not merge ECC Tools billing with Ito billing"；②**文档即契约有测试守着**——`tests/docs/platform-value-loop.test.js:77-90` 用六个 marker 串断言 platform-value-loop.md 必须包含上述边界句与 `ITO_API_KEY` 字样，:109 起还有一条"不过度宣称交易能力"的测试；③图谱层面是**零边家族**：六张卡的 document 节点都在图谱里，但彼此没有任何 skill-to-skill 边——链路只活在 SKILL.md 的 "Useful Skill Chains" 文字里（扫描器对 SKILL 正文引用不发边），家族耦合必须读原文。

## 四、数据流

一次典型遍历：用户提出篮子想法 → market-intelligence 澄清主题/场所/地域/时间范围，从场所文档与公开 API 采集，若有 ITO_API_KEY 且用户点名要 Itô 数据则只打只读端点并声明"access is gated"（ito-market-intelligence/SKILL.md:28-29，:57-59 给出缺钥匙时的标准话术）→ basket-compare 把篮子拆成标的-论断-来源映射，与用户知识库/组合笔记做对齐/冲突/缺口三分类（:31-33）→ risk-review 五门禁出 pass/warn/fail → trade-planner 产出参数表工作表（market/venue/data source/observable price/resolution rule/liquidity caveat/open questions/manual action link，ito-trade-planner/SKILL.md:31-39）。全程没有一次写操作；`ITO_API_KEY` 在仓内的 7 处 skills/ 引用全部是"只读+显式请求"语义（`grep -rn ITO_API_KEY skills/` 实测 7 处，含 risk-review 的密钥不入日志条款 :38）。

## 五、设计决策

- **非建议性优先于功能性**。六卡一半篇幅在 Guardrails 与免责措辞：trade-planner 的 Allowed/Avoid 语言表（:43-58）、basket-compare 与 market-intelligence 的结尾免责声明（basket-compare:61-63、market-intelligence:51-53）都是模板级固定文案。这是"把合规写进 prompt 结构"的示范——不是运行时拦截，而是让模型从一开始就没有越界词汇可用。
- **公开 teaser + 门控 API 的增长环**。pack 文档 :52-66 的 Growth Loop 五步与 platform-value-loop.md:90-106 的通用七步环同构：公开技能免费可用 → 用户看见 Itô 形工作流 → 重度用户申请 ITO_API_KEY → 使用产生 operator 模式 → 脱敏模式回流成新 ECC 技能。技能族在这里是**渠道产品**，"sends agent/tooling traffic toward Itô without making ECC Tools look like an Itô product"（pack :65-66）。
- **风险门是独立卡而非各卡内嵌**。五门禁单列一张卡，让任何预测市场工作流（包括未来非 Itô 的）都能复用同一道审查——关注点分离在技能粒度上的实践。
- **人的批准点是显式资产**。data-atlas 四车道的 human editor（:35-36）、trade-planner 的"research → execution-capable tooling 必须用户显式批准"（:22-23）、risk-review 的"execution-capable step 需单独实现计划+显式批准"（:59-60）——同一原则在三张卡里三次钉版。

## 六、新人提示

想理解这个家族，读三份文件就够：`docs/releases/2.0.0-rc.1/ito-prediction-market-skill-pack.md`（78 行，出身+链路全在）、`docs/architecture/platform-value-loop.md:66-88`（边界二分）、`skills/prediction-market-risk-review/SKILL.md`（门卫卡）。两个易错点：①图谱里查不到家族内部依赖边，别用图谱遍历研究它；②"四张 ito 卡"是品牌口径，治理与链路口径都是六张，写引用时注明口径。仿制同类"外部产品联动技能包"可照抄三层防线：措辞白名单 + 独立风险门卡 + 文档 marker 测试（tests/docs/platform-value-loop.test.js:77-90 可当模板）。
