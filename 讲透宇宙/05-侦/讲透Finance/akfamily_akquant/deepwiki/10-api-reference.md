<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akquant · page 10 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/en/guide/strategy.md](docs/en/guide/strategy.md)
- [docs/en/reference/api.md](docs/en/reference/api.md)
- [docs/zh/guide/strategy.md](docs/zh/guide/strategy.md)
- [docs/zh/reference/api.md](docs/zh/reference/api.md)
- [python/akquant/akquant.pyi](python/akquant/akquant.pyi)
- [src/context.rs](src/context.rs)
- [src/engine/core.rs](src/engine/core.rs)
- [src/engine/python.rs](src/engine/python.rs)
- [src/pipeline/stages/data.rs](src/pipeline/stages/data.rs)
- [src/pipeline/stages/mod.rs](src/pipeline/stages/mod.rs)
- [tests/test_trading_day_lifecycle.py](tests/test_trading_day_lifecycle.py)

</details>



## Purpose and Scope

This page provides complete API documentation for all public classes, functions, methods, and configuration objects in AKQuant. The API documentation is organized into categories that reflect the system's hybrid Rust-Python architecture:

- **Core Functions** ([Core Functions](#10.1)): Top-level entry points including `run_backtest`, `run_live`, `run_grid_search`, `run_walk_forward`, `run_from_checkpoint`, `save_checkpoint`, and `load_bar_from_df`.
- **Strategy Classes** ([Strategy Classes](#10.2)): Event-driven strategy development with `Strategy`, `StrategyContext`, `Indicator`, `Position`, and functional strategy APIs.
- **Data Models** ([Data Models](#10.3)): Market and trading structures (`Order`, `Trade`, `Bar`, `Tick`, `Instrument`, `ClosedTrade`, `InstrumentSnapshot`).
- **Configuration Objects** ([Configuration Objects](#10.4)): Declarative configuration via `BacktestConfig`, `StrategyConfig`, `InstrumentConfig`, `RiskConfig`, `ChinaFuturesConfig`, `ChinaOptionsConfig`, and `ChinaStockConfig`.
- **Enumerations** ([Enumerations](#10.5)): Type-safe constants for `OrderType`, `OrderStatus`, `OrderSide`, `FillMode`, `AssetType`, `TradingSession`, `TimeInForce`, and settlement/asset types.
- **Feed Adapters and Data Utilities** ([Feed Adapters and Data Utilities](#10.6)): API for `DataFeedAdapter` protocols, CSV/Parquet/Resampled/Replay adapters, `FeedSlice`, normalization, and schema utilities.

For practical usage examples and strategy patterns, see **Strategy Examples** [docs/zh/guide/strategy.md:1-60](). For conceptual explanations of the architecture, see **Architecture** [CHANGELOG.md:32-35]().

---

## API Architecture Overview

AKQuant's API is organized into two layers connected by a PyO3 bridge, enabling high-performance Rust execution with Python flexibility.

### Layer Structure Diagram

```mermaid
graph TB
    subgraph "Python User API Layer"
        RUN_BT["run_backtest()<br/>(python/akquant/backtest.py)"]
        STRATEGY["Strategy<br/>(python/akquant/strategy.py)"]
        POSITION["Position<br/>(python/akquant/strategy.py)"]
        UTILS["load_bar_from_df()<br/>(python/akquant/utils.py)"]
        OPTIMIZE["run_grid_search()<br/>run_walk_forward()"]
    end
    
    subgraph "PyO3 Bridge Layer"
        PYI["akquant.pyi<br/>Type Stubs<br/>(python/akquant/akquant.pyi)"]
    end
    
    subgraph "Rust Core API"
        ENGINE["Engine<br/>(src/engine/core.rs)"]
        STRAT_CTX["StrategyContext<br/>(src/context.rs)"]
        BAR["Bar<br/>(src/model/market_data.rs)"]
        ORDER["Order<br/>(src/model/order.rs)"]
        TRADE["Trade<br/>(src/model/order.rs)"]
        INSTRUMENT["Instrument<br/>(src/model/instrument.rs)"]
        PORTFOLIO["Portfolio<br/>(src/portfolio/portfolio.rs)"]
        RISK_MGR["RiskManager<br/>(src/risk/risk_manager.rs)"]
    end
    
    RUN_BT --> ENGINE
    STRATEGY --> STRAT_CTX
    POSITION --> STRAT_CTX
    UTILS --> BAR
    
    PYI -.->|"Type Hints"| RUN_BT
    PYI -.->|"Type Hints"| STRATEGY
    
    ENGINE --> PORTFOLIO
    ENGINE --> RISK_MGR
    STRAT_CTX --> ENGINE
    STRAT_CTX --> PORTFOLIO
    STRAT_CTX --> ORDER
    STRAT_CTX --> TRADE
```

**Sources:** [python/akquant/akquant.pyi:1-100](), [src/engine/core.rs:157-192](), [src/context.rs:24-44]()

---

## API Entry Points Map

This diagram maps user-facing API calls to the underlying implementation components, including strategy handlers and execution clients.

```mermaid
graph LR
    subgraph "User Code"
        USER_CALL["result = run_backtest(data, strategy, ...)"]
        USER_WARM["result = run_from_checkpoint(path, ...)"]
        USER_STRAT["class MyStrategy(Strategy):<br/>  def on_bar(self, bar):<br/>    self.buy(quantity=100)"]
    end
    
    subgraph "Python API"
        RUN_BACKTEST["run_backtest()"]
        RUN_WARM["run_from_checkpoint()"]
        STRATEGY_CLASS["Strategy"]
    end
    
    subgraph "Rust Bridge"
        ENGINE_PY["Engine Methods<br/>(src/engine/python.rs)"]
        STRAT_HANDLER["StrategyHandler<br/>(src/engine/strategy_handler.rs)"]
        CTX_BUY["StrategyContext::buy()<br/>(src/context.rs)"]
    end
    
    subgraph "Rust Core"
        ENGINE_IMPL["Engine<br/>(src/engine/core.rs)"]
        PIPELINE["PipelineRunner<br/>(src/pipeline/mod.rs)"]
        EXEC_CLIENT["SimulatedExecutionClient<br/>(src/execution/mod.rs)"]
    end
    
    USER_CALL --> RUN_BACKTEST
    USER_WARM --> RUN_WARM
    USER_STRAT --> STRATEGY_CLASS
    
    RUN_BACKTEST --> ENGINE_PY
    RUN_WARM --> ENGINE_PY
    
    STRATEGY_CLASS --> CTX_BUY
    
    ENGINE_PY --> ENGINE_IMPL
    ENGINE_IMPL --> PIPELINE
    CTX_BUY --> ENGINE_IMPL
    PIPELINE --> STRAT_HANDLER
    STRAT_HANDLER --> EXEC_CLIENT
```

**Sources:** [src/engine/python.rs:34-212](), [src/engine/strategy_handler.rs:1-50](), [src/pipeline/mod.rs:1-6]()

---

## Quick Reference Tables

### Core Functions

| Function | Definition | Purpose |
|----------|------------|---------|
| `run_backtest()` | [docs/zh/reference/api.md:14-95]() | Main backtest entry point |
| `run_live()` | [docs/zh/reference/api.md:7-9]() | Live / paper trading runner |
| `run_grid_search()` | [docs/zh/reference/api.md:102-119]() | Parallel parameter optimization |
| `run_walk_forward()` | [docs/zh/reference/api.md:135-153]() | Rolling sample optimization and validation |
| `run_from_checkpoint()` | [docs/zh/reference/api.md:166-173]() | Resume execution from a saved checkpoint |
| `save_checkpoint()` | [tests/test_trading_day_lifecycle.py:17-17]() | Persist engine state snapshot to disk |

**Sources:** [docs/zh/reference/api.md:14-173](), [tests/test_trading_day_lifecycle.py:17-17]()

### Primary Strategy API Methods

| Method | Definition | Purpose |
|--------|------------|---------|
| `on_bar(bar)` | [docs/zh/guide/strategy.md:27-27]() | Core trading logic callback |
| `on_tick(tick)` | [docs/zh/guide/strategy.md:28-28]() | High-frequency/order book callback |
| `on_cross_section()` | [docs/zh/guide/strategy.md:34-34]() | Cross-sectional rebalancing hook |
| `buy(symbol, ...)` | [src/engine/core.rs:32-38]() | Submit buy order via strategy handler |
| `sell(symbol, ...)` | [src/engine/core.rs:32-38]() | Submit sell order via strategy handler |
| `order_target_percent()` | [docs/zh/guide/strategy.md:88-88]() | Target-based position management |
| `get_history(...)` | [docs/zh/guide/strategy.md:83-83]() | Historical data access interface |
| `schedule_daily()` | [docs/en/guide/strategy.md:36-36]() | Register recurring daily events |

**Sources:** [docs/zh/guide/strategy.md:20-90](), [src/engine/core.rs:32-38]()

### Core Data Models

| Class | Definition | Key Fields |
|-------|------------|------------|
| `Bar` | [src/model/market_data.rs:27-27]() | `open`, `high`, `low`, `close`, `volume`, `extra` |
| `Tick` | [python/akquant/akquant.pyi:252-273]() | `timestamp`, `symbol`, `last_price`, `volume` |
| `Order` | [src/model/order.rs:27-27]() | `id`, `side`, `order_type`, `status`, `quantity` |
| `Trade` | [src/model/order.rs:27-27]() | `order_id`, `quantity`, `price`, `commission` |
| `Instrument` | [src/model/instrument.rs:1-50]() | `symbol`, `asset_type`, `multiplier`, `margin_ratio` |

**Sources:** [src/model/market_data.rs:27-27](), [src/model/order.rs:27-27](), [python/akquant/akquant.pyi:252-363]()

---

## Strategy Development API

The `Strategy` base class provides the primary interface for users, wrapping the low-level `StrategyContext` and utilizing `StrategyHandler` internally [src/engine/core.rs:32-38]().

### Strategy Lifecycle
Strategies progress through lifecycle stages such as `__init__`, `on_start`, `on_resume`, `on_bar`, `on_tick`, `on_pre_open`, `on_before_trading`, `on_after_trading`, `on_expiry`, and `on_stop` [docs/zh/guide/strategy.md:20-40]().

For details, see [Strategy Classes](#10.2).

**Sources:** [docs/zh/guide/strategy.md:20-60](), [src/engine/core.rs:32-38]()

---

## Configuration and Risk

AKQuant employs a structured configuration framework supporting various asset classes and risk parameters.

- **BacktestConfig / StrategyConfig**: Environment and strategy variables [docs/zh/reference/api.md:64-67]().
- **RiskConfig**: Pre-trade risk manager rules, including position limits and daily loss constraints [src/context.rs:26-37]().
- **ChinaFuturesConfig / ChinaOptionsConfig / ChinaStockConfig**: Market-specific presets.

For details, see [Configuration Objects](#10.4).

**Sources:** [docs/zh/reference/api.md:64-67](), [src/context.rs:26-37]()

---

## Data and Feed Utilities

Data is processed via adapters and protocol definitions.
- `DataFeedAdapter`: Protocol for loading customized data sources.
- CSV, Parquet, Resampled, and Replay adapters for historical streaming.
- Normalization and schema utilities [tests/test_trading_day_lifecycle.py:58-74]().

For details, see [Feed Adapters and Data Utilities](#10.6).

**Sources:** [docs/en/reference/api.md:99-103](), [tests/test_trading_day_lifecycle.py:58-74]()

---

