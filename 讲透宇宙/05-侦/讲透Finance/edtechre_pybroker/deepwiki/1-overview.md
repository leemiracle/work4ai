<!-- source: DeepWiki mcp.deepwiki.com · repo edtechre/pybroker · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/locales/zh_CN/LC_MESSAGES/index.po](docs/locales/zh_CN/LC_MESSAGES/index.po)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/reference/pybroker.ext.data.rst](docs/source/reference/pybroker.ext.data.rst)
- [docs/source/reference/pybroker.optimize.rst](docs/source/reference/pybroker.optimize.rst)
- [docs/source/reference/pybroker.parallel.rst](docs/source/reference/pybroker.parallel.rst)
- [docs/source/reference/pybroker.rst](docs/source/reference/pybroker.rst)
- [src/pybroker/__init__.py](src/pybroker/__init__.py)

</details>



PyBroker is an algorithmic trading framework in Python designed to simplify the creation, backtesting, and evaluation of trading rules and machine learning models across multiple instruments and time intervals. Built on NumPy and accelerated with Numba, PyBroker provides a high-performance runtime engine for quantitative finance research and production strategies [README.md:11-22]().

This page provides a high-level overview of PyBroker's core capabilities, system architecture, and public API surface. For detailed installation steps, refer to [Installation and Setup](#1.1). For a walkthrough of example notebooks and user guides, see [Tutorials and Example Notebooks](#1.2).

## Purpose and Core Capabilities

PyBroker addresses the complexity of algorithmic trading by combining traditional rule-based backtesting with machine learning pipelines. Key capabilities include:

1. **High-Performance Backtesting**: Vectorized indicator computations and event-driven execution loops powered by NumPy and Numba [README.md:20-22]().
2. **Machine Learning Integration**: Built-in support for model definition, Walkforward Analysis, lag feature management, and pooled multi-symbol training [README.md:26]().
3. **Multi-Interval Analysis**: Seamless integration of trading signals across different time intervals, such as daily, weekly, and monthly views [README.md:23-24]().
4. **Data Management & Caching**: Access to historical data providers like `YFinance`, `Alpaca`, `AlpacaCrypto`, and custom providers, backed by an efficient caching system [README.md:25-29]().
5. **Robust Evaluation**: Performance metrics augmented with randomized bootstrapping (BCa bootstrap) for accurate statistical evaluation [README.md:26-27]().
6. **Parameter Optimization**: Strategy tuning integrated with Optuna via `Hyperparam` and `make_objective` [README.md:28]().

Sources: [README.md:11-32](), [src/pybroker/__init__.py:9-115]()

## Public API Surface

PyBroker exposes its primary public modules, classes, and helper functions directly from the root package namespace (`pybroker/__init__.py`). Below is a summary of the exported components by subsystem:

| Subsystem | Exported Classes & Functions |
|-----------|------------------------------|
| **Strategy & Execution** | `Strategy`, `TestResult`, `ExecContext`, `RotationContext`, `IntervalContext`, `StrategyConfig` [src/pybroker/__init__.py:35-40,101]() |
| **Data & Caching** | `YFinance`, `Alpaca`, `AlpacaCrypto`, caching controls (`enable_caches`, `clear_caches`, etc.) [src/pybroker/__init__.py:9-22,41-45]() |
| **Indicators & Vect** | `Indicator`, `IndicatorSet`, `IntervalBoundIndicator`, `highest`, `lowest`, `returns`, `indicator`, vectorized functions (`atr`, `cross`, `highv`, `lowv`, `returnv`, `sumv`) [src/pybroker/__init__.py:57-65,106-113]() |
| **Machine Learning** | `ModelTrainer`, `ModelLoader`, `ModelSource`, `IntervalBoundModel`, `model` [src/pybroker/__init__.py:66-72]() |
| **Portfolio & Trading** | `Order`, `Position`, `Trade`, `Entry` [src/pybroker/__init__.py:73-78]() |
| **Evaluation & Optimization** | `EvalMetrics`, `BootstrapResult`, `Hyperparam`, `OptimizeResult`, `WindowOptimizeResult`, `hyperparam`, `make_objective` [src/pybroker/__init__.py:46-56]() |
| **Slippage & Parallel** | `SlippageModel`, `FixedSlippageModel`, `VolatilitySlippageModel`, `VolumeSlippageModel`, `SlippageContext`, `ParallelConfig`, `set_parallel` [src/pybroker/__init__.py:89-100]() |

