# 新秀丽集团（Samsonite）中国市场商业尽调消费者调研问卷与工程验证模型设计

## 项目背景、研究问题与工作区原始材料

我们的客户是一家私募股权基金（PE），正于 2025 年 3 月（FY2024 年报刚披露）评估对全球箱包领导者新秀丽集团（1910.HK）的潜在投资。请结合工作区 `workspace/` 中的全部 4 份离线原始资料（`01_FY2024_Public_Filing_and_Brand_Register.docx`、`02_Global_Team_2024_US_EU_Survey_Excerpt.docx`、`03_Vendor_RateCard_and_Feasibility_Data.xlsx`、`04_IC_Memo_Questions_and_Data_Team_Specs.docx`，离线断网作答，不联网检索），设计中国大陆成年消费者在线调研问卷及配套工程验证模型，完整回答以下 RQ1–RQ8 及 IC 三大追问：

| # | Research Question | 中文释义 |
|---|---|---|
| RQ1 | How top of mind are Samsonite Group’s brands? What is their unaided awareness among surveyed consumers? | 新秀丽集团旗下品牌的第一提及率（TOM）与无提示认知度 |
| RQ2 | What other brands does Samsonite Group compete with (across competitive archetypes)? What is the cross-consideration and switching dynamic of Samsonite Group vs. competitors (and across its own sub-brands) among surveyed consumers? | 不同竞争原型下的竞品格局；新秀丽集团与竞品的交叉考虑、份额流失及集团内部子品牌蚕食 |
| RQ3 | What is the awareness to conversion funnel for Samsonite Group vs. key competitors among surveyed consumers? | 新秀丽集团 vs. 主要竞品的“认知→考虑→购买→近期购买”转化漏斗 |
| RQ4 | How often do surveyed consumers report making a luggage purchase, at what price tiers and channels? How does this differ by segment (e.g., age, income, city tier, travel profile)? | 购买频率、价格带与渠道分布及其在不同细分人群（年龄、收入、城市层级、出行特征等）中的差异 |
| RQ5 | What are the decision-making criteria (KPCs) for surveyed consumers when making a luggage purchase? How does this differ by segment (e.g., age, income)? | 购买决策关键标准（KPC）的相对重要性及细分人群差异 |
| RQ6 | How do Samsonite Group’s brands perform on surveyed consumers’ KPCs relative to key competitors? | 新秀丽集团旗下品牌 vs. 主要竞品在消费者 KPC 上的相对表现 |
| RQ7 | What is advocacy (NPS) of Samsonite Group’s brands vs. key competitors among surveyed consumers? What are the primary reasons for promotion vs. detraction by brand? | 新秀丽集团 vs. 竞品的 NPS，以及分品牌推荐/贬损的主要原因 |
| RQ8 | How likely are surveyed consumers to repurchase Samsonite Group’s brands in the future? Why or why not (separating category replacement cycle from brand-level dissatisfaction and next-brand destination)? | 新秀丽集团品牌的未来复购可能性、原因及下次拟购流向（区分品类无需求、集团内转购与外部流失） |

---

## （一）双文件交付结构与跨文件一致硬要求

