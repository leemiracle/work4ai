<!-- source: DeepWiki mcp.deepwiki.com · repo vnpy/vnpy · page 5 Backtesting and Analysis · fetched 2026-11-12 -->

# Backtesting and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cta_backtesting/backtesting_demo.ipynb](examples/cta_backtesting/backtesting_demo.ipynb)
- [examples/cta_backtesting/portfolio_backtesting.ipynb](examples/cta_backtesting/portfolio_backtesting.ipynb)
- [examples/notebook_trading/demo_notebook.ipynb](examples/notebook_trading/demo_notebook.ipynb)
- [examples/portfolio_backtesting/backtesting_demo.ipynb](examples/portfolio_backtesting/backtesting_demo.ipynb)
- [examples/spread_backtesting/backtesting.ipynb](examples/spread_backtesting/backtesting.ipynb)
- [vnpy/trader/database.py](vnpy/trader/database.py)
- [vnpy/trader/datafeed.py](vnpy/trader/datafeed.py)
- [vnpy/trader/optimize.py](vnpy/trader/optimize.py)
- [vnpy/trader/setting.py](vnpy/trader/setting.py)

</details>



## Purpose and Scope

This document introduces VeighNa's backtesting framework, which enables validation of trading strategies against historical market data before deploying them in live trading. The backtesting system simulates order execution, position management, and performance calculation to evaluate strategy effectiveness.

