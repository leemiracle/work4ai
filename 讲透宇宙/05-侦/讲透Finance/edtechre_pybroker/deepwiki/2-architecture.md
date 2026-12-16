<!-- source: DeepWiki mcp.deepwiki.com · repo edtechre/pybroker · page 2 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/locales/zh_CN/LC_MESSAGES/index.po](docs/locales/zh_CN/LC_MESSAGES/index.po)
- [docs/source/index.rst](docs/source/index.rst)
- [src/pybroker/__init__.py](src/pybroker/__init__.py)
- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



## Overview

PyBroker is organized into modular layers designed to provide a high-performance algorithmic trading framework with machine learning integration [README.md:14-18](). The `Strategy` class ([src/pybroker/strategy.py:50-51]()) acts as the central orchestrator, coordinating interactions between data acquisition, strategy execution, portfolio management, and performance analysis.

This page explains the high-level system architecture, component interactions, and design patterns. Because this is a parent page, detailed technical dives are delegated to specialized child pages:
- For primary framework objects, see [Core Components](#2.1).
- For market data transmission and transformation paths, see [Data Flow](#2.2).
- For memory layout and data encapsulation, see [Scope System](#2.3).

Sources: [src/pybroker/__init__.py:1-91](), [src/pybroker/strategy.py:114-1462]()

---

## Six-Layer Architecture

PyBroker's architecture separates concerns into distinct logical layers, preventing circular dependencies and ensuring clear boundaries between data providers, execution engines, and portfolio accounting.

**System Architecture Diagram**

```mermaid
graph TB
    subgraph UserInterface["User Interface Layer"]
        API["__init__.py<br/>Public API"]
    end
    
    subgraph StrategyExec["Strategy Execution Layer"]
        Strategy["Strategy<br/>strategy.py"]
        ExecContext["ExecContext<br/>context.py"]
        PosSizeContext["PosSizeContext<br/>context.py"]
    end
    
    subgraph DataMgmt["Data Management Layer"]
        DataSource["DataSource<br/>data.py"]
        Scope["Scope System<br/>scope.py"]
        Cache["Cache System<br/>cache.py"]
    end
    
    subgraph Analysis["Analysis Layer"]
        Indicator["Indicator<br/>indicator.py"]
        Model["ModelSource<br/>model.py"]
        Eval["EvalMetrics<br/>eval.py"]
    end
    
    subgraph Portfolio["Portfolio Layer"]
        PortfolioClass["Portfolio<br/>portfolio.py"]
        Orders["Order/Trade<br/>portfolio.py"]
    end
    
    subgraph Foundation["Foundation Layer"]
        Common["BarData/Enums<br/>common.py"]
        Config["StrategyConfig<br/>config.py"]
    end
    
    API --> Strategy
    Strategy --> ExecContext
    Strategy --> PosSizeContext
    Strategy --> DataSource
    Strategy --> PortfolioClass
    Strategy --> Eval
    
    ExecContext --> Scope
    ExecContext --> PortfolioClass
    
    DataSource --> Cache
    DataSource --> Common
    
    Scope --> Indicator
    Scope --> Model
    Scope --> Cache
    
    Indicator --> Common
    Model --> Common
    
    PortfolioClass --> Orders
    PortfolioClass --> Common
    
    Strategy --> Config
```

Sources: [src/pybroker/__init__.py:1-91](), [src/pybroker/strategy.py:807-1462](), [src/pybroker/context.py:1-844](), [src/pybroker/portfolio.py:1-1061]()

### Layer Summary

| Layer | Key Components | File(s) | Responsibility |
|-------|---------------|---------|----------------|
| **User Interface** | Public exports | `__init__.py` | Aggregates all public framework classes and functions |
| **Strategy Execution** | `Strategy`, `ExecContext`, `PosSizeContext` | `strategy.py`, `context.py` | Coordinates backtests, handles per-bar event loops and position sizing |
| **Data Management** | `DataSource`, scope modules, cache | `data.py`, `scope.py`, `cache.py` | Handles data ingestion, structured lookup scopes, and disk/memory caching |
| **Analysis** | `Indicator`, `ModelSource`, `EvalMetrics` | `indicator.py`, `model.py`, `eval.py` | Technical indicators, model training/prediction, and evaluation metrics |
| **Portfolio** | `Portfolio`, `Position`, `Order`, `Trade` | `portfolio.py` | Tracks cash, equity, positions, order execution, and trade lifecycles |
| **Foundation** | `BarData`, enums, `StrategyConfig` | `common.py`, `config.py` | Shared primitives, types, and configuration options |

Sources: [src/pybroker/__init__.py:9-78](), [src/pybroker/strategy.py:807-892](), [src/pybroker/context.py:32-396](), [src/pybroker/portfolio.py:287-1061]()

---

## Core Components

The primary objects powering PyBroker—`Strategy`, `Portfolio`, `ExecContext`, `DataSource`, `Indicator`, and `ModelSource`—collaborate during backtesting and walkforward analysis. The `Strategy` class orchestrates the overall simulation, delegating state management to `Portfolio` and providing user-defined execution logic access via `ExecContext`.

For detailed descriptions of component lifecycles, class attributes, and interactions, see [Core Components](#2.1).

Sources: [src/pybroker/strategy.py:807-1462](), [src/pybroker/context.py:32-396](), [src/pybroker/portfolio.py:287-1061]()

---

## Data Flow

Market data originates from built-in or custom `DataSource` providers, flows through caching mechanisms (`DataSourceCache`, `IndicatorCache`, `ModelCache`), and enters structured storage classes (`SymbolArrayStore`). During strategy execution, bar attributes, indicators, and model predictions are exposed safely through the scope system without lookahead bias.

For an end-to-end breakdown of how data travels from external APIs through intermediate scopes to strategy execution and performance metrics, see [Data Flow](#2.2).

Sources: [src/pybroker/data.py:1-569](), [src/pybroker/scope.py:223-746](), [src/pybroker/cache.py:1-180]()

---

## Scope System

PyBroker implements a hierarchical scope architecture (`StaticScope`, `ColumnScope`, `IndicatorScope`, `ModelInputScope`, `PredictionScope`, `PriceScope`, `IntervalScope`, and `PendingOrderScope`) to provide read-only access to time-series vectors. Under the hood, `SymbolArrayStore` manages NumPy array memory layouts to maximize calculation speed and vectorization efficiency.

For complete details on scope classes, memory layouts, and data access patterns, see [Scope System](#2.3).

Sources: [src/pybroker/scope.py:44-746]()

---

## Strategy Execution Lifecycle

The `Strategy` class manages the end-to-end execution flow [src/pybroker/strategy.py:807-1462](). During a backtest or walkforward run, bars are processed sequentially, checking stops, executing pre/post hooks, updating pending limit orders, and placing trades through the `Portfolio` engine.

**Strategy Lifecycle State Diagram**

```mermaid
stateDiagram-v2
    [*] --> Initialize: "Strategy(data_source, start_date, end_date)"
    
    Initialize --> Configure: "add_execution(fn, symbols, indicators, models)"
    Configure --> Configure: "set_before_exec_fn()"
    Configure --> Configure: "set_after_exec_fn()"
    Configure --> Configure: "set_pos_size_handler()"
    
    Configure --> FetchData: "backtest() or walkforward()"
    
    FetchData --> PrepareScope: "DataSource.query()"
    PrepareScope --> ComputeIndicators: "ColumnScope creation"
    ComputeIndicators --> TrainModels: "IndicatorsMixin.compute_indicators()"
    TrainModels --> InitPortfolio: "ModelsMixin.train_models()"
    
    InitPortfolio --> WalkforwardLoop: "Portfolio initialization"
    
    state WalkforwardLoop {
        [*] --> TrainWindow
        TrainWindow --> TestWindow: "Model training on subset"
        TestWindow --> NextWindow: "Backtesting on test set"
        NextWindow --> TrainWindow
        TestWindow --> [*]: "All windows complete"
    }
    
    WalkforwardLoop --> AggregateResults
    AggregateResults --> ComputeMetrics: "TestResult creation"
    ComputeMetrics --> Bootstrap: "EvalMetrics.compute()"
    Bootstrap --> ReturnResult: "Optional bootstrap analysis"
    
    ReturnResult --> [*]: "TestResult returned"
```

Sources: [src/pybroker/strategy.py:807-1462](), [src/pybroker/strategy.py:114-607]()

---

## Design Patterns and Principles

PyBroker's architecture relies on several foundational design patterns:
1. **Layered Architecture**: Strict unidirectional dependencies from higher user-facing modules down to foundation primitives [src/pybroker/strategy.py:807-1462]().
2. **Singleton State Management**: Global configuration, logging, and component registries managed by `StaticScope` [src/pybroker/scope.py:44-186]().
3. **Mixin Composition**: Separating `Strategy` capabilities into modular mixins (`BacktestMixin`, `WalkforwardMixin`, `EvaluateMixin`, `IndicatorsMixin`, `ModelsMixin`) [src/pybroker/strategy.py:114-1462]().
4. **Multi-Level Caching**: Disk-backed LRU caching for data sources, computed indicators, and trained models [src/pybroker/cache.py:1-180]().

Sources: [src/pybroker/strategy.py:807-1462](), [src/pybroker/scope.py:44-186](), [src/pybroker/cache.py:1-180]()

---

