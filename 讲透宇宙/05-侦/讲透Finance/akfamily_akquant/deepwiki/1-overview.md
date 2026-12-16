<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akquant · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/en/guide/mcp.md](docs/en/guide/mcp.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/llms.txt](docs/llms.txt)
- [docs/zh/guide/mcp.md](docs/zh/guide/mcp.md)
- [docs/zh/index.md](docs/zh/index.md)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [python/akquant/backtest/engine.py](python/akquant/backtest/engine.py)
- [python/akquant/mcp/__main__.py](python/akquant/mcp/__main__.py)
- [python/akquant/mcp/server.py](python/akquant/mcp/server.py)
- [python/akquant/strategy.py](python/akquant/strategy.py)
- [python/akquant/strategy_trading_api.py](python/akquant/strategy_trading_api.py)
- [tests/mcp_server/test_mcp_server.py](tests/mcp_server/test_mcp_server.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_strategy_extras.py](tests/test_strategy_extras.py)

</details>



This document provides a high-level introduction to AKQuant, a high-performance hybrid Rust-Python quantitative trading framework [README.md:25](). It explains the system's architecture, core value proposition, and how major components work together [README.md:25](). For specific implementation details of individual subsystems, refer to the linked child sections and pages.

Sources: [README.md:25](), [pyproject.toml:6-8]()

## Purpose and Scope

AKQuant is a next-generation quantitative research framework designed for professional traders and researchers [docs/en/index.md:7](). It utilizes a Rust core for execution efficiency and a Python interface for flexible strategy development [README.md:25]().

- The hybrid Rust-Python architecture and its benefits
- Core system components and their interactions
- The build and distribution pipeline via Maturin and PyPI
- Technology stack and dependencies

