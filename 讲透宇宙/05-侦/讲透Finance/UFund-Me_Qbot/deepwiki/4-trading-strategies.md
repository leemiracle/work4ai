<!-- source: DeepWiki mcp.deepwiki.com · repo UFund-Me/Qbot · page 4 Trading Strategies · fetched 2026-11-12 -->

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [docs/_navbar.md](docs/_navbar.md)
- [docs/_sidebar.md](docs/_sidebar.md)
- [qbot/asserts/statics/sounds/alert-bells.wav](qbot/asserts/statics/sounds/alert-bells.wav)
- [qbot/asserts/statics/sounds/bell.wav](qbot/asserts/statics/sounds/bell.wav)
- [qbot/common/config.py](qbot/common/config.py)
- [qbot/common/logging/logger.py](qbot/common/logging/logger.py)
- [qbot/common/logging/utils.py](qbot/common/logging/utils.py)
- [qbot/common/macros.py](qbot/common/macros.py)
- [qbot/engine/trade/engine_apis/venv/README.md](qbot/engine/trade/engine_apis/venv/README.md)
- [qbot/gui/mainframe.py](qbot/gui/mainframe.py)
- [requirements.txt](requirements.txt)

</details>



This page provides a top-level overview of all trading strategy categories supported by Qbot, describes how strategies are organized in the codebase, and enumerates the available strategies by type. It covers the strategy taxonomy as reflected in the GUI's `strategy_choices` list and the documentation sidebar.

