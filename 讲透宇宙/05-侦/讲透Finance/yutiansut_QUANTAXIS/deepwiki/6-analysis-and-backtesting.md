<!-- source: DeepWiki mcp.deepwiki.com · repo yutiansut/QUANTAXIS · page 6 Analysis and Backtesting · fetched 2026-11-12 -->

# Analysis and Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAAnalysis/QAAnalysis_signal.py](QUANTAXIS/QAAnalysis/QAAnalysis_signal.py)
- [QUANTAXIS/QAAnalysis/__init__.py](QUANTAXIS/QAAnalysis/__init__.py)
- [QUANTAXIS/QAData/QAFeatureStruct.py](QUANTAXIS/QAData/QAFeatureStruct.py)
- [QUANTAXIS/QAFactor/feature.py](QUANTAXIS/QAFactor/feature.py)
- [QUANTAXIS/QAFactor/featureAnalysis.py](QUANTAXIS/QAFactor/featureAnalysis.py)
- [QUANTAXIS/QAFactor/featureView.py](QUANTAXIS/QAFactor/featureView.py)
- [QUANTAXIS/QAFactor/featurepool.py](QUANTAXIS/QAFactor/featurepool.py)
- [QUANTAXIS/QAFactor/readme.md](QUANTAXIS/QAFactor/readme.md)
- [QUANTAXIS/QAIndicator/__init__.py](QUANTAXIS/QAIndicator/__init__.py)
- [QUANTAXIS/QAIndicator/base.py](QUANTAXIS/QAIndicator/base.py)
- [QUANTAXIS/QAIndicator/indicators.py](QUANTAXIS/QAIndicator/indicators.py)
- [QUANTAXIS/QAIndicator/talib_indicators.py](QUANTAXIS/QAIndicator/talib_indicators.py)
- [QUANTAXIS/QAIndicator/talib_numpy.py](QUANTAXIS/QAIndicator/talib_numpy.py)
- [QUANTAXIS/QAIndicator/talib_series.py](QUANTAXIS/QAIndicator/talib_series.py)
- [examples/factoranalysis.py](examples/factoranalysis.py)

</details>



The Analysis and Backtesting subsystem provides the foundational tools for performing technical analysis, factor research, and strategic backtesting in QUANTAXIS. It bridges the gap between raw market data and actionable trading signals through a rich library of indicators and a multi-tiered backtesting pipeline.

