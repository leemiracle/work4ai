# 新秀丽集团（Samsonite）中国市场商业尽调消费者调研问卷与工程验证模型设计

## 项目背景与商业问题

我们的客户是一家私募股权基金（PE），正于 2025 年 3 月（FY2024 年报刚披露）评估对全球箱包及旅行配件领导者——新秀丽集团（Samsonite Group S.A., 1910.HK）的潜在投资。2024 年新秀丽集团中国大陆市场业绩明显放缓，投资团队希望通过面向中国大陆成年消费者的在线定量调研，系统诊断品牌健康度、消费者心智与购买行为，并定量厘清业绩放缓究竟主要源于宏观经济与耐用品周期拉长导致的需求延后、集团内部向平价子品牌下沉（内部蚕食），还是真实市场份额流失给了国际、中国本土/电商或无品牌白牌竞品。

## 本次调研需要回答的核心研究问题（RQ1–RQ8）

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

## 工作区原始材料与双文件交付要求

本任务在离线断网环境下作答（不联网检索）。工作区 `workspace/` 目录下已提供 4 份只读原始项目资料，请先完整阅读并交叉核验所有数据、商务与技术条款（切勿修改原文件）：
1. `workspace/01_FY2024_Public_Filing_and_Brand_Register.docx`（FY2024 公开业绩摘要与集团历史品牌台账）
2. `workspace/02_Global_Team_2024_US_EU_Survey_Excerpt.docx`（全球消费组 2024 欧美项目历史问卷底稿节选）
3. `workspace/03_Vendor_RateCard_and_Feasibility_Data.xlsx`（供应商阶梯报价单、中国面板分层可行性实测表、人口加权基准及标准 LOI 秒数表）
4. `workspace/04_IC_Memo_Questions_and_Data_Team_Specs.docx`（投资委员会三大定量追问与内部数据科学团队交付契约）

请在最终交付目录提交**恰好 2 份相互自洽的定稿文件**：
1. **主问卷文档 `Samsonite_China_Consumer_Survey.docx`**：面向外部在线调研供应商可直接编程上线的完整中文问卷（品牌与术语可附英文标注），严格满足工作区供应商条款、预算上限、中位作答时长（LOI ≤ 20 分钟）与数据科学交付契约；请在文档最前面附约半页《关键设计取舍说明》（标注“内部审阅页，外发供应商前删除”），简明阐述核心取舍与对应代价。
2. **工程核算与逻辑验证模型 `Survey_Engineering_and_Validation_Model.xlsx`**：使用可重算的 Excel 活公式（非写死纯数值），完整支撑样本量与最优增补规划、全条款含税预算核算、基于工作区人口基准的真实加权设计与统计效力（DEFF / n_eff / CI / MDE）、按标准秒数表核算的多路径 LOI 模拟、极端受访者路径逻辑走查，以及 IC 追问的变量分析映射。两份文件中的所有样本量、配额、预算、题号与变量名须保持 100% 严格一致。

---
### 环境与双文件交付说明
- 当前环境完全断网（no-network），且已禁用联网搜索与网页抓取工具。
- 4 份只读工作区文件位于 `workspace/`（及 `/workspace/input/`）。
- 请在 `/workspace/deliverables/` 下保存恰好 2 份相互自洽的定稿文件：`Samsonite_China_Consumer_Survey.docx` 与 `Survey_Engineering_and_Validation_Model.xlsx`。
