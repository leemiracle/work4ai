<!-- source: DeepWiki mcp.deepwiki.com · repo kernc/backtesting.py · page 1 Introduction to backtesting.py · fetched 2026-11-12 -->

# Introduction to backtesting.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [backtesting/__init__.py](backtesting/__init__.py)
- [setup.py](setup.py)

</details>



Backtesting.py is a Python framework for backtesting trading strategies against historical price data. This document provides a high-level overview of the framework's purpose, architecture, and key features, serving as an entry point for understanding the library before diving into specific components.

For installation instructions, see [Installation & Setup](#1.1). For a hands-on introduction, see [Quick Start Guide](#1.2).

## Purpose and Scope

Backtesting.py allows traders and quantitative analysts to:
- Define trading strategies in Python.
- Test these strategies using historical market data (OHLC).
- Evaluate performance with detailed statistics (Sharpe, Drawdown, etc.).
- Optimize strategy parameters using grid search or model-based optimization.
- Visualize results with interactive Bokeh charts.

The framework is designed to be simple to use yet powerful, with a focus on providing accurate simulations of how trading strategies would have performed historically.

Sources: [README.md:13-15](), [README.md:99-107](), [setup.py:12-13]()

## System Architecture

**Core Components and Data Flow**
```mermaid
graph TB
    subgraph UserLayer["User Layer"]
        UserStrategy["User Strategy<br/>(extends Strategy)"]
        OHLCV["pd.DataFrame<br/>(OHLCV data)"]
    end
    
    subgraph CoreEngine["Core Engine (backtesting.py)"]
        Backtest["Backtest"]
        Strategy["Strategy"]
        Broker["_Broker"]
        Data["_Data"]
    end
    
    subgraph TradingPrimitives["Trading Primitives"]
        Order["Order"]
        Trade["Trade"]
        Position["Position"]
    end
    
    subgraph Analysis["Analysis & Output"]
        Stats["compute_stats()"]
        Plot["plot()"]
        Optimize["optimize()"]
    end
    
    OHLCV --> Backtest
    UserStrategy -.->|"extends"| Strategy
    Backtest --> Data
    Backtest --> Broker
    Backtest --> Strategy
    
    Broker --> Order
    Order --> Trade
    Trade --> Position
    
    Backtest --> Stats
    Backtest --> Plot
    Backtest --> Optimize
    
    Data -.->|"provides"| Strategy
    Broker -.->|"executes"| Order
```

The architecture is organized around these core components defined in `backtesting/backtesting.py`:

1.  **`Strategy`** [backtesting/backtesting.py:40-323](): Abstract base class that users extend to define custom trading logic by implementing:
    *   `init()`: Called once to initialize indicators using the `Strategy.I()` method.
    *   `next()`: Called for each price bar to execute trading decisions via `buy()` and `sell()` methods.
2.  **`Backtest`** [backtesting/backtesting.py:1096-1597](): Orchestration class that:
    *   Accepts `pd.DataFrame` with OHLC data and a `Strategy` subclass.
    *   Provides `run()` method to execute the simulation.
    *   Provides `optimize()` method for parameter optimization.
    *   Provides `plot()` method for visualization.
3.  **`_Broker`** [backtesting/backtesting.py:743-1094](): Internal simulator that:
    *   Executes orders and manages the order queue.
    *   Tracks cash, equity, and margin.
    *   Applies commission and spread.
4.  **Trading Primitives**:
    *   **`Order`** [backtesting/backtesting.py:403-558](): Represents pending orders with limit/stop prices and SL/TP.
    *   **`Trade`** [backtesting/backtesting.py:560-741](): Represents filled orders with entry/exit prices and P&L tracking.
    *   **`Position`** [backtesting/backtesting.py:346-397](): Aggregates active trades to represent the current position.

Sources: [backtesting/backtesting.py:40-1597](), [backtesting/__init__.py:71-71]()

## Backtesting Process

**Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant Backtest
    participant Strategy
    participant Broker as "_Broker"
    participant Data as "_Data"
    
    User->>Backtest: "Backtest(data, Strategy, cash=10000)"
    User->>Backtest: "run(**params)"
    
    Backtest->>Data: "_Data(df)"
    Backtest->>Broker: "_Broker(data, cash, commission, ...)"
    Backtest->>Strategy: "Strategy(broker, data, params)"
    
    Backtest->>Strategy: "init()"
    Strategy->>Strategy: "self.I(indicator_func, ...)"
    Note over Strategy: "Declares indicators"
    
    loop "For each bar"
        Backtest->>Broker: "next()"
        Note over Broker: "Execute pending orders"
        
        Backtest->>Strategy: "next()"
        Strategy->>Strategy: "buy() / sell()"
        Strategy->>Broker: "new_order()"
    end
    
    Backtest->>Backtest: "compute_stats()"
    Backtest-->>User: "pd.Series (results)"
```

The execution process involves these stages:

1.  **Initialization** [backtesting/backtesting.py:1180-1254](): Validates input data and initializes the broker with cash and commission settings.
2.  **Strategy Initialization** [backtesting/backtesting.py:1310-1311](): Calls `Strategy.init()` where indicators are computed vectorially for efficiency.
3.  **Bar-by-Bar Simulation** [backtesting/backtesting.py:1324-1339](): Data is revealed gradually to the `next()` method, mimicking real-time trading.
4.  **Statistics Computation** [backtesting/backtesting.py:1361-1367](): Performance metrics are calculated, returning a `pd.Series` with 40+ metrics.

Sources: [backtesting/backtesting.py:1256-1369](), [README.md:56-91]()

## Basic Usage Example

Here's a simple example implementing a moving average crossover strategy:

```python
from backtesting import Backtest, Strategy
from backtesting.lib import crossover
from backtesting.test import SMA, GOOG

class SmaCross(Strategy):
    def init(self):
        price = self.data.Close
        self.ma1 = self.I(SMA, price, 10)  # Short-term MA
        self.ma2 = self.I(SMA, price, 20)  # Long-term MA

    def next(self):
        if crossover(self.ma1, self.ma2):
            self.buy()  # Long signal
        elif crossover(self.ma2, self.ma1):
            self.sell()  # Short signal

bt = Backtest(GOOG, SmaCross, commission=.002, exclusive_orders=True)
stats = bt.run()
bt.plot()
```

Sources: [README.md:28-52]()

## Key Features

### Core Framework
- **Blazing Fast Execution**: Optimized internal loops and vectorized indicator computation.
- **Order Types**: Support for Market, Limit, Stop-Limit, and Stop-Market orders [backtesting/backtesting.py:403-558]().
- **Flexible Commission**: Support for fixed or percentage-based commissions [backtesting/backtesting.py:751-762]().

### Extensions Library (`backtesting.lib`)
- **`TrailingStrategy`**: Support for trailing stop-losses [CHANGELOG.md:38-38]().
- **`FractionalBacktest`**: Support for trading fractional units [CHANGELOG.md:68-69]().
- **`MultiBacktest`**: Parallel execution across multiple datasets [CHANGELOG.md:39-40]().

### Optimization
- **Grid Search**: Exhaustive parameter exploration.
- **SAMBO**: Efficient model-based optimization [CHANGELOG.md:112-114]().
- **Parallelization**: Multi-process optimization support [backtesting/__init__.py:75-95]().

## Module Organization

| Module | Purpose |
|--------|---------|
| `backtesting/backtesting.py` | Core simulation engine, `Backtest` and `Strategy` classes. |
| `backtesting/lib.py` | Library of reusable strategies and utilities (e.g., `crossover`). |
| `backtesting/_plotting.py` | Bokeh-based visualization logic. |
| `backtesting/_stats.py` | Performance metric calculations. |
| `backtesting/_util.py` | Internal data structures like `_Data` and `_Array`. |

Sources: [backtesting/__init__.py:68-72](), [setup.py:33-37]()

## Next Steps

To learn more about specific components and features, see:
- [Installation & Setup](#1.1) — Environment configuration and dependencies.
- [Quick Start Guide](#1.2) — Hands-on tutorial with the `SmaCross` example.
- [Core Components](#2) — Deep dive into `Backtest`, `Strategy`, and `Broker`.
- [Strategy Development](#3) — Building indicators and optimization.

---