For detailed installation instructions and environment setup, see [Installation](#1.1). For getting started with a minimal strategy and running backtests, see [Quick Start](#1.2). To explore the full catalog of example scripts and capabilities, see [Examples Catalog](#1.3).

Sources: [README.md:25](), [pyproject.toml:1-114](), [docs/en/index.md:7]()

## What is AKQuant

AKQuant combines the performance of Rust with the flexibility of Python, significantly reducing Python-side overhead in event-driven backtests through its Rust-based matching engine [docs/en/index.md:14-15]().

### Core Value Proposition

| Feature | Description | Key Benefit |
|---------|-------------|-------------|
| **Hybrid Architecture** | Rust core engine exposed via PyO3 bindings [docs/en/index.md:55]() | Extreme performance without sacrificing ease of use |
| **Zero-Copy Data Access** | Data ingest (`add_arrays`) borrows NumPy buffers [docs/en/index.md:15]() | Eliminates memory copying overhead for historical data |
| **Event-Driven Engine** | `BinaryHeap`-based event queue management [docs/en/index.md:17]() | Precise order-of-execution control for complex strategies |
| **Built-in ML Support** | Walk-forward validation framework and ML adapters [README.md:28](), [docs/en/index.md:34-35]() | Prevents look-ahead bias and simplifies AI strategy development |
| **Production-Grade Risk** | Rust-layer `RiskManager` [docs/zh/index.md:15]() | Hard limits (T+1, capital) enforced at engine level [docs/en/index.md:26]() |
| **Factor Engine** | Polars-driven high-performance engine [README.md:30]() | Support for Alpha101-style formulas with parallel calculation |

Sources: [README.md:25-36](), [docs/en/index.md:14-49](), [docs/zh/index.md:11-18]()

## System Architecture

AKQuant follows a hybrid architecture where performance-critical components (matching, capital, risk control) are implemented in Rust (`src/lib.rs`, `src/engine.rs`) and exposed to Python through PyO3 [Cargo.toml:11-13](), [python/akquant/backtest/engine.py:30-42]().

### Diagram: High-Level Component Mapping (Natural Language to Code Entities)

```mermaid
graph TB
    subgraph "Python Layer"
        Strategy["Strategy Class<br/>(akquant.Strategy)"]
        run_backtest["run_backtest()<br/>(python/akquant/backtest/engine.py)"]
        FactorEngine["FactorEngine<br/>(Polars-based)"]
        QuantModel["QuantModel<br/>(python/akquant/strategy_ml.py)"]
    end
    
    subgraph "PyO3 Bridge Layer"
        pyo3["PyO3 Bindings<br/>(src/lib.rs)"]
    end
    
    subgraph "Rust Core Layer"
        Engine["Engine<br/>(src/engine.rs)"]
        Portfolio["Portfolio<br/>(src/portfolio.rs)"]
        HistoryBuffer["HistoryBuffer<br/>(src/history.rs)"]
        RiskManager["RiskManager<br/>(src/risk.rs)"]
        Pipeline["ProcessingPipeline<br/>(src/stages.rs)"]
        ExecutionClient["SimulatedExecutionClient<br/>(src/execution/simulated.rs)"]
    end
    
    subgraph "Build System"
        Cargo["Cargo.toml"]
        pyproject["pyproject.toml"]
        Maturin["Maturin Build"]
    end
    
    subgraph "External Dependencies"
        pandas["pandas/numpy"]
        polars["polars (Rust)"]
        rayon["rayon (Rust)"]
        sklearn["scikit-learn/PyTorch"]
    end
    
    Strategy --> run_backtest
    run_backtest --> pyo3
    FactorEngine --> Strategy
    QuantModel --> Strategy
    
    pyo3 --> Engine
    pyo3 --> Portfolio
    pyo3 --> HistoryBuffer
    
    Engine --> Pipeline
    Engine --> HistoryBuffer
    Engine --> RiskManager
    Pipeline --> ExecutionClient
    ExecutionClient --> Portfolio
    RiskManager --> Portfolio
    
    Cargo --> Maturin
    pyproject --> Maturin
    Maturin --> pyo3
    
    pandas --> run_backtest
    polars --> FactorEngine
    rayon --> Pipeline
```

Sources: [Cargo.toml:11-24](), [pyproject.toml:1-114](), [python/akquant/backtest/engine.py:30-42]()

### Diagram: Data Flow and Execution Path Entities

```mermaid
sequenceDiagram
    participant User as User Code
    participant API as run_backtest()<br/>(python/akquant/backtest/engine.py)
    participant Utils as load_bar_from_df()<br/>(python/akquant/normalize.py)
    participant PyO3 as PyO3 Bridge<br/>(src/lib.rs)
    participant Engine as Engine<br/>(src/engine.rs)
    participant Strategy as Strategy.on_bar()<br/>(python/akquant/strategy.py)
    participant Risk as RiskManager<br/>(src/risk.rs)
    participant Exec as SimulatedExecutionClient<br/>(src/execution/simulated.rs)
    
    User->>API: run_backtest(data, strategy, config)
    API->>Utils: load_bar_from_df(df)
    Utils->>PyO3: Convert to Rust Bar (add_arrays)
    
    API->>PyO3: Engine.new(config)
    
    loop For each Event (Bar/Tick/Timer)
        Engine->>PyO3: Dispatch Callbacks
        PyO3->>Strategy: on_order / on_trade
        PyO3->>Strategy: on_before_trading / on_portfolio_update
        PyO3->>Strategy: on_bar(bar) / on_tick(tick)
        
        Strategy-->>PyO3: buy / sell / order_target
        PyO3->>Risk: check_order(order)
        Risk-->>PyO3: OrderApproved
        PyO3->>Exec: submit_order(order)
        Exec-->>Strategy: (Asynchronous Result via on_trade)
    end
    
    Engine-->>API: BacktestResult
    API-->>User: result (Metrics, Trades, Positions)
```

Sources: [python/akquant/backtest/engine.py:30-42](), [python/akquant/strategy.py:31-38]()

## Core Subsystems Summary

AKQuant organizes its functionality into modular subsystems. For detailed architectural breakdowns, refer to [Architecture](#2).

- **Engine & Event Processing**: Event queue management via `BinaryHeap` and lifecycle hooks (`on_start`, `on_bar`, `on_stop`) [docs/en/index.md:17]().
- **Portfolio & Risk Management**: Independent portfolio accounting and the `RiskManager` enforcement layer [docs/en/index.md:19, 26]().
- **Data & Strategy**: High-performance `HistoryBuffer` rolling windows and the `Strategy` base class supporting flexible modeling [README.md:29](), [docs/en/index.md:79]().

Sources: [README.md:29](), [docs/en/index.md:17-28]()

## Child Pages Reference

- [Installation](#1.1) — Guide users through installing AKQuant via pip and setting up the development environment for both usage and contribution
- [Quick Start](#1.2) — Provide a minimal working example demonstrating how to create a simple strategy and run a backtest
- [Examples Catalog](#1.3) — Map the `examples/` directory (126 scripts including `strategies/` and `textbook/` subfolders) to features, showing which example demonstrates which capability

Sources: [pyproject.toml:39-104](), [Cargo.toml:15-40]()

---

