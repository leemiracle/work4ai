<!-- source: DeepWiki mcp.deepwiki.com · repo bbfamily/abu · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [abupy/MarketBu/ABuDataFeed.py](abupy/MarketBu/ABuDataFeed.py)
- [abupy/MarketBu/ABuMarket.py](abupy/MarketBu/ABuMarket.py)
- [abupy/MarketBu/__init__.py](abupy/MarketBu/__init__.py)
- [abupy/TradeBu/ABuBenchmark.py](abupy/TradeBu/ABuBenchmark.py)
- [abupy/__init__.py](abupy/__init__.py)
- [img/d2.png](img/d2.png)
- [img/d3.png](img/d3.png)
- [img/head.png](img/head.png)
- [readme-en.md](readme-en.md)
- [readme.md](readme.md)

</details>



Abu Quantitative Trading System is an open-source framework for developing, backtesting, and optimizing trading strategies. It supports multiple financial markets and implements a factor-based approach for strategy development, combined with machine learning techniques for optimization.

## Purpose and Scope

Abu provides:
- A comprehensive framework for quantitative trading strategy development
- A backtesting engine to evaluate strategies using historical market data
- Support for multiple markets (US, China, Hong Kong, futures, cryptocurrencies)
- Machine learning integration for strategy optimization
- An interactive non-programming interface for strategy configuration
- Performance analysis and visualization tools

