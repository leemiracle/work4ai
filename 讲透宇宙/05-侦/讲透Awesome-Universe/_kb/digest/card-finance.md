---
unit: card-finance
title: 弹药目录：finance 线
type: card
source: catalog/finance.md
level: 工程
topics: [弹药目录, finance 线, 三真指标, akshare, yfinance, 回测三件套, 交易执行红线, TradingAgents, qlib, vnpy, freqtrade, ccxt, 缺口清单]
related: [card-gameai, card-rating, verify-05-akshare, verify-06-backtest-suite, verify-01-tradingagents, verify-02-ai-hedge-fund, verify-15-finance-weekly, doc-questions]
---
# finance 线弹药目录：141 仓候选池按问题空间十层评级，回测三件套与数据源全 ★，执行层只研究不实盘（95 行）
finance 线（程序员用自动化在金融上赚钱）的弹药目录（L3）：候选池是 `finance/manifest-finance.tsv`（141 仓，10 分类），按 BRIEF 问题空间（数据源→信号→回测→风控→执行→复盘）组织评级（L3）。对 agent 的用处：问「金融某环节拿哪个开源件」先看十层各自的 ★ 与层判定，再按验证记录去核。

## 根本价值
解决「金融开源件哪个能进生产管线」。独特之处是评级侧重工程成熟度而非收益——被协议化＝接口稳定，被接入＝生产链路验证过（L5）；并自带一条红线：只做弹药评级、不构成投资建议，实盘动作永远留给用户手动执行（L4）。

## 关键结论
- 评级口径同 gameai.md（L4）；图例与三真定义见 card-gameai。
- F1 数据源：akshare（23.3k）＝A股数据事实标准、首选（L11）；yfinance（25.9k）＝美股/全球数据事实标准，但非官方接口有封禁风险，须备依赖降级路径（L12）；两者的「验证」列都是 H3 验证对象（L11-12）；ta-lib-python＝信号计算层事实标准（L15）；tushare 2024-03 停更，Tushare Pro 是商业服务、非本仓（L14）。
- F2 层判定：无 ★，本土层普遍「工具可用但生态薄」；轻量入门两件套＝MyTT＋Ashare（L22）。
- F3 回测三件套全 ★：backtesting.py（轻量回测事实标准，pip 即装，AGPL 注意）（L28）、vectorbt（numba 编译，CPU 上也能秒级扫参数——与无 GPU 本机匹配）（L29）、quantstats（回测报告生成事实标准，复盘环直接用）（L30）。
- F3 的停更判定：zipline/pyfolio/alphalens 三件套均已停更，历史地位高但勿新投入（L36）；backtrader 2024-08 停更，降级为「可用但无维护」，新项目选 backtesting.py/vectorbt（L37）。
- F4 交易执行（只研究，实盘留用户）：vnpy＝国内期货/股票执行事实标准（CTP 全接口），是模拟→实盘管线的唯一本土正路（L45）；freqtrade＝加密量化事实标准，工程范式教科书（L46）；ai-hedge-fund 评 ★，是 AI 多 agent 决策链最完整开源实现，但它本身不接实盘（L44）。
- 合规红线：easytrader 是 ×合规风险——GUI 自动化券商客户端，只读其思路、不投产（L50）。
- F5：TradingAgents（122.1k）＝全球金融类 star 第一，多 agent 辩论式交易决策框架，「分析≠执行」、定位研究（L58）；qlib 被协议化（qlib 数据格式/Alpha158 因子集成社区标准），工程量重但天花板最高（L59）；TradingAgents-CN 许可 NOASSERTION，商用须确认（L63）。
- 无 GPU 的限制逐条标出：Kronos 本地推理不可行、API 化路径未知（L61）；FinGPT 模型下载＋推理无 GPU 不可行（L64）；F6 的实用捷径＝FinanceToolkit＋finBERT（轻量 CPU）＋day-trader-skill（agent 形态）（L70）。
- 其余层判定：F7 的 QuantLib 是定价库协议化基石、PyPortfolioOpt 是组合优化入口（L74）；F8 只推荐 ghostfolio 与 beancount 两个进入主线视野（L79）；ccxt 是 F9 唯一 ★（L84）；F10 用法＝awesome 系是发现新弹药的入口、FinanceDatabase 是证券主数据（L89）。
- 三个缺口：A股实时行情的稳定免费通道（akshare 稳定性 H3 待验证；tqsdk 模拟通道备选）（L93）；交易成本模型需本土化校准，属 Phase 2 工作而非仓库（L94）；glm-5.3 做金融长文档理解直接用 coding plan，无需外部仓（L95）。

## 去哪查
- L1-5 文首：候选池、评级口径、红线、优势口径
- L7-18 F1 数据源（问题空间第一环）
- L19-23 F2 A股/中文专用：一行清单＋层判定
- L24-39 F3 回测框架（问题空间核心环）：三 ★＋停更/降级判定
- L40-53 F4 交易执行（红线环——只研究，实盘留用户）
- L54-66 F5 AI 金融分析（LLM×金融主赛道）
- L67-71 F6 金融 ML/研究：一行清单＋实用捷径
- L72-75 F7 组合优化与风险
- L76-80 F8 个人财务与记账（辅助层）
- L81-85 F9 加密交易机器人
- L86-90 F10 索引层（用户点名 9 仓全覆盖）
- L91-95 本线缺口汇总：三条

## 何时来查
- 问「取 A 股或美股数据该用哪个库」→ 先读本 digest，再读 L7-18 与 verify-05-akshare
- 问「开源回测框架选哪个」→ 读 L24-39，再读 verify-06-backtest-suite
- 问「AI 做投资决策的开源件哪个最完整、能不能接实盘」→ 读 L44、L58，再读 verify-01-tradingagents、verify-02-ai-hedge-fund
- 问「没有 GPU，金融 ML 线还能做什么」→ 读 L61、L64、L70

## 局限与勘误
- 源件自带红线：只做弹药评级、不构成投资建议，实盘动作永远留给用户手动执行（L4）；F4 整层标「只研究，实盘留用户」（L40）。
- 本件是验证之前的快照：akshare、yfinance 的「验证」列写「H3 验证对象」（L11-12），缺口 1 仍写「稳定性 H3 待验证」（L93）；验证结果不在本件，见 verify-05-akshare。
- 口径差：L28 写 Phase 2 计划是「双均线在沪深300ETF 回测」，而 verify-06-backtest-suite 实际回测的是指数 sh000300（该件 L8）。
- 表格瑕疵：L49 hummingbot 行的「三真」列填的是 ○。
- 源件未见验收 caveat。