For information about data retrieval, see [Data System](#5). For details about position and account management, see [Account and Portfolio Management](#3).

## Technical Indicators

QUANTAXIS provides an extensive suite of technical indicators. These are categorized into trend, momentum, volume, and volatility indicators. The system supports multiple implementation backends, including native Pandas/NumPy, TA-Lib integrations, and Numba-accelerated signal processing.

### Indicator Architecture

The indicator system is built on a hierarchy of complexity, from simple Series operations to complex DataFrame transformations that can be injected directly into DataStructs.

```mermaid
flowchart TD
    subgraph "QAIndicator Implementation Space"
        Base["base.py \n (Series-based primitives)"]
        Ind["indicators.py \n (DataFrame-based indicators)"]
        TAL["talib_indicators.py \n (TA-Lib wrappers)"]
        TAN["talib_numpy.py \n (NumPy-optimized TA-Lib)"]
        TAS["talib_series.py \n (Series-compatible TA-Lib)"]
    end

    subgraph "Core Entities"
        QA_DS["QA_DataStruct"]
        MA["MA / EMA / SMA"]
        MACD["QA_indicator_MACD"]
        KDJ["QA_indicator_KDJ"]
    end

    QA_DS -- "add_func()" --> Ind
    Ind -- "uses" --> Base
    Ind -- "wraps" --> TAL
    TAN -- "accelerates" --> Ind
    Base --> MA
    Ind --> MACD
    Ind --> KDJ
```

Sources: [QUANTAXIS/QAIndicator/base.py:32-282](), [QUANTAXIS/QAIndicator/indicators.py:1-195](), [QUANTAXIS/QAIndicator/__init__.py:31-42]()

### Key Components
- **QAIndicator.base**: Provides low-level primitives like `MA`, `EMA`, `CROSS`, and `LLV/HHV` using Pandas Series [QUANTAXIS/QAIndicator/base.py:40-150]().
- **QAIndicator.indicators**: Contains standard technical indicators (MACD, KDJ, RSI, BOLL) designed to work with `QA_DataStruct.add_func()` [QUANTAXIS/QAIndicator/indicators.py:92-223]().
- **QAAnalysis.QAAnalysis_signal**: Implements advanced signal processing, including Butterworth filters and peak detection for trend analysis [QUANTAXIS/QAAnalysis/QAAnalysis_signal.py:89-150]().

For details, see [Technical Indicators](#6.1).

## Factor Research Pipeline

The factor research system (QAFactor) provides a structured workflow for alpha research, including factor calculation, persistence, and performance evaluation.

### Factor Workflow and Data Entities

This diagram illustrates how factor classes interact with the ClickHouse-backed storage and analysis tools.

```mermaid
graph LR
    subgraph "Natural Language Space"
        FR["Factor Registration"]
        FC["Factor Calculation"]
        FA["Factor Analysis"]
    end

    subgraph "Code Entity Space"
        BaseClass["QASingleFactor_DailyBase"]
        CalcMethod["calc()"]
        CKClient["QACKClient"]
        Analysis["QAFeatureAnalysis"]
        View["QAFeatureView"]
    end

    FR --> BaseClass
    FC --> CalcMethod
    CalcMethod --> CKClient
    CKClient -- "Saves to" --> FactorDB[("ClickHouse: factor")]
    FactorDB --> View
    View --> Analysis
    FA --> Analysis
```

Sources: [QUANTAXIS/QAFactor/feature.py:9-114](), [QUANTAXIS/QAFactor/featureAnalysis.py:29-115](), [QUANTAXIS/QAFactor/featureView.py:9-48]()

### Components
- **QASingleFactor_DailyBase**: The base class for defining new factors. It handles registration and persistence into the ClickHouse `factor` database [QUANTAXIS/QAFactor/feature.py:9-32]().
- **QAFeatureAnalysis**: Provides statistical tools for factor evaluation, including IC (Information Coefficient), IR (Information Ratio), and integration with `alphalens` for tear sheets [QUANTAXIS/QAFactor/featureAnalysis.py:127-136]().
- **QAFeatureView**: A management utility to query available factors and retrieve values across specific date ranges [QUANTAXIS/QAFactor/featureView.py:22-48]().

## Backtest Analysis

Backtest analysis in QUANTAXIS involves evaluating the results of a strategy execution. This includes generating performance metrics and visualizing equity curves.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| **QAFeatureBacktest** | Orchestrates factor-based backtesting | [QUANTAXIS/QAFactor/featureAnalysis.py:29-58]() |
| **QARSBacktest** | Rust-accelerated engine for high-frequency backtesting | [QUANTAXIS/QAFactor/readme.md:1-10]() |
| **save_backtest** | Persists account and PnL data to MongoDB | [QUANTAXIS/QASU/save_backtest.py:29-84]() |

### Performance Metrics
The system calculates standard financial metrics to evaluate strategy robustness:
- **Returns**: Total, Annualized, and benchmark-relative returns [QUANTAXIS/QAFactor/featureAnalysis.py:65-79]().
- **Risk**: Sharpe Ratio, Maximum Drawdown, and Volatility.
- **Factor Specifics**: IC/IR and turnover rates [QUANTAXIS/QAFactor/featureAnalysis.py:127-136]().

For details, see [Backtest Analysis](#6.2).

## Performance Acceleration
To handle large-scale data, QUANTAXIS utilizes several acceleration techniques:
1. **Numba (JIT)**: Used in signal processing for functions like `Timeline_Integral` to achieve near-C speeds in Python [QUANTAXIS/QAAnalysis/QAAnalysis_signal.py:180-204]().
2. **NumPy/TA-Lib**: The `talib_numpy` module bypasses Pandas overhead by working directly with NumPy arrays [QUANTAXIS/QAIndicator/talib_numpy.py:37-45]().
3. **Rust Core**: High-performance backtesting and factor calculations are offloaded to the `QARSBacktest` engine.

Sources: [QUANTAXIS/QAAnalysis/QAAnalysis_signal.py:180-204](), [QUANTAXIS/QAIndicator/talib_numpy.py:1-45]()

---

