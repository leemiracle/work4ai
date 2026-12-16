<!-- source: DeepWiki mcp.deepwiki.com · repo nautechsystems/nautilus_trader · page 6 Backtesting System · fetched 2026-11-12 -->

# Backtesting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/adapters/sandbox/examples/databento_cme.rs](crates/adapters/sandbox/examples/databento_cme.rs)
- [crates/adapters/sandbox/src/config.rs](crates/adapters/sandbox/src/config.rs)
- [crates/adapters/sandbox/src/execution.rs](crates/adapters/sandbox/src/execution.rs)
- [crates/adapters/sandbox/src/python/config.rs](crates/adapters/sandbox/src/python/config.rs)
- [crates/adapters/sandbox/tests/integration/python.rs](crates/adapters/sandbox/tests/integration/python.rs)
- [crates/backtest/src/config.rs](crates/backtest/src/config.rs)
- [crates/backtest/src/engine.rs](crates/backtest/src/engine.rs)
- [crates/backtest/src/exchange.rs](crates/backtest/src/exchange.rs)
- [crates/backtest/src/execution_client.rs](crates/backtest/src/execution_client.rs)
- [crates/backtest/src/node.rs](crates/backtest/src/node.rs)
- [crates/backtest/src/python/config.rs](crates/backtest/src/python/config.rs)
- [crates/backtest/src/python/engine.rs](crates/backtest/src/python/engine.rs)
- [crates/execution/src/client/mod.rs](crates/execution/src/client/mod.rs)
- [crates/execution/src/python/latency.rs](crates/execution/src/python/latency.rs)
- [python/nautilus_trader/adapters/sandbox/__init__.pyi](python/nautilus_trader/adapters/sandbox/__init__.pyi)
- [python/tests/unit/adapters/sandbox/test_sandbox_factories.py](python/tests/unit/adapters/sandbox/test_sandbox_factories.py)

</details>



The Backtesting System enables the evaluation of trading strategies on historical market data within a high-fidelity simulation environment. This system simulates exchange behavior, including order matching, execution latency, and fee modeling, producing realistic execution conditions that mirror live trading. The same strategy code can be tested in backtests or deployed live, thanks to the system's design for architecture parity.

## Purpose and Scope

This page offers a high-level overview of NautilusTrader's backtesting infrastructure, illustrating how its components integrate and how users can conduct realistic historical simulations. Detailed technical documentation for each aspect of the backtesting system is available in dedicated child pages:

