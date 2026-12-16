<!-- source: DeepWiki mcp.deepwiki.com · repo scrtlabs/catalyst · page 2 Core Architecture · fetched 2026-11-12 -->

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

