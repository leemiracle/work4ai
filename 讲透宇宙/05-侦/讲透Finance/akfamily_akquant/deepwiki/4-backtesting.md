<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akquant · page 4 Backtesting · fetched 2026-11-12 -->

# Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/en/advanced/runtime_config.md](docs/en/advanced/runtime_config.md)
- [docs/zh/advanced/runtime_config.md](docs/zh/advanced/runtime_config.md)
- [pyproject.toml](pyproject.toml)
- [python/akquant/backtest/__init__.pyi](python/akquant/backtest/__init__.pyi)
- [python/akquant/backtest/engine.py](python/akquant/backtest/engine.py)
- [python/akquant/strategy.py](python/akquant/strategy.py)
- [python/akquant/strategy_trading_api.py](python/akquant/strategy_trading_api.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_strategy_extras.py](tests/test_strategy_extras.py)

</details>



## Purpose and Scope

This page provides an overview of the backtesting system in AKQuant, explaining the workflow from data preparation through strategy execution to results analysis. Backtesting in AKQuant is an event-driven simulation process that uses a high-performance Rust core to execute trading strategies against historical market data, ensuring realistic modeling of market microstructure and trading constraints.

As a parent page, this section introduces the core concepts and links to detailed child pages for specialized topics.

- For the `run_backtest` API specification and configuration parameters, see [run_backtest API](#4.1) and [Configuration](#4.2).
- For data loading, normalization, and adapters, see [Data Preparation](#4.3).
- For performance metrics, equity curves, and trade analysis, see [Results Analysis](#4.4).
- For the real-time event and observation system, see [Streaming API](#4.5).

---

## Backtesting Workflow

The AKQuant backtesting workflow consists of four main phases: data preparation, strategy definition, backtest execution, and results analysis.

Title: Backtest Execution Pipeline
```mermaid
graph LR
    DataSource["Data Source<br/>(DataFrame/CSV)"]
    LoadUtil["load_bar_from_df<br/>(python/akquant/utils/prepare.py)"]
    Bars["List[Bar]<br/>(python/akquant/akquant.pyi)"]
    Strategy["Strategy Class<br/>(python/akquant/strategy/base.py)"]
    RunBacktest["run_backtest()<br/>(python/akquant/backtest/engine.py)"]
    Engine["Engine<br/>(Rust Core)"]
    Result["BacktestResult<br/>(python/akquant/backtest/result.py)"]
    
    DataSource --> LoadUtil
    LoadUtil --> Bars
    Bars --> RunBacktest
    Strategy --> RunBacktest
    RunBacktest --> Engine
    Engine --> Result
    
    Result --> Analysis["Performance Metrics<br/>Trade Analysis<br/>Visualizations"]
```

**Sources:** [python/akquant/backtest/engine.py:321-450](), [python/akquant/akquant.pyi:246-280]()

---

## Core Components

The backtesting system integrates several key components across the Rust core and Python interface layers. The primary entry point is the `run_backtest` function [python/akquant/backtest/__init__.pyi:91-161]().

Title: System Entity Association
```mermaid
graph TB
    subgraph "Python Layer (akquant.backtest)"
        RunBacktest["run_backtest()<br/>Entry Point"]
        Strategy["Strategy Class<br/>on_bar callbacks"]
        LoadData["load_bar_from_df()<br/>Data loader"]
        Result["BacktestResult<br/>Metrics & Analysis"]
    end
    
    subgraph "PyO3 Bridge (akquant.akquant)"
        FFI["PyO3 Bindings<br/>Type conversion"]
        PyEngine["Engine Class"]
    end
    
    subgraph "Rust Core Engine"
        CoreEngine["Engine Struct<br/>Event queue"]
        Portfolio["Portfolio Struct<br/>Position tracking"]
        RiskManager["RiskManager Struct<br/>Order validation"]
        HistoryBuffer["HistoryBuffer Struct<br/>Zero-copy access"]
        ExecutionClient["SimulatedExecutionClient<br/>Order matching"]
    end
    
    RunBacktest --> PyEngine
    Strategy --> PyEngine
    LoadData --> PyEngine
    
    PyEngine --> CoreEngine
    CoreEngine --> Portfolio
    CoreEngine --> RiskManager
    CoreEngine --> HistoryBuffer
    CoreEngine --> ExecutionClient
    
    CoreEngine --> Result
```

**Sources:** [python/akquant/backtest/engine.py:26-72](), [python/akquant/akquant.pyi:198-244]()

### Component Roles

| Component | Layer | Primary Responsibility |
|-----------|-------|------------------------|
| `run_backtest` | Python | High-level API that orchestrates initialization, data feeding, and execution [python/akquant/backtest/__init__.pyi:91]() |
| `Strategy` | Python | User-defined trading logic; receives `on_bar`, `on_trade`, and `on_order` callbacks [python/akquant/strategy.py]() |
| `Engine` | Rust | High-performance event-driven core managing the simulation clock and event dispatching [python/akquant/akquant.pyi:16]() |
| `Portfolio` | Rust | Tracks `cash`, `margin`, `pnl`, and multi-asset `positions` [python/akquant/akquant.pyi:17]() |
| `BacktestResult` | Python | Aggregates results into `equity_curve`, `metrics_df`, and detailed audit logs [python/akquant/backtest/result.py]() |

**Sources:** [python/akquant/backtest/engine.py:321-450](), [python/akquant/akquant.pyi:198-222]()

---

## Execution Modes and Fill Policies

AKQuant supports multiple execution modes and fill policies that determine the pricing and timing of order matching. These are configured via the `execution_mode` and `fill_policy` parameters in the backtest configuration.

### Execution Modes
- `NextOpen`: Orders execute at the opening price of the next bar [python/akquant/backtest/fill_mode.py]().
- `CurrentClose`: Orders execute at the closing price of the current bar [python/akquant/backtest/fill_mode.py]().
- `NextClose`: Orders execute at the closing price of the next bar [python/akquant/backtest/fill_mode.py]().
- `NextAverage`: Orders execute at the OHLC average of the next bar [python/akquant/backtest/fill_mode.py]().
- `NextHighLowMid`: Orders execute at the midpoint of the next bar's High-Low range [python/akquant/backtest/fill_mode.py]().

For details on fill configuration and execution modes, see [Configuration](#4.2).

**Sources:** [python/akquant/backtest/engine.py:77-88](), [python/akquant/backtest/fill_mode.py]()

---

## Market Models and Broker Profiles

AKQuant implements market-specific trading rules through configurable templates and profiles. The `broker_profile` parameter in `run_backtest` allows selecting pre-defined configurations like `cn_stock_miniqmt` or `cn_stock_t1_low_fee` [docs/zh/advanced/runtime_config.md:193-219]().

### Broker Profile Templates
- **Commission & Tax**: `commission_rate`, `stamp_tax_rate`, `transfer_fee_rate` [docs/zh/advanced/runtime_config.md:210-215]().
- **Constraints**: `lot_size` (e.g., 100 for A-shares), `volume_limit_pct`, and `slippage` [docs/zh/advanced/runtime_config.md:210-215]().

### T+1 Trading Rule
The `t_plus_one` flag enforces sell restrictions where positions acquired today cannot be sold until the following trading day [docs/zh/advanced/runtime_config.md:210-215](). 

For full details on configuration options and broker profiles, see [Configuration](#4.2).

**Sources:** [python/akquant/backtest/engine.py:350-400](), [docs/zh/advanced/runtime_config.md:193-219]()

---

## Results and Analysis

A backtest returns a `BacktestResult` object containing comprehensive performance data and visualization tools.

### Performance Metrics & Outputs
- **Risk/Reward**: Sharpe ratio, Sortino ratio, Calmar ratio, and maximum drawdown [python/akquant/backtest/result.py]().
- **Trade Stats**: Win rate, profit factor, average PnL, and trade distribution [python/akquant/backtest/result.py]().
- **Curves & Logs**: Time-series equity curves, trade audit logs (`trades_df`), and order records (`orders_df`) [python/akquant/backtest/result.py]().

For detailed documentation on performance metrics, equity curves, benchmark analysis, and result merging, see [Results Analysis](#4.4).

**Sources:** [python/akquant/akquant.pyi:198-222](), [python/akquant/backtest/result.py]()

---

## Streaming and Observability

During execution, AKQuant can emit a stream of `BacktestStreamEvent` dictionaries for real-time observability and logging [python/akquant/backtest/__init__.pyi:69-76]().

- **Progress Tracking**: Monitoring the current sequence and timestamp of the simulation [python/akquant/backtest/engine.py:142-152]().
- **Real-time Events**: Capturing equity updates, order submissions, fills, and risk triggers via callback hooks [python/akquant/backtest/__init__.pyi:158]().

For detailed specification of event schemas, audit vs. observability modes, and versioning, see [Streaming API](#4.5).

**Sources:** [python/akquant/backtest/engine.py:142-152](), [python/akquant/backtest/__init__.pyi:69-76]()

---

## Summary

The AKQuant backtesting engine combines Rust's performance with Python's flexibility. By utilizing `run_backtest`, developers can simulate complex multi-asset strategies with realistic market constraints, zero-copy data access via `HistoryBuffer`, and professional-grade performance metrics.

For next steps, explore the child pages:
- [run_backtest API](#4.1)
- [Configuration](#4.2)
- [Data Preparation](#4.3)
- [Results Analysis](#4.4)
- [Streaming API](#4.5)

**Sources:** [python/akquant/backtest/engine.py:321-450](), [python/akquant/backtest/__init__.pyi:91-161]()

---

