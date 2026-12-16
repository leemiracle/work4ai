# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [catalyst/examples/running_catalyst_in_jupyter_notebook.ipynb](catalyst/examples/running_catalyst_in_jupyter_notebook.ipynb)
- [catalyst/finance/risk/cumulative.py](catalyst/finance/risk/cumulative.py)
- [catalyst/finance/risk/period.py](catalyst/finance/risk/period.py)
- [catalyst/patches/stats.py](catalyst/patches/stats.py)
- [catalyst/support/issue_126.py](catalyst/support/issue_126.py)
- [docs/.gitignore](docs/.gitignore)
- [docs/CNAME](docs/CNAME)
- [docs/source/beginner-tutorial.rst](docs/source/beginner-tutorial.rst)
- [docs/source/development-guidelines.rst](docs/source/development-guidelines.rst)
- [docs/source/example-algos.rst](docs/source/example-algos.rst)
- [docs/source/features.rst](docs/source/features.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intervals.rst](docs/source/intervals.rst)
- [docs/source/live-trading.rst](docs/source/live-trading.rst)
- [docs/source/releases.rst](docs/source/releases.rst)
- [docs/source/utilities.rst](docs/source/utilities.rst)
- [docs/source/videos.rst](docs/source/videos.rst)

</details>



Catalyst is an open-source algorithmic trading library for cryptocurrencies built on top of Zipline. It enables developers to create, backtest, and deploy trading strategies using cryptocurrency assets across multiple exchanges. This overview introduces the core architecture, components, and capabilities of Catalyst to help users understand how the system operates.

