<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akquant · page 13 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/en/guide/strategy.md](docs/en/guide/strategy.md)
- [docs/en/reference/api.md](docs/en/reference/api.md)
- [docs/zh/guide/strategy.md](docs/zh/guide/strategy.md)
- [docs/zh/reference/api.md](docs/zh/reference/api.md)
- [python/akquant/akquant.pyi](python/akquant/akquant.pyi)
- [python/akquant/live/_facade.py](python/akquant/live/_facade.py)
- [python/akquant/live/_runner.py](python/akquant/live/_runner.py)
- [src/calendar/mod.rs](src/calendar/mod.rs)
- [src/calendar/python.rs](src/calendar/python.rs)
- [src/calendar/resolver.rs](src/calendar/resolver.rs)
- [src/calendar/schedule.rs](src/calendar/schedule.rs)
- [src/calendar/trading_calendar.rs](src/calendar/trading_calendar.rs)
- [src/context.rs](src/context.rs)
- [src/engine/core.rs](src/engine/core.rs)
- [src/engine/python.rs](src/engine/python.rs)
- [src/pipeline/stages/data.rs](src/pipeline/stages/data.rs)
- [src/pipeline/stages/mod.rs](src/pipeline/stages/mod.rs)
- [tests/test_session_config.py](tests/test_session_config.py)
- [tests/test_session_matching.py](tests/test_session_matching.py)
- [tests/test_session_resolver.py](tests/test_session_resolver.py)
- [tests/test_trading_day_lifecycle.py](tests/test_trading_day_lifecycle.py)

</details>



This glossary defines key terminology used throughout the AKQuant framework, including quantitative trading concepts, architectural components, data structures, and framework-specific terms, complete with source code pointers.

---

## Data Structures & Core Types

### Bar
A **Bar** (candlestick) represents aggregated market data for a specific time period (e.g., 1 minute, 1 day).
- **Fields**: `open`, `high`, `low`, `close`, `volume`.
- **Metadata**: `timestamp` (Unix nanoseconds), `symbol`, `freq`, `interval_start`.
- **Extensibility**: The `extra` field stores custom factors or adjusted prices.

**Code Entity**: `Bar` class in `python/akquant/akquant.pyi` and `src/model/mod.rs`.

Sources: `[python/akquant/akquant.pyi:224-235]()`, `[src/model/mod.rs:17]()`

### Tick
A **Tick** represents a single transaction or quote event without time aggregation.
- **Fields**: `timestamp`, `price`, `volume`, `symbol`.

**Code Entity**: `Tick` class in `python/akquant/akquant.pyi` and `src/model/mod.rs`.

Sources: `[python/akquant/akquant.pyi:237-247]()`, `[src/model/mod.rs:17]()`

### PositionEffect
Instructions on how an order should affect a position, essential for markets with explicit open/close rules (e.g., China Futures).
- **Values**: `Auto`, `Open`, `Close`, `CloseToday`, `CloseYesterday`.

**Code Entity**: `PositionEffect` enum in `python/akquant/akquant.pyi`.

Sources: `[python/akquant/akquant.pyi:108-121]()`, `[python/akquant/strategy_trading_api.py:4-15]()`

### TimeInForce
The duration for which an order remains active.
- **Values**: `GTC`, `IOC`, `FOK`, `Day`.

**Code Entity**: `TimeInForce` enum in `python/akquant/akquant.pyi`.

Sources: `[python/akquant/akquant.pyi:130-135]()`, `[python/akquant/strategy_trading_api.py:4-15]()`

### OrderReceipt
A handle returned immediately upon order submission, containing order IDs and metadata for tracking complex orders.

**Code Entity**: `OrderReceipt` in `python/akquant/gateway/order_receipt.py`.

Sources: `[python/akquant/gateway/order_receipt.py:6-32]()`, `[python/akquant/strategy_trading_api.py:181-200]()`

### FillMode / FillPolicy
Defines the execution timing and price assumptions for order matching (e.g., `NextOpen`, `CurrentClose`, `NextClose`).

**Code Entity**: `ExecutionMode` / `FillPolicy` in `python/akquant/akquant.pyi` and `src/model/mod.rs`.

Sources: `[python/akquant/akquant.pyi:108-114]()`, `[src/model/mod.rs:17]()`

---

## Execution & Pipeline Components

### PipelineRunner
The multi-stage event processing pipeline orchestrator in Rust that drives data distribution, strategy callbacks, risk checks, and execution matching.

**Code Entity**: `PipelineRunner` in `src/pipeline/mod.rs` and `src/engine/core.rs`.

Sources: `[src/engine/core.rs:26-30]`, `[src/pipeline/stages/mod.rs:1-15]()`