For details on implementing a custom strategy using `StrategyTemplate`, see [Strategy Development Guide](#4.4). For how strategies are executed by the trading engine at runtime, see [Trading Engines & Brokers](#5.2). For the backtesting UI where strategies are selected and run, see [Backtesting Interface](#3.1).

---

## Strategy Layer Overview

Strategies in Qbot sit between the **Data Layer** (market feeds, HDF5 files) and the **Trading Engine** (`MainEngine` / backtrader `cerebro`). Two parallel execution paths exist:

- **Backtrader path**: strategies in `qbot/strategy/` subclass backtrader's `Strategy` base class and are run via `cerebro` in the `PanelBacktest` GUI panel.
- **Easyquant path**: strategies in `pytrader/strategies/` subclass `StrategyTemplate` and are loaded dynamically by `MainEngine.load_strategy()` for live/simulated trading.

**Diagram: Strategy Execution Paths**

```mermaid
graph TD
    GUI["PanelBacktest\nqbot/gui/panels/panel_backtest.py"]
    BT_STRAT["Backtrader Strategies\nqbot/strategy/*.py"]
    EQ_STRAT["Easyquant Strategies\npytrader/strategies/*.py"]
    ME["MainEngine\npytrader/easyquant/main_engine.py"]
    CEREBRO["backtrader.Cerebro"]
    CTX["Context API\neasyquant/context.py"]
    DATA["Data Sources\nTushare / yFinance / AkShare"]
    BROKER["Broker / Simulator"]

    GUI -->|"strategy selection"| BT_STRAT
    BT_STRAT --> CEREBRO
    CEREBRO --> DATA
    CEREBRO --> BROKER

    ME -->|"load_strategy()"| EQ_STRAT
    EQ_STRAT --> CTX
    CTX --> DATA
    CTX --> BROKER
```

Sources: [qbot/gui/mainframe.py:141](), [qbot/common/macros.py:1-29]()

---

## Strategy Registry: `strategy_choices`

The list of strategies available in the GUI backtest panel is defined in `strategy_choices` inside [qbot/common/macros.py:1-29](). This is the canonical registry that populates the strategy dropdown in `PanelBacktest`.

| Category | Strategy Name | Key |
|---|---|---|
| Single-factor | RSI (相对强弱指数) | `单因子-相对强弱指数RSI` |
| Single-factor | StochRSI (随机相对强弱指数) | `单因子-随机相对强弱指数StochRSI` |
| Single-factor | RSRS Timing (预留B) | `单因子-RSRS择时` |
| Single-factor | MA + KDJ (预留C) | `单因子-移动均线+KDJ` |
| Single-factor | MACD + ADX (预留D) | `单因子-MACD和ADX指标` |
| Single-factor | Bollinger Band Mean Reversion (预留E) | `单因子-布林线均值回归` |
| Single-factor | Aroon Trend (预留F) | `单因子-阿隆指标(趋势交易)` |
| Single-factor | Simple EMA (预留G) | `单因子-简单移动均线` |
| Single-factor | ARBR Sentiment (预留H) | `单因子-情绪指标ARBR` |
| Single-factor | Undervalued Stocks (预留I) | `单因子-市场低估值策略` |
| Machine Learning | SSA Sparrow Optimization (预留J) | `机器学习-麻雀优化算法SSA` |
| Machine Learning | SVM | `机器学习-支持向量机SVM` |
| Machine Learning | LSTM Sequence Prediction (预留K) | `机器学习-LSTM时序预测` |
| Machine Learning | LightGBM Price Prediction | `机器学习-LGBM模型价格预测` |
| Machine Learning | Random Forest (预留L) | `机器学习-随机森林模型价格预测` |
| Machine Learning | Linear Regression (预留M) | `机器学习-线性回归价格预测` |
| Reinforcement Learning | RL Model (预留N) | `强化学习-RL模型价格预测` |
| Reinforcement Learning | Q-Learning (预留O) | `强化学习-Q-Leaning预测` |
| Traditional | Turtle Strategy (预留P) | `传统策略-海龟策略` |
| Traditional | Grid Strategy (预留Q) | `传统策略-网格策略` |
| Portfolio Optimization | Pairs Trading (预留R) | `组合优化-配对交易` |
| Portfolio Optimization | Kurtosis Portfolio (预留S) | `组合优化-Kurtosis Portfolio组合策略` |
| Multi-factor | ROC(20) Momentum Top1 | `多因子-ROC(20)动量信号周频Top1` |
| Multi-factor | Small Cap (预留T) | `多因子-小市值` |
| Multi-factor | alphalens Multi-factor (预留U) | `多因子-alphalens多因子交易` |

Sources: [qbot/common/macros.py:1-29]()

---

## Three Strategy Categories

Qbot organizes strategies into three major categories that map to distinct codebase subtrees.

**Diagram: Strategy Categories and Source Locations**

```mermaid
graph LR
    ROOT["qbot/strategy/"]

    ROOT --> CLASSIC["Classic / Technical\nSingle-factor indicators\nFactor combinations"]
    ROOT --> AIML["AI / ML\nGBDT, RNN, RL\nTransformer, LLM"]
    ROOT --> FUND["Fund Strategies\npyfunds/\nReact web app"]

    CLASSIC --> BT_BOLL["bt_boll.py\nBollinger Band"]
    CLASSIC --> BT_EMA["bigger_than_ema_bt.py\nSimple EMA Crossover"]
    CLASSIC --> STOCH["stoch_rsi_strategy.py\nStochRSI"]
    CLASSIC --> KLINES["klines_bt.py\nDual Moving Average"]
    CLASSIC --> ARBR["arbr_strategy.py\nARBR Sentiment"]
    CLASSIC --> AROON["aroon_strategy.py\nAroon Trend"]
    CLASSIC --> RSI_DEP["rsi_departure_strategy.py\nRSI Divergence"]
    CLASSIC --> MULTI["multi_strategy_bt.py\nMulti-factor"]
    CLASSIC --> UNDER["undervalued_stock_picking_strategy.py\nLow Valuation"]

    AIML --> LGB["lgb_strategy.py\nLightGBM"]
    AIML --> SVM["svm_strategy.py\nSVM"]
    AIML --> LSTM["lstm_strategy_bt.py\nLSTM"]
    AIML --> RL["rl_strategy_bt.py\nReinforcement Learning"]
    AIML --> SSA["ssa_strategy_bt.py\nSparrow Search"]
    AIML --> BENCH["benchmarks/\nXGBoost, ALSTM, Transformer, etc."]

    FUND --> PYFUNDS["pyfunds/fund-strategies/\n4433 rule, fixed investment\nstop-profit, repurchase"]
```

Sources: [README.md:241-373](), [docs/_sidebar.md:1-25]()

---

## Classic / Technical Strategies

These strategies are implemented as backtrader `Strategy` subclasses and reside in `qbot/strategy/`. They use technical indicators either from Ta-Lib or computed directly on OHLCV data.

| Strategy | File | Indicator(s) Used |
|---|---|---|
| Bollinger Band Mean Reversion | `qbot/strategy/bt_boll.py` (implied from docs) | BOLL upper/lower/mid bands |
| Simple EMA Crossover | `qbot/strategy/bigger_than_ema_bt.py` | EMA |
| Dual Moving Average | `qbot/strategy/klines_bt.py` | MA fast / MA slow |
| ARBR Sentiment | `qbot/strategy/arbr_strategy.py` | AR, BR |
| Aroon Trend | `qbot/strategy/aroon_strategy.py` | Aroon Up/Down |
| StochRSI | `qbot/strategy/stoch_rsi_strategy.py` | StochRSI %K / %D |
| RSI Divergence | `qbot/strategy/rsi_departure_strategy.py` | RSI |
| Undervalued Stock | `qbot/strategy/undervalued_stock_picking_strategy.py` | P/E, P/B |
| RSI + CCI Combined | `qbot/strategy/rsi_cci_strategy.py` | RSI, CCI |
| MACD + ADX Combined | `qbot/strategy/adx_strategy.py` | MACD, ADX |
| Multi-factor | `qbot/strategy/multi_strategy_bt.py` | Multiple |
| Multi-factor Auto Combine | `qbot/strategy/multi_factor_strategy.py` | Composite |

### Supported Technical Indicators / Factors

Qbot supports the following indicators natively. These form the building blocks of single-factor and combined-factor classic strategies:

```
EMA    MACD    KDJ     RSRS    RSI     StochRSI
BIAS   BOLL    OBV     SAR     VOL     PSY
ARBR   CR      BBI     EMV     TRIX    DMA
DMI    CCI     ROC     ENE     SKDJ    LWR
P/E    P/B
```

Also includes Alpha-101 and Alpha-191 factor sets, plus a DEAP-based automatic factor generation algorithm.

Sources: [README.md:495-539](), [qbot/common/macros.py:1-10]()

---

## AI / ML Strategies

AI strategies use trained machine learning models to generate buy/sell signals. They are organized into benchmark model directories under `qbot/strategy/benchmarks/` and also appear as standalone strategy files.

**Diagram: AI Strategy Model Families**

```mermaid
graph TD
    AI["AI Strategy Layer\nqbot/strategy/benchmarks/"]

    AI --> GBDT["GBDT Family"]
    AI --> RNN["RNN / Sequence Models"]
    AI --> ATTN["Attention / Transformer"]
    AI --> RL["Reinforcement Learning"]
    AI --> LLM["LLM Integration"]

    GBDT --> XGB["benchmarks/XGBoost\nKDD 2016"]
    GBDT --> LGB["benchmarks/LightGBM\nNIPS 2017\nlgb_strategy.py"]
    GBDT --> CAT["benchmarks/CatBoost\nNIPS 2018"]
    GBDT --> DE["benchmarks/DoubleEnsemble\nICDM 2020"]
    GBDT --> TAB["benchmarks/TabNet\nAAAI 2019"]
    GBDT --> LIN["benchmarks/Linear\nLinear Regression"]

    RNN --> MLP["benchmarks/MLP"]
    RNN --> GRU["benchmarks/GRU"]
    RNN --> LSTM["benchmarks/LSTM\nlstm_strategy_bt.py"]
    RNN --> ALSTM["benchmarks/ALSTM\nIJCAI 2022"]
    RNN --> ADARNN["benchmarks/ADARNN\nKDD 2021"]

    ATTN --> TF["benchmarks/Transformer\nNeurIPS 2017"]
    ATTN --> TCTS["benchmarks/TCTS\nICML 2021"]
    ATTN --> TRA["benchmarks/TRA\nKDD 2021"]
    ATTN --> TCN["benchmarks/TCN"]
    ATTN --> HIST["benchmarks/HIST"]
    ATTN --> LOCAL["benchmarks/Localformer"]

    RL --> RL_FILE["rl_strategy_bt.py"]
    RL --> QLEARN["q-learning.py"]
    RL --> SSA_FILE["ssa_strategy_bt.py\nSparrow Search Opt."]
    RL --> GAT["benchmarks/GATs"]
    RL --> TFT["benchmarks/TFT\nIJoF 2019"]

    LLM --> GPT["ChatGPT integration\n(ChatGPT panel in GUI)"]
    LLM --> FINGPT["FinGPT"]
```

Sources: [README.md:378-491](), [qbot/strategy/lgb_strategy.py](), [qbot/strategy/lstm_strategy_bt.py](), [qbot/strategy/rl_strategy_bt.py]()

### AI Strategy Benchmark Status

| Model | Framework | Status |
|---|---|---|
| MLP | PyTorch | ✓ implemented + benchmark |
| LSTM | PyTorch | ✓ implemented + benchmark |
| LightGBM | PyTorch | ✓ implemented + benchmark |
| GRU | PyTorch | ✓ implemented |
| SFM | PyTorch | ✓ implemented + benchmark |
| TFT | TensorFlow | ✓ implemented + benchmark |
| TabNet | PyTorch | ✓ implemented |
| DoubleEnsemble | LightGBM | ✓ implemented + benchmark |
| Transformer | PyTorch | ✓ implemented |
| Localformer | PyTorch | ✓ implemented |
| TRA | PyTorch | ✓ implemented |
| TCN | PyTorch | ✓ implemented |
| ADARNN | PyTorch | ✓ implemented |
| IGMTF | PyTorch | ✓ implemented |
| HIST | PyTorch | ✓ implemented |
| XGBoost | XGBoost | planned |
| GBDT (CatBoost) | CatBoost | planned |

The full model zoo is documented at `docs/03-智能策略/model_zoo.md` and covers 300+ models from 40+ papers. The reference workflow for running AI strategies is `backend/pytrader/strategies/workflow_by_code.py`.

Sources: [README.md:463-491]()

---

## Fund Investment Strategies

Fund strategies are implemented in the `pyfunds/` React web application, accessible as a tab in the GUI (`基金投资策略分析`). This tab loads `https://ufund-me.github.io/funds-web/#/` via an embedded `WebPanel`.

The documented fund strategies include:

| Strategy | Description |
|---|---|
| 4433 Rule (`4433法则`) | Fund selection screening rule based on performance ranking percentiles |
| Fixed Investment | Regular scheduled fund purchases |
| Stop-Profit Rule | Exit rule when cumulative return exceeds a threshold |
| Repurchase Strategy | Reinvestment after profit-taking |
| Hedge: Index + Bond | Offset equity risk with bond fund allocation |
| Multi-factor Allocation | Factor-weighted fund portfolio |
| Multi-timing Strategy | Combine multiple timing signals for fund entry |

For full details on the pyfunds subsystem and the `InvestmentStrategy` domain model, see [Fund Investment Strategies](#4.3).

Sources: [qbot/gui/mainframe.py:135-138](), [docs/_sidebar.md:13](), [README.md:353-370]()

---

## Strategy Selection in the GUI

The `strategy_choices` tuple from [qbot/common/macros.py:1-29]() is consumed by `PanelBacktest` to populate the strategy dropdown. The selected strategy name maps to a corresponding file in `qbot/strategy/`. Currently, not all strategies listed in `strategy_choices` have full backtest implementations (entries marked `预留` are reserved/placeholder).

**Diagram: GUI to Strategy File Resolution**

```mermaid
flowchart LR
    UI["PanelBacktest\npanel_backtest.py"]
    MACRO["strategy_choices\nmacros.py"]
    CHOICE["User-selected strategy\nstring key"]
    STRAT_FILE["qbot/strategy/*.py\nbacktrader Strategy subclass"]
    CEREBRO["cerebro.run()"]
    RESULT["HTML Report\nquantstats / backtrader_plotting"]

    UI -->|"reads"| MACRO
    MACRO -->|"populates dropdown"| UI
    UI -->|"on Run click"| CHOICE
    CHOICE -->|"dynamic import / file mapping"| STRAT_FILE
    STRAT_FILE --> CEREBRO
    CEREBRO --> RESULT
    RESULT -->|"rendered in"| WEBPANEL["WebPanel\nwidget_web.py"]
```

Sources: [qbot/common/macros.py:1-29](), [qbot/gui/mainframe.py:141]()

---

## Sub-pages

This section is the parent of the following detailed pages:

| Page | Topic |
|---|---|
| [Classic Strategies](#4.1) | Bollinger Band, EMA, KDJ, RSRS, ARBR, Aroon, StochRSI, Monte Carlo, Dual MA, Multi-factor |
| [AI Strategies](#4.2) | LSTM, GBDT, SVM, Random Forest, RL, Transformer, LLM, multi-factor signal fusion |
| [Fund Investment Strategies](#4.3) | pyfunds React app, 4433 rule, fixed investment, stop-profit, `InvestmentStrategy` domain model |
| [Strategy Development Guide](#4.4) | `StrategyTemplate`, `init()`, `on_bar()`, `Context` API, `load_strategy()` integration |

---

