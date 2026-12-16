# catalog: finance — 弹药目录

> 消费方：`../../finance/`（程序员用自动化在金融上赚钱）。全量候选池=`finance/manifest-finance.tsv`（141 仓，10 分类，star+license 列）；本文件按 BRIEF 问题空间（数据源→信号→回测→风控→执行→复盘）组织评级。
> 评级口径同 gameai.md。**红线**：本目录只做弹药评级，不构成投资建议；实盘动作永远留给用户手动执行。
> 结构性优势口径：程序员散户的优势=数据管道/回测工程/纪律执行——评级侧重**工程成熟度**（被协议化=接口稳定，被接入=生产链路验证过）。

## F1 数据源（问题空间第一环——数据不稳一切白搭）

| 项目 | ★ | 三真(微/接/协) | 结论 | 验证 | 接入建议 |
|---|---:|---|---|---|---|
| akfamily/akshare | 23.3k | 强·强·**强** | ★ | H3 验证对象 | **A股数据事实标准**：全品类接口聚合+MIT；首选 |
| ranaroussi/yfinance | 25.9k | 强·强·**强** | ★ | H3 验证对象 | 美股/全球数据事实标准（被引 5 共识）；非官方接口有封禁风险，备依赖降级路径 |
| openbq-org/OpenBB | 75.3k | 强·中·中 | ★ | 未验证 | 终端+SDK 全家桶；平台型（迁仓 OpenBB-finance→openbq-org 注意 URL） |
| waditu/tushare | 15.5k | 强·中·中 | ×停更 | — | 老牌但 2024-03 停更；Tushare Pro 是商业服务（积分制）非本仓 |
| TA-Lib/ta-lib-python | 12.4k | 强·强·**强** | ★ | 未验证 | 技术指标库协议化 20 年（C 底座）；信号计算层事实标准 |
| shidenggui/easyquotation | 5.5k | 中·中·弱 | ● | 未验证 | A股实时行情轻量抓取；同作者 easytrader 合规风险高 |
| FinMind/FinMind | 2.9k | 中·中·弱 | ○ | — | 台股数据，边缘需求 |

## F2 A股/中文专用（散户主战场的本土化层）

simonlin1212/a-stock-data(11.7k●) · je-suis-tm/quant-trading(11.2k●·**教程级策略合集**) · sngyai/Sequoia-X(8.6k○·基本面自动筛选) · hugo2046/QuantsPlaybook(6.9k●·中文量化策略笔记本) · waditu/czsc(6.6k○·缠论) · 1nchaos/adata(5.4k●·多源聚合) · shinnytech/tqsdk(5.1k●·**天勤：期货实盘框架含模拟**·注意商业组件) · Micro-sheep/efinance(4.2k●·东财数据) · mpquant/Ashare(3.9k●·**单文件免费数据层**·MIT 未标注注意) · mpquant/MyTT(2.9k●·**通达信指标转 Python**·协议转换器思路) · mootdx/mootdx(○·通达信协议) · pytdx(×归档) · wtpy(○·C++ 内核 wondertrader 的 Python 壳) · qteasy(○)
**层判定**：无 ★——本土层普遍「工具可用但生态薄」；MyTT+Ashare 组合是**轻量入门的两件套**（单文件依赖少=接入成本最低）。

## F3 回测框架（问题空间核心环）

