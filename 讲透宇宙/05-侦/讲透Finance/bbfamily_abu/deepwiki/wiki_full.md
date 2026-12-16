# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [img/d2.png](img/d2.png)
- [img/d3.png](img/d3.png)
- [img/head.png](img/head.png)
- [readme-en.md](readme-en.md)
- [readme.md](readme.md)

</details>



This page provides comprehensive instructions for installing and configuring the Abu Quantitative Trading System. It covers system requirements, installation steps, initial configuration, and verification procedures. For information about using the system after installation, see [Key Concepts and Terminology](#1.2).

## System Requirements

Before installing Abu, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Operating System | Windows, macOS, or Linux |
| Python | Python 3.x (Anaconda distribution recommended) |
| Disk Space | At least 500MB for core installation, 5GB+ recommended for data caching |
| Memory | 8GB+ recommended for backtesting operations |
| Internet Connection | Required for data retrieval |

Sources: [readme.md:138-142](), [readme-en.md:118-122]()

## Installation Process Overview

The installation diagram below illustrates the recommended installation flow:

```mermaid
flowchart TD
    A["Install Anaconda"] --> B["Create Python Environment"]
    B --> C["Install Dependencies"]
    C --> D["Install Abu Package"]
    D --> E["Test Installation"]
    E --> F["Configure Environment Settings"]
    F --> G["Setup Data Sources"]
```

Sources: [readme.md:138-148](), [readme-en.md:118-128]()

### Installing with Anaconda (Recommended Method)

Anaconda is the recommended Python distribution for Abu as it includes most of the required scientific and data analysis packages.

1. **Download and Install Anaconda**:
   - Visit the [Anaconda website](https://www.anaconda.com/products/individual)
   - Follow the installation instructions for your operating system
   - Verify installation by running `conda --version` in your terminal

2. **Create a dedicated environment** (optional but recommended):
   ```bash
   # Create a new environment for Abu
   conda create -n abu python=3.7
   
   # Activate the environment
   conda activate abu
   ```

3. **Install Abu**:
   ```bash
   # Option 1: Clone the repository
   git clone https://github.com/bbfamily/abu.git
   cd abu
   pip install -e .
   
   # Option 2: Direct installation
   pip install abupy
   ```

Sources: [readme.md:138-148](), [readme-en.md:118-128]()

### Verifying Installation

To verify that Abu has been installed correctly:

```python
import abupy
```

If no errors appear, Abu has been successfully installed.

Sources: [readme.md:146-148](), [readme-en.md:124-128]()

## Environment Configuration

After installation, you need to configure the Abu environment. The `ABuEnv` module handles environment settings that affect the entire system's behavior.

### Environment Configuration Architecture

```mermaid
classDiagram
    class ABuEnv {
        +g_market_target: str
        +g_data_source: str
        +g_cache_type: str
        +g_timezone_support: bool
        +other_settings
    }
    
    ABuEnv --> MarketTarget
    ABuEnv --> DataSource
    ABuEnv --> CacheType
    
    class MarketTarget {
        "US": US stock market
        "CN": China A-shares market
        "HK": Hong Kong stock market
    }
    
    class DataSource {
        "bd": Baidu Finance
        "tx": Tencent Finance
        "nt": NetEase Finance
    }
    
    class CacheType {
        "csv": CSV file storage
        "hdf5": HDF5 database storage
    }
```

Sources: [readme.md:100-108](), [readme-en.md:107-111](), [readme.md:340-341]()

### Basic Configuration Options

The following table summarizes the main configuration options:

| Setting | Options | Description |
|---------|---------|-------------|
| Market Target | 'US', 'CN', 'HK' | The stock market to operate in |
| Data Source | 'bd', 'tx', 'nt' | Data provider for financial information |
| Cache Type | 'csv', 'hdf5' | Format for storing cached market data |

Sources: [readme.md:339-341](), [readme-en.md:361-371]()

### Example Configuration

Here's a basic example of setting up the environment for trading US stocks:

```python
from abupy import ABuEnv

# Set target market to US stocks
ABuEnv.g_market_target = 'US'

# Set data source to Baidu Finance
ABuEnv.g_data_source = 'bd'

# Use CSV cache format
ABuEnv.g_cache_type = 'csv'
```

Sources: [readme.md:339-341]()

## Data Acquisition

Before running trading strategies, you'll need to update your market data:

```python
from abupy import abu

# Update US stock data
abu.run_kl_update(market='US', n_folds=2)

# Update Chinese A-shares data
# abu.run_kl_update(market='CN', n_folds=2)

# Update Hong Kong stock data
# abu.run_kl_update(market='HK', n_folds=2)
```

Sources: [readme.md:331-342](), [readme-en.md:359-371]()

## System Integration Architecture

The diagram below illustrates how the installed components interact within the overall system architecture:

```mermaid
flowchart TD
    A["User"] --> B["Abu Quantitative Trading System"]
    
    B --> C["Core Infrastructure"]
    B --> D["Market Data"]
    B --> E["Strategy Framework"]
    B --> F["Execution & Analysis"]
    
    C --> C1["ABuEnv<br>Environment Configuration"]
    C --> C2["ABuProgress<br>Progress Tracking"]
    
    D --> D1["ABuSymbol<br>Symbol Representation"]
    D --> D2["ABuSymbolPd<br>Data Acquisition"]
    D --> D3["ABuDataCache<br>Data Storage"]
    
    E --> E1["ABuFactorBuyBase<br>Buy Factors"]
    E --> E2["ABuFactorSellBase<br>Sell Factors"]
    E --> E3["ABuUmpMainBase<br>Decision System"]
    
    F --> F1["ABuTradeExecute<br>Backtesting Engine"]
    F --> F2["ABuMetricsBase<br>Performance Metrics"]
```

Sources: Overall system diagram provided in the request

## Supported Investment Markets

Abu supports trading in the following markets:

- US stocks
- China A-shares (CN)
- Hong Kong stocks (HK)
- Futures and options
- Cryptocurrencies (Bitcoin, Litecoin)

Sources: [readme.md:100-108](), [readme-en.md:107-111]()

## Troubleshooting Common Installation Issues

### Import Errors

If you encounter import errors:

1. Verify you have activated the correct Anaconda environment
2. Ensure all dependencies are installed
3. Try reinstalling:
   ```bash
   pip uninstall abupy
   pip install abupy
   ```

### Data Source Connection Issues

If you have trouble connecting to data sources:

1. Check your internet connection
2. Verify the data source is accessible from your region
3. Try an alternative data source:
   ```python
   ABuEnv.g_data_source = 'tx'  # Switch to Tencent Finance
   ```

### Memory Issues During Backtesting

If you encounter memory errors during backtesting:

1. Reduce the number of symbols in your test
2. Decrease the time period for backtesting
3. Increase available system memory

## Next Steps

After completing installation and setup, proceed to the following resources:

1. [Key Concepts and Terminology](#1.2) to understand the system's fundamental concepts
2. Explore example trading strategies in the documentation
3. Try the interactive UI for backtesting (located in the `abupy_ui` directory)

Sources: [readme.md:150-347](), [readme-en.md:130-372]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [abupy/CoreBu/ABuEnv.py](abupy/CoreBu/ABuEnv.py)
- [abupy/MarketBu/ABuDataFeed.py](abupy/MarketBu/ABuDataFeed.py)
- [abupy/MarketBu/ABuMarket.py](abupy/MarketBu/ABuMarket.py)
- [abupy/MarketBu/__init__.py](abupy/MarketBu/__init__.py)
- [abupy/TradeBu/ABuBenchmark.py](abupy/TradeBu/ABuBenchmark.py)
- [abupy/UtilBu/ABuStrUtil.py](abupy/UtilBu/ABuStrUtil.py)
- [abupy/__init__.py](abupy/__init__.py)
- [abupy_ui/widget_base.py](abupy_ui/widget_base.py)
- [img/d2.png](img/d2.png)
- [img/d3.png](img/d3.png)
- [img/head.png](img/head.png)
- [readme-en.md](readme-en.md)
- [readme.md](readme.md)

</details>



This document explains the foundational concepts and terminology used throughout the Abu Quantitative Trading System. Understanding these concepts is essential for effectively using the system for strategy development, backtesting, and trading.

## Core Concepts

Abu is a quantitative trading system that combines multiple trading strategies, artificial intelligence, big data analysis, and various trading theories (including wave theory, harmonic patterns, and technical indicators) to provide comprehensive market analysis and trading signals.

```mermaid
graph TD
    subgraph "Abu System Core Components"
        A["Abu Quantitative Trading System"] --> B["Core Infrastructure"]
        A --> C["Market Data"]
        A --> D["Strategy Framework"]
        A --> E["Execution & Analysis"]
        A --> F["User Interface"]
        A --> G["AI & ML Components"]
    end
```

Sources: [abupy/__init__.py:1-31](), [readme.md:98-134]()

## Environment and Configuration

Abu's environment configuration (`ABuEnv`) is the central control panel for the system, defining everything from market targets to data sources.

### Market Target Types

The system supports multiple financial markets, each defined as a target type:

```mermaid
graph TD
    subgraph "Market Target Types"
        MT["EMarketTargetType"] --> US["E_MARKET_TARGET_US<br>(US Market)"]
        MT --> CN["E_MARKET_TARGET_CN<br>(A-Share Market)"]
        MT --> HK["E_MARKET_TARGET_HK<br>(Hong Kong Market)"]
        MT --> FCN["E_MARKET_TARGET_FUTURES_CN<br>(China Futures)"]
        MT --> FG["E_MARKET_TARGET_FUTURES_GLOBAL<br>(Global Futures)"]
        MT --> OUS["E_MARKET_TARGET_OPTIONS_US<br>(US Options)"]
        MT --> TC["E_MARKET_TARGET_TC<br>(Cryptocurrency)"]
    end
```

Sources: [abupy/CoreBu/ABuEnv.py:235-258]()

### Market Sub-Types

Each market target can have multiple sub-types (exchanges):

```mermaid
graph TD
    subgraph "Market Sub-Types (Exchanges)"
        MST["EMarketSubType"] --> USM["US Markets"]
        MST --> CNM["CN Markets"]
        MST --> HKM["HK Markets"]
        MST --> FM["Futures Markets"]
        MST --> CM["Cryptocurrency Markets"]
        
        USM --> NYSE["US_N<br>(NYSE)"]
        USM --> NASDAQ["US_OQ<br>(NASDAQ)"]
        USM --> PINK["US_PINK<br>(Pink Sheets)"]
        USM --> OTC["US_OTC<br>(OTCMKTS)"]
        
        CNM --> SH["SH<br>(Shanghai)"]
        CNM --> SZ["SZ<br>(Shenzhen)"]
        
        HKM --> HK["HK<br>(Hong Kong)"]
        
        FM --> DCE["DCE<br>(Dalian Commodity)"]
        FM --> ZZCE["ZZCE<br>(Zhengzhou Commodity)"]
        FM --> SHFE["SHFE<br>(Shanghai Futures)"]
        
        CM --> COIN["COIN<br>(Cryptocurrency)"]
    end
```

Sources: [abupy/CoreBu/ABuEnv.py:260-302]()

### Data Sources

Abu can retrieve market data from various sources:

```mermaid
graph TD
    subgraph "Market Data Sources"
        DS["EMarketSourceType"] --> BD["E_MARKET_SOURCE_bd<br>(Baidu)"]
        DS --> TX["E_MARKET_SOURCE_tx<br>(Tencent)"]
        DS --> NT["E_MARKET_SOURCE_nt<br>(NetEase)"]
        DS --> SNUS["E_MARKET_SOURCE_sn_us<br>(Sina US)"]
        DS --> SNF["E_MARKET_SOURCE_sn_futures<br>(Sina Futures)"]
        DS --> SNFG["E_MARKET_SOURCE_sn_futures_gb<br>(Sina Global Futures)"]
        DS --> HBTC["E_MARKET_SOURCE_hb_tc<br>(Huobi Crypto)"]
    end
```

Sources: [abupy/CoreBu/ABuEnv.py:206-226]()

### Data Cache Types

Abu supports several data storage methods:

```mermaid
graph TD
    subgraph "Data Cache Types"
        DCT["EDataCacheType"] --> HDF5["E_DATA_CACHE_HDF5<br>(Fast Read/Write, Large Storage)"]
        DCT --> CSV["E_DATA_CACHE_CSV<br>(Slower I/O, Small Storage)"]
        DCT --> MONGODB["E_DATA_CACHE_MONGODB<br>(Distributed, Large Storage)"]
    end
```

Sources: [abupy/CoreBu/ABuEnv.py:415-426]()

## Symbol System

Symbols are fundamental to Abu's operation, representing tradable financial instruments across different markets.

```mermaid
classDiagram
    class Symbol {
        +market: EMarketTargetType
        +sub_market: EMarketSubType
        +market_name: str
        +symbol_name: str
        +source: str
    }
    
    class IndexSymbol {
        +SH: str
        +SZ: str
        +HS300: str
        +IXIC: str
        +DJI: str
        +SPX: str
        +HSI: str
        +BTC: str
    }
    
    Symbol <-- MarketMixin: uses
    IndexSymbol --|> Symbol: extends
```

Sources: [abupy/MarketBu/ABuMarket.py:46-62](), [abupy/MarketBu/__init__.py:1-44]()

## Data Flow Architecture

The data flow in Abu starts with data acquisition and progresses through processing, strategy application, and execution.

```mermaid
flowchart LR
    subgraph "Data Acquisition and Processing"
        A["Data Sources"] --> |"ABuDataFeed"| B["Raw Market Data"]
        B --> |"ABuSymbolPd"| C["kl_pd<br>(K-Line DataFrame)"]
        C --> |"ABuDataCache"| D["Cached Data"]
    end
    
    subgraph "Strategy Application"
        D --> E["Strategy Factors"]
        E --> F1["Buy Factors"]
        E --> F2["Sell Factors"]
        E --> F3["Umpire System"]
    end
    
    subgraph "Execution"
        F1 & F2 & F3 --> G["AbuOrder"]
        G --> H["ABuTradeExecute"]
        H --> I["Trading Results"]
    end
    
    subgraph "Analysis"
        I --> J["ABuMetricsBase"]
        J --> K["Performance Analysis"]
    end
```

Sources: [abupy/MarketBu/ABuDataFeed.py:1-60](), [abupy/MarketBu/ABuMarket.py:1-60]()

## Factor-Based Strategy Framework

Abu uses a factor-based approach to strategy development, where buy and sell decisions are made by a combination of factors.

```mermaid
classDiagram
    class AbuFactorBuyBase {
        <<abstract>>
        +fit_day()
        +make_buy_order()
        +buy_tomorrow()
        +buy_today()
    }
    
    class AbuFactorSellBase {
        <<abstract>>
        +fit_day()
        +make_sell_order()
        +sell_tomorrow()
        +sell_today()
    }
    
    class AbuOrder {
        +fit_buy_order()
        +fit_sell_order()
    }
    
    class AbuUmpMainBase {
        +get_predict_col()
        +make_ump_block_decision()
    }
    
    class AbuUmpEdgeBase {
        +get_predict_col()
        +make_ump_block_decision()
    }
    
    AbuFactorBuyBase --> AbuOrder: creates
    AbuFactorSellBase --> AbuOrder: updates
    AbuUmpMainBase --> AbuFactorBuyBase: influences
    AbuUmpEdgeBase --> AbuFactorBuyBase: refines
    AbuUmpMainBase --> AbuFactorSellBase: influences
    AbuUmpEdgeBase --> AbuFactorSellBase: refines
```

Sources: [readme.md:156-170](), [readme-en.md:102-116]()

### Buy Factors

Buy factors are responsible for identifying entry points into the market based on specific conditions or signals.

Common buy factors include:
- Moving average crossovers
- Price breakouts
- Volume spikes
- Technical indicator patterns

### Sell Factors

Sell factors determine when to exit positions, either to take profits or to limit losses.

Common sell factors include:
- Stop loss
- Take profit
- Time-based exits
- Technical indicator reversals

### Umpire System

The Umpire system acts as a judge that can block trade decisions based on additional analysis:

```mermaid
flowchart TD
    subgraph "Umpire Decision System"
        S["Strategy Factors"] --> BD["Buy/Sell Decision"]
        BD --> U["Umpire System"]
        U --> |"passes"| T["Trade Executed"]
        U --> |"blocks"| NOP["No Operation"]
        
        U --> UM["Main Umpires"]
        U --> UE["Edge Umpires"]
        
        UM --> UMD["Degree Umpire"]
        UM --> UMJ["Jump Umpire"]
        UM --> UMP["Price Umpire"]
        UM --> UMW["Wave Umpire"]
        
        UE --> UED["Degree Umpire"]
        UE --> UEP["Price Umpire"]
        UE --> UEW["Wave Umpire"]
        UE --> UEF["Full Umpire"]
    end
```

Sources: [abupy/CoreBu/ABuEnv.py:460-483]()

## Benchmark System

Benchmarks serve multiple purposes in Abu:

1. Defining trading time range
2. Aligning time series data
3. Providing comparison metrics for strategies

```mermaid
classDiagram
    class AbuBenchmark {
        +benchmark: str
        +start: date
        +end: date
        +n_folds: int
        +kl_pd: DataFrame
    }
    
    class IndexSymbol {
        +SH: str
        +IXIC: str
        +HSI: str
        +BM_FUTURES_CN: str
        +TC_INX: str
    }
    
    AbuBenchmark --> IndexSymbol: uses default
```

Sources: [abupy/TradeBu/ABuBenchmark.py:22-52]()

## Order and Execution

The order and execution system handles the creation, validation, and execution of trading orders:

```mermaid
flowchart LR
    subgraph "Order Lifecycle"
        BF["Buy Factor"] --> |"trigger"| BO["Buy Order"]
        BO --> |"validate"| US["Umpire System"]
        US --> |"approve"| OE["Order Execution"]
        OE --> TR["Trade Record"]
        
        HP["Holding Position"] --> |"monitor"| SF["Sell Factor"]
        SF --> |"trigger"| SO["Sell Order"]
        SO --> |"validate"| OE
        
        OE --> |"considers"| SL["Slippage"]
        OE --> |"calculates"| TC["Transaction Costs"]
    end
```

Sources: [readme.md:181-203]()

## Position Sizing and Risk Management

Position sizing determines how much capital to allocate to each trade, while risk management controls potential losses:

| Position Sizing Method | Description | Risk Management |
|------------------------|-------------|-----------------|
| Fixed Lot Size | Uses same number of shares for each trade | Stop Loss |
| Fixed Amount | Uses same monetary amount for each trade | Profit Protection |
| Percentage of Capital | Uses percentage of available capital | Risk Control |
| Kelly Criterion | Optimizes position size based on win rate and win/loss ratio | Position Diversification |

Sources: [readme.md:204-217]()

## Performance Analysis

Abu provides comprehensive metrics for evaluating strategy performance:

```mermaid
flowchart TD
    subgraph "Performance Metrics"
        TR["Trade Results"] --> |"ABuMetricsBase"| PM["Performance Metrics"]
        PM --> RT["Return Metrics"]
        PM --> RM["Risk Metrics"]
        PM --> TM["Trade Metrics"]
        
        RT --> TR1["Total Return"]
        RT --> TR2["Annual Return"]
        RT --> TR3["Benchmark Comparison"]
        
        RM --> RM1["Max Drawdown"]
        RM --> RM2["Sharpe Ratio"]
        RM --> RM3["Volatility"]
        
        TM --> TM1["Win Rate"]
        TM --> TM2["Profit/Loss Ratio"]
        TM --> TM3["Average Hold Period"]
    end
```

Sources: [readme.md:227-238]()

## Machine Learning Integration

Abu integrates machine learning to enhance trading strategies:

```mermaid
flowchart TD
    subgraph "Machine Learning Pipeline"
        MD["Market Data"] --> |"AbuMLPd"| FE["Feature Engineering"]
        FE --> |"Extract Features"| TS["Training Set"]
        FE --> |"Extract Features"| VS["Validation Set"]
        
        TS --> |"Train"| ML["ML Models"]
        VS --> |"Validate"| ML
        
        ML --> |"ABuUmpMainBase"| UP["Umpire Predictions"]
        UP --> |"Filter"| TD["Trading Decisions"]
        
        ML --> |"ABuGridSearch"| OP["Optimized Parameters"]
        OP --> |"Update"| SF["Strategy Factors"]
    end
```

Sources: [readme.md:292-293](), [readme-en.md:272-279]()

## Advanced Features

### Grid Search

Grid search enables finding optimal parameters for trading strategies:

```mermaid
flowchart LR
    subgraph "Grid Search Optimization"
        SP["Strategy Parameters"] --> |"ABuGridSearch"| PS["Parameter Space"]
        PS --> |"generate combinations"| PC["Parameter Combinations"]
        PC --> |"backtest"| R["Results"]
        R --> |"evaluate"| O["Scoring"]
        O --> |"select best"| OP["Optimal Parameters"]
    end
```

Sources: [readme.md:246-249]()

### Technical Analysis

Abu provides extensive technical analysis capabilities:

- Support and resistance levels
- Trend analysis
- Gap analysis
- Pattern recognition (head and shoulders, triangles, etc.)
- Technical indicators (RSI, MACD, etc.)

Sources: [readme.md:296-303]()

### Correlation Analysis

The system can identify similar market behaviors across different securities:

```mermaid
flowchart TD
    subgraph "Similarity Analysis"
        TS1["Time Series 1"] --> |"Distance Measure"| SM["Similarity Matrix"]
        TS2["Time Series 2"] --> SM
        TS3["Time Series 3"] --> SM
        
        SM --> |"ABuSimilar"| SA["Similarity Analysis"]
        SA --> CR["Correlated Securities"]
        SA --> NC["Natural Correlations"]
    end
```

Sources: [readme.md:306-314]()

## Summary

The Abu Quantitative Trading System is built on these key concepts and components, which work together to provide a comprehensive framework for developing, testing, and implementing trading strategies across multiple markets and asset classes. Understanding these concepts is essential for utilizing the full power of the system.

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/CoreBu/ABuEnv.py](abupy/CoreBu/ABuEnv.py)
- [abupy/MarketBu/ABuDataFeed.py](abupy/MarketBu/ABuDataFeed.py)
- [abupy/MarketBu/ABuMarket.py](abupy/MarketBu/ABuMarket.py)
- [abupy/MarketBu/__init__.py](abupy/MarketBu/__init__.py)
- [abupy/TradeBu/ABuBenchmark.py](abupy/TradeBu/ABuBenchmark.py)
- [abupy/UtilBu/ABuStrUtil.py](abupy/UtilBu/ABuStrUtil.py)
- [abupy/__init__.py](abupy/__init__.py)
- [abupy_ui/widget_base.py](abupy_ui/widget_base.py)

</details>



The Core Infrastructure of Abu Quantitative Trading System provides the fundamental components that power the entire framework. This document covers the system's environment configuration, directory structure, data management system, parallel processing capabilities, and core initialization processes.

For information about market data acquisition and processing, see [Market Data System](#3). For details on trading strategies and execution, see [Trading Strategy Framework](#4).

## 1. Overview

Abu's core infrastructure serves as the foundation for the entire quantitative trading system, providing essential services like:

- Environment configuration and system detection
- Data storage directory management
- Market target and data source settings
- Parallel processing coordination
- Logging and visualization setup
- Common utilities for string handling and data transformation

```mermaid
graph TB
    subgraph "Core Infrastructure Components"
        A["Environment<br>Configuration"] --> B["Directory<br>Structure"]
        A --> C["Market<br>Settings"]
        A --> D["Data Source<br>Configuration"]
        A --> E["Caching<br>System"]
        F["Initialization<br>Process"] --> G["Logging<br>System"]
        F --> H["Visualization<br>Settings"]
        I["Parallel<br>Processing"] --> J["CPU<br>Detection"]
        I --> K["Process<br>Management"]
    end
```

Sources: [abupy/CoreBu/ABuEnv.py:1-542](), [abupy/__init__.py:1-31]()

## 2. Environment Configuration System

The environment configuration system (`ABuEnv`) forms the backbone of Abu, providing global settings that control the behavior of the entire framework. It handles platform detection, market settings, data sources, and various feature toggles.

### 2.1 System Environment Detection

Abu automatically detects the system environment to adapt its behavior:

```mermaid
graph TD
    A["System Environment<br>Detection"] --> B["Operating<br>System"]
    A --> C["Python<br>Version"]
    A --> D["CPU<br>Count"]
    A --> E["IPython<br>Environment"]
    B --> F["Windows/Mac<br>Handling"]
    C --> G["Python 2/3<br>Compatibility"]
    D --> H["Parallel<br>Processing"]
    E --> I["Interactive<br>Features"]
```

Key environment variables include:

| Variable | Description | Default |
|----------|-------------|---------|
| `g_is_mac_os` | Whether running on Mac OS | Platform-dependent |
| `g_is_py3` | Whether running on Python 3 | Version-dependent |
| `g_is_ipython` | Whether running in IPython | Environment-dependent |
| `g_cpu_cnt` | Number of CPU cores | Auto-detected |
| `g_main_pid` | Main process ID | Process-dependent |

Sources: [abupy/CoreBu/ABuEnv.py:27-59]()

### 2.2 Display and Warning Settings

Abu provides control over visualization settings and warning suppression to ensure a clean environment for trading analysis:

```python
# Pandas display settings
pd.options.display.max_rows = 20
pd.options.display.max_columns = 20
pd.options.display.precision = 4

# Numpy display settings
np.set_printoptions(precision=4, suppress=True)

# Warning controls
g_ignore_all_warnings = False
g_ignore_lib_warnings = True
```

Sources: [abupy/CoreBu/ABuEnv.py:61-95]()

### 2.3 Directory Structure

Abu organizes data, logs, and cache files in a structured directory hierarchy:

```mermaid
graph TD
    A["g_project_root<br>(~/abu)"] --> B["g_project_data_dir<br>(~/abu/data)"]
    A --> C["g_project_log_dir<br>(~/abu/log)"]
    A --> D["g_project_db_dir<br>(~/abu/db)"]
    B --> E["g_project_cache_dir<br>(~/abu/data/cache)"]
    C --> F["g_project_log_info<br>(~/abu/log/info.log)"]
    B --> G["g_project_kl_df_data<br>(~/abu/data/df_kl.h5)"]
    H["g_project_rom_data_dir<br>(abupy/RomDataBu)"] --> I["Built-in<br>sample data"]
```

The system automatically handles Chinese path names by using alternative storage paths if needed, ensuring compatibility across different environments.

Sources: [abupy/CoreBu/ABuEnv.py:97-190](), [abupy/CoreBu/ABuEnv.py:425-435]()

## 3. Market Configuration System

The market configuration system defines the target markets, data sources, and related settings for trading operations.

### 3.1 Market Target Types

Abu supports multiple markets through the `EMarketTargetType` enumeration:

```mermaid
classDiagram
    class EMarketTargetType {
        E_MARKET_TARGET_US
        E_MARKET_TARGET_CN
        E_MARKET_TARGET_HK
        E_MARKET_TARGET_FUTURES_CN
        E_MARKET_TARGET_FUTURES_GLOBAL
        E_MARKET_TARGET_OPTIONS_US
        E_MARKET_TARGET_TC
    }
    
    class EMarketSubType {
        US_N
        US_OQ
        US_PINK
        US_OTC
        US_AMEX
        HK
        SH
        SZ
        DCE
        ZZCE
        SHFE
        LME
        CBOT
        NYMEX
        COIN
    }
    
    EMarketTargetType -- EMarketSubType : has
```

The default market target is set through the `g_market_target` variable, which can be changed based on trading requirements.

Sources: [abupy/CoreBu/ABuEnv.py:235-258](), [abupy/CoreBu/ABuEnv.py:260-302]()

### 3.2 Data Source Configuration

Data can be retrieved from multiple sources, defined in the `EMarketSourceType` enumeration:

| Data Source | Description |
|-------------|-------------|
| `E_MARKET_SOURCE_bd` | Baidu finance data (A-shares, US stocks, HK stocks) |
| `E_MARKET_SOURCE_tx` | Tencent finance data (A-shares, US stocks, HK stocks) |
| `E_MARKET_SOURCE_nt` | NetEase finance data (A-shares, US stocks, HK stocks) |
| `E_MARKET_SOURCE_sn_us` | Sina finance data (US stocks) |
| `E_MARKET_SOURCE_sn_futures` | Sina finance data (Chinese futures) |
| `E_MARKET_SOURCE_sn_futures_gb` | Sina finance data (Global futures) |
| `E_MARKET_SOURCE_hb_tc` | Huobi data (Bitcoin, Litecoin) |

The default data source is set through the `g_market_source` variable.

Sources: [abupy/CoreBu/ABuEnv.py:194-232](), [abupy/MarketBu/ABuDataFeed.py:85-442]()

### 3.3 Data Fetch and Cache Modes

Abu provides flexibility in data retrieval and storage through configurable modes:

```mermaid
graph TD
    A["Data Fetch Mode<br>g_data_fetch_mode"] --> B["E_DATA_FETCH_NORMAL<br>Local first, network if needed"]
    A --> C["E_DATA_FETCH_FORCE_LOCAL<br>Local only"]
    A --> D["E_DATA_FETCH_FORCE_NET<br>Network only"]
    
    E["Data Cache Type<br>g_data_cache_type"] --> F["E_DATA_CACHE_HDF5<br>Fast read/write, large storage"]
    E --> G["E_DATA_CACHE_CSV<br>Slower but smaller storage"]
    E --> H["E_DATA_CACHE_MONGODB<br>Distributed storage"]
```

These modes can be configured based on performance requirements and storage constraints.

Sources: [abupy/CoreBu/ABuEnv.py:328-431]()

## 4. Core Initialization Process

Abu's initialization process sets up the necessary environment for trading operations.

### 4.1 Logging System

The logging system is configured to provide informative messages during trading operations:

```python
def init_logging():
    # Create log directory if needed
    if not os.path.exists(g_project_log_dir):
        os.makedirs(g_project_log_dir)

    # Configure logging
    logging.basicConfig(level=logging.DEBUG,
                        format='%(asctime)s %(filename)s[line:%(lineno)d] %(levelname)s %(message)s',
                        datefmt='%a, %d %b %Y %H:%M:%S',
                        filename=g_project_log_info,
                        filemode='a')

    # Add console output handler
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    formatter = logging.Formatter('%(message)s')
    console.setFormatter(formatter)
    logging.getLogger('').addHandler(console)
```

Sources: [abupy/CoreBu/ABuEnv.py:491-523]()

### 4.2 Visualization Settings

Abu configures visualization settings for displaying trading results and analysis:

```python
def init_plot_set():
    import seaborn as sns
    sns.set_context('notebook', rc={'figure.figsize': g_plt_figsize})
    sns.set_style("darkgrid")

    import matplotlib
    matplotlib.rcParams['figure.figsize'] = g_plt_figsize
```

The default figure size (`g_plt_figsize`) is set to (14, 7) for optimal visualization.

Sources: [abupy/CoreBu/ABuEnv.py:527-541]()

## 5. Example Environment Configuration

Abu provides a sandbox environment for testing and learning purposes, which can be enabled with the `enable_example_env_ipython()` function:

```mermaid
flowchart TD
    A["enable_example_env_ipython()"] --> B{"Example data<br>exists?"}
    B -->|No| C["Extract sample<br>data from zip"]
    B -->|Yes| D["Set _g_enable_example_env_ipython = True"]
    C --> D
    D --> E["Set g_data_fetch_mode =<br>E_DATA_FETCH_FORCE_LOCAL"]
    E --> F["Check for Chinese<br>path names"]
    F --> G{"Has Chinese<br>path?"}
    G -->|Yes| H["Warning: Chinese paths<br>not supported"]
    G -->|No| I["Example mode<br>enabled"]
```

This feature allows users to work with a consistent dataset across different environments, facilitating learning and debugging.

Sources: [abupy/CoreBu/ABuEnv.py:356-412](), [abupy_ui/widget_base.py:1-43]()

## 6. String Handling and Utilities

Abu includes utilities for string processing, particularly for handling different encodings and character sets:

```mermaid
graph TD
    A["String Utilities"] --> B["to_unicode()<br>Convert to Unicode"]
    A --> C["to_bytes()<br>Convert to bytes"]
    A --> D["to_native_str()<br>Python version-aware conversion"]
    A --> E["str_is_cn()<br>Check for Chinese characters"]
    A --> F["random string<br>generation"]
```

These utilities ensure proper handling of text across different environments and platforms.

Sources: [abupy/CoreBu/ABuEnv.py:109-146](), [abupy/UtilBu/ABuStrUtil.py:1-190]()

## 7. Integration with Other Components

The Core Infrastructure integrates with other major components of the Abu system:

```mermaid
graph TB
    subgraph "Core Infrastructure"
        A["ABuEnv<br>Environment Configuration"]
    end
    
    subgraph "Market Data System"
        B["ABuSymbolPd<br>Price Data Management"]
        C["ABuDataFeed<br>Data Source Access"]
        D["ABuMarket<br>Market Operations"]
    end
    
    subgraph "Trading System"
        E["ABuBenchmark<br>Performance Benchmarks"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> E
    D --> B
```

This integration ensures that all components share consistent configuration and operate in a coordinated manner.

Sources: [abupy/MarketBu/__init__.py:1-45](), [abupy/TradeBu/ABuBenchmark.py:1-115](), [abupy/MarketBu/ABuMarket.py:1-446]()

## 8. Key Takeaways

Abu's Core Infrastructure provides several essential features:

1. **Flexible Environment Configuration**: Adapts to different platforms and environments
2. **Comprehensive Market Support**: Handles multiple markets and data sources
3. **Structured Data Management**: Organizes data in a clear directory structure
4. **Customizable Visualization**: Configures display settings for optimal analysis
5. **Sandbox Environment**: Provides a controlled environment for testing and learning

These components form the foundation on which the more specialized trading functionality is built, ensuring consistent behavior across the entire system.

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/CoreBu/ABuEnv.py](abupy/CoreBu/ABuEnv.py)
- [abupy/UtilBu/ABuStrUtil.py](abupy/UtilBu/ABuStrUtil.py)
- [abupy_ui/widget_base.py](abupy_ui/widget_base.py)

</details>



## Overview

The Environment Configuration system in Abu is the foundational layer that controls the behavior of the entire trading system. It defines global settings such as data sources, market targets, file paths, and execution parameters. This module is typically one of the first components initialized when using Abu and impacts nearly every other subsystem.

This page documents the environment configuration system defined in the `ABuEnv.py` module, which provides the global settings that determine how the Abu Quantitative Trading System functions.

Sources: [abupy/CoreBu/ABuEnv.py:1-542]()

## Environment Configuration Architecture

The Abu Environment Configuration system is designed around a set of global variables that are initialized at startup. These variables control various aspects of the system's behavior, from data fetching strategies to visualization settings.

### Architecture Diagram

```mermaid
flowchart TB
    subgraph "ABuEnv Module"
        A["Platform Detection"] --> G[Global Settings]
        B["Data Directories"] --> G
        C["Market Configuration"] --> G
        D["Cache Configuration"] --> G
        E["Feature Controls"] --> G
        F["Logging & Plotting"] --> G
        
        G --> H["Trading System Components"]
    end
    
    subgraph "Core Infrastructure"
        H --> I["Market Data System"]
        H --> J["Strategy Framework"]
        H --> K["Order Management"]
        H --> L["Performance Analysis"]
    end
```

Sources: [abupy/CoreBu/ABuEnv.py:1-35](), [abupy/CoreBu/ABuEnv.py:96-176](), [abupy/CoreBu/ABuEnv.py:193-350]()

## Platform Detection and Basic Settings

Abu automatically detects and configures itself based on the running platform, Python version, and other environmental factors.

### Key Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `g_is_mac_os` | Determines if running on macOS or Windows | Platform-dependent |
| `g_is_py3` | Python 3 detection flag | Version-dependent |
| `g_is_ipython` | IPython environment detection | Detection-based |
| `g_cpu_cnt` | Number of CPUs for parallel processing | Auto-detected, fallback to 4 |
| `g_display_control` | Controls pandas/numpy display formatting | `True` |
| `g_ignore_lib_warnings` | Suppresses warnings from matplotlib/sklearn | `True` |
| `g_ignore_all_warnings` | Suppresses all warnings | `False` |

Sources: [abupy/CoreBu/ABuEnv.py:27-96]()

### Chinese Path Detection

Abu checks if the system path contains Chinese characters, as this can cause issues with data processing, especially with pandas reading/writing CSV and HDF5 files.

```mermaid
flowchart TD
    A["Check Path"] --> B{"Contains Chinese?"}
    B -->|Yes| C["Change cache path to Abu code path"]
    B -->|No| D["Use default user path"]
    C --> E["Show warning message"]
```

Sources: [abupy/CoreBu/ABuEnv.py:109-163](), [abupy_ui/widget_base.py:15-43]()

## Data Directory Structure

The environment configuration defines a hierarchical directory structure for storing data, logs, and cached files.

### Directory Structure Diagram

```mermaid
flowchart TD
    A["root_drive (User Home)"] --> B["g_project_root (abu)"]
    B --> C["g_project_data_dir (data)"]
    B --> D["g_project_log_dir (log)"]
    B --> E["g_project_db_dir (db)"]
    C --> F["g_project_cache_dir (cache)"]
    C --> G["g_project_kl_df_data_csv (csv)"]
    D --> H["g_project_log_info (info.log)"]
```

Sources: [abupy/CoreBu/ABuEnv.py:149-180]()

### Key Path Variables

| Variable | Description | Default Path |
|----------|-------------|--------------|
| `root_drive` | Base directory for all Abu data | User's home directory |
| `g_project_root` | Abu system root directory | `~/abu` |
| `g_project_data_dir` | Data storage directory | `~/abu/data` |
| `g_project_log_dir` | Log files directory | `~/abu/log` |
| `g_project_db_dir` | Database files directory | `~/abu/db` |
| `g_project_cache_dir` | Cache directory | `~/abu/data/cache` |
| `g_project_rom_data_dir` | Internal default data directory | `../RomDataBu` |

Sources: [abupy/CoreBu/ABuEnv.py:165-176]()

## Market Configuration

Abu supports multiple financial markets and data sources, which are configured through the environment settings.

### Market Source Types

The `EMarketSourceType` enum defines the data providers available for market data:

```mermaid
classDiagram
    class EMarketSourceType {
        <<enum>>
        E_MARKET_SOURCE_bd: Baidu
        E_MARKET_SOURCE_tx: Tencent
        E_MARKET_SOURCE_nt: NetEase
        E_MARKET_SOURCE_sn_us: Sina (US Market)
        E_MARKET_SOURCE_sn_futures: Sina (Domestic Futures)
        E_MARKET_SOURCE_sn_futures_gb: Sina (Global Futures)
        E_MARKET_SOURCE_hb_tc: Huobi (Cryptocurrency)
    }
```

Sources: [abupy/CoreBu/ABuEnv.py:206-226]()

### Market Target Types

The `EMarketTargetType` enum defines the markets that Abu can target:

```mermaid
classDiagram
    class EMarketTargetType {
        <<enum>>
        E_MARKET_TARGET_US: US Stock Market
        E_MARKET_TARGET_CN: China A-Shares
        E_MARKET_TARGET_HK: Hong Kong Stock Market
        E_MARKET_TARGET_FUTURES_CN: Chinese Futures
        E_MARKET_TARGET_FUTURES_GLOBAL: Global Futures
        E_MARKET_TARGET_OPTIONS_US: US Options
        E_MARKET_TARGET_TC: Cryptocurrency
    }
```

Sources: [abupy/CoreBu/ABuEnv.py:236-257]()

### Market Sub-Types (Exchanges)

The `EMarketSubType` enum defines the exchanges or sub-markets:

| Category | Exchange Types |
|----------|----------------|
| US Market | NYSE, NASDAQ, PINK, OTCMKTS, AMEX, PREIPO |
| China Market | SH (Shanghai), SZ (Shenzhen) |
| Hong Kong | HK |
| Futures | DCE, ZZCE, SHFE (China), LME, CBOT, NYMEX (Global) |
| Cryptocurrency | COIN |

Sources: [abupy/CoreBu/ABuEnv.py:260-302]()

### Market Data Configuration

```mermaid
flowchart TD
    A["g_market_source"] --> B["Data Source Selection"]
    B -->|"E_MARKET_SOURCE_bd"| C["Baidu Data"]
    B -->|"E_MARKET_SOURCE_tx"| D["Tencent Data"] 
    B -->|"E_MARKET_SOURCE_nt"| E["NetEase Data"]
    B -->|"Other Sources"| F["Other providers"]
    
    G["g_market_target"] --> H["Market Selection"]
    H -->|"E_MARKET_TARGET_US"| I["US Market"]
    H -->|"E_MARKET_TARGET_CN"| J["China Market"]
    H -->|"E_MARKET_TARGET_HK"| K["Hong Kong Market"]
    H -->|"Other Markets"| L["Other markets"]
    
    M["g_data_fetch_mode"] --> N["Data Fetching Strategy"]
    N -->|"E_DATA_FETCH_NORMAL"| O["Try local, fallback to network"]
    N -->|"E_DATA_FETCH_FORCE_LOCAL"| P["Local only"]
    N -->|"E_DATA_FETCH_FORCE_NET"| Q["Network only"]
```

Sources: [abupy/CoreBu/ABuEnv.py:229-350]()

## Data Cache Configuration

Abu provides options for how data is cached and stored:

### Cache Types

The `EDataCacheType` enum defines the available caching mechanisms:

```mermaid
classDiagram
    class EDataCacheType {
        <<enum>>
        E_DATA_CACHE_HDF5: Fast read/write but space-intensive
        E_DATA_CACHE_CSV: Slower but more space-efficient
        E_DATA_CACHE_MONGODB: Suitable for distributed systems
    }
```

Sources: [abupy/CoreBu/ABuEnv.py:415-426]()

By default, Abu uses CSV for data storage because it's more compatible across different operating systems and Python versions:

```
g_data_cache_type = EDataCacheType.E_DATA_CACHE_CSV
```

Sources: [abupy/CoreBu/ABuEnv.py:428-431]()

## Example Environment

Abu provides an example environment for testing and educational purposes. This environment uses a set of pre-packaged data located in the `RomDataBu/csv` directory.

### Example Environment Control Functions

| Function | Purpose |
|----------|---------|
| `enable_example_env_ipython()` | Enables example mode, using only local pre-packaged data |
| `disable_example_env_ipython()` | Disables example mode, returning to normal data fetching |

The example environment is particularly useful for:
- Learning how to use the system without requiring internet access
- Ensuring consistent results across different environments
- Following examples from the Abu documentation

Sources: [abupy/CoreBu/ABuEnv.py:353-412]()

## Feature Controls

Abu provides several feature toggles that can be enabled or disabled:

### Machine Learning and Feature Engineering

| Variable | Purpose | Default |
|----------|---------|---------|
| `g_enable_ml_feature` | Enable machine learning feature collection | `False` |
| `g_enable_take_kl_snapshot` | Take K-line snapshots before buy orders | `False` |
| `g_enable_train_test_split` | Split stock data into training/testing sets | `False` |
| `g_enable_last_split_test` | Use the last test set for stock selection | `False` |
| `g_enable_last_split_train` | Use the last training set for stock selection | `False` |
| `g_split_tt_n_folds` | Number of folds for training/testing split | `10` |

Sources: [abupy/CoreBu/ABuEnv.py:438-456]()

### Umpire System Controls

The Umpire system in Abu acts as a "referee" that can block trades based on certain criteria. Various aspects can be enabled/disabled:

| Variable | Purpose | Default |
|----------|---------|---------|
| `g_enable_ump_main_deg_block` | Enable main umpire deg blocking | `False` |
| `g_enable_ump_main_jump_block` | Enable main umpire jump blocking | `False` |
| `g_enable_ump_main_price_block` | Enable main umpire price blocking | `False` |
| `g_enable_ump_main_wave_block` | Enable main umpire wave blocking | `False` |
| `g_enable_ump_edge_deg_block` | Enable edge umpire deg blocking | `False` |
| `g_enable_ump_edge_price_block` | Enable edge umpire price blocking | `False` |
| `g_enable_ump_edge_wave_block` | Enable edge umpire wave blocking | `False` |
| `g_enable_ump_edge_full_block` | Enable edge umpire full blocking | `False` |

Sources: [abupy/CoreBu/ABuEnv.py:459-483]()

## Logging and Visualization

Abu configures a comprehensive logging system and visualization defaults:

### Logging Configuration

The `init_logging()` function configures:
- Log file location (`~/abu/log/info.log`)
- Log levels (DEBUG for file, INFO for console)
- Log format (timestamp, filename, line number, level, message)

Sources: [abupy/CoreBu/ABuEnv.py:491-523]()

### Visualization Settings

The `init_plot_set()` function configures visualization defaults:
- Figure size (14 x 7)
- Seaborn context ('notebook')
- Style ('darkgrid')

Sources: [abupy/CoreBu/ABuEnv.py:527-541]()

## Relationship to Other Systems

The Environment Configuration is a foundational component that impacts all other parts of the Abu system:

```mermaid
flowchart TD
    A["Environment Configuration (ABuEnv)"] --> B["Market Data System"]
    A --> C["Strategy Framework"]
    A --> D["Order Management"]
    A --> E["Performance Analysis"]
    A --> F["Machine Learning Components"]
    A --> G["User Interface"]
    
    B --> B1["Data Sources"]
    B --> B2["Cache Mechanisms"]
    
    C --> C1["Buy/Sell Factors"]
    C --> C2["Umpire System"]
    
    E --> E1["Metrics Calculation"]
    E --> E2["Visualization"]
    
    F --> F1["Feature Engineering"]
    F --> F2["Model Training"]
    
    G --> G1["Interactive Backtesting"]
```

Sources: [abupy/CoreBu/ABuEnv.py:1-542]()

## Customizing the Environment

To customize Abu's environment for your needs, you can modify the global variables after importing the system. For example:

```python
# Import Abu
from abupy import AbuEnv

# Change the market target to China A-shares
AbuEnv.g_market_target = AbuEnv.EMarketTargetType.E_MARKET_TARGET_CN

# Change the data source to Tencent
AbuEnv.g_market_source = AbuEnv.EMarketSourceType.E_MARKET_SOURCE_tx

# Use HDF5 for data storage instead of CSV
AbuEnv.g_data_cache_type = AbuEnv.EDataCacheType.E_DATA_CACHE_HDF5

# Enable machine learning features
AbuEnv.g_enable_ml_feature = True
```

For a complete overview of the Core Infrastructure in Abu, which includes Environment Configuration, see the [Core Infrastructure](#2) page.

---

# Page: Parallel Processing Framework

# Parallel Processing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/AlphaBu/ABuPickTimeExecute.py](abupy/AlphaBu/ABuPickTimeExecute.py)
- [abupy/CoreBu/ABuParallel.py](abupy/CoreBu/ABuParallel.py)
- [abupy/MetricsBu/ABuGridSearch.py](abupy/MetricsBu/ABuGridSearch.py)
- [abupy/SimilarBu/ABuSimilar.py](abupy/SimilarBu/ABuSimilar.py)
- [abupy/UmpBu/ABuUmpMainBase.py](abupy/UmpBu/ABuUmpMainBase.py)
- [abupy/UtilBu/ABuProgress.py](abupy/UtilBu/ABuProgress.py)

</details>



## Overview

The Parallel Processing Framework in Abu Quantitative Trading System provides a robust infrastructure for executing computationally intensive tasks across multiple CPU cores. This framework abstracts away platform-specific differences between Windows and macOS, provides uniform interfaces for multi-threading and multi-processing, and includes integrated progress tracking for long-running operations.

The framework is essential for improving the performance of time-consuming operations in quantitative trading, such as backtest simulations, parameter grid searches, and market similarity analysis.

Sources: [abupy/CoreBu/ABuParallel.py:1-125]()

## Architecture

The parallel processing framework is designed to solve several challenges:

1. Platform independence - ensuring consistent behavior across Windows and macOS
2. Progress visualization - providing feedback during long-running operations
3. Resource management - optimizing CPU utilization while avoiding oversubscription
4. Task distribution - efficiently dividing work across processing units

```mermaid
flowchart TD
    A["ABuParallel Module"] --> B["Platform Detection Layer"]
    B --> C1["Windows Implementation"]
    B --> C2["macOS Implementation"]
    
    A --> D["Core Abstractions"]
    D --> D1["Parallel Class"]
    D --> D2["delayed Function"]
    
    A --> E["Helper Functions"]
    E --> E1["run_in_thread()"]
    E --> E2["run_in_subprocess()"]
    
    F["ABuProgress Module"] <--> D
    
    G["Client Systems"] --> A
    G1["Grid Search"] --> G
    G2["Similarity Analysis"] --> G
    G3["UMP Decision System"] --> G
```

Sources: [abupy/CoreBu/ABuParallel.py:10-37]()

## Core Components

### Parallel and delayed Abstractions

The central abstractions in the framework are:

1. `Parallel` class - orchestrates parallel execution of multiple tasks
2. `delayed` function - wraps a function for later execution in parallel

These provide a unified interface regardless of underlying implementation:

```mermaid
classDiagram
    class Parallel {
        +__init__(n_jobs, backend, verbose, etc)
        +__call__(iterable)
    }
    
    class delayed {
        +delayed_function(*args, **kwargs)
    }
    
    class ProcessPoolExecutor {
        +submit(fn, *args, **kwargs)
    }
    
    Parallel --> ProcessPoolExecutor : uses on Windows
    delayed --> Parallel : provides tasks to
```

The framework determines which parallel processing backend to use based on the operating system:

* On Windows, it uses the `ProcessPoolExecutor` from the `concurrent.futures` module
* The macOS implementation optionally can use `joblib` (disabled by default in the public version)

Sources: [abupy/CoreBu/ABuParallel.py:21-98]()

### Helper Functions

Two utility functions provide simplified interfaces for common parallel scenarios:

1. `run_in_thread` - runs a function in a background thread:
   ```python
   thread = run_in_thread(func, *args, **kwargs)
   ```

2. `run_in_subprocess` - runs a function in a separate process:
   ```python
   process = run_in_subprocess(func, *args, **kwargs)
   ```

These functions automatically configure the threads/processes as daemon workers, simplifying common parallel patterns.

Sources: [abupy/CoreBu/ABuParallel.py:101-124]()

## Progress Tracking Integration

A key feature of the framework is its integration with the progress tracking system. The `ABuProgress` and `AbuMulPidProgress` classes provide visual feedback for long-running operations.

```mermaid
flowchart TD
    A["ABuProgress Module"] --> B["AbuProgress"]
    A --> C["AbuMulPidProgress"]
    A --> D["do_clear_output()"]
    
    C --> E["Inter-Process Communication"]
    E --> F["Socket Communication"]
    E --> G["Shared Memory"]
    
    H["ABuParallel"] --> C
    I["Client Code"] --> H
    I --> C
```

The `AbuMulPidProgress` class is specifically designed for displaying progress in multi-process environments:

1. Creates progress UI elements in the main process
2. Uses socket or shared memory for child processes to communicate progress updates
3. Handles process monitoring to clean up UI resources if a process dies

Sources: [abupy/UtilBu/ABuProgress.py:44-323]()

## Usage Examples

### Process Parallelization

The framework is commonly used for CPU-bound tasks such as backtesting multiple trading strategies:

```python
parallel = Parallel(n_jobs=-1)  # Use all available CPU cores
results = parallel(delayed(function)(params) for params in parameter_list)
```

The `n_jobs` parameter controls how many processes to spawn:
- `n_jobs=1`: Sequential execution (useful for debugging)
- `n_jobs=-1`: Use all available CPU cores
- `n_jobs=N`: Use N processes

Sources: [abupy/MetricsBu/ABuGridSearch.py:419-427]()

### Multi-Process Progress Display

For long-running tasks, the framework integrates with progress reporting:

```python
with AbuMulPidProgress(len(factors), 'grid search progress') as progress:
    for epoch, factor in enumerate(factors):
        progress.show(epoch + 1)
        # Process factor...
```

This creates a consistent progress display that works across multiple processes.

Sources: [abupy/MetricsBu/ABuGridSearch.py:138-141](), [abupy/UtilBu/ABuProgress.py:176-183]()

## System Integration Points

The parallel processing framework is utilized by several key components in the Abu system:

### 1. Grid Search for Strategy Optimization

The `ABuGridSearch` module uses parallel processing to test different combinations of trading parameters:

```mermaid
flowchart TD
    A["GridSearch.fit()"] --> B["Split Task Workload"]
    B --> C["Create Multiple Processes"]
    C --> D["grid_search_mul_process()"]
    D --> E["Evaluate Parameter Combinations"]
    E --> F["Collect Results"]
    F --> G["Find Optimal Parameters"]
    
    H["AbuMulPidProgress"] --> C
```

The grid search divides parameter combinations among multiple processes, evaluates them in parallel, and identifies the optimal configuration.

Sources: [abupy/MetricsBu/ABuGridSearch.py:420-427](), [abupy/MetricsBu/ABuGridSearch.py:106-173]()

### 2. Market Similarity Analysis

The `ABuSimilar` module uses parallel processing to analyze similarities between different financial instruments:

```mermaid
flowchart TD
    A["_net_cg_df_create()"] --> B["Split Market Symbols"]
    B --> C["Distribute to Processes"]
    C --> D["_make_symbols_cg_df()"]
    D --> E["Calculate Change Matrices"]
    E --> F["Concatenate Results"]
    
    G["AbuEnvProcess"] --> C
```

This allows efficient calculation of correlation matrices across large numbers of market symbols.

Sources: [abupy/SimilarBu/ABuSimilar.py:247-258]()

### 3. UMP (Umpire) Decision System

The UMP system uses parallel processing for model training and classification:

```mermaid
flowchart TD
    A["AbuUmpMainBase.fit()"] --> B["Split Classification Range"]
    B --> C["Multiple Processes"]
    C --> D["_do_gmm_cluster()"]
    D --> E["GMM Classification"]
    E --> F["Merge Results"]
    
    G["AbuMulPidProgress"] --> D
```

This allows the umpire system to efficiently evaluate multiple GMM (Gaussian Mixture Model) cluster configurations.

Sources: [abupy/UmpBu/ABuUmpMainBase.py:412-425]()

## Performance Considerations

### Optimal Process Count

The framework uses different strategies for determining the optimal number of processes:

1. Default to CPU count: `ABuEnv.g_cpu_cnt`
2. For I/O-bound tasks: Multiple of CPU count (e.g., `g_process_panel_cnt = ABuEnv.g_cpu_cnt * 2`)
3. Task-specific optimizations (e.g., `n_process_kl = 1` for data collection within grid search)

The framework also includes logic to adjust process counts based on workload division:

```python
# Split work into chunks based on process count
process_symbols = split_k_market(g_process_panel_cnt, market_symbols=choice_symbols)
# Use actual chunk count for parallel execution (may be more than initial count)
n_process_pick_stock = len(process_symbols)
```

Sources: [abupy/SimilarBu/ABuSimilar.py:36](), [abupy/MetricsBu/ABuGridSearch.py:132-133](), [abupy/SimilarBu/ABuSimilar.py:245-248]()

### Platform-Specific Optimizations

The framework includes special handling for different platforms:

- Windows vs. macOS process creation
- Use of sockets on macOS vs. shared memory on Windows for inter-process communication
- Fallback to single-process mode for certain scenarios (e.g., network data fetching)

```python
# Example: Platform-specific socket file path creation
if ABuEnv.g_is_mac_os:
    # bsd socket
    g_socket_fn = '{}_{}_{}'.format(K_SOCKET_FN_BASE, os.getpid(), tt)
else:
    # windows global shared memory
    g_socket_fn = 'ABU_PROGRESS_{}_{}'.format(os.getpid(), tt)
```

Sources: [abupy/UtilBu/ABuProgress.py:113-121](), [abupy/MetricsBu/ABuGridSearch.py:406-411]()

## Conclusion

The Abu Parallel Processing Framework provides a robust foundation for performance-critical operations in the trading system. By abstracting away platform differences and providing integrated progress reporting, it enables efficient execution of computationally intensive tasks across multiple CPU cores.

This framework is particularly valuable for:
- Strategy parameter optimization through grid search
- Market correlation and similarity analysis
- Machine learning model training and evaluation

The consistent interface simplifies parallel programming while handling the complexities of cross-platform execution and process communication.

---

# Page: Progress Tracking and Reporting

# Progress Tracking and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/MetricsBu/ABuGridSearch.py](abupy/MetricsBu/ABuGridSearch.py)
- [abupy/SimilarBu/ABuSimilar.py](abupy/SimilarBu/ABuSimilar.py)
- [abupy/UmpBu/ABuUmpMainBase.py](abupy/UmpBu/ABuUmpMainBase.py)
- [abupy/UtilBu/ABuProgress.py](abupy/UtilBu/ABuProgress.py)

</details>



## Purpose and Scope

The Progress Tracking and Reporting system provides a framework for monitoring, displaying, and managing the progress of long-running operations within the Abu Quantitative Trading System. This module is particularly valuable for operations that involve processing large datasets, performing complex calculations, or executing tasks in parallel across multiple processes.

The system supports progress tracking in both Jupyter Notebook environments and command-line interfaces, with specialized handling for multi-process operations to ensure accurate and responsive progress feedback.

Sources: [abupy/UtilBu/ABuProgress.py:1-5]()

## System Architecture

The Progress Tracking and Reporting system consists of several key components designed to handle different progress tracking scenarios.

```mermaid
classDiagram
    class "do_clear_output()" {
        +clear outputs based on environment
    }
    
    class "UIProgress" {
        +progress_widget
        +text_widget
        +progress_box
        +update()
        +close()
    }
    
    class "AbuMulPidProgress" {
        +total
        +label
        +show_progress
        +display_step
        +init_ui_progress()
        +update_ui_progress()
        +close_ui_progress()
        +show()
    }
    
    class "AbuBlockProgress" {
        +label
        +interval
        +max_step
    }
    
    class "AbuProgress" {
        +_total
        +_progress
        +_label
        +progress: property
        +show()
    }
    
    "UIProgress" -- "AbuMulPidProgress" : uses
    "do_clear_output()" -- "AbuMulPidProgress" : used by
    "do_clear_output()" -- "AbuBlockProgress" : used by
```

### Progress Display Components

- **UIProgress**: Creates widget-based progress displays in Jupyter notebooks
- **AbuMulPidProgress**: Manages progress tracking across multiple processes
- **AbuBlockProgress**: Shows progress during blocking operations
- **AbuProgress**: Provides simple progress tracking in single-process environments

Each component is tailored to specific use cases, allowing developers to select the appropriate progress tracking mechanism based on their requirements.

Sources: [abupy/UtilBu/ABuProgress.py:44-64](), [abupy/UtilBu/ABuProgress.py:176-324](), [abupy/UtilBu/ABuProgress.py:326-365](), [abupy/UtilBu/ABuProgress.py:367-438]()

## Multi-Process Progress Communication

The system includes a sophisticated mechanism for tracking progress across multiple processes, enabling accurate progress reporting for parallel operations.

```mermaid
sequenceDiagram
    participant MainProcess
    participant UIProgressDict as "ui_progress_dict"
    participant ChildProcess1
    participant ChildProcess2
    
    MainProcess->>MainProcess: Start ui_progress_socket_work thread
    MainProcess->>MainProcess: Start check_process_is_dead thread
    
    ChildProcess1->>MainProcess: Send "pid|init" via socket
    MainProcess->>UIProgressDict: Create UIProgress for pid
    
    loop Progress Updates
        ChildProcess1->>MainProcess: Send "pid|progress|text" via socket
        MainProcess->>UIProgressDict: Find UIProgress by pid
        MainProcess->>UIProgressDict: Update progress & text
    end
    
    ChildProcess2->>MainProcess: Send "pid|init" via socket
    MainProcess->>UIProgressDict: Create UIProgress for pid
    
    loop Progress Updates
        ChildProcess2->>MainProcess: Send "pid|progress|text" via socket
        MainProcess->>UIProgressDict: Find UIProgress by pid
        MainProcess->>UIProgressDict: Update progress & text
    end
    
    ChildProcess1->>MainProcess: Send "pid|close" via socket
    MainProcess->>UIProgressDict: Remove UIProgress for pid
    
    ChildProcess2->>MainProcess: Send "pid|close" via socket
    MainProcess->>UIProgressDict: Remove UIProgress for pid
    
    MainProcess->>MainProcess: Periodically check for dead processes
```

### Socket Communication Mechanism

The multi-process progress tracking uses a socket-based communication system:

1. The main process initiates socket listeners in a background thread
2. Each child process communicates its progress via socket messages
3. The main process manages progress UI elements based on messages from child processes
4. A periodic check ensures cleanup of progress displays for terminated processes

This architecture ensures that progress information is accurately aggregated and displayed, even when tasks are distributed across multiple processes.

Sources: [abupy/UtilBu/ABuProgress.py:65-173](), [abupy/UtilBu/ABuProgress.py:199-239]()

## Context Manager Pattern

All progress tracking classes implement the context manager pattern, enabling clean and concise usage in code:

```mermaid
flowchart TB
    A["with AbuProgress(...) as progress:"]
    B["__enter__() - Initialize progress"]
    C["User code block - Call progress.show()"]
    D["__exit__() - Clean up progress display"]
    
    A --> B
    B --> C
    C --> D
```

This pattern ensures proper initialization and cleanup of progress tracking resources, preventing resource leaks and display artifacts.

### Key Context Manager Implementations

- **AbuMulPidProgress**: Sets up display steps based on total items and initializes UI components
- **AbuBlockProgress**: Creates a subprocess for animated progress display
- **AbuProgress**: Initializes progress state for simple progress tracking

Sources: [abupy/UtilBu/ABuProgress.py:259-283](), [abupy/UtilBu/ABuProgress.py:340-357](), [abupy/UtilBu/ABuProgress.py:388-394]()

## Progress Display Adaptation

The Progress Tracking and Reporting system automatically adapts its behavior based on the execution environment and task characteristics.

```mermaid
flowchart TD
    A["Environment Detection"]
    A1["IPython/Jupyter?"]
    A2["Operating System?"]
    
    B["Task Analysis"]
    B1["Total items count"]
    B2["Multi-process?"]
    
    C["Progress Display Selection"]
    C1["Widget progress bar (IPython)"]
    C2["Text progress (console)"]
    C3["Multi-process progress"]
    
    A --> A1
    A --> A2
    B --> B1
    B --> B2
    
    A1 --> C
    A2 --> C
    B1 --> C
    B2 --> C
    
    C --> C1
    C --> C2
    C --> C3
```

### Environment-Aware Display

The system detects the execution environment (Jupyter notebook vs. command line) and adjusts its display accordingly:

- In Jupyter notebooks, it uses IPython widgets for interactive progress bars
- In command-line environments, it uses text-based progress indicators
- For different operating systems, it adapts methods for clearing output

Additionally, the system automatically adjusts display frequency based on the total number of items being processed, ensuring responsive feedback without overwhelming the interface.

Sources: [abupy/UtilBu/ABuProgress.py:29-41](), [abupy/UtilBu/ABuProgress.py:264-281]()

## Integration with Core System Components

The Progress Tracking and Reporting system is integrated with various core components of the Abu Quantitative Trading System.

```mermaid
flowchart LR
    A["ABuProgress System"]
    
    B1["Grid Search"]
    B2["Similarity Analysis"]
    B3["Umpire Decision System"]
    
    A --> B1
    A --> B2
    A --> B3
    
    subgraph "Grid Search Operations"
    C1["Parameter Combinations"]
    C2["Parallel Backtests"]
    C3["Performance Evaluation"]
    end
    
    subgraph "Similarity Analysis"
    D1["Feature Extraction"]
    D2["Correlation Calculations"]
    D3["Market Data Collection"]
    end
    
    subgraph "Umpire Decisions"
    E1["GMM Clustering"]
    E2["Parameter Optimization"]
    E3["Trade Classification"]
    end
    
    B1 --> C1
    B1 --> C2
    B1 --> C3
    
    B2 --> D1
    B2 --> D2
    B2 --> D3
    
    B3 --> E1
    B3 --> E2
    B3 --> E3
```

### Key Integration Points

1. **Grid Search Operations**: Uses `AbuMulPidProgress` to track progress across multiple parameter combinations during strategy optimization
2. **Similarity Analysis**: Tracks progress during market data collection and correlation calculations when identifying similar securities
3. **Umpire Decision System**: Displays progress during GMM clustering operations and parameter optimization for trade classification

Sources: [abupy/MetricsBu/ABuGridSearch.py:138-171](), [abupy/SimilarBu/ABuSimilar.py:241-258](), [abupy/UmpBu/ABuUmpMainBase.py:68-173]()

## Usage Patterns

### Basic Single-Process Progress

For tracking progress in single-process operations:

```python
# For simple progress tracking
with AbuProgress(total_items, 0, 'Processing items') as progress:
    for i in range(total_items):
        # Do work
        progress.show(i + 1)
```

### Multi-Process Progress Tracking

For operations distributed across multiple processes:

```python
# For multi-process progress tracking
with AbuMulPidProgress(len(items), 'Processing items') as progress:
    for i, item in enumerate(items):
        # Process item
        progress.show(i + 1)
```

### Blocking Operations Progress

For tracking progress during blocking operations:

```python
# For progress during blocking operations
with AbuBlockProgress('Loading data', interval=0.5):
    # Perform blocking operation
    load_large_dataset()
```

Sources: [abupy/UtilBu/ABuProgress.py:284-307](), [abupy/UtilBu/ABuProgress.py:412-437](), [abupy/UtilBu/ABuProgress.py:358-364]()

## Progress Calculation and Display Optimization

The Progress Tracking and Reporting system includes intelligent optimization for display frequency and progress calculation.

### Display Step Calculation

For large dataset processing, the system automatically calculates appropriate display steps to maintain responsiveness:

- For datasets >= 5000 items: Update every 50 items
- For datasets >= 3000 items: Update every 30 items
- For datasets >= 2000 items: Update every 20 items
- Progressively smaller update intervals for smaller datasets

This approach ensures that progress feedback remains responsive without causing excessive UI updates that might slow down processing.

Sources: [abupy/UtilBu/ABuProgress.py:264-281]()

### Process Monitoring and Cleanup

For multi-process operations, the system includes mechanisms to detect and clean up resources for terminated processes:

1. A background thread periodically checks process status
2. Resources for terminated processes are automatically released
3. Progress displays for completed processes are removed from the UI

This ensures that the system maintains accurate progress information and prevents resource leaks during long-running parallel operations.

Sources: [abupy/UtilBu/ABuProgress.py:127-153]()

## Conclusion

The Progress Tracking and Reporting system provides a robust framework for monitoring and displaying progress information throughout the Abu Quantitative Trading System. With support for both single-process and multi-process operations, and automatic adaptation to different execution environments, it ensures that users receive accurate and responsive progress feedback during long-running operations.

By implementing the context manager pattern and providing intuitive interfaces, the system simplifies the integration of progress tracking into various system components, enhancing the overall user experience during resource-intensive tasks like backtesting, optimization, and data analysis.

---

# Page: Market Data System

# Market Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [abupy/FactorBuyBu/ABuFactorBuyWD.py](abupy/FactorBuyBu/ABuFactorBuyWD.py)
- [abupy/FactorSellBu/ABuFactorSellNDay.py](abupy/FactorSellBu/ABuFactorSellNDay.py)
- [abupy/MarketBu/ABuDataFeed.py](abupy/MarketBu/ABuDataFeed.py)
- [abupy/MarketBu/ABuMarket.py](abupy/MarketBu/ABuMarket.py)
- [abupy/MarketBu/ABuSymbolPd.py](abupy/MarketBu/ABuSymbolPd.py)
- [abupy/MarketBu/__init__.py](abupy/MarketBu/__init__.py)
- [abupy/TradeBu/ABuBenchmark.py](abupy/TradeBu/ABuBenchmark.py)
- [abupy/__init__.py](abupy/__init__.py)

</details>



## Purpose and Scope

The Market Data System is a foundational component of the Abu Quantitative Trading System that provides unified access to financial market data across different markets, including US stocks, Chinese A-shares, Hong Kong stocks, futures, and cryptocurrencies. This document explains the architecture, components, and usage of the Market Data System, which serves as the data backbone for trading strategies, analysis, and backtesting functions.

For information about how financial symbols are represented, see [Symbol Representation](#3.1). For details on caching mechanisms, see [Data Acquisition and Caching](#3.2).

## System Overview

The Market Data System abstracts the complexities of fetching, processing, and storing financial time series data from multiple sources. It provides a standardized interface that shields other system components from the underlying data source implementation details.

```mermaid
flowchart TD
    A["External Modules"] -->|"make_kl_df()" or "get_price()"| B["ABuSymbolPd"]
    
    B -->|"Validate Symbol"| C["ABuSymbol"]
    B -->|"Request Data"| D["Data Sources"]
    B -->|"Cache Results"| E["ABuDataCache"]
    
    D -->|"BD API"| F1["Baidu Data"]
    D -->|"TX API"| F2["Tencent Data"]
    D -->|"NT API"| F3["NetEase Data"]
    D -->|"SN API"| F4["Sina Data"]
    D -->|"HB API"| F5["HuoBi Data"]
    
    B --> G["Data Processing"]
    G -->|"Clean Data"| G1["Handle Missing Values"]
    G -->|"Calculate Metrics"| G2["Add ATR Indicators"]
    G -->|"Align Dates"| G3["Benchmark Alignment"]
    
    H["ABuBenchmark"] -->|"Define Time Range"| B
```

Sources: [abupy/MarketBu/ABuSymbolPd.py:1-423](), [abupy/MarketBu/ABuDataFeed.py:1-443](), [abupy/MarketBu/__init__.py:1-45]()

## Key Components

### Data Interface (ABuSymbolPd)

The `ABuSymbolPd` module serves as the main interface for the Market Data System. All other modules that need market data should use `ABuSymbolPd` instead of directly accessing internal data source modules.

Key functions:

- `make_kl_df()`: The primary function to fetch K-line data for a symbol
- `get_price()`: Simplified interface that returns only closing prices
- `_make_kl_df()`: Internal function that handles the actual data acquisition and processing
- `kl_df_dict_parallel()`: Function for parallel data fetching of multiple symbols

```mermaid
classDiagram
    class ABuSymbolPd {
        +make_kl_df(symbol, data_mode, n_folds, start, end, benchmark)
        +get_price(symbol, start_date, end_date)
        +kl_df_dict_parallel(symbols, data_mode, n_folds, start, end, benchmark)
        -_make_kl_df(symbol, data_mode, n_folds, start, end, benchmark, save)
        -_benchmark(df, benchmark, symbol)
        +calc_atr(kline_df)
    }
    
    class Consumers {
        Strategy Components
        Backtest Engine
        Analysis Tools
    }
    
    Consumers --> ABuSymbolPd: Uses
```

Sources: [abupy/MarketBu/ABuSymbolPd.py:37-143](), [abupy/MarketBu/ABuSymbolPd.py:245-308]()

### Data Sources (ABuDataFeed)

The `ABuDataFeed` module contains implementations of various data sources. Each data source implements a standardized interface and handles the specifics of communicating with different financial data providers.

Key data sources:

- `BDApi`: Baidu data for stocks (US, CN, HK)
- `TXApi`: Tencent data for stocks
- `NTApi`: NetEase data for stocks
- `SNUSApi`: Sina data for US stocks
- `SNFuturesApi`: Sina data for Chinese futures
- `SNFuturesGBApi`: Sina data for global futures
- `HBApi`: Cryptocurrency data

All data sources inherit from base market classes and implement a common interface:

```mermaid
classDiagram
    class BaseMarket {
        <<abstract>>
        +kline(n_folds, start, end)
        +minute(n_fold)
    }
    
    class StockBaseMarket {
        +_fix_kline_pd()
    }
    
    class FuturesBaseMarket {
        +_fix_kline_pd()
    }
    
    class TCBaseMarket {
        +_fix_kline_pd()
    }
    
    class SupportMixin {
        +support_market()
    }
    
    BaseMarket <|-- StockBaseMarket
    BaseMarket <|-- FuturesBaseMarket
    BaseMarket <|-- TCBaseMarket
    
    StockBaseMarket <|-- BDApi
    SupportMixin <|-- BDApi
    
    StockBaseMarket <|-- TXApi
    SupportMixin <|-- TXApi
    
    StockBaseMarket <|-- NTApi
    SupportMixin <|-- NTApi
    
    StockBaseMarket <|-- SNUSApi
    SupportMixin <|-- SNUSApi
    
    FuturesBaseMarket <|-- SNFuturesApi
    SupportMixin <|-- SNFuturesApi
    
    FuturesBaseMarket <|-- SNFuturesGBApi
    SupportMixin <|-- SNFuturesGBApi
    
    TCBaseMarket <|-- HBApi
    SupportMixin <|-- HBApi
```

Sources: [abupy/MarketBu/ABuDataFeed.py:85-442]()

### Market Operations (ABuMarket)

The `ABuMarket` module provides utilities for working with market symbols, including:

- Symbol selection and filtering
- Market splitting for parallel processing
- Training/testing data set splitting for model development

Key functions:

- `all_symbol()`: Returns all available symbols for a specific market
- `choice_symbols()`: Randomly selects a subset of symbols from a market
- `split_k_market()`: Splits a market into multiple subsets for parallel processing
- `market_train_test_split()`: Divides market symbols into training and testing sets

Sources: [abupy/MarketBu/ABuMarket.py:74-290]()

### Benchmark System (ABuBenchmark)

The benchmark system provides market indices as reference points for strategy performance comparison. It also enforces time range constraints and ensures consistent data alignment across symbols.

```mermaid
classDiagram
    class AbuBenchmark {
        +benchmark
        +start
        +end
        +n_folds
        +kl_pd
        +__init__(benchmark, start, end, n_folds)
    }
    
    AbuBenchmark --> ABuSymbolPd: Uses make_kl_df
```

Sources: [abupy/TradeBu/ABuBenchmark.py:22-84]()

## Data Flow Process

### Data Acquisition Flow

The following diagram illustrates the sequence of operations when requesting market data:

```mermaid
sequenceDiagram
    participant Strategy as "Strategy Component"
    participant SymbolPd as "ABuSymbolPd"
    participant Symbol as "ABuSymbol"
    participant DataFeed as "ABuDataFeed"
    participant Cache as "ABuDataCache"
    
    Strategy->>SymbolPd: make_kl_df("usTSLA")
    SymbolPd->>Symbol: code_to_symbol("usTSLA")
    Symbol-->>SymbolPd: Symbol object (US, TSLA)
    
    alt Data exists in cache
        SymbolPd->>Cache: Check cache
        Cache-->>SymbolPd: Return cached data
    else Data not in cache
        SymbolPd->>DataFeed: Request data via API
        DataFeed-->>SymbolPd: Raw market data
        SymbolPd->>SymbolPd: Process data (calc_atr, etc.)
        SymbolPd->>Cache: Save to cache
    end
    
    SymbolPd-->>Strategy: Processed DataFrame
```

Sources: [abupy/MarketBu/ABuSymbolPd.py:108-141](), [abupy/MarketBu/ABuSymbolPd.py:245-308]()

### Data Processing and Transformation

Once raw data is acquired from a data source, the Market Data System processes it to ensure consistency:

1. Time range filtering based on start/end parameters
2. Alignment with benchmark time series if provided
3. Handling of missing values and duplicates
4. Calculation of technical indicators like ATR
5. Assignment of sequential key values for each bar

```python
# Example of data processing in _benchmark function
def _benchmark(df, benchmark, symbol):
    """
    Aligns market data with benchmark time series
    """
    # Find intersection of df and benchmark indices
    kl_pd = df.loc[benchmark.kl_pd.index]
    
    # Handle missing values
    kl_pd.volume.fillna(value=0, inplace=True)
    kl_pd.p_change.fillna(value=0, inplace=True)
    kl_pd.close.fillna(method='pad', inplace=True)
    
    # Use close to fill other price columns
    kl_pd.open.fillna(value=kl_pd.close, inplace=True)
    kl_pd.high.fillna(value=kl_pd.close, inplace=True)
    kl_pd.low.fillna(value=kl_pd.close, inplace=True)
    
    # Recalculate date columns
    kl_pd['date'] = [int(ts.date().strftime("%Y%m%d")) for ts in kl_pd.index]
    
    return kl_pd
```

Sources: [abupy/MarketBu/ABuSymbolPd.py:38-105]()

## Parallel Data Acquisition

The Market Data System supports parallel processing to efficiently fetch data for multiple symbols simultaneously. This is implemented through the `kl_df_dict_parallel` function which can use either threads or processes.

```mermaid
flowchart TB
    A["kl_df_dict_parallel(symbols)"] --> B["Split symbols into subgroups"]
    B --> C{"Select parallelization method"}
    
    C -->|"process"| D1["Parallel with ProcessPoolExecutor"]
    C -->|"thread"| D2["Parallel with ThreadPoolExecutor"]
    C -->|"main"| D3["Single-threaded processing"]
    
    D1 --> E["Collect results"]
    D2 --> E
    D3 --> E
    
    E --> F{"save=True?"}
    F -->|"Yes"| G["Batch save to storage"]
    F -->|"No"| H["Return data without saving"]
    G --> H
```

The parallel processing approach is particularly useful when:
- Processing a large number of symbols
- Performing market-wide analysis or screening
- Building panel data for cross-sectional analysis

Sources: [abupy/MarketBu/ABuSymbolPd.py:144-242]()

## Data Structure and Format

The Market Data System standardizes all financial time series into a consistent pandas DataFrame structure with the following columns:

| Column | Description |
|--------|-------------|
| date | Trading date in YYYYMMDD format |
| open | Opening price |
| high | Highest price during the period |
| low | Lowest price during the period |
| close | Closing price |
| volume | Trading volume |
| pre_close | Previous day's closing price |
| p_change | Percentage change from previous day |
| key | Sequential identifier for each bar |
| atr14 | 14-day Average True Range |
| atr21 | 21-day Average True Range |
| date_week | Day of week |

Sources: [abupy/MarketBu/ABuSymbolPd.py:370-386]()

## Integration with Trading Strategies

The Market Data System is directly integrated with trading strategies through factor components. Buy and sell factors consume the market data to generate trading signals:

```mermaid
flowchart LR
    A["ABuSymbolPd.make_kl_df()"] --> B["kl_pd DataFrame"]
    
    B --> C1["ABuFactorBuyBase subclasses"]
    B --> C2["ABuFactorSellBase subclasses"]
    
    C1 --> D1["fit_day() method"]
    C2 --> D2["fit_day() method"]
    
    D1 --> E1["buy_signal = True/False"]
    D2 --> E2["sell_signal = True/False"]
```

Examples of strategies using market data:

1. **N-Day Sell Strategy** (ABuFactorSellNDay): Sells a position after holding for N days
2. **Day Win Rate Buy Strategy** (ABuFactorBuyWD): Buys based on historical win rates for specific days of the week

Sources: [abupy/FactorSellBu/ABuFactorSellNDay.py:1-41](), [abupy/FactorBuyBu/ABuFactorBuyWD.py:1-109]()

## Usage Examples

### Basic Usage

```python
# Import the module
from abupy import ABuSymbolPd

# Get data for a US stock
tsla_df = ABuSymbolPd.make_kl_df('usTSLA', n_folds=2)

# Get data for a Chinese stock with date range
sz_df = ABuSymbolPd.make_kl_df('sz000001', start='2018-01-01', end='2019-01-01')

# Get only price data
aapl_price = ABuSymbolPd.get_price('usAAPL', start_date='2019-01-01', end_date='2020-01-01')
```

### Using Benchmarks

```python
from abupy import AbuBenchmark, ABuSymbolPd

# Create a benchmark (NASDAQ by default for US market)
benchmark = AbuBenchmark(start='2018-01-01', end='2019-01-01')

# Get data aligned with benchmark
aligned_df = ABuSymbolPd.make_kl_df('usTSLA', benchmark=benchmark)
```

### Parallel Data Acquisition

```python
from abupy import ABuSymbolPd

# Define a list of symbols
symbols = ['usTSLA', 'usAAPL', 'usGOOG', 'usAMZN']

# Get data for all symbols in parallel
df_dict = ABuSymbolPd.kl_df_dict_parallel(symbols, n_folds=2, 
                                         start='2018-01-01', 
                                         end='2019-01-01',
                                         how='thread')
```

## Summary

The Market Data System provides a robust foundation for the Abu Quantitative Trading System by:

1. Abstracting away the complexities of different data sources
2. Standardizing market data into a consistent format
3. Handling data cleaning, alignment, and enrichment
4. Supporting parallel processing for efficiency
5. Integrating seamlessly with trading strategies

This architecture allows users to focus on developing trading strategies rather than dealing with the intricacies of data acquisition and processing.

Sources: [abupy/MarketBu/ABuSymbolPd.py:1-423](), [abupy/MarketBu/ABuDataFeed.py:1-443](), [abupy/MarketBu/ABuMarket.py:1-446](), [abupy/TradeBu/ABuBenchmark.py:1-115]()

---

# Page: Symbol Representation

# Symbol Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/MarketBu/ABuDataFeed.py](abupy/MarketBu/ABuDataFeed.py)
- [abupy/MarketBu/ABuMarket.py](abupy/MarketBu/ABuMarket.py)
- [abupy/MarketBu/ABuSymbol.py](abupy/MarketBu/ABuSymbol.py)
- [abupy/MarketBu/__init__.py](abupy/MarketBu/__init__.py)
- [abupy/TradeBu/ABuBenchmark.py](abupy/TradeBu/ABuBenchmark.py)
- [abupy/__init__.py](abupy/__init__.py)
- [python/c10.py](python/c10.py)

</details>



## Purpose and Scope

This document explains how financial symbols are represented in the Abu Quantitative Trading System. The Symbol representation system provides a unified framework for handling various financial instruments across different markets (US, China, Hong Kong, futures, cryptocurrency), enabling consistent data retrieval, analysis, and trading operations.

For data acquisition based on symbols, see [Data Acquisition and Caching](#3.2).

Sources: [abupy/MarketBu/ABuSymbol.py:260-372](), [abupy/MarketBu/__init__.py:7-8]()

## Overview

The Abu system uses a centralized approach to represent all tradable symbols through the `Symbol` class. This abstraction allows the system to work with different financial markets seamlessly while maintaining market-specific characteristics.

### Symbol Class Hierarchy

```mermaid
classDiagram
    class Symbol {
        +market: EMarketTargetType
        +sub_market: EMarketSubType
        +symbol_code: str
        +source: None
        +__str__()
        +value()
        +is_a_stock()
        +is_us_stock()
        +is_hk_stock()
        +is_index()
        +is_futures()
        +is_tc()
    }
    
    class IndexSymbol {
        +DJI: Symbol
        +IXIC: Symbol
        +INX: Symbol
        +SH: Symbol
        +SZ: Symbol
        +Growth: Symbol
        +SH300: Symbol
        +HSI: Symbol
        +HSCEI: Symbol
        +HSCCI: Symbol
        +BM_FUTURES_CN: Symbol
        +BM_FUTURES_GB: Symbol
        +TC_INX: Symbol
    }
    
    IndexSymbol --> Symbol : contains
```

Sources: [abupy/MarketBu/ABuSymbol.py:260-372](), [abupy/MarketBu/ABuSymbol.py:374-406]()

## Symbol Class

The `Symbol` class serves as the unified representation for all financial instruments across various markets. It encapsulates the following key attributes:

1. `market`: Represents the target market (US, China, Hong Kong, futures, cryptocurrency)
2. `sub_market`: Represents the specific exchange or submarket (NYSE, NASDAQ, SH, SZ, etc.)
3. `symbol_code`: The actual symbol or ticker code without market prefix

```python
class Symbol(object):
    """统一所有市场的symbol，统一对外接口对象"""
    
    def __init__(self, market, sub_market, symbol_code):
        """
        :param market: EMarketTargetType enum对象
        :param sub_market: EMarketSubType enum对象
        :param symbol_code: str对象，不包含市场信息的code
        """
        if isinstance(market, EMarketTargetType) and isinstance(sub_market, EMarketSubType):
            self.market = market
            self.sub_market = sub_market
            self.symbol_code = symbol_code
            self.source = None
        else:
            raise TypeError('market type error')
```

Sources: [abupy/MarketBu/ABuSymbol.py:260-287]()

### Symbol Identification Methods

The `Symbol` class provides various methods to identify the market type:

```python
def is_a_stock(self):
    """判定是否a股symbol"""
    return self.market == EMarketTargetType.E_MARKET_TARGET_CN

def is_us_stock(self):
    """判定是否美股 symbol"""
    return self.market == EMarketTargetType.E_MARKET_TARGET_US

def is_hk_stock(self):
    """判定是否港股 symbol"""
    return self.market == EMarketTargetType.E_MARKET_TARGET_HK

def is_index(self):
    """判定是否大盘"""
    return self.is_us_index() or self.is_hk_index() or self.is_a_index()

def is_futures(self):
    """判定是否期货symbol"""
    return self.market == EMarketTargetType.E_MARKET_TARGET_FUTURES_CN \
        or self.market == EMarketTargetType.E_MARKET_TARGET_FUTURES_GLOBAL

def is_tc(self):
    """判定是否电子货币symbol"""
    return self.market == EMarketTargetType.E_MARKET_TARGET_TC
```

Sources: [abupy/MarketBu/ABuSymbol.py:312-371]()

### Symbol Value Representation

The `value` method provides the string representation of a symbol in a format suitable for data retrieval and other operations:

```python
@LazyFunc
def value(self):
    """不同市场返回ABuSymbolPd.make_kl_df使用的symbol LazyFunc"""
    if self.market == EMarketTargetType.E_MARKET_TARGET_HK or self.market == EMarketTargetType.E_MARKET_TARGET_US:
        # hk,us eg: usTSLA, hk00836
        return '{}{}'.format(self.market.value, self.symbol_code)
    elif self.market == EMarketTargetType.E_MARKET_TARGET_CN:
        # cn eg: sh000001
        return '{}{}'.format(self.sub_market.value, self.symbol_code)
    # 其它市场直接返回symbol_code
    return self.symbol_code
```

Sources: [abupy/MarketBu/ABuSymbol.py:299-310]()

## Market Types

The Abu system defines different market types through enumerations:

1. **EMarketTargetType**: Defines the target markets
   - E_MARKET_TARGET_US: US markets
   - E_MARKET_TARGET_CN: China markets
   - E_MARKET_TARGET_HK: Hong Kong markets
   - E_MARKET_TARGET_FUTURES_CN: China futures
   - E_MARKET_TARGET_FUTURES_GLOBAL: Global futures
   - E_MARKET_TARGET_TC: Cryptocurrency

2. **EMarketSubType**: Defines submarkets/exchanges
   - US_N: NYSE
   - US_OQ: NASDAQ
   - US_AMEX, US_PINK, US_OTC, US_PREIPO: Other US exchanges
   - SH: Shanghai
   - SZ: Shenzhen
   - HK: Hong Kong
   - Various futures exchanges
   - COIN: Cryptocurrency exchange

```mermaid
graph TD
    A["Market Hierarchy"] --> B["E_MARKET_TARGET_US"]
    A --> C["E_MARKET_TARGET_CN"]
    A --> D["E_MARKET_TARGET_HK"]
    A --> E["E_MARKET_TARGET_FUTURES_CN"]
    A --> F["E_MARKET_TARGET_FUTURES_GLOBAL"]
    A --> G["E_MARKET_TARGET_TC"]
    
    B --> B1["US_N (NYSE)"]
    B --> B2["US_OQ (NASDAQ)"]
    B --> B3["US_AMEX"]
    B --> B4["US_PINK"]
    B --> B5["US_OTC"]
    B --> B6["US_PREIPO"]
    
    C --> C1["SH (Shanghai)"]
    C --> C2["SZ (Shenzhen)"]
    
    D --> D1["HK (Hong Kong)"]
    
    E --> E1["SHFE"]
    E --> E2["DCE"]
    E --> E3["CZCE"]
    E --> E4["CFFEX"]
    
    F --> F1["NYMEX"]
    F --> F2["CBOT"]
    F --> F3["COMEX"]
    F --> F4["LME"]
    
    G --> G1["COIN"]
```

Sources: [abupy/MarketBu/ABuSymbol.py:13-14]()

## Symbol Conversion and Creation

### Code to Symbol Conversion

The `code_to_symbol` function is a central utility for converting various string representations of symbols to `Symbol` objects. It handles:

1. Identifying market information from prefixes (e.g., 'us', 'sh', 'sz')
2. Extracting the symbol code
3. Creating and returning the appropriate `Symbol` object

```mermaid
flowchart TD
    A["Input code"] --> B{"Is code already\na Symbol object?"}
    B -- Yes --> C["Return code directly"]
    B -- No --> D{"Is input a string?"}
    D -- No --> E["Error: code must be string"]
    D -- Yes --> F{"Check for market prefix\n(sh, sz, us, hk, etc.)"}
    
    F -- "Has prefix (sh, sz)" --> G["A-share market\nExtract sub_market and code"]
    F -- "Has prefix (hk)" --> H["Hong Kong market\nExtract code"]
    F -- "Has prefix (us)" --> I["US market\nQuery sub_market"]
    F -- "No clear prefix" --> J{"Check if digit-only\nor pattern matches"}
    
    J -- "6 digits" --> K["Query A-share sub_market"]
    J -- "5 digits" --> L["HK market"]
    J -- "Alphabetic\n(index match)" --> M["HK index"]
    J -- "Alphabetic\n(coin match)" --> N["Cryptocurrency market"]
    J -- "Alphabetic\n(futures match)" --> O["Global futures market"]
    J -- "Alphabetic\n(US stock/index)" --> P["US market\nQuery sub_market"]
    J -- "Alpha+digits\n(CN futures)" --> Q["CN futures market"]
    
    G --> R["Create Symbol object"]
    H --> R
    I --> R
    K --> R
    L --> R
    M --> R
    N --> R
    O --> R
    P --> R
    Q --> R
    
    R --> S["Return Symbol"]
```

Sources: [abupy/MarketBu/ABuSymbol.py:19-115]()

### Index Symbol Definition

The `IndexSymbol` class provides predefined `Symbol` objects for major market indices:

1. US market indices: DJI, IXIC, INX
2. China market indices: SH, SZ, Growth, SH300
3. Hong Kong market indices: HSI, HSCEI, HSCCI
4. Benchmark symbols for futures and cryptocurrency markets

```python
class IndexSymbol(object):
    """定义IndexSymbol类，设定大盘指数Symbol对象的规范"""

    # 美股大盘DJI Symbol对象
    DJI = Symbol(EMarketTargetType.E_MARKET_TARGET_US, EMarketSubType.US_N, '.DJI')
    # 美股大盘IXIC Symbol对象
    IXIC = Symbol(EMarketTargetType.E_MARKET_TARGET_US, EMarketSubType.US_N, '.IXIC')
    # 美股大盘INX Symbol对象
    INX = Symbol(EMarketTargetType.E_MARKET_TARGET_US, EMarketSubType.US_N, '.INX')

    # a股sh大盘Symbol对象
    SH = Symbol(EMarketTargetType.E_MARKET_TARGET_CN, EMarketSubType.SH, '000001')
    # a股sz大盘Symbol对象
    SZ = Symbol(EMarketTargetType.E_MARKET_TARGET_CN, EMarketSubType.SZ, '399001')
    # a股sz Growth大盘Symbol对象
    Growth = Symbol(EMarketTargetType.E_MARKET_TARGET_CN, EMarketSubType.SZ, '399006')
    # a股sh SH300大盘Symbol对象
    SH300 = Symbol(EMarketTargetType.E_MARKET_TARGET_CN, EMarketSubType.SH, '000300')

    # 港股sh大盘HSI对象
    HSI = Symbol(EMarketTargetType.E_MARKET_TARGET_HK, EMarketSubType.HK, 'HSI')
    # 港股sh大盘HSCEI对象
    HSCEI = Symbol(EMarketTargetType.E_MARKET_TARGET_HK, EMarketSubType.HK, 'HSCEI')
    # 港股sh大盘HSCCI对象
    HSCCI = Symbol(EMarketTargetType.E_MARKET_TARGET_HK, EMarketSubType.HK, 'HSCCI')

    # 国内期货只是使用黄金做为时间标尺，不具备对比大盘作用
    BM_FUTURES_CN = Symbol(EMarketTargetType.E_MARKET_TARGET_FUTURES_CN, EMarketSubType.SHFE, 'AU0')
    # 国际期货只是使用纽约黄金做为时间标尺，不具备对比大盘作用
    BM_FUTURES_GB = Symbol(EMarketTargetType.E_MARKET_TARGET_FUTURES_GLOBAL, EMarketSubType.NYMEX, 'GC')

    # 币类只是使用btc做为时间标尺，不具备对比大盘作用
    TC_INX = Symbol(EMarketTargetType.E_MARKET_TARGET_TC, EMarketSubType.COIN, 'btc')
```

Sources: [abupy/MarketBu/ABuSymbol.py:374-406](), [abupy/TradeBu/ABuBenchmark.py:35-58]()

## Symbol Search and Utility Functions

The Abu system provides comprehensive search functionality for finding symbols based on:
1. Exact symbol code matching
2. Pinyin (Chinese phonetic) matching
3. Fuzzy name matching
4. Pattern matching

The `search_to_symbol_dict` function provides a unified interface for these search capabilities:

```mermaid
flowchart TD
    A["search_to_symbol_dict(search)"] --> B["Create empty result dict"]
    B --> C{"Loop while no results\nand search string not empty"}
    C --> D["Create search pattern *search*"]
    D --> E["Try code_to_symbol conversion"]
    E --> F["Search in cryptocurrency market"]
    F --> G["Search in Chinese market"]
    G --> H["Search in US market"]
    H --> I["Search in Hong Kong market"]
    I --> J["Search in Chinese futures"]
    J --> K["Search in global futures"]
    K --> L{"Check if fast_mode"}
    L -- Yes --> M["Break loop"]
    L -- No --> N["Reduce search term by 1 char"]
    N --> C
    C -- Results found or search empty --> O["Return symbol dict"]
```

The search functions work across different markets:
- `_tc_search`: For cryptocurrency symbols
- `_cn_search`: For Chinese A-share symbols
- `_us_search`: For US market symbols
- `_hk_search`: For Hong Kong market symbols 
- `_fcn_search`: For Chinese futures symbols
- `_fgb_search`: For global futures symbols

Each search function uses similar logic with market-specific data sources.

Sources: [abupy/MarketBu/ABuSymbol.py:118-257]()

## Example Symbol Representations

The following table shows examples of how different symbols are represented in the Abu system:

| Market | Example Code | Symbol Representation | Notes |
|--------|--------------|----------------------|-------|
| US Stock | AAPL | Symbol(E_MARKET_TARGET_US, US_N, 'AAPL') | Apple Inc. on NYSE |
| US Stock | GOOG | Symbol(E_MARKET_TARGET_US, US_OQ, 'GOOG') | Google on NASDAQ |
| US Index | .DJI | Symbol(E_MARKET_TARGET_US, US_N, '.DJI') | Dow Jones Industrial Average |
| China Stock | 600036 | Symbol(E_MARKET_TARGET_CN, SH, '600036') | Merchants Bank on Shanghai |
| China Stock | 000002 | Symbol(E_MARKET_TARGET_CN, SZ, '000002') | Vanke A on Shenzhen |
| China Index | 000001 | Symbol(E_MARKET_TARGET_CN, SH, '000001') | Shanghai Composite Index |
| Hong Kong | 00700 | Symbol(E_MARKET_TARGET_HK, HK, '00700') | Tencent on HKEX |
| Hong Kong Index | HSI | Symbol(E_MARKET_TARGET_HK, HK, 'HSI') | Hang Seng Index |
| China Futures | AU0 | Symbol(E_MARKET_TARGET_FUTURES_CN, SHFE, 'AU0') | Gold futures on SHFE |
| Global Futures | GC | Symbol(E_MARKET_TARGET_FUTURES_GLOBAL, NYMEX, 'GC') | Gold futures on NYMEX |
| Cryptocurrency | btc | Symbol(E_MARKET_TARGET_TC, COIN, 'btc') | Bitcoin |

Sources: [abupy/MarketBu/ABuSymbol.py:263-273](), [abupy/MarketBu/ABuMarket.py:39-43]()

## Integration with Benchmark System

Symbols, particularly the predefined index symbols, are used in the benchmark system to provide reference indices for performance comparison. The `AbuBenchmark` class automatically selects the appropriate benchmark symbol based on the target market:

```python
if benchmark is None:
    if ABuEnv.g_market_target == EMarketTargetType.E_MARKET_TARGET_US:
        # 美股
        benchmark = IndexSymbol.IXIC
    elif ABuEnv.g_market_target == EMarketTargetType.E_MARKET_TARGET_HK:
        # 港股
        benchmark = IndexSymbol.HSI
    elif ABuEnv.g_market_target == EMarketTargetType.E_MARKET_TARGET_CN:
        # a股
        benchmark = IndexSymbol.SH
    elif ABuEnv.g_market_target == EMarketTargetType.E_MARKET_TARGET_FUTURES_CN:
        # 国内期货
        benchmark = IndexSymbol.BM_FUTURES_CN
    elif ABuEnv.g_market_target == EMarketTargetType.E_MARKET_TARGET_TC:
        # 币类市场
        benchmark = IndexSymbol.TC_INX
```

Sources: [abupy/TradeBu/ABuBenchmark.py:35-58]()

## Symbol Usage in Data Acquisition

Symbols are used extensively in data acquisition functions, where the specific representation is important for accessing different data sources. The Symbol's `value` method provides the correct format for use with data retrieval functions:

```python
# For US and HK stocks: format is market code + symbol code (e.g., usTSLA, hk00700)
if self.market == EMarketTargetType.E_MARKET_TARGET_HK or self.market == EMarketTargetType.E_MARKET_TARGET_US:
    return '{}{}'.format(self.market.value, self.symbol_code)
# For China A-shares: format is exchange code + symbol code (e.g., sh600036, sz000002)
elif self.market == EMarketTargetType.E_MARKET_TARGET_CN:
    return '{}{}'.format(self.sub_market.value, self.symbol_code)
# For other markets (futures, crypto): just the symbol code
return self.symbol_code
```

Sources: [abupy/MarketBu/ABuSymbol.py:299-310](), [abupy/MarketBu/ABuDataFeed.py:84-310]()

## Conclusion

The Symbol representation system in Abu provides a unified way to handle financial instruments across multiple markets. This abstraction allows other components of the system to work with symbols consistently, regardless of the underlying market. The conversion, search, and utility functions make it easy to identify and manipulate symbols in various formats, enabling seamless integration with different data sources and trading strategies.

Sources: [abupy/MarketBu/ABuSymbol.py:260-372](), [abupy/MarketBu/__init__.py:7-8]()

---

# Page: Data Acquisition and Caching

# Data Acquisition and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [abupy/CoreBu/ABuFixes.py](abupy/CoreBu/ABuFixes.py)
- [abupy/FactorBuyBu/ABuFactorBuyWD.py](abupy/FactorBuyBu/ABuFactorBuyWD.py)
- [abupy/FactorSellBu/ABuFactorSellNDay.py](abupy/FactorSellBu/ABuFactorSellNDay.py)
- [abupy/MLBu/ABuMLPd.py](abupy/MLBu/ABuMLPd.py)
- [abupy/MarketBu/ABuDataCache.py](abupy/MarketBu/ABuDataCache.py)
- [abupy/MarketBu/ABuSymbolPd.py](abupy/MarketBu/ABuSymbolPd.py)
- [abupy/SimilarBu/ABuCorrcoef.py](abupy/SimilarBu/ABuCorrcoef.py)
- [abupy/TradeBu/ABuTradeDrawer.py](abupy/TradeBu/ABuTradeDrawer.py)

</details>



The Data Acquisition and Caching system is responsible for retrieving, storing, and managing financial time series data in the Abu Quantitative Trading System. This module acts as the foundation layer that provides uniform access to market data for all other components, supporting both real-time acquisition from various data sources and efficient local caching for performance optimization.

## Purpose and Scope

This document covers:
- How market data is acquired from external sources
- The caching mechanisms used to store and retrieve data efficiently
- How the data acquisition layer integrates with other components
- The configuration options and customization points

For symbol representations and markets, see [Symbol Representation](#3.1). For information about benchmarks, see [Benchmark Creation and Management](#3.3).

## System Architecture

```mermaid
flowchart TD
    A["User Code"] --> B["ABuSymbolPd\nmake_kl_df()"]
    B --> C{Cache Check}
    C -- "Data in Cache" --> D["ABuDataCache\nload_kline_df()"]
    C -- "Data not in Cache" --> E["ABuDataSource\nkline_pd()"]
    E --> F["External Data Sources"]
    F --> G["ABuDataCache\nsave_kline_df()"]
    G --> H["Local Storage"]
    D --> I["Return DataFrame"]
    G --> I
    
    subgraph "Storage Formats"
    H --> J["CSV Files"]
    H --> K["HDF5 Files"]
    end
```

Sources: [abupy/MarketBu/ABuSymbolPd.py:246-309](), [abupy/MarketBu/ABuDataCache.py:133-172]()

## Data Acquisition Interfaces

The primary interface for obtaining financial time series data is the `make_kl_df` function in `ABuSymbolPd.py`. This function serves as the central access point for market data throughout the system.

### Key Functions

| Function | Description | File Location |
|----------|-------------|---------------|
| `make_kl_df` | Main function to acquire financial time series for one or more symbols | [ABuSymbolPd.py:246-309]() |
| `kl_df_dict_parallel` | Parallel acquisition for multiple symbols | [ABuSymbolPd.py:172-242]() |
| `_make_kl_df` | Internal worker function that handles the actual data acquisition | [ABuSymbolPd.py:108-141]() |
| `load_kline_df` | Loads data from cache | [ABuDataCache.py:133-172]() |
| `save_kline_df` | Saves data to cache | [ABuDataCache.py:386-398]() |

Sources: [abupy/MarketBu/ABuSymbolPd.py:246-309](), [abupy/MarketBu/ABuSymbolPd.py:172-242](), [abupy/MarketBu/ABuDataCache.py:133-172](), [abupy/MarketBu/ABuDataCache.py:386-398]()

### Data Acquisition Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant SymbolPd as "ABuSymbolPd.make_kl_df()"
    participant DataCache as "ABuDataCache"
    participant DataSource as "ABuDataSource" 
    participant Storage as "Local Storage"
    
    User->>SymbolPd: Request data (symbol, timeframe)
    SymbolPd->>DataCache: Check cache (load_kline_df)
    alt Data exists in cache
        DataCache->>Storage: Retrieve data
        Storage->>DataCache: Return cached data
        DataCache->>SymbolPd: Return DataFrame
    else Data not in cache
        SymbolPd->>DataSource: Request from source (kline_pd)
        DataSource->>DataSource: Fetch from external API
        DataSource->>DataCache: Save data (save_kline_df)
        DataCache->>Storage: Store data
        DataCache->>SymbolPd: Return DataFrame
    end
    SymbolPd->>SymbolPd: Process data (calc_atr, etc.)
    SymbolPd->>User: Return processed DataFrame
```

Sources: [abupy/MarketBu/ABuSymbolPd.py:246-309](), [abupy/MarketBu/ABuDataCache.py:133-172](), [abupy/MarketBu/ABuDataCache.py:400-429]()

## Parallel Data Acquisition

Abu implements parallel processing for efficiently acquiring data for multiple symbols simultaneously. The system supports three execution modes:

1. **Thread-based parallelism** - Default for I/O-bound operations
2. **Process-based parallelism** - For CPU-bound tasks
3. **Main thread sequential** - For debugging or when parallelism isn't needed

```mermaid
flowchart LR
    A["kl_df_dict_parallel()"] --> B["Split symbols into batches"]
    B --> C{Execution Mode}
    C -- "thread" --> D["ThreadPoolExecutor"]
    C -- "process" --> E["Parallel (joblib)"]
    C -- "main" --> F["Sequential"]
    D --> G["Collect results"]
    E --> G
    F --> G
    G --> H["Optional batch saving"]
    H --> I["Return data dictionary"]
```

Sources: [abupy/MarketBu/ABuSymbolPd.py:172-242]()

### Usage Example

The `kl_df_dict_parallel` function allows you to fetch data for multiple symbols in parallel:

```python
symbols = ['usTSLA', 'usAAPL', 'usGOOG']
data_dict = kl_df_dict_parallel(
    symbols,
    n_folds=2,  # 2 years of data
    start='2018-01-01',
    end='2020-01-01',
    n_jobs=16,  # Number of parallel jobs
    how='thread'  # Execution mode: 'thread', 'process', or 'main'
)
```

Sources: [abupy/MarketBu/ABuSymbolPd.py:172-242]()

## Caching Mechanisms

The Abu system supports two primary caching formats:

1. **CSV Files** - Human-readable, compatible across all platforms
2. **HDF5 Files** - High-performance, compressed binary storage

The caching system is controlled through the `g_data_cache_type` setting in `ABuEnv`, which can be set to either `EDataCacheType.E_DATA_CACHE_CSV` or `EDataCacheType.E_DATA_CACHE_HDF5`.

### Data Keys and Organization

Each financial time series in the cache is identified by a unique key composed of:
- The symbol identifier (e.g., 'usTSLA')
- The start date (e.g., '20180101')
- The end date (e.g., '20200101')

This key structure allows the system to efficiently locate and manage cached data.

```mermaid
classDiagram
    class CacheKey {
        symbol_value
        start_date
        end_date
        get_unique_key()
    }
    
    class StorageManager {
        load_kline_df(symbol_key)
        save_kline_df(df, symbol, start, end)
        dump_kline_df(df, symbol_key, date_key)
    }
    
    class StorageImplementation {
        <<interface>>
        load_data()
        save_data()
        delete_data()
    }
    
    class CSVStorage {
        _load_kline_csv(date_key)
        _dump_kline_csv(symbol_key, date_key, df)
        _load_csv_key(symbol_key)
    }
    
    class HDF5Storage {
        _load_kline_hdf5(date_key)
        _dump_kline_hdf5(symbol_key, date_key, df)
        _load_hdf5_key(symbol_key)
    }
    
    StorageManager --> CacheKey: uses
    StorageManager --> StorageImplementation: selects
    StorageImplementation <|-- CSVStorage
    StorageImplementation <|-- HDF5Storage
```

Sources: [abupy/MarketBu/ABuDataCache.py:33-41](), [abupy/MarketBu/ABuDataCache.py:133-172](), [abupy/MarketBu/ABuDataCache.py:386-398]()

### Merging Strategies

When new data overlaps with existing cached data, the system employs intelligent merging strategies to ensure data integrity and completeness:

```mermaid
flowchart TD
    A["dump_kline_df()"] --> B{Exists in cache?}
    B -- No --> C["Store directly"]
    B -- Yes --> D{Overlap type?}
    
    D -- "New data encompasses old" --> E["Replace old data"]
    D -- "New data starts earlier" --> F["Merge beginning\nKeep old end"]
    D -- "New data ends later" --> G["Keep old beginning\nMerge end"]
    D -- "New data inside old" --> H["Update middle portion"]
    
    E --> I["Updated cache"]
    F --> I
    G --> I
    H --> I
    C --> I
```

Sources: [abupy/MarketBu/ABuDataCache.py:246-339]()

### Cache Management Functions

| Function | Description | File Location |
|----------|-------------|---------------|
| `dump_kline_df` | Main caching function that handles merging strategies | [ABuDataCache.py:246-339]() |
| `load_kline_df` | Loads time series from cache based on symbol key | [ABuDataCache.py:133-172]() |
| `rm_data_from_symbol` | Removes cached data for a specific symbol | [ABuDataCache.py:44-62]() |
| `load_all_kline` | Loads all cached data (HDF5 mode only) | [ABuDataCache.py:64-108]() |
| `covert_hdf_to_csv` | Converts HDF5 cache to CSV format | [ABuDataCache.py:111-130]() |

Sources: [abupy/MarketBu/ABuDataCache.py:246-339](), [abupy/MarketBu/ABuDataCache.py:133-172](), [abupy/MarketBu/ABuDataCache.py:44-62](), [abupy/MarketBu/ABuDataCache.py:64-108](), [abupy/MarketBu/ABuDataCache.py:111-130]()

## Data Processing

After data acquisition, the system automatically processes the raw financial time series to add valuable derived information:

1. **Duplicate removal** - Ensures each trading date appears only once
2. **Technical indicators** - Calculates ATR (Average True Range) indicators
3. **Sequence indexing** - Adds a sequential "key" column for easy reference
4. **Date processing** - Ensures date formats are consistent and adds day-of-week information

```python
# Example of automatic data processing in _make_kl_df
if df is not None:
    # Remove duplicate trading days
    df.drop_duplicates(subset=['date'], inplace=True)
    # Calculate ATR indicators
    calc_atr(df)
    # Add sequential index
    df['key'] = list(range(0, len(df)))
    # Set name attribute for the DataFrame
    df.name = temp_symbol.value
```

Sources: [abupy/MarketBu/ABuSymbolPd.py:108-141](), [abupy/MarketBu/ABuSymbolPd.py:370-386]()

## Integration with Other Components

The Data Acquisition and Caching system serves as the foundation for several other Abu components:

```mermaid
flowchart TD
    A["Data Acquisition & Caching"] --> B["Trading Strategy Framework"]
    A --> C["Machine Learning Models"]
    A --> D["Visualization Tools"]
    A --> E["Performance Analysis"]
    
    B --> B1["Buy Factors"]
    B --> B2["Sell Factors"]
    
    C --> C1["Feature Engineering"]
    C --> C2["Predictive Models"]
    
    D --> D1["Price Charts"]
    D --> D2["Trade Visualization"]
    
    E --> E1["Metrics Calculation"]
    E --> E2["Portfolio Analysis"]
```

Sources: [abupy/MarketBu/ABuSymbolPd.py:1-423](), [abupy/MLBu/ABuMLPd.py:68-105](), [abupy/TradeBu/ABuTradeDrawer.py:32-139](), [abupy/FactorBuyBu/ABuFactorBuyWD.py:16-109](), [abupy/FactorSellBu/ABuFactorSellNDay.py:16-40](), [abupy/SimilarBu/ABuCorrcoef.py:122-205]()

### Machine Learning Integration

The data acquisition system provides the foundation for machine learning models in Abu. For example, the `ClosePredict` class uses market data to train models that predict closing prices:

```python
def make_xy(self, **kwarg):
    # Get test data from sandbox
    ABuEnv.enable_example_env_ipython()
    tsla = ABuSymbolPd.make_kl_df('usTSLA')
    ABuEnv.disable_example_env_ipython()
    
    # Prepare training data
    train_df = tsla[:-5]
    self.df = train_df.filter(['close', 'open', 'high', 'low', 'pre_close', 'date_week'])
    tsla_matrix = self.df.as_matrix()
    self.y = tsla_matrix[:, 0]  # close price as target
    self.x = tsla_matrix[:, 1:]  # other features
```

Sources: [abupy/MLBu/ABuMLPd.py:68-105]()

### Trading Strategy Integration

Buy and sell factors rely on the data acquisition system to implement trading strategies. For instance, the `AbuFactorBuyWD` class analyzes historical data to determine favorable days of the week for buying:

```python
def _make_buy_date(self, last_kl):
    """Calculate which day of the week has better buying probability"""
    self.buy_date_week = []
    # Calculate win rate for each day of the week
    last_dw = ABuKLUtil.date_week_win(last_kl)
    # Select days with win rate above threshold
    last_dw_vd = last_dw[last_dw.win >= self.buy_dw]
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyWD.py:56-109]()

### Visualization Integration

The visualization module uses market data to create charts of trading activities:

```python
def plot_his_trade(orders, kl_pd):
    """Visualize AbuOrder objects, showing buy/sell times, prices, and factors"""
    # Get current price from the last point in the time series
    now_price = kl_pd.iloc[-1].close
    all_pd = kl_pd
    
    # Setup plotting environment
    draw_multi_ax = ABuEnv.g_is_ipython
    ax_cnt = 1 if not draw_multi_ax else len(orders)
    plt.figure(figsize=(14, 8 * ax_cnt))
```

Sources: [abupy/TradeBu/ABuTradeDrawer.py:32-139]()

## Configuration Options

The Data Acquisition and Caching system can be customized through several configuration options in the `ABuEnv` module:

| Setting | Description | Options |
|---------|-------------|---------|
| `g_data_cache_type` | Storage format for cached data | `EDataCacheType.E_DATA_CACHE_CSV`, `EDataCacheType.E_DATA_CACHE_HDF5` |
| `g_market_data_fetch_mode` | How data is fetched | `EMarketDataFetchMode.E_DATA_FETCH_FORCE_LOCAL`, `E_DATA_FETCH_FORCE_NET`, `E_DATA_FETCH_NORMAL` |
| `g_project_kl_df_data` | Path for HDF5 cache files | Directory path |
| `g_project_kl_df_data_csv` | Path for CSV cache files | Directory path |
| `g_enable_example_env_ipython` | Whether to use sandbox data | Boolean |

These settings can be adjusted to optimize the system based on your specific requirements and environment.

Sources: [abupy/MarketBu/ABuDataCache.py:142-150](), [abupy/MarketBu/ABuSymbolPd.py:272-276]()

## Summary

The Data Acquisition and Caching system provides a robust foundation for the Abu Quantitative Trading System. By efficiently retrieving and managing financial time series data, it enables advanced trading strategies, machine learning models, and performance analysis tools. The system's modular design and configurable options make it adaptable to a wide range of requirements and environments.

Sources: [abupy/MarketBu/ABuSymbolPd.py:1-423](), [abupy/MarketBu/ABuDataCache.py:1-430]()

---

# Page: Benchmark Creation and Management

# Benchmark Creation and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/MarketBu/ABuDataFeed.py](abupy/MarketBu/ABuDataFeed.py)
- [abupy/MarketBu/ABuMarket.py](abupy/MarketBu/ABuMarket.py)
- [abupy/MarketBu/__init__.py](abupy/MarketBu/__init__.py)
- [abupy/TradeBu/ABuBenchmark.py](abupy/TradeBu/ABuBenchmark.py)
- [abupy/TradeBu/ABuTradeExecute.py](abupy/TradeBu/ABuTradeExecute.py)
- [abupy/__init__.py](abupy/__init__.py)

</details>



## Purpose and Scope

This document describes the benchmark system in Abu Quantitative Trading System. Benchmarks serve as reference points for measuring trading strategy performance, providing a basis for comparison, and ensuring consistent time periods for backtesting. The benchmark system is responsible for determining trading time ranges, aligning trading time series, filtering out abnormal time periods, and limiting trading market ranges.

For information on performance metrics calculation that uses these benchmarks, see [Performance Analysis](#6).

## Benchmark System Overview

In quantitative trading, benchmarks serve as standard measurements against which investment performance is evaluated. The Abu system uses market indices as benchmarks (e.g., NASDAQ Composite for US markets, Hang Seng Index for Hong Kong markets) to compare strategy performance against overall market performance.

```mermaid
flowchart TD
    A["Benchmark Creation Process"] --> B["Select Benchmark Symbol"]
    B --> B1["User-specified benchmark"]
    B --> B2["Default market benchmark"]
    B1 --> C["Initialize AbuBenchmark"]
    B2 --> C
    C --> D["Retrieve Benchmark Data"]
    D --> D1["Through ABuSymbolPd.make_kl_df()"]
    D1 --> E["Benchmark Creation Complete"]
    E --> F["Used for Strategy Evaluation"]
    E --> G["Used for Time Series Alignment"]
    E --> H["Used for Market Range Limiting"]
```

Sources: [abupy/TradeBu/ABuBenchmark.py:1-86]()

## The `AbuBenchmark` Class

The `AbuBenchmark` class is the core component for benchmark creation and management in the Abu system.

### Initialization

The `AbuBenchmark` class can be initialized in two ways:
1. With a benchmark symbol, date range, and other parameters
2. With an existing benchmark price DataFrame (`benchmark_kl_pd`)

```python
def __init__(self, benchmark=None, start=None, end=None, n_folds=2, rs=True, benchmark_kl_pd=None)
```

Parameters:
- `benchmark`: Symbol for the benchmark (e.g., IXIC for NASDAQ)
- `start`: Start date for benchmark data
- `end`: End date for benchmark data
- `n_folds`: Number of time periods to use (impacts data quantity)
- `rs`: Whether to raise an error if benchmark data cannot be retrieved
- `benchmark_kl_pd`: Existing benchmark price DataFrame (optional)

Sources: [abupy/TradeBu/ABuBenchmark.py:22-72]()

### Default Benchmark Selection

If no benchmark is specified, a default benchmark is selected based on the target market:

| Market | Default Benchmark | Description |
|--------|------------------|-------------|
| US Stocks | IXIC | NASDAQ Composite Index |
| Hong Kong Stocks | HSI | Hang Seng Index |
| China A-Shares | SH | Shanghai Composite Index |
| China Futures | BM_FUTURES_CN | China Futures Benchmark |
| Cryptocurrency | TC_INX | Cryptocurrency Index |
| US Options | IXIC | NASDAQ Composite Index |
| Global Futures | BM_FUTURES_GB | Global Futures Benchmark |

Sources: [abupy/TradeBu/ABuBenchmark.py:35-58]()

## Benchmark Data Structure

```mermaid
classDiagram
    class AbuBenchmark {
        +benchmark
        +start
        +end
        +n_folds
        +kl_pd
        +__init__(benchmark, start, end, n_folds, rs, benchmark_kl_pd)
        +unpick_extend_work(state)
        +__str__()
    }
    
    class PickleStateMixin {
        +__getstate__()
        +__setstate__(state)
    }
    
    class IndexSymbol {
        +SH
        +SZ
        +HS300
        +IXIC
        +DJI
        +SPX
        +HSI
        +BM_FUTURES_CN
        +BM_FUTURES_GB
        +TC_INX
    }
    
    AbuBenchmark --|> PickleStateMixin
    AbuBenchmark ..> IndexSymbol : uses constants
```

Sources: [abupy/TradeBu/ABuBenchmark.py:22-86](), [abupy/MarketBu/__init__.py:1-44]()

## Benchmark Data Retrieval

The benchmark data is retrieved using `ABuSymbolPd.make_kl_df()` with the data mode set to `EMarketDataSplitMode.E_DATA_SPLIT_SE`, which means the data is split by start and end dates without alignment to other datasets.

```mermaid
flowchart LR
    A["AbuBenchmark"] --> B["ABuSymbolPd.make_kl_df()"]
    B --> C["Data Source Selection"]
    C --> D1["BDApi (Baidu)"]
    C --> D2["TXApi (Tencent)"]
    C --> D3["NTApi (NetEase)"]
    C --> D4["SNUSApi (Sina US)"]
    C --> D5["SNFuturesApi (Sina Futures)"]
    C --> D6["HBApi (Huobi)"]
    D1 --> E["Parse and Process Data"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    D6 --> E
    E --> F["Return Benchmark DataFrame"]
    F --> G["Benchmark kl_pd"]
```

Sources: [abupy/TradeBu/ABuBenchmark.py:65-67](), [abupy/MarketBu/ABuDataFeed.py:1-443]()

## Using Benchmarks in Trading Strategies

Benchmarks are used in several ways within the Abu trading system:

1. **Time Period Alignment**: Ensures all trading data aligns with the benchmark's time period
2. **Performance Comparison**: Measures strategy performance against the benchmark
3. **Market Context**: Provides market context for trading decisions

When a benchmark is created, its price data (`kl_pd`) becomes available for these purposes. The `kl_pd` DataFrame contains time series data including:
- Date
- Open, High, Low, Close prices
- Volume
- Other derived metrics

Sources: [abupy/TradeBu/ABuBenchmark.py:1-114]()

## Integration with Broader Trading System

```mermaid
flowchart TD
    A["Market Data System"] --> B["ABuSymbolPd"]
    B --> C["AbuBenchmark"]
    C --> D["Trading Strategy Execution"]
    D --> E["ABuTradeExecute"]
    E --> F["Performance Analysis"]
    
    subgraph "Benchmark Creation and Management"
    C
    end
    
    G["IndexSymbol Constants"] --> C
    H["EMarketTargetType"] --> C
    I["Symbol Class"] --> C
```

Sources: [abupy/TradeBu/ABuBenchmark.py:1-114](), [abupy/MarketBu/ABuDataFeed.py:1-443](), [abupy/TradeBu/ABuTradeExecute.py:1-179]()

## Serialization Support

The `AbuBenchmark` class inherits from `PickleStateMixin`, which enables serialization capabilities. This is important for storing and retrieving benchmark objects, particularly when storing trading results.

When a benchmark is deserialized, the `unpick_extend_work` method ensures that the `kl_pd.name` attribute correctly reflects the benchmark's identity.

```python
def unpick_extend_work(self, state):
    """Complete the work before __setstate__ finishes in PickleStateMixin, 
    to assign the accurate benchmark to kl_pd.name"""
    if isinstance(self.benchmark, Symbol):
        self.kl_pd.name = self.benchmark.value
    elif isinstance(self.benchmark, six.string_types):
        self.kl_pd.name = self.benchmark
```

Sources: [abupy/TradeBu/ABuBenchmark.py:73-79]()

## Example Use Case

When running a backtest in Abu, a benchmark is automatically created based on the market being traded. For example, if trading US stocks, the NASDAQ Composite (IXIC) will be used as the default benchmark.

The benchmark data provides the time frame for the backtest and serves as a reference for measuring strategy performance. After the backtest completes, the strategy's returns can be compared against the benchmark's returns to evaluate the strategy's effectiveness.

## Relationship with Capital Management

```mermaid
flowchart LR
    A["AbuBenchmark"] -->|"Provides time range"| B["ABuCapital"]
    A -->|"Provides market context"| C["Trading Strategies"]
    A -->|"Provides comparison basis"| D["Performance Metrics"]
    
    B -->|"Manages funds"| E["Order Execution"]
    C -->|"Generates signals"| E
    E -->|"Creates trades"| F["Trading Results"]
    
    F --> D
    D -->|"Compares against"| A
```

Sources: [abupy/TradeBu/ABuBenchmark.py:1-114](), [abupy/TradeBu/ABuTradeExecute.py:1-179]()

## Advanced Considerations

When creating benchmarks, consider the following:

1. **Market Alignment**: Ensure the benchmark is appropriate for the market being traded
2. **Time Period**: The benchmark's time period defines the backtest period
3. **Data Integrity**: Verify that benchmark data is complete and accurate
4. **Custom Benchmarks**: For specialized strategies, consider using custom benchmarks rather than default market indices

In backtesting scenarios where you want to compare multiple strategies, using a consistent benchmark ensures fair comparisons.

Sources: [abupy/TradeBu/ABuBenchmark.py:1-114](), [abupy/MarketBu/ABuMarket.py:1-446]()

---

# Page: Trading Strategy Framework

# Trading Strategy Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/FactorBuyBu/ABuFactorBuyBase.py](abupy/FactorBuyBu/ABuFactorBuyBase.py)
- [abupy/FactorBuyBu/ABuFactorBuyBreak.py](abupy/FactorBuyBu/ABuFactorBuyBreak.py)
- [abupy/FactorBuyBu/__init__.py](abupy/FactorBuyBu/__init__.py)
- [abupy/FactorSellBu/ABuFactorSellBase.py](abupy/FactorSellBu/ABuFactorSellBase.py)
- [abupy/FactorSellBu/ABuFactorSellBreak.py](abupy/FactorSellBu/ABuFactorSellBreak.py)
- [abupy/FactorSellBu/__init__.py](abupy/FactorSellBu/__init__.py)
- [abupy/RomDataBu/futures_gb.csv](abupy/RomDataBu/futures_gb.csv)
- [abupy/TradeBu/ABuOrder.py](abupy/TradeBu/ABuOrder.py)

</details>



The Trading Strategy Framework is the core component of the Abu Quantitative Trading System that enables the creation, testing, and execution of quantitative trading strategies. It uses a factor-based approach where buy and sell factors can be combined to form a complete trading strategy. This page explains the architecture, components, and workflow of this framework.

For information about executing trades, see [Order Management and Execution](#5). For details on analyzing strategy performance, see [Performance Analysis](#6).

## Architecture Overview

The Trading Strategy Framework follows a modular factor-based architecture that separates trading logic into distinct components:

```mermaid
classDiagram
    class AbuFactorBuyBase {
        <<abstract>>
        +fit_day(today)
        +make_buy_order(day_ind)
        +buy_tomorrow()
        +buy_today()
    }
    
    class AbuFactorSellBase {
        <<abstract>>
        +fit_day(today, orders)
        +make_sell_order(order, day_ind)
        +sell_tomorrow(order)
        +sell_today(order)
        +support_direction()
    }
    
    class AbuOrder {
        +fit_buy_order(day_ind, factor_object)
        +fit_sell_order(day_ind, factor_object)
    }
    
    class AbuUmpManager {
        +ump_block(ml_feature_dict)
    }
    
    class BuyCallMixin {
        +buy_type_str: "call"
        +expect_direction: 1.0
    }
    
    class BuyPutMixin {
        +buy_type_str: "put"
        +expect_direction: -1.0
    }
    
    AbuFactorBuyBase <|-- AbuFactorBuyBreak
    AbuFactorBuyBase <|-- AbuDoubleMaBuy
    AbuFactorSellBase <|-- AbuFactorSellBreak
    AbuFactorSellBase <|-- AbuFactorSellNDay
    
    BuyCallMixin --> AbuFactorBuyBreak
    BuyCallMixin --> AbuDoubleMaBuy
    BuyPutMixin --> AbuFactorBuyPutBreak
    
    AbuFactorBuyBase --> AbuOrder: creates
    AbuFactorSellBase --> AbuOrder: updates
    AbuUmpManager --> AbuFactorBuyBase: refines decisions
    AbuUmpManager --> AbuFactorSellBase: refines decisions
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py](), [abupy/FactorSellBu/ABuFactorSellBase.py](), [abupy/TradeBu/ABuOrder.py]()

### Key Components

1. **Buy Factors**: Classes that inherit from `AbuFactorBuyBase` and determine when to enter a position
2. **Sell Factors**: Classes that inherit from `AbuFactorSellBase` and determine when to exit a position
3. **Umpire Decision System**: Represented by `AbuUmpManager`, it provides an additional layer of decision-making
4. **Order Management**: The `AbuOrder` class handles the lifecycle of a trade order

## The Factor System

### Buy Factors

Buy factors inherit from `AbuFactorBuyBase` and must be mixed with a direction class:
- `BuyCallMixin`: For long positions (expecting price increases)
- `BuyPutMixin`: For short positions (expecting price decreases)

```mermaid
flowchart TD
    A["Market Data (kl_pd)"] --> B["Buy Factor"]
    B --> C{"Signal Generated?"}
    C -->|Yes| D["buy_tomorrow() or buy_today()"]
    C -->|No| E["Return None"]
    D --> F["make_buy_order()"]
    F --> G["AbuOrder Created"]
    G --> H{"Umpire Block?"}
    H -->|Yes| I["Order Rejected"]
    H -->|No| J["Order Executed"]
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:63-212](), [abupy/FactorBuyBu/ABuFactorBuyBase.py:286-300]()

Key methods in `AbuFactorBuyBase`:

| Method | Description | Line Numbers |
|--------|-------------|--------------|
| `fit_day(today)` | Called for each day to determine if a buy signal should be generated | [324-326]() |
| `buy_tomorrow()` | Creates an order for execution the next day | [286-292]() |
| `buy_today()` | Creates an order for execution the same day | [294-300]() |
| `make_buy_order(day_ind)` | Creates an `AbuOrder` object with proper slippage and position sizing | [213-241]() |
| `make_ump_block_decision(ml_feature_dict)` | Decides whether to block a trade based on ML features | [243-252]() |

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py]()

### Sell Factors

Sell factors inherit from `AbuFactorSellBase` and must implement the `support_direction()` method to specify which order directions they support.

```mermaid
flowchart TD
    A["Market Data (kl_pd)"] --> B["Sell Factor"]
    B --> C["Orders List"]
    C --> D{"Filter by direction"}
    D --> E["fit_day(today, filtered_orders)"]
    E --> F{"Signal Generated?"}
    F -->|Yes| G["sell_tomorrow(order) or sell_today(order)"]
    F -->|No| H["Keep Order"]
    G --> I["make_sell_order(order, day_ind)"]
    I --> J{"Umpire Block?"}
    J -->|Yes| K["Sell Rejected"]
    J -->|No| L["Order Closed"]
```

Sources: [abupy/FactorSellBu/ABuFactorSellBase.py:31-124](), [abupy/FactorSellBu/ABuFactorSellBase.py:95-109]()

Key methods in `AbuFactorSellBase`:

| Method | Description | Line Numbers |
|--------|-------------|--------------|
| `fit_day(today, orders)` | Called for each day to determine if any orders should be closed | [117-119]() |
| `sell_tomorrow(order)` | Updates an order for execution the next day | [95-101]() |
| `sell_today(order)` | Updates an order for execution the same day | [103-109]() |
| `make_sell_order(order, day_ind)` | Updates an `AbuOrder` object with sell information | [126-147]() |
| `support_direction()` | Specifies which directions this factor supports | [122-124]() |

Sources: [abupy/FactorSellBu/ABuFactorSellBase.py]()

## Order Lifecycle

The `AbuOrder` class handles the lifecycle of a trade order from creation to completion.

```mermaid
sequenceDiagram
    participant BF as Buy Factor
    participant O as AbuOrder
    participant SF as Sell Factor
    
    BF->>BF: fit_day()
    activate BF
    Note over BF: Buy signal detected
    BF->>BF: buy_tomorrow()
    BF->>O: make_buy_order()
    activate O
    O->>O: fit_buy_order()
    Note over O: Order created with buy information
    O->>BF: Return order object
    deactivate O
    deactivate BF
    
    SF->>SF: fit_day()
    activate SF
    Note over SF: Sell signal detected
    SF->>O: sell_tomorrow()
    activate O
    O->>O: fit_sell_order()
    Note over O: Order updated with sell information
    deactivate O
    deactivate SF
    
    Note over O: Order completed
```

Sources: [abupy/TradeBu/ABuOrder.py:40-232]()

The key methods in `AbuOrder`:

| Method | Description | Line Numbers |
|--------|-------------|--------------|
| `fit_buy_order(day_ind, factor_object)` | Creates a buy order based on the factor | [53-181]() |
| `fit_sell_order(day_ind, factor_object)` | Updates an order with sell information | [182-220]() |

Sources: [abupy/TradeBu/ABuOrder.py]()

## Implementing Custom Strategies

### Creating a Custom Buy Factor

Here's how to create a custom buy factor:

```python
class MyCustomBuyFactor(AbuFactorBuyBase, BuyCallMixin):
    def _init_self(self, **kwargs):
        # Initialize parameters
        self.xd = kwargs['xd']  # Example parameter: look-back period
        self.factor_name = '{}:{}'.format(self.__class__.__name__, self.xd)
        
    def fit_day(self, today):
        # Check if we have enough historical data
        if self.today_ind < self.xd - 1:
            return None
            
        # Implement your buy logic here
        # Example: Buy if today's close is a new high in the period
        if today.close == self.kl_pd.close[self.today_ind - self.xd + 1:self.today_ind + 1].max():
            return self.buy_tomorrow()
        return None
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBreak.py:17-43]()

### Creating a Custom Sell Factor

Here's how to create a custom sell factor:

```python
class MyCustomSellFactor(AbuFactorSellBase):
    def _init_self(self, **kwargs):
        # Initialize parameters
        self.xd = kwargs['xd']  # Example parameter: look-back period
        self.sell_type_extra = '{}:{}'.format(self.__class__.__name__, self.xd)
        
    def support_direction(self):
        # Specify which directions this factor supports
        # Example: This factor only supports long positions
        return [ESupportDirection.DIRECTION_CAll.value]
        
    def fit_day(self, today, orders):
        # Implement your sell logic here
        # Example: Sell if today's close is a new low in the period
        if today.close == self.kl_pd.close[self.today_ind - self.xd + 1:self.today_ind + 1].min():
            for order in orders:
                self.sell_tomorrow(order)
```

Sources: [abupy/FactorSellBu/ABuFactorSellBreak.py:16-40]()

## Example Strategies

### Breakout Strategy

The breakout strategy buys when the price breaks above the highest price in a period and sells when it breaks below the lowest price.

**Buy Factor Implementation:**

```python
class AbuFactorBuyBreak(AbuFactorBuyBase, BuyCallMixin):
    def _init_self(self, **kwargs):
        self.xd = kwargs['xd']
        self.factor_name = '{}:{}'.format(self.__class__.__name__, self.xd)

    def fit_day(self, today):
        if self.today_ind < self.xd - 1:
            return None

        if today.close == self.kl_pd.close[self.today_ind - self.xd + 1:self.today_ind + 1].max():
            self.skip_days = self.xd
            return self.buy_tomorrow()
        return None
```

**Sell Factor Implementation:**

```python
class AbuFactorSellBreak(AbuFactorSellBase):
    def _init_self(self, **kwargs):
        self.xd = kwargs['xd']
        self.sell_type_extra = '{}:{}'.format(self.__class__.__name__, self.xd)

    def support_direction(self):
        return [ESupportDirection.DIRECTION_CAll.value]

    def fit_day(self, today, orders):
        if today.close == self.kl_pd.close[self.today_ind - self.xd + 1:self.today_ind + 1].min():
            for order in orders:
                self.sell_tomorrow(order)
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBreak.py:17-43](), [abupy/FactorSellBu/ABuFactorSellBreak.py:16-40]()

### Fixed-Day Holding Strategy

This strategy buys based on any buy factor and sells after holding for a fixed number of days.

**Buy Factor Implementation:** Any buy factor can be used.

**Sell Factor Implementation:**

```python
class AbuFactorSellNDay(AbuFactorSellBase):
    def _init_self(self, **kwargs):
        self.sell_n = kwargs['sell_n']
        self.sell_type_extra = '{}:{}'.format(self.__class__.__name__, self.sell_n)

    def support_direction(self):
        return [ESupportDirection.DIRECTION_CAll.value, ESupportDirection.DIRECTION_PUT.value]

    def fit_day(self, today, orders):
        for order in orders:
            # Calculate how long the position has been held
            hold_days = self.today_ind - order.buy_day_ind
            
            # Sell if held for sell_n days
            if hold_days >= self.sell_n:
                self.sell_tomorrow(order)
```

## Advanced Features

### Specialized Selection and Selling

Buy factors can have specialized stock pickers and sell factors that only apply to positions created by that specific buy factor:

```mermaid
flowchart TD
    A["AbuFactorBuyBase"] --> B["Specialized Stock Pickers"]
    A --> C["Specialized Sell Factors"]
    
    B --> D["ps_week (Weekly Pickers)"]
    B --> E["ps_month (Monthly Pickers)"]
    
    C --> F["sell_factors"]
    
    D --> G["fit_ps_week(today)"]
    E --> H["fit_ps_month(today)"]
    
    F --> I["Applied only to orders created by this factor"]
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:148-203](), [abupy/FactorBuyBu/ABuFactorBuyBase.py:302-321]()

### Position Management and Slippage

The framework provides customizable position management and slippage modeling:

```mermaid
flowchart LR
    A["Buy Factor"] --> B["Position Management"]
    A --> C["Slippage Modeling"]
    
    B --> D["AbuAtrPosition (Default)"]
    B --> E["Custom Position Classes"]
    
    C --> F["AbuSlippageBuyMean (Default)"]
    C --> G["Custom Slippage Classes"]
    
    D --> H["Determines position size"]
    F --> I["Determines execution price"]
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:109-146]()

## Conclusion

The Trading Strategy Framework provides a flexible way to create trading strategies by combining buy and sell factors. The factor-based design allows strategies to be easily composed, tested, and refined.

For more information on specific components, see:
- [Buy Factors](#4.1) for details on implementing buy factors
- [Sell Factors](#4.2) for details on implementing sell factors
- [Strategy Examples](#4.3) for more example strategies
- [Umpire Decision System](#4.4) for details on the umpire system

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py](), [abupy/FactorSellBu/ABuFactorSellBase.py](), [abupy/TradeBu/ABuOrder.py](), [abupy/FactorBuyBu/ABuFactorBuyBreak.py](), [abupy/FactorSellBu/ABuFactorSellBreak.py]()

---

# Page: Buy Factors

# Buy Factors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/FactorBuyBu/ABuFactorBuyBase.py](abupy/FactorBuyBu/ABuFactorBuyBase.py)
- [abupy/FactorBuyBu/ABuFactorBuyDemo.py](abupy/FactorBuyBu/ABuFactorBuyDemo.py)
- [abupy/FactorBuyBu/__init__.py](abupy/FactorBuyBu/__init__.py)
- [abupy/FactorSellBu/ABuFactorSellBase.py](abupy/FactorSellBu/ABuFactorSellBase.py)

</details>



Buy factors are a critical component of the Abu Quantitative Trading System's factor-based strategy framework. They determine when to enter the market by generating buy signals based on specific market conditions or price patterns. This page explains how buy factors work, the class hierarchy, how to create custom buy factors, and provides examples of built-in strategies.

For information about selling strategies, see [Sell Factors](#4.2).

## Class Hierarchy

Buy factors in Abu follow a clear inheritance-based structure, providing different base classes for various strategy types. All buy factors must inherit from a base class and mix in a direction class.

```mermaid
classDiagram
    class AbuFactorBuyBase {
        <<abstract>>
        +kl_pd
        +combine_kl_pd
        +capital
        +benchmark
        +_init_self()**
        +fit_day()**
        +read_fit_day()
        +buy_tomorrow()
        +buy_today()
        +make_buy_order()
    }
    
    class AbuFactorBuyXD {
        +xd
        +xd_kl
        +read_fit_day()
        +buy_tomorrow()
        +buy_today()
    }
    
    class AbuFactorBuyTD {
        +yesterday
        +bf_yesterday
        +read_fit_day()
    }
    
    class BuyCallMixin {
        +buy_type_str() : "call"
        +expect_direction() : 1.0
    }
    
    class BuyPutMixin {
        +buy_type_str() : "put"
        +expect_direction() : -1.0
    }
    
    class AbuFactorBuyBreak {
        +_init_self()
        +fit_day()
    }
    
    class AbuDoubleMaBuy {
        +_init_self()
        +fit_day()
    }
    
    class AbuSDBreak {
        +_init_self()
        +fit_month()
        +fit_day()
    }
    
    class AbuTwoDayBuy {
        +_init_self()
        +fit_day()
    }
    
    AbuFactorBuyBase <|-- AbuFactorBuyXD
    AbuFactorBuyBase <|-- AbuFactorBuyTD
    
    AbuFactorBuyXD <|-- AbuFactorBuyBreak
    AbuFactorBuyBase <|-- AbuDoubleMaBuy
    
    AbuFactorBuyXD <|-- AbuSDBreak
    AbuFactorBuyTD <|-- AbuTwoDayBuy
    
    BuyCallMixin -- AbuFactorBuyBreak
    BuyCallMixin -- AbuDoubleMaBuy
    BuyCallMixin -- AbuSDBreak
    BuyCallMixin -- AbuTwoDayBuy
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:63-476](), [abupy/FactorBuyBu/__init__.py:1-30]()

## Buy Factor Base Classes

Abu's buy factor system provides three primary base classes:

1. **AbuFactorBuyBase**: The abstract base class for all buy factors, providing the core structure and interfaces.
2. **AbuFactorBuyXD**: Extends the base class for strategies that rely on a specific time period (xd days), such as breakout or support/resistance strategies.
3. **AbuFactorBuyTD**: Extends the base class for strategies that require yesterday's and the day before yesterday's data for decision-making.

### AbuFactorBuyBase

This is the foundation for all buy factors, with these key components:

- **Data inputs**: Market data (`kl_pd`), extended market data (`combine_kl_pd`), capital management object, and benchmark
- **Position management**: Determines position sizing through a configurable class (default `AbuAtrPosition`)
- **Slippage handling**: Models price slippage using a configurable class (default `AbuSlippageBuyMean`)
- **Umpire integration**: Connects to the decision management system via `ump_manger`

```mermaid
flowchart TD
    A["AbuFactorBuyBase"] --> B["Key Components"]
    B --> C["Market Data\n(kl_pd, combine_kl_pd)"]
    B --> D["Capital Management\n(capital)"]
    B --> E["Position Management\n(position_class)"]
    B --> F["Slippage Handling\n(slippage_class)"]
    B --> G["Umpire System\n(ump_manger)"]
    B --> H["Optional Components"]
    H --> I["Stock Pickers\n(ps_week, ps_month)"]
    H --> J["Sell Factors\n(sell_factors)"]
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:63-158]()

### AbuFactorBuyXD

This specialized base class is designed for strategies that analyze a specific lookback period:

- Takes a parameter `xd` indicating the number of days to analyze
- Automatically creates a data slice `xd_kl` for the lookback period
- Handles the logic for skipping days after a trade

Source: [abupy/FactorBuyBu/ABuFactorBuyBase.py:423-479]()

### AbuFactorBuyTD

This specialized base class is for strategies that need to reference the previous days:

- Provides `yesterday` and `bf_yesterday` (before yesterday) attributes
- Useful for strategies that compare today's data with previous days
- Skips the first two days of data as they don't have enough history

Source: [abupy/FactorBuyBu/ABuFactorBuyBase.py:382-421]()

## Directional Mixins

Every buy factor must mix in exactly one directional mixin to specify its market bias:

1. **BuyCallMixin**: For long positions (expecting price to rise)
   - `buy_type_str`: Returns "call"
   - `expect_direction`: Returns 1.0 (positive expectation)

2. **BuyPutMixin**: For short positions (expecting price to fall)
   - `buy_type_str`: Returns "put"
   - `expect_direction`: Returns -1.0 (negative expectation)

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:28-61]()

## Buy Factor Lifecycle

The lifecycle of a buy factor follows a specific sequence of method calls:

```mermaid
sequenceDiagram
    participant Backtest as Backtesting Engine
    participant Factor as Buy Factor
    participant Order as AbuOrder
    participant Umpire as Umpire System
    
    Backtest->>Factor: create(capital, kl_pd, combine_kl_pd, benchmark)
    Factor->>Factor: _init_self()
    
    loop For each trading day
        Backtest->>Factor: read_fit_day(today)
        Factor->>Factor: Check skip_days, set today_ind
        Factor->>Factor: fit_day(today) 
        
        alt Signal Generated
            Factor->>Factor: buy_tomorrow() or buy_today()
            Factor->>Order: make_buy_order()
            Order->>Order: fit_buy_order()
            Factor->>Factor: make_buy_order_ml_feature()
            Factor->>Umpire: make_ump_block_decision()
            
            alt Not Blocked
                Umpire-->>Factor: Allow Trade
                Factor-->>Backtest: Return Order
            else Blocked
                Umpire-->>Factor: Block Trade
                Factor-->>Backtest: Return None
            end
        else No Signal
            Factor-->>Backtest: Return None
        end
    end
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:213-301]()

### Key Methods

1. **_init_self(self, **kwargs)**: Abstract method that subclasses must implement to initialize factor-specific parameters.

2. **read_fit_day(self, today)**: Processes each trading day's data and calls `fit_day`.

3. **fit_day(self, today)**: Abstract method where subclasses implement their buy signal logic. This is the heart of the strategy.

4. **buy_tomorrow(self)**: Called within `fit_day` to generate a buy order for the next trading day.

5. **buy_today(self)**: Called within `fit_day` to generate a buy order for the current trading day.

6. **make_buy_order(self, day_ind)**: Creates the actual buy order and runs it through verification steps including the Umpire system.

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:262-301]()

## Creating Custom Buy Factors

To create a custom buy factor, follow these steps:

1. Choose an appropriate base class:
   - `AbuFactorBuyBase` for general strategies
   - `AbuFactorBuyXD` for period-based strategies 
   - `AbuFactorBuyTD` for strategies using yesterday's data

2. Mix in a directional class:
   - `BuyCallMixin` for long positions
   - `BuyPutMixin` for short positions

3. Implement the required methods:
   - `_init_self`: Initialize factor-specific parameters
   - `fit_day`: Implement the buy signal logic

### Basic Template

Here's a basic template for creating a custom buy factor:

```python
from abupy.FactorBuyBu import AbuFactorBuyXD, BuyCallMixin

class MyCustomBuyFactor(AbuFactorBuyXD, BuyCallMixin):
    def _init_self(self, **kwargs):
        # Must call the parent's _init_self first
        super(MyCustomBuyFactor, self)._init_self(**kwargs)
        
        # Initialize your custom parameters
        self.my_param = kwargs.pop('my_param', default_value)
        
    def fit_day(self, today):
        # Implement your buy signal logic
        # You can use self.xd_kl for accessing the period data
        
        if your_buy_condition:
            return self.buy_tomorrow()  # or self.buy_today()
        
        return None  # No signal
```

## Built-in Buy Factor Examples

Abu provides several built-in buy factors that can be used directly or as templates for custom strategies:

### AbuFactorBuyBreak (Breakout Strategy)

- Inherits from `AbuFactorBuyXD`
- Generates buy signals when price breaks above the highest price in the past `xd` days
- Can be configured with different breakout periods (20, 30, 40 days, etc.)

### AbuDoubleMaBuy (Double Moving Average Strategy)

- Uses two moving averages of different periods
- Generates buy signals when the shorter-period MA crosses above the longer-period MA
- A classic trend-following strategy

### AbuSDBreak (Stable Breakout)

- An enhanced version of the breakout strategy
- Reduces false signals by analyzing market volatility
- Uses polynomial fitting to determine market stability

```mermaid
flowchart TD
    A["AbuSDBreak"] --> B["Initialization\n_init_self()"]
    B --> C["Configure polynomial threshold (poly)"]
    B --> D["Lock parameter (lock)"]
    
    A --> E["Monthly Analysis\nfit_month()"]
    E --> F["Get benchmark data"]
    F --> G["Calculate least valid polynomial"]
    G --> H{Compare with threshold}
    H -->|poly_value >= threshold| I["Unlock trading (stable market)"]
    H -->|poly_value < threshold| J["Lock trading (volatile market)"]
    
    A --> K["Daily Analysis\nfit_day()"]
    K --> L{Is market locked?}
    L -->|Yes| M["Return None (no trade)"]
    L -->|No| N{Price = period high?}
    N -->|Yes| O["Buy Tomorrow"]
    N -->|No| P["Return None (no trade)"]
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyDemo.py:22-72]()

### AbuTwoDayBuy (Two-Day Pattern Strategy)

- Inherits from `AbuFactorBuyTD`
- Buys when there are two consecutive up days with increasing momentum
- The strategy specifically looks for today's price change being greater than yesterday's positive change

Sources: [abupy/FactorBuyBu/ABuFactorBuyDemo.py:75-97]()

### AbuWeekMonthBuy (Time-Based Strategy)

- Buys at regular time intervals (weekly or monthly)
- Ignores market conditions and simply establishes positions at set intervals
- Useful for dollar-cost averaging strategies

Sources: [abupy/FactorBuyBu/ABuFactorBuyDemo.py:100-114]()

## Integration with the Umpire System

Buy factors integrate with Abu's Umpire system, which acts as a decision framework to refine trading signals:

1. After a buy signal is generated in `fit_day()`
2. The factor creates features using `make_buy_order_ml_feature()`
3. These features are passed to `make_ump_block_decision()`
4. The Umpire system decides whether to allow or block the trade

Advanced users can customize the Umpire integration by overriding the `make_ump_block_decision()` method:

```python
def make_ump_block_decision(self, ml_feature_dict):
    """
    Custom implementation for more complex decision logic
    """
    # Access Umpire components 
    ump = self.ump_manger
    
    # Get assessments from different "judges"
    deg_hit_cnt = ump.ump_main_deg.predict_hit_kwargs(**ml_feature_dict)
    jump_hit_cnt = ump.ump_main_jump.predict_hit_kwargs(**ml_feature_dict)
    # ...
    
    # Custom logic to decide whether to block trade
    if your_custom_condition:
        return True  # Block the trade
    
    return False  # Allow the trade
```

Example implementations include:
- `AbuFactorBuyBreakUmpDemo`: Uses multiple "judges" with a voting mechanism
- `AbuFactorBuyBreakHitPredictDemo`: Uses machine learning to decide whether to allow trades

Sources: [abupy/FactorBuyBu/ABuFactorBuyDemo.py:116-207]()

## Advanced Features

### Optional Stock Pickers

Buy factors can include specialized stock pickers that filter symbols before applying the buy strategy:

- Configured through the `stock_pickers` parameter when creating the factor
- Can operate on weekly or monthly cycles using the `pick_period` parameter
- Stock pickers can block the buy factor from operating on unsuitable symbols

### Factor-Specific Sell Factors

Buy factors can have dedicated sell factors that work exclusively with them:

- Configured through the `sell_factors` parameter when creating the factor 
- Allow for complete strategy encapsulation (entry and exit)
- Only active for positions opened by their parent buy factor

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:148-203]()

## Summary

Buy factors form the entry component of Abu's factor-based trading strategy framework. They define when and how to enter the market based on specific conditions or patterns. The system's flexibility comes from:

1. The ability to mix and match different base classes and direction mixins
2. The extensible parameter system that allows factor customization
3. Integration with other systems like position sizing, stock picking, and the Umpire decision framework

To start implementing your own strategies, inherit from the appropriate base class, implement the required methods, and configure the factor with your desired parameters.

---

# Page: Sell Factors

# Sell Factors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/FactorBuyBu/ABuFactorBuyBase.py](abupy/FactorBuyBu/ABuFactorBuyBase.py)
- [abupy/FactorBuyBu/ABuFactorBuyBreak.py](abupy/FactorBuyBu/ABuFactorBuyBreak.py)
- [abupy/FactorBuyBu/__init__.py](abupy/FactorBuyBu/__init__.py)
- [abupy/FactorSellBu/ABuFactorSellBase.py](abupy/FactorSellBu/ABuFactorSellBase.py)
- [abupy/FactorSellBu/ABuFactorSellBreak.py](abupy/FactorSellBu/ABuFactorSellBreak.py)
- [abupy/FactorSellBu/__init__.py](abupy/FactorSellBu/__init__.py)
- [abupy/RomDataBu/futures_gb.csv](abupy/RomDataBu/futures_gb.csv)
- [abupy/TradeBu/ABuOrder.py](abupy/TradeBu/ABuOrder.py)

</details>



Sell Factors are a critical component of the Abu Quantitative Trading System that determine when to exit a position. They implement the logic for deciding the optimal time to sell securities based on market conditions, price movements, and other criteria. This page explains the sell factor architecture, how to use built-in sell factors, and how to create custom sell strategies.

For information about entry signals, see [Buy Factors](#4.1).

## Overview

Sell factors in Abu follow a factor-based architecture that separates the exit decision logic from other trading system components. Each sell factor analyzes market data to determine if the conditions for exiting a position have been met. When a sell signal is generated, the factor instructs the order system to execute a sell order.

```mermaid
flowchart TD
    A["Trading Strategy"] --> B["Buy Factors"]
    A --> C["Sell Factors"]
    
    C --> D["AbuFactorSellBase"]
    D --> E["AbuFactorSellXD"]
    D --> O["Other Specialized<br>Sell Factors"]
    
    E --> F["AbuFactorSellBreak"]
    E --> G["AbuFactorSellNDay"]
    E --> H["AbuFactorAtrNStop"]
    E --> I["AbuFactorPreAtrNStop"]
    E --> J["AbuFactorCloseAtrNStop"]
    E --> K["AbuDoubleMaSell"]
    
    C --> L["Sell Decision"]
    L --> M["Order Management"]
    
    style C fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [abupy/FactorSellBu/ABuFactorSellBase.py:1-213](), [abupy/FactorSellBu/__init__.py:1-26]()

## Base Classes

Sell factors in Abu are built on a hierarchy of base classes that provide the framework for implementing selling strategies. Understanding these base classes is essential for both using built-in factors and creating custom ones.

### AbuFactorSellBase

The `AbuFactorSellBase` class is the abstract base class from which all sell factors derive. It implements the core functionality for sell decision making, while requiring subclasses to implement specific strategy logic.

```mermaid
classDiagram
    class AbuFactorSellBase {
        <<abstract>>
        +__init__(capital, kl_pd, combine_kl_pd, benchmark)
        +read_fit_day(today, orders)
        +sell_tomorrow(order)
        +sell_today(order)
        +make_sell_order(order, day_ind)
        +make_ump_block_decision(ml_feature_dict)
        +make_sell_order_ml_feature(day_ind)
        #_init_self()**
        #fit_day(today, orders)**
        #support_direction()**
    }
    
    class AbuFactorSellXD {
        +xd: int
        +__init__(capital, kl_pd, combine_kl_pd, benchmark)
        +read_fit_day(today, orders)
        #_init_self(**kwargs)
        #support_direction()**
        #fit_day(today, orders)**
    }
    
    class ESupportDirection {
        <<enumeration>>
        DIRECTION_CAll = 1.0
        DIRECTION_PUT = -1.0
    }
    
    AbuFactorSellBase <|-- AbuFactorSellXD
    AbuFactorSellBase .. ESupportDirection
    
    note for AbuFactorSellBase "** Abstract methods that must be implemented by subclasses"
```

Sources: [abupy/FactorSellBu/ABuFactorSellBase.py:1-213](), [abupy/FactorSellBu/__init__.py:3-3]()

Key components of `AbuFactorSellBase`:

1. **Constructor Parameters**:
   - `capital`: Capital management object
   - `kl_pd`: Time series data for the trading period
   - `combine_kl_pd`: Extended time series data (includes historical data)
   - `benchmark`: Benchmark object for performance comparison

2. **Core Methods**:
   - `read_fit_day`: Entry point for daily sell decision processing
   - `sell_tomorrow`/`sell_today`: Methods to execute sell orders
   - `make_sell_order`: Processes a sell order with ML features and UMP decision
   - `make_ump_block_decision`: Determines if a sell should be blocked by UMP

3. **Abstract Methods** (must be implemented by subclasses):
   - `_init_self`: Initialize factor-specific parameters
   - `fit_day`: Implement the core sell decision logic
   - `support_direction`: Define which trading directions the factor supports

### AbuFactorSellXD

The `AbuFactorSellXD` class extends `AbuFactorSellBase` to provide functionality for time period-based sell strategies. The "XD" in the name refers to a time parameter that represents a period (e.g., 20 days) used for calculations.

Key features:
- Adds the `xd` parameter to specify the time period
- Provides a `read_fit_day` implementation that slices the time series data for the specified period
- Simplifies the creation of period-based selling strategies

Sources: [abupy/FactorSellBu/ABuFactorSellBase.py:177-213](), [abupy/FactorSellBu/__init__.py:3-3]()

## Direction Support

Unlike buy factors which must specify either a bullish (call) or bearish (put) direction, sell factors can support either or both directions. This is managed through the `ESupportDirection` enum and the `support_direction` method.

```python
# Example implementation of support_direction
def support_direction(self):
    # Support both buy call and buy put orders
    return [ESupportDirection.DIRECTION_CAll.value, ESupportDirection.DIRECTION_PUT.value]
    
# Or support only one direction
def support_direction(self):
    # Only support buy call orders
    return [ESupportDirection.DIRECTION_CAll.value]
```

Sources: [abupy/FactorSellBu/ABuFactorSellBase.py:25-29](), [abupy/FactorSellBu/ABuFactorSellBreak.py:27-29]()

## Sell Order Processing

The sell decision flow in Abu involves several steps as illustrated below:

```mermaid
sequenceDiagram
    participant TF as "Trading Framework"
    participant SF as "Sell Factor"
    participant UM as "UMP Manager"
    participant OR as "AbuOrder"
    
    TF->>SF: read_fit_day(today, orders)
    SF->>SF: Filter orders by support_direction
    SF->>SF: fit_day(today, orders)
    SF->>OR: sell_tomorrow(order)
    OR->>SF: make_sell_order(order, day_ind)
    SF->>SF: make_sell_order_ml_feature(day_ind)
    SF->>UM: make_ump_block_decision(ml_feature_dict)
    
    alt Sell not blocked
        UM-->>SF: False (allow sell)
        SF-->>OR: True (proceed with sell)
        OR->>OR: fit_sell_order
        OR->>OR: Update sell_price, sell_date, sell_type
    else Sell blocked
        UM-->>SF: True (block sell)
        SF-->>OR: False (abort sell)
    end
```

Sources: [abupy/FactorSellBu/ABuFactorSellBase.py:73-167](), [abupy/TradeBu/ABuOrder.py:182-220]()

When a sell decision is made:

1. The sell factor calls `sell_tomorrow` or `sell_today` for an order
2. The order is passed through `make_sell_order` which:
   - Generates ML features for the sell decision
   - Consults the UMP (Umpire) system to decide if the sell should proceed
   - If approved, returns `True` to proceed with the sell operation
3. The order's `fit_sell_order` method is called, which:
   - Applies slippage to determine the actual sell price
   - Updates the order with sell information (date, price, type)
   - Determines if the trade was a win or loss

Sources: [abupy/TradeBu/ABuOrder.py:182-220]()

## Built-in Sell Factors

Abu provides several built-in sell factors for common exit strategies:

| Sell Factor Class | Purpose | Key Parameters |
|-------------------|---------|----------------|
| `AbuFactorSellBreak` | Sells when price breaks below a threshold | `xd`: Period for calculating the breakout |
| `AbuFactorSellNDay` | Sells after holding for a specific number of days | `sell_n`: Number of days to hold |
| `AbuFactorAtrNStop` | Sells based on ATR-based stop loss | `stop_loss_n`: ATR multiplier for stop loss |
| `AbuFactorPreAtrNStop` | Pre-defined ATR-based stop loss | `pre_atr_n`: Pre-defined ATR multiplier |
| `AbuFactorCloseAtrNStop` | Close-based ATR stop loss | `close_atr_n`: ATR multiplier for close-based stop |
| `AbuDoubleMaSell` | Sells on moving average crossover | `fast`, `slow`: MA periods |

Sources: [abupy/FactorSellBu/__init__.py:3-25]()

### Example: AbuFactorSellBreak

The `AbuFactorSellBreak` class implements a breakout-based selling strategy:

```python
# Pseudocode for AbuFactorSellBreak
def fit_day(self, today, orders):
    # Sell if today's close is the lowest in xd days
    if today.close == self.kl_pd.close[self.today_ind - self.xd + 1:self.today_ind + 1].min():
        for order in orders:
            self.sell_tomorrow(order)
```

This strategy sells when the price breaks below the lowest price in the defined period (`xd`), signaling a potential downtrend.

Sources: [abupy/FactorSellBu/ABuFactorSellBreak.py:16-41]()

## Creating Custom Sell Factors

To create a custom sell factor, you need to:

1. Subclass either `AbuFactorSellBase` or `AbuFactorSellXD`
2. Implement the required abstract methods
3. Define your sell logic in the `fit_day` method

Here's a template for creating a custom sell factor:

```python
# Example template for custom sell factor
class MyCustomSellFactor(AbuFactorSellBase):
    def _init_self(self, **kwargs):
        # Initialize your parameters
        self.my_param = kwargs['my_param']
        self.sell_type_extra = '{}:{}'.format(self.__class__.__name__, self.my_param)
        
    def support_direction(self):
        # Define which directions you support
        return [ESupportDirection.DIRECTION_CAll.value]
        
    def fit_day(self, today, orders):
        # Implement your sell logic
        for order in orders:
            # Your custom conditions for selling
            if your_sell_condition_here:
                self.sell_tomorrow(order)
```

The key method to implement is `fit_day`, which contains your sell decision logic. This method:
- Receives the current trading day's data and active orders
- Evaluates your custom conditions
- Calls `sell_tomorrow` or `sell_today` for orders that should be sold

Sources: [abupy/FactorSellBu/ABuFactorSellBase.py:111-124]()

## Integration with the Umpire System

Sell factors in Abu integrate with the Umpire (UMP) system, which can block sell decisions based on machine learning models and historical performance:

```mermaid
flowchart LR
    A["Sell Factor"] --> B["make_sell_order"]
    B --> C["make_sell_order_ml_feature"]
    C --> D["ML Features"]
    D --> E["make_ump_block_decision"]
    E --> F["UMP Manager"]
    F --> G["Ump Decision"]
    G --> H{Block?}
    
    H -- Yes --> I["Abort Sell"]
    H -- No --> J["Execute Sell"]
```

The Umpire integration:
1. Generates ML features for the current sell decision
2. Passes these features to the UMP system
3. Based on the UMP decision, either proceeds with or blocks the sell

This allows sell strategies to benefit from machine learning-based decision refinement, potentially improving performance by avoiding poor timing.

Sources: [abupy/FactorSellBu/ABuFactorSellBase.py:126-159]()

## Best Practices

When working with sell factors in Abu, consider these best practices:

1. **Direction Support**: Clearly define which trading directions your sell factor supports to ensure proper filtering of orders.

2. **Parameter Naming**: Follow the convention of including parameter values in `sell_type_extra` for better logging and analysis.

3. **Extensibility**: Design custom factors to be easily configured with different parameters.

4. **UMP Integration**: Consider how your factor can benefit from the UMP decision system and provide meaningful features.

5. **Combine Factors**: Use multiple sell factors together to implement complex exit strategies (e.g., combine time-based exits with stop-loss strategies).

## Conclusion

Sell factors are a foundational component of Abu's trading strategy framework. By separating sell logic into modular, reusable components, Abu enables traders to create sophisticated exit strategies while maintaining clean, maintainable code. The system's integration with machine learning through the UMP system further enhances its capability to make intelligent exit decisions.

For information about the complete trading strategy framework, see [Trading Strategy Framework](#4).

---

# Page: Strategy Examples

# Strategy Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/FactorBuyBu/ABuFactorBuyDM.py](abupy/FactorBuyBu/ABuFactorBuyDM.py)
- [abupy/FactorBuyBu/ABuFactorBuyDemo.py](abupy/FactorBuyBu/ABuFactorBuyDemo.py)
- [abupy/MetricsBu/ABuMetricsBase.py](abupy/MetricsBu/ABuMetricsBase.py)
- [abupy/UtilBu/ABuOsUtil.py](abupy/UtilBu/ABuOsUtil.py)

</details>



This page documents the example trading strategies provided in the Abu Quantitative Trading System. These examples demonstrate how to implement various trading strategies using Abu's factor-based framework and can serve as templates for developing your own custom strategies. For information about the general strategy framework, see [Trading Strategy Framework](#4), and for specific details about buy and sell factors, see [Buy Factors](#4.1) and [Sell Factors](#4.2).

## Strategy Classification in Abu

Abu provides several pre-built strategies that demonstrate different trading approaches. These strategies are organized into different categories based on their trading mechanics and signal generation methods.

```mermaid
flowchart TD
    Strategy["Abu Example Strategies"]
    Strategy --> TechnicalStrategies["Technical Analysis Strategies"]
    Strategy --> TimeBasedStrategies["Time-Based Strategies"]
    Strategy --> PatternStrategies["Pattern Recognition Strategies"]
    Strategy --> MLStrategies["Machine Learning Enhanced Strategies"]
    
    TechnicalStrategies --> DoubleMA["AbuDoubleMaBuy<br>Adaptive Double MA"]
    TechnicalStrategies --> SDBreak["AbuSDBreak<br>Smart Breakout"]
    
    TimeBasedStrategies --> WeekMonth["AbuWeekMonthBuy<br>Regular Interval"]
    
    PatternStrategies --> TwoDay["AbuTwoDayBuy<br>Two-Day Pattern"]
    
    MLStrategies --> BTCDay["AbuBTCDayBuy<br>Bitcoin ML Strategy"]
    MLStrategies --> BreakUmp["AbuFactorBuyBreakUmpDemo<br>ML-Enhanced Breakout"]
```

Sources: 
- [abupy/FactorBuyBu/ABuFactorBuyDM.py]()
- [abupy/FactorBuyBu/ABuFactorBuyDemo.py]()

## Dynamic Adaptive Double Moving Average Strategy

The double moving average strategy is one of the most popular technical analysis methods in quantitative trading. Abu implements an enhanced version that adaptively adjusts its parameters based on market conditions.

### Strategy Mechanics

The `AbuDoubleMaBuy` class implements a golden cross strategy where buy signals are generated when a faster moving average crosses above a slower moving average.

```mermaid
graph TB
    A["Market Data Input"]
    B["Dynamic Parameter Calculation"]
    C["Fast Line Calculation"]
    D["Slow Line Calculation"]
    E["Signal Generation<br>Golden Cross Detection"]
    F["Buy Order Creation"]
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E -- "Fast > Slow" --> F
    E -- "No Cross" --> G["No Action"]
    
    subgraph "Dynamic Parameter Adjustment"
    B1["Calculate market volatility<br>using polynomial fitting"]
    B2["Calculate dynamic slow period<br>based on price changes"]
    B3["Calculate dynamic fast period<br>based on slow period"]
    B1 --> B2 --> B3
    end
    
    B --- B1
```

Sources:
- [abupy/FactorBuyBu/ABuFactorBuyDM.py:24-221]()

### Key Features

1. **Dynamic Slow Line Calculation**: The strategy adaptively determines the slow moving average period based on market volatility.
   - Analyzes recent price changes to find the first period where average volatility exceeds a threshold (default 0.12)
   - Range is configurable (default 10-100 days)

2. **Dynamic Fast Line Calculation**: The fast line period is adaptively determined based on market trends:
   - Market trend complexity is measured by polynomial fitting
   - Simpler trends use shorter periods (e.g., 5% of slow period)
   - More complex trends use longer periods (up to 50% of slow period)

3. **Monthly Parameter Recalculation**: The strategy recalculates its parameters monthly to adapt to changing market conditions.

### Implementation Details

The strategy is implemented in the `AbuDoubleMaBuy` class, which inherits from `AbuFactorBuyXD` and `BuyCallMixin`.

Key methods include:

- `_dynamic_calc_slow()`: Determines slow MA period based on price volatility
- `_dynamic_calc_fast()`: Determines fast MA period based on market complexity 
- `fit_month()`: Updates parameters monthly
- `fit_day()`: Implements the daily buy signal logic (golden cross detection)

Example configuration parameters:

```
fast: Fast MA period (default: dynamic)
slow: Slow MA period (default: dynamic)
resample_max: Maximum slow period (default: 100)
resample_min: Minimum slow period (default: 10)
change_threshold: Volatility threshold (default: 0.12)
```

Sources:
- [abupy/FactorBuyBu/ABuFactorBuyDM.py:27-55]() - Parameter initialization
- [abupy/FactorBuyBu/ABuFactorBuyDM.py:110-182]() - Dynamic slow line calculation
- [abupy/FactorBuyBu/ABuFactorBuyDM.py:68-108]() - Dynamic fast line calculation
- [abupy/FactorBuyBu/ABuFactorBuyDM.py:184-196]() - Monthly parameter update
- [abupy/FactorBuyBu/ABuFactorBuyDM.py:197-216]() - Daily buy signal logic

## Smart Breakout Strategy

The `AbuSDBreak` class implements an enhanced breakout strategy that reduces trading frequency during market volatility for improved stability.

```mermaid
flowchart TD
    A["Market Data"] --> B["Monthly Market Analysis"]
    B --> C{"Is Market<br>Volatile?"}
    C -- "Yes" --> D["Lock Trading"]
    C -- "No" --> E["Allow Trading"]
    
    A --> F["Daily Price Analysis"]
    F --> G{"Is Trading<br>Locked?"}
    G -- "Yes" --> H["No Action"]
    G -- "No" --> I{"Price at xd-day<br>High?"}
    I -- "Yes" --> J["Generate Buy Signal"]
    I -- "No" --> H
    
    subgraph "Market Volatility Analysis"
    B1["Get benchmark's monthly data"]
    B2["Calculate trend line"]
    B3["Determine polynomial fit degree"]
    B4["Compare with threshold"]
    B1 --> B2 --> B3 --> B4
    end
    
    B --- B1
```

Sources:
- [abupy/FactorBuyBu/ABuFactorBuyDemo.py:23-73]()

### Key Features

1. **Market Volatility Detection**: Uses polynomial curve fitting to detect market volatility.
   - Analyzes the benchmark market data for the past month
   - Determines how many polynomial terms needed to represent the trend
   - If more terms needed than threshold (default 2), considers market non-volatile

2. **Trading Lock Mechanism**: Blocks trading during detected volatile periods.

3. **Breakout Signal**: When not locked, generates buy signals when price reaches the highest point in the lookback period.

### Implementation Details

- `fit_month()`: Analyzes monthly data and determines if trading should be locked
- `fit_day()`: Implements the daily breakout signal logic

The strategy uses `AbuTLine` for technical analysis of market trends.

Sources:
- [abupy/FactorBuyBu/ABuFactorBuyDemo.py:37-73]()

## Other Example Strategies

Abu provides several additional example strategies to demonstrate different trading approaches:

### Two-Day Pattern Strategy (`AbuTwoDayBuy`)

A momentum strategy that buys when two consecutive up days occur with the second day having a stronger gain than the first.

```python
# Buy signal logic for AbuTwoDayBuy
if td_change > 0 and 0 < yd_change < td_change:
    # Two consecutive up days with increasing momentum
    return self.buy_tomorrow()
```

Sources:
- [abupy/FactorBuyBu/ABuFactorBuyDemo.py:76-97]()

### Regular Interval Strategy (`AbuWeekMonthBuy`)

Demonstrates a simple time-based strategy that trades at regular intervals:
- Weekly trading: Buys once per week
- Monthly trading: Buys once per month (default)

Sources:
- [abupy/FactorBuyBu/ABuFactorBuyDemo.py:100-114]()

### Machine Learning Enhanced Strategies

Abu provides several examples of how to integrate machine learning with trading strategies:

1. **Bitcoin Trading Strategy (`AbuBTCDayBuy`)**
   - Uses correlation analysis between Bitcoin and traditional stocks
   - Incorporates machine learning to predict large Bitcoin price movements
   - Combines multiple signals for decision making

2. **ML-Enhanced Breakout (`AbuFactorBuyBreakUmpDemo`)**
   - Extends the basic breakout strategy with machine learning "umpires"
   - Uses multiple ML classifiers to validate trade signals
   - Demonstrates how to organize multiple ML models for collaborative decision-making

Sources:
- [abupy/FactorBuyBu/ABuFactorBuyDemo.py:116-139]() - ML-Enhanced Breakout
- [abupy/FactorBuyBu/ABuFactorBuyDemo.py:210-328]() - Bitcoin Trading Strategy

## Strategy Performance Assessment

All strategies in Abu are evaluated using comprehensive metrics to assess their performance.

```mermaid
flowchart LR
    A["Strategy Execution"]
    B["Order Generation"]
    C["Metrics Calculation"]
    D["Performance Visualization"]
    
    A --> B --> C --> D
    
    subgraph "Key Metrics"
    M1["Win Rate"]
    M2["Profit/Loss Ratio"]
    M3["Max Drawdown"]
    M4["Sharpe Ratio"]
    M5["Alpha/Beta"]
    M6["Volatility"]
    end
    
    C --- M1
    C --- M2
    C --- M3
    C --- M4
    C --- M5
    C --- M6
```

The `AbuMetricsBase` class provides methods to analyze strategy performance including:

- Win rate and profit expectation
- Strategy returns vs. benchmark
- Risk-adjusted metrics (Sharpe ratio, volatility)
- Maximum drawdown
- Factor effectiveness analysis

Sources:
- [abupy/MetricsBu/ABuMetricsBase.py:44-538]()

## Implementing Custom Strategies

To create your own strategy, you typically inherit from one of the base classes:

1. **For trend-following strategies**: Extend `AbuFactorBuyXD` (multiple-day analysis)
2. **For day trading strategies**: Extend `AbuFactorBuyTD` (two-day analysis)
3. **For any other strategy**: Extend `AbuFactorBuyBase` directly

The minimal implementation requires:

1. **Initialization**: Override `_init_self(**kwargs)` to set parameters
2. **Signal generation**: Implement `fit_day(today)` to generate buy signals
3. **Optional time-based updates**: Implement `fit_month(today)` for monthly parameter adjustments

```python
# Basic strategy structure
class MyCustomStrategy(AbuFactorBuyBase, BuyCallMixin):
    def _init_self(self, **kwargs):
        # Initialize parameters
        self.my_param = kwargs.pop('my_param', default_value)
        
    def fit_day(self, today):
        # Implement buy signal logic
        if my_buy_condition:
            return self.buy_tomorrow()  # or buy_today()
```

For a complete example of creating custom strategies, refer to the [Buy Factors](#4.1) and [Sell Factors](#4.2) pages.

Sources:
- [abupy/FactorBuyBu/ABuFactorBuyDemo.py:76-114]()

## Best Practices for Strategy Development

1. **Start with example strategies**: Modify existing strategies before building from scratch
2. **Parameter optimization**: Use Abu's grid search capabilities to find optimal parameters
3. **Combine multiple factors**: Use both buy and sell factors for complete strategy development
4. **Evaluate thoroughly**: Test strategies across different market conditions
5. **Consider using the Umpire system**: For filtering false signals using machine learning

For more advanced strategy development techniques, see the [Umpire Decision System](#4.4) and [Machine Learning Models](#8.1) pages.

---

# Page: Umpire Decision System

# Umpire Decision System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/AlphaBu/ABuPickTimeExecute.py](abupy/AlphaBu/ABuPickTimeExecute.py)
- [abupy/CoreBu/ABuParallel.py](abupy/CoreBu/ABuParallel.py)
- [abupy/UmpBu/ABuUmpEdgeDeg.py](abupy/UmpBu/ABuUmpEdgeDeg.py)
- [abupy/UmpBu/ABuUmpEdgeFull.py](abupy/UmpBu/ABuUmpEdgeFull.py)
- [abupy/UmpBu/ABuUmpEdgeMul.py](abupy/UmpBu/ABuUmpEdgeMul.py)
- [abupy/UmpBu/ABuUmpEdgePrice.py](abupy/UmpBu/ABuUmpEdgePrice.py)
- [abupy/UmpBu/ABuUmpEdgeWave.py](abupy/UmpBu/ABuUmpEdgeWave.py)
- [abupy/UmpBu/ABuUmpMainDeg.py](abupy/UmpBu/ABuUmpMainDeg.py)
- [abupy/UmpBu/ABuUmpMainFull.py](abupy/UmpBu/ABuUmpMainFull.py)

</details>



The Umpire Decision System is a machine learning-based decision-making component in the Abu Quantitative Trading System that refines trading decisions generated by buy and sell factors. It acts as an additional layer of verification that can either block or allow orders based on learned patterns from historical trading data. This system helps reduce false signals and improve overall trading strategy performance through pattern recognition and machine learning techniques.

For information about Buy Factors and Sell Factors that generate the initial trading decisions, see [Buy Factors](#4.1) and [Sell Factors](#4.2).

## System Overview

The Umpire Decision System draws its name from sports, where umpires make judgment calls on plays. Similarly, in the Abu system, "umpires" evaluate potential trades and make decisions about their viability. The system consists of two complementary types of umpires:

1. **Main Umpires**: Primary decision makers that evaluate potential trades
2. **Edge Umpires**: Specialized decision makers that focus on edge cases and specific market conditions

Each umpire uses machine learning techniques to analyze features derived from historical trading data, learning which patterns lead to successful trades and which lead to unsuccessful ones.

```mermaid
flowchart TB
    subgraph "Trading Strategy Process"
        A["Trading Signal Generation"]
        B["Umpire Decision System"]
        C["Final Order Execution"]
        
        A --> |"Potential Order"| B
        B --> |"Block/Allow Decision"| C
    end
    
    subgraph "Umpire Types"
        D["Main Umpires"]
        E["Edge Umpires"]
    end
    
    B --- D
    B --- E
```

Sources: [abupy/UmpBu/ABuUmpMainDeg.py](abupy/UmpBu/ABuUmpMainDeg.py), [abupy/UmpBu/ABuUmpEdgeBase.py](abupy/UmpBu/ABuUmpEdgeBase.py)

## Architecture and Components

The Umpire Decision System follows a hierarchical architecture with base classes providing core functionality and specialized subclasses implementing specific feature analyses.

```mermaid
classDiagram
    class AbuUmpMainBase {
        <<abstract>>
        +get_predict_col()
        +make_ump_block_decision()
        +fit()
    }
    
    class AbuUmpEdgeBase {
        <<abstract>>
        +get_predict_col()
        +make_ump_block_decision()
        +fit()
    }
    
    class AbuUmpMainDeg {
        +class_unique_id(): "deg_main"
        +get_fiter_class()
        +get_predict_col()
    }
    
    class AbuUmpMainFull {
        +class_unique_id(): "full_main"
        +get_fiter_class()
        +get_predict_col()
    }
    
    class AbuUmpEdgeDeg {
        +class_unique_id(): "deg_edge"
        +get_fiter_class()
        +get_predict_col()
    }
    
    class AbuUmpEdgePrice {
        +class_unique_id(): "price_edge"
        +get_fiter_class()
        +get_predict_col()
    }
    
    class AbuUmpEdgeWave {
        +class_unique_id(): "wave_edge"
        +get_fiter_class()
        +get_predict_col()
    }
    
    class AbuUmpEdgeMul {
        +class_unique_id(): "mul_edge"
        +get_fiter_class()
        +get_predict_col()
    }
    
    class AbuUmpEdgeFull {
        +class_unique_id(): "full_edge"
        +get_fiter_class()
        +get_predict_col()
    }
    
    AbuUmpMainBase <|-- AbuUmpMainDeg
    AbuUmpMainBase <|-- AbuUmpMainFull
    
    AbuUmpEdgeBase <|-- AbuUmpEdgeDeg
    AbuUmpEdgeBase <|-- AbuUmpEdgePrice
    AbuUmpEdgeBase <|-- AbuUmpEdgeWave
    AbuUmpEdgeBase <|-- AbuUmpEdgeMul
    AbuUmpEdgeBase <|-- AbuUmpEdgeFull
```

Sources: [abupy/UmpBu/ABuUmpMainDeg.py](abupy/UmpBu/ABuUmpMainDeg.py), [abupy/UmpBu/ABuUmpMainFull.py](abupy/UmpBu/ABuUmpMainFull.py), [abupy/UmpBu/ABuUmpEdgeDeg.py](abupy/UmpBu/ABuUmpEdgeDeg.py), [abupy/UmpBu/ABuUmpEdgePrice.py](abupy/UmpBu/ABuUmpEdgePrice.py), [abupy/UmpBu/ABuUmpEdgeWave.py](abupy/UmpBu/ABuUmpEdgeWave.py), [abupy/UmpBu/ABuUmpEdgeMul.py](abupy/UmpBu/ABuUmpEdgeMul.py), [abupy/UmpBu/ABuUmpEdgeFull.py](abupy/UmpBu/ABuUmpEdgeFull.py)

### Main Umpires

Main umpires provide the primary decision-making capability in the system. They evaluate potential trades based on broader patterns and statistical models. 

Key main umpire implementations include:

1. **AbuUmpMainDeg**: Uses trend angle features to evaluate trades
2. **AbuUmpMainFull**: Uses a comprehensive set of features including trend angles, price ranks, wave scores, and jump patterns

Main umpires work at the higher level of the decision process, making an initial judgment about whether a potential trade has merit.

Sources: [abupy/UmpBu/ABuUmpMainDeg.py](abupy/UmpBu/ABuUmpMainDeg.py), [abupy/UmpBu/ABuUmpMainFull.py](abupy/UmpBu/ABuUmpMainFull.py)

### Edge Umpires

Edge umpires provide specialized decision-making based on specific market conditions or "edge cases." They complement the main umpires by focusing on particular aspects of the market data.

Key edge umpire implementations include:

1. **AbuUmpEdgeDeg**: Evaluates trades based on trend angle features
2. **AbuUmpEdgePrice**: Evaluates trades based on price rank features
3. **AbuUmpEdgeWave**: Evaluates trades based on price wave features
4. **AbuUmpEdgeMul**: Uses a select combination of key features
5. **AbuUmpEdgeFull**: Uses all available features for comprehensive evaluation

Edge umpires can be especially useful in avoiding trades during difficult market conditions or finding opportunities in specific situations that the main umpires might miss.

Sources: [abupy/UmpBu/ABuUmpEdgeDeg.py](abupy/UmpBu/ABuUmpEdgeDeg.py), [abupy/UmpBu/ABuUmpEdgePrice.py](abupy/UmpBu/ABuUmpEdgePrice.py), [abupy/UmpBu/ABuUmpEdgeWave.py](abupy/UmpBu/ABuUmpEdgeWave.py), [abupy/UmpBu/ABuUmpEdgeMul.py](abupy/UmpBu/ABuUmpEdgeMul.py), [abupy/UmpBu/ABuUmpEdgeFull.py](abupy/UmpBu/ABuUmpEdgeFull.py)

## Feature Engineering

The Umpire Decision System relies on various features extracted from financial time series data. These features help the umpires identify patterns that correlate with successful or unsuccessful trades.

### Feature Types

The system uses the following types of features:

| Feature Type | Description | Representative Class | Example Features |
|--------------|-------------|----------------------|------------------|
| Trend Angle | Angular measurements of price trends over different time periods | AbuFeatureDeg | buy_deg_ang21, buy_deg_ang42, buy_deg_ang60, buy_deg_ang252 |
| Price Rank | Relative price ranking over different time windows | AbuFeaturePrice | buy_price_rank60, buy_price_rank90, buy_price_rank120, buy_price_rank252 |
| Wave Score | Metrics related to price volatility and wave patterns | AbuFeatureWave | buy_wave_score1, buy_wave_score2, buy_wave_score3 |
| ATR | Average True Range-based volatility metrics | AbuFeatureAtr | buy_atr_std |
| Jump | Metrics related to price gaps and jumps | AbuFeatureJump | buy_jump_up_power, buy_jump_down_power, buy_diff_up_days, buy_diff_down_days |

The following diagram shows how features flow through the umpire decision system:

```mermaid
flowchart LR
    subgraph "Feature Engineering"
        A1["AbuFeatureDeg"]
        A2["AbuFeaturePrice"]
        A3["AbuFeatureWave"]
        A4["AbuFeatureAtr"]
        A5["AbuFeatureJump"]
    end
    
    subgraph "Main Umpires"
        B1["AbuUmpMainDeg"]
        B2["AbuUmpMainFull"]
    end
    
    subgraph "Edge Umpires"
        C1["AbuUmpEdgeDeg"]
        C2["AbuUmpEdgePrice"]
        C3["AbuUmpEdgeWave"]
        C4["AbuUmpEdgeMul"]
        C5["AbuUmpEdgeFull"]
    end
    
    A1 --> B1
    A1 --> B2
    A2 --> B2
    A3 --> B2
    A4 --> B2
    A5 --> B2
    
    A1 --> C1
    A1 --> C4
    A1 --> C5
    A2 --> C2
    A2 --> C4
    A2 --> C5
    A3 --> C3
    A3 --> C4
    A3 --> C5
    A4 --> C4
    A4 --> C5
```

Sources: [abupy/UmpBu/ABuUmpMainFull.py:40-45](abupy/UmpBu/ABuUmpMainFull.py), [abupy/UmpBu/ABuUmpEdgeFull.py:41-46](abupy/UmpBu/ABuUmpEdgeFull.py)

### Feature Extraction Example

For a concrete example, let's look at how `AbuUmpEdgeDeg` extracts trend angle features:

```python
# Inside UmpDegFiter.make_xy method
filter_list = ['profit', 'profit_cg']
cols = AbuFeatureDeg().get_feature_ump_keys(ump_cls=AbuUmpEdgeDeg)
# filter_list becomes: ['profit', 'profit_cg', 'buy_deg_ang42', 'buy_deg_ang252', 'buy_deg_ang60', 'buy_deg_ang21']
filter_list.extend(cols)

# Extract the features from historical order data
deg_df = self.order_has_ret.filter(filter_list)
```

The extracted features are used to train a machine learning model that will later evaluate potential trades.

Sources: [abupy/UmpBu/ABuUmpEdgeDeg.py:27-94](abupy/UmpBu/ABuUmpEdgeDeg.py)

## Decision Making Process

The umpire decision-making process follows these key steps:

1. **Training Phase**:
   - Historical trades are analyzed
   - Features are extracted from successful and unsuccessful trades
   - Machine learning models are trained to classify good vs. bad trades

2. **Prediction Phase**:
   - When a trading signal is generated by buy/sell factors
   - The same features are extracted for the current market conditions
   - The trained models evaluate these features
   - A decision is made to allow or block the trade

The core decision-making logic is in the `make_ump_block_decision` method, which evaluates potential trades based on the trained models.

```mermaid
flowchart TB
    A["Trading Signal from Buy/Sell Factors"] --> B["Feature Extraction"]
    B --> C["Main Umpire Evaluation"]
    C --> D{"Block or Allow?"}
    
    D -->|"Allow"| E["Edge Umpire Evaluation"]
    D -->|"Block"| H["Signal Rejected"]
    
    E --> F{"Block or Allow?"}
    F -->|"Allow"| G["Signal Accepted"]
    F -->|"Block"| H
```

Sources: [abupy/UmpBu/ABuUmpMainDeg.py:27-92](abupy/UmpBu/ABuUmpMainDeg.py), [abupy/UmpBu/ABuUmpEdgeDeg.py:27-94](abupy/UmpBu/ABuUmpEdgeDeg.py)

## Parallel Processing

The Umpire Decision System supports parallel processing for performance optimization. When analyzing multiple trading strategies or symbols, the system can distribute the workload across multiple processes.

```python
# Inside _do_pick_time_work function in ABuPickTimeExecute.py
# Creating a worker that will use umpires internally
pick_timer_worker = AbuPickTimeWorker(capital, kl_pd, benchmark, buy_factors, sell_factors)
if show_pg:
    pick_timer_worker.enable_task_pg()
pick_timer_worker.fit()
```

The parallelization is handled by the `ABuParallel` module, which provides a unified interface for parallel execution across different platforms.

Sources: [abupy/AlphaBu/ABuPickTimeExecute.py:46-77](abupy/AlphaBu/ABuPickTimeExecute.py), [abupy/CoreBu/ABuParallel.py:38-98](abupy/CoreBu/ABuParallel.py)

## Integration with Buy and Sell Factors

The Umpire Decision System is tightly integrated with the Buy and Sell Factors in the Abu Quantitative Trading System. Here's how they work together:

1. Buy Factors generate potential buy signals
2. Umpires evaluate these signals and decide whether to allow them
3. If allowed, orders are created
4. Sell Factors generate potential sell signals for existing positions
5. Umpires evaluate these signals and decide whether to allow them

This integration creates a robust decision-making pipeline that combines rule-based strategies (factors) with machine learning-based verification (umpires).

```mermaid
sequenceDiagram
    participant BF as "Buy Factors"
    participant UM as "Umpire System"
    participant SF as "Sell Factors"
    participant TS as "Trading System"
    
    BF->>UM: Generate Buy Signal
    UM->>UM: Evaluate with Main Umpire
    alt Signal Passes Main Umpire
        UM->>UM: Evaluate with Edge Umpire
        alt Signal Passes Edge Umpire
            UM->>TS: Allow Buy Order
            TS->>TS: Execute Buy
            Note over TS: Position Opened
            
            SF->>UM: Generate Sell Signal
            UM->>UM: Evaluate with Main Umpire
            alt Signal Passes Main Umpire
                UM->>UM: Evaluate with Edge Umpire
                alt Signal Passes Edge Umpire
                    UM->>TS: Allow Sell Order
                    TS->>TS: Execute Sell
                    Note over TS: Position Closed
                else
                    UM->>TS: Block Sell Order
                    Note over TS: Hold Position
                end
            else
                UM->>TS: Block Sell Order
                Note over TS: Hold Position
            end
        else
            UM->>TS: Block Buy Order
            Note over TS: No Position Opened
        end
    else
        UM->>TS: Block Buy Order
        Note over TS: No Position Opened
    end
```

Sources: [abupy/AlphaBu/ABuPickTimeExecute.py:46-77](abupy/AlphaBu/ABuPickTimeExecute.py)

## Specialized Umpire Types

The system includes several specialized umpires, each focusing on different aspects of market data:

### AbuUmpMainDeg

This main umpire focuses on trend angle features. It evaluates the directionality of price movements over different time periods.

Example features:
- buy_deg_ang21: Trend angle over 21 days
- buy_deg_ang42: Trend angle over 42 days
- buy_deg_ang60: Trend angle over 60 days
- buy_deg_ang252: Trend angle over 252 days (approximately one trading year)

Sources: [abupy/UmpBu/ABuUmpMainDeg.py:95-119](abupy/UmpBu/ABuUmpMainDeg.py)

### AbuUmpMainFull

This comprehensive main umpire combines all available feature types to make decisions.

Example features include trend angles, price ranks, wave scores, ATR metrics, and jump indicators, combining for a total of 16 different features.

Sources: [abupy/UmpBu/ABuUmpMainFull.py:143-180](abupy/UmpBu/ABuUmpMainFull.py)

### AbuUmpEdgePrice

This edge umpire focuses specifically on price rank features:

- buy_price_rank60: Price rank over 60 days
- buy_price_rank90: Price rank over 90 days
- buy_price_rank120: Price rank over 120 days
- buy_price_rank252: Price rank over 252 days

Sources: [abupy/UmpBu/ABuUmpEdgePrice.py:99-123](abupy/UmpBu/ABuUmpEdgePrice.py)

### AbuUmpEdgeWave

This edge umpire evaluates price volatility patterns using wave score features:

- buy_wave_score1: First wave score metric
- buy_wave_score2: Second wave score metric
- buy_wave_score3: Third wave score metric

Sources: [abupy/UmpBu/ABuUmpEdgeWave.py:98-122](abupy/UmpBu/ABuUmpEdgeWave.py)

## Summary

The Umpire Decision System is a key component of the Abu Quantitative Trading System that provides machine learning-based verification of trading signals. By analyzing patterns in historical trade data, it helps improve trading strategy performance by reducing false signals and identifying high-probability trades.

The system's flexible architecture supports various feature types and specialized umpires, allowing traders to customize the decision-making process according to their trading strategies and market conditions.

When integrated with Buy and Sell Factors, the Umpire Decision System creates a robust trading decision pipeline that combines rule-based strategies with machine learning-based verification, leading to more informed trading decisions.

---

# Page: Order Management and Execution

# Order Management and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/FactorBuyBu/ABuFactorBuyBreak.py](abupy/FactorBuyBu/ABuFactorBuyBreak.py)
- [abupy/FactorSellBu/ABuFactorSellBreak.py](abupy/FactorSellBu/ABuFactorSellBreak.py)
- [abupy/FactorSellBu/__init__.py](abupy/FactorSellBu/__init__.py)
- [abupy/RomDataBu/futures_gb.csv](abupy/RomDataBu/futures_gb.csv)
- [abupy/TradeBu/ABuOrder.py](abupy/TradeBu/ABuOrder.py)
- [abupy/TradeBu/ABuTradeExecute.py](abupy/TradeBu/ABuTradeExecute.py)

</details>



This document describes the order management and execution systems in the Abu Quantitative Trading System. It explains how orders are created, managed, and executed within the quantitative trading framework, as well as how the system handles different market types and position sizing. For details on strategy implementation that generates trading signals, see [Trading Strategy Framework](#4).

## System Overview

The order management and execution system is responsible for:
- Creating and tracking trading orders based on signals from buy/sell factors
- Managing order lifecycle from creation to execution
- Handling market-specific trading requirements
- Converting orders into actions for capital management
- Calculating trade profits and performance metrics

```mermaid
flowchart TB
    subgraph "Order Lifecycle"
        BuySignal["Buy Signal\nfrom Factor"] --> |"fit_buy_order()"|BuyOrder["Buy Order\nCreated"]
        BuyOrder --> |"Held until\nsell signal"|ActiveOrder["Active Order\n(sell_type='keep')"]
        ActiveOrder --> |"fit_sell_order()"|SellOrder["Sell Order\nExecuted"]
    end

    subgraph "Order Processing"
        Orders["AbuOrder\nCollection"] --> |"make_orders_pd()"|OrdersPD["Orders DataFrame"]
        OrdersPD --> |"transform_action()"|ActionPD["Action Timeline"]
        ActionPD --> |"apply_action_to_capital()"|Capital["Capital Management"]
    end

    BuySignal -.-> |"Generates"|Orders
    SellOrder -.-> |"Updates"|Orders
```

Sources: [abupy/TradeBu/ABuOrder.py:40-232](), [abupy/TradeBu/ABuTradeExecute.py:24-41]()

## Order Management

The order management system is centered around the `AbuOrder` class, which represents a complete trading order with both buy and sell information.

### Order Structure

The `AbuOrder` class maintains all the information about a trading order through its lifecycle:

```mermaid
classDiagram
    class AbuOrder {
        order_deal: bool
        buy_symbol: str
        buy_date: int
        buy_factor: str
        buy_factor_class: str
        buy_price: float
        buy_cnt: float
        buy_pos: str
        buy_type_str: str
        expect_direction: int
        sell_date: int
        sell_type: str
        keep_days: int
        sell_price: float
        sell_type_extra: str
        ml_features: object
        fit_buy_order()
        fit_sell_order()
    }
```

Key attributes:
- `order_deal`: Indicates if the order is active
- `buy_symbol`: Trading symbol
- `buy_date`: Date of purchase
- `buy_price`: Purchase price
- `buy_cnt`: Quantity purchased
- `sell_date`: Date of sale
- `sell_price`: Sale price
- `sell_type`: Order status ('keep', 'win', or 'loss')

Sources: [abupy/TradeBu/ABuOrder.py:40-48]()

### Order Creation Process

When a buy factor identifies a trading opportunity, it creates an order through the following process:

```mermaid
sequenceDiagram
    participant BF as Buy Factor
    participant AO as AbuOrder
    participant SC as Slippage Class
    participant PC as Position Class
    participant MM as Market Module

    BF->>AO: fit_buy_order(day_ind, factor_object)
    AO->>SC: fact = slippage_class(kl_pd_buy, factor_name)
    SC->>AO: bp = fact.fit()
    
    alt bp < np.inf
        AO->>PC: position = position_class(...)
        PC->>AO: bc = position.fit_position(factor_object)
        
        alt Valid position size
            AO->>MM: Get minimum trading unit
            MM->>AO: Return min_cnt
            AO->>AO: Adjust buy_cnt to market rules
            
            alt buy_cnt >= min_cnt
                AO->>AO: Set order attributes
                AO->>AO: order_deal = True
            end
        end
    end
```

Sources: [abupy/TradeBu/ABuOrder.py:53-181]()

### Market-Specific Rules

The system handles different markets with specific trading rules:

| Market | Minimum Trading Unit | Adjustment Method |
|--------|---------------------|-------------------|
| US Stock | 1 share | No adjustment needed |
| Cryptocurrency | 0.01 unit | Round to 3 decimal places |
| China A-Shares | 100 shares/lot | Round down to nearest lot |
| Hong Kong | Variable by stock | Query from AbuHkUnit and round down |
| China Futures | Variable by contract | Query from AbuFuturesCn and round down |
| US Options | 100 shares/contract | Round down to nearest contract |
| Global Futures | Variable by contract | Query from AbuFuturesGB and round down |

Sources: [abupy/TradeBu/ABuOrder.py:101-140](), [abupy/RomDataBu/futures_gb.csv:1-21]()

### Order Completion

When a sell factor identifies a selling opportunity, it updates the order with sell information:

```mermaid
sequenceDiagram
    participant SF as Sell Factor
    participant AO as AbuOrder
    participant SC as Slippage Class

    SF->>AO: fit_sell_order(day_ind, factor_object)
    
    alt sell_type == 'keep'
        AO->>SF: make_sell_order(order, day_ind)
        
        alt make_sell_order returns True
            AO->>SC: slippage_class(kl_pd_sell, factor_name)
            SC->>AO: sell_price = fact.fit()
            
            alt sell_price != -np.inf
                AO->>AO: Set sell_price, sell_type_extra
                AO->>AO: Determine sell_type (win/loss)
                AO->>AO: Set sell_date
            end
        end
    end
```

Sources: [abupy/TradeBu/ABuOrder.py:182-219]()

## Order Execution

The order execution system processes completed orders and applies them to capital management:

### Order to DataFrame Conversion

The `make_orders_pd` function converts a collection of `AbuOrder` objects into a pandas DataFrame for easier analysis:

```mermaid
flowchart LR
    Orders["AbuOrder\nCollection"] --> OrdersPD["Orders DataFrame\nColumns: buy_date, buy_price,\nbuy_cnt, sell_date, sell_price,\nsell_type, profit, result"]
```

Key added columns:
- `profit`: Calculated profit for each order
- `result`: Indicates win (1), loss (-1), or ongoing (0)

Sources: [abupy/TradeBu/ABuTradeExecute.py:43-97]()

### Action Timeline Creation

The `transform_action` function converts order information into a chronological sequence of buy and sell actions:

```mermaid
flowchart TB
    OrdersPD["Orders DataFrame"] --> |"Extract buy actions"|BuyActions["Buy Actions"]
    OrdersPD --> |"Extract sell actions"|SellActions["Sell Actions"]
    BuyActions --> |"Concatenate"|ActionPD["Action Timeline\nColumns: Date, Price, Cnt,\nsymbol, Direction, action"]
    SellActions --> |"Concatenate"|ActionPD
    ActionPD --> |"Sort by Date and action"|SortedActionPD["Sorted Action Timeline"]
```

This timeline represents the exact sequence of trading activities in chronological order.

Sources: [abupy/TradeBu/ABuTradeExecute.py:100-138]()

### Capital Application

The `apply_action_to_capital` function applies the action timeline to a capital management object:

```mermaid
flowchart TB
    ActionPD["Action Timeline"] --> |"apply_init_kl()"|CapitalInit["Initialize Capital\nHoldings Columns"]
    CapitalInit --> |"apply_action()"|DealActions["Apply Each Action\nwith Deal Flag"]
    DealActions --> |"apply_kl()"|UpdatedCapital["Updated Capital\nTime Series"]
    UpdatedCapital --> |"Calculate"|FinalCapital["Final Capital with\nstocks_blance and\ncapital_blance columns"]
```

This process:
1. Initializes capital holdings for each symbol
2. Processes each buy/sell action to update capital
3. Updates the capital time series with current holdings values
4. Calculates total portfolio value (cash + securities)

Sources: [abupy/TradeBu/ABuTradeExecute.py:141-178]()

## Integration with Trading Strategies

The order management and execution system integrates with the buy and sell factors to create a complete trading system:

```mermaid
flowchart TB
    subgraph "Buy Factors"
        BuyBreak["AbuFactorBuyBreak"]
        DoubleMaBuy["AbuDoubleMaBuy"]
        OtherBuy["Other Buy Factors"]
    end

    subgraph "Order Management"
        BuyOrder["fit_buy_order()"]
        SellOrder["fit_sell_order()"]
        OrderCollection["AbuOrder Collection"]
    end

    subgraph "Sell Factors"
        SellBreak["AbuFactorSellBreak"]
        NDay["AbuFactorSellNDay"]
        OtherSell["Other Sell Factors"]
    end

    subgraph "Execution"
        make_orders_pd["make_orders_pd()"]
        transform_action["transform_action()"]
        apply_to_capital["apply_action_to_capital()"]
    end

    BuyBreak --> |"Creates"|BuyOrder
    DoubleMaBuy --> |"Creates"|BuyOrder
    OtherBuy --> |"Creates"|BuyOrder
    
    BuyOrder --> OrderCollection
    
    SellBreak --> |"Updates"|SellOrder
    NDay --> |"Updates"|SellOrder
    OtherSell --> |"Updates"|SellOrder
    
    SellOrder --> OrderCollection
    
    OrderCollection --> make_orders_pd
    make_orders_pd --> transform_action
    transform_action --> apply_to_capital
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBreak.py:17-42](), [abupy/FactorSellBu/ABuFactorSellBreak.py:16-41](), [abupy/FactorSellBu/__init__.py:1-25]()

## Simple Profit Calculation

For quick analysis, the system provides a simple profit calculation function that doesn't consider transaction fees:

```python
def calc_simple_profit(orders, kl_pd):
    all_profit = 0
    now_price = kl_pd[-1:].close
    for order in orders:
        if order.sell_type == 'keep':
            # For orders not yet sold, use current price
            all_profit += (now_price - order.buy_price) * order.buy_cnt * order.expect_direction
        else:
            # For completed orders, use sell price
            all_profit += (order.sell_price - order.buy_price) * order.buy_cnt * order.expect_direction
    return all_profit
```

This calculation handles both completed orders and orders still active in the portfolio.

Sources: [abupy/TradeBu/ABuTradeExecute.py:24-40]()

## Summary

The Order Management and Execution system in Abu provides a complete framework for:

1. Creating orders based on buy signals
2. Updating orders based on sell signals
3. Handling market-specific trading rules
4. Converting orders into a chronological action timeline
5. Applying actions to capital management
6. Calculating profits and performance metrics

This system serves as the bridge between trading strategy signals and portfolio management, ensuring that trading decisions are properly executed according to market rules and capital constraints.

---

# Page: Order Creation and Lifecycle

# Order Creation and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/FactorBuyBu/ABuFactorBuyBreak.py](abupy/FactorBuyBu/ABuFactorBuyBreak.py)
- [abupy/FactorSellBu/ABuFactorSellBreak.py](abupy/FactorSellBu/ABuFactorSellBreak.py)
- [abupy/FactorSellBu/__init__.py](abupy/FactorSellBu/__init__.py)
- [abupy/RomDataBu/futures_gb.csv](abupy/RomDataBu/futures_gb.csv)
- [abupy/TradeBu/ABuOrder.py](abupy/TradeBu/ABuOrder.py)
- [abupy/TradeBu/ABuTradeExecute.py](abupy/TradeBu/ABuTradeExecute.py)

</details>



This document explains how trading orders are created, managed, and executed within the Abu Quantitative Trading System. Orders represent the fundamental trading actions (buys and sells) generated by the system's trading strategies. This page focuses on the internal mechanics of order objects, their creation, and their lifecycle from initiation to completion. For information about position sizing and risk management, see [Position Sizing and Risk Management](#5.2).

## Order Representation

In the Abu Quantitative Trading System, orders are represented by the `AbuOrder` class. This class encapsulates all information about a trade, including buy and sell details.

```mermaid
classDiagram
    class AbuOrder {
        +boolean order_deal
        +string buy_symbol
        +int buy_date
        +string buy_factor
        +string buy_factor_class
        +float buy_price
        +float buy_cnt
        +string buy_pos
        +string buy_type_str
        +float expect_direction
        +int sell_date
        +string sell_type
        +int keep_days
        +float sell_price
        +string sell_type_extra
        +object ml_features
        +fit_buy_order(day_ind, factor_object)
        +fit_sell_order(day_ind, factor_object)
    }
```

The `AbuOrder` class uses `__slots__` to optimize memory usage because trading strategies may generate millions of order instances, especially during optimization or large-scale backtesting.

Sources: [abupy/TradeBu/ABuOrder.py:40-48]()

## Order Lifecycle

Orders in Abu go through a well-defined lifecycle from creation to completion.

```mermaid
stateDiagram-v2
    [*] --> Created: AbuOrder instantiated
    Created --> BuySignal: Buy factor triggers
    BuySignal --> Filled: fit_buy_order
    Filled --> HoldingPosition: sell_type = 'keep'
    HoldingPosition --> HoldingPosition: No sell signal
    HoldingPosition --> SellSignal: Sell factor triggers
    SellSignal --> Completed: fit_sell_order
    Completed --> WinTrade: sell_type = 'win'
    Completed --> LossTrade: sell_type = 'loss'
    WinTrade --> [*]
    LossTrade --> [*]
```

Sources: [abupy/TradeBu/ABuOrder.py:49-232]()

## Order Creation Process

Orders are created when buy factors generate trading signals. The process involves the following steps:

1. A buy factor (subclass of `AbuFactorBuyBase`) analyzes market data 
2. When the factor's conditions are met, it calls `buy_tomorrow()` or `buy_today()`
3. These methods create a new `AbuOrder` instance
4. The `fit_buy_order` method is called on this instance to populate its buy details

```mermaid
sequenceDiagram
    participant BF as "Buy Factor"
    participant O as "AbuOrder"
    participant S as "Slippage Class"
    participant P as "Position Class"
    
    BF->>BF: Analyze market data
    BF->>BF: Detect buy signal
    BF->>O: Create new order
    BF->>O: Call fit_buy_order()
    O->>S: Instantiate slippage class
    S->>O: Return buy price (bp)
    O->>P: Instantiate position class
    P->>O: Calculate buy count (bc)
    O->>O: Adjust buy count to market rules
    O->>O: Set order details
    Note over O: buy_symbol, buy_date, buy_factor,<br>buy_price, buy_cnt, etc.
    O->>O: order_deal = True
```

Sources: [abupy/TradeBu/ABuOrder.py:53-181](), [abupy/FactorBuyBu/ABuFactorBuyBreak.py:27-43]()

## Buy Order Example

Below is an example of how a specific buy factor (`AbuFactorBuyBreak`) creates a buy order when it detects a price breakout:

1. The factor checks if today's close price equals the maximum price over the last `xd` days
2. If the condition is met, it calls `buy_tomorrow()` which creates an order

```python
def fit_day(self, today):
    # Ignore days before we have enough history
    if self.today_ind < self.xd - 1:
        return None
    
    # If today's close price equals the maximum price over xd days
    if today.close == self.kl_pd.close[self.today_ind - self.xd + 1:self.today_ind + 1].max():
        self.skip_days = self.xd
        # Create buy order for the next day
        return self.buy_tomorrow()
    return None
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBreak.py:27-43]()

## Order Configuration

During order creation, the system configures various order parameters:

1. **Price determination**: Uses a slippage model to determine the actual buy price
2. **Position sizing**: Calculates the number of shares/contracts to buy
3. **Market-specific adjustments**: Adjusts quantities based on minimum trading units

Different markets have different minimum trading units:

| Market               | Minimum Trading Unit | Notes                          |
|----------------------|----------------------|--------------------------------|
| US Stocks            | 1 share              | Single share trading           |
| Cryptocurrency       | 0.01 unit            | Supports fractional units      |
| Chinese A-Shares     | 100 shares           | Trading in lots of 100         |
| Hong Kong Stocks     | Variable             | Based on AbuHkUnit table       |
| US Options           | 100 shares           | 1 contract = 100 shares        |
| CN/Global Futures    | Variable             | Based on contract specifications|

Sources: [abupy/TradeBu/ABuOrder.py:101-143](), [abupy/RomDataBu/futures_gb.csv:1-21]()

## Order Completion

Orders remain in the "keep" state until a sell signal is generated. The sell signal completion process involves:

1. A sell factor (subclass of `AbuFactorSellBase`) analyzes market data
2. When the factor's conditions are met, it calls `sell_tomorrow()` or `sell_today()`
3. These methods call `fit_sell_order` on the order instance
4. The order's sell details are populated and its state changes to "win" or "loss"

```mermaid
sequenceDiagram
    participant SF as "Sell Factor"
    participant O as "AbuOrder"
    participant S as "Slippage Class"
    
    SF->>SF: Analyze market data
    SF->>SF: Detect sell signal
    SF->>O: Call fit_sell_order()
    O->>O: Check if order is still active
    O->>SF: Call make_sell_order() for validation
    SF->>O: Confirm sell order
    O->>S: Instantiate slippage class
    S->>O: Return sell price
    O->>O: Set sell_price
    O->>O: Set sell_date
    O->>O: Determine sell_type (win/loss)
    Note over O: Order is now complete
```

Sources: [abupy/TradeBu/ABuOrder.py:182-219](), [abupy/FactorSellBu/ABuFactorSellBreak.py:31-41]()

## Sell Order Example

Below is an example of how a specific sell factor (`AbuFactorSellBreak`) triggers an order completion when it detects a price breakdown:

1. The factor checks if today's close price equals the minimum price over the last `xd` days
2. If the condition is met, it calls `sell_tomorrow()` for all relevant orders

```python
def fit_day(self, today, orders):
    # If today's close price equals the minimum price over xd days
    if today.close == self.kl_pd.close[self.today_ind - self.xd + 1:self.today_ind + 1].min():
        for order in orders:
            self.sell_tomorrow(order)
```

Sources: [abupy/FactorSellBu/ABuFactorSellBreak.py:31-41]()

## Order Result Determination

When an order is completed, its result (win or loss) is determined based on:

1. The buy type (call or put) representing long or short positions
2. The relationship between buy and sell prices

For long positions (buy_type_str = 'call'):
- Win if sell_price > buy_price
- Loss if sell_price < buy_price

For short positions (buy_type_str = 'put'):
- Win if sell_price < buy_price
- Loss if sell_price > buy_price

Sources: [abupy/TradeBu/ABuOrder.py:212-218]()

## Order Processing and Analysis

After orders are created and eventually completed, they are processed for analysis:

1. Orders are converted to pandas DataFrames using `make_orders_pd`
2. Order actions (buys and sells) are extracted using `transform_action`
3. Actions are applied to capital using `apply_action_to_capital`

```mermaid
flowchart TD
    A["Orders (AbuOrder Objects)"] --> B["make_orders_pd()"]
    B --> C["orders_pd (DataFrame)"]
    C --> D["transform_action()"]
    D --> E["action_pd (DataFrame)"]
    E --> F["apply_action_to_capital()"]
    F --> G["Capital Object Updated"]
    G --> H["Performance Analysis"]
```

Sources: [abupy/TradeBu/ABuTradeExecute.py:43-97](), [abupy/TradeBu/ABuTradeExecute.py:100-138](), [abupy/TradeBu/ABuTradeExecute.py:141-178]()

## Order Features and Structure

The `AbuOrder` class stores comprehensive information about a trade:

1. **Buy Information**:
   - `buy_symbol`: The symbol being traded
   - `buy_date`: The date of the buy
   - `buy_factor`: The name of the factor that generated the buy signal
   - `buy_factor_class`: The class name of the buy factor
   - `buy_price`: The execution price
   - `buy_cnt`: The quantity purchased
   - `buy_pos`: The position management class used
   - `buy_type_str`: The order type ('call' for long, 'put' for short)
   - `expect_direction`: The expected market direction

2. **Sell Information**:
   - `sell_date`: The date of the sell (null if still held)
   - `sell_type`: The status of the order ('keep', 'win', or 'loss')
   - `keep_days`: The number of days the position has been held
   - `sell_price`: The execution price (null if still held)
   - `sell_type_extra`: Additional information about the sell

3. **Additional Features**:
   - `ml_features`: Machine learning features associated with the order
   - `order_deal`: Whether the order has been filled

Sources: [abupy/TradeBu/ABuOrder.py:40-48]()

## Integration with the Backtesting System

Orders are a core component of the backtesting system, integrating with other parts:

```mermaid
flowchart TB
    subgraph "Strategy Components"
        BF["Buy Factors"]
        SF["Sell Factors"]
        U["Umpire System"]
    end
    
    subgraph "Order Management"
        O["AbuOrder Objects"]
        OP["orders_pd DataFrame"]
        AP["action_pd DataFrame"]
    end
    
    subgraph "Capital Management"
        C["Capital Object"]
        CB["capital_pd DataFrame"]
    end
    
    subgraph "Performance Analysis"
        M["Performance Metrics"]
        V["Visualization"]
    end
    
    BF --> |"fit_buy_order()"| O
    SF --> |"fit_sell_order()"| O
    U --> |"Influence"| BF
    U --> |"Influence"| SF
    
    O --> |"make_orders_pd()"| OP
    OP --> |"transform_action()"| AP
    AP --> |"apply_action_to_capital()"| C
    
    C --> |"Update"| CB
    CB --> M
    M --> V
```

Sources: [abupy/TradeBu/ABuTradeExecute.py:24-178]()

## Conclusion

The order creation and lifecycle system in Abu provides a robust framework for:

1. Converting strategy signals into concrete trade actions
2. Handling the full lifecycle of trades from inception to completion
3. Adapting to different market rules and trading units
4. Providing detailed trade information for performance analysis

This system forms the core of Abu's backtesting engine, translating abstract trading strategies into concrete trading actions that can be analyzed and evaluated.

---

# Page: Position Sizing and Risk Management

# Position Sizing and Risk Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/FactorBuyBu/ABuFactorBuyBase.py](abupy/FactorBuyBu/ABuFactorBuyBase.py)
- [abupy/FactorBuyBu/ABuFactorBuyBreak.py](abupy/FactorBuyBu/ABuFactorBuyBreak.py)
- [abupy/FactorBuyBu/__init__.py](abupy/FactorBuyBu/__init__.py)
- [abupy/FactorSellBu/ABuFactorSellBase.py](abupy/FactorSellBu/ABuFactorSellBase.py)
- [abupy/FactorSellBu/ABuFactorSellBreak.py](abupy/FactorSellBu/ABuFactorSellBreak.py)
- [abupy/FactorSellBu/__init__.py](abupy/FactorSellBu/__init__.py)
- [abupy/RomDataBu/futures_gb.csv](abupy/RomDataBu/futures_gb.csv)
- [abupy/TradeBu/ABuOrder.py](abupy/TradeBu/ABuOrder.py)

</details>



## Purpose and Scope

This document details the position sizing and risk management framework within the Abu Quantitative Trading System. It explains how the system determines trade sizes, manages capital allocation, and implements risk controls across different market types. For information about order creation and lifecycle, see [Order Creation and Lifecycle](#5.1).

## Position Sizing Framework Overview

The Abu system implements a flexible position sizing framework that determines the quantity of securities to purchase for each trade. Position sizing is a critical component of any trading strategy as it directly impacts risk exposure and potential returns.

```mermaid
flowchart TB
    A["Buy Signal Generated"] --> B["Position Sizing Decision"]
    B --> C["Order Creation"]
    C --> D["Market Rules Applied"]
    D --> E["Final Order Quantity"]
    
    B --> B1["Position Class<br>AbuAtrPosition (default)"]
    B --> B2["Position Parameters<br>e.g., ATR periods, risk per trade"]
    
    B1 --> F["fit_position() method"]
    B2 --> F
    
    F --> G["Calculate Buy Count (bc)"]
    G --> H["Round to Market Requirements"]
    H --> E
```

**Diagram: Position Sizing Process Flow**

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:109-140](), [abupy/TradeBu/ABuOrder.py:83-143]()

## Position Class Architecture

Position sizing in Abu is implemented through a class hierarchy that allows for various position sizing methods. The base position class defines the interface, while specific implementations provide different algorithms for determining position size.

```mermaid
classDiagram
    class ABuPositionBase {
        <<abstract>>
        +g_default_pos_class: dict
        +g_deposit_rate: float
        +fit_position(factor_object)
    }
    
    class AbuAtrPosition {
        +deposit_rate: float
        +atr_base_price: float
        +atr_pos_base: float
        +fit_position(factor_object)
    }
    
    class CustomPosition {
        +fit_position(factor_object)
    }
    
    ABuPositionBase <|-- AbuAtrPosition
    ABuPositionBase <|-- CustomPosition
    
    class AbuFactorBuyBase {
        -position_class
        -position_kwargs
        +_position_class_init()
        +make_buy_order()
    }
    
    AbuFactorBuyBase --> ABuPositionBase : uses
```

**Diagram: Position Sizing Class Hierarchy**

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:109-140](), [abupy/TradeBu/ABuOrder.py:82-98]()

## Default Position Sizing: AbuAtrPosition

The default position sizing strategy in Abu is `AbuAtrPosition`, which uses the Average True Range (ATR) indicator to determine position size. ATR is a measure of market volatility, making it a useful metric for risk-based position sizing.

### How AbuAtrPosition Works

1. Calculates the ATR for the specified period
2. Determines the maximum risk per trade as a percentage of capital
3. Uses the ATR value to calculate a position size that limits risk exposure
4. Adjusts for available capital and market-specific requirements

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:113-115]()

## Integration with Buy Factors

Buy factors are responsible for generating trading signals and are closely integrated with the position sizing system. When a buy factor generates a signal, it also determines the appropriate position size through the following process:

1. The buy factor initializes a position class (default or custom)
2. When a buy signal is generated, the factor creates an order with the position size
3. The position size is determined by the position class's `fit_position` method
4. The resulting order includes both the trade signal and the position size

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:213-241](), [abupy/TradeBu/ABuOrder.py:53-181]()

## Customizing Position Sizing

The Abu system allows for customized position sizing through several mechanisms:

### Setting a Global Default Position Class

```python
# Example of setting a global default position class
ABuPositionBase.g_default_pos_class = {
    'class': CustomPositionClass,
    'param1': value1,
    'param2': value2
}
```

### Providing Position Parameters to Buy Factors

```python
# Example of providing position parameters when creating a buy factor
buy_factor = AbuFactorBuyBreak(
    capital, kl_pd, combine_kl_pd, benchmark,
    xd=20,
    position={
        'class': AbuAtrPosition,
        'atr_base_price': 20,
        'atr_pos_base': 0.5
    }
)
```

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:124-140]()

## Market-Specific Position Rules

The Abu system adjusts position sizes based on the specific rules of different markets. Each market has its own minimum trading unit requirements:

| Market | Minimum Trading Unit | Notes |
|--------|---------------------|-------|
| US Stocks | 1 share | Individual shares can be traded |
| A-Shares (China) | 100 shares | Trading in lots of 100 shares |
| Hong Kong | Variable | Depends on the specific stock |
| Futures (China) | Contract-specific | Variable by contract |
| Futures (Global) | Contract-specific | Variable by contract |
| Cryptocurrency | 0.01 | Can trade fractional amounts |
| US Options | 100 shares | Standard contract = 100 shares |

Sources: [abupy/TradeBu/ABuOrder.py:101-139]()

## Risk Management Through Sell Factors

In addition to position sizing, risk management in Abu is implemented through sell factors that determine when to exit positions. These sell factors include stop-loss mechanisms to limit downside risk.

```mermaid
flowchart LR
    A["Active Positions"] --> B["Daily Evaluation"]
    B --> C{"Sell Factors"}
    
    C --> C1["AbuFactorPreAtrNStop<br>Pre-ATR Stop Loss"]
    C --> C2["AbuFactorAtrNStop<br>ATR-Based Stop Loss"]
    C --> C3["AbuFactorCloseAtrNStop<br>Close-Based ATR Stop"]
    C --> C4["AbuFactorSellBreak<br>Breakout-Based Exit"]
    C --> C5["AbuFactorSellNDay<br>Time-Based Exit"]
    
    C1 & C2 & C3 & C4 & C5 --> D["Exit Signal?"]
    
    D -->|"Yes"| E["Sell Order<br>Exit Position"]
    D -->|"No"| F["Hold Position"]
```

**Diagram: Risk Management Through Sell Factors**

Sources: [abupy/FactorSellBu/__init__.py:3-25](), [abupy/FactorSellBu/ABuFactorSellBase.py:25-125]()

## Slippage Model Integration

Slippage models in Abu play an important role in risk management by simulating the gap between expected and actual execution prices. The system provides default slippage models for both buy and sell orders.

| Slippage Model | Purpose | Default for |
|----------------|---------|-------------|
| AbuSlippageBuyMean | Simulates execution slippage for buy orders | Buy factors |
| AbuSlippageSellMean | Simulates execution slippage for sell orders | Sell factors |

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:142-147](), [abupy/FactorSellBu/ABuFactorSellBase.py:56]()

## Futures and Margin Trading

The Abu system supports futures trading and margin accounts through the deposit rate parameter. This allows for leveraged trading, which requires careful risk management.

For futures contracts, the system retrieves specific margin requirements for each contract:

| Futures Contract | Minimum Deposit Rate | Exchange |
|------------------|---------------------|----------|
| Nickel (NID) | 0.07 | LME |
| Lead (PBD) | 0.10 | LME |
| NY Crude Oil (CL) | 0.07 | NYMEX |
| NY Gold (GC) | 0.08 | NYMEX |

Sources: [abupy/RomDataBu/futures_gb.csv:1-21]()

## Umpire System for Risk Management

Abu includes an "Umpire" system that can block trades based on various risk metrics. This system provides an additional layer of risk management by evaluating potential trades before execution.

```mermaid
sequenceDiagram
    participant BF as "Buy Factor"
    participant PS as "Position Sizing"
    participant UM as "Umpire Manager"
    participant ORD as "Order System"
    
    BF->>BF: Generate Buy Signal
    BF->>PS: Calculate Position Size
    BF->>BF: Create ML Features
    BF->>UM: make_ump_block_decision(features)
    
    alt Risk Too High
        UM->>BF: Block Trade (return True)
        BF->>ORD: Return None (No Order)
    else Risk Acceptable
        UM->>BF: Allow Trade (return False)
        BF->>ORD: Return Order Object
    end
```

**Diagram: Umpire System Decision Flow**

Sources: [abupy/FactorBuyBu/ABuFactorBuyBase.py:243-252](), [abupy/FactorSellBu/ABuFactorSellBase.py:149-159]()

## Best Practices for Position Sizing and Risk Management

1. **Use ATR-based position sizing**: The default `AbuAtrPosition` is recommended for most strategies as it adjusts position size based on market volatility.

2. **Implement multiple sell factors**: Combine different types of sell factors to create a comprehensive risk management strategy.

3. **Set appropriate risk parameters**: Determine the maximum percentage of capital to risk on any single trade.

4. **Account for market-specific rules**: Be aware of minimum trading unit requirements for your target market.

5. **Consider using the Umpire system**: For advanced strategies, leverage the Umpire system to provide additional risk controls.

## Conclusion

Position sizing and risk management are fundamental components of the Abu Quantitative Trading System. By leveraging the flexible position sizing framework and comprehensive risk management tools, traders can develop robust strategies that balance potential returns with risk control.

---

# Page: Performance Analysis

# Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/CoreBu/ABuFixes.py](abupy/CoreBu/ABuFixes.py)
- [abupy/FactorBuyBu/ABuFactorBuyDM.py](abupy/FactorBuyBu/ABuFactorBuyDM.py)
- [abupy/MLBu/ABuMLPd.py](abupy/MLBu/ABuMLPd.py)
- [abupy/MarketBu/ABuDataCache.py](abupy/MarketBu/ABuDataCache.py)
- [abupy/MetricsBu/ABuMetricsBase.py](abupy/MetricsBu/ABuMetricsBase.py)
- [abupy/SimilarBu/ABuCorrcoef.py](abupy/SimilarBu/ABuCorrcoef.py)
- [abupy/TradeBu/ABuTradeDrawer.py](abupy/TradeBu/ABuTradeDrawer.py)
- [abupy/UtilBu/ABuOsUtil.py](abupy/UtilBu/ABuOsUtil.py)

</details>



The Performance Analysis module in Abu Quantitative Trading System provides a comprehensive framework for evaluating and visualizing trading strategies. This document explains the core metrics calculation, visualization tools, and analysis techniques available for assessing strategy performance. For specific details about individual performance metrics, see [Performance Metrics](#6.1), for visualization capabilities, see [Visualization Tools](#6.2), and for technical analysis functions, see [Technical Analysis Functions](#6.3).

## System Architecture Overview

The performance analysis subsystem integrates with the wider Abu framework to provide actionable insights on trading strategies. Below is a diagram showing how performance analysis connects with other components of the system.

```mermaid
flowchart TD
    A["TradeBu Subsystem"] -- "orders_pd, action_pd" --> B["Performance Analysis"]
    C["Capital Management"] -- "capital_pd" --> B
    D["Benchmark Data"] -- "benchmark kl_pd" --> B
    
    B --> E["Metrics Calculation"] 
    B --> F["Visualization Tools"]
    B --> G["Technical Analysis"]
    
    E --> E1["Return Metrics"]
    E --> E2["Risk Metrics"]
    E --> E3["Trade Metrics"]
    E --> E4["Factor Performance"]
    
    F --> F1["Trade Visualization"]
    F --> F2["Capital Visualization"]
    F --> F3["Performance Charts"]
    
    G --> G1["Correlation Analysis"]
    G --> G2["Volatility Analysis"]
```

Sources: [abupy/MetricsBu/ABuMetricsBase.py:44-538](), [abupy/TradeBu/ABuTradeDrawer.py:1-202]()

## Core Metrics Calculation

The core of the performance analysis system is the `AbuMetricsBase` class. This class processes trade orders, actions, capital information, and benchmark data to calculate comprehensive performance metrics.

```mermaid
classDiagram
    class AbuMetricsBase {
        +orders_pd
        +action_pd
        +capital
        +benchmark
        +fit_metrics()
        +plot_returns_cmp()
        +plot_sharp_volatility_cmp()
        +plot_effect_mean_day()
        +plot_action_buy_cost()
        +plot_sell_factors()
        +plot_buy_factors()
        +plot_keep_days()
        +plot_max_draw_down()
    }
    
    class ReturnMetrics {
        +algorithm_returns
        +benchmark_returns
        +algorithm_period_returns
        +benchmark_period_returns
        +algorithm_annualized_returns
        +benchmark_annualized_returns
    }
    
    class RiskMetrics {
        +algorithm_volatility
        +benchmark_volatility
        +algorithm_sharpe
        +benchmark_sharpe
        +max_drawdown
        +information
        +alpha
        +beta
    }
    
    class TradeMetrics {
        +win_rate
        +gains_mean
        +losses_mean
        +win_loss_profit_rate
        +keep_days_mean
        +keep_days_median
    }
    
    AbuMetricsBase --> ReturnMetrics
    AbuMetricsBase --> RiskMetrics
    AbuMetricsBase --> TradeMetrics
```

Sources: [abupy/MetricsBu/ABuMetricsBase.py:44-538]()

### Metrics Calculation Flow

The `fit_metrics()` method in `AbuMetricsBase` runs the following sequence of calculations:

1. **Base Statistics** - Calculate basic performance statistics including returns, volatility, and sharpe ratio
2. **Sell Statistics** - Analyze sell orders for win rates and profitability
3. **Action Statistics** - Measure trade execution and capital utilization
4. **Extended Statistics** - Apply custom metrics calculations (can be extended by subclasses)

The class implements validation using a decorator pattern with `valid_check` to ensure that metrics are only calculated when the input data is valid.

Sources: [abupy/MetricsBu/ABuMetricsBase.py:96-107](), [abupy/MetricsBu/ABuMetricsBase.py:31-41]()

## Key Performance Metrics

The Abu system calculates a wide range of performance metrics to evaluate trading strategies. Below are the key metrics categories:

### Return Metrics
- **Total Returns**: Absolute return of the strategy and benchmark
- **Annualized Returns**: Annual equivalent return
- **Cumulative Returns**: Time series of cumulative returns

### Risk Metrics  
- **Volatility**: Standard deviation of returns annualized
- **Sharpe Ratio**: Risk-adjusted return measure
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Alpha**: Excess return compared to the benchmark
- **Beta**: Systematic risk compared to the benchmark
- **Information Ratio**: Excess return per unit of risk relative to benchmark

### Trade Metrics
- **Win Rate**: Percentage of trades that were profitable
- **Profit/Loss Ratio**: Ratio of average profit to average loss
- **Average Holding Period**: Average time positions are held
- **Position Utilization**: Percentage of capital being utilized

The following table shows the primary metrics calculated for both the strategy and the benchmark:

| Metric | Strategy | Benchmark | Description |
|--------|----------|-----------|-------------|
| Total Return | algorithm_period_returns | benchmark_period_returns | Overall percentage return |
| Annualized Return | algorithm_annualized_returns | benchmark_annualized_returns | Return normalized to annual basis |
| Volatility | algorithm_volatility | benchmark_volatility | Annualized standard deviation of returns |
| Sharpe Ratio | algorithm_sharpe | benchmark_sharpe | Return per unit of risk |
| Alpha | alpha | - | Strategy's excess return over benchmark |
| Beta | beta | - | Strategy's sensitivity to market movements |
| Maximum Drawdown | max_drawdown | - | Largest percentage drop from peak to trough |

Sources: [abupy/MetricsBu/ABuMetricsBase.py:114-179](), [abupy/MetricsBu/ABuMetricsBase.py:180-256]()

## Visualization Capabilities

Abu provides rich visualization tools to analyze trading strategy performance through `ABuTradeDrawer` and methods in `AbuMetricsBase`.

```mermaid
flowchart TD
    A["Performance Data"] --> B["Trade Visualization"]
    A --> C["Capital Visualization"]
    A --> D["Performance Comparison"]
    A --> E["Factor Analysis"]
    
    B --> B1["plot_his_trade()"]
    C --> C1["plot_capital_info()"]
    D --> D1["plot_returns_cmp()"]
    D --> D2["plot_sharp_volatility_cmp()"]
    E --> E1["plot_sell_factors()"]
    E --> E2["plot_buy_factors()"]
    
    B1 -- "Individual Trade Analysis" --> F["Performance Insights"]
    C1 -- "Capital Utilization" --> F
    D1 -- "Benchmark Comparison" --> F
    D2 -- "Risk-Return Profile" --> F
    E1 -- "Sell Signal Effectiveness" --> F
    E2 -- "Buy Signal Effectiveness" --> F
```

Sources: [abupy/TradeBu/ABuTradeDrawer.py:32-138](), [abupy/MetricsBu/ABuMetricsBase.py:330-391]()

### Historical Trade Visualization

The `plot_his_trade()` function in `ABuTradeDrawer` visualizes individual trades, showing:
- Entry and exit points
- Buy and sell prices
- Profit/loss on each trade
- Buy and sell factors that triggered the trades

This visualization helps identify which specific trades contributed most to overall performance.

Example usage:
```python
# Example of visualizing trades
from abupy import ABuTradeDrawer
ABuTradeDrawer.plot_his_trade(orders, kl_pd)
```

Sources: [abupy/TradeBu/ABuTradeDrawer.py:32-138]()

### Capital Information Visualization

The `plot_capital_info()` function visualizes capital balance over time:
- Capital balance earning curve
- Stock balance changes
- Capital balance distribution

This provides insights into capital utilization and the trajectory of the account value.

Sources: [abupy/TradeBu/ABuTradeDrawer.py:141-187]()

### Performance Comparison Visualization

The `AbuMetricsBase` class provides several methods for comparing strategy performance to benchmarks:

1. `plot_returns_cmp()` - Compares strategy returns to benchmark returns
2. `plot_sharp_volatility_cmp()` - Compares Sharpe ratios and volatility measures
3. `plot_max_draw_down()` - Visualizes the maximum drawdown period

These visualizations are critical for assessing whether a strategy outperforms the market and under what conditions.

Sources: [abupy/MetricsBu/ABuMetricsBase.py:330-391](), [abupy/MetricsBu/ABuMetricsBase.py:454-502]()

### Factor Performance Visualization

For strategies using multiple factors, Abu provides specialized visualizations:

1. `plot_sell_factors()` - Analyzes the distribution of sell factors
2. `plot_buy_factors()` - Analyzes the distribution of buy factors
3. `plot_effect_mean_day()` - Shows the average time between factor activations

These visualizations help identify which factors contribute most to strategy performance.

Sources: [abupy/MetricsBu/ABuMetricsBase.py:422-440](), [abupy/MetricsBu/ABuMetricsBase.py:393-406]()

## Correlation Analysis

Abu provides robust correlation analysis tools through the `ABuCorrcoef` module, which supports various correlation calculation methods.

```mermaid
flowchart LR
    A["Time Series Data"] --> B["Correlation Analysis"]
    
    B --> C["ECoreCorrType"]
    C --> C1["E_CORE_TYPE_PEARS<br>Pearson Correlation"]
    C --> C2["E_CORE_TYPE_SPERM<br>Spearman Correlation"]
    C --> C3["E_CORE_TYPE_SIGN<br>Sign Correlation"]
    C --> C4["E_CORE_TYPE_ROLLING<br>Rolling Correlation"]
    
    B --> D["corr_xy()"]
    B --> E["corr_matrix()"]
    B --> F["rolling_corr()"]
    
    D & E & F --> G["Correlation Results"]
    G --> H["Portfolio Analysis"]
    G --> I["Similarity Analysis"]
```

Sources: [abupy/SimilarBu/ABuCorrcoef.py:1-246]()

The correlation module provides several key functions:

1. `corr_xy()` - Calculates correlation between two time series
2. `corr_matrix()` - Calculates full correlation matrix for multiple series
3. `rolling_corr()` - Calculates time-weighted moving correlation

Abu supports multiple correlation types through the `ECoreCorrType` enum:
- Pearson correlation - Linear correlation (`E_CORE_TYPE_PEARS`)
- Spearman correlation - Rank correlation (`E_CORE_TYPE_SPERM`)
- Sign correlation - Correlation of signs (`E_CORE_TYPE_SIGN`)
- Rolling correlation - Time-weighted correlation (`E_CORE_TYPE_ROLLING`)

These correlation tools are essential for portfolio analysis, diversification, and identifying related securities.

Sources: [abupy/SimilarBu/ABuCorrcoef.py:23-39](), [abupy/SimilarBu/ABuCorrcoef.py:46-81]()

## Integration with Machine Learning

Abu integrates performance analysis with machine learning capabilities through the `ABuMLPd` module, enabling predictive performance analysis.

```mermaid
flowchart TD
    A["Historical Performance Data"] --> B["ABuMLPd"]
    B --> C["Feature Engineering"]
    C --> D["Model Training"]
    D --> E["Performance Prediction"]
    E --> F["Strategy Optimization"]
    
    B --> G["ClosePredict<br>Price Prediction"]
    B --> H["BtcBigWaveClf<br>Volatility Classification"]
    
    G --> I["Predict Future Returns"]
    H --> J["Predict Market Conditions"]
    
    I & J --> K["Enhanced Performance Analysis"]
```

Sources: [abupy/MLBu/ABuMLPd.py:24-67](), [abupy/MLBu/ABuMLPd.py:70-105](), [abupy/MLBu/ABuMLPd.py:158-289]()

The machine learning integration enables:
- Prediction of future performance based on historical patterns
- Classification of market conditions for selective strategy application
- Optimization of strategy parameters based on predicted performance

## Extending the Performance Analysis Framework

Abu's performance analysis system is designed to be extended through subclassing. The `MetricsDemo` class in `ABuMetricsBase.py` demonstrates how to add custom metrics:

```python
class MetricsDemo(AbuMetricsBase):
    def _metrics_extend_stats(self):
        # Calculate commission metrics
        commission_df = self.capital.commission.commission_df
        commission_df['commission'] = commission_df.commission.astype(float)
        commission_df['cumsum'] = commission_df.commission.cumsum()
        
        # Convert to a time-indexed series
        dates_pd = pd.to_datetime(commission_df.date)
        commission = pd.DataFrame(index=dates_pd)
        commission['cum'] = commission_df['cumsum'].values
        self.commission_cum = commission['cum']
        self.commission_sum = self.commission_cum[-1]
    
    def plot_commission(self):
        # Visualize commission vs returns
        print('回测周期内手续费共: {:.2f}'.format(self.commission_sum))
        x, y = ABuScalerUtil.scaler_xy(self.commission_cum, self.algorithm_cum_returns, 
                                      type_look='look_max', mean_how=True)
        x.plot(label='commission')
        y.plot(label='algorithm returns')
        plt.legend(loc=2)
        plt.show()
```

Sources: [abupy/MetricsBu/ABuMetricsBase.py:540-598]()

To create custom performance metrics:

1. Subclass `AbuMetricsBase`
2. Override the `_metrics_extend_stats()` method to calculate custom metrics
3. Add new visualization methods as needed

This extensibility allows for domain-specific performance analysis tailored to particular trading strategies or markets.

## Practical Usage Examples

Below are typical usage patterns for the performance analysis system:

### Basic Performance Analysis

```python
# Get basic performance metrics and visualizations
metrics = AbuMetricsBase.show_general(orders_pd, action_pd, capital, benchmark)

# Access specific metrics
print("Strategy Return: {:.2f}%".format(metrics.algorithm_period_returns * 100))
print("Sharpe Ratio: {:.2f}".format(metrics.algorithm_sharpe))
print("Max Drawdown: {:.2f}%".format(metrics.max_drawdown * 100))
```

### Detailed Trade Analysis

```python
# Visualize individual trades
from abupy import ABuTradeDrawer
ABuTradeDrawer.plot_his_trade(orders, kl_pd)

# Visualize capital changes
ABuTradeDrawer.plot_capital_info(capital)

# Analyze buy/sell factors
metrics.plot_buy_factors()
metrics.plot_sell_factors()
```

### Full Performance Dashboard

A comprehensive performance analysis would typically include:

1. Returns comparison with benchmark
2. Risk metrics visualization
3. Trade statistics
4. Factor analysis
5. Capital utilization
6. Drawdown analysis

The `AbuMetricsBase` class provides all these capabilities through its various methods.

## Conclusion

The Performance Analysis module in Abu provides a comprehensive framework for evaluating trading strategies. It integrates metrics calculation, visualization, and technical analysis to provide insights into strategy performance.

The system's strengths include:
- Comprehensive metrics covering returns, risk, and trade statistics
- Rich visualization capabilities
- Extensibility through subclassing
- Integration with other Abu components
- Support for correlation and machine learning analysis

By combining these capabilities, traders can gain deep insights into their strategies' performance and make data-driven decisions for strategy improvement.

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/FactorBuyBu/ABuFactorBuyDM.py](abupy/FactorBuyBu/ABuFactorBuyDM.py)
- [abupy/MetricsBu/ABuMetricsBase.py](abupy/MetricsBu/ABuMetricsBase.py)
- [abupy/TradeBu/ABuTradeExecute.py](abupy/TradeBu/ABuTradeExecute.py)
- [abupy/UtilBu/ABuOsUtil.py](abupy/UtilBu/ABuOsUtil.py)

</details>



## Overview

The Performance Metrics module is a crucial component of the Abu Quantitative Trading System that evaluates and analyzes trading strategy performance during and after backtesting. It provides systematic methods to calculate, analyze, and visualize key trading statistics that help users understand the effectiveness of their strategies relative to benchmark indices.

This page documents the performance metrics system, its implementation, and how to interpret the results. For information about visualization tools specifically, see [Visualization Tools](#6.2).

Sources: [abupy/MetricsBu/ABuMetricsBase.py:1-43]()

## Core Performance Metrics Architecture

The performance metrics system centers around the `AbuMetricsBase` class, which processes trading results data and calculates a comprehensive set of performance metrics. It works as follows:

```mermaid
flowchart TB
    subgraph "Trading Results"
        A["orders_pd<br>(Order Data)"]
        B["action_pd<br>(Trade Actions)"]
        C["capital<br>(AbuCapital)"]
        D["benchmark<br>(AbuBenchmark)"]
    end

    subgraph "AbuMetricsBase"
        E["fit_metrics()"]
        E --> F["_metrics_base_stats()"]
        E --> G["_metrics_sell_stats()"]
        E --> H["_metrics_action_stats()"]
        E --> I["_metrics_extend_stats()"]
    end

    subgraph "Performance Results"
        J["Return Metrics"]
        K["Risk Metrics"]
        L["Transaction Metrics"]
        M["Time Metrics"]
    end

    A --> E
    B --> E
    C --> E
    D --> E

    F --> J
    F --> K
    G --> L
    H --> M
    I -.-> J
    I -.-> K
    I -.-> L
    I -.-> M
```

Sources: [abupy/MetricsBu/ABuMetricsBase.py:44-109]()

## Key Metrics Categories

The performance metrics system calculates four main categories of metrics:

1. **Return Metrics** - Measures of strategy profitability
2. **Risk Metrics** - Measures of strategy volatility and drawdown
3. **Transaction Metrics** - Statistics about individual trades
4. **Time Metrics** - Temporal analysis of trading activity

Sources: [abupy/MetricsBu/ABuMetricsBase.py:96-109]()

## Return Metrics

Return metrics measure the profitability of a trading strategy compared to a benchmark. The system calculates:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Period Returns | Total returns over the entire trading period | Final portfolio value / Initial portfolio value - 1 |
| Annualized Returns | Returns normalized to one year | Period returns * (Trading days in a year / Days in period) |
| Cumulative Returns | Time series of cumulative returns | Calculated using `stats.cum_returns()` method |
| Mean Returns | Average daily returns | Sum of daily returns / Number of days |

Sources: [abupy/MetricsBu/ABuMetricsBase.py:114-153]()

## Risk Metrics

Risk metrics measure the volatility and potential downside of a trading strategy:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Volatility | Annualized standard deviation of returns | Calculated using `stats.annual_volatility()` |
| Sharpe Ratio | Risk-adjusted returns (returns / volatility) | Calculated using `stats.sharpe_ratio()` |
| Maximum Drawdown | Largest peak-to-trough decline | Calculated using `stats.max_drawdown()` |
| Alpha | Excess returns compared to benchmark | Calculated using `stats.alpha_beta_aligned()` |
| Beta | Correlation with market movements | Calculated using `stats.alpha_beta_aligned()` |
| Information Ratio | Excess returns / Tracking error | Calculated using `stats.information_ratio()` |

The system also visualizes the maximum drawdown to help identify periods of significant losses:

```mermaid
flowchart LR
    A["Calculate Draw Downs"]
    B["Find Maximum Draw Down Period"]
    C["Calculate Draw Down Rate"]
    D["Visualize with Markers"]
    
    A --> B --> C --> D
```

Sources: [abupy/MetricsBu/ABuMetricsBase.py:158-179](), [abupy/MetricsBu/ABuMetricsBase.py:454-502]()

## Transaction Metrics

Transaction metrics analyze individual trades to evaluate strategy effectiveness:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Win Rate | Percentage of profitable trades | Number of winning trades / Total trades |
| Average Gain | Mean profit on winning trades | Sum of profits / Number of winning trades |
| Average Loss | Mean loss on losing trades | Sum of losses / Number of losing trades |
| Profit/Loss Ratio | Ratio of average gain to average loss | Average gain / Average loss (absolute) |
| Buy Success Rate | Percentage of buy signals executed | Successful buys / Total buy signals |
| Cash Utilization | Percentage of capital deployed | 1 - (Cash balance / Total capital balance) |

Sources: [abupy/MetricsBu/ABuMetricsBase.py:180-255](), [abupy/MetricsBu/ABuMetricsBase.py:257-305]()

## Time Metrics

Time metrics analyze the temporal aspects of trading:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Average Holding Period | Mean time trades are held | Sum of holding days / Number of trades |
| Median Holding Period | Median time trades are held | Median of holding days |
| Effect Mean Day | Average interval between trade signals | Calculated from trade timestamps |

The system calculates the holding period using date arithmetic:

```mermaid
flowchart LR
    A["Order Data"] --> B["Calculate Keep Days<br>(sell_date - buy_date)"]
    B --> C["Calculate Mean and Median"]
    C --> D["Visualize Distribution"]
```

Sources: [abupy/MetricsBu/ABuMetricsBase.py:203-229](), [abupy/MetricsBu/ABuMetricsBase.py:442-451]()

## Metrics Calculation Process

The `AbuMetricsBase` class follows a systematic process to calculate metrics:

1. **Initialization** with trading results data:
   - `orders_pd`: DataFrame of trade orders
   - `action_pd`: DataFrame of trade actions
   - `capital`: AbuCapital instance with portfolio data
   - `benchmark`: Benchmark market data

2. **Metrics Calculation** through the `fit_metrics()` method, which calls:
   - `_metrics_base_stats()`: Calculates return and risk metrics
   - `_metrics_sell_stats()`: Calculates transaction metrics from order data
   - `_metrics_action_stats()`: Calculates metrics from executed actions
   - `_metrics_extend_stats()`: Hook for subclasses to add custom metrics

3. **Display Results** through various visualization methods:
   - `plot_returns_cmp()`: Compares strategy and benchmark returns
   - `plot_sharp_volatility_cmp()`: Compares risk metrics
   - `plot_max_draw_down()`: Visualizes maximum drawdown
   - And others for specific metric visualization

Sources: [abupy/MetricsBu/ABuMetricsBase.py:73-109]()

## Profit Calculation

The profit calculation is a fundamental process that measures the monetary outcome of trades. The system offers multiple methods for profit calculation:

1. **Simple Profit**: Calculates raw profit without considering commissions
   ```
   Profit = (Sell Price - Buy Price) * Quantity
   ```

2. **With Commission**: Incorporates transaction costs
   ```
   Net Profit = (Sell Price - Buy Price) * Quantity - Commissions
   ```

3. **Percentage Return**: Normalizes profit by initial investment
   ```
   Return % = Profit / (Buy Price * Quantity) * 100
   ```

Sources: [abupy/TradeBu/ABuTradeExecute.py:24-40](), [abupy/MetricsBu/ABuMetricsBase.py:183-186]()

## Integration with Trade Execution

The metrics system closely integrates with the trade execution system to calculate performance based on actual trade results:

```mermaid
sequenceDiagram
    participant TradeExecute as "ABuTradeExecute"
    participant Capital as "AbuCapital"
    participant Orders as "orders_pd"
    participant Metrics as "AbuMetricsBase"
    
    TradeExecute->>Orders: make_orders_pd()
    Orders->>Orders: Calculate profit for each order
    TradeExecute->>Capital: apply_action_to_capital()
    Capital->>Capital: Update capital_pd
    Capital->>Metrics: Pass capital_pd
    Orders->>Metrics: Pass orders_pd
    Metrics->>Metrics: fit_metrics()
    Metrics->>Metrics: Calculate performance metrics
```

Sources: [abupy/TradeBu/ABuTradeExecute.py:43-97](), [abupy/TradeBu/ABuTradeExecute.py:141-179]()

## Custom Metrics Extensions

The system allows for custom metrics through subclassing. The `MetricsDemo` class demonstrates how to extend `AbuMetricsBase` with custom metrics:

```mermaid
classDiagram
    class AbuMetricsBase {
        +fit_metrics()
        +_metrics_base_stats()
        +_metrics_sell_stats()
        +_metrics_action_stats()
        +_metrics_extend_stats()
        +plot_returns_cmp()
        +plot_sharp_volatility_cmp()
    }
    
    class MetricsDemo {
        +_metrics_extend_stats()
        +plot_commission()
    }
    
    AbuMetricsBase <|-- MetricsDemo
```

In this example, `MetricsDemo` adds commission analysis by implementing `_metrics_extend_stats()` to calculate commission metrics and `plot_commission()` to visualize commission impact on returns.

Sources: [abupy/MetricsBu/ABuMetricsBase.py:540-598]()

## Usage Example

The performance metrics system can be used through the `show_general` class method, which provides a convenient way to calculate and display key metrics:

```python
# Example usage (pseudo-code)
metrics = AbuMetricsBase.show_general(
    orders_pd=result.orders_pd,
    action_pd=result.action_pd,
    capital=result.capital,
    benchmark=result.benchmark,
    returns_cmp=False,
    only_info=False
)
```

The method accepts parameters to customize the output:
- `returns_cmp`: If True, only show order returns comparison
- `only_info`: If True, only display text metrics without visualization
- `only_show_returns`: If True, only show returns comparison
- `enable_stocks_full_rate_factor`: If True, apply a full rate factor for more accurate comparison

Sources: [abupy/MetricsBu/ABuMetricsBase.py:47-71]()

## Summary

The Performance Metrics module provides a comprehensive framework for evaluating trading strategies. By analyzing multiple aspects of performance—returns, risk, transactions, and timing—it enables traders to make data-driven decisions about strategy selection and optimization.

The system integrates seamlessly with the rest of the Abu Quantitative Trading System, receiving inputs from the trade execution components and providing insights that can guide strategy refinement.

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/CoreBu/ABuFixes.py](abupy/CoreBu/ABuFixes.py)
- [abupy/MLBu/ABuMLPd.py](abupy/MLBu/ABuMLPd.py)
- [abupy/MarketBu/ABuDataCache.py](abupy/MarketBu/ABuDataCache.py)
- [abupy/SimilarBu/ABuCorrcoef.py](abupy/SimilarBu/ABuCorrcoef.py)
- [abupy/TradeBu/ABuTradeDrawer.py](abupy/TradeBu/ABuTradeDrawer.py)

</details>



## Overview

Abu Quantitative Trading System offers a comprehensive set of visualization tools to help traders analyze strategy performance, understand trade executions, monitor capital information, and explore correlations between different securities. These visualization components are designed to transform complex trading data into intuitive visual representations that facilitate better decision-making.

For information about the numerical performance metrics, see [Performance Metrics](#6.1).

Sources: [abupy/TradeBu/ABuTradeDrawer.py:1-3]()

## Visualization System Architecture

The visualization system in Abu is primarily built on top of Matplotlib and Seaborn libraries, with custom functions designed specifically for trading data visualization. The system integrates with Abu's core components to access trading results, market data, and analysis outputs.

```mermaid
flowchart TD
    A["Trade Results"] --> B["ABuTradeDrawer"]
    C["Capital Information"] --> B
    D["Market Data"] --> B
    
    B --> E["Historical Trade Visualization"]
    B --> F["Capital Information Visualization"]
    B --> G["Strategy Pattern Visualization"]
    
    H["Machine Learning Models"] --> I["ML Visualization"]
    
    J["Correlation Analysis"] --> K["Correlation Visualization"]
    
    B -.-> L["Matplotlib/Seaborn"]
    I -.-> L
    K -.-> L
```

Sources: [abupy/TradeBu/ABuTradeDrawer.py:12-15]()

## Historical Trade Visualization

The `plot_his_trade` function visualizes individual trades, showing the entry and exit points along with profit/loss information and the factors that triggered the trades.

### Key Features

- Visualizes buy and sell points on price charts
- Highlights profit/loss regions with different shading
- Displays trade details including prices and profit amount
- Shows the buy and sell factors that triggered the trades

```mermaid
sequenceDiagram
    participant User
    participant TradeDrawer as "ABuTradeDrawer"
    participant MPL as "Matplotlib"
    
    User->>TradeDrawer: Call plot_his_trade(orders, kl_pd)
    TradeDrawer->>TradeDrawer: Process orders
    loop For each order
        TradeDrawer->>TradeDrawer: Extract buy/sell dates
        TradeDrawer->>TradeDrawer: Calculate profit/loss
        TradeDrawer->>MPL: Plot price curve
        TradeDrawer->>MPL: Fill profit/loss regions
        TradeDrawer->>MPL: Add buy/sell annotations
        TradeDrawer->>MPL: Add factor information
    end
    TradeDrawer->>MPL: Display plot
    MPL-->>User: Show visualization
```

### Usage Example

The function takes a list of `AbuOrder` objects and a time series DataFrame:

```python
from abupy import ABuTradeDrawer

# Assuming orders contains a list of AbuOrder objects and kl_pd is the price DataFrame
ABuTradeDrawer.plot_his_trade(orders, kl_pd)
```

The visualization will display each trade with buy and sell points, highlighting profitable trades in one color and losing trades in another. Annotations show exact buy/sell prices and profit amounts.

Sources: [abupy/TradeBu/ABuTradeDrawer.py:32-138]()

## Capital Information Visualization

The `plot_capital_info` function provides visualization of capital performance during the trading period, offering insights into how capital changes over time.

### Key Features

- Visualizes capital balance changes
- Shows stock balance fluctuations
- Includes regression analysis of capital growth
- Provides distribution analysis of capital performance

```mermaid
flowchart TD
    A["AbuCapital object or DataFrame"] --> B["plot_capital_info()"]
    B --> C["Capital Balance Chart"]
    B --> D["Stocks Balance Chart"]
    B --> E["Regression Analysis"]
    B --> F["Distribution Analysis"]
    
    subgraph "Capital Information Visualization"
        C
        D
        E
        F
    end
```

### Usage Example

```python
from abupy import ABuTradeDrawer

# Using with an AbuCapital object
ABuTradeDrawer.plot_capital_info(capital_obj)

# Or with a capital DataFrame and initial cash amount
ABuTradeDrawer.plot_capital_info(capital_pd, init_cash=10000)
```

The visualization will display the capital balance changes, with regression analysis to show the trend, and distribution charts to understand the capital's statistical properties.

Sources: [abupy/TradeBu/ABuTradeDrawer.py:141-187]()

## Strategy and Pattern Visualization

Abu provides specialized visualization tools for specific trading strategies and patterns.

### Breakout Strategy Visualization

The `plot_bk_xd` function visualizes breakout strategy results, highlighting the breakout points and whether they were successful.

```mermaid
flowchart TD
    A["Breakout Summary"] --> B["plot_bk_xd()"]
    C["Market Data"] --> B
    B --> D["Breakout Points Visualization"]
    
    D --> E["Successful Breakouts"]
    D --> F["Failed Breakouts"]
```

### Trading Pattern Visualization

The `plot_kp_xd` function visualizes identified trading patterns in the price data.

Sources: [abupy/TradeBu/ABuTradeDrawer.py:190-216]()

## Machine Learning Visualization Components

Abu integrates machine learning with trading strategies and provides visualization tools for understanding model behavior.

### Machine Learning Visualization Architecture

```mermaid
classDiagram
    class AbuMLPd {
        +make_xy()
        +__getattr__()
        +__call__()
    }
    
    class ClosePredict {
        +make_xy()
    }
    
    class BtcBigWaveClf {
        +make_xy()
        +btc_siblings_df()
    }
    
    class AbuML {
        +plot_decision_function()
        +plot_graphviz_tree()
    }
    
    AbuMLPd <|-- ClosePredict
    AbuMLPd <|-- BtcBigWaveClf
    AbuMLPd --> AbuML : uses
```

The `AbuMLPd` class serves as a base for machine learning model visualization. Through the `__getattr__` method, it provides access to visualization methods in the `AbuML` class, such as:

1. `plot_decision_function()` - Visualizes the decision boundaries of machine learning models
2. `plot_graphviz_tree()` - Renders decision trees using graphviz for interpretability

### Example Usage

```python
# Create a machine learning prediction model
close_predict = ClosePredict()

# Train the model
close_predict.fit()

# Visualize decision function
close_predict.plot_decision_function()

# Visualize decision tree
close_predict.plot_graphviz_tree()
```

Sources: [abupy/MLBu/ABuMLPd.py:24-105](), [abupy/MLBu/ABuMLPd.py:106-156]()

## Correlation Visualization

Abu provides tools for calculating and visualizing correlations between different securities, which is essential for portfolio management and pair trading strategies.

### Correlation Calculation Methods

The system supports multiple correlation calculation methods:

1. Pearson correlation - Standard linear correlation
2. Spearman correlation - Rank-based correlation that can capture non-linear relationships
3. Sign correlation - Based on only the sign (+/-) of price changes
4. Rolling correlation - Time-weighted correlation that gives more weight to recent data

```mermaid
flowchart TD
    A["Market Data"] --> B["corr_matrix()"]
    B --> C["Correlation Matrix"]
    
    B --> D["Pearson Correlation"]
    B --> E["Spearman Correlation"]
    B --> F["Sign Correlation"]
    B --> G["Rolling Correlation"]
    
    C --> H["Visualization with\nMatplotlib/Seaborn"]
```

After calculating correlations using any of these methods, the results can be visualized using standard heatmap visualizations from Seaborn:

```python
import seaborn as sns
import matplotlib.pyplot as plt
from abupy import ABuCorrcoef

# Calculate correlation matrix
corr_matrix = ABuCorrcoef.corr_matrix(df, similar_type=ABuCorrcoef.ECoreCorrType.E_CORE_TYPE_PEARS)

# Visualize the correlation matrix
sns.heatmap(corr_matrix, annot=True, cmap='coolwarm')
plt.show()
```

Sources: [abupy/SimilarBu/ABuCorrcoef.py:46-118](), [abupy/SimilarBu/ABuCorrcoef.py:22-44]()

## Implementation Details

### Environment and Compatibility

The visualization system in Abu is designed to work in both IPython/Jupyter Notebook environments and standalone Python scripts. The system automatically detects the environment and adjusts its display behavior:

```python
# Environment detection for visualization
draw_multi_ax = ABuEnv.g_is_ipython
```

When running in IPython/Jupyter, visualizations are rendered in multiple subplots in a single figure. In standalone Python, each visualization is displayed individually.

Sources: [abupy/TradeBu/ABuTradeDrawer.py:48](), [abupy/CoreBu/ABuFixes.py:164-176]()

### Data Handling for Visualization

Before visualization, the system preprocesses data to ensure it's suitable for plotting. This includes:

1. Handling infinity values and NaN values
2. Applying appropriate transformations (e.g., scaling, normalization)
3. Creating time-aligned data slices for comparison

```python
# Example of data preprocessing for visualization
cap_cp = copy.deepcopy(capital_pd)
cap_cp['stocks_blance'][cap_cp['stocks_blance'] <= 0] = np.nan
cap_cp['stocks_blance'].fillna(method='pad', inplace=True)
cap_cp['stocks_blance'].dropna(inplace=True)
```

Sources: [abupy/TradeBu/ABuTradeDrawer.py:170-178]()

## Summary

Abu's visualization tools provide comprehensive capabilities for analyzing trading strategies, understanding market behavior, and evaluating performance. By integrating with Abu's core components, these visualization tools help traders gain insights that might not be apparent from numerical data alone.

Key strengths of Abu's visualization system include:

1. Detailed trade visualization showing entry/exit points and factors
2. Capital performance tracking with statistical analysis
3. Strategy-specific visualizations for pattern recognition
4. Machine learning model visualization for interpretability
5. Correlation analysis visualization for multi-asset strategies

These tools work together to create a complete visual analytics platform for quantitative trading strategy development and evaluation.

---

# Page: Technical Analysis Functions

# Technical Analysis Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/FactorBuyBu/ABuBuyFactorWrap.py](abupy/FactorBuyBu/ABuBuyFactorWrap.py)
- [abupy/TLineBu/ABuTLExecute.py](abupy/TLineBu/ABuTLExecute.py)

</details>



## Purpose and Scope

This document details the technical analysis functions available in the Abu Quantitative Trading System. These functions provide tools for chart analysis, trend identification, support/resistance level detection, and other technical indicators that can be used in trading strategies. Technical analysis functions serve as analytical building blocks that can be integrated with buy/sell factors and other components of the trading strategy framework described in [Trading Strategy Framework](#4) and [Performance Analysis](#6).

## Technical Analysis Architecture

The technical analysis system provides a comprehensive set of functions for analyzing market data and extracting meaningful patterns that can inform trading decisions.

```mermaid
flowchart TD
    A["Technical Analysis System"] --> B["Trend Analysis"]
    A --> C["Support/Resistance Detection"]
    A --> D["Channel Analysis"]
    A --> E["Pattern Recognition"]
    A --> F["Fibonacci & Percentage Analysis"]
    
    B --> B1["shift_distance()"]
    B --> B2["calc_kl_speed()"]
    B --> B3["calc_pair_speed()"]
    
    C --> C1["support_resistance_pos()"]
    C --> C2["select_k_support_resistance()"]
    C --> C3["support_resistance_predict()"]
    C --> C4["plot_support_resistance_trend()"]
    
    D --> D1["regress_trend_channel()"]
    
    F --> F1["find_percent_point()"]
    F --> F2["find_golden_point()"]
    F --> F3["find_golden_point_ex()"]
    
    G["Integration Points"] --> G1["Strategy Factors"]
    G --> G2["Performance Analytics"]
    G --> G3["Visualizations"]
    
    G1 --> G11["AbuLeastPolyWrap"]
    G1 --> G12["Buy/Sell Factors"]
```

Sources: [abupy/TLineBu/ABuTLExecute.py:1-692]()

## Trend Analysis Functions

Trend analysis functions help quantify market trends by analyzing price movement characteristics, speed, and displacement metrics.

### Shift-Distance Analysis

The `shift_distance` function calculates the "displacement-to-path ratio," which measures how efficiently a price series moves from point A to point B. A high ratio indicates directional movement, while a low ratio suggests oscillatory behavior.

```mermaid
flowchart LR
    A["Price Series"] --> B["shift_distance()"]
    B --> C["Visual Triangle"]
    B --> D["Metrics"]
    
    D --> D1["h_distance (base)"]
    D --> D2["v_distance (height)"]
    D --> D3["distance (path)"]
    D --> D4["shift (displacement)"]
    D --> D5["sd (displacement/path ratio)"]
    
    E["Parameters"] --> B
    E --> E1["how (calculation method)"]
    E --> E2["slice_start/end (range)"]
    E --> E3["color (visualization)"]
```

Sources: [abupy/TLineBu/ABuTLExecute.py:38-137]()

### Speed Analysis

The system provides functions to calculate how quickly prices follow trends:

1. `calc_kl_speed` - Calculates the trend sensitivity speed of a single price series.
2. `calc_pair_speed` - Analyzes the relative trend following speed between two related symbols (e.g., a commodity and its index).

```python
# Example usage (pseudocode)
kl_speed = calc_kl_speed(price_series, resample=5)
gold_price_speed, gold_index_speed, correlation = calc_pair_speed('AU0', 'XAU')
```

The speed calculations help identify instruments that lead or lag market movements, which is valuable for pairs trading strategies and correlation analysis.

Sources: [abupy/TLineBu/ABuTLExecute.py:140-260]()

## Support and Resistance Analysis

The system provides sophisticated tools for identifying support and resistance levels using machine learning techniques.

### Support/Resistance Detection Workflow

```mermaid
flowchart TD
    A["Price Data"] --> B["support_resistance_pos()"]
    B --> C["Potential S/R Points"]
    C --> D["select_k_support_resistance()"]
    D --> E["KMeans Clustering"]
    E --> F["Optimal Clusters"]
    F --> G["support_resistance_predict()"]
    G --> H["Final Support/Resistance Levels"]
    H --> I["plot_support_resistance_trend()"]
    I --> J["Visualization of S/R Lines"]
    
    K["Polynomial Fitting"] --> B
    L["Elbow Method"] --> D
    M["Silhouette Analysis"] --> D
```

Sources: [abupy/TLineBu/ABuTLExecute.py:341-458](), [abupy/TLineBu/ABuTLExecute.py:461-585]()

### Support/Resistance Position Detection

The `support_resistance_pos` function (lines 341-387) identifies potential support or resistance positions in a price series using:

1. Polynomial fitting to represent the price curve
2. Optimization techniques to find critical points
3. Machine learning to filter and select significant levels

```python
# Example usage (pseudocode)
potential_support_points = support_resistance_pos(x, support_y)
potential_resistance_points = support_resistance_pos(x, resistance_y)
```

Sources: [abupy/TLineBu/ABuTLExecute.py:341-387]()

### Clustering Support/Resistance Points

The `select_k_support_resistance` function (lines 390-458) uses KMeans clustering to:

1. Group similar support/resistance points
2. Determine the optimal number of clusters using the "elbow method"
3. Calculate silhouette scores to validate clustering quality
4. Return the optimal clustering model

Sources: [abupy/TLineBu/ABuTLExecute.py:390-458]()

### Predicting Support/Resistance Lines

After clustering, `support_resistance_predict` (lines 461-530) selects representative points from each cluster and `plot_support_resistance_trend` (lines 534-585) visualizes these as support or resistance lines.

| Function | Purpose |
|---|---|
| `support_resistance_predict` | Selects representative points from each cluster |
| `plot_support_resistance_trend` | Draws support/resistance lines using linear regression |

Sources: [abupy/TLineBu/ABuTLExecute.py:461-530](), [abupy/TLineBu/ABuTLExecute.py:534-585]()

## Regression and Channel Analysis

The `regress_trend_channel` function (lines 293-319) identifies price channels by:

1. Fitting a regression line to price data
2. Finding points with maximum deviation above and below the regression line
3. Creating parallel channel lines through these points
4. Returning upper, middle, and lower channel lines

```mermaid
flowchart LR
    A["Price Data"] --> B["regress_trend_channel()"]
    B --> C["Regression Model"]
    C --> D1["y_below (Lower Channel)"]
    C --> D2["y_fit (Center Line)"]
    C --> D3["y_above (Upper Channel)"]
    
    E["ABuRegUtil.regress_y()"] --> C
```

Sources: [abupy/TLineBu/ABuTLExecute.py:293-319]()

## Fibonacci and Percentage Analysis

The system includes functions for percentage-based and Fibonacci analysis to identify key levels in price charts.

### Percentage Point Analysis

The `find_percent_point` function (lines 628-646) calculates price levels at specified percentages using two methods:
1. Statistical percentile calculation
2. Range-based calculation (min + percentage * range)

```python
# Example usage (pseudocode)
levels = find_percent_point([0.236, 0.382, 0.5, 0.618, 0.786], price_data)
```

Sources: [abupy/TLineBu/ABuTLExecute.py:628-646]()

### Golden Ratio Analysis

Two functions provide golden ratio analysis:

1. `find_golden_point` (lines 671-691) - Uses visual method (min + ratio * range)
2. `find_golden_point_ex` (lines 650-669) - Uses statistical percentile method

Both functions calculate the key Fibonacci levels at 38.2%, 50%, and 61.8%.

Sources: [abupy/TLineBu/ABuTLExecute.py:650-691]()

## Integration with Trading Strategies

Technical analysis functions integrate with other system components, particularly trading strategies and factor systems.

### Technical Analysis in Buy Factors

The `AbuLeastPolyWrap` decorator (in `ABuBuyFactorWrap.py`) demonstrates how technical analysis can be integrated into trading strategies:

```mermaid
flowchart TD
    A["AbuLeastPolyWrap Decorator"] --> B["Buy Factor Strategy"]
    B --> C["Original fit_day()"]
    B --> D["Original fit_month()"]
    
    A --> E["Modified fit_month()"]
    E --> F["Benchmark Analysis"]
    F --> G["AbuTLine Analysis"]
    G --> H["show_least_valid_poly()"]
    H --> I{"polynomial count >= threshold?"}
    I -->|"Yes (stable trend)"| J["Unlock Trading"]
    I -->|"No (oscillating)"| K["Lock Trading"]
    
    A --> L["Modified fit_day()"]
    L --> M{"is trading locked?"}
    M -->|"Yes"| N["Skip Trading"]
    M -->|"No"| O["Execute Original fit_day()"]
```

The decorator:
1. Analyzes the benchmark (market index) trends monthly
2. Uses polynomial fitting to determine if the market is in a stable trend or oscillating
3. Locks trading during high volatility periods
4. Allows the strategy to operate normally during stable trends

Sources: [abupy/FactorBuyBu/ABuBuyFactorWrap.py:15-93]()

## Technical Analysis Function Reference Table

| Function | Purpose | Key Parameters | Return Values |
|---|---|---|---|
| `shift_distance` | Calculate displacement-to-path ratio | `arr`, `how`, `slice_start`, `slice_end` | `h_distance`, `v_distance`, `distance`, `shift`, `sd` |
| `calc_kl_speed` | Calculate trend sensitivity speed | `kl`, `resample` | Speed value (float) |
| `calc_pair_speed` | Calculate relative trend speeds between two symbols | `symbol`, `benchmark_symbol`, `resample` | `kl_speed`, `benchmark_kl_speed`, `correlation` |
| `regress_trend_channel` | Calculate regression channel lines | `arr` | `y_below`, `y_fit`, `y_above` |
| `support_resistance_pos` | Find potential support/resistance positions | `x`, `support_resistance_y`, `best_poly` | List of positions |
| `select_k_support_resistance` | Cluster support/resistance positions | `support_resistance`, `thresh` | KMeans classifier |
| `support_resistance_predict` | Select representative points from clusters | `x`, `y`, `est`, `support_resistance`, `is_support` | List of x positions |
| `plot_support_resistance_trend` | Visualize support/resistance lines | `x`, `y`, `trend_pos`, `label`, `only_last`, `plot_org` | List of trend lines |
| `find_percent_point` | Calculate percentage-based levels | `percents`, `y` | Dictionary of percentage points |
| `find_golden_point` | Calculate visual golden ratio levels | `x`, `y`, `show` | `sp382`, `sp50`, `sp618` |
| `find_golden_point_ex` | Calculate statistical golden ratio levels | `x`, `y`, `show` | `sp382`, `sp50`, `sp618` |

Sources: [abupy/TLineBu/ABuTLExecute.py:1-692]()

---

# Page: Interactive User Interface

# Interactive User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/CoreBu/ABuStore.py](abupy/CoreBu/ABuStore.py)
- [abupy/TradeBu/ABuKLManager.py](abupy/TradeBu/ABuKLManager.py)
- [abupy/WidgetBu/ABuWGBFBase.py](abupy/WidgetBu/ABuWGBFBase.py)
- [abupy/WidgetBu/ABuWGBRun.py](abupy/WidgetBu/ABuWGBRun.py)
- [abupy/WidgetBu/ABuWGBRunBase.py](abupy/WidgetBu/ABuWGBRunBase.py)
- [abupy/WidgetBu/ABuWGBase.py](abupy/WidgetBu/ABuWGBase.py)
- [abupy/WidgetBu/ABuWGBuyFactor.py](abupy/WidgetBu/ABuWGBuyFactor.py)
- [abupy/WidgetBu/ABuWGSMTool.py](abupy/WidgetBu/ABuWGSMTool.py)
- [abupy/WidgetBu/ABuWGToolBase.py](abupy/WidgetBu/ABuWGToolBase.py)
- [abupy/WidgetBu/ABuWGUpdate.py](abupy/WidgetBu/ABuWGUpdate.py)

</details>



The Abu Quantitative Trading System provides a comprehensive interactive user interface built on top of Jupyter's ipywidgets, enabling users to configure, execute, and analyze backtests without writing code. This document covers the architecture, components, and workflow of Abu's GUI system.

For information about executing the specific backtesting logic, see [Order Management and Execution](#5).

## Architecture Overview

The interactive UI is organized as a hierarchical widget system where specialized components handle different aspects of strategy configuration. All components are integrated through a main container class that coordinates their interactions and executes the backtesting process.

```mermaid
graph TD
    A["WidgetRunLoopBack"] --> B["WidgetRunTT (Basic Settings)"]
    A --> C["WidgetSymbolChoice (Symbol Selection)"]
    A --> D["BuyFactorWGManager (Buy Strategies)"]
    A --> E["SellFactorWGManager (Sell Strategies)"]
    A --> F["PickStockWGManager (Stock Picking)"]
    A --> G["PosWGManager (Position Management)"]
    A --> H["WidgetUmp (Umpire System)"]
    
    I["Run Backtest Button"] --> A
    
    A --> J["run_loop_back Execution"]
    J --> K["AbuResultTuple (Results)"]
    K --> L["Metrics Visualization"]
    K --> M["Data Tables Output"]
    K --> N["Optional File Storage"]
```

Sources: [abupy/WidgetBu/ABuWGBRun.py:39-197]()

## UI Class Hierarchy

The Abu interactive interface uses a carefully designed class hierarchy with mixins to promote code reuse across different UI components.

```mermaid
classDiagram
    class WidgetBase {
        <<abstract>>
        +widget
        +display()
        +__call__()
    }
    
    class WidgetEnvSetMixin {
        +init_env_set_ui()
        +on_data_mode_change()
        +on_data_store_change()
    }
    
    class WidgetTimeModeMixin {
        +init_time_mode_ui()
        +on_time_mode_change()
        +time_mode_str()
    }
    
    class WidgetMetricsSet {
        +init_metrics_ui()
    }
    
    class WidgetFactorBase {
        <<abstract>>
        +wg_manager
        +_init_widget()
        +delegate_class()
    }
    
    class WidgetFactorManagerBase {
        <<abstract>>
        +factor_dict
        +factor_wg_array
        +add_factor()
        +remove_factor()
        +refresh_factor()
    }
    
    class WidgetRunLoopBack {
        +tt: WidgetRunTT
        +sc: WidgetSymbolChoice
        +bf: BuyFactorWGManager
        +sf: SellFactorWGManager
        +ps: PickStockWGManager
        +pos: PosWGManager
        +ump: WidgetUmp
        +run_loop_back()
        +_metrics_out_put()
    }
    
    class WidgetRunTT {
        +cash
        +time_mode_str()
    }
    
    class BuyFactorWGManager {
        +bf_array
        +_init_widget()
    }
    
    class WidgetFactorBuyBase {
        +make_buy_factor_unique()
        +add_buy_factor()
    }
    
    WidgetBase <|-- WidgetFactorBase
    WidgetBase <|-- WidgetFactorManagerBase
    WidgetBase <|-- WidgetRunLoopBack
    
    WidgetBase <|-- WidgetRunTT
    WidgetEnvSetMixin <-- WidgetRunTT
    WidgetTimeModeMixin <-- WidgetRunTT
    WidgetMetricsSet <-- WidgetRunTT
    
    WidgetFactorManagerBase <|-- BuyFactorWGManager
    WidgetFactorBase <|-- WidgetFactorBuyBase
```

Sources: [abupy/WidgetBu/ABuWGBase.py:40-146](), [abupy/WidgetBu/ABuWGBRunBase.py:20-333](), [abupy/WidgetBu/ABuWGBFBase.py:95-175]()

## Main Components

### WidgetRunLoopBack

The main container widget that integrates all UI components and manages the backtest execution workflow. It creates a tabbed interface with sections for different aspects of strategy configuration.

```python
# Key components of WidgetRunLoopBack
self.tt = WidgetRunTT()                  # Basic settings
self.sc = WidgetSymbolChoice()           # Symbol selection
self.bf = BuyFactorWGManager()           # Buy strategies
self.sf = SellFactorWGManager()          # Sell strategies
self.ps = PickStockWGManager()           # Stock picking strategies
self.pos = PosWGManager()                # Position management
self.ump = WidgetUmp()                   # Umpire system
```

It also provides the `run_loop_back` method which is triggered when the user clicks the "Run Backtest" button. This method:
1. Collects settings from all UI components
2. Validates inputs
3. Executes the backtest
4. Processes and displays results

Sources: [abupy/WidgetBu/ABuWGBRun.py:39-197]()

### Basic Settings (WidgetRunTT)

Handles fundamental backtest configuration including:

1. Initial capital
2. Time settings:
   - Backtesting by years (e.g., 2 years)
   - Backtesting by specific date range (start date to end date)
3. Environment settings:
   - Data mode (sandbox vs open data)
   - Storage mode (CSV vs HDF5)
   - Network mode (local, combined, force network)
   - Data source (various providers)
4. Result output settings:
   - Metrics display mode
   - Output content selection
   - Display format settings
   - Output file saving options

Sources: [abupy/WidgetBu/ABuWGBRunBase.py:311-333]()

### Strategy Configuration

The interface provides specialized widgets for configuring various strategy components:

| Component | Description | Interface Class |
|-----------|-------------|-----------------|
| Buy Strategies | Configure entry signals | BuyFactorWGManager |
| Sell Strategies | Configure exit signals | SellFactorWGManager |
| Stock Picking | Select universe of tradable securities | PickStockWGManager |
| Position Management | Set position sizing rules | PosWGManager |
| Umpire System | Configure ML-based decision refinement | WidgetUmp |

Each component manager creates and organizes individual strategy widgets, manages their state, and provides methods for adding/removing strategies from the configuration.

Sources: [abupy/WidgetBu/ABuWGBFBase.py:95-175]()

## Backtest Execution Flow

The following diagram illustrates the execution flow when a user runs a backtest:

```mermaid
flowchart TD
    A["User clicks 'Run Backtest' button"] --> B["Retrieve settings from all widgets"]
    B --> C["Validate inputs and settings"]
    C --> D{"Are inputs valid?"}
    D -->|No| E["Display error message"]
    D -->|Yes| F["Build strategy components"]
    
    F --> G1["Buy Factors"]
    F --> G2["Sell Factors"]
    F --> G3["Stock Picking"]
    F --> G4["Position Management"]
    F --> G5["Umpire Settings"]
    
    G1 & G2 & G3 & G4 & G5 --> H["Execute run_loop_back"]
    H --> I["Generate AbuResultTuple"]
    I --> J["Calculate performance metrics"]
    
    J --> K1["Display performance charts"]
    J --> K2["Display trade tables"]
    J --> K3["Optional: Save results to files"]
```

Sources: [abupy/WidgetBu/ABuWGBRun.py:111-197]()

## Result Structure and Output

The backtest results are returned as an `AbuResultTuple` object, which contains:

1. `orders_pd`: DataFrame of trade orders
2. `action_pd`: DataFrame of trading actions
3. `capital`: AbuCapital object tracking capital changes
4. `benchmark`: AbuBenchmark object for performance comparison

The UI system provides options to display these results in various formats and can save the results to files if requested.

The performance metrics are calculated using `AbuMetricsBase` which analyzes the backtest results and generates performance statistics and visualizations.

```python
# Output options in the UI
# 1. Display modes
metrics_mode:
    # 0: Consider initial capital + benchmark comparison
    # 1: Ignore initial capital + no benchmark comparison

# 2. Output content selection
metrics_out_put:
    # 0: Only show orders_pd
    # 1: Only show action_pd
    # 2: Only show capital_pd
    # 3: Show all three tables

# 3. Optional file saving
save_out_put:
    # True: Save results to files
    # False: Don't save
```

Sources: [abupy/WidgetBu/ABuWGBRunBase.py:240-301](), [abupy/CoreBu/ABuStore.py:17-304]()

## Integration with Data Management

The UI system integrates with Abu's data management system through environment settings:

1. **Data Mode**:
   - Sandbox mode: Uses included example data
   - Open data mode: Uses externally sourced data

2. **Storage Mode**:
   - CSV mode: Stores data in CSV files
   - HDF5 mode: Stores data in HDF5 format

3. **Network Mode**:
   - Local data mode: Only uses locally stored data
   - Combined mode: Uses local data when available, downloads when needed
   - Force network mode: Always downloads fresh data

4. **Data Source**:
   - Various market data providers can be selected

These settings affect how the UI retrieves and manages market data during backtesting.

Sources: [abupy/WidgetBu/ABuWGBRunBase.py:20-146]()

## Typical Usage Workflow

1. **Basic Configuration**:
   - Set initial capital
   - Choose backtest time period
   - Configure environment settings

2. **Symbol Selection**:
   - Search and select trading symbols
   - Configure market settings

3. **Strategy Configuration**:
   - Add buy strategies
   - Add sell strategies
   - Configure stock picking (optional)
   - Set position sizing rules
   - Configure umpire settings (optional)

4. **Backtest Execution**:
   - Review settings
   - Click "Run Backtest" button

5. **Result Analysis**:
   - Examine performance metrics
   - Review trade details
   - Save results if needed

This interactive workflow allows users to iteratively develop and refine trading strategies without programming.

Sources: [abupy/WidgetBu/ABuWGBRun.py:39-197]()

## Data Flow Between Components

The following diagram illustrates the data flow between UI components and Abu's core systems:

```mermaid
flowchart LR
    UI["UI Components"] --> Config["Strategy Configuration"]
    Config --> Runner["run_loop_back"]
    
    Runner --> DataSystem["Market Data System"]
    DataSystem --> KLData["Price Data (kl_pd)"]
    
    Runner --> StrategySystem["Strategy Execution System"]
    KLData --> StrategySystem
    
    StrategySystem --> Orders["Trade Orders"]
    Orders --> ResultTuple["AbuResultTuple"]
    
    ResultTuple --> MetricsSystem["Performance Metrics System"]
    MetricsSystem --> Visualization["Results Visualization"]
    
    ResultTuple --> Storage["Optional File Storage"]
```

Sources: [abupy/WidgetBu/ABuWGBRun.py:111-197](), [abupy/CoreBu/ABuStore.py:274-303]()

## Component Registration and Notification

The UI system implements an observer pattern for inter-component communication:

1. Strategy managers can register to receive notifications from other managers
2. When one component changes, it notifies registered observers
3. This enables dynamic UI updates based on user interactions

For example, the sell strategy manager registers with the buy strategy manager to receive updates when buy strategies change, allowing it to adapt its options accordingly.

```python
# Registration example
self.sf.register(self.bf)  # Sell manager registers with buy manager
self.ps.register(self.bf)  # Stock picking manager registers with buy manager
self.pos.register(self.bf) # Position manager registers with buy manager
```

Sources: [abupy/WidgetBu/ABuWGBRun.py:50-59](), [abupy/WidgetBu/ABuWGBase.py:116-146]()

Through this interactive interface, Abu enables users to configure complex quantitative trading strategies, execute backtests, and analyze results all within a graphical environment, making algorithmic trading accessible to users who may not have programming experience.

---

# Page: Interactive Backtesting

# Interactive Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/CoreBu/ABuStore.py](abupy/CoreBu/ABuStore.py)
- [abupy/WidgetBu/ABuWGBRun.py](abupy/WidgetBu/ABuWGBRun.py)
- [abupy/WidgetBu/ABuWGBRunBase.py](abupy/WidgetBu/ABuWGBRunBase.py)

</details>



## Purpose and Scope

This document explains the interactive backtesting framework in Abu Quantitative Trading System, which provides a user-friendly interface for configuring, executing, and analyzing trading strategy backtests without writing code. The interactive backtesting system uses IPython widgets to create a tabbed interface that allows users to customize all aspects of the backtest process, from selecting symbols to configuring strategies and analyzing results.

For information about strategy configuration through the UI, see [Strategy Configuration Interface](#7.2).

## Overview

The interactive backtesting system allows users to:

1. Configure all backtest parameters through a graphical interface
2. Select trading symbols from various markets
3. Build strategies by combining buy and sell factors
4. Configure position sizing and stock picking rules
5. Execute backtests and visualize results
6. Export backtest data for further analysis

```mermaid
flowchart TD
    A["Interactive Backtesting System"] --> B["Configuration Interface"]
    A --> C["Backtest Execution"]
    A --> D["Results Visualization"]
    
    B --> B1["Basic Settings"]
    B --> B2["Symbol Selection"]
    B --> B3["Strategy Configuration"]
    B --> B4["Position Management"]
    B --> B5["Decision Control System"]
    
    C --> C1["Parameter Collection"]
    C --> C2["Strategy Construction"]
    C --> C3["run_loop_back Execution"]
    
    D --> D1["Performance Metrics"]
    D --> D2["Trade Details Display"]
    D --> D3["Results Export"]
```

Sources: [abupy/WidgetBu/ABuWGBRun.py:39-73](). [abupy/WidgetBu/ABuWGBRunBase.py:311-333]().

## Main Components

The interactive backtesting system consists of several key components that work together:

```mermaid
classDiagram
    class WidgetRunLoopBack {
        -WidgetRunTT tt
        -WidgetSymbolChoice sc
        -BuyFactorWGManager bf
        -SellFactorWGManager sf
        -PickStockWGManager ps
        -PosWGManager pos
        -WidgetUmp ump
        +run_loop_back()
        +_metrics_out_put()
    }
    
    class WidgetRunTT {
        -BoundedIntText cash
        -RadioButtons time_mode
        -BoundedIntText run_years
        -Text start
        -Text end
        -RadioButtons metrics_mode
        -RadioButtons metrics_out_put
    }
    
    class AbuResultTuple {
        +DataFrame orders_pd
        +DataFrame action_pd
        +AbuCapital capital
        +AbuBenchmark benchmark
    }
    
    WidgetRunLoopBack --> WidgetRunTT : contains
    WidgetRunLoopBack --> "1" WidgetSymbolChoice : contains
    WidgetRunLoopBack --> "1" BuyFactorWGManager : contains
    WidgetRunLoopBack --> "1" SellFactorWGManager : contains
    WidgetRunLoopBack --> "1" PickStockWGManager : contains
    WidgetRunLoopBack --> "1" PosWGManager : contains
    WidgetRunLoopBack --> "1" WidgetUmp : contains
    WidgetRunLoopBack ..> AbuResultTuple : produces
```

Sources: [abupy/WidgetBu/ABuWGBRun.py:39-73](). [abupy/CoreBu/ABuStore.py:17-37]().

### WidgetRunLoopBack

The `WidgetRunLoopBack` class is the main entry point for interactive backtesting. It integrates all the UI components into a tabbed interface and handles the backtest execution.

Key attributes:
- `tt`: Basic settings widget
- `sc`: Symbol choice widget
- `bf`: Buy factor configuration widget
- `sf`: Sell factor configuration widget
- `ps`: Stock picking configuration widget
- `pos`: Position management configuration widget
- `ump`: Umpire (decision system) configuration widget

Key methods:
- `run_loop_back()`: Executes the backtest based on the configured parameters
- `_metrics_out_put()`: Handles the display of backtest results

Sources: [abupy/WidgetBu/ABuWGBRun.py:39-73](), [abupy/WidgetBu/ABuWGBRun.py:111-193]().

### WidgetRunTT

The `WidgetRunTT` class handles basic backtest settings including:
- Initial capital amount
- Backtest time period configuration
- Environment settings (data source, caching mode)
- Output metrics configuration

Sources: [abupy/WidgetBu/ABuWGBRunBase.py:311-333]().

### AbuResultTuple

The `AbuResultTuple` class is a named tuple that encapsulates backtest results:
- `orders_pd`: DataFrame containing detailed order information
- `action_pd`: DataFrame containing trade action details
- `capital`: Object tracking capital changes throughout the backtest
- `benchmark`: Object providing benchmark comparison data

Sources: [abupy/CoreBu/ABuStore.py:17-37]().

## Backtest Configuration Interface

The backtesting interface is organized into tabs, each handling a specific aspect of backtest configuration:

```mermaid
flowchart TD
    A["Interactive Backtesting Interface"] --> B["基本 (Basic) Tab"]
    A --> C["股池 (Symbol Pool) Tab"]
    A --> D["买策 (Buy Strategy) Tab"]
    A --> E["卖策 (Sell Strategy) Tab"]
    A --> F["选股 (Stock Picking) Tab"]
    A --> G["资管 (Position Management) Tab"]
    A --> H["裁判 (Umpire) Tab"]
    A --> I["开始回测 (Start Backtest) Button"]
    
    B --> B1["Initial Capital"]
    B --> B2["Time Mode (Years/Date Range)"]
    B --> B3["Data Environment Settings"]
    B --> B4["Results Display Options"]
    
    C --> C1["Market Selection"]
    C --> C2["Symbol Selection"]
    
    D --> D1["Buy Factor Selection"]
    D --> D2["Buy Factor Parameters"]
    
    E --> E1["Sell Factor Selection"]
    E --> E2["Sell Factor Parameters"]
    
    F --> F1["Stock Picking Strategy"]
    F --> F2["Stock Filter Parameters"]
    
    G --> G1["Position Sizing Method"]
    G --> G2["Risk Management Parameters"]
    
    H --> H1["Decision Control System"]
    H --> H2["Umpire Parameters"]
```

Sources: [abupy/WidgetBu/ABuWGBRun.py:63-73]().

### Basic Settings Tab

This tab contains fundamental backtest configuration settings:

1. **Initial Capital**: Set the starting amount of capital for the backtest
2. **Time Mode**: Choose between specifying a number of years or explicit start/end dates
3. **Data Environment**:
   - Data mode (sandbox or open data)
   - Cache mode (CSV or HDF5)
   - Network mode (local data, combined, or force network)
   - Data source selection
4. **Results Display Options**:
   - Metrics mode (with/without initial capital consideration)
   - Output object selection (orders, actions, capital)
   - Display limits (max rows/columns)
   - Results saving options

Sources: [abupy/WidgetBu/ABuWGBRunBase.py:311-333](), [abupy/WidgetBu/ABuWGBRunBase.py:217-308]().

### Symbol Selection Tab

This tab allows users to select the trading symbols to be included in the backtest:

1. **Market Selection**: Choose between US, Chinese, or Hong Kong markets
2. **Symbol Input**: Enter specific symbols or select from provided lists
3. **Symbol Filtering**: Filter symbols based on various criteria

Sources: [abupy/WidgetBu/ABuWGBRun.py:46]().

### Strategy Configuration Tabs

The buy and sell strategy tabs allow users to configure trading strategies:

1. **Buy Strategy Tab**:
   - Select buy factors (e.g., moving average crossover, breakout)
   - Configure parameters for each buy factor
   - Combine multiple buy factors

2. **Sell Strategy Tab**:
   - Select sell factors (e.g., stop loss, take profit, time-based)
   - Configure parameters for each sell factor
   - Combine multiple sell factors

Sources: [abupy/WidgetBu/ABuWGBRun.py:47-51]().

### Additional Configuration Tabs

1. **Stock Picking Tab**: Configure methods for pre-selecting stocks before applying trading strategies
2. **Position Management Tab**: Set position sizing and risk management parameters
3. **Umpire Tab**: Configure the decision control system that can override strategy signals

Sources: [abupy/WidgetBu/ABuWGBRun.py:53-62]().

## Backtest Execution Process

When the user clicks the "Start Backtest" button, the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant WidgetRunLoopBack
    participant Settings as Configuration Widgets
    participant Strategies as Strategy Components
    participant Engine as Backtest Engine
    participant Results as Results Processor
    
    User->>WidgetRunLoopBack: Click "Start Backtest"
    WidgetRunLoopBack->>Settings: Collect all settings
    Settings-->>WidgetRunLoopBack: Return configured parameters
    
    WidgetRunLoopBack->>WidgetRunLoopBack: Validate input data
    
    WidgetRunLoopBack->>Strategies: Create strategy components
    Strategies-->>WidgetRunLoopBack: Return strategy objects
    
    alt Single Symbol
        WidgetRunLoopBack->>Engine: Call do_symbols_with_same_factors()
    else Multiple Symbols
        WidgetRunLoopBack->>Engine: Call run_loop_back()
    end
    
    Engine-->>WidgetRunLoopBack: Return AbuResultTuple
    
    WidgetRunLoopBack->>Results: Create metrics
    Results-->>WidgetRunLoopBack: Return processed metrics
    
    WidgetRunLoopBack->>User: Display results
    
    opt Save Results
        WidgetRunLoopBack->>Results: Call store_abu_result_out_put()
        Results-->>User: Save to files
    end
```

Sources: [abupy/WidgetBu/ABuWGBRun.py:111-193]().

### Key Steps in Execution

1. **Parameter Collection**:
   - Get initial capital from basic settings
   - Determine backtest period (years or start/end dates)
   - Get selected symbols
   - Collect configured buy and sell factors
   - Get position management settings

2. **Input Validation**:
   - Check if symbols can be accessed in the current data mode
   - Verify at least one buy factor is configured

3. **Strategy Construction**:
   - Create buy factor instances from configurations
   - Create sell factor instances from configurations
   - Set up position management strategies
   - Configure the umpire decision system

4. **Backtest Execution**:
   - For single symbol: Use specialized execution function
   - For multiple symbols: Use the general backtest function
   - Create benchmark for performance comparison
   - Execute trades according to strategies

5. **Results Processing**:
   - Generate performance metrics
   - Create visualizations according to settings
   - Display trade details based on user preferences
   - Optionally save results to files

Sources: [abupy/WidgetBu/ABuWGBRun.py:111-193]().

## Results Analysis

After the backtest completes, the system provides several ways to analyze the results:

### Performance Metrics

The system calculates and displays key performance metrics:
- Return comparison with benchmark
- Order returns details
- Various risk and performance ratios

Sources: [abupy/WidgetBu/ABuWGBRun.py:74-104]().

### Detailed Trade Information

Based on user settings, the system can display:
- Order details (`orders_pd`): Entry and exit prices, dates, profits, etc.
- Action details (`action_pd`): All trading actions taken during the backtest
- Capital details (`capital_pd`): Changes in capital throughout the backtest
- Commission details: Transaction costs breakdown

Users can control the amount of information displayed by setting display limits.

Sources: [abupy/WidgetBu/ABuWGBRun.py:94-104]().

### Results Export

The system can save backtest results to the file system for further analysis:
- Orders CSV: Detailed information about each trade
- Actions CSV: Record of all trading actions
- Capital CSV: Capital changes throughout the backtest
- Commission CSV: Transaction costs breakdown

Sources: [abupy/CoreBu/ABuStore.py:274-303]().

## Example Usage Scenario

1. User opens the interactive backtesting interface
2. In the Basic tab:
   - Sets initial capital to 1,000,000
   - Chooses to backtest over 2 years
   - Configures data source and cache settings
3. In the Symbol Pool tab:
   - Selects US market
   - Adds specific symbols (e.g., AAPL, MSFT, GOOG)
4. In the Buy Strategy tab:
   - Adds a moving average crossover strategy
   - Configures fast and slow moving average periods
5. In the Sell Strategy tab:
   - Adds a stop-loss strategy
   - Adds a take-profit strategy
   - Configures parameters for both
6. In the Position Management tab:
   - Sets position sizing to ATR-based approach
   - Configures risk percentage per trade
7. Clicks "Start Backtest" button
8. System executes backtest and displays:
   - Performance comparison chart
   - Detailed trade list
   - Key metrics

## Best Practices

1. **Start Simple**: Begin with single strategies and limited symbols to understand behavior
2. **Iterative Approach**: Gradually add complexity to your strategies
3. **Parameter Testing**: Try different parameter sets to find optimal configurations
4. **Save Results**: Use the save function to keep records of promising backtest results
5. **Compare Strategies**: Run multiple backtests with different strategies to compare performance
6. **Check Data Availability**: Ensure selected symbols have data for the backtest period
7. **Consider Transaction Costs**: Enable realistic commission settings for accurate results

Sources: [abupy/WidgetBu/ABuWGBRun.py:39-193]().

---

# Page: Strategy Configuration Interface

# Strategy Configuration Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/CoreBu/ABuStore.py](abupy/CoreBu/ABuStore.py)
- [abupy/TradeBu/ABuKLManager.py](abupy/TradeBu/ABuKLManager.py)
- [abupy/WidgetBu/ABuWGBFBase.py](abupy/WidgetBu/ABuWGBFBase.py)
- [abupy/WidgetBu/ABuWGBRun.py](abupy/WidgetBu/ABuWGBRun.py)
- [abupy/WidgetBu/ABuWGBRunBase.py](abupy/WidgetBu/ABuWGBRunBase.py)
- [abupy/WidgetBu/ABuWGBase.py](abupy/WidgetBu/ABuWGBase.py)
- [abupy/WidgetBu/ABuWGBuyFactor.py](abupy/WidgetBu/ABuWGBuyFactor.py)
- [abupy/WidgetBu/ABuWGSMTool.py](abupy/WidgetBu/ABuWGSMTool.py)
- [abupy/WidgetBu/ABuWGToolBase.py](abupy/WidgetBu/ABuWGToolBase.py)
- [abupy/WidgetBu/ABuWGUpdate.py](abupy/WidgetBu/ABuWGUpdate.py)

</details>



## Purpose and Scope

The Strategy Configuration Interface in the Abu Quantitative Trading System provides a comprehensive UI framework for configuring trading strategies through an interactive widget-based interface. This page explains how to use this interface to set up various components of a trading strategy before running backtests.

For information about executing backtests with configured strategies, see [Interactive Backtesting](#7.1).

## Interface Architecture

The Strategy Configuration Interface is organized as a set of tabs, each focusing on a specific aspect of strategy configuration. These tabs are integrated within the `WidgetRunLoopBack` class, which serves as the central controller for the configuration UI.

```mermaid
classDiagram
    class WidgetRunLoopBack {
        +tt: WidgetRunTT
        +sc: WidgetSymbolChoice
        +bf: BuyFactorWGManager
        +sf: SellFactorWGManager
        +ps: PickStockWGManager
        +pos: PosWGManager
        +ump: WidgetUmp
        +run_loop_back()
        +_metrics_out_put()
    }
    
    class WidgetBase {
        +widget
        +display()
    }
    
    class WidgetRunTT {
        +cash
        +run_years
        +start
        +end
        +metrics_mode
        +metrics_out_put
    }
    
    class WidgetSymbolChoice {
        +choice_symbols
    }
    
    class WidgetFactorManagerBase {
        +factor_dict
        +selected_factors
        +add_factor()
        +remove_factor()
    }
    
    class BuyFactorWGManager {
        +bf_array
    }
    
    class SellFactorWGManager {
        +register()
    }
    
    class PickStockWGManager {
        +register()
    }
    
    class PosWGManager {
        +register()
    }
    
    WidgetBase <|-- WidgetRunLoopBack
    WidgetBase <|-- WidgetRunTT
    WidgetBase <|-- WidgetSymbolChoice
    WidgetBase <|-- WidgetFactorManagerBase
    WidgetFactorManagerBase <|-- BuyFactorWGManager
    WidgetFactorManagerBase <|-- SellFactorWGManager
    WidgetFactorManagerBase <|-- PickStockWGManager
    WidgetFactorManagerBase <|-- PosWGManager
    
    WidgetRunLoopBack *-- WidgetRunTT : "basic settings"
    WidgetRunLoopBack *-- WidgetSymbolChoice : "symbol selection"
    WidgetRunLoopBack *-- BuyFactorWGManager : "buy strategies"
    WidgetRunLoopBack *-- SellFactorWGManager : "sell strategies"
    WidgetRunLoopBack *-- PickStockWGManager : "stock picking"
    WidgetRunLoopBack *-- PosWGManager : "position management"
    WidgetRunLoopBack *-- WidgetUmp : "umpire system"
```

Sources:
- [abupy/WidgetBu/ABuWGBRun.py:39-73]()
- [abupy/WidgetBu/ABuWGBase.py:39-48]()

## Configuration Components

### Basic Settings (WidgetRunTT)

The Basic Settings tab allows users to configure fundamental parameters such as initial capital, backtest period, and environment settings through the `WidgetRunTT` class.

```mermaid
graph TD
    A["Basic Settings (WidgetRunTT)"] --> B["Initial Capital (cash)"]
    A --> C["Time Mode (time_mode)"]
    C --> C1["Year-based (run_years)"]
    C --> C2["Start/End Date (start, end)"]
    A --> D["Environment Settings"]
    D --> D1["Sandbox vs Real Mode (date_mode)"]
    D --> D2["CSV vs HDF5 Mode (store_mode)"]
    D --> D3["Data Fetch Mode (fetch_mode)"]
    D --> D4["Data Source (date_source)"]
    A --> E["Metrics Settings"]
    E --> E1["Metrics Display Mode (metrics_mode)"]
    E --> E2["Output Options (metrics_out_put)"]
    E --> E3["Max Rows/Columns Display"]
    E --> E4["Save Results to File (save_out_put)"]
```

Sources:
- [abupy/WidgetBu/ABuWGBRunBase.py:311-333]()
- [abupy/WidgetBu/ABuWGBRunBase.py:20-148]()
- [abupy/WidgetBu/ABuWGBRunBase.py:151-214]()
- [abupy/WidgetBu/ABuWGBRunBase.py:217-308]()

The basic settings include:

| Setting | Description | Default |
|---------|-------------|---------|
| Initial Capital | Starting amount for backtesting | 1,000,000 |
| Time Mode | Year-based or start/end date mode | Year-based |
| Run Years | Number of years for backtesting | 2 |
| Start/End Date | Specific date range for backtesting | - |
| Data Mode | Sandbox (example data) or open data mode | Sandbox |
| Data Cache | CSV or HDF5 format for storing data | CSV |
| Data Fetch | How to fetch market data (local, network, combined) | Local |
| Metrics Display | Output configuration for backtest results | - |

Sources:
- [abupy/WidgetBu/ABuWGBRunBase.py:317-329]()
- [abupy/WidgetBu/ABuWGBRun.py:111-130]()

### Symbol Selection (WidgetSymbolChoice)

The Symbol Selection tab allows users to select trading symbols (stocks, futures, cryptocurrencies) that will be included in the backtest. If no symbols are selected, the system will use the entire market defined in the basic settings.

Sources:
- [abupy/WidgetBu/ABuWGBRun.py:46]()
- [abupy/WidgetBu/ABuWGBRun.py:132-138]()

### Buy Factors (BuyFactorWGManager)

The Buy Factors tab enables users to configure various buy strategies. The system includes several pre-built buy factors, each with configurable parameters:

```mermaid
graph TD
    A["Buy Factors (BuyFactorWGManager)"] --> B["Double MA Buy (BuyDMWidget)"]
    A --> C["Breakout Buy (BuyXDWidget)"]
    A --> D["Weekly Win Rate Buy (BuyWDWidget)"]
    A --> E["Steady Breakout Buy (BuySDWidget)"]
    A --> F["Week/Month Buy (BuyWMWidget)"]
    A --> G["Down/Up Trend Buy (BuyDUWidget)"]
    
    B --> B1["Dynamic Slow Line"]
    B --> B2["Dynamic Fast Line"]
    
    C --> C1["Breakout Period (xd)"]
    
    D --> D1["Win Rate Threshold (buy_dw)"]
    D --> D2["Ratio Coefficient (buy_dwm)"]
    D --> D3["Analysis Period (dw_period)"]
    
    E --> E1["Market Trend Fitting (poly)"]
    E --> E2["Breakout Period (xd)"]
    
    F --> F1["Buy Period (Week/Month)"]
    
    G --> G1["Short-term Period (xd)"]
    G --> G2["Long-term Multiplier (past_factor)"]
    G --> G3["Angle Threshold (down_deg_threshold)"]
```

Sources:
- [abupy/WidgetBu/ABuWGBFBase.py:95-122]()
- [abupy/WidgetBu/ABuWGBuyFactor.py:21-104]() - Double MA Buy
- [abupy/WidgetBu/ABuWGBuyFactor.py:241-278]() - Breakout Buy
- [abupy/WidgetBu/ABuWGBuyFactor.py:164-239]() - Weekly Win Rate Buy
- [abupy/WidgetBu/ABuWGBuyFactor.py:107-162]() - Steady Breakout Buy
- [abupy/WidgetBu/ABuWGBuyFactor.py:281-316]() - Week/Month Buy
- [abupy/WidgetBu/ABuWGBuyFactor.py:319-393]() - Down/Up Trend Buy

Each buy factor is represented by a widget that inherits from `WidgetFactorBuyBase` and implements:
- `_init_widget()`: Builds the UI for configuring factor parameters
- `make_buy_factor_unique()`: Creates a unique factor instance with configured parameters
- `delegate_class()`: Returns the actual factor class that will be instantiated

Sources:
- [abupy/WidgetBu/ABuWGBFBase.py:125-175]()

### Sell Factors (SellFactorWGManager)

The Sell Factors tab allows users to configure sell strategies. Sell factors determine when to exit positions. The `SellFactorWGManager` is registered with the buy factor manager to receive updates when buy factors change.

Sources:
- [abupy/WidgetBu/ABuWGBRun.py:49-51]()
- [abupy/WidgetBu/ABuWGBRun.py:147-148]()

### Stock Picking (PickStockWGManager)

The Stock Picking tab allows users to configure methods for selecting stocks from a larger universe. This is particularly useful for market-wide backtests. The `PickStockWGManager` is registered with the buy factor manager.

Sources:
- [abupy/WidgetBu/ABuWGBRun.py:53-55]()
- [abupy/WidgetBu/ABuWGBRun.py:173-177]()

### Position Management (PosWGManager)

The Position Management tab allows users to configure how to size positions and manage risk. The `PosWGManager` is registered with the buy factor manager and sets the global position class.

Sources:
- [abupy/WidgetBu/ABuWGBRun.py:57-59]()
- [abupy/WidgetBu/ABuWGBRun.py:150-153]()

### Umpire System (WidgetUmp)

The Umpire Settings tab allows users to configure the decision-making system that refines trading decisions. The umpire system can be thought of as a referee that evaluates and potentially overrides buy and sell signals.

Sources:
- [abupy/WidgetBu/ABuWGBRun.py:62]()
- [abupy/WidgetBu/ABuWGBRun.py:155]()
- [abupy/WidgetBu/ABuWGBRun.py:196-197]()

## Factor Management Architecture

The factor management system uses a hierarchical structure to organize strategy components:

```mermaid
classDiagram
    class WidgetBase {
        +widget
        +display()
    }
    
    class WidgetFactorBase {
        +wg_manager
        +_init_widget()
        +delegate_class()
    }
    
    class WidgetFactorManagerBase {
        +factor_dict
        +selected_factors
        +_init_widget()
        +add_factor()
        +remove_factor()
        +refresh_factor()
        +notify_subscriber()
    }
    
    class WidgetFactorBuyBase {
        +add
        +make_buy_factor_unique()
        +add_buy_factor()
    }
    
    class BuyDMWidget {
        +description
        +slow_box
        +fast_box
        +_init_widget()
        +make_buy_factor_unique()
        +delegate_class()
    }
    
    class BuyFactorWGManager {
        +bf_array
        +_init_widget()
    }
    
    class BFSubscriberMixin {
        +subscriber_ui()
        +notify_subscriber()
        +add_to_buy_factor()
    }
    
    WidgetBase <|-- WidgetFactorBase
    WidgetBase <|-- WidgetFactorManagerBase
    WidgetFactorBase <|-- WidgetFactorBuyBase
    WidgetFactorBuyBase <|-- BuyDMWidget
    WidgetFactorManagerBase <|-- BuyFactorWGManager
    BFSubscriberMixin <.. SellFactorWGManager : "implements"
    BFSubscriberMixin <.. PickStockWGManager : "implements" 
    BFSubscriberMixin <.. PosWGManager : "implements"
```

Sources:
- [abupy/WidgetBu/ABuWGBase.py:39-169]()
- [abupy/WidgetBu/ABuWGBFBase.py:18-175]()
- [abupy/WidgetBu/ABuWGBFBase.py:19-93]()

The factor management system maintains:
- `factor_dict`: A dictionary that maps factor description keys to factor objects
- `selected_factors`: A widget showing the currently selected factors
- Notification system: Updates dependent components when factors change

Sources:
- [abupy/WidgetBu/ABuWGBase.py:76-77]()
- [abupy/WidgetBu/ABuWGBase.py:148-168]()

## Configuration Workflow

The typical workflow for using the Strategy Configuration Interface is:

1. **Basic Settings**: Configure initial capital, backtest period, and environment settings
2. **Symbol Selection**: Choose which symbols to trade
3. **Buy Factors**: Add and configure one or more buy strategies
4. **Sell Factors**: Add and configure sell strategies
5. **Stock Picking** (optional): Configure methods for selecting stocks
6. **Position Management**: Set up position sizing and risk management
7. **Umpire Settings** (optional): Configure the decision refinement system
8. **Run Backtest**: Click the "Start Backtest" button to execute

The configuration data is collected and passed to the `run_loop_back` function which executes the backtest and generates results.

## Backtest Execution Flow

When the user clicks the "Start Backtest" button, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant RunLoopBack as WidgetRunLoopBack
    participant CoreBu as ABu.run_loop_back
    participant AbuResultTuple
    participant Metrics as AbuMetricsBase
    
    User->>RunLoopBack: click "Start Backtest"
    RunLoopBack->>RunLoopBack: collect settings
    RunLoopBack->>RunLoopBack: validate configuration
    RunLoopBack->>CoreBu: run_loop_back(cash, buy_factors, sell_factors, stock_picks, ...)
    CoreBu->>AbuResultTuple: create result tuple
    CoreBu-->>RunLoopBack: return abu_result_tuple
    RunLoopBack->>Metrics: create metrics(abu_result_tuple)
    Metrics->>Metrics: fit_metrics()
    RunLoopBack->>RunLoopBack: _metrics_out_put(metrics, abu_result_tuple)
    RunLoopBack->>User: display results
```

Sources:
- [abupy/WidgetBu/ABuWGBRun.py:111-197]()
- [abupy/WidgetBu/ABuWGBRun.py:75-108]()
- [abupy/CoreBu/ABuStore.py:17-37]()

The execution process:

1. Collects configuration parameters from all tabs
2. Validates the configuration (e.g., ensuring buy factors are specified)
3. Executes the backtest with `run_loop_back`
4. Processes the results into metrics
5. Displays the results according to output settings

Key parameters passed to `run_loop_back`:
- `cash`: Initial capital
- `buy_factors`: List of configured buy factor dictionaries
- `sell_factors`: List of configured sell factor dictionaries
- `stock_picks`: List of stock picking methods (if any)
- `choice_symbols`: List of selected symbols (or None for market-wide)
- `start`/`end`: Specific date range (if using date mode)
- `n_folds`: Number of years for backtesting (if using year mode)

Sources:
- [abupy/WidgetBu/ABuWGBRun.py:179-187]()

## Result Output Configuration

The interface allows users to configure how backtest results are displayed and saved:

1. **Metrics Display Mode**: Choose between:
   - Display returns comparison
   - Display order returns with details

2. **Output Options**:
   - Display orders table
   - Display actions table
   - Display capital table
   - Display all tables

3. **Display Settings**:
   - Maximum rows to display
   - Maximum columns to display

4. **Save to File Option**:
   - Save results to CSV files in the output directory

Sources:
- [abupy/WidgetBu/ABuWGBRunBase.py:217-308]()
- [abupy/WidgetBu/ABuWGBRun.py:75-108]()
- [abupy/CoreBu/ABuStore.py:274-303]()

## Conclusion

The Strategy Configuration Interface provides a comprehensive and flexible way to configure trading strategies in the Abu Quantitative Trading System. Its component-based architecture allows users to construct complex strategies by combining various factors and settings. The interface handles the complexity of strategy configuration while providing a user-friendly experience through interactive widgets.

For more details on running backtests and analyzing results, see [Interactive Backtesting](#7.1).

---

# Page: Advanced Features and ML Integration

# Advanced Features and ML Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/CoreBu/ABuFixes.py](abupy/CoreBu/ABuFixes.py)
- [abupy/MLBu/ABuMLPd.py](abupy/MLBu/ABuMLPd.py)
- [abupy/MarketBu/ABuDataCache.py](abupy/MarketBu/ABuDataCache.py)
- [abupy/SimilarBu/ABuCorrcoef.py](abupy/SimilarBu/ABuCorrcoef.py)
- [abupy/TradeBu/ABuTradeDrawer.py](abupy/TradeBu/ABuTradeDrawer.py)
- [abupy/UmpBu/ABuUmpEdgeDeg.py](abupy/UmpBu/ABuUmpEdgeDeg.py)
- [abupy/UmpBu/ABuUmpEdgeFull.py](abupy/UmpBu/ABuUmpEdgeFull.py)
- [abupy/UmpBu/ABuUmpEdgeMul.py](abupy/UmpBu/ABuUmpEdgeMul.py)
- [abupy/UmpBu/ABuUmpEdgePrice.py](abupy/UmpBu/ABuUmpEdgePrice.py)
- [abupy/UmpBu/ABuUmpEdgeWave.py](abupy/UmpBu/ABuUmpEdgeWave.py)
- [abupy/UmpBu/ABuUmpMainDeg.py](abupy/UmpBu/ABuUmpMainDeg.py)
- [abupy/UmpBu/ABuUmpMainFull.py](abupy/UmpBu/ABuUmpMainFull.py)

</details>



This page describes the advanced machine learning (ML) capabilities in the Abu Quantitative Trading System, detailing how ML is integrated into trading strategies, how to implement custom ML models, and how to utilize advanced features like similarity analysis and grid search optimization. For basic trading strategy components, see [Trading Strategy Framework](#4).

## Machine Learning Framework Overview

Abu implements ML integration through the `AbuMLPd` base class, which provides a standardized interface for machine learning models. This framework allows traders to build custom ML models for price prediction, volatility classification, and trading signal filtering.

```mermaid
classDiagram
    class AbuML {
        +fit()
        +predict()
        +cross_val_score()
        +feature_selection()
        +plot_learning_curve()
        +plot_decision_function()
    }
    
    class AbuMLPd {
        <<abstract>>
        +make_xy()
        +__getattr__()
        +__call__()
    }
    
    class ClosePredict {
        +make_xy()
    }
    
    class BtcBigWaveClf {
        +make_xy()
        +btc_siblings_df()
    }
    
    class UmpDegFiter {
        +make_xy()
    }
    
    AbuMLPd "has" --> AbuML : fiter
    AbuMLPd <|-- ClosePredict
    AbuMLPd <|-- BtcBigWaveClf
    AbuMLPd <|-- UmpDegFiter
```

Sources: [abupy/MLBu/ABuMLPd.py:24-66](), [abupy/CoreBu/ABuFixes.py:193-328]()

## ML Model Implementation

Abu provides several ML model implementations that demonstrate different applications:

### Price Prediction Model

The `ClosePredict` class implements a regression model for predicting stock closing prices based on other price data and market features:

```python
# Example usage
close_predict = ClosePredict()
close_predict.adaboost_regressor_best()  # Select best AdaBoost regressor
close_predict.fit()  # Train the model
predictions = close_predict.predict(new_data)  # Make predictions
close_predict.feature_selection()  # Analyze feature importance
```

### Volatility Classification Model

The `BtcBigWaveClf` class demonstrates a classification approach for identifying high-volatility Bitcoin trading days:

```python
# How volatility is defined in the model
btc['big_wave'] = (btc.high - btc.low) / btc.pre_close > 0.055
```

This model applies innovative feature engineering by combining data from three consecutive trading days to create a rich feature set for prediction.

Sources: [abupy/MLBu/ABuMLPd.py:70-105](), [abupy/MLBu/ABuMLPd.py:158-289]()

## The Umpire Decision System

One of Abu's most innovative ML applications is the Umpire Decision System, which uses trained ML models to evaluate and filter trading signals.

```mermaid
flowchart TD
    A["Trading Signal"] --> B["Main Umpire"]
    B -- "Pass" --> C["Edge Umpire"]
    B -- "Block" --> D["Signal Rejected"]
    C -- "Pass" --> E["Execute Trade"]
    C -- "Block" --> F["Signal Rejected"]
    
    subgraph "Main Umpires"
    M1["AbuUmpMainDeg<br>(Trend Angles)"]
    M2["AbuUmpMainFull<br>(All Features)"]
    end
    
    subgraph "Edge Umpires"
    E1["AbuUmpEdgeDeg<br>(Trend Angles)"]
    E2["AbuUmpEdgePrice<br>(Price Ranking)"]
    E3["AbuUmpEdgeWave<br>(Wave Scoring)"]
    E4["AbuUmpEdgeMul<br>(Mixed Features)"]
    E5["AbuUmpEdgeFull<br>(All Features)"]
    end
    
    B --- M1
    B --- M2
    C --- E1
    C --- E2
    C --- E3
    C --- E4
    C --- E5
```

Sources: [abupy/UmpBu/ABuUmpMainDeg.py:17-146](), [abupy/UmpBu/ABuUmpMainFull.py:17-180]()

### Main Umpires

Main Umpires make primary decisions on whether to block or allow a trading signal. They're trained on historical trade results to recognize patterns associated with successful trades.

Key Main Umpire implementations:

| Umpire Class | Features Used | Purpose |
|--------------|---------------|---------|
| `AbuUmpMainDeg` | Trend fitting angles | Evaluate signals based on price trend directions |
| `AbuUmpMainFull` | Comprehensive feature set | Evaluate signals using all available features |

Sources: [abupy/UmpBu/ABuUmpMainDeg.py:95-146](), [abupy/UmpBu/ABuUmpMainFull.py:143-180]()

### Edge Umpires

Edge Umpires provide secondary filtering for trades that pass the Main Umpire. They focus on specific aspects of the signal to refine the decision.

Key Edge Umpire implementations:

| Umpire Class | Features Used | Purpose |
|--------------|---------------|---------|
| `AbuUmpEdgeDeg` | Trend angles | Evaluate trade based on price trend angles |
| `AbuUmpEdgePrice` | Price ranking | Evaluate relative price position |
| `AbuUmpEdgeWave` | Wave scores | Evaluate price oscillation patterns |
| `AbuUmpEdgeMul` | Mixed feature subset | Evaluate using a single feature from each category |
| `AbuUmpEdgeFull` | All features | Comprehensive evaluation using all features |

Sources: [abupy/UmpBu/ABuUmpEdgeDeg.py:97-148](), [abupy/UmpBu/ABuUmpEdgePrice.py:99-123](), [abupy/UmpBu/ABuUmpEdgeWave.py:98-122](), [abupy/UmpBu/ABuUmpEdgeMul.py:101-129](), [abupy/UmpBu/ABuUmpEdgeFull.py:120-157]()

## Feature Engineering

Abu provides extensive feature engineering capabilities that power both the Umpire system and custom ML models. These features extract meaningful signals from raw price data.

```mermaid
classDiagram
    class AbuMLFeature {
        +get_feature_ump_keys()
    }
    
    class AbuFeatureDeg {
        +buy_deg_ang21
        +buy_deg_ang42
        +buy_deg_ang60
        +buy_deg_ang252
    }
    
    class AbuFeaturePrice {
        +buy_price_rank60
        +buy_price_rank90
        +buy_price_rank120
        +buy_price_rank252
    }
    
    class AbuFeatureWave {
        +buy_wave_score1
        +buy_wave_score2
        +buy_wave_score3
    }
    
    class AbuFeatureAtr {
        +buy_atr_std
    }
    
    class AbuFeatureJump {
        +buy_jump_up_power
        +buy_jump_down_power
        +buy_diff_up_days
        +buy_diff_down_days
    }
    
    AbuMLFeature <|-- AbuFeatureDeg
    AbuMLFeature <|-- AbuFeaturePrice
    AbuMLFeature <|-- AbuFeatureWave
    AbuMLFeature <|-- AbuFeatureAtr
    AbuMLFeature <|-- AbuFeatureJump
```

Key feature categories include:

1. **Trend Angle Features** (`AbuFeatureDeg`)
   - Measure the slope angle of price trends over various time periods
   - Example: `buy_deg_ang21` calculates the slope of the 21-day price trend

2. **Price Ranking Features** (`AbuFeaturePrice`)
   - Calculate the current price's relative position within historical ranges
   - Example: `buy_price_rank252` measures where today's price ranks in the last 252 days

3. **Wave Score Features** (`AbuFeatureWave`)
   - Assess price oscillation patterns and wave characteristics
   - Example: `buy_wave_score1`, `buy_wave_score2`, `buy_wave_score3` score different aspects of price waves

4. **Volatility Features** (`AbuFeatureAtr`)
   - Measure price volatility using Average True Range (ATR)
   - Example: `buy_atr_std` standardizes the ATR for comparison

5. **Jump Features** (`AbuFeatureJump`)
   - Detect significant price jumps or gaps
   - Example: `buy_jump_up_power` measures the strength of upward price jumps

Sources: [abupy/UmpBu/ABuUmpMainFull.py:40-52](), [abupy/UmpBu/ABuUmpEdgeFull.py:40-52]()

## Similarity Analysis

Abu implements a powerful similarity analysis system to identify securities with similar price patterns. This functionality is valuable for diversification, correlation trading, and finding historical analogs.

```mermaid
flowchart LR
    A["Price Data"] --> B["Correlation Methods"]
    B --> C["Similarity Matrix"]
    C --> D["Find Similar Securities"]
    
    subgraph "Correlation Methods"
    B1["Pearson Correlation<br>ECoreCorrType.E_CORE_TYPE_PEARS"]
    B2["Spearman Correlation<br>ECoreCorrType.E_CORE_TYPE_SPERM"]
    B3["Sign Correlation<br>ECoreCorrType.E_CORE_TYPE_SIGN"]
    B4["Rolling Correlation<br>ECoreCorrType.E_CORE_TYPE_ROLLING"]
    end
```

The similarity analysis system offers multiple correlation calculation methods:

1. **Pearson Correlation** - Standard linear correlation
2. **Spearman Correlation** - Rank-based correlation for non-linear relationships
3. **Sign Correlation** - Direction-only correlation (ignores magnitude)
4. **Rolling Correlation** - Time-weighted correlation with higher weights on recent data

Key functions include:

- `corr_xy` - Calculate correlation between two time series
- `corr_matrix` - Generate correlation matrix for multiple securities 
- `rolling_corr` - Calculate weighted correlation with time decay

Example applications:
- Identifying related stocks for sector analysis
- Finding substitute securities for unavailable markets
- Building diversified portfolios based on correlation structures

Sources: [abupy/SimilarBu/ABuCorrcoef.py:23-44](), [abupy/SimilarBu/ABuCorrcoef.py:46-81](), [abupy/SimilarBu/ABuCorrcoef.py:122-205]()

## Grid Search Optimization

Abu includes a grid search module for systematic optimization of strategy parameters. This approach explores parameter combinations to identify optimal settings.

The grid search process:

```mermaid
flowchart TD
    A["Define Parameter Grid"] --> B["Generate Parameter Combinations"]
    B --> C["Execute Backtest for Each Combination"]
    C --> D["Evaluate Performance Metrics"]
    D --> E["Identify Optimal Parameters"]
```

Grid search optimization helps:
- Find optimal parameter values systematically
- Reduce overfitting by evaluating performance across multiple metrics
- Discover non-obvious parameter interactions
- Create more robust strategies

## Visualization and Analysis Tools

Abu provides comprehensive tools for visualizing and analyzing ML-based trading strategies.

Key visualization functions in `ABuTradeDrawer`:

1. `plot_his_trade` - Visualizes individual trades with buy/sell points and highlights profit/loss regions
2. `plot_capital_info` - Displays capital changes over time with trend analysis
3. `plot_bk_xd` and `plot_kp_xd` - Visualize breakout points and key price levels

For ML model analysis, Abu integrates with scikit-learn's visualization capabilities:

- Feature importance analysis
- Decision tree visualization
- Learning curve analysis
- Decision boundary visualization

Sources: [abupy/TradeBu/ABuTradeDrawer.py:32-138](), [abupy/TradeBu/ABuTradeDrawer.py:141-187]()

## Integration Example: Combining Umpires with Trading Strategies

To demonstrate how to integrate ML components with trading strategies, here's a conceptual example:

```python
from abupy import ABuPickTimeWorker, ABuUmpManager
from abupy import AbuUmpMainDeg, AbuUmpEdgePrice

# Create strategy
strategy = ABuPickTimeWorker(...)

# Create and configure Umpire manager
ump_manager = ABuUmpManager()

# Add main umpire for primary filtering
ump_manager.add_ump_main(AbuUmpMainDeg)

# Add edge umpire for secondary refinement
ump_manager.add_ump_edge(AbuUmpEdgePrice)

# Attach umpire manager to strategy
strategy.set_ump_manager(ump_manager)

# Run backtest with ML-enhanced strategy
result = strategy.run_pick_time_work()
```

This integration allows traditional technical analysis strategies to benefit from ML-based filtering, significantly improving performance by removing potentially unsuccessful trades.

## Summary

Abu's advanced features and ML integration provide powerful tools for developing sophisticated trading strategies. The combination of:

1. A flexible ML framework with `AbuMLPd`
2. Innovative Umpire system for ML-based trade filtering
3. Extensive feature engineering capabilities
4. Similarity analysis for finding correlated securities
5. Grid search for systematic parameter optimization
6. Comprehensive visualization and analysis tools

Creates a robust environment for developing, testing, and implementing ML-enhanced trading strategies.

To learn more about specific ML models used in Abu, see [Machine Learning Models](#8.1). For grid search optimization techniques, see [Grid Search Optimization](#8.2). To explore similarity analysis in depth, see [Similarity Analysis](#8.3).

---

# Page: Machine Learning Models

# Machine Learning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/CoreBu/ABuFixes.py](abupy/CoreBu/ABuFixes.py)
- [abupy/MLBu/ABuMLPd.py](abupy/MLBu/ABuMLPd.py)
- [abupy/MarketBu/ABuDataCache.py](abupy/MarketBu/ABuDataCache.py)
- [abupy/MarketBu/ABuSymbol.py](abupy/MarketBu/ABuSymbol.py)
- [abupy/SimilarBu/ABuCorrcoef.py](abupy/SimilarBu/ABuCorrcoef.py)
- [abupy/TradeBu/ABuTradeDrawer.py](abupy/TradeBu/ABuTradeDrawer.py)
- [python/c10.py](python/c10.py)

</details>



This document explains how machine learning (ML) is integrated into the Abu Quantitative Trading System. It covers the ML framework architecture, built-in models, feature engineering capabilities, and how these components interact with the trading strategy framework. For information about Grid Search optimization for ML model parameters, see [Grid Search Optimization](#8.2). For similarity analysis capabilities, see [Similarity Analysis](#8.3).

## Overview of Machine Learning in Abu

The Abu system incorporates machine learning through a structured framework that enables both prediction and classification tasks. The ML components are designed to work seamlessly with the trading system, providing tools for price prediction, market trend analysis, and trade decision optimization.

```mermaid
graph TD
    A["ML Framework"] --> B["Feature Engineering"]
    A --> C["Model Training"]
    A --> D["Model Evaluation"]
    A --> E["Prediction"]
    
    B --> B1["AbuMLPd Base Class"]
    B --> B2["Feature Extraction"]
    B --> B3["Data Standardization"]
    
    C --> C1["Regression Models"]
    C --> C2["Classification Models"]
    
    D --> D1["Cross Validation"]
    D --> D2["Performance Metrics"]
    
    E --> E1["Price Prediction"]
    E --> E2["Trend Classification"]
    E --> E3["Trade Decision Support"]
    
    E3 --> F["Umpire System"]
```

Sources: [abupy/MLBu/ABuMLPd.py:1-29](), [abupy/CoreBu/ABuFixes.py:1-22]()

## Machine Learning Framework Architecture

The Abu ML framework is built around the `AbuMLPd` class, which serves as a foundation for creating specific ML models. This class encapsulates the common functionality needed for feature engineering, model training, and prediction.

```mermaid
classDiagram
    class AbuMLPd {
        <<abstract>>
        +make_xy(**kwarg)
        +x
        +y
        +df
        +fiter: AbuML
    }
    
    class ClosePredict {
        +make_xy(**kwarg)
        +y_test
        +x_test
    }
    
    class BtcBigWaveClf {
        +make_xy(**kwarg)
        +btc_siblings_df()
    }
    
    class AbuML {
        +x
        +y
        +df
        +estimator
        +feature_selection()
        +cross_val_accuracy_score()
        +predict()
    }
    
    AbuMLPd <|-- ClosePredict
    AbuMLPd <|-- BtcBigWaveClf
    AbuMLPd --> AbuML
```

Sources: [abupy/MLBu/ABuMLPd.py:24-67]()

### AbuMLPd Base Class

The `AbuMLPd` class is an abstract base class that defines the interface for all machine learning models in Abu. It requires implementations to provide the `make_xy` method which prepares the feature matrices and target values.

Key features of `AbuMLPd`:
- Abstract method `make_xy(**kwarg)` must be implemented by subclasses
- Creates an instance of `AbuML` for model training and prediction
- Implements `__getattr__` to delegate calls to the internal `AbuML` instance

Sources: [abupy/MLBu/ABuMLPd.py:24-67]()

### Integration with scikit-learn

Abu heavily integrates with scikit-learn for its machine learning capabilities, with compatibility layers to handle different versions of the library. The system includes fixes for:

- Different scoring methods across sklearn versions
- Cross-validation functions
- Learning curve implementations
- Gaussian Mixture Models (GMM)

Sources: [abupy/CoreBu/ABuFixes.py:188-329]()

## Built-in Machine Learning Models

Abu provides several pre-built machine learning models for different trading-related tasks:

### ClosePredict

The `ClosePredict` class implements a model for predicting stock closing prices based on:
- Opening price
- High price
- Low price
- Previous close price
- Day of the week

Sample usage:
```python
close_predict = ClosePredict()
close_predict.adaboost_regressor_best()
close_predict.fit()
predict = close_predict.predict(test_data)
```

Sources: [abupy/MLBu/ABuMLPd.py:70-105](), [abupy/MLBu/ABuMLPd.py:107-142]()

### BtcBigWaveClf

The `BtcBigWaveClf` class implements a classifier for predicting significant price movements in Bitcoin. It:
- Creates features by grouping 3 consecutive trading days
- Standardizes feature values
- Transforms categorical features using one-hot encoding
- Generates compound features from multiple days of data

This model illustrates Abu's approach to feature engineering for time series data, creating complex features from raw pricing data.

Sources: [abupy/MLBu/ABuMLPd.py:158-289]()

## Feature Engineering for Machine Learning

Feature engineering is a critical component of the machine learning pipeline in Abu. The system provides utility functions for:

### Data Standardization

Abu uses scikit-learn's preprocessing utilities to standardize features, ensuring they have similar scales:

```python
from sklearn import preprocessing
scaler = preprocessing.StandardScaler()
feature = scaler.fit_transform(feature_values.reshape(-1, 1))
```

### Time-Series Feature Creation

The system has specialized methods for creating features from time series data:

1. **Lag Features**: Creating features from previous time periods
2. **Technical Indicators**: Including moving averages and volatility metrics
3. **Pattern Recognition**: Identifying specific price patterns
4. **Correlation Features**: Measuring relationships between different securities

Sources: [abupy/MLBu/ABuMLPd.py:239-289](), [abupy/SimilarBu/ABuCorrcoef.py:46-74]()

## Machine Learning Workflow

The typical workflow for using machine learning in Abu involves the following steps:

```mermaid
flowchart TD
    A["Market Data"] --> B["Feature Engineering"]
    B --> C["Train-Test Split"]
    C --> D["Model Training"]
    D --> E["Model Evaluation"]
    E --> F["Trading Strategy Integration"]
    
    B --> B1["Feature Extraction"]
    B --> B2["Feature Standardization"]
    B --> B3["Feature Selection"]
    
    D --> D1["Regression Models"]
    D --> D2["Classification Models"]
    
    E --> E1["Cross-Validation"]
    E --> E2["Performance Metrics"]
    
    F --> F1["Trade Decision Support"]
    F --> F2["Umpire System Integration"]
```

Sources: [python/c10.py:863-902]()

### Data Preparation

Data preparation for machine learning in Abu typically involves:

1. Loading historical price data using `ABuSymbolPd.make_kl_df()`
2. Splitting data into training and testing sets
3. Extracting features and target variables

The system includes data caching to improve performance when working with large datasets:

```python
# Cache data for faster access in subsequent runs
df, df_req_start, df_req_end = load_kline_df(symbol_key)
```

Sources: [abupy/MarketBu/ABuDataCache.py:133-172]()

### Model Training and Evaluation

Abu supports a variety of model training and evaluation approaches:

1. **Cross-Validation**: Using scikit-learn's `cross_val_score` for robust model evaluation
2. **Learning Curves**: Analyzing model performance as training data size increases
3. **Feature Importance**: Identifying which features contribute most to model performance

Example of model training and evaluation:
```python
# Train a model
estimator.fit(train_x, train_y)
# Evaluate using cross-validation
scores = cross_val_score(estimator, train_x, train_y, cv=10, scoring='accuracy')
```

Sources: [python/c10.py:323-343](), [python/c10.py:415-437]()

## Integration with Trading Strategies

The machine learning models in Abu can be integrated with trading strategies through:

### The Umpire System

The Umpire system is a key component that uses machine learning to refine trading decisions:

```mermaid
graph LR
    A["Trading Signal"] --> B["Umpire Decision System"]
    B --> C["ML-Based Trade Filter"]
    C --> D["Trade Execution"]
    
    B --> B1["Main Umpire<br>ABuUmpMainBase"]
    B --> B2["Edge Umpire<br>ABuUmpEdgeBase"]
    
    B1 --> ML["Machine Learning Models"]
    B2 --> ML
    
    ML --> ML1["Feature Extraction"]
    ML --> ML2["Model Training"]
    ML --> ML3["Prediction"]
```

The Umpire system uses machine learning to:
1. Analyze historical trades
2. Identify patterns that lead to successful or unsuccessful trades
3. Filter out potentially unprofitable trades before execution

Sources: [python/c10.py:914-946]()

### Prediction-Based Features

Machine learning predictions can be used as features in trading strategies:

1. **Price Predictions**: Using regression models to predict future prices
2. **Volatility Predictions**: Forecasting market volatility
3. **Trend Classification**: Identifying market trends and regime changes

Sources: [abupy/MLBu/ABuMLPd.py:161-182]()

## Performance Considerations

When using machine learning models in a trading context, several performance considerations are important:

| Consideration | Description | Implementation |
|---------------|-------------|----------------|
| Computational Efficiency | ML models need to process data efficiently | Caching mechanisms in `ABuDataCache` |
| Model Bias and Variance | Balance between underfitting and overfitting | Cross-validation and learning curves |
| Feature Selection | Identify most important features | `feature_selection()` method |
| Model Stability | Consistent performance across different market conditions | Testing on multiple market regimes |
| Latency | Fast prediction for timely trade execution | Optimized prediction methods |

Sources: [abupy/MLBu/ABuMLPd.py:144-145](), [abupy/MarketBu/ABuDataCache.py:31-42]()

## Example Use Cases

The Abu system supports several machine learning use cases for quantitative trading:

1. **Price Prediction**: Forecasting security prices using regression models
2. **Trade Classification**: Classifying potential trades as profitable or unprofitable
3. **Volatility Prediction**: Identifying periods of high market volatility
4. **Correlation Analysis**: Finding correlations between different securities

Sources: [python/c10.py:284-320](), [python/c10.py:439-496]()

## Visualization of Machine Learning Results

Abu provides visualization tools for machine learning model results, which can help in understanding model performance and behavior:

1. **Learning Curves**: Visualizing model performance as training data size increases
2. **Decision Boundaries**: Visualizing classification boundaries in feature space
3. **Feature Importance**: Visualizing the importance of different features
4. **Trade Performance**: Visualizing the performance of trades filtered by ML models

Sources: [abupy/TradeBu/ABuTradeDrawer.py:32-138]()

---

# Page: Grid Search Optimization

# Grid Search Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/MetricsBu/ABuGridSearch.py](abupy/MetricsBu/ABuGridSearch.py)
- [abupy/SimilarBu/ABuSimilar.py](abupy/SimilarBu/ABuSimilar.py)
- [abupy/UmpBu/ABuUmpMainBase.py](abupy/UmpBu/ABuUmpMainBase.py)
- [abupy/UtilBu/ABuProgress.py](abupy/UtilBu/ABuProgress.py)

</details>



## Purpose and Scope

This document explains the Grid Search Optimization system in Abu, which enables users to systematically explore and identify optimal trading strategy parameters. Grid search is a hyperparameter tuning technique that evaluates all possible combinations of specified parameter values to find the most effective configuration for a trading strategy.

The grid search functionality in Abu focuses on optimizing three main components:
1. Buy factors - strategies that determine when to enter positions
2. Sell factors - strategies that determine when to exit positions 
3. Stock pickers - strategies for selecting which securities to trade

For machine learning model optimization through other techniques, see [Machine Learning Models](#8.1).

## Overview of Grid Search in Abu

Grid search optimization in Abu is implemented as a systematic process that evaluates different combinations of strategy parameters to find the optimal set that maximizes trading performance.

```mermaid
flowchart TD
    A["Parameter Grid Definition"] --> B["Parameter Combinations Generation"]
    B --> C["Parallel Backtesting"]
    C --> D["Performance Scoring"]
    D --> E["Results Ranking"]
    E --> F["Optimal Parameter Selection"]
    
    subgraph "Parameter Grid"
        A
    end
    
    subgraph "Backtesting Engine"
        C
    end
    
    subgraph "Scoring System"
        D
        E
        F
    end
```

Sources: [abupy/MetricsBu/ABuGridSearch.py:31-440]()

## Grid Search Architecture

The grid search system consists of several key components working together to systematically evaluate trading strategies with different parameter configurations.

```mermaid
classDiagram
    class ParameterGrid {
        +param_grid
        +__iter__()
        +__len__()
        +__getitem__(ind)
    }
    
    class GridSearch {
        +combine_same_factor_class()
        +show_top_constraints_metrics()
        +show_top_score_metrics()
        +grid_search()
        +fit()
    }
    
    class AbuScoreTuple {
        +orders_pd
        +action_pd
        +capital
        +benchmark
        +buy_factors
        +sell_factors
        +stock_pickers
    }
    
    GridSearch --> ParameterGrid : uses
    GridSearch --> AbuScoreTuple : creates
    
    class AbuMetricsBase {
        +show_general()
    }
    
    AbuScoreTuple --> AbuMetricsBase : evaluated by
```

Sources: [abupy/MetricsBu/ABuGridSearch.py:35-84](), [abupy/MetricsBu/ABuGridSearch.py:177-439]()

## Core Components

### ParameterGrid

`ParameterGrid` is a utility class that handles the generation of all possible parameter combinations for grid search.

#### Key Features:
- Generates parameter combinations through iteration
- Provides length calculation of total combinations
- Supports indexed access to specific parameter combinations

```python
# Example of a parameter grid
param_grid = {
    'xd': [20, 30, 40],
    'past_factor': [2, 3],
    'up_deg_threshold': [3, 4]
}
```

Sources: [abupy/MetricsBu/ABuGridSearch.py:35-84]()

### GridSearch Class

The `GridSearch` class is the main implementation for conducting grid search optimization of trading strategies.

#### Key Methods:

1. **grid_search()**: Class method that runs grid search over buy and sell factors
2. **fit()**: Evaluates all parameter combinations and returns scores
3. **combine_same_factor_class()**: Reorganizes factor parameters for more efficient searching
4. **show_top_score_metrics()**: Displays the best performing parameter combinations

Sources: [abupy/MetricsBu/ABuGridSearch.py:177-439]()

## The Grid Search Process

### Parameter Preparation

Before running a grid search, parameters must be organized in the proper format. The `combine_same_factor_class` method helps transform individual factor definitions into the grid search format.

```mermaid
flowchart LR
    A["Individual Factor Definitions"] --> B["combine_same_factor_class()"]
    B --> C["Grid-Compatible Parameter Format"]
    C --> D["Parameters Ready for Grid Search"]
    
    subgraph "Original Format"
        A
    end
    
    subgraph "Transformation"
        B
    end
    
    subgraph "Grid Format"
        C
        D
    end
```

Sources: [abupy/MetricsBu/ABuGridSearch.py:181-244]()

#### Example Transformation

The method transforms individual factor definitions:

```python
# Before transformation
org_factor = [
    {'class': AClass, 'xd': 20, 'past_factor': 2, 'up_deg_threshold': 3},
    {'class': AClass, 'xd': 30, 'past_factor': 3, 'up_deg_threshold': 4},
    {'class': BClass, 'xd': 20, 'past_factor': 2, 'down_deg_threshold': -2},
    {'class': BClass, 'xd': 30, 'past_factor': 3, 'down_deg_threshold': -4}
]

# After transformation
[
    {'class': [AClass], 'xd': [20, 30], 'past_factor': [2, 3], 'up_deg_threshold': [3, 4]},
    {'class': [BClass], 'xd': [20, 30], 'past_factor': [2, 3], 'down_deg_threshold': [-4, -2]}
]
```

Sources: [abupy/MetricsBu/ABuGridSearch.py:186-217]()

### Running Grid Search

The `grid_search` class method provides a simplified interface for running grid search with buy and sell factors.

```mermaid
flowchart TD
    A["Define Parameter Grid"] --> B["Check Symbol Data"]
    B --> C["Generate Buy/Sell Factor Grid"]
    C --> D["Create GridSearch Instance"]
    D --> E["Execute fit() Method"]
    E --> F["Retrieve Best Parameters"]
    F --> G["Display Best Results"]
    
    subgraph "Setup"
        A
        B
        C
        D
    end
    
    subgraph "Execution"
        E
    end
    
    subgraph "Results"
        F
        G
    end
```

Sources: [abupy/MetricsBu/ABuGridSearch.py:286-362]()

### Parallel Processing Implementation

Abu's grid search uses parallel processing to evaluate multiple parameter combinations simultaneously, significantly improving performance for large parameter spaces.

```mermaid
flowchart TD
    A["Parameter Combinations"] --> B["Split Into Tasks"]
    B --> C["Distribute to Parallel Processes"]
    C --> D1["Process 1"]
    C --> D2["Process 2"]
    C --> D3["..."]
    C --> D4["Process N"]
    D1 --> E["Collect Results"]
    D2 --> E
    D3 --> E
    D4 --> E
    E --> F["Combine and Score"]
    
    subgraph "Task Distribution"
        A
        B
        C
    end
    
    subgraph "Parallel Execution"
        D1
        D2
        D3
        D4
    end
    
    subgraph "Results Processing"
        E
        F
    end
```

Sources: [abupy/MetricsBu/ABuGridSearch.py:385-439](), [abupy/UtilBu/ABuProgress.py:175-324]()

## The Fit Method

The `fit` method is the core component of the `GridSearch` class that handles the actual execution of the grid search process.

### Key Steps:

1. Prepare the market data (using `kl_pd_manager`)
2. Generate all factor combinations using product of buy factors, sell factors, and stock pickers
3. Split factor combinations for parallel processing
4. Execute backtests in parallel for each combination
5. Collect and combine results
6. Score and rank parameter combinations
7. Return the scores and factor combination tuples

Sources: [abupy/MetricsBu/ABuGridSearch.py:385-439]()

### Worker Process Function

The `grid_search_mul_process` function serves as the worker for each parallel process, performing these steps:

1. Apply buy factors, sell factors, and stock pickers to a set of symbols
2. Execute the trading strategy with the given parameters
3. Return the results as an `AbuScoreTuple` object

Sources: [abupy/MetricsBu/ABuGridSearch.py:106-173]()

## Progress Tracking

Abu's grid search implementation includes a comprehensive progress tracking system to monitor the execution of potentially time-consuming grid searches.

```mermaid
flowchart TD
    A["Start Grid Search"] --> B["Create AbuMulPidProgress"]
    B --> C["Split Tasks for Processes"]
    C --> D["Monitor and Display Progress"]
    D --> E["Check Process Status"]
    E --> F["Clean Up Progress Indicators"]
    
    subgraph "Progress Initialization"
        A
        B
    end
    
    subgraph "Execution with Progress"
        C
        D
        E
    end
    
    subgraph "Completion"
        F
    end
```

Sources: [abupy/UtilBu/ABuProgress.py:66-173](), [abupy/UtilBu/ABuProgress.py:175-324]()

## Evaluating Results

After grid search execution, the results can be evaluated using specialized visualization and analysis methods.

### Viewing Top Performers

The `show_top_score_metrics` method displays the best performing parameter combinations based on their scores:

```python
# Example usage
GridSearch.show_top_score_metrics(scores, score_tuple_array, top_cnt=10)
```

This shows:
- The buy factors used
- The sell factors used
- Detailed performance metrics

Sources: [abupy/MetricsBu/ABuGridSearch.py:262-283]()

### Using Result Constraints

The `show_top_constraints_metrics` method allows adding additional constraints when viewing top results:

```python
# Example usage
GridSearch.show_top_constraints_metrics(constraints, scores, score_tuple_array, top_cnt=10)
```

Sources: [abupy/MetricsBu/ABuGridSearch.py:247-261]()

## Integration with Other Abu Components

The grid search functionality integrates with several other components of the Abu system.

### Position in the Overall Abu Architecture

```mermaid
flowchart TD
    A["Abu Quantitative Trading System"] --> B["Strategy Framework"]
    A --> C["Market Data System"]
    A --> D["AI & ML Components"]
    A --> E["Execution & Analysis"]
    
    B --> B1["Buy Factors"]
    B --> B2["Sell Factors"]
    B --> B3["Stock Pickers"]
    
    D --> D1["Feature Engineering"]
    D --> D2["Grid Search Optimization"]
    D --> D3["Similarity Analysis"]
    
    D2 --> F["Parameter Optimization"]
    F --> B1
    F --> B2
    F --> B3
    
    E --> E1["Performance Metrics"]
    E1 --> D2
```

Sources: [abupy/MetricsBu/ABuGridSearch.py:106-439](), [abupy/SimilarBu/ABuSimilar.py:1-431]()

### Data Flow in Grid Search

```mermaid
flowchart LR
    A["Parameter Definitions"] --> B["GridSearch"]
    C["Market Data"] --> B
    D["Benchmark"] --> B
    
    B --> E["Backtest Execution"]
    E --> F["Performance Evaluation"]
    F --> G["Scored Results"]
    G --> H["Optimal Parameters"]
    
    subgraph "Input"
        A
        C
        D
    end
    
    subgraph "Processing"
        B
        E
        F
    end
    
    subgraph "Output"
        G
        H
    end
```

Sources: [abupy/MetricsBu/ABuGridSearch.py:286-362](), [abupy/MetricsBu/ABuGridSearch.py:385-439]()

## Example Usage

Here's an example of how to use grid search to optimize a trading strategy:

```python
# Define parameter grids for buy and sell factors
buy_factors = {
    'class': [AbuFactorBuyBreak],
    'xd': [20, 30, 40],
    'break_factor': [1.0, 1.2, 1.5]
}

sell_factors = {
    'class': [AbuFactorSellNDay],
    'sell_n': [5, 10, 15],
    'expect_profit': [0.1, 0.15, 0.2]
}

# Run grid search
scores, score_tuple_array = GridSearch.grid_search(
    choice_symbols=['AAPL', 'MSFT', 'GOOG'],
    buy_factors=buy_factors,
    sell_factors=sell_factors,
    read_cash=100000
)

# Show the top performing parameter combinations
GridSearch.show_top_score_metrics(scores, score_tuple_array, top_cnt=5)
```

Sources: [abupy/MetricsBu/ABuGridSearch.py:286-362]()

## Performance Considerations

When using grid search, consider the following performance implications:

1. **Parameter Space Size**: The number of parameter combinations grows exponentially with the number of parameters and their possible values. 

2. **Parallelization**: The system automatically distributes the workload across available CPU cores, but extremely large parameter spaces can still take significant time.

3. **Local Data Mode**: Grid search works best in `E_DATA_FETCH_FORCE_LOCAL` mode to avoid network bottlenecks.

4. **Memory Usage**: Each parameter combination requires memory for its backtest results, which can add up quickly for large grid searches.

Sources: [abupy/MetricsBu/ABuGridSearch.py:385-439](), [abupy/MetricsBu/ABuGridSearch.py:406-411]()

## Best Practices

1. **Start Small**: Begin with a coarse parameter grid and refine it based on initial results.

2. **Use Reasonable Ranges**: Define parameter ranges that are likely to contain optimal values based on domain knowledge.

3. **Consider Parameter Dependencies**: Some parameters may be interdependent; consider this when defining your parameter grid.

4. **Evaluate Overfitting**: The optimal parameters may overfit to historical data; consider cross-validation approaches.

5. **Use Appropriate Metrics**: Choose scoring metrics that align with your trading goals (e.g., Sharpe ratio, total return, max drawdown).

Sources: [abupy/MetricsBu/ABuGridSearch.py:383-439]()

## Summary

The Grid Search Optimization system in Abu provides a powerful framework for systematically finding optimal parameters for trading strategies. By evaluating different combinations of buy factors, sell factors, and stock pickers, traders can identify strategies that maximize their desired performance metrics.

The system's parallel processing capabilities enable efficient exploration of large parameter spaces, while its integration with the rest of the Abu framework ensures a seamless workflow from parameter optimization to strategy execution.

---

# Page: Similarity Analysis

# Similarity Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [abupy/CoreBu/ABuFixes.py](abupy/CoreBu/ABuFixes.py)
- [abupy/MLBu/ABuMLPd.py](abupy/MLBu/ABuMLPd.py)
- [abupy/MarketBu/ABuDataCache.py](abupy/MarketBu/ABuDataCache.py)
- [abupy/MetricsBu/ABuGridSearch.py](abupy/MetricsBu/ABuGridSearch.py)
- [abupy/SimilarBu/ABuCorrcoef.py](abupy/SimilarBu/ABuCorrcoef.py)
- [abupy/SimilarBu/ABuSimilar.py](abupy/SimilarBu/ABuSimilar.py)
- [abupy/TradeBu/ABuTradeDrawer.py](abupy/TradeBu/ABuTradeDrawer.py)
- [abupy/UmpBu/ABuUmpMainBase.py](abupy/UmpBu/ABuUmpMainBase.py)
- [abupy/UtilBu/ABuProgress.py](abupy/UtilBu/ABuProgress.py)

</details>



## Purpose and Overview

The Similarity Analysis system in Abu Quantitative Trading Framework enables traders to find securities with price movement patterns similar to a target security. This is valuable for portfolio diversification, pairs trading strategies, and market correlation analysis. The system provides multiple correlation coefficient calculation methods and flexible time frame options for similarity detection.

This page describes the core components and functionality of Abu's similarity analysis tools. For information about Grid Search optimization, see [Grid Search Optimization](#8.2).

## Core Components

The Similarity Analysis functionality is built on several core components that work together to provide correlation-based similarity analysis for financial time series data.

```mermaid
graph TD
    A["Similarity Analysis System"] --> B["ABuSimilar Module"]
    A --> C["ABuCorrcoef Module"]
    A --> D["Data Collection System"]
    
    B --> B1["Similar Security Finders<br/>find_similar_with_*()"]
    B --> B2["Correlation Processing<br/>_handle_market_change_df()"]
    B --> B3["Market Data Collection<br/>_all_market_cg(), _net_cg_df_create()"]
    
    C --> C1["Correlation Types<br/>ECoreCorrType"]
    C --> C2["Correlation Functions<br/>corr_xy(), corr_matrix()"]
    C --> C3["Rolling Correlation<br/>rolling_corr()"]
    
    D --> D1["Parallel Data Collection<br/>_make_symbols_cg_df()"]
    D --> D2["Progress Tracking<br/>AbuProgress"]
```

Sources: [abupy/SimilarBu/ABuSimilar.py:1-431](), [abupy/SimilarBu/ABuCorrcoef.py:1-247](), [abupy/UtilBu/ABuProgress.py:1-438]()

## Correlation Types

The system supports multiple correlation coefficient calculation methods, defined in the `ECoreCorrType` enum:

| Correlation Type | Enum Value | Description |
|------------------|------------|-------------|
| Pearson | `E_CORE_TYPE_PEARS` | Standard Pearson correlation coefficient |
| Spearman | `E_CORE_TYPE_SPERM` | Rank-based Spearman correlation coefficient |
| Sign-based | `E_CORE_TYPE_SIGN` | Correlation based on sign (+/-) of price changes |
| Rolling Time-weighted | `E_CORE_TYPE_ROLLING` | Time-weighted correlation with more recent data having higher weight |

Sources: [abupy/SimilarBu/ABuCorrcoef.py:23-39]()

## Similarity Finding Functions

The system provides three main functions for finding similar securities, each with different ways to specify the time range:

```mermaid
graph LR
    A["User"] --> B["find_similar_with_se()"]
    A --> C["find_similar_with_folds()"]
    A --> D["find_similar_with_cnt()"]
    
    B["find_similar_with_se()<br/>(start-end dates)"] --> E["_find_similar()"]
    C["find_similar_with_folds()<br/>(years of data)"] --> E
    D["find_similar_with_cnt()<br/>(number of days)"] --> E
    
    E --> F["_all_market_cg()"]
    F --> G["_net_cg_df_create()"]
    G --> H["Parallel Data Collection"]
    
    E --> I["_handle_market_change_df()"]
    I --> J["Correlation Calculation"]
    J --> K["Visualization<br/>ABuSimilarDrawing.draw_show_close()"]
```

Sources: [abupy/SimilarBu/ABuSimilar.py:89-171](), [abupy/SimilarBu/ABuSimilar.py:310-353]()

### Function Comparison

| Function | Time Range Specification | Main Parameter |
|----------|-------------------------|---------------|
| `find_similar_with_se()` | Specific start and end dates | `start`, `end` (date strings) |
| `find_similar_with_folds()` | Number of years of data | `n_folds` (integer) |
| `find_similar_with_cnt()` | Number of trading days | `cmp_cnt` (integer) |

All functions share common optional parameters:
- `show_cnt`: Number of top similar securities to display
- `rolling`: Whether to use time-weighted correlation
- `corr_type`: Correlation coefficient calculation method

Sources: [abupy/SimilarBu/ABuSimilar.py:125-171]()

## Data Flow Process

The similarity analysis process involves collecting price change data for multiple securities and calculating correlation coefficients between them. The system uses parallel processing to handle large datasets efficiently.

```mermaid
flowchart TB
    subgraph "Input Stage"
        A["Target Symbol"] --> B["Time Range Specification"]
    end
    
    subgraph "Data Collection Stage"
        B --> C["_all_market_cg()"]
        C --> D["Create Benchmark"]
        D --> E["_net_cg_df_create()"]
        E --> F["Split Market Symbols"]
        F --> G["Parallel Processing"]
        G --> H["_make_symbols_cg_df()"]
        H --> I["Concatenate Results"]
    end
    
    subgraph "Correlation Stage"
        I --> J["_handle_market_change_df()"]
        J --> K["Select Correlation Method"]
        K --> L["Calculate Correlations"]
        L --> M["Sort by Correlation"]
    end
    
    subgraph "Output Stage"
        M --> N["Return Sorted Results"]
        N --> O["Visualize Top Results"]
    end
```

Sources: [abupy/SimilarBu/ABuSimilar.py:274-307](), [abupy/SimilarBu/ABuSimilar.py:231-271](), [abupy/SimilarBu/ABuSimilar.py:310-353]()

## Parallel Processing Architecture

The system uses parallel processing to efficiently handle the computation-intensive task of collecting price change data for multiple securities. This is particularly important when analyzing entire markets with thousands of securities.

```mermaid
graph TB
    A["_net_cg_df_create()"] --> B["Get All Market Symbols"]
    B --> C["Split Symbols into Tasks"]
    C --> D["Parallel Processing"]
    
    D --> E["Process 1<br/>_make_symbols_cg_df()"]
    D --> F["Process 2<br/>_make_symbols_cg_df()"]
    D --> G["Process 3<br/>_make_symbols_cg_df()"]
    D --> H["Process N<br/>_make_symbols_cg_df()"]
    
    E --> I["Combine Results"]
    F --> I
    G --> I
    H --> I
    
    I --> J["Return Market Change DataFrame"]
```

Sources: [abupy/SimilarBu/ABuSimilar.py:231-271](), [abupy/SimilarBu/ABuSimilar.py:175-204]()

## Detailed API

### find_similar_with_se

Finds securities with similar price movements using specific start and end dates.

```python
find_similar_with_se(symbol, start, end, show_cnt=10, rolling=False, show=True, 
                     corr_type=ECoreCorrType.E_CORE_TYPE_PEARS)
```

**Parameters:**
- `symbol`: Symbol object or string representing the target security
- `start`: Start date string (e.g., '2015-01-01')
- `end`: End date string (e.g., '2017-01-01')
- `show_cnt`: Number of most similar securities to display
- `rolling`: Whether to use time-weighted correlation
- `show`: Whether to visualize the results
- `corr_type`: Correlation coefficient calculation method

**Returns:**
Sorted list of tuples containing (symbol, correlation value) pairs

### find_similar_with_folds

Finds securities with similar price movements using a number of years of data.

```python
find_similar_with_folds(symbol, n_folds=2, show_cnt=10, rolling=False, show=True,
                        corr_type=ECoreCorrType.E_CORE_TYPE_PEARS)
```

**Parameters:**
- `symbol`: Symbol object or string representing the target security
- `n_folds`: Number of years of data to use
- `show_cnt`: Number of most similar securities to display
- `rolling`: Whether to use time-weighted correlation
- `show`: Whether to visualize the results
- `corr_type`: Correlation coefficient calculation method

**Returns:**
Sorted list of tuples containing (symbol, correlation value) pairs

### find_similar_with_cnt

Finds securities with similar price movements using a specific number of trading days.

```python
find_similar_with_cnt(symbol, cmp_cnt=60, show_cnt=10, rolling=False, show=True,
                      corr_type=ECoreCorrType.E_CORE_TYPE_PEARS)
```

**Parameters:**
- `symbol`: Symbol object or string representing the target security
- `cmp_cnt`: Number of trading days to compare
- `show_cnt`: Number of most similar securities to display
- `rolling`: Whether to use time-weighted correlation
- `show`: Whether to visualize the results
- `corr_type`: Correlation coefficient calculation method

**Returns:**
Sorted list of tuples containing (symbol, correlation value) pairs

Sources: [abupy/SimilarBu/ABuSimilar.py:125-171]()

## Correlation Calculation Internals

The core correlation calculations are implemented in the `ABuCorrcoef` module, which provides various methods for calculating correlation coefficients. The system uses numpy and pandas for efficient numerical calculations.

### Correlation Functions

The main correlation functions are:

- `corr_xy(x, y, similar_type, **kwargs)`: Calculates correlation between two series
- `corr_matrix(df, similar_type, **kwargs)`: Calculates correlation matrix for a dataframe
- `rolling_corr(df, ss, window)`: Calculates time-weighted rolling correlations

The rolling correlation is especially useful for time series data as it gives higher weight to more recent data:

```mermaid
graph LR
    A["Time Series Data"] --> B["Split into Windows"]
    B --> C["Calculate Correlation for Each Window"]
    C --> D["Apply Time Weights"]
    D --> E["Sum Weighted Correlations"]
```

Sources: [abupy/SimilarBu/ABuCorrcoef.py:46-81](), [abupy/SimilarBu/ABuCorrcoef.py:85-118](), [abupy/SimilarBu/ABuCorrcoef.py:122-205]()

## Multi-Correlation Analysis

The system also provides a function for analyzing multiple correlation methods simultaneously:

```python
multi_corr_df(corr_jobs, cmp_cnt=252, n_folds=None, start=None, end=None)
```

This function calculates correlations using multiple methods specified in `corr_jobs` and returns a dictionary of correlation matrices. This is useful for comparing different correlation methods on the same dataset.

Sources: [abupy/SimilarBu/ABuSimilar.py:356-430]()

## Integration with Other Abu Systems

The Similarity Analysis system integrates with other components of the Abu Quantitative Trading Framework:

```mermaid
graph TD
    A["Similarity Analysis<br/>ABuSimilar"] --> B["Market Data System<br/>ABuSymbolPd"]
    A --> C["Progress Tracking<br/>AbuProgress"]
    A --> D["Parallel Processing<br/>ABuParallel"]
    A --> E["Environment Settings<br/>ABuEnv"]
    A --> F["Technical Analysis<br/>ABuTLExecute"]
    
    A --> G["Visualization<br/>ABuSimilarDrawing"]
    G --> H["Trade Visualization<br/>ABuTradeDrawer"]
```

Sources: [abupy/SimilarBu/ABuSimilar.py:17-33](), [abupy/TradeBu/ABuTradeDrawer.py:32-216]()

## Usage Example

Here's a basic example of how to use the similarity analysis system:

```python
# Find securities similar to Apple in the past 60 trading days
from abupy.SimilarBu import ABuSimilar
from abupy.SimilarBu.ABuCorrcoef import ECoreCorrType

# Using Pearson correlation
similar_stocks = ABuSimilar.find_similar_with_cnt('usAAPL', cmp_cnt=60, show_cnt=5)

# Using Spearman correlation
similar_stocks_spearman = ABuSimilar.find_similar_with_cnt(
    'usAAPL', 
    cmp_cnt=60, 
    show_cnt=5, 
    corr_type=ECoreCorrType.E_CORE_TYPE_SPERM
)

# Using time-weighted correlation
similar_stocks_rolling = ABuSimilar.find_similar_with_cnt(
    'usAAPL', 
    cmp_cnt=60, 
    show_cnt=5, 
    rolling=True
)
```

The results will include visualizations of the price movements of the top similar securities and their correlation coefficients with the target security.

## Summary

The Similarity Analysis system provides powerful tools for identifying securities with similar price movement patterns. By supporting multiple correlation methods and flexible time frame options, it enables traders to discover relationships between different securities that can be leveraged in trading strategies. The system's use of parallel processing ensures efficient computation even when analyzing large markets.