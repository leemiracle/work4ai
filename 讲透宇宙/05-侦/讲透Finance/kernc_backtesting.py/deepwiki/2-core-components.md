<!-- source: DeepWiki mcp.deepwiki.com · repo kernc/backtesting.py · page 2 Core Components · fetched 2026-11-12 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/__init__.py](backtesting/__init__.py)
- [backtesting/backtesting.py](backtesting/backtesting.py)

</details>



## Purpose and Scope

This document provides an architectural overview of the core components that constitute the `backtesting.py` framework. It describes the primary classes, their responsibilities, and how they interact to simulate trading strategies.

For detailed information about individual components, see:
- [Backtest Class](#2.1) — Detailed documentation of the `Backtest` class, its initialization parameters, `run()`, `optimize()`, and `plot()` methods.
- [Strategy Class](#2.2) — Comprehensive guide to the `Strategy` base class, implementing `init()` and `next()` methods, and accessing data.
- [Data Structures (_Data, _Array, _Indicator)](#2.3) — Explain internal data structures that provide optimized access to OHLC data and indicators.
- [Order, Trade & Position Classes](#2.4) — Document the `Order`, `Trade`, and `Position` classes that represent trading primitives.
- [Broker System](#2.5) — Explain the internal `_Broker` simulator that executes orders, manages margin, and handles commissions.

## Architectural Overview

The backtesting framework is built around six primary components that work together to simulate trading. The system uses a progressive revelation pattern where data is revealed bar-by-bar to the strategy to prevent look-ahead bias.

**Component Architecture**

```mermaid
graph TB
    subgraph "User Layer"
        UserStrategy["User Strategy<br/>(extends Strategy)"]
    end
    
    subgraph "Core Framework [backtesting/backtesting.py]"
        Backtest["Backtest<br/>Lines 1096-1753<br/>Orchestrator"]
        Strategy["Strategy<br/>Lines 41-323<br/>Abstract Base Class"]
        Broker["_Broker<br/>Lines 743-1094<br/>Execution Simulator"]
        
        subgraph "Trading Primitives"
            Order["Order<br/>Lines 403-558"]
            Trade["Trade<br/>Lines 560-741"]
            Position["Position<br/>Lines 346-397"]
        end
        
        subgraph "Data Access [_util.py]"
            Data["_Data<br/>OHLC Access Wrapper"]
            Indicator["_Indicator<br/>Computed Values"]
        end
    end
    
    UserStrategy -.->|"extends"| Strategy
    Backtest -->|"creates"| Broker
    Backtest -->|"instantiates"| Strategy
    Backtest -->|"wraps"| Data
    
    Strategy -->|"accesses"| Data
    Strategy -->|"declares"| Indicator
    Strategy -->|"places orders via"| Broker
    Strategy -->|"queries"| Position
    
    Broker -->|"manages"| Order
    Broker -->|"executes into"| Trade
    Broker -->|"aggregates"| Position
    
    Order -->|"fills into"| Trade
    Trade -->|"contributes to"| Position
```

**Sources:** [backtesting/backtesting.py:41-1753](), [backtesting/_util.py:1-100]()

## Component Responsibilities

| Component | Definition | Responsibility | User-Facing |
|-----------|------------|----------------|-------------|
| `Backtest` | [backtesting/backtesting.py:1096-1753]() | Orchestrates the entire simulation, manages data iteration, and invokes strategy methods. | Yes |
| `Strategy` | [backtesting/backtesting.py:41-323]() | Abstract base class for user-defined trading logic (`init` and `next`). | Yes (extend) |
| `_Broker` | [backtesting/backtesting.py:743-1094]() | Simulates order execution, manages cash, margin, and commissions. | No (internal) |
| `Order` | [backtesting/backtesting.py:403-558]() | Represents a pending order with price levels (limit, stop, sl, tp). | Yes |
| `Trade` | [backtesting/backtesting.py:560-741]() | Represents an active or closed position with entry/exit details. | Yes |
| `Position` | [backtesting/backtesting.py:346-397]() | Aggregates all active trades to provide current position status. | Yes |
| `_Data` | [backtesting/_util.py:284-350]() | Optimized wrapper for OHLC data with progressive revelation. | No (internal) |
| `_Indicator` | [backtesting/_util.py:353-375]() | Array wrapper for computed indicator values. | No (internal) |

## Component Relationships

**Class Diagram**

```mermaid
classDiagram
    class Backtest {
        +DataFrame _data
        +Type~Strategy~ _strategy
        +partial _broker
        +run(**kwargs) Series
        +optimize(**kwargs) Series
        +plot() None
    }
    
    class Strategy {
        <<abstract>>
        +_Broker _broker
        +_Data _data
        +dict _params
        +init()* void
        +next()* void
        +I(func) ndarray
        +buy() Order
        +sell() Order
        +Property equity float
        +Property data _Data
        +Property position Position
        +Property orders Tuple
        +Property trades Tuple
    }
    
    class _Broker {
        +_Data _data
        +float _cash
        +List~Order~ orders
        +List~Trade~ trades
        +Position position
        +List~Trade~ closed_trades
        +new_order() Order
        +next() void
        -_process_orders() void
        -_open_trade() void
        -_close_trade() void
    }
    
    class Order {
        +float size
        +float limit
        +float stop
        +float sl
        +float tp
        +object tag
        +cancel() void
        +Property is_long bool
        +Property is_contingent bool
    }
    
    class Trade {
        +int size
        +float entry_price
        +float exit_price
        +int entry_bar
        +int exit_bar
        +object tag
        +close(portion) void
        +Property pl float
        +Property sl float
        +Property tp float
    }
    
    class Position {
        +Property size float
        +Property pl float
        +Property is_long bool
        +Property is_short bool
        +close(portion) void
    }
    
    Backtest "1" --> "1" _Broker : creates
    Backtest "1" --> "1" Strategy : instantiates
    Strategy "1" --> "1" _Broker : uses
    Strategy "1" --> "1" Position : queries
    _Broker "1" --> "1" Position : manages
    _Broker "1" --> "*" Order : holds
    _Broker "1" --> "*" Trade : holds
    Order "1" --> "0..1" Trade : parent_trade
    Position "1" --> "*" Trade : aggregates
```

**Sources:** [backtesting/backtesting.py:41-323](), [backtesting/backtesting.py:346-397](), [backtesting/backtesting.py:403-558](), [backtesting/backtesting.py:560-741](), [backtesting/backtesting.py:743-1094](), [backtesting/backtesting.py:1096-1753]()

## Execution Flow

The `Backtest.run()` method initiates the main simulation loop. It first computes indicators in `Strategy.init()` using the full dataset, then iterates through each bar, updating the `_Broker` and calling `Strategy.next()`.

**Backtest Execution Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Backtest
    participant Strategy
    participant _Broker
    participant _Data
    participant Order
    participant Trade
    
    User->>Backtest: __init__(data, StrategyClass, cash, ...)
    User->>Backtest: run(**params)
    
    Backtest->>_Data: _Data(dataframe)
    Backtest->>_Broker: _Broker(data, cash, ...)
    Backtest->>Strategy: StrategyClass(broker, data, params)
    
    Backtest->>Strategy: init()
    Strategy->>Strategy: I(SMA, data.Close, 20)
    Strategy-->>Backtest: indicators declared
    
    loop For each bar (start to len(data))
        Backtest->>_Data: _set_length(i + 1)
        Backtest->>_Broker: next()
        _Broker->>_Broker: _process_orders()
        
        loop For each Order in orders
            _Broker->>Order: check stop/limit hit
            alt Order fills
                _Broker->>Trade: _open_trade() or _close_trade()
                Trade-->>_Broker: trade created/closed
            end
        end
        
        _Broker-->>Backtest: equity updated
        
        Backtest->>Strategy: next()
        Strategy->>Strategy: trading logic
        
        alt Buy signal
            Strategy->>_Broker: buy(size, limit, sl, tp)
            _Broker->>Order: new Order created
            Order-->>Strategy: order reference
        end
        
        alt Close signal
            Strategy->>Trade: close()
            Trade->>_Broker: place close order
        end
    end
    
    Backtest->>Backtest: compute_stats(trades, equity)
    Backtest-->>User: pd.Series (results)
```

**Sources:** [backtesting/backtesting.py:1256-1369]()

## Component Initialization

The `Backtest` class serves as the factory for other components, passing configuration from its `__init__` method down to the `_Broker` and `Strategy`.

**Initialization Parameters**

```mermaid
graph LR
    subgraph "Backtest.__init__() [Lines 1180-1255]"
        BT_data["data: DataFrame<br/>OHLC + custom cols"]
        BT_strategy["strategy: Type[Strategy]<br/>Strategy subclass"]
        BT_cash["cash: float = 10_000"]
        BT_spread["spread: float = 0.0"]
        BT_commission["commission: float | tuple | callable"]
        BT_margin["margin: float = 1.0"]
        BT_flags["trade_on_close<br/>hedging<br/>exclusive_orders<br/>finalize_trades"]
    end
    
    subgraph "Strategy.__init__() [Lines 49-53]"
        ST_broker["broker: _Broker<br/>(provided by Backtest)"]
        ST_data["data: _Data<br/>(wrapped DataFrame)"]
        ST_params["params: dict<br/>(optimization params)"]
    end
    
    subgraph "_Broker.__init__() [Lines 744-774]"
        BR_data["data: _Data"]
        BR_cash["cash: float"]
        BR_commission["commission: callable"]
        BR_spread["spread: float"]
        BR_margin["margin: float"]
        BR_flags["trade_on_close<br/>hedging<br/>exclusive_orders"]
    end
    
    BT_data --> ST_data
    BT_strategy --> ST_broker
    BT_cash --> BR_cash
    BT_spread --> BR_spread
    BT_commission --> BR_commission
    BT_margin --> BR_margin
```

**Sources:** [backtesting/backtesting.py:49-53, 744-774, 1180-1255]()

## Key Design Patterns

### Progressive Data Revelation
To prevent look-ahead bias, the `_Data` wrapper (and the `_Indicator` arrays derived from it) hides future data points during the `Strategy.next()` loop.
- In `Strategy.init()`: Full data access is allowed for vectorized indicator computation [backtesting/backtesting.py:1262-1270]().
- In `Strategy.next()`: The internal `_Data._set_length(i + 1)` call restricts access to only the current and past bars [backtesting/backtesting.py:1306-1308]().

### Broker as Mediator
The `Strategy` does not execute trades directly. It places orders via the `_Broker` [backtesting/backtesting.py:216-268](). The `_Broker` manages the state of `orders`, `trades`, and `cash`, ensuring that margin requirements and commissions are correctly applied before a trade is opened [backtesting/backtesting.py:871-1041]().

### Shared Memory for Optimization
When running `Backtest.optimize()`, the framework can utilize a `SharedMemoryManager` to avoid copying large DataFrames between processes, significantly improving performance for large datasets [backtesting/backtesting.py:1632-1641]().

**Sources:** [backtesting/backtesting.py:216-268, 871-1041, 1262-1270, 1306-1308, 1632-1641](), [backtesting/_util.py:284-350]()

---