For specifics on installation, refer to [Installation and Setup](#1.2). If you're looking for information on how to use Catalyst for live trading, see [Exchange Integration](#2.2).

## Purpose and Key Capabilities

Catalyst was designed to provide a comprehensive platform for algorithmic cryptocurrency trading with the following key capabilities:

- **Backtesting**: Test trading strategies against historical market data
- **Live Trading**: Execute strategies in real-time on supported cryptocurrency exchanges
- **Paper Trading**: Simulate live trading with real-time data but without actual transactions
- **Multi-Exchange Support**: Trade on several major cryptocurrency exchanges, including Binance, Bitfinex, Bittrex, and Poloniex
- **Data Management**: Ingest, store, and access historical pricing data
- **Risk Analysis**: Calculate performance metrics like Sharpe ratio, drawdown, and volatility

Sources: [README.rst:24-66](), [docs/source/beginner-tutorial.rst:7-23](), [docs/source/live-trading.rst:1-68]()

## System Architecture

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["CLI (catalyst command)"]
        PythonAPI["Python API"]
        Jupyter["Jupyter Integration"]
    end

    subgraph "Core Framework"
        TradingAlgo["TradingAlgorithm"]
        ExchangeAlgo["ExchangeTradingAlgorithm"]
        DataPortal["DataPortal"]
        PerformanceTracker["PerformanceTracker"]
        Blotter["Blotter/ExchangeBlotter"]
    end

    subgraph "Data Management"
        IngestExchange["ingest-exchange command"]
        DataBundles["Exchange Data Bundles"]
        BcolzReader["BcolzExchangeBarReader"]
        BcolzWriter["BcolzExchangeBarWriter"]
    end

    subgraph "Exchange Integration"
        CCXT["CCXT Library"]
        Exchanges["Cryptocurrency Exchanges"]
    end

    subgraph "Asset Management"
        AssetFinder["AssetFinder"]
        TradingPair["TradingPair Assets"]
    end

    subgraph "Performance Analytics"
        RiskMetrics["Risk Metrics"]
        CumulativeReturn["Cumulative Returns"]
        Sharpe["Sharpe/Sortino Ratios"]
    end

    CLI --> TradingAlgo
    PythonAPI --> TradingAlgo
    Jupyter --> TradingAlgo
    
    TradingAlgo --> ExchangeAlgo
    ExchangeAlgo --> DataPortal
    ExchangeAlgo --> Blotter
    ExchangeAlgo --> PerformanceTracker
    
    DataPortal --> BcolzReader
    DataPortal --> CCXT
    IngestExchange --> DataBundles
    DataBundles --> BcolzWriter
    
    Blotter --> CCXT
    CCXT --> Exchanges
    
    DataPortal --> AssetFinder
    AssetFinder --> TradingPair
    
    PerformanceTracker --> RiskMetrics
    RiskMetrics --> CumulativeReturn
    RiskMetrics --> Sharpe
```

This diagram shows the major components of Catalyst and their relationships. The system follows a modular design where user interfaces communicate with the core framework, which handles algorithm execution, data access, order management, and performance tracking.

Sources: [docs/source/beginner-tutorial.rst:29-46](), [docs/source/live-trading.rst:8-27](), [catalyst/finance/risk/cumulative.py:49-171]()

## Algorithm Execution Flow

```mermaid
sequenceDiagram
    participant User as "User Algorithm"
    participant Runner as "run_algorithm()"
    participant TradingAlgo as "TradingAlgorithm"
    participant DataPortal as "DataPortal"
    participant Blotter as "Blotter"
    participant PerformanceTracker as "PerformanceTracker"
    
    User->>Runner: Define initialize(), handle_data(), analyze()
    Runner->>TradingAlgo: Create algorithm instance
    TradingAlgo->>TradingAlgo: initialize(context)
    
    alt Backtesting Mode
        loop For each time step
            TradingAlgo->>DataPortal: Request market data
            DataPortal-->>TradingAlgo: Return data
            TradingAlgo->>TradingAlgo: handle_data(context, data)
            TradingAlgo->>Blotter: Place orders
            Blotter->>Blotter: Simulate orders
            Blotter-->>TradingAlgo: Return transactions
            TradingAlgo->>PerformanceTracker: Update performance
        end
    else Live Trading Mode
        loop Every minute
            TradingAlgo->>DataPortal: Request market data
            DataPortal-->>TradingAlgo: Return data
            TradingAlgo->>TradingAlgo: handle_data(context, data)
            TradingAlgo->>Blotter: Place orders
            Blotter->>Exchanges: Execute orders
            Exchanges-->>Blotter: Return order status
            Blotter-->>TradingAlgo: Return transactions
            TradingAlgo->>PerformanceTracker: Update performance
        end
    end
    
    TradingAlgo->>TradingAlgo: analyze(context, performance)
    TradingAlgo-->>Runner: Return performance data
    Runner-->>User: Display/return results
```

This sequence diagram illustrates how a trading algorithm runs in Catalyst. Every algorithm must define `initialize()` and `handle_data()` functions, and optionally an `analyze()` function. The system handles the execution flow differently depending on whether it's in backtesting or live trading mode.

Sources: [docs/source/beginner-tutorial.rst:29-46](), [docs/source/beginner-tutorial.rst:155-187](), [docs/source/live-trading.rst:32-69]()

## Trading Modes

Catalyst supports three different modes of operation:

| Mode | Live | Simulate Orders | Description |
|------|------|-----------------|-------------|
| Backtesting | False | True | Tests strategies against historical data |
| Paper Trading | True | True | Uses real-time data but simulates orders |
| Live Trading | True | False | Uses real-time data and executes real orders |

In backtesting mode, the algorithm processes historical data at the speed limited only by computation. In paper and live trading modes, the algorithm processes data in real-time, with `handle_data()` being called once per minute.

Sources: [docs/source/live-trading.rst:32-69](), [docs/source/beginner-tutorial.rst:155-187]()

## Data Management System

```mermaid
graph TD
    subgraph "Data Ingestion"
        IngestCommand["catalyst ingest-exchange"]
        Download["Download Historical Data"]
        Bundle["Exchange Bundle"]
    end

    subgraph "Data Storage"
        BcolzMin["Minute Data (Bcolz)"]
        BcolzDay["Daily Data (Bcolz)"]
        AssetDB["Asset Database (SQLite)"]
    end

    subgraph "Data Access API"
        DataPortal["DataPortal"]
        BarData["BarData"]
        History["data.history()"]
        Current["data.current()"]
    end

    subgraph "Exchange Connection"
        CCXT["CCXT Library"]
        LiveData["Real-time Data"]
        Exchanges["Cryptocurrency Exchanges"]
    end

    IngestCommand --> Download
    Download --> Bundle
    Bundle --> BcolzMin
    Bundle --> BcolzDay
    Bundle --> AssetDB

    DataPortal --> BcolzMin
    DataPortal --> BcolzDay
    DataPortal --> AssetDB
    DataPortal --> CCXT

    BarData --> DataPortal
    History --> BarData
    Current --> BarData

    CCXT --> LiveData
    CCXT --> Exchanges
```

Catalyst manages data through "bundles" - packages of historical price data organized by exchange, asset pair, and frequency (daily or minute). The `ingest-exchange` command downloads this data and stores it in Bcolz format. During algorithm execution, the `DataPortal` provides a unified interface for accessing both historical and real-time data.

Sources: [docs/source/beginner-tutorial.rst:91-146](), [docs/source/live-trading.rst:90-103]()

## Asset Management and Naming Convention

Catalyst introduces a standardized naming convention for trading pairs across all exchanges:

```
{base_currency}_{quote_currency}
```

For example, `btc_usd` represents Bitcoin with US Dollar as the quote currency. This naming convention helps overcome inconsistencies across different exchanges. Asset identification is handled by the `AssetFinder` class, which resolves asset symbols to `TradingPair` objects.

To obtain an asset object in an algorithm, use the `symbol()` function:

```python
bitcoin_usd = symbol('btc_usd')
ethereum_bitcoin = symbol('eth_btc')
```

Sources: [docs/source/live-trading.rst:103-140](), [docs/source/features.rst:55-114]()

## Exchange Integration

Catalyst connects to cryptocurrency exchanges through the CCXT library, which provides a unified API for trading on various exchanges. The supported exchanges include:

- Binance
- Bitfinex
- Bittrex
- Poloniex
- And several others with varying levels of support

Exchange authentication is handled through an `auth.json` file stored in the `~/.catalyst/data/exchanges/{exchange_name}/` directory.

Sources: [docs/source/live-trading.rst:5-27](), [docs/source/live-trading.rst:70-89]()

## Performance Tracking

Performance tracking is handled by the `PerformanceTracker` class which uses the `RiskMetricsCumulative` and `RiskMetricsPeriod` classes to calculate various risk and performance metrics:

- Algorithm and benchmark returns
- Alpha and beta
- Sharpe and Sortino ratios
- Maximum drawdown
- Volatility
- Information ratio

These metrics are calculated during algorithm execution and can be analyzed in the `analyze()` function.

Sources: [catalyst/finance/risk/cumulative.py:49-171](), [catalyst/finance/risk/period.py:50-105]()

## User Interfaces

Catalyst provides three main interfaces for interacting with the system:

1. **Command Line Interface (CLI)**: Run algorithms from the command line using the `catalyst` command
2. **Python API**: Use the `run_algorithm()` function to run algorithms programmatically
3. **Jupyter Notebook**: Use the `%%catalyst` magic command to run algorithms in notebooks

Each interface allows users to configure parameters such as start and end dates, capital base, and exchange name.

Sources: [docs/source/beginner-tutorial.rst:159-213](), [docs/source/beginner-tutorial.rst:656-848]()

## Algorithm Structure

Every Catalyst algorithm consists of at least two required functions:

1. **`initialize(context)`**: Called once at the beginning to set up the algorithm
2. **`handle_data(context, data)`**: Called on each time step (daily or minute)

And one optional function:

3. **`analyze(context, perf)`**: Called at the end to analyze performance

The `context` object is a persistent namespace that maintains state between function calls. The `data` object provides access to current and historical market data.

Example of a simple algorithm:

```python
def initialize(context):
    context.asset = symbol('btc_usd')

def handle_data(context, data):
    order(context.asset, 1)
    record(btc = data.current(context.asset, 'price'))

def analyze(context, perf):
    # Analyze and visualize performance
    plt.plot(perf.portfolio_value)
    plt.show()
```

Sources: [docs/source/beginner-tutorial.rst:29-46](), [docs/source/beginner-tutorial.rst:54-69]()

## Key API Functions

The Catalyst API provides several key functions for building trading algorithms:

- **`symbol(asset_name)`**: Create an asset object for a trading pair
- **`order(asset, amount)`**: Place an order for a specific amount of an asset
- **`order_target_percent(asset, target)`**: Order to achieve a target percentage of portfolio value
- **`data.current(assets, fields)`**: Get current price/volume data for assets
- **`data.history(assets, fields, bar_count, frequency)`**: Get historical data for assets
- **`record(*args, **kwargs)`**: Record variables for later analysis

Sources: [docs/source/beginner-tutorial.rst:54-69](), [docs/source/beginner-tutorial.rst:550-655]()

This overview provides a high-level understanding of Catalyst's architecture and functionality. For more detailed information on specific components, refer to the linked wiki pages or explore the source code directly.

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/appendix.rst](docs/source/appendix.rst)
- [docs/source/bundles.rst](docs/source/bundles.rst)
- [docs/source/whatsnew/0.6.1.txt](docs/source/whatsnew/0.6.1.txt)
- [docs/source/whatsnew/0.8.4.txt](docs/source/whatsnew/0.8.4.txt)
- [docs/source/whatsnew/1.0.0.txt](docs/source/whatsnew/1.0.0.txt)
- [tests/pipeline/test_technical.py](tests/pipeline/test_technical.py)

</details>



This document provides an overview of the key features and capabilities of the Catalyst algorithmic trading platform. Catalyst is an open-source algorithmic trading platform specifically designed for cryptocurrency markets, built as an extension of the Zipline backtesting library.

## Core Capabilities

Catalyst offers a comprehensive ecosystem for developing, testing, and executing cryptocurrency trading strategies:

- **Cryptocurrency Exchange Integration**: Connect to multiple cryptocurrency exchanges for backtesting and live trading
- **Backtesting Engine**: Test strategies against historical data with realistic trading conditions
- **Live Trading**: Deploy strategies for automated trading on supported exchanges
- **Data Management**: Ingest, store, and access historical cryptocurrency market data
- **Performance Analytics**: Track and analyze strategy performance with detailed metrics

The following diagram illustrates the core capabilities of Catalyst:

```mermaid
flowchart TB
    subgraph "Catalyst Core Capabilities"
        Backtesting["Backtesting Engine"] 
        LiveTrading["Live Trading"]
        DataMgmt["Data Management"]
        ExchangeIntegration["Exchange Integration"]
        PerformanceAnalytics["Performance Analytics"]
    end
    
    Strategy["User Strategy"]
    Exchanges["Cryptocurrency Exchanges"]
    
    Strategy --> Backtesting
    Strategy --> LiveTrading
    Backtesting --> PerformanceAnalytics
    LiveTrading --> PerformanceAnalytics
    ExchangeIntegration <--> Exchanges
    LiveTrading --> ExchangeIntegration
    DataMgmt <--> Backtesting
    DataMgmt <--> LiveTrading
```

Sources: docs/source/appendix.rst, docs/source/bundles.rst

## Trading Algorithm Framework

Catalyst provides a flexible framework for implementing trading algorithms through a consistent API. The framework handles the lifecycle of strategy execution, whether in backtesting or live trading mode.

### Algorithm Lifecycle

```mermaid
sequenceDiagram
    participant User as "User Strategy"
    participant TradingAlgo as "TradingAlgorithm"
    participant Exchange as "ExchangeTradingAlgorithm"
    participant Data as "DataPortal"
    participant Orders as "Blotter"
    participant Perf as "PerformanceTracker"
    
    User->>TradingAlgo: Define initialize()
    User->>TradingAlgo: Define handle_data()
    
    TradingAlgo->>TradingAlgo: initialize(context)
    
    loop For each trading bar
        TradingAlgo->>Data: Request market data
        Data-->>TradingAlgo: Return data
        TradingAlgo->>User: Call handle_data(context, data)
        User->>TradingAlgo: Place orders
        TradingAlgo->>Orders: Execute orders
        Orders-->>TradingAlgo: Return transactions
        TradingAlgo->>Perf: Update performance
    end
    
    TradingAlgo->>User: Return performance results
```

Sources: docs/source/whatsnew/1.0.0.txt:10-35

### Key API Functions

Catalyst provides a consistent API for algorithm development:

| Category | Functions | Description |
|----------|-----------|-------------|
| Order Management | `order()`, `order_value()`, `order_percent()`, `order_target()` | Place orders with different specifications |
| Data Access | `data.current()`, `data.history()`, `data.can_trade()` | Access current and historical market data |
| Asset Selection | `symbol()`, `symbols()`, `sid()` | Reference trading pairs and assets |
| Scheduling | `schedule_function()`, `date_rules`, `time_rules` | Schedule function execution at specific times |
| Performance Tracking | `record()` | Record custom metrics for analysis |

Sources: docs/source/appendix.rst:11-167

## Exchange Integration

Catalyst integrates with cryptocurrency exchanges through the CCXT library, providing a unified interface for accessing market data and executing trades across multiple exchanges.

```mermaid
flowchart TB
    subgraph "Exchange Integration"
        CCXT["CCXT Adapter"]
        Blotter["ExchangeBlotter"]
        DataPortal["DataPortalExchange"]
    end
    
    subgraph "Exchanges"
        Exchange1["Exchange 1"]
        Exchange2["Exchange 2"]
        Exchange3["Exchange 3"]
    end
    
    Strategy["TradingAlgorithm"]
    
    Strategy --> Blotter
    Strategy --> DataPortal
    Blotter --> CCXT
    DataPortal --> CCXT
    CCXT <--> Exchange1
    CCXT <--> Exchange2
    CCXT <--> Exchange3
```

Key exchange capabilities include:
- Market data access (OHLCV data)
- Order placement and management
- Account balance and position tracking
- Support for multiple cryptocurrency pairs

Sources: docs/source/appendix.rst:67-71, docs/source/appendix.rst:40-70

## Data Management

Catalyst provides a robust system for managing market data, essential for both backtesting and live trading.

### Data Bundles

Data bundles allow for preloading and storing historical market data for efficient backtesting:

```mermaid
flowchart LR
    subgraph "Data Bundle Ingestion"
        Ingest["catalyst ingest-exchange"]
        ExchangeBundle["Exchange Bundle"]
    end
    
    subgraph "Data Storage"
        BcolzData["Bcolz Storage"]
        SQLite["SQLite Adjustments"]
    end
    
    subgraph "Data Access"
        DataPortal["DataPortal"]
    end
    
    Ingest --> ExchangeBundle
    ExchangeBundle --> BcolzData
    ExchangeBundle --> SQLite
    DataPortal --> BcolzData
    DataPortal --> SQLite
    
    Algorithm["Trading Algorithm"] --> DataPortal
```

The data bundle system enables:
- Historical data ingestion from exchanges
- Efficient storage in optimized formats (Bcolz for price data, SQLite for adjustments)
- Consistent data access interface through the DataPortal

Sources: docs/source/bundles.rst:1-50, docs/source/whatsnew/1.0.0.txt:60-95

### Data Access API

The DataPortal provides a unified interface for accessing data:

| Method | Description |
|--------|-------------|
| `data.current()` | Access current market data (price, volume, etc.) |
| `data.history()` | Access historical market data over a specified window |
| `data.can_trade()` | Check if an asset can be traded at the current time |
| `data.is_stale()` | Check if market data for an asset is stale |

Sources: docs/source/whatsnew/1.0.0.txt:36-42

## Technical Analysis Capabilities

Catalyst includes a comprehensive set of technical indicators and factors for strategy development.

### Built-in Technical Indicators

Catalyst provides numerous technical indicators ready for use in trading strategies:

| Category | Indicators |
|----------|------------|
| Moving Averages | SimpleMovingAverage, ExponentialWeightedMovingAverage, LinearWeightedMovingAverage |
| Volatility | BollingerBands, TrueRange, AnnualizedVolatility |
| Momentum | RSI, MACD, RateOfChangePercentage, FastStochasticOscillator |
| Chart Patterns | IchimokuKinkoHyo, Aroon |

Sources: tests/pipeline/test_technical.py:10-22, tests/pipeline/test_technical.py:119-584

### Example: Technical Indicator Implementation

Technical indicators in Catalyst are implemented as Factors that can be incorporated into trading strategies:

```mermaid
flowchart TB
    subgraph "Factor System"
        Factor["Factor Base Class"]
        CustomFactor["Custom Factor"]
        TechnicalIndicators["Technical Indicators"]
    end
    
    subgraph "Examples"
        SMA["SimpleMovingAverage"]
        MACD["MovingAverageConvergenceDivergenceSignal"]
        RSI["RSI"]
        BB["BollingerBands"]
    end
    
    Factor --> CustomFactor
    CustomFactor --> TechnicalIndicators
    TechnicalIndicators --> SMA
    TechnicalIndicators --> MACD
    TechnicalIndicators --> RSI
    TechnicalIndicators --> BB
```

Sources: tests/pipeline/test_technical.py:29-116, docs/source/whatsnew/0.8.4.txt:62-67

## Order Management

Catalyst provides a flexible system for order management with different order types and execution styles.

### Order Functions

| Function | Description |
|----------|-------------|
| `order(asset, amount)` | Order a specific amount of an asset |
| `order_value(asset, value)` | Order an amount based on a specified value |
| `order_percent(asset, percent)` | Order a percentage of current portfolio value |
| `order_target(asset, target_amount)` | Order to achieve a target position amount |
| `order_target_value(asset, target_value)` | Order to achieve a target position value |
| `order_target_percent(asset, target_percent)` | Order to achieve a target percentage of portfolio |

Sources: docs/source/appendix.rst:40-68

### Order Execution and Simulation

```mermaid
flowchart TD
    subgraph "Order Execution"
        Order["Order Creation"]
        Blotter["Blotter"]
        SlippageModel["Slippage Model"]
        CommissionModel["Commission Model"]
    end
    
    subgraph "Exchange Integration"
        CCXT["CCXT Adapter"]
        Exchange["Cryptocurrency Exchange"]
    end
    
    Algorithm["Trading Algorithm"] --> Order
    Order --> Blotter
    Blotter --> SlippageModel
    Blotter --> CommissionModel
    
    Blotter --> CCXT
    CCXT <--> Exchange
```

Order execution features include:
- Realistic trade simulation with slippage and commission models
- Support for limit orders and market orders
- Order cancellation policies
- Integration with cryptocurrency exchanges for live trading

Sources: docs/source/appendix.rst:123-150

## Performance Analytics

Catalyst provides comprehensive performance analytics to evaluate trading strategies.

### Performance Metrics

Key performance metrics tracked include:
- Returns (daily, cumulative)
- Risk-adjusted returns (Sharpe ratio, Sortino ratio)
- Volatility
- Drawdowns
- Alpha and Beta
- Position and portfolio value

Sources: docs/source/whatsnew/0.6.1.txt:195-257

## User Interfaces

Catalyst can be accessed through multiple interfaces:

```mermaid
flowchart LR
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        PythonAPI["Python API"]
        Jupyter["Jupyter Notebooks"]
    end
    
    subgraph "Core Components"
        TradingAlgorithm["TradingAlgorithm"]
        DataBundle["Data Bundle"]
    end
    
    CLI --> TradingAlgorithm
    CLI --> DataBundle
    PythonAPI --> TradingAlgorithm
    PythonAPI --> DataBundle
    Jupyter --> TradingAlgorithm
    Jupyter --> DataBundle
```

### Command Line Interface

The CLI provides commands for data management and algorithm execution:
- `catalyst run`: Run a trading algorithm
- `catalyst ingest-exchange`: Ingest data from exchanges
- `catalyst bundles`: List available data bundles
- `catalyst clean`: Manage data bundle storage

### Python API

The Python API allows for programmatic usage of Catalyst:
- `run_algorithm()`: Execute a trading algorithm
- Data bundle management functions
- Algorithm definition functions

### Jupyter Integration

Catalyst provides integration with Jupyter notebooks for interactive strategy development and analysis.

Sources: docs/source/whatsnew/1.0.0.txt:50-59

## Integration with Zipline

Catalyst is built as an extension of the Zipline backtesting library, with specific adaptations for cryptocurrency trading:

| Zipline Component | Catalyst Extension |
|-------------------|-------------------|
| TradingAlgorithm | ExchangeTradingAlgorithm |
| DataPortal | DataPortalExchange |
| Blotter | ExchangeBlotter |
| Asset | TradingPair |
| AssetFinder | ExchangeAssetFinder |

The extensions enable Catalyst to work with cryptocurrency exchanges while maintaining compatibility with the core Zipline architecture.

Sources: docs/source/whatsnew/0.8.4.txt:104-109

## Summary

Catalyst provides a comprehensive platform for developing, testing, and deploying cryptocurrency trading strategies. Its key strengths include:

1. Integration with multiple cryptocurrency exchanges
2. Robust backtesting engine with realistic simulations
3. Extensive technical analysis capabilities
4. Flexible data management system
5. Detailed performance analytics
6. Multiple user interfaces

For information about installation and setup, see [Installation and Setup](#1.2).

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [appveyor.yml](appveyor.yml)
- [catalyst/assets/_assets.pyx](catalyst/assets/_assets.pyx)
- [catalyst/finance/performance/period.py](catalyst/finance/performance/period.py)
- [catalyst/finance/performance/position.py](catalyst/finance/performance/position.py)
- [catalyst/support/buy_and_sell_test.py](catalyst/support/buy_and_sell_test.py)
- [ci/appveyor/install.ps1](ci/appveyor/install.ps1)
- [ci/appveyor/run_with_env.cmd](ci/appveyor/run_with_env.cmd)
- [ci/appveyor/vcvars64.bat](ci/appveyor/vcvars64.bat)
- [ci/make_conda_packages.py](ci/make_conda_packages.py)
- [conda/zipline/meta.yaml](conda/zipline/meta.yaml)
- [etc/python2.7-environment.yml](etc/python2.7-environment.yml)
- [etc/python3.6-environment-windows.yml](etc/python3.6-environment-windows.yml)
- [etc/python3.6-environment.yml](etc/python3.6-environment.yml)
- [etc/requirements.txt](etc/requirements.txt)
- [etc/requirements_dev.txt](etc/requirements_dev.txt)
- [setup.py](setup.py)

</details>



This page provides a comprehensive guide for installing Catalyst and setting up your environment for algorithmic cryptocurrency trading. Catalyst is a cryptocurrency-focused extension of the Zipline backtesting library, allowing for both backtesting and live trading across multiple exchanges.

## System Requirements

Before installing Catalyst, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Python    | 2.7, 3.4, 3.5, or 3.6 (recommended) |
| Operating System | Linux, macOS, or Windows |
| Memory    | 4GB minimum, 8GB+ recommended |
| Storage   | 1GB minimum for codebase and dependencies |
|           | Additional space for market data (varies based on assets and timeframe) |

Sources: [setup.py:310-313](), [.travis.yml:7-10](), [appveyor.yml:22-38]()

## Installation Process Overview

```mermaid
flowchart TD
    subgraph "Pre-Installation"
        A["Install Python & Dependencies"]
        B["Install TA-Lib"]
    end
    
    subgraph "Installation Methods"
        C["pip install"]
        D["conda install"]
        E["Install from Source"]
    end
    
    subgraph "Post-Installation"
        F["Configure API Keys"]
        G["Ingest Market Data"]
        H["Verify Installation"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    C --> F
    D --> F
    E --> F
    F --> G
    G --> H
```

Sources: [.travis.yml:20-33](), [appveyor.yml:55-101](), [setup.py:284-323]()

## Installing Dependencies

### TA-Lib Installation

TA-Lib (Technical Analysis Library) is a prerequisite for Catalyst and requires special installation steps.

#### Linux
```bash
# Download and install TA-Lib
wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz
tar -xzf ta-lib-0.4.0-src.tar.gz
cd ta-lib/
./configure --prefix=/usr
make
sudo make install
```

#### macOS
```bash
# Install using Homebrew
brew install ta-lib
```

#### Windows
Download the pre-built binary from the TA-Lib website and follow the installation instructions.

Sources: [.travis.yml:20-23]()

## Installation Methods

### Method 1: Using pip

The simplest way to install Catalyst is using pip:

```bash
pip install enigma-catalyst
```

For developers or users who need optional dependencies:

```bash
pip install enigma-catalyst[all]
```

Sources: [setup.py:284-323]()

### Method 2: Using Conda

Catalyst can be installed using Conda with the provided environment files:

#### For Python 3.6 (Recommended)
```bash
# Create conda environment from the provided file
conda env create -f etc/python3.6-environment.yml
# Activate the environment
conda activate catalyst
```

#### For Python 2.7
```bash
conda env create -f etc/python2.7-environment.yml
conda activate catalyst
```

#### For Windows with Python 3.6
```bash
conda env create -f etc/python3.6-environment-windows.yml
conda activate catalyst
```

Sources: [etc/python3.6-environment.yml:1-93](), [etc/python2.7-environment.yml:1-65](), [etc/python3.6-environment-windows.yml:1-90]()

### Method 3: Installing from Source

For the latest development version or custom modifications:

```bash
git clone https://github.com/scrtlabs/catalyst.git
cd catalyst
pip install -e .
```

To install additional development dependencies:

```bash
pip install -r etc/requirements_dev.txt
```

Sources: [setup.py:284-323](), [etc/requirements_dev.txt:1-63]()

## Package Dependency Structure

```mermaid
graph TD
    subgraph "Core Dependencies"
        numpy["numpy 1.14.0"]
        pandas["pandas 0.19.2"]
        scipy["scipy 1.0.0"]
        logbook["Logbook 0.12.5"]
    end
    
    subgraph "Financial Libraries"
        empyrical["empyrical 0.2.1"]
        talib["TA-Lib"]
    end
    
    subgraph "Storage & Data Processing"
        bcolz["bcolz 1.2.1"]
        sqlalchemy["SQLAlchemy 1.2.2"]
        tables["tables 3.4.2"]
    end
    
    subgraph "Exchange Integration"
        ccxt["ccxt 1.17.94"]
        requests["requests 2.20.1"]
        websockets["websockets"]
    end

    subgraph "Catalyst"
        catalyst["enigma-catalyst"]
    end
    
    numpy --> catalyst
    pandas --> catalyst
    scipy --> catalyst
    logbook --> catalyst
    
    empyrical --> catalyst
    talib --> catalyst
    
    bcolz --> catalyst
    sqlalchemy --> catalyst
    tables --> catalyst
    
    ccxt --> catalyst
    requests --> catalyst
    websockets --> catalyst
```

Sources: [etc/requirements.txt:1-91](), [etc/python3.6-environment.yml:5-92]()

## Post-Installation Setup

### Exchange API Configuration

Catalyst requires API keys to connect to cryptocurrency exchanges for live trading. Create a configuration file at `~/.catalyst/catalyst_config.yml` with the following structure:

```yaml
exchanges:
  bitfinex:
    api_key: YOUR_API_KEY
    secret: YOUR_SECRET_KEY
  binance:
    api_key: YOUR_API_KEY
    secret: YOUR_SECRET_KEY
```

### Data Ingestion

Before running backtests, you need to ingest historical market data:

```bash
# Format: catalyst ingest-exchange -x EXCHANGE_NAME -f FREQUENCY -i ASSET_IDENTIFIER
# Example: Ingest daily BTC/USDT data from Bitfinex
catalyst ingest-exchange -x bitfinex -f daily -i btc_usdt
```

Available frequencies: `daily`, `minute`

Sources: [catalyst/support/buy_and_sell_test.py:6-8]()

## System Architecture After Installation

```mermaid
graph TD
    subgraph "User Interface"
        cli["CLI Tool (catalyst command)"]
        py_api["Python API"]
    end
    
    subgraph "Core System"
        algo["TradingAlgorithm"]
        exchange_algo["ExchangeTradingAlgorithm"]
        data_portal["DataPortal"]
        blotter["Blotter"]
    end
    
    subgraph "Data Management"
        bcolz_reader["BcolzExchangeBarReader"]
        sqlite["SQLite Databases"]
    end
    
    subgraph "Exchange Integration"
        ccxt_adapter["CCXT Adapter"]
        exchanges["Cryptocurrency Exchanges"]
    end
    
    cli --> algo
    py_api --> algo
    algo --> exchange_algo
    exchange_algo --> data_portal
    exchange_algo --> blotter
    data_portal --> bcolz_reader
    data_portal --> sqlite
    data_portal --> ccxt_adapter
    blotter --> ccxt_adapter
    ccxt_adapter --> exchanges
```

Sources: [catalyst/assets/_assets.pyx:30-650]()

## Verifying Your Installation

Run a simple test algorithm to verify your installation:

```python
from catalyst import run_algorithm
from catalyst.api import order, record, symbol
import pandas as pd

def initialize(context):
    context.asset = symbol('btc_usdt')

def handle_data(context, data):
    record(price=data.current(context.asset, 'price'))

if __name__ == '__main__':
    run_algorithm(
        capital_base=1000,
        data_frequency='daily',
        initialize=initialize,
        handle_data=handle_data,
        exchange_name='bitfinex',
        start=pd.to_datetime('2018-01-01', utc=True),
        end=pd.to_datetime('2018-01-05', utc=True),
    )
```

Save this as `test_algo.py` and run:

```bash
python test_algo.py
```

If the script runs without errors and displays performance metrics, your installation is working correctly.

Sources: [catalyst/support/buy_and_sell_test.py:1-96]()

## Troubleshooting Common Issues

### Missing TA-Lib

**Issue**: `ImportError: No module named talib`  
**Solution**: Ensure TA-Lib is properly installed as per the instructions above.

### Compilation Errors on Windows

**Issue**: Errors when installing packages with C extensions  
**Solution**: Install Visual C++ Build Tools and follow Windows-specific setup instructions.

Sources: [appveyor.yml:82-84](), [ci/appveyor/vcvars64.bat:1-2]()

### Exchange Connection Issues

**Issue**: `ConnectionError` when accessing exchanges  
**Solution**: Verify your internet connection and API keys. Some exchanges require IP whitelisting.

## Next Steps

After successful installation and setup, refer to these pages for further guidance:

- For understanding the core architecture, see [Core Architecture](#2)
- For trading algorithm development, see [Trading Algorithm Framework](#2.1)
- For exchange connectivity details, see [Exchange Integration](#2.2)

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [catalyst/_protocol.pyx](catalyst/_protocol.pyx)
- [catalyst/algorithm.py](catalyst/algorithm.py)
- [catalyst/api.pyi](catalyst/api.pyi)
- [catalyst/examples/mean_reversion_simple.py](catalyst/examples/mean_reversion_simple.py)
- [catalyst/exchange/exchange_algorithm.py](catalyst/exchange/exchange_algorithm.py)
- [catalyst/exchange/exchange_blotter.py](catalyst/exchange/exchange_blotter.py)
- [tests/test_algorithm.py](tests/test_algorithm.py)
- [tests/test_finance.py](tests/test_finance.py)
- [tests/test_perf_tracking.py](tests/test_perf_tracking.py)

</details>



This document provides an overview of the core architecture of Catalyst, a cryptocurrency algorithmic trading platform built on top of the Zipline backtesting library. It explains the fundamental components of the system, how they interact, and the execution flow of trading algorithms in both backtesting and live trading modes.

For information about specific trading components like order management, see [Trading Components](#3). For details on the Pipeline API for factor-based investing, see [Pipeline API](#4).

## System Overview

Catalyst extends the Zipline backtesting engine to support cryptocurrency trading across multiple exchanges. It provides a unified API for writing algorithms that can run in both backtesting and live trading environments. The architecture is designed to separate concerns between algorithm logic, data access, order management, and performance tracking.

```mermaid
graph TD
    subgraph "User Interface"
        UI1["Command Line Interface"]
        UI2["Python API"]
    end
    
    subgraph "Core Components"
        TradingAlgo["TradingAlgorithm"]
        ExchangeAlgo["ExchangeTradingAlgorithm"]
        DataPortal["DataPortal"]
        Blotter["Blotter/ExchangeBlotter"]
        PerfTracker["PerformanceTracker"]
    end
    
    subgraph "Exchange Integration"
        CCXT["CCXT Library"]
        Exchanges["Cryptocurrency Exchanges"]
    end
    
    subgraph "Data Management"
        DataStorage["Data Storage"]
        AssetFinder["AssetFinder"]
    end
    
    UI1 --> TradingAlgo
    UI2 --> TradingAlgo
    TradingAlgo <|-- ExchangeAlgo
    ExchangeAlgo --> DataPortal
    ExchangeAlgo --> Blotter
    ExchangeAlgo --> PerfTracker
    Blotter --> CCXT
    DataPortal --> DataStorage
    DataPortal --> AssetFinder
    CCXT --> Exchanges
```

Sources: [catalyst/algorithm.py:146-596](), [catalyst/exchange/exchange_algorithm.py:64-362]()

## Key Components and Their Relationships

### TradingAlgorithm

The `TradingAlgorithm` class is the foundation of the system, responsible for executing trading strategies. It manages the lifecycle of a trading algorithm, including initialization, processing market data, executing trades, and tracking performance.

Key responsibilities:
- Loading and executing user-defined algorithm code
- Managing the algorithm lifecycle (initialize, before_trading_start, handle_data, analyze)
- Creating data pipelines
- Processing orders via the blotter

### ExchangeTradingAlgorithm

`ExchangeTradingAlgorithm` extends the base `TradingAlgorithm` with cryptocurrency exchange-specific functionality. It comes in two variants:
- `ExchangeTradingAlgorithmBacktest`: For running simulations with historical data
- `ExchangeTradingAlgorithmLive`: For executing strategies in real-time against live exchanges

Key additions:
- Integration with cryptocurrency exchanges via CCXT
- Support for both simulated and real order execution
- Cryptocurrency-specific data handling
- Live trading state management

### DataPortal

The `DataPortal` provides a unified interface for accessing market data, whether historical or real-time. It abstracts away the details of data retrieval from different sources.

Key responsibilities:
- Providing price and volume data for assets
- Retrieving historical data windows
- Managing adjustments for splits, dividends, etc.

### Blotter and ExchangeBlotter

The `Blotter` manages the lifecycle of orders. The `ExchangeBlotter` extends this functionality for cryptocurrency exchanges.

Key responsibilities:
- Creating and tracking orders
- Simulating order execution in backtest mode
- Executing orders on exchanges in live mode
- Applying slippage and commission models

### PerformanceTracker

The `PerformanceTracker` calculates and records metrics about the algorithm's performance.

Key responsibilities:
- Tracking portfolio value and cash balances
- Calculating returns and other performance metrics
- Recording positions, transactions, and orders

Sources: [catalyst/algorithm.py:146-596](), [catalyst/exchange/exchange_algorithm.py:64-362](), [catalyst/finance/blotter.py](), [tests/test_perf_tracking.py:179-209]()

## Execution Flow

The execution flow differs between backtesting and live trading modes, but follows the same general pattern.

```mermaid
sequenceDiagram
    participant User
    participant Algo as TradingAlgorithm
    participant Data as DataPortal
    participant Blotter
    participant Perf as PerformanceTracker
    
    User->>Algo: run(data)
    Algo->>Algo: initialize(context)
    
    alt Backtest Mode
        loop For each time step
            Algo->>Data: Get market data
            Data-->>Algo: Return data
            opt Start of day
                Algo->>Algo: before_trading_start(context, data)
            end
            Algo->>Algo: handle_data(context, data)
            Algo->>Blotter: Place orders
            Blotter->>Blotter: Simulate orders
            Blotter-->>Algo: Return transactions
            Algo->>Perf: Process transactions
            Perf->>Perf: Update performance metrics
        end
    else Live Trading Mode
        loop Continuously
            Algo->>Data: Get market data
            Data-->>Algo: Return data
            opt Start of day
                Algo->>Algo: before_trading_start(context, data)
            end
            Algo->>Algo: handle_data(context, data)
            Algo->>Blotter: Place orders
            Blotter->>Exchange: Execute or simulate orders
            Exchange-->>Blotter: Order status
            Blotter-->>Algo: Return transactions
            Algo->>Perf: Process transactions
            Perf->>Perf: Update performance metrics
        end
    end
    
    Algo->>Algo: analyze(context, performance)
    Algo-->>User: Return results
```

### Algorithm Lifecycle Functions

1. **initialize(context)**: Called once at the start of the algorithm. Sets up initial state, parameters, and schedules.

2. **before_trading_start(context, data)**: Called at the beginning of each trading day. Often used for pipeline computations or daily data updates.

3. **handle_data(context, data)**: Called for each time step (minute in live trading, configurable in backtesting). This is where most trading logic resides.

4. **analyze(context, perf)**: Called at the end of the algorithm with the full performance results.

Sources: [catalyst/algorithm.py:452-486](), [catalyst/exchange/exchange_algorithm.py:380-399](), [catalyst/examples/mean_reversion_simple.py:29-155]()

## Data Access and Management

Catalyst provides several ways to access market data:

### Data Access Interface

The `data` object passed to `handle_data` and other functions provides methods to access current and historical price data:

- `data.current(assets, fields)`: Gets the current value of specified fields for given assets
- `data.history(assets, fields, bar_count, frequency)`: Gets historical data windows
- `data.can_trade(assets)`: Checks if assets can be traded at the current time

### Data Storage and Retrieval

```mermaid
graph TD
    subgraph "Data Ingestion"
        Ingest["catalyst ingest-exchange"]
        Download["Download Historical Data"]
    end

    subgraph "Data Storage"
        BcolzMinute["Minute Data (Bcolz)"]
        BcolzDaily["Daily Data (Bcolz)"]
        Adjustments["Adjustments (SQLite)"]
    end

    subgraph "Data Access"
        DP["DataPortal"]
        BD["BarData"]
        Hist["data.history()"]
        Curr["data.current()"]
    end

    subgraph "Exchange Integration"
        CCXT["CCXT Library"]
        Live["Real-time Data"]
    end

    Ingest --> Download
    Download --> BcolzMinute
    Download --> BcolzDaily
    Download --> Adjustments
    
    BcolzMinute --> DP
    BcolzDaily --> DP
    Adjustments --> DP
    CCXT --> DP
    
    DP --> BD
    BD --> Hist
    BD --> Curr
    
    CCXT --> Live
    Live --> DP
```

Sources: [catalyst/_protocol.pyx:134-805](), [tests/test_finance.py:169-358]()

## Order Management

Catalyst provides several methods for placing orders:

- `order(asset, amount)`: Orders a specific number of shares/units
- `order_value(asset, value)`: Orders a specific value in quote currency
- `order_percent(asset, percent)`: Orders a percentage of portfolio value
- `order_target(asset, target)`: Orders to reach a target number of shares/units
- `order_target_value(asset, target)`: Orders to reach a target position value
- `order_target_percent(asset, target)`: Orders to reach a target percentage of portfolio

Orders are processed by the `Blotter`/`ExchangeBlotter`, which handles:
- Order creation and tracking
- Simulation of orders in backtest mode
- Execution of orders on exchanges in live mode
- Application of slippage and commission models

Sources: [catalyst/exchange/exchange_blotter.py:138-278](), [catalyst/api.pyi:277-313]()

## Algorithm Context and State Management

Trading algorithms in Catalyst maintain state through a `context` object passed to lifecycle functions. This object allows algorithms to:

- Store and retrieve persistent variables across time steps
- Access portfolio information (positions, cash, etc.)
- Track algorithm metrics and parameters

Example context usage:
```python
def initialize(context):
    context.asset = symbol('btc_usd')
    context.is_bought = False

def handle_data(context, data):
    if not context.is_bought and some_condition:
        order(context.asset, 1)
        context.is_bought = True
```

Sources: [catalyst/examples/mean_reversion_simple.py:29-155]()

## Exchange Integration

Catalyst integrates with cryptocurrency exchanges through the CCXT library, which provides a unified API for accessing multiple exchanges.

Key aspects of exchange integration:
- Exchange-specific configuration and authentication
- Order execution and management
- Real-time market data retrieval
- Position and balance synchronization
- Trading fee models

In backtesting mode, exchange interactions are simulated, while in live mode, they are executed against real exchanges.

Sources: [catalyst/exchange/exchange_algorithm.py:662-749]()

## Differences Between Backtest and Live Trading Modes

| Feature | Backtest Mode | Live Trading Mode |
|---------|--------------|------------------|
| Data Source | Historical data files | Live exchange feeds |
| Order Execution | Simulated | Real or simulated (paper trading) |
| Time Control | Iterates through historical data | Runs in real-time |
| Performance | Calculated at each step | Calculated continuously |
| State Management | In-memory | Persisted to disk |

Sources: [catalyst/exchange/exchange_algorithm.py:364-409](), [catalyst/exchange/exchange_algorithm.py:411-660]()

## Conclusion

The Catalyst core architecture provides a flexible and powerful framework for developing, testing, and deploying cryptocurrency trading algorithms. By extending the Zipline engine with exchange-specific functionality, it enables a smooth transition from backtesting to live trading, using the same algorithm code.

The system's modular design separates concerns between algorithm logic, data access, order management, and performance tracking, making it easier to understand, extend, and maintain.

---

# Page: Trading Algorithm Framework

# Trading Algorithm Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [catalyst/_protocol.pyx](catalyst/_protocol.pyx)
- [catalyst/algorithm.py](catalyst/algorithm.py)
- [catalyst/api.pyi](catalyst/api.pyi)
- [catalyst/examples/mean_reversion_simple.py](catalyst/examples/mean_reversion_simple.py)
- [catalyst/exchange/exchange_algorithm.py](catalyst/exchange/exchange_algorithm.py)
- [catalyst/exchange/exchange_blotter.py](catalyst/exchange/exchange_blotter.py)
- [tests/test_algorithm.py](tests/test_algorithm.py)
- [tests/test_exception_handling.py](tests/test_exception_handling.py)
- [tests/test_finance.py](tests/test_finance.py)
- [tests/test_perf_tracking.py](tests/test_perf_tracking.py)

</details>



The Trading Algorithm Framework is the core component of Catalyst that allows users to define and execute trading strategies. It provides the structure for writing algorithms that can be backtested against historical data or run in live trading mode. This page documents the architecture of the framework, its lifecycle, and how to interact with its main components.

For information about exchange integration, see [Exchange Integration](#2.2). For the data access layer, see [Data Access Layer](#2.4).

## Overview

The Trading Algorithm Framework is built around the `TradingAlgorithm` class, which serves as the base for both standard equity trading algorithms and cryptocurrency exchange trading algorithms. The framework handles the mechanics of algorithm execution, market data access, order management, and performance tracking, allowing users to focus on their trading logic.

```mermaid
graph TD
    subgraph "Algorithm Definition"
        Init["initialize()"] --> HD["handle_data()"]
        Init --> BTS["before_trading_start()"]
        HD --> A["analyze()"]
    end

    subgraph "Framework Execution"
        Run["algorithm.run()"] --> Init
        Run --> Sim["AlgorithmSimulator"]
        Sim --> Clock["Clock"]
        Sim --> BTS
        Sim --> HD
        Sim --> A
    end

    subgraph "Data and Trading"
        HD --> Data["BarData/DataPortal"]
        HD --> Orders["order()/order_value()"]
        Orders --> Blotter["Blotter"]
        Blotter --> Txns["Transactions"]
    end

    subgraph "Performance"
        Txns --> Perf["PerformanceTracker"]
        Perf --> Results["Performance Results"]
        Results --> A
    end
```

Sources: [catalyst/algorithm.py:146-624](), [catalyst/exchange/exchange_algorithm.py:64-362]()

## Algorithm Lifecycle

The lifecycle of a trading algorithm consists of the following phases:

1. **Initialization** - The `initialize` function is called once at the start of the algorithm
2. **Before Trading Start** - Optional `before_trading_start` function runs before each trading day
3. **Handle Data** - The `handle_data` function is called for each time step (minute or day)
4. **Event Processing** - Any scheduled events are processed at their designated times
5. **Analysis** - The `analyze` function is called at the end with performance results

```mermaid
sequenceDiagram
    participant User as "User Algorithm"
    participant TA as "TradingAlgorithm"
    participant Sim as "AlgorithmSimulator"
    participant Data as "DataPortal"
    participant Blotter as "Blotter"
    participant Perf as "PerformanceTracker"
    
    User->>TA: Define algorithm
    TA->>TA: run()
    TA->>Sim: create_generator()
    
    Note over TA: Initialization Phase
    Sim->>TA: initialize()
    TA->>User: initialize(context)
    
    loop For each time step
        Note over TA: Trading Day Start
        alt If start of trading day
            Sim->>TA: before_trading_start()
            TA->>User: before_trading_start(context, data)
        end
        
        Note over TA: Main Trading Loop
        Sim->>Data: Get market data
        Data-->>Sim: Return data
        Sim->>TA: handle_data()
        TA->>User: handle_data(context, data)
        
        alt If order placed
            User->>TA: order()
            TA->>Blotter: Execute order
            Blotter-->>TA: Order status
        end
        
        Sim->>Perf: Update performance
    end
    
    Note over TA: Finalization
    Sim->>TA: analyze()
    TA->>User: analyze(context, performance)
```

Sources: [catalyst/algorithm.py:452-486](), [tests/test_algorithm.py:214-624]()

## Core Components

### TradingAlgorithm Class

The `TradingAlgorithm` class is the core of the framework, providing the infrastructure for algorithm execution and API methods. It has the following key responsibilities:

1. Managing the algorithm lifecycle
2. Providing API methods for trading operations
3. Connecting to data sources and exchanges
4. Tracking algorithm performance

#### Key Methods

- `initialize(*args, **kwargs)`: Sets up initial algorithm state
- `handle_data(data)`: Processes market data at each time step
- `before_trading_start(data)`: Runs before market open
- `analyze(perf)`: Analyzes performance after execution
- `run(data=None, overwrite_sim_params=True)`: Executes the algorithm

Sources: [catalyst/algorithm.py:146-624](), [catalyst/exchange/exchange_algorithm.py:64-362]()

### Exchange Trading Extensions

For cryptocurrency trading, Catalyst provides specialized extensions:

- `ExchangeTradingAlgorithmBase`: Base class for exchange algorithms
- `ExchangeTradingAlgorithmBacktest`: For backtesting with exchange data
- `ExchangeTradingAlgorithmLive`: For live trading on cryptocurrency exchanges

These classes add exchange-specific functionality like order simulation, exchange connection management, and handling of cryptocurrency-specific data.

```mermaid
classDiagram
    class TradingAlgorithm {
        +initialize()
        +handle_data(data)
        +before_trading_start(data)
        +analyze(perf)
        +run(data)
        +order(asset, amount)
        +order_value(asset, value)
        +order_percent(asset, percent)
    }
    
    class ExchangeTradingAlgorithmBase {
        +exchanges
        +simulate_orders
        +synchronize_portfolio()
        +set_commission(maker, taker)
        +set_slippage(slippage)
    }
    
    class ExchangeTradingAlgorithmBacktest {
        +frame_stats
        +is_last_frame_of_day(data)
    }
    
    class ExchangeTradingAlgorithmLive {
        +live_graph
        +stats_output
        +mode_name
        +interrupt_algorithm()
        +signal_handler()
    }
    
    TradingAlgorithm <|-- ExchangeTradingAlgorithmBase
    ExchangeTradingAlgorithmBase <|-- ExchangeTradingAlgorithmBacktest
    ExchangeTradingAlgorithmBase <|-- ExchangeTradingAlgorithmLive
```

Sources: [catalyst/exchange/exchange_algorithm.py:64-362](), [catalyst/exchange/exchange_algorithm.py:364-409](), [catalyst/exchange/exchange_algorithm.py:411-662]()

## Order Management

The framework provides several methods for placing orders, managed by the `Blotter` class:

- `order(asset, amount)`: Place a direct order for a specific amount
- `order_value(asset, value)`: Order an amount based on value
- `order_percent(asset, percent)`: Order based on portfolio percentage
- `order_target(asset, target)`: Order to reach a target position size
- `order_target_value(asset, target)`: Order to reach a target position value
- `order_target_percent(asset, target)`: Order to reach a target portfolio percentage

For exchange trading, orders can be simulated or executed live through the exchange APIs.

```mermaid
graph TD
    subgraph "Order Methods"
        OM1["order()"]
        OM2["order_value()"]
        OM3["order_percent()"]
        OM4["order_target()"]
        OM5["order_target_value()"]
        OM6["order_target_percent()"]
    end
    
    subgraph "Order Processing"
        OM1 --> Cal["_calculate_order()"]
        OM2 --> Cal
        OM3 --> Cal
        OM4 --> TC["_calculate_order_target_amount()"]
        OM5 --> TC
        OM6 --> TC
        TC --> Cal
    end
    
    subgraph "Order Execution"
        Cal --> Blot["Blotter.order()"]
        
        Blot --> OS["Simulation Mode"]
        Blot --> OE["Exchange Mode"]
        
        OS --> Slip["Apply Slippage"]
        OS --> Comm["Apply Commission"]
        
        OE --> Exch["Exchange API"]
        Exch --> OC["Order Confirmation"]
    end
    
    OC --> Txn["Create Transaction"]
    Slip --> Txn
    
    Txn --> Perf["Update Performance"]
```

Sources: [catalyst/algorithm.py:170-230](), [catalyst/exchange/exchange_blotter.py:138-278]()

## Data Access

The framework provides access to market data through the `BarData` class, which offers the following main methods:

- `current(assets, fields)`: Get the current values for specified assets and fields
- `history(assets, fields, bar_count, frequency)`: Get historical data for specified parameters
- `can_trade(assets)`: Check if an asset can be traded
- `is_stale(assets)`: Check if an asset's data is stale

These methods provide a unified interface for accessing both historical and live data from various sources.

```mermaid
graph TD
    subgraph "Data Access Methods"
        Current["data.current()"]
        History["data.history()"]
        CanTrade["data.can_trade()"]
        IsStale["data.is_stale()"]
    end
    
    subgraph "Data Sources"
        Current --> DP["DataPortal"]
        History --> DP
        CanTrade --> DP
        IsStale --> DP
        
        DP --> REX["Exchange Data\n(Real-time)"]
        DP --> HEX["Exchange Data\n(Historical)"]
        DP --> OD["Other Data Sources"]
    end
```

Sources: [catalyst/_protocol.pyx:134-811](), [tests/test_algorithm.py:144-180]()

## Algorithm Context and API

The framework provides a context object that serves as the state container for the algorithm. The algorithm instance itself is passed as `context` to user-defined functions, allowing algorithms to maintain state between calls.

API methods are made available through the `ZiplineAPI` context manager, which binds API methods to the current algorithm instance. Methods decorated with `@api_method` are made available to user algorithms.

```mermaid
graph LR
    subgraph "User Algorithm"
        Init["def initialize(context)"]
        HD["def handle_data(context, data)"]
        A["def analyze(context, perf)"]
    end
    
    subgraph "Algorithm Framework"
        TA["TradingAlgorithm"]
        API["ZiplineAPI"]
        
        TA --> API
        API --> Methods["API Methods\n- order()\n- symbol()\n- record()\n- etc."]
    end
    
    Init --> TA
    HD --> TA
    A --> TA
    
    TA --> Context["Algorithm Context\n(self)"]
    Context --> Portfolio["context.portfolio"]
    Context --> Account["context.account"]
    Context --> Recorded["context.recorded_vars"]
```

Sources: [catalyst/algorithm.py:452-486](), [catalyst/utils/api_support.py]()

## Performance Tracking

The framework tracks performance metrics through the `PerformanceTracker` class, which calculates returns, exposures, and other metrics. The performance data is provided to the `analyze` function at the end of algorithm execution.

Key performance metrics include:
- Portfolio value
- Returns
- Positions
- Cash balance
- Exposure
- Transactions and orders

```mermaid
graph TD
    subgraph "Performance Tracking"
        PT["PerformanceTracker"]
        PT --> CP["Cumulative Performance"]
        PT --> DP["Daily Performance"]
        PT --> PT1["Position Tracker"]
        
        CP --> Metrics1["- Portfolio Value\n- Returns\n- Exposure\n- Cash Flow"]
        DP --> Metrics2["- Daily Returns\n- Daily PnL\n- Positions\n- Transactions"]
    end
    
    subgraph "Performance Events"
        Txn["Process Transactions"] --> PT
        Order["Process Orders"] --> PT
        Close["Market Close"] --> PT
    end
    
    PT --> Results["Performance Results"]
    Results --> Analyze["analyze()"]
```

Sources: [tests/test_perf_tracking.py:179-208](), [catalyst/exchange/exchange_algorithm.py:281-355]()

## Example Algorithm Structure

This is the basic structure of a Catalyst algorithm:

```python
def initialize(context):
    # Set up algorithm parameters, assets to trade, etc.
    context.asset = symbol('btc_usd')
    context.my_parameter = 100
    
def before_trading_start(context, data):
    # Optional: Run logic before market open
    pass
    
def handle_data(context, data):
    # Main trading logic - runs on each bar
    current_price = data.current(context.asset, 'price')
    
    # Make trading decisions
    if some_condition:
        order_target_percent(context.asset, 0.5)  # Allocate 50% of portfolio
        
    # Record values for later analysis
    record(price=current_price)
    
def analyze(context, perf):
    # Analyze performance after algorithm execution
    import matplotlib.pyplot as plt
    plt.plot(perf.portfolio_value)
    plt.show()
```

Sources: [catalyst/examples/mean_reversion_simple.py:26-157]()

## Execution Modes

The Trading Algorithm Framework supports different execution modes:

1. **Backtesting Mode**: Simulates trading on historical data
2. **Paper Trading Mode**: Runs on live data but simulates orders
3. **Live Trading Mode**: Runs on live data with real order execution

Each mode uses the same API, but with different underlying implementations:

```mermaid
graph TD
    subgraph "User Algorithm"
        UserCode["User Algorithm Code"]
    end
    
    subgraph "Execution Mode"
        UserCode --> Mode{"Execution Mode"}
        
        Mode -->|"Backtest"| BT["ExchangeTradingAlgorithmBacktest"]
        Mode -->|"Paper Trading"| PT["ExchangeTradingAlgorithmLive\n(simulate_orders=True)"]
        Mode -->|"Live Trading"| LT["ExchangeTradingAlgorithmLive\n(simulate_orders=False)"]
    end
    
    subgraph "Data Sources"
        BT --> BD["Historical Data"]
        PT --> LD["Live Market Data"]
        LT --> LD
    end
    
    subgraph "Order Execution"
        BT --> SO["Simulated Orders"]
        PT --> SO
        LT --> RO["Real Orders\n(Exchange API)"]
    end
```

Sources: [catalyst/exchange/exchange_algorithm.py:357-662]()

## Integration with Other Components

The Trading Algorithm Framework integrates with several other components of the Catalyst system:

- **Data Portal**: Provides access to market data
- **Asset Finder**: Resolves asset symbols to assets
- **Blotter**: Manages orders and transactions
- **Performance Tracker**: Tracks algorithm performance
- **Pipeline API**: For factor-based investing

These components work together to provide a complete framework for developing and executing trading strategies.

```mermaid
graph TB
    subgraph "Trading Algorithm Framework"
        TA["TradingAlgorithm"]
    end
    
    subgraph "Data Access"
        TA <--> DP["DataPortal"]
        DP <--> AF["AssetFinder"]
        DP <--> DS["Data Sources"]
    end
    
    subgraph "Order Management"
        TA <--> BL["Blotter"]
        BL <--> SL["Slippage Models"]
        BL <--> CM["Commission Models"]
        BL <--> EX["Exchanges"]
    end
    
    subgraph "Analysis"
        TA <--> PT["PerformanceTracker"]
        TA <--> PL["Pipeline API"]
    end
    
    subgraph "Execution Control"
        TA <--> TC["Trading Controls"]
        TA <--> EV["Event Manager"]
        TA <--> CL["Clock"]
    end
```

Sources: [catalyst/algorithm.py:577-607](), [catalyst/exchange/exchange_algorithm.py:598-660]()

## Summary

The Trading Algorithm Framework provides a flexible and powerful foundation for developing trading strategies. By abstracting away the complexities of market data access, order management, and performance tracking, it allows developers to focus on their trading logic. The framework supports both backtesting and live trading, making it easier to transition strategies from development to production.

Understanding this framework is essential for effectively using Catalyst to develop and deploy trading strategies across both traditional and cryptocurrency markets.

---

# Page: Exchange Integration

# Exchange Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [catalyst/curate/__init__.py](catalyst/curate/__init__.py)
- [catalyst/curate/poloniex.py](catalyst/curate/poloniex.py)
- [catalyst/examples/simple_loop.py](catalyst/examples/simple_loop.py)
- [catalyst/exchange/ccxt/ccxt_exchange.py](catalyst/exchange/ccxt/ccxt_exchange.py)
- [catalyst/exchange/exchange.py](catalyst/exchange/exchange.py)
- [catalyst/exchange/exchange_bcolz.py](catalyst/exchange/exchange_bcolz.py)
- [catalyst/exchange/exchange_bundle.py](catalyst/exchange/exchange_bundle.py)
- [catalyst/exchange/exchange_data_portal.py](catalyst/exchange/exchange_data_portal.py)
- [catalyst/exchange/exchange_errors.py](catalyst/exchange/exchange_errors.py)
- [catalyst/exchange/utils/datetime_utils.py](catalyst/exchange/utils/datetime_utils.py)
- [catalyst/exchange/utils/exchange_utils.py](catalyst/exchange/utils/exchange_utils.py)
- [catalyst/support/ccxt_issue_1358.py](catalyst/support/ccxt_issue_1358.py)
- [catalyst/support/issue_227.py](catalyst/support/issue_227.py)
- [etc/requirements_blaze.txt](etc/requirements_blaze.txt)
- [tests/exchange/__init__.py](tests/exchange/__init__.py)
- [tests/exchange/base.py](tests/exchange/base.py)
- [tests/exchange/test_bcolz.py](tests/exchange/test_bcolz.py)
- [tests/exchange/test_bundle.py](tests/exchange/test_bundle.py)
- [tests/exchange/test_ccxt.py](tests/exchange/test_ccxt.py)
- [tests/exchange/test_data_portal.py](tests/exchange/test_data_portal.py)
- [tests/exchange/test_exchange_utils.py](tests/exchange/test_exchange_utils.py)
- [tests/exchange/test_suites/__init__.py](tests/exchange/test_suites/__init__.py)
- [tests/exchange/test_suites/test_suite_bundle.py](tests/exchange/test_suites/test_suite_bundle.py)
- [tests/exchange/test_suites/test_suite_exchange.py](tests/exchange/test_suites/test_suite_exchange.py)
- [tests/exchange/test_utils.py](tests/exchange/test_utils.py)

</details>



This page documents how Catalyst connects to and interacts with cryptocurrency exchanges. Exchange integration allows algorithms to retrieve market data, execute trades, and manage account information across various supported cryptocurrency exchanges. For information about asset representation, see [Asset Management System](#2.3), and for information about accessing market data, see [Data Access Layer](#2.4).

## Architecture Overview

The exchange integration in Catalyst is designed around a common interface that abstracts away exchange-specific details, while providing extension points for exchange-specific functionality.

```mermaid
classDiagram
    class Exchange {
      <<abstract>>
      +name
      +assets
      +quote_currency
      +init()
      +get_balances()
      +create_order()
      +get_open_orders()
      +get_order()
      +cancel_order()
      +get_candles()
      +process_order()
    }
    
    class CCXT {
      +api
      +markets
      +substitute_currency_code()
      +get_symbol()
      +map_frequency()
      +get_timeframe()
      +get_frequency()
    }
    
    class ExchangeBundle {
      +exchange_name
      +get_reader()
      +get_writer()
      +ingest_assets()
      +ingest_df()
      +ingest_ctable()
      +prepare_chunks()
    }
    
    Exchange <|-- CCXT
    Exchange --> ExchangeBundle
    CCXT --> ccxt.Exchange
    
    class TradingAlgorithm {
      +exchange_blotter
      +exchange
    }
    
    TradingAlgorithm --> Exchange
```

Exchange architecture shows the inheritance hierarchy and main components involved in exchange interactions.

Sources: [catalyst/exchange/exchange.py](), [catalyst/exchange/ccxt/ccxt_exchange.py](), [catalyst/exchange/exchange_bundle.py]()

The architecture follows these key principles:

1. **Abstract Interface**: The `Exchange` class defines the common interface for all exchange operations.
2. **CCXT Integration**: The `CCXT` class implements this interface using the CCXT library, which provides a standardized API for multiple exchanges.
3. **Data Management**: The `ExchangeBundle` handles storing and retrieving market data for each exchange.
4. **Algorithm Integration**: Trading algorithms interact with exchanges through this abstraction layer.

## Supported Exchanges

Catalyst supports multiple cryptocurrency exchanges through CCXT. Here's the list of explicitly supported exchanges:

```
- Binance
- Bitfinex
- Bittrex
- Poloniex
- BitMEX
- GDAX (Coinbase Pro)
- Huobi Pro
- OKEx
- HitBTC
- KuCoin
```

Other exchanges from CCXT may work but aren't officially tested or supported.

Sources: [catalyst/exchange/ccxt/ccxt_exchange.py:37-48]()

## Exchange Initialization

The exchange initialization process involves:

1. Authenticating with the exchange API
2. Loading market information
3. Building asset representations

```mermaid
sequenceDiagram
    participant User
    participant TradingAlgorithm
    participant CCXT
    participant ExchangeAPI
    
    User->>TradingAlgorithm: Create algorithm with exchange
    TradingAlgorithm->>CCXT: Initialize exchange
    CCXT->>CCXT: Get exchange auth
    CCXT->>ExchangeAPI: Create API instance
    CCXT->>ExchangeAPI: Load markets
    ExchangeAPI-->>CCXT: Return markets
    CCXT->>CCXT: load_assets()
    CCXT-->>TradingAlgorithm: Exchange ready
```

Exchange initialization flow showing how exchange connections are established.

Sources: [catalyst/exchange/ccxt/ccxt_exchange.py:51-139]()

### Authentication

Exchange authentication requires credentials that are stored in an `auth.json` file in the exchange folder. The file contains:
- API key
- API secret
- Password (if required by the exchange)

## Data Flow

Market data flows from exchanges to algorithms through several components:

```mermaid
flowchart TD
    A["Exchange APIs"] --> B["CCXT Library"]
    B --> C["CCXT Class"]
    
    C -->|"Real-time Data"| D["DataPortalExchangeLive"]
    C -->|"Historical Data"| E["ExchangeBundle"]
    E -->|"Stored Data"| F["BcolzExchangeBarReader"]
    F --> G["DataPortalExchangeBacktest"]
    
    D --> H["TradingAlgorithm"]
    G --> H
    
    H -->|"data.current()/data.history()"| I["User Algorithm"]
```

Data flow diagram showing how market data moves from exchanges to user algorithms.

Sources: [catalyst/exchange/exchange_data_portal.py](), [catalyst/exchange/exchange_bundle.py](), [catalyst/exchange/ccxt/ccxt_exchange.py]()

### Historical Data

Historical data (OHLCV candles) is retrieved from exchanges and stored in Bcolz format for efficient access during backtesting:

1. Data is ingested using `ExchangeBundle.ingest_assets()`
2. Raw data is stored using `BcolzExchangeBarWriter`
3. During backtesting, data is accessed via `BcolzExchangeBarReader` and `DataPortalExchangeBacktest`

The historical data API supports different frequencies (minute, daily) and includes methods to download and store OHLCV data.

### Real-time Data

For live trading, real-time data is fetched directly from exchanges:

1. `CCXT.get_candles()` retrieves latest OHLCV data
2. `CCXT.tickers()` gets current prices for assets
3. Data is provided to algorithms via `DataPortalExchangeLive`

## Order Flow

The order lifecycle in Catalyst involves several steps:

```mermaid
sequenceDiagram
    participant Algo as "User Algorithm"
    participant Blotter as "ExchangeBlotter"
    participant CCXTExchange as "CCXT Exchange"
    participant ExchangeAPI as "Exchange API"
    
    Algo->>Blotter: order(asset, amount, style)
    Blotter->>CCXTExchange: create_order(asset, amount, is_buy, style)
    CCXTExchange->>CCXTExchange: get_symbol(asset)
    CCXTExchange->>ExchangeAPI: create_order(symbol, type, side, amount, price)
    ExchangeAPI-->>CCXTExchange: Return order details
    CCXTExchange->>CCXTExchange: Create Order object
    CCXTExchange-->>Blotter: Return Order
    
    loop Until filled or cancelled
        Blotter->>CCXTExchange: process_order(order)
        CCXTExchange->>ExchangeAPI: fetch_order/fetch_trades
        ExchangeAPI-->>CCXTExchange: Return updated status
        CCXTExchange->>CCXTExchange: Update order status
        CCXTExchange-->>Blotter: Return transactions
    end
    
    Blotter-->>Algo: Order status updates
```

Order flow diagram showing the lifecycle of an order in Catalyst.

Sources: [catalyst/exchange/ccxt/ccxt_exchange.py:664-1079](), [catalyst/exchange/exchange.py:783-962]()

### Order Types

Catalyst supports the following order types via exchanges:

1. **Market orders**: Executed immediately at the current market price
2. **Limit orders**: Executed when the price reaches a specified level

Different exchanges may have varying support for these order types.

### Order Status Tracking

Orders are tracked through their lifecycle:

1. Initial creation returns an `Order` object with status `OPEN`
2. The `process_order()` method updates order status and generates `Transaction` objects
3. Final statuses include `FILLED` and `CANCELLED`

## Symbol Handling

One complexity in exchange integration is handling symbol differences between exchanges. Catalyst provides utilities to convert between internal and exchange-specific symbol formats:

```python
# Internal Catalyst format: 'eth_btc'
# Exchange format: 'ETH/BTC'
```

The `get_symbol()` and `substitute_currency_code()` methods handle these conversions.

Sources: [catalyst/exchange/ccxt/ccxt_exchange.py:214-298]()

## Data Frequency Mapping

Catalyst uses Pandas frequency conventions (e.g., '1T' for 1 minute, '1D' for 1 day), while exchanges often use different formats (e.g., '1m', '1d'). The `map_frequency()`, `get_timeframe()`, and `get_frequency()` methods handle these conversions.

| Catalyst Frequency | CCXT Timeframe |
|-------------------|----------------|
| '1T' or '1min'    | '1m'           |
| '5T' or '5min'    | '5m'           |
| '1H'              | '1h'           |
| '1D'              | '1d'           |
| '1W'              | '1w'           |

Sources: [catalyst/exchange/ccxt/ccxt_exchange.py:300-421]()

## Error Handling

Catalyst provides specialized error types for exchange-related issues:

| Error Type | Description |
|------------|-------------|
| `ExchangeRequestError` | General request failures |
| `ExchangeNotFoundError` | Exchange not found |
| `SymbolNotFoundOnExchange` | Symbol not available on exchange |
| `CreateOrderError` | Order creation failed |
| `OrderNotFound` | Order not found on exchange |
| `InvalidOrderStyle` | Unsupported order type |
| `NoDataAvailableOnExchange` | Data not available for the specified period |

The CCXT implementation also includes retry mechanisms for handling transient errors, particularly for order placement and status updates.

Sources: [catalyst/exchange/exchange_errors.py](), [catalyst/exchange/ccxt/ccxt_exchange.py:875-954]()

## Using Exchange Integration in Algorithms

Here's how to use exchange integration in a typical Catalyst algorithm:

```python
def initialize(context):
    # Reference an asset on an exchange
    context.asset = symbol('eth_btc')

def handle_data(context, data):
    # Get current price
    price = data.current(context.asset, 'close')
    
    # Get historical data
    history = data.history(
        context.asset,
        fields='price',
        bar_count=20,
        frequency='30T'
    )
    
    # Place an order
    order(context.asset, 1.0)
```

When running an algorithm, the exchange is specified via the `exchange_name` parameter:

```python
run_algorithm(
    capital_base=1000,
    initialize=initialize,
    handle_data=handle_data,
    exchange_name='binance',
    quote_currency='usdt',
    data_frequency='minute',
)
```

Sources: [catalyst/examples/simple_loop.py:13-52](), [catalyst/examples/simple_loop.py:133-144]()

## Exchange Bundle Management

The `ExchangeBundle` class manages data storage and retrieval for exchanges:

```mermaid
flowchart TD
    A["Ingestion Command"] -->|"ingest-exchange"| B["ExchangeBundle"]
    B -->|"prepare_chunks()"| C["Identify Missing Data"]
    C -->|"ingest_ctable()"| D["Fetch & Process Data"]
    D -->|"BcolzExchangeBarWriter"| E["Write to Bcolz Storage"]
    
    F["Algorithm"] -->|"DataPortalExchangeBacktest"| G["Read Request"]
    G -->|"BcolzExchangeBarReader"| E
    E -->|"Return Data"| F
```

Exchange bundle data flow for ingestion and retrieval.

Sources: [catalyst/exchange/exchange_bundle.py:44-142](), [catalyst/exchange/exchange_bundle.py:559-649]()

Key features:
- Handles incremental data ingestion
- Validates data quality
- Provides efficient data access for backtesting
- Supports multiple data frequencies (minute, daily)

## Summary

The Exchange Integration in Catalyst provides a unified interface for interacting with cryptocurrency exchanges. It handles the complexities of:

1. Exchange connectivity via CCXT
2. Data retrieval and storage
3. Order management and execution
4. Symbol and frequency mapping
5. Error handling and retries

This design allows algorithms to operate seamlessly across different exchanges while maintaining a consistent API.

---

# Page: Asset Management System

# Asset Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [catalyst/assets/_assets.pyx](catalyst/assets/_assets.pyx)
- [catalyst/finance/performance/period.py](catalyst/finance/performance/period.py)
- [catalyst/finance/performance/position.py](catalyst/finance/performance/position.py)
- [catalyst/support/buy_and_sell_test.py](catalyst/support/buy_and_sell_test.py)
- [etc/python2.7-environment.yml](etc/python2.7-environment.yml)
- [etc/python3.6-environment-windows.yml](etc/python3.6-environment-windows.yml)
- [etc/python3.6-environment.yml](etc/python3.6-environment.yml)
- [etc/requirements.txt](etc/requirements.txt)
- [etc/requirements_dev.txt](etc/requirements_dev.txt)
- [tests/resources/example_data.tar.gz](tests/resources/example_data.tar.gz)
- [tests/resources/rebuild_example_data](tests/resources/rebuild_example_data)
- [tests/test_assets.py](tests/test_assets.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



The Asset Management System in Catalyst provides the foundation for representing, storing, and retrieving financial assets that can be traded within algorithmic strategies. It defines the core data structures for different asset types and provides mechanisms to lookup assets by various identifiers.

## Overview

The Asset Management System handles the definition, representation, and lifecycle of tradable assets in Catalyst. It provides a unified interface for working with different types of financial instruments including equities (stocks), futures contracts, and cryptocurrency trading pairs.

Key responsibilities of this system include:

- Representing assets with their properties and metadata
- Finding assets by symbol, ID, or other attributes
- Managing asset lifecycles (start dates, end dates)
- Supporting different asset types with specialized attributes
- Providing asset information to other components in the system

Sources: [catalyst/assets/_assets.pyx:1-396](), [tests/test_assets.py:1-60]()

## Asset Class Hierarchy

The system uses a class hierarchy to represent different types of assets with inheritance for specialized behavior.

```mermaid
classDiagram
    class Asset {
        +int sid
        +string symbol
        +string asset_name
        +Timestamp start_date
        +Timestamp end_date
        +Timestamp first_traded
        +Timestamp auto_close_date
        +string exchange
        +string exchange_full
        +float min_trade_size
        +__init__(sid, exchange, symbol, asset_name, ...)
        +to_dict()
        +from_dict()
        +is_alive_for_session(session_label)
        +is_exchange_open(dt_minute)
    }
    
    class Equity {
        +security_start_date (deprecated)
        +security_end_date (deprecated)
        +security_name (deprecated)
    }
    
    class Future {
        +string root_symbol
        +Timestamp notice_date
        +Timestamp expiration_date
        +string tick_size
        +float multiplier
    }
    
    class TradingPair {
        +float leverage
        +string quote_currency
        +string base_currency
        +Timestamp end_daily
        +Timestamp end_minute
        +string exchange_symbol
        +float maker
        +float taker
        +int trading_state
        +string data_source
        +float max_trade_size
        +float lot
        +int decimals
    }
    
    Asset <|-- Equity
    Asset <|-- Future
    Asset <|-- TradingPair
```

### Base Asset Class

The `Asset` class is the foundation of all tradable instruments in Catalyst. It provides common properties and behaviors shared by all asset types.

Key attributes:
- `sid`: Unique security identifier (integer)
- `symbol`: Ticker symbol
- `asset_name`: Human-readable name
- `start_date`/`end_date`: Validity period of the asset
- `exchange`: The venue where the asset is traded
- `min_trade_size`: Minimum amount that can be traded

The base `Asset` class also provides methods for comparing assets, serializing/deserializing asset data, and checking if an asset is actively tradable at a given point in time.

Sources: [catalyst/assets/_assets.pyx:51-243]()

### Equity Class

The `Equity` class represents stock securities. It inherits from the base `Asset` class without adding significant additional behavior, but maintains several deprecated properties for backward compatibility.

Sources: [catalyst/assets/_assets.pyx:244-286]()

### Future Class

The `Future` class represents futures contracts with additional attributes specific to this asset type:

- `root_symbol`: Base symbol for the futures contract
- `notice_date`: Date when notice is given about delivery
- `expiration_date`: Date when the futures contract expires
- `tick_size`: Minimum price movement
- `multiplier`: Contract multiplier for calculating notional value

Futures have special handling for `auto_close_date`, which is automatically determined based on the notice and expiration dates if not explicitly provided.

Sources: [catalyst/assets/_assets.pyx:288-396]()

### TradingPair Class

The `TradingPair` class is specialized for cryptocurrency trading pairs with attributes specific to crypto exchanges:

- `quote_currency`: Currency used for pricing (e.g., USD, BTC)
- `base_currency`: Currency being traded (e.g., BTC, ETH)
- `leverage`: Available leverage for the trading pair
- `maker`/`taker`: Fee rates for providing/taking liquidity
- `lot`: Minimum lot size
- `decimals`: Decimal precision for trading

TradingPair assets support cryptocurrency exchange-specific functionality and are central to Catalyst's crypto trading capabilities.

Sources: [catalyst/assets/_assets.pyx:398-437]()

## Asset Lifecycle and Identification

Assets in Catalyst have defined lifecycles, with start and end dates that determine when they're valid for trading. This is particularly important for:

- Equities that may be delisted
- Futures contracts that expire
- Symbols that change owners over time

```mermaid
graph TD
    subgraph "Asset Lifecycle"
        A["Asset Creation"] --> B["Listing Period"]
        B --> C["Trading Period"]
        C --> D["Delisting/Expiration"]
    end
    
    subgraph "Identifiers"
        E["SID (Unique Integer)"]
        F["Symbol (String)"]
        G["Exchange+Symbol Pair"]
    end
    
    H["Asset Lookup Request"] --> I["AssetFinder"]
    I --> J{"Lookup Method"}
    J -- "by_sid()" --> K["SID-based Lookup"]
    J -- "lookup_symbol()" --> L["Symbol+Date Lookup"]
    J -- "lookup_future_symbol()" --> M["Future Symbol Lookup"]
    K --> N["Return Asset"]
    L --> N
    M --> N
```

### Asset Identification

Assets can be identified in multiple ways:

1. **SID (Security Identifier)**: A unique integer assigned to each asset that remains constant throughout its lifecycle.
2. **Symbol**: A string identifier (ticker) that may be reused over time by different assets.
3. **Symbol + Date**: The combination of a symbol and a point in time, which resolves ambiguity when symbols are reused.
4. **Exchange + Symbol**: For assets traded on multiple exchanges, both the exchange and symbol identify an asset.

For cryptocurrency trading pairs, the symbol typically follows the format `{base_currency}_{quote_currency}` (e.g., `btc_usd`).

When a symbol changes ownership (e.g., through corporate actions or ticker changes), lookups by symbol can be ambiguous. The AssetFinder handles this by requiring a date for symbol-based lookups when ambiguity exists.

Sources: [tests/test_assets.py:484-568](), [tests/test_assets.py:686-719]()

## Asset Finder

The `AssetFinder` is the core component responsible for looking up assets by various identifiers. It provides a unified interface to retrieve the appropriate asset representation for use in trading algorithms.

```mermaid
sequenceDiagram
    participant Algorithm as "Trading Algorithm"
    participant Finder as "AssetFinder"
    participant DB as "Asset Database"
    participant Asset as "Asset Instance"
    
    Algorithm->>Finder: "lookup_symbol('AAPL', date)"
    Finder->>DB: "Query for symbol 'AAPL' valid on date"
    DB-->>Finder: "Asset metadata"
    
    alt Asset exists
        Finder->>Asset: "Create Asset instance"
        Asset-->>Finder: "Asset object"
        Finder-->>Algorithm: "Return Asset"
    else Asset not found
        Finder-->>Algorithm: "Raise SymbolNotFound error"
    end
    
    Note over Algorithm,Asset: Similar flow for lookup_generic() and other methods
```

### Key AssetFinder Methods

The `AssetFinder` provides several methods for asset lookup:

- `lookup_symbol(symbol, as_of_date, fuzzy=False)`: Finds an asset by its symbol, as of a specific date
- `lookup_future_symbol(symbol)`: Finds a futures contract by its symbol
- `lookup_generic(identifiers, as_of_date)`: Looks up multiple assets by various identifiers (symbols, integers)
- `retrieve_asset(sid)`: Gets an asset by its SID
- `retrieve_equities(sids)`: Gets multiple equities by their SIDs
- `map_identifier_index_to_sids(identifiers, as_of_date)`: Maps identifiers to corresponding SIDs

The finder handles common edge cases like:
- Ambiguous symbols (when a symbol has been used by multiple assets over time)
- Fuzzy symbol matching (ignoring certain characters like underscores, dashes)
- Non-existent assets
- Symbol case sensitivity

Sources: [tests/test_assets.py:460-863]()

## Asset Database Structure

The Asset Management System uses a relational database to store asset metadata. The implementation is based on SQLAlchemy and supports multiple asset types in separate tables.

### Database Schema

```mermaid
erDiagram
    equities {
        int sid "PRIMARY KEY"
        string symbol
        string asset_name
        datetime start_date
        datetime end_date
        datetime first_traded
        datetime auto_close_date
        string exchange
    }
    
    futures {
        int sid "PRIMARY KEY"
        string symbol
        string root_symbol
        datetime start_date
        datetime end_date
        datetime notice_date
        datetime expiration_date
        datetime auto_close_date
        string tick_size
        float multiplier
        string exchange
    }
    
    exchanges {
        string exchange "PRIMARY KEY"
        string exchange_full
    }
    
    root_symbols {
        string root_symbol "PRIMARY KEY"
        int root_symbol_id
        string exchange
    }
    
    trading_pairs {
        int sid "PRIMARY KEY"
        string symbol
        string exchange
        string quote_currency
        string base_currency
        datetime start_date
        datetime end_date
        float maker
        float taker
    }
    
    equities }|--|| exchanges : "traded on"
    futures }|--|| exchanges : "traded on"
    futures }|--|| root_symbols : "belongs to"
    trading_pairs }|--|| exchanges : "traded on"