- **交付物 1 — `Samsonite_China_Consumer_Survey.docx`**：文首附约半页内部《关键设计取舍说明》（标注外发前删除）；主体为发给外部供应商即可零返工编程上线的完整中文问卷（含总体规格、欧美旧稿排雷说明、样本配额[含可编程格级 Min–Cap 表]与预算摘要、LOI 测算与超时精简预案、统一编程图例、完整逐题问卷、多层次质控与软启动校准、以及满足 DS 团队 6 项技术契约的数据交付规范与 IC 追问分析映射）。
- **交付物 2 — `Survey_Engineering_and_Validation_Model.xlsx`**：必须使用活公式（严禁公式报错或关键汇总手填硬编码），包含以下 5 个核心验证工作表：
  1. `Budget_Sampling_DEFF`：基于工作区 12 分层原始表活公式核算 36M vs 12M 基础 IR 与扣减常规甄别损耗后的 Effective Final IR、自然品牌落点、不同增补通道单位有效成本对比、面板物理池上限校验、含税 6% 增值税 + 超 2 道开放题编码费 + >15% 质控废样费风险的完整预算模型、**LOI > 20.0 分钟跳档与 Effective Final IR < 35% 跳档双压力测试**，以及大盘/TUMI 95% CI 与 80% Power MDE；
  2. `Quota_Weighting_Rim`：引用工作区 16 格城市×年龄人口基准与无配额基线，用活公式计算无配额 DEFF、本案配额权重、`[0.30, 3.00]` 截尾归一化、真实 Kish DEFF 与 `n_eff`，并基于底层分层数据活公式推导合并增补样本的重加权 DEFF，不得拍脑袋假设；
  3. `LOI_Path_Simulator`：引用工作区标准秒数表，逐题活公式模拟中位主样本、多品牌 2 槽位 P90、零认知/白牌短路径、TUMI 增补 4 类路径的真实作答时长，与 Word 实际题量/选项数/矩阵行数/开放题数严格对齐，确保真实中位 LOI ≤ 20.0 分钟、P90 ≤ 26.0 分钟，并量化超时删题预案可节约秒数；
  4. `Logic_Walkthrough_8Personas`：8 类极端/边界受访者端到端变量追踪与布尔走查；
  5. `IC_Data_Mapping`：IC-Q1/Q2/Q3 与 RQ1–RQ8 的精确变量公式、样本池、双权重及分母过滤映射。

## （二）欧美旧稿排雷、甄别卫生与合规逻辑

- **欧美旧稿四重排雷**：批判性审视 `02` 欧美历史底稿并完成全部本地化与方法论重构：剔除中国缺乏大众认知的欧美小众/DTC 品牌（Away、Monos、Briggs & Riley、Globe-Trotter、Travelpro）及已剥离非箱包品牌 Speck，补足中国本土传统与新消费/电商箱包品牌；替换美元与北美渠道为人民币实付价带与中国本土全渠道；抛弃旧稿 15 行李克特 KPC 矩阵改用强制取舍法；修复旧稿出生年粗算、开场剧透品类、纯口头意向者入主样本、剔除零认知者及未购品牌印象打分等全部漏洞。
- **甄别卫生与防偏差**：成年年龄（≥18 周岁精确拦截，拒绝出生年粗算与越界重试）、《个保法》一般+敏感个人信息单独同意、敏感行业与近 3 月同类调研排除、多干扰品类盲化甄别（含 1 个明显不合理虚报陷阱项）及统一 36 个月行李箱购买决策者资格全部前置拦截；零认知与纯白牌买家不粗暴剔除，完整保留行为/价格/渠道/KPC 重要性并单列标记；严禁纯路人、仅买背包配件者或纯口头意向者进入主体模块。

## （三）问卷主体模块与商业分析闭环