For installation and setup information, see [Installation and Setup](#1.1).
For an explanation of key concepts and terminology, see [Key Concepts and Terminology](#1.2).

## Supported Markets

| Market Type | Module | Examples |
|-------------|--------|----------|
| US Stocks | `AbuSymbolUS` | AAPL, GOOG, TSLA |
| China A Stocks | `AbuSymbolCN` | sh600036, sz000002 |
| Hong Kong Stocks | `AbuSymbolHK` | hk00700, hk03888 |
| Futures (China) | `AbuFuturesCn` | CU (copper), AL (aluminum) |
| Futures (Global) | `AbuFuturesGB` | GC (gold), SI (silver) |
| Cryptocurrencies | `TCBaseMarket` | BTC (bitcoin), LTC (litecoin) |

Sources: `readme.md`, `readme-en.md`, `abupy/MarketBu/__init__.py`

## System Architecture

### High-level Architecture

The Abu system is organized into several packages, each handling a specific aspect of the quantitative trading system:

```mermaid
graph TD
    A["Abu Quantitative Trading System (abupy)"] --> B["Core (CoreBu)"]
    A --> C["Market Data (MarketBu)"]
    A --> D["Trading Strategy (FactorBuyBu/FactorSellBu)"]
    A --> E["Trade Execution (TradeBu)"]
    A --> F["Performance Metrics (MetricsBu)"]
    A --> G["User Interface (WidgetBu)"]
    A --> H["ML Integration (MLBu)"]
    
    B --> B1["Environment (ABuEnv)"]
    B --> B2["Parallel Processing (ABuParallel)"]
    B --> B3["Progress Tracking (ABuProgress)"]
    
    C --> C1["Symbol Representation (ABuSymbol)"]
    C --> C2["Data Acquisition (ABuSymbolPd)"]
    C --> C3["Data Cache (ABuDataCache)"]
    C --> C4["Data Feed (ABuDataFeed)"]
    
    D --> D1["Buy Factors (ABuFactorBuyBase)"]
    D --> D2["Sell Factors (ABuFactorSellBase)"]
    D --> D3["Stock Selection (PickStockBu)"]
    D --> D4["Decision System (UmpBu)"]
    
    E --> E1["Order Management (ABuOrder)"]
    E --> E2["Position Sizing (ABuPositionBase)"]
    E --> E3["Trade Execution (ABuTradeExecute)"]
    E --> E4["Slippage Modeling (SlippageBu)"]
    
    F --> F1["Metrics Calculation (ABuMetricsBase)"]
    F --> F2["Visualization (ABuTradeDrawer)"]
    F --> F3["Technical Analysis (TLineBu)"]
    
    G --> G1["Backtesting UI (WidgetRunLoopBack)"]
    G --> G2["Strategy Configuration (ABuWGBuyFactor)"]
    
    H --> H1["Feature Engineering (AbuMLPd)"]
    H --> H2["Grid Search (ABuGridSearch)"]
    H --> H3["Similarity Analysis (SimilarBu)"]
```

Sources: `abupy/__init__.py`, `readme.md`

### Data Flow

The data flow in Abu follows a logical progression from market data acquisition to strategy execution and performance analysis:

```mermaid
flowchart LR
    A["Data Sources"] --> B["ABuDataFeed"]
    B --> C["ABuSymbolPd"]
    C --> D["ABuDataCache"]
    D --> E["kl_pd DataFrame"]
    
    E --> F["Strategy Components"]
    F --> F1["Buy Factors (ABuFactorBuyBase)"]
    F --> F2["Sell Factors (ABuFactorSellBase)"]
    F --> F3["Umpire System (ABuUmpMainBase)"]
    
    F1 & F2 & F3 --> G["ABuOrder"]
    G --> H["ABuTradeExecute"]
    
    H --> I["Execution Results"]
    I --> I1["orders_pd"]
    I --> I2["action_pd"]
    I --> I3["capital"]
    
    I1 & I2 & I3 --> J["ABuMetricsBase"]
    J --> K["Performance Metrics"]
    
    K --> L["Visualization (ABuTradeDrawer)"]
    I --> M["Interactive UI (WidgetRunLoopBack)"]
```

Sources: `abupy/MarketBu/ABuDataFeed.py`, `abupy/MarketBu/ABuMarket.py`

## Core Components

### Environment Configuration (ABuEnv)

The `ABuEnv` module defines the environment settings for the trading system, including:
- Market target (`g_market_target`): Specifies which market to trade in (US, China, Hong Kong, etc.)
- Data source (`g_data_source`): Defines the data provider (BD, TX, etc.)
- Cache type (`g_data_cache_type`): Specifies how data is cached (CSV, HDF5, etc.)

Sources: `abupy/CoreBu/ABuEnv.py`

### Market Data System

The Market Data System is responsible for acquiring and managing financial market data:

```mermaid
classDiagram
    class ABuSymbol {
        +market: EMarketTargetType
        +sub_market: EMarketSubType
        +value: str
        +code: str
    }
    
    class IndexSymbol {
        +SH: Symbol
        +SZ: Symbol
        +IXIC: Symbol
        +HSI: Symbol
    }
    
    class ABuSymbolPd {
        +make_kl_df(symbol, start, end, n_folds) DataFrame
        +make_kl_df_cnf(symbol_dict, default_start) DataFrame
        +get_l1_kl_pd_buf(symbol, data_mode) DataFrame
    }
    
    class ABuDataFeed {
        +kline(n_folds, start, end) DataFrame
        +minute(n_folds, start, end) DataFrame
    }
    
    class BaseMarket {
        +__init__(symbol)
        +kline(n_folds, start, end) DataFrame
        +minute(n_folds, start, end) DataFrame
    }
    
    class ABuBenchmark {
        +benchmark: Symbol
        +start: str
        +end: str
        +n_folds: int
        +kl_pd: DataFrame
    }
    
    ABuSymbol <|-- IndexSymbol
    BaseMarket <|-- StockBaseMarket
    BaseMarket <|-- FuturesBaseMarket
    BaseMarket <|-- TCBaseMarket
    StockBaseMarket <|-- BDApi
    ABuSymbolPd --> ABuSymbol : uses
    ABuSymbolPd --> ABuDataFeed : uses
    ABuDataFeed --> BaseMarket : implements
    ABuBenchmark --> ABuSymbol : references
```

Key components:
- `ABuSymbol`: Unified representation of financial symbols across different markets
- `ABuSymbolPd`: Main interface for retrieving market data
- `ABuDataFeed`: Handles the actual fetching of data from various sources
- `ABuBenchmark`: Establishes benchmarks for performance comparison

Sources: `abupy/MarketBu/__init__.py`, `abupy/TradeBu/ABuBenchmark.py`

### Trading Strategy Framework

The Trading Strategy Framework is centered around the concept of "factors" that determine when to enter and exit trades:

```mermaid
classDiagram
    class ABuFactorBuyBase {
        +symbol: Symbol
        +kl_pd: DataFrame
        +factor_name: str
        +fit_day() bool
        +make_buy_order() ABuOrder
    }
    
    class ABuFactorSellBase {
        +symbol: Symbol
        +kl_pd: DataFrame
        +factor_name: str
        +fit_day() bool
        +make_sell_order() ABuOrder
    }
    
    class ABuFactorBuyXD {
        +xd: int
        +fit_day() bool
    }
    
    class ABuFactorBuyBreak {
        +break_factor: float
        +fit_day() bool
    }
    
    class ABuFactorSellNDay {
        +sell_n_day: int
        +fit_day() bool
    }
    
    class ABuFactorSellAtrNStop {
        +stop_loss_n: float
        +stop_win_n: float
        +fit_day() bool
    }
    
    class ABuUmpMainBase {
        +get_predict_col() str
        +make_ump_block_decision() bool
    }
    
    class ABuUmpEdgeBase {
        +get_predict_col() str
        +make_ump_block_decision() bool
    }
    
    ABuFactorBuyBase <|-- ABuFactorBuyXD
    ABuFactorBuyBase <|-- ABuFactorBuyBreak
    ABuFactorSellBase <|-- ABuFactorSellNDay
    ABuFactorSellBase <|-- ABuFactorSellAtrNStop
    ABuFactorBuyBase --> ABuUmpMainBase : filtered by
    ABuFactorBuyBase --> ABuUmpEdgeBase : filtered by
    ABuFactorSellBase --> ABuUmpMainBase : filtered by
    ABuFactorSellBase --> ABuUmpEdgeBase : filtered by
```

Key components:
- `ABuFactorBuyBase`: Base class for all buy factors; determines entry points
- `ABuFactorSellBase`: Base class for all sell factors; determines exit points
- `ABuUmpMainBase`: Main umpire, which acts as a referee to prevent unprofitable trades
- `ABuUmpEdgeBase`: Edge umpire, which refines the decisions of the main umpire

Sources: `readme.md`, `readme-en.md`

### Order Management and Execution

The Order Management and Execution components handle the creation and execution of trading orders:

```mermaid
classDiagram
    class ABuOrder {
        +symbol: Symbol
        +buy_date: str
        +buy_price: float
        +buy_factor: str
        +sell_date: str
        +sell_price: float
        +sell_factor: str
        +keep_days: int
        +profit: float
    }
    
    class AbuPositionBase {
        +read_cash: float
        +hold_cash: float
        +buy_factor: ABuFactorBuyBase
        +apply_position(order) float
    }
    
    class ABuTradeExecute {
        +orders_pd: DataFrame
        +action_pd: DataFrame
        +capital: AbuCapital
        +execute_trade()
    }
    
    class SlippageBu {
        +slippage_buy(price) float
        +slippage_sell(price) float
    }
    
    ABuFactorBuyBase --> ABuOrder : creates
    ABuFactorSellBase --> ABuOrder : updates
    ABuOrder --> AbuPositionBase : sized by
    ABuOrder --> ABuTradeExecute : executed by
    SlippageBu --> ABuOrder : affects price
```

Key components:
- `ABuOrder`: Represents a trade order with buy and sell information
- `AbuPositionBase`: Handles position sizing based on capital and risk preferences
- `ABuTradeExecute`: Executes trades and maintains the order book
- `SlippageBu`: Models price slippage during order execution

Sources: `readme.md`

### Performance Analysis

The Performance Analysis components evaluate the results of trading strategies:

```mermaid
classDiagram
    class ABuMetricsBase {
        +orders_pd: DataFrame
        +action_pd: DataFrame
        +capital: AbuCapital
        +benchmark: ABuBenchmark
        +plot_returns_cmp()
        +plot_sharp_volatility_cmp()
    }
    
    class AbuTLExecute {
        +plot_support_resistance()
        +plot_chart()
    }
    
    class ABuTradeDrawer {
        +plot_kl_with_buy_sell()
        +plot_capital()
    }
    
    ABuOrder --> ABuMetricsBase : analyzed by
    ABuMetricsBase --> ABuTradeDrawer : visualized by
    ABuMetricsBase --> AbuTLExecute : analyzes with
```

Key components:
- `ABuMetricsBase`: Calculates performance metrics like returns, drawdowns, and Sharpe ratio
- `ABuTradeDrawer`: Generates visualizations of trading results
- `AbuTLExecute`: Provides technical analysis tools for chart analysis

Sources: `readme.md`

### Machine Learning Integration

The Machine Learning Integration components enhance trading strategies with ML techniques:

```mermaid
classDiagram
    class AbuMLPd {
        +get_fea_factors()
        +fit_transform()
    }
    
    class ABuGridSearch {
        +fit(x_train, y_train)
        +score(x_test, y_test)
    }
    
    class ABuSimilar {
        +find_similar_with_se()
        +find_similar_with_cnt()
    }
    
    AbuMLPd --> ABuGridSearch : optimized by
    AbuMLPd --> ABuUmpMainBase : trains
    ABuSimilar --> ABuSymbolPd : analyzes
```

Key components:
- `AbuMLPd`: Base class for ML models applied to market data
- `ABuGridSearch`: Optimizes strategy parameters through grid search
- `ABuSimilar`: Identifies similar market conditions and securities

Sources: `readme.md`, `readme-en.md`

## Typical Workflow

The typical workflow for using Abu involves:

1. Setting up the environment (`ABuEnv`)
2. Defining trading strategy factors (buy and sell factors)
3. Configuring position sizing and risk management
4. Running backtests on historical data
5. Analyzing performance with metrics and visualization
6. Optimizing the strategy with grid search or machine learning
7. Deploying the strategy for real trading or further testing

Sources: `readme.md`, `readme-en.md`

## Example Usage

A basic usage example:

```python
import abupy
from abupy import ABuFactorBuyBreak, ABuFactorSellNDay
from abupy import ABuPickTimeExecute
from abupy import ABuCapital
from abupy import ABuBenchmark
from abupy import ABuMetricsBase

# Set environment
abupy.env.g_market_target = abupy.EMarketTargetType.E_MARKET_TARGET_US

# Create buy and sell factors
buy_factors = [ABuFactorBuyBreak(break_factor=1.2)]
sell_factors = [ABuFactorSellNDay(sell_n_day=5)]

# Create capital and benchmark
capital = ABuCapital(1000000)
benchmark = ABuBenchmark('usNOAH')

# Run backtest
execute = ABuPickTimeExecute(capital, benchmark, buy_factors, sell_factors)
execute.execute_pick_time_task()

# Analyze results
metrics = ABuMetricsBase(execute.orders_pd, execute.capital, execute.benchmark)
metrics.plot_returns_cmp()
```

This overview provides a high-level understanding of the Abu Quantitative Trading System. For more detailed information on specific components, please refer to the respective wiki pages.

Sources: `readme.md`, `readme-en.md`, `abupy/__init__.py`

---

