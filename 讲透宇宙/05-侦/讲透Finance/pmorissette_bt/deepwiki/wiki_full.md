# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/__init__.py](bt/__init__.py)
- [docs/source/install.rst](docs/source/install.rst)
- [setup.py](setup.py)

</details>



This page provides comprehensive instructions for installing and setting up the bt backtesting framework. For information about the general architecture and core components, see [Core Architecture](#3).

## Overview

The bt package is a flexible Python framework for backtesting trading strategies. This document covers:
- Standard installation methods
- Package dependencies
- Development setup
- Building from source
- Recommended environment

## Standard Installation Methods

There are two primary methods to install bt: using pip or using conda.

### Using pip

The most straightforward way to install bt is using pip:

```bash
pip install bt
```

This will install bt and all required dependencies.

### Using conda

If you're using the Anaconda distribution, you can install bt from the conda-forge channel:

```bash
conda install bt --channel conda-forge
```

Sources: [docs/source/install.rst:11-13](), [docs/source/install.rst:19-23]()

## System Requirements

bt has the following system requirements:

- Python 3.9 or higher
- Operating System: Cross-platform (Windows, macOS, Linux)

```mermaid
graph TD
    subgraph "bt System Requirements"
        Python["Python Runtime ≥ 3.9"]
        OS["Operating System"]
    end
    
    OS --> Windows["Windows"]
    OS --> MacOS["macOS"]
    OS --> Linux["Linux"]
    
    Python --> bt["bt Package"]
```

Sources: [setup.py:68]()

## Dependencies

### Required Dependencies

bt depends on the following Python packages, which will be automatically installed when installing bt:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| ffn     | 1.1.2          | Financial function utilities |
| pyprind | 2.11           | Progress indicators |
| tqdm    | 4              | Progress bars |

### Optional Dependencies

For development or advanced usage, additional packages may be required:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| cython | 0.29.25 | Performance optimization |
| matplotlib | 2 | Visualization |
| numpy | 1 | Numerical computation |
| pandas | 0.19 | Data manipulation |

```mermaid
graph TD
    subgraph "bt Package Dependencies"
        bt["bt Package"]
        
        subgraph "Required Dependencies"
            ffn["ffn ≥ 1.1.2"]
            pyprind["pyprind ≥ 2.11"]
            tqdm["tqdm ≥ 4"]
        end
        
        subgraph "Optional Dependencies"
            cython["cython ≥ 0.29.25"]
            matplotlib["matplotlib ≥ 2"]
            numpy["numpy ≥ 1"]
            pandas["pandas ≥ 0.19"]
        end
    end
    
    bt --> ffn
    bt --> pyprind
    bt --> tqdm
    
    bt -.-> cython
    bt -.-> matplotlib
    bt -.-> numpy
    bt -.-> pandas
```

Sources: [setup.py:35-51]()

## Installing for Development

If you want to contribute to bt or modify the code, you'll need to set up a development environment.

### Cloning the Repository

First, clone the repository from GitHub:

```bash
git clone https://github.com/pmorissette/bt.git
cd bt
```

### Development Installation

Install bt in development mode with all development dependencies:

```bash
python -m pip install -e .[dev]
```

Alternatively, if you're using the Makefile:

```bash
make develop
```

This installs bt in "editable" mode, so changes to the source code will be immediately reflected without needing to reinstall.

Sources: [Makefile:7-8](), [setup.py:36-51]()

## Building from Source

bt uses Cython to optimize performance of critical components. To build the Cython extensions:

```bash
make build_dev
```

This command compiles the Cython modules in-place for testing and development.

For a complete build (for distribution):

```bash
python setup.py build_ext
```

```mermaid
flowchart LR
    subgraph "bt Build Process"
        Code["Source Code"]
        Cython["Cython Compilation"]
        CPython["CPython Extension"]
        Package["Package"]
        
        Code --> HasCython{{"Has Cython?"}}
        HasCython -->|"Yes"| Cython
        HasCython -->|"No"| UseC["Use Pre-compiled C"]
        
        Cython --> CPython
        UseC --> CPython
        
        CPython --> Package
    end
```

Sources: [setup.py:12-24](), [Makefile:46-47]()

## Testing and Quality Assurance

### Running Tests

To run the test suite with coverage reporting:

```bash
make test
```

This command executes pytest with coverage measurement.

### Code Quality

To check code style and formatting:

```bash
make lint
```

To automatically fix code style issues:

```bash
make fix
```

Sources: [Makefile:10-19]()

## Cleaning the Build

To remove build artifacts and clean the repository:

```bash
make clean
```

This removes build directories, distribution files, compiled extensions, and other artifacts.

Sources: [Makefile:49-54]()

## Recommended Development Environment

The recommended environment for developing with bt is Jupyter Notebook (formerly IPython Notebook), which allows for:

- Interactive code execution
- In-line visualization of backtesting results
- Rich text with Markdown
- Sharing complete analyses with colleagues

```mermaid
flowchart TD
    subgraph "bt Development Environment"
        Jupyter["Jupyter Notebook"]
        bt["bt Package"]
        Data["Market Data"]
        Strategy["Trading Strategy"]
        Results["Visualization & Analysis"]
        
        Jupyter --> bt
        bt --> Strategy
        Data --> Strategy
        Strategy --> Results
        Results --> Jupyter
    end
```

Sources: [docs/source/install.rst:28-42]()

## Importing bt in Your Code

Once installed, you can import bt and its components in your Python code:

```python
import bt

# Import specific components
from bt import Strategy, Backtest, AlgoStack
from bt import algos
```

The main modules available for import are:
- `bt.core` - Core classes like Strategy, Security, and AlgoStack
- `bt.algos` - Trading algorithms for selection, weighting, and rebalancing
- `bt.backtest` - Backtest engine and result analysis

Sources: [bt/__init__.py:1-8]()

## Troubleshooting Installation

### Common Issues

1. **Missing Dependencies**: If you encounter missing dependency errors, try installing the complete development environment:
   ```bash
   pip install -e .[dev]
   ```

2. **Compilation Issues**: If you have problems with Cython compilation:
   - Ensure you have a C compiler installed (GCC, MSVC, Clang)
   - Try installing without Cython optimization with `pip install --no-binary bt`

3. **Version Conflicts**: If you experience package version conflicts, consider using a virtual environment:
   ```bash
   python -m venv bt_env
   source bt_env/bin/activate  # On Windows: bt_env\Scripts\activate
   pip install bt
   ```

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/__init__.py](bt/__init__.py)
- [bt/core.py](bt/core.py)
- [setup.py](setup.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This document describes the fundamental architecture of the bt backtesting framework, focusing on the core building blocks and their relationships. It provides the conceptual foundation necessary to understand how bt organizes and processes data to simulate trading strategies. For information about specific algorithms used within strategies, see [Algorithms](#4), and for details on running backtests, see [Backtesting Engine](#5).

## Hierarchical Tree Design

The bt framework is built around a hierarchical tree structure where every component is a node in the tree. This tree-based design enables modeling complex investment strategies with clear relationships between components.

### Tree Structure Diagram

```mermaid
graph TD
    S["Root Strategy"] --> S1["Child Strategy 1"]
    S --> S2["Child Strategy 2"]
    S --> A["Security A"]
    
    S1 --> B["Security B"]
    S1 --> C["Security C"]
    
    S2 --> S3["Nested Strategy"]
    S2 --> D["Security D"]
    
    S3 --> E["Security E"]
```

In this design:
- Strategies can contain other strategies or securities as children
- Securities are leaf nodes (no children)
- Capital flows from parent to children
- Values and weights propagate up the tree
- Updates flow down the tree

This structure allows for sophisticated strategy composition where strategies can manage other strategies, creating a natural hierarchy for capital allocation.

Sources: [bt/core.py:24-303](), [tests/test_core.py:17-137]()

## Core Classes

The framework is built around three fundamental classes that form the backbone of the system:

### Core Class Hierarchy

```mermaid
classDiagram
    Node <|-- StrategyBase
    Node <|-- SecurityBase
    StrategyBase <|-- Strategy
    StrategyBase <|-- FixedIncomeStrategy
    SecurityBase <|-- Security
    SecurityBase <|-- FixedIncomeSecurity
    
    class Node {
        +name: str
        +parent: Node
        +root: Node
        +children: dict
        +now: datetime
        +stale: bool
        +price: float
        +value: float
        +weight: float
        +setup(universe)
        +update(date, data)
    }
    
    class StrategyBase {
        +capital: float
        +universe: DataFrame
        +securities: list
        +adjust(amount)
        +allocate(amount, child)
        +rebalance(weight, child)
        +close(child)
        +flatten()
        +run()
    }
    
    class SecurityBase {
        +position: float
        +multiplier: float
        +prices: TimeSeries
        +outlays: TimeSeries
    }
```

### Node Base Class

The `Node` class ([bt/core.py:24-318]()) is the fundamental building block that provides:
- Tree structure management (parent/child relationships)
- Common properties (price, value, weight)
- Update mechanism with stale flag tracking

Key attributes:
- `name`: Identifier for the node
- `parent`: Reference to parent node
- `children`: Dictionary of child nodes
- `root`: Reference to the topmost node in the tree
- `stale`: Flag indicating if values need updating

### StrategyBase Class

The `StrategyBase` class ([bt/core.py:320-1065]()) inherits from `Node` and represents trading strategies:
- Manages capital allocation to children
- Maintains a data universe for analysis
- Tracks performance metrics over time

Key methods:
- `allocate(amount, child)`: Allocate capital to a child
- `adjust(amount)`: Add or remove capital
- `rebalance(weight, child)`: Set a child to a specific weight
- `close(child)`: Close a child position
- `flatten()`: Close all positions
- `run()`: Execute strategy logic (on each date)

### SecurityBase Class

The `SecurityBase` class ([bt/core.py:1125-1319]()) represents tradable instruments:
- Tracks positions and their valuation
- Manages price data
- Records transaction history

Key attributes:
- `position`: Current holding quantity
- `multiplier`: Contract multiplier (for derivatives)
- `price`: Current price
- `value`: Current position value (price × position × multiplier)

Sources: [bt/core.py:24-1319](), [tests/test_core.py:17-386]()

## Data Flow and Update Mechanism

The bt framework uses a lazy update mechanism to efficiently propagate changes through the tree structure.

### Update Sequence

```mermaid
sequenceDiagram
    participant Root as Root Strategy
    participant ChildStrat as Child Strategy
    participant ChildSec as Child Security
    
    Root->>Root: update(date)
    Root->>ChildStrat: update(date)
    ChildStrat->>ChildSec: update(date)
    
    ChildSec-->>ChildStrat: return updated values
    ChildStrat-->>Root: return updated values
    
    Note over Root,ChildSec: Values flow up the tree
    Note over Root,ChildSec: Weights are recalculated
```

When a node's properties are accessed, the system checks if the root is stale:

```mermaid
sequenceDiagram
    participant User
    participant Node
    participant Root
    
    User->>Node: access value/price/weight
    Node->>Root: check root.stale
    
    alt Root is stale
        Root->>Root: update(now)
        Note over Root: Recursively updates all nodes
        Root-->>Node: Stale flag cleared
    end
    
    Node-->>User: return current value
```

This mechanism ensures:
1. Values are always current when accessed
2. Updates only happen when necessary
3. Multiple changes can be batched before triggering an update

Sources: [bt/core.py:667-831](), [tests/test_core.py:324-386]()

## Capital Allocation

The allocation of capital is a central concept in bt and follows the tree structure:

### Capital Flow

```mermaid
flowchart TD
    Root["Root Strategy (capital=1000)"]
    ChildA["Strategy A (weight=0.6)"]
    ChildB["Strategy B (weight=0.4)"]
    SecA1["Security A1 (weight=0.5)"]
    SecA2["Security A2 (weight=0.5)"]
    SecB1["Security B1 (weight=1.0)"]
    
    Root -- "allocate(600)" --> ChildA
    Root -- "allocate(400)" --> ChildB
    
    ChildA -- "allocate(300)" --> SecA1
    ChildA -- "allocate(300)" --> SecA2
    
    ChildB -- "allocate(400)" --> SecB1
```

The framework provides multiple ways to allocate capital:

1. **Direct Allocation**: `strategy.allocate(amount, "child_name")`
   - Explicitly allocates a specific amount to a child

2. **Rebalancing**: `strategy.rebalance(weight, "child_name")`
   - Adjusts positions to achieve a target weight
   - Weight is relative to the strategy's total value

3. **Proportional Allocation**: `strategy.allocate(amount)`
   - Distributes capital proportionally to existing child weights

4. **Position Closing**: `strategy.close("child_name")` or `strategy.flatten()`
   - Closes specific or all positions

Each allocation generates transaction activity that flows through to performance metrics.

Sources: [bt/core.py:832-1041](), [tests/test_core.py:390-605](), [tests/test_core.py:711-1882]()

## Strategy Execution Workflow

The execution of a strategy follows a consistent pattern directed by the backtest engine:

### Strategy Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant Backtest
    participant Strategy
    participant Security
    
    User->>Backtest: create(strategy, data)
    User->>Backtest: run()
    
    loop For each date in data
        Backtest->>Strategy: update(date)
        Strategy->>Security: update(date)
        Security-->>Strategy: return updated values
        
        Backtest->>Strategy: run()
        
        alt Strategy Logic
            Strategy->>Strategy: analyze universe
            Strategy->>Strategy: make decisions
            Strategy->>Security: allocate/rebalance
        end
    end
    
    Backtest->>User: return Result
```

This workflow represents the core execution model:

1. The backtest engine iterates through each date
2. It calls `update()` on the strategy tree to refresh state
3. It then calls `run()` on the strategy to execute logic
4. The strategy makes decisions and adjusts positions
5. The cycle repeats for each date

Strategy logic is typically implemented by:
- Overriding the `run()` method with custom code
- Using a series of algorithm objects (see [Algorithms](#4))
- Composing multiple sub-strategies in a tree

Sources: [bt/core.py:1043-1049](), [tests/test_backtest.py:64-80](), [tests/test_core.py:766-1016]()

## Performance Tracking

The framework automatically tracks key performance metrics for each node in the tree:

### Performance Metrics Data Structure

```mermaid
classDiagram
    Node -- TimeSeries : prices
    Node -- TimeSeries : values
    Node -- TimeSeries : weights
    StrategyBase -- TimeSeries : cash
    StrategyBase -- TimeSeries : flows
    StrategyBase -- TimeSeries : fees
    StrategyBase -- DataFrame : universe
    SecurityBase -- TimeSeries : positions
    SecurityBase -- TimeSeries : outlays
    
    class TimeSeries {
        +index: DatetimeIndex
        +values: array
    }
    
    class DataFrame {
        +index: DatetimeIndex
        +columns: array
        +values: array
    }
```

These metrics provide a complete history of the strategy's performance:

- **Price Series**: Performance index normalized to starting value
- **Value Series**: Absolute value of positions over time
- **Weight Series**: Relative weight in parent over time
- **Positions**: Quantity held in each security
- **Cash**: Unallocated capital in strategies
- **Fees**: Transaction costs incurred
- **Flows**: Capital additions/withdrawals

These time series are accessible as properties on the respective nodes (e.g., `strategy.prices`, `security.positions`) and form the basis of performance analysis in the Result object.

Sources: [bt/core.py:406-466](), [tests/test_core.py:1452-1521]()

## Fixed Income Support

The bt framework includes specialized classes for fixed income strategies:

- `FixedIncomeStrategy`: Uses notional weighting instead of market value weighting
- `FixedIncomeSecurity`: Base class for fixed income instruments
- `CouponPayingSecurity`: Handles periodic income payments

These classes enable more accurate modeling of bond portfolios, interest rate swaps, and other fixed income instruments.

Key differences in fixed income strategies:
- Positions are tracked in notional terms
- Returns are calculated using absolute changes (additive) rather than percentage changes
- Coupon payments are automatically handled

Sources: [bt/core.py:560-563](), [tests/test_backtest.py:155-237]()

## Performance Considerations

The bt framework includes several optimizations to improve performance:

1. **Lazy Updates**: Only recalculates values when necessary
2. **Lazy Child Creation**: Securities can be created on-demand with `lazy_add=True`
3. **Selective Position Tracking**: Inactive securities aren't updated on each step

These optimizations allow the framework to efficiently handle strategies with large universes.

Source: [tests/bench.py:10-87]()

This page provides an overview of the core architecture of bt. For more details on specific components, refer to [Node System](#3.1), [Strategy Classes](#3.2), and [Security Classes](#3.3).

---

# Page: Node System

# Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/core.py](bt/core.py)
- [tests/test_core.py](tests/test_core.py)

</details>



The Node System is the fundamental architectural foundation of the bt framework. It provides a hierarchical tree structure that enables the composition of trading strategies, from simple security holdings to complex nested strategies. This page documents the Node base class and how it forms the foundation for all backtesting components in the framework. For information about specific node implementations, see [Strategy Classes](#3.2) and [Security Classes](#3.3).

## Core Concepts

The Node class serves as the building block for bt's tree-based design, enabling the creation of complex nested strategy hierarchies. All strategies and securities inherit from this base class, providing a consistent interface for capital allocation, position management, and performance tracking.

```mermaid
graph TD
    subgraph "Node System Overview"
        Node["Node (Base Class)"]
        StrategyBase["StrategyBase"]
        SecurityBase["SecurityBase"]
        Strategy["Strategy"]
        Security["Security"]
        FixedIncomeStrategy["FixedIncomeStrategy"]
        FixedIncomeSecurity["FixedIncomeSecurity"]
        CouponPayingSecurity["CouponPayingSecurity"]
    end

    Node --> StrategyBase
    Node --> SecurityBase
    
    StrategyBase --> Strategy
    StrategyBase --> FixedIncomeStrategy
    
    SecurityBase --> Security
    SecurityBase --> FixedIncomeSecurity
    SecurityBase --> CouponPayingSecurity
```

Sources: [bt/core.py:24-317](), [bt/core.py:320-1124](), [bt/core.py:1125-1290]()

## Node Base Class

The Node class implements the core functionality for tree structure management. It includes methods for adding children, traversing the tree, and accessing common properties like value, weight, and price.

```mermaid
classDiagram
    class Node {
        +str name
        +Node parent
        +Node root
        +dict children
        +datetime now
        +bool stale
        +TimeSeries prices
        +float price
        +float value
        +float notional_value
        +float weight
        +str full_name
        +list members
        +bool fixed_income
        +__init__(name, parent, children)
        +setup(universe, **kwargs)
        +update(date, data)
        +adjust(amount, update, flow)
        +allocate(amount, update)
    }
```

The Node class provides these key attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | string | The Node's name |
| `parent` | Node | Reference to parent Node |
| `root` | Node | Reference to the root (topmost) Node |
| `children` | dict | Dictionary of child Nodes |
| `now` | datetime | Current simulation date |
| `stale` | bool | Flag indicating if Node needs updating |
| `price` | float | Current price |
| `value` | float | Current value (typically position × price) |
| `weight` | float | Weight relative to parent |
| `fixed_income` | bool | Whether node uses notional weighting |

Sources: [bt/core.py:24-317](), [tests/test_core.py:17-166]()

## Tree Structure Design

The Node system implements a hierarchical tree structure where each node can have a parent and multiple children. This design enables the composition of complex strategies from simpler building blocks.

```mermaid
graph TD
    subgraph "Strategy Tree Example"
        Master["Master Strategy (root)"]
        SubStrat1["Sub-Strategy 1"]
        SubStrat2["Sub-Strategy 2"]
        Sec1["Security A"]
        Sec2["Security B"]
        Sec3["Security C"]
        Sec4["Security D"]
    end
    
    Master --> SubStrat1
    Master --> SubStrat2
    Master --> Sec1
    SubStrat1 --> Sec2
    SubStrat1 --> Sec3
    SubStrat2 --> Sec4
```

Key aspects of the tree structure:

1. **Root Node**: The topmost node in the tree, accessible via the `root` property
2. **Parent-Child Relationships**: Each node has a parent and may have children
3. **Child Management**: Methods for adding, accessing, and manipulating children
4. **Tree Traversal**: The `members` property provides access to all nodes in the subtree

Sources: [bt/core.py:24-125](), [bt/core.py:126-197](), [tests/test_core.py:17-83](), [tests/test_core.py:183-204]()

## Creating and Managing Nodes

Nodes can be created and organized in several ways:

```python
# Create a parent node with children
parent = Node("parent", children=["child1", "child2"])

# Create a child and add to parent
child3 = Node("child3", parent=parent)

# Access children by name (dictionary-like access)
child1 = parent["child1"]

# Add children after creation
parent._add_children(["child4", "child5"], dc=True)
```

The Node class supports the following ways to specify children:

1. **List of Node objects**: Directly provide Node instances
2. **List of strings**: Specify names for child nodes, which will be created when needed
3. **Dictionary**: Map names to Node objects or strings
4. **Parent parameter**: Create a Node and add it to a parent in one step

Sources: [bt/core.py:76-185](), [tests/test_core.py:17-135]()

## Lazy Child Creation

The Node system supports lazy initialization of children, which improves performance by only creating nodes when they're actually used. This is particularly useful for large universes where only a small subset of securities might be traded.

```mermaid
sequenceDiagram
    participant Strategy as "Strategy"
    participant LazyDict as "_lazy_children dict"
    participant Universe as "Universe"
    
    Strategy->>Strategy: allocate(amount, "security_name")
    Strategy->>Strategy: _create_child_if_needed("security_name")
    
    alt security exists in children
        Strategy-->>Strategy: use existing security
    else security in lazy_children
        Strategy->>LazyDict: pop("security_name")
        LazyDict-->>Strategy: return pre-configured security
    else create new security
        Strategy->>Strategy: create Security("security_name")
    end
    
    Strategy->>Strategy: _add_children([security])
    Strategy->>Universe: setup security with universe data
    Strategy->>Strategy: update security to current date
```

This mechanism allows strategies to define a large potential universe of securities while only instantiating those that are actually used in trading, improving memory usage and performance.

Sources: [bt/core.py:165-166](), [bt/core.py:1111-1122](), [tests/test_bench.py:50-73]()

## Node Properties and Methods

The Node class provides a rich set of properties and methods for managing the tree and accessing node data:

### Key Properties

| Property | Description |
|----------|-------------|
| `price` | Current price of the node |
| `value` | Current value (typically position × price) |
| `notional_value` | Notional value (used in fixed income contexts) |
| `weight` | Weight of the node relative to its parent |
| `full_name` | Name including all parents' names (e.g., "parent>child") |
| `members` | List of all nodes in the subtree (self + all descendants) |

### Core Methods

| Method | Description |
|--------|-------------|
| `setup(universe, **kwargs)` | Initialize the node with a data universe |
| `update(date, data)` | Update the node with latest data at specified date |
| `adjust(amount, update, flow)` | Adjust node's capital by specified amount |
| `allocate(amount, update)` | Allocate capital to node or its children |
| `use_integer_positions(flag)` | Set whether positions should be integer values |

Sources: [bt/core.py:208-273](), [bt/core.py:287-305](), [tests/test_core.py:138-166]()

## Tree Visualization

The Node system includes built-in support for visualizing the strategy tree structure through the `to_dot()` method, which generates DOT format output for rendering with tools like Graphviz.

```mermaid
graph TD
    subgraph "Example Tree Visualization"
        Strategy["Strategy"]
        SubStrategy1["SubStrategy1"]
        SubStrategy2["SubStrategy2"]
        Security1["Security1"]
        Security2["Security2"]
        Security3["Security3"]
    end
    
    Strategy --> SubStrategy1
    Strategy --> Security1
    SubStrategy1 --> Security2
    SubStrategy1 --> SubStrategy2
    SubStrategy2 --> Security3
```

This visualization capability helps understand complex strategy hierarchies and debug strategy composition issues.

Sources: [bt/core.py:307-317]()

## Stale State Management

The Node system implements an efficient update mechanism using a `stale` flag to avoid unnecessary recalculations:

```mermaid
sequenceDiagram
    participant Root as "Root Node"
    participant Child as "Child Node"
    participant GrandChild as "Grandchild Node"
    
    Note over Root,GrandChild: 1. Initial State
    
    Root->>Root: adjust(amount)
    Root->>Root: root.stale = True
    
    Note over Root,GrandChild: 2. Access Property
    
    GrandChild->>GrandChild: access weight property
    GrandChild->>Root: check root.stale
    
    alt stale == True
        Root->>Root: update(now)
        Root->>Child: update(now)
        Child->>GrandChild: update(now)
        Root->>Root: stale = False
    end
    
    GrandChild-->>GrandChild: return weight value
```

This lazy update mechanism ensures that expensive recalculations only happen when needed, improving performance for large strategy trees.

Sources: [bt/core.py:234-252](), [bt/core.py:667-821]()

## Node Type Specialization

The Node base class is extended by two primary subtypes:

1. **StrategyBase**: Non-leaf nodes that manage capital allocation across children
2. **SecurityBase**: Leaf nodes that represent tradable assets

While both inherit from Node, they specialize its functionality for different purposes:

```mermaid
classDiagram
    Node <|-- StrategyBase
    Node <|-- SecurityBase
    
    class Node {
        +str name
        +Node parent
        +dict children
        +float price
        +float value
        +float weight
    }
    
    class StrategyBase {
        +float capital
        +DataFrame universe
        +TimeSeries cash
        +list securities
        +run()
        +flatten()
        +rebalance(weight, child)
    }
    
    class SecurityBase {
        +float position
        +float multiplier
        +TimeSeries positions
        +TimeSeries outlays
    }
```

This specialized hierarchy provides different functionality appropriate to each node type while maintaining a consistent interface for tree operations.

Sources: [bt/core.py:320-1124](), [bt/core.py:1125-1290]()

## Implementation Details

The Node system uses several optimization techniques to achieve good performance:

1. **Cython Type Declarations**: Critical attributes and methods use Cython type declarations for performance
2. **Lazy Updates**: Properties check the `stale` flag to avoid unnecessary recalculations
3. **Cached References**: Important collections like `children.values()` are cached for fast access
4. **Efficient Recursion**: Update operations efficiently propagate through the tree

Example of a Cython-optimized property:

```python
@property
def value(self):
    """
    Current value of the Node
    """
    if self.root.stale:
        self.root.update(self.root.now, None)
    return self._value
```

These optimizations are especially important for large strategy trees with many nodes and frequent updates.

Sources: [bt/core.py:65-74](), [bt/core.py:234-252](), [bt/core.py:667-821]()

## Integration with Backtesting Engine

The Node system is the foundation for bt's backtesting engine. During backtest execution:

```mermaid
sequenceDiagram
    participant Backtest
    participant Root as "Root Strategy"
    participant Node as "Strategy/Security Node"
    
    Backtest->>Backtest: setup initial state
    Backtest->>Root: setup(data)
    Root->>Node: setup(data)
    
    loop For each date
        Backtest->>Root: update(date, data)
        Root->>Node: update(date, data)
        Node-->>Root: update node state
        
        Backtest->>Root: run()
        Root->>Root: execute strategy logic
        Root->>Node: adjust/allocate/rebalance
        
        Backtest->>Root: update(date, data)
        Root->>Node: update(date, data)
        Node-->>Root: update node state
    end
```

This integration ensures that the entire tree remains synchronized as the backtest progresses through time.

Sources: [tests/test_backtest.py:64-87](), [tests/test_core.py:323-435]()

## Summary

The Node system provides the foundation for bt's approach to strategy composition and backtesting:

- **Tree Structure**: Enables hierarchical organization of strategies and securities
- **Consistent Interface**: Common properties and methods across different node types
- **Efficient Updates**: Optimized update propagation using stale flag mechanism
- **Flexible Composition**: Mix and match strategies and securities to create complex structures
- **Performance Optimizations**: Cython declarations and lazy initialization for better performance

This architecture allows for the creation of diverse trading strategies while maintaining a consistent framework for capital allocation and performance tracking.

---

# Page: Strategy Classes

# Strategy Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [bt/core.py](bt/core.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [tests/test_algos.py](tests/test_algos.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This page documents the Strategy classes in the bt framework, which are the fundamental components that implement trading strategy logic. Strategy classes are responsible for managing capital allocation, portfolio rebalancing, and maintaining the hierarchical structure of trading strategies. For information about security classes that represent individual investment instruments, see [Security Classes](#3.3).

## Strategy Class Hierarchy

The bt framework implements trading strategies through a hierarchical class structure. All strategies inherit from StrategyBase, which itself inherits from the Node base class (see [Node System](#3.1) for details on the tree structure).

```mermaid
classDiagram
    Node <|-- StrategyBase
    StrategyBase <|-- Strategy
    StrategyBase <|-- FixedIncomeStrategy

    class Node {
        +name
        +children
        +parent
        +root
        +price
        +value
        +weight
    }
    
    class StrategyBase {
        +capital
        +universe
        +securities
        +positions
        +weights
        +setup()
        +update()
        +allocate()
        +rebalance()
        +close()
        +flatten()
    }
    
    class Strategy {
        +run()
    }
    
    class FixedIncomeStrategy {
        +notional_value
        +transact()
    }
```

Sources: [bt/core.py:320-1010](). [docs/source/tree.rst:116-142]()

## StrategyBase

StrategyBase is the abstract base class for all strategy types. It inherits from Node and manages capital allocation among its children, which can be either securities or other strategies.

### Key Properties and Methods

The StrategyBase class provides core functionality including:

| Property/Method | Description |
|-----------------|-------------|
| `capital` | Current unallocated capital in the strategy |
| `universe` | Data universe available at the current time |
| `securities` | List of children that are of type SecurityBase |
| `positions` | Current positions in securities |
| `weights` | Current weights of each child |
| `price` | Current strategy price index value |
| `setup(universe, **kwargs)` | Initializes the strategy with a universe of data |
| `update(date, data)` | Updates strategy state for a new date |
| `allocate(amount, child)` | Allocates capital to a specific child or all children |
| `rebalance(weight, child)` | Rebalances a child to a target weight |
| `close(child)` | Closes a position in a child |
| `flatten()` | Closes all positions |

Sources: [bt/core.py:320-1010](), [tests/test_core.py:168-268](), [tests/test_core.py:389-579]()

### Capital Flow and Weight Calculation

The StrategyBase class manages capital flows and weight calculations between parent and child nodes:

```mermaid
flowchart TB
    subgraph "Capital Allocation Flow"
        S["Strategy"]
        C1["Child 1"]
        C2["Child 2"]
        C3["Child 3"]
        
        S --> |"allocate(amount, child1)"| C1
        S --> |"allocate(amount, child2)"| C2
        S --> |"rebalance(weight, child3)"| C3
        
        P["Parent Strategy"] --> |"adjust(-amount)"| S
    end
```

Sources: [bt/core.py:832-1009](), [tests/test_core.py:389-465]()

When allocating capital:
1. The strategy deducts the allocated amount from its capital
2. The child receives the allocated amount
3. The strategy's value remains unchanged (sum of capital + children's values)
4. The child's weight is recalculated based on its new value relative to the strategy's total value

Sources: [bt/core.py:864-910](), [tests/test_core.py:389-425]()

### Strategy Tree Structure

Strategies maintain a hierarchical structure where each strategy can contain both securities and other strategies as children:

```mermaid
graph TD
    S1["Master Strategy"] --> S2["Sub-Strategy 1"]
    S1 --> S3["Sub-Strategy 2"]
    S1 --> A["Security A"]
    S2 --> B["Security B"]
    S2 --> C["Security C"]
    S3 --> D["Security D"]
    S3 --> E["Security E"]
```

Sources: [bt/core.py:75-186](), [tests/test_core.py:464-526]()

## Strategy

The Strategy class is the standard implementation of StrategyBase for market-value weighted strategies. It's designed to be used with AlgoStack to implement strategy logic.

### Key Features

- Works with market values of securities to calculate weights
- Designed to be run with an AlgoStack for strategy execution logic
- Used for equity, ETF, and other standard investment strategies

Example usage with AlgoStack in a backtest:

```mermaid
sequenceDiagram
    participant Backtest
    participant Strategy
    participant AlgoStack
    participant Child as Child Nodes

    Backtest->>Strategy: update(date)
    Strategy->>Child: update(date)
    Backtest->>Strategy: run()
    Strategy->>AlgoStack: __call__(self)
    
    loop For each Algo
        AlgoStack->>Strategy: Execute Algo
        Note over Strategy: Algo sets selections<br>and weights in temp{}
    end
    
    Strategy->>Child: allocate/rebalance
```

Sources: [docs/source/algos.rst:7-23](), [tests/test_core.py:766-1013](), [tests/bench.py:10-27]()

## FixedIncomeStrategy

FixedIncomeStrategy is a specialized strategy implementation that uses notional weighting instead of market value weighting.

### Key Features

- Uses notional values rather than market values for weighting
- Designed for fixed income instruments like bonds, swaps, and other interest rate products
- Provides the `transact()` method for notional-based allocation
- Tracks notional_value separately from market value

Sources: [bt/core.py:912-939](), [docs/source/tree.rst:117-121](), [tests/bench.py:29-47](), [tests/test_backtest.py:155-237]()

### Notional vs. Market Value Weighting

The key difference between FixedIncomeStrategy and Strategy is how they calculate weights:

| Strategy Type | Weight Calculation |
|---------------|-------------------|
| Strategy | weight = child.value / strategy.value |
| FixedIncomeStrategy | weight = child.notional_value / strategy.notional_value |

When using FixedIncomeStrategy:
- Children's notional values determine weights
- Performance is measured in terms of returns per unit of notional
- Particularly useful for instruments where market value might fluctuate but notional remains constant

Sources: [bt/core.py:744-805](), [tests/test_backtest.py:265-324]()

## Strategy Creation and Setup

Strategies are created by specifying a name, an optional list of algos or AlgoStack, and children:

```mermaid
flowchart LR
    subgraph "Strategy Creation Process"
        Create["Create Strategy<br>with name, algos, children"]
        Setup["Setup with universe data"]
        Adjust["Adjust with initial capital"]
        Run["Run backtest"]
        
        Create --> Setup
        Setup --> Adjust
        Adjust --> Run
    end
```

Sources: [tests/test_backtest.py:50-61](), [tests/test_core.py:270-296](), [tests/test_core.py:650-669]()

### Key Setup Steps

1. **Constructor**: Initialize with name, children, and algos
2. **Setup**: Provide data universe and additional parameters
3. **Adjust**: Add initial capital to the strategy
4. **Run Loop**: Execute strategy over time, updating values and running algos

Sources: [bt/core.py:550-646](), [tests/test_backtest.py:64-79]()

## Lazy Initialization of Children

Strategies support lazy initialization of children, which allows for dynamic creation of securities or sub-strategies only when needed:

1. Children can be specified as string names during strategy creation
2. Securities will be created only when those names are first accessed in `allocate()` or other methods
3. Useful for strategies with many potential securities where only a subset will be used

Sources: [bt/core.py:134-185](), [tests/test_core.py:670-708]()

## Strategy Flow and Updates

The update and run cycle of strategies is essential to understand:

```mermaid
sequenceDiagram
    participant Date as Time Series
    participant Root as Root Strategy
    participant Child as Child Nodes
    
    loop For each date
        Date->>Root: update(date)
        Root->>Child: update(date)
        Child-->>Root: return updated values
        
        Date->>Root: run()
        Root->>Root: Execute strategy logic
        
        Root->>Child: allocate/rebalance
        Child-->>Root: return new positions
    end
```

Sources: [tests/test_core.py:766-1013](), [tests/test_core.py:1271-1400]()

During the update process:
1. Current date is set
2. Child nodes are updated
3. Strategy values, weights, and prices are recalculated
4. Data is stored for historical tracking

Sources: [bt/core.py:667-831]()

## Strategy Integration with the Backtesting Engine

Strategies are the core component used in backtests:

```mermaid
flowchart LR
    Data["Historical Data"] --> Backtest
    Strategy --> Backtest
    AlgoStack --> Strategy
    Backtest --> Results["Backtest Results"]
```

Sources: [tests/test_backtest.py:13-79]()

The backtest engine:
1. Creates a copy of the strategy
2. Sets up the strategy with data
3. Adds initial capital
4. Steps through dates, calling update() and run() on each date
5. Collects results for analysis

Sources: [tests/test_backtest.py:13-79]()

## Paper Trading Simulation

Strategies include a paper trading capability that allows child strategies to be simulated independently:

- When a strategy is a child of another strategy, it can run in paper trading mode
- This allows for independent performance measurement of sub-strategies
- Paper trading results are used to update the strategy's price index

Sources: [bt/core.py:565-578](), [bt/core.py:823-831]()

## Advanced Strategy Features

### Bid/Offer Accounting

Strategies can account for bid/offer spreads in transactions:
- Enabled by providing "bidoffer" data during setup
- Tracks transaction costs from bid/offer spreads
- Accessible via `bidoffer_paid` property and `bidoffers_paid` time series

Sources: [bt/core.py:473-478](), [bt/core.py:623-627](), [bt/core.py:739-741](), [tests/test_backtest.py:203-237]()

### Bankruptcy Handling

Strategies include logic to handle bankruptcy conditions:
- If strategy value becomes negative, bankruptcy flag is set
- All positions are flattened
- Useful for realistic simulation of strategies with leverage

Sources: [bt/core.py:723-728]()

---

# Page: Security Classes

# Security Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/core.py](bt/core.py)
- [tests/test_core.py](tests/test_core.py)

</details>



## Purpose and Scope

This page documents the security classes in the bt framework, which are essential components for representing tradable assets in backtesting scenarios. Security classes serve as the foundation for modeling various financial instruments, from simple stocks to complex fixed income products. For information about strategies and how they interact with securities, see [Strategy Classes](#3.2).

## Overview of Security Class Hierarchy

Security classes inherit from the `Node` base class and provide specialized functionality for different types of financial instruments. The security class hierarchy is designed to accommodate a range of financial assets with different characteristics and behaviors.

```mermaid
classDiagram
    Node --> SecurityBase
    SecurityBase --> Security
    SecurityBase --> FixedIncomeSecurity
    SecurityBase --> HedgeSecurity
    SecurityBase --> CouponPayingSecurity
    CouponPayingSecurity --> CouponPayingHedgeSecurity
    HedgeSecurity --> CouponPayingHedgeSecurity
    
    class Node {
        +name
        +parent
        +children
        +weight
        +value
        +price
        +update()
        +adjust()
    }
    
    class SecurityBase {
        +position
        +multiplier
        +price
        +value
        +weight
        +notional_value
        +update()
        +allocate()
    }
    
    class Security {
        Standard security implementation
    }
    
    class FixedIncomeSecurity {
        +notional_value
        Uses notional-based weighting
    }
    
    class HedgeSecurity {
        For hedging purposes
    }
    
    class CouponPayingSecurity {
        Handles coupon payments
    }
    
    class CouponPayingHedgeSecurity {
        Combined coupon + hedge functionality
    }
```

Sources:
- [bt/core.py:308-1168]()
- [tests/test_core.py:13-14]()

## SecurityBase Class

The `SecurityBase` class is the foundational class for all securities in the bt framework. It inherits from `Node` and adds specific functionality for modeling tradable assets.

### Key Attributes

| Attribute | Description |
|-----------|-------------|
| `position` | The quantity of the security held |
| `multiplier` | Multiplier applied to the security's price (e.g., for futures contracts) |
| `price` | Current price of the security |
| `value` | Current market value of the position (price × position × multiplier) |
| `notional_value` | For standard securities, same as value; differs for fixed income securities |
| `weight` | Weight of the security in the parent's portfolio |
| `bidoffer_paid` | Tracks bid/offer spread costs |

### Core Methods

| Method | Purpose |
|--------|---------|
| `update(date, data)` | Updates the security's state based on new data |
| `allocate(amount)` | Allocates capital to the security, adjusting position |
| `transact(amount)` | Similar to allocate, but works with notional amounts |

### Implementation Details

The `SecurityBase` class handles several important functions:

1. **Position tracking**: Maintains the current quantity held of a security
2. **Valuation**: Calculates the current value based on position and price  
3. **Price updates**: Processes new price data during simulations
4. **Capital allocation**: Handles changes to positions from strategy decisions

```mermaid
sequenceDiagram
    participant Strategy
    participant SecurityBase
    participant Data
    
    Strategy->>SecurityBase: allocate(amount)
    SecurityBase->>SecurityBase: Calculate new position
    SecurityBase->>SecurityBase: Adjust value, weight
    
    Strategy->>SecurityBase: update(date, data)
    SecurityBase->>Data: Get price for date
    Data-->>SecurityBase: Return price
    SecurityBase->>SecurityBase: Update price, value
    SecurityBase-->>Strategy: Return updated state
```

Sources:
- [bt/core.py:900-1167]()
- [tests/test_core.py:168-203]()
- [tests/test_core.py:218-266]()

## Standard Security Implementation

The `Security` class is the standard implementation of `SecurityBase`, designed for typical securities like stocks and ETFs.

### Features

- Simple price-based valuation (price × position × multiplier)
- Handles long and short positions
- Supports fees and commissions
- Standard trading mechanics (allocating capital changes position)

### Example Usage

Securities are typically created and managed by strategies. Here's how securities are used in testing:

```python
# Creating securities
s1 = SecurityBase("s1")
s2 = SecurityBase("s2")

# Combining securities in a strategy
s = StrategyBase("p", [s1, s2])

# Setting up data
data = pd.DataFrame(index=dts, columns=["s1", "s2"], data=100)

# Allocating capital to securities
s1.allocate(500)  # Buy position worth 500
```

Sources:
- [tests/test_core.py:168-203]()
- [tests/test_core.py:218-266]()
- [tests/test_core.py:389-425]()

## Specialized Security Types

The bt framework provides specialized security classes for different types of financial instruments, each with unique characteristics and behaviors.

### Fixed Income Securities

`FixedIncomeSecurity` is designed for fixed income instruments like bonds, which require different treatment than standard equity securities.

#### Key Differences

- Uses notional-based weighting instead of market value weighting
- Disables bankruptcy handling (since fixed income can theoretically have negative market value)
- Reports performance differently, showing PnL per unit of notional exposure
- Price is treated as a reference value (typically starting at "par" of 100)

#### Implementation Details

Fixed income securities track both their market value and notional value separately:
- `value`: The market value of the position
- `notional_value`: The notional amount (face value) of the position

This distinction is important because strategies weight positions by notional value rather than market value for fixed income securities.

```mermaid
flowchart TD
    subgraph "Market Value Calculation"
        A1["Security.value = position × price × multiplier"]
        B1["FixedIncomeSecurity.value = position × price"]
    end
    
    subgraph "Notional Value Calculation"
        A2["Security.notional_value = value"]
        B2["FixedIncomeSecurity.notional_value = position"]
    end
    
    subgraph "Weight Calculation"
        A3["Standard: weight = value / parent.value"]
        B3["Fixed Income: weight = notional_value / parent.notional_value"]
    end
```

Sources:
- [bt/core.py:1172-1243]()
- [tests/test_core.py:677-707]()
- [examples/fixed_income.ipynb:8-17]()
- [docs/source/Fixed_Income.rst:4-21]()

### Coupon Paying Securities

`CouponPayingSecurity` represents securities that make regular payments, such as bonds with coupon payments or dividend-paying stocks.

#### Features

- Handles coupon/dividend payments
- Automatically adjusts capital based on payments
- Can track payment history
- Automatically reinvests payments at the strategy level

#### Implementation

Coupon payments are specified in the input data and are processed during backtest updates. When a coupon payment occurs:

1. The security records the payment
2. Capital is transferred to the parent strategy
3. Strategy can reinvest or hold the payment as cash

```mermaid
sequenceDiagram
    participant Strategy
    participant CouponPayingSecurity
    participant Data
    
    Strategy->>CouponPayingSecurity: update(date, data)
    CouponPayingSecurity->>Data: Get price and coupon data
    Data-->>CouponPayingSecurity: Return data
    
    alt Coupon Payment Day
        CouponPayingSecurity->>CouponPayingSecurity: Process coupon payment
        CouponPayingSecurity->>Strategy: Transfer coupon amount
        Strategy->>Strategy: Increase capital
    end
    
    CouponPayingSecurity->>CouponPayingSecurity: Update price, value
    CouponPayingSecurity-->>Strategy: Return updated state
```

Sources:
- [bt/core.py:1330-1444]()
- [examples/fixed_income.ipynb:276-278]()
- [tests/test_backtest.py:281-313]()

### Hedge Securities

`HedgeSecurity` is a specialized security type designed for use in hedging operations. It extends `SecurityBase` to provide functionality specific to instruments used for risk management.

#### Features

- Can be used in risk hedging algorithms
- Reports risk exposure metrics
- Designed to work with the `HedgeRisks` algorithm
- Optimized for representing hedging instruments like futures or options

The `CouponPayingHedgeSecurity` combines functionality from both `CouponPayingSecurity` and `HedgeSecurity`, allowing for fixed income instruments like government bonds to be used for hedging.

Sources:
- [bt/core.py:1246-1327]()
- [examples/fixed_income.ipynb:276-277]()
- [examples/fixed_income.ipynb:416-440]()

## Usage in Backtesting

Securities form the foundation of any backtest. They represent the tradable assets that strategies allocate capital to. The backtesting process interacts with securities in several key ways:

### Security Creation and Setup

Securities can be created:
1. Directly, by instantiating security classes
2. Lazily, when strategies allocate to securities by name

During setup, securities are connected to their price data and initialized:

```python
# Creating securities explicitly
govt_securities = [bt.CouponPayingHedgeSecurity(name) for name in govt_data.index]
corp_securities = [bt.CouponPayingSecurity(name) for name in corp_data.index]

# Lazy creation happens when a strategy allocates to a security that doesn't exist yet
strategy.allocate(100, "AAPL")  # Creates a Security("AAPL") if it doesn't exist
```

### Interactions with Strategies

Strategies manage securities by:
- Allocating capital to them
- Updating them with new price data
- Receiving and reinvesting coupon/dividend payments
- Calculating aggregate weights and exposures

### Performance Measurement

Securities contribute to strategy performance:
- Value changes due to price movements
- Income from coupon/dividend payments
- Transaction costs from trading
- Exposure to various risk factors

```mermaid
flowchart TB
    A["Data Input"] --> B["Backtest"]
    B --> C["Strategy"]
    C --> D["Securities"]
    
    subgraph "Security Workflow"
        D --"price changes"--> E["Value Changes"] 
        D --"coupon payments"--> F["Income"]
        D --"position changes"--> G["Transaction Costs"]
    end
    
    E --> H["Performance Metrics"]
    F --> H
    G --> H
    H --> I["Results"]
```

Sources:
- [tests/test_core.py:389-458]()
- [examples/fixed_income.ipynb:276-301]()
- [examples/fixed_income.ipynb:414-441]()

## Security Lifecycle Management

The bt framework provides mechanisms for managing the lifecycle of securities, particularly important for fixed income and other instruments with defined lifespans.

### Key Lifecycle Events

1. **Creation/Issuance**: Securities can enter the investable universe at specific dates
2. **Maturity**: Fixed income securities reach maturity and are removed from consideration
3. **Rolling**: Positions can be rolled from one security to another (e.g., from an expiring contract to the next one)

### Implementation

Security lifecycle is typically managed through algorithms and data:

- `ClosePositionsAfterDates`: Closes positions in securities that have matured
- `RollPositionsAfterDates`: Transfers positions from one security to another on specified dates
- `SelectActive`: Filters out securities that aren't currently active

```python
# Example lifecycle management stack
lifecycle_stack = bt.core.AlgoStack(
    # Close any matured bond positions
    bt.algos.ClosePositionsAfterDates('maturity'),
    # Roll government bond positions into the On The Run
    bt.algos.RollPositionsAfterDates('govt_roll_map')
)
```

Sources:
- [examples/fixed_income.ipynb:227-232]()
- [docs/source/Fixed_Income.rst:26-32]()

## Security Performance and Analytics

Securities track various performance metrics that contribute to overall strategy performance:

### Key Metrics

| Metric | Description |
|--------|-------------|
| `price` | Time series of security prices |
| `value` | Time series of position market values |
| `position` | Time series of security positions |
| `weight` | Time series of security weights in parent |
| `notional_value` | Time series of notional exposure (particularly for fixed income) |

### Analytics

Securities can also track:
- Transaction costs
- Bid/offer spread costs
- Risk exposures (when specified)
- Coupon/dividend income

```python
# Example of retrieving security metrics
transactions = result.get_transactions()
weights = result.get_security_weights()
positions = strategy.positions
```

Sources:
- [tests/test_backtest.py:147-236]()
- [examples/fixed_income.ipynb:450-493]()

## Summary

Security classes in the bt framework provide robust building blocks for modeling various financial instruments in backtesting scenarios. From simple equities to complex fixed income products with coupon payments, the architecture supports a wide range of use cases.

The class hierarchy starts with `SecurityBase` and extends to specialized classes like `FixedIncomeSecurity`, `CouponPayingSecurity`, and `HedgeSecurity`, each adding specific functionality for different types of instruments.

The integration with the overall node structure allows securities to be seamlessly incorporated into strategy trees, with proper handling of capital allocation, position sizing, and performance attribution.

---

# Page: Tree Structure and Hierarchy

# Tree Structure and Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/core.py](bt/core.py)
- [docs/source/_static/stack.png](docs/source/_static/stack.png)
- [docs/source/_static/tree1.png](docs/source/_static/tree1.png)
- [docs/source/_static/tree2.png](docs/source/_static/tree2.png)
- [tests/test_core.py](tests/test_core.py)

</details>



## Purpose and Scope

This page explains how bt organizes portfolios using a hierarchical tree structure where `Node` objects form parent-child relationships. Strategies sit above securities in the tree, aggregating values upward and allocating capital downward. This design enables portfolio composition at multiple levels (e.g., strategies of strategies).

For details on the `Node` base class itself, see [Node System](#3.1). For specific strategy and security implementations, see [Strategy Classes](#3.2) and [Security Classes](#3.3).

## Parent-Child Relationships

Every `Node` maintains references to its parent and children, forming a directed tree structure. The topmost node is the `root`, which is self-referential when a node has no parent.

### Core Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `parent` | `Node` | Reference to parent node (self if root) |
| `children` | `dict` | Dictionary mapping child names to child `Node` objects |
| `root` | `Node` | Reference to topmost node in tree (cached for efficiency) |
| `full_name` | `str` | Hierarchical name showing full path (e.g., "parent>child>grandchild") |

**Sources:** [bt/core.py:24-318]()

```mermaid
graph TB
    Root["Root Strategy<br/>(parent=self, root=self)"]
    ChildA["Child Strategy A<br/>(parent=Root, root=Root)"]
    ChildB["Child Strategy B<br/>(parent=Root, root=Root)"]
    SecA1["Security A1<br/>(parent=ChildA, root=Root)"]
    SecA2["Security A2<br/>(parent=ChildA, root=Root)"]
    SecB1["Security B1<br/>(parent=ChildB, root=Root)"]
    
    Root --> ChildA
    Root --> ChildB
    ChildA --> SecA1
    ChildA --> SecB1
    ChildB --> SecB1
    
    style Root fill:#f9f9f9
    style ChildA fill:#f9f9f9
    style ChildB fill:#f9f9f9
```

**Diagram: Basic Tree Structure with Parent-Child References**

**Sources:** [bt/core.py:76-109]()

### Root Tracking

The `root` reference is propagated to all descendants when children are added via `_set_root()`. This enables efficient access to the top-level strategy without traversing the tree.

**Sources:** [bt/core.py:187-190]()

### Hierarchical Naming

The `full_name` property builds a path string by recursively concatenating parent names with `>` as a separator:

```python
# Example output:
# "master_strategy>equity_sleeve>tech_stocks"
```

**Sources:** [bt/core.py:298-302]()

## Tree Construction

Nodes can be added to the tree in three ways: eagerly at construction, lazily by name, or dynamically during execution.

### Eager Construction

Children are passed to the `Node` constructor and immediately added to the tree. Each child is deep-copied to allow reuse of node definitions.

```mermaid
graph LR
    Input["children=[c1, c2]"]
    DeepCopy["deepcopy(c)"]
    AddChild["c.parent = self<br/>self.children[c.name] = c"]
    SetRoot["c._set_root(self.root)"]
    
    Input --> DeepCopy
    DeepCopy --> AddChild
    AddChild --> SetRoot
```

**Diagram: Eager Child Addition Process**

**Sources:** [bt/core.py:76-99](), [bt/core.py:129-186]()

### Lazy Construction

String values in the `children` list create placeholder `Security` objects with `lazy_add=True`. These are only instantiated when first accessed or allocated to:

```python
# Children created lazily when accessed
strategy = StrategyBase("s", children=["AAPL", "MSFT"])
# Children dict is empty until allocation
strategy.allocate(1000, "AAPL")  # Now "AAPL" child is created
```

**Sources:** [bt/core.py:157-165](), [bt/core.py:885-889]()

### Dynamic Creation

The `_create_child_if_needed()` method creates children on-demand during `allocate()`, `rebalance()`, or `transact()` operations:

**Sources:** [bt/core.py:1143-1177]()

## Value Aggregation and Weight Calculation

Values flow bottom-up through the tree during `update()`. Each node calculates its value by summing children's values plus any unallocated capital, then computes each child's weight.

### Value Aggregation Flow

```mermaid
graph BT
    Sec1["Security 1<br/>value = position × price<br/>= 5 × 100 = 500"]
    Sec2["Security 2<br/>value = position × price<br/>= 3 × 200 = 600"]
    Sec3["Security 3<br/>value = position × price<br/>= 2 × 150 = 300"]
    
    Strat1["Strategy 1<br/>value = Sec1.value + Sec2.value + capital<br/>= 500 + 600 + 100 = 1200"]
    Strat2["Strategy 2<br/>value = Sec3.value + capital<br/>= 300 + 50 = 350"]
    
    Root["Root Strategy<br/>value = Strat1.value + Strat2.value + capital<br/>= 1200 + 350 + 50 = 1600"]
    
    Sec1 --> Strat1
    Sec2 --> Strat1
    Sec3 --> Strat2
    Strat1 --> Root
    Strat2 --> Root
```

**Diagram: Bottom-Up Value Aggregation**

**Sources:** [bt/core.py:695-723]()

### Weight Calculation

After aggregating values, each node calculates its children's weights. For standard strategies, weight is `child.value / parent.value`. For fixed income strategies, it's `child.notional_value / parent.notional_value`:

| Mode | Weight Formula |
|------|----------------|
| Standard | `c._weight = c.value / val` |
| Fixed Income | `c._weight = c.notional_value / notl_val` |

**Sources:** [bt/core.py:791-807]()

### Update Mechanism

The `update()` method performs value aggregation recursively:

1. Update all children (depth-first)
2. Sum children's values plus `_capital`
3. Calculate new price based on returns
4. Update children's weights
5. Record values in time series

**Sources:** [bt/core.py:667-830]()

## Capital and Notional Flow

Capital flows top-down through the tree during allocation and rebalancing. The `allocate()` method propagates capital proportionally to children's weights.

### Allocation Flow

```mermaid
graph TD
    Root["Root Strategy<br/>capital = 1000<br/>allocate(500)"]
    
    Deduct["Parent adjusts capital:<br/>parent.adjust(-500)"]
    Self["Self adjusts capital:<br/>self.adjust(+500)"]
    Propagate["Propagate to children:<br/>c.allocate(500 × c._weight)"]
    
    ChildA["Child A (weight=0.6)<br/>receives 500 × 0.6 = 300"]
    ChildB["Child B (weight=0.4)<br/>receives 500 × 0.4 = 200"]
    
    Root --> Deduct
    Deduct --> Self
    Self --> Propagate
    Propagate --> ChildA
    Propagate --> ChildB
```

**Diagram: Top-Down Capital Allocation**

**Sources:** [bt/core.py:864-911]()

### Rebalancing

The `rebalance()` method sets a child to a target weight by calculating the required capital delta:

```python
# Target weight calculation
delta = weight - c.weight
c.allocate(delta * base)
```

For fixed income strategies using notional values:

```python
# Fixed income rebalancing
delta = weight * base - c.weight * self.notional_value
c.transact(delta)  # or c.allocate(delta) for non-FI children
```

**Sources:** [bt/core.py:945-1009]()

### Transaction Flow (Fixed Income)

For fixed income strategies, the `transact()` method propagates notional amounts rather than capital:

**Sources:** [bt/core.py:912-943]()

## Multi-Level Hierarchies

Strategies can contain other strategies as children, enabling hierarchical portfolio construction such as asset allocation to sub-strategies.

### Multi-Level Structure Example

```mermaid
graph TB
    Master["Master Strategy<br/>Total Value: 10,000"]
    
    Equity["Equity Sleeve<br/>60% = 6,000"]
    Fixed["Fixed Income Sleeve<br/>30% = 3,000"]
    Cash["Cash<br/>10% = 1,000"]
    
    USEquity["US Equity<br/>40% of Equity = 2,400"]
    IntlEquity["Intl Equity<br/>60% of Equity = 3,600"]
    
    Bonds["Bonds<br/>70% of Fixed = 2,100"]
    TIPS["TIPS<br/>30% of Fixed = 900"]
    
    AAPL["AAPL<br/>position × price"]
    MSFT["MSFT<br/>position × price"]
    EFA["EFA<br/>position × price"]
    
    TLT["TLT<br/>position × price"]
    
    Master --> Equity
    Master --> Fixed
    Master --> Cash
    
    Equity --> USEquity
    Equity --> IntlEquity
    
    Fixed --> Bonds
    Fixed --> TIPS
    
    USEquity --> AAPL
    USEquity --> MSFT
    IntlEquity --> EFA
    
    Bonds --> TLT
```

**Diagram: Multi-Level Portfolio Hierarchy**

**Sources:** [tests/test_core.py:464-526]()

### Strategy Children Handling

When a strategy has strategy children, special handling is required:

1. Strategy children are tracked in `_strat_children` list
2. Their prices are updated in the parent's `_universe` DataFrame
3. They do not participate in universe filtering during `setup()`

**Sources:** [bt/core.py:177-185](), [bt/core.py:809-813]()

## Traversal and Queries

The tree structure provides several methods for traversing and querying the hierarchy.

### Members Property

The `members` property recursively collects all descendants plus the current node:

```python
# Returns [self, child1, child2, grandchild1, grandchild2, ...]
all_nodes = strategy.members
```

**Sources:** [bt/core.py:287-295]()

### Securities Property

Strategies provide a `securities` property that filters `members` to only `SecurityBase` instances:

```python
# Returns only leaf securities, excluding intermediate strategies
securities = strategy.securities
```

**Sources:** [bt/core.py:510-514]()

### Outlays and Positions

These properties aggregate data across all securities in the tree:

| Property | Returns | Description |
|----------|---------|-------------|
| `outlays` | `DataFrame` | Capital outlays for each security over time |
| `positions` | `DataFrame` | Position quantities for each security over time |

**Sources:** [bt/core.py:517-548]()

### Accessing Children

Children can be accessed by name using dictionary syntax:

```python
child = strategy["child_name"]
# Equivalent to:
child = strategy.children["child_name"]
```

**Sources:** [bt/core.py:126-127]()

## Stale Flag and Lazy Updates

The `root.stale` flag indicates when the tree needs recalculation. Properties like `value`, `weight`, and `price` check this flag and trigger `update()` if necessary:

```python
@property
def value(self):
    if self.root.stale:
        self.root.update(self.root.now, None)
    return self._value
```

This lazy evaluation pattern avoids redundant calculations when multiple properties are accessed in sequence.

**Sources:** [bt/core.py:103-108](), [bt/core.py:236-242](), [bt/core.py:859-862]()

## Tree Visualization

The `to_dot()` method generates a DOT format representation of the tree structure for visualization:

```python
# Generate DOT format string
dot_str = strategy.to_dot()
# Can be rendered with graphviz or similar tools
```

**Sources:** [bt/core.py:307-317]()

---

**Page Sources:** [bt/core.py:24-1177](), [tests/test_core.py:17-2711]()

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [tests/test_algos.py](tests/test_algos.py)

</details>



This page explains the algorithm system in bt, one of the core components that enables the creation of sophisticated, modular trading strategies. Algorithms (Algos) in bt are small, focused pieces of code that perform specific tasks within a trading strategy, such as selecting securities, assigning weights, or determining when to rebalance.

For information about the Node system that Algos operate on, see [Node System](#3.1). For information about how Strategies use Algos, see [Strategy Classes](#3.2).

## Algorithm System Overview

Algorithms in bt are designed to be:
- **Composable**: Individual Algos can be stacked together to create complex strategy logic
- **Reusable**: The same Algo can be used across different strategies
- **Testable**: Each Algo has a single responsibility, making it easier to test
- **Modular**: Algos can be swapped in and out to modify strategy behavior

The key components of the algorithm system are:
1. **Algo**: The base class for all algorithms
2. **AlgoStack**: A collection of Algos that execute in sequence

Sources: [bt/algos.py:1-16](), [bt/core.py]()

### The Algo and AlgoStack Relationship

```mermaid
flowchart TD
    subgraph "Algorithm System"
        Algo["Algo Base Class"] 
        AlgoStack["AlgoStack Class"]
        CustomAlgos["Custom Algos"]
        
        Algo --> AlgoStack
        Algo --> CustomAlgos
        
        AlgoStack --> Strategy["Strategy"]
    end
    
    subgraph "Data Flow"
        Strategy --> |"temp & perm\ndictionaries"| Algo1["Algo 1"]
        Algo1 --> |"Returns True"| Algo2["Algo 2"]
        Algo2 --> |"Returns True"| Algo3["Algo 3"]
        Algo3 --> |"Returns True"| Algo4["Algo 4"]
        Algo4 --> |"Returns False"| Stop["Stop Execution"]
    end
    
    AlgoStack -->|"Contains"| Algo1
```

Sources: [bt/algos.py:13-26](], [docs/source/algos.rst:10-13]()

## Core Algorithm Concepts

### Algo Base Class

An `Algo` is a callable object that takes a strategy (target) as its argument and returns `True` or `False`. The return value controls whether subsequent Algos in an AlgoStack should execute.

Each Algo typically:
1. Performs a specific operation on the target strategy
2. Modifies or reads data from the strategy's `temp` or `perm` dictionaries
3. Returns `True` if the algorithm stack should continue, or `False` to halt execution

```python
class Algo(object):
    """
    Algorithm base class. All algorithms must inherit this class.
    """
    def __call__(self, target):
        """
        This is where the algorithm's logic should be implemented.
        """
        raise NotImplementedError("Algorithm logic not implemented!")
```

Sources: [bt/core.py](), [bt/algos.py:17-26]()

### AlgoStack

An `AlgoStack` is itself an Algo that contains a list of other Algos. It executes them sequentially until one returns `False` or all have executed.

```python
class AlgoStack(Algo):
    """
    A stack of Algos. Runs the Algos in sequence.
    """
    def __init__(self, *algos):
        self.algos = algos
        
    def __call__(self, target):
        for algo in self.algos:
            if not algo(target):
                return False
        return True
```

Sources: [bt/core.py](), [docs/source/algos.rst:23-31]()

### Algorithm Data Flow

```mermaid
flowchart LR
    subgraph "Strategy Object"
        temp["temp Dictionary (Temporary Data)"]
        perm["perm Dictionary (Permanent Data)"]
    end
    
    subgraph "Selection Algo"
        SelectAlgo["SelectAll/SelectN/\nSelectThese"] --> |"Sets 'selected'\n in temp"| temp
    end
    
    subgraph "Weighting Algo"
        temp --> |"Reads 'selected'\n from temp"| WeightAlgo["WeighEqually/\nWeighInvVol"]
        WeightAlgo --> |"Sets 'weights'\n in temp"| temp
    end
    
    subgraph "Execution Algo"
        temp --> |"Reads 'weights'\n from temp"| ExecAlgo["Rebalance"]
        ExecAlgo --> |"Adjusts positions\n based on weights"| Strategy["Strategy Positions"]
    end
```

Data is passed between Algos through two dictionaries in the Strategy object:

1. **temp**: Temporary data that is reset when the strategy's price data changes
   - Used for passing information between Algos during a single update cycle
   - Common keys include 'selected' (list of selected securities) and 'weights' (dictionary of target weights)

2. **perm**: Permanent data that persists across updates
   - Used for storing information that should be preserved across time

Sources: [docs/source/algos.rst:37-49](), [bt/algos.py]()

## Algorithm Categories

Bt includes several categories of pre-built algorithms to handle different aspects of strategy creation:

### Timing Algorithms

Control when strategy operations occur based on dates or other timing conditions.

| Algorithm | Purpose | Description |
|-----------|---------|-------------|
| `RunDaily` | Execute daily | Returns True on day change |
| `RunWeekly` | Execute weekly | Returns True on week change |
| `RunMonthly` | Execute monthly | Returns True on month change |
| `RunQuarterly` | Execute quarterly | Returns True on quarter change |
| `RunYearly` | Execute yearly | Returns True on year change |
| `RunOnDate` | Run on specific dates | Returns True on specified dates |
| `RunAfterDate` | Run after a date | Returns True after specified date |
| `RunIfOutOfBounds` | Run if weights deviate | Returns True if weights deviate beyond tolerance |

Sources: [bt/algos.py:133-417](), [tests/test_algos.py:134-342]()

### Selection Algorithms

Determine which securities from the universe to include in the portfolio.

| Algorithm | Purpose | Description |
|-----------|---------|-------------|
| `SelectAll` | Select all securities | Sets temp['selected'] with all securities |
| `SelectThese` | Select specific securities | Sets temp['selected'] with specified tickers |
| `SelectWhere` | Conditional selection | Selects securities based on a boolean mask |
| `SelectN` | Select top/bottom N | Selects N securities based on a stat ranking |
| `SelectMomentum` | Momentum-based selection | Selects securities with highest momentum |
| `SelectHasData` | Data availability filter | Selects securities with sufficient data |
| `SelectRegex` | Pattern-based selection | Selects securities matching regex pattern |

Sources: [bt/algos.py:459-833](), [tests/test_algos.py:647-977]()

### Weighting Algorithms

Assign weights to selected securities.

| Algorithm | Purpose | Description |
|-----------|---------|-------------|
| `WeighEqually` | Equal weight | Assigns equal weights to all selected securities |
| `WeighSpecified` | Explicit weights | Assigns specified weights to securities |
| `WeighTarget` | Target weight | Sets weights based on a target weight dataframe |
| `WeighInvVol` | Inverse volatility | Weights inversely proportional to volatility |
| `WeighERC` | Equal risk contribution | Weights based on risk contribution |
| `WeighMeanVar` | Mean-variance optimization | Weights based on mean-variance optimization |
| `ScaleWeights` | Scale weights | Multiplies all weights by a factor |

Sources: [bt/algos.py:955-1193](), [tests/test_algos.py:1071-1298]()

### Rebalancing Algorithms

Execute portfolio adjustments based on target weights.

| Algorithm | Purpose | Description |
|-----------|---------|-------------|
| `Rebalance` | Standard rebalance | Adjusts positions to match target weights |
| `RebalanceOverTime` | Gradual rebalance | Spreads rebalancing over multiple periods |

Sources: [bt/algos.py:1584-1892](), [tests/test_algos.py:426-605]()

```mermaid
flowchart TD
    subgraph "Algorithm Execution Flow"
        Timing["Timing Algorithms\n(RunMonthly, RunQuarterly, etc.)"]
        Selection["Selection Algorithms\n(SelectAll, SelectN, etc.)"]
        Weighting["Weighting Algorithms\n(WeighEqually, WeighInvVol, etc.)"]
        Execution["Execution Algorithms\n(Rebalance)"]
        
        Timing --> |"Returns True\nwhen time to run"| Selection
        Selection --> |"Sets selected\nsecurities"| Weighting
        Weighting --> |"Sets security\nweights"| Execution
        Execution -->|"Adjusts\npositions"| End["End Cycle"]
    end
    
    subgraph "Temporary Data"
        Selection -.-> |"Sets"| tempSelected["temp['selected']"]
        tempSelected -.-> |"Used by"| Weighting
        Weighting -.-> |"Sets"| tempWeights["temp['weights']"]
        tempWeights -.-> |"Used by"| Execution
    end
```

Sources: [docs/source/algos.rst:50-75](), [bt/algos.py]()

## Implementation Patterns

Algorithms in bt can be implemented in two ways:

### Class-Based Implementation (Stateful)

Used when the algorithm needs to maintain state across multiple calls:

```python
class MyAlgo(bt.Algo):
    def __init__(self, param1, param2):
        self.param1 = param1
        self.param2 = param2
        
    def __call__(self, target):
        # Algorithm logic here
        # Access target.temp, target.perm
        return True  # or False
```

### Function-Based Implementation (Stateless)

Used for simple algorithms that don't need to maintain state:

```python
def SimpleAlgo(target):
    # Algorithm logic here
    return True  # or False
```

Sources: [docs/source/algos.rst:104-132]()

## Advanced Algorithm Usage

### Branching with Or Algo

The `Or` algo allows for conditional branching in strategy logic:

```python
# Create a strategy that rebalances either monthly or when weights deviate by more than 10%
strategy = bt.Strategy('s', [
    bt.algos.Or([
        bt.algos.RunMonthly(),
        bt.algos.RunIfOutOfBounds(0.1)
    ]),
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])
```

The above creates a strategy that will rebalance when either it's a new month OR when security weights deviate by more than 10% from their targets.

Sources: [docs/source/algos.rst:192-230]()

### Custom Algorithm Development

When creating custom algorithms:

1. Clearly define what the algorithm does
2. Document what keys it sets and requires in the strategy's temp and perm dictionaries
3. Ensure reusability across different backtests
4. Follow the single responsibility principle

Example of a well-documented custom algo:

```python
class SelectTopN(bt.Algo):
    """
    Selects the top N securities based on a metric.
    
    Args:
        n (int): Number of securities to select
        metric (str): The metric to rank by
        
    Sets:
        selected: List of selected securities
        
    Requires:
        None
    """
    def __init__(self, n, metric):
        self.n = n
        self.metric = metric
        
    def __call__(self, target):
        # Logic to select top N securities
        target.temp['selected'] = [...] # Selected securities
        return True
```

Sources: [docs/source/algos.rst:136-173](), [bt/algos.py:594-647]()

### Debugging Algorithms

Several utility algos are available for debugging:

| Algorithm | Purpose |
|-----------|---------|
| `Debug` | Sets a breakpoint for interactive debugging |
| `PrintDate` | Prints the current date |
| `PrintInfo` | Prints formatted information about the strategy |
| `PrintTempData` | Prints the contents of the temp dictionary |

Sources: [bt/algos.py:27-103](), [docs/source/algos.rst:180-190]()

## Real-World Example: Complete Algorithm Stack

Below is a diagram showing how a typical momentum strategy might be implemented using bt's algorithm system:

```mermaid
flowchart TD
    Start["Strategy Start"] --> RunMonthly["RunMonthly\n(Execute once per month)"]
    RunMonthly --> SelectAll["SelectAll\n(Consider all securities)"]
    SelectAll --> StatReturn["StatTotalReturn\n(Calculate return over lookback period)"]
    StatReturn --> SelectN["SelectN\n(Select top 5 by return)"]
    SelectN --> WeighEqually["WeighEqually\n(Equal weight selected securities)"]
    WeighEqually --> Rebalance["Rebalance\n(Adjust positions to match weights)"]
    
    subgraph "temp Dictionary Flow"
        AllSecurities["All Securities in Universe"] -.-> |"set by SelectAll"| Selected1["temp['selected']"]
        Selected1 -.-> |"used by"| StatReturn
        ReturnMetric["Return Metrics"] -.-> |"set by StatReturn"| Stats["temp['stat']"]
        Stats -.-> |"used by"| SelectN
        TopSecurities["Top Performing Securities"] -.-> |"set by SelectN"| Selected2["temp['selected']"]
        Selected2 -.-> |"used by"| WeighEqually
        TargetWeights["Target Security Weights"] -.-> |"set by WeighEqually"| Weights["temp['weights']"]
        Weights -.-> |"used by"| Rebalance
    end
```

Sources: [bt/algos.py](), [docs/source/algos.rst:50-75]()

This system of modular algorithms provides an extensible framework for creating complex trading strategies while maintaining clean separation of concerns and promoting code reuse.

---

# Page: Flow Control and Timing

# Flow Control and Timing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [tests/test_algos.py](tests/test_algos.py)

</details>



## Purpose and Scope

Flow Control and Timing Algorithms control when and whether strategy logic executes during backtesting. Timing algorithms determine the appropriate moments to run selection, weighting, and rebalancing operations based on calendar periods or other conditions. Flow control algorithms modify the execution flow by combining, inverting, or conditionally executing other algorithms.

This page documents both timing algorithms (e.g., `RunMonthly`, `RunAfterDate`) and flow control algorithms (e.g., `Or`, `Not`, `Require`) available in the bt framework.

For information about the other algorithm types, see [Security Selection](#4.2), [Weighting Strategies](#4.4), and [Rebalancing and Execution](#4.6).

## Role in the Algorithm Execution Flow

Timing and flow control algorithms are typically at the beginning of an `AlgoStack`, acting as gatekeepers that control when and whether subsequent algorithms execute. When a timing or flow control algo returns `False`, the `AlgoStack` short-circuits and stops executing remaining algos.

### Algorithm Execution Flow

```mermaid
flowchart TD
    Data["Historical Data\ntarget.universe DataFrame"]
    
    subgraph "bt.core.AlgoStack Execution"
        direction TB
        TA["Timing Algos\nRunDaily, RunMonthly, RunAfterDate\nReturns: bool"]
        FC["Flow Control Algos\nOr, Not, Require\nReturns: bool"]
        SA["Selection Algos\nSelectAll, SelectN\nSets: target.temp['selected']"]
        WA["Weighting Algos\nWeighEqually, WeighERC\nSets: target.temp['weights']"]
        EA["Execution Algos\nRebalance\nUses: target.temp['weights']"]
        
        TA -->|True| FC
        TA -.->|False| Stop["AlgoStack stops"]
        FC -->|True| SA
        FC -.->|False| Stop
        SA --> WA
        WA --> EA
    end
    
    Data --> TA
    EA --> Portfolio["Portfolio Updates\ntarget.children positions"]
```

Sources: [bt/algos.py:1-2828](), [bt/core.py:AlgoStack.__call__]()

## Algorithm Class Hierarchy

All timing and flow control algorithms inherit from the base `Algo` class defined in `bt.core`. Period-based timing algorithms (like `RunDaily`, `RunMonthly`) inherit from the abstract `RunPeriod` class which provides shared functionality.

### Class Hierarchy Diagram

```mermaid
classDiagram
    Algo <|-- RunOnce
    Algo <|-- RunPeriod
    RunPeriod <|-- RunDaily
    RunPeriod <|-- RunWeekly
    RunPeriod <|-- RunMonthly
    RunPeriod <|-- RunQuarterly
    RunPeriod <|-- RunYearly
    Algo <|-- RunOnDate
    Algo <|-- RunAfterDate
    Algo <|-- RunAfterDays
    Algo <|-- RunIfOutOfBounds
    Algo <|-- RunEveryNPeriods
    Algo <|-- Or
    Algo <|-- Not
    Algo <|-- Require
    
    class Algo {
        "bt.core.Algo"
        +name: str
        +__call__(target): bool
    }
    class RunOnce {
        "bt.algos.RunOnce"
        +has_run: bool
        +__call__(target): bool
    }
    class RunPeriod {
        "bt.algos.RunPeriod (abstract)"
        +_run_on_first_date: bool
        +_run_on_end_of_period: bool
        +_run_on_last_date: bool
        +__call__(target): bool
        +compare_dates(now, date_to_compare)*: bool
    }
    class RunDaily {
        "bt.algos.RunDaily"
        +compare_dates(now, date_to_compare): bool
    }
    class RunWeekly {
        "bt.algos.RunWeekly"
        +compare_dates(now, date_to_compare): bool
    }
    class RunMonthly {
        "bt.algos.RunMonthly"
        +compare_dates(now, date_to_compare): bool
    }
    class RunQuarterly {
        "bt.algos.RunQuarterly"
        +compare_dates(now, date_to_compare): bool
    }
    class RunYearly {
        "bt.algos.RunYearly"
        +compare_dates(now, date_to_compare): bool
    }
    class RunOnDate {
        "bt.algos.RunOnDate"
        +dates: list
        +__call__(target): bool
    }
    class RunAfterDate {
        "bt.algos.RunAfterDate"
        +date: datetime
        +__call__(target): bool
    }
    class RunAfterDays {
        "bt.algos.RunAfterDays"
        +days: int
        +__call__(target): bool
    }
    class RunIfOutOfBounds {
        "bt.algos.RunIfOutOfBounds"
        +tolerance: float
        +__call__(target): bool
    }
    class RunEveryNPeriods {
        "bt.algos.RunEveryNPeriods"
        +n: int
        +offset: int
        +idx: int
        +lcall: datetime
        +__call__(target): bool
    }
    class Or {
        "bt.algos.Or"
        +_list_of_algos: list
        +__call__(target): bool
    }
    class Not {
        "bt.algos.Not"
        +_algo: Algo
        +__call__(target): bool
    }
    class Require {
        "bt.algos.Require"
        +pred: callable
        +item: str
        +if_none: bool
        +__call__(target): bool
    }
```

Sources: [bt/algos.py:106-456](), [bt/algos.py:1831-1923](), [bt/core.py:Algo]()

## Execution Process

The following sequence diagram shows how timing algorithms interact with other components during a backtest execution:

### Timing Algorithm Execution Sequence

```mermaid
sequenceDiagram
    participant Backtest as "bt.Backtest"
    participant Strategy as "bt.Strategy"
    participant AlgoStack as "bt.AlgoStack"
    participant TimingAlgo as "TimingAlgo (e.g., RunMonthly)"
    participant NextAlgo as "NextAlgo"
    
    Backtest->>Strategy: update(target.now) - Update current date
    Backtest->>Strategy: run() - Execute strategy
    Strategy->>AlgoStack: __call__(self) - Run algo stack
    AlgoStack->>TimingAlgo: __call__(target) - Evaluate timing
    Note over TimingAlgo: Check if current date (target.now)<br>meets timing criteria
    alt Returns True - Timing condition met
        TimingAlgo-->>AlgoStack: return True
        AlgoStack->>NextAlgo: __call__(target) - Continue execution
        NextAlgo-->>AlgoStack: return result
    else Returns False - Timing condition not met
        TimingAlgo-->>AlgoStack: return False
        Note over AlgoStack: bt.core.AlgoStack stops execution
    end
    AlgoStack-->>Strategy: return final result
```

Sources: [bt/algos.py](), [tests/test_algos.py]()

## Period-Based Timing Algorithms

Period-based algorithms derive from the abstract `RunPeriod` class and control execution based on calendar period changes.

| Algorithm | Purpose | Execution Trigger | Implementation |
|-----------|---------|-------------------|----------------|
| `RunDaily` | Execute at daily frequency | Date changes | [bt/algos.py:188-207]() |
| `RunWeekly` | Execute at weekly frequency | Week number changes | [bt/algos.py:210-229]() |
| `RunMonthly` | Execute at monthly frequency | Month changes | [bt/algos.py:232-251]() |
| `RunQuarterly` | Execute at quarterly frequency | Quarter changes | [bt/algos.py:254-273]() |
| `RunYearly` | Execute at yearly frequency | Year changes | [bt/algos.py:276-295]() |

### Common Parameters for Period-Based Algorithms

All period-based algorithms accept the following parameters:

* `run_on_first_date` (bool): If True, executes on the first date of the backtest
* `run_on_end_of_period` (bool): If True, executes at the end of each period rather than the beginning of the next
* `run_on_last_date` (bool): If True, executes on the last date of the backtest

Example usage:

```python
# Run on the last day of each month
monthly_end_algo = bt.algos.RunMonthly(
    run_on_first_date=False,
    run_on_end_of_period=True,
    run_on_last_date=True
)
```

Sources: [bt/algos.py:133-295](), [tests/test_algos.py:80-327]()

## Other Timing Algorithms

Beyond period-based execution, bt provides other timing algorithms for different use cases:

| Algorithm | Purpose | Parameters | Implementation |
|-----------|---------|------------|----------------|
| `RunOnce` | Execute once only | None | [bt/algos.py:106-130]() |
| `RunOnDate` | Execute on specific dates | `dates`: List of dates | [bt/algos.py:298-319]() |
| `RunAfterDate` | Execute after a specified date | `date`: Starting date | [bt/algos.py:322-345]() |
| `RunAfterDays` | Execute after N trading days | `days`: Number of days to wait | [bt/algos.py:348-373]() |
| `RunIfOutOfBounds` | Execute when weights deviate | `tolerance`: Maximum allowed deviation | [bt/algos.py:376-417]() |
| `RunEveryNPeriods` | Execute every N periods | `n`: Period count, `offset`: Starting offset | [bt/algos.py:420-456]() |

Sources: [bt/algos.py:106-456](), [tests/test_algos.py:73-79, 330-392, 1628-1673]()

## Example: Monthly Rebalancing Strategy

This example shows how to implement a strategy that rebalances at the end of each month:

```python
# Create a monthly rebalancing strategy
strategy = bt.Strategy('monthly_rebalance', [
    bt.algos.RunMonthly(
        run_on_first_date=True,
        run_on_end_of_period=True
    ),
    bt.algos.WeighSpecified(c1=0.6, c2=0.4),
    bt.algos.Rebalance()
])
```

Sources: [examples/buy_and_hold.py:27-55]()

## Flow Control Algorithms

Flow control algorithms modify the execution behavior of other algorithms by combining, inverting, or conditionally evaluating them.

### Or - Logical OR Combination

The `Or` algo executes a list of child algos and returns `True` if any of them return `True`. This allows multiple trigger conditions.

**Parameters:**
* `list_of_algos` (list): List of `Algo` objects to evaluate

**Returns:** `True` if any child algo returns `True`, otherwise `False`

**Example - Rebalance Quarterly or When Out of Bounds:**

```python
strategy = bt.Strategy('adaptive_rebalance', [
    bt.algos.Or([
        bt.algos.RunQuarterly(),
        bt.algos.RunIfOutOfBounds(0.2)  # 20% deviation tolerance
    ]),
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])
```

Sources: [bt/algos.py:1892-1923](), [tests/test_algos.py:1691-1718]()

### Not - Logical Negation

The `Not` algo inverts the boolean result of another algo. Useful for excluding specific conditions.

**Parameters:**
* `algo` (Algo): The algo whose result should be inverted

**Returns:** The opposite of the child algo's return value

**Example - Skip New Year's Day:**

```python
strategy = bt.Strategy('skip_new_year', [
    bt.algos.Not(bt.algos.RunOnDate('2018-01-01')),
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])
```

Sources: [bt/algos.py:1873-1890](), [tests/test_algos.py:1676-1689]()

### Require - Conditional Predicate

The `Require` algo evaluates a predicate function against a value from `target.temp`. Returns `True` only if the predicate passes.

**Parameters:**
* `pred` (callable): Function that takes the item value and returns bool
* `item` (str): Key name in `target.temp` to evaluate
* `if_none` (bool): Value to return if item doesn't exist or is None (default: `False`)

**Returns:** Result of `pred(target.temp[item])`, or `if_none` if item missing

**Example - Require Selected Securities:**

```python
strategy = bt.Strategy('require_selected', [
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.Require(lambda x: len(x) > 0, 'selected'),  # Only proceed if something selected
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])
```

Sources: [bt/algos.py:1831-1871](), [tests/test_algos.py:1614-1626]()

### Flow Control Execution Logic

```mermaid
flowchart TD
    Start["AlgoStack.__call__(target)"]
    
    subgraph "Or Algo"
        OrStart["Or([algo1, algo2, algo3])"]
        OrLoop["Iterate through list_of_algos"]
        OrEval["algo(target)"]
        OrCheck{"Any algo\nreturned True?"}
        OrTrue["Return True"]
        OrFalse["Return False"]
        
        OrStart --> OrLoop
        OrLoop --> OrEval
        OrEval --> OrCheck
        OrCheck -->|Yes| OrTrue
        OrCheck -->|No| OrFalse
    end
    
    subgraph "Not Algo"
        NotStart["Not(algo)"]
        NotEval["result = algo(target)"]
        NotReturn["Return not result"]
        
        NotStart --> NotEval
        NotEval --> NotReturn
    end
    
    subgraph "Require Algo"
        ReqStart["Require(pred, item, if_none)"]
        ReqCheck{"item in\ntarget.temp?"}
        ReqPred["Return pred(target.temp[item])"]
        ReqNone["Return if_none"]
        
        ReqStart --> ReqCheck
        ReqCheck -->|Yes| ReqPred
        ReqCheck -->|No| ReqNone
    end
    
    Start --> OrStart
    Start --> NotStart
    Start --> ReqStart
```

Sources: [bt/algos.py:1831-1923]()

## Implementation Details

### How RunPeriod Works

The abstract `RunPeriod` class handles most of the timing logic:

1. It checks if the current date (`target.now`) exists in the data
2. It retrieves the index of the current date
3. It compares the current date with the next (or previous) date using the `compare_dates` method
4. Concrete subclasses (e.g., `RunMonthly`) implement specific comparison logic

The key method is `compare_dates`, which each subclass implements differently:

```python
# RunMonthly implementation
def compare_dates(self, now, date_to_compare):
    if now.year != date_to_compare.year or now.month != date_to_compare.month:
        return True
    return False
```

Sources: [bt/algos.py:133-295]()

### Period End vs Period Beginning

`RunPeriod` algorithms can be configured to run at either the beginning or end of periods:

- When `run_on_end_of_period=False` (default): Executes on the first date of a new period
- When `run_on_end_of_period=True`: Executes on the last date of the current period

This affects the date comparison logic within the algorithm.

Sources: [bt/algos.py:133-185]()

## Performance Considerations

Timing Algorithms play a crucial role in determining the execution frequency of a strategy, which directly impacts:

1. Trading frequency and associated transaction costs
2. Strategy responsiveness to market changes
3. Computational resources required for backtesting

Selecting the appropriate Timing Algorithm can help balance these factors based on your strategy's requirements.

Sources: [bt/algos.py]()

---

# Page: Security Selection

# Security Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [tests/test_algos.py](tests/test_algos.py)

</details>



## Purpose and Scope

This page documents the security selection algorithms in bt's algorithmic layer. Selection algos populate `temp['selected']` with a list of security names that should be considered for further processing by weighting and execution algos. These algos form the second stage in a typical algo chain after flow control.

For timing when selection occurs, see [Flow Control and Timing](#4.1). For computing metrics used by selection algos, see [Statistical Calculation](#4.3). For weighting the selected securities, see [Weighting Strategies](#4.4).

## Selection Process Overview

Selection algos operate on the strategy's universe and write their output to `temp['selected']`. This list of security names flows to downstream algos in the stack.

**Selection Flow in AlgoStack**

```mermaid
graph LR
    FlowControl["Flow Control Algo<br/>(e.g., RunMonthly)"]
    Selection["Selection Algo<br/>(e.g., SelectAll)"]
    Stat["Statistical Algo<br/>(e.g., StatTotalReturn)"]
    Ranking["Ranking Algo<br/>(e.g., SelectN)"]
    Weighting["Weighting Algo<br/>(e.g., WeighEqually)"]
    
    FlowControl -->|"returns True"| Selection
    Selection -->|"temp['selected']"| Stat
    Stat -->|"temp['stat']"| Ranking
    Ranking -->|"temp['selected']"| Weighting
    Weighting -->|"temp['weights']"| Execution["Execution Algo"]
```

Sources: [bt/algos.py:460-834](), [Diagram 1 in high-level architecture]()

## Basic Selection

### SelectAll

`SelectAll` selects all securities from `target.universe`. By default, it excludes securities with missing data (NaN) or non-positive prices.

**Parameters:**
- `include_no_data` (bool): Include securities with NaN prices
- `include_negative` (bool): Include securities with zero or negative prices

**Behavior:**

```mermaid
graph TD
    Start["SelectAll.__call__(target)"]
    CheckNoData{"include_no_data?"}
    AllCols["selected = universe.columns"]
    GetRow["universe_row = universe.loc[now]"]
    DropNa["Drop NaN values"]
    CheckNeg{"include_negative?"}
    FilterPos["Filter prices > 0"]
    SetSelected["temp['selected'] = list"]
    
    Start --> CheckNoData
    CheckNoData -->|"True"| AllCols
    CheckNoData -->|"False"| GetRow
    GetRow --> DropNa
    DropNa --> CheckNeg
    CheckNeg -->|"True"| SetSelected
    CheckNeg -->|"False"| FilterPos
    FilterPos --> SetSelected
    AllCols --> SetSelected
```

Sources: [bt/algos.py:460-492](), [tests/test_algos.py:647-699]()

**Example:**

```python
# Default: exclude NaN and non-positive prices
algo = algos.SelectAll()

# Include all securities regardless of data quality
algo = algos.SelectAll(include_no_data=True, include_negative=True)
```

### SelectThese

`SelectThese` selects a pre-specified list of tickers. Like `SelectAll`, it validates data availability and price values unless overridden.

**Parameters:**
- `tickers` (list): List of ticker names to select
- `include_no_data` (bool): Include securities with NaN prices
- `include_negative` (bool): Include securities with zero or negative prices

**Implementation:** [bt/algos.py:494-524]()

**Example:**

```python
# Select specific tickers with data validation
algo = algos.SelectThese(['AAPL', 'MSFT', 'GOOG'])

# Select specific tickers including those without current data
algo = algos.SelectThese(['AAPL', 'MSFT'], include_no_data=True)
```

Sources: [bt/algos.py:494-524](), [tests/test_algos.py:790-848]()

## Data-Driven Selection

### SelectHasData

`SelectHasData` filters securities based on data availability requirements. It ensures sufficient historical data exists for downstream calculations like momentum or volatility.

**Parameters:**
- `lookback` (DateOffset): Lookback period for data requirement
- `min_count` (int): Minimum number of data points required. Defaults to `ffn.get_num_days_required(lookback)`
- `include_no_data` (bool): Include securities with NaN on current date
- `include_negative` (bool): Include securities with zero or negative prices

**Selection Logic:**

```mermaid
graph TD
    Start["SelectHasData.__call__(target)"]
    GetSelected["Get existing selected<br/>or use universe.columns"]
    Lookback["Filter data:<br/>universe[now - lookback : now, selected]"]
    Count["Count non-NaN values per security"]
    Filter["Keep securities where<br/>count >= min_count"]
    CheckData{"include_no_data?"}
    DropNaN["Drop securities with<br/>NaN at target.now"]
    CheckNeg{"include_negative?"}
    DropNonPos["Drop securities with<br/>price <= 0"]
    SetSelected["temp['selected'] = result"]
    
    Start --> GetSelected
    GetSelected --> Lookback
    Lookback --> Count
    Count --> Filter
    Filter --> CheckData
    CheckData -->|"False"| DropNaN
    CheckData -->|"True"| SetSelected
    DropNaN --> CheckNeg
    CheckNeg -->|"False"| DropNonPos
    CheckNeg -->|"True"| SetSelected
    DropNonPos --> SetSelected
```

Sources: [bt/algos.py:527-592](), [tests/test_algos.py:1124-1160]()

**Example:**

```python
# Require at least 3 months of data with minimum 57 data points
algo = algos.SelectHasData(
    lookback=pd.DateOffset(months=3),
    min_count=57  # ~3 months of trading days
)

# Can operate on pre-selected securities
strategy_algos = [
    algos.SelectThese(['AAPL', 'MSFT', 'GOOG', 'AMZN']),
    algos.SelectHasData(lookback=pd.DateOffset(months=6)),
    # Only securities from SelectThese with 6 months data proceed
]
```

### SelectWhere

`SelectWhere` selects securities based on a boolean DataFrame condition. The signal DataFrame should have True/False values indicating which securities to select.

**Parameters:**
- `signal` (str|DataFrame): Name of DataFrame in additional_data or DataFrame itself. Should contain boolean values.
- `include_no_data` (bool): Include securities with NaN prices
- `include_negative` (bool): Include securities with zero or negative prices

**Implementation:** [bt/algos.py:693-749]()

**Example:**

```python
# Create boolean signal based on price condition
prices = data  # assume we have price data
signal = prices > prices.rolling(50).mean()  # price above 50-day MA

# Method 1: Pass DataFrame directly (legacy)
algo = algos.SelectWhere(signal)

# Method 2: Pass as additional_data (preferred)
strategy.setup(data, signal=signal)
algo = algos.SelectWhere('signal')
```

Sources: [bt/algos.py:693-749](), [tests/test_algos.py:850-964]()

## Ranking-Based Selection

### SelectN

`SelectN` selects the top (or bottom) N securities based on a ranking statistic stored in `temp['stat']`. This algo requires a prior statistical algo to populate `temp['stat']`.

**Parameters:**
- `n` (int|float): Number of securities to select. If < 1, interpreted as percentage.
- `sort_descending` (bool): Select top N (True) or bottom N (False)
- `all_or_none` (bool): Only select if at least N securities available
- `filter_selected` (bool): Only rank securities already in `temp['selected']`

**Ranking Process:**

| Step | Action | Data Flow |
|------|--------|-----------|
| 1 | Receive `temp['stat']` | From prior algo (e.g., StatTotalReturn) |
| 2 | Drop NaN values | Remove securities without stat values |
| 3 | Filter by existing selection | If `filter_selected=True` |
| 4 | Sort by stat | Ascending or descending based on parameter |
| 5 | Select top N | Take first N securities from sorted list |
| 6 | Apply all_or_none rule | Clear selection if insufficient securities |
| 7 | Write `temp['selected']` | List of selected security names |

Sources: [bt/algos.py:595-648](), [tests/test_algos.py:1380-1438]()

**Example:**

```python
# Select top 10 securities by total return
algo_stack = [
    algos.SelectAll(),
    algos.StatTotalReturn(lookback=pd.DateOffset(months=3)),
    algos.SelectN(n=10, sort_descending=True)
]

# Select bottom 20% by volatility
algo_stack = [
    algos.SelectAll(),
    algos.SetStat('volatility'),  # assume we have this data
    algos.SelectN(n=0.2, sort_descending=False)
]

# All-or-none: only proceed if we can select full N
algo_stack = [
    algos.SelectAll(),
    algos.StatTotalReturn(lookback=pd.DateOffset(months=3)),
    algos.SelectN(n=10, all_or_none=True)  # Returns [] if < 10 available
]
```

### SelectMomentum

`SelectMomentum` is a convenience `AlgoStack` that combines `StatTotalReturn` and `SelectN` to select securities based on momentum.

**Parameters:**
- `n` (int): Number of securities to select
- `lookback` (DateOffset): Period for calculating total return
- `lag` (DateOffset): Lag interval for return calculation
- `sort_descending` (bool): Select highest momentum (True) or lowest (False)
- `all_or_none` (bool): All-or-none selection rule

**Composition:**

```mermaid
graph LR
    Input["temp['selected']<br/>(from prior algo)"]
    StatReturn["StatTotalReturn<br/>(lookback, lag)"]
    SelectN["SelectN<br/>(n, sort_descending)"]
    Output["temp['selected']<br/>(top N by momentum)"]
    
    Input --> StatReturn
    StatReturn -->|"temp['stat']"| SelectN
    SelectN --> Output
```

Sources: [bt/algos.py:651-690](), [tests/test_algos.py:1440-1458]()

**Example:**

```python
# Select top 5 performers over past 3 months
algo = algos.SelectMomentum(
    n=5,
    lookback=pd.DateOffset(months=3),
    lag=pd.DateOffset(days=0)
)

# Equivalent to:
algo_stack = bt.AlgoStack(
    algos.StatTotalReturn(lookback=pd.DateOffset(months=3)),
    algos.SelectN(n=5, sort_descending=True)
)
```

## Filtering Selection

### SelectRegex

`SelectRegex` filters `temp['selected']` based on a regular expression pattern. This is useful for selecting securities by naming convention.

**Parameters:**
- `regex` (str): Regular expression pattern

**Implementation:** [bt/algos.py:811-834]()

**Example:**

```python
# Select all equity tickers (assume format: EQ_TICKER)
algo_stack = [
    algos.SelectAll(),
    algos.SelectRegex('^EQ_.*')
]

# Select specific bond maturities
algo_stack = [
    algos.SelectAll(),
    algos.SelectRegex('.*_2Y$')  # All 2-year bonds
]

# Exact match
algo_stack = [
    algos.SelectAll(),
    algos.SelectRegex('^AAPL$')  # Exactly "AAPL"
]
```

Sources: [bt/algos.py:811-834](), [tests/test_algos.py:966-977]()

### SelectTypes

`SelectTypes` filters securities based on their node type. This is primarily used in fixed income strategies to separate different security types.

**Parameters:**
- `include_types` (tuple): Types to include (default: `(bt.core.Node,)`)
- `exclude_types` (tuple): Types to exclude (default: `()`)

**Type Hierarchy:**

```mermaid
graph TD
    Node["bt.core.Node"]
    SecurityBase["bt.core.SecurityBase"]
    Strategy["bt.core.StrategyBase"]
    
    Security["bt.Security"]
    FISec["bt.FixedIncomeSecurity"]
    CouponSec["bt.CouponPayingSecurity"]
    HedgeSec["bt.HedgeSecurity"]
    CouponHedge["bt.CouponPayingHedgeSecurity"]
    
    Node --> SecurityBase
    Node --> Strategy
    SecurityBase --> Security
    SecurityBase --> FISec
    SecurityBase --> HedgeSec
    CouponSec --> CouponHedge
    
    style SecurityBase fill:#f9f9f9
```

Sources: [bt/algos.py:925-949](), [tests/test_algos.py:1037-1070]()

**Example:**

```python
# Select only plain Security objects (exclude fixed income)
algo = algos.SelectTypes(
    include_types=(bt.Security,),
    exclude_types=()
)

# Select all securities except hedge securities
algo = algos.SelectTypes(
    include_types=(bt.core.SecurityBase,),
    exclude_types=(bt.HedgeSecurity,)
)

# Can operate on pre-selected list
strategy_algos = [
    algos.SelectAll(),
    algos.SelectTypes(
        include_types=(bt.Security, bt.HedgeSecurity),
        exclude_types=(bt.CouponPayingSecurity,)
    )
]
```

### SelectActive

`SelectActive` filters out securities that have been closed or rolled in fixed income strategies. This algo reads from `target.perm['closed']` and `target.perm['rolled']` sets maintained by lifecycle management algos.

**Parameters:** None

**Lifecycle Interaction:**

```mermaid
graph TD
    Start["SelectActive.__call__(target)"]
    GetSelected["Get current temp['selected']"]
    GetClosed["closed = target.perm.get('closed', set())"]
    GetRolled["rolled = target.perm.get('rolled', set())"]
    Filter["Remove securities in<br/>closed or rolled sets"]
    SetSelected["temp['selected'] = filtered_list"]
    
    Start --> GetSelected
    GetSelected --> GetClosed
    GetClosed --> GetRolled
    GetRolled --> Filter
    Filter --> SetSelected
    
    CloseAlgo["ClosePositionsAfterDates"]
    RollAlgo["RollPositionsAfterDates"]
    
    CloseAlgo -.->|"adds to"| GetClosed
    RollAlgo -.->|"adds to"| GetRolled
```

Sources: [bt/algos.py:2054-2082](), [bt/algos.py:1952-2051]()

**Example:**

```python
# Fixed income strategy with lifecycle management
algo_stack = [
    algos.RunMonthly(),
    algos.SelectAll(),
    algos.ClosePositionsAfterDates('maturity_dates'),  # Sets perm['closed']
    algos.RollPositionsAfterDates('roll_schedule'),     # Sets perm['rolled']
    algos.SelectActive(),  # Filters out closed/rolled securities
    algos.WeighEqually(),
    algos.Rebalance()
]
```

For more on lifecycle management, see [Lifecycle Management](#6.2).

## Advanced Selection

### SelectRandomly

`SelectRandomly` randomly selects N securities from the existing `temp['selected']` or from the universe. This is useful for creating random benchmarks to test if a selection strategy adds value.

**Parameters:**
- `n` (int|None): Number of securities to randomly select. If None, behaves like SelectAll.
- `include_no_data` (bool): Include securities with NaN prices
- `include_negative` (bool): Include securities with zero or negative prices

**Implementation:** [bt/algos.py:752-808]()

**Example:**

```python
# Random selection for benchmarking
random_strategy = bt.Strategy('random_benchmark', [
    algos.RunMonthly(),
    algos.SelectAll(),
    algos.SelectRandomly(n=10),  # Randomly pick 10
    algos.WeighEqually(),
    algos.Rebalance()
])

# Compare against momentum strategy
momentum_strategy = bt.Strategy('momentum', [
    algos.RunMonthly(),
    algos.SelectAll(),
    algos.SelectMomentum(n=10, lookback=pd.DateOffset(months=3)),
    algos.WeighEqually(),
    algos.Rebalance()
])

# Run both to see if momentum selection adds value
result = bt.run(
    bt.Backtest(momentum_strategy, data),
    bt.Backtest(random_strategy, data)
)
```

Sources: [bt/algos.py:752-808](), [tests/test_algos.py:701-788]()

### ResolveOnTheRun

`ResolveOnTheRun` resolves "on-the-run" aliases to actual security names. This is used in fixed income strategies where a ticker like "2Y" represents whichever 2-year bond is currently active.

**Parameters:**
- `on_the_run` (str): Name of DataFrame in additional_data mapping aliases to actual securities
- `include_no_data` (bool): Include securities with NaN prices
- `include_negative` (bool): Include securities with zero or negative prices

**Resolution Process:**

```mermaid
graph TD
    Start["ResolveOnTheRun.__call__(target)"]
    GetSelected["selected = temp['selected']"]
    GetOTR["on_the_run = target.get_data('on_the_run')"]
    FindAliases["aliases = [s for s in selected<br/>if s in on_the_run.columns]"]
    Resolve["resolved = on_the_run.loc[target.now, aliases]"]
    Validate["Apply include_no_data<br/>and include_negative filters"]
    Combine["Combine resolved + non-aliases"]
    SetSelected["temp['selected'] = result"]
    
    Start --> GetSelected
    GetSelected --> GetOTR
    GetOTR --> FindAliases
    FindAliases --> Resolve
    Resolve --> Validate
    Validate --> Combine
    Combine --> SetSelected
```

Sources: [bt/algos.py:837-880](), [tests/test_algos.py:979-1035]()

**On-The-Run DataFrame Structure:**

| Date | 2Y | 5Y | 10Y |
|------|----|----|-----|
| 2020-01-01 | T_2020_2Y | T_2020_5Y | T_2020_10Y |
| 2020-06-01 | T_2020_2Y | T_2020B_5Y | T_2020_10Y |
| 2021-01-01 | T_2021_2Y | T_2020B_5Y | T_2020_10Y |

**Example:**

```python
# Define on-the-run mapping
on_the_run = pd.DataFrame({
    '2Y': ['BOND_2020_2Y', 'BOND_2021_2Y', 'BOND_2022_2Y'],
    '5Y': ['BOND_2020_5Y', 'BOND_2021_5Y', 'BOND_2022_5Y']
}, index=date_range)

# Strategy using aliases
algo_stack = [
    algos.RunMonthly(),
    algos.SelectThese(['2Y', '5Y', 'HEDGEPOS']),  # Use aliases
    algos.ResolveOnTheRun('on_the_run'),  # Resolve to actual bonds
    algos.WeighEqually(),
    algos.Rebalance()
]

strategy.setup(data, on_the_run=on_the_run)
```

## Common Patterns and Parameters

### Data Validation Parameters

Most selection algos support two parameters for controlling data validation:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `include_no_data` | False | Include securities with NaN price on current date |
| `include_negative` | False | Include securities with price ≤ 0 |

**Validation Logic:**

```mermaid
graph TD
    Security["Security in selection"]
    CheckNoData{"include_no_data?"}
    HasData{"Has data<br/>at target.now?"}
    Exclude1["Exclude security"]
    CheckNeg{"include_negative?"}
    IsPos{"price > 0?"}
    Exclude2["Exclude security"]
    Include["Include in temp['selected']"]
    
    Security --> CheckNoData
    CheckNoData -->|"False"| HasData
    CheckNoData -->|"True"| CheckNeg
    HasData -->|"No (NaN)"| Exclude1
    HasData -->|"Yes"| CheckNeg
    CheckNeg -->|"False"| IsPos
    CheckNeg -->|"True"| Include
    IsPos -->|"No (≤0)"| Exclude2
    IsPos -->|"Yes"| Include
```

Sources: [bt/algos.py:460-880]()

### Chaining Selection Algos

Selection algos can be chained. Later algos can either:
1. **Create new selection**: Ignore existing `temp['selected']`
2. **Filter existing selection**: Operate on `temp['selected']` if it exists

**Chaining Examples:**

```python
# Progressive filtering
algo_stack = [
    algos.SelectAll(),                    # Start with all securities
    algos.SelectHasData(                  # Filter: require data
        lookback=pd.DateOffset(months=3),
        min_count=60
    ),
    algos.StatTotalReturn(                # Compute stat on filtered set
        lookback=pd.DateOffset(months=1)
    ),
    algos.SelectN(n=10),                  # Further filter: top 10
]

# Type-based filtering
algo_stack = [
    algos.SelectAll(),
    algos.SelectTypes(                    # Filter by security type
        include_types=(bt.Security,),
        exclude_types=(bt.HedgeSecurity,)
    ),
    algos.SelectRegex('^EQUITY_.*'),     # Filter by name pattern
]

# Lifecycle filtering (fixed income)
algo_stack = [
    algos.SelectAll(),
    algos.ClosePositionsAfterDates('maturity'),
    algos.SelectActive(),                 # Remove closed positions
    algos.SelectN(n=5),
]
```

Sources: [bt/algos.py:460-2082](), [tests/test_algos.py:647-2305]()

### Output Contract

All selection algos must set `temp['selected']` to a list of security names:

```python
# Format of temp['selected']
temp['selected'] = ['AAPL', 'MSFT', 'GOOG']  # List of strings

# Empty list is valid (no securities selected)
temp['selected'] = []

# Downstream algos should handle empty selection gracefully
```

**AlgoStack Behavior:**

```mermaid
graph TD
    SelectAlgo["Selection Algo"]
    CheckReturn{"Algo returns<br/>True?"}
    CheckSelected{"temp['selected']<br/>exists?"}
    HasItems{"len(temp['selected'])<br/>> 0?"}
    NextAlgo["Next algo in stack"]
    Stop["Stop algo chain"]
    
    SelectAlgo --> CheckReturn
    CheckReturn -->|"True"| CheckSelected
    CheckReturn -->|"False"| Stop
    CheckSelected -->|"Yes"| HasItems
    CheckSelected -->|"No"| NextAlgo
    HasItems -->|"Yes"| NextAlgo
    HasItems -->|"No"| NextAlgo
```

Sources: [bt/core.py]() (AlgoStack implementation), [bt/algos.py:460-2082]()

### Return Values

Selection algos return `True` to continue the algo chain or `False` to stop:

| Scenario | Return Value | Example |
|----------|--------------|---------|
| Selection successful | `True` | SelectAll finds securities |
| Selection empty but valid | `True` | SelectN with all_or_none=False, but < N available |
| Insufficient data | `False` | SetStat when date not in stat DataFrame |
| All-or-none failure | `True` (with empty list) | SelectN with all_or_none=True, < N available |

Sources: [bt/algos.py:460-2082](), [tests/test_algos.py:647-2305]()

---

# Page: Statistical Calculation

# Statistical Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [tests/test_algos.py](tests/test_algos.py)

</details>



## Purpose and Scope

This page documents statistical calculation algorithms in the bt framework. These algorithms compute metrics and statistics from market data and store them in `temp['stat']` for downstream algorithms to consume. The primary statistical algos are `SetStat` and `StatTotalReturn`.

For information about algorithms that consume these statistics for security selection, see [Security Selection](#4.2). For information about weighting strategies, see [Weighting Strategies](#4.4).

## Overview

Statistical calculation algorithms serve as the computation layer in multi-stage algo pipelines. They calculate metrics (returns, momentum, volatility, custom indicators) and expose them to subsequent algos via the `temp['stat']` dictionary entry.

```mermaid
graph LR
    Data["Market Data<br/>(universe)"] --> StatAlgo["Statistical Algo<br/>SetStat, StatTotalReturn"]
    StatAlgo --> TempStat["temp['stat']<br/>Series of metrics"]
    TempStat --> SelectAlgo["Selection Algo<br/>SelectN, etc."]
    SelectAlgo --> TempSelected["temp['selected']<br/>List of tickers"]
    TempSelected --> WeightAlgo["Weighting Algo"]
```

**Sources:** [bt/algos.py:883-953](), [bt/algos.py:595-649]()

## Algo Execution Context

Statistical algos operate within the Strategy execution context. They access market data through `target.universe` and additional data through `target.get_data()`. Results are stored in `target.temp['stat']` which persists only for the current period.

```mermaid
graph TB
    subgraph "Strategy State"
        Universe["target.universe<br/>Price DataFrame"]
        AdditionalData["target.get_data(name)<br/>Custom DataFrames"]
        TempDict["target.temp<br/>{'stat': Series}"]
    end
    
    subgraph "Statistical Algo"
        Compute["Compute Metric<br/>from Data"]
        SetStat["Set temp['stat']"]
    end
    
    Universe --> Compute
    AdditionalData --> Compute
    Compute --> SetStat
    SetStat --> TempDict
    
    subgraph "Downstream Usage"
        SelectN["SelectN(n=5)<br/>Sort by stat"]
    end
    
    TempDict --> SelectN
```

**Sources:** [bt/algos.py:883-917](), [bt/algos.py:920-953](), [bt/core.py]()

## SetStat

The `SetStat` algo assigns a pre-computed statistic DataFrame to `temp['stat']` for the current date. This is useful when statistics are calculated outside the backtest or need custom computation logic.

### Class Definition

[bt/algos.py:883-917]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stat` | str or DataFrame | (required) | DataFrame of statistics indexed by date. If string, retrieved via `target.get_data(stat)` |
| `lag` | DateOffset | `pd.DateOffset(days=0)` | Time lag to apply. Stat used today is from `now - lag` |

### Behavior

1. Retrieves the stat DataFrame (either directly or by name lookup)
2. Calculates target date as `t0 = target.now - lag`
3. Returns `False` if `t0` not in stat index (algo chain terminates)
4. Sets `target.temp['stat']` to the Series at date `t0`
5. Returns `True` to continue algo chain

### Usage Example

```python
# Pre-compute custom statistics
stat_df = pd.DataFrame(index=data.index, columns=data.columns)
stat_df['AAPL'] = compute_custom_momentum(data['AAPL'])
stat_df['GOOG'] = compute_custom_momentum(data['GOOG'])

# Use in strategy
algo_stack = bt.AlgoStack(
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.SetStat(stat_df),  # Set pre-computed stat
    bt.algos.SelectN(n=5),       # Select top 5 by stat
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
)
```

Alternatively, pass statistics as additional data:

```python
strategy.setup(data, custom_metric=stat_df)

algo_stack = bt.AlgoStack(
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.SetStat('custom_metric'),  # Lookup by name
    bt.algos.SelectN(n=5),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
)
```

**Sources:** [bt/algos.py:883-917](), [tests/test_algos.py:1301-1357]()

## StatTotalReturn

The `StatTotalReturn` algo computes total returns over a lookback period for securities in `temp['selected']`. This is the most common statistical algo and forms the basis of momentum strategies.

### Class Definition

[bt/algos.py:920-953]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lookback` | DateOffset | `pd.DateOffset(months=3)` | Lookback period for return calculation |
| `lag` | DateOffset | `pd.DateOffset(days=0)` | Lag interval. Returns calculated in `[now-lookback-lag, now-lag]` |

### Behavior

1. Retrieves securities from `temp['selected']` (must be set by prior algo)
2. Calculates period end as `t0 = target.now - lag`
3. Returns `False` if insufficient data (before `t0 - lookback`)
4. Extracts price data: `prc = target.universe.loc[t0 - lookback : t0, selected]`
5. Computes total returns using `ffn.calc_total_return()`
6. Sets `target.temp['stat']` to the resulting Series
7. Returns `True`

### Total Return Calculation

Total return is calculated as: `(final_price / initial_price) - 1`

The calculation uses the `ffn` library's `calc_total_return()` method on the price DataFrame slice.

### Usage Example

```python
# Simple momentum strategy
algo_stack = bt.AlgoStack(
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    # Compute 3-month returns for all securities
    bt.algos.StatTotalReturn(
        lookback=pd.DateOffset(months=3),
        lag=pd.DateOffset(days=0)
    ),
    # Select top 5 performers
    bt.algos.SelectN(n=5, sort_descending=True),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
)
```

**Sources:** [bt/algos.py:920-953](), [tests/test_algos.py:1359-1377]()

## Lagged Statistics

Both `SetStat` and `StatTotalReturn` support the `lag` parameter to avoid look-ahead bias. This ensures statistics are based on data available at the time of the decision.

```mermaid
graph LR
    subgraph "Timeline"
        T0["t - 3mo"] --> T1["t - 1d"]
        T1 --> T2["t (now)"]
    end
    
    subgraph "Calculation Window"
        T0 -.->|"lookback"| T1
    end
    
    subgraph "Decision Point"
        T2
    end
    
    Note["Stat computed from<br/>t-3mo to t-1d<br/>Applied at decision t"]
```

Example with lag to avoid using same-day returns:

```python
bt.algos.StatTotalReturn(
    lookback=pd.DateOffset(months=3),
    lag=pd.DateOffset(days=1)  # Use yesterday's data
)
```

**Sources:** [bt/algos.py:897-917](), [bt/algos.py:941-953]()

## Integration with Selection Algorithms

Statistical algos work in concert with selection algos. The typical pattern:

```mermaid
graph TB
    Start["Start Algo Chain"] --> Select1["SelectAll()<br/>Set temp['selected']"]
    Select1 --> Stat["StatTotalReturn()<br/>Compute stat for selected"]
    Stat --> Select2["SelectN(n=5)<br/>Filter selected by stat"]
    Select2 --> Weight["WeighEqually()<br/>Set temp['weights']"]
    Weight --> Rebal["Rebalance()<br/>Execute trades"]
    
    subgraph "temp State After Each Step"
        S1["{'selected': ['A','B','C','D']}"]
        S2["{'selected': ['A','B','C','D'],<br/>'stat': Series([0.05,0.12,0.08,0.03])}"]
        S3["{'selected': ['B','C'],<br/>'stat': Series(...)}"]
        S4["{'selected': ['B','C'],<br/>'stat': ...,<br/>'weights': {'B': 0.5, 'C': 0.5}}"]
    end
    
    Select1 -.-> S1
    Stat -.-> S2
    Select2 -.-> S3
    Weight -.-> S4
```

**Sources:** [bt/algos.py:595-649](), [bt/algos.py:651-690](), [tests/test_algos.py:1440-1458]()

## SelectMomentum: Composite Algo

The `SelectMomentum` algo is a convenience wrapper that combines `StatTotalReturn` and `SelectN` into a single algo. It's implemented as an `AlgoStack`.

### Class Definition

[bt/algos.py:651-690]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `n` | int | (required) | Number of securities to select |
| `lookback` | DateOffset | `pd.DateOffset(months=3)` | Lookback period for returns |
| `lag` | DateOffset | `pd.DateOffset(days=0)` | Lag for return calculation |
| `sort_descending` | bool | `True` | Select highest returns (momentum) |
| `all_or_none` | bool | `False` | Require exactly n securities or select none |

### Implementation

```python
class SelectMomentum(AlgoStack):
    def __init__(self, n, lookback=..., lag=..., 
                 sort_descending=True, all_or_none=False):
        super(SelectMomentum, self).__init__(
            StatTotalReturn(lookback=lookback, lag=lag),
            SelectN(n=n, sort_descending=sort_descending, 
                   all_or_none=all_or_none)
        )
```

### Usage Example

```python
# These are equivalent:

# Option 1: Using SelectMomentum
algo1 = bt.algos.SelectMomentum(
    n=5, 
    lookback=pd.DateOffset(months=3)
)

# Option 2: Using separate algos
algo2 = bt.AlgoStack(
    bt.algos.StatTotalReturn(lookback=pd.DateOffset(months=3)),
    bt.algos.SelectN(n=5, sort_descending=True)
)
```

**Sources:** [bt/algos.py:651-690](), [tests/test_algos.py:1440-1458]()

## Data Flow Architecture

Statistical algos are stateless and idempotent for a given date. They read from immutable data sources and write to transient temp storage.

```mermaid
graph TB
    subgraph "Read-Only Data"
        Universe["target.universe<br/>(DataFrame)"]
        Additional["Additional Data<br/>via get_data()"]
    end
    
    subgraph "Statistical Algo"
        Extract["Extract Price Slice"]
        Compute["Compute Metric<br/>(returns, vol, etc)"]
        Store["Store in temp['stat']"]
    end
    
    subgraph "Transient State"
        TempStat["temp['stat']<br/>(Series)<br/>Cleared each period"]
    end
    
    subgraph "Consumer Algos"
        SelectN["SelectN<br/>Sort by stat"]
        Custom["Custom Algo<br/>Use stat for logic"]
    end
    
    Universe --> Extract
    Additional --> Extract
    Extract --> Compute
    Compute --> Store
    Store --> TempStat
    TempStat --> SelectN
    TempStat --> Custom
```

**Sources:** [bt/algos.py:883-953](), [bt/core.py]()

## Error Handling

Statistical algos return `False` to halt algo chain execution when:

1. **Insufficient data**: When `t0` (current date minus lag) is not in the stat DataFrame index
2. **Data unavailable**: When the lookback period extends before available data

This prevents strategies from executing with incomplete information.

### Example: Data Validation

```python
# StatTotalReturn returns False if insufficient history
algo_stack = bt.AlgoStack(
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.StatTotalReturn(lookback=pd.DateOffset(months=6)),
    # If returns False, chain stops here
    # SelectN never executes
    bt.algos.SelectN(n=5),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
)

# Strategy won't rebalance until 6 months of data available
```

**Sources:** [bt/algos.py:906-917](), [bt/algos.py:946-953]()

## Common Patterns

### Pattern 1: Momentum Strategy

```python
strategy = bt.Strategy(
    'momentum',
    [
        bt.algos.RunMonthly(),
        bt.algos.SelectAll(),
        bt.algos.StatTotalReturn(lookback=pd.DateOffset(months=6)),
        bt.algos.SelectN(n=10, sort_descending=True),
        bt.algos.WeighEqually(),
        bt.algos.Rebalance()
    ]
)
```

### Pattern 2: Custom Metric Selection

```python
# Compute custom Sharpe ratio metric externally
sharpe_ratios = compute_rolling_sharpe(data, window=252)

strategy = bt.Strategy(
    'sharpe_select',
    [
        bt.algos.RunQuarterly(),
        bt.algos.SelectAll(),
        bt.algos.SetStat(sharpe_ratios),
        bt.algos.SelectN(n=5, sort_descending=True),
        bt.algos.WeighEqually(),
        bt.algos.Rebalance()
    ]
)
```

### Pattern 3: Lagged Momentum

```python
# Use 2-day lag to ensure data availability
strategy = bt.Strategy(
    'lagged_momentum',
    [
        bt.algos.RunWeekly(),
        bt.algos.SelectAll(),
        bt.algos.StatTotalReturn(
            lookback=pd.DateOffset(months=1),
            lag=pd.DateOffset(days=2)
        ),
        bt.algos.SelectN(n=20, sort_descending=True),
        bt.algos.WeighInvVol(lookback=pd.DateOffset(months=1)),
        bt.algos.Rebalance()
    ]
)
```

**Sources:** [bt/algos.py:651-690](), [tests/test_algos.py:1440-1458]()

## Relationship to Other Algos

Statistical algos produce the `stat` that several other algos consume:

| Consumer Algo | Stat Usage |
|--------------|------------|
| `SelectN` | Sorts securities by stat value |
| `SelectMomentum` | Internally uses `StatTotalReturn` |
| Custom Algos | Can read `temp['stat']` for any logic |

The `temp['selected']` list typically flows through the pipeline:

1. Selection algo (e.g., `SelectAll`) sets initial `selected` list
2. Statistical algo computes `stat` for those in `selected`
3. Selection algo (e.g., `SelectN`) filters `selected` based on `stat`
4. Weighting algo uses filtered `selected` list
5. Rebalancing algo executes on final `selected` set

**Sources:** [bt/algos.py:595-649](), [bt/algos.py:651-690]()

## Testing and Validation

The test suite validates statistical algo behavior:

### SetStat Tests

[tests/test_algos.py:1301-1357]()

- Verifies stat extraction at correct dates
- Tests both DataFrame and string-based data lookup
- Validates lag parameter behavior

### StatTotalReturn Tests

[tests/test_algos.py:1359-1377]()

- Confirms total return calculations
- Tests lookback period functionality
- Validates integration with `SelectN`

### Integration Tests

[tests/test_algos.py:1440-1458]()

- Tests `SelectMomentum` composite algo
- Validates end-to-end stat → select → weight pipeline

**Sources:** [tests/test_algos.py:1301-1458]()

---

# Page: Weighting Strategies

# Weighting Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [tests/test_algos.py](tests/test_algos.py)

</details>



Weighting algorithms in the bt framework determine how capital is allocated across selected securities in a trading strategy. They operate as part of the algorithmic pipeline, taking a list of selected securities and calculating appropriate weights to assign to each one. These weights are later used by execution algorithms like `Rebalance` to adjust the portfolio's positions accordingly.

For information about how securities are selected before weighting, see [Selection Algorithms](#4.1). For details on how weights are applied to execute trades, see [Rebalancing and Execution Algorithms](#4.4).

## Role in the Strategy Execution Flow

Weighting algorithms typically operate after selection algorithms and before execution algorithms in the bt framework's workflow. They represent the middle stage of the common "select-weight-execute" pattern in quantitative trading strategies.

```mermaid
flowchart TD
    subgraph "Strategy Execution Pipeline"
        SelectionStage["Selection Stage"]
        WeightingStage["Weighting Stage"]
        ExecutionStage["Execution Stage"]
        
        SelectionStage --> |"target.temp['selected']"| WeightingStage
        WeightingStage --> |"target.temp['weights']"| ExecutionStage
    end
    
    subgraph "Common Weighting Algorithms"
        WeighEqually["WeighEqually\n(Equal weight allocation)"]
        WeighInvVol["WeighInvVol\n(Inverse volatility weighting)"]
        WeighERC["WeighERC\n(Equal risk contribution)"]
        WeighSpecified["WeighSpecified\n(User-defined weights)"]
        WeighTarget["WeighTarget\n(Time-varying target weights)"]
        ScaleWeights["ScaleWeights\n(Scale existing weights)"]
    end
    
    WeightingStage --> WeighEqually
    WeightingStage --> WeighInvVol
    WeightingStage --> WeighERC
    WeightingStage --> WeighSpecified
    WeightingStage --> WeighTarget
    WeightingStage --> ScaleWeights
```

Sources: [bt/algos.py:955-1248]()

## Core Implementation Details

All weighting algorithms in bt:

1. Inherit from the `Algo` base class
2. Implement the `__call__` method that takes a `target` parameter (typically a Strategy instance)
3. Access the list of selected securities from `target.temp['selected']`
4. Calculate weights and store them in `target.temp['weights']` as a dictionary mapping security names to weights
5. Return `True` to continue execution of the algorithm stack

## Available Weighting Algorithms

The bt framework provides several weighting algorithms to support different portfolio construction methodologies:

### WeighEqually

The most straightforward weighting scheme that distributes capital equally among all selected securities.

```python
# Usage example
strategy = bt.Strategy('equal_weight', [
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])
```

**Implementation details:**
- Sets each security's weight to 1/n, where n is the number of selected securities
- If no securities are selected, creates an empty weights dictionary

Sources: [bt/algos.py:955-983]()

### WeighSpecified

Allows setting fixed, pre-determined weights for specific securities.

```python
# Usage example
strategy = bt.Strategy('specified_weights', [
    bt.algos.SelectAll(),
    bt.algos.WeighSpecified(aapl=0.5, msft=0.3, goog=0.2),
    bt.algos.Rebalance()
])
```

**Implementation details:**
- Takes keyword arguments where keys are security names and values are desired weights
- Creates a copy of the specified weights to avoid modifying the original weights

Sources: [bt/algos.py:986-1007]()

### WeighInvVol

Implements a risk-based weighting approach where securities are weighted inversely proportional to their volatility, allocating more capital to less volatile assets.

```python
# Usage example
strategy = bt.Strategy('inverse_vol', [
    bt.algos.SelectAll(),
    bt.algos.WeighInvVol(lookback=pd.DateOffset(months=3)),
    bt.algos.Rebalance()
])
```

**Parameters:**
- `lookback`: DateOffset defining the period used to calculate volatility (default: 3 months)
- `lag`: DateOffset that offsets the calculation period from the current date (default: 0 days)

**Implementation details:**
- Calculates the volatility for each selected security over the specified lookback period
- Sets weights inversely proportional to volatility
- Handles edge cases (single security, no securities)

Sources: [bt/algos.py:1089-1129]()

### WeighERC

Implements Equal Risk Contribution weighting, an extension of inverse volatility weighting that also accounts for correlations between assets.

```python
# Usage example
strategy = bt.Strategy('erc', [
    bt.algos.SelectAll(),
    bt.algos.WeighERC(
        lookback=pd.DateOffset(months=3),
        covar_method='ledoit-wolf',
        risk_parity_method='ccd'
    ),
    bt.algos.Rebalance()
])
```

**Parameters:**
- `lookback`: DateOffset defining the period used for covariance calculation (default: 3 months)
- `initial_weights`: Optional starting weights for optimization (default: inverse volatility)
- `risk_weights`: Optional target risk weights (default: equal risk)
- `covar_method`: Method for estimating covariance matrix (default: 'ledoit-wolf')
- `risk_parity_method`: Optimization method for risk parity (default: 'ccd')
- `maximum_iterations`: Maximum iterations for optimization (default: 100)
- `tolerance`: Convergence tolerance (default: 1e-8)

**Implementation details:**
- Uses sklearn's covariance estimation methods
- Implements risk-parity optimization to equalize risk contribution
- The resulting portfolio balances risk between minimum variance and equal weighting

Sources: [bt/algos.py:1132-1248]()

### WeighTarget

Uses a pre-calculated DataFrame of target weights to set position weights at each date.

```python
# Usage example
# target_weights is a DataFrame with dates as index and securities as columns
strategy = bt.Strategy('target_weight', [
    bt.algos.WeighTarget(target_weights),
    bt.algos.Rebalance()
])
```

**Implementation details:**
- Takes a DataFrame with dates as index and securities as columns
- Looks up weights for the current date and sets them in `target.temp['weights']`
- Returns `False` if no weights exist for the current date, preventing execution
- Can be used for time-varying allocation strategies or implementing signals from external models

Sources: [bt/algos.py:1036-1086]()

### ScaleWeights

Scales existing weights by a specified factor, useful for implementing leveraged or short strategies.

```python
# Usage example
strategy = bt.Strategy('leveraged', [
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),
    bt.algos.ScaleWeights(2.0),  # 2x leverage
    bt.algos.Rebalance()
])
```

**Parameters:**
- `scale`: Float multiplier applied to existing weights

**Implementation details:**
- Multiplies each weight in `target.temp['weights']` by the scaling factor
- Useful for implementing short strategies (negative scale) or leveraged strategies (scale > 1)

Sources: [bt/algos.py:1010-1033]()

## Data Flow in Weighting Algorithms

The following diagram illustrates the data flow within and around weighting algorithms in the bt framework:

```mermaid
flowchart TD
    subgraph "Data Flow Through Weighting Process"
        InputData["Input Data\n(Historical prices, etc.)"]
        TempSelected["target.temp['selected']\n(List of selected securities)"]
        WeightingAlgo["Weighting Algorithm"]
        TempWeights["target.temp['weights']\n(Dictionary of security:weight)"]
        Rebalance["Rebalance Algorithm"]
        PortfolioChanges["Portfolio Position Adjustments"]
        
        InputData --> WeightingAlgo
        TempSelected --> WeightingAlgo
        WeightingAlgo --> TempWeights
        TempWeights --> Rebalance
        Rebalance --> PortfolioChanges
    end
    
    subgraph "Common Weighting Calculations"
        HistoricalReturns["Historical Returns"]
        VolatilityCalc["Volatility Calculation"]
        CorrelationCalc["Correlation Matrix"]
        OptimizationMethods["Optimization Methods"]
        TargetFunction["Target Weighting Function"]
        
        HistoricalReturns --> VolatilityCalc
        HistoricalReturns --> CorrelationCalc
        VolatilityCalc --> OptimizationMethods
        CorrelationCalc --> OptimizationMethods
        OptimizationMethods --> TargetFunction
        TargetFunction --> WeightingAlgo
    end
```

Sources: [bt/algos.py:955-1248]()

## Comparison of Weighting Approaches

| Algorithm | Primary Purpose | Risk Consideration | Typical Use Cases | Complexity |
|-----------|----------------|-------------------|-------------------|------------|
| `WeighEqually` | Equal capital allocation | None | Baseline strategies, equal opportunity allocation | Low |
| `WeighSpecified` | Fixed allocation | Manual | Implementing external models, fixed asset allocation | Low |
| `WeighInvVol` | Risk-based allocation | Volatility only | Risk parity strategies, defensive portfolios | Medium |
| `WeighERC` | Risk contribution equalization | Volatility + Correlation | Sophisticated risk parity, institutional portfolios | High |
| `WeighTarget` | Time-varying allocation | External | Signal-based strategies, regime-switching models | Medium |
| `ScaleWeights` | Portfolio leverage | Amplifies existing | Leveraged strategies, short selling | Low |

## Creating Custom Weighting Algorithms

To create a custom weighting algorithm, you need to:

1. Subclass the `Algo` base class
2. Implement the `__call__` method that sets `target.temp['weights']`
3. Return `True` to continue algorithm stack execution

Example template for a custom weighting algorithm:

```python
class CustomWeighting(bt.Algo):
    def __init__(self, param1, param2):
        self.param1 = param1
        self.param2 = param2
        
    def __call__(self, target):
        # Get selected securities
        selected = target.temp['selected']
        
        # Calculate weights
        weights = {}
        for sec in selected:
            # Your custom weighting logic here
            weights[sec] = ...
            
        # Set weights and return
        target.temp['weights'] = weights
        return True
```

## Weighting Algorithm Inheritance Structure

This diagram shows the inheritance structure of the weighting algorithms in the bt framework:

```mermaid
classDiagram
    class Algo {
        <<base class>>
        +__call__(target) bool
    }
    
    class WeighEqually {
        +__call__(target) bool
    }
    
    class WeighSpecified {
        -weights dict
        +__init__(**weights)
        +__call__(target) bool
    }
    
    class WeighInvVol {
        -lookback DateOffset
        -lag DateOffset
        +__init__(lookback, lag)
        +__call__(target) bool
    }
    
    class WeighERC {
        -lookback DateOffset
        -initial_weights list
        -risk_weights list
        -covar_method str
        -risk_parity_method str
        -maximum_iterations int
        -tolerance float
        -lag DateOffset
        +__init__(lookback, initial_weights, risk_weights, covar_method, risk_parity_method, maximum_iterations, tolerance, lag)
        +__call__(target) bool
    }
    
    class WeighTarget {
        -weights_name str
        -weights DataFrame
        +__init__(weights)
        +__call__(target) bool
    }
    
    class ScaleWeights {
        -scale float
        +__init__(scale)
        +__call__(target) bool
    }
    
    Algo <|-- WeighEqually
    Algo <|-- WeighSpecified
    Algo <|-- WeighInvVol
    Algo <|-- WeighERC
    Algo <|-- WeighTarget
    Algo <|-- ScaleWeights
```

Sources: [bt/algos.py:955-1248]()

## Example Strategy Using Multiple Weighting Algorithms

Here's a sequence diagram showing how a strategy might combine different weighting algorithms for complex allocation logic:

```mermaid
sequenceDiagram
    participant Strategy as "Strategy"
    participant SelectAll as "SelectAll"
    participant Selection as "SelectMomentum(n=5)"
    participant Weighting1 as "WeighInvVol()"
    participant Weighting2 as "ScaleWeights(0.5)"
    participant Execution as "Rebalance()"
    
    Strategy->>SelectAll: __call__(target)
    SelectAll-->>Strategy: Set target.temp['selected'] = all securities
    
    Strategy->>Selection: __call__(target)
    Selection-->>Strategy: Filter to top 5 momentum securities
    
    Strategy->>Weighting1: __call__(target)
    Note over Weighting1: Calculate inverse volatility weights
    Weighting1-->>Strategy: Set target.temp['weights']
    
    Strategy->>Weighting2: __call__(target)
    Note over Weighting2: Scale weights by 0.5 (50% allocation)
    Weighting2-->>Strategy: Update target.temp['weights']
    
    Strategy->>Execution: __call__(target)
    Execution-->>Strategy: Adjust positions based on weights
```

Sources: [bt/algos.py:955-1248](), [tests/test_algos.py:1072-1123]()

## Practical Considerations

When implementing weighting algorithms, consider the following:

1. **Data requirements**: Algorithms like `WeighInvVol` and `WeighERC` need sufficient historical data to calculate volatilities and correlations
2. **Transaction costs**: More complex weighting schemes may lead to higher turnover and transaction costs
3. **Performance impact**: Complex optimization may slow down backtests significantly
4. **Implementation practicality**: Some weighting schemes may result in many small positions that would be impractical to implement in a real portfolio
5. **Singularity issues**: Covariance matrices can become singular with many assets and short histories

## Summary

Weighting algorithms form a crucial part of the bt framework's backtesting pipeline, allowing for diverse capital allocation strategies. From simple equal weighting to sophisticated risk-based approaches, these algorithms provide the flexibility needed to implement various quantitative investment strategies. By storing the weights in the `target.temp['weights']` dictionary, they enable seamless integration with selection and execution algorithms to form a complete trading strategy.

---

# Page: Weight Adjustment

# Weight Adjustment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [tests/test_algos.py](tests/test_algos.py)

</details>



## Purpose and Scope

This page documents algorithms that modify target weights after they have been calculated by weighting algorithms. These algos adjust the `temp['weights']` dictionary to apply constraints, scaling, or risk-based modifications before execution.

For information about algorithms that initially calculate weights, see [Weighting Strategies](#4.4). For information about executing the final weights, see [Rebalancing and Execution](#4.6).

## Overview

Weight adjustment algorithms operate on the `temp['weights']` dictionary that has been set by weighting algos. They modify these weights to satisfy various constraints or objectives while preserving the overall intent of the weighting strategy. All weight adjustment algos both require and update `temp['weights']`.

```mermaid
graph LR
    subgraph "Typical Algo Stack Flow"
        Selection["Selection Algo<br/>(sets temp['selected'])"]
        Weighting["Weighting Algo<br/>(sets temp['weights'])"]
        Adjustment["Weight Adjustment<br/>(modifies temp['weights'])"]
        Execution["Rebalance<br/>(executes temp['weights'])"]
        
        Selection --> Weighting
        Weighting --> Adjustment
        Adjustment --> Execution
    end
    
    style Adjustment fill:#f9f9f9
```

**Diagram: Position of Weight Adjustment in Algo Stack**

Sources: [bt/algos.py:1-2400]()

The framework provides four primary weight adjustment algorithms:

| Algorithm | Purpose | Common Use Case |
|-----------|---------|-----------------|
| `ScaleWeights` | Multiply all weights by a constant | Going short, leverage, or fixed income sizing |
| `LimitWeights` | Cap maximum weight for any security | Prevent concentration risk |
| `LimitDeltas` | Limit how much weights can change | Model trading constraints |
| `TargetVol` | Scale weights to achieve target volatility | Risk-based position sizing |

Sources: [bt/algos.py:1011-1503]()

## ScaleWeights

The `ScaleWeights` algo multiplies all weights by a constant scaling factor. This is the simplest weight adjustment algorithm.

### Implementation

```mermaid
graph TB
    Input["temp['weights']<br/>{c1: 0.5, c2: 0.3, c3: 0.2}"]
    Algo["ScaleWeights(scale=2.0)"]
    Output["temp['weights']<br/>{c1: 1.0, c2: 0.6, c3: 0.4}"]
    
    Input --> Algo
    Algo --> Output
```

**Diagram: ScaleWeights Transformation**

The algorithm iterates over all entries in `temp['weights']` and multiplies each value by the scale factor:

```python
target.temp["weights"] = {k: self.scale * w for k, w in target.temp["weights"].items()}
```

Sources: [bt/algos.py:1011-1034]()

### Use Cases

**Shorting Strategies**: Use a negative scale factor to invert positions:
```python
bt.algos.ScaleWeights(-1.0)
```

**Leverage**: Apply a scale factor greater than 1 for leveraged exposure:
```python
bt.algos.ScaleWeights(2.0)  # 2x leverage
```

**Fixed Income**: When used with `FixedIncomeStrategy`, weights represent notional exposure rather than capital allocation, often requiring scaling:
```python
bt.algos.ScaleWeights(10.0)  # 10x notional
```

Sources: [bt/algos.py:1011-1034](), [tests/test_algos.py:1115-1122]()

## LimitWeights

The `LimitWeights` algo caps the maximum weight for any individual security. If a security exceeds the limit, its weight is reduced to the limit and the excess is redistributed proportionally to other securities.

### Implementation

```mermaid
graph TB
    Input["temp['weights']<br/>{c1: 0.6, c2: 0.2, c3: 0.2}"]
    Algo["LimitWeights(limit=0.5)"]
    Check{{"Any weight > limit?"}}
    Redistribute["Reduce c1 to 0.5<br/>Redistribute 0.1 to c2, c3"]
    Output["temp['weights']<br/>{c1: 0.5, c2: 0.25, c3: 0.25}"]
    
    Input --> Algo
    Algo --> Check
    Check -->|Yes| Redistribute
    Redistribute --> Output
    Check -->|No| Output
```

**Diagram: LimitWeights Redistribution Logic**

The algorithm uses `bt.ffn.limit_weights()` which implements iterative redistribution. Excess weight from securities exceeding the limit is distributed proportionally to other securities based on their current weights.

Special case: If the limit is below the equal-weight threshold (`limit < 1.0 / len(weights)`), all weights are set to zero since no valid allocation exists.

Sources: [bt/algos.py:1390-1433]()

### Example

```mermaid
sequenceDiagram
    participant WeighAlgo as Weighting Algo
    participant Temp as temp['weights']
    participant LimitWeights
    participant FFN as ffn.limit_weights
    
    WeighAlgo->>Temp: {c1: 0.7, c2: 0.2, c3: 0.1}
    LimitWeights->>Temp: Read weights
    LimitWeights->>FFN: limit_weights(weights, 0.4)
    FFN-->>LimitWeights: {c1: 0.4, c2: 0.4, c3: 0.2}
    LimitWeights->>Temp: Update weights
```

**Diagram: LimitWeights Execution Flow**

Sources: [bt/algos.py:1390-1433](), [tests/test_algos.py:1460-1488]()

### Configuration

```python
# Limit any single security to 40% of portfolio
LimitWeights(0.4)

# Limit to 25% (equal weight for 4+ securities)
LimitWeights(0.25)
```

If the limit is too restrictive (e.g., `limit=0.2` with 3 securities each needing ≥0.33), the algo sets all weights to an empty dictionary `{}`.

Sources: [tests/test_algos.py:1476-1479]()

## LimitDeltas

The `LimitDeltas` algo constrains how much each security's weight can change from its current weight to the target weight. This is useful for modeling realistic trading constraints where large position changes may not be feasible in a single period.

### Implementation

```mermaid
graph TB
    CurrentWeights["Current Weights<br/>c1: 0.3, c2: 0.7"]
    TargetWeights["temp['weights']<br/>c1: 0.8, c2: 0.2"]
    Algo["LimitDeltas(limit=0.1)"]
    
    CalcDelta["Calculate deltas:<br/>c1: +0.5, c2: -0.5"]
    LimitDelta["Limit deltas:<br/>c1: +0.1, c2: -0.1"]
    NewWeights["temp['weights']<br/>c1: 0.4, c2: 0.6"]
    
    CurrentWeights --> Algo
    TargetWeights --> Algo
    Algo --> CalcDelta
    CalcDelta --> LimitDelta
    LimitDelta --> NewWeights
```

**Diagram: LimitDeltas Calculation**

The algorithm computes the weight change (delta) for each security and clips it to the specified limit:

```python
delta = tgt - cur
if abs(delta) > self.limit:
    tw[k] = cur + (self.limit * np.sign(delta))
```

Sources: [bt/algos.py:1332-1387]()

### Limit Types

**Global Limit** (float): Apply the same limit to all securities
```python
LimitDeltas(0.1)  # All securities limited to ±10% change
```

**Per-Security Limits** (dict): Specify different limits for different securities
```python
LimitDeltas({'c1': 0.1, 'c2': 0.2})  # c1 limited to ±10%, c2 to ±20%
```

Sources: [bt/algos.py:1359-1365](), [tests/test_algos.py:1525-1539]()

### Handling Missing Securities

The algorithm handles three cases when determining current weights:

```mermaid
graph TB
    Security["Security k"]
    InTarget{{"k in temp['weights']?"}}
    InChildren{{"k in target.children?"}}
    
    UseTarget["tgt = temp['weights'][k]"]
    UseZeroTgt["tgt = 0.0"]
    
    UseCurrent["cur = children[k].weight"]
    UseZeroCur["cur = 0.0"]
    
    CalcDelta["Calculate delta = tgt - cur"]
    
    Security --> InTarget
    InTarget -->|Yes| UseTarget
    InTarget -->|No| UseZeroTgt
    
    UseTarget --> InChildren
    UseZeroTgt --> InChildren
    
    InChildren -->|Yes| UseCurrent
    InChildren -->|No| UseZeroCur
    
    UseCurrent --> CalcDelta
    UseZeroCur --> CalcDelta
```

**Diagram: LimitDeltas Security Handling**

The algorithm considers the union of all securities in both `temp['weights']` and `target.children`, treating missing entries as zero weight.

Sources: [bt/algos.py:1367-1386]()

### Use Case Example

Model a strategy that can only adjust positions by 5% per day:

```python
strategy = bt.Strategy('gradual_rebal', [
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),
    bt.algos.LimitDeltas(0.05),  # Only change by 5% per period
    bt.algos.Rebalance()
])
```

This means that if a new target weight requires a 30% change, it will take approximately 6 periods to fully rebalance.

Sources: [tests/test_algos.py:1490-1554]()

## TargetVol

The `TargetVol` algo scales weights to achieve a target annualized volatility for the portfolio. Unlike the other weight adjustment algos, this one requires historical price data to estimate portfolio volatility.

### Implementation

```mermaid
graph TB
    Weights["temp['weights']"]
    Prices["Historical Prices"]
    
    Returns["Calculate Returns"]
    Covar["Estimate Covariance Matrix"]
    PortVol["Calculate Portfolio Volatility"]
    
    Scale["scale = target_vol / current_vol"]
    NewWeights["Scaled Weights"]
    
    Weights --> PortVol
    Prices --> Returns
    Returns --> Covar
    Covar --> PortVol
    
    PortVol --> Scale
    Scale --> NewWeights
```

**Diagram: TargetVol Calculation Flow**

The algorithm:
1. Extracts historical prices over the lookback period
2. Converts prices to returns
3. Estimates the covariance matrix using the specified method
4. Calculates current portfolio volatility: `vol = sqrt(w' * Σ * w * annualization_factor)`
5. Scales all weights by `target_volatility / vol`

Sources: [bt/algos.py:1436-1503]()

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `target_volatility` | float or dict | Required | Target annualized volatility |
| `lookback` | DateOffset | `pd.DateOffset(months=3)` | Historical period for estimation |
| `lag` | DateOffset | `pd.DateOffset(days=0)` | Time lag for covariance calculation |
| `covar_method` | str | `'standard'` | Method: `'standard'` or `'ledoit-wolf'` |
| `annualization_factor` | int | 252 | Periods per year (252 for daily data) |

Sources: [bt/algos.py:1457-1470]()

### Covariance Estimation

The algo supports two covariance estimation methods:

**Standard Sample Covariance**:
```python
covar = returns.cov()
```

**Ledoit-Wolf Shrinkage**:
```python
covar = sklearn.covariance.ledoit_wolf(returns)
```

The Ledoit-Wolf method provides a shrunk estimate that can be more stable, especially with limited data or many securities.

Sources: [bt/algos.py:1485-1490]()

### Per-Security Target Volatility

The `target_volatility` parameter can be a dictionary to specify different targets for different securities:

```python
TargetVol(
    target_volatility={'c1': 0.10, 'c2': 0.15},
    lookback=pd.DateOffset(months=6)
)
```

When a dictionary is provided, each security's weight is scaled by its specific target divided by the portfolio's current volatility.

Sources: [bt/algos.py:1496-1501]()

### Example Usage

```python
strategy = bt.Strategy('target_vol', [
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),
    bt.algos.TargetVol(
        target_volatility=0.10,  # 10% annualized vol
        lookback=pd.DateOffset(months=3),
        covar_method='ledoit-wolf'
    ),
    bt.algos.Rebalance()
])
```

This strategy maintains a target portfolio volatility of 10% annualized by dynamically adjusting position sizes based on recent realized volatility.

Sources: [tests/test_algos.py:1720-1782]()

## Common Usage Patterns

### Combining Multiple Adjustments

Weight adjustment algos can be chained together in the algo stack:

```mermaid
graph LR
    Weighting["WeighInvVol"]
    Limit1["LimitWeights(0.4)"]
    Limit2["LimitDeltas(0.1)"]
    TargetV["TargetVol(0.12)"]
    Rebalance["Rebalance"]
    
    Weighting --> Limit1
    Limit1 --> Limit2
    Limit2 --> TargetV
    TargetV --> Rebalance
```

**Diagram: Chaining Weight Adjustment Algos**

Each algo modifies `temp['weights']` in sequence:
1. `LimitWeights` prevents any single position from being too large
2. `LimitDeltas` prevents rapid position changes
3. `TargetVol` scales everything to achieve target volatility
4. `Rebalance` executes the final weights

Sources: [bt/algos.py:1011-1503]()

### Order Matters

The order of weight adjustment algos can significantly impact results:

```python
# Approach 1: Limit first, then target vol
[WeighEqually(), LimitWeights(0.3), TargetVol(0.10), Rebalance()]

# Approach 2: Target vol first, then limit
[WeighEqually(), TargetVol(0.10), LimitWeights(0.3), Rebalance()]
```

In Approach 1, weights are capped before volatility scaling, so the final weights may not achieve the target volatility. In Approach 2, volatility is targeted first, then concentration is limited, which may increase actual volatility.

### Fixed Income Strategies

For fixed income strategies using `FixedIncomeStrategy`, weight adjustment is often critical because weights represent notional exposure:

```python
strategy = bt.FixedIncomeStrategy('fi_strat', [
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),
    bt.algos.ScaleWeights(10.0),  # 10x leverage on notional
    bt.algos.SetNotional('notional'),
    bt.algos.Rebalance()
])
```

Sources: [bt/algos.py:1011-1034](), [bt/core.py:2800-3200]()

### Conservative Rebalancing

Combine `LimitDeltas` with periodic rebalancing to implement gradual position changes:

```python
strategy = bt.Strategy('conservative', [
    bt.algos.RunQuarterly(),  # Check quarterly
    bt.algos.SelectAll(),
    bt.algos.WeighInvVol(),
    bt.algos.LimitDeltas(0.05),  # Max 5% change per quarter
    bt.algos.Rebalance()
])
```

This ensures that even if the optimal allocation changes dramatically, positions adjust gradually over multiple periods.

Sources: [tests/test_algos.py:1490-1554]()

## Summary

Weight adjustment algorithms provide essential functionality for implementing realistic trading constraints and risk management:

- **ScaleWeights**: Simple multiplicative scaling for leverage or shorting
- **LimitWeights**: Concentration limits to prevent over-allocation
- **LimitDeltas**: Trading constraints to model gradual rebalancing
- **TargetVol**: Dynamic volatility targeting for risk-based sizing

These algos operate on `temp['weights']` between weighting and execution, allowing flexible composition of portfolio construction logic.

Sources: [bt/algos.py:1011-1503]()

---

# Page: Rebalancing and Execution

# Rebalancing and Execution Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [bt/core.py](bt/core.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [tests/test_algos.py](tests/test_algos.py)
- [tests/test_core.py](tests/test_core.py)

</details>



Rebalancing and execution algorithms in the `bt` framework are responsible for implementing the portfolio allocation decisions made by other algorithms. While selection algorithms determine which securities to include, weighting algorithms assign target weights, and timing algorithms decide when to act, rebalancing algorithms perform the actual adjustment of positions in accordance with these decisions. These algorithms are the final step in the algorithmic trading strategy pipeline, translating theoretical allocation decisions into simulated trades.

This page covers the core rebalancing mechanisms available in the `bt` library. For information about selection algorithms, see [Selection Algorithms](#4.1). For weighting algorithms, see [Weighting Algorithms](#4.2). For timing algorithms, see [Timing Algorithms](#4.3).

## Core Rebalancing Process

At its most basic, rebalancing is the process of adjusting portfolio positions to align with target weights. The diagram below illustrates where rebalancing fits in the overall algorithm workflow:

```mermaid
flowchart TD
    subgraph "Algorithm Workflow"
        direction TB
        A["Timing Algorithms"] --> B["Selection Algorithms"]
        B --> C["Weighting Algorithms"]
        C --> D["Rebalancing Algorithms"]
        
        A["Timing Algorithms (RunDaily, RunMonthly, etc.)"]
        B["Selection Algorithms (SelectAll, SelectN, etc.)"]
        C["Weighting Algorithms (WeighEqually, WeighInvVol, etc.)"]
        D["Rebalancing Algorithms (Rebalance, RunIfOutOfBounds)"]
    end
    
    E["Portfolio"] --> A
    D --> F["Updated Portfolio Positions"]
```

Sources: [bt/algos.py:426-461](). [tests/test_algos.py:426-460]()

## The Rebalance Algorithm

The `Rebalance` algorithm is the primary mechanism for portfolio rebalancing in the `bt` framework. It takes the target weights stored in the strategy's `temp["weights"]` dictionary (typically set by a weighting algorithm) and adjusts the portfolio positions accordingly.

### How Rebalance Works

```mermaid
sequenceDiagram
    participant S as "Strategy"
    participant R as "Rebalance"
    participant C as "Children (Securities)"
    
    S->>R: "Call __call__(target)"
    R->>S: "Access temp['weights']"
    R->>S: "Access capital"
    R->>S: "Access children"
    
    loop For each security in weights
        R->>C: "Calculate target_value"
        R->>C: "Calculate target_position"
        R->>C: "Adjust position"
        R->>S: "Update capital"
    end
    
    R->>S: "Return True"
```

The rebalancing process follows these steps:

1. Retrieves target weights from `temp["weights"]` 
2. For each security with a target weight:
   - Calculates the target value (weight * total_value)
   - Calculates the required position (target_value / price)
   - Adjusts the position accordingly
3. Updates the strategy's capital

### Example Usage

```python
# Create a basic rebalancing strategy
strategy = bt.Strategy('simple_rebalance', 
    [
        bt.algos.SelectAll(),
        bt.algos.WeighEqually(),
        bt.algos.Rebalance()
    ])
```

Sources: [bt/algos.py:426-459](). [tests/test_algos.py:426-458]()

## Conditional Rebalancing

Often, it's not efficient or realistic to rebalance a portfolio on every single trading day. The `RunIfOutOfBounds` algorithm allows for conditional rebalancing when security weights deviate significantly from their targets.

### RunIfOutOfBounds Algorithm

This algorithm checks if any security's current weight deviates from its target weight by more than a specified tolerance. If so, it returns `True`, triggering subsequent algorithms in the stack (typically a `Rebalance` algorithm).

```mermaid
flowchart TD
    A["RunIfOutOfBounds"] --> B{"temp['weights'] exists?"}
    B -- "No" --> C["Return True (rebalance)"]
    B -- "Yes" --> D["Get target weights"]
    
    D --> E["Check each security"]
    
    E --> F{"Weight deviation > tolerance?"}
    F -- "Yes" --> G["Return True (rebalance)"]
    F -- "No" --> H["Check next security"]
    
    H --> F
    H -- "All securities checked" --> I["Return False (no rebalance)"]
```

### Example Usage

```python
# Create a strategy that rebalances when weights deviate by more than 5%
strategy = bt.Strategy('threshold_rebalance', 
    [
        bt.algos.RunMonthly(),
        bt.algos.SelectAll(),
        bt.algos.WeighEqually(),
        bt.algos.RunIfOutOfBounds(0.05),
        bt.algos.Rebalance()
    ])
```

Sources: [bt/algos.py:376-417](). [tests/test_algos.py:344-375]()

## Handling Commissions and Cash

The rebalancing process in `bt` can account for practical considerations like trading commissions and cash reserves.

### Commissions

When a strategy has commissions enabled (via `set_commissions()`), the `Rebalance` algorithm automatically factors these costs into the rebalancing process, reducing the available capital accordingly.

```python
# Set a fixed commission of $1 per trade
strategy.set_commissions(lambda q, p: 1)
```

### Cash Reserves

The rebalancing process can maintain a portion of the portfolio in cash by setting `temp["cash"]` to a value between 0 and 1, representing the percentage of the portfolio to keep in cash.

```python
# Set 10% of the portfolio to be kept as cash
strategy.temp["cash"] = 0.1
```

Sources: [bt/algos.py:426-459](). [tests/test_algos.py:461-536]()

## Integration with AlgoStack

Rebalancing algorithms are typically the last algorithms in an `AlgoStack`, as they implement the decisions made by previous algorithms. Here's a complete example showing how rebalancing fits into a full strategy:

```mermaid
flowchart TD
    subgraph "Complete Strategy Execution"
        A["RunMonthly"] --> B{"Date change?"}
        B -- "Yes" --> C["SelectAll"]
        B -- "No" --> Z["End (No Action)"]
        
        C --> D["WeighEqually"]
        D --> E["RunIfOutOfBounds"]
        E --> F{"Weights out of bounds?"}
        
        F -- "Yes" --> G["Rebalance"]
        F -- "No" --> Z
        
        G --> Z["End (Actions Complete)"]
    end
```

### Example of a Complete Strategy

```python
# Monthly strategy that rebalances when allocations deviate by more than 10%
strategy = bt.Strategy('monthly_threshold_rebalance', 
    [
        bt.algos.RunMonthly(),
        bt.algos.SelectAll(),
        bt.algos.WeighEqually(),
        bt.algos.RunIfOutOfBounds(0.10),
        bt.algos.Rebalance()
    ])
```

Sources: [bt/algos.py:426-459](). [tests/test_algos.py:344-536]()

## Advanced Features

### Fixed Income Support

The `Rebalance` algorithm has built-in support for fixed income strategies. When used with `FixedIncomeStrategy` and related securities like `CouponPayingSecurity`, it handles notional values appropriately.

### Rebalance Update Count Optimization

The `Rebalance` algorithm is optimized to minimize unnecessary updates to child securities. It only updates securities whose weights are changing during the rebalancing process.

Sources: [bt/algos.py:426-459](). [tests/test_algos.py:539-604](). [tests/test_algos.py:607-644]()

## Best Practices

1. **Minimize Rebalancing Frequency**: Use timing algorithms (like `RunMonthly`) and/or conditional rebalancing (`RunIfOutOfBounds`) to reduce unnecessary trading.

2. **Account for Costs**: When backtesting, include realistic commission models to get a more accurate assessment of strategy performance.

3. **Consider Cash Reserves**: In volatile markets, maintaining a cash buffer can provide flexibility and reduce the impact of sharp market movements.

4. **Combine with Appropriate Selection and Weighting**: Ensure your rebalancing strategy is compatible with your security selection and weighting approaches.

Sources: [bt/algos.py:376-417](). [bt/algos.py:426-459]()

---

# Page: Risk Management

# Risk Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [tests/test_algos.py](tests/test_algos.py)

</details>



This page documents the risk management algorithms in bt, which enable tracking and hedging of portfolio risk exposures. These algorithms are primarily used in fixed income strategies but can be applied to any asset class where risk can be decomposed into measurable factors.

For information about fixed income-specific risk tracking and hedging workflows, see [Risk Tracking and Hedging](#6.3). For general algorithm concepts, see [Algorithms](#4).

---

## Overview

The bt framework provides two core risk management algorithms:

| Algorithm | Purpose | Key Function |
|-----------|---------|--------------|
| `UpdateRisk` | Track risk exposures | Computes `position × unit_risk` for each security |
| `HedgeRisks` | Hedge risk exposures | Solves for hedge positions to neutralize target risks |

These algorithms work together to implement systematic risk management workflows where:
1. Positions generate risk exposures
2. Risk exposures are measured using `UpdateRisk`
3. Hedge positions are computed using `HedgeRisks`
4. Hedge effectiveness is verified using `UpdateRisk` again

The framework supports multiple simultaneous risk measures (e.g., duration risk, convexity risk, spread risk) and can handle both fully-determined and under/over-determined hedge systems.

Sources: [bt/algos.py:2021-2305]()

---

## UpdateRisk: Tracking Risk Exposures

The `UpdateRisk` algo computes and tracks risk exposures for a strategy and its child securities.

### Basic Mechanism

```mermaid
graph LR
    subgraph "Input Data"
        UnitRisk["unit_risk DataFrame<br/>risk per unit position"]
    end
    
    subgraph "Node State"
        Position["Security.position<br/>current holdings"]
    end
    
    subgraph "UpdateRisk Algo"
        Compute["Compute Risk<br/>risk = position × unit_risk"]
    end
    
    subgraph "Output"
        SecRisk["Security.risk[name]<br/>risk by security"]
        StratRisk["Strategy.risk[name]<br/>aggregated risk"]
        History["Strategy.risks[name]<br/>optional time series"]
    end
    
    UnitRisk --> Compute
    Position --> Compute
    Compute --> SecRisk
    SecRisk --> StratRisk
    Compute --> History
```

Sources: [bt/algos.py:2021-2117]()

### Constructor and Parameters

```python
UpdateRisk(risk_name, history=False)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `risk_name` | str | Name of the risk measure (e.g., "PVBP", "Duration") |
| `history` | bool/int | Controls history tracking: `False` (no history), `1` (strategy-level only), `2` (strategy and security-level) |

The `risk_name` must correspond to a key in the `unit_risk` dictionary passed to `Strategy.setup()` via the `additional_data` parameter.

Sources: [bt/algos.py:2021-2040]()

### Data Requirements

The algo requires a `unit_risk` DataFrame with:
- **Index**: Same dates as the main price data
- **Columns**: Security names matching the strategy's universe
- **Values**: Risk per unit position for each security on each date

Example unit risk DataFrame for PVBP (price value of a basis point):

```
            Security1  Security2  Security3
2010-01-01       0.05      0.08      0.10
2010-01-02       0.05      0.08      0.10
2010-01-03       0.06      0.09      0.11
```

This is passed during setup:
```python
strategy.setup(data, unit_risk={'PVBP': pvbp_data})
```

Sources: [bt/algos.py:2042-2068](), [tests/test_algos.py:2034-2035]()

### Risk Computation

On each call, `UpdateRisk` performs the following computation for each security:

```
security.risk[risk_name] = security.position * unit_risk.loc[date, security_name]
```

The strategy-level risk is the sum of all security-level risks:

```
strategy.risk[risk_name] = sum(security.risk[risk_name] for security in children)
```

Sources: [bt/algos.py:2070-2093]()

### History Tracking Modes

```mermaid
graph TB
    subgraph "history=False"
        NoHist["Only current values<br/>stored in .risk dict"]
    end
    
    subgraph "history=1"
        Level1["Strategy.risks[name]<br/>time series created<br/>Securities: no history"]
    end
    
    subgraph "history=2"
        Level2["Strategy.risks[name] AND<br/>Security.risks[name]<br/>time series created"]
    end
    
    Default["UpdateRisk"] --> NoHist
    Strat["UpdateRisk<br/>history=1"] --> Level1
    Full["UpdateRisk<br/>history=2"] --> Level2
```

When history tracking is enabled, risks are stored in a DataFrame where:
- **Index**: Dates
- **Columns**: Single column with the risk measure name
- **Values**: Computed risk at each date

Sources: [bt/algos.py:2095-2117](), [tests/test_algos.py:2061-2132]()

### Usage Example

Basic risk tracking without history:

```python
algo = algos.UpdateRisk("PVBP", history=False)

# In strategy setup
strategy.setup(data, unit_risk={'PVBP': pvbp_data})

# After algo runs
print(strategy.risk['PVBP'])      # Current total PVBP
print(security.risk['PVBP'])      # PVBP for each security
```

With history tracking:

```python
algo = algos.UpdateRisk("Duration", history=2)

# After backtest completes
print(strategy.risks['Duration'])   # Time series DataFrame
print(security.risks['Duration'])   # Time series DataFrame per security
```

Sources: [tests/test_algos.py:2021-2058]()

---

## HedgeRisks: Neutralizing Risk Exposures

The `HedgeRisks` algo computes and executes trades to neutralize specified risk exposures using selected hedge instruments.

### Hedging Mechanism

```mermaid
graph TB
    subgraph "Existing Positions"
        ExistPos["Primary positions<br/>generate risk"]
        UpdateRisk1["UpdateRisk<br/>measure current risks"]
    end
    
    subgraph "Hedge Instruments"
        Selected["temp['selected']<br/>hedge instruments"]
        UnitRisk["unit_risk data<br/>for hedge instruments"]
    end
    
    subgraph "HedgeRisks Algo"
        BuildSystem["Build linear system:<br/>H × R = -C"]
        Solve["Solve for H<br/>(lstsq or pinv)"]
        Execute["Transact<br/>hedge positions"]
    end
    
    subgraph "Result"
        UpdateRisk2["UpdateRisk<br/>verify hedged risks"]
        Neutralized["Risks ≈ 0"]
    end
    
    ExistPos --> UpdateRisk1
    UpdateRisk1 --> BuildSystem
    Selected --> BuildSystem
    UnitRisk --> BuildSystem
    BuildSystem --> Solve
    Solve --> Execute
    Execute --> UpdateRisk2
    UpdateRisk2 --> Neutralized
```

Where:
- **H** = Hedge positions to compute (unknowns)
- **R** = Risk matrix (unit risks for hedge instruments)
- **C** = Current risk exposures to neutralize

Sources: [bt/algos.py:2120-2305]()

### Constructor and Parameters

```python
HedgeRisks(risks, pseudo=False, throw_nan=True)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `risks` | list[str] | Names of risk measures to hedge |
| `pseudo` | bool | Use pseudo-inverse for under/over-determined systems |
| `throw_nan` | bool | Raise error if NaN values encountered in unit risk |

Sources: [bt/algos.py:2120-2135]()

### Algorithm Details

#### Step 1: Collect Current Risks

For each risk measure in `risks`, retrieve the current exposure from `target.risk[risk_name]`. This is typically set by a prior `UpdateRisk` call.

#### Step 2: Build Risk Matrix

For each selected hedge instrument and each risk measure, retrieve the unit risk value:

```
risk_matrix[risk_measure, instrument] = unit_risk[risk_measure].loc[date, instrument]
```

#### Step 3: Solve Linear System

The algo solves:

```
hedge_positions @ risk_matrix = -current_risks
```

Using `numpy.linalg.lstsq` (or `pinv` if `pseudo=True`). This finds the hedge positions that, when combined with their unit risks, neutralize the current risks.

#### Step 4: Execute Hedge Trades

For each hedge instrument, transact the computed hedge position:

```python
target.transact(hedge_quantity, instrument_name)
```

Sources: [bt/algos.py:2137-2247]()

### Pseudo-Inverse Mode

When `pseudo=True`, the algo uses `numpy.linalg.pinv` instead of `lstsq`. This provides different behavior for:

**Under-determined systems** (more hedge instruments than risks):
- Regular `lstsq`: Arbitrary solution, may not minimize positions
- Pseudo-inverse: Minimum-norm solution, distributes evenly across instruments

**Over-determined systems** (more risks than hedge instruments):
- Regular `lstsq`: Least-squares solution
- Pseudo-inverse: Least-squares solution (same behavior)

```mermaid
graph LR
    subgraph "Under-Determined"
        More["2 hedge instruments<br/>1 risk measure"]
        PseudoU["pseudo=True:<br/>Split hedge evenly"]
        RegU["pseudo=False:<br/>Arbitrary split"]
    end
    
    subgraph "Fully-Determined"
        Equal["2 hedge instruments<br/>2 risk measures"]
        Unique["Unique solution<br/>same either way"]
    end
    
    subgraph "Over-Determined"
        Fewer["1 hedge instrument<br/>2 risk measures"]
        Best["Best-fit solution<br/>same either way"]
    end
```

Sources: [bt/algos.py:2137-2247](), [tests/test_algos.py:2225-2305]()

### Handling NaN Values

If `throw_nan=True` (default), the algo raises `ValueError` if any NaN values are encountered in the unit risk matrix. This prevents solving systems with missing data.

If `throw_nan=False`, the algo attempts to solve the system anyway. NaN values will propagate through the solution, potentially resulting in no hedge positions being computed.

Sources: [bt/algos.py:2169-2180](), [tests/test_algos.py:2178-2223]()

### Requirements

The `HedgeRisks` algo requires:

1. **Prior `UpdateRisk` call**: Current risk exposures must be computed and stored in `target.risk[risk_name]` for each risk to hedge
2. **Selected hedge instruments**: `temp['selected']` must contain the names of securities to use as hedge instruments
3. **Unit risk data**: `unit_risk[risk_name]` must be available for each risk measure for all hedge instruments

Sources: [bt/algos.py:2137-2156]()

---

## Complete Risk Management Workflow

A typical risk management workflow involves multiple algos working together:

```mermaid
sequenceDiagram
    participant Strategy
    participant UpdateRisk1 as UpdateRisk<br/>("Risk1")
    participant UpdateRisk2 as UpdateRisk<br/>("Risk2")
    participant SelectThese
    participant HedgeRisks
    participant UpdateRisk3 as UpdateRisk<br/>("Risk1" verify)
    participant UpdateRisk4 as UpdateRisk<br/>("Risk2" verify)
    
    Note over Strategy: Primary positions exist
    
    Strategy->>UpdateRisk1: Measure Risk1
    UpdateRisk1-->>Strategy: risk["Risk1"] = X
    
    Strategy->>UpdateRisk2: Measure Risk2
    UpdateRisk2-->>Strategy: risk["Risk2"] = Y
    
    Strategy->>SelectThese: Select hedge instruments
    SelectThese-->>Strategy: temp["selected"] = [h1, h2]
    
    Strategy->>HedgeRisks: Compute hedges
    Note over HedgeRisks: Solve for positions<br/>to neutralize X and Y
    HedgeRisks->>Strategy: Transact h1, h2
    
    Strategy->>UpdateRisk3: Verify Risk1
    UpdateRisk3-->>Strategy: risk["Risk1"] ≈ 0
    
    Strategy->>UpdateRisk4: Verify Risk2
    UpdateRisk4-->>Strategy: risk["Risk2"] ≈ 0
```

Example AlgoStack implementation:

```python
stack = bt.AlgoStack(
    # Measure current risks
    algos.UpdateRisk("Duration"),
    algos.UpdateRisk("Convexity"),
    
    # Select hedge instruments
    algos.SelectThese(["TreasuryFuture1", "TreasuryFuture2"]),
    
    # Hedge the risks
    algos.HedgeRisks(["Duration", "Convexity"]),
    
    # Verify hedge effectiveness
    algos.UpdateRisk("Duration"),
    algos.UpdateRisk("Convexity"),
)
```

Sources: [tests/test_algos.py:2153-2160]()

---

## Integration with Fixed Income Strategies

Risk management algos are commonly used with `FixedIncomeStrategy` to hedge interest rate and other fixed income risks.

### Common Risk Measures

| Risk Measure | Description | Unit Risk Value |
|--------------|-------------|-----------------|
| PVBP | Price Value of a Basis Point | Change in price for 1bp rate move |
| DV01 | Dollar Value of 1bp | Same as PVBP |
| Duration | Modified Duration | % price change per 1% rate move |
| Convexity | Second-order rate sensitivity | Curvature of price/yield relationship |
| Spread Risk | Credit spread sensitivity | Price change per 1bp spread move |

### Workflow with SetNotional

In fixed income strategies, risk management is often combined with notional-based rebalancing:

```python
strategy = bt.FixedIncomeStrategy(
    "FixedIncome",
    algos=[
        # Set target notional
        algos.SetNotional("target_notional"),
        
        # Select and weight primary positions
        algos.SelectAll(),
        algos.WeighEqually(),
        
        # Rebalance primary positions
        algos.Rebalance(),
        
        # Measure risks from primary positions
        algos.UpdateRisk("PVBP", history=1),
        algos.UpdateRisk("Convexity", history=1),
        
        # Select hedge instruments and hedge
        algos.SelectThese(["Hedge1", "Hedge2"]),
        algos.HedgeRisks(["PVBP", "Convexity"]),
        
        # Verify hedge effectiveness
        algos.UpdateRisk("PVBP", history=1),
        algos.UpdateRisk("Convexity", history=1),
    ]
)
```

For more details on fixed income strategy implementation, see [Fixed Income Securities](#6.1) and [Risk Tracking and Hedging](#6.3).

Sources: [bt/algos.py:1661-1687]()

---

## Data Structure and State Management

### Risk Storage

Risk values are stored in multiple locations depending on the configuration:

```mermaid
graph TB
    subgraph "Current Risk (always stored)"
        NodeRisk["node.risk = {<br/>  'Risk1': float,<br/>  'Risk2': float<br/>}"]
    end
    
    subgraph "History (if history > 0)"
        StratRisks["strategy.risks = {<br/>  'Risk1': DataFrame,<br/>  'Risk2': DataFrame<br/>}"]
    end
    
    subgraph "Security History (if history == 2)"
        SecRisks["security.risks = {<br/>  'Risk1': DataFrame,<br/>  'Risk2': DataFrame<br/>}"]
    end
    
    UpdateRisk["UpdateRisk"] --> NodeRisk
    UpdateRisk --> StratRisks
    UpdateRisk --> SecRisks
```

Sources: [bt/algos.py:2070-2117]()

### Temporary State

`HedgeRisks` requires `temp['selected']` to be set by a prior selection algo:

```python
# Before HedgeRisks
temp['selected'] = ['Hedge1', 'Hedge2', 'Hedge3']

# After HedgeRisks
# Hedge positions have been transacted
# temp['selected'] is unchanged
```

Sources: [bt/algos.py:2157-2168]()

### Unit Risk Data Access

Unit risk data is accessed via `target.get_data(key)` where `key` is the risk measure name. This data must be provided during strategy setup:

```python
strategy.setup(
    prices,
    unit_risk={
        'PVBP': pvbp_dataframe,
        'Duration': duration_dataframe,
    }
)
```

Sources: [bt/algos.py:2042-2068]()

---

## Advanced Usage Patterns

### Multi-Step Hedging

For complex portfolios, you may want to hedge different risk components in sequence:

```python
stack = bt.AlgoStack(
    # Measure all risks
    algos.UpdateRisk("Duration"),
    algos.UpdateRisk("Convexity"),
    algos.UpdateRisk("SpreadRisk"),
    
    # First hedge duration with liquid instruments
    algos.SelectThese(["TreasuryFuture"]),
    algos.HedgeRisks(["Duration"]),
    
    # Then hedge convexity with options
    algos.SelectThese(["BondOption1", "BondOption2"]),
    algos.HedgeRisks(["Convexity"]),
    
    # Finally hedge spread risk with CDS
    algos.SelectThese(["CDS1", "CDS2"]),
    algos.HedgeRisks(["SpreadRisk"]),
    
    # Verify all risks are hedged
    algos.UpdateRisk("Duration"),
    algos.UpdateRisk("Convexity"),
    algos.UpdateRisk("SpreadRisk"),
)
```

Sources: [tests/test_algos.py:2153-2160]()

### Partial Hedging

To hedge only a portion of risk, you can scale the hedge positions:

```python
# First compute full hedge
algos.SelectThese(["Hedge1", "Hedge2"]),
algos.HedgeRisks(["Duration"]),

# Then scale back positions to 50% hedge
algos.SelectThese(["Hedge1", "Hedge2"]),
algos.ScaleWeights(0.5),
algos.Rebalance(),
```

Note: This approach requires careful coordination as `HedgeRisks` uses `transact()` directly, not the weight-based rebalancing system.

Sources: [bt/algos.py:1011-1035]()

### Conditional Hedging

You can conditionally hedge only when risk exceeds a threshold:

```python
stack = bt.AlgoStack(
    algos.UpdateRisk("PVBP"),
    
    # Only hedge if absolute risk > threshold
    algos.Require(
        lambda risk: abs(risk['PVBP']) > 1000,
        'risk'
    ),
    
    algos.SelectThese(["Hedge1", "Hedge2"]),
    algos.HedgeRisks(["PVBP"]),
)
```

Note: This requires the risk dict to be available in `temp`, which may require custom implementation.

Sources: [bt/algos.py:1831-1871]()

---

## Error Handling and Edge Cases

### NaN in Unit Risk

When unit risk contains NaN values:

```python
# Default behavior: raise error
hedge_algo = algos.HedgeRisks(["Risk1"], throw_nan=True)

# Graceful handling: skip hedging if NaN present
hedge_algo = algos.HedgeRisks(["Risk1"], throw_nan=False)
```

Sources: [bt/algos.py:2169-2180](), [tests/test_algos.py:2178-2223]()

### Insufficient Hedge Instruments

If there are fewer hedge instruments than risks to hedge, the system is over-determined:

```python
# 1 hedge instrument, 2 risks
# Best-fit solution: hedges partially
algos.SelectThese(["OnlyHedge"]),
algos.HedgeRisks(["Risk1", "Risk2"])
```

The hedge will minimize the total squared error across all risks but may not fully neutralize any single risk.

Sources: [bt/algos.py:2201-2230]()

### No Current Risk

If `UpdateRisk` has not been called before `HedgeRisks`, or if current risk is zero, `HedgeRisks` will compute zero hedge positions (no trades).

Sources: [bt/algos.py:2157-2168]()

### Matrix Singularity

If the risk matrix is singular (e.g., two hedge instruments with identical risk profiles), `lstsq` may fail or produce unstable results. Consider using `pseudo=True` in such cases.

Sources: [bt/algos.py:2201-2230]()

---

## Performance Considerations

### History Tracking Overhead

Enabling history tracking (`history > 0`) creates DataFrame storage and update overhead on each call. For large universes or long backtests:

- Use `history=False` if historical risk tracking is not needed
- Use `history=1` to track only strategy-level history
- Use `history=2` only when security-level risk history is required for analysis

Sources: [bt/algos.py:2095-2117]()

### Hedge Computation Complexity

The `HedgeRisks` linear system solution has complexity O(n_risks × n_instruments). For portfolios with many risks and hedge instruments, this can be a performance bottleneck if called frequently.

Consider batching hedge updates (e.g., daily or weekly instead of intraday) to reduce computational load.

Sources: [bt/algos.py:2201-2230]()

---

## Related Algos and Concepts

### SelectActive

In fixed income strategies, `SelectActive` filters out closed or rolled positions before hedging:

```python
algos.SelectActive(),  # Only active positions
algos.HedgeRisks(["PVBP"]),
```

See [Lifecycle Management](#6.2) for details.

Sources: [bt/algos.py:2308-2333]()

### SetNotional

Used to set target portfolio size in fixed income strategies before rebalancing:

```python
algos.SetNotional("notional"),
algos.Rebalance(),
```

See [Rebalancing and Execution](#4.6) for details.

Sources: [bt/algos.py:1661-1687]()

### ClosePositionsAfterDates and RollPositionsAfterDates

These algos manage position lifecycle and interact with risk management by changing positions, which changes risk exposures:

```python
algos.ClosePositionsAfterDates("maturity_dates"),
algos.UpdateRisk("PVBP"),  # Re-measure after closes
```

See [Lifecycle Management](#6.2) for details.

Sources: [bt/algos.py:2336-2433](), [bt/algos.py:2436-2665]()

---

# Page: Backtesting Engine

# Backtesting Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/backtest.py](bt/backtest.py)
- [bt/core.py](bt/core.py)
- [tests/test_backtest.py](tests/test_backtest.py)
- [tests/test_core.py](tests/test_core.py)

</details>



## Overview

The backtesting engine is the execution layer of bt that coordinates the simulation of trading strategies over historical data. It consists of three main modules located in [bt/backtest.py:1-611]():

1. **Backtest Configuration** - The `Backtest` class that wraps a `Strategy` with data and configuration parameters
2. **Execution Engine** - The `run()` function that drives the time-series simulation loop
3. **Results Analysis** - The `Result` class hierarchy that provides performance metrics and visualization

This page provides an architectural overview of the backtesting engine. For detailed information on specific components:
- See page **5.1 Backtest Configuration** for `Backtest` constructor parameters and data processing
- See page **5.2 Running Backtests** for the `bt.run()` function and execution loop details
- See page **5.3 Results and Analysis** for `Result` class methods and performance metrics

## Core Components

The backtesting engine centers on three primary classes that work together to execute and analyze strategy simulations:

### Component Class Hierarchy

```mermaid
classDiagram
    class Backtest {
        +Strategy strategy
        +DataFrame data
        +DateTimeIndex dates
        +float initial_capital
        +str name
        +dict additional_data
        +bool has_run
        +run() void
        +weights DataFrame
        +positions DataFrame
        +security_weights DataFrame
        +turnover Series
        +herfindahl_index Series
        -_process_data()
    }
    
    class Result {
        +list backtest_list
        +dict backtests
        +display_monthly_returns(backtest)
        +get_weights(backtest, filter)
        +plot_weights(backtest, filter)
        +get_security_weights(backtest, filter)
        +plot_security_weights(backtest, filter)
        +plot_histogram(backtest)
        +get_transactions(strategy_name)
        -_get_backtest(backtest)
    }
    
    class RandomBenchmarkResult {
        +str base_name
        +DataFrame r_stats
        +Series b_stats
        +plot_histogram(statistic, bins)
    }
    
    class RenormalizedFixedIncomeResult {
        -_price(strategy, value)
    }
    
    Result <|-- RandomBenchmarkResult
    Result <|-- RenormalizedFixedIncomeResult
    Backtest ..> Result : creates via run()
    Result o-- Backtest : aggregates multiple
    
    note for Backtest "bt/backtest.py:85-362"
    note for Result "bt/backtest.py:364-509"
    note for RandomBenchmarkResult "bt/backtest.py:512-567"
    note for RenormalizedFixedIncomeResult "bt/backtest.py:569-611"
```

Sources: [bt/backtest.py:85-362](), [bt/backtest.py:364-509](), [bt/backtest.py:512-567](), [bt/backtest.py:569-611]()

### Integration with Core Architecture

```mermaid
graph TB
    subgraph "User Space"
        User["User"]
        Data["Historical Data<br/>DataFrame"]
    end
    
    subgraph "bt.backtest Module"
        Backtest["Backtest<br/>bt/backtest.py:85"]
        run["run(*backtests)<br/>bt/backtest.py:17"]
        Result["Result<br/>bt/backtest.py:364"]
        RandomResult["RandomBenchmarkResult<br/>bt/backtest.py:512"]
        FIResult["RenormalizedFixedIncomeResult<br/>bt/backtest.py:569"]
    end
    
    subgraph "bt.core Module"
        Strategy["Strategy/StrategyBase<br/>bt/core.py:320"]
        AlgoStack["AlgoStack<br/>bt/core.py:1743"]
        SecurityBase["SecurityBase<br/>bt/core.py:1125"]
    end
    
    subgraph "bt.algos Module"
        Algos["Algo implementations<br/>bt/algos.py"]
    end
    
    User -->|"1. Create"| Strategy
    Strategy -->|contains| AlgoStack
    AlgoStack -->|"executes"| Algos
    Strategy -->|"has children"| SecurityBase
    
    User -->|"2. Configure"| Backtest
    Data -->|"prices"| Backtest
    Strategy -->|"deepcopy"| Backtest
    
    User -->|"3. Execute"| run
    Backtest -->|"input"| run
    
    run -->|"calls Backtest.run()"| Backtest
    Backtest -->|"drives"| Strategy
    Strategy -->|"updates"| SecurityBase
    
    run -->|"4. Returns"| Result
    Result -->|"wraps"| Backtest
    Result -->|"extends"| RandomResult
    Result -->|"extends"| FIResult
    
    Result -->|"5. Analyze"| User
```

Sources: [bt/backtest.py:17-33](), [bt/backtest.py:85-176](), [bt/backtest.py:220-262](), [bt/backtest.py:364-380](), [bt/core.py:320-364](), [bt/core.py:1125-1162](), [bt/core.py:1743-1822]()

## Execution Flow

The backtesting engine follows a fixed execution sequence that coordinates the `Backtest`, `Strategy`, and `Result` classes:

### High-Level Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant run as "bt.run()<br/>backtest.py:17"
    participant Backtest as "Backtest<br/>backtest.py:220"
    participant Strategy as "Strategy<br/>core.py:1043"
    participant AlgoStack as "AlgoStack<br/>core.py:1786"
    participant Result as "Result<br/>backtest.py:377"
    
    User->>run: "bt.run(backtest1, backtest2, ...)"
    
    loop "For each backtest"
        run->>Backtest: "backtest.run()"
        activate Backtest
        
        Backtest->>Strategy: "setup(data, **additional_data)"
        Backtest->>Strategy: "adjust(initial_capital)"
        Backtest->>Strategy: "update(dates[0])"
        
        loop "For dates[1:]"
            Backtest->>Strategy: "update(dt)"
            
            alt "not bankrupt"
                Backtest->>Strategy: "run()"
                Strategy->>AlgoStack: "__call__(target)"
                AlgoStack-->>Strategy: "True/False"
                Backtest->>Strategy: "update(dt)"
            else "bankrupt"
                Note over Backtest,Strategy: "Stop execution"
            end
        end
        
        Backtest->>Strategy: "prices.calc_perf_stats()"
        deactivate Backtest
    end
    
    run->>Result: "Result(*backtests)"
    Result-->>User: "result object"
```

Sources: [bt/backtest.py:17-33](), [bt/backtest.py:220-262](), [bt/core.py:1043-1049](), [bt/core.py:1786-1822]()

### Backtest.run() Internal Flow

The `Backtest.run()` method at [bt/backtest.py:220-262]() implements the core execution loop:

```mermaid
flowchart TD
    Start["Backtest.run()"] --> Check{"has_run?"}
    Check -->|Yes| Return[Return]
    Check -->|No| SetFlag["has_run = True"]
    
    SetFlag --> Setup["strategy.setup(data, **additional_data)"]
    Setup --> Adjust["strategy.adjust(initial_capital)"]
    Adjust --> Update0["strategy.update(dates[0])"]
    
    Update0 --> Loop["Loop: dates[1:]"]
    Loop --> UpdateDt["strategy.update(dt)"]
    
    UpdateDt --> Bankrupt{"strategy.bankrupt?"}
    Bankrupt -->|No| Run["strategy.run()"]
    Run --> UpdateDt2["strategy.update(dt)"]
    UpdateDt2 --> Loop
    
    Bankrupt -->|Yes| Break["Break loop"]
    
    Break --> Stats["stats = strategy.prices.calc_perf_stats()"]
    Loop --> Stats
    Stats --> SavePrices["_original_prices = strategy.prices"]
    SavePrices --> Return
    
    style Start fill:#e1f5ff
    style Loop fill:#fff4e1
    style Run fill:#e1ffe1
    style Stats fill:#ffe1e1
```

Sources: [bt/backtest.py:220-264]()

## Data Processing Pipeline

Before execution, the `Backtest` class processes input data to ensure proper simulation behavior. The `_process_data()` method at [bt/backtest.py:177-219]() handles this preprocessing:

### Data Preprocessing Flow

```mermaid
flowchart LR
    subgraph Input
        RawData["Input DataFrame<br/>(prices)"]
        AddlData["additional_data dict<br/>(bidoffer, coupons, etc.)"]
    end
    
    subgraph Processing["_process_data()"]
        AddT0["Add t0-1 row<br/>(all NaN values)"]
        ProcessAddl["Process additional_data<br/>Add matching t0-1 row"]
        TypeMatch["Match dtypes<br/>(avoid FutureWarning)"]
    end
    
    subgraph Output
        ProcessedData["self.data<br/>(prices with t0-1)"]
        ProcessedAddl["self.additional_data<br/>(processed)"]
        Dates["self.dates<br/>(DateTimeIndex)"]
    end
    
    RawData --> AddT0
    AddlData --> ProcessAddl
    AddT0 --> ProcessedData
    ProcessAddl --> TypeMatch
    TypeMatch --> ProcessedAddl
    ProcessedData --> Dates
```

The t0-1 row is critical for capturing Day 0 trading activity correctly. Without it, commissions or large initial trades would affect the starting price index, hiding the true total return (see [bt/backtest.py:179-194]() for details).

Sources: [bt/backtest.py:177-219]()

## Module Structure and Entry Points

The backtesting engine provides several entry points for different use cases:

### Public API Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `bt.run(*backtests, progress_bar=True)` | [bt/backtest.py:17-33]() | Primary execution function - runs multiple backtests and returns `Result` |
| `bt.Backtest(strategy, data, ...)` | [bt/backtest.py:142-176]() | Constructor for creating a backtest configuration |
| `bt.benchmark_random(backtest, random_strategy, nsim=100)` | [bt/backtest.py:36-82]() | Statistical validation against random strategies |
| `Result.get_transactions()` | [bt/backtest.py:492-509]() | Extract transaction history from backtest |

### Result Class Hierarchy

The engine provides specialized result types for different analysis needs:

```mermaid
graph TD
    ffnGroupStats["ffn.GroupStats<br/>(external library)"]
    Result["Result<br/>bt/backtest.py:364"]
    RandomResult["RandomBenchmarkResult<br/>bt/backtest.py:512"]
    FIResult["RenormalizedFixedIncomeResult<br/>bt/backtest.py:569"]
    
    ffnGroupStats -->|extends| Result
    Result -->|extends| RandomResult
    Result -->|extends| FIResult
    
    Result --> Methods1["Standard analysis:<br/>- plot()<br/>- display()<br/>- get_weights()<br/>- get_transactions()"]
    
    RandomResult --> Methods2["Random benchmarking:<br/>- plot_histogram(statistic)<br/>- r_stats (random)<br/>- b_stats (baseline)"]
    
    FIResult --> Methods3["FI renormalization:<br/>- _price(strategy, value)<br/>Uses custom normalizing<br/>denominator"]
    
    style Result fill:#e1f5ff
    style RandomResult fill:#ffe1e1
    style FIResult fill:#ffe1e1
```

Sources: [bt/backtest.py:364-380](), [bt/backtest.py:512-532](), [bt/backtest.py:569-611]()

## Key Attributes and Properties

The `Backtest` class provides several computed properties for accessing simulation results:

### Backtest Properties

| Property | Type | Description | Source |
|----------|------|-------------|--------|
| `weights` | DataFrame | Component weights over time (normalized by total value or notional) | [bt/backtest.py:266-280]() |
| `positions` | DataFrame | Security positions over time (delegated to `strategy.positions`) | [bt/backtest.py:283-287]() |
| `security_weights` | DataFrame | Individual security weights as % of total portfolio | [bt/backtest.py:290-322]() |
| `herfindahl_index` | Series | HHI concentration measure (sum of squared weights) | [bt/backtest.py:325-338]() |
| `turnover` | Series | Portfolio turnover (min of buy/sell outlays divided by NAV) | [bt/backtest.py:341-361]() |

The `weights` and `security_weights` properties handle both regular and fixed income strategies by checking `strategy.fixed_income` and using `notional_values` instead of `values` for normalization when appropriate.

Sources: [bt/backtest.py:266-361]()

### Difference Between weights and security_weights

```mermaid
graph TD
    subgraph "strategy.members"
        Root["Root Strategy<br/>value=1000"]
        S1["Sub-Strategy 1<br/>value=600"]
        S2["Sub-Strategy 2<br/>value=400"]
        Sec1["Security A<br/>value=300"]
        Sec2["Security B<br/>value=300"]
        Sec3["Security C<br/>value=400"]
    end
    
    Root --> S1
    Root --> S2
    S1 --> Sec1
    S1 --> Sec2
    S2 --> Sec3
    
    Weights["weights property<br/>All members:<br/>Root: 1.0<br/>S1: 0.6<br/>S2: 0.4<br/>A: 0.3<br/>B: 0.3<br/>C: 0.4"]
    
    SecWeights["security_weights property<br/>Securities only:<br/>A: 0.3<br/>B: 0.3<br/>C: 0.4"]
    
    Root -.->|"includes all members"| Weights
    Sec1 -.->|"only SecurityBase"| SecWeights
    Sec2 -.-> SecWeights
    Sec3 -.-> SecWeights
```

Sources: [bt/backtest.py:266-322]()

## Subsection Overview

The backtesting engine is documented across three detailed subsections:

### 5.1 Backtest Configuration

The `Backtest` class constructor at [bt/backtest.py:142-176]() accepts multiple parameters for configuring a backtest:

- **Required**: `strategy` and `data` 
- **Capital Management**: `initial_capital`, `commissions`
- **Execution Options**: `integer_positions`, `progress_bar`
- **Data Extensions**: `additional_data` dict for passing bidoffer spreads, coupons, cost_long/cost_short, and custom data accessible via `Strategy.get_data(key)`

The configuration also handles strategy deepcopying to enable reuse and sets up commission functions via `strategy.set_commissions()`.

See **page 5.1** for full details on each parameter and data preprocessing.

### 5.2 Running Backtests  

The `bt.run()` function at [bt/backtest.py:17-33]() serves as the primary execution entry point:

```python
result = bt.run(*backtests, progress_bar=True)
```

This function iterates through backtests, calling `backtest.run()` on each, which implements the time-series simulation loop. The loop at [bt/backtest.py:246-257]() calls `strategy.update()`, then `strategy.run()` (which executes the `AlgoStack`), then `strategy.update()` again to finalize the period.

Execution stops early if `strategy.bankrupt` becomes True (when root value < 0 for non-fixed-income strategies).

See **page 5.2** for execution loop internals, bankruptcy handling, and progress bar details.

### 5.3 Results and Analysis

The `Result` class at [bt/backtest.py:364-380]() extends `ffn.GroupStats` to provide:

- **Performance Statistics**: Total return, CAGR, Sharpe ratio, max drawdown, etc. via `result.stats`
- **Visualization**: `plot()`, `plot_weights()`, `plot_security_weights()`, `plot_histogram()`
- **Data Access**: `get_weights()`, `get_security_weights()`, `get_transactions()`
- **Monthly Returns**: `display_monthly_returns()`

Specialized result classes include:
- `RandomBenchmarkResult` at [bt/backtest.py:512-567]() for statistical validation via `benchmark_random()`
- `RenormalizedFixedIncomeResult` at [bt/backtest.py:569-611]() for fixed income PNL normalization

See **page 5.3** for detailed API documentation and usage examples.

Sources: [bt/backtest.py:17-33](), [bt/backtest.py:142-176](), [bt/backtest.py:220-262](), [bt/backtest.py:364-509](), [bt/backtest.py:512-611]()

## State Management During Execution

During backtest execution, the `Backtest` instance maintains several state variables:

### Backtest State Variables

| Attribute | Type | Initialized | Updated | Purpose |
|-----------|------|-------------|---------|---------|
| `has_run` | bool | `False` | Set to `True` in `run()` | Prevents duplicate execution |
| `stats` | dict | `{}` | Populated after execution | Performance statistics via `ffn` |
| `_original_prices` | Series | `None` | Saved after execution | Original strategy prices before any manipulation |
| `_weights` | DataFrame | `None` | Cached on first access | Component weights (cached for performance) |
| `_sweights` | DataFrame | `None` | Cached on first access | Security weights (cached for performance) |

The caching of `_weights` and `_sweights` at [bt/backtest.py:270-280]() and [bt/backtest.py:296-320]() improves performance when these properties are accessed multiple times.

Sources: [bt/backtest.py:171-175](), [bt/backtest.py:224-264](), [bt/backtest.py:266-322]()

## Example Usage

Here's a simple example of creating and running a backtest:

```python
# Create a strategy
strategy = bt.Strategy('simple_strategy', 
    [bt.algos.RunMonthly(),
     bt.algos.SelectAll(),
     bt.algos.WeighEqually(),
     bt.algos.Rebalance()])

# Create a backtest
backtest = bt.Backtest(strategy, data, initial_capital=100000)

# Run the backtest
result = bt.run(backtest)

# Analyze the results
result.plot()
result.display()
```

Sources: [docs/source/intro.rst:40-78]()

---

# Page: Backtest Configuration

# Backtest Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/backtest.py](bt/backtest.py)
- [tests/test_backtest.py](tests/test_backtest.py)

</details>



## Purpose and Scope

This document details the configuration options available when creating and running backtests in the bt framework. It covers initialization parameters, data handling, commission modeling, position handling, and execution settings for the `Backtest` class. For information about analyzing backtest results, see [Results Analysis](#5.2).

## Overview of Backtest Configuration

The `Backtest` class in bt combines a strategy with data to produce results. It serves as the container that applies a strategy to historical data and tracks the outcome.

```mermaid
flowchart TB
    subgraph "Backtest Configuration Components"
        Strategy["Strategy Object"]
        Data["Historical Data (DataFrame)"]
        Config["Configuration Parameters"]
        
        Config --> |"Defines"| Params["Parameters:
        - initial_capital
        - commissions
        - integer_positions
        - additional_data"]
        
        Strategy --> Backtest
        Data --> Backtest
        Params --> Backtest
        
        Backtest --> |"run()"| Results["Backtest Results"]
    end
```

Sources: [bt/backtest.py:85-141]()

## Initialization Parameters

The `Backtest` class accepts multiple configuration parameters that control its behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `strategy` | Strategy, Node, StrategyBase | required | The strategy to test |
| `data` | DataFrame | required | DataFrame with price data for the backtest universe |
| `name` | str | strategy name | Name of the backtest |
| `initial_capital` | float | 1,000,000.0 | Initial capital allocated to the strategy |
| `commissions` | function | None | Function to calculate transaction costs |
| `integer_positions` | bool | True | Whether to use integer positions for securities |
| `progress_bar` | bool | False | Whether to display a progress bar during execution |
| `additional_data` | dict | None | Additional data passed to the strategy setup |

Sources: [bt/backtest.py:142-152]()

## Strategy and Data Configuration

### Strategy Parameter

The strategy object defines the trading logic to be tested. The `Backtest` class makes a deep copy of the provided strategy to ensure it remains reusable in other backtests.

```python
# Example of creating a backtest with a strategy
backtest = bt.Backtest(strategy=my_strategy, data=price_data)
```

Sources: [bt/backtest.py:157-160]()

### Data Parameter

The data provided to the backtest should be a pandas DataFrame containing price data for all securities in the strategy's universe. The DataFrame index should be a DateTimeIndex representing the trading dates.

```mermaid
flowchart LR
    subgraph "Data Processing"
        RawData["Raw Price Data"]
        ProcessedData["Processed Data"]
        
        RawData --> |"1. Check for duplicate columns"| Check["Validate Data"]
        Check --> |"2. Add virtual t0-1 row"| VirtualRow["Add t0-1 Day With NaNs"]
        VirtualRow --> |"3. Process additional_data"| AdditionalData["Process Additional Data"]
        AdditionalData --> ProcessedData
    end
```

Important notes about data handling:
- The system checks for duplicate column names and raises an exception if found
- A virtual row at t0-1 day is added with NaNs to establish a clean starting point
- Additional data frames with matching indexes will also receive this virtual row

Sources: [bt/backtest.py:153-217]()

## Capital and Commission Configuration

### Initial Capital

The `initial_capital` parameter sets the starting capital for the strategy. This value is passed to the strategy's `adjust` method during initialization.

```python
# Example with custom initial capital
backtest = bt.Backtest(strategy=my_strategy, data=price_data, initial_capital=500000.0)
```

Sources: [bt/backtest.py:164](), [bt/backtest.py:232]()

### Commission Modeling

The `commissions` parameter accepts a function that calculates transaction costs. The function should take quantity and price as inputs and return the commission amount.

```python
# Example of a commission function (0.1% of transaction value with $1 minimum)
def commission_func(quantity, price):
    return max(1.0, abs(quantity) * price * 0.001)

backtest = bt.Backtest(
    strategy=my_strategy, 
    data=price_data, 
    commissions=commission_func
)
```

The commission function is set on the strategy using the `set_commissions` method.

Sources: [bt/backtest.py:168-169]()

## Position Handling

### Integer Positions

The `integer_positions` parameter determines whether the strategy uses integer (whole number) positions for securities. When set to `True`, all position quantities will be rounded to integers.

```python
# Example with floating-point positions
backtest = bt.Backtest(
    strategy=my_strategy, 
    data=price_data, 
    integer_positions=False
)
```

Important considerations:
- Integer positions (default) more accurately reflect real-world trading constraints
- Integer rounding can have unintended consequences when prices are high relative to capital
- When prices are high or capital is low, allocated positions might round to zero
- Setting to `False` provides more robust behavior in some scenarios

Sources: [bt/backtest.py:106-111](), [bt/backtest.py:160]()

## Additional Data Configuration

The `additional_data` parameter allows passing supplementary data to the strategy. This data is made available to the strategy and its algorithms during execution.

### Common Additional Data Types

| Data Type | Purpose |
|-----------|---------|
| `bidoffer` | Used for transaction cost modeling |
| `coupons` | Used by `CouponPayingSecurity` to determine cashflows |
| `cost_long` | Used to calculate asymmetric holding cost of long positions |
| `cost_short` | Used to calculate asymmetric holding cost of short positions |

```python
# Example with bid-offer spread data
additional_data = {
    'bidoffer': bid_offer_spreads_df  # DataFrame with same format as price data
}

backtest = bt.Backtest(
    strategy=my_strategy, 
    data=price_data, 
    additional_data=additional_data
)
```

The additional data is processed to ensure it has the same structure as the main price data, including the virtual t0-1 row.

Sources: [bt/backtest.py:112-124](), [bt/backtest.py:199-216]()

## Running the Backtest

Once a backtest is configured, it can be executed using the `run()` method:

```python
# Run a single backtest
backtest.run()

# Run multiple backtests
result = bt.run(backtest1, backtest2, backtest3)
```

```mermaid
sequenceDiagram
    participant User
    participant Backtest
    participant Strategy
    
    User->>Backtest: create(strategy, data, ...)
    User->>Backtest: run()
    
    Note over Backtest: Set has_run flag
    
    Backtest->>Strategy: setup(data, **additional_data)
    Backtest->>Strategy: adjust(initial_capital)
    
    Backtest->>Strategy: update(dates[0])
    
    loop For each date in dates[1:]
        alt Progress bar enabled
            Backtest->>Backtest: Update progress bar
        end
        
        Backtest->>Strategy: update(date)
        
        alt Not bankrupt
            Backtest->>Strategy: run()
            Backtest->>Strategy: update(date)
        end
    end
    
    Backtest->>Backtest: Calculate performance stats
```

The `run()` method:
1. Sets up the strategy with the provided data
2. Adjusts the strategy with the initial capital
3. Updates the strategy for the first date
4. Loops through remaining dates, updating and running the strategy
5. Calculates performance statistics after completion

Sources: [bt/backtest.py:218-262]()

## Multiple Backtest Execution

The `bt.run()` function provides a convenient way to run multiple backtests in sequence:

```python
result = bt.run(backtest1, backtest2, backtest3)
```

This function:
1. Runs each backtest in sequence with a progress bar
2. Returns a `Result` object containing the results of all backtests

Sources: [bt/backtest.py:17-33]()

## Benchmarking Against Random Strategies

The `bt.benchmark_random()` function helps evaluate a strategy against random alternatives:

```python
random_result = bt.benchmark_random(
    backtest=my_backtest,
    random_strategy=my_random_strategy,
    nsim=100
)
```

This function:
1. Runs the original backtest if it hasn't been run
2. Creates and runs `nsim` instances of the random strategy
3. Returns a `RandomBenchmarkResult` for comparison

This feature is useful for determining if a strategy outperforms random strategies with similar characteristics.

Sources: [bt/backtest.py:36-82]()

## Accessing Backtest Results

After running a backtest, several properties become available:

| Property | Description |
|----------|-------------|
| `weights` | DataFrame of each component's weight over time |
| `positions` | DataFrame of each component's position over time |
| `security_weights` | DataFrame of each security's weight as percentage of portfolio |
| `herfindahl_index` | Measure of portfolio concentration (sum of squared weights) |
| `turnover` | Portfolio turnover metric (min of positive/negative outlays divided by NAV) |

Sources: [bt/backtest.py:263-359]()

## Fixed Income Considerations

For fixed income strategies, weights and security weights are calculated using notional values instead of market values:

```python
# For fixed income strategies
vals = pd.DataFrame({x.full_name: x.notional_values for x in self.strategy.members})
vals = vals.div(self.strategy.notional_values, axis=0)

# For other strategies
vals = pd.DataFrame({x.full_name: x.values for x in self.strategy.members})
vals = vals.div(self.strategy.values, axis=0)
```

If you need special handling for fixed income results, the `RenormalizedFixedIncomeResult` class provides additional options.

Sources: [bt/backtest.py:271-278](), [bt/backtest.py:299-315](), [bt/backtest.py:567-608]()

---

# Page: Running Backtests

# Running Backtests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/backtest.py](bt/backtest.py)
- [tests/test_backtest.py](tests/test_backtest.py)

</details>



This document explains the execution of backtests in bt, focusing on the `bt.run()` function and the `Backtest.run()` method. It covers the execution loop, strategy updates over time, progress monitoring, and the transition from configuration to results. For details on configuring backtests before execution, see [Backtest Configuration](#5.1). For analyzing results after execution, see [Results and Analysis](#5.3).

## Overview

The backtest execution system operates through two main functions:
- **`bt.run(*backtests, progress_bar=True)`**: Entry point that orchestrates multiple backtests and returns a `Result` object
- **`Backtest.run()`**: Executes a single backtest by iterating through the date index and invoking strategy logic

## The run() Function

The `bt.run()` function serves as the primary entry point for executing backtests. It accepts one or more `Backtest` objects and returns a `Result` containing performance statistics.

```
bt.run(*backtests, progress_bar=True) -> Result
```

### Function Behavior

| Aspect | Description |
|--------|-------------|
| **Input** | Variable number of `Backtest` objects |
| **Processing** | Calls `.run()` on each backtest sequentially |
| **Output** | Single `Result` object aggregating all backtests |
| **Progress** | Optional progress bar via `tqdm` library |
| **Idempotency** | Safe to call multiple times (backtests track execution state) |

The function iterates through each backtest and invokes its `run()` method, then aggregates the results into a `Result` object that inherits from `ffn.GroupStats`:

```mermaid
graph LR
    User["User Code"] --> run["bt.run()"]
    run --> loop["for bkt in backtests"]
    loop --> bkt1["backtest1.run()"]
    loop --> bkt2["backtest2.run()"]
    loop --> bktn["backtest_n.run()"]
    bkt1 --> result["Result(*backtests)"]
    bkt2 --> result
    bktn --> result
    result --> User
```

**Sources:** [bt/backtest.py:17-33]()

## The Backtest Execution Loop

The `Backtest.run()` method implements the core backtesting logic through a time-series loop that updates strategy state and executes algorithm logic.

### Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant Backtest as "Backtest.run()"
    participant Strategy
    participant AlgoStack
    
    User->>Backtest: run()
    
    rect rgb(240, 240, 240)
    note right of Backtest: Setup Phase
    Backtest->>Strategy: setup(data, **additional_data)
    Backtest->>Strategy: adjust(initial_capital)
    Backtest->>Strategy: update(dates[0])
    end
    
    rect rgb(250, 250, 250)
    note right of Backtest: Time Loop (dates[1:])
    loop For each date
        Backtest->>Strategy: update(date)
        
        alt Not Bankrupt
            Backtest->>Strategy: run()
            Strategy->>AlgoStack: Execute algo chain
            AlgoStack-->>Strategy: True/False results
            Backtest->>Strategy: update(date)
        else Bankrupt
            Backtest->>Backtest: Stop execution
        end
    end
    end
    
    rect rgb(240, 240, 240)
    note right of Backtest: Finalization
    Backtest->>Strategy: prices.calc_perf_stats()
    Backtest-->>User: Backtest complete
    end
```

**Sources:** [bt/backtest.py:220-263]()

### Setup Phase

Before entering the time loop, the backtest performs three critical initialization steps:

1. **Strategy Setup** [bt/backtest.py:231]() - `self.strategy.setup(self.data, **self.additional_data)`
   - Initializes the strategy tree structure
   - Distributes market data to child securities
   - Processes additional data (coupons, bidoffer, risk data)

2. **Capital Injection** [bt/backtest.py:234]() - `self.strategy.adjust(self.initial_capital)`
   - Allocates initial capital to the strategy
   - Sets the starting cash position

3. **Initial Update** [bt/backtest.py:243]() - `self.strategy.update(self.dates[0])`
   - Updates strategy state for the dummy t0 date
   - Establishes baseline state before first trading day

### Virtual t0 Date

The backtest data includes a virtual row at `t0 - 1 day` with NaN values. This ensures that any trading action at the first actual date can be evaluated relative to a clean starting point. The virtual date prevents commission costs and trades on the first date from distorting the performance series.

| Date Index | Description | Trading | Purpose |
|------------|-------------|---------|---------|
| `dates[0]` | Virtual t0 - 1 day | No | Baseline state initialization |
| `dates[1]` | First actual date | Yes | First trading opportunity |
| `dates[2:]` | Subsequent dates | Yes | Normal trading loop |

**Sources:** [bt/backtest.py:177-218](), [bt/backtest.py:241-246]()

## Strategy Update Cycle

The execution loop calls `strategy.update(date)` at specific points to synchronize strategy state with market data. Understanding this update cycle is critical for algorithm development.

### Update Call Pattern

```mermaid
graph TB
    subgraph "Per-Date Execution Pattern"
        start["Enter date loop"] --> update1["1. update(date)"]
        update1 --> check["Check bankrupt"]
        check -->|"Not bankrupt"| run["2. strategy.run()"]
        check -->|"Bankrupt"| stop["Stop loop"]
        run --> update2["3. update(date) again"]
        update2 --> next["Next date"]
    end
    
    subgraph "Update Operations"
        upd["update(date)"] --> prices["Update prices"]
        prices --> positions["Update positions"]
        positions --> values["Calculate values"]
        values --> state["Update node state"]
    end
```

**Key Pattern:** Each date receives **two** `update()` calls when trading occurs:
1. **Pre-run update** [bt/backtest.py:252]() - Refreshes market data and node values
2. **Post-run update** [bt/backtest.py:257]() - Saves weights, values, and state after rebalancing

This dual-update pattern ensures that:
- Algorithms see current market prices during execution
- Post-rebalance state is captured for historical tracking
- Performance metrics reflect actual execution outcomes

**Sources:** [bt/backtest.py:246-258]()

### State Management During Execution

The execution system maintains several critical state variables:

| State Variable | Scope | Purpose | Reset Frequency |
|----------------|-------|---------|-----------------|
| `target.temp` | Per-run | Inter-algo communication | Every `run()` call |
| `target.perm` | Cross-run | Persistent algo state | Never (manual only) |
| `target.universe` | Backtest | Market data view | Never |
| `strategy.positions` | Backtest | Current holdings | Never (only modified) |
| `strategy._values` | Backtest | Time series of values | Never (append-only) |

**Sources:** Conceptual from architecture diagrams

## Progress Monitoring

The execution loop supports optional progress bars through two mechanisms:

### Global Progress Bar (run() function)

The `bt.run()` function displays a progress bar showing completion across all backtests:

```python
# Enable/disable at run() level
result = bt.run(backtest1, backtest2, progress_bar=True)
```

This uses the `tqdm` library [bt/backtest.py:30]() to wrap the backtest iteration.

### Per-Backtest Progress Bar

Individual `Backtest` objects support their own progress bars during the date loop:

```python
# Enable at construction
backtest = bt.Backtest(strategy, data, progress_bar=True)
```

This uses the `pyprind.ProgBar` library [bt/backtest.py:239]() to display iteration through dates.

**Progress Bar Interaction:**
- Setting `progress_bar=False` on `run()` disables the outer progress bar
- Setting `progress_bar=False` on `Backtest` disables the per-date progress bar
- Both can be independently controlled

**Sources:** [bt/backtest.py:17-33](), [bt/backtest.py:237-249](), [tests/test_backtest.py:112-138]()

## Bankruptcy Detection and Handling

The execution loop monitors strategy solvency and terminates early if bankruptcy is detected.

### Bankruptcy Check

```mermaid
graph TD
    update["strategy.update(date)"]
    update --> check{"strategy.bankrupt?"}
    check -->|"False"| execute["strategy.run()"]
    check -->|"True"| stop["Stop progress bar"]
    execute --> postupdate["strategy.update(date)"]
    postupdate --> next["Continue to next date"]
    stop --> terminate["Terminate loop"]
```

The bankruptcy check occurs after each `update()` call [bt/backtest.py:254](). If the strategy is bankrupt:
1. The `strategy.run()` call is skipped
2. The progress bar is stopped [bt/backtest.py:260]()
3. No further dates are processed

**Bankruptcy Conditions:**
Bankruptcy is determined by the strategy's `bankrupt` property, which typically triggers when:
- Capital becomes negative (depending on strategy implementation)
- Margin requirements cannot be met
- Custom bankruptcy logic in specialized strategy classes

**Sources:** [bt/backtest.py:254-260](), [tests/test_backtest.py:64-79]()

## Execution Flow Diagram

This diagram shows the complete execution flow with all key code entities:

```mermaid
stateDiagram-v2
    [*] --> Construction: "Backtest.__init__()"
    Construction --> Setup: "run() called"
    
    state Setup {
        [*] --> CheckHasRun: "Check has_run flag"
        CheckHasRun --> SetFlag: "has_run = True"
        SetFlag --> StrategySetup: "strategy.setup()"
        StrategySetup --> AdjustCapital: "strategy.adjust()"
        AdjustCapital --> InitialUpdate: "strategy.update(dates[0])"
    }
    
    Setup --> TimeLoop: "dates[1:]"
    
    state TimeLoop {
        [*] --> UpdatePre: "strategy.update(date)"
        UpdatePre --> CheckBankrupt: "Check strategy.bankrupt"
        CheckBankrupt --> StrategyRun: "Not bankrupt"
        CheckBankrupt --> [*]: "Bankrupt"
        StrategyRun --> UpdatePost: "strategy.update(date)"
        UpdatePost --> [*]
    }
    
    TimeLoop --> TimeLoop: "Next date"
    TimeLoop --> Finalization: "All dates complete"
    
    state Finalization {
        [*] --> CalcStats: "strategy.prices.calc_perf_stats()"
        CalcStats --> SavePrices: "_original_prices = strategy.prices"
        SavePrices --> [*]
    }
    
    Finalization --> [*]: "Backtest complete"
```

**Sources:** [bt/backtest.py:220-263]()

## Post-Execution State

After the execution loop completes, the `Backtest.run()` method performs finalization steps:

### Performance Statistics Calculation

```python
self.stats = self.strategy.prices.calc_perf_stats()  # Line 262
```

The `calc_perf_stats()` method (from `ffn` library) computes comprehensive performance metrics including:
- Total return
- Sharpe ratio
- Maximum drawdown
- Volatility
- And many other statistics

### Price Series Preservation

```python
self._original_prices = self.strategy.prices  # Line 263
```

The original price series is saved for future reference. This is the normalized price index starting at 100 (or PAR for fixed income).

### Property Access

After execution, several properties become accessible through lazy computation:

| Property | Description | Computation |
|----------|-------------|-------------|
| `weights` | Component weights over time | Computed from `values / total_values` |
| `security_weights` | Security weights in portfolio | Aggregated from all securities |
| `positions` | Holdings over time | Direct reference to `strategy.positions` |
| `turnover` | Turnover metrics | Computed from outlays and NAV |
| `herfindahl_index` | Concentration metric | Sum of squared weights |

**Sources:** [bt/backtest.py:262-263](), [bt/backtest.py:265-362]()

## Example Execution Pattern

A typical backtest execution follows this code pattern:

```python
# Configuration (covered in 5.1)
strategy = bt.Strategy('my_strategy', algos)
backtest = bt.Backtest(strategy, data, initial_capital=1000000)

# Execution (this section)
result = bt.run(backtest)
# Internally calls:
#   backtest.run()
#     -> strategy.setup(data)
#     -> strategy.adjust(1000000)
#     -> for each date:
#          -> strategy.update(date)
#          -> strategy.run()  # Execute algo chain
#          -> strategy.update(date)  # Save state

# Analysis (covered in 5.3)
print(result.stats)
result.plot()
```

This three-phase pattern (configuration → execution → analysis) is the standard workflow in bt.

**Sources:** [tests/test_backtest.py:95-110]()

## Execution with Multiple Backtests

The `bt.run()` function can execute multiple backtests in a single call:

```python
result = bt.run(backtest1, backtest2, backtest3)
```

### Execution Characteristics

| Aspect | Behavior |
|--------|----------|
| **Ordering** | Sequential (not parallel) |
| **Independence** | Each backtest runs independently |
| **Data Sharing** | No shared state between backtests |
| **Strategy Copying** | Each backtest has deepcopy of strategy |
| **Result Aggregation** | Single `Result` object with all performance data |

The sequential execution means:
1. `backtest1.run()` completes fully
2. `backtest2.run()` completes fully
3. `backtest3.run()` completes fully
4. `Result` is constructed with all three

This allows comparison of multiple strategies or parameter variations in a single result set.

**Sources:** [bt/backtest.py:17-33](), [tests/test_backtest.py:95-110]()

## Execution Guard: has_run Flag

The execution system prevents duplicate runs through the `has_run` flag:

```mermaid
graph LR
    call["run() called"] --> check{"has_run?"}
    check -->|"True"| return["Return immediately"]
    check -->|"False"| setflag["has_run = True"]
    setflag --> execute["Execute loop"]
    execute --> done["Complete"]
```

This mechanism ensures:
- Backtests can be safely passed to `bt.run()` multiple times
- Results remain consistent and unchanged
- Performance overhead is avoided

If you need to re-run a backtest with the same configuration, you must create a new `Backtest` object.

**Sources:** [bt/backtest.py:224-228]()

## Performance Considerations

### Loop Efficiency

The execution loop is designed for efficiency:
- Single pass through dates (no backtracking)
- Minimal object creation in hot path
- Progress bar overhead is optional
- State updates are lazy where possible

### Cython Optimization

Core update logic in `bt/core.py` can be compiled with Cython for improved performance. This affects:
- `Node.update()` calls
- Position calculations
- Value aggregation

The standard pip installation includes pre-compiled wheels where Cython optimization is enabled.

**Sources:** Conceptual from architecture diagrams and [bt/backtest.py:246-258]()

---

# Page: Results and Analysis

# Results and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/backtest.py](bt/backtest.py)
- [tests/test_backtest.py](tests/test_backtest.py)

</details>



This document explains the `Result` class and related analysis tools available after running a backtest. The Result object provides performance statistics, visualization methods, and transaction analysis capabilities.

For information about configuring and running backtests, see [Backtest Configuration](#5.1) and [Running Backtests](#5.2). For random benchmarking details, see [Random Benchmarking](#7.2).

---

## Overview

After executing `bt.run()`, the framework returns a `Result` object that aggregates performance data from one or more backtests. The Result class extends `ffn.GroupStats` to provide financial performance metrics while adding bt-specific functionality for analyzing weights, positions, and transactions.

**Sources:** [bt/backtest.py:364-382]()

---

## Result Class Architecture

```mermaid
classDiagram
    class Result {
        +backtest_list: list
        +backtests: dict
        +stats: DataFrame
        +prices: DataFrame
        +__init__(*backtests)
        +display_monthly_returns(backtest)
        +get_weights(backtest, filter)
        +plot_weights(backtest, filter, figsize, **kwds)
        +get_security_weights(backtest, filter)
        +plot_security_weights(backtest, filter, figsize, **kwds)
        +plot_histogram(backtest, **kwds)
        +get_transactions(strategy_name)
    }
    
    class ffn_GroupStats {
        <<external>>
        +stats: DataFrame
        +prices: DataFrame
        +plot()
        +display()
        +calc_perf_stats()
    }
    
    class RandomBenchmarkResult {
        +base_name: str
        +r_stats: Result
        +b_stats: Result
        +plot_histogram(statistic, figsize, title, bins, **kwargs)
    }
    
    class RenormalizedFixedIncomeResult {
        +__init__(normalizing_value, *backtests)
        -_price(s, v)
    }
    
    class Backtest {
        +strategy: StrategyBase
        +stats: ffn.PerformanceStats
        +weights: DataFrame
        +security_weights: DataFrame
        +positions: DataFrame
        +herfindahl_index: Series
        +turnover: Series
    }
    
    ffn_GroupStats <|-- Result
    Result <|-- RandomBenchmarkResult
    Result <|-- RenormalizedFixedIncomeResult
    Result o-- Backtest : aggregates
```

**Sources:** [bt/backtest.py:364-382](), [bt/backtest.py:512-533](), [bt/backtest.py:569-610]()

---

## Result Initialization

The `Result` class is typically instantiated by the `bt.run()` function, but can also be created manually:

```python
# Typical usage via bt.run()
result = bt.run(backtest1, backtest2, backtest3)

# Manual instantiation
result = Result(backtest1, backtest2, backtest3)
```

The constructor extracts price series from each backtest's strategy and passes them to `ffn.GroupStats` for statistical analysis.

### Data Structure

| Attribute | Type | Description |
|-----------|------|-------------|
| `backtest_list` | list | Backtests in original order |
| `backtests` | dict | Backtests indexed by name |
| `stats` | DataFrame | Performance statistics from ffn |
| `prices` | DataFrame | Price series for each backtest |

**Sources:** [bt/backtest.py:377-381]()

---

## Performance Statistics

Result inherits comprehensive performance metrics from `ffn.GroupStats`. These statistics are accessible via the `stats` attribute and include:

### Available Metrics

| Statistic | Description |
|-----------|-------------|
| `total_return` | Cumulative return over period |
| `cagr` | Compound Annual Growth Rate |
| `max_drawdown` | Maximum peak-to-trough decline |
| `daily_sharpe` | Daily Sharpe ratio |
| `monthly_sharpe` | Monthly Sharpe ratio |
| `daily_vol` | Daily volatility |
| `monthly_vol` | Monthly volatility |
| `calmar` | Calmar ratio (CAGR / max drawdown) |
| `avg_drawdown` | Average drawdown |
| `avg_drawdown_days` | Average drawdown duration |

Access statistics for a specific backtest:

```python
# Get all stats for first backtest
stats = result.stats['backtest_name']

# Get specific metric across all backtests
sharpe_ratios = result.stats.loc['daily_sharpe']
```

**Sources:** [bt/backtest.py:262](), [bt/backtest.py:364-379]()

---

## Weight Analysis

### Component Weights

Component weights represent the allocation to each child node in the strategy tree as a percentage of the parent strategy's value.

```mermaid
graph LR
    Backtest["Backtest"]
    Result["Result.get_weights()"]
    WeightsDF["DataFrame: weights"]
    StrategyMembers["Strategy.members"]
    
    Backtest -->|"backtest.weights"| WeightsDF
    StrategyMembers -->|"values / total_value"| WeightsDF
    Result -->|retrieves| WeightsDF
    
    WeightsDF -->|columns| MemberNames["member.full_name"]
    WeightsDF -->|index| Dates["time series"]
    WeightsDF -->|values| Percentages["% allocations"]
```

**Equity Strategies:** Weights calculated as `member.values / strategy.values`  
**Fixed Income Strategies:** Weights calculated as `member.notional_values / strategy.notional_values`

#### Methods

```python
# Get weights as DataFrame
weights_df = result.get_weights(backtest=0, filter=['child1', 'child2'])

# Plot weights over time
result.plot_weights(backtest='my_strategy', figsize=(15, 5))
```

**Sources:** [bt/backtest.py:395-431](), [bt/backtest.py:266-280]()

---

### Security Weights

Security weights represent each security's allocation as a percentage of the entire portfolio, aggregated across all levels of the strategy tree.

```mermaid
graph TD
    Root["Root Strategy"]
    Child1["Child Strategy 1"]
    Child2["Child Strategy 2"]
    SecA["Security A"]
    SecB["Security B"]
    SecC["Security C"]
    
    Root --> Child1
    Root --> Child2
    Child1 --> SecA
    Child1 --> SecB
    Child2 --> SecC
    
    SecWeights["security_weights DataFrame"]
    
    SecA -.->|"aggregated value / root.values"| SecWeights
    SecB -.->|"aggregated value / root.values"| SecWeights
    SecC -.->|"aggregated value / root.values"| SecWeights
```

The calculation traverses the entire tree, summing values for securities that appear multiple times, then dividing by the root strategy's total value.

#### Methods

```python
# Get security weights
sec_weights = result.get_security_weights(backtest=0, filter=['SPY', 'TLT'])

# Plot security weights
result.plot_security_weights(backtest='my_strategy', figsize=(15, 5))
```

**Sources:** [bt/backtest.py:433-469](), [bt/backtest.py:290-322]()

---

## Position Analysis

Beyond weights, the Backtest object provides additional position-related properties:

### Positions

Raw position quantities for each security:

```python
positions = result.backtests['strategy_name'].positions
```

### Herfindahl Index

Portfolio concentration metric ranging from 1/N (equal weight) to 1 (single asset):

```python
hhi = result.backtests['strategy_name'].herfindahl_index
effective_n_assets = 1.0 / hhi
```

Calculated as: `HHI = Σ(weight_i²)` where weights are security weights.

**Sources:** [bt/backtest.py:324-338]()

### Turnover

Measures trading activity as minimum of positive/negative outlays divided by NAV:

```python
turnover = result.backtests['strategy_name'].turnover
```

The calculation:
1. Separate outlays into positive (buys) and negative (sells)
2. Sum each category
3. Take minimum of the two
4. Divide by strategy NAV

**Sources:** [bt/backtest.py:340-361]()

---

## Transaction Analysis

### get_transactions()

Returns detailed transaction history with the following structure:

```mermaid
graph LR
    Result["Result.get_transactions()"]
    Strategy["Strategy.get_transactions()"]
    MultiIndex["MultiIndex DataFrame"]
    
    Result -->|delegates to| Strategy
    Strategy -->|returns| MultiIndex
    
    MultiIndex -->|Level 0| DateIndex["Date"]
    MultiIndex -->|Level 1| SecIndex["Security"]
    MultiIndex -->|Columns| Cols["quantity, price"]
```

#### Format

| Index Level | Description |
|-------------|-------------|
| Level 0 (Date) | Transaction date |
| Level 1 (Security) | Security name |

| Column | Description |
|--------|-------------|
| `quantity` | Number of shares/units traded |
| `price` | Execution price |

#### Usage

```python
# Get all transactions for first backtest
transactions = result.get_transactions()

# Get transactions for specific strategy
transactions = result.get_transactions(strategy_name='my_strategy')

# Example output:
#                          quantity    price
# Date       Security                      
# 2010-01-01 SPY           1000.0    100.50
#            TLT            500.0     95.25
# 2010-02-01 SPY           -200.0    102.30
```

**Sources:** [bt/backtest.py:492-509]()

---

## Visualization Methods

### Display Methods

```python
# Display monthly returns table
result.display_monthly_returns(backtest=0)

# Display performance statistics
result.display()

# Plot cumulative returns
result.plot()
```

### Plot Histogram

Visualizes return distribution:

```python
# Plot return histogram for specific backtest
result.plot_histogram(backtest='my_strategy', bins=50)
```

**Sources:** [bt/backtest.py:383-393](), [bt/backtest.py:471-482]()

---

## RandomBenchmarkResult

Specialized result type for comparing a strategy against randomly generated alternatives. Created by `bt.benchmark_random()`.

```mermaid
graph TB
    Original["Original Backtest"]
    RandomStrat["Random Strategy"]
    BenchFunc["bt.benchmark_random()"]
    
    RBRN["RandomBenchmarkResult"]
    BaseStats["b_stats: Series"]
    RandomStats["r_stats: DataFrame"]
    
    Original --> BenchFunc
    RandomStrat -->|"run nsim times"| BenchFunc
    BenchFunc --> RBRN
    
    RBRN --> BaseStats
    RBRN --> RandomStats
    
    BaseStats -.->|"original strategy stats"| OrigStat["monthly_sharpe, etc."]
    RandomStats -.->|"random strategies stats"| RandDist["distribution"]
```

### Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `base_name` | str | Name of benchmarked strategy |
| `b_stats` | Series | Statistics for original strategy |
| `r_stats` | DataFrame | Statistics for random strategies |

### Specialized Plot

The `plot_histogram()` method compares the original strategy's statistic against the distribution of random strategies:

```python
# Compare monthly Sharpe ratio
rbr.plot_histogram(
    statistic='monthly_sharpe',
    bins=20,
    figsize=(15, 5),
    title='Strategy vs Random Benchmarks'
)
```

The visualization shows:
- Histogram: Distribution of random strategies' statistic
- Vertical red line: Original strategy's statistic value
- Density curve: KDE of random distribution

**Sources:** [bt/backtest.py:512-567]()

---

## RenormalizedFixedIncomeResult

Specialized result type for fixed income strategies that addresses counter-intuitive pricing when notional values vary over time.

### Problem Context

In fixed income strategies:
- Returns are additive (PnL / notional)
- Prices start at PAR (100) and evolve as: `price = PAR × (1 + Σ(returns))`
- When notional varies, different returns are scaled by different denominators
- This can lead to situations where value decreases but price remains at PAR

### Solution

`RenormalizedFixedIncomeResult` recalculates the price series using a fixed or custom normalizing value:

```mermaid
graph TB
    Strategy["FixedIncomeStrategy"]
    Values["values time series"]
    Flows["flows time series"]
    
    Renorm["RenormalizedFixedIncomeResult"]
    NormValue["normalizing_value"]
    
    Strategy --> Values
    Strategy --> Flows
    
    Values -->|"values.diff() - flows"| Returns["PnL returns"]
    Returns -->|"/ normalizing_value"| NormReturns["normalized returns"]
    NormReturns -->|"PAR × (1 + cumsum)"| NewPrices["renormalized prices"]
    
    NormValue --> NormReturns
    Renorm --> NewPrices
```

### Usage

```python
# Renormalize using constant notional
norm_result = bt.backtest.RenormalizedFixedIncomeResult(
    1e6,  # constant normalizing value
    *result.backtest_list
)

# Renormalize using time-varying series
norm_result = bt.backtest.RenormalizedFixedIncomeResult(
    pd.Series(...),  # custom normalizing series
    *result.backtest_list
)

# Use different values for different strategies
norm_result = bt.backtest.RenormalizedFixedIncomeResult(
    {'strategy1': 1e6, 'strategy2': 5e6},
    *result.backtest_list
)
```

### Calculation Details

The renormalization process [bt/backtest.py:601-610]():

1. Compute additive returns: `returns = strategy.values.diff() - strategy.flows`
2. Normalize: `normalized_returns = returns / normalizing_value`
3. Recalculate prices: `prices = PAR × (1 + normalized_returns.cumsum())`
4. Set initial price: `prices[0] = PAR`

**Sources:** [bt/backtest.py:569-610]()

---

## Integration Flow

```mermaid
sequenceDiagram
    participant User
    participant run["bt.run()"]
    participant Backtest
    participant Strategy
    participant Result
    participant ffn["ffn.GroupStats"]
    
    User->>run: bt.run(backtest1, backtest2)
    
    loop For each backtest
        run->>Backtest: backtest.run()
        Backtest->>Strategy: execute strategy
        Strategy-->>Backtest: prices, values, positions
        Backtest->>Strategy: strategy.prices.calc_perf_stats()
        Strategy-->>Backtest: stats
    end
    
    run->>Result: Result(*backtests)
    Result->>ffn: super().__init__(*price_dataframes)
    ffn-->>Result: initialize GroupStats
    Result-->>User: Result object
    
    User->>Result: result.get_weights()
    Result->>Backtest: backtest.weights
    Backtest-->>Result: weights DataFrame
    Result-->>User: weights data
    
    User->>Result: result.get_transactions()
    Result->>Strategy: strategy.get_transactions()
    Strategy-->>Result: transaction DataFrame
    Result-->>User: transaction data
```

**Sources:** [bt/backtest.py:17-33](), [bt/backtest.py:377-381]()

---

## Testing and Validation

The test suite validates Result functionality across different scenarios:

### Key Test Coverage

| Test | Purpose | File Reference |
|------|---------|----------------|
| `test_Results_helper_functions` | Standard equity strategies | [tests/test_backtest.py:140-181]() |
| `test_Results_helper_functions_fi` | Fixed income strategies | [tests/test_backtest.py:183-265]() |
| `test_RenomalizedFixedIncomeResult` | Renormalization logic | [tests/test_backtest.py:293-352]() |
| `test_turnover` | Turnover calculation | [tests/test_backtest.py:82-109]() |

**Sources:** [tests/test_backtest.py:140-352]()

---

## Common Patterns

### Multi-Strategy Comparison

```python
# Run multiple strategies
result = bt.run(backtest1, backtest2, backtest3)

# Compare performance
print(result.stats)

# Plot cumulative returns together
result.plot()

# Compare specific metrics
sharpe_comparison = result.stats.loc['monthly_sharpe']
```

### Accessing Individual Backtest Data

```python
# By index
first_backtest = result.backtest_list[0]

# By name
my_backtest = result.backtests['strategy_name']

# Get strategy object
strategy = my_backtest.strategy

# Get weights
weights = my_backtest.weights
```

### Transaction Analysis Workflow

```python
# Get all transactions
txns = result.get_transactions('my_strategy')

# Filter by date
recent_txns = txns.loc['2020-01-01':'2020-12-31']

# Analyze by security
spy_txns = txns.xs('SPY', level='Security')

# Calculate total trading volume
total_volume = (txns['quantity'].abs() * txns['price']).sum()
```

**Sources:** [bt/backtest.py:492-509]()

---

# Page: Fixed Income Strategies

# Fixed Income Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [bt/core.py](bt/core.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [examples/fixed_income.ipynb](examples/fixed_income.ipynb)
- [tests/bench.py](tests/bench.py)
- [tests/test_algos.py](tests/test_algos.py)
- [tests/test_core.py](tests/test_core.py)

</details>



## Purpose and Scope

This page provides an overview of bt's fixed income strategy capabilities. Fixed income strategies differ fundamentally from equity strategies in their treatment of capital, returns, and position sizing. This page covers the core concepts, specialized classes, and workflows unique to fixed income backtesting.

For detailed information on specific security types, see [Fixed Income Securities](#6.1). For lifecycle management features like maturity and rolling, see [Lifecycle Management](#6.2). For risk tracking and hedging, see [Risk Tracking and Hedging](#6.3).

---

## Key Differences from Equity Strategies

Fixed income strategies in bt operate under a different paradigm than traditional equity strategies:

| Aspect | Equity Strategy | Fixed Income Strategy |
|--------|----------------|----------------------|
| **Weighting basis** | Market value | Notional value (position size) |
| **Returns** | Multiplicative: `price[t] = price[t-1] × (1 + return)` | Additive: `price[t] = price[t-1] + PNL/notional × PAR` |
| **Initial price** | 100 | PAR (100) |
| **Capital management** | Required, allocations tracked | Optional, can run with zero capital |
| **Bankruptcy** | Enabled | Disabled (borrowing always possible) |
| **Position sizing** | Value = position × price | Notional = abs(position) |

**Sources:** [bt/core.py:12](), [bt/core.py:744-762](), [examples/fixed_income.ipynb:6-16]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Strategy Layer"
        FIStrat["FixedIncomeStrategy<br/>_fixed_income=True"]
        RegStrat["Strategy<br/>_fixed_income=False"]
    end
    
    subgraph "Security Types"
        FISec["FixedIncomeSecurity<br/>base class"]
        CouponSec["CouponPayingSecurity<br/>periodic coupons"]
        HedgeSec["HedgeSecurity<br/>risk=-position"]
        CouponHedge["CouponPayingHedgeSecurity<br/>combined"]
        
        FISec --> CouponSec
        FISec --> HedgeSec
        FISec --> CouponHedge
    end
    
    subgraph "Lifecycle Algos"
        ClosePos["ClosePositionsAfterDates<br/>handle maturity"]
        RollPos["RollPositionsAfterDates<br/>OTR rolling"]
        SelectActive["SelectActive<br/>filter closed/rolled"]
    end
    
    subgraph "Risk Algos"
        UpdateRisk["UpdateRisk<br/>aggregate risk"]
        HedgeRisks["HedgeRisks<br/>neutralize exposures"]
    end
    
    subgraph "Execution Algos"
        SetNotional["SetNotional<br/>set portfolio size"]
        Rebalance["Rebalance<br/>adjust positions"]
    end
    
    FIStrat --> FISec
    FIStrat --> ClosePos
    FIStrat --> RollPos
    FIStrat --> SelectActive
    FIStrat --> UpdateRisk
    FIStrat --> HedgeRisks
    FIStrat --> SetNotional
    FIStrat --> Rebalance
    
    RegStrat -.->|"not supported"| FISec
```

**Diagram: Fixed Income System Architecture**

This diagram shows how `FixedIncomeStrategy` integrates with specialized securities and algorithms to support fixed income backtesting workflows.

**Sources:** [bt/core.py:1508-1600](), [bt/algos.py:2585-2750](), [examples/fixed_income.ipynb:358-421]()

---

## FixedIncomeStrategy Class

The `FixedIncomeStrategy` class extends `Strategy` with fixed income-specific behavior:

```mermaid
graph LR
    subgraph "Key Attributes"
        FI["_fixed_income = True"]
        NotlVal["_notl_value<br/>sum of abs(child.notional_value)"]
        Price["_price<br/>PAR + cumulative additive returns"]
    end
    
    subgraph "Calculation Flow"
        PNL["PNL = value - (last_value + net_flows)"]
        AddRet["additive_return = PNL / last_notl_value * PAR"]
        NewPrice["new_price = last_price + additive_return"]
        
        PNL --> AddRet
        AddRet --> NewPrice
    end
    
    subgraph "Child Weighting"
        ChildNotl["child.notional_value"]
        TotalNotl["strategy.notional_value"]
        Weight["weight = child_notl / total_notl"]
        
        ChildNotl --> Weight
        TotalNotl --> Weight
    end
    
    FI --> NotlVal
    NotlVal --> AddRet
    AddRet --> Price
```

**Diagram: FixedIncomeStrategy Computation Model**

**Sources:** [bt/core.py:1508-1600](), [bt/core.py:744-762](), [tests/test_core.py:607-645]()

### Creating a Fixed Income Strategy

```python
# From examples/fixed_income.ipynb
strategy = bt.FixedIncomeStrategy(
    'MyStrategy',
    [algo1, algo2, ...],
    children=[security1, security2, ...]
)
```

The `_fixed_income` flag is automatically set to `True` when using `FixedIncomeStrategy`. This flag triggers notional-based weighting throughout the strategy tree.

**Sources:** [bt/core.py:1508-1535](), [examples/fixed_income.ipynb:419-420]()

---

## Fixed Income Securities

Fixed income securities track notional value differently from regular securities:

| Security Class | Notional Value | Use Case |
|----------------|---------------|----------|
| `FixedIncomeSecurity` | `position` (unsigned) | Basic fixed income asset |
| `CouponPayingSecurity` | `position` | Bonds with periodic coupons |
| `HedgeSecurity` | `-position` (signed) | Risk-neutralizing positions |
| `CouponPayingHedgeSecurity` | `-position` | Hedges with coupons |

The key difference is that hedge securities use **signed** notional values (`-position`), allowing them to offset risk when aggregated.

**Sources:** [bt/core.py:2280-2380](), [bt/core.py:2510-2610](), [examples/fixed_income.ipynb:416-417]()

### Coupon Payments

`CouponPayingSecurity` and `CouponPayingHedgeSecurity` automatically process coupon payments:

1. On each date, the security's capital is increased by the coupon amount
2. During `StrategyBase.update()`, the strategy sweeps up cash from child securities
3. Coupons flow into the strategy's capital, affecting P&L but not notional value

Coupon data must be provided via `additional_data={'coupons': coupon_df}` during backtest setup.

**Sources:** [bt/core.py:2380-2450](), [bt/core.py:704-706](), [examples/fixed_income.ipynb:416-426]()

---

## Lifecycle Management

Fixed income securities have lifecycles: they are issued, trade for a period, and then mature or are rolled into new securities.

### Maturity Handling

The `ClosePositionsAfterDates` algo closes positions when securities mature:

```python
# Close positions after maturity dates
bt.algos.ClosePositionsAfterDates('maturity')
```

The `maturity` parameter references a DataFrame in `additional_data` with columns `['date']` indexed by security name. Positions are closed when `target.now >= maturity_date`.

**Sources:** [bt/algos.py:2585-2670](), [examples/fixed_income.ipynb:369]()

### On-The-Run Rolling

The `RollPositionsAfterDates` algo transfers positions from one security to another:

```python
# Roll government bond positions on roll dates
bt.algos.RollPositionsAfterDates('govt_roll_map')
```

The `govt_roll_map` is a DataFrame with columns `['date', 'target', 'factor']` indexed by source security name. When `target.now >= roll_date`, the position in the source security is transferred to the target security, scaled by the factor.

**Sources:** [bt/algos.py:2670-2750](), [examples/fixed_income.ipynb:148-153]()

### Filtering Active Securities

The `SelectActive` algo filters out securities that have been closed or rolled:

```python
# Only select securities that are still active
bt.algos.SelectActive()
```

This prevents closed or rolled securities from being rebalanced into.

**Sources:** [bt/algos.py:2530-2585](), [examples/fixed_income.ipynb:405]()

---

## Risk Management

### Risk Tracking

The `UpdateRisk` algo aggregates risk from individual securities to the strategy level:

```python
# Track PVBP (price value of a basis point)
bt.algos.UpdateRisk('pvbp', history=True)
```

Risk data must be provided as `unit_risk` in `additional_data`:

```python
additional_data = {
    'unit_risk': {
        'pvbp': pvbp_df,  # Risk per unit notional
        'beta': beta_df
    }
}
```

For each security, risk is calculated as `unit_risk × notional_value`, then summed to the strategy level.

**Sources:** [bt/algos.py:2750-2850](), [examples/fixed_income.ipynb:378-379](), [examples/fixed_income.ipynb:432-433]()

### Hedging

The `HedgeRisks` algo neutralizes specified risks using selected securities:

```python
# First select the hedging instrument(s)
bt.algos.SelectThese(['govt_10Y']),
# Then hedge out PVBP risk
bt.algos.HedgeRisks(['pvbp'])
```

The algo:
1. Calculates current risk exposure of the strategy
2. For each selected security, calculates the hedge ratio needed to neutralize each risk
3. Adjusts positions in hedging securities accordingly

**Sources:** [bt/algos.py:2850-3050](), [examples/fixed_income.ipynb:388-389]()

---

## Execution Flow

```mermaid
sequenceDiagram
    participant Backtest
    participant Strategy as FixedIncomeStrategy
    participant Lifecycle as Lifecycle Algos
    participant Trading as Trading Algos
    participant Risk as Risk Algos
    participant Hedging as Hedging Algos
    
    Backtest->>Strategy: update(date)
    Strategy->>Strategy: sweep coupons from children
    
    Backtest->>Lifecycle: ClosePositionsAfterDates
    Lifecycle->>Strategy: close matured positions
    
    Backtest->>Lifecycle: RollPositionsAfterDates
    Lifecycle->>Strategy: roll OTR positions
    
    Backtest->>Trading: SetNotional
    Trading->>Strategy: set target notional_value
    
    Backtest->>Trading: SelectAll/SelectActive
    Trading->>Strategy: populate temp['selected']
    
    Backtest->>Trading: WeighEqually
    Trading->>Strategy: populate temp['weights']
    
    Backtest->>Trading: Rebalance
    Trading->>Strategy: adjust positions by notional
    
    Backtest->>Risk: UpdateRisk
    Risk->>Strategy: aggregate risks
    
    Backtest->>Hedging: SelectThese + HedgeRisks
    Hedging->>Strategy: add hedge positions
    
    Backtest->>Risk: UpdateRisk (post-hedge)
    Risk->>Strategy: re-aggregate risks
    
    Backtest->>Strategy: update(date) again
    Strategy->>Strategy: calculate additive returns
    Strategy->>Strategy: update notional weights
```

**Diagram: Fixed Income Strategy Execution Sequence**

This shows the typical order of operations within a single date's algo execution.

**Sources:** [examples/fixed_income.ipynb:367-421](), [bt/core.py:667-830]()

---

## Data Requirements

Fixed income strategies require several data sources:

### Required Data

| Data | Type | Purpose |
|------|------|---------|
| `prices` | DataFrame | Main backtest data, prices per unit notional |
| `coupons` | DataFrame | Periodic coupon payments per unit notional |

### Optional Data

| Data | Type | Purpose |
|------|------|---------|
| `notional_value` | Series/DataFrame | Target portfolio size over time |
| `maturity` | DataFrame | Maturity dates for `ClosePositionsAfterDates` |
| `roll_map` | DataFrame | Roll instructions for `RollPositionsAfterDates` |
| `otr_map` | DataFrame | On-the-run resolution for `ResolveOnTheRun` |
| `unit_risk` | dict of DataFrames | Risk per unit notional for `UpdateRisk` |
| `bidoffer` | DataFrame | Bid/offer spreads for transaction costs |

**Sources:** [examples/fixed_income.ipynb:422-434](), [bt/backtest.py:50-150]()

---

## Complete Example Walkthrough

The [examples/fixed_income.ipynb]() notebook demonstrates a comprehensive fixed income strategy:

### Data Generation

1. **Government bonds**: Rolling 10-year bonds issued quarterly
2. **Corporate bonds**: 50 bonds with varying maturities and credit spreads
3. **Risk data**: PVBP (price value of basis point) and credit beta

**Sources:** [examples/fixed_income.ipynb:116-241]()

### Strategy Components

```mermaid
graph TB
    subgraph "Algo Stacks"
        LC["lifecycle_stack<br/>ClosePositionsAfterDates<br/>RollPositionsAfterDates"]
        TR["trading_stack<br/>RunMonthly<br/>SelectAll → SelectActive → SelectRegex<br/>WeighEqually<br/>SetNotional<br/>Rebalance"]
        RS["risk_stack<br/>RunWeekly/RunMonthly<br/>UpdateRisk(pvbp)<br/>UpdateRisk(beta)"]
        HG["hedging_stack<br/>RunMonthly<br/>SelectThese → ResolveOnTheRun<br/>HedgeRisks(pvbp)<br/>UpdateRisk(pvbp, post-hedge)"]
        DB["debug_stack<br/>RunMonthly<br/>PrintInfo<br/>PrintRisk"]
    end
    
    subgraph "Execution Order"
        LC --> A["Or([trading_stack, risk_stack,<br/>hedging_stack, debug_stack])"]
    end
    
    subgraph "Securities"
        GS["govt_securities<br/>CouponPayingHedgeSecurity[]"]
        CS["corp_securities<br/>CouponPayingSecurity[]"]
    end
    
    A --> TR
    A --> RS
    A --> HG
    A --> DB
```

**Diagram: Example Strategy Structure**

**Sources:** [examples/fixed_income.ipynb:367-420]()

### Base Strategy Results

The base strategy holds an equal-weighted portfolio of corporate bonds:
- Monthly rebalancing to maintain equal weights
- No hedging, exposed to interest rate risk
- Returns driven by credit spreads and interest rate movements

**Sources:** [examples/fixed_income.ipynb:359-421](), [examples/fixed_income.ipynb:453-477]()

### Hedged Strategy Results

The hedged strategy adds interest rate hedging:
- Same corporate bond portfolio
- Monthly hedging of PVBP risk using government bonds
- Returns isolated to credit spread movements
- Lower volatility due to rate hedging

**Sources:** [examples/fixed_income.ipynb:359-421](), [examples/fixed_income.ipynb:453-477]()

---

## Best Practices

### 1. Ordering Algo Stacks

The order of algo stacks matters significantly in fixed income strategies:

```python
# Correct order
strategy = bt.FixedIncomeStrategy('s', [
    lifecycle_stack,      # First: handle maturity and rolling
    bt.algos.Or([         # Then: execute these in parallel
        trading_stack,    # Rebalance portfolio
        risk_stack,       # Update risk metrics
        hedging_stack,    # Hedge risks
        debug_stack       # Display info
    ])
])
```

Always handle lifecycle events before trading to avoid trading in matured securities.

**Sources:** [examples/fixed_income.ipynb:367-421]()

### 2. Notional Value Specification

Use `SetNotional` to specify portfolio size:

```python
additional_data = {
    'notional_value': pd.Series(data=1e6, index=data.index)
}

# In algo stack
bt.algos.SetNotional('notional_value')
```

Without `SetNotional`, the strategy uses existing notional value, which may be zero initially.

**Sources:** [bt/algos.py:2452-2530](), [examples/fixed_income.ipynb:411]()

### 3. Risk Data Format

Risk data should be per unit notional, not total risk:

```python
# Correct: risk per unit notional
unit_risk = {
    'pvbp': pvbp_per_unit_notional_df,
    'beta': beta_per_unit_notional_df
}

# The framework multiplies by notional_value internally
```

**Sources:** [bt/algos.py:2750-2850](), [examples/fixed_income.ipynb:432-433]()

### 4. Coupon Handling

Coupons should represent the accrual amount for each period:

```python
# Daily accrual
coupons = annual_coupon * (date_diff / 365)

# Alternative: use dirty prices as main data, zero coupons
```

**Sources:** [bt/core.py:2380-2450](), [examples/fixed_income.ipynb:424-426]()

---

## Limitations and Considerations

1. **No bankruptcy**: Fixed income strategies cannot go bankrupt, assuming infinite borrowing capacity
2. **Initial capital ignored**: Capital allocations are not used; everything is based on notional sizing
3. **Signed notionals for hedges**: Only `HedgeSecurity` and `CouponPayingHedgeSecurity` use signed notionals
4. **Parent-child restrictions**: Fixed income strategies cannot be children of regular strategies (raises `ValueError`)

**Sources:** [bt/core.py:560-563](), [bt/core.py:724-727](), [bt/core.py:2280-2380]()

---

## Related Pages

- [Strategy Classes](#3.2) - General strategy concepts and `StrategyBase`
- [Security Classes](#3.3) - All security types including fixed income variants
- [Fixed Income Securities](#6.1) - Detailed documentation of fixed income security classes
- [Lifecycle Management](#6.2) - In-depth coverage of maturity and rolling mechanisms
- [Risk Tracking and Hedging](#6.3) - Comprehensive risk management documentation
- [Rebalancing and Execution](#4.6) - How `Rebalance` works differently for fixed income

---

# Page: Fixed Income Securities

# Fixed Income Securities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/core.py](bt/core.py)
- [examples/fixed_income.ipynb](examples/fixed_income.ipynb)
- [tests/bench.py](tests/bench.py)
- [tests/test_core.py](tests/test_core.py)

</details>



## Purpose and Scope

This page documents the specialized security classes used for fixed income backtesting in bt. These classes provide functionality specific to bonds and other fixed income instruments, including notional value tracking, coupon payment handling, and hedging behavior. For information about fixed income strategies that use these securities, see [Fixed Income Strategies](#6). For lifecycle management (maturity, rolling), see [Lifecycle Management](#6.2). For risk tracking and hedging algorithms, see [Risk Tracking and Hedging](#6.3).

## Overview

Fixed income securities in bt differ fundamentally from equity securities in their value calculation and position representation. The framework provides four security classes to support fixed income backtesting:

```mermaid
graph TB
    SecurityBase["SecurityBase<br/>(Base class for all securities)"]
    FixedIncomeSecurity["FixedIncomeSecurity<br/>_fixed_income = True<br/>notional_value = abs(position)"]
    CouponPayingSecurity["CouponPayingSecurity<br/>Accumulates coupon payments<br/>from 'coupons' data"]
    HedgeSecurity["HedgeSecurity<br/>_is_hedge = True<br/>Excluded from rebalancing"]
    CouponPayingHedgeSecurity["CouponPayingHedgeSecurity<br/>Combines coupon and hedge features"]
    
    SecurityBase --> FixedIncomeSecurity
    FixedIncomeSecurity --> CouponPayingSecurity
    FixedIncomeSecurity --> HedgeSecurity
    CouponPayingSecurity --> CouponPayingHedgeSecurity
    HedgeSecurity --> CouponPayingHedgeSecurity
    
    style FixedIncomeSecurity fill:#f9f9f9
    style CouponPayingSecurity fill:#f9f9f9
    style HedgeSecurity fill:#f9f9f9
    style CouponPayingHedgeSecurity fill:#f9f9f9
```

**Key Differences from Equity Securities:**

| Aspect | Equity Securities | Fixed Income Securities |
|--------|------------------|------------------------|
| Value Calculation | `position × price × multiplier` | `position × price × multiplier + capital` |
| Notional Value | Same as market value | `abs(position) × multiplier` |
| Position Sign | Long/short affects value sign | Long/short affects value, but notional is always positive |
| Additional Payments | None | Coupons accumulated in `_capital` |
| Weighting Basis | Market value | Notional value (when in FixedIncomeStrategy) |

Sources: [bt/core.py:1367-1620](), [examples/fixed_income.ipynb:1-44]()

## Notional Values vs Market Values

### Conceptual Difference

**Market Value** represents the actual capital deployed in a position, including mark-to-market changes. For a bond, this is the number of bonds held multiplied by the current clean price, plus accrued interest.

**Notional Value** represents the absolute size of exposure regardless of profit/loss. For fixed income securities, this is always positive and equals `abs(position) × multiplier`.

```mermaid
graph LR
    subgraph "Regular Security"
        A1["position = 100<br/>price = 105<br/>multiplier = 1"]
        A2["value = 10,500<br/>notional_value = 10,500"]
        A1 --> A2
    end
    
    subgraph "Fixed Income Security"
        B1["position = -100<br/>price = 105<br/>multiplier = 1"]
        B2["value = -10,500<br/>notional_value = 10,000"]
        B1 --> B2
        B3["Strategy uses notional<br/>for weight calculation"]
        B2 --> B3
    end
```

### Implementation

The `notional_value` property is overridden in `FixedIncomeSecurity` to return the absolute position size:

```python
# In FixedIncomeSecurity
@property
def notional_value(self):
    return abs(self._position) * self.multiplier
```

This differs from the default `SecurityBase` implementation where notional value equals market value. When a `FixedIncomeSecurity` is held by a `FixedIncomeStrategy`, weights are calculated based on notional values rather than market values:

```python
# In FixedIncomeStrategy.update() - line 799-802
if self.fixed_income:
    if not is_zero(notl_val):
        c._weight = c.notional_value / notl_val
```

Sources: [bt/core.py:1394-1399](), [bt/core.py:797-807](), [examples/fixed_income.ipynb:10-17]()

## Security Types

### FixedIncomeSecurity

The base class for all fixed income securities. Key characteristics:

**Attributes:**
- `_fixed_income = True` - Flags the security as using notional-based calculations
- `notional_value` - Returns `abs(position) × multiplier`
- `_capital` - Accumulates non-price-based cash flows (accrued interest, coupons)

**Value Calculation:**

```python
# From FixedIncomeSecurity.update() - line 1405-1428
pos = self._position * self.multiplier
value = pos * p + self._capital  # p is current price
```

The value includes both the market value of the position (`position × price`) and any accumulated capital (such as accrued interest or coupon payments).

**Typical Use Case:**
When you need to track positions in fixed income instruments without coupon payments, or when you'll manually manage the capital/accrued components.

Sources: [bt/core.py:1367-1435]()

### CouponPayingSecurity

Extends `FixedIncomeSecurity` to automatically handle periodic coupon payments.

**Setup Requirements:**
Expects a `coupons` DataFrame in `additional_data` during strategy setup:

```python
# From CouponPayingSecurity.setup() - line 1451-1455
if "coupons" in kwargs:
    self._coupons_set = True
    self._coupons = kwargs["coupons"][self.name]
```

**Coupon Accumulation:**
On each date, coupons are added to the security's `_capital`:

```python
# From CouponPayingSecurity.update() - line 1478-1493
if self._coupons_set and newpt:
    coup = self._coupons.values[inow]
    if not np.isnan(coup):
        self._capital += coup * pos
```

**Capital Sweep-Up:**
The parent strategy automatically sweeps coupon payments from child securities into its own capital:

```python
# From StrategyBase.update() - line 702-706
if c._issec and newpt:
    coupons += c._capital
    c._capital = 0
```

This mechanism allows coupon payments to flow up to the strategy level where they can be reinvested or used for rebalancing.

**Example Usage:**

```python
# Typical setup pattern
govt_bonds = [bt.CouponPayingSecurity(name) for name in bond_names]
strategy = bt.FixedIncomeStrategy('strategy', algos, children=govt_bonds)

# Additional data must include coupons
coupons_df = pd.DataFrame(...)  # Coupon amounts per unit notional per date
additional_data = {'coupons': coupons_df}

backtest = bt.Backtest(strategy, prices, additional_data=additional_data)
```

Sources: [bt/core.py:1437-1520](), [examples/fixed_income.ipynb:416-441]()

### HedgeSecurity

A security type designed for hedging instruments that should be excluded from normal rebalancing logic.

**Key Attribute:**
- `_is_hedge = True` - Flags the security as a hedge instrument

**Behavior:**
The `_is_hedge` flag is used by various algorithms to treat hedge securities differently:

1. **SelectActive** - Hedge securities are not automatically filtered out when closed/rolled (unlike regular securities)
2. **Rebalancing** - Hedge positions are typically managed separately by `HedgeRisks` algo rather than standard rebalancing

**Typical Use Case:**
Government bonds used to hedge interest rate risk in a corporate bond portfolio:

```python
# From fixed_income.ipynb example
govt_securities = [bt.CouponPayingHedgeSecurity(name) for name in govt_bonds]
corp_securities = [bt.CouponPayingSecurity(name) for name in corp_bonds]

strategy = bt.FixedIncomeStrategy(
    'hedged_strategy',
    [trading_stack, hedging_stack],  # Separate stacks for trading vs hedging
    children=govt_securities + corp_securities
)
```

Sources: [bt/core.py:1522-1572](), [examples/fixed_income.ipynb:416-420]()

### CouponPayingHedgeSecurity

Combines the features of `CouponPayingSecurity` and `HedgeSecurity`. This is the most common choice for government bonds used as hedging instruments in fixed income strategies.

**Inheritance:**

```mermaid
graph TD
    FIS["FixedIncomeSecurity"]
    CPS["CouponPayingSecurity<br/>Handles coupons"]
    HS["HedgeSecurity<br/>_is_hedge = True"]
    CPHS["CouponPayingHedgeSecurity<br/>Both features combined"]
    
    FIS --> CPS
    FIS --> HS
    CPS --> CPHS
    HS --> CPHS
```

**Practical Example:**

```python
# Rolling government bond series used for hedging
govt_hedge = bt.CouponPayingHedgeSecurity('govt_10Y')

# This security:
# 1. Pays coupons (from CouponPayingSecurity)
# 2. Has _is_hedge = True (from HedgeSecurity)
# 3. Uses notional values (from FixedIncomeSecurity)
# 4. Can be rolled to new on-the-run issues
```

Sources: [bt/core.py:1574-1620](), [examples/fixed_income.ipynb:416]()

## Price and Value Calculations

### Clean Price vs Dirty Price

Fixed income securities support both clean and dirty price conventions:

**Clean Price Approach** (shown in fixed_income.ipynb):
- Market data (`data` DataFrame) contains clean prices per unit notional
- Accrued interest passed separately via `coupons` in `additional_data`
- Total value = `position × clean_price + accrued_interest`

**Dirty Price Approach** (alternative):
- Market data contains dirty prices (clean + accrued)
- No separate coupon/accrued handling needed
- Total value = `position × dirty_price`

### Value Calculation Flow

```mermaid
sequenceDiagram
    participant Strat as "FixedIncomeStrategy"
    participant Sec as "CouponPayingSecurity"
    participant Data as "Market Data"
    
    Strat->>Sec: update(date)
    Sec->>Data: Get price[date]
    Sec->>Data: Get coupon[date]
    Note over Sec: value = position × price × multiplier
    Note over Sec: capital += coupon × position
    Note over Sec: value += capital
    Sec->>Sec: notional_value = abs(position) × multiplier
    Sec-->>Strat: Updated value, notional_value
    Strat->>Strat: Sweep capital from children
    Note over Strat: strategy.capital += child.capital
    Note over Strat: child.capital = 0
```

### Accrued Interest Handling

When using clean prices, accrued interest accumulates in the security's `_capital` field:

```python
# Day 1: Coupon payment
security._capital = 0
position = 1000  # 1000 units
coupon_per_unit = 0.0027  # Daily accrual
security._capital += coupon_per_unit * position  # _capital = 2.7

# Value calculation
clean_price = 98.5
value = position * clean_price + security._capital  # 98,502.7
```

The strategy sweeps this capital on each update (line 704-706), so accrued interest flows to the strategy level and can be used for transactions or remains as cash.

Sources: [bt/core.py:1405-1435](), [bt/core.py:1478-1520](), [examples/fixed_income.ipynb:73-93](), [examples/fixed_income.ipynb:424-434]()

## Usage Patterns

### Basic Creation

```python
# Simple fixed income security
bond = bt.FixedIncomeSecurity('CORP001')

# Coupon-paying security
bond = bt.CouponPayingSecurity('CORP001')

# Hedge security (e.g., government bond)
govt = bt.CouponPayingHedgeSecurity('GOVT_10Y')

# With custom multiplier
bond = bt.CouponPayingSecurity('CORP001', multiplier=1000)
```

### In Fixed Income Strategies

```python
# Create securities
corp_bonds = [bt.CouponPayingSecurity(name) for name in corp_bond_names]
govt_bonds = [bt.CouponPayingHedgeSecurity(name) for name in govt_bond_names]

# Build strategy with fixed income securities
strategy = bt.FixedIncomeStrategy(
    'fi_strategy',
    algos=[
        bt.algos.RunMonthly(),
        bt.algos.SelectAll(),
        bt.algos.WeighEqually(),
        bt.algos.Rebalance()
    ],
    children=corp_bonds + govt_bonds
)

# Setup requires clean prices and additional data
prices = pd.DataFrame(...)  # Clean prices per unit notional
coupons = pd.DataFrame(...)  # Coupon payments per unit notional
bidoffer = pd.DataFrame(...)  # Optional: bid-offer spreads

backtest = bt.Backtest(
    strategy,
    prices,
    additional_data={
        'coupons': coupons,
        'bidoffer': bidoffer,
        'notional_value': pd.Series(1e6, index=prices.index)  # Target notional
    }
)
```

### Data Requirements

```mermaid
graph TB
    subgraph "Required Data"
        Prices["prices<br/>DataFrame<br/>Clean price per unit notional"]
    end
    
    subgraph "Additional Data (kwargs)"
        Coupons["coupons<br/>DataFrame<br/>Coupon per unit per date"]
        BidOffer["bidoffer<br/>DataFrame<br/>Transaction costs"]
        Notional["notional_value<br/>Series<br/>Target portfolio size"]
        UnitRisk["unit_risk<br/>Dict of DataFrames<br/>Risk per unit notional"]
        Maturity["maturity<br/>DataFrame<br/>Maturity dates"]
        RollMap["roll_map<br/>DataFrame<br/>OTR rolling instructions"]
    end
    
    Prices --> Backtest["bt.Backtest"]
    Coupons --> Backtest
    BidOffer --> Backtest
    Notional --> Backtest
    UnitRisk --> Backtest
    Maturity --> Backtest
    RollMap --> Backtest
```

**Data Format Requirements:**

| Data Field | Format | Purpose | Required For |
|-----------|--------|---------|--------------|
| `prices` | DataFrame | Clean price per unit notional | All fixed income securities |
| `coupons` | DataFrame | Coupon amount per unit per date | CouponPayingSecurity |
| `bidoffer` | DataFrame | Bid-offer spread (negative = cost) | Transaction cost modeling |
| `notional_value` | Series | Target portfolio notional size | SetNotional algo |
| `unit_risk` | Dict[str, DataFrame] | Risk measures per unit notional | UpdateRisk, HedgeRisks algos |
| `maturity` | DataFrame | Maturity dates per security | ClosePositionsAfterDates |
| `roll_map` | DataFrame | On-the-run rolling instructions | RollPositionsAfterDates |

Sources: [examples/fixed_income.ipynb:359-441](), [bt/core.py:1451-1455](), [bt/algos.py:2845-2857]()

### Position vs Value Example

The following demonstrates how position, value, and notional_value differ for fixed income securities:

```python
# Create a coupon-paying security
bond = bt.CouponPayingSecurity('BOND')

# Setup with clean price = 0.985 (98.5% of par)
# Position of 1000 units
bond._position = 1000
bond._price = 0.985
bond.multiplier = 1
bond._capital = 27.5  # Accumulated accrued interest

# Calculations:
bond.value = 1000 * 0.985 * 1 + 27.5 = 1012.5
bond.notional_value = abs(1000) * 1 = 1000

# For a short position:
bond._position = -1000
bond.value = -1000 * 0.985 * 1 + 27.5 = -957.5  # Negative value
bond.notional_value = abs(-1000) * 1 = 1000      # Still positive

# In a FixedIncomeStrategy, weights are based on notional:
# weight = 1000 / total_strategy_notional_value
```

This distinction is critical because:
1. **Rebalancing** targets are specified in notional terms
2. **Risk calculations** use notional values to determine exposure
3. **Performance attribution** uses value changes (PNL)

Sources: [bt/core.py:1394-1435](), [bt/core.py:797-807](), [tests/test_core.py:2130-2314]()

---

# Page: Lifecycle Management

# Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [examples/fixed_income.ipynb](examples/fixed_income.ipynb)
- [tests/bench.py](tests/bench.py)
- [tests/test_algos.py](tests/test_algos.py)

</details>



## Purpose and Scope

This page documents the lifecycle management capabilities of bt's fixed income framework, which handle the temporal aspects of security trading including maturity, rolling into new issues, and tracking position states. These features are essential for modeling realistic fixed income strategies where securities have finite lifespans and positions must be managed as instruments mature or new "on-the-run" issues replace older ones.

For information about fixed income securities themselves, see [Fixed Income Securities](#6.1). For risk tracking and hedging of fixed income portfolios, see [Risk Tracking and Hedging](#6.3).

## Overview of Lifecycle Management

Fixed income securities differ from equities in that they have defined maturity dates and frequently operate in "on-the-run" markets where trading concentrates on the most recently issued securities. Lifecycle management addresses three key scenarios:

1. **Maturity**: Closing positions when securities reach their maturity date
2. **Rolling**: Transitioning positions from old securities to new "on-the-run" securities at predetermined dates
3. **Active Filtering**: Preventing closed or rolled securities from re-entering the selection process

The lifecycle management system uses the `target.perm` dictionary to maintain persistent state across strategy execution cycles, tracking which securities have been closed or rolled to prevent them from being selected again.

Sources: [bt/algos.py:2477-2672](), [examples/fixed_income.ipynb:367-372]()

## Lifecycle State Model

```mermaid
stateDiagram-v2
    [*] --> Active: Security exists in universe
    Active --> Closed: Maturity date reached (ClosePositionsAfterDates)
    Active --> Rolled: Roll date reached (RollPositionsAfterDates)
    Closed --> [*]: Removed from tradeable universe
    Rolled --> [*]: Removed from tradeable universe
    
    note right of Active
        SelectActive includes
        in temp['selected']
    end note
    
    note right of Closed
        Position liquidated
        target.perm['closed'] updated
    end note
    
    note right of Rolled
        Position transferred to new security
        target.perm['rolled'] updated
    end note
```

**Diagram: Security Lifecycle States**

The lifecycle state of each security is tracked persistently in `target.perm['closed']` and `target.perm['rolled']`. These dictionaries map security names to dates when they were closed or rolled, preventing them from being re-selected in subsequent strategy runs.

Sources: [bt/algos.py:2488-2502](), [bt/algos.py:2538-2552](), [bt/algos.py:2599-2616]()

## Core Lifecycle Algorithms

### ClosePositionsAfterDates

The `ClosePositionsAfterDates` algorithm closes positions for securities that have reached or passed their maturity dates. It maintains a record of closed positions in `target.perm['closed']` to prevent them from being reselected.

```mermaid
graph TB
    Start["ClosePositionsAfterDates.__call__(target)"]
    GetData["Get maturity data via<br/>target.get_data(self.date_field)"]
    InitPerm["Initialize target.perm['closed'] = {}<br/>if not present"]
    GetChildren["Get all children:<br/>target.children.values()"]
    
    LoopStart{"For each<br/>child"}
    CheckActive["Check if child<br/>in target.perm['closed']"]
    CheckDate["Check if maturity_date <= target.now"]
    ClosePos["target.close(child.name)<br/>Update target.perm['closed']"]
    
    Start --> GetData
    GetData --> InitPerm
    InitPerm --> GetChildren
    GetChildren --> LoopStart
    
    LoopStart -->|next child| CheckActive
    CheckActive -->|already closed| LoopStart
    CheckActive -->|not closed| CheckDate
    CheckDate -->|mature| ClosePos
    CheckDate -->|not mature| LoopStart
    ClosePos --> LoopStart
    LoopStart -->|done| End["Return True"]
    
    style ClosePos fill:#f9f9f9
```

**Diagram: ClosePositionsAfterDates Execution Flow**

**Key Implementation Details:**

- **Date Field**: Maturity dates are retrieved from additional data via `target.get_data(self.date_field)` where `date_field` defaults to `'maturity'`
- **Persistent State**: The `target.perm['closed']` dictionary persists across strategy execution cycles
- **Position Closing**: Uses `target.close(child.name)` to liquidate the position, which handles the actual selling
- **Idempotent**: Already-closed positions are skipped to avoid redundant operations

Sources: [bt/algos.py:2530-2576](), [tests/test_algos.py:3008-3046]()

**Reference Data Format:**

```python
# DataFrame with security names as index
maturity_data = pd.DataFrame({
    'date': [pd.Timestamp('2025-12-31'), pd.Timestamp('2026-06-30'), ...]
}, index=['bond_2025_12', 'bond_2026_06', ...])
```

The maturity DataFrame must have a `'date'` column containing the maturity timestamp for each security. This is passed to the `Backtest` via `additional_data={'maturity': maturity_data}`.

Sources: [examples/fixed_income.ipynb:129-146](), [examples/fixed_income.ipynb:429]()

### RollPositionsAfterDates

The `RollPositionsAfterDates` algorithm manages "on-the-run" rolling by transferring positions from old securities to new securities at predetermined roll dates. This is common in fixed income markets where trading concentrates on newly issued securities.

```mermaid
graph TB
    Start["RollPositionsAfterDates.__call__(target)"]
    GetData["Get roll_data via<br/>target.get_data(self.roll_data)"]
    InitPerm["Initialize target.perm['rolled'] = {}<br/>if not present"]
    
    FilterData["Filter roll_data for<br/>date == target.now"]
    LoopStart{"For each<br/>row in filtered_data"}
    
    GetSourceName["source = row.name"]
    CheckRolled["Check if source<br/>in target.perm['rolled']"]
    GetTarget["target_name = row['target']<br/>factor = row.get('factor', 1.0)"]
    
    CheckChild["Check if source<br/>in target.children"]
    GetPosition["source_pos = target[source].position"]
    CheckNonZero["Check if<br/>abs(source_pos) > ZERO_THRESHOLD"]
    
    CalcNewPos["new_pos = source_pos * factor"]
    CloseSource["target.close(source)"]
    AllocTarget["target.allocate(factor, target_name)"]
    UpdatePerm["target.perm['rolled'][source] = target.now"]
    
    Start --> GetData
    GetData --> InitPerm
    InitPerm --> FilterData
    FilterData --> LoopStart
    
    LoopStart -->|next row| GetSourceName
    GetSourceName --> CheckRolled
    CheckRolled -->|already rolled| LoopStart
    CheckRolled -->|not rolled| GetTarget
    GetTarget --> CheckChild
    CheckChild -->|no position| LoopStart
    CheckChild -->|has position| GetPosition
    GetPosition --> CheckNonZero
    CheckNonZero -->|zero position| LoopStart
    CheckNonZero -->|non-zero| CalcNewPos
    CalcNewPos --> CloseSource
    CloseSource --> AllocTarget
    AllocTarget --> UpdatePerm
    UpdatePerm --> LoopStart
    
    LoopStart -->|done| End["Return True"]
    
    style CloseSource fill:#f9f9f9
    style AllocTarget fill:#f9f9f9
```

**Diagram: RollPositionsAfterDates Execution Flow**

**Key Implementation Details:**

- **Roll Data**: The roll map is a DataFrame indexed by source security names with columns `['date', 'target', 'factor']`
- **Position Transfer**: Closes the old position and allocates to the new security in a single operation
- **Factor Adjustment**: The optional `factor` column allows scaling the position during the roll (e.g., for duration matching)
- **Persistent State**: `target.perm['rolled']` tracks which securities have been rolled to prevent duplicate rolls

Sources: [bt/algos.py:2579-2672](), [tests/test_algos.py:3049-3158]()

**Roll Map Format:**

```python
# DataFrame indexed by source security name
roll_map = pd.DataFrame({
    'date': pd.Timestamp('2020-04-01'),
    'target': 'govt_2030_06',  # Target security name
    'factor': 1.0  # Optional position scaling factor
}, index=['govt_2030_03'])  # Source security name
```

The roll map specifies when to roll from one security to another. Multiple rows can have the same date for rolling multiple securities simultaneously. The `factor` defaults to 1.0 if not provided.

Sources: [bt/algos.py:2587-2591](), [examples/fixed_income.ipynb:148-153]()

### SelectActive

The `SelectActive` algorithm filters the current selection to exclude securities that have been closed or rolled, ensuring that lifecycle management decisions persist across subsequent algo executions.

```mermaid
graph TB
    Start["SelectActive.__call__(target)"]
    GetSelected["selected = target.temp.get('selected', [])"]
    GetClosed["closed = target.perm.get('closed', {}).keys()"]
    GetRolled["rolled = target.perm.get('rolled', {}).keys()"]
    
    FilterSelected["active = [s for s in selected<br/>if s not in closed<br/>and s not in rolled]"]
    
    UpdateTemp["target.temp['selected'] = active"]
    
    Start --> GetSelected
    GetSelected --> GetClosed
    GetClosed --> GetRolled
    GetRolled --> FilterSelected
    FilterSelected --> UpdateTemp
    UpdateTemp --> End["Return True"]
    
    style FilterSelected fill:#f9f9f9
```

**Diagram: SelectActive Filtering Logic**

**Key Implementation Details:**

- **Input**: Operates on `target.temp['selected']`, which should be set by a prior selection algo (e.g., `SelectAll`, `SelectThese`)
- **Filtering**: Removes any securities present in `target.perm['closed']` or `target.perm['rolled']`
- **Output**: Updates `target.temp['selected']` in place with the filtered list
- **Order**: Must run after selection algos but before weighting algos in the algo stack

Sources: [bt/algos.py:2477-2527](), [tests/test_algos.py:2936-3005]()

## Integration with Strategy Execution

The lifecycle algos integrate into the standard algo stack pattern, typically executing early in each strategy cycle to manage positions before selection and rebalancing occur.

```mermaid
graph LR
    subgraph "Typical Execution Order"
        A["1. Lifecycle Stack"]
        B["2. Trading Stack"]
        C["3. Risk Stack"]
    end
    
    subgraph "Lifecycle Stack Detail"
        L1["ClosePositionsAfterDates"]
        L2["RollPositionsAfterDates"]
    end
    
    subgraph "Trading Stack Detail"
        T1["RunMonthly"]
        T2["SelectAll"]
        T3["SelectActive"]
        T4["WeighEqually"]
        T5["Rebalance"]
    end
    
    A --> B
    B --> C
    
    L1 --> L2
    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> T5
    
    style L1 fill:#f9f9f9
    style L2 fill:#f9f9f9
    style T3 fill:#f9f9f9
```

**Diagram: Lifecycle Management in Strategy Execution**

**Execution Pattern:**

1. **Lifecycle Stack** runs on every date to handle maturities and rolls
2. **Trading Stack** runs periodically (e.g., monthly) to rebalance
3. **SelectActive** filters out closed/rolled securities after initial selection
4. **Risk Stack** recalculates risk metrics after position changes

Sources: [examples/fixed_income.ipynb:367-414]()

## Practical Example: Government Bond Rolling

This example demonstrates a complete lifecycle management setup for a rolling series of government bonds, as shown in the fixed income notebook.

**Setup Reference Data:**

```python
# Create rolling government bond series
roll_freq = 'Q'   # Quarterly rolls
maturity = 10     # 10-year bonds
roll_dates = pd.date_range(start_date, end_date + to_offset(roll_freq), freq=roll_freq)
issue_dates = roll_dates - roll_dates.freq
mat_dates = issue_dates + pd.offsets.DateOffset(years=maturity)

# Government bond reference data
govt_data = pd.DataFrame({
    'mat_date': mat_dates, 
    'issue_date': issue_dates, 
    'roll_date': roll_dates
}, index=bond_names)

# Create On-The-Run time series
govt_otr = pd.DataFrame(
    [[current_otr_name for date in timeline]], 
    index=timeline,
    columns=['govt_10Y']
)

# Create roll map
govt_roll_map = govt_otr.copy()
govt_roll_map['target'] = govt_otr['govt_10Y'].shift(-1)
govt_roll_map = govt_roll_map[govt_roll_map['govt_10Y'] != govt_roll_map['target']]
govt_roll_map['factor'] = 1.0
```

Sources: [examples/fixed_income.ipynb:129-153]()

**Define Lifecycle Stack:**

```python
lifecycle_stack = bt.core.AlgoStack(
    # Close any matured bond positions (including hedges)
    bt.algos.ClosePositionsAfterDates('maturity'),    
    # Roll government bond positions into the On The Run
    bt.algos.RollPositionsAfterDates('govt_roll_map'),
)
```

Sources: [examples/fixed_income.ipynb:367-372]()

**Define Trading Stack with Active Filtering:**

```python
trading_stack = bt.core.AlgoStack(
    # Specify how frequently to rebalance the portfolio
    bt.algos.RunMonthly(),                           
    # Select instruments for rebalancing
    bt.algos.SelectAll(),        
    # Prevent matured/rolled instruments from coming back into the mix
    bt.algos.SelectActive(), 
    # Select only corp instruments
    bt.algos.SelectRegex('corp'),
    # Weigh and rebalance
    bt.algos.WeighEqually(),
    bt.algos.SetNotional('notional_value'), 
    bt.algos.Rebalance()
)
```

Sources: [examples/fixed_income.ipynb:399-414]()

**Pass Data to Backtest:**

```python
additional_data = {
    'maturity': govt_data.rename(columns={"mat_date": "date"}),                   
    'govt_roll_map': govt_roll_map,
    'govt_otr': govt_otr,
    # ... other data
}

test = bt.Backtest(
    strategy, 
    data, 
    'MyBacktest', 
    initial_capital=0,
    additional_data=additional_data
)
```

Sources: [examples/fixed_income.ipynb:425-434]()

## State Persistence Details

### target.perm Dictionary Structure

The lifecycle management system uses the `target.perm` dictionary to maintain state that persists across algo execution cycles:

| Key | Type | Purpose | Updated By |
|-----|------|---------|------------|
| `'closed'` | `dict` | Maps security name → close date | `ClosePositionsAfterDates` |
| `'rolled'` | `dict` | Maps security name → roll date | `RollPositionsAfterDates` |

**Example State:**

```python
target.perm['closed'] = {
    'bond_2020_12': pd.Timestamp('2020-12-31'),
    'bond_2021_06': pd.Timestamp('2021-06-30')
}

target.perm['rolled'] = {
    'govt_2020_03': pd.Timestamp('2020-04-01'),
    'govt_2020_06': pd.Timestamp('2020-07-01')
}
```

This persistent state ensures that once a security is closed or rolled, it remains excluded from future selections even if it still appears in the universe DataFrame.

Sources: [bt/algos.py:2488-2502](), [bt/algos.py:2548-2552](), [bt/algos.py:2615-2616]()

## On-The-Run (OTR) Resolution

When working with on-the-run securities, the typical pattern combines lifecycle management with on-the-run resolution:

```mermaid
sequenceDiagram
    participant SelectThese
    participant ResolveOnTheRun
    participant RollPositionsAfterDates
    participant Rebalance
    
    Note over SelectThese: Select OTR alias (e.g., "govt_10Y")
    SelectThese->>ResolveOnTheRun: temp['selected'] = ['govt_10Y']
    
    Note over ResolveOnTheRun: Look up current security<br/>for alias on this date
    ResolveOnTheRun->>ResolveOnTheRun: govt_otr.loc[now, 'govt_10Y']<br/>→ 'govt_2020_06'
    
    ResolveOnTheRun->>RollPositionsAfterDates: temp['selected'] = ['govt_2020_06']
    
    Note over RollPositionsAfterDates: Roll old position if needed:<br/>'govt_2020_03' → 'govt_2020_06'
    
    RollPositionsAfterDates->>Rebalance: Position transferred
    Rebalance->>Rebalance: Establish/adjust position<br/>in 'govt_2020_06'
```

**Diagram: On-The-Run Resolution and Rolling**

The `ResolveOnTheRun` algo (see [Selection Algorithms](#4.2)) translates alias names to actual security names based on the current date, while `RollPositionsAfterDates` handles transferring positions when the on-the-run security changes.

Sources: [bt/algos.py:837-881](), [examples/fixed_income.ipynb:384-389]()

## Common Patterns and Best Practices

### Pattern 1: Basic Maturity Handling

```python
# Simple maturity handling for bonds
lifecycle_stack = bt.AlgoStack(
    bt.algos.ClosePositionsAfterDates('maturity')
)

strategy = bt.FixedIncomeStrategy(
    'bond_strategy',
    [lifecycle_stack, trading_stack],
    children=bond_securities
)
```

Use this pattern when securities have natural maturity dates but no rolling is needed.

### Pattern 2: Rolling On-The-Run Series

```python
# Rolling government bonds or futures contracts
lifecycle_stack = bt.AlgoStack(
    bt.algos.RollPositionsAfterDates('roll_map')
)

# Must provide roll_map in additional_data
additional_data = {
    'roll_map': roll_map_df,
    'otr_series': otr_timeseries_df
}
```

Use this pattern for on-the-run markets where positions should transfer to new issues.

### Pattern 3: Combined Maturity and Rolling

```python
# Handle both corporate bond maturities and government bond rolling
lifecycle_stack = bt.AlgoStack(
    bt.algos.ClosePositionsAfterDates('maturity'),
    bt.algos.RollPositionsAfterDates('roll_map')
)

# Trading stack must filter out closed/rolled securities
trading_stack = bt.AlgoStack(
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.SelectActive(),  # Critical: filter closed/rolled
    bt.algos.SelectRegex('corp'),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
)
```

Use this pattern when managing mixed portfolios with both finite-lived securities (corporate bonds) and rolling series (government bonds).

Sources: [examples/fixed_income.ipynb:367-414]()

### Best Practice: Lifecycle Before Trading

Always place lifecycle management algos before trading algos in the strategy's algo list:

```python
# Correct order
strategy = bt.FixedIncomeStrategy(
    'my_strategy',
    [
        lifecycle_stack,    # 1. Handle maturities/rolls first
        trading_stack,      # 2. Then select and rebalance
        risk_stack         # 3. Finally update risk
    ],
    children=securities
)
```

This ensures positions are properly closed or rolled before the strategy attempts to select securities for trading.

## Position Transfer Mechanics

When `RollPositionsAfterDates` executes a roll, the position transfer happens through these steps:

1. **Calculate new position**: `new_position = old_position * factor`
2. **Close old position**: `target.close(old_security_name)` 
3. **Allocate to new**: `target.allocate(factor, new_security_name)`
4. **Record state**: `target.perm['rolled'][old_security_name] = current_date`

The `target.allocate(factor, name)` method handles the mechanics of establishing the new position based on the specified factor and the existing capital state.

Sources: [bt/algos.py:2638-2664]()

## Error Handling and Edge Cases

### Missing Reference Data

If the required reference data is not provided, the algos fail gracefully:

```python
# ClosePositionsAfterDates
if self.date_field not in target.data.keys():
    raise ValueError(f"date_field '{self.date_field}' not in target data")

# RollPositionsAfterDates  
if self.roll_data not in target.data.keys():
    raise ValueError(f"roll_data '{self.roll_data}' not in target data")
```

Sources: [bt/algos.py:2540-2542](), [bt/algos.py:2597-2599]()

### Zero Position Handling

Rolling only occurs for non-zero positions to avoid unnecessary operations:

```python
from bt.core import is_zero

if not is_zero(source_child.position):
    # Proceed with roll
    target.close(source_name)
    target.allocate(factor, target_name)
```

Sources: [bt/algos.py:2632-2637]()

### Already Processed Securities

Both algos skip securities that have already been closed or rolled:

```python
# Skip if already processed
if security_name in target.perm['closed']:
    continue
    
if security_name in target.perm['rolled']:
    continue
```

This prevents duplicate processing if an algo is called multiple times on the same date.

Sources: [bt/algos.py:2556-2558](), [bt/algos.py:2619-2621]()

## Testing Lifecycle Management

The test suite provides examples of correct lifecycle behavior:

### Test: Close Positions on Maturity

```python
def test_close_positions_after_dates():
    # Setup strategy with maturity dates
    maturity_df = pd.DataFrame(
        {"date": [pd.Timestamp("2020-01-15"), pd.Timestamp("2020-02-15")]},
        index=["c1", "c2"],
    )
    
    # Algo should close positions when dates reached
    algo = algos.ClosePositionsAfterDates("maturity")
    
    # Before maturity: positions remain
    s.update(dts[0])  # 2020-01-01
    assert "c1" not in s.temp["closed"]
    
    # After maturity: positions closed
    s.update(dts[2])  # 2020-01-20
    assert "c1" in s.perm["closed"]
    assert s["c1"].position == 0
```

Sources: [tests/test_algos.py:3008-3046]()

### Test: Roll Positions on Schedule

```python
def test_roll_positions_after_dates():
    # Setup roll map
    roll_map_df = pd.DataFrame({
        "date": pd.Timestamp("2020-01-15"),
        "target": "c2",
        "factor": 2.0
    }, index=["c1"])
    
    # Establish position in c1
    s["c1"]._position = 100
    
    # After roll date: position transferred with factor
    s.update(dts[2])  # 2020-01-20
    algo(s)
    
    assert s["c1"].position == 0  # Old position closed
    assert s["c2"].position == 200  # New position = 100 * 2.0
    assert "c1" in s.perm["rolled"]
```

Sources: [tests/test_algos.py:3049-3158]()

### Test: SelectActive Filtering

```python
def test_select_active():
    # Mark securities as closed/rolled
    s.perm["closed"] = {"c1": dts[0]}
    s.perm["rolled"] = {"c2": dts[0]}
    
    # Initial selection includes all
    s.temp["selected"] = ["c1", "c2", "c3"]
    
    # SelectActive filters out closed/rolled
    algo = algos.SelectActive()
    algo(s)
    
    assert s.temp["selected"] == ["c3"]
```

Sources: [tests/test_algos.py:2936-3005]()

---

# Page: Risk Tracking and Hedging

# Risk Tracking and Hedging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [examples/fixed_income.ipynb](examples/fixed_income.ipynb)
- [tests/bench.py](tests/bench.py)
- [tests/test_algos.py](tests/test_algos.py)

</details>



## Purpose and Scope

This page documents the risk tracking and hedging functionality in bt's fixed income system. It covers the `UpdateRisk` and `HedgeRisks` algorithms, the `HedgeSecurity` class, and how risk measures are computed, aggregated, and neutralized in fixed income strategies.

For general fixed income concepts and securities, see [Fixed Income Securities](#6.1). For position lifecycle management that interacts with risk tracking, see [Lifecycle Management](#6.2).

---

## Overview

Risk tracking and hedging in bt enables strategies to:

1. **Track exposures**: Aggregate risk measures (e.g., PVBP, duration, DV01) across portfolio positions
2. **Monitor risk over time**: Maintain historical time series of risk metrics
3. **Neutralize unwanted risks**: Use hedge securities to offset specific risk factors
4. **Multi-dimensional hedging**: Simultaneously hedge multiple risk measures

The system is designed for fixed income portfolios where risk is typically expressed as sensitivity per unit of notional value, but can be adapted to other asset classes.

**Sources:** [bt/algos.py:3021-3340](), [examples/fixed_income.ipynb:1-50]()

---

## Risk Tracking Architecture

```mermaid
graph TB
    subgraph "Input Data"
        unit_risk["unit_risk dict<br/>{measure: DataFrame}"]
        positions["Strategy positions<br/>Dict[str, float]"]
    end
    
    subgraph "UpdateRisk Algo"
        UR["UpdateRisk(measure, history)"]
        calc["Calculate portfolio risk:<br/>sum(position × unit_risk)"]
        store["Store in target.temp['risks']"]
        hist["Optionally record to<br/>target.risks[measure]"]
    end
    
    subgraph "Strategy State"
        temp_risks["target.temp['risks']<br/>{measure: float}"]
        risks_series["target.risks<br/>{measure: pd.Series}"]
    end
    
    unit_risk --> UR
    positions --> UR
    UR --> calc
    calc --> store
    store --> temp_risks
    calc --> hist
    hist --> risks_series
```

**Risk Calculation Flow**

The `UpdateRisk` algorithm performs the following sequence:

1. **Retrieve unit risk data**: Fetch the risk measure DataFrame for the current date
2. **Iterate positions**: For each child security with a non-zero position
3. **Accumulate risk**: Sum `position × unit_risk[security]` across all securities
4. **Store results**: Save aggregate risk to `target.temp['risks']`
5. **Record history**: Optionally append to time series in `target.risks`

**Sources:** [bt/algos.py:3021-3173](), [bt/core.py:745-770]()

---

## UpdateRisk Algorithm

### Basic Usage

```python
# Track PVBP (Price Value of a Basis Point)
bt.algos.UpdateRisk('pvbp', history=True)

# Track duration without historical recording
bt.algos.UpdateRisk('duration', history=False)

# Track multiple measures
bt.AlgoStack(
    bt.algos.UpdateRisk('pvbp', history=True),
    bt.algos.UpdateRisk('dv01', history=True),
    bt.algos.UpdateRisk('convexity', history=True)
)
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `measure` | str | required | Name of risk measure to track (key in `unit_risk` dict) |
| `history` | bool/int | False | If True/int, record risk to time series. Int limits history length |

**Sources:** [bt/algos.py:3021-3057]()

### Implementation Details

The algorithm accesses risk data through the strategy's `get_data()` method:

```python
unit_risk = target.get_data('unit_risk')[self.measure]
```

The `unit_risk` additional_data parameter must be a dictionary where:
- **Keys**: Risk measure names (strings)
- **Values**: DataFrames with securities as columns, dates as index, risk per unit notional as values

Risk accumulation for each position:

```python
for name, child in target.children.items():
    if child.position != 0:
        try:
            risk += child.position * unit_risk.loc[target.now, name]
        except KeyError:
            pass  # Security not in unit_risk data
```

**Sources:** [bt/algos.py:3088-3156]()

### Historical Recording

When `history` is enabled, risks are stored in the strategy's `risks` dictionary:

```python
# After each update
target.risks[measure].loc[target.now] = calculated_risk

# Access historical risks
strategy.risks['pvbp']  # Returns pandas Series indexed by date
```

History length control:
- `history=True`: Unlimited history
- `history=N` (int): Keep only last N values

**Sources:** [bt/algos.py:3157-3173](), [bt/core.py:762-770]()

---

## HedgeRisks Algorithm

### Basic Usage

```python
# Hedge a single risk measure
bt.algos.HedgeRisks(['pvbp'])

# Hedge multiple measures simultaneously
bt.algos.HedgeRisks(['pvbp', 'convexity'])

# Complete hedging workflow
bt.AlgoStack(
    bt.algos.SelectThese(['govt_bond']),  # Select hedge instruments
    bt.algos.UpdateRisk('pvbp', history=False),  # Calculate pre-hedge risk
    bt.algos.HedgeRisks(['pvbp']),  # Execute hedge
    bt.algos.UpdateRisk('pvbp', history=True)  # Record post-hedge risk
)
```

### Algorithm Flow

```mermaid
graph TB
    selected["temp['selected']<br/>hedge securities"]
    risks["temp['risks']<br/>risk to hedge"]
    
    subgraph "HedgeRisks Execution"
        check_data["Verify:<br/>- selected exists<br/>- risks exists<br/>- unit_risk data"]
        build_matrix["Build A matrix:<br/>unit_risk for hedges"]
        build_vector["Build b vector:<br/>current risks"]
        solve["Solve Ax = b<br/>x = hedge positions"]
        apply["Set hedge positions<br/>via child.allocate()"]
    end
    
    result["Updated positions<br/>neutralized risk"]
    
    selected --> check_data
    risks --> check_data
    check_data --> build_matrix
    check_data --> build_vector
    build_matrix --> solve
    build_vector --> solve
    solve --> apply
    apply --> result
```

**Sources:** [bt/algos.py:3176-3340]()

### Mathematical Foundation

The hedging problem is formulated as a linear system:

**Given:**
- n risk measures to hedge: [r₁, r₂, ..., rₙ]
- m hedge securities available
- Unit risk matrix A (n × m): `A[i,j]` = risk i per unit of hedge j

**Solve:**
```
A × x = -r
```

Where:
- x = vector of hedge positions (length m)
- r = vector of current portfolio risks (length n)
- Negative sign: hedge positions offset existing risk

**Example** (2 risks, 2 hedges):
```
[pvbp_hedge1  pvbp_hedge2  ] [pos_hedge1]   [-pvbp_portfolio ]
[dv01_hedge1  dv01_hedge2  ] [pos_hedge2] = [-dv01_portfolio ]
```

**Sources:** [bt/algos.py:3279-3299]()

### Constraints and Edge Cases

| Scenario | Behavior |
|----------|----------|
| More risks than hedges (n > m) | Least-squares solution (minimizes residual) |
| More hedges than risks (m > n) | Underdetermined, uses minimum-norm solution |
| Singular matrix | Hedging fails silently, positions unchanged |
| Missing unit_risk data | Security excluded from hedge calculation |
| No selected hedges | Algo returns False (short-circuits algo stack) |

The algorithm uses `numpy.linalg.lstsq()` with `rcond=None` for robust solving.

**Sources:** [bt/algos.py:3301-3340](), [tests/test_algos.py:2842-3045]()

---

## Hedge Securities

### HedgeSecurity Class

Hedge securities are special securities designed for risk neutralization. They differ from regular securities in key ways:

| Feature | Regular Security | HedgeSecurity |
|---------|------------------|---------------|
| Purpose | Investment | Risk neutralization |
| Position sign | Positive (long) | Can be negative (short) |
| Capital impact | Uses strategy capital | Creates/requires capital |
| Value calculation | `position × price` | `position × price` (can be negative) |

**Sources:** [bt/core.py:1965-1998]()

### Class Hierarchy

```mermaid
graph TB
    SecurityBase["SecurityBase"]
    Security["Security"]
    FixedIncomeSecurity["FixedIncomeSecurity"]
    CouponPayingSecurity["CouponPayingSecurity"]
    HedgeSecurity["HedgeSecurity"]
    CouponPayingHedgeSecurity["CouponPayingHedgeSecurity"]
    
    SecurityBase --> Security
    SecurityBase --> FixedIncomeSecurity
    FixedIncomeSecurity --> CouponPayingSecurity
    Security --> HedgeSecurity
    CouponPayingSecurity --> CouponPayingHedgeSecurity
    
    HedgeSecurity -.->|_is_hedge=True| note1["Can hold short positions"]
    CouponPayingHedgeSecurity -.->|Combines both| note2["Hedge + coupon logic"]
```

**Sources:** [bt/core.py:1875-2027]()

### Creating Hedge Securities

```python
# Basic hedge security (e.g., interest rate swap)
hedge1 = bt.HedgeSecurity('IRS_5Y')

# Coupon-paying hedge (e.g., government bond used for hedging)
hedge2 = bt.CouponPayingHedgeSecurity('GOVT_10Y')

# Strategy with hedges
strategy = bt.FixedIncomeStrategy(
    'hedged_strategy',
    algos=[...],
    children=[
        bt.CouponPayingSecurity('CORP_A'),  # Investment
        bt.CouponPayingSecurity('CORP_B'),  # Investment
        bt.CouponPayingHedgeSecurity('GOVT_HEDGE')  # Hedge
    ]
)
```

### Internal Flag

Hedge securities are identified by the `_is_hedge` property:

```python
class HedgeSecurity(Security):
    @property
    def _is_hedge(self):
        return True
```

The `HedgeRisks` algorithm checks this flag to determine which securities can be used for hedging:

```python
# Only securities with _is_hedge=True are considered
if hasattr(child, '_is_hedge') and child._is_hedge:
    # Include in hedge matrix
```

**Sources:** [bt/core.py:1989-1998](), [bt/algos.py:3231-3247]()

---

## Data Requirements

### Unit Risk Data Structure

The `unit_risk` parameter in `additional_data` must follow this structure:

```python
additional_data = {
    'unit_risk': {
        'pvbp': pd.DataFrame(
            index=dates,           # Timeline of backtest
            columns=securities,    # Security names
            data=pvbp_values       # Risk per unit notional
        ),
        'duration': pd.DataFrame(...),
        'convexity': pd.DataFrame(...),
        # ... additional measures
    }
}
```

### Example Data Generation

From the fixed income example notebook:

```python
# Government bond PVBP
govt_pvbp = pvbp(govt_yield, govt_ttm, govt_coupon)
govt_pvbp[govt_ttm <= 0] = 0.0  # Matured bonds have no risk
govt_pvbp = censor(govt_pvbp, govt_data)  # NaN before issue/after maturity

# Corporate bond PVBP
corp_pvbp = pvbp(corp_yield, corp_ttm, corp_coupon)
corp_pvbp[corp_ttm <= 0] = 0.0
corp_pvbp = censor(corp_pvbp, corp_data)

# Combine and scale (per unit notional, not per 100)
unit_risk = {
    'pvbp': pd.concat([govt_pvbp, corp_pvbp], axis=1) / 100.0
}
```

**Sources:** [examples/fixed_income.ipynb:73-80, 228-240, 432-434]()

### Risk Measure Conventions

| Measure | Typical Units | Interpretation |
|---------|---------------|----------------|
| **PVBP** | Price change per bp | Sensitivity to 1 basis point yield change |
| **DV01** | Dollar value per bp | Dollar change per 1 bp yield move |
| **Duration** | Years | Weighted average time to cash flows |
| **Convexity** | Dimensionless | Second-order price sensitivity |
| **Beta** | Dimensionless | Sensitivity to common factor |

All measures should be expressed **per unit of notional**, not per 100 face value.

**Sources:** [examples/fixed_income.ipynb:73-80]()

---

## Complete Example

### Strategy Setup

This example demonstrates a corporate bond portfolio hedged for interest rate risk using government bonds:

```python
# Define algo stacks
lifecycle_stack = bt.AlgoStack(
    bt.algos.ClosePositionsAfterDates('maturity'),
    bt.algos.RollPositionsAfterDates('govt_roll_map')
)

risk_stack = bt.AlgoStack(
    bt.algos.Or([bt.algos.RunWeekly(), bt.algos.RunMonthly()]),
    bt.algos.UpdateRisk('pvbp', history=True),
    bt.algos.UpdateRisk('beta', history=True)
)

hedging_stack = bt.AlgoStack(
    bt.algos.RunMonthly(),
    bt.algos.SelectThese(['govt_10Y'], include_no_data=True),
    bt.algos.ResolveOnTheRun('govt_otr'),
    bt.algos.HedgeRisks(['pvbp']),
    bt.algos.UpdateRisk('pvbp', history=True)  # Record post-hedge
)

trading_stack = bt.AlgoStack(
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.SelectActive(),
    bt.algos.SelectRegex('corp'),
    bt.algos.WeighEqually(),
    bt.algos.SetNotional('notional_value'),
    bt.algos.Rebalance()
)
```

**Sources:** [examples/fixed_income.ipynb:359-414]()

### Securities and Data

```python
# Create securities
govt_securities = [
    bt.CouponPayingHedgeSecurity(name) 
    for name in govt_data.index
]
corp_securities = [
    bt.CouponPayingSecurity(name) 
    for name in corp_data.index
]

# Build strategy
strategy = bt.FixedIncomeStrategy(
    'HedgedStrategy',
    algos=[
        lifecycle_stack,
        bt.algos.Or([trading_stack, risk_stack, hedging_stack])
    ],
    children=govt_securities + corp_securities
)

# Prepare data
data = pd.concat([govt_price, corp_price], axis=1) / 100.0

additional_data = {
    'coupons': pd.concat([govt_accrued, corp_accrued], axis=1) / 100.0,
    'notional_value': pd.Series(data=1e6, index=data.index),
    'maturity': pd.concat([govt_data, corp_data], axis=0).rename(
        columns={'mat_date': 'date'}
    ),
    'govt_roll_map': govt_roll_map,
    'govt_otr': govt_otr,
    'unit_risk': {
        'pvbp': pd.concat([govt_pvbp, corp_pvbp], axis=1) / 100.0,
        'beta': corp_betas * corp_pvbp / 100.0
    }
}
```

**Sources:** [examples/fixed_income.ipynb:416-434]()

### Execution and Results

```python
backtest = bt.Backtest(
    strategy, 
    data, 
    initial_capital=0,
    additional_data=additional_data
)

result = bt.run(backtest)

# Access risk history
pvbp_history = result['HedgedStrategy'].strategy.risks['pvbp']

# The hedging reduces PVBP to near-zero each month
# while beta exposure (credit risk) remains
```

**Typical Output:**
```
Strategy HedgedStrategy : 2020-01-01.  Notional: 1000000, Value: -1644, Price: 99.8356
Risk:   PVBP: 0, Beta: -659

Strategy HedgedStrategy : 2020-02-03.  Notional: 1000000, Value: -10996, Price: 98.9004
Risk:   PVBP: 0, Beta: -643
```

Note: PVBP is hedged to zero, while beta (credit risk) remains as intended.

**Sources:** [examples/fixed_income.ipynb:435-547]()

---

## Integration with Algo Stack

### Execution Order Considerations

Risk tracking and hedging must be carefully sequenced within algo stacks:

```mermaid
graph TB
    subgraph "Monthly Rebalancing Cycle"
        close["ClosePositionsAfterDates<br/>RollPositionsAfterDates"]
        trade["SelectAll → SelectActive →<br/>SelectRegex → WeighEqually →<br/>SetNotional → Rebalance"]
        pre_risk["UpdateRisk(measure)<br/>(pre-hedge)"]
        select_hedge["SelectThese(hedge_securities)<br/>ResolveOnTheRun"]
        hedge["HedgeRisks(measures)"]
        post_risk["UpdateRisk(measure)<br/>(post-hedge, history=True)"]
    end
    
    close --> trade
    trade --> pre_risk
    pre_risk --> select_hedge
    select_hedge --> hedge
    hedge --> post_risk
```

**Key Principles:**

1. **Lifecycle first**: Close/roll positions before risk calculations
2. **Trade before hedge**: Establish investment positions before hedging
3. **Calculate pre-hedge risk**: Know what to hedge before hedging
4. **Select hedges**: Identify hedge securities after calculating risk
5. **Execute hedge**: Apply hedge positions
6. **Record post-hedge risk**: Verify hedge effectiveness

**Sources:** [examples/fixed_income.ipynb:367-391]()

### Frequency Control

Risk tracking can run at different frequencies than trading:

```python
# Calculate risk weekly or monthly (whichever comes first)
bt.algos.Or([bt.algos.RunWeekly(), bt.algos.RunMonthly()]),
bt.algos.UpdateRisk('pvbp', history=True)

# But hedge only monthly
bt.algos.RunMonthly(),
bt.algos.HedgeRisks(['pvbp'])
```

This allows monitoring risk continuously while rebalancing hedges less frequently.

**Sources:** [examples/fixed_income.ipynb:373-379]()

---

## Advanced Topics

### Multi-Measure Hedging

Hedge multiple risk factors simultaneously:

```python
# Setup
bt.algos.UpdateRisk('pvbp', history=False)
bt.algos.UpdateRisk('convexity', history=False)
bt.algos.SelectThese(['hedge1', 'hedge2', 'hedge3'])
bt.algos.HedgeRisks(['pvbp', 'convexity'])

# Result: Positions chosen to neutralize both PVBP and convexity
# Requires at least 2 hedge securities for 2 measures
```

The system solves the overdetermined/underdetermined linear system automatically.

**Sources:** [bt/algos.py:3279-3299]()

### Nested Strategy Hedging

Hedge at parent strategy level after child strategies have been allocated:

```python
# Child strategies (no hedging)
long_strategy = bt.FixedIncomeStrategy('Long', [...])
short_strategy = bt.FixedIncomeStrategy('Short', [...])

# Parent strategy with aggregate hedging
parent = bt.FixedIncomeStrategy(
    'Parent',
    algos=[
        bt.algos.RunMonthly(),
        bt.algos.UpdateRisk('pvbp'),
        bt.algos.SelectThese(['govt_hedge']),
        bt.algos.HedgeRisks(['pvbp']),
        bt.algos.UpdateRisk('pvbp', history=True)
    ],
    children=[long_strategy, short_strategy, hedge_security]
)
```

The parent calculates aggregate risk across all children and applies appropriate hedges.

**Sources:** [examples/fixed_income.ipynb:39-44]()

### Custom Risk Measures

Define any custom risk measure in `unit_risk`:

```python
# Example: Spread duration (sensitivity to credit spread changes)
spread_duration = calculate_spread_duration(prices, spreads, ttm)

additional_data['unit_risk']['spread_duration'] = spread_duration

# Then use in strategy
bt.algos.UpdateRisk('spread_duration', history=True)
bt.algos.HedgeRisks(['spread_duration'])
```

The system treats all measures uniformly; the interpretation is user-defined.

**Sources:** [bt/algos.py:3088-3156]()

---

## Performance Considerations

### Computational Complexity

- **UpdateRisk**: O(n) where n = number of positions
- **HedgeRisks**: O(m² × r) where m = hedge securities, r = risk measures (matrix solve)

For large portfolios, risk updates are inexpensive. Hedging cost grows with number of hedge securities.

### Memory Usage

Historical risk recording consumes memory proportional to:
```
memory = num_dates × num_strategies × num_measures × 8 bytes
```

For a 10-year daily backtest with 5 strategies and 3 risk measures:
```
2500 dates × 5 strategies × 3 measures × 8 bytes ≈ 300 KB
```

Generally negligible unless tracking hundreds of measures.

**Sources:** [bt/algos.py:3157-3173](), [bt/core.py:762-770]()

---

## Debugging and Validation

### PrintRisk Algo

Verify risk calculations during execution:

```python
bt.algos.PrintRisk('PVBP: {pvbp:0.2f}, Duration: {duration:0.2f}')
```

Output:
```
PVBP: 1234.56, Duration: 7.82
```

**Sources:** [bt/algos.py:3392-3453]()

### Accessing Risk History

After backtest completion:

```python
result = bt.run(backtest)
strategy = result['StrategyName'].strategy

# Time series of risk measures
pvbp_series = strategy.risks['pvbp']

# Plot risk over time
pvbp_series.plot(title='PVBP Over Time')

# Statistical analysis
print(f"Mean PVBP: {pvbp_series.mean():.2f}")
print(f"Max PVBP: {pvbp_series.max():.2f}")
print(f"Std PVBP: {pvbp_series.std():.2f}")
```

**Sources:** [bt/core.py:762-770]()

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `KeyError: 'unit_risk'` | Missing unit_risk in additional_data | Provide unit_risk dict |
| Hedge fails silently | Singular matrix or no hedge securities | Check unit_risk values, ensure hedges selected |
| Risk not recorded | `history=False` | Set `history=True` in UpdateRisk |
| Risk values wrong | Incorrect scaling | Ensure unit_risk is per unit notional |
| Hedge positions huge | Unit risk too small | Check unit_risk magnitude |

**Sources:** [bt/algos.py:3088-3156, 3301-3340]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [bt/backtest.py](bt/backtest.py)
- [bt/core.py](bt/core.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [tests/test_algos.py](tests/test_algos.py)
- [tests/test_backtest.py](tests/test_backtest.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This page covers advanced features of the bt backtesting framework that extend beyond basic strategy construction and execution. These topics enable more realistic backtesting through transaction cost modeling, strategy validation through random benchmarking, and framework extensibility through custom algorithm development.

**Related Pages:**
- For basic algorithm usage, see [Algorithms](#4)
- For core strategy concepts, see [Strategy Classes](#3.2)
- For backtest configuration, see [Backtest Configuration](#5.1)

## Overview

The advanced topics covered in this section include:

| Topic | Page | Description |
|-------|------|-------------|
| Transaction Cost Modeling | [7.1](#7.1) | Commission functions and bid/offer spread accounting |
| Random Benchmarking | [7.2](#7.2) | Statistical validation against random strategies |
| Custom Algorithms | [7.3](#7.3) | Creating custom Algo classes for strategy logic |

These features allow users to:
- Model realistic transaction costs including commissions and market impact
- Validate strategy performance against randomized baselines
- Extend the framework with custom logic while maintaining composability

Sources: [bt/backtest.py:1-611](), [bt/core.py:1-2400](), [bt/algos.py:1-3200]()

## Transaction Cost Infrastructure

### Commission Functions

The framework supports flexible commission modeling through callable functions passed to strategies. Commission functions are invoked during allocation operations and deducted from capital.

```mermaid
graph TB
    Backtest["bt.Backtest"]
    Strategy["StrategyBase"]
    CommFn["commission_fn(quantity, price)"]
    Allocate["allocate() / rebalance()"]
    Capital["_capital"]
    
    Backtest -->|"set_commissions()"| Strategy
    Strategy -->|stores| CommFn
    Allocate -->|calls| CommFn
    CommFn -->|"returns fee"| Allocate
    Allocate -->|"deducts fee"| Capital
    
    Strategy -.->|"adjust(amt, fee=fee)"| Capital
```

**Commission Function Interface**

The commission function signature is:
```python
def commission_fn(quantity: float, price: float) -> float
```

Where:
- `quantity`: Number of units being transacted (positive for buys, negative for sells)
- `price`: Price per unit
- Returns: Commission amount (always positive)

The default implementation returns zero [bt/core.py:1223-1224](). Custom implementations can be set via `Strategy.set_commissions()` [bt/core.py:1094-1100]().

**Example Implementations:**

| Model | Implementation | Use Case |
|-------|---------------|----------|
| Fixed per trade | `lambda q, p: 1.0` | Flat fee brokers |
| Percentage | `lambda q, p: abs(q * p) * 0.001` | Typical retail brokers |
| Per share + minimum | `lambda q, p: max(1.0, abs(q) * 0.01)` | Interactive Brokers style |
| Tiered | Complex function with breakpoints | Professional accounts |

Sources: [bt/core.py:392](), [bt/core.py:1094-1100](), [bt/core.py:1223-1224](), [tests/test_algos.py:461-496]()

### Bid/Offer Spread Modeling

Bid/offer spreads represent the cost of crossing the spread when executing trades. This is configured through the `bidoffer` parameter in additional_data.

```mermaid
graph LR
    subgraph "Setup"
        Data["price DataFrame"]
        BidOffer["bidoffer DataFrame<br/>(same shape as data)"]
        Backtest["bt.Backtest"]
    end
    
    subgraph "Execution"
        Strategy["StrategyBase"]
        Allocate["allocate()"]
        Security["SecurityBase"]
        BidOfferPaid["_bidoffer_paid"]
    end
    
    subgraph "Accounting"
        Update["update()"]
        BidOffersSeries["_bidoffers_paid series"]
        Capital["_capital"]
    end
    
    BidOffer -->|"additional_data"| Backtest
    Backtest -->|"setup(**kwargs)"| Strategy
    Strategy -->|"_bidoffer_set = True"| Strategy
    
    Allocate -->|"buy: price + bidoffer/2<br/>sell: price - bidoffer/2"| Security
    Security -->|"accumulates"| BidOfferPaid
    Update -->|"aggregates children"| BidOfferPaid
    BidOfferPaid -->|"recorded in"| BidOffersSeries
    BidOfferPaid -->|"deducted from"| Capital
```

**Configuration:**

Bid/offer is passed as a DataFrame with the same structure as price data:
```python
bidoffer = pd.DataFrame(0.01, index=dates, columns=securities)  # 1 cent spread
backtest = bt.Backtest(strategy, data, additional_data={'bidoffer': bidoffer})
```

**Implementation Details:**

The `_bidoffer_set` flag controls whether bid/offer accounting is active [bt/core.py:123-124](). When enabled:
- Buy transactions execute at `price + bidoffer/2`
- Sell transactions execute at `price - bidoffer/2`
- Bid/offer paid is accumulated in `_bidoffer_paid` [bt/core.py:699-718]()
- Time series tracked in `_bidoffers_paid` [bt/core.py:626-627]()
- Accessible via `bidoffer_paid` property [bt/core.py:469-479]() and `bidoffers_paid` [bt/core.py:481-490]()

The bid/offer cost is treated as a non-flow adjustment (impacts performance) but is separate from commissions.

Sources: [bt/core.py:123-124](), [bt/core.py:469-491](), [bt/core.py:624-627](), [bt/core.py:699-718](), [bt/backtest.py:115-116](), [bt/backtest.py:203-214](), [tests/test_backtest.py:232-264]()

## Random Benchmarking System

Random benchmarking validates whether a strategy's performance is statistically significant by comparing it against random variations.

### Workflow

```mermaid
sequenceDiagram
    participant User
    participant benchmark_random
    participant Original["Original Backtest"]
    participant Random["Random Strategy"]
    participant Result["RandomBenchmarkResult"]
    
    User->>Original: Create & optionally run
    User->>Random: Create strategy with random component
    User->>benchmark_random: Call(original, random_strategy, nsim)
    
    alt Original not run
        benchmark_random->>Original: run()
    end
    
    loop nsim times
        benchmark_random->>Random: deepcopy & rename
        benchmark_random->>Random: run()
        benchmark_random->>benchmark_random: Collect results
    end
    
    benchmark_random->>Result: Create RandomBenchmarkResult
    Result-->>User: Statistical comparison
```

### benchmark_random Function

Located at [bt/backtest.py:36-82](), this function executes the random benchmarking workflow:

**Signature:**
```python
def benchmark_random(backtest, random_strategy, nsim=100) -> RandomBenchmarkResult
```

**Parameters:**
- `backtest`: The strategy to benchmark (original)
- `random_strategy`: A strategy with random components (e.g., using `SelectRandomly`, `WeighRandomly`)
- `nsim`: Number of random simulations to run

**Process:**
1. Runs the original backtest if not already executed [bt/backtest.py:64-65]()
2. Creates `nsim` copies of the random strategy [bt/backtest.py:72-77]()
3. Runs each random backtest on the same data
4. Returns a `RandomBenchmarkResult` containing all results [bt/backtest.py:80]()

Sources: [bt/backtest.py:36-82]()

### RandomBenchmarkResult Class

Extends `Result` to provide statistical comparison methods [bt/backtest.py:512-567]().

```mermaid
classDiagram
    class Result {
        +backtest_list: list
        +backtests: dict
        +stats: DataFrame
        +display()
        +plot()
    }
    
    class RandomBenchmarkResult {
        +base_name: str
        +r_stats: DataFrame
        +b_stats: Series
        +plot_histogram(statistic, bins, **kwargs)
    }
    
    Result <|-- RandomBenchmarkResult
    
    note for RandomBenchmarkResult "Separates original strategy (b_stats)\nfrom random strategies (r_stats)"
```

**Key Attributes:**
- `base_name`: Name of the benchmarked strategy [bt/backtest.py:529]()
- `r_stats`: Statistics for all random strategies [bt/backtest.py:531]()
- `b_stats`: Statistics for the benchmarked strategy [bt/backtest.py:532]()

**Histogram Plotting:**

The `plot_histogram()` method visualizes the distribution of a statistic across random strategies [bt/backtest.py:534-566]():

```python
result.plot_histogram(
    statistic='monthly_sharpe',  # Any numeric stat from Result.stats
    bins=20,
    figsize=(15, 5)
)
```

The plot shows:
- Histogram: Distribution of random strategies
- Red vertical line: Original strategy's value
- KDE: Kernel density estimate

This visualization helps determine if the original strategy's performance is statistically significant or could be due to chance.

Sources: [bt/backtest.py:512-567](), [bt/backtest.py:36-82]()

## Custom Algorithm Development

### Algo Interface

All algorithms inherit from the base `Algo` class [bt/core.py:69-128]().

```mermaid
classDiagram
    class Algo {
        <<abstract>>
        +name: str
        +__call__(target: StrategyBase) bool
    }
    
    class CustomAlgo {
        +__init__(**params)
        +__call__(target) bool
    }
    
    class AlgoStack {
        +algos: list
        +__call__(target) bool
    }
    
    Algo <|-- CustomAlgo
    Algo <|-- AlgoStack
    
    note for Algo "Returns True to continue\nReturns False to halt chain"
    note for AlgoStack "Executes algos in sequence\nStops on first False"
```

**Core Interface:**

Custom algorithms must implement:
```python
class CustomAlgo(Algo):
    def __call__(self, target):
        # Access target.temp, target.universe, etc.
        # Perform logic
        # Return True to continue, False to halt
        return True
```

The `__call__` method receives a `target` parameter (typically a `StrategyBase` instance) and must return a boolean.

Sources: [bt/core.py:69-128](), [bt/core.py:130-189]()

### State Management with temp and perm

Strategies provide two dictionaries for inter-algorithm communication:

| Dictionary | Lifecycle | Purpose | Common Keys |
|------------|-----------|---------|-------------|
| `target.temp` | Cleared each date | Pass data between algos in same run | `'selected'`, `'weights'`, `'stat'`, `'notional_value'` |
| `target.perm` | Persists | Track state across dates | `'closed'`, `'rolled'`, custom flags |

**temp Dictionary Flow:**

```mermaid
graph LR
    subgraph "Date N"
        Clear["temp.clear()"]
        Algo1["SelectAll<br/>sets temp['selected']"]
        Algo2["StatTotalReturn<br/>sets temp['stat']"]
        Algo3["SelectN<br/>reads temp['stat']<br/>updates temp['selected']"]
        Algo4["WeighEqually<br/>reads temp['selected']<br/>sets temp['weights']"]
        Algo5["Rebalance<br/>reads temp['weights']"]
    end
    
    subgraph "Date N+1"
        Clear2["temp.clear()"]
        NewRun["New algo run"]
    end
    
    Clear --> Algo1
    Algo1 --> Algo2
    Algo2 --> Algo3
    Algo3 --> Algo4
    Algo4 --> Algo5
    Algo5 --> Clear2
    Clear2 --> NewRun
```

The `temp` dictionary is cleared at the start of each date [bt/core.py:1009-1010](), ensuring algos don't accidentally use stale data from previous periods.

Sources: [bt/core.py:1001-1028](), Diagram 3 in high-level architecture

### run_always Decorator

By default, if any algo in an `AlgoStack` returns `False`, subsequent algos are skipped. The `run_always` decorator overrides this behavior [bt/algos.py:18-25]():

```python
@run_always
def my_cleanup_algo(target):
    # This will always run, even if previous algos returned False
    target.temp.pop('temporary_data', None)
    return True
```

This is useful for cleanup operations, logging, or statistics that should run regardless of earlier failures.

Sources: [bt/algos.py:18-25](), [bt/core.py:150-163]()

### Example: Debug and Logging Algos

The framework includes several example utility algos [bt/algos.py:28-104]():

**PrintDate** - Simple date printing for debugging:
```python
class PrintDate(Algo):
    def __call__(self, target):
        print(target.now)
        return True
```

**PrintTempData** - Inspect temp dictionary:
```python
class PrintTempData(Algo):
    def __init__(self, fmt_string=None):
        self.fmt_string = fmt_string
    
    def __call__(self, target):
        if self.fmt_string:
            print(self.fmt_string.format(**target.temp))
        else:
            print(target.temp)
        return True
```

**Debug** - Drop into debugger:
```python
class Debug(Algo):
    def __call__(self, target):
        import pdb
        pdb.set_trace()
        return True
```

Sources: [bt/algos.py:28-104]()

### Custom Algo Example: Conditional Execution

Here's a pattern for creating algos that conditionally execute based on strategy state:

```python
class RunIfCapitalAbove(Algo):
    """Only run if strategy has sufficient capital"""
    def __init__(self, threshold):
        super().__init__()
        self.threshold = threshold
    
    def __call__(self, target):
        return target.capital >= self.threshold


class RunIfPositionCount(Algo):
    """Only run if number of positions matches criteria"""
    def __init__(self, min_positions=None, max_positions=None):
        super().__init__()
        self.min_positions = min_positions
        self.max_positions = max_positions
    
    def __call__(self, target):
        count = len([c for c in target.children.values() 
                     if hasattr(c, 'position') and c.position != 0])
        
        if self.min_positions is not None and count < self.min_positions:
            return False
        if self.max_positions is not None and count > self.max_positions:
            return False
        return True
```

These can be composed with other algos:
```python
strategy = bt.Strategy('conditional', [
    RunIfCapitalAbove(1000),           # Guard clause
    RunMonthly(),                       # Timing
    SelectAll(),                        # Selection
    WeighEqually(),                     # Weighting
    RunIfPositionCount(max_positions=5),  # Position limit
    Rebalance()                         # Execution
])
```

Sources: [bt/core.py:69-128](), [bt/algos.py:1-3200]()

### Testing Custom Algos

Custom algos should be tested in isolation before integration. Example pattern from test suite:

```python
def test_custom_algo():
    # Create a mock target or real strategy
    target = mock.MagicMock()
    target.temp = {}
    target.capital = 10000
    
    # Test the algo
    algo = RunIfCapitalAbove(5000)
    assert algo(target) == True
    
    target.capital = 3000
    assert algo(target) == False
```

For integration testing, create a minimal backtest:
```python
def test_custom_algo_integration():
    dates = pd.date_range('2010-01-01', periods=10)
    data = pd.DataFrame(index=dates, columns=['A'], data=100)
    
    strategy = bt.Strategy('test', [
        RunOnce(),
        SelectAll(),
        WeighEqually(),
        RunIfCapitalAbove(500),  # Custom algo
        Rebalance()
    ])
    
    backtest = bt.Backtest(strategy, data, initial_capital=1000)
    backtest.run()
    
    # Assert expected behavior
    assert len(backtest.strategy.children) > 0
```

Sources: [tests/test_algos.py:14-47](), [tests/test_algos.py:49-71]()

### Best Practices

**Stateless Design:**
- Store configuration in `__init__`, not runtime state
- Use `target.temp` and `target.perm` for state, not instance variables
- This ensures algos work correctly when copied or reused

**Return Value Semantics:**
- Return `True` when algo succeeds and chain should continue
- Return `False` to halt the chain (e.g., insufficient data)
- Use `@run_always` for cleanup operations

**Naming Conventions:**
- Use descriptive class names starting with verbs: `SelectAll`, `WeighEqually`, `RunMonthly`
- Group related algos by prefix: `Select*`, `Weigh*`, `Run*`

**Documentation:**
- Document what the algo sets in `target.temp`
- Document what it requires from previous algos
- Include examples in docstrings

Sources: [bt/algos.py:1-3200](), [bt/core.py:69-189]()

---

# Page: Transaction Cost Modeling

# Transaction Cost Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/backtest.py](bt/backtest.py)
- [bt/core.py](bt/core.py)
- [tests/test_backtest.py](tests/test_backtest.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This page explains how the bt framework models transaction costs including commissions and bid/offer spreads. Transaction costs are essential for realistic backtesting as they directly impact strategy performance.

For information about executing trades and rebalancing positions, see [Rebalancing and Execution](#4.6). For information about analyzing transaction history, see [Results and Analysis](#5.3).

## Overview

The bt framework provides two primary mechanisms for modeling transaction costs:

1. **Commission Functions**: Flexible, programmable functions that calculate transaction fees based on quantity and price
2. **Bid/Offer Spreads**: Market impact costs modeled through separate bid and offer prices for buy and sell transactions

Both mechanisms integrate seamlessly with the strategy execution flow and are tracked in the strategy's performance metrics.

Sources: [bt/core.py:354-359](), [bt/backtest.py:104-119]()

## Commission Functions

### Definition and Setup

Commission functions are Python callables that take two arguments—quantity and price—and return the commission amount. The framework applies these functions automatically during position changes.

The commission function signature:
```python
def commission_fn(quantity: float, price: float) -> float:
    """
    Args:
        quantity: Number of shares/units being traded (signed: positive for buy, negative for sell)
        price: Price at which the trade is executed
    
    Returns:
        Commission amount (non-negative)
    """
```

Commissions are set on a strategy using the `set_commissions()` method, which recursively applies the function to all child strategies in the tree.

**Sources:** [bt/core.py:1051-1064](), [bt/core.py:1107-1109]()

### Common Commission Patterns

```python
# Flat fee per trade
lambda q, p: 1.0

# Percentage of trade value
lambda q, p: abs(q * p) * 0.001  # 0.1% commission

# Tiered structure with minimum
lambda q, p: max(5.0, abs(q * p) * 0.0025)

# Volume-based with tiers
def tiered_commission(q, p):
    trade_value = abs(q * p)
    if trade_value < 10000:
        return max(1.0, trade_value * 0.003)
    else:
        return max(1.0, trade_value * 0.002)
```

Commissions are attached to strategies at backtest creation:

```python
# Via Backtest constructor
bt.Backtest(strategy, data, commissions=lambda q, p: max(1, abs(q) * 0.01))

# Via strategy method
strategy.set_commissions(lambda q, p: 0.005 * abs(q * p))
```

**Sources:** [bt/backtest.py:168-169](), [bt/core.py:392](), [tests/test_core.py:1920-1937]()

### Commission Application Flow

The following diagram shows how commissions are calculated and applied during the allocation process:

```mermaid
graph TD
    A["Strategy.rebalance(weight, child)"] --> B["Calculate target allocation"]
    B --> C["Determine position delta"]
    C --> D["Child.allocate(amount)"]
    D --> E{"Is SecurityBase?"}
    E -->|Yes| F["Calculate position change<br/>(q = amount / price)"]
    E -->|No| G["Allocate to child strategy"]
    F --> H["fee = commission_fn(q, price)"]
    H --> I["Parent.adjust(-amount, fee=fee)"]
    I --> J["Apply fee as non-flow adjustment"]
    J --> K["Update positions and values"]
    G --> L["Recursive allocation"]
    
    style H fill:#f9f9f9
    style I fill:#f9f9f9
    style J fill:#f9f9f9
```

**Sources:** [bt/core.py:1320-1400](), [bt/core.py:832-863]()

### Commission Tracking

Commissions are tracked in the strategy's internal accounting:

- **`strategy.fees`**: TimeSeries of cumulative fees paid per period
- **`strategy._last_fee`**: Fees incurred in the current update cycle
- **Impact**: Commissions reduce capital but do not count as flows, so they impact performance metrics

The fee amount is passed to `adjust()` with `flow=False`, ensuring it affects the price index calculation:

**Sources:** [bt/core.py:451-457](), [bt/core.py:832-863]()

## Bid/Offer Spread Modeling

### Setup via Additional Data

Bid/offer spreads model market impact by applying different prices for buying (ask/offer) and selling (bid). This is configured through the `additional_data` parameter when creating a backtest:

```python
# Create bid/offer spread data (same structure as price data)
bidoffer = pd.DataFrame(0.05, index=data.index, columns=data.columns)  # 5 cent spread

# Pass to backtest
backtest = bt.Backtest(
    strategy, 
    data,
    additional_data={'bidoffer': bidoffer}
)
```

The `bidoffer` DataFrame must have the same structure as the price data (same index and columns). Each value represents half the bid/offer spread—the framework automatically applies it directionally based on trade direction.

**Sources:** [bt/backtest.py:114-119](), [bt/backtest.py:199-218](), [bt/core.py:624-627]()

### Bid/Offer Application Mechanics

```mermaid
graph LR
    subgraph "Buy Transaction"
        B1["Position Change: +100 shares"] --> B2["Price: 50.00"]
        B2 --> B3["Spread: 0.05"]
        B3 --> B4["Effective Price: 50.025"]
        B4 --> B5["Cost: 5,002.50"]
    end
    
    subgraph "Sell Transaction"
        S1["Position Change: -100 shares"] --> S2["Price: 50.00"]
        S2 --> S3["Spread: 0.05"]
        S3 --> S4["Effective Price: 49.975"]
        S4 --> S5["Proceeds: 4,997.50"]
    end
```

The spread is applied during position updates in `SecurityBase.allocate()`:
- **Buying** (positive quantity): Pay the offer price (market price + spread/2)
- **Selling** (negative quantity): Receive the bid price (market price - spread/2)

**Sources:** [bt/core.py:1320-1400](), [bt/core.py:73-74]()

### Accessing Bid/Offer Data

When bid/offer accounting is enabled, the framework tracks:

- **`security.bidoffer`**: Current bid/offer spread
- **`security.bidoffers`**: TimeSeries of spreads over time
- **`security.bidoffer_paid`**: Spread cost in current period
- **`strategy.bidoffer_paid`**: Aggregate spread cost across all securities in current period
- **`strategy.bidoffers_paid`**: TimeSeries of aggregate spread costs

These properties raise an exception if bid/offer accounting was not enabled during setup:

**Sources:** [bt/core.py:469-490](), [bt/core.py:1269-1300]()

### Bid/Offer in Transaction Reports

The `get_transactions()` method adjusts reported prices to include bid/offer costs when enabled:

```python
# Get transactions with bid/offer-adjusted prices
transactions = result.get_transactions()
# Price column reflects actual execution price including spread
```

**Sources:** [bt/core.py:1066-1105](), [bt/core.py:1092-1095]()

## Transaction Cost Architecture

### Cost Application Points

The following diagram maps where transaction costs are applied in the codebase:

```mermaid
graph TB
    subgraph "Entry Points"
        R["Strategy.rebalance()"] 
        A["Strategy.allocate()"]
        T["Strategy.transact()"]
    end
    
    subgraph "Core Logic [bt/core.py]"
        SA["SecurityBase.allocate()<br/>[1320-1400]"]
        SU["SecurityBase.update()<br/>[1402-1460]"]
        ADJ["Strategy.adjust()<br/>[832-863]"]
    end
    
    subgraph "Cost Calculations"
        CF["commission_fn(q, p)<br/>Custom function"]
        BO["Bid/Offer Spread<br/>From additional_data"]
    end
    
    subgraph "Tracking"
        FEES["Strategy._last_fee<br/>Strategy._fees"]
        BOP["Security._bidoffer_paid<br/>Strategy._bidoffer_paid"]
        CAP["Strategy._capital<br/>(reduced by costs)"]
    end
    
    R --> SA
    A --> SA
    T --> SA
    
    SA --> CF
    SA --> BO
    SA --> ADJ
    
    CF --> FEES
    BO --> BOP
    ADJ --> CAP
    
    SU --> FEES
    SU --> BOP
    
    style CF fill:#f0f0f0
    style BO fill:#f0f0f0
    style FEES fill:#e8e8e8
    style BOP fill:#e8e8e8
    style CAP fill:#e8e8e8
```

**Sources:** [bt/core.py:912-1009](), [bt/core.py:1320-1400](), [bt/core.py:832-863]()

### Cost Impact on Strategy State

Transaction costs affect multiple aspects of strategy state:

| State Variable | Impact | Type |
|---------------|---------|------|
| `_capital` | Reduced by cost amount | Immediate |
| `_value` | Reduced via capital decrease | Immediate |
| `_price` | Decreased (non-flow adjustment) | Performance-affecting |
| `_last_fee` | Accumulated in current period | Per-period |
| `_fees` | TimeSeries of cumulative fees | Historical |
| `_bidoffer_paid` | Current period spread costs | Per-period |
| `_bidoffers_paid` | TimeSeries of spread costs | Historical |

The key distinction is that costs are **non-flow adjustments** (`flow=False`), meaning they impact the strategy's price index and performance calculations.

**Sources:** [bt/core.py:832-863](), [bt/core.py:667-821]()

## Integration with Fixed Income Strategies

Fixed income strategies support the same transaction cost mechanisms with some nuances:

### Notional-Based Costs

For `FixedIncomeStrategy`, costs are still calculated on market value (position × price) even though the strategy itself tracks notional values:

```python
# Commission applies to market value of trade
commission = commission_fn(quantity, price)  # quantity * price = market value

# But strategy uses notional for weighting
strategy.notional_value  # Used for weight calculations
```

**Sources:** [bt/core.py:1537-1700]()

### Bid/Offer in Fixed Income

Bid/offer spreads work identically for fixed income securities. The spread affects the execution price, which then flows through to the notional value calculations:

```python
# Example: CouponPayingSecurity with bid/offer
coupons = pd.DataFrame(...)
bidoffer = pd.DataFrame(0.10, index=dates, columns=securities)

backtest = bt.Backtest(
    fixed_income_strategy,
    data,
    initial_capital=0,
    additional_data={
        'coupons': coupons,
        'bidoffer': bidoffer
    }
)
```

**Sources:** [tests/test_backtest.py:231-264](), [bt/core.py:1537-1700]()

## Practical Example: Full Transaction Cost Model

```python
import bt
import pandas as pd

# Setup data
dates = pd.date_range('2020-01-01', periods=100)
data = pd.DataFrame({
    'stock_a': 100 + np.random.randn(100).cumsum(),
    'stock_b': 50 + np.random.randn(100).cumsum()
}, index=dates)

# Define tiered commission structure
def tiered_commissions(quantity, price):
    """
    $5 minimum, 0.5% for trades under $10k, 0.3% above
    """
    trade_value = abs(quantity * price)
    if trade_value < 10000:
        return max(5.0, trade_value * 0.005)
    else:
        return max(5.0, trade_value * 0.003)

# Model 10 cent bid/offer spread
bidoffer = pd.DataFrame(0.10, index=dates, columns=data.columns)

# Create strategy
strategy = bt.Strategy('cost_model', [
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])

# Backtest with both cost types
backtest = bt.Backtest(
    strategy,
    data,
    initial_capital=100000,
    commissions=tiered_commissions,
    additional_data={'bidoffer': bidoffer}
)

result = bt.run(backtest)

# Analyze cost impact
total_fees = strategy.fees.iloc[-1]
total_bidoffer = strategy.bidoffers_paid.sum()
print(f"Total commissions: ${total_fees:,.2f}")
print(f"Total bid/offer cost: ${total_bidoffer:,.2f}")
```

**Sources:** [bt/backtest.py:142-176](), [tests/test_backtest.py:231-264]()

## Performance Impact Analysis

### Measuring Cost Drag

Transaction costs directly reduce strategy returns. To measure their impact:

```python
# Run without costs
backtest_no_costs = bt.Backtest(strategy, data, commissions=None)
result_no_costs = bt.run(backtest_no_costs)

# Run with costs
backtest_with_costs = bt.Backtest(strategy, data, commissions=lambda q,p: abs(q*p)*0.001)
result_with_costs = bt.run(backtest_with_costs)

# Compare
cost_drag = (result_no_costs.stats.loc['total_return'][0] - 
             result_with_costs.stats.loc['total_return'][0])
```

### Cost Attribution

The framework maintains separate tracking for different cost types:

```mermaid
graph LR
    subgraph "Cost Sources"
        C["Commissions<br/>strategy.fees"]
        B["Bid/Offer<br/>strategy.bidoffers_paid"]
    end
    
    subgraph "Impact"
        P["Price Index<br/>strategy.prices"]
        R["Returns<br/>Reduced by costs"]
        V["Value<br/>strategy.values"]
    end
    
    C --> V
    B --> V
    V --> P
    P --> R
    
    style C fill:#f0f0f0
    style B fill:#f0f0f0
```

**Sources:** [bt/core.py:667-821](), [bt/core.py:451-457]()

## Design Rationale

### Why Commissions as Functions

The functional approach to commissions provides maximum flexibility:

- **Asset-specific logic**: Different securities can have different commission structures
- **Time-varying costs**: Commissions can change based on market conditions
- **Complex fee schedules**: Tiered pricing, volume discounts, etc.
- **Slippage modeling**: Can incorporate price impact beyond simple bid/offer

**Sources:** [bt/core.py:354-359]()

### Separation of Commissions and Bid/Offer

The framework separates these costs because they represent different phenomena:

- **Commissions**: Explicit fees paid to brokers/exchanges
- **Bid/Offer**: Implicit costs from market microstructure

This separation allows:
- Independent modeling of each cost type
- Clear attribution in performance analysis
- Realistic representation of execution costs

**Sources:** [bt/core.py:122-124](), [bt/backtest.py:114-119]()

### Non-Flow Treatment

Transaction costs are treated as non-flow adjustments (`flow=False`) because:

1. They represent real economic costs that should affect returns
2. They are directly attributable to trading decisions
3. Performance metrics should reflect net-of-cost returns

This differs from capital injections/withdrawals, which are flows that don't impact performance attribution.

**Sources:** [bt/core.py:832-863](), [bt/core.py:744-790]()

---

# Page: Random Benchmarking

# Random Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/backtest.py](bt/backtest.py)
- [tests/test_backtest.py](tests/test_backtest.py)

</details>



## Purpose and Scope

This document explains bt's random benchmarking system, which validates strategy performance by comparing it against randomly generated strategy variations. Random benchmarking helps determine whether a strategy has genuine skill or if its results could be attributed to chance. For general backtesting execution, see [Backtesting Engine](#5). For standard performance analysis, see [Results and Analysis](#5.3).

## Overview

Random benchmarking addresses a fundamental question in quantitative finance: does a strategy demonstrate genuine predictive power, or could its performance be replicated by random decision-making? The bt framework provides tools to statistically validate strategies by comparing them against numerous random variations that maintain the same structure but randomize key decisions.

The typical approach involves:
1. Running your original strategy
2. Creating many random variants (e.g., random weight selection, random security selection)
3. Comparing the original strategy's statistics against the distribution of random strategies
4. Determining statistical significance through visualization

## Core Function: benchmark_random()

The `benchmark_random()` function orchestrates the random benchmarking process. It takes an original backtest, a template random strategy, and generates multiple random variations for comparison.

```mermaid
graph TB
    OrigBacktest["Original Backtest<br/>(User's Strategy)"]
    RandomStrat["Random Strategy Template<br/>(with random component)"]
    
    OrigBacktest --> BenchFunc["benchmark_random()<br/>[bt/backtest.py:36-82]"]
    RandomStrat --> BenchFunc
    
    BenchFunc --> RunOrig["Run Original<br/>(if not already run)"]
    BenchFunc --> Loop["Generate nsim Random Backtests<br/>(default: nsim=100)"]
    
    Loop --> CreateRandom["Create Random Backtest<br/>random_strategy.name = 'random_N'<br/>bt.Backtest(random_strategy, data)"]
    CreateRandom --> RunRandom["Run Random Backtest<br/>rbt.run()"]
    RunRandom --> Store["Store in List"]
    
    Store --> CheckMore{More iterations?}
    CheckMore -->|Yes| CreateRandom
    CheckMore -->|No| Aggregate["Aggregate All Backtests"]
    
    Aggregate --> RandBenchRes["RandomBenchmarkResult<br/>[bt/backtest.py:512-567]"]
    
    style BenchFunc fill:#f9f9f9
    style RandBenchRes fill:#f9f9f9
```

**Sources:** [bt/backtest.py:36-82]()

### Function Signature and Parameters

The `benchmark_random()` function accepts three parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `backtest` | `Backtest` | The original backtest to benchmark against random strategies |
| `random_strategy` | `Strategy` | Template strategy with randomized components (e.g., `WeighRandomly`) |
| `nsim` | `int` | Number of random strategy simulations to generate (default: 100) |

The function returns a `RandomBenchmarkResult` object containing all backtests and statistical comparisons.

**Sources:** [bt/backtest.py:36-82]()

### Execution Flow

The execution logic follows this sequence:

1. **Preserve Original Name**: If `backtest.name` is `None`, it's set to `"original"` for identification
2. **Run Original If Needed**: Checks `backtest.has_run` flag and runs if necessary
3. **Extract Clean Data**: Uses `backtest.data.dropna()` to ensure consistent data across all simulations
4. **Generate Random Variations**: For each simulation `i` in `range(nsim)`:
   - Sets `random_strategy.name = "random_%s" % i`
   - Creates new `bt.Backtest(random_strategy, data)`
   - Executes `rbt.run()`
   - Appends to backtest list
5. **Create Result Object**: Instantiates `RandomBenchmarkResult(*bts)` with all backtests

The function uses `tqdm` for progress tracking during the random simulation loop.

**Sources:** [bt/backtest.py:36-82]()

## RandomBenchmarkResult Class

`RandomBenchmarkResult` extends the standard `Result` class with methods specific to random benchmarking analysis. It automatically separates statistics for the original strategy from the random variations.

```mermaid
graph TB
    subgraph "Class Hierarchy"
        FFNGroupStats["ffn.GroupStats<br/>(External Dependency)"]
        ResultClass["Result<br/>[bt/backtest.py:364-510]"]
        RandBenchRes["RandomBenchmarkResult<br/>[bt/backtest.py:512-567]"]
        
        FFNGroupStats --> ResultClass
        ResultClass --> RandBenchRes
    end
    
    subgraph "Initialization"
        Backtests["List of Backtests<br/>(first = original,<br/>rest = random)"]
        Backtests --> Init["__init__(*backtests)"]
        Init --> SetBaseName["self.base_name =<br/>backtests[0].name"]
        Init --> SplitStats["Separate Statistics"]
        SplitStats --> RStats["self.r_stats =<br/>random strategy stats<br/>(drop base_name column)"]
        SplitStats --> BStats["self.b_stats =<br/>base strategy stats<br/>(single column)"]
    end
    
    subgraph "Key Attributes"
        BaseNameAttr["base_name: str<br/>Name of original strategy"]
        RStatsAttr["r_stats: DataFrame<br/>Stats for all random strategies"]
        BStatsAttr["b_stats: Series<br/>Stats for original strategy"]
    end
    
    Init --> BaseNameAttr
    Init --> RStatsAttr
    Init --> BStatsAttr
    
    style RandBenchRes fill:#f9f9f9
    style ResultClass fill:#f9f9f9
```

**Sources:** [bt/backtest.py:512-567]()

### Class Attributes

The `RandomBenchmarkResult` class maintains three key attributes after initialization:

| Attribute | Type | Description |
|-----------|------|-------------|
| `base_name` | `str` | Name of the original strategy being benchmarked (from `backtests[0].name`) |
| `r_stats` | `DataFrame` | Statistics for all random strategies (columns: random_0, random_1, ..., random_N) |
| `b_stats` | `Series` | Statistics for the original benchmarked strategy (single column extracted) |

The statistics include all standard performance metrics inherited from `ffn.GroupStats` (Sharpe ratio, total return, max drawdown, etc.).

**Sources:** [bt/backtest.py:512-567]()

### plot_histogram() Method

The `plot_histogram()` method provides visual statistical validation by plotting the distribution of a chosen metric across random strategies and overlaying the original strategy's value.

```mermaid
sequenceDiagram
    participant User
    participant PlotHist as "plot_histogram()"
    participant ValidCheck as "Validation"
    participant Plot as "matplotlib"
    
    User->>PlotHist: statistic='monthly_sharpe'<br/>bins=20, figsize=(15,5)
    PlotHist->>ValidCheck: Check statistic in r_stats.index
    
    alt Invalid Statistic
        ValidCheck-->>User: Raise ValueError
    end
    
    ValidCheck->>Plot: Create figure(figsize)
    ValidCheck->>Plot: Extract r_stats.loc[statistic]
    Plot->>Plot: ser.hist(bins, density=True)
    Plot->>Plot: ax.set_title(title)
    Plot->>Plot: plt.axvline(b_stats[statistic])<br/>Red vertical line
    Plot->>Plot: ser.plot(kind='kde')<br/>Kernel density estimate
    Plot-->>User: Display histogram
```

**Sources:** [bt/backtest.py:534-567]()

#### Method Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `statistic` | `str` | `'monthly_sharpe'` | Any numeric statistic from the stats DataFrame (e.g., `'total_return'`, `'max_drawdown'`) |
| `figsize` | `tuple` | `(15, 5)` | Figure dimensions (width, height) |
| `title` | `str` | `None` | Chart title (defaults to `"{statistic} histogram"`) |
| `bins` | `int` | `20` | Number of histogram bins |
| `**kwargs` | `dict` | - | Additional arguments passed to pandas `hist()` function |

The method creates a histogram showing the distribution of the statistic across random strategies, with:
- Histogram bars showing frequency distribution
- Kernel density estimate (KDE) curve
- Red vertical line indicating the original strategy's value

This visualization enables quick assessment of whether the original strategy significantly outperforms random variations.

**Sources:** [bt/backtest.py:534-567]()

## Random Strategy Design

To use random benchmarking effectively, you must design a random strategy that maintains your original strategy's structure while randomizing key decisions. The randomization typically occurs through specialized algorithms.

### Common Randomization Approaches

```mermaid
graph LR
    subgraph "Original Strategy Components"
        Select["Security Selection<br/>(e.g., SelectMomentum)"]
        Weight["Weighting Logic<br/>(e.g., WeighInvVol)"]
    end
    
    subgraph "Random Variations"
        RandSelect["bt.algos.SelectRandomly<br/>Random security selection"]
        RandWeight["bt.algos.WeighRandomly<br/>Random weight assignment"]
    end
    
    Select -.->|Replace with| RandSelect
    Weight -.->|Replace with| RandWeight
    
    subgraph "Keep Same"
        Timing["Timing Algos<br/>(RunMonthly, etc.)"]
        Execution["Execution<br/>(Rebalance)"]
    end
    
    style RandSelect fill:#f9f9f9
    style RandWeight fill:#f9f9f9
```

**Sources:** Inferred from [bt/backtest.py:36-82]() and framework design

### Example: Random Weight Benchmark

To benchmark a strategy that uses sophisticated weighting (e.g., equal risk contribution), create a random variant that:
- Uses the same security universe
- Uses the same rebalancing frequency
- Randomizes only the weights via `WeighRandomly`

This isolates whether the weighting scheme provides value over random weight assignment.

## Statistical Interpretation

The random benchmarking framework enables several forms of statistical validation:

### Percentile Ranking

Calculate where the original strategy falls in the distribution:
- If the original strategy's Sharpe ratio is at the 95th percentile, it's better than 95% of random strategies
- This suggests the strategy has genuine skill

### Significance Testing

Visually assess significance using the histogram:
- If the red line (original strategy) is well outside the random distribution, the strategy is statistically significant
- If the red line falls within the distribution's center, the strategy may not outperform random selection

### Distribution Analysis

Examine the shape of the random distribution:
- Wide distribution suggests high variance in random outcomes
- Narrow distribution suggests consistent behavior across random variations

**Sources:** [bt/backtest.py:534-567]()

## Integration with Backtest Workflow

Random benchmarking integrates seamlessly with the standard backtest workflow by operating on completed `Backtest` objects.

```mermaid
graph TB
    subgraph "Standard Workflow"
        DefineStrat["Define Strategy<br/>with sophisticated logic"]
        PrepData["Prepare Data<br/>price DataFrame"]
        CreateBT["Create Backtest<br/>bt.Backtest(strategy, data)"]
        RunBT["Run Backtest<br/>bt.run(backtest)"]
    end
    
    subgraph "Random Benchmark Workflow"
        DefineRand["Define Random Strategy<br/>replace smart algos with random"]
        CallBench["Call benchmark_random()<br/>benchmark_random(backtest,<br/>random_strategy, nsim=100)"]
        GetResult["Receive RandomBenchmarkResult"]
        Analyze["Analyze Distribution<br/>result.plot_histogram()"]
    end
    
    DefineStrat --> PrepData
    PrepData --> CreateBT
    CreateBT --> RunBT
    
    RunBT --> DefineRand
    DefineRand --> CallBench
    RunBT --> CallBench
    CallBench --> GetResult
    GetResult --> Analyze
    
    style CallBench fill:#f9f9f9
    style GetResult fill:#f9f9f9
```

**Sources:** [bt/backtest.py:36-82](), [bt/backtest.py:512-567]()

## Implementation Details

### Data Consistency

The `benchmark_random()` function ensures all random backtests use identical data by calling `backtest.data.dropna()` at line 69. This prevents NaN values from affecting random simulations differently than the original backtest.

**Sources:** [bt/backtest.py:69]()

### Naming Convention

Random strategies are automatically named using the pattern `"random_%s" % i` where `i` is the simulation index (0 to nsim-1). This enables easy identification and filtering in the result object.

**Sources:** [bt/backtest.py:73]()

### Memory Considerations

Each random simulation creates a full backtest with complete historical state. For large datasets or high `nsim` values, this can consume significant memory. Consider reducing `nsim` for initial testing or using data subsets.

**Sources:** [bt/backtest.py:67-77]()

## Test Coverage

The test suite does not include explicit tests for `benchmark_random()` or `RandomBenchmarkResult`, though both classes are production code. Testing these features would require:
- Validation that `nsim` random backtests are generated
- Verification that `r_stats` and `b_stats` are correctly separated
- Confirmation that `plot_histogram()` produces valid matplotlib figures

**Sources:** [tests/test_backtest.py:1-383]()

---

# Page: Custom Algorithms

# Custom Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [docs/source/examples-nb.ipynb](docs/source/examples-nb.ipynb)
- [docs/source/examples-nb.rst](docs/source/examples-nb.rst)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [tests/test_algos.py](tests/test_algos.py)

</details>



## Purpose and Scope

This page provides a guide for creating custom algorithms (Algos) in bt. It covers the `Algo` interface, how to use the `target` parameter and its `temp` dictionary for inter-Algo communication, and practical examples of custom algorithm development.

For information about built-in algorithms, see [Algorithms](#4). For examples of strategies using algos, see [Example Strategies](#8).

---

## The Algo Interface

### Base Class Structure

All algorithms in bt inherit from the `Algo` base class defined in [bt/core.py](). The `Algo` class defines a simple interface that requires implementing the `__call__` method:

```mermaid
classDiagram
    class Algo {
        <<abstract>>
        +str name
        +__call__(target) bool
    }
    
    class CustomAlgo {
        +__call__(target) bool
    }
    
    class AlgoStack {
        +list algos
        +__call__(target) bool
    }
    
    Algo <|-- CustomAlgo
    Algo <|-- AlgoStack
    AlgoStack "1" *-- "many" Algo
    
    note for Algo "Base class for all algorithms.\nDefines the interface that custom\nalgos must implement."
    note for AlgoStack "Executes algos in sequence.\nStops if any algo returns False."
```

**Sources:** [bt/core.py](), [bt/algos.py:1-15]()

### The __call__ Method

Every Algo must implement `__call__(self, target)` which:
- **Receives** a `target` parameter (typically a `StrategyBase` instance)
- **Returns** `True` to continue execution or `False` to halt the AlgoStack
- **Modifies** `target.temp` to communicate with downstream algos

**Example from PrintDate:**
```python
def __call__(self, target):
    print(target.now)
    return True
```

When an algo returns `False`, the AlgoStack stops executing subsequent algos. This enables conditional logic and early termination.

**Sources:** [bt/algos.py:28-37](), [tests/test_algos.py:33-46]()

---

## Understanding the target Parameter

### Key Attributes

The `target` parameter passed to `__call__` is typically a `StrategyBase` instance with these key attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `now` | datetime | Current date in the backtest |
| `temp` | dict | Transient data cleared each run |
| `perm` | dict | Persistent data across runs |
| `universe` | DataFrame | Market price data |
| `children` | dict | Child nodes (securities/strategies) |
| `data` | DataFrame | Full dataset with index |
| `capital` | float | Available cash |
| `value` | float | Total portfolio value |

```mermaid
graph TB
    subgraph "target: StrategyBase Instance"
        Now["now<br/>(datetime)"]
        Temp["temp<br/>(dict)"]
        Perm["perm<br/>(dict)"]
        Universe["universe<br/>(DataFrame)"]
        Children["children<br/>(dict)"]
        Data["data<br/>(DataFrame)"]
    end
    
    subgraph "Algo Operations"
        ReadTime["Read current date:<br/>target.now"]
        ReadPrices["Read prices:<br/>target.universe.loc[target.now]"]
        SetSelected["Set selections:<br/>target.temp['selected']"]
        SetWeights["Set weights:<br/>target.temp['weights']"]
        AccessData["Access additional data:<br/>target.get_data('name')"]
    end
    
    Now --> ReadTime
    Universe --> ReadPrices
    Temp --> SetSelected
    Temp --> SetWeights
    Data --> AccessData
```

**Sources:** [bt/core.py](), Diagram 3 from architecture overview

---

## Using target.temp for Communication

### Transient Data Dictionary

The `target.temp` dictionary is the primary mechanism for algos to communicate. It is **cleared at the start of each AlgoStack execution**, ensuring algos don't accidentally use stale data.

### Standard Conventions

The bt ecosystem uses these standard keys in `target.temp`:

| Key | Type | Set By | Used By | Purpose |
|-----|------|--------|---------|---------|
| `selected` | list | Selection algos | Weighting, filtering algos | Securities to consider |
| `weights` | dict | Weighting algos | Rebalance, execution algos | Target weights {ticker: weight} |
| `stat` | Series | Stat calculation algos | SelectN, sorting algos | Metric for ranking |
| `notional_value` | float | SetNotional | Rebalance (FI strategies) | Target notional size |
| `cash` | float | Various | Rebalance | Target cash allocation |

```mermaid
sequenceDiagram
    participant AlgoStack
    participant SelectAll
    participant WeighEqually
    participant Rebalance
    participant target.temp
    
    AlgoStack->>target.temp: Clear dict
    AlgoStack->>SelectAll: __call__(target)
    SelectAll->>target.temp: temp['selected'] = ['c1', 'c2']
    SelectAll-->>AlgoStack: return True
    
    AlgoStack->>WeighEqually: __call__(target)
    WeighEqually->>target.temp: Read temp['selected']
    WeighEqually->>target.temp: temp['weights'] = {'c1': 0.5, 'c2': 0.5}
    WeighEqually-->>AlgoStack: return True
    
    AlgoStack->>Rebalance: __call__(target)
    Rebalance->>target.temp: Read temp['weights']
    Rebalance->>target: Execute trades
    Rebalance-->>AlgoStack: return True
```

**Sources:** [bt/algos.py:460-491](), [bt/algos.py:956-984](), Diagram 3 from architecture overview

---

## Creating a Simple Algo

### Basic Pattern

Here's the minimal structure for a custom algo:

```python
class MyAlgo(bt.Algo):
    def __init__(self, param1, param2):
        super(MyAlgo, self).__init__()
        self.param1 = param1
        self.param2 = param2
    
    def __call__(self, target):
        # Your logic here
        # Read from target.temp, target.universe, etc.
        # Write to target.temp for downstream algos
        return True  # or False to halt
```

### Example: PrintTempData

The `PrintTempData` algo demonstrates a simple debugging utility:

[bt/algos.py:40-61]()

```python
class PrintTempData(Algo):
    """
    This Algo prints the temp data.
    
    Args:
        * fmt_string (str): Format string with {} placeholders
    """
    def __init__(self, fmt_string=None):
        super(PrintTempData, self).__init__()
        self.fmt_string = fmt_string

    def __call__(self, target):
        if self.fmt_string:
            print(self.fmt_string.format(**target.temp))
        else:
            print(target.temp)
        return True
```

**Usage:**
```python
# Print all temp data
algo1 = algos.PrintTempData()

# Print specific keys
algo2 = algos.PrintTempData("Selected: {selected}, Weights: {weights}")
```

**Sources:** [bt/algos.py:40-61](), [tests/test_algos.py:49-59]()

---

## Working with Selection Logic

### Reading Universe Data

Selection algos typically:
1. Read `target.universe` to get current prices
2. Apply selection criteria
3. Store results in `target.temp['selected']`

### Example: SelectWhere Custom Implementation

From the documentation examples, here's how to create a custom selection algo:

[docs/source/examples-nb.rst:86-116]()

```python
class SelectWhere(bt.Algo):
    """
    Selects securities based on an indicator DataFrame.
    
    Args:
        * signal (DataFrame): Boolean DataFrame containing selection logic
    
    Sets:
        * selected
    """
    def __init__(self, signal):
        self.signal = signal
        
    def __call__(self, target):
        # Get signal on target.now
        if target.now in self.signal.index:
            sig = self.signal.loc[target.now]

            # Get indices where true as list
            selected = list(sig.index[sig])

            # Save in temp - used by weighting algos
            target.temp['selected'] = selected
        
        # Return True to continue down the stack
        return True
```

**Usage pattern:**
```python
# Pre-calculate boolean signal
data = bt.get('aapl,msft,c', start='2010-01-01')
sma = data.rolling(50).mean()
signal = data > sma  # Boolean DataFrame

# Use in strategy
strategy = bt.Strategy('above_sma', [
    SelectWhere(signal),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])
```

**Note:** The built-in `SelectWhere` at [bt/algos.py:693-749]() is more feature-complete and supports the `include_no_data` and `include_negative` parameters.

**Sources:** [docs/source/examples-nb.rst:86-116](), [bt/algos.py:693-749]()

---

## Working with Weights

### Setting Target Weights

Weighting algos read from `target.temp['selected']` and write to `target.temp['weights']`.

### Example: WeighTarget Custom Implementation

[docs/source/examples-nb.rst:378-403]()

```python
class WeighTarget(bt.Algo):
    """
    Sets target weights based on a target weight DataFrame.
    
    Args:
        * target_weights (DataFrame): DataFrame containing the target weights
    
    Sets:
        * weights
    """
    
    def __init__(self, target_weights):
        self.tw = target_weights
    
    def __call__(self, target):
        # Get target weights on date target.now
        if target.now in self.tw.index:
            w = self.tw.loc[target.now]                

            # Save in temp - used by Rebalance algo
            # Also dropping any NaNs just in case
            target.temp['weights'] = w.dropna()
        
        # Return True to keep moving down the stack
        return True
```

**Usage pattern:**
```python
# Pre-calculate target weights
data = bt.get('spy', start='2010-01-01')
sma50 = data.rolling(50).mean()
sma200 = data.rolling(200).mean()

tw = sma200.copy()
tw[sma50 > sma200] = 1.0   # Long signal
tw[sma50 <= sma200] = -1.0  # Short signal
tw[sma200.isnull()] = 0.0   # No position during warmup

# Use in strategy
strategy = bt.Strategy('ma_cross', [
    WeighTarget(tw),
    bt.algos.Rebalance()
])
```

**Sources:** [docs/source/examples-nb.rst:378-403](), [bt/algos.py:1037-1088]()

---

## Advanced Patterns

### Stateful Algos

Some algos maintain state across calls. The `RunOnce` algo demonstrates this pattern:

[bt/algos.py:107-131]()

```python
class RunOnce(Algo):
    """
    Returns True on first run then returns False.
    """
    def __init__(self):
        super(RunOnce, self).__init__()
        self.has_run = False

    def __call__(self, target):
        if not self.has_run:
            self.has_run = True
            return True
        return False
```

This enables buy-and-hold strategies by only executing once.

**Sources:** [bt/algos.py:107-131](), [tests/test_algos.py:73-77]()

### The run_always Decorator

Use the `run_always` decorator to ensure an algo executes even if a previous algo returns `False`:

[bt/algos.py:18-25]()

```python
@bt.run_always
def my_logging_algo(target):
    print(f"Date: {target.now}, Value: {target.value}")
    return True
```

This is useful for logging, cleanup, or critical operations that must execute regardless of strategy logic.

**Sources:** [bt/algos.py:18-25]()

### Accessing Additional Data

Use `target.get_data(name)` to access additional DataFrames passed during setup:

```python
class SetStat(Algo):
    def __init__(self, stat_name):
        self.stat_name = stat_name
    
    def __call__(self, target):
        # Get named data
        stat = target.get_data(self.stat_name)
        
        if target.now in stat.index:
            target.temp['stat'] = stat.loc[target.now]
            return True
        return False
```

**Usage:**
```python
# In backtest setup
custom_metric = pd.DataFrame(...)  # Your metric data
backtest = bt.Backtest(strategy, data, custom_metric=custom_metric)

# In algo
algo = SetStat('custom_metric')
```

**Sources:** [bt/algos.py:883-918](), [tests/test_algos.py:1301-1328]()

### Working with Lookback Periods

Many algos need historical data. Use slicing on `target.universe`:

```python
class StatTotalReturn(Algo):
    def __init__(self, lookback=pd.DateOffset(months=3)):
        self.lookback = lookback
    
    def __call__(self, target):
        selected = target.temp['selected']
        t0 = target.now
        
        # Get historical prices
        prc = target.universe.loc[t0 - self.lookback : t0, selected]
        
        # Calculate metric
        target.temp['stat'] = prc.calc_total_return()
        return True
```

**Sources:** [bt/algos.py:920-953]()

---

## AlgoStack Flow Control

### Chaining Behavior

```mermaid
graph TD
    Start["AlgoStack.__call__(target)"]
    ClearTemp["Clear target.temp"]
    Algo1["Execute Algo 1"]
    Check1{"Return True?"}
    Algo2["Execute Algo 2"]
    Check2{"Return True?"}
    Algo3["Execute Algo 3"]
    Done["Return result"]
    
    Start --> ClearTemp
    ClearTemp --> Algo1
    Algo1 --> Check1
    Check1 -->|Yes| Algo2
    Check1 -->|No| Done
    Algo2 --> Check2
    Check2 -->|Yes| Algo3
    Check2 -->|No| Done
    Algo3 --> Done
```

When an algo returns `False`, the AlgoStack immediately stops and returns `False`. This enables conditional execution:

```python
strategy = bt.Strategy('conditional', [
    bt.algos.RunMonthly(),        # Returns False on non-month-end
    bt.algos.SelectAll(),         # Only runs on month-end
    bt.algos.WeighEqually(),      # Only runs on month-end
    bt.algos.Rebalance()          # Only runs on month-end
])
```

**Sources:** [tests/test_algos.py:33-46]()

---

## Testing Custom Algos

### Basic Test Pattern

[tests/test_algos.py:14-30]()

```python
def test_my_algo():
    # Create algo
    algo = MyCustomAlgo(param1='value1')
    
    # Create mock or real Strategy
    s = bt.Strategy('test_strat')
    
    # Setup data
    dts = pd.date_range('2010-01-01', periods=10)
    data = pd.DataFrame(index=dts, columns=['c1', 'c2'], data=100)
    s.setup(data)
    
    # Set current date
    s.update(dts[5])
    
    # Set up input in temp
    s.temp['selected'] = ['c1', 'c2']
    
    # Call algo
    result = algo(s)
    
    # Assert return value
    assert result == True
    
    # Assert expected side effects
    assert 'weights' in s.temp
    assert s.temp['weights']['c1'] == 0.5
```

### Testing with Mock Objects

For simpler tests, use mock objects:

```python
from unittest import mock

def test_simple():
    algo = MyAlgo()
    target = mock.MagicMock()
    target.temp = {}
    target.now = pd.Timestamp('2010-01-01')
    
    result = algo(target)
    assert result == True
```

**Sources:** [tests/test_algos.py:14-30](), [tests/test_algos.py:49-59]()

---

## Complete Example: Custom Momentum Selector

Here's a complete example combining concepts:

```python
class SelectTopMomentum(bt.Algo):
    """
    Select top N securities by momentum, with minimum data requirements.
    
    Args:
        * n (int): Number of securities to select
        * lookback (DateOffset): Period for return calculation
        * min_data_points (int): Minimum data points required
    
    Sets:
        * selected
    """
    def __init__(self, n, lookback=pd.DateOffset(months=3), min_data_points=50):
        super(SelectTopMomentum, self).__init__()
        self.n = n
        self.lookback = lookback
        self.min_data_points = min_data_points
    
    def __call__(self, target):
        # Get current date
        t0 = target.now
        
        # Get historical data for all securities
        hist = target.universe.loc[t0 - self.lookback : t0]
        
        # Filter securities with enough data
        counts = hist.count()
        valid = counts[counts >= self.min_data_points].index
        
        if len(valid) == 0:
            target.temp['selected'] = []
            return True
        
        # Calculate returns for valid securities
        hist_valid = hist[valid]
        returns = (hist_valid.iloc[-1] / hist_valid.iloc[0]) - 1
        
        # Sort by returns and select top N
        top_n = returns.nlargest(self.n)
        
        # Filter out securities with no current price or negative price
        current_prices = target.universe.loc[t0, top_n.index]
        valid_prices = current_prices[(current_prices > 0) & (~current_prices.isna())]
        
        target.temp['selected'] = list(valid_prices.index)
        return True
```

**Usage:**
```python
strategy = bt.Strategy('momentum', [
    bt.algos.RunMonthly(),
    SelectTopMomentum(n=5, lookback=pd.DateOffset(months=6)),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])
```

**Sources:** Synthesized from [bt/algos.py:595-648](), [bt/algos.py:920-953](), [bt/algos.py:651-690]()

---

## Best Practices

### Pre-Calculate When Possible

**Do:**
```python
# Calculate signal outside algo (vectorized, fast)
signal = data > data.rolling(50).mean()
algo = bt.algos.SelectWhere('signal')
strategy.setup(data, signal=signal)
```

**Don't:**
```python
# Calculate inside algo (slow, repeated calculation)
class SelectAboveSMA(bt.Algo):
    def __call__(self, target):
        sma = target.universe.rolling(50).mean()  # Recalculated every date!
        signal = target.universe.loc[target.now] > sma.loc[target.now]
        ...
```

### Keep Algos Stateless

Prefer passing data as parameters rather than maintaining internal state. This makes algos more reusable and testable.

### Use Named Data Access

**Do:**
```python
# Pass data by name
class MyAlgo(bt.Algo):
    def __init__(self, data_name):
        self.data_name = data_name
    
    def __call__(self, target):
        data = target.get_data(self.data_name)
        ...

# Setup
strategy.setup(prices, custom_data=my_dataframe)
algo = MyAlgo('custom_data')
```

**Don't:**
```python
# Hardcode data in algo
class MyAlgo(bt.Algo):
    def __init__(self, hardcoded_data):
        self.data = hardcoded_data  # Not flexible
```

### Follow Naming Conventions

Use standard `target.temp` keys (`selected`, `weights`, `stat`) when your algo fits standard patterns. This improves compatibility with other algos.

### Return False Intentionally

Use `False` returns for flow control, not error conditions:

```python
# Good: Conditional execution
def __call__(self, target):
    if target.now.month != 1:
        return False  # Skip rebalancing
    # ... rebalancing logic
    return True

# Bad: Using False for errors
def __call__(self, target):
    if 'selected' not in target.temp:
        return False  # Should raise exception instead
```

**Sources:** [bt/algos.py:18-25](), [docs/source/examples-nb.rst:86-116]()

---

## Summary Table

| Concept | Key Method/Attribute | Purpose |
|---------|---------------------|---------|
| Base class | `bt.Algo` | Parent class for all algos |
| Execution | `__call__(self, target)` | Main execution method |
| Return value | `True` / `False` | Continue or halt AlgoStack |
| Current date | `target.now` | Access current backtest date |
| Transient data | `target.temp` | Pass data between algos (cleared each run) |
| Persistent data | `target.perm` | Store data across runs |
| Price data | `target.universe` | Access price DataFrame |
| Additional data | `target.get_data(name)` | Access named DataFrames |
| Selection output | `target.temp['selected']` | List of selected tickers |
| Weight output | `target.temp['weights']` | Dict of target weights |
| Metric output | `target.temp['stat']` | Series for ranking/filtering |
| Force execution | `@bt.run_always` | Decorator to always run algo |

**Sources:** [bt/algos.py:1-25](), [bt/core.py](), Diagram 3 from architecture overview

---

# Page: Example Strategies

# Example Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples-nb.ipynb](docs/source/examples-nb.ipynb)
- [docs/source/examples-nb.rst](docs/source/examples-nb.rst)
- [docs/source/intro.ipynb](docs/source/intro.ipynb)
- [docs/source/intro.rst](docs/source/intro.rst)
- [examples/ERC.ipynb](examples/ERC.ipynb)
- [examples/PTE.ipynb](examples/PTE.ipynb)
- [examples/buy_and_hold.ipynb](examples/buy_and_hold.ipynb)
- [examples/trend_1.ipynb](examples/trend_1.ipynb)
- [examples/trend_2.ipynb](examples/trend_2.ipynb)

</details>



This page provides an overview of example trading strategies implemented using the `bt` backtesting framework. It demonstrates how to construct common trading strategies by combining different algorithms and components. These examples serve as a starting point for developing your own custom strategies.

For information about the core architecture of the bt framework, see [Core Architecture](#3).

## Strategy Components and Construction

The `bt` framework uses a component-based approach to build trading strategies. Strategies are constructed by combining algorithms that handle different aspects of the trading process.

### Basic Strategy Components

A typical strategy in `bt` consists of the following components:

| Component Type | Description | Examples |
|----------------|-------------|----------|
| Selection Algorithms | Determine which securities to include | `SelectWhere`, `SelectAll`, `SelectThese` |
| Weighting Algorithms | Determine how to weight selected securities | `WeighEqually`, `WeighSpecified`, `WeighTarget` |
| Execution Algorithms | Control when and how to execute trades | `Rebalance`, `RebalanceOverTime` |
| Timing Algorithms | Control when to run strategy logic | `RunMonthly`, `RunWeekly`, `RunDaily`, `RunQuarterly` |

Sources: [docs/source/examples-nb.rst:85-116](), [docs/source/examples-nb.rst:259-277]()

### Strategy Construction Flow

```mermaid
flowchart TB
    subgraph "Strategy Construction"
        A["bt.Strategy"]
        B["Algorithm Chain"]
        C["Data"]
        D["bt.Backtest"]
        E["Results"]
        
        A --> B
        B --> D
        C --> D
        D --> E
    end
    
    subgraph "Algorithm Chain"
        T["Timing Algo\n(when to run)"]
        S["Selection Algo\n(which securities)"]
        W["Weighting Algo\n(how much of each)"]
        E["Execution Algo\n(implementation)"]
        
        T --> S --> W --> E
    end
```

To create and run a strategy:

1. Initialize a `bt.Strategy` with a list of algorithms
2. Create a `bt.Backtest` with the strategy and data
3. Run the backtest using `bt.run()`
4. Analyze the results

Sources: [docs/source/examples-nb.rst:43-142](), [examples/buy_and_hold.py:28-67]()

## Simple Moving Average (SMA) Strategy

The SMA strategy is a straightforward strategy that:
- Selects securities that are above their simple moving average
- Weights each selected security equally
- Rebalances the portfolio to reflect the target weights

### SMA Strategy Implementation

```mermaid
flowchart TB
    subgraph "SMA Strategy Implementation"
        data["Price Data"]
        sma["Calculate SMA\n(data.rolling(50).mean())"]
        signal["Create Signal\n(data > sma)"]
        select["SelectWhere\n(selects securities above SMA)"]
        weight["WeighEqually\n(assigns equal weights)"]
        rebal["Rebalance\n(executes trades)"]
        
        data --> sma
        data --> signal
        sma --> signal
        signal --> select
        select --> weight
        weight --> rebal
    end
```

### SMA Strategy Code Structure

```
1. Download and prepare data
2. Calculate Simple Moving Average
3. Create selection signal (data > sma)
4. Create strategy with algorithms:
   - SelectWhere(data > sma)
   - WeighEqually()
   - Rebalance()
5. Create backtest
6. Run backtest and analyze results
```

Example implementation:

```python
# Create the strategy
sma_strategy = bt.Strategy('above50sma', [
    bt.algos.SelectWhere(data > sma),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])

# Create and run backtest
backtest = bt.Backtest(sma_strategy, data)
result = bt.run(backtest)
```

Sources: [docs/source/examples-nb.rst:1-228]()

## SMA Crossover Strategy

The SMA Crossover strategy:
- Goes long when a shorter-term SMA is above a longer-term SMA
- Goes short when a shorter-term SMA is below a longer-term SMA

### SMA Crossover Implementation

```mermaid
flowchart TB
    subgraph "SMA Crossover Strategy"
        data["Price Data"]
        sma50["Calculate 50-day SMA"]
        sma200["Calculate 200-day SMA"]
        cross["Compare SMAs\n(sma50 > sma200 ? 1 : -1)"]
        target["WeighTarget\n(Assigns weights based on signal)"]
        rebal["Rebalance\n(Executes trades)"]
        
        data --> sma50
        data --> sma200
        sma50 --> cross
        sma200 --> cross
        cross --> target
        target --> rebal
    end
```

### Implementation Steps

1. Calculate both short-term and long-term SMAs
2. Create a target weight DataFrame:
   - Set to 1.0 when short-term SMA > long-term SMA (go long)
   - Set to -1.0 when short-term SMA <= long-term SMA (go short)
3. Create strategy using `WeighTarget` to set weights based on signals
4. Add `Rebalance` algorithm to execute trades

Example usage:

```python
# Create target weights
tw = sma200.copy()
tw[sma50 > sma200] = 1.0  # Go long
tw[sma50 <= sma200] = -1.0  # Go short
tw[sma200.isnull()] = 0.0  # No position until both SMAs are available

# Create strategy with WeighTarget algorithm
ma_cross = bt.Strategy('ma_cross', [
    bt.algos.WeighTarget(tw),
    bt.algos.Rebalance()
])
```

Sources: [docs/source/examples-nb.rst:360-470]()

## Strategy Trees

Strategy trees allow you to build hierarchical strategies where a parent strategy allocates capital to child strategies.

### Strategy Tree Structure

```mermaid
flowchart TB
    subgraph "Strategy Tree Structure"
        parent["Parent Strategy"]
        child1["Child Strategy 1"]
        child2["Child Strategy 2"]
        sec1["Security A"]
        sec2["Security B"]
        sec3["Security C"]
        
        parent --> child1
        parent --> child2
        parent --> sec1
        child1 --> sec2
        child2 --> sec3
    end
```

The parent strategy allocates capital to child strategies, which can then allocate to securities or other strategies, creating a tree structure.

### Implementation Approaches

There are two ways to implement strategy trees:

1. **Manual Approach**: Extract the equity curves of child strategies and use them as "synthetic securities" in the parent strategy
2. **Built-in Approach**: Use the `children` parameter in `bt.Strategy` to specify child strategies

Example built-in approach:

```python
# Create child strategies
t1 = ma_cross('aapl', name='aapl_ma_cross')
t2 = ma_cross('msft', name='msft_ma_cross')

# Extract data
data = bt.merge(t1.data, t2.data)

# Create parent strategy with the children parameter
s = bt.Strategy('s', [
    bt.algos.SelectAll(),
    bt.algos.WeighInvVol(),
    bt.algos.Rebalance()
], [t1.strategy, t2.strategy])

# Create and run backtest
t = bt.Backtest(s, data)
res = bt.run(t)
```

Sources: [docs/source/examples-nb.rst:472-619]()

## Trend Following Strategies

Trend following strategies aim to capture price momentum by entering positions in the direction of established trends.

### Simple Trend Strategy Example

```mermaid
flowchart LR
    subgraph "Trend Strategy Components"
        data["Price Data"]
        signal["Trend Signal\n(e.g., 50-day vs 200-day MA)"]
        entry["Position Entry\n(Enter when trend confirmed)"]
        exit["Position Exit\n(Exit when trend reverses)"]
        sizing["Position Sizing\n(Based on volatility or fixed)"]
        
        data --> signal --> entry --> sizing
        signal --> exit
    end
```

### Implementation Example

A common trend strategy implementation uses moving average crosses or price breakouts to identify trends.

Example implementation from trend examples:

```python
# Define helper function to create trend strategy
def ma_cross(ticker, start='2010-01-01', short_ma=50, long_ma=200, name='ma_cross'):
    # Download data
    data = bt.get(ticker, start=start)
    
    # Calculate MAs
    short_sma = data.rolling(short_ma).mean()
    long_sma = data.rolling(long_ma).mean()
    
    # Create target weights
    tw = long_sma.copy()
    tw[short_sma > long_sma] = 1.0  # Go long when short MA > long MA
    tw[short_sma <= long_sma] = -1.0  # Go short when short MA <= long MA
    tw[long_sma.isnull()] = 0.0  # No position before long MA is available
    
    # Create strategy
    s = bt.Strategy(name, [
        bt.algos.WeighTarget(tw),
        bt.algos.Rebalance()
    ], [ticker])
    
    return bt.Backtest(s, data)
```

Sources: [examples/trend_1.ipynb](), [examples/trend_2.ipynb]()

## Buy and Hold Strategy

A Buy and Hold strategy allocates capital to assets according to a fixed allocation and periodically rebalances to maintain the target weights.

### Buy and Hold Strategy Components

```mermaid
flowchart TB
    subgraph "Buy and Hold Strategy"
        timing["Timing Algorithm\n(RunMonthly)"]
        weights["Weight Specification\n(WeighSpecified)"]
        rebal["Rebalance"]
        
        timing --> weights --> rebal
    end
```

### Implementation Example

The Buy and Hold strategy is implemented using:
1. A timing algorithm to determine when to run (e.g., `RunMonthly`)
2. A weighting algorithm to set fixed weights (e.g., `WeighSpecified`)
3. A rebalancing algorithm to execute trades (e.g., `Rebalance`)

Example implementation:

```python
# Define timing algorithm
runMonthlyAlgo = bt.algos.RunMonthly(
    run_on_first_date=True,
    run_on_end_of_period=True
)

# Define weighting algorithm
weights = pd.Series([0.6, 0.4, 0.0], index=data.columns)
weighSpecifiedAlgo = bt.algos.WeighSpecified(**weights)

# Define rebalancing algorithm
rebalAlgo = bt.algos.Rebalance()

# Create strategy
strat = bt.Strategy('monthly', [
    runMonthlyAlgo,
    weighSpecifiedAlgo,
    rebalAlgo
])

# Create and run backtest
backtest = bt.Backtest(strat, data, integer_positions=False)
res = bt.run(backtest)
```

Sources: [examples/buy_and_hold.py:27-68](), [examples/buy_and_hold.ipynb]()

## Predicted Tracking Error (PTE) Strategy

The PTE strategy aims to track a benchmark while managing the predicted tracking error. It's useful for index fund management and enhanced indexing strategies.

### PTE Strategy Implementation

```mermaid
flowchart TB
    subgraph "PTE Strategy Components"
        data["Price Data"]
        cov["Calculate\nCovariance Matrix"]
        opt["Optimization\n(Minimize tracking error)"]
        weights["Set Target Weights"]
        rebal["Rebalance Portfolio"]
        
        data --> cov --> opt --> weights --> rebal
    end
```

The PTE strategy typically:
1. Calculates return covariance between portfolio assets and benchmark
2. Uses optimization to find weights that minimize tracking error subject to constraints
3. Rebalances to the target weights

Sources: [examples/PTE.ipynb]()

## Creating Custom Strategies

The `bt` framework allows you to create custom strategies by:
1. Combining existing algorithms in new ways
2. Creating custom algorithms for specialized logic
3. Using strategy trees for more complex strategies

### Creating Custom Algos

To create a custom algorithm, subclass `bt.algos.Algo` and implement the `__call__` method.

Example custom algorithm (SelectWhere):

```python
class SelectWhere(bt.Algo):
    """
    Selects securities based on an indicator DataFrame.
    
    Selects securities where the value is True on the current date (target.now).
    
    Args:
        * signal (DataFrame): DataFrame containing the signal (boolean DataFrame)
    
    Sets:
        * selected
    """
    def __init__(self, signal):
        self.signal = signal
        
    def __call__(self, target):
        # get signal on target.now
        if target.now in self.signal.index:
            sig = self.signal.loc[target.now]

            # get indices where true as list
            selected = list(sig.index[sig])

            # save in temp - this will be used by the weighing algo
            target.temp['selected'] = selected
        
        # return True because we want to keep on moving down the stack
        return True
```

Sources: [docs/source/examples-nb.rst:85-116]()

## Common Strategy Patterns

### Pattern 1: Signal-based Selection + Equal Weighting

```python
Strategy('name', [
    SelectWhere(signal),  # Select based on a signal
    WeighEqually(),       # Weight equally
    Rebalance()           # Execute trades
])
```

### Pattern 2: Periodic Rebalancing to Fixed Weights

```python
Strategy('name', [
    RunMonthly(),                 # Run monthly
    WeighSpecified(**weights),    # Fixed weights
    Rebalance()                   # Execute trades
])
```

### Pattern 3: Target Weight Based on Signal

```python
Strategy('name', [
    WeighTarget(target_weights),  # Set weights based on signal
    Rebalance()                   # Execute trades
])
```

### Pattern 4: Strategy of Strategies

```python
Strategy('parent', [
    SelectAll(),          # Select all child strategies
    WeighEqually(),       # Weight them equally
    Rebalance()           # Execute trades
], [child_strategy1, child_strategy2])  # Child strategies
```

Sources: [docs/source/examples-nb.rst:132-147](), [docs/source/examples-nb.rst:485-593](), [examples/buy_and_hold.py:27-68]()

---

# Page: Basic Strategies

# Basic Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/intro.ipynb](docs/source/intro.ipynb)
- [docs/source/intro.rst](docs/source/intro.rst)
- [examples/buy_and_hold.py](examples/buy_and_hold.py)

</details>



## Purpose and Scope

This page demonstrates fundamental strategy patterns in bt, providing concrete examples of simple yet functional backtesting strategies. These examples illustrate the basic workflow of combining `Algo` objects into a `Strategy`, running a `Backtest`, and analyzing `Result` objects.

For advanced techniques including hierarchical strategies and multi-level allocation, see [Strategy Combination](#8.4). For momentum-based selection logic, see [Momentum and Trend Following](#8.2). For risk-based weighting approaches beyond equal weighting, see [Risk-Based Strategies](#8.3).

**Sources:** [docs/source/intro.rst:1-261](), [examples/buy_and_hold.py:1-70]()

## Basic Strategy Construction Pattern

All bt strategies follow a consistent construction pattern: create a `Strategy` object containing an ordered list of `Algo` objects that execute sequentially. The typical pattern for basic strategies follows this structure:

```mermaid
graph LR
    Timing["Timing Algo<br/>(RunMonthly, RunWeekly)"]
    Selection["Selection Algo<br/>(SelectAll, SelectN)"]
    Weighting["Weighting Algo<br/>(WeighEqually, WeighSpecified)"]
    Execution["Execution Algo<br/>(Rebalance)"]
    
    Timing --> Selection
    Selection --> Weighting
    Weighting --> Execution
```

**Algo Execution Flow:** Each algo in the list is called sequentially. If any algo returns `False`, the chain terminates and subsequent algos do not execute. If an algo returns `True`, execution continues to the next algo.

| Algo Category | Purpose | Common Examples |
|--------------|---------|-----------------|
| Timing | Control when the strategy executes | `RunMonthly`, `RunWeekly`, `RunOnDate` |
| Selection | Choose which securities to trade | `SelectAll`, `SelectN`, `SelectWhere` |
| Weighting | Determine target allocations | `WeighEqually`, `WeighSpecified`, `WeighInvVol` |
| Execution | Implement the desired positions | `Rebalance`, `SetNotional` |

**Sources:** [docs/source/intro.rst:37-46](), [examples/buy_and_hold.py:27-55]()

## Strategy-Backtest-Result Workflow

The complete workflow from strategy definition to result analysis involves three key classes:

```mermaid
sequenceDiagram
    participant User
    participant Data as "Price Data<br/>(DataFrame)"
    participant Strategy as "bt.Strategy"
    participant Backtest as "bt.Backtest"
    participant Result as "bt.Result"
    
    User->>Data: "bt.get('spy,agg', start='2010-01-01')"
    User->>Strategy: "bt.Strategy('s1', [algos])"
    User->>Backtest: "bt.Backtest(strategy, data)"
    User->>Backtest: "bt.run(backtest)"
    Backtest->>Result: "Execute and return Result"
    User->>Result: "res.plot()"
    User->>Result: "res.display()"
    User->>Result: "res.plot_security_weights()"
```

**Key Classes:**
- `bt.Strategy`: Encapsulates trading logic as a list of `Algo` objects
- `bt.Backtest`: Combines a strategy with price data and configuration
- `bt.Result`: Wraps performance statistics and provides visualization methods

**Sources:** [docs/source/intro.rst:15-64]()

## Buy-and-Hold Strategy

A buy-and-hold strategy establishes initial positions and maintains them without rebalancing. This is implemented using a timing algo that runs only on the first date.

### Implementation Pattern

[examples/buy_and_hold.py:27-49]() demonstrates the buy-and-hold pattern:

```python
# Timing: Run on first date only
runMonthlyAlgo = bt.algos.RunMonthly(
    run_on_first_date=True,
    run_on_end_of_period=True
)

# Weighting: Specify fixed allocations
weights = pd.Series([0.6, 0.4, 0.], index=rdf.columns)
weighSpecifiedAlgo = bt.algos.WeighSpecified(**weights)

# Execution: Establish positions
rebalAlgo = bt.algos.Rebalance()

# Strategy: Combine algos
strat = bt.Strategy('monthly', [
    runMonthlyAlgo,
    weighSpecifiedAlgo,
    rebalAlgo
])
```

**Key Components:**
- `RunMonthly(run_on_first_date=True)`: Ensures algos execute on the first trading date
- `WeighSpecified`: Sets target weights to specified values (60% foo, 40% bar, 0% rf)
- `Rebalance`: Executes trades to match target weights

**Sources:** [examples/buy_and_hold.py:27-55]()

## Equal Weight Rebalancing

Equal weight rebalancing periodically resets all positions to equal allocations, automatically rebalancing as asset prices diverge.

### Monthly Equal Weight Strategy

[docs/source/intro.rst:42-45]() shows the canonical equal weight pattern:

```python
s = bt.Strategy('s1', [
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])
```

**Algo Breakdown:**

| Algo | Behavior | Target State Modified |
|------|----------|---------------------|
| `RunMonthly()` | Returns `True` on last trading day of month, `False` otherwise | None |
| `SelectAll()` | Sets `target.temp['selected']` to all securities in universe | `temp['selected']` |
| `WeighEqually()` | Assigns equal weights to all selected securities | `temp['weights']` |
| `Rebalance()` | Calls `target.rebalance()` with weights from `temp['weights']` | Positions updated |

**Execution Logic:**
1. `RunMonthly` returns `False` on most days → chain terminates, no action
2. On month-end: `RunMonthly` returns `True` → continue to `SelectAll`
3. `SelectAll` selects all securities, returns `True` → continue to `WeighEqually`
4. `WeighEqually` sets equal weights, returns `True` → continue to `Rebalance`
5. `Rebalance` executes trades to match target weights

**Sources:** [docs/source/intro.rst:37-57]()

## Timing Variations

Different timing algos enable various rebalancing frequencies without changing selection or weighting logic.

```mermaid
graph TB
    Data["Price Data"]
    
    subgraph "Weekly Strategy"
        W1["RunWeekly()"]
        W2["SelectAll()"]
        W3["WeighEqually()"]
        W4["Rebalance()"]
        W1 --> W2 --> W3 --> W4
    end
    
    subgraph "Monthly Strategy"
        M1["RunMonthly()"]
        M2["SelectAll()"]
        M3["WeighEqually()"]
        M4["Rebalance()"]
        M1 --> M2 --> M3 --> M4
    end
    
    Data --> W1
    Data --> M1
```

### Weekly vs Monthly Comparison

[docs/source/intro.rst:176-184]() demonstrates substituting timing algos:

```python
# Monthly strategy
s1 = bt.Strategy('s1', [
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])

# Weekly strategy - only timing differs
s2 = bt.Strategy('s2', [
    bt.algos.RunWeekly(),
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])
```

**Common Timing Algos:**
- `RunMonthly()`: Last trading day of each month
- `RunWeekly()`: Last trading day of each week
- `RunQuarterly()`: Last trading day of each quarter
- `RunYearly()`: Last trading day of each year
- `RunOnDate()`: Specific dates only
- `RunDaily()`: Every trading day

**Sources:** [docs/source/intro.rst:169-194]()

## Weighting Variations

The weighting algo determines allocation logic while keeping timing and selection unchanged.

### Equal Weight vs Inverse Volatility

[docs/source/intro.rst:176-184]() compares two weighting approaches:

```python
# Equal weight strategy
s1 = bt.Strategy('s1', [
    bt.algos.RunWeekly(),
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),  # Equal allocations
    bt.algos.Rebalance()
])

# Inverse volatility strategy
s2 = bt.Strategy('s2', [
    bt.algos.RunWeekly(),
    bt.algos.SelectAll(),
    bt.algos.WeighInvVol(),   # Risk parity approach
    bt.algos.Rebalance()
])
```

| Weighting Algo | Description | Use Case |
|----------------|-------------|----------|
| `WeighEqually` | Assigns 1/N weight to N securities | Simple diversification |
| `WeighSpecified` | Uses pre-defined weights | Buy-and-hold, custom allocations |
| `WeighInvVol` | Weights inversely proportional to volatility | Risk parity, volatility targeting |

**Sources:** [docs/source/intro.rst:169-194]()

## Running and Analyzing Backtests

### Creating and Executing Backtests

[docs/source/intro.rst:54-56]() shows the standard execution pattern:

```python
# Create backtest
test = bt.Backtest(s, data)

# Run backtest
res = bt.run(test)
```

**Running Multiple Backtests:**
[docs/source/intro.rst:182-184]() demonstrates comparing strategies:

```python
test1 = bt.Backtest(s1, data)
test2 = bt.Backtest(s2, data)

# Run multiple backtests together for comparison
res = bt.run(test1, test2)
```

**Sources:** [docs/source/intro.rst:52-57](), [docs/source/intro.rst:182-186]()

### Result Analysis Methods

The `Result` object provides multiple analysis methods:

| Method | Purpose | Output |
|--------|---------|--------|
| `res.plot()` | Equity curves | Matplotlib figure |
| `res.display()` | Performance statistics | Formatted table |
| `res.plot_histogram()` | Return distribution | Histogram plot |
| `res.plot_security_weights()` | Weight evolution over time | Stacked area chart |
| `res.get_transactions()` | Transaction history | DataFrame |

**Example Usage:**
[docs/source/intro.rst:64-165]() demonstrates standard analysis workflow:

```python
# Equity curve
res.plot()

# Performance statistics
res.display()

# Return distribution
res.plot_histogram()

# Weight evolution
res.plot_security_weights()
```

**Key Statistics Displayed:**
- Total Return, CAGR, Sharpe Ratio, Sortino Ratio
- Maximum Drawdown, Calmar Ratio
- Period returns (MTD, 3M, 6M, YTD, 1Y, etc.)
- Daily/Monthly/Yearly statistics (mean, volatility, skew, kurtosis)
- Drawdown metrics, win percentages

**Sources:** [docs/source/intro.rst:59-165](), [docs/source/intro.rst:186-198]()

## Complete Example Workflow

Combining all elements, a complete basic strategy workflow:

```mermaid
graph TB
    subgraph "1. Data Preparation"
        GetData["bt.get('spy,agg', start='2010-01-01')"]
    end
    
    subgraph "2. Strategy Definition"
        CreateStrategy["bt.Strategy('s1', [algos])"]
        RunMonthly["bt.algos.RunMonthly()"]
        SelectAll["bt.algos.SelectAll()"]
        WeighEqually["bt.algos.WeighEqually()"]
        Rebalance["bt.algos.Rebalance()"]
        
        CreateStrategy --> RunMonthly
        CreateStrategy --> SelectAll
        CreateStrategy --> WeighEqually
        CreateStrategy --> Rebalance
    end
    
    subgraph "3. Backtest Execution"
        CreateBacktest["bt.Backtest(strategy, data)"]
        RunBacktest["bt.run(backtest)"]
    end
    
    subgraph "4. Result Analysis"
        Plot["res.plot()"]
        Display["res.display()"]
        Histogram["res.plot_histogram()"]
        Weights["res.plot_security_weights()"]
    end
    
    GetData --> CreateStrategy
    CreateStrategy --> CreateBacktest
    CreateBacktest --> RunBacktest
    RunBacktest --> Plot
    RunBacktest --> Display
    RunBacktest --> Histogram
    RunBacktest --> Weights
```

**Sources:** [docs/source/intro.rst:1-165](), [examples/buy_and_hold.py:1-70]()

## Summary

Basic strategies in bt follow a consistent pattern:

1. **Fetch data** using `bt.get()` or custom DataFrames
2. **Define strategy** by composing `Algo` objects in logical order
3. **Create backtest** linking strategy to data via `bt.Backtest`
4. **Execute** using `bt.run()` to obtain `Result` object
5. **Analyze** using `Result` methods for statistics and visualization

The modular `Algo` system enables rapid strategy iteration by substituting individual components (timing, selection, weighting) while maintaining the overall structure. This composability is fundamental to bt's design and enables progression from basic strategies to complex hierarchical approaches.

**Sources:** [docs/source/intro.rst:1-261](), [examples/buy_and_hold.py:1-70]()

---

# Page: Momentum and Trend Following

# Momentum and Trend Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples-nb.ipynb](docs/source/examples-nb.ipynb)
- [docs/source/examples-nb.rst](docs/source/examples-nb.rst)
- [examples/ERC.ipynb](examples/ERC.ipynb)
- [examples/PTE.ipynb](examples/PTE.ipynb)
- [examples/buy_and_hold.ipynb](examples/buy_and_hold.ipynb)
- [examples/trend_1.ipynb](examples/trend_1.ipynb)
- [examples/trend_2.ipynb](examples/trend_2.ipynb)

</details>



## Purpose and Scope

This page documents the implementation of momentum and trend-following strategies in the bt framework. It covers components used to select securities based on price momentum, implement trend-following logic using moving averages, and build complete momentum-based trading systems. For information about combining different strategies into a meta-strategy, see [Strategy Combination](#7.2).

## Momentum Strategies Overview

Momentum strategies are based on the empirical observation that securities that have performed well in the recent past tend to continue performing well in the near future (and vice versa for underperforming securities). In bt, momentum strategies can be implemented using the `SelectMomentum` algorithm or by combining more basic algorithmic building blocks.

```mermaid
flowchart TD
    subgraph "Momentum Strategy Implementation"
        Data["Historical Price Data"]
        
        subgraph "Core Momentum Logic"
            StatTR["StatTotalReturn
            Calculate returns over lookback period"]
            SelectN["SelectN
            Choose top N performers"]
            SelectMomentum["SelectMomentum
            Combines StatTotalReturn and SelectN"]
        end
        
        subgraph "Execution Components"
            Timing["Timing Algos
            (RunMonthly, RunQuarterly, etc)"]
            Weighting["Weighting Algos
            (WeighEqually, WeighInvVol, etc)"]
            Rebalance["Rebalance
            Execute portfolio changes"]
        end
        
        Data --> StatTR
        StatTR --> SelectN
        Data --> SelectMomentum
        
        SelectN --> Weighting
        SelectMomentum --> Weighting
        
        Timing --> StatTR
        Timing --> SelectMomentum
        
        Weighting --> Rebalance
    end
```

Sources: [bt/algos.py:650-689](), [bt/algos.py:919-952](), [bt/algos.py:594-647]()

### The SelectMomentum Algorithm

The `SelectMomentum` class is a specialized algo that implements momentum-based security selection. It's an `AlgoStack` that combines two algorithms:

1. `StatTotalReturn` - Calculates total returns over a specified lookback period
2. `SelectN` - Selects the top N securities based on the calculated returns

This creates a complete momentum selection logic in a single algorithm.

```python
# Example usage of SelectMomentum
strategy = bt.Strategy('momentum_strategy', [
    bt.algos.SelectAll(),
    bt.algos.SelectMomentum(n=5, lookback=pd.DateOffset(months=6)),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])
```

The `SelectMomentum` parameters include:
- `n`: Number of securities to select
- `lookback`: Time period to calculate returns over (default is 3 months)
- `lag`: Optional lag period (useful for avoiding look-ahead bias)
- `sort_descending`: Whether to select highest (True) or lowest (False) performers
- `all_or_none`: If True, only selects securities if there are at least n candidates

Sources: [bt/algos.py:650-689]()

## Trend Following Strategies

Trend following strategies aim to capitalize on market trends by following the direction of asset prices. A common implementation involves using moving averages to determine trend direction.

```mermaid
flowchart TD
    subgraph "Trend Strategy Components"
        Data["Historical Price Data"]
        
        subgraph "Signal Generation"
            MA["Moving Averages
            (e.g., 50-day, 200-day)"]
            CrossSignal["Crossover Signals
            e.g., price > MA or fast MA > slow MA"]
            WeighTarget["WeighTarget
            Convert signals to target weights"]
        end
        
        subgraph "Execution"
            Timing["Timing Algos
            (RunDaily, RunWeekly, etc)"]
            Rebalance["Rebalance
            Execute portfolio changes"]
        end
        
        Data --> MA
        MA --> CrossSignal
        CrossSignal --> WeighTarget
        
        Timing --> Rebalance
        WeighTarget --> Rebalance
    end
```

Sources: [docs/source/examples-nb.rst:360-449](), [bt/algos.py:1036-1086]()

### Moving Average Strategies

Moving average strategies involve generating buy/sell signals based on the relationship between price and moving averages or between multiple moving averages of different periods.

Common implementations include:
1. **Price-MA Crossover**: Buy when price crosses above the moving average, sell when it crosses below
2. **MA-MA Crossover**: Buy when a faster moving average (e.g., 50-day) crosses above a slower one (e.g., 200-day)

The bt framework does not have built-in moving average calculation, but it can be easily implemented using pandas' rolling functions. The signals are then converted to target weights using the `WeighTarget` algorithm.

```python
# Example of creating a MA crossover strategy
data = bt.get('spy', start='2010-01-01')
sma50 = data.rolling(50).mean()
sma200 = data.rolling(200).mean()

# Create target weights
tw = sma200.copy()
tw[sma50 > sma200] = 1.0  # Long when fast MA > slow MA
tw[sma50 <= sma200] = -1.0  # Short when fast MA <= slow MA
tw[sma200.isnull()] = 0.0  # No position when data is insufficient

# Create strategy
ma_cross = bt.Strategy('ma_cross', [
    bt.algos.WeighTarget(tw),
    bt.algos.Rebalance()
])
```

Sources: [docs/source/examples-nb.rst:410-424](), [docs/source/examples-nb.rst:452-456]()

## Building Blocks for Momentum and Trend Strategies

Both momentum and trend strategies in bt are built using a combination of algorithmic building blocks that handle different aspects of the strategy logic.

```mermaid
flowchart LR
    subgraph "Algorithm Categories"
        direction TB
        
        subgraph "Selection Algorithms"
            SelectAll["SelectAll()"]
            SelectN["SelectN()"]
            SelectMomentum["SelectMomentum()"]
            SelectWhere["SelectWhere()"]
        end
        
        subgraph "Timing Algorithms"
            RunDaily["RunDaily()"]
            RunWeekly["RunWeekly()"]
            RunMonthly["RunMonthly()"]
            RunQuarterly["RunQuarterly()"]
        end
        
        subgraph "Statistic Calculations"
            StatTotalReturn["StatTotalReturn()"]
            SetStat["SetStat()"]
        end
        
        subgraph "Weighting Algorithms"
            WeighEqually["WeighEqually()"]
            WeighInvVol["WeighInvVol()"]
            WeighTarget["WeighTarget()"]
        end
        
        subgraph "Execution Algorithms"
            Rebalance["Rebalance()"]
        end
    end
```

Sources: [bt/algos.py:16-27](), [bt/algos.py:133-295](), [bt/algos.py:459-647](), [bt/algos.py:919-952](), [bt/algos.py:955-1087](), [bt/algos.py:426-457]()

### Selection Algorithms

The selection phase determines which securities to include in the portfolio. Key selection algorithms for momentum and trend strategies include:

| Algorithm | Description | Typical Usage |
|-----------|-------------|---------------|
| `SelectAll` | Selects all securities in the universe | Starting point for filtering |
| `SelectMomentum` | Selects top N securities based on total return | Core of momentum strategies |
| `SelectN` | Selects top N securities based on any statistic | Used with custom stats |
| `SelectWhere` | Selects securities based on a boolean condition | Used for trend signals |

Sources: [bt/algos.py:459-522](), [bt/algos.py:650-689](), [bt/algos.py:594-647](), [bt/algos.py:692-748]()

### Timing Algorithms

Timing algorithms control when the strategy executes its logic:

| Algorithm | Description | Typical Usage |
|-----------|-------------|---------------|
| `RunDaily` | Runs strategy logic each day | High-frequency strategies |
| `RunWeekly` | Runs strategy logic weekly | Medium-frequency strategies |
| `RunMonthly` | Runs strategy logic monthly | Common for momentum strategies |
| `RunQuarterly` | Runs strategy logic quarterly | Lower-frequency strategies |

Sources: [bt/algos.py:133-295]()

### Statistic Calculation

These algorithms calculate metrics used for security selection:

| Algorithm | Description | Typical Usage |
|-----------|-------------|---------------|
| `StatTotalReturn` | Calculates total return over a lookback period | Key component in momentum strategies |
| `SetStat` | Sets any pre-calculated statistic for selection | Used with custom metrics |

Sources: [bt/algos.py:882-952]()

### Weighting Algorithms

After selection, weighting algorithms determine capital allocation:

| Algorithm | Description | Typical Usage |
|-----------|-------------|---------------|
| `WeighEqually` | Assigns equal weight to each selected security | Simple momentum portfolios |
| `WeighInvVol` | Assigns weights inversely proportional to volatility | Risk-adjusted momentum |
| `WeighTarget` | Sets weights based on pre-calculated targets | Trend following strategies |

Sources: [bt/algos.py:955-1129]()

## Example Implementations

### Basic Momentum Strategy

Here's how to implement a basic momentum strategy that selects the top 5 performers over the past 6 months and rebalances monthly:

```python
strategy = bt.Strategy('momentum', [
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.SelectMomentum(n=5, lookback=pd.DateOffset(months=6)),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])
```

This strategy:
1. Runs at the start of each month
2. Considers all securities in the universe
3. Selects the 5 with the highest 6-month return
4. Assigns equal weight to each selected security
5. Rebalances the portfolio to match target weights

Sources: [bt/algos.py:650-689](), [bt/algos.py:233-252]()

### SMA Crossover Trend Strategy

A simple moving average crossover strategy can be implemented as follows:

```python
# Calculate signals
data = bt.get('spy', start='2010-01-01')
sma50 = data.rolling(50).mean()
sma200 = data.rolling(200).mean()

# Define target weights
tw = sma200.copy()
tw[sma50 > sma200] = 1.0  # Long when 50-day > 200-day
tw[sma50 <= sma200] = -1.0  # Short when 50-day <= 200-day
tw[sma200.isnull()] = 0.0  # No position when insufficient data

# Create strategy
strategy = bt.Strategy('sma_cross', [
    bt.algos.WeighTarget(tw),
    bt.algos.Rebalance()
])
```

This strategy:
1. Calculates 50-day and 200-day simple moving averages
2. Goes long when the 50-day SMA is above the 200-day SMA
3. Goes short when the 50-day SMA is below the 200-day SMA
4. Rebalances to match these target positions

Sources: [docs/source/examples-nb.rst:410-424](), [docs/source/examples-nb.rst:452-456]()

### Combined Momentum-Trend Strategy

Momentum and trend strategies can be combined by using them as sub-strategies in a parent strategy:

```python
# Create momentum sub-strategy
momentum = bt.Strategy('momentum', [
    bt.algos.RunMonthly(),
    bt.algos.SelectAll(),
    bt.algos.SelectMomentum(n=5, lookback=pd.DateOffset(months=6)),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
])

# Create trend sub-strategy (assuming tw is defined as above)
trend = bt.Strategy('trend', [
    bt.algos.WeighTarget(tw),
    bt.algos.Rebalance()
])

# Create parent strategy that allocates to both sub-strategies
master = bt.Strategy('master', [
    bt.algos.RunQuarterly(),
    bt.algos.SelectAll(),
    bt.algos.WeighEqually(),
    bt.algos.Rebalance()
], [momentum, trend])
```

This combined strategy:
1. Allocates capital equally between the momentum and trend strategies
2. Rebalances this allocation quarterly
3. Each sub-strategy manages its portion of capital according to its own logic

For more details on combining strategies, see [Strategy Combination](#7.2).

Sources: [docs/source/examples-nb.rst:574-593]()

## Performance Considerations

When implementing momentum and trend strategies, consider the following performance aspects:

1. **Lookback Period**: For momentum strategies, the optimal lookback period varies by asset class. Typical values range from 1 to 12 months.

2. **Rebalancing Frequency**: More frequent rebalancing may capture trends better but incurs higher transaction costs.

3. **Universe Selection**: Momentum typically works better in broader universes where there are more opportunities to select from.

4. **Risk Management**: Both momentum and trend strategies can experience significant drawdowns during market regime changes. Consider adding risk management algorithms.

Sources: [bt/algos.py:650-689](), [bt/algos.py:919-952](), [bt/algos.py:133-295]()

## Summary

The bt framework provides flexible tools to implement momentum and trend strategies through its modular architecture. By combining selection, timing, weighting, and execution algorithms, you can create sophisticated strategies that capture market momentum and follow price trends.

---

# Page: Risk-Based Strategies

# Risk-Based Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ERC.ipynb](examples/ERC.ipynb)
- [examples/PTE.ipynb](examples/PTE.ipynb)
- [examples/buy_and_hold.ipynb](examples/buy_and_hold.ipynb)
- [examples/trend_1.ipynb](examples/trend_1.ipynb)
- [examples/trend_2.ipynb](examples/trend_2.ipynb)

</details>



This page demonstrates example strategies that use risk-based weighting approaches. These strategies allocate capital based on risk characteristics (volatility, covariance, expected returns) rather than simple equal weighting or market capitalization. For information about the underlying weighting algorithms, see [Weighting Strategies](#4.4). For risk tracking and hedging in fixed income portfolios, see [Risk Tracking and Hedging](#6.3).

## Overview

Risk-based strategies aim to construct portfolios that optimize risk-adjusted returns by explicitly considering the statistical properties of asset returns. The bt framework provides three primary risk-based weighting algorithms:

| Algorithm | Purpose | Key Characteristic |
|-----------|---------|-------------------|
| `WeighInvVol` | Inverse volatility weighting | Allocates inversely proportional to volatility |
| `WeighERC` | Equal risk contribution | Equalizes risk contribution across assets |
| `WeighMeanVar` | Mean-variance optimization | Optimizes for maximum Sharpe ratio |

These algorithms are typically combined with timing and selection algos to create complete strategies. The general pattern follows:

```mermaid
graph TD
    RunPeriodic["RunMonthly/RunWeekly<br/>(Flow Control)"]
    SelectAssets["SelectAll/SelectN<br/>(Asset Selection)"]
    RiskWeighting["WeighInvVol/WeighERC/WeighMeanVar<br/>(Risk-Based Weighting)"]
    Rebalance["Rebalance<br/>(Execution)"]
    
    RunPeriodic --> SelectAssets
    SelectAssets --> RiskWeighting
    RiskWeighting --> Rebalance
    
    style RunPeriodic fill:#f9f9f9
    style SelectAssets fill:#f9f9f9
    style RiskWeighting fill:#e8f4f8
    style Rebalance fill:#f9f9f9
```

Sources: High-level architecture diagrams (Diagram 1, Diagram 2)

## Inverse Volatility Weighting

Inverse volatility weighting allocates more capital to less volatile assets, effectively creating a risk-balanced portfolio without requiring covariance estimates.

### Concept

The `WeighInvVol` algo weights each asset inversely proportional to its historical volatility:

$$w_i = \frac{1/\sigma_i}{\sum_{j=1}^{n} 1/\sigma_j}$$

Where $\sigma_i$ is the standard deviation of returns for asset $i$.

### Example Strategy Construction

```mermaid
graph LR
    subgraph "Monthly Inverse Volatility Strategy"
        A["RunMonthly"] --> B["SelectAll"]
        B --> C["WeighInvVol<br/>lookback=126"]
        C --> D["Rebalance"]
    end
```

**Typical Algo Stack:**

1. **`RunMonthly()`** - Execute on first trading day of month
2. **`SelectAll()`** or **`SelectN()`** - Choose asset universe
3. **`WeighInvVol(lookback=126)`** - Calculate inverse volatility weights using 6 months of data
4. **`Rebalance()`** - Execute trades to achieve target weights

**Key Parameters:**
- `lookback`: Number of periods for volatility calculation (default: 252 for daily data)
- Longer lookbacks smooth volatility estimates but respond more slowly to regime changes
- Shorter lookbacks are more responsive but potentially noisier

Sources: [bt/algos.py]() (WeighInvVol implementation), High-level architecture diagrams

## Equal Risk Contribution (ERC)

Equal Risk Contribution creates portfolios where each asset contributes equally to total portfolio risk, considering correlations between assets.

### Concept

ERC solves for weights such that each asset's marginal contribution to portfolio risk is equal:

$$w_i \times (\Sigma w)_i = \frac{1}{n} \times w^T \Sigma w$$

Where $\Sigma$ is the covariance matrix and $n$ is the number of assets. This requires numerical optimization as there is no closed-form solution.

### Example Strategy Construction

```mermaid
graph LR
    subgraph "Quarterly ERC Strategy"
        A["RunQuarterly"] --> B["SelectAll"]
        B --> C["WeighERC<br/>lookback=252<br/>initial_weights=None"]
        C --> D["Rebalance"]
    end
```

**Typical Algo Stack:**

1. **`RunQuarterly()`** - Execute quarterly to manage computation cost
2. **`SelectAll()`** - Select universe
3. **`WeighERC(lookback=252, initial_weights=None)`** - Calculate ERC weights
4. **`Rebalance()`** - Execute trades

**Key Parameters:**
- `lookback`: Historical period for covariance estimation
- `initial_weights`: Starting point for optimization (None defaults to equal weights)
- ERC is computationally intensive; longer rebalance periods are typical

**Advantages:**
- Better diversification than inverse volatility when correlations vary significantly
- Theoretically sound risk balancing

**Considerations:**
- Requires stable covariance estimates (longer lookback periods recommended)
- Computationally expensive for large universes
- May concentrate in low-volatility, high-correlation clusters

Sources: [bt/algos.py]() (WeighERC implementation), High-level architecture diagrams

## Mean-Variance Optimization

Mean-variance optimization constructs portfolios that maximize expected return per unit of risk (Sharpe ratio).

### Concept

`WeighMeanVar` solves the optimization problem:

$$\max_{w} \frac{w^T \mu - r_f}{\sqrt{w^T \Sigma w}}$$

Subject to constraints (long-only, leverage limits, etc.), where $\mu$ is the vector of expected returns and $r_f$ is the risk-free rate.

### Example Strategy Construction

```mermaid
graph LR
    subgraph "Mean-Variance Strategy"
        A["RunMonthly"] --> B["SelectAll"]
        B --> C["StatTotalReturn<br/>lookback=252"]
        C --> D["WeighMeanVar<br/>lookback=252<br/>bounds=(0.0, 1.0)"]
        D --> E["LimitWeights<br/>limit=0.20"]
        E --> F["Rebalance"]
    end
```

**Typical Algo Stack:**

1. **`RunMonthly()`** - Monthly rebalancing
2. **`SelectAll()`** - Define universe
3. **`StatTotalReturn(lookback=252)`** - Calculate expected returns
4. **`WeighMeanVar(lookback=252, bounds=(0.0, 1.0))`** - Optimize weights
5. **`LimitWeights(limit=0.20)`** - Cap maximum position size
6. **`Rebalance()`** - Execute trades

**Key Parameters:**
- `lookback`: Period for estimating returns and covariance
- `bounds`: Position size limits (e.g., (0.0, 1.0) for long-only, (-1.0, 1.0) for long-short)
- `covar_method`: Covariance estimation method
- `rf`: Risk-free rate for Sharpe calculation

**Practical Considerations:**
- Historical returns are poor predictors of future returns
- Often combined with alternative return forecasts
- Highly sensitive to input estimates ("error maximization")
- Weight constraints critical to prevent extreme concentrations

Sources: [bt/algos.py]() (WeighMeanVar implementation), [examples/PTE.ipynb]() (related optimization example)

## Strategy Comparison

The following table summarizes key differences between the three approaches:

| Characteristic | Inverse Volatility | ERC | Mean-Variance |
|----------------|-------------------|-----|---------------|
| **Inputs Required** | Volatility only | Covariance matrix | Returns + Covariance |
| **Computational Cost** | Low | Medium | High |
| **Return Forecasts** | Not used | Not used | Required |
| **Correlation Sensitivity** | None | High | High |
| **Typical Rebalance Frequency** | Monthly | Quarterly | Monthly/Quarterly |
| **Concentration Risk** | Low | Medium | High (without constraints) |
| **Best Use Case** | Simple risk parity | Correlation-aware parity | Tactical allocation |

Sources: General framework understanding

## Weight Adjustment

Risk-based strategies often require additional weight adjustment algos to meet portfolio constraints:

```mermaid
graph TD
    WeightCalc["Risk-Based Weighting<br/>(WeighInvVol/ERC/MeanVar)"]
    LimitWeights["LimitWeights<br/>(Cap individual positions)"]
    LimitDeltas["LimitDeltas<br/>(Control turnover)"]
    TargetVol["TargetVol<br/>(Scale to target volatility)"]
    Rebalance["Rebalance"]
    
    WeightCalc --> LimitWeights
    LimitWeights --> LimitDeltas
    LimitDeltas --> TargetVol
    TargetVol --> Rebalance
```

**Common adjustment patterns:**

1. **Position Limits** - `LimitWeights(limit=0.20)` prevents over-concentration
2. **Turnover Control** - `LimitDeltas(limit=0.10)` reduces transaction costs
3. **Volatility Targeting** - `TargetVol(target_vol=0.10)` scales portfolio to desired risk level
4. **Combined Approach** - Chain multiple adjustments for comprehensive control

Sources: [Weighting Strategies](#4.4), [Weight Adjustment](#4.5), [bt/algos.py]()

## Implementation Flow

The complete data and execution flow for a risk-based strategy:

```mermaid
sequenceDiagram
    participant Data as "Price Data<br/>(DataFrame)"
    participant Strategy as "bt.Strategy"
    participant TimingAlgo as "RunMonthly"
    participant SelectAlgo as "SelectAll"
    participant WeightAlgo as "WeighERC"
    participant AdjustAlgo as "LimitWeights"
    participant ExecAlgo as "Rebalance"
    
    Data->>Strategy: Historical prices
    Strategy->>TimingAlgo: Should run?
    TimingAlgo-->>Strategy: True
    Strategy->>SelectAlgo: Select assets
    SelectAlgo-->>Strategy: temp['selected']
    Strategy->>WeightAlgo: Calculate weights
    Note over WeightAlgo: Estimates covariance<br/>Solves optimization
    WeightAlgo-->>Strategy: temp['weights']
    Strategy->>AdjustAlgo: Adjust weights
    AdjustAlgo-->>Strategy: temp['weights'] (adjusted)
    Strategy->>ExecAlgo: Execute trades
    ExecAlgo->>Strategy: Update positions
```

**Key Data Structures:**

- **`target.temp`** - Transient dictionary cleared each run
  - `temp['selected']` - List of selected securities
  - `temp['weights']` - Dictionary of target weights
  - `temp['stat']` - Statistical calculations (returns, volatility)

- **`target.universe`** - Historical price data view

- **Historical Data Requirements:**
  - Minimum lookback period (e.g., 252 days for annual volatility)
  - Clean data without gaps for covariance estimation
  - Sufficient history for all selected securities

Sources: High-level architecture diagrams (Diagram 2, Diagram 3), [Strategy Classes](#3.2)

## Practical Example Pattern

A complete minimal example structure for an ERC strategy:

```python
# Pseudo-code pattern (not executable)

# 1. Load data
data = bt.get('spy,agg,gld,vwo', start='2010-01-01')

# 2. Define strategy
erc_strategy = bt.Strategy(
    'ERC_Strategy',
    [
        bt.algos.RunQuarterly(),           # Timing
        bt.algos.SelectAll(),              # Selection
        bt.algos.WeighERC(lookback=252),   # Risk-based weighting
        bt.algos.LimitWeights(0.40),       # Position limits
        bt.algos.Rebalance()               # Execution
    ]
)

# 3. Create and run backtest
test = bt.Backtest(erc_strategy, data)
result = bt.run(test)

# 4. Analyze results
result.plot()
result.display()
```

Sources: [examples/trend_1.ipynb](), [examples/buy_and_hold.ipynb]() (general pattern), [Backtesting Engine](#5)

## Performance Considerations

When implementing risk-based strategies, consider:

| Factor | Impact | Mitigation |
|--------|--------|------------|
| **Lookback Period** | Shorter = responsive but noisy | Use 252+ days for stable estimates |
| **Rebalance Frequency** | Higher frequency = higher costs | Match to strategy alpha decay |
| **Universe Size** | Large universes slow ERC/MeanVar | Limit to 20-50 assets or use sparse methods |
| **Estimation Error** | Poor estimates = poor portfolios | Use robust covariance estimators |
| **Transaction Costs** | Optimization ignores costs | Add `LimitDeltas` to control turnover |

Sources: General best practices

## Related Topics

- **[Weighting Strategies](#4.4)** - Detailed documentation of weighting algorithms
- **[Weight Adjustment](#4.5)** - Position limits and volatility targeting
- **[Basic Strategies](#8.1)** - Simpler equal-weight approaches
- **[Momentum and Trend Following](#8.2)** - Return-based selection combined with risk weighting
- **[Risk Tracking and Hedging](#6.3)** - Fixed income risk management

Sources: Table of contents

---

# Page: Strategy Combination

# Strategy Combination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/favicon.ico](docs/source/_static/favicon.ico)
- [docs/source/_static/logo.png](docs/source/_static/logo.png)
- [docs/source/examples-nb.ipynb](docs/source/examples-nb.ipynb)
- [docs/source/examples-nb.rst](docs/source/examples-nb.rst)
- [examples/Strategy_Combination.ipynb](examples/Strategy_Combination.ipynb)

</details>



## Purpose and Scope

This document explains how to combine multiple trading strategies into a single meta-strategy within the bt framework. The bt framework's flexible architecture allows for creating complex, hierarchical trading strategies by nesting strategies within other strategies, enabling sophisticated portfolio management at multiple levels.

For information about specific trading strategy types, see [Momentum and Trend Strategies](#7.1).

Sources: [docs/source/examples-nb.rst:472-620]()

## Strategy Tree Structure

In bt, strategies are organized in a hierarchical tree structure where a parent strategy can allocate capital to both individual securities and other strategies. This provides a powerful and flexible way to build complex investment portfolios.

### Strategy Tree Diagram

```mermaid
graph TD
    MS["MasterStrategy"] --> SS1["SubStrategy1"]
    MS --> SS2["SubStrategy2"]
    MS --> SA["SecurityA"]
    SS1 --> SB["SecurityB"]
    SS1 --> SC["SecurityC"]
    SS2 --> SS3["NestedStrategy"]
    SS2 --> SD["SecurityD"]
    SS3 --> SE["SecurityE"]
```

When a strategy has other strategies as children, the parent strategy allocates capital to these children based on its allocation algorithms. Each child strategy then handles its own internal logic and capital allocation to its children.

Sources: [docs/source/examples-nb.rst:472-484]()

## Methods of Strategy Combination

The bt framework provides two approaches to combining strategies:

### Method 1: Manual Combination Using Synthetic Securities

The first approach involves:

1. Creating and running each sub-strategy independently
2. Extracting the equity curves (performance) of each sub-strategy
3. Using these equity curves as "synthetic securities" in a parent strategy
4. Running the parent strategy, allocating capital to these synthetic securities

This method is more involved but gives you explicit control over the process.

Example code for this approach:

```python
# Create and run sub-strategies
t1 = ma_cross('aapl', name='aapl_ma_cross')
t2 = ma_cross('msft', name='msft_ma_cross')
res = bt.run(t1, t2)

# Extract equity curves to create synthetic securities
data = bt.merge(res['aapl_ma_cross'].prices, res['msft_ma_cross'].prices)

# Create a parent strategy using these synthetic securities
s = bt.Strategy('s', [bt.algos.SelectAll(),
                      bt.algos.WeighInvVol(),
                      bt.algos.Rebalance()])
t = bt.Backtest(s, data)
res = bt.run(t)
```

Sources: [docs/source/examples-nb.rst:484-534](), [docs/source/examples-nb.rst:551-554]()

### Method 2: Built-in Strategy Combination

The bt framework provides built-in functionality for dealing with strategies of strategies:

1. Create your sub-strategies
2. Pass these strategies as children to the parent strategy (as the third argument)
3. The framework automatically creates internal "paper trade" versions of each child strategy
4. The parent strategy uses the returns from these paper trades to determine allocations

This approach is simpler and more elegant:

```python
# Create sub-strategies
t1 = ma_cross('aapl', name='aapl_ma_cross')
t2 = ma_cross('msft', name='msft_ma_cross')

# Extract data for the parent strategy
data = bt.merge(t1.data, t2.data)

# Create parent strategy with child strategies
s = bt.Strategy('s', [bt.algos.SelectAll(),
                      bt.algos.WeighInvVol(),
                      bt.algos.Rebalance()],
                [t1.strategy, t2.strategy])  # Pass child strategies here

# Run the combined strategy
t = bt.Backtest(s, data)
res = bt.run(t)
```

Sources: [docs/source/examples-nb.rst:554-594]()

## How Strategy Combination Works Internally

### Strategy Combination Execution Flow

```mermaid
sequenceDiagram
    participant Backtest as Backtest Engine
    participant Parent as Parent Strategy
    participant Child1 as Child Strategy 1
    participant Child2 as Child Strategy 2
    
    Backtest->>Parent: update(date)
    Parent->>Child1: update(date)
    Parent->>Child2: update(date)
    Child1-->>Parent: Return updated state
    Child2-->>Parent: Return updated state
    
    Backtest->>Parent: run()
    Parent->>Parent: Execute algos
    Parent->>Child1: Allocate capital
    Parent->>Child2: Allocate capital
    
    Child1->>Child1: Execute internal logic
    Child2->>Child2: Execute internal logic
    
    Child1-->>Parent: Updated prices/returns
    Child2-->>Parent: Updated prices/returns
    Parent-->>Backtest: Updated portfolio state
```

When using the built-in strategy combination method, bt creates an internal "paper trade" version of each child strategy. As explained in the documentation:

> Basically, when a strategy is a child of another strategy, it will create a "paper trade" version of itself internally. As we run our strategy, it will run its internal "paper version" and use the returns from that strategy to populate the **price** property.

This mechanism works as follows:

1. The backtest engine passes the current date to the parent strategy
2. The parent strategy passes the date to each child strategy
3. Child strategies update their internal state based on the date
4. The parent strategy runs its algorithms to determine capital allocation
5. Each child strategy then runs its own algorithms with its allocated capital
6. The child strategies' returns are used to update the parent strategy's state

This allows for seamless nesting of strategies to any depth.

Sources: [docs/source/examples-nb.rst:554-572]()

## Implementation Details

When creating strategies that will be children of other strategies, it's important to properly specify the children argument:

```python
def ma_cross(ticker, start='2010-01-01', 
             short_ma=50, long_ma=200, name='ma_cross'):
    # Calculate target weights
    # ...
    
    # The third argument specifies the children to make sure the strategy
    # has the proper universe. This is necessary in strategies of strategies
    s = bt.Strategy(name, [WeighTarget(tw), bt.algos.Rebalance()], [ticker])
    
    return bt.Backtest(s, data)
```

This ensures that the strategy has the proper universe of securities to operate on.

Sources: [docs/source/examples-nb.rst:488-507]()

## Benefits of Strategy Combination

Strategy combination in bt offers several key benefits:

| Benefit | Description |
|---------|-------------|
| **Modularity** | Build complex portfolios from simple, reusable strategy components |
| **Hierarchical allocation** | Manage capital allocation at multiple levels |
| **Risk management** | Apply different risk controls at each level of the hierarchy |
| **Strategy isolation** | Test and optimize sub-strategies independently |
| **Code reuse** | Leverage existing strategies in more complex portfolios |
| **Transparency** | Easily analyze performance attribution across strategy components |

Sources: [docs/source/examples-nb.rst:554-619]()

## Code Structure for Combined Strategies

### Strategy Tree Implementation

```mermaid
graph TD
    subgraph "Strategy Combination Architecture"
        Strategy["Strategy Class"] --> BacktestObj["Backtest Object"]
        Strategy --> Children["Children Array"]
        Children --> ChildStrat1["Child Strategy 1"]
        Children --> ChildStrat2["Child Strategy 2"]
        Strategy --> AlgoStack["AlgoStack"]
        AlgoStack --> Algo1["Selection Algo"]
        AlgoStack --> Algo2["Weighting Algo"]
        AlgoStack --> Algo3["Rebalance Algo"]
    end
```

The above diagram shows how strategies are structured in code. When creating a parent strategy that combines multiple child strategies:

1. The `Strategy` class takes an array of algorithms and an array of children
2. Children can be either strategies or securities
3. The `AlgoStack` determines how capital is allocated among children
4. The `Backtest` object connects the strategy to the data

Sources: [docs/source/examples-nb.rst:572-594]()

## Complete Example

Let's look at a complete example of combining moving average crossover strategies for different securities:

```python
# Helper function to create a MA cross strategy for a given ticker
def ma_cross(ticker, start='2010-01-01', 
             short_ma=50, long_ma=200, name='ma_cross'):
    # Download data and calculate moving averages
    data = bt.get(ticker, start=start)
    short_sma = data.rolling(short_ma).mean()
    long_sma = data.rolling(long_ma).mean()

    # Set target weights based on crossover
    tw = long_sma.copy()
    tw[short_sma > long_sma] = 1.0
    tw[short_sma <= long_sma] = -1.0    
    tw[long_sma.isnull()] = 0.0
    
    # Create strategy with the ticker as a child
    s = bt.Strategy(name, [WeighTarget(tw), bt.algos.Rebalance()], [ticker])
    return bt.Backtest(s, data)

# Create individual strategies
t1 = ma_cross('aapl', name='aapl_ma_cross')
t2 = ma_cross('msft', name='msft_ma_cross')

# Get data for the parent strategy
data = bt.merge(t1.data, t2.data)

# Create parent strategy that allocates to child strategies
s = bt.Strategy('s', [bt.algos.SelectAll(),
                      bt.algos.WeighInvVol(),
                      bt.algos.Rebalance()],
                [t1.strategy, t2.strategy])

# Create and run the backtest
t = bt.Backtest(s, data)
res = bt.run(t)

# Plot the results
res.plot()
res.plot_weights()
```

This example creates two moving average crossover strategies for different stocks, then combines them into a parent strategy that weights them based on inverse volatility.

Sources: [docs/source/examples-nb.rst:489-613]()

## Related Information

- For details on the fundamental architecture of bt, see [Core Architecture](#3)
- For information on the base Strategy class, see [Strategy Classes](#3.2)
- For details on the algo building blocks used in strategies, see [Algorithms](#4)
- For guidance on analyzing and visualizing backtest results, see [Results Analysis](#5.2)

Sources: [docs/source/examples-nb.rst:472-620]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/regression.yml](.github/workflows/regression.yml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of the development and contribution process for bt. It covers initial setup, contribution guidelines, and project organization. For detailed information on specific aspects of development, see the subpages:

- **Page 9.1**: Development Workflow - Makefile targets, code quality tools, and local development process
- **Page 9.2**: Testing and CI/CD - Test framework, GitHub Actions workflows, and continuous integration
- **Page 9.3**: Building and Distribution - Cython compilation, wheel creation, and PyPI deployment

## Quick Start for Contributors

```bash
# Clone the repository
git clone https://github.com/pmorissette/bt.git
cd bt

# Install in development mode with all dependencies
make develop

# Run linting and tests
make lint
make test

# Build Cython extensions for local development
make build_dev
```

Sources: [Makefile:7-8](), [Makefile:13-15](), [Makefile:10-11](), [Makefile:46-47]()

## Development Environment Setup

### Prerequisites

The bt project requires the following for development:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.9 - 3.13 | Core runtime |
| Git | Any recent version | Source control |
| C compiler | Platform-specific | Cython compilation |
| pip | Latest | Package installation |

Sources: [.github/workflows/deploy.yml:18-23]()

### Installation Process

The `make develop` command executes `pip install -e .[dev]`, which:

1. Installs bt in editable mode (`-e` flag)
2. Installs all development dependencies defined in `setup.py` under the `[dev]` extra
3. Includes testing tools (pytest, pytest-cov), linting tools (ruff), build tools (cython, wheel, twine), and documentation tools (sphinx, matplotlib, jupyter)

```bash
make develop
```

This installs the package in development mode, allowing you to modify code without reinstalling.

Sources: [Makefile:7-8]()

### Building Cython Extensions

The bt.core module can be compiled with Cython for performance optimization. For local development:

```bash
make build_dev
```

This executes `python setup.py build_ext --inplace`, compiling `bt/core.py` to a platform-specific extension module (`.so` on Unix, `.pyd` on Windows).

Sources: [Makefile:46-47]()

#### Development Environment Flow

```mermaid
flowchart TD
    Clone["git clone"] --> Develop["make develop"]
    Develop --> InstallEditable["pip install -e .[dev]"]
    InstallEditable --> DevDeps["Install dev dependencies:<br/>pytest, ruff, cython, sphinx"]
    DevDeps --> BuildExt["make build_dev<br/>(optional)"]
    BuildExt --> Compile["python setup.py build_ext --inplace"]
    Compile --> Ready["Development environment ready"]
    
    InstallEditable -.-> SkipBuild["Skip Cython build<br/>for pure Python mode"]
    SkipBuild --> Ready
```

Sources: [Makefile:7-8](), [Makefile:46-47]()

## Development Workflow Overview

The bt project provides Makefile targets for common development tasks. For detailed workflow information, see **Page 9.1: Development Workflow**.

### Common Makefile Targets

| Target | Command | Purpose |
|--------|---------|---------|
| `develop` | `pip install -e .[dev]` | Install in development mode |
| `lint` | `ruff check` + `ruff format --check` | Check code style |
| `fix` | `ruff check --fix` + `ruff format` | Auto-fix style issues |
| `test` | `pytest` with coverage | Run test suite |
| `build_dev` | `python setup.py build_ext --inplace` | Build Cython extensions |
| `dist` | `python setup.py sdist` | Build source distribution |
| `clean` | Remove build artifacts | Clean workspace |
| `docs` | `make -C docs/ html` | Build documentation |
| `upload` | `twine upload dist/*` | Upload to PyPI |

Sources: [Makefile:1-61]()

### Typical Development Cycle

```mermaid
flowchart LR
    Edit["Edit source files"] --> Lint["make lint"]
    Lint --> Fix["make fix<br/>(if needed)"]
    Fix --> Test["make test"]
    Test --> Commit["git commit"]
    Commit --> Push["git push"]
    Push --> PR["Create PR"]
```

Sources: [Makefile:10-19]()

## Testing and CI/CD Overview

The bt project uses pytest for testing and GitHub Actions for continuous integration. For detailed information, see **Page 9.2: Testing and CI/CD**.

### Testing Locally

The `make test` target runs the full test suite with coverage reporting:

```bash
make test
```

This executes `pytest -vvv tests --cov=bt --junitxml=python_junit.xml --cov-report=xml --cov-branch --cov-report term`, producing coverage reports and JUnit XML for CI integration.

Sources: [Makefile:10-11]()

### CI/CD Workflows

The project uses three GitHub Actions workflows:

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `build.yml` | Push to master, PRs | Fast feedback: lint, test, build wheels (Python 3.11, 3 OS) |
| `regression.yml` | Push to master, PRs | Version compatibility testing (pandas/numpy matrix) |
| `deploy.yml` | Tag push (`v*`) | Build 15 platform-specific wheels + sdist for release |

Sources: [.github/workflows/build.yml:1-60](), [.github/workflows/regression.yml:1-49](), [.github/workflows/deploy.yml:1-160]()

#### CI Pipeline Flow

```mermaid
flowchart TD
    Trigger["Push/PR"] --> BuildWorkflow["build.yml"]
    BuildWorkflow --> Checkout["actions/checkout@v6"]
    Checkout --> SetupPython["actions/setup-python@v6"]
    SetupPython --> MakeDevelop["make develop"]
    MakeDevelop --> MakeLint["make lint"]
    MakeLint --> MakeTest["make test"]
    MakeTest --> MakeDist["make dist"]
    MakeDist --> Cibuildwheel["cibuildwheel<br/>cp311-*"]
    Cibuildwheel --> TwineCheck["twine check dist/*"]
    TwineCheck --> Upload["Upload artifacts"]
```

Sources: [.github/workflows/build.yml:22-59]()

## Building and Distribution Overview

The bt project uses `cibuildwheel` to build platform-specific wheels and supports Cython compilation for performance. For detailed information, see **Page 9.3: Building and Distribution**.

### Build System Configuration

The build system is configured in `pyproject.toml`:

```toml
[build-system]
requires = ["setuptools", "wheel", "cython>=0.29.25"]
```

Sources: [pyproject.toml:1-2]()

### Distribution Targets

The deployment workflow builds:

- **15 binary wheels**: Python 3.9-3.13 × (Linux-x86_64, macOS-x86_64, macOS-arm64, Windows-amd64)
- **1 source distribution**: Pure Python fallback

Sources: [.github/workflows/deploy.yml:10-108]()

### Local Building

```bash
# Build source distribution
make dist

# Clean build artifacts
make clean
```

Sources: [Makefile:21-23](), [Makefile:49-54]()

## Documentation

Documentation is built using Sphinx and can be generated locally or published to GitHub Pages.

### Documentation Commands

| Command | Purpose |
|---------|---------|
| `make docs` | Build HTML documentation in `docs/build/html/` |
| `make serve` | Serve documentation on `http://localhost:9087` |
| `make notebooks` | Launch Jupyter for editing example notebooks |
| `make pages` | Build and push documentation to `gh-pages` branch |

The `pages` target clones the `gh-pages` branch to `/tmp/docs/bt`, copies built HTML, commits, and pushes automatically.

Sources: [Makefile:28-44](), [Makefile:59-61]()

#### Documentation Build Process

```mermaid
flowchart LR
    Source["docs/source/"] --> SphinxBuild["make -C docs/ html"]
    SphinxBuild --> HTML["docs/build/html/"]
    HTML --> Serve["make serve<br/>http://localhost:9087"]
    HTML --> Pages["make pages"]
    Pages --> Clone["git clone -b gh-pages"]
    Clone --> Copy["cp -r docs/build/html/*"]
    Copy --> Commit["git commit + push"]
    Commit --> GHPages["GitHub Pages"]
```

Sources: [Makefile:28-40]()

## Project Structure

The bt repository follows a standard Python package structure:

```
bt/
├── .github/
│   ├── workflows/
│   │   ├── build.yml          # CI: lint, test, build
│   │   ├── deploy.yml         # CD: multi-platform wheels
│   │   └── regression.yml     # Version compatibility tests
│   └── dependabot.yml         # Automated dependency updates
├── bt/
│   ├── __init__.py            # Public API exports
│   ├── core.py                # Node, Strategy, Security (Cython-optimizable)
│   ├── algos.py               # Algo library
│   └── backtest.py            # Backtest execution engine
├── tests/                     # pytest test suite
├── docs/                      # Sphinx documentation
├── examples/                  # Jupyter notebook examples
├── Makefile                   # Development orchestration
├── setup.py                   # Package metadata
└── pyproject.toml             # Build system + tool config
```

Sources: [Makefile:1-61](), [.github/workflows/build.yml:1](), [.github/workflows/deploy.yml:1](), [.github/workflows/regression.yml:1](), [pyproject.toml:1-8]()

#### Repository Component Mapping

```mermaid
graph TB
    subgraph "Source Code"
        BtCore["bt/core.py<br/>Node, StrategyBase, SecurityBase"]
        BtAlgos["bt/algos.py<br/>Algo classes"]
        BtBacktest["bt/backtest.py<br/>Backtest, Result, run()"]
    end
    
    subgraph "Build System"
        SetupPy["setup.py<br/>Package metadata"]
        PyProject["pyproject.toml<br/>Build requirements"]
        Makefile["Makefile<br/>Development commands"]
    end
    
    subgraph "CI/CD Infrastructure"
        BuildYml[".github/workflows/build.yml<br/>Fast feedback loop"]
        DeployYml[".github/workflows/deploy.yml<br/>Release pipeline"]
        RegressionYml[".github/workflows/regression.yml<br/>Compatibility matrix"]
    end
    
    subgraph "Quality Assurance"
        Tests["tests/<br/>pytest suite"]
        Ruff["ruff<br/>(via pyproject.toml)"]
    end
    
    BtCore -.-> SetupPy
    PyProject --> BtCore
    Makefile --> Tests
    Makefile --> Ruff
    BuildYml --> Makefile
    DeployYml --> Makefile
    RegressionYml --> Tests
```

Sources: [Makefile:1-61](), [.github/workflows/build.yml:34-54](), [.github/workflows/deploy.yml:82-124](), [pyproject.toml:1-8]()

## Contribution Guidelines

### Submitting Changes

1. **Fork and clone** the repository
2. **Create a feature branch** from `master`
3. **Make changes** following code style guidelines
4. **Add tests** for new functionality in `tests/`
5. **Run checks locally**:
   ```bash
   make lint    # Check code style
   make test    # Run test suite
   ```
6. **Commit and push** to your fork
7. **Create a pull request** to `pmorissette/bt:master`

### Pull Request Requirements

- All tests in `build.yml` must pass (lint, test, package)
- Code coverage should not decrease
- New features require documentation updates
- Breaking changes require discussion in an issue first
- Commit messages should be clear and descriptive

Sources: [.github/workflows/build.yml:14-59]()

### Code Style Requirements

The project uses `ruff` for linting and formatting with configuration in `pyproject.toml`:

- Line length: 180 characters
- `__init__.py` files: Allow F401 (unused imports) and F403 (wildcard imports) for re-exports

All code must pass `make lint` before merging.

Sources: [pyproject.toml:4-8](), [Makefile:13-15]()

#### Contribution Workflow Diagram

```mermaid
flowchart TD
    Fork["Fork repository"] --> Clone["git clone your-fork"]
    Clone --> Branch["git checkout -b feature-name"]
    Branch --> Edit["Edit code"]
    Edit --> Local["make lint<br/>make test"]
    Local --> FixIssues{"All checks<br/>pass?"}
    FixIssues -->|No| Edit
    FixIssues -->|Yes| Commit["git commit"]
    Commit --> Push["git push origin feature-name"]
    Push --> PR["Create Pull Request"]
    PR --> CI["GitHub Actions CI"]
    CI --> Review["Code review"]
    Review --> Approve{"Approved?"}
    Approve -->|Changes requested| Edit
    Approve -->|Yes| Merge["Merge to master"]
```

Sources: [.github/workflows/build.yml:14-59]()

## Dependency Management

The project uses Dependabot for automated dependency updates:

| Ecosystem | Update Frequency | Configuration |
|-----------|------------------|---------------|
| GitHub Actions | Weekly | `.github/dependabot.yml` |
| Python (pip) | Monthly | `.github/dependabot.yml` |

Dependabot automatically creates pull requests when dependencies have updates available. These PRs trigger the CI pipeline for validation.

Sources: [.github/dependabot.yml:1-12]()

## Development Tools

The following tools are automatically installed by `make develop`:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `pytest` | Test framework with coverage | `Makefile` test target |
| `pytest-cov` | Coverage reporting | Generates XML and terminal reports |
| `ruff` | Linting and formatting | `pyproject.toml` |
| `twine` | PyPI package upload | Used in `make upload` |
| `cython` | C extension compilation | `pyproject.toml` build-system |
| `sphinx` | Documentation generation | `docs/` directory |
| `matplotlib` | Plot generation for docs/tests | Optional dependency |
| `jupyter` | Interactive notebook examples | `examples/` directory |

Sources: [Makefile:7-8](), [Makefile:10-11](), [pyproject.toml:1-2](), [pyproject.toml:4-8]()

### Tool Configuration Overview

```mermaid
graph LR
    subgraph "Configuration Files"
        PyProject["pyproject.toml"]
        SetupPy["setup.py"]
        Makefile["Makefile"]
    end
    
    subgraph "Development Tools"
        Ruff["ruff<br/>(lint/format)"]
        Pytest["pytest<br/>(testing)"]
        Cython["cython<br/>(compilation)"]
        Sphinx["sphinx<br/>(docs)"]
    end
    
    PyProject -->|line-length=180<br/>per-file-ignores| Ruff
    Makefile -->|pytest -vvv --cov| Pytest
    PyProject -->|build-system requires| Cython
    Makefile -->|make -C docs/ html| Sphinx
```

Sources: [pyproject.toml:1-8](), [Makefile:10-30]()

## Troubleshooting Common Issues

### Build Failures

If you encounter build failures:

1. Make sure you have a compatible Python version installed
2. Ensure you have the required build tools for your platform
3. Check that all dependencies are installed correctly
4. Run `make clean` before rebuilding

### Test Failures

If tests are failing:

1. Run tests with verbose output: `python -m pytest -vvv tests`
2. Check if your changes conflict with existing functionality
3. Ensure your environment has all the necessary dependencies

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)

</details>



## Purpose and Scope

This document explains the local development workflow for contributing to the bt backtesting framework. It covers the Makefile targets used for setting up a development environment, running tests, checking code quality, building documentation, and preparing the codebase for contribution. 

For information about CI/CD pipelines and GitHub Actions workflows, see [Testing and CI/CD](#9.2). For information about building distributions and publishing to PyPI, see [Building and Distribution](#9.3).

## Overview

The bt project uses a [Makefile:1-62]() to orchestrate common development tasks. This provides a consistent, cross-platform interface for setting up the development environment, running tests, checking code quality, building Cython extensions, and generating documentation. All development workflows center around these Makefile targets.

## Makefile Targets Summary

The following table summarizes all available Makefile targets:

| Target | Purpose | Key Dependencies |
|--------|---------|------------------|
| `develop` | Install bt in editable mode with dev dependencies | pip, setup.py |
| `test` | Run pytest with coverage reporting | pytest, coverage |
| `lint` | Check code style and formatting | ruff |
| `fix` | Auto-fix linting and formatting issues | ruff |
| `build_dev` | Build Cython extensions in-place | Cython, setup.py |
| `docs` | Build Sphinx HTML documentation | Sphinx, docs/Makefile |
| `serve` | Serve documentation on localhost:9087 | Python http.server |
| `notebooks` | Start Jupyter notebook server | Jupyter |
| `clean` | Remove build artifacts and compiled files | - |
| `dist` | Build source distribution and validate | twine, setuptools |
| `upload` | Upload package to PyPI | twine |
| `pages` | Deploy documentation to GitHub Pages | git |
| `klink` | Update klink documentation theme | git subtree |

**Sources:** [Makefile:1-62]()

## Development Setup

### Initial Environment Setup

The `develop` target installs bt in editable mode with all development dependencies:

```bash
make develop
```

This executes `python -m pip install -e .[dev]` [Makefile:7-8](), which:

1. Installs bt as an editable package (changes to source code immediately affect the installed version)
2. Installs the `[dev]` extra dependencies specified in setup.py, including:
   - pytest for testing
   - ruff for linting
   - matplotlib for visualization
   - jupyter for notebook examples
   - Sphinx for documentation

The editable installation means you can modify Python files in `bt/` and immediately test changes without reinstalling.

### Development Setup Workflow

```mermaid
graph LR
    Clone["Clone Repository"] --> Install["make develop"]
    Install --> BuildExt["make build_dev"]
    BuildExt --> Ready["Ready for Development"]
    
    Install -.->|"installs"| DevDeps["Dev Dependencies<br/>pytest, ruff, jupyter"]
    BuildExt -.->|"compiles"| CoreSO["bt/core*.so<br/>Cython extension"]
    
    Ready --> Edit["Edit Code"]
    Edit --> Lint["make lint"]
    Lint --> Test["make test"]
    Test --> Commit["Commit Changes"]
    Commit --> Edit
```

**Sources:** [Makefile:7-8](), [Makefile:46-47]()

## Code Quality Tools

### Linting and Formatting

The project uses [ruff](https://github.com/astral-sh/ruff) for both linting and code formatting. Ruff provides fast Python linting and formatting in a single tool.

#### Checking Code Quality

```bash
make lint
```

This target [Makefile:13-15]() performs two checks:
1. `python -m ruff check` - Checks for code quality issues
2. `python -m ruff format --check` - Verifies code formatting

The checks apply to:
- `bt/` - Main package code
- `setup.py` - Package configuration
- `docs/source/conf.py` - Documentation configuration

#### Auto-fixing Issues

```bash
make fix
```

This target [Makefile:17-19]() automatically fixes issues:
1. `python -m ruff check --fix` - Auto-fixes code quality issues where possible
2. `python -m ruff format` - Reformats code to match style guidelines

### Code Quality Workflow

```mermaid
graph TD
    Start["Edit Code"] --> RunLint["make lint"]
    
    RunLint --> CheckPassed{Lint<br/>Passed?}
    CheckPassed -->|Yes| Continue["Continue Development"]
    CheckPassed -->|No| AutoFix{"Can Auto-fix?"}
    
    AutoFix -->|Yes| RunFix["make fix"]
    AutoFix -->|No| ManualFix["Manual Fixes Required"]
    
    RunFix --> RunLint
    ManualFix --> Start
    
    RunLint -.->|"checks"| RuffCheck["ruff check<br/>bt setup.py docs/source/conf.py"]
    RunLint -.->|"checks"| RuffFormat["ruff format --check<br/>bt setup.py docs/source/conf.py"]
```

**Sources:** [Makefile:13-19]()

## Testing

### Running Tests

```bash
make test
```

This target [Makefile:10-11]() runs the full test suite with coverage reporting:

```bash
python -m pytest -vvv tests \
    --cov=bt \
    --junitxml=python_junit.xml \
    --cov-report=xml \
    --cov-branch \
    --cov-report term
```

Key pytest options:
- `-vvv` - Very verbose output showing individual test details
- `--cov=bt` - Measure code coverage for the bt package
- `--junitxml=python_junit.xml` - Generate JUnit XML report for CI systems
- `--cov-report=xml` - Generate XML coverage report
- `--cov-branch` - Include branch coverage (not just line coverage)
- `--cov-report term` - Display coverage summary in terminal

The test suite validates:
- Core functionality in `bt/core.py`
- All algorithms in `bt/algos.py`
- Backtest execution in `bt/backtest.py`
- Fixed income features
- Edge cases and error handling

### Test Output

After running `make test`, you'll see:
- Test results for each test module
- Coverage percentage for each source file
- Overall coverage summary
- Any test failures or warnings

**Sources:** [Makefile:10-11]()

## Building Cython Extensions

### Compiling bt.core

The `bt/core.py` module can be compiled with Cython for performance optimization. The `build_dev` target compiles extensions in-place for development:

```bash
make build_dev
```

This executes `python setup.py build_ext --inplace` [Makefile:46-47](), which:

1. Compiles `bt/core.py` to C using Cython
2. Builds the C code into a shared library (`.so` on Linux/Mac, `.pyd` on Windows)
3. Places the compiled extension next to the source file for immediate use

The `--inplace` flag is crucial for development because it puts the compiled extension in the source tree rather than in a separate build directory.

### When to Build Extensions

You need to run `make build_dev` when:
- After initial setup with `make develop`
- After modifying `bt/core.py`
- When switching between branches that have core.py changes
- After pulling updates that affect core.py

### Cleaning Build Artifacts

```bash
make clean
```

This target [Makefile:49-54]() removes:
- `build/` directory
- `dist/` directory
- `bt.egg-info/` directory
- All `.so` files (compiled Cython extensions)
- All `.c` files (generated C code from Cython)

Use `make clean` when you want to ensure a fresh build or before switching between development configurations.

### Build Extension Workflow

```mermaid
graph TD
    ModifyCore["Modify bt/core.py"] --> Clean["make clean"]
    Clean --> Build["make build_dev"]
    
    Build --> Cython["Cython Compilation"]
    Cython --> CCode["bt/core.c<br/>Generated C Code"]
    CCode --> Compile["C Compiler"]
    Compile --> SharedLib["bt/core*.so<br/>Shared Library"]
    
    SharedLib --> Test["make test"]
    Test --> Passed{Tests<br/>Pass?}
    Passed -->|No| ModifyCore
    Passed -->|Yes| Done["Ready to Commit"]
    
    Build -.->|"setup.py build_ext --inplace"| Cython
```

**Sources:** [Makefile:46-47](), [Makefile:49-54]()

## Documentation Workflow

### Building Documentation

```bash
make docs
```

This target [Makefile:28-30]() builds the Sphinx HTML documentation:

1. `$(MAKE) -C docs/ clean` - Cleans previous builds
2. `$(MAKE) -C docs/ html` - Builds HTML documentation

The generated documentation appears in `docs/build/html/`.

### Serving Documentation Locally

```bash
make serve
```

This target [Makefile:42-44]() starts a local web server:
- Serves documentation from `docs/build/html/`
- Available at `http://localhost:9087`
- Useful for previewing documentation changes before committing

### Working with Jupyter Notebooks

```bash
make notebooks
```

This target [Makefile:59-61]() starts a Jupyter notebook server:
- Starts in `docs/source/` directory
- Runs without opening a browser (`--no-browser`)
- Binds to all interfaces (`--ip=*`)

The bt documentation includes example strategies as Jupyter notebooks in `docs/source/`. This target allows you to:
- Edit existing example notebooks
- Create new example notebooks
- Test code examples interactively

### Documentation Development Cycle

```mermaid
graph LR
    Edit["Edit Documentation<br/>or Notebooks"] --> Build["make docs"]
    Build --> Serve["make serve"]
    Serve --> Preview["Preview at<br/>localhost:9087"]
    Preview --> Review{Changes<br/>Look Good?}
    Review -->|No| Edit
    Review -->|Yes| Commit["Commit Changes"]
    
    NotebookEdit["Edit Notebook<br/>Examples"] --> StartNB["make notebooks"]
    StartNB --> EditJupyter["Edit in Jupyter"]
    EditJupyter --> Build
```

**Sources:** [Makefile:28-30](), [Makefile:42-44](), [Makefile:59-61]()

## Daily Development Workflow

The typical development cycle involves iterating through code changes, quality checks, and testing:

### Standard Development Loop

```mermaid
graph TD
    Start["Start Work"] --> Pull["git pull<br/>Get Latest Changes"]
    Pull --> Branch["git checkout -b<br/>feature-branch"]
    
    Branch --> Edit["Edit Source Code"]
    Edit --> BuildExt{Modified<br/>bt/core.py?}
    BuildExt -->|Yes| Rebuild["make build_dev"]
    BuildExt -->|No| Lint["make lint"]
    Rebuild --> Lint
    
    Lint --> LintOK{Lint<br/>Passed?}
    LintOK -->|No| Fix["make fix"]
    Fix --> Lint
    LintOK -->|Yes| Test["make test"]
    
    Test --> TestOK{Tests<br/>Passed?}
    TestOK -->|No| Debug["Debug Failures"]
    Debug --> Edit
    TestOK -->|Yes| Commit["git commit"]
    
    Commit --> More{More<br/>Changes?}
    More -->|Yes| Edit
    More -->|No| Push["git push"]
    Push --> PR["Create Pull Request"]
```

**Sources:** [Makefile:7-47]()

## Advanced Targets

### Distribution Targets

The following targets are typically used by maintainers for releasing new versions:

#### Building Source Distribution

```bash
make dist
```

This target [Makefile:21-23]():
1. Builds a source distribution with `python setup.py sdist`
2. Validates the distribution with `python -m twine check dist/*`

Output is placed in `dist/` directory.

#### Uploading to PyPI

```bash
make upload
```

This target [Makefile:25-26]():
1. Depends on `dist` target (builds distribution first)
2. Uploads to PyPI with `python -m twine upload dist/* --skip-existing`

The `--skip-existing` flag prevents errors when re-running after partial uploads.

### Documentation Deployment

```bash
make pages
```

This target [Makefile:32-40]() deploys documentation to GitHub Pages:
1. Clones the `gh-pages` branch to `/tmp/docs/bt`
2. Removes existing content
3. Copies built documentation from `docs/build/html/`
4. Commits and pushes to `gh-pages` branch

This automates the process of publishing documentation to the project's GitHub Pages site.

### Theme Management

```bash
make klink
```

This target [Makefile:56-57]() updates the klink documentation theme:
- Uses git subtree to pull updates from the klink theme repository
- Updates `docs/source/_themes/klink/` directory

**Sources:** [Makefile:21-40](), [Makefile:56-57]()

## Target Dependencies and Relationships

```mermaid
graph TD
    upload["make upload"] --> dist["make dist"]
    dist --> sdist["python setup.py sdist"]
    dist --> twinecheck["twine check dist/*"]
    
    default["make<br/>(default target)"] --> build_dev["make build_dev"]
    build_dev --> buildext["python setup.py<br/>build_ext --inplace"]
    
    develop["make develop"] --> pipinstall["pip install -e .[dev]"]
    
    test["make test"] --> pytest["pytest tests<br/>--cov=bt"]
    
    lint["make lint"] --> ruffcheck["ruff check"]
    lint --> ruffformat["ruff format --check"]
    
    fix["make fix"] --> ruffcheckfix["ruff check --fix"]
    fix --> ruffformatfix["ruff format"]
    
    docs["make docs"] --> docsmake["make -C docs/ clean<br/>make -C docs/ html"]
    
    serve["make serve"] --> httpserver["python -m http.server 9087"]
    
    pages["make pages"] --> gitclone["git clone gh-pages"]
    pages --> docs
    pages --> gitpush["git push gh-pages"]
    
    clean["make clean"] --> rmfiles["rm -rf build dist<br/>*.egg-info *.so *.c"]
```

**Sources:** [Makefile:1-62]()

## Environment Requirements

To use all Makefile targets, ensure you have the following installed:

| Tool | Used By | Installation |
|------|---------|--------------|
| Python 3.9+ | All targets | System package manager |
| pip | `develop` | Included with Python |
| Cython | `build_dev` | Installed by `make develop` |
| pytest | `test` | Installed by `make develop` |
| ruff | `lint`, `fix` | Installed by `make develop` |
| Sphinx | `docs` | Installed by `make develop` |
| twine | `dist`, `upload` | Installed by `make develop` |
| jupyter | `notebooks` | Installed by `make develop` |
| git | `pages`, `klink` | System package manager |
| C compiler | `build_dev` | gcc (Linux), clang (Mac), MSVC (Windows) |

After installing Python and git, running `make develop` will install all other required tools.

**Sources:** [Makefile:1-62]()

## Best Practices

### Before Committing

Always run these commands before committing changes:

```bash
make lint    # Check code quality
make test    # Run full test suite
```

If lint fails, run `make fix` to auto-correct issues.

### After Pulling Updates

When pulling updates from the main repository:

```bash
git pull
make develop     # Update dependencies if setup.py changed
make build_dev   # Rebuild extensions if core.py changed
make test        # Verify everything works
```

### Working on Core Performance

When optimizing `bt/core.py`:

```bash
make clean       # Remove old builds
# Edit bt/core.py
make build_dev   # Rebuild extension
make test        # Verify correctness
# Benchmark performance
```

### Creating Documentation

When adding or modifying documentation:

```bash
# Edit .rst files or notebooks
make docs        # Build documentation
make serve       # Preview at localhost:9087
# Review in browser
# If satisfied, commit changes
```

**Sources:** [Makefile:1-62]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/regression.yml](.github/workflows/regression.yml)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for the bt backtesting framework. It covers the GitHub Actions workflows that validate code changes, test compatibility across Python and dependency versions, and generate distribution artifacts for PyPI releases.

For information about the local development workflow and Makefile targets used by these CI pipelines, see [Development Workflow](#9.1). For details about building distribution packages and Cython compilation, see [Building and Distribution](#9.3).

## CI/CD Strategy Overview

The bt repository implements a three-tier progressive validation strategy that balances development speed with comprehensive release validation:

1. **Fast Feedback (build.yml)**: Single Python version (3.11) across three operating systems for rapid iteration
2. **Compatibility Testing (regression.yml)**: Version matrix testing across pandas and numpy versions
3. **Release Pipeline (deploy.yml)**: Multi-platform wheel generation across five Python versions (3.9-3.13)

This approach ensures that developers receive quick feedback on common issues while more resource-intensive compatibility and platform testing runs in parallel or on release.

### CI/CD Workflow Architecture

```mermaid
graph TB
    subgraph Triggers["Trigger Events"]
        PushMaster["push to master"]
        PullRequest["pull_request"]
        TagPush["push tag v*"]
        Manual["workflow_dispatch"]
    end
    
    subgraph BuildWorkflow["build.yml<br/>Fast Feedback"]
        BuildMatrix["Matrix:<br/>3 OS × Python 3.11"]
        BuildSteps["develop → lint → test → dist"]
        BuildWheels["Build cp311 wheels"]
        BuildArtifacts["Upload test wheels"]
    end
    
    subgraph RegressionWorkflow["regression.yml<br/>Compatibility Testing"]
        RegressionMatrix["Matrix:<br/>pandas/numpy versions"]
        RegressionSteps["develop → test"]
    end
    
    subgraph DeployWorkflow["deploy.yml<br/>Release Pipeline"]
        DeployMatrix["Matrix:<br/>3 OS × 5 Python versions"]
        DeployWheels["cibuildwheel<br/>15 platform wheels"]
        DeploySDist["Source distribution<br/>Ubuntu + Python 3.9"]
        DeployArtifacts["Upload production wheels"]
    end
    
    PushMaster --> BuildWorkflow
    PushMaster --> RegressionWorkflow
    PullRequest --> BuildWorkflow
    PullRequest --> RegressionWorkflow
    TagPush --> DeployWorkflow
    Manual --> DeployWorkflow
    
    BuildMatrix --> BuildSteps
    BuildSteps --> BuildWheels
    BuildWheels --> BuildArtifacts
    
    RegressionMatrix --> RegressionSteps
    
    DeployMatrix --> DeployWheels
    DeployMatrix --> DeploySDist
    DeployWheels --> DeployArtifacts
    DeploySDist --> DeployArtifacts
```

**Sources**: [.github/workflows/build.yml](), [.github/workflows/deploy.yml](), [.github/workflows/regression.yml]()

## Build Workflow (build.yml)

The `build.yml` workflow provides fast feedback on every push to master and on pull requests. It validates linting, tests, and basic wheel building on a single Python version across multiple platforms.

### Configuration

**Trigger Events**: [.github/workflows/build.yml:3-8]()
- Push to `master` branch
- All pull requests
- Manual dispatch via `workflow_dispatch`

**Concurrency Control**: [.github/workflows/build.yml:10-12]()
- Groups runs by workflow and head ref
- Cancels in-progress runs when new commits arrive
- Prevents resource waste on superseded commits

**Matrix Strategy**: [.github/workflows/build.yml:16-20]()

| Dimension | Values |
|-----------|--------|
| Operating Systems | `ubuntu-latest`, `macos-latest`, `windows-latest` |
| Python Version | `3.11` (single version for speed) |
| **Total Combinations** | **3 jobs** |

### Build Steps

```mermaid
graph LR
    Checkout["actions/checkout@v6"]
    SetupPython["actions/setup-python@v6<br/>with pip cache"]
    Develop["make develop"]
    Lint["make lint"]
    Test["make test"]
    Dist["make dist"]
    CIBuildWheel["cibuildwheel==2.23.2<br/>CIBW_BUILD=cp311-*"]
    TwineCheck["twine check dist/*"]
    Upload["actions/upload-artifact@v5"]
    
    Checkout --> SetupPython
    SetupPython --> Develop
    Develop --> Lint
    Lint --> Test
    Test --> Dist
    Dist --> CIBuildWheel
    CIBuildWheel --> TwineCheck
    TwineCheck --> Upload
```

**Sources**: [.github/workflows/build.yml:22-59]()

### Key Implementation Details

**Pip Caching**: [.github/workflows/build.yml:30-31]()
```yaml
cache: 'pip'
cache-dependency-path: 'setup.py'
```
The workflow caches pip dependencies based on `setup.py` to speed up installation across runs.

**Development Installation**: [.github/workflows/build.yml:34]()
```yaml
run: make develop
```
Installs bt in editable mode with development dependencies using the `develop` Makefile target.

**Linting**: [.github/workflows/build.yml:36-37]()
```yaml
run: make lint
```
Executes `ruff check` and `ruff format --check` via the Makefile. Configuration is defined in [pyproject.toml:4-8]().

**Testing**: [.github/workflows/build.yml:39-40]()
```yaml
run: make test
```
Runs pytest with coverage reporting via the Makefile.

**Wheel Building**: [.github/workflows/build.yml:45-51]()
```yaml
run: python -m cibuildwheel --output-dir dist
env:
  CIBW_BUILD: "cp311-*"
```
Uses `cibuildwheel` to build Python 3.11 wheels for all platforms. The `cp311-*` pattern matches all architecture variants.

**Artifact Upload**: [.github/workflows/build.yml:56-59]()
```yaml
uses: actions/upload-artifact@v5
with:
  path: ./dist/*.whl
  name: wheel-test-${{ runner.os }}-${{ runner.arch }}-${{ matrix.python-version }}
```
Uploads built wheels with platform-specific names for inspection and debugging.

## Regression Testing Workflow (regression.yml)

The `regression.yml` workflow tests bt against different versions of its core dependencies to ensure compatibility across the ecosystem.

### Configuration

**Trigger Events**: [.github/workflows/regression.yml:3-8]()
- Push to `master` branch
- All pull requests  
- Manual dispatch

**Matrix Strategy**: [.github/workflows/regression.yml:19-31]()

| Dimension | Values | Notes |
|-----------|--------|-------|
| Operating System | `ubuntu-latest` | Single OS for efficiency |
| Python Version | `3.9` | Minimum supported version |
| pandas Version | `>=2.2`, `<2` | Test both pandas 1.x and 2.x |
| numpy Version | `<2`, `>=2` | Test both numpy 1.x and 2.x |
| **Exclusions** | numpy `>=2` + pandas `<2` | pandas 1.x incompatible with numpy 2.x |
| **Total Combinations** | **3 jobs** | (2 pandas × 2 numpy) - 1 exclusion |

### Dependency Matrix Visualization

```mermaid
graph TB
    subgraph Compatible["Compatible Combinations"]
        Combo1["pandas >=2.2<br/>numpy <2"]
        Combo2["pandas >=2.2<br/>numpy >=2"]
        Combo3["pandas <2<br/>numpy <2"]
    end
    
    subgraph Excluded["Excluded Combination"]
        Combo4["pandas <2<br/>numpy >=2<br/>(incompatible)"]
    end
    
    style Combo1 fill:#f0f0f0
    style Combo2 fill:#f0f0f0
    style Combo3 fill:#f0f0f0
    style Combo4 fill:#f0f0f0
```

**Sources**: [.github/workflows/regression.yml:23-31]()

### Regression Test Steps

The regression workflow is simpler than the build workflow, focusing only on dependency compatibility:

1. **Checkout**: [.github/workflows/regression.yml:34-35]()
2. **Setup Python**: [.github/workflows/regression.yml:37-42]() with pip cache enabled
3. **Install Dependencies**: [.github/workflows/regression.yml:44-45]() via `make develop`
4. **Run Tests**: [.github/workflows/regression.yml:47-48]() via `make test`

The workflow uses the `dev` GitHub environment for additional configuration: [.github/workflows/regression.yml:17]()

## Deploy Workflow (deploy.yml)

The `deploy.yml` workflow generates production-quality distribution artifacts for PyPI releases. It creates platform-specific wheels for all supported Python versions and operating systems, plus a source distribution.

### Configuration

**Trigger Events**: [.github/workflows/deploy.yml:3-7]()
- Push of version tags matching `v*` pattern (e.g., `v1.0.0`)
- Manual dispatch for testing

**Matrix Strategy**: [.github/workflows/deploy.yml:12-70]()

The matrix uses an exclusion pattern to ensure each Python version is built exactly once per platform:

| Operating System | Python Versions | Total Wheels |
|------------------|-----------------|--------------|
| `ubuntu-latest` | 3.9, 3.10, 3.11, 3.12, 3.13 | 5 (manylinux) |
| `macos-latest` | 3.9, 3.10, 3.11, 3.12, 3.13 | 10 (x86_64 + arm64) |
| `windows-latest` | 3.9, 3.10, 3.11, 3.12, 3.13 | 5 (amd64) |
| **Total Wheel Artifacts** | | **20 wheels** |

Additionally, one source distribution (sdist) is built on Ubuntu with Python 3.9.

### Wheel Build Matrix Implementation

```mermaid
graph TB
    subgraph MatrixDimensions["Matrix Dimensions"]
        OS["os:<br/>ubuntu-latest<br/>macos-latest<br/>windows-latest"]
        PythonVer["python-version:<br/>3.9, 3.10, 3.11, 3.12, 3.13"]
        CBWVer["cibuildwheel:<br/>cp39, cp310, cp311, cp312, cp313"]
    end
    
    subgraph ExclusionLogic["Exclusion Pattern"]
        Rule["Each python-version<br/>builds ONLY its<br/>matching cibuildwheel"]
    end
    
    subgraph PlatformBuilds["Platform-Specific Builds"]
        Linux["Linux: manylinux*<br/>5 wheels"]
        MacOS["macOS: x86_64 + arm64<br/>10 wheels"]
        Windows["Windows: win_amd64<br/>5 wheels"]
    end
    
    OS --> Rule
    PythonVer --> Rule
    CBWVer --> Rule
    
    Rule --> Linux
    Rule --> MacOS
    Rule --> Windows
```

**Sources**: [.github/workflows/deploy.yml:12-70]()

### Deploy Steps (Wheels)

The wheel building job includes platform-specific cibuildwheel configurations:

**Linux Wheels**: [.github/workflows/deploy.yml:89-94]()
```yaml
run: python -m cibuildwheel --output-dir dist
env:
  CIBW_BUILD: "${{ matrix.cibuildwheel }}-manylinux*"
  CIBW_BUILD_VERBOSITY: 3
if: ${{ runner.os == 'Linux' }}
```
Builds manylinux wheels for broad Linux compatibility.

**macOS Wheels**: [.github/workflows/deploy.yml:96-102]()
```yaml
run: python -m cibuildwheel --output-dir dist
env:
  CIBW_BUILD: "${{ matrix.cibuildwheel }}-macos*"
  CIBW_ARCHS_MACOS: x86_64 arm64
  CIBW_BUILD_VERBOSITY: 3
if: ${{ matrix.os == 'macos-latest' }}
```
Builds universal wheels for both Intel (x86_64) and Apple Silicon (arm64) architectures.

**Windows Wheels**: [.github/workflows/deploy.yml:104-108]()
```yaml
run: python -m cibuildwheel --output-dir dist
env:
  CIBW_BUILD: "${{ matrix.cibuildwheel }}-win_amd64"
if: ${{ matrix.os == 'windows-latest' }}
```
Builds 64-bit Windows wheels.

**Artifact Upload**: [.github/workflows/deploy.yml:113-117]()
```yaml
uses: actions/upload-artifact@v5
with:
  name: wheel-${{ runner.os }}-${{ runner.arch }}-${{ matrix.python-version }}
  path: dist/*.whl
```

### Deploy Steps (Source Distribution)

The source distribution is built separately in a dedicated job: [.github/workflows/deploy.yml:125-159]()

**Platform**: Ubuntu 22.04 with Python 3.9

**Key Steps**:
1. **Checkout with submodules**: [.github/workflows/deploy.yml:136-139]()
   ```yaml
   uses: actions/checkout@v6
   with:
     submodules: recursive
   ```

2. **Build sdist**: [.github/workflows/deploy.yml:149-150]()
   ```yaml
   run: python setup.py sdist
   ```

3. **Validation**: [.github/workflows/deploy.yml:152-153]()
   ```yaml
   run: twine check dist/*.tar.gz
   ```

4. **Upload**: [.github/workflows/deploy.yml:155-159]()
   ```yaml
   uses: actions/upload-artifact@v5
   with:
       name: sdist
       path: dist/*.tar.gz
   ```

### PyPI Upload (Commented Out)

The workflow includes commented-out code for automatic PyPI upload: [.github/workflows/deploy.yml:119-124]()

```yaml
# - name: Publish distribution 📦 to PyPI
#   if: ${{ startsWith(github.ref, 'refs/tags') && matrix.os != 'ubuntu-latest' }}
#   env:
#     TWINE_USERNAME: ${{ secrets.PYPI_UN }}
#     TWINE_PASSWORD: ${{ secrets.PYPI_PW }}
#   run: make upload
```

This suggests that PyPI upload is currently performed manually after artifact generation and validation.

## Dependency Management

The repository uses Dependabot for automated dependency updates: [.github/dependabot.yml]()

### Dependabot Configuration

| Ecosystem | Directory | Update Frequency |
|-----------|-----------|------------------|
| `github-actions` | `/` | Weekly |
| `pip` | `/` | Monthly |

**Sources**: [.github/dependabot.yml:1-12]()

This configuration ensures:
- GitHub Actions versions stay current with security patches and new features
- Python dependencies are updated regularly but not so frequently as to cause disruption

## Testing Infrastructure

### Test Execution via Makefile

All workflows execute tests through the `make test` target, which provides:
- Consistent test execution across local development and CI
- Coverage reporting
- Proper environment setup

### Build System Configuration

The [pyproject.toml]() file defines build system requirements and tool configuration:

**Build Requirements**: [pyproject.toml:1-2]()
```toml
[build-system]
requires = ["setuptools", "wheel", "cython>=0.29.25"]
```

**Linting Configuration**: [pyproject.toml:4-8]()
```toml
[tool.ruff]
line-length = 180

[tool.ruff.lint.per-file-ignores]
"__init__.py" = ["F401", "F403"]
```
The ruff linter is configured with a 180-character line length and ignores unused imports (`F401`) and wildcard imports (`F403`) in `__init__.py` files, which commonly re-export symbols.

### Cibuildwheel Integration

All three workflows use `cibuildwheel==2.23.2` for consistent wheel building:
- [.github/workflows/build.yml:46]()
- [.github/workflows/deploy.yml:87]()

Cibuildwheel handles:
- Platform-specific compilation
- Dependency resolution per platform
- Cython extension compilation (for [bt/core.py]())
- Wheel validation

## Artifact Summary

The following table summarizes all artifacts produced by the CI/CD pipeline:

| Workflow | Artifact Type | Count | Purpose |
|----------|---------------|-------|---------|
| `build.yml` | Test Wheels (cp311) | 3 | Quick validation across platforms |
| `regression.yml` | None | 0 | Compatibility validation only |
| `deploy.yml` | Linux manylinux wheels | 5 | Production release (Python 3.9-3.13) |
| `deploy.yml` | macOS wheels (x86_64) | 5 | Production release for Intel Macs |
| `deploy.yml` | macOS wheels (arm64) | 5 | Production release for Apple Silicon |
| `deploy.yml` | Windows wheels | 5 | Production release for Windows |
| `deploy.yml` | Source distribution | 1 | Production release (platform-independent) |
| **Total Production Artifacts** | | **21** | Ready for PyPI distribution |

### Artifact Naming Convention

Workflow artifacts are named with platform and version information:
- Build artifacts: `wheel-test-{OS}-{Arch}-{PythonVersion}`
- Deploy wheel artifacts: `wheel-{OS}-{Arch}-{PythonVersion}`
- Deploy sdist artifact: `sdist`

This naming scheme enables easy identification and retrieval of artifacts for specific platforms.

**Sources**: [.github/workflows/build.yml:58-59](), [.github/workflows/deploy.yml:114-117](), [.github/workflows/deploy.yml:156-159]()

---

# Page: Building and Distribution

# Building and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [bt/__init__.py](bt/__init__.py)
- [setup.py](setup.py)

</details>



This document explains the build system, packaging, and distribution mechanisms for the bt backtesting framework. It covers the setuptools configuration, Cython compilation process, wheel creation across multiple platforms, and the CI/CD pipeline that automates releases. For information about local development workflows including testing and linting, see [Development Workflow](#9.1). For CI/CD testing and regression validation, see [Testing and CI/CD](#9.2).

---

## Build System Architecture

The bt package uses a setuptools-based build system with conditional Cython compilation for performance-critical code. The build configuration supports both source distributions and platform-specific binary wheels.

```mermaid
graph TB
    subgraph "Build Configuration"
        Setup["setup.py<br/>Package metadata"]
        Core["bt/core.py<br/>Python source"]
        CoreC["bt/core.c<br/>Pre-compiled C"]
    end
    
    subgraph "Cython Detection"
        CythonCheck{"Cython<br/>available?"}
        Cythonize["cythonize()<br/>bt/core.py → C extension"]
        FallbackExt["Extension()<br/>Use bt/core.c"]
    end
    
    subgraph "Build Products"
        Wheel["Platform wheel<br/>.whl file"]
        SDist["Source distribution<br/>.tar.gz"]
        Extension["bt.core<br/>Compiled extension"]
    end
    
    Setup --> CythonCheck
    Core --> Cythonize
    CoreC --> FallbackExt
    
    CythonCheck -->|Yes| Cythonize
    CythonCheck -->|No| FallbackExt
    
    Cythonize --> Extension
    FallbackExt --> Extension
    
    Extension --> Wheel
    Setup --> SDist
    
    Setup -.->|version 1.1.2| Init["bt/__init__.py<br/>__version__"]
```

**Build System Flow**: The build process starts with [setup.py:1-69]() which detects Cython availability at [setup.py:12-17](). If Cython is present, [setup.py:22]() compiles `bt/core.py` into a C extension for improved performance. Otherwise, [setup.py:24]() uses the pre-compiled `bt/core.c` as a fallback. The package version is synchronized between [setup.py:28]() and [bt/__init__.py:8]().

**Sources**: [setup.py:1-69](), [bt/__init__.py:8]()

---

## Package Configuration

The `setup.py` file defines the complete package metadata and build requirements.

### Core Metadata

| Parameter | Value | Location |
|-----------|-------|----------|
| Package name | `bt` | [setup.py:27]() |
| Version | `1.1.2` | [setup.py:28]() |
| Python requirement | `>=3.9` | [setup.py:68]() |
| Supported versions | 3.9, 3.10, 3.11, 3.12, 3.13 | [setup.py:59-63]() |
| License | MIT | [setup.py:34]() |
| Packages | `["bt"]` | [setup.py:52]() |

### Dependency Structure

```mermaid
graph LR
    subgraph "Runtime Dependencies"
        FFN["ffn >= 1.1.2"]
        PyPrind["pyprind >= 2.11"]
        TQDM["tqdm >= 4"]
    end
    
    subgraph "Build Dependencies"
        Cython["cython >= 0.29.25"]
        Setuptools["setuptools"]
        Wheel["wheel"]
    end
    
    subgraph "Dev Dependencies"
        Pytest["pytest"]
        PytestCov["pytest-cov"]
        Ruff["ruff >= 0.5.0, < 0.15"]
        Twine["twine"]
        Matplotlib["matplotlib >= 2"]
        NumPy["numpy >= 1"]
        Pandas["pandas >= 0.19"]
    end
    
    BTPackage["bt package"] --> FFN
    BTPackage --> PyPrind
    BTPackage --> TQDM
    
    BuildProcess["Build process"] --> Cython
    BuildProcess --> Setuptools
    BuildProcess --> Wheel
    
    DevWorkflow["Dev workflow"] --> Pytest
    DevWorkflow --> PytestCov
    DevWorkflow --> Ruff
    DevWorkflow --> Twine
    DevWorkflow --> Matplotlib
    DevWorkflow --> NumPy
    DevWorkflow --> Pandas
```

**Dependency Layers**: Runtime dependencies at [setup.py:35]() are minimal (ffn, pyprind, tqdm). Build dependencies are only required during package creation. Development dependencies at [setup.py:37-50]() include the full testing, linting, and distribution toolchain accessed via `pip install -e .[dev]`.

**Sources**: [setup.py:35-50](), [setup.py:68]()

---

## Cython Compilation Process

The performance-critical `bt/core.py` module is optionally compiled with Cython to create native extensions.

```mermaid
graph TB
    subgraph "Development Mode"
        DevInstall["pip install -e .[dev]"]
        CythonAvail["Cython installed<br/>from dev extras"]
    end
    
    subgraph "Compilation Logic"
        ImportCheck["try:<br/>from Cython.Build<br/>import cythonize"]
        SetFlag["use_cython = True"]
        HandleError["except ImportError:<br/>use_cython = False"]
        
        ImportCheck -->|success| SetFlag
        ImportCheck -->|fail| HandleError
    end
    
    subgraph "Extension Creation"
        CythonPath["cythonize('bt/core.py')"]
        FallbackPath["Extension('bt.core',<br/>['bt/core.c'])"]
        
        SetFlag -->|True| CythonPath
        HandleError -->|False| FallbackPath
    end
    
    subgraph "Build Output"
        SOFile["bt/core.so<br/>(Linux)"]
        PYDFile["bt/core.pyd<br/>(Windows)"]
        DylibFile["bt/core.dylib<br/>(macOS)"]
    end
    
    DevInstall --> CythonAvail
    CythonAvail --> ImportCheck
    
    CythonPath --> SOFile
    CythonPath --> PYDFile
    CythonPath --> DylibFile
    
    FallbackPath --> SOFile
    FallbackPath --> PYDFile
    FallbackPath --> DylibFile
```

**Compilation Strategy**: The build system at [setup.py:12-24]() implements a try/except pattern to gracefully handle missing Cython. When present, [setup.py:22]() calls `cythonize("bt/core.py")` to generate and compile the C extension. When absent, [setup.py:24]() creates an extension from the pre-existing `bt/core.c` file, ensuring the package can always be built. This dual-path approach allows users without Cython to install bt while enabling performance optimizations for developers.

**Sources**: [setup.py:12-24]()

---

## Distribution Artifacts

The bt package produces two types of distribution artifacts: platform-specific binary wheels and a universal source distribution.

### Binary Wheels

Binary wheels contain pre-compiled C extensions for specific platform/Python combinations, eliminating the need for end-users to have a C compiler or Cython installed.

**Platform Coverage**:

| Platform | Python Versions | Architectures | Wheel Count |
|----------|----------------|---------------|-------------|
| Linux (manylinux) | 3.9, 3.10, 3.11, 3.12, 3.13 | x86_64 | 5 |
| macOS | 3.9, 3.10, 3.11, 3.12, 3.13 | x86_64, arm64 | 10 |
| Windows | 3.9, 3.10, 3.11, 3.12, 3.13 | AMD64 | 5 |
| **Total** | | | **20** |

The wheel filename format follows PEP 427: `bt-{version}-{python}-{abi}-{platform}.whl`

Example: `bt-1.1.2-cp311-cp311-manylinux_2_17_x86_64.whl`

```mermaid
graph TB
    subgraph "Wheel Build Tool"
        CIBuildWheel["cibuildwheel 2.23.2"]
    end
    
    subgraph "Linux Wheels"
        LinuxMatrix["cp39-manylinux*<br/>cp310-manylinux*<br/>cp311-manylinux*<br/>cp312-manylinux*<br/>cp313-manylinux*"]
    end
    
    subgraph "macOS Wheels"
        MacMatrix["cp39-macos* x86_64/arm64<br/>cp310-macos* x86_64/arm64<br/>cp311-macos* x86_64/arm64<br/>cp312-macos* x86_64/arm64<br/>cp313-macos* x86_64/arm64"]
    end
    
    subgraph "Windows Wheels"
        WinMatrix["cp39-win_amd64<br/>cp310-win_amd64<br/>cp311-win_amd64<br/>cp312-win_amd64<br/>cp313-win_amd64"]
    end
    
    CIBuildWheel -->|CIBW_BUILD env var| LinuxMatrix
    CIBuildWheel -->|CIBW_BUILD + CIBW_ARCHS_MACOS| MacMatrix
    CIBuildWheel -->|CIBW_BUILD env var| WinMatrix
    
    LinuxMatrix --> WheelArtifacts["Wheel artifacts<br/>uploaded to GitHub"]
    MacMatrix --> WheelArtifacts
    WinMatrix --> WheelArtifacts
```

**Wheel Creation**: The [.github/workflows/deploy.yml:86-108]() workflow uses `cibuildwheel` at version 2.23.2 to build wheels. Platform-specific environment variables control the build: `CIBW_BUILD` specifies the Python version pattern (e.g., "cp311-manylinux*"), and `CIBW_ARCHS_MACOS` at [.github/workflows/deploy.yml:100]() enables both Intel and Apple Silicon builds. Each wheel is validated with `twine check` at [.github/workflows/deploy.yml:111]() before upload.

**Sources**: [.github/workflows/deploy.yml:86-118]()

### Source Distribution

The source distribution (sdist) provides a platform-independent archive containing all Python source files, allowing users to build the package on any system.

```mermaid
graph LR
    BuildSDist["python setup.py sdist"]
    SDist["bt-1.1.2.tar.gz"]
    Contents["Contents:<br/>• setup.py<br/>• bt/*.py<br/>• bt/core.c<br/>• README.md<br/>• LICENSE"]
    Validate["twine check<br/>dist/*.tar.gz"]
    Upload["Upload to<br/>GitHub artifacts"]
    
    BuildSDist --> SDist
    SDist --> Contents
    SDist --> Validate
    Validate --> Upload
```

**SDist Creation**: The [.github/workflows/deploy.yml:125-159]() workflow builds the source distribution on Ubuntu 22.04 with Python 3.9. The command at [.github/workflows/deploy.yml:150]() executes `python setup.py sdist`, which packages source files according to the MANIFEST. The resulting `.tar.gz` is validated at [.github/workflows/deploy.yml:153]() and uploaded as an artifact at [.github/workflows/deploy.yml:155-159]().

**Sources**: [.github/workflows/deploy.yml:125-159]()

---

## CI/CD Build Pipeline

The bt project implements two distinct GitHub Actions workflows for continuous integration and deployment.

### Build Workflow (Fast Feedback)

The build workflow provides rapid feedback on pull requests and commits to master.

```mermaid
graph TB
    subgraph "Triggers"
        Push["Push to master"]
        PR["Pull request"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Build Matrix"
        Matrix["3 OSes × 1 Python = 3 jobs<br/>• ubuntu-latest + py3.11<br/>• macos-latest + py3.11<br/>• windows-latest + py3.11"]
    end
    
    subgraph "Build Steps"
        Checkout["actions/checkout@v6"]
        SetupPy["actions/setup-python@v6<br/>with pip cache"]
        Install["make develop"]
        Lint["make lint"]
        Test["make test"]
        Dist["make dist"]
        BuildWheel["cibuildwheel<br/>CIBW_BUILD: cp311-*"]
        CheckWheel["twine check dist/*"]
        UploadArtifact["actions/upload-artifact@v5"]
    end
    
    Push --> Matrix
    PR --> Matrix
    Manual --> Matrix
    
    Matrix --> Checkout
    Checkout --> SetupPy
    SetupPy --> Install
    Install --> Lint
    Lint --> Test
    Test --> Dist
    Dist --> BuildWheel
    BuildWheel --> CheckWheel
    CheckWheel --> UploadArtifact
```

**Build Workflow Details**: Defined in [.github/workflows/build.yml:1-60](), this workflow runs on all three major operating systems with Python 3.11 only. The matrix strategy at [.github/workflows/build.yml:16-20]() ensures cross-platform compatibility. Concurrency control at [.github/workflows/build.yml:10-12]() cancels in-progress runs when new commits arrive. The pip cache at [.github/workflows/build.yml:30-31]() speeds up dependency installation. Each job uploads wheels as artifacts at [.github/workflows/build.yml:56-59]() for verification.

**Sources**: [.github/workflows/build.yml:1-60]()

### Deploy Workflow (Release Pipeline)

The deploy workflow creates production-ready distributions for all supported Python versions and platforms.

```mermaid
graph TB
    subgraph "Triggers"
        Tag["Push tag v*"]
        ManualDeploy["workflow_dispatch"]
    end
    
    subgraph "Build Job Matrix"
        Matrix["3 OSes × 5 Python versions<br/>= 15 wheel builds"]
        Exclusions["Matrix excludes:<br/>Align python-version<br/>with cibuildwheel"]
    end
    
    subgraph "SDist Job"
        SDist["Single job:<br/>ubuntu-22.04<br/>Python 3.9"]
    end
    
    subgraph "Build Steps per Job"
        Setup["Checkout + setup-python"]
        Deps["make develop<br/>+ wheel/twine/setuptools"]
        InstallCIBW["pip install<br/>cibuildwheel==2.23.2"]
        BuildWheels["cibuildwheel<br/>--output-dir dist"]
        Check["twine check dist/*"]
        Upload["upload-artifact"]
    end
    
    subgraph "Environment Variables"
        LinuxEnv["CIBW_BUILD:<br/>cp39-manylinux*<br/>...cp313-manylinux*"]
        MacOSEnv["CIBW_BUILD: cpXX-macos*<br/>CIBW_ARCHS_MACOS:<br/>x86_64 arm64"]
        WinEnv["CIBW_BUILD:<br/>cpXX-win_amd64"]
    end
    
    Tag --> Matrix
    Tag --> SDist
    ManualDeploy --> Matrix
    ManualDeploy --> SDist
    
    Matrix --> Exclusions
    Exclusions --> Setup
    Setup --> Deps
    Deps --> InstallCIBW
    InstallCIBW --> BuildWheels
    
    BuildWheels -.->|Linux| LinuxEnv
    BuildWheels -.->|macOS| MacOSEnv
    BuildWheels -.->|Windows| WinEnv
    
    BuildWheels --> Check
    Check --> Upload
    
    SDist --> Setup
```

**Deploy Workflow Architecture**: The [.github/workflows/deploy.yml:1-160]() workflow implements a complex matrix build strategy. The job matrix at [.github/workflows/deploy.yml:13-23]() defines 3 OSes × 5 Python versions = 15 potential combinations, but exclusions at [.github/workflows/deploy.yml:30-70]() ensure each job builds only its matching Python version (e.g., Python 3.11 job builds only cp311 wheels). Platform-specific configuration at [.github/workflows/deploy.yml:89-108]() sets different `CIBW_BUILD` patterns and architectures. A separate `build_sdist` job at [.github/workflows/deploy.yml:125-159]() produces the source distribution independently.

**Matrix Exclusions**: The extensive exclusion list at [.github/workflows/deploy.yml:30-70]() prevents mismatched Python/cibuildwheel combinations. For example, when `python-version: "3.11"`, the job excludes `cibuildwheel: "cp39"`, `"cp310"`, `"cp312"`, and `"cp313"`, leaving only `"cp311"` to build. This pattern repeats for all five Python versions, ensuring each job has exactly one active cibuildwheel configuration.

**Sources**: [.github/workflows/deploy.yml:1-160]()

---

## Local Build Commands

Developers can build distributions locally using setuptools commands directly or through the Makefile (see [Development Workflow](#9.1)).

### Building Source Distribution

```bash
# Create source distribution
python setup.py sdist

# Output: dist/bt-1.1.2.tar.gz
```

The sdist contains:
- All Python source files from the `bt/` package
- Pre-compiled `bt/core.c` (C source generated from Cython)
- Package metadata files (setup.py, README.md, LICENSE)

### Building Wheels Locally

```bash
# Install cibuildwheel
pip install cibuildwheel==2.23.2

# Build wheel for current platform/Python
python -m cibuildwheel --output-dir dist

# Build specific Python versions (example)
CIBW_BUILD="cp311-*" python -m cibuildwheel --output-dir dist
```

### Validation

```bash
# Check distributions before upload
twine check dist/*
```

**Build Verification**: The `twine check` command validates package metadata, ensures README rendering works on PyPI, and checks for common packaging errors. This same validation runs in CI at [.github/workflows/build.yml:54]() and [.github/workflows/deploy.yml:111]().

**Sources**: [.github/workflows/build.yml:42-54](), [setup.py:1-69]()

---

## Distribution to PyPI

The deploy workflow includes infrastructure for publishing to PyPI, though the upload step is currently commented out.

```mermaid
graph LR
    Artifacts["Build artifacts:<br/>• 20 wheels<br/>• 1 source dist"]
    Validation["twine check<br/>all distributions"]
    Upload["twine upload<br/>(commented out)"]
    PyPI["PyPI repository<br/>https://pypi.org/project/bt/"]
    
    Artifacts --> Validation
    Validation -.->|Manual process| Upload
    Upload -.->|TWINE_USERNAME<br/>TWINE_PASSWORD| PyPI
```

**PyPI Upload Configuration**: The commented-out section at [.github/workflows/deploy.yml:119-124]() shows the intended upload mechanism. It would use `make upload` with credentials from GitHub secrets (`PYPI_UN` and `PYPI_PW`). The condition `startsWith(github.ref, 'refs/tags')` ensures uploads only occur for tagged releases, not manual workflow runs. The exclusion `matrix.os != 'ubuntu-latest'` would prevent duplicate uploads since all platforms produce identical sdist files.

**Current Process**: Since automated upload is disabled, releases are manually published after downloading artifacts from the deploy workflow run and executing:

```bash
twine upload dist/*
```

**Sources**: [.github/workflows/deploy.yml:119-124]()

---

## Build System Reference

### Key Files

| File | Purpose | Lines |
|------|---------|-------|
| [setup.py]() | Package configuration and build logic | 70 |
| [bt/__init__.py]() | Package entry point with version | 9 |
| [.github/workflows/build.yml]() | Fast feedback CI pipeline | 60 |
| [.github/workflows/deploy.yml]() | Release build pipeline | 160 |

### Environment Variables (CI/CD)

| Variable | Purpose | Example |
|----------|---------|---------|
| `CIBW_BUILD` | Specify which Python versions to build | `"cp311-*"`, `"cp39-manylinux*"` |
| `CIBW_ARCHS_MACOS` | macOS architectures | `"x86_64 arm64"` |
| `CIBW_BUILD_VERBOSITY` | Build output detail level | `3` |
| `TWINE_USERNAME` | PyPI username (secret) | `${{ secrets.PYPI_UN }}` |
| `TWINE_PASSWORD` | PyPI password (secret) | `${{ secrets.PYPI_PW }}` |

### Build Dependencies

As specified in [setup.py:37-50]():

**Required for building**:
- `cython>=0.29.25` - Compile bt/core.py to C extension
- `setuptools` - Build system
- `wheel` - Wheel format support

**Required for distribution**:
- `twine` - Upload packages to PyPI and validate metadata

**Sources**: [setup.py:37-50](), [.github/workflows/build.yml:1-60](), [.github/workflows/deploy.yml:1-160]()