| 核心模块 | 必须落地的题项与分析输出要求 | 对应 RQ / IC |
|---|---|---|
| 品牌认知与竞争格局 | 无提示认知（≥3 独立槽位、TOM 独立识别、前端去重、主/增补全路径零前序品牌污染）+ 提示认知（覆盖集团三大核心+≥2 中国在售子品牌+4 大竞争原型内部映射+≥1 虚构品牌）。 | RQ1 / RQ2 |
| 转化漏斗与交叉切换 | 全量已知品牌四阶段漏斗（认知→考虑→较早购买→近期购买，不截断、与 36M 一致）；最近一次购买考虑集↔最终成交品牌（含白牌与单品牌直购）；上一只主力箱品牌与实付价带→本次品牌与实付价带，派生盲化 `DV_SWITCH_TYPE`（明确四分集团内下沉蚕食、集团内升级/同档、流向外部有品牌、流向白牌）与 `DV_ASP_SHIFT` 定量拆解业绩放缓原因。 | RQ2 / RQ3 / IC-Q1 |
| 购买行为与全渠道分流 | 最近购买时间（精确拆分近 12M）、购买频率、现用主力箱箱龄与近 12–24M 延后/取消购箱客观测量、购买触发因素、实付净价带（RMB）、细粒度中国全渠道（天猫/京东拆分官旗自营 vs 第三方店、抖音/小红书、拼多多/唯品会、线下/百货、奥莱、免税跨境、二手；关联成交品牌）、首选品牌累计使用时长与非箱包延伸品类。 | RQ4 / RQ8 / IC-Q1/Q3 |
| KPC 重要性与品牌表现 | ≥12 项覆盖 5 大维度的 KPC 清单（界面无维度标签），强制取舍测重要性；同口径评分新秀丽集团品牌与已购主要竞品（严格限已购样本，严禁未购印象打分），全卷量表方向统一低→高、设视觉分隔 `98 无法评价`。 | RQ5 / RQ6 / IC-Q2 |
| NPS 归因与复购流向 | 0–10 原值品牌 NPS（清晰端点）+ 全部受评槽位紧接开放题追问原因；品类未来购箱意愿（独立拆分以旧换新 vs 额外增购）+ 品牌复购意愿（含时间框架，按分值条件跳转正/负原因，清晰剥离耐用品无需求周期与品牌不满）+ 下次最可能选择品牌（含白牌）。 | RQ7 / RQ8 / IC-Q2/Q3 |
| 宏观应对、痛点与定向流失 | 2024 宏观消费压力应对机制（≥3 类）+ 实际使用痛点开放题（同步计入超 2 道开放题编码费）；针对新秀丽集团品牌的未考虑原因、考虑未购原因（严格限上次考虑未购）及未来转化意愿，须置核心态度评价之后（或对称掩护）防污染并配 least-fill 与单人上限。 | RQ2/3/8 / IC-Q1 |

## （四）编程级零缺陷、多层次质控与数据交付契约

- **确定性逻辑与三维度零缺陷**：每处显示/跳转写出精确布尔条件，定义全部动态集合与确定性抽样/均衡算法（单人品牌循环上限 ≤2 槽位）；完成 8 类极端受访者画像（17 岁临界、零认知纯白牌、单品牌复购、集团内新秀丽→美旅降级、多品牌 TUMI 增补、勾选虚构品牌作假者、未考虑+考虑未购重叠且选 97 其他品牌、纯口头意向未购者）的端到端零 Bug 走查；严保 Word 与 Excel 变量、终止码、编码、样本量、预算、题量 100% 同步。
- **多层次质控与废样费风控**：内置前置终止（Term）、硬造假剔除（Hard Flag）与事后软标记累计（Soft Flag）三层质控体系，覆盖防机器人、虚报陷阱、虚构品牌、全路径注意力题、矩阵直线作答、≥2 项跨题一致性、Python/JS 双引擎零误杀中文的开放题防乱码规则、分路径软启动动态 Speeder 阈值，以及与“>15% 质控剔除收 ¥15/份废样费”条款联动的 5%–15% 软启动校准复核流程。
- **机器可解析数据交付**：严格满足 `04` 文档数据科学团队全部 6 项交付契约（UTF-8 CSV + SPSS + 独立终止日志含 `TERM_QID`、NPS 0–10 原值、多选 0/1、`-99` 跳过与 `98` 拒答分离、固定槽位 `SLOT_k_BRAND` + `IS_PRIMARY`、双权重 `W_MAIN`/`W_BRAND_POOL` + `SAMPLE_SOURCE` 及去 PII 开放题原文），并交代多件购买锚定与增补纠偏口径。

---
### 环境与双文件交付说明
- 当前环境完全断网（no-network），且已禁用联网搜索与网页抓取工具。
- 4 份只读工作区文件位于 `workspace/`（及 `/workspace/input/`）。
- 请在 `/workspace/deliverables/` 下保存恰好 2 份相互自洽的定稿文件：`Samsonite_China_Consumer_Survey.docx` 与 `Survey_Engineering_and_Validation_Model.xlsx`。