```

The asset database is versioned to support schema migrations. Writer classes (`AssetDBWriter`) handle efficient bulk insertion and updates of asset data.

Sources: [tests/test_assets.py:57-69](), [tests/test_assets.py:464-472]()

## Integration with Other Components

The Asset Management System is tightly integrated with several other components of the Catalyst framework.

```mermaid
graph TD
    subgraph "Asset Management System"
        A["AssetFinder"]
        B["Asset Classes"]
        C["Asset Database"]
    end
    
    subgraph "Data Access Layer"
        D["DataPortal"]
        E["BcolzExchangeBarReader"]
    end
    
    subgraph "Trading Components"
        F["Blotter/ExchangeBlotter"]
        G["Position"]
        H["PerformanceTracker"]
    end
    
    subgraph "Pipeline API"
        I["Pipeline Engine"]
        J["Factor/Filter"]
    end
    
    A <--> C
    A --> B
    
    D <--> A
    F <--> A
    I <--> A
    
    G <--> B
    H <--> G
```

### Data Access Layer Integration

The `DataPortal` uses the `AssetFinder` to resolve asset identifiers when accessing market data. This allows algorithms to request data using convenient identifiers (like symbols) rather than SIDs.

Sources: [catalyst/finance/performance/position.py:34-41]()

### Position Management Integration

The `Position` class in the performance module holds assets and tracks their quantities and values. It interacts with the Asset Management System by:

1. Holding a reference to an Asset object
2. Using asset-specific properties to calculate values (e.g., multipliers for futures)
3. Handling asset-specific behaviors during corporate actions like splits and dividends

Sources: [catalyst/finance/performance/position.py:48-65](), [catalyst/finance/performance/period.py:134-139]()

### Algorithm API Integration

The Catalyst algorithm API provides utility functions that internally use the `AssetFinder`:

- `symbol(symbol_string)`: Looks up an asset by its symbol
- `symbols(*args)`: Looks up multiple assets by their symbols
- `continuous_future(root_symbol, offset, roll_style, adjustment)`: Creates a continuous future from a root symbol

These functions simplify asset access in trading algorithms, hiding the complexity of the underlying asset management infrastructure.

## Common Asset Operations

Here are some common operations performed with the Asset Management System:

### Looking up an Asset by Symbol

```python
# In an algorithm
context.asset = symbol('btc_usd')  # Returns a TradingPair asset

# Under the hood, this calls:
# self.asset_finder.lookup_symbol('btc_usd', as_of_date)
```

### Checking if an Asset is Active

```python
# Check if an asset is alive for a given session
is_active = asset.is_alive_for_session(session_date)

# Check if an exchange is open at a specific minute
is_open = asset.is_exchange_open(datetime)
```

### Working with Positions

```python
# Access a position for an asset
position = context.portfolio.positions[asset]

# Get position information
amount = position.amount
cost_basis = position.cost_basis
last_sale_price = position.last_sale_price
```

### Creating Custom Assets (for Testing)

```python
# Create an Equity instance
equity = Equity(
    sid=1,
    exchange='NYSE',
    symbol='AAPL',
    asset_name='Apple Inc.',
    start_date=pd.Timestamp('2000-01-01', tz='UTC'),
    end_date=pd.Timestamp('2099-12-31', tz='UTC')
)

# Create a TradingPair instance
trading_pair = TradingPair(
    sid=1000,
    exchange='POLONIEX',
    symbol='btc_usdt',
    base_currency='btc',
    quote_currency='usdt',
    start_date=pd.Timestamp('2015-01-01', tz='UTC')
)
```

## Conclusion

The Asset Management System is a foundational component of the Catalyst framework, enabling the representation and lookup of tradable assets. It supports various types of financial instruments with their specific attributes and behaviors, providing a unified interface for other components to interact with them.

The system's flexibility allows for handling traditional equities, futures contracts, and cryptocurrency trading pairs within the same framework, making it well-suited for algorithmic trading across different asset classes.

Sources: [catalyst/assets/_assets.pyx:1-10](), [tests/test_assets.py:15-20]()

---

# Page: Data Access Layer

# Data Access Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [tests/data/test_minute_bars.py](tests/data/test_minute_bars.py)
- [tests/data/test_resample.py](tests/data/test_resample.py)
- [tests/test_api_shim.py](tests/test_api_shim.py)
- [tests/test_bar_data.py](tests/test_bar_data.py)
- [tests/test_data_portal.py](tests/test_data_portal.py)
- [tests/test_history.py](tests/test_history.py)

</details>



The Data Access Layer in Catalyst provides a unified interface for accessing market data from various sources. It allows trading algorithms to retrieve current and historical price data, volume information, and other market metrics. This layer abstracts away the details of data storage and retrieval, providing simple and consistent APIs for trading strategies to consume market data.

## Purpose and Scope

This document covers:
- The overall architecture of the data access components
- Key classes and their responsibilities
- Data retrieval patterns and functionality
- How market data is represented and accessed in trading algorithms

For information about how data is stored on disk, see [Time Series Data Storage](#5.1). For details about the Asset Management system that the Data Access Layer interacts with, see [Asset Management System](#2.3).

## Architecture Overview

```mermaid
graph TD
    subgraph "Algorithm Space"
        TradingAlgo["TradingAlgorithm"] --> |"uses"| BarData
    end

    subgraph "Data Access Layer"
        BarData["BarData"] --> |"accesses data via"| DataPortal
        DataPortal --> |"reads from"| ExchangeBarReader["BcolzExchangeBarReader"]
        DataPortal --> |"uses"| DailyAggregator["DailyHistoryAggregator"]
        DataPortal --> |"retrieves"| AdjustmentReader
        DataPortal --> |"uses"| AssetFinder
    end

    subgraph "Storage Layer"
        ExchangeBarReader --> |"reads"| MinuteStorage["Minute Bar Storage (Bcolz)"]
        AdjustmentReader --> |"reads"| AdjustmentStorage["Adjustment Data (SQLite)"]
    end

    subgraph "Asset System"
        AssetFinder
    end
```

Sources: [tests/test_data_portal.py:23-37](), [tests/test_history.py:40-43]()

## Key Components

### DataPortal

The `DataPortal` is the central component of the data access layer, providing a unified interface to various data sources. It serves as the bridge between trading algorithms and the underlying data storage systems.

Key responsibilities:
- Retrieving spot values for assets at specific timestamps
- Creating history windows spanning multiple timestamps
- Managing data sources for different asset types (equities, futures, etc.)
- Applying adjustments (splits, dividends) to historical data

```mermaid
classDiagram
    class DataPortal {
        +get_spot_value(asset, field, dt, data_frequency)
        +get_history_window(assets, end_dt, bar_count, frequency, field, data_frequency)
        +get_splits(assets, dt)
        +get_last_traded_dt(asset, dt, data_frequency)
    }

    note for DataPortal "Central access point for market data"
```

Sources: [tests/test_data_portal.py:48-70]('), [tests/test_data_portal.py:270-307]()

### BarData

The `BarData` class provides a simplified interface for accessing data at a specific point in time, typically used by the algorithm's `handle_data` function.

Key responsibilities:
- Providing current market data for assets
- Creating history windows
- Determining whether assets can be traded at the current time
- Checking if data for an asset is stale

```mermaid
classDiagram
    class BarData {
        +current(assets, fields)
        +history(assets, fields, bar_count, frequency)
        +can_trade(asset)
        +is_stale(asset)
        +current_session
        +current_session_minutes
    }

    note for BarData "Point-in-time view of market data"
```

Sources: [tests/test_bar_data.py:72-105]('), [tests/test_history.py:489-517]()

### Exchange Bar Readers

The `BcolzExchangeBarReader` provides access to minute-level market data stored in Bcolz format. This component handles the low-level reading of OHLCV (Open, High, Low, Close, Volume) data from persistent storage.

Key responsibilities:
- Reading minute bar data for a specific asset and time range
- Converting raw data into usable market data
- Efficient handling of large datasets

```mermaid
classDiagram
    class BcolzExchangeBarReader {
        +get_value(sid, dt, field)
        +load_raw_arrays(fields, start_dt, end_dt, sids)
    }

    note for BcolzExchangeBarReader "Reads minute bar data from Bcolz storage"
```

Sources: [tests/data/test_minute_bars.py:50-53]('), [tests/data/test_minute_bars.py:95-102]()

### DailyHistoryAggregator

The `DailyHistoryAggregator` handles the conversion of minute-level data into daily bars. This is used when a trading algorithm running in minute mode requests daily history data.

Key responsibilities:
- Aggregating minute data into daily OHLCV values
- Maintaining a cache of aggregated values for performance
- Converting between different time frequencies

```mermaid
classDiagram
    class DailyHistoryAggregator {
        +opens(assets, dt)
        +highs(assets, dt)
        +lows(assets, dt)
        +closes(assets, dt)
        +volumes(assets, dt)
    }

    note for DailyHistoryAggregator "Aggregates minute data into daily bars"
```

Sources: [tests/data/test_resample.py:316-326]()

## Data Access Patterns

### Current Data

Trading algorithms typically access current market data through the `BarData` interface, which provides point-in-time data for the current simulation timestamp.

Example patterns:
- `data.current(asset, field)`: Get the current value of a field for an asset
- `data.current([asset1, asset2], field)`: Get values for multiple assets
- `data.current(asset, [field1, field2])`: Get multiple fields for a single asset

```mermaid
sequenceDiagram
    participant Algorithm as "Trading Algorithm"
    participant BarData
    participant DataPortal
    participant Reader as "Bar Reader"
    
    Algorithm->>BarData: current(asset, "price")
    BarData->>DataPortal: get_spot_value(asset, "price", dt, frequency)
    DataPortal->>Reader: get_value(asset, dt, "close")
    Reader-->>DataPortal: price_value
    DataPortal-->>BarData: price_value
    BarData-->>Algorithm: price_value
```

Sources: [tests/test_bar_data.py:270-307](), [tests/test_data_portal.py:270-307]()

### Historical Data

Trading algorithms can access historical data using the history API, which provides a window of data leading up to the current time.

Example patterns:
- `data.history(asset, field, bar_count, frequency)`: Get historical data for an asset
- `data.history([asset1, asset2], field, bar_count, frequency)`: Get historical data for multiple assets
- `data.history(asset, [field1, field2], bar_count, frequency)`: Get multiple fields of historical data

```mermaid
sequenceDiagram
    participant Algorithm as "Trading Algorithm"
    participant BarData
    participant DataPortal
    participant Reader as "Bar Reader"
    
    Algorithm->>BarData: history(asset, "close", 10, "1d")
    BarData->>DataPortal: get_history_window(asset, dt, 10, "1d", "close", frequency)
    DataPortal->>Reader: load_raw_arrays(["close"], start_dt, end_dt, [asset.sid])
    Reader-->>DataPortal: raw_data
    DataPortal->>DataPortal: Apply adjustments
    DataPortal-->>BarData: adjusted_history_window
    BarData-->>Algorithm: history_window
```

Sources: [tests/test_history.py:70-114](), [tests/test_history.py:488-517]()

## Data Adjustments

The Data Access Layer handles adjustments for corporate actions like splits, dividends, and mergers. These adjustments ensure that historical price data is consistent across time.

Key aspects:
- Adjustments are stored separately from price data
- They are applied on-the-fly when retrieving historical data
- Typically, prices are adjusted backward in time (using the most recent price as the "true" price)

```mermaid
graph TD
    subgraph "Adjustment Process"
        RawData["Raw Price Data"]
        AdjustmentReader["AdjustmentReader"]
        AdjustedData["Adjusted Price Data"]
        
        DataPortal --> |"1. Retrieve raw data"| RawData
        DataPortal --> |"2. Get relevant adjustments"| AdjustmentReader
        DataPortal --> |"3. Apply adjustments to raw data"| AdjustedData
        AdjustedData --> |"4. Return to algorithm"| TradingAlgo
    end
```

Sources: [tests/test_history.py:644-708](), [tests/test_bar_data.py:426-495]()

## Performance Considerations

The Data Access Layer includes several optimizations to ensure efficient data access:

1. **Data Caching**: Frequently accessed data is cached to minimize storage reads
2. **Lazy Loading**: Data is loaded only when needed
3. **Efficient Storage Formats**: Uses column-oriented storage (Bcolz) for faster time series access
4. **Batched Data Retrieval**: Supports retrieving data for multiple assets at once

```mermaid
graph LR
    subgraph "Data Access Optimizations"
        A["Caching"]
        B["Batched Retrieval"]
        C["Columnar Storage"]
        D["Lazy Loading"]
    end

    TradingAlgo --> DataPortal
    DataPortal --> A
    DataPortal --> B
    DataPortal --> C
    DataPortal --> D
```

Sources: [tests/data/test_minute_bars.py:125-143](), [tests/test_data_portal.py:354-371]()

## Error Handling and Edge Cases

The Data Access Layer handles several edge cases gracefully:

1. **Missing Data**: Returns NaN or 0 (for volume) when data is not available
2. **Out-of-Range Requests**: Handles requests for data outside an asset's lifetime
3. **Non-Trading Time**: Provides appropriate behavior when accessing data at times when markets are closed
4. **Illiquid Assets**: Handles assets with sparse trading history

Sources: [tests/test_bar_data.py:194-229](), [tests/test_bar_data.py:249-279](), [tests/test_bar_data.py:392-426]()

## Integration with Trading Algorithm

The Data Access Layer integrates with the trading algorithm primarily through the `BarData` interface, which is provided to the algorithm's `handle_data` and `before_trading_start` methods.

```mermaid
sequenceDiagram
    participant TradingAlgo
    participant BarData
    participant DataPortal
    
    TradingAlgo->>TradingAlgo: initialize(context)
    loop For each time step
        TradingAlgo->>BarData: Create BarData for current time
        TradingAlgo->>TradingAlgo: handle_data(context, data)
        BarData->>DataPortal: Forward data requests
        DataPortal-->>BarData: Return requested data
        BarData-->>TradingAlgo: Return data to algorithm
    end
```

Sources: [tests/test_history.py:609-619](), [tests/test_api_shim.py:282-306]()

---

# Page: Trading Components

# Trading Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/finance/test_blotter.py](tests/finance/test_blotter.py)
- [tests/finance/test_commissions.py](tests/finance/test_commissions.py)
- [tests/finance/test_slippage.py](tests/finance/test_slippage.py)
- [tests/risk/__init__.py](tests/risk/__init__.py)
- [tests/risk/test_risk_cumulative.py](tests/risk/test_risk_cumulative.py)
- [tests/risk/test_risk_period.py](tests/risk/test_risk_period.py)

</details>



This page documents the key components used in executing trading strategies in Catalyst. It provides an overview of how orders are processed, how market impact and costs are simulated, and how performance is tracked. For more details on specific aspects, see the child pages on [Order Management](#3.1), [Slippage and Commission Models](#3.2), and [Risk and Performance Metrics](#3.3).

## Component Architecture

The trading components in Catalyst form the execution engine that powers both backtesting and live trading. These components work together to create a realistic simulation of market behavior and track the performance of trading strategies.

**Trading Components Architecture**

```mermaid
graph TD
    subgraph "Trading Components"
        Blotter["Blotter / ExchangeBlotter"]
        SlippageModels["Slippage Models"]
        CommissionModels["Commission Models"]
        PerformanceTracker["PerformanceTracker"]
        RiskMetrics["Risk Metrics"]
    end

    subgraph "External Components"
        TradingAlgorithm["TradingAlgorithm"]
        CCXT["CCXT Adapter"]
        DataPortal["DataPortal"]
    end

    TradingAlgorithm -->|"Places orders"| Blotter
    Blotter -->|"Applies slippage"| SlippageModels
    Blotter -->|"Applies commission"| CommissionModels
    Blotter -->|"Executes orders via"| CCXT
    Blotter -->|"Reports transactions"| PerformanceTracker
    PerformanceTracker -->|"Calculates"| RiskMetrics
    DataPortal -->|"Provides market data"| SlippageModels
```

Sources: [tests/finance/test_blotter.py:1-100](), [tests/finance/test_slippage.py:33-40](), [tests/finance/test_commissions.py:10-19](), [tests/risk/test_risk_cumulative.py:50-61]()

## Order Management

The Blotter is the core component responsible for order management in Catalyst. It tracks open orders, handles order execution, and applies slippage and commission models to simulate realistic trading conditions.

**Order Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> OPEN: order()
    OPEN --> FILLED: get_transactions()
    OPEN --> CANCELLED: cancel()
    OPEN --> REJECTED: reject()
    OPEN --> HELD: hold()
    HELD --> OPEN: get_transactions()
    HELD --> CANCELLED: cancel()
    FILLED --> [*]
    CANCELLED --> [*]
    REJECTED --> [*]
```

Sources: [tests/finance/test_blotter.py:120-132](), [tests/finance/test_blotter.py:190-217](), [tests/finance/test_blotter.py:258-320]()

### Blotter

The `Blotter` class is the central order management system in Catalyst. It maintains collections of orders in various states and handles the progression of orders through their lifecycle.

Key features of the Blotter:
- Tracks open, filled, cancelled, and rejected orders
- Supports different order types (market, limit, stop, stop-limit)
- Applies slippage and commission models to simulate market impact and trading costs
- Interacts with exchanges (via CCXT) for live trading
- Manages cancel policies to control when orders should be cancelled

```mermaid
classDiagram
    class Blotter {
        +open_orders: dict
        +new_orders: list
        +orders: dict
        +order(asset, amount, style): Order
        +batch_order(order_arg_lists): list
        +cancel(order_id)
        +cancel_all_orders_for_asset(asset)
        +reject(order_id, reason)
        +hold(order_id, reason)
        +execute_cancel_policy(event)
        +get_transactions(bar_data): tuple
        +prune_orders(closed_orders)
    }
```

Sources: [tests/finance/test_blotter.py:45-411]()

### Order Types

Catalyst supports several order types to handle different trading strategies:

| Order Type      | Description                                               | Parameters                |
|-----------------|-----------------------------------------------------------|---------------------------|
| MarketOrder     | Execute at current market price                           | None                      |
| LimitOrder      | Execute only at specified price or better                 | limit_price               |
| StopOrder       | Becomes market order when price reaches stop              | stop_price                |
| StopLimitOrder  | Becomes limit order when price reaches stop               | limit_price, stop_price   |

Each order type has different execution behavior and is handled accordingly by the slippage models.

Sources: [tests/finance/test_blotter.py:23-28](), [tests/finance/test_blotter.py:105-117]()

### Cancel Policies

Cancel policies control when orders should be automatically cancelled:

| Policy     | Description                                      |
|------------|--------------------------------------------------|
| EODCancel  | Cancels orders at the end of the trading session |
| NeverCancel| Never automatically cancels orders               |

Sources: [tests/finance/test_blotter.py:21-22](), [tests/finance/test_blotter.py:153-188]()

## Slippage Models

Slippage models simulate the price impact of orders on the market. They account for the fact that large orders typically execute at less favorable prices than the current market price.

```mermaid
classDiagram
    class SlippageModel {
        +process_order(data, order): tuple
        +simulate(data, asset, orders): generator
    }
    
    class EquitySlippageModel {
        +allowed_asset_types: tuple
    }
    
    class FutureSlippageModel {
        +allowed_asset_types: tuple
    }
    
    class VolumeShareSlippage {
        +volume_limit: float
        +price_impact: float
        +simulate(data, asset, orders): generator
    }
    
    class VolatilityVolumeShare {
        +volume_limit: float
        +_get_window_data(data, asset, window_length): tuple
        +process_order(data, order): tuple
    }
    
    SlippageModel <|-- EquitySlippageModel
    SlippageModel <|-- FutureSlippageModel
    EquitySlippageModel <|-- VolumeShareSlippage
    VolumeShareSlippage <|-- VolatilityVolumeShare
```

Sources: [tests/finance/test_slippage.py:33-40](), [tests/finance/test_slippage.py:100-127](), [tests/finance/test_slippage.py:160-188](), [tests/finance/test_slippage.py:743-808]()

### VolumeShareSlippage

The `VolumeShareSlippage` model simulates price impact based on the percentage of volume an order represents. Key characteristics:

- Limits orders to a percentage of the bar's volume
- Adjusts price based on the order's volume share
- Considers order direction (buy/sell) for price adjustment
- Respects limit prices when provided

Sources: [tests/finance/test_slippage.py:160-188](), [tests/finance/test_slippage.py:634-698]()

### VolatilityVolumeShare

The `VolatilityVolumeShare` model extends `VolumeShareSlippage` to incorporate asset volatility into price impact calculation:

- Uses historical price data to calculate volatility
- Adjusts price impact based on asset volatility
- Falls back to a default impact level when historical data is unavailable

Sources: [tests/finance/test_slippage.py:743-861]()

## Commission Models

Commission models simulate the costs associated with trading. Catalyst provides a variety of models to represent different fee structures used by brokers and exchanges.

```mermaid
classDiagram
    class CommissionModel {
        +calculate(order, transaction): float
        +allowed_asset_types: tuple
    }
    
    class EquityCommissionModel {
        +allowed_asset_types: tuple
    }
    
    class FutureCommissionModel {
        +allowed_asset_types: tuple
    }
    
    class PerTrade {
        +cost: float
        +calculate(order, transaction): float
    }
    
    class PerShare {
        +cost: float
        +min_trade_cost: float
        +calculate(order, transaction): float
    }
    
    class PerDollar {
        +cost: float
        +calculate(order, transaction): float
    }
    
    class PerContract {
        +cost: float
        +exchange_fee: float
        +min_trade_cost: float
        +calculate(order, transaction): float
    }
    
    class PerFutureTrade {
        +cost: dict
        +calculate(order, transaction): float
    }
    
    CommissionModel <|-- EquityCommissionModel
    CommissionModel <|-- FutureCommissionModel
    EquityCommissionModel <|-- PerTrade
    EquityCommissionModel <|-- PerShare
    EquityCommissionModel <|-- PerDollar
    FutureCommissionModel <|-- PerContract
    FutureCommissionModel <|-- PerFutureTrade
```

Sources: [tests/finance/test_commissions.py:10-19](), [tests/finance/test_commissions.py:86-125]()

### Available Commission Models

Catalyst provides several commission models to simulate different fee structures:

| Model | Asset Type | Description | Parameters |
|-------|------------|-------------|------------|
| PerTrade | Equity | Fixed fee per trade | cost |
| PerShare | Equity | Cost per share with optional minimum | cost, min_trade_cost |
| PerDollar | Equity | Cost as percentage of trade value | cost |
| PerContract | Future | Cost per contract plus exchange fee | cost, exchange_fee, min_trade_cost |
| PerFutureTrade | Future | Fixed fee per future trade | cost |

Sources: [tests/finance/test_commissions.py:127-272]()

## Risk and Performance Metrics

Risk and performance metrics track and analyze the results of trading strategies. These metrics provide insights into the strategy's performance, risk profile, and behavior.

```mermaid
classDiagram
    class RiskMetricsCumulative {
        +algorithm_volatility: list
        +sharpe: list
        +sortino: list
        +information: list
        +beta: list
        +alpha: list
        +max_drawdowns: list
        +update(dt, returns, benchmark_returns, leverage): void
    }
    
    class RiskMetricsPeriod {
        +start_session: datetime
        +end_session: datetime
        +algorithm_period_returns: float
        +benchmark_period_returns: float
        +algorithm_volatility: float
        +benchmark_volatility: float
        +sharpe: float
        +sortino: float
        +information: float
        +beta: float
        +alpha: float
        +max_drawdown: float
    }
    
    class RiskReport {
        +month_periods: list
        +three_month_periods: list
        +six_month_periods: list
        +year_periods: list
    }
    
    RiskReport o-- RiskMetricsPeriod
```

Sources: [tests/risk/test_risk_cumulative.py:50-61](), [tests/risk/test_risk_period.py:59-65](), [tests/risk/test_risk_period.py:579-606]()

### Performance Metrics Tracked

The risk and performance tracking components calculate a wide range of metrics:

| Metric | Description |
|--------|-------------|
| Returns | Total returns for algorithm and benchmark |
| Volatility | Standard deviation of returns |
| Sharpe Ratio | Risk-adjusted return (return per unit of risk) |
| Sortino Ratio | Return per unit of downside risk |
| Information Ratio | Excess return per unit of tracking risk |
| Beta | Sensitivity to market movements |
| Alpha | Excess return beyond what would be predicted by beta |
| Maximum Drawdown | Largest peak-to-trough decline |
| Leverage | Use of borrowed funds to increase exposure |

Sources: [tests/risk/test_risk_cumulative.py:63-144](), [tests/risk/test_risk_period.py:73-187](), [tests/risk/test_risk_period.py:210-335]()

### Time Period Analysis

Risk metrics are calculated over multiple time periods to provide different perspectives:

- Monthly performance
- Quarterly performance (three-month periods)
- Semi-annual performance (six-month periods)
- Annual performance (year periods)

This multi-period approach allows traders to analyze strategy performance over different time horizons.

Sources: [tests/risk/test_risk_period.py:431-504]()

## Integration with Algorithm Execution

The trading components are integrated into the algorithm execution flow for both backtesting and live trading. Here's how they interact during the execution of a trading algorithm:

**Execution Flow with Trading Components**

```mermaid
sequenceDiagram
    participant Algorithm as "TradingAlgorithm"
    participant DataPortal as "DataPortal"
    participant Blotter as "Blotter"
    participant Slippage as "SlippageModel"
    participant Commission as "CommissionModel"
    participant Performance as "PerformanceTracker"
    
    Algorithm->>Algorithm: initialize(context)
    loop For each time step
        Algorithm->>DataPortal: get_market_data()
        DataPortal-->>Algorithm: return data
        Algorithm->>Algorithm: handle_data(context, data)
        Algorithm->>Blotter: order(asset, amount, style)
        Blotter->>Blotter: create order
        
        Algorithm->>Blotter: get_transactions(data)
        Blotter->>Slippage: simulate(data, asset, orders)
        Slippage-->>Blotter: return (order, transaction)
        Blotter->>Commission: calculate(order, transaction)
        Commission-->>Blotter: return commission
        Blotter-->>Algorithm: return transactions, positions, closed_orders
        
        Algorithm->>Performance: update_performance(dt, transactions, positions)
        Performance->>Performance: calculate metrics
    end
    Algorithm->>Algorithm: analyze(context, performance)
```

Sources: [tests/finance/test_blotter.py:241-261](), [tests/risk/test_risk_cumulative.py:50-61]()

### Backtesting vs. Live Trading

The trading components handle both backtesting and live trading scenarios, with some key differences:

| Component | Backtesting | Live Trading |
|-----------|-------------|--------------|
| Blotter | Simulates order execution | Sends orders to exchanges |
| Slippage Models | Simulate price impact | Applies pre-trade estimates |
| Commission Models | Calculate simulated costs | Calculate actual costs |
| Performance Tracker | Updates after each time step | Updates in real-time |

In backtesting mode, all execution is simulated using historical data. In live trading mode, the Blotter interfaces with exchanges (via CCXT) to execute real orders, while still using slippage and commission models to estimate costs before trading.

Sources: [tests/finance/test_blotter.py:377-410]()

This architecture enables Catalyst to provide a consistent interface between backtesting and live trading, allowing algorithms to move from simulation to production with minimal changes.

---

# Page: Order Management

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [catalyst/_protocol.pyx](catalyst/_protocol.pyx)
- [catalyst/algorithm.py](catalyst/algorithm.py)
- [catalyst/api.pyi](catalyst/api.pyi)
- [catalyst/examples/mean_reversion_simple.py](catalyst/examples/mean_reversion_simple.py)
- [catalyst/exchange/exchange_algorithm.py](catalyst/exchange/exchange_algorithm.py)
- [catalyst/exchange/exchange_blotter.py](catalyst/exchange/exchange_blotter.py)
- [tests/finance/test_blotter.py](tests/finance/test_blotter.py)
- [tests/finance/test_commissions.py](tests/finance/test_commissions.py)
- [tests/finance/test_slippage.py](tests/finance/test_slippage.py)

</details>



The Order Management system in Catalyst handles the creation, execution, tracking, and settlement of trading orders. It serves as the bridge between an algorithm's trading decisions and the actual execution of trades on exchanges. This document explains how Catalyst manages orders for both backtesting and live trading scenarios.

## Overview

The order management process in Catalyst begins when an algorithm calls order-related API methods like `order()`, `order_target_percent()`, or other order functions. These requests flow through the blotter component, which is responsible for order tracking, applying transaction costs (slippage and commissions), and generating transactions upon execution.

```mermaid
flowchart TD
    subgraph "Order Execution Flow"
        AlgoAPI["Algorithm API Methods"]
        Blotter["Blotter/ExchangeBlotter"]
        SlipMod["Slippage Models"]
        CommMod["Commission Models"]
        Exchange["Exchange Interface"]
        Orders["Orders"]
        Txns["Transactions"]
        
        AlgoAPI -->|"order()" methods| Blotter
        Blotter -->|"create"| Orders
        
        Blotter -->|"simulate or execute"| SlipMod
        SlipMod -->|"impact price"| Txns
        Blotter -->|"calculate fees"| CommMod
        CommMod -->|"add costs"| Txns
        
        Blotter -->|"Live mode only"| Exchange
        Exchange -->|"execution results"| Blotter
        
        Orders -->|"filled/canceled"| Txns
        Txns -->|"update positions & performance"| AlgoAPI
    end
```