- [BacktestEngine Core](#6.1) — Covers the internal event loop, data processing phases, simulated venue settlement, deterministic time handling using `VirtualClock`, and the three-phase execution cycle involving data ingestion, exchange processing, and strategy dispatch. Details both the Python/Cython and Rust implementations.
- [BacktestNode and High-Level API](#6.2) — Describes orchestration via `BacktestNode` with support for multiple run configurations, data loading strategies, result aggregation and analysis, and the visualization framework including `PortfolioAnalyzer` tearsheets.
- [Simulated Exchange and Order Matching](#6.3) — Details the `SimulatedExchange` implementation, the `OrderMatchingEngine`, handling of different order types, queue position tracking, liquidity consumption mechanics, and bar simulation ordering.
- [Venue Configuration and Models](#6.4) — Explains configuration of venues via `BacktestVenueConfig` and models for fills (`FillModelHandle`), fees (`FeeModelHandle`), latency (`LatencyModelHandle`), and margin (`MarginModelHandle`).
- [Backtest Data Management](#6.5) — Documents data loading via `BacktestDataConfig`, streaming vs full loading modes, `StreamingFeatherWriter` for result capture, and utilities for data wrangling.
- [Backtesting Best Practices](#6.6) — Provides guidance on realistic backtesting practices, including data quality, fill and latency modeling, overfitting prevention, and the tutorial catalogue.

## System Architecture

NautilusTrader’s backtesting reuses many core components from the live trading system but replaces real-time data sources and venues with deterministic simulation components. This architecture ensures seamless transition from backtest to live mode with minimal code changes.

### Architecture Diagram: System Components and Interactions

```mermaid
graph TB
    subgraph "User_Code"
        Strategy["Strategy (Strategy Trait/Class)"]
        Actor["Actor (DataActor)"]
    end

    subgraph "Backtesting_Orchestration"
        BacktestNode["BacktestNode"]
        BacktestEngine["BacktestEngine"]
    end

    subgraph "Core_Engines"
        DataEngine["DataEngine"]
        ExecutionEngine["ExecutionEngine"]
        RiskEngine["RiskEngine"]
        Portfolio["Portfolio"]
        Cache["Cache"]
        MessageBus["MessageBus"]
    end

    subgraph "Simulation_Components"
        VirtualClock["VirtualClock (Deterministic Clock)"]
        SimulatedExchange["SimulatedExchange"]
        OrderMatchingEngine["OrderMatchingEngine"]
        FillModel["FillModelHandle"]
        FeeModel["FeeModelHandle"]
        LatencyModel["LatencyModelHandle"]
    end

    subgraph "Data_Sources"
        ParquetDataCatalog["ParquetDataCatalog (Historical Data)"]
        HistoricalData["Historical Market Data"]
    end

    BacktestNode --> BacktestEngine
    BacktestEngine --> DataEngine
    BacktestEngine --> ExecutionEngine
    BacktestEngine --> RiskEngine
    BacktestEngine --> Portfolio
    BacktestEngine --> Cache
    BacktestEngine --> VirtualClock

    DataEngine --> MessageBus
    ExecutionEngine --> MessageBus
    RiskEngine --> MessageBus
    MessageBus --> Strategy
    MessageBus --> Actor

    ExecutionEngine --> SimulatedExchange
    SimulatedExchange --> OrderMatchingEngine
    OrderMatchingEngine --> FillModel
    OrderMatchingEngine --> FeeModel
    SimulatedExchange --> LatencyModel

    ParquetDataCatalog --> HistoricalData
    HistoricalData --> BacktestEngine

    Strategy --> DataEngine
    Strategy --> ExecutionEngine

    Portfolio --> Cache
    DataEngine --> Cache
    ExecutionEngine --> Cache
```

### Shared Components vs Backtest-Specific

| Component Name       | Functionality                                      | Shared with Live Trading | Code Reference                               |
|----------------------|--------------------------------------------------|-------------------------|----------------------------------------------|
| DataEngine           | Routes market data to subscribers                 | Yes                     | [crates/data/src/engine.rs]()                 |
| ExecutionEngine      | Handles order lifecycle and execution              | Yes                     | [crates/execution/src/engine.rs]()            |
| RiskEngine           | Provides pre-trade validations                      | Yes                     | [crates/risk/src/engine.rs]()                  |
| Portfolio            | Tracks positions and computes PnL                   | Yes                     | [crates/portfolio/src/portfolio.rs]()         |
| Cache                | In-memory state management (orders, positions)     | Yes                     | [crates/common/src/cache.rs]()                  |
| MessageBus           | Publish-subscribe event distribution                | Yes                     | [crates/msgbus/src/mod.rs]()                    |
| BacktestEngine       | Orchestrates simulation event loop                   | No (Backtest only)       | [crates/backtest/src/engine.rs:96-125]()       |
| VirtualClock         | Deterministic time source for backtests              | No (Backtest only)       | [crates/common/src/clock.rs]()                  |
| SimulatedExchange    | Simulated venue with order matching and accounts    | No (Backtest only)       | [crates/backtest/src/exchange.rs:140-175]()    |
| OrderMatchingEngine  | Core order matching logic for simulation             | No (Backtest only)       | [crates/execution/src/matching_engine/mod.rs]() |

Sources: [crates/backtest/src/engine.rs:96-125](), [crates/backtest/src/exchange.rs:140-175](), [crates/execution/src/client/mod.rs:41-49]()

## Dual API Levels for Backtesting

### 1. Low-Level API: `BacktestEngine`

The `BacktestEngine` is the core Rust engine responsible for driving backtests [crates/backtest/src/engine.rs:84-96](). It exposes fine-grained control over simulation lifecycle: manual addition of venues, instruments, data streams, and strategies. The engine processes data chronologically using a deterministic timer, handles venue settlement with configurable fill, fee, and latency models, and triggers strategy callbacks as events arrive.

- Suitable when you want explicit control or to integrate custom data sources.
- Optimized for performance with Rust-native internals.
- Supports both full in-memory datasets and streaming data.

Use the Rust `BacktestEngine` directly or via the Python bindings (`PyBacktestEngine`) [crates/backtest/src/python/engine.rs:77-88]().

Sources: [crates/backtest/src/engine.rs:84-125](), [crates/backtest/src/python/engine.rs:77-88]()

### 2. High-Level API: `BacktestNode`

`BacktestNode` provides an orchestration layer to run catalog-driven backtests [crates/backtest/src/node.rs:39-43](), ideal for realistic and large dataset workflows. It manages multiple `BacktestEngine` instances based on user-supplied `BacktestRunConfig`s. It integrates with data catalogs to load historical data either fully or in streaming chunks, facilitating efficient memory usage.

- Supports managing many backtest configurations in parallel.
- Provides result aggregation, error handling, and lifecycle management.
- Supports integration with analytics tools like `PortfolioAnalyzer`.

Users typically prefer `BacktestNode` when running complex or batch backtests on large datasets.

Sources: [crates/backtest/src/node.rs:39-55]()

## Core Concepts in the Backtesting Loop

### BacktestEngine Event Loop Overview

The `BacktestEngine` advances through historical market data using a three-phase cycle for each event timestamp:

1. **Data Ingestion Phase**  
   Advance the simulation clock to the next event timestamp. Process all data for that timestamp and dispatch market data through the `DataEngine` to strategies and actors.
2. **Exchange Processing Phase**  
   Simulated exchanges receive data updates, process inbound order commands, execute order matching via `OrderMatchingEngine`, simulate fills and fees, apply latency models, and update accounts and positions.
3. **Strategy Dispatch Phase**  
   Strategy logic executes on newly received market data and order events, potentially submitting new trading commands back to the execution clients linked to simulated venues.

This cycle maintains deterministic execution order, accurate event timing, and consistent state transitions.

```mermaid
sequenceDiagram
    participant BE as BacktestEngine
    participant DE as DataEngine
    participant Strat as Strategy
    participant Exec as ExecutionEngine
    participant SE as SimulatedExchange

    BE->>BE: advance_clock_to_next_event()
    DE->>Strat: dispatch_market_data()
    Strat->>Exec: submit_orders()
    Exec->>SE: process_orders()
    SE->>SE: run_order_matching()
    SE-->>Exec: fill_events()
    Exec-->>Strat: notify_order_fills()
```

Sources: [crates/backtest/src/engine.rs:96-125]()

### Deterministic Behavior and Time Model

To ensure reproducible backtest results:

- The simulation clock advances only when data or timer events are processed, blocking time jumps during event execution.
- Fixed-point numeric types prevent floating-point nondeterminism.
- The single-threaded event loop ensures strict chronological and sequential processing of all events.

These guarantees enable precise replay and debugging of strategy behavior.

Sources: [crates/backtest/src/engine.rs:96-125]()

## Summary of Simulation Venue Configuration

The `SimulatedExchange` models a full venue simulation [crates/backtest/src/exchange.rs:121-140]():

- Supports multi-instrument order matching with a configurable `OrderMatchingEngine`.
- Uses flexible `FillModelHandle` and `FeeModelHandle` to simulate slippage, partial fills, and fee structures [crates/backtest/src/exchange.rs:159-161]().
- Can simulate message and execution latency (`LatencyModelHandle`) [crates/backtest/src/exchange.rs:161]().
- Maintains accounts, positions, order books, and pending orders within the simulation environment [crates/backtest/src/exchange.rs:140-175]().
- Supports various OMS types, order types, liquidation parameters, and trading rules.

Users configure simulated venues via `SimulatedVenueConfig` parameters exposed in the `BacktestEngine` and `BacktestNode` APIs.

Sources: [crates/backtest/src/exchange.rs:121-175](), [crates/backtest/src/config.rs:62-148]()

---

For details on each aspect of backtesting, please refer to the associated child pages covering:

- [BacktestEngine Core](#6.1)
- [BacktestNode and High-Level API](#6.2)
- [Simulated Exchange and Order Matching](#6.3)
- [Venue Configuration and Models](#6.4)
- [Backtest Data Management](#6.5)
- [Backtesting Best Practices](#6.6)

---

**Sources:**

- [crates/backtest/src/engine.rs:84-125]()
- [crates/backtest/src/exchange.rs:121-175]()
- [crates/backtest/src/node.rs:39-55]()
- [crates/backtest/src/python/engine.rs:77-88]()
- [crates/backtest/src/config.rs:62-148]()
- [crates/execution/src/client/mod.rs:41-49]()

---