### StrategyHandler
A Rust trait that abstracts strategy callback dispatch (`on_bar`, `on_tick`, etc.), decoupling the core execution engine from Python implementations.

**Code Entity**: `StrategyHandler` and `PyStrategy` in `src/engine/strategy_handler.rs`.

Sources: `[src/engine/strategy_handler.rs:1-50]()`, `[src/engine/core.rs:30-40]()`

### StrategyContext
The runtime interface bridging strategies and the engine, providing trading APIs (`buy`, `sell`), history queries, and portfolio state.

**Code Entity**: `StrategyContext` in `python/akquant/akquant.pyi` and `src/context.rs`.

Sources: `[python/akquant/akquant.pyi:373-412]()`, `[src/context.rs:24-43]()`

### StrategySlot
A container for a strategy instance within the multi-strategy engine, enabling concurrent execution of multiple strategies.

**Code Entity**: `StrategySlot` struct in `src/engine/core.rs`.

Sources: `[src/engine/core.rs:81-85]()`, `[src/engine/python.rs:187-201]()`

### SettlementTask / SettlementManager
Internal engine components handling end-of-session and end-of-day clearing, margin calculations, and option/futures expiry handling.

**Code Entity**: `SettlementManager` in `src/settlement/mod.rs`.

Sources: `[src/engine/core.rs:34-36]()`, `[src/settlement/mod.rs:1-9]()`

### MarketModel
Defines market-specific trading semantics, such as T+1 settlement for stocks vs. T+0 for futures, handling rules and broker profiles.

**Code Entity**: `MarketModel` and `MarketManager` in `src/market/manager.rs`.

Sources: `[src/market/manager.rs:1-40]`, `[src/engine/core.rs:25-27]()`

---

## Data & Memory Management

### Zero-Copy
A memory access pattern where Python code reads historical data directly from Rust-managed memory buffers via the NumPy Buffer Protocol without copying.

Sources: `[README.md:25-30]()`, `[src/history/mod.rs:1-20]()`

### HistoryBuffer
A high-performance Rust circular buffer storing sliding windows of `Bar` or `Tick` data, backing `get_history()` calls.

**Code Entity**: `HistoryBuffer` in `src/history/mod.rs` and `src/engine/core.rs`.

Sources: `[src/history/mod.rs:10-50]`, `[src/engine/core.rs:24]()`

### WindowAggregator & BarGenerator
Utilities for real-time tick-to-bar aggregation and multi-timeframe window subscriptions.

**Code Entity**: `WindowAggregator` and `BarGenerator` in `src/data/`.

Sources: `[src/data/mod.rs:1-19]()`, `[src/context.rs:127]()`

### PrecomputedIndicator
Cached indicator values computed prior to strategy execution to speed up backtests.

Sources: `[src/indicator/mod.rs:1-40]()`, `[docs/zh/guide/strategy.md:10-25]()`

### DataFeedAdapter
A protocol defining how external data formats (CSV, Parquet, DataFrames) are ingested into the engine.

**Code Entity**: `DataFeedAdapter` protocol in `python/akquant/feed/`.

Sources: `[python/akquant/feed/adapter.py:1-40]()`, `[docs/zh/reference/api.md:99-105]()`

---

## Sessions & Time Management

### SessionResolver & TradingSession
Core calendar components that map timestamps and intervals to trading days and session states (`Continuous`, `OpeningAuction`, `Closed`, etc.).

**Code Entity**: `SessionResolver` and `TradingSession` in `src/calendar/resolver.rs` and `python/akquant/akquant.pyi`.

Sources: `[python/akquant/akquant.pyi:136-191]`, `[src/calendar/resolver.rs:1-50]()`

### TradingBlock
A time range representing a continuous trading window within a trading day.

**Code Entity**: `trading_blocks` in `SessionResolver` (`src/calendar/resolver.rs`).

Sources: `[python/akquant/akquant.pyi:181-186]`, `[src/calendar/resolver.rs:40-60]()`

### T+1 / T+0
Trading settlement rules: T+0 allows intraday buying and selling of the same shares/contracts; T+1 restricts selling shares bought today until the next trading day.

Sources: `[src/market/manager.rs:45-70]`, `[docs/zh/guide/strategy.md:15-30]()`

---

## Strategy Development & Configuration

### ParamModel
A schema DSL for declaring and validating strategy parameters, supporting automated grid search and parameter export.

**Code Entity**: `ParamModel` in `python/akquant/params.py`.

Sources: `[python/akquant/params.py:1-50]`, `[python/akquant/strategy.py:34]()`

### AnalyzerPlugin
A modular plugin protocol for running custom performance analysis, metrics collection, and reporting hooks during backtests.