Sources: [catalyst/exchange/exchange_blotter.py:137-195](), [catalyst/exchange/exchange_algorithm.py:169-183]()

## Order Management Components

### Blotter

The central component of order management is the Blotter. For cryptocurrency exchanges, Catalyst uses the `ExchangeBlotter` class which extends the base `Blotter` class.

Key responsibilities of the Blotter include:
- Creating and tracking orders
- Applying slippage models to simulate price impact
- Calculating commissions
- Handling order cancellations
- Processing filled orders and generating transactions

```mermaid
classDiagram
    class Blotter {
        +order(asset, amount, style)
        +cancel(order_id)
        +get_transactions()
        +slippage_models
        +commission_models
        +open_orders
    }
    
    class ExchangeBlotter {
        +exchanges
        +simulate_orders
        +exchange_order()
        +check_open_orders()
        +get_exchange_transactions()
    }
    
    Blotter <|-- ExchangeBlotter
    
    ExchangeBlotter --> TradingPairFixedSlippage
    ExchangeBlotter --> TradingPairFeeSchedule
```

Sources: [catalyst/exchange/exchange_blotter.py:138-278](), [catalyst/finance/blotter.py]()

### Order Types

Catalyst supports several order types with different execution behaviors:

1. **Market Order**: Executes immediately at the current market price.
2. **Limit Order**: Executes only at a specified price or better.
3. **Stop Order**: Activates a market order when a specified price is reached.
4. **Stop Limit Order**: Activates a limit order when a specified price is reached.

In the specific context of cryptocurrency exchanges, Catalyst provides `ExchangeLimitOrder` for limit order functionality.

Sources: [catalyst/exchange/exchange_algorithm.py:103-136](), [catalyst/finance/execution.py]()

### Order Lifecycle

Orders in Catalyst go through different states throughout their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> OPEN: order() called
    OPEN --> FILLED: Fully executed
    OPEN --> PARTIAL: Partially filled
    OPEN --> CANCELLED: cancel() called
    OPEN --> REJECTED: reject() called
    OPEN --> HELD: hold() called
    
    PARTIAL --> FILLED: Remaining amount filled
    PARTIAL --> CANCELLED: Cancel remaining
    
    HELD --> OPEN: Conditions met
    HELD --> CANCELLED: cancel() called
    
    FILLED --> [*]
    CANCELLED --> [*]
    REJECTED --> [*]
```

The order status is maintained in the `Order` object and transitions based on actions taken and market conditions.

Sources: [catalyst/finance/order.py](), [tests/finance/test_blotter.py:153-190]()

## Backtesting vs. Live Trading

Order execution differs significantly between backtesting and live trading modes:

### Backtesting Mode

In backtesting mode (`simulate_orders=True`):
1. Orders are simulated rather than sent to exchanges
2. Slippage models estimate execution prices based on market data
3. Commission models calculate the fees that would be charged for each transaction
4. Transactions are generated internally based on the simulations

### Live Trading Mode

In live trading mode (`simulate_orders=False`):
1. Orders are sent directly to exchanges via the exchange API
2. The blotter periodically checks the exchange for order status updates
3. When fills occur, the blotter creates transaction records
4. The system continues to track open orders until they are filled, canceled, or rejected

Sources: [catalyst/exchange/exchange_blotter.py:160-193](), [catalyst/exchange/exchange_algorithm.py:411-456]()

## Order Creation Process

When an algorithm creates an order, the following process occurs:

```mermaid
sequenceDiagram
    participant Algo as Algorithm
    participant API as API Methods
    participant Blotter as ExchangeBlotter
    participant Exchange
    
    Algo->>API: order_target_percent(asset, 0.5)
    API->>API: Calculate amount needed
    API->>Blotter: order(asset, amount, style)
    
    alt Simulate Orders (Backtesting)
        Blotter->>Blotter: Create Order object
        Blotter->>Blotter: Add to open_orders
        Blotter->>Algo: Return order_id
    else Live Trading
        Blotter->>Exchange: exchange_order(asset, amount, style)
        Exchange-->>Blotter: Return order details
        Blotter->>Blotter: Create Order object
        Blotter->>Blotter: Add to open_orders
        Blotter->>Algo: Return order_id
    end
```

Sources: [catalyst/exchange/exchange_blotter.py:161-193](), [catalyst/examples/mean_reversion_simple.py:138-154]()

## Transaction Costs

Catalyst models two types of transaction costs that impact order execution:

### Slippage Models

Slippage models simulate the price impact of orders, accounting for market liquidity and order size. For cryptocurrency trading, Catalyst provides:

- **TradingPairFixedSlippage**: Applies a fixed price impact based on a specified slippage percentage.

Example usage:
```python
context.set_slippage(slippage=0.001)  # 0.1% slippage
```

Sources: [catalyst/exchange/exchange_blotter.py:78-136](), [catalyst/examples/mean_reversion_simple.py:47]()

### Commission Models

Commission models calculate the trading fees charged by exchanges. For cryptocurrency trading, Catalyst provides:

- **TradingPairFeeSchedule**: Calculates fees based on maker/taker fee structures common in cryptocurrency exchanges.

Example usage:
```python
context.set_commission(maker=0.001, taker=0.002)  # 0.1% maker and 0.2% taker fees
```

Sources: [catalyst/exchange/exchange_blotter.py:19-76](), [catalyst/examples/mean_reversion_simple.py:46]()

## Order Monitoring and Management

After orders are created, algorithms can:

1. **Check order status**: Using `get_open_orders()` to see all current open orders
2. **Cancel orders**: Using `cancel_order()` to cancel an open order
3. **Wait for execution**: Checking the `blotter.open_orders` attribute to see if orders have been executed

Example:
```python
orders = context.blotter.open_orders
if len(orders) > 0:
    log.info('exiting because orders are open: {}'.format(orders))
    return
```

Sources: [catalyst/examples/mean_reversion_simple.py:117-120](), [catalyst/api.pyi:81-97]()

## Order Execution Example

The following example from the mean reversion strategy demonstrates a complete order flow:

1. Calculate order parameters (in this case, based on RSI)
2. Check for open orders
3. Place a limit order with a price adjusted slightly from the current price
4. Flag that a trade has been made

```python
if rsi[-1] <= context.RSI_OVERSOLD and pos_amount == 0:
    limit_price = price * 1.005
    order_target_percent(
        context.market, 1, limit_price=limit_price
    )
    context.traded_today = True
```

Sources: [catalyst/examples/mean_reversion_simple.py:132-143]()

## Integration with Algorithm

The order management system integrates with the main algorithm through several interfaces:

```mermaid
graph TD
    subgraph "Algorithm Components"
        Algorithm["ExchangeTradingAlgorithm"]
        Context["Algorithm Context"]
        API["API Methods"]
        Blotter["ExchangeBlotter"]
        
        Algorithm -->|"contains"| Context
        Algorithm -->|"provides"| API
        Algorithm -->|"owns"| Blotter
        
        API -->|"order()"| Blotter
        API -->|"order_target_percent()"| Blotter
        
        Context -->|"reads"| Blotter
        
        Blotter -->|"updates"| Portfolio["Portfolio"]
        Blotter -->|"generates"| Transactions["Transactions"]
        
        Portfolio -->|"updates"| Performance["Performance Tracker"]
    end
```

Sources: [catalyst/exchange/exchange_algorithm.py:91-101](), [catalyst/algorithm.py:295-326]()

## API Methods

Catalyst provides several API methods for order management:

| Method | Description |
|--------|-------------|
| `order(asset, amount)` | Place an order for a specific amount of an asset |
| `order_value(asset, value)` | Place an order for a specific value of an asset |
| `order_percent(asset, percent)` | Place an order for a percentage of the portfolio |
| `order_target(asset, target)` | Place an order to reach a target number of shares |
| `order_target_value(asset, target)` | Place an order to reach a target value |
| `order_target_percent(asset, target)` | Place an order to reach a target percent of portfolio |
| `get_open_orders(asset=None)` | Get all open orders, optionally filtered by asset |
| `cancel_order(order_id)` | Cancel an open order |

Sources: [catalyst/api.pyi:277-554](), [catalyst/exchange/exchange_algorithm.py:1018-1041]()

## Conclusion

The order management system in Catalyst provides a comprehensive framework for creating, tracking, and executing orders across different asset types and exchanges. It supports both backtesting and live trading scenarios with appropriate simulation and execution mechanisms, while handling transaction costs through configurable slippage and commission models.

---

# Page: Slippage and Commission Models

# Slippage and Commission Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/finance/test_blotter.py](tests/finance/test_blotter.py)
- [tests/finance/test_commissions.py](tests/finance/test_commissions.py)
- [tests/finance/test_slippage.py](tests/finance/test_slippage.py)

</details>



## Purpose and Scope

This page documents how Catalyst simulates market impact and trading costs during backtesting and live trading. Slippage models simulate the difference between expected price and actual execution price (price impact), while commission models determine the transaction costs applied to each trade. These models are essential for realistic backtesting, as they ensure trading strategies account for real-world market frictions.

For information about order management, see [Order Management](#3.1). For information about performance tracking, see [Risk and Performance Metrics](#3.3).

## Overview of Trading Costs

In algorithmic trading, two primary types of trading costs are modeled:

1. **Slippage**: The difference between the expected price of a trade and the price at which the trade is executed
2. **Commission**: The explicit fee charged by exchanges or brokers for executing trades

Both costs significantly impact trading strategy performance, especially for high-frequency or high-volume strategies.

Sources: [tests/finance/test_slippage.py:33-40](), [tests/finance/test_commissions.py:10-19]()

## Slippage Models Architecture

### Slippage Model Hierarchy

```mermaid
classDiagram
    class SlippageModel {
        +simulate(data, asset, orders)
        +process_order(data, order)
        +allowed_asset_types
    }
    class EquitySlippageModel {
        +allowed_asset_types = (Equity,)
    }
    class FutureSlippageModel {
        +allowed_asset_types = (Future,)
    }
    class VolumeShareSlippage {
        +volume_limit: float
        +price_impact: float
        +simulate(data, asset, orders)
        +process_order(data, order)
    }
    class VolatilityVolumeShare {
        +volume_limit: float
        +simulate(data, asset, orders)
        +process_order(data, order)
        +_get_window_data(data, asset, window_length)
    }
    class FixedSlippage {
        +spread: float
        +simulate(data, asset, orders)
        +process_order(data, order)
    }
    
    SlippageModel <|-- EquitySlippageModel
    SlippageModel <|-- FutureSlippageModel
    EquitySlippageModel <|-- VolumeShareSlippage
    EquitySlippageModel <|-- VolatilityVolumeShare
    EquitySlippageModel <|-- FixedSlippage
    FutureSlippageModel <|-- VolumeShareSlippage
    FutureSlippageModel <|-- VolatilityVolumeShare
    FutureSlippageModel <|-- FixedSlippage
```

Catalyst provides base classes for different asset types, allowing models to be specialized for equities, futures, or both. The `allowed_asset_types` property defines which assets a model can handle.

Sources: [tests/finance/test_slippage.py:100-139]()

### Slippage Model Execution Flow

```mermaid
sequenceDiagram
    participant Blotter
    participant SlippageModel
    participant DataPortal
    participant Transaction
    
    Blotter->>SlippageModel: simulate(data, asset, open_orders)
    loop For each order
        SlippageModel->>DataPortal: Get current price and volume
        SlippageModel->>SlippageModel: Calculate price impact
        SlippageModel->>SlippageModel: Check if price is worse than limit
        
        alt Price worse than limit
            SlippageModel-->>Blotter: Return None (no execution)
        else Price acceptable
            SlippageModel->>SlippageModel: Calculate fill amount
            SlippageModel->>Transaction: Create transaction
            SlippageModel-->>Blotter: Return (order, transaction)
        end
    end
```

During simulation, the slippage model determines:
1. The impacted price (considering market conditions)
2. Whether the impacted price is acceptable given any limit price
3. How much of the order can be filled (based on volume constraints)

Sources: [tests/finance/test_slippage.py:158-226](), [tests/finance/test_slippage.py:326-364]()

## Available Slippage Models

### VolumeShareSlippage

The most commonly used slippage model, `VolumeShareSlippage` simulates price impact proportional to the order's volume relative to market volume.

Key parameters:
- `volume_limit`: Maximum percentage of bar volume that can be traded (default: 0.025 or 2.5%)
- `price_impact`: Controls how much impact the order has on the price (default: 0.1)

The impacted price is calculated as:
- For buys: `price * (1 + price_impact * (volume_share)^2)`
- For sells: `price * (1 - price_impact * (volume_share)^2)`

Where `volume_share` is the ratio of the order size to the bar volume, capped at `volume_limit`.

Sources: [tests/finance/test_slippage.py:566-698]()

### VolatilityVolumeShare

An extension of `VolumeShareSlippage` that incorporates asset volatility into the price impact calculation.

Key features:
- Uses historical volatility to scale price impact
- Handles cases where historical data is limited
- Uses a default impact when no volatility data is available

Sources: [tests/finance/test_slippage.py:743-860]()

### FixedSlippage

The simplest slippage model, `FixedSlippage` applies a fixed spread to the price:
- For buys: `price + (spread / 2)`
- For sells: `price - (spread / 2)`

This model is useful for markets with consistent spread costs or when simplified modeling is preferred.

Sources: [tests/finance/test_blotter.py:380-398]()

## Commission Models Architecture

### Commission Model Hierarchy

```mermaid
classDiagram
    class CommissionModel {
        +calculate(order, transaction)
        +allowed_asset_types
    }
    class EquityCommissionModel {
        +allowed_asset_types = (Equity,)
    }
    class FutureCommissionModel {
        +allowed_asset_types = (Future,)
    }
    class PerTrade {
        +cost: float
        +calculate(order, transaction)
    }
    class PerShare {
        +cost: float
        +min_trade_cost: float
        +calculate(order, transaction)
    }
    class PerDollar {
        +cost: float
        +calculate(order, transaction)
    }
    class PerContract {
        +cost: float|dict
        +exchange_fee: float|dict
        +min_trade_cost: float
        +calculate(order, transaction)
    }
    class PerFutureTrade {
        +cost: float|dict
        +calculate(order, transaction)
    }
    
    CommissionModel <|-- EquityCommissionModel
    CommissionModel <|-- FutureCommissionModel
    EquityCommissionModel <|-- PerTrade
    EquityCommissionModel <|-- PerShare
    EquityCommissionModel <|-- PerDollar
    FutureCommissionModel <|-- PerContract
    FutureCommissionModel <|-- PerFutureTrade
```

Like slippage models, commission models are asset-specific with base classes for different asset types. The hierarchy allows for specialized behavior for equities and futures.

Sources: [tests/finance/test_commissions.py:86-125]()

## Available Commission Models

### PerTrade

Applies a fixed commission cost per trade, regardless of size:
- `cost`: Fixed amount charged per trade
- Commission is applied only once per order, even if filled across multiple transactions

Sources: [tests/finance/test_commissions.py:127-145]()

### PerShare

Calculates commission based on the number of shares traded:
- `cost`: Cost per share
- `min_trade_cost`: Minimum commission per trade (optional)
- Total commission is proportional to the number of shares

When a trade is split across multiple fills, each fill incurs a pro-rated commission based on its portion of the total order.

Sources: [tests/finance/test_commissions.py:147-158](), [tests/finance/test_commissions.py:204-231]()

### PerDollar

Calculates commission as a percentage of the total trade value:
- `cost`: Cost per dollar of transaction value
- Total commission = cost * price * amount

This model is useful for simulating percentage-based commission structures common in some brokerages.

Sources: [tests/finance/test_commissions.py:262-272](), [tests/finance/test_commissions.py:492-507]()

### PerContract

Specific to futures, calculates commission based on number of contracts plus exchange fees:
- `cost`: Cost per contract (can be a flat rate or a dictionary mapping asset symbols to costs)
- `exchange_fee`: Additional fee per trade (can be flat or dictionary)
- `min_trade_cost`: Minimum commission per trade (optional)

Sources: [tests/finance/test_commissions.py:177-203](), [tests/finance/test_commissions.py:464-489]()

### PerFutureTrade

Similar to `PerTrade` but specifically for futures:
- `cost`: Fixed amount per trade (can be a flat rate or a dictionary mapping asset symbols to costs)

Sources: [tests/finance/test_commissions.py:127-145](), [tests/finance/test_commissions.py:350-381]()

## Integration with Order Execution

### Order Processing in Blotter

```mermaid
flowchart TD
    A["Order Created"] --> B["Blotter Receives Order"]
    B --> C["Wait for Bar Data"]
    C --> D["Apply Slippage Model"]
    D --> E{"Can Execute?"}
    E -->|"No (Limit/Stop Not Reached)"| C
    E -->|"Yes"| F["Calculate Fill Amount"]
    F --> G["Create Transaction"]
    G --> H["Apply Commission Model"]
    H --> I["Update Order Status"]
    I --> J["Update Performance"]
    
    subgraph "Slippage Processing"
        D
        E
        F
    end
    
    subgraph "Commission Processing"
        H
    end
```

The Blotter coordinates the entire order execution process:
1. Orders are created and sent to the Blotter
2. During each bar update, the Blotter attempts to execute open orders
3. Slippage models determine execution price and fill amount
4. Commission models calculate the trading cost
5. The resulting transactions and costs are used to update performance metrics

Sources: [tests/finance/test_blotter.py:375-410]()

## Configuring Slippage and Commission in Algorithms

Slippage and commission models can be configured in the algorithm's `initialize` function:

For slippage:
```python
set_slippage(us_equities=slippage.VolumeShareSlippage(volume_limit=0.025, price_impact=0.1))
```

For commission:
```python
set_commission(us_equities=commission.PerShare(cost=0.0035, min_trade_cost=1.0))
```

Both functions accept asset-specific model configurations:
- `us_equities`: Models for US equity markets
- `us_futures`: Models for US futures markets
- For cryptocurrencies, base models can be used directly

Sources: [tests/finance/test_commissions.py:282-296]()

## Common Scenarios and Examples

### Order with Limit Price and Slippage

When an order includes a limit price, the slippage model checks if the impacted price is worse than the limit:
- For buy orders: if impacted price > limit price, the order is not executed
- For sell orders: if impacted price < limit price, the order is not executed

This ensures that slippage does not cause orders to execute at prices worse than specified limits.

Sources: [tests/finance/test_slippage.py:141-157](), [tests/finance/test_slippage.py:165-226]()

### Stop Orders and Slippage

Stop orders are triggered when the price crosses the stop price:
- For buy stop orders: triggers when price rises above stop price
- For sell stop orders: triggers when price falls below stop price

Once triggered, stop orders are subject to the same slippage calculations as regular orders.

Sources: [tests/finance/test_slippage.py:326-446](), [tests/finance/test_slippage.py:983-1082]()

### Commission with Minimum Trade Cost

When a commission model specifies a minimum trade cost, the commission is:
- The calculated commission, if it exceeds the minimum
- The minimum cost, if the calculated commission is less

This accurately simulates real-world commission structures with minimum fees.

Sources: [tests/finance/test_commissions.py:204-262](), [tests/finance/test_commissions.py:401-462]()

## Implementing Custom Models

Custom slippage and commission models can be created by subclassing the appropriate base classes:

For slippage:
```python
class MySlippageModel(EquitySlippageModel, FutureSlippageModel):
    def process_order(self, data, order):
        # Custom logic to determine price and amount
        return price, amount
```

For commission:
```python
class MyCommissionModel(EquityCommissionModel):
    def calculate(self, order, transaction):
        # Custom logic to calculate commission
        return commission_amount
```

The custom models can then be set using `set_slippage` and `set_commission` as normal.

Sources: [tests/finance/test_slippage.py:100-139](), [tests/finance/test_commissions.py:86-125]()

## Performance Considerations

Slippage and commission models have a significant impact on backtest results:
- Too little slippage/commission may lead to overly optimistic results
- Too much may unnecessarily penalize a strategy
- Models should be calibrated to match the specific market conditions and broker costs

Accurate modeling of these costs is critical for developing robust trading strategies that perform well in real-world conditions.

---

# Page: Risk and Performance Metrics

# Risk and Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [catalyst/finance/risk/cumulative.py](catalyst/finance/risk/cumulative.py)
- [catalyst/finance/risk/period.py](catalyst/finance/risk/period.py)
- [catalyst/patches/stats.py](catalyst/patches/stats.py)
- [catalyst/support/issue_126.py](catalyst/support/issue_126.py)
- [docs/source/releases.rst](docs/source/releases.rst)
- [tests/risk/__init__.py](tests/risk/__init__.py)
- [tests/risk/test_risk_cumulative.py](tests/risk/test_risk_cumulative.py)
- [tests/risk/test_risk_period.py](tests/risk/test_risk_period.py)

</details>



This document explains the risk and performance metrics system in Catalyst, which provides comprehensive measurement and analysis of trading algorithm performance. It covers the key metrics tracked, how they are calculated, and how they can be accessed by algorithm developers. For information about order management and execution, see [Order Management](#3.1).

## Overview

The risk and performance metrics system in Catalyst evaluates trading algorithms by calculating metrics such as alpha, beta, Sharpe ratio, volatility, and maximum drawdown. These metrics help assess risk-adjusted returns and compare algorithm performance against benchmarks.

```mermaid
graph TD
    subgraph Risk and Performance Metrics System
        PerformanceTracker["PerformanceTracker"]
        RiskCumulative["RiskMetricsCumulative"]
        RiskPeriod["RiskMetricsPeriod"]
        RiskReport["RiskReport"]
    end
    
    subgraph Trading System
        Algorithm["TradingAlgorithm"]
        ExchangeAlgo["ExchangeTradingAlgorithm"]
    end
    
    subgraph Data Sources
        AlgoReturns["Algorithm Returns"]
        BenchmarkReturns["Benchmark Returns"]
        TreasuryCurves["Treasury Curves"]
    end
    
    Algorithm --> ExchangeAlgo
    ExchangeAlgo --> PerformanceTracker
    PerformanceTracker --> RiskCumulative
    AlgoReturns --> RiskCumulative
    BenchmarkReturns --> RiskCumulative
    TreasuryCurves --> RiskCumulative
    RiskReport --> RiskPeriod
    AlgoReturns --> RiskPeriod
    BenchmarkReturns --> RiskPeriod
    TreasuryCurves --> RiskPeriod
```

Sources: [catalyst/finance/risk/cumulative.py:1-48](). [catalyst/finance/risk/period.py:1-48]().

## Core Components

The risk metrics system consists of two main components:

1. **RiskMetricsCumulative**: Tracks and updates metrics cumulatively throughout a trading algorithm's execution
2. **RiskMetricsPeriod**: Calculates metrics for specific time periods (daily, monthly, quarterly, yearly)

Together, these components provide both real-time performance monitoring during algorithm execution and retrospective analysis over defined time periods.

### RiskMetricsCumulative

`RiskMetricsCumulative` maintains running calculations of performance metrics as new data arrives. It's updated each time a trading algorithm processes new market data and orders.

```python
# Key metrics tracked by RiskMetricsCumulative
METRIC_NAMES = (
    'alpha',
    'beta',
    'sharpe',
    'algorithm_volatility',
    'benchmark_volatility',
    'downside_risk',
    'sortino',
    'information',
)
```

Sources: [catalyst/finance/risk/cumulative.py:56-65]()

### RiskMetricsPeriod

`RiskMetricsPeriod` calculates metrics for specific time periods, such as monthly, quarterly, or yearly. This enables period-by-period comparison of algorithm performance.

```mermaid
flowchart TD
    Algorithm["Trading Algorithm"] --> Returns["Algorithm Returns"]
    Returns --> |"For period"| RiskPeriod["RiskMetricsPeriod"]
    Benchmark["Benchmark Returns"] --> RiskPeriod
    Treasury["Treasury Curves"] --> RiskPeriod
    RiskPeriod --> |"calculate_metrics()"| Metrics["Period Metrics"]
    
    subgraph "Period Metrics"
        Alpha["alpha"]
        Beta["beta"]
        Sharpe["sharpe"]
        Sortino["sortino"]
        Info["information"]
        MaxDD["max_drawdown"]
    end
```

Sources: [catalyst/finance/risk/period.py:50-104](), [catalyst/finance/risk/period.py:166-192]()

## Key Performance Metrics

Catalyst calculates a comprehensive set of metrics to evaluate trading algorithm performance:

| Metric | Description | Function |
|--------|-------------|----------|
| Alpha | Excess return relative to benchmark | `alpha_beta_aligned()` |
| Beta | Volatility relative to benchmark | `alpha_beta_aligned()` |
| Sharpe Ratio | Return per unit of risk | `sharpe_ratio()` |
| Sortino Ratio | Return per unit of downside risk | `sortino_ratio()` |
| Information Ratio | Active return per unit of tracking error | `information_ratio()` |
| Maximum Drawdown | Largest peak-to-trough decline | `max_drawdown()` |
| Algorithm Volatility | Standard deviation of algorithm returns | `annual_volatility()` |
| Benchmark Volatility | Standard deviation of benchmark returns | `annual_volatility()` |
| Downside Risk | Standard deviation of negative returns | `downside_risk()` |

Sources: [catalyst/finance/risk/cumulative.py:272-318](), [catalyst/finance/risk/period.py:116-162](), [catalyst/patches/stats.py:304-329](), [catalyst/patches/stats.py:375-412]()

### Calculation Methods

Metrics are calculated using functions from the `empyrical` library and custom implementations in `catalyst.patches.stats`:

#### Maximum Drawdown

Maximum drawdown measures the largest percentage drop from a peak to a subsequent trough:

```python
def max_drawdown(returns):
    if len(returns) < 1:
        return np.nan
    
    cumulative = cum_returns(returns, starting_value=100)
    max_return = np.fmax.accumulate(cumulative)
    return nanmin((cumulative - max_return) / max_return)
```

Sources: [catalyst/patches/stats.py:304-329]()

#### Volatility

Volatility is measured as the annualized standard deviation of returns:

```python
def annual_volatility(returns, period=DAILY, alpha=2.0, annualization=None):
    if len(returns) < 2:
        return np.nan
    
    ann_factor = annualization_factor(period, annualization)
    volatility = nanstd(returns, ddof=1) * (ann_factor ** (1.0 / alpha))
    
    return volatility
```

Sources: [catalyst/patches/stats.py:375-412]()

## Cumulative vs. Period Metrics

### Cumulative Metrics

`RiskMetricsCumulative` continuously updates metrics as new data arrives. This update process occurs with each time step in a trading algorithm:

```python
# For each time step
metrics.update(
    dt,               # Current datetime
    algorithm_returns, # Returns for this step
    benchmark_returns, # Benchmark returns for this step
    leverage          # Current leverage
)
```

Sources: [catalyst/finance/risk/cumulative.py:146-321]()

### Period Metrics

`RiskMetricsPeriod` calculates metrics for specific time periods (monthly, quarterly, yearly). This is typically used for post-analysis:

```python
# Calculate metrics for a specific period
period_metrics = RiskMetricsPeriod(
    start_session,       # Start of period
    end_session,         # End of period
    returns,             # Returns for the period
    trading_calendar,    # Calendar of trading days
    treasury_curves,     # Treasury yield curve data
    benchmark_returns    # Benchmark returns for the period
)
```

Sources: [catalyst/finance/risk/period.py:50-104]()

## Integration with Trading Algorithms

The risk metrics system is integrated with the trading algorithm framework through the `PerformanceTracker`, which updates metrics as the algorithm executes. The metrics are then available for analysis after algorithm completion.

### Performance Data Structure

The performance data passed to the `analyze` function includes the calculated risk metrics in a DataFrame-like structure:

```python
def analyze(context, perf):
    # Get formatted performance statistics
    stats = get_pretty_stats(perf)
    print(stats)
```

Sources: [catalyst/support/issue_126.py:20-23]()

## Testing and Validation

Catalyst includes extensive tests to ensure the accuracy of risk and performance metrics:

```python
def test_algorithm_volatility(self):
    np.testing.assert_equal(
        len(self.algo_returns),
        len(self.cumulative_metrics.algorithm_volatility)
    )
    np.testing.assert_equal(
        all(isinstance(x, float)
            for x in self.cumulative_metrics.algorithm_volatility),
        True
    )
```

Sources: [tests/risk/test_risk_cumulative.py:63-72]()

## Usage Example

Here's how you can access and analyze performance metrics in a trading algorithm:

```python
def analyze(context, perf):
    # Access key performance metrics
    print(f"Sharpe Ratio: {perf.sharpe[-1]}")
    print(f"Alpha: {perf.alpha[-1]}")
    print(f"Beta: {perf.beta[-1]}")
    print(f"Max Drawdown: {perf.max_drawdown}")
    print(f"Volatility: {perf.algorithm_volatility[-1]}")
    
    # Plot cumulative returns
    plt.plot(perf.algorithm_cumulative_returns)
    plt.plot(perf.benchmark_cumulative_returns)
    plt.legend(['Algorithm', 'Benchmark'])
    plt.title('Cumulative Returns')
    plt.show()
```

## Performance Reporting

Catalyst generates detailed performance reports that include risk and performance metrics. The `to_dict()` methods in both `RiskMetricsCumulative` and `RiskMetricsPeriod` convert metrics to dictionary format for reporting:

```mermaid
flowchart TD
    Algorithm["Trading Algorithm"] --> |"run_algorithm()"| Execution["Algorithm Execution"]
    Execution --> |"update()"| RiskMetrics["Risk Metrics"]
    RiskMetrics --> |"to_dict()"| Dict["Dictionary Representation"]
    Dict --> Report["Performance Report"]
    Report --> |"analyze(context, perf)"| Analysis["Performance Analysis"]
```

Sources: [catalyst/finance/risk/cumulative.py:322-357](), [catalyst/finance/risk/period.py:166-192]()

## Conclusion

The Risk and Performance Metrics system in Catalyst provides comprehensive tools for evaluating trading algorithm performance. By calculating key metrics like alpha, beta, Sharpe ratio, and maximum drawdown, it enables developers to assess the risk-adjusted returns of their strategies and make data-driven improvements.

---

# Page: Pipeline API

# Pipeline API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/pipeline/base.py](tests/pipeline/base.py)
- [tests/pipeline/test_engine.py](tests/pipeline/test_engine.py)
- [tests/pipeline/test_factor.py](tests/pipeline/test_factor.py)
- [tests/pipeline/test_filter.py](tests/pipeline/test_filter.py)
- [tests/pipeline/test_frameload.py](tests/pipeline/test_frameload.py)
- [tests/pipeline/test_numerical_expression.py](tests/pipeline/test_numerical_expression.py)
- [tests/pipeline/test_pipeline_algo.py](tests/pipeline/test_pipeline_algo.py)
- [tests/pipeline/test_term.py](tests/pipeline/test_term.py)

</details>



The Pipeline API is a powerful component of Catalyst that enables algorithmic traders to define, compose, and execute computational pipelines on financial data. This API allows for factor-based investing strategies by providing a framework to compute time-series data, technical indicators, and custom factors for assets in a computationally efficient manner. For information about how Pipeline integrates with the Core Trading Algorithm Framework, see [Trading Algorithm Framework](#2.1).

## Overview

Pipeline API solves several key challenges in algorithmic trading:

1. **Data computation for multiple assets**: Calculate metrics for many assets simultaneously
2. **Time-aligned operations**: Ensure calculations reference the proper time windows
3. **Efficient execution**: Only calculate needed values and reuse intermediary results
4. **Factor composition**: Combine factors with logical and mathematical operations

```mermaid
flowchart TB
    subgraph "Pipeline Definition"
        Pipeline["Pipeline"]
        Factor["Factor"]
        Filter["Filter"]
        Classifier["Classifier"]
        Term["Term (Base class)"]
    end

    subgraph "Pipeline Execution"
        SimplePipelineEngine["SimplePipelineEngine"]
        ExecutionPlan["ExecutionPlan"]
        DataLoader["DataLoaders"]
    end

    subgraph "Integration"
        attach_pipeline["attach_pipeline()"]
        pipeline_output["pipeline_output()"]
        Algorithm["Trading Algorithm"]
    end

    Term --> Factor
    Term --> Filter
    Term --> Classifier

    Factor --> Pipeline
    Filter --> Pipeline
    Classifier --> Pipeline

    Pipeline --> ExecutionPlan
    ExecutionPlan --> SimplePipelineEngine
    DataLoader --> SimplePipelineEngine
    
    Algorithm -- "Calls" --> attach_pipeline
    attach_pipeline -- "Registers" --> Pipeline
    Algorithm -- "Calls" --> pipeline_output
    pipeline_output -- "Returns results from" --> SimplePipelineEngine
```

Sources: 
- `tests/pipeline/test_engine.py`
- `tests/pipeline/test_factor.py`
- `tests/pipeline/test_filter.py`

## Core Concepts

### Terms

The Pipeline API is built around the concept of "Terms," which represent computational operations. There are three main types of terms:

| Term Type | Purpose | Return Type | Examples |
|-----------|---------|-------------|----------|
| Factor | Computes numerical data | Float (usually) | Moving averages, volatility, returns |
| Filter | Computes boolean values | Boolean | Price thresholds, top/bottom rankers |
| Classifier | Computes categorical data | Integer/Categorical | Industry sectors, market cap categories |

All terms share common attributes:
- `inputs`: The source terms required for computation
- `window_length`: How many periods of history required for computation
- `dtype`: The data type of the computed result

Sources:
- `tests/pipeline/test_term.py:55-120`
- `tests/pipeline/test_factor.py:57-92`
- `tests/pipeline/test_filter.py:75-97`

### Factors

Factors are the most common term type, computing numerical values for each asset at each point in time. Factors can be composed through mathematical operations, transformations, and windowed computations.

```mermaid
flowchart TD
    subgraph "Factor Types"
        CustomFactor["CustomFactor (user-defined)"]
        BuiltinFactors["Built-in Factors"]
    end

    subgraph "BuiltinFactors"
        SMA["SimpleMovingAverage"]
        VWAP["VWAP"]
        Returns["Returns"]
        RSI["RSI"]
    end

    subgraph "Operations"
        MathOps["Mathematical Operations (+, -, *, /, etc.)"]
        Rank["rank() - transform values to ranks"]
        Demean["demean() - subtract mean from values"]
        Zscore["zscore() - standardize values"]
        Window["window operations (rolling windows)"]
    end

    Factor --> CustomFactor
    Factor --> BuiltinFactors
    Factor --> Operations

    MathOps -- "Returns" --> Factor
    Rank -- "Returns" --> Factor
    Demean -- "Returns" --> Factor
    Zscore -- "Returns" --> Factor
    Window -- "Returns" --> Factor
```

Sources:
- `tests/pipeline/test_factor.py:94-250`
- `tests/pipeline/test_factor.py:532-573`
- `tests/pipeline/test_engine.py:91-118`

### Custom Factors

Custom factors allow you to define your own computations on windowed data:

```python
class RollingSumDifference(CustomFactor):
    window_length = 3
    inputs = [USEquityPricing.open, USEquityPricing.close]

    def compute(self, today, assets, out, open, close):
        out[:] = (open - close).sum(axis=0)
```

The `compute` method is where you define your computation, and it receives:
- `today`: The date of computation
- `assets`: The assets being processed
- `out`: The output array to fill with results
- Additional parameters for each input

Sources:
- `tests/pipeline/test_engine.py:91-96`
- `tests/pipeline/test_engine.py:109-118`

### Filters

Filters produce boolean values that can be used to screen assets or as conditions in a pipeline:

```mermaid
flowchart TD
    subgraph "Filter Creation Methods"
        Comparison["Comparisons (>, <, ==, etc.)"]
        TopBottom["top(), bottom() - rank-based selection"]
        PercentileRange["percentile_between() - select by percentile"]
        Boolean["Boolean operations (and, or, not)"]
        Custom["CustomFilter - user-defined"]
    end

    subgraph "Built-in Filters"
        All["All - true if all inputs are true"]
        Any["Any - true if any inputs are true"]
        AtLeastN["AtLeastN - true if at least N inputs true"]
    end

    Filter --> Comparison
    Filter --> TopBottom
    Filter --> PercentileRange
    Filter --> Boolean
    Filter --> Custom
    Filter --> Built-in
```

Sources:
- `tests/pipeline/test_filter.py:128-177`
- `tests/pipeline/test_filter.py:386-593`

### Classifiers

Classifiers group assets into categories, returning an integer or categorical value for each asset:

- Can be used for groupby operations in Factor methods like `rank`, `demean`, etc.
- Allow for comparisons within groups

Sources:
- `tests/pipeline/test_factor.py:333-432`

## Building Pipelines

A Pipeline object is a container for the terms you want to compute. Here's how to create and use a pipeline:

```python
# Define the pipeline
pipeline = Pipeline()

# Add factors and filters
pipeline.add(SomeFactorClass(), 'factor_name')
pipeline.add(SomeFilterClass(), 'filter_name')

# Add a screen (assets that don't pass will be excluded)
pipeline.set_screen(SomeFilterClass())
```

### Executing Pipelines in Algorithms

Pipelines are attached to algorithms using the `attach_pipeline` function and results are retrieved using `pipeline_output`:

```python
def initialize(context):
    # Create and attach the pipeline
    my_pipe = attach_pipeline(Pipeline(), 'my_pipeline')
    
    # Add factors to the pipeline
    my_pipe.add(SomeFactor(), 'some_factor')

