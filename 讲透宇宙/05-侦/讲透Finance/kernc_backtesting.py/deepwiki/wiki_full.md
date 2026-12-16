# Page: Introduction to backtesting.py

# Introduction to backtesting.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [backtesting/__init__.py](backtesting/__init__.py)
- [setup.py](setup.py)

</details>



Backtesting.py is a Python framework for backtesting trading strategies against historical price data. This document provides a high-level overview of the framework's purpose, architecture, and key features, serving as an entry point for understanding the library before diving into specific components.

For installation instructions, see [Installation & Setup](#1.1). For a hands-on introduction, see [Quick Start Guide](#1.2).

## Purpose and Scope

Backtesting.py allows traders and quantitative analysts to:
- Define trading strategies in Python.
- Test these strategies using historical market data (OHLC).
- Evaluate performance with detailed statistics (Sharpe, Drawdown, etc.).
- Optimize strategy parameters using grid search or model-based optimization.
- Visualize results with interactive Bokeh charts.

The framework is designed to be simple to use yet powerful, with a focus on providing accurate simulations of how trading strategies would have performed historically.

Sources: [README.md:13-15](), [README.md:99-107](), [setup.py:12-13]()

## System Architecture

**Core Components and Data Flow**
```mermaid
graph TB
    subgraph UserLayer["User Layer"]
        UserStrategy["User Strategy<br/>(extends Strategy)"]
        OHLCV["pd.DataFrame<br/>(OHLCV data)"]
    end
    
    subgraph CoreEngine["Core Engine (backtesting.py)"]
        Backtest["Backtest"]
        Strategy["Strategy"]
        Broker["_Broker"]
        Data["_Data"]
    end
    
    subgraph TradingPrimitives["Trading Primitives"]
        Order["Order"]
        Trade["Trade"]
        Position["Position"]
    end
    
    subgraph Analysis["Analysis & Output"]
        Stats["compute_stats()"]
        Plot["plot()"]
        Optimize["optimize()"]
    end
    
    OHLCV --> Backtest
    UserStrategy -.->|"extends"| Strategy
    Backtest --> Data
    Backtest --> Broker
    Backtest --> Strategy
    
    Broker --> Order
    Order --> Trade
    Trade --> Position
    
    Backtest --> Stats
    Backtest --> Plot
    Backtest --> Optimize
    
    Data -.->|"provides"| Strategy
    Broker -.->|"executes"| Order
```

The architecture is organized around these core components defined in `backtesting/backtesting.py`:

1.  **`Strategy`** [backtesting/backtesting.py:40-323](): Abstract base class that users extend to define custom trading logic by implementing:
    *   `init()`: Called once to initialize indicators using the `Strategy.I()` method.
    *   `next()`: Called for each price bar to execute trading decisions via `buy()` and `sell()` methods.
2.  **`Backtest`** [backtesting/backtesting.py:1096-1597](): Orchestration class that:
    *   Accepts `pd.DataFrame` with OHLC data and a `Strategy` subclass.
    *   Provides `run()` method to execute the simulation.
    *   Provides `optimize()` method for parameter optimization.
    *   Provides `plot()` method for visualization.
3.  **`_Broker`** [backtesting/backtesting.py:743-1094](): Internal simulator that:
    *   Executes orders and manages the order queue.
    *   Tracks cash, equity, and margin.
    *   Applies commission and spread.
4.  **Trading Primitives**:
    *   **`Order`** [backtesting/backtesting.py:403-558](): Represents pending orders with limit/stop prices and SL/TP.
    *   **`Trade`** [backtesting/backtesting.py:560-741](): Represents filled orders with entry/exit prices and P&L tracking.
    *   **`Position`** [backtesting/backtesting.py:346-397](): Aggregates active trades to represent the current position.

Sources: [backtesting/backtesting.py:40-1597](), [backtesting/__init__.py:71-71]()

## Backtesting Process

**Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant Backtest
    participant Strategy
    participant Broker as "_Broker"
    participant Data as "_Data"
    
    User->>Backtest: "Backtest(data, Strategy, cash=10000)"
    User->>Backtest: "run(**params)"
    
    Backtest->>Data: "_Data(df)"
    Backtest->>Broker: "_Broker(data, cash, commission, ...)"
    Backtest->>Strategy: "Strategy(broker, data, params)"
    
    Backtest->>Strategy: "init()"
    Strategy->>Strategy: "self.I(indicator_func, ...)"
    Note over Strategy: "Declares indicators"
    
    loop "For each bar"
        Backtest->>Broker: "next()"
        Note over Broker: "Execute pending orders"
        
        Backtest->>Strategy: "next()"
        Strategy->>Strategy: "buy() / sell()"
        Strategy->>Broker: "new_order()"
    end
    
    Backtest->>Backtest: "compute_stats()"
    Backtest-->>User: "pd.Series (results)"
```

The execution process involves these stages:

1.  **Initialization** [backtesting/backtesting.py:1180-1254](): Validates input data and initializes the broker with cash and commission settings.
2.  **Strategy Initialization** [backtesting/backtesting.py:1310-1311](): Calls `Strategy.init()` where indicators are computed vectorially for efficiency.
3.  **Bar-by-Bar Simulation** [backtesting/backtesting.py:1324-1339](): Data is revealed gradually to the `next()` method, mimicking real-time trading.
4.  **Statistics Computation** [backtesting/backtesting.py:1361-1367](): Performance metrics are calculated, returning a `pd.Series` with 40+ metrics.

Sources: [backtesting/backtesting.py:1256-1369](), [README.md:56-91]()

## Basic Usage Example

Here's a simple example implementing a moving average crossover strategy:

```python
from backtesting import Backtest, Strategy
from backtesting.lib import crossover
from backtesting.test import SMA, GOOG

class SmaCross(Strategy):
    def init(self):
        price = self.data.Close
        self.ma1 = self.I(SMA, price, 10)  # Short-term MA
        self.ma2 = self.I(SMA, price, 20)  # Long-term MA

    def next(self):
        if crossover(self.ma1, self.ma2):
            self.buy()  # Long signal
        elif crossover(self.ma2, self.ma1):
            self.sell()  # Short signal

bt = Backtest(GOOG, SmaCross, commission=.002, exclusive_orders=True)
stats = bt.run()
bt.plot()
```

Sources: [README.md:28-52]()

## Key Features

### Core Framework
- **Blazing Fast Execution**: Optimized internal loops and vectorized indicator computation.
- **Order Types**: Support for Market, Limit, Stop-Limit, and Stop-Market orders [backtesting/backtesting.py:403-558]().
- **Flexible Commission**: Support for fixed or percentage-based commissions [backtesting/backtesting.py:751-762]().

### Extensions Library (`backtesting.lib`)
- **`TrailingStrategy`**: Support for trailing stop-losses [CHANGELOG.md:38-38]().
- **`FractionalBacktest`**: Support for trading fractional units [CHANGELOG.md:68-69]().
- **`MultiBacktest`**: Parallel execution across multiple datasets [CHANGELOG.md:39-40]().

### Optimization
- **Grid Search**: Exhaustive parameter exploration.
- **SAMBO**: Efficient model-based optimization [CHANGELOG.md:112-114]().
- **Parallelization**: Multi-process optimization support [backtesting/__init__.py:75-95]().

## Module Organization

| Module | Purpose |
|--------|---------|
| `backtesting/backtesting.py` | Core simulation engine, `Backtest` and `Strategy` classes. |
| `backtesting/lib.py` | Library of reusable strategies and utilities (e.g., `crossover`). |
| `backtesting/_plotting.py` | Bokeh-based visualization logic. |
| `backtesting/_stats.py` | Performance metric calculations. |
| `backtesting/_util.py` | Internal data structures like `_Data` and `_Array`. |

Sources: [backtesting/__init__.py:68-72](), [setup.py:33-37]()

## Next Steps

To learn more about specific components and features, see:
- [Installation & Setup](#1.1) — Environment configuration and dependencies.
- [Quick Start Guide](#1.2) — Hands-on tutorial with the `SmaCross` example.
- [Core Components](#2) — Deep dive into `Backtest`, `Strategy`, and `Broker`.
- [Strategy Development](#3) — Building indicators and optimization.

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page provides comprehensive instructions for installing the backtesting.py framework and configuring the necessary dependencies. It covers system requirements, installation methods, dependency management, and verification procedures. For information about getting started with your first backtest after installation, see **1.2 Quick Start Guide**.

---

## System Requirements

The backtesting.py framework has specific system requirements that must be met before installation.

### Python Version

The framework requires **Python 3.9 or higher**. This requirement is enforced at installation time to prevent compatibility issues with modern language features and type hints used throughout the codebase.

```
Minimum: Python 3.9
Recommended: Python 3.10 or later
```

The Python version check is performed in [setup.py:4-5]().

Sources: [setup.py:4-5]()

### Operating System

The framework is cross-platform and supports all major operating systems:
- Linux
- macOS  
- Windows

The package is marked as `Operating System :: OS Independent` in its classifiers.

Sources: [setup.py:67]()

---

## Installation Methods

### Standard Installation via PyPI

The recommended installation method is using `pip` from the Python Package Index (PyPI):

```bash
pip install backtesting
```

This installs the core `backtesting` package with all required dependencies.

Sources: [setup.py:11-12]()

### Installation Diagram

```mermaid
flowchart TB
    User["User"]
    PyPI["PyPI Registry<br/>(backtesting package)"]
    PipInstall["pip install backtesting"]
    CoreDeps["Core Dependencies"]
    OptionalExtras["Optional Extras"]
    
    User --> PipInstall
    PipInstall --> PyPI
    PyPI --> CoreDeps
    PyPI -.->|"--extras"| OptionalExtras
    
    CoreDeps --> NumPy["numpy >= 1.17.0"]
    CoreDeps --> Pandas["pandas >= 0.25.0<br/>(excludes 0.25.0)"]
    CoreDeps --> Bokeh["bokeh >= 3.0.0<br/>(excludes 3.0.*, 3.2.*)"]
    
    OptionalExtras --> Doc["doc extras<br/>pdoc3, jupytext, nbconvert"]
    OptionalExtras --> Test["test extras<br/>matplotlib, scikit-learn, sambo"]
    OptionalExtras --> Dev["dev extras<br/>flake8, coverage, mypy"]
```

Sources: [setup.py:33-58]()

### Installing with Optional Dependencies

The package defines three optional dependency groups that can be installed using the extras syntax:

| Extra Group | Purpose | Installation Command |
|-------------|---------|---------------------|
| `doc` | Documentation generation | `pip install backtesting[doc]` |
| `test` | Running test suite with additional features | `pip install backtesting[test]` |
| `dev` | Development tools (linting, type checking) | `pip install backtesting[dev]` |

To install multiple extras simultaneously:

```bash
pip install backtesting[test,dev]
```

Sources: [setup.py:38-58]()

---

## Core Dependencies

The framework has three mandatory dependencies that are automatically installed:

### Dependency Matrix

| Package | Version Requirement | Purpose |
|---------|---------------------|---------|
| `numpy` | >= 1.17.0 | Array operations and numerical computations |
| `pandas` | >= 0.25.0, != 0.25.0 | DataFrame handling for OHLC data |
| `bokeh` | >= 3.0.0, != 3.0.*, != 3.2.* | Interactive visualization and plotting |

**Note**: Specific versions are excluded due to known bugs or incompatibilities:
- `pandas==0.25.0`: Initial release had critical bugs.
- `bokeh 3.0.*` and `3.2.*`: Specific versions excluded to maintain plotting stability.

Sources: [setup.py:33-37]()

### Dependency Resolution Flow

```mermaid
flowchart LR
    subgraph "Package Installation"
        Setup["setup.py"]
        SetupTools["setuptools"]
    end
    
    subgraph "Version Management"
        SCM["setuptools_scm"]
        VersionFile["backtesting/_version.py"]
    end
    
    subgraph "Core Dependencies"
        NumpyDep["numpy >= 1.17.0"]
        PandasDep["pandas >= 0.25.0, != 0.25.0"]
        BokehDep["bokeh >= 3.0.0, != 3.0.*, != 3.2.*"]
    end
    
    subgraph "Framework Components"
        Util["backtesting._util"]
        Core["backtesting.backtesting"]
        Plot["backtesting._plotting"]
    end
    
    Setup --> SetupTools
    Setup --> SCM
    SCM --> VersionFile
    
    Setup --> NumpyDep
    Setup --> PandasDep
    Setup --> BokehDep
    
    NumpyDep --> Util
    PandasDep --> Util
    
    Util --> Core
    BokehDep --> Plot
    Core --> Plot
```

Sources: [setup.py:26-37]()

---

## Optional Dependencies

### Documentation Extras (`doc`)

Required for building documentation from source:

| Package | Purpose |
|---------|---------|
| `pdoc3` | API documentation generator |
| `jupytext` | Jupyter notebook text representation |
| `nbconvert` | Notebook conversion utility |
| `ipykernel` | Jupyter kernel for nbconvert |
| `jupyter_client` | Jupyter client library for nbconvert |

Sources: [setup.py:39-45]()

### Testing Extras (`test`)

Additional packages for running the full test suite with machine learning and optimization examples:

| Package | Purpose |
|---------|---------|
| `matplotlib` | Additional plotting backend for tests |
| `scikit-learn` | Machine learning features in ML strategy tests |
| `sambo` | SAMBO optimization algorithm |
| `tqdm` | Progress bars for optimization |
| `ipywidgets` | Widget support for tqdm in notebooks |

Sources: [setup.py:46-52]()

### Development Extras (`dev`)

Tools for code quality and development:

| Package | Purpose |
|---------|---------|
| `flake8` | Python linting |
| `coverage` | Code coverage measurement |
| `mypy` | Static type checking |

Sources: [setup.py:53-57]()

---

## Verifying Installation

### Basic Verification

After installation, verify the package is correctly installed:

```python
import backtesting
# The version is accessed via backtesting.__version__
```

The version is automatically generated by `setuptools_scm` from Git tags and written to `backtesting/_version.py` during installation.

Sources: [setup.py:30-32]()

### Installation Verification Checklist

```mermaid
flowchart TD
    Start["Installation Complete"] --> ImportTest["Test: import backtesting"]
    ImportTest -->|Success| VersionCheck["Test: backtesting.__version__"]
    ImportTest -->|Fail| ReinstallCore["Reinstall core package"]
    
    VersionCheck -->|Success| CoreImports["Test: from backtesting import<br/>Backtest, Strategy"]
    VersionCheck -->|Fail| CheckSetuptools["Check setuptools_scm"]
    
    CoreImports -->|Success| LibImports["Test: from backtesting.lib<br/>import crossover"]
    CoreImports -->|Fail| CheckDeps["Check numpy, pandas installed"]
    
    LibImports -->|Success| PlotTest["Test: bt.plot() capability"]
    LibImports -->|Fail| CheckCore["Check core installation"]
    
    PlotTest -->|Success| Complete["Installation Verified"]
    PlotTest -->|Fail| CheckBokeh["Check bokeh >= 3.0.0<br/>(not 3.0.*, 3.2.*)"]
    
    ReinstallCore --> Start
    CheckSetuptools --> Start
    CheckDeps --> Start
    CheckCore --> Start
    CheckBokeh --> Start
```

Sources: [setup.py:33-37]()

---

## Package Configuration

### Version Management

The package uses `setuptools_scm` for automatic version management based on Git tags. The version is written to `backtesting/_version.py` during installation:

```python
# Configuration in setup.py
use_scm_version={
    'write_to': os.path.join('backtesting', '_version.py'),
}
```

Sources: [setup.py:30-32]()

### Development Configuration

The repository includes configuration for several development tools:

- **Flake8**: Configured in `setup.cfg` with a max line length of 120 and specific ignores for line breaks and unused nonlocals. [setup.cfg:1-11]()
- **Mypy**: Configured in `setup.cfg` to warn on unused ignores and redundant casts. [setup.cfg:13-16]()
- **Coverage**: Configured in `setup.cfg` for multiprocessing/thread concurrency and exclusion of common return/raise patterns. [setup.cfg:18-35]()
- **Ruff**: Configured in `pyproject.toml` for linting and formatting rules. [pyproject.toml:1-38]()

Sources: [setup.cfg:1-35](), [pyproject.toml:1-38]()

### Test Suite Access

The test suite is defined as `backtesting.test` and can be run using standard Python test runners.

```bash
python -m unittest backtesting.test
```

Sources: [setup.py:59]()

---

## Common Installation Issues

### Issue: Python Version Too Old

**Symptom**: Installation fails with "ERROR: Backtesting.py requires Python 3.9+"

**Solution**: Upgrade Python to version 3.9 or higher.

Sources: [setup.py:4-5]()

### Issue: Pandas Version Conflict

**Symptom**: Installation installs `pandas==0.25.0` or encounters version conflicts.

**Solution**: The package explicitly excludes pandas 0.25.0. Ensure you have `pandas >= 0.25.1`.

Sources: [setup.py:35]()

### Issue: Bokeh Incompatibility

**Symptom**: Plotting fails with import errors or rendering issues.

**Solution**: Ensure bokeh version is compatible. The package excludes bokeh 3.0.* and 3.2.* branches.

Sources: [setup.py:36]()

### Issue: Missing Version File

**Symptom**: `ImportError: cannot import name '__version__'`

**Solution**: The version file is generated by `setuptools_scm`. Ensure you have `setuptools_scm` and `setuptools_git` installed in your build environment.

Sources: [setup.py:26-32]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/examples/Quick Start User Guide.ipynb](doc/examples/Quick Start User Guide.ipynb)
- [doc/examples/Quick Start User Guide.py](doc/examples/Quick Start User Guide.py)

</details>



## Purpose and Scope

This guide provides a hands-on introduction to running your first backtest using the `backtesting.py` framework. It covers the essential workflow: preparing OHLC data, defining a trading strategy by extending the `Strategy` class, executing a backtest via the `Backtest` engine, and interpreting results through statistics and interactive visualizations.

This guide focuses on basic functionality to get you started quickly. For detailed installation instructions, see [Installation & Setup](). For comprehensive strategy development patterns, see [Strategy Development](). For advanced optimization techniques, see [Strategy Optimization]().

**Sources:** [README.md:26-96](), [doc/examples/Quick Start User Guide.py:15-22]()

---

## Workflow Overview

The basic backtesting workflow consists of four steps: data preparation, strategy definition, backtest execution, and results analysis.

```mermaid
flowchart LR
    Data["1. OHLC DataFrame<br/>(pandas.DataFrame)"]
    Strategy["2. Strategy Class<br/>(extends Strategy)"]
    Backtest["3. Backtest Instance<br/>(Backtest class)"]
    Results["4. Results Analysis<br/>(stats, plot)"]
    
    Data --> Backtest
    Strategy --> Backtest
    Backtest --> Results
    
    subgraph "Methods Called"
        direction TB
        Init["Strategy.init()"]
        Next["Strategy.next()"]
        Run["Backtest.run()"]
        Plot["Backtest.plot()"]
    end
    
    Backtest -.-> Init
    Init -.-> Next
    Next -.-> Run
    Run -.-> Plot
```

**Diagram: High-Level Backtesting Workflow**

| Step | Component | Purpose |
|------|-----------|---------|
| 1 | `pandas.DataFrame` | Historical price data with `Open`, `High`, `Low`, `Close`, and optionally `Volume` columns [doc/examples/Quick Start User Guide.py:26-30](). |
| 2 | `Strategy` Class | Trading logic defining when to buy/sell based on indicators [doc/examples/Quick Start User Guide.py:73-77](). |
| 3 | `Backtest` Instance | Simulation engine that executes strategy against historical data [doc/examples/Quick Start User Guide.py:81-83](). |
| 4 | Results | Performance statistics (Series) and visualization of trades and equity curve [README.md:50-51](). |

**Sources:** [doc/examples/Quick Start User Guide.py:24-48](), [README.md:28-52]()

---

## Data Preparation

The framework ingests OHLC (Open, High, Low, Close) data as a `pandas.DataFrame`. The DataFrame must contain columns named `'Open'`, `'High'`, `'Low'`, and `'Close'`. A `'Volume'` column is optional [doc/examples/Quick Start User Guide.py:26-30]().

### Required DataFrame Structure

| Column | Type | Required | Description |
|--------|------|----------|-------------|
| `Open` | float | Yes | Opening price for the period |
| `High` | float | Yes | Highest price during the period |
| `Low` | float | Yes | Lowest price during the period |
| `Close` | float | Yes | Closing price for the period |
| `Volume` | float | No | Trading volume for the period |

The DataFrame should ideally be indexed with a datetime index (convert using `pd.to_datetime()`); otherwise, a simple range index is acceptable [doc/examples/Quick Start User Guide.py:41-42]().

### Example Data Structure

The framework provides sample data for testing purposes. The `GOOG` dataset from the `backtesting.test` module demonstrates the expected format [doc/examples/Quick Start User Guide.py:46-48]():

```python
from backtesting.test import GOOG
GOOG.tail()  # Shows last 5 rows of Google stock data
```

**Sources:** [doc/examples/Quick Start User Guide.py:24-48](), [README.md:32]()

---

## Strategy Definition

All trading strategies must extend the `Strategy` base class and override its two abstract methods: `init()` and `next()` [doc/examples/Quick Start User Guide.py:73-77]().

```mermaid
classDiagram
    class Strategy {
        <<abstract>>
        +data: _Data
        +position: Position
        +I(func, *args) _Indicator
        +buy() Order
        +sell() Order
        +init()* void
        +next()* void
    }
    
    class SmaCross {
        +n1: int
        +n2: int
        +sma1: _Array
        +sma2: _Array
        +init() void
        +next() void
    }
    
    Strategy <|-- SmaCross
    
    note for Strategy "Base class from<br/>backtesting.backtesting"
    note for SmaCross "User-defined strategy<br/>Example from README.md"
```

**Diagram: Strategy Class Hierarchy**

### Strategy Component Mapping

This table maps conceptual components to their code entities in the `Strategy` class:

| Concept | Code Entity | Location | Purpose |
|---------|-------------|----------|---------|
| Strategy base | `Strategy` | [backtesting/backtesting.py]() | Abstract base class for all strategies [doc/examples/Quick Start User Guide.py:90]() |
| Indicator setup | `Strategy.init()` | [backtesting/backtesting.py]() | Precompute indicators in a vectorized manner [doc/examples/Quick Start User Guide.py:79]() |
| Trading logic | `Strategy.next()` | [backtesting/backtesting.py]() | Execute per-bar trading decisions [doc/examples/Quick Start User Guide.py:81-83]() |
| Data access | `Strategy.data` | [backtesting/backtesting.py]() | OHLC data accessible as attributes (Close, Open, etc.) [doc/examples/Quick Start User Guide.py:120-121]() |
| Indicator wrapper | `Strategy.I()` | [backtesting/backtesting.py]() | Wrap indicator functions for plotting and legend inference [doc/examples/Quick Start User Guide.py:123-125]() |
| Buy action | `Strategy.buy()` | [backtesting/backtesting.py]() | Create long position [doc/examples/Quick Start User Guide.py:110]() |
| Sell action | `Strategy.sell()` | [backtesting/backtesting.py]() | Create short position [doc/examples/Quick Start User Guide.py:116]() |
| Position info | `Strategy.position` | [backtesting/backtesting.py]() | Access current position to close or check status [doc/examples/Quick Start User Guide.py:109]() |

### The init() Method

The `init()` method is invoked before the strategy is run. Use it to precompute indicators in an efficient, vectorized manner [doc/examples/Quick Start User Guide.py:79]().

**Key characteristics:**
- Called once before the simulation begins.
- Full historical data series are available via `self.data` [doc/examples/Quick Start User Guide.py:145]().
- Indicators should be wrapped with `self.I()` to ensure they are plotted and their lengths are managed [doc/examples/Quick Start User Guide.py:123-125]().

### The next() Method

The `next()` method is called iteratively by the `Backtest` instance for each data point (row), simulating the incremental availability of candlestick bars [doc/examples/Quick Start User Guide.py:81-83]().

**Key characteristics:**
- Orders are executed on the next candle's **open** (or current candle's close if `trade_on_close=True`) [doc/examples/Quick Start User Guide.py:85-86]().
- In `next()`, the length of `self.data` and indicators is adjusted on each call to reflect only the "available" data [doc/examples/Quick Start User Guide.py:146-147]().
- Access values using negative indexing: `self.data.Close[-1]` is the current bar, `self.data.Close[-2]` is the previous bar [doc/examples/Quick Start User Guide.py:134-135]().

### Example Strategy Structure

```python
from backtesting import Strategy
from backtesting.lib import crossover

class SmaCross(Strategy):
    n1 = 10  # Parameters as class variables
    n2 = 20
    
    def init(self):
        # Precompute indicators
        self.sma1 = self.I(SMA, self.data.Close, self.n1)
        self.sma2 = self.I(SMA, self.data.Close, self.n2)
    
    def next(self):
        # Use crossover helper for cleaner logic
        if crossover(self.sma1, self.sma2):
            self.buy()
        elif crossover(self.sma2, self.sma1):
            self.sell()
```

**Sources:** [README.md:35-46](), [doc/examples/Quick Start User Guide.py:73-117]()

---

## Running a Backtest

The `Backtest` class orchestrates the simulation. Initialize it with OHLC data, your strategy class, and execution parameters [README.md:48-49]().

```mermaid
flowchart TB
    Init["Backtest Initialization"]
    Config["Configuration Parameters"]
    Run["Backtest.run()"]
    Simulation["Strategy Execution Loop"]
    Stats["Statistics Computation"]
    Return["Return pandas.Series"]
    
    Init --> Config
    Config --> Run
    Run --> Simulation
    
    subgraph Simulation["Simulation Loop"]
        direction TB
        InitCall["Call Strategy.init()"]
        BarLoop["For each data bar"]
        NextCall["Call Strategy.next()"]
        OrderExec["_Broker executes orders"]
        
        InitCall --> BarLoop
        BarLoop --> NextCall
        NextCall --> OrderExec
        OrderExec -.->|next bar| BarLoop
    end
    
    Simulation --> Stats
    Stats --> Return
```

**Diagram: Backtest Execution Flow**

### Backtest Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `data` | DataFrame | Required | OHLC data [README.md:48](). |
| `strategy` | Strategy class | Required | The user-defined strategy class [README.md:48](). |
| `cash` | float | 10000 | Initial capital. |
| `commission` | float | 0.0 | Commission as decimal (e.g., .002 for 0.2%) [README.md:48](). |
| `exclusive_orders` | bool | False | If True, new orders automatically close existing opposing positions [README.md:49](). |

### Basic Execution

```python
from backtesting import Backtest
bt = Backtest(GOOG, SmaCross, commission=.002, exclusive_orders=True)
stats = bt.run()
```

The `run()` method returns a `pandas.Series` containing performance statistics [README.md:50]().

**Sources:** [README.md:48-51](), [doc/examples/Quick Start User Guide.py:154-165]()

---

## Interpreting Results

The `Backtest.run()` method provides a comprehensive breakdown of strategy performance [README.md:56-92]().

### Key Performance Metrics

| Metric | Description |
|--------|-------------|
| `Start` / `End` | The time range of the simulation [README.md:57-58](). |
| `Equity Final [$]` | Final portfolio value [README.md:61](). |
| `Return [%]` | Percentage return over the period [README.md:63](). |
| `Sharpe Ratio` | Risk-adjusted return [README.md:68](). |
| `Max. Drawdown [%]` | Largest peak-to-trough decline [README.md:73](). |
| `# Trades` | Total number of closed trades [README.md:77](). |
| `Win Rate [%]` | Percentage of profitable trades [README.md:78](). |

### Internal Result Keys

The results Series includes metadata prefixed with an underscore for further inspection:

| Key | Type | Contains |
|-----|------|----------|
| `_strategy` | Strategy | The strategy instance used in the run [README.md:88](). |
| `_equity_curve` | DataFrame | Time-series of equity and drawdown [README.md:89](). |
| `_trades` | DataFrame | Detailed log of every trade (Entry, Exit, PnL) [README.md:90](). |

**Sources:** [README.md:56-92](), [doc/examples/Quick Start User Guide.py:166-228]()

---

## Visualization

The `Backtest.plot()` method generates an interactive Bokeh visualization [README.md:51]().

```mermaid
flowchart LR
    Plot["Backtest.plot()"]
    
    subgraph "Visualization Components"
        direction TB
        Price["Price Chart<br/>OHLC candlesticks"]
        Trades["Trade Markers<br/>Buy/Sell arrows"]
        Indicators["Indicators<br/>From Strategy.I()"]
        Equity["Equity Curve<br/>Portfolio value"]
        Drawdown["Drawdown<br/>Peak decline"]
        Volume["Volume<br/>Trading volume"]
    end
    
    Plot --> Price
    Plot --> Trades
    Plot --> Indicators
    Plot --> Equity
    Plot --> Drawdown
    Plot --> Volume
```

**Diagram: Plot Components**

Indicators wrapped in `self.I()` in the `init()` method are automatically superimposed on the price chart or plotted in separate subplots based on their values [doc/examples/Quick Start User Guide.py:123-125]().

**Sources:** [README.md:51](), [README.md:93](), [doc/examples/Quick Start User Guide.py:175-203]()

---

## Helper Functions

### crossover()

The `backtesting.lib.crossover()` function is a utility to detect when one series crosses above another. This is the preferred way to write signal logic as it is more readable than manual indexing [doc/examples/Quick Start User Guide.py:127-130]().

```python
from backtesting.lib import crossover

# Returns True if series1[-1] > series2[-1] and series1[-2] < series2[-2]
if crossover(self.sma1, self.sma2):
    self.buy()
```

**Sources:** [README.md:30](), [README.md:42-45](), [doc/examples/Quick Start User Guide.py:128-142]()

---

## Execution Sequence

The following diagram illustrates the interaction between the user, the backtest engine, and the strategy logic during a standard run.

```mermaid
sequenceDiagram
    participant User
    participant Backtest
    participant Strategy
    participant Broker as _Broker
    
    User->>Backtest: Initialize(data, StrategyClass)
    User->>Backtest: run()
    Backtest->>Strategy: init() (Precompute indicators)
    Strategy-->>Backtest: Indicators cached
    
    loop For each candle bar
        Backtest->>Strategy: next() (Check signals)
        alt Buy Signal
            Strategy->>Broker: buy()
        else Sell Signal
            Strategy->>Broker: sell()
        end
        Broker->>Broker: Execute orders on next bar Open
    end
    
    Backtest->>Backtest: Compute stats
    Backtest-->>User: Return results Series
    User->>Backtest: plot()
```

**Diagram: Method Call Sequence**

**Sources:** [README.md:28-52](), [doc/examples/Quick Start User Guide.py:73-117](), [doc/examples/Quick Start User Guide.py:154-165]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/__init__.py](backtesting/__init__.py)
- [backtesting/backtesting.py](backtesting/backtesting.py)

</details>



## Purpose and Scope

This document provides an architectural overview of the core components that constitute the `backtesting.py` framework. It describes the primary classes, their responsibilities, and how they interact to simulate trading strategies.

For detailed information about individual components, see:
- [Backtest Class](#2.1) — Detailed documentation of the `Backtest` class, its initialization parameters, `run()`, `optimize()`, and `plot()` methods.
- [Strategy Class](#2.2) — Comprehensive guide to the `Strategy` base class, implementing `init()` and `next()` methods, and accessing data.
- [Data Structures (_Data, _Array, _Indicator)](#2.3) — Explain internal data structures that provide optimized access to OHLC data and indicators.
- [Order, Trade & Position Classes](#2.4) — Document the `Order`, `Trade`, and `Position` classes that represent trading primitives.
- [Broker System](#2.5) — Explain the internal `_Broker` simulator that executes orders, manages margin, and handles commissions.

## Architectural Overview

The backtesting framework is built around six primary components that work together to simulate trading. The system uses a progressive revelation pattern where data is revealed bar-by-bar to the strategy to prevent look-ahead bias.

**Component Architecture**

```mermaid
graph TB
    subgraph "User Layer"
        UserStrategy["User Strategy<br/>(extends Strategy)"]
    end
    
    subgraph "Core Framework [backtesting/backtesting.py]"
        Backtest["Backtest<br/>Lines 1096-1753<br/>Orchestrator"]
        Strategy["Strategy<br/>Lines 41-323<br/>Abstract Base Class"]
        Broker["_Broker<br/>Lines 743-1094<br/>Execution Simulator"]
        
        subgraph "Trading Primitives"
            Order["Order<br/>Lines 403-558"]
            Trade["Trade<br/>Lines 560-741"]
            Position["Position<br/>Lines 346-397"]
        end
        
        subgraph "Data Access [_util.py]"
            Data["_Data<br/>OHLC Access Wrapper"]
            Indicator["_Indicator<br/>Computed Values"]
        end
    end
    
    UserStrategy -.->|"extends"| Strategy
    Backtest -->|"creates"| Broker
    Backtest -->|"instantiates"| Strategy
    Backtest -->|"wraps"| Data
    
    Strategy -->|"accesses"| Data
    Strategy -->|"declares"| Indicator
    Strategy -->|"places orders via"| Broker
    Strategy -->|"queries"| Position
    
    Broker -->|"manages"| Order
    Broker -->|"executes into"| Trade
    Broker -->|"aggregates"| Position
    
    Order -->|"fills into"| Trade
    Trade -->|"contributes to"| Position
```

**Sources:** [backtesting/backtesting.py:41-1753](), [backtesting/_util.py:1-100]()

## Component Responsibilities

| Component | Definition | Responsibility | User-Facing |
|-----------|------------|----------------|-------------|
| `Backtest` | [backtesting/backtesting.py:1096-1753]() | Orchestrates the entire simulation, manages data iteration, and invokes strategy methods. | Yes |
| `Strategy` | [backtesting/backtesting.py:41-323]() | Abstract base class for user-defined trading logic (`init` and `next`). | Yes (extend) |
| `_Broker` | [backtesting/backtesting.py:743-1094]() | Simulates order execution, manages cash, margin, and commissions. | No (internal) |
| `Order` | [backtesting/backtesting.py:403-558]() | Represents a pending order with price levels (limit, stop, sl, tp). | Yes |
| `Trade` | [backtesting/backtesting.py:560-741]() | Represents an active or closed position with entry/exit details. | Yes |
| `Position` | [backtesting/backtesting.py:346-397]() | Aggregates all active trades to provide current position status. | Yes |
| `_Data` | [backtesting/_util.py:284-350]() | Optimized wrapper for OHLC data with progressive revelation. | No (internal) |
| `_Indicator` | [backtesting/_util.py:353-375]() | Array wrapper for computed indicator values. | No (internal) |

## Component Relationships

**Class Diagram**

```mermaid
classDiagram
    class Backtest {
        +DataFrame _data
        +Type~Strategy~ _strategy
        +partial _broker
        +run(**kwargs) Series
        +optimize(**kwargs) Series
        +plot() None
    }
    
    class Strategy {
        <<abstract>>
        +_Broker _broker
        +_Data _data
        +dict _params
        +init()* void
        +next()* void
        +I(func) ndarray
        +buy() Order
        +sell() Order
        +Property equity float
        +Property data _Data
        +Property position Position
        +Property orders Tuple
        +Property trades Tuple
    }
    
    class _Broker {
        +_Data _data
        +float _cash
        +List~Order~ orders
        +List~Trade~ trades
        +Position position
        +List~Trade~ closed_trades
        +new_order() Order
        +next() void
        -_process_orders() void
        -_open_trade() void
        -_close_trade() void
    }
    
    class Order {
        +float size
        +float limit
        +float stop
        +float sl
        +float tp
        +object tag
        +cancel() void
        +Property is_long bool
        +Property is_contingent bool
    }
    
    class Trade {
        +int size
        +float entry_price
        +float exit_price
        +int entry_bar
        +int exit_bar
        +object tag
        +close(portion) void
        +Property pl float
        +Property sl float
        +Property tp float
    }
    
    class Position {
        +Property size float
        +Property pl float
        +Property is_long bool
        +Property is_short bool
        +close(portion) void
    }
    
    Backtest "1" --> "1" _Broker : creates
    Backtest "1" --> "1" Strategy : instantiates
    Strategy "1" --> "1" _Broker : uses
    Strategy "1" --> "1" Position : queries
    _Broker "1" --> "1" Position : manages
    _Broker "1" --> "*" Order : holds
    _Broker "1" --> "*" Trade : holds
    Order "1" --> "0..1" Trade : parent_trade
    Position "1" --> "*" Trade : aggregates
```

**Sources:** [backtesting/backtesting.py:41-323](), [backtesting/backtesting.py:346-397](), [backtesting/backtesting.py:403-558](), [backtesting/backtesting.py:560-741](), [backtesting/backtesting.py:743-1094](), [backtesting/backtesting.py:1096-1753]()

## Execution Flow

The `Backtest.run()` method initiates the main simulation loop. It first computes indicators in `Strategy.init()` using the full dataset, then iterates through each bar, updating the `_Broker` and calling `Strategy.next()`.

**Backtest Execution Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Backtest
    participant Strategy
    participant _Broker
    participant _Data
    participant Order
    participant Trade
    
    User->>Backtest: __init__(data, StrategyClass, cash, ...)
    User->>Backtest: run(**params)
    
    Backtest->>_Data: _Data(dataframe)
    Backtest->>_Broker: _Broker(data, cash, ...)
    Backtest->>Strategy: StrategyClass(broker, data, params)
    
    Backtest->>Strategy: init()
    Strategy->>Strategy: I(SMA, data.Close, 20)
    Strategy-->>Backtest: indicators declared
    
    loop For each bar (start to len(data))
        Backtest->>_Data: _set_length(i + 1)
        Backtest->>_Broker: next()
        _Broker->>_Broker: _process_orders()
        
        loop For each Order in orders
            _Broker->>Order: check stop/limit hit
            alt Order fills
                _Broker->>Trade: _open_trade() or _close_trade()
                Trade-->>_Broker: trade created/closed
            end
        end
        
        _Broker-->>Backtest: equity updated
        
        Backtest->>Strategy: next()
        Strategy->>Strategy: trading logic
        
        alt Buy signal
            Strategy->>_Broker: buy(size, limit, sl, tp)
            _Broker->>Order: new Order created
            Order-->>Strategy: order reference
        end
        
        alt Close signal
            Strategy->>Trade: close()
            Trade->>_Broker: place close order
        end
    end
    
    Backtest->>Backtest: compute_stats(trades, equity)
    Backtest-->>User: pd.Series (results)
```

**Sources:** [backtesting/backtesting.py:1256-1369]()

## Component Initialization

The `Backtest` class serves as the factory for other components, passing configuration from its `__init__` method down to the `_Broker` and `Strategy`.

**Initialization Parameters**

```mermaid
graph LR
    subgraph "Backtest.__init__() [Lines 1180-1255]"
        BT_data["data: DataFrame<br/>OHLC + custom cols"]
        BT_strategy["strategy: Type[Strategy]<br/>Strategy subclass"]
        BT_cash["cash: float = 10_000"]
        BT_spread["spread: float = 0.0"]
        BT_commission["commission: float | tuple | callable"]
        BT_margin["margin: float = 1.0"]
        BT_flags["trade_on_close<br/>hedging<br/>exclusive_orders<br/>finalize_trades"]
    end
    
    subgraph "Strategy.__init__() [Lines 49-53]"
        ST_broker["broker: _Broker<br/>(provided by Backtest)"]
        ST_data["data: _Data<br/>(wrapped DataFrame)"]
        ST_params["params: dict<br/>(optimization params)"]
    end
    
    subgraph "_Broker.__init__() [Lines 744-774]"
        BR_data["data: _Data"]
        BR_cash["cash: float"]
        BR_commission["commission: callable"]
        BR_spread["spread: float"]
        BR_margin["margin: float"]
        BR_flags["trade_on_close<br/>hedging<br/>exclusive_orders"]
    end
    
    BT_data --> ST_data
    BT_strategy --> ST_broker
    BT_cash --> BR_cash
    BT_spread --> BR_spread
    BT_commission --> BR_commission
    BT_margin --> BR_margin
```

**Sources:** [backtesting/backtesting.py:49-53, 744-774, 1180-1255]()

## Key Design Patterns

### Progressive Data Revelation
To prevent look-ahead bias, the `_Data` wrapper (and the `_Indicator` arrays derived from it) hides future data points during the `Strategy.next()` loop.
- In `Strategy.init()`: Full data access is allowed for vectorized indicator computation [backtesting/backtesting.py:1262-1270]().
- In `Strategy.next()`: The internal `_Data._set_length(i + 1)` call restricts access to only the current and past bars [backtesting/backtesting.py:1306-1308]().

### Broker as Mediator
The `Strategy` does not execute trades directly. It places orders via the `_Broker` [backtesting/backtesting.py:216-268](). The `_Broker` manages the state of `orders`, `trades`, and `cash`, ensuring that margin requirements and commissions are correctly applied before a trade is opened [backtesting/backtesting.py:871-1041]().

### Shared Memory for Optimization
When running `Backtest.optimize()`, the framework can utilize a `SharedMemoryManager` to avoid copying large DataFrames between processes, significantly improving performance for large datasets [backtesting/backtesting.py:1632-1641]().

**Sources:** [backtesting/backtesting.py:216-268, 871-1041, 1262-1270, 1306-1308, 1632-1641](), [backtesting/_util.py:284-350]()

---

# Page: Backtest Class

# Backtest Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/__init__.py](backtesting/__init__.py)
- [backtesting/backtesting.py](backtesting/backtesting.py)

</details>



## Purpose

The `Backtest` class is the core component of `backtesting.py` that allows you to simulate and evaluate trading strategies on historical price data. It provides the infrastructure for testing strategies before deployment with real capital by simulating order execution, tracking positions, calculating equity, and generating performance metrics.

Sources: [backtesting/backtesting.py:1084-1166]()

## Overview

The `Backtest` class connects the different components of the backtesting system. It handles the preparation of price data, instantiates the user-defined `Strategy`, simulates the trading process through the internal `_Broker` system, and computes performance statistics.

### Core Workflow

```mermaid
flowchart TD
    Data["Historical OHLCV Data (pd.DataFrame)"] --> Backtest["backtesting.backtesting.Backtest"]
    Strategy["Strategy Class (subclass of Strategy)"] --> Backtest
    
    Backtest --> Run["Backtest.run()"]
    Backtest --> Optimize["Backtest.optimize()"]
    Backtest --> Plot["Backtest.plot()"]
    
    Run --> Stats["Performance Statistics (pd.Series)"]
    Optimize --> OptimalParams["Optimal Parameters"]
    Plot --> Visualization["Interactive Visualization (Bokeh)"]
```

Sources: [backtesting/backtesting.py:1243-1351](), [backtesting/backtesting.py:1353-1604](), [backtesting/backtesting.py:1625-1733]()

## Initialization Parameters

The `Backtest` constructor accepts several parameters to configure the simulation environment:

```python
Backtest(data, strategy, *, cash=10_000, spread=.0, commission=.0, margin=1.,
         trade_on_close=False, hedging=False, exclusive_orders=False, finalize_trades=False)
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `data` | `pd.DataFrame` | (required) | Historical OHLCV data. |
| `strategy` | `Type[Strategy]` | (required) | Trading strategy class (not instance). |
| `cash` | `float` | 10,000 | Initial cash. |
| `spread` | `float` | 0.0 | Bid-ask spread as fraction of price. |
| `commission` | `float`, `tuple`, `callable` | 0.0 | Trading commission. |
| `margin` | `float` | 1.0 | Required margin ratio (1/leverage). |
| `trade_on_close` | `bool` | `False` | Whether to fill market orders at current bar's close. |
| `hedging` | `bool` | `False` | Whether to allow simultaneous long and short positions. |
| `exclusive_orders` | `bool` | `False` | Whether new orders auto-close existing positions. |
| `finalize_trades` | `bool` | `False` | Whether to close active trades at backtest end. |

Sources: [backtesting/backtesting.py:1084-1242]()

### Data Parameter Requirements

The `data` parameter must be a pandas `DataFrame` with these columns:
- `Open`, `High`, `Low`, `Close`
- `Volume` (Optional, will be filled with `NaN` if missing [backtesting/backtesting.py:1208-1210]())

The `DataFrame` index can be either a `DatetimeIndex` or a monotonic range index. If any OHLC values are missing (`NaN`), an error is raised [backtesting/backtesting.py:1219-1223]().

## Primary Methods

### run()

Executes the backtest simulation and returns detailed performance statistics.

```python
run(**kwargs) -> pd.Series
```

Any keyword arguments are passed as parameters to the strategy [backtesting/backtesting.py:1252-1254]().

#### Return Value

The `run()` method returns a pandas `Series` with comprehensive performance metrics computed by `_stats.compute_stats` [backtesting/backtesting.py:1347-1351]().

| Metric | Description |
|---|---|
| `Equity Final [$]` | Final portfolio value. |
| `Return [%]` | Overall return percentage. |
| `Sharpe Ratio` | Risk-adjusted return. |
| `Max. Drawdown [%]` | Maximum peak-to-trough decline. |
| `# Trades` | Number of trades executed. |
| `_equity_curve` | Equity curve DataFrame. |
| `_trades` | Trade details DataFrame. |

Sources: [backtesting/backtesting.py:1243-1351](), [backtesting/_stats.py:381-541]()

### optimize()

Optimizes strategy parameters to find the best combination using grid search or SAMBO (Sequential Model-Based Optimization).

```python
optimize(*, maximize='SQN', method='grid', max_tries=None, constraint=None, 
         return_heatmap=False, return_optimization=False, random_state=None, 
         **kwargs) -> Union[pd.Series, Tuple]
```

Parameters to optimize are passed as keyword arguments with iterables of possible values [backtesting/backtesting.py:1413-1416]().

#### Parallel Execution
Optimization utilizes `backtesting.Pool` for parallel processing [backtesting/backtesting.py:1515-1531](). On Linux, it defaults to `fork` for performance, while on Windows/macOS it may use thread-based parallelism or require a `__main__` guard for `spawn` [backtesting/__init__.py:75-95]().

Sources: [backtesting/backtesting.py:1353-1604](), [backtesting/__init__.py:75-95]()

### plot()

Creates an interactive visualization of the backtest results using Bokeh.

```python
plot(*, results=None, filename=None, plot_width=None, plot_equity=True, 
    plot_return=False, plot_pl=True, plot_volume=True, plot_drawdown=False, 
    plot_trades=True, smooth_equity=False, relative_equity=True, superimpose=True, 
    resample=True, reverse_indicators=False, show_legend=True, open_browser=True)
```

Sources: [backtesting/backtesting.py:1625-1733](), [backtesting/_plotting.py:1-10]()

## Internal Processing Flow

The following diagram illustrates how the `Backtest` class coordinates between different components during the simulation loop.

```mermaid
sequenceDiagram
    participant User
    participant Backtest as "backtesting.backtesting.Backtest"
    participant Strategy as "backtesting.backtesting.Strategy"
    participant Broker as "backtesting.backtesting._Broker"
    participant Stats as "backtesting._stats.compute_stats"
    
    User->>Backtest: run(param=val)
    
    Backtest->>Broker: Initialize _Broker(cash, commission, ...)
    Backtest->>Strategy: Instantiate Strategy(broker, data, params)
    Backtest->>Strategy: Strategy.init()
    Strategy-->>Backtest: Declare Indicators via Strategy.I()
    
    loop For each bar (index i)
        Backtest->>Broker: _Broker.next()
        Note over Broker: Process Orders, Close Trades
        Backtest->>Strategy: Strategy.next()
        Note over Strategy: Logic: self.buy(), self.sell()
        Strategy->>Broker: _Broker.new_order()
    end
    
    Backtest->>Stats: compute_stats(...)
    Stats-->>Backtest: Results Series
    
    Backtest-->>User: Return statistics
```

Sources: [backtesting/backtesting.py:1293-1351]()

## Component Integration

The `Backtest` class serves as the orchestrator for the trading primitives.

```mermaid
graph TD
    subgraph "Backtest Orchestrator"
        BT["backtesting.backtesting.Backtest"]
    end
    
    subgraph "Strategy Logic"
        S["backtesting.backtesting.Strategy"]
        I["backtesting._util._Indicator"]
    end
    
    subgraph "Execution Engine"
        B["backtesting.backtesting._Broker"]
        O["backtesting.backtesting.Order"]
        T["backtesting.backtesting.Trade"]
        P["backtesting.backtesting.Position"]
    end
    
    BT --> S
    BT --> B
    S --> |"self.I()"| I
    S --> |"self.buy()"| B
    B --> O
    B --> T
    B --> P
    S --> |"self.position"| P
```

Sources: [backtesting/backtesting.py:41-410](), [backtesting/backtesting.py:734-1083](), [backtesting/backtesting.py:1084-1242]()

## Internal Execution Details

When `run()` is called:
1. **Data Wrapping**: OHLCV data is wrapped in `_Data` for optimized access [backtesting/backtesting.py:1287-1291]().
2. **Broker Setup**: A `_Broker` instance is created with the specified `cash`, `commission`, `margin`, etc [backtesting/backtesting.py:1293-1297]().
3. **Strategy Initialization**: The `Strategy` class is instantiated and `init()` is called. Indicators declared via `self.I()` are computed [backtesting/backtesting.py:1299-1301]().
4. **Warmup Period**: The simulation skips bars until all indicators have non-NaN values (determined by `_indicator_warmup_nbars`) [backtesting/backtesting.py:1303-1308]().
5. **Main Loop**: The engine iterates through bars. In each step:
    - It updates the current price and time [backtesting/backtesting.py:1316-1323]().
    - It calls `_Broker.next()` to execute pending orders or close trades [backtesting/backtesting.py:1325]().
    - It calls `Strategy.next()` where user logic resides [backtesting/backtesting.py:1326]().
6. **Finalization**: If `finalize_trades` is True, remaining trades are closed at the last available price [backtesting/backtesting.py:1330-1331]().

Sources: [backtesting/backtesting.py:1243-1351]()

## Limitations

- **Bar-Level Simulation**: Simulation occurs at the granularity of the input data bars (e.g., Daily, 1H). Intrabar price action is not simulated [backtesting/backtesting.py:1127-1139]().
- **Next-Bar Execution**: By default, orders are filled at the *next* bar's `Open` price unless `trade_on_close` is enabled [backtesting/backtesting.py:1127-1132]().
- **Liquidity**: The engine assumes infinite liquidity; orders are always filled at the specified price (plus spread/commission) regardless of size [backtesting/backtesting.py:843-851]().

Sources: [backtesting/backtesting.py:1127-1139](), [backtesting/backtesting.py:843-851]()

---

# Page: Strategy Class

# Strategy Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backtesting/backtesting.py](backtesting/backtesting.py)

</details>



## Purpose and Scope

This page documents the `Strategy` base class, the core abstraction for defining trading logic in `backtesting.py`. The `Strategy` class provides the interface between user-defined trading rules and the backtesting engine's execution simulator.

**Scope**: This page covers the `Strategy` class structure, lifecycle, methods, and patterns for implementing trading strategies. For information about running strategies, see [Backtest Class](#2.1). For specialized strategy implementations, see [Built-in Strategy Types](#3.1). For indicator usage, see [Technical Indicators](#3.2).

**Sources**: [backtesting/backtesting.py:41-48](), [backtesting/backtesting.py:49-322]()

---

## Overview

The `Strategy` class is an abstract base class that users must extend to define custom trading strategies. It provides:

- **Lifecycle hooks**: `init()` for vectorized precomputation and `next()` for iterative decision-making.
- **Data access**: Read-only access to OHLC data through `self.data`.
- **Indicator management**: The `I()` method for declaring and wrapping indicators.
- **Order execution**: `buy()` and `sell()` methods for placing orders.
- **State inspection**: Properties for accessing current position, orders, and trades.

| Component | Description | Access Pattern |
|-----------|-------------|----------------|
| `data` | OHLC price data with custom columns | `self.data.Close`, `self.data.Volume` |
| `position` | Current position state | `self.position.size`, `self.position.is_long` |
| `orders` | Pending orders awaiting execution | `self.orders` (tuple) |
| `trades` | Active open trades | `self.trades` (tuple) |
| `closed_trades` | Historical settled trades | `self.closed_trades` (tuple) |
| `equity` | Current account value | `self.equity` (float) |

**Sources**: [backtesting/backtesting.py:41-48](), [backtesting/backtesting.py:270-322]()

---

## Strategy Architecture

```mermaid
graph TB
    subgraph "User Implementation"
        UserStrategy["UserStrategy<br/>(extends Strategy)"]
        UserInit["init()<br/>Vectorized indicator<br/>computation"]
        UserNext["next()<br/>Iterative trading<br/>decisions"]
    end
    
    subgraph "Strategy Base Class"
        Strategy["Strategy<br/>backtesting.backtesting.Strategy"]
        I["I()<br/>Indicator wrapper"]
        Buy["buy()"]
        Sell["sell()"]
        Data["data property<br/>_Data instance"]
        Position["position property<br/>Position instance"]
        Equity["equity property"]
    end
    
    subgraph "Internal Systems"
        Broker["_Broker"]
        DataObj["_Data<br/>OHLC access"]
        PositionObj["Position"]
        OrderObj["Order"]
        TradeObj["Trade"]
    end
    
    UserStrategy --> Strategy
    UserInit -.-> I
    UserInit -.-> Data
    UserNext -.-> Data
    UserNext -.-> Buy
    UserNext -.-> Sell
    UserNext -.-> Position
    
    Strategy --> Broker
    Strategy --> DataObj
    Strategy --> PositionObj
    
    Buy --> Broker
    Sell --> Broker
    Data --> DataObj
    Position --> PositionObj
    
    Broker --> OrderObj
    Broker --> TradeObj
    
    I -.->|"stores"| Indicators["_indicators list"]
```

**Sources**: [backtesting/backtesting.py:41-53](), [backtesting/backtesting.py:77-179](), [backtesting/backtesting.py:216-268](), [backtesting/backtesting.py:270-322]()

---

## Strategy Lifecycle

```mermaid
sequenceDiagram
    participant Backtest
    participant Strategy
    participant Broker
    participant Data
    
    Note over Backtest: Backtest.run() called
    
    Backtest->>Strategy: __init__(broker, data, params)
    activate Strategy
    Strategy->>Strategy: _check_params(params)
    deactivate Strategy
    
    Backtest->>Strategy: init()
    activate Strategy
    Note over Strategy: Full data available<br/>Vectorized computation
    Strategy->>Strategy: I(SMA, data.Close, n)
    Strategy->>Data: Access full arrays
    deactivate Strategy
    
    loop For each bar (after warmup)
        Backtest->>Data: _set_length(i+1)
        Note over Data: Reveal data up to bar i
        
        Backtest->>Broker: next()
        activate Broker
        Note over Broker: Execute pending orders
        deactivate Broker
        
        Backtest->>Strategy: next()
        activate Strategy
        Note over Strategy: Incremental data<br/>array[-1] is current bar
        Strategy->>Data: Read current values
        alt Buy signal
            Strategy->>Broker: buy()
        else Sell signal
            Strategy->>Broker: sell()
        end
        deactivate Strategy
    end
```

**Sources**: [backtesting/backtesting.py:49-53](), [backtesting/backtesting.py:65-75](), [backtesting/backtesting.py:1306-1355]()

---

## Data Access Patterns

### The `self.data` Property

The `data` property provides access to OHLC data through a specialized `_Data` object. It presents a "windowed" view of the data that expands as the backtest progresses through bars.

| Context | Behavior | Array Length | Use Case |
|---------|----------|--------------|----------|
| `init()` | Full data available | Complete dataset | Vectorized indicator computation |
| `next()` | Incremental revelation | Up to current bar `i` | Iterative decision logic |

```mermaid
graph LR
    subgraph "In init()"
        InitData["self.data<br/>Full length"]
        InitClose["self.data.Close<br/>[0...N]"]
        InitData --> InitClose
    end
    
    subgraph "In next() at bar i"
        NextData["self.data<br/>Length = i+1"]
        NextClose["self.data.Close<br/>[0...i]"]
        CurrentBar["self.data.Close[-1]<br/>Current bar"]
        NextData --> NextClose
        NextClose --> CurrentBar
    end
    
    subgraph "_Data Structure"
        DataClass["_Data class<br/>_util.py"]
        CloseArray["Close: _Array"]
        OpenArray["Open: _Array"]
        HighArray["High: _Array"]
        LowArray["Low: _Array"]
        VolumeArray["Volume: _Array"]
        
        DataClass --> CloseArray
        DataClass --> OpenArray
        DataClass --> HighArray
        DataClass --> LowArray
        DataClass --> VolumeArray
    end
```

**Key Methods and Properties**:

| Member | Type | Description |
|--------|------|-------------|
| `self.data.Close` | `_Array` | Closing prices (numpy array) |
| `self.data.Open` | `_Array` | Opening prices |
| `self.data.High` | `_Array` | High prices |
| `self.data.Low` | `_Array` | Low prices |
| `self.data.Volume` | `_Array` | Trading volume |
| `self.data.index` | `pd.Index` | Datetime or range index |
| `self.data.pip` | `float` | Smallest price unit (calculated from data) |

**Sources**: [backtesting/backtesting.py:276-302](), [backtesting/_util.py:417-512]()

---

## Indicator Declaration with `I()`

The `I()` method wraps indicator functions for automatic management and plotting.

### Method Signature

```python
def I(self, func: Callable, *args,
      name=None, plot=True, overlay=None, 
      color=None, scatter=False, **kwargs) -> np.ndarray
```

**Sources**: [backtesting/backtesting.py:77-179]()

### Indicator Workflow

```mermaid
graph TB
    UserFunc["User Indicator Function<br/>e.g., SMA(values, n)"]
    IMethod["Strategy.I()"]
    Compute["Execute func(*args, **kwargs)"]
    Validate["Validate output<br/>- Check length matches data<br/>- Ensure numpy array"]
    Wrap["Wrap in _Indicator"]
    Store["Append to self._indicators"]
    Return["Return _Indicator<br/>(acts like numpy array)"]
    
    UserFunc --> IMethod
    IMethod --> Compute
    Compute --> Validate
    Validate --> Wrap
    Wrap --> Store
    Store --> Return
```

**Sources**: [backtesting/backtesting.py:77-179]()

### Indicator Behavior
- **Vectorization**: `I()` executes the indicator function once over the full dataset during `init()`.
- **Slicing**: During `next()`, the returned array is automatically sliced to match the current bar index, mimicking real-time data revelation.
- **Warm-up**: If an indicator returns `NaN` values (common for rolling windows), the backtest execution starts only at the first bar where all indicators have non-NaN values.

**Sources**: [backtesting/backtesting.py:120-126](), [backtesting/backtesting.py:178-179](), [backtesting/backtesting.py:1314-1318]()

---

## Order Placement

### `buy()` and `sell()` Methods

The `buy()` and `sell()` methods are used to issue orders. They return an `Order` object.

| Parameter | Type | Description |
|-----------|------|-------------|
| `size` | `float` | Amount to trade. If < 1, treated as fraction of equity. If >= 1, absolute units. |
| `limit` | `float` | Price for limit orders. |
| `stop` | `float` | Price for stop orders. |
| `sl` | `float` | Stop-loss price. |
| `tp` | `float` | Take-profit price. |
| `tag` | `object` | Arbitrary user-defined tag for tracking. |

**Sources**: [backtesting/backtesting.py:216-268]()

### Order Types

- **Market Order**: Default when `limit` and `stop` are `None`. Executes at next bar's Open.
- **Limit Order**: Executes if price hits `limit`.
- **Stop Order**: Executes if price hits `stop`.
- **Stop-Limit Order**: Triggered by `stop`, executes at `limit`.

**Sources**: [backtesting/backtesting.py:216-268]()

---

## Position and Trade Management

### Position Property

The `self.position` property provides aggregate information about the current holding.

```mermaid
graph LR
    subgraph "Position Properties"
        Size["size: float<br/>Total position size"]
        PL["pl: float<br/>Total unrealized P/L"]
        IsLong["is_long: bool"]
        IsShort["is_short: bool"]
        Close["close()<br/>Close all trades"]
    end
```

**Sources**: [backtesting/backtesting.py:346-397]()

### Trade Access
- `self.trades`: A tuple of currently open `Trade` objects.
- `self.closed_trades`: A tuple of already closed `Trade` objects.

**Sources**: [backtesting/backtesting.py:315-322]()

---

## Strategy Parameters

Parameters are defined as **class variables**. This allows the `Backtest.optimize()` method to find and modify them.

```python
class MyStrategy(Strategy):
    n1 = 10  # Default value
    n2 = 20
    
    def init(self):
        # Parameters are available as instance variables
        self.sma1 = self.I(SMA, self.data.Close, self.n1)
```

**Validation**: The `_check_params` method ensures that any parameters passed during instantiation (e.g., by the optimizer) already exist as class variables. This prevents silent typos.

**Sources**: [backtesting/backtesting.py:53](), [backtesting/backtesting.py:65-75]()

---

## Strategy Properties Summary

| Property | Type | Access | Description |
|----------|------|--------|-------------|
| `data` | `_Data` | Read-only | OHLC data (and custom columns) |
| `equity` | `float` | Read-only | Current account equity (cash + unrealized P/L) |
| `position` | `Position` | Read-only | Aggregate position state |
| `orders` | `Tuple[Order]` | Read-only | Pending orders |
| `trades` | `Tuple[Trade]` | Read-only | Open trades |
| `closed_trades` | `Tuple[Trade]` | Read-only | Historical trades |

**Sources**: [backtesting/backtesting.py:270-322]()

---

## Error Handling

- **AttributeError**: Raised if `next()` or `init()` attempts to access a parameter that wasn't defined as a class variable.
- **RuntimeError**: Raised if an indicator function passed to `I()` fails.
- **ValueError**: Raised if an indicator returned by `I()` does not match the length of the price data.

**Sources**: [backtesting/backtesting.py:67-73](), [backtesting/backtesting.py:145-146](), [backtesting/backtesting.py:164-168]()

---

# Page: Data Structures (_Data, _Array, _Indicator)

# Data Structures (_Data, _Array, _Indicator)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/_util.py](backtesting/_util.py)
- [backtesting/backtesting.py](backtesting/backtesting.py)

</details>



## Purpose and Scope

This document describes the internal data structures that provide optimized access to OHLC data and indicator values in the `backtesting.py` framework. These structures (`_Data`, `_Array`, and `_Indicator`) are implementation details that enable efficient strategy execution while maintaining a convenient API.

For information about using these structures in your strategies, see [Strategy Class](). For details on how indicators are declared and managed, see [Technical Indicators]().

**Sources:** [backtesting/_util.py:1-249](), [backtesting/backtesting.py:27-31]()

---

## Overview

The backtesting framework uses three interconnected data structures to balance performance and convenience:

```mermaid
graph TB
    subgraph "User-Facing API"
        Strategy["Strategy Class"]
        StrategyData["self.data property"]
        StrategyI["self.I() method"]
    end
    
    subgraph "Internal Data Structures"
        Data["_Data<br/>OHLC accessor"]
        Array["_Array<br/>Enhanced ndarray"]
        Indicator["_Indicator<br/>Indicator array"]
    end
    
    subgraph "Base Types"
        DataFrame["pd.DataFrame<br/>Input data"]
        ndarray["np.ndarray<br/>Numeric arrays"]
    end
    
    Strategy --> StrategyData
    Strategy --> StrategyI
    
    StrategyData --> Data
    StrategyI --> Indicator
    
    Data --> Array
    Indicator --> Array
    Array --> ndarray
    
    DataFrame --> Data
    
    style Data stroke-width:2px
    style Array stroke-width:2px
    style Indicator stroke-width:2px
```

**Purpose of Each Structure:**

| Structure | Purpose | Primary Use Case |
|-----------|---------|------------------|
| `_Array` | Base enhanced `np.ndarray` with metadata | Carry `.name` and `._opts` through operations |
| `_Indicator` | Specialized `_Array` for indicator values | Store computed indicator arrays with visualization options |
| `_Data` | Efficient OHLC data accessor | Provide gradual data revelation in `Strategy.next()` |

**Sources:** [backtesting/_util.py:96-249](), [backtesting/backtesting.py:41-52]()

---

## _Array: Enhanced NumPy Array

`_Array` extends `np.ndarray` to carry metadata through array operations. This is essential for maintaining indicator names and plotting options during the lifecycle of a backtest.

### Class Definition

```mermaid
classDiagram
    class ndarray {
        <<numpy>>
        +shape
        +dtype
        +__getitem__()
    }
    
    class _Array {
        +name: str
        +_opts: dict
        +s: pd.Series
        +df: pd.DataFrame
        +__new__(array, name, **kwargs)
        +__array_finalize__(obj)
        +__bool__()
        +__float__()
        +to_series()
    }
    
    ndarray <|-- _Array
```

### Key Features

**1. Metadata Preservation**

The class preserves `.name` and `._opts` dictionary across NumPy operations using `__array_finalize__` [backtesting/_util.py:96-111]():

```python
class _Array(np.ndarray):
    def __new__(cls, array, *, name=None, **kwargs):
        obj = np.asarray(array).view(cls)
        obj.name = name or array.name
        obj._opts = kwargs
        return obj

    def __array_finalize__(self, obj):
        if obj is not None:
            self.name = getattr(obj, 'name', '')
            self._opts = getattr(obj, '_opts', {})
```

The `._opts` dictionary typically stores:
- `index`: pandas Index for time-series operations
- `plot`: whether to plot this array
- `overlay`: whether to overlay on price chart
- `color`: plot color specification
- `scatter`: whether to use scatter plot

**2. Convenient Accessors**

Provides conversion methods to standard pandas types [backtesting/_util.py:134-150]():

| Accessor | Returns | Description |
|----------|---------|-------------|
| `.s` | `pd.Series` | Convert to pandas Series with appropriate index |
| `.df` | `pd.DataFrame` | Convert to pandas DataFrame |
| `.__bool__()` | `bool` | Returns boolean value of the last element |
| `.__float__()` | `float` | Returns float value of the last element |

The `.__bool__()` and `.__float__()` methods enable natural syntax in strategies, such as `if self.data.Close > self.sma:` [backtesting/_util.py:122-132]().

**3. Pickle Support**

Custom serialization ensures metadata survives parallel processing and shared memory operations [backtesting/_util.py:114-120]():

```python
def __reduce__(self):
    value = super().__reduce__()
    return value[:2] + (value[2] + (self.__dict__,),)

def __setstate__(self, state):
    self.__dict__.update(state[-1])
    super().__setstate__(state[:-1])
```

**Sources:** [backtesting/_util.py:96-150]()

---

## _Indicator: Specialized Array for Indicators

`_Indicator` is a subclass of `_Array` that identifies arrays as indicators [backtesting/_util.py:152-153]():

```python
class _Indicator(_Array):
    pass
```

### Purpose

While structurally identical to `_Array`, the separate type enables the framework to:

1. **Type checking** to distinguish indicators from regular OHLC arrays [backtesting/_util.py:81-84]().
2. **Filtering** in optimization and performance metric calculations.
3. **Warmup detection** to skip bars where indicators are NaN [backtesting/_util.py:87-93]().

### Creation in Strategy.I()

Indicators are registered through `Strategy.I()` [backtesting/backtesting.py:77-179]():

```mermaid
sequenceDiagram
    participant S as "Strategy"
    participant I as "Strategy.I()"
    participant F as "Indicator Function"
    participant Ind as "_Indicator"
    
    S->>I: I(func, *args, **kwargs)
    I->>F: func(*args, **kwargs)
    F-->>I: np.ndarray or pd.DataFrame
    I->>I: Validate shape & length
    I->>I: Determine overlay heuristic
    I->>Ind: _Indicator(value, name, plot, overlay, ...)
    Ind-->>S: Return indicator array
    I->>S: Append to self._indicators
```

The method performs validation to ensure indicator arrays match the input data length [backtesting/backtesting.py:164-169]():

```python
if not is_arraylike or not 1 <= value.ndim <= 2 or value.shape[-1] != len(self._data.Close):
    raise ValueError(
        'Indicators must return (optionally a tuple of) numpy.arrays of same '
        f'length as `data` (data shape: {self._data.Close.shape}; indicator "{name}" '
        f'shape: {getattr(value, "shape", "")}, returned value: {value})')
```

**Sources:** [backtesting/_util.py:152-153](), [backtesting/backtesting.py:77-179]()

---

## _Data: OHLC Data Accessor

`_Data` is the core data structure providing efficient access to OHLC data while simulating gradual data revelation during backtesting.

### Architecture

```mermaid
graph TB
    subgraph "Internal State"
        df["__df: pd.DataFrame<br/>Complete data"]
        len["__len: int<br/>Current visible length"]
        arrays["__arrays: Dict[str, _Array]<br/>Full column arrays"]
        cache["__cache: Dict[str, _Array]<br/>Visible sliced arrays"]
    end
    
    subgraph "Public Interface"
        props["Properties:<br/>Open, High, Low,<br/>Close, Volume, index"]
        getitem["__getitem__(col)"]
        getattr["__getattr__(col)"]
        dfprop["df property"]
        pipprop["pip property"]
    end
    
    subgraph "Lifecycle Methods"
        init["__init__(df)"]
        update["_update()"]
        setlength["_set_length(n)"]
    end
    
    init --> df
    init --> update
    update --> arrays
    
    setlength --> len
    setlength --> cache
    
    props --> getitem
    getattr --> getitem
    getitem --> cache
    cache --> arrays
    
    dfprop --> df
    dfprop --> len
```

### Key Design Decisions

**1. Array Caching for Performance**

The `__get_array()` method caches sliced views of the full data arrays [backtesting/_util.py:213-217]():

```python
def __get_array(self, key) -> _Array:
    arr = self.__cache.get(key)
    if arr is None:
        arr = self.__cache[key] = cast(_Array, self.__arrays[key][:self.__len])
    return arr
```

This avoids redundant slicing operations when multiple components (e.g., indicators and strategy logic) access the same column in a single iteration.

**2. Gradual Data Revelation**

The `_set_length()` method controls the "visible" horizon of the data [backtesting/_util.py:180-182]():

```python
def _set_length(self, length):
    self.__len = length
    self.__cache.clear()
```

- **Strategy.init()**: Data has full length for vectorized computations.
- **Strategy.next()**: Data is restricted to `[:i+1]`, where `i` is the current bar index.

**3. Efficient Property Access**

OHLCV columns are exposed as properties for speed and IDE support [backtesting/_util.py:219-241]():

```python
@property
def Open(self) -> _Array:
    return self.__get_array('Open')

@property
def Close(self) -> _Array:
    return self.__get_array('Close')
```

**4. pip Calculation**

The `.pip` property automatically determines the minimum price increment by inspecting the decimal precision of the 'Close' column [backtesting/_util.py:207-211]().

**Sources:** [backtesting/_util.py:156-249]()

---

## Integration in Strategy Execution

The data structures are orchestrated by the main `Backtest.run()` loop.

```mermaid
sequenceDiagram
    participant BT as "Backtest.run()"
    participant Data as "_Data"
    participant Strategy as "Strategy"
    
    Note over BT,Strategy: Initialization
    BT->>Data: _Data(df)
    BT->>Strategy: init()
    Note over Strategy: Full data visible for I()
    
    Note over BT,Strategy: Execution Loop
    loop for i in range(len(data))
        BT->>Data: _set_length(i+1)
        Note over Data: Cache cleared
        BT->>Strategy: Update indicator slices
        BT->>Strategy: next()
        Note over Strategy: self.data.Close[-1] refers to bar i
    end
```

### Array Slicing During Execution

The core loop handles indicator slicing to match the current visible data length [backtesting/backtesting.py:1324-1330]():

```python
for i in _tqdm(range(start, len(self._data)), ...):
    data._set_length(i + 1)
    for attr, indicator in indicator_attrs:
        # Slice indicator on the last dimension (case of 2d indicator)
        setattr(strategy, attr, indicator[..., :i + 1])
```

This ensures that `strategy.sma[-1]` always refers to the SMA value corresponding to the current bar's close.

**Sources:** [backtesting/backtesting.py:1306-1358](), [backtesting/_util.py:81-93]()

---

## Warmup Period Handling

The framework uses `_Indicator` types to calculate the required "warmup" period—the number of initial bars to skip because indicators have not yet produced valid (non-NaN) values [backtesting/_util.py:87-93]():

```python
def _indicator_warmup_nbars(strategy):
    if strategy is None:
        return 0
    nbars = max((np.isnan(indicator.astype(float)).argmin(axis=-1).max()
                 for _, indicator in _strategy_indicators(strategy)
                 if not indicator._opts['scatter']), default=0)
    return nbars
```

This logic ensures that `Strategy.next()` is only called when all declared indicators (excluding scatter plots) are ready.

**Sources:** [backtesting/_util.py:81-93](), [backtesting/backtesting.py:121-125]()

---

## Performance Considerations

1. **View-based slicing**: `_Array` slicing (e.g., `indicator[..., :i+1]`) returns a view into the underlying buffer rather than a copy.
2. **NumPy Backend**: All mathematical operations on `_Array` and `_Indicator` occur at C-speed via NumPy.
3. **Minimal pandas Overhead**: While input and final results use pandas, the inner loop operates strictly on `_Array` (NumPy views) to avoid the significant overhead of `pd.Series` indexing.
4. **Shared Memory**: During optimization, `SharedMemoryManager` is used to share the underlying OHLC buffers across processes without copying [backtesting/backtesting.py:28-31]().

**Sources:** [backtesting/_util.py:96-105](), [backtesting/backtesting.py:1324-1330]()

---

# Page: Order, Trade & Position Classes

# Order, Trade & Position Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [backtesting/backtesting.py](backtesting/backtesting.py)

</details>



This document provides detailed documentation of the order management system in `backtesting.py`, focusing on the three primary classes that represent trading primitives: `Order`, `Trade`, and `Position`. These classes form the core components that allow users to interact with the market in their backtest strategies.

## Overview and Class Relationships

In `backtesting.py`, the order management system follows a progression that mimics real-world trading:

1.  A trading strategy creates `Order` objects (via `Strategy.buy()` and `Strategy.sell()`) [[backtesting/backtesting.py:216-268]]().
2.  The internal `_Broker` processes these orders, which results in `Trade` objects upon execution [[backtesting/backtesting.py:879-1010]]().
3.  Active trades collectively form the current `Position` [[backtesting/backtesting.py:346-396]]().

### Entity Relationship Diagram

The following diagram maps the natural language concepts to the specific code entities and their interactions.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        S_NL["Trading Strategy"]
        O_NL["Market Instructions"]
        T_NL["Executed Transaction"]
        P_NL["Net Holding"]
    end

    subgraph "Code Entity Space"
        Strategy["backtesting.Strategy"]
        Order["backtesting.Order"]
        Trade["backtesting.Trade"]
        Position["backtesting.Position"]
        Broker["backtesting._Broker"]
    end

    S_NL -.-> Strategy
    O_NL -.-> Order
    T_NL -.-> Trade
    P_NL -.-> Position

    Strategy -- "calls buy()/sell()" --> Order
    Order -- "submitted to" --> Broker
    Broker -- "instantiates" --> Trade
    Trade -- "updates" --> Position
    
    Order -- "cancel()" --> Order
    Trade -- "close()" --> Trade
    Position -- "close()" --> Position
```
Sources: [[backtesting/backtesting.py:41-48]](), [[backtesting/backtesting.py:346-350]](), [[backtesting/backtesting.py:403-410]](), [[backtesting/backtesting.py:560-568]](), [[backtesting/backtesting.py:735-738]]()

## Order Class

The `Order` class represents instructions to buy or sell assets. Orders are typically created through the `Strategy.buy()` and `Strategy.sell()` methods, which proxy to the internal `_Broker.new_order()` method [[backtesting/backtesting.py:216-268]](), [[backtesting/backtesting.py:843-858]]().

### Order Properties

| Property | Type | Description |
|----------|------|-------------|
| `size` | `float` | Order size (negative for short). Interpreted as fraction if < 1, or absolute units if >= 1 [[backtesting/backtesting.py:427-438]](). |
| `limit` | `float\|None` | Execution price for limit orders [[backtesting/backtesting.py:440-441]](). |
| `stop` | `float\|None` | Trigger price for stop orders [[backtesting/backtesting.py:443-444]](). |
| `sl` | `float\|None` | Stop-loss price for the resulting trade [[backtesting/backtesting.py:446-447]](). |
| `tp` | `float\|None` | Take-profit price for the resulting trade [[backtesting/backtesting.py:449-450]](). |
| `tag` | `object\|None` | Arbitrary tracking label [[backtesting/backtesting.py:452-453]](). |
| `is_long` | `bool` | `True` if `size > 0` [[backtesting/backtesting.py:465-467]](). |
| `is_short` | `bool` | `True` if `size < 0` [[backtesting/backtesting.py:469-471]](). |
| `is_contingent`| `bool` | `True` for SL/TP orders [[backtesting/backtesting.py:473-478]](). |

### Order Methods

| Method | Description |
|--------|-------------|
| `cancel()` | Removes the order from the broker's processing queue [[backtesting/backtesting.py:455-463]](). |

Sources: [[backtesting/backtesting.py:403-558]]()

## Trade Class

When an `Order` is filled, it results in a `Trade`. The `Trade` class represents an active or closed position in the asset. Since version 0.6.5, `Trade` objects also track commissions and entry/exit indicator values [[CHANGELOG.md:11-16]](), [[CHANGELOG.md:93-94]]().

### Trade Properties

| Property | Type | Description |
|----------|------|-------------|
| `size` | `float` | Volume of the trade (negative for short) [[backtesting/backtesting.py:575-577]](). |
| `entry_price` | `float` | Price at which trade was opened [[backtesting/backtesting.py:579-581]](). |
| `exit_price` | `float\|None` | Price at which trade was closed [[backtesting/backtesting.py:583-585]](). |
| `entry_bar` | `int` | Index of the bar where trade opened [[backtesting/backtesting.py:587-589]](). |
| `exit_bar` | `int\|None` | Index of the bar where trade closed [[backtesting/backtesting.py:591-593]](). |
| `pl` | `float` | Profit/loss in cash units (includes commissions) [[backtesting/backtesting.py:623-633]](), [[CHANGELOG.md:16]](). |
| `pl_pct` | `float` | Profit/loss in percent [[backtesting/backtesting.py:635-639]](). |
| `sl` | `float\|None` | Current stop-loss price (writable) [[backtesting/backtesting.py:657-684]](). |
| `tp` | `float\|None` | Current take-profit price (writable) [[backtesting/backtesting.py:686-713]](). |

### Trade Methods

| Method | Description |
|--------|-------------|
| `close(portion=1.0)` | Closes the specified portion (0.0 to 1.0) of the trade [[backtesting/backtesting.py:715-732]](). |

Sources: [[backtesting/backtesting.py:560-732]](), [[CHANGELOG.md:11-16]]()

## Position Class

The `Position` class represents the aggregate of all active trades. It is accessible via `Strategy.position` [[backtesting/backtesting.py:204-206]]().

### Position Properties

| Property | Type | Description |
|----------|------|-------------|
| `size` | `float` | Net size of all active trades [[backtesting/backtesting.py:358-360]](). |
| `pl` | `float` | Net profit/loss of all active trades [[backtesting/backtesting.py:362-364]](). |
| `pl_pct` | `float` | Net profit/loss in percent [[backtesting/backtesting.py:366-368]](). |
| `is_long` | `bool` | `True` if `size > 0` [[backtesting/backtesting.py:370-372]](). |
| `is_short` | `bool` | `True` if `size < 0` [[backtesting/backtesting.py:374-376]](). |

### Position Methods

| Method | Description |
|--------|-------------|
| `close(portion=1.0)` | Closes the specified portion of the entire position [[backtesting/backtesting.py:382-396]](). |

Sources: [[backtesting/backtesting.py:346-396]]()

## Order Execution Lifecycle

The interaction between the `Strategy`, `_Broker`, and the primitive classes is managed within the `Backtest.run()` loop.

```mermaid
sequenceDiagram
    participant S as "Strategy"
    participant B as "_Broker"
    participant O as "Order"
    participant T as "Trade"
    
    Note over S, T: Strategy.next() loop
    S->>B: new_order(size, limit, stop, sl, tp)
    B->>O: __init__(broker, size, ...)
    B->>B: _process_orders()
    
    alt Price hits Limit/Stop
        B->>T: __init__(size, entry_price, ...)
        B->>B: _reduce_equity(commission)
        Note right of T: Trade is now active
    end
    
    S->>T: set sl/tp (optional)
    T->>B: new_order(contingent=True)
    
    alt SL/TP hit or Trade.close()
        B->>T: _close(exit_price)
        B->>B: _reduce_equity(commission)
        Note right of T: Trade is closed
    end
```
Sources: [[backtesting/backtesting.py:843-1010]](), [[backtesting/backtesting.py:1012-1082]]()

## Usage Examples

### Order Management
Users interact with orders through the `Strategy` interface.

```python
# Create a limit order with SL and TP
self.buy(size=10, limit=100, sl=95, tp=110) # [backtesting/backtesting.py:216-240]()

# Access and cancel pending orders
for order in self.orders: # [backtesting/backtesting.py:192-194]()
    if not order.is_contingent:
        order.cancel() # [backtesting/backtesting.py:455-463]()
```

### Trade and Position Handling
The `Strategy` provides access to active trades and the aggregate position.

```python
# Access current position
if self.position.is_long: # [backtesting/backtesting.py:370-372]()
    print(f"Profit: {self.position.pl}") # [backtesting/backtesting.py:362-364]()

# Modify existing trades
for trade in self.trades: # [backtesting/backtesting.py:196-198]()
    if trade.pl_pct > 0.05:
        trade.sl = trade.entry_price # Set SL to break-even [backtesting/backtesting.py:657-684]()
```

Sources: [[backtesting/backtesting.py:192-206]](), [[backtesting/backtesting.py:346-396]](), [[backtesting/backtesting.py:560-732]]()

---

# Page: Broker System

# Broker System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/backtesting.py](backtesting/backtesting.py)
- [backtesting/test/__main__.py](backtesting/test/__main__.py)
- [backtesting/test/_test.py](backtesting/test/_test.py)

</details>



The Broker System is the core component of `backtesting.py` that simulates a real-world broker by handling order execution, position management, and trade tracking. It serves as the intermediary between trading strategies and the simulated market, ensuring that orders are properly executed according to their specifications and market conditions.

This page focuses on the internal broker implementation and how it processes orders and manages positions. For information about order types and how to place orders in your strategy, see [Order, Trade & Position Classes]().

## Architecture Overview

The Broker System plays a central role in the backtesting framework, connecting the user-defined strategy with the order, trade, and position management components.

```mermaid
flowchart TB
    subgraph "Backtest Engine"
        Strategy["Strategy"]
        Broker["_Broker"]
        Market["_Data"]
    end
    
    subgraph "Trading Components"
        Order["Order"]
        Trade["Trade"]
        Position["Position"]
    end
    
    Strategy -- "places orders via buy()/sell()" --> Broker
    Broker -- "creates/manages" --> Order
    Broker -- "creates/manages" --> Trade
    Broker -- "updates" --> Position
    Market -- "provides prices" --> Broker
    Position -- "accessible by" --> Strategy
    Trade -- "accessible by" --> Strategy
    Order -- "accessible by" --> Strategy
```

Sources: [backtesting/backtesting.py:735-1082](), [backtesting/backtesting.py:40-323]()

## Broker System Components

The Broker System consists of several key classes that work together to simulate the behavior of a real brokerage:

```mermaid
classDiagram
    class _Broker {
        -_data: _Data
        -_cash: float
        -_commission: callable
        -_spread: float
        -_leverage: float
        -_trade_on_close: bool
        -_hedging: bool
        -_exclusive_orders: bool
        +orders: List[Order]
        +trades: List[Trade]
        +closed_trades: List[Trade]
        +position: Position
        +new_order()
        +last_price()
        +_adjusted_price()
        +equity()
        +margin_available()
        +next()
        -_process_orders()
        -_open_trade()
        -_close_trade()
        -_reduce_trade()
    }
    
    class Order {
        -_size: float
        -_limit_price: float
        -_stop_price: float
        -_sl_price: float
        -_tp_price: float
        -_parent_trade: Trade
        -_tag: object
        +size()
        +limit()
        +stop()
        +sl()
        +tp()
        +is_long()
        +is_short()
        +is_contingent()
        +cancel()
    }
    
    class Trade {
        -_size: float
        -_entry_price: float
        -_exit_price: float
        -_entry_bar: int
        -_exit_bar: int
        -_sl_order: Order
        -_tp_order: Order
        -_tag: object
        +close()
        +size()
        +entry_price()
        +exit_price()
        +pl()
        +pl_pct()
        +value()
        +sl
        +tp
    }
    
    class Position {
        -_broker: _Broker
        +size()
        +pl()
        +pl_pct()
        +is_long()
        +is_short()
        +close()
    }
    
    _Broker "1" -- "*" Order : creates/manages
    _Broker "1" -- "*" Trade : creates/manages
    _Broker "1" -- "1" Position : updates
    Trade "1" -- "0..2" Order : may have SL/TP
```

Sources: [backtesting/backtesting.py:735-1082](), [backtesting/backtesting.py:346-396](), [backtesting/backtesting.py:403-558](), [backtesting/backtesting.py:560-732]()

### _Broker Class

The internal `_Broker` class is the main component of the Broker System. It is initialized within the `Backtest.run()` method [backtesting/backtesting.py:1165-1181]() and passed to the `Strategy` instance [backtesting/backtesting.py:51]().

Its primary responsibilities include:
- **Order Management**: Maintaining the queue of active `Order` objects [backtesting/backtesting.py:764]().
- **Position Tracking**: Managing the `Position` object which aggregates active trades [backtesting/backtesting.py:767]().
- **Financial Accounting**: Tracking `_cash` and calculating `equity()` based on unrealized P/L [backtesting/backtesting.py:821-827]().
- **Price Adjustment**: Calculating spread and commissions via `_adjusted_price()` [backtesting/backtesting.py:829-836]().

Sources: [backtesting/backtesting.py:735-1082]()

## Order Processing Flow

The broker processes orders in each backtest iteration through the `_process_orders()` method, which is called by `_Broker.next()` [backtesting/backtesting.py:1025]().

```mermaid
flowchart TD
    Start["_process_orders()"] --> Loop["For each Order in self.orders"]
    Loop --> StopCheck{"Order.stop set?"}
    
    StopCheck -- "Yes" --> StopTriggered{"Stop price hit\n(High/Low/Open)?"}
    StopTriggered -- "Yes" --> ConvertLimit["Convert to Market/Limit"]
    StopTriggered -- "No" --> NextOrder["Continue Loop"]
    
    StopCheck -- "No" --> LimitCheck{"Order.limit set?"}
    ConvertLimit --> LimitCheck
    
    LimitCheck -- "Yes" --> LimitTriggered{"Limit price hit?"}
    LimitTriggered -- "Yes" --> ExecPrice["Determine execution price"]
    LimitTriggered -- "No" --> NextOrder
    
    LimitCheck -- "No" --> MarketPrice["Use Market price"]
    
    MarketPrice --> MarginCheck{"Margin available?"}
    ExecPrice --> MarginCheck
    
    MarginCheck -- "Yes" --> OpenTrade["_open_trade()"]
    MarginCheck -- "No" --> Cancel["Order.cancel()"]
    
    OpenTrade --> NextOrder
    Cancel --> NextOrder
    NextOrder --> Loop
```

Sources: [backtesting/backtesting.py:846-1029]()

## Order Types and Execution

The Broker System supports various order types that are executed according to specific rules:

| Order Type | Description | Execution Condition [backtesting/backtesting.py:873-948]() |
|------------|-------------|---------------------|
| **Market Order** | No `limit` or `stop` | Executed at next Open (or current Close if `trade_on_close=True`). |
| **Limit Order** | Has `limit` price | Executed when price is better than the limit (<= limit for Buy, >= limit for Sell). |
| **Stop Order** | Has `stop` price | Becomes Market order when price hits stop (>= stop for Buy, <= stop for Sell). |
| **Stop-Limit** | Both `stop` and `limit` | Becomes Limit order once the stop price is triggered. |
| **SL / TP** | Contingent orders | Automatically triggered if price hits the defined levels of an active trade. |

When processing orders, the broker uses the Open, High, and Low prices of the current bar to determine if stop or limit conditions are met [backtesting/backtesting.py:882-902]().

Sources: [backtesting/backtesting.py:846-1029](), [backtesting/backtesting.py:403-558]()

## Trade and Position Management

### Trade Lifecycle

The broker manages the transition from orders to active trades and eventually to closed trades.

1. **Opening Trades**: `_open_trade()` [backtesting/backtesting.py:1031-1061]() subtracts commission from cash, creates a `Trade` object, and handles SL/TP contingent orders.
2. **Closing Trades**: `_close_trade()` [backtesting/backtesting.py:1063-1074]() calculates final P/L, adds it back to cash (minus exit commission), and moves the trade to `closed_trades`.
3. **Reducing Trades**: `_reduce_trade()` [backtesting/backtesting.py:1076-1082]() handles partial closures.

### Hedging vs. Non-Hedging
- **Non-Hedging (Default)**: If `hedging=False`, the broker calls `_reduce_trade()` or `_close_trade()` on existing opposite-facing trades before opening a new one [backtesting/backtesting.py:963-985]().
- **Hedging**: If `hedging=True`, long and short trades can coexist for the same instrument.

Sources: [backtesting/backtesting.py:1031-1082](), [backtesting/backtesting.py:560-732]()

## Commission and Spread Handling

The broker applies transaction costs via `_adjusted_price(size, price)` [backtesting/backtesting.py:829-836]().

1. **Spread**: Entry/exit prices are adjusted by `1 + spread` for buys and `1 - spread` for sells [backtesting/backtesting.py:831-832]().
2. **Commission**: 
   - If a float, it's treated as a percentage of trade value.
   - If a callable, it is invoked as `commission(size, price)` [backtesting/backtesting.py:834]().

```mermaid
flowchart LR
    Raw["Market Price"] --> Spread["Apply Spread\n(Price * (1 ± spread))"]
    Spread --> Comm["Apply Commission\n(Price * size * commission)"]
    Comm --> Final["Execution Price / Cash Impact"]
```

Sources: [backtesting/backtesting.py:735-770](), [backtesting/backtesting.py:829-836]()

## Broker Configuration

Configuration is handled during `Backtest` initialization:

| Parameter | Code Entity | Default |
|-----------|-------------|---------|
| `cash` | `_Broker._cash` | 10,000 |
| `spread` | `_Broker._spread` | 0.0 |
| `commission` | `_Broker._commission` | 0.0 |
| `margin` | `_Broker._leverage` (as 1/margin) | 1.0 |
| `trade_on_close` | `_Broker._trade_on_close` | False |
| `hedging` | `_Broker._hedging` | False |
| `exclusive_orders` | `_Broker._exclusive_orders` | False |

Sources: [backtesting/backtesting.py:1168-1181](), [backtesting/backtesting.py:736-761]()

## Advanced Features

### Margin Trading
The broker calculates `margin_available()` [backtesting/backtesting.py:840-844]() by subtracting the required margin of all open trades from the current equity. If a new order's required margin exceeds this, the order is rejected [backtesting/backtesting.py:987-990]().

### Exclusive Orders
When `exclusive_orders=True`, any call to `new_order()` first cancels all existing pending orders and closes the current position [backtesting/backtesting.py:810-818]().

### Risk Management
If `equity()` falls below zero, the broker detects bankruptcy and may raise `_OutOfMoneyError` or stop processing [backtesting/backtesting.py:854-861]().

Sources: [backtesting/backtesting.py:840-844](), [backtesting/backtesting.py:810-818](), [backtesting/backtesting.py:854-861]()

---

# Page: Strategy Development

# Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/lib.py](backtesting/lib.py)
- [doc/examples/Strategies Library.py](doc/examples/Strategies Library.py)

</details>



This page provides a comprehensive guide to developing trading strategies using the backtesting.py framework. It covers the fundamental concepts, patterns, and best practices for implementing custom strategies from simple to complex implementations.

For information about specialized strategy base classes (SignalStrategy, TrailingStrategy), see [Built-in Strategy Types](#3.1). For details on using technical indicators, see [Technical Indicators](#3.2). For parameter optimization techniques, see [Strategy Optimization](#3.3).

---

## Overview of Strategy Development

A trading strategy in backtesting.py is implemented by subclassing the `Strategy` base class and overriding two abstract methods: `init()` and `next()`. The `Strategy` class provides the interface between your trading logic and the backtesting engine, exposing market data, order placement methods, and position information.

The core workflow is:
1. **Initialization** (`init()`): Declare indicators and precompute vectorized calculations [backtesting/backtesting.py:125-179]().
2. **Iteration** (`next()`): Execute trading logic bar-by-bar as new data becomes available [backtesting/backtesting.py:196-210]().
3. **Order execution**: Place buy/sell orders that are managed by the internal broker simulator [backtesting/backtesting.py:216-268]().
4. **Position tracking**: Monitor open trades and manage stop-loss/take-profit levels [backtesting/backtesting.py:304-323]().

Sources: [backtesting/backtesting.py:40-323]()

---

## Strategy Base Class Architecture

```mermaid
classDiagram
    class Strategy {
        <<abstract>>
        -_broker: _Broker
        -_data: _Data
        -_params: dict
        -_indicators: list
        +init()* 
        +next()* 
        +I(func, *args, **kwargs) np.ndarray
        +buy(size, limit, stop, sl, tp, tag) Order
        +sell(size, limit, stop, sl, tp, tag) Order
        +data: _Data
        +position: Position
        +orders: Tuple[Order]
        +trades: Tuple[Trade]
        +closed_trades: Tuple[Trade]
        +equity: float
    }
    
    class UserStrategy {
        +init()
        +next()
        +param1: float
        +param2: int
    }
    
    class SignalStrategy {
        +set_signal(entry_size, exit_portion)
        +next()
    }
    
    class TrailingStrategy {
        +set_atr_periods(periods)
        +set_trailing_sl(n_atr)
        +set_trailing_pct(pct)
        +next()
    }
    
    Strategy <|-- UserStrategy
    Strategy <|-- SignalStrategy
    Strategy <|-- TrailingStrategy
    UserStrategy --|> SignalStrategy : can extend
    UserStrategy --|> TrailingStrategy : can extend
```

**Strategy Class Hierarchy**

The `Strategy` base class is abstract and requires subclasses to implement `init()` and `next()`. Users create custom strategies by extending `Strategy` directly [backtesting/backtesting.py:40-42]() or by building upon specialized base classes like `SignalStrategy` [backtesting/lib.py:375-377]() or `TrailingStrategy` [backtesting/lib.py:447-449]().

Sources: [backtesting/backtesting.py:40-323](), [backtesting/lib.py:375-507]()

---

## Strategy Lifecycle and Execution Flow

```mermaid
sequenceDiagram
    participant BT as "Backtest"
    participant Broker as "_Broker"
    participant Strat as "Strategy"
    participant Data as "_Data"
    
    Note over BT,Data: Initialization Phase
    BT->>Strat: "__init__(broker, data, params)"
    BT->>Strat: "init()"
    activate Strat
    Strat->>Strat: "I(SMA, data.Close, 50)"
    Strat->>Strat: "I(RSI, data.Close, 14)"
    Note over Strat: Declare all indicators
    deactivate Strat
    BT->>Data: "_update()"
    
    Note over BT,Data: Iteration Phase (for each bar)
    loop For bar i = start to end
        BT->>Data: "_set_length(i+1)"
        Note over Data: Reveal data up to bar i
        BT->>Broker: "next()"
        activate Broker
        Broker->>Broker: "_process_orders()"
        Note over Broker: Execute pending orders
        deactivate Broker
        BT->>Strat: "next()"
        activate Strat
        Strat->>Data: "data.Close[-1]"
        Strat->>Strat: Check trading conditions
        alt Entry signal
            Strat->>Broker: "buy(size=0.5, sl=100)"
            Broker-->>Strat: "Order"
        else Exit signal
            Strat->>Strat: "position.close()"
        end
        deactivate Strat
    end
    
    Note over BT,Data: Finalization
    BT->>Broker: Get closed_trades
    BT->>BT: "compute_stats()"
```

**Strategy Execution Lifecycle**

The backtest engine orchestrates strategy execution through distinct phases. During initialization, `init()` is called once [backtesting/backtesting.py:1312](). Then, for each bar in the data, the broker processes pending orders [backtesting/backtesting.py:1335]() before `next()` is invoked with gradually revealed data [backtesting/backtesting.py:1342]().

Sources: [backtesting/backtesting.py:1256-1369](), [backtesting/backtesting.py:854-1093]()

---

## The Strategy.init() Method

The `init()` method is called once at the beginning of the backtest. Its primary purposes are:

| Purpose | Description | Example |
|---------|-------------|---------|
| **Declare indicators** | Use `Strategy.I()` to register technical indicators | `self.sma = self.I(SMA, self.data.Close, 20)` |
| **Vectorized computation** | Precompute values that don't depend on iterative state | `self.signals = (pd.Series(sma1) > sma2)` |
| **Initialize state** | Set up instance variables for tracking | `self.entry_bar = None` |
| **Parameter validation** | Check parameter validity early | `assert self.n1 < self.n2` |

### Indicator Declaration with Strategy.I()

The `I()` method wraps indicator functions and manages their lifecycle [backtesting/backtesting.py:125-179](). It ensures indicators are gradually revealed in `next()`, matching the progressive data disclosure pattern.

```python
def I(self, func: Callable, *args, 
      name=None, plot=True, overlay=None, 
      color=None, scatter=False, **kwargs) -> np.ndarray
```

Key characteristics:
- `func` must return an array of the same length as the data [backtesting/backtesting.py:145-146]().
- Indicators with NaN warm-up values delay backtest start until all indicators are valid [backtesting/backtesting.py:118-122]().
- Returns an array that can be indexed like `self.sma[-1]` for the most recent value [backtesting/backtesting.py:179]().
- Automatically plotted unless `plot=False` [backtesting/backtesting.py:133-134]().

Sources: [backtesting/backtesting.py:74-179](), [backtesting/backtesting.py:182-194]()

---

## The Strategy.next() Method

The `next()` method is called iteratively for each bar of data [backtesting/backtesting.py:1342](). This is where trading decisions are made based on the current market state.

```mermaid
graph TB
    subgraph "Strategy.next() Execution"
        Start["next() called"]
        CheckData["Access data via self.data"]
        CheckIndicators["Check indicator values"]
        CheckPosition["Examine self.position"]
        
        Decision{"Trading condition?"}
        
        EntryLong["self.buy(size, sl, tp)"]
        EntryShort["self.sell(size, sl, tp)"]
        ExitPosition["self.position.close()"]
        ModifySL["trade.sl = new_value"]
        NoAction["No action"]
        
        End["Return to backtest loop"]
    end
    
    Start --> CheckData
    CheckData --> CheckIndicators
    CheckIndicators --> CheckPosition
    CheckPosition --> Decision
    
    Decision -->|"Enter long"| EntryLong
    Decision -->|"Enter short"| EntryShort
    Decision -->|"Exit position"| ExitPosition
    Decision -->|"Modify stops"| ModifySL
    Decision -->|"No signal"| NoAction
    
    EntryLong --> End
    EntryShort --> End
    ExitPosition --> End
    ModifySL --> End
    NoAction --> End
```

**Strategy.next() Decision Flow**

Each call to `next()` provides access to market data up to the current bar. The strategy examines this data, evaluates indicators, checks position status [backtesting/backtesting.py:304-307](), and makes trading decisions.

### Data Access in next()

Within `next()`, data arrays appear to grow incrementally [backtesting/backtesting.py:270-271]():

| Access Pattern | Meaning | Example |
|----------------|---------|---------|
| `self.data.Close[-1]` | Most recent close price | Current bar's close |
| `self.data.Close[-2]` | Previous close price | One bar ago |
| `self.data.Close` | All data up to current bar | Array of length `i+1` at bar `i` |
| `len(self.data.Close)` | Number of bars seen so far | Increases each iteration |

Sources: [backtesting/backtesting.py:196-210](), [backtesting/backtesting.py:270-302]()

---

## Implementing a Complete Strategy

Example of a typical strategy implementation:

```python
class MyStrategy(Strategy):
    # Class-level parameters (optimizable)
    fast_period = 10
    slow_period = 20
    
    def init(self):
        # Declare indicators using Strategy.I()
        self.sma1 = self.I(SMA, self.data.Close, self.fast_period)
        self.sma2 = self.I(SMA, self.data.Close, self.slow_period)
        
    def next(self):
        # Access current values
        if crossover(self.sma1, self.sma2):
            self.buy()
        elif crossover(self.sma2, self.sma1):
            self.position.close()
```

### Strategy Parameter System

Parameters are defined as class attributes [backtesting/backtesting.py:64-67]() and can be overridden at runtime [backtesting/backtesting.py:1287-1290]():

```python
# Run with custom parameters
stats = Backtest(data, MyStrategy).run(fast_period=5, slow_period=30)

# Optimize parameters
stats = Backtest(data, MyStrategy).optimize(
    fast_period=range(5, 20, 5),
    slow_period=range(20, 50, 10)
)
```

Sources: [backtesting/backtesting.py:64-72](), [backtesting/backtesting.py:1256-1305]()

---

## Order Placement and Execution

```mermaid
graph LR
    subgraph "Order Types"
        Market["Market Order<br/>limit=None, stop=None"]
        Limit["Limit Order<br/>limit=price"]
        Stop["Stop Order<br/>stop=price"]
        StopLimit["Stop-Limit Order<br/>stop=price, limit=price"]
    end
    
    subgraph "Order Placement"
        Buy["Strategy.buy()"]
        Sell["Strategy.sell()"]
    end
    
    subgraph "Contingent Orders"
        SL["Stop-Loss<br/>sl=price"]
        TP["Take-Profit<br/>tp=price"]
    end
    
    subgraph "Execution"
        Broker["_Broker._process_orders()"]
        Trade["Trade created"]
    end
    
    Buy --> Market
    Buy --> Limit
    Buy --> Stop
    Buy --> StopLimit
    Sell --> Market
    Sell --> Limit
    Sell --> Stop
    Sell --> StopLimit
    
    Buy --> SL
    Buy --> TP
    Sell --> SL
    Sell --> TP
    
    Market --> Broker
    Limit --> Broker
    Stop --> Broker
    StopLimit --> Broker
    
    Broker --> Trade
    
    SL -.->|"Attached to"| Trade
    TP -.->|"Attached to"| Trade
```

### Order Placement Methods

The `Strategy` class provides two methods for placing orders:

**`buy(size, limit=None, stop=None, sl=None, tp=None, tag=None)`** [backtesting/backtesting.py:216-240]()
- Places a long order.
- If `size` is between 0 and 1, it's interpreted as a fraction of available equity [backtesting/backtesting.py:221-222]().

**`sell(size, limit=None, stop=None, sl=None, tp=None, tag=None)`** [backtesting/backtesting.py:242-268]()
- Places a short order. Same size semantics as `buy()`.

### Order Execution Timing

| Configuration | Market Order Fills At | Other Orders Fill When |
|---------------|----------------------|----------------------|
| `trade_on_close=False` (default) | Next bar's open [backtesting/backtesting.py:1269]() | Price condition met [backtesting/backtesting.py:905]() |
| `trade_on_close=True` | Current bar's close [backtesting/backtesting.py:1269]() | Price condition met [backtesting/backtesting.py:905]() |

Sources: [backtesting/backtesting.py:216-268](), [backtesting/backtesting.py:782-1093]()

---

## Position and Trade Management

```mermaid
graph TB
    subgraph "Position Access"
        StrategyPosition["self.position"]
        PosSize["position.size<br/>(+ long, - short)"]
        PosPL["position.pl"]
        PosPLPct["position.pl_pct"]
        PosIsLong["position.is_long"]
        PosIsShort["position.is_short"]
        PosClose["position.close(portion)"]
    end
    
    subgraph "Trade Access"
        StrategyTrades["self.trades<br/>(active)"]
        StrategyClosedTrades["self.closed_trades<br/>(settled)"]
        
        Trade1["Trade"]
        TradeSize["trade.size"]
        TradeEntry["trade.entry_price"]
        TradeExit["trade.exit_price"]
        TradeSL["trade.sl<br/>(read/write)"]
        TradeTP["trade.tp<br/>(read/write)"]
        TradeClose["trade.close(portion)"]
        TradeTag["trade.tag"]
    end
    
    subgraph "Order Access"
        StrategyOrders["self.orders<br/>(pending)"]
        Order1["Order"]
        OrderCancel["order.cancel()"]
    end
    
    StrategyPosition --> PosSize
    StrategyPosition --> PosPL
    StrategyPosition --> PosPLPct
    StrategyPosition --> PosIsLong
    StrategyPosition --> PosIsShort
    StrategyPosition --> PosClose
    
    StrategyTrades --> Trade1
    Trade1 --> TradeSize
    Trade1 --> TradeEntry
    Trade1 --> TradeExit
    Trade1 --> TradeSL
    Trade1 --> TradeTP
    Trade1 --> TradeClose
    Trade1 --> TradeTag
    
    StrategyOrders --> Order1
    Order1 --> OrderCancel
```

### Position Object

The `self.position` property aggregates information about all active trades [backtesting/backtesting.py:304-307]():

```python
if self.position:  # True if position exists
    print(f"Position size: {self.position.size}")
    if self.position.is_long:
        self.position.close(portion=0.5)  # Close half [backtesting/backtesting.py:388-397]()
```

### Individual Trades

Access individual trades through `self.trades` [backtesting/backtesting.py:314-317]():

```python
for trade in self.trades:
    # Modify stop-loss dynamically
    trade.sl = self.data.Close[-1] * 0.98  [backtesting/backtesting.py:465-483]()
```

Sources: [backtesting/backtesting.py:304-323](), [backtesting/backtesting.py:346-397](), [backtesting/backtesting.py:403-558](), [backtesting/backtesting.py:560-741]()

---

## Data Access Patterns

### The _Data Object

The `self.data` property provides access to OHLCV data [backtesting/backtesting.py:270-302]():

| Property | Type | Description |
|----------|------|-------------|
| `data.Open` | array | Open prices [backtesting/backtesting.py:284]() |
| `data.Close` | array | Close prices [backtesting/backtesting.py:293]() |
| `data.index` | DatetimeIndex | Time index [backtesting/backtesting.py:301-302]() |
| `data.pip` | float | Minimum price increment [backtesting/backtesting.py:299-300]() |

### Pandas Series Access

Convert arrays to Pandas Series for advanced operations:

```python
def init(self):
    # Access as pandas Series [backtesting/backtesting.py:270-271]()
    close_series = self.data.Close.s
```

Sources: [backtesting/backtesting.py:270-302](), [backtesting/lib.py:207-212]()

---

## Integration with Composable Base Classes

The framework provides specialized strategy base classes in `backtesting.lib` [backtesting/lib.py:1-3]():

### Extending SignalStrategy

For vectorized, signal-based strategies [backtesting/lib.py:375-445]():

```python
from backtesting.lib import SignalStrategy

class MySignalStrategy(SignalStrategy):
    def init(self):
        super().init() # Important! [doc/examples/Strategies Library.py:85]()
        self.set_signal(entry_size=my_signals) [backtesting/lib.py:421-432]()
```

### Extending TrailingStrategy

For automatic trailing stop management [backtesting/lib.py:447-507]():

```python
from backtesting.lib import TrailingStrategy

class MyTrailingStrategy(TrailingStrategy):
    def init(self):
        super().init()
        self.set_trailing_sl(2) # Trail 2x ATR [backtesting/lib.py:495-507]()
```

Sources: [backtesting/lib.py:375-507](), [doc/examples/Strategies Library.py:33-85]()

---

# Page: Built-in Strategy Types

# Built-in Strategy Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/lib.py](backtesting/lib.py)
- [doc/examples/Strategies Library.ipynb](doc/examples/Strategies Library.ipynb)
- [doc/examples/Strategies Library.py](doc/examples/Strategies Library.py)

</details>



This page documents the built-in strategy types provided by `backtesting.py` within the `backtesting.lib` module. These specialized strategy classes serve as composable building blocks that encapsulate common trading patterns, allowing you to create sophisticated trading strategies with minimal code. For information about the base `Strategy` class itself, see [Strategy Class]().

## Overview of Built-in Strategy Types

The `backtesting.py` framework provides two primary built-in strategy types in `backtesting/lib.py`:

1. **SignalStrategy** - A helper strategy that operates on position entry/exit signals, similar to a vectorized backtest approach.
2. **TrailingStrategy** - A strategy that implements automatic trailing stop-loss functionality based on ATR or percentage distance.

These strategy types are designed to be composable through multiple inheritance.

### Strategy Inheritance Hierarchy

```mermaid
classDiagram
    class "Strategy" {
      +init()
      +next()
      +buy()
      +sell()
      +position
      +trades
    }
    class "SignalStrategy" {
      +set_signal()
      +next()
    }
    class "TrailingStrategy" {
      +set_atr_periods()
      +set_trailing_sl()
      +set_trailing_pct()
      +next()
    }
    class "CustomUserStrategy" {
      +init()
      +next()
    }
    
    Strategy <|-- SignalStrategy : [backtesting/lib.py:375]
    Strategy <|-- TrailingStrategy : [backtesting/lib.py:447]
    SignalStrategy <|-- "CustomUserStrategy"
    TrailingStrategy <|-- "CustomUserStrategy"
```

Sources: [backtesting/lib.py:375-375](), [backtesting/lib.py:447-447](), [doc/examples/Strategies Library.py:53-54]()

## SignalStrategy

The `SignalStrategy` class [backtesting/lib.py:375-445]() provides a simple way to implement a trading strategy based on entry and exit signals, making your strategy implementation similar to a vectorized backtest approach.

### Purpose and Features

- **Vectorized Logic**: Handles position entry and exit based on pre-computed signal vectors (arrays).
- **Automatic Execution**: Manages trade execution in the `next()` method based on these signals [backtesting/lib.py:427-445]().
- **Flexible Sizing**: Supports both fixed share counts and equity-percentage based sizing [backtesting/lib.py:405-410]().

### SignalStrategy Implementation Logic

```mermaid
sequenceDiagram
    participant "UserStrategy" as US
    participant "SignalStrategy" as SS
    participant "StrategyBase" as SB
    participant "Broker" as BR
    
    US->>SS: set_signal(entry_size, exit_portion)
    SS->>SB: self.I(dummy, entry_size) [backtesting/lib.py:421]
    
    loop next() for each bar
        SS->>SS: _check_exit_signals()
        alt exit_portion > 0
            SS->>SB: trade.close(portion) [backtesting/lib.py:434]
        end
        SS->>SS: _check_entry_signals()
        alt entry_size != 0
            SS->>SB: buy()/sell(size) [backtesting/lib.py:441-445]
        end
    end
```

Sources: [backtesting/lib.py:400-445]()

### Key Methods

#### set_signal(entry_size, exit_portion=None, *, plot=True)
Sets the entry and exit signal vectors for the strategy [backtesting/lib.py:400-425]().

- **entry_size**: A sequence of float values. Positive values trigger long entries; negative values trigger short entries. If the value is between -1 and 1, it is interpreted as a fraction of current equity [backtesting/lib.py:405-410]().
- **exit_portion**: Optional sequence of float values (0 to 1) indicating what portion of the current position to close [backtesting/lib.py:412-416]().

## TrailingStrategy

The `TrailingStrategy` class [backtesting/lib.py:447-507]() implements automatic trailing stop-loss functionality, which adjusts the stop-loss level as the price moves in your favor.

### Implementation Details

The trailing stop-loss mechanism works by:
1. Computing the Average True Range (ATR) indicator in the `init()` method [backtesting/lib.py:459-464]().
2. In each `next()` call, iterating through `self.trades` and updating the `sl` (stop-loss) property [backtesting/lib.py:496-507]().
3. For long positions, the SL is set to `max(current_sl, current_price - distance)` [backtesting/lib.py:503]().
4. For short positions, the SL is set to `min(current_sl, current_price + distance)` [backtesting/lib.py:506]().

### Trailing Logic Flow

```mermaid
flowchart TD
    subgraph TrailingStrategy_next [backtesting/lib.py:496]
    A["Iterate self.trades"] --> B{"Trade is Long?"}
    B -- "Yes" --> C["new_sl = price - ATR * n_atr"]
    C --> D["trade.sl = max(trade.sl, new_sl)"]
    B -- "No" --> E["new_sl = price + ATR * n_atr"]
    E --> F["trade.sl = min(trade.sl, new_sl)"]
    end
```

Sources: [backtesting/lib.py:496-507]()

### Configuration Methods

- **set_atr_periods(periods=100)**: Sets the lookback for the internal ATR calculation [backtesting/lib.py:466-474]().
- **set_trailing_sl(n_atr=6)**: Sets the distance of the stop-loss as a multiple of ATR [backtesting/lib.py:476-481]().
- **set_trailing_pct(pct=0.05)**: Sets the trailing stop-loss as a percentage of the current price. It internally calculates an ATR multiplier to match this percentage [backtesting/lib.py:483-494]().

## Combining Strategy Types

The library is designed for composition. You can inherit from both `SignalStrategy` and `TrailingStrategy` to create a signal-driven strategy with automated risk management.

### Example: SmaCross with Trailing SL

```python
class SmaCross(SignalStrategy, TrailingStrategy):
    n1 = 10
    n2 = 25
    
    def init(self):
        super().init()  # Required to init base classes [backtesting/lib.py:61]
        sma1 = self.I(SMA, self.data.Close, self.n1)
        sma2 = self.I(SMA, self.data.Close, self.n2)
        
        # Signal logic
        signal = (pd.Series(sma1) > sma2).astype(int).diff().fillna(0)
        self.set_signal(entry_size=signal * .95)
        
        # Trailing SL logic
        self.set_trailing_sl(2)
```

Sources: [doc/examples/Strategies Library.py:53-81]()

## Related Specialized Backtests

The `lib` module also provides specialized backtest runners:

### FractionalBacktest
Extends the base `Backtest` class to support fractional share trading [backtesting/lib.py:509-557](). This is achieved by overriding the internal `_Broker` and `_Trade` logic to allow non-integer sizes.

### MultiBacktest
A wrapper for running a strategy across multiple datasets in parallel [backtesting/lib.py:566-633](). It provides `run()` and `optimize()` methods that aggregate results from multiple `Backtest` instances.

## Best Practices

1. **Super Calls**: When overriding `init()` or `next()`, always call `super().init()` and `super().next()` to ensure the internal logic of `SignalStrategy` or `TrailingStrategy` executes [doc/examples/Strategies Library.py:85-86]().
2. **Signal Sizing**: Remember that `SignalStrategy` interprets `entry_size` values between -1 and 1 as percentages of equity [backtesting/lib.py:405-410]().
3. **ATR Stability**: Use a sufficient lookback period (default 100) for `set_atr_periods()` to ensure the trailing stop doesn't fluctuate wildly due to local volatility spikes [backtesting/lib.py:468]().

Sources: [backtesting/lib.py:375-633](), [doc/examples/Strategies Library.py:1-109]()

---

# Page: Technical Indicators

# Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backtesting/_util.py](backtesting/_util.py)
- [backtesting/backtesting.py](backtesting/backtesting.py)

</details>



## Purpose and Scope

This page explains how to declare, configure, and use technical indicators within trading strategies using the `Strategy.I()` method. Technical indicators are precomputed arrays of values (such as moving averages, RSI, Bollinger Bands, etc.) that are revealed progressively during backtesting to prevent look-ahead bias.

For information about the base `Strategy` class and its lifecycle methods, see [Strategy Class](#2.2). For details on the underlying data structures (`_Data`, `_Array`, `_Indicator`), see [Data Structures (_Data, _Array, _Indicator)](#2.3). For multi-timeframe indicator usage, see [Multiple Time Frames](#4.1).

---

## Overview: Indicator Declaration and Usage

Indicators in `backtesting.py` follow a two-phase workflow:

1. **Declaration Phase** (`Strategy.init()`): Indicators are computed vectorized over the entire dataset and registered using `Strategy.I()`. [backtesting/backtesting.py:117-119]()
2. **Usage Phase** (`Strategy.next()`): Indicators are progressively revealed, one bar at a time, matching the gradual revelation of price data. [backtesting/backtesting.py:1328-1330]()

```mermaid
graph TB
    subgraph "Declaration Phase (Strategy.init)"
        UserFunc["User Indicator Function<br/>(e.g., talib.SMA)"]
        StrategyI["Strategy.I()"]
        FullData["Full OHLC Dataset"]
        IndicatorArray["Complete Indicator Array<br/>(same length as data)"]
        IndicatorList["strategy._indicators list"]
        
        UserFunc -->|"receives"| FullData
        UserFunc -->|"returns"| IndicatorArray
        IndicatorArray -->|"wrapped by"| StrategyI
        StrategyI -->|"creates"| IndicatorObj["_Indicator object"]
        IndicatorObj -->|"appended to"| IndicatorList
    end
    
    subgraph "Usage Phase (Strategy.next)"
        CurrentBar["Current Bar Index i"]
        SlicedIndicator["Indicator[:i+1]<br/>(revealed up to current bar)"]
        TradingLogic["Trading Decision Logic"]
        
        CurrentBar -->|"slices"| IndicatorList
        IndicatorList -->|"produces"| SlicedIndicator
        SlicedIndicator -->|"used in"| TradingLogic
    end
    
    IndicatorList -.->|"stored for slicing"| CurrentBar
```

**Sources:** [backtesting/backtesting.py:77-179](), [backtesting/backtesting.py:1324-1339]()

---

## The Strategy.I() Method

The `Strategy.I()` method is the primary interface for declaring indicators. It wraps a user-provided function that computes indicator values and returns an `_Indicator` object that behaves like a NumPy array but includes metadata for plotting and progressive revelation. [backtesting/backtesting.py:77-179]()

### Method Signature

```python
def I(self,
      func: Callable, *args,
      name=None, plot=True, overlay=None, color=None, scatter=False,
      **kwargs) -> np.ndarray
```

**Sources:** [backtesting/backtesting.py:77-80]()

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `func` | `Callable` | Function that returns indicator array(s) of same length as `self.data`. [backtesting/backtesting.py:89-90]() |
| `*args` | Any | Positional arguments passed to `func`. [backtesting/backtesting.py:112-113]() |
| `name` | `str` or `Sequence[str]` | Custom name(s) for indicator. Auto-generated if `None`. [backtesting/backtesting.py:92-95]() |
| `plot` | `bool` | Whether to plot indicator in `Backtest.plot()`. [backtesting/backtesting.py:97-98]() |
| `overlay` | `bool` | If `True`, overlay on price chart; if `False`, plot separately below. [backtesting/backtesting.py:100-104]() |
| `color` | `str` | Hex RGB triplet or X11 color name. [backtesting/backtesting.py:106-107]() |
| `scatter` | `bool` | If `True`, plot as scatter points instead of connected line. [backtesting/backtesting.py:109-110]() |
| `**kwargs` | Any | Keyword arguments passed to `func`. [backtesting/backtesting.py:112-113]() |

**Sources:** [backtesting/backtesting.py:77-126]()

### Return Value

The method returns an `_Indicator` object (which extends `_Array` and `np.ndarray`) containing the computed indicator values. [backtesting/backtesting.py:177](), [backtesting/_util.py:152-153]()

**Sources:** [backtesting/backtesting.py:177-179](), [backtesting/_util.py:152-153]()

---

## Indicator Declaration Workflow

The following diagram shows how `Strategy.I()` processes an indicator function call:

```mermaid
flowchart TD
    Start["Strategy.I() called"]
    
    Start --> FormatName["Format indicator name<br/>(_format_name)"]
    FormatName --> ExecuteFunc["Execute func(*args, **kwargs)"]
    ExecuteFunc --> CheckError{"Exception<br/>raised?"}
    
    CheckError -->|"Yes"| RaiseError["Raise RuntimeError with<br/>indicator name"]
    CheckError -->|"No"| ConvertArray["Convert to np.asarray<br/>(handle pd.DataFrame)"]
    
    ConvertArray --> FlipCheck{"Array shape<br/>needs flip?"}
    FlipCheck -->|"Yes"| FlipArray["Transpose array"]
    FlipCheck -->|"No"| ValidateShape
    FlipArray --> ValidateShape["Validate array shape"]
    
    ValidateShape --> ShapeValid{"Length matches<br/>data length?"}
    ShapeValid -->|"No"| RaiseShapeError["Raise ValueError"]
    ShapeValid -->|"Yes"| CheckOverlay{"overlay<br/>is None?"}
    
    CheckOverlay -->|"Yes"| AutoOverlay["Heuristic: Check if values<br/>within 30% of Close"]
    CheckOverlay -->|"No"| CreateIndicator
    AutoOverlay --> CreateIndicator["Create _Indicator object"]
    
    CreateIndicator --> AppendList["Append to self._indicators"]
    AppendList --> ReturnValue["Return _Indicator"]
```

**Sources:** [backtesting/backtesting.py:127-179]()

### Key Implementation Details

1. **Name Formatting** ([backtesting/backtesting.py:127-142]()): 
   - Auto-generated from function name and parameters if not provided.
   - Uses `_as_str` utility to format parameters. [backtesting/_util.py:47-59]()

2. **Array Conversion** ([backtesting/backtesting.py:148-158]()):
   - Handles `pd.DataFrame` input by converting to NumPy array (`.values.T`).
   - Automatically transposes if necessary to match expected shape (length of data).

3. **Shape Validation** ([backtesting/backtesting.py:164-169]()):
   - Verifies indicator length matches `self._data.Close` length.
   - Supports both 1D arrays and 2D arrays (for multi-value indicators).

4. **Overlay Heuristic** ([backtesting/backtesting.py:170-175]()):
   - If `overlay=None`, automatically determines whether to overlay on price chart.
   - Checks if strong majority (>60%) of indicator values fall within 30% of Close price.

**Sources:** [backtesting/backtesting.py:127-179]()

---

## Indicator Warmup and Data Slicing

### Warmup Period

The backtest automatically skips "warmup" bars before beginning strategy execution. [backtesting/backtesting.py:120-126]()

```mermaid
graph LR
    subgraph "Full Dataset (n bars)"
        DataWarmup["Bar k<br/>(warmup end)"]
        DataN["Bar n"]
    end
    
    subgraph "Indicator Values"
        NaN1["NaN"]
        FirstValid["First valid value"]
    end
    
    subgraph "Strategy Execution"
        Skip["Skipped bars"]
        Start["First next() call"]
    end
    
    DataWarmup --> FirstValid
    NaN1 -.-> Skip
    FirstValid -.-> Start
```

The warmup period is computed by `_indicator_warmup_nbars()` which finds the first bar index where all indicators (excluding scatter plots) have non-NaN values. [backtesting/_util.py:87-93]()

**Sources:** [backtesting/backtesting.py:1318](), [backtesting/_util.py:87-93]()

### Progressive Revelation

During the backtest loop, indicators are sliced to match the current bar index `i`: [backtesting/backtesting.py:1328-1330]()

```mermaid
sequenceDiagram
    participant Loop as "Backtest Loop"
    participant Data as "_Data object"
    participant Indicators as "Indicator attributes"
    participant Strategy as "Strategy.next()"
    
    loop For each bar i
        Loop->>Data: _set_length(i + 1)
        Loop->>Indicators: Slice each indicator[..., :i+1]
        Loop->>Strategy: Call next()
    end
```

**Sources:** [backtesting/backtesting.py:1324-1339]()

---

## Using Indicators in Strategy.next()

Indicators are instances of `_Indicator` (inheriting from `_Array`), providing optimized access. [backtesting/_util.py:152-153]()

### Accessing Values

| Expression | Description |
|------------|-------------|
| `self.sma[-1]` | Most recent (current bar) indicator value. [backtesting/_util.py:123-127]() |
| `self.sma.s` | Access indicator as a `pd.Series`. [backtesting/_util.py:138-142]() |
| `self.sma.df` | Access indicator as a `pd.DataFrame`. [backtesting/_util.py:145-149]() |

**Sources:** [backtesting/_util.py:96-153]()

### Common Patterns

```python
from backtesting.lib import crossover

class MyStrategy(Strategy):
    def init(self):
        self.sma1 = self.I(SMA, self.data.Close, 10)
        self.sma2 = self.I(SMA, self.data.Close, 20)

    def next(self):
        if crossover(self.sma1, self.sma2):
            self.buy()
```

**Sources:** [README.md:35-46]()

---

## Indicator Plotting Configuration

### Overlay vs Standalone

```mermaid
graph TB
    subgraph "Plotting Layout"
        PriceChart["Price Candlestick Chart"]
        OverlayIndicators["Overlay Indicators (overlay=True)"]
        StandalonePanel["Standalone Panel (overlay=False)"]
    end
    PriceChart --> OverlayIndicators
    PriceChart --> StandalonePanel
```

| Parameter | Values | Effect |
|-----------|--------|--------|
| `plot` | `True`, `False` | Show/hide indicator on plot. [backtesting/backtesting.py:97-98]() |
| `overlay` | `True`, `False`, `None` | Overlay on price chart vs separate panel. [backtesting/backtesting.py:100-104]() |
| `scatter` | `True`, `False` | Scatter points vs connected line. [backtesting/backtesting.py:109-110]() |

**Sources:** [backtesting/backtesting.py:97-110]()

---

## Multi-Value Indicators

Some indicators return multiple values (e.g., MACD). Provide a list of names to `Strategy.I()` to handle them: [backtesting/backtesting.py:94-95]()

```python
# MACD returns (macd, signal, histogram)
self.macd = self.I(talib.MACD, self.data.Close, 
                   name=['MACD', 'Signal', 'Hist'])
```

If the indicator returns a `pd.DataFrame`, it is converted to a 2D array and transposed. [backtesting/backtesting.py:148-158]()

**Sources:** [backtesting/backtesting.py:148-163]()

---

## Multi-Timeframe Indicators

For indicators computed on higher timeframes, use `resample_apply()` from `backtesting.lib`. This function handles the resampling of data, application of the indicator, and re-indexing back to the strategy's base timeframe. [backtesting/lib.py:207-335]()

**Sources:** [backtesting/lib.py:207-335]()

---

## Summary of Key Entities

```mermaid
classDiagram
    class Strategy {
        -_indicators: List
        +I(func, *args, **kwargs)
        +init()
        +next()
    }
    class _Indicator {
        +name: str
        +_opts: dict
        +s: pd.Series
        +df: pd.DataFrame
    }
    class _Data {
        +Close: _Array
        +_set_length(length)
    }
    Strategy "1" *-- "*" _Indicator
    Strategy "1" *-- "1" _Data
```

**Sources:** [backtesting/backtesting.py:41-52](), [backtesting/_util.py:152-156]()

---

# Page: Strategy Optimization

# Strategy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/backtesting.py](backtesting/backtesting.py)
- [backtesting/test/__main__.py](backtesting/test/__main__.py)
- [backtesting/test/_test.py](backtesting/test/_test.py)
- [doc/examples/Parameter Heatmap & Optimization.ipynb](doc/examples/Parameter Heatmap & Optimization.ipynb)
- [doc/examples/Parameter Heatmap & Optimization.py](doc/examples/Parameter Heatmap & Optimization.py)

</details>



## Purpose and Scope

This document explains how to optimize trading strategies in `backtesting.py` by finding the optimal parameters for a strategy to maximize performance metrics. While [Strategy Development](3) covers creating trading strategies and [Technical Indicators](3.2) discusses indicators used in strategies, this page focuses specifically on tuning strategy parameters for optimal performance.

## Overview of Strategy Optimization

Strategy optimization in `backtesting.py` allows you to systematically test different parameter combinations to find those that maximize performance metrics such as returns, Sharpe ratio, or any other statistical measure. The optimization process is primarily handled by the `Backtest.optimize` method [backtesting/backtesting.py:780-823]().

### Optimization Process Workflow

```mermaid
flowchart TD
    A["Define Strategy with Parameters"] --> B["Configure Parameter Space"]
    B --> C["Set Parameter Constraints"]
    C --> D["Choose Optimization Method"]
    D --> E["Select Performance Metric"]
    E --> F["Execute Backtest.optimize()"]
    F --> G["Analyze Results (stats, heatmap)"]
    G --> |"Refine Parameters"| B
```

Sources:
- [backtesting/backtesting.py:780-823]()
- [doc/examples/Parameter Heatmap & Optimization.py:107-116]()

## Optimization Methods

`backtesting.py` provides three main optimization methods, each with different trade-offs between thoroughness and computational efficiency:

### Grid Search
The default optimization method is grid search, which evaluates all possible combinations of parameters (within constraints). It's thorough but can be computationally expensive for large parameter spaces.

### Randomized Grid Search
This method randomly samples from the parameter space when `max_tries` is specified [backtesting/backtesting.py:780-823](), evaluating only a subset of possible combinations. It is more efficient than exhaustive grid search for large parameter spaces.

### Model-based Optimization (SAMBO)
SAMBO (Sequential Approximate Model-Based Optimization) uses decision trees (forests) to guide the search process, focusing on promising areas of the parameter space to converge on optimal values with fewer evaluations [doc/examples/Parameter Heatmap & Optimization.py:181-188]().

### Method Mapping

```mermaid
flowchart LR
    subgraph "Optimization Space"
        A["Backtest.optimize()"]
    end
    
    subgraph "Code Implementation"
        B["method='grid'"]
        C["method='random'"]
        D["method='sambo'"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --- E["itertools.product() exhaustive search"]
    C --- F["numpy.random.default_rng() sampling"]
    D --- G["sambo.Optimizer logic"]
```

Sources:
- [backtesting/backtesting.py:17-24]()
- [backtesting/backtesting.py:780-823]()
- [doc/examples/Parameter Heatmap & Optimization.py:181-188]()

## Using Backtest.optimize()

The `Backtest.optimize()` method is the core interface for strategy optimization.

### Key Parameters and Returns

```mermaid
classDiagram
    class Backtest {
        +optimize(maximize, method, max_tries, constraint, return_heatmap, ...)
    }
    class Strategy {
        +n1: int
        +n2: int
    }
    class Returns {
        +stats: pd.Series
        +heatmap: pd.Series
        +optimize_result: sambo.OptimizeResult
    }
    
    Backtest --> Strategy : Optimizes attributes
    Backtest ..> Returns : Returns tuple
```

- **Parameter Space**: Passed as keyword arguments (e.g., `n1=range(10, 100)`). Parameters must be defined as class variables in the `Strategy` subclass [backtesting/backtesting.py:65-75]().
- **constraint**: A callable that takes a `namedtuple` of parameters and returns `bool`. If `False`, the combination is skipped [backtesting/backtesting.py:780-823]().
- **maximize**: A string name of the metric to maximize from the result stats (e.g., `'Equity Final [$]'`, `'Sharpe Ratio'`) [backtesting/backtesting.py:780-823]().
- **return_heatmap**: If `True`, returns a `pd.Series` with a `MultiIndex` of all tried parameter combinations [doc/examples/Parameter Heatmap & Optimization.py:119-124]().

Sources:
- [backtesting/backtesting.py:65-75]()
- [backtesting/backtesting.py:780-823]()
- [doc/examples/Parameter Heatmap & Optimization.py:119-124]()

## Parameter Constraints

Parameter constraints ensure logical relationships between parameters. This is critical to avoid testing invalid scenarios (e.g., a "fast" moving average period being longer than a "slow" one).

```python
# Example from documentation
stats, heatmap = backtest.optimize(
    n1=range(10, 110, 10),
    n2=range(20, 210, 20),
    # Constraint ensures n_exit < n_enter < n1 < n2
    constraint=lambda p: p.n_exit < p.n_enter < p.n1 < p.n2,
    maximize='Equity Final [$]',
    return_heatmap=True)
```

Sources:
- [doc/examples/Parameter Heatmap & Optimization.py:107-116]()

## Visualizing Optimization Results

### Heatmap Visualization
The `heatmap` returned by `Backtest.optimize()` is a `pd.Series` indexed with a `MultiIndex` of parameters. The values correspond to the `maximize` metric.

To visualize relationships between two parameters, you can use `groupby` and `unstack` [doc/examples/Parameter Heatmap & Optimization.py:141-143]():

```python
hm = heatmap.groupby(['n1', 'n2']).mean().unstack()
```

### plot_heatmaps()
The library provides `backtesting.lib.plot_heatmaps()` to generate interactive Bokeh heatmaps for all parameter combinations [backtesting/test/_test.py:29]().

```python
from backtesting.lib import plot_heatmaps
plot_heatmaps(heatmap, agg='mean')
```

Sources:
- [backtesting/test/_test.py:29]()
- [doc/examples/Parameter Heatmap & Optimization.py:141-143]()
- [doc/examples/Parameter Heatmap & Optimization.py:175-178]()

## Performance and Parallelization

Optimization can be computationally intensive. `backtesting.py` leverages parallel processing to speed up the execution of multiple backtest runs.

### Implementation Details
- **Multiprocessing**: Uses `multiprocessing` for parallel execution of strategy instances.
- **Shared Memory**: Uses `backtesting._util.SharedMemoryManager` to efficiently share data across processes without excessive serialization overhead [backtesting/backtesting.py:28-31]().
- **Batching**: Large parameter sets are processed in batches using `backtesting._util._batch` [backtesting/backtesting.py:28-31]().

```mermaid
flowchart TD
    subgraph MainProcess ["Main Process"]
        A["Backtest.optimize()"]
        B["_batch() parameters"]
    end
    
    subgraph WorkerPool ["Worker Pool (multiprocessing)"]
        C["Strategy.run() Task 1"]
        D["Strategy.run() Task 2"]
        E["Strategy.run() Task N"]
    end
    
    subgraph SharedMem ["Shared Memory"]
        F["OHLC Data"]
    end
    
    A --> B
    B --> C & D & E
    C & D & E -.-> |"Read-only access"| F
```

Sources:
- [backtesting/backtesting.py:28-31]()
- [backtesting/test/_test.py:2-7]()

## Best Practices

### Avoiding Overfitting
Optimization can lead to "curve fitting." To mitigate this:
1. **Constraint Logic**: Use `constraint` to enforce physically/economically meaningful parameter relationships [doc/examples/Parameter Heatmap & Optimization.py:112]().
2. **Visual Analysis**: Use `plot_heatmaps` to find "broad plateaus" of profitability rather than isolated spikes, which are likely noise [doc/examples/Parameter Heatmap & Optimization.py:164-165]().
3. **Random State**: Use `random_state` for reproducibility when using randomized search or SAMBO [doc/examples/Parameter Heatmap & Optimization.py:115]().

### Metric Selection
While `Equity Final [$]` is common, risk-adjusted metrics like `Sharpe Ratio` or `Sortino Ratio` often yield more robust strategies [backtesting/backtesting.py:780-823]().

Sources:
- [backtesting/backtesting.py:780-823]()
- [doc/examples/Parameter Heatmap & Optimization.py:112-115]()
- [doc/examples/Parameter Heatmap & Optimization.py:164-165]()

---

# Page: Data Handling

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/backtesting.py](backtesting/backtesting.py)
- [backtesting/lib.py](backtesting/lib.py)

</details>



## Purpose and Scope

This document explains how to prepare and work with OHLC (Open-High-Low-Close) market data for backtesting in the `backtesting.py` framework. It covers the required data format, validation rules, custom data columns, and how data is accessed within strategies during backtest execution.

For information about working with multiple timeframes, see [Multiple Time Frames](#4.1). For data aggregation utilities and resampling dictionaries, see [Data Aggregation & Resampling](#4.2). For details about internal data structure implementations, see [Data Structures (_Data, _Array, _Indicator)](#2.3).

---

## Required Data Format

The `Backtest` class requires market data as a `pandas.DataFrame` with specific columns. The framework performs extensive validation during initialization to ensure data integrity.

### Column Requirements

| Column | Required | Type | Description |
|--------|----------|------|-------------|
| `Open` | Yes | numeric | Opening price of the bar |
| `High` | Yes | numeric | Highest price during the bar |
| `Low` | Yes | numeric | Lowest price during the bar |
| `Close` | Yes | numeric | Closing price of the bar |
| `Volume` | No* | numeric | Trading volume during the bar |

\* If `Volume` is not provided, it will be automatically set to `NaN` for all bars.

Sources: [backtesting/backtesting.py:1218-1226]()

### Minimal Data Example

```python
import pandas as pd
import numpy as np

# Minimal example with only required columns
data = pd.DataFrame({
    'Open': [100, 101, 102],
    'High': [102, 103, 104],
    'Low': [99, 100, 101],
    'Close': [101, 102, 103]
})

# If you only have Close prices, duplicate them
data = pd.DataFrame({'Close': [100, 101, 102]})
data['Open'] = data['High'] = data['Low'] = data['Close']
```

### Index Requirements

The DataFrame index can be one of three types:

1. **`pd.DatetimeIndex`** (Recommended) - Timestamps for each bar
2. **`pd.RangeIndex`** - Sequential integer indices
3. **Numeric index** - Unix timestamps (automatically converted to datetime)

Title: Index Processing Logic
```mermaid
graph TB
    subgraph "Index Type Processing"
        Input["Input DataFrame Index"]
        CheckDT{"Is DatetimeIndex?"}
        CheckRange{"Is RangeIndex?"}
        CheckNumeric{"Is Numeric?"}
        CheckTimestamp{"Large numbers<br/>(> 1975 timestamp)?"}
        Convert["Convert to DatetimeIndex"]
        UseAsIs["Use as-is"]
        Warn["Warning: Not datetime"]
        
        Input --> CheckDT
        CheckDT -->|Yes| UseAsIs
        CheckDT -->|No| CheckRange
        CheckRange -->|Yes| Warn
        CheckRange -->|No| CheckNumeric
        CheckNumeric -->|Yes| CheckTimestamp
        CheckNumeric -->|No| Warn
        CheckTimestamp -->|Yes| Convert
        CheckTimestamp -->|No| Warn
        
        Convert --> UseAsIs
        Warn --> UseAsIs
    end
```

**Index Processing in Code:**

Sources: [backtesting/backtesting.py:1208-1216]()

The framework automatically:
- Converts large numeric indices to `DatetimeIndex` if they appear to be Unix timestamps.
- Warns if a non-datetime index is used (but still proceeds).
- Sorts the data if the index is not monotonically increasing.

---

## Data Validation and Preprocessing

The `Backtest.__init__` method performs comprehensive validation when data is provided.

### Validation Sequence

Title: Backtest Initialization Validation Flow
```mermaid
sequenceDiagram
    participant User
    participant Backtest
    participant Validation
    
    User->>Backtest: __init__(data=df, ...)
    
    Backtest->>Validation: Check is DataFrame
    Validation-->>Backtest: TypeError if not
    
    Backtest->>Validation: Copy DataFrame (shallow)
    
    Backtest->>Validation: Convert numeric index to datetime
    Note over Validation: If index looks like timestamps
    
    Backtest->>Validation: Add Volume column if missing
    Note over Validation: Set to np.nan
    
    Backtest->>Validation: Check not empty
    Validation-->>Backtest: ValueError if len(data) == 0
    
    Backtest->>Validation: Check required columns exist
    Validation-->>Backtest: ValueError if OHLC columns missing
    
    Backtest->>Validation: Check for NaN in OHLC
    Validation-->>Backtest: ValueError if any NaN found
    
    Backtest->>Validation: Check prices vs initial cash
    Note over Validation: Warning if prices > cash
    
    Backtest->>Validation: Check index is sorted
    Note over Validation: Warning + auto-sort if not
    
    Backtest->>Validation: Check index type
    Note over Validation: Warning if not DatetimeIndex
    
    Backtest-->>User: Ready for run()
```

Sources: [backtesting/backtesting.py:1180-1254]()

### Common Validation Errors

| Error Type | Cause | Solution |
|------------|-------|----------|
| `TypeError: 'data' must be a pandas.DataFrame` | Non-DataFrame passed | Convert data to `pd.DataFrame` |
| `ValueError: OHLC 'data' is empty` | Empty DataFrame | Ensure data has at least one row |
| `ValueError: 'data' must be a pandas.DataFrame with columns 'Open', 'High', 'Low', 'Close'` | Missing required columns | Add all OHLC columns |
| `ValueError: Some OHLC values are missing (NaN)` | NaN values in price data | Use `df.dropna()` or `df.interpolate()` |

Sources: [backtesting/backtesting.py:1182-1230]()

---

## Custom Data Columns

One powerful feature of the framework is the ability to include additional columns beyond OHLC for use in strategy logic. These custom columns are preserved and accessible within the strategy via the `_Data` wrapper.

### Accessing Custom Columns in Strategies

The `self.data` object within a strategy provides access to all columns, including custom ones.

Title: Data Access Bridge
```mermaid
graph LR
    subgraph "DataFrame Columns"
        OHLC["OHLC Columns<br/>(Required)"]
        Volume["Volume<br/>(Optional)"]
        Custom["Custom Columns<br/>(User-defined)"]
    end
    
    subgraph "_Data Wrapper"
        DataObj["_Data (self.data)"]
        Properties["Built-in Properties:<br/>Open, High, Low,<br/>Close, Volume, index"]
        GetItem["__getitem__ / __getattr__<br/>for custom columns"]
    end
    
    subgraph "Strategy Access"
        ArrayAccess["_Array Access:<br/>self.data.CustomFeature"]
        SeriesAccess["Series Access:<br/>self.data.CustomFeature.s"]
        DFAccess["DataFrame Access:<br/>self.data.df"]
    end
    
    OHLC --> DataObj
    Volume --> DataObj
    Custom --> DataObj
    
    DataObj --> Properties
    DataObj --> GetItem
    
    Properties --> ArrayAccess
    GetItem --> ArrayAccess
    
    ArrayAccess --> SeriesAccess
    ArrayAccess --> DFAccess
```

Sources: [backtesting/_util.py:156-249](), [backtesting/backtesting.py:276-302]()

---

## Data Access Within Strategies

The `self.data` object is a `_Data` instance that provides optimized access to price data and custom columns during strategy execution.

### The _Data Wrapper Class

Title: Core Data Entity Relationships
```mermaid
classDiagram
    class _Data {
        -__df: pd.DataFrame
        -__len: int
        -__cache: Dict
        -__arrays: Dict
        +Open: _Array
        +High: _Array
        +Low: _Array
        +Close: _Array
        +Volume: _Array
        +index: pd.DatetimeIndex
        +df: pd.DataFrame
        +pip: float
        +__getitem__(item)
        +__getattr__(item)
        +_set_length(length)
        +_update()
    }
    
    class _Array {
        +name: str
        +_opts: dict
        +s: pd.Series
        +df: pd.DataFrame
        +to_series()
    }
    
    class Strategy {
        +data: _Data
        +init()
        +next()
    }
    
    _Data o-- _Array : "returns"
    Strategy --> _Data : "accesses via self.data"
```

Sources: [backtesting/_util.py:156-249](), [backtesting/_util.py:96-153]()

### Progressive Data Revelation

A critical aspect of data handling is that **data arrays are progressively revealed during backtest execution**:

Title: Strategy Data Revelation Loop
```mermaid
sequenceDiagram
    participant Strategy as Strategy.init()
    participant Data as self.data
    participant Next as Strategy.next()
    
    Note over Strategy,Data: During init(): Full Data Available
    Strategy->>Data: self.data.Close
    Data-->>Strategy: Full array [0...N]
    Note over Strategy: Precompute indicators on full data
    
    Note over Next,Data: During next(): Progressive Revelation
    
    loop For each bar i
        Next->>Data: self.data.Close (bar i)
        Data-->>Next: Array [0...i] (only up to current bar)
        Note over Next: self.data.Close[-1] = current bar
        Note over Next: self.data.Close[-2] = previous bar
    end
```

Sources: [backtesting/backtesting.py:276-302](), [backtesting/backtesting.py:1310-1349]()

### Array Access vs Series/DataFrame Access

Data columns are returned as `_Array` objects (numpy arrays) for performance, but can be converted to pandas objects when needed.

| Access Method | Return Type | Use Case | Performance |
|---------------|-------------|----------|-------------|
| `self.data.Close` | `_Array` (np.ndarray) | Fast numerical operations | ⚡ Fastest |
| `self.data.Close.s` | `pd.Series` | Pandas-style operations with index | 🐌 Slower |
| `self.data.df` | `pd.DataFrame` | Full DataFrame access | 🐌🐌 Slowest |

Sources: [backtesting/_util.py:134-149](), [backtesting/backtesting.py:74-179]()

### The .pip Property

The `_Data` object includes a `.pip` property that calculates the smallest price unit of change based on the Close prices, useful for setting precise stop-loss/take-profit levels.

Sources: [backtesting/_util.py:206-211]()

---

## Data Preparation Best Practices

### Pre-processing Checklist

Title: Data Preparation Workflow
```mermaid
graph TD
    Start["Raw Market Data"]
    
    CheckFormat{"Is DataFrame?"}
    ConvertDF["Convert to pd.DataFrame"]
    
    CheckCols{"Has OHLC columns?"}
    AddCols["Add missing columns<br/>(set Open=High=Low=Close)"]
    
    CheckNaN{"Any NaN in OHLC?"}
    HandleNaN["Drop or interpolate NaN"]
    
    CheckIndex{"Index sorted?"}
    SortIndex["Sort by index"]
    
    CheckDT{"Is DatetimeIndex?"}
    SetDT["Set DatetimeIndex"]
    
    AddCustom["Add custom columns<br/>(optional)"]
    
    Ready["Ready for Backtest"]
    
    Start --> CheckFormat
    CheckFormat -->|No| ConvertDF
    CheckFormat -->|Yes| CheckCols
    ConvertDF --> CheckCols
    
    CheckCols -->|No| AddCols
    CheckCols -->|Yes| CheckNaN
    AddCols --> CheckNaN
    
    CheckNaN -->|Yes| HandleNaN
    CheckNaN -->|No| CheckIndex
    HandleNaN --> CheckIndex
    
    CheckIndex -->|No| SortIndex
    CheckIndex -->|Yes| CheckDT
    SortIndex --> CheckDT
    
    CheckDT -->|No| SetDT
    CheckDT -->|Yes| AddCustom
    SetDT --> AddCustom
    
    AddCustom --> Ready
```

Sources: [backtesting/backtesting.py:1180-1254]()

---

## Summary

Data handling in `backtesting.py` is designed to be straightforward while providing flexibility for custom data and optimized performance:

1. **Format**: Provide a `pd.DataFrame` with OHLC columns and optional Volume.
2. **Index**: Use `DatetimeIndex` for best results.
3. **Validation**: The framework performs extensive validation during `Backtest` initialization.
4. **Custom Data**: Add any number of custom columns alongside OHLC data; they are accessible via `self.data`.
5. **Access**: Use `self.data` for optimized array access; data is progressively revealed in `next()`.

For advanced topics such as working with multiple timeframes or resampling data, see the related pages: [Multiple Time Frames](#4.1) and [Data Aggregation & Resampling](#4.2).

---

# Page: Multiple Time Frames

# Multiple Time Frames

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/lib.py](backtesting/lib.py)
- [doc/examples/Multiple Time Frames.ipynb](doc/examples/Multiple Time Frames.ipynb)
- [doc/examples/Multiple Time Frames.py](doc/examples/Multiple Time Frames.py)

</details>



## Purpose and Scope

This document explains how to work with multiple time frames in `backtesting.py`. Trading strategies often need to analyze market data at different time resolutions (e.g., daily and weekly) to make more informed decisions. This page covers the core functionality that enables multi-timeframe analysis, particularly focusing on the `resample_apply` function and how to implement strategies that leverage data across different time frames.

For implementing basic strategies with a single time frame, see [Strategy Development](#3).

## Understanding Multiple Time Frames

Trading across multiple time frames involves analyzing the same instrument at different time resolutions (e.g., minutes, hours, days, weeks). In `backtesting.py`, you always provide data in the lowest time frame you want to analyze, then resample it to higher time frames as needed [doc/examples/Multiple Time Frames.py:67-68]().

### Multiple Time Frame Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Daily Data'"]
        B["'Weekly RSI'"]
        C["'Market Entry'"]
    end

    subgraph "Code Entity Space"
        Data["_Data Object (Lowest TF)"]
        Resample["resample_apply()"]
        Indicator["_Indicator Object"]
        StrategyNext["Strategy.next()"]
    end

    A <--> Data
    B <--> Resample
    B <--> Indicator
    C <--> StrategyNext

    Data -- "passed to" --> Resample
    Resample -- "returns" --> Indicator
    Indicator -- "accessed in" --> StrategyNext
```

Sources: [backtesting/lib.py:207-213](), [backtesting/backtesting.py:343-345]()

## The `resample_apply` Function

The core function for working with multiple time frames is `resample_apply`, located in `backtesting.lib`. It handles the entire process of resampling, indicator application, and synchronization back to the base time frame [backtesting/lib.py:207-212]().

### Function Signature and Parameters

```python
resample_apply(rule, func, series, *args, agg=None, **kwargs)
```

| Parameter | Description |
|-----------|-------------|
| `rule`    | Pandas offset string (e.g., 'W' for weekly, 'M' for monthly) [backtesting/lib.py:207]() |
| `func`    | The indicator function to apply on the resampled series [backtesting/lib.py:208]() |
| `series`  | The data series (from `Strategy.data`) to resample [backtesting/lib.py:209]() |
| `agg`     | Aggregation function/dict for resampled groups (defaults to `OHLCV_AGG` logic) [backtesting/lib.py:211]() |
| `*args`   | Additional arguments passed to `func` [backtesting/lib.py:210]() |
| `**kwargs`| Additional keyword arguments passed to `func` [backtesting/lib.py:212]() |

Sources: [backtesting/lib.py:207-212]()

### Implementation Logic

```mermaid
flowchart TD
    subgraph "resample_apply(rule, func, series, ...)"
        Input["Input Series\n(pd.Series or _Array)"] --> IsData{Is series\nStrategy.data?}
        IsData -- Yes --> UseBase[Use series._base]
        IsData -- No --> UseRaw[Use raw series]
        
        UseBase & UseRaw --> Resample["resample(rule, label='right')"]
        Resample --> Aggregate["agg(agg or OHLCV_AGG)"]
        Aggregate --> ApplyFunc["func(aggregated_data, *args, **kwargs)"]
        ApplyFunc --> Reindex["reindex(original_index)"]
        Reindex --> FFill["fillna(method='ffill')"]
        FFill --> Wrap["Return as _Indicator"]
    end
```

The function performs several key operations to ensure data integrity:
1. It identifies the base data to avoid operating on partial slices [backtesting/lib.py:284-288]().
2. It resamples using `label='right'` to prevent look-ahead bias [backtesting/lib.py:301]().
3. It uses `OHLCV_AGG` rules if the series name matches standard OHLCV columns [backtesting/lib.py:291-299]().
4. It reindexes back to the original frequency and forward-fills values to align with the `Strategy.next()` loop [backtesting/lib.py:321-329]().

Sources: [backtesting/lib.py:284-335]()

## Implementing Multi-Timeframe Strategies

### Creating Indicators on Different Time Frames

In a `Strategy.init()` method, standard indicators are typically wrapped in `self.I()`. `resample_apply` is designed to be used within `self.I()` to ensure the resulting multi-timeframe indicator is properly tracked and plotted [doc/examples/Multiple Time Frames.py:81-92]().

```python
def init(self):
    # Base timeframe indicator (Daily)
    self.daily_rsi = self.I(RSI, self.data.Close, 30)
    
    # Higher timeframe indicator (Weekly)
    self.weekly_rsi = self.I(resample_apply, 'W-FRI', RSI, self.data.Close, 30)
```

Sources: [doc/examples/Multiple Time Frames.py:87-92]()

### Data Flow in Multi-Timeframe Analysis

```mermaid
flowchart TD
    subgraph "Strategy Logic Execution"
        Data["self.data (Daily)"]
        
        subgraph "Indicators"
            SMA10["SMA(10)"]
            DailyRSI["RSI(30)"]
            WeeklyRSI["resample_apply('W-FRI', RSI, ...)"]
        end
        
        subgraph "next() iteration"
            Check["Check: WeeklyRSI[-1] > DailyRSI[-1]"]
            Signal["Signal: Buy/Sell"]
        end
        
        Data --> SMA10
        Data --> DailyRSI
        Data --> WeeklyRSI
        
        SMA10 --> Check
        DailyRSI --> Check
        WeeklyRSI --> Check
        Check --> Signal
    end
```

Sources: [doc/examples/Multiple Time Frames.py:95-109]()

## Aggregation Rules for Resampling

When resampling OHLCV data, `backtesting.py` provides the `OHLCV_AGG` dictionary to maintain OHLC semantics [backtesting/lib.py:34-40]().

| Column | Aggregation Rule | Description |
|--------|------------------|-------------|
| `Open` | `'first'` | First price of the new period |
| `High` | `'max'` | Highest price in the period |
| `Low` | `'min'` | Lowest price in the period |
| `Close`| `'last'` | Final price of the period |
| `Volume`| `'sum'` | Total volume in the period |

Sources: [backtesting/lib.py:34-40]()

## Best Practices and Considerations

### Avoiding Look-Ahead Bias
The library uses `label='right'` in `resample_apply` [backtesting/lib.py:301](). This ensures that an indicator value for a "Weekly" bar is only available to the strategy at the timestamp of the *end* of that week, preventing the strategy from "knowing" the weekly close before it happens in daily time.

### Handling `_Array` and `_Data`
`resample_apply` is optimized to work with the internal `_Array` and `_Data` structures. It automatically retrieves the full underlying `_base` series if a slice is passed, ensuring that indicators have enough history to compute correctly even during the warmup period [backtesting/lib.py:284-288]().

### Warmup Period
Higher time frames require more data. If you use a Weekly RSI(30), the strategy will need 30 weeks of daily data before the `weekly_rsi` indicator produces its first non-NaN value [backtesting/lib.py:321-329]().

Sources: [backtesting/lib.py:284-335](), [doc/examples/Multiple Time Frames.py:67-68]()

---

# Page: Data Aggregation & Resampling

# Data Aggregation & Resampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/_plotting.py](backtesting/_plotting.py)
- [backtesting/lib.py](backtesting/lib.py)

</details>



This page documents the data aggregation and resampling utilities provided by `backtesting.py` for handling multi-timeframe analysis and data downsampling operations. These utilities allow strategies to work with indicators computed on different timeframes (e.g., hourly data aggregated to daily) and handle visualization of large datasets efficiently.

For information about using `resample_apply()` within strategies for multi-timeframe indicators, see [Multiple Time Frames](#4.1). For visualization functions, see [Plotting Functions](#5.2).

## Overview

The framework provides three main components for data aggregation and resampling:

1.  **Aggregation dictionaries** (`OHLCV_AGG`, `TRADES_AGG`, `_EQUITY_AGG`) that define rules for combining data when resampling.
2.  **`resample_apply()` function** for applying indicators to resampled timeframes within strategies.
3.  **Automatic resampling** in the plotting system when datasets are too large to visualize efficiently.

### Data Flow Diagram

```mermaid
graph TB
    subgraph "Input Data Space"
        OHLC["OHLC DataFrame<br/>(backtesting.Backtest data)"]
        Trades["Trade History<br/>(stats['_trades'])"]
        Equity["Equity Curve<br/>(stats['_equity_curve'])"]
    end
    
    subgraph "Code Entity Space (lib.py)"
        OHLCV_AGG["OHLCV_AGG<br/>OrderedDict"]
        TRADES_AGG["TRADES_AGG<br/>OrderedDict"]
        _EQUITY_AGG["_EQUITY_AGG<br/>dict"]
    end
    
    subgraph "Processing Logic"
        resample_apply["resample_apply()<br/>(lib.py)"]
        _maybe_resample_data["_maybe_resample_data()<br/>(_plotting.py)"]
    end
    
    subgraph "Output Results"
        ResampledData["Resampled Plotting Data"]
        Indicators["Multi-timeframe<br/>_Indicator objects"]
    end
    
    OHLC --> OHLCV_AGG
    Trades --> TRADES_AGG
    Equity --> _EQUITY_AGG
    
    OHLCV_AGG --> resample_apply
    OHLCV_AGG --> _maybe_resample_data
    TRADES_AGG --> _maybe_resample_data
    _EQUITY_AGG --> _maybe_resample_data
    
    OHLC --> resample_apply
    OHLC --> _maybe_resample_data
    Trades --> _maybe_resample_data
    Equity --> _maybe_resample_data
    
    resample_apply --> Indicators
    _maybe_resample_data --> ResampledData
```

Sources: [backtesting/lib.py:34-70](), [backtesting/lib.py:207-212](), [backtesting/_plotting.py:117-145]()

## Aggregation Dictionaries

The framework defines three aggregation dictionaries in `backtesting/lib.py` that specify how to combine data when resampling to lower frequencies.

### OHLCV_AGG

`OHLCV_AGG` is an `OrderedDict` that defines aggregation rules for OHLC (Open-High-Low-Close) price data with volume. [backtesting/lib.py:34-40]()

| Column | Aggregation Rule | Description |
| :--- | :--- | :--- |
| `Open` | `'first'` | First open price in the period |
| `High` | `'max'` | Maximum high price in the period |
| `Low` | `'min'` | Minimum low price in the period |
| `Close` | `'last'` | Last close price in the period |
| `Volume` | `'sum'` | Total volume in the period |

**Usage Example:**
```python
df.resample('4H', label='right').agg(OHLCV_AGG).dropna()
```
The `label='right'` parameter ensures that the timestamp represents the end of the period, avoiding look-ahead bias. [backtesting/lib.py:44-45]()

### TRADES_AGG

`TRADES_AGG` defines rules for aggregating trade history data. This is used when resampling trade logs to analyze performance over different time periods. [backtesting/lib.py:47-58]()

| Column | Aggregation Rule | Description |
| :--- | :--- | :--- |
| `Size` | `'sum'` | Total position size across trades |
| `EntryBar` | `'first'` | First entry bar index in the period |
| `ExitBar` | `'last'` | Last exit bar index in the period |
| `EntryPrice` | `'mean'` | Average entry price |
| `ExitPrice` | `'mean'` | Average exit price |
| `PnL` | `'sum'` | Total profit/loss |
| `ReturnPct` | `'mean'` | Average return percentage |
| `EntryTime` | `'first'` | First entry timestamp |
| `ExitTime` | `'last'` | Last exit timestamp |
| `Duration` | `'sum'` | Total duration |

### _EQUITY_AGG

`_EQUITY_AGG` defines aggregation rules for equity curve data, used internally by the plotting system. [backtesting/lib.py:66-70]()

| Column | Aggregation Rule | Description |
| :--- | :--- | :--- |
| `Equity` | `'last'` | Final equity value in the period |
| `DrawdownPct` | `'max'` | Maximum drawdown percentage in the period |
| `DrawdownDuration` | `'max'` | Maximum drawdown duration in the period |

Sources: [backtesting/lib.py:34-70]()

## The resample_apply() Function

The `resample_apply()` function enables strategies to compute indicators on resampled (lower-frequency) data and automatically align them back to the original data index. [backtesting/lib.py:207-212]()

### resample_apply Logic Flow

```mermaid
graph TB
    subgraph "Execution Context"
        StrategyInit["Strategy.init()"]
    end
    
    subgraph "resample_apply() Logic"
        Input["Input:<br/>rule, func, series"]
        FrameCheck["Inspect Stack Frames<br/>(currentframe)"]
        ConvSeries["Convert _Array to pd.Series"]
        DetermineAgg["Auto-select Aggregation<br/>(OHLCV_AGG or 'last')"]
        PandasResample["pd.resample(rule, label='right')"]
        ApplyFunc["Apply indicator func()"]
        Reindex["Reindex to original index<br/>(ffill)"]
        WrapI["Wrap with Strategy.I()"]
    end
    
    StrategyInit --> Input
    Input --> FrameCheck
    FrameCheck --> ConvSeries
    ConvSeries --> DetermineAgg
    DetermineAgg --> PandasResample
    PandasResample --> ApplyFunc
    ApplyFunc --> Reindex
    Reindex --> WrapI
    WrapI --> Result["Indicator Array"]
```

**Key Features:**

1.  **Automatic aggregation**: Selects appropriate aggregation from `OHLCV_AGG` based on the series name (e.g., if series name is "Close", it uses `OHLCV_AGG['Close']` which is `'last'`). [backtesting/lib.py:295-301]()
2.  **Automatic reindexing**: Resampled results are forward-filled and reindexed to match the original data frequency. [backtesting/lib.py:326-328]()
3.  **Strategy.I() wrapping**: When called from `Strategy.init()`, it automatically detects the strategy instance using frame inspection and wraps the result with `Strategy.I()`. [backtesting/lib.py:304-320]()
4.  **No Look-ahead Bias**: Always uses `label='right'` during resampling. [backtesting/lib.py:321]()

Sources: [backtesting/lib.py:207-336]()

## Automatic Resampling in Plotting

The plotting system automatically resamples data when datasets contain more than 10,000 candles (defined by `_MAX_CANDLES`) to ensure visualization performance. [backtesting/_plotting.py:113-117]()

### Downsampling Strategy

The function `_maybe_resample_data()` determines the target frequency based on the total timespan divided by 10,000. [backtesting/_plotting.py:117-140]()

| Original Resolution | Possible Resample Targets |
| :--- | :--- |
| 1 min | 5min, 10min, 15min, 30min |
| 1 hour | 2h, 4h, 8h |
| 1 day | 1W, 1ME (1 month) |

### Resampling Execution Details

1.  **OHLC Data**: Resampled using `OHLCV_AGG`. [backtesting/_plotting.py:145]()
2.  **Indicators**: Resampled using `mean()` if possible, otherwise `first()`. [backtesting/_plotting.py:147-153]()
3.  **Equity**: Resampled using `_EQUITY_AGG`. [backtesting/_plotting.py:162]()
4.  **Trades**: Resampled on `ExitTime`. [backtesting/_plotting.py:179]()
    *   `ReturnPct` is size-weighted: `((df['Size'].abs() * df['ReturnPct']) / df['Size'].abs().sum()).sum()`. [backtesting/_plotting.py:165-167]()
    *   `EntryBar` and `ExitBar` are re-mapped to the nearest resampled bar index using a nearest-neighbor lookup. [backtesting/_plotting.py:169-176]()

Sources: [backtesting/_plotting.py:113-187]()

## Summary of Entities

| Entity | Location | Role |
| :--- | :--- | :--- |
| `OHLCV_AGG` | `lib.py:34` | Rules for Open, High, Low, Close, Volume. |
| `TRADES_AGG` | `lib.py:47` | Rules for trade metrics like PnL and Duration. |
| `_EQUITY_AGG` | `lib.py:66` | Rules for Equity and Drawdown. |
| `resample_apply` | `lib.py:207` | Primary user-facing function for multi-timeframe indicators. |
| `_maybe_resample_data` | `_plotting.py:117` | Internal utility to downsample data for Bokeh visualization. |

Sources: [backtesting/lib.py:34-70](), [backtesting/lib.py:207-212](), [backtesting/_plotting.py:117-122]()

---

# Page: Visualization & Statistics

# Visualization & Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/_plotting.py](backtesting/_plotting.py)
- [backtesting/_stats.py](backtesting/_stats.py)

</details>



This document covers the visualization and statistics subsystems in backtesting.py, which analyze backtest results and present them through interactive charts and performance metrics. These systems process the output from `Backtest.run()` and `Backtest.optimize()` to compute performance statistics and generate visual reports.

For detailed information about specific performance metrics and their calculations, see [Performance Metrics](#5.1). For comprehensive documentation of plotting capabilities and Bokeh integration, see [Plotting Functions](#5.2). For optimization result visualization, see [Heatmaps & Optimization Visualization](#5.3).

## Overview

The visualization and statistics subsystems are implemented in two primary modules:

| Module | Purpose | Key Functions |
|--------|---------|---------------|
| `backtesting/_stats.py` | Computes performance metrics from trade history and equity data | `compute_stats()`, `compute_drawdown_duration_peaks()`, `geometric_mean()` |
| `backtesting/_plotting.py` | Generates interactive Bokeh visualizations of backtest results | `plot()`, `plot_heatmaps()`, `set_bokeh_output()` |

These modules work together to transform raw backtest results into actionable insights through statistical analysis and visual presentation.

## System Architecture

The following diagram illustrates how the visualization and statistics subsystems integrate with the core backtesting engine:

**Visualization and Statistics System Map**
```mermaid
graph TB
    subgraph "Core Engine [backtesting.py]"
        Backtest["Backtest"]
        Strategy["Strategy"]
        Broker["_Broker"]
    end
    
    subgraph "Raw Results [backtesting.py]"
        Trades["List[Trade]"]
        EquityCurve["equity: np.ndarray"]
        OHLC["ohlc_data: pd.DataFrame"]
        Indicators["indicators: List[_Indicator]"]
    end
    
    subgraph "Stats Engine [_stats.py]"
        ComputeStats["compute_stats()"]
        GeometricMean["geometric_mean()"]
        DDPeaks["compute_drawdown_duration_peaks()"]
        StatsClass["_Stats (pd.Series)"]
    end
    
    subgraph "Statistics Output"
        Metrics["Performance Metrics<br/>(Sharpe, Win Rate, etc.)"]
        EquityDF["_equity_curve: pd.DataFrame"]
        TradesDF["_trades: pd.DataFrame"]
    end
    
    subgraph "Plotting Engine [_plotting.py]"
        PlotFunc["plot()"]
        PlotHeatmaps["plot_heatmaps()"]
        BokehOutput["set_bokeh_output()"]
    end
    
    subgraph "Visualization Output"
        InteractiveChart["Interactive Bokeh Chart<br/>(OHLC, Equity, Indicators)"]
        HeatmapGrid["Parameter Heatmaps<br/>(Optimization Results)"]
    end
    
    Backtest --> Trades
    Backtest --> EquityCurve
    Backtest --> OHLC
    Strategy --> Indicators
    
    Trades --> ComputeStats
    EquityCurve --> ComputeStats
    OHLC --> ComputeStats
    Strategy --> ComputeStats
    
    ComputeStats --> GeometricMean
    ComputeStats --> DDPeaks
    ComputeStats --> StatsClass
    
    StatsClass --> Metrics
    StatsClass --> EquityDF
    StatsClass --> TradesDF
    
    Metrics --> PlotFunc
    EquityDF --> PlotFunc
    TradesDF --> PlotFunc
    Indicators --> PlotFunc
    OHLC --> PlotFunc
    
    PlotFunc --> InteractiveChart
    
    Metrics --> PlotHeatmaps
    PlotHeatmaps --> HeatmapGrid
```

**Sources:** [backtesting/_stats.py:37-189](), [backtesting/_plotting.py:190-718]()

## Data Flow Through Statistics Computation

The `compute_stats()` function is the primary entry point for statistical analysis. It processes trade data, equity curves, and OHLC data to produce comprehensive performance metrics:

**ComputeStats Data Processing Flow**
```mermaid
graph LR
    subgraph "Input Data Entities"
        TradesInput["trades: List[Trade] or pd.DataFrame"]
        EquityInput["equity: np.ndarray"]
        OHLCInput["ohlc_data: pd.DataFrame"]
        StrategyInput["strategy_instance: Strategy | None"]
        RFR["risk_free_rate: float = 0"]
    end
    
    subgraph "compute_stats() Internal Logic"
        DDCalc["Drawdown Calculation<br/>dd = 1 - equity / cummax(equity)"]
        DDDur["compute_drawdown_duration_peaks()"]
        EquityDFBuild["Build equity_df<br/>(Equity, DrawdownPct, DrawdownDuration)"]
        TradesDFBuild["Build trades_df<br/>(Size, Entry/Exit, PnL, etc.)"]
        IndicatorJoin["Join indicator values<br/>at entry/exit bars"]
        MetricsCalc["Calculate Metrics<br/>(Sharpe, Sortino, Win Rate, etc.)"]
    end
    
    subgraph "Output: _Stats (pd.Series)"
        BasicMetrics["Start, End, Duration<br/>Equity Final, Return"]
        RiskMetrics["Sharpe Ratio, Sortino Ratio<br/>Volatility, Max Drawdown"]
        TradeMetrics["# Trades, Win Rate<br/>Avg Trade, Profit Factor"]
        PrivateData["_strategy, _equity_curve<br/>_trades"]
    end
    
    TradesInput --> TradesDFBuild
    EquityInput --> DDCalc
    OHLCInput --> MetricsCalc
    StrategyInput --> IndicatorJoin
    RFR --> MetricsCalc
    
    DDCalc --> DDDur
    DDDur --> EquityDFBuild
    
    TradesDFBuild --> IndicatorJoin
    IndicatorJoin --> MetricsCalc
    EquityDFBuild --> MetricsCalc
    
    MetricsCalc --> BasicMetrics
    MetricsCalc --> RiskMetrics
    MetricsCalc --> TradeMetrics
    MetricsCalc --> PrivateData
```

**Sources:** [backtesting/_stats.py:37-189]()

## Data Flow Through Visualization

The `plot()` function transforms statistical results and raw data into interactive Bokeh charts. It handles data resampling, indicator plotting, trade markers, and equity curve visualization:

```mermaid
graph TB
    subgraph "Input to plot()"
        Results["results: pd.Series<br/>(from compute_stats)"]
        DF["df: pd.DataFrame<br/>(OHLC data)"]
        IndicatorsIn["indicators: List[_Indicator]"]
        PlotConfig["Configuration flags<br/>(plot_equity, plot_volume, etc.)"]
    end
    
    subgraph "Data Preparation"
        ExtractData["Extract _equity_curve<br/>and _trades from results"]
        Resample["_maybe_resample_data()<br/>(if > 10000 candles)"]
        ResetIndex["Reset index for Bokeh<br/>(linear x-axis)"]
    end
    
    subgraph "Figure Generation"
        MainOHLC["fig_ohlc: OHLC candlesticks<br/>_plot_ohlc()"]
        EquityFig["Equity curve figure<br/>_plot_equity_section()"]
        DDFig["Drawdown figure<br/>_plot_drawdown_section()"]
        PLFig["P/L markers figure<br/>_plot_pl_section()"]
        VolumeFig["Volume bars figure<br/>_plot_volume_section()"]
        IndicatorFigs["Indicator figures<br/>_plot_indicators()"]
        TradeFig["Trade markers on OHLC<br/>_plot_ohlc_trades()"]
    end
    
    subgraph "Bokeh Assembly"
        GridLayout["gridplot()<br/>(arrange figures vertically)"]
        Tooltips["HoverTool with<br/>formatted tooltips"]
        Crosshair["CrosshairTool<br/>(linked across figures)"]
        Autoscale["CustomJS callback<br/>for y-axis autoscaling"]
    end
    
    subgraph "Output"
        HTMLFile["HTML file or<br/>Jupyter notebook display"]
        BokehShow["show() browser or inline"]
    end
    
    Results --> ExtractData
    DF --> Resample
    IndicatorsIn --> Resample
    PlotConfig --> EquityFig
    
    ExtractData --> Resample
    Resample --> ResetIndex
    
    ResetIndex --> MainOHLC
    ResetIndex --> EquityFig
    ResetIndex --> DDFig
    ResetIndex --> PLFig
    ResetIndex --> VolumeFig
    ResetIndex --> IndicatorFigs
    ResetIndex --> TradeFig
    
    MainOHLC --> GridLayout
    EquityFig --> GridLayout
    DDFig --> GridLayout
    PLFig --> GridLayout
    VolumeFig --> GridLayout
    IndicatorFigs --> GridLayout
    
    GridLayout --> Tooltips
    GridLayout --> Crosshair
    GridLayout --> Autoscale
    
    Tooltips --> BokehShow
    Crosshair --> BokehShow
    Autoscale --> BokehShow
    BokehShow --> HTMLFile
```

**Sources:** [backtesting/_plotting.py:190-718]()

## Key Components and Their Roles

### Statistics Module (`_stats.py`)

**`compute_stats()` function** [backtesting/_stats.py:37-189]()

The primary statistics computation function. It accepts:
- `trades`: List of `Trade` objects or pre-processed DataFrame
- `equity`: NumPy array of equity values at each bar
- `ohlc_data`: DataFrame with OHLC data including the datetime index
- `strategy_instance`: Optional Strategy instance for extracting indicator values
- `risk_free_rate`: Risk-free rate for Sharpe/Sortino calculations (default: 0)

Returns a `_Stats` object (subclass of `pd.Series`) containing all computed metrics plus private fields `_strategy`, `_equity_curve`, and `_trades`.

**`compute_drawdown_duration_peaks()` function** [backtesting/_stats.py:14-27]()

Calculates drawdown duration and peak drawdown values from a drawdown series. Returns two Series: duration and peak drawdown at each point.

**`geometric_mean()` function** [backtesting/_stats.py:30-34]()

Computes the geometric mean of returns, used for annualized return calculations. Handles negative returns by returning 0.

**`_Stats` class** [backtesting/_stats.py:192-200]()

Custom subclass of `pd.Series` that provides formatted display of statistics with appropriate precision and row limits.

### Plotting Module (`_plotting.py`)

**`plot()` function** [backtesting/_plotting.py:190-718]()

The main plotting function that generates comprehensive backtest visualizations. Key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `results` | `pd.Series` | Output from `compute_stats()` |
| `df` | `pd.DataFrame` | OHLC data |
| `indicators` | `List[_Indicator]` | Strategy indicators to plot |
| `filename` | `str` | Output HTML filename (default: auto-generated) |
| `plot_equity` | `bool` | Show equity curve (default: True) |
| `plot_return` | `bool` | Show return curve (default: False) |
| `plot_volume` | `bool` | Show volume bars (default: True) |
| `plot_drawdown` | `bool` | Show drawdown chart (default: False) |
| `plot_trades` | `bool` | Show trade markers (default: True) |
| `resample` | `bool` or `str` | Resample if >10k candles (default: True) |
| `superimpose` | `bool` or `str` | Overlay downsampled OHLC (default: True) |

**`plot_heatmaps()` function** [backtesting/_plotting.py:721-785]()

Generates heatmap visualizations for optimization results. Requires a `pd.Series` with `MultiIndex` (returned by `Backtest.optimize(..., return_heatmap=True)`).

**`set_bokeh_output()` function** [backtesting/_plotting.py:63-70]()

Configures Bokeh output mode (notebook vs. file). Automatically detects Jupyter environments but can be overridden.

**Helper Functions** [backtesting/_plotting.py:73-115]()

- `_windos_safe_filename()`: Sanitizes filenames for Windows compatibility
- `_bokeh_reset()`: Resets Bokeh state between plots
- `_watermark()`: Adds branding watermark to figures
- `colorgen()`: Generates cycling colors for plot elements
- `lightness()`: Adjusts color lightness for visual hierarchy

## Data Resampling Strategy

When dealing with large datasets (>10,000 candles), the plotting system automatically resamples data to maintain performance:

```mermaid
graph TD
    CheckSize{"len(df) > 10000?"}
    CalcFreq["Calculate required frequency<br/>based on timespan / 10000"]
    ResampleOHLC["Resample OHLC with OHLCV_AGG"]
    ResampleIndicators["Resample indicators<br/>(mean or first)"]
    ResampleEquity["Resample equity with _EQUITY_AGG"]
    ResampleTrades["Resample trades with TRADES_AGG<br/>+ weighted returns"]
    ReturnOriginal["Return original data"]
    ReturnResampled["Return resampled data"]
    
    CheckSize -->|Yes| CalcFreq
    CheckSize -->|No| ReturnOriginal
    CalcFreq --> ResampleOHLC
    ResampleOHLC --> ResampleIndicators
    ResampleIndicators --> ResampleEquity
    ResampleEquity --> ResampleTrades
    ResampleTrades --> ReturnResampled
```

**Sources:** [backtesting/_plotting.py:117-187]()

The resampling process uses aggregation dictionaries from `backtesting.lib`:
- `OHLCV_AGG`: Aggregates OHLC data (first open, max high, min low, last close, sum volume) [backtesting/_plotting.py:144-145]()
- `TRADES_AGG`: Aggregates trade statistics (size, duration, entry/exit prices) [backtesting/_plotting.py:179-180]()
- `_EQUITY_AGG`: Aggregates equity curve data [backtesting/_plotting.py:162]()

## Configuration and Customization

### Bokeh Output Mode

The module automatically detects Jupyter notebook environments [backtesting/_plotting.py:51-60]() and configures Bokeh accordingly. Users can override this using `set_bokeh_output()` [backtesting/_plotting.py:63-70]().

### Plot Customization

The `plot()` function accepts numerous flags to customize the visualization including `plot_equity`, `plot_return`, `plot_pl`, `plot_volume`, `plot_drawdown`, and `plot_trades` [backtesting/_plotting.py:190-199]().

### Visual Constants

Key constants control the visual appearance:
- `_MAX_CANDLES = 10_000`: Maximum candles before resampling [backtesting/_plotting.py:113]()
- `_INDICATOR_HEIGHT = 50`: Default height for indicator subplots [backtesting/_plotting.py:114]()

## Statistics Computation Details

### Equity Curve Processing

The equity curve DataFrame contains three columns [backtesting/_stats.py:50-54]():
- `Equity`: Raw equity values
- `DrawdownPct`: Percentage drawdown from high-water mark
- `DrawdownDuration`: Duration of current drawdown period

### Trade DataFrame Enrichment

When `strategy_instance` is provided, the trades DataFrame is enriched with indicator values at entry and exit bars [backtesting/_stats.py:79-85]():

```python
for ind in strategy_instance._indicators:
    ind = np.atleast_2d(ind)
    for i, values in enumerate(ind):
        suffix = f'_{i}' if len(ind) > 1 else ''
        trades_df[f'Entry_{ind.name}{suffix}'] = values[trades_df['EntryBar'].values]
        trades_df[f'Exit_{ind.name}{suffix}'] = values[trades_df['ExitBar'].values]
```

### Annualized Metrics

Annualized return and volatility are computed using geometric mean compounding [backtesting/_stats.py:135-141](), which differs from simpler arithmetic approaches.

## JavaScript Integration

The plotting system includes custom JavaScript callbacks for enhanced interactivity:

**Autoscale Callback** [backtesting/_plotting.py:47-49]()

Loaded from `autoscale_cb.js`, this `_AUTOSCALE_JS_CALLBACK` dynamically adjusts y-axis ranges when zooming or panning.

**Date Formatter**

A `CustomJSTickFormatter` (or `FuncTickFormatter` for Bokeh < 3.0) is used to handle axis labels [backtesting/_plotting.py:35-38]().

**Sources:** [backtesting/_plotting.py:47-49](), [backtesting/_plotting.py:35-38]()

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/_stats.py](backtesting/_stats.py)
- [backtesting/test/__main__.py](backtesting/test/__main__.py)
- [backtesting/test/_test.py](backtesting/test/_test.py)

</details>



## Introduction

This page documents the performance metrics available in `backtesting.py`, explaining their purpose, calculation methodology, and internal implementation. Performance metrics are essential for evaluating trading strategy performance, comparing different strategies, and optimizing parameters.

The metrics are automatically calculated by the `backtesting.lib.compute_stats` function, which is invoked by the `Backtest.run()` method. These statistics are returned as a custom pandas `Series` object.

Sources: [backtesting/_stats.py:37-43](), [backtesting/lib.py:26]()

## Performance Metrics Overview

The metrics in `backtesting.py` are categorized into groups reflecting different aspects of trading performance:

```mermaid
graph TD
    PM["Performance Metrics (pd.Series)"] --> BM["Basic Metrics"]
    PM --> RM["Return Metrics"]
    PM --> RiskM["Risk Metrics"] 
    PM --> TM["Trade Metrics"]
    
    BM --> B1["Start/End Dates"]
    BM --> B2["Duration"]
    BM --> B3["Exposure Time [%]"]
    
    RM --> R1["Return [%]"]
    RM --> R2["Return (Ann.) [%]"]
    RM --> R3["CAGR [%]"]
    RM --> R4["Buy & Hold Return [%]"]
    
    RiskM --> Risk1["Drawdown Metrics"]
    RiskM --> Risk2["Volatility (Ann.) [%]"]
    RiskM --> Risk3["Risk-Adjusted Returns"]
    RiskM --> Risk4["CAPM Metrics"]
    
    Risk1 --> DD1["Max. Drawdown [%]"]
    Risk1 --> DD2["Avg. Drawdown [%]"]
    Risk1 --> DD3["Max./Avg. Drawdown Duration"]
    
    Risk3 --> RA1["Sharpe Ratio"]
    Risk3 --> RA2["Sortino Ratio"]
    Risk3 --> RA3["Calmar Ratio"]
    
    Risk4 --> CAPM1["Alpha / Beta"]
    
    TM --> T1["# Trades"]
    TM --> T2["Win Rate [%]"]
    TM --> T3["Profit Factor"]
    TM --> T4["Expectancy [%]"]
    TM --> T5["SQN / Kelly Criterion"]
```

Sources: [backtesting/_stats.py:101-181]()

## Computation Flow

The `compute_stats` function serves as the central orchestrator for performance calculation. It transforms raw trade and equity data into a structured report.

```mermaid
flowchart TD
    subgraph "Inputs"
        Trades["List[Trade]"]
        Equity["np.ndarray (Equity Curve)"]
        OHLC["pd.DataFrame (OHLC)"]
        Strategy["Strategy Instance"]
        RFR["risk_free_rate"]
    end
    
    subgraph "Internal Processing (backtesting/_stats.py)"
        ComputeStats["compute_stats()"]
        DD_Calc["compute_drawdown_duration_peaks()"]
        GMean["geometric_mean()"]
        
        ComputeStats --> DD_Calc
        ComputeStats --> GMean
    end
    
    subgraph "Data Entities"
        TradesDF["trades_df (pd.DataFrame)"]
        EquityDF["equity_df (pd.DataFrame)"]
    end
    
    Trades --> TradesDF
    Equity --> EquityDF
    TradesDF --> ComputeStats
    EquityDF --> ComputeStats
    OHLC --> ComputeStats
    Strategy --> ComputeStats
    
    ComputeStats --> Result["_Stats (pd.Series)"]
```

Sources: [backtesting/_stats.py:37-60](), [backtesting/_stats.py:14-35]()

## Basic Metrics

These metrics provide the temporal and scale context of the backtest.

| Metric | Code Implementation | Description |
|--------|---------------------|-------------|
| **Start / End** | `index[0]` / `index[-1]` | The start and end timestamps of the data. |
| **Duration** | `s.End - s.Start` | Total time elapsed. |
| **Exposure Time [%]** | `have_position.mean() * 100` | Percentage of bars where at least one trade was open. |
| **Equity Final [$]** | `equity[-1]` | The final account balance. |
| **Equity Peak [$]** | `equity.max()` | The highest account balance reached. |

Sources: [backtesting/_stats.py:101-111]()

## Return Metrics

`backtesting.py` uses geometric returns to account for compounding.

*   **Return [%]**: Calculated as `(equity[-1] - equity[0]) / equity[0] * 100`.
*   **Buy & Hold Return [%]**: Calculated from the first bar after strategy indicator warmup to the final close price.
*   **Annualized Return**: Derived from the geometric mean of daily returns (`gmean_day_return`) raised to the power of `annual_trading_days`.
*   **CAGR [%]**: Compound Annual Growth Rate, calculated using `time_in_years` derived from the duration.

Sources: [backtesting/_stats.py:114-118](), [backtesting/_stats.py:133-146]()

## Risk and Drawdown Metrics

### Drawdown Analysis
The framework calculates drawdowns using `compute_drawdown_duration_peaks`.

```python
dd = 1 - equity / np.maximum.accumulate(equity)
```

It tracks the percentage decline from the previous equity peak. The metrics include **Max. Drawdown [%]**, **Avg. Drawdown [%]**, and their respective durations.

Sources: [backtesting/_stats.py:14-27](), [backtesting/_stats.py:47-48]()

### Risk-Adjusted Returns
*   **Sharpe Ratio**: `(Annualized Return - Risk Free Rate) / Annualized Volatility`.
*   **Sortino Ratio**: Uses downside deviation (only returns < 0) instead of total volatility.
*   **Calmar Ratio**: `Annualized Return / abs(Max Drawdown)`.

Sources: [backtesting/_stats.py:150-155]()

### CAPM Metrics
**Alpha** and **Beta** are calculated by comparing the log returns of the strategy equity curve against the log returns of the underlying asset's price (`ohlc_data.Close`).

Sources: [backtesting/_stats.py:156-168]()

## Trade Metrics

Trade-specific statistics are derived from the `trades_df` which includes `PnL`, `ReturnPct`, and `Duration`.

| Metric | Calculation Logic |
|--------|-------------------|
| **Win Rate [%]** | `len(wins) / len(trades) * 100` |
| **Profit Factor** | `sum(gains) / abs(sum(losses))` |
| **Expectancy [%]** | `trades_df['ReturnPct'].mean()` |
| **SQN** | `sqrt(N) * mean(PnL) / std(PnL)` (System Quality Number) |
| **Kelly Criterion** | Derived from win rate and win/loss ratio. |

Sources: [backtesting/_stats.py:169-181]()

## Internal Data Flow: Indicator Integration

A unique feature of the `compute_stats` function is its ability to map trade entry/exit points back to indicator values if a `strategy_instance` is provided. This allows the `_trades` DataFrame to include columns for indicator values at the moment of entry and exit.

```python
if len(trades_df) and strategy_instance:
    for ind in strategy_instance._indicators:
        # Maps indicator values to EntryBar and ExitBar indices
        trades_df[f'Entry_{ind.name}'] = values[trades_df['EntryBar'].values]
        trades_df[f'Exit_{ind.name}'] = values[trades_df['ExitBar'].values]
```

Sources: [backtesting/_stats.py:79-86]()

## Accessing Metrics in Code

The result of `Backtest.run()` is a `_Stats` object, which is a subclass of `pd.Series`. It contains several hidden attributes prefixed with underscores for detailed analysis:

*   `stats['_equity_curve']`: A DataFrame with `Equity`, `DrawdownPct`, and `DrawdownDuration`.
*   `stats['_trades']`: A DataFrame containing all trade details (entry/exit prices, time, PnL, etc.).

Sources: [backtesting/_stats.py:50-54](), [backtesting/_stats.py:61-76](), [backtesting/_stats.py:183-187]()

## Summary Table of Key Code Entities

| Entity | File | Role |
|--------|------|------|
| `compute_stats` | `backtesting/_stats.py` | Primary entry point for metric calculation. |
| `_Stats` | `backtesting/_stats.py` | Custom Series class for pretty-printing results. |
| `geometric_mean` | `backtesting/_stats.py` | Helper for compounding return calculations. |
| `compute_drawdown_duration_peaks` | `backtesting/_stats.py` | Logic for identifying drawdown periods and peaks. |

Sources: [backtesting/_stats.py:14](), [backtesting/_stats.py:30](), [backtesting/_stats.py:37](), [backtesting/_stats.py:191]()

---

# Page: Plotting Functions

# Plotting Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/__init__.py](backtesting/__init__.py)
- [backtesting/_plotting.py](backtesting/_plotting.py)

</details>



This page documents the plotting capabilities in `backtesting.py`, which provide visualization tools for analyzing backtest results. The plotting system allows you to visualize price data, equity curves, trades, indicators, and optimization results through interactive charts. These visualization tools are crucial for understanding trading strategy performance and behavior.

For information about performance metrics calculation, see [Performance Metrics](#5.1). For visualization of optimization results, see [Heatmaps & Optimization Visualization](#5.3).

## Core Plotting Architecture

The plotting system in `backtesting.py` is built around the Bokeh visualization library, which provides interactive HTML-based plots. The architecture consists of two main components:

1. The `plot()` function in `_plotting.py` that creates the actual visualizations.
2. The `Backtest.plot()` method that serves as the main user interface.

### Data Flow and Component Logic

The following diagram illustrates how data flows from the backtest results into Bokeh-based interactive components.

**Plotting Data Flow Diagram**
```mermaid
flowchart TD
    subgraph "User Interface"
        BP["Backtest.plot()"]
    end
    
    subgraph "Plotting Engine (backtesting/_plotting.py)"
        PF["plot() function"]
        HM["plot_heatmaps() function"]
        RS["_maybe_resample_data()"]
        BP --> PF
        PF --> RS
    end
    
    subgraph "Plot Components"
        OHLC["OHLC Chart"]
        EQ["Equity/Return Plot"]
        VOL["Volume Chart"]
        DD["Drawdown Chart"]
        PL["Profit/Loss Markers"]
        IND["Indicator Plots"]
        TR["Trade Markers"]
        
        RS --> OHLC
        RS --> EQ
        PF --> VOL
        PF --> DD
        PF --> PL
        PF --> IND
        PF --> TR
    end
    
    subgraph "Bokeh Layer"
        FIG["bokeh.plotting.figure"]
        GRID["bokeh.layouts.gridplot"]
        OUT["HTML Output / Notebook"]
        
        PF --> FIG
        HM --> FIG
        FIG --> GRID
        GRID --> OUT
    end
```
Sources: [backtesting/_plotting.py:190-202](), [backtesting/backtesting.py:1625-1628](), [backtesting/_plotting.py:117-118]()

## The Backtest.plot() Method

The primary interface for users is the `Backtest.plot()` method [backtesting/backtesting.py:1625-1628](). This method acts as a wrapper that passes internal backtest state (results, data, indicators) to the standalone `plot()` function [backtesting/_plotting.py:190-202]().

### Available Parameters

The `plot()` method offers many parameters to customize the visualization [backtesting/backtesting.py:1625-1644]():

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `results` | `pd.Series` | `None` | Results Series from `Backtest.run()` |
| `filename` | `str` | `''` | Path to save the HTML plot |
| `plot_width` | `int` | `None` | Width of the plot in pixels |
| `plot_equity` | `bool` | `True` | Whether to plot equity curve |
| `plot_return` | `bool` | `False` | Whether to plot returns instead of equity |
| `plot_pl` | `bool` | `True` | Whether to plot profit/loss markers |
| `plot_volume` | `bool` | `True` | Whether to plot volume |
| `plot_drawdown` | `bool` | `False` | Whether to plot drawdown |
| `plot_trades` | `bool` | `True` | Whether to show trade markers |
| `smooth_equity` | `bool` | `False` | Whether to smooth equity curve between trades |
| `relative_equity` | `bool` | `True` | Whether to display equity as percentage |
| `superimpose` | `bool/str` | `True` | Whether to superimpose larger timeframe candles |
| `resample` | `bool/str` | `True` | Whether to resample data for better performance |
| `show_legend` | `bool` | `True` | Whether to show legend on charts |
| `open_browser` | `bool` | `True` | Whether to open browser with the plot |

Sources: [backtesting/backtesting.py:1625-1644](), [backtesting/_plotting.py:190-199]()

## Main Plot Components

The plotting system generates several visual layers, often arranged in a vertical stack using `gridplot` [backtesting/_plotting.py:688-701]().

**Visual Hierarchy Diagram**
```mermaid
flowchart TD
    subgraph "Visual Layout Stack"
        MAIN["gridplot Layout"]
        
        ABOVE["Upper Panels"]
        OHLC_P["OHLC Panel"]
        BELOW["Lower Panels"]
        
        MAIN --> ABOVE
        MAIN --> OHLC_P
        MAIN --> BELOW
        
        ABOVE --> EQ["Equity/Return Curve"]
        ABOVE --> DD["Drawdown Plot"]
        ABOVE --> PL["P/L Markers"]
        
        OHLC_P --> CANDLE["Candlesticks"]
        OHLC_P --> TRADE["Entry/Exit Glyphs"]
        OHLC_P --> O_IND["Overlay Indicators"]
        
        BELOW --> VOL["Volume Bars"]
        BELOW --> S_IND["Separate Indicators"]
    end
```
Sources: [backtesting/_plotting.py:254-256](), [backtesting/_plotting.py:414-415](), [backtesting/_plotting.py:428-430](), [backtesting/_plotting.py:507-510]()

### OHLC Chart and Trade Markers
The central component is the OHLC candlestick chart. 
- **Candlesticks:** Built using `vbar` and `segment` glyphs [backtesting/_plotting.py:512-514](). Bullish bars use `BULL_COLOR` (lime) and bearish use `BEAR_COLOR` (tomato) [backtesting/_plotting.py:16-19]().
- **Trade Markers:** If `plot_trades=True`, the system draws segments between entry and exit points [backtesting/_plotting.py:516-524]().

### Equity and Drawdown
- **Equity Curve:** Displays the `_equity_curve` data [backtesting/_plotting.py:324-325](). It can show the "Peak" equity using a horizontal span [backtesting/_plotting.py:346-348]().
- **Drawdown:** If enabled, it shades the area between the equity peak and current equity to visualize "underwater" periods [backtesting/_plotting.py:453-463]().

### Indicator Plotting
Indicators declared via `Strategy.I()` are stored as `_Indicator` objects [backtesting/_util.py:45]().
- **Overlay Indicators:** If an indicator is initialized with `overlay=True`, it is plotted directly on the price chart [backtesting/_plotting.py:526-530]().
- **Separate Indicators:** Indicators with `overlay=False` receive their own dedicated panel below the volume chart [backtesting/_plotting.py:596-600]().

Sources: [backtesting/_plotting.py:324-348](), [backtesting/_plotting.py:453-463](), [backtesting/_plotting.py:512-524](), [backtesting/_plotting.py:526-600]()

## Performance Optimization: Resampling

To maintain interactivity with large datasets, `backtesting.py` implements an automatic downsampling mechanism in `_maybe_resample_data()` [backtesting/_plotting.py:117-118]().

- **Threshold:** If the number of candles exceeds `_MAX_CANDLES` (default 10,000), resampling is triggered [backtesting/_plotting.py:113](), [backtesting/_plotting.py:121-122]().
- **Aggregation:** Price data uses `OHLCV_AGG`, equity uses `_EQUITY_AGG`, and trades use `TRADES_AGG` [backtesting/_plotting.py:144-145](), [backtesting/_plotting.py:162]().
- **Trade Grouping:** Trades are re-mapped to the nearest resampled bar using `_group_trades` [backtesting/_plotting.py:169-176]().

Sources: [backtesting/_plotting.py:113-187]()

## Heatmap Visualization

The `plot_heatmaps()` function provides a way to visualize the `heatmap` Series returned by `Backtest.optimize()` [backtesting/_plotting.py:713-715]().

- **Logic:** It takes a multi-indexed Series where levels represent parameters.
- **Aggregation:** If more than two parameters were optimized, it aggregates the others using the `agg` (e.g., 'mean') parameter [backtesting/_plotting.py:734-735]().
- **Layout:** It generates a grid of heatmaps for every combination of two parameters [backtesting/_plotting.py:756-758]().

Sources: [backtesting/_plotting.py:713-777]()

## Bokeh Integration and Output

The framework manages Bokeh's global state to ensure plots render correctly in different environments.

- **Environment Detection:** The variable `IS_JUPYTER_NOTEBOOK` is determined by checking environment variables like `JPY_PARENT_PID` [backtesting/_plotting.py:51-52]().
- **Output Control:** `set_bokeh_output(notebook=True/False)` allows manual override of the output target [backtesting/_plotting.py:63-70]().
- **Resetting State:** Before every plot, `_bokeh_reset()` is called to clear the current Bokeh state and configure the output file or notebook [backtesting/_plotting.py:79-87]().
- **Autoscale JavaScript:** A custom JS callback (`_AUTOSCALE_JS_CALLBACK`) is loaded from `autoscale_cb.js` to handle y-axis scaling during zooming [backtesting/_plotting.py:47-49]().

Sources: [backtesting/_plotting.py:47-91](), [backtesting/__init__.py:69]()

---

# Page: Heatmaps & Optimization Visualization

# Heatmaps & Optimization Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/_plotting.py](backtesting/_plotting.py)
- [backtesting/lib.py](backtesting/lib.py)
- [doc/examples/Parameter Heatmap & Optimization.ipynb](doc/examples/Parameter Heatmap & Optimization.ipynb)
- [doc/examples/Parameter Heatmap & Optimization.py](doc/examples/Parameter Heatmap & Optimization.py)

</details>



## Purpose and Scope

This document covers the visualization of optimization results using heatmaps in `backtesting.py`. Heatmaps provide a powerful way to visualize the relationship between strategy parameters and performance metrics, making it easier to identify optimal parameter combinations and avoid overfitted "peaks." This page focuses on the implementation and usage of `plot_heatmaps()` and the data flow from `Backtest.optimize()`.

For information about the optimization process itself, see [Strategy Optimization](#3.3).

## Overview of Heatmap Visualization

When optimizing a trading strategy, you typically have multiple parameters to tune. Visualizing how these parameters affect performance is crucial for understanding parameter sensitivity. `backtesting.py` provides a dedicated utility to project high-dimensional optimization results into a grid of 2D heatmaps.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        A["Strategy Parameters"]
        B["Performance Metric"]
    end

    subgraph "Code Entity Space"
        C["Backtest.optimize(..., return_heatmap=True)"]
        D["pd.Series (MultiIndex)"]
        E["plot_heatmaps()"]
        F["bokeh.layouts.gridplot"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
```
Sources: [backtesting/lib.py:118-124](), [backtesting/_plotting.py:713-718]()

## Generating Heatmaps from Optimization Results

To generate a heatmap, you must run an optimization with the `return_heatmap=True` parameter. This modifies the return value of `Backtest.optimize()` to include a `pandas.Series`.

### The Optimization Heatmap Data Structure

The returned heatmap is a `pd.Series` where:
- The **Index** is a `pd.MultiIndex`, where each level corresponds to a named parameter of the `Strategy`.
- The **Values** correspond to the maximization target (e.g., Sharpe Ratio, Win Rate, or Equity Final).

```python
stats, heatmap = backtest.optimize(
    n1=range(10, 110, 10),
    n2=range(20, 210, 20),
    maximize='Equity Final [$]',
    return_heatmap=True)
```
Sources: [doc/examples/Parameter Heatmap & Optimization.py:107-116](), [backtesting/lib.py:131-133]()

## Visualizing Heatmaps with `plot_heatmaps()`

The `plot_heatmaps()` function (aliased in `backtesting.lib` from `backtesting._plotting`) creates an interactive Bokeh visualization showing relationships between all pairs of parameters.

### Function Signature and Parameters

The function is defined as:
`def plot_heatmaps(heatmap: pd.Series, agg: Union[str, Callable] = 'max', *, ncols: int = 3, plot_width: int = 1200, filename: str = '', open_browser: bool = True)` [backtesting/lib.py:118-124]()

- `heatmap`: The `pd.Series` returned by `Backtest.optimize`.
- `agg`: The aggregation method used when projecting $N$-dimensional data ($N > 2$) onto a 2D plane. It accepts any argument `pandas` understands (e.g., `'mean'`, `'max'`, `'min'`). [backtesting/lib.py:135-138]()
- `ncols`: Number of columns in the resulting Bokeh grid. [backtesting/_plotting.py:714]()

### Implementation Logic

The function performs the following steps to transform raw optimization data into a visual grid:

```mermaid
flowchart TD
    START["plot_heatmaps(heatmap)"] --> VALIDATE["Check MultiIndex & 2+ Params"]
    VALIDATE --> COMBOS["itertools.combinations(params, 2)"]
    COMBOS --> LOOP["For each (p1, p2) pair:"]
    LOOP --> GROUP["heatmap.groupby([p1, p2]).agg(agg)"]
    GROUP --> UNSTACK["unstack() to Matrix"]
    UNSTACK --> BOKEH["Create bokeh.models.LinearColorMapper"]
    BOKEH --> FIG["Create bokeh.plotting.figure"]
    FIG --> GRID["Add to bokeh.layouts.gridplot"]
    GRID --> END["show() or save()"]
```
Sources: [backtesting/_plotting.py:713-776](), [backtesting/lib.py:147]()

## Custom Manual Visualizations

Users can manually manipulate the heatmap `Series` to create custom plots using `matplotlib` or `seaborn`. This usually involves grouping and unstacking the MultiIndex.

### Projection Example
To focus on two specific parameters (e.g., `n1` and `n2`):
```python
# Group by parameters and aggregate
hm = heatmap.groupby(['n1', 'n2']).mean().unstack()
# Reverse for correct visual orientation
hm = hm[::-1]
```
Sources: [doc/examples/Parameter Heatmap & Optimization.py:141-143]()

## Implementation Details in `_plotting.py`

The core logic resides in `backtesting._plotting.plot_heatmaps`. It utilizes several Bokeh components to build the interactive UI:

| Component | Role in Heatmap |
| :--- | :--- |
| `bokeh.models.LinearColorMapper` | Maps performance metric values to a color palette (Viridis/Inferno). | [backtesting/_plotting.py:743]() |
| `bokeh.models.HoverTool` | Displays the exact parameter values and metric result on mouse-over. | [backtesting/_plotting.py:756-760]() |
| `bokeh.layouts.gridplot` | Arranges multiple parameter-pair plots into a responsive grid. | [backtesting/_plotting.py:773]() |
| `bokeh.models.ColumnDataSource` | Efficiently stores the flattened heatmap data for Bokeh rendering. | [backtesting/_plotting.py:741]() |

### Data Flow for Multi-Parameter Optimization
When a strategy has 4 parameters (e.g., `n1`, `n2`, `n_enter`, `n_exit`), `plot_heatmaps` will generate $\binom{4}{2} = 6$ individual heatmaps to show all possible interactions. [backtesting/_plotting.py:726-728]()

```mermaid
classDiagram
    class HeatmapRenderer {
        +pd.Series heatmap
        +str agg_func
        +render_grid()
    }
    class ParameterPair {
        +str param_x
        +str param_y
        +project_data()
    }
    class BokehGrid {
        +list figures
        +int ncols
    }

    HeatmapRenderer --> ParameterPair : creates combinations
    ParameterPair --> BokehGrid : populates
```
Sources: [backtesting/_plotting.py:713-777](), [backtesting/lib.py:118-147]()

## Summary of Key File Interactions

- **`backtesting/backtesting.py`**: The `Backtest.optimize` method produces the raw `pd.Series` data.
- **`backtesting/lib.py`**: Provides the public API `plot_heatmaps` which acts as a wrapper for the plotting logic. [backtesting/lib.py:26](), [backtesting/lib.py:147]()
- **`backtesting/_plotting.py`**: Contains the heavy lifting for Bokeh integration, color mapping, and layout management. [backtesting/_plotting.py:713-777]()
- **`doc/examples/Parameter Heatmap & Optimization.py`**: Demonstrates the end-to-end workflow from optimization to visualization. [doc/examples/Parameter Heatmap & Optimization.py:107-178]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/_util.py](backtesting/_util.py)
- [backtesting/lib.py](backtesting/lib.py)

</details>



This page documents advanced capabilities in backtesting.py that extend beyond basic strategy backtesting. These features support sophisticated scenarios including fractional share trading, parallel execution across multiple instruments, multi-timeframe analysis, specialized strategy patterns, and performance optimization through shared memory.

For basic strategy development, see [Strategy Development](#3). For performance metrics and standard visualization, see [Visualization & Statistics](#5). For optimization techniques, see [Strategy Optimization](#3.3).

---

## Overview of Extension Architecture

The `backtesting.lib` module provides a collection of composable building blocks that extend the core framework. These extensions follow the open-closed principle: they extend functionality without modifying the core engine.

**Extension Module Structure**

```mermaid
graph TB
    subgraph "Core Framework"
        Strategy["Strategy<br/>(backtesting.py)"]
        Backtest["Backtest<br/>(backtesting.py)"]
    end
    
    subgraph "lib.py Extensions"
        SignalStrategy["SignalStrategy<br/>Signal-based trading"]
        TrailingStrategy["TrailingStrategy<br/>Trailing stop-loss"]
        FractionalBacktest["FractionalBacktest<br/>Fractional shares"]
        MultiBacktest["MultiBacktest<br/>Multi-dataset parallel"]
    end
    
    subgraph "Utility Functions"
        resample_apply["resample_apply()<br/>Multi-timeframe"]
        compute_stats["compute_stats()<br/>Custom metrics"]
        plot_heatmaps["plot_heatmaps()<br/>Optimization viz"]
        crossover["crossover()<br/>Signal detection"]
        barssince["barssince()<br/>Bar counting"]
        quantile["quantile()<br/>Distribution stats"]
        random_ohlc_data["random_ohlc_data()<br/>Test data gen"]
    end
    
    subgraph "Aggregation Dictionaries"
        OHLCV_AGG["OHLCV_AGG<br/>OHLC resampling"]
        TRADES_AGG["TRADES_AGG<br/>Trade resampling"]
        _EQUITY_AGG["_EQUITY_AGG<br/>Equity resampling"]
    end
    
    Strategy --> SignalStrategy
    Strategy --> TrailingStrategy
    Backtest --> FractionalBacktest
    Backtest --> MultiBacktest
    
    resample_apply -.->|"used in"| Strategy
    crossover -.->|"used in"| Strategy
    barssince -.->|"used in"| Strategy
    quantile -.->|"used in"| Strategy
    
    OHLCV_AGG -.->|"used by"| resample_apply
    TRADES_AGG -.->|"used by"| compute_stats
```

**Sources:** [backtesting/lib.py:1-32](), [backtesting/lib.py:375-507](), [backtesting/lib.py:509-560](), [backtesting/lib.py:568-636]()

---

## Specialized Strategy Classes

The `lib` module provides two composable strategy base classes that implement common trading patterns. These can be extended directly or used as reference implementations.

### SignalStrategy

`SignalStrategy` enables vectorized backtesting by operating on pre-computed entry/exit signals. This pattern simplifies strategy implementation by separating signal generation from execution logic.

**SignalStrategy Architecture**

```mermaid
graph LR
    subgraph "Strategy Development"
        UserInit["User Strategy.init()"]
        SignalGen["Generate Signals<br/>entry_size, exit_portion"]
        SetSignal["set_signal()<br/>Register signals"]
    end
    
    subgraph "SignalStrategy Base"
        StoredEntry["__entry_signal<br/>Entry indicator"]
        StoredExit["__exit_signal<br/>Exit indicator"]
        NextMethod["next()<br/>Execute on signals"]
    end
    
    subgraph "Execution"
        CheckExit["Check exit_portion[-1]"]
        ClosePositions["Close trades<br/>by portion"]
        CheckEntry["Check entry_size[-1]"]
        PlaceOrders["buy() or sell()"]
    end
    
    UserInit --> SignalGen
    SignalGen --> SetSignal
    SetSignal --> StoredEntry
    SetSignal --> StoredExit
    
    StoredEntry --> NextMethod
    StoredExit --> NextMethod
    
    NextMethod --> CheckExit
    CheckExit --> ClosePositions
    ClosePositions --> CheckEntry
    CheckEntry --> PlaceOrders
```

**Sources:** [backtesting/lib.py:375-445]()

**Key Methods:**

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `set_signal()` | `entry_size`, `exit_portion`, `plot` | Register entry/exit signal arrays |
| `next()` | None | Execute trades based on current signal values |

The `entry_size` parameter follows `Order.size` semantics: positive values indicate long entries, negative values indicate short entries. The `exit_portion` parameter specifies what fraction of the position to close (positive for long trades, negative for short).

**Usage Pattern:**

```python
class MySignalStrategy(SignalStrategy):
    def init(self):
        super().init()
        # Generate signals (vectorized computation)
        sma_fast = self.I(SMA, self.data.Close, 10)
        sma_slow = self.I(SMA, self.data.Close, 20)
        
        # Entry when fast > slow, size = 1.0 (full position)
        entry = np.where(sma_fast > sma_slow, 1.0, 0.0)
        # Exit when fast < slow, close 100% of position
        exit = np.where(sma_fast < sma_slow, 1.0, 0.0)
        
        self.set_signal(entry, exit)
```

**Sources:** [backtesting/lib.py:375-445]()

### TrailingStrategy

`TrailingStrategy` implements automatic trailing stop-loss based on Average True Range (ATR). This reduces boilerplate for strategies that use trailing stops.

**TrailingStrategy Components**

```mermaid
graph TB
    subgraph "Initialization"
        Init["init()"]
        SetATR["set_atr_periods(periods)<br/>Default: 100 bars"]
        ComputeATR["Compute ATR<br/>max(hi-lo, |prev_c-hi|, |prev_c-lo|)"]
        StoreATR["Store __atr array"]
    end
    
    subgraph "Configuration"
        SetTrailingSL["set_trailing_sl(n_atr)<br/>Default: 6.0"]
        SetTrailingPct["set_trailing_pct(pct)<br/>Convert % to ATR units"]
    end
    
    subgraph "Execution Per Bar"
        Next["next()"]
        IterateTrades["For each open trade"]
        UpdateSL["Update trade.sl<br/>price ± (atr * n_atr)"]
    end
    
    Init --> SetATR
    SetATR --> ComputeATR
    ComputeATR --> StoreATR
    
    SetTrailingSL --> Next
    SetTrailingPct --> SetTrailingSL
    
    Next --> IterateTrades
    IterateTrades --> UpdateSL
```

**Sources:** [backtesting/lib.py:447-507]()

**Key Methods:**

| Method | Parameters | Default | Purpose |
|--------|-----------|---------|---------|
| `set_atr_periods()` | `periods: int` | 100 | Set ATR lookback period |
| `set_trailing_sl()` | `n_atr: float` | 6.0 | Set stop distance as ATR multiple |
| `set_trailing_pct()` | `pct: float` | 0.05 | Set stop distance as percentage |
| `next()` | None | - | Update trailing stops for all trades |

The stop-loss is automatically adjusted on every bar to trail the current price. For long positions, `trade.sl = max(trade.sl, close - atr * n_atr)`. For short positions, `trade.sl = min(trade.sl, close + atr * n_atr)`.

**Sources:** [backtesting/lib.py:447-507]()

---

## Fractional Trading Support

`FractionalBacktest` enables backtesting strategies that trade fractional shares (e.g., cryptocurrency trading where fractional units are common). For details, see [Fractional Trading](#6.3).

### FractionalBacktest Implementation

The implementation works by transforming data into fractional units, running the backtest, then transforming results back to original units:

**Fractional Trading Data Flow**

```mermaid
graph LR
    subgraph "Input Data"
        OrigData["Original OHLC<br/>data: DataFrame"]
    end
    
    subgraph "FractionalBacktest.__init__"
        CopyData["Shallow copy data"]
        TransformPrices["prices *= fractional_unit<br/>Open, High, Low, Close"]
        TransformVolume["volume /= fractional_unit"]
        StoreUnit["Store _fractional_unit"]
        InitSuper["Call Backtest.__init__()"]
    end
    
    subgraph "FractionalBacktest.run"
        PatchData["Patch self._data"]
        RunSuper["Call Backtest.run()"]
        TransformTrades["Transform trades back<br/>Size *= unit<br/>Prices /= unit"]
        TransformIndicators["Transform overlay indicators<br/>values /= unit"]
        ReturnResult["Return results"]
    end
    
    OrigData --> CopyData
    CopyData --> TransformPrices
    TransformPrices --> TransformVolume
    TransformVolume --> StoreUnit
    StoreUnit --> InitSuper
    
    InitSuper --> PatchData
    PatchData --> RunSuper
    RunSuper --> TransformTrades
    TransformTrades --> TransformIndicators
    TransformIndicators --> ReturnResult
```

**Sources:** [backtesting/lib.py:509-560]()

**Transformation Details:**

| Component | Transformation | Purpose |
|-----------|---------------|---------|
| Price columns (OHLC) | `price * fractional_unit` | Scale to smallest tradeable unit |
| Volume | `volume / fractional_unit` | Adjust volume proportionally |
| Trade sizes | `size * fractional_unit` (on output) | Convert back to original units |
| Trade prices | `price / fractional_unit` (on output) | Convert back to original units |
| Overlay indicators | `value / fractional_unit` (on output) | Convert price indicators back |

**Sources:** [backtesting/lib.py:509-560]()

---

## Parallel Backtesting with MultiBacktest

`MultiBacktest` runs a strategy across multiple instruments in parallel, enabling efficient comparative analysis and portfolio-level backtesting. For details, see [Parallel Backtesting](#6.2).

### MultiBacktest Architecture

**Parallel Execution Flow**

```mermaid
graph TB
    subgraph "Initialization"
        DFList["df_list: List[DataFrame]"]
        StrategyClass["strategy_cls: Type[Strategy]"]
        BTKwargs["**bt_kwargs<br/>Backtest parameters"]
        Init["MultiBacktest.__init__()"]
    end
    
    subgraph "run() Method"
        StartPool["Pool() context"]
        StartSMM["SharedMemoryManager()"]
        ConvertToSHM["df2shm() each DataFrame"]
        BatchData["_batch() into chunks"]
        MapTasks["pool.imap(_mp_task_run)"]
        CollectResults["Collect results with _tqdm"]
        TransposeDF["pd.DataFrame().transpose()"]
    end
    
    subgraph "Worker Process: _mp_task_run"
        ReceiveSHM["Receive SharedMemory refs"]
        ConvertDF["shm2df() to DataFrame"]
        RunBacktest["Backtest(df, strategy).run()"]
        FilterStats["Filter stats (^[^_])"]
        CloseMemory["Close SharedMemory"]
        ReturnStats["Return stats list"]
    end
    
    subgraph "optimize() Method"
        LoopDatasets["For each DataFrame"]
        CreateBT["Backtest(df, strategy)"]
        OptimizeBT["bt.optimize(return_heatmap=True)"]
        CollectHeatmaps["Collect heatmaps"]
        CombineDF["pd.DataFrame(heatmaps)"]
    end
    
    DFList --> Init
    StrategyClass --> Init
    BTKwargs --> Init
    
    Init --> StartPool
    StartPool --> StartSMM
    StartSMM --> ConvertToSHM
    ConvertToSHM --> BatchData
    BatchData --> MapTasks
    MapTasks --> ReceiveSHM
    
    ReceiveSHM --> ConvertDF
    ConvertDF --> RunBacktest
    RunBacktest --> FilterStats
    FilterStats --> CloseMemory
    CloseMemory --> ReturnStats
    
    ReturnStats --> CollectResults
    CollectResults --> TransposeDF
    
    Init --> LoopDatasets
    LoopDatasets --> CreateBT
    CreateBT --> OptimizeBT
    OptimizeBT --> CollectHeatmaps
    CollectHeatmaps --> CombineDF
```

**Sources:** [backtesting/lib.py:568-636](), [backtesting/_util.py:273-338]()

**Key Methods:**

| Method | Returns | Purpose |
|--------|---------|---------|
| `__init__(df_list, strategy_cls, **kwargs)` | None | Initialize with list of DataFrames and strategy |
| `run(**kwargs)` | `pd.DataFrame` | Run strategy on all datasets in parallel |
| `optimize(**kwargs)` | `pd.DataFrame` | Optimize strategy on all datasets (sequential) |

**Sources:** [backtesting/lib.py:568-636]()

---

## Shared Memory for Performance Optimization

`SharedMemoryManager` provides efficient inter-process data sharing for parallel backtesting operations. This is critical for `MultiBacktest` performance when processing large datasets. For details, see [Shared Memory & Inter-Process Communication](#6.4).

### SharedMemoryManager Implementation

**Shared Memory Lifecycle**

```mermaid
graph TB
    subgraph "Manager Context"
        Create["SharedMemoryManager()"]
        Enter["__enter__()"]
    end
    
    subgraph "DataFrame to SharedMemory"
        DF["pd.DataFrame"]
        DF2SHM["df2shm(df)"]
        ExtractColumns["For each column + index"]
        Arr2SHM["arr2shm(values)"]
        CreateSHM["SharedMemory(size=bytes, create=True)"]
        CopyToBuffer["Copy array to shm.buf"]
        StoreMetadata["Return (name, shape, dtype)"]
    end
    
    subgraph "SharedMemory to DataFrame"
        Metadata["(col, name, shape, dtype) tuples"]
        SHM2DF["shm2df(metadata)"]
        OpenSHM["SharedMemory(name, create=False, track=False)"]
        CreateArray["np.ndarray(shape, dtype, buffer=shm.buf)"]
        SetReadOnly["arr.setflags(write=False)"]
        BuildDF["pd.DataFrame from arrays"]
        SetIndex["Set __bt_index as index"]
    end
    
    subgraph "Cleanup"
        Exit["__exit__()"]
        CloseSHM["shm.close()"]
        UnlinkSHM["shm.unlink() if create=True"]
    end
    
    Create --> Enter
    DF --> DF2SHM
    DF2SHM --> ExtractColumns
    ExtractColumns --> Arr2SHM
    Arr2SHM --> CreateSHM
    CreateSHM --> CopyToBuffer
    CopyToBuffer --> StoreMetadata
    
    Metadata --> SHM2DF
    SHM2DF --> OpenSHM
    OpenSHM --> CreateArray
    CreateArray --> SetReadOnly
    SetReadOnly --> BuildDF
    BuildDF --> SetIndex
    
    Enter --> Exit
    Exit --> CloseSHM
    CloseSHM --> UnlinkSHM
```

**Sources:** [backtesting/_util.py:273-338]()

**Performance Benefits:**

- **Zero-copy**: Child processes access data via memory mapping, not serialization.
- **Scalability**: Enables processing of datasets larger than available RAM per process.
- **Efficiency**: Eliminates pickling overhead for large DataFrames.

**Sources:** [backtesting/_util.py:273-338](), [backtesting/lib.py:591-617]()

---

## Trading with Machine Learning

Machine learning models can be integrated into `Strategy` classes by training models in `init()` or using pre-trained models to generate signals in `next()`. For details, see [Trading with Machine Learning](#6.1).

---

## Multi-Timeframe Analysis

The `resample_apply()` function enables applying indicators on higher timeframes while maintaining the original data frequency.

### resample_apply() Workflow

**Multi-Timeframe Processing**

```mermaid
graph TB
    subgraph "Input Parameters"
        Rule["rule: str<br/>e.g., 'D', '4H', 'W'"]
        Func["func: Callable<br/>Indicator function"]
        Series["series: pd.Series/DataFrame/_Array"]
        Agg["agg: str/dict<br/>Aggregation method"]
    end
    
    subgraph "Series Conversion"
        CheckType["Check series type"]
        ConvertArray["_Array → pd.Series via .s"]
        KeepPandas["Keep pd.Series/DataFrame"]
    end
    
    subgraph "Aggregation Setup"
        CheckAgg{"agg provided?"}
        UseDefault["Use OHLCV_AGG[name] or 'last'"]
        UseProvided["Use provided agg"]
        DFAgg["For DataFrame: agg per column"]
    end
    
    subgraph "Resampling"
        Resample["series.resample(rule, label='right')"]
        ApplyAgg["Apply agg function"]
        DropNA["dropna()"]
        SetName["name = 'series[rule]'"]
    end
    
    subgraph "Strategy.I Detection"
        CheckFrame["Inspect call stack (3 levels)"]
        FindStrategy{"Called from Strategy.init?"}
        GetStrategyI["Extract Strategy.I wrapper"]
        UsePassthrough["Use passthrough wrapper"]
    end
    
    subgraph "Function Application"
        WrapFunc["Create wrap_func"]
        ApplyFunc["func(resampled, *args, **kwargs)"]
        ConvertResult["Convert result to Series/DataFrame"]
        Reindex["Reindex to original index with ffill"]
    end
    
    subgraph "Output"
        CallStrategyI["strategy.I(wrap_func, resampled, ...)"]
        ReturnArray["Return _Array indicator"]
    end
    
    Rule --> Resample
    Func --> ApplyFunc
    Series --> CheckType
    Agg --> CheckAgg
    
    CheckType --> ConvertArray
    CheckType --> KeepPandas
    ConvertArray --> Resample
    KeepPandas --> Resample
    
    CheckAgg -->|No| UseDefault
    CheckAgg -->|Yes| UseProvided
    UseDefault --> ApplyAgg
    UseProvided --> ApplyAgg
    UseDefault --> DFAgg
    
    Resample --> ApplyAgg
    ApplyAgg --> DropNA
    DropNA --> SetName
    
    SetName --> CheckFrame
    CheckFrame --> FindStrategy
    FindStrategy -->|Yes| GetStrategyI
    FindStrategy -->|No| UsePassthrough
    
    GetStrategyI --> WrapFunc
    UsePassthrough --> WrapFunc
    
    WrapFunc --> ApplyFunc
    ApplyFunc --> ConvertResult
    ConvertResult --> Reindex
    
    Reindex --> CallStrategyI
    CallStrategyI --> ReturnArray
```

**Sources:** [backtesting/lib.py:207-336]()

**Key Features:**

1. **Automatic reindexing**: Results are forward-filled to match original data frequency.
2. **Strategy.I integration**: Automatically wraps result if called from `Strategy.init()`.
3. **Right-label alignment**: Uses `label='right'` to avoid look-ahead bias.

**Sources:** [backtesting/lib.py:207-336](), [backtesting/lib.py:34-70]()

---

## Helper Utilities

The `lib` module provides several utility functions for common trading logic patterns.

### Signal Detection Functions

**Signal Detection Utilities**

```mermaid
graph LR
    subgraph "crossover(s1, s2)"
        CO_Check["Check s1[-2] < s2[-2]<br/>AND s1[-1] > s2[-1]"]
        CO_Return["Return True if crossed above"]
    end
    
    subgraph "cross(s1, s2)"
        C_CheckOver["crossover(s1, s2)"]
        C_CheckUnder["crossover(s2, s1)"]
        C_Or["Return True if either"]
    end
    
    subgraph "barssince(condition)"
        BS_Reverse["Reverse condition array"]
        BS_Compress["compress(range, reversed)"]
        BS_Next["next() → first True index"]
        BS_Default["Return default if none"]
    end
    
    CO_Check --> CO_Return
    C_CheckOver --> C_Or
    C_CheckUnder --> C_Or
    BS_Reverse --> BS_Compress
    BS_Compress --> BS_Next
    BS_Next --> BS_Default
```

**Sources:** [backtesting/lib.py:73-116]()

| Function | Parameters | Returns | Purpose |
|----------|-----------|---------|---------|
| `crossover(s1, s2)` | Two series | `bool` | True if `s1` crossed above `s2` on last bar |
| `cross(s1, s2)` | Two series | `bool` | True if series crossed (above or below) |
| `barssince(condition, default)` | Boolean sequence | `int` | Bars since condition was last True |
| `quantile(series, q)` | Series, optional quantile | `float` | Quantile value or rank of last element |

**Sources:** [backtesting/lib.py:73-172]()

### Custom Statistics Computation

The `compute_stats()` function enables recomputing performance metrics for trade subsets or with custom parameters.

**Recompute Statistics Workflow**

```mermaid
graph LR
    subgraph "Input"
        Stats["Original stats: pd.Series"]
        Data["OHLC data: pd.DataFrame"]
        Trades["Trade subset: pd.DataFrame"]
        RFR["risk_free_rate: float"]
    end
    
    subgraph "Processing"
        ExtractEquity["Extract equity curve"]
        FilterTrades["Use trades subset or all"]
        RecalcEquity["Recalculate equity if trades filtered"]
        CallCompute["_compute_stats()"]
    end
    
    subgraph "Output"
        NewStats["Recomputed pd.Series"]
    end
    
    Stats --> ExtractEquity
    Data --> CallCompute
    Trades --> FilterTrades
    RFR --> CallCompute
    
    ExtractEquity --> RecalcEquity
    FilterTrades --> RecalcEquity
    RecalcEquity --> CallCompute
    CallCompute --> NewStats
```

**Sources:** [backtesting/lib.py:174-205]()

---

### Test Data Generation

The `random_ohlc_data()` generator creates synthetic OHLC data with similar statistical properties to input data, useful for Monte Carlo simulations and robustness testing.

**Random Data Generation Process**

```mermaid
graph TB
    subgraph "Input"
        ExampleData["example_data: DataFrame"]
        Frac["frac: float (sampling rate)"]
        RandomState["random_state: int"]
    end
    
    subgraph "Generator Loop"
        Shuffle1["shuffle(example_data)"]
        ResetIndex["Reset to original index"]
        CalcPadding["padding = Close - Open.shift(-1)"]
        ShuffleGaps["shuffle(Open.shift(-1) - Close)"]
        CalcDeltas["deltas = (padding + gaps).cumsum()"]
        AdjustOHLC["Add deltas to all OHLC columns"]
        Yield["Yield transformed DataFrame"]
    end
    
    subgraph "Output"
        SyntheticData["Synthetic OHLC<br/>Similar statistics<br/>Different sequence"]
    end
    
    ExampleData --> Shuffle1
    Frac --> Shuffle1
    RandomState --> Shuffle1
    
    Shuffle1 --> ResetIndex
    ResetIndex --> CalcPadding
    CalcPadding --> ShuffleGaps
    ShuffleGaps --> CalcDeltas
    CalcDeltas --> AdjustOHLC
    AdjustOHLC --> Yield
    Yield --> SyntheticData
    SyntheticData --> Shuffle1
```

**Sources:** [backtesting/lib.py:338-373]()

---

## Performance Considerations

| Feature | Memory Impact | CPU Impact | Use Case |
|---------|--------------|------------|----------|
| `SignalStrategy` | Low | Low | Pre-computed signals, vectorized logic |
| `TrailingStrategy` | Low | Low | Automatic stop-loss management |
| `FractionalBacktest` | Low | Low | Cryptocurrency, fractional shares |
| `MultiBacktest` | High (shared mem) | High (parallel) | Portfolio analysis, multi-instrument |
| `resample_apply()` | Medium | Medium | Multi-timeframe indicators |
| `SharedMemoryManager` | High (shared) | Low overhead | Efficient parallel data sharing |

**Sources:** [backtesting/lib.py:568-636](), [backtesting/_util.py:68-73](), [backtesting/_util.py:273-338]()

---

# Page: Trading with Machine Learning

# Trading with Machine Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/lib.py](backtesting/lib.py)
- [doc/examples/Trading with Machine Learning.ipynb](doc/examples/Trading with Machine Learning.ipynb)
- [doc/examples/Trading with Machine Learning.py](doc/examples/Trading with Machine Learning.py)

</details>



## Purpose and Scope

This page provides a technical guide for integrating machine learning (ML) models into trading strategies using the `backtesting.py` framework. It details the implementation of feature engineering, model training (both vectorized and iterative), and prediction-based decision logic. The framework's architecture allows for seamless integration with popular ML libraries such as `scikit-learn`, `TensorFlow`, or `PyTorch` by leveraging the `Strategy` class lifecycle and optimized data access layers.

For a general introduction to strategy development, see [Strategy Class](#2.2). For performance evaluation of ML-driven strategies, see [Performance Metrics](#5.1).

---

## Architecture and Data Flow

The integration of ML models relies on the interaction between the `Strategy` lifecycle methods and the underlying data structures. ML models typically consume features derived from `self.data` and produce signals that drive `self.buy()` or `self.sell()` calls.

### System-to-Code Mapping

The following diagram bridges the conceptual ML pipeline with the specific code entities in `backtesting.py`.

```mermaid
graph TB
    subgraph "Data Layer"
        Data["_Data Object<br/>backtesting/backtesting.py:1050"]
        OHLC["OHLCV Columns<br/>backtesting/lib.py:34"]
        CustomCols["X_Features<br/>doc/examples/Trading with Machine Learning.py:98"]
    end

    subgraph "Feature Engineering"
        I_Method["Strategy.I()<br/>backtesting/backtesting.py:513"]
        Resample["resample_apply()<br/>backtesting/lib.py:207"]
        Indicators["Technical Indicators<br/>backtesting/test.py:32"]
    end

    subgraph "Model Lifecycle"
        S_Init["Strategy.init()<br/>backtesting/backtesting.py:318"]
        S_Next["Strategy.next()<br/>backtesting/backtesting.py:403"]
        ML_Model["KNeighborsClassifier<br/>doc/examples/Trading with Machine Learning.py:134"]
    end

    Data --> I_Method
    OHLC --> Resample
    Resample --> I_Method
    CustomCols --> S_Init
    I_Method --> S_Init
    S_Init -->|"Train Model"| ML_Model
    ML_Model -->|"Predict"| S_Next
    S_Next -->|"Execute"| Broker["_Broker<br/>backtesting/backtesting.py:1369"]
```

**Sources:** [backtesting/backtesting.py:318-512](), [backtesting/backtesting.py:1050-1068](), [backtesting/lib.py:34-45](), [backtesting/lib.py:207-220](), [doc/examples/Trading with Machine Learning.py:98-100](), [doc/examples/Trading with Machine Learning.py:134-142]()

---

## Implementation Strategies

There are two primary patterns for implementing ML in `backtesting.py`: training once in `init()` (vectorized) or retraining dynamically in `next()` (walk-forward).

### 1. Vectorized Pre-training (Single-fit)
In this approach, the model is trained once during `Strategy.init()`. This is efficient but requires careful handling to avoid look-ahead bias if the training set includes data from the "future" relative to the backtest's current bar.

**Implementation Details:**
- **Data Preparation**: Use `self.data.df` to extract the full dataset as a pandas DataFrame for training [doc/examples/Trading with Machine Learning.py:172]().
- **Feature Matrix**: Construct a design matrix $X$ using price-derived features (e.g., SMA, Bollinger Bands) [doc/examples/Trading with Machine Learning.py:45-84]().
- **Target Variable**: Define $y$ based on future returns (e.g., `pct_change(48).shift(-48)`) [doc/examples/Trading with Machine Learning.py:105]().

```mermaid
sequenceDiagram
    participant BT as Backtest
    participant S as Strategy.init()
    participant ML as ML Model (e.g. kNN)
    
    BT->>S: Calls init()
    S->>S: Access self.data.df[:N_TRAIN]
    S->>ML: model.fit(X_train, y_train)
    S->>S: Register self.I(forecast_func)
    Note over S: Predictions pre-calculated or wrapped
```

**Sources:** [doc/examples/Trading with Machine Learning.py:164-181](), [backtesting/backtesting.py:318-399]()

### 2. Walk-forward / Dynamic Prediction
In the `Strategy.next()` method, the model uses the latest available data point (`self.data[-1]`) to generate a real-time forecast.

**Implementation Details:**
- **In-sample Protection**: Implement a check to skip the training period (e.g., `if len(self.data) < N_TRAIN: return`) [doc/examples/Trading with Machine Learning.py:184-185]().
- **Incremental Features**: Extract only the latest row for prediction: `X = get_X(self.data.df.iloc[-1:])` [doc/examples/Trading with Machine Learning.py:192]().
- **Signal Logic**: Map model output (e.g., 1, 0, -1) to trading actions like `self.buy()` or `self.position.close()` [doc/examples/Trading with Machine Learning.py:195-201]().

**Sources:** [doc/examples/Trading with Machine Learning.py:182-201](), [backtesting/backtesting.py:403-512]()

---

## Feature Engineering and Data Handling

The framework provides specific utilities to prepare data for ML models.

### Multi-Timeframe Features
Using `resample_apply()` allows strategies to incorporate features from higher timeframes (e.g., weekly trends) into lower timeframe models (e.g., hourly execution). This function ensures that resampled data is properly aligned and forward-filled to prevent look-ahead bias [backtesting/lib.py:207-220]().

### Feature Design Matrix ($X$)
Commonly used features in ML strategies include:
- **Price-derived**: Relative difference between price and SMAs [doc/examples/Trading with Machine Learning.py:64-67]().
- **Momentum**: Percent change over specific periods [doc/examples/Trading with Machine Learning.py:74]().
- **Volatility**: Bollinger Band width or distance from bands [doc/examples/Trading with Machine Learning.py:75-77]().
- **Temporal**: Day of week or hour of day extracted from `data.index` [doc/examples/Trading with Machine Learning.py:81-82]().

### Data Access Performance
For high-performance feature calculation, use the internal `_Array` structures which provide fast access to underlying NumPy arrays [backtesting/_util.py:144-146](). Accessing `self.data.Close` returns an `_Array` that behaves like a NumPy array but is optimized for the backtesting loop [backtesting/backtesting.py:1050-1068]().

| Code Entity | Purpose | Source |
| :--- | :--- | :--- |
| `self.data.df` | Access full history as Pandas DataFrame | [backtesting/backtesting.py:1062]() |
| `self.I()` | Wrap ML predictions as visual indicators | [backtesting/backtesting.py:513]() |
| `OHLCV_AGG` | Rules for resampling data for features | [backtesting/lib.py:34]() |
| `barssince()` | Compute time-based features (e.g., bars since last signal) | [backtesting/lib.py:73]() |

**Sources:** [backtesting/backtesting.py:1050-1068](), [backtesting/lib.py:34-45](), [backtesting/lib.py:73-81](), [backtesting/lib.py:207-220](), [backtesting/_util.py:144-150]()

---

## Avoiding Look-ahead Bias

A critical risk in ML trading is "leakage" where the model trains on data that includes the target variable from the future.

```mermaid
graph LR
    subgraph "The 'Future' Leakage"
        T_0["Current Bar (t)"]
        T_Target["Target Bar (t + 48)"]
        Shift["y.shift(-48)"]
    end

    subgraph "Safe Implementation"
        TrainData["data.iloc[:N_TRAIN]"]
        TestData["data.iloc[N_TRAIN:]"]
        Split["Strict Index Splitting"]
    end

    Shift -.->|"CAUTION"| TrainData
    Split --> TrainData
    Split --> TestData
```

To prevent this:
1. **Shift Targets**: When creating the dependent variable $y$, always use `.shift(-n)` and then truncate the last $n$ rows of the design matrix $X$ [doc/examples/Trading with Machine Learning.py:105-119]().
2. **Clean NaNs**: Use `get_clean_Xy` patterns to remove rows where the future target is unknown [doc/examples/Trading with Machine Learning.py:112-119]().
3. **Training Cutoff**: Define a hard `N_TRAIN` boundary. Ensure `Strategy.next()` only begins execution after `len(self.data) > N_TRAIN` [doc/examples/Trading with Machine Learning.py:184-185]().

**Sources:** [doc/examples/Trading with Machine Learning.py:103-119](), [doc/examples/Trading with Machine Learning.py:161-185]()

---

# Page: Parallel Backtesting

# Parallel Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/__init__.py](backtesting/__init__.py)
- [backtesting/_util.py](backtesting/_util.py)
- [backtesting/lib.py](backtesting/lib.py)

</details>



## Purpose and Scope

This document covers the parallel backtesting capabilities in `backtesting.py`, focusing on the `MultiBacktest` class. This feature enables running the same trading strategy across multiple instruments simultaneously, leveraging multiprocessing for improved performance. For information about regular single-instrument backtesting, see [Backtest Class](#2.1). For the underlying shared memory mechanisms, see [Shared Memory & Inter-Process Communication](#6.4).

## Overview of Parallel Backtesting

The `MultiBacktest` class provides a way to run backtests on multiple data series (different instruments, timeframes, etc.) in parallel. It wraps the core `Backtest` class [backtesting/backtesting.py:829-830]() to distribute work across multiple CPU cores, significantly improving performance when validating strategies across many instruments.

### Architecture

The following diagram illustrates how `MultiBacktest` orchestrates parallel backtesting across multiple processes:

```mermaid
graph TD
    subgraph "User_Space"
        UserStrategy["Strategy Class"]
        DataList["List of pd.DataFrames"]
    end
    
    subgraph "lib.MultiBacktest"
        MB["MultiBacktest Class"]
        SMM["SharedMemoryManager"]
    end

    subgraph "Execution_Control"
        Pool["backtesting.Pool"]
        Batcher["_batch utility"]
    end
    
    subgraph "Worker_Processes"
        W1["_mp_task_run (Process 1)"]
        W2["_mp_task_run (Process 2)"]
    end
    
    subgraph "Core_Engine"
        BT1["Backtest Instance 1"]
        BT2["Backtest Instance 2"]
    end
    
    UserStrategy --> MB
    DataList --> MB
    MB --> SMM
    MB --> Batcher
    Batcher --> Pool
    
    Pool --> W1
    Pool --> W2
    
    SMM -.->|"Shared Memory Access"| W1
    SMM -.->|"Shared Memory Access"| W2
    
    W1 --> BT1
    W2 --> BT2
    
    BT1 --> Results["Consolidated pd.DataFrame"]
    BT2 --> Results
```

Sources: [backtesting/lib.py:566-635](), [backtesting/_util.py:68-72](), [backtesting/_util.py:273-337](), [backtesting/__init__.py:75-95]()

## MultiBacktest Class

The `MultiBacktest` class is defined in the `backtesting.lib` module [backtesting/lib.py:566]() and serves as a wrapper for running backtests across multiple instruments in parallel.

### Constructor

```python
MultiBacktest(df_list, strategy_cls, **kwargs)
```

Parameters:
- `df_list`: Sequence of `pd.DataFrame` objects, each representing a different instrument's OHLCV data [backtesting/lib.py:579]().
- `strategy_cls`: The `Strategy` class to backtest [backtesting/lib.py:580]().
- `**kwargs`: Additional arguments passed to the `Backtest` constructor for each instrument [backtesting/lib.py:582]().

Sources: [backtesting/lib.py:566-582]()

### Core Methods

#### run()

The `run()` method executes the strategy on all instruments in parallel and returns a `pd.DataFrame` containing performance statistics for each instrument [backtesting/lib.py:584-602]().

- It uses `SharedMemoryManager` to store dataframes efficiently [backtesting/lib.py:590-593]().
- It utilizes `backtesting.Pool` for process management [backtesting/lib.py:595-598]().
- It aggregates results into a single DataFrame where columns represent individual instruments [backtesting/lib.py:602]().

Sources: [backtesting/lib.py:584-602](), [backtesting/__init__.py:75-95]()

#### optimize()

The `optimize()` method performs parameter optimization across all instruments [backtesting/lib.py:616-633](). It returns a DataFrame of heatmaps for each instrument.

Sources: [backtesting/lib.py:616-633]()

## Implementation Details

### Data Flow and Multiprocessing

The system avoids the overhead of pickling large DataFrames by using shared memory.

```mermaid
sequenceDiagram
    participant MB as "lib.MultiBacktest"
    participant SMM as "_util.SharedMemoryManager"
    participant Pool as "backtesting.Pool"
    participant Worker as "lib._mp_task_run"
    participant BT as "backtesting.Backtest"
    
    MB->>SMM: df2shm(df_list)
    SMM-->>MB: shm_refs
    
    MB->>Pool: map(_mp_task_run, batched_shm_refs)
    
    Pool->>Worker: execute(batch)
    
    loop For each ref in batch
        Worker->>SMM: shm2df(ref)
        SMM-->>Worker: pd.DataFrame
        Worker->>BT: init(df, strategy)
        Worker->>BT: run()
        BT-->>Worker: stats
    end
    
    Worker-->>Pool: List[stats]
    Pool-->>MB: List[List[stats]]
    MB->>MB: pd.concat(results)
```

Sources: [backtesting/lib.py:584-602](), [backtesting/lib.py:605-614](), [backtesting/_util.py:273-337]()

### Shared Memory Manager

`MultiBacktest` uses `SharedMemoryManager` (from `_util.py`) to share data between processes without copying [backtesting/lib.py:590](). 
1. `smm.df2shm(df)` creates a shared memory segment for the DataFrame [backtesting/_util.py:284-307]().
2. The reference is passed to workers.
3. Workers call `smm.shm2df(ref)` to reconstruct the DataFrame [backtesting/_util.py:309-326]().

Sources: [backtesting/_util.py:273-337](), [backtesting/lib.py:590-593]()

### Task Batching

To optimize parallel execution and minimize inter-process communication overhead, `MultiBacktest` batches tasks using the `_batch` utility [backtesting/lib.py:595](). 

The batch size is determined by the number of CPU cores:
`n = np.clip(int(len(seq) // (os.cpu_count() or 1)), 1, 300)` [backtesting/_util.py:70]().

Sources: [backtesting/_util.py:68-72](), [backtesting/lib.py:595-596]()

### The backtesting.Pool

The framework provides a custom `Pool` function in `__init__.py` that handles platform-specific multiprocessing quirks [backtesting/__init__.py:75-95]().
- On Linux, it attempts to use the `'fork'` start method for better performance [backtesting/__init__.py:79-80]().
- On Windows (or where `'spawn'` is used), it defaults to a thread-based pool (`multiprocessing.dummy.Pool`) unless the user explicitly configures it, to avoid common pickling and entry-point issues [backtesting/__init__.py:81-93]().

Sources: [backtesting/__init__.py:75-95]()

## Key Components Reference

| Code Entity | Location | Role |
|:---|:---|:---|
| `MultiBacktest` | [backtesting/lib.py:566]() | High-level API for multi-instrument backtesting. |
| `_mp_task_run` | [backtesting/lib.py:605]() | Static worker function that executes backtests in sub-processes. |
| `SharedMemoryManager` | [backtesting/_util.py:273]() | Low-level utility for zero-copy data sharing. |
| `Pool` | [backtesting/__init__.py:75]() | Factory function for process/thread pools. |
| `_batch` | [backtesting/_util.py:68]() | Divides the instrument list into chunks for workers. |

Sources: [backtesting/lib.py:566-635](), [backtesting/_util.py:68-337](), [backtesting/__init__.py:75-95]()

## Performance Considerations

1. **Memory Cleanup**: `MultiBacktest` uses a `finally` block to ensure `smm.close()` is called, preventing shared memory leaks [backtesting/lib.py:600]().
2. **GIL and Parallelism**: When using the default thread-based pool on Windows, performance gains may be limited if the strategy code does not release the GIL (e.g., heavy pure-Python logic vs. NumPy/TA-Lib) [backtesting/__init__.py:88-89]().
3. **Overhead**: For a small number of instruments or very short datasets, the overhead of setting up shared memory and process pools might exceed the time saved by parallel execution.

Sources: [backtesting/lib.py:599-600](), [backtesting/__init__.py:81-93]()

---

# Page: Fractional Trading

# Fractional Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/lib.py](backtesting/lib.py)
- [backtesting/test/__main__.py](backtesting/test/__main__.py)
- [backtesting/test/_test.py](backtesting/test/_test.py)

</details>



## Purpose and Scope

This page documents the `FractionalBacktest` functionality in `backtesting.py`, which enables simulation of markets where assets can be traded in fractional amounts (such as cryptocurrencies or forex) rather than just whole units. This is particularly useful for backtesting strategies in markets with high-value units or where positions are commonly sized in fractional amounts.

For information about running multiple backtests in parallel, see [6.2 Parallel Backtesting]().

## Introduction to Fractional Trading

Many financial markets allow trading in fractional units. For example:

- Cryptocurrencies like Bitcoin can be traded down to 0.00000001 BTC (1 satoshi).
- Forex trading uses standardized lot sizes, but many brokers allow micro or nano lots.
- Some stock brokers now offer fractional share trading.

The `FractionalBacktest` class enables simulation of such markets by transforming the data and results to support fractional position sizes.

Sources: [backtesting/lib.py:509-557]()

## The FractionalBacktest Class

`FractionalBacktest` is a specialized subclass of `Backtest` defined in `backtesting/lib.py` [backtesting/lib.py:509-510](). It implements fractional trading through a composition technique: it transforms the price and volume data, executes the standard backtest logic via the parent `Backtest.run()` method, and then transforms the results back to the original scale.

### Class Inheritance Structure

```mermaid
classDiagram
    class Backtest["backtesting.backtesting.Backtest"] {
        +__init__(data, strategy, ...)
        +run(**kwargs)
        +optimize(**kwargs)
    }
    class FractionalBacktest["backtesting.lib.FractionalBacktest"] {
        +__init__(data, strategy, fractional_unit, ...)
        +run(**kwargs)
        -_fractional_unit: float
    }
    Backtest <|-- FractionalBacktest
```

Sources: [backtesting/lib.py:509-510](), [backtesting/test/_test.py:82-83]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `data` | `pd.DataFrame` | - | OHLCV data to backtest on |
| `strategy` | `type` | - | `Strategy` class to use |
| `fractional_unit` | `float` | `1/100e6` | The smallest fraction of currency that can be traded |
| `**kwargs` | `dict` | - | Additional parameters passed to the parent `Backtest` class |

The `fractional_unit` parameter represents the smallest tradable fraction. For example:
- For Bitcoin, a satoshi is 0.00000001 BTC, so `fractional_unit=1/100e6` (the default) [backtesting/lib.py:528]().
- For forex with 0.01 lot precision, use `fractional_unit=0.01`.

Sources: [backtesting/lib.py:525-539]()

### How FractionalBacktest Works

```mermaid
flowchart TD
    subgraph "Initialization [backtesting/lib.py:525-539]"
        init["FractionalBacktest.__init__"] --> store["Store _fractional_unit"]
        store --> parent["Call super().__init__"]
    end
    
    subgraph "Execution [backtesting/lib.py:541-557]"
        run["FractionalBacktest.run()"] --> copy["Copy original self._data"]
        copy --> transform1["OHLC data *= _fractional_unit"]
        copy --> transform2["Volume data /= _fractional_unit"]
        transform1 --> patch["patch(self, '_data', data)"]
        transform2 --> patch
        patch --> parent_run["super().run()"]
        parent_run --> fix1["Trades['Size'] *= _fractional_unit"]
        parent_run --> fix2["Trades['EntryPrice'...] /= _fractional_unit"]
        parent_run --> fix3["Overlay Indicators /= _fractional_unit"]
        fix1 --> return["Return Stats Series"]
        fix2 --> return
        fix3 --> return
    end
```

The implementation of `FractionalBacktest` works by applying the following transformations during the `run()` call:

1.  **Data Transformation**:
    - Price data (`Open`, `High`, `Low`, `Close`) is multiplied by `_fractional_unit` [backtesting/lib.py:543]().
    - `Volume` data is divided by `_fractional_unit` [backtesting/lib.py:544]().
2.  **Backtest Execution**: The parent `Backtest.run()` is executed with this scaled data [backtesting/lib.py:546](). Because prices are now smaller, the `_Broker` treats whole units as if they were the fractional units of the original scale.
3.  **Result Restoration**:
    - Trade sizes in the `_trades` DataFrame are multiplied by `_fractional_unit` to restore original magnitude [backtesting/lib.py:549]().
    - Price-related columns (`EntryPrice`, `ExitPrice`, `TP`, `SL`) are divided by `_fractional_unit` [backtesting/lib.py:550]().
    - Indicators marked as `overlay=True` in `_strategy._indicators` are divided by `_fractional_unit` to align with original prices on plots [backtesting/lib.py:552-555]().

Sources: [backtesting/lib.py:541-557]()

## Integration with the Backtesting System

```mermaid
graph TD
    subgraph "backtesting.backtesting"
        Backtest["Backtest Class"]
        Strategy["Strategy Class"]
        Broker["_Broker Internal"]
    end
    
    subgraph "backtesting.lib"
        FractionalBacktest["FractionalBacktest"]
        MultiBacktest["MultiBacktest"]
    end
    
    FractionalBacktest -- "Inherits From" --> Backtest
    Backtest -- "Instantiates" --> Strategy
    Backtest -- "Uses" --> Broker
    
    Strategy -- "Accesses" --> Data["_Data (via self.data)"]
    Broker -- "Generates" --> Trades["_trades (DataFrame)"]
```

Sources: [backtesting/lib.py:509-510](), [backtesting/test/_test.py:21-33]()

## Usage Example

To use `FractionalBacktest`, replace `Backtest` with `FractionalBacktest` and specify the appropriate `fractional_unit`:

```python
from backtesting import Strategy
from backtesting.lib import FractionalBacktest
from backtesting.test import GOOG

class MyStrategy(Strategy):
    def init(self):
        # Indicator calculation
        pass
    def next(self):
        # Fractional size logic
        self.buy(size=0.5)

# For fractional trading (e.g., with 0.01 share precision)
bt = FractionalBacktest(GOOG, MyStrategy, fractional_unit=0.01)

# Run the backtest normally
stats = bt.run()
```

Sources: [backtesting/lib.py:509-557](), [backtesting/test/_test.py:57-73]()

## Implementation Details

### Initialization and Deprecation

The constructor handles the transition from the older `satoshi` parameter to the generalized `fractional_unit`. If `satoshi` is provided, it issues a `DeprecationWarning` and calculates `fractional_unit` as `1 / satoshi` [backtesting/lib.py:530-535]().

```python
def __init__(self, data, *args, fractional_unit=1 / 100e6, **kwargs):
    if 'satoshi' in kwargs:
        warnings.warn(...)
        fractional_unit = 1 / kwargs.pop('satoshi')
    self._fractional_unit = fractional_unit
    # ... calls super().__init__
```

Sources: [backtesting/lib.py:525-539]()

### Handling Indicators

Only indicators that are meant to be overlaid on the price chart (e.g., Moving Averages) are rescaled. The class checks the `_opts['overlay']` attribute of each indicator in `self._strategy._indicators` [backtesting/lib.py:553-555](). Indicators like RSI or MACD (non-overlay) are left in their original calculated scale.

Sources: [backtesting/lib.py:552-555]()

## Considerations and Limitations

1.  **Default Precision**: The default `fractional_unit` is `1e-8` (`1/100e6`), matching Bitcoin's satoshi [backtesting/lib.py:528]().
2.  **Internal Scaling**: During the `run()` method, the `Strategy` instance will see prices scaled by `fractional_unit`. If your strategy logic depends on absolute price levels (e.g., `if price > 10000`), you must account for this scaling within the strategy or use the `FractionalBacktest` to handle it.
3.  **Performance**: Scaling is performed using vectorized NumPy/Pandas operations at the start and end of `run()`, resulting in negligible overhead compared to the simulation loop [backtesting/lib.py:543-550]().

Sources: [backtesting/lib.py:509-557]()

---

# Page: Shared Memory & Inter-Process Communication

# Shared Memory & Inter-Process Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/_util.py](backtesting/_util.py)
- [backtesting/lib.py](backtesting/lib.py)

</details>



## Purpose & Scope

This document covers the shared memory infrastructure in `backtesting.py` that enables efficient data sharing across multiple processes during parallel operations. The system is built around two key classes in `backtesting/_util.py`: `SharedMemory` and `SharedMemoryManager`, which provide platform-safe wrappers around Python's `multiprocessing.shared_memory` module.

Shared memory is primarily used during:
- Parameter optimization with `method='multiprocessing'` in `Backtest.optimize()` [[backtesting/backtesting.py:1601-1605]]().
- Multi-dataset parallel backtesting with `MultiBacktest` (see [6.2]()).

**Sources:** [backtesting/_util.py:251-337](), [backtesting/lib.py:28-28]()

---

## Why Shared Memory?

When running backtests in parallel across multiple CPU cores, each process needs access to the same OHLC dataset. Without shared memory, the dataset would be copied into each worker process via serialization (pickling), consuming memory proportional to: `dataset_size × number_of_processes`.

Shared memory allows multiple processes to access the same memory region without copying. The dataset is serialized once into shared memory by the parent process, and all child processes read from this shared region directly.

### Memory Usage Comparison

| Approach | Memory Usage | Overhead |
|----------|--------------|----------|
| **Serialization (pickle)** | Dataset size × N processes | High |
| **Shared Memory** | Dataset size × 1 | Minimal |

For a 100 MB dataset with 8 processes, serialization would consume ~800 MB, while shared memory uses only ~100 MB.

**Sources:** [backtesting/_util.py:273-337]()

---

## SharedMemory Class

The `SharedMemory` class [[backtesting/_util.py:251-271]()] extends Python's standard `multiprocessing.shared_memory.SharedMemory` with enhanced resource tracking capabilities, particularly for Python versions before 3.13.

```mermaid
classDiagram
    class multiprocessing_shared_memory_SharedMemory {
        +name: str
        +size: int
        +buf: memoryview
        +__init__(name, create, size)
        +close()
        +unlink()
    }
    
    class SharedMemory {
        -__lock: Lock
        -_track: bool
        -_create: bool
        +__init__(name, create, size, track)
        +unlink()
    }
    
    class SharedMemoryManager {
        -_shms: list~SharedMemory~
        -__create: bool
        +SharedMemory(name, create, size, track)
        +arr2shm(vals)
        +df2shm(df)
        +shm2s(shm, shape, dtype)
        +shm2df(data_shm)
        +__enter__()
        +__exit__()
    }
    
    multiprocessing_shared_memory_SharedMemory <|-- SharedMemory
    SharedMemoryManager --> SharedMemory : "manages"
```

**Diagram: Shared Memory Class Hierarchy**

### Platform-Specific Enhancements

For Python < 3.13, the `SharedMemory` class includes a workaround for resource tracking issues (see [CPython issue #82300](https://github.com/python/cpython/issues/82300)):

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Thread Lock** | `__lock = Lock()` [[backtesting/_util.py:252]]() | Prevents race conditions during initialization |
| **Track Parameter** | `track: bool` [[backtesting/_util.py:253]]() | Controls multiprocessing resource tracker registration |
| **Patched Registration** | `patch(_mprt, 'register', ...)` [[backtesting/_util.py:257]]() | Temporarily disables tracker during init when `track=False` |
| **Safe Unlink** | Custom `unlink()` [[backtesting/_util.py:267-271]]() | Properly unregisters from tracker only if tracked |

The `track` parameter allows creating shared memory objects that won't be automatically cleaned up by Python's resource tracker, which is necessary when passing references across process boundaries.

**Sources:** [backtesting/_util.py:251-271]()

---

## SharedMemoryManager Class

The `SharedMemoryManager` class [[backtesting/_util.py:273-337]()] provides lifecycle management for shared memory segments through Python's context manager protocol. It ensures proper cleanup of all allocated shared memory, even if exceptions occur.

```mermaid
stateDiagram-v2
    [*] --> Created: "SharedMemoryManager()"
    Created --> Active: "__enter__()"
    Active --> Active: "SharedMemory(create=True)"
    Active --> Active: "arr2shm(array)"
    Active --> Active: "df2shm(dataframe)"
    Active --> Cleanup: "__exit__()"
    Cleanup --> Closed: "shm.close()"
    Closed --> Unlinked: "shm.unlink()"
    Unlinked --> [*]
    
    note right of Active
        Tracks all created
        SharedMemory objects
        in _shms list
    end note
    
    note right of Cleanup
        Iterates through _shms,
        closes and unlinks each
        if it was created by
        this manager
    end note
```

**Diagram: SharedMemoryManager Lifecycle**

### Core Methods

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `__init__` | `create: bool = False` | `None` | Initializes empty shared memory list [[backtesting/_util.py:275-277]]() |
| `SharedMemory` | `name, create, size, track` | `SharedMemory` | Creates/opens shared memory and tracks reference [[backtesting/_util.py:282-287]]() |
| `arr2shm` | `vals: np.ndarray` | `(name, shape, dtype)` | Serializes 1D array to shared memory [[backtesting/_util.py:304-313]]() |
| `df2shm` | `df: pd.DataFrame` | `tuple` | Serializes DataFrame to shared memory [[backtesting/_util.py:315-319]]() |
| `shm2s` | `shm, shape, dtype` | `pd.Series` | Deserializes Series from shared memory [[backtesting/_util.py:321-327]]() |
| `shm2df` | `data_shm: tuple` | `(pd.DataFrame, list)` | Deserializes DataFrame from shared memory [[backtesting/_util.py:329-337]]() |

**Sources:** [backtesting/_util.py:273-337]()

---

## Data Serialization Architecture

The `SharedMemoryManager` provides methods to serialize pandas DataFrames and their components into shared memory, and deserialize them back in child processes.

```mermaid
graph TB
    subgraph "Parent Process"
        DF["pd.DataFrame<br/>(OHLC Data)"]
        Manager["SharedMemoryManager"]
        SHM1["SharedMemory<br/>('__bt_index')"]
        SHM2["SharedMemory<br/>('Open')"]
        SHM3["SharedMemory<br/>('High')"]
        SHM4["SharedMemory<br/>('Low')"]
        SHM5["SharedMemory<br/>('Close')"]
        SHM6["SharedMemory<br/>('Volume')"]
        Metadata["Tuple<br/>(name, shape, dtype)"]
    end
    
    subgraph "Child Processes"
        Meta2["Received Metadata"]
        SHM_Access["SharedMemory<br/>(name, create=False)"]
        NDArray["np.ndarray<br/>(from buffer)"]
        DF2["pd.DataFrame<br/>(reconstructed)"]
    end
    
    DF -->|"df2shm()"| Manager
    Manager -->|"arr2shm()"| SHM1
    Manager -->|"arr2shm()"| SHM2
    Manager -->|"arr2shm()"| SHM3
    Manager -->|"arr2shm()"| SHM4
    Manager -->|"arr2shm()"| SHM5
    Manager -->|"arr2shm()"| SHM6
    SHM1 --> Metadata
    SHM2 --> Metadata
    SHM3 --> Metadata
    SHM4 --> Metadata
    SHM5 --> Metadata
    SHM6 --> Metadata
    
    Metadata -.->|"pickle"| Meta2
    Meta2 -->|"open"| SHM_Access
    SHM_Access -->|"shm2df()"| NDArray
    NDArray --> DF2
```

**Diagram: DataFrame Serialization to Shared Memory**

### arr2shm: Array to Shared Memory

The `arr2shm` [[backtesting/_util.py:304-313]()] method serializes a 1D numpy array (or pandas Series) into shared memory:

**Process:**
1. Validates input is 1D: `assert vals.ndim == 1` [[backtesting/_util.py:305]]()
2. Allocates shared memory: `SharedMemory(size=vals.nbytes, create=True)` [[backtesting/_util.py:306]]()
3. Creates numpy view of buffer: `np.ndarray(vals.shape, dtype=vals.dtype.base, buffer=shm.buf)` [[backtesting/_util.py:310]]()
4. Handles timezone-aware datetimes by localizing to UTC: `vals.tz_localize(None)` [[backtesting/_util.py:311]]()
5. Copies data into shared buffer: `buf[:] = vals` [[backtesting/_util.py:312]]()
6. Returns metadata tuple: `(shm.name, vals.shape, vals.dtype)` [[backtesting/_util.py:313]]()

**Sources:** [backtesting/_util.py:304-313]()

### df2shm: DataFrame to Shared Memory

The `df2shm` [[backtesting/_util.py:315-319]()] method serializes an entire DataFrame by converting each column and the index to shared memory:

**Process:**
1. Serializes the DataFrame index as a special column: `(self._DF_INDEX_COL, *self.arr2shm(df.index))` [[backtesting/_util.py:317]]()
2. Iterates through all DataFrame columns: `for col, values in df.items()` [[backtesting/_util.py:318]]()
3. Calls `arr2shm` for each column: `self.arr2shm(values)` [[backtesting/_util.py:319]]()
4. Returns tuple of tuples: `((column_name, shm_name, shape, dtype), ...)`

**Sources:** [backtesting/_util.py:315-319]()

---

## Memory Management & Cleanup

Proper cleanup of shared memory is critical to avoid resource leaks. The `SharedMemoryManager` context manager handles this automatically.

### Cleanup Protocol

```mermaid
flowchart TD
    Start["__exit__() called"]
    IterateStart["Iterate through _shms list"]
    CheckItem{"Next SharedMemory?"}
    Close["shm.close()"]
    CheckCreate{"shm._create == True?"}
    Unlink["shm.unlink()"]
    Skip["Skip unlink"]
    NextItem["Next item"]
    End["Cleanup complete"]
    Error["Exception occurred"]
    Warn["warnings.warn()"]
    Reraise["Re-raise exception"]
    
    Start --> IterateStart
    IterateStart --> CheckItem
    CheckItem -->|Yes| Close
    CheckItem -->|No| End
    Close --> CheckCreate
    CheckCreate -->|Yes| Unlink
    CheckCreate -->|No| Skip
    Unlink --> NextItem
    Skip --> NextItem
    NextItem --> CheckItem
    
    Close -.->|Exception| Error
    Unlink -.->|Exception| Error
    Error --> Warn
    Warn --> Reraise
```

**Diagram: SharedMemoryManager Cleanup Flow**

### Cleanup Rules

| Condition | Action | Reason |
|-----------|--------|--------|
| `shm._create == True` | `close()` + `unlink()` | Created by this manager; responsible for cleanup [[backtesting/_util.py:297-298]]() |
| `shm._create == False` | `close()` only | Opened existing segment; creator will unlink [[backtesting/_util.py:296]]() |
| Exception during cleanup | Warn + re-raise | Indicates resource leak; must be visible [[backtesting/_util.py:299-302]]() |

**Sources:** [backtesting/_util.py:293-302]()

---

## Platform Considerations

### POSIX vs Windows

Shared memory implementation differs significantly between platforms. The `SharedMemory` class abstracts these differences, but the `_USE_POSIX` flag [[backtesting/_util.py:267]]() determines platform-specific behavior during `unlink()`.

On Windows, it's essential to maintain references to `SharedMemory` objects in the parent process; otherwise, the memory may be prematurely released. This is why `SharedMemoryManager` maintains the `_shms` list [[backtesting/_util.py:285]]().

**Sources:** [backtesting/_util.py:267-271](), [backtesting/_util.py:285-287]()

### Timezone Handling

A special case in `arr2shm` handles pandas Series with timezone-aware datetime indices [[backtesting/_util.py:308-311]]() because numpy cannot handle them directly.

```python
# np.array can't handle pandas' tz-aware datetimes
has_tz = getattr(vals.dtype, 'tz', None)
buf[:] = vals.tz_localize(None) if has_tz else vals
```

**Sources:** [backtesting/_util.py:308-312]()

---

## Summary

The shared memory system in `backtesting.py` provides:

1. **Efficient Data Sharing**: Eliminates data copying in parallel scenarios.
2. **Platform Portability**: Abstracts POSIX/Windows differences [[backtesting/_util.py:267]]().
3. **Safe Resource Management**: Automatic cleanup via `SharedMemoryManager` [[backtesting/_util.py:293]]().
4. **Transparent Serialization**: `df2shm` [[backtesting/_util.py:315]]() and `shm2df` [[backtesting/_util.py:329]]() conversion.
5. **Child Process Safety**: Read-only views prevent data corruption [[backtesting/_util.py:325]]().

**Sources:** [backtesting/_util.py:251-337]()

---

# Page: Development & Contribution

# Development & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [doc/README.md](doc/README.md)
- [doc/build.sh](doc/build.sh)
- [doc/pdoc_template/config.mako](doc/pdoc_template/config.mako)

</details>



This page provides an overview for developers who want to contribute to or extend the `backtesting.py` project. It covers the development environment setup, repository structure, and contribution workflow.

For detailed information on specific development topics:
- [Testing Framework](#7.1) — Comprehensive documentation of the test suite structure, test fixtures, and testing utilities.
- [Documentation System](#7.2) — Explain how documentation is generated using `pdoc3`, `jupytext`, and the build pipeline.
- [CI/CD Pipeline](#7.3) — Document GitHub Actions workflows for continuous integration, testing, and documentation deployment.
- [Contributing Guidelines](#7.4) — Explain the contribution process, issue templates, and development workflow.
- [Code Coverage & Quality](#7.5) — Document linting, type checking, code coverage tools, and quality assurance practices.

## Development Environment Setup

To contribute to `backtesting.py`, fork the repository, clone it locally, and install development dependencies. The project uses `pip` with specific extras for different development activities.

### Development Installation Steps

| Step | Command | Purpose |
|------|---------|---------|
| 1. Fork | GitHub UI | Create your fork of `kernc/backtesting.py` |
| 2. Clone | `git clone git@github.com:YOUR_USERNAME/backtesting.py` | Clone your fork locally |
| 3. Navigate | `cd backtesting.py` | Enter project directory |
| 4. Install | `pip install -e '.[doc,test,dev]'` | Install in editable mode with all development extras |

The `-e` flag enables editable mode, allowing code modifications to take effect immediately without reinstallation [CONTRIBUTING.md:43-50]().

Sources: [CONTRIBUTING.md:43-50]()

## Repository Structure

The repository follows a standard Python package structure with clear separation between core logic, testing, and documentation infrastructure.

### Repository File Organization

```mermaid
graph TB
    Root["backtesting.py repository"]
    
    Root --> MainPackage["backtesting/ (source)"]
    Root --> GitHub[".github/ (CI/CD)"]
    Root --> Doc["doc/ (documentation)"]
    
    MainPackage --> Core["backtesting.py"]
    MainPackage --> TestDir["test/"]
    
    GitHub --> Workflows["workflows/"]
    Workflows --> CI["ci.yml"]
    Workflows --> DeployDocs["deploy-docs.yml"]
    
    Doc --> BuildScript["build.sh"]
    Doc --> Examples["examples/"]
    Doc --> Templates["pdoc_template/"]
    
    TestDir --> TestRunner["__main__.py"]
    
    subgraph "Core Entities"
    Core --> BacktestClass["Backtest"]
    Core --> StrategyClass["Strategy"]
    end
```

Sources: [.github/workflows/ci.yml:1-80](), [doc/build.sh:1-116](), [CONTRIBUTING.md:55-62]()

## Contribution Workflow

The project follows standard open-source contribution practices. Contributors are encouraged to provide a Minimal Working Example (MWE) when reporting bugs [CONTRIBUTING.md:10-14]().

### Complete Contribution Flow

```mermaid
flowchart TD
    Start["Identify Issue/Feature"] --> Fork["Fork & Branch"]
    Fork --> Code["Implement Changes"]
    Code --> LocalTest["Run python -m backtesting.test"]
    LocalTest --> Lint["Run flake8 & mypy"]
    Lint --> PR["Submit Pull Request"]
    
    PR --> GHActions["GitHub Actions CI"]
    GHActions --> LintJob["Job: lint"]
    GHActions --> TestJob["Job: build / coverage"]
    GHActions --> DocJob["Job: docs"]
    
    LintJob --> AllPass{All Pass?}
    TestJob --> AllPass
    DocJob --> AllPass
    
    AllPass -->|No| Fix["Fix & Push"]
    Fix --> GHActions
    AllPass -->|Yes| Review["Maintainer Review"]
    Review --> Merge["Merged to master"]
```

Sources: [.github/workflows/ci.yml:10-65](), [CONTRIBUTING.md:55-67]()

## Testing Infrastructure

The test suite is built using Python's standard testing utilities and is executed via the module interface. Developers must ensure all tests pass before submitting a Pull Request [CONTRIBUTING.md:59-62]().

| Tool | Command | Purpose |
|------|---------|---------|
| **Test Runner** | `python -m backtesting.test` | Executes the full test suite [.github/workflows/ci.yml:52]() |
| **Coverage** | `coverage run -m backtesting.test` | Measures code execution coverage [.github/workflows/ci.yml:30]() |

For details, see [Testing Framework](#7.1).

Sources: [CONTRIBUTING.md:55-62](), [.github/workflows/ci.yml:19-32]()

## Documentation Pipeline

Documentation is generated from pdoc-compatible markdown docstrings in the code and Jupyter Notebook examples [CONTRIBUTING.md:69-74]().

### Documentation Build Architecture

```mermaid
graph LR
    Source["Python Source<br/>(Docstrings)"] --> Pdoc["pdoc3"]
    Notebooks["Example .ipynb / .py"] --> Jupytext["jupytext"]
    Jupytext --> NBConvert["jupyter-nbconvert"]
    
    Pdoc --> HTML["HTML API Ref"]
    NBConvert --> HTML_Ex["HTML Examples"]
    
    HTML --> BuildDir["doc/build/"]
    HTML_Ex --> BuildDir
    
    BuildDir --> Deploy["GitHub Pages"]
```

The build process is orchestrated by `doc/build.sh`, which also performs broken link checking [doc/build.sh:67-108]().

For details, see [Documentation System](#7.2).

Sources: [doc/build.sh:1-39](), [CONTRIBUTING.md:69-74]()

## CI/CD Automation

The project utilizes GitHub Actions to automate quality control. The primary workflow `ci.yml` runs on every push and pull request to the `master` branch [.github/workflows/ci.yml:2-5]().

- **Linting**: Uses `flake8` and `mypy` for static analysis [.github/workflows/ci.yml:15-17]().
- **Matrix Testing**: Tests across multiple Python versions (3.12, 3.13) and OS platforms (Ubuntu, Windows) [.github/workflows/ci.yml:39, 70]().
- **Deployment**: Documentation is automatically deployed via `deploy-docs.yml` when a version tag is pushed [.github/workflows/deploy-docs.yml:2-4]().

For details, see [CI/CD Pipeline](#7.3).

Sources: [.github/workflows/ci.yml:1-80](), [.github/workflows/deploy-docs.yml:1-37]()

## Quality Assurance

Code quality is enforced through strict linting and type checking.

- **Style**: `flake8` is used to ensure idiomatic code style [CONTRIBUTING.md:63-65]().
- **Types**: `mypy` is used for static type verification [CONTRIBUTING.md:66-67]().
- **Coverage**: Coverage reports are generated and combined during CI to monitor test depth [.github/workflows/ci.yml:31]().

For details, see [Code Coverage & Quality](#7.5).

Sources: [CONTRIBUTING.md:63-67](), [.github/workflows/ci.yml:19-32]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/test/BTCUSD.csv](backtesting/test/BTCUSD.csv)
- [backtesting/test/__init__.py](backtesting/test/__init__.py)
- [backtesting/test/__main__.py](backtesting/test/__main__.py)
- [backtesting/test/_test.py](backtesting/test/_test.py)

</details>



The testing framework in backtesting.py provides a structured approach to verify the functionality, reliability, and consistency of the library. This page explains how the test suite is organized, how to run tests, and how to contribute new tests when extending the codebase.

## Test Structure Overview

The backtesting.py test suite is built on Python's standard `unittest` framework and organized within the `backtesting.test` package. Tests are structured as test case classes, each targeting specific components of the library.

### Test Organization

```mermaid
graph TD
    backtesting_test["backtesting.test"] --> test_init["__init__.py"]
    backtesting_test --> test_main["__main__.py"]
    backtesting_test --> test_module["_test.py"]
    
    test_main --> unittest_main["unittest.main()"]
    unittest_main --> test_module
    
    test_module --> TestBacktest["TestBacktest"]
    test_module --> TestStrategy["TestStrategy"]
    test_module --> TestOptimize["TestOptimize"]
    test_module --> TestPlot["TestPlot"]
    test_module --> TestLib["TestLib"]
    test_module --> TestUtil["TestUtil"]
    
    TestBacktest --> test_run["test_run()"]
    TestBacktest --> test_data["test_data_*()"]
    TestBacktest --> test_broker["test_broker_params()"]
    
    TestStrategy --> test_position["test_position()"]
    TestStrategy --> test_broker_hedging["test_broker_hedging()"]
    
    TestOptimize --> test_optimize["test_optimize()"]
    TestOptimize --> test_max_tries["test_max_tries()"]
    
    TestPlot --> test_plot["test_plot_*()"]
    
    TestLib --> test_lib_functions["test_barssince()"]
    TestLib --> test_lib_functions2["test_crossover()"]
    
    TestUtil --> test_util_functions["test_as_str()"]
```

Sources: [backtesting/test/_test.py:80-467](), [backtesting/test/_test.py:469-574](), [backtesting/test/_test.py:576-658](), [backtesting/test/_test.py:660-851](), [backtesting/test/_test.py:853-982](), [backtesting/test/_test.py:984-1036](), [backtesting/test/__main__.py:1-8]()

The main test file `_test.py` contains the following test classes:

| Test Class | Purpose | Line Range |
|-----------|---------|------------|
| **TestBacktest** | Tests core `Backtest` class functionality including data validation, broker parameters, and statistics computation | [backtesting/test/_test.py:80-467]() |
| **TestStrategy** | Tests `Strategy` class behavior, position management, and order execution | [backtesting/test/_test.py:469-574]() |
| **TestOptimize** | Tests parameter optimization with grid search and SAMBO methods | [backtesting/test/_test.py:576-658]() |
| **TestPlot** | Tests visualization capabilities and Bokeh integration | [backtesting/test/_test.py:660-851]() |
| **TestLib** | Tests library utility functions and specialized strategy classes | [backtesting/test/_test.py:853-982]() |
| **TestUtil** | Tests internal utility functions and data structures | [backtesting/test/_test.py:984-1036]() |
| **TestDocs** | Validates documentation examples and ensures doc/code consistency | [backtesting/test/_test.py:1038-1062]() |
| **TestRegressions** | Tests for specific bug fixes and edge cases | [backtesting/test/_test.py:1064-1175]() |

## Running Tests

### Local Execution

To run the test suite locally, use the following command. The `__main__.py` file configures the environment to treat warnings as errors and executes the `unittest` suite with high verbosity.

```bash
python -m backtesting.test
```

Sources: [backtesting/test/__main__.py:1-8]()

## Test-to-Code Mapping

The following diagram shows how test classes map to code components:

```mermaid
graph TB
    subgraph "Test Classes [backtesting/test/_test.py]"
        TestBacktest["TestBacktest"]
        TestStrategy["TestStrategy"]
        TestOptimize["TestOptimize"]
        TestPlot["TestPlot"]
        TestLib["TestLib"]
        TestUtil["TestUtil"]
        TestDocs["TestDocs"]
        TestRegressions["TestRegressions"]
    end
    
    subgraph "Core Components [backtesting/backtesting.py]"
        Backtest["Backtest class"]
        Strategy["Strategy class"]
        Order["Order class"]
        Trade["Trade class"]
        Position["Position class"]
        Broker["_Broker class"]
    end
    
    subgraph "Support Systems"
        Plotting["_plotting.py"]
        Stats["_stats.py"]
        Lib["lib.py"]
        Util["_util.py"]
    end
    
    TestBacktest --> Backtest
    TestBacktest --> Strategy
    TestBacktest --> Broker
    TestBacktest --> Stats
    
    TestStrategy --> Strategy
    TestStrategy --> Position
    TestStrategy --> Trade
    
    TestOptimize --> Backtest
    
    TestPlot --> Plotting
    
    TestLib --> Lib
    
    TestUtil --> Util
    
    TestRegressions --> Backtest
```

**Test Imports Diagram**

```mermaid
graph LR
    TestFile["backtesting/test/_test.py"]
    
    TestFile -->|imports| Backtest["Backtest"]
    TestFile -->|imports| Strategy["Strategy"]
    TestFile -->|imports| compute_drawdown["compute_drawdown_duration_peaks"]
    TestFile -->|imports| util_funcs["_Array, _as_str, _Indicator, patch, try_"]
    TestFile -->|imports| lib_funcs["FractionalBacktest, MultiBacktest, SignalStrategy, TrailingStrategy, barssince, compute_stats, cross, crossover, plot_heatmaps, quantile, random_ohlc_data, resample_apply"]
    TestFile -->|imports| test_data["BTCUSD, EURUSD, GOOG, SMA"]
    
    Backtest -.->|from| backtesting_py["backtesting.py"]
    Strategy -.->|from| backtesting_py
    compute_drawdown -.->|from| stats_py["_stats.py"]
    util_funcs -.->|from| util_py["_util.py"]
    lib_funcs -.->|from| lib_py["lib.py"]
    test_data -.->|from| test_init["backtesting.test.__init__"]
```

Sources: [backtesting/test/_test.py:18-34]()

## Key Test Cases

### TestBacktest

The `TestBacktest` class comprehensively tests the core engine. It includes performance benchmarks like `test_run_speed` to ensure backtest execution remains under a specific threshold (e.g., 0.3s for `GOOG` data).

| Test Category | Test Methods | Purpose |
|--------------|--------------|---------|
| **Basic Execution** | `test_run`, `test_run_speed` | Verifies backtest execution and performance benchmarks [backtesting/test/_test.py:81-94]() |
| **Data Validation** | `test_data_missing_columns`, `test_data_nan_columns`, `test_data_invalid` | Validates input data format and error handling [backtesting/test/_test.py:96-129]() |
| **Broker Configuration** | `test_broker_params`, `test_spread_commission`, `test_commissions` | Tests broker parameters and commission calculations [backtesting/test/_test.py:227-268]() |
| **Statistics** | `test_compute_stats` | Validates performance metrics computation [backtesting/test/_test.py:302-315]() |
| **Order Handling** | `test_assertions` | Extensive check of order properties, SL/TP logic, and data access [backtesting/test/_test.py:130-225]() |

Sources: [backtesting/test/_test.py:80-467]()

### TestStrategy

The `TestStrategy` class tests `Strategy` behavior using a specialized coroutine-based pattern. This allows the test to `yield` between bars, inspecting state changes sequentially.

```python
def test_position(self):
    def coroutine(self):
        yield self.buy()
        assert self.position
        assert self.position.is_long
        yield self.position.close()
        assert not self.position
    
    self._Backtest(coroutine).run()
```

Sources: [backtesting/test/_test.py:470-501]()

### TestOptimize

The `TestOptimize` class tests parameter optimization using both Grid Search and SAMBO (Bayesian optimization) methods.

| Test Method | Optimization Method | Purpose |
|------------|---------------------|---------|
| `test_optimize` | Grid Search | Tests basic optimization with constraints [backtesting/test/_test.py:577-604]() |
| `test_method_sambo` | SAMBO | Tests Bayesian optimization method [backtesting/test/_test.py:606-621]() |
| `test_max_tries` | Both | Tests `max_tries` parameter enforcement [backtesting/test/_test.py:623-638]() |

Sources: [backtesting/test/_test.py:576-658]()

## Test Fixtures and Utilities

### Test Data

The test suite provides standardized datasets for consistent testing, located in the `backtesting.test` module.

| Dataset | Source | Description |
|---------|--------|-------------|
| `GOOG` | [backtesting/test/GOOG.csv]() | Daily NASDAQ:GOOG stock price data (2004-2013) |
| `EURUSD` | [backtesting/test/EURUSD.csv]() | Hourly EUR/USD forex data (2017-2018) |
| `BTCUSD` | [backtesting/test/BTCUSD.csv]() | Monthly BTC/USD index data (2012-2024) |
| `SHORT_DATA` | [backtesting/test/_test.py:36]() | Truncated GOOG dataset (20 bars) for fast unit tests |
| `SMA` | [backtesting/test/__init__.py:25-29]() | Simple Moving Average indicator function for tests |

Sources: [backtesting/test/__init__.py:15-23](), [backtesting/test/_test.py:34-36]()

### Context Managers

The test suite utilizes custom context managers to handle temporary files and directory changes safely.

- `_tempfile()`: Creates a temporary `.html` file, primarily used for testing the `plot()` method [backtesting/test/_test.py:39-44]().
- `chdir(path)`: Safely changes the working directory and restores it after the block [backtesting/test/_test.py:47-54]().

### Test Strategy Classes

- `SmaCross`: A complete SMA crossover strategy implementation used as the primary test subject [backtesting/test/_test.py:57-73]().
- `_S`: A minimal strategy subclass used for internal inheritance tests [backtesting/test/_test.py:75-78]().

## Writing New Tests

When adding new functionality or fixing bugs, new tests should be added to `backtesting/test/_test.py`.

### Regression Tests

Bug fixes must be accompanied by a regression test in the `TestRegressions` class. For example, `test_gh_521` validates a fix for stop-loss execution when `trade_on_close=True`.

```python
def test_gh_521(self):
    class S(_S):
        def next(self):
            if self.data.Close[-1] == 100:
                self.buy(size=1, sl=90)
    
    arr = np.r_[100, 100, 100, 50, 50]
    df = pd.DataFrame({'Open': arr, 'High': arr, 'Low': arr, 'Close': arr})
    # ... setup backtest and assert results
```

Sources: [backtesting/test/_test.py:1064-1175]()

### Documentation Validation

The `TestDocs` class ensures that documentation remains in sync with the code. It executes examples in `doc/examples/` and verifies that all statistics keys returned by `Backtest.run()` are documented in the README and class docstrings.

Sources: [backtesting/test/_test.py:1038-1062]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/README.md](doc/README.md)
- [doc/build.sh](doc/build.sh)
- [doc/pdoc_template/config.mako](doc/pdoc_template/config.mako)
- [doc/pdoc_template/head.mako](doc/pdoc_template/head.mako)
- [setup.py](setup.py)

</details>



This page describes the documentation system used in the `backtesting.py` project, detailing the build pipeline, the integration of API reference generation with `pdoc3`, and the processing of example notebooks using `jupytext`.

## Overview

The documentation system is designed to provide high-quality API references and executable examples. It relies on a build script `doc/build.sh` that orchestrates several specialized tools to transform source code docstrings and Python scripts into a cohesive HTML website.

Sources: [doc/build.sh:1-12](), [doc/README.md:1-14]()

## Build Pipeline Architecture

The documentation build process is a multi-stage pipeline that ensures data consistency between notebooks and scripts, executes examples to capture output, and validates the integrity of the generated site.

### Documentation Build Data Flow

```mermaid
flowchart TD
    subgraph "Input Space"
        Source["backtesting/*.py (Source Code)"]
        ExPy["doc/examples/*.py (Example Scripts)"]
        ExIpynb["doc/examples/*.ipynb (Notebooks)"]
        Templates["doc/pdoc_template/*.mako (Templates)"]
    end

    subgraph "Processing Space (doc/build.sh)"
        Pdoc["pdoc3"]
        Jupytext["jupytext"]
        NbConvert["jupyter-nbconvert"]
        LinkCheck["Link Validator (grep/curl)"]
    end

    subgraph "Output Space (doc/build/)"
        API_HTML["backtesting/index.html (API Docs)"]
        Ex_HTML["examples/*.html (Tutorials)"]
    end

    Source --> Pdoc
    Templates --> Pdoc
    Pdoc --> API_HTML

    ExPy <--> Jupytext
    ExIpynb <--> Jupytext
    Jupytext --> NbConvert
    NbConvert --> Ex_HTML

    API_HTML --> LinkCheck
    Ex_HTML --> LinkCheck
```

Sources: [doc/build.sh:14-115](), [doc/pdoc_template/config.mako:1-21]()

## API Reference Generation (pdoc3)

The project uses `pdoc3` to generate API documentation directly from the source code docstrings. 

### Configuration and Customization
The generation is customized through `mako` templates located in `doc/pdoc_template/`. Key configurations include:
- **Identifier Sorting**: Identifiers are sorted alphabetically [doc/pdoc_template/config.mako:6-6]().
- **Source Code Visibility**: Source code blocks are hidden in the final output to maintain a clean reference [doc/pdoc_template/config.mako:8-8]().
- **Inheritance**: Inherited members are not shown by default to reduce noise [doc/pdoc_template/config.mako:3-3]().
- **Custom Glimpse**: A custom `glimpse` function is defined to control the preview text length for the `backtesting` module [doc/pdoc_template/config.mako:15-20]().

### Build Execution
The build script invokes `pdoc3` with the `--html` flag. If the build is triggered by a git tag (release), it applies the custom templates from `doc/pdoc_template` [doc/build.sh:23-27]().

Sources: [doc/build.sh:3-3](), [doc/build.sh:24-27](), [doc/pdoc_template/config.mako:1-21]()

## Example Notebooks System

A unique feature of the `backtesting.py` documentation is the synchronization between Jupyter Notebooks (`.ipynb`) and Python scripts (`.py`) within the `doc/examples/` directory.

### Jupytext Synchronization
The system uses `jupytext` to ensure that the logic in the notebooks matches the logic in the standalone scripts. The build script performs a strict check:
1. It strips YAML metadata using a custom `awk` script `doc/scripts/strip_yaml.awk` [doc/build.sh:34-34]().
2. It compares the content of the `.py` file with the output of `jupytext --to py` on the `.ipynb` file [doc/build.sh:37-37]().
3. If they differ, the build fails, prompting the developer to synchronize them [doc/build.sh:38-38]().

### HTML Conversion and Execution
The notebooks are executed during the build process to ensure that the visualizations (rendered via Bokeh) and performance statistics are current:
- `jupyter-nbconvert` is used with the `--execute` flag [doc/build.sh:50-52]().
- A custom IPython startup script `doc/scripts/ipython_config.py` is temporarily injected into the user's profile to configure the environment for the documentation build [doc/build.sh:46-48]().
- Warnings are suppressed to keep the build logs clean [doc/build.sh:49-49]().

Sources: [doc/build.sh:32-52](), [doc/README.md:11-13]()

## Build Verification and Post-Processing

After the HTML files are generated in `doc/build/`, the system performs final refinements and quality checks.

### Link Validation
The build script contains a robust link checker that:
1. Extracts all `href` attributes from the generated HTML [doc/build.sh:75-76]().
2. Resolves relative URLs to absolute paths [doc/build.sh:82-88]().
3. Checks for the existence of local files [doc/build.sh:98-98]().
4. Uses `curl` to verify external web links, with retries and timeouts [doc/build.sh:102-103]().
5. Ignores known problematic URLs (e.g., specific license pages) [doc/build.sh:70-72]().

### Release-Specific Enhancements
For release builds (detected via `GITHUB_REF`), the script injects:
- **Google Analytics**: Tracking code is added to the `<head>` of every HTML file [doc/build.sh:55-60]().
- **AdSense**: Advertising scripts are injected for monetization/support [doc/build.sh:61-63]().

Sources: [doc/build.sh:55-64](), [doc/build.sh:67-108]()

## Technical Requirements

To build the documentation, the environment must have the `doc` extra dependencies installed as defined in `setup.py`.

| Tool | Purpose | Source |
| :--- | :--- | :--- |
| `pdoc3` | API documentation generation | [setup.py:40-40]() |
| `jupytext` | Syncing `.py` and `.ipynb` files | [setup.py:41-41]() |
| `nbconvert` | Converting notebooks to HTML | [setup.py:42-42]() |
| `ipykernel` | Execution kernel for notebooks | [setup.py:43-43]() |
| `jupyter_client` | Notebook execution infrastructure | [setup.py:44-44]() |

Sources: [setup.py:38-45](), [doc/README.md:3-9]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/deploy-gh-pages.sh](.github/deploy-gh-pages.sh)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [MANIFEST.in](MANIFEST.in)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for the `backtesting.py` project. It covers the GitHub Actions workflows that automate testing, linting, code coverage analysis, and documentation deployment. 

For details about the testing framework itself, see [Testing Framework](#7.1). For documentation generation specifics, see [Documentation System](#7.2). For quality assurance tools and practices, see [Code Coverage & Quality](#7.5).

**Sources:** [.github/workflows/ci.yml:1-80](), [.github/workflows/deploy-docs.yml:1-37]()

---

## CI/CD Architecture Overview

The `backtesting.py` project uses GitHub Actions for continuous integration and deployment. The pipeline consists of two primary workflows:

1. **CI Workflow** (`.github/workflows/ci.yml`) - Validates code quality and correctness.
2. **Documentation Deployment Workflow** (`.github/workflows/deploy-docs.yml`) - Publishes documentation to GitHub Pages.

### Workflow Orchestration Diagram

```mermaid
graph TB
    subgraph "Triggers"
        Push["push to master branch"]
        PR["pull_request to master"]
        Schedule["cron: Saturday 02:02"]
        Tag["push tag: [0-9]+.[0-9]+.*"]
    end
    
    subgraph "CI Workflow (.github/workflows/ci.yml)"
        Lint["lint job<br/>flake8, mypy"]
        Coverage["coverage job<br/>Python 3.10"]
        Build["build job<br/>Python 3.12, 3.13, 3.*"]
        Docs["docs job<br/>doc build validation"]
        Win64["win64 job<br/>Windows testing"]
    end
    
    subgraph "Deploy Workflow (.github/workflows/deploy-docs.yml)"
        Deploy["deploy job<br/>Build & publish docs"]
        GHPages["GitHub Pages<br/>kernc.github.io/backtesting.py"]
    end
    
    Push --> Lint
    PR --> Lint
    Schedule --> Lint
    
    Lint --> Coverage
    Lint --> Build
    Lint --> Docs
    
    Build --> Win64
    Docs --> Win64
    
    Tag --> Deploy
    Deploy --> GHPages
```

**Sources:** [.github/workflows/ci.yml:2-5](), [.github/workflows/deploy-docs.yml:2-4]()

---

## CI Workflow Jobs

The CI workflow [.github/workflows/ci.yml]() defines five jobs that run sequentially and in parallel to validate code changes.

### Job Dependency Structure

```mermaid
graph LR
    Lint["lint<br/>(1 min timeout)"]
    Coverage["coverage<br/>(4 min timeout)"]
    Build["build<br/>(3 min timeout)<br/>matrix: 3.12, 3.13, 3.*"]
    Docs["docs<br/>(3 min timeout)"]
    Win64["win64<br/>(5 min timeout)"]
    
    Lint --> Coverage
    Lint --> Build
    Lint --> Docs
    Build --> Win64
    Docs --> Win64
```

**Sources:** [.github/workflows/ci.yml:10-79]()

### Job Specifications

| Job | Python Version | OS | Timeout | Dependencies | Purpose |
|-----|---------------|-----|---------|--------------|---------|
| `lint` | Default | `ubuntu-latest` | 1 min | None | Static code analysis |
| `coverage` | 3.10 | `ubuntu-latest` | 4 min | `lint` | Code coverage measurement |
| `build` | 3.12, 3.13, 3.* | `ubuntu-latest` | 3 min | `lint` | Multi-version testing |
| `docs` | Default | `ubuntu-latest` | 3 min | `lint` | Documentation build validation |
| `win64` | 3.13 | `windows-latest` | 5 min | `build`, `docs` | Windows compatibility |

**Sources:** [.github/workflows/ci.yml:10-79]()

---

## Lint Job

The `lint` job performs static code analysis using `flake8` and `mypy` to enforce code quality standards.

```mermaid
graph LR
    Checkout["actions/checkout@v4"]
    Install["pip install flake8 mypy"]
    Flake8["flake8 backtesting setup.py"]
    MyPy["mypy --no-warn-unused-ignores backtesting"]
    
    Checkout --> Install
    Install --> Flake8
    Flake8 --> MyPy
```

### Implementation Details

- **Checkout:** Uses `actions/checkout@v4` to clone the repository [.github/workflows/ci.yml:14]()
- **Tools Installed:**
  - `flake8` - Python linting for style violations [.github/workflows/ci.yml:15]()
  - `mypy` - Static type checking [.github/workflows/ci.yml:15]()
- **Linting Targets:**
  - `backtesting` module [.github/workflows/ci.yml:16]()
  - `setup.py` package configuration [.github/workflows/ci.yml:16]()
- **MyPy Configuration:** Uses `--no-warn-unused-ignores` flag [.github/workflows/ci.yml:17]()

**Sources:** [.github/workflows/ci.yml:10-17]()

---

## Coverage Job

The `coverage` job runs the test suite with code coverage measurement on Python 3.10.

```mermaid
graph TB
    Checkout["actions/checkout@v4"]
    SetupPython["actions/setup-python@v5<br/>python-version: 3.10"]
    InstallDeps["pip install -U --pre bokeh pandas numpy coverage<br/>pip install -U .[test]"]
    RunCoverage["coverage run -m backtesting.test<br/>env: BOKEH_BROWSER=none"]
    ReportCoverage["coverage combine && coverage report"]
    
    Checkout --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> RunCoverage
    RunCoverage --> ReportCoverage
```

### Configuration

- **Python Version:** 3.10 [.github/workflows/ci.yml:26-27]()
- **Dependencies:** Installs pre-release versions of core dependencies:
  - `bokeh` - Visualization library [.github/workflows/ci.yml:28]()
  - `pandas` - DataFrame operations [.github/workflows/ci.yml:28]()
  - `numpy` - Numerical computations [.github/workflows/ci.yml:28]()
  - `coverage` - Coverage measurement [.github/workflows/ci.yml:28]()
  - Test dependencies via `.[test]` extra [.github/workflows/ci.yml:28]()
- **Environment Variable:** `BOKEH_BROWSER=none` prevents browser launch during tests [.github/workflows/ci.yml:29]()
- **Test Execution:** Runs via `coverage run -m backtesting.test` [.github/workflows/ci.yml:30]()

**Sources:** [.github/workflows/ci.yml:19-31]()

---

## Build Job

The `build` job tests the package across multiple Python versions using a matrix strategy.

```mermaid
graph TB
    subgraph "Matrix Strategy"
        Python312["Python 3.12<br/>experimental: false"]
        Python313["Python 3.13<br/>experimental: false"]
        Python3x["Python 3.*<br/>experimental: true"]
    end
    
    subgraph "Execution Steps"
        Setup["actions/setup-python@v5"]
        Checkout["actions/checkout@v4"]
        Install["pip install -U .[test]"]
        Test["python -m backtesting.test<br/>env: BOKEH_BROWSER=none"]
    end
    
    Python312 --> Setup
    Python313 --> Setup
    Python3x --> Setup
    
    Setup --> Checkout
    Checkout --> Install
    Install --> Test
```

### Matrix Configuration

The job tests three Python versions with different experimental flags:

| Python Version | Experimental | Behavior |
|---------------|--------------|----------|
| `3.12` | `false` | Failure blocks pipeline |
| `3.13` | `false` | Failure blocks pipeline |
| `3.*` (latest) | `true` | Failure allowed (soft fail) |

The `continue-on-error: ${{ matrix.experimental }}` setting [.github/workflows/ci.yml:44]() allows the latest Python version to fail without blocking the overall workflow, enabling early detection of compatibility issues.

**Sources:** [.github/workflows/ci.yml:33-52]()

---

## Docs Job

The `docs` job validates that documentation can be built successfully from the current codebase.

```mermaid
graph LR
    Checkout["actions/checkout@v4<br/>fetch-depth: 3"]
    FetchTags["git fetch --depth=1<br/>origin +refs/tags/*:refs/tags/*"]
    Install["pip install -e .[doc,test]"]
    BuildDocs["doc/build.sh"]
    
    Checkout --> FetchTags
    FetchTags --> Install
    Install --> BuildDocs
```

### Key Details

- **Git History:** Fetches 3 commits of history [.github/workflows/ci.yml:60-61]()
- **Tag Fetching:** Retrieves all tags for version detection [.github/workflows/ci.yml:62]()
- **Editable Install:** Uses `-e` flag to install package in development mode [.github/workflows/ci.yml:63]()
  - This provides `./backtesting/_version.py` for `pdoc` to detect version.
- **Extras Installed:**
  - `[doc]` - Documentation build dependencies [.github/workflows/ci.yml:63]()
  - `[test]` - Test dependencies needed for example notebooks [.github/workflows/ci.yml:63]()
- **Build Script:** Executes `doc/build.sh` [.github/workflows/ci.yml:64]()

For details on the documentation build process, see [Documentation System](#7.2).

**Sources:** [.github/workflows/ci.yml:54-64]()

---

## Win64 Job

The `win64` job validates Windows compatibility by running tests on the Windows platform.

```mermaid
graph LR
    Setup["actions/setup-python@v5<br/>python-version: 3.13"]
    Checkout["actions/checkout@v4"]
    Install["pip install .[test]"]
    Test["python -m backtesting.test<br/>env: BOKEH_BROWSER=none"]
    
    Setup --> Checkout
    Checkout --> Install
    Install --> Test
```

### Configuration

- **Platform:** `windows-latest` [.github/workflows/ci.yml:70]()
- **Python Version:** 3.13 [.github/workflows/ci.yml:76]()
- **Dependencies:** Both `build` and `docs` jobs must pass [.github/workflows/ci.yml:67-69]()
- **Timeout:** 5 minutes (longest of all jobs) [.github/workflows/ci.yml:71]()

This job ensures cross-platform compatibility and catches platform-specific issues that may not appear in Linux-based testing.

**Sources:** [.github/workflows/ci.yml:66-79]()

---

## Documentation Deployment Workflow

The documentation deployment workflow [.github/workflows/deploy-docs.yml]() automatically publishes documentation to GitHub Pages when new version tags are pushed.

### Deployment Pipeline

```mermaid
graph TB
    TagPush["Tag Push<br/>Pattern: [0-9]+.[0-9]+.*"]
    
    subgraph "deploy job"
        SetupPython["actions/setup-python@v5<br/>Python 3.11"]
        Cache["actions/cache@v4<br/>Cache: ~/.cache/pip"]
        Checkout["actions/checkout@v4<br/>fetch-depth: 3"]
        FetchTags["git fetch tags"]
        InstallPip["pip install -U pip setuptools wheel"]
        InstallPkg["pip install -U -e .[doc,test]"]
        BuildDocs["doc/build.sh"]
        DeployGH[".github/deploy-gh-pages.sh<br/>env: GH_PASSWORD"]
    end
    
    GHPages["GitHub Pages<br/>kernc.github.io/backtesting.py"]
    
    TagPush --> SetupPython
    SetupPython --> Cache
    Cache --> Checkout
    Checkout --> FetchTags
    FetchTags --> InstallPip
    InstallPip --> InstallPkg
    InstallPkg --> BuildDocs
    BuildDocs --> DeployGH
    DeployGH --> GHPages
```

### Trigger Configuration

The workflow triggers on semantic version tags matching the pattern `[0-9]+.[0-9]+.*`:

- Examples: `0.1.0`, `1.2.3`, `2.0.0-beta1`
- Configured at [.github/workflows/deploy-docs.yml:3-4]()

### Deployment Steps

1. **Environment Setup**
   - Python 3.11 [.github/workflows/deploy-docs.yml:15-16]()
   - Pip cache for faster builds [.github/workflows/deploy-docs.yml:18-21]()
   
2. **Repository Preparation**
   - Shallow clone with 3 commits [.github/workflows/deploy-docs.yml:23-25]()
   - Fetch all tags for versioning [.github/workflows/deploy-docs.yml:26-27]()

3. **Dependency Installation**
   - Upgrade core tools: `pip`, `setuptools`, `wheel` [.github/workflows/deploy-docs.yml:29]()
   - Install package with documentation extras [.github/workflows/deploy-docs.yml:30]()

4. **Build and Deploy**
   - Execute `doc/build.sh` to generate documentation [.github/workflows/deploy-docs.yml:32]()
   - Run the deployment script [.github/deploy-gh-pages.sh]() with `GH_PASSWORD` set to the GitHub token [.github/workflows/deploy-docs.yml:34-36]()

### Deployment Script Logic

The script `.github/deploy-gh-pages.sh` manages the actual synchronization with the `gh-pages` branch:

- **Validation:** Ensures it is run from the root and that `doc/build` exists [.github/deploy-gh-pages.sh:4-7]()
- **Sitemap Generation:** The `sitemap()` function creates `sitemap.txt` and `robots.txt` by scanning for `.html` files in the build output [.github/deploy-gh-pages.sh:11-19]()
- **Git Sync:** 
  - Clones the `gh-pages` branch [.github/deploy-gh-pages.sh:23]()
  - Copies build artifacts to `gh-pages/doc/` [.github/deploy-gh-pages.sh:25]()
  - Commits and pushes changes with a message containing the tag and source commit hash [.github/deploy-gh-pages.sh:39-40]()

**Sources:** [.github/workflows/deploy-docs.yml:1-37](), [.github/deploy-gh-pages.sh:1-41]()

---

## Workflow Triggers

The CI/CD pipelines are activated by different event types:

### CI Workflow Triggers

```mermaid
graph TB
    subgraph "Event Types"
        PushMaster["push event<br/>branches: [master]"]
        PRMaster["pull_request event<br/>branches: [master]"]
        Cron["schedule event<br/>cron: '2 2 * * 6'"]
    end
    
    subgraph "CI Pipeline"
        CIWorkflow["ci.yml workflow"]
    end
    
    PushMaster --> CIWorkflow
    PRMaster --> CIWorkflow
    Cron --> CIWorkflow
```

**Configuration:**
- **Push to master:** Direct commits trigger full CI [.github/workflows/ci.yml:3]()
- **Pull requests:** PRs targeting master trigger validation [.github/workflows/ci.yml:4]()
- **Weekly schedule:** Every Saturday at 02:02 UTC [.github/workflows/ci.yml:5]()
  - Detects dependency rot and external API changes.

### Deploy Workflow Triggers

```mermaid
graph LR
    TagPush["push event<br/>tags: [0-9]+.[0-9]+.*"]
    DeployWorkflow["deploy-docs.yml workflow"]
    
    TagPush --> DeployWorkflow
```

**Configuration:**
- **Version tags only:** Matches semantic version patterns [.github/workflows/deploy-docs.yml:3-4]()
- **Examples:** `0.3.0`, `1.0.0`, `1.2.3-beta`

**Sources:** [.github/workflows/ci.yml:2-5](), [.github/workflows/deploy-docs.yml:2-4]()

---

## Environment Configuration

Both workflows use specific environment variables to control execution behavior.

### Global Environment Variables

| Variable | Value | Purpose | Scope |
|----------|-------|---------|-------|
| `TQDM_MININTERVAL` | `10` | Reduces tqdm progress bar update frequency | CI workflow [.github/workflows/ci.yml:8](), Deploy workflow [.github/workflows/deploy-docs.yml:11]() |
| `BOKEH_BROWSER` | `none` | Prevents Bokeh from launching browser during tests | Coverage [.github/workflows/ci.yml:29](), Build [.github/workflows/ci.yml:51](), Win64 [.github/workflows/ci.yml:78]() |
| `GH_PASSWORD` | `${{ secrets.GITHUB_TOKEN }}` | GitHub authentication for Pages deployment | Deploy [.github/workflows/deploy-docs.yml:36]() |

### Timeout Configuration

Each job has a timeout to prevent hanging builds:

```mermaid
graph LR
    Lint["lint: 1 min"]
    Coverage["coverage: 4 min"]
    Build["build: 3 min"]
    Docs["docs: 3 min"]
    Win64["win64: 5 min"]
```

Timeout values are configured at the job level using `timeout-minutes`:
- [.github/workflows/ci.yml:12]() (lint)
- [.github/workflows/ci.yml:22]() (coverage)
- [.github/workflows/ci.yml:36]() (build)
- [.github/workflows/ci.yml:57]() (docs)
- [.github/workflows/ci.yml:71]() (win64)

**Sources:** [.github/workflows/ci.yml:8-79](), [.github/workflows/deploy-docs.yml:11-36]()

---

## Dependency Management

The workflows install different dependency sets based on the job requirements.

### Dependency Installation Matrix

| Job | Installation Command | Extras | Purpose |
|-----|---------------------|--------|---------|
| `lint` | `pip install flake8 mypy` | N/A | Static analysis tools only |
| `coverage` | `pip install -U --pre bokeh pandas numpy coverage` + `pip install -U .[test]` | `[test]` | Pre-release dependencies + test extras |
| `build` | `pip install -U .[test]` | `[test]` | Standard test dependencies |
| `docs` | `pip install -e .[doc,test]` | `[doc]`, `[test]` | Documentation + test dependencies |
| `win64` | `pip install .[test]` | `[test]` | Standard test dependencies |
| `deploy` | `pip install -U pip setuptools wheel` + `pip install -U -e .[doc,test]` | `[doc]`, `[test]` | Build tools + documentation extras |

### Pre-release Testing

The `coverage` job uniquely installs pre-release versions using the `--pre` flag [.github/workflows/ci.yml:28]() to detect incompatibilities with upcoming dependency releases early.

### Editable Installation

The `docs` and `deploy` jobs use editable installation (`-e` flag) [.github/workflows/ci.yml:63](), [.github/workflows/deploy-docs.yml:30]() to ensure `pdoc` can access version information from `./backtesting/_version.py`.

**Sources:** [.github/workflows/ci.yml:15-79](), [.github/workflows/deploy-docs.yml:29-30]()

---

## Integration with Project Systems

The CI/CD pipeline integrates with other project systems documented elsewhere:

```mermaid
graph TB
    subgraph "CI/CD Pipeline"
        CI["ci.yml"]
        Deploy["deploy-docs.yml"]
    end
    
    subgraph "Testing System"
        TestSuite["backtesting/test<br/>See: Testing Framework (7.1)"]
    end
    
    subgraph "Quality Tools"
        Flake8["flake8"]
        MyPy["mypy"]
        CoverageTools["coverage.py<br/>See: Code Coverage & Quality (7.5)"]
    end
    
    subgraph "Documentation"
        BuildScript["doc/build.sh<br/>See: Documentation System (7.2)"]
        DeployScript[".github/deploy-gh-pages.sh"]
    end
    
    subgraph "Package"
        Setup["setup.py"]
        Extras["[test], [doc] extras"]
    end
    
    CI --> Flake8
    CI --> MyPy
    CI --> CoverageTools
    CI --> TestSuite
    CI --> BuildScript
    
    Deploy --> BuildScript
    Deploy --> DeployScript
    
    TestSuite --> Extras
    BuildScript --> Extras
```

- **Testing:** Executes test suite via `python -m backtesting.test` (see [Testing Framework](#7.1)).
- **Documentation:** Builds docs via `doc/build.sh` (see [Documentation System](#7.2)).
- **Quality:** Enforces standards via `flake8` and `mypy` (see [Code Coverage & Quality](#7.5)).

**Sources:** [.github/workflows/ci.yml:1-80](), [.github/workflows/deploy-docs.yml:1-37](), [.github/deploy-gh-pages.sh:1-41]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1-bug.yml](.github/ISSUE_TEMPLATE/1-bug.yml)
- [.github/ISSUE_TEMPLATE/2-enh.yml](.github/ISSUE_TEMPLATE/2-enh.yml)
- [.github/issue_template.md](.github/issue_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document describes the process for contributing to the backtesting.py project, including how to report bugs, propose enhancements, submit code changes, and follow project development standards.

## Purpose and Scope

This page covers the practical workflow for external contributors who wish to report issues, suggest improvements, or submit code changes to backtesting.py. It documents the structured issue templates, pull request requirements, and development best practices that maintainers expect from contributors.

## Overview of Contribution Process

The backtesting.py project uses GitHub's standard fork-and-pull-request workflow with structured issue templates to ensure high-quality contributions.

**Contribution Workflow**

```mermaid
graph TB
    Start["Contributor Identifies<br/>Issue or Enhancement"]
    Search["Search Existing Issues<br/>and Discussions"]
    Template["Select Issue Template"]
    BugTemplate["1-bug.yml"]
    EnhTemplate["2-enh.yml"]
    Fill["Fill Required Fields"]
    Submit["Submit Issue"]
    Discussion["Community Discussion<br/>and Triage"]
    Approved{"Approved by<br/>Maintainer?"}
    Fork["Fork Repository"]
    Branch["Create Feature Branch"]
    Develop["Implement Changes"]
    Test["Run Test Suite<br/>python -m backtesting.test"]
    Lint["Run Linting<br/>flake8, mypy"]
    Commit["Commit Changes"]
    Push["Push to Fork"]
    PR["Create Pull Request"]
    Review["Code Review"]
    Changes{"Changes<br/>Requested?"}
    Merge["Merge to Master"]
    End["Contribution Complete"]
    
    Start --> Search
    Search --> Template
    Template --> BugTemplate
    Template --> EnhTemplate
    BugTemplate --> Fill
    EnhTemplate --> Fill
    Fill --> Submit
    Submit --> Discussion
    Discussion --> Approved
    Approved -->|No| End
    Approved -->|Yes| Fork
    Fork --> Branch
    Branch --> Develop
    Develop --> Test
    Test --> Lint
    Lint --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
    Review --> Changes
    Changes -->|Yes| Develop
    Changes -->|No| Merge
    Merge --> End
```

**Sources:** [CONTRIBUTING.md:4-33](), [CONTRIBUTING.md:43-67](), [.github/ISSUE_TEMPLATE/1-bug.yml:1-3](), [.github/ISSUE_TEMPLATE/2-enh.yml:1-2]()

## Issue Reporting Requirements

The project uses GitHub's YAML-based issue forms to standardize bug reports and enhancement proposals. Both templates enforce mandatory due diligence requirements before submission.

### Due Diligence Checklist

Before opening any issue, contributors must complete the following steps:

| Requirement | Description |
|------------|-------------|
| **Read Contributing Guidelines** | Review the `CONTRIBUTING.md` file containing technical notes on contributing |
| **Review Tutorials** | Go through official tutorials and documentation |
| **Study API Documentation** | Consult API docs to ensure the feature doesn't already exist |
| **Search Issues** | Use GitHub Issues search to see if the issue was recently closed or fixed |
| **Search Discussions** | Check GitHub Discussions for prior questions |

Both issue templates include pre-checked markdown acknowledgments that contributors must agree to:

```markdown
- [x] I agree to follow this project's Contributing Guidelines
- [x] I verify my due dilligence—I have went through the tutorials and API docs...
```

**Sources:** [CONTRIBUTING.md:4-8](), [.github/ISSUE_TEMPLATE/1-bug.yml:9-21](), [.github/ISSUE_TEMPLATE/2-enh.yml:11-21]()

## Bug Report Structure

The bug report template at `.github/ISSUE_TEMPLATE/1-bug.yml` provides a structured form with the following required and optional fields:

**Bug Report Template Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIssue["User observes unexpected behavior"]
        StepsText["'I did X then Y'"]
        VersionText["'I am using pandas 1.2'"]
    end

    subgraph "Code Entity Space (.github/ISSUE_TEMPLATE/1-bug.yml)"
        ExpectedField["id: expected<br/>label: Expected behavior"]
        ActualField["id: actual<br/>label: Actual behavior"]
        CodeField["id: code<br/>render: python"]
        StepsField["id: steps<br/>label: Additional info"]
        VersionField["id: versions<br/>label: Software versions"]
    end

    UserIssue --> ExpectedField
    UserIssue --> ActualField
    StepsText --> StepsField
    StepsText --> CodeField
    VersionText --> VersionField
```

### Required Bug Report Fields

| Field ID | Label | Type | Validation | Purpose |
|----------|-------|------|------------|---------|
| `expected` | Expected behavior | textarea | `required: true` | What the contributor expects to happen [1-bug.yml:24-30]() |
| `actual` | Actual behavior | textarea | `required: true` | What actually happened [1-bug.yml:51-57]() |

### Optional Bug Report Fields

| Field ID | Label | Type | Rendering | Purpose |
|----------|-------|------|-----------|---------|
| `code` | Code sample | textarea | `render: python` | Minimal working example (MWE) [1-bug.yml:33-40]() |
| `steps` | Additional info | textarea | plain text | Steps to reproduce, crash traceback, screenshots [1-bug.yml:59-71]() |
| `versions` | Software versions | textarea | plain text | Package versions (backtesting, pandas, numpy, bokeh) [1-bug.yml:73-92]() |

The project maintainers emphasize that bugs are most readily dealt with when accompanied by a **Minimal Working Example (MWE)** and full tracebacks [CONTRIBUTING.md:10-16]().

**Sources:** [CONTRIBUTING.md:10-21](), [.github/ISSUE_TEMPLATE/1-bug.yml:23-92]()

## Enhancement Proposal Structure

The enhancement proposal template at `.github/ISSUE_TEMPLATE/2-enh.yml` focuses on new feature requests:

### Enhancement Proposal Fields

| Field ID | Label | Type | Validation | Purpose |
|----------|-------|------|------------|---------|
| `expected` | Enhancement description | textarea | `required: true` | Description of the desired feature [2-enh.yml:23-30]() |
| `code` | Code sample | textarea | `required: false` | Code snippet relevant to the new feature [2-enh.yml:32-39]() |
| `steps` | Additional info, images | textarea | `required: false` | Extra information or interesting context [2-enh.yml:41-48]() |

**Sources:** [.github/ISSUE_TEMPLATE/2-enh.yml:23-48]()

## Development Workflow

### Environment Setup

To install a developmental version of the project, follow these steps:

1. Fork the project on GitHub [CONTRIBUTING.md:46-52]().
2. Clone your fork locally [CONTRIBUTING.md:48]().
3. Install with development dependencies:
   ```bash
   pip install -e '.[doc,test,dev]'
   ```
   [CONTRIBUTING.md:50]()

### Testing and Quality Assurance

Before submitting a Pull Request (PR), contributors must ensure the following checks pass:

**QA Workflow Mapping**

```mermaid
graph LR
    subgraph "Developer Actions"
        WriteCode["Modify backtesting/"]
        WriteTest["Modify backtesting/test/"]
    end

    subgraph "Validation Commands"
        RunPytest["python -m backtesting.test"]
        RunFlake8["flake8 backtesting"]
        RunMypy["mypy backtesting"]
    end

    subgraph "Requirement Files"
        ContribFile["CONTRIBUTING.md"]
    end

    WriteCode --> RunPytest
    WriteTest --> RunPytest
    WriteCode --> RunFlake8
    WriteCode --> RunMypy
    ContribFile -.->|"Defines QA rules"| RunPytest
    ContribFile -.->|"Defines style rules"| RunFlake8
```

| Check | Command | Purpose |
|-------|---------|---------|
| **Unit Tests** | `python -m backtesting.test` | Ensure existing and new functionality works [CONTRIBUTING.md:55-61]() |
| **Linting** | `flake8 backtesting` | Ensure idiomatic code style is respected [CONTRIBUTING.md:63-65]() |
| **Type Checking** | `mypy backtesting` | Verify static type hints [CONTRIBUTING.md:66]() |

### Pull Request Requirements

*   **Tests**: Every new feature must be accompanied by a unit test [CONTRIBUTING.md:85]().
*   **Commits**: Use explicit commit messages (inspired by NumPy's workflow) [CONTRIBUTING.md:82-83]().
*   **Documentation**: All documentation (except Jupyter Notebooks) is generated from `pdoc`-compatible markdown docstrings in the code [CONTRIBUTING.md:71-72]().

**Sources:** [CONTRIBUTING.md:55-90]()

## Best Practices for Contributions

### Code Style
The project follows standard Python idioms. Contributors should review existing tests in the `backtesting/test` directory to understand the expected testing patterns [CONTRIBUTING.md:58]().

### Reporting Bugs Effectively
*   Use triple-backtick fenced code blocks for code and tracebacks [CONTRIBUTING.md:18-27]().
*   Use the "Post Preview" function before submitting to GitHub [CONTRIBUTING.md:28]().
*   Submit **full** tracebacks rather than snippets [CONTRIBUTING.md:16]().

### Reviewing
Contributors are encouraged to help review existing PRs that they wish to see included in the project [CONTRIBUTING.md:87]().

**Sources:** [CONTRIBUTING.md:10-30](), [CONTRIBUTING.md:87]()

---

# Page: Code Coverage & Quality

# Code Coverage & Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codecov.yml](.codecov.yml)
- [LICENSE.md](LICENSE.md)
- [backtesting/autoscale_cb.js](backtesting/autoscale_cb.js)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This page documents the code quality assurance processes, tools, and practices implemented in the `backtesting.py` project. It covers code style enforcement, static type checking, coverage measurement, and continuous integration workflows.

## Overview of Quality Assurance Tools

The project leverages standard Python tooling to ensure code reliability and maintainability. These dependencies are categorized in `setup.py` under the `dev` and `test` extra requirements [setup.py:46-57]().

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `flake8` | Style checking and linting | `setup.cfg` [setup.cfg:1-11]() |
| `mypy` | Static type checking | `setup.cfg` [setup.cfg:13-16]() |
| `coverage` | Code coverage measurement | `setup.cfg` [setup.cfg:18-35]() |
| `codecov` | Coverage reporting and visualization | `.codecov.yml` [.codecov.yml:1-16]() |

Sources: [setup.py:46-57](), [setup.cfg:1-35](), [.codecov.yml:1-16]()

## Linting and Style Enforcement

### Flake8 Configuration
The project uses `flake8` to enforce a consistent coding style with a maximum line length of 120 characters [setup.cfg:6-6](). Specific directories such as `.git`, `__pycache__`, and `doc/examples` are excluded from linting [setup.cfg:7-11]().

**Ignored Rules:**
- `F824`: Unused `nonlocal` variables [setup.cfg:2-5]().
- `W503`/`W504`: Line breaks before or after binary operators [setup.cfg:3-5]().

### Static Type Checking
`mypy` is used to validate type hints. The configuration ensures that redundant casts and unused ignores are flagged as warnings to keep the type-hinting clean [setup.cfg:14-15](). It is configured to ignore missing imports for third-party libraries that may not provide type stubs [setup.cfg:16-16]().

Sources: [setup.cfg:1-17]()

## Code Coverage

Backtesting.py maintains high testing standards by tracking how much of the codebase is executed during the test suite.

### Coverage Configuration
The `coverage` tool is configured to handle both `multiprocessing` and `thread` concurrency, which is essential for the `Backtest.optimize` methods that utilize parallel processing [setup.cfg:19-20]().

**Coverage Scope:**
- **Sources:** Includes the `backtesting` package and `doc/examples` [setup.cfg:22-24]().
- **Exclusions:** Patterns such as `raise`, `except`, and `warnings.warn` are excluded from the report as they often represent unreachable defensive code or standard error handling [setup.cfg:28-35]().

### Code Entity to Quality Tool Mapping

The following diagram bridges the relationship between code entities and the quality tools that inspect them.

```mermaid
graph LR
    subgraph "Code Entities"
        pkg["backtesting/"]
        examples["doc/examples/"]
        setup["setup.py"]
        version["backtesting/_version.py"]
    end

    subgraph "Quality Tools"
        F8["flake8"]
        MP["mypy"]
        CV["coverage"]
    end

    pkg --> F8
    pkg --> MP
    pkg --> CV
    
    examples --> CV
    setup --> F8
    
    subgraph "Exclusion Logic"
        CV_EX["coverage:report exclude_lines"]
        F8_EX["flake8 exclude"]
    end

    CV_EX -.-> pkg
    F8_EX -.-> examples
    F8_EX -.-> version
```

Sources: [setup.cfg:7-11](), [setup.cfg:22-24](), [setup.cfg:28-35](), [setup.py:31-32]()

## Coverage Targets and Codecov

The project uses `.codecov.yml` to define strict status checks for Pull Requests.

- **Range:** Coverage is visualized on a scale from 75% to 95% [.codecov.yml:3-3]().
- **Patch Target:** New code (the "patch") must have at least 90% coverage [.codecov.yml:6-8]().
- **Project Target:** The overall project coverage must not drop by more than 5% (threshold) [.codecov.yml:9-12]().

A specific fix is implemented for `__init__.py` pathing issues within the Codecov environment [.codecov.yml:14-15]().

Sources: [.codecov.yml:1-16]()

## Quality Assurance Workflow

The quality assurance process is integrated into the development lifecycle, from local environment setup to remote CI.

### Local Development Setup
Developers install the necessary tools using the `dev` and `test` extras defined in `setup.py`:
```bash
pip install -e .[dev,test]
```
This installs `matplotlib`, `scikit-learn`, `sambo`, `tqdm` for testing, and `flake8`, `coverage`, `mypy` for quality checks [setup.py:46-57]().

### Data Flow for Quality Metrics

```mermaid
flowchart TD
    subgraph "Execution Phase"
        test_suite["test_suite: backtesting.test"]
        run_cmd["coverage run"]
    end

    subgraph "Analysis Phase"
        lint_cmd["flake8 & mypy"]
        report_cmd["coverage report"]
    end

    subgraph "Persistence Phase"
        version_file["backtesting/_version.py"]
        cov_file[".coverage"]
    end

    test_suite --> run_cmd
    run_cmd --> cov_file
    cov_file --> report_cmd
    lint_cmd --> report_cmd
    
    subgraph "CI Upload"
        codecov_upload["Codecov Status Check"]
    end
    
    report_cmd --> codecov_upload
```

Sources: [setup.py:30-32](), [setup.py:59-59](), [setup.cfg:18-35](), [.codecov.yml:1-12]()

## JavaScript Quality
While primarily a Python project, `backtesting.py` includes custom JavaScript for Bokeh integration, specifically for autoscaling the plot ranges. The file `backtesting/autoscale_cb.js` implements a `_bt_scale_range` function on the `window` object and uses a `setTimeout` (50ms) to debounce scaling calculations when the `x_range` changes [backtesting/autoscale_cb.js:1-35](). This code adheres to `"use strict"` standards [backtesting/autoscale_cb.js:3-21]().

Sources: [backtesting/autoscale_cb.js:1-36]()

---

# Page: API Reference Quick Links

# API Reference Quick Links

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/_plotting.py](backtesting/_plotting.py)
- [backtesting/_stats.py](backtesting/_stats.py)
- [backtesting/_util.py](backtesting/_util.py)
- [backtesting/backtesting.py](backtesting/backtesting.py)
- [backtesting/lib.py](backtesting/lib.py)

</details>



This page provides organized quick reference links to all public classes, methods, and functions in backtesting.py. Each entry includes the file location and line numbers for direct code lookup.

For detailed explanations of core concepts, see [Core Components](#2). For strategy development guidance, see [Strategy Development](#3). For examples and tutorials, see [Quick Start Guide](#1.2).

---

## Core API Overview

The following diagram maps user-facing API concepts to their concrete implementations in the codebase:

```mermaid
graph TB
    subgraph "User Entry Points"
        UserBacktest["Backtest class<br/>(main orchestrator)"]
        UserStrategy["Strategy class<br/>(user subclasses)"]
    end
    
    subgraph "Backtest Methods [backtesting.py:1096-1564]"
        BT_init["__init__()<br/>line 1180"]
        BT_run["run()<br/>line 1256"]
        BT_optimize["optimize()<br/>line 1371"]
        BT_plot["plot()<br/>line 1562"]
    end
    
    subgraph "Strategy Methods [backtesting.py:40-323]"
        S_init["init()<br/>line 182"]
        S_next["next()<br/>line 197"]
        S_I["I()<br/>line 77"]
        S_buy["buy()<br/>line 216"]
        S_sell["sell()<br/>line 239"]
    end
    
    subgraph "Strategy Properties [backtesting.py:270-323]"
        S_data["data<br/>line 276"]
        S_equity["equity<br/>line 271"]
        S_position["position<br/>line 305"]
        S_orders["orders<br/>line 310"]
        S_trades["trades<br/>line 315"]
        S_closed_trades["closed_trades<br/>line 320"]
    end
    
    UserBacktest --> BT_init
    UserBacktest --> BT_run
    UserBacktest --> BT_optimize
    UserBacktest --> BT_plot
    
    UserStrategy --> S_init
    UserStrategy --> S_next
    UserStrategy --> S_I
    UserStrategy --> S_buy
    UserStrategy --> S_sell
    
    UserStrategy --> S_data
    UserStrategy --> S_equity
    UserStrategy --> S_position
    UserStrategy --> S_orders
    UserStrategy --> S_trades
    UserStrategy --> S_closed_trades
```

**Sources:** [backtesting/backtesting.py:40-1564]()

---

## Core Classes Reference

### Backtest Class

Primary class for running backtests. Initialize with data and strategy, then call `run()` or `optimize()`.

| Method/Property | Line Numbers | Purpose |
|----------------|--------------|---------|
| `__init__(data, strategy, ...)` | [backtesting/backtesting.py:1180-1254]() | Initialize backtest with OHLC data and Strategy class |
| `run(**kwargs)` | [backtesting/backtesting.py:1256-1369]() | Run backtest with strategy parameters, returns statistics Series |
| `optimize(*, maximize, method, ...)` | [backtesting/backtesting.py:1371-1564]() | Optimize strategy parameters using grid search or SAMBO |
| `plot(**kwargs)` | [backtesting/backtesting.py:1562-1564]() | Plot backtest results with Bokeh |

**Key Parameters:**
- `cash`: Initial capital (default: 10,000)
- `commission`: Commission rate or callable (default: 0.0)
- `margin`: Margin requirement ratio (default: 1.0)
- `trade_on_close`: Fill market orders on current bar close (default: False)
- `hedging`: Allow simultaneous long/short positions (default: False)
- `exclusive_orders`: Each new order closes previous position (default: False)

**Sources:** [backtesting/backtesting.py:1096-1564]()

---

### Strategy Class

Abstract base class for trading strategies. Users subclass and implement `init()` and `next()`.

```mermaid
graph LR
    subgraph "Strategy Lifecycle"
        A["__init__<br/>(internal)"]
        B["init()<br/>User implements<br/>line 182"]
        C["next()<br/>User implements<br/>line 197"]
    end
    
    subgraph "Available in init()"
        D["self.I()<br/>Declare indicators<br/>line 77"]
        E["self.data<br/>Full OHLC arrays<br/>line 276"]
    end
    
    subgraph "Available in next()"
        F["self.buy()<br/>line 216"]
        G["self.sell()<br/>line 239"]
        H["self.data<br/>Up to current bar<br/>line 276"]
        I["self.position<br/>line 305"]
        J["self.orders<br/>line 310"]
        K["self.trades<br/>line 315"]
    end
    
    A --> B
    B --> C
    B -.->|"called once"| D
    B -.->|"called once"| E
    C -.->|"called every bar"| F
    C -.->|"called every bar"| G
    C -.->|"called every bar"| H
    C -.->|"called every bar"| I
    C -.->|"called every bar"| J
    C -.->|"called every bar"| K
```

| Method/Property | Line Numbers | Purpose |
|----------------|--------------|---------|
| `init()` | [backtesting/backtesting.py:182-194]() | Initialize strategy, declare indicators (called once) |
| `next()` | [backtesting/backtesting.py:197-210]() | Trading logic for each bar (called every iteration) |
| `I(func, *args, **kwargs)` | [backtesting/backtesting.py:77-179]() | Declare and register indicator |
| `buy(*, size, limit, stop, sl, tp, tag)` | [backtesting/backtesting.py:216-237]() | Place long order |
| `sell(*, size, limit, stop, sl, tp, tag)` | [backtesting/backtesting.py:239-268]() | Place short order |
| `data` property | [backtesting/backtesting.py:276-302]() | Access OHLC data and custom columns |
| `equity` property | [backtesting/backtesting.py:271-273]() | Current account equity (cash + assets) |
| `position` property | [backtesting/backtesting.py:305-307]() | Current position (Position instance) |
| `orders` property | [backtesting/backtesting.py:310-312]() | List of pending orders |
| `trades` property | [backtesting/backtesting.py:315-317]() | List of active trades |
| `closed_trades` property | [backtesting/backtesting.py:320-322]() | List of settled trades |

**Sources:** [backtesting/backtesting.py:40-323]()

---

### Order Class

Represents a placed order (created via `Strategy.buy()` or `Strategy.sell()`).

| Method/Property | Line Numbers | Purpose |
|----------------|--------------|---------|
| `cancel()` | [backtesting/backtesting.py:453-463]() | Cancel this order |
| `size` property | [backtesting/backtesting.py:468-476]() | Order size (negative for short) |
| `limit` property | [backtesting/backtesting.py:479-487]() | Limit price (None for market orders) |
| `stop` property | [backtesting/backtesting.py:490-497]() | Stop price for stop orders |
| `sl` property | [backtesting/backtesting.py:500-506]() | Stop-loss price for resulting trade |
| `tp` property | [backtesting/backtesting.py:509-515]() | Take-profit price for resulting trade |
| `tag` property | [backtesting/backtesting.py:522-527]() | User-defined tag for tracking |
| `is_long` property | [backtesting/backtesting.py:534-536]() | True if order is long |
| `is_short` property | [backtesting/backtesting.py:539-541]() | True if order is short |
| `is_contingent` property | [backtesting/backtesting.py:544-557]() | True if this is SL/TP bracket order |

**Sources:** [backtesting/backtesting.py:403-558]()

---

### Trade Class

Represents an executed position (created when Order is filled).

| Method/Property | Line Numbers | Purpose |
|----------------|--------------|---------|
| `close(portion=1.)` | [backtesting/backtesting.py:590-596]() | Close portion of this trade |
| `size` property | [backtesting/backtesting.py:601-603]() | Trade size (negative for short) |
| `entry_price` property | [backtesting/backtesting.py:606-608]() | Entry price |
| `exit_price` property | [backtesting/backtesting.py:611-613]() | Exit price (None if still active) |
| `entry_bar` property | [backtesting/backtesting.py:616-618]() | Bar index when entered |
| `exit_bar` property | [backtesting/backtesting.py:621-626]() | Bar index when exited (None if active) |
| `entry_time` property | [backtesting/backtesting.py:652-654]() | Datetime when entered |
| `exit_time` property | [backtesting/backtesting.py:657-661]() | Datetime when exited (None if active) |
| `tag` property | [backtesting/backtesting.py:629-639]() | User-defined tag inherited from Order |
| `is_long` property | [backtesting/backtesting.py:664-666]() | True if trade is long |
| `is_short` property | [backtesting/backtesting.py:669-671]() | True if trade is short |
| `pl` property | [backtesting/backtesting.py:674-680]() | Profit/loss in cash units |
| `pl_pct` property | [backtesting/backtesting.py:683-690]() | Profit/loss in percent |
| `value` property | [backtesting/backtesting.py:693-696]() | Trade value (size × price) |
| `sl` property (get/set) | [backtesting/backtesting.py:701-713]() | Stop-loss price (writable) |
| `tp` property (get/set) | [backtesting/backtesting.py:716-728]() | Take-profit price (writable) |

**Sources:** [backtesting/backtesting.py:560-741]()

---

### Position Class

Aggregates all active trades into a single position view.

| Method/Property | Line Numbers | Purpose |
|----------------|--------------|---------|
| `close(portion=1.)` | [backtesting/backtesting.py:388-393]() | Close portion of all active trades |
| `size` property | [backtesting/backtesting.py:363-365]() | Net position size (negative if short) |
| `pl` property | [backtesting/backtesting.py:368-370]() | Total unrealized P&L |
| `pl_pct` property | [backtesting/backtesting.py:373-376]() | Total unrealized P&L in percent |
| `is_long` property | [backtesting/backtesting.py:379-381]() | True if net position is long |
| `is_short` property | [backtesting/backtesting.py:384-386]() | True if net position is short |

**Sources:** [backtesting/backtesting.py:346-397]()

---

## Data Access API

The following diagram shows how data flows from DataFrames to Strategy code:

```mermaid
graph TB
    subgraph "Input Data"
        DF["pd.DataFrame<br/>OHLC + custom cols"]
    end
    
    subgraph "Internal Wrapper [_util.py]"
        DataObj["_Data class<br/>line 156-241"]
        ArrayObj["_Array class<br/>line 96-150"]
    end
    
    subgraph "Strategy Access [backtesting.py:276-302]"
        DataProp["self.data"]
        OHLC["data.Open<br/>data.High<br/>data.Low<br/>data.Close<br/>data.Volume"]
        CustomCols["data.CustomColumn<br/>(any additional columns)"]
        Index["data.index<br/>(datetime/range index)"]
        PipProp["data.pip<br/>(smallest price unit)"]
        SeriesAccessor["array.s<br/>(pandas Series view)"]
        DFAccessor["data.df<br/>(pandas DataFrame view)"]
    end
    
    DF --> DataObj
    DataObj --> DataProp
    DataProp --> OHLC
    DataProp --> CustomCols
    DataProp --> Index
    DataProp --> PipProp
    OHLC --> SeriesAccessor
    DataProp --> DFAccessor
```

| Access Pattern | Description | Example |
|----------------|-------------|---------|
| `self.data.Close` | NumPy array of Close prices | `self.data.Close[-1]` (last close) |
| `self.data.Close.s` | Pandas Series view | `self.data.Close.s.rolling(20).mean()` |
| `self.data.df` | Full DataFrame view | `self.data.df.resample('1H').agg(...)` |
| `self.data.index` | DateTime/Range index | `self.data.index[-1]` (last timestamp) |
| `self.data.pip` | Smallest price unit | `sl = price - 10 * self.data.pip` |
| `self.data.CustomCol` | Access custom columns | `self.data.Sentiment[-5:]` |

**In `init()`:** All arrays have full length for vectorized indicator computation.  
**In `next()`:** Arrays are limited to current bar index, simulating gradual revelation.

**Sources:** [backtesting/backtesting.py:276-302](), [backtesting/_util.py:96-241]()

---

## Indicator Declaration API

| Method | Line Numbers | Purpose |
|--------|--------------|---------|
| `Strategy.I(func, *args, **kwargs)` | [backtesting/backtesting.py:77-179]() | Declare indicator with automatic revelation |

**Key Parameters:**
- `func`: Callable that returns indicator array(s)
- `name`: Override label in plot legend
- `plot`: Plot indicator (default: True)
- `overlay`: Plot on price chart vs separate panel (default: auto-detect)
- `color`: Line color (hex or X11 name)
- `scatter`: Use scatter markers instead of lines (default: False)

**Sources:** [backtesting/backtesting.py:77-179]()

---

## Optimization API

| Method Parameter | Type | Purpose |
|-----------------|------|---------|
| `maximize` | str or callable | Metric to maximize (default: 'SQN') |
| `method` | str | 'grid' or 'sambo' (default: 'grid') |
| `max_tries` | int or float | Max evaluations (int) or fraction of grid (0-1) |
| `constraint` | callable | Function that accepts params dict, returns bool |
| `return_heatmap` | bool | Return MultiIndex Series of all results (default: False) |
| `return_optimization` | bool | Return raw OptimizeResult (sambo only, default: False) |
| `random_state` | int | Random seed for reproducibility |
| `**kwargs` | - | Strategy parameters as sequences of values |

**Sources:** [backtesting/backtesting.py:1371-1564]()

---

## Utility Functions (lib.py)

### Signal Detection

| Function | Line Numbers | Purpose |
|----------|--------------|---------|
| `crossover(s1, s2)` | [backtesting/lib.py:96-115]() | True if s1 crossed above s2 |
| `cross(s1, s2)` | [backtesting/lib.py:84-93]() | True if s1 and s2 crossed (any direction) |
| `barssince(condition, default=np.inf)` | [backtesting/lib.py:73-81]() | Bars since condition was last True |
| `quantile(series, quantile=None)` | [backtesting/lib.py:150-171]() | Quantile rank or value of series |

**Sources:** [backtesting/lib.py:73-171]()

### Multi-Timeframe Analysis

| Function | Line Numbers | Purpose |
|----------|--------------|---------|
| `resample_apply(rule, func, series, *args, **kwargs)` | [backtesting/lib.py:207-335]() | Apply indicator on resampled timeframe |

**Sources:** [backtesting/lib.py:207-335]()

### Data Aggregation Constants

| Constant | Line Numbers | Purpose |
|----------|--------------|---------|
| `OHLCV_AGG` | [backtesting/lib.py:34-45]() | Dictionary for resampling OHLCV data |
| `TRADES_AGG` | [backtesting/lib.py:47-64]() | Dictionary for aggregating trades |

**Sources:** [backtesting/lib.py:34-64]()

### Statistics Computation

| Function | Line Numbers | Purpose |
|----------|--------------|---------|
| `compute_stats(*, stats, data, trades=None, risk_free_rate=0.)` | [backtesting/lib.py:174-204]() | Recompute metrics for trade subset |

**Sources:** [backtesting/lib.py:174-204]()

---

## Extension Classes (lib.py)

### SignalStrategy

Base class for vectorized signal-based strategies.

| Method | Line Numbers | Purpose |
|--------|--------------|---------|
| `set_signal(entry_size, exit_portion=None, *, plot=True)` | [backtesting/lib.py:400-425]() | Set entry/exit signal arrays |

**Sources:** [backtesting/lib.py:375-444]()

### TrailingStrategy

Base class with automatic trailing stop-loss functionality.

| Method | Line Numbers | Purpose |
|--------|--------------|---------|
| `set_atr_periods(periods=100)` | [backtesting/lib.py:466-474]() | Set ATR lookback period |
| `set_trailing_sl(n_atr=6)` | [backtesting/lib.py:476-481]() | Set trailing SL as multiple of ATR |
| `set_trailing_pct(pct=0.05)` | [backtesting/lib.py:483-494]() | Set trailing SL as percentage |

**Sources:** [backtesting/lib.py:447-507]()

### FractionalBacktest

Backtest variant supporting fractional share trading (e.g., cryptocurrencies).

**Sources:** [backtesting/lib.py:509-559]()

### MultiBacktest

Run same strategy across multiple instruments in parallel.

| Method | Line Numbers | Purpose |
|--------|--------------|---------|
| `__init__(df_list, strategy_cls, **kwargs)` | [backtesting/lib.py:581-584]() | Initialize with list of DataFrames |
| `run(**kwargs)` | [backtesting/lib.py:586-604]() | Run strategy on all datasets, return DataFrame |
| `optimize(**kwargs)` | [backtesting/lib.py:618-635]() | Optimize across all datasets, return heatmap DataFrame |

**Sources:** [backtesting/lib.py:568-635]()

---

## Visualization API

### Main Plot Function

| Function | Line Numbers | Purpose |
|----------|--------------|---------|
| `plot(*, results, df, indicators, ...)` | [backtesting/_plotting.py:190-718]() | Generate interactive Bokeh plots |

**Sources:** [backtesting/_plotting.py:190-718]()

### Heatmap Plotting

| Function | Line Numbers | Purpose |
|----------|--------------|---------|
| `plot_heatmaps(heatmap, agg, ncols, ...)` | [backtesting/lib.py:118-147]() | Plot optimization heatmaps |
| `plot_heatmaps(heatmap, agg, ncols, ...)` (internal) | [backtesting/_plotting.py:721-785]() | Internal implementation |

**Sources:** [backtesting/lib.py:118-147](), [backtesting/_plotting.py:721-785]()

### Bokeh Output Control

| Function | Line Numbers | Purpose |
|----------|--------------|---------|
| `set_bokeh_output(notebook=False)` | [backtesting/_plotting.py:63-70]() | Set output to notebook or file |

**Sources:** [backtesting/_plotting.py:63-70]()

---

## Statistics & Metrics

The `pd.Series` returned by `Backtest.run()` contains performance metrics computed in `_stats.py`.

### Special Keys in Results

| Key | Type | Description |
|-----|------|-------------|
| `_strategy` | Strategy | Strategy instance with indicators |
| `_equity_curve` | DataFrame | Equity, drawdown, duration columns |
| `_trades` | DataFrame | All closed trades with details |

**Trade DataFrame Columns:**
- `Size`: Trade size (negative for short)
- `EntryBar`, `ExitBar`: Bar indices [backtesting/_stats.py:63-64]()
- `EntryPrice`, `ExitPrice`: Execution prices [backtesting/_stats.py:65-66]()
- `PnL`: Profit/loss in currency units [backtesting/_stats.py:69]()
- `ReturnPct`: Return as percentage [backtesting/_stats.py:71]()
- `EntryTime`, `ExitTime`: Timestamps [backtesting/_stats.py:72-73]()
- `Duration`: Time in trade [backtesting/_stats.py:75]()
- `Tag`: User-defined tag (if set) [backtesting/_stats.py:76]()

**Sources:** [backtesting/_stats.py:1-170]()

---

## Internal Components Reference

### _Broker Class

Internal order execution simulator.

| Method | Line Numbers | Purpose |
|--------|--------------|---------|
| `new_order(...)` | [backtesting/backtesting.py:782-830]() | Create and queue new order |
| `next()` | [backtesting/backtesting.py:854-869]() | Process orders, update equity |

**Sources:** [backtesting/backtesting.py:743-1094]()

### _Data Class

Internal optimized data access wrapper.

**Sources:** [backtesting/_util.py:156-241]()

### _Indicator Class

Internal indicator array with metadata.

**Sources:** [backtesting/_util.py:152-153]()

---

**Sources:** [backtesting/backtesting.py:1-1564](), [backtesting/lib.py:1-647](), [backtesting/_plotting.py:1-786](), [backtesting/_stats.py:1-200](), [backtesting/_util.py:1-241]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [backtesting/_plotting.py](backtesting/_plotting.py)
- [backtesting/_stats.py](backtesting/_stats.py)
- [backtesting/_util.py](backtesting/_util.py)
- [backtesting/backtesting.py](backtesting/backtesting.py)
- [backtesting/lib.py](backtesting/lib.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the `backtesting.py` framework. It serves as a technical reference for engineers to understand the internal nomenclature and implementation details.

## Core Domain Terms

### OHLCV
Standard financial data format representing **O**pen, **H**igh, **L**ow, **C**lose, and **V**olume for a given time period (bar). The framework expects a `pandas.DataFrame` with these columns as input to the `Backtest` class [backtesting/backtesting.py:163-164]().

### Indicator
A derived data series (or tuple of series) calculated from OHLC data. In `backtesting.py`, indicators are wrapped in the `_Indicator` class, which extends `_Array` to provide optimized NumPy access while maintaining a link to the original data index [backtesting/_util.py:152-153](). Indicators are declared using the `Strategy.I()` method [backtesting/backtesting.py:77-80]().

### Equity Curve
A time-series representing the total account value (cash + unrealized PnL) over the duration of the backtest. It is returned in the results `pd.Series` under the key `_equity_curve` [backtesting/backtesting.py:530-534]().

### Drawdown
The peak-to-trough decline during a specific period for an investment. The framework tracks `DrawdownPct` and `DrawdownDuration` within the equity curve data [backtesting/_stats.py:47-54]().

---

## Technical Jargon & Internal Classes

### `_Data`
An internal accessor class that wraps the input `pd.DataFrame`. It converts columns into optimized `_Array` (NumPy ndarray) objects for faster access during the backtest loop [backtesting/_util.py:156-168](). It simulates a DataFrame-like API (e.g., `data.Close`) but avoids the overhead of pandas Series indexing [backtesting/_util.py:220-233]().

### `_Broker`
The internal simulation engine responsible for order execution, margin management, and commission calculation. It maintains the current `position` and a list of `trades` [backtesting/backtesting.py:702-710]().

### Warm-up Period
The initial number of bars required for indicators to produce valid (non-NaN) values. The backtest execution is delayed until all declared indicators have at least one valid value [backtesting/_util.py:87-93](). This is handled by `_indicator_warmup_nbars` [backtesting/backtesting.py:120-125]().

### Vectorized vs. Step-based
*   **Vectorized:** Calculations performed on entire arrays at once (e.g., indicator generation in `Strategy.init`).
*   **Step-based:** Logic executed bar-by-bar (e.g., trade logic in `Strategy.next`).

---

## System Mapping: Natural Language to Code

The following diagrams bridge conceptual trading terms to their specific implementations in the `backtesting.py` codebase.

### Data Flow and Accessors
This diagram shows how raw pandas data is transformed into internal optimized structures for strategy consumption.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input CSV/DataFrame"]
        B["Price Series"]
        C["Technical Indicator"]
    end

    subgraph "Code Entity Space"
        A --> D["pd.DataFrame"]
        D --> E["backtesting._util._Data"]
        E --> F["backtesting._util._Array"]
        C --> G["backtesting.backtesting.Strategy.I()"]
        G --> H["backtesting._util._Indicator"]
    end

    F -- "Accessed via" --> I["self.data.Close"]
    H -- "Accessed via" --> J["self.sma"]
```
**Sources:** [backtesting/_util.py:156-168](), [backtesting/backtesting.py:77-80](), [backtesting/_util.py:96-105]()

### Order Execution and Trade Lifecycle
This diagram maps the lifecycle of a trade from strategy command to internal broker execution.

```mermaid
graph LR
    subgraph "Strategy Interface"
        K["self.buy()"]
        L["self.sell()"]
    end

    subgraph "Broker Internals"
        K --> M["_Broker.new_order()"]
        L --> M
        M --> N["backtesting.backtesting.Order"]
        N -- "On Fill" --> O["backtesting.backtesting.Trade"]
        O -- "On Close" --> P["backtesting.backtesting.Position"]
    end

    subgraph "Output Statistics"
        O --> Q["stats._trades"]
        P --> R["stats._equity_curve"]
    end
```
**Sources:** [backtesting/backtesting.py:702-710](), [backtesting/backtesting.py:1022-1030](), [backtesting/backtesting.py:1140-1150]()

---

## Statistical Abbreviations

| Abbreviation | Full Name | Description | Implementation Pointer |
| :--- | :--- | :--- | :--- |
| **PnL / PL** | Profit and Loss | The net gain or loss on a trade or position. | [backtesting/backtesting.py:1165-1170]() |
| **CAGR** | Compound Annual Growth Rate | The mean annual growth rate of an investment over a specified period of time longer than one year. | [backtesting/_stats.py:146-147]() |
| **SQN** | System Quality Number | A measure of the "tradability" of a system developed by Van Tharp. | [backtesting/_stats.py:246-248]() |
| **SL / TP** | Stop-Loss / Take-Profit | Price levels set to automatically close a trade to limit loss or lock in profit. | [backtesting/backtesting.py:1035-1045]() |
| **SAMBO** | - | A model-based optimization method used in `Backtest.optimize`. | [backtesting/backtesting.py:840-845]() |

**Sources:** [backtesting/_stats.py:100-250](), [backtesting/backtesting.py:830-850]()

## Performance Metrics Definitions

### Exposure Time
The percentage of time (in bars) that the strategy had an active market position [backtesting/_stats.py:109]().

### Sharpe Ratio
A measure for calculating risk-adjusted return. It is calculated using annualized return and annualized volatility [backtesting/_stats.py:150]().

### Sortino Ratio
A variation of the Sharpe ratio that only considers downside volatility [backtesting/_stats.py:153]().

### Calmar Ratio
The ratio of annualized return to the maximum drawdown [backtesting/_stats.py:155]().

**Sources:** [backtesting/_stats.py:37-43](), [backtesting/_stats.py:135-158]()