**Code Entity**: `AnalyzerPlugin` interface in `python/akquant/analyzer/`.

Sources: `[python/akquant/analyzer/base.py:1-30]()`, `[docs/zh/reference/api.md:87]()`

### Sizer
Calculates order quantities based on capital, risk parameters, and strategy logic (e.g., `FixedSize`, `PercentSizer`).

**Code Entity**: `Sizer` in `python/akquant/sizer.py`.

Sources: `[python/akquant/sizer.py:1-40]()`, `[python/akquant/strategy.py:35]()`

### WarmStart
Engine state serialization (MessagePack) and restoration mechanism enabling live or backtest runs to resume from historical checkpoints.

**Code Entity**: `save_checkpoint` / `run_from_checkpoint` in `src/engine/python.rs`.

Sources: `[src/engine/python.rs:160-190]`, `[docs/zh/reference/api.md:161-175]()`

---

## Live Trading & Gateway Architecture

### GatewayBundle
Encapsulates market and trader gateway connections for broker integration.

**Code Entity**: `create_gateway_bundle` in `python/akquant/gateway/factory.py`.

Sources: `[python/akquant/live/_runner.py:30]`, `[python/akquant/gateway/factory.py:1-30]()`

### BrokerRuntime & BrokerStateCache
Manages the live execution thread, event bridge, and local caching of broker orders and positions.

**Code Entity**: `BrokerRuntime` in `python/akquant/gateway/broker_runtime.py`.

Sources: `[python/akquant/live/_runner.py:29]`, `[python/akquant/gateway/broker_runtime.py:1-40]()`

### LocalStopBook
Manages local stop and trailing stop orders when broker support is absent or insufficient.

**Code Entity**: `LocalStopBook` in `python/akquant/gateway/local_stops.py`.

Sources: `[python/akquant/live/_runner.py:32-37]()`, `[python/akquant/gateway/local_stops.py:1-30]()`

### MCP (Model Context Protocol)
An AI-assistance integration server (`akquant-mcp`) enabling LLMs to run backtests, fetch data, and inspect strategies.

Sources: `[CHANGELOG.md:12-28]()`, `[scripts/check_release.py:1-40]()`

### LWC (Lightweight Charts)
Visualization module providing interactive K-line charts, indicators, and strategy drawing overlays.

**Code Entity**: `lwc` module in `python/akquant/viz/`.

Sources: `[python/akquant/viz/lwc.py:1-50]`, `[CHANGELOG.md:41]()`

---

## Risk & Advanced Features

### RiskBudget
A constraint framework limiting strategy or portfolio-level notional exposure and daily drawdowns.

**Code Entity**: `RiskManager` and `RiskConfig` in `src/risk/mod.rs`.

Sources: `[src/risk/mod.rs:1-30]`, `[python/akquant/config.py:38-50]()`

### FactorEngine
A Polars-driven engine that evaluates vectorized Alpha101-style expressions with high performance.

Sources: `[README.md:30]`, `[docs/zh/index.md:130]()`

---

## Architecture Mappings

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_BAR["Bar / Candlestick Data"]
        NL_RISK["Risk Control Rules"]
        NL_MATCH["Order Matching Engine"]
        NL_CALENDAR["Trading Session & Calendar"]
    end

    subgraph "Code Entity Space"
        CE_BAR["python/akquant/akquant.pyi: Bar"]
        CE_RISK["src/risk/mod.rs: RiskManager"]
        CE_EXEC["src/execution/mod.rs: SimulatedExecutionClient"]
        CE_SESSION["src/calendar/resolver.rs: SessionResolver"]
    end

    NL_BAR --> CE_BAR
    NL_RISK --> CE_RISK
    NL_MATCH --> CE_EXEC
    NL_CALENDAR --> CE_SESSION
```

Sources: `[python/akquant/akquant.pyi:224]`, `[src/risk/mod.rs:1-10]`, `[src/execution/mod.rs:1-15]`, `[src/calendar/resolver.rs:1-25]()`

### System Pipeline and Component Flow

```mermaid
graph LR
    subgraph "Data Input"
        FEED["DataFeed / FeedAdapter"]
    end

    subgraph "Engine Processing Pipeline"
        DP["DataProcessor"]
        SP["StrategyHandler / PyStrategy"]
        CP["ExecutionProcessor"]
    end

    subgraph "State & Storage"
        HB["HistoryBuffer (Zero-Copy)"]
        PF["Portfolio & RiskManager"]
    end

    FEED --> DP
    DP --> HB
    DP --> SP
    SP --> CP
    CP --> PF
```

Sources: `[src/engine/core.rs:26-38]`, `[src/pipeline/stages/data.rs:18-35]()`