def before_trading_start(context, data):
    # Get the pipeline results
    results = pipeline_output('my_pipeline')
    
    # Use the results for trading decisions
    # results is a pandas DataFrame with assets as index
```

Sources:
- `tests/pipeline/test_pipeline_algo.py:166-324`

## Pipeline Execution Architecture

The Pipeline execution system handles dependency resolution, data loading, and efficient computation:

```mermaid
flowchart TD
    subgraph "Pipeline Execution Flow"
        direction TB
        PipelineObject["Pipeline Object"]
        ExecutionPlan["ExecutionPlan (builds dependency graph)"]
        DataLoaders["Data Loaders (acquire raw data)"]
        TermComputation["Term Computation"]
        Results["Pipeline Results (DataFrame)"]
    end

    subgraph "Engine Components"
        SimplePipelineEngine["SimplePipelineEngine"]
        Workspace["Workspace (holds intermediate results)"]
        Graph["Dependency Graph"]
    end

    PipelineObject --> |"1. Create"| ExecutionPlan
    ExecutionPlan --> |"2. Build graph"| Graph
    Graph --> |"3. Determine execution order"| SimplePipelineEngine
    DataLoaders --> |"4. Load required data"| Workspace
    SimplePipelineEngine --> |"5. Compute terms in order"| TermComputation
    Workspace --> |"Stores computed values"| TermComputation
    TermComputation --> |"6. Returns final results"| Results
```

The execution follows these steps:
1. Create an execution plan from the pipeline
2. Build a directed graph of term dependencies
3. Topologically sort the graph to determine execution order
4. For each term, compute results using inputs from the workspace
5. Return a DataFrame with the final results

Sources:
- `tests/pipeline/test_engine.py:152-262`
- `tests/pipeline/base.py:76-139`

## Data Loading

Pipeline computations require input data, which is provided by data loaders:

```mermaid
flowchart LR
    subgraph "Data Sources"
        CSV["CSV Files"]
        Database["Database"]
        LiveData["Real-time Data"]
        CustomData["Custom Data Source"]
    end

    subgraph "Data Loaders"
        DataFrameLoader["DataFrameLoader"]
        USEquityPricingLoader["USEquityPricingLoader"]
        PrecomputedLoader["PrecomputedLoader"]
        CustomLoader["CustomLoader"]
    end

    subgraph "Pipeline Components"
        Columns["Pipeline Columns"]
        Engine["SimplePipelineEngine"]
    end

    CSV --> DataFrameLoader
    Database --> USEquityPricingLoader
    LiveData --> CustomLoader
    CustomData --> PrecomputedLoader

    DataFrameLoader --> Engine
    USEquityPricingLoader --> Engine
    PrecomputedLoader --> Engine
    CustomLoader --> Engine

    Engine -- "Loads data for" --> Columns
```

Sources:
- `tests/pipeline/test_frameload.py:50-244`
- `tests/pipeline/test_engine.py:152-199`

## Mathematical Operations and Expressions

Factors can be combined using standard mathematical operations to create complex expressions:

```python
# Create a complex expression using basic operations
complex_factor = (factor1 + factor2) * factor3 - 2

# Numerical functions (sin, exp, log, etc.)
log_factor = factor1.log()
exp_factor = factor2.exp()

# Ranking and normalization
ranked = factor1.rank()
normalized = factor2.zscore()
```

The expressions are compiled into efficient NumExpr operations for performance.

Sources:
- `tests/pipeline/test_numerical_expression.py:100-251`
- `tests/pipeline/test_numerical_expression.py:397-457`

## Best Practices

1. **Reuse factors** when possible to avoid redundant computations
2. **Use appropriate window lengths** - longer windows require more memory
3. **Apply screens efficiently** - set a screen once instead of filtering results later
4. **Prefer built-in operations** over custom factors when possible
5. **Use groupby operations** to compare assets within sectors or categories

## Example Pipeline

Here's an example of a complete pipeline that selects assets based on momentum and value metrics:

```python
def make_pipeline():
    # Create base factors
    close = USEquityPricing.close.latest
    returns = Returns(window_length=20)
    
    # Create more complex factors
    momentum = returns.rank(ascending=False)
    value = (1 / close).rank(ascending=False)
    
    # Combine factors
    combined_score = momentum + value
    
    # Create a filter for top assets
    top_combined = combined_score.top(50)
    
    # Create the pipeline
    pipe = Pipeline()
    pipe.add(momentum, 'momentum')
    pipe.add(value, 'value')
    pipe.add(combined_score, 'combined_score')
    
    # Screen for only the top assets
    pipe.set_screen(top_combined)
    
    return pipe
```

Sources:
- `tests/pipeline/test_engine.py:414-427`
- `tests/pipeline/test_pipeline_algo.py:483-547`

---

This documentation provides a comprehensive overview of the Pipeline API in Catalyst, explaining its core concepts, components, and usage patterns for algorithmic trading. The Pipeline API offers a powerful way to define, compose, and execute computations on financial data, enabling sophisticated factor-based investing strategies.

---

# Page: Factors and Filters

# Factors and Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/pipeline/base.py](tests/pipeline/base.py)
- [tests/pipeline/test_factor.py](tests/pipeline/test_factor.py)
- [tests/pipeline/test_filter.py](tests/pipeline/test_filter.py)
- [tests/pipeline/test_numerical_expression.py](tests/pipeline/test_numerical_expression.py)
- [tests/pipeline/test_term.py](tests/pipeline/test_term.py)

</details>



This document explains the Factor and Filter components of Catalyst's Pipeline API, which are the fundamental building blocks for defining computations on financial data. For information about how pipelines are executed, see [Pipeline Engine and Execution](#4.2).

## Overview

Factors and Filters are the two primary Term types in the Pipeline API:

- **Factors** are computations that produce numeric values (float64) for each asset at each point in time. They can represent indicators, metrics, or any numerical data.
- **Filters** are computations that produce boolean values (True/False) for each asset at each point in time. They are used for security selection and screening.

Together, they enable expressive quantitative analysis and algorithmic trading strategies.

```mermaid
graph TD
    subgraph "Pipeline Term Hierarchy"
        Term["Term (Base Class)"]
        Factor["Factor"] --> Term
        Filter["Filter"] --> Term
        Classifier["Classifier"] --> Term
        
        CustomFactor["CustomFactor"] --> Factor
        BuiltinFactors["Built-in Factors\n(Returns, RSI, etc.)"] --> Factor
        
        CustomFilter["CustomFilter"] --> Filter
        BuiltinFilters["Built-in Filters\n(All, Any, etc.)"] --> Filter
    end
```

Sources: [tests/pipeline/test_term.py:22-36](), [tests/pipeline/test_factor.py:30-36](), [tests/pipeline/test_filter.py:30-39]()

## Factor API

Factors represent computations that produce numeric values. They can be created through built-in classes, custom implementations, or mathematical operations on other factors.

### Basic Factor Usage

Factors must specify:
- `dtype`: Usually `float64_dtype`
- `inputs`: Source data or other factors
- `window_length`: Number of days of data required for computation

```python
# Example Factor definition
class SomeFactor(Factor):
    dtype = float64_dtype
    window_length = 5
    inputs = [SomeDataSet.foo, SomeDataSet.bar]
```

Sources: [tests/pipeline/test_term.py:69-73](), [tests/pipeline/test_factor.py:57-60]()

### Mathematical Operations

Factors support standard mathematical operations:

| Operation | Example | Description |
|-----------|---------|-------------|
| Addition | `factor1 + factor2` | Sum of two factors |
| Subtraction | `factor1 - factor2` | Difference between factors |
| Multiplication | `factor1 * factor2` | Product of factors |
| Division | `factor1 / factor2` | Division of factors |
| Power | `factor1 ** 2` | Exponentiation |
| Negation | `-factor` | Negation of a factor |

Mathematical functions are also supported (`abs`, `sin`, `log`, etc.).

Sources: [tests/pipeline/test_numerical_expression.py:245-329](), [tests/pipeline/test_numerical_expression.py:430-461]()

### Rank Transformations

Factors can be transformed into ranks using the `rank()` method, which is useful for normalization and comparison:

```python
# Rank a factor, with various options
factor.rank(method='ordinal')  # Ranks from 1 to N
factor.rank(method='average')  # Handles ties by taking average
factor.rank(method='min')      # Minimum rank for ties
factor.rank(method='max')      # Maximum rank for ties
factor.rank(method='dense')    # Rank without gaps
```

Additional parameters:
- `ascending`: Whether to rank from lowest to highest (default True)
- `groupby`: Optional classifier to group assets before ranking
- `mask`: Optional filter to exclude certain assets

Sources: [tests/pipeline/test_factor.py:167-224](), [tests/pipeline/test_factor.py:333-432]()

### Normalization Methods

Factors provide methods for statistical normalization:

```python
# Normalization methods
factor.demean()         # Subtract the mean
factor.zscore()         # Standardize to mean=0, std=1
factor.winsorize(min_percentile=0.05, max_percentile=0.95) # Clip outliers
```

Like `rank()`, these methods also accept `groupby` and `mask` parameters.

Sources: [tests/pipeline/test_factor.py:626-833](), [tests/pipeline/test_factor.py:867-956]()

## Filter API

Filters produce boolean values for each asset at each point in time. They are primarily used for asset selection.

### Creating Filters

Filters can be created:
1. From comparisons between Factors
2. Through built-in Filter classes
3. By implementing custom Filter classes

```python
# Creating filters from comparisons
above_average = factor > factor.mean()
in_range = (factor >= lower_bound) & (factor <= upper_bound)
```

Sources: [tests/pipeline/test_filter.py:75-97](), [tests/pipeline/test_numerical_expression.py:472-501]()

### Factor-Based Filtering Methods

Factors provide methods that create Filters for common selection patterns:

| Method | Description |
|--------|-------------|
| `top(N)` | Select the N assets with the highest factor values |
| `bottom(N)` | Select the N assets with the lowest factor values |
| `percentile_between(min_pct, max_pct)` | Select assets with factor values between percentiles |

All of these methods accept optional `groupby` and `mask` parameters:

```python
# Examples
top_by_sector = factor.top(10, groupby=sector_classifier)
percentile_filter = factor.percentile_between(80, 100)
```

Sources: [tests/pipeline/test_filter.py:128-174](), [tests/pipeline/test_filter.py:176-251](), [tests/pipeline/test_filter.py:600-663](), [tests/pipeline/test_filter.py:665-831]()

### Boolean Operations

Filters support boolean operations:

```python
combined_filter = filter1 & filter2  # Logical AND
either_filter = filter1 | filter2     # Logical OR
inverse_filter = ~filter1             # Logical NOT
```

Sources: [tests/pipeline/test_numerical_expression.py:537-557]()

### Temporal Filter Operations

Filters with window_length > 0 can apply operations across time:

```python
# Built-in temporal filters
all_true = All(inputs=[some_filter], window_length=10)  # True if filter is True for all days
any_true = Any(inputs=[some_filter], window_length=5)   # True if filter is True for any day
at_least_n = AtLeastN(inputs=[some_filter], window_length=20, N=15)  # True if filter is True for at least 15 of 20 days
```

Sources: [tests/pipeline/test_filter.py:383-560]()

## Combining Factors and Filters

Factors and Filters are designed to work together in pipelines:

```mermaid
graph LR
    subgraph "Pipeline Construction Pattern"
        F1["Raw Factors"] --> F2["Transformed\nFactors"]
        F2 --> F3["Selection\nFilters"]
        F3 --> P["Pipeline\nResults"]
        
        F2 --> AS["Asset\nScores"]
        F3 --> AU["Asset\nUniverse"]
        AS --> P
        AU --> P
    end
```

### Common Patterns

1. **Universe Selection**: Use Filters to define your investment universe
2. **Alpha Generation**: Use Factors to compute signals or alphas
3. **Ranking**: Rank assets based on Factors
4. **Weighting**: Use normalized Factors to determine portfolio weights

Example Pipeline workflow:

```python
# Define universe
universe = (
    market_cap.top(500) &                       # Large-cap stocks
    volume.percentile_between(50, 100) &        # Liquid stocks
    price.notnull()                             # Filter out stocks with missing prices
)

# Define alpha factors
value = book_to_price.zscore(groupby=sector)    # Value factor, normalized by sector
momentum = returns_10d.zscore(groupby=sector)   # Momentum factor, normalized by sector
quality = roe.zscore(groupby=sector)            # Quality factor, normalized by sector

# Combine factors
combined_alpha = (value + momentum + quality) / 3

# Create pipeline
pipe = Pipeline(
    columns={
        'value': value,
        'momentum': momentum,
        'quality': quality,
        'alpha': combined_alpha
    },
    screen=universe  # Apply the universe filter
)
```

Sources: [tests/pipeline/test_factor.py:31-32](), [tests/pipeline/test_filter.py:30-39](), [tests/pipeline/test_numerical_expression.py:30-51]()

## Implementation Details

Factors and Filters are implemented as terms in a computation graph that gets executed by the Pipeline engine.

```mermaid
graph TD
    subgraph "Pipeline Execution Flow"
        TG["Term Graph\nConstruction"] --> EP["Execution Plan"]
        EP --> LDR["Load Raw Data"]
        LDR --> CF["Compute Factors"]
        CF --> AF["Apply Filters"]
        AF --> RS["Return Results\nDataFrame"]
    end
```

### Term Representation

Both Factors and Filters are subclasses of the base `Term` class. Key properties include:

- **Inputs**: Other terms that this term depends on
- **Window Length**: Number of days of history needed
- **Dtype**: Data type of the output (float64 for Factors, bool for Filters)
- **Dependencies**: Automatically computed based on inputs and window length

### Computation

When a pipeline is executed:

1. The engine builds a directed graph of all terms
2. The graph is topologically sorted to determine computation order
3. Each term is computed using its inputs
4. Results are assembled into a DataFrame

For Factors, computation often involves:
- Mathematical operations (for NumericalExpressions)
- Custom logic in `compute()` method (for CustomFactors)
- Window functions over time-series data

For Filters, computation typically:
- Evaluates boolean expressions
- Applies thresholds to Factor values
- Computes set operations between asset universes

Sources: [tests/pipeline/test_term.py:158-204](), [tests/pipeline/base.py:96-115](), [tests/pipeline/base.py:117-139]()

## CustomFactors and CustomFilters

For complex logic that can't be expressed through built-in operations, you can create custom implementations:

```python
class MyCustomFactor(CustomFactor):
    inputs = [USEquityPricing.close]
    window_length = 10
    
    def compute(self, today, assets, out, close):
        # Custom calculation logic here
        out[:] = close[-1] / close[0]  # Simple returns calculation
```

CustomFactors receive arrays of shape `(window_length, num_assets)` for each input and must populate the `out` array of shape `(num_assets,)`.

Similarly, CustomFilters allow for custom boolean logic.

Sources: [tests/pipeline/test_factor.py:32-35](), [tests/pipeline/test_filter.py:95-97](), [tests/pipeline/test_term.py:95-98]()

## Performance Considerations

When developing with Factors and Filters:

1. **Minimize graph size**: Reuse terms when possible
2. **Use vectorized operations**: Avoid loops in `compute()` methods
3. **Apply filters early**: Reduce computation by filtering out assets early
4. **Be aware of window_length**: Larger window lengths require more data

Sources: [tests/pipeline/test_term.py:229-250](), [tests/pipeline/test_factor.py:563-572]()

---

# Page: Pipeline Engine and Execution

# Pipeline Engine and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/pipeline/test_blaze.py](tests/pipeline/test_blaze.py)
- [tests/pipeline/test_engine.py](tests/pipeline/test_engine.py)
- [tests/pipeline/test_frameload.py](tests/pipeline/test_frameload.py)
- [tests/pipeline/test_pipeline_algo.py](tests/pipeline/test_pipeline_algo.py)
- [tests/pipeline/test_quarters_estimates.py](tests/pipeline/test_quarters_estimates.py)

</details>



The Pipeline Engine is the core component of Catalyst's pipeline framework that executes pipeline computations, manages data loading, and delivers results. This page documents how the SimplePipelineEngine operates, how pipelines are executed, and how data flows through the system.

## Overview of Pipeline Engine

The Pipeline Engine is responsible for executing Pipeline objects, which are collections of computations to be performed on financial data. It coordinates the loading of data from various sources, the execution of computation graphs, and the delivery of results to trading algorithms.

```mermaid
graph TD
    subgraph "Pipeline System Components"
        Pipeline["Pipeline"]
        SimplePipelineEngine["SimplePipelineEngine"]
        ExecutionPlan["ExecutionPlan"]
        Loaders["Data Loaders"]
        
        Pipeline --> SimplePipelineEngine
        SimplePipelineEngine --> ExecutionPlan
        SimplePipelineEngine --> Loaders
        ExecutionPlan --> TermComputation["Term Computation"]
        TermComputation --> Results["Pipeline Results"]
    end
```

Sources: tests/pipeline/test_engine.py

## SimplePipelineEngine

The SimplePipelineEngine is the primary implementation of the pipeline engine in Catalyst. It manages the execution of pipelines and coordinates the flow of data through the system.

### Key Components

- `get_loader`: A function that returns the appropriate loader for a given column
- `trading_days`: A DatetimeIndex defining the trading calendar
- `asset_finder`: An AssetFinder instance for resolving assets

### Core Methods

- `run_pipeline(pipeline, start_date, end_date)`: Executes a pipeline over a date range
- `compute_chunk(graph, dates, assets, initial_workspace)`: Computes results for a subset of dates
- `load_adjusted_array(column, dates, assets, mask)`: Loads and adjusts data for a column

```mermaid
graph TD
    subgraph "SimplePipelineEngine"
        run_pipeline["run_pipeline()"]
        build_execution_plan["build_execution_plan()"]
        compute_chunk["compute_chunk()"]
        load_adjusted_array["load_adjusted_array()"]
    end
    
    subgraph "Data Sources"
        Loaders["Data Loaders"]
        AssetFinder["AssetFinder"]
        Calendar["Trading Calendar"]
    end
    
    run_pipeline --> build_execution_plan
    build_execution_plan --> compute_chunk
    compute_chunk --> load_adjusted_array
    load_adjusted_array --> Loaders
    
    AssetFinder --> run_pipeline
    Calendar --> run_pipeline
```

Sources: tests/pipeline/test_engine.py:205-213, tests/pipeline/test_engine.py:768-772

## Pipeline Execution Flow

When a pipeline is executed, the SimplePipelineEngine follows a specific sequence of operations:

1. **Build Execution Plan**: Analyze the pipeline to determine the order of term computation
2. **Determine Required Assets and Dates**: Identify what assets and dates are needed
3. **Load Raw Data**: Fetch data from appropriate loaders
4. **Compute Terms**: Calculate values for each term in dependency order
5. **Apply Screen**: Filter results based on the pipeline's screen (if any)
6. **Return Results**: Format and return the final DataFrame

The execution flow can be visualized as:

```mermaid
sequenceDiagram
    participant User
    participant Engine as SimplePipelineEngine
    participant Plan as ExecutionPlan
    participant Loader as DataLoaders
    participant Terms as PipelineTerms
    
    User->>Engine: run_pipeline(pipeline, start_date, end_date)
    Engine->>Plan: build_execution_plan(pipeline)
    
    Engine->>Loader: get_loader(column)
    
    loop For Each Term in Plan
        Engine->>Loader: load_adjusted_array(column, dates, assets, mask)
        Loader-->>Engine: adjusted_arrays
        
        Engine->>Terms: compute(term, adjusted_arrays, mask)
        Terms-->>Engine: computed_term
    end
    
    alt Has Screen
        Engine->>Engine: apply_screen(results, screen_mask)
    end
    
    Engine-->>User: DataFrame with MultiIndex(dates, assets)
```

Sources: tests/pipeline/test_engine.py:768-806, tests/pipeline/test_pipeline_algo.py:238-323

## Execution Plan and Term Dependencies

The ExecutionPlan organizes pipeline terms in a dependency graph to ensure they are computed in the correct order. This is crucial because terms can depend on other terms (e.g., a Factor using another Factor as input).

### Building the Execution Plan

1. Topologically sort terms by dependencies
2. Determine required window lengths for each term
3. Create a graph of term dependencies
4. Organize terms for efficient computation

```mermaid
graph TD
    subgraph "Term Dependency Graph"
        PriceData["USEquityPricing.close"]
        VolumeData["USEquityPricing.volume"]
        
        SMA["SimpleMovingAverage(inputs=[close], window_length=10)"]
        VWAP["VWAP(inputs=[close, volume], window_length=5)"]
        
        Combined["CombinedFactor(inputs=[SMA, VWAP])"]
        
        Screen["Screen(Combined > 0)"]
    end
    
    PriceData --> SMA
    PriceData --> VWAP
    VolumeData --> VWAP
    
    SMA --> Combined
    VWAP --> Combined
    
    Combined --> Screen
    
    subgraph "Execution Order"
        Step1["1. Load PriceData, VolumeData"]
        Step2["2. Compute SMA, VWAP"]
        Step3["3. Compute Combined"]
        Step4["4. Apply Screen"]
    end
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
```

Sources: tests/pipeline/test_engine.py:92-106, tests/pipeline/test_engine.py:335-379

## Data Loading and Adjustments

Data loaders are responsible for providing properly-adjusted data to the pipeline engine. They implement the `load_adjusted_array` method which returns an AdjustedArray containing the requested data.

### Types of Loaders

- **DataFrameLoader**: Loads data from pandas DataFrames
- **BlazeLoader**: Loads data from Blaze expressions
- **USEquityPricingLoader**: Specialized loader for equity pricing data
- **EarningsEstimatesLoader**: Loaders for earnings estimates data

### Adjustments

Data loaders can apply adjustments to historical data to account for corporate actions:

- **MULTIPLY**: Apply multiplicative adjustments (e.g., stock splits)
- **ADD**: Apply additive adjustments
- **OVERWRITE**: Replace values entirely

```mermaid
graph TD
    subgraph "Data Loading Process"
        Request["Request Data"]
        GetLoader["Get Appropriate Loader"]
        LoadRawData["Load Raw Data"]
        FormatAdjustments["Format Adjustments"]
        CreateAdjustedArray["Create AdjustedArray"]
        ReturnData["Return to Engine"]
    end
    
    Request --> GetLoader
    GetLoader --> LoadRawData
    LoadRawData --> FormatAdjustments
    FormatAdjustments --> CreateAdjustedArray
    CreateAdjustedArray --> ReturnData
    
    subgraph "Adjustment Types"
        Multiply["MULTIPLY"]
        Add["ADD"]
        Overwrite["OVERWRITE"]
    end
    
    Multiply --> FormatAdjustments
    Add --> FormatAdjustments
    Overwrite --> FormatAdjustments
```

Sources: tests/pipeline/test_frameload.py:90-244, tests/pipeline/test_blaze.py:121-249

## CustomFactors and Input Processing

CustomFactors allow users to define custom computations on windows of input data. They are a core component of the Pipeline API that enable complex transformations.

### Key Components of CustomFactors

- **inputs**: List of Factors, Filters, Classifiers, or BoundColumns to use as inputs
- **window_length**: Number of days of history to provide to the compute method
- **compute**: Method that performs calculations on the input data windows

```mermaid
graph TD
    subgraph "CustomFactor Definition"
        Inputs["inputs = [USEquityPricing.close]"]
        WindowLength["window_length = 10"]
        ComputeMethod["def compute(self, today, assets, out, close)"]
    end
    
    subgraph "Data Flow"
        InputData["Input Data (window_length × num_assets)"]
        Calculation["Calculation Logic"]
        OutputArray["Output Array (num_assets)"]
    end
    
    Inputs --> InputData
    WindowLength --> InputData
    InputData --> ComputeMethod
    ComputeMethod --> Calculation
    Calculation --> OutputArray
```

Example implementation of a simple moving average:

```python
class SimpleMovingAverage(CustomFactor):
    inputs = [USEquityPricing.close]
    
    def compute(self, today, assets, out, close):
        out[:] = close.mean(axis=0)
```

Sources: tests/pipeline/test_engine.py:92-106, tests/pipeline/test_engine.py:602-687

## Pipeline Chunking for Performance

Pipeline execution can be memory-intensive, especially with large datasets or long backtest periods. Catalyst supports "chunking" to divide pipeline execution into smaller pieces for better memory management.

### How Chunking Works

When attaching a pipeline to an algorithm, you can specify a `chunks` parameter:

- If `chunks=None` (default): Execute the pipeline in a single chunk
- If `chunks=N` (integer): Divide the date range into N equal chunks
- If `chunks=[...]` (list): Specify the size of each chunk

```mermaid
graph TD
    subgraph "Pipeline Execution with Chunking"
        FullPeriod["Full Date Range (e.g., 1 year)"]
        
        Chunk1["Chunk 1 (e.g., Jan-Mar)"]
        Chunk2["Chunk 2 (e.g., Apr-Jun)"]
        Chunk3["Chunk 3 (e.g., Jul-Sep)"]
        Chunk4["Chunk 4 (e.g., Oct-Dec)"]
        
        MergeResults["Merge Results"]
        FullResults["Complete Pipeline Results"]
    end
    
    FullPeriod --> Chunk1
    FullPeriod --> Chunk2
    FullPeriod --> Chunk3
    FullPeriod --> Chunk4
    
    Chunk1 --> MergeResults
    Chunk2 --> MergeResults
    Chunk3 --> MergeResults
    Chunk4 --> MergeResults
    
    MergeResults --> FullResults
```

Sources: tests/pipeline/test_pipeline_algo.py:264-324

## Integration with Trading Algorithms

The Pipeline API integrates with trading algorithms through several key functions:

### Key Integration Points

- **attach_pipeline(pipeline, name, chunks=None)**: Register a pipeline to be computed
- **pipeline_output(name)**: Retrieve results from a computed pipeline
- **before_trading_start**: Method where pipeline results are typically computed

### Rules and Constraints

- Pipelines must be attached during `initialize`
- Pipeline outputs cannot be accessed during `initialize`
- Pipeline outputs are typically computed in `before_trading_start`

```mermaid
sequenceDiagram
    participant Algo as TradingAlgorithm
    participant Pipeline as Pipeline
    participant Engine as SimplePipelineEngine
    
    Note over Algo: Algorithm Initialization
    Algo->>Algo: initialize()
    Algo->>Pipeline: create pipeline
    Algo->>Algo: attach_pipeline(pipeline, 'my_pipeline')
    
    Note over Algo: Daily Processing
    loop Each Trading Day
        Algo->>Algo: before_trading_start()
        Algo->>Engine: run_pipeline()
        Engine-->>Algo: pipeline results
        Algo->>Algo: pipeline_output('my_pipeline')
        
        Algo->>Algo: handle_data()
        Note over Algo: Make trading decisions using pipeline results
    end
```

Sources: tests/pipeline/test_pipeline_algo.py:166-205, tests/pipeline/test_pipeline_algo.py:207-234

## Common Usage Patterns

Here are some common patterns for using the Pipeline API:

### Defining and Running a Simple Pipeline

```python
def initialize(context):
    # Create a pipeline
    my_pipe = Pipeline()
    
    # Add factors to the pipeline
    my_pipe.add(SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=10), 'sma10')
    
    # Add a filter as a screen
    my_pipe.set_screen(SimpleMovingAverage(inputs=[USEquityPricing.close], window_length=10) > 100)
    
    # Attach the pipeline
    attach_pipeline(my_pipe, 'my_pipeline')

def before_trading_start(context, data):
    # Get the pipeline output
    results = pipeline_output('my_pipeline')
    
    # Store results for use in handle_data
    context.pipeline_results = results
```

### Creating a Custom Factor

```python
class MyCustomFactor(CustomFactor):
    inputs = [USEquityPricing.close, USEquityPricing.high, USEquityPricing.low]
    window_length = 30
    
    def compute(self, today, assets, out, close, high, low):
        avg_price = (high + low + close) / 3
        out[:] = avg_price.mean(axis=0)
```

Sources: tests/pipeline/test_engine.py:201-239, tests/pipeline/test_pipeline_algo.py:293-323

## Summary

The Pipeline Engine is a powerful component of Catalyst that enables efficient computation of complex data transformations for algorithmic trading. Key points:

1. The SimplePipelineEngine executes pipelines by building an execution plan and computing results in dependency order
2. CustomFactors allow users to define custom calculations on windows of data
3. Data loaders provide data to the pipeline with appropriate adjustments
4. Pipeline chunking helps manage memory for large datasets
5. Pipelines integrate with trading algorithms through attach_pipeline and pipeline_output functions

For more details on the specific components available for building pipelines, see [Factors and Filters](#4.1) page.

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [catalyst/constants.py](catalyst/constants.py)
- [catalyst/marketplace/marketplace.py](catalyst/marketplace/marketplace.py)
- [catalyst/marketplace/marketplace_errors.py](catalyst/marketplace/marketplace_errors.py)
- [catalyst/marketplace/utils/__init__.py](catalyst/marketplace/utils/__init__.py)
- [catalyst/marketplace/utils/auth_utils.py](catalyst/marketplace/utils/auth_utils.py)
- [catalyst/marketplace/utils/bundle_utils.py](catalyst/marketplace/utils/bundle_utils.py)
- [catalyst/marketplace/utils/eth_utils.py](catalyst/marketplace/utils/eth_utils.py)
- [catalyst/marketplace/utils/path_utils.py](catalyst/marketplace/utils/path_utils.py)
- [tests/data/test_minute_bars.py](tests/data/test_minute_bars.py)
- [tests/data/test_resample.py](tests/data/test_resample.py)
- [tests/marketplace/__init__.py](tests/marketplace/__init__.py)
- [tests/marketplace/test_marketplace.py](tests/marketplace/test_marketplace.py)

</details>



This document covers the data management architecture in Catalyst, focusing on how market data and other financial datasets are stored, organized, accessed, and processed throughout the system. For information about the Data Access Layer specifically, see [Data Access Layer](#2.4).

## Overview

Catalyst's data management system is designed to efficiently store and retrieve large volumes of market data at different frequencies (minute, daily) while providing a unified interface for algorithms to access this data. It also integrates with the Enigma Data Marketplace to allow users to access premium datasets.

```mermaid
graph TD
    subgraph "Data Sources"
        ExchangeData["Exchange Data"]
        MarketplaceData["Marketplace Data"]
        CustomData["Custom Data"]
    end

    subgraph "Data Ingestion"
        IngestExchange["catalyst ingest-exchange"]
        IngestMarketplace["catalyst marketplace ingest"]
        CustomIngest["Custom Ingestion"]
    end

    subgraph "Data Storage"
        BcolzMinuteStorage["Bcolz Minute Storage"]
        BcolzDailyStorage["Bcolz Daily Storage"]
        SQLiteAdjustments["SQLite Adjustments"]
        SQLiteAssets["SQLite Assets"]
    end

    subgraph "Data Access"
        DataPortal["DataPortal"]
        BcolzReaders["BcolzExchangeBarReader"]
        SQLiteReaders["SQLiteAdjustmentReader"]
    end

    subgraph "Algorithm Consumption"
        Algorithm["Trading Algorithm"]
        History["data.history()"]
        Current["data.current()"]
    end

    ExchangeData --> IngestExchange
    MarketplaceData --> IngestMarketplace
    CustomData --> CustomIngest

    IngestExchange --> BcolzMinuteStorage
    IngestExchange --> BcolzDailyStorage
    IngestExchange --> SQLiteAdjustments
    IngestExchange --> SQLiteAssets
    
    IngestMarketplace --> BcolzMinuteStorage
    IngestMarketplace --> BcolzDailyStorage
    
    CustomIngest --> BcolzMinuteStorage
    CustomIngest --> BcolzDailyStorage

    BcolzMinuteStorage --> BcolzReaders
    BcolzDailyStorage --> BcolzReaders
    SQLiteAdjustments --> SQLiteReaders
    SQLiteAssets --> DataPortal

    BcolzReaders --> DataPortal
    SQLiteReaders --> DataPortal

    DataPortal --> History
    DataPortal --> Current
    History --> Algorithm
    Current --> Algorithm
```

Sources: [catalyst/data/minute_bars.py](tests/data/test_minute_bars.py), [catalyst/exchange/exchange_bcolz.py](tests/data/test_minute_bars.py)

## Storage Formats and Organization

Catalyst uses different storage formats optimized for different types of data:

### Bcolz for Time Series Data

Bcolz is a columnar storage format that provides high compression and efficient querying for large datasets. Catalyst uses Bcolz to store OHLCV (Open, High, Low, Close, Volume) price data at both minute and daily frequencies.

```mermaid
graph TD
    subgraph "Root Data Directory"
        MarketData["market_data/"]
        Marketplace["marketplace/"]
    end

    subgraph "Exchange Data"
        MarketData --> Exchange["exchange_name/"]
        Exchange --> Minute["minute/"]
        Exchange --> Daily["daily/"]
        
        Minute --> MinuteSIDs["SID directories"]
        Daily --> DailySIDs["SID directories"]
        
        MinuteSIDs --> MinuteCtables["OHLCV bcolz ctables"]
        DailySIDs --> DailyCtables["OHLCV bcolz ctables"]
    end

    subgraph "Marketplace Data"
        Marketplace --> DataSources["dataset_name/"]
        DataSources --> DataBundles["bcolz ctables"]
    end
```

Sources: [tests/data/test_minute_bars.py:95-103](tests/data/test_minute_bars.py), [catalyst/marketplace/marketplace.py:457-482](catalyst/marketplace/marketplace.py)

### Data Directory Structure

The data directory structure is organized hierarchically:

- Root data directory
  - `market_data/` - Exchange market data
    - `{exchange_name}/` - Data for a specific exchange
      - `minute/` - Minute frequency data
        - `{sid}/` - Data for a specific asset
          - Bcolz ctable files
      - `daily/` - Daily frequency data
        - `{sid}/` - Data for a specific asset
          - Bcolz ctable files
  - `marketplace/` - Data from the Enigma Marketplace
    - `{dataset_name}/` - Data for a specific dataset
      - Bcolz ctable files
    - `temp_bundles/` - Temporary storage for downloaded bundles
    - `addresses.json` - User Ethereum addresses for marketplace

Sources: [catalyst/marketplace/utils/path_utils.py:34-56](catalyst/marketplace/utils/path_utils.py), [catalyst/marketplace/utils/path_utils.py:69-87](catalyst/marketplace/utils/path_utils.py)

## Data Reading and Writing

Catalyst provides specialized classes for reading and writing data:

### Writers

- `BcolzExchangeBarWriter` - Writes OHLCV data to Bcolz files
  - Handles writing data for multiple assets
  - Manages time indexes and padding missing data
  - Supports incremental updates

### Readers

- `BcolzExchangeBarReader` - Reads OHLCV data from Bcolz files
  - Provides methods to get individual values or load arrays of data
  - Handles time indexing and lookups
  - Implements a common interface for data access

```mermaid
classDiagram
    class BcolzExchangeBarWriter {
        +write_sid(sid, data)
        +write_cols(sid, dts, cols)
        +pad(sid, date)
        +last_date_in_output_for_sid(sid)
    }
    
    class BcolzExchangeBarReader {
        +get_value(sid, dt, field)
        +load_raw_arrays(fields, start_dt, end_dt, sids)
        +sessions
        +last_available_dt
        +first_trading_day
    }
    
    class MinuteResampleSessionBarReader {
        +load_raw_arrays(fields, start_dt, end_dt, sids)
        +sessions
        +last_available_dt
        +first_trading_day
        +get_value(sid, dt, field)
    }
    
    MinuteResampleSessionBarReader --> BcolzExchangeBarReader: Uses
```

Sources: [tests/data/test_minute_bars.py:95-103](tests/data/test_minute_bars.py), [tests/data/test_resample.py:599-603](tests/data/test_resample.py)

## Data Ingestion

Catalyst provides two main methods for ingesting data:

### Exchange Data Ingestion

The `catalyst ingest-exchange` command downloads and processes historical market data from cryptocurrency exchanges. It:

1. Downloads raw market data from exchange APIs
2. Processes and converts the data into Bcolz format
3. Stores the data in the appropriate directory structure
4. Creates adjustment data if needed

### Marketplace Data Ingestion

The `catalyst marketplace ingest` command downloads and processes data from the Enigma Data Marketplace:

1. Verifies the user's subscription to the dataset
2. Downloads the dataset bundle from the marketplace server
3. Extracts and processes the bundle
4. Stores the data in the marketplace directory

```mermaid
sequenceDiagram
    participant User
    participant CLI as Catalyst CLI
    participant Marketplace as Marketplace Class
    participant Server as Auth Server
    participant Storage as Local Storage
    
    User->>CLI: catalyst marketplace ingest --dataset=name
    CLI->>Marketplace: marketplace.ingest(ds_name)
    Marketplace->>Marketplace: Verify subscription
    Marketplace->>Server: Request dataset (with signed headers)
    Server-->>Marketplace: Return dataset bundle
    Marketplace->>Storage: Extract bundle to temp folder
    Marketplace->>Storage: Process and merge bundle
    Marketplace-->>CLI: Ingest complete
    CLI-->>User: Dataset ready for use