| 项目 | ★ | 三真 | 结论 | 接入 |
|---|---:|---|---|---|
| kernc/backtesting.py | 9.2k | 中·强·中 | ★ | **轻量回测事实标准**（pip 即装）；BRIEF Phase 2「双均线在沪深300ETF 回测」直接用它；AGPL 注意 |
| polakowo/vectorbt | 9.8k | 强·强·中 | ★ | 向量化回测性能王者；numba 编译=CPU 上也能秒级扫参数——**与无 GPU 本机匹配** |
| ranaroussi/quantstats | 7.9k | 强·强·中 | ★ | 回测报告生成事实标准（与 backtesting.py/vectorbt 均有配套教程）；复盘环直接用 |
| nkaz001/hftbacktest | 5.1k | 中·中·弱 | ○ | Rust HFT 级订单簿回测——超出散户需求，先进 |
| fasiondog/hikyuu | 3.7k | 中·中·弱 | ● | C++ 内核中文框架，交叉验证备选 |
| yutiansut/QUANTAXIS | 11.4k | 中·中·弱 | ○ | 全家桶庞大复杂，学习成本高 |
| Fincept-Corporation/FinceptTerminal | 33.7k | 弱·中·无 | ○ | star 高但新仓证据弱+AGPL；终端形态 |
| jesse-ai/jesse(8.8k●) / rqalpha(6.9k●·A股事件驱动老牌) / zvt(4.3k●) / pmorissette/bt(3.0k●·组合再平衡) / edtechre/pybroker(○) / RyanCodrai/turbovec(○·Rust 新) / myhhub/stock(○·爬虫+策略+Flask) / abu(○·arlo 系) / gs-quant(○·机构 API) / QuantDinger/valuecell/StockSharp/wondertrader(○) | — | — | ○ | 长尾备选 |
| quantopian/zipline | 20.2k | 强·强·中 | ×停更 | 教材遗产；quantopian 系三件套（zipline/pyfolio/alphalens）均已停更——**历史地位高但勿新投入**，其文档仍是最佳教材之一 |
| mementum/backtrader | 23.7k | 强·强·中 | ○ | 2024-08 停更但存量用户巨大、教程最全——**降级为「可用但无维护」**，新项目选 backtesting.py/vectorbt |
| stefan-jansen/machine-learning-for-trading | 21.8k | 强·中·弱 | ●(教材) | ML4T 教材配套代码——学习路径资产非生产弹药 |

## F4 交易执行（红线环——只研究，实盘留用户）

| 项目 | ★ | 三真 | 结论 | 接入 |
|---|---:|---|---|---|
| virattt/ai-hedge-fund | 64.6k | 强·中·弱 | ★ | **AI 多 agent 决策链最完整开源实现**（MIT）——研究「AI 怎么做投资决策」的模板；注意它本身不接实盘 |
| vnpy/vnpy | 46.3k | 强·强·**强** | ★ | **国内期货/股票执行事实标准**（CTP 全接口）；若走模拟→实盘管线，唯一本土正路；MIT |
| freqtrade/freqtrade | 56.8k | 强·强·**强** | ★ | **加密量化事实标准**（策略→回测→paper→live→Telegram 全闭环+容器化）——工程范式教科书，即便不做加密也值得抄其架构 |
| nautechsystems/nautilus_trader | 31.5k | 强·中·中 | ● | backtest-to-live 一致性设计（Rust 内核）；事件驱动工程参考 |
| QuantConnect/Lean | 22.5k | 强·中·中 | ○ | C# 引擎级；绑定 QC 商业平台 |
| hummingbot | 21.2k | ○ | ○ | 做市专用 |
| shidenggui/easytrader | 10.3k | 弱·中·弱 | **×合规风险** | GUI 自动化券商客户端=违反券商条款风险最高——**只读其思路，不投产** |
| UFund-Me/Qbot | 18.8k | ×静止 | × | 2026-03 后静止+star 低估修正史 |
| scrtlabs/catalyst | ×归档 | — | × | 勿投入 |

## F5 AI 金融分析（LLM×金融主赛道）

| 项目 | ★ | 三真 | 结论 | 接入 |
|---|---:|---|---|---|
| TauricResearch/TradingAgents | 122.1k | 强·中·弱 | ★ | **全球金融类 star 第一**（被引 5）：多 agent 辩论式交易决策框架（Apache-2.0）——LLM 金融决策的结构模板；**分析≠执行**，定位研究 |
| microsoft/qlib | 50.2k | 强·强·**强** | ★ | 微软 AI 量化平台：数据→因子→模型→回测全链；**被协议化**（qlib 数据格式/Alpha158 因子集成社区标准）；工程量重但天花板最高 |
| ZhuLinsen/daily_stock_analysis | 70.4k | 弱·中·弱 | ● | 每日 AI 股评流水线；star 高成色待验 |
| shiyu-coder/Kronos | 47.6k | 弱·中·弱 | ○ | 金融时序基础模型——本地推理不可行（无 CUDA），API 化路径未知 |
| HKUDS/Vibe-Trading | 38.1k | 中·中·弱 | ● | **已有全链知识**（讲透HKUDS）；对话式交易 agent 交互范式 |
| hsliuping/TradingAgents-CN | 32.9k | 弱·中·弱 | ● | TradingAgents 中文分支；**许可 NOASSERTION 商用须确认** |
| AI4Finance-Foundation/FinGPT | 21.6k | 强·中·中 | ● | 金融 LLM 微调开山系；模型下载+推理=无 GPU 不可行，思路与数据集可参考 |
| AI4Finance-Foundation/FinRobot | 8.4k | 弱·中·弱 | ○ | FinGPT 后继 agent 层 |

