# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/docs-quality.yml](.github/workflows/docs-quality.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/assets/akquant-logo.svg](docs/assets/akquant-logo.svg)
- [pyproject.toml](pyproject.toml)
- [python/akquant/backtest/engine.py](python/akquant/backtest/engine.py)
- [python/akquant/cli.py](python/akquant/cli.py)
- [python/akquant/strategy.py](python/akquant/strategy.py)
- [python/akquant/strategy_trading_api.py](python/akquant/strategy_trading_api.py)
- [requirements-dev.txt](requirements-dev.txt)
- [scripts/check_release.py](scripts/check_release.py)
- [server.json](server.json)
- [tests/test_check_release.py](tests/test_check_release.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_strategy_extras.py](tests/test_strategy_extras.py)

</details>



## Purpose and Scope

This document guides users through installing AKQuant—a high-performance hybrid Rust-Python quantitative trading framework [pyproject.toml:6-8]()—and setting up the local development environment for running backtests, building strategies, and contributing code.

---

## Prerequisites

AKQuant requires **Python 3.10 or higher** [pyproject.toml:38]() and a compatible Rust toolchain for source builds [Cargo.toml:4](). Pre-compiled wheels are published automatically across multiple platforms via the continuous integration pipeline [ .github/workflows/release.yml:39-195]().

### Supported Platforms and Matrix

| Platform | Architectures | Target / Build Configuration |
|----------|--------------|------------------------------|
| **Linux** | x86_64, aarch64 | `manylinux` / `musllinux_1_2` via `PyO3/maturin-action` [ .github/workflows/release.yml:51-131]() |
| **Windows** | x64 | `windows-latest` [ .github/workflows/release.yml:132-165]() |
| **macOS** | aarch64 (Apple Silicon) | `macos-latest` [ .github/workflows/release.yml:166-195]() |

Sources: [pyproject.toml:38](), [Cargo.toml:4](), [ .github/workflows/release.yml:39-195]()

---

## User Installation

### Basic Installation

To install the stable release directly from PyPI without compiling Rust components locally, use `uv` or standard `pip` [pyproject.toml:6-8]() [Cargo.toml:11-13]():

```bash
# Using uv (Recommended)
uv pip install akquant

# Using standard pip
pip install akquant
```

### Optional Dependencies

AKQuant defines several optional dependency groups in `pyproject.toml` [pyproject.toml:61-92]() to support specialized workflows:

```bash
# Install with machine learning dependencies (scikit-learn, torch)
pip install akquant[ml]

# Install with plotting capabilities (plotly)
pip install akquant[plot]

# Install with Model Context Protocol (MCP) server support and akshare
pip install akquant[mcp]

# Install full feature set
pip install akquant[full]
```

Sources: [pyproject.toml:61-92]()

### Package Architecture and FFI Data Flow

The hybrid architecture bridges Python strategy classes with the high-performance Rust core via PyO3 [pyproject.toml:105-108]() [Cargo.toml:16]().

```mermaid
graph TD
    subgraph "Python_User_Space"
        STRAT["Strategy (akquant.strategy.Strategy)"]
        ENG_PY["Engine (akquant.backtest.engine)"]
    end

    subgraph "PyO3_FFI_Bridge"
        MODULE["akquant.akquant (CDylib Extension)"]
    end

    subgraph "Rust_Core_Engine"
        RUST_ENG["Engine (Rust)"]
        POLARS_FE["polars / ParquetReader"]
    end

    ENG_PY -- "Config & Parameters" --> MODULE
    STRAT -- "Callbacks (on_bar)" --> MODULE
    MODULE --> RUST_ENG
    RUST_ENG --> POLARS_FE
```

Sources: [pyproject.toml:105-108](), [Cargo.toml:11-16](), [python/akquant/backtest/engine.py:30-42]()

---

## Development Installation

For contributors modifying the codebase or building from source, set up a local development environment using `maturin` and `uv`.

### 1. Development Setup Workflow

```bash
# 1. Clone the repository
git clone https://github.com/akfamily/akquant.git
cd akquant

# 2. Create and activate a virtual environment
uv venv --python 3.10
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install development requirements and editable package
uv pip install -e ".[dev,docs,ml]"

# 4. Compile and install the Rust extension module in development mode
maturin develop
```

Sources: [pyproject.toml:93-103](), [requirements-dev.txt:1]()

### 2. Build System Configuration

The project configuration relies on `pyproject.toml` [pyproject.toml:1-114]() for Python packaging and `Cargo.toml` [Cargo.toml:1-51]() for Rust dependency management and compilation flags.

```mermaid
graph LR
    subgraph "Configuration"
        PT["pyproject.toml"]
        CT["Cargo.toml"]
    end

    subgraph "Compilers"
        MATURIN["maturin build-backend"]
        CARGO["cargo (Edition 2024)"]
    end

    PT -- "pyproject.toml [tool.maturin]" --> MATURIN
    CT -- "Cargo.toml [package]" --> CARGO
    MATURIN -- "invokes" --> CARGO
    CARGO -- "compiles cdylib" --> EXT["akquant.akquant"]
```

Sources: [pyproject.toml:1-114](), [Cargo.toml:1-51]()

---

## Verification

Verify that the Python package and Rust extension module are correctly installed and linked.

Create a script named `verify_install.py`:
```python
import akquant
import pandas as pd
import numpy as np

print(f"AKQuant Package Version: {akquant.__version__}")
print(f"Pandas Version: {pd.__version__}")
print(f"NumPy Version: {np.__version__}")

# Initialize core engine instance to test Rust FFI linkage
engine = akquant.Engine()
print(f"Rust Engine Initialized Successfully: {engine}")
```

Run the verification script:
```bash
python verify_install.py
```

Sources: [pyproject.toml:6-7](), [tests/test_engine.py:26-32]()

---

## Development Quality Checks

Contributors should run quality assurance checks configured via `pyproject.toml` before submitting pull requests:

```bash
# Linting and formatting rules via ruff
ruff check python/akquant tests

# Static type checking via mypy
mypy python/akquant

# Run core unit test suites
pytest tests/test_engine.py
```

Sources: [pyproject.toml:93-166](), [tests/test_engine.py:26-32]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/ml.md](docs/en/advanced/ml.md)
- [docs/en/start/quickstart.md](docs/en/start/quickstart.md)
- [docs/zh/advanced/ml.md](docs/zh/advanced/ml.md)
- [docs/zh/start/quickstart.md](docs/zh/start/quickstart.md)
- [examples/01_quickstart.py](examples/01_quickstart.py)
- [examples/10_ml_walk_forward.py](examples/10_ml_walk_forward.py)
- [examples/36_trailing_orders.py](examples/36_trailing_orders.py)
- [examples/45_talib_indicator_playbook_demo.py](examples/45_talib_indicator_playbook_demo.py)
- [examples/55_functional_ml_walk_forward.py](examples/55_functional_ml_walk_forward.py)
- [examples/pb_mock.py](examples/pb_mock.py)
- [python/akquant/backtest/result.py](python/akquant/backtest/result.py)
- [python/akquant/plot/report.py](python/akquant/plot/report.py)
- [tests/test_report_plot_extensions.py](tests/test_report_plot_extensions.py)

</details>



## Purpose and Scope

This page provides a minimal working example demonstrating how to create a simple trading strategy and execute a backtest using AKQuant. It guides you from data ingestion to strategy definition via `Strategy`, engine execution via `run_backtest()`, and result analysis using `BacktestResult`. 

Sources: [docs/en/start/quickstart.md:1-4](), [docs/zh/start/quickstart.md:1-4]()

---

## Prerequisites

Before running your first backtest, ensure you have:

1. **Installed AKQuant and dependencies**: `uv pip install akquant akshare` [docs/en/start/quickstart.md:10]()
2. **Market Data**: A pandas DataFrame containing OHLCV columns (e.g., fetched via `akshare`) [docs/en/start/quickstart.md:31]().

---

## Workflow Overview

The following diagram bridges the natural language concepts of quantitative backtesting to the specific code entities in the AKQuant codebase.

### System Workflow Mapping

```mermaid
graph LR
    subgraph "Data Space"
    A["akshare.stock_zh_a_daily"]
    end

    subgraph "Logic Space"
    C["Strategy Class<br/>(extends Strategy)"]
    D["on_bar(bar)<br/>Lifecycle Callback"]
    end

    subgraph "Execution Space"
    B["run_backtest()"]
    end

    subgraph "Result Space"
    E["BacktestResult"]
    F["result.metrics_df / viz.report()"]
    end
    
    A --> B
    C --> B
    B --> D
    D --> B
    B --> E
    E --> F
```

**Core Flow**: Data preparation feeds into `run_backtest()`, which instantiates the engine, invokes `Strategy.on_bar()` for each bar, and yields a `BacktestResult` containing performance metrics and dataframes.

Sources: [docs/en/start/quickstart.md:28-61](), [docs/zh/start/quickstart.md:28-61]()

---

## Minimal Working Example

A minimal backtest requires three primary components: historical price data, a strategy class implementing `on_bar()`, and a call to `run_backtest()`.

### Complete Example Code

```python
import akshare as ak
from akquant import Strategy, run_backtest

# 1. Prepare Data (Using AKShare)
df = ak.stock_zh_a_daily(symbol="sh600000", start_date="20250101", end_date="20260212")

# 2. Define Strategy
class MyStrategy(Strategy):
    def on_bar(self, bar):
        # Get current position quantity
        current_pos = self.get_position(bar.symbol)
        
        # Logic: Buy 100 shares if bullish and no position
        if current_pos == 0 and bar.close > bar.open:
            self.buy(bar.symbol, 100)

        # Logic: Sell all if bearish and holding position
        elif current_pos > 0 and bar.close < bar.open:
            self.close_position(bar.symbol)

# 3. Run Backtest
result = run_backtest(
    data=df,
    strategy=MyStrategy,
    initial_cash=100000.0,
    symbols="sh600000"
)

# 4. View Results
print(result)
```

Sources: [docs/en/start/quickstart.md:26-61](), [docs/zh/start/quickstart.md:26-61]()

---

## Component Breakdown

### Data Preparation

AKQuant accepts pandas DataFrames with OHLCV columns. When passing a DataFrame to `run_backtest()`, the internal engine converts it into optimized `Bar` structs.

- **Column Requirements**: Standard names include `date` (or `timestamp`), `open`, `high`, `low`, `close`, and `volume`.
- **Timezone Handling**: AKQuant stores factual event timestamps internally in UTC while formatting human-facing logs and reports in local market timezones [docs/en/start/quickstart.md:21-24]().

Sources: [docs/en/start/quickstart.md:21-31]()

### Strategy Definition and Execution Flow

User strategies extend the base `Strategy` class and override lifecycle hooks such as `on_bar(self, bar)`.

**Strategy Execution Sequence**

```mermaid
sequenceDiagram
    participant Data as "DataFeed"
    participant Engine as "BacktestEngine (Rust Core)"
    participant UserStrat as "MyStrategy (Python)"
    participant Port as "Portfolio (Rust Core)"
    
    Data->>Engine: Send Bar Data
    Engine->>UserStrat: on_bar(bar)
    UserStrat->>Port: get_position(symbol)
    Port-->>UserStrat: current_quantity
    Note over UserStrat: Evaluate Trading Logic
    UserStrat->>Engine: self.buy() / self.close_position()
    Engine->>Port: Update Cash & Position State
```

Sources: [docs/en/start/quickstart.md:35-48](), [examples/01_quickstart.py:36-83]()

### Running the Backtest

The top-level function `run_backtest()` coordinates data adapters, initialization of cash and symbols, and engine execution.

| Parameter | Type | Description |
|-----------|------|-------------|
| `data` | `pd.DataFrame` or `dict` | Market data source. |
| `strategy` | `Type[Strategy]` | Strategy class to execute. |
| `initial_cash` | `float` | Starting account cash balance. |
| `symbols` | `str` or `list` | Target trading symbol(s). |
| `lot_size` | `int` | Minimum order lot size (e.g., `100` for A-shares). |

Sources: [docs/en/start/quickstart.md:52-57](), [examples/01_quickstart.py:86-99]()

### Viewing and Analyzing Results

The `BacktestResult` wrapper provides access to performance metrics, order histories, position tracking, and visualization tools [python/akquant/backtest/result.py:50-54]().

**Result Structure**

```mermaid
graph TD
    BR["BacktestResult"]
    M["metrics_df<br/>(Sharpe, Return, Drawdown)"]
    P["positions_df<br/>(Historical Holdings & PnL)"]
    O["orders_df<br/>(Order Lifecycle Logs)"]
    T["trades_df<br/>(Closed Trade Records)"]
    
    BR --> M
    BR --> P
    BR --> O
    BR --> T
```

- **Metrics**: Access `result.metrics_df` for over 40 quantitative performance indicators.
- **Visual Reports**: Generate interactive HTML dashboards using `result.viz.report(filename="report.html", benchmark=...)` [docs/en/start/quickstart.md:78-83]().

Sources: [python/akquant/backtest/result.py:50-144](), [docs/en/start/quickstart.md:86-174]()

---

## Next Steps

1. **Multi-Asset Universes**: Provide a dictionary of DataFrames to `run_backtest()` to trade multiple symbols simultaneously [examples/01_quickstart.py:20-21]().
2. **Benchmark Comparison**: Add a benchmark Series to `result.viz.report()` to evaluate excess returns and tracking error [docs/en/start/quickstart.md:74-82]().
3. **Machine Learning**: Implement walk-forward validation models using `SklearnAdapter` [examples/10_ml_walk_forward.py:24-35]().

---

# Page: Examples Catalog

# Examples Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/examples.md](docs/en/guide/examples.md)
- [docs/zh/guide/examples.md](docs/zh/guide/examples.md)
- [examples/02_parameter_optimization.py](examples/02_parameter_optimization.py)
- [examples/03_parameter_optimization_advanced.py](examples/03_parameter_optimization_advanced.py)
- [examples/12_wfo_integrated.py](examples/12_wfo_integrated.py)
- [examples/13_quantstats_report.py](examples/13_quantstats_report.py)
- [examples/14_multi_frequency.py](examples/14_multi_frequency.py)
- [examples/20_risk_management_demo.py](examples/20_risk_management_demo.py)
- [examples/27_streaming_monitoring_console.py](examples/27_streaming_monitoring_console.py)
- [examples/28_streaming_alerts_and_persist.py](examples/28_streaming_alerts_and_persist.py)
- [examples/29_streaming_event_report.py](examples/29_streaming_event_report.py)
- [examples/30_streaming_report_oneclick.py](examples/30_streaming_report_oneclick.py)
- [examples/31_streaming_live_console.py](examples/31_streaming_live_console.py)
- [examples/32_streaming_live_web.py](examples/32_streaming_live_web.py)
- [examples/37_feed_replay_alignment_demo.py](examples/37_feed_replay_alignment_demo.py)
- [examples/40_functional_multi_slot_risk_demo.py](examples/40_functional_multi_slot_risk_demo.py)
- [examples/43_target_weights_rebalance.py](examples/43_target_weights_rebalance.py)
- [examples/44_strategy_source_loader_demo.py](examples/44_strategy_source_loader_demo.py)
- [examples/46_broker_profile_demo.py](examples/46_broker_profile_demo.py)
- [examples/48_margin_liquidation_priority_compare.py](examples/48_margin_liquidation_priority_compare.py)
- [examples/50_framework_hooks_demo.py](examples/50_framework_hooks_demo.py)
- [examples/52_pre_open_demo.py](examples/52_pre_open_demo.py)
- [examples/53_timer_to_pre_open_demo.py](examples/53_timer_to_pre_open_demo.py)
- [examples/54_functional_pre_open_demo.py](examples/54_functional_pre_open_demo.py)
- [examples/61_indicator_visualization_export_demo.py](examples/61_indicator_visualization_export_demo.py)
- [examples/62_indicator_streaming_demo.py](examples/62_indicator_streaming_demo.py)
- [examples/63_indicator_ws_bridge_demo.py](examples/63_indicator_ws_bridge_demo.py)
- [examples/64_indicator_live_web.py](examples/64_indicator_live_web.py)
- [examples/68_backtest_tick_demo.py](examples/68_backtest_tick_demo.py)
- [examples/71_native_multi_timeframe_live.py](examples/71_native_multi_timeframe_live.py)
- [examples/README.md](examples/README.md)
- [examples/strategies/01_stock_dual_moving_average.py](examples/strategies/01_stock_dual_moving_average.py)
- [examples/strategies/02_stock_grid_trading.py](examples/strategies/02_stock_grid_trading.py)
- [examples/strategies/03_stock_atr_breakout.py](examples/strategies/03_stock_atr_breakout.py)
- [examples/strategies/04_stock_momentum_rotation.py](examples/strategies/04_stock_momentum_rotation.py)
- [examples/strategies/05_stock_momentum_rotation_timer.py](examples/strategies/05_stock_momentum_rotation_timer.py)
- [examples/strategies/06_stock_momentum_rotation_bucket.py](examples/strategies/06_stock_momentum_rotation_bucket.py)
- [examples/strategies/07_stock_momentum_rotation_on_timer.py](examples/strategies/07_stock_momentum_rotation_on_timer.py)
- [examples/strategies/09_stock_momentum_rotation_after_bar.py](examples/strategies/09_stock_momentum_rotation_after_bar.py)
- [examples/textbook/ch04_comparison.py](examples/textbook/ch04_comparison.py)
- [examples/textbook/ch04_comparison_functional.py](examples/textbook/ch04_comparison_functional.py)
- [examples/textbook/ch05_strategy.py](examples/textbook/ch05_strategy.py)
- [examples/textbook/ch05_strategy_functional.py](examples/textbook/ch05_strategy_functional.py)
- [examples/textbook/ch06_stock_a.py](examples/textbook/ch06_stock_a.py)
- [examples/textbook/ch06_stock_a_functional.py](examples/textbook/ch06_stock_a_functional.py)
- [examples/textbook/ch09_funds.py](examples/textbook/ch09_funds.py)
- [examples/textbook/ch09_portfolio.py](examples/textbook/ch09_portfolio.py)
- [examples/textbook/ch10_analysis.py](examples/textbook/ch10_analysis.py)
- [examples/textbook/ch11_optimization_functional.py](examples/textbook/ch11_optimization_functional.py)
- [examples/textbook/ch12_ml.py](examples/textbook/ch12_ml.py)
- [examples/textbook/ch15_strategy_loader.py](examples/textbook/ch15_strategy_loader.py)

</details>



The `akquant` framework includes over 126 executable scripts under the `examples/` directory, spanning foundational usage, strategy templates (`strategies/`), textbook chapters (`textbook/`), streaming analytics, risk management, optimization, and live-trading gateways. This catalog maps specific capabilities and execution patterns to their corresponding code implementations across the repository.

---

## 1. Core Execution and Event Lifecycle Examples

Basic and foundational scripts establish minimal working paths for single or multi-symbol backtests, event callbacks, tick-level ingestion, and framework-level lifecycle hooks.

* **Quick Start & README Demos**: `[examples/README.md:5-16]()` outlines the fastest execution paths, while `[examples/01_quickstart.py:1-16]()` demonstrates multi-symbol bar input and execution initialization.
* **Event Callbacks**: `[examples/08_event_callbacks.py:1-23]()` illustrates the unified event callback sequence covering `on_start`, `on_bar`, `on_order`, `on_trade`, `on_reject`, `on_timer`, `on_portfolio_update`, and `on_stop`.
* **Tick-Level and Frequency Ingestion**: `[examples/68_backtest_tick_demo.py:30-104]()` defines `TickOnlyStrategy` and `AggregatedStrategy` to show the divergence between pure tick-level execution and `freq="1min"` right-closed bucket aggregation (`[examples/68_backtest_tick_demo.py:111-177]()`).
* **Framework Hooks & Expiry**: `[examples/50_framework_hooks_demo.py:1-57]()` and `[examples/49_on_expiry_demo.py:1-56]()` exercise session-boundary hooks (`on_before_trading`, `on_after_trading`, `on_pre_open`) and derivative contract expiry notifications.

```mermaid
flowchart TD
    subcol["Event Input Stage"]
    TickIn["Tick/Bar Data Stream<br/>examples/68_backtest_tick_demo.py"] --> EngineCore["Rust Core Engine Pipeline"]
    EngineCore --> OnStart["Strategy.on_start()<br/>examples/08_event_callbacks.py"]
    EngineCore --> OnTick["Strategy.on_tick()<br/>examples/51_class_tick_callbacks_demo.py"]
    EngineCore --> OnBar["Strategy.on_bar()<br/>examples/textbook/ch05_strategy.py"]
    OnBar --> TradeApi["self.buy() / self.sell()<br/>self.order_target_percent()"]
    TradeApi --> OrderMgr["OrderManager & ExecutionClient"]
```
Sources: `[examples/README.md:1-16]()`, `[examples/08_event_callbacks.py:1-23]`, `[examples/68_backtest_tick_demo.py:30-177]()`

---

## 2. Strategy Patterns, Timing & Cross-Sectional Rotation

The `strategies/` subdirectory provides concrete implementations of common trading styles, ranging from simple moving average crossovers to multi-asset momentum rotation and target-weight rebalancing.

* **Moving Average & Trend Following**: `[examples/textbook/ch05_strategy.py:44-143]()` implements `MyFirstStrategy`, featuring dual moving averages, warm-up periods, and percentage stop-loss rules. `[examples/strategies/01_stock_dual_moving_average.py:1-60]()` provides the streamlined variant.
* **Timer-Driven & Cross-Sectional Schedules**: `[examples/strategies/07_stock_momentum_rotation_on_timer.py:55-99]()` uses `self.schedule_daily("10:00:00", "rebalance")` to trigger `on_timer` execution, while `[examples/strategies/09_stock_momentum_rotation_after_bar.py:78-124]()` implements `AfterBarMomentumRotationStrategy` utilizing `on_cross_section` to synchronize multi-symbol state after bar completion.
* **Target Weights & Positions**: `[examples/43_target_weights_rebalance.py:44-96]()` defines `TargetWeightsRebalanceStrategy`, computing cross-sectional momentum scores over a lookback window and executing portfolio rebalancing via `self.rebalance_weights()` (`[examples/43_target_weights_rebalance.py:90-94]`).

### Natural Language to Code Entity Space: Cross-Sectional Rotation
The following diagram maps high-level portfolio management concepts to the specific strategy classes and methods in the codebase:

```mermaid
graph TD
    PortfolioConcept["Cross-Sectional Momentum Rotation"] --> StrategyClass["AfterBarMomentumRotationStrategy<br/>examples/strategies/09_stock_momentum_rotation_after_bar.py"]
    PortfolioConcept --> TimerStrategy["OnTimerMomentumRotationStrategy<br/>examples/strategies/07_stock_momentum_rotation_on_timer.py"]
    PortfolioConcept --> WeightStrategy["TargetWeightsRebalanceStrategy<br/>examples/43_target_weights_rebalance.py"]

    StrategyClass --> CrossSectionHook["on_cross_section()<br/>Synchronizes multi-symbol state"]
    TimerStrategy --> TimerHook["on_timer()<br/>Triggers scheduled rebalance"]
    WeightStrategy --> RebalanceMethod["rebalance_weights()<br/>Applies target_weights map"]

    CrossSectionHook --> HistoryAPI["get_history_map()<br/>Fetches rolling close prices"]
    TimerHook --> HistoryAPI
    RebalanceMethod --> Execution["OrderManager & Settlement"]
```
Sources: `[examples/43_target_weights_rebalance.py:44-96]()`, `[examples/strategies/07_stock_momentum_rotation_on_timer.py:55-99]()`, `[examples/strategies/09_stock_momentum_rotation_after_bar.py:78-124]()`

---

## 3. Parameter Optimization, Grid Search, and Walk-Forward Analysis

Systematic parameter tuning and robustness verification are demonstrated through grid search and Walk-Forward Optimization (WFO) scripts.

* **Inline Parameter Schema**: `[examples/02_parameter_optimization.py:21-69]()` implements `SMACrossStrategy` with declarative parameter fields (`fast_period = IntParam(10, ...)`, `slow_period = IntParam(30, ...)`) and `PrecomputedIndicator` definitions.
* **Advanced Grid Search**: `[examples/03_parameter_optimization_advanced.py:14-63]()` showcases multi-parameter grids, custom filtering rules via `result_filter` (`[examples/03_parameter_optimization_advanced.py:95-108]()`), and parameter constraints via `param_constraint` (`[examples/03_parameter_optimization_advanced.py:82-92]()`).
* **Walk-Forward Optimization (WFO)**: `[examples/12_wfo_integrated.py:15-55]()` and `[examples/03_parameter_optimization_advanced.py:175-187]()` orchestrate rolling in-sample optimization and out-of-sample testing using `run_walk_forward`.

```mermaid
flowchart TD
    ParamDecl["Strategy Class with IntParam<br/>examples/02_parameter_optimization.py"] --> Schema["get_strategy_param_schema()"]
    Schema --> Validation["validate_strategy_params()"]
    Validation --> GridSearch["run_grid_search()<br/>param_grid + sort_by"]
    GridSearch --> WFO["run_walk_forward()<br/>train_period + test_period"]
    WFO --> Metrics["WFO Results DataFrame<br/>equity & performance metrics"]
```
Sources: `[examples/02_parameter_optimization.py:21-69]()`, `[examples/03_parameter_optimization_advanced.py:14-187]()`, `[examples/12_wfo_integrated.py:15-119]()`

---

## 4. Advanced Features, Streaming Analytics, and Indicators

Advanced framework capabilities including real-time observability, declarative indicators, and intrabar calculations are illustrated in dedicated example scripts.

* **Streaming Event Console**: `[examples/27_streaming_monitoring_console.py:33-58]()` defines `_MovingAverageStrategy` and hooks into `aq.BacktestStreamEvent` via `on_event` callbacks (`[examples/27_streaming_monitoring_console.py:74-113]()`) to track progress, orders, and equity updates.
* **Declarative & Custom Indicators**: `[examples/60_custom_indicator_demo.py]()` and `[examples/72_declarative_indicators.py]()` demonstrate Pine-style declarative indicator attachment via `self.I()` with auto-updating and multi-output slicing (`ind[0]`, `ind[1]`).
* **Intrabar Indicators**: `[examples/75_intrabar_indicators.py]()` exercises real-time bar calculations with `freq="5min"` and `intrabar=True`, tracking trial values and confirmation flags.

Sources: `[examples/27_streaming_monitoring_console.py:33-146]()`, `[examples/68_backtest_tick_demo.py:30-177]()`

---

## 5. Textbook & Specialized Examples

The `examples/textbook/` subfolder mirrors structured learning chapters covering foundational strategy design, performance analysis, machine learning integration, and dynamic script loading.

* **Strategy Structure**: `[examples/textbook/ch05_strategy.py:44-141]()` provides an exhaustive blueprint for strategy construction, state initialization (`on_start`), data retrieval (`get_history`), and conditional order submission.
* **Performance Analysis**: `[examples/textbook/ch10_analysis.py]()` illustrates results parsing, trade log inspection, and benchmark comparisons.
* **Machine Learning & Strategy Loader**: `[examples/textbook/ch12_ml.py]()` demonstrates feature preparation and QuantModel integration, while `[examples/textbook/ch15_strategy_loader.py]()` highlights dynamic strategy compilation and byte-stream loading.

Sources: `[examples/textbook/ch05_strategy.py:44-143]()`, `[examples/textbook/ch10_analysis.py]()`, `[examples/textbook/ch12_ml.py]()`, `[examples/textbook/ch15_strategy_loader.py]()`

---

# Page: Architecture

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

# Page: Hybrid Rust-Python Design

# Hybrid Rust-Python Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/akquant/akquant.pyi](python/akquant/akquant.pyi)
- [src/analysis/live_stats.rs](src/analysis/live_stats.rs)
- [src/analysis/mod.rs](src/analysis/mod.rs)
- [src/analysis/result.rs](src/analysis/result.rs)
- [src/analysis/strategy_stats.rs](src/analysis/strategy_stats.rs)
- [src/analysis/tests.rs](src/analysis/tests.rs)
- [src/analysis/tracker.rs](src/analysis/tracker.rs)
- [src/context.rs](src/context.rs)
- [src/engine/core.rs](src/engine/core.rs)
- [src/engine/python.rs](src/engine/python.rs)
- [src/lib.rs](src/lib.rs)
- [src/pipeline/stages/data.rs](src/pipeline/stages/data.rs)
- [src/pipeline/stages/mod.rs](src/pipeline/stages/mod.rs)
- [src/statistics/mod.rs](src/statistics/mod.rs)
- [tests/test_trading_day_lifecycle.py](tests/test_trading_day_lifecycle.py)

</details>



## Purpose and Scope

This document details AKQuant's architectural decision to implement a hybrid Rust-Python system. It explains how the two languages are integrated via the PyO3 bridge, the implementation of zero-copy memory access for performance-critical data, and how the build system manages this dual-language codebase to produce standard Python packages.

For details on the engine's internal logic, see [Core Components (2.2)](). For data storage specifics, see [Data Architecture (2.4)]().

---

## Design Rationale

AKQuant employs a **two-layer architecture** designed to solve the "two-language problem" in quantitative finance: the need for high-performance execution combined with high-level research flexibility.

| Layer | Language | Primary Responsibilities | Key Code Entities |
| :--- | :--- | :--- | :--- |
| **Performance Core** | **Rust** | Event loop, order matching, margin calculation, history buffering. | `Engine`, `Portfolio`, `HistoryBuffer`, `RiskManager` |
| **Strategy & Research** | **Python** | Strategy logic, data munging, ML training, visualization. | `Strategy`, `BacktestConfig`, `DataFeedAdapter` |

### Architectural Trade-offs
- **Rust Layer**: Provides memory safety and high-performance execution. It leverages `rayon` for data parallelism and `polars` for efficient columnar data operations `[Cargo.toml:1-33]()`.
- **Python Layer**: Leverages `pandas`, `polars`, `numpy`, and `pydantic` for flexible data handling and validation `[pyproject.toml:1-35]()`.
- **Integration**: Uses `PyO3` to expose Rust structs as Python classes with minimal FFI (Foreign Function Interface) overhead `[src/lib.rs:49-112]()`.

Sources: [pyproject.toml:1-35](), [Cargo.toml:1-33](), [src/lib.rs:49-112]()

---

## Language Boundary and Responsibilities

The following diagram maps the relationship between Python user-space entities and the underlying Rust implementation.

```mermaid
graph TB
    subgraph PythonSpace["Python User Space"]
        PyStrategy["Strategy"]
        PyEngine["run_backtest"]
        PyConfig["BacktestConfig"]
    end
    
    subgraph PyO3Bridge["PyO3 FFI Layer"]
        M_Engine["akquant.Engine"]
        M_Context["akquant.StrategyContext"]
        M_Order["akquant.Order"]
        M_Portfolio["akquant.Portfolio"]
    end
    
    subgraph RustCore["Rust Core Engine"]
        REngine["Engine src/engine/core.rs"]
        RContext["StrategyContext src/context.rs"]
        RHistory["HistoryBuffer src/history.rs"]
        RPortfolio["Portfolio src/portfolio.rs"]
        RRisk["RiskManager src/risk.rs"]
    end

    PyStrategy -->|"interacts via"| M_Context
    PyEngine -->|"initializes"| M_Engine
    PyEngine -->|"configures"| M_Portfolio
    
    M_Engine --> REngine
    M_Context --> RContext
    M_Portfolio --> RPortfolio
    
    RContext -->|"references"| RHistory
    RContext -->|"updates from"| RPortfolio
    REngine --> RContext
```
**Diagram: System Boundary Mapping**

### Rust Core Responsibilities
The Rust core manages the stateful "source of truth" for the simulation:
- **`Engine`**: The central orchestrator defined in `src/engine/core.rs` `[src/engine/core.rs:163-192]()`. It handles the event loop, statistics, and settlement.
- **`StrategyContext`**: The state container passed to Python strategies, managing cash, positions, and active orders `[src/context.rs:24-52]()`.
- **`HistoryBuffer`**: Efficiently stores historical data for technical indicator calculation `[src/history.rs:1-100]()`.

### Python Layer Responsibilities
The Python layer provides the interface for researchers:
- **Data Normalization**: The Python layer handles the conversion of various data formats (DataFrames, Parquet) into the format expected by the Rust core.
- **Strategy Lifecycle**: Python manages the loading and execution of strategy code, including parameter validation.

Sources: [src/lib.rs:49-112](), [src/engine/core.rs:163-192](), [src/context.rs:24-52]()

---

## PyO3 Bridge Implementation

AKQuant uses `PyO3` to create a native Python extension module named `akquant` `[src/lib.rs:49-112]()`.

### Module Registration
The entry point for the hybrid design is `src/lib.rs`, where the `#[pymodule]` macro registers Rust types to be accessible from Python `[src/lib.rs:49-112]()`:

| Rust Entity | Registration Site | Python Access |
| :--- | :--- | :--- |
| `Engine` | `[src/lib.rs:79-79]()` | `from akquant import Engine` |
| `StrategyContext` | `[src/lib.rs:80-80]()` | `ctx: StrategyContext` |
| `Order` | `[src/lib.rs:82-82]()` | `order = Order(...)` |
| `Portfolio` | `[src/lib.rs:101-101]()` | `portfolio.cash` |
| `RiskManager` | `[src/lib.rs:108-108]()` | `risk.config` |

### Data Model Mapping
Types like `Bar`, `Tick`, and `Trade` are marked with `#[pyclass]` to allow them to cross the boundary without serialization `[src/lib.rs:52-75]()`. Complex enums like `OrderType`, `OrderStatus`, and `AssetType` are also exported to maintain type safety in Python strategy logic `[src/lib.rs:84-91]()`.

Sources: [src/lib.rs:49-112]()

---

## Zero-Copy Memory Access

A critical feature of the hybrid design is the ability to provide Python with access to Rust-managed data without expensive copying, primarily achieved through `Arc` (Atomic Reference Counting) and `RwLock`.

### Context State Updates
The `StrategyContext` maintains internal thread-safe storage using `Arc<HashMap<...>>` or `Arc<Vec<...>>` for heavy data structures like `positions`, `available_positions`, and `active_orders` `[src/context.rs:111-154]()`. 

When the engine updates the context via `ContextUpdate`, it reuses existing capacity and swaps `Arc` references where possible to minimize allocations `[src/context.rs:173-182]()`:
- `positions` and `available_positions` are updated by swapping `Arc<HashMap<String, Decimal>>` `[src/context.rs:114-115]()`.
- `active_orders` utilizes shared pointers to the engine's internal order list `[src/context.rs:119-119]()`.

```mermaid
sequenceDiagram
    participant REngine as "Engine src/engine/core.rs"
    participant SContext as "StrategyContext src/context.rs"
    participant PyStrategy as "Strategy python/akquant/"
    
    REngine->>SContext: "update_state(ContextUpdate)"
    Note over SContext: "Swap Arc references for positions/orders"
    SContext->>PyStrategy: "on_bar(ctx)"
    PyStrategy->>SContext: "ctx.positions"
    Note over SContext,PyStrategy: "Returns shared Arc pointer via PyO3 binding"
```
**Diagram: Zero-Copy State Access**

### Vectorized Calculations
For bulk data operations, AKQuant provides vectorized primitives that operate directly on memory buffers, such as `vec_sma` and `vec_ema`, registered in the core module `[src/lib.rs:63-74]()`.

Sources: [src/context.rs:111-182](), [src/lib.rs:63-74]()

---

## Build System: Maturin

The project uses `maturin` as the build backend to manage the hybrid compilation process `[pyproject.toml:1-10]()`.

### Configuration
- **Rust Side**: `Cargo.toml` defines the crate as a `cdylib` and `rlib`. It includes features for `pyo3/extension-module`.
- **Python Side**: `pyproject.toml` specifies the `maturin` tool settings, pointing to `python/` as the source for pure Python code `[pyproject.toml:1-80]()`.

### Dependency Management
The hybrid design requires managing dependencies in two ecosystems:
- **Rust Dependencies**: `polars` for data processing, `rayon` for parallelism, and `rust_decimal` for financial precision.
- **Python Dependencies**: `pandas`, `numpy`, `pyarrow`, and `polars` for the data science stack `[pyproject.toml:1-80]()`.

Sources: [pyproject.toml:1-80](), [Cargo.toml:1-33]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/engine/mod.rs](src/engine/mod.rs)
- [src/engine/state.rs](src/engine/state.rs)
- [src/history.rs](src/history.rs)
- [src/order_manager.rs](src/order_manager.rs)
- [src/pipeline/stages/channel.rs](src/pipeline/stages/channel.rs)
- [src/pipeline/stages/cleanup.rs](src/pipeline/stages/cleanup.rs)
- [src/pipeline/stages/execution.rs](src/pipeline/stages/execution.rs)
- [src/pipeline/stages/statistics.rs](src/pipeline/stages/statistics.rs)
- [src/pipeline/stages/strategy.rs](src/pipeline/stages/strategy.rs)
- [src/risk/common.rs](src/risk/common.rs)
- [src/risk/futures.rs](src/risk/futures.rs)
- [src/risk/manager.rs](src/risk/manager.rs)
- [src/risk/mod.rs](src/risk/mod.rs)
- [src/risk/portfolio.rs](src/risk/portfolio.rs)
- [src/risk/rule.rs](src/risk/rule.rs)
- [src/risk/stock.rs](src/risk/stock.rs)

</details>



This page documents the main system components that form the backbone of AKQuant's architecture: `Engine`, `Portfolio`, `HistoryBuffer`, `RiskManager`, and `OrderManager`. These components collaborate to process market data, execute trading strategies, manage positions, and enforce risk controls.

For information about the event-driven processing pipeline that coordinates these components, see **2.3 Event-Driven Pipeline**. For details on data structures and storage, see **2.4 Data Architecture**.

---

## Component Architecture and Code Mapping

The following diagram bridges natural language system concepts to their exact Rust code entities across the codebase, showing how the execution engine and its state containers are organized.

**Title: Core System Component and Code Entity Mapping**
```mermaid
graph TB
    subgraph "Python Strategy Layer"
        STRATEGY["User Strategy Class"]
        CTX["StrategyContext<br/>(src/context.rs)"]
    end
    
    subgraph "Rust Core Engine & State"
        ENGINE["Engine<br/>(src/engine/core.rs)"]
        SSTATE["SharedState<br/>(src/engine/state.rs)"]
        PORTFOLIO["Portfolio<br/>(src/portfolio.rs)"]
        HISTORY["HistoryBuffer<br/>(src/history.rs)"]
        RISK["RiskManager<br/>(src/risk/manager.rs)"]
        ORDERMGR["OrderManager<br/>(src/order_manager.rs)"]
    end
    
    STRATEGY -->|"invokes trading API"| CTX
    CTX -->|"submits orders"| ENGINE
    ENGINE -->|"manages state"| SSTATE
    SSTATE -->|"contains"| PORTFOLIO
    SSTATE -->|"contains"| ORDERMGR
    ENGINE -->|"validates via"| RISK
    ENGINE -->|"records to"| HISTORY
```

Sources: [src/engine/core.rs:1-191](), [src/engine/state.rs:1-102](), [src/order_manager.rs:20-56](), [src/risk/manager.rs:23-35](), [src/history.rs:156-169]()

---

## 1. Engine

The `Engine` (`src/engine/core.rs`) is the central orchestrator responsible for lifecycle management, event routing, clock synchronization, and integrating all subsystem modules. It holds the `SharedState` (`src/engine/state.rs`), which encapsulates the `Portfolio`, `OrderManager`, and `DataFeed`.

### Key Responsibilities
- **Lifecycle & Clock**: Manages trading day boundaries, timers, and event dispatches (`Bar`, `Tick`, `Timer`).
- **State Container**: Houses `SharedState` containing cash, positions, active/historical orders, trades, and market data feeds [src/engine/state.rs:14-18]().
- **Persistence**: Supports checkpointing and serialization via MessagePack (`EngineSnapshot`) [src/engine/state.rs:35-71]().

```mermaid
classDiagram
    class Engine {
        +SharedState state
        +HistoryBuffer history_buffer
        +RiskManager risk_manager
        +OrderManager order_manager
        +StatisticsManager statistics_manager
        +new() Engine
        +set_cash(amount)
        +add_instrument(instr)
        +preload_history(bars)
    }
    class SharedState {
        +Portfolio portfolio
        +OrderManager order_manager
        +DataFeed feed
        +new(initial_cash) SharedState
    }
    Engine --> SharedState : "contains"
```

Sources: [src/engine/core.rs:1-191](), [src/engine/state.rs:14-32]()

---

## 2. Portfolio

`Portfolio` tracks cash balances, asset positions, and available positions (supporting T+1 settlement rules for stocks). It serves as the single source of truth for account equity and margin consumption.

### Implementation Details
- **Positions Storage**: Stored as `Arc<HashMap<String, Decimal>>` to allow copy-on-write modifications and efficient sharing across strategy contexts.
- **Margin Calculations**: Evaluates margin requirements per asset type (Stock, Futures, Options) using specialized rules [src/risk/common.rs:162-209]().

Sources: [src/engine/state.rs:14-31](), [src/risk/common.rs:162-209]()

---

## 3. HistoryBuffer

`HistoryBuffer` (`src/history.rs`) provides high-performance, zero-copy historical data storage organized by symbol across multiple streams: OHLCV bars (`data`), high-frequency ticks (`tick_data`), and aggregated multi-timeframe windows (`window_data`).

### Data Structure & Ring Buffers
- Uses `VecDeque<f64>` and `VecDeque<i64>` internally for timestamps, opens, highs, lows, closes, volumes, and custom factor columns (`extras`) [src/history.rs:6-16]().
- Supports FIFO capacity trimming via `trim_to_capacity` to prevent unbounded memory growth during long backtests [src/history.rs:173-186]().

```mermaid
classDiagram
    class HistoryBuffer {
        +HashMap~String, SymbolHistory~ data
        +HashMap~String, SymbolHistory~ tick_data
        +HashMap~(String, String), SymbolHistory~ window_data
        +usize default_capacity
        +new(capacity) HistoryBuffer
    }
    class SymbolHistory {
        +VecDeque~i64~ timestamps
        +VecDeque~f64~ opens
        +VecDeque~f64~ highs
        +VecDeque~f64~ lows
        +VecDeque~f64~ closes
        +VecDeque~f64~ volumes
        +HashMap~String, VecDeque~f64~~ extras
        +usize capacity
        +push(bar)
        +push_tick(tick)
    }
    HistoryBuffer --> SymbolHistory : "maps symbols to"
```

Sources: [src/history.rs:6-196]()

---

## 4. RiskManager

The `RiskManager` (`src/risk/manager.rs`) intercepts order submissions and enforces risk controls via configurable rules (`RiskRule`).

### Validation Pipeline
- **Common Rules**: Checked across all assets via `RestrictedListRule`, `MaxOrderSizeRule`, `MaxOrderValueRule`, `MaxPositionSizeRule`, and `CashMarginRule` [src/risk/manager.rs:160-167]().
- **Asset-Specific Rules**: Applied based on `AssetType`, such as `StockAvailablePositionRule` for equities and `FuturesMarginRule` for margin accounts [src/risk/manager.rs:168-194]().
- **Portfolio Rules**: Enforces drawdown limits, daily loss limits, leverage ceilings, and risk budgets [src/risk/manager.rs:102-156]().

```mermaid
graph LR
    ORDER["Order Request"] --> RM["RiskManager::check_internal()"]
    RM --> COMMON["Common Rules<br/>(MaxOrderSize, CashMargin)"]
    RM --> ASSET["Asset Rules<br/>(StockAvailablePosition, FuturesMargin)"]
    RM --> PORT["Portfolio Rules<br/>(MaxDrawdown, DailyLoss)"]
    COMMON --> PASS["Validation Passed / Rejected"]
    ASSET --> PASS
    PORT --> PASS
```

Sources: [src/risk/manager.rs:23-195](), [src/risk/common.rs:41-209](), [src/risk/stock.rs:7-57]()

---

## 5. OrderManager

The `OrderManager` (`src/order_manager.rs`) tracks the complete lifecycle of orders and trades, maintaining active orders, completed order archives, and execution histories.

### Advanced Order Types
- **OCO (One-Cancels-Other)**: Managed via `register_oco_group` and `consume_oco_peer_cancels_on_fill`, automatically cancelling sibling orders when one fills [src/order_manager.rs:84-125]().
- **Bracket Orders**: Handled via `register_bracket_plan` and `consume_bracket_activation_on_fill`, which automatically spawn stop-loss and take-profit orders upon entry fill [src/order_manager.rs:142-204]().

```mermaid
classDiagram
    class OrderManager {
        +Vec~Order~ orders
        +Vec~Order~ active_orders
        +Vec~Trade~ trades
        +TradeTracker trade_tracker
        +HashMap~String, HashSet~String~~ oco_groups
        +HashMap~String, PendingBracketPlan~ pending_bracket_plans
        +register_oco_group(group_id, o1, o2)
        +cancel_active_order(order_id, timestamp)
        +register_bracket_plan(...)
    }
```

Sources: [src/order_manager.rs:20-204]()

---

## Inter-Component Interaction Flow

The pipeline stages coordinate these components sequentially during an event step (e.g., handling a new `Bar` or `Tick`):

```mermaid
sequenceDiagram
    participant Pipeline as PipelineRunner
    participant Engine as Engine
    participant Risk as RiskManager
    participant Exec as ExecutionProcessor
    participant OM as OrderManager
    participant Stats as StatisticsProcessor

    Pipeline->>Engine: Process Event (Bar/Tick)
    Engine->>Risk: Validate pending orders (Channel Stage)
    Risk-->>Engine: Order Validated / Rejected
    Engine->>Exec: Match active orders against prices
    Exec-->>OM: Generate Trades & Execution Reports
    OM->>Engine: Update Portfolio & Positions
    Engine->>Stats: Update Equity Curve & Margin Metrics
```

Sources: [src/pipeline/stages/channel.rs:13-128](), [src/pipeline/stages/execution.rs:20-93](), [src/pipeline/stages/statistics.rs:10-65]()

---

# Page: Event-Driven Pipeline

# Event-Driven Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/meta/architecture.md](docs/en/meta/architecture.md)
- [docs/zh/meta/architecture.md](docs/zh/meta/architecture.md)
- [python/akquant/akquant.pyi](python/akquant/akquant.pyi)
- [python/akquant/trade_stream.py](python/akquant/trade_stream.py)
- [src/context.rs](src/context.rs)
- [src/engine/core.rs](src/engine/core.rs)
- [src/engine/mod.rs](src/engine/mod.rs)
- [src/engine/python.rs](src/engine/python.rs)
- [src/engine/state.rs](src/engine/state.rs)
- [src/engine/strategy_handler.rs](src/engine/strategy_handler.rs)
- [src/history.rs](src/history.rs)
- [src/pipeline/processor.rs](src/pipeline/processor.rs)
- [src/pipeline/runner.rs](src/pipeline/runner.rs)
- [src/pipeline/stages/channel.rs](src/pipeline/stages/channel.rs)
- [src/pipeline/stages/cleanup.rs](src/pipeline/stages/cleanup.rs)
- [src/pipeline/stages/data.rs](src/pipeline/stages/data.rs)
- [src/pipeline/stages/execution.rs](src/pipeline/stages/execution.rs)
- [src/pipeline/stages/mod.rs](src/pipeline/stages/mod.rs)
- [src/pipeline/stages/shared.rs](src/pipeline/stages/shared.rs)
- [src/pipeline/stages/statistics.rs](src/pipeline/stages/statistics.rs)
- [src/pipeline/stages/strategy.rs](src/pipeline/stages/strategy.rs)
- [tests/test_trade_stream_bridge.py](tests/test_trade_stream_bridge.py)
- [tests/test_trading_day_lifecycle.py](tests/test_trading_day_lifecycle.py)

</details>



## Purpose and Scope

This document explains the multi-stage event processing pipeline that orchestrates the flow of market data, strategy execution, and order processing in the AKQuant engine. The pipeline implements a modular architecture where each stage performs a specific function in the event lifecycle, ensuring deterministic execution for both backtesting and live trading.

For information about the overall engine architecture, see [Core Components](2.2). For details on order execution mechanics, see [Trade Execution](5.3). For strategy callbacks, see [Strategy Class](3.1).

Sources: `[src/engine/core.rs:23-35]()`, `[src/pipeline/stages/mod.rs:1-16]()`

---

## Overview

The event-driven pipeline is implemented as a sequence of processors that execute in a fixed order for each market event (`Bar` or `Tick`). Each processor is a modular component implementing the `Processor` trait (`[src/pipeline/processor.rs]()`), which defines a `process()` method. The pipeline coordinates:

- Market data ingestion and history buffer updates via `DataProcessor` (`[src/pipeline/stages/data.rs:18-36]()`).
- Order validation and multi-stage risk checking via `ChannelProcessor` (`[src/pipeline/stages/channel.rs:12-12]()`).
- User strategy callback invocation via `StrategyProcessor` (`[src/pipeline/stages/strategy.rs:8-8]()`).
- Order matching and trade execution via `ExecutionProcessor` (`[src/pipeline/stages/execution.rs]()`).
- Portfolio updates and performance tracking via `StatisticsProcessor` (`[src/pipeline/stages/statistics.rs:8-8]()`).

Sources: `[src/engine/core.rs:23-30]`, `[src/pipeline/stages/mod.rs:9-15]()`

---

## Pipeline Architecture

The pipeline consists of stages executed sequentially for each market event. The `Engine` (`[src/engine/core.rs:157-165]()`) orchestrates these stages through a `PipelineRunner` (`[src/pipeline/runner.rs]()`).

### Code Entity Space to System Architecture

The following diagram maps internal Rust structures to the logical pipeline flow, bridging natural language system components to precise code symbols:

```mermaid
graph TB
    subgraph "Data_Ingestion"
        DataProc["DataProcessor(src/pipeline/stages/data.rs:DataProcessor)"]
        Feed["DataFeed(src/data/mod.rs:DataFeed)"]
    end
    
    subgraph "Execution_Phase_1"
        ExecPre["ExecutionProcessor(src/pipeline/stages/execution.rs:ExecutionProcessor)"]
    end
    
    subgraph "Strategy_Logic"
        StratProc["StrategyProcessor(src/pipeline/stages/strategy.rs:StrategyProcessor)"]
        Ctx["StrategyContext(src/context.rs:EngineContext)"]
    end
    
    subgraph "Execution_Phase_2"
        ExecPost["ExecutionProcessor(src/pipeline/stages/execution.rs:ExecutionProcessor)"]
    end
    
    subgraph "Order_Routing_and_Risk"
        ChanProc["ChannelProcessor(src/pipeline/stages/channel.rs:ChannelProcessor)"]
        RiskMgr["RiskManager(src/risk/mod.rs:RiskManager)"]
    end
    
    subgraph "Housekeeping"
        CleanProc["CleanupProcessor(src/pipeline/stages/cleanup.rs:CleanupProcessor)"]
        StatsProc["StatisticsProcessor(src/pipeline/stages/statistics.rs:StatisticsProcessor)"]
    end
    
    Feed --> DataProc
    DataProc --> ExecPre
    ExecPre --> StratProc
    StratProc --> ExecPost
    ExecPost --> ChanProc
    ChanProc --> RiskMgr
    RiskMgr --> CleanProc
    CleanProc --> StatsProc
```

Sources: `[src/engine/core.rs:25-33]`, `[src/pipeline/stages/data.rs:18-36]`, `[src/pipeline/stages/channel.rs:12-12]`, `[src/pipeline/stages/execution.rs:1-10]`, `[src/pipeline/stages/strategy.rs:8-8]`, `[src/pipeline/stages/statistics.rs:8-8]`

---

## Stage 1: DataProcessor

The `DataProcessor` (`[src/pipeline/stages/data.rs:18-36]()`) ingests market data and maintains the integrity of the history buffer.

### Responsibilities
1. **Event Sourcing**: Ingests market data into the system as `Event::Bar` or `Event::Tick`.
2. **History Management**: Updates the `HistoryBuffer` (`[src/pipeline/stages/data.rs:62-96]()`).
3. **Synthetic Bar Generation**: Fills missing bars for inactive symbols to ensure continuous history (`[src/pipeline/stages/data.rs:58-96]()`).
4. **Order Rejection**: Rejects orders for symbols that are suspended or missing data (`volume = 0`) to prevent deadlocks (`[src/pipeline/stages/data.rs:99-153]()`).
5. **Timestamp Finalization**: Concludes matching for the current slice (`[src/pipeline/stages/data.rs:19-56]()`).

Sources: `[src/pipeline/stages/data.rs:18-153]`, `[src/engine/core.rs:157-190]`

---

## Stage 2 & 4: ExecutionProcessor

The `ExecutionProcessor` handles order matching via the `ExecutionClient` (`[src/execution/mod.rs]()`). It is invoked twice during a pipeline iteration to support different `ExecutionMode` settings (`[src/model/mod.rs:17]()`).

### Phase Logic
- **PreStrategy Phase**: Matches orders before the strategy sees the new bar (e.g., for `NextOpen` execution).
- **PostStrategy Phase**: Matches orders immediately after strategy logic for the same bar (e.g., for `CurrentClose` execution).

### Execution Flow
1. Constructs an `EngineContext` (`[src/context.rs:26-44]()`) snapshot of the current portfolio, prices, and risk configuration.
2. Calls `engine.execution_model.on_event(&event, &ctx)` (`[src/engine/core.rs:165-190]()`).
3. Generates `ExecutionReport` events for fills or status updates (`[src/pipeline/stages/shared.rs]()`).

Sources: `[src/context.rs:26-44]`, `[src/pipeline/stages/execution.rs:1-50]`

---

## Stage 3: StrategyProcessor

This stage (`[src/pipeline/stages/strategy.rs:8-8]()`) bridges the Rust engine to the Python strategy implementation (`[src/engine/strategy_handler.rs]()`).

1. **Context Update**: Synchronizes the `StrategyContext` with the engine's current state, including `active_orders`, `step_trades`, and `rejected_orders` (`[src/pipeline/stages/strategy.rs:87-103]()`).
2. **Multi-Slot Execution**: Iterates through all strategy slots, calling `call_strategy_for_slot` for each (`[src/pipeline/stages/strategy.rs:107-120]()`).
3. **Feature Flushing**: Flushes pending OCO groups and Bracket plans from the strategy object into the engine's `OrderManager` (`[src/pipeline/stages/strategy.rs:10-43]()`).
4. **Action Processing**: Collects new orders, timer requests, and cancellation IDs from the strategy (`[src/pipeline/stages/strategy.rs:122-154]()`).

Sources: `[src/pipeline/stages/strategy.rs:8-178]`, `[src/engine/strategy_handler.rs:1-50]`

---

## Stage 5: ChannelProcessor

The `ChannelProcessor` (`[src/pipeline/stages/channel.rs:12-12]()`) is the primary hub for risk management and order routing. It processes the internal event queue using a non-blocking loop.

### Event Routing and Risk Control

```mermaid
sequenceDiagram
    participant EM as "EventManager(src/event_manager.rs:EventManager)"
    participant CP as "ChannelProcessor(src/pipeline/stages/channel.rs:ChannelProcessor)"
    participant RM as "RiskManager(src/risk/mod.rs:RiskManager)"
    participant EC as "ExecutionClient(src/execution/mod.rs:ExecutionClient)"

    EM->>CP: "Event::OrderRequest"
    CP->>CP: "process_order_request()"
    CP->>RM: "check_and_adjust_with_delayed_position_check()"
    alt Risk Passed
        RM-->>CP: "Ok(())"
        CP->>EM: "Event::OrderValidated"
        EM->>CP: "Event::OrderValidated"
        CP->>EC: "on_order(order)"
    else Risk Failed
        RM-->>CP: "Err(AkQuantError)"
        CP->>EM: "Event::ExecutionReport(Rejected)"
    end
```

### Key Logic: Order Validation
When an `OrderRequest` is received, `process_order_request` (`[src/pipeline/stages/channel.rs:13-129]`) performs several checks:
- **Risk Cooldown & Reduce-Only**: Checks if the strategy is in a penalty period or restricted to closing positions (`[src/pipeline/stages/channel.rs:16-20]()`).
- **Limits**: Validates order size, position size, and order value (`[src/pipeline/stages/channel.rs:22-27]()`).
- **Loss & Drawdown**: Enforces daily loss limits and maximum drawdown constraints (`[src/pipeline/stages/channel.rs:29-35]()`).
- **Risk Budget**: Checks if the order exceeds allocated risk budgets (`[src/pipeline/stages/channel.rs:37-41]()`).

Sources: `[src/pipeline/stages/channel.rs:13-129]`, `[src/risk/mod.rs:1-50]`

---

## Stage 6 & 7: Housekeeping

### Settlement and Expiry
While not a standalone stage, settlement is triggered by the engine's lifecycle. The `SettlementManager` (`[src/settlement/manager.rs]()`) handles:
- **T+1 Settlement**: Moving positions to `available_positions` via `MarketManager::on_day_close`.
- **Contract Expiry**: Processing futures and options expiry tasks.
- **Order Expiration**: Expiring `TimeInForce::Day` orders that did not fill during their matchable slice.

### Statistics and Progress
The `StatisticsProcessor` (`[src/pipeline/stages/statistics.rs:8-8]()`) records performance snapshots and updates user-facing progress indicators (`[src/pipeline/stages/statistics.rs:10-65]()`).

Sources: `[src/pipeline/stages/statistics.rs:1-65]`, `[src/settlement/manager.rs:1-50]`

---

## Event Management

AKQuant uses a centralized `EventManager` (`[src/event_manager.rs]()`) to handle message passing between the engine and strategies.

- **Event Bus**: Uses `crossbeam_channel` for thread-safe communication (`[src/context.rs:12-12]()`).
- **Internal Events**: Includes `OrderRequest`, `OrderValidated`, and `ExecutionReport` (`[src/event.rs]()`).

Sources: `[src/event_manager.rs:1-30]`, `[src/context.rs:1-20]`

---

# Page: Data Architecture

# Data Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/signal_ingestion.md](docs/en/advanced/signal_ingestion.md)
- [docs/zh/advanced/signal_ingestion.md](docs/zh/advanced/signal_ingestion.md)
- [docs/zh/meta/columnar-rfc.md](docs/zh/meta/columnar-rfc.md)
- [examples/61_signal_platform_webhook.py](examples/61_signal_platform_webhook.py)
- [python/akquant/data.py](python/akquant/data.py)
- [python/akquant/feed_adapter.py](python/akquant/feed_adapter.py)
- [python/akquant/signal/__init__.py](python/akquant/signal/__init__.py)
- [python/akquant/signal/sinks.py](python/akquant/signal/sinks.py)
- [python/akquant/signal/sources/http.py](python/akquant/signal/sources/http.py)
- [python/akquant/signal/sources/queue.py](python/akquant/signal/sources/queue.py)
- [python/akquant/signal/sources/redis_stream.py](python/akquant/signal/sources/redis_stream.py)
- [python/akquant/strategy_history.py](python/akquant/strategy_history.py)
- [python/akquant/strategy_window.py](python/akquant/strategy_window.py)
- [src/data/batch.rs](src/data/batch.rs)
- [src/data/client.rs](src/data/client.rs)
- [src/data/columns.rs](src/data/columns.rs)
- [src/data/feed.rs](src/data/feed.rs)
- [src/data/parquet_stream.rs](src/data/parquet_stream.rs)
- [src/model/market_data.rs](src/model/market_data.rs)
- [tests/test_data_catalog.py](tests/test_data_catalog.py)
- [tests/test_feed_adapter.py](tests/test_feed_adapter.py)
- [tests/test_naive_timezone.py](tests/test_naive_timezone.py)
- [tests/test_signal_module.py](tests/test_signal_module.py)
- [tests/test_signal_port_injection.py](tests/test_signal_port_injection.py)
- [tests/test_signal_sources_p3.py](tests/test_signal_sources_p3.py)
- [tests/test_strategy_history_dual_stream.py](tests/test_strategy_history_dual_stream.py)
- [tests/test_strategy_history_missing_symbol_warning.py](tests/test_strategy_history_missing_symbol_warning.py)
- [tests/test_window_subscriptions.py](tests/test_window_subscriptions.py)

</details>



This document describes AKQuant's data storage and access mechanisms, focusing on the zero-copy data flow between Python and Rust, the `HistoryBuffer` implementation, Apache Arrow-aligned columnar storage, and the `DataFeed` adapters.

## Overview

AKQuant's data architecture is designed around high-performance quantitative research and execution. The system is transitioning toward a columnar-native design to support "Out-of-core" processing (data larger than memory) and zero-copy access.

1.  **Zero-Copy Access**: Market data is ingested as NumPy arrays or Arrow tables and processed in Rust using `BarColumns` [src/data/columns.rs:40-51](), which maintains data in contiguous memory blocks.
2.  **Columnar Storage**: Data is stored in Structure-of-Arrays (SoA) format. Standard OHLCV fields and custom factors are stored as parallel vectors, optimizing cache locality for indicator calculations [src/data/columns.rs:1-6]().
3.  **Out-of-Core Processing**: Support for streaming large datasets from Parquet files via Polars, ensuring memory usage remains bounded regardless of total file size [src/data/parquet_stream.rs:1-12]().

Sources: [docs/zh/meta/columnar-rfc.md:32-34](), [src/data/columns.rs:1-6]()

## Data Ingestion Funnel

AKQuant provides a unified normalization funnel to convert various Python inputs (pandas, polars, lists of objects) into a standardized internal representation.

```mermaid
graph TD
    subgraph "Python Space"
        Input["User Input<br/>(pd.DataFrame, pl.DataFrame, List[Bar])"]
        Normalize["normalize()<br/>python/akquant/normalize.py"]
        DF2Arr["dataframe_to_arrays()"]
    end

    subgraph "Rust Space"
        FromArr["from_py_arrays()<br/>src/data/columns.rs"]
        BarCols["BarColumns<br/>src/data/columns.rs"]
        DataFeed["DataFeed<br/>src/data/feed.rs"]
    end

    Input --> Normalize
    Normalize --> DF2Arr
    DF2Arr -->|"Zero-Copy Arrays"| FromArr
    FromArr --> BarCols
    BarCols --> DataFeed
```

### Normalization Logic
The normalization module replaces fragmented logic across the codebase with a single implementation for column mapping, timezone handling, and dtype coercion.

Sources: [python/akquant/normalize.py:1-14](), [python/akquant/utils/__init__.py:10-30]()

## HistoryBuffer and SymbolHistory

The `HistoryBuffer` is the primary state container for historical data during strategy execution. It manages a sliding window of data for every instrument in the universe.

### Implementation Detail: SymbolHistory
Each instrument's history is stored in a history structure. Unlike a list of objects (AoS), it uses `VecDeque` for each column to allow efficient `pop_front` operations when the buffer reaches capacity.

| Field | Type | Role |
| :--- | :--- | :--- |
| `timestamps` | `VecDeque<i64>` | UTC Nanoseconds |
| `opens` / `closes` | `VecDeque<f64>` | OHLC Data |
| `extras` | `HashMap<String, VecDeque<f64>>` | Custom factors/indicators |
| `capacity` | `usize` | Sliding window limit |

### Sliding Window Management
When a new `Bar` is pushed:
1.  The engine identifies the history container for the instrument.
2.  If the buffer is at capacity, the oldest record is evicted from all columns.
3.  New data is appended. Extra fields not present in the new bar are filled with `NaN` to maintain alignment.

Sources: [src/history.rs:7-29](), [src/history.rs:32-69]()

## DataFeed Adapters

The `DataFeed` [src/data/feed.rs:47-52]() manages the lifecycle of data providers. It abstracts whether data is coming from memory, a file, or a live socket.

### Parquet Streaming (Out-of-Core)
The `ParquetStreamClient` [src/data/parquet_stream.rs:27-34]() implements the `DataClient` trait to support datasets larger than RAM:
-   **Chunked Reading**: Uses Polars eager reader with slice parameters to scan Parquet files and slice them into chunks of `DEFAULT_CHUNK_ROWS` (65,536) [src/data/parquet_stream.rs:25-62]().
-   **Memory Bound**: Only one chunk is held in the `buffer: VecDeque<Bar>` at a time [src/data/parquet_stream.rs:27-34]().
-   **Efficiency**: Leverages Parquet row-group statistics for predicate pushdown during backtesting.

### Simulated vs. Real-time
-   **SimulatedDataClient**: Holds `BarColumns` for high-performance in-memory backtesting [src/data/client.rs:132-136]().
-   **RealtimeDataClient**: Uses a channel receiver to handle asynchronous events pushed from live gateways.

```mermaid
graph LR
    subgraph "Data Sources"
        CSV["CsvDataClient"]
        PQ["ParquetStreamClient"]
        MEM["SimulatedDataClient"]
        LIVE["RealtimeDataClient"]
    end

    subgraph "Engine Core"
        DF["DataFeed<br/>src/data/feed.rs"]
        Trait["DataClient Trait<br/>src/data/client.rs"]
    end

    CSV --Implements--> Trait
    PQ --Implements--> Trait
    MEM --Implements--> Trait
    LIVE --Implements--> Trait
    Trait --Owned by--> DF
```

Sources: [src/data/feed.rs:45-121](), [src/data/parquet_stream.rs:1-50](), [src/data/client.rs:55-115]()

## Columnar Optimization (BarColumns)

The `BarColumns` struct [src/data/columns.rs:40-51]() is the bridge between Python's NumPy arrays and Rust's internal logic.

1.  **From Python**: `BarColumns::from_py_arrays` [src/data/columns.rs:65-168]() extracts data from Python `Bound` objects into Rust `Vec<f64>`. This is a zero-copy operation for the underlying buffers.
2.  **To Bars**: When the engine needs an individual object (e.g., for `Strategy.on_bar`), it calls `reconstruct_bar(i)` [src/data/columns.rs:171-192]().
3.  **Precision**: While stored as `f64` for performance, prices are converted back to `Decimal` using `Decimal::from_f64` during reconstruction to ensure financial precision during order matching [src/data/columns.rs:29-35]().

Sources: [src/data/columns.rs:40-168](), [src/data/columns.rs:171-192]()

---

# Page: Sessions, Calendars and Time

# Sessions, Calendars and Time

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/akquant/akquant.pyi](python/akquant/akquant.pyi)
- [src/calendar/mod.rs](src/calendar/mod.rs)
- [src/calendar/python.rs](src/calendar/python.rs)
- [src/calendar/resolver.rs](src/calendar/resolver.rs)
- [src/calendar/schedule.rs](src/calendar/schedule.rs)
- [src/calendar/trading_calendar.rs](src/calendar/trading_calendar.rs)
- [src/context.rs](src/context.rs)
- [src/engine/core.rs](src/engine/core.rs)
- [src/engine/python.rs](src/engine/python.rs)
- [src/model/timer.rs](src/model/timer.rs)
- [src/pipeline/stages/data.rs](src/pipeline/stages/data.rs)
- [src/pipeline/stages/mod.rs](src/pipeline/stages/mod.rs)
- [tests/test_session_config.py](tests/test_session_config.py)
- [tests/test_session_matching.py](tests/test_session_matching.py)
- [tests/test_session_resolver.py](tests/test_session_resolver.py)
- [tests/test_trading_day_lifecycle.py](tests/test_trading_day_lifecycle.py)

</details>



## Purpose and Scope
This document covers the time management, trading calendar, and session resolution subsystems in `akquant`. It details how the engine maps timestamps, bars, and ticks to specific trading days and trading sessions (`TradingSession`), handles IANA timezones, enforces fallback calendars, and manages trading-day lifecycles including close grace periods. The core implementation relies on Rust components (`SessionResolver`, `SessionSchedule`, `TradingCalendar`) exposed to Python via PyO3 bindings.

---

## Session Architecture and Resolution Flow

The session resolution subsystem translates an absolute time point or bar interval into a concrete trading day and session state (`TradingSession`). The core class responsible for this is `SessionResolver` (`[src/calendar/resolver.rs:143-201]()`), exposed in Python as `PySessionResolver` (`[src/calendar/python.rs:102-117]()`). 

Each asset or symbol can be matched against a prefix-based session schedule (`SessionSchedule`), which consists of ordered `SessionSegment` items anchored either to the trading day itself or the previous trading day (e.g., for night sessions) (`[src/calendar/schedule.rs:9-25]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Session Config"] --> B["Python Binding PySessionResolver"]
    end

    subgraph "Code Entity Space"
        B --> C["SessionResolver::new"]
        C --> D["build_sessions"]
        D --> E["SessionSchedule"]
        E --> F["SessionSegment & Anchor"]
        
        G["Engine Event Stream"] --> H["SessionResolver::resolve_bar"]
        G --> I["SessionResolver::resolve_instant"]
        H --> J["Resolution { trading_day, session }"]
        I --> J
    end

    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
```

Sources: `[src/calendar/resolver.rs:143-201]`, `[src/calendar/schedule.rs:9-42]`, `[src/calendar/python.rs:102-151]()`

---

## Session Templates and Custom Segments

Session schedules can be initialized using built-in templates or custom segment lists. The built-in templates include `CN_STOCK`, `CN_FUTURES_NIGHT_23`, and `ALWAYS_OPEN` (`[src/calendar/schedule.rs:36-42]()`, `[src/calendar/resolver.rs:116-125]()`).

- **`CN_STOCK`**: Standard Chinese stock market hours (Morning session: 09:30–11:30, Afternoon session: 13:00–15:00, with opening and closing auctions).
- **`CN_FUTURES_NIGHT_23`**: Chinese futures with night sessions running up to 23:00 or 02:30, anchored to `Anchor::PrevTradingDay` (`[src/calendar/schedule.rs:9-15]()`).
- **`ALWAYS_OPEN`**: Continuous 24/7 session profile typically applied to crypto, forex, or non-China default rules (`[src/calendar/resolver.rs:66-82]()`).

Custom segments are defined using tuples `(start, end, session)` or an optional fourth anchor parameter (`"prev"` or `"day"`) (`[src/calendar/python.rs:21-84]()`). The parser validates that segments do not overlap and that clock intervals are well-formed (`[src/calendar/schedule.rs:45-118]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Custom Segment Definition"] --> B["extract_session_specs"]
    end

    subgraph "Code Entity Space"
        B --> C["CustomSegment"]
        C --> D["schedule_from_custom"]
        D --> E["SessionSchedule::new"]
        E --> F["Validation: Check Overlaps & Anchors"]
    end

    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```

Sources: `[src/calendar/schedule.rs:45-170]`, `[src/calendar/python.rs:21-84]()`

---

## Trading Calendars and Fallback Rules

When an explicit trading calendar (`trading_calendar`) is omitted by the user, `SessionResolver` falls back to a default calendar determined by the timezone and asset type (`[src/calendar/resolver.rs:143-157]()`):
- **Weekdays**: Mon–Fri for standard Chinese markets (`FallbackCalendar::Weekdays`) (`[src/calendar/schedule.rs:28-34]()`).
- **AllDays**: Every calendar day is a trading day for `ALWAYS_OPEN` schedules (`FallbackCalendar::AllDays`).

If an explicit list of `NaiveDate` elements is supplied, `TradingCalendar::explicit` constructs the valid trading-day lookup structure (`[src/calendar/python.rs:143-146]()`).

Sources: `[src/calendar/resolver.rs:143-157]`, `[src/calendar/schedule.rs:28-34]`, `[src/calendar/python.rs:143-146]()`

---

## Timezone Handling and Resolution API

Timezones are managed via `LocalClock` utilizing IANA timezone names (e.g., `"Asia/Shanghai"`, `"America/New_York"`) (`[src/calendar/python.rs:122-134]()`). 

- **China Timezones**: Checked via `is_china_timezone` (`[src/calendar/resolver.rs:56-63]()`), covering `"Asia/Shanghai"`, `"Asia/Chongqing"`, `"PRC"`, etc.
- **Rule B**: Non-China timezones without an explicit `"default"` key automatically inject `ALWAYS_OPEN` as the fallback session profile (`[src/calendar/resolver.rs:66-82]()`).

The public methods on `SessionResolver` include:
- `resolve_instant(symbol, timestamp, asset_type)`: Maps a single timestamp (like a tick) to `(trading_day, session)` (`[src/calendar/python.rs:154-166]()`).
- `resolve_bar(symbol, timestamp, interval_start, asset_type)`: Maps a bar interval `(interval_start, timestamp]` to its effective session (`[src/calendar/python.rs:169-182]()`).

Sources: `[src/calendar/resolver.rs:56-82]`, `[src/calendar/python.rs:122-182]()`

---

## Trading-Day Lifecycle and Close Grace Periods

The engine coordinates daily lifecycle events, pre-open hooks, trading hours, and post-market settlement. The `in_close_grace` function determines whether a timestamp falling slightly after market close still resides within the grace period before the next trading day starts (`[src/engine/core.rs:108-125]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Market Close Event"] --> B["Check Grace Period"]
    end

    subgraph "Code Entity Space"
        B --> C["in_close_grace"]
        C --> D["SessionResolver::next_session_day"]
        C --> E["SessionResolver::session_day_first_start"]
        D --> F["Evaluate ts <= close + delay_ns"]
        E --> F
        F --> G["Trigger Settlement Tasks"]
    end

    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```

Sources: `[src/engine/core.rs:108-125]`, `[tests/test_trading_day_lifecycle.py:1-75]()`

---

# Page: Bar Aggregation and Multi-Timeframe

# Bar Aggregation and Multi-Timeframe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/multi_timeframe_feed_api.md](docs/en/advanced/multi_timeframe_feed_api.md)
- [docs/zh/advanced/multi_timeframe_feed_api.md](docs/zh/advanced/multi_timeframe_feed_api.md)
- [python/akquant/backtest/tick_input.py](python/akquant/backtest/tick_input.py)
- [python/akquant/bar_generator.py](python/akquant/bar_generator.py)
- [python/akquant/gateway/brokers/ctp/adapter.py](python/akquant/gateway/brokers/ctp/adapter.py)
- [python/akquant/gateway/brokers/ctp/native.py](python/akquant/gateway/brokers/ctp/native.py)
- [python/akquant/gateway/protocols.py](python/akquant/gateway/protocols.py)
- [python/akquant/strategy_history.py](python/akquant/strategy_history.py)
- [python/akquant/strategy_window.py](python/akquant/strategy_window.py)
- [src/calendar/clock.rs](src/calendar/clock.rs)
- [src/data/aggregator.rs](src/data/aggregator.rs)
- [src/data/python_window.rs](src/data/python_window.rs)
- [src/data/window.rs](src/data/window.rs)
- [tests/test_backtest_tick_aggregate.py](tests/test_backtest_tick_aggregate.py)
- [tests/test_bar_aggregator_live.py](tests/test_bar_aggregator_live.py)
- [tests/test_bar_generator.py](tests/test_bar_generator.py)
- [tests/test_gateway_ctp_dual_stream.py](tests/test_gateway_ctp_dual_stream.py)
- [tests/test_source_trading_day.py](tests/test_source_trading_day.py)
- [tests/test_strategy_history_dual_stream.py](tests/test_strategy_history_dual_stream.py)
- [tests/test_strategy_history_missing_symbol_warning.py](tests/test_strategy_history_missing_symbol_warning.py)
- [tests/test_tick_input.py](tests/test_tick_input.py)
- [tests/test_window_sessions.py](tests/test_window_sessions.py)
- [tests/test_window_subscriptions.py](tests/test_window_subscriptions.py)

</details>



## Purpose and Scope

This page documents the bar aggregation and multi-timeframe subsystem of AKQuant. It explains how raw tick feeds are transformed into base bars via `BarAggregator` [src/data/aggregator.rs:88-117](), how higher-frequency windows are aggregated using `WindowAggregator` [src/data/window.rs:1-197]() and session rules, how strategies consume multi-timeframe feeds via `subscribe_bars` [python/akquant/strategy_window.py:96-138]() and `get_history` [python/akquant/strategy_history.py:145-186](), and how offline data is orchestrated using `feed.resample` and `feed.replay` [docs/zh/advanced/multi_timeframe_feed_api.md:94-143]().

---

## 1. Tick-to-Bar Aggregation (`BarAggregator`)

The `BarAggregator` struct is the Rust-powered core responsible for collapsing high-frequency tick data into regular interval bars (`Bar`) [src/data/aggregator.rs:88-117](). 

### Bucket Convention and Stamping
`BarAggregator` uses right-closed intervals $(S, E]$ to bin incoming ticks. A tick occurring exactly at the minute boundary $E$ belongs to the bar ending at $E$. Closed bars are stamped with the interval end time:
- `timestamp = E`
- `interval_start = S`

This guarantees alignment between backtesting, live execution (via CTP or klinedata gateways), and multi-timeframe window synthesis.

### Volume and Session Clamping
- **Volume Handling**: `BarAggregator` supports cumulative volume streams (such as those from exchange feeds where volume is day-cumulative and requires differential calculation) or non-cumulative tick volumes (`volume_is_cumulative` flag) [src/data/aggregator.rs:99-106]().
- **Session Close Clamp**: When `SessionClamp` is enabled [src/data/aggregator.rs:78-86](), ticks arriving within a grace period after the market close are clamped into the closing session bucket, and the emission of the closing bar is deferred until the grace threshold expires [src/data/aggregator.rs:135-156]().

```mermaid
graph TD
    subgraph "BarAggregator Data Flow"
        A["Incoming Tick (ts, price, vol)"] --> B["BarAggregator::on_tick"]
        B --> C{"Check Session Clamp & Active Bar"}
        C -->|Inside Interval (S, E]| D["Update OHLCV"]
        C -->|New Interval Reached| E["Emit Closed Bar (timestamp=E, interval_start=S)"]
        E --> F["HistoryBuffer & Strategy Pipeline"]
    end
```
*Sources: [src/data/aggregator.rs:88-133](), [tests/test_bar_aggregator_live.py:134-150]()*

---

## 2. Multi-Timeframe Window Aggregation (`WindowAggregator`)

While base bars flow through the execution engine, `WindowAggregator` [src/data/window.rs:1-197]() synthesizes higher-period window bars from the base bar stream. Window bars do not enter the primary data feed or trigger core matching events; instead, they populate internal history buffers and dispatch to strategy window callbacks.

### Window Frequencies and Subscriptions
The `WindowFreq` enum parses user-facing interval strings [src/data/window.rs:34-38]():
- `WindowFreq::Minutes(u32)`: Parsed from `"Nmin"` (e.g., `"5min"`, `"30min"`).
- `WindowFreq::Hours(u32)`: Parsed from `"Nh"` (e.g., `"1h"`).
- `WindowFreq::Day`: Parsed from `"1d"`.

`WindowSubscription` [src/data/window.rs:81-93]() associates a frequency label with a specific symbol scope and optional manual trading session windows (`sessions: Vec<(NaiveTime, NaiveTime)>`). When no manual sessions are provided, the engine queries the `SessionResolver` to align intraday windows with exchange trading blocks (preventing lunch breaks from spanning across a single window) and aligns daily windows with trading days (routing night session bars to the subsequent trading day) [src/data/window.rs:6-14]().

### Closing Semantics: Immediate vs. Delayed
Window closure timing depends on whether the base data frequency is known to the engine:
1. **Immediate Closing**: If the base frequency is explicitly provided (e.g., `run_backtest(freq="1min")` or gateway metadata), windows close immediately in the same evaluation step as the base bar that terminates the interval [docs/zh/advanced/multi_timeframe_feed_api.md:66-67]().
2. **Delayed Closing**: If the base frequency is unknown (e.g., arbitrary DataFrame inputs without frequency metadata), the window closes upon the arrival of the *next* base bar that falls into a subsequent window [docs/zh/advanced/multi_timeframe_feed_api.md:67-68]().

```mermaid
graph TD
    subgraph "WindowAggregator Pipeline"
        G["Base Bar Stream"] --> H["WindowAggregator::update"]
        H --> I{"SessionResolver / Trading Block Check"}
        I -->|Intraday Window| J["Group by Trading Day & Block (No Lunch Span)"]
        I -->|Daily Window| K["Group by Trading Day (Night Sessions -> Next Day)"]
        J --> L["Dispatch to Window Callback (on_window_bar)"]
        K --> L
    end
```
*Sources: [src/data/window.rs:1-158](), [tests/test_window_sessions.py:93-122]() *

---

## 3. Strategy-Side Multi-Timeframe API

Strategies declare multi-timeframe requirements inside their `__init__` method using `subscribe_bars` [python/akquant/strategy_window.py:96-138]().

### Subscription & Callbacks
```python
class MultiFrameStrategy(Strategy):
    def __init__(self) -> None:
        super().__init__()
        # Subscribe to 5-minute bars using exchange session blocks
        self.subscribe_bars("5min")
        # Subscribe to daily bars with a custom callback
        self.subscribe_bars("1d", callback=self.on_daily)

    def on_window_bar(self, bar: Bar) -> None:
        # Receives 5min closed bars
        closes = self.get_history(count=5, symbol=bar.symbol, field="close")
```
*Sources: [docs/zh/advanced/multi_timeframe_feed_api.md:21-48](), [python/akquant/strategy_window.py:96-138]()*

### History and Indicator Resolution
Within strategy callbacks, historical queries and indicators can target specific frequencies by passing the `freq` parameter [python/akquant/strategy_history.py:145-186]():
- `self.get_history(count=10, symbol="600000.SH", field="close", freq="5min")`
- `self.get_history_df(count=10, symbol="600000.SH", freq="1d")`
- `self.I(aq.SMA(20), name="sma_5m", source="close", freq="5min")`

When invoked inside a window callback (such as `on_window_bar` or a custom window callback), omitting `freq` automatically resolves to the current callback's frequency domain [python/akquant/strategy_history.py:66-83]().

*Sources: [python/akquant/strategy_history.py:145-186](), [python/akquant/strategy_window.py:1-7]*

---

## 4. Offline Data Orchestration (`feed.resample` and `feed.replay`)

For offline data preparation prior to backtesting, `feed.resample` and `feed.replay` provide Python-side DataFrame adapters [docs/zh/advanced/multi_timeframe_feed_api.md:94-135]().

### Resample & Replay Semantics
- `feed.resample(freq, agg=..., label="right", closed="right")`: Resamples pandas-backed feed data into target frequencies using custom aggregation dictionaries [docs/zh/advanced/multi_timeframe_feed_api.md:103-108]().
- `feed.replay(freq, align="session", day_mode="trading", emit_partial=False)`: Aligns replay streams with trading sessions and market calendars, matching the boundary logic of the engine-native `WindowAggregator` [docs/zh/advanced/multi_timeframe_feed_api.md:126-132]().

*Sources: [docs/zh/advanced/multi_timeframe_feed_api.md:94-143]*

---

## 5. Python Real-Time Aggregator (`BarGenerator`)

For strategy-level runtime aggregation without engine-level configuration [docs/zh/advanced/multi_timeframe_feed_api.md:14-14](), strategies can instantiate `BarGenerator` [python/akquant/bar_generator.py]() to feed base bars sequentially and receive aggregated bars via a callback [tests/test_bar_generator.py:59-66]():

```python
from akquant import BarGenerator

bg = BarGenerator(callback=lambda bar: print(bar), window=5, interval="minute")
bg.update_bar(base_bar)
bg.flush()
```

`BarGenerator` adheres strictly to pandas-compatible right-closed resampling rules (`label="right"`, `closed="right"`), making it ideal for custom streaming pipelines and replay scripts.

*Sources: [python/akquant/bar_generator.py](), [tests/test_bar_generator.py:1-66]*

---

# Page: Strategy Development

# Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/en/guide/strategy.md](docs/en/guide/strategy.md)
- [docs/en/reference/api.md](docs/en/reference/api.md)
- [docs/zh/guide/strategy.md](docs/zh/guide/strategy.md)
- [docs/zh/reference/api.md](docs/zh/reference/api.md)
- [pyproject.toml](pyproject.toml)
- [python/akquant/backtest/engine.py](python/akquant/backtest/engine.py)
- [python/akquant/strategy.py](python/akquant/strategy.py)
- [python/akquant/strategy_trading_api.py](python/akquant/strategy_trading_api.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_strategy_extras.py](tests/test_strategy_extras.py)

</details>



## Purpose and Scope

This page provides a comprehensive guide to developing quantitative trading strategies within AKQuant. AKQuant uses an event-driven hybrid Rust-Python architecture where user strategies inherit from `Strategy` (`[python/akquant/strategy.py:218-350]`) and respond to market events dispatched by the engine (`[python/akquant/backtest/engine.py:30-114]`). 

As a parent overview, this page introduces the core strategy development patterns and links out to dedicated child pages for deep technical dives:

- **3.1 Strategy Class**: Base class design, lifecycle callbacks (`on_bar`, `on_start`, `on_stop`, `on_pre_open`, etc.), and scheduler. For details, see [Strategy Class](#3.1).
- **3.2 Trading API**: Execution methods (`buy`, `sell`, `short`, `cover`, `order_target_percent`, `rebalance_weights`), order modification, and sizers. For details, see [Trading API](#3.2).
- **3.3 Data Access**: Historical bar/tick access via `get_history()`, `get_history_df()`, rolling windows, and feed replay. For details, see [Data Access](#3.3).
- **3.4 Indicators and Features**: Declarative `self.I()` API, built-in Rust indicators, TA-Lib compatibility, and `bar.extra` factors. For details, see [Indicators and Features](#3.4).
- **3.5 Strategy Examples**: Reference strategy implementations including SMA crossover, grid trading, ATR breakout, and momentum rotation. For details, see [Strategy Examples](#3.5).
- **3.6 Strategy Loader and ParamModel**: Plugin loading systems (`strategy_loader`) and parameter validation DSL (`ParamModel`). For details, see [Strategy Loader and ParamModel](#3.6).

Sources: `[python/akquant/strategy.py:218-350]`, `[python/akquant/backtest/engine.py:30-114]`, `[docs/zh/guide/strategy.md:1-63]()`

---

## Strategy Architecture and Execution Flow

Strategies interact with the underlying Rust execution engine through `StrategyContext` bindings (`[python/akquant/akquant.py]`) and event handlers managed by `StrategyHandler` (`[src/engine/strategy_handler.rs]`). 

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Strategy Class"] --> B["Lifecycle Callbacks"]
        B --> C["Order Placement"]
    end

    subgraph "Code Entity Space"
        D["Strategy (python/akquant/strategy.py)"] --> E["_on_bar_event() / on_bar()"]
        E --> F["StrategyContext (akquant.akquant)"]
        F --> G["buy() / sell() / order_target_percent()"]
    end

    A -.-> D
    B -.-> E
    C -.-> G
```
Title: "Strategy Architecture Mapping"

Sources: `[python/akquant/strategy.py:218-235]`, `[python/akquant/strategy_trading_api.py:33-191]()`

### Event-Driven Callback Lifecycle

The engine dispatches events chronologically through a multi-stage pipeline, invoking user callbacks defined on the `Strategy` class.

```mermaid
sequenceDiagram
    participant Engine as "Engine (src/engine/)"
    participant Handler as "StrategyHandler"
    participant Strat as "Strategy (python/akquant/strategy.py)"
    participant Ctx as "StrategyContext"

    Engine->>Handler: "dispatch_bar_event()"
    Handler->>Strat: "__init__() / on_start()"
    loop Event Loop
        Engine->>Handler: "on_bar / on_tick / on_timer"
        Handler->>Strat: "_on_bar_event(bar, ctx)"
        Strat->>Ctx: "get_position(symbol)"
        Strat->>Strat: "on_bar(bar)"
        Strat->>Ctx: "buy(symbol, quantity)"
    end
    Engine->>Handler: "on_stop()"
    Handler->>Strat: "on_stop()"
```
Title: "Strategy Event Dispatch Lifecycle"

Sources: `[python/akquant/strategy.py:572-692]`, `[docs/zh/guide/strategy.md:20-61]()`

---

## 3.1 Strategy Class

The `Strategy` base class (`[python/akquant/strategy.py:218-350]`) provides core state properties (`self.symbol`, `self.current_bar`, `self.position`, `self.portfolio`) and lifecycle hooks. Key callbacks include `on_start()`, `on_bar()`, `on_tick()`, `on_order()`, `on_trade()`, and `on_pre_open()`.

For comprehensive documentation on class inheritance, scheduling decorators (`@schedule`), and framework hooks, see [Strategy Class](#3.1).

Sources: `[python/akquant/strategy.py:218-350]`, `[docs/zh/guide/strategy.md:20-96]()`

---

## 3.2 Trading API

Strategies execute trades via high-level helper functions defined in `[python/akquant/strategy_trading_api.py]()` exposed directly on the strategy instance:

- **Order Creation**: `self.buy()`, `self.sell()`, `self.short()`, `self.cover()` (`[python/akquant/strategy_trading_api.py:123-203]()`).
- **Target Rebalancing**: `self.order_target_percent()`, `self.order_target_value()`, `self.rebalance_weights()` (`[python/akquant/strategy_trading_api.py:178-192]()`).
- **Position Queries**: `self.get_position()`, `self.get_available_position()`, `self.get_positions()` (`[python/akquant/strategy_trading_api.py:49-67]()`).

```mermaid
graph TD
    subgraph "Trading API Methods"
        API1["buy() / sell()"]
        API2["order_target_percent()"]
        API3["rebalance_weights()"]
    end

    subgraph "Execution Layer"
        EX["StrategyContext (akquant.akquant)"]
        RM["RiskManager (src/risk/)"]
        OM["OrderManager (src/order/)"]
    end

    API1 --> EX
    API2 --> EX
    API3 --> EX
    EX --> RM
    RM --> OM
```
Title: "Trading API to Engine Execution Flow"

For details on sizers, order cancellation, and group management, see [Trading API](#3.2).

Sources: `[python/akquant/strategy_trading_api.py:33-203]`, `[docs/zh/reference/api.md:14-95]()`

---

## 3.3 Data Access

Strategies access historical market data for indicators and lookback computations without leaving the fast execution boundary. 

- **History Retrieval**: `self.get_history(symbol, count)` and `self.get_history_df(symbol, count)` return zero-copy NumPy arrays or Pandas DataFrames (`[python/akquant/strategy_history.py]()`).
- **Rolling Windows**: Managed via `self.set_rolling_window()` or `subscribe_bars()`.

For full details on dual-stream history and feed replay, see [Data Access](#3.3).

Sources: `[python/akquant/strategy.py:79-84]`, `[docs/zh/guide/strategy.md]()`

---

## 3.4 Indicators and Features

AKQuant offers both built-in Rust indicators and a flexible Python declarative layer (`self.I()`). 

- **Declarative Indicators**: Wrap user-defined functions or technical primitives using `self.I(talib.SMA, self.close, timeperiod=30)` (`[python/akquant/indicator_script.py]()`).
- **Custom Factors**: Attach arbitrary attributes or data streams via `bar.extra` or precomputed factor tables.

For information on the TA-Lib compatibility layer and intrabar indicators, see [Indicators and Features](#3.4).

Sources: `[python/akquant/indicator_script.py:1-61]`, `[docs/zh/guide/strategy.md]()`

---

## 3.5 Strategy Examples

AKQuant includes a comprehensive examples directory (`examples/`) showcasing standard and advanced trading topologies. Common patterns include:
- SMA Crossover (`examples/01_quickstart.py`)
- Grid Trading (`examples/strategies/`)
- ATR Breakout & OCO Bracket Orders
- Multi-Asset Momentum Rotation (`examples/strategies/09_stock_momentum_rotation_after_bar.py`)

For full code listings and implementation walkthroughs, see [Strategy Examples](#3.5).

Sources: `[tests/test_engine.py:34-170]`, `[examples/]`

---

## 3.6 Strategy Loader and ParamModel

Strategies can be instantiated dynamically or validated programmatically:
- **Strategy Loader**: The `strategy_loader` plugin system supports loading strategies from file paths, raw bytes, or module entrypoints (`[python/akquant/strategy_loader.py]()`).
- **ParamModel DSL**: Strategy parameters are declared using `ParamModel` and typed descriptors (e.g., `IntParam`, `FloatParam`), supporting automatic schema export, validation, and grid search integration (`[python/akquant/params.py]()`).

For details on parameter parsing and plugin specifications, see [Strategy Loader and ParamModel](#3.6).

Sources: `[python/akquant/strategy_loader.py]`, `[python/akquant/params.py:1-56]`, `[pyproject.toml:54-60]()`

---

# Page: Strategy Class

# Strategy Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/en/guide/visualization.md](docs/en/guide/visualization.md)
- [docs/zh/guide/visualization.md](docs/zh/guide/visualization.md)
- [pyproject.toml](pyproject.toml)
- [python/akquant/backtest/engine.py](python/akquant/backtest/engine.py)
- [python/akquant/gateway/broker_runtime.py](python/akquant/gateway/broker_runtime.py)
- [python/akquant/gateway/broker_stats.py](python/akquant/gateway/broker_stats.py)
- [python/akquant/strategy.py](python/akquant/strategy.py)
- [python/akquant/strategy_events.py](python/akquant/strategy_events.py)
- [python/akquant/strategy_framework_hooks.py](python/akquant/strategy_framework_hooks.py)
- [python/akquant/strategy_order_events.py](python/akquant/strategy_order_events.py)
- [python/akquant/strategy_runtime_config.py](python/akquant/strategy_runtime_config.py)
- [python/akquant/strategy_scheduler.py](python/akquant/strategy_scheduler.py)
- [python/akquant/strategy_stats.py](python/akquant/strategy_stats.py)
- [python/akquant/strategy_trading_api.py](python/akquant/strategy_trading_api.py)
- [tests/test_broker_trade_stats.py](tests/test_broker_trade_stats.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_lifecycle_hooks.py](tests/test_lifecycle_hooks.py)
- [tests/test_lifecycle_review_fixes.py](tests/test_lifecycle_review_fixes.py)
- [tests/test_pre_open_live_warns.py](tests/test_pre_open_live_warns.py)
- [tests/test_strategy_extras.py](tests/test_strategy_extras.py)

</details>



The `Strategy` class is the foundational base class for all user-defined trading strategies within AKQuant. It implements a high-performance event-driven programming model where strategies react to market data events (such as `Bar` and `Tick`), order execution updates, session transitions, and custom scheduled timers. It provides a comprehensive Python API for accessing historical market data with zero-copy overhead, managing positions, submitting orders, and integrating machine learning workflows `[python/akquant/strategy.py:40-120]()`.

---

## Event-Driven Programming Model

The core execution engine (implemented in Rust) manages the event queue and dispatches events sequentially to strategy slots. Python strategy instances receive these events via internal callback wrappers (`on_bar_event`, `on_tick_event`) before user-defined hooks (`on_bar`, `on_tick`) are invoked `[python/akquant/strategy_events.py:136-190]()`.

**Strategy Event Dispatch Pipeline**

```mermaid
sequenceDiagram
    participant RustEngine as "Engine (Rust Core)"
    participant StrategyProcessor as "StrategyHandler / Pipeline"
    participant Strategy as "Strategy (Python)"
    participant StrategyContext as "StrategyContext (PyO3 Bridge)"
    
    RustEngine->>RustEngine: "Pop Event from BinaryHeap"
    RustEngine->>StrategyProcessor: "Dispatch Bar/Tick/Timer Event"
    
    rect rgb(240, 240, 240)
        note over StrategyProcessor,Strategy: Internal Framework Dispatch (_on_bar_event)
        StrategyProcessor->>Strategy: "_on_bar_event_impl(bar, ctx)"
        Strategy->>Strategy: "_check_order_events_impl()"
        Strategy->>Strategy: "Update _hold_bars and position sign tracking"
        Strategy->>Strategy: "_auto_configure_model_impl()"
    end
    
    rect rgb(240, 240, 240)
        note over Strategy: User Business Logic
        Strategy->>Strategy: "on_bar(bar)"
        Strategy->>Strategy: "get_history(count, symbol, field)"
        Strategy->>StrategyContext: "history(symbol, field, count)"
        StrategyContext-->>Strategy: "np.ndarray (Zero-Copy Arrow Buffer)"
        Strategy->>Strategy: "Compute indicators / signals"
        Strategy->>StrategyContext: "submit_order(...) / buy(...)"
        StrategyContext-->>RustEngine: "Route Order to ExecutionClient"
    end
```

Sources: [python/akquant/strategy_events.py:136-190](), [python/akquant/strategy.py:210-250]()

---

## Class Structure and Initialization

The `Strategy` base class utilizes a custom `__new__` method to initialize internal state containers, buffers, and tracking dictionaries. This allows user strategy classes to optionally omit explicit `super().__init__()` calls while guaranteeing safety across backtest runs and state restoration from checkpoints `[python/akquant/strategy.py:218-320]()`.

**Core Strategy Attributes**

| Attribute | Type | Purpose | Initialized In |
|-----------|------|---------|----------------|
| `ctx` | `Optional[StrategyContext]` | PyO3 bridge connecting Python to Rust engine state | `__new__` |
| `execution` | `Any` | Execution backend adapter (Backtest or BrokerLive) | `__new__` |
| `sizer` | `Sizer` | Position sizer instance (defaults to `FixedSize`) | `__new__` |
| `current_bar` | `Optional[Bar]` | Active `Bar` object during bar events | `_on_bar_event` |
| `current_tick` | `Optional[Tick]` | Active `Tick` object during tick events | `_on_tick_event` |
| `timezone` | `str` | Strategy local timezone (default: `"Asia/Shanghai"`) | `__new__` |
| `warmup_period` | `int` | Number of bars required before generating signals | `__new__` |
| `_history_depth` | `int` | Maximum retained historical bars in `HistoryBuffer` | `__new__` |
| `_known_orders` | `Dict[str, Order]` | Local tracking dictionary for order lifecycle events | `__new__` |
| `_hold_bars` | `defaultdict[str, int]` | Tracks duration (in bars) of current open position per symbol | `_on_bar_event` |

Sources: [python/akquant/strategy.py:218-345](), [python/akquant/strategy_events.py:136-185]()

---

## Lifecycle Callbacks

The `Strategy` class provides a comprehensive set of lifecycle callbacks invoked by the framework runner at specific phases of backtesting or live trading sessions `[python/akquant/strategy.py:757-794]`, `[python/akquant/strategy_framework_hooks.py:1-60]()`.

**Strategy Lifecycle State Machine**

```mermaid
stateDiagram-v2
    [*] --> Initialized: "__new__() / subclass instantiation"
    Initialized --> Started: "on_start() / _discover_indicators()"
    
    state Started {
        [*] --> PreOpen: "on_pre_open()"
        PreOpen --> BeforeTrading: "on_before_trading()"
        BeforeTrading --> Active: "Trading Session Opens"
        Active --> Active: "on_bar(bar) / on_tick(tick) / on_timer(payload)"
        Active --> Expiry: "on_expiry(instrument) [Options/Futures]"
        Expiry --> AfterTrading: "on_after_trading()"
    }
    
    Started --> Stopped: "on_stop() / engine shutdown"
    Stopped --> [*]
```

**Lifecycle Callback Methods Reference**

| Method | Invocation Timing | Parameters | Primary Use Case |
|--------|-------------------|------------|------------------|
| `on_start()` | Once before the first data event | None | Subscribe to data feeds, initialize indicators, load assets |
| `on_pre_open()` | Prior to market open in session schedule | None | Pre-market portfolio adjustments or logging |
| `on_before_trading()` | Immediately before trading begins | None | Daily strategy resets or state initialization |
| `on_bar(bar)` | At the close of each standard bar | `bar: Bar` | Core low/medium-frequency trading logic |
| `on_tick(tick)` | Upon arrival of each tick event | `tick: Tick` | High-frequency, order book, or intrabar logic |
| `on_order(order)` | When an order changes state | `order: Order` | Tracking execution fill rates, cancellations, or rejections |
| `on_trade(trade)` | When an order execution match occurs | `trade: Trade` | Processing fills, commissions, and realized PnL |
| `on_timer(payload)` | When a scheduled timer fires | `payload: str` | Time-driven rebalancing or end-of-day square-offs |
| `on_expiry(inst)` | Upon contract settlement or expiration | `instrument: Any` | Managing futures roll-overs or options exercises |
| `on_after_trading()` | After the trading session closes | None | End-of-day reporting, metrics capture, or state saving |
| `on_stop()` | Once during engine shutdown | None | Releasing resources, saving logs, final summary export |

Sources: [python/akquant/strategy.py:757-794](), [python/akquant/strategy_framework_hooks.py:1-60]()

---

## Properties and Shortcuts

To minimize boilerplate code, the `Strategy` base class exposes convenient properties that automatically resolve context against the most recent event `[python/akquant/strategy.py:1127-1205]()`.

| Property | Return Type | Description |
|----------|-------------|-------------|
| `self.symbol` | `str` | Active symbol derived from `current_bar` or `current_tick` |
| `self.close` | `float` | Closing price of active bar or trade price of active tick |
| `self.open` | `float` | Opening price of active bar (`0.0` in pure tick mode) |
| `self.high` | `float` | High price of active bar (`0.0` in pure tick mode) |
| `self.low` | `float` | Low price of active bar (`0.0` in pure tick mode) |
| `self.volume` | `float` | Volume of active bar or tick |
| `self.position` | `Position` | Helper wrapper exposing `.size`, `.available`, and `.entry_price` |
| `self.now` | `Optional[pd.Timestamp]` | Current event time localized to `strategy.timezone` |
| `self.equity` | `float` | Current total account equity (cash + open market value) |
| `self.cash` | `float` | Current available cash balance |

Sources: [python/akquant/strategy.py:1127-1205](), [python/akquant/strategy_events.py:104-185]()

---

## Data Access Methods

Strategies access historical market data via the Rust `HistoryBuffer` through high-performance zero-copy PyO3 bindings `[python/akquant/strategy.py:396-447]`, `[python/akquant/strategy_history.py:1-55]()`.

**Zero-Copy Data Flow Architecture**

```mermaid
flowchart TB
    subgraph "Python Strategy Layer"
        GetHistory["get_history(count, symbol, field)"]
        GetHistoryDF["get_history_df(count, symbol)"]
    end
    
    subgraph "PyO3 Bridge Layer"
        CtxHistory["StrategyContext.history(symbol, field, count)"]
    end
    
    subgraph "Rust Engine Core"
        HistoryBuffer["HistoryBuffer (VecDeque per symbol)"]
        ArrowStorage["Apache Arrow Columnar Memory"]
    end
    
    GetHistory --> CtxHistory
    GetHistoryDF --> GetHistory
    CtxHistory --> HistoryBuffer
    HistoryBuffer --> ArrowStorage
    ArrowStorage -.->|Zero-Copy NumPy View| CtxHistory
    CtxHistory -.->|np.ndarray| GetHistory
```

### get_history(count, symbol, field)

Retrieves a zero-copy NumPy array representing historical values for a specific OHLCV or custom indicator field `[python/akquant/strategy_history.py:10-30]()`.

- **Parameters:**
  - `count` (int): Number of historical bars to fetch (must be $\le$ `_history_depth`).
  - `symbol` (Optional[str]): Target symbol (defaults to `self.symbol`).
  - `field` (str): Field name (`"open"`, `"high"`, `"low"`, `"close"`, `"volume"`).

Sources: [python/akquant/strategy.py:396-428](), [python/akquant/strategy_history.py:10-30]()

### get_history_df(count, symbol)

Returns a pandas `DataFrame` containing the full OHLCV columns for the specified depth, optimized for vector operations or third-party library integration `[python/akquant/strategy_history.py:33-55]()`.

Sources: [python/akquant/strategy.py:430-447](), [python/akquant/strategy_history.py:33-55]()

---

## Scheduler and Timing Framework

Strategies can schedule recurring or one-off tasks using schedule helpers (`schedule`, `schedule_daily`, `schedule_weekly`, `schedule_monthly`), which automatically manage temporal alignment across backtest simulation and live execution environments `[python/akquant/strategy_scheduler.py:1-50]`, `[python/akquant/strategy.py:116-120]()`.

**Scheduler Integration Architecture**

```mermaid
flowchart LR
    subgraph "Python Strategy Layer"
        ScheduleDaily["schedule_daily(time_str, payload)"]
        ScheduleWeekly["schedule_weekly(weekday, time_str, payload)"]
        OnTimer["on_timer(payload)"]
    end
    
    subgraph "Rust Core Engine"
        EventQueue["BinaryHeap <br/> TimerEvent Queue"]
        PipelineRunner["PipelineRunner Dispatcher"]
    end
    
    ScheduleDaily --> EventQueue
    ScheduleWeekly --> EventQueue
    EventQueue --> PipelineRunner
    PipelineRunner --> OnTimer
```

Sources: [python/akquant/strategy_scheduler.py:1-50](), [python/akquant/strategy_events.py:26-31]()

---

## Machine Learning Integration

The `Strategy` base class integrates with machine learning models via the `QuantModel` interface and automated walk-forward training cycles `[python/akquant/strategy_ml.py:1-60]`, `[python/akquant/strategy.py:471-518]()`.

### prepare_features Method

Subclasses implement `prepare_features(self, df)` to transform raw historical DataFrames into model-ready feature matrices `(X, y)` during training or single-row feature arrays `X` during inference `[python/akquant/strategy.py:502-518]()`.

### Automated Retraining Lifecycle

1. **Bar Counting**: The engine increments bar counts on every `on_bar_event` `[python/akquant/strategy_events.py:180-185]()`.
2. **Trigger Evaluation**: `should_trigger_training(strategy)` evaluates whether the rolling step threshold has been met `[python/akquant/strategy_ml.py:15-30]()`.
3. **Signal & Fit**: The framework invokes `on_train_signal(strategy)`, fetches rolling data windows, and executes `model.fit(X, y)` `[python/akquant/strategy_ml.py:32-55]()`.

Sources: [python/akquant/strategy_ml.py:1-60](), [python/akquant/strategy.py:471-518]()

---

## Order Event Detection

Strategies track order state transitions by comparing active orders reported by the execution engine against the strategy's local `_known_orders` register `[python/akquant/strategy_order_events.py:1-80]()`.

| State Transition | Trigger Condition | Dispatched Callback |
|------------------|-------------------|---------------------|
| New Order Submission | Order ID appears in active orders | `on_order(order)` |
| Partial / Full Fill | Order volume/status updates | `on_order(order)` / `on_trade(trade)` |
| Order Cancellation | Order ID moves to canceled set | `on_order(cancelled_order)` |
| Risk Rejection | Order ID appears in rejected logs | `on_reject(order)` |

Sources: [python/akquant/strategy_order_events.py:11-75](), [python/akquant/strategy.py:90-107]()

---

# Page: Trading API

# Trading API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/zh/meta/internals.md](docs/zh/meta/internals.md)
- [pyproject.toml](pyproject.toml)
- [python/akquant/backtest/engine.py](python/akquant/backtest/engine.py)
- [python/akquant/strategy.py](python/akquant/strategy.py)
- [python/akquant/strategy_trading_api.py](python/akquant/strategy_trading_api.py)
- [tests/test_close_position_delegate.py](tests/test_close_position_delegate.py)
- [tests/test_composed_ctx_not_ready.py](tests/test_composed_ctx_not_ready.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_execution_composed_parity.py](tests/test_execution_composed_parity.py)
- [tests/test_execution_write_delegation.py](tests/test_execution_write_delegation.py)
- [tests/test_gateway_broker_live_cancel.py](tests/test_gateway_broker_live_cancel.py)
- [tests/test_gateway_broker_live_reads.py](tests/test_gateway_broker_live_reads.py)
- [tests/test_gateway_broker_submitter_quantity.py](tests/test_gateway_broker_submitter_quantity.py)
- [tests/test_gateway_sim_submit_guard.py](tests/test_gateway_sim_submit_guard.py)
- [tests/test_removed_wrappers.py](tests/test_removed_wrappers.py)
- [tests/test_sizer_auto_resize.py](tests/test_sizer_auto_resize.py)
- [tests/test_strategy_extras.py](tests/test_strategy_extras.py)
- [tests/test_strategy_sizing_broker_live_guard.py](tests/test_strategy_sizing_broker_live_guard.py)
- [tests/test_target_orders_core.py](tests/test_target_orders_core.py)

</details>



This page documents the trading methods available in the `Strategy` class for placing orders, managing positions, and querying account state. These methods form the primary interface for strategy execution logic, supporting both backtesting and live trading via a unified execution backend abstraction.

For information about the Strategy lifecycle and event callbacks, see [Strategy Class](#3.1). For data access methods, see [Data Access](#3.3). For details about order types and execution flow, see [Order Types and Lifecycle](#5.1).

## Overview

The Trading API consists of methods exposed by the `Strategy` base class and implemented in `python/akquant/strategy_trading_api.py` that allow strategies to:

- Place market, limit, and stop orders (`buy`, `sell`, `short`, `cover`)
- Adjust positions to target quantities, percentages, or values (`order_target`, `order_target_percent`, `order_target_value`)
- Perform complex rebalancing (`rebalance_positions`, `rebalance_weights`)
- Query current positions and available positions (`get_position`, `get_available_position`, `get_holding_bars`, `get_positions`)
- Manage pending orders (`cancel_order`, `cancel_group`, `cancel_all_orders`, `get_open_orders`, `get_order`)
- Access account information and execution capabilities (`get_account`, `get_buying_power`, `get_cash`, `get_portfolio_value`, `get_execution_capabilities`)

All trading methods delegate to an execution backend (`Strategy.execution`), ensuring consistent behavior across simulation and live broker environments.

Sources: [python/akquant/strategy.py:123-203](), [python/akquant/strategy_trading_api.py:33-191]()

## Trading Methods Summary

| Method | Purpose | Returns | Code Symbol / Implementation |
|--------|---------|---------|------------------------------|
| `buy()` | Place buy order (open long / close short) | `OrderReceipt` | `_buy_impl` / `submit_order` |
| `sell()` | Place sell order (close long / open short) | `OrderReceipt` | `_sell_impl` / `submit_order` |
| `short()` | Open short position | `OrderReceipt` | `_short_impl` / `submit_order` |
| `cover()` | Close short position | `OrderReceipt` | `_cover_impl` / `submit_order` |
| `order_target()` | Adjust position to target quantity | `OrderReceipt` | `_order_target_impl` |
| `order_target_percent()` | Adjust position to target portfolio percentage | `OrderReceipt` | `_order_target_percent_impl` |
| `order_target_value()` | Adjust position to target dollar value | `OrderReceipt` | `_order_target_value_impl` |
| `rebalance_positions()` | Batch adjust multiple symbols to target quantities | `Dict[str, Any]` | `_rebalance_positions_impl` |
| `rebalance_weights()` | Batch adjust multiple symbols to target weights | `Dict[str, Any]` | `_rebalance_weights_impl` |
| `cancel_order()` | Cancel specific order by ID or Receipt | `None` | `cancel_order` |
| `cancel_group()` | Cancel a logical order group's legs | `None` | `cancel_group` |
| `get_position()` | Get current position quantity | `float` | `get_position` |
| `get_available_position()`| Get available position (considering T+1) | `float` | `get_available_position` |
| `get_holding_bars()` | Get number of bars position has been held | `int` | `get_holding_bars` |
| `get_positions()` | Get all positions | `Dict[str, float]` | `get_positions` |
| `get_portfolio_value()` | Calculate total portfolio value | `float` | `get_portfolio_value` |

Sources: [python/akquant/strategy.py:123-203](), [python/akquant/strategy_trading_api.py:33-191]()

## Order Placement Methods

### Basic Orders (`buy`, `sell`, `short`, `cover`)

The `buy()`, `sell()`, `short()`, and `cover()` methods are the primary order placement functions. They support market, limit, and stop orders through optional parameters and validate inputs against legacy fill mode deprecation checks (`_reject_legacy_fill_mode`) [python/akquant/strategy_trading_api.py:20-31]().

**Parameter Resolution:**
1. **Symbol**: If `None`, resolves to the current bar or tick's symbol via `resolve_symbol()` [python/akquant/strategy_trading_api.py:33-46]().
2. **Quantity**: If `None`, sized automatically by the strategy's configured `Sizer`.
3. **Price & Order Type**: Determines whether an order is Market, Limit, Stop, or Stop-Limit based on whether `price` and `trigger_price` are provided.

**Returns**: An `OrderReceipt` containing the primary order ID and group legs [python/akquant/gateway/order_receipt.py:6-7]().

Title: "Order Submission and Execution Backend Flow"
```mermaid
graph TB
    subgraph "Strategy Layer"
        STRAT_BUY["Strategy.buy()"]
        RESOLVE["resolve_symbol()"]
    end
    
    subgraph "Trading API Bridge"
        IMPL_BUY["_buy_impl"]
        SUBMIT["Strategy.submit_order()"]
    end
    
    subgraph "Execution Layer"
        EXEC["ExecutionBackend"]
        SIM_EXEC["SimExecution"]
        BROKER_EXEC["BrokerExecution"]
    end
    
    subgraph "Rust Engine / Gateway"
        RUST_CTX["StrategyContext"]
        GATEWAY["MarketGateway / TraderGateway"]
    end
    
    STRAT_BUY --> RESOLVE
    RESOLVE --> IMPL_BUY
    IMPL_BUY --> SUBMIT
    SUBMIT --> EXEC
    
    EXEC -.-> SIM_EXEC
    EXEC -.-> BROKER_EXEC
    
    SIM_EXEC --> RUST_CTX
    BROKER_EXEC --> GATEWAY
```

Sources: [python/akquant/strategy_trading_api.py:20-46](), [python/akquant/strategy.py:123-203]()

## Position Targeting and Rebalancing

AKQuant provides high-level portfolio adjustment functions that compute the required delta (`target - current`) and submit execution instructions automatically.

### Single Asset Targeting
- **`order_target(target, symbol, ...)`**: Adjusts position to a specific absolute quantity. Deltas are rounded to the nearest `lot_size`.
- **`order_target_percent(target_percent, ...)`**: Computes target quantity based on `portfolio_value` and target percentage allocation [tests/test_strategy_sizing_broker_live_guard.py:109-122]().
- **`order_target_value(target_value, ...)`**: Computes target quantity based on a target monetary value [tests/test_strategy_sizing_broker_live_guard.py:95-107]().

### Portfolio Rebalancing
- **`rebalance_positions(target_positions)`**: Accepts a mapping of `{symbol: quantity}` and submits batch orders for all delta adjustments.
- **`rebalance_weights(target_weights)`**: Accepts a mapping of `{symbol: weight}` and queries `portfolio_value` to derive target quantities [tests/test_strategy_sizing_broker_live_guard.py:123-138]().

**Broker Live Execution Integration**: In live trading (`broker_live=True`), these methods query real-time execution states via `strategy.execution` rather than backtest contexts, ensuring robust sizing against broker account balances [tests/test_strategy_sizing_broker_live_guard.py:83-122]().

Sources: [python/akquant/strategy_trading_api.py:69-74](), [tests/test_strategy_sizing_broker_live_guard.py:83-159]()

## Position and Order Management

### Querying State
- **`get_position(symbol)`**: Delegates to `strategy.execution.get_position(symbol)` to return the net signed position [python/akquant/strategy_trading_api.py:49-51]().
- **`get_available_position(symbol)`**: Queries available position for trading (respecting T+1 settlement rules in applicable markets) [python/akquant/strategy_trading_api.py:54-56]().
- **`get_holding_bars(symbol)`**: Retrieves the number of bars the current position has been held (`strategy.execution.hold_bar(symbol)`) [python/akquant/strategy_trading_api.py:59-61]().
- **`get_open_orders(symbol)`**: Retrieves active uncompleted orders from the execution backend [python/akquant/strategy_trading_api.py:77-79]().
- **`get_order(order_id)`**: Retrieves order details by checking `_known_orders`, `ctx.active_orders`, and `_finalized_orders`, ensuring finalized or canceled orders remain queryable [python/akquant/strategy_trading_api.py:82-132]().

### Cancellation
- **`cancel_order(order_id)`**: Cancels a specific order. Accepts string IDs or `OrderReceipt` instances (using `.primary`) [python/akquant/strategy_trading_api.py:176-178]().
- **`cancel_group(group_id)`**: Cancels all legs associated with a logical order group ID or `OrderReceipt` [python/akquant/strategy_trading_api.py:181-190]().

Title: "State Querying and Execution Delegation Data Flow"
```mermaid
graph LR
    subgraph "Strategy API"
        POS["get_position()"]
        AVAIL["get_available_position()"]
        ORD["get_order()"]
    end
    
    subgraph "Execution Backend Protocol"
        E_POS["execution.get_position()"]
        E_AVAIL["execution.get_available_position()"]
        E_ORD["execution.get_open_orders()"]
    end
    
    subgraph "Backtest vs Live State"
        SIM["SimExecution / StrategyContext"]
        BROKER["BrokerExecution / BrokerStateCache"]
    end
    
    POS --> E_POS
    AVAIL --> E_AVAIL
    ORD --> E_ORD
    
    E_POS --> SIM
    E_POS --> BROKER
```

Sources: [python/akquant/strategy_trading_api.py:33-191](), [tests/test_gateway_broker_live_cancel.py:39-146]()

## Special Behaviors

### T+1 Settlement and Available Inventory
In restrictive markets (such as China A-shares), `get_available_position()` distinguishes between total inventory and intraday-acquired inventory. Selling exceeds available inventory results in rejection by risk rules or exchange validation.

### Broker Options Attachment
When submitting orders in live broker environments, `broker_options` dictionaries can be passed and recorded via `_record_broker_options()`, attaching gateway-specific routing metadata directly to the tracked `Order` objects [python/akquant/strategy_trading_api.py:135-174]().

Sources: [python/akquant/strategy_trading_api.py:33-191](), [tests/test_gateway_sim_submit_guard.py:19-46]()

---

# Page: Data Access

# Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/timezone.md](docs/en/advanced/timezone.md)
- [docs/en/guide/data.md](docs/en/guide/data.md)
- [docs/zh/advanced/timezone.md](docs/zh/advanced/timezone.md)
- [docs/zh/guide/data.md](docs/zh/guide/data.md)
- [docs/zh/guide/quant_basics.md](docs/zh/guide/quant_basics.md)
- [docs/zh/textbook/03_data.md](docs/zh/textbook/03_data.md)
- [examples/59_akshare_etf_rotation.py](examples/59_akshare_etf_rotation.py)
- [examples/textbook/ch03_data.py](examples/textbook/ch03_data.py)
- [python/akquant/data.py](python/akquant/data.py)
- [python/akquant/feed_adapter.py](python/akquant/feed_adapter.py)
- [python/akquant/strategy_history.py](python/akquant/strategy_history.py)
- [python/akquant/strategy_window.py](python/akquant/strategy_window.py)
- [tests/test_data_catalog.py](tests/test_data_catalog.py)
- [tests/test_feed_adapter.py](tests/test_feed_adapter.py)
- [tests/test_naive_timezone.py](tests/test_naive_timezone.py)
- [tests/test_strategy_history_dual_stream.py](tests/test_strategy_history_dual_stream.py)
- [tests/test_strategy_history_missing_symbol_warning.py](tests/test_strategy_history_missing_symbol_warning.py)
- [tests/test_window_subscriptions.py](tests/test_window_subscriptions.py)

</details>



This document explains how strategies access historical market data during backtest and live execution. AKQuant provides high-performance data access primitives—including `get_history()`, `get_history_df()`, `get_history_multi()`, rolling windows, dual-stream history resolution, and offline feed replay/resampling.

---

## 1. Data Access Architecture

AKQuant bridges Python strategy logic and Rust storage (`HistoryBuffer`) via PyO3 bindings, ensuring that historical lookups execute with zero-copy efficiency where possible.

### Natural Language to Code Entity Space: Data Retrieval Flow

The following diagram maps high-level conceptual history requests to their corresponding Python and Rust code entities:

```mermaid
graph TB
    subgraph "StrategyLayer [python/akquant/strategy.py]"
        Strategy["Strategy Class"]
        GetHistory["get_history()"]
        GetHistoryDF["get_history_df()"]
        GetHistoryMulti["get_history_multi()"]
    end
    
    subgraph "HistoryHelperLayer [python/akquant/strategy_history.py]"
        InferFreq["_infer_freq() [line 36]"]
        ValidateField["_validate_field_for_freq() [line 15]"]
        HistoryImpl["get_history() / get_history_multi() [line 145, 189]"]
    end
    
    subgraph "StorageLayer [src/history.rs]"
        ContextProxy["StrategyContext.history()"]
        HistoryBuffer["HistoryBuffer"]
        SymbolHistory["SymbolHistory"]
    end
    
    subgraph "OutputSpace"
        NumpyArray["numpy.ndarray"]
        DataFrame["pandas.DataFrame"]
    end
    
    Strategy --> GetHistory
    Strategy --> GetHistoryDF
    Strategy --> GetHistoryMulti
    
    GetHistory --> HistoryImpl
    GetHistoryDF --> HistoryImpl
    GetHistoryMulti --> HistoryImpl
    
    HistoryImpl --> InferFreq
    HistoryImpl --> ValidateField
    HistoryImpl --> ContextProxy
    ContextProxy --> HistoryBuffer
    HistoryBuffer --> SymbolHistory
    
    HistoryImpl --> NumpyArray
    GetHistoryDF --> DataFrame
    GetHistoryMulti --> DataFrame
```

**Sources:** [python/akquant/strategy_history.py:15-84](), [python/akquant/strategy_history.py:145-194]()

---

## 2. Historical Retrieval APIs (`get_history`, `get_history_df`, `get_history_multi`)

Before calling historical data methods, strategies must configure the history buffer capacity using `set_history_depth()` [python/akquant/strategy_history.py:132](). If history depth is zero, invoking history queries raises a `RuntimeError` [python/akquant/strategy_history.py:157]().

### Core Methods and Parameters

*   `get_history(count, symbol=None, field="close", freq=None)`: Returns a `numpy.ndarray` containing the last `count` values for a single field (`"open"`, `"high"`, `"low"`, `"close"`, `"volume"`, or custom extra fields) [python/akquant/strategy_history.py:145]().
*   `get_history_multi(count, symbol=None, fields=("open", "high", "low", "close", "volume"), freq=None)`: Returns a dictionary or structured array of multiple fields.
*   **Padding Behavior**: If the requested `count` exceeds the available history length in the buffer, the returned array is front-padded with `NaN` values to match the requested size [python/akquant/strategy_history.py:182]().
*   **Missing Symbol Warning**: If a requested symbol has no records in the history buffer, a warning is logged once (subsequent occurrences are logged at `DEBUG` level) and an array of `NaN`s is returned [python/akquant/strategy_history.py:97]().

**Sources:** [python/akquant/strategy_history.py:97-186]()

---

## 3. Dual-Stream History & Granularity Resolution

When a strategy consumes dual-stream data (where both tick streams and bar streams are active simultaneously), historical queries must distinguish between bar-level and tick-level history.

### Frequency Inference (`_infer_freq`)

When `freq=None` is passed inside market callbacks (`on_bar` or `on_tick`), AKQuant automatically infers the intended frequency from the current execution callback:
*   Inside `on_bar`: inferred as `freq="bar"` [python/akquant/strategy_history.py:31-33]().
*   Inside `on_tick`: inferred as `freq="tick"` [python/akquant/strategy_history.py:31-33]().
*   Inside window callbacks (e.g., `subscribe_bars("5min")`): inferred as the window frequency [python/akquant/strategy_history.py:69-70]().

If called outside of callbacks (e.g., in user threads or timers) on a dual-stream feed where both bar and tick histories exist, the engine raises an ambiguity error prompting the user to explicitly specify `freq="bar"` or `freq="tick"` [python/akquant/strategy_history.py:48-50](), [tests/test_strategy_history_dual_stream.py:103-135]().

### Field Validation for Frequencies

Tick-level history does not store `open`, `high`, or `low` fields. Requesting bar-only fields with `freq="tick"` immediately raises a `ValueError` rather than returning degraded OHLC data [python/akquant/strategy_history.py:15-28](), [tests/test_strategy_history_dual_stream.py:137-156]().

```mermaid
graph TD
    Query["Strategy calls get_history(freq=None)"] --> CheckCallback{"Inside on_bar / on_tick / window callback?"}
    CheckCallback -- "Yes" --> Infer["Infer freq from callback context ('bar' or 'tick')"]
    CheckCallback -- "No / Ambiguous" --> RaiseAmbiguity["Raise Ambiguity Error requiring explicit freq"]
    Infer --> ValidateField["_validate_field_for_freq()"]
    ValidateField --> Fetch["Fetch from HistoryBuffer"]
```

**Sources:** [python/akquant/strategy_history.py:15-84](), [tests/test_strategy_history_dual_stream.py:56-156]()

---

## 4. Rolling Windows and Machine Learning Integration

For machine learning or rolling window indicator calculations, strategies utilize `set_rolling_window(train_window, step)` alongside history buffers [python/akquant/strategy_history.py:137]().

### Machine Learning Data Pipeline

```mermaid
graph LR
    subgraph "Storage [src/history.rs]"
        HB["HistoryBuffer"]
    end

    subgraph "Strategy Layer [python/akquant/strategy_history.py]"
        SW["set_rolling_window() [line 137]"]
        GH["get_history() / get_history_multi()"]
    end

    subgraph "Model Integration [python/akquant/]"
        QM["QuantModel Interface"]
    end

    HB --> GH
    GH --> SW
    SW --> QM
```

**Sources:** [python/akquant/strategy_history.py:132-143]()

---

## 5. Custom Factors (Extra Fields)

AKQuant supports passing arbitrary custom factors through DataFrames, storing them dynamically in the Rust core as extra fields.

### Rust Core Representation

In `src/history.rs`, each symbol's history maintains an `extras` dictionary mapping factor names to double-precision queues:

```rust
pub struct SymbolHistory {
    pub timestamps: VecDeque<i64>,
    pub opens: VecDeque<f64>,
    pub highs: VecDeque<f64>,
    pub lows: VecDeque<f64>,
    pub closes: VecDeque<f64>,
    pub volumes: VecDeque<f64>,
    pub extras: HashMap<String, VecDeque<f64>>,
    pub capacity: usize,
}
```

When new bars with `bar.extra` attributes arrive, missing factor keys are automatically initialized and backfilled with `NaN` values to maintain strict alignment.

**Sources:** [src/history.rs:7-16]()

---

## 6. Feed Replay, Resampling, and Streaming (`DataFeedAdapter`)

For offline data preprocessing and multi-timeframe orchestration prior to engine ingestion, `DataFeedAdapter` provides robust transformation views [python/akquant/feed_adapter.py:31-175]().

| Adapter Method | Description | Source |
|----------------|-------------|--------|
| `resample(freq, ...)` | Converts high-frequency feeds to lower frequencies (e.g., 1m to 15m). | [python/akquant/feed_adapter.py:97-113]() |
| `replay(freq, align, ...)` | Simulates bar formation aligned by session, day, or global timeline. | [python/akquant/feed_adapter.py:115-175]() |
| `DataFeed.from_parquet(...)` | Enables out-of-core streaming for multi-gigabyte datasets with bounded memory (`chunk_size`). | [docs/zh/guide/data.md:190-215]() |

**Sources:** [python/akquant/feed_adapter.py:97-175](), [docs/zh/guide/data.md:124-215]()

---

## 7. Performance Characteristics

| Operation | Complexity | Implementation Detail |
|-----------|------------|-----------------------|
| `HistoryBuffer::update` | $O(1)$ | Amortized constant time via `VecDeque::push_back` and `pop_front`. |
| `get_history` | $O(N)$ | Efficient slice extraction from Rust deque to NumPy array. |
| `_infer_freq` | $O(1)$ | Fast attribute lookup on strategy execution frame context. |

**Sources:** [python/akquant/strategy_history.py:36-84](), [src/history.rs:32-69]()

---

# Page: Indicators and Features

# Indicators and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/custom_indicator.md](docs/en/guide/custom_indicator.md)
- [docs/zh/guide/custom_indicator.md](docs/zh/guide/custom_indicator.md)
- [examples/60_custom_indicator_demo.py](examples/60_custom_indicator_demo.py)
- [examples/75_intrabar_indicators.py](examples/75_intrabar_indicators.py)
- [examples/76_tick_intrabar_indicators.py](examples/76_tick_intrabar_indicators.py)
- [python/akquant/indicator_declaration.py](python/akquant/indicator_declaration.py)
- [python/akquant/indicator_script.py](python/akquant/indicator_script.py)
- [src/indicators.rs](src/indicators.rs)
- [src/indicators/volatility.rs](src/indicators/volatility.rs)
- [src/indicators/volatility_candle.rs](src/indicators/volatility_candle.rs)
- [tests/test_heikin_ashi.py](tests/test_heikin_ashi.py)
- [tests/test_indicator_declaration.py](tests/test_indicator_declaration.py)
- [tests/test_indicator_intrabar.py](tests/test_indicator_intrabar.py)
- [tests/test_indicator_script.py](tests/test_indicator_script.py)
- [tests/test_live_multi_slot_windows.py](tests/test_live_multi_slot_windows.py)

</details>



This page documents the technical indicators and custom feature handling capabilities in AKQuant. AKQuant provides a hybrid indicator architecture: a high-performance Rust core containing over 100 stateful technical indicators (`src/indicators.rs`), a declarative Python API (`self.I()`) mirroring TradingView Pine Script semantics, support for intrabar realtime values, precomputed vectorized indicators, a TA-Lib compatibility layer, and custom feature propagation via `bar.extra`.

---

## 1. Built-In Technical Indicators (Rust Core)

AKQuant implements a wide array of technical indicators in Rust (`src/indicators.rs`) to ensure high-performance incremental (streaming) calculation. These indicators maintain internal state and update efficiently as new data arrives, avoiding recalculation of the entire history.

### Available Indicator Categories

| Category | Indicators | Source File |
|:---|:---|:---|
| **Moving Averages** | `SMA`, `EMA`, `WMA`, `TRIMA`, `DEMA`, `TEMA`, `TRIX`, `KAMA` | [src/indicators.rs:46-51]() |
| **Momentum** | `RSI`, `WILLR`, `CMO`, `ROC`, `MOM`, `ROCP`, `ROCR` | [src/indicators.rs:45]() |
| **Trend** | `ADX`, `DX`, `CCI`, `AROON`, `SAR`, `LINEARREG` | [src/indicators.rs:52-55]() |
| **Volatility & Candles** | `ATR`, `BollingerBands`, `HeikinAshi`, `STDDEV`, `TRANGE` | [src/indicators.rs:56-59](), [src/indicators/volatility_candle.rs:11-100]() |
| **Volume** | `AD`, `ADOSC`, `BOP`, `MFI`, `OBV` | [src/indicators.rs:60]() |

### Indicator API Pattern

All Rust-based indicators follow a consistent lifecycle and API, exposed to Python via PyO3. They support scalar updates for event-driven strategies and vector updates for bulk processing.

```python
# 1. Initialization with parameters
indicator = aq.RSI(period=14)

# 2. Incremental update (Single point)
# Returns None until 'period' bars are processed
value = indicator.update(bar.close) 

# 3. Batch update (Vectorized)
# Returns a numpy-compatible array of the same length as input
values = indicator.update_many(df['close'].values)

# 4. State Inspection
if indicator.value is not None:
    print(f"Current RSI: {indicator.value}")
```

Sources: [src/indicators.rs:62-195](), [src/indicators/volatility_candle.rs:32-94]()

---

## 2. The Declarative `self.I()` API

`Strategy.I()` is the unified entry point for declaring indicators in AKQuant [python/akquant/indicator_declaration.py:3-12](). Declaring an indicator once manages three responsibilities automatically: advancing the indicator on every bar, providing serial lookback (`ind[0]` / `ind[1]`), and reporting plot points on demand.

```mermaid
graph TD
    subgraph "Strategy.I() Declaration"
        Decl["self.I(aq.SMA(14), name='sma', plot=True)"] --> Reg["IndicatorDeclaration Registro"]
    end
    
    subgraph "Per-Bar Execution"
        Bar["Bar Arrival"] --> Update["Incremental Update / Peek"]
        Update --> Lookback["Ring Buffer Deque (lookback=128)"]
        Update --> Plot["Automatic Plot Stream Sink"]
    end

    Reg --> Bar
    Lookback --> StrategyCode["Strategy Access: ind[0], ind[1]"]
```
Sources: [python/akquant/indicator_declaration.py:3-12](), [docs/en/guide/custom_indicator.md:24-32]()

### Serial Lookback Semantics
- `ind[0]` (or `ind.value`): Current bar value [python/akquant/indicator_declaration.py:75-76]().
- `ind[1]`: Previous bar value [docs/en/guide/custom_indicator.md:79-80]().
- **Out-of-range safety:** Accessing out-of-range indices (such as during warmup periods) returns `None` instead of raising an exception [docs/en/guide/custom_indicator.md:81-82]().

Sources: [python/akquant/indicator_declaration.py:75-84](), [docs/en/guide/custom_indicator.md:78-85]()

---

## 3. Precomputed vs. Incremental Indicators

Custom indicators can be implemented either as vectorized precomputed series or stateful incremental objects [docs/en/guide/custom_indicator.md:14-21]().

| Mode | Recommended Path | Typical Usage |
| :--- | :--- | :--- |
| **Precompute** | `PrecomputedIndicator(name, fn)` | Uses pandas `rolling`/`shift` once across the historical DataFrame [docs/en/guide/custom_indicator.md:19]() |
| **Incremental** | Custom class with `update(value)` | Updates state bar-by-bar in streaming sessions [docs/en/guide/custom_indicator.md:18]() |

```python
class RollingMomentum(PrecomputedIndicator):
    def __init__(self, period: int = 3) -> None:
        super().__init__(f"rolling_momentum_{period}", lambda df: df["close"] - df["close"].shift(period - 1))
        self.period = period
        self.buffer = deque(maxlen=period)
        self._current_value = float("nan")

    def update(self, value: float) -> float:
        self.buffer.append(float(value))
        if len(self.buffer) < self.period:
            self._current_value = float("nan")
        else:
            self._current_value = self.buffer[-1] - self.buffer[0]
        return self._current_value
```
Sources: [docs/en/guide/custom_indicator.md:97-126](), [examples/60_custom_indicator_demo.py:41-67]()

---

## 4. Intrabar Indicators (`intrabar=True`)

Window-period indicators declared with `intrabar=True` evaluate a provisional value on every base bar while their target window is still forming [tests/test_indicator_intrabar.py:1-12](). 

### Peek and Clone Mechanism
To evaluate provisional values without corrupting state, built-in Rust indicators are cloned via `clone_indicator()` [src/indicators.rs:62-74](), while Python indicators use `copy.deepcopy()` via `peek_indicator()` [python/akquant/indicator_declaration.py:36-53]().

```mermaid
graph LR
    Tick["Incoming Tick / Base Bar"] --> Snapshot["PartialBar Snapshot"]
    Snapshot --> Peek["peek_indicator() on State Clone"]
    Peek --> Prov["Provisional Value (confirmed=false)"]
    Prov --> Strategy["ind[0] (Provisional) / ind[1] (Last Confirmed)"]
    
    WindowClose["Window Closed"] --> RealUpdate["Real update() Executed"]
    RealUpdate --> Confirmed["Confirmed Value (confirmed=true)"]
    Confirmed --> Strategy
```
Sources: [tests/test_indicator_intrabar.py:1-12](), [python/akquant/indicator_declaration.py:36-53](), [src/indicators.rs:62-74]()

---

## 5. TA-Lib Compatibility Layer

AKQuant exposes a comprehensive set of mathematical and technical functions mirroring TA-Lib via `akquant.talib`. These wrappers map directly onto the optimized Rust implementations under `src/indicators/`, allowing seamless migration of existing strategies without external C dependencies.

Sources: [src/indicators.rs:45-60](), [docs/en/guide/custom_indicator.md:20]()

---

## 6. Custom Factors and `bar.extra`

Custom features (such as alternative data, fundamental ratios, or ML signals) are injected into the engine using the `bar.extra` dictionary [python/akquant/data.py:177-179]().

### Data Flow for Custom Factors

```mermaid
graph TD
    subgraph "Data Loading"
        DF["pd.DataFrame with extra columns<br/>[open, close, PE_Ratio]"] --> LBF["load_bar_from_df()"]
    end

    subgraph "Rust Engine Storage"
        LBF --> BAR["Bar Object<br/>extra: HashMap<String, f64>"]
        BAR --> HB["HistoryBuffer<br/>extras: HashMap<String, VecDeque<f64>>"]
    end

    subgraph "Strategy Access"
        HB --> GH["get_history(field='PE_Ratio')"]
        BAR --> STRAT["Strategy.on_bar(bar)<br/>bar.extra.get('PE_Ratio')"]
        GH --> STRAT
    end
```
Sources: [python/akquant/data.py:177-179](), [python/akquant/utils/__init__.py:289]()

---

# Page: Strategy Examples

# Strategy Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/warm_start.md](docs/en/advanced/warm_start.md)
- [docs/zh/advanced/warm_start.md](docs/zh/advanced/warm_start.md)
- [examples/06_complex_orders.py](examples/06_complex_orders.py)
- [examples/14_multi_frequency.py](examples/14_multi_frequency.py)
- [examples/21_warm_start_demo.py](examples/21_warm_start_demo.py)
- [examples/37_feed_replay_alignment_demo.py](examples/37_feed_replay_alignment_demo.py)
- [examples/50_framework_hooks_demo.py](examples/50_framework_hooks_demo.py)
- [examples/52_pre_open_demo.py](examples/52_pre_open_demo.py)
- [examples/53_timer_to_pre_open_demo.py](examples/53_timer_to_pre_open_demo.py)
- [examples/54_functional_pre_open_demo.py](examples/54_functional_pre_open_demo.py)
- [examples/71_native_multi_timeframe_live.py](examples/71_native_multi_timeframe_live.py)
- [examples/strategies/01_stock_dual_moving_average.py](examples/strategies/01_stock_dual_moving_average.py)
- [examples/strategies/02_stock_grid_trading.py](examples/strategies/02_stock_grid_trading.py)
- [examples/strategies/03_stock_atr_breakout.py](examples/strategies/03_stock_atr_breakout.py)
- [examples/strategies/04_stock_momentum_rotation.py](examples/strategies/04_stock_momentum_rotation.py)
- [examples/strategies/05_stock_momentum_rotation_timer.py](examples/strategies/05_stock_momentum_rotation_timer.py)
- [examples/strategies/06_stock_momentum_rotation_bucket.py](examples/strategies/06_stock_momentum_rotation_bucket.py)
- [examples/strategies/07_stock_momentum_rotation_on_timer.py](examples/strategies/07_stock_momentum_rotation_on_timer.py)
- [examples/strategies/09_stock_momentum_rotation_after_bar.py](examples/strategies/09_stock_momentum_rotation_after_bar.py)

</details>



This page showcases practical trading strategy patterns in AKQuant, ranging from simple technical crossovers to advanced multi-asset cross-sectional rotation, complex order routing (brackets/OCO), and state persistence (warm start). Each pattern demonstrates concrete integration with framework APIs, history buffers, and event hooks.

For core base class definitions, see [Strategy Class](#3.1). For trading execution methods, see [Trading API](#3.2). For historical data retrieval, see [Data Access](#3.3).

## Strategy Lifecycle and Data Flow

The following diagram bridges the conceptual strategy lifecycle with the underlying code entities in the Rust-Python hybrid core, illustrating how `run_backtest` orchestrates `Strategy`, `HistoryBuffer`, and `SimulatedExecutionClient`.

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Engine as "aq.run_backtest"
    participant Strat as "Strategy subclass"
    participant HB as "HistoryBuffer (src/history.rs)"
    participant Exec as "SimulatedExecutionClient"
    
    User->>Engine: "run_backtest(strategy=MyStrategy, data=df)"
    Engine->>Strat: "__init__() & on_start()"
    loop "For each Bar event"
        Engine->>HB: "push(bar)"
        Engine->>Strat: "on_bar(bar)"
        Strat->>HB: "get_history(count, symbol, field)"
        HB-->>Strat: "Returns numpy/list slice"
        Strat->>Engine: "buy(symbol, quantity) / place_bracket(...)"
        Engine->>Exec: "Match order against order book"
        Exec->>Strat: "on_trade(trade) & on_order(order)"
    end
    Engine->>Strat: "on_stop()"
```

**Sources:** [examples/08_event_callbacks.py:23-110](), [examples/01_quickstart.py:23-83]()

## Basic Strategy Patterns: SMA Crossover

The Dual Moving Average strategy is the canonical introduction to stateful event-driven execution. It maintains two rolling windows of closing prices via historical lookups and triggers entry/exit rules based on moving average crossovers.

```mermaid
graph LR
    subgraph "Initialization Space"
        Init["Strategy.__init__()<br/>self.fast_window = 10<br/>self.slow_window = 30"]
    end
    
    subgraph "Execution Space"
        BarCB["Strategy.on_bar(bar: Bar)"]
        Hist["self.get_history(count=31, symbol, field='close')"]
        Calc["Compute fast_ma and slow_ma"]
        Cond{"fast_ma > slow_ma<br/>and pos == 0?"}
        Buy["self.buy(bar.symbol, 100)"]
        Sell["self.sell(bar.symbol, pos)"]
    end
    
    Init --> BarCB
    BarCB --> Hist
    Hist --> Calc
    Calc --> Cond
    Cond -->|Yes| Buy
    Cond -->|No, death cross| Sell
```

**Implementation Details:**
- Uses `self.warmup_period` or explicit lookback counts to ensure `get_history()` receives sufficient points [examples/32_streaming_live_web.py:43-43]().
- Leverages `self.get_position(bar.symbol)` to query current holdings before executing orders [examples/21_warm_start_demo.py:112-112]().

**Sources:** [examples/21_warm_start_demo.py:40-131](), [examples/32_streaming_live_web.py:37-57]()

## Technical Volatility Patterns: ATR Breakout

The ATR (Average True Range) breakout pattern uses volatility bands constructed around historical prices to enter momentum trades and cut losses.

```mermaid
graph TD
    A["Bar Arrives: on_bar(bar)"] --> B["Get High, Low, Close history via self.get_history()"]
    B --> C["Compute True Range (TR) across warmup window"]
    C --> D["Calculate ATR and Upper/Lower Bands (Close ± k * ATR)"]
    D --> E{"bar.close > upper_band<br/>and position == 0?"}
    E -->|Yes| F["self.buy(symbol, quantity=500)"]
    E -->|No| G{"bar.close < lower_band<br/>and position > 0?"}
    G -->|Yes| H["self.close_position(symbol)"]
```

**Implementation Highlights:**
- Requires high, low, and close history arrays retrieved via `self.get_history(count=req_count, symbol=symbol, field=...)` [examples/strategies/03_stock_atr_breakout.py:50-52]().
- Slices arrays to avoid look-ahead bias by excluding the current unclosed bar (`closes[:-1]`) [examples/strategies/03_stock_atr_breakout.py:58-60]().

**Sources:** [examples/strategies/03_stock_atr_breakout.py:22-104]()

## Mechanical Patterns: Grid Trading

Grid trading automates market-making and mean-reversion around a moving reference price by placing incremental orders as the market fluctuates.

```mermaid
graph LR
    subgraph "Grid Engine"
        Start["on_start: initialize self.last_trade_price"]
        Bar["on_bar: read bar.close"]
        CheckFirst{"symbol in last_trade_price?"}
        InitBuy["Initial Position: buy 10 lots"]
        CalcChange["change_pct = (close - last) / last"]
        Drop{"change_pct <= -grid_pct?"}
        Rise{"change_pct >= grid_pct?"}
        BuyDip["self.buy(symbol, trade_lot)<br/>update last_trade_price"]
        SellRally["self.sell(symbol, trade_lot)<br/>update last_trade_price"]
    end
    
    Start --> Bar
    Bar --> CheckFirst
    CheckFirst -->|No| InitBuy
    CheckFirst -->|Yes| CalcChange
    CalcChange --> Drop
    Drop -->|Yes| BuyDip
    Drop -->|No| Rise
    Rise -->|Yes| SellRally
```

**Implementation Details:**
- Tracks state dictionaries like `self.last_trade_price[symbol]` across ticks [examples/strategies/02_stock_grid_trading.py:40-43]().
- Validates available position size before executing grid sell orders (`self.get_position(symbol)`) [examples/strategies/02_stock_grid_trading.py:80-81]().

**Sources:** [examples/strategies/02_stock_grid_trading.py:22-94]()

## Cross-Sectional and Multi-Asset Strategies: Momentum Rotation

Multi-asset strategies evaluate performance metrics across a universe of symbols and periodically rebalance portfolio allocations. The following diagram maps the cross-sectional momentum rotation pattern to its code entities (`OnTimerMomentumRotationStrategy`, `on_timer`, `get_history_map`, `rebalance_weights`).

```mermaid
graph TB
    subgraph "Scheduler Space"
        Timer["self.schedule_daily('10:00:00', 'rebalance')"]
        TimerCB["OnTimerMomentumRotationStrategy.on_timer('rebalance')"]
    end
    
    subgraph "Calculation & Execution Space"
        GetMap["self.get_history_map(count, symbols=['AAA', 'BBB'], field='close')"]
        Score["Compute momentum score: (end - start) / start"]
        MaxScore["best_symbol = max(scores, key=...)"]
        Rebalance["self.rebalance_weights({best_symbol: 0.95}, liquidate_unmentioned=True)"]
    end
    
    Timer --> TimerCB
    TimerCB --> GetMap
    GetMap --> Score
    Score --> MaxScore
    MaxScore --> Rebalance
```

**Alternative Implementation via `on_cross_section`:**
- Instead of fixed timers, strategies can override `on_cross_section(trading_date, timestamp)` to execute immediately after the daily bar slice is complete [examples/strategies/09_stock_momentum_rotation_after_bar.py:78-124]().
- Uses `self.order_target_percent()` or `self.rebalance_weights()` to enforce target allocations [examples/strategies/09_stock_momentum_rotation_after_bar.py:71-75]().

**Sources:** [examples/strategies/07_stock_momentum_rotation_on_timer.py:55-99](), [examples/strategies/09_stock_momentum_rotation_after_bar.py:78-124]()

## Advanced Order Management: Bracket / OCO Orders

Complex orders bind entry orders to simultaneous OCO (One-Cancels-Other) take-profit and stop-loss exit legs.

```mermaid
sequenceDiagram
    participant Strat as "BracketStrategy"
    participant Engine as "Engine / OrderManager"
    participant Client as "SimulatedExecutionClient"
    
    Strat->>Engine: "self.place_bracket(symbol, quantity, stop_trigger_price, take_profit_price, ...)"
    Engine->>Engine: "Generate Entry order + OCO Stop/TakeProfit legs"
    Engine->>Client: "Submit orders to execution queue"
    Client->>Strat: "on_order(order) [Status: Accepted / Filled]"
    Client->>Strat: "on_trade(trade) [Execution confirmation]"
    Note over Strat,Engine: "When exit leg triggers, OCO cancels remaining sibling leg automatically."
```

**Implementation Details:**
- Prices must adhere to instrument tick size constraints (e.g., rounded to 0.01 for equities) to prevent rejections [examples/06_complex_orders.py:32-34]().
- Tracks execution state using order IDs returned by `place_bracket()` [examples/06_complex_orders.py:39-48]().

**Sources:** [examples/06_complex_orders.py:14-71]()

## State Continuity: Warm Start & Checkpointing

For production trading and long-horizon rolling tests, AKQuant supports saving engine and strategy snapshots to disk and restoring them without cold-start initialization latency.

```python
# Strategy adaptation for Warm Start (examples/21_warm_start_demo.py)
class MovingAverageStrategy(Strategy):
    def on_start(self) -> None:
        if not self.is_restored:
            self.buy_count = 0
            self.total_volume = 0
        else:
            print("[Strategy] Resumed from snapshot. Indicators retained.")
        
        # Indicator factory must be module-level for pickle compatibility
        self.sma_fast = self.I(factory=partial(_make_sma, self.params.fast_window), name="sma_fast", source="close")
```

**Key Rules for Warm Start:**
- Use `self.is_restored` inside `on_start()` to prevent resetting persistent counters or variables [examples/21_warm_start_demo.py:54-61]().
- Indicator factories passed to `self.I()` must be module-level functions paired with `functools.partial`, as local lambdas cannot be pickled [examples/21_warm_start_demo.py:27-31]().

**Sources:** [examples/21_warm_start_demo.py:40-140](), [docs/zh/advanced/warm_start.md:1-144]()

---

# Page: Strategy Loader and ParamModel

# Strategy Loader and ParamModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/custom_strategy_loader.md](docs/en/advanced/custom_strategy_loader.md)
- [docs/zh/advanced/custom_strategy_loader.md](docs/zh/advanced/custom_strategy_loader.md)
- [docs/zh/start/first_strategy.md](docs/zh/start/first_strategy.md)
- [python/akquant/mcp/service/runs.py](python/akquant/mcp/service/runs.py)
- [python/akquant/params.py](python/akquant/params.py)
- [python/akquant/strategy_loader.py](python/akquant/strategy_loader.py)
- [tests/test_backtest_params.py](tests/test_backtest_params.py)
- [tests/test_optimize_params.py](tests/test_optimize_params.py)
- [tests/test_params.py](tests/test_params.py)
- [tests/test_strategy_loader_candidates.py](tests/test_strategy_loader_candidates.py)
- [tests/test_strategy_loader_reload.py](tests/test_strategy_loader_reload.py)
- [tests/test_strategy_params.py](tests/test_strategy_params.py)

</details>



This page documents the **Strategy Loader** plugin system (`akquant.strategy_loader`) and the **ParamModel** parameter DSL (`akquant.params`). Together, these components decouple strategy execution from static code imports, providing robust dynamic loading across processes (multiprocessing spawn workers) and strictly validated, self-documenting strategy parameters with JSON Schema export.

---

## 1. Strategy Loader System

The strategy loader subsystem enables AKQuant to load strategies from local file paths, byte streams, or custom registry backends. 

### 1.1 Registry and Plugin Discovery
Loaders are registered by name into a global dictionary managed by `register_strategy_loader` and resolved via `get_strategy_loader` [python/akquant/strategy_loader.py:123-181](). 

Third-party packages can register custom loaders without requiring explicit imports in user scripts by declaring an entry point in `pyproject.toml` under `akquant.strategy_loaders` [python/akquant/strategy_loader.py:133-164](). Plugin discovery is lazy—triggered upon the first cache miss in `get_strategy_loader()`, isolating failures to individual plugins [python/akquant/strategy_loader.py:133-181]().

**Strategy Loader Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User requests strategy via path or name"]
    end

    subgraph "Code Entity Space"
        B["get_strategy_loader(name)"]
        C["register_plugin_strategy_loaders()"]
        D["ENTRY_POINT_GROUP akquant.strategy_loaders"]
        E["_LOADERS Registry"]
        F["StrategyLoader Callable"]
    end

    A --> B
    B --> E
    E -- "Cache miss" --> C
    C --> D
    D --> E
    E --> F
```
**Sources:** [python/akquant/strategy_loader.py:23-25](), [python/akquant/strategy_loader.py:123-181]()

### 1.2 The `python_plain` Loader and Candidate Resolution
The default `python_plain` loader compiles Python source code from disk and resolves the target strategy class using a two-tier candidate selection heuristic [docs/zh/advanced/custom_strategy_loader.md:14-34]():
1. **Local Subclasses**: Inspects classes defined directly within the module. If exactly one subclass of `Strategy` is found, it is selected [docs/zh/advanced/custom_strategy_loader.md:14-34]().
2. **Re-exported Subclasses**: If no classes are defined locally (e.g., the module purely re-exports an imported base or strategy), it falls back to all `Strategy` subclasses in the module's namespace, requiring exactly one match [docs/zh/advanced/custom_strategy_loader.md:14-34]().

### 1.3 Multiprocessing Support and Dynamic Finders
When running parallel grid searches (`run_grid_search(max_workers > 1)`), strategy classes are serialized using `pickle` [docs/zh/advanced/custom_strategy_loader.md:115-125](). Because `pickle` serializes only `module.qualname`, worker processes spawned via `spawn` lack parent module state [python/akquant/strategy_loader.py:62-72](). 

To solve this, `python_plain` encodes the absolute source file path into a stable, reversible module name prefixed with `_MODULE_PREFIX` (`akquant_user_strategy_`) [python/akquant/strategy_loader.py:36-60](). AKQuant registers a meta-path finder (`_DynamicStrategyFinder`) during framework import time [python/akquant/strategy_loader.py:98-110]() that intercepts imports of these encoded module names, verifies the source file, and recompiles it using `_FreshSourceLoader` [python/akquant/strategy_loader.py:62-96](), bypassing stale `.pyc` bytecode caches [python/akquant/strategy_loader.py:183-204]().

**Multiprocessing Strategy Deserialization Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Worker process unpickles strategy class reference"]
    end

    subgraph "Code Entity Space"
        B["_DynamicStrategyFinder.find_spec()"]
        C["_decode_module_name()"]
        D["_FreshSourceLoader"]
        E["sys.meta_path"]
    end

    A --> E
    E --> B
    B --> C
    C --> D
    D --> A
```
**Sources:** [python/akquant/strategy_loader.py:36-110](), [python/akquant/strategy_loader.py:183-204]()

---

## 2. ParamModel DSL

`ParamModel` is a Pydantic-based domain-specific language (DSL) that allows strategies to declare, validate, and serialize parameters [python/akquant/params.py:1-21]().

### 2.1 Parameter Field Specifiers
Strategy classes declare parameters using typed specifier functions that wrap Pydantic `Field` metadata [python/akquant/params.py:56-210]():

*   **`IntParam`**: Integer fields with optional `ge` and `le` boundary constraints [python/akquant/params.py:71-91]().
*   **`FloatParam`**: Floating-point fields with numeric bounds [python/akquant/params.py:94-115]().
*   **`BoolParam`**: Boolean configuration flags [python/akquant/params.py:117-132]().
*   **`ChoiceParam`**: String enumeration constrained to a permitted sequence of choices stored in `json_schema_extra` [python/akquant/params.py:134-162]().
*   **`DateRangeParam`**: Date/time boundaries validated via the `DateRange` model (`end >= start`) [python/akquant/params.py:32-54](), [python/akquant/params.py:164-179]().
*   **`ListParam`**: Sequence fields utilizing `default_factory` to prevent mutable default sharing across instances [python/akquant/params.py:181-210]().

### 2.2 Validation, Immutability, and Schema Export
The underlying `ParamModel` base class configures Pydantic with `extra="forbid"`, `str_strip_whitespace=True`, and `frozen=True` [python/akquant/params.py:14-21](). This ensures that parameter instances are read-only at runtime [tests/test_strategy_params.py:48-53]() and reject unknown configuration keys [tests/test_strategy_params.py:62-77]().

*   **`validate_payload(model_cls, payload)`**: Validates raw keyword arguments against the strategy parameter model [python/akquant/params.py:222-235]().
*   **`model_to_schema(model_cls)`**: Exports the complete parameter schema as a JSON Schema dictionary for UI generation or external optimizers [python/akquant/params.py:212-220]().
*   **`to_runtime_kwargs(model)`**: Maps parameter models to engine-level configurations, such as expanding `DateRange` fields into `start_time` and `end_time` [python/akquant/params.py:237-258]().

**ParamModel Validation and Execution Flow**
```mermaid
graph TD
    subgraph "Strategy Definition"
        A["class ParamStrategy(Strategy)"]
        B["fast = IntParam(10, ge=2, le=200)"]
    end

    subgraph "Runtime Validation Space"
        C["validate_payload(ParamModel, payload)"]
        D["ParamModel (frozen=True)"]
        E["to_runtime_kwargs(model)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```
**Sources:** [python/akquant/params.py:14-21](), [python/akquant/params.py:222-258](), [tests/test_strategy_params.py:12-53]()

### 2.3 Legacy Init Migration and Warnings
To assist migration from legacy strategies that relied on custom `__init__` signatures, AKQuant inspects strategy class definitions at load time. If a strategy defines a custom `__init__` accepting parameters without declaring corresponding `ParamSpec` fields, a `UserWarning` is emitted pointing to the user's class definition [tests/test_strategy_params.py:100-156]().

**Sources:** [tests/test_strategy_params.py:1-222](), [python/akquant/params.py:1-262]()

---

## 3. Integration with Backtesting and Optimization

Parameters defined via `ParamModel` integrate seamlessly into execution wrappers:
*   **Backtest Parameter Injection**: `run_backtest` accepts `strategy_params` dictionaries, validating them against `__param_model__` before instantiating the strategy [tests/test_backtest_params.py:41-64]().
*   **Grid Search Verification**: `run_grid_search` and internal validators verify that all keys and candidate lists in `param_grid` conform to the strategy's declared parameter bounds [tests/test_optimize_params.py:16-44]().

**Sources:** [tests/test_backtest_params.py:41-64](), [tests/test_optimize_params.py:16-44]()

---

# Page: Backtesting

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

# Page: run_backtest API

# run_backtest API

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

This document describes the `run_backtest()` function, which serves as the primary high-level entry point for executing quantitative backtests within AKQuant. The function encapsulates the complexity of engine initialization, configuration normalization, historical data ingestion, risk boundary enforcement, and strategy lifecycle orchestration. It acts as the core Python-side facade bridging user strategy definitions with the high-performance Rust execution engine (`_akquant_module.Engine`).

For detailed information on configuration objects (`BacktestConfig`, `StrategyConfig`, `InstrumentConfig`, `RiskConfig`), see [Configuration](#4.2). For data preparation utilities (`load_bar_from_df`, data format requirements), see [Data Preparation](#4.3). For analyzing the `BacktestResult` object returned by this execution runner, see [Results Analysis](#4.4).

Sources: `[python/akquant/backtest/engine.py:1-114]()`, `[python/akquant/backtest/__init__.pyi:91-161]()`

## Function Signature

The `run_backtest` function signature exposes an extensive set of optional parameters to configure data inputs, fee structures, fill semantics, risk constraints, and runtime behavior:

```python
def run_backtest(
    data: Optional[BacktestDataInput] = None,
    strategy: Union[Type[Strategy], Strategy, Callable[[Any, Bar], None], None] = None,
    strategy_source: Optional[Union[str, bytes, os.PathLike[str]]] = None,
    strategy_loader: Optional[str] = None,
    strategy_loader_options: Optional[Dict[str, Any]] = None,
    symbols: Union[str, List[str], Tuple[str, ...], set[str]] = "BENCHMARK",
    initial_cash: Optional[float] = None,
    commission_policy: Optional[CommissionPolicyInput] = None,
    commission_rate: Optional[float] = None,
    stamp_tax_rate: Optional[float] = None,
    transfer_fee_rate: Optional[float] = None,
    min_commission: Optional[float] = None,
    slippage: Optional[Union[float, SlippagePolicyInput]] = None,
    volume_limit_pct: Optional[float] = None,
    timezone: Optional[str] = None,
    t_plus_one: Optional[bool] = None,
    initialize: Optional[Callable[[Any], None]] = None,
    on_start: Optional[Callable[[Any], None]] = None,
    on_resume: Optional[Callable[[Any], None]] = None,
    on_train_signal: Optional[Callable[[Any], None]] = None,
    on_stop: Optional[Callable[[Any], None]] = None,
    on_tick: Optional[Callable[[Any, Any], None]] = None,
    on_order: Optional[Callable[[Any, Any], None]] = None,
    on_trade: Optional[Callable[[Any, Any], None]] = None,
    on_reject: Optional[Callable[[Any, Any], None]] = None,
    on_before_trading: Optional[Callable[[Any, Any, int], None]] = None,
    on_after_trading: Optional[Callable[[Any, Any, int], None]] = None,
    on_cross_section: Optional[Callable[[Any, Any, int], None]] = None,
    on_portfolio_update: Optional[Callable[[Any, Dict[str, Any]], None]] = None,
    on_error: Optional[Callable[[Any, Exception, str, Any], None]] = None,
    on_expiry: Optional[Callable[[Any, Dict[str, Any]], None]] = None,
    on_pre_open: Optional[Callable[[Any, Dict[str, Any]], None]] = None,
    on_timer: Optional[Callable[[Any, str], None]] = None,
    context: Optional[Dict[str, Any]] = None,
    history_depth: Optional[int] = None,
    warmup_period: int = 0,
    lot_size: Union[int, Dict[str, int], None] = None,
    show_progress: Optional[bool] = None,
    start_time: Optional[Union[str, Any]] = None,
    end_time: Optional[Union[str, Any]] = None,
    config: Optional[BacktestConfig] = None,
    custom_matchers: Optional[Dict[AssetType, Any]] = None,
    risk_config: Optional[Union[Dict[str, Any], RiskConfig]] = None,
    strategy_runtime_config: Optional[Union[StrategyRuntimeConfig, Dict[str, Any]]] = None,
    runtime_config_override: bool = True,
    strategy_id: Optional[str] = None,
    strategies_by_slot: Optional[Dict[str, Union[Type[Strategy], Strategy, Callable[[Any, Bar], None]]]] = None,
    strategy_max_order_value: Optional[Dict[str, float]] = None,
    strategy_max_order_size: Optional[Dict[str, float]] = None,
    strategy_max_position_size: Optional[Dict[str, float]] = None,
    strategy_max_daily_loss: Optional[Dict[str, float]] = None,
    strategy_max_drawdown: Optional[Dict[str, float]] = None,
    strategy_reduce_only_after_risk: Optional[Dict[str, bool]] = None,
    strategy_risk_cooldown_bars: Optional[Dict[str, int]] = None,
    strategy_priority: Optional[Dict[str, int]] = None,
    strategy_risk_budget: Optional[Dict[str, float]] = None,
    strategy_fill_policy: Optional[Dict[str, FillMode]] = None,
    strategy_slippage: Optional[Dict[str, Union[float, SlippagePolicyInput]]] = None,
    strategy_commission: Optional[Dict[str, CommissionPolicyInput]] = None,
    portfolio_risk_budget: Optional[float] = None,
    risk_budget_mode: Literal["order_notional", "trade_notional"] = None,
    risk_budget_reset_daily: bool = False,
    on_event: Optional[Callable[[BacktestStreamEvent], None]] = None,
    indicator_recorder: Optional[IndicatorSink] = None,
    broker_profile: Optional[str] = None,
    fill_policy: Optional[FillMode] = None,
    strict_strategy_params: bool = True,
    **kwargs: Any,
) -> BacktestResult
```

Sources: `[python/akquant/backtest/__init__.pyi:91-161]()`

## Parameter Groups

### Data and Strategy Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `data` | `BacktestDataInput` | `None` | Market data source. Supports Pandas/Polars DataFrames, PyArrow tables, lists of `Bar` objects, or `DataFeedAdapter`. |
| `strategy` | `Union[Type[Strategy], Strategy, Callable]` | `None` | Strategy class, pre-instantiated strategy, or functional `on_bar` callback. |
| `strategy_source` | `Union[str, bytes, Path]` | `None` | Dynamic strategy loading source (file path or encrypted bytes). |
| `strategy_loader` | `Optional[str]` | `None` | Loader plugin name (e.g., `python_plain`, `encrypted_external`). |
| `symbols` | `Union[str, List[str]]` | `"BENCHMARK"` | Target symbols to backtest. |
| `strategies_by_slot` | `Dict[str, Strategy]` | `None` | Mapping for multi-strategy iterative slot execution sharing portfolio context. |
| `strict_strategy_params` | `bool` | `True` | Strictly validate strategy constructor parameters against extra `**kwargs`. |

Sources: `[python/akquant/backtest/__init__.pyi:34-43]`, `[python/akquant/backtest/__init__.pyi:91-142]()`

### Capital and Fee Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `initial_cash` | `Optional[float]` | `None` | Starting capital for the portfolio (defaults to `100000.0` inside Rust core). |
| `commission_policy` | `CommissionPolicyInput` | `None` | Detailed fee structure dictionary (`type`, `value`). |
| `commission_rate` | `Optional[float]` | `None` | Shorthand for percentage commission rate. |
| `stamp_tax_rate` | `Optional[float]` | `None` | A-share stamp tax rate. |
| `transfer_fee_rate` | `Optional[float]` | `None` | A-share transfer fee rate. |
| `min_commission` | `Optional[float]` | `None` | Minimum commission floor per transaction. |
| `broker_profile` | `Optional[str]` | `None` | Preset template for market rules and fees (e.g., `cn_stock_miniqmt`). |

Sources: `[python/akquant/backtest/__init__.pyi:98-103]`, `[python/akquant/backtest/__init__.pyi:160]()`, `[docs/zh/advanced/runtime_config.md:195-218]()`

### Execution and Market Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `fill_policy` | `Optional[FillMode]` | `None` | Unified fill semantics object (`NextOpen`, `CurrentClose`, `NextClose`, `NextAverage`, `NextHighLowMid`). |
| `t_plus_one` | `Optional[bool]` | `None` | Enable T+1 trading rules (China A-share settlement model). |
| `slippage` | `SlippageInput` | `None` | Global slippage model (float percentage or policy dictionary). |
| `volume_limit_pct` | `Optional[float]` | `None` | Maximum volume participation ratio per bar. |

Sources: `[python/akquant/backtest/__init__.pyi:104-107]`, `[python/akquant/backtest/__init__.pyi:161]()`

Sources: `[python/akquant/backtest/__init__.pyi:91-161]()`, `[docs/zh/advanced/runtime_config.md:193-219]()`

## Return Value

`run_backtest()` returns a `BacktestResult` instance containing all performance diagnostics, equity curves, trade logs, and order audits computed by the Rust execution engine.

| Attribute | Type | Description |
|-----------|------|-------------|
| `equity_curve` | `list[tuple[int, float]]` | Timestamp-indexed portfolio equity series. |
| `metrics` | `PerformanceMetrics` | Calculated performance statistics (Sharpe ratio, max drawdown, win rate, etc.). |
| `trades` | `list[ClosedTrade]` | List of completed trade position round-trips. |
| `orders_df` | `pd.DataFrame` | DataFrame containing all submitted orders and their final states. |
| `executions` | `list[Trade]` | Raw fill execution records. |

Sources: `[python/akquant/backtest/result.py:9-15]`, `[python/akquant/backtest/engine.py:108]()`

## Internal Workflow

The following diagram maps the logical backtest pipeline stages in natural language to the concrete code entities (`run_backtest`, `_akquant_module.Engine`, `Strategy`, `BacktestResult`) executed during a backtest session.

Title: "run_backtest Pipeline Execution Flow"
```mermaid
sequenceDiagram
    participant User as "User Script"
    participant RB as "run_backtest()"
    participant Loader as "strategy_loader / instantiate_strategy()"
    participant Engine as "_akquant_module.Engine (Rust)"
    participant Strat as "Strategy (Python)"

    User->>RB: "Call run_backtest(data, strategy, ...)"
    Note over RB: "Normalize config, broker_profile, and risk rules"
    
    RB->>Loader: "resolve_strategy_input() & instantiate_strategy()"
    Loader-->>RB: "Initialized Strategy instance / slots"
    
    RB->>Engine: "Create Engine instance & set_cash()"
    Engine-->>RB: "Engine handle"
    
    Note over RB,Engine: "Execute backtest event loop"
    RB->>Engine: "run_backtest_loop()"
    
    Engine->>Strat: "on_start()"
    loop "Market Data Stream"
        Engine->>Strat: "on_bar(bar) / on_tick(tick)"
        Strat->>Engine: "submit_order(Order)"
    end
    Engine->>Strat: "on_stop()"
    
    Engine-->>RB: "Execution complete"
    RB->>BacktestResult: "Construct result payload"
    BacktestResult-->>User: "Return BacktestResult"
```

Sources: `[python/akquant/backtest/engine.py:31-114]`, `[python/akquant/strategy_loader.py:70]`

## Strategy Invocation Patterns

Strategy execution within `run_backtest()` supports three distinct patterns, mapped cleanly to underlying Python classes and functional adapters:

Title: "Strategy Invocation Architecture"
```mermaid
flowchart TD
    A["run_backtest() entry"] --> B{"Strategy Input Type?"}
    
    B -- "Class Type (Type[Strategy])" --> C["instantiate_strategy(strategy, **kwargs)"]
    B -- "Pre-instantiated Strategy" --> D["Use instance directly"]
    B -- "Callable (on_bar function)" --> E["FunctionalStrategy(initialize, on_bar, ...)"]
    B -- "strategies_by_slot dict" --> F["Multi-Slot Iterative StrategyHandler"]
    
    C --> G["Engine.run_backtest_loop()"]
    D --> G
    E --> G
    F --> G

    subcode ["Code Entity Mapping"]
        C -.-> C1["python/akquant/strategy.py:instantiate_strategy"]
        E -.-> E1["python/akquant/backtest/__init__.pyi:FunctionalStrategy"]
        F -.-> F1["python/akquant/backtest/engine.py:strategies_by_slot"]
    end
```

Sources: `[python/akquant/backtest/__init__.pyi:45-67]`, `[python/akquant/backtest/__init__.pyi:140-142]`, `[python/akquant/strategy.py:88]`

## Execution Modes and Fill Policies

Order matching semantics are configured via `fill_policy` (using `FillMode` subclasses rather than legacy dictionaries). 

| FillMode Class | Price Basis | Temporal Timing | Bar Offset | Description |
|----------------|-------------|-----------------|------------|-------------|
| `NextOpen()` | `open` | `next_event` | `1` | Fills at the opening price of the subsequent bar. |
| `CurrentClose()` | `close` | `same_cycle` | `0` | Fills at the current bar close (immediate or deferred). |
| `NextClose()` | `close` | `next_event` | `1` | Fills at the closing price of the subsequent bar. |
| `NextAverage()` | `ohlc4` / `hl2` | `next_event` | `1` | Fills at bar average prices. |

Sources: `[python/akquant/backtest/engine.py:117-139]`, `[python/akquant/backtest/fill_mode.py]`

## T+1 and Market Models

When `t_plus_one=True` or `broker_profile` sets Chinese market rules, the execution engine enforces:
1. **Available Position Lock**: Equities bought during the current trading session cannot be sold until subsequent sessions.
2. **Settlement and Tax Rules**: Automatic application of stamp tax (`stamp_tax_rate`), transfer fees (`transfer_fee_rate`), and minimum commission thresholds.

Sources: `[docs/zh/advanced/runtime_config.md:210-219]`, `[python/akquant/backtest/engine.py:40]`

## Advanced Configuration

- **Warmup Period (`warmup_period`)**: Number of historical bars consumed by the engine to seed indicator buffers before firing `on_bar`.
- **History Depth (`history_depth`)**: Controls rolling buffer storage available to strategy history queries.
- **Runtime Configuration (`strategy_runtime_config`)**: Injects runtime execution switches (`error_mode`, `portfolio_update_eps`) without modifying strategy code.

Sources: `[docs/en/advanced/runtime_config.md:7-32]`, `[python/akquant/backtest/__init__.pyi:126-137]`

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/runtime_config.md](docs/en/advanced/runtime_config.md)
- [docs/zh/advanced/runtime_config.md](docs/zh/advanced/runtime_config.md)
- [python/akquant/__init__.py](python/akquant/__init__.py)
- [python/akquant/backtest/__init__.pyi](python/akquant/backtest/__init__.pyi)
- [python/akquant/backtest/fill_mode.py](python/akquant/backtest/fill_mode.py)
- [python/akquant/config.py](python/akquant/config.py)
- [tests/test_fill_mode.py](tests/test_fill_mode.py)
- [tests/test_live_public_api.py](tests/test_live_public_api.py)
- [tests/test_volume_limit.py](tests/test_volume_limit.py)

</details>



## Purpose and Scope

This page documents the configuration system in AKQuant, covering all configuration objects and parameters used to control backtest and live execution behavior. The configuration system provides a hierarchical, type-safe approach to defining simulation scenarios, strategy settings, instrument properties, risk rules, and execution modes [python/akquant/config.py:19-74](). AKQuant utilizes a hybrid configuration model where high-level Python dataclasses are mapped to performant Rust structures via the PyO3 bridge.

Sources: [python/akquant/config.py:19-74]()

---

## Configuration Hierarchy

AKQuant's configuration system is organized into four distinct levels, allowing for granular control from global simulation settings down to specific asset properties [python/akquant/config.py:25-47]().

Title: Natural Language Space to Code Entity Space - Configuration Hierarchy
```mermaid
graph TB
    RunBacktest["run_backtest()"]
    
    subgraph "Top-Level: BacktestConfig"
        BC["BacktestConfig<br/>(Simulation Scenario)"]
        TimeRange["'When?'<br/>start_time, end_time"]
        Assets["'What assets?'<br/>instruments, instruments_config"]
    end
    
    subgraph "Account-Level: StrategyConfig"
        SC["StrategyConfig<br/>(Account & Execution)"]
        Money["'How much money?'<br/>initial_cash"]
        Exec["'How to execute?'<br/>slippage, volume_limit_pct"]
    end
    
    subgraph "Safety-Level: RiskConfig"
        RC["RiskConfig<br/>(Safety Constraints)"]
        Limits["'How large?'<br/>max_position_pct, max_order_size"]
        Stop["'When to stop?'<br/>max_account_drawdown, stop_loss_threshold"]
    end
    
    subgraph "Asset-Level: InstrumentConfig"
        IC["InstrumentConfig<br/>(Asset Properties)"]
        AssetType["'What is it?'<br/>symbol, asset_type, multiplier"]
        Leverage["'How much leverage?'<br/>margin_ratio"]
    end
    
    RunBacktest --> BC
    BC --> SC
    SC --> RC
    BC --> IC
```

Sources: [python/akquant/config.py:25-47](), [python/akquant/backtest/__init__.pyi:91-132]()

---

## BacktestConfig

`BacktestConfig` aggregates all parameters required for a simulation. It is the primary object passed to the `run_backtest` entry point [python/akquant/backtest/__init__.pyi:91-132]().

### Structure

| Parameter | Type | Description |
|-----------|------|-------------|
| `strategy_config` | `StrategyConfig` | Account and execution settings [python/akquant/config.py:30](). |
| `start_time` | `Optional[Union[str, date, datetime]]` | Start of the backtest period [python/akquant/config.py:28](). |
| `end_time` | `Optional[Union[str, date, datetime]]` | End of the backtest period [python/akquant/config.py:28](). |
| `instruments` | `Optional[List[str]]` | List of symbols to include [python/akquant/config.py:29](). |
| `instruments_config` | `Union[List[InstrumentConfig], Dict[str, InstrumentConfig]]` | Detailed per-asset specifications [python/akquant/config.py:29](). |
| `timezone` | `str` | Timezone for data alignment (default: `"Asia/Shanghai"`). |
| `history_depth` | `int` | Size of the `HistoryBuffer` for technical indicators. |

Sources: [python/akquant/config.py:27-73](), [python/akquant/backtest/__init__.pyi:132]()

---

## StrategyConfig

`StrategyConfig` defines the account initial state, execution rules, and default risk tolerances [python/akquant/config.py:38-42]().

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `initial_cash` | `100,000.0` | Starting account balance [python/akquant/config.py:39](). |
| `commission_rate` | `0.0` | Global commission rate. |
| `slippage` | `0.0` | Global slippage model (percentage or fixed) [python/akquant/config.py:40](). |
| `volume_limit_pct` | `0.0` (unlimited) | Maximum percentage of a Bar's volume an order can fill [tests/test_volume_limit.py:97-99](). |
| `risk` | `RiskConfig` | Attached risk management rules [python/akquant/config.py:41](). |

Sources: [python/akquant/config.py:38-42](), [tests/test_volume_limit.py:97-99]()

---

## InstrumentConfig

`InstrumentConfig` is essential for non-equity assets like Futures, Options, and Convertible Bonds, where contract multipliers and margin requirements vary [python/akquant/config.py:33-37]().

### Asset Type Mapping

Title: Natural Language Space to Code Entity Space - Asset Type Mapping
```mermaid
graph LR
    Input["InstrumentConfig.asset_type"]
    Enum["InstrumentAssetTypeEnum"]
    Rust["AssetType (Rust Enum)"]

    Input -- "STOCK" --> Enum
    Input -- "FUTURES" --> Enum
    Input -- "OPTION" --> Enum
    
    Enum -- "PyO3" --> Rust
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `symbol` | `str` | Required | Unique identifier (e.g., `"AAPL"`, `"RB2305"`) [python/akquant/config.py:180](). |
| `asset_type` | `str` | `"STOCK"` | `STOCK`, `FUTURES`, `FUND`, `OPTION`, or product presets (`ETF_OPTION`, `CONVERTIBLE_BOND`) [python/akquant/config.py:181-184](). |
| `multiplier` | `float` | `1.0` | Contract multiplier [python/akquant/config.py:185-186](). |
| `margin_ratio` | `float` | `1.0` | Margin ratio (e.g., `0.1` for 10% margin) [python/akquant/config.py:187-189](). |
| `tick_size` | `float` | Asset-dependent | Minimum price increment [python/akquant/config.py:190-192](). |
| `lot_size` | `int` | `None` | Minimum trading unit (round lot) [python/akquant/config.py:193](). |

Sources: [python/akquant/config.py:134-194](), [python/akquant/config.py:101-108]()

---

## RiskConfig

The `RiskConfig` controls risk enforcement. Rules are evaluated before orders reach the execution engine [python/akquant/config.py:43-46]().

### Risk Rules & Enforcement

| Rule Class / Parameter | Parameter (Python) | Violation Result |
|------------------------|--------------------|------------------|
| `max_order_size` | `max_order_size` | `OrderStatus::Rejected` |
| `max_position_pct` | `max_position_pct` | `OrderStatus::Rejected` |
| `max_position_size` | `max_position_size` | `OrderStatus::Rejected` |
| `restricted_list` | `restricted_list` | `OrderStatus::Rejected` |
| `stop_loss_threshold` | `stop_loss_threshold` | Triggers risk action |

Sources: [python/akquant/config.py:43-46](), [python/akquant/backtest/__init__.pyi:143-151]()

---

## FillMode and Execution Mode

AKQuant uses named `FillMode` subclasses to determine order execution timing and price basis, replacing legacy flat dictionaries [python/akquant/backtest/fill_mode.py:1-7]().

### Concrete Fill Modes

*   `NextOpen()`: Fill at the open of the next bar (`("open", 1, "same_cycle")`) [python/akquant/backtest/fill_mode.py:37-42]().
*   `NextClose()`: Fill at the close of the next bar (`("close", 1, "same_cycle")`) [python/akquant/backtest/fill_mode.py:44-50]().
*   `NextAverage()`: Fill at the next bar's OHLC4 average (`("ohlc4", 1, "same_cycle")`) [python/akquant/backtest/fill_mode.py:52-58]().
*   `NextHighLowMid()`: Fill at the next bar's `(high+low)/2` (`("hl2", 1, "same_cycle")`) [python/akquant/backtest/fill_mode.py:60-66]().
*   `CurrentClose(timer_fill_timing="immediate"|"deferred")`: Fill at the current bar's close (`("close", 0, "same_cycle"|"next_event")`) [python/akquant/backtest/fill_mode.py:68-94]().

Sources: [python/akquant/backtest/fill_mode.py:15-94](), [tests/test_fill_mode.py:18-30]()

---

## Runtime Config (`StrategyRuntimeConfig`)

`StrategyRuntimeConfig` lets you control strategy runtime behavior at call sites without modifying strategy code [docs/en/advanced/runtime_config.md:1-7]().

### Parameter Matrix

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `error_mode` | `"raise" \| "continue" \| "legacy"` | `"raise"` | Controls callback exception handling policy [docs/en/advanced/runtime_config.md:46-48](). |
| `portfolio_update_eps` | `float` (`>= 0`) | `0.0` | Filters out micro-fluctuations in account updates [docs/en/advanced/runtime_config.md:46-49](). |
| `re_raise_on_error` | `bool` | `True` | Legacy fallback flag when `error_mode="legacy"` [docs/en/advanced/runtime_config.md:46-50](). |

Sources: [docs/en/advanced/runtime_config.md:1-52]()

---

## Configuration Flow & Implementation

The configuration flows from Python dataclasses into the Rust engine components via PyO3 bindings.

Title: Data Flow - Python to Rust Configuration Architecture
```mermaid
graph TD
    subgraph "Python Space (config.py)"
        PyBC["BacktestConfig"]
        PySC["StrategyConfig"]
        PyRC["RiskConfig"]
        PyIC["InstrumentConfig"]
    end

    subgraph "Code Entity Space (Rust Core Engine)"
        REngine["Engine"]
        RRM["RiskManager"]
        RMM["MarketModel"]
        RP["Portfolio"]
        RI["Instrument"]
    end

    PyBC -- "Initializes" --> REngine
    PySC -- "Configures" --> RMM
    PyRC -- "Maps to" --> RRM
    PySC -- "Sets initial cash" --> RP
    PyIC -- "Maps to" --> RI
```

Sources: [python/akquant/config.py:19-74](), [python/akquant/backtest/__init__.pyi:91-161]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/timezone.md](docs/en/advanced/timezone.md)
- [docs/en/guide/data.md](docs/en/guide/data.md)
- [docs/zh/advanced/timezone.md](docs/zh/advanced/timezone.md)
- [docs/zh/guide/data.md](docs/zh/guide/data.md)
- [docs/zh/guide/quant_basics.md](docs/zh/guide/quant_basics.md)
- [docs/zh/textbook/03_data.md](docs/zh/textbook/03_data.md)
- [examples/59_akshare_etf_rotation.py](examples/59_akshare_etf_rotation.py)
- [examples/textbook/ch03_data.py](examples/textbook/ch03_data.py)
- [python/akquant/backtest/tick_input.py](python/akquant/backtest/tick_input.py)
- [python/akquant/data.py](python/akquant/data.py)
- [python/akquant/feed_adapter.py](python/akquant/feed_adapter.py)
- [python/akquant/gateway/brokers/ctp/adapter.py](python/akquant/gateway/brokers/ctp/adapter.py)
- [python/akquant/gateway/brokers/ctp/native.py](python/akquant/gateway/brokers/ctp/native.py)
- [python/akquant/gateway/protocols.py](python/akquant/gateway/protocols.py)
- [python/akquant/mcp/service/data.py](python/akquant/mcp/service/data.py)
- [python/akquant/normalize.py](python/akquant/normalize.py)
- [python/akquant/schema.py](python/akquant/schema.py)
- [python/akquant/utils/__init__.py](python/akquant/utils/__init__.py)
- [src/data/aggregator.rs](src/data/aggregator.rs)
- [tests/mcp_server/test_mcp_data.py](tests/mcp_server/test_mcp_data.py)
- [tests/test_backtest_tick_aggregate.py](tests/test_backtest_tick_aggregate.py)
- [tests/test_bar_aggregator_live.py](tests/test_bar_aggregator_live.py)
- [tests/test_data_catalog.py](tests/test_data_catalog.py)
- [tests/test_feed_adapter.py](tests/test_feed_adapter.py)
- [tests/test_fetch_akshare_symbol.py](tests/test_fetch_akshare_symbol.py)
- [tests/test_gateway_ctp_dual_stream.py](tests/test_gateway_ctp_dual_stream.py)
- [tests/test_naive_timezone.py](tests/test_naive_timezone.py)
- [tests/test_normalize.py](tests/test_normalize.py)
- [tests/test_parquet_stream.py](tests/test_parquet_stream.py)
- [tests/test_source_trading_day.py](tests/test_source_trading_day.py)
- [tests/test_tick_input.py](tests/test_tick_input.py)

</details>



This page details how market data is loaded, formatted, normalized, and fed into the AKQuant engine. It covers required column detection, timezone handling, tick input parsing, `DataFeedAdapter` workflows, CSV/Parquet streaming adapters, and custom factor normalization.

## 1. Data Format Standards and Required Columns

AKQuant's core engine processes data as canonical `Bar` or `Tick` objects, or via zero-copy columnar arrays [docs/zh/guide/data.md:5-9](). Input data can be supplied via Pandas DataFrames, Polars DataFrames/LazyFrames, or PyArrow Tables [docs/zh/guide/data.md:9]().

### Required Columns
A DataFrame must contain the following standardized columns (case-insensitive, converted to lowercase internally) [docs/zh/guide/data.md:19-21]():

| Column Name | Type | Description |
| :--- | :--- | :--- |
| `date` / `time` / `datetime` | `datetime64[ns]` | Timestamp index. Represents the bar's **interval end** (e.g., 09:31 covers `(09:30, 09:31]`) [docs/zh/guide/data.md:25](). |
| `open` | `float` | Open price [docs/zh/guide/data.md:26]() |
| `high` | `float` | High price [docs/zh/guide/data.md:27]() |
| `low` | `float` | Low price [docs/zh/guide/data.md:28]() |
| `close` | `float` | Close price [docs/zh/guide/data.md:29]() |
| `volume` | `float` | Trading volume [docs/zh/guide/data.md:30]() |
| `symbol` | `str` | Ticker symbol (required for multi-symbol datasets) [docs/zh/guide/data.md:31](), [docs/zh/guide/data.md:38]() |

Sources: [docs/zh/guide/data.md:5-45](), [docs/en/guide/data.md:5-45]()

---

## 2. Normalization Funnel and Code Entities

The normalization pipeline bridges Python data types to the Rust core via `normalize.py` and utility functions [python/akquant/utils/__init__.py:10-31]().

Title: "Normalization Funnel Architecture"
```mermaid
graph TD
    UserInputs["User Inputs<br/>(pandas.DataFrame / polars.DataFrame / pyarrow.Table)"] --> Funnel["normalize_market_input()<br/>[python/akquant/backtest/tick_input.py]"]
    
    subgraph "Normalization Funnel"
        Funnel --> Resolve["resolve_columns()<br/>[python/akquant/normalize.py]"]
        Resolve --> TZ["_timestamps_to_utc_ns()<br/>[python/akquant/normalize.py]"]
        TZ --> Arrays["dataframe_to_arrays()<br/>[python/akquant/normalize.py]"]
    end
    
    Arrays --> RustCore["DataFeed::add_arrays()<br/>[src/data/feed.rs]"]
    RustCore --> Engine["BarColumns::from_py_arrays()<br/>[src/data/client.rs]"]
```
Sources: [python/akquant/normalize.py:1-124](), [python/akquant/backtest/tick_input.py:24-58]()

---

## 3. Column Name Detection System

The column resolution engine maps diverse naming conventions to canonical AKQuant schema fields using `resolve_columns()` [python/akquant/normalize.py:95-114]().

### Detection Priority and Aliases
1. **Exact Match**: Checks exact string match against canonical schema keys.
2. **Case-Insensitive Match**: Falls back to lowercase matching.
3. **Index Fallback**: Automatically promotes a `DatetimeIndex` to the timestamp column if no explicit time column exists [docs/zh/guide/data.md:41-43]().

| Canonical Field | Recognized Aliases (`COLUMN_ALIASES`) |
| :--- | :--- |
| `timestamp` | `date`, `time`, `datetime`, `timestamp`, `日期` |
| `open` | `open`, `开盘` |
| `high` | `high`, `最高` |
| `low` | `low`, `最低` |
| `close` | `close`, `收盘` |
| `volume` | `volume`, `vol`, `成交量` |
| `symbol` | `symbol`, `code`, `ticker`, `股票代码` |

Sources: [python/akquant/normalize.py:95-114]()

---

## 4. Timezone Handling and Internal UTC Storage

AKQuant internally processes all event timelines using **UTC nanoseconds (`int64`)** to ensure cross-market consistency [docs/zh/advanced/timezone.md:3-10]().

Title: "Timezone Conversion Pipeline"
```mermaid
graph LR
    DataFrameInput["DataFrame Input<br/>[pd.DataFrame]"] --> CheckTZ{"tzinfo Present?"}
    CheckTZ -- "No (Naive)" --> Localize["tz_localize(timezone)<br/>[Asia/Shanghai default]"]
    CheckTZ -- "Yes (Aware)" --> Convert["tz_convert(UTC)<br/>[pandas.Timestamp]"]
    Localize --> Convert
    Convert --> AsType["astype('int64')<br/>[UTC Nanoseconds]"]
    AsType --> RustEngine["Rust Engine Event Bus<br/>[src/data/client.rs]"]
```
Sources: [python/akquant/normalize.py:53-92](), [docs/zh/advanced/timezone.md:7-13]()

---

## 5. Tick Input Parsing and Bar Aggregation

When passing mixed `Bar` and `Tick` sequences to `run_backtest(data=...)`, `normalize_market_input` and `aggregate_ticks_into_feed` classify and structure the input [python/akquant/backtest/tick_input.py:24-131]().

### Key Mechanisms:
- **Type Safety**: `normalize_market_input()` validates every element in the sequence, raising a `TypeError` for invalid types [python/akquant/backtest/tick_input.py:25-54]().
- **Volume Accumulation Mode**: `aggregate_ticks_into_feed()` initializes `BarAggregator` with `volume_is_cumulative=False`, treating incoming ticks as single-trade volumes rather than daily cumulative totals [python/akquant/backtest/tick_input.py:88-100]().
- **Right-Closed Bucketing**: `BarAggregator` buckets ticks into right-closed intervals `(S, E]`, stamping closed bars at interval end (`timestamp = E`, `interval_start = S`) [src/data/aggregator.rs:92-95]().

Sources: [python/akquant/backtest/tick_input.py:1-131](), [src/data/aggregator.rs:88-117]()

---

## 6. DataFeedAdapter and Parquet Streaming Adapters

AKQuant supports composable feed adapters and memory-bounded out-of-core streaming for large datasets [docs/zh/guide/data.md:124-215]().

### DataFeedAdapter Protocol
Adapters like `CSVFeedAdapter` allow streaming transformations such as `.resample()` and `.replay()` [docs/zh/guide/data.md:128-141]().

### Out-of-Core Parquet Streaming
For multi-gigabyte datasets, `DataFeed.from_parquet()` streams data in configurable chunks (`chunk_size`, default 65,536 rows) via Polars [docs/zh/guide/data.md:190-215]().

Title: "Out-of-Core Parquet Pipeline"
```mermaid
graph TD
    ParquetDisk["Parquet File on Disk<br/>[.parquet]"] --> Scan["polars::scan_parquet()<br/>[src/data/parquet_stream.rs]"]
    Scan --> StreamClient["ParquetStreamClient<br/>[Rust Core]"]
    StreamClient -- "Chunks (size N)" --> Buffer["VecDeque[Bar]<br/>[Memory Bounded]"]
    Buffer --> Engine["Backtest Engine Event Loop<br/>[run_backtest()]"]
```
Sources: [src/data/parquet_stream.rs:1-31](), [docs/zh/guide/data.md:190-215]()

---

## 7. Extra Fields for Custom Factors

Unidentified numeric columns in input DataFrames are preserved as custom factor attributes [python/akquant/normalize.py:169-181]().

1. **Detection**: `dataframe_to_arrays()` scans columns; any numeric column not part of the standard OHLCV set is packed into an `extra` dictionary [python/akquant/normalize.py:169-181]().
2. **Storage**: Stored as `HashMap<String, f64>` inside each canonical `Bar` instance [src/data/client.rs:111-112]().
3. **Strategy Access**: Retrieved within strategies via `bar.extra["factor_name"]`.

Sources: [python/akquant/normalize.py:169-181](), [src/data/client.rs:111-112]()

---

# Page: Results Analysis

# Results Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/analysis.md](docs/en/guide/analysis.md)
- [docs/en/start/quickstart.md](docs/en/start/quickstart.md)
- [docs/zh/guide/analysis.md](docs/zh/guide/analysis.md)
- [docs/zh/start/quickstart.md](docs/zh/start/quickstart.md)
- [python/akquant/analysis/benchmark.py](python/akquant/analysis/benchmark.py)
- [python/akquant/backtest/merge.py](python/akquant/backtest/merge.py)
- [python/akquant/backtest/result.py](python/akquant/backtest/result.py)
- [python/akquant/indicator_recording.py](python/akquant/indicator_recording.py)
- [python/akquant/plot/dashboard.py](python/akquant/plot/dashboard.py)
- [python/akquant/plot/report.py](python/akquant/plot/report.py)
- [src/analysis/live_stats.rs](src/analysis/live_stats.rs)
- [src/analysis/mod.rs](src/analysis/mod.rs)
- [src/analysis/result.rs](src/analysis/result.rs)
- [src/analysis/strategy_stats.rs](src/analysis/strategy_stats.rs)
- [src/analysis/tests.rs](src/analysis/tests.rs)
- [src/analysis/tracker.rs](src/analysis/tracker.rs)
- [src/lib.rs](src/lib.rs)
- [src/statistics/mod.rs](src/statistics/mod.rs)
- [tests/test_indicator_recording.py](tests/test_indicator_recording.py)
- [tests/test_merge_results.py](tests/test_merge_results.py)
- [tests/test_report_helpers.py](tests/test_report_helpers.py)
- [tests/test_report_plot_extensions.py](tests/test_report_plot_extensions.py)

</details>



This page documents the `BacktestResult` object returned by `run_backtest`, its structure, performance metrics, data access methods, visualization tools, benchmark analysis, and multi-segment result merging.

Sources: [python/akquant/backtest/result.py:50-90](), [src/analysis/result.rs:34-75]()

---

## BacktestResult Object Structure

The `BacktestResult` class (`python/akquant/backtest/result.py`) wraps the underlying Rust `BacktestResult` struct (`src/analysis/result.rs`) to provide Python-friendly properties and Pandas DataFrame views.

```mermaid
graph LR
    subgraph "Python Entity Space"
        P_WRAPPER["BackterResult python/akquant/backtest/result.py:BacktestResult"]
        P_EQUITY["equity_curve python/akquant/backtest/result.py:equity_curve"]
        P_TRADES["trades_df python/akquant/backtest/result.py:trades_df"]
        P_POSITIONS["positions_df python/akquant/backtest/result.py:positions_df"]
        P_METRICS["metrics_df python/akquant/backtest/result.py:metrics_df"]
    end
    
    subgraph "Rust Entity Space"
        R_RESULT["BacktestResult src/analysis/result.rs:BacktestResult"]
        R_EQUITY["equity_curve src/analysis/result.rs:equity_curve"]
        R_TRADES["trades src/analysis/result.rs:trades"]
        R_SNAPS["snapshots src/analysis/result.rs:snapshots"]
        R_METRICS["metrics src/analysis/result.rs:metrics"]
    end
    
    P_WRAPPER -- "wraps" --> R_RESULT
    P_EQUITY -- "converts" --> R_EQUITY
    P_TRADES -- "converts" --> R_TRADES
    P_POSITIONS -- "converts" --> R_SNAPS
    P_METRICS -- "converts" --> R_METRICS
```

**Key Properties and Methods:**

| Property / Method | Type | Description |
|-------------------|------|-------------|
| `metrics_df` | DataFrame | Comprehensive performance metrics (Sharpe, Calmar, etc.) |
| `equity_curve` | Series | Time-series of total account equity |
| `trades_df` | DataFrame | All closed trades with entry/exit details and PnL |
| `orders_df` | DataFrame | All order records including status and fill info |
| `positions_df` | DataFrame | Time-series of position snapshots for all symbols |
| `viz.report()` | Method | Generates an interactive Plotly HTML report |

Sources: [python/akquant/backtest/result.py:50-90](), [src/analysis/result.rs:34-75]()

---

## Performance Metrics

Metrics are calculated in the Rust core for maximum precision using the `rust_decimal` crate before being exposed to Python.

### Metrics Calculation Pipeline

```mermaid
graph TD
    INPUT["CalculatorInput src/analysis/result.rs:CalculatorInput"] --> CALC["BacktestResult::calculate src/analysis/result.rs:calculate"]
    
    subgraph "Risk Analysis"
        CALC --> MDD["DrawdownState src/analysis/result.rs:DrawdownState"]
        CALC --> VAR["VaR / CVaR src/analysis/result.rs:calculate"]
    end
    
    subgraph "Return Analysis"
        CALC --> ANN["Annualized Return src/analysis/result.rs:calculate"]
        CALC --> VOL["Volatility src/analysis/result.rs:calculate"]
    end
    
    subgraph "Ratio Calculation"
        ANN & VOL --> SHARPE["Sharpe Ratio src/analysis/result.rs:calculate"]
        ANN & MDD --> CALMAR["Calmar Ratio src/analysis/result.rs:calculate"]
    end
```

### Metrics Reference Table

| Metric | Description | Source / Calculation |
|--------|-------------|----------------------|
| `annualized_return` | Compound Annual Growth Rate | [src/analysis/result.rs:116-191]() |
| `max_drawdown_pct` | Maximum peak-to-trough decline (%) | [src/analysis/result.rs:116-191]() |
| `sharpe_ratio` | Risk-adjusted return (vs Volatility) | [src/analysis/result.rs:116-191]() |
| `sortino_ratio` | Risk-adjusted return (vs Downside Vol) | [src/analysis/result.rs:116-191]() |
| `ulcer_index` | Measure of drawdown depth and duration | [src/analysis/result.rs:116-191]() |
| `equity_r2` | R² of linear regression on equity curve | [src/analysis/result.rs:116-191]() |
| `var_95` | Value at Risk (95% confidence) | [src/analysis/result.rs:116-191]() |

Sources: [src/analysis/result.rs:116-191]()

---

## Curves and Data Flow

The `StatisticsManager` in the Rust core tracks portfolio states at every step to build equity, cash, and margin curves.

```mermaid
graph LR
    subgraph "Statistics Manager"
        E_CURVE["equity_curve src/statistics/mod.rs:StatisticsManager"]
        C_CURVE["cash_curve src/statistics/mod.rs:StatisticsManager"]
        M_CURVE["margin_curve src/statistics/mod.rs:StatisticsManager"]
        SNAPS["snapshots src/statistics/mod.rs:StatisticsManager"]
    end
    
    subgraph "Python Result"
        P_EQUITY["equity_curve python/akquant/backtest/result.py:equity_curve"]
        P_CASH["cash_curve python/akquant/backtest/result.py:cash_curve"]
        P_MARGIN["margin_curve python/akquant/backtest/result.py:margin_curve"]
    end
    
    E_CURVE --> P_EQUITY
    C_CURVE --> P_CASH
    M_CURVE --> P_MARGIN
```

### Curve Processing Logic
1. **Update**: The engine invokes `StatisticsManager::update` after every event to record equity, cash, and margin [src/statistics/mod.rs:63-67]().
2. **Snapshot**: `StatisticsManager::record_snapshot` captures detailed position composition [src/statistics/mod.rs:70-87]().
3. **Conversion**: Python properties convert Rust `Decimal` vectors into `pd.Series` with timezone-aware indices [python/akquant/backtest/result.py:93-144]().

Sources: [src/statistics/mod.rs:63-87](), [python/akquant/backtest/result.py:93-194]()

---

## Trade and Order Analysis

The `trades_df` and `orders_df` properties unpack executed transactions and submitted orders into tabular formats.

- **`trades_df`**: Contains closed round-trip trades, including `net_pnl`, `return_pct`, `commission`, and holding duration.
- **`orders_df`**: Records all order lifecycle events, prices, requested quantities, and fill statuses.
- **`positions_df`**: Provides temporal snapshots of open positions, tracking `long_shares`, `short_shares`, `market_value`, and `unrealized_pnl` [src/statistics/mod.rs:111-157]().

Sources: [python/akquant/backtest/result.py:228-351](), [src/statistics/mod.rs:111-157]()

---

## Benchmark Analysis

AKQuant offers a structured `benchmark_analysis` method to compare strategy returns against external benchmark time series [docs/en/guide/analysis.md:35-55]().

```python
benchmark_analysis = result.benchmark_analysis(
    benchmark=benchmark_returns,
    curve_freq="D",
)
summary = benchmark_analysis["summary"]
series = benchmark_analysis["series"]
```

- **`summary`**: Aggregate relative metrics such as `total_excess`, `annual_excess`, `tracking_error`, `alpha`, `beta`, and `information_ratio`.
- **`series`**: Aligned daily time-series containing strategy returns, benchmark returns, and excess returns.

Sources: [docs/en/guide/analysis.md:35-55](), [python/akquant/plot/report.py:9-27]()

---

## Result Merging

When running multi-segment backtests via checkpoint continuation (`run_from_checkpoint`), each segment returns an independent `BacktestResult` [python/akquant/backtest/merge.py:1-12](). 

The `merge_results` function concatenates curves, trades, and orders across segments and recomputes core metrics:

```python
from akquant.backtest.merge import merge_results

merged = merge_results([result_part1, result_part2])
```

- **Curve Concatenation**: Merges equity, cash, and margin curves while deduplicating segment boundaries.
- **Metric Recomputation**: Re-evaluates compound returns, drawdowns, Sharpe, and Sortino ratios based on the unified timeline [python/akquant/backtest/merge.py:65-176]().

Sources: [python/akquant/backtest/merge.py:1-176]()

---

## Visualization Tools and Indicator Outputs

The `viz` namespace provides comprehensive reporting and charting integrations via Plotly [python/akquant/plot/report.py:1-44]().

- **HTML Reports**: `result.viz.report(filename="report.html", benchmark=...)` builds a standalone dashboard containing equity curves, drawdowns, trade distributions, and benchmark comparisons.
- **Indicator Outputs**: Recorded indicators via `self.record_indicator()` are compiled into `result.indicator_outputs`, supporting custom pane layouts and round-trip JSON exports [tests/test_indicator_recording.py:68-114]().

Sources: [python/akquant/plot/report.py:1-44](), [tests/test_indicator_recording.py:68-114]()

---

# Page: Streaming API

# Streaming API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/22_strategy_runtime_config_demo.py](examples/22_strategy_runtime_config_demo.py)
- [examples/25_streaming_backtest_demo.py](examples/25_streaming_backtest_demo.py)
- [examples/33_report_and_analysis_outputs.py](examples/33_report_and_analysis_outputs.py)
- [python/akquant/indicator_stream.py](python/akquant/indicator_stream.py)
- [python/akquant/live/_stream_sink.py](python/akquant/live/_stream_sink.py)
- [python/akquant/stream_schema.py](python/akquant/stream_schema.py)
- [python/akquant/trade_stream.py](python/akquant/trade_stream.py)
- [src/pipeline/stages/shared.rs](src/pipeline/stages/shared.rs)
- [tests/test_candle_render_type.py](tests/test_candle_render_type.py)
- [tests/test_drawing_stream.py](tests/test_drawing_stream.py)
- [tests/test_trade_stream_bridge.py](tests/test_trade_stream_bridge.py)

</details>



The Streaming API in AKQuant provides a high-performance, event-driven mechanism for real-time observability and auditing during backtests and live sessions. By utilizing a non-blocking event stream, users can monitor progress, equity fluctuations, order executions, risk alerts, and streaming indicators as they occur. This chapter documents the `BacktestStreamEvent` data structure, event types, stream schema versioning, configuration parameters, stream bridges, and error-handling modes.

Sources: [python/akquant/backtest/__init__.pyi:64-71](), [python/akquant/stream_schema.py:1-73]()

## Overview and Data Flow

The streaming system is integrated directly into the core execution pipeline [python/akquant/backtest/__init__.pyi:112-181](). It dispatches `BacktestStreamEvent` objects [python/akquant/backtest/__init__.pyi:64-71]() through a configurable buffer from the underlying Rust engine to user-defined Python callbacks (`on_event`), ensuring observability does not degrade core performance.

**Streaming Event Pipeline**
```mermaid
graph TD
    EngineStep["Engine::step"] --> EmitEvent["Engine::emit_stream_event"]
    EmitEvent --> StreamBuffer["Stream Buffer (stream_max_buffer)"]
    StreamBuffer --> PythonBatcher["Batcher (stream_batch_size)"]
    PythonBatcher --> OnEvent["on_event Callback"]
    OnEvent --> ConsoleLogging["Console Logging"]
    OnEvent --> IndicatorStream["akquant.indicator_stream"]
    OnEvent --> TradeStream["akquant.trade_stream"]
    OnEvent --> CustomAlerts["Custom Alerts / Persistence"]

    style EngineStep stroke-width:2px
    style OnEvent stroke-width:2px
```
Sources: [src/pipeline/stages/shared.rs:115-122](), [python/akquant/backtest/__init__.pyi:179-181](), [examples/25_streaming_backtest_demo.py:51-56]()

## Event Types and Stream Schema

All streaming events follow a consistent dictionary-based schema defined by the `BacktestStreamEvent` type [python/akquant/backtest/__init__.pyi:64-71](). 

### Schema Versioning
Streaming envelopes are stamped with `schema_version` (currently `1.7`) defined in `stream_schema.py` [python/akquant/stream_schema.py:1-73](). The version follows `MAJOR.MINOR` semantics:
- **MAJOR** bumps on breaking envelope or payload changes.
- **MINOR** bumps on backward-compatible additions (such as `timestamp_ms` in `1.2`, `confirmed` in `1.3`, `phase` in `1.4`, `series_key` in `1.5`, `group`/`role` and `render_type="candle"` in `1.6`, and `type="drawing"` in `1.7`) [python/akquant/stream_schema.py:13-73]().

### Supported Event Types
1. **`started`**: Emitted once when the simulation initializes.
2. **`progress`**: Emitted periodically based on `stream_progress_interval`, containing completion percentages.
3. **`equity`**: Emitted based on `stream_equity_interval`, carrying portfolio equity updates.
4. **`order`**: Emitted by the order manager when orders are created, updated, or change status (`order_id`, `status`, `symbol`) [src/pipeline/stages/shared.rs:106-125]().
5. **`trade`**: Emitted upon execution fills (`trade_id`, `price`, `quantity`, `side`, `position_effect`) [src/pipeline/stages/shared.rs:127-180](), [python/akquant/trade_stream.py:83-100]().
6. **`indicator_point` / `indicator_snapshot`**: Emitted when indicators or sink points are recorded [python/akquant/live/_stream_sink.py:117-180]().
7. **`indicator_drawing`**: Emitted for strategy drawing objects (`Strategy.draw`) under schema `1.7` [python/akquant/live/_stream_sink.py:160-169](), [python/akquant/stream_schema.py:62-70]().
8. **`finished`**: Emitted upon completion, including summary statistics and `callback_error_count` [examples/25_streaming_backtest_demo.py:70-74]().

Sources: [python/akquant/backtest/__init__.pyi:64-71](), [src/pipeline/stages/shared.rs:106-180](), [python/akquant/stream_schema.py:1-73]()

## Configuration Parameters

Streaming behavior is tuned via parameters in `run_backtest` [python/akquant/backtest/__init__.pyi:112-181]():

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `on_event` | `Callable` | `None` | Callback function receiving `BacktestStreamEvent`. |
| `stream_progress_interval` | `int` | `10` | Frequency of progress events (steps). |
| `stream_equity_interval` | `int` | `10` | Frequency of equity snapshot events. |
| `stream_batch_size` | `int` | `1` | Number of events batched before invoking `on_event`. |
| `stream_max_buffer` | `int` | `1024` | Maximum size of the internal event queue. |
| `stream_error_mode` | `str` | `"fail_fast"` | Error handling mode: `"continue"` or `"fail_fast"`. |

Sources: [python/akquant/backtest/__init__.pyi:179-181](), [examples/25_streaming_backtest_demo.py:64-68]()

## Stream Bridges and Normalization

AKQuant provides normalization modules (`akquant.indicator_stream` [python/akquant/indicator_stream.py:1-166]() and `akquant.trade_stream` [python/akquant/trade_stream.py:1-125]()) that map raw stream events into frontend-friendly message envelopes.

**Code to Entity Mapping: Bridge System**
```mermaid
graph LR
    subgraph "Bridge Modules"
        ISModule["python/akquant/indicator_stream.py"] --> ToIndicator["to_indicator_message()"]
        TSModule["python/akquant/trade_stream.py"] --> ToTrade["to_trade_message()"]
        SchemaModule["python/akquant/stream_schema.py"] --> SchemaVer["STREAM_SCHEMA_VERSION = 1.7"]
    end

    subgraph "Stream Sinks"
        LiveSink["python/akquant/live/_stream_sink.py: StreamingIndicatorSink"] --> EmitCall["_emit()"]
    end

    EmitCall --> EventDict["BacktestStreamEvent"]
    EventDict --> ToIndicator
    EventDict --> ToTrade

    style ToIndicator stroke-width:2px
    style ToTrade stroke-width:2px
```
Sources: [python/akquant/indicator_stream.py:1-139](), [python/akquant/trade_stream.py:52-110](), [python/akquant/stream_schema.py:1-73](), [python/akquant/live/_stream_sink.py:33-70]()

- **Indicator Bridge**: `to_indicator_message` translates `indicator_point` and `indicator_snapshot` events, adding schema versioning, series keys, and millisecond timestamps [python/akquant/indicator_stream.py:88-139]().
- **Trade Bridge**: `to_trade_message` processes `order` and `trade` events into unified marker messages with second-precision `time` fields for chart rendering [python/akquant/trade_stream.py:57-110]().
- **Streaming Indicator Sink**: `StreamingIndicatorSink` enables live sessions to emit points and drawings without unbounded memory accumulation [python/akquant/live/_stream_sink.py:33-170]().

Sources: [python/akquant/indicator_stream.py:88-139](), [python/akquant/trade_stream.py:57-110](), [python/akquant/live/_stream_sink.py:33-170]()

## Implementation Patterns and Error Modes

### Error Modes (`stream_error_mode`)
When exceptions occur inside user-defined `on_event` callbacks, the engine behaves according to `stream_error_mode` [examples/25_streaming_backtest_demo.py:68-92]():
- **`fail_fast`**: Aborts execution immediately and raises the exception [examples/25_streaming_backtest_demo.py:90-95]().
- **`continue`**: Catches the exception, increments `callback_error_count`, and continues execution [examples/25_streaming_backtest_demo.py:68-74]().

### Audit vs. Observability Modes
- **Observability Mode**: Used in lightweight UI dashboards or console printers where dropped or buffered events are acceptable and performance is prioritized.
- **Audit Mode**: Configures smaller buffer sizes (`stream_max_buffer`) and `stream_error_mode="fail_fast"` to guarantee strict event delivery and logging compliance for trade execution auditing.

Sources: [examples/25_streaming_backtest_demo.py:46-96]()

---

# Page: Order Management

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model/order.rs](src/model/order.rs)
- [src/order_manager.rs](src/order_manager.rs)

</details>



This page provides a high-level overview of the order management subsystem in AKQuant, which handles the complete lifecycle of trading orders from strategy submission to matching, state transitions, and trade generation. 

For deep technical details, refer to the child pages:
- **Order Types and Lifecycle**: Document Order data model, order types (`Market`, `Limit`, `Stop`, `StopTrail`, `StopTrailLimit`), status state machine, and `OrderManager` bookkeeping [Order Types and Lifecycle](#5.1).
- **Execution Models**: Explain `FillMode` and `ExecutionMode` options (`NextOpen`, `CurrentClose`, `NextClose`, `NextAverage`, `NextHighLowMid`) and `FillPolicy` configuration implications [Execution Models](#5.2).
- **Trade Execution**: Detail `SimulatedExecutionClient`, matcher, stock/futures execution paths, validation, slippage, volume limits, and `Trade` record generation [Trade Execution](#5.3).

---

## Big Picture: Order Flow Architecture

The order management architecture bridges strategy logic with market execution. When a strategy invokes a trading command (such as `buy()` or `sell()`), an `Order` is generated, validated, and registered into the Rust core via `OrderManager` [src/order_manager.rs:23-46](). The execution engine then processes active orders against incoming market data feeds based on configured fill models.

**Diagram: System Order Flow Architecture**

```mermaid
graph TD
    Strategy["Strategy (Python/Rust)"] -->|"Submits order"| OrderManager["OrderManager (src/order_manager.rs)"]
    OrderManager -->|"Validates parameters & state"| RiskManager["RiskManager (src/risk.rs)"]
    RiskManager -->|"Accepted"| ActiveOrders["Active Orders Queue"]
    ActiveOrders -->|"Matched by Market Data"| ExecClient["SimulatedExecutionClient"]
    ExecClient -->|"Generates fills"| TradeTracker["TradeTracker / Portfolio"]
```

Sources: [src/order_manager.rs:23-46](), [src/model/order.rs:126-208]()

---

## 5.1. Order Types and Lifecycle

AKQuant supports a rich set of order types, ranging from standard market and limit orders to advanced conditional triggers like trailing stops, OCO (One-Cancels-the-Other) groups, and bracket orders. The `OrderManager` tracks active versus historical orders, manages status updates, and handles complex contingent order activations.

For comprehensive documentation on the `Order` data model, available order types, the status state machine, and `OrderManager` bookkeeping, see [Order Types and Lifecycle](#5.1).

Sources: [src/model/order.rs:126-208](), [src/order_manager.rs:20-56]()

---

## 5.2. Execution Models

To accurately simulate backtest realism, AKQuant separates order timing from execution pricing through configurable `FillMode` and `ExecutionMode` enumerations. Policies govern whether orders fill at the next bar's open, current close, or via intra-bar high/low/mid calculations.

For details on execution mode configuration, fill policies, and their impact on simulation timing, see [Execution Models](#5.2).

Sources: [src/model/order.rs:182](), [src/order_manager.rs:1-15]()

---

## 5.3. Trade Execution

The trade execution layer handles simulated and live matching semantics. It performs validation checks, calculates slippage and commissions, enforces volume limits (such as percentage-of-volume caps), and converts fills into `Trade` records processed by the `TradeTracker`.

For full details on the `SimulatedExecutionClient`, stock versus futures execution paths, and trade record generation, see [Trade Execution](#5.3).

Sources: [src/analysis/tracker.rs:22-40](), [src/order_manager.rs:28-31]()

---

# Page: Order Types and Lifecycle

# Order Types and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model/order.rs](src/model/order.rs)
- [src/model/types.rs](src/model/types.rs)
- [src/order_manager.rs](src/order_manager.rs)

</details>



## Purpose and Scope

This document details the Order data model, supported order types, status transitions, and the complete bookkeeping lifecycle managed by `OrderManager` as orders flow through the AKQuant hybrid Rust-Python backtesting and trading engine. It covers order validation rules, complex order routing (OCO and Bracket plans), position effects, and state machines.

For execution timing semantics, see [Execution Models](5.2). For matching logic and trade generation, see [Trade Execution](5.3). For the user-facing trading API, see [Trading API](3.2).

---

## Order Data Structure and Validation

The core representation of a trading instruction is the `Order` struct, defined in `src/model/order.rs` [src/model/order.rs:142-221]() and exposed to Python via PyO3. Input validation is performed during creation by `validate_order_inputs` [src/model/order.rs:34-55](), ensuring positive quantities and valid prices or trail parameters.

### Core Fields and Methods

| Field / Function | Type / Signature | Description |
|------------------|------------------|-------------|
| `id` | `String` | Unique order identifier [src/model/order.rs:165]() |
| `symbol` | `String` | Instrument ticker symbol [src/model/order.rs:167]() |
| `side` | `OrderSide` | Trading direction (`Buy` or `Sell`) [src/model/order.rs:169]() |
| `order_type` | `OrderType` | Classification of order execution logic [src/model/order.rs:171]() |
| `quantity` | `Decimal` | Requested order quantity [src/model/order.rs:172]() |
| `price` | `Option<Decimal>` | Limit price for limit-based orders [src/model/order.rs:173]() |
| `time_in_force` | `TimeInForce` | Validity policy [src/model/order.rs:175]() |
| `trigger_price` | `Option<Decimal>` | Stop trigger price [src/model/order.rs:176]() |
| `status` | `OrderStatus` | Current state in the state machine [src/model/order.rs:204]() |
| `filled_quantity` | `Decimal` | Cumulative executed quantity [src/model/order.rs:205]() |
| `average_filled_price` | `Option<Decimal>` | Volume-weighted average fill price [src/model/order.rs:206]() |
| `position_effect` | `PositionEffect` | Open/Close semantics (`Auto`, `Open`, `Close`, etc.) [src/model/order.rs:202]() |
| `reduce_only` | `bool` | Restricts order to position reduction only [src/model/order.rs:207]() |
| `validate_order_inputs` | `fn(Decimal, Option<Decimal>, ...)` | Validates positive quantities and bounds [src/model/order.rs:34-55]() |

**Sources:** [src/model/order.rs:34-55](), [src/model/order.rs:142-221]()

---

## Order Types and Roles

AKQuant supports both basic and complex conditional order types defined in the `OrderType` enum [src/model/types.rs:146-156](). Complex order components are organized using the `OrderRole` enum [src/model/types.rs:167-176]().

### Supported Order Types

| `OrderType` Variant | Description |
|---------------------|-------------|
| `Market` | Executes immediately at current market conditions [src/model/types.rs:148]() |
| `Limit` | Executes at a specified limit price or better [src/model/types.rs:149]() |
| `StopMarket` | Becomes a market order when the `trigger_price` is reached [src/model/types.rs:150]() |
| `StopLimit` | Becomes a limit order when the `trigger_price` is reached [src/model/types.rs:151]() |
| `OCO` | One-Cancels-the-Other grouping [src/model/types.rs:152]() |
| `Bracket` | Entry order bundled with Take-Profit and Stop-Loss exits [src/model/types.rs:153]() |
| `StopTrail` | Trailing stop order following price movements [src/model/types.rs:154]() |
| `StopTrailLimit` | Trailing stop order converting to a limit order [src/model/types.rs:155]() |

```mermaid
graph TD
    subgraph "Code Entity Space: src/model/types.rs"
        OT_Market["OrderType::Market"]
        OT_Limit["OrderType::Limit"]
        OT_StopMarket["OrderType::StopMarket"]
        OT_StopTrail["OrderType::StopTrail"]
        OR_Role["OrderRole"]
    end

    subgraph "Execution & Role Semantics"
        M_Exec["Executes at execution mode price"]
        L_Exec["Evaluates price limit condition"]
        SM_Exec["Monitors trigger_price threshold"]
        ST_Exec["Tracks trail_offset from reference"]
        Role_Types["Standalone | Entry | StopLoss | TakeProfit"]
    end

    OT_Market --> M_Exec
    OT_Limit --> L_Exec
    OT_StopMarket --> SM_Exec
    OT_StopTrail --> ST_Exec
    OR_Role --> Role_Types
```
*Figure 1: Mapping Order Types and Roles to Code Entities.*

**Sources:** [src/model/types.rs:146-176]()

---

## Order Status State Machine

Orders transition through distinct lifecycle phases governed by the `OrderStatus` enumeration [src/model/types.rs:240-249]().

```mermaid
stateDiagram-v2
    direction TB
    [*] --> New: "Order::new()"
    New --> Submitted: "Submitted to OrderManager"
    New --> Rejected: "validate_order_inputs fails"
    
    Submitted --> PartiallyFilled: "Partial match in matcher"
    PartiallyFilled --> PartiallyFilled: "Subsequent execution"
    PartiallyFilled --> Filled: "Remaining quantity filled"
    Submitted --> Filled: "Full quantity execution"
    
    Submitted --> Cancelled: "OrderManager::cancel_active_order()"
    Submitted --> Rejected: "RiskManager / Broker rejection"
    Submitted --> Expired: "TimeInForce expiry / session close"
    
    Filled --> [*]
    Cancelled --> [*]
    Rejected --> [*]
    Expired --> [*]
```
*Figure 2: Order Status State Machine and Code Transitions.*

### Status Definitions

| `OrderStatus` Variant | Terminal State | Description |
|-----------------------|----------------|-------------|
| `New` | No | Initial state upon creation [src/model/types.rs:242]() |
| `Submitted` | No | Accepted into active order queues [src/model/types.rs:243]() |
| `PartiallyFilled` | No | Partial quantity executed [src/model/types.rs:244]() |
| `Filled` | Yes | 100% of requested quantity executed [src/model/types.rs:245]() |
| `Cancelled` | Yes | Terminated via cancellation request [src/model/types.rs:246]() |
| `Rejected` | Yes | Refused by risk checks or validation [src/model/types.rs:247]() |
| `Expired` | Yes | Reached `TimeInForce` limit or session end [src/model/types.rs:248]() |

**Sources:** [src/model/types.rs:240-249](), [src/order_manager.rs:127-140]()

---

## Time In Force Policies

Validity duration is controlled by the `TimeInForce` enum [src/model/types.rs:261-267]():
- **GTC (Good Till Cancelled):** Remains active until filled or explicitly cancelled [src/model/types.rs:262]().
- **IOC (Immediate Or Cancel):** Executes immediately; unexecuted balance is canceled [src/model/types.rs:263]().
- **FOK (Fill Or Kill):** Requires immediate full execution or full cancellation [src/model/types.rs:264]().
- **Day:** Valid for the duration of the current trading session [src/model/types.rs:265]().

**Sources:** [src/model/types.rs:261-267]()

---

## OrderManager Bookkeeping and Advanced Routing

The `OrderManager` struct in `src/order_manager.rs` manages active orders, historical records, trade trackers, and complex order relationships such as OCO groups and bracket plans [src/order_manager.rs:23-56]().

```mermaid
graph TD
    subgraph "Code Entity Space: src/order_manager.rs"
        OM["OrderManager"]
        Active["active_orders: Vec<Order>"]
        History["orders: Vec<Order>"]
        OCO["oco_groups / oco_order_to_group"]
        Bracket["pending_bracket_plans"]
    end

    subgraph "Bookkeeping Actions"
        RegOCO["register_oco_group()"]
        Cancel["cancel_active_order()"]
        RegBracket["register_bracket_plan()"]
        ConsumeBracket["consume_bracket_activation_on_fill()"]
        ConsumePeer["consume_oco_peer_cancels_on_fill()"]
    end

    OM --> Active
    OM --> History
    OM --> OCO
    OM --> Bracket
    
    Active --> Cancel
    OCO --> RegOCO
    OCO --> ConsumePeer
    Bracket --> RegBracket
    Bracket --> ConsumeBracket
```
*Figure 3: OrderManager Internal State and Bookkeeping Functions.*

### Complex Order Management Methods

- `register_oco_group`: Links two order IDs into an OCO (One-Cancels-the-Other) mapping so that filling one cancels its peer [src/order_manager.rs:84-106]().
- `consume_oco_peer_cancels_on_fill`: Removes the OCO mapping upon fill and returns peer order IDs slated for cancellation [src/order_manager.rs:108-125]().
- `cancel_active_order`: Transitions an active order (`New`, `Submitted`, `PartiallyFilled`) to `Cancelled` and updates timestamps [src/order_manager.rs:127-140]().
- `register_bracket_plan`: Associates an entry order ID with stop-loss and take-profit pricing parameters [src/order_manager.rs:142-168]().
- `consume_bracket_activation_on_fill`: Generates corresponding stop and profit-target child orders when the parent entry order fills [src/order_manager.rs:170-195]().

**Sources:** [src/order_manager.rs:23-195]()

---

# Page: Execution Models

# Execution Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/akquant/backtest/fill_mode.py](python/akquant/backtest/fill_mode.py)
- [src/execution/mod.rs](src/execution/mod.rs)
- [src/execution/simulated.rs](src/execution/simulated.rs)
- [src/execution/validation.rs](src/execution/validation.rs)
- [tests/test_fill_mode.py](tests/test_fill_mode.py)
- [tests/test_stock_tick_validation.py](tests/test_stock_tick_validation.py)

</details>



## Purpose and Scope

This document details the **FillMode** and **ExecutionMode** options (`NextOpen`, `NextClose`, `NextAverage`, `NextHighLowMid`, and `CurrentClose`) that govern when and at what price orders are matched during backtesting in AKQuant. It covers the Python-side named fill mode classes, their translation into engine core parameters (`price_basis`, `bar_offset`, `temporal`), and the implications of `FillPolicy` configurations on simulation realism and look-ahead bias.

For order lifecycle details, see [Order Types and Lifecycle](#5.1). For matching mechanics, slippage, and trade generation, see [Trade Execution](#5.3).

Sources: [python/akquant/backtest/fill_mode.py:1-133](), [tests/test_fill_mode.py:1-88]()

---

## FillMode Classes and Core Translation

AKQuant replaces legacy flat `fill_policy` dictionaries with explicit, immutable named subclasses of `FillMode` defined in `python/akquant/backtest/fill_mode.py`. Each class encapsulates only the valid configuration parameters for that execution style, avoiding illegal or inert combinations.

```mermaid
graph TD
    FM["FillMode<br/>(Base Class)"] --> NO["NextOpen"]
    FM --> NC["NextClose"]
    FM --> NA["NextAverage"]
    FM --> NHLM["NextHighLowMid"]
    FM --> CC["CurrentClose"]

    NO -.->|"_to_core()"| CoreNO["('open', 1, 'same_cycle')"]
    NC -.->|"_to_core()"| CoreNC["('close', 1, 'same_cycle')"]
    NA -.->|"_to_core()"| CoreNA["('ohlc4', 1, 'same_cycle')"]
    NHLM -.->|"_to_core()"| CoreNHL["('hl2', 1, 'same_cycle')"]
    CC -.->|"_to_core()"| CoreCC["('close', 0, temporal)"]
```

Title: "FillMode Subclass Hierarchy and Core Translation"

Sources: [python/akquant/backtest/fill_mode.py:16-94]()

Each concrete `FillMode` implements `_to_core()` to return a triple `(price_basis, bar_offset, temporal)`, which serves as the single source of truth for bridging into the Rust core execution engine:
- `NextOpen()`: Returns `("open", 1, "same_cycle")` [python/akquant/backtest/fill_mode.py:37-42]().
- `NextClose()`: Returns `("close", 1, "same_cycle")` [python/akquant/backtest/fill_mode.py:44-50]().
- `NextAverage()`: Returns `("ohlc4", 1, "same_cycle")` [python/akquant/backtest/fill_mode.py:52-58]().
- `NextHighLowMid()`: Returns `("hl2", 1, "same_cycle")` [python/akquant/backtest/fill_mode.py:60-66]().
- `CurrentClose(timer_fill_timing=...)`: Returns `("close", 0, temporal)` where `temporal` is `"same_cycle"` (if `timer_fill_timing == "immediate"`) or `"next_event"` (if `timer_fill_timing == "deferred"`) [python/akquant/backtest/fill_mode.py:69-94]().

---

## ExecutionMode Options

The execution modes map directly to execution enumerations in the Rust engine via `to_execution_mode()`:

| `FillMode` Subclass | Rust `ExecutionMode` Variant | Price Basis | Bar Offset | Description |
|---------------------|------------------------------|-------------|------------|-------------|
| `NextOpen` | `ExecutionMode::NextOpen` | `open` | `1` | Fills at the open of the next bar (default, avoids look-ahead). |
| `NextClose` | `ExecutionMode::NextClose` | `close` | `1` | Fills at the close of the next bar. |
| `NextAverage` | `ExecutionMode::NextAverage` | `ohlc4` | `1` | Fills at the next bar's `(open + high + low + close) / 4` average. |
| `NextHighLowMid` | `ExecutionMode::NextHighLowMid` | `hl2` | `1` | Fills at the next bar's `(high + low) / 2` mid-price. |
| `CurrentClose` | `ExecutionMode::CurrentClose` | `close` | `0` | Fills at the current bar's close ("Cheat-on-Close"). |

Sources: [python/akquant/backtest/fill_mode.py:96-109](), [tests/test_fill_mode.py:17-30]()

---

## FillPolicy and Timer Execution Timing

For `CurrentClose`, the `timer_fill_timing` parameter dictates how timer-based events resolve:
- `"immediate"`: Timers fire and fill at the current close within the same event cycle (`temporal = "same_cycle"`).
- `"deferred"`: Timers do not execute immediately; filling is deferred to the next bar event (`temporal = "next_event"`).

Reconstruction from checkpoints is handled by `fill_mode_from_core()`, which validates the core triple and rebuilds the corresponding Python `FillMode` instance.

Sources: [python/akquant/backtest/fill_mode.py:69-94](), [python/akquant/backtest/fill_mode.py:111-133]()

---

## Code-to-System Architecture

The following diagram bridges the high-level fill policy concepts to the concrete code entities across the Python API and Rust execution core.

```mermaid
graph TD
    subgraph "PythonSpace"
        FM_PY["FillMode<br/>python/akquant/backtest/fill_mode.py"]
        NO_PY["NextOpen / CurrentClose"]
        RB_PY["run_backtest()<br/>python/akquant/backtest/engine.py"]
    end

    subgraph "RustCoreSpace"
        SEC["SimulatedExecutionClient<br/>src/execution/simulated.rs"]
        EC["ExecutionClient<br/>src/execution/mod.rs"]
        VAL["validate_tick_size()<br/>src/execution/validation.rs"]
    end

    FM_PY -->|"to_execution_mode()"| RB_PY
    NO_PY -->|"_to_core()"| RB_PY
    RB_PY -->|"instantiates"| SEC
    SEC -->|"implements"| EC
    SEC -->|"calls"| VAL
```

Title: "Code Entity Bridge for Execution Models"

Sources: [python/akquant/backtest/fill_mode.py:16-34](), [src/execution/simulated.rs:79-108](), [src/execution/mod.rs:26-93](), [src/execution/validation.rs:78-132]()

---

## Validation and Execution Rules

Before orders are matched under any `FillMode`, the execution client applies validation checks via shared helpers in `src/execution/validation.rs`:
- **Tick Size Alignment**: `validate_tick_size()` ensures that limit prices, trigger prices, and trail offsets are exact multiples of the instrument's `tick_size` [src/execution/validation.rs:78-132](). Misaligned orders are rejected via `reject_order()` [src/execution/validation.rs:55-72]().
- **Floating-Point Tolerance**: `is_multiple()` uses a tolerance threshold of `1e-6` on quotient rounding to prevent false rejections caused by binary float expansions (e.g., `Decimal::from_f64_retain`) [src/execution/validation.rs:13-28]().

Sources: [src/execution/validation.rs:13-132](), [tests/test_stock_tick_validation.py:59-89]()

---

# Page: Trade Execution

# Trade Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/akquant/__init__.py](python/akquant/__init__.py)
- [python/akquant/config.py](python/akquant/config.py)
- [src/execution/common.rs](src/execution/common.rs)
- [src/execution/futures.rs](src/execution/futures.rs)
- [src/execution/matcher.rs](src/execution/matcher.rs)
- [src/execution/mod.rs](src/execution/mod.rs)
- [src/execution/simulated.rs](src/execution/simulated.rs)
- [src/execution/stock.rs](src/execution/stock.rs)
- [src/execution/validation.rs](src/execution/validation.rs)
- [tests/test_live_public_api.py](tests/test_live_public_api.py)
- [tests/test_stock_tick_validation.py](tests/test_stock_tick_validation.py)
- [tests/test_volume_limit.py](tests/test_volume_limit.py)

</details>



This document details the trade execution layer in AKQuant, focusing on the `SimulatedExecutionClient` which manages order matching, slippage application, validation, volume limits, and trade generation during backtesting.

**Scope**: This page covers the internal implementation of the execution client, asset-specific matching logic (such as stock and futures execution paths), validation rules, and the mechanics of trade record creation. For high-level order lifecycle documentation, see [Order Types and Lifecycle](5.1). For execution mode configuration (NextOpen, CurrentClose, etc.), see [Execution Models](5.2).

## SimulatedExecutionClient Architecture

The `SimulatedExecutionClient` is a high-performance, in-memory execution engine designed for backtesting [src/execution/simulated.rs:79-108](). It maintains the state of all active orders (`orders: HashMap<String, Order>`) and dispatches matching logic to specialized matchers based on asset type [src/execution/simulated.rs:81-93]().

Title: Simulated Execution Entity Map
```mermaid
graph TB
    subgraph "SimulatedExecutionClient [src/execution/simulated.rs]"
        ORDERS["orders: HashMap<String, Order><br/>O(1) order lookup"]
        QUEUE["order_queue: Vec<String><br/>FIFO fairness"]
        MATCHERS["matchers: HashMap<AssetType, Box<dyn ExecutionMatcher>>"]
        SLIPPAGE["slippage_model: Box<dyn SlippageModel>"]
    end
    
    subgraph "ExecutionMatchers [src/execution/matcher.rs]"
        STOCK["StockMatcher [src/execution/stock.rs]"]
        FUTURES["FuturesMatcher [src/execution/futures.rs]"]
        PYTHON["PyExecutionMatcher [src/execution/python.rs]"]
    end
    
    subgraph "SlippageModels [src/execution/slippage.rs]"
        ZERO["ZeroSlippage"]
        FIXED["FixedSlippage"]
        PCT["PercentSlippage"]
    end
    
    MATCHERS --> STOCK
    MATCHERS --> FUTURES
    MATCHERS --> PYTHON
    
    SLIPPAGE --> ZERO
    SLIPPAGE --> FIXED
    SLIPPAGE --> PCT
```
Sources: [src/execution/simulated.rs:79-108](), [src/execution/matcher.rs:20-23]()

### Core Components

| Component | Role | File |
|:---|:---|:---|
| `orders` | Stores active `Order` objects indexed by `order_id` for $O(1)$ lookups. | [src/execution/simulated.rs:84-85]() |
| `order_queue` | Maintains submission order (`Vec<String>`) for execution fairness. | [src/execution/simulated.rs:86-87]() |
| `matchers` | Registry of `ExecutionMatcher` implementations mapped to `AssetType`. | [src/execution/simulated.rs:88-89]() |
| `slippage_model` | Dynamically adjusts fill prices based on slippage configurations. | [src/execution/simulated.rs:82]() |

Sources: [src/execution/simulated.rs:79-108]()

## Order Matching Flow and Validation

The execution client processes market events (Bars, Ticks, or Timers) via `on_event` and attempts to match pending orders against the price feed.

Title: Execution Pipeline Flow
```mermaid
sequenceDiagram
    participant Engine as "Engine"
    participant SimExec as "SimulatedExecutionClient [src/execution/simulated.rs]"
    participant Matcher as "CommonMatcher [src/execution/common.rs]"
    participant Slippage as "SlippageModel [src/execution/slippage.rs]"

    Engine->>SimExec: on_event(Event, EngineContext)
    loop For each order_id in order_queue
        SimExec->>Matcher: match_order(order, MatchContext)
        Note right of Matcher: Checks Tick Size, Lot Size, Price/Volume & Stop Triggers
        Matcher->>Slippage: calculate_price(base_price, qty, side)
        Slippage-->>Matcher: fill_price
        Matcher-->>SimExec: Option<Event::ExecutionReport>
    end
    SimExec-->>Engine: Vec<ExecutionReport>
```
Sources: [src/execution/simulated.rs:311-345](), [src/execution/common.rs:127-164]()

### Validation Rules and Rejections
Before matching against price action, orders undergo strict validation checks:
- **Tick Size Validation**: Prices and triggers must align with the instrument's `tick_size` [src/execution/validation.rs:74-132](). The validation function uses a tolerance threshold (`1e-6` on the float division quotient) to safely handle floating-point representation artifacts from Python bindings (`Decimal::from_f64_retain`) [src/execution/validation.rs:13-28]().
- **Lot Size Validation**: Buy orders (for stocks/funds) or orders requiring round lots must have quantities that are multiples of the instrument's `lot_size` [src/execution/common.rs:140-164]().
- **Execution-Time Rejections**: If an order fails margin or validation checks during execution, `execution_time_rejection` converts the order status to `Rejected` (or `Cancelled` if partially filled) [src/execution/simulated.rs:136-146]().

Sources: [src/execution/validation.rs:13-132](), [src/execution/simulated.rs:136-146]()

## Stock and Futures Execution Paths

### StockMatcher
The `StockMatcher` handles equity and fund instruments [src/execution/stock.rs:7-14]().
- **Tick Enforcement**: Enforces `enforce_tick_size` (default `true`), verifying that order limits and triggers align with the stock tick size (e.g., `0.01` for A-shares, `0.001` for funds/convertible bonds) [src/execution/stock.rs:9-27]().
- **Lot Size Checks**: Delegates to `CommonMatcher` with `check_lot_size = true` to guarantee round-lot compliance (e.g., 100 shares for A-share lots) [src/execution/stock.rs:37-41]().

Sources: [src/execution/stock.rs:7-42]()

### FuturesMatcher
The `FuturesMatcher` manages futures contracts with advanced prefix-based routing rules [src/execution/futures.rs:8-12]().
- **Prefix Rules**: Supports prefix-specific validation options via `validation_by_prefix`, allowing different contract families (e.g., `RB`, `IF`) to override tick-size and lot-size enforcement [src/execution/futures.rs:23-56]().
- **Lot Size & Tick Alignment**: Verifies that order quantities are multiples of `lot_size` and prices comply with contract `tick_size` specifications [src/execution/futures.rs:58-82]().

Sources: [src/execution/futures.rs:8-83]()

## Slippage, Volume Limits, and Trade Generation

### Slippage Application
Slippage is resolved during matching via the configured `SlippageModel` or order-level overrides [src/execution/common.rs:47-66]().
1. **ZeroSlippage**: Fills at exact base prices [src/execution/slippage.rs:18]().
2. **FixedSlippage**: Adds or subtracts a fixed absolute delta based on `OrderSide` [src/execution/common.rs:54-57]().
3. **PercentSlippage**: Adjusts base price by a percentage rate [src/execution/common.rs:58-61]().

Sources: [src/execution/common.rs:47-66]()

### Volume Limits
When `volume_limit_pct` is set (e.g., `0.25` for 25% of bar volume), the execution engine caps the maximum fill quantity per bar to prevent backtest strategies from consuming unrealistic liquidity [tests/test_volume_limit.py:81-88](). Capped quantities are automatically rounded down to the nearest round lot [tests/test_volume_limit.py:86-88]().

Sources: [tests/test_volume_limit.py:1-118](), [src/execution/matcher.rs:12]()

### Trade Record Generation
When an order matches, an `ExecutionReport` event is emitted containing a `Trade` record [src/execution/common.rs:163]().

| Trade Field | Source / Logic |
|:---|:---|
| `id` | Generated as a unique UUID [src/execution/common.rs:8](). |
| `price` | Final execution price returned by the slippage model [src/execution/common.rs:62-65](). |
| `quantity` | Executed quantity, bounded by available volume limits or position size [tests/test_volume_limit.py:81-88](). |
| `commission` | Computed subsequently by the `OrderManager` and market fee schedules [src/engine/mod.rs:62-72](). |

Sources: [src/execution/common.rs:1-66](), [tests/test_volume_limit.py:1-118]()

---

# Page: Risk Management

# Risk Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/risk/common.rs](src/risk/common.rs)
- [src/risk/futures.rs](src/risk/futures.rs)
- [src/risk/manager.rs](src/risk/manager.rs)
- [src/risk/mod.rs](src/risk/mod.rs)
- [src/risk/portfolio.rs](src/risk/portfolio.rs)
- [src/risk/rule.rs](src/risk/rule.rs)
- [src/risk/stock.rs](src/risk/stock.rs)

</details>



## Purpose and Scope

This page documents the risk management system in AKQuant, including risk control rules, position limits, margin calculations, and market-specific trading constraints. The risk management system validates orders before execution and tracks portfolio margin requirements to prevent over-leveraging and rule violations.

As a parent page, this section provides a high-level overview of risk control structures and delegates detailed implementation specifics to its child pages. For information about order execution and matching, see [Order Management](#5). For portfolio performance metrics, see [Results Analysis](#4.4).

---

## Overview

AKQuant's risk management system operates as a gatekeeper in the event processing pipeline. All trading orders pass through the `RiskManager` before reaching the execution engine, ensuring compliance with configured risk rules and margin requirements.

### Risk Management Architecture

Diagram: Risk Manager Pipeline Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Strategy["Strategy"] --> Engine["Engine Pipeline"]
    end
    subgraph "CodeEntitySpace"
        Engine --> RiskManager["RiskManager<br/>src/risk/manager.rs"]
        RiskManager --> RestrictedList["RestrictedListRule<br/>src/risk/common.rs:41-63"]
        RiskManager --> MaxSize["MaxOrderSizeRule<br/>src/risk/common.rs:65-89"]
        RiskManager --> MaxPos["MaxPositionSizeRule<br/>src/risk/common.rs:125-160"]
        RiskManager --> CashRule["CashMarginRule<br/>src/risk/common.rs:164-221"]
        RiskManager --> StockRule["StockAvailablePositionRule<br/>src/risk/stock.rs:7-53"]
        RiskManager --> FuturesRule["FuturesMarginRule<br/>src/risk/futures.rs:10-96"]
    end
```

**Sources:** [src/risk/manager.rs:26-96](), [src/risk/common.rs:41-221](), [src/risk/stock.rs:7-53](), [src/risk/futures.rs:10-96]()

The risk manager intercepts orders and performs validation checks including:
- Order size and value limits (`MaxOrderSizeRule`, `MaxOrderValueRule`) [src/risk/common.rs:65-123]()
- Position size and percentage limits (`MaxPositionSizeRule`, `MaxPositionPercentRule`) [src/risk/common.rs:125-160](), [src/risk/portfolio.rs:11-78]()
- Restricted instrument lists (`RestrictedListRule`) [src/risk/common.rs:41-63]()
- Cash and margin sufficiency (`CashMarginRule`) [src/risk/common.rs:164-221]()
- Market-specific rules like T+1 available positions (`StockAvailablePositionRule`) [src/risk/stock.rs:7-53]()
- Account-level limits like Max Drawdown and Daily Loss (`MaxDrawdownRule`, `MaxDailyLossRule`) [src/risk/manager.rs:128-146]()

For details, see [RiskConfig and Risk Rules](#6.1).

---

## RiskConfig and Risk Rules

### RiskConfig Structure

The `RiskConfig` class defines all risk control parameters. It is configured at the strategy level and enforced by the Rust `RiskManager` [src/risk/manager.rs:26-28]().

Diagram: Portfolio and Margin Engine Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RiskParam["Risk Configuration"] --> RuleEval["Rule Evaluation"]
    end
    subgraph "CodeEntitySpace"
        RiskParam --> RiskConfig["RiskConfig<br/>src/risk/config.rs"]
        RuleEval --> Manager["RiskManager<br/>src/risk/manager.rs"]
        Manager --> Rules["RiskRule trait<br/>src/risk/rule.rs:52-74"]
    end
```

**Sources:** [src/risk/manager.rs:26-28](), [src/risk/rule.rs:52-74]()

### Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `active` | `bool` | Enable/disable risk checks globally |
| `safety_margin` | `float` | Multiplier for required margin buffer [src/risk/common.rs:187-199]() |
| `max_order_size` | `float` | Maximum quantity per order [src/risk/common.rs:75]() |
| `max_order_value` | `float` | Maximum notional value per order [src/risk/common.rs:101]() |
| `max_position_size` | `float` | Maximum total units per instrument [src/risk/common.rs:135]() |
| `max_position_pct` | `float` | Max position value as % of total equity [src/risk/portfolio.rs:11-13]() |
| `max_account_drawdown` | `float` | Reject orders if drawdown exceeds threshold [src/risk/manager.rs:128-136]() |
| `max_daily_loss` | `float` | Reject orders if daily loss exceeds limit [src/risk/manager.rs:138-146]() |

**Sources:** [src/risk/manager.rs:103-156](), [src/risk/common.rs:41-221](), [src/risk/portfolio.rs:11-78]()

For details, see [RiskConfig and Risk Rules](#6.1).

---

## Portfolio and Margin Management

### Portfolio Structure and Margin Calculations

The `Portfolio` class tracks cash, positions, and available positions using `rust_decimal::Decimal` to avoid floating-point errors. Required margin is calculated based on the `AssetType` and instrument configuration.

- **Stock/Fund**: Valued at 100% of contract value (`Quantity * Price`) [src/risk/common.rs:223-233]().
- **Futures**: Valued using maintenance ratios and multipliers via `FuturesMarginRule` [src/risk/futures.rs:10-96]().
- **Options**: Evaluated using Greek risk rules and single-leg/ratio margin calculations [src/risk/manager.rs:189-194]().

For details, see [Portfolio, Margin and Settlement](#6.2).

---

## Market Models and Trading Constraints

### T+1 vs T+0 Trading

Trading constraints are enforced based on the instrument type and market model:
- **T+1 (Stocks/Funds)**: Purchases are added to positions immediately but restricted in `available_positions` until settlement. `StockAvailablePositionRule` validates sell orders against available inventory [src/risk/stock.rs:7-53]().
- **T+0 (Futures/Options)**: Assets can be traded within the same session without settlement lockups.

For details, see [Market Models](#6.3).

---

## Child Pages

For more detailed technical documentation, see:
- [RiskConfig and Risk Rules](#6.1) — Detailed parameter definitions and custom rule implementation.
- [Portfolio, Margin and Settlement](#6.2) — Deep dive into the margin calculation engine, equity tracking, and settlement.
- [Market Models](#6.3) — Comparison of market models, broker profiles, and T+1 implementation details.

---

# Page: RiskConfig and Risk Rules

# RiskConfig and Risk Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/akquant/__init__.py](python/akquant/__init__.py)
- [python/akquant/config.py](python/akquant/config.py)
- [src/risk/common.rs](src/risk/common.rs)
- [src/risk/futures.rs](src/risk/futures.rs)
- [src/risk/manager.rs](src/risk/manager.rs)
- [src/risk/mod.rs](src/risk/mod.rs)
- [src/risk/portfolio.rs](src/risk/portfolio.rs)
- [src/risk/rule.rs](src/risk/rule.rs)
- [src/risk/stock.rs](src/risk/stock.rs)
- [tests/test_account_risk_rules.py](tests/test_account_risk_rules.py)
- [tests/test_live_public_api.py](tests/test_live_public_api.py)
- [tests/test_volume_limit.py](tests/test_volume_limit.py)

</details>



## Purpose and Scope

This document describes AKQuant's risk management system, focusing on the `RiskConfig` configuration object and how risk rules are enforced during order processing. The risk management system operates primarily at the Rust engine level, intercepting orders before execution to prevent violations such as oversized positions, excessive leverage, or trading restricted instruments.

The system is designed to be extensible, supporting common rules (size, value), asset-specific rules (stock T+1, futures margin), and dynamic portfolio-level rules (drawdown, daily loss). Risk checks are performed by evaluating a `RiskCheckContext` against a series of `RiskRule` implementations.

Sources: [src/risk/rule.rs:15-27](), [src/risk/common.rs:42-123](), [python/akquant/config.py:31-47]()

---

## RiskConfig Data Structure

The `RiskConfig` class defines the core parameters for risk control. It exists as both a Python dataclass for user configuration and a corresponding Rust structure for high-performance enforcement.

### Configuration Hierarchy

Risk settings are part of the `StrategyConfig`, which is nested within the top-level `BacktestConfig`.

```mermaid
classDiagram
    class BacktestConfig {
        +StrategyConfig strategy_config
    }
    class StrategyConfig {
        +RiskConfig risk
        +float initial_cash
    }
    class RiskConfig {
        +bool active
        +bool check_cash
        +float safety_margin
        +str account_mode
        +float max_order_size
        +float max_order_value
        +float max_position_size
        +float max_position_pct
        +List~str~ restricted_list
        +float max_account_drawdown
        +float max_daily_loss
    }
    
    BacktestConfig *-- StrategyConfig
    StrategyConfig *-- RiskConfig
```

Sources: [python/akquant/config.py:31-47](), [python/akquant/config.py:394-428]()

### Parameter Reference

| Parameter | Type | Default | Description |
|:----------|:-----|:--------|:------------|
| `active` | `bool` | `True` | Master switch for risk management. |
| `check_cash` | `bool` | `True` | Whether to perform cash/margin sufficiency checks. [src/risk/common.rs:182-182]() |
| `safety_margin` | `float` | `0.0` | Buffer used in cash calculations to account for fees/slippage. [src/risk/common.rs:194-195]() |
| `account_mode` | `str` | `"cash"` | Trading mode: `"cash"` or `"margin"`. [python/akquant/config.py:421]() |
| `max_order_size` | `float` | `None` | Maximum quantity allowed per single order. [src/risk/common.rs:75-82]() |
| `max_order_value` | `float` | `None` | Maximum notional value (Qty * Price) per order. [src/risk/common.rs:101-116]() |
| `max_position_size`| `float` | `None` | Maximum absolute quantity held for a single symbol. [src/risk/common.rs:135-153]() |
| `max_position_pct` | `float` | `None` | Max value of a position as a percentage of total equity. [src/risk/portfolio.rs:11-73]() |
| `restricted_list` | `List[str]`| `[]` | Blacklist of symbols prohibited from trading. [src/risk/common.rs:51-57]() |

Sources: [python/akquant/config.py:394-428](), [src/risk/common.rs:42-160]()

---

## Risk Enforcement Architecture

Risk rules are enforced through the `RiskRule` trait defined in `src/risk/rule.rs` [src/risk/rule.rs:53-74](). Every rule receives a `RiskCheckContext` [src/risk/rule.rs:15-28]() containing the current `Portfolio`, `Instrument` definitions, `active_orders`, and `current_prices`.

### Risk Check Flow

```mermaid
graph TD
    Order["Order Object"] --> RM_Check["RiskManager::check"]
    
    subgraph "RiskCheckContext Construction"
        Portfolio["Portfolio (Cash/Pos)"]
        Prices["Current Market Prices"]
        Instr["Instrument Registry"]
    end

    RM_Check --> Rules["Iterate RiskRules"]
    
    subgraph "Rule Implementations"
        Rules --> R1["RestrictedListRule"]
        Rules --> R2["MaxOrderSizeRule"]
        Rules --> R3["MaxPositionSizeRule"]
        Rules --> R4["CashMarginRule"]
        Rules --> R5["AssetSpecificRules"]
    end
    
    R5 --> Result{"All Pass?"}
    Result -- Yes --> Success["Ok(())"]
    Result -- No --> Failure["Err(AkQuantError)"]
```

Sources: [src/risk/rule.rs:15-58](), [src/risk/common.rs:50-58](), [src/risk/common.rs:74-84]()

---

## Key Risk Rules and Logic

### Portfolio-Level Rules

#### 1. Max Position Percentage (`MaxPositionPercentRule`)
Ensures no single position exceeds a specific percentage of total equity [src/risk/portfolio.rs:9-73]().
- **Formula:** `(New_Position_Qty * Price * Multiplier).abs() / Total_Equity <= max_pct` [src/risk/portfolio.rs:55-63]()
- **Logic:** Uses `portfolio.calculate_equity` to get the current liquidation value of the entire account before validating the new order [src/risk/portfolio.rs:21-23]().

Sources: [src/risk/portfolio.rs:20-73]()

#### 2. Max Leverage (`MaxLeverageRule`)
Limits the gross exposure relative to equity [src/risk/portfolio.rs:202-225]().
- **Logic:** Iterates through all existing positions, sums their market values (absolute), adds the prospective order's value, and divides by total equity.

Sources: [src/risk/portfolio.rs:202-225]()

### Asset-Specific Rules

#### Stock Available Position (`StockAvailablePositionRule`)
Enforces T+1 rules or short-selling restrictions [src/risk/stock.rs:7-57]().
- **Logic:** For sell orders, it checks `portfolio.available_positions` (which tracks sellable shares) minus `pending_sell` (quantities in already submitted but unfilled orders) [src/risk/stock.rs:21-44]().
- **Short Selling:** If `enable_short_sell` is false and it's a non-margin account, the rule rejects orders exceeding available shares [src/risk/stock.rs:21-24]().

Sources: [src/risk/stock.rs:16-48]()

#### Futures Margin (`FuturesMarginRule`)
Performs a pre-trade check on maintenance margin ratios [src/risk/futures.rs:10-96]().
- **Logic:** Simulates the portfolio state after the order would fill (`apply_order_to_portfolio`) and calculates `next_metrics.maintenance_ratio` [src/risk/futures.rs:63-82](). If the ratio falls below the `maintenance_margin_ratio` defined in `RiskConfig`, the order is rejected [src/risk/futures.rs:82-88]().

Sources: [src/risk/futures.rs:13-91]()

---

## Python Integration

The Python-side `RiskConfig` is mapped to the Rust engine during initialization via the `apply_risk_config` utility.

### Configuration Mapping

The `apply_risk_config` function synchronizes Python attributes to the Rust `RiskManager` [src/risk/manager.rs:26-35](). It also handles the registration of dynamic rules that require complex objects (like sector maps) [src/risk/manager.rs:103-156]().

### Enforcement Summary Table

| Rule Name | Source File | Logic Description |
|:----------|:------------|:------------------|
| `RestrictedListRule` | `src/risk/common.rs` | Blocks symbols in `config.restricted_list`. [src/risk/common.rs:42-63]() |
| `MaxOrderSizeRule` | `src/risk/common.rs` | `order.quantity <= config.max_order_size`. [src/risk/common.rs:65-89]() |
| `MaxPositionSizeRule` | `src/risk/common.rs` | `projected_pos.abs() <= config.max_position_size`. [src/risk/common.rs:125-160]() |
| `CashMarginRule` | `src/risk/common.rs` | Checks `check_affordability` against `portfolio.cash`. [src/risk/common.rs:163-209]() |
| `StockAvailablePositionRule`| `src/risk/stock.rs` | Enforces `available - pending_sell >= order.quantity`. [src/risk/stock.rs:8-57]() |
| `FuturesMarginRule` | `src/risk/futures.rs` | Validates maintenance margin ratio post-fill. [src/risk/futures.rs:10-96]() |

Sources: [src/risk/common.rs:43-221](), [src/risk/stock.rs:9-53](), [src/risk/futures.rs:11-96]()

---

# Page: Portfolio, Margin and Settlement

# Portfolio, Margin and Settlement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/07_option_test.py](examples/07_option_test.py)
- [examples/47_margin_liquidation_audit_demo.py](examples/47_margin_liquidation_audit_demo.py)
- [examples/49_on_expiry_demo.py](examples/49_on_expiry_demo.py)
- [examples/textbook/ch07_futures.py](examples/textbook/ch07_futures.py)
- [examples/textbook/ch07_futures_functional.py](examples/textbook/ch07_futures_functional.py)
- [examples/textbook/ch08_options_functional.py](examples/textbook/ch08_options_functional.py)
- [examples/textbook/ch09_funds_functional.py](examples/textbook/ch09_funds_functional.py)
- [examples/textbook/ch09_portfolio_functional.py](examples/textbook/ch09_portfolio_functional.py)
- [src/model/instrument.rs](src/model/instrument.rs)
- [src/portfolio.rs](src/portfolio.rs)
- [src/risk/common.rs](src/risk/common.rs)
- [src/risk/futures.rs](src/risk/futures.rs)
- [src/risk/manager.rs](src/risk/manager.rs)
- [src/risk/mod.rs](src/risk/mod.rs)
- [src/risk/portfolio.rs](src/risk/portfolio.rs)
- [src/risk/rule.rs](src/risk/rule.rs)
- [src/risk/stock.rs](src/risk/stock.rs)
- [src/settlement/expiry.rs](src/settlement/expiry.rs)
- [src/settlement/manager.rs](src/settlement/manager.rs)
- [src/settlement/option.rs](src/settlement/option.rs)
- [tests/test_expiry_trade_accounting.py](tests/test_expiry_trade_accounting.py)
- [tests/test_option_expiry_settlement.py](tests/test_option_expiry_settlement.py)

</details>



This page documents the portfolio management, multi-asset margin calculation, equity tracking, forced liquidation auditing, daily settlement, and option/futures expiry handling subsystems in AKQuant.

---

## Overview

The portfolio and settlement subsystem is responsible for maintaining the accurate state of an account throughout backtesting and live trading. It bridges execution results, asset pricing, risk parameters, and regulatory constraints into a unified, high-performance Rust core exposed via PyO3 to Python strategies.

**Key Responsibilities:**
- **Portfolio Bookkeeping**: Tracks cash balances, total positions, and sellable (T+1 aware) positions using thread-safe, zero-copy `Arc<HashMap>` structures [src/portfolio.rs:21-34]().
- **Multi-Asset Margin Calculations**: Computes used and free margin dynamically across stocks, funds, futures, options, crypto, and forex [src/portfolio.rs:44-125]().
- **Daily & Expiry Settlement**: Executes T+1 position unlocking, Day order expiration, and derivative maturity settlements via `SettlementManager` [src/settlement/manager.rs:75-155]().
- **Risk & Forced Liquidation**: Monitors margin ratios and triggers forced liquidations when maintenance margins are breached [src/settlement/manager.rs:116-155]().

Sources: [src/portfolio.rs:21-34](), [src/settlement/manager.rs:75-155]()

---

## Portfolio Data Structure

The `Portfolio` struct maintains account capital and holdings. To ensure high performance and thread safety across the hybrid Rust-Python runtime, positions are wrapped in `Arc<HashMap<String, Decimal>>` [src/portfolio.rs:31-34]().

```mermaid
classDiagram
    class Portfolio {
        +Decimal cash
        +Arc~HashMap~String, Decimal~~ positions
        +Arc~HashMap~String, Decimal~~ available_positions
        +adjust_cash(amount: Decimal)
        +adjust_position(symbol: str, quantity: Decimal)
        +calculate_equity(prices, instruments) Decimal
        +calculate_used_margin(prices, instruments) Decimal
        +get_position(symbol: str) f64
        +get_available_position(symbol: str) f64
    }

    class Instrument {
        +AssetType asset_type
        +multiplier() Decimal
        +margin_ratio() Decimal
    }

    class SettlementManager {
        +process_daily_settlement(portfolio, active_orders, expired_orders_out, ctx) SettlementOutcome
        +settle_expiries(date, portfolio, trade_tracker, instruments, last_prices, market_manager, risk_config, timestamp, bar_index) ExpirySettlement
    }

    Portfolio --> Instrument : "queries metadata for margin"
    SettlementManager --> Portfolio : "updates cash and positions on expiry/day-close"
```
**Diagram: Portfolio and Settlement Code Entity Relations**

The copy-on-write pattern via `Arc::make_mut()` is employed when mutating position maps, avoiding cloning overhead during continuous bar processing [src/portfolio.rs:209]().

Sources: [src/portfolio.rs:21-34](), [src/portfolio.rs:208-212](), [src/settlement/manager.rs:75-189]()

---

## Margin Calculation per Asset Type

AKQuant supports heterogeneous asset classes, each applying distinct margin and leverage rules evaluated by `Portfolio::calculate_used_margin()` [src/portfolio.rs:119-124]():

### 1. Stocks and Funds (Linear Assets)
For spot instruments (stocks, exchange-traded funds), the margin requirement is determined by cash account rules or available positions. In margin accounts, short selling utilizes borrow fees and specialized margin ratios.
- **Formula**: $\text{Margin} = |\text{Quantity}| \times \text{Price}$
- **Rule Enforcement**: Governed by `StockAvailablePositionRule` ensuring T+1 sell restrictions [src/risk/stock.rs:9-57]().

### 2. Futures
Futures contracts incorporate contract multipliers and leverage ratios [src/model/instrument.rs:97-105]().
- **Formula**: $\text{Margin} = |\text{Quantity}| \times \text{Price} \times \text{Multiplier} \times \text{MarginRatio}$
- **Enforcement**: Delegated to `FuturesMarginRule` during order submission checks [src/risk/manager.rs:178-187]().

### 3. Options
Options utilize specialized option margin models (`OptionMarginModel`), such as `ChinaSingleLeg` or `USBrokerSingleLeg` [src/model/types.rs:129-135]().
- **Long Positions**: Require payment of the premium upfront; maintenance margin is zero.
- **Short Positions**: Require collateral calculated from underlying spot prices, strike prices, and volatility parameters [src/portfolio.rs:100-117]().

Sources: [src/portfolio.rs:44-125](), [src/model/instrument.rs:97-124](), [src/model/types.rs:129-135]()

---

## Equity Tracking and Risk Rules

Account equity is computed dynamically by combining available cash with mark-to-market valuations of all open positions:

$$\text{Equity} = \text{Cash} + \sum (\text{PositionQuantity} \times \text{CurrentPrice} \times \text{Multiplier})$$

The `RiskManager` evaluates incoming orders and portfolio state against multiple rules:
- `CashMarginRule`: Verifies account liquidity and buying power [src/risk/common.rs:163-215]()
- `MaxPositionPercentRule`: Limits any single instrument to a specified percentage of total equity [src/risk/portfolio.rs:11-78]()
- `MaxLeverageRule`: Restricts gross exposure relative to equity [src/risk/portfolio.rs:203-217]()

```mermaid
sequenceDiagram
    participant Strategy
    participant RiskManager
    participant Portfolio
    participant CashMarginRule

    Strategy->>RiskManager: check(order, portfolio, instruments, active_orders, prices)
    RiskManager->>Portfolio: calculate_equity(prices, instruments)
    Portfolio-->>RiskManager: equity (Decimal)
    RiskManager->>CashMarginRule: check(order, ctx)
    CashMarginRule->>Portfolio: get_available_cash() / calculate_used_margin()
    alt margin insufficient
        CashMarginRule-->>RiskManager: Err(OrderError)
        RiskManager-->>Strategy: Some(error_message)
    else sufficient
        CashMarginRule-->>RiskManager: Ok
        RiskManager-->>Strategy: None (Passed)
    end
```
**Diagram: Risk Evaluation and Margin Verification Flow**

Sources: [src/risk/common.rs:163-215](), [src/risk/portfolio.rs:11-78](), [src/risk/manager.rs:57-100]()

---

## Forced Liquidation Audit

When accounts operate in margin mode (`RiskConfig::account_mode = "margin"`) with `allow_force_liquidation = true`, the engine monitors the maintenance margin ratio [tests/test_expiry_trade_accounting.py:189-197](). 

If account equity falls below required maintenance margins:
1. The risk engine triggers a forced liquidation audit during session transitions.
2. Positions are systematically liquidated based on priority (highest risk or largest loss first) until the maintenance margin requirement is restored.
3. Liquidation events are recorded as formal trades in the `TradeTracker` audit log with specific tags (`__force_liquidation__`).
4. **Ordering Invariant**: Expiry settlements are always processed *before* forced liquidation checks during daily closing routines. This prevents forced liquidation from selecting positions that are already maturing on that day, which would otherwise create phantom reverse positions [tests/test_expiry_trade_accounting.py:182-188]().

Sources: [src/settlement/manager.rs:116-155](), [tests/test_expiry_trade_accounting.py:182-197]()

---

## Settlement Manager and Expiry Handling

The `SettlementManager` centralizes daily closing routines, order expirations, and derivative maturity handlings [src/settlement/manager.rs:75-82]().

```mermaid
classDiagram
    class SettlementManager {
        -OptionSettlementHandler option_handler
        -ExpirySettlementHandler expiry_handler
        +process_daily_settlement(portfolio, active_orders, expired_orders_out, ctx) SettlementOutcome
        +settle_expiries(date, portfolio, trade_tracker, instruments, last_prices, market_manager, risk_config, timestamp, bar_index) ExpirySettlement
    }

    class SettlementContext {
        +NaiveDate date
        +HashMap instruments
        +HashMap last_prices
        +MarketManager market_manager
        +TradeTracker trade_tracker
        +RiskConfig risk_config
        +HashSet exempt_day_orders
        +i64 accrual_days
    }

    class OptionSettlementHandler {
        +check_with_deferred(date, portfolio, instruments, last_prices) (Vec~SettlementTask~, Vec~String~)
    }

    SettlementManager --> SettlementContext : "consumes during"
    SettlementManager --> OptionSettlementHandler : "delegates option expiry"
```
**Diagram: Settlement Manager Architecture and Dependencies**

### Daily Settlement Routine (`process_daily_settlement`)
1. **T+1 Settlement**: Invokes `MarketManager::on_day_close` to transition positions from total holdings to sellable holdings (`available_positions`), satisfying T+1 stock rules [src/settlement/manager.rs:129-133]().
2. **Order Expiration**: Scans active orders for `TimeInForce::Day` status and expires them at session close, except those in `exempt_day_orders` (next-open orders placed after the last market event of the day) [src/settlement/manager.rs:135-154]().

### Expiry Settlement Routine (`settle_expiries`)
- **Options**: Evaluates expiring options via `OptionSettlementHandler::check_with_deferred` [src/settlement/option.rs:19-91](). It compares settlement prices or underlying asset prices against strike prices to compute intrinsic value payoffs [src/settlement/option.rs:56-74]().
- **Deferred Settlement**: If a maturing option lacks a valid underlying price or settlement price, it is added to the `deferred` list, logged as a warning, and retried on subsequent trading days without zeroing out the position [src/settlement/manager.rs:181-187]().
- **Trade Recording**: Every expiry settlement generates a synthetic closed trade record (`id = "expiry:<symbol>:<date>"`, tag `__expiry__`) injected into `TradeTracker`, ensuring option exercise fees and PnL correctly reflect in `trades_df` and performance metrics [src/settlement/manager.rs:166-177]().

Sources: [src/settlement/manager.rs:22-189](), [src/settlement/option.rs:19-105]()

---

# Page: Market Models

# Market Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/calendar/mod.rs](src/calendar/mod.rs)
- [src/calendar/python.rs](src/calendar/python.rs)
- [src/calendar/resolver.rs](src/calendar/resolver.rs)
- [src/calendar/schedule.rs](src/calendar/schedule.rs)
- [src/calendar/trading_calendar.rs](src/calendar/trading_calendar.rs)
- [src/market/china.rs](src/market/china.rs)
- [src/market/core.rs](src/market/core.rs)
- [src/market/manager.rs](src/market/manager.rs)
- [src/market/mod.rs](src/market/mod.rs)
- [src/market/simple.rs](src/market/simple.rs)
- [tests/test_session_config.py](tests/test_session_config.py)
- [tests/test_session_matching.py](tests/test_session_matching.py)
- [tests/test_session_resolver.py](tests/test_session_resolver.py)

</details>



## Purpose and Scope

This page documents the **Market Model** subsystem in AKQuant, which encapsulates market-specific trading rules and mechanics. Market models define how different asset classes behave in terms of settlement cycles (T+1 for stocks, T+0 for futures/options), available position tracking, trading session schedules (`SessionResolver`, `SessionSchedule`), and commission calculations (`ChinaMarket` vs `SimpleMarket`). This system ensures that backtests and live trading accurately simulate real market constraints such as China A-share T+1 rules, futures T+0 margin requirements, and complex exchange fee structures.

The core logic is managed by `MarketManager` [src/market/manager.rs:32-35](), which delegates specific calculations to implementations of the `MarketModel` trait, while time and session boundaries are resolved via the calendar subsystem [src/calendar/resolver.rs:143-172]().

---

## System Architecture

Market models in AKQuant follow a pluggable architecture where different market implementations (China A-shares, futures, options, funds, and simple 24/7 markets) define their own rules while sharing a common interface.

### Code Entity Map: Market Model Layer

```mermaid
graph TB
    subgraph "Market_Model_Layer"
        MarketModel["Trait: MarketModel<br/>(src/market/core.rs)"]
        ChinaMarket["Struct: ChinaMarket<br/>(src/market/china.rs)"]
        SimpleMarket["Struct: SimpleMarket<br/>(src/market/simple.rs)"]
        
        MarketModel -.->|"implemented_by"| ChinaMarket
        MarketModel -.->|"implemented_by"| SimpleMarket
    end
    
    subgraph "Configuration_Entities"
        MarketConfig["Enum: MarketConfig<br/>(src/market/core.rs)"]
        ChinaMarketConfig["Struct: ChinaMarketConfig<br/>(src/market/china.rs)"]
        SimpleMarketConfig["Struct: SimpleMarketConfig<br/>(src/market/simple.rs)"]
        
        MarketConfig -->|"wraps"| ChinaMarketConfig
        MarketConfig -->|"wraps"| SimpleMarketConfig
    end
    
    subgraph "Management_Entities"
        MarketManager["Struct: MarketManager<br/>(src/market/manager.rs)"]
    end
    
    MarketManager -->|"holds"| MarketModel
    MarketManager -->|"holds"| MarketConfig
    MarketConfig -->|"create_model()"| MarketModel
```

Sources: [src/market/manager.rs:32-35](), [src/market/china.rs:36-38](), [src/market/simple.rs:37-39]()

---

## Trading Session Management and Calendars

AKQuant decouples session schedules and calendar days from asset classes via `SessionResolver`, `SessionSchedule`, and `TradingCalendar` [src/calendar/resolver.rs:143-172](), [src/calendar/schedule.rs:36-41](), [src/calendar/trading_calendar.rs:45-55]().

### Session Schedule and Resolver
The `SessionResolver` struct maps wall-clock timestamps or bar intervals to a specific `(NaiveDate, TradingSession)` tuple [src/calendar/resolver.rs:14-19](), [src/calendar/resolver.rs:143-172](). 
* **`TradingSession` Variants**: Includes `Closed`, `OpeningAuction`, `AuctionHold`, `Continuous`, `Break`, `ClosingAuction`, and `PostClose` [tests/test_session_config.py:27-35]().
* **`SessionSchedule`**: Defines segment windows within a trading day, supporting night sessions anchored to the previous trading day via `Anchor::PrevTradingDay` [src/calendar/schedule.rs:9-15](), [src/calendar/schedule.rs:36-41]().

### Trading Calendar
The `TradingCalendar` enum supports explicit date sets, weekday-only rules (`TradingCalendar::Weekdays`), and 24/7 all-days rules (`TradingCalendar::AllDays`), with automatic override adjustments for exchange holidays [src/calendar/trading_calendar.rs:45-55]().

Sources: [src/calendar/resolver.rs:143-172](), [src/calendar/schedule.rs:36-41](), [src/calendar/trading_calendar.rs:45-55]()

---

## T+1 Model (Stocks and Funds)

The T+1 model enforces rules where purchased securities become available for sale only on the next trading day. This is a standard requirement for China A-shares and certain exchange-traded funds [src/market/stock.rs:71-98](), [src/market/china.rs:186-193]().

### Available Position Tracking
The system tracks `available_positions` separately from total ledger positions to enforce T+1 restrictions [src/market/stock.rs:71-98]().
1. **Purchase (T+0)**: When a `Buy` order is executed, the total position increases immediately, but `available_positions` remains unchanged for sellable-after-days = 1 assets [src/market/china.rs:186-193]().
2. **Sale Check**: When attempting a `Sell` order, the execution engine validates that the requested quantity does not exceed current `available_positions` [src/market/stock.rs:71-98]().
3. **Settlement**: Upon day close (`on_day_close`), today's purchases are unlocked and added into the `available_positions` pool for the next trading day [src/market/simple.rs:107-125]().

### Code Flow: T+1 Position Update

```mermaid
sequenceDiagram
    participant S as Strategy
    participant M as MarketManager
    participant ST as StockModule
    participant P as Portfolio_Positions

    S->>M: execute_order(Buy, Qty)
    M->>ST: update_available_position(days=1)
    Note over ST: sellable_after_days > 0
    ST-->>P: No change to available_positions
    Note over P: Total positions increase
    
    Note over M: On Day Close Settlement
    M->>P: Unlock T+1 positions
    Note over P: available_positions += Qty
```

Sources: [src/market/stock.rs:71-98](), [src/market/fund.rs:51-76](), [src/market/manager.rs:129-142]()

---

## T+0 Model (Futures and Options)

Futures and Options follow T+0 rules, allowing intraday round-trip trading. AKQuant supports complex fee structures and margin requirements for these derivatives [src/market/china.rs:125-174]().

### Futures Configuration and Fees
`ChinaMarketConfig` allows setting global futures configurations or prefix-specific overrides [src/market/china.rs:10-20]().
* **Prefix Matching**: `futures_config_for_symbol` performs longest-prefix matching (e.g., matching `"RB"` for rebar contracts) to locate the correct commission rates [src/market/china.rs:57-72]().
* **Margin Ratio**: Futures utilize a `margin_ratio` multiplier to calculate required margin rather than full notional exposure [src/market/china.rs:37-48]().

### Options Configuration
Options support dedicated option configs and prefix-based fee routing (`options_fee_by_prefix`) [src/market/china.rs:14-18]().
* **Per-Contract Fees**: Commissions and exercise fees are calculated per contract rather than as percentages [src/market/manager.rs:13-28]().
* **Single-Leg Margins**: Supported via models such as `OptionMarginModel::ChinaSingleLeg` [src/market/mod.rs:121]().

Sources: [src/market/china.rs:10-72](), [src/market/china.rs:125-174](), [src/market/manager.rs:13-28]()

---

## Market Model Templates (`ChinaMarket` vs `SimpleMarket`)

AKQuant provides two primary market model implementations:

### 1. ChinaMarket
Enabled via `use_china_market()` [src/market/manager.rs:115-127]().
* **Assets**: Supports Stocks, Futures, Funds, and Options [src/market/china.rs:106-170]().
* **Taxes & Fees**: Incorporates Stamp Tax on sales, Transfer Fees, and explicit commission modes [src/market/china.rs:106-170]().
* **Rules**: Enforces T+1 for stocks and funds by default [src/market/manager.rs:129-142]().

### 2. SimpleMarket
Enabled via `use_simple_market(commission_rate)` [src/market/manager.rs:90-100]().
* **Assets**: Generic assets (crypto, forex, simple instruments).
* **Rules**: 7x24 session handling, T+0 position availability across all instruments [src/market/simple.rs:36-126]().
* **Fees**: Simple flat commission rate or fixed per-unit fee without exchange stamp taxes [src/market/simple.rs:61-77]().

Sources: [src/market/manager.rs:90-127](), [src/market/simple.rs:36-126](), [src/market/china.rs:106-170]()

---

## Commission Calculation Logic

Commissions and taxes are computed dynamically based on the instrument's `AssetType` and market configuration [src/market/china.rs:96-175](), [src/market/simple.rs:47-77]().

| Asset Type | Logic Summary | Source File |
| :--- | :--- | :--- |
| **Stock** | Percent/Fixed commission + Stamp Tax (Sell only) + Transfer Fee + Min Commission | [src/market/china.rs:107-124]() |
| **Futures** | Multiplier-aware commission rate (resolved via prefix matching or global config) | [src/market/china.rs:125-145]() |
| **Fund** | Fund-specific commission rules and transfer fees | [src/market/china.rs:146-163]() |
| **Option** | Fixed fee per contract (with sell-open exemptions if configured) | [src/market/china.rs:164-170]() |
| **Simple** | Flat percentage or per-unit commission with optional simple tax | [src/market/simple.rs:47-77]() |

Sources: [src/market/china.rs:96-175](), [src/market/simple.rs:47-77]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/llm.md](docs/en/advanced/llm.md)
- [docs/zh/advanced/llm.md](docs/zh/advanced/llm.md)

</details>



This page covers advanced features of AKQuant for experienced users implementing sophisticated trading strategies. The topics include machine learning integration with walk-forward validation, systematic parameter optimization, LLM-assisted strategy development with the MCP server, multi-asset portfolio backtesting, warm start capabilities, the high-performance factor expression engine, signal ingestion, and analyzer plugins.

## 7.1 Machine Learning Integration

AKQuant provides a comprehensive machine learning framework designed specifically for quantitative trading, addressing common pitfalls like look-ahead bias and overfitting through structured validation and framework adapters. For details, see [Machine Learning Integration](#7.1).

### Architecture Overview

```mermaid
graph TB
    subgraph "User Strategy Layer"
        Strategy["Strategy"]
        prepare_features["prepare_features()"]
        on_train_signal["on_train_signal()"]
    end
    
    subgraph "Adapter Layer"
        QuantModel["QuantModel"]
        SklearnAdapter["SklearnAdapter"]
        PyTorchAdapter["PyTorchAdapter"]
        
        QuantModel --> SklearnAdapter
        QuantModel --> PyTorchAdapter
    end
    
    subgraph "Validation Layer"
        ValidationConfig["ValidationConfig"]
        set_validation["set_validation()"]
    end
    
    Strategy --> QuantModel
    Strategy --> prepare_features
    Strategy --> on_train_signal
    QuantModel --> ValidationConfig
    ValidationConfig --> set_validation
```

**Diagram: ML Framework Architecture**

Sources: [docs/en/advanced/llm.md:14-80]()

The ML subsystem utilizes a unified `QuantModel` interface to wrap scikit-learn and PyTorch estimators, supporting rolling training thresholds, walk-forward validation, and feature preparation helpers.

Sources: [docs/en/advanced/llm.md:14-80]()

---

## 7.2 Parameter Optimization

AKQuant provides systematic optimization methods: grid search for exhaustive parameter exploration and walk-forward optimization for robust out-of-sample validation. For details, see [Parameter Optimization](#7.2).

### Optimization Pipeline

```mermaid
graph TB
    subgraph "Input Phase"
        param_grid["param_grid"]
        constraint["constraint()"]
        
        param_grid --> combinations["itertools.product"]
        combinations --> constraint
        constraint --> filtered["Filtered Combinations"]
    end
    
    subgraph "Execution Phase (Parallel)"
        filtered --> tasks["run_grid_search"]
        tasks --> pool["multiprocessing.Pool"]
        pool --> worker1["Worker run_backtest"]
    end
    
    subgraph "Post-Processing"
        results["OptimizationData"]
        sort["Sort by metric"]
        output["DataFrame"]
        
        worker1 --> results
        results --> sort
        sort --> output
    end
```

**Diagram: Parameter Optimization Workflow**

Sources: [docs/en/advanced/llm.md:1-50]()

Strategies integrate with optimization routines via Pydantic-based `ParamModel` definitions, enabling parallel execution of backtests across multidimensional parameter spaces.

Sources: [docs/en/advanced/llm.md:1-50]()

---

## 7.3 LLM-Assisted Development and MCP Server

AKQuant supports AI-assisted strategy development via curated prompt templates and the `akquant-mcp` Model Context Protocol server. For details, see [LLM-Assisted Development and MCP Server](#7.3).

The MCP server exposes specialized tools including `search_api`, `check_strategy`, `prepare_data`, `run_backtest`, and `get_run_details`, enabling AI coding assistants to interact directly with the framework runtime, inspect structured errors, and validate strategy code.

Sources: [docs/en/advanced/llm.md:5-12]()

---

## 7.4 Multi-Asset Strategies

AKQuant supports complex portfolios spanning stocks, funds, futures, options, and convertible bonds within a single backtest environment. For details, see [Multi-Asset Strategies](#7.4).

Using `InstrumentConfig` and product-specific presets, strategies can trade across heterogeneous asset classes while respecting unique margin requirements, lot sizes, and contract multipliers.

Sources: [docs/en/advanced/llm.md:50-80]()

---

## 7.5 Warm Start and Checkpointing

Warm start allows resuming a backtest or live session from a saved state without replaying historical data from scratch. For details, see [Warm Start and Checkpointing](#7.5).

The engine state is serialized using MessagePack via `save_checkpoint` and restored via `run_from_checkpoint`. Strategies handle resumption events using the `on_resume` hook and the `is_restored` flag.

Sources: [docs/en/advanced/llm.md:103-106]()

---

## 7.6 Factor Expression Engine

The high-performance factor expression engine leverages Polars and an operator library to process Alpha101-style formulas and data catalogs. For details, see [Factor Expression Engine](#7.6).

`ExpressionParser` translates string-based mathematical expressions into optimized execution graphs supporting time-series and cross-sectional operators.

Sources: [docs/en/advanced/llm.md:85-102]()

---

## 7.7 Signal Ingestion

The `akquant.signal` module enables external signal-driven strategies by ingesting signals from diverse sources like HTTP webhooks, Redis streams, and internal queues. For details, see [Signal Ingestion](#7.7).

External signals are routed through port injection to strategy handlers, allowing decoupled execution systems to trigger trading decisions in real time.

Sources: [docs/en/advanced/llm.md:1-30]()

---

## 7.8 Analyzer Plugins and Extension Points

AKQuant provides extension mechanisms including analyzer plugins, custom `DataFeedAdapter` specs, custom strategy loaders, and logging/audit configuration. For details, see [Analyzer Plugins and Extension Points](#7.8).

These extension points allow developers to inject custom performance metrics, integrate proprietary data feeds, and customize auditing behavior across backtest and live execution pipelines.

Sources: [docs/en/advanced/llm.md:1-50]()

---

**Page Summary**: This page outlined the advanced capabilities of AKQuant, including machine learning integration, parameter optimization, LLM-assisted development via MCP, multi-asset portfolio handling, warm start checkpointing, factor expressions, signal ingestion, and analyzer extension points. For full technical details, follow the links to the respective child pages.

Sources: [docs/en/advanced/llm.md:1-106]()

---

# Page: Machine Learning Integration

# Machine Learning Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/ml.md](docs/en/advanced/ml.md)
- [docs/zh/advanced/ml.md](docs/zh/advanced/ml.md)
- [examples/01_quickstart.py](examples/01_quickstart.py)
- [examples/10_ml_walk_forward.py](examples/10_ml_walk_forward.py)
- [examples/36_trailing_orders.py](examples/36_trailing_orders.py)
- [examples/45_talib_indicator_playbook_demo.py](examples/45_talib_indicator_playbook_demo.py)
- [examples/55_functional_ml_walk_forward.py](examples/55_functional_ml_walk_forward.py)
- [examples/pb_mock.py](examples/pb_mock.py)
- [python/akquant/ml/__init__.py](python/akquant/ml/__init__.py)
- [python/akquant/ml/model.py](python/akquant/ml/model.py)
- [python/akquant/strategy_ml.py](python/akquant/strategy_ml.py)
- [tests/test_ml_rolling_training_threshold.py](tests/test_ml_rolling_training_threshold.py)
- [tests/test_strategy_ml_dual_stream.py](tests/test_strategy_ml_dual_stream.py)

</details>



This page documents AKQuant's machine learning integration system, which enables strategies to use predictive models for signal generation. The framework provides adapters for scikit-learn and PyTorch, automatic walk-forward validation to prevent look-ahead bias, rolling training thresholds, and integration with the event-driven backtesting engine via `prepare_features`.

For basic strategy development without ML, see [Strategy Development](#3). For parameter optimization of traditional strategies, see [Parameter Optimization](#7.2). For LLM-assisted code generation, see [LLM-Assisted Development and MCP Server](#7.3).

## Architecture Overview

The ML integration system separates concerns between model training, feature engineering, and trading execution. The framework manages the rolling window, triggers retraining, and ensures no future data leakage through a compatibility-oriented lifecycle.

```mermaid
graph TB
    subgraph "User Strategy Layer"
        STRATEGY["WalkForwardStrategy<br/>examples/10_ml_walk_forward.py"]
        PREPARE["prepare_features()<br/>User-Implemented"]
        ON_BAR["on_bar()<br/>Inference Logic"]
    end
    
    subgraph "ML Framework Layer"
        QUANT_MODEL["QuantModel ABC<br/>python/akquant/ml/model.py"]
        SKLEARN_ADAPTER["SklearnAdapter<br/>python/akquant/ml/model.py"]
        PYTORCH_ADAPTER["PyTorchAdapter<br/>python/akquant/ml/model.py"]
        VALIDATION_CONFIG["ValidationConfig<br/>Walk-Forward Settings"]
    end
    
    subgraph "ML Lifecycle Management"
        STRATEGY_ML["Lifecycle Helpers<br/>python/akquant/strategy_ml.py"]
        AUTO_CONFIG["auto_configure_model()<br/>Parse duration to bars"]
        TRAIN_TRIGGER["should_trigger_training()<br/>Check rolling_next_train_bar"]
        MODEL_CLONE["_clone_model_for_training()<br/>Deepcopy template"]
    end
    
    subgraph "Core Data"
        GET_HISTORY_DF["get_history_df()<br/>OHLCV Data"]
        STRATEGY_BASE["Strategy Base<br/>python/akquant/strategy.py"]
    end
    
    STRATEGY -- "inherits" --> STRATEGY_BASE
    STRATEGY -- "has a" --> QUANT_MODEL
    QUANT_MODEL -- "implemented by" --> SKLEARN_ADAPTER
    QUANT_MODEL -- "implemented by" --> PYTORCH_ADAPTER
    
    SKLEARN_ADAPTER -- "configures" --> VALIDATION_CONFIG
    STRATEGY_ML -- "reads" --> VALIDATION_CONFIG
    
    AUTO_CONFIG -- "enables" --> STRATEGY_ML
    TRAIN_TRIGGER -- "triggers" --> STRATEGY
    STRATEGY -- "calls" --> PREPARE
    PREPARE -- "returns X, y" --> SKLEARN_ADAPTER
    
    SKLEARN_ADAPTER -- "calls" --> MODEL_CLONE
    
    ON_BAR -- "calls" --> PREPARE
    PREPARE -- "returns X" --> SKLEARN_ADAPTER
    SKLEARN_ADAPTER -- "predict(X)" --> ON_BAR
```

**Diagram: ML Integration Architecture and Entity Mapping**

Sources: [python/akquant/ml/model.py:32-115](), [python/akquant/strategy_ml.py:109-142](), [examples/10_ml_walk_forward.py:12-18]()

## Core Components

### QuantModel Interface

The `QuantModel` abstract base class defines the contract for all ML model adapters. Strategies interact with models through this unified interface regardless of the underlying framework.

**Key attributes:**
- `validation_config`: Configuration for model validation, including train/test windows and rolling steps [python/akquant/ml/model.py:42-42]().

**Key methods:**
- `set_validation(...)`: Configure Walk-forward validation parameters such as `train_window`, `rolling_step`, and `incremental` learning [python/akquant/ml/model.py:44-75]().
- `fit(X, y)`: Abstract method to train the model [python/akquant/ml/model.py:81-90]().
- `predict(X)`: Abstract method to generate predictions [python/akquant/ml/model.py:92-103]().
- `clone()`: Returns a deep-copied instance for new validation windows [python/akquant/ml/model.py:77-80]().

Sources: [python/akquant/ml/model.py:32-115](), [docs/zh/advanced/ml.md:14-22]()

### Model Adapters

#### SklearnAdapter

Wraps scikit-learn style estimators (e.g., `LogisticRegression`, `XGBClassifier`). It handles binary classification by automatically returning the probability of Class 1 if `predict_proba` is available [python/akquant/ml/model.py:157-164]().

```python
from akquant.ml import SklearnAdapter
from sklearn.linear_model import LogisticRegression

# Initialize adapter with an estimator
self.model = SklearnAdapter(LogisticRegression())
```

Sources: [python/akquant/ml/model.py:116-180](), [examples/10_ml_walk_forward.py:24-24]()

#### PyTorchAdapter

Adapts PyTorch `nn.Module` networks. It manages the training loop, epochs, and device placement (`cpu` or `cuda`) [python/akquant/ml/model.py:181-217](). It supports incremental training or retraining from an `initial_state` [python/akquant/ml/model.py:218-219]().

Sources: [python/akquant/ml/model.py:181-219](), [docs/zh/advanced/ml.md:19-19]()

## Walk-Forward Validation & Rolling Training Thresholds

AKQuant implements a rolling training lifecycle where models are retrained periodically on historical windows and applied to subsequent out-of-sample data.

### Rolling Training Threshold Semantics

To prevent skipped bar events (such as per-symbol warm-up filters or intermittent tick/bar dispatches) from permanently dropping or desyncing training schedules, `should_trigger_training` uses a robust threshold comparison rather than a fragile modulo arithmetic approach [python/akquant/strategy_ml.py:144-170](). 

- **Without `validation_config`**: Compares `_bar_count - last_train_bar >= _rolling_step` [python/akquant/strategy_ml.py:149-161](). If a bar event is skipped, the trigger simply defers to the next available bar rather than missing it due to a missed modulo alignment.
- **With `validation_config`**: Compares `_bar_count >= max(next_train_bar, rolling_train_window)` [python/akquant/strategy_ml.py:163-170]().

### Model Lifecycle and Activation

The system uses a "Delayed Activation" pattern to prevent look-ahead bias:
1. **Training Trigger**: When `should_trigger_training` returns true (based on `rolling_step`) [python/akquant/strategy_ml.py:144-159]().
2. **Cloning**: A new model instance is cloned from the template [python/akquant/strategy_ml.py:58-72]().
3. **Pending State**: The trained model is stored as `_ml_pending_model` [python/akquant/strategy_ml.py:80-80]().
4. **Activation**: The model becomes active (`self.model`) only at the start of the next bar via `activate_pending_model` [python/akquant/strategy_ml.py:75-107]().

```mermaid
sequenceDiagram
    participant S as Strategy (Python)
    participant ML as strategy_ml.py
    participant M as QuantModel
    
    Note over S,M: Bar N processing
    S->>ML: should_trigger_training()
    ML-->>S: True
    S->>ML: begin_training_cycle()
    ML->>M: clone()
    S->>S: prepare_features(mode='training')
    S->>M: fit(X, y)
    S->>ML: consume_training_trigger()
    Note right of ML: Sets _ml_pending_activation_bar = N + 1
    
    Note over S,M: Bar N + 1 processing
    S->>ML: activate_pending_model()
    ML->>S: self.model = _ml_pending_model
    S->>M: predict(X_curr)
```

**Diagram: ML Training and Activation Sequence**

Sources: [python/akquant/strategy_ml.py:75-107](), [python/akquant/strategy_ml.py:144-160](), [docs/en/advanced/ml.md:49-58]()

### Configuration

The `set_validation` method defines the rolling behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `train_window` | `str \| int` | Duration (e.g., '1y', '50d') or bar count for training data [python/akquant/ml/model.py:58-58](). |
| `test_window` | `str \| int` | Out-of-sample horizon for the fitted model [python/akquant/ml/model.py:59-59](). |
| `rolling_step` | `str \| int` | Retraining frequency [python/akquant/ml/model.py:60-60](). |
| `incremental` | `bool` | Whether to use `partial_fit` (if supported) [python/akquant/ml/model.py:63-64](). |

Sources: [python/akquant/ml/model.py:44-75](), [python/akquant/strategy_ml.py:23-41]()

## Feature Engineering (`prepare_features`)

### prepare_features Method

Strategies must implement `prepare_features` to generate input tensors or dataframes. This method is shared by both the training cycle and real-time inference.

**Implementation Pattern:** [examples/10_ml_walk_forward.py:50-82]()
1. **Feature Calculation**: Compute technical indicators or returns from the provided DataFrame.
2. **Label Generation**: In `training` mode, construct labels (typically using `.shift(-1)` for future returns).
3. **Data Cleaning**: Remove `NaN` values resulting from shifts or rolling windows without blanket zero-filling that could pollute training logic.

```python
def prepare_features(self, df: pd.DataFrame, mode: str = "training"):
    X = pd.DataFrame()
    X["ret1"] = df["close"].pct_change()
    
    if mode == "inference":
        return X.iloc[-1:], None # Return latest feature row
        
    # Training: predict if next bar return is positive
    future_ret = df["close"].pct_change().shift(-1)
    y = (future_ret > 0).astype(int)
    return X.dropna(), y.dropna()
```

Sources: [examples/10_ml_walk_forward.py:50-82](), [docs/zh/advanced/ml.md:110-144]()

## Usage and Best Practices

### Preventing Look-Ahead Bias & Data Leakage
*   **Pipeline Usage**: Encapsulate `StandardScaler` and models in a `sklearn.pipeline.Pipeline`. This ensures that scaling parameters (mean, std) are calculated only on the training window and not leaked from the test set [docs/en/advanced/ml.md:39-48]().
*   **Explicit State Checks**: Use `self.is_model_ready()` and `self.current_validation_window()` in `on_bar` to ensure a model has been successfully trained and activated before attempting prediction [examples/10_ml_walk_forward.py:93-112]().

### History Depth
The strategy must call `self.set_history_depth()` to ensure the engine maintains enough historical bars for both feature engineering and the `train_window` [examples/10_ml_walk_forward.py:38-38]().

Sources: [docs/en/advanced/ml.md:31-48](), [examples/10_ml_walk_forward.py:37-41](), [examples/pb_mock.py:37-38]()

## API Reference

### ValidationConfig
Dataclass for model validation configuration [python/akquant/ml/model.py:17-30]().

| Field | Default |
|-------|---------|
| `method` | `"walk_forward"` |
| `train_window` | `"1y"` |
| `rolling_step` | `"3m"` |
| `incremental` | `False` |

### SklearnAdapter
- `fit(X, y)`: Trains the estimator. Supports `partial_fit` if `incremental` is True [python/akquant/ml/model.py:130-153]().
- `predict(X)`: Returns probabilities for classification or values for regression [python/akquant/ml/model.py:154-166]().

### Strategy ML Helpers
- `auto_configure_model(strategy)`: Automatically parses duration strings and configures the engine's rolling window parameters [python/akquant/strategy_ml.py:109-142]().
- `should_trigger_training(strategy)`: Evaluates threshold conditions to determine if training should be invoked [python/akquant/strategy_ml.py:144-170]().
- `consume_training_trigger(strategy)`: Consumes the training trigger and advances window tracking [python/akquant/strategy_ml.py:172-190]().

Sources: [python/akquant/ml/model.py:17-180](), [python/akquant/strategy_ml.py:1-190]()

---

# Page: Parameter Optimization

# Parameter Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/optimization.md](docs/en/guide/optimization.md)
- [docs/zh/guide/optimization.md](docs/zh/guide/optimization.md)
- [docs/zh/start/first_strategy.md](docs/zh/start/first_strategy.md)
- [python/akquant/optimize.py](python/akquant/optimize.py)
- [python/akquant/params.py](python/akquant/params.py)
- [tests/test_backtest_params.py](tests/test_backtest_params.py)
- [tests/test_grid_search_all_failed.py](tests/test_grid_search_all_failed.py)
- [tests/test_optimize_functional_params.py](tests/test_optimize_functional_params.py)
- [tests/test_optimize_params.py](tests/test_optimize_params.py)
- [tests/test_params.py](tests/test_params.py)
- [tests/test_strategy_params.py](tests/test_strategy_params.py)

</details>



Parameter optimization in AKQuant enables systematic exploration of strategy parameter spaces to identify configurations that maximize performance metrics. The framework provides two primary methods:

1.  **Grid Search**: Exhaustive search over datasets to find optimal parameters (`run_grid_search`).
2.  **Walk-Forward Optimization**: A rolling window approach that simulates realistic out-of-sample performance by separating training and testing phases (`run_walk_forward`).

The optimization module ([python/akquant/optimize.py:1-736]()) supports parallel execution, multi-objective sorting, parameter constraints, result filtering, resumable execution via database persistence, and robust failure handling (`raise_on_all_failed`).

---

## Core Functions

### run_grid_search

The `run_grid_search` function performs exhaustive parameter search over a grid of combinations. It utilizes a process pool for parallel execution across CPU cores.

**Key Parameters:**
- `strategy`: Strategy class to optimize.
- `param_grid`: Dictionary mapping parameter names to candidate value lists (e.g., `{"ma_period": [10, 20, 30]}`).
- `data`: Backtest data (DataFrame or `Dict[str, pd.DataFrame]`).
- `max_workers`: Number of parallel processes (defaults to CPU count).
- `sort_by`: Metric(s) for ranking results (string or list, e.g., `"sharpe_ratio"`).
- `ascending`: Sort direction (boolean or list matching `sort_by`).
- `result_filter`: Callable to filter results based on metrics.
- `constraint`: Callable to filter parameter combinations **before** execution.
- `db_path`: SQLite database path for resumable optimization.
- `forward_worker_logs`: Whether to forward worker `self.log()` to the main process.
- `strict_strategy_params`: Enforces strict validation between `param_grid` and strategy inline parameter fields (defaults to `True`).
- `raise_on_all_failed`: When all parameter combinations fail, raises a `RuntimeError` with a detailed error summary instead of returning a fallback table filled with `-999` values.

Sources: [python/akquant/optimize.py:246-498](), [docs/zh/guide/optimization.md:135-151]()

### run_walk_forward

The `run_walk_forward` function performs rolling window optimization to evaluate strategy robustness and reduce over-fitting risk.

**Key Parameters:**
- `train_period`: Number of bars for the training (In-Sample) window.
- `test_period`: Number of bars for the testing (Out-of-Sample) window.
- `metric`: Optimization metric(s) for selecting the best parameters in the training phase.
- `compounding`: Whether to use compound returns (`True`) or additive PnL (`False`) when stitching windows.
- `warmup_calc`: Optional callable to dynamically calculate `warmup_period` based on parameters.

**Return Value:**
- A `pd.DataFrame` with concatenated equity curves across all walk-forward windows, including metadata about selected parameters (`train_start`, `train_end`) for each window.

Sources: [python/akquant/optimize.py:501-736](), [docs/zh/guide/optimization.md:272-286](), [examples/12_wfo_integrated.py:106-119]()

---

## Optimization Workflow

The following diagram illustrates the data flow from strategy definition to final result generation, highlighting parallel execution and persistence layers.

Title: "Parameter Optimization Data Flow"
```mermaid
graph TB
    User["User/Strategy Developer"]
    Strategy["Strategy Class (Strategy)"]
    ParamGrid["param_grid (Dict)"]
    
    subgraph "Optimization Entry"
        GridSearch["run_grid_search"]
        WalkForward["run_walk_forward"]
    end
    
    subgraph "Task Generation"
        Combos["itertools.product<br/>Generate Combinations"]
        Constraint["constraint(params)<br/>Filter Invalid"]
        DBCheck["DB Resume Check<br/>Skip Completed"]
    end
    
    subgraph "Parallel Execution Pool"
        Pool["multiprocessing.Pool"]
        Worker["_run_single_backtest"]
        ThreadSafe["_run_backtest_safe<br/>(Thread + Timeout)"]
        BT["run_backtest"]
    end
    
    subgraph "Result Management"
        Filter["result_filter(metrics)"]
        Sort["Multi-Objective Sort<br/>(sort_by)"]
        FinalDF["pandas.DataFrame"]
    end
    
    User --> Strategy
    User --> ParamGrid
    Strategy --> GridSearch
    ParamGrid --> GridSearch
    
    GridSearch --> Combos
    Combos --> Constraint
    Constraint --> DBCheck
    
    DBCheck --> Pool
    Pool --> Worker
    Worker --> ThreadSafe
    ThreadSafe --> BT
    
    BT --> Worker
    Worker --> Filter
    Filter --> Sort
    Sort --> FinalDF
    FinalDF --> User
```
Sources: [python/akquant/optimize.py:23-165](), [python/akquant/optimize.py:246-498]()

---

## ParamModel Schema Integration

AKQuant uses inline parameter fields (e.g., `IntParam`, `FloatParam`) within the `Strategy` class. This serves as a **single source of truth** for runtime access, validation, and optimization grid definitions.

Title: "ParamModel Schema Integration Bridge"
```mermaid
graph LR
    subgraph "Natural Language Space"
        Def["Define Parameters"]
        Val["Validate Input"]
        Opt["Search Grid"]
    end

    subgraph "Code Entity Space"
        IP["IntParam / FloatParam<br/>(akquant.params)"]
        PM["ParamModel<br/>(pydantic.BaseModel)"]
        VSP["validate_strategy_params"]
        RGS["run_grid_search"]
    end

    Def -.-> IP
    IP --- PM
    Val -.-> VSP
    Opt -.-> RGS
    VSP --- RGS
```

**Implementation Pattern:**
1. Declare parameters as class attributes using `IntParam`, `FloatParam`, etc. [examples/12_wfo_integrated.py:19-20]().
2. Access values within the strategy via `self.params.<name>` [examples/12_wfo_integrated.py:33]().
3. Use `run_grid_search` with a `param_grid` whose keys match these attribute names [examples/textbook/ch11_optimization.py:85]().

Sources: [docs/zh/guide/optimization.md:53-90](), [python/akquant/params_adapter.py:36](), [tests/test_strategy_params.py:9-13]()

---

## Filtering and Constraints

### Parameter Constraints
The `constraint` function filters parameter combinations **before** execution. This is useful for preventing invalid combinations like `short_window >= long_window`.
- **Call site**: [python/akquant/optimize.py:293-301]()
- **Example**: [examples/12_wfo_integrated.py:62-64]()

### Result Filtering
The `result_filter` function filters results **after** execution based on calculated performance metrics. This allows excluding "lucky" combinations that don't meet minimum stability requirements (e.g., too few trades).
- **Call site**: [python/akquant/optimize.py:455-463]()
- **Example**: [docs/zh/guide/optimization.md:115-128]()

Sources: [python/akquant/optimize.py:293-301](), [python/akquant/optimize.py:455-463]()

---

## Parallel Execution and Resource Control

### Process Pool Architecture
AKQuant uses `multiprocessing.Pool` for parallelism.
- **Worker Recycling**: `max_tasks_per_child` (defaulting to 1 if `timeout` is set) forces process restart after tasks, preventing memory leaks and cleaning up residual resources [python/akquant/optimize.py:426-428]().
- **Timeout Handling**: Each task is wrapped in `_run_backtest_safe`, which runs in a `threading.Thread` with a `join(timeout)` call to prevent infinite loops in specific parameter sets [python/akquant/optimize.py:115-124]().
- **Windows Compatibility**: On Windows, `spawn` is used; strategies must be defined in importable modules, and entry points must be guarded by `if __name__ == "__main__":` [docs/zh/guide/optimization.md:165-172]().

### Parallel Logging
If `forward_worker_logs=True`, worker `self.log()` calls are captured via a `QueueHandler` and transmitted to a `QueueListener` in the main process for centralized logging [python/akquant/optimize.py:168-178]().

Sources: [python/akquant/optimize.py:106-135](), [python/akquant/optimize.py:168-178](), [python/akquant/optimize.py:426-428](), [docs/zh/guide/optimization.md:152-163]()

---

## Persistence and Resumable Execution

If `db_path` is provided, AKQuant uses an SQLite database to store results incrementally, allowing optimization to resume after interruption.

| Component | Logic | Code Reference |
| :--- | :--- | :--- |
| **Schema** | Table `optimization_results` with `params_json UNIQUE` | [python/akquant/optimize.py:312-325]() |
| **Resume** | Query existing `params_json` and filter the `tasks` list | [python/akquant/optimize.py:328-382]() |
| **Save** | `JSONEncoder` handles NumPy/Pandas types for serialization | [python/akquant/optimize.py:180-208]() |

Sources: [python/akquant/optimize.py:180-208](), [python/akquant/optimize.py:312-382]()

---

## Walk-Forward Stitching Logic

`run_walk_forward` combines multiple out-of-sample (OOS) segments into a continuous result.

1.  **Timezone Alignment**: The engine ensures the `equity_curve` index and `oos_start_time` share the same timezone status before filtering data for the next window [python/akquant/optimize.py:659-685]().
2.  **Stitching**:
    - **Compound**: Multiplies current capital by the cumulative product of OOS returns. This reflects the growth of a single account across parameter changes [python/akquant/optimize.py:688-711]().
    - **Additive**: Adds the nominal PnL (profit/loss) of the OOS segment to the current capital [python/akquant/optimize.py:713-721]().

Sources: [python/akquant/optimize.py:659-721](), [examples/12_wfo_integrated.py:116]()

---

# Page: LLM-Assisted Development and MCP Server

# LLM-Assisted Development and MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/advanced/llm.md](docs/en/advanced/llm.md)
- [docs/en/guide/mcp.md](docs/en/guide/mcp.md)
- [docs/llms.txt](docs/llms.txt)
- [docs/zh/advanced/llm.md](docs/zh/advanced/llm.md)
- [docs/zh/guide/mcp.md](docs/zh/guide/mcp.md)
- [python/akquant/mcp/__main__.py](python/akquant/mcp/__main__.py)
- [python/akquant/mcp/guides/indicators.md](python/akquant/mcp/guides/indicators.md)
- [python/akquant/mcp/guides/strategy-skeleton.md](python/akquant/mcp/guides/strategy-skeleton.md)
- [python/akquant/mcp/server.py](python/akquant/mcp/server.py)
- [python/akquant/mcp/service/check.py](python/akquant/mcp/service/check.py)
- [python/akquant/mcp/service/errors.py](python/akquant/mcp/service/errors.py)
- [tests/mcp_server/test_mcp_check.py](tests/mcp_server/test_mcp_check.py)
- [tests/mcp_server/test_mcp_errors.py](tests/mcp_server/test_mcp_errors.py)
- [tests/mcp_server/test_mcp_runs.py](tests/mcp_server/test_mcp_runs.py)
- [tests/mcp_server/test_mcp_server.py](tests/mcp_server/test_mcp_server.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide to AI-assisted strategy development in AKQuant. It covers two complementary paradigms: the native **`akquant-mcp` Model Context Protocol (MCP) server**—which enables AI assistants to directly interact with your codebase, inspect APIs, statically check strategies, prepare data, execute backtests in isolated subprocesses, and parse structured errors—and **prompt engineering templates** for conversational interfaces where MCP is unavailable.

For implementing strategies generated by LLMs, refer to [Strategy Development](#3). For parameter optimization of AI-developed strategies, see [Parameter Optimization](#7.2).

**Sources:** [README.md:35-37](), [docs/zh/advanced/llm.md:1-8](), [docs/en/advanced/mcp.md:1-4]()

---

## The `akquant-mcp` Server Architecture

AKQuant ships a local Model Context Protocol server registered in the official MCP registry as `io.github.akfamily/akquant` [README.md:23-35](). The server operates over `stdio`, allowing assistants such as WorkBuddy, Cursor, Codex, Claude Code, and DeepSeek Harness to invoke domain-specific tools without manual server management.

```mermaid
graph TB
    subgraph "AI Client Space"
        CLIENT["AI Assistant<br/>(WorkBuddy, Cursor, Claude Code, dsh)"]
    end
    
    subgraph "MCP Transport & Server"
        STDIO["Stdio Transport"]
        SRV["MCPServer instance<br/>python/akquant/mcp/server.py:39-154"]
    end
    
    subgraph "Service Layer Tools"
        T1["search_api / get_api<br/>python/akquant/mcp/service/api_index.py"]
        T2["get_guide<br/>python/akquant/mcp/service/guides.py"]
        T3["check_strategy<br/>python/akquant/mcp/service/check.py"]
        T4["prepare_data<br/>python/akquant/mcp/service/data.py"]
        T5["run_backtest<br/>python/akquant/mcp/service/runs.py"]
        T6["get_run_details<br/>python/akquant/mcp/service/runs.py"]
    end
    
    subgraph "Execution & Storage"
        SUBPROC["Subprocess Worker<br/>python/akquant/mcp/worker.py"]
        RUNS["Run Artifacts Storage<br/>cfg.runs_dir"]
    end
    
    CLIENT --> STDIO
    STDIO --> SRV
    SRV --> T1
    SRV --> T2
    SRV --> T3
    SRV --> T4
    SRV --> T5
    SRV --> T6
    
    T5 --> SUBPROC
    SUBPROC --> RUNS
    T6 --> RUNS
```

**Diagram: MCP Server Architecture and Tool Routing**

The server acts as a thin wrapper (`python/akquant/mcp/server.py`) that translates MCP tool calls into business logic within the `akquant.mcp.service` package, shielding the MCP SDK from core execution details.

**Sources:** [README.md:35](), [python/akquant/mcp/server.py:1-154](), [docs/llms.txt:23-40]()

---

## MCP Toolsuite & Implementation Details

The `akquant-mcp` server exposes seven core tools and a dynamic resource provider to streamline the AI development loop.

### Tool Summary Table

| Tool Name | Purpose | Key Parameters | Return Format |
|:----------|:--------|:---------------|:--------------|
| `search_api` | Search AKQuant public APIs | `query`, `limit` | Dict with matching signatures and docstrings [python/akquant/mcp/server.py:51-58]() |
| `get_api` | Retrieve full signature & docstring | `name` | Dict with detailed API doc [python/akquant/mcp/server.py:61-68]() |
| `get_guide` | Read strategy development guides | `topic` | Dict with Markdown content or topic list [python/akquant/mcp/server.py:70-76]() |
| `check_strategy` | Static AST validation | `path`, `strategy_attr` | Diagnostics dict (`ok`, `classes`, `diagnostics`) [python/akquant/mcp/server.py:79-89]() |
| `prepare_data` | Load & cache backtest data | `spec` (file/akshare/synthetic) | `dataset_id` and data summary [python/akquant/mcp/server.py:92-102]() |
| `run_backtest` | Execute backtest in subprocess | `path`, `dataset_id`, `config`, `strategy_params`, `timeout_s` | Status, metrics summary, first trades [python/akquant/mcp/server.py:105-134]() |
| `get_run_details` | Inspect execution artifacts | `run_id`, `section`, `offset`, `limit` | Paginated rows (`trades`, `orders`, `equity`, `logs`) [python/akquant/mcp/server.py:137-144]() |

### Resource Endpoint
- **`akquant://guide/{topic}`**: Exposes Markdown guides (e.g., `strategy-skeleton`, `indicators`) directly as MCP resources with `mime_type="text/markdown"` [python/akquant/mcp/server.py:146-153]().

**Sources:** [python/akquant/mcp/server.py:39-154](), [docs/llms.txt:83-96]()

---

## Static Analysis (`check_strategy`) & Diagnostics

The `check_strategy` tool (`python/akquant/mcp/service/check.py`) performs fast, static Abstract Syntax Tree (AST) analysis without importing or executing user code [python/akquant/mcp/service/check.py:1-9]().

```mermaid
graph TD
    FILE["Strategy Source File (.py)"] --> AST["AST Parser"]
    AST --> CHECK_CLASS["Validate Class Inheritance<br/>(Must subclass Strategy)"]
    AST --> CHECK_INIT["Inspect __init__ & on_start<br/>(Check self.I placement)"]
    AST --> CHECK_METHODS["Validate self.* Method Calls<br/>against akquant.Strategy base"]
    
    CHECK_CLASS --> DIAG["Diagnostics Generator"]
    CHECK_INIT --> DIAG
    CHECK_METHODS --> DIAG
    
    DIAG --> OUT["Structured Output<br/>ok, selected, classes, diagnostics"]
```

**Diagram: Static Analysis Pipeline in `check_strategy`**

### Diagnostic Codes & Rules
1. **`syntax-error`**: Raised when the file contains syntax violations or non-UTF-8 encodings [tests/mcp_server/test_mcp_check.py:49-56, 171-178]().
2. **`no-strategy`**: Triggered when no `Strategy` subclass is found in the module [tests/mcp_server/test_mcp_check.py:58-66]().
3. **`ambiguous-strategy`**: Triggered when multiple `Strategy` subclasses exist without `strategy_attr` specified [tests/mcp_server/test_mcp_check.py:68-84]().
4. **`i-call-outside-init`**: Warning issued when `self.I(...)` is invoked outside `on_start` or `__init__` [tests/mcp_server/test_mcp_check.py:104-119]().
5. **`unknown-self-method`**: Warning issued when calling `self.foo(...)` where `foo` is neither defined in the class nor part of `akquant.Strategy` [python/akquant/mcp/service/check.py:140-153]().
6. **`unknown-kwarg`**: Error issued when calling base strategy methods with invalid keyword arguments [python/akquant/mcp/service/check.py:161-173]().

**Sources:** [python/akquant/mcp/service/check.py:1-207](), [tests/mcp_server/test_mcp_check.py:1-207]()

---

## Subprocess Execution & Structured Error Mapping (`run_backtest`)

When an AI assistant executes a strategy via `run_backtest`, AKQuant spawns an isolated Python subprocess (`python/akquant/mcp/worker.py`) to prevent side effects or memory corruption from crashing the MCP server.

```mermaid
graph LR
    CALL["run_backtest() tool"] --> SUB["Spawn Subprocess Worker"]
    SUB --> PHASE_CHECK{Execution Phase}
    
    PHASE_CHECK -->|Load Module| LOAD["Phase: load<br/>_load_python_plain"]
    PHASE_CHECK -->|Instantiation| INIT["Phase: init<br/>_build_strategy_instance"]
    PHASE_CHECK -->|Callback Execution| RUN["Phase: run<br/>call_user_callback"]
    PHASE_CHECK -->|Engine Failure| ENG["Phase: engine"]
    
    LOAD --> DESC["describe_exception()<br/>python/akquant/mcp/service/errors.py"]
    INIT --> DESC
    RUN --> DESC
    ENG --> DESC
    
    DESC --> RESP["Structured Error Payload<br/>phase, user_frames, innermost_framework_frame, hint"]
```

**Diagram: Subprocess Backtest Execution and Error Mapping Flow**

### Error Phase Classification (`python/akquant/mcp/service/errors.py`)
- **`load`**: Errors occurring during module import or file parsing [python/akquant/mcp/service/errors.py:75-85]().
- **`init`**: Errors during strategy instantiation or `on_start` execution [python/akquant/mcp/service/errors.py:75-80]().
- **`run`**: Errors inside user callbacks (`on_bar`, `on_timer`) [python/akquant/mcp/service/errors.py:78-80]().
- **`engine`**: Framework-level or process crashes (e.g., worker exit code violations) [python/akquant/mcp/service/errors.py:97]().

The error mapper extracts user-space frames (`user_frames`) matching the strategy file path and matches error messages against `HINT_RULES` to provide actionable remediation hints for the AI assistant [python/akquant/mcp/service/errors.py:24-47, 100-155]().

**Sources:** [python/akquant/mcp/service/errors.py:1-155](), [tests/mcp_server/test_mcp_runs.py:86-140]()

---

## Client Configuration & Multi-Assistant Integration

To configure the `akquant-mcp` server, use `uvx` for zero-install isolation [docs/en/guide/mcp.md:33-35]().

### Client Configuration Examples

=== "WorkBuddy / Cursor / Claude Desktop (`mcp.json`)"
    ```json
    {
      "mcpServers": {
        "akquant": {
          "command": "uvx",
          "args": ["--from", "akquant[mcp]", "akquant-mcp", "--root", "/path/to/akquant-demo"],
          "env": {"UV_INDEX_URL": "https://mirrors.aliyun.com/pypi/simple/"}
        }
      }
    }
    ```
    *(Note: Include `env` with an appropriate mirror if operating in mainland China)* [docs/en/guide/mcp.md:54]().

=== "DeepSeek Harness (`cordis.patch.yml`)"
    ```yaml
    - insert:
        - id: mcp-akquant
          name: '@deepseek-ai/dsh-mcp-client'
          config:
            serverName: akquant
            transport: stdio
            command: uvx
            args: ['--from', 'akquant[mcp]', 'akquant-mcp', '--root', '/path/to/akquant-demo']
    ```
    *(Append to `~/.dsh/profiles/web/cordis.patch.yml`)* [docs/en/guide/mcp.md:60-71]().

=== "Codex / Claude Code CLI"
    ```bash
    codex mcp add akquant -- uvx --from "akquant[mcp]" akquant-mcp --root /path/to/akquant-demo
    claude mcp add akquant -- uvx --from "akquant[mcp]" akquant-mcp --root /path/to/akquant-demo
    ```
    [docs/en/guide/mcp.md:83, 108]()

### Integration with AKTools (AKShare MCP)
To enable the AI assistant to fetch live/historical market data and execute backtests end-to-end, connect both `aktools` and `akquant` MCP servers [docs/en/guide/mcp.md:135-165]().

**Sources:** [README.md:60-71](), [docs/en/guide/mcp.md:33-165](), [docs/llms.txt:23-61]()

---

## Legacy Prompt Engineering & Templates

For chat interfaces or LLM environments where MCP is unavailable, developers can supply structured prompt templates to guide code generation.

### Core Prompt Template (Basic Strategy)

```markdown
You are an expert quantitative developer using the **AKQuant** framework.
Your task is to write trading strategies or backtest scripts based on user requirements.

### AKQuant Coding Rules
1. **Strategy Structure**:
   * Inherit from `akquant.Strategy`.
   * **Parameters**: Declare tunable parameters as inline class fields (`fast = IntParam(10, ge=2, le=200)`). `__init__` is NOT a parameter entry point.
   * **Initialization**: Put derived setup and indicators in `on_start`. Guard state with `if not self.is_restored:`.
   * **Logic**: Implement trading logic in `on_bar(self, bar: Bar)`.
2. **Data Access**:
   * Use `self.get_history(count=N, symbol=None, field="close")` returning `np.ndarray`.
   * Check data sufficiency: `if len(history) < N: return`.
3. **Trading API**:
   * `self.buy(symbol, quantity, price=None)` / `self.sell(symbol, quantity, price=None)` / `self.order_target_percent(target, symbol)`.
4. **Indicators**:
   * Declare via `self.I(SMA(20), name="sma")` inside `on_start`. Access current via `self.sma[0]`.
```
[docs/zh/advanced/llm.md:14-53](), [docs/en/advanced/llm.md:14-53]()

### Factor Expression Template
Instruct the LLM to construct high-performance alpha expressions using `akquant.factor.FactorEngine` and string formulas (`Rank(Ts_Mean(Close, 10))`) [docs/zh/advanced/llm.md:89-100]().

**Sources:** [docs/zh/advanced/llm.md:9-109](), [docs/en/advanced/llm.md:9-96]()

---

# Page: Multi-Asset Strategies

# Multi-Asset Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/07_option_test.py](examples/07_option_test.py)
- [examples/47_margin_liquidation_audit_demo.py](examples/47_margin_liquidation_audit_demo.py)
- [examples/49_on_expiry_demo.py](examples/49_on_expiry_demo.py)
- [examples/textbook/ch07_futures.py](examples/textbook/ch07_futures.py)
- [examples/textbook/ch07_futures_functional.py](examples/textbook/ch07_futures_functional.py)
- [examples/textbook/ch08_options_functional.py](examples/textbook/ch08_options_functional.py)
- [examples/textbook/ch09_funds_functional.py](examples/textbook/ch09_funds_functional.py)
- [examples/textbook/ch09_portfolio_functional.py](examples/textbook/ch09_portfolio_functional.py)
- [python/akquant/__init__.py](python/akquant/__init__.py)
- [python/akquant/config.py](python/akquant/config.py)
- [src/model/instrument.rs](src/model/instrument.rs)
- [src/portfolio.rs](src/portfolio.rs)
- [src/settlement/expiry.rs](src/settlement/expiry.rs)
- [src/settlement/manager.rs](src/settlement/manager.rs)
- [src/settlement/option.rs](src/settlement/option.rs)
- [tests/test_expiry_trade_accounting.py](tests/test_expiry_trade_accounting.py)
- [tests/test_live_public_api.py](tests/test_live_public_api.py)
- [tests/test_option_expiry_settlement.py](tests/test_option_expiry_settlement.py)
- [tests/test_volume_limit.py](tests/test_volume_limit.py)

</details>



## Purpose and Scope

This page documents how to design and implement trading strategies that operate across multiple asset types (stocks, futures, options, funds, and convertible bonds) within a single backtest. AKQuant supports heterogeneous portfolios where each instrument can have distinct trading characteristics such as contract multipliers, margin requirements, tick sizes, round lots, and settlement rules.

The core of multi-asset support lies in the `InstrumentConfig` class [python/akquant/config.py:168-198](), product presets [python/akquant/config.py:147-165](), and the underlying Rust `Instrument` structs [src/model/instrument.rs:142-166]() which handle margin computation, contract valuation, and daily settlement.

Sources: [python/akquant/config.py:147-198](), [src/model/instrument.rs:142-166]()

---

## InstrumentConfig and Product Presets

The `InstrumentConfig` class defines asset-specific properties that override default behavior. When passed to `run_backtest` via the `instruments_config` parameter, these configurations inform the engine how to calculate margin, apply multipliers, and enforce trading rules.

### Product Presets
AKQuant provides built-in product presets in `_PRODUCT_PRESETS` [python/akquant/config.py:147-165]() that automatically expand asset types and supply market defaults when specified via `asset_type`:
- **`ETF_OPTION`**: Expands to `OPTION` with multiplier `10000.0`, tick size `0.0001`, `lot_size=1`, `sellable_after_days=0`, and `CHINA_SINGLE_LEG` margin model [python/akquant/config.py:149-156]().
- **`CONVERTIBLE_BOND`**: Expands to `FUND` priced per board lot (face value 100 per bond, 1 hand = 10 bonds), multiplier `1.0`, tick size `0.001`, `lot_size=10`, and `sellable_after_days=0` (T+0) [python/akquant/config.py:158-164]().

```python
# Example: Preset Usage in InstrumentConfig
opt_conf = InstrumentConfig(symbol="510050-C-3.0", asset_type="ETF_OPTION")
cb_conf = InstrumentConfig(symbol="113050", asset_type="CONVERTIBLE_BOND")
```
[python/akquant/config.py:147-165]()

```mermaid
graph TB
    subgraph "Python Configuration Space"
        PY_CFG["InstrumentConfig<br/>(python/akquant/config.py)"]
        PRESET["_PRODUCT_PRESETS<br/>(python/akquant/config.py)"]
    end
    
    subgraph "Rust Core Entity Space"
        R_INST["Instrument struct<br/>(src/model/instrument.rs)"]
        R_ENUM["InstrumentEnum<br/>(src/model/instrument.rs)"]
    end
    
    PY_CFG -- "Expands preset if asset_type is preset" --> PRESET
    PRESET -- "Supplies defaults (multiplier, lot_size, tick_size)" --> PY_CFG
    PY_CFG -- "PyO3 Bridge" --> R_INST
    R_INST -- "contains" --> R_ENUM
```

**Diagram: Instrument Configuration and Preset Expansion Pipeline**

Sources: [python/akquant/config.py:147-198](), [src/model/instrument.rs:142-166]()

---

## Supported Asset Types

AKQuant supports multiple primary asset types, defined in `InstrumentAssetTypeEnum` [python/akquant/config.py:101-108]() and mapped to Rust enums in `src/model/instrument.rs` [src/model/instrument.rs:158-166]():

| Asset Type | Multiplier | Margin Model | Lot Size | Settlement Rule |
|------------|------------|--------------|----------|-----------------|
| **STOCK** | 1.0 (default) | 100% cash | Configurable (e.g. 100) | T+1 (China) or T+0 [src/model/instrument.rs:75-83]() |
| **FUTURES** | Configurable | `margin_ratio` | 1 contract | Daily mark-to-market [src/model/instrument.rs:97-105]() |
| **FUND** | 1.0 (default) | 100% cash | Configurable | T+0 or T+1 [src/model/instrument.rs:86-94]() |
| **OPTION** | Configurable | `CHINA_SINGLE_LEG` / `RATIO` | 1 contract | Expiry payoff / assignment [src/model/instrument.rs:108-124]() |

### Futures Configuration
Futures require a `multiplier` and `margin_ratio` [src/model/instrument.rs:99-101]().
- **Position Value**: $\text{Quantity} \times \text{Price} \times \text{Multiplier}$.
- **Margin Requirement**: Calculated dynamically by `Portfolio::calculate_used_margin` based on notional value and `margin_ratio` [src/portfolio.rs:121-126]().

### Option Configuration
Options require `strike_price`, `expiry_date`, and `underlying_symbol` [src/model/instrument.rs:115-117]().
- **Margin Models**: Supports `CHINA_SINGLE_LEG`, `US_BROKER_SINGLE_LEG`, and `RATIO` [python/akquant/config.py:125-132]().
- **Settlement**: Handled via `OptionSettlementHandler` at daily settlement boundaries [src/settlement/option.rs:19-91]().

Sources: [python/akquant/config.py:101-132](), [src/model/instrument.rs:75-124](), [src/portfolio.rs:121-126](), [src/settlement/option.rs:19-91]()

---

## Architecture: Settlement and Expiry Processing Flow

Mixed-asset portfolios require coordinated day-end processing, order expiration handling, and option/futures expiry settlement. The `SettlementManager` orchestrates T+1 position unlocking and expiry settlements without creating duplicate or conflicting trade closures [src/settlement/manager.rs:77-177]().

```mermaid
graph TB
    subgraph "Execution & Event Space"
        ENG["Engine Loop"]
        MM["MarketManager<br/>(src/market/manager.rs)"]
    end
    
    subgraph "Settlement Subsystem"
        SM["SettlementManager<br/>(src/settlement/manager.rs)"]
        OSH["OptionSettlementHandler<br/>(src/settlement/option.rs)"]
        ESH["ExpirySettlementHandler<br/>(src/settlement/expiry.rs)"]
    end
    
    subgraph "Portfolio & Trade Tracking"
        PORT["Portfolio<br/>(src/portfolio.rs)"]
        TT["TradeTracker<br/>(src/analysis/trade.rs)"]
    end
    
    ENG -- "process_daily_settlement()" --> SM
    SM -- "on_day_close()" --> MM
    MM -- "updates available_positions (T+1)" --> PORT
    
    ENG -- "settle_expiries()" --> SM
    SM -- "check_with_deferred()" --> OSH
    SM -- "check_settlement()" --> ESH
    OSH -- "generates settlement tasks" --> TT
```

**Diagram: Daily Settlement and Expiry Orchestration**

Sources: [src/settlement/manager.rs:77-177](), [src/settlement/option.rs:19-91](), [src/portfolio.rs:30-34]()

---

## Strategy Implementation Patterns

### Handling Mixed-Asset Portfolios
When writing multi-asset strategies, the strategy context provides transparent access to history, positions, and orders across all subscribed symbols.

```python
class MixedAssetStrategy(aq.Strategy):
    def on_bar(self, bar: Bar) -> None:
        symbol = bar.symbol
        # Query position across stocks, futures, or options
        pos = self.get_position(symbol)
        
        if symbol.startswith("RB"):
            # Futures trading logic with multiplier and margin
            self.buy(symbol, 1)
        elif symbol.startswith("510050"):
            # ETF fund or option logic
            self.order_target_percent(symbol, 0.2)
```
[python/akquant/strategy.py:99-100](), [examples/textbook/ch07_futures.py:55-113]()

### Risk Control and Margin Management
For mixed portfolios containing leveraged or derivative instruments, `RiskConfig` ensures account safety:
- **`account_mode`**: Set to `"margin"` for futures and options accounts [tests/test_expiry_trade_accounting.py:141-142]().
- **`allow_force_liquidation`**: Enables automatic liquidation when maintenance margin is breached [tests/test_expiry_trade_accounting.py:193]().
- **`StockAvailablePositionRule`**: Enforces T+1 sell restrictions on stock and fund assets while allowing T+0 for futures and options [src/risk/stock.rs:9-16]().

Sources: [tests/test_expiry_trade_accounting.py:141-193](), [src/risk/stock.rs:9-16]()

---

# Page: Warm Start and Checkpointing

# Warm Start and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/warm_start.md](docs/en/advanced/warm_start.md)
- [docs/zh/advanced/warm_start.md](docs/zh/advanced/warm_start.md)
- [examples/06_complex_orders.py](examples/06_complex_orders.py)
- [examples/21_warm_start_demo.py](examples/21_warm_start_demo.py)
- [python/akquant/checkpoint.py](python/akquant/checkpoint.py)
- [src/engine/mod.rs](src/engine/mod.rs)
- [src/engine/state.rs](src/engine/state.rs)
- [src/history.rs](src/history.rs)
- [src/pipeline/stages/channel.rs](src/pipeline/stages/channel.rs)
- [src/pipeline/stages/cleanup.rs](src/pipeline/stages/cleanup.rs)
- [src/pipeline/stages/execution.rs](src/pipeline/stages/execution.rs)
- [src/pipeline/stages/statistics.rs](src/pipeline/stages/statistics.rs)
- [src/pipeline/stages/strategy.rs](src/pipeline/stages/strategy.rs)

</details>



This page documents the warm start and checkpointing subsystem in AKQuant, which enables the serialization of hybrid Rust-Python engine states, strategy variables, indicators, and risk metrics to disk using MessagePack and pickle formats. It details the core serialization structures, checkpoint persistence APIs, strategy lifecycle hooks (`on_resume` and `is_restored`), and multi-stage execution continuation.

## Engine State Serialization and MessagePack

The core engine state resides in Rust and is serialized into a binary payload using MessagePack via `rmp_serde`. The primary container for this state is `EngineSnapshot` defined in `[src/engine/state.rs:34-71]()`. This snapshot encapsulates the simulation clock (`current_time`), `Portfolio` holdings, `OrderManager` state, active prices, instrument registry, historical data (`HistoryBufferSnapshot`), multi-timeframe window aggregators, and strategy-level risk states (`StrategyRiskStateSnapshot`).

When `engine.get_state_bytes()` is invoked, the Rust core marshals its internal state into a dense binary byte array, which is then embedded into a higher-level Python pickle container alongside strategy instances and topology metadata.

**Serialization Architecture**
```mermaid
graph TD
    "Engine"["src/engine/core.rs:Engine"] -->|"get_state_bytes()"| "EngineSnapshot"["src/engine/state.rs:EngineSnapshot"]
    subgraph "Rust_Core_Space"["Rust Core Space"]
        "EngineSnapshot" --> "Portfolio"["src/portfolio.rs:Portfolio"]
        "EngineSnapshot" --> "OrderManager"["src/order_manager.rs:OrderManager"]
        "EngineSnapshot" --> "HistoryBufferSnapshot"["src/history.rs:HistoryBufferSnapshot"]
        "EngineSnapshot" --> "StrategyRiskStateSnapshot"["src/engine/state.rs:StrategyRiskStateSnapshot"]
    end
    "EngineSnapshot" -->|"rmp_serde::to_vec"| "MessagePack_Bytes"["Binary MessagePack Payload"]
    "MessagePack_Bytes" -->|"Embedded"| "save_checkpoint"["python/akquant/checkpoint.py:save_checkpoint"]
```
Sources: [src/engine/state.rs:34-71](), [python/akquant/checkpoint.py:52-75]()

## Checkpoint Storage and Retrieval APIs

The Python layer provides robust utility functions in `[python/akquant/checkpoint.py]()` to manage checkpoint lifecycles. 

### `save_checkpoint`
The `save_checkpoint` function [python/akquant/checkpoint.py:52-160]() extracts the binary state via `engine.get_state_bytes()`, inspects the strategy topology (identifying default strategy IDs and slot strategies), captures resolved runtime configurations (such as fee policies and execution parameters), and serializes everything into a `.pkl` snapshot file. Transient references like active engine pointers or analyzer managers are temporarily stripped during serialization and restored immediately afterward.

### `load_checkpoint` and `run_from_checkpoint`
The counterpart `load_checkpoint` function [python/akquant/checkpoint.py:163-276]() reads the snapshot, reconstitutes the `Engine` from the MessagePack byte payload, and rebuilds the strategy graph. High-level execution facades such as `run_from_checkpoint` then inject new streaming data feeds and resume event processing from the exact timestamp recorded in the snapshot.

**Checkpoint Restoration Architecture**
```mermaid
graph TD
    "CheckpointFile"["Checkpoint File (.pkl)"] --> "load_checkpoint"["python/akquant/checkpoint.py:load_checkpoint"]
    subgraph "Python_Checkpoint_Space"["Python Checkpoint Space"]
        "load_checkpoint" --> "Strategy"["Strategy Graph Restoration"]
        "load_checkpoint" --> "EngineBytes"["MessagePack Engine Bytes"]
    end
    "EngineBytes" --> "EngineRestore"["Engine::from_state_bytes()"]
    subgraph "Rust_Engine_Space"["Rust Engine Space"]
        "EngineRestore" --> "HistoryBuffer"["HistoryBuffer Restoration"]
        "EngineRestore" --> "OrderManager"["OrderManager & Active Orders"]
    end
    "Strategy" --> "on_resume"["Strategy:on_resume()"]
    "on_resume" --> "is_restored"["Strategy:is_restored = True"]
```
Sources: [python/akquant/checkpoint.py:52-276](), [src/engine/state.rs:34-71]()

## Strategy Integration: `on_resume` and `is_restored`

Strategies must be explicitly written to support warm-start restoration. Because `__init__` is bypassed when a strategy instance is loaded from a snapshot, state variables and indicators initialized in the constructor must be properly guarded.

### Key Strategy Lifecycle Components
- **`is_restored` Flag**: A boolean attribute on the `Strategy` base class indicating whether the instance was loaded from an existing checkpoint.
- **`on_resume()` Hook**: A callback executed immediately after state restoration and prior to `on_start()`, allowing strategies to re-establish external connections or log restoration metrics [examples/21_warm_start_demo.py:81-87]().
- **Indicator Initialization**: Declarative indicators created via `self.I()` [examples/21_warm_start_demo.py:66-75]() automatically retain their sliding-window values from the snapshot, provided factory functions are modular and pickle-compatible (e.g., using `functools.partial` with module-level functions).

Sources: [examples/21_warm_start_demo.py:46-87](), [docs/zh/advanced/warm_start.md:67-122]()

## Risk Management and Multi-Stage Continuity

Checkpointing preserves risk boundaries across session breaks through `StrategyRiskStateSnapshot` [src/engine/state.rs:73-102](). This struct persists:
- Strategy risk budget limits and usage tracking (`strategy_risk_budget_used`)
- Daily loss baselines and drawdown peaks (`strategy_peak_pnl`, `strategy_daily_loss_baseline_pnl`)
- Cooldown and reduce-only flags (`strategy_reduce_only_active`, `strategy_risk_cooldown_until_bar`)

### Multi-Stage Result Merging
When running multi-phase backtests separated by checkpoint saves and resumes, individual result objects can be seamlessly combined using `merge_results` [docs/zh/advanced/warm_start.md:173-187]() to build continuous equity curves and consolidated performance metrics without manual data splicing.

Sources: [src/engine/state.rs:73-102](), [docs/zh/advanced/warm_start.md:141-198]()

---

# Page: Factor Expression Engine

# Factor Expression Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/factor.md](docs/en/guide/factor.md)
- [docs/zh/guide/factor.md](docs/zh/guide/factor.md)
- [docs/zh/textbook/02_programming.md](docs/zh/textbook/02_programming.md)
- [docs/zh/textbook/14_factor.md](docs/zh/textbook/14_factor.md)
- [docs/zh/textbook/16_rust_indicators.md](docs/zh/textbook/16_rust_indicators.md)
- [examples/19_factor_expression.py](examples/19_factor_expression.py)
- [python/akquant/factor/engine.py](python/akquant/factor/engine.py)
- [python/akquant/factor/ops.py](python/akquant/factor/ops.py)
- [python/akquant/factor/parser.py](python/akquant/factor/parser.py)
- [tests/test_factor_engine.py](tests/test_factor_engine.py)

</details>



The Factor Expression Engine is a high-performance, Polars-driven framework within AKQuant designed for calculating Alpha factors using concise, string-based formulas [docs/en/guide/factor.md:1-4](). It allows quantitative researchers to decouple mathematical factor definitions from engineering implementation details, such as data alignment, grouping, and windowing [docs/zh/guide/factor.md:11-17]().

## System Architecture

The engine is built on the **Polars Lazy API**, leveraging Rust-based multi-threading and query optimization [docs/en/guide/factor.md:7-8](). It adopts a Domain Specific Language (DSL) approach, converting string expressions into a directed acyclic graph (DAG) of Polars operations via AST Parsing and Operator Mapping [docs/en/guide/factor.md:12-15]().

### Core Components

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| `FactorEngine` | Orchestrates data loading from `ParquetDataCatalog`, execution planning, and result collection | `python/akquant/factor/engine.py:12-18` |
| `ExpressionParser` | Translates string formulas into Polars expressions using Python's `ast` module | `python/akquant/factor/parser.py:9-17` |
| `ParquetDataCatalog` | Provides standardized access to historical data stored in Parquet format, ensuring stable schemas | `python/akquant/data.py:48-54` |
| `OPS_MAP` | A registry mapping string operator names (e.g., `Ts_Mean`, `Rank`) to implementation functions | `python/akquant/factor/ops.py:212-213` |

### Data Flow and Execution
The engine follows a multi-stage pipeline to transform raw data into factor values:

1.  **Data Scanning**: Scans all Parquet files in the catalog root using `pl.scan_parquet` [python/akquant/factor/engine.py:31-36]().
2.  **Normalization**: Automatically detects and renames time columns (e.g., `index`, `datetime`, `__index_level_0__`) to `date` [python/akquant/factor/engine.py:41-61]().
3.  **Planning**: The `ExpressionParser.plan` method analyzes the expression to detect orthogonal partition conflicts (e.g., nesting a Cross-Sectional operation inside a Time-Series operation) [python/akquant/factor/parser.py:36-53]().
4.  **Sequential Execution**: If conflicts are found, the engine breaks the expression into steps, materializing intermediate results to ensure correct semantics and avoid nested window function issues [python/akquant/factor/engine.py:123-146]().

**Factor Calculation Pipeline**
```mermaid
graph TD
    A["ParquetDataCatalog"] -->|"pl.scan_parquet()"| B["FactorEngine.load_data()"]
    B --> C["FactorEngine._ensure_date_column()"]
    C --> D["ExpressionParser.plan()"]
    D -->|"Step 1 (Inner)"| E["ExpressionParser.parse()"]
    E -->|"Materialize (collect)"| F["Intermediate LazyFrame"]
    F -->|"Step 2 (Outer)"| G["Final pl.Expr"]
    G -->|"collect()"| H["Result pl.DataFrame"]

    subgraph "Logic Mapping"
    D -.->|"Detects TS/CS Conflict"| D
    E -.->|"Uses OPS_MAP"| E
    end
```
Sources: [python/akquant/factor/engine.py:12-177](), [python/akquant/factor/parser.py:9-53](), [docs/zh/textbook/14_factor.md:233-246]()

## Operator Categories

The engine classifies operators into three distinct partition semantics to handle panel data correctly [docs/zh/guide/factor.md:90-96]():

### 1. Time-Series (TS) Operators
These operators perform rolling window calculations independently for each asset (`.over("symbol")`) [python/akquant/factor/ops.py:21-41]().
*   **Examples**: `Ts_Mean(X, d)`, `Ts_Std(X, d)`, `Ts_Max(X, d)`, `Delay(X, d)`, `Delta(X, d)` [docs/en/guide/factor.md:100-117]().
*   **Advanced TS**: `Ts_ArgMax` and `Ts_ArgMin` return the number of days since the peak/trough occurred [python/akquant/factor/ops.py:65-90](). `Ts_Rank` provides the percentile rank of the current value within the window [python/akquant/factor/ops.py:93-114]().

### 2. Cross-Sectional (CS) Operators
These operators compare values across all assets at a single point in time (`.over("date")`) [python/akquant/factor/ops.py:120-125]().
*   **Examples**: `Rank(X)` (0-1 percentile rank), `Scale(X)` (normalization where sum of absolute values equals 1) [docs/en/guide/factor.md:119-126]().
*   **Refinement**: `cs_neutralize` allows removing group-specific means (e.g., industry neutralization) [python/akquant/factor/ops.py:140-157](). `cs_winsorize` handles extreme outliers [python/akquant/factor/ops.py:160-168]().

### 3. Element-Wise (EL) Operators
These perform point-to-point transformations without windowing or grouping [docs/zh/guide/factor.md:94-96]().
*   **Examples**: `Abs(X)`, `Log(X)`, `Sign(X)`, `If(Cond, A, B)` [docs/en/guide/factor.md:128-136]().

**Operator Implementation Logic**
```mermaid
graph LR
    subgraph "ExpressionParser._visit"
    direction TB
    node1["ast.Call"] --> node2{"func_name in OPS_MAP?"}
    node2 --"Yes"--> node3["Lookup in OPS_MAP"]
    node2 --"No"--> node4["ValueError"]
    end

    subgraph "OPS_MAP Implementation"
    node3 -->|"TS Op"| TS["pl.Expr.rolling_*(...).over('symbol')"]
    node3 -->|"CS Op"| CS["pl.Expr.rank(...).over('date')"]
    node3 -->|"EL Op"| EL["pl.Expr.abs() / log() / etc"]
    end
```
Sources: [python/akquant/factor/ops.py:16-210](), [python/akquant/factor/parser.py:132-154](), [docs/zh/guide/factor.md:98-132]()

## Implementation Details: Handling Orthogonal Partitions

A critical feature of the `ExpressionParser` is the `plan` method [python/akquant/factor/parser.py:36-53](). Polars treats nested `.over()` calls as hierarchical partitions (e.g., symbols within dates) [python/akquant/factor/parser.py:44-46](). However, factor expressions like `Rank(Ts_Mean(Close, 10))` require orthogonal processing: first calculate the 10-day mean per symbol (TS), then rank those means across all symbols for each day (CS) [python/akquant/factor/parser.py:46-49]().

To resolve this, the `PlanTransformer` (an `ast.NodeTransformer` subclass) identifies TS/CS conflicts and splits the expression into sequential steps [python/akquant/factor/parser.py:67-116](). The `FactorEngine` then executes these steps by materializing intermediate results using `.collect()` to break the Lazy graph [python/akquant/factor/engine.py:136-146](). This ensures that the inner result is fully computed before the outer window function runs [python/akquant/factor/engine.py:143-145]().

Sources: [python/akquant/factor/parser.py:36-130](), [python/akquant/factor/engine.py:119-147]()

## Usage and Integration

### Basic Calculation
The `run` method executes a single expression and returns a DataFrame with `date`, `symbol`, and `factor_value` columns [python/akquant/factor/engine.py:69-84]().

```python
from akquant.factor import FactorEngine
from akquant.data import ParquetDataCatalog

catalog = ParquetDataCatalog("./data")
engine = FactorEngine(catalog)

# Single expression
df = engine.run("Rank(Ts_Mean(Close, 10))")
```

### Batch Execution
For large-scale factor mining, `run_batch` calculates multiple expressions against the same dataset, returning a wide-form DataFrame joined on `date` and `symbol` [python/akquant/factor/engine.py:151-176]().

```python
# Batch execution
df_batch = engine.run_batch([
    "Ts_Mean(Close, 5)",
    "Rank(Volume)",
    "If(Close > Open, 1, 0)"
])
```

### Data Requirements
To utilize the engine, data must be stored in the `ParquetDataCatalog` with the following schema conventions [docs/en/guide/factor.md:25-32]():
*   **symbol**: String column for asset identification (required for group-by operations) [python/akquant/data.py:95-97]().
*   **date**: Datetime column (auto-detected from `index`, `datetime`, or `date`) [python/akquant/factor/engine.py:55-63]().
*   **Fields**: Standard OHLCV columns like `open`, `high`, `low`, `close`, `volume` [python/akquant/data.py:101-103]().

Sources: [python/akquant/factor/engine.py:151-176](), [docs/en/guide/factor.md:75-94](), [examples/19_factor_expression.py:73-90](), [python/akquant/data.py:74-106]()

---

# Page: Signal Ingestion

# Signal Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/signal_ingestion.md](docs/en/advanced/signal_ingestion.md)
- [docs/zh/advanced/signal_ingestion.md](docs/zh/advanced/signal_ingestion.md)
- [docs/zh/meta/columnar-rfc.md](docs/zh/meta/columnar-rfc.md)
- [examples/61_signal_platform_webhook.py](examples/61_signal_platform_webhook.py)
- [python/akquant/signal/__init__.py](python/akquant/signal/__init__.py)
- [python/akquant/signal/sinks.py](python/akquant/signal/sinks.py)
- [python/akquant/signal/sources/http.py](python/akquant/signal/sources/http.py)
- [python/akquant/signal/sources/queue.py](python/akquant/signal/sources/queue.py)
- [python/akquant/signal/sources/redis_stream.py](python/akquant/signal/sources/redis_stream.py)
- [tests/test_signal_module.py](tests/test_signal_module.py)
- [tests/test_signal_port_injection.py](tests/test_signal_port_injection.py)
- [tests/test_signal_sources_p3.py](tests/test_signal_sources_p3.py)

</details>



The `akquant.signal` module provides a robust, decoupled subsystem for ingesting external quantitative trading signals from webhooks, message queues, or Redis streams and converting them directly into execution orders [python/akquant/signal/__init__.py:1-4, docs/zh/advanced/signal_ingestion.md:1-5](). A core architectural tenet of this module is that an external signal *is already an instruction* (e.g., factor models, portfolio optimization, or external execution platforms have already made the trading decision), so signals **bypass strategy callbacks** entirely [docs/zh/advanced/signal_ingestion.md:3-5](). 

---

## 1. Architectural Overview and Design Principles

External signals enter the engine or broker channel through concrete signal sources, undergo security authentication and `signal_id`-based deduplication, and are dispatched to order sinks (`PaperOrderSink` or `BrokerOrderSink`) [python/akquant/signal/__init__.py:33-47]().

```mermaid
graph TD
    subcode["External Sources"]
        H["HttpSignalSource\n(python/akquant/signal/sources/http.py)"]
        R["RedisSignalSource\n(python/akquant/signal/sources/redis_stream.py)"]
        Q["QueueSignalSource\n(python/akquant/signal/sources/queue.py)"]
    end

    subcode["Security & Dispatch"]
        A["TokenAuth / sign\n(python/akquant/signal/security.py)"]
        D["SignalDispatcher\n(python/akquant/signal/dispatcher.py)"]
        DD["SignalDedup\n(python/akquant/signal/dedup.py)"]
    end

    subcode["Order Sinks"]
        PS["PaperOrderSink\n(python/akquant/signal/sinks.py)"]
        BS["BrokerOrderSink\n(python/akquant/signal/sinks.py)"]
    end

    H --> A
    R --> D
    Q --> D
    A --> D
    D --> DD
    DD -->|Paper Mode| PS
    DD -->|Broker Live| BS
```
*Diagram 1: Signal ingestion routing architecture from external transports to execution sinks.*

Sources: `python/akquant/signal/__init__.py:33-47()`, `python/akquant/signal/sources/http.py:29-202()`, `python/akquant/signal/sources/redis_stream.py:30-166()`, `python/akquant/signal/sources/queue.py:22-91()`, `python/akquant/signal/sinks.py:23-87()`

### Risk Coverage and Execution Modes

Because of engine architecture boundaries, risk enforcement differs significantly depending on whether the trading session runs in `paper` or `broker_live` mode [docs/zh/advanced/signal_ingestion.md:38-50]():

| Risk / Execution Aspect | `trading_mode="paper"` | `trading_mode="broker_live"` |
|-------------------------|------------------------|------------------------------|
| **Order Injection Path** | Engine event channel (`SignalPort`) | Broker channel (`BrokerOrderSubmitter`) [python/akquant/signal/sinks.py:23-86]() |
| **Strategy-Level Limits** (`max_order_value`, `max_order_size`, `max_position_size`) | Enforced ✅ | Enforced ✅ [docs/zh/advanced/signal_ingestion.md:42-46]() |
| **Account-Level Limits** (`max_daily_loss`, `max_drawdown`, `strategy_risk_budget`) | Enforced ✅ | **Not Enforced** (must be handled at broker/venue) [docs/zh/advanced/signal_ingestion.md:46]() |
| **Execution Venue** | Simulated Matcher [python/akquant/signal/sinks.py:23-50]() | Real Broker Venue [python/akquant/signal/sinks.py:52-86]() |

Sources: `docs/zh/advanced/signal_ingestion.md:38-51()`, `python/akquant/signal/sinks.py:23-87()`

---

## 2. Signal Contract and Data Models

Signals are validated using Pydantic models to ensure that malformed payloads never reach the execution layer [docs/zh/advanced/signal_ingestion.md:53-55](). The core data structures are defined in `python/akquant/signal/models.py`.

- `Signal`: Represents a normalized trading instruction containing `signal_id` (the idempotency key), `symbol`, `action` (`buy`/`sell`), `quantity`, `price`, `order_type`, and `strategy_id` [docs/zh/advanced/signal_ingestion.md:57-67]().
- `SignalAction`: Enum representing supported order actions (`Buy`, `Sell`) [python/akquant/signal/__init__.py:35]().
- `SignalStatus`: Enum tracking execution results (`accepted`, `duplicate`, `rejected`, `error`) [docs/zh/advanced/signal_ingestion.md:83-88]().
- `SignalResult`: Encapsulates the processing outcome, returning `status`, `signal_id`, `order_id`, and error details [docs/zh/advanced/signal_ingestion.md:81-88]().

Sources: `python/akquant/signal/models.py:1-80()`, `docs/zh/advanced/signal_ingestion.md:53-67()`

---

## 3. External Signal Sources

AKQuant supplies three built-in signal sources, all inheriting from `SignalSourceBase` and complying with the `SignalSource` protocol [python/akquant/signal/__init__.py:36, python/akquant/signal/protocols.py]().

```mermaid
graph TD
    SB["SignalSourceBase\n(python/akquant/signal/protocols.py)"] --> QSS["QueueSignalSource\n(python/akquant/signal/sources/queue.py)"]
    SB --> HSS["HttpSignalSource\n(python/akquant/signal/sources/http.py)"]
    SB --> RSS["RedisSignalSource\n(python/akquant/signal/sources/redis_stream.py)"]

    QSS --> D["SignalDispatcher.dispatch()\n(python/akquant/signal/dispatcher.py)"]
    HSS --> D
    RSS --> D
```
*Diagram 2: Hierarchy and dispatch flow of built-in signal sources.*

Sources: `python/akquant/signal/__init__.py:36-47()`, `python/akquant/signal/sources/queue.py:22-91()`, `python/akquant/signal/sources/http.py:29-202()`, `python/akquant/signal/sources/redis_stream.py:30-166()`

### `QueueSignalSource`
An in-process `queue.Queue`-backed signal source. Ideal for test suites and lightweight multi-threaded setups where an external ingestion thread pushes normalized `Signal` objects via `source.put()` [python/akquant/signal/sources/queue.py:22-40, docs/zh/advanced/signal_ingestion.md:94]().

### `HttpSignalSource`
A standard library `ThreadingHTTPServer`-based webhook listener (`http.server`) [python/akquant/signal/sources/http.py:1-15, docs/zh/advanced/signal_ingestion.md:95](). 
- **Endpoint**: Listens for `POST` requests at `/signal` [python/akquant/signal/sources/http.py:26, 156]().
- **Authentication**: Requires a bearer token and optionally verifies HMAC-SHA256 signatures with timestamp validation [python/akquant/signal/sources/http.py:166-180]().

### `RedisSignalSource`
A production-grade consumer for Redis Streams using `XREADGROUP` and `XACK` [python/akquant/signal/sources/redis_stream.py:1-8, docs/zh/advanced/signal_ingestion.md:96](). Consumer groups guarantee that unacknowledged messages are recoverable after a crash, avoiding the data loss risks associated with `BLPOP` [python/akquant/signal/sources/redis_stream.py:7-8]().

Sources: `python/akquant/signal/sources/queue.py:22-91()`, `python/akquant/signal/sources/http.py:29-202()`, `python/akquant/signal/sources/redis_stream.py:30-166()`

---

##  4. Security, Deduplication, and Dispatch

### Security Controls (`TokenAuth`)
`HttpSignalSource` enforces strict security defaults [python/akquant/signal/sources/http.py:32-39]:
- `token` must be a non-empty string; empty values or `None` raise `ValueError` immediately [python/akquant/signal/security.py:1-40]().
- Binds to `127.0.0.1` by default. Binding to external interfaces requires explicit `allow_remote=True` [python/akquant/signal/sources/http.py:54-65]().
- When a `secret` is provided, requests must include `X-Signal-Timestamp` and `X-Signal-Signature` matching `HMAC-SHA256(secret, "{ts}.{body}")` within a ±30s replay window [docs/zh/advanced/signal_ingestion.md:144-146]().

### Deduplication (`SignalDedup`)
To handle platform reconnections and network retries gracefully, `SignalDedup` tracks recent `signal_id` strings using a bounded LRU structure [docs/zh/advanced/signal_ingestion.md:68-77](). Duplicate submissions return a `duplicate` status without generating duplicate orders [docs/zh/advanced/signal_ingestion.md:85-86]().

Sources: `python/akquant/signal/security.py:1-90()`, `python/akquant/signal/dedup.py:1-60()`, `python/akquant/signal/dispatcher.py:1-90()`

---

## 5. Order Sinks and Port Injection

Once a signal passes authentication and deduplication, `SignalDispatcher` routes it to an `OrderSink` [python/akquant/signal/dispatcher.py:1-90()].

- **`PaperOrderSink`**: Bridges signals into the engine event loop via `SignalPort`, converting them into `Event::OrderRequest` objects that are processed by the channel risk manager and simulated matcher [python/akquant/signal/sinks.py:23-50]().
- **`BrokerOrderSink`**: Interfaces directly with `BrokerOrderSubmitter` for live broker routing, carrying forward strategy-level pre-trade checks [python/akquant/signal/sinks.py:52-86]().

Sources: `python/akquant/signal/sinks.py:23-87()`, `python/akquant/signal/dispatcher.py:1-90()`

---

## 6. End-to-End Webhook Integration Example

The following pattern from `examples/61_signal_platform_webhook.py` demonstrates launching an `HttpSignalSource` alongside `run_live` in paper trading mode [examples/61_signal_platform_webhook.py:1-164]().

```python
import akquant as aq
from akquant import AssetType, Instrument, Strategy, run_live
from akquant.akquant import Bar
from akquant.signal import HttpSignalSource

# 1. Initialize HTTP Signal Source
source = HttpSignalSource(token="demo-token-please-change", port=8765)

# 2. Define a Signal-Driven Strategy (observes fills, takes no internal decisions)
class SignalDrivenStrategy(Strategy):
    def on_trade(self, trade):
        print(f"[Fill] {trade.symbol} {trade.side} {trade.quantity} @ {trade.price}")

# 3. Run Live with Signal Ingestion Hook
run_live(
    strategy_cls=SignalDrivenStrategy(),
    instruments=[Instrument(symbol="SIGDEMO", asset_type=AssetType.Stock, ...)],
    broker="my_broker",
    trading_mode="paper",
    signal_source=source,
)
```

Sources: `examples/61_signal_platform_webhook.py:1-164()`, `tests/test_signal_module.py:1-229()`

---

# Page: Analyzer Plugins and Extension Points

# Analyzer Plugins and Extension Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/analyzer_plugin_spec.md](docs/en/advanced/analyzer_plugin_spec.md)
- [docs/en/advanced/custom_strategy_loader.md](docs/en/advanced/custom_strategy_loader.md)
- [docs/en/advanced/data_feed_adapter_spec.md](docs/en/advanced/data_feed_adapter_spec.md)
- [docs/zh/advanced/analyzer_plugin_spec.md](docs/zh/advanced/analyzer_plugin_spec.md)
- [docs/zh/advanced/custom_strategy_loader.md](docs/zh/advanced/custom_strategy_loader.md)
- [docs/zh/advanced/data_feed_adapter_spec.md](docs/zh/advanced/data_feed_adapter_spec.md)
- [python/akquant/analyzer_plugin.py](python/akquant/analyzer_plugin.py)
- [python/akquant/gateway/order_audit.py](python/akquant/gateway/order_audit.py)
- [python/akquant/log.py](python/akquant/log.py)
- [python/akquant/mcp/service/runs.py](python/akquant/mcp/service/runs.py)
- [python/akquant/strategy_loader.py](python/akquant/strategy_loader.py)
- [tests/test_order_audit.py](tests/test_order_audit.py)
- [tests/test_strategy_loader_candidates.py](tests/test_strategy_loader_candidates.py)
- [tests/test_strategy_loader_reload.py](tests/test_strategy_loader_reload.py)

</details>



## Purpose and Scope
This page documents the extension points and plugin interfaces in AKQuant. These subsystems allow developers to hook custom analyzers into backtests, ingest data via custom feed adapters, dynamically load strategies at runtime (including multiprocessing support), and configure structured logging with automated credential masking and order auditing.

---

## 1. Analyzer Plugin Specification

AKQuant provides an extension mechanism via analyzer plugins that listen to bars and trade execution events during a backtest. At completion, they produce custom summaries stored in `result.analyzer_outputs`.

### The `AnalyzerPlugin` Protocol and `AnalyzerManager`
Plugins conform to the `AnalyzerPlugin` protocol, which defines four lifecycle callbacks plus a `name` attribute. The `AnalyzerManager` class dispatches events to registered plugins and handles failure isolation [python/akquant/analyzer_plugin.py:9-103]().

```python
class AnalyzerPlugin(Protocol):
    name: str
    def on_start(self, context: dict[str, Any]) -> None: ...
    def on_bar(self, context: dict[str, Any]) -> None: ...
    def on_trade(self, context: dict[str, Any]) -> None: ...
    def on_finish(self, context: dict[str, Any]) -> dict[str, Any]: ...
```

### Lifecycle and Error Isolation
- **`on_start`**: Called once before the main data loop begins [docs/en/advanced/analyzer_plugin_spec.md:59]().
- **`on_bar`**: Triggered after strategy evaluation for each bar (omitted during symbol warm-up periods) [docs/en/advanced/analyzer_plugin_spec.md:60]().
- **`on_trade`**: Triggered upon every fill event [docs/en/advanced/analyzer_plugin_spec.md:61]().
- **`on_finish`**: Called once after the backtest result is constructed, returning data mapped by `name` into `result.analyzer_outputs` [docs/en/advanced/analyzer_plugin_spec.md:35]().

Error handling in `AnalyzerManager` guarantees that if an individual plugin's callback raises an exception, the exception is caught, logged once with a traceback, and subsequent identical errors are counted rather than crashing the backtest execution [python/akquant/analyzer_plugin.py:32-68]().

### Diagram: Analyzer Plugin Architecture (Natural Language to Code Entity Space)

```mermaid
graph TD
    Engine["Backtest Engine Loop"] -->|Dispatches Events| AM["AnalyzerManager [python/akquant/analyzer_plugin.py:32]"]
    AM -->|on_start / on_bar / on_trade| Plugin["AnalyzerPlugin Protocol [python/akquant/analyzer_plugin.py:9]"]
    Plugin -->|Returns Dict| AM
    AM -->|Populates Result| Output["BacktestResult.analyzer_outputs"]
    
    subclass AM execution_node
    subclass Plugin protocol_node
```

Sources: `python/akquant/analyzer_plugin.py`, `docs/en/advanced/analyzer_plugin_spec.md`

---

## 2. DataFeedAdapter Specification

The `DataFeedAdapter` protocol encapsulates historical data retrieval for individual symbols and time ranges, removing the requirement to pre-load a monolithic DataFrame into memory [docs/en/advanced/data_feed_adapter_spec.md:3]().

### Protocol Definition and `FeedSlice`
Adapters implement the `DataFeedAdapter` protocol and consume `FeedSlice` requests [docs/en/advanced/data_feed_adapter_spec.md:27-43]():

```python
@dataclass(frozen=True)
class FeedSlice:
    symbol: str
    start_time: pd.Timestamp | None = None
    end_time: pd.Timestamp | None = None
    timezone: str | None = None

class DataFeedAdapter(Protocol):
    name: str
    def load(self, request: FeedSlice) -> pd.DataFrame: ...
```

### Built-in Adapters and Custom Extensions
- **`CSVFeedAdapter`**: Reads CSV files via `pd.read_csv` using a path template containing `{symbol}` [docs/en/advanced/data_feed_adapter_spec.md:61]().
- **`ParquetFeedAdapter`**: Reads Parquet files via `pd.read_parquet` [docs/en/advanced/data_feed_adapter_spec.md:62]().
- **Custom Adapters**: Subclassing `BasePandasFeedAdapter` allows developers to inherit column normalization (`normalize`), time range clipping (`_clip_time_range`), and resample/replay capabilities when pulling data from relational databases or remote APIs [docs/en/advanced/data_feed_adapter_spec.md:70-95]().

Sources: `docs/en/advanced/data_feed_adapter_spec.md`, `docs/zh/advanced/data_feed_adapter_spec.md`

---

## 3. Custom Strategy Loader System

The strategy loader subsystem provides dynamic loading of strategy classes from file paths, byte streams, or remote sources at runtime without static script-level imports [docs/en/advanced/custom_strategy_loader.md:3]().

### Core Loader Registry Functions
- `register_strategy_loader(name, loader)`: Registers a custom loader function under a unique name [python/akquant/strategy_loader.py:123-130]().
- `get_strategy_loader(name)`: Resolves a registered loader, triggering lazy entry-point discovery if necessary [python/akquant/strategy_loader.py:166-180]().
- `_python_plain`: The built-in loader for plaintext `.py` files [docs/en/advanced/custom_strategy_loader.md:16]().

### Multiprocessing Support and Dynamic Module Finder
When running parallel backtests or grid searches (e.g., via `ProcessPoolExecutor`), strategy classes are pickled using their `module.qualname`. AKQuant solves multiprocessing worker re-import issues through `_DynamicStrategyFinder`, which encodes source paths into stable, reversible module names (`_MODULE_PREFIX`) and integrates with `sys.meta_path` [python/akquant/strategy_loader.py:36-108]().

### Diagram: Strategy Loader and Resolution (Natural Language to Code Entity Space)

```mermaid
graph TD
    Call["run_backtest(strategy_source=...)"] -->|Resolves Loader| GSL["get_strategy_loader [python/akquant/strategy_loader.py:166]"]
    GSL -->|Checks Registry / Plugins| Reg["register_strategy_loader [python/akquant/strategy_loader.py:123]"]
    GSL -->|Loads Source| Loader["_FreshSourceLoader [python/akquant/strategy_loader.py:183]"]
    Loader -->|Installs Meta Path| Finder["_DynamicStrategyFinder [python/akquant/strategy_loader.py:62]"]
    Finder -->|Restores in Worker Process| Worker["Worker Pickle Deserialization"]
```

Sources: `python/akquant/strategy_loader.py`, `docs/en/advanced/custom_strategy_loader.md`, `tests/test_strategy_loader_reload.py`

---

## 4. Logging and Audit Configuration

AKQuant features a structured logging and order auditing pipeline designed to redact sensitive information and trace order lifecycle events across hybrid Rust-Python runtimes [python/akquant/log.py:1-152]().

### Sensitive Information Redaction
The `SensitiveFilter` logging filter intercepts records before emission, scanning structured extra fields and inline `key=value` text pairs against `FULL_MASK_KEYS` (passwords, tokens, keys) and `TAIL_MASK_KEYS` (account identifiers, user IDs) [python/akquant/log.py:51-152]().

### Order Lifecycle Audit Namespace
Order execution tracking utilizes a dedicated audit logger namespace (`audit.order`) implemented in `python/akquant/gateway/order_audit.py` [python/akquant/log.py:44](). The module provides safe emission functions that capture submit, reject, cancel, and fill events without raising exceptions that could disrupt main trading threads [python/akquant/gateway/order_audit.py:30-40]():

```python
def record_submit(
    *,
    strategy_id: Optional[str],
    symbol: str,
    side: str,
    quantity: float,
    price: float | None,
    client_order_id: str,
    broker_order_id: str,
    order_type: str,
    trace_id: Optional[str] = None,
) -> None:
    _safe_emit(
        logging.INFO,
        build_order_audit_extra(
            event="order_submit",
            strategy_id=strategy_id,
            symbol=symbol,
            side=side,
            quantity=quantity,
            price=price,
            client_order_id=client_order_id,
            order_id=broker_order_id,
            order_type=order_type,
            trace_id=trace_id,
        ),
    )
```

Sources: `python/akquant/log.py`, `python/akquant/gateway/order_audit.py`

---

# Page: Live Trading

# Live Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/zh/textbook/01_foundations.md](docs/zh/textbook/01_foundations.md)
- [docs/zh/textbook/04_backtest_engine.md](docs/zh/textbook/04_backtest_engine.md)
- [docs/zh/textbook/05_strategy.md](docs/zh/textbook/05_strategy.md)
- [docs/zh/textbook/06_stock_a.md](docs/zh/textbook/06_stock_a.md)
- [docs/zh/textbook/07_futures.md](docs/zh/textbook/07_futures.md)
- [docs/zh/textbook/08_options.md](docs/zh/textbook/08_options.md)
- [docs/zh/textbook/09_funds.md](docs/zh/textbook/09_funds.md)
- [docs/zh/textbook/10_analysis.md](docs/zh/textbook/10_analysis.md)
- [docs/zh/textbook/11_optimization.md](docs/zh/textbook/11_optimization.md)
- [docs/zh/textbook/12_ml.md](docs/zh/textbook/12_ml.md)
- [docs/zh/textbook/13_visualization.md](docs/zh/textbook/13_visualization.md)
- [docs/zh/textbook/15_live_trading.md](docs/zh/textbook/15_live_trading.md)
- [docs/zh/textbook/index.md](docs/zh/textbook/index.md)
- [python/akquant/live/_facade.py](python/akquant/live/_facade.py)
- [python/akquant/live/_runner.py](python/akquant/live/_runner.py)

</details>



## Purpose and Scope

This page provides an architectural overview of the live and paper trading subsystem in AKQuant. The live trading subsystem bridges high-level strategy logic with real-time market feeds and broker execution gateways (such as CTP, MiniQMT, PTrade, or the offline replay broker). 

As a parent page, this document outlines the high-level responsibilities of the live subsystem—including entry facades, gateway bundling, event bridging, order submission, and historical warm-up—while delegating deep technical specifics to dedicated child sections.

---

## 8.1. run_live and LiveRunner

The live trading execution is fronted by the top-level facade function `run_live` [python/akquant/live/_facade.py:33-110](), which mirrors the ergonomics of `run_backtest`. Underneath, `LiveRunner` orchestrates the engine lifecycle, initializing the core trading loop, managing multi-slot strategy routing, session tags, shutdown handling, and execution modes (`paper` versus `broker_live`) [python/akquant/live/_runner.py:98-104]().

For detailed documentation on the `run_live` facade, lifecycle states, trading modes, multi-slot strategy routing, session tags, `day_close_delay`, and shutdown procedures, see [run_live and LiveRunner](#8.1).

```mermaid
graph TD
    subgraph "Facade Layer"
        RunLive["run_live(...)"]
    end

    subgraph "Runtime Orchestration"
        Runner["LiveRunner"]
        Engine["Engine (Rust Core)"]
    end

    subgraph "Execution & State"
        Slots["strategies_by_slot"]
        Shutdown["Shutdown Handler"]
    end

    RunLive -->|Initializes| Runner
    Runner -->|Configures| Engine
    Runner -->|Manages| Slots
    Runner -->|Monitors| Shutdown
```
Sources: [python/akquant/live/_facade.py:33-35](), [python/akquant/live/_runner.py:98-104]()

---

## 8.2. Gateway Architecture

AKQuant abstracts broker connectivity through a decoupled protocol design. `MarketGateway` handles real-time data streaming and symbol subscriptions, while `TraderGateway` manages order routing and account synchronization [python/akquant/gateway/protocols.py:8-25](). These components are bundled via `create_gateway_bundle` using a broker registry that supports built-in adapters (CTP, MiniQMT, PTrade) as well as custom user-registered plugins and the offline replay gateway [python/akquant/gateway/factory.py:8-27]().

For detailed specifications on `MarketGateway`, `TraderGateway`, `create_gateway_bundle`, broker registries, and the replay gateway, see [Gateway Architecture](#8.2).

```mermaid
graph TD
    subgraph "Gateway Factory"
        Factory["create_gateway_bundle"]
        Registry["Broker Registry"]
    end

    subgraph "Protocol Protocols"
        MG["MarketGateway"]
        TG["TraderGateway"]
    end

    subgraph "Concrete Adapters"
        CTP["CTPMarketAdapter / CTPTraderAdapter"]
        Replay["Replay Gateway"]
        Custom["Custom Broker Plugin"]
    end

    Factory --> Registry
    Registry -->|Resolves| CTP
    Registry -->|Resolves| Replay
    Registry -->|Resolves| Custom
    CTP -.-> MG
    CTP -.-> TG
    Replay -.-> MG
```
Sources: [python/akquant/gateway/protocols.py:8-25](), [python/akquant/gateway/factory.py:8-27]()

---

## 8.3. Broker Runtime and Event Bridge

The `BrokerRuntime` and `BrokerEventBridge` coordinate asynchronous communication between external broker gateways and the internal event loop. They handle event translation via specialized mappers (`map_order_snapshot`, `map_trade`), deduplicate incoming messages, invalidate stale state caches, maintain recovery cadences, and aggregate broker trade statistics [python/akquant/live/_runner.py:28-29]().

For detailed documentation on `BrokerRuntime`, `BrokerEventBridge`, event adapters, deduplication logic, state cache invalidation, and recovery intervals, see [Broker Runtime and Event Bridge](#8.3).

Sources: [python/akquant/live/_runner.py:28-29](), [python/akquant/gateway/broker_event_adapter.py:8-10]()

---

## 8.4. Order Submission and Local Stops

Order dispatch is managed by `BrokerOrderSubmitter`, which translates strategy intent into structured `OrderReceipt` objects for broker execution. For risk controls and client-side bracket orders, the subsystem employs `LocalStopBook`, handling stop ID remapping and cancel failure recovery paths when broker connections drop or reject requests [python/akquant/gateway/order_submitter.py:32-37]().

For detailed coverage of `BrokerOrderSubmitter`, `OrderReceipt`, execution paths, `LocalStopBook`, stop ID remapping, and cancel error semantics, see [Order Submission and Local Stops](#8.4).

Sources: [python/akquant/gateway/order_submitter.py:32-37]()

---

## 8.5. History Preload and Adding a Broker

To prevent cold-start indicator distortion during live sessions, AKQuant supports historical warm-up via `preload_history` and `preload_bars`. Furthermore, the framework provides an extensibility path for integrating proprietary trading desks via a clear capability matrix and registration guidelines.

For a comprehensive explanation of session warm-up methods and the step-by-step guide to registering a custom broker adapter, see [History Preload and Adding a Broker](#8.5).

Sources: [python/akquant/live/_runner.py:76-83](), [python/akquant/gateway/models.py:29]()

---

# Page: run_live and LiveRunner

# run_live and LiveRunner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/akquant/live/__init__.py](python/akquant/live/__init__.py)
- [python/akquant/live/_facade.py](python/akquant/live/_facade.py)
- [python/akquant/live/_gateway_setup.py](python/akquant/live/_gateway_setup.py)
- [python/akquant/live/_runner.py](python/akquant/live/_runner.py)
- [python/akquant/live/_strategy_maps.py](python/akquant/live/_strategy_maps.py)
- [tests/test_broker_dropped_counts_periodic_summary.py](tests/test_broker_dropped_counts_periodic_summary.py)
- [tests/test_broker_event_symbol_filter.py](tests/test_broker_event_symbol_filter.py)
- [tests/test_live_runner.py](tests/test_live_runner.py)
- [tests/test_live_runner_lifecycle.py](tests/test_live_runner_lifecycle.py)
- [tests/test_live_runner_sigterm_stop.py](tests/test_live_runner_sigterm_stop.py)
- [tests/test_symbols_filtering.py](tests/test_symbols_filtering.py)

</details>



## Purpose and Scope
This document provides full technical documentation for AKQuant's live and paper trading subsystem, centered around the top-level `run_live` facade and the internal orchestration engine `LiveRunner`. It covers session initialization, gateway bundles, trading modes (`paper` vs `broker_live`), multi-slot strategy routing, session tagging,收盘宽限 (`day_close_delay`), and robust shutdown/signal handling.

Sources: `python/akquant/live/_facade.py:1-11`, `python/akquant/live/_runner.py:1-12`, `python/akquant/live/__init__.py:1-7`()

---

## 1. The `run_live` Facade

The `run_live` function acts as the public entry point for live and paper trading sessions, providing an ergonomic design symmetric to `run_backtest`. It accepts configuration parameters, normalizes connection arguments and per-strategy risk maps, instantiates `LiveRunner`, and executes the trading loop.

```mermaid
graph TD
    A["User Script"] -->|"run_live(...) python/akquant/live/_facade.py:33-110"| B["normalize_gateway_options python/akquant/live/_gateway_setup.py:22-39"]
    B --> C["LiveRunner python/akquant/live/_runner.py"]
    C -->|"create_gateway_bundle python/akquant/gateway/factory.py"| D["MarketGateway & TraderGateway"]
    C -->|"engine.run() python/akquant/akquant"| E["Rust Engine Core"]
    
    subgraph "Facade and Initialization Space"
        A
        B
        C
    end
    
    subgraph "Gateway and Execution Space"
        D
        E
    end
```
*Figure 1: `run_live` facade data flow and component initialization.*

Sources: `python/akquant/live/_facade.py:33-110`(), `python/akquant/live/_gateway_setup.py:22-39`(), `python/akquant/live/_runner.py:1-50`()

---

## 2. LiveRunner Lifecycle and Architecture

`LiveRunner` manages the complete lifecycle of a live session, from preloading historical bars and establishing broker gateway connections to driving the real-time event loop and executing teardown sequences.

```mermaid
graph TD
    LR_INIT["LiveRunner.__init__ python/akquant/live/_runner.py"] --> LR_PRELOAD["preload_history / preload_bars python/akquant/live/_preload.py"]
    LR_PRELOAD --> LR_GW["start_gateway_thread python/akquant/live/_gateway_setup.py:42-46"]
    LR_GW --> LR_RUN["LiveRunner.run python/akquant/live/_runner.py"]
    LR_RUN --> SIG_GUARD["_termination_signal_guard tests/test_live_runner_sigterm_stop.py:42-47"]
    SIG_GUARD --> ENGINE_RUN["Engine.run python/akquant/akquant"]
    ENGINE_RUN --> TEARDOWN["_on_stop_live_internal tests/test_live_runner_lifecycle.py:145"]

    subgraph "LiveRunner Lifecycle Phase"
        LR_INIT
        LR_PRELOAD
        LR_GW
        LR_RUN
    end

    subgraph "Execution and Teardown Space"
        SIG_GUARD
        ENGINE_RUN
        TEARDOWN
    end
```
*Figure 2: `LiveRunner` execution lifecycle and signal guard orchestration.*

Sources: `python/akquant/live/_runner.py:1-202`(), `python/akquant/live/_gateway_setup.py:42-46`(), `tests/test_live_runner_sigterm_stop.py:33-47`(), `tests/test_live_runner_lifecycle.py:118-147`()

---

## 3. Trading Modes: Paper vs. Broker Live

`run_live` supports two primary operating modes governed by the `trading_mode` parameter:

| Trading Mode | Description | Order Execution Path |
| :--- | :--- | :--- |
| `paper` | Simulated local matching using live incoming market data. | Orders are routed through the local `SimulatedExecutionClient` inside the Rust engine core, bypassing real broker order placement while tracking fills against live ticks/bars. |
| `broker_live` | Direct production routing to the target brokerage. | Orders are routed through `BrokerOrderSubmitter` and sent directly via the `TraderGateway`, with execution reports synced back through `BrokerEventBridge`. |

Sources: `python/akquant/live/_facade.py:61`(), `python/akquant/live/_runner.py:1-150`()

---

## 4. Multi-Slot Strategy Routing and Risk Maps

When running multi-strategy setups via `strategies_by_slot`, strategies are mapped to unique slot identifiers. Per-strategy risk parameters (such as `strategy_max_order_size`, `strategy_max_daily_loss`, and `strategy_risk_budget`) are validated against configured slot IDs using stateless normalization helpers.

| Helper Function | Target Module | Description |
| :--- | :--- | :--- |
| `normalize_strategy_float_map` | `python/akquant/live/_strategy_maps.py:10-24`() | Coerces per-strategy floating-point configurations into `Dict[str, float]`. |
| `normalize_strategy_int_map` | `python/akquant/live/_strategy_maps.py:27-40`() | Coerces per-strategy integer configurations into `Dict[str, int]`. |
| `normalize_strategy_bool_map` | `python/akquant/live/_strategy_maps.py:42-55`() | Coerces per-strategy boolean configurations into `Dict[str, bool]`. |
| `validate_strategy_map_keys` | `python/akquant/live/_strategy_maps.py:57-67`() | Raises `ValueError` if a risk map references strategy IDs outside the configured slots. |

Sources: `python/akquant/live/_strategy_maps.py:10-67`(), `python/akquant/live/_runner.py:84-89`()

---

## 5. Session Tags and Order ID Namespacing

To support multi-tenant or multi-task execution sharing the same brokerage account, `run_live` accepts an optional `session_tag`. This tag prefixes client order IDs (`client_order_id`) to ensure strict isolation of order routing and callbacks.

`_validate_session_tag` enforces strict validation rules at startup without silent coercions:
1. **Non-empty check**: Must not be empty if provided `[python/akquant/live/_runner.py:169-173]()`.
2. **Delimiter safety**: Must not contain `-`, as hyphen serves as the `client_order_id` field separator `[python/akquant/live/_runner.py:174-180]()`.
3. **Character set**: Restricted to alphanumeric characters and underscores (`[A-Za-z0-9_]`) `[python/akquant/live/_runner.py:181-186]()`.
4. **Length constraint**: Must not exceed `_SESSION_TAG_MAX_LEN` (32 characters) to prevent brokerage truncation `[python/akquant/live/_runner.py:187-193]()`.

Sources: `python/akquant/live/_runner.py:119-194`()

---

## 6. Day Close Delay and Shutdown Handling

### `day_close_delay` Validation
Sessions involving exchanges with after-hours clearing or delayed settlement utilize `day_close_delay` (in seconds) to buffer the final session close. `_validate_day_close_delay` verifies that the value is a finite real number between `0` and `86,400` seconds (1 day) and converts it to nanoseconds `[python/akquant/live/_runner.py:139-155]`.

### Robust Shutdown and Signal Guards
To ensure that cleanup routines (such as strategy `on_stop` callbacks, position flattening, and open order cancellations) execute reliably even when interrupted by platform termination signals (`SIGTERM`) or user interruptions (`Ctrl+C`), `LiveRunner` employs `_termination_signal_guard` `[tests/test_live_runner_sigterm_stop.py:33-47]()`.

- **Signal Interception**: Traps `SIGTERM` and converts it into a `KeyboardInterrupt`, routing teardown through the standard exception handling stack `[tests/test_live_runner_sigterm_stop.py:50-64]()`.
- **Idempotent Teardown**: Strategy cleanup is executed via `_on_stop_live_internal`, ensuring `on_stop` runs exactly once and avoids backtest-only data coverage checks that would otherwise raise configuration errors in live environments `[tests/test_live_runner_lifecycle.py:118-166]()`.

Sources: `python/akquant/live/_runner.py:131-155`(), `tests/test_live_runner_sigterm_stop.py:1-104`(), `tests/test_live_runner_lifecycle.py:118-182`()

---

# Page: Gateway Architecture

# Gateway Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/akquant/backtest/tick_input.py](python/akquant/backtest/tick_input.py)
- [python/akquant/gateway/__init__.py](python/akquant/gateway/__init__.py)
- [python/akquant/gateway/brokers/builtins.py](python/akquant/gateway/brokers/builtins.py)
- [python/akquant/gateway/brokers/ctp/adapter.py](python/akquant/gateway/brokers/ctp/adapter.py)
- [python/akquant/gateway/brokers/ctp/native.py](python/akquant/gateway/brokers/ctp/native.py)
- [python/akquant/gateway/brokers/replay/__init__.py](python/akquant/gateway/brokers/replay/__init__.py)
- [python/akquant/gateway/brokers/replay/gateway.py](python/akquant/gateway/brokers/replay/gateway.py)
- [python/akquant/gateway/factory.py](python/akquant/gateway/factory.py)
- [python/akquant/gateway/protocols.py](python/akquant/gateway/protocols.py)
- [src/data/aggregator.rs](src/data/aggregator.rs)
- [tests/test_backtest_tick_aggregate.py](tests/test_backtest_tick_aggregate.py)
- [tests/test_bar_aggregator_live.py](tests/test_bar_aggregator_live.py)
- [tests/test_gateway_builtins_registry.py](tests/test_gateway_builtins_registry.py)
- [tests/test_gateway_ctp_dual_stream.py](tests/test_gateway_ctp_dual_stream.py)
- [tests/test_replay_live_end_to_end.py](tests/test_replay_live_end_to_end.py)
- [tests/test_replay_market_gateway.py](tests/test_replay_market_gateway.py)
- [tests/test_source_trading_day.py](tests/test_source_trading_day.py)
- [tests/test_tick_input.py](tests/test_tick_input.py)

</details>



## Purpose and Scope
This page documents the gateway subsystem of AKQuant (Section 8.2), covering the protocols and adapters that bridge live market and trading venues to the core execution engine. It details the `MarketGateway` and `TraderGateway` protocols [python/akquant/gateway/protocols.py](), the `create_gateway_bundle` factory pattern [python/akquant/gateway/factory.py](), the broker registry and built-in broker integrations (such as CTP, MiniQMT, PTrade) [python/akquant/gateway/brokers/builtins.py](), and the deterministic replay gateway (`ReplayMarketGateway`) [python/akquant/gateway/brokers/replay/gateway.py]().

---

## 1. Gateway Protocols: MarketGateway and TraderGateway

AKQuant abstracts live connectivity using explicit Python `Protocol` definitions, enabling uniform handling of diverse broker APIs [python/akquant/gateway/protocols.py]().

```
+-----------------------------------------------------------------+
|                       LiveRunner Subsystem                      |
+-----------------------------------------------------------------+
                                 |
         +-----------------------+-----------------------+
         |                                               |
         v                                               v
+------------------+                            +------------------+
|  MarketGateway   |                            |  TraderGateway   |
|  - connect()     |                            |  - connect()     |
|  - subscribe()   |                            |  - place_order() |
|  - on_tick()     |                            |  - cancel_order()|
|  - on_bar()      |                            |  - query_account()|
+------------------+                            +------------------+
```
*Diagram: Gateway Protocols Overview*

Sources: `python/akquant/gateway/protocols.py`

### MarketGateway Protocol
The `MarketGateway` protocol manages real-time streaming data feeds. Implementations are responsible for connecting, subscribing/unsubscribing to symbols, and registering data callbacks [python/akquant/gateway/protocols.py:23-57]().
* **Optional Hook (`configure_session_clamp`)**: Gateways that synthesize bars from ticks via `BarAggregator` can implement `configure_session_clamp(resolver, grace_ns)` [python/akquant/gateway/protocols.py:26-33](). This catches late ticks arriving in the close grace period and maps them to the session's closing bar.

### TraderGateway Protocol
The `TraderGateway` protocol handles order lifecycle management, state synchronization, and account queries [python/akquant/gateway/protocols.py:58-127]().
* **Order Placement & Management**: Exposes `place_order(req: UnifiedOrderRequest)` returning a broker order ID, and `cancel_order(broker_order_id)` [python/akquant/gateway/protocols.py:75-81]().
* **Reconciliation Methods**: Includes `sync_open_orders()` (strictly returning working orders in `NEW`, `SUBMITTED`, or `PARTIALLY_FILLED` states) and `sync_today_trades()` [python/akquant/gateway/protocols.py:107-120]().
* **Error Handling Hook (`classify_order_error`)**: Optionally classifies execution exceptions (`RISK_REJECTED` vs `RETRYABLE`) to prevent false-positive rejections during transport timeouts [python/akquant/gateway/protocols.py:61-66]().

Sources: `python/akquant/gateway/protocols.py`

---

## 2. Gateway Bundles and Factory Pattern

To encapsulate market streams, trading capabilities, and metadata into a unified object, AKQuant uses the `GatewayBundle` container and the `create_gateway_bundle` factory [python/akquant/gateway/protocols.py:129-143](), [python/akquant/gateway/factory.py:11-110]().

```
+---------------------------------------------------------------+
|                    create_gateway_bundle()                    |
+---------------------------------------------------------------+
       |                                                 |
       | Single Broker Mode                              | Separate Broker Mode
       v                                                 v
+------------------+                        +-----------------------+
| broker="ctp"     |                        | market_broker="replay"|
|                  |                        | trader_broker="ctp"   |
+------------------+                        +-----------------------+
       |                                                 |
       +-----------------------+-------------------------+
                               |
                               v
                     +-------------------+
                     |   GatewayBundle   |
                     | - market_gateway  |
                     | - trader_gateway  |
                     | - metadata        |
                     | - history_provider|
                     +-------------------+
```
*Diagram: Gateway Factory Routing*

### `create_gateway_bundle` Configuration Options
* **Single Broker Mode**: Passing `broker="ctp"` invokes the registry builder for CTP to supply both market data and trading execution [python/akquant/gateway/factory.py:24-27]().
* **Separate Broker Mode**: Passing `market_broker="replay"` alongside `trader_broker="ctp"` lets users mix single-side adapters (e.g., historical replay for testing with live broker execution) [python/akquant/gateway/factory.py:28-37](). Metadata and history providers are correctly inherited and reconciled from the market bundle [python/akquant/gateway/factory.py:92-110]().

Sources: `python/akquant/gateway/protocols.py`, `python/akquant/gateway/factory.py`

---

## 3. Broker Registry and Built-in Integrations

Built-in brokers are registered into an extensible registry upon initialization via `register_builtin_brokers()` [python/akquant/gateway/brokers/builtins.py:96-101]().

| Broker Key | Market Gateway Class | Trader Gateway Class | Description |
| :--- | :--- | :--- | :--- |
| `"ctp"` | `CTPMarketAdapter` [python/akquant/gateway/brokers/ctp/adapter.py:20]() | `CTPTraderAdapter` [python/akquant/gateway/brokers/ctp/adapter.py:91]() | China Futures (CTP) via `openctp-ctp` |
| `"miniqmt"` | `MiniQMTMarketGateway` [python/akquant/gateway/brokers/miniqmt/stub.py]() | `MiniQMTTraderGateway` [python/akquant/gateway/brokers/miniqmt/stub.py]() | MiniQMT integration stub |
| `"ptrade"` | `PTradeMarketGateway` [python/akquant/gateway/brokers/ptrade/stub.py]() | `PTradeTraderGateway` [python/akquant/gateway/brokers/ptrade/stub.py]() | PTrade integration stub |
| `"replay"` | `ReplayMarketGateway` [python/akquant/gateway/brokers/replay/gateway.py:147]() | `None` | Deterministic event replay gateway |

Sources: `python/akquant/gateway/brokers/builtins.py`

---

## 4. Replay Gateway (`ReplayMarketGateway`)

The replay gateway enables backtesting live system pipelines and paper-trading frameworks using historical `Bar` and `Tick` sequences without requiring a live venue connection [python/akquant/gateway/brokers/replay/gateway.py:1-26]().

```
+---------------------+
| Bars / Ticks / DF   |
+---------------------+
           |
           v
+---------------------+
| _sorted_events()    | ---> Timestamp sorting & date-only rewrite
+---------------------+
           |
           v
+---------------------+
| ReplayMarketGateway |
           |
           |--.pending_events() --> Exposes queue for bounded_event_total
           |--.first_event_ns() --> Anchors trading-day session lifecycle
           v
    Live DataFeed
```
*Diagram: Replay Gateway Event Flow*

### Key Features
* **Global Timestamp Sorting**: Merges bars, ticks, and trading day hints, sorting them by nanosecond timestamp (`_sorted_events`) [python/akquant/gateway/brokers/replay/gateway.py:126-144]().
* **DataFrame Coercion**: Automatically translates Pandas DataFrames via `dataframe_to_bars` with localized timezone support [python/akquant/gateway/brokers/replay/gateway.py:74-101]().
* **Session Lifecycle Integration**: Exposes `first_event_ns()` and `last_event_ns()` so the `LiveRunner` can coordinate pre-open setup and post-trading close sequences identically to backtests [python/akquant/gateway/brokers/replay/gateway.py:182-198]().

Sources: `python/akquant/gateway/brokers/replay/gateway.py`, `tests/test_replay_market_gateway.py`

---

# Page: Broker Runtime and Event Bridge

# Broker Runtime and Event Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/broker_capability_matrix.md](docs/en/advanced/broker_capability_matrix.md)
- [docs/en/advanced/tick_size_alignment.md](docs/en/advanced/tick_size_alignment.md)
- [docs/en/guide/visualization.md](docs/en/guide/visualization.md)
- [docs/zh/advanced/broker_capability_matrix.md](docs/zh/advanced/broker_capability_matrix.md)
- [docs/zh/advanced/tick_size_alignment.md](docs/zh/advanced/tick_size_alignment.md)
- [docs/zh/guide/visualization.md](docs/zh/guide/visualization.md)
- [python/akquant/gateway/broker_event_adapter.py](python/akquant/gateway/broker_event_adapter.py)
- [python/akquant/gateway/broker_event_bridge.py](python/akquant/gateway/broker_event_bridge.py)
- [python/akquant/gateway/broker_recovery.py](python/akquant/gateway/broker_recovery.py)
- [python/akquant/gateway/broker_runtime.py](python/akquant/gateway/broker_runtime.py)
- [python/akquant/gateway/broker_state_cache.py](python/akquant/gateway/broker_state_cache.py)
- [python/akquant/gateway/broker_stats.py](python/akquant/gateway/broker_stats.py)
- [python/akquant/gateway/broker_strategy_api.py](python/akquant/gateway/broker_strategy_api.py)
- [python/akquant/gateway/brokers/__init__.py](python/akquant/gateway/brokers/__init__.py)
- [python/akquant/strategy_events.py](python/akquant/strategy_events.py)
- [python/akquant/strategy_order_events.py](python/akquant/strategy_order_events.py)
- [python/akquant/strategy_stats.py](python/akquant/strategy_stats.py)
- [tests/gateway_contract/test_event_bridge_contract.py](tests/gateway_contract/test_event_bridge_contract.py)
- [tests/test_broker_bridge_adapts_events.py](tests/test_broker_bridge_adapts_events.py)
- [tests/test_broker_bridge_drives_order_groups.py](tests/test_broker_bridge_drives_order_groups.py)
- [tests/test_broker_event_adapter.py](tests/test_broker_event_adapter.py)
- [tests/test_broker_event_adapter_local_id.py](tests/test_broker_event_adapter_local_id.py)
- [tests/test_broker_order_redelivery_dedup.py](tests/test_broker_order_redelivery_dedup.py)
- [tests/test_broker_position_sync.py](tests/test_broker_position_sync.py)
- [tests/test_broker_recovery_cadence.py](tests/test_broker_recovery_cadence.py)
- [tests/test_broker_recovery_error_visibility.py](tests/test_broker_recovery_error_visibility.py)
- [tests/test_broker_seed_baseline.py](tests/test_broker_seed_baseline.py)
- [tests/test_broker_trade_redelivery_dedup.py](tests/test_broker_trade_redelivery_dedup.py)
- [tests/test_broker_trade_stats.py](tests/test_broker_trade_stats.py)
- [tests/test_gateway_broker_state_cache.py](tests/test_gateway_broker_state_cache.py)
- [tests/test_gateway_broker_state_invalidation.py](tests/test_gateway_broker_state_invalidation.py)
- [tests/test_gateway_tif_mapping.py](tests/test_gateway_tif_mapping.py)
- [tests/test_live_runner_broker_bridge.py](tests/test_live_runner_broker_bridge.py)
- [tests/test_live_runner_broker_recovery.py](tests/test_live_runner_broker_recovery.py)
- [tests/test_live_runner_broker_submitter.py](tests/test_live_runner_broker_submitter.py)

</details>



## Purpose and Scope
This section details the broker-live execution subsystem in AKQuant, focusing on `BrokerRuntime`, `BrokerEventBridge`, event adapters, state cache invalidation strategies, deduplication mechanisms, recovery cadences, and session-level trade statistics. This architecture ensures that live/paper trading shares identical event semantics and data models with the backtesting engine.

---

## 1. Broker Runtime Coordination (`BrokerRuntime`)

`BrokerRuntime` acts as the central coordinator for broker-live trading sessions. It aggregates the order submitter (`BrokerOrderSubmitter`), the event bridge (`BrokerEventBridge`), the state recovery manager (`BrokerRecovery`), and session-level trade statistics (`BrokerTradeStats`) [python/akquant/gateway/broker_runtime.py:15-114]().

```mermaid
graph TD
    subgraph "BrokerRuntime Coordination [python/akquant/gateway/broker_runtime.py]"
        BR[BrokerRuntime] --> BEB[BrokerEventBridge]
        BR --> BRV[BrokerRecovery]
        BR --> BOS[BrokerOrderSubmitter]
        BR --> BTS[BrokerTradeStats]
        BR --> BSC[BrokerStateCache]
    end
    
    subgraph "Gateway Layer"
        GW[TraderGateway] -->|Emits Events| BEB
    end

    subgraph "Strategy Layer"
        BTS -->|Records Fills| ST[StrategyStats]
    end

    style BR fill:none,stroke:#000,stroke-width:2px
    style BEB fill:none,stroke:#000,stroke-width:1px
    style BRV fill:none,stroke:#000,stroke-width:1px
    style BOS fill:none,stroke:#000,stroke-width:1px
    style BTS fill:none,stroke:#000,stroke-width:1px
    style BSC fill:none,stroke:#000,stroke-width:1px
    style GW fill:none,stroke:#000,stroke-width:1px
    style ST fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: BrokerRuntime and its associated subsystems.*

Sources: `python/akquant/gateway/broker_runtime.py:15-114]()`

---

## 2. Event Bridge and Deduplication (`BrokerEventBridge`)

`BrokerEventBridge` manages broker event deduplication, state updates, and strategy callback fanout [python/akquant/gateway/broker_event_bridge.py:27-28](). To prevent message storms and redelivery loops during reconnections or recovery phases, it maintains bounded First-In-First-Out (FIFO) deduplication caches:

*   `_seen_trade_ids`: Tracks processed trade IDs across the session to avoid duplicate execution processing [python/akquant/gateway/broker_event_bridge.py:63-65]().
*   `_seen_order_states`: Fingerprints order state updates using status, filled quantity, average fill price, and reject reason (explicitly excluding timestamps to ensure stability against repeated pushes) [python/akquant/gateway/broker_event_bridge.py:67-71](), [python/akquant/gateway/broker_event_bridge.py:127-138]().
*   `_ORDER_STATE_DEDUPE_LIMIT`: Bounded queue limit set to `100000` entries [python/akquant/gateway/broker_event_bridge.py:13]().

```mermaid
graph TD
    GE[QueueEvent] --> CheckTrade{IsTradeEvent?}
    CheckTrade -->|Yes| SeenTrade{TradeID in _seen_trade_ids?}
    SeenTrade -->|Yes| DropTrade[Drop Duplicate Trade]
    SeenTrade -->|No| AddTrade[Add to _seen_trade_ids & Process]
    
    CheckTrade -->|No| CheckOrder{IsOrderEvent?}
    CheckOrder -->|Yes| Fingerprint[Compute _order_state_fingerprint]
    Fingerprint --> SeenOrder{Fingerprint in _seen_order_states?}
    SeenOrder -->|Yes| DropOrder[Drop Duplicate Order State]
    SeenOrder -->|No| AddOrder[Update FIFO & Fanout Callback]
    
    style GE fill:none,stroke:#000,stroke-width:1px
    style CheckTrade fill:none,stroke:#000,stroke-width:1px
    style SeenTrade fill:none,stroke:#000,stroke-width:1px
    style DropTrade fill:none,stroke:#000,stroke-width:1px
    style AddTrade fill:none,stroke:#000,stroke-width:1px
    style CheckOrder fill:none,stroke:#000,stroke-width:1px
    style Fingerprint fill:none,stroke:#000,stroke-width:1px
    style SeenOrder fill:none,stroke:#000,stroke-width:1px
    style DropOrder fill:none,stroke:#000,stroke-width:1px
    style AddOrder fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Event deduplication pipeline in `BrokerEventBridge`.*

Sources: `python/akquant/gateway/broker_event_bridge.py:27-97]`, `python/akquant/gateway/broker_event_bridge.py:127-138]()`

---

## 3. Event Adapters and Mappers (`broker_event_adapter.py`)

To maintain code parity between backtesting and live trading, `broker_event_adapter.py` translates raw broker events (`UnifiedOrderSnapshot`, `UnifiedTrade`) into duck-typed dataclasses (`StrategyOrder`, `StrategyTrade`) that mirror the Rust core `Order` and `Trade` structs [python/akquant/gateway/broker_event_adapter.py:1-5]().

| Adapter Function / Class | Role | Target Type / Enum Mappings |
| :--- | :--- | :--- |
| `map_order_snapshot` [python/akquant/gateway/broker_event_adapter.py:150-156]() | Maps `UnifiedOrderSnapshot` to `StrategyOrder` | `_STATUS_MAP`, `_to_side`, `_to_order_type`, `_to_tif` [python/akquant/gateway/broker_event_adapter.py:69-148]() |
| `StrategyTrade` [python/akquant/gateway/broker_event_adapter.py:51-67]() | Duck-typed trade object matching backtest `Trade` | `OrderSide`, `PositionEffect` |
| `map_local_stop` [python/akquant/gateway/broker_event_adapter.py:197-200]() | Wraps local stop orders as `StrategyOrder` | `LSTOP-*` IDs, `OrderStatus.Submitted` |

Sources: `python/akquant/gateway/broker_event_adapter.py:1-68]`, `python/akquant/gateway/broker_event_adapter.py:150-200]()`

---

## 4. State Cache Invalidation and Delta Tracing (`BrokerStateCache`, `broker_strategy_api.py`)

`BrokerStateCache` caches gateway state while optimizing queries [python/akquant/gateway/broker_state_cache.py:16-17](). Total positions are event-sourced using signed fill deltas, preventing unnecessary round-trips to the broker gateway [python/akquant/gateway/broker_state_cache.py:50-60]().

*   **Position Event-Sourcing**: When a trade fill arrives, `wrap_state_invalidation` applies a signed quantity delta (`Buy` +, `Sell` -) to cached positions without re-querying the broker [python/akquant/gateway/broker_strategy_api.py:103-125]().
*   **Stale Invalidation**: Account balances, available positions, and open orders are marked stale via `invalidate_available()`, `invalidate_account()`, or `invalidate_open_orders()` upon receiving relevant events [python/akquant/gateway/broker_state_cache.py:38-49](), [python/akquant/gateway/broker_strategy_api.py:123-125]().

Sources: `python/akquant/gateway/broker_state_cache.py:16-49]`, `python/akquant/gateway/broker_strategy_api.py:80-148]()`

---

## 5. Recovery Cadence and Error Visibility (`BrokerRecovery`)

`BrokerRecovery` coordinates re-synchronization with broker gateways during startup or after disconnection [python/akquant/gateway/broker_runtime.py:91-100](). 

*   **Recovery Modes**: Configurable via `get_recovery_mode()` to dictate whether trades are replayed or skipped during state re-synchronization [python/akquant/gateway/broker_runtime.py:96-99]().
*   **Error Propagation**: Trapped exceptions during strategy callbacks are forwarded to `strategy.on_error()` through `notify_strategy_error` to ensure high visibility without crashing the underlying dispatcher loop [python/akquant/gateway/broker_runtime.py:94]().

Sources: `python/akquant/gateway/broker_runtime.py:91-100]()`

---

## 6. Broker Trade Statistics (`BrokerTradeStats`, `strategy_stats.py`)

`BrokerTradeStats` computes session-level performance metrics in live trading, matching the analytical depth of backtests [python/akquant/gateway/broker_runtime.py:62-71]() [python/akquant/strategy_stats.py:163-190]().

```python
# Sampling equity from cached account state prior to user on_bar execution
def _feed_broker_stats_equity(strategy: Any, timestamp: int) -> None:
    execution = getattr(strategy, "execution", None)
    stats = getattr(execution, "trade_stats", None)
    if execution is None or stats is None or not getattr(stats, "initialized", False):
        return
    peek = getattr(getattr(execution, "state_cache", None), "account_if_loaded", None)
    if not callable(peek):
        return
    try:
        account = peek()
        equity = getattr(account, "equity", None) if account is not None else None
        if equity is None:
            return
        stats.on_equity(int(timestamp), float(equity))
    except Exception:
        logger.warning("broker_live 统计权益采样失败", exc_info=True)
```

Sources: `python/akquant/strategy_events.py:110-134]`, `python/akquant/gateway/broker_runtime.py:62-71]`, `python/akquant/strategy_stats.py:163-190]()`

---

# Page: Order Submission and Local Stops

# Order Submission and Local Stops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/akquant/gateway/broker_event_mapper.py](python/akquant/gateway/broker_event_mapper.py)
- [python/akquant/gateway/broker_execution.py](python/akquant/gateway/broker_execution.py)
- [python/akquant/gateway/broker_models.py](python/akquant/gateway/broker_models.py)
- [python/akquant/gateway/brokers/miniqmt/stub.py](python/akquant/gateway/brokers/miniqmt/stub.py)
- [python/akquant/gateway/brokers/ptrade/stub.py](python/akquant/gateway/brokers/ptrade/stub.py)
- [python/akquant/gateway/local_stop_book.py](python/akquant/gateway/local_stop_book.py)
- [python/akquant/gateway/order_receipt.py](python/akquant/gateway/order_receipt.py)
- [python/akquant/gateway/order_submitter.py](python/akquant/gateway/order_submitter.py)
- [tests/gateway_contract/test_submitter_contract.py](tests/gateway_contract/test_submitter_contract.py)
- [tests/test_broker_execution_local_stops.py](tests/test_broker_execution_local_stops.py)
- [tests/test_broker_execution_read_path_parity.py](tests/test_broker_execution_read_path_parity.py)
- [tests/test_broker_execution_stop_requeue.py](tests/test_broker_execution_stop_requeue.py)
- [tests/test_execution_broker.py](tests/test_execution_broker.py)
- [tests/test_gateway_broker_models_ext.py](tests/test_gateway_broker_models_ext.py)
- [tests/test_gateway_broker_submitter_readiness.py](tests/test_gateway_broker_submitter_readiness.py)
- [tests/test_gateway_broker_submitter_signature.py](tests/test_gateway_broker_submitter_signature.py)
- [tests/test_gateway_cancel_failure.py](tests/test_gateway_cancel_failure.py)
- [tests/test_gateway_order_submitter_extra.py](tests/test_gateway_order_submitter_extra.py)
- [tests/test_gateway_place_order_failure.py](tests/test_gateway_place_order_failure.py)
- [tests/test_local_stop_book.py](tests/test_local_stop_book.py)
- [tests/test_local_stop_book_threadsafe.py](tests/test_local_stop_book_threadsafe.py)
- [tests/test_local_stop_scenario.py](tests/test_local_stop_scenario.py)
- [tests/test_oco_bracket_broker_live_scenario.py](tests/test_oco_bracket_broker_live_scenario.py)
- [tests/test_order_receipt.py](tests/test_order_receipt.py)
- [tests/test_stop_id_remap_scenario.py](tests/test_stop_id_remap_scenario.py)

</details>



This page documents the live/paper trading subsystem's order submission pipeline, `BrokerOrderSubmitter`, `OrderReceipt`, the broker execution proxy (`BrokerExecution`), the client-side conditional stop engine (`LocalStopBook`), stop identifier remapping, and failure handling semantics under live broker conditions.

---

## 1. BrokerOrderSubmitter and Request Pipeline

The `BrokerOrderSubmitter` class handles the translation of high-level strategy trading requests into unified, normalized broker payloads (`UnifiedOrderRequest`) before dispatching them to the underlying trader gateway (`python/akquant/gateway/order_submitter.py` [python/akquant/gateway/order_submitter.py:1]()).

When a strategy invokes an order method, `BrokerOrderSubmitter` enforces several pre-flight validation steps:
- **Price Tick Alignment**: For stock and fund assets (`_TICK_VALIDATED_ASSET_TYPES`), prices are checked via `_validate_price_tick` to ensure they align with the instrument's minimum tick size (`python/akquant/gateway/order_submitter.py:34-89]()).
- **Extra Field Validation**: Broker-specific extra fields are validated against the declared `capability.broker_extra_fields` (`python/akquant/gateway/broker_models.py:145-158]()).
- **Position Effect & Close Leg Splitting**: Close orders are automatically split into `close_today` and `close_yesterday` legs if the broker supports position details, or handled via `resolve_live_order_legs` when auto-reversal is applied (`python/akquant/gateway/order_submitter.py:118-177]()).

```mermaid
graph TD
    Strategy["Strategy.buy() / sell()"] --> Submitter["BrokerOrderSubmitter.submit_order()"]
    Submitter --> TickCheck["_validate_price_tick()"]
    TickCheck --> LegResolve["resolve_live_order_legs()"]
    LegResolve --> ExtraVal["validate_broker_extra()"]
    ExtraVal --> Gateway["TraderGateway.place_order()"]
    Gateway --> Receipt["OrderReceipt"]
```
*Figure 1: `BrokerOrderSubmitter` execution and validation flow.*

Sources: `python/akquant/gateway/order_submitter.py` [python/akquant/gateway/order_submitter.py:1-181](), `python/akquant/gateway/broker_models.py` [python/akquant/gateway/broker_models.py:145-184]()

---

## 2. OrderReceipt and Multi-Leg Execution

Order submission in live trading returns an `OrderReceipt` object (`python/akquant/gateway/order_receipt.py` [python/akquant/gateway/order_receipt.py:1]()). Unlike simple backtest routines that return a single identifier, real-world broker execution—especially for futures or auto-reversal strategies—may split a single logical instruction into multiple execution legs (e.g., closing today's position, closing yesterday's position, and opening a new position).

Key attributes and structures of `OrderReceipt`:
- `group_id`: The root client order identifier (`client_order_id`) linking all legs of a single submission.
- `order_ids`: A tuple of broker-assigned order IDs (`broker_order_id`) across all generated legs.
- `primary`: The primary order ID (typically the first leg) used for single-leg fallback references.
- `legs`: A collection of `OrderLeg` descriptors capturing individual quantities, position effects, and routing tags.

Sources: `python/akquant/gateway/order_receipt.py` [python/akquant/gateway/order_receipt.py:1](), `tests/test_execution_broker.py` [tests/test_execution_broker.py:93-136]()

---

## 3. Broker Execution Path (`BrokerExecution`)

`BrokerExecution` serves as the live execution runtime proxy bound to a strategy instance (`python/akquant/gateway/broker_execution.py` [python/akquant/gateway/broker_execution.py:28-48]()). It bridges strategy trading queries and execution requests to the live infrastructure:
- **State Reads**: Position and account queries are routed directly through `BrokerStateCache` for high-performance non-blocking reads (`python/akquant/gateway/broker_execution.py:58-164]()).
- **Order Routing**: Standard orders are passed to `submitter`, while conditional and stop orders are intercepted locally (`python/akquant/gateway/broker_execution.py:165-190]()).
- **Unsupported Backtest Properties**: Methods like `hold_bar()` return safe defaults (e.g., `0` with a one-time warning) since live brokers do not natively track bar duration metrics (`python/akquant/gateway/broker_execution.py:94-106]()).

Sources: `python/akquant/gateway/broker_execution.py` [python/akquant/gateway/broker_execution.py:28-190]()

---

## 4. LocalStopBook and Conditional Orders

Because live broker gateways often lack native support for advanced conditional, trailing, or bracket stops—or require proprietary API structures—AKQuant implements a client-side execution book named `LocalStopBook` (`python/akquant/gateway/local_stop_book.py` [python/akquant/gateway/local_stop_book.py:58-65]()).

```mermaid
graph TD
    Submit["BrokerExecution.submit_order()"] --> IsStop{"is_stop_order_type()?"}
    IsStop -- Yes --> Register["LocalStopBook.register()"]
    Register --> ReturnReceipt["OrderReceipt (LSTOP-*)"]
    IsStop -- No --> Dispatch["BrokerOrderSubmitter.submit_order()"]
    
    BarHook["_drive_local_stops()"] --> Check["LocalStopBook.check()"]
    Check --> Trail["_update_trailing()"]
    Trail --> Trigger{"_is_triggered()?"}
    Trigger -- Yes --> Remove["Pop & Set Status = Triggered"]
    Remove --> SubmitUnderlying["BrokerExecution.submit_order (Market/Limit)"]
```
*Figure 2: `LocalStopBook` interception, trailing update, and trigger dispatch flow.*

When an order containing `trigger_price`, `trail_offset`, or a stop-type `order_type` is submitted, `BrokerExecution` intercepts it and registers a `LocalStopOrder` in the `LocalStopBook` instead of forwarding it immediately to the broker (`python/akquant/gateway/broker_execution.py:176-184]()):
- **Trailing Updates**: During each price update (`check`), trailing stops dynamically update their reference prices and trigger thresholds using high/low bounds (`python/akquant/gateway/local_stop_book.py:123-154]()).
- **Trigger Evaluation**: If the market price breaches the trigger condition, the stop order is removed from the book and converted into an underlying `Market` or `Limit` order (`python/akquant/gateway/local_stop_book.py:84-122](), `python/akquant/gateway/local_stop_book.py:49-55]()).

Sources: `python/akquant/gateway/local_stop_book.py` [python/akquant/gateway/local_stop_book.py:1-153](), `python/akquant/gateway/broker_execution.py` [python/akquant/gateway/broker_execution.py:165-184]()

---

## 5. Stop ID Remapping and Retry/Cancel Failure Handling

When a local stop order triggers and submits its underlying order to the broker, the system performs ID remapping and error resilience management:

- **ID Remapping**: The local temporary identifier (prefixed with `LSTOP-`) is remapped to the broker-assigned order ID (`broker_order_id`) returned by the gateway. Callbacks like `record_stop_remap` register this mapping for upstream tracking (`tests/test_broker_execution_stop_requeue.py` [tests/test_broker_execution_stop_requeue.py:65-83]()).
- **Retry Cadence on Failure**: If submitting a triggered stop order fails due to a retryable network or broker exception, the order enters a retry loop up to `MAX_STOP_SUBMIT_ATTEMPTS` (`python/akquant/gateway/broker_execution.py:25]()`, `tests/test_broker_execution_stop_requeue.py` [tests/test_broker_execution_stop_requeue.py:86-106]()).
- **Cancel and Reject Handling**: 
  - Definite rejections trigger `on_reject` callbacks without throwing unhandled exceptions through strategy threads (`tests/test_gateway_place_order_failure.py` [tests/test_gateway_place_order_failure.py:80-92]()).
  - Unknown states (e.g., read timeouts where transmission status is uncertain) prevent automatic re-queueing to eliminate the risk of duplicate live orders (`tests/test_broker_execution_stop_requeue.py` [tests/test_broker_execution_stop_requeue.py:176-197]()).

Sources: `tests/test_broker_execution_stop_requeue.py` [tests/test_broker_execution_stop_requeue.py:1-216](), `tests/test_gateway_place_order_failure.py` [tests/test_gateway_place_order_failure.py:1-202]()

---

# Page: History Preload and Adding a Broker

# History Preload and Adding a Broker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/zh/advanced/adding_a_broker.md](docs/zh/advanced/adding_a_broker.md)
- [examples/38_live_functional_strategy_demo.py](examples/38_live_functional_strategy_demo.py)
- [examples/39_live_broker_submit_order_demo.py](examples/39_live_broker_submit_order_demo.py)
- [examples/41_live_multi_slot_orchestration_demo.py](examples/41_live_multi_slot_orchestration_demo.py)
- [examples/42_live_broker_event_audit_demo.py](examples/42_live_broker_event_audit_demo.py)
- [examples/73_lwc_live_indicators.py](examples/73_lwc_live_indicators.py)
- [python/akquant/indicator_identity.py](python/akquant/indicator_identity.py)
- [python/akquant/live/_preload.py](python/akquant/live/_preload.py)
- [python/akquant/lwc/_indicators.py](python/akquant/lwc/_indicators.py)
- [tests/test_broker_event_task_isolation.py](tests/test_broker_event_task_isolation.py)
- [tests/test_indicator_owner_identity.py](tests/test_indicator_owner_identity.py)
- [tests/test_live_preload_normalize.py](tests/test_live_preload_normalize.py)
- [tests/test_live_preload_runner.py](tests/test_live_preload_runner.py)
- [tests/test_live_runner_broker_readiness.py](tests/test_live_runner_broker_readiness.py)
- [tests/test_lwc_indicators.py](tests/test_lwc_indicators.py)

</details>



## Purpose and Scope
This page covers two core extension and initialization subsystems in AKQuant:
1. **History Preload (`preload_history`)**: The warm-up mechanism that feeds historical bars into a live or paper trading session before real-time streaming begins, ensuring indicators and rolling windows are fully primed without driving live order execution `[python/akquant/live/_preload.py:1-5]`, `[tests/test_live_preload_runner.py:1-6]`.
2. **Custom Broker Adapter Integration**: The step-by-step plugin architecture for registering a custom trading gateway, declaring execution capabilities via the capability matrix, and managing error classification and order lifecycle mappings `[docs/zh/advanced/adding_a_broker.md:1-10]`.

---

## 1. History Preload (`preload_history`) Architecture

When starting a live session via `run_live()`, strategies often require historical context to compute technical indicators (e.g., Moving Averages, RSI) immediately upon receiving the first real-time bar. The `preload_history` parameter accepts a `pd.DataFrame`, a `dict[str, pd.DataFrame]`, or a `list[Bar]` to initialize the session history `[python/akquant/live/_preload.py:25-26]`.

### Normalization and Validation Stages
The preload subsystem (`python/akquant/live/_preload.py`) operates as a pure functional pipeline before data is bound to the `LiveRunner`:
- **Column Resolution**: `_require_columns()` ensures required price and volume fields (`open`, `high`, `low`, `close`, `volume`) exist, supporting English, Chinese, and case-insensitive aliases via `COLUMN_ALIASES` `[python/akquant/live/_preload.py:99-114]`.
- **Unified Bar Conversion**: `_to_bars()` converts DataFrames, dictionaries, or lists of `Bar` objects into a standardized `list[Bar]` using `dataframe_to_arrays()` and `from_arrays()` `[python/akquant/live/_preload.py:116-152]`.
- **Timestamp Sanity Checking**: `_warn_invalid_timestamps()` inspects timestamps against a lower bound (`_MIN_SANE_TIMESTAMP_NS = 100_000_000_000_000_000`), warning if integer columns (such as seconds or milliseconds) were mistakenly parsed as nanoseconds `[python/akquant/live/_preload.py:29-84]`.
- **Symbol Filtering**: `_filter_symbols()` retains only instruments present in the active live subscription list (`allowed_symbols`), raising a `ValueError` with troubleshooting hints if no symbols match (such as leading-zero truncation issues in pandas CSV readers) `[python/akquant/live/_preload.py:154-179]`.
- **Future Clipping**: `_clip_future()` discards any historical bars occurring at or after the session start timestamp to prevent look-ahead bias `[python/akquant/live/_preload.py:181-186]`.

```mermaid
graph TD
    A["PreloadInput"] --> B["_to_bars"]
    B --> C["_require_columns"]
    C --> D["_warn_invalid_timestamps"]
    D --> E["_filter_symbols"]
    F["session_start_ns"] --> G["_clip_future"]
    E --> G
    G --> H["PreloadResult"]

    sub: "Code Entities"
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[python/akquant/live/_preload.py:1-186]`, `[tests/test_live_preload_normalize.py:1-50]()`

---

## 2. Data Flow & Execution Sequence for Preload

The following diagram illustrates how historical warm-up data flows through normalization and enters the live engine framework without triggering execution callbacks.

```mermaid
sequenceDiagram
    participant User as "UserCode"
    participant RL as "run_live"
    participant NP as "normalize_preload_history"
    participant TB as "_to_bars"
    participant ENG as "Engine"

    User->>RL: "run_live(preload_history=frame)"
    RL->>NP: "normalize_preload_history(preload, allowed, start_ns)"
    NP->>TB: "_to_bars(preload, tz)"
    TB-->>NP: "list[Bar]"
    NP->>NP: "_warn_invalid_timestamps()"
    NP->>NP: "_filter_symbols()"
    NP->>NP: "_clip_future()"
    NP-->>RL: "PreloadResult(bars, frames, depth, last_timestamp_ns)"
    RL->>ENG: "Warm-up HistoryBuffer & Indicators"
    Note over ENG: "Indicators replay history with phase='preload'<br/>on_bar callbacks are NOT driven here"
```

Sources: `[python/akquant/live/_preload.py:1-186]`, `[tests/test_live_preload_runner.py:116-170]()`

---

## 3. Broker Adapter Gateway Contract

To integrate a custom broker into AKQuant without modifying core gateway logic, developers implement a five-step plugin contract `[docs/zh/advanced/adding_a_broker.md:1-22]`:

1. **Builder Function**: Create a callable matching the standard gateway builder signature and register it using `register_broker(name, builder)` `[docs/zh/advanced/adding_a_broker.md:23-47]`:
   ```python
   def builder(
       feed: DataFeed,
       symbols: Sequence[str],
       use_aggregator: bool,
       **kwargs: Any,
   ) -> GatewayBundle:
       ...
   ```
2. **Capability Declaration (`BrokerCapability`)**: Declare execution parameters, broker-specific order fields (`broker_extra_fields`), and feature flags (`features`) `[docs/zh/advanced/adding_a_broker.md:48-74]`.
3. **Inherit `TraderGatewayBase`**: Subclass `TraderGatewayBase` to inherit boilerplate connection management, callback bindings, and ID bookkeeping `[docs/zh/advanced/adding_a_broker.md:75-100]`.
4. **Order Routing and Mapping**: Implement `place_order()` by routing assets based on `req.asset_type`, extracting custom fields from `req.extra`, and recording order ID mappings `[docs/zh/advanced/adding_a_broker.md:141-153]`.
5. **Pure Trading Broker Configuration**: For execution-only brokers, return a `GatewayBundle` with `market_gateway=None`, allowing AKQuant's existing `DataFeed` to handle market data `[docs/zh/advanced/adding_a_broker.md:154-167]`.

Sources: `[docs/zh/advanced/adding_a_broker.md:1-167]`

---

## 4. Capability Matrix (`BrokerCapability`) and Error Classification

The execution boundaries and error semantics of a custom broker are defined through capability data classes and exception handlers.

### `BrokerCapability` Structure
- `broker_extra_fields`: A tuple of allowed custom strings passed via `submit_order(..., extra={...})`. Unregistered keys fail validation via `validate_broker_extra` `[docs/zh/advanced/adding_a_broker.md:52-56]`.
- `features`: An open frozenset of capability flags (e.g., `frozenset({"supports_stop_limit"})`) for strategy-side feature detection `[docs/zh/advanced/adding_a_broker.md:57-58]`.

### Error Classification (`classify_order_error`)
Brokers can implement `classify_order_error(exc: BaseException) -> UnifiedErrorType` to distinguish between definite rejections (e.g., insufficient funds, invalid tick size) and transport-level ambiguity (timeouts, connection drops) `[docs/zh/advanced/adding_a_broker.md:102-136]`:
- **`NON_RETRYABLE` / `RISK_REJECTED`**: Triggers explicit order rejections (`on_reject`) `[docs/zh/advanced/adding_a_broker.md:137-139]`.
- **`RETRYABLE` (Conservative Default)**: Treats order state as unknown, preventing the framework from falsely reporting a rejection when a packet may have reached the exchange `[docs/zh/advanced/adding_a_broker.md:109-121]`.

Sources: `[docs/zh/advanced/adding_a_broker.md:48-139]`

---

## 5. Order Routing and Status State Machine

When submitting orders through `place_order(req)`, adapters must maintain tracking mappings and correctly categorize order statuses.

### Order ID Bookkeeping
- **Submission**: Use `self.record_broker_order(broker_order_id, req.client_order_id)` to link broker references with client IDs `[docs/zh/advanced/adding_a_broker.md:148-150]`.
- **Callbacks**: Retrieve client order IDs via `self.client_order_id_for(broker_order_id)` when receiving execution reports and dispatch standardized objects through `self._emit_order()` or `self._emit_trade()` `[docs/zh/advanced/adding_a_broker.md:150-153]`.

### Status Mapping Guardrails
OrderStatus values are split into **Active** (`New`, `Submitted`, `PartiallyFilled`) and **Terminal** (`Filled`, `Cancelled`, `Rejected`, `Expired`) categories `[docs/zh/advanced/adding_a_broker.md:169-177]`:
1. **Active Fallback**: Unrecognized exchange status codes should fall back to non-terminal active states while logging a warning `[docs/zh/advanced/adding_a_broker.md:185-189]`.
2. **Fills via Quantity**: Do not rely solely on `status == Filled` for partial fills or IOC orders; always verify `filled_quantity` `[docs/zh/advanced/adding_a_broker.md:190-192]`.
3. **Vendor Mappings**: Avoid reusing CTP single-character status codes (`0`, `5`) for non-CTP gateways (such as Hundsun APIs), as numeric mappings frequently conflict `[docs/zh/advanced/adding_a_broker.md:193-196]`.

Sources: `[docs/zh/advanced/adding_a_broker.md:141-196]`

---

## 6. Architecture Diagram for Custom Broker Integration

The relationship between user strategy calls, gateway bundles, broker runtimes, and underlying broker adapters is mapped below.

```mermaid
graph TD
    A["StrategyContext"] -->|submit_order| B["BrokerOrderSubmitter"]
    B -->|UnifiedOrderRequest| C["TraderGatewayBase"]
    C -->|place_order| D["CustomBrokerAdapter"]
    D -->|Broker API| E["ExchangeGateway"]
    
    sub: "Code Entities"
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[docs/zh/advanced/adding_a_broker.md:23-153]`, `[tests/test_live_runner_broker_readiness.py:1-157]`

---

# Page: Visualization and Reporting

# Visualization and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/74_indicator_scripts.py](examples/74_indicator_scripts.py)
- [python/akquant/backtest/_viz.py](python/akquant/backtest/_viz.py)
- [python/akquant/chart/__init__.py](python/akquant/chart/__init__.py)
- [python/akquant/chart/_normalize.py](python/akquant/chart/_normalize.py)
- [python/akquant/chart/d3kline.py](python/akquant/chart/d3kline.py)
- [python/akquant/lwc/_drawings.py](python/akquant/lwc/_drawings.py)
- [python/akquant/lwc/_payload.py](python/akquant/lwc/_payload.py)
- [python/akquant/lwc/_template.py](python/akquant/lwc/_template.py)
- [python/akquant/lwc/review.py](python/akquant/lwc/review.py)
- [python/akquant/plot/indicator.py](python/akquant/plot/indicator.py)
- [scripts/check_docs_api_examples.py](scripts/check_docs_api_examples.py)
- [tests/test_chart_d3kline.py](tests/test_chart_d3kline.py)
- [tests/test_chart_normalize.py](tests/test_chart_normalize.py)
- [tests/test_indicator_dual_stream.py](tests/test_indicator_dual_stream.py)
- [tests/test_lwc_drawings.py](tests/test_lwc_drawings.py)
- [tests/test_lwc_review.py](tests/test_lwc_review.py)
- [tests/test_viz_namespace.py](tests/test_viz_namespace.py)

</details>



The purpose of this page is to provide a high-level overview of `akquant`'s visualization, reporting, charting, drawing, and indicator streaming capabilities. The framework aggregates these features under the `result.viz` namespace and specialized modules such as `akquant.lwc` and `akquant.chart`, keeping heavy plotting dependencies optional via lazy imports [python/akquant/backtest/_viz.py:1-10](), [python/akquant/chart/__init__.py:1-6]().

For deep technical details, implementation specifics, and template assets, please refer to the child pages:
- [Reports and Dashboards](#9.1)
- [Lightweight Charts Review](#9.2)
- [Drawing API and Indicator Streaming](#9.3)

---

```mermaid
graph TD
    A["BacktestResult"] --> B["VizNamespace"]
    B --> C["plot_dashboard"]
    B --> D["plot_indicators"]
    B --> E["plot_report"]
    B --> F["quantstats"]
    B --> G["plot_kline_review"]
    
    subgraph "Code Entity Space"
    B["python/akquant/backtest/_viz.py: VizNamespace"]
    G["python/akquant/lwc/review.py: plot_kline_review"]
    end
```
*Figure 1: Visualization Architecture Namespace Mapping*

Sources: [python/akquant/backtest/_viz.py:22-30](), [python/akquant/lwc/review.py:30-43]()

---

## 9.1 Reports and Dashboards

The `VizNamespace` class serves as the unified entry point for all post-backtest reporting, exposed directly on `BacktestResult` instances via `result.viz` [python/akquant/backtest/_viz.py:22-30](). It provides methods to generate interactive Plotly dashboards, multi-panel indicator history charts, native static HTML reports optimized for Chinese market conventions and audit trails, and industry-standard QuantStats layout reports [python/akquant/backtest/_viz.py:39-192]().

Each reporting method manages its own lazy import checks, printing informative installation hints if optional dependencies like `plotly` or `quantstats` are missing [python/akquant/backtest/_viz.py:50-57](), [python/akquant/backtest/_viz.py:175-182](). For detailed documentation on report builders, benchmark alignment, and custom metrics, see [Reports and Dashboards](#9.1).

Sources: [python/akquant/backtest/_viz.py:22-192]()

---

## 9.2 Lightweight Charts Review

The `akquant.lwc` module provides offline, self-contained interactive candlestick reviews powered by TradingView's Lightweight Charts library [python/akquant/lwc/review.py:30-43](). By combining `BacktestResult` trade records with OHLCV market data via `build_review_payload()`, the module produces clean JSON payloads containing candles, volume histograms with directional flags, trade execution markers, and strategy drawings [python/akquant/lwc/_payload.py:1-80](), [python/akquant/lwc/_payload.py:123-165]().

The rendering pipeline escapes HTML titles and sanitizes JSON strings to prevent script injection vulnerabilities while supporting dynamic light/dark theme toggling without DOM reconstruction [python/akquant/lwc/_template.py:1-10](), [python/akquant/lwc/_template.py:102-104](). For detailed instructions on template configuration, payload structure, and the `review()` workflow, see [Lightweight Charts Review](#9.2).

---

```mermaid
graph TD
    A["BacktestResult"] --> B["build_review_payload"]
    C["MarketDataDataFrame"] --> B
    B --> D["_template.py render_review_html"]
    D --> E["plot_kline_review HTML File"]
    
    subgraph "Code Entity Space"
    B["python/akquant/lwc/_payload.py: build_review_payload"]
    D["python/akquant/lwc/_template.py: render_review_html"]
    E["python/akquant/lwc/review.py: plot_kline_review"]
    end
```
*Figure 2: LWC Review Pipeline Mapping*

Sources: [python/akquant/lwc/_payload.py:191-192](), [python/akquant/lwc/_template.py:1-10](), [python/akquant/lwc/review.py:30-43]()

Sources: [python/akquant/lwc/_payload.py:1-192](), [python/akquant/lwc/_template.py:1-104](), [python/akquant/lwc/review.py:30-91]()

---

## 9.3 Drawing API and Indicator Streaming

Strategies can visually annotate charts during execution using the `self.draw` primitive namespace [tests/test_lwc_drawings.py:65-68](). Supported geometric primitives include lines, boxes, labels, polylines, Fibonacci retracement levels, and 9-grid HTML tables [python/akquant/chart/_drawing.py:8-32](). 

The `akquant.chart` module acts as the single source of truth for stateless normalization—converting pane identifiers into integer row indices, standardizing render types, and mapping timestamps to epoch milliseconds [python/akquant/chart/_normalize.py:1-18](). These normalized drawing objects and indicator streams are processed by `to_lwc_drawings()` for alignment against bar indexes [python/akquant/lwc/_drawings.py:68-75](). For complete documentation on drawing primitives, validation rules, and real-time streaming sinks, see [Drawing API and Indicator Streaming](#9.3).

Sources: [python/akquant/chart/__init__.py:1-32](), [python/akquant/chart/_normalize.py:1-128](), [python/akquant/lwc/_drawings.py:68-141]()

---

# Page: Reports and Dashboards

# Reports and Dashboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/analysis.md](docs/en/guide/analysis.md)
- [docs/en/start/quickstart.md](docs/en/start/quickstart.md)
- [docs/zh/guide/analysis.md](docs/zh/guide/analysis.md)
- [docs/zh/start/quickstart.md](docs/zh/start/quickstart.md)
- [python/akquant/analysis/benchmark.py](python/akquant/analysis/benchmark.py)
- [python/akquant/backtest/merge.py](python/akquant/backtest/merge.py)
- [python/akquant/backtest/result.py](python/akquant/backtest/result.py)
- [python/akquant/indicator_recording.py](python/akquant/indicator_recording.py)
- [python/akquant/plot/dashboard.py](python/akquant/plot/dashboard.py)
- [python/akquant/plot/report.py](python/akquant/plot/report.py)
- [tests/test_indicator_recording.py](tests/test_indicator_recording.py)
- [tests/test_merge_results.py](tests/test_merge_results.py)
- [tests/test_report_helpers.py](tests/test_report_helpers.py)
- [tests/test_report_plot_extensions.py](tests/test_report_plot_extensions.py)

</details>



## Purpose and Scope
This section documents the visualization, reporting, and benchmark analysis subsystems in AKQuant, anchored around the `BacktestResult` class and its visualization namespace (`result.viz`) [python/akquant/backtest/result.py:16-18](). It covers HTML report generation [python/akquant/plot/report.py:1-44](), structured benchmark analysis [python/akquant/analysis/benchmark.py:1-12](), multi-pane interactive dashboards, specialized distribution/rolling metric plots, and multi-phase result merging [python/akquant/backtest/merge.py:1-28]().

---

## 1. Visualization Namespace and HTML Report Generator

The `BacktestResult` instance exposes a visualization namespace via `result.viz` (implemented as `VizNamespace`), which acts as the entry point for plotting and generating standalone HTML reports [python/akquant/backtest/result.py:16-18](), [python/akquant/plot/report.py:1-44]().

The primary entry point is `result.viz.report()`, which aggregates equity curves, drawdown series, monthly return heatmaps, trade distributions, and optional benchmark comparisons into a single self-contained HTML file utilizing Plotly (`https://cdn.plot.ly/plotly-2.35.2.min.js`) [python/akquant/plot/report.py:102-110]().

### Report Generation Flow

```mermaid
graph TD
    A["BacktestResult"] --> B["VizNamespace.report()"]
    B --> C["resolve_equity_curve()"]
    B --> D["_build_benchmark_analysis()"]
    C --> E["HTML_TEMPLATE"]
    D --> E
    E --> F["Standalone HTML Report"]
```
*Sources: `python/akquant/backtest/result.py:16-18`, `python/akquant/plot/report.py:1-44`, `python/akquant/analysis/benchmark.py:128-136`*

The generator injects embedded SVGs (`AKQUANT_ICON_SVG` and `AKQUANT_LOGO_SVG`) [python/akquant/plot/report.py:48-100](), applies color variables aligned with Chinese market conventions (red for gains, green for losses via `--up-color` and `--down-color`) [python/akquant/plot/report.py:119-122](), and supports formatting options such as `compact_currency` (formatting large currency figures in K/M/B notation) and `curve_freq` (`"D"` for end-of-day points or `"raw"` for high-frequency ticks/bars) [docs/en/guide/analysis.md:15-33]().

### Sources
- `python/akquant/backtest/result.py:16-18`
- `python/akquant/plot/report.py:1-122`
- `docs/en/guide/analysis.md:1-33`

---

## 2. Structured Benchmark Analysis API

For programmatic workflows, web frontends, and CI/CD pipelines, AKQuant provides `result.benchmark_analysis()` and its backing module `akquant.analysis.benchmark` [python/akquant/analysis/benchmark.py:1-12](), [docs/en/guide/analysis.md:35-62]().

### Benchmark Alignment and Calculation Pipeline

```mermaid
graph TD
    A["benchmark_returns: pd.Series"] --> B["normalize_returns_series_with_reason()"]
    C["BacktestResult.equity_curve"] --> D["daily_last_by_trading_day()"]
    B --> E["build_benchmark_analysis()"]
    D --> E
    E --> F["summary: Relative Metrics"]
    E --> G["series: Aligned Daily Time Series"]
    E --> H["meta: Sample Count & Date Range"]
```
*Sources: `python/akquant/analysis/benchmark.py:81-95`, `python/akquant/analysis/benchmark.py:157-165`, `docs/en/guide/analysis.md:35-62`*

The structured return contract guarantees precise types and unit conventions across backtests and external consumers [docs/en/guide/analysis.md:63-81]():
* **`summary`**: Aggregated relative metrics (`total_excess`, `annual_excess`, `tracking_error`, `alpha`, `information_ratio`, `beta`). All return-based metrics are returned as **Decimals (Ratios)**, whereas dimensionless metrics (`beta`, `information_ratio`) are unscaled floats.
* **`series`**: Aligned daily time series containing `strategy_return`, `benchmark_return`, `excess_return`, and cumulative return variants.
* **`meta`**: Sample counts and effective date ranges.
* **`reason`**: Diagnostic string populated when the benchmark series is invalid or unalignable.

Users can also persist benchmark analysis artifacts directly via `result.export_benchmark_analysis()` [docs/en/guide/analysis.md:85-91]().

### Sources
- `python/akquant/analysis/benchmark.py:1-194`
- `docs/en/guide/analysis.md:35-92`

---

## 3. Interactive Dashboards and Specialized Plots

Beyond the consolidated HTML report, the `akquant.plot` namespace exposes granular visualization functions for dedicated analysis [docs/en/guide/analysis.md:108-124]():
* `plot_dashboard(result)`: Renders a multi-panel dashboard combining equity curves, drawdown depths, and monthly return heatmaps [python/akquant/plot/dashboard.py](), [docs/en/guide/analysis.md:115-116]().
* `plot_trades_distribution(result.trades_df)`: Analyzes trade returns and distribution patterns [docs/en/guide/analysis.md:118-119]().
* `plot_pnl_vs_duration(result.trades_df)`: Evaluates trade profitability against holding duration [docs/en/guide/analysis.md:121-122]().
* `plot_rolling_metrics(result)`: Tracks rolling Sharpe and volatility metrics over time [tests/test_report_plot_extensions.py:17]().

### Intraday Adaptation and Performance
When handling high-frequency intraday datasets, the plotting engine applies automatic optimizations:
* **Smart Downsampling**: Automatically switches to WebGL rendering (`Scattergl`) when point counts exceed 10,000 [docs/en/guide/analysis.md:103-104]().
* **Adaptive X-Axis**: Automatically reformats timestamp labels to prevent overlap (`%Y-%m-%d %H:%M`) [docs/en/guide/analysis.md:105-106]().
* **Adaptive Duration Units**: Dynamically scales duration measurements (Days, Hours, or Minutes) based on the strategy's average holding period [docs/en/guide/analysis.md:107]().

### Sources
- `python/akquant/plot/report.py:33-44`
- `tests/test_report_plot_extensions.py:11-18`
- `docs/en/guide/analysis.md:102-124`

---

## 4. Performance Metrics and Quantstats-Style Statistics

`BacktestResult` computes over 60 quantitative performance statistics, exposing them via `result.metrics_df` or directly when printing the result object [docs/en/guide/analysis.md:1-145](), [docs/zh/guide/analysis.md:1-65]().

The metrics span several analytical categories:
1. **Return Statistics**: `total_return_pct`, `annualized_return`, `daily_returns` [python/akquant/backtest/result.py:147-166]().
2. **Risk & Drawdown**: `volatility`, `max_drawdown`, `max_drawdown_pct`, `ulcer_index`, `var_95`, `var_99`, `cvar_95`, `cvar_99` [docs/en/guide/analysis.md:142-148]().
3. **Risk-Adjusted Ratios**: `sharpe_ratio`, `sortino_ratio`, `calmar_ratio`, `upi`, `sqn` [docs/en/guide/analysis.md:136-152]().
4. **Trade Execution Statistics**: `win_rate`, `profit_factor`, `closed_trade_count`, `exposure_time_pct`, `kelly_criterion` [docs/en/guide/analysis.md:133-152]().

Curves such as `equity_curve`, `cash_curve`, and `margin_curve` are exposed as timezone-aware `pandas.Series` indexed by datetime [python/akquant/backtest/result.py:93-109](), [python/akquant/backtest/result.py:182-194]() alongside daily aggregated equivalents (`equity_curve_daily`, etc.).

### Sources
- `python/akquant/backtest/result.py:93-194`
- `docs/en/guide/analysis.md:1-145`
- `docs/zh/guide/analysis.md:1-98`

---

## 5. Multi-Phase Result Merging (`merge_results`)

When strategies are executed across segmented checkpoints using `run_from_checkpoint()`, each segment returns an independent `BacktestResult` [python/akquant/backtest/merge.py:1-12](). 

The `merge_results()` function stitches multiple backtest segments into a unified `MergedResult` object [python/akquant/backtest/merge.py:28-42](), [tests/test_merge_results.py:80-86]().

```mermaid
graph TD
    A["Segment 1: BacktestResult"] --> C["merge_results()"]
    B["Segment 2: BacktestResult"] --> C["merge_results()"]
    C --> D["_concat_curve()"]
    C --> E["_concat_frame()"]
    D --> F["MergedResult.equity_curve"]
    E --> G["MergedResult.trades_df"]
    F --> H["_compute_core_metrics()"]
    H --> I["MergedResult.metrics_df"]
```
*Sources: `python/akquant/backtest/merge.py:33-83`, `tests/test_merge_results.py:80-86`*

`MergedResult` enforces chronological sorting, boundary deduplication [python/akquant/backtest/merge.py:33-62](), and recomputes core metrics (`_compute_core_metrics`) from the spliced equity curve and trade logs to align with Rust execution engine conventions [python/akquant/backtest/merge.py:65-176](), [tests/test_merge_results.py:114-128]().

### Sources
- `python/akquant/backtest/merge.py:1-182`
- `tests/test_merge_results.py:1-200`

---

# Page: Lightweight Charts Review

# Lightweight Charts Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/74_indicator_scripts.py](examples/74_indicator_scripts.py)
- [python/akquant/backtest/_viz.py](python/akquant/backtest/_viz.py)
- [python/akquant/chart/__init__.py](python/akquant/chart/__init__.py)
- [python/akquant/chart/_normalize.py](python/akquant/chart/_normalize.py)
- [python/akquant/chart/d3kline.py](python/akquant/chart/d3kline.py)
- [python/akquant/lwc/_drawings.py](python/akquant/lwc/_drawings.py)
- [python/akquant/lwc/_payload.py](python/akquant/lwc/_payload.py)
- [python/akquant/lwc/_template.py](python/akquant/lwc/_template.py)
- [python/akquant/lwc/review.py](python/akquant/lwc/review.py)
- [python/akquant/plot/indicator.py](python/akquant/plot/indicator.py)
- [scripts/check_docs_api_examples.py](scripts/check_docs_api_examples.py)
- [tests/test_chart_d3kline.py](tests/test_chart_d3kline.py)
- [tests/test_chart_normalize.py](tests/test_chart_normalize.py)
- [tests/test_indicator_dual_stream.py](tests/test_indicator_dual_stream.py)
- [tests/test_lwc_drawings.py](tests/test_lwc_drawings.py)
- [tests/test_lwc_review.py](tests/test_lwc_review.py)
- [tests/test_viz_namespace.py](tests/test_viz_namespace.py)

</details>



## Purpose and Scope

This page documents the `akquant.lwc` module, which provides offline, self-contained, interactive candlestick charting and trade review capabilities powered by Lightweight Charts v5. It covers payload generation (`build_review_payload`), HTML template rendering (`render_review_html`), the visualization facade (`plot_kline_review` and `VizNamespace.review`), drawing coordinate mapping (`to_lwc_drawings`), and shared chart normalization.

Sources: `python/akquant/lwc/_payload.py:1-10`, `python/akquant/lwc/review.py:1-15`, `python/akquant/lwc/_template.py:1-12`

---

## 1. Review Workflow and Facade

The review subsystem is exposed through a high-level API accessible via `BacktestResult.viz.review(...)` [python/akquant/backtest/_viz.py:194-243]() or directly via `plot_kline_review` [python/akquant/lwc/review.py:30-91](). 

When invoked, the facade coordinates market data normalization, intraday frequency detection, payload construction, and template rendering into a single standalone HTML file.

```mermaid
graph TD
    A["BacktestResult"] --> C["plot_kline_review"]
    B["MarketData DataFrame/Dict"] --> C
    C --> D["_detect_intraday"]
    C --> E["build_review_payload"]
    E --> F["render_review_html"]
    F --> G["HTML File Output"]
    G --> H["Webbrowser Open (Optional)"]

    classDef default stroke:#333,fill:#fff;
```
*Figure 1: Review workflow data pipeline.*

Sources: `python/akquant/lwc/review.py:30-91`, `python/akquant/backtest/_viz.py:194-244`

---

## 2. Payload Building Architecture

The function `build_review_payload` (`python/akquant/lwc/_payload.py:191-274`) transforms a `BacktestResult` and market data into a JSON-serializable structure consumed by the Lightweight Charts v5 frontend.

### Time Axis Normalization
The time axis format adapts automatically based on the input index frequency:
* **Daily Frequency**: Timestamps are formatted as BusinessDay strings (`'YYYY-MM-DD'`) via `_bar_time` (`python/akquant/lwc/_payload.py:30-34`).
* **Intraday Frequency**: Timestamps are converted to `UTCTimestamp` epoch seconds via `_bar_times` (`python/akquant/lwc/_payload.py:37-49`).

### Candles and Volume
`_build_candles_and_volume` (`python/akquant/lwc/_payload.py:51-80`) processes OHLCV columns using vectorized NumPy operations. Volume records include an `up` boolean flag (`c >= o`) rather than pre-baked colors, enabling dynamic theme switching on the client side.

### Trade Markers
`_build_markers` (`python/akquant/lwc/_payload.py:123-166`) aligns trade execution timestamps (`entry_time`, `exit_time`) to the nearest valid bar index using `_snap_time` (`python/akquant/lwc/_payload.py:106-121`), preventing Lightweight Charts from silently discarding markers that fall between bars.

```mermaid
graph TD
    A["extract_symbol_market_data"] --> B["_build_candles_and_volume"]
    A --> C["_build_markers"]
    A --> D["to_lwc_drawings"]
    B --> E["Payload Symbols Dict"]
    C --> E
    D --> E

    classDef default stroke:#333,fill:#fff;
```
*Figure 2: Component structure of payload generation.*

Sources: `python/akquant/lwc/_payload.py:16-166`, `python/akquant/lwc/_payload.py:191-274`

---

## 3. Template and Frontend Integration

The presentation layer is generated by `render_review_html` (`python/akquant/lwc/_template.py`) which embeds the vendored Lightweight Charts standalone library (`lightweight-charts.standalone.production.js`) inline to guarantee offline execution without CDN dependencies.

### Security and Escaping
* **Title Sanitization**: Strategy and report titles are escaped using `html.escape` to prevent HTML injection [python/akquant/lwc/_template.py:1-9]().
* **JSON Safe Serialization**: `_safe_json` (`python/akquant/lwc/_template.py:29-32`) serializes payloads and replaces `<`, `>`, and `&` with Unicode escape sequences (`\u003c`, `\u003e`, `\u0026`) to prevent premature script tag closure in `<script id="akq-data">` blocks.

### Theme Management
Theme configuration (`light` and `dark`) uses CSS custom properties (`:root[data-theme="light"]`) defined within the internal `<style>` block [python/akquant/lwc/_template.py:37-81](). Toggling themes updates the root attribute without rebuilding the DOM or chart series.

Sources: `python/akquant/lwc/_template.py:1-98`

---

## 4. Drawings and Table Overlays

Strategy-level drawing primitives (`self.draw.*`) are processed by `to_lwc_drawings` (`python/akquant/lwc/_drawings.py:68-142`).

### Point Snapping and Filtering
Unlike trade markers which fall back to the first bar if earlier, drawing points are strictly filtered:
1. Points occurring earlier than the first bar index are dropped.
2. Points are snapped to the last bar where `bar_time <= point_ts`.
3. Shapes with fewer than the required minimum points (`_MIN_POINTS`) are discarded [python/akquant/lwc/_drawings.py:24-25, 68-116].

### Render Targets
* **Canvas Shapes**: Primitives (`line`, `box`, `label`, `polyline`, `fib`) are rendered via custom canvas primitives attached to the main series.
* **Table Overlays**: Positioned tables (`top_left`, `bottom_right`, etc.) are rendered into an HTML overlay container (`#akq-tables`) synchronized with the main pane dimensions [python/akquant/lwc/_template.py:58-80]().

```mermaid
graph TD
    A["BacktestResult.drawings"] --> B["to_lwc_drawings"]
    B --> C["_snap_positions"]
    C --> D{"Point Valid?"}
    D -- Yes --> E["Map to Bar Time"]
    D -- No --> F["Drop Point/Shape"]
    E --> G["Canvas Shapes (line/box/label/fib)"]
    B --> H["HTML Tables (akq-tables)"]

    classDef default stroke:#333,fill:#fff;
```
*Figure 3: Drawing and table normalization workflow.*

Sources: `python/akquant/lwc/_drawings.py:24-142`, `python/akquant/lwc/_template.py:58-80`

---

## 5. Indicator Rendering and Normalization

Chart indicator metadata, pane assignments, and render types rely on shared normalization logic defined in `akquant.chart._normalize` (`python/akquant/chart/_normalize.py:1-168`).

* **Pane Indexing**: Panes are integer row indices where `0` represents the main price pane and `1..MAX_SUB_PANES` represent stacked sub-panes [python/akquant/chart/_normalize.py:9-13, 97-128].
* **Render Types**: Enforced against a closed set (`RENDER_TYPE_CANONICAL`: `line`, `area`, `bar`, `column`, `histogram`, `scatter`, `signal`, `candle`) [python/akquant/chart/_normalize.py:63-72]. Unknown types raise a `ValueError` for fail-fast error checking.

Sources: `python/akquant/chart/_normalize.py:1-168`

---

# Page: Drawing API and Indicator Streaming

# Drawing API and Indicator Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/73_lwc_live_indicators.py](examples/73_lwc_live_indicators.py)
- [python/akquant/chart/_drawing.py](python/akquant/chart/_drawing.py)
- [python/akquant/indicator_identity.py](python/akquant/indicator_identity.py)
- [python/akquant/indicator_stream.py](python/akquant/indicator_stream.py)
- [python/akquant/live/_stream_sink.py](python/akquant/live/_stream_sink.py)
- [python/akquant/lwc/_indicators.py](python/akquant/lwc/_indicators.py)
- [python/akquant/strategy_drawing.py](python/akquant/strategy_drawing.py)
- [python/akquant/stream_schema.py](python/akquant/stream_schema.py)
- [tests/test_candle_render_type.py](tests/test_candle_render_type.py)
- [tests/test_chart_drawing_normalize.py](tests/test_chart_drawing_normalize.py)
- [tests/test_drawing_stream.py](tests/test_drawing_stream.py)
- [tests/test_indicator_owner_identity.py](tests/test_indicator_owner_identity.py)
- [tests/test_live_preload_runner.py](tests/test_live_preload_runner.py)
- [tests/test_lwc_indicators.py](tests/test_lwc_indicators.py)
- [tests/test_strategy_drawing.py](tests/test_strategy_drawing.py)

</details>



This page documents AKQuant's charting primitives, drawing normalization pipeline, indicator identity resolution mechanisms, and real-time streaming sinks. It details how strategies programmatically draw vector graphics on charts via `self.draw`, how indicator metadata and streams are isolated across multiple strategy owners, and how data flows from execution cores to visualization layers like TradingView Lightweight Charts (LWC).

---

## 1. Strategy Drawing API (`self.draw`)

The `DrawingApi` class bound to every strategy instance (`self.draw`) provides a declarative interface for plotting lines, boxes, labels, polylines, Fibonacci retracements, and tables directly onto trading charts [python/akquant/strategy_drawing.py:23-26]().

### Core Drawing Primitives
The API supports six distinct drawing kinds (`DRAWING_KINDS = ("line", "box", "label", "polyline", "fib", "table")`) [python/akquant/chart/_drawing.py:19]():
- `line(id, p1, p2, *, symbol, extend, color, width, style)`: Draws line segments, rays, or infinite lines between two coordinate points `p1` and `p2` [python/akquant/strategy_drawing.py:37-48]().
- `box(id, top_left, bottom_right, *, symbol, border_color, fill_color, width, text)`: Renders rectangular zones with optional text annotations [python/akquant/strategy_drawing.py:66-77]().
- `label(id, point, text, *, symbol, style, color, text_color, size)`: Places text markers anchored to a specific time-price point [python/akquant/strategy_drawing.py:95-106]().
- `polyline(id, points, *, symbol, closed, color, width, fill_color)`: Connects up to 1,000 coordinate points to form multi-segment paths or polygons [python/akquant/chart/_drawing.py:39](), [python/akquant/strategy_drawing.py:124-134]().
- `fib(id, p1, p2, *, symbol, color)`: Generates Fibonacci retracement grids between two extreme price points [python/akquant/strategy_drawing.py:151-160]().
- `table(id, rows, *, header, symbol, position, precision, bg_color, border_color)`: Renders layout tables anchored to preset screen positions (`top_left`, `bottom_right`, etc.) [python/akquant/chart/_drawing.py:20-30](), [python/akquant/strategy_drawing.py:168-179](). Tables support global scoping via `symbol="*"` [python/akquant/strategy_drawing.py:180]().

### Upsert, Deduplication, and Eviction Mechanics
Drawings are identified by the composite key `(owner_strategy_id, symbol, drawing_id)` [python/akquant/strategy_drawing.py:23-32](). 
- **Upsert & Deduplication:** Re-declaring a drawing with the same `id` performs an upsert. If the content is identical to the stored state, no event is emitted. If properties change, the drawing is updated while preserving its original `created_seq` order [tests/test_strategy_drawing.py:47-61]().
- **Kind Conflict Protection:** Changing the primitive `kind` of an existing `id` raises a `ValueError` instructing the user to call `delete()` first [tests/test_strategy_drawing.py:63-69]().
- **Capacity Limits and Eviction:** Each `(symbol, kind)` bucket enforces a maximum limit (`strategy.max_drawings_per_kind`). When exceeded, the oldest drawings are evicted first, mirroring TradingView/Pine Script behavior [python/akquant/strategy_drawing.py:5-6](), [tests/test_strategy_drawing.py:86-96]().

```mermaid
graph TD
    UserCode["Strategy.draw.line()"] --> DrawingApi["DrawingApi._draw()"]
    DrawingApi --> DedupeCheck{"Content Changed?"}
    DedupeCheck -- No --> Silent["Suppress Event"]
    DedupeCheck -- Yes --> EvictionCheck{"Exceeds max_drawings_per_kind?"}
    EvictionCheck -- Yes --> EvictOldest["Delete Oldest Drawing"]
    EvictOldest --> StoreUpsert["Update Store & Emit Event"]
    EvictionCheck -- No --> StoreUpsert
```
*Sources: [python/akquant/strategy_drawing.py:23-35](), [tests/test_strategy_drawing.py:47-96]()*

---

## 2. Drawing Normalization and Validation

The normalization layer (`python/akquant/chart/_drawing.py`) translates raw strategy inputs into clean, JSON-safe dictionaries before they reach rendering backends or recording sinks [python/akquant/chart/_drawing.py:1-5]().

### Normalization Rules
- **Coordinates:** `normalize_point` accepts integer epoch nanoseconds, `pd.Timestamp`, or naive `datetime` instances, converting them to UTC epoch milliseconds alongside finite floating-point prices [python/akquant/chart/_drawing.py:102-117](). Timezones are resolved relative to the strategy's active timezone context [python/akquant/chart/_drawing.py:83-99]().
- **Colors:** `normalize_color` enforces lowercase hex string syntax (`#rrggbb` or `#rrggbbaa`). Empty or `None` values evaluate to empty strings, deferring color selection to the renderer default [python/akquant/chart/_drawing.py:56-63]().
- **Text & Tables:** `normalize_text` restricts text payloads to `MAX_TEXT_LEN` (500 characters), setting a truncation flag if strings exceed the limit [python/akquant/chart/_drawing.py:40](), [python/akquant/chart/_drawing.py:119-125](). Table cells normalize nested dictionary styles, handling `None`, boolean formatting, and precision-controlled numeric formatting [python/akquant/chart/_drawing.py:133-172]().

```mermaid
graph LR
    RawInput["Raw Arguments (datetime, floats, hex colors)"] --> Normalize["akquant.chart._drawing"]
    Normalize --> TimeVal["_to_ns() -> UTC ms"]
    Normalize --> ColorVal["normalize_color() -> #rrggbb"]
    Normalize --> TextVal["normalize_text() -> Max 500 chars"]
    Normalize --> Output["Normalized Dict Spec"]
```
*Sources: [python/akquant/chart/_drawing.py:56-172]()*

---

## 3. Indicator Identity and Scoping

To prevent naming collisions between main trading strategies and injected indicator scripts, AKQuant enforces strict identity scoping via `akquant.indicator_identity` [python/akquant/indicator_identity.py:1-18]().

### Identity Resolution Rules
- **Definition Identity:** Every indicator definition is uniquely identified by `(owner_strategy_id, indicator_key)`. The main strategy defaults to `owner_strategy_id = "_default"`, while modular indicator scripts use their snake-case identifiers [python/akquant/indicator_identity.py:25-65]().
- **Chart Series Keys (`series_keys` & `chart_series_keys`):** 
  - If an `indicator_key` is used by only one owner, its chart series key remains the plain `indicator_key` [python/akquant/indicator_identity.py:68-84]().
  - If multiple owners register the same `indicator_key`, the series key automatically resolves to `"{owner}:{key}"` [python/akquant/indicator_identity.py:87-108]().
- **Candle Render Groups:** Indicators declared with `render_type="candle"` group four components (`open`, `high`, `low`, `close`) under a shared group namespace [python/akquant/indicator_identity.py:125-135](). If a normal line indicator shares a name with a candle group within the same owner, the line series key appends `":line"` to resolve the conflict safely [python/akquant/indicator_identity.py:137-191]().

```mermaid
graph TD
    Def["Indicator Definition (owner, indicator_key)"] --> CheckOwner{"Used by >1 Owner?"}
    CheckOwner -- No --> PlainKey["series_key = indicator_key"]
    CheckOwner -- Yes --> PrefixedKey["series_key = owner:indicator_key"]
    Def --> CheckCandle{"render_type == candle?"}
    CheckCandle -- Yes --> GroupKey["Grouped under (owner, group)"]
    CheckCandle -- No --> StandardLine["Standard Line Series"]
```
*Sources: [python/akquant/indicator_identity.py:58-196]()*

---

## 4. Recording Sinks vs. Real-Time Streaming Sinks

AKQuant decouples batch backtest recording from live real-time observation using two distinct sink implementations that share the common event streaming schema [python/akquant/live/_stream_sink.py:1-8]().

### Sink Architecture Comparison
- **`IndicatorRecorder` (Backtest Sink):** Accumulates indicator points and drawings in memory during backtests, producing structured DataFrames (`BacktestResult.indicator_definitions`, `BacktestResult.indicator_points_df`) upon completion.
- **`StreamingIndicatorSink` (Live/Real-Time Sink):** Designed for long-running live or paper trading sessions. It avoids unbounded memory growth by *never accumulating points in memory*. Instead, it emits incremental stream events (`indicator_point`, `indicator_snapshot`, `indicator_drawing`) via an `on_event` callback [python/akquant/live/_stream_sink.py:33-51]().

### Stream Schema Versioning
All real-time and backtest stream messages adhere to `STREAM_SCHEMA_VERSION = "1.7"` [python/akquant/stream_schema.py:73](). Envelopes carry a version stamp enabling frontend consumers to negotiate changes or degrade gracefully [python/akquant/stream_schema.py:1-12]():
- `1.2`: Added `timestamp_ms` for epoch-aligned charting [python/akquant/stream_schema.py:18-21]().
- `1.3`: Added `confirmed` flags to distinguish closed-bar points from provisional intrabar points [python/akquant/stream_schema.py:22-29]().
- `1.4`: Added `phase` (`"preload"` vs `"run"`) to unify historical warm-up replay with live execution streams [python/akquant/stream_schema.py:30-37]().
- `1.5`: Added `series_key` and multi-owner decoupling [python/akquant/stream_schema.py:38-51]().
- `1.6`: Added `group` and `role` fields for `render_type="candle"` components [python/akquant/stream_schema.py:52-61]().
- `1.7`: Added `type="drawing"` messages for `Strategy.draw` upserts and deletes [python/akquant/stream_schema.py:62-71]().

```mermaid
graph TD
    StrategyExec["Strategy Execution (on_bar)"] --> SinkSelection{Execution Mode}
    SinkSelection -- Backtest --> Recorder["IndicatorRecorder (Accumulates & Exports DF)"]
    SinkSelection -- Live/Stream --> LiveSink["StreamingIndicatorSink (Emits BacktestStreamEvent)"]
    LiveSink --> StreamMessage["to_indicator_message() (Schema v1.7)"]
    StreamMessage --> Frontend["Frontend / LWC Engine"]
```
*Sources: [python/akquant/live/_stream_sink.py:33-180](), [python/akquant/indicator_stream.py:83-166](), [python/akquant/stream_schema.py:1-73]()*

---

## 5. Frontend Integration and LWC Adaptation

To display indicators and drawings on TradingView Lightweight Charts (LWC) v5, AKQuant provides optional frontend adapter modules (`python/akquant/lwc/_indicators.py`) [python/akquant/lwc/_indicators.py:1-21]().

### Adaptation Workflow
1. **Event Parsing:** `akquant.indicator_stream.to_indicator_message()` normalizes raw stream events into structured JSON messages [python/akquant/indicator_stream.py:88-139]().
2. **Series Conversion:** `to_lwc_indicator_series()` translates batch definitions and points into LWC-compatible time-value series, mapping akquant sub-panes (`pane >= 1`) past the volume pane (`lwc_pane_index = pane + 1`) [python/akquant/lwc/_indicators.py:63-141]().
3. **Incremental Updates:** `to_lwc_update()` converts single-point stream events into incremental payloads suitable for `series.update()` calls in browser runtimes [python/akquant/lwc/_indicators.py:169-213](), [examples/73_lwc_live_indicators.py:18-29]().

```mermaid
graph LR
    Event["BacktestStreamEvent"] --> Bridge["akquant.indicator_stream.to_indicator_message()"]
    Bridge --> LWCAdapter["akquant.lwc.to_lwc_update()"]
    LWCAdapter --> LWCPayload["LWC Incremental Update Object {time, value}"]
    LWCPayload --> Browser["Lightweight Charts series.update()"]
```
*Sources: [python/akquant/indicator_stream.py:88-139](), [python/akquant/lwc/_indicators.py:116-213](), [examples/73_lwc_live_indicators.py:18-29]()*

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/en/guide/strategy.md](docs/en/guide/strategy.md)
- [docs/en/reference/api.md](docs/en/reference/api.md)
- [docs/zh/guide/strategy.md](docs/zh/guide/strategy.md)
- [docs/zh/reference/api.md](docs/zh/reference/api.md)
- [python/akquant/akquant.pyi](python/akquant/akquant.pyi)
- [src/context.rs](src/context.rs)
- [src/engine/core.rs](src/engine/core.rs)
- [src/engine/python.rs](src/engine/python.rs)
- [src/pipeline/stages/data.rs](src/pipeline/stages/data.rs)
- [src/pipeline/stages/mod.rs](src/pipeline/stages/mod.rs)
- [tests/test_trading_day_lifecycle.py](tests/test_trading_day_lifecycle.py)

</details>



## Purpose and Scope

This page provides complete API documentation for all public classes, functions, methods, and configuration objects in AKQuant. The API documentation is organized into categories that reflect the system's hybrid Rust-Python architecture:

- **Core Functions** ([Core Functions](#10.1)): Top-level entry points including `run_backtest`, `run_live`, `run_grid_search`, `run_walk_forward`, `run_from_checkpoint`, `save_checkpoint`, and `load_bar_from_df`.
- **Strategy Classes** ([Strategy Classes](#10.2)): Event-driven strategy development with `Strategy`, `StrategyContext`, `Indicator`, `Position`, and functional strategy APIs.
- **Data Models** ([Data Models](#10.3)): Market and trading structures (`Order`, `Trade`, `Bar`, `Tick`, `Instrument`, `ClosedTrade`, `InstrumentSnapshot`).
- **Configuration Objects** ([Configuration Objects](#10.4)): Declarative configuration via `BacktestConfig`, `StrategyConfig`, `InstrumentConfig`, `RiskConfig`, `ChinaFuturesConfig`, `ChinaOptionsConfig`, and `ChinaStockConfig`.
- **Enumerations** ([Enumerations](#10.5)): Type-safe constants for `OrderType`, `OrderStatus`, `OrderSide`, `FillMode`, `AssetType`, `TradingSession`, `TimeInForce`, and settlement/asset types.
- **Feed Adapters and Data Utilities** ([Feed Adapters and Data Utilities](#10.6)): API for `DataFeedAdapter` protocols, CSV/Parquet/Resampled/Replay adapters, `FeedSlice`, normalization, and schema utilities.

For practical usage examples and strategy patterns, see **Strategy Examples** [docs/zh/guide/strategy.md:1-60](). For conceptual explanations of the architecture, see **Architecture** [CHANGELOG.md:32-35]().

---

## API Architecture Overview

AKQuant's API is organized into two layers connected by a PyO3 bridge, enabling high-performance Rust execution with Python flexibility.

### Layer Structure Diagram

```mermaid
graph TB
    subgraph "Python User API Layer"
        RUN_BT["run_backtest()<br/>(python/akquant/backtest.py)"]
        STRATEGY["Strategy<br/>(python/akquant/strategy.py)"]
        POSITION["Position<br/>(python/akquant/strategy.py)"]
        UTILS["load_bar_from_df()<br/>(python/akquant/utils.py)"]
        OPTIMIZE["run_grid_search()<br/>run_walk_forward()"]
    end
    
    subgraph "PyO3 Bridge Layer"
        PYI["akquant.pyi<br/>Type Stubs<br/>(python/akquant/akquant.pyi)"]
    end
    
    subgraph "Rust Core API"
        ENGINE["Engine<br/>(src/engine/core.rs)"]
        STRAT_CTX["StrategyContext<br/>(src/context.rs)"]
        BAR["Bar<br/>(src/model/market_data.rs)"]
        ORDER["Order<br/>(src/model/order.rs)"]
        TRADE["Trade<br/>(src/model/order.rs)"]
        INSTRUMENT["Instrument<br/>(src/model/instrument.rs)"]
        PORTFOLIO["Portfolio<br/>(src/portfolio/portfolio.rs)"]
        RISK_MGR["RiskManager<br/>(src/risk/risk_manager.rs)"]
    end
    
    RUN_BT --> ENGINE
    STRATEGY --> STRAT_CTX
    POSITION --> STRAT_CTX
    UTILS --> BAR
    
    PYI -.->|"Type Hints"| RUN_BT
    PYI -.->|"Type Hints"| STRATEGY
    
    ENGINE --> PORTFOLIO
    ENGINE --> RISK_MGR
    STRAT_CTX --> ENGINE
    STRAT_CTX --> PORTFOLIO
    STRAT_CTX --> ORDER
    STRAT_CTX --> TRADE
```

**Sources:** [python/akquant/akquant.pyi:1-100](), [src/engine/core.rs:157-192](), [src/context.rs:24-44]()

---

## API Entry Points Map

This diagram maps user-facing API calls to the underlying implementation components, including strategy handlers and execution clients.

```mermaid
graph LR
    subgraph "User Code"
        USER_CALL["result = run_backtest(data, strategy, ...)"]
        USER_WARM["result = run_from_checkpoint(path, ...)"]
        USER_STRAT["class MyStrategy(Strategy):<br/>  def on_bar(self, bar):<br/>    self.buy(quantity=100)"]
    end
    
    subgraph "Python API"
        RUN_BACKTEST["run_backtest()"]
        RUN_WARM["run_from_checkpoint()"]
        STRATEGY_CLASS["Strategy"]
    end
    
    subgraph "Rust Bridge"
        ENGINE_PY["Engine Methods<br/>(src/engine/python.rs)"]
        STRAT_HANDLER["StrategyHandler<br/>(src/engine/strategy_handler.rs)"]
        CTX_BUY["StrategyContext::buy()<br/>(src/context.rs)"]
    end
    
    subgraph "Rust Core"
        ENGINE_IMPL["Engine<br/>(src/engine/core.rs)"]
        PIPELINE["PipelineRunner<br/>(src/pipeline/mod.rs)"]
        EXEC_CLIENT["SimulatedExecutionClient<br/>(src/execution/mod.rs)"]
    end
    
    USER_CALL --> RUN_BACKTEST
    USER_WARM --> RUN_WARM
    USER_STRAT --> STRATEGY_CLASS
    
    RUN_BACKTEST --> ENGINE_PY
    RUN_WARM --> ENGINE_PY
    
    STRATEGY_CLASS --> CTX_BUY
    
    ENGINE_PY --> ENGINE_IMPL
    ENGINE_IMPL --> PIPELINE
    CTX_BUY --> ENGINE_IMPL
    PIPELINE --> STRAT_HANDLER
    STRAT_HANDLER --> EXEC_CLIENT
```

**Sources:** [src/engine/python.rs:34-212](), [src/engine/strategy_handler.rs:1-50](), [src/pipeline/mod.rs:1-6]()

---

## Quick Reference Tables

### Core Functions

| Function | Definition | Purpose |
|----------|------------|---------|
| `run_backtest()` | [docs/zh/reference/api.md:14-95]() | Main backtest entry point |
| `run_live()` | [docs/zh/reference/api.md:7-9]() | Live / paper trading runner |
| `run_grid_search()` | [docs/zh/reference/api.md:102-119]() | Parallel parameter optimization |
| `run_walk_forward()` | [docs/zh/reference/api.md:135-153]() | Rolling sample optimization and validation |
| `run_from_checkpoint()` | [docs/zh/reference/api.md:166-173]() | Resume execution from a saved checkpoint |
| `save_checkpoint()` | [tests/test_trading_day_lifecycle.py:17-17]() | Persist engine state snapshot to disk |

**Sources:** [docs/zh/reference/api.md:14-173](), [tests/test_trading_day_lifecycle.py:17-17]()

### Primary Strategy API Methods

| Method | Definition | Purpose |
|--------|------------|---------|
| `on_bar(bar)` | [docs/zh/guide/strategy.md:27-27]() | Core trading logic callback |
| `on_tick(tick)` | [docs/zh/guide/strategy.md:28-28]() | High-frequency/order book callback |
| `on_cross_section()` | [docs/zh/guide/strategy.md:34-34]() | Cross-sectional rebalancing hook |
| `buy(symbol, ...)` | [src/engine/core.rs:32-38]() | Submit buy order via strategy handler |
| `sell(symbol, ...)` | [src/engine/core.rs:32-38]() | Submit sell order via strategy handler |
| `order_target_percent()` | [docs/zh/guide/strategy.md:88-88]() | Target-based position management |
| `get_history(...)` | [docs/zh/guide/strategy.md:83-83]() | Historical data access interface |
| `schedule_daily()` | [docs/en/guide/strategy.md:36-36]() | Register recurring daily events |

**Sources:** [docs/zh/guide/strategy.md:20-90](), [src/engine/core.rs:32-38]()

### Core Data Models

| Class | Definition | Key Fields |
|-------|------------|------------|
| `Bar` | [src/model/market_data.rs:27-27]() | `open`, `high`, `low`, `close`, `volume`, `extra` |
| `Tick` | [python/akquant/akquant.pyi:252-273]() | `timestamp`, `symbol`, `last_price`, `volume` |
| `Order` | [src/model/order.rs:27-27]() | `id`, `side`, `order_type`, `status`, `quantity` |
| `Trade` | [src/model/order.rs:27-27]() | `order_id`, `quantity`, `price`, `commission` |
| `Instrument` | [src/model/instrument.rs:1-50]() | `symbol`, `asset_type`, `multiplier`, `margin_ratio` |

**Sources:** [src/model/market_data.rs:27-27](), [src/model/order.rs:27-27](), [python/akquant/akquant.pyi:252-363]()

---

## Strategy Development API

The `Strategy` base class provides the primary interface for users, wrapping the low-level `StrategyContext` and utilizing `StrategyHandler` internally [src/engine/core.rs:32-38]().

### Strategy Lifecycle
Strategies progress through lifecycle stages such as `__init__`, `on_start`, `on_resume`, `on_bar`, `on_tick`, `on_pre_open`, `on_before_trading`, `on_after_trading`, `on_expiry`, and `on_stop` [docs/zh/guide/strategy.md:20-40]().

For details, see [Strategy Classes](#10.2).

**Sources:** [docs/zh/guide/strategy.md:20-60](), [src/engine/core.rs:32-38]()

---

## Configuration and Risk

AKQuant employs a structured configuration framework supporting various asset classes and risk parameters.

- **BacktestConfig / StrategyConfig**: Environment and strategy variables [docs/zh/reference/api.md:64-67]().
- **RiskConfig**: Pre-trade risk manager rules, including position limits and daily loss constraints [src/context.rs:26-37]().
- **ChinaFuturesConfig / ChinaOptionsConfig / ChinaStockConfig**: Market-specific presets.

For details, see [Configuration Objects](#10.4).

**Sources:** [docs/zh/reference/api.md:64-67](), [src/context.rs:26-37]()

---

## Data and Feed Utilities

Data is processed via adapters and protocol definitions.
- `DataFeedAdapter`: Protocol for loading customized data sources.
- CSV, Parquet, Resampled, and Replay adapters for historical streaming.
- Normalization and schema utilities [tests/test_trading_day_lifecycle.py:58-74]().

For details, see [Feed Adapters and Data Utilities](#10.6).

**Sources:** [docs/en/reference/api.md:99-103](), [tests/test_trading_day_lifecycle.py:58-74]()

---

# Page: Core Functions

# Core Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/en/guide/strategy.md](docs/en/guide/strategy.md)
- [docs/en/reference/api.md](docs/en/reference/api.md)
- [docs/zh/guide/strategy.md](docs/zh/guide/strategy.md)
- [docs/zh/reference/api.md](docs/zh/reference/api.md)
- [python/akquant/__init__.py](python/akquant/__init__.py)
- [python/akquant/config.py](python/akquant/config.py)
- [tests/test_live_public_api.py](tests/test_live_public_api.py)
- [tests/test_volume_limit.py](tests/test_volume_limit.py)

</details>



This page provides full technical documentation for AKQuant's top-level core functions, which serve as the public API entry points for backtesting, live execution, parameter optimization, walk-forward validation, checkpoint management, and data ingestion.

---

## Architecture and Function Overview

The following diagram bridges the natural language space to the underlying code entity space, illustrating how top-level functions map to internal engine components and execution handlers.

### Core Function Architecture
```mermaid
graph TB
    subgraph "PublicAPI [python/akquant/__init__.py]"
        RB["run_backtest()"]
        RL["run_live()"]
        RGS["run_grid_search()"]
        RWF["run_walk_forward()"]
        RFC["run_from_checkpoint()"]
        SCP["save_checkpoint()"]
        LBD["load_bar_from_df()"]
    end
    
    subgraph "ExecutionEngines [akquant_core]"
        ENG["Engine"]
        LRN["LiveRunner"]
        OPT["OptimizationWorker"]
        CHK["CheckpointSerializer"]
        DTV["DataLoader"]
    end

    RB -->|Spawns| ENG
    RL -->|Spawns| LRN
    RGS -->|MapsParallel| OPT
    RWF -->|RollsWindows| OPT
    RFC -->|Deserializes| CHK
    SCP -->|Serializes| CHK
    LBD -->|Normalizes| DTV

    ENG -->|Returns| BR["BacktestResult"]
    LRN -->|Manages| GW["GatewayBundle"]
    OPT -->|Executes| RB
    CHK -->|Restores| ENG
```
Sources: [python/akquant/__init__.py:31-78](), [docs/zh/reference/api.md:12-178]()

---

## 1. `run_backtest`

`run_backtest` is the primary facade function for executing historical simulations. It initializes the Rust-backed `Engine`, binds strategy callbacks, configures data feeds, risk controls, and fee structures, and returns a comprehensive `BacktestResult`.

### Signature and Parameters
```python
def run_backtest(
    data: Optional[BacktestDataInput] = None,
    freq: Optional[str] = None,
    strategy: Union[Type[Strategy], Strategy, Callable[[Any, Bar], None], None] = None,
    strategy_source: Optional[Union[str, bytes, os.PathLike[str]]] = None,
    strategy_loader: Optional[str] = None,
    strategy_loader_options: Optional[Dict[str, Any]] = None,
    symbols: Optional[Union[str, List[str], Tuple[str, ...], set[str]]] = None,
    initial_cash: Optional[float] = None,
    commission_policy: Optional[CommissionPolicy] = None,
    slippage: SlippageInput = None,
    volume_limit_pct: Optional[float] = None,
    timezone: Optional[str] = None,
    sessions: Optional[SessionsArg] = None,
    trading_calendar: Optional[Iterable[Any]] = None,
    t_plus_one: Optional[bool] = None,
    warmup_period: int = 0,
    fill_policy: Optional[FillMode] = None,
    strict_strategy_params: bool = True,
    analyzer_plugins: Optional[Sequence[AnalyzerPlugin]] = None,
    on_event: Optional[Callable[[BacktestStreamEvent], None]] = None,
    **kwargs: Any,
) -> BacktestResult
```

### Key Execution Behaviors
- **Data Ingestion**: Accepts DataFrames, dictionaries of DataFrames, `List[Bar]`, or `DataFeedAdapter` instances [docs/en/reference/api.md:99]().
- **Fill Policies**: Configured via `fill_policy` (e.g., `NextOpen()`, `CurrentClose()`, `NextClose()`, `NextAverage()`, `NextHighLowMid()`) to control matching timing and basis [python/akquant/__init__.py:22-29]().
- **Parameter Strictness**: When `strict_strategy_params=True`, the engine validates passed arguments against the strategy's parameter schema, failing fast on typos or unexpected arguments [docs/zh/reference/api.md:126-129]().
- **Volume Limits**: Enforces participation rate restrictions via `volume_limit_pct`, rounding down partial fills to match round lots (`lot_size`) [tests/test_volume_limit.py:71-88]().

Sources: [python/akquant/__init__.py:31-33](), [docs/en/reference/api.md:14-95](), [tests/test_volume_limit.py:71-118]()

---

## 2. `run_live`

`run_live` provides the high-level entry point for live and paper trading sessions using `LiveRunner`.

### Signature and Mechanics
- **Trading Modes**: Supports paper trading (`paper=True`) and direct broker connectivity (`broker_live`) [CHANGELOG.md:42]().
- **Gateway Integration**: Binds `MarketGateway` and `TraderGateway` via a `GatewayBundle` to handle real-time market data ingestion and order submission [docs/zh/reference/api.md:7-10]().
- **Preload & Sync**: Supports historical data warm-up (`preload_history`) and local stop-loss bookkeeping (`LocalStopBook`) [docs/zh/reference/api.md:8]().

Sources: [python/akquant/__init__.py:73](), [docs/zh/reference/api.md:7-10](), [CHANGELOG.md:42]()

---

## 3. `run_grid_search`

`run_grid_search` performs systematic parameter optimization across a parameter grid by distributing backtest tasks across multiple worker processes.

### Implementation and Parameters
- **Parallel Execution**: Uses `multiprocessing.Pool` to execute combinations in parallel [docs/zh/reference/api.md:106-114]().
- **Log Forwarding**: Controls worker log propagation via `forward_worker_logs` [docs/zh/reference/api.md:116]().
- **Error Handling**: Combines results and filters out failed runs. If all parameter combinations fail, `run_grid_search` raises a `RuntimeError` unless `raise_on_all_failed=False` is specified [CHANGELOG.md:46]().

### Grid Search Workflow
```mermaid
sequenceDiagram
    participant User
    participant RGS as run_grid_search
    participant Pool as multiprocessing.Pool
    participant RB as run_backtest

    User->>RGS: "strategy, param_grid, data"
    RGS->>RGS: "Generate Combinations"
    RGS->>Pool: "Map worker tasks"
    loop For each parameter set
        Pool->>RB: "Execute single backtest"
        RB-->>Pool: "BacktestResult metrics"
    end
    Pool-->>RGS: "Gather all results"
    RGS->>RGS: "Sort by metrics (e.g. sharpe_ratio)"
    RGS-->>User: "pd.DataFrame or OptimizationResult list"
```
Sources: [python/akquant/__init__.py:78](), [docs/zh/reference/api.md:97-120](), [CHANGELOG.md:46]()

---

## 4. `run_walk_forward`

`run_walk_forward` implements Walk-Forward Optimization (WFO) to mitigate overfitting by splitting historical data into rolling in-sample (IS) and out-of-sample (OOS) periods.

### Workflow
1. **In-Sample Optimization**: Executes `run_grid_search` on each `train_period` window to select the optimal parameters based on a target `metric` [docs/zh/reference/api.md:131-142]().
2. **Out-of-Sample Validation**: Runs a single `run_backtest` over the subsequent `test_period` window using the best parameters found [docs/zh/reference/api.md:132]().
3. **Curve Stitching**: Concatenates all out-of-sample performance segments into a unified equity curve [docs/zh/reference/api.md:132]().
4. **Failure Resiliency**: Automatically skips windows where all parameter combinations fail, issuing a warning instead of aborting the entire workflow [CHANGELOG.md:46]().

Sources: [python/akquant/__init__.py:78](), [docs/zh/reference/api.md:130-153](), [CHANGELOG.md:46]()

---

## 5. `save_checkpoint` and `run_from_checkpoint`

These functions manage state persistence and warm-start capabilities, enabling engines to serialize runtime state and resume execution seamlessly.

### Functions
- **`save_checkpoint(engine, strategy, path, config)`**: Serializes the Rust `Engine` state, strategy context, portfolio, active orders, and associated backtest configuration into a MessagePack-encoded binary or pickle file [tests/test_volume_limit.py:168-173]().
- **`run_from_checkpoint(checkpoint_path, data, ...)`**: Restores engine state from the specified checkpoint, triggering the strategy's `on_resume` lifecycle hook and setting the `is_restored` flag to `True` [docs/zh/reference/api.md:166-170](), [tests/test_volume_limit.py:128]().

Sources: [python/akquant/__init__.py:32,35](), [docs/zh/reference/api.md:161-178](), [tests/test_volume_limit.py:144-150]()

---

## 6. `load_bar_from_df`

`load_bar_from_df` is a high-performance data ingestion utility that transforms pandas DataFrames into internal Rust-backed `Bar` objects.

### Features
- **Automatic Column Detection**: Maps common header names (`open`, `high`, `low`, `close`, `volume`, `timestamp`) to internal fields [python/akquant/__init__.py:117]().
- **Extra Column Preservation**: Retains unmapped numeric columns in `bar.extra` for custom factor access [python/akquant/__init__.py:117]().
- **Timezone Normalization**: Standardizes timestamp indexes to the engine timezone [python/akquant/__init__.py:117]().

Sources: [python/akquant/__init__.py:117](), [docs/zh/guide/strategy.md:9-14]()

---

# Page: Strategy Classes

# Strategy Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/en/advanced/live_functional_quickstart.md](docs/en/advanced/live_functional_quickstart.md)
- [docs/en/guide/quant_basics.md](docs/en/guide/quant_basics.md)
- [docs/en/textbook/04_backtest_engine.md](docs/en/textbook/04_backtest_engine.md)
- [docs/en/textbook/05_strategy.md](docs/en/textbook/05_strategy.md)
- [docs/en/textbook/06_stock_a.md](docs/en/textbook/06_stock_a.md)
- [docs/en/textbook/07_futures.md](docs/en/textbook/07_futures.md)
- [docs/en/textbook/08_options.md](docs/en/textbook/08_options.md)
- [docs/en/textbook/15_live_trading.md](docs/en/textbook/15_live_trading.md)
- [docs/zh/advanced/live_functional_quickstart.md](docs/zh/advanced/live_functional_quickstart.md)
- [pyproject.toml](pyproject.toml)
- [python/akquant/akquant.pyi](python/akquant/akquant.pyi)
- [python/akquant/backtest/engine.py](python/akquant/backtest/engine.py)
- [python/akquant/strategy.py](python/akquant/strategy.py)
- [python/akquant/strategy_trading_api.py](python/akquant/strategy_trading_api.py)
- [src/context.rs](src/context.rs)
- [src/engine/core.rs](src/engine/core.rs)
- [src/engine/python.rs](src/engine/python.rs)
- [src/pipeline/stages/data.rs](src/pipeline/stages/data.rs)
- [src/pipeline/stages/mod.rs](src/pipeline/stages/mod.rs)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_strategy_extras.py](tests/test_strategy_extras.py)
- [tests/test_trading_day_lifecycle.py](tests/test_trading_day_lifecycle.py)

</details>



## Purpose and Scope

This document provides a complete API reference for the strategy development classes in AKQuant. It covers the `Strategy` base class, the `StrategyContext` object provided to strategies during execution, the `Position` helper class, indicators, and functional strategy APIs with all their methods and properties.

The classes documented here form the primary interface for user-written trading strategies. All user strategies inherit from `Strategy` and interact with the engine through `StrategyContext`, which acts as a PyO3-bridged gateway to the Rust core engine.

Sources: [python/akquant/strategy.py:1-210](), [src/context.rs:1-182]()

---

## Class Hierarchy and Relationships

The diagram below maps the relationships between the Python strategy entities and the underlying Rust-backed `StrategyContext` and `Engine`.

**Natural Language Space to Code Entity Space: Strategy Architecture**

```mermaid
classDiagram
    class Strategy {
        <<Python Class>>
        +StrategyContext ctx
        +Bar current_bar
        +Tick current_tick
        +on_bar(bar)
        +on_tick(tick)
        +buy(symbol, quantity)
        +sell(symbol, quantity)
        +get_history(count, symbol)
    }
    
    class StrategyContext {
        <<PyO3 Class (Rust)>>
        +float cash
        +Dict positions
        +get_position(symbol)
        +get_available_position(symbol)
        +active_orders
    }
    
    class Position {
        <<Python Wrapper>>
        +float size
        +float available
        +float avg_price
    }

    class Engine {
        <<Rust Core>>
        +SharedState state
        +MarketManager market_manager
    }
    
    Strategy "1" *-- "1" StrategyContext : "owns ctx [python/akquant/strategy.py:34]"
    StrategyContext ..> Engine : "proxies to [src/context.rs:25]"
    Strategy ..> Position : "creates for symbol [python/akquant/strategy.py:108]"
```

**Key Relationships:**
- **`Strategy`** is the base class that users inherit from to implement trading logic [python/akquant/strategy.py:34-210]().
- **`StrategyContext`** is the PyO3-bridged object representing the engine's state and trading capabilities [src/context.rs:25-108]().
- **`Position`** is a helper object that provides property-based access to position information for a specific symbol [python/akquant/strategy.py:108]().

Sources: [python/akquant/strategy.py:34-210](), [src/context.rs:25-108]()

---

## Strategy Base Class

The `Strategy` class is the primary interface for users. It is designed to be event-driven, reacting to market data (`Bar`/`Tick`) and engine events (Timers/Order updates/Lifecycle hooks).

### Class Definition & Core Attributes
```python
class Strategy:
    ctx: Optional[StrategyContext]  # PyO3 bridge to Rust engine state
    current_bar: Optional[Bar]      # Current processing bar
    current_tick: Optional[Tick]    # Current processing tick
    warmup_period: int = 0          # Number of bars to skip before on_bar
    timezone: str = "Asia/Shanghai" # Strategy-local timezone
```

Sources: [python/akquant/strategy.py:34-110]()

### Lifecycle Callbacks and Event Flow

AKQuant dispatches events to the strategy in a specific sequence governed by the `PipelineRunner` and `StrategyProcessor`.

**Natural Language Space to Code Entity Space: Event Dispatch Pipeline**

```mermaid
flowchart TD
    Engine["Engine [src/engine/core.rs:157]"] --> Pipeline["PipelineRunner [src/pipeline/mod.rs]"]
    Pipeline --> Stage["StrategyProcessor [src/pipeline/stages/strategy.rs]"]
    Stage --> PythonEvent["on_bar_event [python/akquant/strategy_events.py:61]"]
    
    subgraph Python_Strategy_Callbacks ["Strategy Callbacks [python/akquant/strategy.py]"]
        PythonEvent --> on_start["on_start()"]
        PythonEvent --> on_pre_open["on_pre_open()"]
        PythonEvent --> on_before_trading["on_before_trading()"]
        PythonEvent --> on_bar["on_bar(bar)"]
        PythonEvent --> on_tick["on_tick(tick)"]
        PythonEvent --> on_after_trading["on_after_trading()"]
        PythonEvent --> on_stop["on_stop()"]
    end
```

- **`on_start()`**: Invoked once during initialization, before backtest/live execution begins [python/akquant/strategy.py:82]().
- **`on_pre_open()`**: Invoked at the pre-open auction phase of a trading day.
- **`on_before_trading()`**: Invoked right before continuous trading starts for the day.
- **`on_bar(bar: Bar)`**: Triggered for every new historical or live bar [python/akquant/strategy.py:46]().
- **`on_tick(tick: Tick)`**: Triggered for every incoming tick event.
- **`on_after_trading()`**: Invoked after market close and daily settlement.
- **`on_expiry(event)`**: Invoked upon futures or options contract expiry.
- **`on_stop()`**: Invoked once when the backtest or live session terminates.

Sources: [python/akquant/strategy.py:46-110](), [src/engine/core.rs:157-190]()

---

## StrategyContext API

`StrategyContext` is the low-level interface to the Rust engine, providing thread-safe, high-performance state queries via PyO3 [src/context.rs:25-108]().

| Property / Method | Return Type | Description |
|:---|:---|:---|
| `cash` | `Decimal` / `float` | Current available cash in the account [src/context.rs:112](). |
| `positions` | `Dict[str, Decimal]` | Map of symbol to current position size [src/context.rs:114](). |
| `available_positions` | `Dict[str, Decimal]` | Map of symbol to available position size (T+1 aware) [src/context.rs:115](). |
| `active_orders` | `List[Order]` | List of all non-terminal active orders [src/context.rs:119](). |
| `closed_trades` | `List[ClosedTrade]` | List of recently finalized round-trip trades [src/context.rs:120](). |
| `get_position(symbol)` | `Decimal` | Get current holding quantity for a symbol. |
| `get_available_position(symbol)` | `Decimal` | Get quantity available for sale (T+1 rule). |
| `get_position_entry_price(symbol)` | `Decimal` | Get average entry price of current position. |
| `current_time` | `int` | Current engine timestamp in nanoseconds UTC [src/context.rs:118](). |

Sources: [src/context.rs:25-154](), [python/akquant/akquant.pyi:1-100]()

---

## Trading API

The Trading API is implemented in helper modules and injected directly into the `Strategy` class instance at runtime [python/akquant/strategy.py:123-203]().

### Order Execution Methods
- **`buy(symbol, quantity, price=None, order_type=OrderType.Market, ...)`**: Submit a buy/long order [python/akquant/strategy.py:124]().
- **`sell(symbol, quantity, price=None, order_type=OrderType.Market, ...)`**: Submit a sell/reduce-long order [python/akquant/strategy.py:196]().
- **`short(symbol, quantity, price=None, order_type=OrderType.Market, ...)`**: Open a short position [python/akquant/strategy.py:199]().
- **`cover(symbol, quantity, price=None, order_type=OrderType.Market, ...)`**: Cover/close a short position [python/akquant/strategy.py:143]().
- **`order_target(symbol, target, ...)`**: Adjust position quantity for a symbol to hit an absolute target size [python/akquant/strategy.py:178]().
- **`order_target_percent(target_percent, symbol, ...)`**: Rebalance position size so target market value matches a percentage of total equity [python/akquant/strategy.py:181]().
- **`rebalance_weights(weights_dict, ...)`**: Rebalance portfolio positions across multiple symbols given target weight fractions [python/akquant/strategy.py:190]().
- **`cancel_order(order_id)`**: Cancel a specific pending order by ID or `OrderReceipt` [python/akquant/strategy.py:136]().
- **`cancel_all_orders(symbol=None)`**: Cancel all open orders globally or filtered by symbol [python/akquant/strategy.py:130]().

### Sizers and Position Management
Strategies can use sizers (e.g., `FixedSize`, `PercentSizer`) to dynamically compute order sizes. Position management is encapsulated by the `Position` helper class [python/akquant/strategy.py:56]():

```python
# Position helper usage inside Strategy
pos = self.get_position_obj("600000.SH")
if pos.size > 0:
    print(f"Holding {pos.size}, Available to sell: {pos.available}, Avg Price: {pos.avg_price}")
```

Sources: [python/akquant/strategy.py:56-203](), [python/akquant/strategy_position.py:1-34]()

---

## Data Access, Indicators, and Scheduling

### Data Access and History Buffers
Strategies query historical windows via the underlying zero-copy `HistoryBuffer`:
- **`get_history(count, symbol="...", field="close")`**: Returns a NumPy array of historical field values [python/akquant/strategy.py:79]().
- **`get_history_df(count, symbol="...")`**: Returns a Pandas DataFrame with OHLCV data for the specified symbol [python/akquant/strategy.py:80]().
- **`set_history_depth(depth)`**: Configures history buffer sizing [python/akquant/strategy.py:83]().

### Indicators and Declarative API (`self.I()`)
AKQuant supports built-in high-performance Rust indicators as well as user-defined declarative indicator binding using `self.I()`:
- Declarative wrapping automatically wires indicator outputs into charting payloads (`lwc` module) and backtest analytics.
- TA-Lib compatibility layer allows direct invocation of technical analysis functions over numpy arrays.

### Time and Scheduling
- **`schedule(trigger_time, payload)`**: Schedule a one-off callback [python/akquant/strategy.py:116]().
- **`schedule_daily(time_str, payload)`**: Schedule a daily recurring event (e.g., `"14:55:00"`) [python/akquant/strategy.py:117]().
- **`now()`**: Returns current strategy timestamp as a timezone-aware datetime [python/akquant/strategy.py:121]().

Sources: [python/akquant/strategy.py:79-122](), [python/akquant/indicator_script.py:1-61]()

---

## Functional Strategy APIs

When using functional strategy APIs (e.g., passing functions directly to `run_backtest`), AKQuant wraps the functional logic into an internal strategy adapter class that maps input parameters and callables to the standard lifecycle hooks (`on_bar`, `on_start`, etc.).

Sources: [python/akquant/backtest/engine.py:79-90](), [python/akquant/strategy.py:182-205]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/data/batch.rs](src/data/batch.rs)
- [src/data/client.rs](src/data/client.rs)
- [src/data/columns.rs](src/data/columns.rs)
- [src/data/feed.rs](src/data/feed.rs)
- [src/data/parquet_stream.rs](src/data/parquet_stream.rs)
- [src/model/market_data.rs](src/model/market_data.rs)
- [src/model/order.rs](src/model/order.rs)
- [src/model/types.rs](src/model/types.rs)

</details>



This page documents the core data structures used throughout AKQuant for representing market data, trading orders, instruments, analytics, and snapshots. These models are implemented in Rust with PyO3 bindings to provide high performance and type safety while exposing a flexible Python API.

For configuration models like `BacktestConfig`, see [Configuration Objects](); for enumerations like `OrderType`, `OrderStatus`, and `AssetType`, see [Enumerations]().

## Overview

AKQuant data models bridge high-level strategy logic with the high-performance Rust core engine. All monetary and price fields use `rust_decimal::Decimal` internally to prevent floating-point inaccuracies, with automatic conversion to/from Python `float` types through PyO3 getter/setter methods. Timestamps are universally stored as Unix nanoseconds (`i64`).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ND[""Market Data & Orders""]
    end

    subgraph "CodeEntitySpace"
        direction TB
        BAR["Bar<br/>src/model/market_data.rs"]
        TICK["Tick<br/>src/model/market_data.rs"]
        ORDER["Order<br/>src/model/order.rs"]
        TRADE["Trade<br/>src/model/order.rs"]
        INSTRUMENT["Instrument<br/>src/model/instrument.rs"]
        CLOSED["ClosedTrade<br/>python/akquant/akquant.pyi"]
        SNAPSHOT["InstrumentSnapshot<br/>src/context.rs"]
    end

    ND --> BAR
    ND --> TICK
    ND --> ORDER
    ND --> TRADE
    ND --> INSTRUMENT
    ND --> CLOSED
    ND --> SNAPSHOT
```
Sources: [src/model/market_data.rs:21-216](), [src/model/order.rs:142-221]()

---

## Market Data Models

### Bar

`Bar` represents OHLCV (Open-High-Low-Close-Volume) candlestick data and serves as the primary input unit for backtesting and strategy execution.

| Field | Rust Type | Python Type | Description |
|-------|-----------|-------------|-------------|
| `timestamp` | `i64` | `int` | Unix timestamp in nanoseconds. |
| `open` | `Decimal` | `float` | Opening price. |
| `high` | `Decimal` | `float` | Highest price. |
| `low` | `Decimal` | `float` | Lowest price. |
| `close` | `Decimal` | `float` | Closing price. |
| `volume` | `Decimal` | `float` | Trading volume. |
| `symbol` | `String` | `str` | Instrument identifier. |
| `extra` | `HashMap<String, f64>` | `dict[str, float]` | Custom fields for factors and indicators. |
| `freq` | `Option<String>` | `str \| None` | Period label (e.g., `"5min"`, `"1h"`), populated by aggregation engines. |
| `interval_start` | `Option<i64>` | `int \| None` | Interval start UTC nanoseconds (exclusive). |

```mermaid
graph TB
    subgraph "BarParsingPipeline"
        PYARR["BarColumns::from_py_arrays<br/>src/data/columns.rs"] --> RECON["reconstruct_bar<br/>src/data/columns.rs"]
        RECON --> BARMODEL["Bar Struct<br/>src/model/market_data.rs"]
    end
```
Sources: [src/model/market_data.rs:22-56](), [src/data/columns.rs:65-192]()

### Tick

`Tick` represents point-in-time price and volume data for high-frequency trading or order-book telemetry.

| Field | Rust Type | Python Type | Description |
|-------|-----------|-------------|-------------|
| `timestamp` | `i64` | `int` | Unix timestamp in nanoseconds. |
| `price` | `Decimal` | `float` | Last traded price. |
| `volume` | `Decimal` | `float` | Cumulative volume. |
| `symbol` | `String` | `str` | Instrument identifier. |

Sources: [src/model/market_data.rs:201-218]()

---

## Order Management Models

### Order

`Order` tracks the complete lifecycle of a trading instruction across simple and complex order topologies (`StopTrail`, `OCO`, `Bracket`).

| Field | Rust Type | Python Type | Description |
|-------|-----------|-------------|-------------|
| `id` | `String` | `str` | Unique order identifier. |
| `symbol` | `String` | `str` | Instrument symbol. |
| `side` | `OrderSide` | `OrderSide` | `Buy` or `Sell`. |
| `order_type` | `OrderType` | `OrderType` | `Market`, `Limit`, `StopMarket`, etc. |
| `quantity` | `Decimal` | `float` | Total order quantity. |
| `price` | `Option<Decimal>` | `float \| None` | Limit price. |
| `time_in_force` | `TimeInForce` | `TimeInForce` | Order duration rule (`GTC`, `IOC`, `FOK`). |
| `trigger_price` | `Option<Decimal>` | `float \| None` | Stop trigger price. |
| `trail_offset` | `Option<Decimal>` | `float \| None` | Trailing stop offset. |
| `trail_reference_price` | `Option<Decimal>` | `float \| None` | Trailing stop reference price. |
| `graph_id` | `Option<String>` | `str \| None` | Complex order graph ID. |
| `parent_order_id` | `Option<String>` | `str \| None` | Parent order ID for brackets/OCO. |
| `order_role` | `OrderRole` | `OrderRole` | Role in complex orders (`Entry`, `StopLoss`, etc.). |
| `position_effect` | `PositionEffect` | `PositionEffect` | Position action (`Open`, `Close`, `Auto`, etc.). |
| `status` | `OrderStatus` | `OrderStatus` | Current state (`New`, `Filled`, `Cancelled`, etc.). |
| `filled_quantity` | `Decimal` | `float` | Cumulative filled quantity. |
| `average_filled_price` | `Option<Decimal>` | `float \| None` | VWAP of all fills. |
| `created_at` | `i64` | `int` | Creation timestamp (ns). |
| `updated_at` | `i64` | `int` | Last update timestamp (ns). |
| `commission` | `Decimal` | `float` | Accumulated commission. |
| `tag` | `String` | `str` | Strategy or user-defined tag. |
| `reject_reason` | `String` | `str` | Reason for rejection, if applicable. |

Sources: [src/model/order.rs:142-221]()

### Trade

`Trade` represents an individual execution fill event. Multiple `Trade` records map to a single `Order` during partial fills.

| Field | Rust Type | Python Type | Description |
|-------|-----------|-------------|-------------|
| `id` | `String` | `str` | Unique trade execution identifier. |
| `order_id` | `String` | `str` | Parent order identifier. |
| `symbol` | `String` | `str` | Instrument symbol. |
| `quantity` | `Decimal` | `float` | Executed quantity in this fill. |
| `price` | `Decimal` | `float` | Execution price. |
| `commission` | `Decimal` | `float` | Commission charged for this fill. |
| `timestamp` | `i64` | `int` | Execution timestamp in nanoseconds. |

Sources: [src/model/order.rs:338-360]()

---

## Instrument and Snapshot Models

### Instrument

`Instrument` defines the static properties, contract specifications, and margin rules for a tradable asset.

| Field | Rust Type | Python Type | Description |
|-------|-----------|-------------|-------------|
| `symbol` | `String` | `str` | Instrument identifier code. |
| `asset_type` | `AssetType` | `AssetType` | Asset class (`Stock`, `Futures`, `Option`, etc.). |
| `tick_size` | `Decimal` | `float` | Minimum price fluctuation step. |
| `multiplier` | `Decimal` | `float` | Contract size multiplier. |
| `margin_ratio` | `Decimal` | `float` | Margin requirement percentage/ratio. |
| `lot_size` | `Decimal` | `float` | Minimum trading lot size. |
| `strike_price` | `Option<Decimal>` | `float \| None` | Option strike price. |
| `expiry_date` | `Option<u32>` | `int \| None` | Expiration date formatted as `YYYYMMDD`. |

Sources: [python/akquant/akquant.pyi:347-362]()

### InstrumentSnapshot

`InstrumentSnapshot` captures real-time instrument state, prices, Greeks, and auxiliary market context during simulation or live trading.

| Field | Rust/Python Type | Description |
|-------|------------------|-------------|
| `symbol` | `str` | Instrument identifier. |
| `last_price` | `float` | Most recent trading price. |
| `high_price` | `float` | Session high price. |
| `low_price` | `float` | Session low price. |
| `volume` | `float` | Accumulated session volume. |
| `open_interest` | `float` | Open interest (futures/options). |
| `bid_price` / `ask_price` | `float` | Top of book quote prices. |

Sources: [src/context.rs:113-136]()

---

## Analytics Models

### ClosedTrade

`ClosedTrade` aggregates a complete trade lifecycle from entry to full exit, utilized in performance attribution and reporting.

| Field | Python Type | Description |
|-------|-------------|-------------|
| `symbol` | `str` | Instrument symbol. |
| `entry_time` | `int` | Position entry timestamp (ns). |
| `exit_time` | `int` | Position exit timestamp (ns). |
| `entry_price` | `float` | Average weighted entry price. |
| `exit_price` | `float` | Average weighted exit price. |
| `quantity` | `float` | Total shares/contracts traded. |
| `pnl` | `float` | Realized net profit and loss. |
| `return_pct` | `float` | Percentage return on trade. |
| `mae` | `float` | Maximum Adverse Excursion during holding period. |
| `mfe` | `float` | Maximum Favorable Excursion during holding period. |

Sources: [python/akquant/akquant.pyi:376-391]()

---

## Serialization and Data Flow Architecture

The data models support zero-copy conversions via NumPy/Polars arrays during batch ingestion, as well as MessagePack serialization for checkpointing and inter-thread messaging.

```mermaid
sequenceDiagram
    participant PY as "Python Runtime"
    participant BC as "BarColumns<br/>src/data/columns.rs"
    participant CLN as "SimulatedDataClient<br/>src/data/client.rs"
    participant ENG as "PipelineRunner<br/>src/pipeline/"

    PY->>BC: from_py_arrays(timestamps, opens, ...)
    BC->>CLN: add_bar_columns(columns)
    Note over CLN: Zero-Copy SoA Storage
    CLN->>ENG: next() yields Bar event
```
Sources: [src/data/columns.rs:65-168](), [src/data/client.rs:132-185]()

---

# Page: Configuration Objects

# Configuration Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/runtime_config.md](docs/en/advanced/runtime_config.md)
- [docs/zh/advanced/runtime_config.md](docs/zh/advanced/runtime_config.md)
- [python/akquant/__init__.py](python/akquant/__init__.py)
- [python/akquant/backtest/__init__.pyi](python/akquant/backtest/__init__.pyi)
- [python/akquant/config.py](python/akquant/config.py)
- [tests/test_live_public_api.py](tests/test_live_public_api.py)
- [tests/test_volume_limit.py](tests/test_volume_limit.py)

</details>



This page documents the configuration dataclasses used to set up and control backtest execution in AKQuant. These objects provide a structured, type-safe way to configure capital, fees, risk limits, instrument properties, and execution settings.

## Purpose and Scope

AKQuant uses a hierarchical configuration system built on Python dataclasses. The core configuration objects are:

1.  **`BacktestConfig`**: Top-level configuration for the entire backtest simulation scenario.
2.  **`StrategyConfig`**: Account-level settings including capital, fees, and execution rules.
3.  **`InstrumentConfig`**: Asset-level settings for specific instruments (multiplier, margin, etc.).
4.  **`RiskConfig`**: Safety constraints and risk management rules.
5.  **`ChinaFuturesConfig` / `ChinaOptionsConfig` / `ChinaStockConfig`**: Market-specific configurations for the Chinese derivatives and stock markets.

These objects are typically passed to `run_backtest()` either directly or via the `config` parameter for centralized configuration management.

Sources: [python/akquant/config.py:13-74](), [python/akquant/__init__.py:36-52]()

---

## Configuration Hierarchy and Data Flow

The configuration system follows a nested structure where specific settings can override global defaults.

### Code Entity Association Map

This diagram associates the configuration classes with their roles in the system initialization.

```mermaid
graph TD
    subgraph "Python Configuration Space"
        BC["BacktestConfig (Top Level)"]
        SC["StrategyConfig (Account)"]
        IC["InstrumentConfig (Asset)"]
        RC["RiskConfig (Safety)"]
    end

    subgraph "Core Engine Space"
        ENG["Engine (Rust/PyO3)"]
        PORT["Portfolio (rust_decimal)"]
        RM["RiskManager (src/risk/rule.rs)"]
        MM["MarketModel (src/market/mod.rs)"]
    end

    BC -- "defines simulation range" --> ENG
    SC -- "sets initial_cash" --> PORT
    RC -- "applies rules" --> RM
    IC -- "defines multipliers/margin" --> MM
    SC -- "contains" --> RC
    BC -- "contains" --> SC
```

Sources: [python/akquant/config.py:25-73]()

---

## BacktestConfig

`BacktestConfig` defines the overall simulation scenario, including the time range, the universe of assets, and execution defaults.

### Definition
[python/akquant/config.py:252-273]()

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `strategy_config` | `StrategyConfig` | Strategy and account settings. |
| `start_time` | `Optional[Union[str, date, datetime]]` | Simulation start bound. |
| `end_time` | `Optional[Union[str, date, datetime]]` | Simulation end bound. |
| `instruments` | `Optional[List[str]]` | List of symbols to include. |
| `instruments_config` | `Optional[Dict[str, InstrumentConfig]]` | Detailed asset properties. |
| `benchmark` | `Optional[str]` | Benchmark symbol for relative metrics. |
| `timezone` | `str` | Timezone (default: "Asia/Shanghai"). |
| `history_depth` | `int` | Depth of `HistoryBuffer` for technical indicators. |

Sources: [python/akquant/config.py:252-273]()

---

## StrategyConfig

`StrategyConfig` manages account-level parameters and default execution costs. It acts as the primary container for the `RiskConfig`.

### Definition
[python/akquant/config.py:210-249]()

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `initial_cash` | `float` | `1,000,000.0` | Starting capital. |
| `commission_rate` | `float` | `0.0` | Default commission (e.g., 0.0003 for 3bps). |
| `slippage` | `Union[float, Dict[str, Any]]` | `0.0` | Default slippage policy. |
| `volume_limit_pct`| `float` | `0.0` | Max volume participation per bar (0.0 means unlimited). |
| `risk` | `RiskConfig` | `RiskConfig()` | Risk management rules. |
| `account_mode` | `str` | `"cash"` | `"cash"` or `"margin"` for credit trading. |

Sources: [python/akquant/config.py:210-249](), [tests/test_volume_limit.py:91-100]()

---

## InstrumentConfig

Defines properties for specific assets. This is crucial for non-equity assets like Futures and Options where multipliers and margin rules vary. It supports product presets like `ETF_OPTION` and `CONVERTIBLE_BOND`.

### Definition
[python/akquant/config.py:120-190]()

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `symbol` | `str` | **Required** | Instrument identifier. |
| `asset_type` | `InstrumentAssetTypeInput` | `STOCK` | `STOCK`, `FUTURES`, `FUND`, `OPTION`, or product preset. |
| `multiplier` | `float` | `1.0` | Contract size (e.g., 300 for IF futures). |
| `margin_ratio` | `float` | `1.0` | Margin requirement (0.1 = 10% margin). |
| `tick_size` | `float` | `0.01` | Minimum price increment. |
| `lot_size` | `int` | `1` | Minimum trading unit (e.g., 100 for A-shares). |

**Option-specific fields**: `option_type` (CALL/PUT), `strike_price`, `expiry_date`, `underlying_symbol`, `option_margin_model`.

Sources: [python/akquant/config.py:120-190]()

---

## RiskConfig

Configures the `RiskManager` to intercept orders that violate safety constraints. Rules are enforced in a sequential pipeline.

### Definition
[python/akquant/config.py:171-207]()

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `max_position_pct` | `float` | Max market value of one symbol as % of total equity. |
| `max_order_size` | `float` | Max quantity per single order. |
| `max_order_value` | `float` | Max notional value per single order. |
| `max_account_drawdown`| `float` | Global drawdown limit (0.2 = 20%). |
| `max_daily_loss` | `float` | Max loss allowed in a single trading day. |
| `check_cash` | `bool` | Whether to pre-check cash/margin before order submission. |
| `restricted_list` | `List[str]` | List of symbols forbidden for trading. |

### Risk Rule Enforcement Flow

```mermaid
graph LR
    O["Order"] --> RM["RiskManager::check()"]
    subgraph "Risk Rules Pipeline"
        RM --> RL["RestrictedListRule"]
        RL --> MOS["MaxOrderSizeRule"]
        MOS --> MOV["MaxOrderValueRule"]
        MOV --> MPS["MaxPositionSizeRule"]
        MPS --> CM["CashMarginRule"]
    end
    CM --> RESULT{Accepted?}
    RESULT -- "Yes" --> EXEC["ExecutionClient"]
    RESULT -- "No" --> REJ["on_reject() callback"]
```

Sources: [python/akquant/config.py:171-207]()

---

## China Market Configurations

For detailed simulation of the Chinese market (T+1 rules, specific sessions, and complex fee structures), AKQuant provides specialized configuration classes.

### ChinaStockConfig
Configures Chinese stock market rules, including stamp tax and transfer fees.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `stamp_tax_rate` | `float` | Stamp duty rate on sales (e.g., 0.0005). |
| `transfer_fee_rate` | `float` | Transfer fee rate (e.g., 0.00001). |
| `min_commission` | `float` | Minimum commission per order (e.g., 5.0 CNY). |

Sources: [python/akquant/config.py:36-52]()

### ChinaFuturesConfig
Configures futures trading rules, including per-prefix commissions and trading sessions.

| Class / Field | Purpose |
| :--- | :--- |
| `ChinaFuturesFeeConfig` | Defines `commission_rate` and `min_commission` per contract. |
| `ChinaFuturesSessionConfig` | Defines night and day session ranges. |
| `ChinaFuturesConfig` | Aggregates fee and session maps. |

Sources: [python/akquant/config.py:38-41]()

### ChinaOptionsConfig
Specifically for the Chinese exchange-traded option markets (e.g., 50ETF/300ETF options).

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `commission_per_contract` | `float` | Fixed fee per contract. |
| `exercise_fee` | `float` | Fee charged upon option exercise. |

Sources: [python/akquant/config.py:42-44]()

---

## Implementation Details

### Data Type Conversion
Configuration values provided in Python as `float` or primitive types are validated and converted when passed to the core execution engine. This ensures absolute precision in financial calculations like margin requirements and equity tracking.

Sources: [python/akquant/config.py:1-74]()

### Validation Logic
Configuration objects perform sanity checks during initialization:
1. `tick_size`, `lot_size`, and `multiplier` must be strictly positive.
2. `margin_ratio` must be non-negative.
3. Slippage and commission policies must conform to expected schema dicts or numeric types.

Sources: [python/akquant/config.py:89-99]()

---

# Page: Enumerations

# Enumerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/calendar/mod.rs](src/calendar/mod.rs)
- [src/calendar/python.rs](src/calendar/python.rs)
- [src/calendar/resolver.rs](src/calendar/resolver.rs)
- [src/calendar/schedule.rs](src/calendar/schedule.rs)
- [src/calendar/trading_calendar.rs](src/calendar/trading_calendar.rs)
- [src/model/types.rs](src/model/types.rs)
- [tests/test_session_config.py](tests/test_session_config.py)
- [tests/test_session_matching.py](tests/test_session_matching.py)
- [tests/test_session_resolver.py](tests/test_session_resolver.py)

</details>



This page documents all enumeration types exposed by AKQuant. Enumerations provide type-safe constants for configuring strategies, orders, and execution behavior. All enumerations are implemented in Rust with PyO3 bindings for Python access, with corresponding mirror classes in Python for configuration validation.

---

## Purpose and Scope

AKQuant defines core enumerations that control:

- **Asset classification**: `AssetType`, `OptionType`, `SettlementType`.
- **Order specification**: `OrderType`, `OrderSide`, `OrderStatus`, `TimeInForce`, `OrderRole`, `PositionEffect`.
- **Execution control**: `ExecutionMode`, `TradingSession`.

The Rust-side enumerations are implemented as `#[pyclass]` types in [src/model/types.rs:70-273]() with equality comparison, hashing, and serialization support. They are exposed to Python as immutable singleton instances.

---

## Asset Type Enumerations

### AssetType

Defines the category of financial instrument. The system uses this to dispatch margin calculations and settlement logic.

**Variants:**

| Variant | Description | Implementation Detail |
|---------|-------------|-----------------------|
| `Stock` | Equity securities | Handled by `Stock` logic in [src/model/types.rs:96]() |
| `Fund` | Mutual funds | Handled by `Fund` logic in [src/model/types.rs:97]() |
| `Futures` | Futures contracts | Handled by `Futures` logic in [src/model/types.rs:98]() |
| `Option` | Options contracts | Handled by `Option` logic in [src/model/types.rs:99]() |
| `Crypto` | Cryptocurrency | Handled by `Crypto` logic in [src/model/types.rs:100]() |
| `Forex` | Foreign Exchange | Handled by `Forex` logic in [src/model/types.rs:101]() |

Sources: [src/model/types.rs:92-102]()

### OptionType

Specifies the option contract direction.

**Variants:**

| Variant | Description |
|---------|-------------|
| `Call` | Right to buy the underlying asset |
| `Put` | Right to sell the underlying asset |

Sources: [src/model/types.rs:111-117]()

### SettlementType

Defines how contracts are handled at expiry or during settlement cycles.

**Variants:**

| Variant | Description |
|---------|-------------|
| `Physical` | Physical delivery of the underlying asset |
| `Cash` | Cash-settled based on final price |
| `ForceClose` | Forced liquidation at expiry |

Sources: [src/model/types.rs:70-77]()

---

## Order Specification Enumerations

### OrderType

Defines the order execution conditions and trigger logic.

**Variants:**

| Variant | Description |
|---------|-------------|
| `Market` | Execute immediately at best available price |
| `Limit` | Execute only at specified price or better |
| `StopMarket` | Market order triggered when price crosses threshold |
| `StopLimit` | Limit order triggered when price crosses threshold |
| `OCO` | One-Cancels-the-Other complex order |
| `Bracket` | Entry order with attached Take Profit and Stop Loss |
| `StopTrail` | Trailing stop market order |
| `StopTrailLimit`| Trailing stop limit order |

Sources: [src/model/types.rs:144-156]()

### OrderStatus

Tracks the lifecycle state of an order within the engine.

**Variants:**

| Variant | Description | Terminal State |
|---------|-------------|----------------|
| `New` | Created but not yet submitted | No |
| `Submitted` | Sent to execution system | No |
| `PartiallyFilled`| Executed for part of the quantity | No |
| `Filled` | Completely executed | Yes |
| `Cancelled` | User-cancelled | Yes |
| `Rejected` | Failed risk check or validation | Yes |
| `Expired` | Time-in-force condition met | Yes |

Sources: [src/model/types.rs:239-249]()

### OrderSide

Specifies the direction of the trade.

**Variants:**

| Variant | Description |
|---------|-------------|
| `Buy` | Long position entry or short cover |
| `Sell` | Short position entry or long exit |

Sources: [src/model/types.rs:186-191]()

### PositionEffect

Controls how an order interacts with existing positions, specifically for markets with T+1 or distinct open/close semantics (e.g., China Futures).

**Variants:**

| Variant | Description |
|---------|-------------|
| `Auto` | Engine automatically determines open/close |
| `Open` | Explicitly open a new position |
| `Close` | Close an existing position |
| `CloseToday` | Close position opened today (T+0) |
| `CloseYesterday`| Close position opened on previous days |

Sources: [src/model/types.rs:200-210]()

### TimeInForce

Specifies order validity duration.

**Variants:**

| Variant | Full Name | Description |
|---------|-----------|-------------|
| `GTC` | Good Till Cancelled | Remains active until filled or cancelled |
| `IOC` | Immediate Or Cancel | Fill immediately, cancel remainder |
| `FOK` | Fill Or Kill | Fill completely or cancel entirely |
| `Day` | Good for Day | Valid until end of trading day |

Sources: [src/model/types.rs:260-267]()

---

## Execution and Session Enumerations

### ExecutionMode

Controls when and at what price orders are matched against market data during simulation.

**Variants:**

| Variant | Match Timing | Match Price |
|---------|--------------|-------------|
| `CurrentClose` | Same bar as signal | Bar close price (Cheat-on-Close) |
| `NextOpen` | Next bar after signal | Bar open price (Realistic) |
| `NextClose` | Next bar after signal | Bar close price |
| `NextAverage` | Next bar after signal | Average price (TWAP/VWAP simulation) |
| `NextHighLowMid`| Next bar after signal | Midpoint of High and Low |

Sources: [src/model/types.rs:270-280]()

### TradingSession

Indicates the current market session status within the unified calendar and session resolver.

**Variants:**

| Variant | Description |
|---------|-------------|
| `Closed` | Market is closed |
| `OpeningAuction` | Opening call auction |
| `AuctionHold` | Auction matching / hold phase |
| `Continuous` | Continuous trading session |
| `Break` | Midday or intra-day break |
| `ClosingAuction` | Closing call auction |
| `PostClose` | Post-market trading / settlement |

Sources: [src/calendar/resolver.rs:131-141](), [tests/test_session_config.py:27-35]()

---

## System Mapping: Code Entity Space

The following diagrams bridge the gap between natural language concepts and the specific code entities implementing them.

### Order Lifecycle Mapping
This diagram associates system states with the `OrderStatus` enumeration used in the Rust core.

```mermaid
graph TD
    subgraph "Natural Language"
        A["Order Created"]
        B["Sent to Execution"]
        C["Partially Done"]
        D["Fully Executed"]
        E["Validation Failed"]
    end

    subgraph "Code Entity Space (OrderStatus)"
        A1["OrderStatus::New"]
        B1["OrderStatus::Submitted"]
        C1["OrderStatus::PartiallyFilled"]
        D1["OrderStatus::Filled"]
        E1["OrderStatus::Rejected"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
```
Sources: [src/model/types.rs:239-249]()

### Asset Configuration Mapping
This diagram maps instrument categories to the `AssetType` Rust enum.

```mermaid
graph LR
    subgraph "Strategy Space (Python)"
        PC1["AssetType.Stock"]
        PC2["AssetType.Futures"]
        PC3["AssetType.Option"]
    end

    subgraph "Core Engine Space (Rust)"
        RC1["AssetType::Stock"]
        RC2["AssetType::Futures"]
        RC3["AssetType::Option"]
    end

    PC1 --> RC1
    PC2 --> RC2
    PC3 --> RC3
```
Sources: [src/model/types.rs:92-102]()

---

## Technical Implementation Details

### Rust-Python Bridge
All enumerations in `src/model/types.rs` use the `#[pyclass]` macro with `eq`, `eq_int`, and `from_py_object` properties. This allows them to be passed between the Rust engine and Python strategies without manual conversion.

- **Hashing**: Every enum implements `__hash__` using its integer representation [src/model/types.rs:80-84](), allowing them to be used as keys in Python dictionaries (e.g., in `Portfolio` position tracking).
- **Serialization**: Enums derive `serde::Serialize` and `serde::Deserialize` for checkpointing and state persistence [src/model/types.rs:71]().
- **Stub Generation**: `pyo3_stub_gen` is used to register type hooks for the compiled Rust enums, ensuring type safety in Python development [src/model/types.rs:4-68]().

Sources: [src/model/types.rs:1-285]()

---

# Page: Feed Adapters and Data Utilities

# Feed Adapters and Data Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/analyzer_plugin_spec.md](docs/en/advanced/analyzer_plugin_spec.md)
- [docs/en/advanced/data_feed_adapter_spec.md](docs/en/advanced/data_feed_adapter_spec.md)
- [docs/zh/advanced/analyzer_plugin_spec.md](docs/zh/advanced/analyzer_plugin_spec.md)
- [docs/zh/advanced/data_feed_adapter_spec.md](docs/zh/advanced/data_feed_adapter_spec.md)
- [python/akquant/analyzer_plugin.py](python/akquant/analyzer_plugin.py)
- [python/akquant/data.py](python/akquant/data.py)
- [python/akquant/feed_adapter.py](python/akquant/feed_adapter.py)
- [python/akquant/mcp/service/data.py](python/akquant/mcp/service/data.py)
- [python/akquant/normalize.py](python/akquant/normalize.py)
- [python/akquant/schema.py](python/akquant/schema.py)
- [python/akquant/utils/__init__.py](python/akquant/utils/__init__.py)
- [tests/mcp_server/test_mcp_data.py](tests/mcp_server/test_mcp_data.py)
- [tests/test_data_catalog.py](tests/test_data_catalog.py)
- [tests/test_feed_adapter.py](tests/test_feed_adapter.py)
- [tests/test_fetch_akshare_symbol.py](tests/test_fetch_akshare_symbol.py)
- [tests/test_naive_timezone.py](tests/test_naive_timezone.py)
- [tests/test_normalize.py](tests/test_normalize.py)
- [tests/test_parquet_stream.py](tests/test_parquet_stream.py)

</details>



This page provides the API reference and technical specification for AKQuant's data ingestion layer, covering the `DataFeedAdapter` protocol, `FeedSlice`, built-in file and transformation adapters (`CSVFeedAdapter`, `ParquetFeedAdapter`, `ResampledFeedAdapter`, `ReplayFeedAdapter`), as well as normalization and schema utilities.

---

## FeedSlice and DataFeedAdapter Protocol

The `DataFeedAdapter` protocol abstracts external data sources, allowing `run_backtest` and related engines to request market data for specific symbols and time ranges without requiring a pre-allocated monolith DataFrame [docs/en/advanced/data_feed_adapter_spec.md:1-5]().

### `FeedSlice` Dataclass

`FeedSlice` defines the boundaries of a data request for a single symbol [python/akquant/feed_adapter.py:20-29]():

```python
@dataclass(frozen=True)
class FeedSlice:
    symbol: str
    start_time: pd.Timestamp | None = None
    end_time: pd.Timestamp | None = None
    timezone: str | None = None
```

- `symbol`: The target instrument identifier.
- `start_time` / `end_time`: Optional boundary timestamps for the query window.
- `timezone`: Timezone used to interpret naive boundaries and source index values (defaults to `Asia/Shanghai` when `None`) [python/akquant/feed_adapter.py:26-28]().

### `DataFeedAdapter` Protocol

Any object implementing the `DataFeedAdapter` protocol can be passed directly as the `data` argument to `run_backtest` [docs/en/advanced/data_feed_adapter_spec.md:3-4]() and `python/akquant/feed_adapter.py:31-38`():

```python
class DataFeedAdapter(Protocol):
    name: str

    def load(self, request: FeedSlice) -> pd.DataFrame:
        """Load market data for one request window."""
        ...
```

**Data Ingestion and Adaptation Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CSV["CSVFiles"]
        PARQ["ParquetFiles"]
        CUSTOM["CustomDatabases"]
    end

    subgraph "CodeEntitySpace"
        SLICES["FeedSlice(python/akquant/feed_adapter.py)"]
        ADAPTERS["DataFeedAdapter(python/akquant/feed_adapter.py)"]
        BASE["BasePandasFeedAdapter(python/akquant/feed_adapter.py)"]
        NORM["normalize.py(dataframe_to_arrays)"]
    end

    subgraph "RustEngineSpace"
        FEED["DataFeed(src/data/feed.rs)"]
        ENGINE["BacktestEngine"]
    end

    CSV -- "parsed_by" --> ADAPTERS
    PARQ -- "parsed_by" --> ADAPTERS
    CUSTOM -- "implemented_by" --> BASE
    ADAPTERS -- "returns" --> SLICES
    BASE -- "calls" --> NORM
    NORM -- "adds_to" --> FEED
    FEED -- "streams_events_to" --> ENGINE
```
Sources: [python/akquant/feed_adapter.py:20-38](), [src/data/feed.rs:42-101]()

---

## Built-in and Base Adapters

AKQuant provides base classes and file-based adapters to normalize data sources into canonical OHLCV schemas [python/akquant/feed_adapter.py:49-75]().

### `BasePandasFeedAdapter`

`BasePandasFeedAdapter` handles column standardization, timestamp indexing, and time-range clipping for pandas-backed data sources [python/akquant/feed_adapter.py:49-95]().

- `normalize(frame, symbol)`: Ensures required columns (`open`, `high`, `low`, `close`, `volume`) exist, sets datetime indices, and adds the `symbol` column [python/akquant/feed_adapter.py:55-70]().
- `_clip_time_range(frame, start_time, end_time, timezone)`: Filters records against the requested `FeedSlice` window [python/akquant/feed_adapter.py:76-95]().

### File-Based Adapters

- **`CSVFeedAdapter`**: Reads CSV files via `pd.read_csv` using a path template containing `{symbol}` [docs/en/advanced/data_feed_adapter_spec.md:61]().
- **`ParquetFeedAdapter`**: Reads Parquet files via `pd.read_parquet` using a matching path template [docs/en/advanced/data_feed_adapter_spec.md:62]().

Sources: [python/akquant/feed_adapter.py:49-95](), [docs/en/advanced/data_feed_adapter_spec.md:57-64]()

---

## Resampled and Replay Adapters

Adapters can be dynamically transformed using transformation views for multi-timeframe or historical replay workflows [python/akquant/feed_adapter.py:98-175]().

### `ResampledFeedAdapter`
Created via `BasePandasFeedAdapter.resample(freq, agg, label, closed, emit_partial)` [python/akquant/feed_adapter.py:98-114](). It aggregates OHLCV time series data to a lower frequency using configurable pandas resampling rules (e.g., first for open, max for high, min for low, last for close, sum for volume) [python/akquant/feed_adapter.py:178-185]().

### `ReplayFeedAdapter`
Created via `BasePandasFeedAdapter.replay(...)` [python/akquant/feed_adapter.py:115-175](). It aligns minute or high-frequency bars to trading sessions and market hours (e.g., A-share mid-day trading breaks), utilizing `WindowAggregator` to emit structured session-aware bars [tests/test_feed_adapter.py:100-145]().

Sources: [python/akquant/feed_adapter.py:98-185](), [tests/test_feed_adapter.py:58-145]()

---

## Normalization and Schema Utilities

Data frames and raw arrays undergo strict standardization via the normalization funnel defined in `normalize.py` and `schema.py` [python/akquant/normalize.py:1-15]().

### Normalization Pipeline Functions

- `dataframe_to_arrays(df, symbol, tz)`: Converts a `pd.DataFrame` into the 9-tuple required by `DataFeed.add_arrays`, handling timezone localization and numerical extraction [python/akquant/normalize.py:119-197]().
- `dataframe_to_bars(df, symbol, column_map, tz)`: Converts a DataFrame into a `List[Bar]`, applying column mapping and second-to-nanosecond timestamp correction [python/akquant/normalize.py:200-210]().
- `_timestamps_to_utc_ns(dt_like, tz)`: Coerces timestamp columns or indices into UTC `int64` nanosecond numpy arrays [python/akquant/normalize.py:54-94]().
- `resolve_columns(df)`: Maps input columns against standard field aliases (`COLUMN_ALIASES`) [python/akquant/normalize.py:97-116]().

**Normalization Funnel Architecture**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        DFIN["Pandas/Polars/Arrow Input"]
    end

    subgraph "CodeEntitySpace"
        RESOLVE["resolve_columns(python/akquant/normalize.py)"]
        TS["_timestamps_to_utc_ns(python/akquant/normalize.py)"]
        ARR_CONV["dataframe_to_arrays(python/akquant/normalize.py)"]
        BAR_CONV["dataframe_to_bars(python/akquant/normalize.py)"]
    end

    subgraph "RustEngineSpace"
        RUST_ARR["from_arrays(python/akquant/akquant.py)"]
        RUST_BARS["List[Bar](src/data/feed.rs)"]
    end

    DFIN -- "raw_frame" --> RESOLVE
    RESOLVE -- "mapped_columns" --> TS
    TS -- "utc_ns_array" --> ARR_CONV
    TS -- "utc_ns_array" --> BAR_CONV
    ARR_CONV -- "9-tuple" --> RUST_ARR
    BAR_CONV -- "bars" --> RUST_BARS
```
Sources: [python/akquant/normalize.py:53-210](), [python/akquant/utils/__init__.py:10-33]()

### Supporting Utilities in `akquant.utils`

- `load_bar_from_df(...)`: Thin wrapper delegating to `dataframe_to_bars` [python/akquant/utils/__init__.py:10-33]().
- `fetch_akshare_symbol(...)`: Fetches daily A-share data from AKShare and maps column names [python/akquant/utils/__init__.py:36-114]().
- `parse_duration_to_bars(...)`: Estimates bar counts from duration strings (e.g., `"1y"`, `"3m"`) and frequencies [python/akquant/utils/__init__.py:117-169]().

Sources: [python/akquant/utils/__init__.py:10-169]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [examples/textbook/ch01_quickstart.py](examples/textbook/ch01_quickstart.py)
- [examples/textbook/ch08_options.py](examples/textbook/ch08_options.py)
- [examples/textbook/ch11_optimization.py](examples/textbook/ch11_optimization.py)
- [pyproject.toml](pyproject.toml)
- [python/akquant/backtest/engine.py](python/akquant/backtest/engine.py)
- [python/akquant/strategy.py](python/akquant/strategy.py)
- [python/akquant/strategy_trading_api.py](python/akquant/strategy_trading_api.py)
- [scripts/dev-check.sh](scripts/dev-check.sh)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_strategy_extras.py](tests/test_strategy_extras.py)

</details>



This page serves as the parent guide for contributors to the AKQuant project, covering the hybrid build system, testing infrastructure, CI/CD pipelines, and contribution workflow. As a high-performance quantitative trading framework combining a Rust core with a Python interface, developing for AKQuant requires familiarity with both ecosystems [Cargo.toml:1-14](), [pyproject.toml:5-47](). 

For detailed technical specifications, refer to the child pages:
- [Build System and Environment](#11.1)
- [Testing](#11.2)
- [CI/CD and Release](#11.3)
- [Contributing Guide](#11.4)

---

## 11.1 Build System and Environment

AKQuant utilizes a hybrid build system that integrates Rust compilation via `Cargo` with Python packaging via `maturin` [Cargo.toml:1-14](), [pyproject.toml:1-3](). This design allows performance-critical modules in the engine to run natively while exposing an ergonomic Python API [pyproject.toml:5-14](). 

Developers set up their environment using `uv` for fast dependency management and virtual environments, installing development extras and compiling the Rust extension in editable or development mode [CONTRIBUTING.md:34-51](). Version synchronization between Python (`pyproject.toml`) and Rust (`Cargo.toml`) is strictly enforced [CONTRIBUTING.md:105-109]().

```mermaid
graph TB
    subgraph "Source_Code"
        C_TOML["Cargo.toml"]
        P_TOML["pyproject.toml"]
        RUST_SRC["src/**/*.rs"]
        PY_SRC["python/akquant/**/*.py"]
    end
    
    subgraph "Compilation"
        MATURIN["maturin develop"]
        CARGO["cargo build"]
        PYO3["PyO3 Bindings"]
    end
    
    subgraph "Distribution"
        WHEEL["akquant-*.whl"]
    end
    
    C_TOML --> CARGO
    RUST_SRC --> CARGO
    CARGO --> PYO3
    P_TOML --> MATURIN
    PY_SRC --> MATURIN
    PYO3 --> MATURIN
    MATURIN --> WHEEL
    
    style C_TOML fill:#none
    style P_TOML fill:#none
    style MATURIN fill:#none
    style WHEEL fill:#none
```

For details, see [Build System and Environment](#11.1).

Sources: [Cargo.toml:1-14](), [pyproject.toml:1-107](), [CONTRIBUTING.md:29-51]()

---

## 11.2 Testing

The project maintains an extensive test suite covering unit logic, gateway contracts, MCP server tools, and regression checks [CONTRIBUTING.md:121-143](). Code quality is continuously validated using `ruff` for formatting and linting, alongside `mypy` for static type checking with pinned stub versions [pyproject.toml:93-166](), [.pre-commit-config.yaml:12-36]().

A key component of the test infrastructure is the **Golden Test Suite**, which compares current backtest results against verified baselines to detect unintended changes in financial calculations or order matching [CONTRIBUTING.md:132-143]().

```mermaid
graph TD
    subgraph "Test_Suites"
        PYTEST["uv run pytest"]
        GOLDEN["tests/golden/test_golden.py"]
        CARGO_TEST["scripts/cargo-test.sh"]
    end
    
    subgraph "Quality_Checks"
        RUFF["ruff check"]
        MYPY["mypy --config-file=pyproject.toml"]
    end
    
    PYTEST -->|Unit_and_Integration| CORE["Engine_Logic"]
    GOLDEN -->|Regression_Baselines| BASELINE["golden_baselines/"]
    CARGO_TEST -->|Rust_Unit_Tests| RUST_ENGINE["Rust_Event_Loop"]
    RUFF -->|Lint_Validation| PEP8["Code_Standards"]
    MYPY -->|Type_Safety| STUBS["Type_Annotations"]

    style PYTEST fill:#none
    style GOLDEN fill:#none
    style RUFF fill:#none
    style MYPY fill:#none
```

For details, see [Testing](#11.2).

Sources: [CONTRIBUTING.md:121-152](), [.pre-commit-config.yaml:1-49]()

---

## 11.3 CI/CD and Release

Continuous integration and delivery are managed via GitHub Actions workflows [CONTRIBUTING.md:156-164](). Automated pipelines handle multi-platform wheel compilation for Linux, macOS, and Windows, quality assurance on documentation links and API examples, and publication to PyPI upon git tag creation [.github/workflows/release.yml:1-224]().

Additionally, tooling under `scripts/` supports release verification (`check_release.py`) and metadata maintenance for registries such as `server.json` for Model Context Protocol (MCP) clients [pyproject.toml:54-60]().

For details, see [CI/CD and Release](#11.3).

Sources: [pyproject.toml:54-60](), [.github/workflows/release.yml:1-224]()

---

## 11.4 Contributing Guide

AKQuant adopts a simplified Git Flow branching model where `main` tracks stable releases and `dev` serves as the integration branch for daily development [CONTRIBUTING.md:9-13](). Contributors fork the repository, configure upstream remotes, and create feature or bug-fix branches [CONTRIBUTING.md:14-68]().

All submissions must pass local pre-commit hooks (`uv run pre-commit run --all-files`), comply with coding standards, maintain documentation parity, and include relevant tests before opening a Pull Request [CONTRIBUTING.md:73-85](), [CONTRIBUTING.md:156-164]().

For details, see [Contributing Guide](#11.4).

Sources: [CONTRIBUTING.md:1-169](), [.pre-commit-config.yaml:1-49]()

---

# Page: Build System and Environment

# Build System and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [examples/textbook/ch01_quickstart.py](examples/textbook/ch01_quickstart.py)
- [examples/textbook/ch08_options.py](examples/textbook/ch08_options.py)
- [examples/textbook/ch11_optimization.py](examples/textbook/ch11_optimization.py)
- [pyproject.toml](pyproject.toml)
- [python/akquant/backtest/engine.py](python/akquant/backtest/engine.py)
- [python/akquant/strategy.py](python/akquant/strategy.py)
- [python/akquant/strategy_trading_api.py](python/akquant/strategy_trading_api.py)
- [scripts/dev-check.sh](scripts/dev-check.sh)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_strategy_extras.py](tests/test_strategy_extras.py)

</details>



This page explains AKQuant's hybrid build system, which combines Rust compilation (via Cargo) with Python packaging (via `pyproject.toml`) through the Maturin build tool [pyproject.toml:1-3](), [Cargo.toml:1-13](). It also outlines how to set up a fully functional Rust and Python development environment for building, testing, and contributing to the framework.

---

## 1. Overview of Hybrid Build Architecture

AKQuant uses a dual-language build system where performance-critical components are compiled in Rust and exposed as native Python extension modules via PyO3 [pyproject.toml:6](), [Cargo.toml:11-16](). Maturin coordinates Cargo and Python's packaging pipeline to produce self-contained wheels [pyproject.toml:2]().

### Build System Orchestration

```mermaid
graph TB
    subgraph "Source_Code"
        RUST_SRC["RustSource<br/>src/**/*.rs"]
        PY_SRC["PythonSource<br/>python/akquant/**/*.py"]
    end
    
    subgraph "Build_Configuration"
        CARGO["Cargo.toml<br/>RustDependencies<br/>LibraryConfig"]
        PYPROJECT["pyproject.toml<br/>PythonMetadata<br/>BuildBackend"]
    end
    
    subgraph "Build_Process"
        MATURIN["Maturin<br/>BuildOrchestrator"]
        CARGO_BUILD["cargoBuild<br/>CompilesRustToCdylib"]
        PYO3["PyO3FFILayer<br/>TypeConversions<br/>PythonBindings"]
    end
    
    subgraph "Build_Artifacts"
        SO_FILE["akquant.so / .pyd<br/>NativeExtensionModule"]
        WHEEL["PythonWheel<br/>akquant-*.whl"]
    end
    
    RUST_SRC --> CARGO_BUILD
    CARGO --> CARGO_BUILD
    PYPROJECT --> MATURIN
    MATURIN --> CARGO_BUILD
    CARGO_BUILD --> PYO3
    PYO3 --> SO_FILE
    PY_SRC --> WHEEL
    SO_FILE --> WHEEL
```

Sources: [pyproject.toml:1-4](), [Cargo.toml:1-13]()

---

## 2. Cargo.toml Configuration & Rust Dependencies

The `Cargo.toml` file defines Rust package metadata, library targets, features, dependencies, and release profiles [Cargo.toml:1-51]().

### Package Metadata and Library Targets

The package version is maintained at `0.3.79` [Cargo.toml:3-3]() and must remain synchronized with `pyproject.toml` [pyproject.toml:7-7](). The library target defines dual crate types:

```toml
[lib]
name = "akquant"
crate-type = ["cdylib", "rlib"]
```

| Crate Type | Purpose in Hybrid Architecture |
|------------|---------------------------------|
| `cdylib` | Produces a C-compatible dynamic library loaded by Python as `akquant.akquant` [Cargo.toml:13-13](), [pyproject.toml:108-108]() |
| `rlib` | Produces a Rust static library for native unit testing and cross-crate integration [Cargo.toml:13-13]() |

Sources: [Cargo.toml:1-13]()

### Rust Dependency Graph

### Code Entity Space: Rust Dependency Mapping

```mermaid
graph LR
    AKQUANT["akquant"]
    
    subgraph "Python_Interop"
        PYO3["pyo3 0.29.2<br/>abi3-py310, chrono"]
        NUMPY_RS["numpy 0.29"]
        STUBGEN["pyo3-stub-gen 0.23.0"]
    end
    
    subgraph "Data_Processing"
        POLARS_RS["polars 0.55.2<br/>parquet, ipc"]
        RAYON["rayon 1.11<br/>ParallelProcessing"]
        SERDE["serde 1.0<br/>derive, rc"]
    end
    
    subgraph "Financial_Utilities"
        CHRONO["chrono 0.4<br/>serde"]
        DECIMAL["rust_decimal 1.40<br/>serde-with-str, maths"]
        UUID["uuid 1.20.0<br/>v4, fast-rng"]
        ANYHOW["anyhow 1.0"]
    end
    
    AKQUANT --> PYO3
    AKQUANT --> NUMPY_RS
    AKQUANT --> STUBGEN
    AKQUANT --> POLARS_RS
    AKQUANT --> RAYON
    AKQUANT --> SERDE
    AKQUANT --> CHRONO
    AKQUANT --> DECIMAL
    AKQUANT --> UUID
    AKQUANT --> ANYHOW
```

Sources: [Cargo.toml:15-39]()

### Compilation Profiles

Release builds apply link-time optimizations and symbol stripping to minimize binary footprints:

```toml
[profile.release]
strip = "symbols"
lto = "thin"
```

Sources: [Cargo.toml:46-51]()

---

## 3. pyproject.toml Configuration & Python Packaging

The `pyproject.toml` file declares PEP 517 build backends, PEP 621 project metadata, optional dependency extras, and tool configurations [pyproject.toml:1-166]().

### Build System and Package Metadata

```toml
[build-system]
requires = ["maturin>=1.0,<2.0"]
build-backend = "maturin"
```

Core runtime dependencies include data processing and typing libraries (`pandas>=2.2.0`, `numpy>=2.2.2`, `pyarrow>=14.0.0`, `polars>=0.20.0`, `pydantic>=2.0.0`) [pyproject.toml:39-47](). Optional dependency groups support `quantstats`, plotting (`plotly`), machine learning (`scikit-learn`, `torch`), documentation (`mkdocs`, `akshare`), and development tools (`pytest`, `ruff`, `mypy`) [pyproject.toml:61-103]().

Sources: [pyproject.toml:1-103]()

### Maturin Tool Settings

```toml
[tool.maturin]
features = ["pyo3/extension-module"]
python-source = "python"
module-name = "akquant.akquant"
include = [
    { path = "python/akquant/lwc/assets/*", format = ["sdist", "wheel"] },
]
```

- `python-source = "python"` points to the root of Python package files [pyproject.toml:107-107]().
- `module-name = "akquant.akquant"` designates where the compiled extension module is placed [pyproject.toml:108-108]().
- `include` bundles frontend assets (such as Lightweight Charts standalone scripts and licenses) directly into sdist and wheel packages [pyproject.toml:111-113]().

Sources: [pyproject.toml:105-113]()

---

## 4. Maturin Build Orchestration & Compilation Flow

Maturin bridges Cargo compilation output with Python packaging infrastructure.

### Code Entity Space: Maturin Compilation Flow

```mermaid
graph TD
    START["maturin develop / build"]
    
    subgraph "Phase1_CargoCompilation"
        CARGO_BUILD["cargo build --release<br/>features: extension-module"]
        RUSTC["rustc compiles src/**/*.rs"]
        CDYLIB_OUT["libakquant.so / .pyd"]
    end
    
    subgraph "Phase2_PyO3Binding"
        PYO3_FFI["PyO3 FFI Generation<br/>abi3-py310 bindings"]
        MODULE_BIND["akquant.akquant module linkage"]
    end
    
    subgraph "Phase3_WheelAssembly"
        COPY_PY["Copy python/akquant/**/*.py"]
        INCLUDE_ASSETS["Include python/akquant/lwc/assets/*"]
        WHEEL_BUILD["Build wheel via Maturin"]
    end
    
    START --> CARGO_BUILD
    CARGO_BUILD --> RUSTC
    RUSTC --> CDYLIB_OUT
    CDYLIB_OUT --> PYO3_FFI
    PYO3_FFI --> MODULE_BIND
    MODULE_BIND --> COPY_PY
    COPY_PY --> INCLUDE_ASSETS
    INCLUDE_ASSETS --> WHEEL_BUILD
```

Sources: [pyproject.toml:105-113](), [Cargo.toml:11-16]()

---

## 5. Setting Up the Rust + Python Development Environment

To contribute to or develop locally with AKQuant, follow the standardized setup workflow [CONTRIBUTING.md:29-51]().

### Prerequisites and Virtual Environment

1. Install the **Rust toolchain** from official sources [CONTRIBUTING.md:33-33]().
2. Create and activate a Python virtual environment using `uv` (recommended) [CONTRIBUTING.md:34-41]()`:
   ```bash
   uv venv --python 3.10
   # Windows:
   .venv\Scripts\activate
   # macOS / Linux:
   source .venv/bin/activate
   ```

Sources: [CONTRIBUTING.md:29-41]()

### Installing Dependencies and Compiling in Dev Mode

Install development, machine learning, and plotting dependencies, then build the extension module [CONTRIBUTING.md:42-51]():

```bash
# Install development dependencies
uv pip install -e ".[dev,ml,plot]"

# Compile Rust extension in development mode via maturin
uvx maturin develop
```

*Note:* Avoid running `uv run maturin develop` directly, as it may conflict with Maturin acting as the PEP 517 build backend during package resolution [CONTRIBUTING.md:48-50]().

Sources: [CONTRIBUTING.md:42-51]()

### Running Tests and Code Quality Checks

- **Python unit tests**: `uv run pytest` [CONTRIBUTING.md:122-125]()
- **Rust core tests**: `./scripts/cargo-test.sh -q` [CONTRIBUTING.md:127-130]()
- **Golden tests**: `uv run pytest tests/golden/test_golden.py` [CONTRIBUTING.md:132-135]()
- **Pre-commit checks (Ruff, MyPy, linters)**: `uv run pre-commit run --all-files` [CONTRIBUTING.md:74-76]()

Sources: [CONTRIBUTING.md:118-152]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/testing.md](docs/en/guide/testing.md)
- [docs/zh/guide/python_basics.md](docs/zh/guide/python_basics.md)
- [docs/zh/guide/testing.md](docs/zh/guide/testing.md)
- [tests/golden/BASELINE_REPORT.md](tests/golden/BASELINE_REPORT.md)
- [tests/golden/baselines/futures_margin/equity_curve.parquet](tests/golden/baselines/futures_margin/equity_curve.parquet)
- [tests/golden/baselines/futures_margin/metrics.json](tests/golden/baselines/futures_margin/metrics.json)
- [tests/golden/baselines/futures_margin/orders.parquet](tests/golden/baselines/futures_margin/orders.parquet)
- [tests/golden/baselines/option_basic/equity_curve.parquet](tests/golden/baselines/option_basic/equity_curve.parquet)
- [tests/golden/baselines/option_basic/metrics.json](tests/golden/baselines/option_basic/metrics.json)
- [tests/golden/baselines/option_basic/orders.parquet](tests/golden/baselines/option_basic/orders.parquet)
- [tests/golden/baselines/order_cancel/equity_curve.parquet](tests/golden/baselines/order_cancel/equity_curve.parquet)
- [tests/golden/baselines/order_cancel/metrics.json](tests/golden/baselines/order_cancel/metrics.json)
- [tests/golden/baselines/order_cancel/orders.parquet](tests/golden/baselines/order_cancel/orders.parquet)
- [tests/golden/baselines/order_cancel/trades.parquet](tests/golden/baselines/order_cancel/trades.parquet)
- [tests/golden/baselines/stock_t1/equity_curve.parquet](tests/golden/baselines/stock_t1/equity_curve.parquet)
- [tests/golden/baselines/stock_t1/metrics.json](tests/golden/baselines/stock_t1/metrics.json)
- [tests/golden/baselines/stock_t1/orders.parquet](tests/golden/baselines/stock_t1/orders.parquet)
- [tests/golden/baselines/stock_t1/trades.parquet](tests/golden/baselines/stock_t1/trades.parquet)
- [tests/golden/data/order_cancel.parquet](tests/golden/data/order_cancel.parquet)
- [tests/golden/data/order_cancel.parquet.sha256](tests/golden/data/order_cancel.parquet.sha256)
- [tests/golden/gen_data.py](tests/golden/gen_data.py)
- [tests/golden/runner.py](tests/golden/runner.py)
- [tests/test_quickstart_stream_consistency.py](tests/test_quickstart_stream_consistency.py)

</details>



This wiki page documents the 337-file test suite layout of AKQuant, detailing unit tests, gateway contract tests, Model Context Protocol (MCP) server tests, Golden baseline regression tests and their runner, alongside static analysis checks (`ruff`, `mypy`, and doc-checking scripts).

---

## Test Architecture Overview

AKQuant employs a rigorous, multi-layered testing strategy across both its Rust performance core and Python API surfaces to ensure numerical precision, protocol adherence, and backward compatibility.

### Testing Components and Code Mapping Diagram

```mermaid
graph TB
    subgraph "Code Entity Space"
        RUST_SRC["Rust Core<br/>src/**/*.rs"]
        PY_SRC["Python Package<br/>python/akquant/**/*.py"]
        MCP_SRC["MCP Server<br/>python/akquant/mcp/**/*.py"]
        GATEWAY_SRC["Gateways<br/>python/akquant/live/gateway/**/*.py"]
    end
    
    subgraph "Test Suite (337 Files)"
        RUST_TESTS["Cargo Test<br/>cargo test"]
        PY_UNIT["Pytest Units<br/>tests/test_*.py"]
        GOLDEN["Golden Regression<br/>tests/golden/test_golden.py"]
        MCP_TESTS["MCP Server Tests<br/>tests/test_mcp*.py"]
        GATEWAY_TESTS["Gateway Contracts<br/>tests/test_gateway*.py"]
    end
    
    subgraph "Static Analysis & Quality"
        RUFF["Ruff Linter/Formatter<br/>pyproject.toml"]
        MYPY["Mypy Type Checker<br/>pyproject.toml"]
        CARGO_CLIPPY["Clippy Linter<br/>Cargo.toml"]
        DOC_CHECK["Doc Link & API Check<br/>scripts/check_docs_*.py"]
    end
    
    RUST_SRC --> RUST_TESTS
    PY_SRC --> PY_UNIT
    PY_SRC --> GOLDEN
    MCP_SRC --> MCP_TESTS
    GATEWAY_SRC --> GATEWAY_TESTS
    
    RUST_SRC --> RUFF
    PY_SRC --> RUFF
    PY_SRC --> MYPY
    RUST_SRC --> CARGO_CLIPPY
```

**Sources:** [docs/zh/guide/testing.md:5-16](), [tests/golden/runner.py:1-34]()

---

## Unit Tests

Unit tests validate individual components at the function and class level across the hybrid Rust-Python framework.

### Rust Unit Tests
Rust unit tests are executed via Cargo and cover performance-critical subsystems such as the `HistoryBuffer`, order matching logic, position settlement, and margin calculations.
```bash
cargo test
```
* **Scope**: Numerical correctness, zero-copy buffer slicing, indicator calculations, and risk rule enforcement.

### Python Unit Tests & Example Regression
Python unit tests validate high-level strategy APIs, configuration models, and data ingestion adapters using `pytest`. A critical fixture suite is located in `tests/test_examples_regression.py`, ensuring that example scripts and textbook code snippets remain synchronized with the current API.

- **Import Isolation**: `test_option_example_import_has_no_run_backtest_side_effect` verifies that importing example strategies does not trigger unexpected execution [tests/test_examples_regression.py:28-44]().
- **Builder Compatibility**: `test_option_example_builders_match_current_run_backtest_api` checks that helper factories align with `run_backtest` [tests/test_examples_regression.py:46-64]().
- **Warmup Windows**: `test_textbook_dual_ma_examples_request_enough_warmup_bars` validates history lookback length [tests/test_examples_regression.py:135-151]().

**Sources:** [docs/zh/guide/testing.md:9-11](), [tests/test_examples_regression.py:28-151]()

---

## Golden Baseline Tests and Runner

Golden tests serve as the regression safety net for backtesting results. They execute pre-defined strategies against synthetic market data and compare the generated equity curves, trade audits, and metrics against locked baselines [docs/zh/guide/testing.md:12-15]().

### Scenario Catalog

| Scenario | Market Type | Description & Verification Points |
| :--- | :--- | :--- |
| **stock_t1** | A-Share Stock | Verifies T+1 settlement rules (Day 1 buy, Day 2 sell allowed; intraday round-trip blocked) [tests/golden/gen_data.py:38-116]() |
| **futures_margin** | Commodity Futures | Validates margin checks and leverage limits [tests/golden/gen_data.py:119-141]() |
| **option_basic** | Options | Tests option exercise, expiry processing, and cash settlement [tests/golden/gen_data.py:143-165]() |
| **order_cancel** | Generic | Tests order lifecycle transitions, limit orders, and cancellations [tests/golden/gen_data.py:168-193]() |
| **stock_minute_auction** | A-Share 1-min | Validates opening/closing auction bar alignment and matching [tests/golden/gen_data.py:207-228]() |
| **futures_night_weekend** | Futures (Night) | Tests night-session weekend rollover and trading day assignment [tests/golden/runner.py:63-78]() |

### Golden Runner Data Flow Diagram

```mermaid
sequenceDiagram
    participant Runner as "tests/golden/runner.py"
    participant Generator as "tests/golden/gen_data.py"
    participant Engine as "akquant.run_backtest"
    participant Baselines as "tests/golden/baselines/"

    Runner->>Generator: Generate Synthetic Parquet Data
    Generator-->>Runner: Parquet Files + SHA256 Sidecars
    Runner->>Engine: Execute Scenario Strategy
    Engine-->>Runner: BacktestResult (Equity, Orders, Trades)
    Runner->>Baselines: Load metrics.json & orders.parquet
    Runner->>Runner: Compare Cosine Similarity & Metric Diffs
    alt Match within Tolerance
        Runner-->>Runner: Test PASSED
    else Deviation Detected
        Runner-->>Runner: Test FAILED (Report Delta)
    end
```

**Sources:** [tests/golden/runner.py:1-206](), [tests/golden/gen_data.py:1-228](), [docs/zh/guide/testing.md:43-65]()

### Baseline Management and Runner API

The test runner (`tests/golden/runner.py`) handles execution, result persistence, and validation against tolerance thresholds (`TOLERANCE`) [tests/golden/runner.py:44-151]().

* **Cosine Similarity Check**: Equity curves are compared using cosine similarity against `equity_curve.parquet` with a strict tolerance of `1e-6` [tests/golden/runner.py:45-48](), [tests/golden/runner.py:164-190]().
* **Regenerating Baselines**: When intentional engine rule updates modify outputs, baselines are updated via:
  ```bash
  python tests/golden/runner.py --generate-baseline
  ```
  [docs/zh/guide/testing.md:67-76]()

**Sources:** [tests/golden/runner.py:44-190](), [docs/zh/guide/testing.md:67-76]()

---

## Gateway Contract Tests & MCP Server Tests

To support both live/paper execution and AI-assisted workflows, AKQuant includes specialized test suites for broker gateways and Model Context Protocol (MCP) server endpoints.

* **Gateway Contract Tests**: Ensure that custom and built-in broker adapters correctly implement the `MarketGateway` and `TraderGateway` protocols, handling order receipt mapping, state cache invalidation, and stop-loss remapping.
* **MCP Server Tests**: Validate Model Context Protocol tools (`search_api`, `check_strategy`, `prepare_data`, `run_backtest`, `get_run_details`) exposed to LLM agents, confirming valid JSON schema outputs and secure tool execution.

**Sources:** [docs/en/guide/testing.md:1-50]()

---

## Streaming Regression

Streaming backtests utilizing `BacktestStreamEvent` undergo strict consistency validation:

- **Core Parity**: Streaming equity curves and trade counts must exactly match non-streaming runs [docs/zh/guide/testing.md:78-82]().
- **Protocol Integrity**: Event streams must start with `started`, terminate with `finished`, and feature strictly monotonic `seq` identifiers [docs/zh/guide/testing.md:83-83]().
- **Error Handling Modes**: Validates `stream_error_mode` behaviors (`continue` records callback errors without halting; `fail_fast` raises immediately) [docs/zh/guide/testing.md:85-88]().

**Sources:** [docs/zh/guide/testing.md:78-88]()

---

## Code Quality and Compliance

AKQuant enforces strict code standards through automated linters, type checkers, and documentation auditing scripts.

* **Ruff**: Configured in `pyproject.toml` for lightning-fast Python linting and formatting.
* **Mypy**: Performs static type checking across all Python modules.
* **Clippy**: Rust linter (`cargo clippy`) for idiomatic performance code.
* **Documentation & API Checkers**:
  * `scripts/check_docs_links.py`: Verifies internal Markdown link validity [docs/zh/guide/testing.md:103-103]().
  * `scripts/check_docs_api_examples.py`: Validates code snippets against current API signatures [docs/zh/guide/testing.md:106-106]().

**Sources:** [docs/zh/guide/testing.md:101-114]()

---

## Test Execution Workflow

### Quick Reference Commands
```bash
# Install development environment
pip install -e ".[dev]"

# Run all Python unit tests
pytest

# Run Golden regression suite specifically
pytest tests/golden/test_golden.py

# Run Rust core tests
cargo test

# Generate baseline regression report
python scripts/golden_baseline_report.py
```

**Sources:** [docs/zh/guide/testing.md:19-40](), [docs/zh/guide/testing.md:92-100]()

---

# Page: CI/CD and Release

# CI/CD and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/docs-quality.yml](.github/workflows/docs-quality.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/assets/akquant-logo.svg](docs/assets/akquant-logo.svg)
- [python/akquant/cli.py](python/akquant/cli.py)
- [requirements-dev.txt](requirements-dev.txt)
- [scripts/bench_engine_perbar.py](scripts/bench_engine_perbar.py)
- [scripts/check_release.py](scripts/check_release.py)
- [server.json](server.json)
- [tests/test_bench_noise_gate.py](tests/test_bench_noise_gate.py)
- [tests/test_buying_power_new_symbol.py](tests/test_buying_power_new_symbol.py)
- [tests/test_check_release.py](tests/test_check_release.py)

</details>



## Purpose and Scope
This document details the continuous integration, continuous deployment (CI/CD), and release infrastructure for AKQuant. It explains the multi-platform wheel generation pipeline implemented in GitHub Actions, documentation deployment and quality checks, release metadata verification scripts (`scripts/check_release.py`), and the Model Context Protocol (MCP) registry specification (`server.json`).

For information on the local build system configuration, see [Build System (11.1)](). For testing protocols and quality assurance checks, see [Testing (11.2)]().

Sources: [.github/workflows/release.yml:1-37](), [scripts/check_release.py:1-16]()

---

## GitHub Actions Workflows

AKQuant utilizes GitHub Actions to automate build, test, and deployment pipelines. The system comprises three primary workflow files:

1. **Release Workflow** (`release.yml`): Handles version verification, smoke tests, and multi-platform wheel compilation via Maturin [.github/workflows/release.yml:1-195]().
2. **Docs Deployment** (`deploy-docs.yml`): Builds and publishes the bilingual MkDocs documentation site to GitHub Pages [.github/workflows/deploy-docs.yml:1-35]().
3. **Docs Quality** (`docs-quality.yml`): Validates documentation integrity, internal links, and API code snippets on pull requests [.github/workflows/docs-quality.yml:1-50]().

### Pipeline Overview Diagram

**Title: AKQuant CI/CD Pipeline Architecture**
```mermaid
graph TB
    subgraph "Triggers"
        PUSH["Push to main"]
        PR["Pull Request"]
        TAG["Tag Creation (refs/tags/*)"]
    end

    subgraph "Workflows"
        REL["release.yml"]
        DOC["deploy-docs.yml"]
        QUA["docs-quality.yml"]
    end

    subgraph "Jobs and Scripts"
        CHK["check-release<br/>(scripts/check_release.py)"]
        SMOKE["linux-smoke<br/>cargo check"]
        BUILD["Maturin Build Jobs<br/>(linux, windows, macos)"]
        QUALITY["check_docs_links.py<br/>check_docs_api_examples.py"]
    end

    PUSH --> REL
    PUSH --> DOC
    PR --> REL
    PR --> QUA
    TAG --> REL

    REL --> CHK
    REL --> SMOKE
    REL --> BUILD
    DOC --> QUALITY
    QUA --> QUALITY
```
Sources: [.github/workflows/release.yml:1-54](), [.github/workflows/deploy-docs.yml:1-35](), [.github/workflows/docs-quality.yml:1-50]()

---

## Release Metadata and Verification Tooling (`check_release.py`)

PyPI version identifiers are immutable. To prevent release failures due to version drift across configuration files, AKQuant enforces automated version consistency checks prior to compilation via `scripts/check_release.py` [scripts/check_release.py:1-16]().

### Declared Versions and Consistency Checks

The verification script inspects five independent sources of truth and ensures they match the git tag (if provided):
- `pyproject.toml`: Python project version specification [scripts/check_release.py:44]()
- `Cargo.toml`: Rust package version specification [scripts/check_release.py:45]()
- `Cargo.lock`: Locked dependency version for the `akquant` package entry [scripts/check_release.py:46-53]()
- `server.json`: MCP server version, package version, and `--with` dependency pin [scripts/check_release.py:62-87]()
- `CHANGELOG.md`: Presence of a release section heading corresponding to the target version [scripts/check_release.py:163-166]()

Additionally, `scripts/check_release.py` verifies that `README.md` contains the required `mcp-name` registration marker matching `server.json` [scripts/check_release.py:89-98]().

### Key Functions and Data Flow

**Title: check_release Validation Data Flow**
```mermaid
graph LR
    subgraph "Source Files"
        PT["pyproject.toml"]
        CT["Cargo.toml"]
        CL["Cargo.lock"]
        SJ["server.json"]
        RM["README.md"]
        CH["CHANGELOG.md"]
    end

    subgraph "Functions in check_release.py"
        RC["read_declared_versions"]
        RS["read_server_json_versions"]
        CM["check_mcp_name_marker"]
        EC["extract_changelog_section"]
        CD["check_dist"]
    end

    PT --> RC
    CT --> RC
    CL --> RC
    SJ --> RS
    RS --> RC
    RM --> CM
    CH --> EC
    RC --> MAIN["main()"]
    CM --> MAIN
    EC --> MAIN
    CD --> MAIN
```
Sources: [scripts/check_release.py:42-130](), [scripts/check_release.py:133-180]()

- `read_declared_versions(root: Path)`: Parses TOML and JSON configurations to collect all version declarations into a unified dictionary [scripts/check_release.py:42-60]().
- `read_server_json_versions(root: Path)`: Extracts the server version, package version, and runtime argument pin from `server.json` [scripts/check_release.py:62-87]().
- `check_mcp_name_marker(root: Path)`: Asserts that `README.md` embeds the correct `<!-- mcp-name: ... -->` HTML comment [scripts/check_release.py:89-98]().
- `extract_changelog_section(text: str, version: str)`: Parses markdown headers to isolate release notes for the target version [scripts/check_release.py:101-112]().
- `check_dist(dist: Path, version: str)`: Validates build output artifacts inside `dist/` to ensure wheels and source distributions match the expected version naming pattern [scripts/check_release.py:115-130]().

Sources: [scripts/check_release.py:42-130](), [tests/test_check_release.py:99-216]()

---

## Model Context Protocol (MCP) Registry Integration (`server.json`)

AKQuant registers its Model Context Protocol server in `server.json` to enable automated tool invocation via clients supporting standard IO transports [server.json:1-45]().

### Registry Configuration Properties

The configuration specifies PyPI packaging, runtime hints, and installation requirements:
- **Registry Type**: `pypi` via `https://pypi.org` [server.json:14-16]()
- **Runtime Hint**: `uvx` with runtime argument `--with akquant[mcp]==<version>` to provision optional MCP SDK and AKShare dependencies [server.json:18-26]()
- **Package Arguments**: Positionally sets `mcp` subcommand and requires a project root file path argument [server.json:27-39]()
- **Transport**: Standard input/output (`stdio`) [server.json:40-42]()

Sources: [server.json:1-45](), [python/akquant/cli.py:1-40]()

---

## Compiler Optimization and Caching in `release.yml`

The CI workflow [.github/workflows/release.yml:1-195]() optimizes build times and binary performance using tiered compilation settings and multi-layer caching:

- **Optimization Flags**: Release profiles enable thin LTO (`CARGO_PROFILE_RELEASE_LTO: thin`) and single codegen units (`CARGO_PROFILE_RELEASE_CODEGEN_UNITS: 1`) exclusively for tagged releases and main pushes [.github/workflows/release.yml:18-22]().
- **Cargo Registry Caching**: Caches `~/.cargo/registry` and `~/.cargo/git` and mounts them directly into Maturin Docker containers for Linux targets [.github/workflows/release.yml:64-86]().
- **Sccache Integration**: Utilizes `sccache: 'true'` across jobs to accelerate incremental Rust compilation [.github/workflows/release.yml:83]().

Sources: [.github/workflows/release.yml:15-192]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/zh/index.md](docs/zh/index.md)
- [examples/textbook/ch01_quickstart.py](examples/textbook/ch01_quickstart.py)
- [examples/textbook/ch08_options.py](examples/textbook/ch08_options.py)
- [examples/textbook/ch11_optimization.py](examples/textbook/ch11_optimization.py)
- [mkdocs.yml](mkdocs.yml)
- [scripts/dev-check.sh](scripts/dev-check.sh)

</details>



This page documents the workflow, environment setup, quality control scripts, coding standards, documentation localization structure, and pull request process for contributing to the AKQuant codebase.

---

## Purpose and Scope

AKQuant relies on community contributions for bug fixes, performance optimizations, indicator additions, and documentation improvements. This guide outlines the end-to-end development workflow—from setting up the hybrid Rust-Python toolchain to running pre-commit hooks, executing local verification scripts, maintaining documentation parity across languages, and submitting a pull request.

Sources: [CONTRIBUTING.md:1-5]()

---

## Git Flow Branching Model

AKQuant follows a simplified Git Flow branching model to manage features, bug fixes, and stable releases [CONTRIBUTING.md:7-13]().

| Branch | Purpose | Stability Level |
|--------|---------|-----------------|
| `main` | Stable branch corresponding to official PyPI releases. | Production Stable |
| `dev` | Active integration branch for everyday development. All PRs must target `dev`. | Integration / Testing |

**Key Principles:**
- **Feature Branches**: Never commit directly to `dev` or `main`. Always create a dedicated feature or fix branch from `dev` [CONTRIBUTING.md:62-68]().
- **Naming Convention**: Use prefix `feature/` for new capabilities and `fix/` for bug fixes [CONTRIBUTING.md:65-67]().
- **Upstream Syncing**: Always fetch and rebase/pull from `upstream/dev` before beginning new work [CONTRIBUTING.md:55-60]().

```mermaid
gitGraph
    commit id: "InitialCommit"
    branch dev
    checkout dev
    commit id: "SetupDevBranch"
    
    branch feature/new-indicator
    checkout feature/new-indicator
    commit id: "AddSMALogic"
    commit id: "AddUnitTests"
    checkout dev
    merge feature/new-indicator tag: "PR-201"
    
    branch fix/engine-leak
    checkout fix/engine-leak
    commit id: "FixMemoryLeakInRustCore"
    checkout dev
    merge fix/engine-leak tag: "PR-202"
    
    checkout main
    merge dev tag: "v0.2.10"
```

Sources: [CONTRIBUTING.md:9-12](), [CONTRIBUTING.md:55-68](), [CONTRIBUTING.md:110-110]()

---

## Environment Setup for Contributors

Because AKQuant uses a hybrid architecture combining a high-performance **Rust** core (`PyO3` bridge) with a **Python** research layer, contributors must install both toolchains [CONTRIBUTING.md:31-31]().

### 1. Required Toolchains
- **Rust Toolchain**: Install via [rustup](https://www.rust-lang.org/tools/install) to compile the core engine [CONTRIBUTING.md:33-33]().
- **Python**: Version 3.10 or higher [CONTRIBUTING.md:36-36]().
- **uv**: The project uses `uv` for fast dependency resolution and virtual environment isolation [CONTRIBUTING.md:34-36]().

### 2. Local Setup Commands
Execute the following commands in the project root directory:
```bash
# 1. Create and activate a Python virtual environment
uv venv --python 3.10
source .venv/bin/activate  # macOS / Linux
# .venv\Scripts\activate   # Windows

# 2. Install editable package with development, ML, and plotting dependencies
uv pip install -e ".[dev,ml,plot]"

# 3. Compile Rust extensions in development mode
# Note: uvx maturin develop avoids installation locks associated with build backends
uvx maturin develop
```

Sources: [CONTRIBUTING.md:31-51]()

---

## Contribution Workflow & Local Validation

The lifecycle of a contribution spans cloning, local development, pre-commit validation, and GitHub pull request submission.

```mermaid
flowchart TB
    subgraph LocalEnvironment ["Local Development Environment"]
        Fork["Fork & Clone<br/>git clone https://github.com/your-name/akquant.git"] --> Upstream["Add Upstream Remote<br/>git remote add upstream https://github.com/akfamily/akquant.git"]
        Upstream --> Setup["Setup Virtual Environment<br/>uv venv && uv pip install -e '.[dev]'"]
        Setup --> Sync["Sync Dev Branch<br/>git pull upstream dev"]
        Sync --> Branch["Create Feature Branch<br/>git checkout -b feature/my-feature"]
        Branch --> Code["Write Code & Tests<br/>(Python/Rust)"]
        Code --> Compile["Compile Rust Core<br/>uvx maturin develop"]
    end

    subgraph Validation ["Quality Checks & scripts/dev-check.sh"]
        Compile --> DevCheck["Run Dev Check Script<br/>./scripts/dev-check.sh"]
        DevCheck --> Lint["Ruff Lint & Format<br/>ruff check && ruff-format"]
        DevCheck --> Types["Static Type Checking<br/>mypy (pyproject.toml)"]
        DevCheck --> EngineTests["Regression Tests<br/>pytest tests/test_engine.py"]
    end

    subgraph GitHub ["GitHub Collaboration"]
        Lint --> Push["Push to Fork<br/>git push origin feature/my-feature"]
        Types --> Push
        EngineTests --> Push
        Push --> PR["Open Pull Request<br/>(Target: dev)"]
        PR --> Review["Code Review & CI Validation"]
        Review --> Merge["Merge into dev"]
    end
```

Sources: [CONTRIBUTING.md:14-102](), [scripts/dev-check.sh:1-10]()

---

## Coding Standards & Quality Control

### Python Code Standards
- **PEP 8**: Code formatting and style rules are strictly enforced via `ruff` [CONTRIBUTING.md:71-75]().
- **Type Annotations**: Mandatory type hints for all public functions, methods, and classes to satisfy `mypy` [CONTRIBUTING.md:72-76]().
- **Version Alignment**: The package version in `pyproject.toml` must match the version declared in `Cargo.toml` [CONTRIBUTING.md:105-109]().

### Pre-commit Hooks and `dev-check.sh`
AKQuant provides automated pre-commit hooks and a convenience script `scripts/dev-check.sh` to execute quick local checks before opening a pull request [CONTRIBUTING.md:73-85](), [scripts/dev-check.sh:1-10]().

The `scripts/dev-check.sh` script executes:
```bash
#!/usr/bin/env bash
set -euo pipefail

uvx maturin develop
uv run --no-sync pre-commit run ruff-check --all-files
uv run --no-sync pre-commit run mypy --all-files
uv run pytest tests/test_engine.py -k "engine_oco_avoids_same_batch_double_fill"
uv run pytest tests/test_engine.py -k "engine_bracket_activates_exit_orders"
uv run pytest tests/test_strategy_extras.py -k "oco_group_prefers_engine_registration_when_available or oco_group_falls_back_to_deferred_engine_queue_on_runtime_error"
uv run pytest tests/test_strategy_extras.py -k "bracket_prefers_engine_registration_when_available or bracket_falls_back_to_deferred_engine_queue_on_runtime_error"
```

| Tool / Hook | Configuration File | Purpose |
|-------------|--------------------|---------|
| `ruff` | `pyproject.toml` | Fast Python linting and auto-fix [CONTRIBUTING.md:75-75](), [.pre-commit-config.yaml:12-18]() |
| `mypy` | `pyproject.toml` | Static type checking with pinned dependencies [.pre-commit-config.yaml:19-37]() |
| `check-docs-links` | `scripts/check_docs_links.py` | Validates internal markdown and documentation hyperlinks [.pre-commit-config.yaml:38-44]() |
| `check-docs-api-examples` | `scripts/check_docs_api_examples.py` | Verifies code snippets embedded within documentation [.pre-commit-config.yaml:45-49]() |

Sources: [CONTRIBUTING.md:71-89](), [.pre-commit-config.yaml:1-49](), [scripts/dev-check.sh:1-10]()

---

## Documentation Site Structure & Localization

AKQuant documentation is built using `MkDocs` with the `material` theme, supporting multi-language localization (Chinese and English) with strict structural parity.

### 1. Configuration and Layout
- **`mkdocs.yml`**: Defines site navigation, extensions (such as `pymdownx.arithmatex`, `superfences`), and the i18n plugin configuration [mkdocs.yml:1-184]().
- **Language Folders**: Documentation source files reside in folder-structured directories under `docs/zh/` and `docs/en/`, mapped via the `mkdocs-i18n` plugin:
  ```
  docs/
  ├── zh/                     # Chinese documentation (default)
  │   ├── index.md            # Home page
  │   ├── start/              # Getting started guides
  │   ├── guide/              # Core guides and strategy manual
  │   └── advanced/           # Advanced topics
  ├── en/                     # English documentation
  │   ├── index.md
  │   ├── start/
  │   ├── guide/
  │   └── advanced/
  └── assets/                 # Shared images, icons, and logos
  ```

### 2. Zh/En Parity and Validation
- When adding new features or modifying existing architecture, contributors **must** update both the Chinese (`docs/zh/`) and English (`docs/en/`) documentation pages to maintain complete parity.
- Link integrity and code snippet validity can be verified locally using the documentation validation scripts:
  ```bash
  uv run python scripts/check_docs_links.py
  uv run python scripts/check_docs_api_examples.py
  ```

Sources: [mkdocs.yml:56-184](), [CONTRIBUTING.md:144-152]()

---

## Testing & Verification Suite

Contributors must execute the verification suite to ensure regression-free behavior across both the Python wrapper and the Rust core.

### 1. Unit & Engine Tests
Run standard Python tests via `pytest`, and execute Rust core unit tests using the project test runner script (which manages dynamic library paths on macOS and Linux) [CONTRIBUTING.md:123-131]():
```bash
uv run pytest
./scripts/cargo-test.sh -q
```

### 2. Golden Regression Tests
The **Golden Test Suite** captures core algorithmic outputs (e.g., PnL calculation, order matching behavior, multi-asset fills) against locked reference baselines [CONTRIBUTING.md:132-136]():
```bash
uv run pytest tests/golden/test_golden.py
```
If an intentional algorithm improvement or bug fix modifies expected outputs, regenerate the baseline files and explain the rationale in the pull request description [CONTRIBUTING.md:137-143]():
```bash
uv run python tests/golden/runner.py --generate-baseline
```

Sources: [CONTRIBUTING.md:123-143]()

---

## Pull Request Process

### Commit Message Conventions
AKQuant recommends following [Conventional Commits](https://www.conventionalcommits.org/) for clean, parseable git history [CONTRIBUTING.md:94-94]():
- `feat: ...` for new features or capabilities.
- `fix: ...` for bug fixes.
- `docs: ...` for documentation additions or corrections.
- `refactor: ...` for internal code restructuring without behavior changes.

### Submission Checklist
Before submitting your pull request to the `dev` branch, verify that all items in the checklist are complete:
- [ ] Code compiles successfully via `uvx maturin develop` [CONTRIBUTING.md:160-160]().
- [ ] `./scripts/dev-check.sh` runs successfully with zero lint or type errors [CONTRIBUTING.md:161-161]().
- [ ] All `pytest` unit tests and Golden Tests pass [CONTRIBUTING.md:161-161]().
- [ ] Documentation is updated in both Chinese (`docs/zh/`) and English (`docs/en/`) with verified links [CONTRIBUTING.md:162-163]().
- [ ] The `Unreleased` section of `CHANGELOG.md` is updated with user-perceivable changes [CONTRIBUTING.md:108-117]().

Sources: [CONTRIBUTING.md:90-120](), [CONTRIBUTING.md:156-164]()

---

## Code of Conduct

AKQuant strictly adheres to the Contributor Covenant Code of Conduct. All contributors and maintainers pledge to foster an open, welcoming, and harassment-free community space [CODE_OF_CONDUCT.md:1-5](). Maintainers hold the right to moderate, edit, or reject contributions that fail to align with these standards [CODE_OF_CONDUCT.md:25-30]().

Sources: [CODE_OF_CONDUCT.md:1-45]()

---

# Page: Appendix

# Appendix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/index.md](docs/en/index.md)
- [docs/zh/index.md](docs/zh/index.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This page serves as the parent overview for the AKQuant framework appendix, providing supplementary reference material including system performance characteristics and external resources. For deep technical details, refer to the child pages [Performance Characteristics](#12.1) and [Learning Path and External Resources](#12.2).

Sources: [docs/en/index.md:13-16](), [docs/zh/index.md:13-17]()

---

## 12.1 Performance Characteristics

AKQuant is designed around a hybrid architecture that pairs a high-performance Rust core with a flexible Python interface [docs/en/index.md:13-15](). CPU-bound operations such as event matching, portfolio bookkeeping, and risk interception are executed within the Rust runtime, while Python orchestrates strategy callbacks and high-level workflows. Data ingestion leverages zero-copy buffer sharing (`add_arrays`) to bind NumPy arrays directly into Rust structures, avoiding serialization penalties [docs/en/index.md:15-15](). 

For detailed profiling metrics, benchmark runner scripts, and noise-gate harness configurations, see [Performance Characteristics](#12.1).

Title: Bridge: Performance & Data Path Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["StrategyExecution"]
        D1["DataIngestion"]
        R1["RiskInterception"]
    end

    subgraph "CodeEntitySpace"
        PY["Strategy.on_bar (docs/zh/index.md:51-60)"]
        AR["add_arrays (docs/en/index.md:15-15)"]
        RM["RiskManager (docs/en/index.md:26-28)"]
        HB["HistoryBuffer (docs/en/index.md:15-15)"]
    end

    S1 --> PY
    D1 --> AR
    R1 --> RM
    AR --> HB
```

Sources: [docs/en/index.md:13-30](), [docs/zh/index.md:13-17]()

---

## 12.2 Learning Path and External Resources

The AKQuant framework integrates tightly with the broader Python data and quantitative ecosystem, utilizing libraries like Polars for columnar factor calculations and PyO3 for FFI bridging [docs/en/index.md:13-58](). The documentation structure maps directly to structured textbook chapters, implementation roadmaps, and data providers such as AKShare for Chinese market instruments [docs/zh/index.md:18-20]().

For a complete breakdown of textbook references, installation links, PyPI packages, and related libraries, see [Learning Path and External Resources](#12.2).

Title: Bridge: Technology Stack & External Integration
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        L1["DataAcquisition"]
        L2["ColumnarComputing"]
        L3["FFIBridge"]
    end

    subgraph "CodeEntitySpace"
        AS["akshare (docs/zh/index.md:165-165)"]
        PL["Polars (docs/en/index.md:54-58)"]
        PO["PyO3 (docs/en/index.md:13-13)"]
    end

    L1 --> AS
    L2 --> PL
    L3 --> PO
```

Sources: [docs/en/index.md:13-58](), [docs/zh/index.md:160-170]()

---

# Page: Performance Characteristics

# Performance Characteristics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/zh/meta/internals.md](docs/zh/meta/internals.md)
- [scripts/bench_engine_perbar.py](scripts/bench_engine_perbar.py)
- [tests/test_bench_noise_gate.py](tests/test_bench_noise_gate.py)
- [tests/test_buying_power_new_symbol.py](tests/test_buying_power_new_symbol.py)
- [tests/test_gateway_broker_submitter_quantity.py](tests/test_gateway_broker_submitter_quantity.py)
- [tests/test_sizer_auto_resize.py](tests/test_sizer_auto_resize.py)

</details>



## Purpose and Scope

This document describes the performance characteristics of AKQuant's hybrid Rust-Python architecture, including benchmarks, optimization techniques, the per-bar benchmark harness (`scripts/bench_engine_perbar.py`), and the noise-gate validation framework (`tests/test_bench_noise_gate.py`). It covers Rust core engine performance, zero-copy data access mechanisms, parallel processing, and memory efficiency strategies.

AKQuant resolves the "two-language problem" in quantitative finance by keeping performance-critical event loops, order matching, risk management, and history buffers in a compiled Rust core, while exposing a flexible Python API for strategy development and analysis [README.md:23-27](), [docs/zh/meta/internals.md:10-14]().

Sources: [README.md:23-27](), [docs/zh/meta/internals.md:10-14]()

---

## Performance Overview

AKQuant achieves significant throughput and latency advantages over traditional Python-based backtesting frameworks through a multi-layered optimization strategy:

| Performance Aspect | Technology | Benefit |
|-------------------|------------|---------|
| **Core Engine** | Rust (`src/engine/core.rs`) | Type safety, zero-cost abstractions, native machine code execution [docs/en/index.md:54-55]() |
| **Data Access** | PyO3 + NumPy C-API | Zero-copy data sharing via buffer borrowing [README.md:27]() |
| **Parallelization** | Rayon / Multiprocessing | Multi-core utilization for Grid Search and optimization [README.md:31]() |
| **Data Storage** | Columnar Memory | Cache-friendly data layout using NumPy buffers [docs/en/index.md:15]() |
| **Factor Engine** | Polars | High-performance vectorized factor expressions [README.md:30]() |

**Throughput Capability**: The Rust core is designed to reduce interpreter overhead in event-driven workloads, allowing for high-frequency callback processing that typically bottlenecks pure Python frameworks [docs/en/index.md:57]().

Sources: [README.md:27-31](), [docs/en/index.md:13-15](), [docs/en/index.md:54-58](), [docs/zh/meta/internals.md:10-14]()

---

## Architecture to Code Entity Mapping

The following diagram bridges the high-level performance architecture to specific code entities across the Rust and Python layers, illustrating how backtest execution, statistics collection, and noise-gate evaluation interact.

```mermaid
graph TB
    subgraph "Python Interface Space"
        RunBacktest["aq.run_backtest()"]
        BenchScript["scripts/bench_engine_perbar.py: main()"]
        RunStatsClass["scripts/bench_engine_perbar.py: RunStats"]
        VerdictFunc["scripts/bench_engine_perbar.py: verdict()"]
        TestNoiseGate["tests/test_bench_noise_gate.py"]
    end

    subgraph "Rust Core Engine Space"
        CoreEngine["src/engine/core.rs: Engine"]
        HistoryBuf["src/history.rs: HistoryBuffer"]
        RiskMgr["src/execution/simulated.rs: SimulatedExecutionClient"]
    end

    RunBacktest -->|"Drives Simulation"| CoreEngine
    CoreEngine -->|"Maintains Buffers"| HistoryBuf
    BenchScript -->|"Measures Rounds"| RunBacktest
    RunStatsClass -->|"Computes min/spread"| BenchScript
    VerdictFunc -->|"Evaluates Noise Band"| RunStatsClass
    TestNoiseGate -->|"Validates Guardrails"| VerdictFunc

    style CoreEngine stroke-width:2px
    style VerdictFunc stroke-width:2px
```

Sources: [scripts/bench_engine_perbar.py:43-116](), [tests/test_bench_noise_gate.py:28-101](), [docs/zh/meta/internals.md:10-45]()

---

## Rust Core Engine Performance

### Compiled Native Code

The core simulation logic—including the event loop, order matching, and portfolio management—is implemented in Rust. The engine uses efficient data structures for event queue management, ensuring optimal complexity for event insertion and extraction [docs/en/index.md:17]().

```mermaid
graph TB
    subgraph "Rust Core (Native Compiled)"
        Engine["src/engine/core.rs: Engine"]
        Portfolio["src/portfolio.rs: Portfolio"]
        RiskManager["src/execution/simulated.rs: SimulatedExecutionClient"]
        History["src/history.rs: HistoryBuffer"]
    end
    
    subgraph "PyO3 FFI Bridge"
        PyModule["src/lib.rs: akquant module"]
    end
    
    PyModule -->|"Wraps"| Engine
    Engine --> Portfolio
    Engine --> RiskManager
    Engine --> History
    
    style Engine stroke-width:2px
```

### Efficient State Management

The engine maintains a high-performance execution and risk validation layer directly in Rust [docs/en/index.md:26](). This prevents invalid orders from reaching matching logic, saving CPU cycles on invalid state transitions.

**Key Implementation Details**:
- **Incremental Calculation**: Internal indicators use incremental update algorithms instead of full recalculation [docs/en/index.md:58]().
- **T+1/T+0 Rules**: Market models (e.g., `ChinaMarket`) are implemented in Rust to enforce position availability checks with minimal latency [docs/en/index.md:20-22]().

Sources: [docs/en/index.md:17-22](), [docs/en/index.md:26-28](), [docs/en/index.md:58](), [src/lib.rs]()

---

## Zero-Copy Data Access

### Architecture

AKQuant eliminates memory copying when ingesting data or accessing history by borrowing memory from Python's NumPy space into the Rust engine.

```mermaid
graph LR
    subgraph "Python Memory (NumPy)"
        NP_Buf["NumPy Array Buffer"]
        DF["Pandas DataFrame"]
    end
    
    subgraph "Rust Engine Memory"
        Rust_View["Engine Data View"]
        History["src/history.rs: HistoryBuffer"]
    end
    
    DF --> NP_Buf
    NP_Buf -.->|"add_arrays (Borrow)"| Rust_View
    Rust_View -->|"get_history (Snapshot)"| History
    
    Note["Zero-Copy Ingest<br/>Safe Snapshot Read"]
    NP_Buf -.-> Note
```

### Data Path Efficiency

1. **Data Ingest**: The `add_arrays` method borrows NumPy buffers directly, allowing the engine to point to the same memory addresses as the Python `DataFrame` [README.md:27]().
2. **Historical Reads**: Methods like `get_history` return a safe snapshot copy of the Rust rolling buffer [docs/zh/meta/internals.md:16]().
3. **Batch Access**: Fetching multiple fields in a single FFI crossing reduces bridge overhead [docs/en/index.md:15]().

Sources: [README.md:27](), [docs/zh/meta/internals.md:16](), [docs/en/index.md:15](), [src/history.rs]()

---

## Benchmark Harness and Profiles (`scripts/bench_engine_perbar.py`)

To systematically measure engine performance under varying workload shapes, AKQuant provides a per-bar overhead benchmark harness defined in `scripts/bench_engine_perbar.py`.

### Load Profiles

The benchmark script defines three standard load profiles (`PROFILES`) to isolate $O(N)$ core processing, Python constant overheads, and position tracking paths [scripts/bench_engine_perbar.py:33-40]():

```python
PROFILES: Dict[str, Dict[str, int]] = {
    "wide": {"symbols": 4500, "days": 40},       # O(N) items dominant (92.8% measured): primary PR target
    "narrow": {"symbols": 300, "days": 600},     # Constant term dominant (Python side 27.4%)
    "positions": {"symbols": 4500, "days": 40},  # Covers O(P) path (account metrics, frozen cash, entry prices)
}
```

### Statistics Collection (`RunStats`)

The `RunStats` dataclass aggregates multiple execution rounds [scripts/bench_engine_perbar.py:43-93]():
- **`min`**: Takes the fastest round time (`min(self.rounds)`) rather than median or mean, as performance measurement in managed runtimes is more sensitive to scheduling jitter than median estimators [scripts/bench_engine_perbar.py:51-54]().
- **`spread`**: Computes dispersion as `max / min - 1.0` [scripts/bench_engine_perbar.py:67-69]().
- **`bars_per_sec`** / **`us_per_bar`**: Derived throughput and per-bar latency metrics [scripts/bench_engine_perbar.py:71-80]().

Sources: [scripts/bench_engine_perbar.py:30-103]()

---

## Noise-Gate Validation & Verification (`tests/test_bench_noise_gate.py`)

When dealing with large asset universes (e.g., 4,500 symbols), cross-run dispersion (round-to-round jitter) can reach ~13.7%. If an optimization claims a 12% speedup, but the background noise band is 14%, the claimed improvement is statistically inconclusive. AKQuant implements a strict **noise gate** inside `scripts/bench_engine_perbar.py` and unit-tested in `tests/test_bench_noise_gate.py`.

### Verdict Logic

The `verdict()` function calculates the noise band as the maximum spread between base and candidate runs, and the effect size as the ratio of their minimum round durations [scripts/bench_engine_perbar.py:105-116]():

```python
def verdict(base: RunStats, cand: RunStats) -> Tuple[str, float, float]:
    noise_band = max(base.spread, cand.spread)
    effect = base.min / cand.min - 1.0
    if abs(effect) <= noise_band:
        return "INCONCLUSIVE", effect, noise_band
    return ("IMPROVED" if effect > 0 else "REGRESSED"), effect, noise_band
```

### Key Test Assertions

The test suite in `tests/test_bench_noise_gate.py` enforces rigorous statistical guardrails:
1. **Min-Based Throughput**: Asserts that `RunStats` correctly utilizes `min` execution time [tests/test_bench_noise_gate.py:28-37]().
2. **Noise Band Inclusiveness**: Confirms that effects smaller than the noise band evaluate to `"INCONCLUSIVE"` [tests/test_bench_noise_gate.py:39-48]().
3. **Asymmetric Spread Guard**: Verifies that `noise_band` incorporates `base.spread` rather than relying solely on candidate spread, preventing false positive improvements when base dispersion is high [tests/test_bench_noise_gate.py:69-101]().
4. **Zero-Effect Edge Cases**: Ensures zero-effect and zero-noise comparisons correctly return `"INCONCLUSIVE"` rather than misclassifying identical performance as a regression [tests/test_bench_noise_gate.py:118-137]().

Sources: [scripts/bench_engine_perbar.py:105-116](), [tests/test_bench_noise_gate.py:28-137]()

---

## Vectorized Primitives & Factor Engine

While the engine is event-driven, AKQuant provides vectorized primitives in Rust to accelerate factor pre-computation [src/data/compute.rs:1-5]().

### Columnar Vectorization

Functions in `src/data/compute.rs` operate directly on `&[f64]` slices, auto-vectorized by the compiler and exposed to Python via PyO3:

| Function | Implementation | Complexity |
|----------|----------------|------------|
| `vec_sma` | Sliding sum with window subtraction [src/data/compute.rs:16-34]() | $O(N)$ |
| `vec_ema` | Recursive alpha-based update [src/data/compute.rs:37-56]() | $O(N)$ |
| `vec_rolling_std` | Welford-style or SS-based variance [src/data/compute.rs:136-151]() | $O(N \cdot W)$ |
| `vec_zscore` | Combined mean and std vectorization [src/data/compute.rs:195-207]() | $O(N)$ |

These primitives power the Polars-driven **Factor Expression Engine** for Alpha101-style formula evaluation [README.md:30]().

Sources: [src/data/compute.rs:1-221](), [README.md:30]()

---

# Page: Learning Path and External Resources

# Learning Path and External Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/index.md](docs/en/index.md)
- [docs/zh/index.md](docs/zh/index.md)
- [docs/zh/textbook/01_foundations.md](docs/zh/textbook/01_foundations.md)
- [docs/zh/textbook/04_backtest_engine.md](docs/zh/textbook/04_backtest_engine.md)
- [docs/zh/textbook/05_strategy.md](docs/zh/textbook/05_strategy.md)
- [docs/zh/textbook/06_stock_a.md](docs/zh/textbook/06_stock_a.md)
- [docs/zh/textbook/07_futures.md](docs/zh/textbook/07_futures.md)
- [docs/zh/textbook/08_options.md](docs/zh/textbook/08_options.md)
- [docs/zh/textbook/09_funds.md](docs/zh/textbook/09_funds.md)
- [docs/zh/textbook/10_analysis.md](docs/zh/textbook/10_analysis.md)
- [docs/zh/textbook/11_optimization.md](docs/zh/textbook/11_optimization.md)
- [docs/zh/textbook/12_ml.md](docs/zh/textbook/12_ml.md)
- [docs/zh/textbook/13_visualization.md](docs/zh/textbook/13_visualization.md)
- [docs/zh/textbook/15_live_trading.md](docs/zh/textbook/15_live_trading.md)
- [docs/zh/textbook/ROADMAP.md](docs/zh/textbook/ROADMAP.md)
- [docs/zh/textbook/appendix_pitfalls.md](docs/zh/textbook/appendix_pitfalls.md)
- [docs/zh/textbook/capstone.md](docs/zh/textbook/capstone.md)
- [docs/zh/textbook/index.md](docs/zh/textbook/index.md)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This page maps the textbook chapters, learning roadmap, and external resources for the AKQuant framework. It serves as a comprehensive reference to official project sites, package repositories, documentation tools, core runtime dependencies (Rust crates and Python packages), and related libraries in the quantitative finance ecosystem such as Polars, PyO3, and AKShare.

Sources: [mkdocs.yml:1-12](), [docs/zh/index.md:1-17]()

## Textbook Chapters and Roadmap

The AKQuant framework is accompanied by a comprehensive, bilingual textbook structure spanning foundations, engine architecture, multi-asset strategies, advanced topics, live trading, and indicator engineering.

### Textbook Architecture

| Part | Chapters | Focus Area |
|------|----------|------------|
| **Part I: Foundations** | Chapters 1–3 | Quantitative investment overview, programming basics (Pandas, NumPy, Rust types), and financial data acquisition (AKShare, ETL) [docs/zh/textbook/index.md:42-55]() |
| **Part II: The Engine** | Chapters 4–5 | Event-driven backtesting principles (Engine, Strategy, DataFeed), strategy lifecycle, callbacks, and order execution [docs/zh/textbook/index.md:57-66]() |
| **Part III: Strategies** | Chapters 6–9 | A-share microstructures (T+1, limits), futures/derivatives, options pricing (BSM, Greeks), and funds/asset allocation [docs/zh/textbook/index.md:68-87]() |
| **Part IV: Advanced** | Chapters 10–14 | Strategy evaluation (Sharpe, drawdowns), parameter optimization (WFO, grid search), machine learning integration, and high-performance factor expression engine (Polars) [docs/zh/textbook/index.md:88-105]() |
| **Part V: Live Trading** | Chapter 15 | Live trading system architecture, gateway integration (CTP, MiniQMT, PTrade, replay), risk control, and operational monitoring [docs/zh/textbook/index.md:106-115]() |
| **Part VI: Indicators** | Chapter 16 | Technical indicator engineering, 104 built-in Rust indicators, and migration pathways [docs/zh/textbook/index.md:116-123]() |

Sources: [docs/zh/textbook/index.md:42-124]()

### Learning Roadmap Bridge

**Textbook to Code Entity Bridge**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        [Foundations_And_Setup]
        [Event_Driven_Engine]
        [Strategy_Development]
        [Live_Trading_Operations]
    end

    subgraph "Code_Entity_Space"
        CH01["examples/textbook/ch01_quickstart.py"]
        CH04["examples/textbook/ch04_comparison.py"]
        CH05["examples/textbook/ch05_strategy.py"]
        CH15["examples/textbook/ch15_live_trading.py"]
        
        subgraph "Framework_Components"
            ENGINE["Engine"]
            STRATEGY["Strategy"]
            GATEWAY["GatewayBundle"]
        end
    end

    [Foundations_And_Setup] --> CH01
    [Event_Driven_Engine] --> CH04
    [Strategy_Development] --> CH05
    [Live_Trading_Operations] --> CH15

    CH01 --> ENGINE
    CH04 --> ENGINE
    CH05 --> STRATEGY
    CH15 --> GATEWAY
```
Sources: [docs/zh/textbook/index.md:45-121](), [docs/zh/textbook/01_foundations.md:18-20](), [docs/zh/textbook/04_backtest_engine.md:20-22](), [docs/zh/textbook/05_strategy.md:20-26](), [docs/zh/textbook/15_live_trading.md:20-26]()

## Primary Framework Resources

| Resource Type | URL | Purpose |
|--------------|-----|---------|
| **Homepage** | `https://github.com/akfamily/akquant` | Main GitHub repository |
| **Documentation** | `https://akquant.akfamily.xyz` | Official documentation (bilingual: zh/en) [mkdocs.yml:4-4]() |
| **PyPI Package** | `https://pypi.org/project/akquant/` | Python package installation |
| **Issue Tracker** | `https://github.com/akfamily/akquant/issues` | Bug reports and feature requests |

Installation via PyPI or development environment setup via `uv`:
```bash
uv pip install akquant akshare pandas plotly
```

Sources: [mkdocs.yml:1-6](), [docs/zh/textbook/01_foundations.md:155-159]()

## External Dependencies and Related Libraries

### Python Core and Ecosystem

| Package | Purpose |
|---------|---------|
| **pandas** | Data manipulation and `run_backtest` tabular inputs [docs/zh/index.md:32-34]() |
| **numpy** | Numerical arrays and zero-copy buffer sharing [docs/en/index.md:15-15]() |
| **akshare** | Financial data acquisition for Chinese markets (A-shares, futures, options) [docs/zh/textbook/01_foundations.md:155-162]() |
| **scikit-learn** | ML strategy integration via `QuantModel` and Walk-forward validation [docs/en/index.md:33-36]() |
| **PyTorch** | Deep learning model integration for quantitative signals [docs/en/index.md:33-36]() |
| **plotly** | Interactive visualizations, reports, and dashboards [docs/zh/textbook/01_foundations.md:163-165]() |

Sources: [docs/en/index.md:13-36](), [docs/zh/textbook/01_foundations.md:155-165]()

### Rust Core Ecosystem

| Crate / Library | Purpose |
|-----------------|---------|
| **pyo3** | High-performance Python bindings and FFI bridge [docs/en/index.md:13-13]() |
| **polars** | High-performance columnar factor expression engine and alpha formula calculation [docs/zh/textbook/14_factor.md:103-105]() |
| **rayon** | Data parallelism for parameter grid searches and walk-forward optimization [docs/zh/textbook/11_optimization.md:94-95]() |
| **BinaryHeap** | Event priority queue management inside the core Rust engine [docs/en/index.md:17-17]() |

Sources: [docs/en/index.md:13-17](), [docs/zh/textbook/11_optimization.md:94-95](), [docs/zh/textbook/14_factor.md:103-105]()

### Dependency Mapping

**External Library Integration Bridge**
```mermaid
graph LR
    subgraph "External_Ecosystem"
        AKSHARE["akshare"]
        POLARS["polars"]
        PYO3["pyo3"]
        SKLEARN["scikit-learn"]
    end

    subgraph "Code_Entity_Space"
        DATA_FEED["DataFeedAdapter"]
        EXPR_ENGINE["ExpressionParser"]
        RUST_CORE["Engine"]
        ML_MODEL["QuantModel"]
    end

    AKSHARE --> DATA_FEED
    POLARS --> EXPR_ENGINE
    PYO3 --> RUST_CORE
    SKLEARN --> ML_MODEL
```
Sources: [docs/en/index.md:13-36](), [docs/zh/textbook/01_foundations.md:155-162](), [docs/zh/textbook/14_factor.md:103-105]()

Sources: [mkdocs.yml:1-12](), [docs/zh/textbook/index.md:1-40](), [docs/en/index.md:1-58]()

---

# Page: Glossary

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