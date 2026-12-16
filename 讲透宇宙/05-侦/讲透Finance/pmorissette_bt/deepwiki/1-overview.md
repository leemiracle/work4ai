<!-- source: DeepWiki mcp.deepwiki.com · repo pmorissette/bt · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [bt/__init__.py](bt/__init__.py)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page introduces **bt**, a flexible backtesting framework for Python used to test quantitative trading strategies. This overview covers the framework's purpose, architecture, key features, and how the major components relate to each other. For detailed installation instructions, see [Installation and Setup](#2). For in-depth explanations of individual components, see [Core Architecture](#3), [Algorithms](#4), and [Backtesting Engine](#5).

**Sources:** [README.md:1-114](), [docs/source/index.rst:1-100]()

---

## What is bt?

**bt** is a Python backtesting framework designed to test quantitative trading strategies by running them against historical data. The framework enables rapid development of complex trading strategies by providing modular, reusable, and composable building blocks called **Algos**. These Algos can be combined in various ways to create strategies ranging from simple buy-and-hold portfolios to sophisticated multi-asset allocation systems with risk management.

The framework is built on top of [ffn](https://github.com/pmorissette/ffn), a financial function library for Python, and integrates seamlessly with the Python data science ecosystem (pandas, numpy, matplotlib).

**Current Status:** Version 1.1.2, Beta stage

**Sources:** [setup.py:26-35](), [README.md:13-30](), [docs/source/index.rst:4-22]()

---

## Key Features

| Feature | Description | Primary Components |
|---------|-------------|-------------------|
| **Tree Structure** | Hierarchical organization of strategies and securities enabling portfolio composition and aggregation | `Node`, `Strategy`, `Security` in [bt/core.py]() |
| **Algorithm Stacks** | Modular, composable logic blocks that execute in sequence to implement strategy rules | `Algo`, `AlgoStack` in [bt/core.py](), algorithms in [bt/algos.py]() |
| **Fixed Income Support** | Specialized securities with coupon payments, notional weighting, and lifecycle management | `FixedIncomeStrategy`, `CouponPayingSecurity` in [bt/core.py]() |
| **Transaction Cost Modeling** | Commission functions and time-varying bid/offer spreads for realistic execution simulation | `Backtest` class in [bt/backtest.py]() |
| **Performance Analysis** | Comprehensive statistics and visualization tools built on ffn | `Result` class in [bt/backtest.py]() |
| **Flexible Data Integration** | Support for pandas DataFrames and additional data sources (coupons, risk measures) | Data handling in [bt/backtest.py]() |

**Sources:** [README.md:32-53](), [docs/source/index.rst:35-68](), [bt/__init__.py:1-9]()

---

## High-Level Architecture

The bt framework is organized into three primary layers, each serving a distinct purpose:

```mermaid
graph TB
    subgraph "Layer 1: Core Infrastructure"
        Node["Node<br/>(bt.core.Node)<br/>Tree structure base"]
        StrategyBase["StrategyBase<br/>(bt.core.StrategyBase)<br/>Capital management"]
        SecurityBase["SecurityBase<br/>(bt.core.SecurityBase)<br/>Asset tracking"]
        Algo["Algo<br/>(bt.core.Algo)<br/>Algorithm interface"]
        AlgoStack["AlgoStack<br/>(bt.core.AlgoStack)<br/>Algorithm sequencer"]
    end
    
    subgraph "Layer 2: Algorithm Library"
        FlowControl["Flow Control<br/>RunMonthly, RunWeekly<br/>Or, Not, Require"]
        Selection["Selection<br/>SelectAll, SelectN<br/>SelectMomentum, SelectWhere"]
        Weighting["Weighting<br/>WeighEqually, WeighInvVol<br/>WeighERC, WeighMeanVar"]
        Execution["Execution<br/>Rebalance, SetNotional<br/>ClosePositions, RollPositions"]
    end
    
    subgraph "Layer 3: Execution Engine"
        Backtest["Backtest<br/>(bt.backtest.Backtest)<br/>Configuration"]
        RunFunc["run()<br/>(bt.backtest.run)<br/>Execution loop"]
        Result["Result<br/>(bt.backtest.Result)<br/>Performance metrics"]
    end
    
    Node --> StrategyBase
    Node --> SecurityBase
    Algo --> AlgoStack
    
    StrategyBase -.->|"executes"| AlgoStack
    AlgoStack -.->|"contains"| FlowControl
    AlgoStack -.->|"contains"| Selection
    AlgoStack -.->|"contains"| Weighting
    AlgoStack -.->|"contains"| Execution
    
    Backtest -->|"configures"| StrategyBase
    Backtest -->|"runs via"| RunFunc
    RunFunc -->|"produces"| Result
```

**Sources:** [bt/__init__.py:4-7](), [setup.py:52]()

---

## Core Modules

The framework is distributed as a single package with three primary modules:

### Module Structure

```mermaid
graph LR
    BTInit["bt/__init__.py<br/>Public API"]
    
    subgraph "bt.core Module"
        CorePy["bt/core.py<br/>Cython-optimizable"]
        CoreClasses["Classes:<br/>Node, Algo, AlgoStack<br/>Strategy, StrategyBase<br/>Security, SecurityBase<br/>FixedIncomeStrategy<br/>CouponPayingSecurity<br/>FixedIncomeSecurity<br/>HedgeSecurity"]
    end
    
    subgraph "bt.algos Module"
        AlgosPy["bt/algos.py<br/>Algorithm library"]
        AlgosClasses["~80 Algorithm Classes<br/>Timing, Selection<br/>Weighting, Execution<br/>Risk Management"]
    end
    
    subgraph "bt.backtest Module"
        BacktestPy["bt/backtest.py<br/>Execution engine"]
        BacktestClasses["Classes:<br/>Backtest<br/>Result<br/>RandomBenchmarkResult<br/>Functions:<br/>run()<br/>benchmark_random()"]
    end
    
    BTInit --> CorePy
    BTInit --> AlgosPy
    BTInit --> BacktestPy
    
    CorePy --> CoreClasses
    AlgosPy --> AlgosClasses
    BacktestPy --> BacktestClasses
```

**Sources:** [bt/__init__.py:1-9](), [setup.py:52]()

### Public API Exports

The package exports the following classes and functions through `bt/__init__.py`:

| Export | Source Module | Description |
|--------|---------------|-------------|
| `Algo` | bt.core | Base class for all algorithms |
| `AlgoStack` | bt.core | Container for executing algorithm sequences |
| `Strategy` | bt.core | Standard strategy implementation |
| `StrategyBase` | bt.core | Base class for all strategies |
| `Security` | bt.core | Standard security implementation |
| `SecurityBase` | bt.core | Base class for all securities |
| `FixedIncomeStrategy` | bt.core | Strategy with fixed income extensions |
| `FixedIncomeSecurity` | bt.core | Security with notional-based valuation |
| `CouponPayingSecurity` | bt.core | Security with periodic coupon payments |
| `HedgeSecurity` | bt.core | Unfunded hedging instrument |
| `CouponPayingHedgeSecurity` | bt.core | Combination of coupon and hedge features |
| `Backtest` | bt.backtest | Backtest configuration container |
| `run` | bt.backtest | Function to execute backtests |
| `algos` | bt.algos | Algorithm library module |
| `data`, `get`, `merge`, `utils` | ffn | Re-exported from ffn library |

**Sources:** [bt/__init__.py:1-9]()

---

## Typical Workflow

The standard workflow for creating and running a backtest follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Data["Market Data<br/>(pandas DataFrame)"]
    participant Algos["Algorithm Library<br/>(bt.algos)"]
    participant Strategy["Strategy<br/>(bt.Strategy)"]
    participant Backtest["Backtest<br/>(bt.Backtest)"]
    participant Run["run()<br/>(bt.run)"]
    participant Result["Result<br/>(bt.Result)"]
    
    User->>Data: "Fetch via bt.get() or ffn"
    User->>Algos: "Select and compose Algos"
    Note over Algos: "e.g., [RunMonthly(),<br/>SelectAll(),<br/>WeighEqually(),<br/>Rebalance()]"
    
    User->>Strategy: "Create Strategy<br/>(name, algos, children)"
    Strategy->>Strategy: "Initialize Node tree"
    
    User->>Backtest: "Create Backtest<br/>(strategy, data, **kwargs)"
    
    User->>Run: "Call bt.run(backtest)"
    
    Run->>Backtest: "setup()"
    Run->>Backtest: "For each date in data"
    loop Daily Loop
        Backtest->>Strategy: "update(date)"
        Backtest->>Strategy: "Execute AlgoStack"
        Strategy->>Strategy: "Rebalance if needed"
    end
    
    Run->>Result: "Create Result object"
    Result-->>User: "Statistics, plots, analysis"
```

**Sources:** [bt/backtest.py](), [README.md:24-30](), [docs/source/index.rst:24-33]()

---

## Core Concepts

### 1. Tree Structure

Strategies and securities are organized in a hierarchical tree where each node tracks its own state:

- **Node**: Base class providing tree structure ([bt/core.py]())
- **Strategy**: Branch nodes that allocate capital to children
- **Security**: Leaf nodes representing tradeable assets

Each node maintains:
- `capital`: Current cash value
- `value`: Mark-to-market value
- `price`: Performance index (normalized to 100)
- `positions`: Holdings in child securities

### 2. Algorithm Stacks

Algorithms are stateless, composable functions that modify strategy state:

- **Algo**: Base class defining `__call__(target)` interface
- **AlgoStack**: Executes algorithms in sequence, short-circuits on `False`
- Algorithms communicate via `target.temp` dictionary
- State persists across dates via `target.perm` dictionary

### 3. Data and State

The framework maintains multiple types of state:

| State Type | Scope | Location | Purpose |
|------------|-------|----------|---------|
| **temp** | Single algo chain run | `target.temp` | Inter-algo communication (cleared after each chain execution) |
| **perm** | Entire backtest | `target.perm` | Persistent state tracking (survives across dates) |
| **universe** | Strategy-level | `target.universe` | Read-only market data view |
| **positions** | Node-level | `node.positions` | Current holdings |
| **time series** | Historical | `node._values`, `node._prices` | Performance history |

**Sources:** [bt/core.py](), [bt/algos.py]()

---

## Dependencies and Requirements

### Runtime Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| ffn | >=1.1.2 | Financial functions and performance analytics |
| pandas | Any | Data structures for time series |
| numpy | Any | Numerical computations |
| pyprind | >=2.11 | Progress bar (alternative 1) |
| tqdm | >=4 | Progress bar (alternative 2) |

### Build Dependencies

- **Python**: >=3.9 (supports 3.9, 3.10, 3.11, 3.12, 3.13)
- **Cython**: >=0.29.25 (for compiling `bt/core.py` to C for performance)
- **setuptools**, **wheel**: Standard build tools

**Sources:** [setup.py:35-69]()

---

## Performance Optimization

The core module (`bt/core.py`) can be compiled with Cython for improved performance. The build system automatically uses Cython if available:

```python
# From setup.py:12-24
try:
    from Cython.Build import cythonize
except ImportError:
    use_cython = False
else:
    use_cython = True

if use_cython:
    ext_modules = cythonize("bt/core.py")
else:
    ext_modules = [Extension("bt.core", ["bt/core.c"])]
```

This allows the framework to balance flexibility with performance by compiling the most performance-critical code paths while keeping the algorithm library pure Python for ease of extension.

**Sources:** [setup.py:12-24]()

---

## Project Information

- **Repository**: https://github.com/pmorissette/bt
- **Version**: 1.1.2
- **License**: MIT License
- **Author**: Philippe Morissette
- **Documentation**: http://pmorissette.github.io/bt
- **Status**: Beta (actively maintained)

**Sources:** [setup.py:26-66](), [LICENSE:1-22](), [README.md:1-6]()

---