This page provides an overview of the backtesting architecture and workflow. For detailed information on specific topics, see the child pages:
- [Backtesting Engine Overview](#5.1) — Explain `BacktestingEngine` architecture, data loading, order matching, and result calculation.
- [CTA Strategy Backtesting](#5.2) — Step-by-step guide for backtesting CTA strategies with notebook examples and configuration.
- [Spread and Portfolio Backtesting](#5.3) — Document backtesting for spread trading and multi-asset portfolio strategies.
- [Optimization Framework](#5.4) — Explain `OptimizationSetting`, brute-force multiprocessing search, and DEAP genetic algorithm optimization.
- [Performance Metrics and Visualization](#5.5) — Document performance statistics, factor performance tear sheets (IC, quantiles, alpha/beta), and Plotly visualizations.
- [Charting System](#5.6) — Explain `ChartWidget`, `BarManager`, `ChartItem` rendering and real-time K-line visualization.

---

## Backtesting Architecture Overview

VeighNa provides specialized backtesting engines for different trading applications. Each engine simulates the complete trading lifecycle including data replay, order execution with slippage and commissions, position tracking, and performance calculation.

### Backtesting Engine Types

```mermaid
graph TB
    subgraph "Backtesting Framework"
        Base["Base Backtesting Engine<br/>Common functionality"]
    end
    
    subgraph "Strategy-Specific Engines"
        CTA["BacktestingEngine<br/>vnpy_ctastrategy.backtesting<br/>Single instrument strategies"]
        Spread["BacktestingEngine<br/>vnpy_spreadtrading.backtesting<br/>Synthetic spread instruments"]
        Portfolio["BacktestingEngine<br/>vnpy_portfoliostrategy.backtesting<br/>Multi-asset strategies"]
    end
    
    subgraph "Core Components"
        DataLoader["Data Loading<br/>load_data()"]
        Simulator["Execution Simulator<br/>run_backtesting()"]
        Calculator["Result Calculator<br/>calculate_result()"]
        Statistics["Statistics Engine<br/>calculate_statistics()"]
        Visualizer["Chart Generator<br/>show_chart()"]
    end
    
    subgraph "Optimization"
        OptSetting["OptimizationSetting<br/>vnpy.trader.optimize"]
        GA["Genetic Algorithm<br/>run_ga_optimization()"]
        BF["Brute Force<br/>run_bf_optimization()"]
    end
    
    Base --> CTA
    Base --> Spread
    Base --> Portfolio
    
    CTA --> DataLoader
    CTA --> Simulator
    CTA --> Calculator
    CTA --> Statistics
    CTA --> Visualizer
    
    CTA --> OptSetting
    OptSetting --> GA
    OptSetting --> BF
```

**Sources:** [examples/cta_backtesting/portfolio_backtesting.ipynb:22-45](), [examples/spread_backtesting/backtesting.ipynb:43-56](), [examples/portfolio_backtesting/backtesting_demo.ipynb:24-53]()

---

## Core Workflow

The backtesting process follows a standardized workflow across all engine types:

### Standard Backtesting Sequence

```mermaid
sequenceDiagram
    participant User as "User/Notebook"
    participant Engine as "BacktestingEngine"
    participant DB as "vnpy.trader.database"
    participant Strategy as "Strategy Instance"
    participant Calc as "Calculator/Statistics"
    participant Viz as "Plotly Visualizer"
    
    Note over User,Engine: 1. Engine Setup
    User->>Engine: Create BacktestingEngine()
    User->>Engine: set_parameters(...)
    User->>Engine: add_strategy(StrategyClass, settings)
    
    Note over Engine,DB: 2. Data Loading
    User->>Engine: load_data()
    Engine->>DB: get_database().load_bar_data()
    DB-->>Engine: Return BarData records
    
    Note over Engine,Strategy: 3. Simulation Execution
    User->>Engine: run_backtesting()
    Engine->>Strategy: on_bar(bar) callback
    Strategy->>Engine: buy() / sell() / short() / cover()
    Engine->>Engine: Simulate order execution
    
    Note over Engine,Calc: 4. Result Analysis
    User->>Engine: calculate_result()
    Engine->>Calc: Process daily P&L
    
    User->>Engine: calculate_statistics()
    Engine->>Calc: Compute Sharpe, Drawdown, etc.
    
    Note over Engine,Viz: 5. Visualization
    User->>Engine: show_chart()
    Engine->>Viz: Generate interactive charts
```

**Sources:** [vnpy/trader/database.py:76-87](), [examples/cta_backtesting/portfolio_backtesting.ipynb:22-45](), [examples/spread_backtesting/backtesting.ipynb:66-71]()

---

## Configuration Parameters

All backtesting engines accept a common set of parameters via their parameter setting interface (e.g., `set_parameters()`):

| Parameter | Type | Description |
|-----------|------|-------------|
| `vt_symbol` / `vt_symbols` | str / list[str] | Trading symbol(s) in VeighNa format (e.g., `"IF88.CFFEX"`) |
| `interval` | str / Interval | Bar timeframe: `"1m"`, `"1h"`, `"d"`, etc. |
| `start` | datetime | Backtest start date |
| `end` | datetime | Backtest end date |
| `rate` | float / dict | Commission rate(s) (e.g., `0.3/10000` for `0.003%`) |
| `slippage` | float / dict | Price slippage per trade per instrument |
| `size` | int / dict | Contract size / multiplier |
| `pricetick` | float / dict | Minimum price increment |
| `capital` | float | Initial account balance |

**Sources:** [examples/cta_backtesting/portfolio_backtesting.ipynb:24-34](), [examples/portfolio_backtesting/backtesting_demo.ipynb:25-47]()

---

## Optimization Framework

VeighNa provides a unified parameter optimization framework via the `OptimizationSetting` class [vnpy/trader/optimize.py:32-96](). This allows systematic parameter search using either brute-force multiprocessing (`run_bf_optimization`) [vnpy/trader/optimize.py:116-147]() or DEAP-based genetic algorithms (`run_ga_optimization`) [vnpy/trader/optimize.py:150-200]().

### Optimization Components

```mermaid
graph LR
    subgraph "vnpy.trader.optimize"
        OptSetting["OptimizationSetting<br/>add_parameter()<br/>set_target()"]
        BF["run_bf_optimization()<br/>ProcessPoolExecutor"]
        GA["run_ga_optimization()<br/>DEAP library integration"]
    end
    
    OptSetting --> BF
    OptSetting --> GA
```

**Example optimization usage:**
```python
setting = OptimizationSetting()
setting.set_target("sharpe_ratio")
setting.add_parameter("boll_window", 10, 30, 1)
setting.add_parameter("boll_dev", 1, 3, 1)

# Run exhaustive search
results = run_bf_optimization(evaluate_func, setting, key_func)
```

**Sources:** [vnpy/trader/optimize.py:32-96](), [vnpy/trader/optimize.py:116-147](), [vnpy/trader/optimize.py:150-200]()

---

## Data Management

Backtesting relies on the `BaseDatabase` interface [vnpy/trader/database.py:56-138]() to load historical bar and tick records. The system automatically identifies and initializes the configured database driver (e.g., SQLite via `vnpy_sqlite`) using `get_database()` [vnpy/trader/database.py:143-165]() based on global settings `SETTINGS` [vnpy/trader/setting.py:11-38](). Remote data retrieval is supported via the `BaseDatafeed` interface [vnpy/trader/datafeed.py:14-39]().

| Component | File Path | Role |
|-----------|-----------|------|
| `get_database` | [vnpy/trader/database.py:143-165]() | Factory function to initialize the configured DB driver |
| `BaseDatabase` | [vnpy/trader/database.py:56-138]() | Abstract interface for saving/loading Bar and Tick data |
| `BarOverview` | [vnpy/trader/database.py:30-41]() | Metadata about available historical bar data ranges |
| `BaseDatafeed` | [vnpy/trader/datafeed.py:14-39]() | Interface for downloading data from remote datafeed services |

**Sources:** [vnpy/trader/database.py:56-165](), [vnpy/trader/setting.py:11-38](), [vnpy/trader/datafeed.py:14-39]()

---

## Performance Metrics

The performance calculator evaluates backtest results by computing key quantitative indicators:

- **Returns**: Total Return, Annualized Return, Daily Average P&L.
- **Risk**: Max Drawdown, Percentage Max Drawdown, Sharpe Ratio, Volatility.
- **Activity**: Total Trades, Win Rate, Profit/Loss Ratio, Turnover.

**Sources:** [examples/cta_backtesting/portfolio_backtesting.ipynb:134-160]()

---