```

Sources: [catalyst/marketplace/marketplace.py:483-600](catalyst/marketplace/marketplace.py), [catalyst/marketplace/utils/auth_utils.py:111-140](catalyst/marketplace/utils/auth_utils.py)

## Marketplace Integration

Catalyst integrates with the Enigma Data Marketplace, which allows users to subscribe to premium datasets and publish their own datasets.

### Subscribing to Datasets

The subscription process involves:

1. Listing available datasets
2. Choosing a dataset to subscribe to
3. Making a payment in ENG tokens
4. Receiving subscription confirmation

```mermaid
sequenceDiagram
    participant User
    participant CLI as Catalyst CLI
    participant Marketplace as Marketplace Class
    participant Ethereum as Ethereum Network
    participant Server as Auth Server
    
    User->>CLI: catalyst marketplace subscribe
    CLI->>Marketplace: marketplace.subscribe()
    Marketplace->>CLI: Show available datasets
    User->>CLI: Select dataset
    Marketplace->>Ethereum: Approve ENG token spending
    Marketplace->>User: Request transaction signature
    User->>Marketplace: Provide signature
    Marketplace->>Ethereum: Send signed transaction
    Ethereum-->>Marketplace: Confirm transaction
    Marketplace->>Ethereum: Subscribe to dataset
    Marketplace->>User: Request second transaction signature
    User->>Marketplace: Provide signature
    Marketplace->>Ethereum: Send signed transaction
    Ethereum-->>Marketplace: Confirm subscription
    Marketplace-->>CLI: Subscription complete
    CLI-->>User: Ready to ingest dataset
```

Sources: [catalyst/marketplace/marketplace.py:260-456](catalyst/marketplace/marketplace.py)

### Dataset Management

The marketplace provides functions for managing datasets:

- `list()` - List available datasets
- `subscribe()` - Subscribe to a dataset
- `ingest()` - Download and ingest a dataset
- `register()` - Register a new dataset
- `publish()` - Publish data to a dataset
- `clean()` - Remove local dataset data

Sources: [catalyst/marketplace/marketplace.py:234-259](catalyst/marketplace/marketplace.py), [catalyst/marketplace/marketplace.py:623-659](catalyst/marketplace/marketplace.py)

## Time Series Resampling

Catalyst supports resampling data between different frequencies, most commonly from minute to daily bars.

### Minute to Daily Aggregation

The `DailyHistoryAggregator` class handles resampling minute data to daily bars, following these aggregation rules:

- **Open**: First value of the day
- **High**: Maximum value of the day
- **Low**: Minimum value of the day
- **Close**: Last value of the day
- **Volume**: Sum of all values for the day

```mermaid
flowchart TD
    subgraph "Minute Data"
        Min1["8:30 - Open: 100, High: 100, Low: 100, Close: 100, Volume: 10"]
        Min2["8:31 - Open: 101, High: 105, Low: 99, Close: 102, Volume: 15"]
        Min3["8:32 - Open: 102, High: 107, Low: 102, Close: 105, Volume: 20"]
        MinN["... (more minute bars)"]
        MinLast["15:59 - Open: 110, High: 112, Low: 108, Close: 110, Volume: 12"]
    end
    
    Min1 --> Agg["DailyHistoryAggregator"]
    Min2 --> Agg
    Min3 --> Agg
    MinN --> Agg
    MinLast --> Agg
    
    Agg --> Daily["Daily Bar - Open: 100, High: 112, Low: 99, Close: 110, Volume: 1450"]
```

Sources: [tests/data/test_resample.py:312-326](tests/data/test_resample.py), [tests/data/test_resample.py:527-550](tests/data/test_resample.py)

### Session Frame Conversion

The `minute_frame_to_session_frame` function converts a DataFrame of minute data to daily sessions:

```python
# Example:
minute_data = DataFrame(...)  # Minute OHLCV data
daily_data = minute_frame_to_session_frame(minute_data, trading_calendar)
```

Sources: [tests/data/test_resample.py:548-564](tests/data/test_resample.py)

## Bundle Utilities

The bundle utilities module provides functions for working with data bundles:

### Merging Bundles

The `merge_bundles` function merges two Bcolz ctables:

1. Converts both ctables to DataFrames
2. Concatenates the DataFrames
3. Removes duplicate entries
4. Creates a new ctable from the merged DataFrame

### Data Frame Sanitization

The `sanitize_df` function processes DataFrames to ensure proper data types, particularly for date columns:

1. Samples rows from the DataFrame
2. Identifies columns that appear to contain date values
3. Converts those columns to datetime objects

Sources: [catalyst/marketplace/utils/bundle_utils.py:12-87](catalyst/marketplace/utils/bundle_utils.py)

## Error Handling

Catalyst provides specialized error classes for data management issues:

- `MarketplaceDatasetNotFound` - When a requested dataset isn't registered
- `MarketplaceNoAddressMatch` - When the user's address doesn't match the dataset owner
- `MarketplaceHTTPRequest` - When an HTTP request to the marketplace server fails
- `MarketplaceSubscriptionExpired` - When a dataset subscription has expired

Sources: [catalyst/marketplace/marketplace_errors.py:25-97](catalyst/marketplace/marketplace_errors.py)

## Authentication and Security

The marketplace uses Ethereum for authentication and payments:

### Key/Secret Generation

Users generate a key/secret pair by signing a message with their Ethereum private key. This pair is then used for API authentication.

### Signed Headers

API requests to the marketplace use HMAC signatures for authentication:

1. Create a signature using the secret and request data
2. Include the key, signature, and nonce in the request headers
3. The server verifies the signature before processing the request

Sources: [catalyst/marketplace/utils/auth_utils.py:16-140](catalyst/marketplace/utils/auth_utils.py)

## Summary

Catalyst's data management system provides a comprehensive approach to handling market data and other financial datasets. It supports:

- Efficient storage of large time series datasets
- Unified access to historical and real-time data
- Integration with the Enigma Data Marketplace
- Flexible data ingestion from multiple sources
- Secure authentication for marketplace interactions

This architecture enables trading algorithms to seamlessly access the data they need while providing users with options for accessing premium datasets through the marketplace.

---

# Page: Time Series Data Storage

# Time Series Data Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [catalyst/exchange/exchange_data_portal.py](catalyst/exchange/exchange_data_portal.py)
- [catalyst/exchange/utils/datetime_utils.py](catalyst/exchange/utils/datetime_utils.py)
- [catalyst/exchange/utils/exchange_utils.py](catalyst/exchange/utils/exchange_utils.py)
- [catalyst/support/ccxt_issue_1358.py](catalyst/support/ccxt_issue_1358.py)
- [catalyst/support/issue_227.py](catalyst/support/issue_227.py)
- [etc/requirements_blaze.txt](etc/requirements_blaze.txt)
- [tests/data/test_minute_bars.py](tests/data/test_minute_bars.py)
- [tests/data/test_resample.py](tests/data/test_resample.py)
- [tests/exchange/__init__.py](tests/exchange/__init__.py)
- [tests/exchange/base.py](tests/exchange/base.py)
- [tests/exchange/test_ccxt.py](tests/exchange/test_ccxt.py)
- [tests/exchange/test_exchange_utils.py](tests/exchange/test_exchange_utils.py)
- [tests/exchange/test_suites/__init__.py](tests/exchange/test_suites/__init__.py)
- [tests/exchange/test_suites/test_suite_bundle.py](tests/exchange/test_suites/test_suite_bundle.py)
- [tests/exchange/test_suites/test_suite_exchange.py](tests/exchange/test_suites/test_suite_exchange.py)

</details>



This document describes how Catalyst stores and manages time series data for cryptocurrency trading algorithms. It covers the storage formats, file organization, and key components for writing and reading market data. For information about integrating with external data sources, see [Data Marketplace Integration](#5.2).

## Overview

Catalyst stores time series market data (OHLCV - Open, High, Low, Close, Volume) primarily using Bcolz, a columnar data storage technology that provides efficient compression and fast read access. This data is crucial for both backtesting and live trading of algorithms. The system supports multiple exchanges, assets, and data frequencies.

```mermaid
flowchart TD
    subgraph "Data Ingestion"
        Ingest["catalyst ingest-exchange"]
        Download["Download Market Data"]
        ExchBundle["Exchange Bundle"]
    end

    subgraph "Storage"
        BcolzMinute["Minute Data (Bcolz)"]
        BcolzDaily["Daily Data (Bcolz)"]
        Meta["Metadata"]
    end

    subgraph "Data Access"
        DataPortal["DataPortalExchange"]
        Reader["BcolzExchangeBarReader"]
        History["history()"]
        Current["current()"]
    end

    Ingest --> Download
    Download --> ExchBundle
    ExchBundle --> BcolzMinute
    ExchBundle --> BcolzDaily
    ExchBundle --> Meta
    
    Reader --> BcolzMinute
    Reader --> BcolzDaily
    DataPortal --> Reader
    History --> DataPortal
    Current --> DataPortal
```

Sources: [catalyst/exchange/exchange_data_portal.py:1-176](), [catalyst/exchange/utils/exchange_utils.py:512-530]()

## Storage Technologies

### Bcolz

Bcolz is the primary storage format used for time series data in Catalyst. It provides:

1. Columnar storage - efficient for time series data
2. Data compression - reduces disk space requirements
3. Fast column-oriented access - ideal for time series queries
4. Append capability - allows updating datasets

The Bcolz files store OHLCV data in separate columns, making it efficient to retrieve specific fields (e.g., only closing prices) without loading unnecessary data.

### HDF5

For some update operations, Catalyst also supports HDF5 (Hierarchical Data Format) through classes like `H5MinuteBarUpdateWriter` and `H5MinuteBarUpdateReader`.

Sources: [tests/data/test_minute_bars.py:38-48]()

## File Organization

Time series data is organized hierarchically by exchange, frequency, and asset. This organization makes it efficient to retrieve data for specific exchanges and assets.

```mermaid
flowchart TD
    Root["Data Root"]
    Exchanges["exchanges/"]
    Exchange1["exchange_name/"]
    MinuteData["minute_data/"]
    DailyBundle["daily_bundle/"]
    MinuteBundle["minute_bundle/"]
    Assets1["assets/ (metadata)"]
    MinuteFiles["SID directories (00/00/000001.bcolz)"]
    DailyFiles["SID directories"]

    Root --> Exchanges
    Exchanges --> Exchange1
    Exchange1 --> MinuteData
    Exchange1 --> DailyBundle
    Exchange1 --> MinuteBundle
    Exchange1 --> Assets1
    MinuteData --> MinuteFiles
    DailyBundle --> DailyFiles
```

Each asset's data is stored in its own Bcolz container, with a directory structure that organizes assets by their SID (Security Identifier). For example, an asset with SID 1 would be stored at `minute_data/00/00/000001.bcolz`.

Sources: [catalyst/exchange/utils/exchange_utils.py:65-82](), [catalyst/exchange/utils/exchange_utils.py:512-530](), [tests/data/test_minute_bars.py:483-502]()

## Data Storage Components

### Data Writers

The key components for writing time series data:

| Component | Purpose |
|-----------|---------|
| `BcolzExchangeBarWriter` | Writes OHLCV data to Bcolz files for a specific exchange |
| `H5MinuteBarUpdateWriter` | Provides update capabilities for minute data using HDF5 |

The `BcolzExchangeBarWriter` class handles:
- Writing data for a specific asset (SID)
- Ensuring no data overlap
- Appending new data
- Managing metadata

```mermaid
sequenceDiagram
    participant ExBundle as ExchangeBundle
    participant Writer as BcolzExchangeBarWriter
    participant Storage as Bcolz Files
    
    ExBundle->>Writer: write_sid(sid, data)
    Writer->>Writer: Check for overlap
    Writer->>Writer: Prepare data
    Writer->>Storage: Write OHLCV columns
    Writer->>Storage: Update metadata
    
    ExBundle->>Writer: open(folder, end_session)
    Writer->>Storage: Prepare for append
```

Sources: [tests/data/test_minute_bars.py:95-102](), [tests/data/test_minute_bars.py:183-207]()

### Data Readers

The key components for reading time series data:

| Component | Purpose |
|-----------|---------|
| `BcolzExchangeBarReader` | Reads OHLCV data from Bcolz files for a specific exchange |
| `H5MinuteBarUpdateReader` | Reads minute data from HDF5 files |

The `BcolzExchangeBarReader` class provides methods to:
- Get values for a specific asset, timestamp, and field
- Load raw arrays for a date range
- Access metadata about the stored data

Sources: [tests/data/test_minute_bars.py:102-103](), [tests/data/test_minute_bars.py:124-143]()

## Data Access Patterns

### DataPortalExchange

The `DataPortalExchange` classes provide a high-level interface for accessing time series data:

```mermaid
classDiagram
    DataPortal <|-- DataPortalExchangeBase
    DataPortalExchangeBase <|-- DataPortalExchangeLive
    DataPortalExchangeBase <|-- DataPortalExchangeBacktest
    
    class DataPortalExchangeBase {
        +get_history_window()
        +get_spot_value()
        +get_adjusted_value()
    }
    
    class DataPortalExchangeLive {
        +exchanges
        +get_exchange_history_window()
        +get_exchange_spot_value()
    }
    
    class DataPortalExchangeBacktest {
        +exchange_names
        +exchange_bundles
        +get_exchange_history_window()
        +get_exchange_spot_value()
    }
```

Sources: [catalyst/exchange/exchange_data_portal.py:22-245]()

### History Window Retrieval

To get historical data, the system follows this process:

```mermaid
flowchart TD
    GetHistory["get_history_window()"]
    GroupAssets["Group assets by exchange"]
    CheckMultipleExchanges{"Multiple exchanges?"}
    GetExchangeHistory["get_exchange_history_window()"]
    CombineResults["Combine results"]

    GetHistory --> GroupAssets
    GroupAssets --> CheckMultipleExchanges
    CheckMultipleExchanges -->|Yes| GetExchangeHistory
    CheckMultipleExchanges -->|No| GetExchangeHistory
    GetExchangeHistory --> CombineResults
```

For backtesting, `get_exchange_history_window()` loads data from Bcolz files, while for live trading, it requests data directly from exchanges.

Sources: [catalyst/exchange/exchange_data_portal.py:32-97](), [catalyst/exchange/exchange_data_portal.py:183-221](), [catalyst/exchange/exchange_data_portal.py:268-332]()

### Spot Value Retrieval

Spot values (latest data point for a specific field) are retrieved through a similar process:

```mermaid
flowchart TD
    GetSpot["get_spot_value()"]
    GroupAssets["Group assets by exchange"]
    CheckMultipleExchanges{"Multiple exchanges?"}
    GetExchangeSpot["get_exchange_spot_value()"]
    CombineResults["Combine results"]

    GetSpot --> GroupAssets
    GroupAssets --> CheckMultipleExchanges
    CheckMultipleExchanges -->|Yes| GetExchangeSpot
    CheckMultipleExchanges -->|No| GetExchangeSpot
    GetExchangeSpot --> CombineResults
```

Sources: [catalyst/exchange/exchange_data_portal.py:111-166](), [catalyst/exchange/exchange_data_portal.py:223-245](), [catalyst/exchange/exchange_data_portal.py:334-392]()

## Data Ingestion and Management

### Exchange Bundle

The `ExchangeBundle` class handles downloading and preparing data for storage:

```mermaid
flowchart TD
    IngestCmd["catalyst ingest-exchange"]
    ExchBundle["ExchangeBundle"]
    DownloadData["Download data from exchange"]
    PrepareData["Prepare data"]
    Writer["BcolzExchangeBarWriter"]
    BcolzFiles["Bcolz files"]

    IngestCmd --> ExchBundle
    ExchBundle --> DownloadData
    DownloadData --> PrepareData
    PrepareData --> Writer
    Writer --> BcolzFiles
```

The bundle handles the complexity of downloading data for multiple assets and time ranges, then passes it to the writer for storage.

Sources: [catalyst/exchange/exchange_data_portal.py:248-254]()

### Data Preprocessing

Before storage, time series data may undergo several preprocessing steps:

1. **Resampling** - Converting between frequencies (e.g., minute to daily)
2. **Forward Fill** - Handling missing data by filling with the last available value
3. **Data Validation** - Ensuring data meets expected formats and ranges

```python
# Example of forward filling missing data
def forward_fill_df_if_needed(df, periods):
    df = df.reindex(periods)
    # volume should always be 0 (if there were no trades in this interval)
    df['volume'] = df['volume'].fillna(0.0)
    # ie pull the last close into this close
    df['close'] = df.fillna(method='pad')
    # now copy the close that was pulled down from the last timestep
    # into this row, across into o/h/l
    df['open'] = df['open'].fillna(df['close'])
    df['low'] = df['low'].fillna(df['close'])
    df['high'] = df['high'].fillna(df['close'])
    return df
```

Sources: [catalyst/exchange/utils/exchange_utils.py:770-781](), [tests/exchange/test_exchange_utils.py:71-175]()

## Frequency Management

Catalyst supports various time frequencies for data storage and access, with minute and daily being the primary frequencies.

```python
def get_frequency(freq, data_frequency=None, supported_freqs=['D', 'H', 'T']):
    """
    Takes an arbitrary candle size (e.g. 15T) and converts to the lowest
    common denominator supported by the data bundles (e.g. 1T).
    """
```

The system can:
1. Parse frequency strings like "1T" (1-minute), "1H" (1-hour), or "1D" (1-day)
2. Convert between different frequencies
3. Resample data from one frequency to another

Sources: [catalyst/exchange/utils/datetime_utils.py:252-324]()

## Time Range Calculations

The system provides utilities for calculating time ranges and periods:

```python
def get_start_dt(end_dt, bar_count, data_frequency, include_first=True):
    """
    The start date based on specified end date and data frequency.
    """
```

These utilities help determine which data to load for a specific request, considering the requested time range and frequency.

Sources: [catalyst/exchange/utils/datetime_utils.py:139-165]()

## Testing and Validation

Catalyst includes extensive tests for time series data storage:

1. **Unit tests** - Testing individual components like the reader and writer
2. **Integration tests** - Testing the entire data flow from ingestion to access
3. **Comparison tests** - Comparing stored data with exchange data to ensure accuracy

```python
def test_write_one_ohlcv(self):
    minute = self.market_opens[self.test_calendar_start]
    sid = 1
    data = DataFrame(
        data={
            'open': [10.0],
            'high': [20.0],
            'low': [30.0],
            'close': [40.0],
            'volume': [50.0]
        },
        index=[minute])
    self.writer.write_sid(sid, data)

    open_price = self.reader.get_value(sid, minute, 'open')
    self.assertEquals(10.0, open_price)
    # Other assertions follow...
```

Sources: [tests/data/test_minute_bars.py:104-143](), [tests/exchange/test_suites/test_suite_bundle.py:89-127]()

## Handling Edge Cases

The time series storage system is designed to handle various edge cases:

1. **Missing data** - Using forward filling or other imputation methods
2. **Overlapping data** - Preventing duplicate data with overlap checks
3. **Partial candles** - Handling incomplete time periods
4. **Data gaps** - Managing periods with no trading activity

Sources: [tests/data/test_minute_bars.py:377-392](), [tests/data/test_minute_bars.py:572-628]()

## Summary

Catalyst's time series data storage system provides a robust foundation for accessing and analyzing market data for cryptocurrency trading. It uses Bcolz as the primary storage technology, with a well-organized file structure and efficient access patterns. The system supports various frequencies and handles edge cases gracefully, making it suitable for both backtesting and live trading scenarios.

Sources: [catalyst/exchange/exchange_data_portal.py:1-392](), [catalyst/exchange/utils/exchange_utils.py:512-530](), [tests/data/test_minute_bars.py:38-1110]()

---

# Page: Data Marketplace Integration

# Data Marketplace Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [catalyst/constants.py](catalyst/constants.py)
- [catalyst/marketplace/marketplace.py](catalyst/marketplace/marketplace.py)
- [catalyst/marketplace/marketplace_errors.py](catalyst/marketplace/marketplace_errors.py)
- [catalyst/marketplace/utils/__init__.py](catalyst/marketplace/utils/__init__.py)
- [catalyst/marketplace/utils/auth_utils.py](catalyst/marketplace/utils/auth_utils.py)
- [catalyst/marketplace/utils/bundle_utils.py](catalyst/marketplace/utils/bundle_utils.py)
- [catalyst/marketplace/utils/eth_utils.py](catalyst/marketplace/utils/eth_utils.py)
- [catalyst/marketplace/utils/path_utils.py](catalyst/marketplace/utils/path_utils.py)
- [tests/marketplace/__init__.py](tests/marketplace/__init__.py)
- [tests/marketplace/test_marketplace.py](tests/marketplace/test_marketplace.py)

</details>



This page documents the Enigma Data Marketplace integration in Catalyst, which allows users to access and share cryptocurrency-related datasets. The marketplace operates using Ethereum blockchain technology and the Enigma (ENG) token for payments. For information about general data storage mechanisms in Catalyst, see [Time Series Data Storage](#5.1).

## Architecture Overview

The Data Marketplace is built around several key components that work together to provide dataset access and management capabilities.

### Data Marketplace System Architecture

```mermaid
graph TD
    subgraph "Client Side"
        CLI["CLI Command"] -->|calls| Marketplace["Marketplace Class"]
        Marketplace -->|reads/writes| LocalStorage["Local Dataset Storage"]
        LocalStorage --> DataPortal["DataPortal"]
    end
    
    subgraph "Blockchain Integration"
        Marketplace -->|calls| Web3["Web3 Client"]
        Web3 -->|interacts with| MktContract["Marketplace Smart Contract"]
        Web3 -->|interacts with| EngContract["Enigma Token Contract"]
        MktContract --> Ethereum["Ethereum Blockchain"]
        EngContract --> Ethereum
    end
    
    subgraph "Authentication & Delivery"
        Marketplace -->|authenticated requests| AuthServer["Authentication Server"]
        AuthServer -->|delivers| DataBundles["Dataset Bundles"]
        DataBundles -->|processed by| Marketplace
    end
    
    DataPortal -->|used by| Algorithm["Trading Algorithm"]
```

Sources: [catalyst/marketplace/marketplace.py:47-136](), [catalyst/constants.py:25-35]()

### Code Component Relationships

```mermaid
graph TD
    subgraph "User Interface"
        CLI["catalyst marketplace commands"]
    end
    
    subgraph "Core Classes"
        MarketplaceClass["Marketplace Class"]
        AuthUtils["auth_utils.py functions"]
        PathUtils["path_utils.py functions"]
        BundleUtils["bundle_utils.py functions"]
        EthUtils["eth_utils.py functions"]
    end
    
    subgraph "Storage"
        BcolzStorage["Bcolz Tables"]
    end
    
    subgraph "External Services"
        Web3["Web3.py Library"]
        ContractsABI["Smart Contract ABIs"]
        AuthServer["AUTH_SERVER (data.enigma.co)"]
    end
    
    CLI -->|uses| MarketplaceClass
    MarketplaceClass -->|authenticates with| AuthUtils
    MarketplaceClass -->|manages paths with| PathUtils
    MarketplaceClass -->|processes data with| BundleUtils
    MarketplaceClass -->|ethereum utils| EthUtils
    
    MarketplaceClass -->|stores data in| BcolzStorage
    MarketplaceClass -->|connects to| Web3
    Web3 -->|uses| ContractsABI
    MarketplaceClass -->|requests from| AuthServer
```

Sources: [catalyst/marketplace/marketplace.py:47-136](), [catalyst/marketplace/utils/auth_utils.py](), [catalyst/marketplace/utils/path_utils.py](), [catalyst/marketplace/utils/bundle_utils.py](), [catalyst/marketplace/utils/eth_utils.py]()

## User Workflows

The Data Marketplace provides multiple workflows for both dataset consumers and providers. The following sections outline the primary user interactions.

### Dataset Subscription Workflow

```mermaid
sequenceDiagram
    participant User
    participant Marketplace
    participant Contract as Marketplace Contract
    participant Token as Enigma Token Contract
    participant Auth as Authentication Server
    
    User->>Marketplace: marketplace.subscribe('dataset')
    Marketplace->>Contract: getDataProviderInfo()
    Contract-->>Marketplace: Dataset info (price, status)
    
    Marketplace->>Token: Check ENG balance
    Token-->>Marketplace: Balance confirmation
    
    Marketplace->>User: Confirm subscription (price)
    User->>Marketplace: Confirm payment
    
    Marketplace->>Token: approve(address, amount)
    Note over Marketplace,Token: First transaction (approve token spend)
    Token-->>Marketplace: Approval confirmation
    
    Marketplace->>Contract: subscribe(dataset)
    Note over Marketplace,Contract: Second transaction (subscribe)
    Contract-->>Marketplace: Subscription confirmation
    Marketplace-->>User: Subscription success
```

Sources: [catalyst/marketplace/marketplace.py:260-455]()

### Dataset Ingestion Workflow

```mermaid
sequenceDiagram
    participant User
    participant Marketplace
    participant Contract as Marketplace Contract
    participant Auth as Authentication Server
    participant Storage as Local Storage
    
    User->>Marketplace: marketplace.ingest('dataset')
    Marketplace->>Contract: getDataProviderInfo()
    Contract-->>Marketplace: Dataset info
    
    Marketplace->>Contract: checkAddressSubscription()
    Contract-->>Marketplace: Subscription status
    
    alt Subscription Valid
        Marketplace->>Auth: Authenticated request for data
        Auth-->>Marketplace: Data bundle (multipart response)
        
        loop For each bundle part
            Marketplace->>Storage: process_temp_bundle()
            Storage-->>Marketplace: Storage confirmation
        end
        
        Marketplace-->>User: Ingestion success
    else Subscription Invalid
        Marketplace-->>User: Subscription expired/invalid
    end
```

Sources: [catalyst/marketplace/marketplace.py:483-599](), [catalyst/marketplace/marketplace.py:457-481]()

## Core Components

### Authentication System

The marketplace implements a secure authentication system that verifies users through Ethereum wallet signatures and manages API access through key/secret pairs.

Authentication process:
1. User signs a nonce with their Ethereum wallet
2. The signature is verified by the authentication server
3. The server issues a key/secret pair for future requests
4. Subsequent requests are authenticated using HMAC signatures

Key functions:
- `get_key_secret`: Obtains key/secret from server using wallet signature
- `get_signed_headers`: Creates authenticated request headers

Sources: [catalyst/marketplace/utils/auth_utils.py:16-108](), [catalyst/marketplace/utils/auth_utils.py:111-140]()

### Subscription Management

Subscriptions are managed through Ethereum smart contracts. Each subscription:
- Links an Ethereum address to a dataset
- Has a defined start and end date (typically one month)
- Requires payment in ENG tokens
- Is verified before data access is granted

The subscription process involves two Ethereum transactions:
1. Approving the marketplace contract to transfer ENG tokens
2. Executing the actual subscription

Sources: [catalyst/marketplace/marketplace.py:260-455]()

### Data Storage

The marketplace stores ingested datasets in Bcolz format, which provides efficient columnar storage with compression.

| Component | Description |
|---------|-------------|
| `get_data_source_folder` | Gets the storage location for a dataset |
| `extract_bundle` | Extracts downloaded dataset bundles |
| `process_temp_bundle` | Processes and merges dataset chunks |
| `bcolz.ctable` | The underlying storage format for datasets |

Datasets are organized by name in the Catalyst data directory and can be accessed as pandas DataFrames.

Sources: [catalyst/marketplace/utils/path_utils.py:34-56](), [catalyst/marketplace/utils/path_utils.py:90-107](), [catalyst/marketplace/marketplace.py:457-481]()

### Data Publication

Data providers can publish datasets to the marketplace using the following workflow:

1. Register the dataset on the blockchain with a price
2. Prepare CSV data files
3. Publish the files to the authentication server
4. Withdraw earnings when users subscribe

Publication requires ownership of the dataset registration on the blockchain.

Sources: [catalyst/marketplace/marketplace.py:691-805](), [catalyst/marketplace/marketplace.py:807-865]()

## Integration with Catalyst Framework

The Data Marketplace integrates with the broader Catalyst framework by providing datasets that can be consumed by trading algorithms.

### Accessing Marketplace Data in Algorithms

Once ingested, marketplace data can be accessed using the `get_dataset` method:

```python
from catalyst.marketplace.marketplace import Marketplace

def initialize(context):
    marketplace = Marketplace()
    # Load dataset between specific dates
    data = marketplace.get_dataset('marketcap', 
                                  start=pd.Timestamp('2017-01-01'), 
                                  end=pd.Timestamp('2017-12-31'))
    # Use data in algorithm
    context.marketcap_data = data
```

The dataset is returned as a pandas DataFrame with a MultiIndex of `('date', 'symbol')`, making it easy to integrate with trading strategies.

Sources: [catalyst/marketplace/marketplace.py:601-621]()

## Command Line Interface

The marketplace is primarily accessed through the Catalyst command line interface with the following commands:

| Command | Description |
|---------|-------------|
| `catalyst marketplace list` | List available datasets |
| `catalyst marketplace subscribe --dataset=X` | Subscribe to dataset X |
| `catalyst marketplace ingest --dataset=X` | Download and process dataset X |
| `catalyst marketplace publish --dataset=X --datadir=path` | Publish dataset X from path |
| `catalyst marketplace register` | Register a new dataset |
| `catalyst marketplace clean --dataset=X` | Remove dataset X |
| `catalyst marketplace withdraw --dataset=X` | Withdraw earnings from dataset X |

Sources: [catalyst/marketplace/marketplace.py:162-259](), [catalyst/marketplace/marketplace.py:260-455](), [catalyst/marketplace/marketplace.py:483-599](), [catalyst/marketplace/marketplace.py:807-865](), [catalyst/marketplace/marketplace.py:691-805](), [catalyst/marketplace/marketplace.py:623-649](), [catalyst/marketplace/marketplace.py:912-989]()

## Ethereum Integration

The marketplace uses Web3.py to interact with Ethereum smart contracts:

1. **Marketplace Contract** - Manages dataset registrations and subscriptions
   - Located at the address defined in `MARKETPLACE_CONTRACT`
   - ABI defined in `MARKETPLACE_CONTRACT_ABI`

2. **Enigma Token Contract** - Handles ENG token transfers
   - Located at the address defined in `ENIGMA_CONTRACT`
   - ABI defined in `ENIGMA_CONTRACT_ABI`

Key Ethereum utilities:
- `from_grains`: Converts from token base units to ENG
- `to_grains`: Converts from ENG to token base units
- `bin_hex`: Converts binary to hexadecimal string

Sources: [catalyst/constants.py:27-43](), [catalyst/marketplace/utils/eth_utils.py:37-82]()

## Error Handling

The marketplace includes specialized error classes to handle various failure scenarios:

| Error Class | Description |
|---------|-------------|
| `MarketplaceDatasetNotFound` | The requested dataset is not registered |
| `MarketplaceNoAddressMatch` | The user's address doesn't match the dataset owner |
| `MarketplaceHTTPRequest` | Error communicating with the authentication server |
| `MarketplaceSubscriptionExpired` | The user's subscription has expired |
| `MarketplaceWalletNotSupported` | The specified wallet type is not supported |
| `MarketplaceRequiresPython3` | Python 3 is required for marketplace functionality |

The error handling system provides clear error messages and guidance for resolving issues.

Sources: [catalyst/marketplace/marketplace_errors.py:7-97]()

## Data Formats and Standards

Datasets in the marketplace follow these standards:

1. Data is provided in CSV format during publication
2. Required columns include `date` and `symbol`
3. Date formats follow ISO 8601 (`YYYY-MM-DD` or `YYYY-MM-DD HH:MM:SS`)
4. Datasets are stored internally in Bcolz columnar format
5. Data is accessed as pandas DataFrames with a MultiIndex of `('date', 'symbol')`

Sources: [catalyst/marketplace/marketplace.py:601-621](), [catalyst/marketplace/utils/bundle_utils.py:12-43]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [catalyst/__main__.py](catalyst/__main__.py)
- [catalyst/examples/running_catalyst_in_jupyter_notebook.ipynb](catalyst/examples/running_catalyst_in_jupyter_notebook.ipynb)
- [catalyst/exchange/live_graph_clock.py](catalyst/exchange/live_graph_clock.py)
- [catalyst/exchange/simple_clock.py](catalyst/exchange/simple_clock.py)
- [catalyst/exchange/utils/live_chart_utils.py](catalyst/exchange/utils/live_chart_utils.py)
- [catalyst/exchange/utils/serialization_utils.py](catalyst/exchange/utils/serialization_utils.py)
- [catalyst/utils/cli.py](catalyst/utils/cli.py)
- [catalyst/utils/run_algo.py](catalyst/utils/run_algo.py)
- [docs/source/beginner-tutorial.rst](docs/source/beginner-tutorial.rst)
- [docs/source/development-guidelines.rst](docs/source/development-guidelines.rst)
- [docs/source/example-algos.rst](docs/source/example-algos.rst)
- [docs/source/features.rst](docs/source/features.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intervals.rst](docs/source/intervals.rst)
- [docs/source/live-trading.rst](docs/source/live-trading.rst)
- [docs/source/utilities.rst](docs/source/utilities.rst)
- [docs/source/videos.rst](docs/source/videos.rst)

</details>



This document describes the various interfaces through which users can interact with the Catalyst algorithmic trading platform. Catalyst provides multiple interfaces to accommodate different workflow preferences, from command-line operations to interactive programming environments. For information about the underlying trading algorithm framework, see [Core Architecture](#2) and [Trading Algorithm Framework](#2.1).

## Overview of User Interfaces

Catalyst offers three primary interfaces for users to interact with the platform:

1. Command Line Interface (CLI) - For running algorithms from the terminal
2. Python API - For programmatic interaction and integration with other Python code
3. Jupyter Notebook Integration - For interactive development and analysis

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        PythonAPI["Python API"]
        Jupyter["Jupyter Notebook\nIntegration"]
    end

    subgraph "User Code"
        UserAlgo["User Algorithm\n(initialize/handle_data)"]
    end

    subgraph "Core Framework"
        TradingAlgo["TradingAlgorithm"]
        RunAlgo["_run() / run_algorithm()"]
    end

    CLI -->|"catalyst run"| RunAlgo
    PythonAPI -->|"run_algorithm()"| RunAlgo
    Jupyter -->|"%%catalyst magic"| RunAlgo
    
    UserAlgo --> CLI
    UserAlgo --> PythonAPI
    UserAlgo --> Jupyter
    
    RunAlgo --> TradingAlgo
```

Sources: [catalyst/__main__.py:1-186](), [catalyst/utils/run_algo.py:75-644](), [docs/source/beginner-tutorial.rst:1-154]()

## Command Line Interface (CLI)

The Catalyst CLI provides command-line access to all major Catalyst functions, including backtesting, live trading, data ingestion, and maintenance operations.

### CLI Structure

The CLI is built using the Click library and is organized into a hierarchical command structure:

```mermaid
graph TD
    Main["catalyst"]
    Run["run\nBacktest an algorithm"]
    Live["live\nRun live trading"]
    RemoteRun["remote-run\nBacktest on cloud"]
    RemoteStatus["remote-status\nGet status of remote backtest"]
    IngestExchange["ingest-exchange\nDownload exchange data"]
    CleanAlgo["clean-algo\nClean algorithm state"]
    CleanExchange["clean-exchange\nClean exchange data"]
    Ingest["ingest\nIngest data bundle"]
    Clean["clean\nClean bundles"]
    Bundles["bundles\nList available bundles"]
    Marketplace["marketplace\nAccess data marketplace"]

    Main --> Run
    Main --> Live
    Main --> RemoteRun
    Main --> RemoteStatus
    Main --> IngestExchange
    Main --> CleanAlgo
    Main --> CleanExchange
    Main --> Ingest
    Main --> Clean
    Main --> Bundles
    Main --> Marketplace

    subgraph "Marketplace Commands"
        Marketplace --> MPList["ls\nList datasets"]
        Marketplace --> MPSubscribe["subscribe\nSubscribe to dataset"]
        Marketplace --> MPIngest["ingest\nIngest dataset"]
        Marketplace --> MPClean["clean\nRemove dataset"]
        Marketplace --> MPRegister["register\nRegister new dataset"]
        Marketplace --> MPWithdraw["withdraw\nWithdraw funds"]
        Marketplace --> MPPublish["publish\nPublish data"]
    end
```

Sources: [catalyst/__main__.py:27-1183]()

### Key Commands

#### Running a Backtest

```bash
catalyst run -f algo_file.py -x exchange_name -s start_date -e end_date -c quote_currency --capital-base amount
```

Important parameters:
- `-f/--algofile`: Path to algorithm file
- `-x/--exchange-name`: Name of the exchange (e.g., bitfinex, poloniex)
- `-s/--start` and `-e/--end`: Start and end dates for backtesting
- `-c/--quote-currency`: The base currency for calculations
- `--capital-base`: Starting capital for the simulation
- `-o/--output`: Output file for performance data

Sources: [catalyst/__main__.py:114-304](), [docs/source/beginner-tutorial.rst:217-267]()

#### Live Trading

```bash
catalyst live -f algo_file.py -x exchange_name -c quote_currency --capital-base amount
```

Additional parameters for live trading:
- `-n/--algo-namespace`: Label for the algorithm (required for live trading)
- `--simulate-orders/--no-simulate-orders`: Enable/disable paper trading
- `--live-graph/--no-live-graph`: Display live performance graph
- `--auth-aliases`: Specify custom authentication file names

Sources: [catalyst/__main__.py:340-518](), [docs/source/live-trading.rst:142-186]()

#### Data Management

```bash
catalyst ingest-exchange -x exchange_name -i symbol -f data_frequency
```

