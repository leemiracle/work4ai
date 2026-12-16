<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/czsc · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [czsc/__init__.py](czsc/__init__.py)
- [czsc/traders/rwc.py](czsc/traders/rwc.py)
- [czsc/traders/weight_backtest.py](czsc/traders/weight_backtest.py)
- [czsc/utils/__init__.py](czsc/utils/__init__.py)
- [czsc/utils/cross.py](czsc/utils/cross.py)
- [czsc/utils/weights_convert.py](czsc/utils/weights_convert.py)
- [examples/use_backtest_report.py](examples/use_backtest_report.py)
- [pyproject.toml](pyproject.toml)
- [test/test_utils.py](test/test_utils.py)
- [uv.lock](uv.lock)

</details>



This page introduces the `czsc` repository — what it is, what problems it solves, and how its subsystems fit together. It is intended as a navigation starting point. For installation steps, see [Installation and Setup](#1.1). For the architecture layout in detail, see [System Architecture Overview](#1.2).

---

## What is czsc?

`czsc` is a comprehensive quantitative trading toolkit for Chinese financial markets, built on **缠中说禅 (Chan Zhong Shuo Chan)** theory — a technical analysis framework that identifies fractal patterns (分型, FX), pens (笔, BI), and central pivots (中枢, ZS) in price data. The name derives from "缠中说禅策略" (Chan theory strategy).

The library implements a complete pipeline from market data ingestion through strategy research to production deployment:

**Core Analysis & Signal Generation:**
- Automated Chan theory pattern recognition (fractals, pens, centers) in multi-frequency K-line data
- 300+ pre-built signal functions organized by category (`bar_*`, `cxt_*`, `tas_*`, `pos_*`)
- Technical indicator library with TA-Lib integration and native Python implementations
- Multi-timeframe analysis via `BarGenerator` and `CzscTrader`

**Strategy Development & Backtesting:**
- Signal → Event → Position framework for rule-based trading logic
- Weight-based backtesting with Rust-accelerated performance calculation
- Ensemble methods for combining multiple positions (`get_ensemble_weight`)
- Risk management tools including directional stop-loss (`stoploss_by_direction`)
- Comprehensive performance analytics and HTML/PDF report generation

**Production Deployment:**
- Redis-based real-time weight publishing with PUBSUB and heartbeat monitoring (`RedisWeightsClient`)
- ClickHouse-based historical weight storage with materialized views (`ClickHouseWeightsClient`)
- T+1 trading rule enforcement for Chinese market regulations
- Strategy metadata management and lifecycle tracking

**Research & Visualization:**
- Cross-sectional factor analysis and portfolio construction tools
- Interactive charting with pyecharts, Plotly, and lightweight_charts
- Streamlit component library (`czsc.svc`) for rapid dashboard development
- Market pattern marking utilities for post-hoc analysis

The library ships with `rs-czsc`, a Rust extension that provides 10-100x speedup for computationally intensive operations including `WeightBacktest`, `daily_performance`, and `top_drawdowns`.

> **Version**: `0.10.11` as of `20260224`. Starting from `0.10.X`, selected Python functions are progressively replaced by Rust implementations for performance. The codebase maintains dual implementations to ensure compatibility. See [czsc/__init__.py:7-11]().

Sources: [README.md:1-107](), [czsc/__init__.py:1-194](), [pyproject.toml:19-79]()

---

## Repository Layout

```
czsc/
├── __init__.py          # Package entry point, lazy-loading registry
├── core.py              # CZSC, RawBar, NewBar, FX, BI, ZS, Signal, Event, Position, ...
├── envs.py              # Environment variable accessors
├── eda.py               # Cross-sectional EDA, factor analysis utilities
├── strategies.py        # CzscStrategyBase, CzscJsonStrategy
├── sensors/             # CTAResearch, holds_concepts_effect
├── signals/             # Signal function modules (cxt_, bar_, tas_, pos_, jcc_, ...)
├── traders/
│   ├── __init__.py
│   ├── base.py          # CzscTrader, CzscSignals
│   ├── sig.py           # SignalsParser, get_signals_config, get_signals_freqs
│   ├── weight_backtest.py  # get_ensemble_weight, stoploss_by_direction
│   ├── rwc.py           # RedisWeightsClient
│   └── cwc.py           # ClickHouseWeightsClient
├── utils/
│   ├── __init__.py
│   ├── ta.py            # Technical indicators (SMA, EMA, MACD, ...)
│   ├── analysis.py      # daily_performance, top_drawdowns, cross_sectional_ic, ...
│   ├── features.py      # Factor normalization, layering, similarity
│   ├── backtest_report.py  # generate_backtest_report
│   ├── echarts_plot.py  # kline_pro, trading_view_kline
│   └── plotting/        # Plotly-based visualization components
├── py/
│   ├── bar_generator.py # BarGenerator, resample_bars
│   └── calendar.py      # Trading calendar utilities
├── mock/                # generate_symbol_klines, generate_klines
├── svc/                 # Streamlit visualization components
├── fsa/                 # Feishu API integrations
└── connectors/          # research connector (local data cache)
```

Sources: [czsc/__init__.py:1-202](), [czsc/__init__.pyi:1-280](), [pyproject.toml:1-147]()

---

## System Architecture

The czsc system is organized into five major subsystems that form a complete quantitative trading pipeline. The following diagram illustrates the overall architecture and data flow:

**Figure: czsc Five-Layer Architecture**

```mermaid
graph TB
    subgraph "1. Core Analysis Engine"
        CZSC["CZSC"]
        BarGenerator["BarGenerator"]
        Signals["Signal Functions<br/>bar_*, cxt_*, tas_*, pos_*"]
    end
    
    subgraph "2. Strategy Execution Layer"
        CzscTrader["CzscTrader"]
        Events["Event"]
        Position["Position"]
    end
    
    subgraph "3. Weight Management & Deployment"
        Redis["RedisWeightsClient<br/>Real-time PUBSUB"]
        ClickHouse["ClickHouseWeightsClient<br/>Historical Storage"]
        Ensemble["get_ensemble_weight<br/>stoploss_by_direction"]
    end
    
    subgraph "4. Backtesting & Performance"
        WeightBT["WeightBacktest<br/>rs_czsc Rust engine"]
        PairsPerf["PairsPerformance"]
        Reports["Report Generation<br/>HTML + PDF"]
    end
    
    subgraph "5. Utilities & Extensions"
        Utils["czsc.utils<br/>Data I/O, Caching"]
        TA["Technical Analysis<br/>ta-lib, pandas_ta"]
        Plot["Visualization<br/>pyecharts, plotly"]
        Streamlit["Streamlit Services<br/>czsc.svc"]
    end
    
    subgraph "Data Sources"
        Market["Market Data<br/>K-line OHLCV"]
    end
    
    Market --> BarGenerator
    BarGenerator --> CZSC
    CZSC --> Signals
    Signals --> Events
    Events --> Position
    Position --> CzscTrader
    
    CzscTrader --> Ensemble
    Ensemble --> Redis
    Ensemble --> WeightBT
    
    WeightBT --> PairsPerf
    PairsPerf --> Reports
    
    CzscTrader --> ClickHouse
    
    Utils -.->|"supports"| CZSC
    Utils -.->|"supports"| CzscTrader
    TA -.->|"used by"| Signals
    
    WeightBT --> Plot
    WeightBT --> Streamlit
    Reports --> Plot
```

**Architecture Highlights:**

1. **Core Analysis Engine** ([czsc/core.py](), [czsc/py/bar_generator.py]()): Foundation built on Chan theory, processing K-line data through fractal/pen/center identification. `BarGenerator` resamples base frequency data to multiple timeframes (e.g., 1min → 5min → 30min → daily).

2. **Strategy Execution Layer** ([czsc/traders/base.py]()): Manages trading logic through event-driven position management. `CzscTrader` orchestrates multi-level analysis and coordinates signal generation across frequencies.

3. **Weight Management** ([czsc/traders/rwc.py](), [czsc/traders/cwc.py]()): Dual persistence architecture — Redis for real-time PUBSUB with heartbeat monitoring, ClickHouse for historical analytical queries. Ensemble methods combine multiple positions before deployment.

4. **Backtesting** ([rs_czsc](), [czsc/traders/weight_backtest.py]()): Rust-optimized performance engine calculates comprehensive metrics. `PairsPerformance` analyzes individual trades. Report generators produce HTML and PDF outputs.

5. **Utilities** ([czsc/utils/]()): Cross-cutting concerns including disk caching, technical indicators, visualization tools, and Streamlit UI components.

The architecture follows a clear data flow: raw market data → analysis → signal generation → strategy execution → weight deployment → performance evaluation.

Sources: [czsc/__init__.py:13-78](), [czsc/traders/base.py:1-50](), [czsc/traders/rwc.py:1-100](), [czsc/utils/__init__.py:1-322]()

---

## Core Subsystems at a Glance

The following table maps the five architectural layers to their implementation details:

| Layer | Primary Modules | Key Classes / Functions | Purpose | Wiki Page |
|---|---|---|---|---|
| **1. Core Analysis Engine** | `czsc/core.py`<br/>`czsc/py/bar_generator.py`<br/>`czsc/signals/` | `CZSC`, `RawBar`, `NewBar`, `FX`, `BI`, `ZS`<br/>`BarGenerator`, `resample_bars`<br/>`cxt_*`, `bar_*`, `tas_*`, `pos_*` | Chan theory pattern recognition, multi-frequency K-line processing, signal generation | [2](#2), [3](#3), [5.1](#5.1) |
| **2. Strategy Execution** | `czsc/core.py`<br/>`czsc/traders/base.py`<br/>`czsc/traders/sig.py` | `Signal`, `Event`, `Position`, `Operate`<br/>`CzscTrader`, `CzscSignals`<br/>`SignalsParser`, `OpensOptimize`, `ExitsOptimize` | Event-driven position management, multi-level decision making, parameter optimization | [4](#4), [5](#5) |
| **3. Weight Management** | `czsc/traders/rwc.py`<br/>`czsc/traders/cwc.py`<br/>`czsc/traders/weight_backtest.py` | `RedisWeightsClient` (RWC)<br/>`ClickHouseWeightsClient` (CWC)<br/>`get_ensemble_weight`, `stoploss_by_direction` | Real-time weight publishing, historical storage, ensemble methods, risk management | [7](#7) |
| **4. Backtesting & Performance** | `rs_czsc`<br/>`czsc/traders/base.py`<br/>`czsc/utils/backtest_report.py` | `WeightBacktest`<br/>`PairsPerformance`<br/>`generate_backtest_report` | Performance calculation, trade analysis, report generation | [6](#6), [10](#10) |
| **5. Utilities & Extensions** | `czsc/utils/ta.py`<br/>`czsc/utils/data.py`<br/>`czsc/utils/echarts_plot.py`<br/>`czsc/svc/`<br/>`czsc/eda.py` | `SMA`, `EMA`, `MACD`, `KDJ`, `ATR`<br/>`DiskCache`, `disk_cache`<br/>`kline_pro`, `trading_view_kline`<br/>Streamlit components<br/>`cross_sectional_strategy`, `cal_symbols_factor` | Technical analysis, data caching, visualization, factor analysis | [8](#8), [9](#9), [10](#10), [11](#11) |

Sources: [czsc/__init__.py:1-194](), [czsc/traders/base.py:1-50](), [czsc/traders/rwc.py:1-100](), [czsc/utils/__init__.py:1-322]()

---

## Public API and Lazy Loading

The top-level `czsc` package exposes all primary symbols directly for convenience. Heavy optional submodules use lazy loading to minimize import time — they are loaded only on first access via `__getattr__`.

**Lazy-Loaded Modules:**

```python
_LAZY_MODULES = {
    "svc": "czsc.svc",           # Streamlit visualization components
    "fsa": "czsc.fsa",           # Feishu API integrations
    "sensors": "czsc.sensors",   # CTAResearch, holds_concepts_effect
    "aphorism": "czsc.aphorism", # Chan theory aphorisms
    "mock": "czsc.mock",         # Mock data generation
    "rwc": "czsc.traders.rwc",   # RedisWeightsClient
    "cwc": "czsc.traders.cwc",   # ClickHouseWeightsClient
}
```

**Key Imported Symbols:**

| Category | Symbols |
|---|---|
| **Core Objects** | `CZSC`, `Freq`, `Operate`, `Direction`, `Signal`, `Event`, `RawBar`, `NewBar`, `Position`, `ZS`, `format_standard_kline` |
| **Traders** | `CzscTrader`, `CzscSignals`, `generate_czsc_signals`, `SignalsParser`, `PairsPerformance`, `OpensOptimize`, `ExitsOptimize` |
| **Weight Management** | `get_ensemble_weight`, `stoploss_by_direction` |
| **Backtesting** (Rust) | `WeightBacktest`, `daily_performance`, `top_drawdowns` |
| **Utilities** | `ta`, `DiskCache`, `disk_cache`, `resample_bars`, `dill_dump`, `dill_load`, `read_json`, `save_json` |
| **Analysis** | `cross_sectional_ic`, `rolling_daily_performance`, `holds_performance` |

**Figure: Import Structure and Lazy Loading Mechanism**

```mermaid
graph TB
    User["import czsc"] --> Init["czsc/__init__.py"]
    
    Init --> Eager["Eager Imports<br/>Core, Traders, Utils"]
    Init --> LazyReg["Lazy Module Registry<br/>_LAZY_MODULES<br/>_LAZY_ATTRS"]
    
    Eager --> CoreMod["czsc.core<br/>CZSC, Signal, Event, Position"]
    Eager --> TradersMod["czsc.traders<br/>CzscTrader, SignalsParser"]
    Eager --> UtilsMod["czsc.utils<br/>ta, DiskCache, analysis"]
    
    UserAccess["czsc.svc"] --> GetAttr["__getattr__"]
    GetAttr --> LazyReg
    LazyReg --> LoadOnDemand["importlib.import_module<br/>czsc.svc"]
    LoadOnDemand --> Cache["Cache in globals()"]
```

The lazy loading mechanism allows fast imports for common use cases while still providing access to specialized tools when needed.

Sources: [czsc/__init__.py:86-177](), [czsc/utils/__init__.py:264-322]()

---

## Rust/Python Dual Implementation Strategy

Starting from version `0.10.X`, czsc adopts a progressive Rust migration strategy to accelerate computationally intensive operations while maintaining full backward compatibility. The system attempts to import performance-critical functions from `rs-czsc` and gracefully falls back to pure Python implementations:

**Figure: Dual Implementation Import Logic**

```mermaid
graph LR
    Import["czsc.__init__.py"] --> TryRust["try:<br/>from rs_czsc import<br/>WeightBacktest,<br/>daily_performance,<br/>top_drawdowns"]
    TryRust -->|"Success"| UseRust["Use Rust<br/>implementation<br/>10-100x faster"]
    TryRust -->|"ImportError"| UsePython["Use Python<br/>implementation<br/>Full compatibility"]
```

**Rust-Accelerated Components:**

| Component | Speedup | Python Fallback | Module |
|---|---|---|---|
| `WeightBacktest` | 10-100x | Available | `czsc.core` or `rs_czsc` |
| `daily_performance` | 20-50x | Available | `czsc.utils.analysis` |
| `top_drawdowns` | 10-30x | Available | `czsc.utils.analysis` |

The `CZSC_USE_PYTHON` environment variable forces use of Python implementations even when `rs-czsc` is available, useful for debugging or comparing results. Additional environment variables control core analysis parameters:

- `czsc_min_bi_len`: Minimum pen length (default: 7)
- `czsc_max_bi_num`: Maximum number of pens to track (default: 50)

See [Rust Acceleration with rs-czsc](#2.4) and [Environment Configuration](#13) for implementation details.

Sources: [czsc/__init__.py:7-11](), [czsc/envs.py:1-50](), [README.md:18-19]()

---

## Chan Theory Foundation

The library's analytical core implements 缠中说禅 (Chan Zhong Shuo Chan) theory, a rigorous classification-based approach to market analysis. The fundamental principle is:

> *"True prediction is prediction without prediction. The foundation of all prediction is classification — complete classification of all possible situations. Define clear boundary conditions for each classification segment, then let the market itself choose."*

This philosophy drives the design of the analysis pipeline: instead of predicting market direction, the system identifies all possible pattern states and defines actions for each state. The market's actual behavior then triggers the corresponding pre-defined action.

**Core Theoretical Constructs:**

| Concept | Chinese | Code Representation | Purpose |
|---|---|---|---|
| Raw K-line bar | K线 | `RawBar` | Original OHLCV candle data |
| Merged bar | 包含处理后K线 | `NewBar` | K-lines after inclusion removal |
| Fractal | 分型 (FX) | `FX` | Local extrema: top or bottom fractal |
| Pen / Stroke | 笔 (BI) | `BI` | Directional price movement between fractals |
| Central Pivot | 中枢 (ZS) | `ZS` | Overlapping zone of at least 3 pens |
| Buy Point | 买点 (一买/二买/三买) | Signals | Entry points based on pivot structure |
| Sell Point | 卖点 (一卖/二卖/三卖) | Signals | Exit points based on pivot structure |

**Pattern Recognition Pipeline:**

```mermaid
graph LR
    RawBars["RawBar list<br/>Original K-lines"] --> RemoveInclusion["Remove Inclusion<br/>bars_raw → bars_ubi"]
    RemoveInclusion --> NewBars["NewBar list<br/>Merged K-lines"]
    NewBars --> DetectFX["Detect Fractals<br/>顶分型/底分型"]
    DetectFX --> FXList["FX list<br/>Local extrema"]
    FXList --> FormBI["Form Pens<br/>笔 construction"]
    FormBI --> BIList["BI list<br/>Directional moves"]
    BIList --> IdentifyZS["Identify Centers<br/>中枢 analysis"]
    IdentifyZS --> ZSList["ZS list<br/>Central pivots"]
```

The CZSC class ([czsc/core.py]()) maintains these structures and updates them incrementally as new bars arrive. All subsequent signal functions consume these Chan structures to generate trading signals.

For philosophical foundations and original texts, see [Chan Theory Foundations](#1.3), [Chan Theory Aphorisms](#14.1), and [Glossary of Terms](#14.2).

Sources: [README.md:34-44](), [czsc/core.py:1-100](), [czsc/__init__.py:16]()

---

## Package Metadata and Welcome Function

The `czsc.welcome()` function provides a quick status check when starting an interactive session. It displays:

1. Current version and build date
2. A randomly selected Chan theory aphorism from the collection of 102 sayings
3. Environment variable settings (`czsc_min_bi_len`, `czsc_max_bi_num`)
4. Cache directory size warning (if exceeds 1 GB)

```python
>>> import czsc
>>> czsc.welcome()
欢迎使用CZSC！当前版本标识为 0.10.11@20260224

【缠论原文】第42条：...
CZSC环境变量：czsc_min_bi_len = 7; czsc_max_bi_num = 50;
```

**Version Information:**

The package version is defined in [czsc/__init__.py:81-84]():

```python
__version__ = "0.10.11"
__author__ = "zengbin93"
__email__ = "zeng_bin8888@163.com"
__date__ = "20260224"
```

Users can call `czsc.empty_cache_path()` to clear the disk cache if the warning appears. The cache directory location is available via `czsc.home_path`.

Sources: [czsc/__init__.py:81-190](), [czsc/utils/data.py:1-100]()

---

## Navigating the Documentation

| Topic | See |
|---|---|
| Installing czsc and rs-czsc | [Installation and Setup](#1.1) |
| Module layout and lazy loading | [System Architecture Overview](#1.2) |
| CZSC class and analysis lifecycle | [CZSC Object and Analysis Lifecycle](#2.2) |
| Writing signal functions | [Signal Function Categories](#3.1) |
| Defining strategies with Signal/Event/Position | [Signal and Event Objects](#4.1) |
| Running backtests | [WeightBacktest Framework](#6.1) |
| Publishing weights to Redis | [RedisWeightsClient (RWC)](#7.1) |
| Environment variables | [Environment Configuration](#13) |
| Chan theory aphorisms | [Chan Theory Aphorisms](#14.1) |

---