## F6 金融 ML/研究（fcat9）

AI4Finance-Foundation/FinRL(17.1k●·**RL 交易学术起点**·被引 4) · xbtlin/ai-berkshire(17.1k○) · firmai/financial-machine-learning(8.8k●·**数据集索引**) · Jakeschincariol/day-trader-skill(7.1k●·**skill 形态**直接可改造) · The-Swarm-Corporation/AutoHedge(6.7k○) · google/tf-quant-finance(5.6k●·被引 4) · JerBouma/FinanceToolkit(5.5k●·**轻量金融工具箱 pip 即用**) · TradeMaster-NTU(3.1k○) · ProsusAI/finBERT(2.3k●·情绪分析经典模型·CPU 可跑) · Alpha-Dojo/DojoAgents / simonlin1212/Vibe-Research / imbue-bit/AlphaGPT / FinRL-Meta / FinNLP / FinMem / FinCon(○)
**层判定**：FinRL 是学术 RL 线入口（复现成本高）；**实用捷径=FinanceToolkit+finBERT（轻量 CPU）+ day-trader-skill（agent 形态）**。

## F7 组合优化与风险（fcat7）

lballabio/QuantLib(7.8k★·**定价库协议化基石** 20 年) · PyPortfolio/PyPortfolioOpt(6.2k★·组合优化入口 pip 即用) · quantopian/pyfolio(6.4k×停更)+alphalens(4.5k×停更)+empyrical(1.5k)（三件套遗产，教程仍可用） · hudson-and-thames/mlfinlab(5.0k○·已转商业) · dcajasn/Riskfolio-Lib(4.6k●) · domokane/FinancePy(3.2k●) · pmorissette/ffn(2.7k●) · cvxgrp/cvxportfolio(1.3k○) · man-group/ArcticDB(2.6k○·时序 DB，数据量大时再上)

## F8 个人财务与记账（fcat3——辅助层，与「赚钱」主线弱相关）

actualbudget/actual(30.2k★·自托管记账首选·MIT) · firefly-iii(25.2k●) · ghostfolio(9.7k●·**投资组合追踪**——与量化主线最相关) · beancount(6.2k★·纯文本记账**协议化**·Fava WebUI) · hledger(4.8k●)/ledger(6.1k●) 纯文本双雄 · maybe(×归档→we-promise/sure 承接○) · midday(○) · gnucash/kmymoney/moneymanagerex(○老) · 其余(○)
**判定**：只推荐 ghostfolio（组合追踪接量化产出）与 beancount（复式记账数据结构）两个进入主线视野。

## F9 加密交易机器人（fcat8）

ccxt/ccxt(44.9k★·**交易所统一 API 协议化最强**·被引 4·全行业底座) · freqtrade-strategies(5.6k●·策略合集) · OctoBot(6.9k○) · gekko(×停更) · 其余 10 仓(○·binance-trading-bot/gocryptotrader/Krypto 等长尾)
**判定**：ccxt 是本层唯一 ★（数据+执行统一接口）；机器人大军=freqtrade 生态的注脚。

## F10 索引层（用户点名 9 仓全覆盖✓）

wilsonfreitas/awesome-quant(30.6k★·**量化总索引**·被引最多的金融清单) · paperswithbacktest/awesome-systematic-trading(15.3k★·含回测数据集线索) · georgezouq/awesome-ai-in-finance(6.7k●·AI 金融) · JerBouma/FinanceDatabase(9.6k●·**股票元数据库**·pip 即用) · thuquant/awesome-quant(5.7k●·中文量化) · LLMQuant/quant-wiki(4.4k○) · EliteQuant(4.3k○·多语言实现对照) · cybergeekgyan/Quant-Developers-Resources(4.1k○) · FinMind(2.9k○)
**用法**：awesome 系=发现新弹药的人口；FinanceDatabase=证券主数据。

## 本线缺口汇总

1. **A股实时行情的稳定免费通道**（akshare 覆盖但稳定性 H3 待验证；tqsdk 模拟通道备选）
2. **交易成本模型**（佣金/印花税/滑点参数化）——backtesting.py 自带参数需本土化校准，属 Phase 2 工作而非仓库
3. 智谱 glm-5.3 做金融长文档理解（研报/公告）——直接用 coding plan，无需外部仓