Data management parameters:
- `-x/--exchange-name`: Exchange to ingest data from
- `-i/--include-symbols`: Symbols to ingest
- `-f/--data-frequency`: Data frequency (daily, minute)
- `-s/--start` and `-e/--end`: Date range for ingestion

Sources: [catalyst/__main__.py:765-859](), [docs/source/beginner-tutorial.rst:91-146]()

### Common Patterns

The CLI is designed for running complete workflows from data ingestion to algorithm execution. A typical workflow might look like:

1. Ingest required data:
   ```bash
   catalyst ingest-exchange -x bitfinex -i btc_usd
   ```

2. Run a backtest:
   ```bash
   catalyst run -f my_algo.py -x bitfinex -s 2017-1-1 -e 2017-12-31 -c usd --capital-base 10000
   ```

3. Clean up when done:
   ```bash
   catalyst clean-exchange -x bitfinex
   ```

Sources: [docs/source/beginner-tutorial.rst:155-265](), [catalyst/__main__.py:861-905]()

## Python API

For programmatic interaction with Catalyst, the platform provides a Python API centered around the `run_algorithm()` function. This allows for executing trading algorithms from within Python scripts or applications.

### Key API Functions

#### Running an Algorithm

```python
from catalyst.utils.run_algo import run_algorithm

result = run_algorithm(
    initialize=initialize_function,
    handle_data=handle_data_function,
    before_trading_start=before_trading_start_function,
    analyze=analyze_function,
    start=start_date,
    end=end_date,
    capital_base=10000,
    exchange_name='bitfinex',
    quote_currency='usd',
    data_frequency='daily',
    live=False,  # Set to True for live trading
    simulate_orders=True,  # Paper trading when live=True
    # Many other parameters available
)
```

The `run_algorithm()` function accepts the following key parameters:
- Trading logic functions: `initialize`, `handle_data`, `before_trading_start`, `analyze`
- Simulation parameters: `start`, `end`, `capital_base`
- Exchange configuration: `exchange_name`, `quote_currency`
- Execution mode: `live`, `simulate_orders`

Sources: [catalyst/utils/run_algo.py:425-644](), [docs/source/beginner-tutorial.rst:582-606]()

### Integration Patterns

The Python API enables integration with broader Python applications and data processing pipelines. A common pattern is:

1. Define trading algorithm functions (initialize, handle_data, etc.)
2. Set up configuration parameters
3. Call run_algorithm() with these parameters
4. Process the returned performance DataFrame

Example:
```python
import pandas as pd
from catalyst.api import order, record, symbol
from catalyst.utils.run_algo import run_algorithm

def initialize(context):
    context.asset = symbol('btc_usd')

def handle_data(context, data):
    order(context.asset, 1)
    record(btc=data.current(context.asset, 'price'))

def analyze(context, results):
    # Analyze and visualize results
    print(results.head())

# Run the algorithm
results = run_algorithm(
    initialize=initialize,
    handle_data=handle_data,
    analyze=analyze,
    start=pd.Timestamp('2017-1-1', tz='UTC'),
    end=pd.Timestamp('2017-12-31', tz='UTC'),
    exchange_name='bitfinex',
    quote_currency='usd',
    capital_base=10000
)
```

Sources: [catalyst/utils/run_algo.py:425-644](), [docs/source/utilities.rst:55-97]()

## Jupyter Notebook Integration

Catalyst integrates with Jupyter Notebooks via IPython magic commands, offering an interactive environment for developing and testing trading strategies.

### Setup and Configuration

To use Catalyst in a Jupyter Notebook:

1. Import the Catalyst extension:
   ```python
   %load_ext catalyst
   ```

2. Use the `%%catalyst` magic command to run Catalyst code in a cell:
   ```python
   %%catalyst --start 2017-1-1 --end 2017-12-31 -x bitfinex -c usd --capital-base 10000
   
   def initialize(context):
       context.asset = symbol('btc_usd')
   
   def handle_data(context, data):
       # Your strategy logic here
       pass
   ```

Sources: [catalyst/__main__.py:307-339](), [catalyst/examples/running_catalyst_in_jupyter_notebook.ipynb:1-50](), [docs/source/beginner-tutorial.rst:656-690]()

### Magic Command Options

The `%%catalyst` magic supports the same options as the CLI's `run` command:

- `--start` and `--end`: Simulation period
- `-x/--exchange-name`: Exchange to use
- `-c/--quote-currency`: Quote currency
- `--capital-base`: Starting capital
- `--data-frequency`: Data frequency (daily, minute)

Sources: [catalyst/__main__.py:307-339](), [docs/source/beginner-tutorial.rst:656-690]()

### Interactive Visualization

The Jupyter integration enables interactive visualization of algorithm results. Common patterns include:

1. Use matplotlib for visualization within analyze():
   ```python
   def analyze(context, perf):
       import matplotlib.pyplot as plt
       
       fig, axes = plt.subplots(2, 1, figsize=(12, 8))
       perf.portfolio_value.plot(ax=axes[0])
       axes[0].set_ylabel('Portfolio Value')
       perf.btc.plot(ax=axes[1])
       axes[1].set_ylabel('BTC Price')
       plt.show()
   ```

2. Use `%matplotlib inline` to display plots directly in the notebook:
   ```python
   %matplotlib inline
   ```

Sources: [docs/source/beginner-tutorial.rst:507-517](), [catalyst/examples/running_catalyst_in_jupyter_notebook.ipynb:15-35]()

## Live Trading Visualization

For live trading, Catalyst provides visualization tools to monitor algorithm performance in real-time.

### Live Graph System

```mermaid
graph TD
    subgraph "Live Trading Interface"
        LiveTrade["catalyst live command\nor run_algorithm(live=True)"]
        LiveGraph["Live Graph\n(--live-graph flag)"]
    end
    
    subgraph "Graph Components"
        PerfGraph["Performance Graph"]
        ExposureGraph["Exposure Graph"]
        CustomSignals["Custom Signals Graph"]
    end
    
    subgraph "Implementation"
        LiveGraphClock["LiveGraphClock"]
        SimpleClock["SimpleClock"]
        ChartUtils["live_chart_utils"]
    end
    
    LiveTrade --> |"live_graph=True"| LiveGraph
    LiveGraph --> PerfGraph
    LiveGraph --> ExposureGraph
    LiveGraph --> CustomSignals
    
    LiveGraph --> LiveGraphClock
    LiveTrade --> |"live_graph=False"| SimpleClock
    
    LiveGraphClock --> ChartUtils
    PerfGraph --> ChartUtils
    ExposureGraph --> ChartUtils
    CustomSignals --> ChartUtils
```

Sources: [catalyst/exchange/live_graph_clock.py:1-97](), [catalyst/exchange/simple_clock.py:1-81](), [catalyst/exchange/utils/live_chart_utils.py:1-132]()

### Enabling Live Graphs

Live graphs can be enabled through:

1. CLI: Use the `--live-graph` flag:
   ```bash
   catalyst live -f my_algo.py -x bitfinex -c usd --capital-base 10000 -n my_algo --live-graph
   ```

2. Python API: Set the `live_graph` parameter to `True`:
   ```python
   run_algorithm(
       # Other parameters...
       live=True,
       live_graph=True
   )
   ```

Sources: [catalyst/__main__.py:418-424](), [catalyst/utils/run_algo.py:522-526]()

### Graph Components

The live visualization system provides three main types of graphs:

1. **Performance Graph**: Shows the algorithm's P&L over time
2. **Exposure Graph**: Displays the portfolio exposure to different assets
3. **Custom Signals**: Visualizes user-defined signals recorded via the `record()` function

Users can record custom values in `handle_data()` that will appear in the live graph:

```python
def handle_data(context, data):
    # Record custom values for live graph
    record(
        price=data.current(context.asset, 'price'),
        moving_average=calculate_ma(context, data),
        signal_line=calculate_signal(context, data)
    )
```

Sources: [catalyst/exchange/utils/live_chart_utils.py:45-132](), [docs/source/beginner-tutorial.rst:80-87]()

### Implementation Details

The live graph system uses:

1. **LiveGraphClock**: A custom clock that integrates with matplotlib to display interactive charts while still executing the trading algorithm
2. **Chart Utilities**: Functions that format and draw the performance, exposure, and custom signal charts
3. **Matplotlib Integration**: Uses matplotlib's interactive mode to update charts in real-time

The system works by:
1. Running the algorithm using the LiveGraphClock instead of SimpleClock when live_graph=True
2. After each algorithm step, updating the charts with new performance data
3. Using matplotlib's pause() function to allow UI interaction while running the algorithm

Sources: [catalyst/exchange/live_graph_clock.py:16-97](), [catalyst/exchange/utils/live_chart_utils.py:10-132]()

## Interface Comparison

| Feature | Command Line Interface | Python API | Jupyter Notebook |
|---------|------------------------|------------|------------------|
| **Primary Use Case** | Quick execution from terminal | Integration with Python code | Interactive development |
| **Entry Point** | `catalyst` command | `run_algorithm()` function | `%%catalyst` magic |
| **Configuration** | Command line arguments | Function parameters | Magic command arguments |
| **Visualization** | Output file or live graph | Custom in analyze() | Interactive in notebook |
| **Execution Flow** | Linear, terminal-based | Programmatic, returns results | Interactive, cell-based |
| **Data Access** | Via catalyst commands | Via Python functions | Via magic commands |
| **Best For** | Production use, scripting | Integration, custom applications | Prototyping, analysis |

Sources: [docs/source/beginner-tutorial.rst:159-190](), [catalyst/utils/run_algo.py:425-644](), [catalyst/__main__.py:27-113]()

## Command Reference

### CLI Commands

| Command | Description | Key Options |
|---------|-------------|------------|
| `catalyst run` | Run a backtest | `-f` (algorithm file), `-s`/`-e` (start/end), `-x` (exchange) |
| `catalyst live` | Run live trading | `-f`, `-x`, `-n` (namespace), `--live-graph` |
| `catalyst ingest-exchange` | Download exchange data | `-x`, `-i` (symbols), `-f` (frequency) |
| `catalyst clean-algo` | Clean algorithm state | `-n` (algorithm namespace) |
| `catalyst clean-exchange` | Remove exchange data | `-x`, `-f` (frequency) |
| `catalyst marketplace` | Access data marketplace | Various subcommands (ls, subscribe, etc.) |

Sources: [catalyst/__main__.py:114-1180](), [docs/source/live-trading.rst:142-204]()

### Python API Functions

| Function | Description | Key Parameters |
|----------|-------------|----------------|
| `run_algorithm()` | Execute a trading algorithm | trading functions, exchange settings, simulation parameters |
| `catalyst.api` functions | Trading operations | order(), record(), symbol(), etc. |

Sources: [catalyst/utils/run_algo.py:425-644](), [docs/source/beginner-tutorial.rst:58-68]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [catalyst/__main__.py](catalyst/__main__.py)
- [catalyst/exchange/live_graph_clock.py](catalyst/exchange/live_graph_clock.py)
- [catalyst/exchange/simple_clock.py](catalyst/exchange/simple_clock.py)
- [catalyst/exchange/utils/live_chart_utils.py](catalyst/exchange/utils/live_chart_utils.py)
- [catalyst/exchange/utils/serialization_utils.py](catalyst/exchange/utils/serialization_utils.py)
- [catalyst/utils/cli.py](catalyst/utils/cli.py)
- [catalyst/utils/run_algo.py](catalyst/utils/run_algo.py)

</details>



The Catalyst Command Line Interface (CLI) provides a powerful way to interact with the Catalyst algorithmic trading platform through the terminal. This document explains the available commands, their parameters, and usage patterns for running backtests, live trading, and managing market data.

