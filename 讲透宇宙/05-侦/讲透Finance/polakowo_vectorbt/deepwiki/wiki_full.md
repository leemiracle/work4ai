# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/docs/assets/stylesheets/extra.css](docs/docs/assets/stylesheets/extra.css)
- [docs/docs/getting-started/features.md](docs/docs/getting-started/features.md)
- [docs/docs/index.md](docs/docs/index.md)
- [setup.py](setup.py)
- [vectorbt/__init__.py](vectorbt/__init__.py)
- [vectorbt/_version.py](vectorbt/_version.py)

</details>



This page introduces vectorbt: what it is, its design philosophy, its main capabilities, and how the codebase is organized into modules. For installation instructions, see [Installation and Setup](#1.1). For a deeper explanation of the vectorized approach and the `ArrayWrapper`/accessor architecture, see [Key Concepts and Architecture](#1.2).

---

## What is vectorbt?

vectorbt is a Python library for quantitative backtesting and financial research. Its central design decision is to represent every strategy instance as a column in a 2D array, so that thousands of strategy configurations can be evaluated simultaneously using vectorized NumPy/Numba operations rather than sequential loops. [README.md:49-50]()

It is the open-source community edition of [VectorBT PRO](https://vectorbt.pro/). The current version is defined in [vectorbt/_version.py:4]().

Key properties:

- **Vectorized-first**: vectorbt "thinks in matrices" and packs thousands of configurations into NumPy arrays, running them all at once. [README.md:47-50]()
- **Numba-accelerated**: the "hot path" of computations is accelerated with Numba, allowing complex logic in pure Python to achieve C-like performance. [docs/docs/index.md:164-166]()
- **Rust-accelerated**: an optional Rust engine provides precompiled kernels for the most performance-critical paths, offering speed without JIT overhead. [README.md:60](), [docs/docs/index.md:166-168]()
- **Pandas-native**: vectorbt provides a Pandas-native API with custom accessors and high-performance operations. [README.md:61]()
- **Composable**: the `.vbt` accessor pattern lets users chain operations directly on pandas objects.

Sources: [README.md:47-50](), [README.md:60-61](), [vectorbt/_version.py:4](), [docs/docs/index.md:164-168]()

---

## Main Features

vectorbt offers a comprehensive set of features for backtesting and quantitative analysis.

| Category | What it provides |
|---|---|
| **Fast, vectorized backtesting** | Built on pandas, NumPy, and Numba for strategy research. [README.md:59]() |
| **Optional Rust engine** | For precompiled speed without JIT overhead. [README.md:60]() |
| **Pandas-native API** | With custom accessors and high-performance operations. [README.md:61]() |
| **Flexible broadcasting** | For multi-asset analysis and large-scale parameter sweeps. [README.md:62]() |
| **Rich indicator ecosystem** | Custom indicators and integrations for TA-Lib, Pandas TA, and more. [README.md:63]() |
| **Portfolio backtesting** | With trade, drawdown, and performance analytics, including QuantStats integration. [README.md:64]() |
| **Signal tooling** | For generation, ranking, mapping, and distribution analysis. [README.md:65]() |
| **Built-in data access** | With preprocessing and synthetic data generation. [README.md:66]() |
| **Robustness testing** | With walk-forward optimization and label generation for ML workflows. [README.md:67]() |
| **Interactive visualization** | With Plotly, Jupyter widgets, and browser-friendly dashboards. [README.md:68]() |
| **Automation tools** | For scheduled updates and Telegram notifications. [README.md:69]() |
| **Composable Python API** | For rapid experimentation and AI agent-driven workflows. [README.md:70]() |

Sources: [README.md:59-70]()

---

## Package Layout

The top-level `vectorbt` package re-exports public symbols from all submodules in [vectorbt/__init__.py:1-38](). The major submodules are:

**Top-level module dependency map**

```mermaid
graph TD
    utils["vectorbt.utils\nConfig, caching, checks,\ndecorators, datetime, schedule"]
    base["vectorbt.base\nArrayWrapper, BaseAccessor,\nreshape_fns, index_fns, combine_fns"]
    generic["vectorbt.generic\nGenericAccessor, nb,\nplotting, stats_builder, plots_builder"]
    data["vectorbt.data\nData, YFData, BinanceData,\nCCXTData, AlpacaData, GBMData, DataUpdater"]
    indicators["vectorbt.indicators\nIndicatorFactory, MA,\nBBANDS, RSI, MACD, etc."]
    signals["vectorbt.signals\nSignalsAccessor, SignalFactory,\ngenerators, nb"]
    records["vectorbt.records\nRecords, MappedArray,\nColumnMapper"]
    portfolio["vectorbt.portfolio\nPortfolio, Orders, Trades,\nPositions, Logs, nb"]
    returns["vectorbt.returns\nReturnsAccessor, metrics, nb,\nQuantStats adapter"]
    labels["vectorbt.labels\ngenerators, nb"]
    messaging["vectorbt.messaging\nTelegramBot"]
    engine["vectorbt._engine\nresolve_engine, RustSupport"]

    utils --> base
    utils --> generic
    base --> generic
    base --> data
    base --> indicators
    base --> signals
    base --> records
    generic --> indicators
    generic --> signals
    generic --> records
    generic --> portfolio
    generic --> returns
    records --> portfolio
    signals --> portfolio
    indicators --> portfolio
    returns --> portfolio
    portfolio --> labels
    messaging --> data
    engine --> generic
    engine --> indicators
    engine --> signals
    engine --> records
    engine --> portfolio
    engine --> returns
    engine --> labels
```

Sources: [vectorbt/__init__.py:1-38]()

---

## Module Descriptions

| Module | Key public classes / functions | Purpose |
|---|---|---|
| `vectorbt.utils` | `Config`, `cached_property`, `cached_method`, `ScheduleManager`, `checks` | Configuration, caching decorators, type checks, scheduling, datetime helpers |
| `vectorbt.base` | `ArrayWrapper`, `BaseAccessor`, `reshape_fns`, `index_fns`, `combine_fns` | Core array/index utilities; bridges NumPy arrays to pandas |
| `vectorbt.generic` | `GenericAccessor`, `Drawdowns`, `Ranges`, `StatsBuilderMixin`, `PlotsBuilderMixin`, `nb` | Generic time-series accessors, Numba rolling ops, stats/plots builder mix-ins |
| `vectorbt.data` | `Data`, `YFData`, `BinanceData`, `CCXTData`, `AlpacaData`, `GBMData`, `DataUpdater` | External and synthetic data download/update |
| `vectorbt.indicators` | `IndicatorFactory`, `MA`, `MSTD`, `BBANDS`, `RSI`, `STOCH`, `MACD`, `ATR`, `OBV` | Indicator pipeline engine and built-in indicators |
| `vectorbt.signals` | `SignalsAccessor`, `SignalFactory`, `generators` | Boolean signal arrays, stop exits, random signal generation |
| `vectorbt.records` | `Records`, `MappedArray`, `ColumnMapper` | Sparse structured-array event storage |
| `vectorbt.portfolio` | `Portfolio`, `Orders`, `Trades`, `EntryTrades`, `ExitTrades`, `Positions`, `Logs` | Portfolio simulation, performance analytics |
| `vectorbt.returns` | `ReturnsAccessor`, `metrics`, `QSAdapter` | Return-series analytics, QuantStats integration |
| `vectorbt.labels` | `LEXLB`, `MEHLB`, `CSCV`, generators | ML label generators |
| `vectorbt.messaging` | `TelegramBot` | Telegram bot for notifications |
| `vectorbt._engine` | `resolve_engine`, `RustSupport` | Engine resolution and dispatch layer for Numba/Rust |

Sources: [vectorbt/__init__.py:12-26]()

---

## Typical Backtesting Pipeline

The following diagram shows the typical data flow through vectorbt's layers for a signal-based backtest.

**Signal-based backtest data flow**

```mermaid
flowchart LR
    A["YFData.download()"] -->|"pd.DataFrame (OHLCV)"| B["vbt.MA.run(price, windows)"]
    B -->|"MA instances (MultiIndex cols)"| C["ma_crossed_above / ma_crossed_below"]
    C -->|"entries / exits bool DataFrame"| D["Portfolio.from_signals()"]
    D -->|"Portfolio object"| E["pf.stats()"]
    D -->|"Portfolio object"| F["pf.trades.expectancy()"]
    D -->|"Portfolio object"| G["pf.plot()"]
```

Sources: [README.md:117-128]()

---

## The `.vbt` Accessor Pattern

Almost every pandas Series and DataFrame in vectorbt can be extended with the `.vbt` accessor, registered through pandas' extension mechanism. This accessor provides a namespaced entry point to all vectorbt-specific operations without shadowing the native pandas API. [docs/docs/getting-started/features.md:9]()

**`.vbt` accessor class hierarchy**

```mermaid
graph TD
    BaseAccessor["BaseAccessor\n(vectorbt.base.accessors)"]
    GenericAccessor["GenericAccessor\n(vectorbt.generic.accessors)"]
    SignalsAccessor["SignalsAccessor\n(vectorbt.signals.accessors)"]
    ReturnsAccessor["ReturnsAccessor\n(vectorbt.returns.accessors)"]
    OHLCVAccessor["OHLCVAccessor\n(vectorbt.ohlcv_accessors)"]

    BaseAccessor --> GenericAccessor
    GenericAccessor --> SignalsAccessor
    GenericAccessor --> ReturnsAccessor
    GenericAccessor --> OHLCVAccessor
```

Usage:
- `price.vbt.plot()` — line chart via `GenericAccessor`
- `mask.vbt.signals.generate_exits(...)` — exit signal generation via `SignalsAccessor`
- `returns.vbt.returns.sharpe_ratio()` — Sharpe ratio via `ReturnsAccessor`
- `df.vbt.concat(...)` — column concatenation via `BaseAccessor`

Sources: [docs/docs/getting-started/features.md:9]()

---

## ArrayWrapper: The Core Data Bridge

`ArrayWrapper` (in `vectorbt.base.array_wrapper`) is the central object for attaching pandas metadata (index, columns, frequency, grouping) to raw NumPy arrays. Nearly every stateful object in vectorbt — `Portfolio`, `Records`, `MappedArray`, indicator instances — carries a `.wrapper` attribute of type `ArrayWrapper`.

**`ArrayWrapper` usage across subsystems**

```mermaid
graph LR
    np_array["numpy ndarray\n(raw computation output)"]
    ArrayWrapper["ArrayWrapper\n.index / .columns / .freq\n.wrap() / .wrap_reduced()"]
    Portfolio["Portfolio\n.wrapper"]
    Records["Records\n.wrapper"]
    MappedArray["MappedArray\n.wrapper"]
    IndicatorInstance["Indicator instance\n.wrapper"]

    np_array --> ArrayWrapper
    ArrayWrapper --> Portfolio
    ArrayWrapper --> Records
    ArrayWrapper --> MappedArray
    ArrayWrapper --> IndicatorInstance
```

Sources: [vectorbt/base/array_wrapper.py:1-869]() (conceptual, specific lines vary)

---

## Performance Model

vectorbt achieves high throughput through three complementary mechanisms:

1.  **Vectorization** — indicator calculations and signal comparisons run on entire 2D arrays at once (NumPy broadcasting). Multiple parameter combinations become extra columns. [docs/docs/index.md:150-155]()
2.  **Numba JIT compilation** — path-dependent logic (order execution, rolling functions, signal scanning) is compiled with `@njit` to native machine code. [docs/docs/index.md:164-166]()
3.  **Rust Engine** — an optional Rust engine provides precompiled kernels for the most performance-critical paths, offering speed without JIT overhead. [docs/docs/index.md:166-168]()
4.  **Caching** — `IndicatorFactory` supports `cache_func` for shared pre-computation, `run_unique` to deduplicate repeated parameter combinations, and `cached_property`/`cached_method` decorators throughout the library for lazy, memoized attribute access.

Sources: [docs/docs/index.md:150-155](), [docs/docs/index.md:164-168](), [vectorbt/indicators/factory.py:796-947]()

---

## Related Pages

| Topic | Page |
|---|---|
| Installation options, Docker, pip extras | [Installation and Setup](#1.1) |
| Vectorized approach, `ArrayWrapper`, accessor architecture | [Key Concepts and Architecture](#1.2) |
| Data download and update classes | [Data Management](#2) |
| `IndicatorFactory` in depth | [IndicatorFactory System](#3.1) |
| `Portfolio` simulation modes | [Portfolio Class and Simulation Modes](#5.1) |
| `Records`, `MappedArray`, `Orders`, `Trades` | [Records and Analysis](#6) |
| `.vbt` accessors, `ArrayWrapper`, `reshape_fns` | [Generic Utilities and Base Layer](#7) |
| Example notebooks | [Examples and Applications](#9) |

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/docs/getting-started/installation.md](docs/docs/getting-started/installation.md)
- [docs/mkdocs.yml](docs/mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [rust/pyproject.toml](rust/pyproject.toml)
- [setup.py](setup.py)
- [vectorbt/__init__.py](vectorbt/__init__.py)

</details>



This page provides comprehensive instructions for installing and configuring vectorbt, including optional dependency groups, Python version requirements, and basic import conventions. vectorbt is a high-performance Python library for quantitative finance and backtesting that requires proper environment configuration for optimal performance.

For information about using vectorbt after installation, see [Key Concepts and Architecture](#1.2).

## Installation Methods

### Basic Python Installation

vectorbt can be installed using pip:

```bash
pip install -U vectorbt
```

This installs the core dependencies required for vectorized backtesting operations.

**Requirements:**
- Python 3.11, 3.12, 3.13, or 3.14.
- pip package manager
- Compatible NumPy and Numba versions

**Verification:**
```python
import vectorbt as vbt
print(vbt.__version__)
```

Sources: [pyproject.toml:14](), [vectorbt/__init__.py:6-9]()

### Docker Installation (Recommended)

For a complete environment with all dependencies pre-configured, use the official Docker image. For example, to run the full version:

```bash
docker run --rm -p 8888:8888 -v "$PWD":/home/jovyan/work polakowo/vectorbt:latest-full
```
This command pulls the latest `polakowo/vectorbt:latest-full` image from Docker Hub. It then starts a container running a Jupyter server and exposes it on host port 8888. Visiting `http://127.0.0.1:8888/?token=<token>` in a browser opens JupyterLab, where `<token>` is the secret token printed in the console. [docs/docs/getting-started/installation.md:33-45]()

There are four types of images available:
- `polakowo/vectorbt:latest`: Vanilla version with core dependencies.
- `polakowo/vectorbt:latest-rust`: Includes the Rust engine.
- `polakowo/vectorbt:latest-full`: Includes all optional integrations (TA-Lib, Pandas TA, etc.).
- `polakowo/vectorbt:latest-full-rust`: Includes all optional integrations and the Rust engine. [docs/docs/getting-started/installation.md:51-55]()

Each Docker image is based on `jupyter/scipy-notebook` and comes with a Jupyter environment, vectorbt, and other scientific packages installed. [docs/docs/getting-started/installation.md:57-58]()

**Docker Image Architecture:**

```mermaid
graph TD
    base["jupyter/scipy-notebook"] --> setup["Environment Setup"]
    setup --> talib_install["TA-Lib C Library Installation (if full)"]
    talib_install --> vbt_install["vectorbt Installation"]
    vbt_install --> jupyter_config["Jupyter Lab Extensions"]
    jupyter_config --> final["Ready Container"]
    
    subgraph "Installation Steps"
        talib_install --> script1["scripts/install-talib.sh"]
        vbt_install --> pip1["pip install .[full]"]
        jupyter_config --> script2["scripts/install-labextensions.sh"]
    end
    
    subgraph "Extensions Installed"
        plotly_ext["jupyterlab-plotly"]
        widget_ext["@jupyter-widgets/jupyterlab-manager"]
        plotly_widget["plotlywidget"]
    end
    
    script2 --> plotly_ext
    script2 --> widget_ext
    script2 --> plotly_widget
```

Sources: [docs/docs/getting-started/installation.md:33-58]()

## Optional Dependencies and Installation Variants

vectorbt provides several installation options to accommodate different use cases. These are defined as optional dependency groups in `pyproject.toml`.

### Optional Dependency Groups

The following optional dependency groups are available:

- **`rust`**: Installs the `vectorbt-rust` package, which provides Rust-accelerated kernels for performance-critical operations. [pyproject.toml:50-52]()
  ```bash
  pip install -U "vectorbt[rust]"
  ```
- **`full`**: Installs all optional integrations, including data sources (e.g., `yfinance`, `python-binance`), indicator libraries (e.g., `TA-Lib`, `pandas-ta`), and analysis tools (e.g., `quantstats`). [pyproject.toml:53-64]()
  ```bash
  pip install -U "vectorbt[full]"
  ```
- **`test`**: Installs dependencies required for running the test suite, such as `pytest` and `pytest-cov`. [pyproject.toml:65-69]()
  ```bash
  pip install -U "vectorbt[test]"
  ```
- **`test-rust`**: Installs `test` dependencies along with `maturin` for building and testing the Rust extension. [pyproject.toml:70-73]()
  ```bash
  pip install -U "vectorbt[test-rust]"
  ```
- **`docs`**: Installs dependencies for building the documentation, such as `mkdocs-material`. [pyproject.toml:74-78]()
  ```bash
  pip install -U "vectorbt[docs]"
  ```
- **`all`**: Installs all of the above optional dependency groups. [pyproject.toml:79-84]()
  ```bash
  pip install -U "vectorbt[all]"
  ```

You can combine multiple optional groups:
```bash
pip install -U "vectorbt[full,rust]"
```

### Pyproject-based Build

vectorbt uses `pyproject.toml` for its build system, specifying `setuptools` as the build backend. [pyproject.toml:1-3]() This file also defines the project metadata, Python version requirements, and all dependencies.

**Dependency Resolution Process:**

```mermaid
flowchart TD
    start["pip install vectorbt"] --> check_extras{"Optional Dependency Group?"}
    
    check_extras --> basic["No Group (Core)"]
    check_extras --> rust["[rust]"]
    check_extras --> full["[full]"]
    check_extras --> test["[test]"]
    check_extras --> docs["[docs]"]
    check_extras --> all["[all]"]
    
    basic --> core_deps["Core Dependencies"]
    rust --> core_deps
    rust --> rust_engine["vectorbt-rust"]
    full --> core_deps
    full --> full_deps["Full Integrations"]
    test --> core_deps
    test --> test_deps["Testing Dependencies"]
    docs --> core_deps
    docs --> docs_deps["Documentation Dependencies"]
    all --> core_deps
    all --> rust_engine
    all --> full_deps
    all --> test_deps
    all --> docs_deps
    
    subgraph "Core Dependencies (pyproject.toml:29-47)"
        numpy_dep["numpy>=2.4.6"]
        pandas_dep["pandas>=3.0.3,<4.0"]
        numba_dep["numba>=0.66"]
        plotly_dep["plotly>=4.12.0"]
        scipy_dep["scipy"]
        # ... other core dependencies
    end
    
    subgraph "Rust Engine (pyproject.toml:50-52)"
        vectorbt_rust_dep["vectorbt-rust==1.1.0"]
    end
    
    subgraph "Full Integrations (pyproject.toml:53-64)"
        talib_dep["TA-Lib"]
        yfinance_dep["yfinance>=0.2.22"]
        ccxt_dep["ccxt>=4.0.14"]
        ray_dep["ray>=1.4.1"]
        # ... other full dependencies
    end
    
    subgraph "Testing Dependencies (pyproject.toml:65-69)"
        pytest_dep["pytest"]
        pytest_cov_dep["pytest-cov"]
    end
    
    subgraph "Documentation Dependencies (pyproject.toml:74-78)"
        mkdocs_dep["mkdocs-material"]
        ruamel_dep["ruamel.yaml"]
    end
    
    core_deps --> numpy_dep
    core_deps --> pandas_dep
    core_deps --> numba_dep
    core_deps --> plotly_dep
    core_deps --> scipy_dep
    
    rust_engine --> vectorbt_rust_dep
    
    full_deps --> talib_dep
    full_deps --> yfinance_dep
    full_deps --> ccxt_dep
    full_deps --> ray_dep
    
    test_deps --> pytest_dep
    test_deps --> pytest_cov_dep
    
    docs_deps --> mkdocs_dep
    docs_deps --> ruamel_dep
```

Sources: [pyproject.toml:1-87]()

### Python Version Requirements

vectorbt officially supports Python versions `3.11`, `3.12`, `3.13`, and `3.14`. [pyproject.toml:14-21]()

### Development Installation

To install vectorbt for development, clone the repository and install in editable mode:

```bash
git clone https://github.com/polakowo/vectorbt.git
cd vectorbt
pip install -e .
```
To include testing dependencies, use:
```bash
pip install -e ".[test]"
```

Sources: [docs/docs/getting-started/installation.md:70-81](), [pyproject.toml:65-69]()

## Basic Import Conventions

After installation, vectorbt is typically imported with the alias `vbt`:

```python
import vectorbt as vbt
```

This convention is widely used in examples and documentation. The `vectorbt` package exposes its most important modules and classes directly under the top-level package for convenience. [vectorbt/__init__.py:11-26]()

For example, to access the `YFData` class for downloading data or the `Portfolio` class for backtesting:

```python
import vectorbt as vbt

data = vbt.YFData.download("BTC-USD")
price = data.get("Close")

pf = vbt.Portfolio.from_holding(price, init_cash=100)
print(pf.total_profit())
```
Sources: [README.md:101-108]()

By default, `vectorbt` also filters out `NumbaExperimentalFeatureWarning` to reduce console noise. [vectorbt/__init__.py:30-34]()

Sources: [vectorbt/__init__.py:11-34]()

---

# Page: Key Concepts and Architecture

# Key Concepts and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)
- [vectorbt/__init__.py](vectorbt/__init__.py)
- [vectorbt/base/array_wrapper.py](vectorbt/base/array_wrapper.py)
- [vectorbt/root_accessors.py](vectorbt/root_accessors.py)
- [vectorbt/utils/config.py](vectorbt/utils/config.py)

</details>





**Purpose and Scope**: This page explains vectorbt's core architectural principles, including vectorized operations, the data flow pipeline, infrastructure components, and how these elements work together to enable fast backtesting. For installation instructions, see [Installation and Setup](#1.1). For specific subsystem details, see [Data Management](#2), [Indicators](#3), [Signals](#4), [Portfolio Simulation](#5), and other sections.

---

## Core Philosophy: Vectorized Backtesting

vectorbt's architecture is built on a fundamental principle: **represent each strategy configuration as a column in a matrix**, enabling vectorized operations across thousands of strategies simultaneously.

### Traditional vs. Vectorized Approach

```mermaid
graph LR
    subgraph "Traditional Approach"
        T1["Strategy 1"] --> TL1["Loop"]
        T2["Strategy 2"] --> TL2["Loop"]
        T3["Strategy 3"] --> TL3["Loop"]
        TL1 --> TR1["Result 1"]
        TL2 --> TR2["Result 2"]
        TL3 --> TR3["Result 3"]
    end
    
    subgraph "vectorbt Approach"
        V1["All Strategies<br/>as Matrix Columns"]
        V1 --> VL["Single Vectorized<br/>Operation"]
        VL --> VR["All Results<br/>at Once"]
    end
```

**Sources**: [README.md:47-49]()

### Column-Based Strategy Representation

Each column in a pandas DataFrame represents one complete strategy instance:

| Dimension | Representation |
|-----------|----------------|
| **Time** | Rows (index) |
| **Strategy Variants** | Columns (parameter combinations) |
| **Assets** | Column levels (MultiIndex) |
| **Features** | Separate DataFrames (e.g., open, high, low, close) |

This design enables operations like `pf.total_return()` to compute returns for 10,000 strategy configurations in milliseconds rather than minutes.

**Sources**: [README.md:47-49](), [README.md:149-169]()

---

## System Architecture Overview

```mermaid
graph TB
    subgraph "User Interface"
        VBT[".vbt Accessor<br/>pd.Series.vbt<br/>pd.DataFrame.vbt"]
    end
    
    subgraph "Infrastructure Layer"
        AW["ArrayWrapper<br/>vectorbt.base.array_wrapper.ArrayWrapper"]
        Broadcast["Broadcasting<br/>vectorbt.base.reshape_fns"]
        Numba["Numba Optimization<br/>@njit decorated functions"]
        Rust["Rust Engine<br/>vectorbt-rust"]
        Cache["Caching System<br/>@cached_method"]
    end
    
    subgraph "Indicator Layer"
        IF["IndicatorFactory<br/>vectorbt.indicators.factory.IndicatorFactory"]
        IndBase["IndicatorBase<br/>Result Objects"]
        MA["Built-in Indicators<br/>MA, RSI, BBANDS, etc."]
    end
    
    subgraph "Signal Layer"
        SigAcc["SignalsAccessor<br/>vectorbt.signals.accessors.SignalsSRAccessor"]
        SigFactory["SignalFactory<br/>vectorbt.signals.factory.SignalFactory"]
    end
    
    subgraph "Portfolio Layer"
        Portfolio["Portfolio<br/>vectorbt.portfolio.base.Portfolio"]
        SimNB["simulate_nb<br/>vectorbt.portfolio.nb.simulate_nb"]
        SimRust["simulate_rust<br/>vectorbt_rust.portfolio.simulate"]
    end
    
    subgraph "Records Layer"
        Records["Records<br/>vectorbt.records.base.Records"]
        Orders["Orders<br/>vectorbt.records.orders.Orders"]
        Trades["Trades<br/>vectorbt.records.trades.Trades"]
        Positions["Positions<br/>vectorbt.records.positions.Positions"]
    end
    
    subgraph "Analysis Layer"
        Returns["ReturnsAccessor<br/>vectorbt.returns.accessors.ReturnsSRAccessor"]
        Stats["stats() method"]
        Plots["plots() method"]
    end
    
    VBT --> AW
    VBT --> IF
    VBT --> SigAcc
    VBT --> Returns
    
    AW --> Broadcast
    AW --> IF
    AW --> Portfolio
    
    Broadcast --> IF
    Broadcast --> Portfolio
    
    Numba --> IF
    Numba --> SimNB
    Numba --> SigAcc
    
    Rust --> SimRust
    
    Cache --> IF
    
    IF --> IndBase
    IndBase --> MA
    
    MA --> SigAcc
    SigFactory --> SigAcc
    
    SigAcc --> Portfolio
    MA --> Portfolio
    
    Portfolio --> SimNB
    Portfolio --> SimRust
    SimNB --> Records
    SimRust --> Records
    
    Records --> Orders
    Records --> Trades
    Records --> Positions
    
    Orders --> Stats
    Trades --> Stats
    Portfolio --> Returns
    Returns --> Stats
    
    Stats --> Plots
```

**Sources**: [README.md:1-170](), [vectorbt/__init__.py:11-26]()

---

## Infrastructure Layer

### ArrayWrapper: Metadata Manager

`ArrayWrapper` is the cornerstone of vectorbt's pandas-NumPy bridge. It stores metadata (index, columns, frequency) and provides methods to wrap NumPy arrays back into pandas objects.

```mermaid
graph LR
    subgraph "Input"
        DF["pd.DataFrame<br/>with metadata"]
    end
    
    subgraph "ArrayWrapper"
        AW["ArrayWrapper<br/>vectorbt.base.array_wrapper.ArrayWrapper"]
        Store["Stores:<br/>- index<br/>- columns<br/>- ndim<br/>- freq<br/>- group_by"]
    end
    
    subgraph "Processing"
        NP["NumPy Array<br/>High-speed operations"]
    end
    
    subgraph "Output"
        DFOut["pd.DataFrame<br/>with original metadata"]
    end
    
    DF --> AW
    AW --> Store
    Store --> NP
    NP --> AW
    AW --> DFOut
```

Key methods:
- `ArrayWrapper.from_obj(pandas_obj)` - Create wrapper from pandas object
- `wrap(arr)` - Wrap NumPy array back to pandas with stored metadata
- `wrap_reduced(arr)` - Wrap reduced array (e.g., column-wise aggregation)

**Sources**: [vectorbt/base/array_wrapper.py:1-86](), [vectorbt/base/array_wrapper.py:109-161]()

### Pandas Accessor (.vbt)

The `.vbt` accessor extends pandas Series and DataFrames with vectorbt functionality. The main accessors are `Vbt_SRAccessor` for `pd.Series` and `Vbt_DFAccessor` for `pd.DataFrame`, registered under the name "vbt". These then serve as parents for more specialized accessors like `SignalsSRAccessor` and `ReturnsSRAccessor`.

```mermaid
graph TB
    subgraph "Pandas Objects"
        Series["pd.Series"]
        DataFrame["pd.DataFrame"]
    end
    
    subgraph "Root Accessors"
        Vbt_SRAccessor["Vbt_SRAccessor<br/>@register_series_accessor('vbt')"]
        Vbt_DFAccessor["Vbt_DFAccessor<br/>@register_dataframe_accessor('vbt')"]
    end
    
    subgraph "Specialized Accessors (Inherited)"
        GenericSRAccessor["GenericSRAccessor<br/>(inherits from Vbt_SRAccessor)"]
        GenericDFAccessor["GenericDFAccessor<br/>(inherits from Vbt_DFAccessor)"]
        
        SignalsSRAccessor["SignalsSRAccessor<br/>@register_series_vbt_accessor('signals')"]
        ReturnsSRAccessor["ReturnsSRAccessor<br/>@register_series_vbt_accessor('returns')"]
        OHLCVDFAccessor["OHLCVDFAccessor<br/>@register_dataframe_vbt_accessor('ohlcv')"]
    end
    
    Series --> Vbt_SRAccessor
    DataFrame --> Vbt_DFAccessor
    
    Vbt_SRAccessor --> GenericSRAccessor
    Vbt_DFAccessor --> GenericDFAccessor
    
    GenericSRAccessor --> SignalsSRAccessor
    GenericSRAccessor --> ReturnsSRAccessor
    GenericDFAccessor --> OHLCVDFAccessor
```

Usage pattern:
```python
# Access through .vbt
price.vbt.returns()  # Calculate returns
signals.vbt.signals.first()  # Get first signal
```

**Sources**: [vectorbt/root_accessors.py:1-136](), [vectorbt/root_accessors.py:107-127]()

### Numba Integration

Numba provides JIT (Just-In-Time) compilation for performance-critical loops:

| Component | Numba Usage | Performance Gain |
|-----------|-------------|------------------|
| **Indicators** | `@njit` decorated apply functions | 10-100x faster |
| **Order Execution** | `simulate_nb`, `execute_order_nb` | Near C-speed |
| **Signal Processing** | `generate_nb`, `first_nb`, `clean_nb` | 50-200x faster |
| **Rolling Operations** | `rolling_mean_nb`, `rolling_std_nb` | 100-500x faster |

Numba functions are located in `nb` modules throughout the codebase:
- `vectorbt.generic.nb` - Generic Numba functions
- `vectorbt.indicators.nb` - Indicator calculations
- `vectorbt.portfolio.nb` - Order execution engine
- `vectorbt.signals.nb` - Signal generation

**Sources**: [vectorbt/__init__.py:30-34]()

### Rust Integration

vectorbt also offers an optional Rust engine for precompiled speed without JIT overhead. This engine is available via the `vectorbt-rust` package.

**Sources**: [README.md:59-60](), [README.md:78-82]()

---

## Data Flow Pipeline

```mermaid
graph TB
    subgraph "Stage 1: Data Acquisition"
        Data["Data.download()<br/>YFData, BinanceData, etc."]
    end
    
    subgraph "Stage 2: Alignment & Broadcasting"
        Align["broadcast()<br/>vectorbt.base.reshape_fns.broadcast"]
        Wrapper["ArrayWrapper.from_obj()"]
    end
    
    subgraph "Stage 3: Indicator Calculation"
        IndFactory["IndicatorFactory.run()"]
        RunPipeline["run_pipeline()<br/>- cache_func<br/>- apply_func<br/>- parameter broadcasting"]
        IndResult["IndicatorBase instance<br/>with .ma, .rsi, etc."]
    end
    
    subgraph "Stage 4: Signal Generation"
        SigGen["Indicator methods:<br/>- crossed_above()<br/>- crossed_below()<br/>or SignalFactory"]
        Clean[".vbt.signals.clean()"]
        Signals["Boolean arrays<br/>entries & exits"]
    end
    
    subgraph "Stage 5: Portfolio Simulation"
        PortfolioFrom["Portfolio.from_signals()<br/>Portfolio.from_orders()<br/>Portfolio.from_order_func()"]
        SimLoop["simulate_nb/simulate_rust loop:<br/>for row in range(n_rows):<br/>  for col in range(n_cols):<br/>    execute_order_nb/execute_order_rust()"]
    end
    
    subgraph "Stage 6: Results"
        OrdersRec["Orders records"]
        TradesRec["Trades records"]
        StateArr["State arrays:<br/>cash, value, position"]
    end
    
    subgraph "Stage 7: Analysis"
        StatsMethod[".stats()"]
        PlotsMethod[".plot()"]
        ReturnsMethods[".vbt.returns methods"]
    end
    
    Data --> Align
    Align --> Wrapper
    Wrapper --> IndFactory
    IndFactory --> RunPipeline
    RunPipeline --> IndResult
    
    IndResult --> SigGen
    SigGen --> Clean
    Clean --> Signals
    
    Signals --> PortfolioFrom
    PortfolioFrom --> SimLoop
    SimLoop --> OrdersRec
    SimLoop --> TradesRec
    SimLoop --> StateArr
    
    OrdersRec --> StatsMethod
    TradesRec --> StatsMethod
    StateArr --> ReturnsMethods
    
    StatsMethod --> PlotsMethod
```

**Sources**: [README.md:64-185]()

---

## Indicator System Architecture

### IndicatorFactory Pipeline

The `IndicatorFactory` generates custom indicator classes using a standardized pipeline:

```mermaid
graph TB
    subgraph "Factory Configuration"
        Config["IndicatorFactory(<br/>  input_names=['price'],<br/>  param_names=['window'],<br/>  output_names=['ma']<br/>)"]
    end
    
    subgraph "Function Binding"
        ApplyFunc["from_apply_func(<br/>  rolling_mean_nb,<br/>  cache_func=cache_func_nb<br/>)"]
    end
    
    subgraph "Generated Class"
        IndClass["Custom Indicator Class<br/>with methods:<br/>- run()<br/>- run_combs()<br/>- run_unique()"]
    end
    
    subgraph "Execution: run()"
        PrepParams["1. Prepare parameters<br/>broadcast to grid"]
        RunCache["2. Execute cache_func<br/>(once per unique params)"]
        RunApply["3. Execute apply_func<br/>(per parameter combo)"]
        BuildOutput["4. Build outputs<br/>wrap with ArrayWrapper"]
    end
    
    subgraph "Result Object"
        IndBase["IndicatorBase instance<br/>- Input properties (price)<br/>- Param properties (window)<br/>- Output properties (ma)<br/>- Comparison methods"]
    end
    
    Config --> ApplyFunc
    ApplyFunc --> IndClass
    
    IndClass --> PrepParams
    PrepParams --> RunCache
    RunCache --> RunApply
    RunApply --> BuildOutput
    BuildOutput --> IndBase
```

**Key components**:

1. **cache_func**: Called once with all unique parameter values, stores expensive computations
2. **apply_func**: Called for each parameter combination, uses cached results
3. **run_pipeline**: Orchestrates the entire process

**Sources**: [vectorbt/indicators/factory.py:1-24](), [vectorbt/indicators/factory.py:106-189](), [vectorbt/indicators/factory.py:653-864]()

### Parameter Broadcasting

Parameters can be scalar, array-like, or lists of values:

```mermaid
graph LR
    subgraph "Parameter Input"
        P1["window=[10, 20, 30]"]
        P2["price (2 symbols)"]
    end
    
    subgraph "Broadcasting"
        Broadcast["Parameter Grid:<br/>3 windows × 2 symbols = 6 columns"]
    end
    
    subgraph "Output Structure"
    Output["MultiIndex DataFrame<br/>Level 0: window (10, 20, 30)<br/>Level 1: symbol (BTC, ETH)<br/>366 rows × 6 columns"]
    end
    
    P1 --> Broadcast
    P2 --> Broadcast
    Broadcast --> Output
```

Parameter settings control broadcasting behavior:
- `is_array_like`: Treat array as single parameter value
- `bc_to_input`: Broadcast to input shape (per-column or per-element)
- `per_column`: Apply different parameter per column

**Sources**: [vectorbt/indicators/factory.py:190-425](), [vectorbt/base/reshape_fns.py:164-269]()

---

## Portfolio Simulation Engine

### Simulation Modes

`Portfolio` offers three construction modes:

```mermaid
graph TB
    subgraph "Input Types"
        Signals["Entry/Exit Signals<br/>(boolean arrays)"]
        Orders["Pre-defined Orders<br/>(size, direction)"]
        OrderFunc["Custom Order Function<br/>(event-driven logic)"]
    end
    
    subgraph "Portfolio Methods"
        FromSignals["Portfolio.from_signals(<br/>  price, entries, exits<br/>)"]
        FromOrders["Portfolio.from_orders(<br/>  price, size, direction<br/>)"]
        FromOrderFunc["Portfolio.from_order_func(<br/>  price, order_func_nb<br/>)"]
    end
    
    subgraph "Simulation Core"
        SimulateNB["simulate_nb(<br/>  target_shape,<br/>  group_lens,<br/>  init_cash,<br/>  call_seq_nb,<br/>  segment_mask,<br/>  ...<br/>)"]
        SimulateRust["simulate_rust(<br/>  target_shape,<br/>  group_lens,<br/>  init_cash,<br/>  call_seq_nb,<br/>  segment_mask,<br/>  ...<br/>)"]
    end
    
    subgraph "Order Execution"
        ExecuteOrderNB["execute_order_nb(<br/>  ProcessOrderState,<br/>  price, fees, slippage,<br/>  ...<br/>)"]
        ExecuteOrderRust["execute_order_rust(<br/>  ProcessOrderState,<br/>  price, fees, slippage,<br/>  ...<br/>)"]
    end
    
    subgraph "Output"
        OrderRecords["Order Records"]
        LogRecords["Log Records"]
        StateArrays["State Arrays:<br/>cash, position, value"]
    end
    
    Signals --> FromSignals
    Orders --> FromOrders
    OrderFunc --> FromOrderFunc
    
    FromSignals --> SimulateNB
    FromSignals --> SimulateRust
    FromOrders --> SimulateNB
    FromOrders --> SimulateRust
    FromOrderFunc --> SimulateNB
    FromOrderFunc --> SimulateRust
    
    SimulateNB --> ExecuteOrderNB
    SimulateRust --> ExecuteOrderRust
    
    ExecuteOrderNB --> OrderRecords
    ExecuteOrderNB --> LogRecords
    ExecuteOrderNB --> StateArrays
    ExecuteOrderRust --> OrderRecords
    ExecuteOrderRust --> LogRecords
    ExecuteOrderRust --> StateArrays
```

**Sources**: [README.md:83-98](), [vectorbt/portfolio/base.py]()

### Order Execution Flow

The simulation engine processes orders using nested loops optimized with Numba or Rust:

```mermaid
graph TB
    subgraph "Simulation Loop Structure"
        TimeLoop["for i in range(rows):<br/>Time iteration"]
        
        subgraph "Per Timestamp"
            GroupLoop["for group in groups:<br/>Process group"]
            
            subgraph "Per Group"
                CallSeq["Determine call_seq<br/>(column processing order)"]
                ColLoop["for col in call_seq:<br/>Process column/strategy"]
                
                subgraph "Per Column"
                    CreateOrder["Create OrderContext:<br/>- Size<br/>- Direction<br/>- Price"]
                    ValidateOrder["Validate order"]
                    ExecuteOrder["execute_order_nb()/execute_order_rust():<br/>- Update cash<br/>- Update position<br/>- Record order"]
                    UpdateState["Update group state"]
                end
            end
        end
        
        TimeLoop --> GroupLoop
        GroupLoop --> CallSeq
        CallSeq --> ColLoop
        ColLoop --> CreateOrder
        CreateOrder --> ValidateOrder
        ValidateOrder --> ExecuteOrder
        ExecuteOrder --> UpdateState
    end
```

**Core data structures**:
- `ProcessOrderState`: Current state (cash, position, debt, etc.)
- `OrderContext`: Order to be executed
- `OrderResult`: Execution result (filled, rejected, etc.)

**Sources**: [vectorbt/portfolio/nb.py]()

---

## Broadcasting and Alignment

### Multi-dimensional Broadcasting

vectorbt extends NumPy's broadcasting rules to pandas objects:

```mermaid
graph TB
    subgraph "Input Arrays"
        A1["Array A<br/>shape: (366, 1)"]
        A2["Array B<br/>shape: (366, 3)"]
        A3["Array C<br/>shape: (1, 1)"]
    end
    
    subgraph "Broadcasting Rules"
        Rule1["1. Align indexes"]
        Rule2["2. Align columns"]
        Rule3["3. Broadcast to common shape"]
        Rule4["4. Stack column levels"]
    end
    
    subgraph "Output"
        Out["Broadcast Result<br/>shape: (366, 3)<br/>with MultiIndex columns"]
    end
    
    A1 --> Rule1
    A2 --> Rule1
    A3 --> Rule1
    
    Rule1 --> Rule2
    Rule2 --> Rule3
    Rule3 --> Rule4
    Rule4 --> Out
```

The `broadcast()` function handles:
- Index alignment (`index_from` parameter: 'strict', 'stack', 'reset')
- Column alignment (`columns_from` parameter)
- Shape compatibility
- MultiIndex creation for parameter levels

**Sources**: [vectorbt/base/reshape_fns.py:165-269](), [vectorbt/base/reshape_fns.py:270-422]()

### Parameter Grid Construction

```mermaid
graph LR
    subgraph "Parameters"
        P1["fast_window<br/>[10, 20]"]
        P2["slow_window<br/>[30, 40]"]
        P3["symbol<br/>[BTC, ETH]"]
    end
    
    subgraph "Cartesian Product"
        Grid["2 × 2 × 2 = 8 combinations"]
    end
    
    subgraph "Column Structure"
        Cols["MultiIndex:<br/>(10, 30, BTC)<br/>(10, 30, ETH)<br/>(10, 40, BTC)<br/>(10, 40, ETH)<br/>(20, 30, BTC)<br/>(20, 30, ETH)<br/>(20, 40, BTC)<br/>(20, 40, ETH)"]
    end
    
    P1 --> Grid
    P2 --> Grid
    P3 --> Grid
    Grid --> Cols
```

**Sources**: [vectorbt/indicators/factory.py:269-289](), [README.md:149-169]()

---

## Records and Analysis

### Records System

Results are stored using `MappedArray` for efficient sparse data storage:

```mermaid
graph TB
    subgraph "Simulation Output"
        RawRecords["Raw Record Arrays<br/>(NumPy structured arrays)"]
    end
    
    subgraph "Records Base"
        MappedArray["MappedArray<br/>vectorbt.records.mapped_array.MappedArray<br/>Efficient sparse storage"]
        RecordsBase["Records Base Class<br/>vectorbt.records.base.Records<br/>- Indexing<br/>- Filtering<br/>- Aggregation"]
    end
    
    subgraph "Specialized Records"
        Orders["Orders<br/>vectorbt.records.orders.Orders<br/>- filled<br/>- buy/sell<br/>- fees paid"]
        Trades["Trades<br/>vectorbt.records.trades.Trades<br/>- EntryTrades<br/>- ExitTrades"]
        Positions["Positions<br/>vectorbt.records.positions.Positions<br/>- PnL<br/>- Duration"]
        Logs["Logs<br/>vectorbt.records.logs.Logs<br/>- Rejected orders<br/>- Status codes"]
    end
    
    subgraph "Analysis Methods"
        Stats["stats() method<br/>Generate metrics table"]
        Plots["plots() method<br/>Generate visualizations"]
    end
    
    RawRecords --> MappedArray
    MappedArray --> RecordsBase
    
    RecordsBase --> Orders
    RecordsBase --> Trades
    RecordsBase --> Positions
    RecordsBase --> Logs
    
    Orders --> Stats
    Trades --> Stats
    Positions --> Stats
    
    Stats --> Plots
```

**Key features**:
- Column mapping for strategy indexing
- Lazy evaluation (records built on demand)
- Consistent API across record types
- Integration with `ArrayWrapper` for metadata

**Sources**: [vectorbt/records/base.py](), [vectorbt/records/mapped_array.py]()

### Analysis Workflow

```mermaid
graph LR
    subgraph "Portfolio Object"
        PF["Portfolio instance"]
    end
    
    subgraph "Performance Metrics"
        TotalReturn[".total_return()"]
        SharpeRatio[".sharpe_ratio()"]
        MaxDD[".max_drawdown()"]
        WinRate[".trades.win_rate()"]
    end
    
    subgraph "Aggregation"
        GroupBy["Group by parameters:<br/>.groupby('window')"]
        SelectBest["Select best:<br/>.idxmax()"]
    end
    
    subgraph "Visualization"
        Plot[".plot()"]
        Heatmap[".vbt.heatmap()"]
    end
    
    PF --> TotalReturn
    PF --> SharpeRatio
    PF --> MaxDD
    PF --> WinRate
    
    TotalReturn --> GroupBy
    SharpeRatio --> GroupBy
    
    GroupBy --> SelectBest
    SelectBest --> Plot
    GroupBy --> Heatmap
```

**Sources**: [README.md:132-176]()

---

## Configuration System

vectorbt uses a hierarchical configuration system, managed by the `Config` and `Configured` classes in `vectorbt.utils.config`. Global settings are exposed through `vbt.settings`.

```mermaid
graph TB
    subgraph "Global Settings"
        Settings["vbt.settings<br/>vectorbt._settings.settings<br/>Global configuration"]
    end
    
    subgraph "Module Configs"
        NumbaConfig["numba:<br/>- check_func_suffix<br/>- parallel"]
        CachingConfig["caching:<br/>- enabled<br/>- whitelist<br/>- blacklist"]
        PortfolioConfig["portfolio:<br/>- init_cash<br/>- fees<br/>- slippage"]
        ArrayWrapperConfig["array_wrapper:<br/>- column_only_select<br/>- group_select"]
    end
    
    subgraph "Runtime Overrides"
        MethodArgs["Method arguments<br/>override settings"]
    end
    
    Settings --> NumbaConfig
    Settings --> CachingConfig
    Settings --> PortfolioConfig
    Settings --> ArrayWrapperConfig
    
    NumbaConfig --> MethodArgs
    CachingConfig --> MethodArgs
    PortfolioConfig --> MethodArgs
    ArrayWrapperConfig --> MethodArgs
```

Access and modify settings:
```python
# Read
vbt.settings.portfolio['init_cash']

# Modify
vbt.settings.portfolio['init_cash'] = 10000

# Reset
vbt.settings.reset()
```

**Sources**: [vectorbt/utils/config.py:1-100]()

---

## Summary: Key Architectural Principles

1. **Vectorization First**: Strategies as columns, not objects
2. **Metadata Preservation**: `ArrayWrapper` bridges NumPy ↔ pandas seamlessly  
3. **Performance via Numba/Rust**: Critical loops compiled to machine code
4. **Flexible Broadcasting**: Handle arbitrary parameter grids efficiently
5. **Factory Pattern**: `IndicatorFactory` generates custom classes from functions
6. **Three-Layer Execution**: Indicators → Signals → Portfolio
7. **Sparse Records**: `MappedArray` for efficient result storage
8. **Accessor Extensions**: `.vbt` namespace for vectorbt functionality

**Sources**: [README.md:1-170]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_data.py](tests/test_data.py)
- [vectorbt/data/__init__.py](vectorbt/data/__init__.py)
- [vectorbt/data/base.py](vectorbt/data/base.py)
- [vectorbt/data/custom.py](vectorbt/data/custom.py)
- [vectorbt/data/updater.py](vectorbt/data/updater.py)

</details>



This page covers how vectorbt acquires, stores, aligns, and incrementally updates time-series data. It documents the `vectorbt.data` module: the `Data` base class, all built-in data source subclasses (`YFData`, `BinanceData`, `CCXTData`, `AlpacaData`, `GBMData`), the `symbol_dict` helper, and the `DataUpdater` scheduling wrapper.

For indicator computation on top of fetched data, see [Indicators](#3). For portfolio simulation driven by data, see [Portfolio Simulation](#5). For scheduled live-feed automation patterns, see [Benchmarks and Performance Measurement](#8.3).

---

## Module Layout

The `vectorbt.data` package exposes the following public names via [vectorbt/data/__init__.py:1-22]():

| Export | File | Role |
|---|---|---|
| `symbol_dict` | `data/base.py` | Per-symbol keyword argument dispatch |
| `Data` | `data/base.py` | Abstract base class for all data sources |
| `SyntheticData` | `data/custom.py` | Base for generative data sources |
| `GBMData` | `data/custom.py` | Geometric Brownian Motion price paths |
| `YFData` | `data/custom.py` | Yahoo Finance via `yfinance` |
| `BinanceData` | `data/custom.py` | Binance REST API via `python-binance` |
| `CCXTData` | `data/custom.py` | Any CCXT exchange via `ccxt` |
| `AlpacaData` | `data/custom.py` | Alpaca Markets via `alpaca-py` |
| `DataUpdater` | `data/updater.py` | Scheduled incremental update driver |

All top-level classes are also importable as `vbt.YFData`, `vbt.BinanceData`, etc.

---

## Class Hierarchy

**Figure 1 — Data class inheritance and key methods**

```mermaid
graph TD
    Wrapping["\"Wrapping\n(base/array_wrapper.py)\""]
    StatsBuilderMixin["\"StatsBuilderMixin\""]
    PlotsBuilderMixin["\"PlotsBuilderMixin\""]
    Data["\"Data\n(data/base.py)\""]
    SyntheticData["\"SyntheticData\n(data/custom.py)\""]
    GBMData["\"GBMData\""]
    YFData["\"YFData\""]
    BinanceData["\"BinanceData\""]
    CCXTData["\"CCXTData\""]
    AlpacaData["\"AlpacaData\""]
    DataUpdater["\"DataUpdater\n(data/updater.py)\""]

    Wrapping --> Data
    StatsBuilderMixin --> Data
    PlotsBuilderMixin --> Data
    Data --> SyntheticData
    Data --> YFData
    Data --> BinanceData
    Data --> CCXTData
    Data --> AlpacaData
    SyntheticData --> GBMData
    Data --"wraps"--> DataUpdater
```

Sources: [vectorbt/data/base.py:291-316](), [vectorbt/data/custom.py:34-174](), [vectorbt/data/updater.py:16-154]()

---

## The `Data` Base Class

`Data` ([vectorbt/data/base.py:291-664]()) is an abstract class that subclasses `Wrapping` (giving it `ArrayWrapper`-backed pandas indexing) as well as `StatsBuilderMixin` and `PlotsBuilderMixin`.

Its internal state consists of:

| Attribute | Type | Description |
|---|---|---|
| `data` | `dict[label, Series/DataFrame]` | Per-symbol data keyed by symbol label |
| `symbols` | `list` | Ordered list of symbol keys |
| `wrapper` | `ArrayWrapper` | Shared index/column metadata for all symbols |
| `download_kwargs` | `dict` | Original keyword arguments used during `download()` |
| `tz_localize` | timezone | Applied to tz-naive DatetimeIndex on load |
| `tz_convert` | timezone | Converts the index from one timezone to another |
| `missing_index` | `str` | Strategy for mismatched row indices (`'nan'`, `'drop'`, `'raise'`) |
| `missing_columns` | `str` | Strategy for mismatched columns |

### Lifecycle: Download → Align → Store

**Figure 2 — Data.download() call flow**

```mermaid
sequenceDiagram
    participant caller as "Caller"
    participant Data as "Data.download()"
    participant sym as "Data.download_symbol()"
    participant from_data as "Data.from_data()"
    participant align_idx as "Data.align_index()"
    participant align_col as "Data.align_columns()"
    participant wrapper as "ArrayWrapper"

    caller->>Data: "download(symbols, **kwargs)"
    loop "for each symbol"
        Data->>sym: "download_symbol(s, **_kwargs)"
        sym-->>Data: "Series or DataFrame"
    end
    Data->>from_data: "from_data(data_dict, ...)"
    from_data->>align_idx: "align_index(data, missing)"
    from_data->>align_col: "align_columns(data, missing)"
    from_data->>wrapper: "ArrayWrapper.from_obj(data[symbols[0]])"
    from_data-->>caller: "Data instance"
```

Sources: [vectorbt/data/base.py:548-595](), [vectorbt/data/base.py:466-541]()

### `download_symbol`

This is the only method subclasses **must** override. It receives a single symbol label plus any keyword arguments and returns a `pd.Series` or `pd.DataFrame`. The `download()` class method iterates over all requested symbols, calls `download_symbol` for each, and then hands the result dict to `from_data`.

### `from_data`

`from_data` ([vectorbt/data/base.py:466-541]()) is the canonical constructor. It:

1. Converts raw arrays to pandas objects.
2. Applies `tz_localize` and `tz_convert` to any `DatetimeIndex`.
3. Calls `align_index` and `align_columns` to ensure all symbols share the same shape.
4. Constructs an `ArrayWrapper` from the first symbol's data.

### Index and Column Alignment

Both `align_index` ([vectorbt/data/base.py:372-404]()) and `align_columns` ([vectorbt/data/base.py:406-452]()) accept a `missing` parameter:

| Value | Behavior |
|---|---|
| `'nan'` | Union of all indices; missing entries filled with `NaN` (default for index) |
| `'drop'` | Intersection of all indices; rows/columns absent from any symbol are dropped |
| `'raise'` | Raises `ValueError` if any mismatch exists (default for columns) |

Global defaults are read from `vectorbt._settings.settings['data']['missing_index']` and `['missing_columns']`.

### Per-Symbol Keyword Arguments with `symbol_dict`

To pass different values to `download_symbol` for different symbols, wrap the argument in a `symbol_dict` ([vectorbt/data/base.py:279-281]()):

```python
start_value = vbt.symbol_dict({'RANDNX2': 200})
rand_data = RandomData.download(['RANDNX1', 'RANDNX2'], start_value=start_value)
```

`select_symbol_kwargs` ([vectorbt/data/base.py:454-464]()) extracts the correct value for a given symbol at call time.

### Updating Data

`update()` ([vectorbt/data/base.py:601-664]()) calls `update_symbol()` for each symbol, then:

1. Applies the same timezone operations as `from_data`.
2. Re-aligns the new data across symbols.
3. Concatenates old and new data with `pd.concat`, using `keep='last'` to resolve duplicate index entries (so the latest fetch overwrites the most recent existing row).
4. Returns a **new** `Data` instance; the original is never mutated.

`update_symbol` is abstract in `Data` and must be overridden by subclasses. Each built-in subclass implements it by re-running `download_symbol` starting from the last known index value, then merging.

### Accessing Data with `get`

`get()` ([vectorbt/data/base.py:699-717]()) is the primary retrieval interface:

- **Single symbol**: returns the raw `Series` or `DataFrame` for that symbol.
- **Multiple symbols**: calls `concat()` to pivot the data so symbols become columns, then returns a `DataFrame` for one field or a tuple of `DataFrames` for multiple fields.

### Persistence

`Data` inherits `save()` / `load()` from `Pickleable` (via `Configured`). The whole object including `download_kwargs` is pickled:

```python
rand_data.save('rand_data')
rand_data = RandomData.load('rand_data')
```

### Pandas Indexing

Because `Data` subclasses `Wrapping`, standard pandas loc/iloc indexing is forwarded to every symbol's `Series`/`DataFrame` simultaneously:

```python
rand_data.loc['2021-01-07':'2021-01-09'].get()
```

This is implemented via `indexing_func` ([vectorbt/data/base.py:327-334]()).

### Built-in Stats and Plots

`Data` registers default metrics via `_metrics` ([vectorbt/data/base.py:735-773]()):

| Metric | Description |
|---|---|
| `Start` | First index value |
| `End` | Last index value |
| `Period` | Number of rows |
| `Total Symbols` | `len(self.symbols)` |
| `Null Counts` | Per-symbol null counts |

`Data.plot()` ([vectorbt/data/base.py:781-812]()) plots all symbols for a given column, optionally rebased to a common starting value via `base=`.

---

## Built-in Data Sources

### `YFData`

Wraps `yfinance.Ticker.history()`. [vectorbt/data/custom.py:177-287]()

| Parameter | Default | Notes |
|---|---|---|
| `period` | `'max'` | Used when no explicit `start`/`end` given |
| `start` | `None` | Converted via `to_tzaware_datetime(tz=local_tz)` |
| `end` | `None` | Same |
| `ticker_kwargs` | `{}` | Passed to `yfinance.Ticker()` |
| `**kwargs` | — | Passed to `.history()` |

`update_symbol` sets `start` to the last known index value and re-fetches.

> **Note:** Yahoo Finance data quality is inconsistent; it is primarily used for demonstrations.

### `BinanceData`

Wraps the `python-binance` client to paginate OHLCV klines. [vectorbt/data/custom.py:293-546]()

The `download()` classmethod is overridden to auto-instantiate a `binance.client.Client` if not provided, pulling credentials from `vbt.settings['data']['binance']`.

`download_symbol` iterates in batches of `limit` klines, sleeping `delay` ms between requests, until `end_ts` is reached.

| Parameter | Default | Notes |
|---|---|---|
| `interval` | `'1d'` | Binance kline interval string |
| `start` | `0` | Epoch or human-readable |
| `end` | `'now UTC'` | |
| `delay` | `500` ms | Rate-limit courtesy sleep |
| `limit` | `500` | Max klines per request |
| `show_progress` | `True` | tqdm progress bar |

Resulting columns: `Open`, `High`, `Low`, `Close`, `Volume`, `Close time`, `Quote volume`, `Number of trades`, `Taker base volume`, `Taker quote volume`.

### `CCXTData`

Wraps any `ccxt` exchange that supports `fetchOHLCV`. [vectorbt/data/custom.py:549-762]()

| Parameter | Default | Notes |
|---|---|---|
| `exchange` | `'binance'` | Exchange name string or instantiated object |
| `config` | `{}` | Passed to exchange constructor |
| `timeframe` | `'1d'` | Must be in `exchange.timeframes` |
| `start` | `0` | |
| `end` | `'now UTC'` | |
| `delay` | `None` | Use `enableRateLimit` in config instead |
| `retries` | `3` | Retries on `NetworkError`/`ExchangeError` |

Defaults for each exchange can be set under `vbt.settings['data']['ccxt'][exchange_name]`.

Resulting columns: `Open`, `High`, `Low`, `Close`, `Volume`.

### `AlpacaData`

Wraps `alpaca-py` for US equities and crypto. [vectorbt/data/custom.py:765-]()

Automatically chooses `CryptoHistoricalDataClient` if `/` appears in the symbol (e.g. `BTC/USD`), otherwise `StockHistoricalDataClient`.

| Parameter | Default | Notes |
|---|---|---|
| `timeframe` | `'1d'` | Format: `'15m'`, `'1h'`, `'1d'` |
| `start` | `0` | |
| `end` | `'now UTC'` | |
| `adjustment` | `'all'` | Corporate action adjustment |
| `feed` | `None` | `'iex'`, `'sip'`, or `'otc'` |

Resulting columns: `Open`, `High`, `Low`, `Close`, `Volume`.

### `GBMData` (Synthetic)

Generates price paths using Geometric Brownian Motion. [vectorbt/data/custom.py:93-174]()

Inherits from `SyntheticData` ([vectorbt/data/custom.py:34-73]()) which generates a `pd.date_range` index and delegates to `generate_symbol`.

| Parameter | Default | Notes |
|---|---|---|
| `S0` | `100.0` | Initial price (not included in output) |
| `mu` | `0.0` | Drift (mean % change per step) |
| `sigma` | `0.05` | Volatility (std % change per step) |
| `T` | `len(index)` | Number of time steps |
| `I` | `1` | Number of independent paths → columns |
| `seed` | `None` | Set for reproducibility |

`update_symbol` sets `S0` to the second-to-last value of existing data and forces `seed=None` to generate new random data.

---

## Data Flow Summary

**Figure 3 — End-to-end data acquisition and access**

```mermaid
flowchart LR
    subgraph "External Sources"
        yf["\"yfinance\""]
        bn["\"python-binance\""]
        cx["\"ccxt\""]
        al["\"alpaca-py\""]
        rng["\"numpy.random\""]
    end

    subgraph "vectorbt/data/custom.py"
        YFData["\"YFData.download_symbol()\""]
        BinanceData["\"BinanceData.download_symbol()\""]
        CCXTData["\"CCXTData.download_symbol()\""]
        AlpacaData["\"AlpacaData.download_symbol()\""]
        GBMData["\"GBMData.generate_symbol()\""]
    end

    subgraph "vectorbt/data/base.py"
        download["\"Data.download()\""]
        from_data["\"Data.from_data()\""]
        align["\"align_index()\nalign_columns()\""]
        store["\"Data.data dict\""]
        get["\"Data.get()\""]
    end

    yf --> YFData
    bn --> BinanceData
    cx --> CCXTData
    al --> AlpacaData
    rng --> GBMData

    YFData --> download
    BinanceData --> download
    CCXTData --> download
    AlpacaData --> download
    GBMData --> download

    download --> from_data
    from_data --> align
    align --> store
    store --> get
```

Sources: [vectorbt/data/base.py:548-595](), [vectorbt/data/custom.py:177-762]()

---

## `DataUpdater`

`DataUpdater` ([vectorbt/data/updater.py:16-154]()) is a thin scheduling wrapper around any `Data` instance. It subclasses `Configured`, so its constructor arguments (including the `Data` object) are stored in the configuration and can be pickled.

### Constructor

```
DataUpdater(data: Data, schedule_manager: Optional[ScheduleManager] = None, **kwargs)
```

If no `ScheduleManager` is provided, one is created automatically.

### Key Methods

| Method | Description |
|---|---|
| `update(**kwargs)` | Calls `self.data.update(**kwargs)`, replaces `self._data` with the result, logs the new index range |
| `update_every(*args, to, tags, in_background, **kwargs)` | Registers `update` with `ScheduleManager.every(...)`, then starts the loop |

`update_every` passes `*args` directly to `ScheduleManager.every()`, so the interval can be expressed as seconds (int), `'minute'`, `'hour'`, etc.

Setting `in_background=True` launches the loop as an asyncio background task, allowing it to run alongside other code (e.g. a Telegram bot). The task can be stopped via `schedule_manager.stop()`.

**Figure 4 — DataUpdater scheduling flow**

```mermaid
sequenceDiagram
    participant user as "User code"
    participant DU as "DataUpdater"
    participant SM as "ScheduleManager"
    participant Data as "Data.update()"

    user->>DU: "update_every(60)"
    DU->>SM: "every(60).do(self.update)"
    SM->>DU: "start()"
    loop "every 60 seconds"
        SM->>DU: "update()"
        DU->>Data: "self.data.update()"
        Data-->>DU: "new Data instance"
        DU->>DU: "self._data = new_data"
    end
```

Sources: [vectorbt/data/updater.py:126-154]()

### Subclassing Pattern

Override `update()` to add pre/post-processing logic. Raise `vbt.CancelledError` (which is `schedule_.CancelledError`) to stop the loop from within the callback:

```python
class MyDataUpdater(vbt.DataUpdater):
    def update(self, count_limit=None):
        super().update()          # triggers Data.update() internally
        self.update_count += 1
        if count_limit is not None and self.update_count >= count_limit:
            raise vbt.CancelledError
```

Sources: [vectorbt/data/updater.py:16-98]()

---

## Settings

The `data` section of `vbt.settings` ([vectorbt/_settings.py]()) provides global defaults consumed by `Data.from_data`:

| Key | Default | Description |
|---|---|---|
| `data.tz_localize` | `None` | Applied to tz-naive index on construction |
| `data.tz_convert` | `None` | Converts index timezone |
| `data.missing_index` | `'nan'` | Index alignment strategy |
| `data.missing_columns` | `'raise'` | Column alignment strategy |
| `data.binance.*` | — | Default Binance client arguments |
| `data.ccxt.*` | — | Default CCXT exchange config |
| `data.alpaca.*` | — | Default Alpaca client arguments |

Sources: [vectorbt/data/base.py:491-503](), [vectorbt/data/custom.py:408-416](), [vectorbt/data/custom.py:640-662]()

---

## Merging Data from Multiple Sources

Symbols from different `Data` instances can be merged by combining their `data` dicts manually and calling `Data.from_data`:

```python
merged = vbt.Data.from_data(vbt.merge_dicts(data1.data, data2.data))
```

`align_index` will union (or intersect) the indices according to the `missing_index` policy. This is documented in [vectorbt/data/base.py:155-177]().

---

## Child Pages

- [Data Sources and Acquisition](#2.1) — Detailed reference for `Data.download()`, `download_symbol()`, `from_data()`, `get()`, and each built-in source class.
- [Data Updating and Scheduling](#2.2) — Detailed reference for `DataUpdater`, `update_every()`, `ScheduleManager` integration, and live-feed patterns.
- [OHLCV Accessors and Plotting](#2.3) — Document `vectorbt.ohlcv_accessors` and `px_accessors`: the `.vbt.ohlcv` accessor, candlestick/OHLC plotting, stats, and Plotly Express integration.

---

# Page: Data Sources and Acquisition

# Data Sources and Acquisition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_data.py](tests/test_data.py)
- [vectorbt/data/__init__.py](vectorbt/data/__init__.py)
- [vectorbt/data/base.py](vectorbt/data/base.py)
- [vectorbt/data/custom.py](vectorbt/data/custom.py)
- [vectorbt/data/updater.py](vectorbt/data/updater.py)

</details>



This document covers the data acquisition and management system in vectorbt, including the unified `Data` class interface and various data source implementations. The system provides a consistent API for downloading, storing, and updating financial data from multiple sources including Yahoo Finance, Binance, CCXT exchanges, and Alpaca, as well as synthetic data generation capabilities.

For information about data updating and scheduling, see [Stop-Based Exit Signals](#4.2).

## System Architecture

The vectorbt data system is built around a unified `Data` base class that provides consistent interfaces for different data sources. Each data provider implements the same core methods while handling source-specific details internally.

```mermaid
graph TB
    subgraph "Base Classes"
        Data["Data<br/>(base class)"]
        SyntheticData["SyntheticData<br/>(synthetic base)"]
    end
    
    subgraph "Real Data Sources"
        YFData["YFData<br/>(Yahoo Finance)"]
        BinanceData["BinanceData<br/>(Binance API)"]
        CCXTData["CCXTData<br/>(CCXT exchanges)"]
        AlpacaData["AlpacaData<br/>(Alpaca API)"]
    end
    
    subgraph "Synthetic Sources"
        GBMData["GBMData<br/>(Geometric Brownian Motion)"]
    end
    
    subgraph "Utilities"
        symbol_dict["symbol_dict<br/>(per-symbol kwargs)"]
        DataUpdater["DataUpdater<br/>(scheduling)"]
    end
    
    Data --> YFData
    Data --> BinanceData
    Data --> CCXTData
    Data --> AlpacaData
    Data --> SyntheticData
    SyntheticData --> GBMData
    
    Data -.-> symbol_dict
    Data -.-> DataUpdater
```

**Data Class Hierarchy and Components**

Sources: [vectorbt/data/base.py:291-292](), [vectorbt/data/custom.py:34-35](), [vectorbt/data/custom.py:177-178](), [vectorbt/data/custom.py:293-294](), [vectorbt/data/custom.py:549-550](), [vectorbt/data/custom.py:765-766](), [vectorbt/data/custom.py:93-94]()

## Base Data Class Interface

The `Data` class provides the foundational interface that all data sources implement. It manages data as a dictionary of pandas Series/DataFrames keyed by symbol and ensures consistent indexing across symbols.

### Core Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `download_symbol()` | Abstract method for downloading single symbol | Must be overridden by subclasses |
| `download()` | Downloads multiple symbols using `download_symbol()` | Implemented in base class |
| `update_symbol()` | Abstract method for updating single symbol | Must be overridden by subclasses |
| `update()` | Updates all symbols using `update_symbol()` | Implemented in base class |
| `from_data()` | Creates Data instance from existing data dict | Factory method |

```mermaid
graph LR
    subgraph "Data Workflow"
        symbols["symbols<br/>['BTC', 'ETH']"] --> download["download()"]
        download --> download_symbol["download_symbol()<br/>(per symbol)"]
        download_symbol --> align["align_index()<br/>align_columns()"]
        align --> data_dict["data dict<br/>{symbol: DataFrame}"]
        data_dict --> wrapper["ArrayWrapper<br/>(pandas integration)"]
        
        data_dict --> update["update()"]
        update --> update_symbol["update_symbol()<br/>(per symbol)"]
        update_symbol --> concat["concat old + new"]
        concat --> data_dict
    end
```

**Data Download and Update Flow**

Sources: [vectorbt/data/base.py:543-546](), [vectorbt/data/base.py:548-596](), [vectorbt/data/base.py:597-600](), [vectorbt/data/base.py:601-665](), [vectorbt/data/base.py:372-404](), [vectorbt/data/base.py:406-452]()

### Data Alignment and Normalization

The `Data` class automatically handles misaligned data across symbols by:

- **Index Alignment**: Uses `align_index()` to handle different time ranges across symbols
- **Column Alignment**: Uses `align_columns()` to ensure consistent column structure
- **Missing Data**: Configurable handling via `missing_index` and `missing_columns` parameters

```mermaid
graph TB
    subgraph "Before Alignment"
        btc["BTC<br/>2021-01-01 to 2021-01-10<br/>OHLCV columns"]
        eth["ETH<br/>2021-01-03 to 2021-01-12<br/>OHLCV columns"]
    end
    
    subgraph "Alignment Process"
        align_idx["align_index()<br/>Union: 2021-01-01 to 2021-01-12"]
        align_cols["align_columns()<br/>Common: OHLCV"]
    end
    
    subgraph "After Alignment"
        btc_aligned["BTC<br/>2021-01-01 to 2021-01-12<br/>OHLCV (NaN filled)"]
        eth_aligned["ETH<br/>2021-01-01 to 2021-01-12<br/>OHLCV (NaN filled)"]
    end
    
    btc --> align_idx
    eth --> align_idx
    align_idx --> align_cols
    align_cols --> btc_aligned
    align_cols --> eth_aligned
```

**Data Alignment Process**

Sources: [vectorbt/data/base.py:372-404](), [vectorbt/data/base.py:406-452](), [vectorbt/data/base.py:526-528]()

## Data Source Implementations

### Yahoo Finance (`YFData`)

Provides access to Yahoo Finance data through the `yfinance` library. Suitable for stocks and some cryptocurrency data, though data quality warnings apply.

```python
# Example usage pattern from the codebase
yf_data = vbt.YFData.download(
    "TSLA",
    start='2021-04-12 09:30:00 -0400',
    end='2021-04-12 09:35:00 -0400',
    interval='1m'
)
```

**Key Methods:**
- `download_symbol()`: Uses `yfinance.Ticker.history()` with timezone handling
- `update_symbol()`: Continues from last timestamp in existing data

Sources: [vectorbt/data/custom.py:177-178](), [vectorbt/data/custom.py:246-278](), [vectorbt/data/custom.py:280-287]()

### Binance (`BinanceData`)

Connects to Binance API through `python-binance` for cryptocurrency data with comprehensive OHLCV information.

**Key Features:**
- Progress tracking with `tqdm` for large downloads
- Rate limiting with configurable delays
- Automatic timestamp handling and filtering
- Returns 10 columns including volume metrics and trade counts

**Data Structure:**
```
Columns: Open, High, Low, Close, Volume, Close time, Quote volume, 
         Number of trades, Taker base volume, Taker quote volume
```

Sources: [vectorbt/data/custom.py:293-294](), [vectorbt/data/custom.py:401-536](), [vectorbt/data/custom.py:538-546]()

### CCXT (`CCXTData`)

Provides access to multiple cryptocurrency exchanges through the `ccxt` library, supporting dozens of exchanges with unified interface.

**Key Features:**
- Dynamic exchange instantiation by name
- Exchange-specific configuration support
- Retry mechanism for network errors
- Timeframe validation per exchange

Sources: [vectorbt/data/custom.py:549-550](), [vectorbt/data/custom.py:597-752](), [vectorbt/data/custom.py:754-762]()

### Alpaca (`AlpacaData`)

Connects to Alpaca Markets API for US stock data with both crypto and stock support detection.

**Features:**
- Automatic client type detection (crypto vs stock)
- Corporate action adjustments
- Feed selection (IEX, SIP, OTC)
- Timeframe parsing (e.g., '15m', '1h', '1d')

Sources: [vectorbt/data/custom.py:765-766](), [vectorbt/data/custom.py:814-898]()

### Synthetic Data (`GBMData`)

Generates synthetic price data using Geometric Brownian Motion for testing and simulation purposes.

```python
# Example from codebase
gbm_data = vbt.GBMData.download('GBM', start='2 hours ago', end='now', freq='1min', seed=42)
```

**Parameters:**
- `S0`: Initial price value
- `mu`: Drift (mean return)
- `sigma`: Volatility (standard deviation)
- `seed`: Random seed for reproducibility

Sources: [vectorbt/data/custom.py:93-94](), [vectorbt/data/custom.py:76-90](), [vectorbt/data/custom.py:129-174]()

## Per-Symbol Configuration

The `symbol_dict` class enables different parameters for different symbols in the same download operation:

```python
# Example pattern from documentation
start_value = vbt.symbol_dict({'RANDNX2': 200})
rand_data = RandomData.download(['RANDNX1', 'RANDNX2'], start_value=start_value)
```

This allows customization of download parameters on a per-symbol basis while maintaining a unified interface.

Sources: [vectorbt/data/base.py:279-281](), [vectorbt/data/base.py:454-464]()

## Data Integration Workflow

```mermaid
sequenceDiagram
    participant User
    participant Data as "Data.download()"
    participant Provider as "Provider.download_symbol()"
    participant API as "External API"
    participant Aligner as "Alignment System"
    
    User->>Data: download(['BTC', 'ETH'], **kwargs)
    Data->>Provider: download_symbol('BTC', kwargs_btc)
    Provider->>API: API request for BTC
    API-->>Provider: Raw BTC data
    Provider-->>Data: Normalized DataFrame
    
    Data->>Provider: download_symbol('ETH', kwargs_eth)
    Provider->>API: API request for ETH
    API-->>Provider: Raw ETH data
    Provider-->>Data: Normalized DataFrame
    
    Data->>Aligner: align_index({'BTC': df1, 'ETH': df2})
    Aligner-->>Data: Aligned data dict
    Data->>Aligner: align_columns(aligned_data)
    Aligner-->>Data: Final aligned data
    
    Data-->>User: Data instance with wrapper
```

**Data Acquisition Sequence**

Sources: [vectorbt/data/base.py:548-596](), [vectorbt/data/base.py:543-546](), [vectorbt/data/base.py:526-528]()

The vectorbt data system provides a robust foundation for acquiring and managing financial data from diverse sources while maintaining consistency and enabling advanced vectorized backtesting workflows. The unified interface abstracts away source-specific complexities while preserving the flexibility to customize behavior per symbol or data source.

---

# Page: Data Updating and Scheduling

# Data Updating and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_data.py](tests/test_data.py)
- [vectorbt/data/__init__.py](vectorbt/data/__init__.py)
- [vectorbt/data/base.py](vectorbt/data/base.py)
- [vectorbt/data/custom.py](vectorbt/data/custom.py)
- [vectorbt/data/updater.py](vectorbt/data/updater.py)
- [vectorbt/messaging/__init__.py](vectorbt/messaging/__init__.py)
- [vectorbt/messaging/telegram.py](vectorbt/messaging/telegram.py)

</details>



This page covers how vectorbt maintains and incrementally refreshes time-series data after an initial download: the `update()` / `update_symbol()` protocol on `Data`, the `DataUpdater` wrapper class, and its integration with `ScheduleManager` for periodic or background execution.

For information about how data is initially acquired from external sources (Yahoo Finance, Binance, CCXT, Alpaca, GBM), see [Data Sources and Acquisition](#2.1). For the `ScheduleManager` and `TelegramBot` used in automated signal workflows, see [Automation and Notifications](#9.3).

---

## The Update Protocol

Updating in vectorbt is a two-level protocol defined on the `Data` base class:

| Level | Method | Type | Role |
|---|---|---|---|
| Per-symbol | `Data.update_symbol(symbol, **kwargs)` | instance method | Fetch new rows for a single symbol |
| All symbols | `Data.update(**kwargs)` | instance method | Iterate over symbols, merge, return new `Data` |

The separation mirrors the download protocol (`download_symbol` / `download`), and allows subclasses to focus only on single-symbol logic while the base class handles merging, alignment, and deduplication.

**Data flow during an update:**

```mermaid
flowchart TD
    A["data.update(**kwargs)"] --> B["for each symbol k in self.data"]
    B --> C["select_symbol_kwargs(k, kwargs)"]
    C --> D["self.update_symbol(k, **_kwargs)"]
    D --> E["timezone handling\n(tz_localize / tz_convert)"]
    E --> F["align_index(new_data, missing=...)"]
    F --> G["align_columns(new_data, missing=...)"]
    G --> H["pd.concat(old, new) per symbol"]
    H --> I["drop duplicates: keep='last'"]
    I --> J["self.replace(wrapper=..., data=new_data)"]
```

Sources: [vectorbt/data/base.py:601-664]()

### Key behaviors of `Data.update()`

- Returns a **new** `Data` instance; the original is not mutated.
- Duplicate index entries (overlap between old and new data) are resolved by `keep='last'`, so the most recently fetched value wins. This handles partial candles that may have been updated on the exchange.
- Timezone coercion (`tz_localize`, `tz_convert`) is applied to the incoming data using the same settings stored on the existing instance.
- Multi-symbol index/column alignment follows `missing_index` and `missing_columns` settings from the original download, consistent with [Data Sources and Acquisition](#2.1).

---

## Implementing `update_symbol()`

Each data source subclass overrides `update_symbol()`. The standard pattern is:

1. Retrieve the original download kwargs stored on `self.download_kwargs`.
2. Filter them to the current symbol with `self.select_symbol_kwargs(symbol, self.download_kwargs)`.
3. Override `start` to be the last known index timestamp.
4. Merge caller-supplied overrides with `merge_dicts(download_kwargs, kwargs)`.
5. Call `self.download_symbol(symbol, **kwargs)` and return the result.

**Pattern diagram — per-source `update_symbol` implementations:**

```mermaid
classDiagram
    class Data {
        +download_kwargs: dict
        +data: dict
        +select_symbol_kwargs(symbol, kwargs) dict
        +update_symbol(symbol, **kwargs) SeriesFrame
        +update(**kwargs) Data
    }

    class YFData {
        +update_symbol(symbol, **kwargs)
        note: "start = self.data[symbol].index[-1]"
    }

    class BinanceData {
        +update_symbol(symbol, **kwargs)
        note: "start = last index, show_progress=False"
    }

    class CCXTData {
        +update_symbol(symbol, **kwargs)
        note: "start = last index, show_progress=False"
    }

    class AlpacaData {
        +update_symbol(symbol, **kwargs)
        note: "start = last index"
    }

    class SyntheticData {
        +update_symbol(symbol, **kwargs)
        note: "start = last index"
    }

    class GBMData {
        +update_symbol(symbol, **kwargs)
        note: "start = last index, S0 from iloc[-2], seed=None"
    }

    Data <|-- YFData
    Data <|-- BinanceData
    Data <|-- CCXTData
    Data <|-- AlpacaData
    Data <|-- SyntheticData
    SyntheticData <|-- GBMData
```

Sources: [vectorbt/data/custom.py:66-73](), [vectorbt/data/custom.py:163-174](), [vectorbt/data/custom.py:280-287](), [vectorbt/data/custom.py:538-546](), [vectorbt/data/custom.py:754-762]()

**Special case — `GBMData.update_symbol()`:**  
`GBMData` pops `S0` from `download_kwargs` and recomputes it from `self.data[symbol].iloc[-2]` (the second-to-last row) so the walk continues from the current price. It also forces `seed=None` to generate non-deterministic continuation data.

Sources: [vectorbt/data/custom.py:163-174]()

---

## `DataUpdater`

`DataUpdater` is a thin stateful wrapper around a `Data` instance that delegates to `ScheduleManager` for periodic execution. It lives in [vectorbt/data/updater.py]().

```mermaid
classDiagram
    class Configured {
        +update_config(**kwargs)
    }

    class DataUpdater {
        -_data: Data
        -_schedule_manager: ScheduleManager
        +data: Data
        +schedule_manager: ScheduleManager
        +update(**kwargs) None
        +update_every(*args, to, tags, in_background, start_kwargs, **kwargs) None
    }

    class ScheduleManager {
        +every(*args, to, tags) Job
        +start(**kwargs)
        +start_in_background(**kwargs)
        +stop()
    }

    class Data {
        +update(**kwargs) Data
        +wrapper: ArrayWrapper
    }

    Configured <|-- DataUpdater
    DataUpdater --> Data : "_data"
    DataUpdater --> ScheduleManager : "_schedule_manager"
    DataUpdater ..> ScheduleManager : "delegates scheduling"
```

Sources: [vectorbt/data/updater.py:16-154]()

### Constructor

```python
DataUpdater(data: tp.Data, schedule_manager: tp.Optional[ScheduleManager] = None, **kwargs)
```

- `data`: an existing `Data` instance (e.g. from `BinanceData.download(...)`).
- `schedule_manager`: if `None`, a fresh `ScheduleManager()` is created internally.
- Inherits from `Configured`, so the state (including `data`) is tracked in a config dict and can be serialized.

Sources: [vectorbt/data/updater.py:100-106]()

### `DataUpdater.update(**kwargs)`

[vectorbt/data/updater.py:126-135]()

Calls `self.data.update(**kwargs)`, replaces `self._data` with the returned new instance, and calls `self.update_config(data=self.data)` to keep the config in sync. Logs the new row count and time range at `INFO` level.

**To add pre/post-processing logic**, subclass `DataUpdater` and call `super().update()`:

```python
class MyDataUpdater(vbt.DataUpdater):
    def update(self, count_limit=None):
        prev_len = len(self.data.wrapper.index)
        super().update()
        new_len = len(self.data.wrapper.index)
        print(f"Added {new_len - prev_len} rows")
        self.update_count += 1
        if count_limit is not None and self.update_count >= count_limit:
            raise vbt.CancelledError
```

`CancelledError` signals the `ScheduleManager` to stop the loop.

Sources: [vectorbt/data/updater.py:25-52]()

### `DataUpdater.update_every(*args, ...)`

[vectorbt/data/updater.py:137-153]()

Registers `self.update` as a scheduled job and starts the loop.

| Parameter | Type | Description |
|---|---|---|
| `*args` | positional | Passed to `ScheduleManager.every()` — e.g. `60` for 60 seconds |
| `to` | int | Upper bound for the interval range |
| `tags` | iterable | Tags to attach to the job for selective cancellation |
| `in_background` | bool | If `True`, runs as an `asyncio` background task |
| `start_kwargs` | dict | Keyword arguments forwarded to `ScheduleManager.start()` or `start_in_background()` |
| `**kwargs` | any | Forwarded to `DataUpdater.update()` on each tick |

When `in_background=True`, the schedule runs concurrently and control returns immediately to the caller. The updater can be stopped via `data_updater.schedule_manager.stop()`.

---

## `ScheduleManager` Integration

`ScheduleManager` (from `vectorbt/utils/schedule_.py`) manages a list of `schedule`-library jobs and provides both foreground (`start`) and background (`start_in_background`) execution modes.

```mermaid
sequenceDiagram
    participant User
    participant DataUpdater
    participant ScheduleManager
    participant Data

    User->>DataUpdater: update_every(60, in_background=False)
    DataUpdater->>ScheduleManager: every(60).do(self.update)
    DataUpdater->>ScheduleManager: start()
    loop "Every 60 seconds"
        ScheduleManager->>DataUpdater: update()
        DataUpdater->>Data: data.update()
        Data-->>DataUpdater: new Data instance
        DataUpdater->>DataUpdater: self._data = new_data
    end
    Note over DataUpdater,ScheduleManager: "Raises CancelledError to stop"
```

Sources: [vectorbt/data/updater.py:137-153]()

When `in_background=True`:
- `ScheduleManager.start_in_background()` launches an asyncio task.
- The main thread is free to run other code (e.g. a Telegram bot polling loop).
- The task is cancelled by calling `schedule_manager.stop()`.

---

## Execution Modes

| Mode | How to invoke | Blocking? | Stop mechanism |
|---|---|---|---|
| Foreground | `update_every(60)` | Yes | `raise CancelledError` inside `update()` |
| Background | `update_every(60, in_background=True)` | No | `schedule_manager.stop()` |
| Manual | `data = data.update()` | Yes (one shot) | N/A |

---

## Live Data Feed Pattern

The typical pattern for a live data feed combines `DataUpdater` with a background thread and application logic in the `update()` override.

**Architecture of the TelegramSignals example:**

```mermaid
flowchart LR
    subgraph "Background asyncio loop"
        SM["ScheduleManager\n(every 60s)"]
        DU["MyDataUpdater\n.update()"]
        SM --> DU
    end

    subgraph "Data layer"
        CCXTData["CCXTData\n.update()"]
        DataStore["self._data\n(Data instance)"]
        DU --> CCXTData
        CCXTData --> DataStore
    end

    subgraph "Signal processing"
        BBANDS["IndicatorFactory\n.from_talib('BBANDS').run(...)"]
        DU --> BBANDS
        BBANDS --> Signals["crossed_above / crossed_below"]
    end

    subgraph "Telegram foreground"
        TB["MyTelegramBot\n(TelegramBot)"]
        TB --> InfoCB["info_callback\n(CommandHandler)"]
        DU --> TB
    end

    Signals --> TB
```

Sources: [vectorbt/data/updater.py:126-154](), [vectorbt/messaging/telegram.py:121-180]()

**Key coordination points in the TelegramSignals notebook:**

- `MyDataUpdater.__init__` receives both the `Data` instance and the `TelegramBot` instance.
- After each `super().update()` call, `self.telegram_bot.data` is replaced with `self.data` so the bot always reads from the freshest data.
- The Telegram bot runs in its own background thread (started with `telegram_bot.start(in_background=True)`), while the data updater runs in a separate asyncio background task started with `data_updater.update_every(UPDATE_EVERY, in_background=False)` (blocking the notebook cell until stopped).

---

## Persistence

`DataUpdater` inherits from `Configured` (and transitively `Pickleable`), so the full state — including the current `Data` instance — can be serialized. `Data` itself also inherits from `Pickleable`:

```python
data.save('my_data')
data = MyDataClass.load('my_data')
```

This allows resuming an update loop from a previously checkpointed dataset without re-downloading the full history.

Sources: [vectorbt/data/base.py:196-214](), [vectorbt/data/updater.py:100-135]()

---

## Summary Reference

| Symbol | File | Role |
|---|---|---|
| `Data.update_symbol` | `vectorbt/data/base.py` | Abstract per-symbol update; override in subclasses |
| `Data.update` | `vectorbt/data/base.py` | Orchestrates per-symbol updates, merges, returns new `Data` |
| `Data.download_kwargs` | `vectorbt/data/base.py` | Stores original download kwargs for re-use in `update_symbol` |
| `Data.select_symbol_kwargs` | `vectorbt/data/base.py` | Filters `symbol_dict` kwargs for a given symbol |
| `DataUpdater` | `vectorbt/data/updater.py` | Stateful updater; holds `Data` and `ScheduleManager` |
| `DataUpdater.update` | `vectorbt/data/updater.py` | Calls `data.update()`, updates internal state |
| `DataUpdater.update_every` | `vectorbt/data/updater.py` | Schedules `update` via `ScheduleManager` |
| `ScheduleManager` | `vectorbt/utils/schedule_.py` | Job scheduler; foreground and background execution |
| `CancelledError` | `vectorbt/utils/schedule_.py` | Raised inside `update()` to stop the loop |
| `YFData.update_symbol` | `vectorbt/data/custom.py` | Sets `start` to last index timestamp |
| `BinanceData.update_symbol` | `vectorbt/data/custom.py` | Sets `start`, disables progress bar |
| `CCXTData.update_symbol` | `vectorbt/data/custom.py` | Sets `start`, disables progress bar |
| `GBMData.update_symbol` | `vectorbt/data/custom.py` | Recomputes `S0` from last price; `seed=None` |

---

# Page: OHLCV Accessors and Plotting

# OHLCV Accessors and Plotting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/_settings.py](vectorbt/_settings.py)
- [vectorbt/generic/plotting.py](vectorbt/generic/plotting.py)
- [vectorbt/ohlcv_accessors.py](vectorbt/ohlcv_accessors.py)
- [vectorbt/px_accessors.py](vectorbt/px_accessors.py)
- [vectorbt/utils/__init__.py](vectorbt/utils/__init__.py)
- [vectorbt/utils/figure.py](vectorbt/utils/figure.py)

</details>



This page documents `vectorbt.ohlcv_accessors` and `vectorbt.px_accessors`, focusing on the `.vbt.ohlcv` accessor for handling Open, High, Low, Close, Volume (OHLCV) data. It covers how to access OHLCV components, generate statistics, and create various plots, including candlestick charts, with integration into Plotly Express.

## OHLCV Accessor (`.vbt.ohlcv`)

The `OHLCVDFAccessor` provides a convenient way to interact with OHLCV data stored in a pandas DataFrame. It is registered as a DataFrame accessor under both `.vbt.ohlc` and `.vbt.ohlcv` [vectorbt/ohlcv_accessors.py:124-125]().

### Initialization and Column Naming

When initializing `OHLCVDFAccessor`, `vectorbt` attempts to automatically identify OHLCV columns based on common names like 'open', 'high', 'low', 'close', and 'volume' (case-insensitive). If your DataFrame uses different column names, you can specify them using the `column_names` argument during accessor instantiation or by configuring `vectorbt.settings['ohlcv']['column_names']` [vectorbt/ohlcv_accessors.py:18-21]().

The `column_names` property of the accessor merges the default settings with any provided custom names [vectorbt/ohlcv_accessors.py:137-143](). The `get_column(col_name)` method retrieves a specific OHLCV column by its logical name (e.g., 'open') [vectorbt/ohlcv_accessors.py:145-152]().

```python
import pandas as pd
import vectorbt as vbt

df = pd.DataFrame({
    'my_open1': [2, 3, 4, 3.5, 2.5],
    'my_high2': [3, 4, 4.5, 4, 3],
    'my_low3': [1.5, 2.5, 3.5, 2.5, 1.5],
    'my_close4': [2.5, 3.5, 4, 3, 2],
    'my_volume5': [10, 11, 10, 9, 10]
})

# vectorbt can't find columns by default
print(df.vbt.ohlcv.get_column('open'))

my_column_names = dict(
    open='my_open1',
    high='my_high2',
    low='my_low3',
    close='my_close4',
    volume='my_volume5',
)
ohlcv_acc = df.vbt.ohlcv(freq='d', column_names=my_column_names)
print(ohlcv_acc.get_column('open'))
```

Sources:
* [vectorbt/ohlcv_accessors.py:18-21]()
* [vectorbt/ohlcv_accessors.py:124-125]()
* [vectorbt/ohlcv_accessors.py:137-143]()
* [vectorbt/ohlcv_accessors.py:145-152]()

### OHLCV Properties

The accessor provides direct properties to access the individual OHLCV components as pandas Series:
* `open`: Open prices [vectorbt/ohlcv_accessors.py:154-156]()
* `high`: High prices [vectorbt/ohlcv_accessors.py:158-160]()
* `low`: Low prices [vectorbt/ohlcv_accessors.py:162-164]()
* `close`: Close prices [vectorbt/ohlcv_accessors.py:166-168]()
* `volume`: Volume data [vectorbt/ohlcv_accessors.py:190-192]()

It also provides an `ohlc` property that returns a DataFrame containing the 'open', 'high', 'low', and 'close' Series concatenated [vectorbt/ohlcv_accessors.py:170-188]().

Sources:
* [vectorbt/ohlcv_accessors.py:154-156]()
* [vectorbt/ohlcv_accessors.py:158-160]()
* [vectorbt/ohlcv_accessors.py:162-164]()
* [vectorbt/ohlcv_accessors.py:166-168]()
* [vectorbt/ohlcv_accessors.py:170-188]()
* [vectorbt/ohlcv_accessors.py:190-192]()

### OHLCV Statistics

The `OHLCVDFAccessor` inherits from `GenericDFAccessor` and thus provides a `stats()` method for generating various statistics. The default metrics for OHLCV data include:
* `Start`: First index value.
* `End`: Last index value.
* `Period`: Time difference between start and end.
* `First Price`: The first valid OHLC price, calculated using `first_price()` [vectorbt/ohlcv_accessors.py:104-106]().
* `Lowest Price`: The minimum low price.
* `Highest Price`: The maximum high price.
* `Last Price`: The last valid OHLC price, calculated using `last_price()` [vectorbt/ohlcv_accessors.py:109-111]().
* `First Volume`: The first valid volume, calculated using `first_volume()` [vectorbt/ohlcv_accessors.py:114-116]().
* `Lowest Volume`: The minimum volume.
* `Highest Volume`: The maximum volume.
* `Last Volume`: The last valid volume, calculated using `last_volume()` [vectorbt/ohlcv_accessors.py:119-121]().

These metrics are defined in the `_metrics` Config object within the `OHLCVDFAccessor` class [vectorbt/ohlcv_accessors.py:208-210](). The `stats_defaults` property merges the generic accessor defaults with OHLCV-specific settings from `vectorbt.settings['ohlcv']['stats']` [vectorbt/ohlcv_accessors.py:197-207]().

```python
ohlcv_acc.stats()
```

Sources:
* [vectorbt/ohlcv_accessors.py:104-106]()
* [vectorbt/ohlcv_accessors.py:109-111]()
* [vectorbt/ohlcv_accessors.py:114-116]()
* [vectorbt/ohlcv_accessors.py:119-121]()
* [vectorbt/ohlcv_accessors.py:197-207]()
* [vectorbt/ohlcv_accessors.py:208-210]()

### OHLCV Plotting

The `OHLCVDFAccessor` provides a `plots()` method for visualizing OHLCV data. It supports various plot types, including candlestick charts. The primary subplot for OHLCV data is generated by `OHLCVDFAccessor.plot` [vectorbt/ohlcv_accessors.py:300-302](), which can render candlestick or OHLC plots.

The `plot` method takes several arguments to customize the plot:
* `plot_type`: 'candlestick' or 'ohlc' [vectorbt/ohlcv_accessors.py:300-302]().
* `add_trace_kwargs`: Keyword arguments passed to `fig.add_trace` [vectorbt/ohlcv_accessors.py:303-305]().
* `candlestick_kwargs`: Keyword arguments for `go.Candlestick` [vectorbt/ohlcv_accessors.py:306-308]().
* `ohlc_kwargs`: Keyword arguments for `go.Ohlc` [vectorbt/ohlcv_accessors.py:309-311]().
* `volume`: Whether to plot volume [vectorbt/ohlcv_accessors.py:312-314]().
* `volume_trace_kwargs`: Keyword arguments for the volume trace [vectorbt/ohlcv_accessors.py:315-317]().
* `volume_add_trace_kwargs`: Keyword arguments for adding the volume trace [vectorbt/ohlcv_accessors.py:318-320]().
* `xaxis_kwargs`, `yaxis_kwargs`: Keyword arguments for x and y axes [vectorbt/ohlcv_accessors.py:321-323]().
* `fig`: An existing Plotly figure to add traces to [vectorbt/ohlcv_accessors.py:324-326]().
* `**layout_kwargs`: Additional keyword arguments for the figure layout [vectorbt/ohlcv_accessors.py:327-329]().

The plotting function uses `make_subplots` from `vectorbt.utils.figure` to create a figure with subplots, if volume is to be plotted, to accommodate both price and volume charts [vectorbt/ohlcv_accessors.py:339-340](). It then adds `go.Candlestick` or `go.Ohlc` traces based on `plot_type` [vectorbt/ohlcv_accessors.py:350-369](). If `volume` is True, it adds a `go.Bar` trace for volume [vectorbt/ohlcv_accessors.py:371-390]().

```python
ohlcv_acc.plots(settings=dict(plot_type='candlestick'))
```

Sources:
* [vectorbt/ohlcv_accessors.py:300-302]()
* [vectorbt/ohlcv_accessors.py:303-305]()
* [vectorbt/ohlcv_accessors.py:306-308]()
* [vectorbt/ohlcv_accessors.py:309-311]()
* [vectorbt/ohlcv_accessors.py:312-314]()
* [vectorbt/ohlcv_accessors.py:315-317]()
* [vectorbt/ohlcv_accessors.py:318-320]()
* [vectorbt/ohlcv_accessors.py:321-323]()
* [vectorbt/ohlcv_accessors.py:324-326]()
* [vectorbt/ohlcv_accessors.py:327-329]()
* [vectorbt/ohlcv_accessors.py:339-340]()
* [vectorbt/ohlcv_accessors.py:350-369]()
* [vectorbt/ohlcv_accessors.py:371-390]()

### OHLCV Accessor Class Diagram

```mermaid
classDiagram
    direction LR
    class GenericAccessor {
        +stats_defaults
        +plots_defaults
    }
    class GenericDFAccessor {
        +__init__(obj, **kwargs)
    }
    class OHLCVDFAccessor {
        -_column_names
        +column_names
        +get_column(col_name)
        +open
        +high
        +low
        +close
        +ohlc
        +volume
        +stats_defaults
        -_metrics
        +plot(...)
        -_subplots
    }
    class Config {
        +merge_dicts()
    }
    class settings {
        +ohlcv
        +plotting
    }
    class dispatch {
        +bfill_1d()
        +ffill_1d()
    }
    class pandas_DataFrame {
        +vbt.ohlcv
    }
    class plotly_graph_objects_Figure {
        +add_trace()
        +update_layout()
    }
    class plotly_graph_objects_Candlestick
    class plotly_graph_objects_Ohlc
    class plotly_graph_objects_Bar

    GenericAccessor <|-- GenericDFAccessor
    GenericDFAccessor <|-- OHLCVDFAccessor
    OHLCVDFAccessor ..> settings : uses
    OHLCVDFAccessor ..> Config : uses
    OHLCVDFAccessor ..> dispatch : uses
    OHLCVDFAccessor ..> plotly_graph_objects_Figure : creates/modifies
    OHLCVDFAccessor ..> plotly_graph_objects_Candlestick : creates
    OHLCVDFAccessor ..> plotly_graph_objects_Ohlc : creates
    OHLCVDFAccessor ..> plotly_graph_objects_Bar : creates
    pandas_DataFrame "1" -- "*" OHLCVDFAccessor : has accessor
```
Title: OHLCVDFAccessor Class Diagram
Sources:
* [vectorbt/ohlcv_accessors.py:126-132]()
* [vectorbt/ohlcv_accessors.py:134-143]()
* [vectorbt/ohlcv_accessors.py:145-152]()
* [vectorbt/ohlcv_accessors.py:154-156]()
* [vectorbt/ohlcv_accessors.py:158-160]()
* [vectorbt/ohlcv_accessors.py:162-164]()
* [vectorbt/ohlcv_accessors.py:166-168]()
* [vectorbt/ohlcv_accessors.py:170-188]()
* [vectorbt/ohlcv_accessors.py:190-192]()
* [vectorbt/ohlcv_accessors.py:197-207]()
* [vectorbt/ohlcv_accessors.py:208-210]()
* [vectorbt/ohlcv_accessors.py:300-302]()
* [vectorbt/ohlcv_accessors.py:410-412]()
* [vectorbt/generic/accessors.py]()
* [vectorbt/_settings.py]()
* [vectorbt/utils/config.py]()
* [vectorbt/generic/dispatch.py]()
* [vectorbt/utils/figure.py]()

## Plotly Express Accessors (`.vbt.px`)

The `vectorbt.px_accessors` module provides accessors for pandas Series and DataFrames to directly use Plotly Express functions. These accessors are registered as `.vbt.px` for both Series (`PXSRAccessor`) and DataFrames (`PXDFAccessor`) [vectorbt/px_accessors.py:98-99](), [vectorbt/px_accessors.py:109-110]().

### Attaching Plotly Express Methods

The `attach_px_methods` decorator [vectorbt/px_accessors.py:24-72]() dynamically attaches all Plotly Express functions that accept a `data_frame` argument (or `imshow`) as methods to the `PXAccessor` class. This allows users to call `px.bar()`, `px.line()`, etc., directly on their Series or DataFrame objects via `.vbt.px`.

When a Plotly Express method is called through the accessor, it performs the following:
1. Retrieves plotting layout settings from `vectorbt.settings['plotting']['layout']` [vectorbt/px_accessors.py:38-45]().
2. Handles `category_orders` for color arguments to ensure correct categorical plotting [vectorbt/px_accessors.py:46-54]().
3. Cleans Series names and DataFrame column/index labels to be compatible with Plotly [vectorbt/px_accessors.py:56-62](), using `clean_labels` [vectorbt/generic/plotting.py:32-40]().
4. Calls the original Plotly Express function with the processed data and arguments [vectorbt/px_accessors.py:64-69]().
5. Wraps the resulting Plotly figure using `make_figure` from `vectorbt.utils.figure` to apply `vectorbt`'s default layout settings [vectorbt/px_accessors.py:66-69](), [vectorbt/utils/figure.py:85-97]().

```python
import pandas as pd
import vectorbt as vbt

vbt.settings.set_theme('seaborn') # Set a theme for plotting

s = pd.Series([1, 2, 3, 2, 1], name='MySeries')
s.vbt.px.bar(title='My Bar Chart')
```

Sources:
* [vectorbt/px_accessors.py:24-72]()
* [vectorbt/px_accessors.py:38-45]()
* [vectorbt/px_accessors.py:46-54]()
* [vectorbt/px_accessors.py:56-62]()
* [vectorbt/px_accessors.py:64-69]()
* [vectorbt/px_accessors.py:98-99]()
* [vectorbt/px_accessors.py:109-110]()
* [vectorbt/generic/plotting.py:32-40]()
* [vectorbt/utils/figure.py:85-97]()
* [vectorbt/_settings.py:107-108]()

### Plotly Express Accessor Class Diagram

```mermaid
classDiagram
    direction LR
    class BaseAccessor {
        +__init__(obj, **kwargs)
    }
    class BaseSRAccessor {
        +__init__(obj, **kwargs)
    }
    class BaseDFAccessor {
        +__init__(obj, **kwargs)
    }
    class PXAccessor {
        +<PX_FUNC_NAME>(...)
    }
    class PXSRAccessor {
        +__init__(obj, **kwargs)
    }
    class PXDFAccessor {
        +__init__(obj, **kwargs)
    }
    class plotly_express {
        +bar()
        +line()
        +scatter()
        +imshow()
        +...
    }
    class settings {
        +plotting
    }
    class make_figure {
        +make_figure()
    }
    class clean_labels {
        +clean_labels()
    }

    BaseAccessor <|-- PXAccessor
    PXAccessor <|-- PXSRAccessor
    PXAccessor <|-- PXDFAccessor

    PXSRAccessor ..> BaseSRAccessor : inherits
    PXDFAccessor ..> BaseDFAccessor : inherits

    PXAccessor ..> plotly_express : calls methods dynamically
    PXAccessor ..> settings : uses
    PXAccessor ..> make_figure : uses
    PXAccessor ..> clean_labels : uses
    pandas_Series "1" -- "*" PXSRAccessor : has accessor
    pandas_DataFrame "1" -- "*" PXDFAccessor : has accessor
```
Title: Plotly Express Accessor Class Diagram
Sources:
* [vectorbt/px_accessors.py:24-72]()
* [vectorbt/px_accessors.py:76-79]()
* [vectorbt/px_accessors.py:94-96]()
* [vectorbt/px_accessors.py:98-104]()
* [vectorbt/px_accessors.py:109-115]()
* [vectorbt/base/accessors.py]()
* [vectorbt/generic/plotting.py:32-40]()
* [vectorbt/utils/figure.py:85-97]()
* [vectorbt/_settings.py]()

---

# Page: Indicators

# Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/indicators/__init__.py](vectorbt/indicators/__init__.py)
- [vectorbt/indicators/basic.py](vectorbt/indicators/basic.py)
- [vectorbt/indicators/factory.py](vectorbt/indicators/factory.py)
- [vectorbt/indicators/nb.py](vectorbt/indicators/nb.py)

</details>



This page is an overview of the vectorbt indicators subsystem: its architecture, the factory-based pattern for defining and running indicators, the built-in indicator classes, and the bridges to third-party technical analysis libraries. For deep technical detail on `IndicatorFactory` internals, see [IndicatorFactory System](#3.1). For the built-in indicators, see [Built-in Technical Indicators](#3.2). For third-party library integration, see [External Library Integration](#3.3). For writing your own indicators from scratch, see [Creating Custom Indicators](#10.1).

---

## Purpose

The indicator subsystem provides a uniform interface for defining, executing, and analyzing technical indicators across arbitrary combinations of inputs and parameters. The core design goal is to decouple indicator *logic* from the mechanics of broadcasting, parameter grid expansion, caching, and output labeling. Users write a calculation function; the factory handles everything else.

All public symbols are exported from `vectorbt/indicators/__init__.py` and are accessible as `vbt.MA`, `vbt.BBANDS`, `vbt.IndicatorFactory`, `vbt.talib()`, etc.

Sources: [vectorbt/indicators/__init__.py:1-32]()

---

## Module Structure

**Module layout diagram: indicators subsystem**

```mermaid
graph TD
    init["vectorbt/indicators/__init__.py\nPublic exports:\nMA MSTD BBANDS RSI STOCH MACD ATR OBV\nIndicatorFactory talib() pandas_ta() ta()"]
    factory["vectorbt/indicators/factory.py\nIndicatorFactory\nIndicatorBase\nrun_pipeline()"]
    basic["vectorbt/indicators/basic.py\nMA MSTD BBANDS RSI\nSTOCH MACD ATR OBV"]
    nb["vectorbt/indicators/nb.py\nNumba-compiled functions:\nma_nb mstd_nb rsi_*_nb\nstoch_*_nb macd_*_nb\natr_*_nb obv_custom_nb"]
    configs["vectorbt/indicators/configs.py\nflex_col_param_config\nflex_elem_param_config"]
    generic_nb["vectorbt/generic/nb.py\nrolling_mean_nb\newm_mean_nb etc."]
    dispatch["vectorbt/indicators/dispatch.py\nEngine dispatch for indicators"]

    init --> factory
    init --> basic
    basic --> factory
    basic --> nb
    basic --> dispatch
    factory --> configs
    nb --> generic_nb
```

Sources: [vectorbt/indicators/__init__.py:1-32](), [vectorbt/indicators/basic.py:1-70](), [vectorbt/indicators/nb.py:1-30]()

---

## The Factory Pattern

Every indicator in vectorbt, including the built-in ones, is produced by `IndicatorFactory` defined in [vectorbt/indicators/factory.py](). The factory accepts a *configuration* (input names, parameter names, output names, calculation function) and returns a fully-formed Python class.

**Factory instantiation flow**

```mermaid
flowchart LR
    A["IndicatorFactory(...)"] --> B["from_apply_func(apply_func_nb, ...)\nor from_custom_func(custom_func, ...)"]
    B --> C["Generated class\ne.g. MA BBANDS RSI"]
    C --> D["MyInd.run(...)\nor MyInd.run_combs(...)"]
    D --> E["run_pipeline()"]
    E --> F["broadcast inputs/params\ncache_func\napply per param\nconcatenate outputs"]
    F --> G["IndicatorBase instance\n.ma .rsi .upper etc."]
```

Sources: [vectorbt/indicators/factory.py:1-176]()

The two main factory entry points:

| Method | Use case |
|---|---|
| `from_apply_func(apply_func_nb, ...)` | Numba-compiled or plain Python function called once per parameter combination |
| `from_custom_func(custom_func, ...)` | Full control: receives all parameter combinations at once |

A third class method, `from_talib` / `from_pandas_ta` / `from_ta`, wraps external library functions automatically. These are exposed as `vbt.talib()`, `vbt.pandas_ta()`, and `vbt.ta()` via [vectorbt/indicators/__init__.py:14-26]().

---

## Built-in Indicators

All built-in indicators are defined in [vectorbt/indicators/basic.py]() and their Numba kernels live in [vectorbt/indicators/nb.py](). The pattern is identical for each: create an `IndicatorFactory` instance, call `from_apply_func` or `from_custom_func`, then subclass the result to attach a `plot()` method and docstring.

**Built-in indicator class map**

```mermaid
graph LR
    MA["MA\nclose -> ma\nparams: window ewm\ncache: ma_cache_nb\napply: ma_apply_nb"]
    MSTD["MSTD\nclose -> mstd\nparams: window ewm\ncache: mstd_cache_nb\napply: mstd_apply_nb"]
    BBANDS["BBANDS\nclose -> middle upper lower\n+percent_b bandwidth\nparams: window ewm alpha\ncache: bb_cache_nb\napply: bb_apply_nb"]
    RSI["RSI\nclose -> rsi\nparams: window ewm\ncache: rsi_cache_nb\napply: rsi_apply_nb"]
    STOCH["STOCH\nhigh low close -> percent_k percent_d\nparams: k_window d_window d_ewm\ncache: stoch_cache_nb\napply: stoch_apply_nb"]
    MACD["MACD\nclose -> macd signal\n+hist\nparams: fast_window slow_window signal_window macd_ewm signal_ewm\ncache: macd_cache_nb\napply: macd_apply_nb"]
    ATR["ATR\nhigh low close -> tr atr\nparams: window ewm\ncache: atr_cache_nb\napply: atr_apply_nb"]
    OBV["OBV\nclose volume -> obv\nno params\ncustom: obv_custom_nb"]
```

Sources: [vectorbt/indicators/basic.py:76-807](), [vectorbt/indicators/nb.py:23-214]()

### Summary table

| Class | Inputs | Parameters | Outputs | Notes |
|---|---|---|---|---|
| `MA` | `close` | `window`, `ewm` | `ma` | SMA or EMA via `ewm` flag |
| `MSTD` | `close` | `window`, `ewm` | `mstd` | Rolling or EW std deviation |
| `BBANDS` | `close` | `window`, `ewm`, `alpha` | `middle`, `upper`, `lower` | Also exposes `percent_b`, `bandwidth` as lazy props |
| `RSI` | `close` | `window`, `ewm` | `rsi` | Default window=14 |
| `STOCH` | `high`, `low`, `close` | `k_window`, `d_window`, `d_ewm` | `percent_k`, `percent_d` | Default k=14, d=3 |
| `MACD` | `close` | `fast_window`, `slow_window`, `signal_window`, `macd_ewm`, `signal_ewm` | `macd`, `signal` | Also exposes `hist` as lazy prop |
| `ATR` | `high`, `low`, `close` | `window`, `ewm` | `tr`, `atr` | Default ewm=True |
| `OBV` | `close`, `volume` | *(none)* | `obv` | Uses `from_custom_func` |

Sources: [vectorbt/indicators/basic.py:76-807]()

### Caching in built-in indicators

Each indicator with a `window` parameter uses a separate `cache_func` that pre-computes all unique (window, ewm) combinations before the per-parameter `apply_func` runs. This prevents redundant computation when scanning many parameter values.

For example, `MA` uses `ma_cache_nb` which iterates the full list of window/ewm combos and stores results keyed by `hash((window, ewm))`. The apply function `ma_apply_nb` then simply looks up the cached result.

Sources: [vectorbt/indicators/nb.py:40-65]()

---

## Running an Indicator

Once a factory-built class exists, there are two run methods.

### `run()`

Runs the indicator for all supplied parameter combinations. Inputs are broadcast to a common shape; parameters are broadcast to a common count.

```
fast_ma = vbt.MA.run(price, window=10)
slow_ma = vbt.MA.run(price, window=50)
```

Passing a list to any parameter produces multiple output columns, one per value:

```
ma = vbt.MA.run(price, window=[10, 20, 50])
```

The output `ma.ma` will be a DataFrame with a multi-level column index encoding the parameter values. Each built-in indicator's output property mirrors its `output_names` entry.

### `run_combs()`

Generates all *r*-combinations of parameters and returns multiple indicator instances. These can be compared directly (e.g. for crossover signals). Uses `run_unique=True` internally so that each unique parameter value is computed only once.

```
fast, slow = vbt.MA.run_combs(price, window=np.arange(2, 101), r=2,
                               short_names=["fast", "slow"])
entries = fast.ma_crossed_above(slow.ma)
```

Sources: [vectorbt/indicators/factory.py:123-170]()

---

## Signal Generation from Outputs

For each name in `input_names`, `output_names`, `in_output_names`, and `custom_output_props`, the factory generates comparison and crossover helper methods automatically. The exact set of methods depends on the `dtype` declared in `attr_settings`.

| dtype | Generated methods |
|---|---|
| `np.float64` | `{name}_above`, `{name}_below`, `{name}_equal`, `{name}_stats` |
| `np.bool_` | `{name}_and`, `{name}_or`, `{name}_xor`, `{name}_stats` |
| Enum (namedtuple) | `{name}_readable`, `{name}_stats` |

Crossover methods like `{name}_crossed_above` and `{name}_crossed_below` are also generated for float outputs, using vectorbt's signal utilities internally.

```
entries = fast_ma.ma_crossed_above(slow_ma)
exits  = fast_ma.ma_crossed_below(slow_ma)
```

Sources: [vectorbt/indicators/factory.py:987-1060]()

---

## Indexing

Every indicator instance supports pandas-style indexing for selecting a specific parameter and column subset:

```
ma = vbt.MA.run(price, [2, 3])
ma[(2, 'b')]        # single column by (window, asset)
ma.window_loc[2]    # all columns for window=2
```

This works because the indicator class inherits from `IndicatorBase`, which uses `ArrayWrapper` for index and column management and attaches `{param}_loc` indexers via `build_param_indexer`.

Sources: [vectorbt/indicators/factory.py:1063-1090]()

---

## Third-party Library Shortcuts

The three factory class methods for wrapping external libraries are also available as module-level shortcuts:

| Shortcut | Factory method | Library |
|---|---|---|
| `vbt.talib("BBANDS")` | `IndicatorFactory.from_talib` | TA-Lib |
| `vbt.pandas_ta("bbands")` | `IndicatorFactory.from_pandas_ta` | pandas-ta |
| `vbt.ta("BollingerBands")` | `IndicatorFactory.from_ta` | ta |

Each of these returns a fully-formed indicator class with the same `.run()` interface, parameter broadcasting, and output properties as any native vectorbt indicator.

Sources: [vectorbt/indicators/__init__.py:14-26]()

---

## Integration with the Broader System

**How indicators fit into a strategy pipeline**

```mermaid
flowchart TD
    data["YFData / CCXTData\n.get('Close') etc."]
    ind["IndicatorFactory-built class\ne.g. MA BBANDS RSI"]
    signals["SignalsAccessor\nentries exits\nvia _crossed_above etc."]
    portfolio["Portfolio.from_signals()\n.stats() .plot()"]

    data -->|"price Series/DataFrame"| ind
    ind -->|"output arrays\n.ma .rsi .upper etc."| signals
    signals --> portfolio
```

The indicator outputs are plain pandas DataFrames (wrapped by `ArrayWrapper`), so they integrate directly with the `.vbt` accessor and any pandas operation. Parameter-level column indices from the indicator are preserved throughout the portfolio simulation and appear in `stats()` output.

Sources: [vectorbt/indicators/factory.py:1-30](), [vectorbt/indicators/basic.py:1-25](), [vectorbt/indicators/__init__.py:1-7]()

---

# Page: IndicatorFactory System

# IndicatorFactory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_base.py](tests/test_base.py)
- [tests/test_indicators.py](tests/test_indicators.py)
- [tests/test_returns.py](tests/test_returns.py)
- [vectorbt/indicators/configs.py](vectorbt/indicators/configs.py)
- [vectorbt/indicators/factory.py](vectorbt/indicators/factory.py)

</details>



This page covers the `IndicatorFactory` class in `vectorbt/indicators/factory.py` [vectorbt/indicators/factory.py:1-3957](), including how it constructs indicator classes, how the `run_pipeline` engine executes them, parameter broadcasting rules, caching patterns, and what the generated class exposes. For documentation on the built-in indicators that use this system, see [Built-in Technical Indicators](#3.2). For wrapping third-party libraries via the factory, see [External Library Integration](#3.3). For a guide to writing your own indicators from scratch, see [Trading Strategy Examples](#9.1).

---

## What IndicatorFactory Does

`IndicatorFactory` is a code-generation system. You supply it with a description of an indicator (input names, parameter names, output names, a calculation function) and it produces a fully-featured Python class [vectorbt/indicators/factory.py:1-10](). That class can:

- Accept and broadcast multi-column input arrays [vectorbt/indicators/factory.py:26]()
- Accept scalar or list-valued parameter grids [vectorbt/indicators/factory.py:29]()
- Execute the calculation for every parameter combination [vectorbt/indicators/factory.py:16]()
- Return outputs as pandas DataFrames with a parameter-labeled MultiIndex on the columns [vectorbt/indicators/factory.py:18]()
- Generate crossover and comparison helper methods for signal generation [vectorbt/indicators/factory.py:33]()

The core execution path is the `run_pipeline` function, which `IndicatorFactory` configures and calls on your behalf [vectorbt/indicators/factory.py:20-22]().

Sources: [vectorbt/indicators/factory.py:1-30]()

---

## System Architecture

The following diagram maps the components at the code level:

**Diagram: IndicatorFactory Component Map**

```mermaid
graph TD
    user["User defines\napply_func_nb / custom_func"]
    IF["IndicatorFactory\n(input_names, param_names,\noutput_names, ...)"]
    FAF["from_apply_func()\nWraps apply_func into custom_func\nvia apply_and_concat_one / _nb"]
    FCF["from_custom_func()\nAccepts custom_func directly"]
    GEN["Generated Indicator class\n(MyInd, MA, BBANDS, ...)"]
    RUN["run() classmethod\nCalls run_pipeline()"]
    RUNCOMBS["run_combs() classmethod\nCalls run_pipeline() per\ncombination split"]
    RP["run_pipeline()\nBroadcast, loop params,\ncall cache_func, apply func,\nconcatenate outputs"]
    OUT["Output properties\n(ma, upper_band, ...)\ncrossed_above, crossed_below, ..."]

    user --> IF
    IF --> FAF
    IF --> FCF
    FAF --> GEN
    FCF --> GEN
    GEN --> RUN
    GEN --> RUNCOMBS
    RUN --> RP
    RUNCOMBS --> RP
    RP --> OUT
```

Sources: [vectorbt/indicators/factory.py:1-50]()

---

## Construction Parameters

`IndicatorFactory` is instantiated with a declarative config that describes the indicator's interface [vectorbt/indicators/factory.py:120-123]().

| Parameter | Type | Description |
|---|---|---|
| `input_names` | `list[str]` | Names of input array arguments (e.g. `['close']`, `['high', 'low', 'close']`). [vectorbt/indicators/factory.py:110]() |
| `param_names` | `list[str]` | Names of scalar or array parameters (e.g. `['window']`, `['fast', 'slow']`). [vectorbt/indicators/factory.py:111]() |
| `output_names` | `list[str]` | Names of arrays returned by the calculation function. [vectorbt/indicators/factory.py:112]() |
| `in_output_names` | `list[str]` | Names of arrays written in-place by the function (not returned). [vectorbt/indicators/factory.py:113]() |
| `custom_output_props` | `dict` | Dict of name → callable. Becomes `cached_property` on the generated class; evaluated lazily. [vectorbt/indicators/factory.py:114]() |
| `attr_settings` | `dict` | Per-attribute configuration for comparison/signal helper methods. [vectorbt/indicators/factory.py:115]() |
| `param_settings` | `dict` | Per-parameter configuration (see [Parameter Settings](#parameter-settings)). [vectorbt/indicators/factory.py:116]() |
| `in_output_settings` | `dict` | Per-in-output configuration (e.g. `dtype`). [vectorbt/indicators/factory.py:117]() |
| `short_name` | `str` | Prefix for generated column-level names. Defaults to `'custom'`. [vectorbt/indicators/factory.py:118]() |
| `prepend_name` | `bool` | Whether to prepend the indicator short name to output column levels. [vectorbt/indicators/factory.py:119]() |

Example construction:

```python
MyInd = vbt.IndicatorFactory(
    input_names=['price'],
    param_names=['window'],
    output_names=['ma'],
).from_apply_func(vbt.nb.rolling_mean_nb)
```

Sources: [vectorbt/indicators/factory.py:107-123]()

---

## from_apply_func vs from_custom_func

These two class methods on `IndicatorFactory` cover the two main patterns for supplying a calculation function [vectorbt/indicators/factory.py:120-123]().

**Diagram: from_apply_func vs from_custom_func Data Flow**

```mermaid
flowchart LR
    subgraph "from_apply_func path"
        AF["apply_func_nb(ts, p, ...)
        Called once per parameter combination
        Receives a single param value"]
        AAC["apply_and_concat_one_nb()
        Loops over param combos,
        calls apply_func,
        horizontally concatenates results"]
    end

    subgraph "from_custom_func path"
        CF["custom_func(ts, all_p_combos, ...)
        Called once total
        Receives full parameter arrays"]
    end

    RP2["run_pipeline()"]

    AF --> AAC --> RP2
    CF --> RP2
```

### `from_apply_func`

- Wraps `apply_func` inside `apply_and_concat_one` (pure Python) or `apply_and_concat_one_nb` (Numba loop) [vectorbt/indicators/factory.py:113]().
- `apply_func` is invoked once per parameter combination. Its signature is `(input_array, param_value, *args)` [vectorbt/indicators/factory.py:113]().
- Set `numba_loop=True` to run the loop inside a Numba JIT context [vectorbt/indicators/factory.py:725-791]().
- Set `keep_pd=True` to receive pandas objects instead of NumPy arrays [vectorbt/indicators/factory.py:725-791]().
- Supports `cache_func` argument for pre-computation shared across parameter combinations [vectorbt/indicators/factory.py:855-947]().

### `from_custom_func`

- The function is responsible for the entire calculation including the parameter loop [vectorbt/indicators/factory.py:113]().
- Receives the full list of parameter combinations (one array per parameter) [vectorbt/indicators/factory.py:113]().
- Useful when the loop itself needs to be controlled (e.g. vectorized over all parameters simultaneously, or using a third-party library) [vectorbt/indicators/factory.py:113]().
- `cache_func` is not available for `from_custom_func` in the same way; the user implements caching manually [vectorbt/indicators/factory.py:113]().

| Feature | `from_apply_func` | `from_custom_func` |
|---|---|---|
| Loop managed by | `IndicatorFactory` | User code |
| Numba-compiled loop | Yes (`numba_loop=True`) | User responsibility |
| `cache_func` support | Yes | No |
| `keep_pd` support | Yes | No |
| `var_args` support | Yes | Yes |

Sources: [vectorbt/indicators/factory.py:107-168](), [tests/test_indicators.py:89-180]()

---

## The `run_pipeline` Engine

`run_pipeline` is the central function that all generated `run()` calls pass through [vectorbt/indicators/factory.py:20-22](). It manages the full lifecycle from raw inputs to output DataFrames.

**Diagram: run_pipeline Execution Sequence**

```mermaid
sequenceDiagram
    participant user as "User: MyInd.run(...)"
    participant rp as "run_pipeline()"
    participant bc as "reshape_fns.broadcast()"
    participant cf as "cache_func (optional)"
    participant af as "apply_func / custom_func"
    participant idx as "index_fns / ArrayWrapper"

    user->>rp: inputs, params, kwargs
    rp->>bc: broadcast inputs to common shape
    rp->>rp: expand param combinations
    rp->>cf: call cache_func(inputs, all_param_combos)
    cf-->>rp: cache object
    rp->>af: call for each param combo (or once)
    af-->>rp: output arrays
    rp->>rp: tile inputs to match output columns
    rp->>idx: build MultiIndex columns from param values
    rp->>idx: wrap outputs with ArrayWrapper
    rp-->>user: Indicator instance
```

Key responsibilities of `run_pipeline`:

1.  **Broadcasting**: Input arrays are broadcast to a common shape using `reshape_fns.broadcast` [vectorbt/indicators/factory.py:26]().
2.  **Parameter expansion**: Multi-valued parameters are expanded into a list of `(p1, p2, ...)` tuples, one per combination [vectorbt/indicators/factory.py:29]().
3.  **Cache execution**: If a `cache_func` was provided, it is called once with all inputs and all unique parameter values before the main loop begins [vectorbt/indicators/factory.py:855-947]().
4.  **Function dispatch**: `apply_func` is called once per combination (via `apply_and_concat_one`), or `custom_func` once total [vectorbt/indicators/factory.py:113]().
5.  **Column construction**: Outputs are assembled into DataFrames with a `pd.MultiIndex` column where each level corresponds to one parameter [vectorbt/indicators/factory.py:18]().
6.  **Instance construction**: The generated indicator class is instantiated with the processed inputs and outputs [vectorbt/indicators/factory.py:120-123]().

Sources: [vectorbt/indicators/factory.py:1-30]()

---

## Parameters

### Basic Parameter Passing

When calling `run()`, parameters are passed by name. A scalar means a single combination; a list means multiple combinations [vectorbt/indicators/factory.py:192-310]().

```
p1       p2           Result combinations
0        1            [(0, 1)]
[0, 1]   [2]          [(0, 2), (1, 2)]
[0, 1]   [2, 3]       [(0, 2), (1, 3)]
[0, 1]   [2, 3, 4]    Error (mismatched length)
```

Pass `param_product=True` to get the Cartesian product of all parameter lists. Pass `per_column=True` to assign one parameter value per input column instead of broadcasting across all columns [vectorbt/indicators/factory.py:192-310]().

Sources: [vectorbt/indicators/factory.py:192-310]()

### Parameter Settings

`param_settings` is a dict keyed by parameter name [vectorbt/indicators/factory.py:333-419](). Each entry can include:

| Key | Default | Description |
|---|---|---|
| `is_array_like` | `False` | When `True`, treat a passed array as a single parameter value, not a list of values. [vectorbt/indicators/configs.py:10]() |
| `bc_to_input` | `False` | Broadcast the parameter to input shape. `True` = element-wise, `0` = row-wise, `1` = column-wise. [vectorbt/indicators/configs.py:11]() |
| `per_column` | `False` | Assign each parameter value to one input column. [vectorbt/indicators/configs.py:20]() |
| `is_tuple` | `False` | Treat the parameter as a tuple value (won't be split into multiple values). [vectorbt/indicators/factory.py:333-419]() |

Pre-built configs for common cases exist in `vectorbt/indicators/configs.py` [vectorbt/indicators/configs.py:1-25]():
- `flex_col_param_config` — column-wise flexible broadcasting [vectorbt/indicators/configs.py:18-25]()
- `flex_elem_param_config` — element-wise flexible broadcasting [vectorbt/indicators/configs.py:8-15]()

For memory-efficient broadcasting, set `keep_raw=True` in `broadcast_kwargs` and use `flex_select_auto_nb` from `vectorbt.base.reshape_fns` inside the apply function [vectorbt/indicators/configs.py:12]().

Sources: [vectorbt/indicators/factory.py:333-419](), [vectorbt/indicators/configs.py:1-25]()

---

## Inputs

- Pass none, one, or multiple input arrays [vectorbt/indicators/factory.py:449-572]().
- When multiple inputs are passed, they are broadcast to a common shape before the calculation [vectorbt/indicators/factory.py:449-572]().
- Each "column" in the input corresponds to one independent backtest instance [vectorbt/indicators/factory.py:449-572]().
- Inputs that share a shape with other inputs are broadcast automatically [vectorbt/indicators/factory.py:449-572]().
- Input defaults can reference other inputs by name (as a string), or be scalar/array values [vectorbt/indicators/factory.py:449-572]().

When no inputs are provided but a shape is still needed, pass `require_input_shape=True` to `from_apply_func`. The `run()` method then accepts a shape tuple or integer as its first argument, along with optional `input_index` and `input_columns` for pandas metadata [vectorbt/indicators/factory.py:449-572]().

Sources: [vectorbt/indicators/factory.py:449-572]()

---

## Output Types

There are three ways outputs can be defined:

**Diagram: Output Types**

```mermaid
graph LR
    subgraph "output_names"
        RO["Regular outputs\nReturned by apply_func\nSame shape as tiled input\nBecome DataFrame properties"]
    end
    subgraph "in_output_names"
        IO["In-place outputs\nPassed as pre-allocated arrays\nWritten to by apply_func\nNot returned\nDefault dtype: float"]
    end
    subgraph "custom_output_props"
        CO["Custom (lazy) outputs\nPython callables on the class\nBecome cached_property\nArbitrary shape allowed"]
    end
```

| Type | Defined in | Passed to func | Returned by func | Pandas wrapping |
|---|---|---|---|---|
| Regular | `output_names` | No | Yes | Yes, same shape as tiled input |
| In-place | `in_output_names` | Yes (pre-allocated) | No | Yes, same shape as tiled input |
| Custom/lazy | `custom_output_props` | No | No (computed on access) | Arbitrary |

In-place output settings can include `dtype` to control the pre-allocated array type (defaults to `float64`). Initial values for in-place outputs can be passed as defaults to `from_apply_func`—either as a scalar, an array, or a string referencing an input name [vectorbt/indicators/factory.py:603-723]().

Sources: [vectorbt/indicators/factory.py:603-723]()

---

## Caching with cache_func

`cache_func` is an optional argument to `from_apply_func` [vectorbt/indicators/factory.py:855-947](). It is called once before the parameter loop with all inputs and all unique parameter arrays. The returned object (typically a dict) is then passed as an extra argument to every `apply_func` call [vectorbt/indicators/factory.py:855-947]().

**Pattern**:

```
cache_func(input_array, unique_param_1_values, unique_param_2_values, ...)
    → cache_dict

apply_func(input_array, param_1_value, param_2_value, ..., cache_dict)
    → output_array
```

This is most useful when:
- Some computations are shared across many parameter values (e.g., computing rolling windows for a fixed `w1` while testing thousands of `w2` values).
- Recomputing the shared work per combination would dominate runtime.

The cache can also be extracted without running the full indicator by passing `return_cache=True` to `run()`, and subsequently reused by passing it as `use_cache=cache` in a later call [vectorbt/indicators/factory.py:855-947]().

**Performance comparison from docs** (scanning 998 `w2` values):

| Mode | Time |
|---|---|
| No caching | ~264 ms |
| With `cache_func` | ~145 ms |
| With `cache_func` + `use_cache` | ~30 ms |

Sources: [vectorbt/indicators/factory.py:855-947]()

---

## run_unique

`run_unique=True` (passed to `run()`) deduplicates parameter combinations before executing the calculation [vectorbt/indicators/factory.py:793-854](). This is useful when the same parameter value appears many times in the parameter list (e.g., `np.full(1000, 2)`).

When `run_unique=True`:
1. Unique combinations are identified.
2. The calculation runs only on the unique set.
3. Results are assembled into the full parameter grid without re-computing.

**When to enable**:
- Input arrays have few columns and many repeated parameter combinations.

**When to disable**:
- Input arrays are very wide (tiling overhead dominates).
- Identical parameter combinations can produce different results (e.g., randomized functions).
- `return_raw=True`, `return_cache=True`, or additional outputs outside `output_names` are needed.

Sources: [vectorbt/indicators/factory.py:793-854]()

---

## Raw Output Caching (return_raw / use_raw)

For finer-grained reuse, `run()` supports `return_raw=True`, which returns a tuple instead of an indicator instance [vectorbt/indicators/factory.py:793-832]():

```
(output_arrays_list, param_combo_list, n_input_cols, extra_objects)
```

This tuple can be passed as `use_raw=raw` in a subsequent `run()` call. The second call skips the calculation entirely and selects the appropriate columns from the pre-computed arrays. This is how `run_combs` achieves its efficiency [vectorbt/indicators/factory.py:793-832]().

Sources: [vectorbt/indicators/factory.py:793-832]()

---

## Generated Class Features

Once `IndicatorFactory` produces a class, that class carries the following auto-generated features [vectorbt/indicators/factory.py:987-1050]():

**Diagram: Generated Class Structure**

```mermaid
classDiagram
    class "GeneratedIndicator" {
        +wrapper : ArrayWrapper
        +run(inputs, params, **kwargs) classmethod
        +run_combs(inputs, params, r, **kwargs) classmethod
        +input_name : DataFrame property
        +output_name : DataFrame property
        +in_output_name : DataFrame property
        +custom_output_name : cached_property
        +output_crossed_above(other) method
        +output_crossed_below(other) method
        +input_crossed_above(other) method
        +input_crossed_below(other) method
        +select_one(column, group_by) method
        +dumps() / loads() / save() / load() methods
    }
```

| Feature | Description |
|---|---|
| `run()` | Runs the indicator for given inputs and parameters. Docstring is auto-generated to show accepted args. [vectorbt/indicators/factory.py:126-168]() |
| `run_combs()` | Generates all pairwise (or r-wise) combinations of parameters, returns N indicator instances. [vectorbt/indicators/factory.py:126-168]() |
| Input properties | Each name in `input_names` becomes a property returning the (tiled) input as a DataFrame. [vectorbt/indicators/factory.py:987-1050]() |
| Output properties | Each name in `output_names` becomes a property returning the output DataFrame. [vectorbt/indicators/factory.py:987-1050]() |
| In-output properties | Each name in `in_output_names` becomes a property. [vectorbt/indicators/factory.py:987-1050]() |
| Lazy properties | Each entry in `custom_output_props` becomes a `cached_property`. [vectorbt/indicators/factory.py:987-1050]() |
| Comparison methods | For each input/output name `x`, methods `x_crossed_above(other)` and `x_crossed_below(other)` are generated using `GenericAccessor.crossed_above/below`. [vectorbt/indicators/factory.py:987-1050]() |
| Pandas indexing | The class supports `[]` indexing to select specific parameter/column combinations, returning a new instance. [tests/test_returns.py:66-67]() |
| Serialization | Inherits `Pickleable`: `dumps()`, `loads()`, `save()`, `load()` are available on the instance and the class. [tests/test_indicators.py:84-87]() |

Sources: [vectorbt/indicators/factory.py:987-1050](), [vectorbt/indicators/factory.py:107-168](), [tests/test_indicators.py:84-87](), [tests/test_returns.py:66-67]()

---

## Column Index Structure

When multiple parameter values are tested, the output DataFrame columns carry a `pd.MultiIndex`. Each level corresponds to one parameter. The column levels are prefixed with the indicator's `short_name` [vectorbt/indicators/factory.py:126-168]().

Example with `short_name='ma'`, `param_names=['window', 'ewm']`, two asset columns `['a', 'b']`:

```
ma_window    2         3
ma_ewm       False     True
             a    b    a    b
```

When `per_column=True` is used, the parameter values and input columns are paired one-to-one [vectorbt/indicators/factory.py:288-310]():

```
ma_window    2    3
             a    b
```

Sources: [vectorbt/indicators/factory.py:126-168](), [vectorbt/indicators/factory.py:288-310]()

---

## run_combs

`run_combs` is a class method on every generated indicator [vectorbt/indicators/factory.py:126-168](). It takes the same inputs as `run`, but interprets the parameter list as a pool from which all r-wise combinations are drawn [vectorbt/indicators/factory.py:126-168]().

```python
myind1, myind2 = MyInd.run_combs(price, [2, 3, 4])
# myind1 uses [2, 2, 3], myind2 uses [3, 4, 4]
crossed = myind1.ma_crossed_above(myind2.ma)
```

Internally, `run_combs` uses `run_unique=True` to compute each unique parameter value only once, then assembles the pair-wise outputs by slicing the raw results. This makes it practical to test large parameter grids (e.g., all pairs from `np.arange(2, 101)`) [vectorbt/indicators/factory.py:126-168]().

Sources: [vectorbt/indicators/factory.py:126-168]()

---

## Parameter Defaults

Default values for parameters, inputs, and in-place outputs can be passed directly to `from_apply_func` or `from_custom_func` as keyword arguments. They appear in the generated `run()` signature and can be overridden at call time [vectorbt/indicators/factory.py:311-331]().

```python
MyInd = vbt.IndicatorFactory(
    input_names=['price'],
    param_names=['window', 'lower', 'upper'],
    output_names=['output']
).from_apply_func(apply_func_nb, window=2, lower=3, upper=4)

MyInd.run(price, upper=5)  # window=2, lower=3, upper=5
```

For input defaults, a string value is interpreted as a reference to another input by name [vectorbt/indicators/factory.py:311-331]():

```python
.from_apply_func(apply_func_nb, ts2='ts1', ts3='ts1')
# ts2 and ts3 default to the value of ts1
```

Sources: [vectorbt/indicators/factory.py:311-331]()

---

## Subclassing the Generated Class

The generated class can be subclassed to add custom methods (e.g., a `plot()` method). The subclass inherits all auto-generated properties and can call `select_one()` to narrow down to a single parameter/column combination before operating on it [vectorbt/indicators/factory.py:972-986]().

```python
class MyIndExtended(MyInd):
    def plot(self, column=None, **kwargs):
        self_col = self.select_one(column=column, group_by=False)
        return self_col.ma.vbt.plot(**kwargs)
```

Sources: [vectorbt/indicators/factory.py:972-986]()

---

## Integration with Numba

Numba-compiled functions (`@njit`) are the recommended way to implement `apply_func` for performance-sensitive indicators. The `numba_loop=True` flag on `from_apply_func` moves the parameter iteration loop itself inside a Numba JIT context via `apply_and_concat_one_nb` from `vectorbt.base.combine_fns` [vectorbt/indicators/factory.py:725-791]().

Non-Numba functions are also fully supported (e.g., for third-party library wrappers). Use `keep_pd=True` to receive pandas Series/DataFrame objects rather than raw NumPy arrays inside the apply function [vectorbt/indicators/factory.py:725-791]().

Sources: [vectorbt/indicators/factory.py:725-791]()

---

# Page: Built-in Technical Indicators

# Built-in Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/_engine.py](vectorbt/_engine.py)
- [vectorbt/indicators/__init__.py](vectorbt/indicators/__init__.py)
- [vectorbt/indicators/basic.py](vectorbt/indicators/basic.py)
- [vectorbt/indicators/dispatch.py](vectorbt/indicators/dispatch.py)
- [vectorbt/indicators/nb.py](vectorbt/indicators/nb.py)
- [vectorbt/labels/dispatch.py](vectorbt/labels/dispatch.py)

</details>





This page documents the eight built-in technical indicators provided by vectorbt in [vectorbt/indicators/basic.py](). These indicators are optimized for matrix operations and leverage Numba and Rust for performance. Each indicator is created using the `IndicatorFactory` system and supports parameter broadcasting, caching, and plotting capabilities.

For information about the `IndicatorFactory` system and how to create custom indicators, see [IndicatorFactory System](#3.1). For integration with external indicator libraries (TA-Lib, pandas-ta, ta), see [External Library Integration](#3.3).

## Available Indicators

vectorbt provides the following built-in technical indicators:

| Indicator | Class Name | Short Name | Primary Use Case |
|-----------|-----------|------------|------------------|
| Moving Average | `MA` | `ma` | Trend identification and smoothing |
| Moving Standard Deviation | `MSTD` | `mstd` | Volatility measurement |
| Bollinger Bands | `BBANDS` | `bb` | Volatility and overbought/oversold signals |
| Relative Strength Index | `RSI` | `rsi` | Momentum and overbought/oversold conditions |
| Stochastic Oscillator | `STOCH` | `stoch` | Momentum and range-bound signals |
| MACD | `MACD` | `macd` | Trend and momentum convergence/divergence |
| Average True Range | `ATR` | `atr` | Volatility and position sizing |
| On-Balance Volume | `OBV` | `obv` | Volume-price relationship |

All indicators can be accessed via `vbt.*` or `vbt.indicators.*` namespaces and are also exported in [vectorbt/indicators/__init__.py:10-19]().

**Sources**: [vectorbt/indicators/basic.py:1-807](), [vectorbt/indicators/__init__.py:10-19]()

## Indicator Architecture

### Class Structure and Factory Pattern

Built-in indicators follow a consistent architecture using `IndicatorFactory` to generate indicator classes dynamically:

```mermaid
graph TB
    Factory["IndicatorFactory"]
    Config["Factory Configuration<br/>class_name, input_names<br/>param_names, output_names"]
    
    subgraph "Implementation Patterns"
        FromApply["from_apply_func()<br/>Cache/Apply Pattern"]
        FromCustom["from_custom_func()<br/>Direct Computation"]
    end
    
    subgraph "Compute Engines"
        NumbaKernels["Numba Kernels<br/>vectorbt/indicators/nb.py"]
        RustKernels["Rust Kernels<br/>vectorbt_rust.indicators"]
        Dispatch["dispatch.py<br/>Engine Routing"]
    end
    
    subgraph "Generated Classes"
        MAClass["MA<br/>IndicatorBase subclass"]
        BBClass["BBANDS<br/>IndicatorBase subclass"]
        OBVClass["OBV<br/>IndicatorBase subclass"]
    end
    
    subgraph "Class Methods"
        Run["run()<br/>Execute indicator"]
        Plot["plot()<br/>Visualize outputs"]
        Outputs["Output Properties<br/>.ma, .rsi, .upper"]
    end
    
    Factory --> Config
    Config --> FromApply
    Config --> FromCustom
    
    FromApply --> Dispatch
    FromCustom --> Dispatch
    Dispatch --> NumbaKernels
    Dispatch --> RustKernels
    
    FromApply --> MAClass
    FromApply --> BBClass
    FromCustom --> OBVClass
    
    MAClass --> Run
    MAClass --> Plot
    MAClass --> Outputs
```

**Sources**: [vectorbt/indicators/basic.py:76-83](), [vectorbt/indicators/basic.py:166-170](), [vectorbt/indicators/basic.py:236-242](), [vectorbt/indicators/basic.py:363-368](), [vectorbt/indicators/basic.py:461-467](), [vectorbt/indicators/basic.py:575-581](), [vectorbt/indicators/basic.py:689-694](), [vectorbt/indicators/basic.py:776-783]()

### Compute Engine Dispatch

The `vectorbt.indicators.dispatch` module handles routing indicator computations to either Numba or Rust kernels based on the configured engine and data compatibility.

```mermaid
graph TD
    PythonCall["Python Indicator Call<br/>e.g., vbt.MA.run(close, ...)"]
    IndicatorFactory["IndicatorFactory<br/>(e.g., MA)"]
    ApplyFunc["apply_func<br/>(e.g., dispatch.ma_apply)"]
    ResolveEngine["_engine.resolve_engine()<br/>(engine='auto'/'numba'/'rust')"]
    RustSupportCheck["_engine.combine_rust_support()<br/>_engine.array_compatible_with_rust()"]
    
    subgraph "Numba Path"
        NumbaDispatch["Call Numba function<br/>(e.g., nb.ma_apply_nb)"]
        NumbaKernels["vectorbt/indicators/nb.py<br/>(e.g., ma_apply_nb)"]
    end
    
    subgraph "Rust Path"
        PrepareArray["_engine.prepare_array_for_rust()<br/>(Convert dtype if needed)"]
        RustDispatch["Call Rust function<br/>(e.g., vectorbt_rust.indicators.ma_apply_rs)"]
        RustKernels["vectorbt_rust.indicators<br/>(e.g., ma_apply_rs)"]
    end
    
    PythonCall --> IndicatorFactory
    IndicatorFactory --> ApplyFunc
    ApplyFunc --> ResolveEngine
    ResolveEngine --> RustSupportCheck
    
    RustSupportCheck -- "Engine is 'numba' or Rust not supported" --> NumbaDispatch
    RustSupportCheck -- "Engine is 'rust' and supported" --> PrepareArray
    
    NumbaDispatch --> NumbaKernels
    PrepareArray --> RustDispatch
    RustDispatch --> RustKernels
    
    NumbaKernels --> Result["Indicator Output"]
    RustKernels --> Result
```

The `dispatch.py` functions, such as `ma_apply` [vectorbt/indicators/dispatch.py:77-93](), check for Rust support using `_engine.resolve_engine()` and `_engine.array_compatible_with_rust()` [vectorbt/indicators/dispatch.py:26-27](). If Rust is available and compatible, data is prepared using `_engine.prepare_array_for_rust()` [vectorbt/indicators/dispatch.py:30-31]() and the Rust kernel is called. Otherwise, the Numba kernel is used.

**Sources**: [vectorbt/indicators/dispatch.py:1-461](), [vectorbt/_engine.py:1-370]()

### Cache/Apply vs Custom Implementation Patterns

Most indicators use the cache/apply pattern for efficiency when computing multiple parameter combinations:

```mermaid
graph LR
    subgraph "Cache/Apply Pattern"
        Input1["Input Data<br/>close, high, low"]
        Params1["Parameters<br/>window=[10,20,30]"]
        Cache1["*_cache_nb() / *_cache_rs()<br/>Compute all unique<br/>combinations once"]
        CacheDict["cache_dict<br/>Hash-based storage"]
        Apply1["*_apply_nb() / *_apply_rs()<br/>Retrieve precomputed<br/>results by hash"]
        Output1["Output Arrays<br/>3 columns for<br/>3 windows"]
        
        Input1 --> Cache1
        Params1 --> Cache1
        Cache1 --> CacheDict
        CacheDict --> Apply1
        Params1 --> Apply1
        Apply1 --> Output1
    end
    
    subgraph "Custom Pattern"
        Input2["Input Data<br/>close, volume"]
        CustomFunc["*_custom_nb() / *_custom_rs()<br/>Direct computation<br/>Single pass"]
        Output2["Output Array<br/>Single result"]
        
        Input2 --> CustomFunc
        CustomFunc --> Output2
    end
```

The cache/apply pattern is used by MA, MSTD, BBANDS, RSI, STOCH, MACD, and ATR. The custom pattern is used only by OBV, which doesn't benefit from parameter caching.

**Sources**: [vectorbt/indicators/nb.py:40-56](), [vectorbt/indicators/nb.py:220-225]()

## Individual Indicators

### MA - Moving Average

The `MA` indicator computes simple or exponential moving averages for price smoothing and trend identification.

**Configuration**:
```python
MA = IndicatorFactory(
    class_name="MA",
    module_name=__name__,
    short_name="ma",
    input_names=["close"],
    param_names=["window", "ewm"],
    output_names=["ma"],
).from_apply_func(dispatch.ma_apply, cache_func=dispatch.ma_cache, kwargs_to_args=["adjust"], ewm=False, adjust=False)
```
[vectorbt/indicators/basic.py:76-83]()

**Parameters**:
- `window` (int): Lookback period for moving average calculation
- `ewm` (bool): If `False`, uses simple moving average; if `True`, uses exponential moving average
- `adjust` (bool): For EWM, whether to adjust weights (default: `False`)

**Outputs**:
- `ma`: The moving average values

**Numba/Rust Implementation**:
- [vectorbt/indicators/nb.py:24-28]() - `ma_nb()`: Core computation using `generic_nb.rolling_mean_nb()` or `generic_nb.ewm_mean_nb()`
- [vectorbt/indicators/nb.py:40-48]() - `ma_cache_nb()`: Caches all unique (window, ewm) combinations
- [vectorbt/indicators/nb.py:52-56]() - `ma_apply_nb()`: Retrieves cached result by hash
- [vectorbt/indicators/dispatch.py:18-35]() - `ma()`: Dispatches to `ma_nb` or `ma_rs`
- [vectorbt/indicators/dispatch.py:57-74]() - `ma_cache()`: Dispatches to `ma_cache_nb` or `ma_cache_rs`
- [vectorbt/indicators/dispatch.py:77-93]() - `ma_apply()`: Dispatches to `ma_apply_nb` or `ma_apply_rs`

**Usage**:
```python
import vectorbt as vbt

# Single parameter
ma = vbt.MA.run(close, window=20)

# Multiple parameters (broadcasts)
ma = vbt.MA.run(close, window=[10, 20, 50], ewm=[False, False, True])
```

**Sources**: [vectorbt/indicators/basic.py:76-161](), [vectorbt/indicators/nb.py:24-56](), [vectorbt/indicators/dispatch.py:18-35](), [vectorbt/indicators/dispatch.py:57-93]()

---

### MSTD - Moving Standard Deviation

The `MSTD` indicator measures price volatility using rolling standard deviation.

**Configuration**:
```python
MSTD = IndicatorFactory(
    class_name="MSTD",
    module_name=__name__,
    short_name="mstd",
    input_names=["close"],
    param_names=["window", "ewm"],
    output_names=["mstd"],
).from_apply_func(
    dispatch.mstd_apply,
    cache_func=dispatch.mstd_cache,
    kwargs_to_args=["adjust", "ddof"],
    ewm=False,
    adjust=False,
    ddof=0,
)
```
[vectorbt/indicators/basic.py:155-170]()

**Parameters**:
- `window` (int): Lookback period for standard deviation
- `ewm` (bool): If `False`, simple moving STD; if `True`, exponential moving STD
- `adjust` (bool): For EWM, whether to adjust weights (default: `False`)
- `ddof` (int): Delta degrees of freedom (default: `0`)

**Outputs**:
- `mstd`: The moving standard deviation values

**Numba/Rust Implementation**:
- [vectorbt/indicators/nb.py:32-36]() - `mstd_nb()`: Core computation using `generic_nb.rolling_std_nb()` or `generic_nb.ewm_std_nb()`
- [vectorbt/indicators/nb.py:60-68]() - `mstd_cache_nb()`: Caches standard deviation calculations
- [vectorbt/indicators/nb.py:72-76]() - `mstd_apply_nb()`: Retrieves cached result
- [vectorbt/indicators/dispatch.py:38-55]() - `mstd()`: Dispatches to `mstd_nb` or `mstd_rs`
- [vectorbt/indicators/dispatch.py:96-113]() - `mstd_cache()`: Dispatches to `mstd_cache_nb` or `mstd_cache_rs`
- [vectorbt/indicators/dispatch.py:116-134]() - `mstd_apply()`: Dispatches to `mstd_apply_nb` or `mstd_apply_rs`

**Sources**: [vectorbt/indicators/basic.py:166-231](), [vectorbt/indicators/nb.py:32-76](), [vectorbt/indicators/dispatch.py:38-55](), [vectorbt/indicators/dispatch.py:96-134]()

---

### BBANDS - Bollinger Bands

The `BBANDS` indicator plots bands at a specified number of standard deviations above and below a moving average, useful for identifying volatility and potential reversal points.

**Configuration**:
```python
BBANDS = IndicatorFactory(
    class_name="BBANDS",
    module_name=__name__,
    short_name="bb",
    input_names=["close"],
    param_names=["window", "ewm", "alpha"],
    output_names=["middle", "upper", "lower"],
    custom_output_props=dict(
        percent_b=lambda self: (self.close - self.lower) / (self.upper - self.lower),
        bandwidth=lambda self: (self.upper - self.lower) / self.middle,
    ),
).from_apply_func(
    dispatch.bb_apply,
    cache_func=dispatch.bb_cache,
    kwargs_to_args=["adjust", "ddof"],
    window=20,
    ewm=False,
    alpha=2,
    adjust=False,
    ddof=0,
)
```
[vectorbt/indicators/basic.py:236-258]()

**Parameters**:
- `window` (int): Lookback period (default: `20`)
- `ewm` (bool): Use exponential moving average (default: `False`)
- `alpha` (float): Number of standard deviations for bands (default: `2`)
- `adjust` (bool): For EWM, adjust weights (default: `False`)
- `ddof` (int): Delta degrees of freedom (default: `0`)

**Outputs**:
- `middle`: The moving average (middle band)
- `upper`: Upper band (MA + alpha × STD)
- `lower`: Lower band (MA - alpha × STD)
- `percent_b`: Custom property - `(close - lower) / (upper - lower)` [vectorbt/indicators/basic.py:244-245]()
- `bandwidth`: Custom property - `(upper - lower) / middle` [vectorbt/indicators/basic.py:246-247]()

**Numba/Rust Implementation**:
- [vectorbt/indicators/nb.py:80-85]() - `bb_cache_nb()`: Reuses `ma_cache_nb()` and `mstd_cache_nb()` for efficiency
- [vectorbt/indicators/nb.py:89-98]() - `bb_apply_nb()`: Computes bands as `MA ± alpha × MSTD`
- [vectorbt/indicators/dispatch.py:137-156]() - `bb_cache()`: Dispatches to `bb_cache_nb` or `bb_cache_rs`
- [vectorbt/indicators/dispatch.py:159-178]() - `bb_apply()`: Dispatches to `bb_apply_nb` or `bb_apply_rs`

**Sources**: [vectorbt/indicators/basic.py:236-358](), [vectorbt/indicators/nb.py:80-98](), [vectorbt/indicators/dispatch.py:137-178]()

---

### RSI - Relative Strength Index

The `RSI` indicator measures momentum by comparing recent gains to recent losses, producing values from 0-100 that indicate overbought (>70) or oversold (<30) conditions.

**Configuration**:
```python
RSI = IndicatorFactory(
    class_name="RSI",
    module_name=__name__,
    short_name="rsi",
    input_names=["close"],
    param_names=["window", "ewm"],
    output_names=["rsi"],
).from_apply_func(
    dispatch.rsi_apply,
    cache_func=dispatch.rsi_cache,
    kwargs_to_args=["adjust"],
    window=14,
    ewm=False,
    adjust=False,
)
```
[vectorbt/indicators/basic.py:363-374]()

**Parameters**:
- `window` (int): Lookback period for RSI calculation (default: `14`)
- `ewm` (bool): Use exponential moving average for smoothing (default: `False`)
- `adjust` (bool): For EWM, adjust weights (default: `False`)

**Outputs**:
- `rsi`: RSI values from 0-100

**Numba/Rust Implementation**:
- [vectorbt/indicators/nb.py:102-118]() - `rsi_cache_nb()`: Computes price differences, separates gains/losses, and caches moving averages of each
- [vectorbt/indicators/nb.py:122-128]() - `rsi_apply_nb()`: Calculates RSI as `100 - 100 / (1 + RS)` where `RS = avg_gain / avg_loss`
- [vectorbt/indicators/dispatch.py:181-197]() - `rsi_cache()`: Dispatches to `rsi_cache_nb` or `rsi_cache_rs`
- [vectorbt/indicators/dispatch.py:200-216]() - `rsi_apply()`: Dispatches to `rsi_apply_nb` or `rsi_apply_rs`

**Sources**: [vectorbt/indicators/basic.py:363-456](), [vectorbt/indicators/nb.py:102-128](), [vectorbt/indicators/dispatch.py:181-216]()

---

### STOCH - Stochastic Oscillator

The `STOCH` indicator compares closing price to the price range over a period, generating %K and %D lines for momentum analysis.

**Configuration**:
```python
STOCH = IndicatorFactory(
    class_name="STOCH",
    module_name=__name__,
    short_name="stoch",
    input_names=["high", "low", "close"],
    param_names=["k_window", "d_window", "d_ewm"],
    output_names=["percent_k", "percent_d"],
).from_apply_func(
    dispatch.stoch_apply,
    cache_func=dispatch.stoch_cache,
    kwargs_to_args=["adjust"],
    k_window=14,
    d_window=3,
    d_ewm=False,
    adjust=False,
)
```
[vectorbt/indicators/basic.py:461-474]()

**Parameters**:
- `k_window` (int): Lookback period for %K calculation (default: `14`)
- `d_window` (int): Smoothing period for %D calculation (default: `3`)
- `d_ewm` (bool): Use exponential moving average for %D smoothing (default: `False`)
- `adjust` (bool): For EWM, adjust weights (default: `False`)

**Outputs**:
- `percent_k`: Fast stochastic line - `100 × (close - low_min) / (high_max - low_min)`
- `percent_d`: Slow stochastic line - moving average of %K

**Numba/Rust Implementation**:
- [vectorbt/indicators/nb.py:132-143]() - `stoch_cache_nb()`: Caches rolling min/max for each k_window
- [vectorbt/indicators/nb.py:147-155]() - `stoch_apply_nb()`: Computes %K from range position, then smooths to get %D
- [vectorbt/indicators/dispatch.py:219-239]() - `stoch_cache()`: Dispatches to `stoch_cache_nb` or `stoch_cache_rs`
- [vectorbt/indicators/dispatch.py:242-261]() - `stoch_apply()`: Dispatches to `stoch_apply_nb` or `stoch_apply_rs`

**Sources**: [vectorbt/indicators/basic.py:461-570](), [vectorbt/indicators/nb.py:132-155](), [vectorbt/indicators/dispatch.py:219-261]()

---

### MACD - Moving Average Convergence Divergence

The `MACD` indicator shows the relationship between two moving averages, useful for identifying trend changes and momentum.

**Configuration**:
```python
MACD = IndicatorFactory(
    class_name="MACD",
    module_name=__name__,
    short_name="macd",
    input_names=["close"],
    param_names=["fast_window", "slow_window", "signal_window", "macd_ewm", "signal_ewm"],
    output_names=["macd", "signal"],
    custom_output_props=dict(
        hist=lambda self: self.wrapper.wrap(self.macd.values - self.signal.values),
    ),
).from_apply_func(
    dispatch.macd_apply,
    cache_func=dispatch.macd_cache,
    kwargs_to_args=["adjust"],
    fast_window=12,
    slow_window=26,
    signal_window=9,
    macd_ewm=False,
    signal_ewm=False,
    adjust=False,
)
```
[vectorbt/indicators/basic.py:575-594]()

**Parameters**:
- `fast_window` (int): Fast MA period (default: `12`)
- `slow_window` (int): Slow MA period (default: `26`)
- `signal_window` (int): Signal line smoothing period (default: `9`)
- `macd_ewm` (bool): Use EWM for MACD MAs (default: `False`)
- `signal_ewm` (bool): Use EWM for signal line (default: `False`)
- `adjust` (bool): For EWM, adjust weights (default: `False`)

**Outputs**:
- `macd`: MACD line (fast MA - slow MA)
- `signal`: Signal line (MA of MACD)
- `hist`: Custom property - histogram (MACD - Signal) [vectorbt/indicators/basic.py:583]()

**Numba/Rust Implementation**:
- [vectorbt/indicators/nb.py:159-167]() - `macd_cache_nb()`: Caches both fast and slow moving averages
- [vectorbt/indicators/nb.py:171-181]() - `macd_apply_nb()`: Computes MACD as difference, then applies MA to get signal
- [vectorbt/indicators/dispatch.py:264-283]() - `macd_cache()`: Dispatches to `macd_cache_nb` or `macd_cache_rs`
- [vectorbt/indicators/dispatch.py:286-306]() - `macd_apply()`: Dispatches to `macd_apply_nb` or `macd_apply_rs`

**Sources**: [vectorbt/indicators/basic.py:575-684](), [vectorbt/indicators/nb.py:159-181](), [vectorbt/indicators/dispatch.py:264-306]()

---

### ATR - Average True Range

The `ATR` indicator measures market volatility by calculating the average of true ranges over a period. True Range is the greatest of: high-low, |high-previous close|, or |low-previous close|.

**Configuration**:
```python
ATR = IndicatorFactory(
    class_name="ATR",
    module_name=__name__,
    short_name="atr",
    input_names=["high", "low", "close"],
    param_names=["window", "ewm"],
    output_names=["tr", "atr"],
).from_apply_func(
    dispatch.atr_apply,
    cache_func=dispatch.atr_cache,
    kwargs_to_args=["adjust"],
    window=14,
    ewm=True,
    adjust=False,
)
```
[vectorbt/indicators/basic.py:689-699]()

**Parameters**:
- `window` (int): Lookback period for ATR (default: `14`)
- `ewm` (bool): Use exponential moving average (default: `True`)
- `adjust` (bool): For EWM, adjust weights (default: `False`)

**Outputs**:
- `tr`: True Range values
- `atr`: Average True Range (smoothed TR)

**Numba/Rust Implementation**:
- [vectorbt/indicators/nb.py:185-195]() - `true_range_nb()`: Computes TR as max of three price differences
- [vectorbt/indicators/nb.py:199-209]() - `atr_cache_nb()`: Computes TR once, then caches smoothed versions
- [vectorbt/indicators/nb.py:213-217]() - `atr_apply_nb()`: Returns TR and cached ATR
- [vectorbt/indicators/dispatch.py:309-328]() - `atr_cache()`: Dispatches to `atr_cache_nb` or `atr_cache_rs`
- [vectorbt/indicators/dispatch.py:331-349]() - `atr_apply()`: Dispatches to `atr_apply_nb` or `atr_apply_rs`

**Note**: vectorbt's implementation uses simple/exponential MA rather than Wilder's smoothing method [vectorbt/indicators/basic.py:716]().

**Sources**: [vectorbt/indicators/basic.py:689-771](), [vectorbt/indicators/nb.py:185-217](), [vectorbt/indicators/dispatch.py:309-349]()

---

### OBV - On-Balance Volume

The `OBV` indicator uses volume flow to predict price changes. Volume is added on up days and subtracted on down days.

**Configuration**:
```python
OBV = IndicatorFactory(
    class_name="OBV",
    module_name=__name__,
    short_name="obv",
    input_names=["close", "volume"],
    param_names=[],
    output_names=["obv"],
).from_custom_func(dispatch.obv_custom)
```
[vectorbt/indicators/basic.py:776-783]()

**Parameters**:
- None (OBV has no configurable parameters)

**Outputs**:
- `obv`: Cumulative volume flow

**Numba/Rust Implementation**:
- [vectorbt/indicators/nb.py:221-225]() - `obv_custom_nb()`: Uses custom computation without caching. Negates volume when close < previous close, then computes cumulative sum.
- [vectorbt/indicators/dispatch.py:352-367]() - `obv_custom()`: Dispatches to `obv_custom_nb` or `obv_custom_rs`

Unlike other indicators, OBV uses `from_custom_func()` because it has no parameters to cache and performs a single-pass cumulative calculation.

**Sources**: [vectorbt/indicators/basic.py:776-807](), [vectorbt/indicators/nb.py:221-225](), [vectorbt/indicators/dispatch.py:352-367]()

## Custom Output Properties

Some indicators define custom output properties beyond their primary outputs. These are computed on-demand using lambda functions in the `custom_output_props` parameter:

| Indicator | Custom Property | Formula | Purpose |
|-----------|----------------|---------|---------|
| BBANDS | `percent_b` | `(close - lower) / (upper - lower)` | Position within bands (0-1) |
| BBANDS | `bandwidth` | `(upper - lower) / middle` | Band width relative to middle |
| MACD | `hist` | `macd - signal` | MACD histogram |

These properties are accessible as attributes on the indicator instance and are computed lazily.

**Sources**: [vectorbt/indicators/basic.py:243-247](), [vectorbt/indicators/basic.py:582-584]()

## Usage Patterns

### Basic Usage

All indicators follow the same usage pattern through their `run()` class method:

```python
import vectorbt as vbt

# Download sample data
data = vbt.YFData.download("BTC-USD", start="2019-01-01", end="2020-01-01")
close = data.get('Close')
high = data.get('High')
low = data.get('Low')
volume = data.get('Volume')

# Single parameter
rsi = vbt.RSI.run(close, window=14)
print(rsi.rsi)

# Multiple parameters (creates multi-column output)
ma = vbt.MA.run(close, window=[10, 20, 50])
print(ma.ma.columns)  # MultiIndex with window parameter values

# OHLC indicators
stoch = vbt.STOCH.run(high, low, close, k_window=14, d_window=3)
print(stoch.percent_k, stoch.percent_d)
```

### Parameter Broadcasting

When multiple parameter values are provided as lists, the indicator creates a multi-column output with a parameter MultiIndex:

```python
# Broadcast multiple parameters
bbands = vbt.BBANDS.run(close, window=[10, 20], alpha=[1.5, 2.0, 2.5])
# Creates 2 × 3 = 6 columns with all combinations

# Access specific parameter combination
bb_20_2 = bbands.select_one(
    column=0,  # or column name
    bb_window=20,
    bb_alpha=2.0
)
```

### Accessing Outputs

Outputs are accessible as attributes on the indicator instance:

```python
macd = vbt.MACD.run(close)

# Primary outputs
print(macd.macd)    # MACD line
print(macd.signal)  # Signal line

# Custom properties
print(macd.hist)    # MACD histogram

# Input data is also accessible
print(macd.close)   # Original input
```

**Sources**: [vectorbt/indicators/basic.py:8-19](), [vectorbt/indicators/basic.py:25-59]()

## Plotting

Each indicator includes a `plot()` method with customized visualization for its outputs. All plot methods support:
- `column`: Select specific column for multi-parameter outputs
- `fig`: Existing Plotly figure to add traces to
- `**layout_kwargs`: Layout customization options
- Trace-specific kwargs for styling individual components

### Indicator-Specific Plotting Features

```mermaid
graph TB
    subgraph "Single Line Indicators"
        MA_Plot["MA.plot()<br/>Plots MA line and<br/>optionally close price"]
        MSTD_Plot["MSTD.plot()<br/>Plots STD line"]
        RSI_Plot["RSI.plot()<br/>Plots RSI with<br/>30/70 level zones"]
        OBV_Plot["OBV.plot()<br/>Plots OBV line"]
    end
    
    subgraph "Multi-Line Indicators"
        BBANDS_Plot["BBANDS.plot()<br/>Plots upper/middle/lower<br/>bands with fill"]
        STOCH_Plot["STOCH.plot()<br/>Plots %K and %D with<br/>30/70 level zones"]
        MACD_Plot["MACD.plot()<br/>Plots MACD/signal lines<br/>and colored histogram"]
        ATR_Plot["ATR.plot()<br/>Plots TR and ATR lines"]
    end
    
    subgraph "Customization Options"
        TraceKwargs["*_trace_kwargs<br/>Plotly scatter/bar options"]
        LayoutKwargs["**layout_kwargs<br/>Figure layout options"]
        AddTrace["add_trace_kwargs<br/>Trace addition options"]
    end
    
    MA_Plot --> TraceKwargs
    BBANDS_Plot --> TraceKwargs
    MACD_Plot --> TraceKwargs
    
    TraceKwargs --> LayoutKwargs
    LayoutKwargs --> AddTrace
```

### Example Plotting Usage

```python
# Simple plot
rsi = vbt.RSI.run(close, window=14)
rsi.plot()

# Customize traces
bbands = vbt.BBANDS.run(close, window=20, alpha=2)
bbands.plot(
    upper_trace_kwargs=dict(line=dict(color='red')),
    lower_trace_kwargs=dict(line=dict(color='green')),
    fillcolor='rgba(128, 128, 255, 0.3)'
)

# Multi-parameter selection
ma = vbt.MA.run(close, window=[10, 20, 50])
ma.plot(column=0)  # Plot first column only

# MACD with colored histogram
macd = vbt.MACD.run(close)
fig = macd.plot()  # Histogram colors indicate momentum direction
```

The MACD histogram is particularly sophisticated, using color coding to indicate momentum [vectorbt/indicators/basic.py:661-667]():
- Green: Positive and increasing
- Light green: Positive but decreasing
- Red: Negative and decreasing
- Light coral: Negative but increasing

**Sources**: [vectorbt/indicators/basic.py:100-157](), [vectorbt/indicators/basic.py:270-354](), [vectorbt/indicators/basic.py:606-680]()

## Performance Characteristics

### Caching Efficiency

The cache/apply pattern provides significant performance benefits when computing indicators with multiple parameters:

```mermaid
graph LR
    subgraph "Without Caching"
        P1["window=10"] --> C1["Compute"]
        P2["window=20"] --> C2["Compute"]
        P3["window=30"] --> C3["Compute"]
        C1 --> O1["Output"]
        C2 --> O2["Output"]
        C3 --> O3["Output"]
    end
    
    subgraph "With Cache/Apply"
        Params["windows=[10,20,30]"] --> Cache["cache_nb() / cache_rs()<br/>Compute once per<br/>unique combination"]
        Cache --> Dict["cache_dict<br/>{hash: result}"]
        Dict --> A1["apply_nb() / apply_rs()<br/>window=10"]
        Dict --> A2["apply_nb() / apply_rs()<br/>window=20"]
        Dict --> A3["apply_nb() / apply_rs()<br/>window=30"]
        A1 --> R1["Output"]
        A2 --> R2["Output"]
        A3 --> R3["Output"]
    end
```

For indicators like BBANDS that compose multiple operations (MA + MSTD), caching prevents redundant computation of shared intermediate results.

### Matrix Operations

All indicators are designed to work efficiently with 2D arrays, processing multiple symbols simultaneously:

```python
# Single symbol
close_single = data.get('Close')  # Shape: (n_timestamps,) -> reshaped to (n_timestamps, 1)
rsi_single = vbt.RSI.run(close_single, window=14)

# Multiple symbols (more efficient than loop)
symbols = ['BTC-USD', 'ETH-USD', 'LTC-USD']
close_multi = vbt.YFData.download(symbols).get('Close')  # Shape: (n_timestamps, 3)
rsi_multi = vbt.RSI.run(close_multi, window=14)  # Single call processes all columns
```

**Sources**: [vectorbt/indicators/nb.py:1-14](), [vectorbt/indicators/nb.py:40-56]()

## Integration with Portfolio Simulation

Indicators integrate seamlessly with the portfolio backtesting system. Their outputs can be used for signal generation or directly passed to `Portfolio.from_signals()`:

```python
# Generate signals from indicator
rsi = vbt.RSI.run(close, window=14)
entries = rsi.rsi < 30  # Oversold
exits = rsi.rsi > 70    # Overbought

# Backtest with signals
portfolio = vbt.Portfolio.from_signals(
    close, 
    entries, 
    exits,
    init_cash=10000
)

# Use indicator crossovers
ma_fast = vbt.MA.run(close, window=10)
ma_slow = vbt.MA.run(close, window=50)
entries = ma_fast.ma.vbt.crossed_above(ma_slow.ma)
exits = ma_fast.ma.vbt.crossed_below(ma_slow.ma)
```

For more details on signal generation and portfolio simulation, see [Signal Generation and Processing](#4.1) and [Portfolio Class and Simulation Modes](#5.1).

**Sources**: [vectorbt/indicators/basic.py:1-60]()

---

# Page: External Library Integration

# External Library Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_base.py](tests/test_base.py)
- [tests/test_indicators.py](tests/test_indicators.py)
- [tests/test_returns.py](tests/test_returns.py)
- [vectorbt/indicators/factory.py](vectorbt/indicators/factory.py)

</details>



## Purpose and Scope

This document explains how vectorbt integrates with external technical analysis libraries to leverage their extensive indicator implementations. The integration system allows users to wrap indicators from TA-Lib, pandas-ta, and ta libraries into vectorbt's `IndicatorFactory` framework, enabling them to benefit from vectorbt's parameter grid optimization, caching, and pandas-style indexing while using proven indicator implementations.

For information about creating custom indicators from scratch, see [Creating Custom Indicators](). For details on the native indicator implementations, see [Built-in Technical Indicators]().

Sources: [vectorbt/indicators/factory.py:4-10]()

---

## Supported External Libraries

vectorbt provides automatic integration adapters for three popular technical analysis libraries:

| Library | Purpose | Key Features | Integration Method |
|---------|---------|--------------|-------------------|
| **TA-Lib** | Industry-standard technical analysis | 200+ indicators, battle-tested implementations, written in C for performance | `from_talib()` |
| **pandas-ta** | Pandas-native technical analysis | 130+ indicators, DataFrame-oriented API, pure Python | `from_pandas_ta()` |
| **ta** | Python technical analysis | 40+ indicators, pandas integration, no external dependencies | `from_ta()` |

Sources: [vectorbt/indicators/factory.py:1092-1094](), [vectorbt/indicators/factory.py:1163-1165](), [vectorbt/indicators/factory.py:1194-1196]()

---

## Integration Architecture

The following diagram shows how external library indicators are wrapped into vectorbt's indicator system:

```mermaid
graph TB
    subgraph "External Libraries"
        TALib["TA-Lib<br/>C library with Python bindings"]
        PandasTA["pandas-ta<br/>Pure Python library"]
        TALib2["ta library<br/>Python TA library"]
    end
    
    subgraph "Integration Layer"
        FromTALib["IndicatorFactory.from_talib()<br/>Automatic wrapper generation"]
        FromPandasTA["IndicatorFactory.from_pandas_ta()<br/>Strategy-based wrapper"]
        FromTA["IndicatorFactory.from_ta()<br/>IndicatorMixin wrapper"]
    end
    
    subgraph "IndicatorFactory Core"
        FromApplyFunc["from_apply_func()<br/>keep_pd=True, to_2d=False"]
        FromCustomFunc["from_custom_func()<br/>Custom output handling"]
        RunPipeline["run_pipeline()<br/>Parameter broadcasting<br/>Caching, Wrapping"]
    end
    
    subgraph "Generated Indicator Class"
        RunMethod["run() method<br/>Execute with params"]
        RunCombs["run_combs() method<br/>Parameter combinations"]
        Properties["Output properties<br/>Pandas accessors"]
        Plotting["plot() methods<br/>Visualization"]
    end
    
    subgraph "User Interface"
        ShortcutFuncs["vbt.talib()<br/>vbt.pandas_ta()<br/>vbt.ta()"]
        DirectUsage["Generated class<br/>MyIndicator.run()"]
    end
    
    TALib --> FromTALib
    PandasTA --> FromPandasTA
    TALib2 --> FromTA
    
    FromTALib --> FromApplyFunc
    FromPandasTA --> FromApplyFunc
    FromTA --> FromCustomFunc
    
    FromApplyFunc --> RunPipeline
    FromCustomFunc --> RunPipeline
    
    RunPipeline --> RunMethod
    RunPipeline --> RunCombs
    RunPipeline --> Properties
    RunPipeline --> Plotting
    
    ShortcutFuncs --> FromTALib
    ShortcutFuncs --> FromPandasTA
    ShortcutFuncs --> FromTA
    
    RunMethod --> DirectUsage
    RunCombs --> DirectUsage
```

**Integration Architecture Diagram**

The integration layer automatically discovers input parameters, output names, and other metadata from the external library functions, then generates a fully-featured vectorbt indicator class with parameter optimization and caching capabilities.

Sources: [vectorbt/indicators/factory.py:1-1161]()

---

## TA-Lib Integration

### Overview

TA-Lib (Technical Analysis Library) is the most widely-used technical analysis library, offering 200+ indicators implemented in C for maximum performance. vectorbt's `from_talib()` method automatically introspects TA-Lib functions and generates corresponding indicator classes.

Sources: [vectorbt/indicators/factory.py:1092-1094]()

### Class Method Signature

```python
IndicatorFactory.from_talib(func_name: str, **kwargs) -> Type[IndicatorBase]
```

The method automatically extracts:
- Input names from the TA-Lib function signature
- Parameter names and their default values
- Output names from the function's return structure
- Parameter types and constraints

Sources: [vectorbt/indicators/factory.py:1092-1161]()

### Code Entity Mapping

```mermaid
graph LR
    subgraph "User Code"
        UserCall["vbt.talib('RSI')<br/>or<br/>vbt.IndicatorFactory.from_talib('RSI')"]
    end
    
    subgraph "vectorbt.indicators module"
        TalibShortcut["talib() function<br/>[vectorbt/indicators/factory.py:1159-1161]"]
        FactoryMethod["IndicatorFactory.from_talib()<br/>[vectorbt/indicators/factory.py:1092-1157]"]
    end
    
    subgraph "TA-Lib Library"
        TalibFunc["talib.RSI()<br/>Native C function"]
        TalibAbstract["talib.abstract.RSI<br/>Function metadata"]
    end
    
    subgraph "Generated Class"
        IndicatorClass["RSI class<br/>extends IndicatorBase"]
        RunMethod2["run() method<br/>Parameter grid execution"]
        OutputProps["rsi property<br/>Wrapped pandas output"]
    end
    
    UserCall --> TalibShortcut
    TalibShortcut --> FactoryMethod
    FactoryMethod --> TalibAbstract
    FactoryMethod --> TalibFunc
    
    FactoryMethod --> IndicatorClass
    IndicatorClass --> RunMethod2
    IndicatorClass --> OutputProps
```

**TA-Lib Integration Code Flow**

Sources: [vectorbt/indicators/factory.py:1092-1161]()

### Usage Example

```python
import vectorbt as vbt

# Create RSI indicator from TA-Lib
RSI = vbt.talib('RSI')

# Or use the full method
RSI = vbt.IndicatorFactory.from_talib('RSI')

# Run with single parameter
rsi_14 = RSI.run(price, timeperiod=14)

# Run with parameter grid
rsi_multi = RSI.run(price, timeperiod=[10, 14, 20])

# Access outputs
print(rsi_multi.rsi)

# Generate crossover signals
oversold_entries = rsi_multi.rsi < 30
overbought_exits = rsi_multi.rsi > 70
```

Sources: [vectorbt/indicators/factory.py:1092-1161]()

### Supported TA-Lib Functions

All TA-Lib abstract functions are supported, including:

| Category | Example Functions |
|----------|-------------------|
| Overlap Studies | `SMA`, `EMA`, `BBANDS`, `SAR` |
| Momentum Indicators | `RSI`, `MACD`, `STOCH`, `ADX` |
| Volume Indicators | `OBV`, `AD`, `ADOSC` |
| Volatility Indicators | `ATR`, `NATR`, `TRANGE` |
| Price Transform | `AVGPRICE`, `MEDPRICE`, `TYPPRICE` |
| Cycle Indicators | `HT_DCPERIOD`, `HT_DCPHASE` |
| Pattern Recognition | `CDL*` patterns (50+) |

Sources: [vectorbt/indicators/factory.py:1092-1157]()

---

## pandas-ta Integration

### Overview

pandas-ta is a pure Python technical analysis library designed to work seamlessly with pandas DataFrames. It provides 130+ indicators and supports custom strategy definitions. vectorbt integrates with pandas-ta by wrapping its functions while preserving the DataFrame-oriented workflow.

Sources: [vectorbt/indicators/factory.py:1163-1165]()

### Class Method Signature

```python
IndicatorFactory.from_pandas_ta(
    func_name: str,
    strategy_name: Optional[str] = None,
    **kwargs
) -> Type[IndicatorBase]
```

Sources: [vectorbt/indicators/factory.py:1163-1192]()

### Manual Wrapper Example

Since pandas-ta operates on DataFrames rather than individual arrays, integration often requires manual wrapping using `from_apply_func` with `keep_pd=True`:

```python
import pandas as pd
import pandas_ta  # or: import pandas_ta_classic as pandas_ta
import vectorbt as vbt

def apply_func(open, high, low, close, volume, ema_len, linreg_len):
    # Combine inputs into DataFrame (already broadcasted by vectorbt)
    df = pd.DataFrame(dict(
        open=open, 
        high=high, 
        low=low, 
        close=close, 
        volume=volume
    ))
    
    # Apply pandas-ta strategy
    df.ta.strategy(pandas_ta.Strategy("MyStrategy", [
        dict(kind='ema', length=ema_len),
        dict(kind='linreg', close='EMA_' + str(ema_len), length=linreg_len)
    ]))
    
    # Return outputs as tuple (excluding original OHLCV columns)
    return tuple([df.iloc[:, i] for i in range(5, len(df.columns))])

# Create indicator factory
MyInd = vbt.IndicatorFactory(
    input_names=['open', 'high', 'low', 'close', 'volume'],
    param_names=['ema_len', 'linreg_len'],
    output_names=['ema', 'ema_linreg']
).from_apply_func(
    apply_func,
    keep_pd=True,      # Pass pandas objects instead of NumPy arrays
    to_2d=False        # Keep Series as 1D
)

# Run the indicator
result = MyInd.run(
    ohlcv['Open'],
    ohlcv['High'],
    ohlcv['Low'],
    ohlcv['Close'],
    ohlcv['Volume'],
    ema_len=5,
    linreg_len=[8, 9, 10]
)

print(result.ema_linreg)
```

Sources: [vectorbt/indicators/factory.py:735-783]()

### Key Integration Parameters

The following table shows the critical parameters for pandas-ta integration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `keep_pd` | `True` | Pass pandas Series/DataFrame to apply function instead of NumPy arrays |
| `to_2d` | `False` | Preserve Series as 1D (pandas-ta expects Series, not 2D arrays) |
| `input_names` | List of OHLCV columns | Define which price components to pass |
| `output_names` | List of indicator outputs | Name the returned values for property access |

Sources: [vectorbt/indicators/factory.py:735-783]()

---

## ta Library Integration

### Overview

The `ta` library provides 40+ technical analysis indicators with pandas integration and no external dependencies. It uses an object-oriented approach where indicators are classes implementing the `IndicatorMixin` interface.

Sources: [vectorbt/indicators/factory.py:1194-1196]()

### Class Method Signature

```python
IndicatorFactory.from_ta(indicator_class: Type[IndicatorMixin], **kwargs) -> Type[IndicatorBase]
```

Sources: [vectorbt/indicators/factory.py:1194-1223]()

### Integration Approach

The `ta` library uses a different architecture than TA-Lib and pandas-ta. Each indicator is a class that must be instantiated with input data:

```python
import vectorbt as vbt
from ta.momentum import RSIIndicator

# Create wrapper for ta RSI
RSI_TA = vbt.IndicatorFactory.from_ta(RSIIndicator)

# Or use shortcut
RSI_TA = vbt.ta(RSIIndicator)

# Run with parameters
rsi_result = RSI_TA.run(
    close=price,
    window=[10, 14, 20]
)

# Access output
print(rsi_result.rsi)
```

Sources: [vectorbt/indicators/factory.py:1194-1223]()

---

## Integration Data Flow

The following diagram illustrates how data flows through the external library integration:

```mermaid
graph TB
    subgraph "Input Stage"
        UserData["User Data<br/>price, ohlcv DataFrame"]
        Params["Parameters<br/>window=[10,14,20]"]
    end
    
    subgraph "Preprocessing"
        Broadcast["reshape_fns.broadcast()<br/>Align shapes, indexes"]
        Wrapper["ArrayWrapper<br/>Track metadata"]
        ToPandas["to_pd conversion<br/>NumPy → pandas (if keep_pd=True)"]
    end
    
    subgraph "External Library Execution"
        LibraryFunc["External library function<br/>talib.RSI() / pandas_ta / ta"]
        LibraryOutput["Library output<br/>NumPy array or pandas object"]
    end
    
    subgraph "Postprocessing"
        ToNumpy["to_numpy conversion<br/>pandas → NumPy"]
        Concatenate["combine_fns.apply_and_concat()<br/>Combine parameter results"]
        WrapOutput["Wrap with ArrayWrapper<br/>Restore index, columns"]
    end
    
    subgraph "Indicator Instance"
        Properties["Output properties<br/>.rsi, .macd, etc."]
        Methods["Helper methods<br/>.rsi_above(), .plot()"]
        Indexing["Pandas indexing<br/>.loc, .iloc, .window_loc"]
    end
    
    UserData --> Broadcast
    Params --> Broadcast
    Broadcast --> Wrapper
    Wrapper --> ToPandas
    
    ToPandas --> LibraryFunc
    LibraryFunc --> LibraryOutput
    LibraryOutput --> ToNumpy
    
    ToNumpy --> Concatenate
    Concatenate --> WrapOutput
    
    WrapOutput --> Properties
    WrapOutput --> Methods
    WrapOutput --> Indexing
```

**External Library Integration Data Flow**

The key difference between native vectorbt indicators and external library indicators is that external libraries typically don't support vectorized parameter grids. vectorbt handles this by calling the external function once per parameter combination and concatenating the results.

Sources: [vectorbt/indicators/factory.py:20-21](), [vectorbt/indicators/factory.py:725-791]()

---

## Comparison: Native vs. External Indicators

### Performance Characteristics

| Aspect | Native vectorbt Indicators | External Library Indicators |
|--------|---------------------------|----------------------------|
| **Execution** | Numba JIT-compiled, parallel | Library-dependent (C/Python) |
| **Caching** | Built-in cache/apply pattern | No automatic caching |
| **Parameter Grid** | Vectorized, computed once | Loop over parameters |
| **Memory** | Efficient with large grids | May duplicate computations |
| **Speed** | Very fast for wide matrices | Fast for individual calls |

Sources: [vectorbt/indicators/factory.py:792-853](), [vectorbt/indicators/factory.py:856-947]()

### When to Use Each Approach

**Use Native vectorbt Indicators when:**
- Testing thousands of parameter combinations
- Working with wide matrices (many columns)
- Performance is critical
- You need the cache/apply optimization pattern

**Use External Library Indicators when:**
- You need a specific indicator not implemented in vectorbt
- You want battle-tested, industry-standard implementations
- You're integrating with existing TA-Lib/pandas-ta workflows
- Parameter grids are small or non-existent

Sources: [vectorbt/indicators/factory.py:792-853](), [vectorbt/indicators/factory.py:856-947]()

---

## Integration Method Details

### from_apply_func vs. from_custom_func

External library integration typically uses one of two base methods:

```mermaid
graph TB
    subgraph "from_apply_func Workflow"
        ApplyInput["Inputs broadcasted to same shape"]
        ApplyCache["Optional cache_func_nb<br/>Pre-compute expensive operations"]
        ApplyFunc["apply_func or apply_func_nb<br/>Called once per parameter combo"]
        ApplyOutput["Returns output array(s)<br/>Same shape as inputs"]
    end
    
    subgraph "from_custom_func Workflow"
        CustomInput["Inputs + Parameters"]
        CustomFunc["custom_func<br/>Complete control over logic"]
        CustomOutput["Returns output array(s)<br/>Any shape, handled by user"]
    end
    
    ApplyInput --> ApplyCache
    ApplyCache --> ApplyFunc
    ApplyFunc --> ApplyOutput
    
    CustomInput --> CustomFunc
    CustomFunc --> CustomOutput
    
    style ApplyFunc fill:#f9f9f9
    style CustomFunc fill:#f9f9f9
```

**Integration Method Comparison**

**from_apply_func** (most common for external libraries):
- Automatically handles parameter broadcasting
- Supports caching via `cache_func`
- Expects consistent output shapes
- Used for TA-Lib and pandas-ta integration

**from_custom_func** (advanced cases):
- Full control over parameter handling
- Can return variable-length outputs
- No automatic caching
- Used for complex ta library integrations

Sources: [vectorbt/indicators/factory.py:4-24](), [tests/test_indicators.py:90-180]()

---

## Key Configuration Options

### keep_pd Parameter

The `keep_pd` parameter determines whether inputs are passed as pandas objects or NumPy arrays:

```python
# With keep_pd=True (for pandas-ta)
MyInd = vbt.IndicatorFactory(
    input_names=['close'],
    param_names=['window'],
    output_names=['ma']
).from_apply_func(
    my_pandas_func,  # Receives pd.Series
    keep_pd=True
)

# With keep_pd=False (default, for TA-Lib)
MyInd = vbt.IndicatorFactory(
    input_names=['close'],
    param_names=['window'],
    output_names=['ma']
).from_apply_func(
    my_numpy_func,   # Receives np.ndarray
    keep_pd=False
)
```

**Important:** When `keep_pd=True`, all input arrays will have the same index and columns (already broadcasted by vectorbt).

Sources: [vectorbt/indicators/factory.py:725-730]()

### to_2d Parameter

The `to_2d` parameter controls Series dimension handling:

```python
# to_2d=False: Series remains 1D
# Use this for pandas-ta (expects Series)
MyInd = vbt.IndicatorFactory(...).from_apply_func(
    func,
    keep_pd=True,
    to_2d=False  # Pass Series as-is
)

# to_2d=True: Series expanded to 2D
# Use this for vectorbt native indicators
MyInd = vbt.IndicatorFactory(...).from_apply_func(
    func_nb,
    keep_pd=False,
    to_2d=True  # Convert to 2D array
)
```

Sources: [vectorbt/indicators/factory.py:492-494]()

---

## Practical Examples

### Example 1: TA-Lib Bollinger Bands

```python
import vectorbt as vbt
import pandas as pd

# Load data
data = vbt.YFData.download("AAPL", start="2020-01-01", end="2021-01-01")
close = data.get("Close")

# Create TA-Lib Bollinger Bands indicator
BBANDS = vbt.talib('BBANDS')

# Run with multiple parameter combinations
bbands = BBANDS.run(
    close,
    timeperiod=[10, 20, 30],
    nbdevup=2,
    nbdevdn=2,
    matype=0  # Simple Moving Average
)

# Access outputs
upper_band = bbands.upperband
middle_band = bbands.middleband
lower_band = bbands.lowerband

# Generate signals using vectorbt's comparison methods
entries = bbands.close_below(bbands.lowerband)
exits = bbands.close_above(bbands.upperband)

# Backtest
pf = vbt.Portfolio.from_signals(
    close,
    entries,
    exits,
    init_cash=10000
)

print(pf.stats())
```

Sources: [vectorbt/indicators/factory.py:1092-1157]()

### Example 2: Multi-Indicator pandas-ta Strategy

```python
import vectorbt as vbt
import pandas as pd
import pandas_ta

# Create composite indicator
def composite_strategy(close, fast_len, slow_len, rsi_len):
    df = pd.DataFrame({'close': close})
    
    # Apply multiple indicators
    df.ta.strategy(pandas_ta.Strategy("Composite", [
        dict(kind='sma', length=fast_len, col_names=('fast_sma',)),
        dict(kind='sma', length=slow_len, col_names=('slow_sma',)),
        dict(kind='rsi', length=rsi_len)
    ]))
    
    return df['fast_sma'], df['slow_sma'], df[f'RSI_{rsi_len}']

MyStrategy = vbt.IndicatorFactory(
    input_names=['close'],
    param_names=['fast_len', 'slow_len', 'rsi_len'],
    output_names=['fast_sma', 'slow_sma', 'rsi']
).from_apply_func(
    composite_strategy,
    keep_pd=True,
    to_2d=False
)

# Run strategy
result = MyStrategy.run(
    close,
    fast_len=10,
    slow_len=30,
    rsi_len=14
)

# Combine signals
ma_cross_entries = result.fast_sma_crossed_above(result.slow_sma)
rsi_filter = result.rsi < 70
entries = ma_cross_entries & rsi_filter

ma_cross_exits = result.fast_sma_crossed_below(result.slow_sma)
exits = ma_cross_exits | (result.rsi > 80)
```

Sources: [vectorbt/indicators/factory.py:735-783]()

### Example 3: ta Library Custom Indicator

```python
import vectorbt as vbt
from ta.trend import SMAIndicator, EMAIndicator
from ta.momentum import RSIIndicator

# Wrap individual indicators
SMA = vbt.ta(SMAIndicator)
EMA = vbt.ta(EMAIndicator)
RSI = vbt.ta(RSIIndicator)

# Run with parameter grids
sma_result = SMA.run(close=price, window=[10, 20, 50])
ema_result = EMA.run(close=price, window=[10, 20, 50])
rsi_result = RSI.run(close=price, window=[10, 14, 20])

# Compare SMA vs EMA performance
sma_entries = sma_result.close_crossed_above(sma_result.sma_indicator)
ema_entries = ema_result.close_crossed_above(ema_result.ema_indicator)

sma_pf = vbt.Portfolio.from_signals(price, sma_entries)
ema_pf = vbt.Portfolio.from_signals(price, ema_entries)

print("SMA Total Return:", sma_pf.total_return())
print("EMA Total Return:", ema_pf.total_return())
```

Sources: [vectorbt/indicators/factory.py:1194-1223]()

---

## Performance Optimization Tips

### Minimize Library Calls

External library functions are called once per parameter combination. With large parameter grids, this can be slow:

```python
# Inefficient: 1000 separate TA-Lib calls
RSI = vbt.talib('RSI')
result = RSI.run(price, timeperiod=list(range(2, 1002)))

# Better: Use native vectorbt for parameter sweeps
from vectorbt.indicators import RSI as VBT_RSI
result = VBT_RSI.run(price, window=list(range(2, 1002)))
```

Sources: [vectorbt/indicators/factory.py:792-853]()

### Cache Expensive Operations

When wrapping external libraries manually, implement caching:

```python
def apply_func_with_cache(close, window, cache_dict):
    # Retrieve from cache if available
    h = hash(window)
    if h in cache_dict:
        return cache_dict[h]
    
    # Otherwise compute and cache
    result = expensive_talib_call(close, window)
    cache_dict[h] = result
    return result

def cache_func(close, windows):
    cache_dict = dict()
    for window in set(windows):  # Only unique values
        h = hash(window)
        cache_dict[h] = expensive_talib_call(close, window)
    return cache_dict
```

Sources: [vectorbt/indicators/factory.py:837-846]()

### Use run_unique for Repeated Parameters

Enable `run_unique` when parameter combinations contain duplicates:

```python
# Many repeated values
RSI = vbt.talib('RSI')
result = RSI.run(
    price,
    timeperiod=[14] * 100 + [20] * 100,  # Only 2 unique values
    run_unique=True  # Compute only twice, reuse results
)
```

Sources: [vectorbt/indicators/factory.py:856-947]()

---

## Troubleshooting

### Common Issues

**Issue 1: "keep_pd must be True for pandas-ta integration"**

pandas-ta expects pandas objects, not NumPy arrays.

```python
# Wrong
MyInd = vbt.IndicatorFactory(...).from_apply_func(pandas_ta_func)

# Correct
MyInd = vbt.IndicatorFactory(...).from_apply_func(
    pandas_ta_func,
    keep_pd=True,
    to_2d=False
)
```

Sources: [vectorbt/indicators/factory.py:725-730]()

**Issue 2: "Output shape mismatch"**

External library returns wrong shape. Ensure your wrapper function returns arrays matching the input shape × number of parameter combinations.

```python
def apply_func(close, window):
    # Wrong: returns Series
    return talib.SMA(close, window)
    
    # Correct: returns 2D array
    result = talib.SMA(close.values if hasattr(close, 'values') else close, window)
    return result.reshape(-1, 1) if result.ndim == 1 else result
```

Sources: [vectorbt/indicators/factory.py:725-791]()

**Issue 3: "TA-Lib function not found"**

Ensure TA-Lib is installed correctly:

```bash
pip install TA-Lib
# or
conda install -c conda-forge ta-lib
```

Sources: [tests/test_indicators.py:35-38]()

---

## Shortcut Functions

For convenience, vectorbt provides shortcut functions that call the corresponding `IndicatorFactory` class methods:

```mermaid
graph LR
    subgraph "Shortcut Functions"
        TalibFunc["vbt.talib('RSI')<br/>[vectorbt/indicators/factory.py:1159-1161]"]
        PandasTAFunc["vbt.pandas_ta(...)<br/>[vectorbt/indicators/factory.py:1189-1192]"]
        TAFunc["vbt.ta(RSIIndicator)<br/>[vectorbt/indicators/factory.py:1220-1223]"]
    end
    
    subgraph "Factory Methods"
        FromTalib["IndicatorFactory.from_talib('RSI')"]
        FromPandasTA["IndicatorFactory.from_pandas_ta(...)"]
        FromTA["IndicatorFactory.from_ta(RSIIndicator)"]
    end
    
    TalibFunc --> FromTalib
    PandasTAFunc --> FromPandasTA
    TAFunc --> FromTA
```

**Integration Shortcut Functions**

These shortcuts are equivalent to calling the factory methods directly but provide a more concise syntax:

```python
# Using shortcuts
RSI_talib = vbt.talib('RSI')
RSI_ta = vbt.ta(RSIIndicator)

# Equivalent to
RSI_talib = vbt.IndicatorFactory.from_talib('RSI')
RSI_ta = vbt.IndicatorFactory.from_ta(RSIIndicator)
```

Sources: [vectorbt/indicators/factory.py:1159-1161](), [vectorbt/indicators/factory.py:1189-1192](), [vectorbt/indicators/factory.py:1220-1223]()

---

## Summary

External library integration in vectorbt provides the best of both worlds:
- Access to 300+ battle-tested indicator implementations from TA-Lib, pandas-ta, and ta
- vectorbt's powerful parameter optimization, caching, and indexing capabilities
- Seamless integration with the portfolio backtesting engine

The integration is achieved through three specialized factory methods (`from_talib`, `from_pandas_ta`, `from_ta`) that automatically wrap external functions into fully-featured vectorbt indicator classes. For libraries with unique APIs, manual wrapping using `from_apply_func` with `keep_pd=True` provides complete flexibility.

Choose native vectorbt indicators for maximum performance with large parameter grids, and use external library integration when you need specific indicators or industry-standard implementations.

Sources: [vectorbt/indicators/factory.py:1-1223]()

---

# Page: Label Generation

# Label Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_labels.py](tests/test_labels.py)
- [tests/test_settings.py](tests/test_settings.py)
- [vectorbt/labels/__init__.py](vectorbt/labels/__init__.py)
- [vectorbt/labels/generators.py](vectorbt/labels/generators.py)
- [vectorbt/labels/nb.py](vectorbt/labels/nb.py)
- [vectorbt/signals/factory.py](vectorbt/signals/factory.py)
- [vectorbt/signals/generators.py](vectorbt/signals/generators.py)

</details>



This page documents the `vectorbt.labels` module, which provides tools for generating look-ahead indicators and labels for supervised learning tasks. It covers the available label generators like `FMEAN`, `FSTD`, `FMIN`, `FMAX`, `FIXLB`, `MEANLB`, `LEXLB`, and `TRENDLB`, their underlying Numba kernels in `labels/nb.py` [vectorbt/labels/nb.py](), and related enumerations. These generators are built using the `IndicatorFactory` pattern, allowing for flexible parameterization and integration into `vectorbt`'s vectorized backtesting framework.

Sources:
* [vectorbt/labels/__init__.py:1-11]()
* [vectorbt/labels/generators.py:1-181]()
* [vectorbt/labels/nb.py:1-335]()

## Look-Ahead Indicators

The `vectorbt.labels` module provides several "look-ahead" indicators. These indicators calculate statistics about future price movements relative to the current point in time. While useful for generating labels for supervised learning, it's crucial to understand that using these directly in a trading strategy would introduce look-ahead bias [vectorbt/labels/nb.py:10-14]().

All look-ahead indicators are built using `IndicatorFactory` [vectorbt/labels/generators.py:16-61]().

### FMEAN (Future Mean)

`FMEAN` calculates the mean of the `close` price over a future `window`. It can compute either a simple rolling mean or an exponentially weighted moving average (EWMA).

*   **Class Name**: `FMEAN` [vectorbt/labels/generators.py:17]()
*   **Input Names**: `close` [vectorbt/labels/generators.py:19]()
*   **Parameter Names**: `window`, `ewm` [vectorbt/labels/generators.py:20]()
*   **Output Names**: `fmean` [vectorbt/labels/generators.py:21]()
*   **Numba Kernel**: `future_mean_apply_nb` [vectorbt/labels/nb.py:25-34]()

The `future_mean_apply_nb` function [vectorbt/labels/nb.py:25-34]() computes the future mean. If `ewm` is `True`, it uses `generic_nb.ewm_mean_nb` [vectorbt/labels/nb.py:28]() on the reversed `close` array, then reverses the result. Otherwise, it uses `generic_nb.rolling_mean_nb` [vectorbt/labels/nb.py:30](). The `wait` parameter (defaulting to 1) shifts the output to exclude the current value from the calculation [vectorbt/labels/nb.py:31-32]().

Sources:
* [vectorbt/labels/generators.py:16-24]()
* [vectorbt/labels/nb.py:10-14]()
* [vectorbt/labels/nb.py:25-34]()
* [tests/test_labels.py:44-94]()

### FSTD (Future Standard Deviation)

`FSTD` calculates the standard deviation of the `close` price over a future `window`. Similar to `FMEAN`, it supports both simple rolling standard deviation and EWMA.

*   **Class Name**: `FSTD` [vectorbt/labels/generators.py:27]()
*   **Input Names**: `close` [vectorbt/labels/generators.py:29]()
*   **Parameter Names**: `window`, `ewm` [vectorbt/labels/generators.py:30]()
*   **Output Names**: `fstd` [vectorbt/labels/generators.py:31]()
*   **Numba Kernel**: `future_std_apply_nb` [vectorbt/labels/nb.py:37-53]()

The `future_std_apply_nb` function [vectorbt/labels/nb.py:37-53]() computes the future standard deviation, using `generic_nb.ewm_std_nb` [vectorbt/labels/nb.py:48]() or `generic_nb.rolling_std_nb` [vectorbt/labels/nb.py:50]() depending on the `ewm` parameter. It also respects the `wait` parameter [vectorbt/labels/nb.py:51-52]().

Sources:
* [vectorbt/labels/generators.py:26-40]()
* [vectorbt/labels/nb.py:37-53]()
* [tests/test_labels.py:96-146]()

### FMIN (Future Minimum)

`FMIN` identifies the minimum `close` price within a future `window`.

*   **Class Name**: `FMIN` [vectorbt/labels/generators.py:43]()
*   **Input Names**: `close` [vectorbt/labels/generators.py:45]()
*   **Parameter Names**: `window` [vectorbt/labels/generators.py:46]()
*   **Output Names**: `fmin` [vectorbt/labels/generators.py:47]()
*   **Numba Kernel**: `future_min_apply_nb` [vectorbt/labels/nb.py:56-62]()

The `future_min_apply_nb` function [vectorbt/labels/nb.py:56-62]() uses `generic_nb.rolling_min_nb` [vectorbt/labels/nb.py:59]() on the reversed `close` array to find the future minimum, then applies the `wait` shift [vectorbt/labels/nb.py:60-61]().

Sources:
* [vectorbt/labels/generators.py:43-50]()
* [vectorbt/labels/nb.py:56-62]()
* [tests/test_labels.py:148-172]()

### FMAX (Future Maximum)

`FMAX` identifies the maximum `close` price within a future `window`.

*   **Class Name**: `FMAX` [vectorbt/labels/generators.py:53]()
*   **Input Names**: `close` [vectorbt/labels/generators.py:55]()
*   **Parameter Names**: `window` [vectorbt/labels/generators.py:56]()
*   **Output Names**: `fmax` [vectorbt/labels/generators.py:57]()
*   **Numba Kernel**: `future_max_apply_nb` [vectorbt/labels/nb.py:65-71]()

The `future_max_apply_nb` function [vectorbt/labels/nb.py:65-71]() uses `generic_nb.rolling_max_nb` [vectorbt/labels/nb.py:68]() on the reversed `close` array to find the future maximum, then applies the `wait` shift [vectorbt/labels/nb.py:69-70]().

Sources:
* [vectorbt/labels/generators.py:53-60]()
* [vectorbt/labels/nb.py:65-71]()
* [tests/test_labels.py:175-188]()

## Label Generators

Label generators are designed to produce target variables for supervised learning models, often indicating future price movements or patterns. They are also built using `IndicatorFactory` [vectorbt/labels/generators.py:76-171]().

### FIXLB (Fixed Labels)

`FIXLB` generates labels based on the percentage change from the current `close` price to a `close` price `n` periods in the future.

*   **Class Name**: `FIXLB` [vectorbt/labels/generators.py:76]()
*   **Input Names**: `close` [vectorbt/labels/generators.py:78]()
*   **Parameter Names**: `n` [vectorbt/labels/generators.py:79]()
*   **Output Names**: `labels` [vectorbt/labels/generators.py:80]()
*   **Numba Kernel**: `fixed_labels_apply_nb` [vectorbt/labels/nb.py:75-77]()

The `fixed_labels_apply_nb` function [vectorbt/labels/nb.py:75-77]() calculates `(future_close - current_close) / current_close` using `generic_nb.bshift_nb` [vectorbt/labels/nb.py:77]() to get the future `close` value.

Sources:
* [vectorbt/labels/generators.py:76-82]()
* [vectorbt/labels/nb.py:75-77]()

### MEANLB (Mean Labels)

`MEANLB` generates labels based on the percentage change from the current `close` price to the mean of the `close` price over a future `window`. It can use either a simple rolling mean or an EWMA.

*   **Class Name**: `MEANLB` [vectorbt/labels/generators.py:94]()
*   **Input Names**: `close` [vectorbt/labels/generators.py:96]()
*   **Parameter Names**: `window`, `ewm` [vectorbt/labels/generators.py:97]()
*   **Output Names**: `labels` [vectorbt/labels/generators.py:98]()
*   **Numba Kernel**: `mean_labels_apply_nb` [vectorbt/labels/nb.py:81-83]()

The `mean_labels_apply_nb` function [vectorbt/labels/nb.py:81-83]() leverages `future_mean_apply_nb` [vectorbt/labels/nb.py:83]() to get the future mean and then calculates the percentage change.

Sources:
* [vectorbt/labels/generators.py:94-100]()
* [vectorbt/labels/nb.py:81-83]()

### LEXLB (Local Extrema Labels)

`LEXLB` identifies local extrema (peaks and troughs) in the `close` price series based on positive and negative thresholds.

*   **Class Name**: `LEXLB` [vectorbt/labels/generators.py:112]()
*   **Input Names**: `close` [vectorbt/labels/generators.py:114]()
*   **Parameter Names**: `pos_th`, `neg_th` [vectorbt/labels/generators.py:115]()
*   **Output Names**: `labels` [vectorbt/labels/generators.py:116]()
*   **Numba Kernel**: `local_extrema_apply_nb` [vectorbt/labels/nb.py:101-161]()

The `local_extrema_apply_nb` function [vectorbt/labels/nb.py:101-161]() iterates through the `close` series to find points where the price movement exceeds `pos_th` (for peaks) or `neg_th` (for troughs). It returns `1` for a peak, `-1` for a trough, and `0` otherwise [vectorbt/labels/nb.py:107](). It also includes helper functions `get_symmetric_pos_th_nb` [vectorbt/labels/nb.py:87-91]() and `get_symmetric_neg_th_nb` [vectorbt/labels/nb.py:94-97]() for calculating symmetric thresholds.

Sources:
* [vectorbt/labels/generators.py:112-122]()
* [vectorbt/labels/nb.py:87-91]()
* [vectorbt/labels/nb.py:94-97]()
* [vectorbt/labels/nb.py:101-161]()

### TRENDLB (Trend Labels)

`TRENDLB` generates labels indicating trends based on local extrema. It uses `local_extrema_apply_nb` internally and then processes these extrema to define trends.

*   **Class Name**: `TRENDLB` [vectorbt/labels/generators.py:134]()
*   **Input Names**: `close` [vectorbt/labels/generators.py:136]()
*   **Parameter Names**: `pos_th`, `neg_th`, `mode` [vectorbt/labels/generators.py:137]()
*   **Output Names**: `labels` [vectorbt/labels/generators.py:138]()
*   **Numba Kernel**: `trend_labels_apply_nb` (dispatched) [vectorbt/labels/generators.py:141]()

The `TRENDLB` factory uses `dispatch.trend_labels_apply` [vectorbt/labels/generators.py:141](), which routes to Numba kernels like `bn_trend_labels_nb` [vectorbt/labels/nb.py:164-184]() or `bn_cont_trend_labels_nb` [vectorbt/labels/nb.py:187-188]() based on the `mode` parameter.
The `TrendMode` enum [vectorbt/labels/enums.py]() defines different ways to interpret trends:
*   `TrendMode.Binary`: Returns `0` for H-L (high-low) and `1` for L-H (low-high) trends [vectorbt/labels/nb.py:166]().
*   `TrendMode.Continuous`: Normalizes each range between two extrema between `0` (will go up) and `1` (will go down) [vectorbt/labels/nb.py:187-188]().

Sources:
* [vectorbt/labels/enums.py]()
* [vectorbt/labels/generators.py:134-145]()
* [vectorbt/labels/nb.py:164-184]()
* [vectorbt/labels/nb.py:187-188]()

### BOLB (Breakout Labels)

`BOLB` generates labels based on breakout conditions, identifying when the price moves beyond a certain threshold from a previous price point within a window.

*   **Class Name**: `BOLB` [vectorbt/labels/generators.py:157]()
*   **Input Names**: `close` [vectorbt/labels/generators.py:159]()
*   **Parameter Names**: `window`, `pos_th`, `neg_th` [vectorbt/labels/generators.py:160]()
*   **Output Names**: `labels` [vectorbt/labels/generators.py:161]()
*   **Numba Kernel**: `breakout_labels_nb` (dispatched) [vectorbt/labels/generators.py:164]()

Sources:
* [vectorbt/labels/generators.py:157-171]()

## Plotting Labels

All label generators (`FIXLB`, `MEANLB`, `LEXLB`, `TRENDLB`, `BOLB`) share a common `_plot` method [vectorbt/labels/generators.py:67-73](). This method plots the `close` price and overlays it with a heatmap of the generated `labels`. It uses `vectorbt.generic.accessors.GenericSRAccessor.overlay_with_heatmap` for visualization.

Sources:
* [vectorbt/labels/generators.py:67-73]()

## `labels/nb.py` Kernels

The `vectorbt.labels.nb` module [vectorbt/labels/nb.py]() contains Numba-compiled functions that form the core logic for the label generators. These functions operate directly on NumPy arrays for performance.

```mermaid
graph TD
    subgraph "vectorbt.labels.nb"
        future_mean_apply_nb["future_mean_apply_nb(close, window, ewm, wait, adjust)"]
        future_std_apply_nb["future_std_apply_nb(close, window, ewm, wait, adjust, ddof)"]
        future_min_apply_nb["future_min_apply_nb(close, window, wait)"]
        future_max_apply_nb["future_max_apply_nb(close, window, wait)"]
        fixed_labels_apply_nb["fixed_labels_apply_nb(close, n)"]
        mean_labels_apply_nb["mean_labels_apply_nb(close, window, ewm, wait, adjust)"]
        get_symmetric_pos_th_nb["get_symmetric_pos_th_nb(neg_th)"]
        get_symmetric_neg_th_nb["get_symmetric_neg_th_nb(pos_th)"]
        local_extrema_apply_nb["local_extrema_apply_nb(close, pos_th, neg_th, flex_2d)"]
        bn_trend_labels_nb["bn_trend_labels_nb(close, local_extrema)"]
        bn_cont_trend_labels_nb["bn_cont_trend_labels_nb(close, local_extrema)"]
    end

    subgraph "vectorbt.generic.nb"
        generic_nb_ewm_mean["ewm_mean_nb"]
        generic_nb_rolling_mean["rolling_mean_nb"]
        generic_nb_ewm_std["ewm_std_nb"]
        generic_nb_rolling_std["rolling_std_nb"]
        generic_nb_rolling_min["rolling_min_nb"]
        generic_nb_rolling_max["rolling_max_nb"]
        generic_nb_bshift["bshift_nb"]
    end

    future_mean_apply_nb --> generic_nb_ewm_mean
    future_mean_apply_nb --> generic_nb_rolling_mean
    future_mean_apply_nb --> generic_nb_bshift

    future_std_apply_nb --> generic_nb_ewm_std
    future_std_apply_nb --> generic_nb_rolling_std
    future_std_apply_nb --> generic_nb_bshift

    future_min_apply_nb --> generic_nb_rolling_min
    future_min_apply_nb --> generic_nb_bshift

    future_max_apply_nb --> generic_nb_rolling_max
    future_max_apply_nb --> generic_nb_bshift

    fixed_labels_apply_nb --> generic_nb_bshift

    mean_labels_apply_nb --> future_mean_apply_nb

    local_extrema_apply_nb -- "uses" --> flex_select_auto_nb["flex_select_auto_nb"]

    bn_trend_labels_nb -- "depends on" --> local_extrema_apply_nb
    bn_cont_trend_labels_nb -- "depends on" --> local_extrema_apply_nb
```
**Diagram 1: `vectorbt.labels.nb` Numba Kernel Dependencies**

Sources:
* [vectorbt/labels/nb.py:1-335]()

## Enums

The `vectorbt.labels.enums` module defines enumerations used within the label generation process.

### `TrendMode`

The `TrendMode` enum [vectorbt/labels/enums.py]() specifies how trends are defined based on local extrema.

```mermaid
graph TD
    A[TrendMode] --> B{Binary}
    A --> C{Continuous}
```
**Diagram 2: `TrendMode` Enum**

*   **`Binary`**: Represents trends as either `0` (high-low) or `1` (low-high) [vectorbt/labels/nb.py:166]().
*   **`Continuous`**: Normalizes trends between `0` and `1` [vectorbt/labels/nb.py:187-188]().

Sources:
* [vectorbt/labels/enums.py]()
* [vectorbt/labels/nb.py:166]()
* [vectorbt/labels/nb.py:187-188]()

## Usage for Supervised Learning Targets

The label generators in `vectorbt.labels` are primarily designed to create target variables for supervised machine learning models. For example, `FIXLB` or `MEANLB` can generate labels representing future price returns, which a model could then attempt to predict. `LEXLB` and `TRENDLB` can be used to identify specific market patterns (e.g., peaks, troughs, or sustained trends) as targets.

It is critical to remember that these labels are derived from future data. When training a model, ensure that the features used for prediction do not contain any information from the future data that was used to generate the labels, to avoid look-ahead bias.

Sources:
* [vectorbt/labels/nb.py:10-14]()

---

# Page: Signals

# Signals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_signals.py](tests/test_signals.py)
- [vectorbt/returns/nb.py](vectorbt/returns/nb.py)
- [vectorbt/signals/__init__.py](vectorbt/signals/__init__.py)
- [vectorbt/signals/accessors.py](vectorbt/signals/accessors.py)
- [vectorbt/signals/nb.py](vectorbt/signals/nb.py)

</details>



## Purpose and Scope

This page provides an overview of the signal generation, filtering, and ranking systems in vectorbt. Signals are boolean arrays that indicate when specific trading events should occur, most commonly entry and exit points for trades. The signals system provides tools to generate, clean, filter, rank, and analyze these boolean arrays.

For detailed usage of signal generation and processing methods, see [Signal Generation and Processing](#4.1). For stop-based exit signal generation, see [Stop-Based Exit Signals](#4.2). For creating custom signal generators using `SignalFactory`, see [SignalFactory and Generators](#4.3). For information about how signals are used in portfolio backtesting, see page 5.

Sources: [vectorbt/signals/accessors.py:1-192](), [vectorbt/signals/__init__.py:1-37]()

## Core Concepts

### Signal Arrays

Signals in vectorbt are represented as boolean pandas Series or DataFrames where `True` indicates a signal is present at that index. The system distinguishes between:

- **Entry signals**: Indicate when to enter a position (buy for long, sell for short)
- **Exit signals**: Indicate when to exit a position (sell for long, buy for short)
- **Generic signals**: Any boolean series used for analysis or filtering

All signal arrays must have dtype `np.bool_` and are processed using Numba-compiled functions for performance.

### Entry-Exit Pairs

Many signal operations work with entry-exit pairs, where each entry signal should be followed by an exit signal before the next entry. The `clean()` method enforces this constraint by removing redundant signals.

Sources: [vectorbt/signals/accessors.py:430-463](), [vectorbt/signals/nb.py:255-291]()

## System Architecture

**Diagram: Module and Class Layout of vectorbt.signals**

```mermaid
graph TB
    subgraph "signals/accessors.py"
        SignalsAccessor["SignalsAccessor"]
        SignalsSRAccessor["SignalsSRAccessor"]
        SignalsDFAccessor["SignalsDFAccessor"]
        SignalsSRAccessor --> SignalsAccessor
        SignalsDFAccessor --> SignalsAccessor
    end

    subgraph "Accessor Entry Points"
        SeriesVBT["pd.Series.vbt.signals"]
        DataFrameVBT["pd.DataFrame.vbt.signals"]
        SeriesVBT --> SignalsSRAccessor
        DataFrameVBT --> SignalsDFAccessor
    end

    subgraph "signals/nb.py — Numba Core"
        generate_nb["generate_nb()"]
        generate_ex_nb["generate_ex_nb()"]
        generate_enex_nb["generate_enex_nb()"]
        clean_enex_nb["clean_enex_nb()"]
        stop_choice_nb["stop_choice_nb()"]
        ohlc_stop_choice_nb["ohlc_stop_choice_nb()"]
        pos_rank_nb["pos_rank_nb()"]
    end

    subgraph "SignalsAccessor Methods"
        generate["generate()"]
        generate_both["generate_both()"]
        generate_exits["generate_exits()"]
        generate_random["generate_random()"]
        generate_stop_exits["generate_stop_exits()"]
        generate_ohlc_stop_exits["generate_ohlc_stop_exits()"]
        clean["clean()"]
        pos_rank["pos_rank()"]
        map_reduce_between["map_reduce_between()"]
    end

    SignalsAccessor --> generate
    SignalsAccessor --> generate_both
    SignalsAccessor --> generate_exits
    SignalsAccessor --> generate_random
    SignalsAccessor --> generate_stop_exits
    SignalsAccessor --> generate_ohlc_stop_exits
    SignalsAccessor --> clean
    SignalsAccessor --> pos_rank
    SignalsAccessor --> map_reduce_between

    generate --> generate_nb
    generate_both --> generate_enex_nb
    generate_exits --> generate_ex_nb
    clean --> clean_enex_nb
    generate_stop_exits --> stop_choice_nb
    generate_ohlc_stop_exits --> ohlc_stop_choice_nb
    pos_rank --> pos_rank_nb

    subgraph "signals/factory.py + generators.py"
        SignalFactory["SignalFactory"]
        RAND["RAND"]
        STX["STX / STCX"]
        OHLCSTX["OHLCSTX / OHLCSTCX"]
        SignalFactory --> RAND
        SignalFactory --> STX
        SignalFactory --> OHLCSTX
    end
```

The signal system is organized in layers:
1. **Entry points**: `.vbt.signals` accessor on `pd.Series` and `pd.DataFrame`
2. **Accessor layer**: `SignalsAccessor` (and `SignalsSRAccessor`, `SignalsDFAccessor`) in [vectorbt/signals/accessors.py]()
3. **Numba core**: Performance-critical functions in [vectorbt/signals/nb.py](), compiled with `@njit`
4. **Pre-built generators**: `SignalFactory`-created generators exported from [vectorbt/signals/generators.py]()

Sources: [vectorbt/signals/accessors.py:218-237](), [vectorbt/signals/__init__.py:6-20](), [vectorbt/signals/nb.py:38-90]()

## Main Components

### SignalsAccessor

The `SignalsAccessor` class extends `GenericAccessor` and provides the main interface for working with signals. It is accessible via the `.vbt.signals` namespace on pandas Series and DataFrames.

**Key characteristics:**
- Requires input arrays to have dtype `np.bool_`
- Does not utilize caching (signals are typically generated on-demand)
- Supports grouping only for methods that accept the `group_by` argument
- Provides both instance methods (operating on existing signals) and class methods (generating new signals)

For details, see [Signal Generation and Processing](#4.1).

Sources: [vectorbt/signals/accessors.py:218-237]()

### Choice Functions

Choice functions are the core building blocks for custom signal generation. They are Numba-compiled functions with the signature:

```python
@njit
def choice_func_nb(from_i: int, to_i: int, col: int, *args) -> np.ndarray:
    # Return array of indices in range [Signal Generation and Processing](#4.1).

Sources: [vectorbt/signals/nb.py:42-90](), [vectorbt/signals/accessors.py:261-301]()

### Signal Generation Functions

**Diagram: Accessor Methods mapped to Numba Functions and choice_func_nb interface**

```mermaid
graph LR
    subgraph "accessors.py — Public API"
        gen["generate()"]
        genBoth["generate_both()"]
        genExits["generate_exits()"]
    end

    subgraph "nb.py — Core Loop"
        generate_nb["generate_nb()"]
        generate_enex_nb["generate_enex_nb()"]
        generate_ex_nb["generate_ex_nb()"]
    end

    subgraph "nb.py — choice_func_nb implementations"
        custom["custom choice_func_nb"]
        rand_choice_nb["rand_choice_nb()"]
        stop_choice_nb["stop_choice_nb()"]
        ohlc_stop_choice_nb["ohlc_stop_choice_nb()"]
    end

    gen --> generate_nb
    genBoth --> generate_enex_nb
    genExits --> generate_ex_nb

    generate_nb -->|"calls per column"| custom
    generate_enex_nb -->|"calls per column"| custom
    generate_ex_nb -->|"calls per entry"| custom
    generate_nb --> rand_choice_nb
    generate_ex_nb --> rand_choice_nb
    generate_ex_nb --> stop_choice_nb
    generate_ex_nb --> ohlc_stop_choice_nb
```

The generation system provides three main patterns:
- **Single signal generation**: `generate()` calls a `choice_func_nb` once per column over the full row range
- **Entry-exit generation**: `generate_both()` alternates between entry and exit `choice_func_nb` calls per column
- **Exit-only generation**: `generate_exits()` calls an exit `choice_func_nb` once per entry signal

For details, see [Signal Generation and Processing](#4.1).

Sources: [vectorbt/signals/accessors.py:260-427](), [vectorbt/signals/nb.py:38-250]()

## Signal Generation Workflow

**Diagram: Signal Generation and Post-Processing Pipeline**

```mermaid
graph TB
    subgraph "Entry Points"
        Custom["Custom choice_func_nb"]
        Random["generate_random() / generate_random_both()"]
        Stop["generate_stop_exits()"]
        OHLC["generate_ohlc_stop_exits()"]
        Factory["SignalFactory-built generators"]
    end

    subgraph "Core nb.py Loop"
        NBLoop["Numba column loop"]
        ChoiceCall["call choice_func_nb(from_i, to_i, col, *args)"]
        SetSignals["set out[idxs, col] = True"]
    end

    Custom --> NBLoop
    Random --> NBLoop
    Stop --> NBLoop
    OHLC --> NBLoop
    Factory --> NBLoop

    NBLoop --> ChoiceCall
    ChoiceCall --> SetSignals

    subgraph "Post-Processing — accessors.py"
        RawBool["Raw np.bool_ 2D array"]
        CleanOp["clean() — clean_enex_nb()"]
        FilterOp["first() — pick first True per partition"]
        RankOp["pos_rank() — pos_rank_nb()"]
        WrapOp["ArrayWrapper.wrap() — returns pd.Series/DataFrame"]
    end

    SetSignals --> RawBool
    RawBool --> CleanOp
    RawBool --> FilterOp
    RawBool --> RankOp
    RawBool --> WrapOp
    CleanOp --> WrapOp
    FilterOp --> WrapOp
    RankOp --> WrapOp
```

Sources: [vectorbt/signals/accessors.py:260-1042](), [vectorbt/signals/nb.py:38-692]()

## Random Signal Generation

Random signal generation is useful for testing, benchmarking, and statistical validation. The system provides multiple approaches:

| Method | Description | Key Parameters |
|--------|-------------|----------------|
| `generate_random()` | Generate n random signals or signals by probability | `n` (count) or `prob` (probability) |
| `generate_random_both()` | Generate random entry-exit pairs | `n`, `entry_prob`, `exit_prob`, `entry_wait`, `exit_wait` |
| `generate_random_exits()` | Generate random exits after entries | `prob`, `wait`, `until_next`, `skip_until_exit` |

**Example pattern:**
```python
# Generate 3 random signals
signals = pd.DataFrame.vbt.signals.generate_random((100, 5), n=3, seed=42)

# Generate entry-exit pairs with 50% entry probability
entries, exits = pd.DataFrame.vbt.signals.generate_random_both(
    (100, 5), entry_prob=0.5, exit_prob=1.0, seed=42
)
```

For details, see [Signal Generation and Processing](#4.1).

Sources: [vectorbt/signals/accessors.py:466-634](), [vectorbt/signals/nb.py:297-549]()

## Stop-based Signal Generation

Stop-based signals automatically generate exits when price hits stop loss or take profit levels.

### Basic Stop Signals

`generate_stop_exits()` generates exits based on a single time series and stop level:

- **Stop loss**: Negative stop value (e.g., `-0.1` for 10% stop loss)
- **Take profit**: Positive stop value (e.g., `0.1` for 10% take profit)
- **Trailing**: Set `trailing=True` to use trailing stop

For details, see [Stop-Based Exit Signals](#4.2).

Sources: [vectorbt/signals/accessors.py:694-787](), [vectorbt/signals/nb.py:554-720]()

### OHLC Stop Signals

`generate_ohlc_stop_exits()` uses OHLC price data for more accurate intraday stop detection:

- Checks high/low prices within each bar
- Can combine stop loss and take profit simultaneously
- Tracks stop price and stop type (via `out_dict`)
- Supports `sl_stop`, `sl_trail`, `tp_stop`, and `reverse` parameters

**Key feature:** When both SL and TP are set, assumes SL triggers before TP (pessimistic assumption due to lack of intraday data).

For details, see [Stop-Based Exit Signals](#4.2).

Sources: [vectorbt/signals/accessors.py:789-1042](), [vectorbt/signals/nb.py:722-1029]()

## Signal Cleaning and Filtering

### Cleaning Entry-Exit Pairs

The `clean()` method ensures valid entry-exit sequences:

```python
# Single array: keep only first signal in each partition
cleaned = signals.vbt.signals.clean()

# Two arrays: ensure alternating entry-exit pattern
clean_entries, clean_exits = entries.vbt.signals.clean(exits)
```

With `entry_first=True` (default), the first signal must be an entry. Set `entry_first=False` to allow exits before first entry.

For details, see [Signal Generation and Processing](#4.1).

Sources: [vectorbt/signals/accessors.py:430-463](), [vectorbt/signals/nb.py:255-291]()

### Wait Parameters

Many generation methods support `wait` parameters to enforce minimum spacing between signals:

- `wait=0`: Signals can occur on the same bar (entry and exit together)
- `wait=1`: Requires at least one bar between signals (default for most methods)
- `entry_wait`, `exit_wait`: Separate wait times for entries and exits

Sources: [vectorbt/signals/nb.py:94-249]()

### Until Next and Skip Until Exit

When generating exits, these parameters control behavior:

- **`until_next=True`** (default): Only generate exits up to the next entry signal
- **`until_next=False`**: Allow exits beyond the next entry (may create ambiguity)
- **`skip_until_exit=True`**: Skip processing entries until an exit occurs (requires `until_next=False`)

Sources: [vectorbt/signals/nb.py:94-154]()

## Range and Partition Analysis

Signals can be converted to `Ranges` record objects for analysis of signal timing and spacing.

**Diagram: Signal Array to Ranges Object pipeline**

```mermaid
graph LR
    BoolArr["np.bool_ array\n(pd.Series/DataFrame)"]

    subgraph "SignalsAccessor — accessors.py"
        map_reduce_between["map_reduce_between()"]
        partition_ranges["partition_ranges()"]
        between_partition_ranges["between_partition_ranges()"]
    end

    BoolArr --> map_reduce_between
    BoolArr --> partition_ranges
    BoolArr --> between_partition_ranges

    subgraph "generic/ranges.py"
        Ranges["Ranges\n(Records subclass)"]
        duration["Ranges.duration"]
        coverage["Ranges.coverage"]
        stats["Ranges.stats()"]
    end

    map_reduce_between --> Ranges
    partition_ranges --> Ranges
    between_partition_ranges --> Ranges
    Ranges --> duration
    Ranges --> coverage
    Ranges --> stats
```

**Range types:**
- **`map_reduce_between()`**: Distance from each signal to the next signal of the same array (or `other` array)
- **`partition_ranges()`**: Continuous sequences of `True` values (partitions)
- **`between_partition_ranges()`**: Gaps between partitions

For details, see [Signal Generation and Processing](#4.1).

Sources: [vectorbt/signals/accessors.py:1046-1188]()

## Signal Ranking

The ranking system assigns numeric ranks to signals based on position or custom logic:

| Method | Description | Output |
|--------|-------------|--------|
| `pos_rank()` | Rank by position within partition | 0, 1, 2, ... within each partition |
| `part_pos_rank()` | Rank partitions by position | 0 for first partition, 1 for second, etc. |
| `rank()` | Custom ranking via `rank_func_nb` | User-defined ranks |

**Key parameters:**
- `reset_by`: Boolean array indicating where to reset ranking
- `after_false`: Ignore first partition if no False value precedes it
- `allow_gaps`: For `pos_rank()`, whether gaps reset the counter

For details, see [Signal Generation and Processing](#4.1).

Sources: [vectorbt/signals/accessors.py:1268-1394](), [vectorbt/signals/nb.py:1162-1220]()

## Pre-built Signal Generators

The `vectorbt.signals` module exports pre-configured signal generators created using `SignalFactory`:

| Generator | Description |
|-----------|-------------|
| `RAND` | Random signals with fixed count |
| `RANDX` | Random exits after entries |
| `RANDNX` | Random entry-exit pairs |
| `RPROB` | Random signals by probability |
| `RPROBX` | Random exits by probability |
| `RPROBCX` | Random entry-exit pairs by probability (chain) |
| `RPROBNX` | Random entry-exit pairs by probability |
| `STX` | Stop exits |
| `STCX` | Stop exits (chain mode) |
| `OHLCSTX` | OHLC stop exits |
| `OHLCSTCX` | OHLC stop exits (chain mode) |

These generators can be used directly or customized via `SignalFactory`. For details on creating custom generators, see [SignalFactory and Generators](#4.3).

Sources: [vectorbt/signals/__init__.py:8-20](), [vectorbt/signals/generators.py]()

## Integration with Portfolio System

Signals are primarily used to drive portfolio backtesting:

1. **Generate entry/exit signals** using any of the methods described above
2. **Pass to Portfolio.from_signals()** to simulate trading based on those signals
3. **Analyze results** using the portfolio's statistics and metrics

The portfolio system handles:
- Order execution at signal points
- Cash and position management
- Slippage and fees
- Stop loss and take profit (can also be integrated directly into signal generation)

For detailed information on portfolio simulation, see page 5.

Sources: [vectorbt/signals/accessors.py:1-192]()

## Statistics and Plotting

`SignalsAccessor` inherits statistics and plotting capabilities from `GenericAccessor`:

**Available statistics:**
- Total signal count and rate
- First/last signal index
- Normalized average index position
- Distance between signals (min, max, mean, std)
- Partition statistics (count, length, distance)
- Overlapping signals (when comparing two signal arrays)

**Usage:**
```python
# Get statistics for a signal column
stats = signals.vbt.signals.stats(column='a')

# Compare with another signal array
stats = signals.vbt.signals.stats(column='a', settings=dict(other=other_signals))

# Get plots
plots = signals.vbt.signals.plots()
```

Statistics can be configured to return timedelta or numeric duration values via the `to_timedelta` setting.

Sources: [vectorbt/signals/accessors.py:65-192]()

## Performance Considerations

### Numba Compilation

All core signal operations are implemented as Numba-compiled functions in [vectorbt/signals/nb.py](). This provides:
- Near-C performance for signal generation loops
- Efficient memory usage (in-place operations where possible)
- Thread-safe parallel execution (when appropriate)

Sources: [vectorbt/signals/nb.py:1-36]()

### Broadcasting

Signal generation methods support broadcasting of parameters:
- Stop values can be per-frame, per-column, per-row, or per-element
- Probability values can vary by position
- Parameters automatically broadcast to match the signal array shape

This enables efficient parameter sweeps without explicit loops.

Sources: [vectorbt/signals/accessors.py:750-787](), [vectorbt/signals/nb.py:566-691]()

### Memory Efficiency

- Boolean arrays use minimal memory (1 bit per element in theory, 1 byte in NumPy)
- Numba functions use pre-allocated temporary arrays (passed via `temp_idx_arr`)
- Range records use structured arrays for efficient storage

Sources: [vectorbt/signals/nb.py:298-411]()

---

# Page: Signal Generation and Processing

# Signal Generation and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_signals.py](tests/test_signals.py)
- [vectorbt/labels/enums.py](vectorbt/labels/enums.py)
- [vectorbt/returns/nb.py](vectorbt/returns/nb.py)
- [vectorbt/signals/accessors.py](vectorbt/signals/accessors.py)
- [vectorbt/signals/dispatch.py](vectorbt/signals/dispatch.py)
- [vectorbt/signals/enums.py](vectorbt/signals/enums.py)
- [vectorbt/signals/nb.py](vectorbt/signals/nb.py)

</details>



This document covers the signal generation and processing system in vectorbt, which provides tools for creating and analyzing boolean signal arrays that represent trading entry and exit points. The system includes methods for deterministic generation, random generation, signal filtering, ranking, and range analysis. The choice function interface is the primary extensibility mechanism for custom signal logic.

Stop-based exit signals (`generate_stop_exits()`, `generate_ohlc_stop_exits()`) are documented in [Stop-Based Exit Signals](#4.2). For portfolio backtesting integration, see [Portfolio Class and Simulation Modes](#5.1). For building custom signal generators, see [Interactive Dashboards](#9.2).

## Overview

The signal system provides the `SignalsAccessor` class accessible via `.vbt.signals` on pandas Series and DataFrame objects. Signals are represented as boolean arrays where `True` indicates a signal at that timestamp. The system operates on 2-dimensional arrays by default, treating each column as an independent signal series.

**Core Design Principles:**

| Principle | Description |
|-----------|-------------|
| Boolean Arrays | Signals are `np.bool_` arrays where `True` = signal, `False` = no signal |
| Column Independence | Each column processes independently unless explicitly grouped |
| Numba Acceleration | Core logic compiled with Numba for performance |
| Choice Functions | User-defined functions control signal placement logic |
| Entry/Exit Pairing | Built-in logic ensures proper signal sequences |

The accessor extends `GenericAccessor` [vectorbt/signals/accessors.py:218-226]() and validates that input arrays are boolean type.

**Sources:** [vectorbt/signals/accessors.py:1-227]()

---

## The Choice Function Interface

The choice function (`choice_func_nb`) is the core extensibility mechanism shared across all generation methods. Every `generate_*` call ultimately calls a Numba-compiled choice function to determine where signals are placed.

**Mandatory Signature:**

```
choice_func_nb(from_i, to_i, col, *args) -> np.ndarray[int64]
```

| Argument | Type | Description |
|----------|------|-------------|
| `from_i` | `int` | Inclusive start of the valid index range |
| `to_i` | `int` | Exclusive end of the valid index range |
| `col` | `int` | Column index (used to select per-column parameters) |
| `*args` | any | Additional arguments forwarded from the accessor method |

**Return value:** A 1-D integer array of indices within `[from_i, to_i)`. Return an empty array slice (`arr[:0]`) to place no signal in this range. Returning out-of-bounds indices raises a `ValueError` inside the compiled loop.

**Rules enforced by the caller:**
- The function **must** be decorated with `@njit` (Numba JIT-compiled). The accessor validates this with `checks.assert_numba_func()` [vectorbt/signals/accessors.py:288]().
- For methods that use `pick_first=True`, only `idxs[0]` is used; the rest of the returned array is ignored.
- Any mutable scratch space (e.g., a pre-allocated index buffer) should be passed through `*args` to avoid repeated allocation inside the compiled loop.

**Built-in choice functions** in `vectorbt/signals/nb.py`:

| Function | Used by | Description |
|----------|---------|-------------|
| `rand_choice_nb` | `generate_random()` (n mode) | Randomly select `n` indices without replacement |
| `rand_by_prob_choice_nb` | `generate_random()` (prob mode) | Select indices with per-element probability |
| `stop_choice_nb` | `generate_stop_exits()` | Return index where price crosses stop level |
| `ohlc_stop_choice_nb` | `generate_ohlc_stop_exits()` | OHLC-aware stop detection with hit-price recording |
| `first_choice_nb` | `generate_stop_enex_nb` internally | Return index of first `True` in a pre-existing array |

[vectorbt/signals/nb.py:298-304](), [vectorbt/signals/nb.py:323-343](), [vectorbt/signals/nb.py:565-636](), [vectorbt/signals/nb.py:554-562]()

**Sources:** [vectorbt/signals/accessors.py:288-301](), [vectorbt/signals/nb.py:41-90]()

---

## Signal Generation Architecture

**Accessor → Numba function call chain (vectorbt/signals/accessors.py → vectorbt/signals/nb.py)**

```mermaid
graph TB
    subgraph "SignalsAccessor (accessors.py)"
        generate["generate()"]
        generate_both["generate_both()"]
        generate_exits["generate_exits()"]
        generate_random["generate_random()"]
        generate_random_both["generate_random_both()"]
        generate_random_exits["generate_random_exits()"]
        generate_stop_exits["generate_stop_exits() — see §4.2"]
        generate_ohlc_stop_exits["generate_ohlc_stop_exits() — see §4.2"]
    end

    subgraph "Loop kernels (signals/nb.py)"
        generate_nb["generate_nb()"]
        generate_ex_nb["generate_ex_nb()"]
        generate_enex_nb["generate_enex_nb()"]
    end

    subgraph "Choice functions (signals/nb.py)"
        user_cfnb["user choice_func_nb"]
        rand_choice_nb["rand_choice_nb"]
        rand_by_prob_choice_nb["rand_by_prob_choice_nb"]
        stop_choice_nb["stop_choice_nb"]
        ohlc_stop_choice_nb["ohlc_stop_choice_nb"]
    end

    generate --> generate_nb
    generate_both --> generate_enex_nb
    generate_exits --> generate_ex_nb
    generate_random --> generate_nb
    generate_random_both --> generate_enex_nb
    generate_random_exits --> generate_ex_nb
    generate_stop_exits --> generate_ex_nb
    generate_ohlc_stop_exits --> generate_ex_nb

    generate_nb --> user_cfnb
    generate_nb --> rand_choice_nb
    generate_nb --> rand_by_prob_choice_nb
    generate_ex_nb --> user_cfnb
    generate_ex_nb --> rand_choice_nb
    generate_ex_nb --> rand_by_prob_choice_nb
    generate_ex_nb --> stop_choice_nb
    generate_ex_nb --> ohlc_stop_choice_nb
    generate_enex_nb --> user_cfnb
    generate_enex_nb --> rand_by_prob_choice_nb
```

**Sources:** [vectorbt/signals/accessors.py:260-1042](), [vectorbt/signals/nb.py:38-250]()

---

## Basic Signal Generation

### The generate() Method

Creates signals using a user-defined choice function. This is the lowest-level generation primitive; all other `generate_*` methods ultimately call `generate_nb()` or `generate_ex_nb()` with a specific choice function.

[vectorbt/signals/accessors.py:260-301]()

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `shape` | tuple | Target shape (rows, cols) of output array |
| `choice_func_nb` | callable | Numba-compiled choice function (see §"The Choice Function Interface") |
| `*args` | tuple | Forwarded as additional arguments to `choice_func_nb` |
| `pick_first` | bool | If `True`, only the first returned index is used |
| `**kwargs` | dict | Passed to the pandas constructor (`index`, `columns`, etc.) |

`generate_nb()` in `vectorbt/signals/nb.py` iterates each column, calls `choice_func_nb(0, shape[0], col, *args)` once, and sets `out[idxs, col] = True` [vectorbt/signals/nb.py:41-90]().

**Sources:** [vectorbt/signals/accessors.py:260-301](), [vectorbt/signals/nb.py:41-90]()

---

### The generate_both() Method

Generates entry and exit signals in alternating sequence, ensuring proper pairing.

[vectorbt/signals/accessors.py:303-386]()

**Key Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `entry_choice_func_nb` | callable | required | Function to generate entry signals |
| `entry_args` | tuple | () | Arguments for entry function |
| `exit_choice_func_nb` | callable | required | Function to generate exit signals |
| `exit_args` | tuple | () | Arguments for exit function |
| `entry_wait` | int | 1 | Ticks to wait before next entry after exit |
| `exit_wait` | int | 1 | Ticks to wait before exit after entry |
| `entry_pick_first` | bool | True | Only pick first entry from choices |
| `exit_pick_first` | bool | True | Only pick first exit from choices |

The method ensures entries and exits alternate by tracking the last signal type and waiting the specified number of ticks. The underlying `generate_enex_nb()` implements a state machine that alternates between entry and exit generation [vectorbt/signals/nb.py:157-249]().

**Wait Parameter Behavior:**
- `wait=0`: Entry and exit can occur at the same bar (order depends on which is generated first)
- `wait=1`: Minimum one bar between entry and exit (default, most common)
- `wait>1`: Forces multiple bars of spacing

**Sources:** [vectorbt/signals/accessors.py:303-386](), [vectorbt/signals/nb.py:157-249]()

---

### The generate_exits() Method

Generates exit signals after each entry signal in an existing entries array. The choice function is called once per entry signal, with `from_i` and `to_i` defining the valid placement window.

[vectorbt/signals/accessors.py:388-426]()

**Key Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `exit_choice_func_nb` | callable | required | Numba choice function; called once per entry |
| `*args` | tuple | () | Forwarded to choice function |
| `wait` | int | 1 | Ticks to wait after entry before first valid exit index |
| `until_next` | bool | `True` | If `True`, `to_i` is capped at the next entry index |
| `skip_until_exit` | bool | `False` | When `until_next=False`, skip processing entries that fall before the previous exit |
| `pick_first` | bool | `False` | Only use `idxs[0]` from the choice function |

`until_next` / `skip_until_exit` interaction (implemented in `generate_ex_nb` [vectorbt/signals/nb.py:94-154]()):

| `until_next` | `skip_until_exit` | Behavior |
|---|---|---|
| `True` | any | Exit window closes at next entry (default) |
| `False` | `False` | Exit window extends to end of series; all entries processed |
| `False` | `True` | Exit window extends to end; entries before previous exit are skipped |

**Sources:** [vectorbt/signals/accessors.py:388-426](), [vectorbt/signals/nb.py:94-154]()

---

## Random Signal Generation

### Generate Random Signals with Count

The `generate_random()` method with the `n` parameter generates exactly `n` random signals per column.

[vectorbt/signals/accessors.py:466-533]()

**Example Usage:**
```python
# Generate 3 random signals in a Series of length 10
signals = pd.Series.vbt.signals.generate_random(10, n=3, seed=42)

# Generate different counts per column
signals = pd.DataFrame.vbt.signals.generate_random(
    (100, 3), 
    n=[5, 10, 15],  # 5 signals in col 0, 10 in col 1, 15 in col 2
    seed=42
)
```

Uses `generate_rand_nb()` which calls `rand_choice_nb()` to randomly select `n` indices without replacement [vectorbt/signals/nb.py:297-320]().

**Sources:** [vectorbt/signals/accessors.py:466-533](), [vectorbt/signals/nb.py:297-320]()

---

### Generate Random Signals with Probability

The `generate_random()` method with the `prob` parameter generates signals where each bar has a given probability of being selected.

[vectorbt/signals/accessors.py:466-533]()

**Example Usage:**
```python
# Each bar has 30% probability of signal
signals = pd.Series.vbt.signals.generate_random(100, prob=0.3, seed=42)

# Different probability per column
signals = pd.DataFrame.vbt.signals.generate_random(
    (100, 3),
    prob=[0.2, 0.5, 0.8],
    seed=42
)

# Different probability per element (2D array)
prob_array = np.random.uniform(0.1, 0.9, size=(100, 3))
signals = pd.DataFrame.vbt.signals.generate_random((100, 3), prob=prob_array, seed=42)
```

Uses `generate_rand_by_prob_nb()` which calls `rand_by_prob_choice_nb()` to evaluate probability at each bar [vectorbt/signals/nb.py:323-364]().

**Sources:** [vectorbt/signals/accessors.py:466-533](), [vectorbt/signals/nb.py:323-364]()

---

### Random Entry/Exit Pairs

```mermaid
graph LR
    subgraph Methods["Random Entry/Exit Methods"]
        random_both["generate_random_both()<br/>n or prob parameters"]
        random_exits["generate_random_exits()<br/>prob parameter"]
    end
    
    subgraph WithCount["With Count (n)"]
        rand_enex_nb["generate_rand_enex_nb()<br/>Uniform distribution logic"]
        rand_ex_nb["generate_rand_ex_nb()<br/>One exit per entry"]
    end
    
    subgraph WithProb["With Probability"]
        rand_enex_prob["generate_rand_enex_by_prob_nb()<br/>Entry/exit probabilities"]
        rand_ex_prob["generate_rand_ex_by_prob_nb()<br/>Exit probability"]
    end
    
    random_both -->|"n set"| rand_enex_nb
    random_both -->|"probs set"| rand_enex_prob
    random_exits -->|"prob=None"| rand_ex_nb
    random_exits -->|"prob set"| rand_ex_prob
```

**generate_random_both() Method:**

[vectorbt/signals/accessors.py:537-634]()

Generates random entry and exit pairs with two modes:

**Count Mode (`n` parameter):**
- Generates exactly `n` entry/exit pairs per column
- Uses sophisticated algorithm to maintain uniform-like distribution [vectorbt/signals/nb.py:415-512]()
- Respects `entry_wait` and `exit_wait` constraints
- Algorithm handles spacing constraints by:
  1. Calculating minimum required range for `n` pairs
  2. Allocating free space uniformly across the series
  3. Randomly placing entries within allocated ranges
  4. Randomly placing exits between consecutive entries

**Probability Mode (`entry_prob` and `exit_prob`):**
- Each bar evaluated independently for entry/exit probability
- Entries and exits alternate based on state machine
- More flexible but count per column varies

**generate_random_exits() Method:**

[vectorbt/signals/accessors.py:636-692]()

Generates random exits after existing entries:

**Without Probability:**
- Exactly one exit per entry
- Exit randomly placed in valid range after entry
- Uses `generate_rand_ex_nb()` [vectorbt/signals/nb.py:369-387]()

**With Probability:**
- Each bar after entry evaluated with given probability
- First bar passing probability test becomes exit
- Uses `generate_rand_ex_by_prob_nb()` [vectorbt/signals/nb.py:390-412]()

**Sources:** [vectorbt/signals/accessors.py:537-692](), [vectorbt/signals/nb.py:369-512]()

---

## Stop-Based Exit Signals

> **Note:** This section provides a brief overview. Full documentation is in [Stop-Based Exit Signals](#4.2).

### Basic Stop Exits

The `generate_stop_exits()` method generates exit signals when a time series crosses a stop threshold.

[vectorbt/signals/accessors.py:694-787]()

**Core Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `ts` | array_like | Time series to monitor (typically price) |
| `stop` | float/array | Stop threshold as percentage (negative for stop loss, positive for take profit) |
| `trailing` | bool/array | Whether stop follows price (trailing stop) |
| `entry_wait` | int | Ticks to wait before first exit check |
| `exit_wait` | int | Ticks between entry and exit |
| `until_next` | bool | Whether to constrain exits to before next entry |
| `skip_until_exit` | bool | Whether to skip intermediate entries |
| `pick_first` | bool | Whether to exit at first stop hit |
| `chain` | bool | If True, returns cleaned entry/exit pairs |

**Stop Logic:**

For non-trailing stops:
```
stop_price = entry_price * (1 + stop)
```

For trailing stops:
- Stop loss (stop < 0): `stop_price = highest_price * (1 + stop)`
- Take profit (stop > 0): `stop_price = lowest_price * (1 + stop)`

The `stop_choice_nb()` function implements the detection logic [vectorbt/signals/nb.py:565-636]():
- Tracks entry price
- For trailing: tracks highest high / lowest low since entry
- Checks if current price crosses stop threshold
- Returns indices where stop is hit

**Chain Mode:**
When `chain=True`, the method uses `generate_stop_enex_nb()` which removes entries that occur between an entry and its exit, ensuring clean entry/exit pairing [vectorbt/signals/nb.py:694-719]().

**Sources:** [vectorbt/signals/accessors.py:694-787](), [vectorbt/signals/nb.py:565-719]()

---

### OHLC-Aware Stop Exits

```mermaid
graph TB
    subgraph EntryBar["Entry Bar (i)"]
        entry_open["open[i]<br/>Entry Price"]
        entry_high["high[i]"]
        entry_low["low[i]"]
        entry_close["close[i]"]
    end
    
    subgraph StopCalc["Stop Calculation"]
        sl_stop["SL Stop<br/>entry * (1 - sl_stop)"]
        tp_stop["TP Stop<br/>entry * (1 + tp_stop)"]
        trailing["Trailing Logic<br/>Max/Min tracking"]
    end
    
    subgraph ExitBar["Exit Bar (j >= i)"]
        check_high["Check high[j]<br/>vs TP stop"]
        check_low["Check low[j]<br/>vs SL stop"]
        priority["SL Priority<br/>Pessimistic assumption"]
    end
    
    subgraph Output["Output"]
        exit_signal["Exit Signal<br/>exits[j] = True"]
        stop_price_out["stop_price_out[j]<br/>Actual stop price"]
        stop_type_out["stop_type_out[j]<br/>StopLoss/TakeProfit/TrailStop"]
    end
    
    entry_open --> sl_stop
    entry_open --> tp_stop
    sl_stop --> check_low
    tp_stop --> check_high
    check_low --> priority
    check_high --> priority
    trailing --> check_low
    trailing --> check_high
    priority --> exit_signal
    priority --> stop_price_out
    priority --> stop_type_out
```

**OHLC Stop Exit Logic:** The system calculates both stop loss and take profit levels, then checks each bar's high/low to determine if either was hit. When both are hit in the same bar, stop loss is assumed to trigger first (pessimistic assumption).

The `generate_ohlc_stop_exits()` method provides intra-bar stop detection using OHLC data.

[vectorbt/signals/accessors.py:789-1042]()

**Key Differences from Basic Stops:**

| Feature | Basic Stop | OHLC Stop |
|---------|------------|-----------|
| Price Data | Single series | Open, High, Low, Close |
| Intra-bar | No | Yes, uses high/low |
| Stop Types | Single stop | SL + TP simultaneously |
| Hit Price | Not tracked | Recorded in `stop_price_out` |
| Stop Type | Not tracked | Recorded in `stop_type_out` (StopLoss=0, TrailStop=1, TakeProfit=2) |

**Core Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `open` | array_like | Entry price (can be previous close) |
| `high` | array_like | High price per bar (can be None) |
| `low` | array_like | Low price per bar (can be None) |
| `close` | array_like | Close price per bar (can be None) |
| `sl_stop` | float/array | Stop loss threshold (0 to 1) |
| `sl_trail` | bool/array | Whether SL is trailing |
| `tp_stop` | float/array | Take profit threshold (0 to 1) |
| `reverse` | bool/array | Reverse logic (for short positions) |
| `is_open_safe` | bool | Whether open price comes at/before bar open |
| `out_dict` | dict | Dictionary to store stop_price and stop_type arrays |

**OHLC Stop Logic:**

The `ohlc_stop_choice_nb()` function [vectorbt/signals/nb.py:722-871]() implements:

1. **Stop Price Calculation:**
   - Non-trailing SL: `entry_price * (1 - sl_stop)`
   - Trailing SL: `max_price * (1 - sl_stop)` (tracks highest high)
   - TP: `entry_price * (1 + tp_stop)`

2. **Intra-bar Detection:**
   - If `is_open_safe=True` and `wait=0`: Can use high/low at entry bar
   - Otherwise: Only use close at entry bar (can't assume entry happens before high/low)
   - For subsequent bars: Check if `low <= sl_stop_price` or `high >= tp_stop_price`

3. **Priority Logic:**
   - When both SL and TP hit in same bar, SL triggers first (pessimistic)
   - Rationale: Without tick data, assume worst-case scenario

4. **Output Tracking:**
   - `stop_price_out`: Records actual price where stop was hit
   - `stop_type_out`: Records which stop type (0=StopLoss, 1=TrailStop, 2=TakeProfit)

**Usage with `out_dict`:**
```python
out_dict = {}  # Will be populated with stop_price and stop_type
exits = entries.vbt.signals.generate_ohlc_stop_exits(
    open, high, low, close,
    sl_stop=0.1,
    sl_trail=True,
    tp_stop=0.2,
    out_dict=out_dict
)
# Access results:
# out_dict['stop_price'] - DataFrame with stop prices
# out_dict['stop_type'] - DataFrame with stop types (use StopType enum)
```

**Sources:** [vectorbt/signals/accessors.py:789-1042](), [vectorbt/signals/nb.py:722-1029]()

---

## Signal Filtering and Cleaning

### The clean() Method

Cleans signals to ensure proper entry/exit pairing by keeping only the first signal in each partition.

[vectorbt/signals/accessors.py:430-462]()

**Two Modes:**

**Single Array Mode:**
- Calls `first()` method to keep only first signal in each consecutive partition
- Equivalent to: `signals.vbt.signals.first()`

**Two Array Mode (Entries and Exits):**
- Ensures alternating entry → exit → entry → exit sequence
- Removes signals where both entry and exit occur at same bar
- Uses `clean_enex_nb()` [vectorbt/signals/nb.py:255-291]()

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `*args` | arrays | required | One array (signals) or two arrays (entries, exits) |
| `entry_first` | bool | True | Whether entry must come before first exit |
| `broadcast_kwargs` | dict | None | Broadcasting parameters for two-array mode |

**Cleaning Logic (Two-Array Mode):**

The `clean_enex_1d_nb()` function [vectorbt/signals/nb.py:255-278]() implements a state machine:

```
State -1: Initial (no signals seen)
State 0:  Last signal was exit
State 1:  Last signal was entry

Transitions:
- Entry signal: -1 or 0 → 1 (keep entry)
- Exit signal: 1 → 0 (keep exit)
- Entry signal in state 1: ignore (skip)
- Exit signal in state 0: ignore (skip)
- Both signals at same bar: ignore both
```

If `entry_first=False`, exit can be the first signal (useful for analyzing existing positions).

**Sources:** [vectorbt/signals/accessors.py:430-462](), [vectorbt/signals/nb.py:255-291]()

---

## Signal Ranking and Analysis

### Ranking Methods

**Accessor ranking methods and their underlying Numba functions (signals/nb.py)**

```mermaid
graph TB
    subgraph "SignalsAccessor (accessors.py)"
        rank["rank()"]
        pos_rank["pos_rank()"]
        part_rank["part_rank()"]
    end

    subgraph "signals/nb.py"
        rank_nb["rank_nb()"]
        sig_pos_rank_nb["sig_pos_rank_nb()"]
        part_pos_rank_nb["part_pos_rank_nb()"]
        user_rank_func_nb["user rank_func_nb"]
    end

    subgraph "Output"
        int_array["Integer array\n-1 = no rank, >=0 = rank value"]
    end

    rank --> rank_nb
    pos_rank --> rank_nb
    part_rank --> rank_nb

    rank_nb --> user_rank_func_nb
    rank_nb --> sig_pos_rank_nb
    rank_nb --> part_pos_rank_nb

    sig_pos_rank_nb --> int_array
    part_pos_rank_nb --> int_array
    user_rank_func_nb --> int_array
```

**rank() Method:**

[vectorbt/signals/accessors.py:1173-1213]()

Generic ranking using a user-supplied rank function. The rank function is called once per `True` signal in the array, with context about the current partition.

**Rank Function Signature:**

| Argument | Description |
|----------|-------------|
| `i` | Row index of the current signal |
| `col` | Column index |
| `reset_i` | Row index of the last reset signal (`-1` if none) |
| `prev_part_end_i` | Row index where the previous partition ended |
| `part_start_i` | Row index where the current partition started |
| `*args` | Additional arguments forwarded from `rank()` |

Return an `int >= 0` to assign a rank; return `-1` to leave the signal unranked.

The underlying `rank_nb()` [vectorbt/signals/nb.py:1161-1196]() calls the rank function for each `True` signal and tracks partition boundaries.

**pos_rank() Method:**

[vectorbt/signals/accessors.py:1215-1262]()

Ranks each signal by its position within its partition (consecutive True values).

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|-------------|
| `reset_by` | array_like | None | Boolean array that resets ranking when True |
| `after_false` | bool | True | Ignore first partition if no False before it |
| `allow_gaps` | bool | True | Whether gaps (False values) within partition reset position |

Uses `sig_pos_rank_nb()` [vectorbt/signals/nb.py:1199-1208]() which increments a counter for each signal in a partition.

**part_rank() Method:**

[vectorbt/signals/accessors.py:1264-1298]()

Ranks partitions (groups of consecutive True values) by their order of appearance.

Uses `part_pos_rank_nb()` [vectorbt/signals/nb.py:1211-1219]() which increments partition counter at the start of each new partition.

**Example:**
```python
signals = pd.Series([True, True, False, True, False, True, True, True])

# Position within partition (0-indexed)
signals.vbt.signals.pos_rank()
# [0, 1, -1, 0, -1, 0, 1, 2]

# Partition number (0-indexed)
signals.vbt.signals.part_rank()
# [0, 0, -1, 1, -1, 2, 2, 2]
```

**Sources:** [vectorbt/signals/accessors.py:1173-1298](), [vectorbt/signals/nb.py:1161-1219]()

---

### Range Analysis

The system provides methods to analyze ranges between signals or partitions of signals.

**Range and map-reduce methods on `SignalsAccessor`:**

```mermaid
graph LR
    subgraph "SignalsAccessor methods"
        between_ranges["between_ranges()"]
        partition_ranges["partition_ranges()"]
        between_partition_ranges["between_partition_ranges()"]
        map_reduce_between["map_reduce_between()"]
    end

    subgraph "signals/nb.py kernels"
        between_ranges_nb["between_ranges_nb()"]
        between_two_ranges_nb["between_two_ranges_nb()"]
        partition_ranges_nb["partition_ranges_nb()"]
        between_partition_ranges_nb["between_partition_ranges_nb()"]
    end

    subgraph "Output types"
        Ranges["Ranges (generic/ranges.py)"]
        scalar["scalar / Series (reduced value)"]
    end

    between_ranges --> between_ranges_nb
    between_ranges --> between_two_ranges_nb
    partition_ranges --> partition_ranges_nb
    between_partition_ranges --> between_partition_ranges_nb
    map_reduce_between --> scalar

    between_ranges_nb --> Ranges
    between_two_ranges_nb --> Ranges
    partition_ranges_nb --> Ranges
    between_partition_ranges_nb --> Ranges
```

**between_ranges() Method:**

[vectorbt/signals/accessors.py:1046-1137]()

Creates `Ranges` objects representing periods between signals.

**One Array Mode:**
- Creates ranges between consecutive signals in the same array
- Range starts at signal `i` and ends at signal `i+1`
- Uses `between_ranges_nb()` [vectorbt/signals/nb.py:1035-1053]()

**Two Array Mode (pass a second signal array):**
- Creates ranges from signals in first array to signals in second array
- `from_other=False`: Range from each signal in `self` to the next signal in `other`
- `from_other=True`: Range from each signal in `other` back to the previous signal in `self`
- Uses `between_two_ranges_nb()` [vectorbt/signals/nb.py:1056-1095]()

**partition_ranges() Method:**

[vectorbt/signals/accessors.py:1139-1156]()

Creates a range record for each contiguous group (partition) of `True` values.
- Range starts at first `True` and ends at last `True` in the partition
- Uses `partition_ranges_nb()` [vectorbt/signals/nb.py:1098-1130]()

**between_partition_ranges() Method:**

[vectorbt/signals/accessors.py:1158-1170]()

Creates ranges representing the gaps between consecutive partitions.
- Range starts at the end of one partition and ends at the start of the next
- Uses `between_partition_ranges_nb()` [vectorbt/signals/nb.py:1133-1156]()

**map_reduce_between() Method:**

Applies a map function to each between-signal range and reduces the results per column. This avoids materializing a full `Ranges` object when only a scalar aggregate is needed.

The map function receives the values of a secondary time series (e.g., price) over the range and returns a single value. The reduce function aggregates those values across all ranges in a column. Both must be `@njit` compiled.

**Ranges Output:**

`between_ranges()`, `partition_ranges()`, and `between_partition_ranges()` return a `Ranges` object (`vectorbt/generic/ranges.py`) containing:
- Structured NumPy record array with fields: `id`, `col`, `start_idx`, `end_idx`, `status`
- Methods for per-column analysis: `duration()`, `count()`, and stat reductions
- Integration with `ArrayWrapper` for pandas-compatible output

**Sources:** [vectorbt/signals/accessors.py:1046-1170](), [vectorbt/signals/nb.py:1035-1156]()

---

## Utility Methods

### Signal Counting and Selection

| Method | Returns | Description |
|--------|---------|-------------|
| `first()` | Series/DataFrame | Keep only first signal in each partition |
| `nst()` | Series/DataFrame | Get n-th signal (0-indexed, can be negative) |
| `total()` | int/Series | Count total True signals |
| `rate()` | float/Series | Percentage of True signals |

[vectorbt/signals/accessors.py:1300-1393]()

**first() Method:**
- Uses `generic_nb.first_1d_nb()` to find first True in each partition
- Useful for cleaning overlapping signals

**nst() Method:**
- Uses `nth_index_nb()` [vectorbt/signals/nb.py:1248-1254]() to find n-th signal
- Negative indices count from end
- Returns -1 if signal doesn't exist

**Sources:** [vectorbt/signals/accessors.py:1300-1393](), [vectorbt/signals/nb.py:1225-1254]()

---

### Index Analysis

| Method | Returns | Description |
|--------|---------|-------------|
| `first_index()` | index | Index of first True signal |
| `last_index()` | index | Index of last True signal |
| `norm_avg_index()` | float | Mean index normalized to [-1, 1] |

[vectorbt/signals/accessors.py:1395-1439]()

The `norm_avg_index()` method uses `norm_avg_index_nb()` [vectorbt/signals/nb.py:1257-1270]() to compute:
```
normalized_index = (mean_index - 0) / (n_rows - 1 - 0) * (1 - (-1)) + (-1)
```

This maps the mean signal index to a normalized range where:
- -1 indicates signals concentrated at start
- 0 indicates signals evenly distributed
- +1 indicates signals concentrated at end

**Sources:** [vectorbt/signals/accessors.py:1395-1439](), [vectorbt/signals/nb.py:1257-1270]()

---

## Statistics and Visualization

### Statistics

The `stats()` method generates comprehensive statistics about signals.

[vectorbt/signals/accessors.py:65-185]()

**Generated Metrics:**

| Metric | Description |
|--------|-------------|
| Total | Count of True signals |
| Rate [%] | Percentage of True signals |
| First Index | Timestamp of first signal |
| Last Index | Timestamp of last signal |
| Norm Avg Index | Normalized mean index [-1, 1] |
| Distance: Min/Max/Mean/Std | Time between consecutive signals |
| Total Partitions | Count of signal groups |
| Partition Rate [%] | Percentage of bars in partitions |
| Partition Length: Min/Max/Mean/Std | Duration of signal groups |
| Partition Distance: Min/Max/Mean/Std | Time between signal groups |

When `other` signal array is provided, additional metrics compare the two arrays:
- Total Overlapping: Count of bars where both have signals
- Overlapping Rate [%]: Percentage of overlap
- Distance -> Other: Min/Max/Mean/Std time from signals in first array to signals in second

**Settings:**
- `to_timedelta`: If True (default), durations returned as timedelta; if False, as integers
- `other`: Optional second signal array for comparison

**Sources:** [vectorbt/signals/accessors.py:1441-1832]()

---

### Plotting

Signals inherit plotting capabilities from `GenericAccessor` and add signal-specific visualizations.

**Inherited Plots:**
- Line plots with signals overlaid as markers
- Heatmaps for multi-column signal matrices
- Histograms of signal frequencies

**Signal-Specific Plots:**
- Entry/exit markers on price charts
- Partition highlighting
- Range visualization

The plotting system integrates with `vectorbt.generic.plotting` module and supports:
- Custom trace names and colors
- Interactive Plotly charts
- Multiple subplots for complex visualizations

[vectorbt/signals/accessors.py:186-192]()

**Sources:** [vectorbt/signals/accessors.py:186-192](), [vectorbt/generic/plotting.py]()

---

## Integration with Portfolio System

Signal arrays serve as inputs to portfolio backtesting through `Portfolio.from_signals()`.

**Workflow:**
```mermaid
graph LR
    subgraph SignalGeneration["Signal Generation"]
        indicators["Indicators<br/>MA, RSI, etc."]
        comparison["Comparison<br/>.crossed_above()"]
        custom["Custom Logic<br/>generate()"]
    end
    
    subgraph Signals["Signal Arrays"]
        entries["Entries<br/>Boolean array"]
        exits["Exits<br/>Boolean array"]
        clean_signals["clean()<br/>Optional"]
    end
    
    subgraph Portfolio["Portfolio Backtesting"]
        from_signals["Portfolio.from_signals()<br/>entries, exits"]
        simulation["Order Execution<br/>Position tracking"]
        results["Results<br/>Orders, Trades, Metrics"]
    end
    
    indicators --> comparison
    comparison --> entries
    comparison --> exits
    custom --> entries
    entries --> clean_signals
    exits --> clean_signals
    clean_signals --> from_signals
    from_signals --> simulation
    simulation --> results
```

**Key Considerations:**

1. **Signal Cleaning:**
   - Use `clean()` to ensure alternating entry/exit pattern
   - Portfolio system expects first entry, then exit, alternating

2. **Signal Timing:**
   - Signals indicate when to place orders
   - Actual execution depends on portfolio settings (e.g., `open` vs `close` price)

3. **Multiple Exits:**
   - Can combine multiple exit types (e.g., stop loss + time-based)
   - Use logical OR: `exits = stop_exits | time_exits`

4. **Broadcasting:**
   - Signals broadcast with price data to common shape
   - Multi-column signals allow testing parameter grids

For detailed information on using signals in backtesting, see [Portfolio Class and Simulation Modes](#5.1).

**Sources:** [vectorbt/signals/accessors.py:1-1832]()

---

## Performance Considerations

The signal system is optimized for performance through several mechanisms:

**Numba Compilation:**
- All core logic compiled with `@njit` decorator
- Eliminates Python interpreter overhead
- Achieves near-C performance for loops

**Memory Efficiency:**
- Boolean arrays use minimal memory (1 bit per element in principle, 1 byte in practice)
- In-place operations where possible
- Temporary arrays reused across iterations

**Broadcasting:**
- Flexible indexing with `flex_select_auto_nb()` allows parameters to broadcast efficiently
- Avoids materializing full parameter grids when not needed

**Best Practices:**

1. **Reuse Choice Functions:**
   ```python
   # Define once, use many times
   @njit
   def my_choice_nb(from_i, to_i, col):
       return np.array([from_i])
   
   signals1 = pd.DataFrame.vbt.signals.generate(shape, my_choice_nb)
   signals2 = pd.DataFrame.vbt.signals.generate(shape2, my_choice_nb)
   ```

2. **Minimize Python Callbacks:**
   - Keep choice functions pure Numba
   - Avoid calling back to Python objects

3. **Seed Random Generation:**
   - Always specify `seed` for reproducible results
   - Unseeded randomness is non-deterministic

4. **Use Appropriate Wait Parameters:**
   - Larger `wait` values reduce computation
   - Default `wait=1` is usually sufficient

For advanced performance optimization, see [Performance Optimization Techniques](#9.5).

**Sources:** [vectorbt/signals/nb.py:1-1271](), [vectorbt/base/reshape_fns.py]()

---

# Page: Stop-Based Exit Signals

# Stop-Based Exit Signals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/MACDVolume.ipynb](examples/MACDVolume.ipynb)
- [examples/PortingBTStrategy.ipynb](examples/PortingBTStrategy.ipynb)
- [examples/StopSignals.ipynb](examples/StopSignals.ipynb)
- [examples/WalkForwardOptimization.ipynb](examples/WalkForwardOptimization.ipynb)
- [tests/test_signals.py](tests/test_signals.py)
- [vectorbt/returns/nb.py](vectorbt/returns/nb.py)
- [vectorbt/signals/accessors.py](vectorbt/signals/accessors.py)
- [vectorbt/signals/nb.py](vectorbt/signals/nb.py)

</details>





## Purpose and Scope

This document covers the stop-based exit signal generation system in vectorbt, which automatically generates exit signals when price hits predefined stop loss or take profit levels. This system is primarily used for signal analysis and strategy evaluation. For stop logic during portfolio backtesting, see [Portfolio Simulation](#5).

The stop system provides two main approaches:
- **Simple stops**: Based on a single time series (close price, etc.)
- **OHLC stops**: Uses full bar data (open, high, low, close) for intra-bar accuracy

Both support fixed and trailing stops, with extensive parameter control for timing, chaining, and signal filtering.

## System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        GenStopExits["generate_stop_exits()<br/>SignalsAccessor method"]
        GenOHLCStopExits["generate_ohlc_stop_exits()<br/>SignalsAccessor method"]
    end
    
    subgraph "Parameter Handling"
        Broadcast["reshape_fns.broadcast()<br/>Align shapes"]
        ValidateParams["Parameter validation<br/>stop, trailing, wait"]
    end
    
    subgraph "Numba Core Functions"
        StopChoiceNB["stop_choice_nb()<br/>Simple stop logic"]
        OHLCStopChoiceNB["ohlc_stop_choice_nb()<br/>OHLC-aware logic"]
        GenStopExNB["generate_ex_nb()<br/>Exit generation"]
        GenStopEnexNB["generate_enex_nb()<br/>Entry+Exit chain"]
        GenOHLCStopExNB["generate_ohlc_ex_nb()<br/>OHLC exit generation"]
        GenOHLCStopEnexNB["generate_ohlc_enex_nb()<br/>OHLC entry+exit chain"]
    end
    
    subgraph "Exit Signal Output"
        Exits["Boolean exit signals<br/>pd.Series/DataFrame"]
        ChainOutput["Tuple: (entries, exits)<br/>Cleaned signals"]
        StopPrice["stop_price array<br/>Hit prices"]
        StopType["stop_type array<br/>StopType enum"]
    end
    
    GenStopExits --> Broadcast
    GenOHLCStopExits --> Broadcast
    
    Broadcast --> ValidateParams
    ValidateParams --> StopChoiceNB
    ValidateParams --> OHLCStopChoiceNB
    
    StopChoiceNB --> GenStopExNB
    StopChoiceNB --> GenStopEnexNB
    OHLCStopChoiceNB --> GenOHLCStopExNB
    OHLCStopChoiceNB --> GenOHLCStopEnexNB
    
    GenStopExNB --> Exits
    GenStopEnexNB --> ChainOutput
    GenOHLCStopExNB --> Exits
    GenOHLCStopEnexNB --> ChainOutput
    
    GenOHLCStopExNB --> StopPrice
    GenOHLCStopExNB --> StopType
    GenOHLCStopEnexNB --> StopPrice
    GenOHLCStopEnexNB --> StopType
```

**Sources:** [vectorbt/signals/accessors.py:694-1042](), [vectorbt/signals/nb.py:566-1029]()

## Core Stop Types

The system supports four fundamental stop configurations:

| Stop Type | Parameter | Direction | Trailing | Description |
|-----------|-----------|-----------|----------|-------------|
| **Stop Loss** | `stop < 0` or `sl_stop > 0` | Downward | Optional | Exit when price drops by percentage |
| **Take Profit** | `stop > 0` or `tp_stop > 0` | Upward | No | Exit when price rises by percentage |
| **Trailing Stop Loss** | `stop < 0, trailing=True` or `sl_trail=True` | Downward | Yes | Stop follows highest price achieved |
| **Trailing Take Profit** | `stop > 0, trailing=True` | Upward | Yes | Stop follows lowest price achieved |

**Stop Value Interpretation:**
- `stop=-0.1` or `sl_stop=0.1`: Exit if price drops 10% from entry
- `stop=0.2` or `tp_stop=0.2`: Exit if price rises 20% from entry
- Trailing stops update the stop level as price moves favorably

**Sources:** [vectorbt/signals/nb.py:566-637](), [vectorbt/signals/nb.py:723-871]()

## Simple Time Series Stops

### Method: `generate_stop_exits()`

The `generate_stop_exits()` method generates exit signals based on a single time series (typically close price) hitting stop levels.

```mermaid
graph LR
    subgraph "Input"
        Entries["entries: pd.Series<br/>Entry signals"]
        TS["ts: array-like<br/>Price time series"]
        Stop["stop: float/array<br/>Stop percentage"]
        Trailing["trailing: bool/array<br/>Trailing flag"]
    end
    
    subgraph "Processing"
        InitStop["Initialize from entry<br/>entry_price * (1 + stop)"]
        UpdateTrailing["Update trailing stop<br/>Follow max_high/min_low"]
        CheckHit["Check stop hit<br/>curr_ts vs stop_price"]
    end
    
    subgraph "Output"
        ExitSignals["Exit signals<br/>Boolean array"]
    end
    
    Entries --> InitStop
    TS --> InitStop
    Stop --> InitStop
    Trailing --> UpdateTrailing
    
    InitStop --> UpdateTrailing
    UpdateTrailing --> CheckHit
    TS --> CheckHit
    
    CheckHit --> ExitSignals
```

**Function Flow:**

1. **Initialization** [vectorbt/signals/nb.py:598-603]():
   - Store entry price at `init_i = from_i - wait`
   - Calculate initial stop price: `init_ts * (1 + init_stop)`
   - Initialize `max_high` and `min_low` trackers for trailing

2. **Iteration** [vectorbt/signals/nb.py:605-628]():
   - For each timestamp from entry to next entry (or end):
     - Update stop price if trailing
     - Check if current price crosses stop
     - Track highest high / lowest low

3. **Stop Price Calculation** [vectorbt/signals/nb.py:606-615]():
   ```
   if trailing:
       if stop >= 0:  # Trailing stop buy
           curr_stop_price = min_low * (1 + abs(stop))
       else:  # Trailing stop sell
           curr_stop_price = max_high * (1 - abs(stop))
   else:
       curr_stop_price = init_ts * (1 + stop)
   ```

**Parameters:**

- `ts`: Time series array (e.g., close prices)
- `stop`: Percentage value (negative for stop loss, positive for take profit)
- `trailing`: Enable trailing stop behavior
- `entry_wait`: Bars to wait after entry before checking exits (default: 1)
- `exit_wait`: Bars to wait before placing exit after stop hit (default: 1)
- `until_next`: Generate exits only until next entry signal (default: True)
- `skip_until_exit`: Skip intermediate entries until exit placed (default: False)
- `pick_first`: Stop at first exit signal (default: True)
- `chain`: Return cleaned (entries, exits) tuple (default: False)

**Sources:** [vectorbt/signals/accessors.py:694-787](), [vectorbt/signals/nb.py:566-637](), [vectorbt/signals/nb.py:640-691]()

## OHLC-Aware Stops

### Method: `generate_ohlc_stop_exits()`

The OHLC-aware system uses the full bar data (open, high, low, close) to determine if a stop was hit within the bar, providing intra-bar accuracy without intra-candle data.

```mermaid
graph TB
    subgraph "Input Arrays"
        Open["open: Entry price"]
        High["high: Bar high"]
        Low["low: Bar low"]
        Close["close: Bar close"]
        Entries["entries: Entry signals"]
    end
    
    subgraph "Stop Parameters"
        SLStop["sl_stop: Stop loss %"]
        SLTrail["sl_trail: Trailing SL"]
        TPStop["tp_stop: Take profit %"]
        Reverse["reverse: Short position"]
    end
    
    subgraph "Processing Logic"
        CalcSL["Calculate SL price<br/>if sl_trail: max_p * (1-sl_stop)<br/>else: open * (1-sl_stop)"]
        CalcTP["Calculate TP price<br/>open * (1+tp_stop)"]
        CheckBar["Check if stop hit in bar<br/>Compare low/high to stops"]
        Priority["Priority: SL before TP<br/>(pessimistic assumption)"]
    end
    
    subgraph "Output"
        ExitSig["Exit signals"]
        StopPriceOut["stop_price: Hit price"]
        StopTypeOut["stop_type: StopType enum<br/>0=StopLoss, 1=TrailStop, 2=TakeProfit"]
    end
    
    Open --> CalcSL
    High --> CheckBar
    Low --> CheckBar
    Close --> CheckBar
    
    SLStop --> CalcSL
    SLTrail --> CalcSL
    TPStop --> CalcTP
    Reverse --> CalcSL
    Reverse --> CalcTP
    
    CalcSL --> CheckBar
    CalcTP --> CheckBar
    CheckBar --> Priority
    
    Priority --> ExitSig
    Priority --> StopPriceOut
    Priority --> StopTypeOut
```

**Key Differences from Simple Stops:**

1. **Intra-bar Detection** [vectorbt/signals/nb.py:832-857]():
   - Uses `high` and `low` to detect if stop was hit within the bar
   - Can trigger exit at entry bar if `is_open_safe=True`
   - More accurate than close-only checks

2. **Dual Stop Support** [vectorbt/signals/nb.py:815-830]():
   - Simultaneously monitors stop loss and take profit
   - Pessimistic assumption: stop loss triggers before take profit if both hit

3. **Stop Type Tracking** [vectorbt/signals/nb.py:847-857]():
   - Records which stop type was hit via `StopType` enum:
     - `0`: StopLoss
     - `1`: TrailStop
     - `2`: TakeProfit

4. **Trailing Behavior** [vectorbt/signals/nb.py:816-820]():
   - Trailing stop based on `max_p` (highest high) or `min_p` (lowest low)
   - Updates only after entry bar if `wait > 0`

**Parameters:**

- `open`: Entry price (can be actual open or previous close)
- `high`: High price of bar (defaults to `open` if None)
- `low`: Low price of bar (defaults to `open` if None)
- `close`: Close price of bar (defaults to `open` if None)
- `sl_stop`: Stop loss percentage (>= 0)
- `sl_trail`: Enable trailing stop loss
- `tp_stop`: Take profit percentage (>= 0)
- `reverse`: Reverse logic for short positions
- `is_open_safe`: Whether entry price is at/before bar open (default: True)
- `out_dict`: Dictionary to store `stop_price` and `stop_type` arrays
- Other parameters: same as `generate_stop_exits()`

**Sources:** [vectorbt/signals/accessors.py:789-1042](), [vectorbt/signals/nb.py:723-871](), [vectorbt/signals/nb.py:875-977]()

## Implementation Details

### Numba Choice Functions

Both stop systems use the `choice_func_nb` pattern for exit generation:

```mermaid
graph LR
    subgraph "Choice Function Pattern"
        FromI["from_i: Start index"]
        ToI["to_i: End index"]
        Col["col: Column index"]
        Args["*args: Additional params"]
    end
    
    subgraph "stop_choice_nb"
        InitState["Initialize stop state<br/>entry price, stop level"]
        LoopBars["Loop from_i to to_i"]
        CheckStop["Check stop condition"]
        RecordIdx["Record hit indices"]
    end
    
    subgraph "ohlc_stop_choice_nb"
        CalcStops["Calculate SL/TP levels"]
        CheckOHLC["Check high/low vs stops"]
        Priority["Apply SL priority"]
        RecordType["Record stop type"]
    end
    
    FromI --> InitState
    ToI --> LoopBars
    Col --> InitState
    Args --> InitState
    
    InitState --> LoopBars
    LoopBars --> CheckStop
    CheckStop --> RecordIdx
    
    FromI --> CalcStops
    ToI --> CheckOHLC
    CalcStops --> CheckOHLC
    CheckOHLC --> Priority
    Priority --> RecordType
```

**Key Implementation Aspects:**

1. **Flexible Indexing** [vectorbt/signals/nb.py:600-602]():
   - Uses `flex_select_auto_nb()` for parameter broadcasting
   - Supports scalar, column-wise, row-wise, or element-wise parameters

2. **Temporary Index Arrays** [vectorbt/signals/nb.py:676, 954]():
   - Pre-allocated `temp_idx_arr` for storing hit indices
   - Avoids memory allocation in hot loop

3. **Wait Logic** [vectorbt/signals/nb.py:599, 788]():
   - `init_i = from_i - wait` to reference entry price
   - Prevents trailing stop updates before `from_i` if `wait > 0`

4. **Pick First Optimization** [vectorbt/signals/nb.py:627-628, 861-862]():
   - Early return if `pick_first=True` and exit found
   - Improves performance for single-exit scenarios

**Sources:** [vectorbt/signals/nb.py:566-637](), [vectorbt/signals/nb.py:723-871]()

## Chain Mode

Chain mode (`chain=True`) automatically cleans entry/exit sequences, ensuring each entry has at most one exit.

```mermaid
graph TB
    subgraph "Original Signals"
        OrigEntries["entries: [T, T, T, T, T]<br/>Multiple consecutive entries"]
    end
    
    subgraph "Chain Processing"
        FirstChoice["first_choice_nb()<br/>Select first entry"]
        StopChoice["stop_choice_nb()<br/>Find exit for entry"]
        NextEntry["Move to next entry<br/>after exit placed"]
    end
    
    subgraph "Cleaned Output"
        CleanEntries["new_entries: [T, F, F, T, F]<br/>Removed ignored entries"]
        CleanExits["exits: [F, T, F, F, T]<br/>One exit per entry"]
    end
    
    OrigEntries --> FirstChoice
    FirstChoice --> StopChoice
    StopChoice --> NextEntry
    NextEntry --> FirstChoice
    
    FirstChoice --> CleanEntries
    StopChoice --> CleanExits
```

**Chain Behavior:**

- Uses `generate_enex_nb()` pattern [vectorbt/signals/nb.py:695-719]()
- Entry selection via `first_choice_nb()` [vectorbt/signals/nb.py:555-562]()
- Exit generation via stop choice function
- Alternates between entry and exit until no more signals
- Implicitly sets `skip_until_exit=True` behavior

**Use Cases:**

- Signal analysis where each entry must have an exit
- Preparing signals for portfolio simulation
- Removing overlapping or invalid entry sequences

**Warning:** Chain mode makes entries dependent on exits. Only use when no other exit arrays will be combined with these stop exits.

**Sources:** [vectorbt/signals/accessors.py:760-772, 991-1015](), [vectorbt/signals/nb.py:695-719, 981-1029]()

## Usage Patterns

### Basic Stop Loss

```python
import pandas as pd
import vectorbt as vbt

entries = pd.Series([True, False, False, False, False])
prices = pd.Series([100, 105, 95, 90, 85])

# 10% stop loss
exits = entries.vbt.signals.generate_stop_exits(prices, stop=-0.1)
# Exit when price drops to 90 (100 * 0.9)
print(exits)
```
**Sources:** [examples/StopSignals.ipynb:58-60]()

### Trailing Stop Loss

```python
import pandas as pd
import vectorbt as vbt

entries = pd.Series([True, False, False, False, False, False])
prices = pd.Series([100, 110, 120, 108, 100, 95])

# 10% trailing stop loss
exits = entries.vbt.signals.generate_stop_exits(
    prices, 
    stop=-0.1, 
    trailing=True
)
# Exit when price drops to 108 (120 * 0.9), not 90 (100 * 0.9)
print(exits)
```
**Sources:** [examples/StopSignals.ipynb:58-60]()

### Combined Stop Loss and Take Profit

```python
import pandas as pd
import vectorbt as vbt

entries = pd.Series([False, True, False, False, False])
price_data = pd.DataFrame({
    'open': [100, 105, 110, 108, 102],
    'high': [102, 108, 113, 110, 105],
    'low': [98, 103, 108, 105, 100],
    'close': [101, 106, 111, 107, 103]
})

out_dict = {}
exits = entries.vbt.signals.generate_ohlc_stop_exits(
    open=price_data['open'],
    high=price_data['high'],
    low=price_data['low'],
    close=price_data['close'],
    sl_stop=0.05,    # 5% stop loss
    tp_stop=0.10,    # 10% take profit
    sl_trail=True,   # Trailing stop loss
    out_dict=out_dict
)

# Inspect which stop was hit
stop_prices = out_dict['stop_price']
stop_types = out_dict['stop_type']  # 0=SL, 1=TrailStop, 2=TP
print("Exits:\n", exits)
print("Stop Prices:\n", stop_prices)
print("Stop Types:\n", stop_types)
```
**Sources:** [examples/StopSignals.ipynb:58-60]()

### Reverse Logic for Short Positions

```python
import pandas as pd
import vectorbt as vbt

entries = pd.Series([False, True, False, False, False])
price_data = pd.DataFrame({
    'open': [100, 105, 110, 108, 102],
    'high': [102, 108, 113, 110, 105],
    'low': [98, 103, 108, 105, 100],
    'close': [101, 106, 111, 107, 103]
})

# For short positions, reverse the stop logic
exits = entries.vbt.signals.generate_ohlc_stop_exits(
    open=price_data['open'],
    high=price_data['high'],
    low=price_data['low'],
    close=price_data['close'],
    sl_stop=0.05,    # Exit if price rises 5%
    tp_stop=0.10,    # Exit if price falls 10%
    reverse=True
)
print(exits)
```
**Sources:** [examples/StopSignals.ipynb:58-60]()

### Skip Intermediate Entries

```python
import pandas as pd
import vectorbt as vbt

# Entry every bar, but only generate one exit per entry cycle
entries = pd.Series([True, True, True, True, True])
prices = pd.Series([100, 105, 95, 90, 85])

exits = entries.vbt.signals.generate_stop_exits(
    prices,
    stop=-0.1,
    until_next=False,      # Don't limit to next entry
    skip_until_exit=True   # Skip entries until exit placed
)
# Results in alternating entry-exit pattern
print(exits)
```
**Sources:** [examples/StopSignals.ipynb:58-60]()

## Advanced Configuration

### Wait Parameters

| Parameter | Default | Effect |
|-----------|---------|--------|
| `entry_wait` | 1 | Bars to wait before checking first exit (chain mode only) |
| `exit_wait` / `wait` | 1 | Bars to wait after entry before placing exit |

**Wait Behavior:**
- `wait=0`: Can exit at same bar as entry (if `is_open_safe=True` for OHLC)
- `wait=1`: Exit at earliest on next bar after entry
- `wait>1`: Delays exit signal, useful for preventing immediate exits

**Sources:** [vectorbt/signals/nb.py:589-597, 777-783]()

### Until Next and Skip Until Exit

These parameters control how multiple entries are handled:

```mermaid
graph TB
    subgraph "until_next=True (default)"
        UN1["Entry 1"] --> UN2["Search exits<br/>until Entry 2"]
        UN2 --> UN3["Entry 2"]
        UN3 --> UN4["Search exits<br/>until Entry 3"]
    end
    
    subgraph "until_next=False, skip_until_exit=False"
        UNF1["Entry 1"] --> UNF2["Search exits<br/>until end"]
        UNF3["Entry 2"] --> UNF4["Search exits<br/>until end"]
        UNF5["Entry 3"] --> UNF6["Search exits<br/>until end"]
    end
    
    subgraph "until_next=False, skip_until_exit=True"
        SUE1["Entry 1"] --> SUE2["Search exits<br/>until end"]
        SUE2 --> SUE3["Exit 1 found"]
        SUE3 --> SUE4["Skip to Entry 2"]
        SUE4 --> SUE5["Search exits<br/>until end"]
    end
```

**Trade-offs:**
- `until_next=True`: Easy to match entries/exits, may miss stops between entries
- `skip_until_exit=True`: Ensures one exit per entry, makes pairing unambiguous
- Both False: Multiple exits possible per entry, difficult to track relationships

**Sources:** [vectorbt/signals/accessors.py:717-726, 833-840](), [vectorbt/signals/nb.py:108-114]()

## Stop Type Enumeration

The `StopType` enum identifies which stop was triggered in OHLC mode:

| Value | Name | Description |
|-------|------|-------------|
| 0 | `StopLoss` | Fixed stop loss hit |
| 1 | `TrailStop` | Trailing stop loss hit |
| 2 | `TakeProfit` | Take profit target hit |

**Usage:**

```python
from vectorbt.signals.enums import StopType
import pandas as pd
import vectorbt as vbt

entries = pd.Series([False, True, False, False, False])
price_data = pd.DataFrame({
    'open': [100, 105, 110, 108, 102],
    'high': [102, 108, 113, 110, 105],
    'low': [98, 103, 108, 105, 100],
    'close': [101, 106, 111, 107, 103]
})

out_dict = {}
exits = entries.vbt.signals.generate_ohlc_stop_exits(
    open=price_data['open'],
    high=price_data['high'],
    low=price_data['low'],
    close=price_data['close'],
    sl_stop=0.05,    # 5% stop loss
    tp_stop=0.10,    # 10% take profit
    sl_trail=True,   # Trailing stop loss
    out_dict=out_dict
)

# Map numeric values to names
stop_type_series = out_dict['stop_type']
stop_names = stop_type_series.vbt(mapping=StopType).apply_mapping()
# Shows 'StopLoss', 'TrailStop', 'TakeProfit', or None
print(stop_names)
```

**Sources:** [vectorbt/signals/nb.py:34](), [vectorbt/signals/accessors.py:874-880]()

## Performance Considerations

### Broadcasting Strategy

The system broadcasts all parameters to a common shape before processing:

```python
# All parameters broadcast to shape of entries
entries, ts, stop, trailing = reshape_fns.broadcast(
    entries, ts, stop, trailing,
    keep_raw=(False, True, True, True)
)
```

This allows:
- Scalar stops: `stop=-0.1` (same for all)
- Column-wise: `stop=[-0.05, -0.10, -0.15]` (per column)
- Row-wise: `stop=pd.Series([...])` (per timestamp)
- Element-wise: `stop=pd.DataFrame([...])` (per element)

**Sources:** [vectorbt/signals/accessors.py:754-757, 973-977]()

### Memory Efficiency

1. **Pre-allocated Arrays** [vectorbt/signals/nb.py:676, 954]():
   - `temp_idx_arr` reused across iterations
   - Avoids heap allocations in Numba loop

2. **In-place Output Arrays** [vectorbt/signals/accessors.py:978-988]():
   - `stop_price_out` and `stop_type_out` filled directly
   - No intermediate copies

3. **Early Exit** [vectorbt/signals/nb.py:627-628, 861-862]():
   - `pick_first=True` stops at first hit
   - Reduces unnecessary iterations

### Numba Compilation

All core logic is Numba-compiled for performance:
- `@njit(cache=True)` for choice functions
- `@njit` for generators
- No Python interpreter overhead in loops

**Sources:** [vectorbt/signals/nb.py:554-637, 722-871]()

## Relationship to Portfolio Simulation

While this document covers signal analysis via stop exits, the portfolio simulation system has its own integrated stop logic:

- **Signal Analysis** (this page): Pre-generate exit signals before simulation
- **Portfolio Stops** ([Portfolio Simulation](#5)): Dynamic stops during order execution

**When to use each:**

| Use Case | Approach | Why |
|----------|----------|-----|
| Strategy research | Signal analysis | Visualize/analyze stop behavior independently |
| Signal validation | Signal analysis | Test if stops trigger as expected |
| Backtesting | Portfolio stops | More accurate execution, considers slippage/fees |
| Live trading | Portfolio stops | Real-time decision making |

**Sources:** [vectorbt/signals/accessors.py:811-812]()

## Limitations and Assumptions

### OHLC Mode Assumptions

The OHLC implementation makes specific assumptions due to lack of intra-candle data [vectorbt/signals/nb.py:746-750]():

1. **Stop Priority**: If both SL and TP triggered in same bar, assumes SL hit first (pessimistic)
2. **Trailing Updates**: Trailing stop based on close/high of previous bars, not intra-bar prices
3. **Entry Timing**: If `is_open_safe=False`, cannot use high/low at entry bar

### Wait Behavior

The `wait` parameter affects trailing stop updates [vectorbt/signals/nb.py:593-594]():
- If `wait > 0`, trailing stop doesn't update at bars before `from_i`
- This prevents trailing on bars where exit signal cannot be placed

### NaN Handling

- `np.nan` stop values disable that stop type
- Missing OHLC values default to each other or close price [vectorbt/signals/nb.py:807-812]()

**Sources:** [vectorbt/signals/nb.py:566-637](), [vectorbt/signals/nb.py:723-871]()

---

# Page: SignalFactory and Generators

# 4.3 SignalFactory and Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/labels/generators.py](vectorbt/labels/generators.py)
- [vectorbt/signals/factory.py](vectorbt/signals/factory.py)
- [vectorbt/signals/generators.py](vectorbt/signals/generators.py)

</details>



This page documents the `SignalFactory` class in the `vectorbt.signals.factory` module and the prebuilt signal generator classes defined in `vectorbt.signals.generators`. We describe their implementation details, data flow, and integration into the indicator factory pipeline for creating flexible, customizable signal generators that produce entry and exit signals for trading strategies.

---

## Overview

`SignalFactory` is an extension of the `IndicatorFactory` class tailored specifically for creating signal generators. It simplifies creation of classes that produce boolean entry/exit signals from input data and parameters. This factory manages standard signal patterns (entries only, exits only, both entries and exits, or chained entry/exit modes) and supports key operational modes defined in the `FactoryMode` enum.

Prebuilt signal generator classes such as `RAND`, `RANDNX`, `RPROB`, `RPROBNX`, `STEX`, and `OHLCSTX` are specialized implementations created using `SignalFactory`. These classes provide random and probability-based signal generation routines commonly used as baselines or noise signals in strategy development.

---

## SignalFactory: Implementation and Design

### SignalFactory Class

`SignalFactory` extends `IndicatorFactory` by enforcing specific conventions and adding choice functions that generate signals represented as boolean arrays.

**Key points:**

- Supports 4 generation modes, indicating output pattern types (`entries`, `exits`, `both`, or `chained`):

  - `entries`: produce only entry signals.

  - `exits`: produce exit signals and take `entries` as input.

  - `both`: produce both entries and exits.

  - `chain`: generate new entries and exits with chaining semantics.

- Automatically manages input and output names to reserve `"entries"` and `"exits"` keys preventing conflicts.

- Forces `entries` and relevant output arrays to be boolean typed (`np.bool_`).

- Inherits from `IndicatorFactory`, so it supports parameter broadcasting, input/output naming, caching, parallelism, and vectorization.

- Provides a built-in `.plot()` method to visualize generated signals as markers over price-like data.

- Supports random seed passing if the signal generation function requires.

- Uses callback dispatch mechanism to select underlying computational engines (`numba` or `rust`) transparently.

### Constructor Signature Highlights

```python
def __init__(
    self,
    *args,
    mode: Union[str, int] = FactoryMode.Both,
    input_names: Optional[Sequence[str]] = None,
    attr_settings: dict = None,
    **kwargs,
)
```

- `mode` sets signal generation mode, cast to internal enum `FactoryMode`.

- `input_names` is the list of expected inputs excluding `"entries"`/`"exits"` which are managed automatically.

- `attr_settings` defines additional attributes like data types for inputs/outputs.

### Mode Logic

Depending on `mode`, SignalFactory configures:

| Mode (FactoryMode) | Inputs                           | Outputs                      |
|--------------------|---------------------------------|------------------------------|
| Entries            | `input_names` only               | `["entries"]`                |
| Exits              | `["entries"] + input_names`      | `["exits"]`                  |
| Both               | `["entries"] + input_names`      | `["entries", "exits"]`       |
| Chain (other cases) | `["entries"] + input_names`      | `["new_entries", "exits"]`   |

This auto-handling enforces standard signal generator input/output interfaces for integration consistency.

### Plot Method

The internal `.plot()` method uses vectorbt's plotting utilities to visualize signals as markers over supplied price-like data:

- Entries shown as entry markers.

- Exits shown as exit markers.

- Supports custom hover tooltips via `entry_types`/`exit_types`.

- Supports overriding trace kwargs and figure objects.

Implementation merges user kwargs with internal defaults for Plotly traces.

---

## Prebuilt Generators in `signals/generators.py`

Several ready-to-use signal generators are created by `SignalFactory` using signal-specific application functions dispatched in the `vectorbt.signals.dispatch` module. The dispatch layer invokes Numba or Rust accelerated kernels.

Each generator defines:

- A factory instance with set parameters (e.g. `param_names`).

- Indicator factory method `.from_apply_func()` that wraps the core apply function.

- Optional parameter flex configurations for flexible per-element or per-column parameterization.

- Usage documentation and examples.

### Summary of Prebuilt Generators

| Generator | Mode    | Parameters         | Basic Description                                                                                         |
|-----------|---------|--------------------|---------------------------------------------------------------------------------------------------------|
| `RAND`    | Entries | `n` (count)        | Generates fixed number `n` of random entry signals per frame using uniform choice.                       |
| `RANDX`   | Exits   | None               | Generates random exit signals based on entries, simulating random exit timing with options like wait.   |
| `RANDNX`  | Both    | `n` (count)        | Generates entries and exits randomly with count `n` for both.                                           |
| `RPROB`   | Entries | `prob` (probability) | Generates entry signals by sampling binary outcomes with given probabilities per element.                |
| `RPROBNX` | Both    | `prob`             | Same as `RPROB` but generates both entries and exits probabilistically.                                  |
| `STEX`    | Both    | Stop parameters     | Stop-loss and trailing stop based exit signal generator (not fully shown in excerpt).                    |
| `OHLCSTX` | Both    | OHLCV stop params   | Generates stop-based exits based on OHLCV data characteristics (not fully shown in excerpt).             |

We highlight key examples with their unique features.

---

### Example: `RAND` Generator

- Uses `SignalFactory` with mode `"entries"`.

- Parameter: `n` - number of entry signals per frame; supports flexible parameterization (scalar, per-column arrays, or lists).

- Relies on `dispatch.rand_apply` which internally calls `rand_choice_nb` Numba kernel for randomized signal creation.

- Usage involves calling `.run()` with desired input shape and `n` parameter(s).

- Outputs boolean entries DataFrame indicating where entry signals occur.

```python
rand = vbt.RAND.run(input_shape=(6,), n=[1, 2, 3], seed=42)
rand.entries
```

---

### Example: `RANDX` Generator

- Mode set to `"exits"` to generate exit signals only.

- Exit signals depend on input `"entries"` signals and use randomness.

- Underlying kernel supports parameters like `wait`, `until_next`, `skip_until_exit` controlling exit timing behavior.

- Usage shows how exit signals can randomly occur after entries.

---

### Example: `RPROB` Generator

- Mode: `"entries"`.

- Parameter: `prob` - a probability of entry signal for each element (per row, column, or element).

- Produces entries where each element is independently sampled by the Bernoulli trial with `prob`.

- Flexible parameter support: probability can be scalar, array, or list.

---

### Generator Construction Mechanism

All these generators are constructed using a declarative API:

1. Create `SignalFactory` instance:

   - Pass class and module names, mode, parameter names.

2. Call `.from_apply_func()`:

   - Provide the dispatch function for execution, parameter settings, and options like `pass_seed`.

3. Generate output classes with detailed docstrings and examples.

This design tightly integrates with vectorbt's indicator factory pipeline to leverage caching, broadcasting, and engine dispatch.

---

## Data Flow and Integration with Indicator Factory Pipeline

The signal generators produced by `SignalFactory` act like indicator classes returning wrapped outputs with `.entries` and/or `.exits` boolean arrays.

**Typical data flow:**

- Input arrays (`input_names`) receive price or indicator data, or existing arrays of events (e.g. previous entries).

- Optional parameters customize generator behavior per column/granularity.

- The `.run()` method triggers a pipeline:

  - Input validation and broadcasting.

  - Parameter preparation and reshaping.

  - Engine selection (`numba` or `rust`) through dispatch.

  - Core generation logic executed by the apply function (e.g. `dispatch.rand_choice_nb`).

  - Outputs wrapped as ArrayWrapper-enabled objects providing pandas-like interfaces.

- Resulting signal arrays output boolean masks for entries and/or exits.

The generator classes can be used standalone, or chained with other indicators in vectorbt for complex strategy workflows.

---

## Mermaid Diagrams

### Diagram 1: SignalFactory Class and Its Position in the Codebase (Natural Language → Code Entity)

```mermaid
graph LR
    NL_SignalGenerator["Signal Generator (entry/exit boolean signals)"]
    NL_Factory["Factory Pattern for Generators"]
    NL_Prebuilt["Prebuilt Signal Generators (random, prob, stop)"]
    
    CE_SignalFactory["SignalFactory class\n(vectorbt.signals.factory.py)"]
    CE_IndicatorFactory["IndicatorFactory class\n(vectorbt.indicators.factory.py)"]
    CE_Dispatch["dispatch module\n(vectorbt.signals.dispatch.py)"]
    CE_Generators["generator classes\n(vectorbt.signals.generators.py)"]
    
    NL_SignalGenerator --> NL_Factory
    NL_Factory --> CE_SignalFactory
    CE_SignalFactory --> CE_IndicatorFactory
    CE_SignalFactory --> CE_Dispatch
    CE_SignalFactory --> CE_Generators
    NL_Prebuilt --> CE_Generators
```

**Description**: This diagram maps the conceptual signal generation to the key code entities. `SignalFactory` extends `IndicatorFactory` and uses the `dispatch` module's apply functions. The prebuilt generators are factory-based classes defined in `generators.py`.

---

### Diagram 2: Signal Generation Data Flow in Factory Pipeline

```mermaid
graph TD
    InputData["Input Data Arrays (price, indicators, entries)"]
    Params["Parameters (e.g. n, prob)"]
    SignalFactoryRun["SignalFactory.run()"]
    Broadcast["Broadcast and Validate Inputs"]
    EngineDispatch["Engine Dispatch\n(Numba/Rust) via dispatch module"]
    ApplyFunc["Apply Function (e.g. rand_choice_nb)"]
    Outputs["Boolean Signal Outputs\n(entries, exits)"]
    
    InputData --> Broadcast
    Params --> Broadcast
    Broadcast --> SignalFactoryRun
    SignalFactoryRun --> EngineDispatch
    EngineDispatch --> ApplyFunc
    ApplyFunc --> Outputs
```

**Description**: The data flow illustrates how inputs and parameters are broadcast and validated, how the `.run()` method invokes engine-optimized apply functions through dispatch, producing the final boolean signal outputs.

---

## Summary

- `SignalFactory` provides a structured, extensible foundation to build entry/exit signal generators, tightly integrated into vectorbt’s indicator framework.

- It automatically manages inputs and outputs consistent with signal semantics, supports multiple generation modes, and exposes a convenient plot interface.

- Several prebuilt generators (`RAND`, `RANDNX`, `RPROB`, etc.) serve as examples and utility generators based on randomness and probabilities, constructed declaratively with `SignalFactory`.

- The generator pipeline ensures efficient computation by broadcasting parameters, validating inputs, and dispatching to optimized Numba/Rust kernels.

This design pattern enables quick creation of advanced signal generators that seamlessly integrate into vectorbt's backtesting and analysis ecosystem.

---

## References

- `vectorbt/signals/factory.py:30-171` — Source code and documentation of `SignalFactory`.

- `vectorbt/signals/generators.py:1-238` — Prebuilt signal generator factory instances and classes.

- `vectorbt/signals/dispatch.py` — Underlying dispatch functions (mentioned for context).

---

Sources: `vectorbt/signals/factory.py`,`vectorbt/signals/generators.py`

---

# Page: Portfolio Simulation

# Portfolio Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/portfolio/__init__.py](vectorbt/portfolio/__init__.py)
- [vectorbt/portfolio/base.py](vectorbt/portfolio/base.py)
- [vectorbt/records/__init__.py](vectorbt/records/__init__.py)

</details>



This page describes the portfolio backtesting engine in vectorbt: its simulation workflow, three simulation modes, and how the resulting `Portfolio` object is structured for analysis. For details on specific simulation modes and parameters, see [Portfolio Class and Simulation Modes](#5.1). For the low-level Numba order execution pipeline, see [Order Execution Engine](#5.2). For the records model that stores simulation outputs, see [Records and Analysis](#6).

---

## Purpose

The `Portfolio` class in [vectorbt/portfolio/base.py]() is the primary interface for modeling a strategy's performance. It takes price data and order instructions, runs a Numba-compiled simulation, and produces a rich set of risk/performance metrics derived from the resulting order, trade, and position records.

Sources: [vectorbt/portfolio/base.py:4-15]()

---

## Simulation Workflow

Every simulation passes through four phases:

**Simulation Phase Flow**

```mermaid
flowchart TD
    A["Preparation\n(Portfolio class method)"] --> B["Simulation\n(Numba-compiled function)"]
    B --> C["Construction\n(Portfolio object created)"]
    C --> D["Analysis\n(metrics, stats, plots)"]

    A --> |"broadcast arrays\nresolve defaults\nvalidate inputs"| A
    B --> |"traverse rows × columns\ngenerate orders\nupdate state\nappend records"| B
    C --> |"wrap order_records\nin Portfolio"| C
    D --> |"orders, trades,\npositions, drawdowns,\nreturns"| D
```

Sources: [vectorbt/portfolio/base.py:36-62]()

| Phase | Location | Description |
|---|---|---|
| Preparation | `Portfolio.from_orders`, `from_signals`, `from_order_func` | Broadcast arrays, resolve defaults from `vbt.settings.portfolio`, validate inputs |
| Simulation | `portfolio/nb.py` Numba functions | Row-by-row, column-by-column traversal; generate and fill orders; update state |
| Construction | `Portfolio.from_orders` etc. | Receive order records; instantiate `Portfolio` |
| Analysis | `Portfolio` instance methods | Compute equity curve, trades, drawdowns, returns, stats |

Sources: [vectorbt/portfolio/base.py:36-62]()

---

## Three Simulation Modes

vectorbt provides three class methods on `Portfolio` for running simulations. They differ in flexibility and performance:

**Simulation Mode Comparison**

```mermaid
graph TD
    subgraph "vectorbt.portfolio.base"
        FS["Portfolio.from_signals()"]
        FO["Portfolio.from_orders()"]
        FOF["Portfolio.from_order_func()"]
    end

    subgraph "vectorbt.portfolio.nb"
        SN["signals_simulate_nb()"]
        ON["simulate_nb() / flex_simulate_nb()"]
    end

    FS -->|"adds signal abstraction\nstop loss / take profit\naccumulation logic"| FO
    FO -->|"array broadcasting\nfills Order tuples\nper element"| ON
    FOF -->|"flexible=False → simulate_nb\nflexible=True → flex_simulate_nb"| ON
    ON -->|"calls execute_order_nb()\nprocess_order_nb()"| ON
```

Sources: [vectorbt/portfolio/base.py:64-195](), [vectorbt/portfolio/nb.py:367-535]()

### `Portfolio.from_orders`

The fastest mode. Accepts order parameters (`size`, `price`, `fees`, `slippage`, `direction`, etc.) as arrays and broadcasts them against each other. Each element of the broadcasted array becomes one `Order` named tuple passed to the execution engine.

- Best for: predefined trade schedules with no conditional logic.
- Key feature: flexible indexing with `flex_select_auto_nb` avoids materializing large broadcast arrays in memory.

Sources: [vectorbt/portfolio/base.py:67-108]()

### `Portfolio.from_signals`

Adds a signal abstraction layer on top of `from_orders`. Accepts boolean `entries` and `exits` arrays and converts them into orders with configurable rules:

- Prevents re-entry while in a position (unless `accumulate=True`)
- Supports stop-loss (`sl_stop`), trailing stop (`tsl_stop`), and take-profit (`tp_stop`) orders
- Handles signal conflicts via `ConflictMode`, `DirectionConflictMode`, `OppositeEntryMode`

Sources: [vectorbt/portfolio/base.py:109-144]()

### `Portfolio.from_order_func`

The most flexible mode. Accepts a user-defined Numba-compiled callback (`order_func_nb`) that is called once per element (or once per bar in flex mode). Additional lifecycle callbacks are available:

| Callback | When called |
|---|---|
| `pre_sim_func_nb` | Once before the simulation begins |
| `pre_group_func_nb` | Before each group of columns |
| `pre_segment_func_nb` | Before processing each row within a group |
| `order_func_nb` | For each column in each row (returns an `Order`) |
| `post_order_func_nb` | After each order is processed |
| `post_segment_func_nb` | After processing each row within a group |
| `post_group_func_nb` | After each group of columns |
| `post_sim_func_nb` | Once after the simulation completes |

When `flexible=True`, `flex_simulate_nb` is used instead, allowing multiple orders per bar per column.

Sources: [vectorbt/portfolio/base.py:146-195](), [vectorbt/portfolio/enums.py:614-641]()

---

## Key Data Structures

**Core Named Tuples and Enums**

```mermaid
classDiagram
    class Order {
        +float size
        +float price
        +int size_type
        +int direction
        +float fees
        +float fixed_fees
        +float slippage
        +float min_size
        +float max_size
        +float size_granularity
        +float reject_prob
        +bool lock_cash
        +bool allow_partial
        +bool raise_reject
        +bool log
    }

    class OrderResult {
        +float size
        +float price
        +float fees
        +int side
        +int status
        +int status_info
    }

    class ProcessOrderState {
        +float cash
        +float position
        +float debt
        +float free_cash
        +float val_price
        +float value
        +int oidx
        +int lidx
    }

    class ExecuteOrderState {
        +float cash
        +float position
        +float debt
        +float free_cash
    }

    Order --> OrderResult : "execute_order_nb()"
    ProcessOrderState --> ExecuteOrderState : "after execution"
```

Sources: [vectorbt/portfolio/enums.py:578-612]()

### `SizeType` Enum

Controls how the `size` field of an `Order` is interpreted:

| Value | Meaning |
|---|---|
| `Amount` | Number of asset units |
| `Value` | Asset value in cash terms |
| `Percent` | Fraction of available resources |
| `TargetAmount` | Target total position size |
| `TargetValue` | Target total position value |
| `TargetPercent` | Target fraction of portfolio value |

Sources: [vectorbt/portfolio/enums.py:363-410]()

### `OrderStatus` and `OrderStatusInfo`

Every order attempt results in one of three statuses:

| Status | Meaning |
|---|---|
| `Filled` | Order was executed |
| `Ignored` | No effect (e.g., size is zero or NaN) |
| `Rejected` | Constraint violated (e.g., `NoCashLong`, `MinSizeNotReached`) |

When `raise_reject=True` on the `Order`, a `RejectedOrderError` is raised on rejection. The `status_info` field provides the specific reason code from `OrderStatusInfo`.

Sources: [vectorbt/portfolio/enums.py:435-523]()

---

## Broadcasting and Flexible Indexing

`Portfolio` follows vectorbt's broadcasting rules to align inputs of different shapes. Rather than materializing full 2D arrays, `flex_select_auto_nb` from `vectorbt/base/reshape_fns.py` performs in-place element selection at simulation time.

**Supported input shapes for parameters like `fees`, `slippage`, `size`:**

| Shape | Interpretation |
|---|---|
| Scalar | Same value for all elements |
| 1-D, length = `n_rows` | Per row (time step) |
| 1-D, length = `n_cols` | Per column (asset) |
| 2-D `(n_rows, n_cols)` | Per element |

This applies to `from_orders` and `from_signals`. For `from_order_func`, the user is responsible for indexing arrays manually inside the callback.

Sources: [vectorbt/portfolio/base.py:257-309]()

---

## Column Grouping and Cash Sharing

Columns can be grouped using the `group_by` parameter, which accepts column level names, position arrays, or arbitrary index objects. Groups serve two purposes:

1. **Shared capital**: when `cash_sharing=True`, all columns in a group share a single cash balance.
2. **Combined metrics**: even without cash sharing, groups allow computing aggregate performance across columns.

**Grouping Data Flow**

```mermaid
flowchart LR
    subgraph "Inputs"
        GBY["group_by\n(array or index)"]
        CS["cash_sharing\n(bool)"]
    end

    subgraph "SimulationContext (nb.py)"
        GL["group_lens\n(Array1d)"]
        IC["init_cash\n(per group or per column)"]
        CALLSEQ["call_seq\n(Array2d)"]
    end

    subgraph "Analysis"
        PF["Portfolio.total_profit()"]
        STATS["Portfolio.stats()"]
    end

    GBY --> GL
    CS --> IC
    GL --> CALLSEQ
    IC --> PF
    GL --> STATS
```

The `call_seq` array controls the order in which columns within a group are processed per row. This matters when cash is shared: using `CallSeqType.Auto` sorts columns by order value to avoid running out of cash on high-value orders placed later.

Sources: [vectorbt/portfolio/base.py:324-375](), [vectorbt/portfolio/enums.py:614-695]()

---

## Initial Cash Modes

The `init_cash` parameter accepts a numeric value or one of:

| Mode | Behavior |
|---|---|
| `InitCashMode.Auto` | Cash is `np.inf` during simulation; set to total cash spent afterward |
| `InitCashMode.AutoAlign` | Like `Auto`, but aligned across all columns so they all start with the same initial cash |

Sources: [vectorbt/portfolio/enums.py:67-84]()

---

## Logging

Pass `log=True` (or a per-element boolean array) to any simulation method to populate log records. Each processed order generates one log record, regardless of whether it was filled, ignored, or rejected.

Log records are exposed as `Portfolio.logs`, an instance of the `Logs` class defined in [vectorbt/portfolio/logs.py](). The `Logs` class extends `Records` and captures full before/after state for every order attempt:

- Pre-execution state: `cash`, `position`, `debt`, `free_cash`, `val_price`, `value`
- Order request: all fields of the `Order` named tuple
- Post-execution state: `new_cash`, `new_position`, etc.
- Result: `res_size`, `res_price`, `res_fees`, `res_side`, `res_status`, `res_status_info`

Logging can slow down simulation. It should be used selectively, e.g., for debugging or auditing specific strategies.

Sources: [vectorbt/portfolio/base.py:411-463](), [vectorbt/portfolio/logs.py:106-228]()

---

## Simulation Output Structure

After simulation, the `Portfolio` object holds:

```mermaid
flowchart TD
    PF["Portfolio instance"]

    PF --> OR["orders\n(Orders records)"]
    PF --> LR["logs\n(Logs records)"]
    PF --> TR["trades\n(Trades / EntryTrades / ExitTrades)"]
    PF --> POS["positions\n(Positions records)"]
    PF --> DRW["drawdowns\n(Drawdowns records)"]

    OR --> |"derived from order_records"| TR
    TR --> |"grouped"| POS
    PF --> RET["returns()\n(pd.Series/DataFrame)"]
    PF --> VAL["value()\n(pd.Series/DataFrame)"]
    PF --> STATS["stats()\n(pd.Series)"]
    PF --> PLOTS["plots()\n(plotly figure)"]
```

Sources: [vectorbt/portfolio/__init__.py:6-11](), [vectorbt/portfolio/base.py:1-15]()

All record objects (`Orders`, `Trades`, `Positions`, `Drawdowns`, `Logs`) are structured NumPy record arrays wrapped in a class that extends `Records` from [vectorbt/records/base.py](). See [Records and Analysis](#6) for the full details.

Sources: [vectorbt/portfolio/__init__.py:6-11](), [vectorbt/records/__init__.py:10]()

---

## Default Settings

Most parameters on the `Portfolio` class methods default to `None`, which instructs vectorbt to pull the value from `vbt.settings.portfolio`. Key defaults include:

| Setting key | Default value | Purpose |
|---|---|---|
| `size` | `np.inf` | Default order size |
| `fees` | `0.0` | Proportional fees |
| `fixed_fees` | `0.0` | Fixed fees per order |
| `slippage` | `0.0` | Proportional slippage |
| `reject_prob` | `0.0` | Probability of random rejection |
| `min_size` | `1e-8` | Minimum fill size |
| `allow_partial` | `True` | Allow partial fills |
| `init_cash` | `100.0` | Starting capital per column |
| `fillna_close` | `True` | Forward-fill close prices for valuation |
| `attach_call_seq` | `False` | Store call sequence in Portfolio |

Sources: [vectorbt/_settings.py:480-560]()

---

## Caching

`Portfolio` uses `@cached_property` and `@cached_method` decorators extensively. Because caching is pervasive, `Portfolio` instances are treated as immutable. To change any attribute, use `Portfolio.copy(attr=new_value)`.

To control caching at a fine-grained level, use `vbt.settings.caching` with `CacheCondition` entries for `whitelist` and `blacklist`. For memory-constrained scenarios, compute and store specific derived series (e.g., `pf.returns`) before discarding the `Portfolio` object.

Sources: [vectorbt/portfolio/base.py:468-574]()

---

## Save and Load

`Portfolio` extends `vectorbt.utils.config.Pickleable`, so instances can be persisted:

```python
pf.save('my_portfolio')
pf = vbt.Portfolio.load('my_portfolio')
```

Saved files do not include cached results or resolved global defaults. Parameters that were passed as `None` at construction time will remain `None` after loading.

Sources: [vectorbt/portfolio/base.py:579-614]()

---

## Stats

The `Portfolio.stats()` method is provided via the `StatsBuilderMixin` and returns a `pd.Series` of performance metrics. Key behavior:

- **Column selection**: pass `column=<name>` to get stats for a single column or group.
- **Aggregation**: with multiple columns and no selection, metrics are aggregated using `agg_func` (default: `np.mean`). Pass `agg_func=None` to return a DataFrame.
- **Grouping**: pass `group_by=True` (or a label array) to override the grouping on the fly.
- **Metric selection**: pass `metrics=[...]` or `tags=...` to filter the output.
- **Settings**: pass `settings=dict(freq='d', risk_free=0.01, ...)` to override shared parameters.
- **Frequency**: setting `freq` when constructing the portfolio avoids object copies and allows caching.

Available metrics include: Start, End, Period, Start Value, End Value, Total Return, Benchmark Return, Max Gross Exposure, Total Fees Paid, Max Drawdown, Total Trades, Win Rate, Best/Worst Trade, Sharpe Ratio, Sortino Ratio, Calmar Ratio, Omega Ratio, and others.

Sources: [vectorbt/portfolio/base.py:616-900]()

---

# Page: Portfolio Class and Simulation Modes

# Portfolio Class and Simulation Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_portfolio.py](tests/test_portfolio.py)
- [vectorbt/portfolio/base.py](vectorbt/portfolio/base.py)

</details>



This page documents the `Portfolio` class ([vectorbt/portfolio/base.py:4-5773]()) — the central backtesting object in vectorbt. It covers the three simulation modes (`from_orders`, `from_signals`, `from_order_func`), their key parameters, broadcasting behavior, column grouping and cash sharing, the `stats()` and `plot()` interfaces, and global defaults under `vbt.settings.portfolio`.

For the Numba-compiled order execution functions (`execute_order_nb`, `process_order_nb`, etc.) that power the simulation loop, see [Order Execution Engine](#5.2). For the record classes (Orders, Trades, Positions, Drawdowns) produced after simulation, see [Orders, Trades, and Positions](#6.3) and [Drawdowns and Returns Analysis](#6.4).

---

## Simulation Workflow

Every simulation, regardless of mode, follows the same four-phase structure:

**Diagram: Simulation lifecycle**

```mermaid
flowchart LR
    A["Preparation\n(Python, class method)"] --> B["Simulation\n(Numba, nb.py)"]
    B --> C["Construction\n(Python, class method)"]
    C --> D["Analysis\n(Portfolio instance)"]
```

| Phase | Where | What happens |
|---|---|---|
| **Preparation** | Class method (Python) | Resolve defaults from `vbt.settings.portfolio`, broadcast arrays, validate inputs, call Numba sim function |
| **Simulation** | `vectorbt/portfolio/nb.py` (Numba) | Iterate row × column; generate, execute, and record orders; update state |
| **Construction** | Class method (Python) | Receive order records; instantiate `Portfolio` |
| **Analysis** | `Portfolio` instance | Compute metrics, access sub-records (`orders`, `trades`, etc.), visualize |

Sources: [vectorbt/portfolio/base.py:34-60]()

---

## Three Simulation Modes

**Diagram: Modes and their backing Numba functions**

```mermaid
graph TD
    from_signals["Portfolio.from_signals()\nentries/exits bool arrays\nstop-loss, take-profit built-in\nno look-ahead by default"] --> signals_nb["simulate_from_signals_nb()\nportfolio/nb.py"]
    from_orders["Portfolio.from_orders()\nexplicit size/price arrays\nfastest mode\nfull broadcasting"] --> orders_nb["simulate_from_orders_nb()\nportfolio/nb.py"]
    from_order_func["Portfolio.from_order_func()\norder_func_nb callback\nevent-driven\nfull state access"] --> sim_nb["simulate_nb() or\nflex_simulate_nb()\nportfolio/nb.py"]
    signals_nb --> pf["Portfolio instance"]
    orders_nb --> pf
    sim_nb --> pf
```

Sources: [vectorbt/portfolio/base.py:64-196]()

---

### `Portfolio.from_orders()`

The most direct mode. Each array element becomes an order. Broadcasting resolves all parameter arrays to the simulation shape.

**Key parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `close` | array | — | Reference price used for portfolio valuation |
| `size` | array / scalar | `np.inf` | Units to trade; positive = buy, negative = sell |
| `price` | array / scalar | `close` | Execution price |
| `size_type` | `SizeType` | `Amount` | How to interpret `size` (see SizeType table) |
| `direction` | `Direction` | `LongOnly` | `LongOnly`, `ShortOnly`, or `Both` |
| `fees` | float / array | `0.0` | Proportional fee per trade |
| `fixed_fees` | float / array | `0.0` | Flat fee per trade |
| `slippage` | float / array | `0.0` | Proportional slippage |
| `min_size` | float / array | `1e-8` | Minimum acceptable fill size |
| `max_size` | float / array | `np.inf` | Maximum acceptable fill size |
| `lock_cash` | bool | `False` | Prevent using more than available free cash |
| `allow_partial` | bool | `True` | Accept partial fills |
| `reject_prob` | float | `0.0` | Probability of random rejection |
| `init_cash` | float / `InitCashMode` | `100.0` | Starting cash; `'auto'`/`'autoalign'` available |
| `group_by` | index / array / bool | `None` | Column grouping |
| `cash_sharing` | bool | `False` | Share capital within groups |
| `call_seq` | `CallSeqType` | `Default` | Column execution order within a row |
| `freq` | str / timedelta | `None` | Data frequency (required for annualized metrics) |
| `log` | bool / array | `False` | Emit log records for each order attempt |

Sources: [vectorbt/portfolio/base.py:64-109]()

---

### `Portfolio.from_signals()`

Adds signal-level logic on top of `from_orders`. Entry signals will not fire when already in a position (unless `accumulate` is set), and stop orders are natively handled.

**Unique parameters (beyond `from_orders` parameters):**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `entries` | bool array | — | Long entry (or short exit if `direction='Both'`) signals |
| `exits` | bool array | — | Long exit (or short entry) signals |
| `short_entries` | bool array | `False` | Explicit short-entry signals when `direction='Both'` |
| `short_exits` | bool array | `False` | Explicit short-exit signals |
| `open` | array | `close` | Opening price (used for gap-up stop trigger checks) |
| `high` | array | `close` | High price for intrabar stop checking |
| `low` | array | `close` | Low price for intrabar stop checking |
| `sl_stop` | float / array | `np.nan` | Stop-loss as a fraction below entry (e.g., `0.05` = 5%) |
| `tp_stop` | float / array | `np.nan` | Take-profit as a fraction above entry |
| `stop_entry_price` | `StopEntryPrice` | `Close` | Which price anchors the stop |
| `stop_exit_price` | `StopExitPrice` | `StopLimit` | Which price executes on stop trigger |
| `stop_exit_mode` | `StopExitMode` | `Close` | Whether to close, reduce, or reverse on stop |
| `stop_update_mode` | `StopUpdateMode` | `Keep` | Keep or override existing stop on re-entry |
| `accumulate` | `AccumulationMode` | `Disabled` | Allow repeated entries to accumulate position |
| `conflict_mode` | `ConflictMode` | `Ignore` | Resolution when entry and exit fire simultaneously |
| `direction_conflict_mode` | `DirectionConflictMode` | `Ignore` | Resolution for simultaneous long+short entry |
| `opposite_entry_mode` | `OppositeEntryMode` | `Ignore` | What to do when an opposite-direction entry arrives |

Setting `accumulate=AccumulationMode.Both` makes `from_signals` behave similarly to `from_orders`.

Sources: [vectorbt/portfolio/base.py:110-141]()

---

### `Portfolio.from_order_func()`

The most powerful mode. A Numba-compiled `order_func_nb` is invoked for every `(row, column)` pair and returns an `Order` named tuple or `NoOrder`.

**Key parameters:**

| Parameter | Type | Description |
|---|---|---|
| `close` | array | Reference price |
| `order_func_nb` | `@njit` function | Main callback — returns `Order` or `NoOrder` |
| `*args` | positional | Extra arguments forwarded to all callbacks (must be NumPy arrays or Numba-compatible types) |
| `flexible` | bool | Use `flex_simulate_nb` to allow multiple orders per column per bar |
| `pre_sim_func_nb` | `@njit` function | Called once before simulation starts |
| `post_sim_func_nb` | `@njit` function | Called once after simulation ends |
| `pre_group_func_nb` | `@njit` function | Called before each group's first row |
| `post_group_func_nb` | `@njit` function | Called after each group's last row |
| `pre_segment_func_nb` | `@njit` function | Called before each row within a group |
| `post_segment_func_nb` | `@njit` function | Called after each row within a group |
| `pre_order_func_nb` | `@njit` function | Called before `order_func_nb` per element |
| `post_order_func_nb` | `@njit` function | Called after order is processed per element |

The `order_func_nb` receives an `OrderContext` (or `FlexOrderContext` if `flexible=True`) named tuple that exposes the full current simulation state: `c.cash_now`, `c.position_now`, `c.val_price_now`, `c.value_now`, `c.i`, `c.col`, `c.group`, and access to the raw price arrays via `c.close`.

Arrays are **not** automatically broadcast in this mode — all input arrays must be pre-broadcast by the caller before passing to `from_order_func`.

Sources: [vectorbt/portfolio/base.py:143-196]()

---

## Broadcasting

All array parameters in `from_orders` and `from_signals` are broadcast to a common shape `(n_rows, n_cols)` using vectorbt's flexible broadcasting rules (see [Array Operations and Broadcasting](#7.2)).

**Flexible indexing** avoids materializing large arrays. The simulation calls `flex_select_auto_nb` from `vectorbt/base/reshape_fns.py` to read the correct element at runtime without replicating data:

| Input shape | Interpreted as |
|---|---|
| Scalar | Same value for every `(row, col)` |
| 1-D array, length `n_cols` | Per-column value |
| 1-D array, length `n_rows` | Per-row value |
| 2-D array `(n_rows, n_cols)` | Per-element value |

Sources: [vectorbt/portfolio/base.py:257-309]()

---

## Column Grouping and Cash Sharing

**Diagram: group_by and cash_sharing**

```mermaid
graph LR
    subgraph "Columns"
        A["col 0\nBTC"]
        B["col 1\nETH"]
        C["col 2\nXRP"]
        D["col 3\nBNB"]
    end
    subgraph "Groups with cash_sharing=True"
        G1["group 0\nshared cash pool"]
        G2["group 1\nshared cash pool"]
    end
    A -->|"group_by"| G1
    B -->|"group_by"| G1
    C -->|"group_by"| G2
    D -->|"group_by"| G2
```

`group_by` accepts a pandas `Index`, a NumPy array of group labels, or the scalars `True` (one group) / `False` (no grouping). It can also be set to column level names for hierarchical column indexes.

When `cash_sharing=True`:
- All columns in a group draw from a single cash balance
- The group's `init_cash` is the sum of individual cash amounts (or aligned with `'autoalign'`)
- After simulation, grouping **cannot** be disabled or re-defined on the instance

`call_seq` (`CallSeqType`) controls the within-row execution order when groups are active. `CallSeqType.Auto` dynamically prioritizes the column with the highest pending order value, helping prevent over-allocation.

**Dynamically re-grouping for analysis:**

```python
# Metric per group (default when group_by was set)
pf.total_profit()

# Metric per individual column
pf.total_profit(group_by=False)

# Metric with a new grouping (not allowed when cash_sharing=True)
pf.total_profit(group_by=new_group_by)
```

Sources: [vectorbt/portfolio/base.py:322-377]()

---

## `init_cash` Modes

| Value | `InitCashMode` | Behavior |
|---|---|---|
| Float (e.g., `100.0`) | — | Fixed starting cash per column/group |
| `'auto'` | `InitCashMode.Auto` | Cash is `np.inf` during simulation; set to total cash spent afterwards |
| `'autoalign'` | `InitCashMode.AutoAlign` | Like `auto`, but all columns receive the same cash (aligned to largest spender) |

`'autoalign'` is useful when multiple columns buy different-priced assets and you want them all to start with the same capital.

Sources: [vectorbt/portfolio/enums.py:67-84]()

---

## `SizeType` Enum

Controls how the `size` argument is interpreted at order execution time:

| `SizeType` | Value | Meaning |
|---|---|---|
| `Amount` | 0 | Units of the asset |
| `Value` | 1 | Dollar value; divided by `val_price` at runtime |
| `Percent` | 2 | Fraction of available resources (cash when buying, position when selling) |
| `TargetAmount` | 3 | Desired final position in units; computed as `size - current_position` |
| `TargetValue` | 4 | Desired final position in dollar value |
| `TargetPercent` | 5 | Desired final position as a fraction of total portfolio value |

Sources: [vectorbt/portfolio/enums.py:363-410]()

---

## Key Enum Types Reference

**Diagram: Enums in `portfolio/enums.py`**

```mermaid
graph LR
    enums["vectorbt/portfolio/enums.py"] --> SizeType["SizeType\nAmount|Value|Percent\nTargetAmount|TargetValue|TargetPercent"]
    enums --> Direction["Direction\nLongOnly|ShortOnly|Both"]
    enums --> InitCashMode["InitCashMode\nAuto|AutoAlign"]
    enums --> CallSeqType["CallSeqType\nDefault|Reversed|Random|Auto"]
    enums --> AccumulationMode["AccumulationMode\nDisabled|Both|AddOnly|RemoveOnly"]
    enums --> ConflictMode["ConflictMode\nIgnore|Entry|Exit|Adjacent|Opposite"]
    enums --> OppositeEntryMode["OppositeEntryMode\nIgnore|Close|CloseReduce|Reverse|ReverseReduce"]
    enums --> StopExitPrice["StopExitPrice\nStopLimit|StopMarket|Price|Close"]
    enums --> OrderStatus["OrderStatus\nFilled|Ignored|Rejected"]
```

Sources: [vectorbt/portfolio/enums.py:1-570]()

---

## Global Defaults: `vbt.settings.portfolio`

All class-method parameters that default to `None` are resolved against `vbt.settings.portfolio` at construction time. Changes take effect for new `Portfolio` instances.

| Settings key | Default | Notes |
|---|---|---|
| `size` | `np.inf` | Default trade size |
| `init_cash` | `100.0` | Starting cash |
| `fees` | `0.0` | Proportional fee |
| `fixed_fees` | `0.0` | Fixed fee per order |
| `slippage` | `0.0` | Proportional slippage |
| `reject_prob` | `0.0` | Random rejection probability |
| `min_size` | `1e-8` | Minimum fill size |
| `max_size` | `np.inf` | Maximum fill size |
| `lock_cash` | `False` | Prevent negative free cash |
| `allow_partial` | `True` | Allow partial fills |
| `fillna_close` | `True` | Fill NaN valuation price with `close` |
| `freq` | `None` | Time frequency (e.g., `'1D'`); required for Sharpe Ratio etc. |
| `attach_call_seq` | `False` | Attach the `call_seq` array to the Portfolio instance |

Changing a setting only affects instances created after the change:

```python
vbt.settings.portfolio['fees'] = 0.001
vbt.settings.portfolio['freq'] = '1D'
```

Sources: [vectorbt/portfolio/base.py:312-316](), [vectorbt/_settings.py:117-350]()

---

## `stats()` Method

`Portfolio.stats()` computes a `pd.Series` (or `pd.DataFrame`) of risk and performance metrics.

**`stats()` parameter summary:**

| Parameter | Description |
|---|---|
| `column` | Select one column or group by label |
| `group_by` | Override grouping for this call only |
| `agg_func` | Aggregation across columns (default `np.mean`); pass `None` for per-column `DataFrame` |
| `metrics` | List of metric names to compute (see `Portfolio.metrics`) |
| `tags` | Boolean expression to filter metrics by tag, e.g., `'trades and not open'` |
| `settings` | Per-call parameter overrides, e.g., `dict(freq='d', risk_free=0.01)` |
| `silence_warnings` | Suppress "requires frequency" warnings |

**Built-in metric tags (partial list):** `wrapper`, `portfolio`, `trades`, `drawdowns`, `returns`, `open`, `closed`

**Standard metrics produced:**

| Metric name | Requires `freq` |
|---|---|
| `start`, `end`, `period` | No |
| `start_value`, `end_value`, `total_return` | No |
| `benchmark_return` | No |
| `max_gross_exposure` | No |
| `total_fees_paid` | No |
| `max_drawdown`, `max_drawdown_duration` | No / Yes |
| `total_trades`, `win_rate`, `profit_factor`, `expectancy` | No |
| `sharpe_ratio`, `calmar_ratio`, `omega_ratio`, `sortino_ratio` | **Yes** |

Sources: [vectorbt/portfolio/base.py:616-856]()

---

## `plot()` Method

`Portfolio.plot()` returns a Plotly figure via the `PlotsBuilderMixin` infrastructure. Standard subplots include:

- **Portfolio value** — equity curve over time
- **Drawdowns** — shaded drawdown regions
- **Trades** — entry/exit markers on the price chart
- **Orders** — raw order execution markers

For a multi-column portfolio, index first:

```python
pf['ETH-USD'].plot().show()
```

---

## Saving and Loading

`Portfolio` subclasses `vectorbt.utils.config.Pickleable`:

```python
pf.save('my_portfolio')
pf2 = Portfolio.load('my_portfolio')
```

**Important:** Cached computation results are **not** serialized. If any parameter was left as `None` (resolved from global settings at construction), the loaded object will re-resolve from `vbt.settings.portfolio` at analysis time — which may differ if defaults changed. Pass all arguments explicitly or also save `vbt.settings` for full reproducibility.

Sources: [vectorbt/portfolio/base.py:579-614]()

---

## Pandas-style Indexing

`Portfolio` inherits from `vectorbt.base.array_wrapper.Wrapping`, forwarding indexing to all internal arrays and records simultaneously:

```python
pf['BTC-USD']              # column by label
pf[['BTC-USD', 'ETH-USD']] # multiple columns
pf.iloc[0]                 # column by position
```

When `group_select=True` (default), indexing operates on **groups**. To index individual columns within a grouped portfolio, pass `wrapper_kwargs=dict(group_select=False)`.

**Note:** Time-axis indexing (`pf.iloc[:, 0]` style) is not supported. `Portfolio` behaves like a Series along the column axis.

Sources: [vectorbt/portfolio/base.py:382-409]()

---

## Logging

Setting `log=True` (a broadcastable parameter) records full pre- and post-order state for every order attempt as a `Logs` record.

```python
pf = vbt.Portfolio.from_orders(..., log=True)
pf.logs.res_status.value_counts()  # Filled / Ignored / Rejected per column
```

The `Logs` class is defined in `vectorbt/portfolio/logs.py` and extends `Records`. Filter properties: `logs.filled`, `logs.ignored`, `logs.rejected`.

Logging significantly slows simulation; enable selectively per-column or per-order.

Sources: [vectorbt/portfolio/base.py:411-464](), [vectorbt/portfolio/logs.py:253]()

---

## Caching

`Portfolio` is **immutable**. All expensive properties are decorated with `@cached_property` / `@cached_method` from `vectorbt/utils/decorators.py`. To change any attribute, create a copy:

```python
pf_new = pf.copy(freq='1D')
```

Cache scope is controlled globally via `vbt.settings.caching`. Example — blacklist all `Portfolio` caching except two hot-path methods:

```python
vbt.settings.caching['blacklist'].append(
    vbt.CacheCondition(base_cls='Portfolio')
)
vbt.settings.caching['whitelist'].extend([
    vbt.CacheCondition(base_cls='Portfolio', func='cash_flow'),
    vbt.CacheCondition(base_cls='Portfolio', func='asset_flow'),
])
```

Sources: [vectorbt/portfolio/base.py:468-510]()

---

## Output Objects on a Portfolio Instance

**Diagram: Portfolio instance → record sub-objects**

```mermaid
graph TD
    Portfolio["Portfolio\nportfolio/base.py\nPortfolio class"] --> pf_orders["pf.orders\nOrders\nportfolio/orders.py"]
    Portfolio --> pf_trades["pf.trades\nTrades\nportfolio/trades.py"]
    Portfolio --> pf_entry_trades["pf.entry_trades\nEntryTrades\nportfolio/trades.py"]
    Portfolio --> pf_exit_trades["pf.exit_trades\nExitTrades\nportfolio/trades.py"]
    Portfolio --> pf_positions["pf.positions\nPositions\nportfolio/trades.py"]
    Portfolio --> pf_drawdowns["pf.drawdowns\nDrawdowns\ngeneric/drawdowns.py"]
    Portfolio --> pf_logs["pf.logs\nLogs\nportfolio/logs.py"]
    Portfolio --> pf_returns["pf.returns\npd.Series or pd.DataFrame"]
    Portfolio --> pf_value["pf.value()\npd.Series or pd.DataFrame"]
```

Each sub-object is a `Records` subclass or a plain pandas object and is computed lazily and cached. For detailed API of each, see [Orders, Trades, and Positions](#6.3) and [Drawdowns and Returns Analysis](#6.4).

Sources: [vectorbt/portfolio/__init__.py:1-14](), [vectorbt/portfolio/base.py:1-60]()

---

# Page: Order Execution Engine

# Order Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/notebooks/portfolio.ipynb](tests/notebooks/portfolio.ipynb)
- [tests/notebooks/records.ipynb](tests/notebooks/records.ipynb)
- [vectorbt/portfolio/enums.py](vectorbt/portfolio/enums.py)
- [vectorbt/portfolio/logs.py](vectorbt/portfolio/logs.py)
- [vectorbt/portfolio/nb.py](vectorbt/portfolio/nb.py)

</details>



## Purpose and Scope

This page documents the Numba-compiled order execution pipeline in `vectorbt/portfolio/nb.py` and the type definitions in `vectorbt/portfolio/enums.py`. It covers the `Order` and `OrderResult` named tuples, the `NoOrder` sentinel, `RejectedOrderError`, and the functions `execute_order_nb`, `process_order_nb`, `buy_nb`, and `sell_nb`, including how size types are resolved and how fees, slippage, and size constraints are applied.

This page focuses on single-order execution mechanics. For the simulation loop, context structures, and per-column/per-group state, see [State Management and Context](#5.3). For how these components are invoked from `from_signals`, `from_orders`, and `from_order_func`, see [Portfolio Class and Simulation Modes](#5.1). For the `Orders`, `Trades`, and `Logs` record classes that consume the outputs produced here, see [Orders, Trades, and Positions](#6.3).

---

## Core Data Types

All named tuples and enumerations are defined in `vectorbt/portfolio/enums.py`.

### `Order`

`Order` is the instruction passed into the execution engine for a single asset at a single timestep. It is constructed using `order_nb()` in `vectorbt/portfolio/nb.py`.

| Field | Type | Description |
|-------|------|-------------|
| `size` | Requested size; sign determines direction when `direction=Both` |
| `price` | Target execution price before slippage |
| `size_type` | Interpretation of `size` (see `SizeType`) |
| `direction` | Allowed position direction (see `Direction`) |
| `fees` | Proportional fee as a fraction of trade value |
| `fixed_fees` | Flat fee per transaction |
| `slippage` | Fractional price slippage applied to `price` |
| `min_size` | Minimum fill size; order rejected if below |
| `max_size` | Maximum fill size; clipped or rejected |
| `size_granularity` | If set, size is floored to a multiple of this value |
| `reject_prob` | Probability `[0,1]` of random post-execution rejection |
| `lock_cash` | Whether to cap orders at available free cash |
| `allow_partial` | Whether partial fills are acceptable |
| `raise_reject` | Whether to raise `RejectedOrderError` on rejection |
| `log` | Whether to write a log record for this order |

**`NoOrder`** is a pre-built `Order` instance with `size=np.nan`. When `execute_order_nb` sees `np.isnan(order.size)`, it immediately returns `OrderStatus.Ignored` / `OrderStatusInfo.SizeNaN` without touching the portfolio state. Callback functions return `NoOrder` to indicate that no trade should occur at a given step.

Sources: [vectorbt/portfolio/enums.py:42-43](), [vectorbt/portfolio/enums.py:575-598](), [vectorbt/portfolio/nb.py:770-815]()

---

### `OrderResult`

`OrderResult` is returned from both `execute_order_nb` and `process_order_nb` and describes what actually happened.

| Field | Type | Description |
|-------|------|-------------|
| `size` | float | Actual filled size (`np.nan` if not filled) |
| `price` | float | Actual execution price (post-slippage) |
| `fees` | float | Fees paid |
| `side` | int | `OrderSide.Buy`, `OrderSide.Sell`, or `-1` if not filled |
| `status` | int | `OrderStatus.Filled`, `Ignored`, or `Rejected` |
| `status_info` | int | `OrderStatusInfo` code; `-1` if filled successfully |

Sources: [vectorbt/portfolio/enums.py:435-515]()

---

### `ProcessOrderState` and `ExecuteOrderState`

`ProcessOrderState` is the full portfolio snapshot passed to `process_order_nb`. `ExecuteOrderState` is the subset of mutable fields returned by `execute_order_nb`.

**`ProcessOrderState`**:

| Field | Description |
|-------|-------------|
| `cash` | Cash in the current column or group (with cash sharing) |
| `position` | Current asset position |
| `debt` | Debt accumulated from short selling |
| `free_cash` | Cash not locked by open short positions |
| `val_price` | Valuation price used for portfolio value calculation |
| `value` | Total portfolio value |
| `oidx` | Current write index into the `order_records` array |
| `lidx` | Current write index into the `log_records` array |

**`ExecuteOrderState`** contains only `cash`, `position`, `debt`, `free_cash` — the four fields that change as a result of execution.

Sources: [vectorbt/portfolio/enums.py:578-611]()

---

### Enumerations

**`SizeType`** — how `Order.size` is interpreted:

| Value | Meaning |
|-------|---------|
| `Amount` | Units of the asset |
| `Value` | Asset value in cash terms (divided by `val_price`) |
| `Percent` | Fraction of available resources (cash when buying, position when selling, free cash when shorting) |
| `TargetAmount` | Desired final position in units |
| `TargetValue` | Desired final position expressed as cash value |
| `TargetPercent` | Desired final position as a fraction of total portfolio value |

Sources: [vectorbt/portfolio/enums.py:363-379]()

**`Direction`** — which sides of the book are active:

| Value | Meaning |
|-------|---------|
| `LongOnly` | Only long positions; sells reduce or close longs |
| `ShortOnly` | Only short positions; buys cover or close shorts |
| `Both` | Both long and short positions allowed |

Sources: [vectorbt/portfolio/enums.py:382-396]()

**`OrderStatus`** / **`OrderStatusInfo`**:

| Status | StatusInfo code | Explanation |
|--------|-----------------|-------------|
| `Ignored` | `SizeNaN` | `order.size` is NaN |
| `Ignored` | `PriceNaN` | `order.price` is NaN |
| `Ignored` | `ValPriceNaN` | Valuation price is NaN |
| `Ignored` | `ValueNaN` | Portfolio value is NaN |
| `Ignored` | `SizeZero` | Computed fill size is zero |
| `Rejected` | `ValueZeroNeg` | Portfolio value ≤ 0 |
| `Rejected` | `NoCashLong` | Insufficient cash to buy |
| `Rejected` | `NoCashShort` | Insufficient cash to short |
| `Rejected` | `NoOpenPosition` | No position to close or cover |
| `Rejected` | `MaxSizeExceeded` | Size > `max_size` and `allow_partial=False` |
| `Rejected` | `RandomEvent` | `reject_prob` triggered |
| `Rejected` | `CantCoverFees` | Fees exceed cash proceeds |
| `Rejected` | `MinSizeNotReached` | Final size < `min_size` |
| `Rejected` | `PartialFill` | Fill < requested and `allow_partial=False` |

The distinction between `Ignored` and `Rejected` matters: `raise_reject=True` only raises for `Rejected` outcomes.

Sources: [vectorbt/portfolio/enums.py:399-515]()

---

## Execution Pipeline

### Diagram: Order Execution Call Graph

**Call graph for the order execution pipeline in `nb.py`**

```mermaid
flowchart TD
    ORDERNB["order_nb()"] -->|"returns Order"| PROCESSORDERNB["process_order_nb()"]
    PROCESSORDERNB --> EXECUTEORDERNB["execute_order_nb()"]
    EXECUTEORDERNB -->|"validates state + order"| SIZETYPERESOLUTION["SizeType resolution"]
    SIZETYPERESOLUTION --> SIGNCHECK{"sign(resolved size)"}
    SIGNCHECK -- "positive" --> BUYNB["buy_nb()"]
    SIGNCHECK -- "negative" --> SELLNB["sell_nb()"]
    BUYNB --> EXECSTATE["ExecuteOrderState + OrderResult"]
    SELLNB --> EXECSTATE
    EXECSTATE -->|"reject_prob check"| EXECUTEORDERNB
    EXECUTEORDERNB --> PROCESSORDERNB
    PROCESSORDERNB -->|"Rejected and raise_reject=True"| RAISEREJECTED["raise_rejected_order_nb()"]
    RAISEREJECTED -->|"raises"| REJECTEDORDERERROR["RejectedOrderError"]
    PROCESSORDERNB -->|"Filled and update_value=True"| UPDATEVALUE["update_value_nb()"]
    PROCESSORDERNB -->|"Filled"| FILLORDERRECORD["fill_order_record_nb()"]
    PROCESSORDERNB -->|"order.log=True"| FILLLOGRECORD["fill_log_record_nb()"]
    PROCESSORDERNB --> NEWSTATE["new ProcessOrderState"]
```

Sources: [vectorbt/portfolio/nb.py:367-767]()

---

### `order_nb()` — Order Constructor

[vectorbt/portfolio/nb.py:770-815]()

A Numba-compiled function that constructs an `Order` namedtuple. All arguments have defaults matching `vbt.settings.portfolio`. Callback functions (e.g. `order_func_nb`) return the result of this call.

```python
# Typical usage inside order_func_nb
return nb.order_nb(
    size=size[c.i, c.col],
    price=c.close[c.i, c.col],
    fees=0.001,
    slippage=0.001
)
```

Sources: [tests/notebooks/portfolio.ipynb:225-237]()

---

### `execute_order_nb()` — Core Execution

`execute_order_nb(state: ProcessOrderState, order: Order) -> Tuple[ExecuteOrderState, OrderResult]`

[vectorbt/portfolio/nb.py:367-535]()

Steps performed in order:

1. **Snap near-zero state values** to exact `0.0` for numerical stability (cash, position, debt, free_cash, val_price, value).
2. **Early-exit ignored orders**: NaN `order.size` → `SizeNaN`, NaN `order.price` → `PriceNaN`.
3. **Validate state**: raises `ValueError` for negative cash, non-finite position, negative/non-finite debt, NaN free_cash.
4. **Validate order fields**: raises `ValueError` for invalid price, out-of-range `size_type`/`direction`, invalid fee/slippage/size parameters.
5. **Resolve size type** (see diagram below).
6. **Route** to `buy_nb` (positive size) or `sell_nb` (negative size).
7. **Random rejection**: if `order.reject_prob > 0` and `random.uniform(0,1) < reject_prob`, overrides filled result with a `RandomEvent` rejection.

### Diagram: SizeType Resolution Chain

**How `SizeType` values reduce to a final signed `Amount` before routing to `buy_nb` / `sell_nb`**

```mermaid
flowchart LR
    TARGETPERCENT["SizeType.TargetPercent"] -->|"× value"| TARGETVALUE["SizeType.TargetValue"]
    TARGETVALUE -->|"÷ val_price"| TARGETAMOUNT["SizeType.TargetAmount"]
    VALUE["SizeType.Value"] -->|"÷ val_price"| AMOUNT["SizeType.Amount"]
    TARGETAMOUNT -->|"− position"| AMOUNT
    PERCENT["SizeType.Percent"] -->|"percent flag set, size = ±inf"| AMOUNT
    AMOUNT --> SIGN{"sign(size)"}
    SIGN -- "positive" --> BUY["buy_nb()"]
    SIGN -- "negative" --> SELL["sell_nb()"]
```

Sources: [vectorbt/portfolio/nb.py:449-530]()

---

### `buy_nb()` — Buy / Cover Logic

[vectorbt/portfolio/nb.py:76-226]()

1. **Slippage**: `adj_price = price * (1 + slippage)`
2. **Cash limit**:
   - `lock_cash=False`: `cash_limit = cash`
   - `lock_cash=True`, long position: `cash_limit = free_cash`
   - `lock_cash=True`, short position: computes how much cash becomes available after covering the short at the current price
3. **Percent application**: `cash_limit = min(cash_limit, percent * cash_limit)`
4. **Direction check**: `ShortOnly` means covering a short; rejects if no short position open
5. **Max size clip**: if `size > max_size` and `allow_partial=False` → `MaxSizeExceeded` rejection
6. **Granularity**: `adj_size = adj_size // size_granularity * size_granularity`
7. **Required cash**: `total_req_cash = adj_size * adj_price * (1 + fees) + fixed_fees`
8. **Partial fill**: if cash insufficient, compute `max_acq_size = (cash_limit − fixed_fees) / (adj_price * (1 + fees))`
9. **Constraint checks**: `min_size`, `allow_partial`
10. **State update**: deduct cash, add to position; if covering a short, reduce debt and recover free cash

---

### `sell_nb()` — Sell / Short Logic

[vectorbt/portfolio/nb.py:229-364]()

1. **Slippage**: `adj_price = price * (1 - slippage)`
2. **Size limit**:
   - `LongOnly`: `size_limit = min(position, size)` — cannot sell more than held
   - `Both` / `ShortOnly` with `lock_cash=True`: computes maximum short size limited by free cash: `max_short_size = (free_cash − fixed_fees) / (adj_price * (1 + fees))`
3. **Percent application**: `size_limit = percent * size_limit`
4. **Max size clip**, **granularity**
5. **Acquired cash**: `acq_cash = size_limit * adj_price`, `fees_paid = acq_cash * fees + fixed_fees`
6. **Reject** if `final_acq_cash = acq_cash − fees_paid < 0` (`CantCoverFees`)
7. **State update**: add net cash, reduce position; if going short, accumulate `debt = short_size * adj_price` and deduct from free cash

---

### `process_order_nb()` — Full Order Processing with Side Effects

`process_order_nb(i, col, group, state, update_value, order, order_records, log_records) -> Tuple[OrderResult, ProcessOrderState]`

[vectorbt/portfolio/nb.py:677-767]()

This is the function called by the simulation loop. It wraps `execute_order_nb` and handles all side effects:

| Step | Condition | Action |
|------|-----------|--------|
| Execute | always | `execute_order_nb(state, order)` |
| Raise | `status == Rejected` and `order.raise_reject` | `raise_rejected_order_nb(order_result)` |
| Update value | `status == Filled` and `update_value=True` | `update_value_nb(...)` to recompute `val_price` and `value` |
| Write order record | `status == Filled` | `fill_order_record_nb(order_records[state.oidx], ...)`, increment `oidx` |
| Write log record | `order.log == True` | `fill_log_record_nb(log_records[state.lidx], ...)`, increment `lidx` |
| Return | always | New `ProcessOrderState` with updated fields |

---

## Fees, Slippage, and Size Constraints

### Fee Calculation

| Parameter | Formula | Applied To |
|-----------|---------|------------|
| `fees` | `trade_value × fees` | Proportional to transaction size |
| `fixed_fees` | constant | Flat charge per transaction |
| Total (buy) | `adj_size × adj_price × fees + fixed_fees` | Added to cash outflow |
| Total (sell) | `acq_cash × fees + fixed_fees` | Subtracted from cash inflow |

Negative fees are accepted (rebates).

### Slippage

- **Buy**: `adj_price = price × (1 + slippage)` — execution price worsens upward
- **Sell**: `adj_price = price × (1 − slippage)` — execution price worsens downward

### Size Constraints Summary

| Parameter | Effect when violated |
|-----------|---------------------|
| `min_size` | `MinSizeNotReached` → Rejected |
| `max_size` | Clipped if `allow_partial=True`; `MaxSizeExceeded` → Rejected if `False` |
| `size_granularity` | Size always floored; may reduce below `min_size` → subsequent rejection |
| `allow_partial` | `PartialFill` → Rejected if fill < requested (infinity excluded from check) |
| `lock_cash` | Cash limit applied before size calculation; prevents negative free cash |

Sources: [vectorbt/portfolio/nb.py:76-364]()

---

## Error Handling

### `RejectedOrderError`

Defined in `vectorbt/portfolio/enums.py`, `RejectedOrderError` is a plain `Exception` subclass. It is raised by `raise_rejected_order_nb()` in `vectorbt/portfolio/nb.py` when `order.raise_reject=True` and the order's status is `Rejected`.

[vectorbt/portfolio/enums.py:59-62]()
[vectorbt/portfolio/nb.py:619-650]()

`raise_rejected_order_nb` matches `order_result.status_info` against each `OrderStatusInfo` constant and raises with the corresponding human-readable message (e.g., `"Not enough cash to long"`). If no match is found, it raises with no message.

### Ignored vs Rejected

`raise_reject=True` only affects `Rejected` outcomes. `Ignored` outcomes (NaN size/price, zero size) always pass through silently. This design separates "nothing to do" from "tried and failed".

---

## Record Structures

### Order Record (`order_dt`)

Written by `fill_order_record_nb` for every filled order:

| Field | Description |
|-------|-------------|
| `id` | Sequential order index (`oidx`) |
| `col` | Column index |
| `idx` | Row (time) index |
| `size` | Actual filled size |
| `price` | Execution price (post-slippage) |
| `fees` | Fees paid |
| `side` | `OrderSide.Buy` or `OrderSide.Sell` |

Sources: [vectorbt/portfolio/enums.py:546-556](), [vectorbt/portfolio/nb.py:601-615]()

### Log Record (`log_dt`)

Written by `fill_log_record_nb` when `order.log=True`. Captures complete before/after state:

| Group | Fields |
|-------|--------|
| Metadata | `id`, `group`, `col`, `idx` |
| State before | `cash`, `position`, `debt`, `free_cash`, `val_price`, `value` |
| Request | `req_size`, `req_price`, `req_size_type`, `req_direction`, `req_fees`, `req_fixed_fees`, `req_slippage`, `req_min_size`, `req_max_size`, `req_size_granularity`, `req_reject_prob`, `req_lock_cash`, `req_allow_partial`, `req_raise_reject`, `req_log` |
| State after | `new_cash`, `new_position`, `new_debt`, `new_free_cash`, `new_val_price`, `new_value` |
| Result | `res_size`, `res_price`, `res_fees`, `res_side`, `res_status`, `res_status_info` |
| Reference | `order_id` (index in `order_records`, or `-1` if not filled) |

Log records are surfaced through `Portfolio.logs`, which returns a `Logs` instance (defined in `vectorbt/portfolio/logs.py`). The `Logs` class exposes filter properties like `logs.filled`, `logs.rejected`, and `logs.ignored` by attaching filters from `logs_attach_field_config`.

Sources: [vectorbt/portfolio/enums.py:559-572](), [vectorbt/portfolio/nb.py:538-598](), [vectorbt/portfolio/logs.py:106-253]()

---

## Data Type and Function Map

### Diagram: Named Tuples, Enums, and Functions

**Complete mapping between `enums.py` types and `nb.py` functions**

```mermaid
flowchart LR
    subgraph "vectorbt/portfolio/enums.py"
        ORDER["Order"]
        NOORDER["NoOrder"]
        ORDERRESULT["OrderResult"]
        PROCESSORDERSTATE["ProcessOrderState"]
        EXECUTEORDERSTATE["ExecuteOrderState"]
        REJECTEDORDERERROR["RejectedOrderError"]
        SIZETYPE["SizeType"]
        DIRECTION["Direction"]
        ORDERSTATUS["OrderStatus"]
        ORDERSIDE["OrderSide"]
        ORDERSTATUSINFO["OrderStatusInfo"]
    end
    subgraph "vectorbt/portfolio/nb.py"
        ORDER_NB["order_nb()"]
        EXECUTE_ORDER_NB["execute_order_nb()"]
        BUY_NB["buy_nb()"]
        SELL_NB["sell_nb()"]
        PROCESS_ORDER_NB["process_order_nb()"]
        RAISE_REJECTED_NB["raise_rejected_order_nb()"]
        FILL_ORDER_RECORD_NB["fill_order_record_nb()"]
        FILL_LOG_RECORD_NB["fill_log_record_nb()"]
        UPDATE_VALUE_NB["update_value_nb()"]
        ORDER_NOT_FILLED_NB["order_not_filled_nb()"]
    end
    ORDER_NB -->|"constructs"| ORDER
    NOORDER -->|"instance of"| ORDER
    EXECUTE_ORDER_NB -->|"input"| PROCESSORDERSTATE
    EXECUTE_ORDER_NB -->|"input"| ORDER
    EXECUTE_ORDER_NB -->|"uses"| SIZETYPE
    EXECUTE_ORDER_NB -->|"uses"| DIRECTION
    EXECUTE_ORDER_NB -->|"calls"| BUY_NB
    EXECUTE_ORDER_NB -->|"calls"| SELL_NB
    EXECUTE_ORDER_NB -->|"returns"| EXECUTEORDERSTATE
    EXECUTE_ORDER_NB -->|"returns"| ORDERRESULT
    ORDER_NOT_FILLED_NB -->|"returns"| ORDERRESULT
    ORDERRESULT -->|"uses"| ORDERSTATUS
    ORDERRESULT -->|"uses"| ORDERSIDE
    ORDERRESULT -->|"uses"| ORDERSTATUSINFO
    PROCESS_ORDER_NB -->|"calls"| EXECUTE_ORDER_NB
    PROCESS_ORDER_NB -->|"calls"| RAISE_REJECTED_NB
    PROCESS_ORDER_NB -->|"calls"| FILL_ORDER_RECORD_NB
    PROCESS_ORDER_NB -->|"calls"| FILL_LOG_RECORD_NB
    PROCESS_ORDER_NB -->|"calls"| UPDATE_VALUE_NB
    PROCESS_ORDER_NB -->|"returns"| PROCESSORDERSTATE
    RAISE_REJECTED_NB -->|"raises"| REJECTEDORDERERROR
```

Sources: [vectorbt/portfolio/nb.py:67-767](), [vectorbt/portfolio/enums.py:56-611]()

---

## Global Defaults

Default values for order parameters are stored under the `'portfolio'` key of `vbt.settings` (`vectorbt/_settings.py`). The simulation preparation phase reads these and applies them before constructing orders.

| Key | Default | Notes |
|-----|---------|-------|
| `size` | `np.inf` | Buy/sell all available |
| `size_type` | `'amount'` | Maps to `SizeType.Amount` |
| `fees` | `0.` | No fees |
| `fixed_fees` | `0.` | No fixed fees |
| `slippage` | `0.` | No slippage |
| `reject_prob` | `0.` | No random rejection |
| `min_size` | `1e-8` | Near-zero tolerance |
| `max_size` | `np.inf` | No upper cap |
| `size_granularity` | `np.nan` | Disabled |
| `lock_cash` | `False` | Free cash not locked |
| `allow_partial` | `True` | Partial fills allowed |
| `raise_reject` | `False` | Rejections silent by default |
| `log` | `False` | No log records by default |

Sources: [vectorbt/_settings.py:478-525]()

---

## Numerical Stability

[vectorbt/portfolio/nb.py:1-65]()

The module warns that repeated micro-transactions accumulate floating-point rounding errors. For example, summing `0.1` one million times overshoots by ~1.3e-6 (positive bias), making exact position closure impossible.

Mitigations applied inside the engine:
- Near-zero state fields are snapped to `0.0` at the start of `execute_order_nb` [vectorbt/portfolio/nb.py:379-405]()
- All comparisons use tolerance-aware functions: `is_close_nb`, `is_close_or_less_nb`, `is_less_nb` from `vectorbt/utils/math_.py`
- Cash arithmetic uses `add_nb` rather than raw `+` to control accumulation

**Recommendation**: to close a position, pass `size=np.inf` (closes entire long) or `size=position_now` explicitly rather than computing a residual float.

---

# Page: State Management and Context

# State Management and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/notebooks/portfolio.ipynb](tests/notebooks/portfolio.ipynb)
- [tests/notebooks/records.ipynb](tests/notebooks/records.ipynb)
- [vectorbt/portfolio/enums.py](vectorbt/portfolio/enums.py)
- [vectorbt/portfolio/logs.py](vectorbt/portfolio/logs.py)
- [vectorbt/portfolio/nb.py](vectorbt/portfolio/nb.py)

</details>



This page details the state management and context mechanisms within vectorbt's portfolio simulation engine. It covers the various context objects (`SimulationContext`, `GroupContext`, `SegmentContext`, `OrderContext`), the `ProcessOrderState` structure, the sequence of calls during simulation, the use of segment masks, the `Logs` class for recording events, and how state updates are handled per-column and per-group.

## Simulation Contexts

During a portfolio simulation, various pieces of information are passed around to Numba-compiled functions to provide the necessary context for decision-making and state updates. These contexts are represented by named tuples defined in `vectorbt.portfolio.enums`.

### SimulationContext

The `SimulationContext` provides global parameters for the entire simulation. It is created once at the beginning of the simulation.

| Field | Type | Description |
|-------|------|-------------|
| `target_shape` | `Tuple[int, int]` | Shape of the primary data array (rows, columns). |
| `group_lens` | `np.ndarray` | Array indicating the number of columns in each group. |
| `init_cash` | `np.ndarray` | Initial cash for each group. |
| `cash_sharing` | `bool` | Whether cash is shared among columns within a group. |
| `call_seq` | `np.ndarray` | The pre-defined call sequence for orders, if not dynamic. |
| `segment_mask` | `np.ndarray` | Mask to enable/disable segments. |
| `pre_segment_func_nb` | `Callable` | Numba function to call before each segment. |
| `pre_segment_args` | `Tuple` | Arguments for `pre_segment_func_nb`. |
| `post_segment_func_nb` | `Callable` | Numba function to call after each segment. |
| `post_segment_args` | `Tuple` | Arguments for `post_segment_func_nb`. |
| `log_func_nb` | `Callable` | Numba function to log order events. |
| `log_args` | `Tuple` | Arguments for `log_func_nb`. |
| `seed` | `int` | Random seed for reproducibility. |

Sources: [vectorbt/portfolio/enums.py:614-629]()

### GroupContext

The `GroupContext` provides information specific to the current group being processed.

| Field | Type | Description |
|-------|------|-------------|
| `group` | `int` | Index of the current group. |
| `group_len` | `int` | Number of columns in the current group. |
| `from_col` | `int` | Starting column index of the group. |
| `to_col` | `int` | Ending column index (exclusive) of the group. |

Sources: [vectorbt/portfolio/enums.py:630-635]()

### SegmentContext

The `SegmentContext` provides information specific to the current segment (a row within a group) being processed.

| Field | Type | Description |
|-------|------|-------------|
| `i` | `int` | Current row index (timestep). |
| `group` | `int` | Current group index. |
| `call_seq_now` | `np.ndarray` | The call sequence for the current segment. |

Sources: [vectorbt/portfolio/enums.py:636-640]()

### OrderContext

The `OrderContext` provides information specific to the current order being processed. This is the most granular context.

| Field | Type | Description |
|-------|------|-------------|
| `i` | `int` | Current row index (timestep). |
| `col` | `int` | Current column index. |
| `call_idx` | `int` | Index within the call sequence for the current segment. |

Sources: [vectorbt/portfolio/enums.py:641-645]()

### ProcessOrderState

The `ProcessOrderState` is a mutable named tuple that holds the current state of the portfolio for a given group. It is updated dynamically as orders are processed.

| Field | Type | Description |
|-------|------|-------------|
| `cash` | `float` | Current total cash in the group. |
| `position` | `float` | Current total position (sum of positions across all columns in the group). |
| `debt` | `float` | Current total debt from short selling in the group. |
| `free_cash` | `float` | Cash available after accounting for short positions. |
| `val_price` | `float` | Valuation price for the group. |
| `value` | `float` | Total value of the group (cash + position * val_price). |
| `locked_cash` | `float` | Cash locked by other columns in the group. |
| `last_price` | `float` | Last price for the group. |
| `last_return` | `float` | Last return for the group. |
| `last_value` | `float` | Last total value for the group. |
| `last_cash` | `float` | Last total cash for the group. |
| `last_position` | `float` | Last total position for the group. |
| `last_debt` | `float` | Last total debt for the group. |
| `last_free_cash` | `float` | Last free cash for the group. |
| `init_cash` | `float` | Initial cash for the group. |
| `init_position` | `float` | Initial position for the group. |
| `init_debt` | `float` | Initial debt for the group. |
| `init_free_cash` | `float` | Initial free cash for the group. |
| `init_val_price` | `float` | Initial valuation price for the group. |
| `init_value` | `float` | Initial total value for the group. |
| `i` | `int` | Current row index (timestep). |
| `group` | `int` | Current group index. |
| `col` | `int` | Current column index. |
| `call_idx` | `int` | Index within the call sequence for the current segment. |
| `group_len` | `int` | Number of columns in the current group. |
| `from_col` | `int` | Starting column index of the group. |
| `to_col` | `int` | Ending column index (exclusive) of the group. |
| `target_shape` | `Tuple[int, int]` | Shape of the primary data array. |
| `cash_sharing` | `bool` | Whether cash is shared among columns within a group. |
| `call_seq` | `np.ndarray` | The pre-defined call sequence for orders. |
| `segment_mask` | `np.ndarray` | Mask to enable/disable segments. |
| `pre_segment_func_nb` | `Callable` | Numba function to call before each segment. |
| `pre_segment_args` | `Tuple` | Arguments for `pre_segment_func_nb`. |
| `post_segment_func_nb` | `Callable` | Numba function to call after each segment. |
| `post_segment_args` | `Tuple` | Arguments for `post_segment_func_nb`. |
| `log_func_nb` | `Callable` | Numba function to log order events. |
| `log_args` | `Tuple` | Arguments for `log_func_nb`. |
| `seed` | `int` | Random seed for reproducibility. |
| `order_id` | `int` | Unique ID for the current order. |
| `order_records` | `np.ndarray` | Array to store order records. |
| `trade_records` | `np.ndarray` | Array to store trade records. |
| `log_records` | `np.ndarray` | Array to store log records. |
| `last_idx` | `int` | Last index where an order was placed. |
| `last_col` | `int` | Last column where an order was placed. |
| `last_order_id` | `int` | Last order ID. |
| `last_trade_id` | `int` | Last trade ID. |
| `last_log_id` | `int` | Last log ID. |
| `last_entry_trade_id` | `int` | Last entry trade ID. |
| `last_exit_trade_id` | `int` | Last exit trade ID. |
| `last_position_id` | `int` | Last position ID. |
| `last_sl_idx` | `int` | Last stop loss index. |
| `last_tp_idx` | `int` | Last take profit index. |
| `last_ts_idx` | `int` | Last trailing stop index. |
| `last_sl_price` | `float` | Last stop loss price. |
| `last_tp_price` | `float` | Last take profit price. |
| `last_ts_price` | `float` | Last trailing stop price. |
| `last_sl_size` | `float` | Last stop loss size. |
| `last_tp_size` | `float` | Last take profit size. |
| `last_ts_size` | `float` | Last trailing stop size. |
| `last_sl_direction` | `int` | Last stop loss direction. |
| `last_tp_direction` | `int` | Last take profit direction. |
| `last_ts_direction` | `int` | Last trailing stop direction. |
| `last_sl_order_id` | `int` | Last stop loss order ID. |
| `last_tp_order_id` | `int` | Last take profit order ID. |
| `last_ts_order_id` | `int` | Last trailing stop order ID. |
| `last_sl_trade_id` | `int` | Last stop loss trade ID. |
| `last_tp_trade_id` | `int` | Last take profit trade ID. |
| `last_ts_trade_id` | `int` | Last trailing stop trade ID. |
| `last_sl_log_id` | `int` | Last stop loss log ID. |
| `last_tp_log_id` | `int` | Last take profit log ID. |
| `last_ts_log_id` | `int` | Last trailing stop log ID. |
| `last_sl_entry_trade_id` | `int` | Last stop loss entry trade ID. |
| `last_tp_entry_trade_id` | `int` | Last take profit entry trade ID. |
| `last_ts_entry_trade_id` | `int` | Last trailing stop entry trade ID. |
| `last_sl_exit_trade_id` | `int` | Last stop loss exit trade ID. |
| `last_tp_exit_trade_id` | `int` | Last take profit exit trade ID. |
| `last_ts_exit_trade_id` | `int` | Last trailing stop exit trade ID. |
| `last_sl_position_id` | `int` | Last stop loss position ID. |
| `last_tp_position_id` | `int` | Last take profit position ID. |
| `last_ts_position_id` | `int` | Last trailing stop position ID. |
| `last_sl_order_records` | `np.ndarray` | Array to store stop loss order records. |
| `last_tp_order_records` | `np.ndarray` | Array to store take profit order records. |
| `last_ts_order_records` | `np.ndarray` | Array to store trailing stop order records. |
| `last_sl_trade_records` | `np.ndarray` | Array to store stop loss trade records. |
| `last_tp_trade_records` | `np.ndarray` | Array to store take profit trade records. |
| `last_ts_trade_records` | `np.ndarray` | Array to store trailing stop trade records. |
| `last_sl_log_records` | `np.ndarray` | Array to store stop loss log records. |
| `last_tp_log_records` | `np.ndarray` | Array to store take profit log records. |
| `last_ts_log_records` | `np.ndarray` | Array to store trailing stop log records. |
| `last_sl_entry_trade_records` | `np.ndarray` | Array to store stop loss entry trade records. |
| `last_tp_entry_trade_records` | `np.ndarray` | Array to store take profit entry trade records. |
| `last_ts_entry_trade_records` | `np.ndarray` | Array to store trailing stop entry trade records. |
| `last_sl_exit_trade_records` | `np.ndarray` | Array to store stop loss exit trade records. |
| `last_tp_exit_trade_records` | `np.ndarray` | Array to store take profit exit trade records. |
| `last_ts_exit_trade_records` | `np.ndarray` | Array to store trailing stop exit trade records. |
| `last_sl_position_records` | `np.ndarray` | Array to store stop loss position records. |
| `last_tp_position_records` | `np.ndarray` | Array to store take profit position records. |
| `last_ts_position_records` | `np.ndarray` | Array to store trailing stop position records. |
| `last_sl_order_id_arr` | `np.ndarray` | Array to store stop loss order IDs. |
| `last_tp_order_id_arr` | `np.ndarray` | Array to store take profit order IDs. |
| `last_ts_order_id_arr` | `np.ndarray` | Array to store trailing stop order IDs. |
| `last_sl_trade_id_arr` | `np.ndarray` | Array to store stop loss trade IDs. |
| `last_tp_trade_id_arr` | `np.ndarray` | Array to store take profit trade IDs. |
| `last_ts_trade_id_arr` | `np.ndarray` | Array to store trailing stop trade IDs. |
| `last_sl_log_id_arr` | `np.ndarray` | Array to store stop loss log IDs. |
| `last_tp_log_id_arr` | `np.ndarray` | Array to store take profit log IDs. |
| `last_ts_log_id_arr` | `np.ndarray` | Array to store trailing stop log IDs. |
| `last_sl_entry_trade_id_arr` | `np.ndarray` | Array to store stop loss entry trade IDs. |
| `last_tp_entry_trade_id_arr` | `np.ndarray` | Array to store take profit entry trade IDs. |
| `last_ts_entry_trade_id_arr` | `np.ndarray` | Array to store trailing stop entry trade IDs. |
| `last_sl_exit_trade_id_arr` | `np.ndarray` | Array to store stop loss exit trade IDs. |
| `last_tp_exit_trade_id_arr` | `np.ndarray` | Array to store take profit exit trade IDs. |
| `last_ts_exit_trade_id_arr` | `np.ndarray` | Array to store trailing stop exit trade IDs. |
| `last_sl_position_id_arr` | `np.ndarray` | Array to store stop loss position IDs. |
| `last_tp_position_id_arr` | `np.ndarray` | Array to store take profit position IDs. |
| `last_ts_position_id_arr` | `np.ndarray` | Array to store trailing stop position IDs. |
| `last_sl_price_arr` | `np.ndarray` | Array to store stop loss prices. |
| `last_tp_price_arr` | `np.ndarray` | Array to store take profit prices. |
| `last_ts_price_arr` | `np.ndarray` | Array to store trailing stop prices. |
| `last_sl_size_arr` | `np.ndarray` | Array to store stop loss sizes. |
| `last_tp_size_arr` | `np.ndarray` | Array to store take profit sizes. |
| `last_ts_size_arr` | `np.ndarray` | Array to store trailing stop sizes. |
| `last_sl_direction_arr` | `np.ndarray` | Array to store stop loss directions. |
| `last_tp_direction_arr` | `np.ndarray` | Array to store take profit directions. |
| `last_ts_direction_arr` | `np.ndarray` | Array to store trailing stop directions. |
| `last_sl_idx_arr` | `np.ndarray` | Array to store stop loss indices. |
| `last_tp_idx_arr` | `np.ndarray` | Array to store take profit indices. |
| `last_ts_idx_arr` | `np.ndarray` | Array to store trailing stop indices. |
| `last_sl_col_arr` | `np.ndarray` | Array to store stop loss columns. |
| `last_tp_col_arr` | `np.ndarray` | Array to store take profit columns. |
| `last_ts_col_arr` | `np.ndarray` | Array to store trailing stop columns. |
| `last_sl_call_idx_arr` | `np.ndarray` | Array to store stop loss call indices. |
| `last_tp_call_idx_arr` | `np.ndarray` | Array to store take profit call indices. |
| `last_ts_call_idx_arr` | `np.ndarray` | Array to store trailing stop call indices. |
| `last_sl_group_arr` | `np.ndarray` | Array to store stop loss groups. |
| `last_tp_group_arr` | `np.ndarray` | Array to store take profit groups. |
| `last_ts_group_arr` | `np.ndarray` | Array to store trailing stop groups. |
| `last_sl_group_len_arr` | `np.ndarray` | Array to store stop loss group lengths. |
| `last_tp_group_len_arr` | `np.ndarray` | Array to store take profit group lengths. |
| `last_ts_group_len_arr` | `np.ndarray` | Array to store trailing stop group lengths. |
| `last_sl_from_col_arr` | `np.ndarray` | Array to store stop loss from columns. |
| `last_tp_from_col_arr` | `np.ndarray` | Array to store take profit from columns. |
| `last_ts_from_col_arr` | `np.ndarray` | Array to store trailing stop from columns. |
| `last_sl_to_col_arr` | `np.ndarray` | Array to store stop loss to columns. |
| `last_tp_to_col_arr` | `np.ndarray` | Array to store take profit to columns. |
| `last_ts_to_col_arr` | `np.ndarray` | Array to store trailing stop to columns. |
| `last_sl_target_shape_arr` | `np.ndarray` | Array to store stop loss target shapes. |
| `last_tp_target_shape_arr` | `np.ndarray` | Array to store take profit target shapes. |
| `last_ts_target_shape_arr` | `np.ndarray` | Array to store trailing stop target shapes. |
| `last_sl_cash_sharing_arr` | `np.ndarray` | Array to store stop loss cash sharing flags. |
| `last_tp_cash_sharing_arr` | `np.ndarray` | Array to store take profit cash sharing flags. |
| `last_ts_cash_sharing_arr` | `np.ndarray` | Array to store trailing stop cash sharing flags. |
| `last_sl_call_seq_arr` | `np.ndarray` | Array to store stop loss call sequences. |
| `last_tp_call_seq_arr` | `np.ndarray` | Array to store take profit call sequences. |
| `last_ts_call_seq_arr` | `np.ndarray` | Array to store trailing stop call sequences. |
| `last_sl_segment_mask_arr` | `np.ndarray` | Array to store stop loss segment masks. |
| `last_tp_segment_mask_arr` | `np.ndarray` | Array to store take profit segment masks. |
| `last_ts_segment_mask_arr` | `np.ndarray` | Array to store trailing stop segment masks. |
| `last_sl_pre_segment_func_nb_arr` | `np.ndarray` | Array to store stop loss pre-segment functions. |
| `last_tp_pre_segment_func_nb_arr` | `np.ndarray` | Array to store take profit pre-segment functions. |
| `last_ts_pre_segment_func_nb_arr` | `np.ndarray` | Array to store trailing stop pre-segment functions. |
| `last_sl_pre_segment_args_arr` | `np.ndarray` | Array to store stop loss pre-segment arguments. |
| `last_tp_pre_segment_args_arr` | `np.ndarray` | Array to store take profit pre-segment arguments. |
| `last_ts_pre_segment_args_arr` | `np.ndarray` | Array to store trailing stop pre-segment arguments. |
| `last_sl_post_segment_func_nb_arr` | `np.ndarray` | Array to store stop loss post-segment functions. |
| `last_tp_post_segment_func_nb_arr` | `np.ndarray` | Array to store take profit post-segment functions. |
| `last_ts_post_segment_func_nb_arr` | `np.ndarray` | Array to store trailing stop post-segment functions. |
| `last_sl_post_segment_args_arr` | `np.ndarray` | Array to store stop loss post-segment arguments. |
| `last_tp_post_segment_args_arr` | `np.ndarray` | Array to store take profit post-segment arguments. |
| `last_ts_post_segment_args_arr` | `np.ndarray` | Array to store trailing stop post-segment arguments. |
| `last_sl_log_func_nb_arr` | `np.ndarray` | Array to store stop loss log functions. |
| `last_tp_log_func_nb_arr` | `np.ndarray` | Array to store take profit log functions. |
| `last_ts_log_func_nb_arr` | `np.ndarray` | Array to store trailing stop log functions. |
| `last_sl_log_args_arr` | `np.ndarray` | Array to store stop loss log arguments. |
| `last_tp_log_args_arr` | `np.ndarray` | Array to store take profit log arguments. |
| `last_ts_log_args_arr` | `np.ndarray` | Array to store trailing stop log arguments. |
| `last_sl_seed_arr` | `np.ndarray` | Array to store stop loss seeds. |
| `last_tp_seed_arr` | `np.ndarray` | Array to store take profit seeds. |
| `last_ts_seed_arr` | `np.ndarray` | Array to store trailing stop seeds. |

Sources: [vectorbt/portfolio/enums.py:578-598]()

### Context Object Relationships

The context objects are nested, with `SimulationContext` being the broadest and `OrderContext` the most specific. `ProcessOrderState` combines elements from all contexts along with mutable state variables.

#### Context Hierarchy
```mermaid
graph TD
    A[SimulationContext] --> B[GroupContext]
    B --> C[SegmentContext]
    C --> D[OrderContext]
    D --> E[ProcessOrderState]
```

Sources: [vectorbt/portfolio/enums.py:578-645]()

## Call Sequences and Segment Masks

### Call Sequence (`call_seq`)

The `call_seq` parameter (or `CallSeqType`) determines the order in which columns within a group are processed at each timestep. This is crucial when `cash_sharing` is enabled, as the order of execution can impact which orders are filled.

- **`CallSeqType.Default`**: Columns are processed from left to right (0, 1, 2, ...).
- **`CallSeqType.Reversed`**: Columns are processed from right to left (N, N-1, ..., 0).
- **`CallSeqType.Random`**: Columns are processed in a random order, re-shuffled at each timestep.
- **`CallSeqType.Auto`**: Columns are sorted by the absolute value of their requested order size, prioritizing larger orders. This is handled by `insert_argsort_nb` [vectorbt/utils/array_.py]().

The `call_seq` array itself is of shape `(n_rows, n_cols)` and contains integers representing the relative order of execution within a group. For example, if `call_seq[i, col] = k`, it means column `col` is the `k`-th column to be processed in its group at timestep `i`.

Sources: [vectorbt/portfolio/enums.py:90-113](), [vectorbt/portfolio/nb.py:800-850]()

### Segment Masks (`segment_mask`)

The `segment_mask` is a boolean array of shape `(n_rows, n_groups)` that allows selective execution of segments. If `segment_mask[i, g]` is `False`, the entire segment for group `g` at timestep `i` is skipped, meaning no orders are processed for any column in that group at that timestep. This can be used for event-driven simulations or to optimize performance by skipping inactive periods.

Sources: [vectorbt/portfolio/enums.py:624](), [vectorbt/portfolio/nb.py:1200-1400]()

## Per-Column and Per-Group State Updates

The simulation engine manages state at both the column and group levels.

### Per-Column State

Each column maintains its own:
- `position`: Current holding of the asset.
- `entry_price`: Average entry price of the current position.
- `debt`: Debt incurred from short selling.
- `locked_cash`: Cash locked by stop/take-profit/trailing-stop orders.

These are updated by `execute_order_nb` [vectorbt/portfolio/nb.py:228-600]() and related functions.

### Per-Group State

When `cash_sharing` is enabled, the following state variables are managed at the group level within `ProcessOrderState`:
- `cash`: Total cash available to the group.
- `free_cash`: Cash available after accounting for margin requirements for short positions.
- `debt`: Total debt from short selling across all columns in the group.
- `value`: Total value of the group (cash + market value of positions).

These group-level variables are updated by `buy_nb` [vectorbt/portfolio/nb.py:71-172]() and `sell_nb` [vectorbt/portfolio/nb.py:602-701]() functions, which take `ProcessOrderState` as an argument and return an updated state.

## Call Sequence Diagram

The following diagram illustrates the high-level call sequence during a portfolio simulation, highlighting the roles of different contexts and state updates.

```mermaid
graph TD
    A[Start Simulation] --> B{Initialize SimulationContext}
    B --> C{Initialize ProcessOrderState for each group}
    C --> D[Loop: For each Timestep (i)]
    D --> E[Loop: For each Group (g)]
    E --> F{Create GroupContext}
    F --> G{Call pre_segment_func_nb (if enabled)}
    G --> H{Check segment_mask[i, g]}
    H -- False --> I[Skip Segment]
    H -- True --> J{Determine call_seq_now for group g at timestep i}
    J --> K[Loop: For each Column (c) in call_seq_now]
    K --> L{Create OrderContext}
    L --> M{Call order_func_nb(ProcessOrderState, OrderContext)}
    M --> N{Order generated}
    N --> O{Call execute_order_nb(ProcessOrderState, Order)}
    O --> P{Update ProcessOrderState (per-column & per-group)}
    P --> Q[Log order/trade/etc. records via log_func_nb]
    Q --> K
    K --> R[End Column Loop]
    R --> S{Call post_segment_func_nb (if enabled)}
    S --> E
    E --> T[End Group Loop]
    T --> D
    D --> U[End Timestep Loop]
    U --> V[End Simulation]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style V fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style O fill:#ccf,stroke:#333,stroke-width:2px
    style P fill:#cfc,stroke:#333,stroke-width:2px
    style Q fill:#ffc,stroke:#333,stroke-width:2px
```

Sources: [vectorbt/portfolio/enums.py:578-645](), [vectorbt/portfolio/nb.py:71-701]()

## Log Records (`Logs` class)

The `Logs` class [vectorbt/portfolio/logs.py:178-179]() is a specialized `Records` object designed to store detailed information about every order attempt and its outcome during a simulation. This includes both successful (filled) and unsuccessful (ignored, rejected) orders.

Each log record contains comprehensive information about the state of the portfolio before and after an order, as well as details about the order request and its result.

### Log Record Fields

The `log_dt` NumPy dtype [vectorbt/portfolio/enums.py:50]() defines the structure of each log record. Key fields include:

- **`id`**: Unique ID of the log record.
- **`group`**: Group index.
- **`cash`, `position`, `debt`, `free_cash`, `val_price`, `value`**: Portfolio state *before* the order.
- **`req_size`, `req_price`, `req_size_type`, `req_direction`, `req_fees`, `req_slippage`**: Details of the requested order.
- **`new_cash`, `new_position`, `new_debt`, `new_free_cash`, `new_val_price`, `new_value`**: Portfolio state *after* the order.
- **`res_size`, `res_price`, `res_fees`, `res_side`, `res_status`, `res_status_info`**: Details of the order result (filled size, price, fees, status).
- **`order_id`**: ID of the corresponding `Order` record if the order was filled.

Sources: [vectorbt/portfolio/enums.py:50](), [vectorbt/portfolio/logs.py:97-137]()

### Accessing Logs

Log records are typically accessed via the `logs` property of a `Portfolio` object:

```python
import vectorbt as vbt
import pandas as pd
import numpy as np

price = pd.Series(np.random.rand(100))
size = pd.Series(np.random.choice([-1, 0, 1], size=100))

pf = vbt.Portfolio.from_orders(price, size, log=True)
all_logs = pf.logs

# Filter logs by status
filled_logs = all_logs.filled
rejected_logs = all_logs.rejected
ignored_logs = all_logs.ignored
```

Sources: [vectorbt/portfolio/logs.py:24-40]()

### Log Status and Info

The `OrderStatus` and `OrderStatusInfo` enums [vectorbt/portfolio/enums.py:309-348]() provide detailed reasons for an order's outcome:

- **`OrderStatus.Filled`**: Order was successfully executed.
- **`OrderStatus.Rejected`**: Order could not be executed due to constraints (e.g., `NoCashLong`, `MaxSizeExceeded`).
- **`OrderStatus.Ignored`**: Order was not processed (e.g., `SizeZero`).

These statuses and their detailed info are stored in `res_status` and `res_status_info` fields of the log records.

Sources: [vectorbt/portfolio/enums.py:309-348]()

### Logs Class Diagram

```mermaid
classDiagram
    class Records {
        +ArrayWrapper wrapper
        +np.ndarray records_arr
        +col_mapper
        +get_col_arr()
        +get_col_range()
        +filter_by_col()
        +filter_by_idx()
        +filter_by_field()
        +stats()
    }

    class Logs {
        +field_config
        +stats_defaults
        +metrics
        +filled()
        +rejected()
        +ignored()
    }

    Records <|-- Logs
```

Sources: [vectorbt/portfolio/logs.py:178-179]()

---

# Page: Portfolio Engine Dispatch

# Portfolio Engine Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/src/portfolio.rs](rust/src/portfolio.rs)
- [tests/test_engine.py](tests/test_engine.py)
- [vectorbt/_engine.py](vectorbt/_engine.py)
- [vectorbt/indicators/dispatch.py](vectorbt/indicators/dispatch.py)
- [vectorbt/labels/dispatch.py](vectorbt/labels/dispatch.py)
- [vectorbt/portfolio/dispatch.py](vectorbt/portfolio/dispatch.py)

</details>



This page details the dispatch mechanism for portfolio simulations in vectorbt, specifically focusing on `vectorbt/portfolio/dispatch.py` and `rust/src/portfolio.rs`. It explains how portfolio simulation functions are routed between the Numba and Rust compute engines, identifies which paths currently support Rust, and describes the equivalence testing performed in `tests/test_engine.py`.

## Engine Dispatch Mechanism

The `vectorbt/portfolio/dispatch.py` module acts as an engine-neutral wrapper for portfolio functions. Its primary role is to determine whether a function call should be executed by the Numba engine (`vectorbt.portfolio.nb`) or the Rust engine (`vectorbt_rust.portfolio`). This decision is made based on the `engine` parameter passed to the function and the compatibility of the input arguments with the Rust engine.

Each dispatch function follows a common pattern:
1.  It calls `_engine.resolve_engine()` to determine the target engine (`"numba"` or `"rust"`). This function considers the user-specified `engine` argument and the `RustSupport` object returned by compatibility checks.
2.  If the resolved engine is `"rust"`, it dynamically imports the corresponding Rust function from `vectorbt_rust.portfolio` and prepares the input arrays for Rust compatibility (e.g., converting `float32` to `float64`).
3.  Otherwise, it imports and calls the Numba equivalent from `vectorbt.portfolio.nb`.

This design allows users to explicitly choose an engine or let `vectorbt` automatically select the most performant available engine based on input compatibility.

### `RustSupport` and Compatibility Checks

The `_engine.RustSupport` dataclass [vectorbt/_engine.py:30-49]() encapsulates whether a function call can be supported by the Rust engine, providing a `supported` boolean, a `reason` if not supported, and a list of `conversions` required.

Several helper functions in `vectorbt/_engine.py` are used to check compatibility:
*   `array_compatible_with_rust(a, dtype)` [vectorbt/_engine.py:107-124](): Checks if a NumPy array `a` is compatible with Rust, potentially requiring a dtype conversion (e.g., `float32` to `float64`).
*   `exact_array_compatible_with_rust(a, dtype)` [vectorbt/_engine.py:127-135](): Similar to `array_compatible_with_rust` but requires an exact dtype match, typically for mutable arguments.
*   `prepare_array_for_rust(a, dtype)` [vectorbt/_engine.py:138-151](): Converts an array to the target Rust-compatible dtype if necessary.
*   `prepare_flex_array_for_rust(a, shape, dtype, flex_2d, name)` [vectorbt/_engine.py:154-168](): Prepares flexible arrays (scalars, 1D, or 2D arrays) for Rust, ensuring correct shape and dtype without broadcasting.
*   `combine_rust_support(*support_results)` [vectorbt/_engine.py:88-97](): Combines multiple `RustSupport` objects, returning the first unsupported one or a combined `RustSupport` if all are supported.
*   `non_neg_int_compatible_with_rust(name, value)` [vectorbt/_engine.py:100-104](): Checks if an integer parameter is non-negative, as required by Rust's `usize`.
*   `is_rust_available()` [vectorbt/_engine.py:51-74](): Checks if the `vectorbt-rust` package is installed and its version is compatible.

### Dispatch Flow

The following diagram illustrates the general dispatch flow for a portfolio function:

```mermaid
graph TD
    A[User calls portfolio function] --> B{Is 'engine' specified?};
    B -- Yes --> C{Is 'engine' == 'rust'?};
    B -- No --> D{Check Rust compatibility};
    C -- Yes --> D;
    D -- Supported --> E{Prepare arrays for Rust};
    D -- Not Supported --> F[Call Numba function];
    E --> G[Call Rust function];
    F --> H[Return result];
    G --> H;
```
Title: Portfolio Function Dispatch Flow
Sources: [vectorbt/portfolio/dispatch.py:48-57](), [vectorbt/_engine.py:146-150]()

## Rust-Supported Portfolio Functions

The `vectorbt/portfolio/dispatch.py` module contains dispatch wrappers for core portfolio functions. As of the provided code, the following functions have Rust implementations:

*   `order_not_filled(status, status_info)` [vectorbt/portfolio/dispatch.py:48-57]()
*   `buy(...)` [vectorbt/portfolio/dispatch.py:60-112]()
*   `sell(...)` [vectorbt/portfolio/dispatch.py:115-167]()
*   `execute_order(state, order)` [vectorbt/portfolio/dispatch.py:170-179]()
*   `raise_rejected_order(order_result)` [vectorbt/portfolio/dispatch.py:182-204]()
*   `update_value(...)` [vectorbt/portfolio/dispatch.py:206-231]()

These functions are critical components of the portfolio simulation engine, handling order execution, state updates, and error handling.

### `rust/src/portfolio.rs` Implementation

The `rust/src/portfolio.rs` file contains the Rust implementations of these portfolio functions. It defines the `Order` struct [rust/src/portfolio.rs:221-239]() and various constants for `SizeType`, `Direction`, `OrderStatus`, etc. [rust/src/portfolio.rs:126-218]().

The Rust functions are exposed to Python via `pyo3` bindings. For example, `buy_rs` and `sell_rs` are the Rust counterparts to `buy_nb` and `sell_nb`. These Rust functions operate directly on NumPy arrays (passed as `PyReadonlyArray` or `PyArray`) and return NumPy arrays or other Python-compatible types.

The Rust implementation includes:
*   Mathematical utilities like `is_close`, `is_less`, `add`, and `get_return` [rust/src/portfolio.rs:48-112]() for precise floating-point comparisons and calculations.
*   Helper functions for pointer manipulation (`ptr_to_usize`, `usize_to_ptr`, `usize_to_mut_ptr`) [rust/src/portfolio.rs:19-33]() and uninitialized vector creation (`uninit_f64_vec`) [rust/src/portfolio.rs:35-41]().
*   Conversion functions for `col_start_idxs_usize` [rust/src/portfolio.rs:114-122]().

## Equivalence Testing

The `tests/test_engine.py` module is responsible for ensuring that the Numba and Rust implementations of various functions produce equivalent results. This is crucial for maintaining correctness across different compute engines.

The `TestEngineResolution` class [tests/test_engine.py:31]() contains tests for the engine resolution logic and array compatibility checks:
*   `test_array_compatible_with_rust()` [tests/test_engine.py:32-70](): Verifies the behavior of `_engine.array_compatible_with_rust()` for different array dtypes, C/Fortran contiguity, and dimensions. It checks for supported cases, required conversions (e.g., `float32` to `float64`), and unsupported cases (e.g., `int64` to `float64` without safe casting).
*   `test_prepare_array_for_rust()` [tests/test_engine.py:72-82](): Tests `_engine.prepare_array_for_rust()` to ensure arrays are correctly converted to the target dtype or an error is raised for unsafe casts.
*   `test_prepare_flex_array_for_rust()` [tests/test_engine.py:84-118](): Checks the preparation of flexible arrays (scalars, 1D, 2D) for Rust, including dtype conversion and shape validation.
*   `test_global_rust_support_helpers()` [tests/test_engine.py:120-142](): Tests helper functions like `_engine.combine_rust_support()`, `_engine.non_neg_int_compatible_with_rust()`, and `_engine.unit_interval_compatible_with_rust()`.
*   `test_resolve_engine()` [tests/test_engine.py:144-155](): Verifies that `_engine.resolve_engine()` correctly selects "rust" or "numba" based on the `engine` argument and `RustSupport` status.

The `teardown_module()` function [tests/test_engine.py:26-28]() ensures that `vbt.settings` are reset and the engine cache is cleared after tests, preventing interference between test runs.

### Example of Equivalence Testing

While `tests/test_engine.py` primarily focuses on the engine resolution logic, other test files (e.g., `test_portfolio.py`, `test_indicators.py`) contain tests that implicitly or explicitly compare Numba and Rust outputs. These tests typically involve:
1.  Calling a function with `engine="numba"`.
2.  Calling the same function with `engine="rust"`.
3.  Comparing the results using `numpy.testing.assert_allclose` or custom comparison utilities like `record_arrays_close` [tests/utils.py]().

This rigorous testing ensures that despite different underlying implementations, the user-facing behavior and results remain consistent.

```mermaid
graph TD
    subgraph Python Layer
        A[vectorbt.portfolio.dispatch.py] --> B{resolve_engine};
        B -- "engine='numba'" --> C[vectorbt.portfolio.nb];
        B -- "engine='rust'" --> D[vectorbt_rust.portfolio];
    end

    subgraph Numba Engine
        C -- Numba Kernels --> E[Numba-compiled functions];
    end

    subgraph Rust Engine
        D -- PyO3 Bindings --> F[rust/src/portfolio.rs];
        F -- Rust Kernels --> G[Rust-compiled functions];
    end

    subgraph Testing
        H[tests/test_engine.py] --> B;
        H --> I[Equivalence Checks];
        E --> I;
        G --> I;
    end

    I -- "Asserts Numba == Rust" --> J[Test Pass/Fail];
```
Title: Portfolio Engine Dispatch and Testing Architecture
Sources: [vectorbt/portfolio/dispatch.py](), [vectorbt/_engine.py](), [rust/src/portfolio.rs](), [tests/test_engine.py]()

Sources:
[tests/test_engine.py:1-156]()
[rust/src/portfolio.rs:1-251]()
[vectorbt/portfolio/dispatch.py:1-231]()
[vectorbt/_engine.py:1-182]()
[vectorbt/labels/dispatch.py:1-198]()
[vectorbt/indicators/dispatch.py:1-208]()

---

# Page: Records and Analysis

# Records and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/portfolio/__init__.py](vectorbt/portfolio/__init__.py)
- [vectorbt/records/__init__.py](vectorbt/records/__init__.py)
- [vectorbt/records/base.py](vectorbt/records/base.py)

</details>



## Purpose and Scope

The Records and Analysis system provides the infrastructure for capturing, storing, and analyzing sparse event data generated during portfolio simulation. This includes orders, trades, positions, and drawdowns. Records offer a memory-efficient alternative to matrix representations, storing only the events that occurred rather than maintaining dense arrays with mostly empty values.

This page provides an overview of the records architecture. For specific topics, see:
- **[Records Base System](#6.1)** - Core `Records` class and `MappedArray` storage mechanism
- **[MappedArray Operations](#6.2)** - Operations on `MappedArray` instances
- **[Orders, Trades, and Positions](#6.3)** - Order execution records, trade lifecycle, and position analysis
- **[Drawdowns and Returns Analysis](#6.4)** - Drawdown analysis and comprehensive returns metrics

For information about generating these records through portfolio simulation, see **[Portfolio Simulation](#5)**.

**Sources:** [vectorbt/records/__init__.py:1-15](), [vectorbt/records/base.py:1-50]()

---

## Record Type Hierarchy

The records system is built on a class hierarchy with `Records` as the base class, providing common functionality for all record types.

### Class Hierarchy Diagram

```mermaid
graph TB
    Records["Records<br/>(base class)"]
    Orders["Orders<br/>(order records)"]
    Ranges["Ranges<br/>(range-based records)"]
    Trades["Trades<br/>(base for trades)"]
    EntryTrades["EntryTrades<br/>(entry-based)"]
    ExitTrades["ExitTrades<br/>(exit-based)"]
    Positions["Positions<br/>(aggregated trades)"]
    Drawdowns["Drawdowns<br/>(equity curves)"]
    
    MappedArray["MappedArray<br/>(field accessor)"]
    
    Records --> Orders
    Records --> Ranges
    Ranges --> Trades
    Ranges --> Drawdowns
    Trades --> EntryTrades
    Trades --> ExitTrades
    Trades --> Positions
    
    Records -.->|"uses for fields"| MappedArray
    
    style Records fill:#f9f9f9
    style MappedArray fill:#f9f9f9
```

**Key Classes:**

| Class | Location | Purpose |
|-------|----------|---------|
| `Records` | [vectorbt/records/base.py:444-865]() | Base class for all record types; provides mapping, filtering, and reduction operations |
| `MappedArray` | [vectorbt/records/mapped_array.py:405-1212]() | Efficient sparse data storage and operations on record fields |
| `Orders` | [vectorbt/portfolio/orders.py:180-417]() | Represents filled orders from simulation |
| `Ranges` | [vectorbt/generic/ranges.py]() | Base class for range-based records (trades, drawdowns) |
| `Trades` | [vectorbt/portfolio/trades.py:607-1275]() | Base class for trade records |
| `EntryTrades` | [vectorbt/portfolio/trades.py:1278-1393]() | Trades created from entry orders |
| `ExitTrades` | [vectorbt/portfolio/trades.py:1396-1491]() | Trades created from exit orders |
| `Positions` | [vectorbt/portfolio/trades.py:1491]() | Aggregated sequences of trades |
| `Drawdowns` | [vectorbt/generic/drawdowns.py:251-788]() | Drawdown periods extracted from time series |

**Sources:** [vectorbt/records/base.py:444-489](), [vectorbt/portfolio/trades.py:1-50](), [vectorbt/portfolio/orders.py:1-105](), [vectorbt/generic/drawdowns.py:1-165]()

---

## Data Flow: Simulation to Analysis

Records are generated during portfolio simulation and flow through a processing pipeline to enable analysis.

### Simulation to Analysis Pipeline

```mermaid
graph LR
    subgraph "Simulation Layer"
        SimEngine["simulate_nb<br/>simulate_from_signals_nb<br/>simulate_from_orders_nb"]
        OrderExec["execute_order_nb<br/>buy_nb / sell_nb"]
    end
    
    subgraph "Record Generation"
        OrderRecs["Order Records<br/>(order_records_nb)"]
        LogRecs["Log Records<br/>(log array)"]
        StateArrays["State Arrays<br/>(cash, value, position)"]
    end
    
    subgraph "Record Construction"
        BuildTrades["build_trades_nb<br/>(from orders)"]
        BuildPos["build_positions_nb<br/>(from trades)"]
    end
    
    subgraph "Record Objects"
        OrdersObj["Orders"]
        TradesObj["Trades<br/>(Entry/Exit)"]
        PositionsObj["Positions"]
        LogsObj["Logs"]
    end
    
    subgraph "Analysis Layer"
        MappedFields["MappedArray<br/>(per-field access)"]
        Stats["stats()<br/>(metrics calculation)"]
        Plots["plots()<br/>(visualization)"]
    end
    
    SimEngine --> OrderExec
    OrderExec --> OrderRecs
    OrderExec --> LogRecs
    OrderExec --> StateArrays
    
    OrderRecs --> BuildTrades
    BuildTrades --> BuildPos
    
    OrderRecs --> OrdersObj
    LogRecs --> LogsObj
    BuildTrades --> TradesObj
    BuildPos --> PositionsObj
    
    OrdersObj --> MappedFields
    TradesObj --> MappedFields
    PositionsObj --> MappedFields
    
    MappedFields --> Stats
    MappedFields --> Plots
```

**Key Steps:**

1. **Simulation Execution** - [vectorbt/portfolio/nb.py]() contains Numba-compiled simulation functions that execute the strategy row-by-row
2. **Order Recording** - Each filled order is appended to the order records array [vectorbt/portfolio/enums.py:order_dt]()
3. **Trade Construction** - `build_trades_nb` aggregates orders into entry/exit trades [vectorbt/portfolio/nb.py]()
4. **Position Construction** - `build_positions_nb` aggregates trades into positions [vectorbt/portfolio/nb.py]()
5. **Object Wrapping** - Raw record arrays are wrapped in `Records` subclasses with metadata [vectorbt/records/base.py:444-545]()
6. **Field Access** - Individual fields are accessed via `MappedArray` for efficient operations [vectorbt/records/mapped_array.py:405-434]()

**Sources:** [vectorbt/portfolio/trades.py:1-50](), [vectorbt/records/base.py:114-175](), [vectorbt/portfolio/orders.py:1-36]()

---

## Efficient Storage: MappedArray

Records use structured NumPy arrays for storage, with each field accessible as a `MappedArray` for efficient operations without expanding to dense matrices.

### MappedArray Architecture

```mermaid
graph TB
    subgraph "Record Storage"
        RecArr["records_arr<br/>(structured array)"]
        ColArr["col_arr<br/>(column indices)"]
        IdArr["id_arr<br/>(record IDs)"]
        IdxArr["idx_arr<br/>(timestamp indices)"]
    end
    
    subgraph "MappedArray Components"
        Values["mapped_arr<br/>(field values)"]
        ColMapper["ColumnMapper<br/>(column mapping)"]
    end
    
    subgraph "Operations"
        Reduce["reduce()<br/>(per-column aggregation)"]
        Apply["apply()<br/>(per-column transformation)"]
        Filter["apply_mask()<br/>(filtering)"]
        Expand["to_pd()<br/>(expand to DataFrame)"]
    end
    
    RecArr --> Values
    ColArr --> ColMapper
    IdArr --> Values
    IdxArr --> Values
    
    Values --> Reduce
    Values --> Apply
    Values --> Filter
    Values --> Expand
    
    ColMapper --> Reduce
    ColMapper --> Apply
```

**Storage Efficiency Example:**

Consider 100 trades across 3 strategies over 1000 time periods:
- **Matrix form**: 1000 rows × 3 columns × 10 fields = 30,000 values (mostly NaN)
- **Record form**: 100 records × 10 fields = 1,000 values (only actual events)

**Key Features:**

| Feature | Method | Description |
|---------|--------|-------------|
| **Mapping** | `map_field()` | Convert a record field to `MappedArray` [vectorbt/records/base.py:732-737]() |
| **Reduction** | `reduce()` | Aggregate values per column/group [vectorbt/records/mapped_array.py:716-789]() |
| **Application** | `apply()` | Transform values per column/group [vectorbt/records/mapped_array.py:694-714]() |
| **Filtering** | `apply_mask()` | Filter records by boolean mask [vectorbt/records/mapped_array.py:594-611]() |
| **Expansion** | `to_pd()` | Expand to pandas DataFrame (expensive) [vectorbt/records/mapped_array.py:652-692]() |

**Sources:** [vectorbt/records/base.py:1-50](), [vectorbt/records/mapped_array.py:1-355]()

---

## Record Field Configuration

Each record type has a field configuration defining the schema, data types, and metadata for each field.

### Field Configuration Structure

```mermaid
graph LR
    subgraph "Field Config"
        DType["dtype<br/>(NumPy dtype)"]
        Settings["settings dict"]
    end
    
    subgraph "Per-Field Settings"
        Name["name<br/>(array field name)"]
        Title["title<br/>(display name)"]
        Mapping["mapping<br/>(enum or index)"]
        Ignore["ignore<br/>(exclude from display)"]
    end
    
    Settings --> Name
    Settings --> Title
    Settings --> Mapping
    Settings --> Ignore
    
    DType --> Settings
```

**Example: Order Field Configuration**

The `Orders` class defines its schema in `orders_field_config` [vectorbt/portfolio/orders.py:123-147]():

```python
# order_dt dtype from vectorbt/portfolio/enums.py
order_dt = np.dtype([
    ('id', np.int64),
    ('col', np.int64),
    ('idx', np.int64),
    ('size', np.float64),
    ('price', np.float64),
    ('fees', np.float64),
    ('side', np.int64)
])
```

The configuration maps these fields to user-friendly names and behaviors:

| Field | Name | Title | Mapping | Description |
|-------|------|-------|---------|-------------|
| `id` | id | Order Id | - | Unique order identifier |
| `col` | col | Column | columns | Column index |
| `idx` | idx | Timestamp | index | Timestamp index |
| `size` | size | Size | - | Order size |
| `price` | price | Price | - | Execution price |
| `fees` | fees | Fees | - | Transaction fees |
| `side` | side | Side | OrderSide enum | Buy or Sell |

**Sources:** [vectorbt/portfolio/orders.py:123-173](), [vectorbt/records/base.py:467-489]()

---

## Record Types and Their Relationships

### Orders

`Orders` captures every filled order during simulation. Each order record contains execution details.

**Key Fields:** [vectorbt/portfolio/enums.py:order_dt]()
- `id`: Unique identifier
- `idx`: Timestamp of execution
- `size`: Quantity traded
- `price`: Execution price
- `fees`: Transaction costs
- `side`: Buy (0) or Sell (1)

**Filtering:** Orders can be filtered by side using attached properties [vectorbt/portfolio/orders.py:157-165]():
- `orders.buy` - Buy orders only
- `orders.sell` - Sell orders only

**Sources:** [vectorbt/portfolio/orders.py:1-106]()

### Trades

Trades aggregate orders into meaningful entry-exit pairs or partial positions.

**Trade Types:**

1. **Entry Trades** - Created from each opening order [vectorbt/portfolio/trades.py:24-36]()
   - Large buy + multiple sells = 1 entry trade with averaged exit info
   - Multiple buys + large sell = N entry trades with fractional exit info

2. **Exit Trades** - Created from each closing order [vectorbt/portfolio/trades.py:38-43]()
   - Multiple buys + large sell = 1 exit trade with averaged entry info
   - Large buy + multiple sells = N exit trades with fractional entry info

3. **Positions** - Sequences of entry or exit trades [vectorbt/portfolio/trades.py:45-50]()
   - Aggregates all trades that occur consecutively without reversing direction

**Key Fields:** [vectorbt/portfolio/enums.py:trade_dt]()
- Entry information: `entry_idx`, `entry_price`, `entry_fees`
- Exit information: `exit_idx`, `exit_price`, `exit_fees`
- Performance: `pnl`, `return`
- Metadata: `direction` (Long/Short), `status` (Open/Closed), `parent_id`

**Construction:** [vectorbt/portfolio/trades.py:1278-1491]()

**Sources:** [vectorbt/portfolio/trades.py:1-246]()

### Drawdowns

`Drawdowns` captures peak-to-valley-to-recovery sequences in equity curves.

**Key Fields:** [vectorbt/generic/enums.py:drawdown_dt]()
- `peak_idx`, `peak_val`: Highest point before decline
- `valley_idx`, `valley_val`: Lowest point during drawdown
- `end_idx`, `end_val`: Recovery point or current value
- `status`: Recovered (0) or Active (1)

**Generation:** Built from time series using `Drawdowns.from_ts()` [vectorbt/generic/drawdowns.py:288-300]()

**Sources:** [vectorbt/generic/drawdowns.py:1-165]()

---

## Analysis Capabilities

All record types support comprehensive analysis through standardized methods.

### Analysis Method Categories

```mermaid
graph TB
    RecordObject["Record Object<br/>(Orders/Trades/Positions)"]
    
    subgraph "Inspection"
        Records["records<br/>(raw DataFrame)"]
        Readable["records_readable<br/>(human-friendly)"]
        Count["count()<br/>(records per column)"]
    end
    
    subgraph "Field Access"
        MapField["map_field()<br/>(field to MappedArray)"]
        GetField["get_field_arr()<br/>(raw field array)"]
    end
    
    subgraph "Filtering"
        ApplyMask["apply_mask()<br/>(filter by condition)"]
        Filters["Attached filters<br/>(e.g., winning, losing)"]
    end
    
    subgraph "Statistics"
        Stats["stats()<br/>(summary statistics)"]
        Metrics["Custom metrics<br/>(via _metrics config)"]
    end
    
    subgraph "Visualization"
        Plots["plots()<br/>(interactive charts)"]
        Subplots["Custom subplots<br/>(via _subplots config)"]
    end
    
    RecordObject --> Records
    RecordObject --> Readable
    RecordObject --> Count
    RecordObject --> MapField
    RecordObject --> GetField
    RecordObject --> ApplyMask
    RecordObject --> Filters
    RecordObject --> Stats
    RecordObject --> Metrics
    RecordObject --> Plots
    RecordObject --> Subplots
```

**Sources:** [vectorbt/records/base.py:783-831](), [vectorbt/portfolio/trades.py:734-906]()

### Statistical Metrics

Record classes define metrics through the `_metrics` class attribute, which configures the `stats()` method output.

**Common Metrics Across Record Types:**

| Category | Metrics | Example Classes |
|----------|---------|----------------|
| **Temporal** | Start, End, Period | All records [vectorbt/records/base.py:799-826]() |
| **Count** | Total records, filtered counts | All records [vectorbt/records/base.py:820-824]() |
| **Performance** | Win rate, profit factor, expectancy, SQN | Trades [vectorbt/portfolio/trades.py:831-898]() |
| **Drawdown** | Max/avg drawdown, duration, recovery | Drawdowns [vectorbt/generic/drawdowns.py:489-621]() |
| **Order** | Size statistics, fee statistics, buy/sell counts | Orders [vectorbt/portfolio/orders.py:236-338]() |

**Trade-Specific Metrics Example:** [vectorbt/portfolio/trades.py:750-906]()
- `win_rate`: Percentage of profitable trades [vectorbt/portfolio/trades.py:679-687]()
- `profit_factor`: Ratio of gross profit to gross loss [vectorbt/portfolio/trades.py:690-704]()
- `expectancy`: Average profitability per trade [vectorbt/portfolio/trades.py:707-721]()
- `sqn`: System Quality Number [vectorbt/portfolio/trades.py:724-732]()

**Sources:** [vectorbt/records/base.py:799-831](), [vectorbt/portfolio/trades.py:750-906]()

### Grouping Support

Records support grouping operations, allowing analysis across multiple columns as if they were a single column.

**Grouping Methods:**

1. **At construction** - Pass `group_by` to `ArrayWrapper` [vectorbt/records/base.py:200-211]()
2. **Via regrouping** - Use `.regroup(group_by)` [vectorbt/records/base.py:212-220]()
3. **In operations** - Pass `group_by` to individual methods [vectorbt/records/base.py:221-229]()

**Example:** Analyzing combined performance of multiple strategies:
```python
# Individual strategies
trades.stats(column='strategy_a')

# Combined across strategies
trades.stats(group_by=['strategy_a', 'strategy_b'])
```

**Sources:** [vectorbt/records/base.py:193-242]()

---

## Integration with Portfolio

Records are automatically generated when creating a `Portfolio` instance and accessed as properties.

### Portfolio Record Properties

```mermaid
graph LR
    Portfolio["Portfolio instance"]
    
    subgraph "Record Properties"
        OrdersProp["orders"]
        LogsProp["logs"]
        EntryTradesProp["entry_trades"]
        ExitTradesProp["exit_trades"]
        TradesProp["trades"]
        PositionsProp["positions"]
    end
    
    subgraph "Construction Methods"
        FromOrders["from_orders()"]
        BuildTrades["Trades.from_orders()"]
        BuildPos["Positions.from_trades()"]
    end
    
    Portfolio --> OrdersProp
    Portfolio --> LogsProp
    Portfolio --> EntryTradesProp
    Portfolio --> ExitTradesProp
    Portfolio --> TradesProp
    Portfolio --> PositionsProp
    
    FromOrders --> OrdersProp
    OrdersProp --> BuildTrades
    BuildTrades --> EntryTradesProp
    BuildTrades --> ExitTradesProp
    BuildTrades --> TradesProp
    EntryTradesProp --> BuildPos
    ExitTradesProp --> BuildPos
    BuildPos --> PositionsProp
```

**Access Pattern:**

```python
# Create portfolio
pf = vbt.Portfolio.from_signals(close, entries, exits)

# Access records
orders = pf.orders          # Orders instance
trades = pf.trades          # Trades instance (entry-based by default)
entry_trades = pf.entry_trades  # EntryTrades instance
exit_trades = pf.exit_trades   # ExitTrades instance
positions = pf.positions     # Positions instance
logs = pf.logs              # Logs instance
```

**Sources:** [vectorbt/portfolio/base.py](), [vectorbt/portfolio/trades.py:35-50](), [vectorbt/portfolio/__init__.py:6-11]()

---

## Performance Considerations

### Memory Efficiency

Records are optimized for sparse data:

**Comparison for 1000 time periods, 10 strategies, 100 total trades:**

| Representation | Memory Usage | Access Pattern |
|----------------|--------------|----------------|
| Dense matrix | ~80 KB (10,000 elements) | Direct indexing |
| Records | ~8 KB (1,000 elements) | Via column mapping |
| **Savings** | **90%** | Minimal overhead |

### Operation Efficiency

Records avoid pandas overhead for many operations:

1. **Column-wise aggregation** - Uses Numba-compiled functions [vectorbt/records/nb.py]()
2. **Filtering** - Boolean mask on 1D array, not 2D DataFrame [vectorbt/records/base.py:699-705]()
3. **Field access** - Direct NumPy array access [vectorbt/records/base.py:645-647]()
4. **Grouping** - Column mapping without data duplication [vectorbt/records/col_mapper.py]()

**Trade-off:** Expansion to pandas (`to_pd()`) is expensive and should be used only when necessary [vectorbt/records/mapped_array.py:652-692]()

**Sources:** [vectorbt/records/base.py:1-50](), [vectorbt/records/mapped_array.py:1-100]()

---

## Summary

The Records and Analysis system provides:

1.  **Efficient Storage** - Sparse record arrays via `MappedArray` use 10-100x less memory than dense matrices
2.  **Type Hierarchy** - `Records` base class with specialized subclasses for orders, trades, positions, and drawdowns
3.  **Rich Analysis** - Built-in metrics, statistics, filtering, and visualization for all record types
4.  **Seamless Integration** - Automatic generation from portfolio simulation with property-based access
5.  **Flexible Grouping** - Multi-column analysis as single entities for portfolio-level metrics

**Next Steps:**
- **[Records Base System](#6.1)** - Deep dive into `Records` and `MappedArray` implementation
- **[MappedArray Operations](#6.2)** - Working with `MappedArray` for field extraction, masking, and reductions
- **[Orders, Trades, and Positions](#6.3)** - Detailed documentation of `Orders`, `Trades`, `EntryTrades`, `ExitTrades`, and `Positions`
- **[Drawdowns and Returns Analysis](#6.4)** - Comprehensive analysis of drawdowns and portfolio returns

**Sources:** [vectorbt/records/__init__.py:1-15](), [vectorbt/records/base.py:1-390](), [vectorbt/portfolio/trades.py:1-481]()

---

# Page: Records Base System

# Records Base System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_records.py](tests/test_records.py)
- [vectorbt/generic/decorators.py](vectorbt/generic/decorators.py)
- [vectorbt/generic/ranges.py](vectorbt/generic/ranges.py)
- [vectorbt/records/base.py](vectorbt/records/base.py)
- [vectorbt/records/col_mapper.py](vectorbt/records/col_mapper.py)
- [vectorbt/records/decorators.py](vectorbt/records/decorators.py)
- [vectorbt/records/nb.py](vectorbt/records/nb.py)

</details>



The Records Base System provides the foundation for storing and manipulating sparse event data in vectorbt. Records represent discrete events (such as orders, trades, or drawdowns) as structured NumPy arrays rather than dense matrices, enabling memory-efficient storage and processing of sparse information. This page covers the base `Records` class, field configuration system, and core operations. For working with mapped record fields, see [MappedArray Operations](#6.2). For specific record types like Orders and Trades, see [Orders, Trades, and Positions](#6.3).

## Purpose and Data Representation

Records solve the problem of representing complex, sparse information that would be wasteful to store in matrix form. Instead of creating multiple matrices for each attribute, records use structured NumPy arrays where each row represents a discrete event and each column represents a specific attribute.

### Records vs Matrices

The fundamental difference between matrices and records:

```
Matrix Representation (Dense):
         a     b
    0   1.0   5.0
    1   2.0   NaN
    2   NaN   7.0
    3   4.0   8.0

Record Representation (Sparse):
id  col  idx  value
0    0    0    1.0
1    0    1    2.0
2    0    3    4.0
3    1    0    5.0
4    1    2    7.0
5    1    3    8.0
```

**Diagram: Matrix to Records Transformation**

```mermaid
graph LR
    subgraph "Dense Matrix"
        M1["Matrix for attr1<br/>shape: (n_rows, n_cols)<br/>Many NaN values"]
        M2["Matrix for attr2<br/>shape: (n_rows, n_cols)<br/>Many NaN values"]
    end
    
    subgraph "Sparse Records"
        R["Structured Array<br/>fields: id, col, idx,<br/>attr1, attr2<br/>Only actual events"]
    end
    
    M1 -->|"Compress"| R
    M2 -->|"Compress"| R
    
    R -->|"expand_nb"| M1
    R -->|"expand_nb"| M2
```

Sources: [vectorbt/records/base.py:1-45]()

## Records Base Class

The `Records` class defined in [vectorbt/records/base.py:444-865]() wraps structured NumPy arrays and provides methods for mapping, filtering, and reducing operations.

### Core Components

**Diagram: Records Class Architecture**

```mermaid
graph TB
    subgraph "Records Class Structure"
        Records["Records<br/>vectorbt.records.base.Records"]
        
        subgraph "Required Components"
            Wrapper["ArrayWrapper<br/>index, columns, metadata"]
            RecordsArr["records_arr<br/>NumPy structured array<br/>dtype with named fields"]
            ColMapper["ColumnMapper<br/>maps records to columns"]
        end
        
        subgraph "Field System"
            FieldConfig["field_config<br/>Config dict defining fields"]
            FieldSettings["Field Settings<br/>name, title, mapping, etc"]
            BaseFields["Base Fields<br/>id, col, idx"]
        end
        
        subgraph "Operations"
            MapField["map_field()<br/>extract field as MappedArray"]
            Map["map()<br/>apply custom function"]
            Apply["apply()<br/>per-column processing"]
            ApplyMask["apply_mask()<br/>filter records"]
        end
    end
    
    Records --> Wrapper
    Records --> RecordsArr
    Records --> ColMapper
    Records --> FieldConfig
    
    FieldConfig --> FieldSettings
    FieldSettings --> BaseFields
    
    Records --> MapField
    Records --> Map
    Records --> Apply
    Records --> ApplyMask
    
    MapField --> MappedArray["MappedArray<br/>for further operations"]
```

Sources: [vectorbt/records/base.py:444-533](), [vectorbt/records/base.py:467-490]()

### Initialization and Configuration

The `Records` class requires three primary components:

| Component | Type | Purpose |
|-----------|------|---------|
| `wrapper` | `ArrayWrapper` | Metadata about index, columns, shape, frequency |
| `records_arr` | `np.ndarray` | Structured array with named fields containing record data |
| `col_mapper` | `ColumnMapper` | Maps record indices to column indices (created automatically if not provided) |

The initialization process validates that required fields exist in the structured array:

```python
# From vectorbt/records/base.py:501-532
def __init__(self,
             wrapper: ArrayWrapper,
             records_arr: tp.RecordArray,
             col_mapper: tp.Optional[ColumnMapper] = None,
             **kwargs) -> None:
    # Check fields exist
    records_arr = np.asarray(records_arr)
    checks.assert_not_none(records_arr.dtype.fields)
    
    # Validate against field config
    field_names = {
        dct.get('name', field_name)
        for field_name, dct in self.field_config.get('settings', {}).items()
    }
    dtype = self.field_config.get('dtype', None)
    if dtype is not None:
        for field in dtype.names:
            if field not in records_arr.dtype.names:
                if field not in field_names:
                    raise TypeError(f"Field '{field}' from {dtype} cannot be found")
```

Sources: [vectorbt/records/base.py:501-533]()

## Field Configuration System

The field configuration system allows defining, documenting, and customizing how record fields are interpreted and displayed. Each `Records` subclass defines a `_field_config` class attribute that specifies field properties.

### Base Field Configuration

The base `Records` class defines three essential fields in [vectorbt/records/base.py:467-490]():

| Field | Name | Purpose |
|-------|------|---------|
| `id` | `id` | Unique record identifier within column |
| `col` | `col` | Column index this record belongs to |
| `idx` | `idx` | Row index (timestamp) of the record |

**Diagram: Field Configuration Structure**

```mermaid
graph TB
    subgraph "Field Config Hierarchy"
        BaseConfig["Base _field_config<br/>Records class"]
        
        subgraph "Config Components"
            Dtype["dtype<br/>NumPy dtype for<br/>structured array"]
            Settings["settings dict<br/>per-field configuration"]
        end
        
        subgraph "Per-Field Settings"
            Name["name<br/>actual field name in array"]
            Title["title<br/>human-readable label"]
            Mapping["mapping<br/>value -> label (e.g., enum)"]
            Ignore["ignore<br/>hide in readable output"]
        end
        
        SubclassConfig["Subclass _field_config<br/>Orders, Trades, etc"]
        MergedConfig["Merged Config<br/>override_field_config decorator"]
    end
    
    BaseConfig --> Dtype
    BaseConfig --> Settings
    
    Settings --> Name
    Settings --> Title
    Settings --> Mapping
    Settings --> Ignore
    
    SubclassConfig -.->|"overrides"| BaseConfig
    SubclassConfig --> MergedConfig
    BaseConfig --> MergedConfig
```

Sources: [vectorbt/records/base.py:467-490](), [vectorbt/records/base.py:417-438]()

### Field Settings

Each field in the `settings` dictionary can define:

| Setting | Type | Purpose |
|---------|------|---------|
| `name` | `str` | Actual field name in the structured array (may differ from key) |
| `title` | `str` | Human-readable title for display in `records_readable` |
| `mapping` | `str` or `dict` | Maps values to labels (`'index'`, `'columns'`, or enum/dict) |
| `ignore` | `bool` | If True, field is excluded from `records_readable` |

Example from [vectorbt/records/base.py:467-490]():

```python
_field_config: tp.ClassVar[Config] = Config(
    dict(
        dtype=None,  # Can specify NumPy dtype
        settings=dict(
            id=dict(
                name='id',
                title='Id'
            ),
            col=dict(
                name='col',
                title='Column',
                mapping='columns'  # Maps to column labels
            ),
            idx=dict(
                name='idx',
                title='Timestamp',
                mapping='index'  # Maps to index labels
            )
        )
    ),
    readonly=True,
    as_attrs=False
)
```

Sources: [vectorbt/records/base.py:467-490]()

### Overriding Field Configuration

Subclasses can override field configuration using the `@override_field_config` decorator. This merges the subclass configuration with all parent configurations:

**Diagram: Field Config Override Flow**

```mermaid
graph TB
    subgraph "Override Process"
        Base["Records._field_config<br/>id, col, idx fields"]
        
        Subclass1["Orders._field_config<br/>adds: size, price, fees, side"]
        
        Subclass2["Custom._field_config<br/>renames: my_id, my_col"]
        
        Decorator["@override_field_config<br/>decorator"]
        
        Merged["Final field_config<br/>all fields combined"]
    end
    
    Base --> Decorator
    Subclass1 --> Decorator
    Subclass2 --> Decorator
    
    Decorator --> Merged
    
    Merged --> Applied["Applied to class<br/>accessible via .field_config"]
```

Example from [vectorbt/records/base.py:330-389]():

```python
from vectorbt.records.decorators import override_field_config

my_dt = np.dtype([
    ('my_id', np.int64),
    ('my_col', np.int64),
    ('my_idx', np.int64)
])

my_fields_config = dict(
    dtype=my_dt,
    settings=dict(
        id=dict(name='my_id'),  # Remap 'id' to 'my_id' field
        col=dict(name='my_col'),
        idx=dict(name='my_idx')
    )
)

@override_field_config(my_fields_config)
class MyRecords(vbt.Records):
    pass
```

Sources: [vectorbt/records/base.py:322-389]()

## Integration with ArrayWrapper

Records are tightly integrated with `ArrayWrapper` to maintain consistency with pandas index and columns.

**Diagram: Records and ArrayWrapper Relationship**

```mermaid
graph TB
    subgraph "ArrayWrapper Integration"
        AW["ArrayWrapper<br/>index, columns, ndim,<br/>freq, grouper"]
        
        Records["Records<br/>structured array"]
        
        subgraph "Indexing Support"
            IdxFunc["indexing_func()<br/>pandas-style indexing"]
            GetByCol["get_by_col_idxs()<br/>filter by column"]
        end
        
        subgraph "Wrapping Results"
            WrapReduced["wrap_reduced()<br/>reduce to Series"]
            Wrap["wrap()<br/>expand to DataFrame"]
        end
        
        ColMapper["ColumnMapper<br/>col_arr -> columns<br/>grouping support"]
    end
    
    AW --> Records
    Records --> ColMapper
    ColMapper --> AW
    
    Records --> IdxFunc
    Records --> GetByCol
    
    IdxFunc --> AW
    GetByCol --> ColMapper
    
    Records --> WrapReduced
    Records --> Wrap
    
    WrapReduced --> AW
    Wrap --> AW
```

Sources: [vectorbt/records/base.py:399-400](), [vectorbt/base/array_wrapper.py:109-160]()

### Indexing Records

Records support pandas-style indexing that filters the underlying record array. The `indexing_func` method in [vectorbt/records/base.py:559-573]() handles this:

```python
def indexing_func(self: RecordsT, pd_indexing_func: tp.PandasIndexingFunc, 
                  **kwargs) -> RecordsT:
    """Perform indexing on `Records`."""
    new_wrapper, new_records_arr, _, _ = self.indexing_func_meta(
        pd_indexing_func, **kwargs)
    return self.replace(
        wrapper=new_wrapper,
        records_arr=new_records_arr
    )
```

The process:
1. `indexing_func_meta` uses `ArrayWrapper.indexing_func_meta` to determine which columns are selected
2. `get_by_col_idxs` filters records to only those belonging to selected columns
3. A new `Records` instance is returned with updated wrapper and filtered records

Sources: [vectorbt/records/base.py:559-573](), [vectorbt/records/base.py:547-558]()

### ColumnMapper

The `ColumnMapper` class (defined in [vectorbt/records/col_mapper.py]()) provides efficient mapping between record indices and column indices. It supports:

- **`col_arr`**: The raw column array of the records [vectorbt/records/col_mapper.py:48-50]().
- **`col_range`**: A 2D array where each row represents `[start_idx, end_idx]` for a column in the sorted `col_arr` [vectorbt/records/col_mapper.py:63-68](). This is faster for sorted data. The Numba kernel `col_range_nb` [vectorbt/records/nb.py:29-52]() computes this.
- **`col_map`**: A tuple `(col_idxs_out, col_lens_out)` where `col_idxs_out` contains all record indices segmented by column, and `col_lens_out` contains the count of records per column [vectorbt/records/col_mapper.py:80-85](). This is more flexible for unsorted data. The Numba kernel `col_map_nb` [vectorbt/records/nb.py:101-120]() computes this.
- **Grouping support**: Methods like `get_col_arr` [vectorbt/records/col_mapper.py:53-60](), `get_col_range` [vectorbt/records/col_mapper.py:70-79](), and `get_col_map` [vectorbt/records/col_mapper.py:87-96]() allow retrieving column mappings considering `group_by` arguments.
- **Sorting check**: `is_sorted` [vectorbt/records/col_mapper.py:98-102]() uses `is_col_sorted_nb` [vectorbt/records/nb.py:171-177]() to check if the column array is sorted.

The `ColumnMapper` automatically decides whether to use `col_range` or `col_map` for selection based on whether the `col_arr` is sorted [vectorbt/records/col_mapper.py:33-40](). Numba kernels `col_range_select_nb` [vectorbt/records/nb.py:55-76]() and `col_map_select_nb` [vectorbt/records/nb.py:123-143]() handle the actual selection logic.

Sources: [vectorbt/records/base.py:404](), [vectorbt/records/base.py:597-602](), [vectorbt/records/col_mapper.py](), [vectorbt/records/nb.py:29-177]()

## Mapping Operations

Records provide multiple ways to map the structured array to `MappedArray` objects for analysis.

**Diagram: Mapping Operations Flow**

```mermaid
graph LR
    subgraph "Records to MappedArray"
        Records["Records<br/>structured array<br/>id, col, idx, fields"]
        
        subgraph "Mapping Methods"
            MapField["map_field(field)<br/>extract single field"]
            Map["map(func_nb, *args)<br/>apply custom function"]
            MapArray["map_array(arr)<br/>convert array to MappedArray"]
            Apply["apply(func_nb, *args)<br/>per-column processing"]
        end
        
        MappedArray["MappedArray<br/>mapped_arr, col_arr,<br/>id_arr, idx_arr"]
        
        subgraph "Further Operations"
            Reduce["reduce()<br/>aggregate by column"]
            Filter["apply_mask()<br/>filter elements"]
            ToPd["to_pd()<br/>expand to DataFrame"]
        end
    end
    
    Records --> MapField
    Records --> Map
    Records --> MapArray
    Records --> Apply
    
    MapField --> MappedArray
    Map --> MappedArray
    MapArray --> MappedArray
    Apply --> MappedArray
    
    MappedArray --> Reduce
    MappedArray --> Filter
    MappedArray --> ToPd
```

Sources: [vectorbt/records/base.py:751-844]()

### map_field

The `map_field` method in [vectorbt/records/base.py:751-771]() extracts a single field from the records array as a `MappedArray`:

```python
def map_field(self, field: str, **kwargs) -> MappedArray:
    """Map a record field.
    
    Returns a MappedArray with:
    - mapped_arr: the field values
    - col_arr: column indices from records
    - id_arr: record IDs
    - idx_arr: row indices (if 'idx' field exists)
    """
    field_arr = self.get_field_arr(field)
    return self.map_array(field_arr, **kwargs)
```

This is the most common way to work with record data, as it preserves the sparse structure while making individual fields accessible.

Sources: [vectorbt/records/base.py:751-771]()

### map

The `map` method in [vectorbt/records/base.py:773-806]() applies a Numba-compiled function to each record:

```python
@njit
def power_map_nb(record, pow):
    return record.some_field ** pow

# Apply function
mapped = records.map(power_map_nb, 2)
```

The function receives the entire record as a structured type and can access any field. The result is a `MappedArray` with the computed values.

Sources: [vectorbt/records/base.py:773-806]()

### apply

The `apply` method in [vectorbt/records/base.py:808-844]() processes records per column or group:

```python
@njit
def cumsum_apply_nb(records):
    return np.cumsum(records.some_field)

# Per-column cumsum
mapped = records.apply(cumsum_apply_nb)

# Per-group cumsum
mapped = records.apply(cumsum_apply_nb, 
                      group_by=group_by, 
                      apply_per_group=True)
```

This is useful for operations that need to see all records in a column/group together, such as cumulative calculations or ranking.

Sources: [vectorbt/records/base.py:808-844]()

## Filtering and Selection

Records can be filtered using masks to select subsets of records.

### apply_mask

The `apply_mask` method in [vectorbt/records/base.py:846-865]() filters records based on a boolean array:

```python
# Filter records
mask = records.values['some_field'] > threshold
filtered = records.apply_mask(mask)

# Count remaining records per column
filtered.count()
```

The mask must have the same length as the records array. After filtering, the resulting `Records` instance contains only records where the mask is `True`.

Sources: [vectorbt/records/base.py:846-865]()

### Filtering by Column

The `get_by_col_idxs` method in [vectorbt/records/base.py:547-558]() efficiently filters records to specific columns:

```python
# Get records for columns [0, 2]
col_idxs = np.array([0, 2])
filtered_arr = records.get_by_col_idxs(col_idxs)
```

This uses either range-based selection (if records are sorted) or map-based selection via `ColumnMapper`.

Sources: [vectorbt/records/base.py:547-558]()

## Records Access Patterns

**Diagram: Common Records Usage Patterns**

```mermaid
graph TB
    subgraph "Usage Patterns"
        Create["Create Records<br/>Records(wrapper, records_arr)"]
        
        subgraph "Access Raw Data"
            Values["records.values<br/>structured array"]
            FieldArr["records.get_field_arr('field')<br/>1D array"]
            RecordDF["records.records<br/>pandas DataFrame"]
            Readable["records.records_readable<br/>formatted DataFrame"]
        end
        
        subgraph "Map to MappedArray"
            MF["records.map_field('field')"]
            M["records.map(func_nb)"]
            A["records.apply(func_nb)"]
        end
        
        subgraph "Filter"
            Mask["records.apply_mask(mask)"]
            Index["records['column']<br/>records.iloc[...]"]
        end
        
        subgraph "Reduce"
            Count["records.count()"]
            Reduce["mapped_array.reduce(func_nb)"]
            Stats["records.stats()"]
        end
    end
    
    Create --> Values
    Create --> FieldArr
    Create --> RecordDF
    Create --> Readable
    
    Create --> MF
    Create --> M
    Create --> A
    
    Create --> Mask
    Create --> Index
    
    MF --> Reduce
    M --> Reduce
    A --> Reduce
    
    Create --> Count
    Create --> Stats
```

Sources: [vectorbt/records/base.py:574-628]()

## Extending Records

To create custom record types, subclass `Records` and define field configuration.

### Extension Pattern

**Diagram: Records Extension Pattern**

```mermaid
graph TB
    subgraph "Extension Steps"
        Step1["1. Define NumPy dtype<br/>with required fields"]
        Step2["2. Create field_config dict<br/>map fields, titles, mappings"]
        Step3["3. Apply @override_field_config<br/>decorator to class"]
        Step4["4. Optionally override methods<br/>for custom behavior"]
        
        subgraph "Result"
            NewClass["Custom Records Class<br/>with merged field config"]
            NewMethods["Custom properties/methods<br/>using record fields"]
        end
    end
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    
    Step4 --> NewClass
    Step4 --> NewMethods
    
    NewClass --> Usage["Usage:<br/>custom_records = CustomRecords(...)<br/>custom_records.custom_field.mean()"]
```

Example from Orders class in [vectorbt/portfolio/orders.py:123-186]():

```python
from vectorbt.records.decorators import override_field_config
from vectorbt.portfolio.enums import order_dt, OrderSide

# 1. Define dtype
order_dt = np.dtype([
    ('id', np.int64),
    ('col', np.int64),
    ('idx', np.int64),
    ('size', np.float64),
    ('price', np.float64),
    ('fees', np.float64),
    ('side', np.int64)
])

# 2. Create field config
orders_field_config = Config(
    dict(
        dtype=order_dt,
        settings=dict(
            id=dict(title='Order Id'),
            size=dict(title='Size'),
            price=dict(title='Price'),
            fees=dict(title='Fees'),
            side=dict(
                title='Side',
                mapping=OrderSide  # Enum mapping
            )
        )
    )
)

# 3. Apply decorator
@override_field_config(orders_field_config)
class Orders(Records):
    pass
```

Sources: [vectorbt/portfolio/orders.py:123-186](), [vectorbt/records/decorators.py:override_field_config]()

### Field Attachment

The `@attach_fields` decorator can automatically generate filter properties and mapped field accessors. From [vectorbt/portfolio/orders.py:157-165]():

```python
orders_attach_field_config = Config(
    dict(
        side=dict(
            attach_filters=True  # Creates .buy and .sell properties
        )
    )
)

@attach_fields(orders_attach_field_config)
@override_field_config(orders_field_config)
class Orders(Records):
    pass

# Usage:
orders.buy  # Returns filtered Orders with side == OrderSide.Buy
orders.sell # Returns filtered Orders with side == OrderSide.Sell
```

Sources: [vectorbt/portfolio/orders.py:157-165](), [vectorbt/records/decorators.py:attach_fields]()

## Key Classes and Methods Summary

| Class/Method | Location | Purpose |
|--------------|----------|---------|
| `Records` | [vectorbt/records/base.py:444]() | Base class for record arrays |
| `Records.__init__` | [vectorbt/records/base.py:501]() | Initialize with wrapper and records array |
| `Records.map_field` | [vectorbt/records/base.py:751]() | Extract field as MappedArray |
| `Records.map` | [vectorbt/records/base.py:773]() | Apply function to each record |
| `Records.apply` | [vectorbt/records/base.py:808]() | Process records per column |
| `Records.apply_mask` | [vectorbt/records/base.py:846]() | Filter records by boolean mask |
| `Records.get_field_arr` | [vectorbt/records/base.py:646]() | Get field as NumPy array |
| `Records.indexing_func` | [vectorbt/records/base.py:559]() | Pandas-style indexing |
| `@override_field_config` | [vectorbt/records/decorators.py:20-56]() | Merge field configurations |
| `@attach_fields` | [vectorbt/records/decorators.py:58-152]() | Generate field accessors |
| `ColumnMapper` | [vectorbt/records/col_mapper.py:13]() | Map records to columns |
| `col_range_nb` | [vectorbt/records/nb.py:29]() | Numba kernel to build column range for sorted `col_arr` |
| `col_range_select_nb` | [vectorbt/records/nb.py:55]() | Numba kernel to select records using `col_range` |
| `col_map_nb` | [vectorbt/records/nb.py:101]() | Numba kernel to build column map for unsorted `col_arr` |
| `col_map_select_nb` | [vectorbt/records/nb.py:123]() | Numba kernel to select records using `col_map` |
| `is_col_sorted_nb` | [vectorbt/records/nb.py:171]() | Numba kernel to check if `col_arr` is sorted |

Sources: [vectorbt/records/base.py:444-865](), [vectorbt/records/decorators.py](), [vectorbt/records/col_mapper.py](), [vectorbt/records/nb.py]()

---

# Page: MappedArray Operations

# MappedArray Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_records.py](tests/test_records.py)
- [vectorbt/generic/accessors.py](vectorbt/generic/accessors.py)
- [vectorbt/records/mapped_array.py](vectorbt/records/mapped_array.py)
- [vectorbt/records/nb.py](vectorbt/records/nb.py)

</details>



## Purpose and Scope

This page documents the `MappedArray` class and its operations for efficiently working with sparse record data. `MappedArray` represents a one-dimensional array of values extracted from records (such as order sizes, trade PnLs, or any field) along with mapping information that associates each value with a specific column and optionally an index position. This sparse representation avoids the memory overhead of expanding records into full matrices.

For information about the Records system that produces MappedArray instances, see [Records Base System](#6.1). For specific record types like Orders, Trades, and Positions, see [Orders, Trades, and Positions](#6.3).

---

## System Overview

The following diagram shows how MappedArray fits into the records processing pipeline:

### MappedArray in the Records Pipeline

```mermaid
graph TB
    Records["Records<br/>(records_arr)"]
    MapField["map_field()<br/>Extract field"]
    Map["map()<br/>Custom function"]
    MapArray["map_array()<br/>From array"]
    
    MappedArray["MappedArray<br/>(mapped_arr, col_arr,<br/>id_arr, idx_arr)"]
    
    Operations["Operations"]
    Reduce["reduce()<br/>mean, sum, etc."]
    Apply["apply()<br/>Per column/group"]
    Filter["apply_mask()<br/>Filter elements"]
    Sort["sort()<br/>Order records"]
    
    Expand["to_pd()<br/>Expand to DataFrame"]
    Operators["Operators<br/>+, -, *, /, etc."]
    
    Records --> MapField
    Records --> Map
    Records --> MapArray
    
    MapField --> MappedArray
    Map --> MappedArray
    MapArray --> MappedArray
    
    MappedArray --> Operations
    Operations --> Reduce
    Operations --> Apply
    Operations --> Filter
    Operations --> Sort
    Operations --> Expand
    Operations --> Operators
```

**Sources:** [vectorbt/records/mapped_array.py:405-484](), [vectorbt/records/base.py:748-828]()

---

## Core Data Structure

A `MappedArray` instance stores the following arrays:

| Array | Type | Description |
|-------|------|-------------|
| `mapped_arr` | 1D array | The actual values extracted from records |
| `col_arr` | 1D integer array | Column index for each value |
| `id_arr` | 1D integer array | Record ID for each value (default: sequential) |
| `idx_arr` | 1D integer array (optional) | Row/timestamp index for each value |
| `wrapper` | ArrayWrapper | Metadata about columns and index |

All arrays have the same length, representing the number of mapped values.

**Sources:** [vectorbt/records/mapped_array.py:409-434]()

---

## Creating MappedArray Instances

### From Records.map_field()

The most common way to create a MappedArray is by extracting a field from Records:

```python
# Extract 'size' field from order records
sizes = orders.map_field('size')
# Returns MappedArray with size values
```

The `map_field` method in Records automatically creates the MappedArray with proper column and index mapping.

**Sources:** [vectorbt/records/base.py:748-788]()

### From Records.map()

For custom transformations, use `Records.map()` with a Numba-compiled function:

```python
@njit
def power_map_nb(record, pow):
    return record.some_field ** pow

# Apply custom function to each record
powered = records.map(power_map_nb, 2)
```

The map function receives each record individually and returns a single value.

**Sources:** [vectorbt/records/base.py:789-824](), [vectorbt/records/nb.py:277-286]()

### From Records.map_array()

To convert an existing array into a MappedArray with the same structure as records:

```python
# Pre-computed array with same length as records
custom_values = np.array([...])
mapped = records.map_array(custom_values)
```

**Sources:** [vectorbt/records/base.py:826-850]()

---

## Mapping Operations

### Mapping Architecture

```mermaid
graph LR
    subgraph "Input"
        MappedArr["MappedArray<br/>values, col_arr"]
    end
    
    subgraph "Mapping Functions"
        MapToMask["map_to_mask()<br/>inout_map_func_nb"]
        Apply["apply()<br/>apply_func_nb"]
    end
    
    subgraph "Column Grouping"
        ColMap["ColumnMapper<br/>col_map, col_lens"]
    end
    
    subgraph "Numba Core"
        MaskNb["mapped_to_mask_nb()<br/>nb.py"]
        ApplyNb["apply_on_mapped_nb()<br/>nb.py"]
    end
    
    subgraph "Output"
        NewMapped["MappedArray<br/>(transformed)"]
        Mask["Boolean mask<br/>(filtering)"]
    end
    
    MappedArr --> MapToMask
    MappedArr --> Apply
    
    MapToMask --> ColMap
    Apply --> ColMap
    
    ColMap --> MaskNb
    ColMap --> ApplyNb
    
    MaskNb --> Mask
    ApplyNb --> NewMapped
```

**Sources:** [vectorbt/records/mapped_array.py:613-714](), [vectorbt/records/nb.py:196-252]()

### map_to_mask()

Convert mapped values to a boolean mask based on a condition:

```python
# Create mask for top N elements per column
mask = mapped_array.map_to_mask(nb.top_n_inout_map_nb, n=5)
```

The `inout_map_func_nb` should accept: `(inout, idxs, col, mapped_arr, *args)` and modify `inout` in place.

**Sources:** [vectorbt/records/mapped_array.py:613-619](), [vectorbt/records/nb.py:196-228]()

### apply()

Apply a function per column or group, returning a new MappedArray:

```python
@njit
def cumsum_apply_nb(idxs, col, values):
    return np.cumsum(values)

# Apply cumsum within each column
cumulative = mapped_array.apply(cumsum_apply_nb)

# Apply per group
cumulative_grouped = mapped_array.apply(
    cumsum_apply_nb, 
    group_by=group_by, 
    apply_per_group=True
)
```

The function receives: `(idxs, col, values, *args)` where `idxs` are the record indices and `values` are the mapped values for that column.

**Sources:** [vectorbt/records/mapped_array.py:694-714](), [vectorbt/records/nb.py:232-252]()

---

## Reducing Operations

### Reduction Flow

```mermaid
graph TB
    subgraph "Input"
        MA["MappedArray"]
        GroupBy["group_by<br/>(optional)"]
    end
    
    subgraph "Column Mapping"
        GetColMap["col_mapper.get_col_map()"]
    end
    
    subgraph "Numba Reduction"
        FlatReduce["flat_reduce_grouped_nb()<br/>flatten=True"]
        Reduce["reduce_grouped_nb()<br/>flatten=False"]
        ReduceArray["reduce_to_array_nb()<br/>returns_array=True"]
    end
    
    subgraph "Output Processing"
        WrapReduced["wrapper.wrap_reduced()"]
    end
    
    subgraph "Result"
        Series["Series<br/>(per column/group)"]
        DataFrame["DataFrame<br/>(returns_array=True)"]
    end
    
    MA --> GetColMap
    GroupBy --> GetColMap
    
    GetColMap --> FlatReduce
    GetColMap --> Reduce
    GetColMap --> ReduceArray
    
    FlatReduce --> WrapReduced
    Reduce --> WrapReduced
    ReduceArray --> WrapReduced
    
    WrapReduced --> Series
    WrapReduced --> DataFrame
```

**Sources:** [vectorbt/records/mapped_array.py:716-779](), [vectorbt/generic/accessors.py:666-778]()

### reduce()

The `reduce` method aggregates values per column or group using a custom function:

```python
@njit
def mean_reduce_nb(col, values):
    return np.nanmean(values)

# Reduce per column
result = mapped_array.reduce(mean_reduce_nb)

# Reduce per group
result_grouped = mapped_array.reduce(mean_reduce_nb, group_by=group_by)

# Return array of values
@njit
def min_max_reduce_nb(col, values):
    return np.array([np.min(values), np.max(values)])

result_array = mapped_array.reduce(
    min_max_reduce_nb,
    returns_array=True,
    name_or_index=['min', 'max']
)
```

**Key Parameters:**
- `reduce_func_nb`: Numba function `(col, values, *args) -> scalar or array`
- `returns_array`: If True, function returns array instead of scalar
- `returns_idx`: If True, returned values are indices (will be mapped to labels)
- `flatten`: If True with grouping, flatten arrays before reducing
- `group_by`: Grouping specification

**Sources:** [vectorbt/records/mapped_array.py:716-779]()

### Built-in Reducers

MappedArray provides convenience methods wrapping `reduce()`:

| Method | Description | Equivalent |
|--------|-------------|------------|
| `mean()` | Average of values | `reduce(lambda col, a: np.nanmean(a))` |
| `median()` | Median of values | `reduce(lambda col, a: np.nanmedian(a))` |
| `min()` | Minimum value | `reduce(lambda col, a: np.nanmin(a))` |
| `max()` | Maximum value | `reduce(lambda col, a: np.nanmax(a))` |
| `std()` | Standard deviation | `reduce(lambda col, a: np.nanstd(a, ddof))` |
| `sum()` | Sum of values | `reduce(lambda col, a: np.nansum(a))` |
| `count()` | Count of values | `reduce(lambda col, a: len(a))` |
| `idxmin()` | Index of minimum | `reduce(..., returns_idx=True)` |
| `idxmax()` | Index of maximum | `reduce(..., returns_idx=True)` |

**Sources:** [vectorbt/records/mapped_array.py:781-901]()

---

## Filtering and Selection

### Filtering Methods

```mermaid
graph TB
    subgraph "Filtering Operations"
        ApplyMask["apply_mask()<br/>Filter by boolean"]
        TopN["top_n()<br/>Select largest N"]
        BottomN["bottom_n()<br/>Select smallest N"]
    end
    
    subgraph "Mask Generation"
        CustomMask["Custom boolean array"]
        TopNMask["top_n_mask()"]
        BottomNMask["bottom_n_mask()"]
    end
    
    subgraph "Numba Processing"
        TopNInout["top_n_inout_map_nb()"]
        BottomNInout["bottom_n_inout_map_nb()"]
    end
    
    subgraph "Result"
        FilteredMA["Filtered MappedArray<br/>(subset of records)"]
    end
    
    CustomMask --> ApplyMask
    TopNMask --> TopN
    BottomNMask --> BottomN
    
    TopNInout --> TopNMask
    BottomNInout --> BottomNMask
    
    ApplyMask --> FilteredMA
    TopN --> FilteredMA
    BottomN --> FilteredMA
```

**Sources:** [vectorbt/records/mapped_array.py:594-639](), [vectorbt/records/nb.py:218-228]()

### apply_mask()

Filter elements by a boolean mask:

```python
# Create mask (same length as mapped_array)
mask = mapped_array.values > threshold

# Apply filter
filtered = mapped_array.apply_mask(mask)

# The filtered MappedArray has fewer elements
```

**Sources:** [vectorbt/records/mapped_array.py:594-611]()

### top_n() and bottom_n()

Select the top or bottom N elements per column or group:

```python
# Get top 5 trades by PnL in each column
top_trades = trades.pnl.top_n(5)

# Get bottom 3 per group
bottom_trades = trades.pnl.bottom_n(3, group_by=group_by)
```

These use `np.argsort` internally via `top_n_inout_map_nb` and `bottom_n_inout_map_nb`.

**Sources:** [vectorbt/records/mapped_array.py:622-639](), [vectorbt/records/nb.py:218-228]()

---

## Sorting Operations

### sort()

Sort the mapped array by column (primary) and optionally by ID (secondary):

```python
# Sort by column only
sorted_ma = mapped_array.sort()

# Sort by column and ID
sorted_ma = mapped_array.sort(incl_id=True)

# Check if already sorted
if not mapped_array.is_sorted():
    mapped_array = mapped_array.sort()
```

Sorting is important for certain operations that assume sorted input. The `is_sorted()` method checks the current state.

**Sources:** [vectorbt/records/mapped_array.py:563-592](), [vectorbt/records/nb.py:173-189]()

---

## Expansion and Conversion

### Expansion Architecture

```mermaid
graph TB
    subgraph "MappedArray State"
        Mapped["MappedArray<br/>mapped_arr, col_arr,<br/>idx_arr"]
        Expandable["is_expandable()"]
    end
    
    subgraph "Expansion Modes"
        Expand["to_pd()<br/>ignore_index=False"]
        Stack["to_pd()<br/>ignore_index=True"]
    end
    
    subgraph "Numba Core"
        ExpandNb["expand_mapped_nb()<br/>Use idx_arr"]
        StackNb["stack_expand_mapped_nb()<br/>Stack values"]
    end
    
    subgraph "Conflict Checking"
        MultipleValues["Check for position conflicts"]
    end
    
    subgraph "Output"
        DataFrame["DataFrame/Series<br/>(full matrix)"]
    end
    
    Mapped --> Expandable
    Expandable --> Expand
    Mapped --> Stack
    
    Expand --> MultipleValues
    MultipleValues -->|No conflicts| ExpandNb
    MultipleValues -->|Has conflicts| Stack
    
    Stack --> StackNb
    
    ExpandNb --> DataFrame
    StackNb --> DataFrame
```

**Sources:** [vectorbt/records/mapped_array.py:642-692](), [vectorbt/records/nb.py:292-372]()

### to_pd()

Expand the mapped array to a pandas Series or DataFrame:

```python
# Standard expansion (requires idx_arr and no conflicts)
df = mapped_array.to_pd()

# Ignore index and stack values
stacked = mapped_array.to_pd(ignore_index=True)

# With grouping
grouped_df = mapped_array.to_pd(group_by=group_by)
```

**Key Points:**
- Without `ignore_index=True`, requires `idx_arr` to be provided
- Will raise error if multiple values point to the same (row, column) position
- Use `is_expandable()` to check if expansion without `ignore_index` is possible
- `ignore_index=True` stacks all values vertically, creating new integer index

**Sources:** [vectorbt/records/mapped_array.py:652-692]()

### is_expandable()

Check if the mapped array can be expanded without position conflicts:

```python
if mapped_array.is_expandable():
    df = mapped_array.to_pd()
else:
    df = mapped_array.to_pd(ignore_index=True)
```

**Sources:** [vectorbt/records/mapped_array.py:642-650](), [vectorbt/records/nb.py:292-301]()

---

## Operators

### Operator Support

MappedArray supports standard arithmetic and comparison operators:

```mermaid
graph LR
    subgraph "Binary Operators"
        Add["+"]
        Sub["-"]
        Mul["*"]
        Div["/"]
        Pow["**"]
        Mod["%"]
    end
    
    subgraph "Comparison"
        Eq["=="]
        Ne["!="]
        Lt["<"]
        Le["<="]
        Gt[">"]
        Ge[">="]
    end
    
    subgraph "Logical"
        And["&"]
        Or["|"]
        Xor["^"]
    end
    
    subgraph "Unary"
        Neg["-x"]
        Pos["+x"]
        Abs["abs(x)"]
    end
    
    subgraph "Implementation"
        Combine["combine_mapped_with_other()"]
    end
    
    Add --> Combine
    Sub --> Combine
    Mul --> Combine
    Eq --> Combine
    Lt --> Combine
    And --> Combine
    Neg --> Combine
```

**Sources:** [vectorbt/records/mapped_array.py:386-405]()

### Usage Examples

```python
# Arithmetic operations
doubled = mapped_array * 2
offset = mapped_array + 10
ratio = mapped_array / other_mapped_array

# Comparison
mask = mapped_array > threshold
equals = mapped_array == value

# Logical operations (on boolean mapped arrays)
combined = mask1 & mask2

# Unary operations
negated = -mapped_array
absolute = abs(mapped_array)
```

**Important Notes:**
- When combining two MappedArrays, their `id_arr` and `col_arr` must match
- MappedArray should be the left operand when combining with NumPy arrays
- Operations return new MappedArray instances with transformed values

**Sources:** [vectorbt/records/mapped_array.py:386-396](), [vectorbt/utils/decorators.py (attach_binary_magic_methods, attach_unary_magic_methods)]()

---

## Advanced Operations

### Column Mapping

The `ColumnMapper` class manages the relationship between records and columns:

```python
# Access the column mapper
col_mapper = mapped_array.col_mapper

# Get column map (indices and lengths per column)
col_idxs, col_lens = col_mapper.get_col_map()

# Get column start/end indices
col_range = col_mapper.col_range
```

The column mapper is used internally by all operations that need to process data per column or group.

**Sources:** [vectorbt/records/mapped_array.py:542-546](), [vectorbt/records/col_mapper.py]()

### Indexing

MappedArray supports pandas-like indexing:

```python
# Select single column
ma_a = mapped_array['a']

# Select multiple columns
ma_subset = mapped_array[['a', 'b']]

# With grouping enabled, can select by group
ma_group = grouped_mapped_array['first']
```

Indexing returns a new MappedArray with filtered records and updated wrapper metadata.

**Sources:** [vectorbt/records/mapped_array.py:498-521]()

---

## Performance Considerations

### Memory Efficiency

| Representation | Memory Usage | Use Case |
|---------------|--------------|----------|
| MappedArray | O(n records) | Sparse data, many NaN positions |
| Full DataFrame | O(rows × columns) | Dense data, frequent element access |

**Rule of Thumb:** Keep data as MappedArray as long as possible. Only expand with `to_pd()` when necessary (e.g., for plotting or joining with other DataFrames).

### Operation Efficiency

**Fast Operations (O(n)):**
- `reduce()` and built-in reducers
- `apply()` with Numba functions
- Operator arithmetic
- `apply_mask()` filtering

**Slower Operations:**
- `sort()` when data is unsorted (O(n log n))
- `to_pd()` expansion (O(rows × columns) output)
- Operations requiring full materialization

**Optimization Tips:**
1. Use `is_sorted()` and only sort when necessary
2. Apply filters early to reduce data size
3. Use `reduce()` instead of `to_pd()` followed by pandas aggregation
4. Keep `incl_id=False` in `sort()` unless ID ordering is required

**Sources:** [vectorbt/records/mapped_array.py:563-592](), [vectorbt/records/nb.py]()

---

## Integration with Records

### Records to MappedArray Workflow

```mermaid
graph TB
    subgraph "Records Layer"
        RecordsArr["records_arr<br/>(structured array)"]
        Records["Records class"]
    end
    
    subgraph "Extraction Methods"
        MapField["map_field('field_name')"]
        Map["map(custom_func_nb)"]
        MapArray["map_array(values)"]
        Apply["apply(apply_func_nb)"]
    end
    
    subgraph "MappedArray Layer"
        MA["MappedArray"]
        Operations["reduce, apply, filter, etc."]
    end
    
    subgraph "Final Results"
        Scalar["Scalar per column<br/>(Series)"]
        Vector["Vector per column<br/>(DataFrame)"]
        Expanded["Full DataFrame<br/>(to_pd)"]
    end
    
    RecordsArr --> Records
    Records --> MapField
    Records --> Map
    Records --> MapArray
    Records --> Apply
    
    MapField --> MA
    Map --> MA
    MapArray --> MA
    Apply --> MA
    
    MA --> Operations
    Operations --> Scalar
    Operations --> Vector
    Operations --> Expanded
```

**Sources:** [vectorbt/records/base.py:748-850](), [vectorbt/records/mapped_array.py:405-714]()

### Common Patterns

**Pattern 1: Extract and Aggregate**
```python
# Get average order size per column
avg_size = orders.map_field('size').mean()
```

**Pattern 2: Transform and Filter**
```python
# Calculate PnL per trade, filter top 10
pnl = trades.map_field('pnl')
top_trades = pnl.top_n(10)
```

**Pattern 3: Custom Calculation and Reduce**
```python
@njit
def sharpe_reduce_nb(col, returns):
    return np.mean(returns) / np.std(returns)

# Calculate Sharpe ratio per column
sharpe = trade_returns.reduce(sharpe_reduce_nb)
```

**Sources:** [vectorbt/records/mapped_array.py](), [vectorbt/portfolio/trades.py]()

---

## Summary

MappedArray provides an efficient intermediate representation between sparse record arrays and dense DataFrames. Key capabilities include:

- **Extraction:** Convert record fields to mapped arrays via `map_field()`, `map()`, `apply()`
- **Reduction:** Aggregate values per column/group with `reduce()` and built-in methods
- **Filtering:** Select subsets with `apply_mask()`, `top_n()`, `bottom_n()`
- **Transformation:** Apply operations per column with `apply()` and operators
- **Expansion:** Convert to DataFrame with `to_pd()` when needed
- **Sorting:** Organize records with `sort()` for operations requiring order

The sparse representation avoids memory overhead while enabling fast vectorized operations through Numba-compiled functions.

**Sources:** [vectorbt/records/mapped_array.py:1-355](), [vectorbt/records/base.py:1-390]()

---

# Page: Orders, Trades, and Positions

# Orders, Trades, and Positions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/notebooks/portfolio.ipynb](tests/notebooks/portfolio.ipynb)
- [tests/notebooks/records.ipynb](tests/notebooks/records.ipynb)
- [vectorbt/generic/drawdowns.py](vectorbt/generic/drawdowns.py)
- [vectorbt/portfolio/enums.py](vectorbt/portfolio/enums.py)
- [vectorbt/portfolio/logs.py](vectorbt/portfolio/logs.py)
- [vectorbt/portfolio/orders.py](vectorbt/portfolio/orders.py)
- [vectorbt/portfolio/trades.py](vectorbt/portfolio/trades.py)

</details>



This page documents the record classes that capture the output of portfolio simulation: `Orders`, `Trades`, `EntryTrades`, `ExitTrades`, and `Positions`. These classes live in `vectorbt/portfolio/orders.py` and `vectorbt/portfolio/trades.py` and are all subclasses of the `Records` base system.

For the general Records/MappedArray infrastructure that these classes build on, see [Records Base System](#6.1) and [MappedArray Operations](#6.2). For the simulation engine that produces these records, see [Order Execution Engine](#5.2). For drawdowns and returns analysis (separate record classes), see [Drawdowns and Returns Analysis](#6.4).

---

## Class Hierarchy

**Class hierarchy for portfolio record types**

```mermaid
graph TD
    W["Wrapping"]
    R["Records\nvectorbt/records/base.py"]
    RG["Ranges\nvectorbt/generic/ranges.py"]
    O["Orders\nvectorbt/portfolio/orders.py"]
    T["Trades\nvectorbt/portfolio/trades.py"]
    ET["EntryTrades\nvectorbt/portfolio/trades.py"]
    XT["ExitTrades\nvectorbt/portfolio/trades.py"]
    P["Positions\nvectorbt/portfolio/trades.py"]

    W --> R
    R --> O
    R --> RG
    RG --> T
    T --> ET
    T --> XT
    T --> P
```

Sources: [vectorbt/portfolio/orders.py:180-182](), [vectorbt/portfolio/trades.py:605-609](), [vectorbt/records/base.py:444-445]()

---

## Accessing from a Portfolio Instance

All of these classes are accessed as properties on a `Portfolio` object:

| Portfolio property | Class returned | Factory method |
|---|---|---|
| `.orders` | `Orders` | — |
| `.trades` | `ExitTrades` (alias) | `ExitTrades.from_orders` |
| `.entry_trades` | `EntryTrades` | `EntryTrades.from_orders` |
| `.exit_trades` | `ExitTrades` | `ExitTrades.from_orders` |
| `.positions` | `Positions` | `Positions.from_trades` |

**Data flow from simulation output to record objects**

```mermaid
graph LR
    sim["simulate_nb\nportfolio/nb.py"]
    sim --> |"order records\norder_dt"| O["Orders\nportfolio/orders.py"]
    O --> |"EntryTrades.from_orders"| ET["EntryTrades\nportfolio/trades.py"]
    O --> |"ExitTrades.from_orders"| XT["ExitTrades\nportfolio/trades.py"]
    ET --> |"Positions.from_trades"| POS["Positions\nportfolio/trades.py"]
    XT --> |"Positions.from_trades"| POS
```

Sources: [vectorbt/portfolio/__init__.py:1-14](), [vectorbt/portfolio/trades.py:35-50]()

---

## Orders

The `Orders` class wraps the raw structured array of filled order records. Its dtype is `order_dt`, defined in `vectorbt/portfolio/enums.py`.

### Fields

| Field | Type | Description |
|---|---|---|
| `id` | int64 | Unique order id |
| `col` | int64 | Column index |
| `idx` | int64 | Time index (bar) when the order was filled |
| `size` | float64 | Number of units |
| `price` | float64 | Fill price |
| `fees` | float64 | Total fees paid |
| `side` | int64 | `OrderSide.Buy` (0) or `OrderSide.Sell` (1) |

Sources: [vectorbt/portfolio/orders.py:123-148]()

### Filtering by Side

The `@attach_fields` decorator with `orders_attach_field_config` automatically generates `.buy` and `.sell` filter properties on `Orders`. These return new `Orders` instances containing only buy or sell records respectively.

```python
orders.buy.count()   # count of buy orders per column
orders.sell.count()  # count of sell orders per column
```

Sources: [vectorbt/portfolio/orders.py:157-173](), [vectorbt/portfolio/orders.py:178-180]()

### MappedArray Fields

Fields `size`, `price`, and `fees` are accessible as `MappedArray` objects (via the `@attach_fields` mechanism), enabling column-wise reductions:

```python
orders.size.mean()     # average order size per column
orders.fees.sum()      # total fees per column
orders.buy.price.mean()  # average buy price per column
```

### Stats

`Orders.stats()` computes the following metrics per column:

| Metric | Description |
|---|---|
| `Start` | Start timestamp of the data |
| `End` | End timestamp of the data |
| `Period` | Duration of the data |
| `Total Records` | Total order count |
| `Total Buy Orders` | Count of buy orders |
| `Total Sell Orders` | Count of sell orders |
| `Min Size` | Minimum order size |
| `Max Size` | Maximum order size |
| `Avg Size` | Average order size |
| `Avg Buy Size` | Average size of buy orders |
| `Avg Sell Size` | Average size of sell orders |
| `Avg Buy Price` | Average price of buy orders |
| `Avg Sell Price` | Average price of sell orders |
| `Total Fees` | Total fees paid across all orders |
| `Min Fees` | Minimum fees paid per order |
| `Max Fees` | Maximum fees paid per order |
| `Avg Fees` | Average fees paid per order |
| `Avg Buy Fees` | Average fees paid for buy orders |
| `Avg Sell Fees` | Average fees paid for sell orders |

Sources: [vectorbt/portfolio/orders.py:236-339]()

---

## Trades

The `Trades` class and its subclasses (`EntryTrades`, `ExitTrades`, `Positions`) all use the `trade_dt` structured array dtype from `vectorbt/portfolio/enums.py`. The `Trades` base class extends `Ranges`, which in turn extends `Records`.

### Trade Fields

| Field | Type | Description |
|---|---|---|
| `id` | int64 | Unique trade id |
| `col` | int64 | Column index |
| `size` | float64 | Trade size |
| `entry_idx` | int64 | Entry bar index |
| `entry_price` | float64 | Avg entry price |
| `entry_fees` | float64 | Entry fees paid |
| `exit_idx` | int64 | Exit bar index (last close bar for open trades) |
| `exit_price` | float64 | Avg exit price |
| `exit_fees` | float64 | Exit fees paid |
| `pnl` | float64 | Profit and loss |
| `return` | float64 | Return on capital |
| `direction` | int64 | `TradeDirection.Long` (0) or `TradeDirection.Short` (1) |
| `status` | int64 | `TradeStatus.Open` (0) or `TradeStatus.Closed` (1) |
| `parent_id` | int64 | Position id this trade belongs to |

Sources: [vectorbt/portfolio/enums.py:30-31](), [vectorbt/portfolio/enums.py:30-31](), [vectorbt/portfolio/enums.py:30-31]()

### Auto-Attached Filters and Properties

The `@attach_fields` decorator with `trades_attach_field_config` generates the following on `Trades`:

| Attribute | Type | Source field |
|---|---|---|
| `.returns` | `MappedArray` | `return` |
| `.long` | `Trades` | `direction == TradeDirection.Long` |
| `.short` | `Trades` | `direction == TradeDirection.Short` |
| `.closed` | `Trades` | `status == TradeStatus.Closed` |
| `.open` | `Trades` | `status == TradeStatus.Open` |

Additionally, `Trades` defines two cached properties:

- **`winning`** — trades where `pnl > 0`
- **`losing`** — trades where `pnl < 0`

Sources: [vectorbt/portfolio/trades.py:577-600](), [vectorbt/portfolio/trades.py:652-662]()

### Performance Metrics Methods

These are all `@cached_method`, support `group_by`, and return a pandas Series (one value per column/group):

| Method | Formula |
|---|---|
| `win_rate()` | `winning.count / total.count` |
| `profit_factor()` | `winning.pnl.sum / abs(losing.pnl.sum)` |
| `expectancy()` | `win_rate * avg_win - (1 - win_rate) * abs(avg_loss)` |
| `sqn()` | `sqrt(count) * pnl_mean / pnl_std` |

Sources: [vectorbt/portfolio/trades.py:678-732]()

### Streak Tracking

| Property | Description |
|---|---|
| `winning_streak` | Running count of consecutive wins at each trade (MappedArray) |
| `losing_streak` | Running count of consecutive losses at each trade (MappedArray) |

These call `vectorbt.portfolio.nb.trade_winning_streak_nb` and `trade_losing_streak_nb` respectively.

Sources: [vectorbt/portfolio/trades.py:664-676]()

### Stats

`Trades.stats()` (and `Positions.stats()`) compute the following metrics:

| Metric | Tag |
|---|---|
| `Start`, `End`, `Period` | `wrapper` |
| `First Trade Start`, `Last Trade End` | `trades`, `index` |
| `Coverage`, `Overlap Coverage` | `ranges`, `coverage` |
| `Total Records` | `records` |
| `Total Long/Short Trades` | `trades` |
| `Total Closed/Open Trades` | `trades` |
| `Open Trade PnL` | `trades` |
| `Win Rate [%]` | `trades` |
| `Max Win/Loss Streak` | `trades` |
| `Best/Worst Trade [%]` | `trades` |
| `Avg Winning/Losing Trade [%]` | `trades` |
| `Avg Winning/Losing Trade Duration` | `trades` |
| `Profit Factor` | `trades` |
| `Expectancy` | `trades` |
| `SQN` | `trades` |

By default, open trades are excluded from win rate and similar metrics. Pass `settings=dict(incl_open=True)` to include them.

Sources: [vectorbt/portfolio/trades.py:750-900]()

---

## Trade Types: Entry, Exit, and Position

These three classes differ in how they map the order sequence to trade records. They share identical field schemas (all use `trade_dt`) but group order fills differently.

**How trade records are constructed from order sequences**

```mermaid
graph TD
    subgraph "Order Sequence"
        B1["Buy 1 @ t=0"]
        B2["Buy 1 @ t=1"]
        B3["Buy 1 @ t=2"]
        S1["Sell 4 @ t=4"]
    end
    subgraph "EntryTrades (one per buy)"
        ET1["Trade: entry=t0, exit=t4"]
        ET2["Trade: entry=t1, exit=t4"]
        ET3["Trade: entry=t2, exit=t4"]
    end
    subgraph "ExitTrades (one per sell)"
        XT1["Trade: entry=avg(t0..t2), exit=t4"]
    end
    subgraph "Positions (aggregated)"
        P1["Position: entry=avg(t0..t2), exit=t4"]
    end
    B1 --> ET1
    B2 --> ET2
    B3 --> ET3
    B1 & B2 & B3 --> XT1
    ET1 & ET2 & ET3 --> P1
```

### EntryTrades

Created via `EntryTrades.from_orders(orders)`. One trade record is generated per opening (or position-adding) order. The exit information is computed as a size-weighted average over the corresponding closing orders.

- Multiple buys + one sell → multiple entry trades
- One buy + multiple sells → one entry trade

### ExitTrades

Created via `ExitTrades.from_orders(orders)`. One trade record is generated per closing (or position-reducing) order. The entry information is computed as a size-weighted average over the corresponding opening orders.

- Multiple buys + one sell → one exit trade
- One buy + multiple sells → multiple exit trades

### Positions

Created via `Positions.from_trades(trades)`. A position aggregates all entry or exit trades that belong to the same directional sequence. The `parent_id` field in entry/exit trades links them to their parent position.

`Positions.stats()` uses the same metrics as `Trades.stats()` but replaces "Trade" with "Position" in labels and adds a `Coverage [%]` metric.

### PnL Conservation

For any portfolio, the following invariant always holds:

```
entry_trades.pnl.sum() == exit_trades.pnl.sum() == positions.pnl.sum()
```

Sources: [vectorbt/portfolio/trades.py:1-50](), [vectorbt/portfolio/trades.py:112-113](), [vectorbt/portfolio/trades.py:169-170]()

---

## Filtering with apply_mask

All of these classes inherit `apply_mask` from `Records`, enabling custom filtering. For example, to filter trades by duration:

```python
mask = (trades.records['exit_idx'] - trades.records['entry_idx']) > 2
long_trades = trades.apply_mask(mask)
```

The filtering properties (`.buy`, `.sell`, `.long`, `.short`, `.closed`, `.open`, `.winning`, `.losing`) are themselves backed by `apply_mask` under the hood.

Sources: [vectorbt/records/base.py:699-705](), [vectorbt/portfolio/trades.py:318-326]()

---

## Relationship Between Classes and Enums

**Record dtypes and their enum dependencies**

```mermaid
graph LR
    order_dt["order_dt\nportfolio/enums.py"] --> |"used by"| O["Orders\nportfolio/orders.py"]
    trade_dt["trade_dt\nportfolio/enums.py"] --> |"used by"| T["Trades / EntryTrades\nExitTrades / Positions\nportfolio/trades.py"]
    OrderSide["OrderSide\n(Buy=0, Sell=1)"] --> |"maps .side field"| O
    TradeDirection["TradeDirection\n(Long=0, Short=1)"] --> |"maps .direction field"| T
    TradeStatus["TradeStatus\n(Open=0, Closed=1)"] --> |"maps .status field"| T
```

Sources: [vectorbt/portfolio/orders.py:114-148](), [vectorbt/portfolio/enums.py:30-31](), [vectorbt/portfolio/enums.py:30-31]()

---

## Important Notes

- All classes return **both open and closed** trades/positions by default. Use `.closed` to exclude open records when computing metrics like win rate.
- The `close` attribute on `Orders` and `Trades` holds the reference price series (optional), used for open trade valuation and plotting.
- `Trades` (and its subclasses) inherit `coverage()` from `Ranges`, which measures the fraction of the time series covered by active positions.
- Metrics like `profit_factor` handle edge cases (columns with only wins or only losses) by treating the missing sum as 0 rather than NaN when there are trades present.

Sources: [vectorbt/portfolio/trades.py:16-18](), [vectorbt/portfolio/trades.py:643-646](), [vectorbt/portfolio/trades.py:689-703]()

---

# Page: Drawdowns and Returns Analysis

# Drawdowns and Returns Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/generic/drawdowns.py](vectorbt/generic/drawdowns.py)
- [vectorbt/portfolio/orders.py](vectorbt/portfolio/orders.py)
- [vectorbt/portfolio/trades.py](vectorbt/portfolio/trades.py)
- [vectorbt/returns/accessors.py](vectorbt/returns/accessors.py)
- [vectorbt/returns/metrics.py](vectorbt/returns/metrics.py)
- [vectorbt/returns/qs_adapter.py](vectorbt/returns/qs_adapter.py)

</details>



This page documents the systems for analyzing drawdowns and returns in vectorbt. These components provide comprehensive performance analysis capabilities for time series data, including equity curves, portfolio returns, and price movements.

For information about the underlying records system that stores drawdown data, see [Records Base System](#6.1). For analysis of trading activity (orders, trades, positions), see [Orders, Trades, and Positions](#6.3).

## Overview

Drawdowns and returns analysis in vectorbt consists of two primary systems:

1. **Drawdowns Analysis** - The `Drawdowns` class for detecting, measuring, and analyzing price drawdowns in time series data
2. **Returns Analysis** - The `ReturnsAccessor` for computing financial metrics and risk measures from return series

Both systems integrate with the generic accessor framework, portfolio simulation results, and external libraries like QuantStats for comprehensive performance reporting.

```mermaid
graph TB
    subgraph Input["Input Data"]
        TimeSeries["Time Series<br/>(price, equity)"]
        ReturnSeries["Return Series<br/>(pct_change)"]
        Portfolio["Portfolio Results<br/>from simulation"]
    end
    
    subgraph DrawdownSystem["Drawdown Analysis System"]
        DrawdownsClass["Drawdowns<br/>vectorbt.generic.drawdowns"]
        FromTS["from_ts()<br/>Generate from time series"]
        DDRecords["Drawdown Records<br/>drawdown_dt"]
        DDMetrics["Drawdown Metrics<br/>max_dd, avg_dd<br/>duration, recovery"]
    end
    
    subgraph ReturnsSystem["Returns Analysis System"]
        ReturnsAccessor["ReturnsAccessor<br/>vectorbt.returns.accessors"]
        FromValue["from_value()<br/>Calculate from prices"]
        FinMetrics["Financial Metrics<br/>Sharpe, Sortino, Calmar<br/>Volatility, Alpha, Beta"]
        RiskMetrics["Risk Metrics<br/>VaR, CVaR<br/>Tail Ratio, Skew"]
    end
    
    subgraph Integration["Integration Points"]
        GenericAccessor["GenericAccessor<br/>.vbt.drawdowns<br/>.vbt.returns"]
        QuantStats["QuantStats<br/>.qs property<br/>Extended reporting"]
        PortfolioLink["Portfolio.returns<br/>Portfolio.drawdowns<br/>Direct access"]
    end
    
    TimeSeries --> FromTS
    FromTS --> DrawdownsClass
    DrawdownsClass --> DDRecords
    DDRecords --> DDMetrics
    
    ReturnSeries --> ReturnsAccessor
    TimeSeries --> FromValue
    FromValue --> ReturnsAccessor
    ReturnsAccessor --> FinMetrics
    ReturnsAccessor --> RiskMetrics
    
    Portfolio --> PortfolioLink
    PortfolioLink --> DrawdownsClass
    PortfolioLink --> ReturnsAccessor
    
    GenericAccessor --> DrawdownsClass
    GenericAccessor --> ReturnsAccessor
    ReturnsAccessor --> QuantStats
    
    style DrawdownsClass fill:#f5e1ff
    style ReturnsAccessor fill:#e1ffe1
    style QuantStats fill:#e1f5ff
```

**Diagram: Drawdowns and Returns Analysis Architecture**

Sources: [vectorbt/generic/drawdowns.py:1-179](), [vectorbt/returns/accessors.py:1-190]()

## Drawdowns Class

The `Drawdowns` class extends `Ranges` to capture information about drawdowns in time series data. A drawdown represents a decline from a peak to a valley, potentially followed by a recovery back to the peak level.

### Record Structure

Drawdowns are stored as structured NumPy arrays with the following fields defined in `drawdown_dt`:

| Field | Type | Description |
|-------|------|-------------|
| `id` | int64 | Unique drawdown identifier |
| `col` | int64 | Column index |
| `peak_idx` | int64 | Index of peak timestamp |
| `valley_idx` | int64 | Index of valley timestamp |
| `end_idx` | int64 | Index of end timestamp |
| `peak_val` | float64 | Value at peak |
| `valley_val` | float64 | Value at valley |
| `end_val` | float64 | Value at end |
| `status` | int64 | DrawdownStatus (Recovered/Active) |

Sources: [vectorbt/generic/enums.py](), [vectorbt/generic/drawdowns.py:170-179]()

### Generation from Time Series

The `Drawdowns.from_ts()` method generates drawdown records from any time series:

```mermaid
graph LR
    Input["Time Series<br/>pd.Series/DataFrame"]
    Detection["get_drawdowns_nb<br/>Numba detection"]
    Records["Drawdown Records<br/>NumPy array"]
    Wrapper["ArrayWrapper<br/>Metadata"]
    DrawdownObj["Drawdowns Instance"]
    
    Input --> Detection
    Detection --> Records
    Input --> Wrapper
    Records --> DrawdownObj
    Wrapper --> DrawdownObj
    
    style Detection fill:#ffcccc
    style DrawdownObj fill:#f5e1ff
```

**Diagram: Drawdown Generation Pipeline**

The detection algorithm in `get_drawdowns_nb` scans the time series to identify:
1. **Peaks** - Local maxima where drawdowns begin
2. **Valleys** - Local minima representing maximum drawdown depth
3. **Recoveries** - Points where price returns to peak level (for recovered drawdowns)

Sources: [vectorbt/generic/drawdowns.py:1-179]()

### Accessing Drawdowns

Drawdowns can be accessed through multiple pathways:

**Via Generic Accessor:**
```python
# From any time series
price.vbt.drawdowns  # Returns Drawdowns instance
price.vbt.get_drawdowns(wrapper_kwargs=dict(freq='d'))  # With options
```

**Via Portfolio:**
```python
portfolio.drawdowns  # Drawdowns from equity curve
```

**Direct Construction:**
```python
drawdowns = vbt.Drawdowns.from_ts(price, attach_ts=True)
```

Sources: [vectorbt/generic/drawdowns.py:48-50]()

### Key Metrics

The `Drawdowns` class provides comprehensive metrics for analyzing drawdown characteristics:

```mermaid
graph TB
    subgraph Metrics["Drawdown Metrics"]
        Drawdown["drawdown<br/>Peak to valley decline"]
        Duration["duration<br/>Peak to end time"]
        Recovery["Recovery Metrics<br/>recovery_return<br/>recovery_duration"]
        MaxDD["max_drawdown()<br/>Maximum drawdown depth"]
        AvgDD["avg_drawdown()<br/>Average drawdown depth"]
        Coverage["coverage()<br/>Time in drawdown"]
    end
    
    subgraph Filtering["Filtering Methods"]
        Recovered["recovered<br/>Completed drawdowns"]
        Active["active<br/>Ongoing drawdowns"]
        ApplyMask["apply_mask()<br/>Custom filters"]
    end
    
    subgraph Analysis["Analysis Methods"]
        Stats["stats()<br/>Comprehensive statistics"]
        Plot["plot()<br/>Visualization"]
        Records["records_readable<br/>Human-readable format"]
    end
    
    Drawdown --> MaxDD
    Drawdown --> AvgDD
    Duration --> Stats
    Recovery --> Stats
    Coverage --> Stats
    
    Recovered --> Analysis
    Active --> Analysis
    ApplyMask --> Analysis
    
    style MaxDD fill:#ffe1e1
    style Stats fill:#e1f5ff
```

**Diagram: Drawdown Metrics and Analysis Methods**

**Drawdown Depth Metrics:**
- `drawdown` - MappedArray of drawdown percentages: `(peak_val - valley_val) / peak_val`
- `max_drawdown()` - Maximum drawdown across all records
- `avg_drawdown()` - Average drawdown depth

**Duration Metrics:**
- `duration` - Time from peak to end (inherited from Ranges)
- `decline_duration` - Time from peak to valley
- `recovery_duration` - Time from valley to end (recovered only)

**Recovery Metrics:**
- `recovery_return` - Return from valley to end: `(end_val - valley_val) / valley_val`
- `recovery_return_to_dd` - Ratio of recovery return to drawdown

Sources: [vectorbt/generic/drawdowns.py:474-698]()

### Status Filtering

Drawdowns can be filtered by status:

| Property | Description | Filter Condition |
|----------|-------------|------------------|
| `recovered` | Drawdowns that returned to peak | `status == DrawdownStatus.Recovered` |
| `active` | Ongoing drawdowns at end of series | `status == DrawdownStatus.Active` |

**Important:** By default, metrics include both recovered and active drawdowns. Pass `incl_active=False` to exclude active drawdowns from calculations:

```python
drawdowns.max_drawdown()  # Includes active
drawdowns.recovered.max_drawdown()  # Only recovered
drawdowns.stats(settings=dict(incl_active=False))  # Exclude from all metrics
```

Sources: [vectorbt/generic/drawdowns.py:10-12]()

## ReturnsAccessor

The `ReturnsAccessor` provides comprehensive financial metrics and risk measures for return series. It extends `GenericAccessor` and is accessible via `.vbt.returns` on pandas Series/DataFrames.

### Initialization and Construction

**From Existing Returns:**
```python
returns_acc = returns.vbt.returns(
    freq='d',
    benchmark_rets=benchmark_returns,  # Optional
    year_freq='365 days',  # For annualization
    defaults=dict(risk_free=0.02)  # Override defaults
)
```

**From Price Series:**
```python
returns_acc = pd.Series.vbt.returns.from_value(
    price,
    init_value=100,  # Starting value
    freq='d'
)
```

The `from_value()` method computes returns using `returns_nb()`:
```
returns[i] = (price[i] - price[i-1]) / price[i-1]
```

Sources: [vectorbt/returns/accessors.py:36-38](), [vectorbt/returns/accessors.py:160-190]()

### Return Metrics

```mermaid
graph TB
    subgraph Basic["Basic Return Metrics"]
        Cumulative["cumulative()<br/>Cumulative returns"]
        Total["total()<br/>Total return"]
        Annualized["annualized()<br/>Annualized return"]
        Daily["daily()<br/>Daily returns"]
        Annual["annual()<br/>Annual returns"]
    end
    
    subgraph Rolling["Rolling Metrics"]
        RollingTotal["rolling_total()<br/>Rolling total return"]
        RollingAnn["rolling_annualized()<br/>Rolling annualized"]
        RollingVol["rolling_volatility()<br/>Rolling volatility"]
        RollingSharpe["rolling_sharpe()<br/>Rolling Sharpe ratio"]
    end
    
    subgraph Risk["Risk Metrics"]
        Volatility["volatility()<br/>Annualized volatility"]
        Downside["downside_risk()<br/>Downside deviation"]
        VaR["value_at_risk()<br/>Value at Risk"]
        CVaR["cvar()<br/>Conditional VaR"]
    end
    
    subgraph RiskAdjusted["Risk-Adjusted Metrics"]
        Sharpe["sharpe_ratio()<br/>Risk-adjusted return"]
        Sortino["sortino_ratio()<br/>Downside risk-adjusted"]
        Calmar["calmar_ratio()<br/>Return vs max DD"]
        Omega["omega_ratio()<br/>Gain-loss ratio"]
    end
    
    Basic --> Rolling
    Risk --> RiskAdjusted
    
    style Sharpe fill:#e1ffe1
    style Calmar fill:#e1ffe1
    style VaR fill:#ffe1e1
```

**Diagram: Returns Metrics Hierarchy**

Sources: [vectorbt/returns/accessors.py:312-497]()

### Key Financial Metrics

**Return Metrics:**
- `total()` - Total return over period
- `annualized()` - Annualized return based on `ann_factor`
- `cumulative()` - Cumulative return series

**Volatility Metrics:**
- `volatility()` - Annualized volatility (standard deviation of returns)
- `downside_risk()` - Downside deviation (volatility of negative returns)
- `max_drawdown()` - Maximum drawdown percentage

**Risk-Adjusted Returns:**
- `sharpe_ratio()` - Excess return per unit of volatility
- `sortino_ratio()` - Excess return per unit of downside risk  
- `calmar_ratio()` - Annualized return per unit of maximum drawdown
- `omega_ratio()` - Probability-weighted ratio of gains vs losses

**Risk Metrics:**
- `value_at_risk()` - VaR at specified percentile
- `cvar()` - Conditional VaR (expected shortfall)
- `tail_ratio()` - Ratio of right tail to left tail

Sources: [vectorbt/returns/accessors.py:341-497](), [vectorbt/returns/metrics.py:6-36]()

### Benchmark Comparison

When `benchmark_rets` is provided, additional metrics become available:

| Metric | Formula | Description |
|--------|---------|-------------|
| `alpha()` | β₀ from regression | Excess return vs benchmark |
| `beta()` | Covariance / Variance | Sensitivity to benchmark |

These use linear regression: `returns = α + β * benchmark_rets`

Sources: [vectorbt/returns/accessors.py:499-523]()

### Annualization

Many metrics require annualization factors:

**ann_factor calculation:**
```
ann_factor = year_freq / wrapper.freq
```

Example: Daily data with 365-day year → ann_factor = 365

The factor is used to scale:
- Returns: `annualized_return = (1 + total_return) ^ (ann_factor / periods) - 1`
- Volatility: `annualized_vol = std(returns) * sqrt(ann_factor)`
- Sharpe: `sharpe = mean(excess_returns) / std(returns) * sqrt(ann_factor)`

**Required Settings:**
- `freq` - Must be set on the index or passed to accessor
- `year_freq` - Defaults to '365 days' in settings

Sources: [vectorbt/returns/accessors.py:271-280]()

## Integration Architecture

```mermaid
graph TB
    subgraph GenericLevel["Generic Accessor Level"]
        GenericAcc["pd.Series.vbt<br/>pd.DataFrame.vbt"]
        DrawdownsProp[".drawdowns property<br/>Returns Drawdowns"]
        GetDrawdowns[".get_drawdowns()<br/>With parameters"]
    end
    
    subgraph ReturnsLevel["Returns Accessor Level"]
        ReturnsAcc["pd.Series.vbt.returns<br/>ReturnsAccessor"]
        RetMetrics["Financial Metrics<br/>sharpe, sortino, etc."]
        RetDrawdowns[".drawdowns property<br/>From cumulative returns"]
        QSIntegration[".qs property<br/>QuantStats integration"]
    end
    
    subgraph PortfolioLevel["Portfolio Level"]
        Portfolio["Portfolio instance"]
        PortReturns[".returns property<br/>Return series"]
        PortDrawdowns[".drawdowns property<br/>Equity drawdowns"]
        PortStats[".stats()<br/>Combined metrics"]
    end
    
    subgraph External["External Integration"]
        QuantStats["QuantStats Library<br/>Extended reporting"]
        QSReports["reports.html()<br/>reports.full()<br/>plots.*()"]
    end
    
    GenericAcc --> DrawdownsProp
    GenericAcc --> GetDrawdowns
    DrawdownsProp --> DrawdownsClass["Drawdowns Instance"]
    GetDrawdowns --> DrawdownsClass
    
    ReturnsAcc --> RetMetrics
    ReturnsAcc --> RetDrawdowns
    RetDrawdowns --> DrawdownsClass
    ReturnsAcc --> QSIntegration
    QSIntegration --> QuantStats
    QuantStats --> QSReports
    
    Portfolio --> PortReturns
    Portfolio --> PortDrawdowns
    PortReturns --> ReturnsAcc
    PortDrawdowns --> DrawdownsClass
    PortStats --> RetMetrics
    PortStats --> DrawdownsClass
    
    style DrawdownsClass fill:#f5e1ff
    style ReturnsAcc fill:#e1ffe1
    style QuantStats fill:#e1f5ff
```

**Diagram: Integration Pathways for Drawdowns and Returns**

Sources: [vectorbt/returns/accessors.py:825-849]()

### QuantStats Integration

The `ReturnsAccessor` integrates with QuantStats through the `.qs` property, providing access to an extended suite of reporting functions:

**Available via `.qs`:**
- `reports.html()` - Generate full HTML report
- `reports.full()` - Generate full tear sheet with plots
- `reports.basic()` - Basic performance tear sheet
- `plots.*()` - Individual plot functions (returns, drawdowns, distribution, etc.)

**Example:**
```python
returns_acc.qs.reports.html(output='report.html')
returns_acc.qs.plots.drawdown(savefig='drawdown.png')
```

The integration wraps the returns data and passes it to QuantStats functions while maintaining vectorbt's metadata handling.

Sources: [vectorbt/returns/qs_adapter.py:1-178]()

## Statistics and Reporting

Both `Drawdowns` and `ReturnsAccessor` support the `stats()` method from `StatsBuilderMixin` for generating comprehensive statistical reports.

### Drawdowns Statistics

**Default Metrics:**
- Coverage percentage
- Total/recovered/active drawdown counts
- Active drawdown details (if present)
- Max/avg drawdown depth
- Max/avg drawdown duration
- Max/avg recovery return and duration
- Recovery duration ratio

**Configuration:**
- `incl_active` - Include active drawdowns in aggregations (default: False)
- `column` - Specific column to analyze
- `group_by` - Group columns for aggregated statistics

Sources: [vectorbt/generic/drawdowns.py:59-151]()

### Returns Statistics

**Default Metrics:**
- Total and annualized returns
- Annualized volatility
- Sharpe, Sortino, Calmar ratios
- Max drawdown
- Omega ratio
- Skew and kurtosis
- Tail ratio, Value at Risk
- Alpha and beta (if benchmark provided)

**Configuration:**
- `benchmark_rets` - Benchmark returns for comparison metrics
- `column` - Specific column to analyze
- Settings dictionary for overriding defaults

Sources: [vectorbt/returns/accessors.py:70-124]()

### Metrics Configuration

Both classes use `_metrics` Config objects to define available statistics:

```python
_metrics = Config(
    dict(
        metric_name=dict(
            title='Display Name',
            calc_func='method_name' or lambda self: ...,
            tags=['tag1', 'tag2'],
            check_is_not_grouped=True,  # For non-groupable metrics
            ...
        )
    )
)
```

Custom metrics can be added through subclassing or by modifying the metrics configuration.

Sources: [vectorbt/generic/drawdowns.py:474-698](), [vectorbt/returns/accessors.py:441-560]()

## Visualization

### Drawdowns Plotting

The `Drawdowns.plot()` method creates visualizations of drawdown events:

**Features:**
- Time series line plot of the original series
- Shaded regions for drawdown periods
- Color coding by status (recovered vs active)
- Valley markers showing maximum drawdown points
- Duration annotations

**Parameters:**
- `plot_zones` - Show shaded drawdown regions (default: True)
- `ts_trace_kwargs` - Styling for time series line
- `trace_kwargs` - Styling for drawdown zones/markers

Sources: [vectorbt/generic/drawdowns.py:897-1000]()

### Returns Plotting

The `ReturnsAccessor` inherits plotting capabilities from `GenericAccessor` and adds returns-specific visualizations through the `.plots()` method.

Both classes integrate with vectorbt's plotting system built on Plotly for interactive visualizations.

Sources: [vectorbt/returns/accessors.py:129-134]()

## Usage Patterns

### Complete Analysis Workflow

```mermaid
graph LR
    Price["Price Data"]
    Returns["Calculate Returns<br/>pct_change() or<br/>from_value()"]
    ReturnsAcc["ReturnsAccessor<br/>.vbt.returns"]
    Drawdowns["Generate Drawdowns<br/>.vbt.drawdowns or<br/>from_ts()"]
    
    Metrics["Calculate Metrics<br/>sharpe_ratio()<br/>max_drawdown()<br/>calmar_ratio()"]
    
    Stats["Generate Reports<br/>.stats()<br/>.qs.reports.html()"]
    
    Plots["Visualize<br/>.plot()<br/>.plots()"]
    
    Price --> Returns
    Price --> Drawdowns
    Returns --> ReturnsAcc
    
    ReturnsAcc --> Metrics
    Drawdowns --> Metrics
    
    Metrics --> Stats
    Metrics --> Plots
    
    style ReturnsAcc fill:#e1ffe1
    style Drawdowns fill:#f5e1ff
```

**Diagram: Typical Analysis Workflow**

**Basic Pattern:**
1. Start with price or equity series
2. Generate drawdowns: `price.vbt.drawdowns`
3. Calculate returns: `price.vbt.returns.from_value(price)`
4. Compute metrics: `returns.sharpe_ratio()`, `drawdowns.max_drawdown()`
5. Generate reports: `returns.stats()`, `drawdowns.stats()`
6. Visualize: `returns.plots()`, `drawdowns.plot()`

**Portfolio Integration:**
```python
pf = vbt.Portfolio.from_signals(price, entries, exits)
# Access directly
pf.returns.sharpe_ratio()
pf.drawdowns.max_drawdown()
# Combined statistics
pf.stats()  # Includes both returns and drawdown metrics
```

Sources: [vectorbt/portfolio/trades.py:53-114](), [vectorbt/portfolio/orders.py:24-35](), [vectorbt/generic/drawdowns.py:20-45](), [vectorbt/returns/accessors.py:26-42]()

---

# Page: Generic Utilities and Base Layer

# Generic Utilities and Base Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/base/__init__.py](vectorbt/base/__init__.py)
- [vectorbt/generic/__init__.py](vectorbt/generic/__init__.py)
- [vectorbt/generic/enums.py](vectorbt/generic/enums.py)
- [vectorbt/generic/splitters.py](vectorbt/generic/splitters.py)

</details>



This page provides a high-level overview of the foundational modules that underpin all other vectorbt subsystems. These modules include the pandas accessors system, array utilities, configuration management, and Numba-compiled kernels. They are crucial for vectorbt's performance, flexibility, and seamless integration with pandas.

## SCOPING: This page has child pages

This is a PARENT page. The following child pages exist and will cover their topics in detail:
- [Pandas Accessors System](#7.1)
- [Array Operations and Broadcasting](#7.2)
- [Configuration and Caching](#7.3)
- [Numba Optimization](#7.4)
- [Stats and Plots Builders](#7.5)

## Pandas Accessors System

The `.vbt` accessor pattern is central to how vectorbt extends pandas Series and DataFrames. It provides a consistent and intuitive interface for applying vectorbt's specialized functionalities directly to pandas objects. The system is built upon a hierarchy of accessor classes, with `BaseAccessor` and `GenericAccessor` forming the core. These accessors are registered dynamically and offer common methods like `apply`, `concat`, `combine`, and `apply_and_concat` for flexible data manipulation. Subclass accessors, such as those for signals, returns, and OHLCV data, inherit and extend this base functionality to provide domain-specific methods.

For details, see [Pandas Accessors System](#7.1).
Sources: [vectorbt/generic/__init__.py:1-6](), [vectorbt/base/__init__.py:1-4]()

## Array Operations and Broadcasting

This module focuses on utilities for efficient array manipulation and broadcasting, which are fundamental to vectorbt's vectorized approach. Key components include `reshape_fns` and `index_fns` for transforming array shapes and handling indexing, `combine_fns` for merging arrays, and `ColumnGrouper` for managing column-wise operations. The `ArrayWrapper` class is a critical abstraction that wraps NumPy arrays as pandas objects, ensuring that column metadata and indexing are preserved and correctly managed across operations.

For details, see [Array Operations and Broadcasting](#7.2).
Sources: [vectorbt/base/__init__.py:6-8]()

## Configuration and Caching

vectorbt employs a robust configuration and caching system to manage global and module-specific settings, and to optimize performance by storing results of expensive computations. The `Config` and `Configured` classes provide a flexible way to define and apply configurations, including the global `vbt.settings`. This system supports per-module keys, such as `engine` and `caching` settings. Decorators like `@cached_property` and `@cached_method` enable automatic caching with configurable conditions, while various utility functions handle checks, templates, and mapping.

For details, see [Configuration and Caching](#7.3).

## Numba Optimization

The `vectorbt.generic.nb` module is a cornerstone of vectorbt's performance, housing a collection of Numba-compiled functions. These functions provide highly optimized implementations for common array operations, including transforms, rolling and expanding window calculations, apply/reduce patterns, and groupby functions. It also includes specialized kernels for detecting ranges and drawdowns. The conventions within the `nb` module ensure that these functions are efficient and seamlessly integrate with the broader vectorbt ecosystem.

For details, see [Numba Optimization](#7.4).
Sources: [vectorbt/generic/__init__.py:8-10](), [vectorbt/generic/enums.py:1-6]()

## Stats and Plots Builders

The `StatsBuilderMixin` and `PlotsBuilderMixin` are crucial for generating comprehensive statistics and flexible plots across various vectorbt components. These mixins allow for the definition of metric and subplot configurations, enabling consistent reporting and visualization. The system includes generic plotting components such as `Gauge`, `Bar`, `Scatter`, `Histogram`, `Box`, `Heatmap`, and `Volume` charts, along with a figure factory, themes, and color utilities to ensure high-quality and customizable outputs.

For details, see [Stats and Plots Builders](#7.5).

---

# Page: Pandas Accessors System

# Pandas Accessors System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/base/accessors.py](vectorbt/base/accessors.py)
- [vectorbt/base/index_fns.py](vectorbt/base/index_fns.py)
- [vectorbt/base/reshape_fns.py](vectorbt/base/reshape_fns.py)
- [vectorbt/generic/accessors.py](vectorbt/generic/accessors.py)
- [vectorbt/records/mapped_array.py](vectorbt/records/mapped_array.py)
- [vectorbt/root_accessors.py](vectorbt/root_accessors.py)

</details>



This document covers vectorbt's pandas accessor system, which extends pandas Series and DataFrame objects with the `.vbt` namespace providing vectorized operations, technical analysis functions, and high-performance data transformations. The system serves as the primary interface for applying vectorbt's Numba-compiled functions to pandas data structures.

For information about Records and MappedArray data structures that these accessors often produce, see [Records and Analysis: Records Base System](). For Portfolio-specific accessor functionality, see [Portfolio Simulation: Portfolio Class and Simulation Modes]().

## Accessor Architecture

The pandas accessor system is built around a hierarchical class structure. `BaseAccessor` provides the core pandas wrapper integration, `GenericAccessor` adds Numba and sklearn transforms, and specialized sub-accessors extend `GenericAccessor` for domain-specific operations.

### Class Hierarchy

**Full accessor class hierarchy across modules**

```mermaid
classDiagram
    class Wrapping {
        +wrapper: ArrayWrapper
        +regroup()
        +replace()
    }
    class BaseAccessor {
        +obj: SeriesFrame
        +to_2d_array()
        +apply()
        +combine()
        +concat()
        +apply_and_concat()
        +broadcast()
        +broadcast_to()
    }
    class BaseSRAccessor {
        +is_series() bool
    }
    class BaseDFAccessor {
        +is_frame() bool
    }
    class StatsBuilderMixin {
        +stats()
        +_metrics: Config
    }
    class PlotsBuilderMixin {
        +plots()
        +subplots: Config
    }
    class GenericAccessor {
        +mapping: Mapping
        +apply_mapping()
        +rolling_mean()
        +rolling_apply()
        +expanding_apply()
        +reduce()
        +describe()
        +drawdowns
        +split()
    }
    class GenericSRAccessor
    class GenericDFAccessor
    class SignalsAccessor {
        +generate()
        +generate_exits()
        +clean()
        +pos_rank()
        +map_reduce_between()
    }
    class SignalsSRAccessor
    class SignalsDFAccessor
    class ReturnsAccessor {
        +benchmark_rets
        +ann_factor
        +total()
        +cumulative()
        +sharpe_ratio()
        +sortino_ratio()
        +from_value()
    }
    class ReturnsSRAccessor
    class ReturnsDFAccessor
    class OHLCVDFAccessor {
        +open
        +high
        +low
        +close
        +volume
        +ohlc
        +ohlcv
        +plot()
    }

    Wrapping <|-- BaseAccessor
    BaseAccessor <|-- BaseSRAccessor
    BaseAccessor <|-- BaseDFAccessor
    BaseAccessor <|-- GenericAccessor
    StatsBuilderMixin <|-- GenericAccessor
    PlotsBuilderMixin <|-- GenericAccessor
    GenericAccessor <|-- GenericSRAccessor
    GenericSRAccessor <|-- BaseSRAccessor
    GenericAccessor <|-- GenericDFAccessor
    GenericDFAccessor <|-- BaseDFAccessor
    GenericAccessor <|-- SignalsAccessor
    SignalsAccessor <|-- SignalsSRAccessor
    SignalsAccessor <|-- SignalsDFAccessor
    GenericAccessor <|-- ReturnsAccessor
    ReturnsAccessor <|-- ReturnsSRAccessor
    ReturnsSRAccessor <|-- GenericSRAccessor
    ReturnsAccessor <|-- ReturnsDFAccessor
    ReturnsDFAccessor <|-- GenericDFAccessor
    GenericDFAccessor <|-- OHLCVDFAccessor
```

Sources: [vectorbt/base/accessors.py:80-140](), [vectorbt/generic/accessors.py:364-394](), [vectorbt/returns/accessors.py:164-231]()

### Registration System and Sub-Accessor Navigation

Accessors are registered via `register_series_vbt_accessor` and `register_dataframe_vbt_accessor` from `vectorbt/root_accessors.py`. Each specialized accessor module registers its own classes so they appear as attributes on the base `.vbt` object.

**Accessor registration and namespace layout**

```mermaid
graph TB
    subgraph "vectorbt/root_accessors.py"
        R1["register_series_vbt_accessor()"]
        R2["register_dataframe_vbt_accessor()"]
    end

    subgraph "vectorbt/generic/accessors.py"
        G1["GenericSRAccessor"] --> R1
        G2["GenericDFAccessor"] --> R2
    end

    subgraph "vectorbt/signals/accessors.py"
        S1["SignalsSRAccessor"] --> R1
        S2["SignalsDFAccessor"] --> R2
    end

    subgraph "vectorbt/returns/accessors.py"
        RT1["ReturnsSRAccessor"] --> R1
        RT2["ReturnsDFAccessor"] --> R2
    end

    subgraph "vectorbt/ohlcv_accessors.py"
        O1["OHLCVDFAccessor"] --> R2
    end

    R1 --> A["pd.Series.vbt"]
    R2 --> B["pd.DataFrame.vbt"]

    A --> C["pd.Series.vbt.signals"]
    A --> D["pd.Series.vbt.returns"]
    B --> E["pd.DataFrame.vbt.signals"]
    B --> F["pd.DataFrame.vbt.returns"]
    B --> G["pd.DataFrame.vbt.ohlcv"]
```

The `GenericAccessor` class is decorated with both `@attach_nb_methods(nb_config)` and `@attach_transform_methods(transform_config)` at class definition time, which dynamically add Numba-backed and sklearn-backed methods:

```mermaid
graph LR
    subgraph "attach_nb_methods(nb_config)"
        N1["nb_config dict"] --> N2["'rolling_mean': nb.rolling_mean_nb"]
        N1 --> N3["'fillna': nb.fillna_nb"]
        N1 --> N4["'shuffle': nb.shuffle_nb"]
        N1 --> N5["'product': nb.nanprod_nb, is_reducing=True"]
    end
    subgraph "attach_transform_methods(transform_config)"
        T1["transform_config dict"] --> T2["'scale': StandardScaler"]
        T1 --> T3["'normalize': Normalizer"]
        T1 --> T4["'binarize': Binarizer"]
        T1 --> T5["'minmax_scale': MinMaxScaler"]
    end
    N1 --> GA["GenericAccessor"]
    T1 --> GA
```

Sources: [vectorbt/generic/accessors.py:284-365](), [vectorbt/returns/accessors.py:153]()

## BaseAccessor Core Methods

`BaseAccessor` (`vectorbt/base/accessors.py`) provides the foundational methods for working with pandas objects in vectorbt. Key methods include operations for broadcasting, combining, and applying functions that form the basis for higher-level accessor functionality.

**Core BaseAccessor methods and their roles**

| Method | Purpose |
|--------|---------|
| `apply(apply_func, *args)` | Apply a function element-wise across the 2D array |
| `combine(other, combine_func, ...)` | Broadcast-combine with another array using `combine_func` |
| `concat(others, ...)` | Concatenate multiple arrays along columns |
| `apply_and_concat(ntimes, apply_func, ...)` | Apply a function `ntimes` and concatenate results as new columns |
| `broadcast(*others, **kwargs)` | Bring this and other arrays to a common shape |
| `broadcast_to(other, **kwargs)` | Broadcast this array to match the shape of `other` |
| `make_symmetric()` | Convert a Series to a symmetric DataFrame |
| `unstack_to_array()` | Unstack a multi-indexed Series to an N-dimensional array |

The `apply_and_concat` pattern is particularly important for indicator computation — it runs an apply function `n` times (once per parameter combination) and stacks the outputs as columns:

```python
df.vbt.apply_and_concat(
    ntimes,             # number of output columns
    apply_func,         # Numba-compiled function(i, a, *args) -> col_array
    *args,
    wrap_kwargs=dict(columns=new_columns)
)
```

Sources: [vectorbt/base/accessors.py:80-250]()

## Numba Integration System

The accessor system heavily leverages Numba-compiled functions for high-performance operations through the `attach_nb_methods` decorator and configuration system.

### Numba Method Attachment

```mermaid
graph LR
    subgraph "nb_config Structure"
        A["nb_config"] --> B["'rolling_mean'"]
        A --> C["'fillna'"]
        A --> D["'cumsum'"]

        B --> E["func: nb.rolling_mean_nb"]
        B --> F["path: 'vectorbt.generic.nb.rolling_mean_nb'"]

        C --> G["func: nb.fillna_nb"]
        C --> H["path: 'vectorbt.generic.nb.fillna_nb'"]

        D --> I["func: nb.nancumsum_nb"]
        D --> J["is_reducing: True"]
    end

    subgraph "Generated Methods"
        K["df.vbt.rolling_mean()"] --> E
        L["df.vbt.fillna()"] --> G
        M["df.vbt.cumsum()"] --> I
    end

    E --> N["nb.rolling_mean_nb(arr, window, minp)"]
    G --> O["nb.fillna_nb(arr, value)"]
    I --> P["nb.nancumsum_nb(arr)"]
```

Sources: [vectorbt/generic/accessors.py:284-306](), [vectorbt/generic/nb.py:716-755](), [vectorbt/generic/decorators.py]()

### Core Numba Functions

The system provides access to a comprehensive set of Numba-compiled functions for data manipulation:

| Function Category | Methods | Numba Implementation |
|------------------|---------|---------------------|
| **Shifting** | `bshift`, `fshift` | `nb.bshift_nb`, `nb.fshift_nb` |
| **Filling** | `fillna`, `bfill`, `ffill` | `nb.fillna_nb`, `nb.bfill_nb`, `nb.ffill_nb` |
| **Rolling** | `rolling_min`, `rolling_max`, `rolling_mean` | `nb.rolling_min_nb`, `nb.rolling_max_nb`, `nb.rolling_mean_nb` |
| **Expanding** | `expanding_min`, `expanding_max`, `expanding_mean` | `nb.expanding_min_nb`, `nb.expanding_max_nb`, `nb.expanding_mean_nb` |
| **Cumulative** | `cumsum`, `cumprod` | `nb.nancumsum_nb`, `nb.nancumprod_nb` |

Sources: [vectorbt/generic/accessors.py:284-306](), [vectorbt/generic/nb.py:645-1040]()

## Advanced Apply Operations

The accessor system provides powerful apply functions that enable custom Numba-compiled operations on data.

### Apply Function Types

```mermaid
graph TB
    subgraph "Apply Operations"
        A["apply_along_axis()"] --> B["Apply function on columns/rows"]
        C["rolling_apply()"] --> D["Apply function in rolling windows"]
        E["expanding_apply()"] --> F["Apply function in expanding windows"]
        G["groupby_apply()"] --> H["Apply function on grouped data"]
        I["resample_apply()"] --> J["Apply function on resampled data"]
    end

    subgraph "Function Signatures"
        K["apply_func_nb(col, array, *args)"]
        L["apply_func_nb(i, col, window_array, *args)"]
        M["apply_func_nb(i, col, expanding_array, *args)"]
        N["apply_func_nb(idxs, col, group_array, *args)"]
        O["apply_func_nb(idxs, col, resample_array, *args)"]
    end

    subgraph "Matrix Operations"
        P["on_matrix=True"] --> Q["apply_func_nb(i, matrix, *args)"]
        P --> R["Process all columns simultaneously"]
    end

    B --> K
    D --> L
    F --> M
    H --> N
    J --> O

    C --> P
    E --> P
    G --> P
    J --> P
```

Sources: [vectorbt/generic/accessors.py:428-595](), [vectorbt/generic/nb.py:1045-1177]()

## Reduction and Aggregation System

The accessor provides comprehensive reduction operations for computing statistics and aggregating data across different dimensions.

### Reduction Operations

```mermaid
graph TB
    subgraph "Reduction Methods"
        A["reduce()"] --> B["Custom reduction function"]
        C["min()"] --> D["Minimum values"]
        E["max()"] --> F["Maximum values"]
        G["mean()"] --> H["Mean values"]
        I["median()"] --> J["Median values"]
        K["std()"] --> L["Standard deviation"]
        M["sum()"] --> N["Sum values"]
        O["count()"] --> P["Count non-NaN values"]
    end

    subgraph "Index-Returning Methods"
        Q["idxmin()"] --> R["Index of minimum"]
        S["idxmax()"] --> T["Index of maximum"]
    end

    subgraph "Array-Returning Methods"
        U["describe()"] --> V["Descriptive statistics"]
        W["value_counts()"] --> X["Value frequency counts"]
    end

    subgraph "Grouping Support"
        Y["group_by parameter"] --> Z["Reduce by groups"]
        Y --> AA["flatten parameter"]
        Y --> BB["Group aggregation"]
    end

    B --> Y
    D --> Y
    F --> Y
    H --> Y
```

Sources: [vectorbt/generic/accessors.py:666-778](), [vectorbt/generic/accessors.py:780-872](), [vectorbt/generic/accessors.py:914-1027]()

## Sklearn Transformer Integration

The accessor system integrates with scikit-learn transformers through the `attach_transform_methods` decorator, providing data preprocessing capabilities.

### Transform Method Generation

```mermaid
graph LR
    subgraph "transform_config"
        A["'scale'"] --> B["StandardScaler"]
        C["'normalize'"] --> D["Normalizer"]
        E["'binarize'"] --> F["Binarizer"]
        G["'minmax_scale'"] --> H["MinMaxScaler"]
        I["'robust_scale'"] --> J["RobustScaler"]
        K["'quantile_transform'"] --> L["QuantileTransformer"]
    end

    subgraph "Generated Methods"
        M["df.vbt.scale()"] --> B
        N["df.vbt.normalize()"] --> D
        O["df.vbt.binarize()"] --> F
        P["df.vbt.minmax_scale()"] --> H
    end

    subgraph "Transformer Pipeline"
        Q["fit_transform()"] --> R["Reshape to 2D"]
        R --> S["Apply sklearn transformer"]
        S --> T["Reshape back to original"]
        T --> U["Wrap in pandas object"]
    end

    B --> Q
    D --> Q
    F --> Q
    H --> Q
```

Sources: [vectorbt/generic/accessors.py:316-353](), [vectorbt/generic/decorators.py]()

## Statistics and Metrics System

The accessor provides a comprehensive statistics system through the `StatsBuilderMixin` integration.

### Statistics Configuration

```mermaid
graph TB
    subgraph "Core Stats Metrics"
        A["_metrics Config"] --> B["start: wrapper.index[0]"]
        A --> C["end: wrapper.index[-1]"]
        A --> D["period: len(wrapper.index)"]
        A --> E["count: 'count' method"]
        A --> F["mean: 'mean' method"]
        A --> G["std: 'std' method"]
        A --> H["min/max: 'min'/'max' methods"]
    end

    subgraph "Index Metrics"
        I["idx_min: 'idxmin' method"] --> J["Min Index"]
        K["idx_max: 'idxmax' method"] --> L["Max Index"]
    end

    subgraph "Value Counts"
        M["value_counts"] --> N["resolve_value_counts=True"]
        M --> O["check_has_mapping=True"]
        M --> P["Uses mapping for categorization"]
    end

    subgraph "Usage"
        Q["df.vbt.stats()"] --> R["Aggregate all metrics"]
        S["df.vbt.stats(column='a')"] --> T["Single column stats"]
        U["df.vbt.stats(group_by=groups)"] --> V["Grouped stats"]
    end

    A --> Q
    I --> Q
    M --> Q
```

Sources: [vectorbt/generic/accessors.py:1085-1165](), [vectorbt/generic/stats_builder.py]()

## Data Splitting and Validation

The accessor system provides sophisticated data splitting capabilities for time series validation and backtesting scenarios.

### Splitting Methods

```mermaid
graph TB
    subgraph "Split Types"
        A["split()"] --> B["Generic sklearn splitter"]
        C["range_split()"] --> D["Fixed range splits"]
        E["rolling_split()"] --> F["Rolling window splits"]
        G["expanding_split()"] --> H["Expanding window splits"]
    end

    subgraph "Split Outputs"
        I["(train_data, train_indexes)"] --> J["Training sets"]
        K["(test_data, test_indexes)"] --> L["Testing sets"]
        M["Multiple tuples"] --> N["Multiple splits"]
    end

    subgraph "Parameters"
        O["n: number of splits"]
        P["range_len: length of ranges"]
        Q["window_len: rolling window size"]
        R["set_lens: train/test lengths"]
        S["left_to_right: split direction"]
    end

    B --> I
    D --> I
    F --> I
    H --> I

    C --> O
    C --> P
    E --> Q
    E --> R
    E --> S
```

Sources: [vectorbt/generic/accessors.py:1440-1690](), [vectorbt/generic/splitters.py]()

## Usage Patterns and Examples

The accessor system enables fluent, method-chained operations on pandas objects with high-performance Numba backends.

### Common Usage Patterns

```mermaid
graph LR
    subgraph "Data Preparation"
        A["df.vbt.fillna(0)"] --> B["Fill missing values"]
        C["df.vbt.bshift(1)"] --> D["Shift data backward"]
        E["df.vbt.scale()"] --> F["Standardize data"]
    end

    subgraph "Technical Analysis"
        G["df.vbt.rolling_mean(20)"] --> H["Moving averages"]
        I["df.vbt.expanding_max()"] --> J["Running maximum"]
        K["df.vbt.ewm_mean(span=10)"] --> L["Exponential smoothing"]
    end

    subgraph "Custom Operations"
        M["df.vbt.apply_along_axis(func_nb, axis=0)"] --> N["Column-wise functions"]
        O["df.vbt.rolling_apply(window, func_nb)"] --> P["Rolling custom functions"]
        Q["df.vbt.reduce(func_nb)"] --> R["Aggregation functions"]
    end

    subgraph "Statistics"
        S["df.vbt.stats()"] --> T["Comprehensive statistics"]
        U["df.vbt.describe()"] --> V["Descriptive statistics"]
        W["df.vbt.value_counts()"] --> X["Frequency counts"]
    end
```

Sources: [vectorbt/generic/accessors.py:16-22](), [tests/test_generic.py:77-1624]()

---

# Page: Array Operations and Broadcasting

# Array Operations and Broadcasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_base.py](tests/test_base.py)
- [tests/test_indicators.py](tests/test_indicators.py)
- [tests/test_returns.py](tests/test_returns.py)
- [vectorbt/base/accessors.py](vectorbt/base/accessors.py)
- [vectorbt/base/array_wrapper.py](vectorbt/base/array_wrapper.py)
- [vectorbt/base/column_grouper.py](vectorbt/base/column_grouper.py)
- [vectorbt/base/combine_fns.py](vectorbt/base/combine_fns.py)
- [vectorbt/base/index_fns.py](vectorbt/base/index_fns.py)
- [vectorbt/base/indexing.py](vectorbt/base/indexing.py)
- [vectorbt/base/reshape_fns.py](vectorbt/base/reshape_fns.py)
- [vectorbt/utils/config.py](vectorbt/utils/config.py)

</details>



This page covers essential array and indexing utilities within `vectorbt.base` that underpin the library's high-performance, vectorized computations. Specifically, it documents:

- **`reshape_fns`** ([vectorbt/base/reshape_fns.py]()) — functions for reshaping arrays, tiling, repeating, broadcasting, and unstacking pandas objects and NumPy arrays.
- **`index_fns`** ([vectorbt/base/index_fns.py]()) — utilities for constructing, combining, stacking, and aligning pandas Index/columns.
- **`indexing`** ([vectorbt/base/indexing.py]()) — abstractions for pandas-like indexing on user-defined classes.
- **`combine_fns`** ([vectorbt/base/combine_fns.py]()) — mechanisms for applying functions over iterable argument sets and concatenating results efficiently, including Numba-compiled variants.
- **`ColumnGrouper`** ([vectorbt/base/column_grouper.py]()) — class managing column metadata for grouped columns, enabling group-based operations and checks.
- **`ArrayWrapper`** ([vectorbt/base/array_wrapper.py]()) — class that wraps raw NumPy arrays with pandas-like metadata (index, columns, grouping), enabling seamless conversions and metadata-aware operations. It is the key abstraction bridging between pandas and the vectorized NumPy/Numba backend.

These components collectively enable vectorbt’s core design of fast, metadata-preserving vectorized computations with pandas compatibility and flexibly-managed column/group metadata.

---

## Overview and Data Flow

Vectorbt’s array operations handle heterogeneous pandas and NumPy inputs by:

1. Converting inputs to NumPy arrays or preserving pandas objects based on context.
2. Aligning and broadcasting arrays to compatible shapes, with attention to pandas indexes and columns.
3. Wrapping output arrays back into pandas Series/DataFrames with appropriate metadata.
4. Supporting flexible virtual broadcasting for efficient indexing in compiled code via Numba.
5. Managing column grouping metadata through `ColumnGrouper` and integrating that metadata in `ArrayWrapper`.

**High-Level Data Flow Diagram**

```mermaid
graph LR
    subgraph InputArrays
        A1["Input Array/Series/DataFrame"]
        A2["Input Array/Series/DataFrame"]
        An["..."]
    end

    subgraph ReshapeFns[reshape_fns]
        Bc["broadcast() / broadcast_to()"]
        TileRepeat["tile() / repeat()"]
        Unstack["unstack_to_array() / unstack_to_df()"]
        FlexIdx["flex_choose_i_and_col_nb() / flex_select_nb()"]
    end

    subgraph IndexFns[index_fns]
        StackIdx["stack_indexes() / combine_indexes()"]
        RepeatIdx["repeat_index() / tile_index()"]
        AlignIdx["align_index_to() / align_indexes()"]
        ModifyLvl["drop_levels() / rename_levels() / drop_redundant_levels()"]
    end

    subgraph CombineFns[combine_fns]
        ApplyConcat["apply_and_concat_one() / apply_and_concat_multiple()"]
        NumbaVariants["apply_and_concat_one_nb(), ..."]
    end

    subgraph ColumnGrouperModule
        ColumnGrouper["ColumnGrouper"]
    end

    subgraph ArrayWrapperModule[array_wrapper]
        ArrayWrapper["ArrayWrapper"]
        Wrapping["Wrapping (base class)"]
    end

    InputArrays --> Bc
    Bc --> IndexFns
    Bc --> ArrayWrapper
    TileRepeat --> ArrayWrapper
    Unstack --> ArrayWrapper
    FlexIdx -->|Virtual Indexing| CombineFns
    CombineFns --> ArrayWrapper
    ColumnGrouper --> ArrayWrapper
    Wrapping --> ArrayWrapper
```

- Inputs flow through `reshape_fns.broadcast()` or tiling to align shapes and metadata.
- Indexes and columns are manipulated via `index_fns` for rendering correct pandas metadata.
- `ColumnGrouper` manages grouping metadata and is used internally by `ArrayWrapper`.
- `ArrayWrapper` stores the resulting metadata and provides wrapping/unwrapping methods.
- `combine_fns` orchestrates iterative application of functions over parameter grids with concatenation.
- `flex_choose_i_and_col_nb()` and `flex_select_nb()` enable virtual broadcasting to avoid memory overhead.

**Sources**: [vectorbt/base/reshape_fns.py:1-970](), [vectorbt/base/index_fns.py:1-415](), [vectorbt/base/array_wrapper.py:1-192](), [vectorbt/base/column_grouper.py:1-189](), [vectorbt/base/combine_fns.py:1-192]()

---

## 1. `reshape_fns` — Array Reshaping and Broadcasting

### 1.1 Dimensionality Conversion

`reshape_fns` includes functions to convert arrays flexibly between different dimensionalities while preserving pandas semantics:

- `to_any_array(arg, raw=False)` — Converts any input to a NumPy array unless it is already a pandas object (when `raw=False`).
- `to_pd_array(arg)` — Converts any array-like input forcibly to pandas Series (1D) or DataFrame (2D).
- `to_1d(arg, raw=False)` — Converts input to 1D array/Series, collapsing single-column 2D inputs.
- `to_2d(arg, raw=False, expand_axis=1)` — Converts input to 2D array/DataFrame, expanding 1D inputs along axis 1 (columns) by default.
- `soft_to_ndim(arg, ndim, raw=False)` — Attempts conditional coercion to specified dimension (1 or 2).

These functions alleviate dimensional mismatches in vectorized workflows, allowing consistent downstream broadcasting.

---

### 1.2 Tiling and Repeating

Two types of repetition operations exist to reshape arrays:

| Operation | Description | Pandas Metadata Behavior |
|-----------|-------------|--------------------------|
| `tile(arg, n, axis=1)` | Repeat the entire array `n` times along an axis | Repeats index/columns as blocks (`tile_index`) |
| `repeat(arg, n, axis=1)` | Repeat each element in the array `n` times individually along an axis | Repeats index/columns element-wise (`repeat_index`) |

`tile` is suitable for replicating blocks (e.g., parameter grids), `repeat` for replicating each entry (e.g., copying values per sub-parameter).

---

### 1.3 Broadcasting

#### The `broadcast` Function

- Takes several arrays/objects and broadcasts them to a common shape following NumPy broadcasting rules, but enhanced with pandas index/column alignment.
- Supports flexible alignment of indexes (`align_index`) and columns (`align_columns`).
- Constructs resulting index/columns according to specified `index_from` and `columns_from` rules (`stack`, `strict`, `reset`, integer selection, etc.).
- Returns output arrays wrapped in pandas objects where appropriate.

#### `broadcast_index`

- Implements logic to produce the broadcasted index or columns for results.
- Respects configurable strategies for stacking, strictness, and resetting indexes.
- Checks broadcast compatibility and may repeat single-element indexes when broadcasting arrays of different lengths.

#### Specialized Variants

- `broadcast_to` — broadcast first argument to shape/metadata of second.
- `broadcast_to_array_of` — broadcast scalar/1D param to array with prepended dimension.
- `broadcast_to_axis_of` — broadcast first array to shape of second only along a single axis.

---

### 1.4 Unstacking MultiIndex

Functions support reshaping from pandas MultiIndex to multi-dimensional NumPy arrays or DataFrames for downstream vectorized operations:

- `unstack_to_array(arg, levels=None)` — Converts MultiIndex Series/DataFrame into N-dim times-series array.
- `unstack_to_df(arg, index_levels=None, column_levels=None, symmetric=False, sort=True)` — Converts MultiIndex Series/DataFrame into DataFrame by splitting index levels into rows and columns.
- `make_symmetric(arg, sort=True)` — Converts DataFrame to symmetric matrix with identical index and columns.

---

### 1.5 Flexible Indexing with Numba

To avoid the memory overhead of physical broadcasting, flexible indexing functions provide virtual broadcasting:

- `flex_choose_i_and_col_nb(a, flex_2d=True)` — Determines how to index `a` in loops depending on its shape.
- `flex_select_nb(a, i, col, flex_i, flex_col, flex_2d=True)` — Selects elements using flexible virtual indexing.
- `flex_select_auto_nb(a, i, col, flex_2d=True)` — Shortcut that combines the above two in one call.

This approach allows compiled Numba functions to iterate over uniformly-shaped outputs without physically broadcasting all inputs.

**Sample Usage in Numba**:

```python
@njit
def add_nb(arr1, arr2, output):
    fi1, fc1 = flex_choose_i_and_col_nb(arr1)
    fi2, fc2 = flex_choose_i_and_col_nb(arr2)
    for i in range(output.shape[0]):
        for col in range(output.shape[1]):
            output[i, col] = flex_select_nb(arr1, i, col, fi1, fc1) + flex_select_nb(arr2, i, col, fi2, fc2)
    return output
```

---

## 2. `index_fns` — Index/Columns Utilities

This module provides many functions to manipulate and construct pandas Index and MultiIndex efficiently.

### Key Functions

- `to_any_index(index_like)` — Converts to a pandas Index.
- `get_index(arg, axis)` — Extracts the index (axis=0) or columns (axis=1) from a pandas Series/DataFrame.
- `repeat_index(index, n, ignore_default=None)` — Repeat each element `n` times, with special handling for simple RangeIndexes.
- `tile_index(index, n, ignore_default=None)` — Repeat whole index `n` times.
- `stack_indexes(indexes, drop_duplicates=True, keep='last', drop_redundant=True)` — Stack indexes to create a MultiIndex.
- `combine_indexes(indexes, ignore_default=None, **kwargs)` — Cartesian product combination of multiple indexes.
- `drop_levels(index, levels)` — Remove levels by name or position.
- `rename_levels(index, name_dict)` — Rename levels by dictionary.
- `drop_redundant_levels(index)` — Remove levels with all same values or simple ranges.
- `drop_duplicate_levels(index, keep='last')` — Removes duplicate levels from MultiIndex.
- `select_levels(index, level_names)` — Selects specific levels of a MultiIndex.
- `align_index_to(index1, index2)` — Returns a slice to align `index1` to `index2`.
- `align_indexes(indexes)` — Align multiple indexes to each other.

### Alignment Rules

- Alignment requires the second index to be a subset of the first without duplicates.
- Aligning MultiIndex uses level names to find common levels.

---

## 3. `indexing` — Pandas-like Indexing Abstractions

The `indexing` module implements base classes to provide `.loc`, `.iloc`, `.xs`, and `__getitem__` indexing for user-defined classes encapsulating pandas objects.

- `IndexingBase` defines interface for `.indexing_func` accepting a pandas indexing function to be applied to underlying pandas objects.
- `LocBase` implements base for `.loc` or `.iloc` indexers.
- `iLoc` and `Loc` classes forward `.iloc` and `.loc` operations respectively.
- `PandasIndexer` class implements `.iloc`, `.loc`, `.xs`, and `__getitem__` with forwarding to contained pandas objects.

This allows complex classes (like `ArrayWrapper`) holding one or many pandas objects to use natural pandas indexing syntax without redefining all logic.

---

## 4. `combine_fns` — Apply and Combine Functions

Designed to apply a user function or Numba-compiled function repeatedly over an integer range, combine the outputs by concatenation:

- `apply_and_concat_none(n, apply_func, *args, **kwargs)` — Calls `apply_func(i, *args)` `n` times producing no output (useful for in-place operations).
- `apply_and_concat_one(n, apply_func, *args, **kwargs)` — Calls `apply_func(i, *args)` producing one array output per iteration, concatenated column-wise.
- `apply_and_concat_multiple(n, apply_func, *args, **kwargs)` — Like above but for multiple array outputs per iteration.
- Numba-compiled counterparts exist: `apply_and_concat_none_nb`, `apply_and_concat_one_nb`, `apply_and_concat_multiple_nb`.
- `select_and_combine(i, obj, others, combine_func, *args)` and Numba version select and combine elements from `obj` and `others[i]`.

These functions are building blocks for factory-based iterated computations used by indicators, signals, etc.

---

## 5. `ColumnGrouper` — Grouping Columns Metadata

`ColumnGrouper` encapsulates metadata and logic for grouping columns in pandas DataFrames:

- Input: `columns` (Index) and `group_by` (grouping mapper).
- Supports boolean, int, str, sequences as grouping mappers.
- Converts grouping to an index for grouping and stores internally.
- Provides group-related properties, e.g., number of groups, group lengths.
- Caches group indices and validates grouping coherence.
- Methods to enable/disable grouping and check permissions (`allow_enable`, `allow_disable`, `allow_modify`).
- Integration with `ArrayWrapper` for managing grouped column metadata.

---

## 6. `ArrayWrapper` — Wrapping NumPy Arrays with Metadata

Central to vectorbt’s pandas/NumPy bridge, `ArrayWrapper` stores all necessary metadata:

- **Index**: pandas Index for the rows.
- **Columns**: pandas Index for the columns.
- **ndim**: dimensionality.
- **freq**: optional frequency (for datetime-indexed time series).
- **group_by, group_select, column_only_select, grouped_ndim**: flags and attributes related to column grouping and indexing modes.

### Principal Features

- Initialization accepts an index, columns, ndim, frequency, and optional grouping parameters.
- Holds a `ColumnGrouper` instance managing column grouping.
- Implements pandas-like `.loc`, `.iloc`, `.xs` by forwarding to underlying pandas objects.
- Methods `wrap(array)` and `wrap_reduced(array)` convert NumPy arrays back to pandas objects matching stored metadata.
- Supports indexing with group awareness and options to index columns only or groups instead of columns.
- Designed as an immutable container with `replace` method to create modified copies.
- Supports `.regroup()` to assign new groupings dynamically.
- Integrates with vectorbt accessors and other subsystems for full pandas-like interoperability.

**Example:**

```python
import vectorbt as vbt
import numpy as np

aw = vbt.ArrayWrapper(index=['x', 'y', 'z'], columns=['a', 'b', 'c'], ndim=2)
arr = np.random.uniform(size=(3, 3))
df = aw.wrap(arr)
print(df)
```

Outputs a DataFrame with index `['x', 'y', 'z']` and columns `['a', 'b', 'c']`.

---

## Summary

Vectorbt's array operations and broadcasting subsystem, integrating `reshape_fns`, `index_fns`, `indexing`, `combine_fns`, `ColumnGrouper`, and `ArrayWrapper`, provide:

- Robust, metadata-preserving reshaping, tiling, and broadcasting of arrays and pandas objects.
- Support for advanced index/column schema manipulations, including multi-level index stacking and alignment.
- Virtual broadcasting indexing for high-efficiency compiled code using flexible indexing modes.
- Group-aware operations with column grouping metadata management.
- Seamless wrapping/unwrapping between NumPy arrays and pandas Series/DataFrames.

These utilities form the foundational layer enabling fast, vectorized backtesting computations in vectorbt while maintaining pandas interoperability and user-friendly syntax.

---

## References

- [vectorbt/base/reshape_fns.py:1-970]()
- [vectorbt/base/index_fns.py:1-415]()
- [vectorbt/base/indexing.py:1-194]()
- [vectorbt/base/combine_fns.py:1-192]()
- [vectorbt/base/column_grouper.py:1-189]()
- [vectorbt/base/array_wrapper.py:1-192]()

---

# Page: Configuration and Caching

# Configuration and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_utils.py](tests/test_utils.py)
- [vectorbt/_settings.py](vectorbt/_settings.py)
- [vectorbt/generic/plotting.py](vectorbt/generic/plotting.py)
- [vectorbt/utils/__init__.py](vectorbt/utils/__init__.py)
- [vectorbt/utils/checks.py](vectorbt/utils/checks.py)
- [vectorbt/utils/decorators.py](vectorbt/utils/decorators.py)
- [vectorbt/utils/figure.py](vectorbt/utils/figure.py)
- [vectorbt/utils/mapping.py](vectorbt/utils/mapping.py)
- [vectorbt/utils/template.py](vectorbt/utils/template.py)

</details>



This page covers the configuration management and caching infrastructure in `vectorbt.utils`. These modules underpin the entire library: `Config` is used for settings, indicator definitions, and serializable state; `cached_property`/`cached_method` are used throughout `base`, `generic`, and other modules for performance; `checks` provides runtime validation used everywhere.

Related pages: page 7.1 (Pandas Accessors) uses `Configured` as a base class; page 7.2 (Array Operations) uses `cached_property` extensively on `ArrayWrapper`.

## Configuration System Architecture

The configuration system is built around the `Config` class in `vectorbt/utils/config.py`. `Config` extends Python's built-in `dict` with nested update support, copy modes, key protection, and serialization. The `Configured` class is a companion mixin that allows any object to store and replay its constructor arguments via a `Config` instance.

**Class Hierarchy: `vectorbt/utils/config.py`**

```mermaid
graph TD
    dict["dict (Python built-in)"]
    Config["Config"]
    atomic_dict["atomic_dict"]
    Pickleable["Pickleable"]
    Configured["Configured"]
    Documented["Documented\n(vectorbt.utils.docs)"]

    dict --> Config
    dict --> atomic_dict
    Documented --> Config
    Pickleable --> Configured
    Documented --> Configured
```

**`Config` Constructor Parameters and Key Operations**

```mermaid
graph LR
    subgraph "Init params"
        dct["dct\n(initial dict)"]
        copy_kwargs["copy_kwargs\n(copy_mode, nested)"]
        reset_dct["reset_dct\n(snapshot for reset)"]
        reset_dct_copy_kwargs["reset_dct_copy_kwargs"]
        frozen_keys["frozen_keys\n(bool)"]
        readonly["readonly\n(bool)"]
        nested["nested\n(bool)"]
        convert_dicts["convert_dicts\n(bool)"]
        as_attrs["as_attrs\n(bool)"]
    end
    subgraph "Key methods"
        setitem["__setitem__(force=)"]
        delitem["__delitem__(force=)"]
        update_m["update(force=)"]
        copy_m["copy()"]
        reset_m["reset()"]
        merge_with["merge_with()"]
    end
    subgraph "Serialization (from Pickleable)"
        dumps["dumps()"]
        loads["loads()"]
        save["save(fname)"]
        load["load(fname)"]
    end

    dct --> setitem
    copy_kwargs --> copy_m
    reset_dct --> reset_m
    frozen_keys --> setitem
    readonly --> setitem
    nested --> update_m
    convert_dicts --> setitem
    as_attrs --> setitem
    dumps --> save
    loads --> load
```

Sources: [vectorbt/utils/config.py:110-221]()

## Config Class

The `Config` class is the central configuration container. It extends `dict` with the following features:

| Feature | Parameter | Behavior |
|---------|-----------|----------|
| Nested operations | `nested=True` | `update()` / `merge_with()` recurse into child dicts |
| Copy mode on init | `copy_kwargs={'copy_mode': ...}` | `'shallow'` copies keys only; `'hybrid'` copies values with `copy.copy`; `'deep'` uses `deepcopy` |
| Reset snapshot | `reset_dct=...` | `reset()` restores the dict to this snapshot |
| Key protection | `frozen_keys=True` | Adding or removing keys raises an error |
| Read-only | `readonly=True` | All mutations raise an error; can be bypassed with `force=True` |
| Attribute access | `as_attrs=True` | Keys are exposed as instance attributes |
| Auto-convert | `convert_dicts=True` | Plain `dict` values are wrapped as `Config` on insertion |

### Protection Override

`__setitem__`, `__delitem__`, and `update()` all accept a `force` keyword argument. When `force=True`, `frozen_keys` and `readonly` checks are bypassed. This is used internally by `copy_dict` and `merge_dicts` when constructing new instances.

### `atomic_dict`

`atomic_dict` is a `dict` subclass [vectorbt/utils/config.py:71-73]() that signals to `merge_dicts` and `update_dict` that this value should be treated as a single atomic unit rather than recursively merged.

### Utility Functions

| Function | Signature | Purpose |
|----------|-----------|---------|
| `copy_dict` | `(dct, copy_mode, nested)` | Copy a dict using shallow/hybrid/deep mode |
| `update_dict` | `(x, y, nested, force, same_keys)` | Update `x` with `y`, optionally recursive |
| `merge_dicts` | `(*dicts, to_dict, copy_mode, nested, same_keys)` | Merge multiple dicts left-to-right |
| `convert_to_dict` | `(dct, nested)` | Strip Config metadata, return plain `dict` |
| `get_func_kwargs` | `(func)` | Return `{name: default}` for all defaulted parameters |
| `get_func_arg_names` | `(func, arg_kind)` | Return ordered list of parameter names |
| `resolve_dict` | `(dct, i)` | Select a sub-dict by index or return copy |

Sources: [vectorbt/utils/config.py:71-221]()

### `Pickleable` and Serialization

`Pickleable` [vectorbt/utils/config.py:228-275]() is a base class that adds `dumps()`, `loads()`, `save(fname)`, and `load(fname)` via Python's `pickle` module. Both `Config` and `Configured` inherit this. `dill` is also imported for extended serialization support.

### `Configured` Class

`Configured` is a base class for any vectorbt object that needs to store its constructor arguments for later replay. It wraps all `__init__` keyword arguments in a `Config` instance and exposes:

- `config` — the stored `Config` instance
- `replace(**kwargs)` — return a new instance with updated config values
- `copy()` — shallow copy via `replace()`
- `dumps()` / `loads()` — serialize/deserialize the full object
- `writeable_attrs` — list of mutable attributes that `replace()` updates directly

Many key classes use `Configured` as a base: `Data`, `DataUpdater`, `ArrayWrapper` wrappers, accessors, and `Portfolio`.

**`Configured` as used in the codebase**

```mermaid
graph TD
    Configured["Configured\n(vectorbt/utils/config.py)"]
    Data["Data\n(vectorbt/data/base.py)"]
    DataUpdater["DataUpdater\n(vectorbt/data/updater.py)"]
    Wrapping["Wrapping\n(vectorbt/base/array_wrapper.py)"]
    BaseAccessor["BaseAccessor\n(vectorbt/base/accessors.py)"]
    Gauge["Gauge\n(vectorbt/generic/plotting.py)"]
    Bar["Bar\n(vectorbt/generic/plotting.py)"]

    Configured --> Data
    Configured --> DataUpdater
    Configured --> Wrapping
    Configured --> BaseAccessor
    Configured --> Gauge
    Configured --> Bar
```

Sources: [vectorbt/utils/config.py:228-275](), [vectorbt/data/updater.py:16-17](), [vectorbt/data/base.py:291-295](), [vectorbt/generic/plotting.py:64](), [vectorbt/generic/plotting.py:169]()

## Global Settings: `vbt.settings`

`vbt.settings` is a module-level `Config` instance defined in `vectorbt/_settings.py`. It is structured as a nested dict with per-module sub-configs. Modules read their settings at call time using `settings[<key>]`, so changes to `vbt.settings` take effect immediately without restarting.

**`vbt.settings` top-level keys**

| Key | Module | Notable sub-keys |
|-----|--------|-----------------|
| `'engine'` | Global | `'auto'`, `'numba'`, `'rust'` |
| `'numba'` | Numba checks | `check_func_type`, `check_func_suffix` |
| `'config'` | `Config` defaults | `copy_kwargs`, `frozen_keys`, `readonly`, `nested`, `convert_dicts`, `as_attrs` |
| `'configured'` | `Configured` defaults | `config` (for `Config` instance) |
| `'caching'` | `vectorbt/utils/decorators.py` | `enabled`, `whitelist`, `blacklist` |
| `'broadcasting'` | `vectorbt/base/reshape_fns.py` | `align_index`, `align_columns`, `index_from`, `columns_from` |
| `'array_wrapper'` | `vectorbt/base/array_wrapper.py` | `column_only_select`, `group_select`, `freq`, `silence_warnings` |
| `'datetime'` | `vectorbt/utils/datetime_.py` | `naive_tz`, `to_py_timezone` |
| `'data'` | `vectorbt/data/base.py` | `tz_localize`, `tz_convert`, `missing_index`, `missing_columns`, `alpaca`, `binance`, `ccxt` |
| `'plotting'` | `vectorbt/generic/plotting.py` | `use_widgets`, `show_kwargs`, `color_schema`, `themes` |

The settings object supports dot-notation access for some top-level keys because `SettingsConfig` (which `settings` is an instance of) inherits from `Config` [vectorbt/_settings.py:91](). However, it's generally safer to use bracket notation as not all nested `Config` instances within `settings` expose their keys as attributes [vectorbt/_settings.py:28-43]().

Typical test setup/teardown pattern:

```python
# From tests/test_indicators.py
def setup_module():
    vbt.settings.caching.enabled = False
    vbt.settings.caching.whitelist = []
    vbt.settings.caching.blacklist = []

def teardown_module():
    vbt.settings.reset()  # restore all defaults
```

Sources: [vectorbt/_settings.py:114-697](), [vectorbt/_settings.py:91](), [vectorbt/_settings.py:28-43](), [tests/test_indicators.py:46-57](), [tests/test_base.py:59-73](), [tests/test_utils.py:37-45](), [vectorbt/data/custom.py:408-415]()

## Caching System

The caching decorators are defined in `vectorbt/utils/decorators.py`. They sit on top of a `should_cache()` decision function that consults `vbt.settings['caching']` at access time.

**Caching decorator and decision-function relationships**

```mermaid
graph TD
    custom_property["custom_property\n(stores func + flags)"]
    cached_property["cached_property\nextends custom_property"]
    custom_method["custom_method\n(stores func + flags)"]
    cached_method["cached_method\nextends custom_method via lru_cache"]
    should_cache["should_cache(func_name, instance, func, **flags)"]
    CacheCondition["CacheCondition\n(NamedTuple)"]
    caching_cfg["settings['caching']\nenabled / whitelist / blacklist"]

    custom_property --> cached_property
    custom_method --> cached_method
    cached_property --> should_cache
    cached_method --> should_cache
    should_cache --> CacheCondition
    should_cache --> caching_cfg
```

Sources: [vectorbt/utils/decorators.py:57-101](), [vectorbt/utils/decorators.py:126-288](), [vectorbt/utils/decorators.py:294-382](), [vectorbt/utils/decorators.py:397-465]()

### `cached_property`

`cached_property` [vectorbt/utils/decorators.py:294-342]() extends `custom_property`. On first access it calls `should_cache()`; if caching is enabled, the result is stored in `instance.__dict__` under the key `'__cached_' + property_name`. Subsequent accesses return the stored value without recomputing.

- Thread-safe via `RLock` (double-checked locking pattern).
- Cache can be cleared per-instance with `cached_property.clear_cache(instance)`.
- Flags can be attached: `@cached_property(my_flag=True)`.

### `cached_method`

`cached_method` [vectorbt/utils/decorators.py:397-465]() wraps a function with `functools.lru_cache` per instance. The LRU function itself is stored in `instance.__dict__` under `'__cached_' + method_name`.

- Falls back to direct call if `should_cache()` returns `False`.
- Falls back to direct call if any argument is not hashable.
- Accepts `maxsize` and `typed` parameters (mirroring `lru_cache` semantics).

### `should_cache` and `CacheCondition`

`should_cache()` [vectorbt/utils/decorators.py:126-288]() checks `settings['caching']` which has three keys:

| Key | Type | Effect |
|-----|------|--------|
| `enabled` | `bool` | Global fallback when no whitelist/blacklist condition matches |
| `whitelist` | `list[CacheCondition]` | If any condition matches at a better rank, caching is enabled |
| `blacklist` | `list[CacheCondition]` | If any condition matches at a better rank, caching is disabled |

When both whitelist and blacklist produce a match, the one with the lower (better) rank wins. If they tie, `enabled` is the tiebreaker.

### Cache Condition Ranking System

`CacheCondition` is a `NamedTuple` [vectorbt/utils/decorators.py:104-123]() with fields `instance`, `func`, `cls`, `base_cls`, `flags`, and `rank`. The specificity ranking used in `should_cache`:

| Rank | Fields present | Scope |
|------|---------------|-------|
| 0 | `instance` + `func` | Exact instance and function |
| 1 | `instance` + `flags` | Instance with flag match |
| 2 | `instance` | Any method on specific instance |
| 3 | `cls` + `func` | Exact class and function |
| 4 | `cls` + `flags` | Class with flag match |
| 5 | `cls` | Any method on specific class |
| 6 | `base_cls` + `func` | Base class and function |
| 7 | `base_cls` + `flags` | Base class with flag match |
| 8 | `base_cls` | Any method on base class hierarchy |
| 9 | `func` + `flags` | Function with flag match |
| 10 | `func` | Named function anywhere |
| 11 | `flags` | Methods with matching flags |

Sources: [vectorbt/utils/decorators.py:104-288]()

### `cached_property` Access Flow

**`cached_property.__get__` execution path**

```mermaid
flowchart TD
    access["Property accessed on instance"]
    call_should_cache["should_cache(name, instance, func, **flags)"]
    caching_off{"returns False?"}
    check_dict{"instance.__dict__\nhas __cached_name?"}
    acquire_lock["Acquire RLock"]
    recheck{"Still missing\nafter lock?"}
    compute["call self.func(instance)"]
    store["instance.__dict__[__cached_name] = val"]
    return_val["return val"]
    call_directly["call super().__get__ (no cache)"]

    access --> call_should_cache
    call_should_cache --> caching_off
    caching_off -->|"Yes"| call_directly
    caching_off -->|"No"| check_dict
    check_dict -->|"Yes"| return_val
    check_dict -->|"No"| acquire_lock
    acquire_lock --> recheck
    recheck -->|"No"| compute
    recheck -->|"Yes"| return_val
    compute --> store
    store --> return_val
```

Sources: [vectorbt/utils/decorators.py:294-342]()

## Other Decorators in `vectorbt/utils/decorators.py`

Beyond caching, `decorators.py` defines several utility decorators used across the codebase:

| Decorator / Class | Description |
|-------------------|-------------|
| `class_or_instancemethod` | Binds `self` to the class when called on the class, or to the instance when called on an instance. Extends `classmethod`. |
| `classproperty` | A property callable directly on a class (not just on instances). |
| `class_or_instanceproperty` | Combines both: `self` is the class or instance depending on how it is accessed. |
| `custom_property` | Base property that stores arbitrary flags alongside the function. Used as the base for `cached_property`. |
| `custom_method` | Base method wrapper that stores arbitrary flags. Used as the base for `cached_method`. |
| `attach_binary_magic_methods` | Class decorator that attaches arithmetic/comparison dunder methods (`__add__`, `__eq__`, etc.) using a config-driven `binary_magic_config`. |
| `attach_unary_magic_methods` | Class decorator that attaches unary dunder methods (`__neg__`, `__abs__`, etc.) using `unary_magic_config`. |

Sources: [vectorbt/utils/decorators.py:17-54](), [vectorbt/utils/decorators.py:57-101](), [vectorbt/utils/decorators.py:353-382]()

## `checks` Module

`vectorbt/utils/checks.py` provides runtime validation functions used throughout the codebase. These are called in constructors, reshape functions, and caching logic.

**Selected functions by category**

| Category | Functions |
|----------|-----------|
| Type predicates | `is_np_array`, `is_series`, `is_frame`, `is_pandas`, `is_any_array`, `is_sequence`, `is_iterable` |
| Numba | `is_numba_func` — checks `CPUDispatcher` type or `_nb` suffix when JIT is disabled |
| Rust | `is_rust_func` — checks if function is from `vectorbt_rust` module or ends with `_rs` |
| Engine dispatch | `is_engine_dispatch_func` — checks if function is in a `dispatch.py` module and accepts `engine` arg |
| Engine compatibility | `is_engine_compatible_func` — checks if a function can be used with a given engine (`'auto'`, `'numba'`, `'rust'`) |
| Hashability | `is_hashable` — used by `cached_method` before calling LRU cache |
| Index equality | `is_index_equal`, `is_default_index` |
| Misc | `is_namedtuple`, `func_accepts_arg`, `is_equal` |
| Assert variants | `assert_instance_of`, `assert_numba_func`, `assert_not_none`, `assert_type_equal`, `assert_meta_equal`, etc. |

`is_numba_func` [vectorbt/utils/checks.py:80-93]() respects the `settings['numba']` configuration:
- If `check_func_type` is disabled, always returns `True`.
- If the `NUMBA_DISABLE_JIT=1` environment variable is set and `check_func_suffix` is enabled, accepts any function whose `__name__` ends in `_nb`.

`is_rust_func` [vectorbt/utils/checks.py:97-111]() checks if a function's module starts with `vectorbt_rust` or its name ends with `_rs`.

`is_engine_compatible_func` [vectorbt/utils/checks.py:126-142]() uses `vbt.settings['engine']` to determine if a function is compatible with the currently configured engine.

Sources: [vectorbt/utils/checks.py:22-175](), [vectorbt/utils/checks.py:80-93](), [vectorbt/utils/checks.py:97-111](), [vectorbt/utils/checks.py:126-142]()

## Templates and Mapping Utilities

The `vectorbt.utils.template` module provides classes for dynamic string substitution and expression evaluation, while `vectorbt.utils.mapping` offers utilities for transforming and applying mappings.

### `vectorbt.utils.template`

This module defines classes that act as placeholders for values to be resolved at a later stage, often used in configuration or plotting.

| Class | Description |
|-------|-------------|
| `Sub` | Represents a string template (`string.Template`) whose parts can be substituted using a mapping. |
| `Rep` | Represents a key that should be replaced by its corresponding value from a mapping. |
| `RepEval` | Represents an expression string that should be evaluated using a mapping as local variables. |
| `RepFunc` | Represents a function that should be called, with arguments drawn from a mapping. |

The `deep_substitute` function [vectorbt/utils/template:176-255]() recursively traverses an object (dicts, lists, tuples, sets) and substitutes any `Sub`, `Rep`, `RepEval`, or `RepFunc` instances it finds using a provided mapping. This is crucial for dynamic configuration and plot generation.

Sources: [vectorbt/utils/template.py:15-151](), [vectorbt/utils/template.py:176-254]()

### `vectorbt.utils.mapping`

This module provides functions for working with mappings (dictionaries, pandas Series/Index, namedtuples).

| Function | Description |
|----------|-------------|
| `reverse_mapping` | Reverses a given mapping (swaps keys and values). |
| `to_mapping` | Converts various mapping-like objects (namedtuple, Series, Index, list) into a standard dictionary. |
| `apply_mapping` | Applies a mapping to an object, which can be a scalar, tuple, list, set, NumPy array, pandas Series, or DataFrame. Supports options like ignoring case, underscores, specific types, and missing values. |

`apply_mapping` [vectorbt/utils/mapping.py:42-187]() is particularly powerful for transforming data based on a lookup table, handling different data types and structures gracefully.

Sources: [vectorbt/utils/mapping.py:13-187]()

## Integration with Settings

The configuration and caching systems integrate with vectorbt's global settings to provide consistent behavior across the library.

```mermaid
graph TD
    subgraph "Settings Integration Points"
        settings["vectorbt._settings.settings"]
        config_settings["settings['config']"]
        configured_settings["settings['configured']"]
        caching_settings["settings['caching']"]
        numba_settings["settings['numba']"]
        engine_setting["settings['engine']"]
    end
    
    subgraph "Config Integration"
        Config_init["Config.__init__()"]
        param_resolution["Parameter Resolution"]
        defaults["Default Values"]
    end
    
    subgraph "Configured Integration"
        Configured_init["Configured.__init__()"]
        config_creation["Config Creation"]
    end

    subgraph "Caching Integration"
        should_cache_func["should_cache()"]
        cache_conditions["Cache Conditions"]
        whitelist_blacklist["Whitelist/Blacklist Logic"]
    end

    subgraph "Checks Integration"
        is_numba_func_check["is_numba_func()"]
        is_engine_compatible_func_check["is_engine_compatible_func()"]
    end
    
    settings --> config_settings
    settings --> configured_settings
    settings --> caching_settings
    settings --> numba_settings
    settings --> engine_setting
    
    config_settings --> Config_init
    Config_init --> param_resolution
    param_resolution --> defaults
    
    configured_settings --> Configured_init
    Configured_init --> config_creation
    config_creation --> Config_init
    
    caching_settings --> should_cache_func
    should_cache_func --> cache_conditions
    cache_conditions --> whitelist_blacklist

    numba_settings --> is_numba_func_check
    engine_setting --> is_engine_compatible_func_check
```

### Settings Configuration Example

The system allows configuration through global settings, as seen in the Telegram example:

```python
# From examples/TelegramSignals.ipynb
vbt.settings.messaging['telegram']['token'] = "YOUR_TOKEN"
vbt.settings.messaging['giphy']['api_key'] = "YOUR_API_KEY"
```

This demonstrates how the configuration system supports nested configuration structures that can be modified at runtime while maintaining proper isolation and type safety.

Sources: [vectorbt/utils/config.py:353-402](), [vectorbt/utils/decorators.py:190-191](), [vectorbt/utils/config.py:745-748](), [examples/TelegramSignals.ipynb:37-42]()

---

# Page: Numba Optimization

# Numba Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_generic.py](tests/test_generic.py)
- [vectorbt/generic/__init__.py](vectorbt/generic/__init__.py)
- [vectorbt/generic/enums.py](vectorbt/generic/enums.py)
- [vectorbt/generic/nb.py](vectorbt/generic/nb.py)
- [vectorbt/generic/splitters.py](vectorbt/generic/splitters.py)

</details>



This page documents the Numba-compiled function layer in `vectorbt/generic/nb.py` — the shared performance foundation for accessors, indicators, and records. It also covers the naming conventions, compilation patterns, and settings that are applied consistently across all `nb.py` modules in the codebase.

For portfolio-specific Numba functions (order execution, simulation loops), see [5.2 Order Execution Engine](). For indicator Numba functions, see [3.2 Built-in Technical Indicators](). For signal Numba functions, see [4.1 Signal Generation and Processing]().

---

## Module Access

`vectorbt/generic/nb.py` is exposed at the package root as `vbt.nb`:

```python
import vectorbt as vbt
import numpy as np

vbt.nb.rolling_mean_1d_nb(np.array([1, 2, 3, 4]), 2)
# array([nan, 1.5, 2.5, 3.5])
```

All functions in this module accept only NumPy arrays, scalars, and other Numba-compatible types. Pandas objects must be unwrapped with `.values` or `np.asarray()` before being passed.

Sources: [vectorbt/generic/nb.py:1-28]()

---

## Naming Conventions

Every Numba function in vectorbt follows a consistent naming scheme:

| Convention | Meaning | Example |
|---|---|---|
| `_nb` suffix | Decorated with `@njit` | `rolling_mean_1d_nb` |
| `_1d` infix | Operates on a 1D input array | `fillna_1d_nb` |
| No `_1d` | Operates on a 2D array, looping over columns | `fillna_nb` |
| `ol_` prefix | Registered via Numba `overload` | `ol_set_by_mask_1d_nb` |

2D functions process data along axis 0 (time/row dimension) and dispatch to their `_1d` counterpart per column.

**Diagram: 1D/2D Function Dispatch Pattern**

```mermaid
flowchart TD
    A["2D input\n(rows x cols)"]
    B["rolling_mean_nb\nvectorbt.generic.nb.py"]
    C["loop: for col in range(arr.shape[1])"]
    D["rolling_mean_1d_nb\nvectorbt.generic.nb.py"]
    E["output arr[:, col]"]

    A --> B --> C --> D --> E
```

Sources: [vectorbt/generic/nb.py:21-28]()

---

## `@njit` and Caching

Every function is decorated `@njit(cache=True)`:

```python
@njit(cache=True)
def fillna_1d_nb(a, value):
    return set_by_mask_1d_nb(a, np.isnan(a), value)
```

`cache=True` stores compiled machine code to disk after the first run, eliminating JIT overhead on subsequent calls. The cache is invalidated automatically when the source changes.

`njit` implies `nopython=True` — no Python objects are permitted inside the compiled function body. Named tuples (like `ProcessOrderState` in `vectorbt/portfolio/enums.py`) are the standard way to pass structured state between Numba functions.

Sources: [vectorbt/generic/nb.py:208-213]()

---

## The `overload` Pattern

Several functions in `generic/nb.py` use Numba's `overload` mechanism to support compile-time dtype promotion. The pattern has three parts:

1. A plain Python function (e.g., `_set_by_mask_1d_nb`) that inspects its argument types via `isinstance(arr, Type)` and returns an `impl` closure.
2. An `overload` registration (e.g., `ol_set_by_mask_1d_nb`) that registers the plain function for Numba's type dispatch.
3. A public `@njit` wrapper (e.g., `set_by_mask_1d_nb`) that delegates to the overloaded function.

**Diagram: `overload` Registration and Dispatch**

```mermaid
flowchart LR
    A["_set_by_mask_1d_nb\n(plain Python, inspects types)"]
    B["ol_set_by_mask_1d_nb\n= overload(_set_by_mask_1d_nb)"]
    C["@njit set_by_mask_1d_nb\n(public API)"]
    D["Numba JIT caller\n(inside another @njit fn)"]
    E["Python caller\n(outside Numba)"]

    C -->|"calls"| A
    A -->|"registered as"| B
    D -->|"resolved via overload"| B
    E -->|"calls directly"| C
```

When the plain function detects `nb_enabled = True` (i.e., it is being resolved inside Numba), it returns the `impl` closure. When called from Python, it runs the closure directly. This lets the same logic execute both inside and outside compiled code.

Sources: [vectorbt/generic/nb.py:63-136]()

---

## Function Reference

### Array Transforms

Stateless or shape-preserving operations on 1D/2D arrays:

| 1D Function | 2D Function | Description | Notes |
|---|---|---|---|
| `shuffle_1d_nb` | `shuffle_nb` | Randomly permute elements | Accepts `seed` |
| `set_by_mask_1d_nb` | `set_by_mask_nb` | Set elements to scalar where mask is True | Type-promoting via overload |
| `set_by_mask_mult_1d_nb` | `set_by_mask_mult_nb` | Set elements from a values array where mask is True | Type-promoting |
| `fillna_1d_nb` | `fillna_nb` | Replace NaN with scalar | |
| `bshift_1d_nb` | `bshift_nb` | Shift backward by `n` positions | ⚠️ Look-ahead |
| `fshift_1d_nb` | `fshift_nb` | Shift forward by `n` positions | |
| `diff_1d_nb` | `diff_nb` | Discrete difference | Equiv. `pd.Series.diff()` |
| `pct_change_1d_nb` | `pct_change_nb` | Percentage change | Equiv. `pd.Series.pct_change()` |
| `bfill_1d_nb` | — | Backward fill NaN | ⚠️ Look-ahead |
| `ffill_1d_nb` | — | Forward fill NaN | |
| `cumsum_1d_nb` | `cumsum_nb` | Cumulative sum (NaN-skipping) | |
| `cumprod_1d_nb` | `cumprod_nb` | Cumulative product (NaN-skipping) | |

Functions marked ⚠️ access future values and must not be used inside a live simulation loop.

Sources: [vectorbt/generic/nb.py:41-430](), [tests/test_generic.py:84-195]()

---

### Rolling and Expanding Window Operations

These compute statistics over a sliding window along axis 0. All accept a `window` (int) and an optional `minp` (minimum periods). When `minp=None`, it defaults to `window`.

| 1D Function | 2D Function | Pandas Equivalent |
|---|---|---|
| `rolling_min_1d_nb` | `rolling_min_nb` | `Series.rolling(w).min()` |
| `rolling_max_1d_nb` | `rolling_max_nb` | `Series.rolling(w).max()` |
| `rolling_mean_1d_nb` | `rolling_mean_nb` | `Series.rolling(w).mean()` |
| `rolling_std_1d_nb` | `rolling_std_nb` | `Series.rolling(w).std()` |
| `ewm_mean_1d_nb` | `ewm_mean_nb` | `Series.ewm(span=w).mean()` |

`ewm_mean_1d_nb` additionally accepts `adjust` (bool) to control the EWM weighting mode.

Sources: [vectorbt/generic/nb.py:1-28]()

---

### Apply and Reduce Patterns

`generic/nb.py` provides higher-order functions that accept a Numba-compiled callback. The callback must be `@njit`-decorated and is called once per column (or group).

**Apply** functions map a function over elements and collect results:

```python
@njit
def cumsum_apply_nb(idxs, col, a):
    return np.cumsum(a)

# Example usage with a MappedArray (from records module)
# mapped_array.apply(cumsum_apply_nb)
```

**Reduce** functions aggregate per column to a scalar:

```python
@njit
def mean_reduce_nb(col, a):
    return np.mean(a)

# Example usage with a MappedArray (from records module)
# mapped_array.reduce(mean_reduce_nb)
```

The `idxs`, `col` arguments in the callback signature tell vectorbt's dispatcher which arguments are required (see `check_func_suffix` below).

Sources: [tests/test_generic.py:45-61]()

---

### GroupBy Operations

GroupBy functions iterate over groups defined by a sorted column index (as produced by `ColumnMapper` in the records layer). They accept the same reduce callback signatures as the column-based reduce functions.

These back `MappedArray.reduce()` with `apply_per_group=True` and related methods. See [6.2 MappedArray Operations]() for the records-level API.

Sources: [tests/test_generic.py:45-61]()

---

### Range Detection

Range detection scans a boolean condition array for contiguous True periods and outputs structured records using the `range_dt` NumPy dtype and `RangeStatus` enum from `vectorbt/generic/enums.py`.

**Diagram: Range Detection Pipeline**

```mermaid
flowchart LR
    A["bool array\n(condition holds)"]
    B["get_ranges_nb\nvectorbt.generic.nb.py"]
    C["structured np.array\n(range_dt dtype)"]
    D["Ranges class\nvectorbt.generic.ranges.py"]
    E[".vbt accessor methods"]

    A --> B --> C --> D --> E
```

`range_dt` fields include: `id`, `col`, `start_idx`, `end_idx`, `status`. `RangeStatus` values are `Open` and `Closed`.

Sources: [vectorbt/generic/enums.py:21-36](), [vectorbt/generic/enums.py:58-71](), [vectorbt/generic/__init__.py:8-10]()

---

### Drawdown Detection

Drawdown detection scans a float equity-curve array and records each drawdown period. Output uses the `drawdown_dt` dtype and `DrawdownStatus` enum, also from `vectorbt/generic/enums.py`.

**Diagram: Drawdown Detection Pipeline**

```mermaid
flowchart LR
    A["equity curve\n(float64 array)"]
    B["get_drawdowns_nb\nvectorbt.generic.nb.py"]
    C["structured np.array\n(drawdown_dt dtype)"]
    D["Drawdowns class\nvectorbt.generic.drawdowns.py"]
    E["max_drawdown, recovery_duration, etc."]

    A --> B --> C --> D --> E
```

`drawdown_dt` fields include: `id`, `col`, `peak_idx`, `valley_idx`, `end_idx`, `peak_val`, `valley_val`, `end_val`, `status`. `DrawdownStatus` values are `Active` and `Recovered`.

Sources: [vectorbt/generic/enums.py:39-54](), [vectorbt/generic/enums.py:73-97](), [vectorbt/generic/__init__.py:8-10]()

---

## Numba Settings

Two runtime checks are exposed under `vbt.settings.numba`:

| Setting | Type | Default | Description |
|---|---|---|---|
| `check_func_type` | `bool` | `True` | Raise if a callback argument is not a Numba-compiled function |
| `check_func_suffix` | `bool` | `False` | Raise if a callback's name does not end with `_nb` |

The test suite enables `check_func_suffix` globally to enforce naming discipline:

```python
vbt.settings.numba['check_func_suffix'] = True
```

`check_func_type` prevents silent degradation if an uncompiled Python function is passed where a `@njit` function is expected — the error is thrown at call time rather than inside the Numba context.

Sources: [tests/test_generic.py:68-71]()

---

## Nb Module Ecosystem

Numba functions are split into one `nb.py` file per sub-package. Each module only imports from NumPy and other `nb.py` modules, never from pandas or higher-level vectorbt classes.

**Diagram: Import Relationships Between `nb.py` Modules**

```mermaid
graph TD
    gnb["vectorbt/generic/nb.py\n(vbt.nb)"]
    rnb["vectorbt/returns/nb.py"]
    pnb["vectorbt/portfolio/nb.py"]
    inb["vectorbt/indicators/nb.py"]
    snb["vectorbt/signals/nb.py"]
    reshape["vectorbt/base/reshape_fns.py\nflex_select_auto_nb"]
    math["vectorbt/utils/math_.py\nis_close_nb, add_nb"]
    array["vectorbt/utils/array_.py\ninsert_argsort_nb"]

    gnb -->|"used by"| pnb
    rnb -->|"used by"| pnb
    reshape -->|"used by"| pnb
    math -->|"used by"| pnb
    array -->|"used by"| pnb
    gnb -->|"used by"| inb
    gnb -->|"used by"| snb
```

`generic/nb.py` is the widest dependency: its array transforms and rolling operations are called from indicator pipelines, signal generators, and the portfolio simulation.

Sources: [vectorbt/generic/nb.py:1-40]()

---

## Conventions Summary

All `nb.py` modules in vectorbt share the following rules:

1. **Inputs must be NumPy arrays.** Call `.values` or `np.asarray()` on pandas objects before passing.
2. **2D arrays are the default.** Functions without `_1d` expect `(n_rows, n_cols)` shaped inputs and iterate over columns.
3. **Data is processed along axis 0** (time / row dimension).
4. **All `@njit` functions use `cache=True`** to avoid repeated JIT compilation.
5. **Callback functions must be Numba-compiled** (`check_func_type=True` by default). The suffix `_nb` is the convention enforced by `check_func_suffix`.
6. **Record arrays retain insertion order** — functions that produce structured arrays append records in row-first, column-second traversal order.

Sources: [vectorbt/generic/nb.py:21-28](), [tests/test_generic.py:68-71]()

---

# Page: Stats and Plots Builders

# Stats and Plots Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_plotting.py](tests/test_plotting.py)
- [vectorbt/_settings.py](vectorbt/_settings.py)
- [vectorbt/generic/plots_builder.py](vectorbt/generic/plots_builder.py)
- [vectorbt/generic/plotting.py](vectorbt/generic/plotting.py)
- [vectorbt/generic/stats_builder.py](vectorbt/generic/stats_builder.py)
- [vectorbt/templates/dark.json](vectorbt/templates/dark.json)
- [vectorbt/templates/light.json](vectorbt/templates/light.json)
- [vectorbt/templates/seaborn.json](vectorbt/templates/seaborn.json)
- [vectorbt/utils/__init__.py](vectorbt/utils/__init__.py)
- [vectorbt/utils/colors.py](vectorbt/utils/colors.py)
- [vectorbt/utils/figure.py](vectorbt/utils/figure.py)

</details>



This page details the `StatsBuilderMixin` and `PlotsBuilderMixin` classes, which provide a standardized and extensible way to define and generate statistics and plots for various objects in vectorbt. It covers how metric and subplot configurations work, introduces the generic plotting components (Gauge, Bar, Scatter, Histogram, Box, Heatmap, Volume), explains the figure factory, and discusses themes and color utilities.

## StatsBuilderMixin

The `StatsBuilderMixin` class provides a flexible mechanism for computing various metrics on an object. Any class inheriting from `vectorbt.base.array_wrapper.Wrapping` can use this mixin to expose a `stats()` method.

### Metric Configuration

Metrics are defined in a `Config` object, accessible via the `metrics` property of the `StatsBuilderMixin` class or instance [vectorbt/generic/stats_builder.py:27-30, 74-87](). This `Config` stores a dictionary where each key is a metric name and its value is another dictionary containing settings for that metric.

The settings dictionary for a metric can include:
*   `title`: Display name for the metric.
*   `tags`: Used for filtering which metrics to calculate.
*   `calc_func`: The core function that computes the metric. It can be a callable or a string path to an attribute of the object. [vectorbt/generic/stats_builder.py:119-122]()
*   `resolve_calc_func`: A boolean indicating whether `calc_func` should be resolved (e.g., if it's a string path) and its arguments matched with the settings. [vectorbt/generic/stats_builder.py:123-127]()
*   `post_calc_func`: An optional function to process the result of `calc_func`. [vectorbt/generic/stats_builder.py:128-130]()
*   `fill_wrap_kwargs`: Whether to populate `wrap_kwargs` for `calc_func`. [vectorbt/generic/stats_builder.py:131-133]()
*   `apply_to_timedelta`: Whether to convert the result to a timedelta using `ArrayWrapper.to_timedelta`. [vectorbt/generic/stats_builder.py:134-137]()
*   `pass_{arg}`: Controls whether a specific argument from the settings is passed to `calc_func`. [vectorbt/generic/stats_builder.py:138-141]()
*   `resolve_path_{arg}`: Resolves an argument as an attribute path of the object. [vectorbt/generic/stats_builder.py:142-144]()
*   `resolve_{arg}`: Resolves an argument as an attribute of the object. [vectorbt/generic/stats_builder.py:145]()

The `stats()` method [vectorbt/generic/stats_builder.py:89-101]() takes parameters like `metrics`, `tags`, `column`, `group_by`, `agg_func`, and `settings` to control which metrics are computed and how.

### `StatsBuilderMixin` Workflow

The following diagram illustrates the general workflow of how `StatsBuilderMixin` processes metric requests:

```mermaid
graph TD
    A[Call stats() method] --> B{Resolve metrics and settings};
    B --> C{Filter metrics by tags and filters};
    C --> D{Iterate over filtered metrics};
    D --> E{Resolve calc_func and its arguments};
    E --> F[Execute calc_func];
    F --> G{Apply post_calc_func (if any)};
    G --> H{Aggregate results (if group_by or multiple columns)};
    H --> I[Return Series or DataFrame of statistics];
```
Sources: [vectorbt/generic/stats_builder.py:89-101]()

## PlotsBuilderMixin

The `PlotsBuilderMixin` class provides a similar extensible system for generating plots. Classes inheriting from `vectorbt.base.array_wrapper.Wrapping` can use this mixin to expose a `plots()` method.

### Subplot Configuration

Subplots are defined in a `Config` object, accessible via the `subplots` property of the `PlotsBuilderMixin` class or instance [vectorbt/generic/plots_builder.py:27-30, 58-72](). Each key in this `Config` is a subplot name, and its value is a dictionary of settings for that subplot.

The settings dictionary for a subplot can include:
*   `title`: Display name for the subplot. [vectorbt/generic/plots_builder.py:103]()
*   `plot_func`: The function responsible for drawing the subplot. It should modify the provided `fig` in-place. [vectorbt/generic/plots_builder.py:104-106]()
*   `xaxis_kwargs`, `yaxis_kwargs`: Layout keyword arguments for the axes. [vectorbt/generic/plots_builder.py:107-108]()
*   `tags`, `check_{filter}`, `inv_check_{filter}`, `resolve_plot_func`, `pass_{arg}`, `resolve_path_{arg}`, `resolve_{arg}`, `template_mapping`: Similar to `StatsBuilderMixin`, these control argument resolution and filtering. [vectorbt/generic/plots_builder.py:109-111]()
*   Other keyword arguments: Can override settings or be passed directly to `plot_func`. [vectorbt/generic/plots_builder.py:112]()

The `plot_func` can request various arguments, including `self` (the original object), `group_by`, `column`, `subplot_name`, `trace_names`, `add_trace_kwargs`, `xref`, `yref`, `xaxis`, `yaxis`, `x_domain`, `y_domain`, `fig`, `silence_warnings`, and any resolved attributes or settings. [vectorbt/generic/plots_builder.py:113-135]()

The `plots()` method [vectorbt/generic/plots_builder.py:74-90]() takes parameters like `subplots`, `tags`, `column`, `group_by`, `settings`, and `layout_kwargs` to control which plots are generated and how they are displayed.

### `PlotsBuilderMixin` Workflow

The following diagram illustrates the general workflow of how `PlotsBuilderMixin` processes plot requests:

```mermaid
graph TD
    A[Call plots() method] --> B{Resolve subplots and settings};
    B --> C{Filter subplots by tags and filters};
    C --> D[Create main figure with make_subplots];
    D --> E{Iterate over filtered subplots};
    E --> F{Resolve plot_func and its arguments};
    F --> G[Execute plot_func to add traces to figure];
    G --> H[Return Plotly Figure object];
```
Sources: [vectorbt/generic/plots_builder.py:74-90]()

## Generic Plotting Components

`vectorbt.generic.plotting` provides several classes for creating common plot types using Plotly. These classes inherit from `Configured` and `TraceUpdater`, allowing them to be configured via `vbt.settings` and to update their traces dynamically.

### `TraceUpdater`

The base class for all plotting components that allows updating traces in a Plotly figure. [vectorbt/generic/plotting.py:43-61]()

### `Gauge`

Creates a gauge plot, useful for displaying a single value within a range. [vectorbt/generic/plotting.py:64-167]()

```python
import vectorbt as vbt

gauge = vbt.plotting.Gauge(
    value=2,
    value_range=(1, 3),
    label='My Gauge'
)
gauge.fig
```
Sources: [vectorbt/generic/plotting.py:64-167]()

### `Bar`

Creates a bar plot. [vectorbt/generic/plotting.py:169-189]()

```python
import pandas as pd
import vectorbt as vbt

data = pd.Series([10, 20, 15], index=['A', 'B', 'C'])
bar = vbt.plotting.Bar(data=data, x_labels=data.index, trace_names='Values')
bar.fig
```
Sources: [vectorbt/generic/plotting.py:169-189]()

### `Scatter`

Creates a scatter plot. [vectorbt/generic/plotting.py:191-211]()

```python
import pandas as pd
import vectorbt as vbt

data = pd.Series([1, 2, 3, 4, 5])
scatter = vbt.plotting.Scatter(data=data, trace_names='Series')
scatter.fig
```
Sources: [vectorbt/generic/plotting.py:191-211]()

### `Histogram`

Creates a histogram. [vectorbt/generic/plotting.py:213-233]()

```python
import numpy as np
import vectorbt as vbt

data = np.random.normal(0, 1, 1000)
hist = vbt.plotting.Histogram(data=data, trace_names='Distribution')
hist.fig
```
Sources: [vectorbt/generic/plotting.py:213-233]()

### `Box`

Creates a box plot. [vectorbt/generic/plotting.py:235-255]()

```python
import pandas as pd
import vectorbt as vbt

data = pd.DataFrame({'Group A': [1, 2, 3, 4, 5], 'Group B': [3, 4, 5, 6, 7]})
box = vbt.plotting.Box(data=data)
box.fig
```
Sources: [vectorbt/generic/plotting.py:235-255]()

### `Heatmap`

Creates a heatmap. [vectorbt/generic/plotting.py:257-277]()

```python
import numpy as np
import vectorbt as vbt

data = np.random.rand(5, 5)
heatmap = vbt.plotting.Heatmap(data=data)
heatmap.fig
```
Sources: [vectorbt/generic/plotting.py:257-277]()

### `Volume`

Creates a volume plot, typically used in OHLCV charts. [vectorbt/generic/plotting.py:279-299]()

```python
import pandas as pd
import vectorbt as vbt

volume_data = pd.Series([100, 120, 90, 150, 110])
volume = vbt.plotting.Volume(data=volume_data)
volume.fig
```
Sources: [vectorbt/generic/plotting.py:279-299]()

## Figure Factory

The `vectorbt.utils.figure` module provides utilities for creating and managing Plotly figures.

*   `make_figure(*args, **kwargs)`: This function acts as a factory for creating Plotly figures. It returns either a `Figure` or `FigureWidget` instance based on the `use_widgets` setting in `vbt.settings.plotting` [vectorbt/utils/figure.py:85-97]().
*   `make_subplots(*args, **kwargs)`: A wrapper around Plotly's `make_subplots` that then passes the created subplots to `make_figure` to ensure consistency with `vectorbt`'s figure type. [vectorbt/utils/figure.py:99-101]()
*   `Figure` and `FigureWidget`: These are subclasses of `plotly.graph_objects.Figure` and `plotly.graph_objects.FigureWidget` respectively, extended with `FigureMixin` to provide `show_png` and `show_svg` methods. They also apply default layout settings from `vbt.settings.plotting` during initialization. [vectorbt/utils/figure.py:37-83]()

```mermaid
graph TD
    A[make_figure()] --> B{vbt.settings.plotting.use_widgets?};
    B -- Yes --> C[Return FigureWidget];
    B -- No --> D[Return Figure];
    C --> E[FigureWidget inherits from plotly.graph_objects.FigureWidget and FigureMixin];
    D --> F[Figure inherits from plotly.graph_objects.Figure and FigureMixin];
    G[make_subplots()] --> H[plotly.subplots.make_subplots()];
    H --> A;
```
Sources: [vectorbt/utils/figure.py:37-101]()

## Themes and Color Utilities

`vectorbt` integrates with Plotly themes and provides utilities for color manipulation.

### Themes

`vectorbt` defines several themes (e.g., 'light', 'dark', 'seaborn') that configure the visual appearance of plots. These themes are stored in JSON files like `vectorbt/templates/light.json` and `vectorbt/templates/dark.json`.

The `SettingsConfig` class, which `vbt.settings` is an instance of, provides methods to manage themes:
*   `register_template(theme: str)`: Registers a Plotly template for a given theme. [vectorbt/_settings.py:95-97]()
*   `register_templates()`: Registers templates for all defined themes. [vectorbt/_settings.py:99-101]()
*   `set_theme(theme: str)`: Sets the default theme for plotting. This updates the `color_schema` and `template` in `vbt.settings.plotting`. [vectorbt/_settings.py:103-107]()
*   `reset_theme()`: Resets the theme to the default 'light' theme. [vectorbt/_settings.py:109-111]()

Users can change the default theme using `vbt.settings.set_theme('dark')`.

### Color Utilities

The `vectorbt.utils.colors` module provides functions for color manipulation:
*   `rgb_from_cmap(cmap_name: str, value: float, value_range: tp.Tuple[float, float]) -> str`: Maps a numerical `value` within a `value_range` to an RGB color string using a specified Matplotlib colormap. [vectorbt/utils/colors.py:11-20]()
*   `adjust_opacity(color: tp.Any, opacity: float) -> str`: Adjusts the opacity of a given color, returning an RGBA string. [vectorbt/utils/colors.py:23-28]()
*   `adjust_lightness(color: tp.Any, amount: float = 0.7) -> str`: Adjusts the lightness of a color, returning an RGB string. [vectorbt/utils/colors.py:31-45]()

These utilities are used internally by plotting components to ensure consistent and customizable visual styles.

Sources:
*   [vectorbt/_settings.py:95-111]()
*   [vectorbt/utils/colors.py:11-45]()
*   [vectorbt/templates/dark.json]()
*   [vectorbt/templates/light.json]()
*   [vectorbt/templates/seaborn.json]()

---

# Page: Compute Engines: Numba and Rust

# Compute Engines: Numba and Rust

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/README.md](rust/README.md)
- [vectorbt/_engine.py](vectorbt/_engine.py)
- [vectorbt/generic/dispatch.py](vectorbt/generic/dispatch.py)
- [vectorbt/indicators/dispatch.py](vectorbt/indicators/dispatch.py)
- [vectorbt/labels/dispatch.py](vectorbt/labels/dispatch.py)

</details>



`vectorbt` is designed with a dual-engine architecture, leveraging both Numba and Rust for high-performance computations. This page provides a high-level overview of how `vectorbt` dispatches operations to these engines, the structure of the Rust extension, and how performance is measured and compared. The goal is to offer flexibility and optimal performance, allowing users to choose the most suitable engine for their needs or let `vectorbt` decide automatically.

## Engine Resolution and Dispatch Layer

`vectorbt` employs an engine-neutral API, meaning that most public functions can be executed using either the Numba or Rust engine without changing the Python code. This is achieved through a dispatch layer that intelligently routes function calls to the appropriate compiled kernel.

The core logic for engine resolution resides in `vectorbt/_engine.py` [vectorbt/_engine.py:1-370](). This module defines how `vectorbt` determines which engine to use based on global settings, function-specific `engine` arguments, and compatibility checks. Key components include:
- `resolve_engine()`: The primary function for deciding between Numba and Rust for a given call.
- `is_rust_available()` [vectorbt/_engine.py:51-74](): Checks if the `vectorbt-rust` package is installed and version-compatible.
- `RustSupport` [vectorbt/_engine.py:30-49]() and `RustConversion` [vectorbt/_engine.py:18-27]() dataclasses: Used to communicate whether a function call is supported by Rust and if any array conversions are needed.
- Compatibility functions (e.g., `array_compatible_with_rust()` [vectorbt/_engine.py:108-124](), `flex_array_compatible_with_rust()`, `scalar_compatible_with_rust()`): These functions assess if input arguments meet the requirements of the Rust engine, such as data types and array dimensions.
- `prepare_array_for_rust()` [vectorbt/_engine.py:138-151](): Handles necessary data type conversions for arrays before passing them to Rust kernels.

Each `vectorbt` submodule that contains compiled kernels (e.g., `generic`, `signals`, `records`, `returns`, `indicators`, `labels`, `portfolio`) has a corresponding `dispatch.py` file (e.g., `vectorbt/generic/dispatch.py` [vectorbt/generic/dispatch.py:1-198](), `vectorbt/labels/dispatch.py` [vectorbt/labels/dispatch.py:1-198](), `vectorbt/indicators/dispatch.py` [vectorbt/indicators/dispatch.py:1-208]()). These files contain engine-neutral wrapper functions that call `resolve_engine()` and then import and execute the appropriate Numba (`_nb.py`) or Rust (`_rs`) kernel.

Users can control the engine selection:
- **Globally**: By setting `vbt.settings["engine"] = "rust"` [rust/README.md:79-80]().
- **Per-call**: By passing `engine="rust"` to specific functions [rust/README.md:72-73]().
- **Automatic**: The default `engine="auto"` [rust/README.md:85-87]() attempts to use Rust if available and compatible, falling back to Numba otherwise.

For details on the dispatch logic and compatibility checks, see [Engine Resolution and Dispatch Layer](#8.1).

### Engine Dispatch Flow
```mermaid
graph TD
    A[Python API Call] --> B{Engine Parameter?};
    B -- "engine='numba'" --> C[Call Numba Kernel];
    B -- "engine='rust'" --> D{Rust Available & Compatible?};
    B -- "engine='auto'" --> D;
    D -- "Yes" --> E[Call Rust Kernel];
    D -- "No" --> C;
    C --> F[Return Result];
    E --> F;
    D -- "No, with error" --> G[Raise Error];

    subgraph "vectorbt/_engine.py"
        D -- "is_rust_available()" --> H[Check Rust Installation];
        D -- "array_compatible_with_rust()" --> I[Check Array Compatibility];
        D -- "combine_rust_support()" --> J[Aggregate Compatibility];
        E -- "prepare_array_for_rust()" --> K[Convert Arrays for Rust];
    end

    subgraph "Module Dispatch (e.g., vectorbt/generic/dispatch.py)"
        A --> L[Engine-Neutral Wrapper Function];
        L --> B;
    end

    subgraph "Rust Kernel Crate (vectorbt_rust)"
        E --> M[Rust Kernel Function (e.g., shuffle_1d_rs)];
    end

    subgraph "Numba Kernel Module (e.g., vectorbt/generic/nb.py)"
        C --> N[Numba Kernel Function (e.g., shuffle_1d_nb)];
    end
```
Sources:
- [vectorbt/_engine.py:1-370]()
- [vectorbt/generic/dispatch.py:1-198]()
- [vectorbt/labels/dispatch.py:1-198]()
- [vectorbt/indicators/dispatch.py:1-208]()
- [rust/README.md:72-87]()

## Rust Kernel Crate

The `vectorbt-rust` package provides Rust-accelerated kernels that serve as high-performance alternatives to `vectorbt`'s Numba implementations. This optional extension is built as a Python extension module using `PyO3` and `maturin`.

The Rust codebase is located in the `rust/` directory. Key files and their roles include:
- `rust/Cargo.toml` [rust/Cargo.toml:1-23](): The manifest file for the Rust project, defining package metadata, dependencies (like `pyo3` for Python integration and `ndarray` for array manipulation), and build profiles.
- `rust/Cargo.lock` [rust/Cargo.lock:1-247](): Automatically generated by Cargo, it specifies the exact versions of dependencies used.
- `rust/pyproject.toml`: Used by `maturin` to build the Rust extension into a Python package.
- `rust/src/lib.rs`: The main library file that exposes Rust functions to Python. It uses `PyO3` macros to define the Python module `vectorbt_rust` and registers the various kernel modules.
- `rust/src/*.rs` (e.g., `generic.rs`, `portfolio.rs`, `signals.rs`, `records.rs`, `returns.rs`, `indicators.rs`, `labels.rs`): These files contain the actual Rust kernel implementations, mirroring the structure of the Numba kernels. They are designed to be drop-in replacements, maintaining the same argument order and return shapes as their Numba counterparts.

Installation of the Rust extension can be done via `pip install "vectorbt[rust]"` or `pip install vectorbt-rust` [rust/README.md:30-38](). `vectorbt-rust` must be version-compatible with `vectorbt`; a mismatch will cause `vectorbt` to fall back to Numba [vectorbt/_engine.py:59-69]().

For a detailed look at the Rust crate structure and kernel implementations, see [Rust Kernel Crate](#8.2).

### Rust Crate Structure
```mermaid
graph TD
    A[rust/Cargo.toml] --> B[Defines Package Metadata & Dependencies];
    A --> C[Specifies `vectorbt-rust` as a `cdylib`];
    B --> D[pyo3];
    B --> E[numpy];
    B --> F[ndarray];
    G[rust/Cargo.lock] --> H[Exact Dependency Versions];
    I[rust/pyproject.toml] --> J[Maturin Build Configuration];
    K[rust/src/lib.rs] --> L[PyO3 Module `vectorbt_rust`];
    L --> M[Register `generic` module];
    L --> N[Register `portfolio` module];
    L --> O[Register `signals` module];
    L --> P[Register `records` module];
    L --> Q[Register `returns` module];
    L --> R[Register `indicators` module];
    L --> S[Register `labels` module];
    M --> T[rust/src/generic.rs];
    N --> U[rust/src/portfolio.rs];
    O --> V[rust/src/signals.rs];
    P --> W[rust/src/records.rs];
    Q --> X[rust/src/returns.rs];
    R --> Y[rust/src/indicators.rs];
    S --> Z[rust/src/labels.rs];
```
Sources:
- [rust/Cargo.toml:1-23]()
- [rust/Cargo.lock:1-247]()
- [rust/README.md:30-38]()
- [vectorbt/_engine.py:59-69]()

## Benchmarks and Performance Measurement

`vectorbt` includes a dedicated benchmarking suite to compare the performance of its Numba and Rust kernels. These benchmarks are crucial for verifying performance gains and ensuring correctness between the two implementations.

The `benchmarks/` directory [benchmarks/README.md:1-3]() contains the tooling:
- `benchmarks/bench_engine.py`: This script is used for single-run comparisons between Numba and Rust for specific functions. It allows control over input array shapes (`--rows`, `--cols`), window sizes (`--window`), NaN ratios (`--nan-ratio`), and includes options for correctness checking (`--check`) and layout modes (`view`, `contiguous`, `copy-included`) [benchmarks/README.md:30-82]().
- `benchmarks/bench_matrix.py`: This script generates comprehensive markdown reports (`BENCHMARKS.md`, `BENCHMARKS_NUMBA.md`, `BENCHMARKS_RUST.md`) that summarize performance across a range of functions and input configurations [benchmarks/README.md:101-113]().

Benchmark results are typically presented as speedup ratios (`numba_s / rust_s`), where values greater than 1.00x indicate Rust is faster [benchmarks/README.md:127-129](). It's important to use release builds of the Rust extension for accurate performance measurements, as debug builds introduce overhead [benchmarks/README.md:60-61]().

For detailed instructions on running benchmarks and interpreting results, see [Benchmarks and Performance Measurement](#8.3).

Sources:
- [benchmarks/README.md:1-163]()
- [rust/README.md:60-61]()

---

# Page: Engine Resolution and Dispatch Layer

# Engine Resolution and Dispatch Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/src/records.rs](rust/src/records.rs)
- [rust/src/returns.rs](rust/src/returns.rs)
- [vectorbt/_engine.py](vectorbt/_engine.py)
- [vectorbt/generic/dispatch.py](vectorbt/generic/dispatch.py)
- [vectorbt/indicators/dispatch.py](vectorbt/indicators/dispatch.py)
- [vectorbt/labels/dispatch.py](vectorbt/labels/dispatch.py)
- [vectorbt/records/dispatch.py](vectorbt/records/dispatch.py)
- [vectorbt/returns/dispatch.py](vectorbt/returns/dispatch.py)
- [vectorbt/signals/dispatch.py](vectorbt/signals/dispatch.py)

</details>



This page details the engine resolution and dispatch layer within `vectorbt`, focusing on the `vectorbt/_engine.py` module and the per-module `dispatch.py` files. It explains how `vectorbt` determines which computational engine (Numba or Rust) to use for a given operation, the compatibility checks performed, and the mechanisms for preparing data for the Rust engine.

## Engine Resolution

The core logic for engine resolution resides in `vectorbt/_engine.py` [vectorbt/_engine.py:4-370](). The `resolve_engine` function [vectorbt/_engine.py:300-329]() is central to this process. It takes an `engine` parameter (which can be `'auto'`, `'numba'`, or `'rust'`) and a `supports_rust` object of type `RustSupport` [vectorbt/_engine.py:30-49]().

The `resolve_engine` function first checks the global `vbt.settings.engine` [vectorbt/_engine.py:302]() to determine the preferred engine. If `engine` is `'auto'`, it attempts to use Rust if available and supported by the specific function call. If Rust is not available or not supported, it falls back to Numba. If `engine` is explicitly set to `'numba'`, Numba is used. If `engine` is explicitly set to `'rust'`, and Rust is not available or not supported, a `ValueError` is raised [vectorbt/_engine.py:324-328]().

The `is_rust_available` function [vectorbt/_engine.py:51-74]() checks if the `vectorbt-rust` package is installed and if its version is compatible with the main `vectorbt` package. This check is cached globally to avoid repeated imports and version comparisons [vectorbt/_engine.py:14-15]().

### Engine Resolution Flow

```mermaid
graph TD
    A[Call function with engine=...] --> B{engine == 'auto'?};
    B -- Yes --> C{is_rust_available() and supports_rust.supported?};
    B -- No --> D{engine == 'numba'?};
    C -- Yes --> E[Use Rust engine];
    C -- No --> F[Use Numba engine];
    D -- Yes --> F;
    D -- No --> G{engine == 'rust'?};
    G -- Yes --> H{is_rust_available() and supports_rust.supported?};
    G -- No --> I[Raise ValueError: Invalid engine];
    H -- Yes --> E;
    H -- No --> J[Raise ValueError: Rust not available or not supported];
```
**Diagram 1: Engine Resolution Flow**

Sources:
- `vectorbt/_engine.py:51-74`
- `vectorbt/_engine.py:30-49`
- `vectorbt/_engine.py:300-329`
- `vectorbt/_engine.py:14-15`

## Rust Support and Conversion

The `RustSupport` dataclass [vectorbt/_engine.py:30-49]() encapsulates whether a particular function call can be handled by the Rust engine. It includes a `supported` boolean, a `reason` string if not supported, and a tuple of `RustConversion` objects [vectorbt/_engine.py:19-27]() if data type conversions are needed.

The `combine_rust_support` function [vectorbt/_engine.py:88-97]() is used to aggregate multiple `RustSupport` checks. If any individual check indicates that Rust is not supported, `combine_rust_support` returns that specific `RustSupport` object, effectively short-circuiting the checks. Otherwise, it returns a `RustSupport` object indicating full support and collects all required conversions.

### Compatibility Checks

Several helper functions in `vectorbt/_engine.py` determine if various Python data types and structures are compatible with the Rust engine:

*   `non_neg_int_compatible_with_rust(name, value)` [vectorbt/_engine.py:100-104()]: Checks if an integer is non-negative, as Rust's `usize` type requires.
*   `array_compatible_with_rust(a, dtype)` [vectorbt/_engine.py:107-124()]: Checks if a NumPy array `a` can be safely cast to the target `dtype` (default `np.float64`) and has 1 or 2 dimensions. It returns `RustConversion` if a cast is needed.
*   `exact_array_compatible_with_rust(a, dtype)` [vectorbt/_engine.py:127-135()]: Similar to `array_compatible_with_rust`, but strictly requires the array to already have the exact `dtype` for mutable arguments.
*   `matching_shape_compatible_with_rust(name, a, other)` [vectorbt/_engine.py:171-177()]: Verifies if two NumPy arrays have identical shapes.
*   `array_shape_compatible_with_rust(name, a, shape)` [vectorbt/_engine.py:180-185()]: Checks if a NumPy array has a specific shape.
*   `flex_array_compatible_with_rust(name, a, shape, dtype, flex_2d)` [vectorbt/_engine.py:200-219()]: Handles flexible arrays, which can be scalars, 1D, or 2D, and checks their compatibility with a target shape and dtype.
*   `scalar_compatible_with_rust(name, value)` [vectorbt/_engine.py:222-226()]: Checks if a scalar value is a float or integer.
*   `callback_unsupported_with_rust()` [vectorbt/_engine.py:83-85()]: Returns `RustSupport(False)` for functions that accept Python callbacks, as these are generally not supported by the Rust engine.

### Data Preparation for Rust

Before calling a Rust kernel, Python arrays might need to be converted to the exact `dtype` expected by Rust. The `prepare_array_for_rust` function [vectorbt/_engine.py:138-151]() handles this by performing a safe cast if necessary. Similarly, `prepare_flex_array_for_rust` [vectorbt/_engine.py:154-169]() prepares flexible arrays.

Sources:
- `vectorbt/_engine.py:30-49`
- `vectorbt/_engine.py:19-27`
- `vectorbt/_engine.py:88-97`
- `vectorbt/_engine.py:100-104`
- `vectorbt/_engine.py:107-124`
- `vectorbt/_engine.py:127-135`
- `vectorbt/_engine.py:171-177`
- `vectorbt/_engine.py:180-185`
- `vectorbt/_engine.py:200-219`
- `vectorbt/_engine.py:222-226`
- `vectorbt/_engine.py:83-85`
- `vectorbt/_engine.py:138-151`
- `vectorbt/_engine.py:154-169`

## Per-Module Dispatch Layer

Each major `vectorbt` module (e.g., `generic`, `signals`, `records`, `returns`, `indicators`, `labels`, `portfolio`) has its own `dispatch.py` file. These files act as a dispatch layer, providing engine-neutral Python wrappers for functions that have both Numba and Rust implementations.

A typical dispatch function follows this pattern:

1.  It calls `resolve_engine` [vectorbt/_engine.py:300-329]() to determine which engine to use, passing in the `engine` argument and a `RustSupport` object.
2.  The `RustSupport` object is constructed by combining various compatibility checks using `combine_rust_support` [vectorbt/_engine.py:88-97()] to ensure all input parameters are suitable for Rust.
3.  If the resolved engine is Rust, it imports and calls the corresponding Rust function from `vectorbt_rust.<module_name>` (e.g., `vectorbt_rust.signals.clean_enex_rs` [vectorbt/signals/dispatch.py:128]()). Input arrays are prepared using `prepare_array_for_rust` [vectorbt/_engine.py:138-151]() or `prepare_flex_array_for_rust` [vectorbt/_engine.py:154-169]().
4.  If the resolved engine is Numba, it imports and calls the corresponding Numba function from `vectorbt.<module_name>.nb` (e.g., `vectorbt.signals.nb.clean_enex_nb` [vectorbt/signals/dispatch.py:134]()).

### Example: `vectorbt/signals/dispatch.py`

The `vectorbt/signals/dispatch.py` [vectorbt/signals/dispatch.py:1-204]() module demonstrates this pattern.

*   Functions like `generate` [vectorbt/signals/dispatch.py:26-37]() and `generate_ex` [vectorbt/signals/dispatch.py:40-55]() currently only support Numba because they accept Python `choice_func` callbacks, which are not implemented in Rust [vectorbt/signals/dispatch.py:34]().
*   Functions like `clean_enex_1d` [vectorbt/signals/dispatch.py:86-109]() and `clean_enex` [vectorbt/signals/dispatch.py:112-135]() support both Numba and Rust. They perform compatibility checks on input arrays (`entries`, `exits`) for `dtype` and shape before dispatching.
*   Random generation functions like `generate_rand` [vectorbt/signals/dispatch.py:138-164]() and `generate_rand_by_prob` [vectorbt/signals/dispatch.py:167-194]() use `resolve_random_engine` [vectorbt/_engine.py:332-349]() which prioritizes Numba for random operations unless explicitly set to Rust.

### Example: `vectorbt/records/dispatch.py`

The `vectorbt/records/dispatch.py` [vectorbt/records/dispatch.py:1-184]() module handles dispatch for record array operations.

*   Functions like `col_range` [vectorbt/records/dispatch.py:24-37]() and `col_map` [vectorbt/records/dispatch.py:90-103]() compute column ranges and maps. They check if the input `col_arr` is a `np.int64` array for Rust compatibility.
*   `record_array_compatible_with_rust` [vectorbt/records/dispatch.py:106-122]() is a specific compatibility check for structured NumPy arrays, ensuring they have `id` and `col` fields of `int64` type, which is required by the Rust implementation [rust/src/records.rs:156-158]().

### Example: `vectorbt/generic/dispatch.py`

The `vectorbt/generic/dispatch.py` [vectorbt/generic/dispatch.py:1-198]() module provides dispatch for generic array operations.

*   Functions like `shuffle_1d` [vectorbt/generic/dispatch.py:29-50]() and `shuffle` [vectorbt/generic/dispatch.py:53-74]() handle array shuffling. They check for array compatibility and non-negative seed for Rust.
*   `set_by_mask_1d` [vectorbt/generic/dispatch.py:77-100]() and `set_by_mask` [vectorbt/generic/dispatch.py:103-125]() modify arrays based on a boolean mask. They use `mask_and_array_compatible_with_rust` [vectorbt/_engine.py:238-245]() and `scalar_compatible_with_rust` [vectorbt/_engine.py:222-226]() for checks.

### Dispatch Layer Architecture

```mermaid
graph TD
    A[Python API Call] --> B{vectorbt.<module>.<func>(..., engine=?)};
    B --> C[vectorbt._engine.resolve_engine];
    C --> D{Rust available and supported?};
    D -- Yes --> E[Prepare data for Rust (vectorbt._engine.prepare_array_for_rust)];
    E --> F[Call vectorbt_rust.<module>.<func>_rs];
    D -- No --> G[Call vectorbt.<module>.nb.<func>_nb];
    F --> H[Return Result];
    G --> H;

    subgraph "vectorbt/_engine.py"
        C;
        E;
        I[RustSupport];
        J[RustConversion];
        K[is_rust_available];
        L[combine_rust_support];
        M[array_compatible_with_rust];
        N[flex_array_compatible_with_rust];
        O[scalar_compatible_with_rust];
        P[non_neg_int_compatible_with_rust];
        Q[callback_unsupported_with_rust];
        R[matching_shape_compatible_with_rust];
        S[array_shape_compatible_with_rust];
        T[exact_array_compatible_with_rust];
        U[prepare_flex_array_for_rust];
    end

    subgraph "vectorbt_rust"
        F;
    end

    subgraph "vectorbt.<module>.nb"
        G;
    end

    subgraph "vectorbt.<module>.dispatch.py"
        B;
    end

    C --- I;
    C --- K;
    C --- L;
    L --- M;
    L --- N;
    L --- O;
    L --- P;
    L --- Q;
    L --- R;
    L --- S;
    L --- T;
    E --- M;
    E --- U;
```
**Diagram 2: Engine Dispatch Architecture**

Sources:
- `vectorbt/signals/dispatch.py:1-204`
- `vectorbt/signals/dispatch.py:26-37`
- `vectorbt/signals/dispatch.py:40-55`
- `vectorbt/signals/dispatch.py:34`
- `vectorbt/signals/dispatch.py:86-109`
- `vectorbt/signals/dispatch.py:112-135`
- `vectorbt/signals/dispatch.py:128`
- `vectorbt/signals/dispatch.py:134`
- `vectorbt/signals/dispatch.py:138-164`
- `vectorbt/signals/dispatch.py:167-194`
- `vectorbt/records/dispatch.py:1-184`
- `vectorbt/records/dispatch.py:24-37`
- `vectorbt/records/dispatch.py:90-103`
- `vectorbt/records/dispatch.py:106-122`
- `rust/src/records.rs:156-158`
- `vectorbt/generic/dispatch.py:1-198`
- `vectorbt/generic/dispatch.py:29-50`
- `vectorbt/generic/dispatch.py:53-74`
- `vectorbt/generic/dispatch.py:77-100`
- `vectorbt/generic/dispatch.py:103-125`
- `vectorbt/_engine.py:300-329`
- `vectorbt/_engine.py:88-97`
- `vectorbt/_engine.py:138-151`
- `vectorbt/_engine.py:154-169`
- `vectorbt/_engine.py:332-349`
- `vectorbt/_engine.py:238-245`
- `vectorbt/_engine.py:222-226`

---

# Page: Rust Kernel Crate

# Rust Kernel Crate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/README.md](rust/README.md)
- [rust/rustfmt.toml](rust/rustfmt.toml)
- [rust/src/generic.rs](rust/src/generic.rs)
- [rust/src/indicators.rs](rust/src/indicators.rs)
- [rust/src/labels.rs](rust/src/labels.rs)
- [rust/src/records.rs](rust/src/records.rs)
- [rust/src/returns.rs](rust/src/returns.rs)
- [rust/src/signals.rs](rust/src/signals.rs)
- [vectorbt/generic/dispatch.py](vectorbt/generic/dispatch.py)
- [vectorbt/records/dispatch.py](vectorbt/records/dispatch.py)
- [vectorbt/returns/dispatch.py](vectorbt/returns/dispatch.py)

</details>



The `vectorbt-rust` crate provides high-performance, Rust-accelerated kernels for the `vectorbt` Python library. It serves as an optional compute engine, offering drop-in replacements for many of `vectorbt`'s Numba-compiled functions. This page details the structure and functionality of the `rust/` directory, including its build configuration, Python integration via PyO3, and the various kernel modules.

The primary purpose of the `vectorbt-rust` crate is to enhance performance for computationally intensive operations within `vectorbt`. It is designed to be used transparently through `vectorbt`'s dispatch layer, allowing users to select the Rust engine via global settings or on a per-call basis. Direct import of `vectorbt_rust` is generally discouraged, as the `vectorbt` public APIs handle engine resolution.

Sources:
* [rust/README.md:1-24]()

## Project Structure and Build Process

The `rust/` directory contains the Rust project for the `vectorbt-rust` extension.

### `Cargo.toml` and `Cargo.lock`

`Cargo.toml` is the manifest file for the Rust project, defining its metadata, dependencies, and build configuration.
The `[package]` section specifies the crate name (`vectorbt-rust`), version (`1.1.0`), description, and license.
The `[lib]` section configures the crate as a C-compatible dynamic library (`cdylib`), which is necessary for Python integration.
Key dependencies include `pyo3` and `numpy` for Python interoperability, `ndarray` for efficient N-dimensional array operations, and `rand`/`rand_chacha` for random number generation.

The `[profile.release]` section optimizes the release build for performance, enabling Link Time Optimization (`lto = true`), setting `codegen-units = 1` for whole-program optimization, `opt-level = 3` for aggressive optimizations, and `strip = true` to remove debug symbols.

`Cargo.lock` is automatically generated by Cargo and records the exact versions of all dependencies used in the build, ensuring reproducible builds.

Sources:
* [rust/Cargo.toml:1-23]()
* [rust/Cargo.lock:1-331]()

### `maturin` Build via `rust/pyproject.toml`

The `vectorbt-rust` extension is built using `maturin`, a tool for building and publishing Python packages with Rust extensions. While `pyproject.toml` is not explicitly provided in the prompt, `maturin` typically uses it for configuration. The `README.md` provides instructions for building from source using `maturin`:

```bash
python -m pip install -U pip maturin
python -m pip install -e ".[test]"
python -m maturin develop --manifest-path rust/Cargo.toml --release
```

This command builds the Rust library and installs it in editable mode, making it available to Python. The `--release` flag ensures that the optimized release profile defined in `Cargo.toml` is used.

Sources:
* [rust/README.md:43-51]()

### PyO3 Module in `lib.rs`

The `src/lib.rs` file is the entry point for the Rust library and is responsible for exposing Rust functions to Python using `pyo3`. It defines the Python module `vectorbt_rust` and registers all the Rust functions that are intended to be called from Python.

Each kernel module (e.g., `generic`, `portfolio`, `signals`, `records`, `returns`, `indicators`, `labels`) is imported into `lib.rs`. The `#[pymodule]` attribute is used to create the Python module, and `m.add_function()` is used to expose individual Rust functions as Python functions.

```rust
// Simplified example from lib.rs
#[pymodule]
fn vectorbt_rust(_py: Python, m: &Bound<'_, PyModule>) -> PyResult<()> {
    // Add functions from generic module
    m.add_function(wrap_pyfunction!(generic::shuffle_1d_rs, m)?)?;
    m.add_function(wrap_pyfunction!(generic::shuffle_rs, m)?)?;
    // ... other functions from generic ...

    // Add functions from signals module
    m.add_function(wrap_pyfunction!(signals::clean_enex_rs, m)?)?;
    // ... other functions from signals ...

    // ... and so on for other modules ...
    Ok(())
}
```

This setup allows Python code to import `vectorbt_rust` and directly call the exposed Rust functions, such as `vectorbt_rust.generic.shuffle_1d_rs()`.

Sources:
* [rust/src/lib.rs]() (not provided in full, but inferred from context and other module files)

## Kernel Modules

The `vectorbt-rust` crate is organized into several modules, each corresponding to a functional area within `vectorbt`. These modules contain the Rust implementations of performance-critical algorithms.

### `generic.rs`

The `src/generic.rs` module provides fundamental array manipulation and utility functions. These functions often operate on `ndarray` types, which are then converted to and from `numpy` arrays for Python interoperability.

Key functionalities include:
*   **Shuffling**: `shuffle_1d_rs` and `shuffle_rs` implement random shuffling of 1D and 2D arrays, respectively. They use `rand::ChaCha8Rng` for seeded randomness or `rand::rng()` for unseeded randomness.
    *   `shuffle_1d_rs` [rust/src/generic.rs:23-33]()
    *   `shuffle_rs` [rust/src/generic.rs:35-78]()
*   **Data Structures**: Defines `RangeRecord` [rust/src/generic.rs:80-99]() and `DrawdownRecord` [rust/src/generic.rs:123-134]() structs, which are `#[repr(C)]` for compatibility with NumPy structured arrays. These structs implement the `numpy::Element` trait to allow direct conversion to and from NumPy dtypes.
*   **Input Validation**: Helper functions like `validate_window` [rust/src/generic.rs:155-160](), `check_bounds` [rust/src/generic.rs:162-167](), and `validate_group_lens` [rust/src/generic.rs:177-186]() ensure inputs meet requirements.
*   **Array Conversion**: `array1_as_slice_cow` [rust/src/generic.rs:189-194]() and `array2_as_slice_cow` [rust/src/generic.rs:196-205]() provide efficient ways to get a slice or owned copy of NumPy arrays, preferring borrowed slices when possible (e.g., for C-contiguous arrays).
*   **Flexible Arrays**: The `FlexArray` enum [rust/src/generic.rs:207-213]() handles various input array shapes (scalar, 1D, 2D) and layouts, allowing kernels to accept flexible inputs.

The Python dispatch for `generic` functions is handled in `vectorbt/generic/dispatch.py`. For example, `vectorbt.generic.dispatch.shuffle_1d` [vectorbt/generic/dispatch.py:29-51]() resolves to `shuffle_1d_rs` if the Rust engine is selected and compatible.

#### Diagram: `generic.rs` Function Flow

```mermaid
graph TD
    subgraph Python Dispatch
        A[vectorbt.generic.dispatch.shuffle_1d] --> B{Resolve Engine};
        C[vectorbt.generic.dispatch.shuffle] --> B;
    end

    subgraph Rust Kernel (vectorbt_rust.generic)
        B -- "engine='rust'" --> D[shuffle_1d_rs(a: PyReadonlyArray1, seed: Option<u64>)];
        B -- "engine='rust'" --> E[shuffle_rs(a: PyReadonlyArray2, seed: Option<u64>)];
        D --> D1{array1_as_slice_cow};
        E --> E1{as_array};
        D1 --> D2[shuffle_1d(slice, seed)];
        E1 --> E2[shuffle_2d(array, seed)];
        D2 --> F[PyArray1::from_vec];
        E2 --> G[PyArray2::from_owned_array];
    end

    subgraph Rust Internal Functions
        D2 -- "Uses" --> H[rand::ChaCha8Rng];
        E2 -- "Uses" --> H;
        E2 -- "Uses" --> I[ndarray::Array2];
    end

    F --> J[Return PyArray1 to Python];
    G --> K[Return PyArray2 to Python];

    style A fill:#add8e6,stroke:#333,stroke-width:2px
    style C fill:#add8e6,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#90ee90,stroke:#333,stroke-width:2px
    style E fill:#90ee90,stroke:#333,stroke-width:2px
    style F fill:#90ee90,stroke:#333,stroke-width:2px
    style G fill:#90ee90,stroke:#333,stroke-width:2px
    style H fill:#fffacd,stroke:#333,stroke-width:1px
    style I fill:#fffacd,stroke:#333,stroke-width:1px
    style J fill:#add8e6,stroke:#333,stroke-width:2px
    style K fill:#add8e6,stroke:#333,stroke-width:2px
```
*Diagram: `generic.rs` Shuffle Function Flow*

Sources:
* [rust/src/generic.rs:23-78]()
* [rust/src/generic.rs:80-153]()
* [rust/src/generic.rs:155-186]()
* [rust/src/generic.rs:189-213]()
* [vectorbt/generic/dispatch.py:29-51]()

### `portfolio.rs`

The `src/portfolio.rs` module (not provided in full) would contain the Rust implementations for portfolio simulation logic. This is a critical component for `vectorbt`'s backtesting capabilities. Based on the `vectorbt/portfolio/dispatch.py` (not provided), it would likely include functions for order execution, state management, and record generation, mirroring the Numba kernels in `vectorbt/portfolio/nb.py`.

### `signals.rs`

The `src/signals.rs` module implements various signal generation and cleaning algorithms.
*   **Signal Cleaning**: `clean_enex_1d` [rust/src/signals.rs:14-34]() and `clean_enex_2d` [rust/src/signals.rs:36-65]() are used to clean entry and exit signals, ensuring that entries and exits alternate correctly. `entry_first` parameter determines the initial phase.
*   **Random Signal Generation**:
    *   `generate_rand` [rust/src/signals.rs:67-80]() generates `n` random signals per column.
    *   `generate_rand_by_prob` [rust/src/signals.rs:82-114]() generates signals based on a probability array.
    *   `generate_rand_ex` [rust/src/signals.rs:120-151]() and `generate_rand_ex_by_prob` [rust/src/signals.rs:153-195]() generate random exit signals following entry signals, with parameters for wait periods, until-next-entry logic, and probability.

These functions are exposed to Python via `pyo3` and integrated into `vectorbt` through `vectorbt/signals/dispatch.py` (not provided).

Sources:
* [rust/src/signals.rs:14-65]()
* [rust/src/signals.rs:67-195]()

### `records.rs`

The `src/records.rs` module provides Rust implementations for efficient indexing and manipulation of structured NumPy record arrays. This is crucial for handling sparse event data generated by simulations.

Key functions:
*   **Column Range Calculation**: `col_range` [rust/src/records.rs:24-46]() and its Python wrapper `col_range_rs` [rust/src/records.rs:48-60]() compute the start and end indices for each column within a flattened record array, assuming records are sorted by column.
*   **Column Range Selection**: `col_range_select` [rust/src/records.rs:62-91]() and `col_range_select_rs` [rust/src/records.rs:94-113]() select records belonging to a subset of columns based on the pre-computed column ranges.
*   **Record Column Range Selection**: `record_col_range_select_rs` [rust/src/records.rs:138-203]() is a specialized function that selects records and also patches the `col` field of the selected records to reflect their new column indices in the subset. This involves direct memory manipulation using `std::ptr::copy_nonoverlapping` [rust/src/records.rs:187-190]() and pointer arithmetic to update the `col` field [rust/src/records.rs:193-196]().
*   **Column Mapping**: `col_map` [rust/src/records.rs:115-135]() (and its Python wrapper `col_map_rs` in `vectorbt/records/dispatch.py`) computes a mapping from original record indices to new indices grouped by column, along with the length of each column's records.
*   **Column Map Selection**: `col_map_select` [rust/src/records.rs:205-208]() (and its Python wrapper `col_map_select_rs` in `vectorbt/records/dispatch.py`) selects records based on a column map and a subset of new columns.
*   **Record Column Map Selection**: `record_col_map_select_rs` (not fully shown, but inferred from `vectorbt/records/dispatch.py`) performs a similar operation to `record_col_range_select_rs` but uses a column map for selection.

The `vectorbt/records/dispatch.py` module handles the dispatch to these Rust functions. It includes `record_array_compatible_with_rust` [vectorbt/records/dispatch.py:106-122]() to check if a NumPy structured array meets the requirements for Rust processing (e.g., `id` and `col` fields as `int64`).

#### Diagram: `records.rs` Indexing Flow

```mermaid
graph TD
    subgraph Python Dispatch (vectorbt.records.dispatch)
        A[col_range(col_arr, n_cols)] --> B{Resolve Engine};
        C[record_col_range_select(records, col_range, new_cols)] --> B;
    end

    subgraph Rust Kernel (vectorbt_rust.records)
        B -- "engine='rust'" --> D[col_range_rs(col_arr: PyReadonlyArray1<i64>, n_cols: usize)];
        B -- "engine='rust'" --> E[record_col_range_select_rs(records: PyAny, col_range: PyReadonlyArray2<i64>, new_cols: PyReadonlyArray1<i64>)];

        D --> D1[col_range(col_arr_slice, n_cols)];
        E --> E1[col_range_select(cr_slice, new_cols_slice)];
        E --> E2[array_raw_parts(records)];
        E --> E3[record_col_offset(records)];
        E --> E4[numpy_empty(new_n, dtype)];

        D1 --> F[PyArray2::from_owned_array];
        E1 & E2 & E3 & E4 --> G[Copy records and patch 'col' field];
    end

    subgraph Rust Internal Functions
        D1 -- "Returns" --> H[Vec<i64> (col_range)];
        E1 -- "Returns" --> I[Vec<i64> (indices), Vec<i64> (col_arr)];
        G -- "Uses" --> J[std::ptr::copy_nonoverlapping];
    end

    F --> K[Return PyArray2 to Python];
    G --> L[Return PyAny (new record array) to Python];

    style A fill:#add8e6,stroke:#333,stroke-width:2px
    style C fill:#add8e6,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#90ee90,stroke:#333,stroke-width:2px
    style E fill:#90ee90,stroke:#333,stroke-width:2px
    style F fill:#90ee90,stroke:#333,stroke-width:2px
    style G fill:#90ee90,stroke:#333,stroke-width:2px
    style H fill:#fffacd,stroke:#333,stroke-width:1px
    style I fill:#fffacd,stroke:#333,stroke-width:1px
    style J fill:#fffacd,stroke:#333,stroke-width:1px
    style K fill:#add8e6,stroke:#333,stroke-width:2px
    style L fill:#add8e6,stroke:#333,stroke-width:2px
```
*Diagram: `records.rs` Indexing and Selection Flow*

Sources:
* [rust/src/records.rs:24-60]()
* [rust/src/records.rs:62-113]()
* [rust/src/records.rs:138-203]()
* [rust/src/records.rs:115-135]()
* [rust/src/records.rs:205-208]()
* [vectorbt/records/dispatch.py:24-37]()
* [vectorbt/records/dispatch.py:40-61]()
* [vectorbt/records/dispatch.py:64-87]()
* [vectorbt/records/dispatch.py:90-104]()
* [vectorbt/records/dispatch.py:106-122]()
* [vectorbt/records/dispatch.py:125-147]()
* [vectorbt/records/dispatch.py:150-175]()

### `returns.rs`

The `src/returns.rs` module provides Rust implementations for various return calculations and metrics.

Key functions (inferred from `vectorbt/returns/dispatch.py`):
*   `get_return_rs`: Calculates a single return value.
*   `returns_1d_rs`, `returns_rs`: Compute returns from a series of values, with an initial value.
*   `cum_returns_1d_rs`, `cum_returns_rs`: Calculate cumulative returns.
*   `cum_returns_final_1d_rs`, `cum_returns_final_rs`: Compute the final cumulative return.
*   `rolling_cum_returns_final_rs`: Calculates rolling final cumulative returns over a window.
*   `total_return_rs`: Computes the total return.
*   `annual_return_rs`: Calculates annualized returns.
*   `annual_factor_rs`: Computes the annualization factor.
*   `max_drawdown_rs`: Determines the maximum drawdown.
*   `calmar_ratio_rs`: Calculates the Calmar ratio.
*   `omega_ratio_rs`: Computes the Omega ratio.
*   `sharpe_ratio_rs`: Calculates the Sharpe ratio.
*   `sortino_ratio_rs`: Computes the Sortino ratio.
*   `stats_rs`: A comprehensive function to calculate various return statistics.

The module also includes helper functions like `validate_same_shape_2d` [rust/src/returns.rs:11-18](), `reduce_pair_2d_by_col` [rust/src/returns.rs:20-38](), `rolling_apply_2d_by_col` [rust/src/returns.rs:40-73](), and `rolling_apply_pair_2d_by_col` [rust/src/returns.rs:75-118]() for common array operations. Statistical functions like `mean_strict` [rust/src/returns.rs:120-132](), `percentile_unsorted` [rust/src/returns.rs:134-152](), `nanmean_shifted` [rust/src/returns.rs:154-169](), `nanstd_shifted` [rust/src/returns.rs:171-191](), `nanmean_pair_diff` [rust/src/returns.rs:193-208](), and `nanstd_pair_diff` [rust/src/returns.rs:210-230]() are also present.

The Python dispatch for `returns` functions is in `vectorbt/returns/dispatch.py`. It includes `returns_init_value_compatible_with_rust` [vectorbt/returns/dispatch.py:23-37]() to check compatibility of input shapes for returns calculations.

Sources:
* [rust/src/returns.rs:11-230]()
* [vectorbt/returns/dispatch.py:40-185]()
* [vectorbt/returns/dispatch.py:23-37]()

### `indicators.rs`

The `src/indicators.rs` module provides Rust implementations for various technical indicators. It focuses on efficiency for common calculations like moving averages and standard deviations.

Key functionalities:
*   **Moving Average (MA)**: `ma_2d` [rust/src/indicators.rs:27-34]() calculates moving averages, supporting both simple moving average (SMA) and exponential weighted moving average (EWMA). `ma_rs` [rust/src/indicators.rs:90-102]() is the Python wrapper.
*   **Moving Standard Deviation (MSTD)**: `mstd_2d` [rust/src/indicators.rs:36-44]() calculates moving standard deviations, also supporting SMA and EWMA. `mstd_rs` [rust/src/indicators.rs:104-117]() is the Python wrapper.
*   **Caching**: `build_ma_cache` [rust/src/indicators.rs:51-68]() and `build_mstd_cache` [rust/src/indicators.rs:70-87]() are used to pre-compute and cache MA and MSTD values for different windows and EWMA settings. This is particularly useful for indicators that rely on these components, such as Bollinger Bands. `ma_cache_rs` [rust/src/indicators.rs:120-127]() and `mstd_cache_rs` [rust/src/indicators.rs:144-153]() are their Python wrappers.
*   **Cache Application**: `ma_apply_rs` [rust/src/indicators.rs:131-141]() and `mstd_apply_rs` [rust/src/indicators.rs:156-167]() retrieve pre-computed values from the cache.
*   **Bollinger Bands (BB)**: `bb_cache_rs` [rust/src/indicators.rs:170-184]() and `bb_apply_rs` [rust/src/indicators.rs:187-209]() implement Bollinger Bands, leveraging the MA and MSTD caches.
*   **Differencing**: `diff_2d` [rust/src/indicators.rs:46-48]() computes the difference between consecutive elements.
*   **Utility**: `tuple_hash` [rust/src/indicators.rs:15-18]() for hashing tuples to use as cache keys, and `validate_param_lengths` [rust/src/indicators.rs:20-25]() for input validation.

The Python dispatch for `indicators` functions is in `vectorbt/indicators/dispatch.py` (not provided).

Sources:
* [rust/src/indicators.rs:15-25]()
* [rust/src/indicators.rs:27-48]()
* [rust/src/indicators.rs:51-87]()
* [rust/src/indicators.rs:90-117]()
* [rust/src/indicators.rs:120-127]()
* [rust/src/indicators.rs:131-141]()
* [rust/src/indicators.rs:144-153]()
* [rust/src/indicators.rs:156-167]()
* [rust/src/indicators.rs:170-209]()

### `labels.rs`

The `src/labels.rs` module provides Rust implementations for generating various types of labels, often used in machine learning contexts for financial time series. These labels typically derive from future price movements.

Key functionalities:
*   **Future Mean/Standard Deviation**: `future_mean_apply_rolling_c` [rust/src/labels.rs:33-72]() and `future_std_apply_rolling_c` [rust/src/labels.rs:74-124]() calculate rolling mean and standard deviation of future values.
*   **Mean Labels**: `mean_labels_apply_rolling_c` [rust/src/labels.rs:126-166]() calculates labels based on the future mean relative to the current price.
*   **Future Min/Max**: `future_min_max_apply_rolling_c` [rust/src/labels.rs:168-203]() calculates rolling minimum or maximum of future values.
*   **Trend Labels**: Functions for generating trend labels based on different modes (`TREND_MODE_BINARY`, `TREND_MODE_BINARY_CONT`, etc.). These are typically exposed via `trend_labels_rs` (not fully shown, but inferred from the module's purpose).
*   **Utility**: `reverse_vec` [rust/src/labels.rs:19-22]() and `validate_matching_shape` [rust/src/labels.rs:24-31]() for internal use.

The Python dispatch for `labels` functions is in `vectorbt/labels/dispatch.py` (not provided).

Sources:
* [rust/src/labels.rs:13-17]()
* [rust/src/labels.rs:19-31]()
* [rust/src/labels.rs:33-203]()

---

# Page: Benchmarks and Performance Measurement

# Benchmarks and Performance Measurement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/BENCHMARKS.md](benchmarks/BENCHMARKS.md)
- [benchmarks/BENCHMARKS_NUMBA.md](benchmarks/BENCHMARKS_NUMBA.md)
- [benchmarks/BENCHMARKS_RUST.md](benchmarks/BENCHMARKS_RUST.md)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/bench_engine.py](benchmarks/bench_engine.py)
- [benchmarks/bench_matrix.py](benchmarks/bench_matrix.py)
- [rust/README.md](rust/README.md)
- [rust/src/lib.rs](rust/src/lib.rs)

</details>



This page details the benchmarking infrastructure within `vectorbt`, focusing on how the performance of Numba and Rust compute engines is measured and compared. It covers the `benchmarks/` directory, including the `bench_matrix.py` and `bench_engine.py` harnesses, the generated `BENCHMARKS.md`, `BENCHMARKS_NUMBA.md`, and `BENCHMARKS_RUST.md` result files, and instructions on how to reproduce these comparisons.

Sources:
* [benchmarks/README.md:1-163]()
* [benchmarks/bench_matrix.py:1-342]()
* [benchmarks/bench_engine.py:1-2789]()
* [benchmarks/BENCHMARKS.md:1-62]()
* [benchmarks/BENCHMARKS_NUMBA.md:1-53]()
* [benchmarks/BENCHMARKS_RUST.md:1-53]()

## Benchmarking Harnesses

The `vectorbt` project uses two primary Python scripts for benchmarking: `bench_engine.py` for single runs and `bench_matrix.py` for generating comprehensive reports across various configurations.

### `bench_engine.py`

The `bench_engine.py` script [benchmarks/bench_engine.py:1-2789]() is a correctness-aware microbenchmark tool designed to compare Numba kernels with their Rust counterparts. It executes paired Numba and Rust functions using deterministic inputs, optionally verifies output parity, and outputs results in CSV format.

**Key Features:**
*   **Deterministic Inputs**: Uses `numpy.random.default_rng(seed)` [benchmarks/bench_engine.py:125]() to generate reproducible input arrays.
*   **Numba vs. Rust Comparison**: For each `BenchmarkCase` [benchmarks/bench_engine.py:68-79](), it measures the execution time of both the Numba and Rust implementations of a function.
*   **Output Parity Check**: The `--check` argument enables verification that Numba and Rust outputs are numerically equivalent before timing, ensuring correctness.
*   **Layout Modes**: Supports different memory layouts for 1D column inputs:
    *   `view`: Passes strided column views, mimicking common `vectorbt` usage.
    *   `contiguous`: Passes contiguous 1D arrays, serving as a best-case kernel baseline.
    *   `copy-included`: Includes the overhead of copying non-contiguous 1D arrays into contiguous memory within the timed measurement.
*   **Benchmark Suites**: Allows filtering benchmark cases by suite:
    *   `core`: Excludes scalar, O(1), fixed-input, cache-lookup, metadata, and explicitly extended-only cases. This is the default for headline matrices.
    *   `extended`: Includes all available cases for deeper investigation.
*   **Warmup and Repetition**: Performs warmup calls before timing to mitigate cold-start effects and repeats measurements to get a stable "best-of-repeat" time.

**Data Flow:**

```mermaid
graph TD
    A[Start bench_engine.py] --> B{Parse Arguments};
    B --> C[Generate Input Array (make_array)];
    C --> D[Create Benchmark Cases (make_cases)];
    D --> E{Filter Cases by Suite};
    E --> F{For each BenchmarkCase};
    F --> G[Prepare Arguments for Numba/Rust];
    G --> H[Run Numba Function (nb_func)];
    H --> I[Run Rust Function (rs_func)];
    I --> J{Optional: Check Output Parity};
    J -- Yes --> K[Record Numba Time];
    J -- Yes --> L[Record Rust Time];
    K & L --> M[Calculate Speedup];
    M --> N[Output Results (CSV)];
    N --> O[End];
```

Sources:
* [benchmarks/bench_engine.py:1-2789]()
* [benchmarks/bench_engine.py:68-79]()
* [benchmarks/bench_engine.py:123-129]()
* [benchmarks/README.md:65-83]()

### `bench_matrix.py`

The `bench_matrix.py` script [benchmarks/bench_matrix.py:1-342]() orchestrates multiple runs of `bench_engine.py` across a predefined set of configurations (varying rows and columns) to generate comprehensive markdown tables. These tables include speedup matrices, and absolute Numba and Rust runtime matrices.

**Key Features:**
*   **Configuration Matrix**: Defines a `CONFIGS` list [benchmarks/bench_matrix.py:21-32]() that specifies different array dimensions (e.g., 100x1, 1Kx100) to test performance across various input sizes.
*   **Subprocess Execution**: Calls `bench_engine.py` as a subprocess for each configuration, capturing its CSV output.
*   **Markdown Report Generation**: Processes the collected benchmark data to generate three markdown files:
    *   `BENCHMARKS.md`: Shows Rust speedup over Numba.
    *   `BENCHMARKS_NUMBA.md`: Shows absolute Numba execution times.
    *   `BENCHMARKS_RUST.md`: Shows absolute Rust execution times.
*   **Statistical Analysis**: Calculates descriptive statistics (count, min, median, mean, max) for speedup and runtime values across configurations.
*   **Formatting**: Formats durations and speedup values for readability in the markdown tables.

**Data Flow:**

```mermaid
graph TD
    A[Start bench_matrix.py] --> B[Define CONFIGS];
    B --> C{For each CONFIG in CONFIGS};
    C --> D[Call bench_engine.py as Subprocess];
    D --> E[Capture CSV Output];
    E --> F[Store Results per Function and Config];
    F --> G{After all CONFIGS};
    G --> H[Calculate Overall Statistics];
    H --> I[Generate BENCHMARKS.md (Speedup Matrix)];
    H --> J[Generate BENCHMARKS_NUMBA.md (Numba Runtime)];
    H --> K[Generate BENCHMARKS_RUST.md (Rust Runtime)];
    I & J & K --> L[End];
```

Sources:
* [benchmarks/bench_matrix.py:1-342]()
* [benchmarks/bench_matrix.py:21-32]()
* [benchmarks/bench_matrix.py:42-77]()
* [benchmarks/bench_matrix.py:165-201]()

## Benchmark Results

The `benchmarks/` directory contains pre-generated markdown files that present the performance comparison between Numba and Rust. These files are outputs of `bench_matrix.py`.

### `BENCHMARKS.md`

This file [benchmarks/BENCHMARKS.md:1-62]() presents the "Rust vs Numba Speedup Matrix". Each cell in the matrix shows the Rust speedup over Numba for a specific function and input configuration. A value greater than `1.00x` indicates that Rust is faster, while a value less than `1.00x` indicates Numba is faster.

**Example Snippet:**
```markdown
| Function                              |  100x1 |   1Kx1 |  10Kx1 | 100Kx1 | 100x10 |  1Kx10 | 10Kx10 | 100Kx10 | 1Kx100 | 10Kx100 |
|---------------------------------------|--------|--------|--------|--------|--------|--------|--------|---------|--------|---------|
| generic.shuffle_1d                    |  3.23x |  2.18x |  2.18x |  2.11x |  2.80x |  1.83x |  2.00x |   1.95x |  1.85x |   1.94x |
| generic.shuffle                       |  2.59x |  1.88x |  2.04x |  1.80x |  2.05x |  1.88x |  2.14x |   1.73x |  1.91x |   2.41x |
```

Sources:
* [benchmarks/BENCHMARKS.md:1-62]()

### `BENCHMARKS_NUMBA.md`

This file [benchmarks/BENCHMARKS_NUMBA.md:1-53]() shows the "Numba Absolute Runtime Matrix". It provides the absolute execution time for each Numba kernel call under various configurations. Lower values indicate faster execution. Runtimes are formatted with compact duration units (e.g., ns, us, ms, s).

**Example Snippet:**
```markdown
| Function                              |     100x1 |      1Kx1 |     10Kx1 |    100Kx1 |    100x10 |     1Kx10 |    10Kx10 |   100Kx10 |    1Kx100 |   10Kx100 |
|---------------------------------------|-----------|-----------|-----------|-----------|-----------|-----------|-----------|-----------|-----------|-----------|
| generic.shuffle_1d                    |   1.75 us |   5.92 us |  56.21 us | 749.75 us |   1.75 us |   6.17 us |  65.92 us | 875.50 us |   6.25 us |  62.29 us |
| generic.shuffle                       |   1.83 us |   6.42 us |  66.38 us | 778.50 us |   6.92 us |  69.08 us | 862.83 us |   9.53 ms | 714.17 us |   9.05 ms |
```

Sources:
* [benchmarks/BENCHMARKS_NUMBA.md:1-53]()

### `BENCHMARKS_RUST.md`

This file [benchmarks/BENCHMARKS_RUST.md:1-53]() shows the "Rust Absolute Runtime Matrix". Similar to the Numba report, it provides the absolute execution time for each Rust kernel call. This allows for direct comparison of raw performance.

**Example Snippet:**
```markdown
| Function                              |     100x1 |      1Kx1 |     10Kx1 |    100Kx1 |    100x10 |     1Kx10 |    10Kx10 |   100Kx10 |    1Kx100 |   10Kx100 |
|---------------------------------------|-----------|-----------|-----------|-----------|-----------|-----------|-----------|-----------|-----------|-----------|
| generic.shuffle_1d                    | 541.97 ns |   2.71 us |  25.75 us | 355.17 us | 625.03 ns |   3.37 us |  32.96 us | 448.88 us |   3.37 us |  32.04 us |
| generic.shuffle                       | 707.98 ns |   3.42 us |  32.50 us | 432.50 us |   3.37 us |  36.67 us | 403.75 us |   5.51 ms | 374.25 us |   3.75 ms |
```

Sources:
* [benchmarks/BENCHMARKS_RUST.md:1-53]()

## Reproducing Numba vs Rust Comparisons

To reproduce the Numba vs. Rust performance comparisons, follow these steps:

### 1. Installation

Ensure `vectorbt` is installed with its test dependencies and the Rust extension. This involves building the `vectorbt-rust` package from source in release mode.

```bash
python -m pip install -e ".[test]"
python -m maturin develop --manifest-path rust/Cargo.toml --release
```
The `maturin develop --release` command builds the Rust extension with optimizations, which is crucial for representative benchmark results. Debug builds include extra overhead and are not suitable for performance measurement.

Sources:
* [benchmarks/README.md:18-21]()
* [rust/README.md:48-51]()

### 2. Running Single Benchmarks

You can run `bench_engine.py` directly for targeted benchmarks.

```bash
python benchmarks/bench_engine.py --rows 5000 --cols 50 --check
```

This command will output CSV data to standard output.
Useful options include:
*   `--rows` and `--cols`: Control the dimensions of the generated 2D input array.
*   `--window`: Sets the window size for rolling and indicator functions (default: 20).
*   `--nan-ratio`: Specifies the fraction of NaN values in the input (default: 0.05).
*   `--repeat`: Number of times to repeat the measurement (default: 5).
*   `--warmup`: Number of untimed warmup calls (default: 2).
*   `--seed`: Seed for deterministic input generation (default: 42).
*   `--pattern`: Runs only cases whose name contains the given substring.
*   `--check`: Verifies output parity between Numba and Rust implementations.

**Example targeted run:**
```bash
python benchmarks/bench_engine.py \
  --rows 10000 \
  --cols 10 \
  --pattern signals.generate_ohlc_stop \
  --check
```

Sources:
* [benchmarks/README.md:30-64]()

### 3. Generating Markdown Reports

To generate all three markdown benchmark matrices (`BENCHMARKS.md`, `BENCHMARKS_NUMBA.md`, `BENCHMARKS_RUST.md`), execute `bench_matrix.py`:

```bash
python benchmarks/bench_matrix.py
```

By default, these files will be written to the `benchmarks/` directory. You can specify a different output path for the speedup matrix using the `--output` argument; companion files will be derived from its stem.

```bash
python benchmarks/bench_matrix.py --output benchmarks/BENCHMARKS_LOCAL.md
```

Sources:
* [benchmarks/README.md:101-123]()

### 4. Interpretation of Results

*   **Speedup**: `speedup = numba_s / rust_s`. A value greater than `1.00x` means Rust was faster.
*   **Absolute Runtimes**: For very small kernels, a large speedup might still correspond to only nanoseconds or microseconds of difference. Absolute runtime reports provide a clearer picture in such cases.
*   **Timing Method**: The benchmarks use "best-of-repeat" timing after warmup, focusing on steady-state kernel performance rather than cold-start effects.
*   **Environment Sensitivity**: Benchmark numbers are sensitive to hardware (CPU), operating system scheduling, Python version, NumPy version, Rust compiler version, and whether the Rust extension was built in release mode. It is important to record these details when publishing or comparing results.

Sources:
* [benchmarks/README.md:127-138]()
* [benchmarks/README.md:139-142]()

### 5. Adding New Benchmark Cases

When adding new Rust kernels or modifying existing ones, new benchmark cases should be added to the `make_cases` function in `bench_engine.py` [benchmarks/bench_engine.py:177]().

**Guidelines for new cases:**
*   **Deterministic**: Inputs should be reproducible.
*   **Representative**: Reflect public dispatch behavior.
*   **Efficient**: Cheap enough to run across the full configuration matrix.
*   **Explicit Parity**: Clearly state cases where exact output parity might not be achievable.
*   **Tagging**: Use tags to exclude cases from the `core` suite if they are specialized (e.g., scalar, O(1), fixed-input, metadata, extended-only).

After adding or changing cases, run a targeted checked benchmark to verify correctness, then regenerate the matrix reports.

```bash
python benchmarks/bench_engine.py --pattern <subpackage-or-function> --check
python benchmarks/bench_matrix.py
```

Sources:
* [benchmarks/README.md:145-162]()
* [benchmarks/bench_engine.py:177]()

---

# Page: Examples and Applications

# Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/BitcoinDMAC.ipynb](examples/BitcoinDMAC.ipynb)
- [examples/MACDVolume.ipynb](examples/MACDVolume.ipynb)
- [examples/PortingBTStrategy.ipynb](examples/PortingBTStrategy.ipynb)
- [examples/StopSignals.ipynb](examples/StopSignals.ipynb)
- [examples/WalkForwardOptimization.ipynb](examples/WalkForwardOptimization.ipynb)
- [tests/notebooks/generic.ipynb](tests/notebooks/generic.ipynb)
- [tests/notebooks/ohlcv.ipynb](tests/notebooks/ohlcv.ipynb)
- [tests/notebooks/plotting.ipynb](tests/notebooks/plotting.ipynb)

</details>



This document provides practical examples demonstrating how to use vectorbt for real-world trading strategy development, backtesting, and analysis. It covers complete workflows from data acquisition through strategy evaluation, showcasing vectorbt's capabilities through concrete implementations.

For detailed API documentation of individual components used in these examples, see:
- Indicators: [Indicators](#3)
- Signals: [Signals](#4)
- Portfolio Simulation: [Portfolio Simulation](#5)
- Performance Analysis: [Records and Analysis](#6)

---

## Overview

The vectorbt library includes several comprehensive example notebooks that demonstrate end-to-end strategy development workflows. These examples illustrate:

- **Complete strategy implementations**: From data download to performance evaluation
- **Parameter optimization**: Systematic exploration of strategy parameter spaces
- **Statistical validation**: Comparing strategies against baselines and random trading
- **Visualization techniques**: Heatmaps, 3D cubes, and interactive plots
- **Walk-forward optimization**: Avoiding overfitting through proper validation

Each example follows vectorbt's core principle of vectorized operations, processing thousands of parameter combinations simultaneously rather than iterating through them sequentially.

---

## Trading Strategy Examples

This section provides an overview of key example notebooks that demonstrate various trading strategies and vectorbt features. Each example highlights specific aspects of the library, from basic indicator-based strategies to advanced optimization and comparison techniques.

For details on each example, see [Trading Strategy Examples](#9.1).

### Bitcoin DMAC Strategy

The Dual Moving Average Crossover (DMAC) strategy demonstrates fundamental vectorbt usage patterns. This example shows how to test a simple moving average crossover strategy on Bitcoin with systematic parameter exploration. It covers data acquisition, indicator calculation, signal generation, portfolio simulation, and various visualization techniques like 2D heatmaps and 3D volume plots for performance analysis across parameter combinations.

**Example Notebook**: [examples/BitcoinDMAC.ipynb]()

**Sources**: [examples/BitcoinDMAC.ipynb:1-8]()

### Stop Signals Analysis

This example focuses on large-scale parameter exploration and statistical validation of different exit strategies. It tests multiple stop types (stop loss, trailing stop, take profit) across 10 cryptocurrencies, 400 time windows, and 100 stop values each, totaling 2 million backtests. This showcases vectorbt's efficiency in handling massive parameter spaces and comparing strategy performance against random baselines.

**Example Notebook**: [examples/StopSignals.ipynb]()

**Sources**: [examples/StopSignals.ipynb:1-7]()

### Walk-Forward Optimization

The walk-forward optimization example demonstrates a robust methodology to prevent overfitting by separating training and testing periods. It illustrates how to configure and execute a walk-forward analysis, optimizing strategy parameters on historical data and validating them on unseen data across multiple windows.

**Example Notebook**: [examples/WalkForwardOptimization.ipynb]()

**Sources**: [examples/WalkForwardOptimization.ipynb:1-3]()

### MACD with Volume Strategy

This example demonstrates how to build multi-indicator strategies and implement custom signal logic. It combines the Moving Average Convergence Divergence (MACD) indicator with volume-based confirmation to generate entry and exit signals, showcasing how to integrate multiple conditions for more sophisticated trading rules.

**Example Notebook**: [examples/MACDVolume.ipynb]()

**Sources**: [examples/MACDVolume.ipynb:1-2]()

### Porting a Backtrader Strategy

This notebook provides a guide on how to port an existing strategy from the `backtrader` library to `vectorbt`. It demonstrates the process of translating strategy logic and comparing the results between the two frameworks, which is useful for users migrating from other backtesting solutions.

**Example Notebook**: [examples/PortingBTStrategy.ipynb]()

**Sources**: [examples/PortingBTStrategy.ipynb:1-22]()

---

## Interactive Dashboards

Vectorbt can be integrated into interactive applications, such as Dash dashboards, to provide dynamic visualizations and real-time analysis.

For details, see [Interactive Dashboards](#9.2).

---

## Automation and Notifications

The library supports automation of data updates and strategy execution, along with notification systems for real-time alerts.

For details, see [Automation and Notifications](#9.3).

---

## Complete Integration Example

Here's how all components work together in a typical strategy development workflow:

```mermaid
graph TB
    subgraph "1. Configuration"
        Settings["vbt.settings<br/>fees, slippage, init_cash"]
        Params["Strategy parameters<br/>arrays/ranges"]
    end
    
    subgraph "2. Data"
        Download["YFData.download()"]
        OHLCV["OHLCV DataFrames"]
    end
    
    subgraph "3. Indicators"
        IndRun["IndicatorFactory.run()"]
        IndOutput["Indicator outputs<br/>MultiIndex columns"]
    end
    
    subgraph "4. Signals"
        SigGen["Signal generation<br/>crossed_above, etc."]
        SigClean["Signal cleaning<br/>clean(), first()"]
        Entry["Entry signals"]
        Exit["Exit signals"]
    end
    
    subgraph "5. Backtest"
        PFCreate["Portfolio.from_signals()"]
        Simulate["Numba simulation<br/>all combinations"]
        PFObject["Portfolio results"]
    end
    
    subgraph "6. Analysis"
        Stats["pf.stats()"]
        Trades["pf.trades"]
        Returns["pf.returns"]
        Plots["pf.plot()"]
    end
    
    subgraph "7. Optimization"
        Best["Find best params<br/>idxmax()"]
        Validate["Walk-forward<br/>validation"]
    end
    
    subgraph "8. Comparison"
        Baseline["vs Buy & Hold"]
        Random["vs Random"]
        Statistical["Statistical tests"]
    end
    
    Settings --> PFCreate
    Params --> IndRun
    Download --> OHLCV
    OHLCV --> IndRun
    IndRun --> IndOutput
    IndOutput --> SigGen
    SigGen --> SigClean
    SigClean --> Entry
    SigClean --> Exit
    Entry --> PFCreate
    Exit --> PFCreate
    PFCreate --> Simulate
    Simulate --> PFObject
    PFObject --> Stats
    PFObject --> Trades
    PFObject --> Returns
    PFObject --> Plots
    Stats --> Best
    Best --> Validate
    PFObject --> Baseline
    PFObject --> Random
    Baseline --> Statistical
    Random --> Statistical
```

### Typical Code Flow

1.  **Setup**: Configure global settings via `vbt.settings`
2.  **Data**: Download data with buffer for indicator warmup
3.  **Indicators**: Calculate indicators with parameter broadcasting
4.  **Signals**: Generate and clean entry/exit signals
5.  **Backtest**: Run portfolio simulation with all combinations
6.  **Analysis**: Extract metrics, trades, and visualize results
7.  **Optimization**: Identify best parameters and validate
8.  **Comparison**: Compare against baselines and random strategies

**Sources**: All example notebooks demonstrate this workflow with variations

---

## Summary

The examples demonstrate vectorbt's key capabilities:

| Capability | Example | Files |
|------------|---------|-------|
| Simple strategies | Bitcoin DMAC | [examples/BitcoinDMAC.ipynb]() |
| Large-scale testing | 2M backtest study | [examples/StopSignals.ipynb]() |
| Multi-indicator logic | MACD + Volume | [examples/MACDVolume.ipynb]() |
| Proper validation | Walk-forward | [examples/WalkForwardOptimization.ipynb]() |
| Parameter optimization | Grid search + heatmaps | All notebooks |
| Statistical testing | Random baselines | [examples/StopSignals.ipynb]() |
| Visualization | Plots, heatmaps, animations | All notebooks |
| Porting strategies | Backtrader to vectorbt | [examples/PortingBTStrategy.ipynb]() |

Each example follows vectorbt's vectorized approach, processing multiple parameter combinations simultaneously for computational efficiency. The notebooks serve as templates for developing your own strategies while demonstrating best practices for avoiding overfitting and validating results.

**Sources**: [examples/BitcoinDMAC.ipynb](), [examples/StopSignals.ipynb](), [examples/MACDVolume.ipynb](), [examples/WalkForwardOptimization.ipynb](), [examples/PortingBTStrategy.ipynb]()

---

# Page: Trading Strategy Examples

# Trading Strategy Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/BitcoinDMAC.ipynb](examples/BitcoinDMAC.ipynb)
- [examples/MACDVolume.ipynb](examples/MACDVolume.ipynb)
- [examples/PairsTrading.ipynb](examples/PairsTrading.ipynb)
- [examples/PortfolioOptimization.ipynb](examples/PortfolioOptimization.ipynb)
- [examples/PortingBTStrategy.ipynb](examples/PortingBTStrategy.ipynb)
- [examples/StopSignals.ipynb](examples/StopSignals.ipynb)
- [examples/WalkForwardOptimization.ipynb](examples/WalkForwardOptimization.ipynb)
- [examples/dmac_heatmap.gif](examples/dmac_heatmap.gif)
- [examples/requirements-backtrader.txt](examples/requirements-backtrader.txt)
- [tests/notebooks/generic.ipynb](tests/notebooks/generic.ipynb)
- [tests/notebooks/ohlcv.ipynb](tests/notebooks/ohlcv.ipynb)
- [tests/notebooks/plotting.ipynb](tests/notebooks/plotting.ipynb)

</details>



This document demonstrates complete trading strategy implementations using vectorbt, showcasing real-world applications from basic signal generation to advanced optimization techniques. The examples cover systematic strategy development, backtesting workflows, and performance analysis patterns that form the foundation for quantitative trading research.

For information about creating custom indicators, see [Built-in Technical Indicators](#3.2). For portfolio construction and simulation details, see [Portfolio Class and Simulation Modes](#5.1). For performance analysis methods, see [Records and Analysis](#6).

## DMAC Strategy Implementation

The Dual Moving Average Crossover (DMAC) strategy serves as the primary example for demonstrating vectorbt's core workflow from data acquisition through advanced analysis. This strategy generates buy signals when a fast moving average crosses above a slow moving average, and sell signals on the reverse crossover.

### Basic Strategy Setup

```mermaid
flowchart TD
    YF["vbt.YFData.download()"] --> OHLCV["OHLCV DataFrame"]
    OHLCV --> MA["vbt.MA.run()"]
    MA --> Fast["fast_ma"]
    MA --> Slow["slow_ma"]
    Fast --> Cross["fast_ma > slow_ma"]
    Slow --> Cross
    Cross --> Entries["entries"]
    Cross --> Exits["exits"]
    Entries --> PF["vbt.Portfolio.from_signals()"]
    Exits --> PF
    PF --> Analysis["Performance Analysis"]
```

The implementation begins with data acquisition using `vbt.YFData.download()` to fetch Bitcoin price data, followed by moving average calculation using the `MA` indicator factory. The strategy logic compares fast and slow moving averages to generate boolean entry and exit signals.

Sources: [examples/BitcoinDMAC.ipynb:80-120]()

### Signal Generation and Portfolio Construction

```mermaid
flowchart LR
    subgraph "Signal Generation"
        Price["price: pd.Series"] --> MA_Fast["MA.run(price, window=fast)"]
        Price --> MA_Slow["MA.run(price, window=slow)"]
        MA_Fast --> Cross_Above["fast > slow"]
        MA_Slow --> Cross_Above
        Cross_Above --> Entries["entries: pd.Series[bool]"]
        Cross_Above --> Exits["exits: pd.Series[bool]"]
    end
    
    subgraph "Portfolio Construction"
        Entries --> Portfolio["Portfolio.from_signals()"]
        Exits --> Portfolio
        Portfolio --> Stats["portfolio.stats()"]
        Portfolio --> Trades["portfolio.trades()"]
        Portfolio --> Returns["portfolio.returns()"]
    end
```

The DMAC strategy demonstrates vectorbt's signal-based approach where boolean arrays represent trading decisions. The `Portfolio.from_signals()` method transforms these signals into a complete trading simulation with configurable parameters for initial cash, fees, and slippage.

Sources: [examples/BitcoinDMAC.ipynb:160-200]()

### Parameter Optimization and Heatmap Analysis

The DMAC example showcases vectorbt's vectorized optimization capabilities through parameter sweeps across multiple fast and slow window combinations:

| Analysis Type | Method | Output |
|---------------|--------|--------|
| 2D Heatmap | `fast_ma.vbt.tile()` + `slow_ma.vbt.tile()` | Parameter performance grid |
| 3D Visualization | Multi-dimensional broadcasting | Time-varying performance |
| Comparative Analysis | Random strategy generation | Strategy validation |

```mermaid
flowchart TD
    subgraph "Parameter Space"
        Fast_Range["fast_windows: [10, 15, 20, ...]"]
        Slow_Range["slow_windows: [20, 30, 40, ...]"]
    end
    
    subgraph "Vectorized Execution"
        Fast_Range --> Broadcast["Broadcasting Arrays"]
        Slow_Range --> Broadcast
        Broadcast --> MA_Matrix["MA Matrix Calculation"]
        MA_Matrix --> Signal_Matrix["Signal Matrix"]
        Signal_Matrix --> Portfolio_Matrix["Portfolio Matrix"]
    end
    
    subgraph "Analysis Output"
        Portfolio_Matrix --> Heatmap["2D Performance Heatmap"]
        Portfolio_Matrix --> Best_Params["Optimal Parameters"]
        Portfolio_Matrix --> Stats_Cube["3D Statistics Cube"]
    end
```

The optimization process leverages numpy broadcasting to compute thousands of parameter combinations simultaneously, demonstrating vectorbt's computational efficiency advantage over traditional looping approaches.

Sources: [examples/BitcoinDMAC.ipynb:300-500]()

## Stop Loss and Risk Management Strategies

The stop signals example demonstrates sophisticated risk management through systematic testing of different exit mechanisms across multiple assets and timeframes.

### Multi-Asset Stop Strategy Framework

```mermaid
flowchart TD
    subgraph "Data Layer"
        Symbols["symbols: ['BTC-USD', 'ETH-USD', ...]"]
        YFData["vbt.YFData.download(symbols)"]
        Symbols --> YFData
    end
    
    subgraph "Strategy Layer"
        YFData --> Windows["Time Windows"]
        Windows --> Exit_Types["['SL', 'TS', 'TP', 'Random', 'Holding']"]
        Exit_Types --> Stop_Values["stops: np.arange(0.01, 1.01, 0.01)"]
    end
    
    subgraph "Execution Layer"
        Stop_Values --> Signal_Gen["Signal Generation"]
        Signal_Gen --> Portfolio_Array["Portfolio Array (2M tests)"]
        Portfolio_Array --> Performance["Performance Statistics"]
    end
```

This framework processes 2 million individual backtests across 10 assets, 400 time windows, 5 exit types, and 100 stop values, demonstrating vectorbt's scalability for large-scale strategy research.

Sources: [examples/StopSignals.ipynb:35-82]()

### Stop Signal Implementation Patterns

The example implements five distinct exit mechanisms:

| Exit Type | Implementation | Use Case |
|-----------|----------------|----------|
| SL (Stop Loss) | Fixed percentage below entry | Risk limitation |
| TS (Trailing Stop) | Dynamic stop following price | Profit protection |
| TP (Take Profit) | Fixed percentage above entry | Profit taking |
| Random | Random exit timing | Baseline comparison |
| Holding | No exit signal | Buy-and-hold benchmark |

```mermaid
flowchart LR
    subgraph "Stop Signal Generation"
        Entry["entry_signal"] --> SL["vbt.STEX.generate_stop_exits()"]
        Price["price_data"] --> SL
        SL --> Stop_Exits["stop_exits"]
        
        Entry --> TS["vbt.STEX.generate_stop_exits()"]
        Price --> TS
        TS --> Trail_Exits["trail_exits"]
        
        Entry --> TP["vbt.STEX.generate_stop_exits()"]
        Price --> TP
        TP --> Profit_Exits["profit_exits"]
    end
```

Each stop type utilizes vectorbt's signal factories with choice functions to generate exit conditions based on price action and position parameters. The `vbt.STEX.generate_stop_exits()` function is central to this.

Sources: [examples/StopSignals.ipynb:100-200]()

## Walk-Forward Optimization

Walk-forward optimization demonstrates out-of-sample validation by training strategies on historical data and testing on unseen future periods.

### Time Series Splitting Framework

```mermaid
flowchart TD
    subgraph "Split Configuration"
        Config["split_kwargs"] --> N["n=30 windows"]
        Config --> Length["window_len=365*2 days"]
        Config --> Sets["set_lens=(180,) test days"]
        Config --> Direction["left_to_right=False"]
    end
    
    subgraph "Optimization Process"
        N --> Train_Period["Training Period (585 days)"]
        Length --> Train_Period
        Train_Period --> Test_Period["Test Period (180 days)"]
        Sets --> Test_Period
        Test_Period --> Walk_Forward["Walk Forward"]
        Walk_Forward --> Next_Window["Next Window"]
    end
    
    subgraph "Strategy Testing"
        Train_Period --> Optimize["Parameter Optimization"]
        Optimize --> Best_Params["Best Parameters"]
        Best_Params --> Test_Apply["Apply to Test Period"]
        Test_Apply --> OOS_Performance["Out-of-Sample Results"]
    end
```

The walk-forward process creates 30 overlapping windows, each containing 2 years of data with 180 days reserved for out-of-sample testing, enabling robust strategy validation across different market conditions.

Sources: [examples/WalkForwardOptimization.ipynb:20-32]()

### Portfolio Configuration and Direction Handling

```mermaid
flowchart LR
    subgraph "Portfolio Parameters"
        PF_Config["pf_kwargs"] --> Direction["direction='both'"]
        PF_Config --> Freq["freq='d'"]
        Direction --> Long["Long Positions"]
        Direction --> Short["Short Positions"]
    end
    
    subgraph "Window Optimization"
        Windows["windows: np.arange(10, 50)"]
        Windows --> MA_Test["Moving Average Tests"]
        MA_Test --> Performance["Performance Metrics"]
        Performance --> Best_Window["Optimal Window"]
    end
    
    subgraph "Validation Process"
        Best_Window --> Train_Apply["Apply to Training"]
        Train_Apply --> Test_Validate["Validate on Test"]
        Test_Validate --> Results["OOS Results"]
    end
```

The framework supports both long and short positions with daily frequency, testing moving average windows from 10 to 50 periods to identify optimal parameters for each time window.

Sources: [examples/WalkForwardOptimization.ipynb:26-30](), [examples/WalkForwardOptimization.ipynb:38-40]()

## Portfolio Optimization with PyPortfolioOpt

This example demonstrates integrating `vectorbt` with `pypfopt` for advanced portfolio optimization techniques. It focuses on constructing and backtesting portfolios based on modern portfolio theory (MPT) principles.

### Data Preparation and Expected Returns

```mermaid
graph TD
    Start[Start] --> DownloadData[vbt.YFData.download(symbols)]
    DownloadData --> GetClosePrices[yfdata.get('Close')]
    GetClosePrices --> CalculateReturns[expected_returns.mean_historical_return(price)]
    CalculateReturns --> CalculateCovariance[risk_models.sample_cov(price)]
    CalculateCovariance --> EfficientFrontier[EfficientFrontier(mu, S)]
    EfficientFrontier --> OptimizePortfolio[ef.max_sharpe()]
    OptimizePortfolio --> CleanWeights[ef.clean_weights()]
    CleanWeights --> GenerateOrders[order_func_nb]
    GenerateOrders --> PortfolioSimulation[vbt.Portfolio.from_order_func()]
    PortfolioSimulation --> End[End]
```

The process involves downloading historical price data using `vbt.YFData`, calculating expected returns and covariance matrices using `pypfopt`'s `expected_returns.mean_historical_return()` and `risk_models.sample_cov()`, and then using these to optimize portfolio weights with `EfficientFrontier`.

Sources: [examples/PortfolioOptimization.ipynb:17-25](), [examples/PortfolioOptimization.ipynb:60-91]()

### Custom Order Function for Portfolio Rebalancing

A key aspect of this example is the use of a custom Numba-compiled order function (`order_func_nb`) to implement the rebalancing logic derived from `pypfopt`'s optimized weights. This function is passed to `vbt.Portfolio.from_order_func()` to simulate the portfolio.

```python
@njit
def order_func_nb(
    i,
    init_cash,
    cash_deposits,
    cash_withdrawals,
    last_price,
    portfolio_value,
    last_holdings,
    last_debt,
    last_free_cash,
    last_val_price,
    last_val_pos,
    last_val_value,
    last_val_debt,
    last_val_free_cash,
    group_lens,
    call_seq,
    segment_mask,
    is_entry,
    is_exit,
    is_open,
    is_close,
    size_type,
    size,
    direction,
    fees,
    slippage,
    min_size,
    max_size,
    avg_price,
    reject_prob,
    req_size,
    req_direction,
    log_id,
    log_idx,
    log_segment_mask,
    log_is_entry,
    log_is_exit,
    log_is_open,
    log_is_close,
    log_size,
    log_price,
    log_fees,
    log_slippage,
    log_value,
    log_pos,
    log_cash,
    log_debt,
    log_pnl,
    log_return,
    log_direction,
    log_status,
    log_meta,
    _weights,
    _rebalance_freq,
    _last_rebalance_idx,
    _last_rebalance_idx_nb
):
    # ... (logic to determine rebalancing based on _rebalance_freq)
    # ... (calculate target positions based on _weights)
    # ... (generate orders using order_nb)
    return (
        init_cash,
        cash_deposits,
        cash_withdrawals,
        last_price,
        portfolio_value,
        last_holdings,
        last_debt,
        last_free_cash,
        last_val_price,
        last_val_pos,
        last_val_value,
        last_val_debt,
        last_val_free_cash,
        group_lens,
        call_seq,
        segment_mask,
        is_entry,
        is_exit,
        is_open,
        is_close,
        size_type,
        size,
        direction,
        fees,
        slippage,
        min_size,
        max_size,
        avg_price,
        reject_prob,
        req_size,
        req_direction,
        log_id,
        log_idx,
        log_segment_mask,
        log_is_entry,
        log_is_exit,
        log_is_open,
        log_is_close,
        log_size,
        log_price,
        log_fees,
        log_slippage,
        log_value,
        log_pos,
        log_cash,
        log_debt,
        log_pnl,
        log_return,
        log_direction,
        log_status,
        log_meta,
        _weights,
        _rebalance_freq,
        _last_rebalance_idx,
        _last_rebalance_idx_nb
    )
```

This `order_func_nb` is a Numba-compiled function that takes the current state of the portfolio and market data, and based on the optimized weights and a defined rebalancing frequency, it generates buy and sell orders. This demonstrates the flexibility of `vectorbt`'s `from_order_func` for implementing complex, custom trading logic.

Sources: [examples/PortfolioOptimization.ipynb:102-103](), [examples/PortfolioOptimization.ipynb:105-170]()

## Pairs Trading

The Pairs Trading example illustrates how to implement a classic statistical arbitrage strategy in `vectorbt` and compares its performance with a `backtrader` implementation.

### Strategy Logic

The core idea of pairs trading is to identify two historically correlated assets. When their price ratio or spread deviates significantly from its historical mean, a trade is initiated: short the overperforming asset and long the underperforming one, expecting the spread to revert to its mean.

```mermaid
graph TD
    Start[Start] --> DownloadData[vbt.YFData.download(SYMBOL1, SYMBOL2)]
    DownloadData --> CalculateSpread[Calculate Spread (OLS or Log Return)]
    CalculateSpread --> CalculateZScore[Calculate Z-Score of Spread]
    CalculateZScore --> CheckUpperThreshold[Z-Score > UPPER]
    CheckUpperThreshold -- True --> ShortPair[Short SYMBOL1, Long SYMBOL2]
    CheckZScoreLowerThreshold[Z-Score < LOWER]
    CalculateZScore --> CheckZScoreLowerThreshold
    CheckZScoreLowerThreshold -- True --> LongPair[Long SYMBOL1, Short SYMBOL2]
    CheckZScoreMeanReversion[Z-Score crosses 0]
    CalculateZScore --> CheckZScoreMeanReversion
    CheckZScoreMeanReversion -- True --> ClosePositions[Close all positions]
    ShortPair --> PortfolioSimulation[vbt.Portfolio.from_order_func()]
    LongPair --> PortfolioSimulation
    ClosePositions --> PortfolioSimulation
    PortfolioSimulation --> End[End]
```

The example uses either Ordinary Least Squares (OLS) regression or log returns to define the spread between the two assets, and then calculates a Z-score to identify deviations.

Sources: [examples/PairsTrading.ipynb:7-8](), [examples/PairsTrading.ipynb:30-43]()

### `vectorbt` Implementation with `from_order_func`

Similar to the portfolio optimization example, the pairs trading strategy is implemented using `vbt.Portfolio.from_order_func()`. This allows for highly customized order generation logic based on the calculated spread and Z-score. The `order_func_nb` in this context manages opening and closing long/short positions for the pair.

```python
@njit
def order_func_nb(
    i,
    init_cash,
    cash_deposits,
    cash_withdrawals,
    last_price,
    portfolio_value,
    last_holdings,
    last_debt,
    last_free_cash,
    last_val_price,
    last_val_pos,
    last_val_value,
    last_val_debt,
    last_val_free_cash,
    group_lens,
    call_seq,
    segment_mask,
    is_entry,
    is_exit,
    is_open,
    is_close,
    size_type,
    size,
    direction,
    fees,
    slippage,
    min_size,
    max_size,
    avg_price,
    reject_prob,
    req_size,
    req_direction,
    log_id,
    log_idx,
    log_segment_mask,
    log_is_entry,
    log_is_exit,
    log_is_open,
    log_is_close,
    log_size,
    log_price,
    log_fees,
    log_slippage,
    log_value,
    log_pos,
    log_cash,
    log_debt,
    log_pnl,
    log_return,
    log_direction,
    log_status,
    log_meta,
    _zscore,
    _upper,
    _lower,
    _order_pct1,
    _order_pct2
):
    # ... (logic to determine entry/exit based on z-score and thresholds)
    # ... (use order_nb to place buy/sell orders for SYMBOL1 and SYMBOL2)
    return (
        init_cash,
        cash_deposits,
        cash_withdrawals,
        last_price,
        portfolio_value,
        last_holdings,
        last_debt,
        last_free_cash,
        last_val_price,
        last_val_pos,
        last_val_value,
        last_val_debt,
        last_val_free_cash,
        group_lens,
        call_seq,
        segment_mask,
        is_entry,
        is_exit,
        is_open,
        is_close,
        size_type,
        size,
        direction,
        fees,
        slippage,
        min_size,
        max_size,
        avg_price,
        reject_prob,
        req_size,
        req_direction,
        log_id,
        log_idx,
        log_segment_mask,
        log_is_entry,
        log_is_exit,
        log_is_open,
        log_is_close,
        log_size,
        log_price,
        log_fees,
        log_slippage,
        log_value,
        log_pos,
        log_cash,
        log_debt,
        log_pnl,
        log_return,
        log_direction,
        log_status,
        log_meta,
        _zscore,
        _upper,
        _lower,
        _order_pct1,
        _order_pct2
    )
```

This example highlights `vectorbt`'s ability to handle multi-asset strategies and complex order sizing/direction logic within a Numba-optimized environment. It also provides a direct comparison with a `backtrader` implementation, demonstrating the differences in approach and performance.

Sources: [examples/PairsTrading.ipynb:59-65](), [examples/PairsTrading.ipynb:122-197]()

## MACD Volume Strategy

The MACD Volume example demonstrates how to combine price-based indicators with volume-based signals to create a more robust trading strategy. It specifically uses the Moving Average Convergence Divergence (MACD) indicator alongside volume analysis.

### Strategy Components

The strategy involves:
1.  **MACD Calculation**: Using `vbt.MACD.run()` to generate MACD, Signal Line, and Histogram.
2.  **Volume Analysis**: Incorporating volume data to confirm MACD signals or filter out weak signals.
3.  **Signal Generation**: Combining MACD crossovers with volume conditions to produce entry and exit signals.

```mermaid
graph TD
    Start[Start] --> DownloadOHLCV[vbt.YFData.download(symbol)]
    DownloadOHLCV --> GetClose[ohlcv.get('Close')]
    DownloadOHLCV --> GetVolume[ohlcv.get('Volume')]
    GetClose --> CalculateMACD[vbt.MACD.run(close)]
    CalculateMACD --> MACDLine[MACD Line]
    CalculateMACD --> SignalLine[Signal Line]
    MACDLine --> Crossover[MACD Crossover Logic]
    SignalLine --> Crossover
    GetVolume --> VolumeCondition[Volume-based Filtering]
    Crossover --> CombinedSignals[Combine with Volume]
    VolumeCondition --> CombinedSignals
    CombinedSignals --> Entries[Entries]
    CombinedSignals --> Exits[Exits]
    Entries --> Portfolio[vbt.Portfolio.from_signals()]
    Exits --> Portfolio
    Portfolio --> End[End]
```

This example showcases how `vectorbt` allows for the easy integration of multiple indicators and custom logic to build sophisticated strategies.

Sources: [examples/MACDVolume.ipynb:1-20]()

## Porting a `backtrader` Strategy

The `PortingBTStrategy` notebook provides a step-by-step guide on how to convert an existing `backtrader` strategy into `vectorbt`. This is particularly useful for users familiar with `backtrader` who want to leverage `vectorbt`'s vectorized performance and advanced analysis features.

### Comparison of Frameworks

The example highlights the differences in philosophy and implementation between `backtrader` (event-driven) and `vectorbt` (vectorized).

```mermaid
graph LR
    subgraph "backtrader"
        BT_Data[Data Feeds] --> BT_Strategy[Strategy Class (next() method)]
        BT_Strategy --> BT_Broker[Broker Simulation]
        BT_Broker --> BT_Results[Results]
    end

    subgraph "vectorbt"
        VBT_Data[DataFrames (OHLCV)] --> VBT_Indicators[Vectorized Indicators]
        VBT_Indicators --> VBT_Signals[Boolean Signal Arrays]
        VBT_Signals --> VBT_Portfolio[Portfolio.from_signals() or from_order_func()]
        VBT_Portfolio --> VBT_Results[Results]
    end
```

The porting process typically involves:
1.  **Data Loading**: Adapting `backtrader`'s data feeds to `vectorbt`'s `pd.DataFrame` based data.
2.  **Indicator Translation**: Converting `backtrader` indicators to `vectorbt`'s vectorized indicator functions (e.g., `vbt.RSI.run()`, `vbt.MA.run()`).
3.  **Signal Generation**: Re-implementing the strategy's `next()` method logic into vectorized operations that produce boolean entry/exit signals.
4.  **Portfolio Simulation**: Using `vbt.Portfolio.from_signals()` or `vbt.Portfolio.from_order_func()` to run the backtest.

Sources: [examples/PortingBTStrategy.ipynb:18-22](), [examples/PortingBTStrategy.ipynb:30-33](), [examples/PortingBTStrategy.ipynb:43-50]()

### Example Strategy: RSI and Moving Average Crossover

The specific strategy ported in the notebook combines RSI and Moving Average Crossover signals.

```mermaid
graph TD
    Start[Start] --> DownloadData[vbt.BinanceData.download()]
    DownloadData --> OHLCV[OHLCV DataFrame]
    OHLCV --> ClosePrice[Close Price]
    ClosePrice --> CalculateRSI[vbt.RSI.run(close, window=rsi_window)]
    ClosePrice --> CalculateFastMA[vbt.MA.run(close, window=fast_window)]
    ClosePrice --> CalculateSlowMA[vbt.MA.run(close, window=slow_window)]
    CalculateRSI --> RSI_Entry[RSI < rsi_bottom]
    CalculateRSI --> RSI_Exit[RSI > rsi_top]
    CalculateFastMA --> MA_Crossover[Fast MA > Slow MA]
    CalculateSlowMA --> MA_Crossover
    RSI_Entry --> CombinedEntry[AND with MA_Crossover]
    MA_Crossover --> CombinedEntry
    RSI_Exit --> CombinedExit[OR with MA_Crossover reverse]
    MA_Crossover --> CombinedExit
    CombinedEntry --> Entries[Entries]
    CombinedExit --> Exits[Exits]
    Entries --> Portfolio[vbt.Portfolio.from_signals()]
    Exits --> Portfolio
    Portfolio --> End[End]
```

This example demonstrates how to handle multiple indicators and combine their outputs into a single set of trading signals, showcasing `vectorbt`'s flexibility in strategy construction. It also covers setting up initial cash, fees, and slippage for both `backtrader` and `vectorbt` to ensure a fair comparison.

Sources: [examples/PortingBTStrategy.ipynb:60-82](), [examples/PortingBTStrategy.ipynb:129-137]()

## Advanced Analysis and Visualization

The examples demonstrate vectorbt's visualization capabilities for strategy analysis and parameter optimization results.

### Multi-Dimensional Performance Analysis

```mermaid
flowchart TD
    subgraph "Analysis Types"
        Heatmap["2D Heatmap Analysis"]
        Cube["3D Performance Cube"]
        Comparison["Strategy Comparison"]
        Timeline["Time Series Analysis"]
    end
    
    subgraph "Visualization Methods"
        Heatmap --> Plot2D["portfolio.stats().vbt.heatmap()"]
        Cube --> Plot3D["portfolio.stats().vbt.volume()"]
        Comparison --> PlotComp["portfolio.plot()"]
        Timeline --> PlotTime["portfolio.cumulative_returns().vbt.plot()"]
    end
    
    subgraph "Interactive Features"
        Plot2D --> Interactive["Interactive Plotly"]
        Plot3D --> Interactive
        PlotComp --> Interactive
        PlotTime --> Interactive
    end
```

The visualization system leverages Plotly for interactive charts enabling detailed exploration of strategy performance across parameter spaces and time periods.

Sources: [examples/BitcoinDMAC.ipynb:1000-1200](), [examples/StopSignals.ipynb:300-400]()

### Comparative Strategy Analysis

The examples include systematic comparison with baseline strategies:

| Strategy Type | Implementation | Purpose |
|---------------|----------------|---------|
| DMAC Strategy | Signal-based crossover | Primary strategy |
| Buy-and-Hold | Single buy signal | Passive benchmark |
| Random Strategy | `vbt.RAND.generate()` | Random baseline |

```mermaid
flowchart LR
    subgraph "Strategy Generation"
        DMAC["DMAC Strategy"] --> Results["Performance Results"]
        BuyHold["Buy & Hold"] --> Results
        Random["Random Strategy"] --> Results
    end
    
    subgraph "Comparison Metrics"
        Results --> Returns["Total Returns"]
        Results --> Sharpe["Sharpe Ratio"]
        Results --> MaxDD["Max Drawdown"]
        Results --> WinRate["Win Rate"]
    end
    
    subgraph "Statistical Analysis"
        Returns --> Significance["Statistical Significance"]
        Sharpe --> Significance
        MaxDD --> Significance
        WinRate --> Significance
    end
```

This comparative framework enables validation of strategy alpha by measuring performance against passive and random baselines across multiple metrics.

Sources: [examples/BitcoinDMAC.ipynb:600-800](), [examples/StopSignals.ipynb:250-300]()

---

# Page: Interactive Dashboards

# Interactive Dashboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/candlestick-patterns/Dockerfile](apps/candlestick-patterns/Dockerfile)
- [apps/candlestick-patterns/README.md](apps/candlestick-patterns/README.md)
- [apps/candlestick-patterns/app.py](apps/candlestick-patterns/app.py)
- [apps/candlestick-patterns/assets/favicon.ico](apps/candlestick-patterns/assets/favicon.ico)
- [apps/candlestick-patterns/assets/screenshot.png](apps/candlestick-patterns/assets/screenshot.png)
- [apps/candlestick-patterns/assets/style.css](apps/candlestick-patterns/assets/style.css)
- [apps/candlestick-patterns/assets/teaser.png](apps/candlestick-patterns/assets/teaser.png)
- [apps/candlestick-patterns/requirements.txt](apps/candlestick-patterns/requirements.txt)

</details>



This page documents the `candlestick-patterns` Dash application located at `apps/candlestick-patterns/`. It is a self-contained web application that demonstrates integrating vectorbt's backtesting engine with an interactive UI. The app lets users fetch OHLCV data from Yahoo Finance, detect candlestick patterns via TA-Lib, backtest those signals with `Portfolio.from_signals()`, and visualize the results.

For Portfolio simulation details, see page 5.1. For TA-Lib indicator integration, see page 3.3.

## Application Architecture

The interactive dashboard system follows a modular architecture built on Dash, integrating vectorbt's backtesting engine with web-based visualization and user interaction capabilities.

### High-Level System Design

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI["Dash UI Components"]
        DCC["dcc.Graph, dcc.Dropdown"]
        DBC["dash_bootstrap_components"]
        DT["dash_table.DataTable"]
    end
    
    subgraph "Application Layer"
        APP["dash.Dash app instance"]
        CB["@app.callback decorators"]
        CACHE["Flask-Caching system"]
    end
    
    subgraph "Processing Layer"
        VBT["vectorbt.Portfolio"]
        TALIB["talib pattern functions"]
        YF["yfinance data fetching"]
    end
    
    subgraph "Visualization Layer"
        PLT["plotly.graph_objects"]
        OHLC["OHLC/Candlestick charts"]
        PERF["Performance metrics plots"]
    end
    
    UI --> APP
    DCC --> APP
    DBC --> APP
    DT --> APP
    
    APP --> CB
    CB --> CACHE
    CB --> VBT
    CB --> TALIB
    CB --> YF
    
    VBT --> PLT
    TALIB --> PLT
    YF --> PLT
    
    PLT --> OHLC
    PLT --> PERF
```

Sources: [apps/candlestick-patterns/app.py:1-78]()

### Component Integration Network

```mermaid
graph TD
    subgraph "Core Application"
        app["dash.Dash(__name__)"]
        cache["Flask-Caching.Cache"]
        layout["app.layout"]
    end
    
    subgraph "Callback Functions"
        data_cb["update_data_callback"]
        ohlcv_cb["update_ohlcv_graph_callback"]
        portfolio_cb["update_portfolio_graph_callback"]
        stats_cb["update_stats_table_callback"]
    end
    
    subgraph "Data Processing"
        yfinance["yf.download()"]
        talib_patterns["talib.CDLHAMMER, CDLRSI, etc"]
        Portfolio["vectorbt.Portfolio.from_signals()"]
    end
    
    subgraph "UI Components"
        symbol_input["symbol_input"]
        pattern_dropdown["entry_pattern_dropdown"]
        ohlcv_graph["ohlcv_graph"]
        portfolio_graph["portfolio_graph"] 
        stats_table["stats_table"]
    end
    
    app --> cache
    app --> layout
    layout --> symbol_input
    layout --> pattern_dropdown
    layout --> ohlcv_graph
    layout --> portfolio_graph
    layout --> stats_table
    
    symbol_input --> data_cb
    pattern_dropdown --> data_cb
    data_cb --> yfinance
    data_cb --> talib_patterns
    data_cb --> Portfolio
    
    data_cb --> ohlcv_cb
    data_cb --> portfolio_cb
    data_cb --> stats_cb
    
    ohlcv_cb --> ohlcv_graph
    portfolio_cb --> portfolio_graph
    stats_cb --> stats_table
```

Sources: [apps/candlestick-patterns/app.py:60-78](), [apps/candlestick-patterns/app.py:187-224]()

## Data Flow Pipeline

The application processes financial data through a multi-stage pipeline from raw market data to interactive visualizations and performance analytics.

### End-to-End Data Processing Flow

```mermaid
flowchart LR
    subgraph "Data Acquisition"
        YF_INPUT["symbol_input: 'BTC-USD'"]
        YF_API["yf.download()"]
        OHLCV["OHLCV DataFrame"]
    end
    
    subgraph "Pattern Detection"
        TALIB_FUNCS["talib.CDLHAMMER()<br/>talib.CDLRSI()<br/>etc."]
        PATTERN_SIGNALS["Boolean signal arrays"]
        CUSTOM_DATES["custom_entry_dropdown<br/>custom_exit_dropdown"]
    end
    
    subgraph "Strategy Construction"
        ENTRY_SIGNALS["Combined entry signals"]
        EXIT_SIGNALS["Combined exit signals"]
        PORTFOLIO_ARGS["Portfolio.from_signals() args"]
    end
    
    subgraph "Backtesting Engine"
        VBT_PORTFOLIO["vectorbt.Portfolio"]
        TRADES["portfolio.trades"]
        ORDERS["portfolio.orders"]
        STATS["portfolio.stats()"]
    end
    
    subgraph "Visualization Output"
        OHLC_PLOT["go.Ohlc() charts"]
        SIGNAL_MARKERS["Signal scatter plots"] 
        PERF_SUBPLOTS["Portfolio subplots"]
        STATS_TABLE["Performance metrics table"]
    end
    
    YF_INPUT --> YF_API
    YF_API --> OHLCV
    OHLCV --> TALIB_FUNCS
    TALIB_FUNCS --> PATTERN_SIGNALS
    CUSTOM_DATES --> PATTERN_SIGNALS
    
    PATTERN_SIGNALS --> ENTRY_SIGNALS
    PATTERN_SIGNALS --> EXIT_SIGNALS
    ENTRY_SIGNALS --> PORTFOLIO_ARGS
    EXIT_SIGNALS --> PORTFOLIO_ARGS
    OHLCV --> PORTFOLIO_ARGS
    
    PORTFOLIO_ARGS --> VBT_PORTFOLIO
    VBT_PORTFOLIO --> TRADES
    VBT_PORTFOLIO --> ORDERS  
    VBT_PORTFOLIO --> STATS
    
    OHLCV --> OHLC_PLOT
    PATTERN_SIGNALS --> SIGNAL_MARKERS
    VBT_PORTFOLIO --> PERF_SUBPLOTS
    STATS --> STATS_TABLE
```

Sources: [apps/candlestick-patterns/app.py:9-35](), [apps/candlestick-patterns/app.py:81-87]()

## UI Components and Layout

The dashboard uses a responsive layout built with `dash_bootstrap_components` (`dbc.themes.BOOTSTRAP`). The two-column grid splits visualization from controls.

### Main Layout Structure

The `app.layout` defines a two-column `dbc.Row` wrapping all content:

| Column | Bootstrap Width | Contents |
|--------|----------------|----------|
| Left | `lg=8` | `ohlcv_graph`, `portfolio_graph`, `stats_table`, `metric_graph` |
| Right | `lg=4` | Settings collapsible sections (Data, Entry patterns, Exit patterns, Candle settings, Custom pattern, Simulation, Stats) |

**Key component IDs and their roles:**

| Component ID | Type | Role |
|---|---|---|
| `ohlcv_graph` | `dcc.Graph` | OHLCV candlestick/OHLC chart with signal markers |
| `portfolio_graph` | `dcc.Graph` | Portfolio backtesting subplots; options populated from `Portfolio.subplots` |
| `stats_table` | `dash_table.DataTable` | Columns: `Metric`, `Buy & Hold`, `Random (Median)`, `Strategy`, `Z-Score` |
| `metric_graph` | `dcc.Graph` | Per-metric distribution visualization |
| `entry_pattern_dropdown` | `dcc.Dropdown` | Multi-select; options from `talib.get_function_groups()["Pattern Recognition"]` |
| `exit_pattern_dropdown` | `dcc.Dropdown` | Same pattern list; hidden when "same as entry" is checked |
| `candle_settings_table` | `dash_table.DataTable` | Editable TA-Lib candle attribute parameters (`BodyLong`, `BodyDoji`, `ShadowLong`, etc.) |
| `subplot_dropdown` | `dcc.Dropdown` | Multi-select; options from `Portfolio.subplots.items()` |
| `plot_type_dropdown` | `dcc.Dropdown` | `"OHLC"` or `"Candlestick"` |

The subplot dropdown is populated directly from `Portfolio.subplots`, meaning any subplot defined on the `Portfolio` class is automatically available in the UI.

Sources: [apps/candlestick-patterns/app.py:187-224](), [apps/candlestick-patterns/app.py:263-270]()

### Interactive Controls System

```mermaid
graph TD
    subgraph "Data Controls"
        symbol_input["symbol_input: text input"]
        period_dropdown["period_dropdown: '1y', '2y', etc"]
        interval_dropdown["interval_dropdown: '1d', '1h', etc"]
        date_slider["date_slider: RangeSlider"]
    end
    
    subgraph "Pattern Controls"
        entry_patterns["entry_pattern_dropdown: multi-select"]
        exit_patterns["exit_pattern_dropdown: multi-select"] 
        candle_settings["candle_settings_table: editable"]
        custom_dates["custom_entry/exit_dropdown"]
    end
    
    subgraph "Simulation Controls"
        fees_input["fees_input: numeric"]
        direction_dropdown["direction_dropdown: Long/Short"]
        conflict_dropdown["conflict_mode_dropdown"]
        sim_checklist["sim_checklist: accumulate options"]
    end
    
    subgraph "Callback Triggers"
        main_callback["@app.callback with 20+ inputs"]
        reset_callback["reset_button callback"]
        pattern_buttons["entry/exit all/random/clear buttons"]
    end
    
    symbol_input --> main_callback
    period_dropdown --> main_callback
    interval_dropdown --> main_callback
    date_slider --> main_callback
    
    entry_patterns --> main_callback
    exit_patterns --> main_callback
    candle_settings --> main_callback
    custom_dates --> main_callback
    
    fees_input --> main_callback
    direction_dropdown --> main_callback
    conflict_dropdown --> main_callback
    sim_checklist --> main_callback
    
    reset_callback --> symbol_input
    pattern_buttons --> entry_patterns
    pattern_buttons --> exit_patterns
```

Sources: [apps/candlestick-patterns/app.py:225-284]()

## Backend Processing and Caching

The application implements a sophisticated caching system and backend processing pipeline to handle computationally expensive operations efficiently.

### Caching Architecture

The application uses `Flask-Caching` attached to the Flask server underlying the Dash app (`app.server`). Caching is controlled by the `USE_CACHING` environment variable (default `True`).

The `CACHE_CONFIG` dictionary at [apps/candlestick-patterns/app.py:71-76]() sets:

| Key | Value |
|-----|-------|
| `CACHE_TYPE` | `"filesystem"` when `USE_CACHING=True`, else `"null"` |
| `CACHE_DIR` | `"data"` (excluded from VCS via `.gitignore`) |
| `CACHE_DEFAULT_TIMEOUT` | `0` (never expires) |
| `CACHE_THRESHOLD` | `50` (max cached items) |

The `Cache` instance is initialized with `cache.init_app(app.server, config=CACHE_CONFIG)`. Callback functions that perform expensive operations (data download, pattern detection, portfolio simulation) are decorated with `@cache.memoize()` to avoid recomputation on identical inputs.

Sources: [apps/candlestick-patterns/app.py:31-37](), [apps/candlestick-patterns/app.py:71-78]()

### Pattern Recognition Integration

The application integrates TA-Lib's pattern recognition functions with vectorbt's signal processing:

```mermaid
graph LR
    subgraph "TA-Lib Integration"
        PATTERNS["talib.get_function_groups()['Pattern Recognition']"]
        CANDLE_SETTINGS["_ta_set_candle_settings()"]
        PATTERN_FUNCS["CDLHAMMER, CDLRSI, etc."]
    end
    
    subgraph "Signal Processing" 
        ENTRY_ARRAY["Entry signal boolean array"]
        EXIT_ARRAY["Exit signal boolean array"]
        COMBINED["Combined signal logic"]
    end
    
    subgraph "Portfolio Integration"
        FROM_SIGNALS["Portfolio.from_signals()"]
        DIRECTION["Direction.Long/Short"]
        CONFLICT_MODE["DirectionConflictMode"]
    end
    
    PATTERNS --> PATTERN_FUNCS
    CANDLE_SETTINGS --> PATTERN_FUNCS
    PATTERN_FUNCS --> ENTRY_ARRAY
    PATTERN_FUNCS --> EXIT_ARRAY
    
    ENTRY_ARRAY --> COMBINED
    EXIT_ARRAY --> COMBINED
    COMBINED --> FROM_SIGNALS
    
    DIRECTION --> FROM_SIGNALS
    CONFLICT_MODE --> FROM_SIGNALS
```

The candle settings table exposes these TA-Lib parameters, editable per-row in the UI:

| SettingType | RangeType | AvgPeriod | Factor |
|---|---|---|---|
| `BodyLong` | `RealBody` | 10 | 1.0 |
| `BodyVeryLong` | `RealBody` | 10 | 3.0 |
| `BodyDoji` | `HighLow` | 10 | 0.1 |
| `ShadowVeryShort` | `HighLow` | 10 | 0.1 |
| `Near` | `HighLow` | 5 | 0.2 |

When the user edits these values, the app calls `_ta_set_candle_settings()` from `talib._ta_lib` before running pattern detection, allowing custom sensitivity tuning.

Sources: [apps/candlestick-patterns/app.py:26-35](), [apps/candlestick-patterns/app.py:80-87](), [apps/candlestick-patterns/app.py:131-162]()

## Deployment and Environment Setup

The application supports multiple deployment methods with containerized and local development options.

### Docker Deployment

The provided `Dockerfile` creates a complete environment with TA-Lib compilation:

**Key deployment components:**
- **Base Image**: `python:3.11-slim` [apps/candlestick-patterns/Dockerfile:1]()
- **TA-Lib Compilation**: `apt-get -y install gcc curl make` [apps/candlestick-patterns/Dockerfile:2]()
- **Environment Variables**: `HOST`, `PORT`, `DEBUG`, `USE_CACHING` [apps/candlestick-patterns/app.py:31-58]()
- **Default Configuration**: Runs on port 8050 with caching enabled [apps/candlestick-patterns/app.py:43-47]()

To build and run the Docker image:
```bash
docker build -t candlestick-patterns .
docker run -p 8050:8050 -e HOST='0.0.0.0' candlestick-patterns
```
Sources: [apps/candlestick-patterns/Dockerfile:1-15](), [apps/candlestick-patterns/README.md:51-57]()

### Local Development with `uv`

The application can be run locally using `uv`, a fast Python package installer and resolver.

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/polakowo/vectorbt.git
    cd vectorbt/apps/candlestick-patterns
    ```
2.  **Create a virtual environment and install dependencies**:
    ```bash
    uv venv
    uv pip install -r requirements.txt
    ```
3.  **Run the application**:
    ```bash
    uv run python app.py
    ```
    The application will be accessible at `http://127.0.0.1:8050/`.

Sources: [apps/candlestick-patterns/README.md:16-40]()

### Dependency Management

The application requires specific versions of key libraries, listed in `requirements.txt`:

| Library | Purpose | Version Requirement |
|---------|---------|-------------------|
| `vectorbt` | Backtesting engine | `>=0.21.0` |
| `dash` | Web framework | `>=3.0` |
| `TA-Lib` | Technical analysis | `>=0.4.21` |
| `yfinance` | Market data | `>=1.1.0` |
| `Flask-Caching` | Caching | `>=2.0` |
| `numpy` | Numerical computing | `>=1.21.0` |
| `pandas` | Data manipulation | `>=1.3.0` |
| `dash-bootstrap-components` | UI components | `>=2.0.0` |
| `ipywidgets` | Interactive controls (indirect) | `>=7.6.3` |
| `matplotlib` | Plotting (indirect) | `>=3.4.2` |

Sources: [apps/candlestick-patterns/requirements.txt:1-10]()

### Application Configuration

The application supports runtime configuration through environment variables and default settings defined in `app.py`:

**Configuration categories:**
- **Environment Variables**: `USE_CACHING`, `HOST`, `PORT`, `DEBUG`, `GITHUB_LINK` [apps/candlestick-patterns/app.py:31-58]()
- **Data Settings**: `default_symbol`, `default_period`, `default_interval`, `default_date_range`, `default_yf_options` [apps/candlestick-patterns/app.py:103-111]()
- **UI Defaults**: `plot_types`, `default_plot_type`, `default_layout`, `default_subplots` [apps/candlestick-patterns/app.py:87-99](), [apps/candlestick-patterns/app.py:170-180]()
- **Pattern Defaults**: `patterns`, `default_entry_patterns`, `default_exit_patterns`, `default_candle_settings` [apps/candlestick-patterns/app.py:83](), [apps/candlestick-patterns/app.py:116-130]()
- **Simulation Defaults**: `directions`, `conflict_modes`, `default_fees`, `default_fixed_fees`, `default_slippage`, `default_direction`, `default_conflict_mode`, `default_sim_options`, `default_n_random_strat`, `default_stats_options` [apps/candlestick-patterns/app.py:85-86](), [apps/candlestick-patterns/app.py:108-110](), [apps/candlestick-patterns/app.py:165-169]()

Sources: [apps/candlestick-patterns/app.py:31-180]()

---

# Page: Automation and Notifications

# Automation and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [docs/docs/context7.json](docs/docs/context7.json)
- [examples/TelegramSignals.ipynb](examples/TelegramSignals.ipynb)
- [vectorbt/messaging/__init__.py](vectorbt/messaging/__init__.py)
- [vectorbt/messaging/telegram.py](vectorbt/messaging/telegram.py)

</details>



## Purpose and Scope

This document explains how to automate trading strategies and integrate notifications into vectorbt workflows. It covers the `DataUpdater` class for scheduling periodic data updates, the `ScheduleManager` for general task scheduling, and the `TelegramBot` for sending alerts and building interactive bots.

For details on the underlying data update mechanism and how `Data.update_symbol` works, see [Data Updating and Scheduling](#2.2). This page focuses on practical automation patterns and notification integration in real-world applications.

## System Architecture

The automation and notifications system in vectorbt consists of three primary components that work together to enable hands-free strategy monitoring and alerting.

**Diagram: Automation and Notifications Architecture**

```mermaid
graph TB
    subgraph "Data Sources"
        DataClass["Data subclasses<br/>YFData, BinanceData, etc."]
    end
    
    subgraph "Automation Layer"
        DataUpdater["DataUpdater<br/>vectorbt.data.updater.DataUpdater"]
        ScheduleManager["ScheduleManager<br/>vectorbt.utils.schedule_.ScheduleManager"]
        UpdateMethod["update()<br/>Refreshes data"]
        UpdateEvery["update_every()<br/>Schedules updates"]
    end
    
    subgraph "Notification Layer"
        TelegramBot["TelegramBot<br/>vectorbt.messaging.telegram.TelegramBot"]
        SendMessage["send_message()<br/>send_message_to_all()"]
        CustomHandlers["CommandHandler<br/>Custom callbacks"]
    end
    
    subgraph "User Code"
        CustomUpdater["Custom DataUpdater<br/>Override update()"]
        CustomBot["Custom TelegramBot<br/>Custom handlers"]
        Strategy["Strategy Logic<br/>Indicators, signals"]
    end
    
    DataClass --> DataUpdater
    DataUpdater --> UpdateMethod
    DataUpdater --> UpdateEvery
    UpdateEvery --> ScheduleManager
    
    CustomUpdater -.inherits.-> DataUpdater
    CustomBot -.inherits.-> TelegramBot
    
    CustomUpdater --> Strategy
    Strategy --> TelegramBot
    TelegramBot --> SendMessage
    TelegramBot --> CustomHandlers
    
    style DataUpdater fill:#e1f5ff
    style ScheduleManager fill:#ffe1e1
    style TelegramBot fill:#e1ffe1
```

**Sources:** [examples/TelegramSignals.ipynb:1-357]()

The system separates concerns into three layers:
1. **Data Sources** provide the raw market data through `Data` subclasses
2. **Automation Layer** handles scheduled updates via `DataUpdater` and `ScheduleManager`
3. **Notification Layer** sends alerts through `TelegramBot` with customizable handlers

## DataUpdater for Automated Updates

The `DataUpdater` class wraps a `Data` instance and provides methods to schedule periodic updates. It maintains a reference to the data and refreshes it by calling `Data.update()` at specified intervals.

### Basic Usage

**Diagram: DataUpdater Update Flow**

```mermaid
sequenceDiagram
    participant User
    participant DataUpdater
    participant ScheduleManager
    participant Data
    
    User->>DataUpdater: __init__(data)
    User->>DataUpdater: update_every(60, 'seconds')
    DataUpdater->>ScheduleManager: every(60, 'seconds').do(update)
    
    loop Every 60 seconds
        ScheduleManager->>DataUpdater: update()
        DataUpdater->>Data: data.update()
        Data-->>DataUpdater: new_data
        DataUpdater->>DataUpdater: self._data = new_data
        DataUpdater->>DataUpdater: update_config(data=new_data)
    end
```

| Component | Responsibility |
|-----------|---------------|
| `DataUpdater.__init__` | Stores `Data` instance and creates `ScheduleManager` |
| `DataUpdater.update` | Calls `data.update()` and stores new data instance |
| `DataUpdater.update_every` | Schedules `update()` at intervals using `ScheduleManager` |
| `ScheduleManager` | Executes scheduled jobs in foreground or background |

### Implementation Details

The `DataUpdater` class is defined in [vectorbt/data/updater.py:16-154](). Key methods:

- **`__init__(data, schedule_manager, **kwargs)`** - Initializes with a `Data` instance. Creates a new `ScheduleManager` if not provided.
- **`update(**kwargs)`** - Updates the data by calling `self.data.update(**kwargs)`. Stores the new `Data` instance and logs the update. Override this method to add custom pre/post-processing logic.
- **`update_every(*args, to, tags, in_background, start_kwargs, **kwargs)`** - Schedules `update()` at specified intervals. The `*args` follow the `schedule` library syntax (e.g., `5, 'seconds'` or `1, 'minute'`). Set `in_background=True` to run as an asyncio task.

The `update()` method can raise `CancelledError` to stop the schedule loop, as shown in [vectorbt/data/updater.py:131]().

### Custom DataUpdater Example

Users typically subclass `DataUpdater` to add strategy logic that runs after each update:

```python
class MyDataUpdater(vbt.DataUpdater):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.update_count = 0
    
    def update(self, count_limit=None):
        prev_index_len = len(self.data.wrapper.index)
        super().update()
        new_index_len = len(self.data.wrapper.index)
        print(f"Data updated with {new_index_len - prev_index_len} data points")
        self.update_count += 1
        if count_limit is not None and self.update_count >= count_limit:
            raise vbt.CancelledError
```

This pattern is demonstrated in [docs/docs/getting-started/features.md:108-121]() and [vectorbt/data/updater.py:25-51]().

**Sources:** [vectorbt/data/updater.py:16-154](), [docs/docs/getting-started/features.md:105-122]()

## ScheduleManager for Custom Tasks

While `DataUpdater` is specialized for data updates, the `ScheduleManager` class provides a general-purpose scheduling interface for any Python function. It wraps the `schedule` library with additional features for background execution and task management.

**Diagram: ScheduleManager Task Execution**

```mermaid
graph LR
    subgraph "Schedule Definition"
        Every["scheduler.every(10, 'seconds')"]
        Do["do(job_func)"]
        Every --> Do
    end
    
    subgraph "Execution Modes"
        Start["start()<br/>Blocking foreground"]
        StartBg["start_in_background()<br/>Asyncio task"]
    end
    
    subgraph "Job Function"
        JobFunc["job_func()<br/>User-defined task"]
        Logic["Custom logic<br/>API calls, analysis, etc."]
        JobFunc --> Logic
    end
    
    Do --> Start
    Do --> StartBg
    Start --> JobFunc
    StartBg --> JobFunc
    
    JobFunc -.repeats.-> JobFunc
    
    style Start fill:#e1f5ff
    style StartBg fill:#ffe1e1
```

**Sources:** [docs/docs/getting-started/features.md:488-508]()

### Usage Pattern

The basic pattern for scheduling a custom function:

1. Create a `ScheduleManager` instance
2. Define a job function (any Python callable)
3. Schedule the job with `every(interval, unit).do(job_func)`
4. Start the scheduler in foreground or background mode

Example from [docs/docs/getting-started/features.md:488-508]():

```python
from vectorbt.utils.datetime_ import datetime_to_ms, to_tzaware_datetime, get_utc_tz
from IPython.display import SVG, display, clear_output

exchange = ccxt.binance()

def job_func():
    since = datetime_to_ms(to_tzaware_datetime('10 seconds ago UTC', tz=get_utc_tz()))
    trades = exchange.fetch_trades('BTC/USDT', since)
    price = pd.Series({t['datetime']: t['price'] for t in trades})
    svg = price.vbt.plot().to_image(format="svg")
    clear_output()
    display(SVG(svg))

scheduler = vbt.ScheduleManager()
scheduler.every(10, 'seconds').do(job_func)
scheduler.start()
```

This example fetches recent Bitcoin trades every 10 seconds and displays an updated chart.

### Advanced Features

| Method | Description |
|--------|-------------|
| `every(*args, to, tags)` | Schedule with interval (e.g., `5, 'seconds'`) and optional end time/tags |
| `start(**kwargs)` | Start scheduler in blocking mode (foreground) |
| `start_in_background(**kwargs)` | Start as asyncio task (non-blocking) |
| `stop()` | Stop the scheduler and cancel all scheduled jobs |
| `clear(tags)` | Clear jobs by tag |

The scheduler supports tagging jobs for selective cancellation and can schedule jobs to run until a specific time with the `to` parameter.

**Sources:** [docs/docs/getting-started/features.md:486-508](), [vectorbt/data/updater.py:108-154]()

## Telegram Notifications

The `TelegramBot` class enables sending notifications and building interactive bots using the Telegram Bot API. It wraps the `python-telegram-bot` library and provides methods for sending messages, handling commands, and managing chat sessions.

### Basic Configuration

Before using the bot, configure your Telegram token in settings:

```python
vbt.settings.messaging['telegram']['token'] = "YOUR_TOKEN"
```

The token is obtained by creating a bot through Telegram's BotFather.
The `TelegramBot` class is imported from `vectorbt.messaging.telegram` [vectorbt/messaging/__init__.py:16]().

### Bot Initialization and Lifecycle

**Diagram: TelegramBot Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Initialized: __init__(token)
    Initialized --> Running: start()
    Running --> MessageHandling: User sends /command
    MessageHandling --> Running: send_message()
    Running --> Stopped: stop()
    Stopped --> [*]
    
    note right of Initialized
        Loads chat IDs
        Registers handlers
    end note
    
    note right of MessageHandling
        custom_handlers
        /help, /start, /stop
    end note
```

**Sources:** [vectorbt/messaging/telegram.py:121-180](), [examples/TelegramSignals.ipynb:170-219]()

The `TelegramBot` class [vectorbt/messaging/telegram.py:121-126]() is a `Configured` class [vectorbt/messaging/telegram.py:135]() that initializes an `ApplicationBuilder` from `python-telegram-bot` [vectorbt/messaging/telegram.py:140](). It handles token, persistence, and defaults configuration [vectorbt/messaging/telegram.py:142-157](). It registers default handlers for `/start` and `/help` commands, and allows for custom handlers [vectorbt/messaging/telegram.py:176-180]().

### Custom Bot Implementation

Users subclass `TelegramBot` to add custom command handlers and implement bot-specific logic:

```python
from telegram.ext import CommandHandler

class MyTelegramBot(vbt.TelegramBot):
    def __init__(self, data, *args, **kwargs):
        super().__init__(data=data, *args, **kwargs)
        self.data = data
        self.update_ts = data.wrapper.index[-1]
    
    @property
    def custom_handlers(self):
        return (CommandHandler('info', self.info_callback),)
    
    def info_callback(self, update, context):
        chat_id = update.effective_chat.id
        if len(context.args) != 1:
            self.send_message(chat_id, "Please provide one symbol.")
            return
        symbol = context.args[0]
        # ... compute and send info
```

This pattern is demonstrated in [examples/TelegramSignals.ipynb:170-219](). The `self_decorator` [vectorbt/messaging/telegram.py:113-119]() is used to pass the bot instance to the command function.

### Core Bot Methods

| Method | Purpose |
|--------|---------|
| `start(in_background)` | Start the bot, optionally as background task |
| `stop()` | Stop the bot and clean up resources |
| `send_message(chat_id, text)` | Send text message to specific chat |
| `send_message_to_all(text)` | Broadcast message to all registered chats |
| `send_photo(chat_id, photo)` | Send image to chat |
| `send_giphy_to_all(query)` | Send random GIF matching query |

The bot maintains a list of chat IDs that have interacted with it, enabling broadcast functionality via `send_message_to_all()`. The `send_action` decorator [vectorbt/messaging/telegram.py:97-111]() can be used to send a chat action (e.g., "typing") while processing a command.

### Giphy Integration

The bot includes Giphy integration for sending animated GIFs. Configure the API key:

```python
vbt.settings.messaging['giphy']['api_key'] = "YOUR_API_KEY"
```

Then use `send_giphy_to_all(query)` to send a random GIF matching the search term, as shown in [examples/TelegramSignals.ipynb:277-280](). The `text_to_giphy_url` utility [vectorbt/messaging/telegram.py:22]() is used to fetch GIF URLs.

**Sources:** [vectorbt/messaging/telegram.py:121-794](), [examples/TelegramSignals.ipynb:170-280](), [docs/docs/getting-started/features.md:458-484]()

## Complete Example: Bollinger Band Alerts

The Telegram signals example in [examples/TelegramSignals.ipynb]() demonstrates a complete automation system that:
1. Downloads cryptocurrency price data
2. Updates data every minute
3. Computes Bollinger Bands indicators
4. Detects band crossings
5. Sends Telegram alerts with price information
6. Sends GIFs on extreme moves
7. Responds to user commands

### System Components

**Diagram: Bollinger Band Alert System**

```mermaid
graph TB
    subgraph "Data Layer"
        CCXTData["vbt.CCXTData.download<br/>BTC/USDT, ETH/USDT, ADA/USDT"]
        DataWrapper["Data instance<br/>OHLCV DataFrames"]
    end
    
    subgraph "Strategy Layer"
        GetBBands["get_bbands(data)<br/>vbt.IndicatorFactory.from_talib('BBANDS')"]
        GetInfo["get_info(bbands)<br/>Extract signals & metrics"]
        Signals["Signal Detection<br/>crossed_above/below upper/lower"]
    end
    
    subgraph "Automation"
        MyDataUpdater["MyDataUpdater<br/>Custom update() logic"]
        UpdateEvery["update_every(60, 'seconds')<br/>Periodic updates"]
    end
    
    subgraph "Notification"
        MyTelegramBot["MyTelegramBot<br/>Custom handlers"]
        SendAlerts["send_message_to_all()<br/>Band crossing alerts"]
        SendGIF["send_giphy_to_all()<br/>On extreme moves"]
        InfoCommand["/info [symbol]<br/>User query handler"]
    end
    
    CCXTData --> DataWrapper
    DataWrapper --> MyDataUpdater
    MyDataUpdater --> UpdateEvery
    MyDataUpdater --> GetBBands
    GetBBands --> GetInfo
    GetInfo --> Signals
    Signals --> SendAlerts
    Signals --> SendGIF
    
    MyTelegramBot --> InfoCommand
    InfoCommand --> GetBBands
    SendAlerts --> MyTelegramBot
    SendGIF --> MyTelegramBot
    
    style MyDataUpdater fill:#e1f5ff
    style MyTelegramBot fill:#e1ffe1
```

**Sources:** [examples/TelegramSignals.ipynb:1-357]()

### Implementation Walkthrough

#### 1. Initial Data Download

The system starts by downloading recent price data from CCXT:

```python
SYMBOLS = ['BTC/USDT', 'ETH/USDT', 'ADA/USDT']
START = '1 hour ago UTC'
TIMEFRAME = '1m'

data = vbt.CCXTData.download(SYMBOLS, start=START, timeframe=TIMEFRAME)
```

From [examples/TelegramSignals.ipynb:44-120]().

#### 2. Indicator and Signal Functions

Helper functions compute Bollinger Bands and extract signal information:

```python
def get_bbands(data):
    return vbt.IndicatorFactory.from_talib('BBANDS').run(
        data.get('Close'), **IND_PARAMS, hide_params=list(IND_PARAMS.keys()))

def get_info(bbands):
    info = dict()
    info['last_price'] = bbands.close.iloc[-1]
    info['last_change'] = (bbands.close.iloc[-1] - bbands.close.iloc[-2]) / bbands.close.iloc[-1]
    info['last_crossed_above_upper'] = bbands.close_crossed_above(bbands.upperband).iloc[-1]
    info['last_crossed_below_upper'] = bbands.close_crossed_below(bbands.upperband).iloc[-1]
    # ... more signals
    return info
```

These functions are defined in [examples/TelegramSignals.ipynb:128-162]().

#### 3. Custom Telegram Bot

The bot extends `TelegramBot` with a custom `/info` command handler:

```python
class MyTelegramBot(vbt.TelegramBot):
    def __init__(self, data, *args, **kwargs):
        super().__init__(data=data, *args, **kwargs)
        self.data = data
        self.update_ts = data.wrapper.index[-1]
    
    @property
    def custom_handlers(self):
        return (CommandHandler('info', self.info_callback),)
    
    def info_callback(self, update, context):
        chat_id = update.effective_chat.id
        if len(context.args) != 1:
            self.send_message(chat_id, "Please provide one symbol.")
            return
        symbol = context.args[0]
        # ... compute and send info
```

From [examples/TelegramSignals.ipynb:170-219]().

#### 4. Custom Data Updater

The updater computes signals after each update and sends appropriate notifications:

```python
class MyDataUpdater(vbt.DataUpdater):
    def __init__(self, data, telegram_bot, **kwargs):
        super().__init__(data, telegram_bot=telegram_bot, **kwargs)
        self.telegram_bot = telegram_bot
    
    def update(self):
        super().update()
        self.telegram_bot.data = self.data
        
        bbands = get_bbands(self.data)
        info = get_info(bbands)
        
        messages = []
        if info['last_crossed_above_upper'].any():
            messages.append(format_signals_info('⬆️', info['last_crossed_above_upper'], info))
        # ... check other signals
        
        if len(messages) > 0:
            self.telegram_bot.send_message_to_all(message)
        if (info['last_crossed_above_upper'] & info['last_change_pos']).any():
            self.telegram_bot.send_giphy_to_all("launch")
```

From [examples/TelegramSignals.ipynb:248-281]().

#### 5. Starting the System

Finally, start both the bot and the updater:

```python
telegram_bot = MyTelegramBot(data)
telegram_bot.start(in_background=True)

data_updater = MyDataUpdater(data, telegram_bot)
data_updater.update_every(UPDATE_EVERY)  # 60 seconds
```

From [examples/TelegramSignals.ipynb:238-306]().

### Alert Message Format

The system sends formatted alerts with signal types indicated by emoji:
- ⬆️ Price crossed above upper band
- ⤵️ Price retraced below upper band  
- ⬇️ Price crossed below lower band
- ⤴️ Price retraced above lower band

Each alert includes the symbol, price change percentage, current price, and bandwidth z-score.

When extreme price moves occur (>2 standard deviations), the bot also sends a themed GIF ("launch" for upside breakouts, "fall" for downside breakouts) using the Giphy integration.

**Sources:** [examples/TelegramSignals.ipynb:1-357]()

## Best Practices

### Error Handling

Always wrap update logic in try-except blocks to prevent crashes:

```python
def update(self):
    try:
        super().update()
        # Custom logic
    except Exception as e:
        logger.error(f"Update failed: {e}")
        self.telegram_bot.send_message_to_all(f"Error: {e}")
```

### Rate Limiting

Respect API rate limits by:
- Using appropriate update intervals (not too frequent)
- Enabling `enableRateLimit` in CCXT exchange config
- Adding delays between requests as shown in [vectorbt/data/custom.py:445-506]()

### Resource Management

Stop schedulers and bots properly when done:

```python
try:
    data_updater.update_every(60, 'seconds')
finally:
    scheduler.stop()
    telegram_bot.stop()
```

### Logging

Use Python's logging module to track system behavior, as demonstrated in [vectorbt/messaging/telegram.py:23]() and [examples/TelegramSignals.ipynb:27-29](). The `LogHandler` class [vectorbt/messaging/telegram.py:76-94]() in `TelegramBot` logs user updates.

**Sources:** [vectorbt/data/updater.py:6-154](), [vectorbt/data/custom.py:427-546](), [examples/TelegramSignals.ipynb:27-306](), [vectorbt/messaging/telegram.py:23](), [vectorbt/messaging/telegram.py:76-94]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/indicators/factory.py](vectorbt/indicators/factory.py)
- [vectorbt/portfolio/base.py](vectorbt/portfolio/base.py)

</details>



This document covers advanced techniques for extending and optimizing vectorbt. It provides an overview of the main extensibility points and performance optimization strategies available to users who need to go beyond the built-in functionality.

For basic usage of indicators, signals, and portfolio simulation, see [Indicators](#3), [Signals](#4), and [Portfolio Simulation](#5). This page focuses on customizing and extending these systems.

## Purpose and Scope

This page introduces the five primary areas of customization in vectorbt:

1.  **Custom Indicators**: Building technical indicators beyond the built-in set
2.  **Custom Signals**: Creating signal generators with custom logic
3.  **Custom Order Functions**: Implementing complex, state-dependent trading logic
4.  **Custom Records and Metrics**: Extending the analysis framework
5.  **Performance Optimization**: Strategies for maximizing computational efficiency

Each topic is covered in detail in the corresponding sub-page. This overview explains how these extensibility points fit into the overall architecture and when to use each approach.

## Extensibility Architecture Overview

vectorbt provides multiple levels of customization, each suited to different use cases. The following diagram maps the main extensibility points to their corresponding code entities:

### Extensibility Points and Code Entities

**Mapping user extension patterns to core framework classes and integration points**

```mermaid
graph TB
    subgraph "User-Defined Extensions"
        CustomInd["apply_func_nb / custom_func\nIndicatorFactory.from_apply_func\nIndicatorFactory.from_custom_func"]
        CustomSig["entry_choice_func / exit_choice_func\nSignalFactory.from_choice_func"]
        CustomOrder["order_func_nb\nPortfolio.from_order_func"]
        CustomRec["Custom record_dt\nCustom Records subclass\nStatsBuilderMixin.metrics"]
        PerfTech["run_unique / cache_func\nflex_2d / flex_select_auto_nb\n@cached_method / @cached_property"]
    end

    subgraph "Core Framework Classes"
        IndFactory["IndicatorFactory\n[vectorbt/indicators/factory.py]()"]
        SigFactory["SignalFactory\n[vectorbt/signals/factory.py]()"]
        SimEngine["simulate_nb\n[vectorbt/portfolio/nb.py]()"]
        RecordsBase["Records\n[vectorbt/records/base.py]()"]
        CacheSys["@cached_method / @cached_property\n[vectorbt/utils/decorators.py]()"]
    end

    subgraph "Internal Integration Points"
        RunPipeline["run_pipeline\nparam broadcasting + caching\n[vectorbt/indicators/factory.py]()"]
        OrderExec["execute_order_nb\n[vectorbt/portfolio/nb.py]()"]
        FieldConfig["field_config\n@attach_fields\n[vectorbt/records/decorators.py]()"]
        FlexSelect["flex_select_auto_nb\n[vectorbt/base/reshape_fns.py]()"]
    end

    CustomInd --> IndFactory
    IndFactory --> RunPipeline
    RunPipeline --> FlexSelect

    CustomSig --> SigFactory
    SigFactory --> RunPipeline

    CustomOrder --> SimEngine
    SimEngine --> OrderExec
    OrderExec --> FlexSelect

    CustomRec --> RecordsBase
    RecordsBase --> FieldConfig

    PerfTech --> CacheSys
    PerfTech --> FlexSelect
```

Sources: [vectorbt/indicators/factory.py:1-176](), [vectorbt/signals/factory.py](), [vectorbt/portfolio/nb.py](), [vectorbt/records/base.py](), [vectorbt/records/decorators.py](), [vectorbt/utils/decorators.py]()

### Extension Method Selection Guide

| Requirement | Extension Method | Key Classes/Functions |
|---|---|---|
| Custom technical indicator with parameters | Custom Indicator | `IndicatorFactory.from_apply_func`, `from_custom_func` |
| Shared expensive sub-computation across params | Indicator Caching | `cache_func` in `from_apply_func` |
| Signal generation with custom logic | Custom Signal | `SignalFactory.from_choice_func` + `entry_choice_func` |
| State-dependent, event-driven order placement | Custom Order Function | `Portfolio.from_order_func` + `order_func_nb` |
| Track intermediate simulation data | Custom Records | Custom `record_dt` + `Records` subclass |
| Add domain-specific performance metrics | Custom Metrics | `StatsBuilderMixin` + `metrics` property |
| Add custom visualization subplots | Custom Plots | `PlotsBuilderMixin` + `subplots` property |
| Reduce repeated parameter computation | Deduplication | `run_unique=True` |
| Reduce memory for large parameter grids | Flexible Indexing | `pass_flex_2d=True` + `flex_select_auto_nb` |

Sources: [vectorbt/indicators/factory.py:1-176](), [vectorbt/portfolio/base.py:1-144](), [vectorbt/records/base.py]()

## Custom Indicators

The `IndicatorFactory` class enables creation of custom technical indicators that integrate seamlessly with vectorbt's parameter broadcasting and caching systems.

### Key Concepts

-   **Apply Function Pattern**: Use `from_apply_func` for indicators with a two-phase cache/apply pattern.
-   **Custom Function Pattern**: Use `from_custom_func` for indicators requiring full control over execution.
-   **Parameter Broadcasting**: Automatic broadcasting of parameters across time series data.
-   **Flexible Indexing**: Memory-efficient parameter handling with `flex_2d`.

### Code Entry Points

**Custom indicator creation flow via `IndicatorFactory`**

```mermaid
graph LR
    User["User Code"] --> FromApply["IndicatorFactory.from_apply_func"]
    User --> FromCustom["IndicatorFactory.from_custom_func"]
    User --> FromTalib["IndicatorFactory.from_talib"]

    FromApply --> RunPipe["run_pipeline\n[vectorbt/indicators/factory.py]()"]
    FromCustom --> RunPipe
    FromTalib --> FromApply

    RunPipe --> CacheFunc["cache_func\n(Numba-compiled)\ncalled once before apply"]
    RunPipe --> ApplyFunc["apply_func_nb\n(Numba-compiled)\ncalled per parameter combo"]

    CacheFunc --> CacheDict["cache_dict\npassed to apply_func_nb"]
    ApplyFunc --> Results["Indicator output arrays\nwrapped in pandas via ArrayWrapper"]
```

Key parameter options confirmed in `from_apply_func`:

| Parameter | Purpose |
|---|---|
| `cache_func` | Called once before apply loop; results passed to `apply_func_nb` |
| `param_settings` | Per-parameter config: `is_array_like`, `bc_to_input`, `per_column` |
| `in_output_names` | Names of arrays modified in-place by the apply function |
| `in_output_settings` | Per-in-output config: `dtype` |
| `attr_settings` | Custom plot/stats definitions |
| `run_unique` | Deduplicate parameter combos before running |
| `pass_flex_2d` | Pass `flex_2d` flag for memory-efficient parameter selection |

Sources: [vectorbt/indicators/factory.py:1-176]()

### When to Use Custom Indicators

-   Implement proprietary technical indicators.
-   Combine multiple indicators into a single calculation.
-   Optimize indicator calculation with Numba.
-   Integrate indicators from external libraries.

**Detailed coverage**: For details, see [Creating Custom Indicators](#10.1).

Sources: [vectorbt/indicators/factory.py:4-120]()

## Custom Signals

`SignalFactory` extends the indicator factory pattern to generate entry/exit signals with custom decision logic. It is the signal-specialized counterpart of `IndicatorFactory`.

### Key Concepts

-   **Signal Generation**: Produce boolean arrays indicating entry/exit points.
-   **Choice Functions**: Numba-compiled functions (`entry_choice_func`, `exit_choice_func`) that return arrays of selected indices.
-   **Ranking and Filtering**: Built-in methods for signal post-processing.
-   **Stop Integration**: Automatic integration with stop loss/take profit mechanisms.

### Code Entry Points

**Signal generation flow via `SignalFactory.from_choice_func`**

```mermaid
graph TB
    User["User Code"] --> SigFactory["SignalFactory"]

    SigFactory --> FromChoice["SignalFactory.from_choice_func"]

    FromChoice --> EntryCF["entry_choice_func\n@njit decorated\nreturns row indices"]
    FromChoice --> ExitCF["exit_choice_func\n@njit decorated\nreturns row indices"]

    EntryCF --> GenerateNb["generate_nb\n[vectorbt/signals/nb.py]()"]
    ExitCF --> GenerateNb

    GenerateNb --> BoolArrays["entries: bool ndarray\nexits: bool ndarray"]

    BoolArrays --> Portfolio["Portfolio.from_signals\n[vectorbt/portfolio/base.py]()"]
```

The `entry_kwargs` and `exit_kwargs` dicts (with keys like `wait`) are forwarded to the respective choice functions at each iteration.

### When to Use Custom Signals

-   Implement complex entry/exit criteria.
-   Combine multiple signal sources.
-   Create parameterized signal strategies.
-   Integrate with custom indicators.

**Detailed coverage**: For details, see [Creating Custom Signals](#10.2).

Sources: [vectorbt/signals/factory.py](), [vectorbt/signals/nb.py]()

## Custom Order Functions

The `Portfolio.from_order_func` method provides maximum flexibility by allowing fully custom order generation logic using Numba callbacks.

### Key Concepts

-   **Event-Driven Simulation**: Process orders as data arrives (bar-by-bar).
-   **Callback Functions**: Multiple callback types for different simulation phases.
-   **Context Objects**: Access to current portfolio state and market data.
-   **Flexible Orders**: Support for multiple orders per bar.

### Callback Structure

```mermaid
graph TB
    Start["simulate_nb begins<br/>[vectorbt/portfolio/nb.py]()"] --> PreSim["pre_sim_func_nb<br/>Initialize simulation state"]

    PreSim --> GroupLoop["For each group"]
    GroupLoop --> PreGroup["pre_group_func_nb<br/>Pre-process group"]

    PreGroup --> RowLoop["For each row/timestamp"]
    RowLoop --> PreSeg["pre_segment_func_nb<br/>Pre-process row segment"]

    PreSeg --> ColLoop["For each column"]
    ColLoop --> OrderFunc["order_func_nb<br/>Generate Order"]

    OrderFunc --> ExecOrder["execute_order_nb<br/>[vectorbt/portfolio/nb.py]()"]
    ExecOrder --> PostOrder["post_order_func_nb<br/>Post-process order"]

    PostOrder --> ColLoop
    ColLoop --> PostSeg["post_segment_func_nb<br/>Post-process segment"]
    PostSeg --> RowLoop

    RowLoop --> PostGroup["post_group_func_nb<br/>Post-process group"]
    PostGroup --> GroupLoop

    GroupLoop --> PostSim["post_sim_func_nb<br/>Finalize simulation"]
    PostSim --> Return["Return Portfolio"]
```

Sources: [vectorbt/portfolio/nb.py](), [vectorbt/portfolio/base.py:142-144]()

### Order Context

The `order_func_nb` receives an `OrderContext` object providing access to:

| Field | Description | Code Reference |
|-------|-------------|----------------|
| `c.i` | Current timestamp index | [vectorbt/portfolio/enums.py]() |
| `c.col` | Current column index | [vectorbt/portfolio/enums.py]() |
| `c.close[c.i, c.col]` | Current closing price | [vectorbt/portfolio/nb.py]() |
| `c.cash_now` | Current cash balance | [vectorbt/portfolio/enums.py]() |
| `c.position_now` | Current position | [vectorbt/portfolio/enums.py]() |
| `c.val_price_now` | Current valuation price | [vectorbt/portfolio/enums.py]() |
| `c.value_now` | Current portfolio value | [vectorbt/portfolio/enums.py]() |

Sources: [vectorbt/portfolio/enums.py]()

### When to Use Custom Order Functions

-   Implement complex state-dependent strategies.
-   Track custom metrics during simulation.
-   Generate multiple orders per timestamp.
-   Implement custom order sizing logic.

**Detailed coverage**: For details, see [Custom Order Logic with order_func_nb](#10.3).

Sources: [vectorbt/portfolio/base.py:142-144](), [vectorbt/portfolio/nb.py]()

## Custom Records and Metrics

vectorbt's records system can be extended to track custom simulation data and define custom performance metrics.

### Records Extension

**Custom records flow: from dtype definition to accessor methods**

```mermaid
graph LR
    CustomDT["Custom record_dt\nnp.dtype definition"] --> FillFunc["Numba fill function\nPopulates structured array\nduring simulation"]

    FillFunc --> RecArray["Structured NumPy array\nrecords_arr"]

    RecArray --> CustomRec["Custom Records subclass\nextends Records\n[vectorbt/records/base.py]()"]

    CustomRec --> AttachFields["@attach_fields\n[vectorbt/records/decorators.py]()"]
    CustomRec --> FieldConf["@override_field_config\n[vectorbt/records/decorators.py]()"]

    AttachFields --> Methods["Field accessor methods:\n.map_field(), .reduce()\nMappedArray results"]
    FieldConf --> Methods
```

Sources: [vectorbt/records/base.py](), [vectorbt/records/decorators.py](), [vectorbt/portfolio/logs.py]()

### Metrics and Plots Extension

Custom metrics are defined by adding entries to the `metrics` property, and custom subplots via the `subplots` property. Both are enabled through `StatsBuilderMixin` and `PlotsBuilderMixin`.

| Field | Purpose | Example |
|---|---|---|
| `calc_func` | Metric calculation logic | `lambda self, group_by: self.total_return(group_by=group_by)` |
| `agg_func` | Aggregation across columns | `np.mean`, `np.max` |
| `tags` | Metric categorization for filtering | `['returns', 'performance']` |
| `title` | Display name in `stats()` output | `'Total Return [%]'` |
| `check_is_not_grouped` | Conditional inclusion flag | Omit metric when grouped |

Sources: [vectorbt/portfolio/base.py](), [vectorbt/generic/stats_builder.py](), [vectorbt/generic/plots_builder.py]()

### When to Use Custom Records/Metrics

-   Track intermediate simulation state.
-   Record custom order information.
-   Implement domain-specific metrics.
-   Extend statistics reporting.

**Detailed coverage**: For details, see [Extending Records and Metrics](#10.4).

Sources: [vectorbt/records/base.py](), [vectorbt/portfolio/logs.py]()

## Performance Optimization

vectorbt provides several mechanisms for optimizing computational performance, particularly important when backtesting large parameter grids or high-frequency data.

### Optimization Strategies

```mermaid
graph TB
    subgraph "Compilation"
        Numba["Numba @njit<br/>JIT compilation to native code"]
        FastMath["fastmath=True<br/>Relaxed floating-point"]
        Parallel["parallel=True<br/>Auto-parallelization"]
    end

    subgraph "Memory Management"
        FlexIdx["flex_2d parameter<br/>Avoid array broadcasting"]
        FlexSel["flex_select_auto_nb<br/>[vectorbt/base/reshape_fns.py]()"]
        InPlace["In-place outputs<br/>Pre-allocated arrays"]
    end

    subgraph "Caching"
        CacheDec["@cached_method<br/>@cached_property"]
        CacheCond["CacheCondition<br/>[vectorbt/utils/decorators.py]()"]
        CacheConf["settings.caching<br/>[vectorbt/_settings.py]()"]
    end

    subgraph "Vectorization"
        BroadParam["Parameter broadcasting<br/>Single execution"]
        ApplyComb["apply_and_concat<br/>Batch processing"]
    end

    Numba --> FastCode["Fast Execution"]
    FlexIdx --> FastCode
    CacheDec --> FastCode
    BroadParam --> FastCode
```

Sources: [vectorbt/portfolio/nb.py](), [vectorbt/indicators/factory.py:1-176](), [vectorbt/_settings.py]()

### Performance Best Practices

| Technique | Use Case | Performance Impact |
|-----------|----------|-------------------|
| Numba compilation | Loops, numerical computation | 10-100x speedup |
| Flexible indexing | Large parameter grids | Reduced memory usage |
| Caching | Repeated calculations | Avoid recomputation |
| Parameter broadcasting | Multiple strategy variants | Single simulation pass |
| In-place outputs | Large result arrays | Lower memory footprint |
| Ray parallelization | Independent parameter sets | Linear scaling with cores |

Sources: [vectorbt/portfolio/nb.py](), [vectorbt/portfolio/base.py:1-144]()

### When to Optimize

-   Parameter grids with >100 combinations.
-   High-frequency data (tick/minute bars).
-   Complex custom indicators or order functions.
-   Large-scale portfolio optimization.
-   Memory-constrained environments.

**Detailed coverage**: For details, see [Performance Optimization Techniques](#10.5).

Sources: [vectorbt/portfolio/base.py:1-144]()

## Extension Workflow

The following diagram shows how the different extension points work together in a typical custom strategy implementation:

### End-to-End Custom Strategy Flow

```mermaid
graph TB
    Data["Price Data<br/>OHLCV DataFrame"] --> CustomInd["Custom Indicator<br/>IndicatorFactory.from_apply_func"]

    CustomInd --> IndOutput["Indicator Outputs<br/>e.g., custom_signal"]

    IndOutput --> CustomSig["Custom Signal Generator<br/>SignalFactory + choice_func_nb"]

    CustomSig --> Signals["Entry/Exit Signals<br/>Boolean arrays"]

    Signals --> Decision{"Need complex<br/>order logic?"}

    Decision -->|No| FromSig["Portfolio.from_signals<br/>[vectorbt/portfolio/base.py]()"]
    Decision -->|Yes| CustomFunc["Portfolio.from_order_func<br/>[vectorbt/portfolio/base.py]()"]

    CustomFunc --> OrderFunc["order_func_nb<br/>Custom order generation"]

    FromSig --> Portfolio["Portfolio object"]
    OrderFunc --> Portfolio

    Portfolio --> Analysis["Standard Analysis<br/>.orders, .trades, .stats()"]
    Portfolio --> CustomRec["Custom Records<br/>Track additional data"]
    Portfolio --> CustomMetric["Custom Metrics<br/>Domain-specific KPIs"]

    CustomRec --> Enhanced["Enhanced Analysis"]
    CustomMetric --> Enhanced
```

Sources: [vectorbt/indicators/factory.py:1-176](), [vectorbt/portfolio/base.py:1-144]()

This workflow demonstrates how custom components integrate with vectorbt's core systems. The flexibility of the extension points allows users to start with simple customizations and progressively add complexity as needed.

## Summary

vectorbt's extensibility architecture provides multiple levels of customization:

1.  **Indicators**: Extend via `IndicatorFactory` for custom technical calculations.
2.  **Signals**: Extend via `SignalFactory` for custom entry/exit logic.
3.  **Orders**: Extend via `order_func_nb` for complex state-dependent strategies.
4.  **Records**: Extend via custom `record_dt` for additional tracking.
5.  **Metrics**: Extend via `metrics` property for custom analysis.

Each extension point is documented in detail in the corresponding sub-page. For most use cases, the recommended progression is:

1.  Start with custom indicators if needed (For details, see [Creating Custom Indicators](#10.1)).
2.  Add custom signals if the built-in signal methods are insufficient (For details, see [Creating Custom Signals](#10.2)).
3.  Use custom order functions only when signals cannot express the strategy (For details, see [Custom Order Logic with order_func_nb](#10.3)).
4.  Extend records and metrics to enhance analysis (For details, see [Extending Records and Metrics](#10.4)).
5.  Apply performance optimizations as needed (For details, see [Performance Optimization Techniques](#10.5)).

Sources: [vectorbt/indicators/factory.py:4-24](), [vectorbt/portfolio/base.py:33-64](), [vectorbt/portfolio/nb.py]()

---

# Page: Creating Custom Indicators

# Creating Custom Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/indicators/configs.py](vectorbt/indicators/configs.py)
- [vectorbt/indicators/factory.py](vectorbt/indicators/factory.py)

</details>



This page provides a detailed guide for creating custom technical indicators using vectorbt's `IndicatorFactory` system. It covers the two primary methods for indicator creation (`from_apply_func` and `from_custom_func`), parameter configuration, caching strategies, and output handling.

For information about using built-in indicators, see [Built-in Technical Indicators](). For integrating external indicator libraries, see [External Library Integration]().

## Overview

The `IndicatorFactory` class in vectorbt enables dynamic creation of indicator classes that can:
- Process multiple input arrays simultaneously
- Handle arbitrary parameter grids with automatic broadcasting
- Cache intermediate computations for performance optimization
- Generate comparison and signal generation methods automatically
- Support both regular and in-place output patterns

The factory generates a complete indicator class with run methods, helper properties, and integration with vectorbt's pandas accessors.

**Sources:** [vectorbt/indicators/factory.py:4-24]()

## Factory Architecture

```mermaid
graph TB
    subgraph "User Definition"
        UserFunc["User Function<br/>(apply_func or custom_func)"]
        Config["Indicator Config<br/>input_names, param_names<br/>output_names, settings"]
    end
    
    subgraph "IndicatorFactory"
        Factory["IndicatorFactory"]
        FromApply["from_apply_func()"]
        FromCustom["from_custom_func()"]
        Pipeline["run_pipeline()"]
    end
    
    subgraph "Generated Class"
        IndClass["Indicator Class<br/>(e.g., MyIndicator)"]
        RunMethod["run() method"]
        RunCombs["run_combs() method"]
        Outputs["Output Properties<br/>.ma, .output, etc."]
        Helpers["Helper Methods<br/>.price_crossed_above()"]
    end
    
    subgraph "Execution"
        Cache["cache_func_nb<br/>Precompute intermediates"]
        Apply["apply_func_nb<br/>Per-parameter computation"]
        Broadcast["Parameter Broadcasting<br/>reshape_fns.broadcast"]
        Results["Indicator Instance<br/>with wrapped outputs"]
    end
    
    UserFunc --> Factory
    Config --> Factory
    Factory --> FromApply
    Factory --> FromCustom
    FromApply --> IndClass
    FromCustom --> IndClass
    
    IndClass --> RunMethod
    IndClass --> RunCombs
    IndClass --> Outputs
    IndClass --> Helpers
    
    RunMethod --> Pipeline
    Pipeline --> Broadcast
    Pipeline --> Cache
    Pipeline --> Apply
    Apply --> Results
    
    style Factory fill:#f9f9f9
    style IndClass fill:#f9f9f9
    style Pipeline fill:#f0f0f0
```

**Diagram: IndicatorFactory class generation flow showing how user functions and configuration are transformed into executable indicator classes**

**Sources:** [vectorbt/indicators/factory.py:4-24](), [vectorbt/indicators/factory.py:109-188]()

## Core Concepts

### Input-Parameter-Output Pipeline

Every indicator follows a standardized pipeline:

1.  **Inputs**: Time series arrays (e.g., price, OHLCV data)
2.  **Parameters**: Configuration values (e.g., window sizes, thresholds)
3.  **Computation**: User-provided function applies parameters to inputs
4.  **Outputs**: Resulting arrays with same shape as broadcasted inputs

**Sources:** [vectorbt/indicators/factory.py:12-19]()

### Indicator Configuration Structure

| Component | Purpose | Example |
|-----------|---------|---------|
| `input_names` | Names of input arrays | `['price']`, `['high', 'low', 'close']` |
| `param_names` | Names of parameters | `['window']`, `['window', 'threshold']` |
| `output_names` | Names of regular outputs | `['ma']`, `['upper', 'middle', 'lower']` |
| `in_output_names` | Names of in-place outputs | `['cached_result']` |
| `param_settings` | Per-parameter configuration | Broadcasting, defaults, array handling |
| `input_settings` | Per-input configuration | Defaults, validation rules |

**Sources:** [vectorbt/indicators/factory.py:109-123]()

## Creating Indicators with from_apply_func

The `from_apply_func` method is the primary way to create indicators. It wraps a computation function that processes inputs with parameters.

```mermaid
graph LR
    subgraph "Minimal Example"
        Define["IndicatorFactory(<br/>input_names=['price'],<br/>param_names=['window'],<br/>output_names=['ma'])"]
        Function["@njit<br/>def apply_func_nb(price, window):<br/>return rolling_mean_nb(price, window)"]
        Generate["from_apply_func(apply_func_nb)"]
        Class["Generated MA Indicator Class"]
    end
    
    Define --> Generate
    Function --> Generate
    Generate --> Class
    
    subgraph "Usage"
        Instance["MA.run(price, [10, 20, 50])"]
        Output["Returns instance with<br/>.ma property containing<br/>3 parameter combinations"]
    end
    
    Class --> Instance
    Instance --> Output
```

**Diagram: Basic indicator creation using from_apply_func**

### Function Signatures

The apply function receives:
- All inputs in order (as NumPy arrays)
- All parameters in order (as scalars or arrays depending on configuration)
- Optional additional arguments (e.g., `flex_2d` for flexible indexing)

**Sources:** [vectorbt/indicators/factory.py:216-226]()

### Example: Simple Moving Average

```python
# User code (not generated)
import vectorbt as vbt
from numba import njit

@njit
def ma_apply_nb(price, window):
    return vbt.nb.rolling_mean_nb(price, window)

MA = vbt.IndicatorFactory(
    input_names=['price'],
    param_names=['window'],
    output_names=['ma']
).from_apply_func(ma_apply_nb)

# Usage
# price is a pandas.DataFrame or numpy.ndarray
# ma = MA.run(price, window=[10, 20, 50])
# Result: ma.ma contains moving averages for each window
```

**Sources:** [vectorbt/indicators/factory.py:109-113]()

### Example: Multiple Parameters

```python
import numpy as np
import vectorbt as vbt
from numba import njit

@njit
def threshold_apply_nb(price, window, lower, upper):
    output = np.full(price.shape, np.nan, dtype=np.float64)
    for col in range(price.shape[1]):
        for i in range(window, price.shape[0]):
            mean = np.mean(price[i - window:i, col])
            output[i, col] = lower < mean < upper
    return output

MyInd = vbt.IndicatorFactory(
    input_names=['price'],
    param_names=['window', 'lower', 'upper'],
    output_names=['output']
).from_apply_func(threshold_apply_nb)
```

**Sources:** [vectorbt/indicators/factory.py:212-226]()

## Parameter Configuration

### Broadcasting Behavior

Parameters can be passed as:
-   **Scalars**: Applied to all inputs
-   **Lists/Arrays**: Each value creates a new parameter combination
-   **Array-like with `is_array_like=True`**: Treated as a single parameter value

| Parameter Type | Broadcasting Mode | Use Case |
|----------------|-------------------|----------|
| Simple scalar | No broadcasting | Fixed parameter for all inputs |
| List of scalars | Creates parameter grid | Testing multiple values |
| Array with `is_array_like=True` | Single parameter | Per-element thresholds |
| Array with `bc_to_input=1` | Broadcast to columns | Different window per column |
| Array with `bc_to_input=0` | Broadcast to rows | Time-varying parameter |

**Sources:** [vectorbt/indicators/factory.py:192-208]()

### Parameter Settings Schema

```mermaid
graph TB
    ParamSettings["param_settings dict"]
    ParamName["Parameter name key"]
    
    Settings["Settings dict"]
    IsArray["is_array_like: bool<br/>Treat array as single value"]
    BcToInput["bc_to_input: int/bool<br/>0=rows, 1=cols, True=both"]
    PerColumn["per_column: bool<br/>One param per column"]
    IsTuple["is_tuple: bool<br/>Handle tuple specially"]
    DefaultVal["Default value"]
    
    ParamSettings --> ParamName
    ParamName --> Settings
    Settings --> IsArray
    Settings --> BcToInput
    Settings --> PerColumn
    Settings --> IsTuple
    Settings --> DefaultVal
    
    style ParamSettings fill:#f9f9f9
    style Settings fill:#f0f0f0
```

**Diagram: Parameter settings configuration structure**

**Sources:** [vectorbt/indicators/factory.py:335-382]()

### Flexible Broadcasting with flex_2d

For memory efficiency with large parameter arrays, use flexible indexing:

```python
import numpy as np
import vectorbt as vbt
from numba import njit
from vectorbt.base.reshape_fns import flex_select_auto_nb
from vectorbt.indicators.configs import flex_elem_param_config

@njit
def apply_func_nb(price, lower, upper, flex_2d):
    output = np.full(price.shape, np.nan, dtype=np.float64)
    for col in range(price.shape[1]):
        for i in range(price.shape[0]):
            _lower = flex_select_auto_nb(lower, i, col, flex_2d)
            _upper = flex_select_auto_nb(upper, i, col, flex_2d)
            output[i, col] = _lower < price[i, col] < _upper
    return output

MyInd = vbt.IndicatorFactory(
    input_names=['price'],
    param_names=['lower', 'upper'],
    output_names=['output']
).from_apply_func(
    apply_func_nb,
    param_settings=dict(
        lower=flex_elem_param_config,
        upper=flex_elem_param_config
    ),
    pass_flex_2d=True
)
```

**Sources:** [vectorbt/indicators/factory.py:383-426](), [vectorbt/indicators/configs.py:8-14]()

## Caching Strategy

### Two-Phase Cache-Apply Pattern

For expensive computations that are reused across parameter combinations:

```mermaid
graph TB
    subgraph "Phase 1: Cache"
        Input["Input Arrays"]
        AllParams["All Parameter Values<br/>(ws1, ws2 lists)"]
        CacheFunc["cache_func_nb"]
        CacheDict["Cache Dictionary<br/>hash(param) -> result"]
    end
    
    subgraph "Phase 2: Apply"
        SpecificParam["Specific Parameter Combo"]
        ApplyFunc["apply_func_nb"]
        Lookup["Retrieve from cache"]
        Output["Final Output"]
    end
    
    Input --> CacheFunc
    AllParams --> CacheFunc
    CacheFunc --> CacheDict
    
    SpecificParam --> ApplyFunc
    CacheDict --> Lookup
    Lookup --> ApplyFunc
    ApplyFunc --> Output
    
    style CacheDict fill:#f9f9f9
    style Lookup fill:#f0f0f0
```

**Diagram: Two-phase caching pattern for performance optimization**

### Implementation Pattern

```python
import numpy as np
import vectorbt as vbt
from numba import njit

@njit
def expensive_computation_nb(price, window):
    # Placeholder for an expensive computation
    return vbt.nb.rolling_mean_nb(price, window)

@njit
def cache_func_nb(price, ws1, ws2):
    cache_dict = dict()
    ws = ws1.copy()
    ws.extend(ws2)
    for i in range(len(ws)):
        h = hash((ws[i]))
        if h not in cache_dict:
            cache_dict[h] = expensive_computation_nb(price, ws[i])
    return cache_dict

@njit
def apply_func_nb(price, w1, w2, cache_dict):
    result1 = cache_dict[hash(w1)]
    result2 = cache_dict[hash(w2)]
    return (result2 - result1) / result1

MyInd = vbt.IndicatorFactory(
    input_names=['price'],
    param_names=['w1', 'w2'],
    output_names=['output']
).from_apply_func(apply_func_nb, cache_func=cache_func_nb)
```

**Sources:** [vectorbt/indicators/factory.py:858-950]()

### Cache Usage and Reuse

The cache can be extracted and reused:

```python
# Generate and return cache
# cache = MyInd.run(price, 2, np.arange(2, 1000), return_cache=True)

# Reuse cache in subsequent runs
# MyInd.run(price, np.arange(2, 1000), np.arange(2, 1000), use_cache=cache)
```

**Sources:** [vectorbt/indicators/factory.py:944-949]()

## Using from_custom_func

For full control over the computation loop:

```python
import numpy as np
import vectorbt as vbt
from vectorbt.base.combine_fns import apply_and_concat_one

def apply_func(i, ts, p, a, b):
    return ts * p[i] + a + b

def custom_func(ts, p, *args, **kwargs):
    return apply_and_concat_one(len(p), apply_func, ts, p, *args, **kwargs)

MyInd = vbt.IndicatorFactory(
    input_names=['ts'],
    param_names=['p'],
    output_names=['out']
).from_custom_func(custom_func, var_args=True)
```

The custom function receives:
- All inputs (after broadcasting)
- All parameter lists
- Additional user arguments

It must return a tuple of output arrays (even if only one output).

**Sources:** [vectorbt/indicators/factory.py:88-104]()

## Output Configuration

### Regular vs In-Place Outputs

```mermaid
graph LR
    subgraph "Regular Outputs"
        Return["Return from function"]
        Wrap["Wrapped as properties"]
        Access[".output accessor"]
    end
    
    subgraph "In-Place Outputs"
        PreAlloc["Pre-allocated arrays"]
        Modify["Modified in function"]
        Access2[".in_output accessor"]
    end
    
    Return --> Wrap
    Wrap --> Access
    
    PreAlloc --> Modify
    Modify --> Access2
    
    style Return fill:#f9f9f9
    style PreAlloc fill:#f9f9f9
```

**Diagram: Two output patterns supported by IndicatorFactory**

### In-Place Output Example

```python
import numpy as np
import vectorbt as vbt
from numba import njit

@njit
def apply_func_nb(price, in_out1, in_out2):
    in_out1[:] = price - 1
    in_out2[:] = price + 1
    # No return needed

MyInd = vbt.IndicatorFactory(
    input_names=['price'],
    in_output_names=['in_out1', 'in_out2']
).from_apply_func(apply_func_nb)

# myind = MyInd.run(price)
# Access: myind.in_out1, myind.in_out2
```

**Sources:** [vectorbt/indicators/factory.py:649-665]()

### In-Place Output Configuration

```python
import numpy as np
import vectorbt as vbt
from numba import njit

@njit
def apply_func_nb(price, in_out):
    in_out[:] = price > 0 # Example operation
    # No return needed

MyInd = vbt.IndicatorFactory(
    input_names=['price'],
    in_output_names=['in_out']
).from_apply_func(
    apply_func_nb,
    in_output_settings=dict(
        in_out=dict(dtype=bool)  # Specify data type
    ),
    in_out=100  # Specify initial value (e.g., for pre-allocation)
)
```

**Sources:** [vectorbt/indicators/factory.py:671-725]()

## Input Configuration

### Multiple Inputs

```python
import numpy as np
import vectorbt as vbt
from numba import njit

@njit
def apply_func_nb(high, low, close):
    return (close - low) / (high - low)

MyInd = vbt.IndicatorFactory(
    input_names=['high', 'low', 'close'],
    output_names=['output']
).from_apply_func(apply_func_nb)

# All inputs are broadcast to common shape
# myind = MyInd.run(high_df, low_df, close_df)
```

**Sources:** [vectorbt/indicators/factory.py:451-479]()

### Input Defaults and References

```python
import numpy as np
import vectorbt as vbt
from numba import njit

@njit
def apply_func_nb(ts1, ts2, ts3):
    return ts1 + ts2 + ts3

MyInd = vbt.IndicatorFactory(
    input_names=['ts1', 'ts2', 'ts3'],
    output_names=['output']
).from_apply_func(
    apply_func_nb,
    ts2='ts1',  # Default to ts1
    ts3='ts1'   # Default to ts1
)

# Can pass fewer inputs
# myind = MyInd.run(price)  # ts2 and ts3 default to price
# myind = MyInd.run(price, ts2=price * 2)  # Override ts2 only
```

**Sources:** [vectorbt/indicators/factory.py:498-526]()

### Input Shape Requirements

For indicators without inputs:

```python
import numpy as np
import vectorbt as vbt
from numba import njit
import pandas as pd
from datetime import datetime

@njit
def apply_func_nb(input_shape, start, mu, sigma):
    rand_returns = np.random.normal(mu, sigma, input_shape)
    return start * vbt.nb.nancumprod_nb(rand_returns + 1)

MyInd = vbt.IndicatorFactory(
    param_names=['start', 'mu', 'sigma'],
    output_names=['output']
).from_apply_func(
    apply_func_nb,
    require_input_shape=True,
    seed=42
)

# Must provide shape
# myind = MyInd.run((100, 3), 100, 0, 0.01)
# Can also provide index/columns
# price = pd.DataFrame({
#     'a': [1, 2, 3, 4, 5],
#     'b': [5, 4, 3, 2, 1]
# }, index=pd.Index([
#     datetime(2020, 1, 1),
#     datetime(2020, 1, 2),
#     datetime(2020, 1, 3),
#     datetime(2020, 1, 4),
#     datetime(2020, 1, 5),
# ])).astype(float)
# myind = MyInd.run(
#     (100, 3), 100, 0, 0.01,
#     input_index=price.index,
#     input_columns=price.columns
# )
```

**Sources:** [vectorbt/indicators/factory.py:528-574]()

## Custom Properties and Methods

### Adding Lazy Properties

```python
import vectorbt as vbt
from numba import njit

@njit
def rolling_mean_nb(arr, window):
    # Placeholder for actual rolling mean
    return np.full_like(arr, np.nan)

MyInd = vbt.IndicatorFactory(
    input_names=['price'],
    param_names=['window'],
    output_names=['ma'],
    custom_output_props=dict(
        distance=lambda self: (self.price - self.ma) / self.ma
    )
).from_apply_func(rolling_mean_nb)

# myind = MyInd.run(price, [10, 20])
# myind.distance is computed only when accessed
```

**Sources:** [vectorbt/indicators/factory.py:951-975]()

### Subclassing for Extensions

```python
import vectorbt as vbt
from numba import njit
import pandas as pd
from datetime import datetime

@njit
def rolling_mean_nb(arr, window):
    # Placeholder for actual rolling mean
    return np.full_like(arr, np.nan)

# Assume MyInd is defined as in the previous example
MyInd = vbt.IndicatorFactory(
    input_names=['price'],
    param_names=['window'],
    output_names=['ma']
).from_apply_func(rolling_mean_nb)

class MyIndExtended(MyInd):
    def plot(self, column=None, **kwargs):
        self_col = self.select_one(column=column, group_by=False)
        return self_col.ma.vbt.plot(**kwargs)
    
    @property
    def custom_metric(self):
        return (self.ma.max() - self.ma.min()) / self.ma.mean()

# Now has additional methods
# price = pd.DataFrame({
#     'a': [1, 2, 3, 4, 5],
#     'b': [5, 4, 3, 2, 1]
# }, index=pd.Index([
#     datetime(2020, 1, 1),
#     datetime(2020, 1, 2),
#     datetime(2020, 1, 3),
#     datetime(2020, 1, 4),
#     datetime(2020, 1, 5),
# ])).astype(float)
# myind = MyIndExtended.run(price, 10)
# myind.plot()
# print(myind.custom_metric)
```

**Sources:** [vectorbt/indicators/factory.py:976-987]()

## Generated Helper Methods

The factory automatically generates comparison and signal methods:

```mermaid
graph TB
    subgraph "Generated Methods"
        Comparison["Comparison Methods<br/>.price_above(ma)<br/>.price_below(ma)"]
        Crossover["Crossover Methods<br/>.price_crossed_above(ma)<br/>.price_crossed_below(ma)"]
        Equality["Equality Methods<br/>.price_equal(ma)"]
    end
    
    subgraph "Configuration"
        AttrSettings["attr_settings dict"]
        DType["dtype: GenericDType<br/>determines method types"]
    end
    
    AttrSettings --> DType
    DType --> Comparison
    DType --> Crossover
    DType --> Equality
    
    style AttrSettings fill:#f9f9f9
```

**Diagram: Automatically generated helper methods based on attribute settings**

### Method Generation Control

```python
import vectorbt as vbt
from numba import njit
from vectorbt.generic.enums import GenericDType

@njit
def apply_func_nb(price):
    return price, price > 0 # Example outputs

MyInd = vbt.IndicatorFactory(
    input_names=['price'],
    output_names=['ma', 'signal'],
    attr_settings=dict(
        ma=dict(dtype=GenericDType),  # Generate comparison methods
        signal=dict(dtype=None)  # No helper methods
    )
).from_apply_func(apply_func_nb)
```

**Sources:** [vectorbt/indicators/factory.py:989-1028]()

## Integration with run_pipeline

All factory-generated indicators use `run_pipeline` internally:

```mermaid
graph TB
    RunMethod["Indicator.run()"]
    
    subgraph "run_pipeline"
        Validate["Validate inputs"]
        Broadcast["Broadcast arrays"]
        PrepParams["Prepare parameters"]
        
        Cache["Call cache_func"]
        Apply["Call apply_func"]
        
        BuildOutputs["Build output arrays"]
        Wrap["Wrap with ArrayWrapper"]
    end
    
    Instance["Indicator Instance"]
    
    RunMethod --> Validate
    Validate --> Broadcast
    Broadcast --> PrepParams
    PrepParams --> Cache
    Cache --> Apply
    Apply --> BuildOutputs
    BuildOutputs --> Wrap
    Wrap --> Instance
    
    style RunMethod fill:#f9f9f9
    style Instance fill:#f9f9f9
```

**Diagram: Internal pipeline executed by factory-generated run methods**

**Sources:** [vectorbt/indicators/factory.py:20-24]()

## Non-Numba Functions

For third-party library integration:

```python
import pandas_ta
import pandas as pd
import vectorbt as vbt

def apply_func(open, high, low, close, volume, ema_len, linreg_len):
    df = pd.DataFrame(dict(
        open=open, high=high, low=low, close=close, volume=volume
    ))
    df.ta.strategy(pandas_ta.Strategy("MyStrategy", [
        dict(kind='ema', length=ema_len),
        dict(kind='linreg', close='EMA_' + str(ema_len), length=linreg_len)
    ]))
    # Return a tuple of Series for each output
    return tuple([df.iloc[:, i] for i in range(5, len(df.columns))])

MyInd = vbt.IndicatorFactory(
    input_names=['open', 'high', 'low', 'close', 'volume'],
    param_names=['ema_len', 'linreg_len'],
    output_names=['ema', 'ema_linreg']
).from_apply_func(
    apply_func,
    keep_pd=True,  # Pass pandas objects instead of NumPy arrays
    to_2d=False    # Don't expand Series to 2D
)
```

**Sources:** [vectorbt/indicators/factory.py:727-785]()

## Common Patterns and Best Practices

### Pattern: Parameterless Indicators

```python
import numpy as np
import vectorbt as vbt
from numba import njit

@njit
def apply_func_nb(price):
    return price * 2

MyInd = vbt.IndicatorFactory(
    input_names=['price'],
    output_names=['output']
).from_apply_func(apply_func_nb)
```

**Sources:** [vectorbt/indicators/factory.py:109-113]()

### Pattern: Per-Column Parameters

```python
# MyInd.run(
#     price,
#     window=[2, 3],      # Different window per column
#     per_column=True
# )
```

**Sources:** [vectorbt/indicators/factory.py:291-311]()

### Pattern: Parameter Products

```python
# MyInd.run(
#     price,
#     window=[2, 3],
#     threshold=[10, 20],
#     param_product=True  # All combinations: (2,10), (2,20), (3,10), (3,20)
# )
```

**Sources:** [vectorbt/indicators/factory.py:291-311]()

### Pattern: Using run_combs

```python
import vectorbt as vbt
import pandas as pd
from datetime import datetime

# Assume vbt.MA is a pre-defined IndicatorFactory instance for Moving Average
# price = pd.DataFrame({
#     'a': [1, 2, 3, 4, 5],
#     'b': [5, 4, 3, 2, 1]
# }, index=pd.Index([
#     datetime(2020, 1, 1),
#     datetime(2020, 1, 2),
#     datetime(2020, 1, 3),
#     datetime(2020, 1, 4),
#     datetime(2020, 1, 5),
# ])).astype(float)

# Generate multiple instances for comparison
# fast_ma, slow_ma = vbt.MA.run_combs(price, window=[10, 20, 30], r=2)

# fast_ma has windows: (10, 10), (10, 20), (10, 30)
# slow_ma has windows: (20, 20), (20, 30), (30, 30)

# crossovers = fast_ma.ma_crossed_above(slow_ma.ma)
```

**Sources:** [vectorbt/indicators/factory.py:128-169]()

## Performance Considerations

| Optimization | When to Use | Implementation |
|-------------|-------------|----------------|
| `run_unique=True` | Repeated parameter values | Deduplicates computation |
| Caching | Expensive computation reused | Use `cache_func` |
| Flexible indexing | Large parameter arrays | Use `flex_2d` |
| In-place outputs | Memory constrained | Use `in_output_names` |
| Numba compilation | Performance critical | Use `@njit` decorator |

**Sources:** [vectorbt/indicators/factory.py:795-856]()

---

# Page: Creating Custom Signals

# Creating Custom Signals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_signals.py](tests/test_signals.py)
- [vectorbt/labels/generators.py](vectorbt/labels/generators.py)
- [vectorbt/returns/nb.py](vectorbt/returns/nb.py)
- [vectorbt/signals/accessors.py](vectorbt/signals/accessors.py)
- [vectorbt/signals/factory.py](vectorbt/signals/factory.py)
- [vectorbt/signals/generators.py](vectorbt/signals/generators.py)
- [vectorbt/signals/nb.py](vectorbt/signals/nb.py)

</details>



This page covers building custom signal generators using the signal generation system in vectorbt. Signals are boolean arrays marking entry and exit points for trading strategies. While vectorbt provides many built-in signal generation methods, custom signals enable specialized logic tailored to specific strategies.

For built-in signal methods, see [Signal Generation and Processing](#4.1). For stop-based exits, see [Stop-Based Exit Signals](#4.2). For using signals in backtesting, see [Portfolio Class and Simulation Modes](#5.1).

---

## Purpose and Scope

Custom signal generation enables strategies that require:

- **Specialized entry/exit logic** beyond simple indicator crossovers
- **Pattern recognition** based on multiple conditions
- **Probabilistic signals** using custom distributions
- **Sequential logic** where each signal depends on previous signals
- **Complex timing rules** for when signals can occur

This approach is ideal when built-in methods like `generate_random`, `generate_stop_exits`, or indicator comparisons don't match your strategy requirements.

**Key advantages:**
- Full control over signal placement logic
- Efficient Numba compilation for performance
- Seamless integration with Portfolio.from_signals
- Flexible signal generation patterns (one-shot, sequential, conditional)

**Requirements:**
- Basic understanding of Numba-compiled functions
- Boolean array concepts for signals
- Understanding of vectorbt's 2D array conventions (time × columns)

Sources: [vectorbt/signals/accessors.py:1-300](), [vectorbt/signals/nb.py:1-90]()

---

## SignalFactory for Custom Generators

`SignalFactory` extends `IndicatorFactory` to simplify the creation of reusable signal generators. It handles the boilerplate of input/parameter management, broadcasting, and output formatting, allowing you to focus on the core signal generation logic.

### SignalFactory Overview

The `SignalFactory` class [vectorbt/signals/factory.py:30-87]() is used to define a new signal generator. It takes similar arguments to `IndicatorFactory` but adds a `mode` parameter to specify the type of signals to generate.

```python
class SignalFactory(IndicatorFactory):
    def __init__(
        self,
        *args,
        mode: tp.Union[str, int] = FactoryMode.Both, # "entries", "exits", "both", "chain"
        input_names: tp.Optional[tp.Sequence[str]] = None,
        attr_settings: tp.KwargsLike = None,
        **kwargs,
    ) -> None:
        # ... initialization logic ...
```

**Key parameters:**
- `mode`: Defines the output signals. Can be `FactoryMode.Entries`, `FactoryMode.Exits`, `FactoryMode.Both`, or `FactoryMode.Chain`.
    - `FactoryMode.Entries`: Generates only entry signals. Output name is `entries`.
    - `FactoryMode.Exits`: Generates only exit signals. Requires `entries` as an input. Output name is `exits`.
    - `FactoryMode.Both`: Generates both entry and exit signals simultaneously. Output names are `entries`, `exits`.
    - `FactoryMode.Chain`: Generates new entry and exit signals, where new entries are based on existing entries. Output names are `new_entries`, `exits`.
- `input_names`: Names of inputs to the generator (e.g., `close`, `open`).
- `param_names`: Names of parameters that control the generation logic.
- `attr_settings`: Dictionary to configure properties of the generated signals (e.g., `dtype=np.bool_`).

The factory automatically sets `output_names` and `attr_settings` based on the chosen `mode` to ensure boolean signal arrays.

Sources: [vectorbt/signals/factory.py:30-87]()

### Creating a Generator from an Apply Function

The `from_apply_func` method [vectorbt/signals/factory.py:200-201]() is used to wrap a Numba-compiled function that performs the signal generation.

```python
SignalFactory(...).from_apply_func(
    apply_func: tp.Callable,
    # ... other arguments ...
)
```

The `apply_func` will be called by the factory's `run_pipeline` [vectorbt/indicators/factory.py:400-401]() method. The factory handles passing inputs, parameters, and other arguments to this function.

**Example: Random Entry Generator (`RAND`)**

The `RAND` generator [vectorbt/signals/generators.py:19-31]() is built using `SignalFactory` and `from_apply_func`.

```python
RAND = SignalFactory(
    class_name="RAND",
    module_name=__name__,
    short_name="rand",
    mode="entries", # Generates only entries
    param_names=["n"], # Parameter 'n' for number of signals
).from_apply_func(
    dispatch.rand_apply, # The Numba-compiled function
    require_input_shape=True,
    param_settings=dict(n=flex_col_param_config),
    pass_seed=True,
    seed=None,
)
```

Here, `dispatch.rand_apply` [vectorbt/signals/dispatch.py:10-11]() is the core function. The factory ensures that `n` is broadcast correctly and that a seed is passed for reproducibility.

Sources: [vectorbt/signals/factory.py:200-201](), [vectorbt/signals/generators.py:19-31]()

### Creating a Generator from Custom Functions

For more complex scenarios, especially when generating both entries and exits, you can define custom Numba functions for each part of the logic.

**Example: Random Entry/Exit Generator (`RANDNX`)**

The `RANDNX` generator [vectorbt/signals/generators.py:130-144]() uses `mode="both"` and `dispatch.rand_enex_apply`. This `apply_func` internally calls `generate_enex_nb` [vectorbt/signals/nb.py:160-169]() which takes separate entry and exit choice functions.

```python
RANDNX = SignalFactory(
    class_name="RANDNX",
    module_name=__name__,
    short_name="randnx",
    mode="both", # Generates both entries and exits
    param_names=["n"],
).from_apply_func(
    dispatch.rand_enex_apply, # The Numba-compiled function
    require_input_shape=True,
    param_settings=dict(n=flex_col_param_config),
    pass_seed=True,
    entry_wait=1,
    exit_wait=1,
    seed=None,
)
```

The `dispatch.rand_enex_apply` function [vectorbt/signals/dispatch.py:10-11]() is responsible for orchestrating the calls to the underlying Numba kernels `generate_enex_nb` [vectorbt/signals/nb.py:160-169](), which in turn uses `rand_choice_nb` [vectorbt/signals/dispatch.py:10-11]() for both entries and exits.

Sources: [vectorbt/signals/factory.py:200-201](), [vectorbt/signals/generators.py:130-144](), [vectorbt/signals/nb.py:160-169]()

---

## Writing Numba Choice Functions

The core of custom signals, whether used directly with `pd.DataFrame.vbt.signals.generate` or indirectly through `SignalFactory`, is the `choice_func_nb` callback, which determines where signals appear.

### Function Signature

```python
from numba import njit
import numpy as np
from vectorbt import _typing as tp

@njit
def choice_func_nb(from_i: int, to_i: int, col: int, *args: tp.Args) -> tp.Array1d:
    """
    Args:
        from_i (int): Start index (inclusive) of the current range.
        to_i (int): End index (exclusive) of the current range.
        col (int): Column index.
        *args: Custom arguments passed from the caller (e.g., SignalFactory or generate()).
        
    Returns:
        np.ndarray: 1D array of indices within [from_i, to_i) where signals should be True.
                    Return an empty array if no signals are to be placed.
    """
    # Your custom logic to determine signal indices
    return indices
```

**Important conventions:**
- Return an empty array `np.empty(0, dtype=np.int64)` for no signals.
- Returned indices must be within the range `[from_i, to_i)`.
- Out-of-bounds indices will raise a `ValueError` [vectorbt/signals/nb.py:81-82](), [vectorbt/signals/nb.py:146-147](), [vectorbt/signals/nb.py:220-221]().
- The function must be decorated with `@njit` for Numba compilation [vectorbt/signals/nb.py:29]().

Sources: [vectorbt/signals/nb.py:42-90](), [vectorbt/signals/nb.py:146-147](), [vectorbt/signals/nb.py:220-221]()

### Basic Example: Fixed Offset Signals

This example demonstrates placing a signal at a fixed offset from the start of the current range for each column.

```python
import numpy as np
import pandas as pd
from numba import njit

@njit
def offset_choice_nb(from_i, to_i, col, offset):
    """Place signal at from_i + offset for each column."""
    signal_idx = from_i + col + offset
    if signal_idx < to_i:
        return np.array([signal_idx])
    return np.empty(0, dtype=np.int64)

# Generate signals using the SignalsAccessor
signals = pd.DataFrame.vbt.signals.generate(
    shape=(10, 3),
    choice_func_nb=offset_choice_nb,
    offset=2,  # Passed as *args to choice_func_nb
    columns=['A', 'B', 'C']
)
print(signals)
```
```
        A      B      C
0   False  False  False
1   False  False  False
2    True  False  False
3   False   True  False
4   False  False   True
5   False  False  False
6   False  False  False
7   False  False  False
8   False  False  False
9   False  False  False
```

**Output pattern:**
- Column A: signal at index 2 (0 + 0 + 2)
- Column B: signal at index 3 (0 + 1 + 2)
- Column C: signal at index 4 (0 + 2 + 2)

Sources: [tests/test_signals.py:116-165]()

### Example: Conditional Signals

This example shows how to place signals based on a condition derived from input data.

```python
import numpy as np
import pandas as pd
from numba import njit

@njit
def threshold_choice_nb(from_i, to_i, col, data, threshold):
    """
    Place signals where data crosses above threshold.
    
    Args:
        data: 2D array of values to check.
        threshold: Trigger value.
    """
    # Pre-allocate an array for potential indices. Max possible is to_i - from_i.
    indices = np.empty(to_i - from_i, dtype=np.int64)
    j = 0 # Counter for actual signals found
    
    for i in range(from_i, to_i):
        if data[i, col] > threshold:
            indices[j] = i
            j += 1
    
    return indices[:j] # Return only the filled part of the array

# Example data
price = pd.DataFrame({
    'A': [100, 105, 95, 110, 90],
    'B': [50, 55, 52, 58, 60]
})

# Generate signals when price > 100
signals = pd.DataFrame.vbt.signals.generate(
    shape=price.shape,
    choice_func_nb=threshold_choice_nb,
    price.values,  # Pass data array as a NumPy array
    100,           # threshold parameter
    index=price.index,
    columns=price.columns
)
print(signals)
```
```
                A      B
2020-01-01  False  False
2020-01-02   True  False
2020-01-03  False  False
2020-01-04   True  False
2020-01-05  False  False
```

Sources: [vectorbt/signals/nb.py:42-90]()

---

## Entry and Exit Signal Pairs

Use `generate_both` to create entry and exit signals sequentially, ensuring proper alternation between entries and exits. This method is particularly useful for strategies that require a strict entry-then-exit sequence.

### The Generate Both Method

```python
entries, exits = pd.DataFrame.vbt.signals.generate_both(
    shape: tp.Shape,
    entry_choice_func_nb: tp.ChoiceFunc,
    entry_args: tp.Args = None,
    exit_choice_func_nb: tp.ChoiceFunc = None,
    exit_args: tp.Args = None,
    entry_wait: int = 1,
    exit_wait: int = 1,
    entry_pick_first: bool = True,
    exit_pick_first: bool = True,
    **kwargs                  # Pandas constructor arguments
)
```

**Execution logic:**

```mermaid
graph TD
    Start["Start at index 0"]
    EntryCall["Call entry_choice_func_nb<br/>(from_i, to_i, col, entry_args)"]
    EntryFound{"Entry Found?"}
    PlaceEntry["Place Entry Signal"]
    WaitEntry["Advance index by entry_wait"]
    ExitCall["Call exit_choice_func_nb<br/>(from_i, to_i, col, exit_args)"]
    ExitFound{"Exit Found?"}
    PlaceExit["Place Exit Signal"]
    WaitExit["Advance index by exit_wait"]
    NextCycle["Continue to next entry/exit cycle"]
    End["End of array or no more signals"]
    
    Start --> EntryCall
    EntryCall --> EntryFound
    EntryFound -- Yes --> PlaceEntry
    PlaceEntry --> WaitEntry
    WaitEntry --> ExitCall
    ExitCall --> ExitFound
    ExitFound -- Yes --> PlaceExit
    PlaceExit --> WaitExit
    WaitExit --> NextCycle
    NextCycle --> EntryCall
    EntryFound -- No --> End
    ExitFound -- No --> End
```

**Title: Entry/Exit Signal Generation Flow (`generate_enex_nb`)**

The `generate_enex_nb` function [vectorbt/signals/nb.py:160-169]() implements this logic, iterating through columns and alternating between calling `entry_choice_func_nb` and `exit_choice_func_nb`.

Sources: [vectorbt/signals/accessors.py:303-386](), [vectorbt/signals/nb.py:160-169]()

### Example: Simple Entry/Exit Pattern

This example demonstrates generating alternating entry and exit signals with a fixed holding period.

```python
import numpy as np
import pandas as pd
from numba import njit

@njit
def entry_choice_nb(from_i, to_i, col, temp_arr):
    """Place entry at from_i."""
    if from_i < to_i:
        temp_arr[0] = from_i
        return temp_arr[:1]
    return np.empty(0, dtype=np.int64)

@njit
def exit_choice_nb(from_i, to_i, col, temp_arr, hold_bars):
    """Place exit after holding for hold_bars."""
    exit_idx = from_i + hold_bars
    if exit_idx < to_i:
        temp_arr[0] = exit_idx
        return temp_arr[:1]
    return np.empty(0, dtype=np.int64)

# A temporary array to pass to Numba functions.
# Its size should be at least 1 if choice functions return single indices.
temp_arr = np.empty(1, dtype=np.int64)

entries, exits = pd.DataFrame.vbt.signals.generate_both(
    shape=(20, 1),
    entry_choice_func_nb=entry_choice_nb,
    entry_args=(temp_arr,),
    exit_choice_func_nb=exit_choice_nb,
    exit_args=(temp_arr, 5),  # Hold for 5 bars
    entry_wait=1, # Wait 1 bar after exit before looking for new entry
    exit_wait=1   # Wait 1 bar after entry before looking for new exit
)
print("Entries:\n", entries)
print("Exits:\n", exits)
```
```
Entries:
         0
0    True
1   False
2   False
3   False
4   False
5   False
6    True
7   False
8   False
9   False
10  False
11  False
12   True
13  False
14  False
15  False
16  False
17  False
18   True
19  False
Exits:
         0
0   False
1   False
2   False
3   False
4   False
5    True
6   False
7   False
8   False
9   False
10  False
11   True
12  False
13  False
14  False
15  False
16  False
17   True
18  False
19  False
```

**Result:** Alternating entries and exits, each trade lasting 5 bars, with 1 bar wait between signals.

Sources: [tests/test_signals.py:167-268]()

---

## Exit Signal Generation

Use `generate_exits` to create exit signals after each entry in an existing entry signal array. This is useful when you have a predefined set of entries and want to apply various exit strategies.

### The Generate Exits Method

```python
exits = entries.vbt.signals.generate_exits(
    exit_choice_func_nb: tp.ChoiceFunc,
    *args: tp.Args,
    wait: int = 1,
    until_next: bool = True,
    skip_until_exit: bool = False,
    pick_first: bool = False,
    wrap_kwargs: tp.KwargsLike = None
)
```

**Behavior options (controlled by `generate_ex_nb` [vectorbt/signals/nb.py:91-155]()):**

| Parameter | Effect |
|-----------|--------|
| `wait=0` | Exit can occur at same bar as entry (unrealistic) |
| `wait=1` | Exit earliest at next bar (default, more realistic) |
| `until_next=True` | Exit must occur before next entry signal in the same column |
| `until_next=False` | Exit can occur anywhere after entry, even after subsequent entries |
| `skip_until_exit=True` | If `until_next` is False, ignores entries that occur before the previous exit completes |
| `pick_first=True` | Use only the first index returned by `exit_choice_func_nb` |
| `pick_first=False` | Mark all returned indices as exits |

Sources: [vectorbt/signals/accessors.py:388-426](), [vectorbt/signals/nb.py:91-155]()

### Example: Fixed Duration Exits

This example generates exits a fixed number of bars after each entry.

```python
import numpy as np
import pandas as pd
from numba import njit

@njit
def duration_exit_nb(from_i, to_i, col, duration):
    """Exit after fixed number of bars."""
    # from_i is already adjusted by 'wait' parameter, so duration is relative to from_i
    exit_idx = from_i + duration - 1 
    if exit_idx < to_i:
        return np.array([exit_idx])
    return np.empty(0, dtype=np.int64)

# Entry signals
entries = pd.Series([True, False, False, False, True, False, False, False])

# Generate exits 3 bars after each entry
exits = entries.vbt.signals.generate_exits(
    duration_exit_nb,
    duration=3,
    wait=1 # Wait 1 bar after entry before looking for exit
)
print("Entries:\n", entries)
print("Exits:\n", exits)
```
```
Entries:
0     True
1    False
2    False
3    False
4     True
5    False
6    False
7    False
dtype: bool
Exits:
0    False
1    False
2     True
3    False
4    False
5    False
6     True
7    False
dtype: bool
```

**Result:**
- `entries`: `[T, F, F, F, T, F, F, F]`
- `exits`:   `[F, F, T, F, F, F, T, F]` (Exits at index 2 and 6, 3 bars after entries at 0 and 4 respectively)

Sources: [tests/test_signals.py:318-391]()

### Example: Conditional Exits

This example demonstrates generating exits based on a profit target relative to the entry price.

```python
import numpy as np
import pandas as pd
from numba import njit

@njit
def profit_target_exit_nb(from_i, to_i, col, entry_prices, current_prices, target_pct):
    """Exit when price reaches target % above entry."""
    # entry_prices is a 1D array (one entry price per column)
    # current_prices is a 2D array (time x column)
    
    target_price = entry_prices[col] * (1 + target_pct)
    
    for i in range(from_i, to_i):
        if current_prices[i, col] >= target_price:
            return np.array([i])
    
    return np.empty(0, dtype=np.int64)

# Setup
entries = pd.DataFrame([
    [True, False, False],
    [False, True, False],
    [False, False, True]
], index=pd.to_datetime(['2023-01-01', '2023-01-02', '2023-01-03']), columns=['A', 'B', 'C'])

entry_prices = np.array([100.0, 200.0, 50.0])  # Entry price per column

prices = pd.DataFrame([
    [100, 200, 50],
    [105, 210, 52],
    [110, 220, 55],
    [115, 205, 53],
    [120, 200, 51]
], index=pd.to_datetime(['2023-01-01', '2023-01-02', '2023-01-03', '2023-01-04', '2023-01-05']), columns=['A', 'B', 'C'])

# Generate exits at 10% profit target
exits = entries.vbt.signals.generate_exits(
    profit_target_exit_nb,
    entry_prices,
    prices.values, # Pass prices as a NumPy array
    0.10,          # 10% target
    wait=1,
    until_next=False # Allow exits to occur after subsequent entries if not yet exited
)
print("Entries:\n", entries)
print("Exits:\n", exits)
```
```
Entries:
                 A      B      C
2023-01-01   True  False  False
2023-01-02  False   True  False
2023-01-03  False  False   True
Exits:
                 A      B      C
2023-01-01  False  False  False
2023-01-02  False  False  False
2023-01-03   True  False  False
2023-01-04  False   True  False
2023-01-05  False  False  False
```

Sources: [vectorbt/signals/nb.py:93-154]()

---

## Advanced Patterns

### Multiple Signal Selection

A choice function can return multiple indices to mark several signals within its `[from_i, to_i)` range.

```python
import numpy as np
import pandas as pd
from numba import njit

@njit
def multiple_signals_nb(from_i, to_i, col, interval):
    """Place signals at regular intervals."""
    # Calculate how many signals can be placed within the range
    n_signals = (to_i - from_i) // interval
    indices = np.empty(n_signals, dtype=np.int64)
    
    for j in range(n_signals):
        indices[j] = from_i + j * interval
    
    return indices

# Generate signals every 5 bars
signals = pd.DataFrame.vbt.signals.generate(
    shape=(20, 2),
    choice_func_nb=multiple_signals_nb,
    interval=5,
    pick_first=False,  # Crucial: Include all returned indices
    columns=['Col1', 'Col2']
)
print(signals)
```
```
     Col1   Col2
0    True   True
1   False  False
2   False  False
3   False  False
4   False  False
5    True   True
6   False  False
7   False  False
8   False  False
9   False  False
10   True   True
11  False  False
12  False  False
13  False  False
14  False  False
15   True   True
16  False  False
17  False  False
18  False  False
19  False  False
```

### Stateful Signal Generation

Choice functions can interact with mutable arrays passed as arguments to maintain state across calls within a column or across columns.

```python
import numpy as np
import pandas as pd
from numba import njit

@njit
def counter_choice_nb(from_i, to_i, col, counter, max_signals):
    """
    Limit number of signals per column.
    
    Args:
        counter: Mutable array tracking signals per column.
        max_signals: Maximum signals allowed.
    """
    if counter[col] >= max_signals:
        return np.empty(0, dtype=np.int64)
    
    # Place signal at from_i if within bounds
    if from_i < to_i:
        counter[col] += 1
        return np.array([from_i])
    return np.empty(0, dtype=np.int64)

# Initialize counter array (one element per column)
counter = np.zeros(3, dtype=np.int64)

signals = pd.DataFrame.vbt.signals.generate(
    shape=(100, 3),
    choice_func_nb=counter_choice_nb,
    counter,  # Passed by reference, updated in-place by Numba
    max_signals=5,
    columns=['A', 'B', 'C']
)
print(signals.vbt.signals.total()) # Count signals per column
```
```
A    5
B    5
C    5
Name: total, dtype: int64
```

Each column will have exactly 5 signals.

Sources: [tests/test_signals.py:116-165]()

### Pattern-Based Signals

Choice functions can be used to detect specific price patterns by analyzing OHLC data.

```python
import numpy as np
import pandas as pd
from numba import njit

@njit
def hammer_pattern_nb(from_i, to_i, col, open_arr, high_arr, low_arr, close_arr):
    """
    Detect hammer candlestick pattern.
    
    Hammer criteria:
    - Small body at top of range
    - Long lower shadow (2x body)
    - Little/no upper shadow
    """
    indices = np.empty(to_i - from_i, dtype=np.int64)
    j = 0
    
    for i in range(from_i, to_i):
        # Ensure we have enough data for the pattern
        if i == 0: continue

        o = open_arr[i, col]
        h = high_arr[i, col]
        l = low_arr[i, col]
        c = close_arr[i, col]
        
        if np.isnan(o) or np.isnan(h) or np.isnan(l) or np.isnan(c):
            continue
        
        body = abs(c - o)
        lower_shadow = min(o, c) - l
        upper_shadow = h - max(o, c)
        
        # Check pattern criteria
        is_hammer = (
            lower_shadow > 2 * body and
            upper_shadow < 0.5 * body and
            body > 0  # Avoid zero-body candles
        )
        
        if is_hammer:
            indices[j] = i
            j += 1
    
    return indices[:j]

# Example OHLC data
ohlc = pd.DataFrame({
    'Open': [10, 11, 12, 11, 10, 10, 11, 12, 11, 10],
    'High': [11, 12, 13, 12, 11, 12, 13, 14, 12, 11],
    'Low': [9, 10, 11, 10, 9, 8, 9, 10, 10, 9],
    'Close': [10, 11, 12, 11, 10, 11, 12, 13, 11, 10]
})

# Use with OHLC data
signals = pd.DataFrame.vbt.signals.generate(
    shape=(len(ohlc), 1), # Assuming one column for simplicity
    choice_func_nb=hammer_pattern_nb,
    ohlc['Open'].values.reshape(-1,1),
    ohlc['High'].values.reshape(-1,1),
    ohlc['Low'].values.reshape(-1,1),
    ohlc['Close'].values.reshape(-1,1),
    pick_first=False,
    columns=['Hammer Signals']
)
print(signals)
```
```
    Hammer Signals
0            False
1            False
2            False
3            False
4             True
5            False
6            False
7            False
8            False
9            False
```

### Combining Multiple Conditions

Complex logic can be built by combining multiple indicator conditions within a single choice function.

```python
import numpy as np
import pandas as pd
from numba import njit

@njit
def multi_condition_nb(from_i, to_i, col, ma_fast, ma_slow, rsi, volume, vol_ma):
    """
    Signal when ALL conditions met:
    - Fast MA crosses above slow MA
    - RSI below 30 (oversold)
    - Volume above average
    """
    indices = np.empty(to_i - from_i, dtype=np.int64)
    j = 0
    
    for i in range(max(from_i, 1), to_i):  # Start at 1 to check previous bar
        # Condition 1: MA crossover
        ma_cross = (ma_fast[i, col] > ma_slow[i, col] and 
                   ma_fast[i-1, col] <= ma_slow[i-1, col])
        
        # Condition 2: RSI oversold
        rsi_low = rsi[i, col] < 30
        
        # Condition 3: High volume
        vol_high = volume[i, col] > vol_ma[i, col]
        
        if ma_cross and rsi_low and vol_high:
            indices[j] = i
            j += 1
    
    return indices[:j]

# Example data (replace with actual indicator calculations)
price = pd.Series(np.random.rand(100) * 100)
fast_ma = price.rolling(5).mean().values.reshape(-1,1)
slow_ma = price.rolling(10).mean().values.reshape(-1,1)
rsi = pd.Series(np.random.rand(100) * 100).values.reshape(-1,1) # Placeholder
volume = pd.Series(np.random.rand(100) * 1000).values.reshape(-1,1)
volume_ma = pd.Series(np.random.rand(100) * 500).values.reshape(-1,1)

signals = pd.DataFrame.vbt.signals.generate(
    shape=(len(price), 1),
    choice_func_nb=multi_condition_nb,
    fast_ma,
    slow_ma,
    rsi,
    volume,
    volume_ma,
    pick_first=False,
    columns=['Combined Signals']
)
print(signals.sum())
```
```
Combined Signals    0
dtype: int64
```

Sources: [vectorbt/signals/nb.py:42-90]()

---

## Integration with Portfolio Simulation

Custom signals integrate seamlessly with `Portfolio.from_signals` for backtesting.

### Basic Integration

```python
import numpy as np
import pandas as pd
from numba import njit
import vectorbt as vbt

# Sample data
price = pd.Series(np.random.rand(100) * 100, name='Price')
indicator = pd.Series(np.random.randint(-1, 2, 100), name='Indicator') # -1, 0, 1

@njit
def custom_entry_nb(from_i, to_i, col, indicator_arr):
    """Custom entry logic: enter when indicator is positive."""
    for i in range(from_i, to_i):
        if indicator_arr[i, col] > 0:
            return np.array([i])
    return np.empty(0, dtype=np.int64)

# Generate entry signals
entries = pd.DataFrame.vbt.signals.generate(
    shape=(len(price), 1),
    choice_func_nb=custom_entry_nb,
    indicator.values.reshape(-1,1), # Reshape to 2D for Numba
    pick_first=True,
    index=price.index,
    columns=['Entry Signals']
)

# Generate exits (fixed duration)
# Using a lambda for a simple Numba function directly
exits = entries['Entry Signals'].vbt.signals.generate_exits(
    lambda from_i, to_i, col: np.array([min(from_i + 10, to_i - 1)]) if from_i + 10 < to_i else np.empty(0, dtype=np.int64),
    wait=1
)

# Backtest
pf = vbt.Portfolio.from_signals(
    price,
    entries['Entry Signals'],
    exits,
    init_cash=10000,
    fees=0.001
)

print("Total Return:", pf.total_return())
```

### Using with Stop Losses

Combine custom entries with built-in stop functionality. `Portfolio.from_signals` allows specifying stop-loss (`sl_stop`) and take-profit (`tp_stop`) percentages directly.

```python
import numpy as np
import pandas as pd
from numba import njit
import vectorbt as vbt

# Sample data
price = pd.Series(np.random.rand(100) * 100, name='Price')
volatility = pd.Series(np.random.rand(100) * 5 + 1, name='Volatility') # ATR-like

@njit
def volatility_breakout_nb(from_i, to_i, col, price_arr, vol_arr, threshold):
    """Enter on volatility breakout."""
    indices = np.empty(to_i - from_i, dtype=np.int64)
    j = 0
    
    for i in range(max(from_i, 1), to_i): # Start from 1 to check previous bar
        price_change = abs(price_arr[i, col] - price_arr[i-1, col])
        if price_change > vol_arr[i, col] * threshold:
            indices[j] = i
            j += 1
    
    return indices[:j]

entries = pd.DataFrame.vbt.signals.generate(
    shape=(len(price), 1),
    choice_func_nb=volatility_breakout_nb,
    price.values.reshape(-1,1),
    volatility.values.reshape(-1,1),
    2.0,  # 2x volatility threshold
    pick_first=False,
    index=price.index,
    columns=['Vol Breakout Entries']
)

# Use built-in stop exits
pf = vbt.Portfolio.from_signals(
    price,
    entries['Vol Breakout Entries'],
    sl_stop=0.05,      # 5% stop loss
    tp_stop=0.15,      # 15% take profit
    init_cash=10000
)
print("Total Return with Stops:", pf.total_return())
```

Sources: [vectorbt/signals/accessors.py:260-301]()

---

## Performance Considerations

### Efficient Array Operations

When writing Numba choice functions, avoid operations that lead to repeated memory allocations or Python object creation.

```python
# BAD: Creating new arrays repeatedly
@njit
def slow_choice_nb(from_i, to_i, col, data):
    result = np.empty(0, dtype=np.int64)
    for i in range(from_i, to_i):
        if data[i, col] > 0:
            result = np.append(result, i)  # Expensive!
    return result

# GOOD: Pre-allocate and slice
@njit
def fast_choice_nb(from_i, to_i, col, data):
    indices = np.empty(to_i - from_i, dtype=np.int64) # Allocate max possible size
    j = 0
    for i in range(from_i, to_i):
        if data[i, col] > 0:
            indices[j] = i
            j += 1
    return indices[:j]  # Return a view of the filled part, not a copy
```

### Reusing Temporary Arrays

Pass temporary arrays as arguments to Numba functions to avoid repeated allocations. This is particularly useful for stateful logic or when a function needs a scratchpad.

```python
import numpy as np
import pandas as pd
from numba import njit

@njit
def reuse_temp_nb(from_i, to_i, col, temp_arr, data):
    """Reuse temp_arr instead of creating new array."""
    j = 0
    for i in range(from_i, to_i):
        if data[i, col] > 0:
            temp_arr[j] = i
            j += 1
    return temp_arr[:j]

# Example data
price = pd.Series(np.random.rand(100) * 100)
data = price.values.reshape(-1,1)

# Allocate once, reuse for all columns
temp_arr = np.empty(len(price), dtype=np.int64) # Max possible indices in a column

signals = pd.DataFrame.vbt.signals.generate(
    shape=(len(price), 1),
    choice_func_nb=reuse_temp_nb,
    temp_arr,  # Reused across calls
    data,
    columns=['Reused Temp Array Signals']
)
print(signals.sum())
```

### Vectorized Conditions

Whenever possible, perform vectorized NumPy operations outside the Numba loop to pre-compute conditions. This can significantly speed up complex logic.

```python
import numpy as np
import pandas as pd
from numba import njit

@njit
def vectorized_choice_nb(from_i, to_i, col, condition_result):
    """
    condition_result is a pre-computed boolean array.
    Just find True indices in range.
    """
    indices = np.empty(to_i - from_i, dtype=np.int64)
    j = 0
    
    for i in range(from_i, to_i):
        if condition_result[i, col]:
            indices[j] = i
            j += 1
    
    return indices[:j]

# Example data
price = pd.Series(np.random.rand(100) * 100)
fast_ma = price.rolling(5).mean()
slow_ma = price.rolling(10).mean()
rsi = pd.Series(np.random.rand(100) * 100)

# Pre-compute condition outside Numba (can use pandas)
condition = (fast_ma > slow_ma) & (rsi < 30)
condition_np = condition.values.reshape(-1,1) # Convert to NumPy 2D array

# Pass result to choice function
signals = pd.DataFrame.vbt.signals.generate(
    shape=(len(price), 1),
    choice_func_nb=vectorized_choice_nb,
    condition_np,
    columns=['Vectorized Signals']
)
print(signals.sum())
```

Sources: [vectorbt/signals/nb.py:42-90](), [vectorbt/_settings.py:119-122]()

---

## Complete Example: Mean Reversion Strategy

This example demonstrates building a complete mean reversion strategy using custom entry and exit choice functions, then backtesting it with `Portfolio.from_signals`.

```python
import numpy as np
import pandas as pd
from numba import njit
import vectorbt as vbt

# Generate sample data
np.random.seed(42)
n_bars = 1000
price = pd.Series(100 + np.cumsum(np.random.randn(n_bars) * 2), name='Price')

# Calculate indicators
ma = price.rolling(20).mean()
std = price.rolling(20).std()
z_score = (price - ma) / std

# Convert to numpy 2D arrays for Numba
price_np = price.values.reshape(-1, 1)
z_score_np = z_score.values.reshape(-1, 1)

@njit
def mean_reversion_entry_nb(from_i, to_i, col, z_score_arr, entry_threshold):
    """
    Enter when price deviates more than entry_threshold standard deviations below mean.
    """
    indices = np.empty(to_i - from_i, dtype=np.int64)
    j = 0
    
    for i in range(from_i, to_i):
        if not np.isnan(z_score_arr[i, col]):
            if z_score_arr[i, col] < -entry_threshold:
                indices[j] = i
                j += 1
    
    return indices[:j]

@njit
def mean_reversion_exit_nb(from_i, to_i, col, z_score_arr, exit_threshold):
    """
    Exit when price returns to within exit_threshold standard deviations of mean.
    """
    for i in range(from_i, to_i):
        if not np.isnan(z_score_arr[i, col]):
            if z_score_arr[i, col] > -exit_threshold:
                return np.array([i])
    
    return np.empty(0, dtype=np.int64)

# Generate entry signals (price > 2 std below mean)
entries = pd.DataFrame.vbt.signals.generate(
    shape=price_np.shape,
    choice_func_nb=mean_reversion_entry_nb,
    z_score_np,
    2.0,  # entry_threshold
    pick_first=False, # Allow multiple entries if conditions met
    index=price.index,
    columns=['Mean Reversion Entries']
)

# Generate exit signals (price returns to within 0.5 std of mean)
exits = entries['Mean Reversion Entries'].vbt.signals.generate_exits(
    mean_reversion_exit_nb,
    z_score_np,
    0.5,  # exit_threshold
    wait=1, # Wait 1 bar after entry before looking for exit
    until_next=True, # Exit must occur before next entry
    pick_first=True # Only the first exit found
)

# Backtest
pf = vbt.Portfolio.from_signals(
    price,
    entries['Mean Reversion Entries'],
    exits,
    init_cash=10000,
    fees=0.001,
    freq='D' # Assuming daily data
)

# Results
print("Total Return:", pf.total_return())
print("Sharpe Ratio:", pf.sharpe_ratio())
print("Max Drawdown:", pf.max_drawdown())
print("Win Rate:", pf.trades.win_rate())
print("Number of Trades:", pf.trades.count())

# Plot
fig = pf.plot()
fig.show()
```

Sources: [vectorbt/signals/accessors.py:260-426](), [tests/test_signals.py:116-391]()

---

## Key Takeaways

1.  **Choice functions are the core**: All custom signals start with a `@njit` decorated choice function that returns indices where signals occur.
2.  **Three main methods**: Use `generate` for simple signals, `generate_both` for entry/exit pairs, `generate_exits` to add exits to existing entries.
3.  **Index range is `[Signal Generation and Processing](#4.1) and [Stop-Based Exit Signals](#4.2). Use custom choice functions when you need specialized logic not covered by built-in methods.

Sources: [vectorbt/signals/accessors.py:1-426](), [vectorbt/signals/nb.py:1-271]()

---

# Page: Custom Order Logic with order_func_nb

# Custom Order Logic with order_func_nb

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/portfolio/base.py](vectorbt/portfolio/base.py)
- [vectorbt/portfolio/nb.py](vectorbt/portfolio/nb.py)

</details>



## Purpose and Scope

This page provides an advanced guide to implementing custom order generation logic using `Portfolio.from_order_func`, the most powerful and flexible simulation mode in vectorbt. This method allows you to define complex, state-dependent trading strategies through Numba-compiled callback functions that are executed during portfolio simulation.

For basic order placement using predefined arrays, see [Portfolio Class and Simulation Modes](). For details on how orders are executed, see [Order Execution Engine](). For information on the state objects used during simulation, see [State Management and Context]().

Sources: [vectorbt/portfolio/base.py:1-15]()

---

## When to Use order_func_nb

`Portfolio.from_order_func` is designed for trading strategies that require:

- **State-dependent decisions**: Orders that depend on current portfolio state (cash, position, PnL)
- **Complex logic**: Multi-condition rules that cannot be expressed as simple signal arrays
- **Dynamic parameters**: Order sizes or prices computed at runtime based on market conditions
- **Multiple orders per bar**: Strategies requiring more than one order per timestamp (requires `flexible=True`)
- **Memory efficiency**: Computing indicators on-the-fly rather than materializing large arrays

**Comparison of Simulation Modes:**

| Feature | from_orders | from_signals | from_order_func |
|---------|-------------|--------------|-----------------|
| Ease of use | High | High | Medium |
| Flexibility | Low | Medium | **High** |
| Performance | Fast | Fast | Fast |
| State access | No | Limited | **Full** |
| Custom logic | No | Limited | **Yes** |
| Broadcasting | Automatic | Automatic | Manual |
| Look-ahead risk | Medium | Low | **Lowest** |

Sources: [vectorbt/portfolio/base.py:33-144]()

---

## Order Function Signature

### Basic Signature

The order function (`order_func_nb`) must be decorated with `@njit` and follow this signature:

```python
@njit
def order_func_nb(c, *args) -> Order:
    """
    c: OrderContext - context object with simulation state
    *args: Additional arguments passed via order_args
    
    Returns: Order tuple or NoOrder
    """
```

### OrderContext Structure

```mermaid
graph TB
    subgraph "OrderContext (c)"
        subgraph "Iteration Info"
            i["c.i<br/>Current row index"]
            col["c.col<br/>Current column index"]
            group["c.group<br/>Current group index"]
        end
        
        subgraph "State Access"
            cash["c.cash_now<br/>Current cash"]
            position["c.position_now<br/>Current position"]
            debt["c.debt_now<br/>Current debt"]
            free_cash["c.free_cash_now<br/>Free cash available"]
            val_price["c.val_price_now<br/>Valuation price"]
            value["c.value_now<br/>Total value"]
        end
        
        subgraph "Price Data"
            close["c.close[c.i, c.col]<br/>Current close price"]
            open["c.open[c.i, c.col]<br/>Current open price"]
            high["c.high[c.i, c.col]<br/>Current high price"]
            low["c.low[c.i, c.col]<br/>Current low price"]
        end
        
        subgraph "Historical Access"
            last_val_price["c.last_val_price[c.col]<br/>Previous valuation price"]
            last_pos["c.last_position[c.col]<br/>Previous position"]
            last_oidx["c.last_oidx[c.col]<br/>Last order index"]
        end
    end
```

**Key Context Fields:**

- **`c.i`**: Current row (timestamp) index in the simulation
- **`c.col`**: Current column (asset) index being processed
- **`c.group`**: Current group index (for grouped columns)
- **`c.cash_now`**: Available cash in the current column or group
- **`c.position_now`**: Current position (positive=long, negative=short)
- **`c.free_cash_now`**: Free cash (excludes cash locked in short positions)
- **`c.close`**: Close price array (access with `c.close[c.i, c.col]`)

Sources: [vectorbt/portfolio/base.py:154-178]()

---

## Creating Orders with order_nb

### The order_nb Helper Function

The `order_nb` function constructs an `Order` tuple with all necessary parameters:

```python
from vectorbt.portfolio.nb import order_nb

@njit
def my_order_func_nb(c):
    return order_nb(
        size=10.0,                    # Order size (amount, value, percent, or target)
        price=c.close[c.i, c.col],    # Execution price
        size_type=SizeType.Amount,    # How to interpret size
        direction=Direction.Both,      # Long/short constraints
        fees=0.001,                    # Percentage fees
        fixed_fees=0.0,                # Fixed fees per order
        slippage=0.0,                  # Slippage percentage
        min_size=0.0,                  # Minimum order size
        max_size=np.inf,               # Maximum order size
        size_granularity=np.nan,       # Size must be multiple of this
        reject_prob=0.0,               # Probability of random rejection
        lock_cash=False,               # Whether to lock cash for the order
        allow_partial=True,            # Allow partial fills
        raise_reject=False,            # Raise exception on rejection
        log=False                      # Log this order
    )
```

### Order Size Types

```mermaid
graph LR
    subgraph "SizeType Conversions"
        Amount["SizeType.Amount<br/>Direct asset quantity"]
        Value["SizeType.Value<br/>Dollar value to trade"]
        Percent["SizeType.Percent<br/>% of available resources"]
        TargetAmount["SizeType.TargetAmount<br/>Target position size"]
        TargetValue["SizeType.TargetValue<br/>Target position value"]
        TargetPercent["SizeType.TargetPercent<br/>Target % of portfolio"]
    end
    
    Value -->|"÷ val_price_now"| Amount
    TargetValue -->|"÷ val_price_now"| TargetAmount
    TargetPercent -->|"× value_now"| TargetValue
    TargetAmount -->|"- position_now"| Amount
    Percent -->|"Apply to resources"| Amount
```

**Common Size Patterns:**

| Goal | Size Type | Size Value | Notes |
|------|-----------|------------|-------|
| Buy 10 shares | Amount | 10.0 | Positive = buy |
| Sell 10 shares | Amount | -10.0 | Negative = sell |
| Invest $1000 | Value | 1000.0 | Converted using val_price |
| Use 50% of cash | Percent | 0.5 | Applied to available cash |
| Hold 100 shares | TargetAmount | 100.0 | Adjusts to reach target |
| Go flat | TargetAmount | 0.0 | Closes position |
| 10% portfolio weight | TargetPercent | 0.1 | Based on total value |

Sources: [vectorbt/portfolio/nb.py:770-803]()

---

## Basic Order Function Examples

### Example 1: Simple Buy-and-Hold

```python
@njit
def buy_and_hold_nb(c):
    """Buy on first bar, hold thereafter."""
    if c.i == 0:  # First timestamp only
        return order_nb(
            size=np.inf,  # Use all available cash
            price=c.close[c.i, c.col],
            size_type=SizeType.Percent,
            direction=Direction.LongOnly
        )
    return NoOrder  # No order on subsequent bars
```

### Example 2: Threshold-Based Rebalancing

```python
@njit
def rebalance_on_threshold_nb(c, target_pct, threshold):
    """Rebalance when allocation drifts beyond threshold."""
    # Calculate current allocation
    if c.value_now <= 0:
        return NoOrder
    
    current_pct = (c.position_now * c.val_price_now) / c.value_now
    deviation = abs(current_pct - target_pct)
    
    if deviation > threshold:
        # Rebalance to target
        return order_nb(
            size=target_pct,
            price=c.close[c.i, c.col],
            size_type=SizeType.TargetPercent
        )
    return NoOrder
```

### Example 3: State-Dependent Position Sizing

```python
@njit
def volatility_scaled_nb(c, signals, base_size, lookback):
    """Scale position size by recent volatility."""
    if not signals[c.i, c.col]:
        return NoOrder
    
    # Calculate recent volatility
    if c.i < lookback:
        return NoOrder
    
    returns = np.empty(lookback)
    for j in range(lookback):
        returns[j] = c.close[c.i - j, c.col] / c.close[c.i - j - 1, c.col] - 1
    
    volatility = np.std(returns)
    scaled_size = base_size / volatility if volatility > 0 else 0
    
    return order_nb(
        size=scaled_size,
        price=c.close[c.i, c.col],
        size_type=SizeType.Amount
    )
```

Sources: [vectorbt/portfolio/base.py:154-178]()

---

## State Management and Context Objects

### State Progression During Simulation

```mermaid
graph TD
    subgraph "Simulation Loop"
        Start["Initialize State<br/>cash, position, debt, etc."]
        OuterLoop["For each timestamp i"]
        MiddleLoop["For each group"]
        InnerLoop["For each column in group"]
        
        OrderFunc["Call order_func_nb(c, *args)<br/>Returns Order"]
        ExecuteOrder["execute_order_nb(state, order)<br/>Returns ExecuteOrderState"]
        UpdateState["Update ProcessOrderState<br/>cash, position, val_price, value"]
        FillRecords["Fill order_records<br/>Fill log_records if log=True"]
        
        NextCol{"More columns<br/>in group?"}
        NextGroup{"More groups?"}
        NextRow{"More timestamps?"}
        
        End["Return Portfolio object<br/>with order_records"]
    end
    
    Start --> OuterLoop
    OuterLoop --> MiddleLoop
    MiddleLoop --> InnerLoop
    InnerLoop --> OrderFunc
    OrderFunc --> ExecuteOrder
    ExecuteOrder --> UpdateState
    UpdateState --> FillRecords
    FillRecords --> NextCol
    NextCol -->|Yes| InnerLoop
    NextCol -->|No| NextGroup
    NextGroup -->|Yes| MiddleLoop
    NextGroup -->|No| NextRow
    NextRow -->|Yes| OuterLoop
    NextRow -->|No| End
```

### ProcessOrderState vs ExecuteOrderState

**ProcessOrderState** (before/after order processing):
- Full simulation state including order/log indices
- Available in context objects
- Includes: `cash`, `position`, `debt`, `free_cash`, `val_price`, `value`, `oidx`, `lidx`

**ExecuteOrderState** (during order execution):
- Subset used by execution logic
- Returned by `execute_order_nb`
- Includes: `cash`, `position`, `debt`, `free_cash`

Sources: [vectorbt/portfolio/nb.py:678-767]()

---

## Advanced Callback Functions

### Callback Hierarchy

```mermaid
graph TB
    subgraph "Simulation Callbacks"
        PreSim["pre_sim_func_nb<br/>Called once before simulation<br/>SimulationContext"]
        
        PreGroup["pre_group_func_nb<br/>Called before each group<br/>GroupContext"]
        
        PreSegment["pre_segment_func_nb<br/>Called before each segment<br/>SegmentContext"]
        
        OrderFunc["order_func_nb<br/>Called for each column<br/>OrderContext"]
        
        PostOrder["post_order_func_nb<br/>Called after each order<br/>PostOrderContext"]
        
        PostSegment["post_segment_func_nb<br/>Called after each segment<br/>SegmentContext"]
        
        PostGroup["post_group_func_nb<br/>Called after each group<br/>GroupContext"]
        
        PostSim["post_sim_func_nb<br/>Called once after simulation<br/>SimulationContext"]
    end
    
    PreSim --> PreGroup
    PreGroup --> PreSegment
    PreSegment --> OrderFunc
    OrderFunc --> PostOrder
    PostOrder -->|Next column| OrderFunc
    PostOrder -->|Segment done| PostSegment
    PostSegment -->|Next row| PreSegment
    PostSegment -->|Group done| PostGroup
    PostGroup -->|Next group| PreGroup
    PostGroup -->|All done| PostSim
```

### Using pre_segment_func_nb for Indicator Calculation

```python
@njit
def pre_segment_func_nb(c, sma_short, sma_long, short_period, long_period):
    """Calculate indicators before processing the segment."""
    if c.i < long_period:
        return
    
    # Calculate short-term SMA
    short_sum = 0.0
    for j in range(short_period):
        short_sum += c.close[c.i - j, c.group]
    sma_short[c.i, c.group] = short_sum / short_period
    
    # Calculate long-term SMA
    long_sum = 0.0
    for j in range(long_period):
        long_sum += c.close[c.i - j, c.group]
    sma_long[c.i, c.group] = long_sum / long_period

@njit
def crossover_order_func_nb(c, sma_short, sma_long):
    """Generate orders based on SMA crossover."""
    if c.i < 1:
        return NoOrder
    
    short_now = sma_short[c.i, c.group]
    short_prev = sma_short[c.i - 1, c.group]
    long_now = sma_long[c.i, c.group]
    long_prev = sma_long[c.i - 1, c.group]
    
    # Golden cross - buy signal
    if short_prev <= long_prev and short_now > long_now:
        if c.position_now <= 0:
            return order_nb(
                size=np.inf,
                price=c.close[c.i, c.col],
                size_type=SizeType.Percent,
                direction=Direction.LongOnly
            )
    
    # Death cross - sell signal
    elif short_prev >= long_prev and short_now < long_now:
        if c.position_now > 0:
            return order_nb(
                size=np.inf,
                price=c.close[c.i, c.col],
                size_type=SizeType.TargetAmount,
                direction=Direction.LongOnly
            )
    
    return NoOrder

# Usage
sma_short = np.empty_like(close)
sma_long = np.empty_like(close)

pf = vbt.Portfolio.from_order_func(
    close,
    crossover_order_func_nb,
    pre_segment_func_nb=pre_segment_func_nb,
    pre_segment_args=(sma_short, sma_long, 10, 50),
    order_args=(sma_short, sma_long)
)
```

### Using post_segment_func_nb for Custom Metrics

```python
@njit
def post_segment_func_nb(c, returns_out):
    """Track returns at each timestamp."""
    returns_out[c.i, c.group] = c.last_return[c.group]

# Pre-allocate output array
returns_out = np.empty_like(close)

pf = vbt.Portfolio.from_order_func(
    close,
    order_func_nb,
    post_segment_func_nb=post_segment_func_nb,
    post_segment_args=(returns_out,),
    call_post_segment=True  # Ensure callback is called
)

# Access custom metrics
returns = pf.wrapper.wrap(returns_out)
sharpe = returns.vbt.returns(freq='d').sharpe_ratio()
```

Sources: [vectorbt/portfolio/base.py:520-574]()

---

## Flexible Mode (flex_simulate_nb)

### Enabling Flexible Mode

Flexible mode (`flexible=True`) allows generating multiple orders per bar and column using `flex_simulate_nb`:

```python
pf = vbt.Portfolio.from_order_func(
    close,
    flex_order_func_nb,
    flexible=True,
    max_orders=1000  # Ensure sufficient order record space
)
```

### FlexOrderContext Structure

In flexible mode, the order function receives a `FlexOrderContext` instead of `OrderContext`:

```python
@njit
def flex_order_func_nb(c, *args):
    """
    c: FlexOrderContext
    
    Can return:
    - Single Order
    - List/array of Orders  
    - NoOrder (to skip)
    """
```

### Example: Multiple Orders Per Bar

```python
from numba.typed import List

@njit
def multi_order_func_nb(c, levels):
    """Place multiple limit orders at different price levels."""
    orders = List()
    
    if c.position_now == 0:  # No position
        # Place multiple buy orders at different levels
        for level in levels:
            limit_price = c.close[c.i, c.col] * level
            orders.append(order_nb(
                size=100.0,
                price=limit_price,
                size_type=SizeType.Amount
            ))
    
    return orders if len(orders) > 0 else NoOrder

# Usage
levels = np.array([0.95, 0.96, 0.97])  # Buy at 5%, 4%, 3% below close

pf = vbt.Portfolio.from_order_func(
    close,
    multi_order_func_nb,
    levels,
    flexible=True
)
```

### Advantages of Flexible Mode

- **Multiple executions per bar**: Implement advanced order types (brackets, scaling)
- **Conditional chaining**: Execute follow-up orders based on previous fills
- **Complex strategies**: OCO (One-Cancels-Other), OSO (One-Sends-Other) patterns

**Performance Note**: Flexible mode has slightly more overhead but still leverages Numba compilation.

Sources: [vectorbt/portfolio/base.py:181-183]()

---

## Accessing Price Data and Arrays

### Using Custom Arrays

Any NumPy array can be passed to the order function via `order_args`:

```python
@njit
def indicator_strategy_nb(c, signals, indicators, threshold):
    """Use pre-computed indicators and signals."""
    if signals[c.i, c.col] and indicators[c.i, c.col] > threshold:
        return order_nb(
            size=100.0,
            price=c.close[c.i, c.col]
        )
    return NoOrder

# Pass arrays as order_args
signals = generate_signals(close)
indicators = compute_indicators(close)

pf = vbt.Portfolio.from_order_func(
    close,
    indicator_strategy_nb,
    signals, indicators, 0.5,  # Passed as order_args
)
```

### Flexible Indexing with get_elem_nb

Use `flex_select_auto_nb` for flexible indexing that handles different array shapes:

```python
from vectorbt.base.reshape_fns import flex_select_auto_nb

@njit
def flexible_indexing_nb(c, fees_arr):
    """Handle fees that might be scalar, per-column, or per-element."""
    fees = flex_select_auto_nb(fees_arr, c.i, c.col)  # Automatically selects correct index
    
    return order_nb(
        size=100.0,
        price=c.close[c.i, c.col],
        fees=fees
    )
```

Sources: [vectorbt/portfolio/base.py:537-574](), [vectorbt/base/reshape_fns.py:28-31]()

---

## Common Patterns and Best Practices

### Pattern 1: Position Sizing Based on Risk

```python
@njit
def risk_based_sizing_nb(c, signals, risk_per_trade, atr):
    """Size positions based on ATR and risk tolerance."""
    if not signals[c.i, c.col]:
        return NoOrder
    
    # Calculate position size based on risk
    current_atr = atr[c.i, c.col]
    if current_atr == 0:
        return NoOrder
    
    # Risk $X per unit of ATR
    risk_amount = c.value_now * risk_per_trade
    size = risk_amount / current_atr
    
    return order_nb(
        size=size,
        price=c.close[c.i, c.col],
        size_type=SizeType.Amount
    )
```

### Pattern 2: Pyramiding (Adding to Winning Positions)

```python
@njit
def pyramid_on_profit_nb(c, profit_threshold, add_size):
    """Add to position when in profit."""
    if c.position_now <= 0:
        return NoOrder  # Only pyramid longs
    
    # Calculate unrealized PnL
    entry_price = c.last_val_price[c.col]
    current_price = c.close[c.i, c.col]
    pnl_pct = (current_price - entry_price) / entry_price
    
    if pnl_pct > profit_threshold:
        return order_nb(
            size=add_size,
            price=current_price,
            size_type=SizeType.Amount,
            direction=Direction.LongOnly
        )
    
    return NoOrder
```

### Pattern 3: Stop Loss Implementation

```python
@njit
def stop_loss_nb(c, stop_loss_pct):
    """Exit position if loss exceeds threshold."""
    if c.position_now == 0:
        return NoOrder
    
    entry_price = c.last_val_price[c.col]
    current_price = c.close[c.i, c.col]
    
    if c.position_now > 0:  # Long position
        loss_pct = (entry_price - current_price) / entry_price
        if loss_pct > stop_loss_pct:
            # Close position
            return order_nb(
                size=0.0,
                price=current_price,
                size_type=SizeType.TargetAmount
            )
    else:  # Short position
        loss_pct = (current_price - entry_price) / entry_price
        if loss_pct > stop_loss_pct:
            return order_nb(
                size=0.0,
                price=current_price,
                size_type=SizeType.TargetAmount
            )
    
    return NoOrder
```

**Note**: For standard stop loss/take profit, consider using `Portfolio.from_signals` which has built-in support. Use `order_func_nb` for custom stop logic (e.g., time-based stops, conditional stops).

Sources: [vectorbt/portfolio/base.py:1-500]()

---

## Call Sequence and Cash Sharing

### Understanding call_seq

The `call_seq` parameter controls the order in which columns are processed within each group:

```mermaid
graph LR
    subgraph "CallSeqType Options"
        Default["CallSeqType.Default<br/>Left to right [0,1,2]"]
        Reversed["CallSeqType.Reversed<br/>Right to left [2,1,0]"]
        Random["CallSeqType.Random<br/>Random order"]
        Auto["CallSeqType.Auto<br/>By order value"]
    end
```

**With Cash Sharing:**

```python
# Group columns and enable cash sharing
pf = vbt.Portfolio.from_order_func(
    close,
    order_func_nb,
    group_by=['group1', 'group1', 'group2'],
    cash_sharing=True,
    call_seq='auto'  # Process largest orders first
)
```

### Modifying Call Sequence Dynamically

Use `pre_segment_func_nb` to modify call sequence based on runtime conditions:

```python
from vectorbt.portfolio.nb import sort_call_seq_nb

@njit
def pre_segment_func_nb(c, volatility):
    """Process most volatile assets first."""
    if c.call_seq_now is not None:
        # Sort by volatility (descending)
        for col in range(c.group_len):
            vol = volatility[c.i, c.from_col + col]
            sort_call_seq_nb(c.call_seq_now, col, vol, c.group_len)

pf = vbt.Portfolio.from_order_func(
    close,
    order_func_nb,
    pre_segment_func_nb=pre_segment_func_nb,
    pre_segment_args=(volatility_array,),
    group_by=group_by,
    cash_sharing=True,
    call_seq='default'  # Will be overridden
)
```

Sources: [vectorbt/portfolio/base.py:322-378]()

---

## Performance Considerations

### Memory Management

**Pre-allocate Output Arrays:**

```python
# Pre-allocate for custom metrics
custom_metric = np.empty((len(close), ncols), dtype=np.float64)

pf = vbt.Portfolio.from_order_func(
    close,
    order_func_nb,
    post_segment_func_nb=compute_metric_nb,
    post_segment_args=(custom_metric,)
)
```

**Avoid Large Broadcasts:**

```python
# Instead of broadcasting large arrays inside Numba
# Do it before calling from_order_func
fees_2d = np.broadcast_to(fees[:, None], close.shape)

pf = vbt.Portfolio.from_order_func(
    close,
    order_func_nb,
    fees_2d
)
```

### Numba Best Practices

**Use Scalar Types:**

```python
@njit
def good_order_func_nb(c, threshold):
    """threshold is passed as float, not array"""
    value = float(threshold)  # Ensure scalar
    # ...
```

**Avoid Python Objects:**

```python
# Bad - Don't use Python lists
@njit
def bad_func_nb(c, python_list):
    for x in python_list:  # Error!
        pass

# Good - Use NumPy arrays or typed.List
from numba.typed import List

@njit  
def good_func_nb(c, numba_list):
    for x in numba_list:  # OK
        pass
```

### Logging Performance Impact

Logging every order can significantly slow simulation:

```python
# Conditional logging
@njit
def selective_log_nb(c, log_threshold):
    """Only log large orders."""
    size = 100.0
    log_this_order = size > log_threshold
    
    return order_nb(
        size=size,
        price=c.close[c.i, c.col],
        log=log_this_order
    )
```

### Caching and Reuse

Disable caching during development, enable for production:

```python
# Development
vbt.settings.caching['enabled'] = False

# Production
vbt.settings.caching['enabled'] = True
```

Sources: [vectorbt/portfolio/base.py:512-578](), [vectorbt/_settings.py:117-139]()

---

## Debugging and Validation

### Common Issues and Solutions

**Issue 1: Order Rejected**

```python
# Enable logging to see why
@njit
def debug_order_func_nb(c):
    return order_nb(
        size=100.0,
        price=c.close[c.i, c.col],
        log=True  # Enable logging
    )

pf = vbt.Portfolio.from_order_func(close, debug_order_func_nb)

# Check rejection reasons
print(pf.logs.rejected.res_status_info.value_counts())
```

**Issue 2: State Inconsistencies**

```python
# Validate state in post_order_func_nb
@njit
def validate_state_nb(c):
    """Check state consistency after order execution."""
    if c.cash_now < 0:
        raise ValueError(f"Negative cash at i={c.i}, col={c.col}")
    
    # More validations...
```

**Issue 3: Array Indexing Errors**

```python
# Safe array access with bounds checking
@njit
def safe_order_func_nb(c, signals):
    # Check bounds
    if c.i >= signals.shape[0] or c.col >= signals.shape[1]:
        return NoOrder
    
    if signals[c.i, c.col]:
        # ...
```

Sources: [vectorbt/portfolio/nb.py:618-651]()

---

## Complete Example: Mean Reversion Strategy

```python
import numpy as np
import pandas as pd
import vectorbt as vbt
from numba import njit
from vectorbt.portfolio.nb import order_nb
from vectorbt.portfolio.enums import SizeType, Direction, NoOrder

# Generate sample data
close = pd.DataFrame({
    'AAPL': np.random.randn(1000).cumsum() + 100,
    'MSFT': np.random.randn(1000).cumsum() + 100,
}).apply(lambda x: x.abs() + 50)  # Ensure positive prices

@njit
def pre_segment_func_nb(c, sma_out, std_out, lookback):
    """Calculate SMA and standard deviation."""
    if c.i < lookback:
        return
    
    # Calculate for all columns in group
    for col in range(c.from_col, c.to_col):
        sum_val = 0.0
        for j in range(lookback):
            sum_val += c.close[c.i - j, col]
        
        mean = sum_val / lookback
        sma_out[c.i, col] = mean
        
        # Calculate standard deviation
        sum_sq = 0.0
        for j in range(lookback):
            diff = c.close[c.i - j, col] - mean
            sum_sq += diff * diff
        
        std_out[c.i, col] = np.sqrt(sum_sq / lookback)

@njit
def mean_reversion_nb(c, sma, std, entry_z, exit_z, position_size):
    """
    Enter when price is entry_z standard deviations from mean.
    Exit when price returns to exit_z standard deviations from mean.
    """
    if c.i < 1 or std[c.i, c.col] == 0:
        return NoOrder
    
    current_price = c.close[c.i, c.col]
    current_sma = sma[c.i, c.col]
    current_std = std[c.i, c.col]
    
    # Calculate z-score
    z_score = (current_price - current_sma) / current_std
    
    # Entry logic
    if c.position_now == 0:
        if z_score < -entry_z:  # Price below mean
            # Buy (mean reversion)
            return order_nb(
                size=position_size,
                price=current_price,
                size_type=SizeType.Value,
                direction=Direction.LongOnly
            )
        elif z_score > entry_z:  # Price above mean
            # Short (mean reversion)
            return order_nb(
                size=-position_size,
                price=current_price,
                size_type=SizeType.Value,
                direction=Direction.ShortOnly
            )
    
    # Exit logic
    elif c.position_now > 0:  # Long position
        if z_score > -exit_z:
            # Exit long
            return order_nb(
                size=0.0,
                price=current_price,
                size_type=SizeType.TargetAmount
            )
    
    elif c.position_now < 0:  # Short position
        if z_score < exit_z:
            # Exit short
            return order_nb(
                size=0.0,
                price=current_price,
                size_type=SizeType.TargetAmount
            )
    
    return NoOrder

# Pre-allocate indicator arrays
lookback = 20
sma = np.empty_like(close.values)
std = np.empty_like(close.values)

# Run simulation
pf = vbt.Portfolio.from_order_func(
    close,
    mean_reversion_nb,
    sma, std,                      # Indicator arrays
    2.0,                           # entry_z: Enter at 2 std devs
    0.5,                           # exit_z: Exit at 0.5 std devs
    1000.0,                        # position_size: $1000 per trade
    pre_segment_func_nb=pre_segment_func_nb,
    pre_segment_args=(sma, std, lookback),
    init_cash=10000,
    fees=0.001,
    freq='d'
)

# Analyze results
print(pf.stats())
print(f"\nTotal Trades: {pf.trades.count()}")
print(f"Win Rate: {pf.trades.win_rate()}")
pf.plot().show()
```

Sources: [vectorbt/portfolio/base.py:197-253]()

---

## Summary

`Portfolio.from_order_func` provides maximum flexibility for implementing complex trading strategies:

**Key Takeaways:**

1.  **Context Objects**: `OrderContext` provides full access to simulation state
2.  **order_nb Helper**: Simplifies order creation with sensible defaults
3.  **Callbacks**: Use pre/post callbacks for indicator calculation and metric tracking
4.  **Flexible Mode**: Enable multiple orders per bar for advanced strategies
5.  **Performance**: Pre-allocate arrays, use Numba best practices, minimize logging
6.  **Debugging**: Enable logging and use validation callbacks to troubleshoot

**When to Use:**
- State-dependent order generation
- Complex conditional logic
- Dynamic position sizing
- Custom stop/profit-taking rules
- Memory-efficient on-the-fly computation

**When Not to Use:**
- Simple signal-based strategies → Use `from_signals` instead
- Predefined order arrays → Use `from_orders` instead
- Prototype/testing → Start with higher-level methods first

For simpler use cases, start with `Portfolio.from_signals` or `Portfolio.from_orders` and migrate to `from_order_func` only when you need the additional flexibility.

Sources: [vectorbt/portfolio/base.py:1-610](), [vectorbt/portfolio/nb.py:1-1000]()

---

# Page: Extending Records and Metrics

# Extending Records and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/generic/stats_builder.py](vectorbt/generic/stats_builder.py)
- [vectorbt/records/base.py](vectorbt/records/base.py)
- [vectorbt/records/decorators.py](vectorbt/records/decorators.py)

</details>



This page covers how to create custom record types and extend the metrics system in vectorbt. Records are vectorbt's sparse, memory-efficient representation of events like trades, orders, and drawdowns. This guide explains how to subclass record classes, configure fields, and add custom metrics for performance analysis.

For creating custom indicators, see [10.1. Creating Custom Indicators](). For custom order execution logic, see [10.3. Custom Order Logic with order_func_nb](). For performance-related calculations using `ReturnsAccessor`, see [6.4. Drawdowns and Returns Analysis]().

## Records Architecture Overview

vectorbt uses a record-based system to efficiently store and analyze trading events. Records are structured NumPy arrays where each row represents an event (trade, order, drawdown, etc.) and each column represents an attribute of that event.

### Records Class Hierarchy

```mermaid
graph TB
    Configured["Configured"]
    Wrapping["Wrapping"]
    StatsBuilderMixin["StatsBuilderMixin"]
    PlotsBuilderMixin["PlotsBuilderMixin"]
    
    Records["Records"]
    
    Ranges["Ranges"]
    Orders["Orders"]
    
    Trades["Trades"]
    Drawdowns["Drawdowns"]
    
    EntryTrades["EntryTrades"]
    ExitTrades["ExitTrades"]
    Positions["Positions"]
    
    Configured --> Records
    Wrapping --> Records
    StatsBuilderMixin --> Records
    PlotsBuilderMixin --> Records
    
    Records --> Ranges
    Records --> Orders
    
    Ranges --> Trades
    Ranges --> Drawdowns
    
    Trades --> EntryTrades
    Trades --> ExitTrades
    Trades --> Positions
```

**Sources:** [vectorbt/records/base.py:444](), [vectorbt/portfolio/trades.py:605](), [vectorbt/generic/drawdowns.py:249](), [vectorbt/portfolio/orders.py:150]()

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `Records` | Base class for all record types | [vectorbt/records/base.py:444]() |
| `_field_config` | Defines record dtype and field metadata | [vectorbt/records/base.py:467-489]() |
| `_metrics` | Defines statistics computed by `stats()` | [vectorbt/generic/stats_builder.py:59]() |
| `_subplots` | Defines plots generated by `plots()` | [vectorbt/portfolio/orders.py:417]() |
| `@override_field_config` | Decorator to merge field configs | [vectorbt/records/decorators.py:20-55]() |
| `@attach_fields` | Decorator to auto-generate field accessors | [vectorbt/records/decorators.py:58-88]() |
| `StatsBuilderMixin` | Mixin providing `stats()` and metrics system | [vectorbt/generic/stats_builder.py:32]() |
| `PlotsBuilderMixin` | Mixin providing `plots()` and subplots system | [vectorbt/generic/plots_builder.py:32]() |

**Sources:** [vectorbt/records/base.py:444-865](), [vectorbt/records/decorators.py:1-202](), [vectorbt/generic/stats_builder.py:32-145](), [vectorbt/generic/plots_builder.py:32-145](), [vectorbt/portfolio/orders.py:417]()

## Field Configuration System

The field configuration system controls how record fields are stored, displayed, and accessed. Each record type defines its dtype and field settings through `_field_config`.

### Base Field Configuration

All record classes inherit from `Records`, which defines three base fields:

```mermaid
graph LR
    FieldConfig["_field_config<br/>Config object"]
    
    dtype["dtype<br/>NumPy dtype"]
    settings["settings<br/>dict"]
    
    id_field["id field<br/>record index"]
    col_field["col field<br/>column index"]
    idx_field["idx field<br/>time index"]
    
    FieldConfig --> dtype
    FieldConfig --> settings
    
    settings --> id_field
    settings --> col_field
    settings --> idx_field
    
    id_field --> name_id["name: 'id'"]
    id_field --> title_id["title: 'Id'"]
    
    col_field --> name_col["name: 'col'"]
    col_field --> title_col["title: 'Column'"]
    col_field --> mapping_col["mapping: 'columns'"]
    
    idx_field --> name_idx["name: 'idx'"]
    idx_field --> title_idx["title: 'Timestamp'"]
    idx_field --> mapping_idx["mapping: 'index'"]
```

**Sources:** [vectorbt/records/base.py:467-489]()

### Field Configuration Structure

```mermaid
graph TB
    subgraph "Field Config Dictionary"
        dtype["'dtype'<br/>NumPy structured dtype"]
        settings["'settings'<br/>Dict of field settings"]
    end
    
    subgraph "Field Settings (per field)"
        name["'name'<br/>Field name in dtype"]
        title["'title'<br/>Display name"]
        mapping["'mapping'<br/>Value mapping"]
        ignore["'ignore'<br/>Hide in readable output"]
    end
    
    settings --> name
    settings --> title
    settings --> mapping
    settings --> ignore
    
    mapping --> enum_map["Enum mapping<br/>e.g., TradeDirection"]
    mapping --> str_map["String mapping<br/>'index' or 'columns'"]
```

**Sources:** [vectorbt/records/base.py:606-627]()

### Creating Custom Field Configuration

To create a custom record type with additional fields:

**Step 1:** Define the NumPy dtype with all fields:

```python
# Example from trades.py
trade_dt = np.dtype([
    ('id', np.int64),
    ('col', np.int64),
    ('size', np.float64),
    ('entry_idx', np.int64),
    ('entry_price', np.float64),
    ('entry_fees', np.float64),
    ('exit_idx', np.int64),
    ('exit_price', np.float64),
    ('exit_fees', np.float64),
    ('pnl', np.float64),
    ('return', np.float64),
    ('direction', np.int64),
    ('status', np.int64),
    ('parent_id', np.int64)
])
```

**Step 2:** Create a `Config` object with dtype and field settings:

```python
my_field_config = Config(
    dict(
        dtype=my_custom_dt,
        settings=dict(
            # Map base 'idx' field to custom field name
            idx=dict(
                name='exit_idx'
            ),
            # Define custom field
            size=dict(
                title='Size'
            ),
            entry_idx=dict(
                title='Entry Timestamp',
                mapping='index'
            ),
            pnl=dict(
                title='PnL'
            ),
            direction=dict(
                title='Direction',
                mapping=TradeDirection  # Enum mapping
            )
        )
    ),
    readonly=True,
    as_attrs=False
)
```

**Sources:** [vectorbt/portfolio/trades.py:507-575]()

### Overriding Field Configuration

Use the `@override_field_config` decorator to merge your configuration with parent class configurations:

```python
from vectorbt.records.decorators import override_field_config

@override_field_config(my_field_config)
class MyRecords(Records):
    @property
    def field_config(self) -> Config:
        return self._field_config
```

This merges `my_field_config` on top of all base class field configs, preserving any settings not explicitly overridden.

Alternatively, set `_field_config` as a class attribute:

```python
@override_field_config
class MyRecords(Records):
    _field_config = my_field_config
    
    @property
    def field_config(self) -> Config:
        return self._field_config
```

**Sources:** [vectorbt/records/decorators.py:20-55]()

### Field Configuration Example: Orders

```mermaid
graph TB
    subgraph "orders_field_config"
        dtype_o["dtype: order_dt"]
        settings_o["settings"]
    end
    
    subgraph "order_dt Fields"
        id_o["id: int64"]
        col_o["col: int64"]
        idx_o["idx: int64"]
        size_o["size: float64"]
        price_o["price: float64"]
        fees_o["fees: float64"]
        side_o["side: int64"]
    end
    
    dtype_o --> id_o
    dtype_o --> col_o
    dtype_o --> idx_o
    dtype_o --> size_o
    dtype_o --> price_o
    dtype_o --> fees_o
    dtype_o --> side_o
    
    subgraph "Field Settings"
        id_title["id.title: 'Order Id'"]
        size_title["size.title: 'Size'"]
        price_title["price.title: 'Price'"]
        fees_title["fees.title: 'Fees'"]
        side_mapping["side.mapping: OrderSide enum"]
    end
    
    settings_o --> id_title
    settings_o --> size_title
    settings_o --> price_title
    settings_o --> fees_title
    settings_o --> side_mapping
```

**Sources:** [vectorbt/portfolio/orders.py:123-147]()

## Attaching Fields

The `@attach_fields` decorator automatically generates accessor properties and filter methods for record fields.

### Attach Fields Configuration

```python
# Example from trades.py
trades_attach_field_config = Config(
    {
        'return': dict(
            attach='returns'  # Creates .returns property
        ),
        'direction': dict(
            attach_filters=True  # Creates .long and .short properties
        ),
        'status': dict(
            attach_filters=True,  # Creates .open and .closed properties
            on_conflict='ignore'
        )
    },
    readonly=True,
    as_attrs=False
)

@attach_fields(trades_attach_field_config)
@override_field_config(trades_field_config)
class Trades(Ranges):
    ...
```

**Sources:** [vectorbt/portfolio/trades.py:577-600](), [vectorbt/portfolio/trades.py:605-609]()

### Attach Field Mechanisms

```mermaid
graph TB
    attach_fields["@attach_fields decorator"]
    
    attach_prop["'attach' key<br/>Creates property"]
    attach_filters["'attach_filters' key<br/>Creates filter properties"]
    
    field_return["Field: 'return'"]
    field_direction["Field: 'direction'"]
    field_status["Field: 'status'"]
    
    attach_fields --> attach_prop
    attach_fields --> attach_filters
    
    attach_prop --> field_return
    attach_filters --> field_direction
    attach_filters --> field_status
    
    field_return --> returns_prop["Property: .returns<br/>MappedArray"]
    
    field_direction --> long_prop["Property: .long<br/>Filtered records"]
    field_direction --> short_prop["Property: .short<br/>Filtered records"]
    
    field_status --> open_prop["Property: .open<br/>Filtered records"]
    field_status --> closed_prop["Property: .closed<br/>Filtered records"]
```

**Sources:** [vectorbt/records/decorators.py:58-88]()

### Using Attached Fields

Once attached, fields become accessible as properties:

```python
# Accessing the 'return' field as a MappedArray
trades.returns.mean()

# Using filter properties created from 'direction' field
trades.long.count()
trades.short.count()

# Using filter properties created from 'status' field
trades.open.count()
trades.closed.pnl.sum()
```

**Sources:** [vectorbt/records/decorators.py:147-152]()

## Extending Metrics

Metrics define the statistics computed by the `stats()` method. Each record class can define custom metrics through the `_metrics` class attribute, which integrates with the `StatsBuilderMixin` system.

### StatsBuilderMixin Integration

The `StatsBuilderMixin` provides the foundation for the metrics system:

```mermaid
graph TB
    StatsBuilderMixin["StatsBuilderMixin"]
    
    stats_method["stats() method"]
    metrics_prop["metrics property"]
    stats_defaults["stats_defaults property"]
    
    StatsBuilderMixin --> stats_method
    StatsBuilderMixin --> metrics_prop
    StatsBuilderMixin --> stats_defaults
    
    stats_method --> select["select metrics"]
    stats_method --> calculate["calculate values"]
    stats_method --> aggregate["aggregate by group"]
    stats_method --> format_out["format output"]
    
    metrics_prop --> _metrics["_metrics class var"]
    stats_defaults --> settings["default settings dict"]
```

**Sources:** [vectorbt/generic/stats_builder.py:32-39](), [vectorbt/generic/stats_builder.py:89-101]()

### Metrics Configuration Structure

```mermaid
graph TB
    _metrics["_metrics Config"]
    
    metric1["total_records"]
    metric2["win_rate"]
    metric3["avg_duration"]
    
    _metrics --> metric1
    _metrics --> metric2
    _metrics --> metric3
    
    subgraph "Metric Keys"
        title["title"]
        calc_func["calc_func"]
        post_calc_func["post_calc_func"]
        agg_func["agg_func"]
        tags["tags"]
        apply_to_timedelta["apply_to_timedelta"]
        check_is_not_grouped["check_is_not_grouped"]
    end
    
    metric1 --> title
    metric1 --> calc_func
    metric2 --> post_calc_func
    metric3 --> apply_to_timedelta
```

**Sources:** [vectorbt/generic/stats_builder.py:105-145]()

### Metric Configuration Keys

| Key | Type | Purpose |
|-----|------|---------|
| `title` | str | Display name in stats output |
| `calc_func` | str or callable | Method name or function to compute metric |
| `post_calc_func` | callable | Transform result after calculation |
| `agg_func` | callable or None | How to aggregate across columns |
| `tags` | str or list | Categorization tags for filtering |
| `apply_to_timedelta` | bool | Convert to timedelta if wrapper has freq |
| `check_is_not_grouped` | bool | Raise error if grouped |
| `fill_wrap_kwargs` | bool | Pass additional wrapper kwargs |

**Sources:** [vectorbt/generic/stats_builder.py:105-145]()

### Defining Custom Metrics

Metrics are defined as a `Config` dict in the `_metrics` class variable. The `metrics` property returns this config to the `StatsBuilderMixin.stats()` method:

```python
from vectorbt.utils.config import Config
import vectorbt as vbt

_metrics: tp.ClassVar[Config] = Config(
    dict(
        # Simple metric: calls self.count()
        total_records=dict(
            title='Total Records',
            calc_func='count',  # Method name as string
            tags='records'
        ),
        
        # Property chain: calls self.long.count()
        total_long_trades=dict(
            title='Total Long Trades',
            calc_func='long.count',  # Resolved via resolve_attr
            tags=['trades', 'long']
        ),
        
        # Lambda function
        start=dict(
            title='Start',
            calc_func=lambda self: self.wrapper.index[0],
            agg_func=None,  # Don't aggregate across columns
            tags='wrapper'
        ),
        
        # Post-processing to convert to percentage
        win_rate=dict(
            title='Win Rate [%]',
            calc_func='closed.win_rate',
            post_calc_func=lambda self, out, settings: out * 100,
            tags=['trades', 'closed']
        ),
        
        # Automatic timedelta conversion
        avg_duration=dict(
            title='Avg Duration',
            calc_func='duration.mean',
            apply_to_timedelta=True,  # Converts to timedelta if freq set
            tags=['trades', 'duration']
        ),
        
        # Dynamic calculation using RepEval
        max_dd=dict(
            title='Max Drawdown [%]',
            calc_func=vbt.RepEval(
                "'max_drawdown' if incl_active else 'recovered.max_drawdown'"
            ),
            post_calc_func=lambda self, out, settings: -out * 100,
            tags=vbt.RepEval(
                "['drawdowns'] if incl_active else ['drawdowns', 'recovered']"
            )
        )
    ),
    copy_kwargs=dict(copy_mode='deep')
)

@property
def metrics(self) -> Config:
    """Return metrics config for StatsBuilderMixin."""
    return self._metrics
```

**Sources:** [vectorbt/generic/stats_builder.py:59-70](), [vectorbt/generic/stats_builder.py:74-87]()

### Metric Calculation Flow

The `stats()` method from `StatsBuilderMixin` follows this execution flow:

```mermaid
graph TB
    stats_call["stats() method"]
    
    get_metrics["self.metrics property"]
    select_metrics["filter by tags/settings"]
    
    calc_func["execute calc_func"]
    resolve_method["resolve_attr(calc_func)"]
    call_method["call method on self"]
    
    post_calc["post_calc_func(out)"]
    
    wrap_result["wrap with ArrayWrapper"]
    
    agg_result["agg_func if grouped"]
    
    to_series["to pd.Series"]
    
    stats_call --> get_metrics
    get_metrics --> select_metrics
    select_metrics --> calc_func
    calc_func --> resolve_method
    resolve_method --> call_method
    call_method --> post_calc
    post_calc --> wrap_result
    wrap_result --> agg_result
    agg_result --> to_series
```

**Sources:** [vectorbt/generic/stats_builder.py:89-101]()

### Example: Trades Metrics

The `Trades` class defines comprehensive metrics for trade analysis:

```python
_metrics: tp.ClassVar[Config] = Config(
    dict(
        start=dict(
            title='Start',
            calc_func=lambda self: self.wrapper.index[0],
            agg_func=None,
            tags='wrapper'
        ),
        total_records=dict(
            title='Total Records',
            calc_func='count',
            tags='records'
        ),
        total_long_trades=dict(
            title='Total Long Trades',
            calc_func='long.count',
            tags=['trades', 'long']
        ),
        win_rate=dict(
            title='Win Rate [%]',
            calc_func='closed.win_rate',
            post_calc_func=lambda self, out, settings: out * 100,
            tags=RepEval("['trades', *incl_open_tags]")
        ),
        profit_factor=dict(
            title='Profit Factor',
            calc_func=RepEval("'profit_factor' if incl_open else 'closed.profit_factor'"),
            tags=RepEval("['trades', *incl_open_tags]")
        ),
        avg_winning_trade=dict(
            title='Avg Winning Trade [%]',
            calc_func=RepEval("'winning.returns.mean' if incl_open else 'closed.winning.returns.mean'"),
            post_calc_func=lambda self, out, settings: out * 100,
            tags=RepEval("['trades', *incl_open_tags, 'winning']")
        )
    ),
    copy_kwargs=dict(copy_mode='deep')
)
```

**Sources:** [vectorbt/portfolio/trades.py:750-902]()

## Custom Subplots

Subplots define the visualizations generated by the `plots()` method. Each subplot configuration specifies plotting parameters and the function to call.

### Subplots Configuration Structure

```python
_subplots: tp.ClassVar[Config] = Config(
    dict(
        subplot_name=dict(
            title="Subplot Title",
            yaxis_kwargs=dict(title="Y Axis"),
            plot_func='method_name',  # Method to call
            check_is_not_grouped=True,
            tags='category'
        )
    ),
    copy_kwargs=dict(copy_mode='deep')
)

@property
def subplots(self) -> Config:
    return self._subplots
```

**Sources:** [vectorbt/portfolio/orders.py:417]()

### Subplot Configuration Keys

| Key | Type | Purpose |
|-----|------|---------|
| `title` | str | Subplot title |
| `yaxis_kwargs` | dict | Y-axis configuration (e.g., title) |
| `plot_func` | str | Method name to call for plotting |
| `check_is_not_grouped` | bool | Raise error if grouped |
| `tags` | str or list | Categorization tags |

**Sources:** [vectorbt/portfolio/orders.py:417]()

### Example: Orders Subplots

The `_subplots` config defines plots accessible via the `plots()` method from `PlotsBuilderMixin`:

```python
_subplots: tp.ClassVar[Config] = Config(
    dict(
        plot=dict(
            title="Orders",
            yaxis_kwargs=dict(title="Price"),
            check_is_not_grouped=True,
            plot_func='plot',  # Calls self.plot()
            tags='orders'
        )
    ),
    copy_kwargs=dict(copy_mode='deep')
)

@property
def subplots(self) -> Config:
    """Return subplots config for PlotsBuilderMixin."""
    return self._subplots
```

**Sources:** [vectorbt/portfolio/orders.py:417]()

### Example: Trades Subplots

```python
_subplots: tp.ClassVar[Config] = Config(
    dict(
        plot=dict(
            title="Trades",
            yaxis_kwargs=dict(title="Price"),
            check_is_not_grouped=True,
            plot_func='plot',
            plot_kwargs=dict(plot_zones=False),
            tags='trades'
        ),
        plot_pnl=dict(
            title="Trade PnL",
            yaxis_kwargs=dict(title="Trade PnL"),
            check_is_not_grouped=True,
            plot_func='plot_pnl',
            tags='trades'
        )
    ),
    copy_kwargs=dict(copy_mode='deep')
)
```

**Sources:** [vectorbt/portfolio/trades.py:1272-1290]()

## Complete Example: Custom Trade Record

This example demonstrates creating a custom trade record type with additional fields and metrics.

### Step 1: Define the Data Type

```python
import numpy as np
from vectorbt.utils.config import Config
from vectorbt.portfolio.trades import Trades
from vectorbt.records.decorators import override_field_config, attach_fields

# Define custom dtype with additional fields
custom_trade_dt = np.dtype([
    # Inherit all standard trade fields
    ('id', np.int64),
    ('col', np.int64),
    ('size', np.float64),
    ('entry_idx', np.int64),
    ('entry_price', np.float64),
    ('entry_fees', np.float64),
    ('exit_idx', np.int64),
    ('exit_price', np.float64),
    ('exit_fees', np.float64),
    ('pnl', np.float64),
    ('return', np.float64),
    ('direction', np.int64),
    ('status', np.int64),
    ('parent_id', np.int64),
    # Add custom fields
    ('slippage', np.float64),
    ('commission_rate', np.float64)
])
```

### Step 2: Configure Fields

```python
custom_field_config = Config(
    dict(
        dtype=custom_trade_dt,
        settings=dict(
            # Configure custom fields
            slippage=dict(
                title='Slippage'
            ),
            commission_rate=dict(
                title='Commission Rate [%]'
            )
        )
    ),
    readonly=True,
    as_attrs=False
)

custom_attach_config = Config(
    dict(
        slippage=dict(
            attach='slippage_values'
        ),
        commission_rate=dict(
            attach='commission_rates'
        )
    ),
    readonly=True,
    as_attrs=False
)
```

### Step 3: Create Custom Class

```python
@attach_fields(custom_attach_config)
@override_field_config(custom_field_config)
class CustomTrades(Trades):
    @property
    def field_config(self) -> Config:
        return self._field_config
    
    # Add custom metrics
    _metrics: tp.ClassVar[Config] = Config(
        dict(
            # Inherit parent metrics
            **Trades._metrics.to_dict(),
            # Add custom metrics
            avg_slippage=dict(
                title='Avg Slippage',
                calc_func='slippage_values.mean',
                tags=['trades', 'slippage']
            ),
            total_slippage=dict(
                title='Total Slippage',
                calc_func='slippage_values.sum',
                tags=['trades', 'slippage']
            ),
            avg_commission_rate=dict(
                title='Avg Commission Rate [%]',
                calc_func='commission_rates.mean',
                post_calc_func=lambda self, out, settings: out * 100,
                tags=['trades', 'commission']
            ),
            slippage_to_pnl_ratio=dict(
                title='Slippage to PnL Ratio',
                calc_func=lambda self: (
                    self.slippage_values.sum() / self.pnl.sum()
                ),
                tags=['trades', 'slippage']
            )
        ),
        copy_kwargs=dict(copy_mode='deep')
    )
    
    @property
    def metrics(self) -> Config:
        return self._metrics
```

### Step 4: Use Custom Class

```python
# Create custom trades instance
wrapper = vbt.ArrayWrapper(
    index=pd.date_range('2020-01-01', periods=100, freq='D'),
    columns=['a', 'b'],
    ndim=2
)

# Assuming records_arr is populated with custom trade records
custom_trades = CustomTrades(
    wrapper=wrapper,
    records_arr=records_arr,
    close=close_prices
)

# Use attached properties
avg_slippage = custom_trades.slippage_values.mean()
avg_commission = custom_trades.commission_rates.mean()

# Get comprehensive stats including custom metrics
stats = custom_trades.stats()
# Output includes:
# - All standard trade metrics
# - Avg Slippage
# - Total Slippage
# - Avg Commission Rate [%]
# - Slippage to PnL Ratio
```

**Sources:** [vectorbt/portfolio/trades.py:605-609](), [vectorbt/portfolio/trades.py:750-902](), [vectorbt/records/decorators.py:20-55]()

## Stats Defaults and Settings

Records classes can define default settings for the `stats()` method through the `stats_defaults` property.

### Defining Stats Defaults

```python
@property
def stats_defaults(self) -> tp.Kwargs:
    """Defaults for stats().
    
    Merges parent defaults with settings from vectorbt._settings.settings.
    """
    from vectorbt._settings import settings
    my_stats_cfg = settings['my_records']['stats']
    
    return merge_dicts(
        ParentClass.stats_defaults.__get__(self),
        my_stats_cfg
    )
```

**Sources:** [vectorbt/generic/stats_builder.py:49-57]()

### Using Settings in Metrics

Metrics can access settings passed to `stats()` through the `settings` parameter in `post_calc_func`:

```python
dict(
    title='Win Rate [%]',
    calc_func='closed.win_rate',
    post_calc_func=lambda self, out, settings: (
        out * 100 if settings.get('as_percentage', True) else out
    ),
    tags=['trades']
)
```

Settings can also control which calculation path to use with `RepEval`:

```python
dict(
    title='Max Drawdown [%]',
    calc_func=RepEval(
        "'max_drawdown' if incl_active else 'recovered.max_drawdown'"
    ),
    tags=RepEval(
        "['drawdowns'] if incl_active else ['drawdowns', 'recovered']"
    )
)
```

The `incl_active` setting is resolved at runtime based on what's passed to `stats()`.

**Sources:** [vectorbt/generic/stats_builder.py:130-132]()

## Documentation Generation

vectorbt provides utilities to automatically generate documentation for custom record types.

### Documenting Field Config

```python
# Override field config documentation
MyRecords.override_field_config_doc(__pdoc__)

# This generates documentation like:
"""Field config of MyRecords.

```json
{
    "dtype": "...",
    "settings": {
        "id": {"name": "id", "title": "Id"},
        ...
    }
}
```
"""
```

**Sources:** [vectorbt/records/base.py:855-865]()

### Documenting Metrics

```python
# Override metrics documentation
MyRecords.override_metrics_doc(__pdoc__)

# This generates documentation listing all available metrics
```

**Sources:** [vectorbt/records/base.py:865]()

### Documenting Subplots

```python
# Override subplots documentation
MyRecords.override_subplots_doc(__pdoc__)

# This generates documentation listing all available subplots
```

**Sources:** [vectorbt/records/base.py:865]()

## Integration with Existing Systems

Custom record types integrate seamlessly with vectorbt's existing infrastructure.

### Integration Points

```mermaid
graph TB
    CustomRecords["Custom Records Class"]
    
    wrapper["ArrayWrapper<br/>Index/column metadata"]
    col_mapper["ColumnMapper<br/>Column mapping"]
    mapped_array["MappedArray<br/>Field accessors"]
    
    stats["StatsBuilderMixin<br/>stats() method"]
    plots["PlotsBuilderMixin<br/>plots() method"]
    
    indexing["Pandas indexing<br/>via []"]
    grouping["Grouping<br/>via group_by"]
    filtering["Filtering<br/>via apply_mask()"]
    
    CustomRecords --> wrapper
    CustomRecords --> col_mapper
    CustomRecords --> mapped_array
    CustomRecords --> stats
    CustomRecords --> plots
    CustomRecords --> indexing
    CustomRecords --> grouping
    CustomRecords --> filtering
```

**Sources:** [vectorbt/records/base.py:444-865]()

### Working with Portfolio

Custom record types can be integrated into `Portfolio` simulations by returning them from custom processing:

```python
# In a Portfolio subclass
def my_custom_trades(self):
    # Get standard trades
    trades_records = get_trades_from_orders(self.orders.values)
    
    # Add custom fields
    custom_records = add_custom_fields(trades_records)
    
    # Return as custom type
    return CustomTrades(
        self.wrapper,
        custom_records,
        close=self.close
    )
```

**Sources:** [vectorbt/portfolio/trades.py:1103-1175]()

---

# Page: Performance Optimization Techniques

# Performance Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/BENCHMARKS.md](benchmarks/BENCHMARKS.md)
- [benchmarks/bench_matrix.py](benchmarks/bench_matrix.py)
- [rust/src/lib.rs](rust/src/lib.rs)
- [vectorbt/_engine.py](vectorbt/_engine.py)
- [vectorbt/generic/__init__.py](vectorbt/generic/__init__.py)
- [vectorbt/generic/enums.py](vectorbt/generic/enums.py)
- [vectorbt/generic/splitters.py](vectorbt/generic/splitters.py)
- [vectorbt/indicators/dispatch.py](vectorbt/indicators/dispatch.py)
- [vectorbt/labels/dispatch.py](vectorbt/labels/dispatch.py)
- [vectorbt/utils/params.py](vectorbt/utils/params.py)

</details>



This page covers the techniques available in vectorbt to reduce computation time and memory usage when running backtests at scale — particularly large parameter sweeps across many indicator configurations. It focuses on four main areas: deduplication of repeated parameter computations (`run_unique`), user-defined computation caching (`cache_func`), parallel execution (`use_ray`), and the property/method caching subsystem (`cached_property`, `cached_method`).

For background on how `IndicatorFactory` and `run_pipeline` work in general, see [IndicatorFactory System](#3.1). For how `Portfolio.from_order_func` and Numba callback performance fit into portfolio simulation, see [Order Execution Engine](#5.2).

---

## Optimization Layers Overview

The diagram below shows the three levels at which vectorbt can accelerate computation, and the code constructs that govern each level.

**Optimization layer map**

```mermaid
graph TD
    A["User calls indicator.run()"] --> B["run_pipeline\n(indicators/factory.py)"]
    B --> C["run_unique?\nDeduplicate params"]
    C -->|"Yes"| D["Compute unique combos only"]
    C -->|"No"| E["Compute all combos"]
    D --> F["cache_func?\nPrecompute shared state"]
    E --> F
    F -->|"Yes"| G["cache_func_nb runs once\nResult passed to apply_func_nb"]
    F -->|"No"| H["apply_func_nb\nruns per combination"]
    G --> H
    H --> I["numba_loop=True?\nloop in Numba JIT"]
    H --> J["use_ray=True?\nDistribute via Ray"]
    I --> K["Output arrays assembled"]
    J --> K
    K --> L["return_raw / use_raw\nRaw output reuse"]
```

Sources: [vectorbt/indicators/factory.py:797-948]()

---

## Engine Selection: Numba vs. Rust

`vectorbt` offers a dual-engine architecture, allowing computations to be performed either by Numba-compiled Python code or by a Rust extension (`vectorbt-rust`). The choice of engine can significantly impact performance.

### How Engine Selection Works

The `engine` parameter, typically found in `vbt.settings.engine` or as an argument to specific functions, controls which backend is used.
- `'auto'` (default): `vectorbt` attempts to use the Rust engine if available and compatible. If not, it falls back to Numba.
- `'numba'`: Forces the use of the Numba engine.
- `'rust'`: Forces the use of the Rust engine. If Rust is not available or compatible, an error is raised.

The `resolve_engine` function ([vectorbt/_engine.py:344-370]()) determines the active engine based on the provided `engine` argument and the `supports_rust` check. The `is_rust_available` function ([vectorbt/_engine.py:51-75]()) checks for the presence and version compatibility of the `vectorbt-rust` package.

Many functions, such as those in `vectorbt.labels.dispatch` ([vectorbt/labels/dispatch.py:21-28]()) and `vectorbt.indicators.dispatch` ([vectorbt/indicators/dispatch.py:26-32]()), use this dispatch mechanism.

### Rust Compatibility Checks

Before dispatching to Rust, `vectorbt` performs various compatibility checks using `RustSupport` objects ([vectorbt/_engine.py:30-49]()). These checks ensure that input types, shapes, and values are suitable for the Rust kernels.
- `array_compatible_with_rust` ([vectorbt/_engine.py:107-124]()): Checks if a NumPy array can be safely cast to the required Rust dtype (e.g., `np.float64`).
- `exact_array_compatible_with_rust` ([vectorbt/_engine.py:127-135]()): Ensures an array has the exact dtype for mutable arguments.
- `non_neg_int_compatible_with_rust` ([vectorbt/_engine.py:100-104]()): Verifies integer parameters are non-negative.
- `flex_array_compatible_with_rust` ([vectorbt/_engine.py:185-200]()): Checks compatibility for flexible arrays.
- `combine_rust_support` ([vectorbt/_engine.py:88-97]()): Aggregates multiple `RustSupport` results, returning the first `False` result if any check fails.

If a conversion is needed, `prepare_array_for_rust` ([vectorbt/_engine.py:138-150]()) or `prepare_flex_array_for_rust` ([vectorbt/_engine.py:153-168]()) will perform the necessary type casting.

### Performance Benchmarks

The `benchmarks/` directory contains scripts to compare Numba and Rust performance. `bench_matrix.py` ([benchmarks/bench_matrix.py:1-342]()) runs `bench_engine.py` across various configurations and generates markdown tables like `benchmarks/BENCHMARKS.md` ([benchmarks/BENCHMARKS.md:1-235]()).

**Rust vs Numba Speedup Matrix Example** ([benchmarks/BENCHMARKS.md:1-62]()):

| Function | 100x1 | 1Kx1 | 10Kx1 | 100Kx1 | 100x10 | 1Kx10 | 10Kx10 | 100Kx10 | 1Kx100 | 10Kx100 |
|---|---|---|---|---|---|---|---|---|---|---|
| `generic.shuffle_1d` | 3.23x | 2.18x | 2.18x | 2.11x | 2.80x | 1.83x | 2.00x | 1.95x | 1.85x | 1.94x |
| `generic.set_by_mask_mult` | 1.64x | 2.25x | 2.38x | 2.49x | 2.40x | 3.11x | 4.04x | 2.93x | 4.25x | 8.44x |
| `generic.fillna` | 2.00x | 2.64x | 3.49x | 4.77x | 2.15x | 3.00x | 3.66x | 2.77x | 3.11x | 5.39x |
| `generic.fshift` | 1.86x | 2.40x | 3.02x | 2.55x | 2.92x | 2.45x | 6.87x | 3.80x | 9.42x | 10.45x |
| `generic.rolling_mean` | 0.86x | 0.43x | 0.30x | 0.36x | 2.30x | 1.82x | 1.02x | 0.79x | 1.19x | 0.76x |

As shown, Rust often provides significant speedups, especially for larger array sizes and certain operations. However, for some functions or smaller inputs, Numba might be faster or comparable.

Sources: [vectorbt/_engine.py:1-370](), [vectorbt/labels/dispatch.py:21-28](), [vectorbt/indicators/dispatch.py:26-32](), [benchmarks/bench_matrix.py:1-342](), [benchmarks/BENCHMARKS.md:1-62]()

---

## `run_unique`: Deduplicating Parameter Combinations

When the same parameter value appears multiple times in the input list (common in `run_combs`), the indicator would normally recompute the same result for each occurrence. The `run_unique` flag, accepted by the generated `run` method of any indicator class, eliminates this by computing each unique combination exactly once and reusing the result.

### How it works

When `run_unique=True`, `run_pipeline` first extracts the set of unique parameter combinations from the full parameter list, computes results only for those unique combinations (as a "raw" output), and then assembles the final output by selecting from those results.

**Benchmark from the codebase** ([vectorbt/indicators/factory.py:841-845]()):

| Mode | Time |
|---|---|
| `run_unique=False` with 1000 repeated `window=2` | 73.4 ms |
| `run_unique=True` with 1000 repeated `window=2` | 8.99 ms |

### When to enable or disable

| Condition | Recommendation |
|---|---|
| Input arrays have few columns, many repeated param values | Enable `run_unique=True` |
| Input arrays are very wide | Disable — memory overhead of tiling |
| Identical params can yield different results (e.g. random seed effects) | Disable |
| Requesting `return_raw=True`, `return_cache=True`, or extra outputs | Disable |

The `run_unique` flag defaults to `False` and must be explicitly passed to `run()`.

Sources: [vectorbt/indicators/factory.py:797-853]()

---

## Raw Output Reuse: `return_raw` and `use_raw`

Rather than committing to a fixed set of unique parameters, you can capture the raw computation result and reuse it across multiple subsequent calls.

- **`return_raw=True`**: Instead of building the final pandas output, `run()` returns a raw tuple `(output_arrays, param_combos, n_input_cols, extra_outputs)`.
- **`use_raw=raw`**: Pass a previously captured raw tuple. The pipeline skips computation entirely and selects from the stored results.

The raw tuple format is a 4-element tuple: the list of raw output arrays, the list of zipped parameter combinations, the number of input columns, and any extra objects returned by the function.

```python
raw = vbt.MA.run(price, 2, [False, True], return_raw=True)
# -> ([array(...)], [(2, False), (2, True)], 2, [])

vbt.MA.run(price, 2, True, use_raw=raw).ma
# -> Uses precomputed result without calling the calculation function
```

Sources: [vectorbt/indicators/factory.py:797-835]()

---

## `cache_func`: Shared Precomputation Across Parameter Combinations

`run_unique` avoids running the same parameter combination twice, but cannot avoid redundant sub-computations shared across *different* combinations. For this, `IndicatorFactory.from_apply_func` accepts a `cache_func` argument.

### Mechanics

The `cache_func` (or `cache_func_nb` for Numba) receives the input array(s) and the *full lists* of each parameter (one element per unique combination). It is called **once per `run()` invocation** and its return value is passed as the final positional argument to `apply_func_nb` for every combination.

**Flow diagram for `cache_func`**:

```mermaid
sequenceDiagram
    participant "run_pipeline" as run_pipeline
    participant "cache_func_nb" as cache_func_nb
    participant "apply_func_nb" as apply_func_nb

    "run_pipeline"->"cache_func_nb": price, ws1_list, ws2_list
    "cache_func_nb"-->"run_pipeline": cache_dict (typed Dict)
    loop "for each param combination"
        "run_pipeline"->"apply_func_nb": price, w1, w2, cache_dict
        "apply_func_nb"-->"run_pipeline": output array
    end
```

**Benchmark** ([vectorbt/indicators/factory.py:893-946]()):

| Approach | Time for 998 combinations |
|---|---|
| No `cache_func`, `run_unique` enabled | 264 ms |
| With `cache_func_nb` | 145 ms |
| With `cache_func_nb` + `use_cache` (precomputed externally) | 30.1 ms |

### External cache reuse: `return_cache` and `use_cache`

Similar to `return_raw`, you can extract and reuse the cache object:

- `return_cache=True`: returns the cache object produced by `cache_func`.
- `use_cache=cache`: skips calling `cache_func` and uses the provided object directly.

This is especially powerful when sweeping a parameter grid in stages — compute the cache once for a wide parameter space, then run subsets against it without rerunning the expensive setup.

Sources: [vectorbt/indicators/factory.py:855-948]()

---

## `numba_loop`: Running the Apply Loop Inside Numba

By default, `from_apply_func` uses a Python-level loop over parameter combinations, calling the Numba function once per combination and concatenating results. When `numba_loop=True`, the loop itself is compiled into a Numba JIT function using `apply_and_concat_one_nb` from `vectorbt/base/combine_fns.py`.

This is beneficial when:
- The number of parameter combinations is very large.
- Each individual call to `apply_func_nb` is very fast (high loop overhead relative to work per iteration).
- The input has few columns (so tiling is cheap).

The `numba_loop=True` flag is passed to `from_apply_func`. It requires the `apply_func` to be Numba-compiled (`@njit`).

Tests confirming this pattern: [tests/test_indicators.py:289-332]()

Sources: [vectorbt/indicators/factory.py:1-50](), [tests/test_indicators.py:335-347]()

---

## `use_ray`: Parallel Execution via Ray

When `use_ray=True` is passed to `run()`, the per-combination apply loop is distributed across Ray workers instead of running sequentially. This is a drop-in replacement for the default loop and produces identical results.

Enabling conditions:
- The `ray` package must be installed and initialized (`ray.init()`).
- Works with both Python-level and Numba apply functions.
- Most effective when each parameter combination is expensive to compute (i.e., high compute-to-overhead ratio).

**Test usage** ([tests/test_indicators.py:335-347]()):
```python
F.from_apply_func(apply_func, var_args=True).run(ts, np.arange(10), 10, b=100)
# vs.
F.from_apply_func(apply_func, var_args=True).run(ts, np.arange(10), 10, b=100, use_ray=True)
# Both produce identical output
```

Ray is initialized with `ray.init(local_mode=True, num_cpus=1)` in test setup to prevent spawning actual workers during test runs.

Sources: [tests/test_indicators.py:335-347]()

---

## Chunked Splitting

For very large datasets or complex simulations, processing the entire dataset at once can be memory-intensive or slow. `vectorbt` provides splitting utilities in `vectorbt.generic.splitters` ([vectorbt/generic/splitters.py:1-267]()) to process data in chunks.

The `RangeSplitter` class ([vectorbt/generic/splitters.py:109-267]()) allows splitting a dataset into multiple ranges based on length or explicit start/end indices. This can be used to perform backtests on smaller, manageable segments of data.

For example, `split_ranges_into_sets` ([vectorbt/generic/splitters.py:22-96]()) can divide a range into training, validation, and test sets, or simply into smaller, sequential chunks.

```python
import vectorbt as vbt
import numpy as np

# Example: Split a 100-element array into 10-element chunks
splitter = vbt.RangeSplitter()
data = np.arange(100)
for i, (chunk_indices,) in enumerate(splitter.split(data, range_len=10)):
    print(f"Chunk {i}: {data[chunk_indices]}")
```

This technique is particularly useful for walk-forward optimization or when memory constraints prevent loading the entire dataset into memory for a single backtest.

Sources: [vectorbt/generic/splitters.py:1-267]()

---

## Memory-Efficient Flexible Arrays

When a parameter is an array (e.g., a per-element threshold), fully materializing the broadcast product of inputs and parameters can be expensive in memory. vectorbt provides *flexible broadcasting* to avoid this.

### Standard vs. Flexible Broadcasting

| Mode | `param_settings` | Memory | Access Pattern |
|---|---|---|---|
| Standard (`bc_to_input=True`) | Full materialization | High | Direct indexing |
| Flexible (`keep_raw=True` in `broadcast_kwargs`) | Original shape preserved | Low | `flex_select_auto_nb` |

### Flexible broadcasting setup

Two convenience config dicts are defined in `vectorbt/indicators/configs.py`:
- `flex_col_param_config`: for parameters that vary per column.
- `flex_elem_param_config`: for parameters that vary per element.

When using these, the apply function must also accept the `flex_2d` flag (enabled via `pass_flex_2d=True` in `from_apply_func`) and use `flex_select_auto_nb` from `vectorbt/base/reshape_fns.py` to access parameter values:

```python
_window = flex_select_auto_nb(window, 0, col, flex_2d)
_lower  = flex_select_auto_nb(lower, i, col, flex_2d)
```

This lets a parameter be passed as a scalar, 1-D array, or 2-D array without needing to materialize it at input shape × number of combinations.

Sources: [vectorbt/indicators/factory.py:381-445]()

---

## The Caching Subsystem

Separate from indicator-specific caching, vectorbt has a general-purpose caching system for `cached_property` and `cached_method` decorators. These are used extensively throughout the library (e.g., on `Portfolio`, `Records`, `ArrayWrapper` accessors).

**Caching subsystem architecture**

```mermaid
graph TD
    A["Object attribute access\nor method call"] --> B["cached_property.__get__\nor cached_method wrapper\n(decorators.py)"]
    B --> C["should_cache(func_name, instance, **flags)\n(decorators.py:126)"]
    C --> D["Read vbt.settings.caching\n(enabled, whitelist, blacklist)"]
    D --> E["Evaluate CacheCondition\nranks for each entry"]
    E --> F{"white_rank vs black_rank"}
    F -->|"white_rank < black_rank"| G["Enable caching\nStore in instance.__dict__"]
    F -->|"black_rank < white_rank"| H["Disable caching\nCall function directly"]
    F -->|"Equal (no match)"| I["Use settings.caching.enabled\nglobal flag"]
    G --> J["Return cached value"]
    H --> K["Return computed value"]
    I --> J
    I --> K
```

Sources: [vectorbt/utils/decorators.py:104-340]()

### `cached_property`

Defined in `vectorbt/utils/decorators.py` ([vectorbt/utils/decorators.py:294-342]()), `cached_property` behaves like `functools.cached_property` but:
- Does **not** replace the descriptor — the cache can be cleared without losing the property.
- Calls `should_cache` before caching; if it returns `False`, the function runs on every access.
- Stores the cached value in `instance.__dict__` under the key `'__cached_' + name`.
- Thread-safe via `RLock`.
- Cache can be cleared with `cached_property.clear_cache(instance)`.

### `cached_method`

`cached_method` ([vectorbt/utils/decorators.py:397-460]()) wraps a method with `functools.lru_cache`. It:
- Respects the same `should_cache` mechanism.
- Skips caching if any argument is non-hashable.
- Accepts `maxsize` and `typed` flags.
- Cache is per-instance (stored in `instance.__dict__`).

### `CacheCondition` and `should_cache`

The `should_cache` function ([vectorbt/utils/decorators.py:126-288]()) implements a ranked condition system. Each entry in `vbt.settings.caching.whitelist` and `vbt.settings.caching.blacklist` is a `CacheCondition` named tuple.

**Condition fields and rank priority** ([vectorbt/utils/decorators.py:126-145]()):

| Rank | Condition keys |
|---|---|
| 0 | `instance` + `func` |
| 1 | `instance` + `flags` |
| 2 | `instance` |
| 3 | `cls` + `func` |
| 4 | `cls` + `flags` |
| 5 | `cls` |
| 6 | `base_cls` + `func` |
| 7 | `base_cls` + `flags` |
| 8 | `base_cls` |
| 9 | `func` + `flags` |
| 10 | `func` |
| 11 | `flags` |

The condition with the **lowest rank** wins. If both whitelist and blacklist match with the same rank, the global `enabled` flag decides.

### Configuring the caching system

```python
import vectorbt as vbt
from vectorbt.utils.decorators import CacheCondition

# Disable all caching globally
vbt.settings.caching['enabled'] = False

# Disable caching for a specific class
vbt.settings.caching['blacklist'].append(
    CacheCondition(cls='Portfolio')
)

# Enable caching only for a specific method name across all instances
vbt.settings.caching['whitelist'].append(
    CacheCondition(func='total_return')
)

# Reset to defaults
vbt.settings.reset()
```

Sources: [vectorbt/utils/decorators.py:104-460]()

---

## Numba `cache=True` on Compiled Functions

All Numba-compiled functions in vectorbt use `@njit(cache=True)`, as seen throughout `vectorbt/generic/nb.py` ([vectorbt/generic/nb.py:41-52]()). This stores compiled machine code to disk so the JIT compilation cost is paid only once across Python sessions, not on every import.

This is a passive optimization requiring no user action, but it has one implication: if you modify a Numba function in a custom project, the cached bytecode may be stale. Delete the `__pycache__` directory or set `NUMBA_CACHE_DIR` to force recompilation.

Sources: [vectorbt/generic/nb.py:41-52]()

---

## Summary: Choosing the Right Technique

```mermaid
flowchart TD
    Q0{"Need maximum performance?"} -->|"Yes"| A0["Set engine='rust' (if available)"]
    Q0 -->|"No"| Q1

    Q1{"Repeated parameter\nvalues in your sweep?"} -->|"Yes"| A["Set run_unique=True"]
    Q1 -->|"No"| Q2

    Q2{"Expensive sub-computation\nshared across combinations?"} -->|"Yes"| B["Implement cache_func_nb\npass to from_apply_func"]
    Q2 -->|"No"| Q3

    B --> Q2b{"Want to reuse cache\nacross multiple run() calls?"}
    Q2b -->|"Yes"| C["Use return_cache=True\nthen use_cache=cache"]
    Q2b -->|"No"| Q3

    Q3{"Many combinations,\neach cheap to compute?"} -->|"Yes"| D["Set numba_loop=True\n(requires @njit apply_func)"]
    Q3 -->|"No, each is expensive"| E["Consider use_ray=True\n(requires ray install)"]

    Q3 --> Q4{"Passing large\nper-element params?"} -->|"Yes"| F["Use flex_col_param_config\nor flex_elem_param_config\nwith flex_select_auto_nb"]

    Q4 --> Q5{"Dataset too large for memory\nor needs walk-forward?"} -->|"Yes"| G_split["Use RangeSplitter for chunked processing"]

    G{"Repeated property\naccess on same object?"} -->|"Yes"| H["Ensure cached_property\nor cached_method is enabled\nvia vbt.settings.caching"]
```

| Technique | Where | Key argument/flag |
|---|---|---|
| Engine selection | `vbt.settings.engine` or function `engine` arg | `'auto'`, `'numba'`, `'rust'` |
| Parameter deduplication | `IndicatorFactory.run()` | `run_unique=True` |
| Raw output reuse | `IndicatorFactory.run()` | `return_raw=True`, `use_raw=raw` |
| Shared precomputation | `IndicatorFactory.from_apply_func()` | `cache_func=cache_func_nb` |
| External cache reuse | `IndicatorFactory.run()` | `return_cache=True`, `use_cache=cache` |
| Numba apply loop | `IndicatorFactory.from_apply_func()` | `numba_loop=True` |
| Parallel execution | `IndicatorFactory.run()` | `use_ray=True` |
| Chunked splitting | `vectorbt.generic.splitters` | `RangeSplitter` |
| Flexible parameter broadcasting | `IndicatorFactory.from_apply_func()` | `flex_col_param_config`, `flex_elem_param_config` |
| Property/method result caching | `vbt.settings.caching` | `enabled`, `whitelist`, `blacklist` |
| Numba compile cache | All `@njit` functions | `cache=True` (automatic) |

Sources: [vectorbt/_engine.py:1-370](), [vectorbt/indicators/factory.py:797-948](), [vectorbt/utils/decorators.py:104-460](), [vectorbt/generic/nb.py:41-52](), [tests/test_indicators.py:335-347](), [vectorbt/generic/splitters.py:1-267]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [rust/pyproject.toml](rust/pyproject.toml)
- [tests/conftest.py](tests/conftest.py)

</details>



This section provides reference material for the vectorbt project's infrastructure: how the package is built and distributed, how the test suite is organized, and how the documentation is generated. It is intended for contributors and maintainers who need to understand the project tooling rather than the library's analytical features.

- For library usage, data acquisition, indicators, and portfolio simulation, see the pages under sections 2–6.
- For advanced extension patterns (custom indicators, custom order logic), see section [Advanced Topics](#10).

---

## Scope of This Section

| Sub-page | Covers |
|---|---|
| [Testing Framework](#11.1) | Test file layout, test runner configuration, how to execute the suite |
| [Packaging, Build, and CI/CD](#11.2) | `pyproject.toml`, optional dependency groups, versioning, `MANIFEST.in`, Dockerfile, GitHub Actions |
| [Documentation System](#11.3) | MkDocs setup, templates, CSS, how to build and serve docs locally |
| [Type System and Utility Modules](#11.4) | `_typing.py` and the `utils/` package |

---

## Repository-Level Artefacts

The files that govern build, distribution, and documentation live at the repository root and in a small set of top-level directories. None of these files are part of the importable `vectorbt` package itself.

**Key top-level files**

| File | Role |
|---|---|
| `pyproject.toml` | PEP 517/518 build manifest; declares metadata, dependencies, optional extras, and tool configuration |
| `rust/pyproject.toml` | Build configuration for the `vectorbt-rust` extension using `maturin` |
| `MANIFEST.in` | Controls which paths are excluded from source distributions (prunes the `docs/` directory) |
| `mkdocs.yml` | MkDocs site configuration (navigation, plugins, theme) |
| `vectorbt/_version.py` | Single source of truth for the package version string |
| `.github/workflows/` | Contains GitHub Actions workflows for CI/CD |
| `Dockerfile` | Defines the Docker image for the project |

Sources: [pyproject.toml:1-97](), [rust/pyproject.toml:1-37](), [MANIFEST.in:1-1](), [.github/workflows/tests.yml:1-78]()

---

## Package Identity and Metadata

**Package declaration diagram**

```mermaid
graph TD
    pyproject["pyproject.toml"]
    rust_pyproject["rust/pyproject.toml"]
    build_system["build-system\nsetuptools>=83.0"]
    rust_build_system["build-system\nmaturin>=1.14,<2.0"]
    meta["project metadata\nname: vectorbt\npython: >=3.11,<3.15"]
    rust_meta["project metadata\nname: vectorbt-rust\npython: >=3.11,<3.15"]
    version["dynamic version\nvectorbt._version.__version__"]
    rust_version["static version\n1.1.0"]
    pkgfind["packages.find\ninclude: vectorbt*"]
    pkgdata["package-data\nvectorbt/templates/*.json"]

    pyproject --> build_system
    pyproject --> meta
    meta --> version
    pyproject --> pkgfind
    pyproject --> pkgdata

    rust_pyproject --> rust_build_system
    rust_pyproject --> rust_meta
    rust_meta --> rust_version
```

Sources: [pyproject.toml:1-97](), [rust/pyproject.toml:1-37]()

The `name`, `description`, `authors`, and `classifiers` fields in [pyproject.toml:5-28]() provide the metadata published to PyPI for the main `vectorbt` package. The `version` field is declared `dynamic` and resolved at build time from `vectorbt._version.__version__` via the `[tool.setuptools.dynamic]` table at [pyproject.toml:91-92]().

For the Rust extension, `rust/pyproject.toml` defines its own metadata, including `name = "vectorbt-rust"` and a static `version = "1.1.0"` [rust/pyproject.toml:6-7]().

Package discovery for `vectorbt` is configured at [pyproject.toml:94-95]() with a glob `vectorbt*`, meaning all sub-packages under the `vectorbt` namespace are included automatically. JSON template files under `vectorbt/templates/` are bundled as non-Python package data ([pyproject.toml:97-98]()).

---

## Core and Optional Dependencies

The `[project.dependencies]` table ([pyproject.toml:29-47]()) lists the packages that are always installed with `vectorbt`. The `[project.optional-dependencies]` table ([pyproject.toml:49-86]()) defines several named extras.

### Core Dependencies

| Package | Minimum Version | Purpose |
|---|---|---|
| `numpy` | `>=2.4.6` | Array operations |
| `pandas` | `>=3.0.3,<4.0` | Series/DataFrame layer |
| `numba` | `>=0.66` | JIT compilation |
| `plotly` | `>=4.12.0` | Interactive charts |
| `scipy` | — | Statistical functions |
| `matplotlib` | — | Static charts |
| `ipywidgets` | `>=7.0.0` | Notebook widgets |
| `anywidget` | — | Custom widget protocol |
| `scikit-learn` | — | ML utilities |
| `schedule` | — | Task scheduling |
| `dill` | — | Extended serialization |
| `tqdm` | — | Progress bars |
| `dateparser` | — | Human-readable date parsing |
| `imageio` | — | GIF/image export |
| `requests` | — | HTTP data fetching |
| `pytz` | — | Timezone handling |
| `mypy_extensions` | — | Type annotation helpers |

Sources: [pyproject.toml:29-47]()

### Optional Dependency Extras

```mermaid
graph LR
    core["core install\npip install vectorbt"]
    rust["rust\npip install vectorbt[rust]"]
    full["full\npip install vectorbt[full]"]
    test["test\npip install vectorbt[test]"]
    test_rust["test-rust\npip install vectorbt[test-rust]"]
    docs["docs\npip install vectorbt[docs]"]
    all["all\npip install vectorbt[all]"]

    core -->|"adds vectorbt-rust==1.1.0"| rust
    core -->|"adds TA-Lib, yfinance, ccxt, etc."| full
    core -->|"adds pytest, pytest-cov, etc."| test
    test -->|"adds maturin>=1.14,<2.0"| test_rust
    core -->|"adds mkdocs-material, mako, etc."| docs
    all -->|"combines rust, full, test, docs"| all
```

Sources: [pyproject.toml:49-86]()

| Extra | Key Packages Added | Use Case |
|---|---|---|
| `rust` | `vectorbt-rust==1.1.0` | Enables the Rust compute engine |
| `full` | `TA-Lib`, `yfinance`, `python-binance`, `ccxt`, `alpaca-py`, `ray`, `ta`, `pandas-ta-classic`, `python-telegram-bot`, `quantstats` | Full feature set including various data connectors and third-party indicator libraries |
| `test` | `pytest`, `pytest-cov`, `pytest-xdist`, `codecov` | Running the test suite with coverage reporting |
| `test-rust` | `vectorbt[test]`, `maturin>=1.14,<2.0` | Running tests for the Rust engine, requires `maturin` for building the Rust extension |
| `docs` | `mkdocs-material`, `mkdocs-minify-plugin`, `ruamel.yaml`, `mako` | Building the documentation site |
| `all` | `vectorbt[rust]`, `vectorbt[full]`, `vectorbt[test]`, `vectorbt[docs]` | Installs all optional dependencies |

The `test-rust` extra is specifically designed for testing the Rust engine, as it includes `maturin` for building the `vectorbt-rust` extension locally during CI or development.

---

## Source Distribution Control

[MANIFEST.in:1-1]() contains a single directive:

```
prune docs
```

This instructs `setuptools` to exclude the `docs/` directory from source distribution archives (`.tar.gz`). All other paths discovered by `packages.find` are included by default. The effect is that documentation source files are not shipped to PyPI but remain in the Git repository.

Sources: [MANIFEST.in:1-1]()

---

## Infrastructure Relationships

The following diagram maps the project's infrastructure concerns to the concrete files and sub-packages that implement them.

```mermaid
graph TD
    subgraph "Build and Distribution"
        pyproject["pyproject.toml"]
        rust_pyproject["rust/pyproject.toml"]
        manifest["MANIFEST.in"]
        versionmod["vectorbt/_version.py"]
        pyproject -->|"reads version from"| versionmod
        manifest -->|"prunes docs/ from sdist"| pyproject
        pyproject -->|"defines optional dependency"| rust_pyproject
    end

    subgraph "Test Infrastructure"
        test_extra["[test] extra\npytest, pytest-cov\npytest-xdist, codecov"]
        test_rust_extra["[test-rust] extra\nmaturin"]
        tests_dir["tests/\n*.py, conftest.py"]
        github_actions_tests[".github/workflows/tests.yml"]

        test_extra -->|"drives"| tests_dir
        test_rust_extra -->|"builds and tests Rust engine"| tests_dir
        github_actions_tests -->|"runs tests with"| test_extra
        github_actions_tests -->|"runs Rust tests with"| test_rust_extra
    end

    subgraph "Documentation Infrastructure"
        docs_extra["[docs] extra\nmkdocs-material\nmkdocs-minify-plugin\nruamel.yaml, mako"]
        mkdocs_yml["mkdocs.yml"]
        docs_dir["docs/\nassets, templates, pages"]
        generate_api["docs/generate_api.py"]
        github_actions_docs[".github/workflows/docs.yml"]

        docs_extra -->|"builds"| mkdocs_yml
        mkdocs_yml -->|"reads"| docs_dir
        mkdocs_yml -->|"uses"| generate_api
        github_actions_docs -->|"builds and deploys docs"| docs_extra
    end

    subgraph "Utility Modules"
        typing_mod["vectorbt/_typing.py"]
        utils_pkg["vectorbt/utils/\nchecks.py, datetime_.py, etc."]
        typing_mod -->|"defines type aliases for"| utils_pkg
    end
```

Sources: [pyproject.toml:49-98](), [rust/pyproject.toml:1-37](), [MANIFEST.in:1-1](), [.github/workflows/tests.yml:1-78](), [tests/conftest.py:1-125]()

---

Detailed coverage of each infrastructure area is provided in the child pages:

- **[Testing Framework](#11.1)** — test file descriptions, coverage configuration, and how to run tests.
- **[Packaging, Build, and CI/CD](#11.2)** — full breakdown of `pyproject.toml` and `rust/pyproject.toml` sections, versioning mechanism, Dockerfile, and GitHub Actions workflows.
- **[Documentation System](#11.3)** — MkDocs configuration, navigation structure, custom theme assets, API generation, and local build instructions.
- **[Type System and Utility Modules](#11.4)** — details on `vectorbt/_typing.py` and the `vectorbt/utils/` package.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [rust/src/portfolio.rs](rust/src/portfolio.rs)
- [tests/conftest.py](tests/conftest.py)
- [tests/notebooks/base.ipynb](tests/notebooks/base.ipynb)
- [tests/notebooks/indicators.ipynb](tests/notebooks/indicators.ipynb)
- [tests/notebooks/signals.ipynb](tests/notebooks/signals.ipynb)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/utils.py](tests/utils.py)
- [vectorbt/portfolio/dispatch.py](vectorbt/portfolio/dispatch.py)
- [vectorbt/utils/checks.py](vectorbt/utils/checks.py)

</details>



This page documents vectorbt's testing infrastructure, including test organization, execution, configuration, and best practices for writing tests. For information about package structure and build configuration, see [Creating Custom Signals](#10.2).

vectorbt uses pytest as its primary testing framework with specialized configuration for testing numerical computations, Numba-compiled functions, and optional external integrations. The testing system ensures correctness across all major subsystems including indicators, portfolio simulation, records, and utilities.

---

## Test Framework Architecture

The testing framework is built around pytest with custom configuration to handle vectorbt's specific requirements including Numba JIT compilation, caching systems, and optional dependencies.

```mermaid
graph TB
    subgraph "Test Execution Layer"
        pytest[pytest Framework]
        pytestCov[pytest-cov<br/>Coverage Plugin]
        pytestXdist[pytest-xdist<br/>Parallel Execution]
    end

    subgraph "Test Configuration"
        setup[setup_module<br/>Pre-test Config]
        teardown[teardown_module<br/>Post-test Cleanup]
        settings["vbt.settings<br/>Global Settings"]
    end

    subgraph "Test Suites"
        testIndicators["test_indicators.py<br/>Indicator Tests"]
        testBase["test_base.py<br/>Base Layer Tests"]
        testUtils["test_utils.py<br/>Utility Tests"]
        testReturns["test_returns.py<br/>Returns Tests"]
        testPortfolio["test_portfolio.py<br/>Portfolio Tests"]
        testRecords["test_records.py<br/>Records Tests"]
        testSignals["test_signals.py<br/>Signals Tests"]
        testGeneric["test_generic.py<br/>Generic Tests"]
        testEngine["test_engine.py<br/>Engine Dispatch Tests"]
        testPlotting["test_plotting.py<br/>Plotting Tests"]
        notebookTests["tests/notebooks/*.ipynb<br/>Notebook Tests"]
    end

    subgraph "Assertion Utilities"
        pdTesting["pd.testing<br/>assert_frame_equal<br/>assert_series_equal"]
        npTesting["np.testing<br/>assert_array_equal<br/>assert_allclose"]
        pytestAssert["pytest Assertions<br/>raises, warns"]
    end

    subgraph "Optional Integrations"
        ray["Ray<br/>Distributed Testing"]
        talib["TA-Lib<br/>External Indicators"]
        quantstats["QuantStats<br/>Performance Metrics"]
        rust["vectorbt-rust<br/>Rust Engine"]
    end

    pytest --> setup
    setup --> settings
    settings --> testIndicators
    settings --> testBase
    settings --> testUtils
    settings --> testReturns
    settings --> testPortfolio
    settings --> testRecords
    settings --> testSignals
    settings --> testGeneric
    settings --> testEngine
    settings --> testPlotting
    settings --> notebookTests

    testIndicators --> pdTesting
    testIndicators --> npTesting
    testIndicators --> pytestAssert
    testBase --> pdTesting
    testUtils --> pytestAssert
    testReturns --> pdTesting
    testPortfolio --> npTesting
    testEngine --> npTesting
    testEngine --> rust

    testIndicators -.-> ray
    testIndicators -.-> talib
    testReturns -.-> quantstats

    testIndicators --> teardown
    testBase --> teardown
    testUtils --> teardown
    testReturns --> teardown
    testPortfolio --> teardown
    testEngine --> teardown
    teardown --> settings

    pytestCov -.-> pytest
    pytestXdist -.-> pytest
```
**Test Execution Flow**: pytest orchestrates test discovery and execution, with each test module configuring vectorbt settings during setup and restoring them during teardown.

Sources: [tests/test_indicators.py:1-60](), [tests/test_base.py:1-74](), [tests/test_utils.py:1-46](), [tests/test_returns.py:1-62](), [tests/test_portfolio.py:1-47](), [tests/test_engine.py:1-30](), [.github/workflows/tests.yml:1-78]()

---

## Test Organization and Structure

Tests are organized by subsystem, with each test file corresponding to a major module in vectorbt. Test classes group related functionality, and individual test methods validate specific behaviors.

### Test File Structure

| Test File | Target Module | Primary Focus |
|-----------|---------------|---------------|
| `test_portfolio.py` | `vectorbt.portfolio` | Portfolio simulation, order execution, state management, Numba kernels |
| `test_indicators.py` | `vectorbt.indicators` | IndicatorFactory, built-in indicators, external integrations |
| `test_signals.py` | `vectorbt.signals` | Signal generation, cleaning, stop-based exits |
| `test_generic.py` | `vectorbt.generic` | Generic array operations, broadcasting, Numba kernels |
| `test_base.py` | `vectorbt.base` | ArrayWrapper, reshape functions, indexing, column grouping |
| `test_records.py` | `vectorbt.records` | Records classes, MappedArray, trades, drawdowns |
| `test_returns.py` | `vectorbt.returns` | ReturnsAccessor, performance metrics, rolling calculations |
| `test_utils.py` | `vectorbt.utils` | Config, decorators, checks, datetime utilities |
| `test_engine.py` | `vectorbt._engine` | Engine resolution, Rust compatibility, dispatch functions |
| `test_plotting.py` | `vectorbt.plotting` | Plotting utilities, figure factory, subplot configuration |
| `tests/notebooks/*.ipynb` | Various | End-to-end examples, integration tests |

```mermaid
graph LR
    subgraph "Test Module Structure"
        testFile["test_portfolio.py"]

        setupMod["setup_module()<br/>Configure settings"]
        teardownMod["teardown_module()<br/>Reset settings"]

        testClass1["TestOrderFuncInitRecords<br/>Order function initialization"]
        testClass2["TestSimOrdersInitTempRecords<br/>Simulation order records"]
        testClass3["TestExecuteOrderNb<br/>Order execution logic"]

        testMethod1["test_order_func_init_records<br/>Validate initial records"]
        testMethod2["test_sim_orders_init_temp_records<br/>Check record content"]
        testMethod3["test_execute_order_nb<br/>Test various order scenarios"]

        testFile --> setupMod
        setupMod --> testClass1
        setupMod --> testClass2
        setupMod --> testClass3

        testClass1 --> testMethod1
        testClass2 --> testMethod2
        testClass3 --> testMethod3

        testClass1 --> teardownMod
        testClass2 --> teardownMod
        testClass3 --> teardownMod
    end
```
**Test Organization Pattern**: Each test file uses module-level setup/teardown to configure global settings, with test classes organizing related tests and test methods validating specific functionality.

Sources: [tests/test_portfolio.py:1-47](), [tests/test_portfolio.py:56-112](), [tests/test_portfolio.py:114-132](), [tests/test_portfolio.py:133-182]()

### Notebook Tests

The `tests/notebooks/` directory contains Jupyter notebooks that serve as integration tests and examples. These notebooks are executed as part of the test suite to ensure their code runs without errors and produces expected outputs. For example, `tests/notebooks/signals.ipynb` and `tests/notebooks/base.ipynb` test various functionalities of the signals and base modules respectively.

Sources: [tests/notebooks/signals.ipynb:1-262](), [tests/notebooks/base.ipynb:1-223]()

---

## Test Configuration System

The testing framework configures vectorbt's global settings to ensure deterministic, reproducible test behavior. Key configurations include disabling caching, enabling strict Numba function checking, and setting up optional dependencies.

### Core Test Configuration

```mermaid
graph TB
    subgraph "setup_module Configuration"
        numbaConfig["vbt.settings.numba<br/>check_func_suffix = True<br/>check_func_type validation"]
        cachingConfig["vbt.settings.caching<br/>enabled = False<br/>whitelist = []<br/>blacklist = []"]
        portfolioConfig["vbt.settings.portfolio<br/>attach_call_seq = True"]
        broadcastConfig["vbt.settings.broadcasting<br/>index_from = 'stack'<br/>columns_from = 'stack'"]
        returnsConfig["vbt.settings.returns<br/>Default parameters<br/>for metrics"]
    end

    subgraph "Optional Dependency Detection"
        rayAvailable["ray_available<br/>Check Ray import"]
        talibAvailable["talib_available<br/>Check TA-Lib import"]
        qsAvailable["qs_available<br/>Check QuantStats"]
        taAvailable["ta_available<br/>Check ta library"]
        rustAvailable["_engine.is_rust_available()<br/>Check vectorbt-rust"]
    end

    subgraph "Conditional Initialization"
        rayInit["ray.init<br/>local_mode=True<br/>num_cpus=1"]
        skipTests["pytest.skip<br/>Skip if unavailable"]
    end

    numbaConfig --> testExecution[Test Execution]
    cachingConfig --> testExecution
    portfolioConfig --> testExecution
    broadcastConfig --> testExecution
    returnsConfig --> testExecution

    rayAvailable --> rayInit
    rayInit --> testExecution
    talibAvailable --> skipTests
    qsAvailable --> skipTests
    taAvailable --> skipTests
    rustAvailable --> skipTests

    testExecution --> teardown["teardown_module<br/>vbt.settings.reset()"]
```
**Configuration Hierarchy**: Setup functions configure global settings before tests run, with teardown restoring defaults. Optional dependencies are detected and conditionally initialized.

Sources: [tests/test_indicators.py:45-58](), [tests/test_base.py:59-73](), [tests/test_utils.py:37-46](), [tests/test_returns.py:43-61](), [tests/test_portfolio.py:36-47](), [tests/test_engine.py:26-29]()

### Configuration Code Pattern

The standard configuration pattern used across test modules:

**Setup Configuration** [tests/test_portfolio.py:36-42]():
```python
def setup_module():
    vbt.settings.numba["check_func_suffix"] = True
    vbt.settings.portfolio["attach_call_seq"] = True
    vbt.settings.caching.enabled = False
    vbt.settings.caching.whitelist = []
    vbt.settings.caching.blacklist = []
```

**Teardown Reset** [tests/test_portfolio.py:45-47]():
```python
def teardown_module():
    vbt.settings.reset()
```

**Optional Dependency Detection** (example from `conftest.py` for Rust engine) [tests/conftest.py:115-125]():
```python
def pytest_collection_modifyitems(items):
    if _engine.is_rust_available():
        return

    for item in items:
        try:
            source = inspect.getsource(item.obj)
        except (OSError, TypeError):
            continue
        if RUST_ENGINE_EXPR_RE.search(source):
            item.add_marker(RUST_UNAVAILABLE_SKIP)
```

Sources: [tests/test_portfolio.py:36-47](), [tests/conftest.py:115-125]()

---

## Test Assertion Utilities

vectorbt tests use specialized assertion methods from pandas, numpy, and pytest to validate numerical correctness, handle floating-point comparisons, and check for expected errors.

```mermaid
graph TB
    subgraph "Pandas Testing Utilities"
        assertFrame["pd.testing.assert_frame_equal<br/>Compare DataFrames<br/>check_exact parameter"]
        assertSeries["pd.testing.assert_series_equal<br/>Compare Series<br/>Metadata validation"]
        assertIndex["pd.testing.assert_index_equal<br/>Compare Index objects<br/>Name checking"]
    end

    subgraph "NumPy Testing Utilities"
        assertArray["np.testing.assert_array_equal<br/>Exact array comparison"]
        assertAllclose["np.testing.assert_allclose<br/>Floating-point tolerance"]
        assertEqual["np.testing.assert_equal<br/>Structured arrays"]
    end

    subgraph "Pytest Utilities"
        pytestRaises["pytest.raises<br/>Exception checking"]
        pytestWarns["pytest.warns<br/>Warning validation"]
        pytestApprox["pytest.approx<br/>Scalar comparison"]
    end

    subgraph "Custom Test Utilities"
        recordArraysClose["record_arrays_close<br/>Compare structured NumPy arrays"]
        isclose["isclose<br/>Custom tolerance check"]
        safeAssert["safe_assert<br/>Try-catch wrapper"]
        isDeepEqual["is_deep_equal<br/>Recursive comparison"]
    end

    testMethods[Test Methods] --> assertFrame
    testMethods --> assertSeries
    testMethods --> assertIndex
    testMethods --> assertArray
    testMethods[Test Methods] --> recordArraysClose
    testMethods --> assertAllclose
    testMethods --> pytestRaises

    assertFrame -.-> assertIndex
    assertSeries -.-> assertIndex

    assertArray --> isDeepEqual
    pytestApprox --> isclose
```
**Assertion Strategy**: Tests use pandas assertions for DataFrame/Series comparisons, numpy assertions for array operations, and pytest utilities for exception handling. `record_arrays_close` is a custom utility for comparing structured NumPy arrays.

Sources: [tests/test_indicators.py:123-212](), [tests/test_base.py:90-127](), [tests/test_returns.py:69-74](), [tests/test_utils.py:1-46](), [tests/test_portfolio.py:11](), [tests/test_engine.py:6]()

### Common Assertion Patterns

**DataFrame Comparison** [tests/test_indicators.py:242-245]():
```python
pd.testing.assert_frame_equal(
    F.from_apply_func(apply_func, var_args=True).run(ts, [0, 1], 10, b=100).out,
    target
)
```

**Structured Array Comparison** [tests/test_portfolio.py:85-88]():
```python
record_arrays_close(
    seen["order_records"],
    np.array([( -1, -1, -1, np.nan, np.nan, np.nan, -1)], dtype=order_dt),
)
```

**Exception Testing** [tests/test_portfolio.py:135-136]():
```python
with pytest.raises(Exception):
    _ = nb.execute_order_nb(ProcessOrderState(-100.0, 100.0, 0.0, 100.0, 10.0, 1100.0, 0, 0), nb.order_nb(10, 10))
```

Sources: [tests/test_indicators.py:242-245](), [tests/test_portfolio.py:85-88](), [tests/test_portfolio.py:135-136]()

### `conftest.py` Fixtures and Helpers

The `tests/conftest.py` file provides pytest fixtures and helper functions that are automatically discovered and used by tests. This includes:
- **Pandas Assertion Compatibility**: Overrides `pd.testing.assert_index_equal`, `assert_series_equal`, and `assert_frame_equal` to handle datetime, timedelta, and object dtypes more robustly across different pandas versions [tests/conftest.py:15-112]().
- **Rust Engine Skip Marker**: Dynamically adds a `pytest.mark.skip` marker to tests that explicitly use `engine='rust'` if the `vectorbt-rust` package is not installed or compatible [tests/conftest.py:115-125](). This ensures that tests requiring the Rust engine are only run when it's available, preventing failures in environments without it.

Sources: [tests/conftest.py:1-125]()

---

## Running Tests

Tests can be run using pytest with various options for coverage reporting, parallel execution, and selective test execution.

### Test Execution Commands

```mermaid
graph LR
    subgraph "Basic Execution"
        runAll["pytest tests/"]
        runFile["pytest tests/test_portfolio.py"]
        runClass["pytest tests/test_portfolio.py::TestExecuteOrderNb"]
        runMethod["pytest tests/test_portfolio.py::TestExecuteOrderNb::test_execute_order_nb"]
    end

    subgraph "Coverage Reporting"
        coverage["pytest --cov=vectorbt"]
        covReport["pytest --cov=vectorbt --cov-report=html"]
        covTerm["pytest --cov=vectorbt --cov-report=term-missing"]
    end

    subgraph "Parallel Execution"
        parallel["pytest -n auto"]
        parallelN["pytest -n 4"]
        parallelDist["pytest -n auto --dist loadfile"]
    end

    subgraph "Selective Execution"
        markers["pytest -m slow"]
        keyword["pytest -k 'test_order_func'"]
        failed["pytest --lf"]
        rustOnly["pytest -m 'engine_rust'"]
    end

    runAll -.-> coverage
    runFile -.-> parallel
    coverage -.-> covReport
    parallel -.-> parallelN
```
**Test Execution Options**: pytest provides flexible test selection, parallel execution via pytest-xdist, and coverage reporting via pytest-cov.

### Key Test Dependencies

From [.github/workflows/tests.yml:39]():

| Package | Purpose |
|---------|---------|
| `pytest` | Core test framework |
| `pytest-cov` | Coverage measurement and reporting |
| `pytest-xdist` | Parallel test execution across multiple CPUs |
| `codecov` | Coverage reporting integration for CI/CD |
| `uv` | Fast Python package installer and resolver |

Sources: [.github/workflows/tests.yml:39]()

### Coverage Configuration

The `.coveragerc` file configures how code coverage is measured and reported.
- `branch = True`: Enables branch coverage, which reports whether every branch of every conditional statement has been taken.
- `source = vectorbt`: Specifies that coverage should be collected only for the `vectorbt` package.
- `exclude_lines`: Defines patterns for lines to exclude from coverage reports, such as `pragma: no cover`, `raise NotImplementedError`, and `if __name__ == "__main__":`.
- `omit`: Lists specific files or directories to completely exclude from coverage analysis. This is used for files that are not critical to test or are difficult to test, such as plotting utilities, image handling, and module introspection.

Sources: [.coveragerc:1-21]()

---

## Writing Tests for Custom Components

When extending vectorbt with custom indicators, signals, or portfolio logic, follow these patterns to write effective tests.

### Test Structure Template

```mermaid
graph TB
    subgraph "Test Class Structure"
        classDecl["class TestCustomComponent"]

        testConfig["test_config<br/>Serialization/deserialization"]
        testBasic["test_basic_functionality<br/>Core behavior validation"]
        testEdgeCases["test_edge_cases<br/>Empty inputs, NaN handling"]
        testParams["test_parameter_combinations<br/>Grid search validation"]
        testNumba["test_numba_compilation<br/>JIT function checks"]
        testRust["test_rust_engine_compatibility<br/>Rust kernel checks"]
        testPerformance["test_performance<br/>Timing benchmarks"]
    end

    subgraph "Assertion Patterns"
        checkOutput["Check output shape<br/>Check output values<br/>Check metadata"]
        checkEquality["Compare with expected<br/>Use appropriate tolerance"]
        checkErrors["Validate error messages<br/>Test boundary conditions"]
    end

    classDecl --> testConfig
    classDecl --> testBasic
    classDecl --> testEdgeCases
    classDecl --> testParams
    classDecl --> testNumba
    classDecl --> testRust
    classDecl --> testPerformance

    testBasic --> checkOutput
    testBasic --> checkEquality
    testEdgeCases --> checkErrors
```
**Test Organization**: Group related tests in classes, validate both normal and edge cases, and verify Numba compilation and Rust compatibility for performance-critical code.

### Example: Testing Custom Indicator

Based on patterns from [tests/test_indicators.py:75-212]():

```python
class TestCustomIndicator:
    def test_basic_computation(self):
        """Test basic indicator calculation"""
        # Create test data
        ts = pd.Series([1., 2., 3., 4., 5.])

        # Run indicator
        result = MyIndicator.run(ts, param=10)

        # Validate output structure
        assert isinstance(result.output, pd.Series)
        assert len(result.output) == len(ts)

        # Compare with expected values
        expected = pd.Series([...])
        pd.testing.assert_series_equal(result.output, expected)

    def test_parameter_broadcasting(self):
        """Test parameter grid expansion"""
        ts = pd.DataFrame({'a': [1, 2, 3], 'b': [4, 5, 6]})
        result = MyIndicator.run(ts, param=[1, 2, 3])

        # Should create 3 columns per input column
        assert result.output.shape[1] == 6

    def test_numba_function(self):
        """Test Numba compilation"""
        from vectorbt.utils import checks

        # Verify function is Numba-compiled
        assert checks.is_numba_func(my_indicator_nb)
```

Sources: [tests/test_indicators.py:75-212]()

### Testing Optional Dependencies

Pattern from [tests/test_indicators.py:335-347]():

```python
def test_with_optional_dependency(self):
    if not ray_available:
        pytest.skip("Ray not available")

    # Test Ray integration
    result_parallel = compute_with_ray(use_ray=True)
    result_serial = compute_with_ray(use_ray=False)

    pd.testing.assert_frame_equal(result_parallel, result_serial)
```

Sources: [tests/test_indicators.py:335-347]()

### Testing Rust Engine Compatibility

Tests for Rust engine compatibility often involve comparing the output of Numba and Rust implementations for the same function. This is typically done in `test_engine.py` or within specific module tests.

Example from `test_engine.py` [tests/test_engine.py:146-150]():
```python
def test_resolve_engine(self, monkeypatch):
    monkeypatch.setattr(_engine, "is_rust_available", lambda: True)

    assert _engine.resolve_engine("auto", _engine.RustSupport(True)) == "rust"
    assert _engine.resolve_engine("auto", _engine.RustSupport(False, "unsupported")) == "numba"
    assert _engine.resolve_engine("numba", _engine.RustSupport(True)) == "numba"
    assert _engine.resolve_engine("rust", _engine.RustSupport(True)) == "rust"
```
This test verifies that the `_engine.resolve_engine` function correctly determines which engine to use based on availability and user preference.

Sources: [tests/test_engine.py:146-150]()

---

## Test Configuration Reference

### Numba Settings for Testing

From [tests/test_portfolio.py:37](), [vectorbt/utils/checks.py:80-94]():

| Setting | Test Value | Purpose |
|---------|------------|---------|
| `check_func_suffix` | `True` | Ensure functions ending in `_nb` are Numba-compiled |
| `check_func_type` | Varies | Validate function is `CPUDispatcher` instance |
| Environment: `NUMBA_DISABLE_JIT` | Detected | Skip JIT checks when Numba is disabled |

### Caching Settings for Testing

From [tests/test_portfolio.py:39-42]():

| Setting | Test Value | Purpose |
|---------|------------|---------|
| `enabled` | `False` | Disable caching to ensure fresh computation |
| `whitelist` | `[]` | Clear whitelist to disable selective caching |
| `blacklist` | `[]` | Clear blacklist to disable selective blocking |

These settings ensure tests execute actual computation rather than returning cached results, which is critical for validating correctness.

### Portfolio Settings for Testing

From [tests/test_portfolio.py:38]():

| Setting | Test Value | Purpose |
|---------|------------|---------|
| `attach_call_seq` | `True` | Attach call sequence to portfolio logs for debugging |

### Broadcasting Settings

From [tests/test_base.py:61-62]():

| Setting | Test Value | Purpose |
|---------|------------|---------|
| `index_from` | `'stack'` | Use stacking strategy for index alignment |
| `columns_from` | `'stack'` | Use stacking strategy for column alignment |

Sources: [tests/test_portfolio.py:36-42](), [tests/test_base.py:59-73](), [vectorbt/utils/checks.py:80-94]()

---

## CI/CD Integration

The testing framework integrates with GitHub Actions for continuous integration, Docker builds, and package distribution.

```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        testWorkflow["Tests<br/>Run test suite<br/>Multiple Python versions"]
        rustEngineWorkflow["Rust Engine<br/>Run tests with Rust engine<br/>Multiple Python versions"]
        docsWorkflow["Docs<br/>Build documentation<br/>Run doctests"]
        dockerWorkflow["Docker<br/>Build Docker images<br/>Multi-arch support"]
        pypiWorkflow["PyPI<br/>Build distributions<br/>Publish to PyPI"]
    end

    subgraph "Test Execution (Tests Workflow)"
        setupPython["Set up Python"]
        installUv["Install uv"]
        createVenv["Create virtual environment"]
        installDeps["Install dependencies<br/>uv pip install -e .[test]"]
        runTests["Run pytest<br/>uv run pytest tests/"]
    end

    subgraph "Test Execution (Rust Engine Workflow)"
        installRust["Install Rust"]
        setupPythonRust["Set up Python"]
        installUvRust["Install uv"]
        createVenvRust["Create virtual environment"]
        installDepsRust["Install dependencies<br/>uv pip install -e .[test-rust]"]
        buildRustEngine["Build local Rust engine<br/>maturin develop"]
        runRustTests["Run Rust engine tests<br/>uv run pytest tests/"]
    end

    trigger[Push/PR/Release] --> testWorkflow
    trigger --> rustEngineWorkflow
    trigger --> docsWorkflow
    trigger --> dockerWorkflow
    trigger --> pypiWorkflow

    testWorkflow --> setupPython
    setupPython --> installUv
    installUv --> createVenv
    createVenv --> installDeps
    installDeps --> runTests

    rustEngineWorkflow --> installRust
    installRust --> installUvRust
    installUvRust --> setupPythonRust
    setupPythonRust --> createVenvRust
    createVenvRust --> installDepsRust
    installDepsRust --> buildRustEngine
    buildRustEngine --> runRustTests
```
**CI/CD Pipeline**: Automated workflows validate tests across Python versions, build documentation, create Docker images, and publish packages on release. The `Tests` workflow runs the standard test suite, while the `Rust Engine` workflow specifically builds and tests with the `vectorbt-rust` extension.

Sources: [.github/workflows/tests.yml:1-78]()

---

## Performance Testing Considerations

When testing performance-critical code, follow these guidelines to ensure tests are both fast and comprehensive.

### Test Performance Optimization

| Strategy | Implementation | Benefit |
|----------|----------------|---------|
| Small test data | Use minimal datasets (5-10 rows) | Fast execution while validating correctness |
| Disable caching | Set `caching.enabled = False` | Ensure actual computation, not cached results |
| Parallel execution | Use `pytest-xdist` with `-n auto` | Distribute tests across CPUs |
| Optional benchmarks | Mark slow tests with `@pytest.mark.slow` | Skip during rapid development |
| Ray local mode | `ray.init(local_mode=True, num_cpus=1)` | Test parallel code without overhead |

### Ray Parallel Testing Pattern

From [tests/test_indicators.py:50-56]():

```python
if ray_available:
    ray.init(local_mode=True, num_cpus=1)

# In teardown
if ray_available:
    ray.shutdown()
```

This initializes Ray in local mode with a single CPU, allowing parallel execution code paths to be tested without the overhead of true distributed execution.

Sources: [tests/test_indicators.py:50-56](), [tests/test_indicators.py:335-347](), [.github/workflows/tests.yml:39]()

---

## Summary

vectorbt's testing framework provides:

1.  **Comprehensive Coverage**: Tests for all major subsystems (indicators, portfolio, returns, records, signals, generic, engine, plotting, utilities)
2.  **Configuration Management**: Module-level setup/teardown with `vbt.settings` configuration
3.  **Optional Dependency Handling**: Graceful detection and conditional testing of Ray, TA-Lib, QuantStats, and the Rust engine
4.  **Specialized Assertions**: Pandas/NumPy testing utilities for numerical validation, including custom `record_arrays_close` for structured arrays.
5.  **CI/CD Integration**: Automated testing across Python versions via GitHub Actions, with dedicated workflows for Numba and Rust engines.
6.  **Performance Optimization**: Parallel execution, small test datasets, caching disabled.

When writing tests for custom components, follow the established patterns: organize tests in classes, validate both normal and edge cases, use appropriate assertion utilities, and handle optional dependencies gracefully.

Sources: [tests/test_portfolio.py:1-182](), [tests/test_indicators.py:1-1095](), [tests/test_signals.py](), [tests/test_generic.py](), [tests/test_base.py:1-223](), [tests/test_records.py](), [tests/test_returns.py:1-700](), [tests/test_utils.py:1-200](), [tests/test_engine.py:1-156](), [tests/test_plotting.py](), [tests/notebooks/signals.ipynb:1-262](), [tests/notebooks/base.ipynb:1-223](), [tests/notebooks/indicators.ipynb:1-195](), [tests/conftest.py:1-125](), [.coveragerc:1-21](), [.github/workflows/tests.yml:1-78]()

---

# Page: Packaging, Build, and CI/CD

# Packaging, Build, and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [LICENSE.md](LICENSE.md)
- [MANIFEST.in](MANIFEST.in)
- [docs/LICENSE.md](docs/LICENSE.md)
- [docs/docs/context7.json](docs/docs/context7.json)
- [docs/docs/getting-started/contributing.md](docs/docs/getting-started/contributing.md)
- [docs/docs/getting-started/usage.md](docs/docs/getting-started/usage.md)
- [examples/TelegramSignals.ipynb](examples/TelegramSignals.ipynb)
- [pyproject.toml](pyproject.toml)
- [rust/pyproject.toml](rust/pyproject.toml)
- [vectorbt/_version.py](vectorbt/_version.py)

</details>



## Purpose and Scope

This page documents the vectorbt package structure, build configuration in `pyproject.toml`, dependency management, CI/CD workflows, and Docker deployment. For information about running tests, see [Testing Framework](). For documentation generation details, see [Documentation System]().

---

## Package Structure Overview

The vectorbt repository follows a standard Python package layout with source code, tests, documentation, and deployment configurations organized into distinct directories.

**Directory Structure at Repository Root**

```
vectorbt/
├── vectorbt/           # Main package source code
├── tests/              # Test suite
├── docs/               # Documentation source and build
├── examples/           # Jupyter notebook examples
├── apps/               # Interactive dashboard applications
├── pyproject.toml      # Build configuration and dependencies
├── MANIFEST.in         # Distribution file inclusion rules
├── Dockerfile          # Docker image definition
├── .github/            # CI/CD workflows
└── mypy.ini            # Type checking configuration
```

**Sources:** [pyproject.toml:1-97](), [MANIFEST.in:1-1](), [.github/workflows/docs.yml:1-73](), [.github/workflows/pypi.yml:1-227](), [.github/workflows/docker.yml:1-109](), [.gitignore:1-43]()

---

### Main Package Structure

The `vectorbt/` directory contains the main source code organized into functional subsystems:

**Core Package Module Organization**

```mermaid
graph TB
    subgraph "vectorbt Package"
        version["_version.py<br/>Version string"]
        
        subgraph "Core Infrastructure"
            base["base/<br/>ArrayWrapper, Config"]
            utils["utils/<br/>array, datetime, config"]
            generic["generic/<br/>GenericAccessor"]
        end
        
        subgraph "Data Management"
            data["data/<br/>YFData, BinanceData<br/>CCXTData, AlpacaData<br/>GBMData, DataUpdater"]
        end
        
        subgraph "Technical Analysis"
            indicators["indicators/<br/>IndicatorFactory<br/>MA, RSI, MACD, BBANDS"]
            signals["signals/<br/>SignalFactory<br/>SignalsAccessor"]
        end
        
        subgraph "Backtesting"
            portfolio["portfolio/<br/>Portfolio<br/>from_signals, from_orders<br/>from_order_func"]
            portfolionb["portfolio/nb/<br/>execute_order_nb<br/>Numba-compiled core"]
        end
        
        subgraph "Results"
            records["records/<br/>Orders, Trades<br/>Positions, MappedArray"]
            returns["returns/<br/>ReturnsAccessor<br/>Drawdowns"]
        end
        
        subgraph "Visualization"
            plotting["plotting/<br/>Plotly integration"]
        end
    end
    
    utils --> base
    base --> generic
    base --> data
    base --> indicators
    base --> signals
    base --> portfolio
    indicators --> signals
    signals --> portfolio
    portfolio --> portfolionb
    portfolio --> records
    records --> returns
    generic --> plotting
```

**Key Module Purposes**

| Module | Primary Classes/Functions | Purpose |
|--------|--------------------------|---------|
| `vectorbt/_version.py` | `__version__` | Package version string |
| `vectorbt/base/` | `ArrayWrapper`, `Config` | Array metadata wrapping, configuration |
| `vectorbt/utils/` | Array manipulation, datetime utilities | Core utility functions |
| `vectorbt/generic/` | `GenericAccessor` | `.vbt` pandas accessor |
| `vectorbt/data/` | `YFData`, `BinanceData`, `DataUpdater` | Data acquisition and updates |
| `vectorbt/indicators/` | `IndicatorFactory`, `MA`, `RSI` | Technical indicator computation |
| `vectorbt/signals/` | `SignalFactory`, `SignalsAccessor` | Signal generation |
| `vectorbt/portfolio/` | `Portfolio` class | Portfolio simulation engine |
| `vectorbt/portfolio/nb/` | `execute_order_nb`, `simulate_nb` | Numba-compiled execution |
| `vectorbt/records/` | `Orders`, `Trades`, `MappedArray` | Event record storage |
| `vectorbt/returns/` | `ReturnsAccessor`, `Drawdowns` | Performance analysis |
| `vectorbt/plotting/` | Plotly utilities | Interactive visualization |

**Sources:** [pyproject.toml:92-93]() (package finding), [vectorbt/_version.py:4]()

### Supporting Directories

**Tests Directory**

The `tests/` directory mirrors the package structure for organized testing:

```
tests/
├── test_base.py
├── test_indicators.py
├── test_portfolio.py
├── test_records.py
└── ...
```

**Examples and Applications**

| Directory | Contents | Purpose |
|-----------|----------|---------|
| `examples/` | Jupyter notebooks | Tutorial and example strategies |
| `apps/` | Dash applications | Interactive web dashboards |

**Sources:** [examples/TelegramSignals.ipynb:1-357](), [docs/docs/getting-started/usage.md:9-153]()

---

## Build Configuration

### pyproject.toml Structure

The build system uses modern Python packaging standards defined in `pyproject.toml`, following PEP 517/518/621 specifications.

**Build System Configuration**

```mermaid
graph TB
    subgraph "Build Backend"
        requires["setuptools>=83.0"]
        backend["setuptools.build_meta"]
    end
    
    subgraph "Project Metadata"
        name["name: vectorbt"]
        version["dynamic version from<br/>vectorbt._version.__version__"]
        description["description<br/>readme: README.md<br/>license-files: LICENSE.md"]
        authors["authors<br/>Oleg Polakow"]
        python["requires-python: >=3.11,<3.15"]
        classifiers["classifiers<br/>Python 3.11-3.14<br/>Production/Stable"]
    end
    
    subgraph "Dependencies"
        core["Core dependencies<br/>numpy, pandas, numba<br/>plotly, scipy, etc."]
        optional["Optional dependencies<br/>rust, full, test<br/>test-rust, docs, all"]
    end
    
    subgraph "Package Config"
        packages["packages.find<br/>include: vectorbt*"]
        packagedata["package-data<br/>templates/*.json"]
    end
    
    requires --> backend
    backend --> name
    name --> version
    version --> description
    description --> authors
    authors --> python
    python --> classifiers
    classifiers --> core
    core --> optional
    optional --> packages
    packages --> packagedata
```

**Sources:** [pyproject.toml:1-101]()

### Project Metadata

The `[project]` section defines package metadata:

| Field | Value | Description |
|-------|-------|-------------|
| `name` | `"vectorbt"` | Package name on PyPI |
| `version` | Dynamic | Read from `vectorbt._version.__version__` |
| `description` | Backtesting library | Short description |
| `readme` | `"README.md"` | Long description source |
| `license-files` | `["LICENSE.md"]` | License file |
| `authors` | Oleg Polakow | Package author |
| `requires-python` | `">=3.11,<3.15"` | Minimum Python version |

**Python Version Support**

Supported Python versions are declared in classifiers:

```toml
classifiers = [
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
    "Programming Language :: Python :: 3.14",
]
```

**Sources:** [pyproject.toml:5-28]()

### Version Management

The package version is dynamically read from the `_version` module:

```toml
[tool.setuptools.dynamic]
version = {attr = "vectorbt._version.__version__"}
```

This allows the version to be defined in a single location (`vectorbt/_version.py`) and automatically used during build.

**Sources:** [pyproject.toml:91-92](), [vectorbt/_version.py:4]()

### Package Discovery

The `[tool.setuptools.packages.find]` section configures which packages to include:

```toml
[tool.setuptools.packages.find]
include = ["vectorbt*"]
```

This includes the main `vectorbt` package and all subpackages (e.g., `vectorbt.indicators`, `vectorbt.portfolio`).

**Package Data**

Template files are included in the distribution:

```toml
[tool.setuptools.package-data]
vectorbt = ["templates/*.json"]
```

**Sources:** [pyproject.toml:94-98]()

### Distribution Manifest

The `MANIFEST.in` file controls which non-Python files are included in source distributions:

```
prune docs
```

This excludes the `docs/` directory from source distributions to reduce package size, as documentation is hosted separately.

**Sources:** [MANIFEST.in:1-1]()

---

## Dependency Management

### Dependency Tiers

vectorbt uses a tiered dependency structure to minimize installation size while supporting optional features:

**Dependency Installation Modes**

```mermaid
graph TD
    base["pip install vectorbt<br/>(Core Dependencies)"]
    rust["pip install 'vectorbt[rust]'<br/>(Rust Engine)"]
    full["pip install 'vectorbt[full]'<br/>(All Optional Features)"]
    test["pip install 'vectorbt[test]'<br/>(Testing)"]
    test_rust["pip install 'vectorbt[test-rust]'<br/>(Testing Rust)"]
    docs["pip install 'vectorbt[docs]'<br/>(Documentation Build)"]
    all["pip install 'vectorbt[all]'<br/>(All Dependencies)"]

    base --> rust
    base --> full
    base --> test
    base --> docs
    test --> test_rust
    rust --> all
    full --> all
    test --> all
    docs --> all
```

**Sources:** [pyproject.toml:49-86]()

### Core Dependencies

The core dependencies are required for all installations:

```toml
dependencies = [
    "numpy>=2.4.6",
    "pandas>=3.0.3,<4.0",
    "scipy",
    "matplotlib",
    "plotly>=4.12.0",
    "ipywidgets>=7.0.0",
    "anywidget",
    "numba>=0.66",
    "dill",
    "tqdm",
    "dateparser",
    "imageio",
    "scikit-learn",
    "schedule",
    "requests",
    "pytz",
    "mypy_extensions",
]
```

**Core Dependency Categories**

| Category | Libraries | Purpose |
|----------|-----------|---------|
| Numerical Computing | `numpy>=2.4.6`, `scipy`, `scikit-learn` | Array operations, statistics |
| Data Management | `pandas>=3.0.3,<4.0`, `dateparser`, `pytz` | Time series, data structures |
| Performance | `numba>=0.66`, `dill` | JIT compilation, serialization |
| Visualization | `plotly>=4.12.0`, `matplotlib`, `ipywidgets>=7.0.0`, `anywidget`, `imageio` | Interactive plots, widgets |
| Utilities | `tqdm`, `schedule`, `requests` | Progress bars, scheduling, HTTP |
| Type Hints | `mypy_extensions` | Type annotation support |

**Sources:** [pyproject.toml:29-47]()

### Optional Dependencies

The `[project.optional-dependencies]` section defines feature-specific dependency groups:

**Rust Engine**

```toml
rust = [
    "vectorbt-rust==1.1.0",
]
```
This group includes the `vectorbt-rust` package, which provides Rust-accelerated kernels.

**Full Installation**

```toml
full = [
    "TA-Lib",
    "yfinance>=0.2.22",
    "python-binance",
    "ccxt>=4.0.14",
    "alpaca-py",
    "ray>=1.4.1",
    "ta",
    "pandas-ta-classic",
    "python-telegram-bot>=13.4",
    "quantstats>=0.0.37",
]
```

**Optional Dependency Categories**

| Category | Libraries | Purpose |
|----------|-----------|---------|
| Data Sources | `yfinance>=0.2.22`, `python-binance`, `ccxt>=4.0.14`, `alpaca-py` | Market data acquisition |
| Parallel Computing | `ray>=1.4.1` | Distributed backtesting |
| Technical Analysis | `ta`, `pandas-ta-classic`, `TA-Lib` | External indicator libraries |
| Notifications | `python-telegram-bot>=13.4` | Telegram bot integration |
| Reporting | `quantstats>=0.0.37` | Performance reporting |

**Development Dependencies**

**Testing**

```toml
test = [
    "pytest",
    "pytest-cov",
    "pytest-xdist",
    "codecov",
]
```

These dependencies enable running tests with coverage reporting and parallel test execution.

**Testing Rust**

```toml
test-rust = [
    "vectorbt[test]",
    "maturin>=1.14,<2.0",
]
```
This group includes the `test` dependencies and `maturin` for building and testing the Rust extension.

**Documentation Build**

```toml
docs = [
    "mkdocs-material",
    "mkdocs-minify-plugin",
    "ruamel.yaml",
    "mako",
]
```

These dependencies are required for building the documentation site with MkDocs.

**All Dependencies**

```toml
all = [
    "vectorbt[rust]",
    "vectorbt[full]",
    "vectorbt[test]",
    "vectorbt[docs]",
]
```
This meta-group includes all other optional dependency groups.

**Sources:** [pyproject.toml:49-86]()

### Type Checking Configuration

The `[tool.black]` section configures the Black code formatter:

```toml
[tool.black]
line-length = 120
```

This ensures consistent code formatting across the project.

**Sources:** [pyproject.toml:100-101]()

---

## CI/CD Workflows

vectorbt uses GitHub Actions for automated testing, deployment, and documentation publishing. All workflows are defined in `.github/workflows/`.

### Workflow Overview

**CI/CD Pipeline Structure**

```mermaid
graph TD
    subgraph "Trigger Events"
        release_published["Release Published"]
        workflow_dispatch["Workflow Dispatch<br/>(Manual)"]
        workflow_call["Workflow Call<br/>(Reusable)"]
    end
    
    subgraph "PyPI Publishing"
        vectorbt_build["vectorbt-build<br/>(sdist & wheel)"]
        rust_sdist["rust-sdist<br/>(vectorbt-rust sdist)"]
        rust_wheels["rust-wheels<br/>(vectorbt-rust wheels)"]
        vectorbt_rust_publish["vectorbt-rust-publish<br/>(Upload to PyPI)"]
        vectorbt_publish["vectorbt-publish<br/>(Upload to PyPI)"]
    end
    
    subgraph "Docker Images"
        docker_publish["docker-publish<br/>(Build & Push Images)"]
    end
    
    subgraph "Documentation"
        docs_build["docs-build<br/>(Generate API & Build Site)"]
        docs_deploy["docs-deploy<br/>(Deploy to GitHub Pages)"]
    end
    
    release_published --> vectorbt_build
    release_published --> rust_sdist
    release_published --> rust_wheels
    release_published --> docs_build
    
    workflow_dispatch --> vectorbt_build
    workflow_dispatch --> rust_sdist
    workflow_dispatch --> rust_wheels
    workflow_dispatch --> docs_build
    
    vectorbt_build --> vectorbt_publish
    rust_sdist --> vectorbt_rust_publish
    rust_wheels --> vectorbt_rust_publish
    vectorbt_rust_publish --> vectorbt_publish
    vectorbt_publish --> docker_publish
    
    docs_build --> docs_deploy
```

**Sources:** [.github/workflows/pypi.yml:1-227](), [.github/workflows/docker.yml:1-109](), [.github/workflows/docs.yml:1-73]()

### PyPI Publishing Workflow

The PyPI workflow builds and publishes the package to PyPI on each release.

**Workflow: `.github/workflows/pypi.yml`**

**Trigger Configuration**

```yaml
on:
  release:
    types: [published]
  workflow_dispatch:
    inputs:
      dry_run:
        description: "Build and upload artifacts, but skip PyPI and Docker publishing."
        required: false
        type: boolean
        default: true
```

The workflow runs when:
- A GitHub release is published
- Manually triggered via workflow dispatch, with an option for a `dry_run`.

**Build Jobs**

There are three build jobs: `vectorbt-build`, `rust-sdist`, and `rust-wheels`.

1.  **`vectorbt-build`**: Builds the main `vectorbt` package distributions.
    ```yaml
    vectorbt-build:
      runs-on: ubuntu-latest
      steps:
        - name: Checkout release tag
          uses: actions/checkout@v4
          with:
            ref: ${{ github.event.release.tag_name || github.ref }}
            fetch-depth: 1
            fetch-tags: true
            filter: blob:none
        - name: Set up Python
          uses: actions/setup-python@v5
          with:
            python-version: "3.11"
        - name: Build release distributions
          run: |
            python -m pip install build
            python -m build
        - name: Upload vectorbt distributions
          uses: actions/upload-artifact@v4
          with:
            name: vectorbt-dists
            path: dist/
    ```
    This job builds the `sdist` and `wheel` for the `vectorbt` package.

2.  **`rust-sdist`**: Builds the source distribution for `vectorbt-rust`.
    ```yaml
    rust-sdist:
      runs-on: ubuntu-latest
      steps:
        - name: Checkout release tag
          uses: actions/checkout@v4
          with:
            ref: ${{ github.event.release.tag_name || github.ref }}
            fetch-depth: 1
            fetch-tags: true
            filter: blob:none
        - name: Set up Python
          uses: actions/setup-python@v5
          with:
            python-version: "3.11"
        - name: Build vectorbt-rust source distribution
          run: |
            python -m pip install maturin
            python -m maturin sdist --manifest-path rust/Cargo.toml --out dist
        - name: Upload vectorbt-rust source distribution
          uses: actions/upload-artifact@v4
          with:
            name: vectorbt-rust-sdist
            path: dist/
    ```
    This job uses `maturin` to build the `sdist` for the `vectorbt-rust` package.

3.  **`rust-wheels`**: Builds platform-specific wheels for `vectorbt-rust`.
    ```yaml
    rust-wheels:
      runs-on: ${{ matrix.os }}
      strategy:
        fail-fast: false
        matrix:
          include:
            # ... various OS, target, and Python version combinations ...
      steps:
        - name: Checkout release tag
          uses: actions/checkout@v4
          with:
            ref: ${{ github.event.release.tag_name || github.ref }}
            fetch-depth: 1
            fetch-tags: true
            filter: blob:none
        - name: Set up Python ${{ matrix.python-version }}
          uses: actions/setup-python@v5
          with:
            python-version: ${{ matrix.python-version }}
        - name: Build vectorbt-rust wheel
          uses: PyO3/maturin-action@v1
          with:
            target: ${{ matrix.target }}
            args: --release --locked --manifest-path rust/Cargo.toml --out dist --compatibility pypi -i python${{ matrix.python-version }}
            sccache: "true"
            manylinux: auto
        - name: Upload vectorbt-rust wheel
          uses: actions/upload-artifact@v4
          with:
            name: vectorbt-rust-wheel-${{ matrix.target }}-py${{ matrix.python-version }}
            path: dist/
    ```
    This job uses a matrix strategy to build `vectorbt-rust` wheels for different operating systems (Linux, macOS, Windows), architectures (x86_64, aarch64), and Python versions (3.11-3.14).

**Publish Jobs**

There are two publish jobs: `vectorbt-rust-publish` and `vectorbt-publish`. These jobs only run if `dry_run` is not enabled.

1.  **`vectorbt-rust-publish`**: Publishes `vectorbt-rust` distributions to PyPI.
    ```yaml
    vectorbt-rust-publish:
      if: ${{ !inputs.dry_run }}
      runs-on: ubuntu-latest
      needs:
        - rust-sdist
        - rust-wheels
      permissions:
        id-token: write
      environment:
        name: pypi
      steps:
        - name: Retrieve vectorbt-rust distributions
          uses: actions/download-artifact@v4
          with:
            pattern: vectorbt-rust-*
            path: dist/
            merge-multiple: true
        - name: Publish vectorbt-rust distributions to PyPI
          uses: pypa/gh-action-pypi-publish@release/v1
          with:
            packages-dir: dist/
    ```
    This job downloads all `vectorbt-rust` artifacts and publishes them to PyPI using OIDC for authentication.

2.  **`vectorbt-publish`**: Publishes `vectorbt` distributions to PyPI.
    ```yaml
    vectorbt-publish:
      if: ${{ !inputs.dry_run }}
      runs-on: ubuntu-latest
      needs:
        - vectorbt-build
        - vectorbt-rust-publish
      permissions:
        id-token: write
      environment:
        name: pypi
      steps:
        - name: Retrieve vectorbt distributions
          uses: actions/download-artifact@v4
          with:
            name: vectorbt-dists
            path: dist/
        - name: Publish vectorbt distributions to PyPI
          uses: pypa/gh-action-pypi-publish@release/v1
          with:
            packages-dir: dist/
    ```
    This job downloads `vectorbt` artifacts and publishes them to PyPI. It depends on `vectorbt-rust-publish` to ensure `vectorbt-rust` is available before `vectorbt` is published (as `vectorbt` depends on `vectorbt-rust` for the `rust` optional dependency group).

**Sources:** [pyproject.toml:49-52](), [rust/pyproject.toml:1-37](), [.github/workflows/pypi.yml:1-227]()

### Docker Image Workflow

The Docker workflow builds multi-architecture images for different `vectorbt` variants.

**Workflow: `.github/workflows/docker.yml`**

**Trigger Configuration**

```yaml
on:
  workflow_call:
    inputs:
      ref:
        required: false
        type: string
      version:
        required: false
        type: string
      prerelease:
        required: false
        type: boolean
        default: false
  workflow_dispatch:
    inputs:
      ref:
        description: "Git ref to build. Defaults to the workflow ref."
        required: false
        type: string
      version:
        description: "Semver tag to publish, such as v1.1.0. Optional for tag-triggered runs."
        required: false
        type: string
      prerelease:
        description: "Skip latest tags."
        required: false
        type: boolean
        default: false
```
This workflow can be called by other workflows (like `pypi.yml`) or dispatched manually. It accepts `ref`, `version`, and `prerelease` inputs.

**Image Variants**

```yaml
strategy:
  matrix:
    include:
      - variant: base
        vbt_extras: ""
        tag_suffix: ""
        latest_tag: latest

      - variant: rust
        vbt_extras: "rust"
        tag_suffix: "-rust"
        latest_tag: latest-rust

      - variant: full
        vbt_extras: "full"
        tag_suffix: "-full"
        latest_tag: latest-full

      - variant: full-rust
        vbt_extras: "full,rust"
        tag_suffix: "-full-rust"
        latest_tag: latest-full-rust
```

Four image variants are built in parallel:

| Variant | `VBT_EXTRAS` | `tag_suffix` | `latest_tag` | Description |
|---------|--------------|--------------|--------------|-------------|
| `base` | `""` | `""` | `latest` | Core dependencies only |
| `rust` | `"rust"` | `-rust` | `latest-rust` | Core + Rust engine |
| `full` | `"full"` | `-full` | `latest-full` | Core + all optional dependencies |
| `full-rust` | `"full,rust"` | `-full-rust` | `latest-full-rust` | Core + all optional + Rust engine |

**Multi-Architecture Build**

```yaml
- name: Build and push (multi-arch) - ${{ matrix.variant }}
  uses: docker/build-push-action@v6
  with:
    context: .
    file: ./Dockerfile
    platforms: linux/amd64,linux/arm64
    push: true
    tags: ${{ steps.meta.outputs.tags }}
    labels: ${{ steps.meta.outputs.labels }}
    build-args: |
      VBT_EXTRAS=${{ matrix.vbt_extras }}
    cache-from: type=gha
    cache-to: type=gha,mode=max
```

The workflow:
1. Sets up QEMU for ARM64 emulation.
2. Configures Docker Buildx for multi-arch builds.
3. Logs into Docker Hub.
4. Extracts metadata (tags, labels) based on the `version` input and matrix variables.
5. Builds images for both `linux/amd64` and `linux/arm64` using the `Dockerfile` and `VBT_EXTRAS` build argument.
6. Pushes to Docker Hub with generated tags.

**Tag Generation**

```yaml
tags: |
  type=semver,pattern={{version}}${{ matrix.tag_suffix }}
  type=semver,pattern={{version}}${{ matrix.tag_suffix }},value=${{ inputs.version }},enable=${{ inputs.version != '' }}
  type=raw,value=${{ matrix.latest_tag }},enable=${{ !inputs.prerelease }}
```

Example tags for version `1.1.0`:
- Base: `polakowo/vectorbt:1.1.0`, `polakowo/vectorbt:latest`
- Rust: `polakowo/vectorbt:1.1.0-rust`, `polakowo/vectorbt:latest-rust`
- Full: `polakowo/vectorbt:1.1.0-full`, `polakowo/vectorbt:latest-full`
- Full-Rust: `polakowo/vectorbt:1.1.0-full-rust`, `polakowo/vectorbt:latest-full-rust`

**Sources:** [.github/workflows/docker.yml:1-109]()

### Documentation Workflow

The documentation workflow builds the MkDocs site and deploys it to GitHub Pages.

**Workflow: `.github/workflows/docs.yml`**

**Build Job Steps**

```yaml
- name: Install docs dependencies
  run: |
    python -m pip install --upgrade pip
    pip install -e ".[full,docs]"

- name: Generate API markdown
  working-directory: docs
  run: |
    python generate_api.py

- name: Update mkdocs navigation for API
  working-directory: docs
  run: |
    python update_api_nav.py

- name: Build MkDocs site
  working-directory: docs
  run: |
    mkdocs build --strict
```

The build process:
1. Installs vectorbt with `full` and `docs` extras.
2. Runs `generate_api.py` to create API documentation from docstrings.
3. Runs `update_api_nav.py` to update navigation structure.
4. Builds the MkDocs site with `--strict` flag (fails on warnings).

**Deploy Job**

```yaml
deploy:
  needs: build
  environment:
    name: github-pages
    url: ${{ steps.deployment.outputs.page_url }}
  steps:
    - name: Deploy to GitHub Pages
      uses: actions/deploy-pages@v4
```

The deploy job:
1. Waits for the build job to complete.
2. Uses GitHub Pages deployment action.
3. Publishes the site to the `github-pages` environment.

**Concurrency Control**

```yaml
concurrency:
  group: docs-pages
  cancel-in-progress: true
```

Only one documentation deployment runs at a time, canceling in-progress builds when a new one starts.

**Sources:** [.github/workflows/docs.yml:1-73]()

---

## Docker Deployment

### Dockerfile Structure

vectorbt provides a Dockerfile for containerized deployment, based on the Jupyter SciPy notebook image.

**Dockerfile: `Dockerfile`**

```dockerfile
ARG BASE_IMAGE=quay.io/jupyter/scipy-notebook:python-3.11
FROM ${BASE_IMAGE} AS vectorbt

LABEL org.opencontainers.image.title="vectorbt"
LABEL org.opencontainers.image.description="VectorBT in Jupyter"
LABEL org.opencontainers.image.source="https://github.com/polakowo/vectorbt"

USER root
RUN apt-get update && apt-get install -y --no-install-recommends \
      git \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

USER ${NB_UID}
WORKDIR /home/${NB_USER}/work

ARG VBT_EXTRAS=""

COPY --chown=${NB_UID}:${NB_GID} . /tmp/vectorbt

RUN python -m pip install --no-cache-dir -U pip setuptools wheel \
    && python -m pip install --no-cache-dir "/tmp/vectorbt${VBT_EXTRAS:+[${VBT_EXTRAS}]}" \
    && rm -rf /tmp/vectorbt

EXPOSE 8888

CMD ["start-notebook.py", "--ServerApp.ip=0.0.0.0", "--ServerApp.port=8888"]
```

**Docker Image Build Process**

```mermaid
graph TD
    base_image["quay.io/jupyter/scipy-notebook:python-3.11"]
    install_git["RUN apt-get install git"]
    set_user_workdir["USER ${NB_UID}<br/>WORKDIR /home/${NB_USER}/work"]
    copy_code["COPY . /tmp/vectorbt"]
    arg_vbt_extras["ARG VBT_EXTRAS=''<br/>(e.g., 'rust', 'full', 'full,rust')"]
    install_vectorbt["RUN pip install /tmp/vectorbt[${VBT_EXTRAS}]"]
    expose_port["EXPOSE 8888"]
    cmd_jupyter["CMD start-notebook.py"]

    base_image --> install_git
    install_git --> set_user_workdir
    set_user_workdir --> copy_code
    copy_code --> arg_vbt_extras
    arg_vbt_extras --> install_vectorbt
    install_vectorbt --> expose_port
    expose_port --> cmd_jupyter
```

The Dockerfile starts from a Jupyter SciPy notebook image, installs `git`, copies the `vectorbt` source, and installs it with optional extras specified by the `VBT_EXTRAS` build argument. It exposes port 8888 and starts Jupyter Notebook.

**Sources:** [Dockerfile:1-27]()

### Image Variants

Four Docker image variants are published, corresponding to the `matrix` in the `docker.yml` workflow:

**Base Image: `polakowo/vectorbt`**

Built with no extra dependencies (`VBT_EXTRAS=""`).
Contains:
- Jupyter Lab environment
- Core vectorbt dependencies (numpy, pandas, numba, plotly, etc.)
- Suitable for basic backtesting workflows

**Rust Image: `polakowo/vectorbt:rust`**

Built with `VBT_EXTRAS="rust"`.
Contains:
- Everything in base image
- `vectorbt-rust` for Rust-accelerated kernels

**Full Image: `polakowo/vectorbt:full`**

Built with `VBT_EXTRAS="full"`.
Contains:
- Everything in base image
- Data source integrations (yfinance, binance, ccxt, alpaca)
- External indicator libraries (TA-Lib, pandas-ta, ta)
- Parallel computing (ray)
- Notifications (telegram bot)
- Reporting (quantstats)

**Full-Rust Image: `polakowo/vectorbt:full-rust`**

Built with `VBT_EXTRAS="full,rust"`.
Contains:
- Everything in full image
- `vectorbt-rust` for Rust-accelerated kernels

**Sources:** [.github/workflows/docker.yml:43-63]()

### Using Docker Images

**Running Jupyter Lab**

```bash
# Run base image with mounted volume
docker run --rm -p 8888:8888 -v "$PWD":/home/jovyan/work polakowo/vectorbt

# Run full-rust image
docker run --rm -p 8888:8888 -v "$PWD":/home/jovyan/work polakowo/vectorbt:full-rust
```

This:
- Starts Jupyter Lab on port 8888.
- Mounts current directory to `/home/jovyan/work`.
- Removes container on exit (`--rm`).

**Specifying Version**

```bash
# Run specific version
docker run --rm -p 8888:8888 polakowo/vectorbt:1.1.0

# Run latest
docker run --rm -p 8888:8888 polakowo/vectorbt:latest
```

**Multi-Architecture Support**

Images are available for:
- `linux/amd64` (x86_64)
- `linux/arm64` (Apple Silicon, ARM servers)

Docker automatically selects the appropriate architecture.

**Sources:** [.github/workflows/docker.yml:101]()

---

## Build Process Summary

### Local Development Build

For local development and testing:

```bash
# Install in editable mode (development)
pip install -e .

# With all optional dependencies
pip install -e ".[all]"

# With specific dependency groups
pip install -e ".[test,docs]"
```

To develop the Rust extension:
```bash
# Install vectorbt with test-rust dependencies
pip install -e ".[test-rust]"

# Build and install the Rust extension
cd rust
maturin develop
```

**Sources:** [pyproject.toml:49-86](), [docs/docs/getting-started/contributing.md:10-17](), [docs/docs/getting-started/contributing.md:28-31]()

### Release Build Process

When creating a release, the automated workflow:

1.  **Version Tagging**: Tag the release in git with semantic version (e.g., `v1.1.0`).

2.  **Package Build**: GitHub Actions builds distributions:
    -   `vectorbt` source distribution (`.tar.gz`) and wheel distribution (`.whl`).
    -   `vectorbt-rust` source distribution (`.tar.gz`) and platform-specific wheel distributions (`.whl`).

3.  **PyPI Publishing**: Automatically publishes both `vectorbt-rust` and `vectorbt` to PyPI using trusted publishing.

4.  **Docker Images**: Builds and publishes multi-arch Docker images for `base`, `rust`, `full`, and `full-rust` variants.

5.  **Documentation**: Builds and deploys documentation to GitHub Pages.

**Sources:** [.github/workflows/pypi.yml:1-227](), [.github/workflows/docker.yml:1-109](), [.github/workflows/docs.yml:1-73]()

### Build Artifacts

| Artifact | Location | Purpose |
|----------|----------|---------|
| `vectorbt` Source distribution | `dist/vectorbt-<version>.tar.gz` | Source package for PyPI |
| `vectorbt` Wheel distribution | `dist/vectorbt-<version>-py3-none-any.whl` | Binary package for PyPI |
| `vectorbt-rust` Source distribution | `dist/vectorbt_rust-<version>.tar.gz` | Source package for PyPI |
| `vectorbt-rust` Wheel distribution | `dist/vectorbt_rust-<version>-<python_tag>-<platform_tag>.whl` | Binary package for PyPI |
| Docker base image | `polakowo/vectorbt:<version>` | Containerized environment |
| Docker rust image | `polakowo/vectorbt:<version>-rust` | Containerized environment with Rust engine |
| Docker full image | `polakowo/vectorbt:<version>-full` | Full-featured container |
| Docker full-rust image | `polakowo/vectorbt:<version>-full-rust` | Full-featured container with Rust engine |
| Documentation site | GitHub Pages | Published API and guides |

All build artifacts are automatically generated and published on release.

**Sources:** [.github/workflows/pypi.yml:40-45](), [.github/workflows/pypi.yml:69-73](), [.github/workflows/pypi.yml:164-168](), [.github/workflows/docker.yml:104-105]()

---

## Development Best Practices

### IDE Configuration

The repository includes configuration directories for common IDEs:

| Directory | IDE | Purpose |
|-----------|-----|---------|
| `.vscode/` | Visual Studio Code | Editor settings |
| `.idea/` | PyCharm/IntelliJ | IDE configuration |

These are excluded from version control to allow personal customization.

**Sources:** [.gitignore:18-19]()

### Virtual Environment Management

Store virtual environments in the `venvs/` directory (excluded from version control):

```bash
# Create virtual environment
python -m venv venvs/dev

# Activate (Unix)
source venvs/dev/bin/activate

# Activate (Windows)
venvs\dev\Scripts\activate

# Install in development mode
pip install -e ".[all]"
```

**Sources:** [.gitignore:10-11]()

### Jupyter Notebook Development

Jupyter notebook checkpoints are automatically excluded:

```bash
# Excluded: .ipynb_checkpoints
```

When developing with notebooks in the `examples/` directory, ensure checkpoints don't get committed.

**Sources:** [.gitignore:14-15]()

---

## Resources and Next Steps

### Community Resources

For notebooks, articles, and community help, see:
- Example notebooks: [Examples and Applications]()
- Getting help: [StackOverflow, GitHub Discussions, GitHub Issues]

**Sources:** [docs/docs/getting-started/usage.md:156-165]()

### Related Documentation

-   **Testing**: See [Testing Framework]() for running and writing tests.
-   **Installation**: See [Installation and Setup]() for end-user installation.
-   **Contributing**: See [Contributing]() for development setup and guidelines.

**Sources:** [docs/docs/getting-started/contributing.md:1-61]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/docs/assets/images/usage_bbands.gif](docs/docs/assets/images/usage_bbands.gif)
- [docs/docs/assets/images/usage_dmac_heatmap.gif](docs/docs/assets/images/usage_dmac_heatmap.gif)
- [docs/docs/assets/images/usage_dmac_portfolio.svg](docs/docs/assets/images/usage_dmac_portfolio.svg)
- [docs/docs/assets/images/usage_rand_scatter.svg](docs/docs/assets/images/usage_rand_scatter.svg)
- [docs/docs/assets/logo/apple-touch-icon.png](docs/docs/assets/logo/apple-touch-icon.png)
- [docs/docs/assets/logo/favicon-96x96.png](docs/docs/assets/logo/favicon-96x96.png)
- [docs/docs/assets/logo/favicon.ico](docs/docs/assets/logo/favicon.ico)
- [docs/docs/assets/logo/favicon.svg](docs/docs/assets/logo/favicon.svg)
- [docs/docs/assets/misc/AlgoTradingCookbook.jpg](docs/docs/assets/misc/AlgoTradingCookbook.jpg)
- [docs/docs/assets/stylesheets/extra.css](docs/docs/assets/stylesheets/extra.css)
- [docs/docs/getting-started/features.md](docs/docs/getting-started/features.md)
- [docs/docs/getting-started/installation.md](docs/docs/getting-started/installation.md)
- [docs/docs/getting-started/resources.md](docs/docs/getting-started/resources.md)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/docs/terms/index.md](docs/docs/terms/index.md)
- [docs/generate_api.py](docs/generate_api.py)
- [docs/mkdocs.yml](docs/mkdocs.yml)
- [docs/overrides/main.html](docs/overrides/main.html)
- [docs/templates/markdown.mako](docs/templates/markdown.mako)

</details>



This page covers the documentation infrastructure for the vectorbt repository: the MkDocs configuration, navigation layout, theme customization, HTML template overrides, CSS styling, and asset files. It does not cover the actual content written in those pages; for package installation and configuration, see page [Installation and Setup](#1.1), and for the package build system, see page [Creating Custom Signals](#10.2).

---

## Overview

The documentation lives entirely under the `docs/` subdirectory. It is built with [MkDocs](https://www.mkdocs.org/) using the [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) theme. The entry point for configuration is `docs/mkdocs.yml`.

```
docs/
├── mkdocs.yml               # MkDocs configuration
├── overrides/
│   └── main.html            # Jinja2 template overrides
├── generate_api.py          # Script to auto-generate API documentation
└── docs/
    ├── index.md             # Landing page
    ├── getting-started/     # Introductory pages
    ├── api/                 # Auto-generated API reference pages
    ├── terms/               # License and terms
    └── assets/
        ├── logo/            # SVG/PNG logo variants and favicons
        ├── images/          # Screenshots and example output images
        ├── stylesheets/
        │   └── extra.css    # Custom CSS overrides
        └── javascripts/
            └── extra.js     # Custom JavaScript
```

Sources: [docs/mkdocs.yml:1-111](), [docs/generate_api.py:1-37]()

---

## MkDocs Configuration

The main configuration file is [docs/mkdocs.yml:1-111](). The table below summarizes the top-level fields.

| Field | Value | Notes |
|---|---|---|
| `site_name` | `VectorBT` | Title shown in browser tab and header |
| `site_url` | `https://vectorbt.dev/` | Canonical URL for links |
| `repo_url` | `https://github.com/polakowo/vectorbt` | GitHub link in header |
| `edit_uri` | `""` | Disables the "edit this page" button |
| `theme.name` | `material` | Uses Material for MkDocs |
| `theme.custom_dir` | `overrides` | Path to Jinja2 override templates |

### Plugins

Two plugins are enabled:

| Plugin | Purpose |
|---|---|
| `search` | Enables the built-in search index |
| `minify` (`minify_html: true`) | Minifies HTML output for smaller page sizes |

Sources: [docs/mkdocs.yml:87-91]()

### Validation

```yaml
validation:
  absolute_links: ignore
```

Absolute links in Markdown are silently ignored rather than treated as warnings. [docs/mkdocs.yml:93-95]()

---

## Navigation Structure

The site navigation uses Material's tab-based layout (`navigation.tabs`). There are three top-level tabs, each mapping to a section in the `nav` key of `mkdocs.yml`.

**Navigation structure diagram:**

```mermaid
graph TD
    root["mkdocs.yml nav"]
    gs["Getting started"]
    api["API"]
    terms["Terms"]

    root --> gs
    root --> api
    root --> terms

    gs --> gs_index["index.md"]
    gs --> gs_features["getting-started/features.md"]
    gs --> gs_install["getting-started/installation.md"]
    gs --> gs_usage["getting-started/usage.md"]
    gs --> gs_resources["getting-started/resources.md"]
    gs --> gs_contrib["getting-started/contributing.md"]

    api --> api_placeholder["API: [] (populated by generate_api.py)"]

    terms --> terms_index["terms/index.md"]
    terms --> terms_license["terms/license.md"]
```

Sources: [docs/mkdocs.yml:97-111]()

### API Sub-navigation

The API section is dynamically generated by `docs/generate_api.py`. The `nav` entry for `API` is initially an empty list `API: []` [docs/mkdocs.yml:108](), which is then populated by the script. The script traverses the `vectorbt` Python package, extracts documentation, and renders it into Markdown files under `docs/docs/api/`. The navigation structure for the API section mirrors the Python module hierarchy. Each module typically has an `index.md` overview and one page per submodule file.

The `generate_api.py` script uses `mako` templates to render the Markdown files. The main template is `docs/templates/markdown.mako`.

Sources: [docs/mkdocs.yml:108](), [docs/generate_api.py:1-1267](), [docs/templates/markdown.mako:1-174]()

---

## Theme Configuration

The Material theme is configured under the `theme:` key.

| Option | Value |
|---|---|
| `name` | `material` |
| `language` | `en` |
| `scheme` | `default` (light) |
| `primary` color | `indigo` |
| `accent` color | `blue` |
| `font.text` | `Roboto` |
| `font.code` | `Roboto Mono` |
| `logo` | `assets/logo/logo-white.svg` |
| `favicon` | `assets/logo/favicon.svg` |
| `icon.repo` | `fontawesome/brands/github` |

Navigation features enabled:

| Feature flag | Effect |
|---|---|
| `navigation.tracking` | Updates URL fragment as user scrolls |
| `navigation.indexes` | Section index pages |
| `navigation.tabs` | Top-level tab navigation |
| `navigation.instant` | SPA-style instant page loads |
| `search.suggest` | Auto-completes search queries |
| `search.share` | Adds a share button to search |

Sources: [docs/mkdocs.yml:16-44]()

---

## Markdown Extensions

The site uses a significant set of `pymdownx` and built-in extensions.

```mermaid
graph LR
    md["Markdown source"]
    meta["meta\n(front matter)"]
    admonition["admonition\n(!!! note blocks)"]
    toc["toc\n(permalink: true)"]
    tables["tables"]
    superfences["pymdownx.superfences\n(code blocks)"]
    highlight["pymdownx.highlight\n(syntax coloring)"]
    tabbed["pymdownx.tabbed\n(alternate style)"]
    emoji["pymdownx.emoji\n(twemoji)"]
    magiclink["pymdownx.magiclink\n(repo shorthand)"]
    tasklist["pymdownx.tasklist"]
    snippets["pymdownx.snippets"]
    inlinehilite["pymdownx.inlinehilite"]
    mdihtml["md_in_html"]
    attr["attr_list\n(grid cards)"]
    footnotes["footnotes"]
    deflist["def_list"]

    md --> meta
    md --> admonition
    md --> toc
    md --> tables
    md --> superfences
    md --> highlight
    md --> tabbed
    md --> emoji
    md --> magiclink
    md --> tasklist
    md --> snippets
    md --> inlinehilite
    md --> mdihtml
    md --> attr
    md --> footnotes
    md --> deflist
```

Notable configuration:

- **`pymdownx.highlight`** extends Pygments with a custom language alias `pycon3` mapped to `pycon` with `python3: true`. This allows ` ```pycon ` fenced blocks throughout the docs to render as Python console sessions. [docs/mkdocs.yml:69-74]()
- **`pymdownx.magiclink`** is configured with `repo_url_shorthand: true`, `user: polakowo`, `repo: vectorbt` so bare `#123` issue references auto-link to the GitHub repository. [docs/mkdocs.yml:63-66]()
- **`pymdownx.emoji`** uses `material.extensions.emoji.twemoji` for the index and `material.extensions.emoji.to_svg` for rendering, enabling Material icon syntax (`:fontawesome-solid-wind:` etc.) used on the landing page. [docs/mkdocs.yml:67-68]()

Sources: [docs/mkdocs.yml:46-76]()

---

## Extra Assets

| Asset file | Loaded via | Purpose |
|---|---|---|
| `assets/javascripts/extra.js` | `extra_javascript` | Custom JS behavior |
| `assets/stylesheets/extra.css` | `extra_css` | CSS overrides |

Google Analytics is configured under `extra.analytics`:

```yaml
extra:
  analytics:
    provider: google
    property: G-4QLCS0J048
```

Sources: [docs/mkdocs.yml:77-86]()

---

## HTML Template Overrides

The `docs/overrides/main.html` file extends Material's `base.html` template using Jinja2 block inheritance. It overrides three blocks.

**Template override structure:**

```mermaid
graph TD
    base["base.html\n(Material theme)"]
    main["overrides/main.html\n(extends base.html)"]
    extrahead["block extrahead\nOpenGraph meta tags\nFavicon link tags"]
    announce["block announce\nVectorBT PRO banner"]
    content["block content\ncalls super()\nappends sponsorship footer"]

    base --> main
    main --> extrahead
    main --> announce
    main --> content
```

Sources: [docs/overrides/main.html:1-66]()

### `block extrahead`

Injects `<meta property="og:*">` tags for social sharing. The logic reads from page frontmatter keys:

| Frontmatter key | Mapped to |
|---|---|
| `og_title` or `title` | `og:title` |
| `og_type` | `og:type` (defaults to `website`) |
| `og_image` | `og:image:url` (falls back to `/assets/logo/social-512x512.png`) |
| `og_image_type` | `og:image:type` (defaults to `image/png`) |
| `description` | `og:description` |

Also injects Apple Touch Icon, SVG favicon, PNG favicons (96x96, 180x180), web manifest, and shortcut icon links. All reference paths under `/assets/logo/`.

Sources: [docs/overrides/main.html:3-46]()

### `block announce`

Renders a dismissible banner linking to `https://vectorbt.pro/` with the text "Get access to VectorBT PRO and join our quant army!". [docs/overrides/main.html:48-50]()

### `block content`

Calls `{{ super() }}` (renders normal page content), then conditionally appends a `<footer class="sponsorship">` element if `config.theme.sponsor` is set. The footer contains a pulsing heart icon (animated via CSS) linking to the sponsor URL (configured as `https://github.com/sponsors/polakowo` in `mkdocs.yml`). [docs/overrides/main.html:52-66]()

---

## CSS Customizations

`docs/docs/assets/stylesheets/extra.css` adds the following:

| Class / Selector | Purpose |
|---|---|
| `.dobjtype` | Inline label for object type in API docs; lighter text color, 80% font size |
| `.githublink` | GitHub source link in API docs; lighter color with accent on hover |
| `.twemoji.heart-throb svg`, `.twemoji.heart-throb-hover svg` | Applies a CSS `@keyframes pulse` animation to the sponsor heart icon |
| `.sponsorship` | Centers the footer sponsorship block |
| `footer.sponsorship hr` | Renders short horizontal rules flanking the heart icon |
| `.grid.cards li:last-of-type` | Gives the last card in a grid a drop-shadow box (`--md-shadow-z3`) and transparent border, used to highlight the "VectorBT PRO" card on the landing page |
| `.highlight .gp, .highlight .go` | Sets `user-select: none` on Python console prompt characters (`>>>`) and output lines so they are excluded from copy-paste |
| `.resources-grid`, `.resource-card`, `.feature-embed` | Styles for resource cards and embedded iframes used in `getting-started/resources.md` and `getting-started/features.md`. |

Sources: [docs/docs/assets/stylesheets/extra.css:1-215]()

---

## Logo and Favicon Assets

All brand assets reside in `docs/docs/assets/logo/`. The key files referenced across configuration and templates are:

| File | Where referenced | Notes |
|---|---|---|
| `logo-white.svg` | `mkdocs.yml` `theme.logo` | Header logo (white, for dark header) |
| `favicon.svg` | `mkdocs.yml` `theme.favicon`, `overrides/main.html` | SVG favicon for modern browsers |
| `favicon.ico` | `overrides/main.html` | ICO favicon for older browsers |
| `favicon-96x96.png` | `overrides/main.html` | 96x96 PNG favicon |
| `apple-touch-icon.png` | `overrides/main.html` | iOS home screen icon |
| `social-512x512.png` | `overrides/main.html` | OpenGraph fallback image |
| `header.svg` | `docs/index.md` | VectorBT open-source header banner |
| `header-pro.svg` | `docs/index.md` | VectorBT PRO header banner |
| `site.webmanifest` | `overrides/main.html` | PWA web manifest |

Sources: [docs/overrides/main.html:40-45](), [docs/mkdocs.yml:41-42](), [docs/docs/index.md:8-16]()

---

## Landing Page Structure

`docs/docs/index.md` uses Material's `md_in_html` and `attr_list` extensions to render a grid of feature cards. The file includes front matter with `title: Getting started`. The main sections are:

1. Two header SVG banners (VectorBT PRO and open-source) [docs/docs/index.md:7-16]()
2. **What is VectorBT?** — prose introduction [docs/docs/index.md:18-33]()
3. **Why VectorBT?** — positioning against other backtesting libraries [docs/docs/index.md:141-149]()
4. **How it works** — conceptual explanation of vectorized backtesting [docs/docs/index.md:151-168]()
5. **Example** — fully annotated DMAC strategy walkthrough with `pycon` code blocks [docs/docs/index.md:170-437]()
6. **Disclaimer** — legal notice

The example section progresses from single-symbol single-parameter to multi-symbol multi-period backtests, demonstrating how the system handles parameter broadcasting into MultiIndex DataFrames.

Sources: [docs/docs/index.md:1-437]()

---

## API Generation (`generate_api.py`)

The `docs/generate_api.py` script is responsible for automatically generating the API reference documentation. It is a modified derivative of `pdoc3`.

**API Generation Process:**

```mermaid
graph TD
    A[Python Source Code] --> B{inspect.getmembers}
    B --> C[Docstring Extraction]
    C --> D[PEP 224 Variable Docstrings]
    D --> E[Mako Templates]
    E --> F[Markdown Files in docs/docs/api/]
    F --> G[mkdocs.yml nav update]
```

1.  **Inspection**: The script uses Python's `inspect` module to dynamically load and introspect the `vectorbt` package. It identifies modules, classes, functions, and variables. [docs/generate_api.py:109-110]()
2.  **Docstring Extraction**: Standard Python docstrings are extracted.
3.  **PEP 224 Docstrings**: The script also supports PEP 224-style variable docstrings (comments like `#:`) for variables and instance attributes. [docs/generate_api.py:98-190]()
4.  **Mako Templates**: The extracted information, including docstrings, type hints, and member lists, is passed to Mako templates. The primary template is `docs/templates/markdown.mako`. This template defines how each Python object (module, class, function, variable) is rendered into Markdown. [docs/generate_api.py:39-43](), [docs/templates/markdown.mako:1-174]()
    *   `format_heading`: Generates Markdown headings with object type, GitHub source link, and anchor. [docs/templates/markdown.mako:23-33]()
    *   `callable_to_markdown`: Formats function/method signatures. [docs/templates/markdown.mako:35-57]()
    *   `dobj_to_markdown`: Renders the heading, signature (if callable), and docstring. [docs/templates/markdown.mako:59-66]()
    *   The template iterates through modules, classes, functions, and variables, generating a Markdown file for each. It also handles superclasses, subclasses, and inherited members. [docs/templates/markdown.mako:86-174]()
5.  **Markdown Output**: The rendered Markdown files are saved under `docs/docs/api/`.
6.  **Navigation Update**: The script updates the `nav` section in `mkdocs.yml` to include the newly generated API pages, ensuring they appear in the documentation's navigation menu.

The script also handles blacklisting and whitelisting of members using `__pdoc__` attributes in the Python source code. [docs/generate_api.py:193-209]()

Sources: [docs/generate_api.py:1-1267](), [docs/templates/markdown.mako:1-174]()

---

## Interactive HTML Assets

Some documentation pages, particularly in `getting-started/features.md`, embed interactive Plotly charts. These are pre-generated as standalone HTML files and then embedded using `<iframe>` tags.

For example, the Geometric Brownian Motion data generation example embeds `docs/docs/assets/interactive/features_gbm_data.html`. [docs/docs/getting-started/features.md:119-127]() Similarly, the rolling split example embeds `docs/docs/assets/interactive/features_rolling_split.html`. [docs/docs/getting-started/features.md:162-170]()

These interactive HTML files are typically generated by running the example notebooks or scripts and saving the Plotly figures as HTML.

Sources: [docs/docs/getting-started/features.md:119-127](), [docs/docs/getting-started/features.md:162-170]()

---

## Building and Serving the Documentation Locally

The standard MkDocs commands apply. From the `docs/` directory (where `mkdocs.yml` lives):

```sh
# Install dependencies
pip install mkdocs-material mkdocs-minify-plugin mako

# Generate API documentation
python generate_api.py

# Serve with live reload
mkdocs serve

# Build static site to docs/site/
mkdocs build
```

The built output goes to `docs/site/` by default (not tracked in the repository). The `minify` plugin runs during `mkdocs build` to compress the HTML output.

Sources: [docs/mkdocs.yml:87-91](), [docs/generate_api.py:1-1267]()

---

# Page: Type System and Utility Modules

# 11.4. Type System and Utility Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_utils.py](tests/test_utils.py)
- [vectorbt/_typing.py](vectorbt/_typing.py)
- [vectorbt/utils/checks.py](vectorbt/utils/checks.py)
- [vectorbt/utils/datetime_.py](vectorbt/utils/datetime_.py)
- [vectorbt/utils/docs.py](vectorbt/utils/docs.py)
- [vectorbt/utils/image_.py](vectorbt/utils/image_.py)

</details>



This page documents the core type aliases defined in `vectorbt/_typing.py` and the various utility modules found within the `vectorbt/utils/` package. These modules provide foundational functionalities such as type checking, datetime manipulation, documentation generation, image processing, configuration management, and other shared helpers that are used throughout the `vectorbt` codebase.

## Type System (`vectorbt/_typing.py`)

The `vectorbt/_typing.py` module [vectorbt/_typing.py:1-155]() centralizes type aliases and protocols used across the entire `vectorbt` library. This improves code readability, maintainability, and enables static type checking.

### Core Type Aliases

The module defines several categories of type aliases:

*   **Generic Types**: `T`, `F` are `TypeVar` instances for generic programming [vectorbt/_typing.py:25-26]().
*   **Scalars**: `Scalar`, `Number`, `Int`, `Float`, `IntFloat` define various numerical and basic scalar types [vectorbt/_typing.py:29-34]().
*   **Basic Sequences**: `MaybeTuple`, `MaybeList`, `TupleList`, `MaybeTupleList`, `MaybeIterable`, `MaybeSequence` provide flexible types for single items or collections [vectorbt/_typing.py:37-41]().
*   **Arrays**: This is a crucial section, defining types for NumPy arrays and Pandas objects.
    *   `SupportsArray` [vectorbt/_typing.py:45-47]() is a `Protocol` for objects that can be converted to a NumPy array.
    *   `DTypeLike`, `PandasDTypeLike`, `Shape`, `RelaxedShape` define types related to array structure [vectorbt/_typing.py:49-53]().
    *   `Array`, `Array1d`, `Array2d`, `Array3d` specify NumPy array dimensions [vectorbt/_typing.py:54-57]().
    *   `Record`, `RecordArray`, `RecArray` are for structured NumPy arrays [vectorbt/_typing.py:58-60]().
    *   `MaybeArray`, `SeriesFrame`, `MaybeSeries`, `MaybeSeriesFrame`, `AnyArray`, `AnyArray1d`, `AnyArray2d` combine NumPy arrays and Pandas Series/DataFrames [vectorbt/_typing.py:61-66]().
    *   `_ArrayLike`, `ArrayLike`, `IndexLike`, `ArrayLikeSequence` are general types for array-like inputs that can be converted to arrays or indices [vectorbt/_typing.py:67-71]().
*   **Labels**: `Label`, `Labels`, `Level`, `LevelSequence`, `MaybeLevelSequence` are used for indexing and column/level names [vectorbt/_typing.py:73-77]().
*   **Datetime**: `FrequencyLike`, `PandasFrequencyLike`, `TimezoneLike`, `DatetimeLikeIndex`, `DatetimeLike` define types for time-related data and frequencies [vectorbt/_typing.py:80-84](). `SupportsTZInfo` is a protocol for objects with timezone information [vectorbt/_typing.py:87-90]().
*   **Indexing**: `PandasIndexingFunc` is a callable type for Pandas indexing operations [vectorbt/_typing.py:93]().
*   **Grouping**: `GroupByLike`, `PandasGroupByLike` define types for grouping operations [vectorbt/_typing.py:95-96]().
*   **Wrapping**: `NameIndex` is used for index names [vectorbt/_typing.py:99]().
*   **Config**: `DictLike`, `DictLikeSequence`, `Args`, `ArgsLike`, `Kwargs`, `KwargsLike`, `KwargsLikeSequence`, `FileName` are used for configuration dictionaries, arguments, and file paths [vectorbt/_typing.py:102-109]().
*   **Data**: `Data` is a dictionary mapping labels to Series or DataFrames [vectorbt/_typing.py:112]().
*   **Plotting**: `TraceName`, `TraceNames` are for Plotly trace names [vectorbt/_typing.py:115-116]().
*   **Generic Functions**: `ApplyFunc`, `RowApplyFunc`, `RollApplyFunc`, `RollMatrixApplyFunc`, `GroupByApplyFunc`, `GroupByMatrixApplyFunc`, `ApplyMapFunc`, `FilterFunc`, `ReduceFunc`, `ReduceArrayFunc`, `GroupReduceFunc`, `FlatGroupReduceFunc`, `GroupReduceArrayFunc`, `FlatGroupReduceArrayFunc`, `GroupSqueezeFunc` define various callable types for array manipulation and reduction, often used with Numba [vectorbt/_typing.py:119-136]().
*   **Signals**: `ChoiceFunc`, `RankFunc` are specific callable types for signal generation and ranking [vectorbt/_typing.py:139-140]().
*   **Records**: `ColRange`, `ColMap`, `MappedApplyFunc`, `RecordApplyFunc`, `RecordMapFunc`, `MaskInOutMapFunc` are types related to the records system [vectorbt/_typing.py:143-147]().
*   **Indicators**: `Param`, `Params` are for indicator parameters [vectorbt/_typing.py:150-151]().
*   **Mappings**: `Enum`, `MappingLike` are for enumeration and mapping types [vectorbt/_typing.py:154-155]().

### Type System Diagram

```mermaid
graph TD
    subgraph "vectorbt/_typing.py"
        A[Scalar] --> B[Number]
        B --> C[Int]
        B --> D[Float]
        C --> E[IntFloat]
        D --> E
        A --> F[MaybeTuple]
        A --> G[MaybeList]
        A --> H[TupleList]
        F --> I[MaybeTupleList]
        G --> I
        H --> I
        A --> J[MaybeIterable]
        A --> K[MaybeSequence]

        L[SupportsArray]
        M[Array]
        N[Array1d]
        O[Array2d]
        P[Array3d]
        Q[Record]
        R[RecordArray]
        S[RecArray]
        T[Series]
        U[Frame]
        V[Index]

        L --> W[ArrayLike]
        M --> W
        N --> W
        O --> W
        P --> W
        Q --> W
        R --> W
        S --> W
        T --> W
        U --> W
        V --> W

        M --> X[AnyArray]
        T --> X
        U --> X
        N --> Y[AnyArray1d]
        T --> Y
        O --> Z[AnyArray2d]
        U --> Z

        AA[Label]
        AA --> BB[Labels]
        AA --> CC[Level]
        CC --> DD[LevelSequence]
        CC --> EE[MaybeLevelSequence]

        FF[FrequencyLike]
        GG[TimezoneLike]
        HH[DatetimeLike]
        II[SupportsTZInfo]

        JJ[DictLike]
        KK[Args]
        LL[Kwargs]
        JJ --> MM[DictLikeSequence]
        KK --> NN[ArgsLike]
        LL --> OO[KwargsLike]
        OO --> PP[KwargsLikeSequence]
        QQ[FileName]

        RR[ApplyFunc]
        SS[ChoiceFunc]
        TT[MappedApplyFunc]
        UU[Param]
        UU --> VV[Params]
    end
```
**Type System Overview**
This diagram illustrates the relationships between various type aliases defined in `vectorbt/_typing.py`. It categorizes types into scalars, sequences, arrays, labels, datetime, configuration, and function signatures, showing how more specific types often derive from or combine more general ones.
Sources: [vectorbt/_typing.py:1-155]()

## Utility Modules (`vectorbt/utils/`)

The `vectorbt/utils/` directory contains a collection of modules providing general-purpose utilities. These modules are designed to be lightweight and reusable across different parts of the `vectorbt` library.

### `vectorbt/utils/checks.py`

This module [vectorbt/utils/checks.py:1-634]() provides a comprehensive set of functions for runtime validation and type checking. It's essential for ensuring that inputs to functions and methods conform to expected types and structures.

#### Key Functions

*   **Pandas/NumPy Type Checks**:
    *   `is_np_array(arg)`: Checks if `arg` is a NumPy array [vectorbt/utils/checks.py:22-24]().
    *   `is_series(arg)`: Checks if `arg` is a Pandas Series [vectorbt/utils/checks.py:27-29]().
    *   `is_index(arg)`: Checks if `arg` is a Pandas Index [vectorbt/utils/checks.py:32-34]().
    *   `is_frame(arg)`: Checks if `arg` is a Pandas DataFrame [vectorbt/utils/checks.py:37-39]().
    *   `is_pandas(arg)`: Checks if `arg` is a Pandas Series or DataFrame [vectorbt/utils/checks.py:42-44]().
    *   `is_any_array(arg)`: Checks if `arg` is any of NumPy array, Pandas Series, or DataFrame [vectorbt/utils/checks.py:47-49]().
    *   `_to_any_array(arg)`: Converts an array-like object to an array, preserving Pandas objects [vectorbt/utils/checks.py:52-58]().
*   **Sequence/Iterable Checks**:
    *   `is_sequence(arg)`: Checks if `arg` is a sequence (supports `len()` and slicing) [vectorbt/utils/checks.py:61-69]().
    *   `is_iterable(arg)`: Checks if `arg` is iterable [vectorbt/utils/checks.py:72-78]().
*   **Engine-Related Checks**:
    *   `is_numba_func(arg, func_suffix="_nb")`: Checks if `arg` is a Numba-compiled function, considering `NUMBA_DISABLE_JIT` and naming conventions [vectorbt/utils/checks.py:81-94]().
    *   `is_rust_func(arg, func_suffix="_rs")`: Checks if `arg` is a Rust-backed function, based on module name or suffix [vectorbt/utils/checks.py:97-111]().
    *   `is_engine_dispatch_func(arg, func_suffix=None)`: Checks if `arg` is an engine-neutral dispatch function, typically found in `.dispatch` modules and accepting an `engine` argument [vectorbt/utils/checks.py:114-124]().
    *   `is_engine_compatible_func(func, engine=None, func_suffix=None)`: Determines if a function is compatible with a specified engine (`'auto'`, `'numba'`, `'rust'`) [vectorbt/utils/checks.py:127-142]().
*   **Other Checks**:
    *   `is_hashable(arg)`: Checks if `arg` can be hashed [vectorbt/utils/checks.py:145-155]().
    *   `is_index_equal(arg1, arg2, strict=True)`: Compares two Pandas Index objects, optionally checking names [vectorbt/utils/checks.py:158-171]().
    *   `is_default_index(arg)`: Checks if an index is a basic `pd.RangeIndex` [vectorbt/utils/checks.py:174-176]().
    *   `is_namedtuple(x)`: Checks if `x` is an instance of a namedtuple [vectorbt/utils/checks.py:179-189]().
    *   `func_accepts_arg(func, arg_name, arg_kind=None)`: Checks if a function's signature accepts a specific argument by name and kind [vectorbt/utils/checks.py:192-201]().

#### `checks` Module Diagram

```mermaid
graph TD
    subgraph "vectorbt/utils/checks.py"
        A[is_np_array] --> B{Is NumPy Array?}
        C[is_series] --> D{Is Pandas Series?}
        E[is_frame] --> F{Is Pandas DataFrame?}
        G[is_pandas] --> D & F
        H[is_any_array] --> B & D & F
        I[_to_any_array] --> H

        J[is_sequence] --> K{Is Sequence?}
        L[is_iterable] --> M{Is Iterable?}

        N[is_numba_func] --> O{Is Numba Func?}
        P[is_rust_func] --> Q{Is Rust Func?}
        R[is_engine_dispatch_func] --> S{Is Dispatch Func?}
        T[is_engine_compatible_func] --> O & Q & S

        U[is_hashable] --> V{Is Hashable?}
        W[is_index_equal] --> X{Are Indexes Equal?}
        Y[is_default_index] --> X
        Z[is_namedtuple] --> AA{Is NamedTuple?}
        AB[func_accepts_arg] --> AC{Func Accepts Arg?}
    end
```
**`vectorbt/utils/checks.py` Functionality**
This diagram illustrates the primary functions within the `checks` module, categorizing them by the type of validation they perform. It shows how some checks build upon others (e.g., `is_any_array` uses `is_np_array`, `is_series`, `is_frame`).
Sources: [vectorbt/utils/checks.py:1-634]()

### `vectorbt/utils/datetime_.py`

This module [vectorbt/utils/datetime_.py:1-175]() provides utilities for handling dates, times, and timezones, building upon Python's `datetime` and Pandas' `Timestamp` objects.

#### Key Functions

*   `freq_to_timedelta(arg)`: Converts a frequency string or object to a `pd.Timedelta` [vectorbt/utils/datetime_.py:18-25]().
*   `get_utc_tz()`: Returns the UTC timezone object [vectorbt/utils/datetime_.py:28-30]().
*   `get_local_tz()`: Returns the local timezone object [vectorbt/utils/datetime_.py:33-35]().
*   `convert_tzaware_time(t, tz_out)`: Converts a timezone-aware `datetime.time` to a new timezone, returning a timezone-aware `time` object [vectorbt/utils/datetime_.py:38-42]().
*   `tzaware_to_naive_time(t, tz_out)`: Converts a timezone-aware `datetime.time` to a naive `time` object in a specified timezone [vectorbt/utils/datetime_.py:45-49]().
*   `naive_to_tzaware_time(t, tz_out)`: Converts a naive `datetime.time` to a timezone-aware `time` object in a specified timezone [vectorbt/utils/datetime_.py:52-56]().
*   `convert_naive_time(t, tz_out)`: Converts a naive `datetime.time` to a naive `time` object in a specified timezone [vectorbt/utils/datetime_.py:59-63]().
*   `is_tz_aware(dt)`: Checks if a datetime object is timezone-aware [vectorbt/utils/datetime_.py:66-71]().
*   `to_timezone(tz, to_py_timezone=None, **kwargs)`: Parses various inputs (string, int, float, timedelta) into a `tzinfo` object, using `pytz` and `dateparser` [vectorbt/utils/datetime_.py:74-108]().
*   `to_tzaware_datetime(dt_like, naive_tz=None, tz=None, **kwargs)`: Parses various datetime-like inputs into a timezone-aware `datetime.datetime` object, handling localization and conversion [vectorbt/utils/datetime_.py:111-156]().
*   `datetime_to_ms(dt)`: Converts a `datetime` object to milliseconds since the epoch [vectorbt/utils/datetime_.py:159-161]().
*   `interval_to_ms(interval)`: Converts an interval string (e.g., "1m", "1h") to milliseconds [vectorbt/utils/datetime_.py:164-175]().

Sources: [vectorbt/utils/datetime_.py:1-175]()

### `vectorbt/utils/docs.py`

This module [vectorbt/utils/docs.py:1-69]() provides utilities specifically for generating documentation, particularly for converting Python objects into a JSON-friendly format.

#### Key Classes and Functions

*   `Documented` class [vectorbt/utils/docs.py:13-29](): An abstract base class for objects that can be converted into a documentation string via `to_doc()`. Its `__str__` method calls `to_doc()`.
*   `SafeToStr` class [vectorbt/utils/docs.py:32-34](): A marker class for objects that can be safely converted to a string representation for documentation purposes.
*   `prepare_for_doc(obj, replace=None, path=None)` [vectorbt/utils/docs.py:35-63](): Recursively prepares an object for documentation. It handles:
    *   `SafeToStr` objects (converts to string).
    *   NumPy dtypes with fields (converts to a dictionary of field names and types).
    *   Namedtuples (converts to dictionary).
    *   Tuples and lists (recursively processes elements).
    *   Dictionaries (recursively processes values, applies replacements based on `path`).
    *   NumPy arrays (returns string representation including shape).
    *   Other objects are returned as-is.
*   `to_doc(obj, replace=None, path=None, **kwargs)` [vectorbt/utils/docs.py:66-69](): Converts an object to a JSON string after preparing it with `prepare_for_doc()`. It uses `json.dumps` with `indent=4` and `default=str` by default.

Sources: [vectorbt/utils/docs.py:1-69]()

### `vectorbt/utils/image_.py`

This module [vectorbt/utils/image_.py:1-87]() provides utilities for image manipulation, primarily for stacking image arrays and creating animations.

#### Key Functions

*   `hstack_image_arrays(a, b)`: Horizontally stacks two NumPy image arrays (3D: height, width, channels). It pads with white pixels if heights differ [vectorbt/utils/image_.py:14-21]().
*   `vstack_image_arrays(a, b)`: Vertically stacks two NumPy image arrays. It pads with white pixels if widths differ [vectorbt/utils/image_.py:24-31]().
*   `save_animation(fname, index, plot_func, *args, delta=None, step=1, fps=3, writer_kwargs=None, show_progress=True, tqdm_kwargs=None, to_image_kwargs=None, **kwargs)`: Saves an animation to a file.
    *   It iterates over a given `index`, calling `plot_func` for each segment.
    *   `plot_func` should return a Plotly figure, an image readable by `imageio.imread`, or a NumPy array.
    *   Plotly figures are converted to PNG images using `fig.to_image()` [vectorbt/utils/image_.py:83-84]().
    *   Uses `imageio.get_writer` to create the animation, with `fps` controlling the duration [vectorbt/utils/image_.py:80-87]().
    *   Includes a progress bar using `tqdm` [vectorbt/utils/image_.py:82]().

Sources: [vectorbt/utils/image_.py:1-87]()

### Other Utility Modules

The `vectorbt/utils/` package contains several other utility modules, each serving a specific purpose:

*   `vectorbt/utils/array_.py`: Provides functions for array manipulation, such as reshaping, indexing, combining, and broadcasting.
*   `vectorbt/utils/attr_.py`: Utilities for attribute management, including dynamic attribute creation and caching.
*   `vectorbt/utils/config.py`: Handles configuration management, including the `Config` class and functions for copying, updating, and merging dictionaries. This is fundamental to `vbt.settings`.
*   `vectorbt/utils/decorators.py`: Contains various decorators for common tasks like caching, logging, and argument validation.
*   `vectorbt/utils/enum_.py`: Provides utilities for working with enumerations.
*   `vectorbt/utils/figure.py`: Helpers for creating and manipulating Plotly figures.
*   `vectorbt/utils/mapping.py`: Functions for mapping and transforming data.
*   `vectorbt/utils/math_.py`: Mathematical utility functions.
*   `vectorbt/utils/module_.py`: Utilities for module introspection and dynamic loading.
*   `vectorbt/utils/params.py`: Functions for handling and validating parameters, often used in conjunction with `IndicatorFactory`.
*   `vectorbt/utils/random_.py`: Random number generation utilities.
*   `vectorbt/utils/schedule_.py`: Functionality for scheduling tasks, used by `DataUpdater`.
*   `vectorbt/utils/tags.py`: Utilities for tagging objects, potentially for filtering or categorization.
*   `vectorbt/utils/template.py`: Templating utilities, likely for generating code or documentation.

These modules collectively form the backbone of `vectorbt`, providing robust and efficient solutions for common programming patterns and data handling challenges.

Sources: [tests/test_utils.py:14-31]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/assets/images/usage_bbands.gif](docs/docs/assets/images/usage_bbands.gif)
- [docs/docs/assets/images/usage_dmac_heatmap.gif](docs/docs/assets/images/usage_dmac_heatmap.gif)
- [docs/docs/assets/images/usage_dmac_portfolio.svg](docs/docs/assets/images/usage_dmac_portfolio.svg)
- [docs/docs/assets/images/usage_rand_scatter.svg](docs/docs/assets/images/usage_rand_scatter.svg)
- [docs/docs/terms/index.md](docs/docs/terms/index.md)
- [tests/notebooks/portfolio.ipynb](tests/notebooks/portfolio.ipynb)
- [tests/notebooks/records.ipynb](tests/notebooks/records.ipynb)
- [vectorbt/_engine.py](vectorbt/_engine.py)
- [vectorbt/base/array_wrapper.py](vectorbt/base/array_wrapper.py)
- [vectorbt/indicators/dispatch.py](vectorbt/indicators/dispatch.py)
- [vectorbt/labels/dispatch.py](vectorbt/labels/dispatch.py)
- [vectorbt/labels/enums.py](vectorbt/labels/enums.py)
- [vectorbt/portfolio/enums.py](vectorbt/portfolio/enums.py)
- [vectorbt/portfolio/logs.py](vectorbt/portfolio/logs.py)
- [vectorbt/signals/enums.py](vectorbt/signals/enums.py)
- [vectorbt/utils/config.py](vectorbt/utils/config.py)

</details>



This page defines key terms, jargon, and abbreviations used throughout the vectorbt codebase. Understanding these terms is crucial for navigating the library's architecture and functionality.

## Core Concepts

### accessor
A pandas accessor is a way to extend pandas objects (Series and DataFrame) with custom functionality. In vectorbt, accessors are typically registered under the `.vbt` namespace, allowing users to call vectorbt-specific methods directly on pandas objects. For example, `price.vbt.ohlcv` provides OHLCV-related methods.
Sources: [vectorbt/base/array_wrapper.py:85-86]()

### ArrayWrapper
The `ArrayWrapper` class is a foundational component in vectorbt. It wraps NumPy arrays and attaches pandas metadata (index, columns, frequency) to them, enabling vectorbt to perform computations efficiently using NumPy/Numba/Rust while maintaining pandas-like indexing and labeling. It also integrates with `ColumnGrouper` for handling grouped data.
Sources: [vectorbt/base/array_wrapper.py:6-10]()

```mermaid
graph TD
    A[Pandas Series/DataFrame] --> B{Extract Data & Metadata};
    B --> C[NumPy Array];
    B --> D[Index];
    B --> E[Columns];
    B --> F[Frequency];
    C -- "Wrapped by" --> G[ArrayWrapper];
    D -- "Stored in" --> G;
    E -- "Stored in" --> G;
    F -- "Stored in" --> G;
    G -- "Provides methods like" --> H[wrap(array)];
    G -- "Provides methods like" --> I[wrap_reduced(array)];
    G -- "Integrates with" --> J[ColumnGrouper];
    H --> K[Pandas Series/DataFrame];
    I --> L[Pandas Series/DataFrame];
```
**ArrayWrapper Data Flow**

### ColumnGrouper
`ColumnGrouper` is a utility class that manages column grouping logic. It allows operations to be performed on groups of columns rather than individual columns, which is essential for multi-asset backtesting where assets might be grouped by sector, currency, or other criteria. It's tightly integrated with `ArrayWrapper`.
Sources: [vectorbt/base/array_wrapper.py:110-111]()

### ColumnMapper
`ColumnMapper` is a component within `Records` that helps map record entries to their corresponding columns and groups. It provides methods like `col_arr` and `col_range` to efficiently retrieve column and group indices for each record.
Sources: [tests/notebooks/records.ipynb:162-182]()

### MappedArray
`MappedArray` is a specialized array type used within the `Records` system. It allows for efficient field extraction, masking, sorting, and statistical reductions on structured NumPy arrays that represent records (e.g., orders, trades). It can be converted to a pandas DataFrame using `to_pd()`.
Sources: No direct definition, but its usage is implied by `Records` and its methods.

### Records
The `Records` class is a base class for storing sparse event data generated during portfolio simulations, such as orders, trades, and logs. It uses structured NumPy arrays for storage and provides methods for filtering, sorting, and analyzing these records. Subclasses include `Orders`, `Trades`, `EntryTrades`, `ExitTrades`, `Positions`, and `Logs`.
Sources: [vectorbt/portfolio/logs.py:6-8](), [vectorbt/records/base.py]()

```mermaid
graph TD
    A[Portfolio Simulation] --> B[Raw Event Data];
    B --> C[Structured NumPy Array];
    C -- "Wrapped by" --> D[Records];
    D -- "Uses" --> E[ColumnMapper];
    D -- "Provides access to" --> F[MappedArray];
    D -- "Subclasses" --> G[Orders];
    D -- "Subclasses" --> H[Trades];
    D -- "Subclasses" --> I[Logs];
    F -- "Operations" --> J[Field Extraction];
    F -- "Operations" --> K[Filtering];
    F -- "Operations" --> L[Statistical Reductions];
```
**Records System Overview**

### nb module
The `nb` module (e.g., `vectorbt/portfolio/nb.py`, `vectorbt/indicators/nb.py`) contains Numba-compiled functions. These functions are optimized for performance and are used for core computational logic across various parts of the library, such as portfolio simulation, indicator calculations, and signal generation.
Sources: [vectorbt/labels/dispatch.py:43-45](), [vectorbt/indicators/dispatch.py:32-34]()

### dispatch module
The `dispatch` module (e.g., `vectorbt/portfolio/dispatch.py`, `vectorbt/indicators/dispatch.py`) acts as an engine-neutral layer. It routes function calls to either the Numba-compiled functions (`nb` module) or the Rust-compiled functions (from `vectorbt_rust`) based on the configured `engine` setting.
Sources: [vectorbt/labels/dispatch.py:4-5](), [vectorbt/indicators/dispatch.py:4-5]()

### engine ('auto'/'numba'/'rust')
The `engine` setting controls which computational backend vectorbt uses.
- `'auto'`: Automatically selects the best available engine (prefers Rust if `vectorbt-rust` is installed and compatible, otherwise falls back to Numba).
- `'numba'`: Forces the use of Numba-compiled functions.
- `'rust'`: Forces the use of Rust-compiled functions. This requires the `vectorbt-rust` package to be installed.
Sources: [vectorbt/_engine.py:30-31](), [vectorbt/labels/dispatch.py:27-37](), [vectorbt/indicators/dispatch.py:25-31]()

### RustSupport
A dataclass that encapsulates the result of checking whether a particular function call is compatible with the Rust engine. It indicates if Rust is `supported`, provides a `reason` if not, and lists any `conversions` required for arrays before dispatching to Rust.
Sources: [vectorbt/_engine.py:29-49]()

### flexible indexing
Flexible indexing refers to vectorbt's ability to handle various input shapes and automatically broadcast them to match the expected dimensions for computations. This is managed by `ArrayWrapper` and related utility functions, allowing users to pass scalars, 1D arrays, or 2D arrays where appropriate.
Sources: No direct definition, but implied by `ArrayWrapper`'s role in reshaping and handling different dimensions.

### broadcasting
Broadcasting in vectorbt extends NumPy's broadcasting rules to pandas objects. It allows operations between arrays of different shapes by automatically expanding the smaller array along singleton dimensions to match the larger array's shape. This is crucial for applying parameters or signals across multiple assets or timeframes.
Sources: No direct definition, but implied by `ArrayWrapper`'s role in reshaping and handling different dimensions.

### call_seq
`call_seq` (call sequence) determines the order in which orders are processed within a single time step when multiple orders occur simultaneously across different columns or groups. Options include `Default` (left to right), `Reversed` (right to left), `Random`, and `Auto` (dynamically based on order value). This is particularly relevant in portfolio simulations with `cash_sharing`.
Sources: [vectorbt/portfolio/enums.py:90-113](), [tests/notebooks/portfolio.ipynb:157-160]()

### segment
In the context of portfolio simulation, a `segment` refers to a contiguous block of time steps where a position is held. The simulation engine processes data in segments, and state variables are updated per segment.
Sources: No direct definition, but implied by `SegmentContext` in [vectorbt/portfolio/enums.py:38]().

### group_lens
`group_lens` is an array that specifies the number of columns belonging to each group when column grouping is enabled. It's used by `ColumnGrouper` to manage grouped data.
Sources: No direct definition, but implied by `ColumnGrouper`'s functionality.

### cash sharing
`cash_sharing` is a feature in portfolio simulation where multiple columns (assets) within a group share a single cash balance. This allows for more realistic multi-asset strategies where capital can be reallocated between instruments.
Sources: [tests/notebooks/portfolio.ipynb:137-141]()

## Enums and Types

### SizeType
An enumeration (`SizeType`) defining how an order size is interpreted:
- `Amount`: Absolute amount.
- `Percent`: Percentage of current portfolio value.
- `TargetAmount`: Target absolute amount for the position.
- `TargetPercent`: Target percentage of portfolio value for the position.
Sources: [vectorbt/portfolio/enums.py:19-25]() (not shown in full, but implied by `req_size_type` in `logs_field_config`)

### Direction
An enumeration (`Direction`) defining the direction of a trade or position:
- `Long`: Buy to open, sell to close.
- `Short`: Sell to open, buy to close.
- `Both`: Can take both long and short positions.
Sources: [vectorbt/portfolio/enums.py:26-30]() (not shown in full, but implied by `req_direction` in `logs_field_config`)

### AccumulationMode
An enumeration (`AccumulationMode`) that controls how positions are accumulated or reduced:
- `Disabled`: No accumulation.
- `Both`: Allow both adding to and removing from the position.
- `AddOnly`: Only allow adding to the position.
- `RemoveOnly`: Only allow removing from the position.
Sources: [vectorbt/portfolio/enums.py:116-148]()

### ConflictMode
An enumeration (`ConflictMode`) that defines how to handle simultaneous entry and exit signals:
- `Ignore`: Ignore both signals.
- `Entry`: Execute the entry signal.
- `Exit`: Execute the exit signal.
- `Adjacent`: Execute the adjacent signal (if in position).
- `Opposite`: Execute the opposite signal (if in position).
Sources: [vectorbt/portfolio/enums.py:151-182]()

### StopType
An enumeration (`StopType`) defining different types of stop orders:
- `StopLoss`: A fixed stop-loss.
- `TrailStop`: A trailing stop.
- `TakeProfit`: A take-profit order.
Sources: [vectorbt/signals/enums.py:19-35]()

## Analysis and Metrics

### partition
The `partition` method (e.g., on `Records` objects) divides records into groups based on a specified field or condition, allowing for segmented analysis.
Sources: No direct definition, but implied by `Records` functionality.

### pos_rank
`pos_rank` (position rank) is a method used in signal generation to rank signals based on their position within a group or across all columns. This can be useful for selecting the top N signals.
Sources: No direct definition, but implied by signal generation context.

### in-outputs
Refers to the input and output parameters of indicator and signal functions. `IndicatorFactory` and `SignalFactory` define `input_names` and `output_names` to manage these.
Sources: No direct definition, but implied by `IndicatorFactory`'s construction parameters.

### param product
`param product` (parameter product) refers to the Cartesian product of parameters. When running backtests or indicators with multiple parameters, vectorbt can generate all possible combinations of these parameters, creating a grid of results. This is often used for hyperparameter optimization.
Sources: No direct definition, but implied by `IndicatorFactory`'s parameter grid broadcasting.

### run_unique
`run_unique` is a method (e.g., on `IndicatorFactory`) that optimizes parameter grid computations by identifying and running only the unique combinations of parameters, thus avoiding redundant calculations.
Sources: No direct definition, but implied by `IndicatorFactory`'s `run_unique` functionality.

### StatsBuilderMixin
A mixin class that provides a standardized way to define and compute statistics for various vectorbt objects. Classes inheriting from `StatsBuilderMixin` expose a `stats()` method and a `stats_defaults` property.
Sources: [vectorbt/portfolio/logs.py:186-197]()

### PlotsBuilderMixin
A mixin class that provides a standardized way to define and generate plots for various vectorbt objects. Classes inheriting from `PlotsBuilderMixin` expose a `plots()` method and a `subplots` property.
Sources: [vectorbt/portfolio/logs.py:81-82]()

### drawdown
A `drawdown` is a peak-to-trough decline in an investment, account, or fund during a specific period. Vectorbt provides tools to calculate and analyze drawdowns from portfolio returns.
Sources: No direct definition, but implied by `Drawdowns` record class.

### expectancy
`expectancy` is a metric used in trading to quantify the average profit or loss expected per trade. It's calculated as `(winning_trades_percentage * average_win) - (losing_trades_percentage * average_loss)`.
Sources: No direct definition, but implied by `Trades` record class.

### SQN
`SQN` (System Quality Number) is a performance metric developed by Van K. Tharp. It measures the quality of a trading system by comparing the average profit per trade to the standard deviation of trade profits. A higher SQN indicates a more robust system.
Sources: No direct definition, but implied by `Trades` record class.