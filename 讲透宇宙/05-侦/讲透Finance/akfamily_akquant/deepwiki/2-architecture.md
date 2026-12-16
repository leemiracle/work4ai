<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akquant · page 2 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/meta/architecture.md](docs/en/meta/architecture.md)
- [docs/zh/meta/architecture.md](docs/zh/meta/architecture.md)
- [src/analysis/live_stats.rs](src/analysis/live_stats.rs)
- [src/analysis/mod.rs](src/analysis/mod.rs)
- [src/analysis/result.rs](src/analysis/result.rs)
- [src/analysis/strategy_stats.rs](src/analysis/strategy_stats.rs)
- [src/analysis/tests.rs](src/analysis/tests.rs)
- [src/analysis/tracker.rs](src/analysis/tracker.rs)
- [src/engine/strategy_handler.rs](src/engine/strategy_handler.rs)
- [src/lib.rs](src/lib.rs)
- [src/pipeline/processor.rs](src/pipeline/processor.rs)
- [src/pipeline/runner.rs](src/pipeline/runner.rs)
- [src/statistics/mod.rs](src/statistics/mod.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of the AKQuant system architecture, emphasizing its hybrid Rust-Python design, event-driven pipeline, core components, data architecture, time management, and bar aggregation mechanisms. 

As a parent page, this document outlines the overarching design principles and structural relationships between modules. For deep technical details, implementation specifics, and advanced usage, please refer to the respective child pages:
- [Hybrid Rust-Python Design](#2.1)
- [Core Components](#2.2)
- [Event-Driven Pipeline](#2.3)
- [Data Architecture](#2.4)
- [Sessions, Calendars and Time](#2.5)
- [Bar Aggregation and Multi-Timeframe](#2.6)

---

## 2.1. Hybrid Rust-Python Design

AKQuant adopts a high-performance hybrid architecture where performance-critical components—such as event queues, numerical calculations, portfolio accounting, and order matching—are implemented in Rust (`src/lib.rs` [src/lib.rs:48-112]()). Python is utilized for strategy logic, data analysis pipelines, and visualization.

The bridge between Rust and Python is established using `PyO3` [src/lib.rs:1](), enabling seamless type conversion, zero-copy buffer borrowing, and high-speed execution without incurring heavy inter-process communication overhead.

```mermaid
graph TB
    subgraph PythonLayer["Python User Layer"]
        Strategy["Strategy Class & Callbacks"]
        PyAPI["Python API Facade (run_backtest)"]
    end

    subgraph BridgeLayer["PyO3 Interface Layer"]
        PyO3["PyO3 Bindings & Type Conversion ([src/lib.rs])"]
    end

    subgraph RustLayer["Rust Core Layer"]
        Engine["Engine ([src/engine/])"]
        History["HistoryBuffer ([src/history.rs])"]
        Risk["RiskManager ([src/risk/])"]
    end

    Strategy --> PyAPI
    PyAPI --> PyO3
    PyO3 --> Engine
    Engine --> History
    Engine --> Risk
```

For a comprehensive breakdown of the PyO3 bindings, zero-copy data sharing, and architectural trade-offs, see [Hybrid Rust-Python Design](#2.1).

Sources: [src/lib.rs:48-112]()

---

## 2.2. Core Components

The Rust core is structured around a set of decoupled managers and execution engines that handle the state of a backtest or live session. These components communicate via clean interfaces and channels.

```mermaid
graph LR
    Engine["Engine"] --> Portfolio["Portfolio"]
    Engine --> HistoryBuffer["HistoryBuffer"]
    Engine --> RiskManager["RiskManager"]
    Engine --> OrderManager["OrderManager"]
```

The main system components include:
- **Engine**: The central orchestrator managing event dispatching and loop control.
- **Portfolio**: Maintains cash balances, asset positions, and margin calculations.
- **HistoryBuffer**: Manages rolling historical data windows per symbol.
- **RiskManager**: Enforces pre-trade and post-trade risk controls based on configured rules.
- **OrderManager**: Tracks order states, lifecycle transitions, and execution reports.

For detailed documentation on these components and their interactions, see [Core Components](#2.2).

Sources: [src/lib.rs:4-28]()

---

## 2.3. Event-Driven Pipeline

AKQuant processes events through a multi-stage Rust pipeline (`PipelineRunner`) coordinated with strategy handlers (`StrategyHandler`) [src/pipeline/runner.rs:6-62](), [src/engine/strategy_handler.rs:47-64](). 

The pipeline separates concerns into distinct sequential phases:
1. **Data Stage**: Ingests and aligns incoming ticks, bars, or timer events.
2. **Strategy Stage**: Dispatches events (`StrategyCallback`) to user strategies and collects pending execution plans [src/engine/strategy_handler.rs:20-34]().
3. **Execution Stage**: Validates orders through risk checks and matches them via execution clients.
4. **Statistics & Cleanup**: Updates equity curves, performance metrics, and flushes audit logs.

```mermaid
graph TD
    Start[Event Dispatched] --> Data["Data Processing Stage"]
    Data --> Strategy["Strategy Handler (`invoke`)<br/>[src/engine/strategy_handler.rs]"]
    Strategy --> Execution["Execution & Risk Stage"]
    Execution --> Stats["Statistics & Cleanup<br/>[src/statistics/mod.rs]"]
```

For complete details on pipeline orchestration and stage mechanics, see [Event-Driven Pipeline](#2.3).

Sources: [src/pipeline/runner.rs:6-62](), [src/engine/strategy_handler.rs:20-64]()

---

## 2.4. Data Architecture

The data architecture is engineered for low latency and high throughput. It supports streaming parquet/CSV files, memory-mapped buffers, and columnar storage integrations [docs/zh/meta/architecture.md:52-54](). 

Key features include zero-copy array ingestion (`add_arrays`), efficient ring-buffer slicing via `HistoryBuffer`, and specialized feed adapters that normalize multi-source market feeds into unified internal representations.

For details on zero-copy access, data feeds, and columnar storage, see [Data Architecture](#2.4).

Sources: [docs/zh/meta/architecture.md:52-54]()

---

## 2.5. Sessions, Calendars and Time

Time management in quantitative trading requires rigorous handling of trading days, holidays, sessions, and timezones. AKQuant uses `SessionResolver`, `SessionSchedule`, and `TradingCalendar` to model market operating hours.

The system supports various session templates corresponding to different market models, such as `CN_STOCK`, `CN_FUTURES_NIGHT_23`, and `ALWAYS_OPEN`.

For documentation on trading-day lifecycles, timezones, and session templates, see [Sessions, Calendars and Time](#2.5).

Sources: [src/lib.rs:99]()

---

## 2.6. Bar Aggregation and Multi-Timeframe

To support multi-timeframe strategies and real-time resampling, AKQuant provides the `WindowAggregator` and `BarGenerator` primitives [src/lib.rs:78](), [src/lib.rs:100](). 

These components aggregate low-level tick data or base-timeframe bars into higher-level periodic candles, supporting window subscriptions and multi-timeframe feed APIs.

For an in-depth guide on tick-to-bar aggregation and window subscriptions, see [Bar Aggregation and Multi-Timeframe](#2.6).

Sources: [src/lib.rs:78](), [src/lib.rs:100]()

---