Sources: [src/pybroker/__init__.py:9-115]()

## System Architecture

PyBroker follows a modular architecture where the `Strategy` class orchestrates data retrieval, feature engineering, backtesting execution, and portfolio snapshot tracking.

```mermaid
graph TD
    subgraph "Public_API_Surface"
        Init["pybroker/__init__.py"]
    end

    subgraph "Core_Runtime"
        Strategy["Strategy"]
        ExecContext["ExecContext"]
        Portfolio["Portfolio"]
    end

    subgraph "Data_and_Features"
        DataSource["DataSource / YFinance / Alpaca"]
        IndicatorSet["IndicatorSet / indicator"]
        ModelTrainer["ModelTrainer / ModelLoader"]
    end

    subgraph "Infrastructure"
        Cache["pybroker.cache"]
        Parallel["ParallelConfig"]
    end

    Init --> Strategy
    Strategy --> DataSource
    Strategy --> IndicatorSet
    Strategy --> ModelTrainer
    Strategy --> ExecContext
    ExecContext --> Portfolio
    
    DataSource --> Cache
    IndicatorSet --> Cache
    ModelTrainer --> Cache
    
    Strategy --> Parallel
```

Sources: [src/pybroker/__init__.py:9-115](), [src/pybroker/strategy.py]()

## Data Flow

Data flows from external APIs or custom data providers through the caching layer, transformation pipelines (indicators and ML features), and finally into strategy execution contexts.

```mermaid
flowchart LR
    subgraph "Data_Providers"
        YF["YFinance"]
        ALP["Alpaca"]
        Custom["DataSource"]
    end
    
    subgraph "Pipeline"
        Cache["pybroker.cache"]
        Ind["IndicatorSet"]
        Model["ModelTrainer"]
        Exec["ExecContext"]
    end
    
    YF & ALP & Custom --> Cache
    Cache --> Ind
    Ind --> Model
    Model --> Exec
```

Sources: [src/pybroker/__init__.py:9-22](), [README.md:20-29]()

## Quick Examples

PyBroker supports both rule-based execution rules and machine learning prediction models.

### Rule-Based Strategy

```python
from pybroker import Strategy, YFinance, highest

def exec_fn(ctx):
   high_10d = ctx.indicator('high_10d')
   if not ctx.long_pos() and high_10d[-1] > high_10d[-2]:
      ctx.buy_shares = 100
      ctx.hold_bars = 5
      ctx.stop_loss_pct = 2

strategy = Strategy(YFinance(), start_date='1/1/2025', end_date='8/1/2026')
strategy.add_execution(
   exec_fn, ['AAPL', 'MSFT'], indicators=highest('high_10d', 'close', period=10))
result = strategy.backtest(warmup=20)
```

Sources: [README.md:55-76]()

### Model-Based Strategy

```python
import pybroker
from pybroker import Alpaca, Strategy

def train_fn(symbol, train_data, test_data):
   return trained_model

my_model = pybroker.model('my_model', train_fn, indicators=[...])

def exec_fn(ctx):
   preds = ctx.preds('my_model')
   if not ctx.long_pos() and preds[-1] > buy_threshold:
      ctx.buy_shares = 100
   elif ctx.long_pos() and preds[-1] < sell_threshold:
      ctx.sell_all_shares()

strategy = Strategy(Alpaca(), start_date='1/1/2025', end_date='8/1/2026')
strategy.add_execution(exec_fn, ['AAPL', 'MSFT'], models=my_model)
result = strategy.walkforward(timeframe='1m', windows=5, train_size=0.5)
```

Sources: [README.md:78-104]()

## Child Pages

For further details on setup and tutorials, consult the child pages:
- **Installation and Setup**: See [Installation and Setup](#1.1) for environment requirements and package installation.
- **Tutorials and Example Notebooks**: See [Tutorials and Example Notebooks](#1.2) for a map of Jupyter notebooks covering data sources, indicators, models, and optimization.

Sources: [README.md:35-48, 106-121](), [docs/source/index.rst:89-159]()

---

