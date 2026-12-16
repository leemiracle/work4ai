<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 11 State Management · fetched 2026-11-12 -->

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/routes/__init__.py](jesse/routes/__init__.py)
- [jesse/services/general_info.py](jesse/services/general_info.py)
- [jesse/services/installer.py](jesse/services/installer.py)
- [jesse/services/jesse_trade.py](jesse/services/jesse_trade.py)
- [jesse/services/logger.py](jesse/services/logger.py)
- [jesse/services/notifier.py](jesse/services/notifier.py)
- [jesse/store/__init__.py](jesse/store/__init__.py)
- [jesse/store/state_app.py](jesse/store/state_app.py)
- [jesse/store/state_logs.py](jesse/store/state_logs.py)
- [jesse/store/state_orderbook.py](jesse/store/state_orderbook.py)
- [jesse/store/state_tickers.py](jesse/store/state_tickers.py)
- [jesse/store/state_trades.py](jesse/store/state_trades.py)

</details>



This document describes Jesse's centralized state management architecture, including the `Store` singleton, individual state objects, the `Router` system, and the global configuration dictionary. State management is responsible for maintaining the current state of all trading operations, market data, and system configuration during execution.

For information about how strategies interact with state during execution, see [Strategy Lifecycle](#3.2). For details on how positions and orders are managed within state, see [Position Management](#3.3) and [Order Management](#3.4).

---

## Overview of State Architecture

Jesse implements a singleton-based state management pattern where all application state is accessible through a single `store` object. This design ensures consistent state across all execution modes (backtesting, optimization, live trading) and provides a centralized location for state queries and mutations.

The state management system consists of four main components:

| Component | Purpose | Location |
|-----------|---------|----------|
| `store` | Central singleton aggregating all state objects | [jesse/store/__init__.py:42]() |
| State Objects | Specialized managers for different data types | [jesse/store/state_*.py]() |
| `router` | Manages routes and strategy assignments | [jesse/routes/__init__.py:9-159]() |
| `config` | Global configuration dictionary | [jesse/config.py]() |

```mermaid
graph TB
    subgraph "Store Singleton"
        Store["store<br/>(StoreClass instance)"]
    end
    
    subgraph "State Objects"
        AppState["store.app<br/>(AppState)"]
        CandlesState["store.candles<br/>(CandlesState)"]
        ExchangesState["store.exchanges<br/>(ExchangesState)"]
        PositionsState["store.positions<br/>(PositionsState)"]
        OrdersState["store.orders<br/>(OrdersState)"]
        ClosedTrades["store.closed_trades<br/>(ClosedTrades)"]
        LogsState["store.logs<br/>(LogsState)"]
        TickersState["store.tickers<br/>(TickersState)"]
        TradesState["store.trades<br/>(TradesState)"]
        OrderbookState["store.orderbooks<br/>(OrderbookState)"]
    end
    
    subgraph "Global Singletons"
        Router["router<br/>(RouterClass)"]
        Config["config<br/>(dict)"]
    end
    
    subgraph "Access Patterns"
        Strategies["Strategy Instances"]
        Services["Service Functions"]
        Helpers["Helper Functions"]
    end
    
    Store --> AppState
    Store --> CandlesState
    Store --> ExchangesState
    Store --> PositionsState
    Store --> OrdersState
    Store --> ClosedTrades
    Store --> LogsState
    Store --> TickersState
    Store --> TradesState
    Store --> OrderbookState
    
    Strategies -.reads.-> Store
    Services -.reads.-> Store
    Helpers -.reads.-> Store
    
    Strategies -.reads.-> Router
    Services -.reads.-> Router
    
    Strategies -.reads.-> Config
    Services -.reads.-> Config
```

**Sources:** [jesse/store/__init__.py:13-42](), [jesse/routes/__init__.py:9-159](), [jesse/config.py:3-3]()

---

## The Store Singleton

The `store` object is a singleton instance of `StoreClass` that aggregates ten specialized state objects. It is instantiated once at module import and remains accessible throughout the application's lifetime.

### StoreClass Structure

```mermaid
classDiagram
    class StoreClass {
        +AppState app
        +OrdersState orders
        +ClosedTrades closed_trades
        +LogsState logs
        +ExchangesState exchanges
        +CandlesState candles
        +PositionsState positions
        +TickersState tickers
        +TradesState trades
        +OrderbookState orderbooks
        +dict vars
        +reset()
    }
    
    class AppState {
        +int time
        +str session_id
        +list daily_balance
        +int starting_time
        +ExchangeApiKeys exchange_api_key
    }
    
    class CandlesState {
        +dict storage
        +dict initiated_pairs
    }
    
    class ExchangesState {
        +dict storage
    }
    
    class PositionsState {
        +dict storage
    }
    
    class OrdersState {
        +dict storage
    }
    
    class ClosedTrades {
        +list trades
    }
    
    StoreClass --> AppState
    StoreClass --> CandlesState
    StoreClass --> ExchangesState
    StoreClass --> PositionsState
    StoreClass --> OrdersState
    StoreClass --> ClosedTrades
```

**Sources:** [jesse/store/__init__.py:13-42]()

### Store Initialization and Reset

The store's `reset()` method reinitializes all state objects. This method is typically called at the beginning of each execution mode (backtest, optimization, live trading) to ensure a clean slate.

While the store handles the data, the `router.initiate()` method is responsible for validating routes before they are used to populate state. The router performs several critical validations:

1. **Duplicate Route Detection**: Ensures each exchange-symbol pair is traded only once [jesse/routes/__init__.py:29-41]().
2. **Quote Asset Consistency**: Verifies all trading routes use the same quote currency [jesse/routes/__init__.py:45-48]().
3. **Considering Sets**: Builds sets of all exchanges, symbols, and timeframes to update the global `config` [jesse/routes/__init__.py:72-79]().

| Validation | Purpose | Error Type |
|------------|---------|------------|
| Exchange-symbol uniqueness | Prevent conflicting strategy assignments | `exceptions.InvalidRoutes` |
| Quote asset uniformity | Enable accurate performance metrics | `exceptions.InvalidRoutes` |
| Timeframe inclusion | Ensure 1m candles always available | None (auto-added) |

**Sources:** [jesse/store/__init__.py:29-40](), [jesse/routes/__init__.py:18-80]()

---

## State Objects

For details, see [State Objects](#11.2).

### AppState
`AppState` maintains application-level metadata including simulation time, session identification, and portfolio balance tracking. It also stores API keys for live trading [jesse/store/state_app.py:6-23]().

### CandlesState
`CandlesState` manages OHLCV candle data. It uses `DynamicNumpyArray` for efficient storage and supports automatic timeframe generation [jesse/store/state_candles.py]().

### ExchangesState
`ExchangesState` stores exchange model instances that manage balance, margin calculations, and order validation [jesse/store/state_exchanges.py]().

### PositionsState
`PositionsState` maintains `Position` objects for each exchange-symbol combination, tracking entry price, quantity, and PNL [jesse/store/state_positions.py]().

### OrdersState
`OrdersState` manages active orders. Orders transition from this state to `ClosedTrades` once executed or cancelled [jesse/store/state_orders.py]().

### Tickers, Trades, and Orderbooks
These objects manage real-time market data streams primarily used in live trading:
- **TickersState**: Stores 24h price data [jesse/store/state_tickers.py:11-13]().
- **TradesState**: Aggregates individual trade ticks into 1-second chunks [jesse/store/state_trades.py:9-12]().
- **OrderbookState**: Maintains bid/ask snapshots [jesse/store/state_orderbook.py:8-11]().

**Sources:** [jesse/store/__init__.py:1-10](), [jesse/store/state_app.py:6-23]()

---

## Router System

For details, see [Store Architecture](#11.1).

The `router` singleton (instance of `RouterClass`) manages the mapping between exchange-symbol-timeframe combinations and strategy assignments [jesse/routes/__init__.py:9-11]().

```mermaid
graph TB
    subgraph "Router Structure"
        Router["router<br/>(RouterClass instance)"]
        Routes["routes: List[Route]"]
        DataRoutes["data_routes: List[Route]"]
    end
    
    subgraph "Route Object"
        Route["Route"]
        Exchange["exchange: str"]
        Symbol["symbol: str"]
        Timeframe["timeframe: str"]
        Strategy["strategy: str | class"]
    end
    
    Router --> Routes
    Router --> DataRoutes
    Routes --> Route
    DataRoutes --> Route
```

**Sources:** [jesse/routes/__init__.py:9-159](), [jesse/models/Route.py]()

---

## Configuration System

The global `config` dictionary provides centralized configuration management. It is divided into `env` (user-configurable) and `app` (runtime-managed) sections.

### Configuration Management

| Function | Purpose |
|----------|---------|
| `set_config()` | Updates configuration for a specific execution mode [jesse/config.py]() |
| `reset_config()` | Restores configuration to defaults [jesse/config.py]() |
| `jh.get_config()` | Safely retrieves config values with dot-notation [jesse/helpers.py:342-365]() |

**Sources:** [jesse/config.py](), [jesse/helpers.py:342-365]()

---

## State Lifecycle

### Initialization Sequence

1. **Route Initiation**: `router.initiate()` validates the user's routes [jesse/routes/__init__.py:18]().
2. **Store Reset**: `store.reset()` clears all previous state and creates new state object instances [jesse/store/__init__.py:29]().
3. **Storage Allocation**: Specialized states like `TickersState` and `OrderbookState` call `init_storage()` to allocate memory based on the initiated routes [jesse/store/state_tickers.py:15-19](), [jesse/store/state_orderbook.py:13-22]().

### State Isolation
Each execution mode (Backtest, Optimization, Live) calls `store.reset()`. This is critical in Optimization mode where multiple backtests run in sequence; isolation ensures that PNL or positions from Trial A do not affect Trial B [jesse/store/__init__.py:29-40]().

**Sources:** [jesse/store/__init__.py:29-40](), [jesse/routes/__init__.py:18-80](), [jesse/store/state_tickers.py:15-19]()

---