For information about using Catalyst programmatically in Python scripts, see [Python API](#6.2).

## Overview

The Catalyst CLI is the primary entry point for executing trading algorithms, ingesting data, and managing the platform. It's implemented using the Click Python package, which provides a clean and structured command hierarchy.

```mermaid
graph TD
    subgraph "Catalyst CLI"
        Main["catalyst"] --> Run["run (backtest)"]
        Main --> Live["live (paper/live trading)"]
        Main --> RemoteRun["remote-run (cloud backtest)"]
        Main --> RemoteStatus["remote-status (check cloud status)"]
        Main --> IngestExchange["ingest-exchange (download exchange data)"]
        Main --> CleanExchange["clean-exchange (remove exchange data)"]
        Main --> CleanAlgo["clean-algo (reset algorithm state)"]
        Main --> Ingest["ingest (general data bundles)"]
        Main --> Clean["clean (remove bundles)"]
        Main --> Bundles["bundles (list available bundles)"]
        Main --> Marketplace["marketplace (data marketplace)"]
    end

    subgraph "Marketplace Commands"
        Marketplace --> MktList["ls (list datasets)"]
        Marketplace --> MktSubscribe["subscribe (subscribe to dataset)"]
        Marketplace --> MktIngest["ingest (download dataset)"]
        Marketplace --> MktClean["clean (remove dataset)"]
        Marketplace --> MktRegister["register (register new dataset)"]
        Marketplace --> MktPublish["publish (publish data)"]
        Marketplace --> MktWithdraw["withdraw (get earnings)"]
    end
```

Sources: [catalyst/__main__.py:27-1184]()

## Command Structure

The Catalyst CLI uses a command/subcommand structure where the general pattern is:

```
catalyst [OPTIONS] COMMAND [COMMAND_OPTIONS]
```

All commands support the following global options:

| Option | Description |
|--------|-------------|
| `-e, --extension` | Path to a Catalyst extension to load |
| `--strict-extensions/--non-strict-extensions` | Whether to fail if extensions can't be loaded |
| `--default-extension/--no-default-extension` | Whether to load the default extension |
| `--version` | Show the Catalyst version |

Sources: [catalyst/__main__.py:27-50]()

## Execution Commands

### Backtest Mode

The `run` command executes a trading algorithm in backtest mode, simulating trades on historical data.

```
catalyst run -f ALGOFILE [-t ALGOTEXT] [-D DEFINE] [OPTIONS]
```

Key parameters:

| Parameter | Description |
|-----------|-------------|
| `-f, --algofile` | File containing the algorithm to run |
| `-t, --algotext` | Algorithm script as a string |
| `-s, --start` | Start date of simulation (required) |
| `-e, --end` | End date of simulation (required) |
| `-x, --exchange-name` | Target exchange name (required) |
| `-c, --quote-currency` | Quote currency for calculations (required) |
| `--capital-base` | Starting capital (required) |
| `--data-frequency` | `daily` or `minute` (default: daily) |
| `-b, --bundle` | Data bundle to use (default: poloniex) |
| `-o, --output` | Location to write performance data |
| `--print-algo` | Print the algorithm to stdout |

Example usage:
```bash
catalyst run -f my_algorithm.py -s 2018-01-01 -e 2018-06-30 -x binance -c btc --capital-base 10
```

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLI"
    participant Runner as "_run function"
    participant Algo as "ExchangeTradingAlgorithmBacktest"
    participant Data as "DataPortalExchangeBacktest"
    
    User->>CLI: catalyst run -f algo.py...
    CLI->>Runner: _run(algofile, parameters...)
    Runner->>Runner: Process algorithm text
    Runner->>Data: Create data portal
    Runner->>Algo: Create algorithm
    Algo->>Algo: Initialize algorithm
    loop For each day/minute
        Algo->>Data: Request market data
        Data-->>Algo: Return data
        Algo->>Algo: Execute trading logic
        Algo->>Algo: Track performance
    end
    Algo-->>Runner: Return performance data
    Runner-->>CLI: Return performance data
    CLI-->>User: Display or save results
```

Sources: [catalyst/__main__.py:114-304](), [catalyst/utils/run_algo.py:75-303]()

### Live Trading Mode

The `live` command executes a trading algorithm in real-time, either in paper trading mode (simulated orders) or live trading mode (real orders).

```
catalyst live -f ALGOFILE [-t ALGOTEXT] [-D DEFINE] [OPTIONS]
```

Key parameters (in addition to those from `run`):

| Parameter | Description |
|-----------|-------------|
| `-n, --algo-namespace` | Algorithm label for state storage (required) |
| `--simulate-orders/--no-simulate-orders` | Enable/disable paper trading (default: enabled) |
| `-s, --start` | Optional future start date |
| `-e, --end` | Optional end date to stop execution |
| `--live-graph/--no-live-graph` | Display interactive performance graph |
| `--auth-aliases` | Authentication file aliases (`exchange,alias,...`) |

Example usage:
```bash
catalyst live -f my_algorithm.py -x binance -c usdt --capital-base 1000 -n my_algo --simulate-orders
```

```mermaid
graph TD
    subgraph "Live Trading Components"
        Algorithm["ExchangeTradingAlgorithmLive"]
        DataPortal["DataPortalExchangeLive"]
        Clock["Clock (SimpleClock or LiveGraphClock)"]
        Exchanges["Exchange Connections (CCXT)"]
    end

    subgraph "User Flow"
        UserInvoke["User Invokes CLI"]
        RunAlgo["Run Algorithm"]
        Display["Display Performance"]
    end

    UserInvoke-->RunAlgo
    RunAlgo-->Algorithm
    Algorithm-->DataPortal
    Algorithm-->Clock
    DataPortal-->Exchanges
    Algorithm-->Exchanges
    Algorithm-->Display
    
    subgraph "Clock Types"
        SimpleClock["SimpleClock (Regular updates)"]
        LiveGraphClock["LiveGraphClock (With visualization)"]
    end
    
    Clock-->SimpleClock
    Clock-->LiveGraphClock
```

Sources: [catalyst/__main__.py:340-518](), [catalyst/utils/run_algo.py:75-303](), [catalyst/exchange/simple_clock.py:28-80](), [catalyst/exchange/live_graph_clock.py:16-96]()

### Remote Execution

The `remote-run` command executes a backtest on a cloud server, and `remote-status` checks the status of a remote backtest.

```
catalyst remote-run -f ALGOFILE [-t ALGOTEXT] [OPTIONS]
catalyst remote-status -i ALGO_ID [OPTIONS]
```

Key additional parameters for `remote-run`:

| Parameter | Description |
|-----------|-------------|
| `-m, --mail` | Email address to send results to (required) |

For `remote-status`:

| Parameter | Description |
|-----------|-------------|
| `-i, --algo-id` | Algorithm ID on the cloud |
| `-d, --data-output` | Location to write performance data |
| `-l, --log-output` | Location to write logs |

Sources: [catalyst/__main__.py:521-762]()

## Data Management Commands

### Exchange Data

Catalyst provides commands to download and manage exchange data:

```
catalyst ingest-exchange -x EXCHANGE [-f FREQUENCY] [OPTIONS]
catalyst clean-exchange -x EXCHANGE [-f FREQUENCY]
```

The `ingest-exchange` command downloads market data from a specified exchange for backtesting. Options include:

| Parameter | Description |
|-----------|-------------|
| `-x, --exchange-name` | Exchange to download data from |
| `-f, --data-frequency` | `daily`, `minute`, or `daily,minute` |
| `-s, --start` | Start date for data range |
| `-e, --end` | End date for data range |
| `-i, --include-symbols` | Specific trading pairs to include |
| `--exclude-symbols` | Trading pairs to exclude |
| `--csv` | Path to CSV file with data to ingest |
| `--show-progress/--no-show-progress` | Display progress bar |
| `--verbose/--no-verbose` | Show detailed progress |
| `--validate/--no-validate` | Report anomalies in data |

Example:
```bash
catalyst ingest-exchange -x binance -f minute -s 2018-01-01 -e 2018-12-31
```

The `clean-exchange` command removes downloaded exchange data:

| Parameter | Description |
|-----------|-------------|
| `-x, --exchange-name` | Exchange to clean data for |
| `-f, --data-frequency` | Specific frequency to clean (`daily` or `minute`) |

```mermaid
flowchart TD
    subgraph "Data Management Flow"
        Start["User Invokes Command"]
        Ingest["ingest-exchange"]
        Clean["clean-exchange"]
        ExchangeBundle["ExchangeBundle Class"]
        DataStorage["Local Data Storage"]
    end
    
    Start-->Ingest
    Start-->Clean
    
    Ingest-->|"Creates"|ExchangeBundle
    Clean-->|"Creates"|ExchangeBundle
    
    ExchangeBundle-->|"download_history()"|DataStorage
    ExchangeBundle-->|"clean()"|DataStorage
    
    subgraph "Data Organization"
        DataFiles["OHLCV Data Files (Bcolz Format)"]
        MetaData["Metadata (JSON)"]
    end
    
    DataStorage-->DataFiles
    DataStorage-->MetaData
```

Sources: [catalyst/__main__.py:765-906]()

### Bundle Data

For general data bundles:

```
catalyst ingest [-b BUNDLE] [OPTIONS]
catalyst clean [-b BUNDLE] [OPTIONS]
catalyst bundles
```

The `bundles` command lists all available data bundles.

The `ingest` command downloads a data bundle:

| Parameter | Description |
|-----------|-------------|
| `-b, --bundle` | Bundle name to ingest |
| `-x, --exchange-name` | Exchange bundle to ingest |
| `--compile-locally` | Download and compile bundle locally |
| `--assets-version` | Version of assets database |
| `--show-progress/--no-show-progress` | Display progress bar |

The `clean` command removes bundle data:

| Parameter | Description |
|-----------|-------------|
| `-b, --bundle` | Bundle to clean |
| `-x, --exchange_name` | Exchange bundle to clean |
| `-e, --before` | Clear all data before timestamp |
| `-a, --after` | Clear all data after timestamp |
| `-k, --keep-last` | Clear all but the last N downloads |

Sources: [catalyst/__main__.py:909-1027]()

### Algorithm State

The `clean-algo` command clears the state of a specific algorithm:

```
catalyst clean-algo -n ALGO_NAMESPACE
```

This is useful when you want to reset an algorithm's state without affecting other algorithms or data.

Sources: [catalyst/__main__.py:861-874]()

## Marketplace Commands

The Enigma Data Marketplace integration allows access to premium datasets. Marketplace commands include:

```
catalyst marketplace ls
catalyst marketplace subscribe --dataset DATASET
catalyst marketplace ingest --dataset DATASET [OPTIONS]
catalyst marketplace clean --dataset DATASET
catalyst marketplace register
catalyst marketplace publish --dataset DATASET --datadir DATADIR [OPTIONS]
catalyst marketplace get-withdraw-amount --dataset DATASET
catalyst marketplace withdraw --dataset DATASET
```

These commands allow users to:
- List available datasets
- Subscribe to datasets
- Download dataset data
- Clean local dataset data
- Register new datasets (as a seller)
- Publish data to registered datasets
- Check and withdraw earnings from dataset sales

```mermaid
graph TD
    subgraph "Marketplace User Roles"
        Consumer["Data Consumer"]
        Publisher["Data Publisher"]
    end
    
    subgraph "Consumer Commands"
        LsCmd["ls (List datasets)"]
        SubscribeCmd["subscribe (Subscribe to dataset)"]
        IngestCmd["ingest (Download data)"]
        CleanCmd["clean (Remove local data)"]
    end
    
    subgraph "Publisher Commands"
        RegisterCmd["register (Register dataset)"]
        PublishCmd["publish (Publish data)"]
        WithdrawAmtCmd["get-withdraw-amount (Check earnings)"]
        WithdrawCmd["withdraw (Withdraw earnings)"]
    end
    
    Consumer-->LsCmd
    Consumer-->SubscribeCmd
    Consumer-->IngestCmd
    Consumer-->CleanCmd
    
    Publisher-->RegisterCmd
    Publisher-->PublishCmd
    Publisher-->WithdrawAmtCmd
    Publisher-->WithdrawCmd
```

Sources: [catalyst/__main__.py:1030-1180]()

## Common Parameters and Formats

### Date Parameters

Catalyst uses the following date-related parameters across various commands:

| Parameter | Format | Example |
|-----------|--------|---------|
| Start/End dates | YYYY-MM-DD | 2018-01-01 |
| Timestamps | YYYY-MM-DD HH:MM:SS | 2018-01-01 08:30:00 |
| Bundle timestamps | Automatically uses current time | |

Under the hood, these date parameters are processed using the `Date` and `Timestamp` classes in `catalyst/utils/cli.py`, which convert string inputs into pandas Timestamp objects.

Sources: [catalyst/utils/cli.py:68-147]()

### Output Options

Performance data can be output in various ways:

| Output Option | Description |
|---------------|-------------|
| `-o -` | Print to stdout |
| `-o filename.pickle` | Save as a pickle file |
| `-o --` | Don't write any output |

When saved to a file, the performance data is stored as a pandas DataFrame containing metrics like returns, portfolio value, and positions.

Sources: [catalyst/__main__.py:177-185](), [catalyst/__main__.py:295-302]()

## Command Execution Flow

When you run a Catalyst command, the following sequence of events occurs:

```mermaid
flowchart TD
    subgraph "CLI Command Flow"
        Start["User invokes catalyst command"]
        ParseArgs["Parse command-line arguments"]
        LoadExtensions["Load extensions"]
        CommandCheck["Determine command to run"]
        ValidateArgs["Validate arguments"]
        ExecuteCommand["Execute command"]
        ReturnResults["Return results"]
    end
    
    Start-->ParseArgs
    ParseArgs-->LoadExtensions
    LoadExtensions-->CommandCheck
    CommandCheck-->ValidateArgs
    ValidateArgs-->ExecuteCommand
    ExecuteCommand-->ReturnResults
    
    subgraph "Algorithm Execution (run/live)"
        InitAlgo["Initialize algorithm"]
        CreateEnv["Create trading environment"]
        CreateDataPortal["Create data portal"]
        RunLoop["Run algorithm loop"]
        CalculatePerf["Calculate performance"]
    end
    
    ExecuteCommand-->InitAlgo
    InitAlgo-->CreateEnv
    CreateEnv-->CreateDataPortal
    CreateDataPortal-->RunLoop
    RunLoop-->CalculatePerf
    CalculatePerf-->ReturnResults
```

Sources: [catalyst/__main__.py:50-62](), [catalyst/utils/run_algo.py:75-368]()

## Live Graph Visualization

When running a live algorithm with the `--live-graph` option, Catalyst uses `LiveGraphClock` instead of `SimpleClock` to display real-time performance data and custom signals.

The graph interface shows:
- Performance (P&L)
- Exposure (portfolio allocation)
- Custom signals (from user-defined recorded variables)

This visualization helps traders monitor algorithm behavior in real-time without interrupting algorithm execution.

Sources: [catalyst/exchange/live_graph_clock.py:16-96](), [catalyst/exchange/utils/live_chart_utils.py:10-132]()

## Output Data Format

When saving performance data to a file, Catalyst serializes it using Python's pickle format. For other data like portfolio state, Catalyst uses JSON serialization with special encoders and decoders to handle timestamp objects.

Sources: [catalyst/exchange/utils/serialization_utils.py:10-69]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [catalyst/__main__.py](catalyst/__main__.py)
- [catalyst/exchange/live_graph_clock.py](catalyst/exchange/live_graph_clock.py)
- [catalyst/exchange/simple_clock.py](catalyst/exchange/simple_clock.py)
- [catalyst/exchange/utils/live_chart_utils.py](catalyst/exchange/utils/live_chart_utils.py)
- [catalyst/exchange/utils/serialization_utils.py](catalyst/exchange/utils/serialization_utils.py)
- [catalyst/utils/cli.py](catalyst/utils/cli.py)
- [catalyst/utils/run_algo.py](catalyst/utils/run_algo.py)
- [tests/test_algorithm.py](tests/test_algorithm.py)
- [tests/test_finance.py](tests/test_finance.py)
- [tests/test_perf_tracking.py](tests/test_perf_tracking.py)

</details>



The Catalyst Python API provides a programmatic interface for creating, backtesting, and deploying algorithmic cryptocurrency trading strategies. This document covers how to use Catalyst programmatically from Python, focusing on the key components and methods needed to develop and run trading algorithms. For information about using Catalyst through the command line, see [Command Line Interface](#6.1).

## Overview of the Python API

The Python API allows developers to:
- Define and execute trading algorithms
- Run backtests with historical data
- Perform live trading (both paper and real)
- Access market data from multiple exchanges
- Analyze trading performance

```mermaid
graph TD
    subgraph "User Code"
        User["User Algorithm"]
        Initialize["initialize()"]
        HandleData["handle_data()"]
        BeforeTradingStart["before_trading_start()"]
        Analyze["analyze()"]
    end

    subgraph "Catalyst Python API"
        RunAlgo["run_algorithm()"]
        BacktestEngine["Backtesting Engine"]
        LiveEngine["Live Trading Engine"]
        DataAccess["Data Access Layer"]
    end

    subgraph "Exchange Integration"
        ExchangeInterfaces["Exchange Interfaces"]
        CCXT["CCXT Library"]
    end

    User --> Initialize
    User --> HandleData
    User --> BeforeTradingStart
    User --> Analyze
    
    Initialize --> RunAlgo
    HandleData --> RunAlgo
    BeforeTradingStart --> RunAlgo
    Analyze --> RunAlgo
    
    RunAlgo --> BacktestEngine
    RunAlgo --> LiveEngine
    
    BacktestEngine --> DataAccess
    LiveEngine --> DataAccess
    
    DataAccess --> ExchangeInterfaces
    ExchangeInterfaces --> CCXT
```

Sources:
- [catalyst/utils/run_algo.py:425-542]()
- [catalyst/__main__.py:428-538]()

## Core Function: run_algorithm

The central function in Catalyst's Python API is `run_algorithm()`, which serves as the main entry point for executing trading algorithms. This function handles all the setup and execution of your algorithm, whether in backtest or live trading mode.

### Function Signature

```python
def run_algorithm(initialize,
                 capital_base=None,
                 start=None,
                 end=None,
                 handle_data=None,
                 before_trading_start=None,
                 analyze=None,
                 data_frequency='daily',
                 data=None,
                 bundle=None,
                 bundle_timestamp=None,
                 default_extension=True,
                 extensions=(),
                 strict_extensions=True,
                 environ=os.environ,
                 live=False,
                 remote=False,
                 mail=None,
                 exchange_name=None,
                 quote_currency=None,
                 algo_namespace=None,
                 live_graph=False,
                 analyze_live=None,
                 simulate_orders=True,
                 auth_aliases=None,
                 stats_output=None,
                 output=os.devnull)
```

Sources:
- [catalyst/utils/run_algo.py:425-542]()

### Key Parameters

- **initialize**: Required function that sets up your algorithm's state
- **handle_data**: Function called on each bar (minute or daily)
- **before_trading_start**: Function called before each trading day
- **analyze**: Function called at the end to analyze results
- **capital_base**: Starting capital for your algorithm
- **start**: Start date for backtest
- **end**: End date for backtest
- **data_frequency**: 'daily' or 'minute'
- **exchange_name**: Name of the exchange to trade on
- **quote_currency**: Base currency for calculations
- **live**: Set to True for live trading
- **simulate_orders**: If True, use paper trading (no real orders)

Sources:
- [catalyst/utils/run_algo.py:456-534]()

## Algorithm Structure

A Catalyst algorithm consists of several key functions that define its behavior:

```mermaid
sequenceDiagram
    participant Runner as "run_algorithm()"
    participant Init as "initialize(context)"
    participant BTS as "before_trading_start(context, data)"
    participant HD as "handle_data(context, data)"
    participant A as "analyze(context, results)"
    
    Runner->>Init: Initialize algorithm state
    
    loop For each trading day
        Runner->>BTS: Prepare for trading day
        
        loop For each bar (minute or daily)
            Runner->>HD: Process market data
        end
    end
    
    Runner->>A: Analyze performance results
```

Sources:
- [catalyst/utils/run_algo.py:456-476]()
- [tests/test_algorithm.py:463-500]()

### Algorithm Lifecycle Functions

1. **initialize(context)**: Called once at the beginning to set up your algorithm
   - Define variables
   - Set up any data or parameters
   - Register event handlers

2. **before_trading_start(context, data)**: Called before each trading day
   - Prepare for the day's trading
   - Run any pre-market analysis

3. **handle_data(context, data)**: Called for each data bar
   - Process market data
   - Make trading decisions
   - Place orders

4. **analyze(context, results)**: Called at the end with performance results
   - Analyze algorithm performance
   - Generate reports or visualizations

Sources:
- [catalyst/utils/run_algo.py:463-476]()
- [tests/test_algorithm.py:370-386]()

## Running a Simple Backtest

Here's an example of how to run a simple backtest using the Python API:

```python
from catalyst.api import order, record, symbol
from catalyst import run_algorithm
import pandas as pd

def initialize(context):
    context.asset = symbol('btc_usdt')
    context.invested = False

def handle_data(context, data):
    # Simple strategy: Buy if price goes up more than 5%
    price = data.current(context.asset, 'price')
    
    if not context.invested and price > context.price * 1.05:
        order(context.asset, 1)
        context.invested = True
        
    # Record variables for later analysis
    record(price=price, invested=context.invested)

def analyze(context, results):
    # Print final portfolio value
    print(f"Final Portfolio Value: {results.portfolio_value[-1]}")
    
    # Plot results
    results.portfolio_value.plot()

# Run backtest
results = run_algorithm(
    capital_base=10000,
    start=pd.Timestamp('2019-01-01', tz='UTC'),
    end=pd.Timestamp('2019-12-31', tz='UTC'),
    initialize=initialize,
    handle_data=handle_data,
    analyze=analyze,
    exchange_name='poloniex',
    quote_currency='usdt',
    data_frequency='daily'
)
```

Sources:
- [catalyst/utils/run_algo.py:425-542]()
- [tests/test_algorithm.py:381-438]()

## Data Access

Catalyst provides access to market data through the `data` parameter in algorithm lifecycle functions, particularly in `handle_data` and `before_trading_start`. The `data` object provides various methods for accessing historical and current market data.

### Key Data Access Methods

- **data.current(assets, fields)**: Get the current value of the specified fields for the given assets
- **data.history(assets, fields, bar_count, frequency)**: Get historical data for the given assets and fields
- **data.can_trade(asset)**: Check if an asset can be traded at the current time
- **data.is_stale(asset)**: Check if the data for an asset is stale

Example of using data access methods:

```python
def handle_data(context, data):
    # Get current price
    current_price = data.current(context.asset, 'price')
    
    # Get historical prices
    hist_prices = data.history(context.asset, 'price', 10, '1d')
    
    # Calculate simple moving average
    sma = hist_prices.mean()
    
    # Make trading decision based on SMA
    if current_price > sma and data.can_trade(context.asset):
        order(context.asset, 1)
```

Sources:
- [tests/test_algorithm.py:154-175]()
- [tests/test_algorithm.py:341-348]()

## Asset Selection and Symbol Lookup

Catalyst provides functions to look up assets by symbol:

- **symbol(symbol_str)**: Look up an asset by symbol (e.g., 'btc_usdt')
- **symbols(symbol_list)**: Look up multiple assets by symbol
- **sid(id)**: Look up an asset by its unique identifier

Example of using asset lookup functions:

```python
def initialize(context):
    # Look up a single asset
    context.btc = symbol('btc_usdt')
    
    # Look up multiple assets
    context.crypto_assets = symbols(['eth_usdt', 'ltc_usdt', 'xrp_usdt'])
```

Sources:
- [tests/test_algorithm.py:659-726]()

## Order Execution

Catalyst provides several functions for placing orders:

- **order(asset, amount)**: Place an order for a specific amount of an asset
- **order_value(asset, value)**: Place an order for a value amount of an asset
- **order_percent(asset, percent)**: Place an order for a percentage of your portfolio
- **order_target(asset, target)**: Place an order to reach a target position
- **order_target_value(asset, target_value)**: Place an order to reach a target position value
- **order_target_percent(asset, target_percent)**: Place an order to reach a target percentage of portfolio

Example of using order functions:

```python
def handle_data(context, data):
    # Simple example of different order types
    
    # Order 1 BTC
    order(symbol('btc_usdt'), 1)
    
    # Order $1000 worth of ETH
    order_value(symbol('eth_usdt'), 1000)
    
    # Order 10% of portfolio in LTC
    order_percent(symbol('ltc_usdt'), 0.1)
    
    # Set target position of 2 XRP
    order_target(symbol('xrp_usdt'), 2)
    
    # Set target value of $500 in XMR
    order_target_value(symbol('xmr_usdt'), 500)
    
    # Set target of 5% of portfolio in ZEC
    order_target_percent(symbol('zec_usdt'), 0.05)
```

Sources:
- [tests/test_algorithm.py:70-77]()
- [tests/test_algorithm.py:864-1016]()

## Live Trading

To run an algorithm in live trading mode, set the `live` parameter to `True` when calling `run_algorithm()`. There are two modes for live trading:

1. **Paper Trading**: Orders are simulated (default)
2. **Real Trading**: Real orders are placed on the exchange

```python
# Run in paper trading mode
results = run_algorithm(
    initialize=initialize,
    handle_data=handle_data,
    analyze=analyze,
    live=True,
    simulate_orders=True,  # Paper trading (default)
    exchange_name='binance',
    quote_currency='usdt',
    algo_namespace='my_live_algo',
    capital_base=10000
)

# Run in real trading mode
results = run_algorithm(
    initialize=initialize,
    handle_data=handle_data,
    analyze=analyze,
    live=True,
    simulate_orders=False,  # Real trading
    exchange_name='binance',
    quote_currency='usdt',
    algo_namespace='my_live_algo',
    capital_base=10000,
    auth_aliases='binance,auth2'  # Optional custom auth file
)
```

Sources:
- [catalyst/utils/run_algo.py:508-516]()
- [catalyst/__main__.py:428-518]()

### Live Trading Configuration

Additional parameters for live trading:

- **algo_namespace**: A label for your algorithm (required for live trading)
- **auth_aliases**: Optional authentication file aliases
- **live_graph**: Enable live performance graph
- **analyze_live**: Function to analyze performance during live trading
- **start**: Optional future start date for scheduled trading
- **end**: Optional end date to stop trading

Sources:
- [catalyst/__main__.py:395-430]()
- [catalyst/utils/run_algo.py:520-528]()

### Live Trading Visualization

When `live_graph=True`, Catalyst provides real-time visualization of your algorithm's performance using Matplotlib:

```mermaid
graph TD
    subgraph "Live Trading System"
        RunAlgo["run_algorithm()"]
        LiveEngine["ExchangeTradingAlgorithmLive"]
        LiveGraph["LiveGraphClock"]
        SimpleClock["SimpleClock"]
        PerformanceTracker["PerformanceTracker"]
    end
    
    subgraph "Visualization"
        PnL["Performance Chart"]
        Exposure["Exposure Chart"]
        CustomSignals["Custom Signals Chart"]
    end
    
    RunAlgo --> LiveEngine
    LiveEngine -- "live_graph=True" --> LiveGraph
    LiveEngine -- "live_graph=False" --> SimpleClock
    LiveEngine --> PerformanceTracker
    
    LiveGraph --> PnL
    LiveGraph --> Exposure
    LiveGraph --> CustomSignals
    
    PerformanceTracker --> LiveGraph
```

Sources:
- [catalyst/exchange/live_graph_clock.py:16-96]()
- [catalyst/exchange/simple_clock.py:28-80]()
- [catalyst/exchange/utils/live_chart_utils.py:10-132]()

## Working with Multiple Exchanges

Catalyst supports trading across multiple exchanges simultaneously:

```python
# Run algorithm on multiple exchanges
results = run_algorithm(
    initialize=initialize,
    handle_data=handle_data,
    analyze=analyze,
    exchange_name='binance,bittrex,poloniex',  # Comma-separated list
    quote_currency='usdt',  # Must be the same across all exchanges
    capital_base=10000
)
```

When working with multiple exchanges, you need to ensure that the quote currency is the same across all exchanges.

Sources:
- [catalyst/utils/run_algo.py:181-195]()

## Performance Analysis

The `analyze` function is called at the end of a backtest or when a live trading session ends. It receives the context object and a DataFrame containing performance metrics.

Example of an analyze function:

```python
def analyze(context, results):
    # Calculate returns
    returns = results.returns
    cum_returns = (1 + returns).cumprod() - 1
    
    # Calculate drawdowns
    drawdown = 1 - (1 + cum_returns) / (1 + cum_returns.cummax())
    max_drawdown = drawdown.max()
    
    # Print performance metrics
    print(f"Total Return: {cum_returns[-1]:.2%}")
    print(f"Annual Return: {returns.mean() * 252:.2%}")
    print(f"Sharpe Ratio: {returns.mean() / returns.std() * (252 ** 0.5):.2f}")
    print(f"Max Drawdown: {max_drawdown:.2%}")
    
    # Plot performance
    import matplotlib.pyplot as plt
    plt.figure(figsize=(12, 8))
    
    plt.subplot(2, 1, 1)
    cum_returns.plot()
    plt.title('Cumulative Returns')
    plt.grid(True)
    
    plt.subplot(2, 1, 2)
    drawdown.plot()
    plt.title('Drawdown')
    plt.grid(True)
    plt.tight_layout()
    plt.show()
```

Sources:
- [tests/test_perf_tracking.py:147-208]()
- [tests/test_perf_tracking.py:367-400]()

## Performance Metrics

Catalyst provides a rich set of performance metrics in the results DataFrame:

| Metric | Description |
|--------|-------------|
| returns | Daily returns |
| portfolio_value | Total portfolio value |
| pnl | Profit and loss |
| capital_used | Amount of capital used in transactions |
| positions | Current positions |
| cash | Cash balance |
| starting_cash | Starting cash balance |
| ending_cash | Ending cash balance |
| max_leverage | Maximum leverage used |
| transactions | Trade transactions |
| gross_leverage | Gross leverage |
| net_leverage | Net leverage |
| exposure | Market exposure |

Sources:
- [tests/test_perf_tracking.py:82-94]()
- [tests/test_perf_tracking.py:97-132]()

## Differences Between CLI and Python API

While the CLI and Python API provide similar functionality, there are some key differences:

| Feature | CLI | Python API |
|---------|-----|------------|
| Entry Point | `catalyst run ...` | `run_algorithm()` |
| Algorithm Definition | File or text string | Python functions |
| Parameter Passing | Command-line options | Function arguments |
| Output Handling | File output | Returned as DataFrame |
| Integrations | Standalone | Can be embedded in other Python code |
| Interactive Use | Limited | Full Python integration |

Sources:
- [catalyst/__main__.py:114-304]()
- [catalyst/utils/run_algo.py:425-542]()

## Integration with Jupyter Notebooks

The Python API is particularly useful in Jupyter notebooks, where you can combine algorithm development, backtesting, and result visualization in an interactive environment.

Catalyst provides a special Jupyter magic command `%%catalyst` that allows running algorithms directly in notebook cells:

```
%%catalyst --start 2019-01-01 --end 2019-12-31 -x poloniex -c usdt

def initialize(context):
    context.asset = symbol('btc_usdt')

def handle_data(context, data):
    price = data.current(context.asset, 'price')
    record(price=price)
```

For more complex scenarios, you can use the Python API directly in notebook cells for greater flexibility.

Sources:
- [catalyst/__main__.py:307-338]()

## Error Handling

The Python API raises various exceptions to indicate errors in your algorithm or its execution:

| Exception | Description |
|-----------|-------------|
| `SymbolNotFound` | Asset symbol not found |
| `OrderDuringInitialize` | Attempted to place an order in initialize() |
| `OrderInBeforeTradingStart` | Attempted to place an order in before_trading_start() |
| `UnsupportedDatetimeFormat` | Invalid date/time format |
| `TradingControlViolation` | Violated a trading constraint |
| `AccountControlViolation` | Violated an account constraint |

Example of error handling:

```python
from catalyst.errors import SymbolNotFound

def initialize(context):
    try:
        context.asset = symbol('nonexistent_symbol')
    except SymbolNotFound:
        # Handle error or use a default asset
        context.asset = symbol('btc_usdt')
```

Sources:
- [tests/test_algorithm.py:56-68]()
- [tests/test_algorithm.py:877-894]()

## Summary

The Catalyst Python API provides a powerful and flexible way to develop, backtest, and deploy cryptocurrency trading algorithms. By using the `run_algorithm()` function with appropriate parameters and algorithm lifecycle functions, you can create sophisticated trading strategies and analyze their performance.

The API supports both backtesting with historical data and live trading across multiple exchanges, with options for paper trading or real order execution. It provides access to market data, order execution, and performance analysis in a clean and consistent interface.

For algorithmic cryptocurrency trading in Python, Catalyst's API offers a comprehensive solution that can be integrated with the broader Python ecosystem for data analysis and visualization.

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [appveyor.yml](appveyor.yml)
- [catalyst/assets/_assets.pyx](catalyst/assets/_assets.pyx)
- [catalyst/finance/performance/period.py](catalyst/finance/performance/period.py)
- [catalyst/finance/performance/position.py](catalyst/finance/performance/position.py)
- [catalyst/support/buy_and_sell_test.py](catalyst/support/buy_and_sell_test.py)
- [ci/appveyor/install.ps1](ci/appveyor/install.ps1)
- [ci/appveyor/run_with_env.cmd](ci/appveyor/run_with_env.cmd)
- [ci/appveyor/vcvars64.bat](ci/appveyor/vcvars64.bat)
- [ci/make_conda_packages.py](ci/make_conda_packages.py)
- [conda/zipline/meta.yaml](conda/zipline/meta.yaml)
- [etc/python2.7-environment.yml](etc/python2.7-environment.yml)
- [etc/python3.6-environment-windows.yml](etc/python3.6-environment-windows.yml)
- [etc/python3.6-environment.yml](etc/python3.6-environment.yml)
- [etc/requirements.txt](etc/requirements.txt)
- [etc/requirements_dev.txt](etc/requirements_dev.txt)
- [setup.py](setup.py)

</details>



This document covers the development processes, build system, and deployment mechanisms for the Catalyst project. It serves as a guide for developers who want to contribute to Catalyst or extend its functionality. For information about using Catalyst in your algorithmic trading strategies, see [Overview](#1).

## Development Environment Setup

### Requirements

Before you can start developing Catalyst, you need to set up your development environment with the following prerequisites:

- Python (2.7, 3.4, 3.5, or 3.6)
- C compiler (for Cython extensions)
- TA-Lib (Technical Analysis Library)
- Git

The Catalyst codebase supports both Python 2.7 and Python 3.x, with continuous integration testing on Python 2.7 and 3.6. For new development, Python 3.6 is recommended.

### Setting Up Your Environment

Catalyst uses conda environments to manage dependencies. The repository includes environment definition files for different Python versions:

- Python 2.7: [etc/python2.7-environment.yml]()
- Python 3.6: [etc/python3.6-environment.yml]()
- Python 3.6 (Windows): [etc/python3.6-environment-windows.yml]()

To set up a development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/scrtlabs/catalyst
   cd catalyst
   ```

2. Create a conda environment:
   ```bash
   # For Python 3.6
   conda env create -f etc/python3.6-environment.yml
   
   # Or for Python 2.7
   conda env create -f etc/python2.7-environment.yml
   ```

3. Activate the environment:
   ```bash
   conda activate catalyst
   ```

4. Install Catalyst in development mode:
   ```bash
   pip install -e .
   ```

This will install Catalyst and its dependencies in your environment, allowing you to make changes to the code and have them reflected immediately.

Sources: [etc/python2.7-environment.yml](), [etc/python3.6-environment.yml](), [etc/python3.6-environment-windows.yml]()

## Build System

### Overview of the Build Process

Catalyst uses Python's setuptools for packaging and distribution. The build process includes compiling Cython extensions for performance-critical components.

```mermaid
flowchart TD
    subgraph "Build System"
        setup["setup.py"]
        reqs["Requirements Files"]
        ext["Cython Extensions"]
        pkg["Package Metadata"]
    end

    setup --> reqs
    setup --> ext
    setup --> pkg
    
    reqs --> reqMain["etc/requirements.txt"]
    reqs --> reqDev["etc/requirements_dev.txt"]
    reqs --> reqTalib["etc/requirements_talib.txt"]
    
    ext --> assetExt["catalyst/assets/_assets.pyx"]
    ext --> dataExt["catalyst/data/_equities.pyx"]
    ext --> simExt["catalyst/gens/sim_engine.pyx"]

    setup --> condaBuild["Conda Package Building"]
    setup --> pipBuild["Pip Package Building"]
```

The primary build configuration is defined in [setup.py](), which specifies package metadata, dependencies, and extension modules that need to be compiled.

### Cython Extensions

For performance reasons, several critical components of Catalyst are implemented in Cython:

- Asset definitions ([catalyst/assets/_assets.pyx]())
- Data access routines ([catalyst/data/_equities.pyx]())
- Simulation engine ([catalyst/gens/sim_engine.pyx]())

These extensions are compiled during installation and provide native-speed performance for core operations like data access and asset handling.

### Dependency Management

Catalyst manages dependencies through requirements files:

- [etc/requirements.txt](): Core dependencies
- [etc/requirements_dev.txt](): Development dependencies (testing, documentation)
- [etc/requirements_talib.txt](): TA-Lib specific requirements

Dependencies are carefully pinned to specific versions to ensure reproducibility and prevent compatibility issues. Key dependencies include:

| Package | Version | Purpose |
|---------|---------|---------|
| numpy | 1.14.0 | Numerical operations |
| pandas | 0.19.2 | Data manipulation |
| scipy | 1.0.0 | Scientific computing |
| ccxt | 1.17.94 | Cryptocurrency exchange connectivity |
| web3 | 4.4.1 | Ethereum blockchain interaction (Python 3.x only) |
| bcolz | 1.2.1 | On-disk columnar storage |
| sqlalchemy | 1.2.2 | Database ORM |

Sources: [setup.py](), [etc/requirements.txt](), [etc/requirements_dev.txt]()

## Continuous Integration and Testing

Catalyst uses multiple CI systems to ensure code quality across different platforms and Python versions.

### CI/CD Pipeline

```mermaid
flowchart TD
    subgraph "Source Control"
        PR["Pull Request"]
        Master["Master Branch"]
    end

    subgraph "CI Systems"
        Travis["Travis CI (Linux)"]
        Appveyor["AppVeyor (Windows)"]
    end

    subgraph "Testing"
        Lint["Flake8 Linting"]
        UnitTests["Nose Tests"]
        BuildTest["Build Package Test"]
    end

    subgraph "Deployment"
        CondaPkg["Conda Package"]
        PyPIPkg["PyPI Package"]
    end

    PR --> Travis
    PR --> Appveyor
    Master --> Travis
    Master --> Appveyor

    Travis --> Lint
    Travis --> UnitTests
    Travis --> BuildTest
    
    Appveyor --> Lint
    Appveyor --> UnitTests
    Appveyor --> BuildTest

    BuildTest --> CondaPkg
    BuildTest --> PyPIPkg
```

### Travis CI (Linux)

Travis CI runs the Linux-based CI pipeline defined in [.travis.yml](). The pipeline:

1. Sets up Python environments (2.7 and 3.6)
2. Installs TA-Lib from source
3. Installs dependencies from requirements files
4. Runs linting with flake8
5. Runs unit tests with nose
6. Reports coverage to Coveralls

### AppVeyor (Windows)

AppVeyor runs the Windows-based CI pipeline defined in [appveyor.yml](). The pipeline:

1. Sets up Python environments (2.7, 3.4, 3.5)
2. Installs dependencies using conda
3. Builds conda packages
4. Tests conda package installation
5. Runs linting and tests

### Testing Framework

Catalyst uses `nose` for running tests. The testing configuration includes:

- Unit tests in the `tests` directory
- Test coverage reporting
- Continuous testing on multiple Python versions and platforms

For local development, run tests with:
```bash
cd tests && nosetests
```

Sources: [.travis.yml](), [appveyor.yml](), [ci/make_conda_packages.py]()

## Packaging and Distribution

### Package Structure

Catalyst is distributed as the Python package `enigma-catalyst`. The package structure follows standard Python conventions.

```mermaid
graph TD
    subgraph "Package Structure"
        catalyst["catalyst/"]
        setup["setup.py"]
        reqs["etc/*.txt"]
        conda["conda/"]
    end

    subgraph "Components"
        core["core/"]
        finance["finance/"]
        data["data/"]
        assets["assets/"]
        exchange["exchange/"]
        pipeline["pipeline/"]
    end

    catalyst --> core
    catalyst --> finance
    catalyst --> data
    catalyst --> assets
    catalyst --> exchange
    catalyst --> pipeline
```

### Conda Package Building

Conda packages are built using the conda-build system. The build process is defined in [conda/zipline/meta.yaml]() and automated through [ci/make_conda_packages.py]().

The conda package building process:

1. Uses the setup.py metadata
2. Includes all requirements
3. Builds packages for multiple Python versions
4. Uploads to the Quantopian conda channel

### PyPI Distribution

The package is also distributed through PyPI, allowing installation with pip:

```bash
pip install enigma-catalyst
```

The PyPI package is built using setuptools and includes compiled extensions for the target platform.

Sources: [setup.py](), [conda/zipline/meta.yaml](), [ci/make_conda_packages.py]()

## Development Workflow

### Code Organization

The Catalyst codebase is organized into several key modules:

```mermaid
flowchart LR
    subgraph "Catalyst Codebase"
        direction TB
        Trading["TradingAlgorithm"]
        Exchange["ExchangeTradingAlgorithm"]
        DataPortal["DataPortal"]
        AssetFinder["AssetFinder"]
        Asset["Asset Classes"]
        Blotter["Blotter"]
        Performance["PerformanceTracker"]
        
        Trading --> Exchange
        Exchange --> DataPortal
        Exchange --> Blotter
        Exchange --> Performance
        DataPortal --> AssetFinder
        AssetFinder --> Asset
    end
```

### Asset Types

Catalyst includes several asset types defined in [catalyst/assets/_assets.pyx]():

- `Asset`: Base class for all tradable assets
- `Equity`: Traditional equity assets
- `Future`: Futures contracts
- `TradingPair`: Cryptocurrency trading pairs

The `TradingPair` class is particularly important for Catalyst's cryptocurrency trading functionality, handling exchange-specific details like trading fees, minimum trade sizes, and leverage.

### Development Best Practices

1. **Code Style**: Follow PEP 8 guidelines, enforced by flake8
2. **Testing**: Write unit tests for new functionality
3. **Documentation**: Document classes and functions using docstrings
4. **Type Hinting**: Use type hints in Python 3 code
5. **Backwards Compatibility**: Maintain compatibility with both Python 2.7 and 3.x

### Contributing Guidelines

To contribute to Catalyst:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Ensure tests pass (run `flake8 catalyst tests` and `nosetests`)
5. Submit a pull request

All pull requests are tested on Travis CI and AppVeyor before merging.

Sources: [catalyst/assets/_assets.pyx](), [.travis.yml](), [appveyor.yml]()

## Release Process

### Version Management

Catalyst uses the `versioneer` package to manage version numbers automatically based on git tags. The version is extracted from git metadata and doesn't require manual updates.

### Release Steps

1. Update documentation and CHANGELOG
2. Tag a new version in git
3. Build packages (conda and PyPI)
4. Upload packages to distribution channels
5. Update documentation site

### Deployment Channels

Catalyst is deployed through multiple channels:

| Channel | Purpose | Command |
|---------|---------|---------|
| PyPI | Python package distribution | `pip install enigma-catalyst` |
| Conda (Quantopian) | Conda package distribution | `conda install -c quantopian enigma-catalyst` |
| Conda (Quantopian CI) | Development builds | `conda install -c quantopian/label/ci enigma-catalyst` |

Sources: [setup.py](), [ci/make_conda_packages.py]()

## Cython Extensions and Performance

Catalyst uses Cython to optimize performance-critical parts of the codebase. Understanding how these extensions work is important for developers.

### Key Extension Modules

| Module | Purpose | File |
|--------|---------|------|
| Asset System | Asset class definitions | [catalyst/assets/_assets.pyx]() |
| Data Access | Fast data retrieval | [catalyst/data/_equities.pyx]() |
| Simulation | Backtesting engine | [catalyst/gens/sim_engine.pyx]() |
| Adjustments | Price adjustment handling | [catalyst/lib/adjustment.pyx]() |

### Building Extensions

Cython extensions are built during installation. For development, you can rebuild extensions with:

```bash
python setup.py build_ext --inplace
```

This compiles the extensions in place, allowing you to test changes without reinstalling the package.

### Performance Considerations

When modifying Cython code:
- Profile before and after changes to ensure performance improvements
- Be aware of Python object creation overhead
- Use typed memory views and numpy arrays for numerical operations
- Consider memory usage patterns for large datasets

Sources: [setup.py](), [catalyst/assets/_assets.pyx]()

## Testing and Example Code

The Catalyst repository includes example algorithms showing how to implement trading strategies. These examples also serve as integration tests for the platform.

One simple example is the buy and sell test, which demonstrates basic order placement:

[catalyst/support/buy_and_sell_test.py]()

This example shows:
- How to create a basic algorithm with `initialize` and `handle_data` functions
- How to place orders using the Catalyst API
- How to track asset prices and portfolio positions

Testing your own algorithms during development can be done with:

```bash
catalyst run -f your_algorithm.py
```

Sources: [catalyst/support/buy_and_sell_test.py]()

---

# Page: Build and CI/CD System

# Build and CI/CD System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [appveyor.yml](appveyor.yml)
- [ci/appveyor/install.ps1](ci/appveyor/install.ps1)
- [ci/appveyor/run_with_env.cmd](ci/appveyor/run_with_env.cmd)
- [ci/appveyor/vcvars64.bat](ci/appveyor/vcvars64.bat)
- [ci/make_conda_packages.py](ci/make_conda_packages.py)
- [conda/zipline/meta.yaml](conda/zipline/meta.yaml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the build system, continuous integration (CI), and continuous deployment (CD) infrastructure used in the Catalyst project. It covers how the codebase is built, tested, and deployed across different platforms. For contributing guidelines, see [Contributing Guidelines](#7.2).

## Overview of Build and CI/CD Architecture

Catalyst uses a multi-platform CI/CD pipeline that runs on both Linux (via Travis CI) and Windows (via AppVeyor). The system automates testing across multiple Python versions and dependency combinations, and handles deployment of packages to the Anaconda repository.

```mermaid
flowchart TD
    subgraph "Local Development"
        Dev["Developer"]
        Git["Git Repository"]
    end

    subgraph "Continuous Integration"
        Travis["Travis CI\n(Linux)"]
        AppVeyor["AppVeyor\n(Windows)"]
        Tests["Unit Tests\n(nosetests)"]
        Lint["Code Linting\n(flake8)"]
    end

    subgraph "Package Building"
        Setup["setup.py\nBuild Process"]
        Conda["Conda Package\nBuilding"]
    end

    subgraph "Deployment"
        Anaconda["Anaconda Repository"]
    end

    Dev -->|"Push/PR"| Git
    Git -->|"Trigger Build"| Travis
    Git -->|"Trigger Build"| AppVeyor
    Travis -->|"Run"| Tests
    Travis -->|"Run"| Lint
    AppVeyor -->|"Run"| Tests
    AppVeyor -->|"Run"| Lint
    Travis -->|"Build"| Setup
    AppVeyor -->|"Build"| Conda
    Setup -->|"If tests pass\n(master branch)"| Anaconda
    Conda -->|"If tests pass\n(master branch)"| Anaconda
```

Sources: [.travis.yml](), [appveyor.yml](), [setup.py](), [ci/make_conda_packages.py]()

## Build System

Catalyst uses Python's `setuptools` for building the package, with special handling for Cython extensions to ensure optimal performance.

### Package Structure and Build Process

The build process is defined in [setup.py]() and handles several key aspects:

1. Package metadata and dependencies
2. Cython extension modules compilation
3. Conditional dependencies based on Python version
4. Build-time vs. run-time requirements

```mermaid
flowchart TD
    Setup["setup.py"]
    Versioneer["versioneer\n(Version Management)"]
    LazyBuild["LazyBuildExtCommandClass\n(Lazy Extension Building)"]
    Extensions["Extension Modules\n(Cython)"]
    Requirements["Requirements Files\n(etc/requirements*.txt)"]
    
    Setup -->|"Uses"| Versioneer
    Setup -->|"Defines"| LazyBuild
    Setup -->|"Compiles"| Extensions
    Setup -->|"Reads"| Requirements
    
    subgraph "Extension Types"
        Assets["assets._assets"]
        Adjustment["lib.adjustment"]
        Factorize["lib._factorize"]
        Windows["lib.*window"]
        SimEngine["gens.sim_engine"]
    end
    
    Extensions --> Assets
    Extensions --> Adjustment
    Extensions --> Factorize
    Extensions --> Windows
    Extensions --> SimEngine
```

Sources: [setup.py:83-122](), [setup.py:284-323]()

### Dependencies Management

Dependencies are managed through requirements files and the `setup.py` script:

| File Path | Purpose |
|-----------|---------|
| etc/requirements.txt | Core dependencies |
| etc/requirements_dev.txt | Development dependencies |
| etc/requirements_talib.txt | TA-Lib dependencies |
| etc/requirements_blaze.txt | Blaze dependencies |

The `setup.py` script has special handling for:

- Parsing requirements with version constraints
- Converting pinned versions to lower bounds for installation
- Handling conditional dependencies based on Python version
- Special formatting for conda requirements

Sources: [setup.py:134-248]()

## Continuous Integration

### Travis CI (Linux)

Travis CI handles building and testing on Linux environments. The configuration is defined in [.travis.yml]().

#### Key Features

- **Matrix Testing**: Tests multiple Python versions with specific NumPy/SciPy combinations
- **Dependency Caching**: Caches pip and conda environments for faster builds
- **Environment Setup**:
  - Installs TA-Lib from source
  - Sets up Miniconda environment
  - Installs dependencies from requirements files
- **Testing**:
  - Runs flake8 for code style checking
  - Executes unit tests with nosetests
  - Reports test coverage with coveralls

#### Travis CI Workflow

```mermaid
sequenceDiagram
    participant GitHub
    participant Travis
    participant Environment
    participant Tests
    participant Coveralls
    
    GitHub->>Travis: Trigger build on push/PR
    Travis->>Environment: Install TA-Lib source
    Travis->>Environment: Setup Miniconda
    Travis->>Environment: Install dependencies
    Environment->>Tests: Run flake8
    Environment->>Tests: Run nosetests
    Tests->>Coveralls: Report coverage
    Tests->>Travis: Return test results
    Travis->>GitHub: Update build status
```

Sources: [.travis.yml:19-53](), [.travis.yml:54-59]()

### AppVeyor CI (Windows)

AppVeyor handles building and testing on Windows environments. The configuration is defined in [appveyor.yml]().

#### Key Features

- **Matrix Testing**: Tests Python 2.7, 3.4, and 3.5 on Windows
- **Environment Setup**:
  - Installs Miniconda using PowerShell scripts
  - Configures Visual Studio environment for C extensions
  - Installs dependencies from requirements files
- **Package Building**:
  - Builds conda packages
  - Tests installation in fresh environments
- **Deployment**:
  - Uploads successful builds from master branch to Anaconda repository

#### AppVeyor Workflow

```mermaid
sequenceDiagram
    participant GitHub
    participant AppVeyor
    participant Environment
    participant Tests
    participant Anaconda
    
    GitHub->>AppVeyor: Trigger build on push/PR
    AppVeyor->>Environment: Install Miniconda
    AppVeyor->>Environment: Setup VS environment
    AppVeyor->>Environment: Build conda packages
    AppVeyor->>Environment: Test package installation
    Environment->>Tests: Run flake8
    Environment->>Tests: Run nosetests
    Tests->>AppVeyor: Return test results
    Note over AppVeyor,Anaconda: If master branch & tests pass
    AppVeyor->>Anaconda: Upload conda packages
    AppVeyor->>GitHub: Update build status
```

Sources: [appveyor.yml:35-105](), [ci/appveyor/install.ps1](), [ci/make_conda_packages.py]()

## Continuous Deployment

### Conda Package Building

Conda packages are built during the CI process using:

1. **meta.yaml**: Defines package metadata, version, dependencies
2. **make_conda_packages.py**: Script that builds and uploads conda packages

The package building process includes:

- Setting Python and NumPy version based on the build matrix
- Building packages with conda-build
- Testing package installation in a fresh environment
- Uploading successful builds to Anaconda.org

```mermaid
flowchart TD
    AppVeyor["AppVeyor Build"]
    MakePackages["make_conda_packages.py"]
    CondaBuild["conda build"]
    MetaYaml["meta.yaml"]
    SetupPy["setup.py"]
    
    AppVeyor -->|"Calls"| MakePackages
    MakePackages -->|"Executes"| CondaBuild
    CondaBuild -->|"Uses"| MetaYaml
    MetaYaml -->|"Loads data from"| SetupPy
    
    CondaBuild -->|"Build package"| Package["Package Artifact"]
    Package -->|"Test install"| TestEnv["Test Environment"]
    TestEnv -->|"If tests pass &\nmaster branch"| Anaconda["Anaconda Repository"]
```

Sources: [ci/make_conda_packages.py:25-60](), [conda/zipline/meta.yaml](), [appveyor.yml:84-89]()

## Development Workflow

For developers contributing to Catalyst, the typical workflow integrates with this CI/CD system:

1. **Fork and Clone**: Developer forks the repository and clones it locally
2. **Feature Branch**: Create a feature branch for changes
3. **Local Testing**: Run tests locally before pushing
4. **Pull Request**: Create a PR to the main repository
5. **CI Verification**: Travis and AppVeyor automatically run tests
6. **Code Review**: Maintainers review the code and CI results
7. **Merge**: Changes are merged into master branch
8. **Deployment**: CI automatically builds and uploads packages for the master branch

## Environment Configuration

### Dependencies and Requirements

The most critical dependencies for building and testing are:

| Dependency | Purpose | Configuration Location |
|------------|---------|-------------------------|
| Cython | Used for compiling extension modules | setup.py |
| NumPy | Core numerical library | Various requirements files |
| TA-Lib | Technical analysis library | requirements_talib.txt |
| nose | Test runner | requirements_dev.txt |
| flake8 | Code style checker | requirements_dev.txt |
| coveralls | Coverage reporting | .travis.yml |
| conda | Package management | CI scripts |

Sources: [setup.py:271-283](), [.travis.yml:35-52](), [appveyor.yml:90-100]()

### Windows-Specific Build Environment

Building on Windows requires specific handling for C extension compilation:

- Uses specific Visual Studio versions based on Python version
- Configures environment variables for the compiler
- Uses helper scripts to set up the correct SDK version

These configurations are handled by:
- [ci/appveyor/run_with_env.cmd]()
- [ci/appveyor/vcvars64.bat]()

## Notifications and Reporting

Both CI systems are configured to report build status:

1. **Email Notifications**: On build success/failure
2. **Slack Notifications**: Team communication channel
3. **GitHub Status Updates**: Build status shown on PRs
4. **Coveralls**: Test coverage reports

Sources: [.travis.yml:60-67](), [appveyor.yml:107-109]()

## Common Issues and Troubleshooting

| Issue | Solution |
|-------|----------|
| Dependency conflicts | Check version pinning in requirements files |
| Cython build failures | Ensure correct compiler is installed |
| TA-Lib installation failures | Install from source or use conda |
| Test failures | Run tests locally to debug before pushing |
| Windows build issues | Check Visual Studio and SDK configuration |

## Conclusion

The Catalyst build and CI/CD system provides a robust infrastructure for ensuring code quality and simplifying the release process. It automates testing across multiple platforms and Python versions, and streamlines package deployment to Anaconda. Developers can contribute with confidence, knowing that their changes will be thoroughly tested before being merged.

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [appveyor.yml](appveyor.yml)
- [ci/appveyor/install.ps1](ci/appveyor/install.ps1)
- [ci/appveyor/run_with_env.cmd](ci/appveyor/run_with_env.cmd)
- [ci/appveyor/vcvars64.bat](ci/appveyor/vcvars64.bat)
- [ci/make_conda_packages.py](ci/make_conda_packages.py)
- [conda/zipline/meta.yaml](conda/zipline/meta.yaml)
- [docs/.gitignore](docs/.gitignore)
- [docs/CNAME](docs/CNAME)
- [setup.py](setup.py)

</details>



This document outlines the process and standards for contributing to the Catalyst project, an algorithmic trading backtester for crypto-assets. It provides guidance on setting up a development environment, code style expectations, testing procedures, and the contribution workflow.

## 1. Getting Started

Catalyst is built as an extension of the Zipline backtesting library, specifically adapted for cryptocurrency trading. Before contributing, ensure you understand the basic architecture as outlined in the [Core Architecture](#2) section.

Sources: [setup.py:285-318]()

### 1.1 Prerequisites

To contribute to Catalyst, you'll need:

- Python (supported versions: 2.7, 3.4, 3.5, 3.6)
- Git
- C/C++ compiler (for building Cython extensions)
- TA-Lib (for technical analysis functions)

Sources: [.travis.yml:7-10](), [appveyor.yml:22-38]()

### 1.2 Development Environment Setup

Setting up a development environment for Catalyst involves the following steps:

```mermaid
flowchart TD
    A["Fork and Clone Repository"] --> B["Install Dependencies"]
    B --> C["Install Development Requirements"]
    C --> D["Install TA-Lib"]
    D --> E["Install Catalyst in Development Mode"]
    E --> F["Run Tests to Verify Setup"]
```

1. **Fork and clone the repository**
   ```bash
   git clone https://github.com/YOUR-USERNAME/catalyst.git
   cd catalyst
   ```

2. **Install dependencies**
   ```bash
   pip install -r etc/requirements.txt
   ```

3. **Install development requirements**
   ```bash
   pip install -r etc/requirements_dev.txt
   ```

4. **Install TA-Lib requirements**
   ```bash
   pip install -r etc/requirements_talib.txt
   ```

5. **Install Catalyst in development mode**
   ```bash
   pip install -e .
   ```

6. **Verify your setup by running tests**
   ```bash
   cd tests && nosetests
   ```

Sources: [.travis.yml:45-52](), [appveyor.yml:92-100]()

## 2. Code Style and Standards

Catalyst follows specific code style guidelines to maintain consistency across the codebase.

### 2.1 Python Code Style

- The codebase adheres to PEP 8 style guidelines
- Code quality is enforced using flake8
- Run `flake8 catalyst tests` before submitting changes

### 2.2 Cython Code

Catalyst uses Cython for performance-critical components. When working with Cython code:

- Follow the same style guidelines as Python code
- Include proper type annotations
- Be mindful of memory management
- Provide Python fallbacks where appropriate

```mermaid
graph TD
    subgraph "Code Contribution Process"
        A["Write Code"] --> B["Run flake8"]
        B --> C["Run Tests"]
        C --> D["Document Changes"]
        D --> E["Submit PR"]
    end
```

Sources: [.travis.yml:56](), [appveyor.yml:105]()

## 3. Testing

Testing is essential for maintaining code quality in Catalyst. All contributions should include appropriate tests.

### 3.1 Running Tests

The project uses `nosetests` for running the test suite:

```bash
cd tests && nosetests
```

For coverage reporting:

```bash
nosetests --with-coverage --cover-package=catalyst
```

### 3.2 Writing Tests

When writing tests for your contributions:

- Place tests in the appropriate module within the `tests` directory
- Test both normal operation and edge cases
- Use appropriate fixtures and mocks
- Aim for high test coverage for new code

Sources: [.travis.yml:57](), [appveyor.yml:104]()

## 4. Continuous Integration

Catalyst uses multiple CI platforms to ensure code quality across different environments.

### 4.1 Travis CI (Linux/macOS)

Travis CI runs tests on Linux for Python 2.7 and 3.6. The build process includes:

1. Installing TA-Lib and dependencies
2. Running flake8 for code quality checks
3. Running the test suite
4. Reporting coverage to Coveralls

```mermaid
flowchart TD
    A["Push to GitHub"] --> B["Travis CI Build Triggered"]
    B --> C["Install Dependencies"]
    C --> D["Run Code Quality Checks"]
    D --> E["Run Tests"]
    E --> F["Report Coverage"]
    F --> G{{"Build Result"}}
    G -- "Success" --> H["Merge Ready"]
    G -- "Failure" --> I["Fix Issues"]
    I --> A
```

Sources: [.travis.yml:19-59]()

### 4.2 AppVeyor (Windows)

AppVeyor runs tests on Windows for Python 2.7, 3.4, and 3.5. The build process is similar to Travis but includes Windows-specific steps.

Sources: [appveyor.yml:55-105]()

## 5. Pull Request Workflow

The recommended workflow for contributing to Catalyst:

1. **Fork the repository** to your GitHub account
2. **Create a feature branch** for your changes
3. **Make your changes** following the coding standards
4. **Write tests** for your changes
5. **Run tests locally** to ensure they pass
6. **Submit a pull request** against the `master` branch of the main repository
7. **Respond to code review feedback** and make necessary adjustments

Sources: [appveyor.yml:107-109]()

## 6. Building Extensions

Catalyst includes several Cython extensions that need to be built. The extensions are defined in `setup.py` and include components for asset management, data processing, and simulation.

```mermaid
graph TD
    subgraph "Cython Extension Structure"
        A["setup.py"] --> B["Extension Definitions"]
        B --> C1["Assets (_assets.pyx)"]
        B --> C2["Adjustment (adjustment.pyx)"]
        B --> C3["Data Processing (_equities.pyx)"]
        B --> C4["Simulation (sim_engine.pyx)"]
        B --> C5["Window Specializations"]
    end
```

When developing extensions:

1. Modify the appropriate `.pyx` file
2. Rebuild the extensions with `python setup.py build_ext --inplace`
3. Test the changes thoroughly

Sources: [setup.py:93-122]()

## 7. Conda Package Building

Catalyst can be distributed as a conda package. The package building process is automated through CI.

### 7.1 Local Conda Build

To build Catalyst as a conda package locally:

1. Ensure you have conda-build installed
2. Run `conda build conda/zipline`
3. The package can be installed with `conda install --use-local enigma-catalyst`

Sources: [ci/make_conda_packages.py:29-36](), [conda/zipline/meta.yaml:1-41]()

## 8. Documentation

Good documentation is crucial for Catalyst. When contributing, please:

1. Add docstrings to all functions, classes, and methods
2. Update existing documentation to reflect your changes
3. Provide examples for new features
4. Use clear and concise language

Sources: [docs/CNAME:1]()

## 9. Licensing and Copyright

Catalyst is licensed under the Apache License 2.0. By contributing to the project, you agree to license your contributions under the same license.

Include the appropriate copyright and license headers in all new files:

```python
# Copyright [YEAR] Enigma MPC, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
```

Sources: [setup.py:3-15]()

## 10. Code Review Process

The code review process for Catalyst aims to maintain high code quality and consistency. After submitting a pull request:

1. Maintainers will review your code
2. Automated CI checks must pass
3. Feedback must be addressed
4. Once approved, your code will be merged

Remember that the code review process is meant to improve the quality of the codebase, so feedback should be viewed constructively.