<!-- source: DeepWiki mcp.deepwiki.com · repo scrtlabs/catalyst · page 1 Overview · fetched 2026-11-12 -->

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

