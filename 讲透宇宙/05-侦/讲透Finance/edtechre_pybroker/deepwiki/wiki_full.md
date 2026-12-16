# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [docs/locales/zh_CN/LC_MESSAGES/install.po](docs/locales/zh_CN/LC_MESSAGES/install.po)
- [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.data.po](docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.data.po)
- [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.ext.data.po](docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.ext.data.po)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/reference/pybroker.indicator.rst](docs/source/reference/pybroker.indicator.rst)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)

</details>



This document provides comprehensive technical instructions for installing PyBroker, configuring system dependencies, setting up development environments, and initializing built-in and extension data sources.

## System Requirements

PyBroker supports Python 3.11 and above across Windows, macOS, and Linux platforms. The build system configuration specifies the minimum Python version requirement and the test runner matrix targets Python versions up to 3.14.

```mermaid
flowchart LR
    subgraph "Supported Python Versions"
        py311["Python 3.11"]
        py312["Python 3.12"] 
        py313["Python 3.13"]
        py314["Python 3.14"]
    end
    
    PyBroker --- py311 & py312 & py313 & py314
```

Sources: [setup.cfg:19](), [setup.cfg:58]()

## Installation Methods

### Installing via pip

The recommended method to install PyBroker is using `pip` with the distribution package name `lib-pybroker`:

```bash
pip install -U lib-pybroker
```

### Installing from Source

To install PyBroker from source for development or debugging, clone the repository and perform an editable installation using `setuptools`:

```bash
git clone https://github.com/edtechre/pybroker.git
cd pybroker
pip install -e .
```

Package metadata and build options are governed by `setup.cfg`, which maps source files under `src/` and excludes test modules from production distributions.

```mermaid
flowchart TD
    subgraph "Build Architecture"
        setup_cfg["setup.cfg"]
        src_dir["src/pybroker/"]
    end
    
    subgraph "Installation Commands"
        pip_pkg["pip install -U lib-pybroker"]
        pip_src["pip install -e ."]
    end
    
    setup_cfg -->|"Defines metadata & requires"| pip_pkg
    setup_cfg -->|"Configures package_dir"| src_dir
    pip_src --> src_dir
```

Sources: [setup.cfg:1-47](), [docs/source/install.rst:1-15]()

## Dependencies

PyBroker relies on a strict set of core runtime libraries for numerical computation, parallel processing, caching, and financial data retrieval.

### Core Dependencies

Defined in `setup.cfg` and pinned in `requirements.txt`, core dependencies include:

| Package | Version Requirement | Role in PyBroker |
|---------|---------------------|------------------|
| `alpaca-py` | `>=0.10.0,<1` | Alpaca API integration for market data and trading |
| `diskcache` | `>=5.4.0,<6` | Disk-backed caching for `DataSource` and indicators |
| `joblib` | `>=1.2.0,<2` | Parallel execution backend for strategy backtesting |
| `numba` | `>=0.64.0,<1` | JIT compilation for high-performance vectorized indicators |
| `numpy` | `>=1.26.4,<3` | Fundamental array structures and mathematical routines |
| `pandas` | `>=2.2.0,<4` | Time series manipulation and `DataFrame` management |
| `progressbar2` | `>=4.1.1,<5` | Execution progress bars during backtesting runs |
| `optuna` | `>=3.4,<5` | Hyperparameter optimization framework |
| `yahooquery` | `>=2.3.7,<3` | Yahoo Finance data retriever (`YQuery`) |
| `yfinance` | `>=0.2.55,<2` | Yahoo Finance data retriever (`YFinance`) |

Sources: [setup.cfg:20-31](), [requirements.txt:1-25]()

### Optional Extras and Testing Dependencies

Additional packages required for testing, code quality checks, and documentation generation are specified under `extras_require = test` in `setup.cfg`:

```ini
test =
    akshare>=1.17.50,<2
    arch>=8,<9
    pytest
    pytest-cov
    pytest-instafail
    pytest-randomly
    pytest-xdist
    ray>=2.9.0,<3
```

Sources: [setup.cfg:33-43]()

## Development Environment Setup and Tox

PyBroker uses `tox` to orchestrate multi-version testing, code linting, formatting, type checking, and documentation builds.

```mermaid
flowchart TD
    subgraph "Tox Environments [setup.cfg]"
        tox_base["tox"]
        env_test["py311 / py312 / py313 / py314"]
        env_type["typecheck (mypy)"]
        env_format["format (ruff format)"]
        env_lint["lint (ruff check)"]
        env_docs["docs (sphinx-build)"]
    end
    
    tox_base --> env_test
    tox_base --> env_type
    tox_base --> env_format
    tox_base --> env_lint
    tox_base --> env_docs
```

To run checks locally:
- **Run tests across environments**: `tox`
- **Type checking**: `tox -e typecheck`
- **Formatting check**: `tox -e format`
- **Linting**: `tox -e lint`
- **Build documentation**: `tox -e docs`

Sources: [setup.cfg:57-103]()

## Data Source Configuration

Once PyBroker is installed, data sources can be instantiated to fetch historical and real-time market feeds.

### Built-in and Extension Data Sources

- **`YFinance`**: Default Yahoo Finance wrapper using the `yfinance` package.
- **`YQuery`**: Alternative Yahoo Finance wrapper using `yahooquery` (`pybroker.ext.data.YQuery`).
- **`AKShare`**: Chinese financial market data provider (`pybroker.ext.data.AKShare`).
- **`Alpaca` / `AlpacaCrypto`**: Alpaca market data connectors.

```python
from pybroker.data import YFinance
from pybroker.ext.data import YQuery, AKShare

# Initialize standard data sources
yf_source = YFinance()
yq_source = YQuery()
ak_source = AKShare()
```

Sources: [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.data.po](), [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.ext.data.po]()

## Troubleshooting

1. **Package Name on PyPI**: Ensure you install `lib-pybroker` rather than `pybroker`.
2. **Python Version**: Verify your interpreter satisfies Python `>=3.11` using `python --version`.
3. **Numba Compilers**: Compilation of Numba JIT functions requires a working C compiler (e.g., MSVC on Windows, `gcc` on Linux).

Sources: [setup.cfg:19](), [docs/source/install.rst:1-15]()

---

# Page: Tutorials and Example Notebooks

# Tutorials and Example Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/notebooks/1. Getting Started with Data Sources.ipynb](docs/source/notebooks/1. Getting Started with Data Sources.ipynb)
- [docs/source/notebooks/10. Rotational Trading.ipynb](docs/source/notebooks/10. Rotational Trading.ipynb)
- [docs/source/notebooks/11. Configuring Parallelization.ipynb](docs/source/notebooks/11. Configuring Parallelization.ipynb)
- [docs/source/notebooks/12. Parameter Optimization.ipynb](docs/source/notebooks/12. Parameter Optimization.ipynb)
- [docs/source/notebooks/13. Margin Trading.ipynb](docs/source/notebooks/13. Margin Trading.ipynb)
- [docs/source/notebooks/14. Modeling Slippage.ipynb](docs/source/notebooks/14. Modeling Slippage.ipynb)
- [docs/source/notebooks/15. Multiple Time Intervals.ipynb](docs/source/notebooks/15. Multiple Time Intervals.ipynb)
- [docs/source/notebooks/16. Time Series Models.ipynb](docs/source/notebooks/16. Time Series Models.ipynb)
- [docs/source/notebooks/17. Multi-Symbol Models.ipynb](docs/source/notebooks/17. Multi-Symbol Models.ipynb)
- [docs/source/notebooks/18. Dynamic Symbol Selection.ipynb](docs/source/notebooks/18. Dynamic Symbol Selection.ipynb)
- [docs/source/notebooks/2. Backtesting a Strategy.ipynb](docs/source/notebooks/2. Backtesting a Strategy.ipynb)
- [docs/source/notebooks/3. Evaluating with Bootstrap Metrics.ipynb](docs/source/notebooks/3. Evaluating with Bootstrap Metrics.ipynb)
- [docs/source/notebooks/4. Ranking Long and Short Signals.ipynb](docs/source/notebooks/4. Ranking Long and Short Signals.ipynb)
- [docs/source/notebooks/5. Writing Indicators.ipynb](docs/source/notebooks/5. Writing Indicators.ipynb)
- [docs/source/notebooks/6. Training a Model.ipynb](docs/source/notebooks/6. Training a Model.ipynb)
- [docs/source/notebooks/7. Creating a Custom Data Source.ipynb](docs/source/notebooks/7. Creating a Custom Data Source.ipynb)
- [docs/source/notebooks/8. Applying Stops.ipynb](docs/source/notebooks/8. Applying Stops.ipynb)
- [docs/source/notebooks/9. Rebalancing Positions.ipynb](docs/source/notebooks/9. Rebalancing Positions.ipynb)
- [docs/source/notebooks/FAQs.ipynb](docs/source/notebooks/FAQs.ipynb)

</details>



## Purpose and Scope
This page maps PyBroker's Jupyter notebook user guide to the corresponding wiki pages and underlying technical subsystems. PyBroker includes a comprehensive set of example notebooks located in `docs/source/notebooks/` that demonstrate everything from basic data loading and backtesting to machine learning integration, portfolio rebalancing, multi-interval analysis, and hyperparameter optimization. This guide bridges these user-facing tutorials with the system's internal code architecture.

---

## Notebook Mapping Reference

The following table maps each user guide notebook to its primary domain and the corresponding wiki reference sections:

| Notebook Title | File Path | Core Subsystems & Wiki Section |
| :--- | :--- | :--- |
| **Getting Started with Data Sources** | `docs/source/notebooks/1. Getting Started with Data Sources.ipynb` [docs/source/notebooks/1. Getting Started with Data Sources.ipynb:1-213]() | Data Sources (`YFinance`, `DataSource`) -> Wiki Section 4 |
| **Backtesting a Strategy** | `docs/source/notebooks/2. Backtesting a Strategy.ipynb` [docs/source/notebooks/2. Backtesting a Strategy.ipynb:1-1]() | Strategy Execution, `Strategy`, `ExecContext` -> Wiki Section 3 & 7 |
| **Evaluating with Bootstrap Metrics** | `docs/source/notebooks/3. Evaluating with Bootstrap Metrics.ipynb` [docs/source/notebooks/3. Evaluating with Bootstrap Metrics.ipynb:1-186]() | Evaluation, BCa Bootstrap -> Wiki Section 9 |
| **Ranking Long and Short Signals** | `docs/source/notebooks/4. Ranking Long and Short Signals.ipynb` [docs/source/notebooks/4. Ranking Long and Short Signals.ipynb:1-247]() | Signal Ranking, `long_score` / `short_score` -> Wiki Section 3.5 |
| **Writing Indicators** | `docs/source/notebooks/5. Writing Indicators.ipynb` [docs/source/notebooks/5. Writing Indicators.ipynb:1-1]() | Technical Analysis, `indicator` factory -> Wiki Section 5 |
| **Training a Model** | `docs/source/notebooks/6. Training a Model.ipynb` [docs/source/notebooks/6. Training a Model.ipynb:1-1]() | Machine Learning, `pybroker.model` -> Wiki Section 6 |
| **Creating a Custom Data Source** | `docs/source/notebooks/7. Creating a Custom Data Source.ipynb` [docs/source/notebooks/7. Creating a Custom Data Source.ipynb:1-1]() | Custom Providers, `DataSource` base class -> Wiki Section 4.2 |
| **Applying Stops** | `docs/source/notebooks/8. Applying Stops.ipynb` [docs/source/notebooks/8. Applying Stops.ipynb:1-1]() | Risk Management, Stop Orders -> Wiki Section 8.2 |
| **Rebalancing Positions** | `docs/source/notebooks/9. Rebalancing Positions.ipynb` [docs/source/notebooks/9. Rebalancing Positions.ipynb:1-233]() | Portfolio Management, Rebalancing -> Wiki Section 3.5 & 7.2 |
| **Rotational Trading** | `docs/source/notebooks/10. Rotational Trading.ipynb` [docs/source/notebooks/10. Rotational Trading.ipynb:1-226]() | RotationContext, `worst_rank_held` -> Wiki Section 3.5 |
| **Configuring Parallelization** | `docs/source/notebooks/11. Configuring Parallelization.ipynb` [docs/source/notebooks/11. Configuring Parallelization.ipynb:1-227]() | Joblib, `set_parallel`, `ParallelConfig` -> Wiki Section 10.2 |
| **Parameter Optimization** | `docs/source/notebooks/12. Parameter Optimization.ipynb` [docs/source/notebooks/12. Parameter Optimization.ipynb:1-164]() | Optuna, `hyperparam`, `OptimizeResult` -> Wiki Section 10.3 |
| **Margin Trading** | `docs/source/notebooks/13. Margin Trading.ipynb` [docs/source/notebooks/13. Margin Trading.ipynb:1-216]() | Leverage, `StrategyConfig` -> Wiki Section 8.5 |
| **Modeling Slippage** | `docs/source/notebooks/14. Modeling Slippage.ipynb` [docs/source/notebooks/14. Modeling Slippage.ipynb:1-212]() | Slippage Models, `SlippageModel` -> Wiki Section 8.4 |
| **Multiple Time Intervals** | `docs/source/notebooks/15. Multiple Time Intervals.ipynb` [docs/source/notebooks/15. Multiple Time Intervals.ipynb:1-194]() | Timeframe Compression, `IntervalContext` -> Wiki Section 10.1 |
| **Time Series Models** | `docs/source/notebooks/16. Time Series Models.ipynb` [docs/source/notebooks/16. Time Series Models.ipynb:1-197]() | Lag features, `per_bar=True` prediction -> Wiki Section 6.4 |
| **Multi-Symbol Models** | `docs/source/notebooks/17. Multi-Symbol Models.ipynb` [docs/source/notebooks/17. Multi-Symbol Models.ipynb:1-1]() | Pooled multi-symbol models -> Wiki Section 6.2 |
| **Dynamic Symbol Selection** | `docs/source/notebooks/18. Dynamic Symbol Selection.ipynb` [docs/source/notebooks/18. Dynamic Symbol Selection.ipynb:1-1]() | `SymbolSelector` callables -> Wiki Section 3.6 |
| **FAQs** | `docs/source/notebooks/FAQs.ipynb` [docs/source/notebooks/FAQs.ipynb:1-255]() | Cross-cutting usage examples -> Wiki Section 11 & 12 |

Sources: `docs/source/notebooks/1. Getting Started with Data Sources.ipynb` [docs/source/notebooks/1. Getting Started with Data Sources.ipynb:1-213](), `docs/source/notebooks/3. Evaluating with Bootstrap Metrics.ipynb` [docs/source/notebooks/3. Evaluating with Bootstrap Metrics.ipynb:1-186](), `docs/source/notebooks/4. Ranking Long and Short Signals.ipynb` [docs/source/notebooks/4. Ranking Long and Short Signals.ipynb:1-247](), `docs/source/notebooks/9. Rebalancing Positions.ipynb` [docs/source/notebooks/9. Rebalancing Positions.ipynb:1-233](), `docs/source/notebooks/10. Rotational Trading.ipynb` [docs/source/notebooks/10. Rotational Trading.ipynb:1-226](), `docs/source/notebooks/11. Configuring Parallelization.ipynb` [docs/source/notebooks/11. Configuring Parallelization.ipynb:1-227](), `docs/source/notebooks/12. Parameter Optimization.ipynb` [docs/source/notebooks/12. Parameter Optimization.ipynb:1-164](), `docs/source/notebooks/13. Margin Trading.ipynb` [docs/source/notebooks/13. Margin Trading.ipynb:1-216](), `docs/source/notebooks/14. Modeling Slippage.ipynb` [docs/source/notebooks/14. Modeling Slippage.ipynb:1-212](), `docs/source/notebooks/15. Multiple Time Intervals.ipynb` [docs/source/notebooks/15. Multiple Time Intervals.ipynb:1-194](), `docs/source/notebooks/16. Time Series Models.ipynb` [docs/source/notebooks/16. Time Series Models.ipynb:1-197](), `docs/source/notebooks/FAQs.ipynb` [docs/source/notebooks/FAQs.ipynb:1-255]()

---

## Architectural Mapping to Code Entities

The following diagram illustrates how user-facing tutorial concepts (Natural Language Space) map to internal PyBroker modules and class structures (Code Entity Space):

```mermaid
graph TD
    subgraph NaturalLanguage["User Guide / Tutorial Space"]
        T1["Data Sources & Caching"]
        T2["Strategy Execution & Ranking"]
        T3["Machine Learning Models"]
        T4["Optimization & Parallelism"]
    end

    subgraph CodeSpace["Code Entity Space"]
        DS["pybroker.data.DataSource / YFinance"]
        SC["pybroker.strategy.Strategy"]
        EC["pybroker.context.ExecContext"]
        MD["pybroker.model.model"]
        OP["pybroker.optimize.hyperparam"]
        PC["pybroker.parallel.set_parallel"]
    end

    T1 -->|implemented by| DS
    T2 -->|managed by| SC
    T2 -->|exposed via| EC
    T3 -->|configured via| MD
    T4 -->|tuned via| OP
    T4 -->|executed via| PC
```

Sources: `docs/source/notebooks/1. Getting Started with Data Sources.ipynb` [docs/source/notebooks/1. Getting Started with Data Sources.ipynb:1-213](), `docs/source/notebooks/11. Configuring Parallelization.ipynb` [docs/source/notebooks/11. Configuring Parallelization.ipynb:1-227](), `docs/source/notebooks/12. Parameter Optimization.ipynb` [docs/source/notebooks/12. Parameter Optimization.ipynb:1-164]()

---

## Data Flow and Execution Pipeline for Tutorials

When running any example notebook, user code initializes a `Strategy` instance, attaches execution callbacks, indicators, or machine learning models, and triggers a backtest or optimization run. The internal data flow connecting user tutorials to core execution engines is outlined below:

```mermaid
graph TD
    Notebook["Jupyter Notebook Code"] -->|instantiates| Strategy[pybroker.strategy.Strategy]
    Strategy -->|fetches bars via| DataSource[pybroker.data.DataSource]
    DataSource -->|populates| SAS[pybroker.symbol_array_store.SymbolArrayStore]
    SAS -->|feeds data to| IndicatorEngine[pybroker.indicator.IndicatorSet]
    IndicatorEngine -->|computes features for| ModelEngine[pybroker.model.Model]
    ModelEngine -->|supplies predictions to| ExecContext[pybroker.context.ExecContext]
    ExecContext -->|invokes user callback| UserFn["User Strategy Function"]
    UserFn -->|places orders via| Portfolio[pybroker.portfolio.Portfolio]
    Portfolio -->|produces metrics via| BacktestResult[pybroker.result.BacktestResult]
```

Sources: `docs/source/notebooks/2. Backtesting a Strategy.ipynb` [docs/source/notebooks/2. Backtesting a Strategy.ipynb:1-1](), `docs/source/notebooks/6. Training a Model.ipynb` [docs/source/notebooks/6. Training a Model.ipynb:1-1](), `docs/source/notebooks/11. Configuring Parallelization.ipynb` [docs/source/notebooks/11. Configuring Parallelization.ipynb:1-227]()

---

# Page: Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_backtest.py](benchmarks/bench_backtest.py)
- [benchmarks/bench_data.py](benchmarks/bench_data.py)
- [benchmarks/print_bench_diff.py](benchmarks/print_bench_diff.py)
- [benchmarks/run_numba_trial.py](benchmarks/run_numba_trial.py)
- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/model.py](src/pybroker/model.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_lags.py](tests/test_model_lags.py)
- [tests/test_model_timeseries.py](tests/test_model_timeseries.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



This page details the primary components of PyBroker: `Strategy`, `Portfolio`, `Context`, `DataSource`, `Indicator`, and `Model`. Each component has specific responsibilities, and understanding their implementation and interactions is essential for developing algorithmic trading strategies.

Sources: [src/pybroker/strategy.py:819-870](), [src/pybroker/portfolio.py:334-422](), [src/pybroker/context.py:51-145]()

## Component Overview

PyBroker's architecture consists of six primary components defined across core modules:

| Component | Primary Class | Code Location | Responsibility |
|-----------|--------------|----------------|----------------|
| Strategy | `Strategy` | `src/pybroker/strategy.py` | Orchestrates backtesting and walkforward analysis |
| Portfolio | `Portfolio` | `src/pybroker/portfolio.py` | Manages positions, orders, trades, and cash balances |
| Context | `ExecContext` | `src/pybroker/context.py` | Provides per-bar execution interface and data access |
| Data Source | `DataSource` | `src/pybroker/data.py` | Fetches and caches market OHLCV data |
| Indicator | `Indicator` | `src/pybroker/indicator.py` | Computes and memoizes technical indicators |
| Model | `ModelSource` / `ModelTrainer` | `src/pybroker/model.py` | Manages machine learning model training and inference |

Sources: [src/pybroker/strategy.py:819-825](), [src/pybroker/portfolio.py:334-345](), [src/pybroker/context.py:62-120](), [src/pybroker/data.py:1-50](), [src/pybroker/indicator.py:50-90](), [src/pybroker/model.py:50-100]()

---

## Strategy Component

The `Strategy` class is the central orchestrator of PyBroker. It inherits from multiple mixins (`BacktestMixin`, `WalkforwardMixin`, `IndicatorsMixin`, `ModelsMixin`, `EvaluateMixin`, `OptimizeMixin`) to modularize its capabilities.

Diagram: Strategy Class Architecture (Natural Language to Code Entity Mapping)
```mermaid
classDiagram
    class Strategy {
        -_data_source: DataSource
        -_start_date: datetime
        -_end_date: datetime
        -_config: StrategyConfig
        -_executions: set[Execution]
        +add_execution(fn, symbols, models, indicators)
        +backtest(warmup, calc_bootstrap)
        +walkforward(windows, lookahead, train_size)
    }
    
    class BacktestMixin {
        +backtest_executions(config, executions, portfolio)
        +_schedule_order(result, created, delay, sched)
        +_place_buy_orders(date, price_scope, buy_sched)
        +_place_sell_orders(date, price_scope, sell_sched)
    }
    
    class WalkforwardMixin {
        +walkforward_split(df, windows, lookahead, train_size)
    }
    
    class IndicatorsMixin {
        +compute_indicators(indicator_names, df)
    }
    
    class ModelsMixin {
        +train_models(model_sources, df, trained_models)
    }
    
    Strategy --> BacktestMixin: "inherits"
    Strategy --> WalkforwardMixin: "inherits"
    Strategy --> IndicatorsMixin: "inherits"
    Strategy --> ModelsMixin: "inherits"
```
Sources: [src/pybroker/strategy.py:819-870](), [src/pybroker/strategy.py:118-620]()

### Execution Registration

When `add_execution()` is invoked on a `Strategy`, it creates an `Execution` object containing the user-defined trading function (`fn`), target symbols, model names, and indicator dependencies [src/pybroker/strategy.py:905-962]().

Diagram: Execution Registration Entity Mapping
```mermaid
classDiagram
    class Execution {
        +id: int
        +symbols: frozenset[str]
        +fn: Callable
        +model_names: frozenset[str]
        +indicator_names: frozenset[str]
    }
    
    class Strategy {
        -_executions: set[Execution]
        -_execution_id: int
        +add_execution(fn, symbols, models, indicators)
    }
    
    Strategy --> Execution: "creates and stores"
```
Sources: [src/pybroker/strategy.py:93-116](), [src/pybroker/strategy.py:905-962]()

---

## Portfolio Component

The `Portfolio` class manages open positions (`Position`), FIFO entry tracking (`Entry`), orders (`Order`), completed trades (`Trade`), and cash balances [src/pybroker/portfolio.py:334-422]().

Diagram: Portfolio Entity Relations
```mermaid
classDiagram
    class Portfolio {
        +cash: Decimal
        +equity: Decimal
        +long_positions: dict[str, Position]
        +short_positions: dict[str, Position]
        +orders: deque[Order]
        +trades: deque[Trade]
        +buy(date, symbol, shares, fill_price, limit_price, stops)
        +sell(date, symbol, shares, fill_price, limit_price, stops)
        +check_stops(date, price_scope)
        +capture_bar(date, df)
    }
    
    class Position {
        +symbol: str
        +shares: Decimal
        +type: Literal["long", "short"]
        +entries: deque[Entry]
    }
    
    class Entry {
        +id: int
        +date: datetime64
        +shares: Decimal
        +price: Decimal
        +stops: list[Stop]
    }
    
    Portfolio --> Position: "manages"
    Position --> Entry: "contains (FIFO)"
```
Sources: [src/pybroker/portfolio.py:334-422](), [src/pybroker/portfolio.py:116-143]()

---

## Context Components

Context objects provide the interface between user execution logic and the underlying simulation scope [src/pybroker/context.py:1-3]().

Diagram: Context Class Hierarchy
```mermaid
classDiagram
    class BaseContext {
        #_config: StrategyConfig
        #_portfolio: Portfolio
        +total_equity: Decimal
        +cash: Decimal
        +indicator(name, symbol): ndarray
        +preds(name, symbol): ndarray
        +pos(symbol, pos_type): Position
    }
    
    class ExecContext {
        +symbol: str
        +dt: datetime64
        +bars: int
        +buy_shares: Decimal
        +sell_shares: Decimal
        +to_result(): ExecResult
        +long_pos(): Position
        +short_pos(): Position
        +sell_all_shares()
    }
    
    class PosSizeContext {
        +signals(): Iterator[ExecSignal]
        +set_shares(signal, shares)
    }
    
    BaseContext <|-- ExecContext
    BaseContext <|-- PosSizeContext
```
Sources: [src/pybroker/context.py:51-145](), [src/pybroker/context.py:148-406](), [src/pybroker/context.py:409-517]()

---

## DataSource Component

The `DataSource` abstract base class defines the interface for fetching and caching historical OHLCV data [src/pybroker/data.py:1-50](). Built-in implementations include `Alpaca`, `AlpacaCrypto`, and `YFinance`.

Sources: [src/pybroker/data.py:1-150]()

---

## Indicator Component

The `Indicator` class wraps computation functions and integrates with `IndicatorsMixin` to memoize and compute technical indicators across symbol series [src/pybroker/indicator.py:50-120]().

Sources: [src/pybroker/indicator.py:50-150]()

---

## Model Component

The `ModelSource` (subclassed by `ModelTrainer` and `ModelLoader`) manages machine learning estimators, integration with `ModelsMixin`, feature inputs via `ModelInputScope`, and prediction retrieval via `PredictionScope` [src/pybroker/model.py:50-200]().

Sources: [src/pybroker/model.py:50-200]()

---

## Component Interactions

During backtesting, components interact sequentially per bar to evaluate conditions, place orders, and update portfolio metrics.

Diagram: Per-Bar Execution Sequence
```mermaid
sequenceDiagram
    participant S as Strategy
    participant EC as ExecContext
    participant P as Portfolio
    
    S->>EC: set_exec_ctx_data(ctx, date)
    S->>P: portfolio.check_stops(date, price_scope)
    S->>EC: exec_fn(ctx)
    EC->>EC: Set buy_shares, stops, etc.
    S->>EC: ctx.to_result() -> ExecResult
    S->>P: portfolio.buy() / portfolio.sell()
    S->>P: portfolio.capture_bar(date, df)
    S->>P: portfolio.incr_bars()
```
Sources: [src/pybroker/strategy.py:243-386]()

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/cache.py](src/pybroker/cache.py)
- [src/pybroker/data.py](src/pybroker/data.py)
- [src/pybroker/ext/__init__.py](src/pybroker/ext/__init__.py)
- [src/pybroker/ext/data.py](src/pybroker/ext/data.py)
- [src/pybroker/scope.py](src/pybroker/scope.py)
- [tests/fixtures.py](tests/fixtures.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_data.py](tests/test_data.py)
- [tests/test_scope.py](tests/test_scope.py)

</details>



## Purpose and Scope

This page traces how market data flows through PyBroker from external data sources to final backtest results. It covers the complete data pipeline including acquisition, transformation, caching, and consumption during strategy execution.

For information about the scope system's API and usage patterns, see [Walkforward Analysis](#3.3). For details on strategy execution lifecycle, see [Execution Lifecycle](#4.4). For portfolio state management, see [Portfolio State Tracking](#9.3).

Sources: [src/pybroker/strategy.py:118-392](), [src/pybroker/data.py:160-248](), [src/pybroker/scope.py:232-631]()

## Overview: The Complete Pipeline

PyBroker implements a unidirectional data flow with three main stages:

1. **Acquisition**: External APIs → `DataSource` → disk cache → raw `DataFrame`
2. **Transformation**: Raw data → specialized scope objects providing organized access
3. **Consumption**: Scopes → `ExecContext` → user strategy functions → `Portfolio` → `TestResult`

The pipeline is designed to minimize redundant computation through multi-level caching and lazy evaluation.

**Key Pipeline Diagram**

```mermaid
flowchart TB
    subgraph "External Sources"
        API1["Alpaca API"]
        API2["Yahoo Finance API"]
        API3["AKShare API"]
    end
    
    subgraph "Acquisition Layer"
        DS["DataSource.query()"]
        DSCache[("DataSource Cache<br/>diskcache.Cache")]
    end
    
    subgraph "Transformation Layer"
        DF["Raw DataFrame<br/>OHLCV + Custom Cols"]
        CS["ColumnScope<br/>fetch()"]
        IS["IndicatorScope<br/>fetch()"]
        MIS["ModelInputScope<br/>fetch()"]
        PS["PredictionScope<br/>fetch()"]
        PrS["PriceScope<br/>fetch()"]
    end
    
    subgraph "Execution Layer"
        EC["ExecContext"]
        ExecFn["User exec_fn"]
        Portfolio["Portfolio.buy/sell()"]
    end
    
    subgraph "Results Layer"
        TR["TestResult"]
        EM["EvalMetrics"]
    end
    
    API1 --> DS
    API2 --> DS
    API3 --> DS
    DS <--> DSCache
    DS --> DF
    
    DF --> CS
    CS --> IS
    CS --> MIS
    IS --> MIS
    MIS --> PS
    CS --> PrS
    
    CS --> EC
    IS --> EC
    PS --> EC
    EC --> ExecFn
    ExecFn --> EC
    EC --> Portfolio
    PrS --> Portfolio
    
    Portfolio --> TR
    TR --> EM
```

Sources: [src/pybroker/strategy.py:118-392](), [src/pybroker/data.py:160-248](), [src/pybroker/scope.py:232-631]()

## Data Acquisition Stage

### DataSource Query and Caching

The acquisition stage begins when `Strategy.backtest()` or `Strategy.walkforward()` calls `DataSource.query()`. The `DataSource` base class implements a two-tier caching strategy:

```mermaid
flowchart LR
    Query["DataSource.query()<br/>symbols, dates, timeframe"]
    Check["Check Cache<br/>get_cached()"]
    Fetch["Fetch External<br/>_fetch_data()"]
    Store["Store Cache<br/>set_cached()"]
    Verify["verify_data_source_columns()"]
    Return["Return DataFrame"]
    
    Query --> Check
    Check -->|"Cache Hit"| Return
    Check -->|"Cache Miss"| Fetch
    Fetch --> Verify
    Verify --> Store
    Store --> Return
```

The cache key is constructed from:
- Symbol name
- Timeframe in seconds
- Start/end dates
- Adjustment type (optional)

**Cache Key Structure:**

| Component | Type | Purpose |
|-----------|------|---------|
| `symbol` | `str` | Ticker symbol |
| `tf_seconds` | `int` | Timeframe converted to seconds |
| `start_date` | `datetime` | Query start (inclusive) |
| `end_date` | `datetime` | Query end (inclusive) |
| `adjust` | `Any` | Price adjustment type |

Sources: [src/pybroker/data.py:35-158](), [src/pybroker/data.py:171-248]()

### DataSource Implementations

PyBroker provides several built-in `DataSource` implementations:

```mermaid
classDiagram
    class DataSource {
        <<abstract>>
        +query() DataFrame
        #_fetch_data()* DataFrame
        +get_cached() tuple
        +set_cached()
    }
    
    class Alpaca {
        -_api: StockHistoricalDataClient
        +query() DataFrame
        #_fetch_data() DataFrame
    }
    
    class AlpacaCrypto {
        -_api: CryptoHistoricalDataClient
        +query() DataFrame
        #_fetch_data() DataFrame
    }
    
    class YFinance {
        +auto_adjust: bool
        +query() DataFrame
        #_fetch_data() DataFrame
    }
    
    DataSource <|-- Alpaca
    DataSource <|-- AlpacaCrypto
    DataSource <|-- YFinance
```

Each implementation:
1. Calls the external API in `_fetch_data()`
2. Transforms the response to PyBroker's schema
3. Returns a `DataFrame` with required columns: `symbol`, `date`, `open`, `high`, `low`, `close`, `volume`

Sources: [src/pybroker/data.py:316-387](), [src/pybroker/data.py:389-459](), [src/pybroker/data.py:462-570]()

### Data Validation

After fetching, `verify_data_source_columns()` ensures the `DataFrame` contains all required columns before caching:

```python
# Required columns for all data sources
DataCol.SYMBOL.value  # "symbol"
DataCol.DATE.value    # "date"
DataCol.OPEN.value    # "open"
DataCol.HIGH.value    # "high"
DataCol.LOW.value     # "low"
DataCol.CLOSE.value   # "close"
```

Sources: [src/pybroker/data.py:242]()

## Data Transformation Pipeline

Once raw data is acquired, it flows through a series of specialized scope objects that provide efficient, cached access to different data views.

### ColumnScope: Raw Bar Data Access

`ColumnScope` is initialized with the raw `DataFrame` indexed by `[symbol, date]` and provides cached column access per symbol.

```mermaid
flowchart LR
    Init["ColumnScope.__init__()<br/>df indexed by [symbol, date]"]
    Fetch["fetch(symbol, name, end_index)"]
    Cache["_sym_cols cache"]
    Extract["df.loc[symbol, :][name]"]
    Array["Return NDArray"]
    
    Init --> Fetch
    Fetch --> Cache
    Cache -->|"Cache Hit"| Array
    Cache -->|"Cache Miss"| Extract
    Extract --> Cache
    Extract --> Array
```

**Key Methods:**

| Method | Returns | Purpose |
|--------|---------|---------|
| `fetch(symbol, name, end_index)` | `Optional[NDArray]` | Single column for symbol up to `end_index` |
| `fetch_dict(symbol, names, end_index)` | `dict[str, Optional[NDArray]]` | Multiple columns for symbol |
| `bar_data_from_data_columns(symbol, end_index)` | `BarData` | All registered columns as `BarData` object |

The `end_index` parameter enables time-travel during backtesting—data is truncated to prevent look-ahead bias.

Sources: [src/pybroker/scope.py:232-331](), [src/pybroker/strategy.py:180]()

### IndicatorScope: Computed Technical Indicators

`IndicatorScope` provides access to pre-computed indicator values, filtering them to match test dates.

```mermaid
flowchart TB
    IndData["indicator_data: Mapping[IndicatorSymbol, Series]"]
    FilterDates["filter_dates: Sequence[datetime64]"]
    Fetch["fetch(symbol, name, end_index)"]
    Lookup["IndicatorSymbol(name, symbol)"]
    Filter["Series.isin(filter_dates)"]
    Cache["_sym_inds cache"]
    Array["Return NDArray[float64]"]
    
    IndData --> Fetch
    FilterDates --> Fetch
    Fetch --> Lookup
    Lookup --> Cache
    Cache -->|"Cache Hit"| Array
    Cache -->|"Cache Miss"| Filter
    Filter --> Cache
    Filter --> Array
```

The filtering step is critical for walkforward analysis where indicators are computed on all data but accessed per-window.

Sources: [src/pybroker/scope.py:333-380](), [src/pybroker/strategy.py:181]()

### ModelInputScope: ML Model Feature Preparation

`ModelInputScope` constructs feature `DataFrame`s for ML models by combining column data and indicator values.

**Feature Assembly Process:**

```mermaid
flowchart TB
    Fetch["fetch(symbol, model_name, end_index)"]
    GetCols["Get all data columns<br/>from ColumnScope"]
    GetInds["Get indicator names<br/>from ModelSource"]
    FetchInds["Fetch indicator data<br/>from IndicatorScope"]
    BuildDF["Build DataFrame<br/>from columns + indicators"]
    InputCols["Filter to TrainedModel.input_cols"]
    InputFn["Apply ModelSource.input_data_fn"]
    Cache["_sym_inputs cache"]
    Return["Return DataFrame"]
    
    Fetch --> Cache
    Cache -->|"Cache Hit"| Return
    Cache -->|"Cache Miss"| GetCols
    GetCols --> GetInds
    GetInds --> FetchInds
    FetchInds --> BuildDF
    BuildDF --> InputCols
    InputCols --> InputFn
    InputFn --> Cache
    InputFn --> Return
```

The `input_cols` attribute on `TrainedModel` specifies which columns the model expects, enabling feature selection.

Sources: [src/pybroker/scope.py:382-452](), [src/pybroker/strategy.py:182]()

### PredictionScope: ML Model Predictions

`PredictionScope` generates predictions by calling the trained model's prediction function on input data.

```mermaid
flowchart TB
    Fetch["fetch(symbol, model_name, end_index)"]
    GetInput["input_scope.fetch(symbol, model_name)"]
    GetModel["models[ModelSymbol(name, symbol)]"]
    CheckPred["TrainedModel.predict_fn?"]
    CallCustom["Call predict_fn(instance, input)"]
    CallDefault["Call instance.predict(input)"]
    Squeeze["np.squeeze() if needed"]
    Cache["_sym_preds cache"]
    Return["Return NDArray"]
    
    Fetch --> Cache
    Cache -->|"Cache Hit"| Return
    Cache -->|"Cache Miss"| GetInput
    GetInput --> GetModel
    GetModel --> CheckPred
    CheckPred -->|"Custom"| CallCustom
    CheckPred -->|"Default"| CallDefault
    CallCustom --> Squeeze
    CallDefault --> Squeeze
    Squeeze --> Cache
    Squeeze --> Return
```

Sources: [src/pybroker/scope.py:454-518](), [src/pybroker/strategy.py:183]()

### PriceScope: Order Fill Price Resolution

`PriceScope` resolves price specifications (e.g., `PriceType.CLOSE`, callable, numeric) to actual decimal prices.

**Price Type Resolution:**

| Price Type | Resolution Logic |
|------------|------------------|
| `PriceType.OPEN` | Latest open price from `ColumnScope` |
| `PriceType.HIGH` | Latest high price |
| `PriceType.LOW` | Latest low price |
| `PriceType.CLOSE` | Latest close price |
| `PriceType.MIDDLE` | `low + (high - low) / 2` |
| `PriceType.AVERAGE` | `(open + high + low + close) / 4` |
| `int`/`float`/`Decimal` | Direct value |
| `Callable` | Call with `(symbol, BarData)` |

The `round_fill_price` parameter controls whether prices are rounded to the nearest cent.

Sources: [src/pybroker/scope.py:520-631](), [src/pybroker/strategy.py:189]()

## Strategy Execution Stage

### ExecContext: Unified Data Access

During backtesting, each symbol gets an `ExecContext` instance that aggregates all scope objects and provides a high-level API for strategy functions.

**ExecContext Initialization:**

```mermaid
flowchart TB
    Loop["For each test_date in test_dates"]
    UpdateIndex["sym_end_index[sym] += 1"]
    SetData["set_exec_ctx_data(ctx, date)"]
    CallBefore["before_exec_fn(active_ctxs)"]
    CallExec["exec_fns[sym](ctx, *args, **kwargs)"]
    CallAfter["after_exec_fn(active_ctxs)"]
    Convert["ctx.to_result()"]
    Schedule["_schedule_order()"]
    
    Loop --> UpdateIndex
    UpdateIndex --> SetData
    SetData --> CallBefore
    CallBefore --> CallExec
    CallExec --> CallAfter
    CallAfter --> Convert
    Convert --> Schedule
    Schedule --> Loop
```

The `sym_end_index` tracks the current bar position for each symbol, enabling time-travel through scopes.

Sources: [src/pybroker/strategy.py:243-385]()

### Per-Bar Execution Flow

Within each bar, the execution follows this sequence:

```mermaid
sequenceDiagram
    participant Strategy as BacktestMixin
    participant Portfolio
    participant ExecContext
    participant ExecFn as User exec_fn
    participant PosSize as pos_size_handler
    
    Strategy->>Portfolio: check_stops(date, price_scope)
    Strategy->>ExecContext: set_exec_ctx_data(ctx, date)
    Strategy->>ExecFn: Call before_exec_fn
    Strategy->>ExecFn: exec_fn(ctx, *args, **kwargs)
    ExecFn->>ExecContext: Set buy_shares, sell_shares, stops
    Strategy->>ExecFn: Call after_exec_fn
    Strategy->>ExecContext: to_result()
    
    alt Has pos_size_handler
        Strategy->>PosSize: pos_size_handler(pos_ctx)
        PosSize-->>Strategy: Modified shares
    end
    
    Strategy->>Strategy: _schedule_order()
    Strategy->>Portfolio: buy/sell on scheduled date
    Strategy->>Portfolio: capture_bar(date, test_data)
```

Sources: [src/pybroker/strategy.py:289-385]()

### Order Scheduling and Delays

Orders are scheduled with configurable delays to simulate realistic execution:

```mermaid
flowchart LR
    Signal["Signal Generated<br/>on date D"]
    Delay["Apply buy_delay<br/>or sell_delay"]
    Schedule["Schedule for<br/>date D + delay"]
    Add["Add to buy_sched<br/>or sell_sched"]
    Execute["Execute on<br/>scheduled date"]
    
    Signal --> Delay
    Delay --> Schedule
    Schedule --> Add
    Add --> Execute
```

The delay is calculated as:
```
exec_date = dates[current_date_index + delay]
```

If `exec_date` is beyond available data, the order is not scheduled.

Sources: [src/pybroker/strategy.py:463-506](), [src/pybroker/strategy.py:346-375]()

## Results Stage

### Portfolio State Capture

After each bar, `Portfolio.capture_bar()` records portfolio and position snapshots.

```mermaid
flowchart TB
    Capture["capture_bar(date, test_data)"]
    CalcEquity["Calculate total equity"]
    CreatePB["Create PortfolioBar"]
    AppendPB["Append to self.bars"]
    
    subgraph "For Each Position"
        CalcPnL["Calculate unrealized P&L"]
        CalcMAE["Update MAE/MFE"]
        CreatePoB["Create PositionBar"]
        AppendPoB["Append to self.position_bars"]
    end
    
    Capture --> CalcEquity
    CalcEquity --> CreatePB
    CreatePB --> AppendPB
    AppendPB --> CalcPnL
    CalcPnL --> CalcMAE
    CalcMAE --> CreatePoB
    CreatePoB --> AppendPoB
```

**Captured Metrics:**

| Portfolio-Level | Position-Level |
|----------------|----------------|
| Date | Symbol |
| Cash | Shares |
| Market Value | Type (long/short) |
| Equity | Market Value |
| PnL | Unrealized PnL |
| Fees | MAE (Maximum Adverse Excursion) |
| | MFE (Maximum Favorable Excursion) |

Sources: [src/pybroker/portfolio.py]() (referenced in strategy execution)

### TestResult Assembly

After all bars are processed, `Strategy._run_walkforward()` or `Strategy.backtest()` creates a `TestResult`:

```mermaid
flowchart TB
    Portfolio["Portfolio with bars,<br/>position_bars, orders, trades"]
    ConvertBars["Convert bars to DataFrame"]
    ConvertPos["Convert position_bars to DataFrame"]
    ConvertOrders["Convert orders to DataFrame"]
    ConvertTrades["Convert trades to DataFrame"]
    CalcMetrics["EvaluateMixin.evaluate_metrics()"]
    Bootstrap["Optional bootstrap analysis"]
    Signals["Optional get_signals()"]
    Create["Create TestResult"]
    
    Portfolio --> ConvertBars
    Portfolio --> ConvertPos
    Portfolio --> ConvertOrders
    Portfolio --> ConvertTrades
    ConvertBars --> CalcMetrics
    ConvertPos --> CalcMetrics
    ConvertOrders --> CalcMetrics
    ConvertTrades --> CalcMetrics
    CalcMetrics --> Bootstrap
    Bootstrap --> Signals
    Signals --> Create
```

Sources: [src/pybroker/strategy.py:1190-1240]()

### Signal Export

When `StrategyConfig.return_signals` is `True`, `get_signals()` exports all bar data, indicators, and predictions:

```mermaid
flowchart LR
    GetSig["get_signals(symbols, col_scope,<br/>ind_scope, pred_scope)"]
    
    subgraph "Per Symbol"
        InitDF["Initialize DataFrame"]
        AddCols["Add all data columns"]
        AddInds["Add all indicators"]
        AddPreds["Add model predictions<br/>as {model_name}_pred"]
        Store["Store in result dict"]
    end
    
    GetSig --> InitDF
    InitDF --> AddCols
    AddCols --> AddInds
    AddInds --> AddPreds
    AddPreds --> Store
```

Sources: [src/pybroker/scope.py:745-786]()

## Caching Architecture

PyBroker implements three-level caching to minimize redundant computation:

### Cache Hierarchy

```mermaid
flowchart TB
    subgraph "L1: DataSource Cache"
        DSKey["Key: symbol + timeframe + dates + adjust"]
        DSValue["Value: Raw DataFrame"]
    end
    
    subgraph "L2: Indicator Cache"
        IndKey["Key: indicator_name + symbol + dates"]
        IndValue["Value: Series of indicator values"]
    end
    
    subgraph "L3: Model Cache"
        ModKey["Key: model_name + symbol + train_dates"]
        ModValue["Value: Trained model instance"]
    end
    
    DSKey --> DSValue
    IndKey --> IndValue
    ModKey --> ModValue
```

**Cache Configuration:**

| Cache Type | Enabled By | Cache Key Components | Value Type |
|------------|-----------|---------------------|------------|
| DataSource | `enable_data_source_cache()` | symbol, tf_seconds, start/end dates, adjust | `DataFrame` |
| Indicator | `enable_indicator_cache()` | indicator name, symbol, dates | `pd.Series` |
| Model | `enable_model_cache()` | model name, symbol, train dates | `TrainedModel` |

Each cache uses `diskcache.Cache` for persistent storage across runs.

Sources: [src/pybroker/cache.py]() (referenced), [src/pybroker/data.py:40-157](), [src/pybroker/scope.py:44-89]()

## Complete Flow Example

Here's a concrete walkthrough of data flow for a single execution:

**Step-by-Step Data Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Strategy
    participant DataSource
    participant Cache
    participant ColumnScope
    participant IndicatorScope
    participant ExecContext
    participant Portfolio
    
    User->>Strategy: strategy.backtest()
    Strategy->>DataSource: query(symbols, start, end, timeframe)
    DataSource->>Cache: get_cached(symbol, ...)
    Cache-->>DataSource: cached_df or None
    
    alt Cache Miss
        DataSource->>DataSource: _fetch_data() from API
        DataSource->>Cache: set_cached(df)
    end
    
    DataSource-->>Strategy: Return DataFrame
    Strategy->>Strategy: compute_indicators(df)
    Strategy->>ColumnScope: Initialize with df
    Strategy->>IndicatorScope: Initialize with indicator_data
    
    loop For each date
        Strategy->>ExecContext: set_exec_ctx_data(date)
        Strategy->>User: exec_fn(ctx)
        User->>ExecContext: ctx.indicator('rsi')
        ExecContext->>IndicatorScope: fetch('SPY', 'rsi', end_index)
        IndicatorScope-->>ExecContext: NDArray[float64]
        User->>ExecContext: ctx.buy_shares = 100
        Strategy->>Strategy: _schedule_order(result, date, delay)
        
        alt Order Scheduled
            Strategy->>Portfolio: buy(date, symbol, shares, fill_price)
            Portfolio->>ColumnScope: Fetch price via PriceScope
            Portfolio-->>Strategy: Order or None
        end
        
        Strategy->>Portfolio: capture_bar(date, test_data)
    end
    
    Strategy->>Strategy: Create TestResult from Portfolio
    Strategy-->>User: TestResult with metrics
```

**Corresponding Code Flow:**

1. `Strategy.backtest()` → [src/pybroker/strategy.py:1074-1173]()
2. `DataSource.query()` → [src/pybroker/data.py:171-248]()
3. `IndicatorsMixin.compute_indicators()` → [src/pybroker/indicator.py]() (referenced)
4. `BacktestMixin.backtest_executions()` → [src/pybroker/strategy.py:121-392]()
5. Loop through dates → [src/pybroker/strategy.py:243-385]()
6. `set_exec_ctx_data()` → [src/pybroker/context.py]() (referenced)
7. User `exec_fn` calls `ctx.indicator()` → [src/pybroker/context.py]() (referenced)
8. `_schedule_order()` → [src/pybroker/strategy.py:463-506]()
9. `Portfolio.buy()` → [src/pybroker/portfolio.py]() (referenced)
10. `Portfolio.capture_bar()` → [src/pybroker/portfolio.py]() (referenced)
11. Create `TestResult` → [src/pybroker/strategy.py:1190-1240]()

Sources: [src/pybroker/strategy.py:118-1240](), [src/pybroker/data.py:160-248](), [src/pybroker/scope.py:232-786]()

---

# Page: Scope System

# Scope System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/scope.py](src/pybroker/scope.py)
- [tests/fixtures.py](tests/fixtures.py)
- [tests/test_scope.py](tests/test_scope.py)

</details>



The Scope System provides organized, cached access to data during strategy execution. It serves as the data access layer between raw data sources and the execution context, organizing OHLCV columns, computed indicators, model features, predictions, multi-interval data, prices, and pending orders into specialized scope objects that support efficient per-symbol, per-bar queries during backtesting and walkforward analysis.

For information about how data is initially acquired from external APIs, see [Data Sources](#4). For details on how scopes are used within the execution context, see [Execution Context](#7).

## Architecture Overview

The Scope System consists of multiple specialized classes organized in a dependency hierarchy, with `StaticScope` acting as a global registry and specialized scope classes providing access to different data types:

```mermaid
graph TB
    StaticScope["StaticScope<br/>(Global Registry)"]
    ColumnScope["ColumnScope<br/>(OHLCV Data)"]
    IndicatorScope["IndicatorScope<br/>(Technical Indicators)"]
    IntervalScope["IntervalScope<br/>(Multi-Interval Data)"]
    ModelInputScope["ModelInputScope<br/>(ML Features)"]
    PredictionScope["PredictionScope<br/>(Model Predictions)"]
    PriceScope["PriceScope<br/>(Order Fill Prices)"]
    PendingOrderScope["PendingOrderScope<br/>(Scheduled Orders)"]
    
    StaticScope -.registers.-> ColumnScope
    StaticScope -.registers.-> IndicatorScope
    
    ColumnScope --> IndicatorScope
    ColumnScope --> ModelInputScope
    ColumnScope --> PriceScope
    ColumnScope --> IntervalScope
    
    IndicatorScope --> ModelInputScope
    IndicatorScope --> IntervalScope
    
    ModelInputScope --> PredictionScope
    
    StaticScope -.provides metadata.-> ModelInputScope
    StaticScope -.provides metadata.-> PredictionScope
```

Sources: [src/pybroker/scope.py:1-202](), [tests/fixtures.py:28-37]()

## StaticScope: Global Registry

`StaticScope` [src/pybroker/scope.py:130-202]() serves as the global registry for indicators, models, custom data columns, and parameters. It provides the metadata that other scopes use to locate and access data.

### Key Responsibilities

| Responsibility | Methods | Purpose |
|---------------|---------|---------|
| Indicator Registration | `set_indicator()`, `get_indicator()`, `has_indicator()` | Store and retrieve `Indicator` instances by name [src/pybroker/scope.py:181-196]() |
| Model Registration | `set_model_source()`, `get_model_source()`, `has_model_source()` | Store and retrieve model sources by name [src/pybroker/scope.py:148-158]() |
| Column Management | `freeze_data_cols()`, `unfreeze_data_cols()`, `all_data_cols` | Track user-defined column names beyond default OHLCV |
| Parameter Storage | `param()`, `clear_params()` | Global parameter storage accessible across execution |
| Cache Management | `data_source_cache`, `indicator_cache`, `model_cache` | References to disk-based cache objects [src/pybroker/scope.py:154-159]() |

### Column Registration

`StaticScope` maintains sets of column names:
- **Default columns**: Standard OHLCV data (`date`, `open`, `high`, `low`, `close`, `volume`, `vwap`) [src/pybroker/scope.py:162-172]()
- **Custom columns**: User-registered columns via `register_columns()` [src/pybroker/scope.py:173]()

```mermaid
graph LR
    User["UserCode"]
    RegFunc["register_columns"]
    StaticScope["StaticScope"]
    CustomCols["custom_data_cols"]
    
    User -->|"register_columns('rsi', 'macd')"| RegFunc
    RegFunc -->|updates| StaticScope
    StaticScope -->|updates| CustomCols
    
    StaticScope -->|"all_data_cols"| AllCols["default_data_cols | custom_data_cols"]
```

Sources: [src/pybroker/scope.py:130-202](), [tests/test_scope.py:59-97]()

## ColumnScope and SymbolArrayStore Memory Layout

`ColumnScope` caches and retrieves column data from structured array stores. PyBroker leverages contiguous NumPy arrays via internal storage structures like `SymbolArrayStore` to optimize memory layout and avoid overhead during per-bar slice operations.

### Data Structure and Memory Layout

```mermaid
graph TB
    DataFrame["pd.DataFrame<br/>Index: (symbol, date)"]
    ColumnScope["ColumnScope"]
    Store["SymbolArrayStore<br/>Contiguous NDArrays"]
    
    DataFrame -->|conversion| Store
    Store --> ColumnScope
    
    subgraph "Memory Layout"
        Store -->|"Array blocks per symbol/column"| ContiguousArray["Contiguous Float64/Datetime64 Arrays"]
    end
    
    User["ExecContext"]
    User -->|"fetch('SPY', 'close', end_index)"| ColumnScope
    ColumnScope -->|"View slicing (O(1))"| ContiguousArray
```

### Key Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `fetch()` | `fetch(symbol, name, end_index)` | Retrieve single column as `NDArray` |
| `fetch_dict()` | `fetch_dict(symbol, names, end_index)` | Retrieve multiple columns as `dict[str, NDArray]` |
| `bar_data_from_data_columns()` | `bar_data_from_data_columns(symbol, end_index)` | Create `BarData` instance with all registered columns |

Sources: [src/pybroker/scope.py:1-202](), [tests/test_scope.py:182-226]()

## IndicatorScope: Technical Indicator Data

`IndicatorScope` provides access to pre-computed technical indicator values, filtered by date range and cached per `(indicator_name, symbol)` pair.

### Data Structure

```mermaid
graph TB
    IndData["indicator_data:<br/>Mapping[IndicatorSymbol, pd.Series]"]
    FilterDates["filter_dates:<br/>Sequence[datetime64]"]
    IndicatorScope["IndicatorScope"]
    Cache["_sym_inds:<br/>dict[IndicatorSymbol, NDArray]"]
    
    IndData -->|"__init__"| IndicatorScope
    FilterDates -->|"__init__"| IndicatorScope
    IndicatorScope -->|maintains| Cache
    
    User["ExecContext"]
    User -->|"fetch('SPY', 'rsi', end_index)"| IndicatorScope
    IndicatorScope -->|1. Check cache| Cache
    IndicatorScope -->|2. Filter by dates| FilteredData["Series filtered"]
    FilteredData -->|3. Convert to NDArray| Cache
    Cache -->|"NDArray[:end_index]"| User
```

Sources: [tests/fixtures.py:230-232](), [tests/test_scope.py:228-257]()

## IntervalScope: Multi-Interval Data

`IntervalScope` manages multi-timeframe and coarser timeframe compression data, allowing strategies running on primary bars (e.g., 1-minute) to query higher timeframes (e.g., 1-hour) safely without lookahead bias.

### Architecture

```mermaid
graph TB
    IntervalData["IntervalData"]
    IndicatorScope["IndicatorScope"]
    IntervalScope["IntervalScope"]
    
    IntervalData -->|"__init__"| IntervalScope
    IndicatorScope -->|"__init__"| IntervalScope
    
    User["ExecContext"]
    User -->|"fetch_interval('1H', 'SPY', 'close', end_index)"| IntervalScope
    IntervalScope -->|"Lookahead-safe bin mapping"| Result["Array slice"]
```

Sources: [tests/fixtures.py:235-242]()

## ModelInputScope: ML Feature Preparation

`ModelInputScope` assembles model input data by combining column data and indicator values, optionally applying user-defined input preparation functions.

### Data Flow

```mermaid
graph TB
    ColScope["ColumnScope"]
    IndScope["IndicatorScope"]
    Models["models:<br/>Mapping[ModelSymbol, TrainedModel]"]
    
    ModelInputScope["ModelInputScope"]
    
    ColScope -->|"provides"| AllCols["All data columns"]
    IndScope -->|"provides"| IndValues["Indicator values"]
    Models -->|"defines"| InputCols["input_cols"]
    
    AllCols --> DataFrame["Assemble DataFrame"]
    IndValues --> DataFrame
    
    DataFrame --> Filter["Filter to input_cols"]
    Filter --> InputFn["Apply input_data_fn"]
    
    InputFn --> FinalDF["Final Input DataFrame"]
    
    User["PredictionScope"]
    User -->|"fetch"| ModelInputScope
    ModelInputScope --> FinalDF
```

Sources: [tests/fixtures.py:245-247](), [tests/test_scope.py:259-327]()

## PredictionScope: Model Predictions

`PredictionScope` generates and caches model predictions by fetching input data from `ModelInputScope` and invoking model prediction functions.

### Prediction Generation Flow

```mermaid
graph TB
    User["ExecContext"]
    PredScope["PredictionScope"]
    Cache["_sym_preds:<br/>dict[ModelSymbol, NDArray]"]
    
    User -->|"fetch('SPY', 'my_model', end_index)"| PredScope
    PredScope -->|1. Check cache| Cache
    
    Cache -->|"if cached"| Return["Return NDArray[:end_index]"]
    Cache -->|"if not cached"| InputScope["ModelInputScope.fetch()"]
    
    InputScope --> TrainedModel["TrainedModel"]
    TrainedModel --> Predict["predict_fn / instance.predict"]
    Predict --> Squeeze["np.squeeze"]
    Squeeze --> Store["Store in cache"]
    Store --> Return
```

Sources: [tests/fixtures.py:250-252](), [tests/test_scope.py:329-417]()

## PriceScope: Order Fill Prices

`PriceScope` resolves order fill prices from various specifications: `PriceType` enums, numeric values, or callable functions.

### Price Type Resolution

| PriceType | Calculation Source |
|-----------|--------------------|
| `OPEN` | Last open price |
| `HIGH` | Last high price |
| `LOW` | Last low price |
| `CLOSE` | Last close price |
| `MIDDLE` | `low + (high - low) / 2` |
| `AVERAGE` | `(open + high + low + close) / 4` |

Sources: [tests/test_scope.py:419-453]()

## PendingOrderScope: Order Scheduling

`PendingOrderScope` stores orders that have been created but not yet executed, supporting order scheduling with configurable execution delays (`buy_delay`, `sell_delay`).

### Order Management

```mermaid
graph TB
    User["ExecContext"]
    User -->|"add(...)"| Add["PendingOrderScope.add()"]
    Add -->|creates| PendingOrder["PendingOrder"]
    PendingOrder -->|stored in| OrdersDict["_orders / _sym_orders"]
    
    Portfolio["Portfolio"] -->|"orders()"| OrdersDict
    Portfolio -->|"remove(order_id)"| Remove["PendingOrderScope.remove()"]
```

Sources: [tests/fixtures.py:255-264](), [tests/test_scope.py:456-489]()

---

# Page: Strategy System

# Strategy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



The Strategy System is the central orchestrator of PyBroker, coordinating data sources, technical indicators, machine learning models, and portfolio management to execute and evaluate algorithmic trading strategies. At its core, the `Strategy` class [src/pybroker/strategy.py:819-870]() integrates multiple mixins (`BacktestMixin`, `WalkforwardMixin`, `IndicatorsMixin`, `ModelsMixin`, `EvaluateMixin`) to manage execution lifecycles, single-period backtests, and multi-window walkforward analyses.

```mermaid
graph TB
    Strategy["Strategy<br/>(src/pybroker/strategy.py)"]
    BacktestMixin["BacktestMixin<br/>(src/pybroker/strategy.py)"]
    WalkforwardMixin["WalkforwardMixin<br/>(src/pybroker/strategy.py)"]
    IndicatorsMixin["IndicatorsMixin<br/>(src/pybroker/indicator.py)"]
    ModelsMixin["ModelsMixin<br/>(src/pybroker/model.py)"]
    EvaluateMixin["EvaluateMixin<br/>(src/pybroker/eval.py)"]

    Strategy --> |"inherits"| BacktestMixin
    Strategy --> |"inherits"| WalkforwardMixin
    Strategy --> |"inherits"| IndicatorsMixin
    Strategy --> |"inherits"| ModelsMixin
    Strategy --> |"inherits"| EvaluateMixin
```

**Sources:** [src/pybroker/strategy.py:819-870]()

---

## 3.1 Creating Strategies

Trading strategies are defined by registering execution functions via `add_execution()` [src/pybroker/strategy.py:905-1000](). An execution binds a user-defined function (taking an `ExecContext` [src/pybroker/context.py:62-156]()) to a set of symbols, along with any required indicators and machine learning models.

For details on defining strategy logic, registering indicators, and adding models, see [Creating Strategies](#3.1).

**Sources:** [src/pybroker/strategy.py:905-1000](), [src/pybroker/context.py:62-156]()

---

## 3.2 Backtesting

Single-period backtesting executes registered strategies over a historical data range. The `backtest()` method [src/pybroker/strategy.py:1043-1133]() handles date filtering, warmup bar skipping, indicator calculation, and performance evaluation, returning a comprehensive `TestResult` [src/pybroker/strategy.py:783-816]() containing portfolio state, orders, trades, and metrics.

For details on configuration options, warmup periods, and result interpretation, see [Backtesting](#3.2).

**Sources:** [src/pybroker/strategy.py:783-816](), [src/pybroker/strategy.py:1043-1133]()

---

## 3.3 Walkforward Analysis

To prevent overfitting and simulate realistic out-of-sample performance, PyBroker provides walkforward analysis via `walkforward()` [src/pybroker/strategy.py:1135-1307](). This methodology splits historical data into multiple train/test windows, incorporating lookahead protection and model retraining across boundaries.

For details on train/test splitting algorithms and lookahead safeguards, see [Walkforward Analysis](#3.3).

**Sources:** [src/pybroker/strategy.py:1135-1307]()

---

## 3.4 Execution Lifecycle

PyBroker operates on a per-bar execution lifecycle. On each bar, the strategy evaluates warmup conditions, checks and triggers stop orders (`Stop` [src/pybroker/portfolio.py:79-116]()), runs execution hooks (`before_exec`, `after_exec`, `pos_size_handler`), manages pending or persistent limit orders, and calculates target positions.

For details on the per-bar event loop and order placement flow, see [Execution Lifecycle](#3.4).

**Sources:** [src/pybroker/strategy.py:121-392](), [src/pybroker/portfolio.py:79-116]()

---

## 3.5 Rotational Trading and Rebalancing

For portfolio-level rotation strategies, PyBroker supports `RotationContext`, score-based ranking (`long_score` and `short_score` [src/pybroker/context.py:73-90]()), `worst_rank_held` rotation policies, and periodic rebalancing patterns to dynamically shift capital among top-ranked assets.

For details on rotation contexts and rebalancing mechanics, see [Rotational Trading and Rebalancing](#3.5).

**Sources:** [src/pybroker/context.py:73-90](), [tests/test_strategy.py:119-168]()

---

## 3.6 Dynamic Symbol Selection

Strategies can operate on dynamic universes using `SymbolSelector` callables [src/pybroker/common.py:24](). This allows asset pools to update per window or per bar without introducing lookahead bias into indicator computation or execution resolution.

For details on `SymbolSelector` integration and universe selection, see [Dynamic Symbol Selection](#3.6).

**Sources:** [src/pybroker/common.py:24]()

---

# Page: Creating Strategies

# Creating Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/notebooks/1. Getting Started with Data Sources.ipynb](docs/source/notebooks/1. Getting Started with Data Sources.ipynb)
- [docs/source/notebooks/2. Backtesting a Strategy.ipynb](docs/source/notebooks/2. Backtesting a Strategy.ipynb)
- [docs/source/notebooks/3. Evaluating with Bootstrap Metrics.ipynb](docs/source/notebooks/3. Evaluating with Bootstrap Metrics.ipynb)
- [docs/source/notebooks/5. Writing Indicators.ipynb](docs/source/notebooks/5. Writing Indicators.ipynb)
- [docs/source/notebooks/7. Creating a Custom Data Source.ipynb](docs/source/notebooks/7. Creating a Custom Data Source.ipynb)
- [docs/source/notebooks/8. Applying Stops.ipynb](docs/source/notebooks/8. Applying Stops.ipynb)
- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



This page guides users through creating basic trading strategies in PyBroker, including instantiating `Strategy` objects [src/pybroker/strategy.py:819-900](), defining execution functions, registering executions with `add_execution()` [src/pybroker/strategy.py:905-987](), assigning symbols, and integrating indicators and models. For information about running backtests, see [Backtesting](#3.2). For walkforward analysis, see [Walkforward Analysis](#3.3). For details on the per-bar execution flow, see [Execution Lifecycle](#3.4).

Sources: [src/pybroker/strategy.py:819-987]()

---

## Strategy Initialization

A trading strategy is initialized by instantiating the `Strategy` class [src/pybroker/strategy.py:819-900]() with a data source and date range. The data source can be either a `DataSource` implementation or a `pandas.DataFrame` containing OHLCV data.

**Constructor Signature:**

```python
Strategy(
    data_source: Union[DataSource, pd.DataFrame],
    start_date: Union[str, datetime],
    end_date: Union[str, datetime],
    config: Optional[StrategyConfig] = None
)
```

**Parameters:**
- `data_source`: A `DataSource` instance (e.g., `YFinance()`, `Alpaca()`) or a DataFrame with columns `date`, `symbol`, `open`, `high`, `low`, `close`, and optionally `volume`. See [Built-in Data Sources](#4.1) for available providers.
- `start_date`: Starting date for the backtest period (inclusive), as a string or `datetime` object.
- `end_date`: Ending date for the backtest period (inclusive), as a string or `datetime` object.
- `config`: Optional `StrategyConfig` object specifying initial cash, position limits, fees, delays, and other settings. See [Strategy Configuration](#12.1) for details.

**Validation:**

The constructor validates the data source and date range [src/pybroker/strategy.py:847-900](). For DataFrame sources, it verifies required columns are present. For date ranges, it ensures `start_date` is before or equal to `end_date`.

**Example:**

```python
from pybroker import Strategy, YFinance

strategy = Strategy(
    data_source=YFinance(),
    start_date='2020-01-01',
    end_date='2022-12-31'
)
```

Sources: [src/pybroker/strategy.py:819-900](), [tests/test_strategy.py:1175-1200]()

---

## Execution Functions

An execution function contains the trading logic that runs for each symbol on each bar of data. It receives an `ExecContext` object [src/pybroker/context.py:536-555]() that provides access to bar data, indicators, model predictions, portfolio state, and methods for placing orders.

**Function Signature:**

```python
def exec_fn(ctx: ExecContext) -> None:
    # Trading logic here
    pass
```

The function takes a single argument `ctx` of type `ExecContext` and returns `None`. Trading signals are communicated by setting attributes on the context object rather than returning values.

**Setting Buy Signals:**

```python
def exec_fn(ctx: ExecContext):
    if <buy_condition>:
        ctx.buy_shares = 100          # Number of shares to buy
        ctx.buy_fill_price = PriceType.CLOSE  # Optional: fill price type
        ctx.buy_limit_price = 50.00   # Optional: limit price
```

**Setting Sell Signals:**

```python
def exec_fn(ctx: ExecContext):
    if <sell_condition>:
        ctx.sell_shares = 100         # Number of shares to sell short
        ctx.sell_fill_price = PriceType.OPEN  # Optional: fill price type
        ctx.sell_limit_price = 60.00  # Optional: limit price
```

**Setting Stop Orders:**

Stops can be attached to new positions by setting stop attributes before setting share quantities [src/pybroker/context.py:1047-1282]():

```python
def exec_fn(ctx: ExecContext):
    if not ctx.long_pos():
        ctx.stop_loss_pct = 2        # Stop loss at 2% below entry
        ctx.stop_profit_pct = 10     # Take profit at 10% above entry
        ctx.buy_shares = 100
```

See [Stop Orders](#8.2) for comprehensive documentation on stop types and configuration.

**Exiting Positions:**

```python
def exec_fn(ctx: ExecContext):
    if ctx.long_pos() and <exit_condition>:
        ctx.sell_all_shares()  # Liquidate entire long position
        
    if ctx.short_pos() and <cover_condition>:
        ctx.cover_all_shares()  # Cover entire short position
```

Sources: [src/pybroker/context.py:536-1395](), [src/pybroker/strategy.py:93-116](), [tests/test_strategy.py:1052-1127]()

---

## Adding Executions

Once an execution function is defined, it must be registered with the strategy using `add_execution()` [src/pybroker/strategy.py:905-987](). This method associates the function with specific symbols and optionally with indicators and models.

**Method Signature:**

```python
strategy.add_execution(
    fn: Optional[Callable[[ExecContext], None]],
    symbols: Union[str, Iterable[str]],
    models: Optional[Union[ModelSource, Iterable[ModelSource]]] = None,
    indicators: Optional[Union[Indicator, Iterable[Indicator]]] = None,
    *args: Any,
    **kwargs: Any
)
```

**Parameters:**
- `fn`: The execution function that implements trading logic. Can be `None` if only training models without trading.
- `symbols`: Ticker symbol(s) to apply the execution function to. The function is called separately for each symbol on each bar.
- `models`: Optional `ModelSource` objects to train/load for the execution. See [Defining Models](#6.1).
- `indicators`: Optional `Indicator` objects to compute for the execution. See [Creating Custom Indicators](#5.2).
- `args`, `kwargs`: Additional positional and keyword arguments passed to `fn`.

**Symbol Assignment Rules:**

Each symbol can only be assigned to one execution [src/pybroker/strategy.py:937-942](). Attempting to add a symbol to multiple executions raises a `ValueError`.

**Example - Basic Execution:**

```python
from pybroker import Strategy, YFinance

def buy_and_hold(ctx):
    if not ctx.long_pos():
        ctx.buy_shares = 100

strategy = Strategy(YFinance(), '2020-01-01', '2022-12-31')
strategy.add_execution(buy_and_hold, ['AAPL', 'MSFT', 'SPY'])
```

**Example - With Indicators:**

```python
from pybroker import indicator

@indicator('rsi')
def rsi_indicator(data):
    # Calculate RSI
    return rsi_values

def mean_reversion(ctx):
    rsi = ctx.indicator('rsi')
    if rsi[-1] < 35 and not ctx.long_pos():
        ctx.buy_shares = 100
    elif rsi[-1] > 65 and ctx.long_pos():
        ctx.sell_all_shares()

strategy.add_execution(
    mean_reversion,
    symbols=['AAPL', 'MSFT'],
    indicators=rsi_indicator
)
```

**Example - With Models:**

```python
from pybroker import model

def train_model(train_data, test_data, symbol):
    # Train ML model
    return trained_model

my_model = model('prediction_model', train_model, indicators=[...])

def model_strategy(ctx):
    preds = ctx.preds('prediction_model')
    if preds[-1] > 0.7 and not ctx.long_pos():
        ctx.buy_shares = 100

strategy.add_execution(
    model_strategy,
    symbols=['AAPL'],
    models=my_model
)
```

**Internal Representation:**

Each call to `add_execution()` creates an `Execution` object [src/pybroker/strategy.py:93-116]() containing a unique execution ID, a frozen set of symbols, a reference to the execution function, model/indicator names, and positional/keyword arguments. These `Execution` instances are stored in the strategy and evaluated during backtesting.

Sources: [src/pybroker/strategy.py:905-987](), [tests/test_strategy.py:1037-1127]()

---

## Execution Context API

The `ExecContext` object [src/pybroker/context.py:536-555]() passed to execution functions provides access to bar data, indicators, models, portfolio state, and order placement methods.

### Diagram: ExecContext Interface Structure

Title: "ExecContext Interface Structure"
```mermaid
graph TB
    ExecContext["ExecContext"]
    
    subgraph BarData["Bar Data Access"]
        date["date: NDArray"]
        open["open: NDArray"]
        high["high: NDArray"]
        low["low: NDArray"]
        close["close: NDArray"]
        volume["volume: Optional[NDArray]"]
        dt["dt: datetime"]
        bars["bars: int"]
    end
    
    subgraph Indicators["Indicator Access"]
        indicator_method["indicator(name: str)"]
        indicator_return["-> NDArray[float64]"]
    end
    
    subgraph Models["Model Access"]
        model_method["model(name: str)"]
        preds_method["preds(name: str)"]
        input_method["input(name: str)"]
        model_return["-> TrainedModel"]
        preds_return["-> NDArray"]
        input_return["-> DataFrame"]
    end
    
    subgraph Portfolio["Portfolio State"]
        long_pos["long_pos()"]
        short_pos["short_pos()"]
        positions["positions()"]
        cash["cash: Decimal"]
        equity["total_equity: Decimal"]
        orders["orders()"]
        trades["trades()"]
    end
    
    subgraph OrderPlacement["Order Placement"]
        buy_shares["buy_shares: Optional[int|float|Decimal]"]
        sell_shares["sell_shares: Optional[int|float|Decimal]"]
        buy_fill_price["buy_fill_price: PriceType|int|float"]
        sell_fill_price["sell_fill_price: PriceType|int|float"]
        buy_limit["buy_limit_price: Optional[Decimal]"]
        sell_limit["sell_limit_price: Optional[Decimal]"]
    end
    
    subgraph Stops["Stop Configuration"]
        stop_loss["stop_loss: Optional[Decimal]"]
        stop_loss_pct["stop_loss_pct: Optional[Decimal]"]
        stop_profit["stop_profit: Optional[Decimal]"]
        stop_trailing["stop_trailing: Optional[Decimal]"]
        hold_bars["hold_bars: Optional[int]"]
    end
    
    subgraph Utilities["Utility Methods"]
        calc_target["calc_target_shares()"]
        foreign["foreign(symbol: str)"]
        sell_all["sell_all_shares()"]
        cover_all["cover_all_shares()"]
    end
    
    ExecContext --> BarData
    ExecContext --> Indicators
    ExecContext --> Models
    ExecContext --> Portfolio
    ExecContext --> OrderPlacement
    ExecContext --> Stops
    ExecContext --> Utilities
```

Sources: [src/pybroker/context.py:536-1395]()

### Bar Data Properties

| Property | Type | Description |
|----------|------|-------------|
| `ctx.symbol` | `str` | Current ticker symbol being processed [src/pybroker/context.py:560]() |
| `ctx.dt` | `datetime` | Current bar's date as datetime object [src/pybroker/context.py:684-686]() |
| `ctx.bars` | `int` | Number of bars that have completed [src/pybroker/context.py:734-738]() |
| `ctx.date` | `NDArray[datetime64]` | Array of dates up to current bar [src/pybroker/context.py:690-696]() |
| `ctx.open` | `NDArray[float64]` | Array of open prices up to current bar [src/pybroker/context.py:698-704]() |
| `ctx.high` | `NDArray[float64]` | Array of high prices up to current bar [src/pybroker/context.py:706-712]() |
| `ctx.low` | `NDArray[float64]` | Array of low prices up to current bar [src/pybroker/context.py:714-720]() |
| `ctx.close` | `NDArray[float64]` | Array of close prices up to current bar [src/pybroker/context.py:722-728]() |
| `ctx.volume` | `Optional[NDArray[float64]]` | Array of volumes up to current bar [src/pybroker/context.py:730-732]() |

All arrays are sorted in ascending chronological order. The most recent value is at index `-1`.

Sources: [src/pybroker/context.py:684-765]()

### Indicator and Model Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `ctx.indicator(name)` | `NDArray[float64]` | Returns indicator values up to current bar [src/pybroker/context.py:880-895]() |
| `ctx.model(name)` | `Any` | Returns trained model instance [src/pybroker/context.py:900-915]() |
| `ctx.preds(name)` | `NDArray` | Returns model predictions up to current bar [src/pybroker/context.py:917-932]() |
| `ctx.input(name)` | `DataFrame` | Returns model input data up to current bar [src/pybroker/context.py:934-944]() |

Sources: [src/pybroker/context.py:880-944]()

### Portfolio State Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `ctx.long_pos()` | `Optional[Position]` | Returns long position for current symbol if exists [src/pybroker/context.py:80-95]() |
| `ctx.short_pos()` | `Optional[Position]` | Returns short position for current symbol if exists [src/pybroker/context.py:97-112]() |
| `ctx.positions(symbol, pos_type)` | `Iterator[Position]` | Yields positions filtered by symbol and/or type [src/pybroker/context.py:114-140]() |
| `ctx.orders()` | `Iterator[Order]` | Yields all filled orders [src/pybroker/context.py:142-155]() |
| `ctx.trades()` | `Iterator[Trade]` | Yields all completed trades [src/pybroker/context.py:157-170]() |

Sources: [src/pybroker/context.py:80-233](), [src/pybroker/context.py:946-983]()

### Order Placement Attributes

To place orders, set these attributes on the `ExecContext` [src/pybroker/context.py:1283-1385]():

| Attribute | Type | Description |
|-----------|------|-------------|
| `ctx.buy_shares` | `int\|float\|Decimal` | Number of shares to buy (long) |
| `ctx.sell_shares` | `int\|float\|Decimal` | Number of shares to sell (short) |
| `ctx.buy_fill_price` | `PriceType\|int\|float\|Callable` | Fill price for buy orders |
| `ctx.sell_fill_price` | `PriceType\|int\|float\|Callable` | Fill price for sell orders |
| `ctx.buy_limit_price` | `int\|float\|Decimal` | Limit price for buy orders |
| `ctx.sell_limit_price` | `int\|float\|Decimal` | Limit price for sell orders |
| `ctx.hold_bars` | `int` | Number of bars to hold position before auto-exit |

Sources: [src/pybroker/context.py:536-675](), [src/pybroker/context.py:1283-1385]()

---

## Strategy-Execution-Context Mapping & Flow

This diagram bridges natural language strategy concepts to actual codebase entities like `Strategy`, `StrategyConfig`, `Execution`, `ExecContext`, and data structures.

### Diagram: Strategy Component Code Entity Mapping

Title: "Strategy Component Code Entity Mapping"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Concepts"]
    NL_Strat["Trading Strategy"]
    NL_Config["Strategy Settings & Cash"]
    NL_Exec["Execution Rule Function"]
    NL_Context["Bar & Portfolio Context"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    StrategyClass["Strategy (pybroker.strategy.Strategy)"]
    ConfigClass["StrategyConfig (pybroker.config.StrategyConfig)"]
    AddExecMethod["Strategy.add_execution()"]
    ExecutionClass["Execution (pybroker.strategy.Execution)"]
    ContextClass["ExecContext (pybroker.context.ExecContext)"]
    end

    NL_Strat --> StrategyClass
    NL_Config --> ConfigClass
    NL_Exec --> AddExecMethod
    AddExecMethod --> ExecutionClass
    ExecutionClass --> ContextClass
    StrategyClass -.->|"orchestrates backtest"| ContextClass
```

Sources: [src/pybroker/strategy.py:819-987](), [src/pybroker/context.py:536-555]()

---

## Complete Examples

### Example 1: Simple Moving Average Crossover

```python
from pybroker import Strategy, YFinance, indicator
import numpy as np

@indicator('sma_20')
def sma_20(data):
    return np.mean(data.close[-20:]) if len(data.close) >= 20 else np.nan

@indicator('sma_50')
def sma_50(data):
    return np.mean(data.close[-50:]) if len(data.close) >= 50 else np.nan

def sma_crossover(ctx):
    if len(ctx.indicator('sma_20')) < 50:
        return  # Wait for indicators to stabilize
    
    sma_20_vals = ctx.indicator('sma_20')
    sma_50_vals = ctx.indicator('sma_50')
    
    # Golden cross - buy signal
    if sma_20_vals[-2] <= sma_50_vals[-2] and sma_20_vals[-1] > sma_50_vals[-1]:
        if not ctx.long_pos():
            ctx.buy_shares = ctx.calc_target_shares(0.1, ctx.close[-1])
            ctx.stop_loss_pct = 5
    
    # Death cross - sell signal
    if sma_20_vals[-2] >= sma_50_vals[-2] and sma_20_vals[-1] < sma_50_vals[-1]:
        if ctx.long_pos():
            ctx.sell_all_shares()

strategy = Strategy(YFinance(), '2020-01-01', '2022-12-31')
strategy.add_execution(
    sma_crossover,
    symbols=['SPY', 'QQQ'],
    indicators=[sma_20, sma_50]
)
```

Sources: [tests/test_strategy.py:1070-1083]()

### Example 2: Mean Reversion with Position Sizing

```python
from pybroker import Strategy, YFinance, StrategyConfig, indicator
import numpy as np

@indicator('zscore')
def zscore_indicator(data):
    window = 20
    if len(data.close) < window:
        return 0
    mean = np.mean(data.close[-window:])
    std = np.std(data.close[-window:])
    return (data.close[-1] - mean) / std if std > 0 else 0

def mean_reversion(ctx):
    zscore = ctx.indicator('zscore')[-1]
    
    # Enter on oversold
    if zscore < -2 and not ctx.long_pos():
        shares = ctx.calc_target_shares(0.2, ctx.close[-1])
        ctx.buy_shares = shares
        ctx.stop_loss_pct = 3
        ctx.hold_bars = 10
    
    # Exit on overbought or mean reversion
    elif zscore > 2 or (ctx.long_pos() and zscore > -0.5):
        if ctx.long_pos():
            ctx.sell_all_shares()

config = StrategyConfig(
    initial_cash=100_000,
    max_long_positions=3,
    buy_delay=1
)

strategy = Strategy(YFinance(), '2020-01-01', '2022-12-31', config)
strategy.add_execution(
    mean_reversion,
    symbols=['AAPL', 'MSFT', 'GOOGL', 'AMZN'],
    indicators=zscore_indicator
)
```

Sources: [tests/test_strategy.py:1190-1255](), [src/pybroker/config.py:1-100]()

---

## Session State and Execution Hooks

Each execution function has access to a `session` dictionary via `ctx.session` [src/pybroker/context.py:661](). This dictionary persists across all bars for a given symbol, allowing state to be maintained throughout the backtest.

Strategies also support optional execution hooks (`before_exec` and `after_exec`) configured via `set_before_exec()` and `set_after_exec()` to run custom logic globally across all symbol contexts before or after per-bar executions [src/pybroker/strategy.py:1022-1036]().

Sources: [src/pybroker/context.py:661](), [src/pybroker/strategy.py:1022-1036]()

---

# Page: Backtesting

# Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



## Purpose and Scope

This page explains single-period backtesting in PyBroker, where a trading strategy is executed once across a continuous historical dataset. Backtesting simulates how a strategy would have performed in the past by replaying historical price data bar-by-bar and executing trading logic.

For information about walkforward analysis (multiple train/test windows with model retraining), see [Data Caching](#4.3). For details on creating strategy execution functions, see [Built-in Data Sources](#4.1). For the complete execution lifecycle including warmup and stop checking, see [Execution Lifecycle](#4.4).

Sources: [src/pybroker/strategy.py:1043-1133]()

---

## Backtesting Overview

Backtesting in PyBroker is implemented through the `Strategy.backtest()` method, which is a convenience wrapper around `Strategy.walkforward()` with `windows=1`. The backtesting engine processes historical data chronologically, executing user-defined trading logic on each bar and maintaining a simulated portfolio.

### Key Components

The backtesting system consists of several primary components that coordinate data fetching, indicator computation, model training, execution loops, and portfolio state tracking:

```mermaid
graph TB
    subgraph "UserCode"
        User["User creates Strategy<br/>and calls backtest()"]
    end
    
    subgraph "StrategyLayer"
        Strategy["Strategy.backtest()"]
        Walkforward["Strategy.walkforward()<br/>(windows=1)"]
    end
    
    subgraph "ExecutionLayer"
        BacktestExecs["BacktestMixin.backtest_executions()"]
        ExecLoop["Per-bar execution loop"]
    end
    
    subgraph "DataComputation"
        DataFetch["Data fetching"]
        IndComp["Indicator computation"]
        ModelTrain["Model training"]
    end
    
    subgraph "PortfolioManagement"
        Portfolio["Portfolio tracking"]
        Orders["Order scheduling & execution"]
        Stops["Stop order checking"]
    end
    
    subgraph "Results"
        TestResult["TestResult object"]
        Metrics["EvalMetrics"]
    end
    
    User --> Strategy
    Strategy --> Walkforward
    Walkforward --> DataFetch
    Walkforward --> IndComp
    Walkforward --> ModelTrain
    Walkforward --> BacktestExecs
    BacktestExecs --> ExecLoop
    ExecLoop --> Portfolio
    ExecLoop --> Orders
    ExecLoop --> Stops
    Portfolio --> TestResult
    TestResult --> Metrics
```

Sources: [src/pybroker/strategy.py:1043-1133](), [src/pybroker/strategy.py:819-870]()

---

## The backtest() Method

The `Strategy.backtest()` method is the main entry point for single-period backtesting. It executes all registered execution functions across historical data and returns a `TestResult` object containing portfolio performance, orders, trades, and evaluation metrics.

### Method Signature

```python
def backtest(
    self,
    start_date: Optional[Union[str, datetime]] = None,
    end_date: Optional[Union[str, datetime]] = None,
    timeframe: str = "",
    between_time: Optional[tuple[str, str]] = None,
    days: Optional[Union[str, Day, Iterable[Union[str, Day]]]] = None,
    lookahead: int = 1,
    train_size: float = 0,
    shuffle: bool = False,
    calc_bootstrap: bool = False,
    disable_parallel: bool = False,
    warmup: Optional[int] = None,
    portfolio: Optional[Portfolio] = None,
    adjust: Optional[Any] = None,
    seed: Optional[int] = 42,
) -> TestResult
```

Sources: [src/pybroker/strategy.py:1043-1133]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `start_date` | `str` or `datetime` | `None` | Starting date of backtest (inclusive). Must be within the `Strategy` constructor's date range. If `None`, uses the constructor's `start_date`. |
| `end_date` | `str` or `datetime` | `None` | Ending date of backtest (inclusive). Must be within the `Strategy` constructor's date range. If `None`, uses the constructor's `end_date`. |
| `timeframe` | `str` | `""` | Timeframe resolution string (e.g., `"1d"`, `"1h 30m"`). Supports units: `s`/`sec`, `m`/`min`, `h`/`hour`, `d`/`day`, `w`/`week`. |
| `between_time` | `tuple[str, str]` | `None` | Time range filter (e.g., `("9:30", "16:00")`) to restrict backtesting to specific hours of day. |
| `days` | `str`, `Day`, or `Iterable` | `None` | Day-of-week filter (e.g., `"mon"`, `["tues", "fri"]`) to restrict backtesting to specific days. |
| `lookahead` | `int` | `1` | Number of bars in the future for target prediction. Used to prevent data leakage in model training. |
| `train_size` | `float` | `0` | Fraction of data to use for training models (0 to 1). A value of `0` means no training. |
| `shuffle` | `bool` | `False` | Whether to randomly shuffle training data. |
| `calc_bootstrap` | `bool` | `False` | Whether to compute randomized bootstrap evaluation metrics with confidence intervals. |
| `disable_parallel` | `bool` | `False` | If `True`, compute indicators serially. If `False`, compute in parallel using multiple processes. |
| `warmup` | `int` | `None` | Number of bars to skip before executing trading logic. Used to allow indicators to stabilize. |
| `portfolio` | `Portfolio` | `None` | Custom `Portfolio` instance. If `None`, creates a new portfolio with initial cash from `StrategyConfig`. |
| `adjust` | `Any` | `None` | Type of adjustment to apply to data source (e.g., for stock splits, dividends). |
| `seed` | `int` | `42` | Random seed for reproducibility in bootstrap calculations. |

Sources: [src/pybroker/strategy.py:1043-1133](), [tests/test_strategy.py:1404-1414]()

### Return Value

Returns a `TestResult` object containing execution history, trades, orders, portfolio snapshots, and metrics.

Sources: [src/pybroker/strategy.py:784-816](), [tests/test_strategy.py:1404-1414]()

---

## Configuration Options

Backtesting behavior is controlled by `StrategyConfig` parameters passed to the `Strategy` constructor, governing initial cash, fee modes, position limits, delays, and output formats.

Sources: [src/pybroker/strategy.py:871-892](), [src/pybroker/config.py]()

---

## Backtesting Execution Flow

The backtesting engine processes historical data through multiple phases from initialization to metric evaluation.

### High-Level Execution Phases

```mermaid
flowchart TD
    Start["Strategy.backtest()"] --> Init["Initialize backtest"]
    Init --> Validate["Validate configuration<br/>and date ranges"]
    Validate --> FetchData["Fetch historical data<br/>from DataSource"]
    FetchData --> FilterData["Apply date/time filters<br/>(between_time, days)"]
    FilterData --> CompInd["Compute indicators<br/>(parallel or serial)"]
    CompInd --> TrainModels["Train ML models<br/>(if train_size > 0)"]
    TrainModels --> InitPort["Initialize Portfolio<br/>with initial_cash"]
    InitPort --> BarLoop["Per-bar execution loop"]
    BarLoop --> AggResults["Aggregate results"]
    AggResults --> CalcMetrics["Calculate evaluation metrics"]
    CalcMetrics --> Bootstrap{"calc_bootstrap?"}
    Bootstrap -->|Yes| RunBoot["Run bootstrap analysis"]
    Bootstrap -->|No| Return["Return TestResult"]
    RunBoot --> Return
```

Sources: [src/pybroker/strategy.py:1216-1307](), [src/pybroker/strategy.py:1329-1414]()

### Per-Bar Execution Loop

The core of backtesting is the per-bar loop in `BacktestMixin.backtest_executions()`. This method processes each bar chronologically, maintaining strict time ordering to prevent lookahead bias.

```mermaid
flowchart TD
    Start["StartBarLoop"] --> NextBar["Get next bar date"]
    NextBar --> UpdateIndex["Update sym_end_index<br/>for each symbol"]
    UpdateIndex --> CheckWarmup{"Within warmup<br/>period?"}
    CheckWarmup -->|Yes| Skip["Skip execution"]
    CheckWarmup -->|No| CheckStops["Portfolio.check_stops()<br/>Evaluate stop orders"]
    CheckStops --> ExecScheduled["Execute scheduled orders<br/>from previous bars"]
    ExecScheduled --> CaptureBar["Portfolio.capture_bar()<br/>Record portfolio state"]
    CaptureBar --> BeforeExec{"before_exec_fn<br/>defined?"}
    BeforeExec -->|Yes| CallBefore["Call before_exec_fn(ctxs)"]
    BeforeExec -->|No| ExecFns["Call exec_fn for each symbol"]
    CallBefore --> ExecFns
    ExecFns --> AfterExec{"after_exec_fn<br/>defined?"}
    AfterExec -->|Yes| CallAfter["Call after_exec_fn(ctxs)"]
    AfterExec -->|No| CheckSlippage{"slippage_model<br/>defined?"}
    CallAfter --> CheckSlippage
    CheckSlippage -->|Yes| ApplySlip["Apply slippage to shares"]
    CheckSlippage -->|No| CollectResults["Collect ExecResult objects"]
    ApplySlip --> CollectResults
    CollectResults --> PosSize{"pos_size_handler<br/>defined?"}
    PosSize -->|Yes| CallPosSize["Call pos_size_handler()<br/>Adjust share quantities"]
    PosSize -->|No| Schedule["Schedule orders with delays"]
    CallPosSize --> Schedule
    Schedule --> MoreBars{"More bars?"}
    MoreBars -->|Yes| NextBar
    MoreBars -->|No| Done["End bar loop"]
    Skip --> MoreBars
```

Sources: [src/pybroker/strategy.py:121-392](), [src/pybroker/strategy.py:236-392]()

---

## Warmup Periods

Warmup periods allow indicators to stabilize before strategy execution begins. During the warmup period, bars are processed and indicators are computed, but execution functions are not called.

Sources: [src/pybroker/strategy.py:248-250](), [tests/test_strategy.py:2498-2508]()

---

## Date and Time Filtering

Backtesting can be restricted to specific date ranges, times of day, and days of week via `start_date`, `end_date`, `between_time`, and `days` parameters.

Sources: [src/pybroker/strategy.py:1223-1242](), [src/pybroker/strategy.py:1433-1443]()

---

## Order Execution and Delays

PyBroker simulates realistic order execution by introducing configurable delays between signal generation and order fills.

```mermaid
sequenceDiagram
    participant Exec as "exec_fn"
    participant Ctx as "ExecContext"
    participant Sched as "Order Scheduler"
    participant Port as "Portfolio"
    
    Note over Exec,Port: Bar N: Signal Generation
    Exec->>Ctx: Set buy_shares = 100
    Ctx->>Ctx: Store in ExecContext
    Exec->>Ctx: Set buy_fill_price
    
    Note over Exec,Port: After all exec_fn calls
    Ctx->>Sched: Create ExecResult
    Sched->>Sched: Calculate exec date<br/>(current date + buy_delay)
    Sched->>Sched: Store in buy_sched[date]
    
    Note over Exec,Port: Bar N+buy_delay: Order Execution
    Sched->>Port: Retrieve scheduled orders
    Port->>Port: Validate cash available
    Port->>Port: Calculate fill price
    Port->>Port: Create Order record
    Port->>Port: Update positions
```

Sources: [src/pybroker/strategy.py:463-506](), [src/pybroker/strategy.py:507-557]()

---

## Execution Hooks

Execution hooks (`before_exec_fn` and `after_exec_fn`) allow custom logic to run before and after the main execution functions on each bar.

Sources: [src/pybroker/strategy.py:1002-1024](), [src/pybroker/strategy.py:318-328]()

---

## Position Sizing

Position sizing handlers enable portfolio-level risk management by adjusting share quantities across all pending signals before orders are placed.

Sources: [src/pybroker/strategy.py:1030-1041](), [src/pybroker/strategy.py:275-288]()

---

## Slippage Models

Slippage models simulate market impact by adjusting fill prices and share quantities during execution.

Sources: [src/pybroker/strategy.py:901-903](), [src/pybroker/strategy.py:394-403]()

---

## Test Results

The `TestResult` object returned by `backtest()` contains comprehensive performance metrics, portfolio states, trades, and orders.

Sources: [src/pybroker/strategy.py:784-816]()

---

## Summary

Backtesting in PyBroker provides a robust, chronological framework for evaluating trading strategies with rigorous lookahead protection, warmup periods, realistic order delays, and comprehensive metrics evaluation.

Sources: [src/pybroker/strategy.py:1043-1307]()

---

# Page: Walkforward Analysis

# Walkforward Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



## Purpose and Scope

This document details the walkforward analysis methodology implemented in PyBroker via `WalkforwardMixin` [src/pybroker/strategy.py:636-780]() and `Strategy.walkforward()` [src/pybroker/strategy.py:1135-1308](). Walkforward analysis provides a realistic evaluation of algorithmic trading strategies by simulating out-of-sample trading performance with periodic model retraining. This page covers data splitting mechanisms, lookahead protection, model retraining lifecycles, and portfolio state continuity across windows.

For basic backtesting without model retraining, see [Backtesting](#3.2). For machine learning training workflows, see [Model Training and Prediction](#6.2).

---

## Overview

Walkforward analysis divides historical time-series data into sequential windows, where each window contains a training split followed by an out-of-sample testing split. The strategy steps forward across these windows, retraining machine learning models on each training split before executing trading logic on the subsequent test split. This prevents overfitting by ensuring models never evaluate data seen during training.

### Key Characteristics

| Aspect | Description | Code Entity / Mechanism |
|--------|-------------|-------------------------|
| **Data Splitting** | Sequential time-based windows with configurable train/test ratios | `WalkforwardMixin.walkforward_split()` [src/pybroker/strategy.py:641-780]() |
| **Model Retraining** | Models are retrained independently within each window | `ModelsMixin.train_models()` [src/pybroker/strategy.py:1366-1388]() |
| **Lookahead Prevention** | Inserts configurable gaps between training and test sets | `lookahead` parameter in `walkforward_split()` [src/pybroker/strategy.py:641-780]() |
| **Portfolio Continuity** | Portfolio cash, equity, and positions persist across windows | Shared `Portfolio` instance in `Strategy._run_walkforward()` [src/pybroker/strategy.py:1329-1414]() |
| **Session Persistence** | Custom session state persists across windows per symbol | `ExecContext.session` [src/pybroker/strategy.py:1344-1354]() |

Sources: [src/pybroker/strategy.py:622-780](), [src/pybroker/strategy.py:1135-1414]()

---

## Walkforward Execution Flow

The following diagram maps the execution flow of walkforward analysis from user invocation through data splitting, training, and testing back to result aggregation.

```mermaid
graph TB
    Start["Strategy.walkforward()"] --> ValidateParams["Validate Parameters"]
    ValidateParams --> FetchData["Strategy._fetch_data()"]
    FetchData --> ComputeInds["IndicatorsMixin.compute_indicators()"]
    ComputeInds --> InitPortfolio["Initialize Portfolio"]
    
    InitPortfolio --> WindowLoop["For Each Window"]
    
    WindowLoop --> Split["WalkforwardMixin.walkforward_split()"]
    Split --> TrainData["Extract train_data"]
    TrainData --> TrainModels["ModelsMixin.train_models()"]
    
    TrainModels --> TestData["Extract test_data"]
    TestData --> Backtest["BacktestMixin.backtest_executions()"]
    Backtest --> NextWindow{"More Windows?"}
    
    NextWindow -->|Yes| WindowLoop
    NextWindow -->|No| Aggregate["Aggregate Results"]
    
    Aggregate --> Metrics["Compute EvalMetrics"]
    Metrics --> Bootstrap{"calc_bootstrap enabled?"}
    Bootstrap -->|Yes| BootstrapCalc["Calculate Bootstrap Intervals"]
    Bootstrap -->|No| Return["Return TestResult"]
    BootstrapCalc --> Return
```
**Diagram: Walkforward Analysis Execution Flow**

Sources: [src/pybroker/strategy.py:1135-1308](), [src/pybroker/strategy.py:1329-1414]()

---

## The WalkforwardWindow Data Structure

The `WalkforwardWindow` named tuple represents a single time window's index mapping:

```python
class WalkforwardWindow(NamedTuple):
    train_data: NDArray[np.int_]  # Array of DataFrame row indices for training
    test_data: NDArray[np.int_]   # Array of DataFrame row indices for testing
```

Sources: [src/pybroker/strategy.py:622-634]()

---

## Data Splitting with walkforward_split

The `walkforward_split()` method [src/pybroker/strategy.py:641-780]() partitions a pandas DataFrame into sequential walkforward time windows.

### Method Signature

```python
def walkforward_split(
    self,
    df: pd.DataFrame,
    windows: int,
    lookahead: int,
    train_size: float = 0.9,
    shuffle: bool = False,
) -> Iterator[WalkforwardWindow]
```

### Window Splitting Algorithm

```mermaid
graph TB
    Input["Input DataFrame df"] --> GetDates["get_unique_sorted_dates()"]
    GetDates --> CalcLength["Calculate Window Length"]
    
    CalcLength --> CheckSpecial{"train_size == 0 or 1?"}
    CheckSpecial -->|Yes| SimpleCase["Simple Split"]
    CheckSpecial -->|No| CheckSingle{"windows == 1?"}
    
    CheckSingle -->|Yes| SingleWindow["Single Window Split"]
    CheckSingle -->|No| MultiWindow["Multi-Window Split"]
    
    SimpleCase --> GenerateIndices["Generate DataFrame Indices"]
    SingleWindow --> GenerateIndices
    MultiWindow --> GenerateIndices
    
    GenerateIndices --> Shuffle{"shuffle == True?"}
    Shuffle -->|Yes| ShuffleData["np.random.shuffle() on train indices"]
    Shuffle -->|No| Yield["Yield WalkforwardWindow"]
    ShuffleData --> Yield
    
    Yield --> More{"More windows?"}
    More -->|Yes| GenerateIndices
    More -->|No| Done["Return Iterator"]
```
**Diagram: Walkforward Window Splitting Algorithm**

Sources: [src/pybroker/strategy.py:641-780]()

---

## Lookahead Protection and Window Calculation

The `lookahead` parameter prevents data leakage by inserting a bar buffer between the training set and the out-of-sample testing set. If a model forecasts returns $N$ bars ahead, setting `lookahead=N` ensures that the final training samples do not overlap with or bleed into the test targets.

- **Single Window ($windows=1$):** Divides the timeline into a single training block, a `lookahead` gap, and a test block.
- **Multiple Windows ($windows>1$):** Partitions data into rolling or expanding windows evaluated in reverse chronological order or standard sequence depending on window configuration.

Sources: [src/pybroker/strategy.py:712-780]()

---

## Executing Walkforward Analysis

`Strategy.walkforward()` [src/pybroker/strategy.py:1135-1308]() serves as the primary entry point for executing strategies with walkforward validation.

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `windows` | `int` | (required) | Number of walkforward windows |
| `lookahead` | `int` | `1` | Gap bars between training and test sets |
| `train_size` | `float` | `0.5` | Fraction of window data allocated to training |
| `shuffle` | `bool` | `False` | Randomize training row indices |
| `calc_bootstrap` | `bool` | `False` | Compute confidence intervals via bootstrapping |
| `warmup` | `int` | `None` | Number of bars skipped prior to strategy execution |

Sources: [src/pybroker/strategy.py:1135-1214]()

---

## Internal Orchestration: _run_walkforward

The internal method `Strategy._run_walkforward()` [src/pybroker/strategy.py:1329-1414]() coordinates sessions, model training, and backtest execution across windows.

1. **Session Initialization:** Allocates dictionary caches for symbol-specific session state.
2. **Window Iteration:** Generates splits using `walkforward_split()`.
3. **Model Training:** Calls `ModelsMixin.train_models()` [src/pybroker/strategy.py:1366-1388]() using row subsets defined by `train_data`.
4. **Test Execution:** Invokes `BacktestMixin.backtest_executions()` [src/pybroker/strategy.py:1391-1408]() on `test_data`.
5. **State Carryover:** Retains open positions, cash levels, and accumulated trade histories across window transitions via the shared `Portfolio` object.

Sources: [src/pybroker/strategy.py:1329-1414]()

---

## Train-Only Mode and Validation

When strategy execution hooks (`before_exec_fn`, `after_exec_fn`, and execution lambdas) are absent, walkforward runs in **train-only mode** [src/pybroker/strategy.py:1265-1269]():
- Models train across all designated windows.
- No backtest engine runs; portfolio accounting is bypassed.
- Returns serialized model artifacts or signal outputs.

Parameter and date-range validation checks ensure that user-supplied start and end bounds fit within the underlying `DataSource` timeframe [src/pybroker/strategy.py:1216-1242]().

Sources: [src/pybroker/strategy.py:1216-1269](), [src/pybroker/strategy.py:1501-1514]()

---

## Practical Considerations

- **Shuffle Usage:** Enable `shuffle=True` only for non-temporal models (such as tree-based regressors) where sequence order within training windows is unimportant. Disable `shuffle` for sequential models (such as recurrent neural networks).
- **Comparison to Single Backtest:** `backtest()` is implemented internally as a special case of walkforward analysis where `windows=1`.

Sources: [src/pybroker/strategy.py:709-737](), [src/pybroker/strategy.py:1117-1133]()

---

# Page: Execution Lifecycle

# Execution Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



## Purpose and Scope

This page documents the per-bar execution flow that occurs during backtesting. It explains the sequence of operations that PyBroker performs for each bar of data, from warmup period handling through stop checking, strategy execution, position sizing, pending/persistent limit orders, order placement, and state capture.

For information about overall strategy configuration and setup, see [Creating Strategies](#3.1). For details on backtesting and walkforward analysis configuration, see [Backtesting](#3.2) and [Walkforward Analysis](#3.3).

Sources: [src/pybroker/strategy.py:243-392]()

## Overview

The execution lifecycle is the innermost loop of the backtesting process. For each date in the test period, PyBroker iterates through a well-defined sequence of operations implemented within the `BacktestMixin.backtest_executions` method in `src/pybroker/strategy.py`.

**Key Characteristics:**
- Processes bars chronologically to prevent lookahead bias.
- Supports configurable warmup periods via `StrategyConfig` to allow indicators to stabilize.
- Checks and triggers stop orders using `Portfolio.check_stops()` before strategy execution.
- Manages pending and persistent limit orders through `PendingOrderScope`.
- Provides hooks (`before_exec_fn`, `after_exec_fn`, `pos_size_handler`) for custom logic.
- Schedules orders with configurable delays (`buy_delay`, `sell_delay`) to simulate realistic execution timing.

Sources: [src/pybroker/strategy.py:243-392](), [src/pybroker/context.py:415-517]()

## Execution Loop Structure

The following diagram bridges natural language concepts to code entities within `src/pybroker/strategy.py` and `src/pybroker/portfolio.py` for the per-bar loop:

Title: Per-Bar Execution Flow and Code Entities

```mermaid
flowchart TD
    Start["Start Bar Loop<br/>(BacktestMixin.backtest_executions)"] --> UpdateCtx["Update Contexts<br/>(set_exec_ctx_data)"]
    UpdateCtx --> CheckWarmup{"Warmup<br/>Period<br/>Complete?"}
    
    CheckWarmup -->|No| SkipBar["Skip Bar / Increment Index"]
    CheckWarmup -->|Yes| SortOrders["Sort Scheduled Orders<br/>(_sort_by_buy_score)"]
    
    SortOrders --> PosSize{"Position Sizing<br/>Configured?"}
    PosSize -->|Yes| RunPosSize["Run pos_size_handler<br/>(PosSizeContext)"]
    PosSize -->|No| CheckStops
    RunPosSize --> CheckStops
    
    CheckStops["Check Stops<br/>(Portfolio.check_stops)"] --> PlaceScheduled["Place Scheduled Orders<br/>(_place_buy_orders / _place_sell_orders)"]
    
    PlaceScheduled --> CaptureBar["Capture Bar State<br/>(Portfolio.capture_bar)"]
    
    CaptureBar --> RunHooks["Execute Hooks & Strategy<br/>(before_exec_fn, exec_fn, after_exec_fn)"]
    
    RunHooks --> ProcessResults["Process Results & Slippage<br/>(ExecContext.to_result, SlippageModel.apply_slippage)"]
    
    ProcessResults --> ScheduleNew["Schedule New Orders<br/>(_schedule_order)"]
    
    ScheduleNew --> IncrBars["Increment Portfolio Bars<br/>(Portfolio.incr_bars)"]
    IncrBars --> NextBar{"More Bars?"}
    
    NextBar -->|Yes| Start
    NextBar -->|No| End["End Execution Loop"]
    
    SkipBar --> NextBar
```

Sources: [src/pybroker/strategy.py:243-392](), [src/pybroker/portfolio.py:520-571]()

## Per-Bar Execution Phases

The execution lifecycle consists of several distinct phases executed in a strict sequence:

| Phase | Code Entity / Function | Description |
|-------|------------------------|-------------|
| **Context Update** | `set_exec_ctx_data()` [src/pybroker/context.py:1397-1426]() | Update `ExecContext` instances with current date data, skip warmup bars, mark exit contexts. |
| **Order Sorting** | `_sort_by_buy_score()` [src/pybroker/strategy.py:188-198]() | Sort scheduled orders by score when position limits are configured. |
| **Position Sizing** | `pos_size_handler` [src/pybroker/context.py:415-517]() | Run optional custom position sizer to adjust share quantities across signals. |
| **Stop Checking** | `Portfolio.check_stops()` [src/pybroker/portfolio.py:626-738]() | Evaluate and trigger active stop orders before strategy execution. |
| **Order Placement** | `_place_buy_orders()` / `_place_sell_orders()` [src/pybroker/strategy.py:507-609]() | Place buy, sell, and cover orders scheduled for this date. |
| **Bar Capture** | `Portfolio.capture_bar()` [src/pybroker/portfolio.py:546-571]() | Record portfolio and position state snapshots. |
| **Strategy Hooks** | `before_exec_fn`, `exec_fn`, `after_exec_fn` [src/pybroker/strategy.py:318-328]() | Execute pre-hook, symbol strategy functions, and post-hook. |
| **Result Processing** | `ExecContext.to_result()` [src/pybroker/context.py:1283-1385]() | Convert contexts to results, apply slippage, schedule new orders. |
| **Bar Increment** | `Portfolio.incr_bars()` [src/pybroker/portfolio.py:510-519]() | Increment internal bar counter for holding-time tracking. |

Sources: [src/pybroker/strategy.py:243-392](), [src/pybroker/context.py:415-517](), [src/pybroker/portfolio.py:510-571]()

## Context Update and Warmup

At the start of each bar, PyBroker updates the execution context for each symbol and validates whether the warmup period has elapsed.

**Warmup Period:**
The `warmup` parameter [src/pybroker/strategy.py:249-250]() specifies the number of bars required before strategy execution begins. During warmup:
- `sym_end_index` increments for each symbol.
- Strategy functions are skipped.
- No orders are placed.
- Indicators and models continue to compute historical values.

Sources: [src/pybroker/strategy.py:243-258](), [src/pybroker/context.py:1397-1426]()

## Stop Order Processing

Stop orders are checked at the beginning of each bar via `Portfolio.check_stops()` [src/pybroker/portfolio.py:626-738]() prior to executing strategy functions.

**Stop Types:** [src/pybroker/common.py:56-62]()
- `BAR`: Exits after a fixed number of bars (`hold_bars`).
- `LOSS`: Exits when loss exceeds threshold (`stop_loss`, `stop_loss_pct`).
- `PROFIT`: Exits when profit exceeds threshold (`stop_profit`, `stop_profit_pct`).
- `TRAILING`: Trailing stop loss moving dynamically with price (`stop_trailing`, `stop_trailing_pct`).

Sources: [src/pybroker/strategy.py:289](), [src/pybroker/portfolio.py:626-738]()

## Pending and Persistent Limit Orders

PyBroker handles limit orders with persistence and timeout constraints through `PendingOrder` [src/pybroker/scope.py:76]() and `PendingOrderScope` [src/pybroker/scope.py:77]().

Title: Pending and Persistent Limit Order Lifecycle

```mermaid
flowchart TD
    GenSignal["Strategy Generates Limit Order<br/>(buy_limit_price, buy_timeout_bars)"] --> Schedule["Schedule Order<br/>(_schedule_order)"]
    Schedule --> AddPending["Add to PendingOrderScope<br/>(PendingOrder)"]
    AddPending --> ReachDate["Execution Date Reached<br/>(_place_buy_orders)"]
    
    ReachDate --> CheckExists{"PendingOrder<br/>Exists in Scope?"}
    CheckExists -->|No| Discard["Discard Order"]
    CheckExists -->|Yes| CheckLimit{"Limit Price Met<br/>by Market Price?"}
    
    CheckLimit -->|Yes| FillOrder["Fill Order & Remove from PendingScope"]
    CheckLimit -->|No| CheckTimeout{"Timeout Reached<br/>(timeout_bars)? / Persistent (-1)?"}
    
    CheckTimeout -->|Expired| RemovePending["Remove from PendingScope<br/>(Order Expired)"]
    CheckTimeout -->|Persistent / Retries Left| RetainPending["Retain in PendingOrderScope<br/>(Retry on Next Bar)"]
```

**Timeout Configuration:**
- `None`: Single attempt on execution date.
- `-1`: Indefinite persistence until filled or canceled.
- Positive integer: Number of retry bars before expiration.

Sources: [src/pybroker/strategy.py:212-214](), [src/pybroker/scope.py:76-78](), [src/pybroker/strategy.py:507-609]()

## Order Scheduling and Delays

Orders are scheduled using `_schedule_order()` [src/pybroker/strategy.py:463-505]() to account for execution delays (`config.buy_delay`, `config.sell_delay`) [src/pybroker/config.py:58-62](). Future execution dates are populated into `buy_sched`, `sell_sched`, and `cover_sched` mappings.

Sources: [src/pybroker/strategy.py:346-375](), [src/pybroker/strategy.py:463-505]()

## Order Placement

On each bar, PyBroker processes scheduled orders in a specific sequence to maintain market priority:
1. **Cover orders** (buy to close short positions) [src/pybroker/strategy.py:290-298]()
2. **Sell orders** (sell to open short or close long positions) [src/pybroker/strategy.py:299-307]()
3. **Buy orders** (buy to open long positions) [src/pybroker/strategy.py:308-316]()

Sources: [src/pybroker/strategy.py:290-316](), [src/pybroker/strategy.py:507-609]()

## Slippage Application

When a `SlippageModel` is configured, slippage is applied via `slippage_model.apply_slippage()` [src/pybroker/slippage.py:11-41]() after strategy hooks execute but before converting contexts into `ExecResult` objects.

Sources: [src/pybroker/strategy.py:330-335](), [src/pybroker/slippage.py:11-41]()

## Portfolio State Capture

At the end of each bar, `Portfolio.capture_bar()` [src/pybroker/portfolio.py:546-571]() records snapshots of portfolio metrics (`PortfolioBar`) and open positions (`PositionBar`) for performance evaluation and MAE/MFE tracking.

Sources: [src/pybroker/strategy.py:317](), [src/pybroker/portfolio.py:546-571]()

## Exit Date Handling

Symbols reaching dates specified in `exit_dates` are queued into `exit_ctxs` during context updates and forcibly closed via `portfolio.exit_position()` [src/pybroker/portfolio.py:473-508]() after scheduled order placement.

Sources: [src/pybroker/strategy.py:253-258](), [src/pybroker/strategy.py:376-384](), [src/pybroker/portfolio.py:473-508]()

## Summary: Complete Execution Order

The exact execution sequence per bar:

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1 | Clear active contexts dictionary | [src/pybroker/strategy.py:244]() |
| 2 | Advance `sym_end_index` and validate warmup | [src/pybroker/strategy.py:245-250]() |
| 3 | Set execution context data (`set_exec_ctx_data`) | [src/pybroker/context.py:1397-1426]() |
| 4 | Sort orders by score and apply position sizing | [src/pybroker/strategy.py:264-288]() |
| 5 | Check and trigger stop orders (`Portfolio.check_stops`) | [src/pybroker/portfolio.py:626-738]() |
| 6 | Place scheduled cover, sell, and buy orders | [src/pybroker/strategy.py:290-316]() |
| 7 | Capture bar snapshot (`Portfolio.capture_bar`) | [src/pybroker/portfolio.py:546-571]() |
| 8 | Execute `before_exec_fn`, strategy functions, `after_exec_fn` | [src/pybroker/strategy.py:318-328]() |
| 9 | Apply slippage model and collect `ExecResult` queues | [src/pybroker/strategy.py:330-375]() |
| 10 | Force exit positions reaching `exit_dates` | [src/pybroker/strategy.py:376-384]() |
| 11 | Increment bar counter (`Portfolio.incr_bars`) | [src/pybroker/portfolio.py:510-519]() |

Sources: [src/pybroker/strategy.py:243-392]()

---

# Page: Rotational Trading and Rebalancing

# Rotational Trading and Rebalancing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/notebooks/10. Rotational Trading.ipynb](docs/source/notebooks/10. Rotational Trading.ipynb)
- [docs/source/notebooks/4. Ranking Long and Short Signals.ipynb](docs/source/notebooks/4. Ranking Long and Short Signals.ipynb)
- [docs/source/notebooks/FAQs.ipynb](docs/source/notebooks/FAQs.ipynb)
- [skills/pybroker-optimize/SKILL.md](skills/pybroker-optimize/SKILL.md)
- [skills/pybroker-rotational-trading/SKILL.md](skills/pybroker-rotational-trading/SKILL.md)
- [skills/pybroker-rotational-trading/assets/rotation_template.py](skills/pybroker-rotational-trading/assets/rotation_template.py)
- [skills/pybroker-rotational-trading/references/rotational-patterns.md](skills/pybroker-rotational-trading/references/rotational-patterns.md)
- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



## Purpose and Scope

This page documents the rotational trading, signal ranking, and portfolio rebalancing architecture in PyBroker. It covers the data structures and algorithms underlying `RotationContext`, score-based long and short ranking (`_rank_by_score`), worst-rank-held hysteresis (`worst_rank_held`), and the execution lifecycle differences between ranked-cap mode and full rotation mode `[skills/pybroker-rotational-trading/references/rotational-patterns.md:30-49]()`.

---

## 1. Rotational Architecture and Core Classes

Rotational trading in PyBroker enables strategies to maintain exposure to top-performing assets by periodically scoring symbols, ranking them across the entire portfolio, and reallocating capital into freed slots. The rotational framework is built around `RotationContext`, which is passed to custom sizer functions to inspect global rankings and portfolio state `[skills/pybroker-rotational-trading/references/rotational-patterns.md:24-28]()`.

The rotation workflow coordinates several internal mixins and context classes during each backtest bar execution.

```mermaid
graph TD
    subcode["Code Entity Space"]
        S["Strategy (src/pybroker/strategy.py)"] --> BM["BacktestMixin (src/pybroker/strategy.py)"]
        BM --> EF["Execution Functions (ExecContext)"]
        EF --> SC["ctx.long_score / ctx.short_score"]
        SC --> RS["_rank_by_score (src/pybroker/strategy.py)"]
        RS --> RC["RotationContext (src/pybroker/context.py)"]
        RC --> SZ["Rotation Sizer / Target Shares"]
        SZ --> PT["Portfolio (src/pybroker/portfolio.py)"]
    end

    subnl["Natural Language Space"]
        NL1["Define strategy execution and scoring"] --> NL2["Rank symbols portfolio-wide"]
        NL2 --> NL3["Apply worst-rank-held band"]
        NL3 --> NL4["Rebalance capital into top assets"]
    end
```
*Diagram 1: Bridging Natural Language rotational trading concepts to PyBroker code entities.*

Sources: `[src/pybroker/strategy.py:1-240]`, `[skills/pybroker-rotational-trading/references/rotational-patterns.md:1-50]()`

---

## 2. Long and Short Score Ranking Mechanics

Symbol scoring and ranking occur after all execution functions have populated score attributes on `ExecContext` (`ctx.long_score` and `ctx.short_score`) `[src/pybroker/context.py:73-90]()`. 

PyBroker evaluates ranking through dedicated helper functions in `src/pybroker/strategy.py`:
- `_is_rankable(score)`: Validates that a score is neither `None`, `NaN`, nor masked via Pandas `pd.isna` `[src/pybroker/strategy.py:216-223]`.
- `_UNRANKABLE_SORT_SCORE`: Defined as `-math.inf` to ensure non-transitive sorting errors are avoided during Timsort execution when encountering invalid scores `[src/pybroker/strategy.py:185-198]`.
- `_rank_by_score(scores)`: Sorts symbol score pairs in descending order (`-item[1]`, with `item[0]` symbol name acting as a deterministic tie-breaker) and returns 1-based integer ranks `[src/pybroker/strategy.py:226-230]`.

```mermaid
graph TD
    A["Raw Scores Map"] --> B["_is_rankable Check"]
    B -->|Valid Score| C["Sort Descending by Score"]
    B -->|None or NaN| D["Assign _UNRANKABLE_SORT_SCORE (-inf)"]
    C --> E["Symbol Name Tie-breaker"]
    D --> E
    E --> F["1-Based Rank Map (_rank_by_score)"]
```
*Diagram 2: Score validation and ranking pipeline.*

Sources: `[src/pybroker/strategy.py:185-236]`, `[src/pybroker/context.py:73-90]()`

---

## 3. Worst-Rank-Held Rotation and Hysteresis

When rotation is enabled via `Strategy.enable_rotation(worst_rank_held=...)`, PyBroker applies a hold-band (hysteresis) mechanism `[skills/pybroker-rotational-trading/references/rotational-patterns.md:86-116]()`. The gap between the position cap (e.g., `max_long_positions = 2`) and `worst_rank_held` (e.g., `5`) prevents excessive turnover caused by minor ranking fluctuations.

```python
strategy.set_max_long_positions(2)
strategy.enable_rotation(worst_rank_held=5)
```
`[skills/pybroker-rotational-trading/references/rotational-patterns.md:106-110]()`

### Per-Bar Rotation Algorithm
1. **Ranking**: Compute 1-based ranks for all symbols with rankable `long_score` and `short_score` values across the portfolio `[skills/pybroker-rotational-trading/references/rotational-patterns.md:91-92]()`.
2. **Liquidation**: Liquidate any currently held position whose rank is missing (unrankable) or worse than `worst_rank_held` (`k`) `[skills/pybroker-rotational-trading/references/rotational-patterns.md:93-95]()`.
3. **Filling**: Fill available position slots using the highest-ranked candidates that are not already held or pending `[skills/pybroker-rotational-trading/references/rotational-patterns.md:96-98]()`.
4. **Sizing**: Allocate capital using equal weighting (`1 / (long slots + short slots)`) or invoke a custom `sizer` callable taking a `RotationContext` `[skills/pybroker-rotational-trading/references/rotational-patterns.md:99-103]()`.

Sources: `[skills/pybroker-rotational-trading/references/rotational-patterns.md:86-116]()`

---

## 4. Execution Function Interaction and Overridden Orders

Rotational trading operates in an exclusive mode where orders generated explicitly via `ctx.buy_shares` or `ctx.sell_shares` inside an `add_execution` function are discarded. Instead, rotation governs order generation entirely based on ranking scores `[skills/pybroker-rotational-trading/references/rotational-patterns.md:41-44]()`.

However, execution functions remain responsible for setting:
- **Stops**: Stop loss, stop profit, trailing stops (`ctx.stop_loss_pct`, etc.), and `hold_bars` are preserved and attached to the orders placed by the rotation engine `[skills/pybroker-rotational-trading/references/rotational-patterns.md:132-136]()`.
- **Fill Prices**: Custom execution fill prices (`ctx.buy_fill_price`, `ctx.sell_fill_price`) pass through to rotation orders; otherwise, they default to `PriceType.MIDDLE` `[skills/pybroker-rotational-trading/references/rotational-patterns.md:136-138, 153-160]()`.

Sources: `[skills/pybroker-rotational-trading/references/rotational-patterns.md:126-152]()`

---

# Page: Dynamic Symbol Selection

# Dynamic Symbol Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/pybroker-model-trainer/references/wiki-16-time-series-models.md](skills/pybroker-model-trainer/references/wiki-16-time-series-models.md)
- [skills/pybroker-model-trainer/references/wiki-17-multi-symbol-models.md](skills/pybroker-model-trainer/references/wiki-17-multi-symbol-models.md)
- [skills/pybroker-multi-interval/references/wiki-15-multiple-time-intervals.md](skills/pybroker-multi-interval/references/wiki-15-multiple-time-intervals.md)
- [skills/pybroker-rotational-trading/references/wiki-18-dynamic-symbol-selection.md](skills/pybroker-rotational-trading/references/wiki-18-dynamic-symbol-selection.md)
- [src/pybroker/common.py](src/pybroker/common.py)
- [tests/test_common.py](tests/test_common.py)

</details>



## Purpose and Scope
This page details the dynamic symbol selection mechanism in PyBroker v2, implemented via `SymbolSelector` callables [src/pybroker/common.py:35-36](). Dynamic symbol selection enables strategies to target varying asset universes per walkforward window based on metrics such as liquidity, momentum, or value, rather than trading a fixed, predetermined list of ticker symbols [skills/pybroker-rotational-trading/references/wiki-18-dynamic-symbol-selection.md:7-11]().

---

## 1. The `SymbolSelector` Type Signature
PyBroker defines `SymbolSelector` as a type alias representing any callable that accepts a training `pandas.DataFrame` and returns a non-empty sequence of unique ticker symbols [src/pybroker/common.py:35-43]().

```python
SymbolSelector = Callable[[pd.DataFrame], Sequence[str]]
```

The selector function can return any sequence of strings, including a `list`, `tuple`, `pandas.Index`, or `numpy.ndarray`, enabling clean idioms like `ranked.nlargest(10).index` [src/pybroker/common.py:41-43]().

Sources: `src/pybroker/common.py:35-43`

---

## 2. Per-Window Execution and Lookahead Protection
When a strategy is executed via `Strategy.walkforward`, PyBroker passes the window's **training** `pandas.DataFrame`—never the test data—to the `SymbolSelector` [src/pybroker/common.py:38-40](). 

Key operational rules include:
* **Training Window Requirement**: A training window is mandatory (`train_size > 0`). Calling `backtest()` or configuring `train_size=0` with a `SymbolSelector` raises a `ValueError` to prevent lookahead bias from selecting on test data [src/pybroker/common.py:45-48]().
* **DataFrame Source**: The candidate universe must originate from a `pandas.DataFrame` data source; a raw `DataSource` object cannot be queried directly because target symbols are unknown prior to window splitting [src/pybroker/common.py:48-51]().
* **Shuffle Consideration**: Setting `shuffle=True` randomizes row order in the training frame, which will disrupt selectors sensitive to chronological bar ordering [src/pybroker/common.py:51-53]().

Sources: `src/pybroker/common.py:35-59`

---

## 3. Position Resolution on Symbol Rotation
When a walkforward window transitions and a previously held symbol is dropped by the `SymbolSelector`, PyBroker manages position termination automatically:
* **Test Window Transition**: Positions for dropped symbols are closed at the first bar of the new test window using the configured `StrategyConfig.exit_sell_fill_price` and `StrategyConfig.exit_cover_fill_price` [src/pybroker/common.py:53-57]().
* **Exhausted Data**: If a symbol has no remaining bars whatsoever, its position is closed at its final available bar instead [src/pybroker/common.py:57-58]().

Sources: `src/pybroker/common.py:35-59`

---

## 4. Architecture and Code Mapping
The following diagram maps the conceptual components of dynamic symbol selection to their concrete code entities within PyBroker.

```mermaid
graph TD
    A["Strategy Initialization"] -->| "Strategy(df, ...)" | B[Strategy]
    B -->| "add_execution(exec_fn, symbol_selector, ...)" | C["Execution Registration"]
    C -->| "walkforward(windows, train_size)" | D["Window Splitter"]
    D -->| "Training DataFrame" | E["SymbolSelector Callable"]
    E -->| "Selected Sequence[str]" | F["Test Window Execution"]
    F -->| "Context & Position Management" | G["ExecContext / Portfolio"]

    subcode1["src/pybroker/strategy.py"]
    subcode2["src/pybroker/common.py"]
    subcode3["src/pybroker/context.py"]
```
*Figure: Architecture mapping from natural language dynamic selection concepts to codebase classes and functions.*

Sources: `src/pybroker/common.py:35-59`, `skills/pybroker-rotational-trading/references/wiki-18-dynamic-symbol-selection.md:54-108`

---

# Page: Data Sources

# Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/cache.py](src/pybroker/cache.py)
- [src/pybroker/data.py](src/pybroker/data.py)
- [src/pybroker/ext/__init__.py](src/pybroker/ext/__init__.py)
- [src/pybroker/ext/data.py](src/pybroker/ext/data.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_data.py](tests/test_data.py)

</details>



The data source system provides a unified interface for fetching market data from external providers, standardizing schemas into OHLCV structures, and integrating with persistent caching layers.

## Overview and Architecture

Data sources act as the entry point for market data in PyBroker, bridging external financial APIs with the strategy execution engine. The core abstraction is defined by the `DataSource` class [src/pybroker/data.py:163-168](), which handles validation, querying, and caching integration via `DataSourceCacheMixin` [src/pybroker/data.py:36-39]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS_Source["External Provider API"]
        NS_Base["Base Data Class"]
        NS_Cache["Caching Layer"]
    end
    
    subgraph "CodeEntitySpace"
        CE_Fetch["DataSource._fetch_data() src/pybroker/data.py:163-168"]
        CE_Mixin["DataSourceCacheMixin src/pybroker/data.py:36-39"]
        CE_Key["DataSourceCacheKey src/pybroker/cache.py:178-207"]
    end
    
    NS_Source --> CE_Fetch
    NS_Base --> CE_Mixin
    NS_Cache --> CE_Key
```
Sources: [src/pybroker/data.py:36-168](), [src/pybroker/cache.py:178-207]()

---

## Built-in Data Sources

PyBroker includes built-in and extension data sources supporting multiple providers such as Alpaca, Yahoo Finance, and AKShare. These providers handle format conversion, timezone handling, and API rate limits to deliver standard DataFrames.

For detailed documentation, usage examples, and configuration options, see [Built-in Data Sources](#4.1).

Sources: [src/pybroker/data.py:1-660](), [src/pybroker/ext/data.py:1-236]()

---

## Custom Data Sources

Users can implement custom data sources by inheriting from the `DataSource` abstract base class [src/pybroker/data.py:163-168]() and overriding the `_fetch_data` method to return standardized pandas DataFrames containing required columns like `date`, `symbol`, `open`, `high`, `low`, `close`, and `volume`.

For a complete step-by-step guide on building custom providers and integrating DataFrames, see [Custom Data Sources](#4.2).

Sources: [src/pybroker/data.py:163-186]()

---

## Data Caching

To prevent redundant network requests and accelerate walkforward backtesting, PyBroker features a multi-tiered caching system combining an in-memory LRU cache (`_L1Cache`) [src/pybroker/cache.py:35-46]() with persistent disk storage (`diskcache`) [src/pybroker/cache.py:16]() keyed by `DataSourceCacheKey` [src/pybroker/cache.py:178-189]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_L1["In-Process LRU Cache"]
        NL_Disk["Disk Storage Cache"]
        NL_Key["Cache Key Structure"]
    end
    
    subgraph "CodeEntitySpace"
        CE_L1["_L1Cache src/pybroker/cache.py:35-46"]
        CE_Disk["diskcache.Cache src/pybroker/cache.py:16"]
        CE_Key["DataSourceCacheKey src/pybroker/cache.py:178-189"]
    end
    
    NL_L1 --> CE_L1
    NL_Disk --> CE_Disk
    NL_Key --> CE_Key
```
Sources: [src/pybroker/cache.py:16-189]()

For comprehensive details on enabling, disabling, and invalidating caches, see [Data Caching](#4.3).

Sources: [src/pybroker/cache.py:1-473]()

---

# Page: Built-in Data Sources

# Built-in Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/cache.py](src/pybroker/cache.py)
- [src/pybroker/data.py](src/pybroker/data.py)
- [src/pybroker/ext/__init__.py](src/pybroker/ext/__init__.py)
- [src/pybroker/ext/data.py](src/pybroker/ext/data.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_data.py](tests/test_data.py)

</details>



This page documents the built-in and extension data sources provided by PyBroker for querying historical market data from external providers. These classes implement a standardized interface for fetching, formatting, and caching price data for algorithmic trading strategies.

For custom data source creation, refer to [Custom Data Sources](#4.2). For details regarding caching mechanisms, see [Data Caching](#4.3).

## Overview and Core Architecture

PyBroker provides multiple data source implementations inheriting from the abstract base class `DataSource` [src/pybroker/data.py:163-181](). They incorporate caching behavior via `DataSourceCacheMixin` [src/pybroker/data.py:36-162]() to avoid redundant network calls.

### Diagram: Data Source Class Hierarchy

```mermaid
classDiagram
    class DataSource {
        +query(symbols, start_date, end_date, timeframe, adjust)
        +_fetch_data(symbols, start_date, end_date, timeframe, adjust)
    }
    class DataSourceCacheMixin {
        +get_cached(symbols, timeframe, start_date, end_date, adjust)
        +set_cached(timeframe, start_date, end_date, adjust, data)
    }
    class YFinance {
        +_fetch_data(symbols, start_date, end_date, timeframe, adjust)
    }
    class Alpaca {
        +_fetch_data(symbols, start_date, end_date, timeframe, adjust)
    }
    class AlpacaCrypto {
        +_fetch_data(symbols, start_date, end_date, timeframe, adjust)
    }
    class AKShare {
        +_fetch_data(symbols, start_date, end_date, timeframe, adjust)
    }
    class YQuery {
        +_fetch_data(symbols, start_date, end_date, timeframe, adjust)
    }

    DataSourceCacheMixin <|-- DataSource
    DataSource <|-- YFinance
    DataSource <|-- Alpaca
    DataSource <|-- AlpacaCrypto
    DataSource <|-- AKShare
    DataSource <|-- YQuery
```

Sources: [src/pybroker/data.py:36-181](), [src/pybroker/ext/data.py:86-200]()

---

## Built-in Data Providers

### YFinance

The `YFinance` class queries Yahoo Finance via the `yfinance` package [src/pybroker/data.py:19-19](). It primarily supports daily timeframes (`1d`).

| Feature | Code Attribute / Details |
|---------|-------------------------|
| **Class Name** | `pybroker.data.YFinance` [src/pybroker/data.py]() |
| **Supported Timeframes** | Daily (`1d`) |
| **Adjustment Options** | `auto_adjust` flag for closing prices |

```python
from pybroker.data import YFinance

yf = YFinance(auto_adjust=False)
df = yf.query(['AAPL', 'MSFT'], '2023-01-01', '2023-12-31')
```

Sources: [src/pybroker/data.py:1-19]()

### Alpaca and AlpacaCrypto

`Alpaca` and `AlpacaCrypto` query historical US stock and cryptocurrency data using Alpaca's official Python SDK clients (`StockHistoricalDataClient` and `CryptoHistoricalDataClient`) [src/pybroker/data.py:15-23]().

| Class Name | Target Asset | Supported Timeframes | Custom Columns |
|------------|-------------|----------------------|----------------|
| `Alpaca` | US Equities | Minutes, Hours, Days, Weeks | `vwap` |
| `AlpacaCrypto` | Cryptocurrencies | Minutes, Hours, Days, Weeks | `trade_count`, `vwap` |

```python
from pybroker.data import Alpaca

alpaca = Alpaca(api_key="KEY", api_secret="SECRET")
df = alpaca.query(['SPY', 'QQQ'], '2023-01-01', '2023-01-10', timeframe='1h')
```

Sources: [src/pybroker/data.py:15-23](), [src/pybroker/data.py:294-460]()

---

## Extension Data Providers

### AKShare

`AKShare` queries Chinese stock market data via the `akshare` package [src/pybroker/ext/data.py:60-60](). It handles translation of Chinese column names to PyBroker canonical columns [src/pybroker/ext/data.py:29-41]() and provides automatic fallback to Tencent endpoints (`stock_zh_a_hist_tx`) on connection failures [src/pybroker/ext/data.py:75-84]().

| Feature | Details |
|---------|---------|
| **Class Name** | `pybroker.ext.data.AKShare` [src/pybroker/ext/data.py:86-86]() |
| **Supported Timeframes** | `""` / `"1day"` (daily), `"1week"` (weekly) [src/pybroker/ext/data.py:89-93]() |
| **Markets** | Chinese A-Shares |

Sources: [src/pybroker/ext/data.py:19-155]()

### YQuery

`YQuery` provides an alternative Yahoo Finance data source using the `yahooquery` library with asynchronous requests and HTTP proxy options [src/pybroker/ext/data.py:157-200]().

| Feature | Details |
|---------|---------|
| **Class Name** | `pybroker.ext.data.YQuery` [src/pybroker/ext/data.py:157-157]() |
| **Supported Timeframes** | `""` / `"1day"` (`1d`), `"1hour"` (`1h`), `"5day"` (`5d`), `"1week"` (`1wk`) [src/pybroker/ext/data.py:161-167]() |
| **Parameters** | `proxies: Optional[dict]` [src/pybroker/ext/data.py:169-172]() |

Sources: [src/pybroker/ext/data.py:157-200]()

---

## Data Flow and Caching Pipeline

When a strategy or user requests bars via `DataSource.query()`, the request passes through `DataSourceCacheMixin` [src/pybroker/data.py:36-111]() to check for locally cached disk items before hitting the network API.

### Diagram: Query Execution Flow

```mermaid
sequenceDiagram
    participant Strategy as "Strategy"
    participant DS as "DataSource"
    participant Mixin as "DataSourceCacheMixin"
    participant Cache as "StaticScope.data_source_cache"
    participant API as "External API Client"

    Strategy->>DS: query(symbols, start_date, end_date, timeframe, adjust)
    DS->>Mixin: get_cached(symbols, timeframe, start_date, end_date, adjust)
    Mixin->>Cache: get(DataSourceCacheKey)
    alt Cache Hit
        Cache-->>Mixin: DataFrame
        Mixin-->>DS: Cached DataFrame
    else Cache Miss / Partial Hit
        Cache-->>Mixin: None
        Mixin-->>DS: Uncached symbols
        DS->>API: _fetch_data(uncached_symbols, ...)
        API-->>DS: Raw pandas DataFrame
        DS->>Mixin: set_cached(timeframe, start_date, end_date, adjust, data)
        Mixin->>Cache: set(DataSourceCacheKey, DataFrame)
    end
    DS-->>Strategy: Standardized DataFrame
```

Sources: [src/pybroker/data.py:36-181](), [src/pybroker/cache.py:178-208]()

### Standardized DataFrame Schema

All data sources normalize fetched data into a DataFrame containing the following canonical columns:

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| `symbol` | `str` | Asset ticker symbol |
| `date` | `datetime` | Bar timestamp (timezone-aware or naive) |
| `open` | `float` | Opening price |
| `high` | `float` | Highest price during bar |
| `low` | `float` | Lowest price during bar |
| `close` | `float` | Closing price |
| `volume` | `int` / `float` | Traded volume |

Sources: [src/pybroker/common.py:25-32](), [src/pybroker/ext/data.py:19-27]()

---

# Page: Custom Data Sources

# Custom Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/cache.py](src/pybroker/cache.py)
- [src/pybroker/data.py](src/pybroker/data.py)
- [src/pybroker/ext/__init__.py](src/pybroker/ext/__init__.py)
- [src/pybroker/ext/data.py](src/pybroker/ext/data.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_data.py](tests/test_data.py)

</details>



This page explains how to create custom data source implementations by extending the `DataSource` base class [src/pybroker/data.py:163-168](). Custom data sources allow PyBroker to fetch market data from any external API or data provider and integrate seamlessly with the strategy execution engine.

For information about built-in data sources, see [Built-in Data Sources](#4.1). For details on the data caching subsystem, see [Data Caching](#4.3).

## Purpose and Scope

Custom data sources enable integration with proprietary or third-party data providers not included in PyBroker's built-in providers (`Alpaca`, `YFinance`, etc.). By implementing the `DataSource` abstract base class [src/pybroker/data.py:163-168](), you can:

- Fetch OHLCV bar data from any external REST API, database, or file format.
- Transform provider-specific structures into PyBroker's canonical DataFrame schema.
- Automatically inherit disk and memory caching via `DataSourceCacheMixin` [src/pybroker/data.py:36-39]().
- Use the custom data source transparently within `Strategy` [src/pybroker/data.py:163-168]().

Sources: [src/pybroker/data.py:36-39](), [src/pybroker/data.py:163-168]()

---

## DataSource Architecture

The data source subsystem uses a template method pattern where the base `DataSource` class manages caching, input validation, and logging, while subclasses implement only the data retrieval logic (`_fetch_data`) [src/pybroker/data.py:163-168]().

### Class Hierarchy and Code Entities

```mermaid
classDiagram
    direction TB
    class "DataSourceCacheMixin" as DataSourceCacheMixin {
        +get_cached(symbols, timeframe, start_date, end_date, adjust) tuple
        +set_cached(timeframe, start_date, end_date, adjust, data)
    }
    
    class "DataSource" as DataSource {
        <<abstract>>
        #_scope: StaticScope
        #_logger: Logger
        +query(symbols, start_date, end_date, timeframe, adjust) DataFrame
        #_fetch_data(symbols, start_date, end_date, timeframe, adjust)* DataFrame
        #_format_timeframe(timeframe) str
    }
    
    class "AKShare" as AKShare {
        #_fetch_data(...) DataFrame
    }
    
    class "YQuery" as YQuery {
        +proxies: dict
        #_fetch_data(...) DataFrame
    }
    
    class "CustomDataSource" as CustomDataSource {
        +__init__()
        #_fetch_data(symbols, start_date, end_date, timeframe, adjust) DataFrame
    }

    DataSourceCacheMixin <|-- DataSource : "mixes in"
    DataSource <|-- AKShare : "extends"
    DataSource <|-- YQuery : "extends"
    DataSource <|-- CustomDataSource : "extends"
```

*Figure: Association between natural language data source concepts and code entities (`DataSourceCacheMixin`, `DataSource`, `AKShare`, `YQuery`).*

Sources: [src/pybroker/data.py:36-161](), [src/pybroker/data.py:163-181](), [src/pybroker/ext/data.py:86-155](), [src/pybroker/ext/data.py:157-200]()

---

## Query Execution Flow

When a strategy or user code calls `DataSource.query()`, the execution flows through input validation, cache lookup, provider fetching, column verification, and caching storage [src/pybroker/data.py:174-248]().

```mermaid
flowchart TD
    subgraph "Execution Flow"
        UserCall["User Code / Strategy<br/>DataSource.query()"] --> Validate["Validate Inputs & Dates<br/>verify_date_range()"]
        Validate --> FormatTf["Format Timeframe<br/>DataSource._format_timeframe()"]
        FormatTf --> GetCache["DataSourceCacheMixin.get_cached()"]
        GetCache --> CheckHit{"Cache Hit?"}
        
        CheckHit -->|"Full Hit"| ReturnDF["Return pd.DataFrame"]
        CheckHit -->|"Miss / Partial"| Fetch["DataSource._fetch_data()<br/>Abstract Method"]
        
        Fetch --> VerifyCols["verify_data_source_columns()"]
        VerifyCols --> SetCache["DataSourceCacheMixin.set_cached()"]
        SetCache --> Merge["Merge Cached & Fresh Data"]
        Merge --> Sort["Sort by Date & Symbol"]
        Sort --> ReturnDF
    end
```

*Figure: Sequence of operations in `DataSource.query()` [src/pybroker/data.py:174-248]() incorporating `DataSourceCacheMixin` [src/pybroker/data.py:36-111]().*

Sources: [src/pybroker/data.py:36-111](), [src/pybroker/data.py:174-248]()

---

## Required DataFrame Schema

All `_fetch_data` implementations must return a `pandas.DataFrame` conforming to PyBroker's canonical column schema:

| Column | Type | Description |
|--------|------|-------------|
| `symbol` | `str` | Ticker symbol |
| `date` | `datetime64` | Timestamp (timezone-aware recommended) |
| `open` | `float` | Opening price |
| `high` | `float` | Highest price |
| `low` | `float` | Lowest price |
| `close` | `float` | Closing price |
| `volume` | `float` | Trading volume (optional/standard) |

The DataFrame is validated using `verify_data_source_columns` before being processed by the strategy context [src/pybroker/common.py:30-30]().

Sources: [src/pybroker/common.py:30-30](), [src/pybroker/ext/data.py:19-27]()

---

## Implementing a Custom DataSource

### Step 1: Subclass DataSource

Create a custom class inheriting from `DataSource` [src/pybroker/data.py:163-168]() and invoke `super().__init__()` to initialize `StaticScope` [src/pybroker/data.py:170-173]().

```python
from pybroker.data import DataSource
from typing import Optional, Any, Iterable, Union
from datetime import datetime
import pandas as pd

class MyCustomDataSource(DataSource):
    def __init__(self, api_endpoint: str):
        super().__init__()
        self.api_endpoint = api_endpoint
```

Sources: [src/pybroker/data.py:163-173]()

### Step 2: Implement _fetch_data

Implement the abstract method `_fetch_data` [src/pybroker/data.py:163-168]():

```python
    def _fetch_data(
        self,
        symbols: frozenset[str],
        start_date: datetime,
        end_date: datetime,
        timeframe: Optional[str],
        adjust: Optional[Any],
    ) -> pd.DataFrame:
        # Fetch raw data from external API
        # Transform and return pandas.DataFrame with canonical columns
        pass
```

Sources: [src/pybroker/data.py:163-168]()

---

## Registering Custom Columns

If your custom data source exposes additional fields (e.g., trade counts, sentiment scores, or custom metrics), register them via `StaticScope.register_custom_cols()` inside your initialization [src/pybroker/data.py:163-173]() so validation passes successfully:

```python
class EnrichedDataSource(DataSource):
    CUSTOM_COL: Final = "sentiment_score"

    def __init__(self):
        super().__init__()
        self._scope.register_custom_cols(self.CUSTOM_COL)
```

Sources: [src/pybroker/data.py:33-33](), [src/pybroker/data.py:163-173]()

---

## Caching Integration

By inheriting from `DataSource`, your custom source automatically gains access to `DataSourceCacheMixin` [src/pybroker/data.py:36-39](). When users enable caching via `enable_data_source_cache()`, `DataSource.query()` automatically checks `get_cached()` and persists new fetches via `set_cached()` [src/pybroker/data.py:41-161]().

Each cache entry is keyed using `DataSourceCacheKey` [src/pybroker/cache.py:178-189](), which incorporates symbol, timeframe seconds, start/end dates, adjustment parameters, and the fully qualified module/class name of the source to prevent cross-source data contamination [src/pybroker/data.py:87-94]().

Sources: [src/pybroker/cache.py:178-189](), [src/pybroker/data.py:36-161]()

---

## Error Handling and Edge Cases

- **Empty DataFrames:** If an external API returns no records, return an empty `pd.DataFrame` containing the canonical column names to prevent downstream type errors [src/pybroker/ext/data.py:150-151]().
- **Timeframe Validation:** Validate unsupported timeframes explicitly and raise `ValueError` rather than silently returning empty datasets [src/pybroker/ext/data.py:113-116]().

Sources: [src/pybroker/ext/data.py:113-116](), [src/pybroker/ext/data.py:150-151]()

---

## Testing Your Implementation

Unit tests for custom data sources should verify schema compliance, caching integration, and empty result handling using pytest fixtures [tests/test_data.py:1-29]().

```python
def test_custom_data_source_query(symbols):
    source = MyCustomDataSource("https://api.example.com")
    df = source.query(symbols, START_DATE, END_DATE, "1d")
    assert not df.empty
    assert "symbol" in df.columns
    assert "date" in df.columns
```

Sources: [tests/test_data.py:163-229]()

---

# Page: Data Caching

# Data Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/cache.py](src/pybroker/cache.py)
- [src/pybroker/data.py](src/pybroker/data.py)
- [src/pybroker/ext/__init__.py](src/pybroker/ext/__init__.py)
- [src/pybroker/ext/data.py](src/pybroker/ext/data.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_data.py](tests/test_data.py)

</details>



This page covers PyBroker's data caching system, which provides efficient storage and retrieval of external data, computed indicators, and trained machine learning models using `diskcache` backed by an in-process `_L1Cache` [src/pybroker/cache.py:35-46](). The caching system minimizes redundant network requests, repeated data processing, and expensive model training during backtesting and walkforward analysis.

For information about indicator caching, see [Indicators](#5). For model caching, see [Machine Learning Integration](#6).

## Overview of the Caching Architecture

PyBroker implements a multi-tier caching architecture centered around the `StaticScope` singleton pattern, which manages global cache state and coordinates operations across three distinct cache domains: data sources, indicators, and models [src/pybroker/cache.py:10-245](), [src/pybroker/scope.py](). 

To optimize performance during iterative workflows like walkforward analysis where the same indicator or model keys are re-read across windows, PyBroker introduces `_L1Cache`, an in-process LRU cache fronting the underlying `diskcache.Cache` instance [src/pybroker/cache.py:35-46]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        StaticScopeManager["Static Scope Manager"]
        L1MemoryCache["In-Process L1 Memory Cache"]
        DiskCacheStorage["Disk Cache Storage"]
    end

    subgraph "CodeEntitySpace"
        StaticScope["StaticScope<br/>[src/pybroker/scope.py]()"]
        L1Cache["_L1Cache<br/>[src/pybroker/cache.py:35-154]()"]
        DiskCache["diskcache.Cache<br/>[src/pybroker/cache.py:16]()"]
        DataSourceCacheKey["DataSourceCacheKey<br/>[src/pybroker/cache.py:178-207]()"]
        DataSourceCacheMixin["DataSourceCacheMixin<br/>[src/pybroker/data.py:36-161]()"]
    end

    StaticScopeManager --> StaticScope
    L1MemoryCache --> L1Cache
    DiskCacheStorage --> DiskCache
    
    StaticScope -->|manages| DiskCache
    L1Cache -->|fronts| DiskCache
    DataSourceCacheMixin -->|uses| DataSourceCacheKey
    DataSourceCacheKey -->|keys| DiskCache

    classDef default stroke:#000,fill:#fff;
```

**Sources:** [src/pybroker/cache.py:10-207](), [src/pybroker/data.py:36-161](), [src/pybroker/scope.py]()

## L1 In-Memory Cache (`_L1Cache`)

`_L1Cache` inherits from `diskcache.Cache` and maintains an in-process `OrderedDict` LRU buffer (`self._l1`) bounded by `l1_maxsize` (default 1024 entries) [src/pybroker/cache.py:35-56](). 

### Implementation Details

- **Read Path (`get`)**: Repeated `.get()` calls for the same cache key within a single Python process are served directly from memory, skipping disk I/O and unpickling overhead [src/pybroker/cache.py:38-41](). If an entry is missing in L1, it falls back to `super().get()` (disk retrieval), and upon a successful hit, populates the L1 cache while evicting the oldest entry if `l1_maxsize` is exceeded [src/pybroker/cache.py:82-99]().
- **Write Path (`set`)**: Writes are performed on the underlying disk cache first. Populating L1 before a successful disk write is avoided to prevent phantom in-process entries when persistence fails [src/pybroker/cache.py:101-114]().
- **Invalidation & Deletion**: Operations such as `delete()`, `pop()`, `__delitem__()`, and `clear()` synchronize by purging keys from both the in-process L1 dictionary and the disk storage [src/pybroker/cache.py:116-154]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CacheLookup["Cache Lookup Operation"]
        LRUEviction["LRU Eviction Policy"]
    end

    subgraph "CodeEntitySpace"
        GetMethod["_L1Cache.get()<br/>[src/pybroker/cache.py:82-99]()"]
        L1Get["_L1Cache._l1_get()<br/>[src/pybroker/cache.py:73-81]()"]
        DiskGet["diskcache.Cache.get()<br/>[src/pybroker/cache.py:88]()"]
        L1Put["_L1Cache._l1_put()<br/>[src/pybroker/cache.py:59-65]()"]
    end

    CacheLookup --> GetMethod
    GetMethod --> L1Get
    L1Get -->|"Found (True)"| ReturnValue["Return Value"]
    L1Get -->|"Miss (False)"| DiskGet
    DiskGet -->|"Found"| L1Put
    L1Put --> LRUEviction
    LRUEviction --> ReturnValue

    classDef default stroke:#000,fill:#fff;
```

**Sources:** [src/pybroker/cache.py:35-154]()

## Cache Key Structures

The caching system relies on immutable dataclasses to uniquely identify cached entries across data sources, indicators, and models.

### `DataSourceCacheKey`
Used by `DataSourceCacheMixin` to cache raw bar data for individual symbols [src/pybroker/data.py:36-161](), [src/pybroker/cache.py:178-207]().

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | `str` | The ticker symbol |
| `tf_seconds` | `int` | Timeframe resolution in seconds |
| `start_date` | `datetime` | Query start date (inclusive) |
| `end_date` | `datetime` | Query end date (inclusive) |
| `adjust` | `Optional[str]` | Adjustment type (e.g., `'all'`) |
| `source` | `str` | Fully qualified class name identifying the data source (`type(self).__module__ . type(self).__qualname__`), ensuring different data source implementations sharing a namespace do not cross-serve bars [src/pybroker/data.py:86-94]() |

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        KeyConstruction["Cache Key Construction"]
    end

    subgraph "CodeEntitySpace"
        DataSourceMixin["DataSourceCacheMixin.get_cached()<br/>[src/pybroker/data.py:41-111]()"]
        CacheKeyClass["DataSourceCacheKey<br/>[src/pybroker/cache.py:178-207]()"]
        ToSeconds["to_seconds()<br/>[src/pybroker/common.py:29]()"]
        ToDatetime["to_datetime()<br/>[src/pybroker/common.py:28]()"]
    end

    KeyConstruction --> DataSourceMixin
    DataSourceMixin --> ToSeconds
    DataSourceMixin --> ToDatetime
    DataSourceMixin --> CacheKeyClass

    classDef default stroke:#000,fill:#fff;
```

**Sources:** [src/pybroker/cache.py:178-207](), [src/pybroker/data.py:36-111]()

## Enabling, Disabling, and Clearing Caches

PyBroker provides top-level functions in `pybroker.cache` to control cache persistence and lifecycle states.

### Management Functions

- **`enable_data_source_cache(namespace, cache_dir=None)` / `enable_indicator_cache(...)` / `enable_model_cache(...)` / `enable_caches(...)`**: Initializes `_L1Cache` instances pointing to specific subdirectories under `.pybrokercache/` (or a custom path) and assigns them to `StaticScope` attributes (`data_source_cache`, `indicator_cache`, `model_cache`) [tests/test_cache.py:63-75]().
- **`disable_data_source_cache()` / `disable_indicator_cache()` / `disable_model_cache()` / `disable_caches()`**: Resets cache references in `StaticScope` to `None` and clears namespace strings [tests/test_cache.py:72-74]().
- **`clear_data_source_cache()` / `clear_indicator_cache()` / `clear_model_cache()` / `clear_caches()`**: Clears entries from enabled caches. If a cache is not enabled, calling clear raises a `ValueError` [tests/test_cache.py:90-119]().

**Sources:** [src/pybroker/cache.py](), [tests/test_cache.py:50-170]()

## Cache Lifecycle and Data Flow

When `DataSource.query()` is invoked, the framework executes a cache check via `DataSourceCacheMixin.get_cached()` before falling back to external API fetching (`_fetch_data()`) and storing results via `set_cached()` [src/pybroker/data.py:41-161]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        QueryWorkflow["DataSource Query Workflow"]
    end

    subgraph "CodeEntitySpace"
        Query["DataSource.query()<br/>[src/pybroker/data.py:174-181]()"]
        GetCached["DataSourceCacheMixin.get_cached()<br/>[src/pybroker/data.py:41-111]()"]
        FetchData["DataSource._fetch_data()<br/>[src/pybroker/data.py]"]
        SetCached["DataSourceCacheMixin.set_cached()<br/>[src/pybroker/data.py:113-161]()"]
    end

    QueryWorkflow --> Query
    Query --> GetCached
    GetCached -->|"Cache Miss"| FetchData
    FetchData --> SetCached
    SetCached -->|"Store Results"| DiskCacheStorage["_L1Cache / diskcache"]

    classDef default stroke:#000,fill:#fff;
```

**Sources:** [src/pybroker/data.py:41-181]()

---

# Page: Indicators

# Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/indicator.py](src/pybroker/indicator.py)
- [src/pybroker/vect.py](src/pybroker/vect.py)
- [tests/test_indicator.py](tests/test_indicator.py)
- [tests/test_vect.py](tests/test_vect.py)

</details>



The indicator system in PyBroker provides a robust technical analysis framework designed to compute, cache, and integrate indicators across financial market data. It bridges high-level strategy definitions with low-level Numba-accelerated vectorized calculations (`vect.py`), supporting parallel processing and flexible custom indicator creation [src/pybroker/indicator.py:1-12], [src/pybroker/vect.py:1-15].

**Indicator System Architecture**

```mermaid
graph TD
    subgraph "Indicator Registration & Factory"
        indicator["indicator() in src/pybroker/indicator.py"] -->|"instantiates"| IndicatorClass["Indicator in src/pybroker/indicator.py"]
        IndicatorClass -->|"registers in"| StaticScopeClass["StaticScope in src/pybroker/scope.py"]
    end
    
    subgraph "Vectorized Backends"
        IndicatorClass -->|"calls"| VectModule["vect.py module"]
        VectModule -->|"uses @njit"| NumbaKernels["highv(), lowv(), sumv(), atr(), macd()"]
    end
```
Sources: [src/pybroker/indicator.py:90-114](), [src/pybroker/vect.py:15-1836]()

**Indicator Management and Data Flow**

```mermaid
graph TD
    subgraph "Execution Container"
        IndicatorSetClass["IndicatorSet in src/pybroker/indicator.py"] -->|"manages"| IndicatorClass["Indicator"]
        IndicatorsMixinClass["IndicatorsMixin in src/pybroker/indicator.py"] -->|"computes via"| IndicatorCacheKeyClass["IndicatorCacheKey in src/pybroker/cache.py"]
    end
    
    subgraph "Data Transformation"
        DataFrameInput["pd.DataFrame input"] -->|"converted by"| ToBarData["_to_bar_data() in src/pybroker/indicator.py"]
        ToBarData -->|"produces"| BarDataClass["BarData in src/pybroker/common.py"]
    end
```
Sources: [src/pybroker/indicator.py:55-87](), [src/pybroker/indicator.py:315-388](), [src/pybroker/cache.py:13-13]()

---

## 5.1 Built-in Indicators

PyBroker offers an extensive library of pre-built technical indicators spanning trend analysis, momentum oscillators, volatility measures, volume indicators, and basic price transformations [src/pybroker/indicator.py:391-1186]. These are backed by high-performance Numba-accelerated functions in `pybroker.vect` (`atr`, `adx`, `macd`, various RSI implementations, stochastic oscillators, regression trends, and rolling aggregators like `highv`, `lowv`, `sumv`, and `cross`) [src/pybroker/vect.py:15-2062].

For deep technical details, parameter specifications, and code examples, see [Built-in Indicators](#5.1).

Sources: [src/pybroker/indicator.py:391-1186](), [src/pybroker/vect.py:15-2061]()

---

## 5.2 Creating Custom Indicators

Users can define custom technical indicators by writing functions that accept a `BarData` container [src/pybroker/indicator.py:55-87] and return a 1D NumPy array [src/pybroker/indicator.py:173-202]. The `indicator()` factory function registers custom indicators into the global `StaticScope`, allowing them to be bundled inside `IndicatorSet` collections and evaluated seamlessly alongside built-in indicators [src/pybroker/indicator.py:90-135], [src/pybroker/indicator.py:315-388].

For step-by-step guides, `BarData` attribute access patterns, and `IndicatorSet` usage, see [Creating Custom Indicators](#5.2).

Sources: [src/pybroker/indicator.py:55-135](), [src/pybroker/indicator.py:315-388]()

---

## 5.3 Indicator Computation and Caching

Indicator computation relies on an efficient memoization and caching layer using `IndicatorCacheKey` to prevent redundant calculations across backtest iterations and walk-forward folds [src/pybroker/indicator.py:13-13]. Computations can be executed serially or distributed in parallel using `joblib` via `pybroker.parallel` [src/pybroker/indicator.py:21].

For detailed information on caching mechanics, cache keys, parallel workers, and memory layouts, see [Indicator Computation and Caching](#5.3).

Sources: [src/pybroker/indicator.py:13-21](), [src/pybroker/cache.py:13-13]()

---

# Page: Built-in Indicators

# Built-in Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/pybroker.vect.rst](docs/source/reference/pybroker.vect.rst)
- [src/pybroker/indicator.py](src/pybroker/indicator.py)
- [src/pybroker/vect.py](src/pybroker/vect.py)
- [tests/test_indicator.py](tests/test_indicator.py)
- [tests/test_vect.py](tests/test_vect.py)

</details>



This page documents the library of pre-built technical indicators and Numba-accelerated vectorized functions provided by PyBroker in `src/pybroker/indicator.py` and `src/pybroker/vect.py`. These components enable fast technical analysis, custom indicator composition, and strategy backtesting without custom NumPy implementations.

For details on custom indicators, see [5.2 Creating Custom Indicators](); for computation and caching, see [5.3 Indicator Computation and Caching]().

## Purpose and Scope

PyBroker provides over 30 pre-built technical indicators and underlying Numba-accelerated (`@njit`) routines spanning price action, momentum, trend analysis, and volume. Each indicator is constructed via factory functions that wrap raw market arrays into `Indicator` objects operating on `BarData` [src/pybroker/indicator.py:55-121]().

All built-in indicators:
- Are defined in `src/pybroker/indicator.py`
- Delegate core math to Numba-accelerated functions in `src/pybroker/vect.py`
- Accept a `name` parameter and return an `Indicator` instance [src/pybroker/indicator.py:90-111]()
- Support integration with multi-interval strategies via `.intervals()` [src/pybroker/indicator.py:130-171]()

Sources: [src/pybroker/indicator.py:1-121](), [src/pybroker/vect.py:1-25]()

## Architecture Overview

The following diagram bridges natural language concepts to code entities (`Indicator`, `BarData`, `vect` functions), showing how indicator factory functions build `Indicator` instances that invoke Numba kernels.

```mermaid
graph TB
    subgraph "Code Entity Space: Factory & Indicator"
        IndicatorFn["indicator(name, fn, **kwargs)<br/>src/pybroker/indicator.py"]
        IndicatorClass["Indicator<br/>src/pybroker/indicator.py"]
        IndicatorCall["Indicator.__call__(data)<br/>src/pybroker/indicator.py"]
    end
    
    subgraph "Code Entity Space: Inputs & Compute"
        BarDataStruct["BarData<br/>src/pybroker/common.py"]
        VectModule["vect.py<br/>Numba Kernels"]
        HighvFn["highv(array, n)<br/>src/pybroker/vect.py"]
        LowvFn["lowv(array, n)<br/>src/pybroker/vect.py"]
        SumvFn["sumv(array, n)<br/>src/pybroker/vect.py"]
        CrossFn["cross(array1, array2)<br/>src/pybroker/vect.py"]
        AtrFn["atr(high, low, close, n)<br/>src/pybroker/vect.py"]
        AdxFn["adx(high, low, close, n)<br/>src/pybroker/vect.py"]
        MacdFn["macd(high, low, close, ...)<br/>src/pybroker/vect.py"]
    end
    
    subgraph "Output Space"
        SeriesOut["pd.Series<br/>Indexed by BarData.date"]
    end
    
    IndicatorFn --> IndicatorClass
    IndicatorClass --> IndicatorCall
    BarDataStruct --> IndicatorCall
    IndicatorCall --> VectModule
    VectModule --> HighvFn
    VectModule --> LowvFn
    VectModule --> SumvFn
    VectModule --> CrossFn
    VectModule --> AtrFn
    VectModule --> AdxFn
    VectModule --> MacdFn
    HighvFn --> SeriesOut
    LowvFn --> SeriesOut
    SumvFn --> SeriesOut
    CrossFn --> SeriesOut
    AtrFn --> SeriesOut
    AdxFn --> SeriesOut
    MacdFn --> SeriesOut
```

**Architecture Flow:**
1. Factory functions invoke `indicator()` [src/pybroker/indicator.py:90-111]() to instantiate `Indicator`.
2. When called with `BarData`, `Indicator.__call__()` resolves parameters and extracts fields [src/pybroker/indicator.py:173-201]().
3. Numba-accelerated functions in `src/pybroker/vect.py` execute high-performance rolling computations.
4. Results are returned as `pd.Series` indexed by `BarData.date` [src/pybroker/indicator.py:195-201]().

Sources: [src/pybroker/indicator.py:90-202](), [src/pybroker/vect.py:1-25]()

## Numba-Accelerated Vectorized Functions (`vect.py`)

The core mathematical primitives are implemented as Numba `@njit(cache=True)` functions in `src/pybroker/vect.py`. These routines operate directly on NumPy arrays (`NDArray[np.float64]`) for optimal execution speed.

### Rolling Primitives: `highv`, `lowv`, `sumv`, `returnv`

```mermaid
graph LR
    subgraph "Vectorized Primitives"
        InputArray["NDArray[np.float64]"]
        Highv["highv(array, n)<br/>_rolling_max_njit"]
        Lowv["lowv(array, n)<br/>_rolling_min_njit"]
        Sumv["sumv(array, n)<br/>_rolling_sum_njit"]
        Returnv["returnv(array, n, use_log)"]
    end
    
    InputArray --> Highv
    InputArray --> Lowv
    InputArray --> Sumv
    InputArray --> Returnv
```

- `highv(array, n)`: Computes rolling maximum over window `n` using an optimized deque structure (`_rolling_max_njit`) in $O(n)$ time [src/pybroker/vect.py:125-194]().
- `lowv(array, n)`: Computes rolling minimum over window `n` via `_rolling_min_njit` [src/pybroker/vect.py:85-177]().
- `sumv(array, n)`: Computes rolling sum using Neumaier compensation for numerical precision and robust NaN/Inf tracking (`_rolling_sum_njit`) [src/pybroker/vect.py:21-82]().
- `returnv(array, n, use_log=False)`: Computes percentage or log returns over period `n` [src/pybroker/vect.py:215]().

Sources: [src/pybroker/vect.py:15-215](), [tests/test_vect.py:53-118]()

### Crossover Detection: `cross`

The `cross` function detects when one array crosses above or below another array.

- `cross(array1, array2)`: Returns boolean or integer array indicating where `array1` crosses `array2`.

Sources: [tests/test_vect.py:20]()

### Advanced Technical Kernels: `atr`, `adx`, `macd`, and RSI Variants

- `atr(high, low, close, n)`: Calculates Average True Range as the rolling mean of true ranges over period `n` [tests/test_vect.py:173-207]().
- `adx(high, low, close, lookback)`: Computes Average Directional Index measuring trend strength [src/pybroker/vect.py]().
- `macd(high, low, close, short_length, long_length, smoothing, scale)`: Calculates Moving Average Convergence Divergence [src/pybroker/indicator.py]().
- **RSI Variants**: Includes `stochastic`, `stochastic_rsi`, `detrended_rsi`, and `laguerre_rsi` for momentum oscillation [src/pybroker/indicator.py:456-575]().
- **Trend and Deviation**: Includes polynomial trend fitters (`linear_trend`, `quadratic_trend`, `cubic_trend`) and deviation metrics (`linear_deviation`, `quadratic_deviation`, `cubic_deviation`) [src/pybroker/indicator.py:577-773]().

Sources: [src/pybroker/indicator.py:396-1191](), [src/pybroker/vect.py](), [tests/test_vect.py:173-240]()

## Indicator Categories and Reference

Built-in indicators are categorized into basic price, momentum, trend analysis, volume-based, and combined metrics.

| Category | Representative Indicators | Key Parameters | Source File |
|----------|---------------------------|----------------|-------------|
| **Basic Price** | `highest`, `lowest`, `returns` | `name`, `field`, `period` | [src/pybroker/indicator.py:396-454]() |
| **Momentum** | `macd`, `stochastic`, `stochastic_rsi`, `detrended_rsi`, `laguerre_rsi` | `short_length`, `long_length`, `smoothing`, `scale` | [src/pybroker/indicator.py:456-575]() |
| **Trend Analysis** | `adx`, `aroon_up`, `aroon_down`, `aroon_diff`, `linear_trend`, `close_minus_ma` | `lookback`, `atr_length`, `scale` | [src/pybroker/indicator.py:577-901]() |
| **Volume-Based** | `money_flow`, `intraday_intensity`, `normalized_on_balance_volume`, `volume_momentum` | `lookback`, `smoothing`, `scale` | [src/pybroker/indicator.py:903-1168]() |

Sources: [src/pybroker/indicator.py:396-1191]()

## Working with Indicator Instances

### Interval Binding

Indicators can be bound to coarser timeframes using `.intervals()` for multi-interval execution [src/pybroker/indicator.py:130-171]():

```python
sma_10 = pybroker.indicator("sma_10", sma_fn)
strategy.add_execution(
    fn, "SPY", indicators=sma_10.intervals("base", "weekly")
)
```

Sources: [src/pybroker/indicator.py:130-171]()

### Batch Computation via `IndicatorSet`

Multiple indicators can be computed concurrently using `IndicatorSet`:

```python
ind_set = IndicatorSet()
ind_set.add([highest('high_20', 'close', 20), lowest('low_10', 'low', 10)])
result_df = ind_set(df)
```

Sources: [tests/test_indicator.py:25]()

---

# Page: Creating Custom Indicators

# Creating Custom Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/pybroker-indicator-creator/SKILL.md](skills/pybroker-indicator-creator/SKILL.md)
- [skills/pybroker-indicator-creator/assets/indicator_template.py](skills/pybroker-indicator-creator/assets/indicator_template.py)
- [skills/pybroker-indicator-creator/references/indicator-patterns.md](skills/pybroker-indicator-creator/references/indicator-patterns.md)
- [src/pybroker/indicator.py](src/pybroker/indicator.py)
- [src/pybroker/vect.py](src/pybroker/vect.py)
- [tests/test_indicator.py](tests/test_indicator.py)
- [tests/test_vect.py](tests/test_vect.py)

</details>



This page details the implementation, architecture, and usage patterns for defining custom technical indicators in PyBroker using `[src/pybroker/indicator.py]()`. Custom indicators allow developers to implement proprietary trading signals, analytical features, or wrappers around third-party libraries that integrate seamlessly with backtesting, walkforward analysis, and optimization workflows.

---

## 1. Overview and Core Architecture

PyBroker treats technical indicators as first-class, state-independent objects managed via the `Indicator` class and registered in `StaticScope`. An indicator encapsulates a computation function `fn` and a dictionary of fixed or parameterizable keyword arguments `kwargs`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        CustomIndicator["Custom Indicator Logic"]
        StrategyExecution["Strategy Execution Context"]
    end

    subgraph "Code Entity Space"
        UserFn["fn(BarData, **kwargs)<br/>[src/pybroker/indicator.py:102-190]()"]
        Factory["indicator(name, fn, **kwargs)<br/>[src/pybroker/indicator.py:90-111]()"]
        IndClass["Indicator<br/>[src/pybroker/indicator.py:90-202]()"]
        Registry["StaticScope.instance()<br/>[src/pybroker/scope.py:24-29]()"]
        ExecMix["IndicatorsMixin<br/>[src/pybroker/indicator.py]()"]
    end

    CustomIndicator --> UserFn
    UserFn --> Factory
    Factory -->|" instantiates "| IndClass
    Factory -->|" registers name "pid| Registry
    IndClass --> ExecMix
    ExecMix --> StrategyExecution

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** [src/pybroker/indicator.py:90-202](), [src/pybroker/scope.py:24-29]()

---

## 2. The `Indicator` Class and the `indicator()` Factory

The `Indicator` class wraps the underlying calculation function and manages keyword resolution, hyperparameter binding, and statistical diagnostics like interquartile range (`iqr`) and relative entropy (`relative_entropy`).

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Factory as "indicator(name, fn, **kwargs)<br/>[src/pybroker/indicator.py:90-111]()"
    participant Cls as "Indicator<br/>[src/pybroker/indicator.py:90-202]()"
    participant Scope as "StaticScope<br/>[src/pybroker/scope.py:24-29]()"

    User->>Factory: Call factory with name and function
    Factory->>Cls: Instantiate Indicator(name, fn, kwargs)
    Cls->>Cls: Extract hyperparam names via _find_hyperparam_names()
    Factory->>Scope: Register indicator globally by name
    Factory-->>User: Return Indicator instance
```

**Sources:** [src/pybroker/indicator.py:90-190](), [src/pybroker/scope.py:24-29]()

---

## 3. Indicator Function Signature and `BarData` Access

Custom indicator functions must accept a `BarData` dataclass instance as their primary argument, followed by any configured keyword arguments. The function must return a one-dimensional NumPy array (`NDArray[np.float64]`) matching the length of the input bars, with early warmup bars explicitly padded with `np.nan`.

```mermaid
flowchart LR
    subgraph Input["Input Data"]
        RawDF["pd.DataFrame<br/>or BarData"]
    end

    subgraph Transformation["pybroker.indicator.Indicator.__call__"]
        ToBarData["_to_bar_data(df)<br/>[src/pybroker/indicator.py:55-87]()"]
        Resolve["_resolve_hyperparams()<br/>[src/pybroker/indicator.py:189]()"]
        Execute["fn(data, **resolved)<br/>[src/pybroker/indicator.py:190]()"]
        Validate["Validate 1D Shape<br/>[src/pybroker/indicator.py:197-200]()"]
    end

    subgraph Output["Output Format"]
        Series["pd.Series<br/>[src/pybroker/indicator.py:201]()"]
    end

    RawDF --> ToBarData
    ToBarData --> Resolve
    Resolve --> Execute
    Execute --> Validate
    Validate --> Series

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** [src/pybroker/indicator.py:55-87](), [src/pybroker/indicator.py:173-202]()

---

## 4. Vectorized NumPy, Numba Kernels, and Vector Helpers

To maximize backtesting performance, custom indicators should leverage vectorized NumPy operations or JIT-compiled Numba kernels (`@njit`). PyBroker provides high-performance vector helper functions in `pybroker.vect` (`highv`, `lowv`, `sumv`, `returnv`, `cross`, `atr`) that can be called directly within plain Python or inside custom `@njit` blocks.

**Sources:** [src/pybroker/vect.py:1-215](), [skills/pybroker-indicator-creator/references/indicator-patterns.md:56-135]()

---

## 5. Standalone Computation and `IndicatorSet`

Indicators can be evaluated independently of a strategy execution context. Calling an indicator directly on a single-symbol `pd.DataFrame` or `BarData` object via `ind(data)` returns a date-indexed `pd.Series`. For multi-symbol dataframes containing multiple symbols, `IndicatorSet` orchestrates vectorized computation across all symbols simultaneously.

**Sources:** [src/pybroker/indicator.py:173-202](), [tests/test_indicator.py:120-150]()

---

## 6. Validation and Analysis Methods

The `Indicator` class includes built-in analytical methods to score feature quality before incorporating them into models or strategies:
* `ind.relative_entropy(data)`: Computes the information entropy of the generated series using `relative_entropy` [src/pybroker/eval.py]().
* `ind.iqr(data)`: Computes the interquartile range using `iqr` [src/pybroker/eval.py]().
* Shape validation: Automatically asserts that returned arrays are strictly one-dimensional, raising a `ValueError` otherwise [src/pybroker/indicator.py:197-200]().

**Sources:** [src/pybroker/indicator.py:116-129](), [src/pybroker/indicator.py:197-200]()

---

# Page: Indicator Computation and Caching

# Indicator Computation and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/indicator.py](src/pybroker/indicator.py)
- [src/pybroker/scope.py](src/pybroker/scope.py)
- [src/pybroker/vect.py](src/pybroker/vect.py)
- [tests/fixtures.py](tests/fixtures.py)
- [tests/test_indicator.py](tests/test_indicator.py)
- [tests/test_scope.py](tests/test_scope.py)
- [tests/test_vect.py](tests/test_vect.py)

</details>



This document explains how PyBroker computes indicator values, caches them for performance, and provides access to them during strategy execution. For information about defining custom indicators, see [Creating Custom Indicators](#5.2). For details on built-in indicators, see [Built-in Indicators](#5.1).

## Overview

Indicator computation in PyBroker follows a three-stage pipeline:

1. **Computation**: Indicator functions are executed on bar data, either serially or in parallel via `joblib` or `default_parallel()`
2. **Caching**: Computed results are stored in a disk cache (`diskcache.Cache`) keyed by indicator name, symbol, and date range (`IndicatorCacheKey`)
3. **Access**: The `IndicatorScope` provides efficient retrieval and internal memoization of indicator values during strategy execution via `ExecContext`

The system is designed to minimize redundant computation across multiple backtest runs with the same data and indicators.

## Computation Flow

### End-to-End Computation Process

Diagrammatic view of the end-to-end indicator computation pipeline, linking natural language components to code entities in `pybroker.indicator` and `pybroker.scope`.

```mermaid
flowchart TB
    subgraph InputPhase["Input Phase"]
        DF["DataFrame<br/>(OHLCV data)"]
        IndSyms["IndicatorSymbol pairs<br/>(indicator_name, symbol)"]
        CacheFields["CacheDateFields<br/>(start_date, end_date, tf_seconds)"]
    end
    
    subgraph Registry["StaticScope Registry"]
        IndRegistry["_indicators dict<br/>name → Indicator"]
        Cache["indicator_cache<br/>(diskcache.Cache)"]
    end
    
    subgraph Computation["IndicatorsMixin.compute_indicators()"]
        CheckCache["_get_cached_indicators()"]
        Cached["Cached indicator data"]
        Uncached["Uncached IndicatorSymbols"]
        
        PrepData["Prepare sym_data<br/>dict[symbol] → dict[col] → NDArray"]
        
        RunInds["_run_indicators()"]
        
        subgraph Execution["Execution Mode"]
            Serial["Serial: for loop"]
            Parallel["Parallel: joblib.Parallel"]
        end
        
        SetCache["_set_cached_indicator()"]
    end
    
    subgraph Output["Output Phase"]
        IndData["dict[IndicatorSymbol] → pd.Series"]
    end
    
    DF --> Computation
    IndSyms --> CheckCache
    CacheFields --> CheckCache
    
    CheckCache --> |"cache hit"| Cached
    CheckCache --> |"cache miss"| Uncached
    
    Uncached --> PrepData
    PrepData --> RunInds
    
    RunInds --> |"disable_parallel=True"| Serial
    RunInds --> |"disable_parallel=False"| Parallel
    
    Serial --> SetCache
    Parallel --> SetCache
    
    Cached --> IndData
    SetCache --> IndData
    
    IndRegistry -.lookup.-> RunInds
    Cache -.read.-> CheckCache
    SetCache -.write.-> Cache
```

**Sources:** [src/pybroker/indicator.py:177-233](), [src/pybroker/indicator.py:235-317]()

The `IndicatorsMixin.compute_indicators()` method orchestrates the entire computation process:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `df` | `pd.DataFrame` | Input data with symbol and OHLCV columns |
| `indicator_syms` | `Iterable[IndicatorSymbol]` | Indicator-symbol pairs to compute |
| `cache_date_fields` | `Optional[CacheDateFields]` | Date range for cache keys; `None` disables caching |
| `disable_parallel` | `bool` | If `True`, compute serially; if `False`, use parallel processing |

The method returns a `dict[IndicatorSymbol, pd.Series]` mapping each indicator-symbol pair to its computed values.

### Data Preparation

Before computation, the system prepares structured data for each symbol:

```mermaid
flowchart LR
    subgraph DataPrep["Data Preparation Pipeline"]
        DataFrame["Input DataFrame"]
        SymFilter["Filter by symbol"]
        ColExtract["Extract columns<br/>(default + custom)"]
        SymData["sym_data[symbol][col]<br/>→ NDArray"]
    end
    
    DataFrame --> SymFilter
    SymFilter --> ColExtract
    ColExtract --> SymData
    
    DefaultCols["default_data_cols<br/>(date, open, high,<br/>low, close, volume, vwap)"]
    CustomCols["custom_data_cols<br/>(user-registered)"]
    
    DefaultCols -.used by.-> ColExtract
    CustomCols -.used by.-> ColExtract
```

**Sources:** [src/pybroker/indicator.py:217-226](), [src/pybroker/scope.py:76-87]()

The prepared data structure is `dict[str, dict[str, Optional[NDArray]]]`, where:
- Outer key: symbol ticker
- Inner key: column name
- Value: NumPy array of column values (or `None` if column missing)

### Indicator Function Execution

Each indicator is wrapped by `_decorate_indicator_fn()` which converts raw data into a `BarData` instance [src/pybroker/indicator.py:143-171]().

```mermaid
flowchart TB
    subgraph Wrapper["_decorate_indicator_fn(ind_name)"]
        GetInd["StaticScope.get_indicator(ind_name)"]
        IndFn["Indicator.__call__"]
        
        subgraph Args["Function Arguments"]
            Symbol["symbol: str"]
            IndName["ind_name: str"]
            Arrays["date, open, high, low,<br/>close, volume, vwap<br/>(NDArray)"]
            CustomCols["custom_col_data<br/>(dict[str, Optional[NDArray]])"]
        end
        
        CreateBarData["BarData(**args)"]
        CallFn["fn(bar_data)"]
        Result["(IndicatorSymbol, pd.Series)"]
    end
    
    GetInd --> IndFn
    Symbol --> CreateBarData
    IndName --> CreateBarData
    Arrays --> CreateBarData
    CustomCols --> CreateBarData
    
    CreateBarData --> CallFn
    IndFn --> CallFn
    CallFn --> Result
```

**Sources:** [src/pybroker/indicator.py:143-171]()

## Parallel vs Serial Computation

The system supports both parallel and serial computation modes [src/pybroker/indicator.py:304-317]().

### Serial Execution
Serial execution uses a simple for loop, processing each indicator-symbol pair sequentially when `disable_parallel=True` or when only a single pair is present [src/pybroker/indicator.py:304-309]().

### Parallel Execution
Parallel execution uses `joblib.Parallel` via `default_parallel()` [src/pybroker/indicator.py:311-317](), leveraging multiple CPU cores to compute indicators concurrently.

```mermaid
flowchart LR
    subgraph Decision["Execution Mode Selection"]
        Check{"disable_parallel?<br/>OR<br/>len(ind_syms) == 1?"}
        Serial["Serial Execution<br/>(for loop)"]
        Parallel["Parallel Execution<br/>(joblib.Parallel)"]
    end
    
    Check -->|Yes| Serial
    Check -->|No| Parallel
    
    subgraph SerialFlow["Serial Processing"]
        S1["Process ind_sym[0]"]
        S2["Process ind_sym[1]"]
        S3["Process ind_sym[n]"]
        S1 --> S2 --> S3
    end
    
    subgraph ParallelFlow["Parallel Processing"]
        P1["Worker 1<br/>Process subset"]
        P2["Worker 2<br/>Process subset"]
        P3["Worker N<br/>Process subset"]
    end
    
    Serial --> SerialFlow
    Parallel --> ParallelFlow
```

**Sources:** [src/pybroker/indicator.py:304-317]()

## Caching System

### Cache Key Structure

Indicator cache keys are constructed using `IndicatorCacheKey` [src/pybroker/cache.py](), combining the symbol, indicator name, date range, timeframe seconds, intraday time filters, and days configuration.

```mermaid
flowchart LR
    subgraph Components["Cache Key Components"]
        Symbol["symbol: str"]
        IndName["ind_name: str"]
        StartDate["start_date: datetime"]
        EndDate["end_date: datetime"]
        TfSeconds["tf_seconds: int"]
        BetweenTime["between_time: tuple"]
        Days["days: tuple"]
    end
    
    subgraph CacheKey["IndicatorCacheKey"]
        KeyRepr["repr(cache_key)"]
    end
    
    Symbol --> CacheKey
    IndName --> CacheKey
    StartDate --> CacheKey
    EndDate --> CacheKey
    TfSeconds --> CacheKey
    BetweenTime --> CacheKey
    Days --> CacheKey
    
    CacheKey --> KeyRepr
    
    subgraph DiskCache["diskcache.Cache"]
        Storage["indicator_cache"]
    end
    
    KeyRepr -.lookup/store.-> Storage
```

**Sources:** [src/pybroker/indicator.py:249-253](), [src/pybroker/indicator.py:273-277]()

### Cache Lookup and Storage

The `_get_cached_indicators()` method checks `StaticScope.instance().indicator_cache` for stored `pd.Series` data [src/pybroker/indicator.py:235-260](). Conversely, `_set_cached_indicator()` stores newly computed series back into the disk cache [src/pybroker/indicator.py:262-279]().

```mermaid
flowchart TB
    Start["compute_indicators() called"]
    
    CheckNull{"cache_date_fields<br/>is None?"}
    CheckCache{"indicator_cache<br/>is None?"}
    
    Start --> CheckNull
    CheckNull -->|Yes| NoCacheLookup["Return empty dict<br/>All indicators uncached"]
    CheckNull -->|No| CheckCache
    CheckCache -->|Yes| NoCacheLookup
    CheckCache -->|No| IterateIndSyms
    
    subgraph Iteration["For each IndicatorSymbol"]
        IterateIndSyms["Loop through indicator_syms"]
        BuildKey["Create IndicatorCacheKey"]
        GetCache["indicator_cache.get(repr(key))"]
        
        CacheHit{"Data found?"}
        AddCached["Add to indicator_data dict"]
        AddUncached["Add to uncached_ind_syms list"]
    end
    
    IterateIndSyms --> BuildKey
    BuildKey --> GetCache
    GetCache --> CacheHit
    
    CacheHit -->|Yes| AddCached
    CacheHit -->|No| AddUncached
    
    AddCached --> Return["Return (indicator_data,<br/>uncached_ind_syms)"]
    AddUncached --> Return
    NoCacheLookup --> Return
```

**Sources:** [src/pybroker/indicator.py:235-260]()

## Access During Strategy Execution

### IndicatorScope

The `IndicatorScope` class provides efficient access to computed indicator data during strategy execution [src/pybroker/scope.py:333-379]().

```mermaid
classDiagram
    class IndicatorScope {
        -_indicator_data: Mapping~IndicatorSymbol, pd.Series~
        -_filter_dates: Sequence~np.datetime64~
        -_sym_inds: dict~IndicatorSymbol, NDArray~
        +fetch(symbol: str, name: str, end_index: Optional[int]) NDArray
    }
    
    class IndicatorSymbol {
        +ind_name: str
        +symbol: str
    }
    
    IndicatorScope --> IndicatorSymbol : keys
```

**Sources:** [src/pybroker/scope.py:333-379]()

### Fetching Indicator Values

The `fetch()` method retrieves indicator values for a specific symbol, applying walkforward date filtering and internal memoization in `_sym_inds` [src/pybroker/scope.py:353-379]().

### Integration with ExecContext

During strategy execution, `IndicatorScope` is accessed through `ExecContext` [src/pybroker/scope.py:333-379]().

```mermaid
sequenceDiagram
    participant Strategy as Strategy.backtest()
    participant Exec as ExecContext
    participant IndScope as IndicatorScope
    participant User as User exec_fn
    
    Strategy->>Exec: Create with IndicatorScope
    Strategy->>User: Call exec_fn(ctx)
    User->>Exec: ctx.indicator('rsi')
    Exec->>IndScope: fetch(symbol, 'rsi', end_index)
    IndScope-->>Exec: NDArray of values
    Exec-->>User: Return indicator array
```

**Sources:** [src/pybroker/scope.py:333-379]()

## Performance Considerations

- **Cache Benefits**: Eliminates redundant indicator calculations across backtest runs using persistent disk caching [src/pybroker/indicator.py:206-212]().
- **Memory vs Disk Trade-offs**: Combines `diskcache.Cache` for cross-run persistence with `IndicatorScope` in-memory memoization during execution [src/pybroker/scope.py:333-379]().
- **Parallel Computation Guidelines**: Utilized automatically for multiple indicator-symbol pairs when `disable_parallel=False` [src/pybroker/indicator.py:304-317]().
- **IndicatorSet**: Batch computation utility supporting parallel execution across DataFrames [src/pybroker/indicator.py:320-393]().

**Sources:** [src/pybroker/indicator.py:174-393](), [src/pybroker/scope.py:333-379]()

## Code Entity Reference

### Key Classes and Methods

| Entity | Location | Purpose |
|--------|----------|---------|
| `IndicatorsMixin` | [src/pybroker/indicator.py:174]() | Mixin providing indicator computation functionality |
| `IndicatorsMixin.compute_indicators()` | [src/pybroker/indicator.py:177-233]() | Main computation orchestration method |
| `IndicatorsMixin._get_cached_indicators()` | [src/pybroker/indicator.py:235-260]() | Retrieves cached indicator data |
| `IndicatorsMixin._set_cached_indicator()` | [src/pybroker/indicator.py:262-279]() | Stores computed data to cache |
| `IndicatorsMixin._run_indicators()` | [src/pybroker/indicator.py:281-317]() | Executes indicator computations (serial/parallel) |
| `IndicatorScope` | [src/pybroker/scope.py:333]() | Provides access to indicator data during execution |
| `IndicatorScope.fetch()` | [src/pybroker/scope.py:353-379]() | Retrieves indicator values for symbol |
| `StaticScope.indicator_cache` | [src/pybroker/scope.py:70]() | Global disk cache instance |
| `IndicatorSet` | [src/pybroker/indicator.py:320]() | Batch computation utility |

**Sources:** [src/pybroker/indicator.py](), [src/pybroker/scope.py]()

---

# Page: Machine Learning Integration

# Machine Learning Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_backtest.py](benchmarks/bench_backtest.py)
- [benchmarks/bench_data.py](benchmarks/bench_data.py)
- [benchmarks/print_bench_diff.py](benchmarks/print_bench_diff.py)
- [benchmarks/run_numba_trial.py](benchmarks/run_numba_trial.py)
- [src/pybroker/model.py](src/pybroker/model.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_lags.py](tests/test_model_lags.py)
- [tests/test_model_timeseries.py](tests/test_model_timeseries.py)

</details>



This page provides a high-level overview of machine learning model integration capabilities in PyBroker. PyBroker enables seamless incorporation of machine learning estimators into trading strategies, supporting custom training workflows, indicator-derived feature matrices, lag transformations, and pre-trained model loading during backtesting and walkforward analysis.

For deep technical details, see the child pages:
- [Defining Models](#6.1)
- [Model Training and Prediction](#6.2)
- [Model Caching and Pre-trained Models](#6.3)
- [Time Series Models and Lag Features](#6.4)

---

## 6.1 Defining Models

PyBroker uses the `model()` factory function defined in `src/pybroker/model.py` to instantiate and configure machine learning models [src/pybroker/model.py:27-37](). Users specify indicator dependencies that serve as features, optional input data preparation functions (`input_data_fn`), and custom prediction functions (`predict_fn`) [src/pybroker/model.py:131-152](). Depending on whether a model is trained during backtesting or loaded externally, `model()` returns either a `ModelTrainer` or a `ModelLoader` instance [src/pybroker/model.py:147]().

```mermaid
graph TD
    sub5[""model()""] --> |"pretrained=False"| sub6[""ModelTrainer""]
    sub5 --> |"pretrained=True"| sub7[""ModelLoader""]
    sub6 --> |"registers in"| sub8[""StaticScope""]
    sub7 --> |"registers in"| sub8
    sub8 --> |"stores"| sub9[""_model_sources""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 6.1.1: Model Definition Flow from `model()` to `StaticScope` registration.*

Sources: [src/pybroker/model.py:27-37](), [src/pybroker/model.py:131-152](), [tests/test_model.py:131-147]()

For details, see [Defining Models](#6.1).

---

## 6.2 Model Training and Prediction

During walkforward analysis and backtesting, `ModelTrainer` coordinates training via user-defined `train_fn` callbacks [src/pybroker/model.py:66-72](). Training data is split into training and test sets per symbol (or pooled across multiple symbols when `pooled=True`), enriched with indicator features, and passed to the estimator [src/pybroker/model.py:154-162](). During strategy execution, model predictions are retrieved via `ExecContext.preds()` and consumed within strategy execution logic [src/pybroker/strategy.py:176-179]().

```mermaid
graph TD
    sub10[""Strategy.walkforward()""] --> |"splits data"| sub11[""ModelTrainer.train_models()""]
    sub11 --> |"invokes"| sub12[""train_fn()""]
    sub12 --> |"returns"| sub13[""TrainedModel""]
    sub13 --> |"generates preds via"| sub14[""predict_fn()""]
    sub14 --> |"accessed in"| sub15[""ExecContext.preds()""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 6.2.1: Training and Prediction Execution Lifecycle.*

Sources: [src/pybroker/model.py:66-72](), [src/pybroker/strategy.py:176-179](), [tests/test_model_timeseries.py:27-59]()

For details, see [Model Training and Prediction](#6.2).

---

## 6.3 Model Caching and Pre-trained Models

To avoid redundant computation during repetitive backtest runs and walkforward windows, PyBroker implements model caching keyed by `ModelCacheKey` configurations, tracking symbols, model names, and training date intervals [src/pybroker/model.py:18](). Additionally, `ModelLoader` enables the integration of pre-trained models or external inference pipelines directly into strategy executions without retraining [src/pybroker/model.py:102-110]().

```mermaid
graph TD
    sub16[""ModelCacheKey""] --> |"queries"| sub17[""Model Cache""]
    sub17 --> |"cache hit"| sub18[""Load Cached Model""]
    sub17 --> |"cache miss"| sub19[""Train or Load via ModelLoader""]
    sub19 --> |"stores result"| sub17

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 6.3.1: Model Caching and Lookup Flow.*

Sources: [src/pybroker/cache.py:18](), [src/pybroker/model.py:18](), [tests/test_model.py:102-110]()

For details, see [Model Caching and Pre-trained Models](#6.3).

---

## 6.4 Time Series Models and Lag Features

For time series models requiring historical context, PyBroker supports lag feature matrices (`ModelInput.lag_features`), full-history `LagSeriesCache` lookups, lag warmup trimming (`drop_lag_warmup`), Numba-accelerated lag kernels, and per-bar incremental prediction updates [src/pybroker/model.py:68-168](). These capabilities ensure lookahead bias protection when constructing lagged inputs across multi-symbol and multi-interval strategies.

```mermaid
graph TD
    sub20[""ModelInput""] --> |"contains"| sub21[""lag_features""]
    sub21 --> |"computed via"| sub22[""compute_lag_series_cache()""]
    sub22 --> |"trimmed by"| sub23[""drop_lag_warmup()""]
    sub23 --> |"consumed by"| sub24[""predict_fn()""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 6.4.1: Lag Feature Pipeline and Warmup Management.*

Sources: [src/pybroker/model.py:68-168](), [tests/test_model_lags.py:73-136]()

For details, see [Time Series Models and Lag Features](#6.4).

---

# Page: Defining Models

# Defining Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_backtest.py](benchmarks/bench_backtest.py)
- [benchmarks/bench_data.py](benchmarks/bench_data.py)
- [benchmarks/print_bench_diff.py](benchmarks/print_bench_diff.py)
- [benchmarks/run_numba_trial.py](benchmarks/run_numba_trial.py)
- [src/pybroker/model.py](src/pybroker/model.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_lags.py](tests/test_model_lags.py)
- [tests/test_model_timeseries.py](tests/test_model_timeseries.py)

</details>



## Purpose and Scope

This document explains how to define machine learning models for use in PyBroker strategies using the `pybroker.model.model` factory function. It covers the creation of `ModelSource` instances, specification of model dependencies on indicators, custom input column preparation, lag feature matrices (`ModelInput`), and prediction functions.

For information about training models and accessing predictions during strategy execution, see [Model Training and Prediction](#6.2). For details on caching trained models and loading pre-trained models, see [Model Caching and Pre-trained Models](#6.3).

**Sources:** [src/pybroker/model.py:1-449](), [tests/test_model.py:25-31]()

---

## Overview

Models in PyBroker are defined separately from strategy execution, allowing them to be registered globally by name and referenced across multiple strategies. The framework supports two primary model types:

1. **Trainable Models (`ModelTrainer`)**: Models trained during backtesting or walkforward analysis via a user-provided training function.
2. **Pre-trained Models (`ModelLoader`)**: Models loaded from disk or external sources via a user-provided loading function.

Both types are created using the `model()` factory function (`[src/pybroker/model.py:211-280]()`), which instantiates the respective model source and registers it within the global `StaticScope` registry.

**Sources:** [src/pybroker/model.py:211-280](), [src/pybroker/model.py:25-31]()

---

## ModelSource Architecture

```mermaid
classDiagram
    class ModelSource {
        +string name
        +tuple indicators
        -Callable input_data_fn
        -Callable predict_fn
        -dict kwargs
        +prepare_input_data(DataFrame) DataFrame
    }
    
    class ModelTrainer {
        -Callable train_fn
        +__call__(symbol, train_data, test_data) Model
    }
    
    class ModelLoader {
        -Callable load_fn
        +__call__(symbol, train_start_date, train_end_date) Model
    }
    
    class StaticScope {
        +set_model_source(ModelSource)
        +get_model_source(name) ModelSource
    }
    
    ModelSource <|-- ModelTrainer
    ModelSource <|-- ModelLoader
    StaticScope --> ModelSource : "registers and retrieves"
    
    note for ModelTrainer "Created when pretrained=False"
    note for ModelLoader "Created when pretrained=True"
```

**Diagram: ModelSource Class Hierarchy**

The `ModelSource` base class ([src/pybroker/model.py:36-87]()) provides shared configuration for features, input transformations, and prediction handlers:

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Unique identifier for the model source |
| `indicators` | `tuple[str, ...]` | Names of indicator dependencies used as features |
| `_input_data_fn` | `Optional[Callable]` | Preprocessing function applied to input frames |
| `_predict_fn` | `Optional[Callable]` | Custom inference/prediction function |
| `_kwargs` | `dict[str, Any]` | Additional keyword arguments passed to training/load functions |

**Sources:** [src/pybroker/model.py:36-87](), [src/pybroker/model.py:89-148](), [src/pybroker/model.py:150-208]()

---

## The model() Factory Function

```mermaid
flowchart TB
    UserCode["UserCode\nmodel()"] --> ModelFunc["model()\n[src/pybroker/model.py:211-280]"]
    ModelFunc --> ExtractIndicators["Extract indicator names\n[src/pybroker/model.py:254-258]"]
    ExtractIndicators --> CheckPretrained{"pretrained\nparameter?"}
    CheckPretrained -->|False| CreateTrainer["ModelTrainer\n[src/pybroker/model.py:271-278]"]
    CheckPretrained -->|True| CreateLoader["ModelLoader\n[src/pybroker/model.py:260-268]"]
    CreateTrainer --> RegisterScope["StaticScope.set_model_source()\n[src/pybroker/model.py:268,279]"]
    CreateLoader --> RegisterScope
    RegisterScope --> ReturnSource["Return ModelSource"]
```

**Diagram: model() Factory Function Workflow**

The `model()` function ([src/pybroker/model.py:211-280]()) initializes and registers model definitions. Key parameters include:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | `str` | Yes | Unique name for global registry reference |
| `fn` | `Callable` | Yes | Training or loading function |
| `indicators` | `Iterable[Indicator]` | No | Indicator dependencies used as features |
| `input_data_fn` | `Callable[[DataFrame], DataFrame]` | No | Preprocessing function for input data |
| `predict_fn` | `Callable[[Any, DataFrame], ndarray]` | No | Custom prediction function |
| `pretrained` | `bool` | No | If `True`, loads pre-trained models via `ModelLoader` (default: `False`) |
| `lags` | `int` | No | Number of lag periods for time series feature matrices |
| `lag_cols` | `Iterable[str]` | No | Column names to apply lag transforms on |
| `per_bar` | `bool` | No | Whether inference runs incrementally per bar |
| `pooled` | `bool` | No | Whether to train a single pooled model across all symbols |
| `**kwargs` | `Any` | No | Additional keyword arguments passed to `fn` |

**Sources:** [src/pybroker/model.py:211-280](), [tests/test_model.py:131-162]()

---

## Defining Training Functions and Lag Features

When `pretrained=False`, `fn` serves as the training function. Depending on whether lag features are requested (`lags`), the training function signature accepts standard DataFrames or extended lag matrices (`lag_train`, `lag_test`) (`[src/pybroker/model.py:150-208]()`).

```mermaid
flowchart LR
    TrainFn["train_fn()\n[src/pybroker/model.py:150-208]"] --> StandardArgs["symbol, train_data, test_data"]
    TrainFn --> LagArgs["lag_train, lag_test\n(if lags parameter set)"]
    StandardArgs --> ReturnChoice["Returns Model Instance\nor Tuple[Model, InputColumns]"]
    LagArgs --> ReturnChoice
```

**Diagram: Training Function Signature and Return Structure**

### Lag Feature Matrices (`ModelInput`)
When `lags` and `lag_cols` are specified, PyBroker constructs an internal `ModelInput` object [src/pybroker/model.py:82-97]() containing lagged feature arrays (`lag_features`). The `drop_lag_warmup()` method [src/pybroker/model.py:183-217]() trims leading rows containing undefined `NaN` lag values caused by the lag window offset, preventing estimators from receiving invalid data.

**Sources:** [src/pybroker/model.py:82-97](), [src/pybroker/model.py:150-208](), [src/pybroker/model.py:183-217]()

---

## Defining Load Functions

When `pretrained=True`, the `fn` parameter acts as a model loader (`ModelLoader`) with the following signature [src/pybroker/model.py:89-148]`:

```python
def load_fn(
    symbol: str,
    train_start_date: datetime,
    train_end_date: datetime,
    **kwargs
) -> Any | tuple[Any, Collection[str]]:
    ...
```

The loader returns either a pre-trained model instance or a tuple containing the model instance and custom input column names.

**Sources:** [src/pybroker/model.py:89-148](), [tests/test_model.py:102-110]()

---

## Indicator Dependencies

Models declare feature dependencies by passing `Indicator` objects to the `indicators` parameter. The `model()` function extracts and sorts indicator names into `ModelSource.indicators` (`[src/pybroker/model.py:254-258]()`). During training, `ModelsMixin.train_models()` computes these indicator values and appends them as columns to the training and test DataFrames (`[src/pybroker/model.py:351-360]()`).

```mermaid
flowchart TB
    IndicatorObjects["Indicator Objects\npassed to model()"] --> ExtractNames["Extract & sort names\n[src/pybroker/model.py:254-258]"]
    ExtractNames --> ComputeTrain["Compute indicator series\n[src/pybroker/model.py:351-360]"]
    ComputeTrain --> AppendColumns["Append columns to\ntrain_data / test_data"]
```

**Diagram: Indicator Dependency Resolution Flow**

**Sources:** [src/pybroker/model.py:254-258](), [src/pybroker/model.py:351-360]()

---

## Input Data Preparation and ModelInput

The `input_data_fn` parameter allows custom preprocessing of feature DataFrames before model fitting or prediction. If omitted, PyBroker defaults to selecting columns matching `self.indicators`.

```mermaid
flowchart TB
    DataFrameIn["Input DataFrame"] --> CheckFn{"input_data_fn\nprovided?"}
    CheckFn -->|Yes| CallCustom["Call input_data_fn(df)\n[src/pybroker/model.py:86]"]
    CheckFn -->|No| SelectInd["Select indicator columns\n[src/pybroker/model.py:79-85]"]
    CallCustom --> Prepared["Prepared DataFrame"]
    SelectInd --> Prepared
```

**Diagram: Input Data Preparation Pipeline**

**Sources:** [src/pybroker/model.py:70-86](), [tests/test_model.py:181-202]()

---

## Custom Prediction Functions

The `predict_fn` parameter overrides the default `model.predict()` method. It receives the trained model instance and the input feature matrix or DataFrame, returning a numpy array of predictions (`[src/pybroker/model.py:49-52]()`).

```mermaid
flowchart LR
    Model["Trained Model"] --> PredCheck{"predict_fn defined?"}
    Data["Input Data"] --> PredCheck
    PredCheck -->|Yes| Custom["predict_fn(model, data)\n[TrainedModel.predict_fn]"]
    PredCheck -->|No| Default["model.predict(data)"]
    Custom --> Array["Prediction ndarray"]
    Default --> Array
```

**Diagram: Prediction Dispatch Flow**

**Sources:** [src/pybroker/model.py:49-52](), [src/pybroker/model.py:375-380]()

---

## Global Registration and Retrieval

Models are registered globally in the singleton `StaticScope` instance (`[src/pybroker/scope.py]()`). When `model()` is called, it stores the `ModelSource` by name. During strategy execution, `ModelsMixin` retrieves the model source by name to perform training or inference.

**Sources:** [src/pybroker/model.py:268](), [src/pybroker/model.py:279](), [src/pybroker/model.py:347]()

---

# Page: Model Training and Prediction

# Model Training and Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_backtest.py](benchmarks/bench_backtest.py)
- [benchmarks/bench_data.py](benchmarks/bench_data.py)
- [benchmarks/print_bench_diff.py](benchmarks/print_bench_diff.py)
- [benchmarks/run_numba_trial.py](benchmarks/run_numba_trial.py)
- [src/pybroker/model.py](src/pybroker/model.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_lags.py](tests/test_model_lags.py)
- [tests/test_model_per_bar.py](tests/test_model_per_bar.py)
- [tests/test_model_timeseries.py](tests/test_model_timeseries.py)

</details>



This page details the machine learning training workflow in PyBroker, covering the structure of `train_fn` and `predict_fn`, data splitting across walkforward windows, pooled multi-symbol model training, time-series lag feature handling, and how predictions are consumed within trading strategies via `ExecContext`.

Sources: [src/pybroker/model.py:1-2861](), [tests/test_model.py:1-2015]()

---

## 1. Training Workflow and `train_fn` Structure

Models are defined using the `model()` factory function [src/pybroker/model.py]() and trained via `ModelsMixin.train_models()` during backtesting or walkforward analysis. The training workflow coordinates feature extraction, data slicing into training and testing subsets, optional lag feature augmentation, and invocation of the user-supplied `train_fn`.

```mermaid
graph TB
    subgraph "Training Workflow"
        train_models["train_models()"]
        prepare_data["prepare_input_data()"]
        lag_prep["build_lag_feature_matrix()"]
        train_fn["train_fn(symbol, train_data, test_data, ...)"]
        TrainedModel["TrainedModel"]
    end
    
    train_models --> prepare_data
    prepare_data --> lag_prep
    lag_prep --> train_fn
    train_fn --> TrainedModel
    
    style train_models fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    style train_fn fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style TrainedModel fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

### Signature and Arguments of `train_fn`

Depending on whether lag features are enabled and whether the model is pooled, the `train_fn` callable accepts specific positional and keyword arguments:

| Argument | Type | Description |
| :--- | :--- | :--- |
| `symbol` | `str` | Ticker symbol being trained (or a tuple/list of symbols if pooled) |
| `train_data` | `pd.DataFrame` | Historical feature dataframe for the training window |
| `test_data` | `pd.DataFrame` | Feature dataframe for the forward-looking test window |
| `lag_train` *(optional)* | `NDArray` | NumPy ndarray of lagged features aligned with `train_data` when `lags` is configured |
| `lag_test` *(optional)* | `NDArray` | NumPy ndarray of lagged features aligned with `test_data` |

A `train_fn` typically returns either a trained model instance directly, or a tuple `(model_instance, input_cols)` where `input_cols` specifies which dataframe columns the `predict_fn` expects.

Sources: [src/pybroker/model.py:1-2861](), [tests/test_model_timeseries.py:60-72]()

---

## 2. Data Splitting and Walkforward Windows

During walkforward analysis, PyBroker divides the dataset into rolling or expanding training and test windows. 

```mermaid
sequenceDiagram
    participant Strategy as Strategy / Walkforward
    participant Splitter as walkforward_split()
    participant Trainer as ModelTrainer
    participant Cache as Model Cache

    Strategy->>Splitter: Request walkforward windows (train_size, test_size)
    Splitter-->>Strategy: Yield WalkforwardWindow(train_data, test_data)
    Strategy->>Trainer: train_models(windows, indicators)
    Trainer->>Cache: Check ModelCache Key (Symbol, Dates, Config)
    alt Cache Miss
        Trainer->>Trainer: Slice train/test arrays & apply lags
        Trainer->>Trainer: Execute train_fn()
        Trainer->>Cache: Store TrainedModel
    end
    Trainer-->>Strategy: Return dict of TrainedModel instances
```

### Data Slicing Mechanics
1. **Train Window**: Contains historical bars used to fit estimator parameters. If lag features are enabled, leading warmup rows with `NaN` lag values are trimmed using `ModelInput.drop_lag_warmup()` [src/pybroker/model.py:183-216]() to prevent `sklearn` or optimization failures.
2. **Test Window**: Contains subsequent out-of-sample bars on which predictions are generated and strategy logic is executed.

Sources: [src/pybroker/model.py:110-182](), [tests/test_model.py:70-78]()

---

## 3. Pooled Multi-Symbol Models

PyBroker supports pooled training via the `pooled=True` flag in `model()` [src/pybroker/model.py:154-162](). When pooled, a single model instance is trained on aggregated data across all strategy symbols rather than fitting independent models per symbol.

```mermaid
graph LR
    subgraph "Pooled Training"
        sym1["Symbol 1 Data"]
        sym2["Symbol 2 Data"]
        stack["Stack Symbol Blocks"]
        pooled_lag["build_lag_feature_matrix_pooled()"]
        train_pooled["train_fn(symbols, train_data, test_data, ...)"]
    end
    
    sym1 --> stack
    sym2 --> stack
    stack --> pooled_lag
    pooled_lag --> train_pooled
    
    style train_pooled fill:#e1f5fe,stroke:#01579b,stroke-width:2px
```

### Pooled Implementation Details
- **Concatenation**: Feature matrices and indicator values from all symbols are concatenated into contiguous blocks.
- **Lag Warmup Trimming**: Pooled inputs stack one block per symbol, each carrying its own warmup offset. Trimming preserves block boundaries so that leading NaNs per symbol are removed correctly without misaligning symbol segments.
- **Mutual Exclusion**: `per_bar=True` is explicitly disallowed when `pooled=True` [tests/test_model_per_bar.py:27-37]().

Sources: [src/pybroker/model.py:154-162](), [tests/test_model_per_bar.py:27-37]()

---

## 4. Time-Series Models and Lag Features

For time-series models, PyBroker provides built-in lag feature generation via `lags` and `lag_cols` parameters [tests/test_model_timeseries.py:83-89]().

```mermaid
graph TB
    subgraph "Lag Pipeline"
        raw_df["DataFrame (Symbol/Close)"]
        compute_cache["compute_lag_series_cache()"]
        apply_lags["apply_lags_to_model_input()"]
        matrix["lag_features NDArray (shape: n x k)"]
    end
    
    raw_df --> compute_cache
    compute_cache --> apply_lags
    apply_lags --> matrix
    
    style matrix fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

- **Lag Series Cache**: `compute_lag_series_cache()` caches full-history lagged series per symbol [src/pybroker/model.py:69-78]().
- **Matrix Composition**: `build_lag_feature_matrix()` constructs 2D numpy arrays containing current values and requested lag orders [tests/test_model_lags.py:10-17]().
- **Incremental Prediction (`per_bar=True`)**: When `per_bar=True`, models receive incrementally growing feature matrices on each execution bar, enabling real-time stateful forecasting [tests/test_model_per_bar.py:86-118]().

Sources: [src/pybroker/model.py:68-216](), [tests/test_model_timeseries.py:60-174](), [tests/test_model_lags.py:1-199]()

---

## 5. Accessing Predictions in Strategies

During strategy execution, trained models and their predictions are accessed via `ExecContext` methods backed by `PredictionScope` and `ModelInputScope`.

```mermaid
sequenceDiagram
    participant Strategy as ExecContext / Strategy
    participant PredScope as PredictionScope
    participant ModelInput as ModelInputScope
    participant Model as TrainedModel

    Strategy->>PredScope: ctx.preds(model_name, symbol)
    alt Cache Hit
        PredScope-->>Strategy: Return cached prediction array
    else Cache Miss
        PredScope->>ModelInput: fetch_model_input(symbol, model_name)
        ModelInput-->>PredScope: Return ModelInput (DataFrame + lag_features)
        PredScope->>Model: invoke predict_fn(instance, data)
        Model-->>PredScope: Return predictions
        PredScope-->>Strategy: Return prediction array
    end
```

### Context API Reference

- `ctx.model(name)`: Returns the raw trained model instance for the current symbol [src/pybroker/model.py]().
- `ctx.preds(name, symbol=None)`: Returns the array of model predictions for the symbol across the test window [tests/test_model_timeseries.py:48]().
- `ctx.input(name, symbol=None)`: Returns the underlying `pd.DataFrame` feature input supplied to the model [tests/test_model_timeseries.py:79]().

Sources: [src/pybroker/model.py:1-2861](), [tests/test_model_timeseries.py:26-174]()

---

# Page: Model Caching and Pre-trained Models

# Model Caching and Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_backtest.py](benchmarks/bench_backtest.py)
- [benchmarks/bench_data.py](benchmarks/bench_data.py)
- [benchmarks/print_bench_diff.py](benchmarks/print_bench_diff.py)
- [benchmarks/run_numba_trial.py](benchmarks/run_numba_trial.py)
- [src/pybroker/cache.py](src/pybroker/cache.py)
- [src/pybroker/data.py](src/pybroker/data.py)
- [src/pybroker/ext/__init__.py](src/pybroker/ext/__init__.py)
- [src/pybroker/ext/data.py](src/pybroker/ext/data.py)
- [src/pybroker/model.py](src/pybroker/model.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_data.py](tests/test_data.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_lags.py](tests/test_model_lags.py)
- [tests/test_model_timeseries.py](tests/test_model_timeseries.py)

</details>



## Purpose and Scope

This page explains PyBroker's model caching system and pre-trained model loading capabilities. Model caching prevents redundant training by storing trained models on disk, while pre-trained model loading enables using externally trained models without retraining during backtests or walkforward analysis.

For information about defining and training models from scratch, see [Defining Models](#6.1) and [Model Training and Prediction](#6.2).

Sources: [src/pybroker/model.py:1-48](), [src/pybroker/cache.py:1-50]()

---

## Model Caching Overview

Model caching is an optimization mechanism that stores trained models to disk, avoiding expensive retraining operations when the same model is needed again with identical parameters and data ranges. This is particularly valuable in walkforward analysis where models may be trained multiple times on overlapping data windows.

**Key Benefits:**
- Eliminates redundant training operations
- Accelerates backtests and walkforward analysis
- Persists models across Python sessions
- Reduces computational costs for expensive ML models

The caching system is managed through the `StaticScope` singleton, which maintains references to cache instances like `model_cache` via `pybroker.cache`. The model cache is stored as a `diskcache.Cache` instance with an associated namespace string.

Sources: [src/pybroker/scope.py:1-50](), [src/pybroker/cache.py:35-155]()

---

## Cache Key Structure

Model cache keys uniquely identify cached models based on multiple dimensions to ensure proper cache invalidation when inputs change. The cache key structure is defined by `ModelCacheKey`.

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | `str` | Ticker symbol for which model was trained |
| `model_name` | `str` | Name of the model (from `ModelSource.name`) |
| `start_date` | `datetime` | Start date of training data |
| `end_date` | `datetime` | End date of training data |
| `tf_seconds` | `int` | Timeframe in seconds |
| `between_time` | `tuple[str, str]` | Optional time-of-day filter |
| `days` | `tuple[Day]` | Optional day-of-week filter |

The cache key ensures that a cached model is only reused when the symbol, model definition, training date range, timeframe, and filters match.

Sources: [src/pybroker/model.py:18-40](), [src/pybroker/cache.py:156-208]()

Diagram: Cache Key Components and Lookup Flow
```mermaid
graph TB
    subgraph "Cache Key Components"
        Symbol["symbol(\"AAPL\")"]
        ModelName["model_name(\"my_model\")"]
        DateRange["start_date/end_date"]
        Timeframe["tf_seconds(86400)"]
        Filters["between_time/days"]
    end
    
    subgraph "Cache Lookup Process"
        KeyGen["ModelCacheKey"]
        HashKey["repr(cache_key)"]
        CacheLookup["StaticScope.model_cache.get()"]
        Hit["CacheHit"]
        Miss["CacheMiss"]
    end
    
    Symbol --> KeyGen
    ModelName --> KeyGen
    DateRange --> KeyGen
    Timeframe --> KeyGen
    Filters --> KeyGen
    
    KeyGen --> HashKey
    HashKey --> CacheLookup
    CacheLookup -->|Found| Hit
    CacheLookup -->|Not Found| Miss
```
Sources: [src/pybroker/model.py:18-40](), [src/pybroker/cache.py:35-115]()

---

## Cached Model Structure

When a model is cached, it is wrapped to preserve both the trained model instance and metadata about which columns should be used as input features (`input_cols`).

- **`model`**: The actual trained model instance (e.g., a scikit-learn model or custom object with a `predict` method).
- **`input_cols`**: Optional tuple of column names specifying which features the model expects.

Sources: [src/pybroker/model.py:20-30]()

---

## Caching During Training

The model training and caching process coordinates through model mixins and scope managers.

Diagram: Model Training and Cache Flow
```mermaid
flowchart TD
    Start["train_models()"]
    CheckCache["_get_cached_models()"]
    
    CacheHit{"All cached?"}
    ReturnCached["Return cached models"]
    
    PartialCache{"Some cached?"}
    LogPartial["logger.info_loaded_models()"]
    
    TrainLoop["Loop uncached"]
    CheckType{"ModelSource type?"}
    
    TrainModel["ModelTrainer.train_fn()"]
    LoadModel["ModelLoader.load_fn()"]
    
    ParseResult["Parse result"]
    CreateTrainedModel["Create TrainedModel"]
    
    SetCache["_set_cached_model()"]
    
    Complete["Return all models"]
    
    Start --> CheckCache
    CheckCache --> CacheHit
    
    CacheHit -->|Yes| ReturnCached
    CacheHit -->|No| PartialCache
    
    PartialCache -->|Yes| LogPartial
    PartialCache -->|No| TrainLoop
    LogPartial --> TrainLoop
    
    TrainLoop --> CheckType
    CheckType -->|ModelTrainer| TrainModel
    CheckType -->|ModelLoader| LoadModel
    
    TrainModel --> ParseResult
    LoadModel --> ParseResult
    
    ParseResult --> CreateTrainedModel
    CreateTrainedModel --> SetCache
    SetCache --> TrainLoop
    
    TrainLoop -->|All trained| Complete
```
Sources: [src/pybroker/model.py:20-50]()

---

## Pre-trained Models with ModelLoader

The `ModelLoader` class enables using pre-trained models that were trained externally or in a previous session.

### Creating a ModelLoader

Use the `model()` factory function with `pretrained=True`:

```python
from pybroker import model

def load_my_model(symbol, train_start_date, train_end_date):
    model_instance = load_from_disk(f"models/{symbol}_model.pkl")
    input_cols = ["rsi", "macd", "volume"]
    return model_instance, input_cols

my_model = model(
    "my_pretrained_model",
    load_my_model,
    indicators=[rsi_indicator, macd_indicator],
    pretrained=True
)
```

### Load Function Signature

The `load_fn` passed to a `ModelLoader` must accept symbol, start date, and end date parameters, returning either a model instance or a tuple of `(model_instance, input_cols)`.

### ModelLoader vs ModelTrainer

| Aspect | ModelLoader | ModelTrainer |
|--------|-------------|--------------|
| Created with | `pretrained=True` | `pretrained=False` (default) |
| Function signature | `load_fn(symbol, start_date, end_date)` | `train_fn(symbol, train_data, test_data)` |
| Use case | Load pre-existing models | Train new models |

Sources: [src/pybroker/model.py:25-50](), [tests/test_model.py:102-120]()

---

## Cache Management API

PyBroker provides functions to control model caching behavior from `pybroker.cache`:

- `enable_model_cache(namespace, cache_dir)`: Enables model caching with a specific namespace.
- `disable_model_cache()`: Disables model caching.
- `clear_model_cache()`: Clears all cached model entries.

Sources: [src/pybroker/cache.py:1-50](), [tests/test_cache.py:14-25]()

---

## Best Practices

- Enable caching for computationally expensive model training workflows.
- Use descriptive cache namespaces to isolate experiments.
- Clear the model cache when modifying model logic or feature engineering.
- Use `ModelLoader` with `pretrained=True` when working with static, version-controlled model artifacts.

Sources: [src/pybroker/model.py:1-50]()

---

# Page: Time Series Models and Lag Features

# Time Series Models and Lag Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_backtest.py](benchmarks/bench_backtest.py)
- [benchmarks/bench_data.py](benchmarks/bench_data.py)
- [benchmarks/print_bench_diff.py](benchmarks/print_bench_diff.py)
- [benchmarks/run_numba_trial.py](benchmarks/run_numba_trial.py)
- [src/pybroker/model.py](src/pybroker/model.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_lags.py](tests/test_model_lags.py)
- [tests/test_model_per_bar.py](tests/test_model_per_bar.py)
- [tests/test_model_timeseries.py](tests/test_model_timeseries.py)

</details>



## Purpose and Scope
This document details the architecture and implementation of time series model integration and lag feature transformations in PyBroker. It covers the internal representation of lagged data structures via `ModelInput` [src/pybroker/model.py:82-97](), full-history lagging via `LagSeriesCache` [src/pybroker/model.py:68-79](), lag warmup detection and trimming [src/pybroker/model.py:153-197](), high-performance Numba lag kernels, and per-bar incremental prediction mechanisms.

---

## 1. Lag Feature Architecture and Data Flow

When a model is configured with a lag count (`lags > 0`) and target columns (`lag_cols`), PyBroker generates historical lag features that align with the training and testing matrices without altering the primary user-facing feature DataFrame columns. Instead, lag matrices are stored separately as backing `numpy.ndarray` properties on internal `ModelInput` objects [src/pybroker/model.py:82-97]().

```mermaid
graph TD
    "DataFrame" -->|"symbol_history_arrays"| B["compute_lag_series_cache"]
    B -->|"LagSeriesCache"| C["apply_lags_to_model_input"]
    C -->|"ModelInput"| D["ModelInput.lag_features"]
    D --> E["drop_lag_warmup"]
```
*Figure 1: Data flow from raw time-series frames to lagged `ModelInput` matrices.*

Sources: `src/pybroker/model.py:82-97`, `src/pybroker/model.py:68-79`, `tests/test_model_lags.py:73-111`

---

## 2. `LagSeriesCache` and Cache Keys

To prevent redundant slicing and recomputation when extracting multiple lags across symbols and columns, PyBroker utilizes a full-history caching structure.

- `LagSeriesKey`: An immutable dataclass identifying a specific symbol, column, lag depth, and optional timeframe interval [src/pybroker/model.py:68-76]().
- `LagSeriesCache`: A dictionary mapping `LagSeriesKey` instances to cached 1D `numpy.ndarray` buffers containing the full history of lagged values [src/pybroker/model.py:78-78]().

```python
@dataclass(frozen=True)
class LagSeriesKey:
    symbol: str
    column: str
    lag: int
    interval: Optional[str] = None
```
*(See `src/pybroker/model.py:68-76`)*

Sources: `src/pybroker/model.py:68-79`

---

## 3. Warmup Trimming and NaN Handling

Lagged series inherently introduce `NaN` values at the beginning of each symbol history because prior bars do not exist for early indices. Passing these rows to machine learning estimators (such as scikit-learn models) will either raise runtime errors or yield biased predictions.

`ModelInput` implements two primary utilities for managing this warmup period:
- `lag_warmup_len()`: Scans the `lag_features` array to determine how many leading rows contain undefined (`NaN`) values across any feature dimension [src/pybroker/model.py:153-168]().
- `drop_lag_warmup()`: Trims leading rows per symbol block to ensure the training matrix contains only fully defined lag rows [src/pybroker/model.py:183-216]().

```mermaid
graph TD
    A["ModelInput"] -->|"lag_features"| B["ModelInput.lag_warmup_len"]
    B --> C{"Any NaN?"}
    C -->|"Yes"| D["ModelInput.drop_lag_warmup"]
    C -->|"No"| E["Return Original ModelInput"]
    D --> F["Trimmed Matrix"]
```
*Figure 2: Warmup validation and trimming pipeline.*

Sources: `src/pybroker/model.py:153-217`

---

## 4. Numba Lag Kernels and Matrix Construction

Lag feature matrices are constructed using optimized numerical routines. For single-symbol models, `apply_lags_to_model_input` populates the `lag_features` attribute by stacking the base feature column alongside its requested historical lags [tests/test_model_lags.py:84-111](). For pooled multi-symbol models, `build_lag_feature_matrix_pooled` concatenates symbol blocks while preserving individual warmup boundaries.

Sources: `src/pybroker/model.py:1-63`, `tests/test_model_lags.py:73-136`

---

## 5. Per-Bar Incremental Prediction

When `per_bar=True` is specified on a model definition, predictions are evaluated incrementally on a bar-by-bar basis during strategy execution rather than in a single batch over the entire test window [tests/test_model_timeseries.py:27-59](). 

`PredictionScope` interfaces with `ModelInputScope` to supply growing subsets of feature history (via `end_index` slicing) to the model's `predict_fn` [tests/test_model_per_bar.py:50-84](). Incremental results are memoized to ensure that repeated queries for a given bar index return cached evaluations without re-invoking the underlying estimator [tests/test_model_per_bar.py:99-104]().

Sources: `tests/test_model_per_bar.py:1-165`, `tests/test_model_timeseries.py:27-174`

---

# Page: Execution Context

# Execution Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



The Execution Context system provides the interface through which user-defined strategy functions interact with PyBroker's backtesting engine. Context objects encapsulate market data, portfolio state, and order placement capabilities, giving strategies controlled access to the system during per-bar execution [src/pybroker/context.py:1-2]().

This page provides an overview of the context architecture and lifecycle. For detailed API documentation of `ExecContext` methods and properties, see [ExecContext API](#7.1). For information about position sizing with `PosSizeContext`, see [Position Sizing](#7.2). To understand how contexts fit into the overall strategy execution flow, see [Execution Lifecycle](#3.4).

## Context Class Hierarchy

PyBroker provides context classes that serve different roles during strategy execution:

```mermaid
classDiagram
    class BaseContext {
        +StrategyConfig config
        +Portfolio _portfolio
        +ColumnScope _col_scope
        +IndicatorScope _ind_scope
        +ModelInputScope _input_scope
        +PredictionScope _pred_scope
        +PendingOrderScope _pending_order_scope
        +total_equity: Decimal
        +cash: Decimal
        +total_margin: Decimal
        +total_market_value: Decimal
        +win_rate: Decimal
        +loss_rate: Decimal
        +orders() Iterator~Order~
        +trades() Iterator~Trade~
        +positions() Iterator~Position~
        +long_positions() Iterator~Position~
        +short_positions() Iterator~Position~
        +pos() Optional~Position~
        +indicator() NDArray
        +preds() NDArray
        +input() DataFrame
        +model() Any
        +calc_target_shares() Decimal
    }
    
    class ExecContext {
        +str symbol
        +datetime dt
        +NDArray date
        +NDArray open
        +NDArray high
        +NDArray low
        +NDArray close
        +NDArray volume
        +NDArray vwap
        +Mapping session
        +Optional buy_shares
        +Optional sell_shares
        +Optional buy_fill_price
        +Optional sell_fill_price
        +Optional buy_limit_price
        +Optional sell_limit_price
        +Optional hold_bars
        +Optional score
        +Optional stop_loss
        +Optional stop_loss_pct
        +Optional stop_profit
        +Optional stop_profit_pct
        +Optional stop_trailing
        +Optional stop_trailing_pct
        +foreign() BarData
        +sell_all_shares()
        +cover_all_shares()
        +long_pos() Optional~Position~
        +short_pos() Optional~Position~
        +cancel_pending_order() bool
        +cancel_all_pending_orders()
        +cancel_stop() bool
        +cancel_stops()
        +to_result() Optional~ExecResult~
    }
    
    class PosSizeContext {
        +Mapping~str,Mapping~ sessions
        +signals() Iterator~ExecSignal~
        +set_shares() void
    }
    
    class ExecResult {
        +str symbol
        +datetime64 date
        +buy_fill_price
        +sell_fill_price
        +Optional score
        +Optional hold_bars
        +Optional buy_shares
        +Optional buy_limit_price
        +Optional sell_shares
        +Optional sell_timeout_bars
        +Optional long_stops
        +Optional short_stops
        +bool cover
        +Optional pending_order_id
    }
    
    class ExecSignal {
        +int id
        +str symbol
        +Decimal shares
        +Optional score
        +BarData bar_data
        +Literal type
    }
    
    BaseContext <|-- ExecContext
    BaseContext <|-- PosSizeContext
    ExecContext ..> ExecResult : creates
    PosSizeContext ..> ExecSignal : yields
```

**Sources:** [src/pybroker/context.py:62-156](), [src/pybroker/context.py:415-517](), [src/pybroker/context.py:536-1395]()

| Class | Purpose | Used By |
|-------|---------|---------|
| `BaseContext` | Provides common functionality for accessing portfolio state, indicators, model predictions, and positions | All context types inherit from this [src/pybroker/context.py:536-538]() |
| `ExecContext` | Main context for user strategy functions (`exec_fn`), provides bar data access and order placement capabilities | Strategy execution functions, before_exec hooks, after_exec hooks [src/pybroker/context.py:536-540]() |
| `PosSizeContext` | Context for position sizing handlers, provides access to all pending buy/sell signals across symbols | Position sizing handler (`pos_size_handler`) [src/pybroker/context.py:415-419]() |
| `ExecResult` | Data class capturing all signals and configuration set on an `ExecContext` during execution | Internal - returned by `ExecContext.to_result()` [src/pybroker/context.py:63-120]() |
| `ExecSignal` | Represents a single buy or sell signal with associated metadata | Yielded by `PosSizeContext.signals()` [src/pybroker/context.py:393-413]() |

---

## Context Integration in Strategy Execution

The following diagram shows how contexts flow through the per-bar execution loop:

Diagram: Context Flow in Strategy Execution
```mermaid
flowchart TB
    subgraph "Strategy Execution Loop"
        BarLoop["For each bar (date)"]
        
        subgraph "Before Execution Phase"
            CreateBefore["Create BaseContext"]
            CallBefore["Call before_exec_fn(ctx)"]
        end
        
        subgraph "Symbol Execution Phase"
            SymLoop["For each symbol"]
            CreateExec["Create ExecContext for symbol"]
            SetData["set_exec_ctx_data(ctx, date)"]
            CallExec["Call exec_fn(ctx)"]
            ToResult["ctx.to_result() → ExecResult"]
            CollectResults["Collect ExecResults"]
        end
        
        subgraph "After Execution Phase"
            CreateAfter["Create BaseContext"]
            CallAfter["Call after_exec_fn(ctx)"]
        end
        
        subgraph "Position Sizing Phase"
            RankSignals["Rank signals by score"]
            CreatePosSize["Create PosSizeContext"]
            SetPosData["set_pos_size_ctx_data(ctx, buy_results, sell_results)"]
            CallPosSize["Call pos_size_handler(ctx)"]
            GetShares["Retrieve modified shares via ctx._signal_shares"]
        end
        
        subgraph "Order Placement Phase"
            ScheduleOrders["Schedule orders with buy_delay/sell_delay"]
            ExecuteOrders["Portfolio.buy()/sell()"]
        end
        
        BarLoop --> CreateBefore
        CreateBefore --> CallBefore
        CallBefore --> SymLoop
        SymLoop --> CreateExec
        CreateExec --> SetData
        SetData --> CallExec
        CallExec --> ToResult
        ToResult --> CollectResults
        CollectResults --> SymLoop
        SymLoop --> CreateAfter
        CreateAfter --> CallAfter
        CallAfter --> RankSignals
        RankSignals --> CreatePosSize
        CreatePosSize --> SetPosData
        SetPosData --> CallPosSize
        CallPosSize --> GetShares
        GetShares --> ScheduleOrders
        ScheduleOrders --> ExecuteOrders
    end
```

**Sources:** [src/pybroker/strategy.py:1-100](), [src/pybroker/context.py:415-534]()

---

## Data Access Through Contexts

Contexts serve as the primary interface between strategy logic and PyBroker's internal data structures. The following diagram illustrates how contexts access different data sources:

Diagram: Context Data Access Paths
```mermaid
flowchart LR
    subgraph "Context Layer"
        ExecCtx["ExecContext"]
        PosCtx["PosSizeContext"]
    end
    
    subgraph "Scope Layer"
        ColScope["ColumnScope"]
        IndScope["IndicatorScope"]
        InputScope["ModelInputScope"]
        PredScope["PredictionScope"]
        PendingScope["PendingOrderScope"]
    end
    
    subgraph "Portfolio Layer"
        Portfolio["Portfolio"]
        Positions["long_positions/short_positions"]
        Orders["orders deque"]
        Trades["trades deque"]
    end
    
    subgraph "Model Storage"
        TrainedModels["models: Mapping[ModelSymbol, TrainedModel]"]
    end
    
    ExecCtx -->|"fetch(symbol, col, end_index)"| ColScope
    ExecCtx -->|"fetch(symbol, name, end_index)"| IndScope
    ExecCtx -->|"fetch(symbol, model, end_index)"| InputScope
    ExecCtx -->|"fetch(symbol, model, end_index)"| PredScope
    ExecCtx -->|"orders(symbol)"| PendingScope
    ExecCtx -->|"equity, cash, margin"| Portfolio
    ExecCtx -->|"long_pos(), short_pos()"| Positions
    ExecCtx -->|"orders(), trades()"| Orders
    ExecCtx -->|"orders(), trades()"| Trades
    ExecCtx -->|"model(name, symbol)"| TrainedModels
    
    PosCtx -->|"signals() → ExecSignal"| ColScope
    PosCtx -->|"Same access as ExecCtx"| IndScope
    PosCtx -->|"Same access as ExecCtx"| Portfolio
```

**Sources:** [src/pybroker/context.py:58-79](), [src/pybroker/context.py:283-326](), [src/pybroker/context.py:698-765]()

### Data Scope Boundaries

Contexts enforce boundaries on data access:

| Data Type | Access Scope | Notes |
|-----------|--------------|-------|
| Bar Data (OHLCV) | All bars up to current `end_index` | Accessed via `ctx.open`, `ctx.close`, etc. Arrays sorted chronologically [src/pybroker/context.py:683-765]() |
| Indicators | All values up to current bar | Retrieved via `ctx.indicator(name)` [src/pybroker/context.py:767-789]() |
| Model Predictions | All predictions up to current bar | Retrieved via `ctx.preds(model_name)` [src/pybroker/context.py:791-815]() |
| Model Inputs | Feature DataFrame up to current bar | Retrieved via `ctx.input(model_name)` [src/pybroker/context.py:817-826]() |
| Foreign Symbol Data | All bars up to current date | Retrieved via `ctx.foreign(symbol, col)` [src/pybroker/context.py:850-878]() |
| Portfolio State | Current snapshot | `ctx.total_equity`, `ctx.cash`, etc. [src/pybroker/context.py:619-681]() |
| Positions | Currently open positions | `ctx.long_pos()`, `ctx.positions()` [src/pybroker/context.py:328-391]() |
| Orders/Trades | All completed orders/trades | `ctx.orders()`, `ctx.trades()` [src/pybroker/context.py:328-391]() |

**Sources:** [src/pybroker/context.py:328-391](), [src/pybroker/context.py:619-878]()

---

## Child Pages

For detailed information on specific execution context capabilities, refer to the following child pages:

- [ExecContext API](#7.1) — Reference for ExecContext methods and properties: indicators, predictions, positions, scores, target shares, and order placement.
- [Position Sizing](#7.2) — Explain PosSizeContext and position sizing handlers for portfolio-level risk management.

**Sources:** [src/pybroker/context.py:1-2]()

---

# Page: ExecContext API

# ExecContext API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/pybroker-indicator-creator/references/pybroker_context.pyi](skills/pybroker-indicator-creator/references/pybroker_context.pyi)
- [skills/pybroker-indicator-creator/references/pybroker_strategy.pyi](skills/pybroker-indicator-creator/references/pybroker_strategy.pyi)
- [skills/pybroker-indicator-creator/references/pybroker_types.pyi](skills/pybroker-indicator-creator/references/pybroker_types.pyi)
- [skills/pybroker-model-trainer/references/pybroker_context.pyi](skills/pybroker-model-trainer/references/pybroker_context.pyi)
- [skills/pybroker-model-trainer/references/pybroker_strategy.pyi](skills/pybroker-model-trainer/references/pybroker_strategy.pyi)
- [skills/pybroker-model-trainer/references/pybroker_types.pyi](skills/pybroker-model-trainer/references/pybroker_types.pyi)
- [skills/pybroker-strategy-creator/references/pybroker_context.pyi](skills/pybroker-strategy-creator/references/pybroker_context.pyi)
- [skills/pybroker-strategy-creator/references/pybroker_strategy.pyi](skills/pybroker-strategy-creator/references/pybroker_strategy.pyi)
- [skills/pybroker-strategy-creator/references/pybroker_types.pyi](skills/pybroker-strategy-creator/references/pybroker_types.pyi)
- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



The `ExecContext` class (`src/pybroker/context.py`) provides the primary interface through which strategy execution functions (`exec_fn`) interact with market data, portfolio state, and place trading orders. This page documents the properties and methods available on `ExecContext` instances during strategy execution.

For information about position sizing context, see [Position Sizing](#7.2). For general execution lifecycle concepts, see [Execution Lifecycle](#3.4).

Sources: `[src/pybroker/context.py:106-209]()`, `[src/pybroker/strategy.py:43-48]()`

## Overview

An `ExecContext` instance is created for each symbol during each bar of strategy execution and passed to the user's `exec_fn`. It provides:

- Read-only access to current and historical bar data (OHLCV)
- Access to computed indicators and model predictions
- Portfolio state queries (positions, cash, equity, orders, trades)
- Methods to set buy/sell signals and configure stop orders
- Session storage for persisting custom data across bars

The context contains data for the latest completed bar. Orders placed through the context are executed on a future bar according to `StrategyConfig.buy_delay` and `StrategyConfig.sell_delay`.

Sources: `[src/pybroker/context.py:106-209]()`, `[src/pybroker/config.py:44-74]()`

## Context Lifecycle

Diagram: Context Lifecycle from Natural Language to Code Entities (`src/pybroker/strategy.py` and `src/pybroker/context.py`)

```mermaid
sequenceDiagram
    participant Strategy as "Strategy [src/pybroker/strategy.py]"
    participant ExecContext as "ExecContext [src/pybroker/context.py]"
    participant exec_fn as "exec_fn (User Defined)"
    participant Portfolio as "Portfolio [src/pybroker/portfolio.py]"

    Strategy->>ExecContext: "Create instance for symbol"
    Strategy->>ExecContext: "set_exec_ctx_data(date)"
    Note over ExecContext: "Reset order signals & clear cached data"
    
    Strategy->>exec_fn: "Call with ExecContext"
    
    exec_fn->>ExecContext: "Access properties (close, indicators)"
    ExecContext-->>exec_fn: "Return data arrays"
    
    exec_fn->>ExecContext: "Set buy_shares = 100"
    exec_fn->>ExecContext: "Set stop_loss_pct = 2"
    
    exec_fn-->>Strategy: "Return"
    
    Strategy->>ExecContext: "to_result()"
    ExecContext-->>Strategy: "Return ExecResult"
    
    Strategy->>Portfolio: "Schedule order for future bar"
```

Each bar, the `Strategy` creates or reuses an `ExecContext` instance, calls `set_exec_ctx_data()` to reset signals and set the current date, passes it to the user's `exec_fn`, then calls `to_result()` to extract any orders that were set.

Sources: `[src/pybroker/context.py:106-209]`, `[src/pybroker/strategy.py:1-120]`

## Accessing Market Data

### OHLCV Properties

The context exposes read-only properties that return `numpy.ndarray` objects containing historical data up to and including the current bar:

| Property | Type | Description |
|----------|------|-------------|
| `date` | `NDArray[np.datetime64]` | Timestamps of all bars |
| `open` | `NDArray[np.float64]` | Open prices |
| `high` | `NDArray[np.float64]` | High prices |
| `low` | `NDArray[np.float64]` | Low prices |
| `close` | `NDArray[np.float64]` | Close prices |
| `volume` | `NDArray[np.float64]` or `None` | Trading volumes |
| `vwap` | `NDArray[np.float64]` or `None` | Volume-weighted average prices |

Arrays are sorted in ascending chronological order. Access the most recent value with index `[-1]`:

```python
def exec_fn(ctx):
    current_close = ctx.close[-1]
    prev_close = ctx.close[-2]
    if current_close > prev_close:
        ctx.buy_shares = 100
```

Custom data columns registered with `StaticScope.register_custom_cols()` are accessible via attribute access using the column name.

Sources: `[src/pybroker/context.py:106-209]`, `[src/pybroker/scope.py:72-88]`

### Additional Properties

| Property | Type | Description |
|----------|------|-------------|
| `symbol` | `str` | Current ticker symbol |
| `dt` | `datetime` | Current bar's date as Python datetime |
| `bars` | `int` | Number of completed bars (current index) |
| `session` | `MutableMapping` | Dictionary for storing custom data per symbol |

Sources: `[src/pybroker/context.py:106-209]`

### Foreign Symbol Data

To access data for symbols other than the current one:

```python
def exec_fn(ctx):
    # Get all bar data for SPY
    spy_data = ctx.foreign('SPY')
    spy_close = spy_data.close[-1]
    
    # Or access specific column
    spy_close = ctx.foreign('SPY', 'close')[-1]
```

The `foreign()` method returns a `BarData` object when `col` is `None`, or a `numpy.ndarray` for a specific column. The data is cached within each bar to avoid repeated fetches.

Sources: `[src/pybroker/context.py:106-209]`, `[src/pybroker/common.py:16-41]`

## Portfolio State Access

### Cash and Equity

| Property | Type | Description |
|----------|------|-------------|
| `cash` | `Decimal` | Available cash in portfolio |
| `total_equity` | `Decimal` | Total equity (cash + positions value) |
| `total_margin` | `Decimal` | Total margin held |
| `total_market_value` | `Decimal` | Market value (cash + long positions + short P&L) |
| `win_rate` | `Decimal` | Running win rate of closed trades |
| `loss_rate` | `Decimal` | Running loss rate of closed trades |

Sources: `[src/pybroker/context.py:106-209]`, `[src/pybroker/portfolio.py:64-71]`

### Position Queries

Diagram: Position Query Routing in Code Entity Space (`ExecContext` to `Position`)

```mermaid
graph LR
    ExecContext["ExecContext [src/pybroker/context.py]"]
    
    ExecContext -->|"long_pos(symbol)"| LongPos["Position (Long) or None"]
    ExecContext -->|"short_pos(symbol)"| ShortPos["Position (Short) or None"]
    ExecContext -->|"positions(symbol, type)"| PosIter["Iterator[Position]"]
    ExecContext -->|"long_positions(symbol)"| LongIter["Iterator[Position]"]
    ExecContext -->|"short_positions(symbol)"| ShortIter["Iterator[Position]"]
    
    LongPos -.->|"Position.shares<br/>Position.entries<br/>Position.type"| PosData["Position Class [src/pybroker/portfolio.py]"]
    ShortPos -.-> PosData
    PosIter -.-> PosData
    LongIter -.-> PosData
    ShortIter -.-> PosData
```

Methods for querying positions:

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `long_pos()` | `symbol: Optional[str]` | `Position` or `None` | Get current long position (defaults to context symbol) |
| `short_pos()` | `symbol: Optional[str]` | `Position` or `None` | Get current short position (defaults to context symbol) |
| `positions()` | `symbol: Optional[str]`<br/>`pos_type: Optional[Literal["long", "short"]]` | `Iterator[Position]` | Get all positions, optionally filtered |
| `long_positions()` | `symbol: Optional[str]` | `Iterator[Position]` | Get all long positions |
| `short_positions()` | `symbol: Optional[str]` | `Iterator[Position]` | Get all short positions |

When `symbol` is `None`, the context's current symbol is used. When querying without a symbol filter, positions for all symbols are returned.

Sources: `[src/pybroker/context.py:106-209]`, `[src/pybroker/portfolio.py:201-215]`

### Order and Trade History

```python
def exec_fn(ctx):
    # Iterate over all filled orders
    for order in ctx.orders():
        print(f"{order.symbol}: {order.type} {order.shares} @ {order.fill_price}")
    
    # Iterate over completed trades
    for trade in ctx.trades():
        print(f"{trade.symbol}: PnL={trade.pnl}, Return={trade.return_pct}%")
    
    # Check pending orders
    for pending_order in ctx.pending_orders():
        print(f"Pending: {pending_order.symbol} on {pending_order.date}")
```

| Method | Returns | Description |
|--------|---------|-------------|
| `orders()` | `Iterator[Order]` | All filled orders in chronological order |
| `trades()` | `Iterator[Trade]` | All completed trades in chronological order |
| `pending_orders()` | `Iterator[PendingOrder]` | Orders scheduled but not yet filled |

Sources: `[src/pybroker/context.py:106-209]`, `[src/pybroker/portfolio.py:64-71]`

## Placing Orders

### Buy and Sell Signals

To place orders, set the appropriate attributes on the context:

| Attribute | Type | Description |
|-----------|------|-------------|
| `buy_shares` | `int`, `float`, or `Decimal` | Number of shares to buy (open long position) |
| `buy_fill_price` | `int`, `float`, `Decimal`, `PriceType`, or `Callable` | Price at which to fill buy order |
| `buy_limit_price` | `int`, `float`, or `Decimal` | Limit price for buy order (order rejected if fill price > limit) |
| `sell_shares` | `int`, `float`, or `Decimal` | Number of shares to sell (open short position) |
| `sell_fill_price` | `int`, `float`, `Decimal`, `PriceType`, or `Callable` | Price at which to fill sell order |
| `sell_limit_price` | `int`, `float`, or `Decimal` | Limit price for sell order (order rejected if fill price < limit) |

**Default fill prices:** If not specified, `buy_fill_price` and `sell_fill_price` default to `PriceType.MIDDLE` (average of high and low).

Sources: `[src/pybroker/context.py:63-156]`, `[src/pybroker/context.py:106-209]`

### Covering Short Positions

The `cover_` prefix provides aliases for buy attributes that signal the buy order should be placed before any sell orders (useful when closing a short position before opening a new one):

| Attribute | Alias For | Description |
|-----------|-----------|-------------|
| `cover_shares` | `buy_shares` | Number of shares to buy to cover short |
| `cover_fill_price` | `buy_fill_price` | Fill price for cover order |
| `cover_limit_price` | `buy_limit_price` | Limit price for cover order |

Setting any `cover_` attribute sets the corresponding `buy_` attribute and marks the order for priority placement.

Sources: `[src/pybroker/context.py:106-209]`

### Closing Positions

Convenience methods for liquidating entire positions:

```python
def exec_fn(ctx):
    # Exit long position completely
    if ctx.long_pos() and some_exit_condition:
        ctx.sell_all_shares()
    
    # Exit short position completely
    if ctx.short_pos() and some_exit_condition:
        ctx.cover_all_shares()
```

| Method | Description |
|--------|-------------|
| `sell_all_shares()` | Sets `sell_shares` to the current long position size for the symbol |
| `cover_all_shares()` | Sets `buy_shares` to the current short position size for the symbol |

Sources: `[src/pybroker/context.py:106-209]`

### Ranking and Scoring

```python
def exec_fn(ctx):
    signal_strength = calculate_some_metric(ctx)
    ctx.buy_shares = 100
    ctx.long_score = signal_strength  # Higher scores get priority
```

The `long_score` and `short_score` attributes rank signals when position limits are set. Orders are placed for symbols with the highest scores. Long and short signals are ranked separately.

Sources: `[src/pybroker/context.py:63-156]`, `[src/pybroker/context.py:106-209]`

### Hold Period

```python
def exec_fn(ctx):
    ctx.buy_shares = 100
    ctx.hold_bars = 10  # Automatically exit after 10 bars
```

Setting `hold_bars` creates a `BAR` stop that automatically liquidates the position after the specified number of bars.

Sources: `[src/pybroker/context.py:63-156]`, `[src/pybroker/context.py:106-209]`

## Stop Orders

Stop orders are attached to new positions when buy or sell signals are placed. Multiple stop types can be configured simultaneously (`stop_loss`, `stop_profit`, `stop_trailing`).

Sources: `[src/pybroker/context.py:106-209]`, `[src/pybroker/portfolio.py:79-116]`

## Accessing Indicators and Predictions

### Indicators

```python
def exec_fn(ctx):
    rsi = ctx.indicator('rsi_14')
    if rsi[-1] < 30:
        ctx.buy_shares = 100
```

The `indicator()` method returns a `numpy.ndarray` containing indicator values for all bars up to the current one, sorted chronologically.

Sources: `[src/pybroker/context.py:106-209]`, `[src/pybroker/indicator.py:52-56]`

### Model Predictions

```python
def exec_fn(ctx):
    predictions = ctx.preds('price_model')
    if predictions[-1] > buy_threshold:
        ctx.buy_shares = 100
```

The `preds()` method returns a `numpy.ndarray` containing model predictions for all bars up to the current one.

Sources: `[src/pybroker/context.py:106-209]`, `[src/pybroker/model.py:57-63]`

## Utility Methods

### Target Share Calculation

```python
def exec_fn(ctx):
    target_shares = ctx.calc_target_shares(
        target_size=0.1,
        price=ctx.close[-1]
    )
    ctx.buy_shares = target_shares
```

The `calc_target_shares()` method calculates the number of shares for a given allocation percentage of portfolio equity.

Sources: `[src/pybroker/context.py:106-209]`

### Session Storage

The `session` attribute provides a mutable dictionary for storing custom data that persists across bars within a symbol's execution.

Sources: `[src/pybroker/context.py:106-209]`

---

# Page: Position Sizing

# Position Sizing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



Position sizing is a portfolio-level risk management mechanism that allows users to dynamically adjust the number of shares to trade across all buy and sell signals before orders are placed. This enables strategies such as equal-weight allocation, risk parity, maximum diversification, and other portfolio construction techniques.

Position sizing operates after individual strategy executions generate signals but before those signals are converted to orders. For information about individual strategy execution logic, see the execution context system. For information about how orders are executed and positions are managed, see portfolio management.

Sources: [src/pybroker/strategy.py:1030-1041](), [src/pybroker/context.py:415-517]()

---

## Overview

Position sizing in PyBroker provides centralized control over share quantities across all trading signals. Instead of each execution setting final share counts independently, a position size handler can view all pending buy and sell signals and adjust their share quantities according to portfolio-level constraints or allocation strategies.

Key characteristics:
- Executes once per bar after all strategy executions complete
- Has access to all buy and sell signals across symbols
- Can modify share quantities for any signal
- Respects `max_long_positions` and `max_short_positions` configuration
- Integrates with scoring/ranking when position limits are set

Sources: [src/pybroker/strategy.py:1030-1041](), [src/pybroker/context.py:415-517]()

---

## Setting a Position Size Handler

A position size handler is registered with a `Strategy` instance using the `set_pos_size_handler` method:

```python
def my_pos_size_handler(ctx: PosSizeContext):
    # Adjust share quantities for signals
    pass

strategy = Strategy(data_source, start_date, end_date)
strategy.set_pos_size_handler(my_pos_size_handler)
```

The handler function receives a `PosSizeContext` instance and returns nothing. Modifications are made by calling methods on the context object.

Sources: [src/pybroker/strategy.py:1030-1041]()

---

## PosSizeContext

The `PosSizeContext` class extends `BaseContext` and provides access to all pending trading signals and portfolio state. It is passed to the position size handler function.

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `config` | `StrategyConfig` | Strategy configuration including position limits |
| `sessions` | `Mapping[str, Mapping]` | Custom session data for all symbols |
| `total_equity` | `Decimal` | Total portfolio equity |
| `cash` | `Decimal` | Available cash |
| `total_margin` | `Decimal` | Total margin held |
| `total_market_value` | `Decimal` | Total market value |

### Core Methods

#### `signals(signal_type=None) -> Iterator[ExecSignal]`

Returns an iterator of `ExecSignal` objects representing pending buy and sell signals. Each signal contains:

- `id`: Unique identifier for the signal (used with `set_shares`)
- `symbol`: Ticker symbol
- `shares`: Current number of shares (before modification)
- `score`: Score assigned by strategy execution (if any)
- `bar_data`: Current bar data for the symbol
- `type`: Either `"buy"` or `"sell"`

The `signal_type` parameter filters signals to `"buy"` or `"sell"`. If `None`, all signals are returned.

When `max_long_positions` or `max_short_positions` are configured, only the top-ranked signals (by score) up to the limit are included.

#### `set_shares(signal, shares)`

Sets the number of shares for a specific signal using `PosSizeContext.set_shares`.

Sources: [src/pybroker/context.py:415-517]()

---

## Position Sizing Workflow

Title: "Position Sizing Execution Flow and Code Entity Mapping"

```mermaid
flowchart TD
    Start["BarLoopIteration"] --> ExecStrat["Strategy.backtest_executions"]
    ExecStrat --> CollectSignals["Collect ExecResult items"]
    CollectSignals --> HasLimit{"Config.max_long_positions check"}
    
    HasLimit -->|Yes| SortSignals["_sort_by_score sorting"]
    HasLimit -->|No| HasHandler
    SortSignals --> TruncateSignals["Truncate to limits"]
    TruncateSignals --> HasHandler
    
    HasHandler{"Strategy._set_pos_sizes check"}
    HasHandler -->|No| ScheduleOrders
    HasHandler -->|Yes| CreateContext["PosSizeContext instantiation"]
    
    CreateContext --> InvokeHandler["Invoke pos_size_handler(pos_ctx)"]
    InvokeHandler --> ModifyShares["PosSizeContext.set_shares()"]
    ModifyShares --> ApplyChanges["Update ExecResult share attributes"]
    ApplyChanges --> ScheduleOrders["Portfolio order placement"]
    
    ScheduleOrders --> PlaceOrders["Schedule orders on date"]
    PlaceOrders --> End["Next bar"]
```

Sources: [src/pybroker/strategy.py:243-392](), [src/pybroker/context.py:415-517]()

---

## Integration with Strategy Execution

Position sizing occurs in the `BacktestMixin.backtest_executions` method after individual strategy functions have executed but before orders are scheduled.

### Signal Collection

As strategy executions complete, their results are collected into buy and sell queues (`deque[ExecResult]`).

### Sorting by Score

When position limits are configured, signals are sorted by score before truncation via `_sort_by_score`.

### Handler Invocation

The position size handler is invoked through `BacktestMixin._set_pos_sizes`.

Sources: [src/pybroker/strategy.py:238-392]()

---

## Handler Implementation Details

Title: "Position Sizing Handler Sequence and Code Interactions"

```mermaid
sequenceDiagram
    participant BM as BacktestMixin
    participant PSC as PosSizeContext
    participant Handler as pos_size_handler
    participant Results as ExecResult

    BM->>PSC: set_pos_size_ctx_data(ctx, buy_results, sell_results)
    Note over PSC: Clears internal signal state<br/>Sets _buy_results, _sell_results
    
    BM->>Handler: pos_size_handler(pos_ctx)
    
    loop For each signal
        Handler->>PSC: signals()
        PSC-->>Handler: ExecSignal iterator
        Handler->>PSC: set_shares(signal, new_shares)
        Note over PSC: Stores in _signal_shares[signal.id]
    end
    
    BM->>PSC: Read _signal_shares
    
    loop For each modified signal
        BM->>Results: Update buy_shares or sell_shares
        Note over Results: Converts to Decimal via to_decimal()
    end
```

The `BacktestMixin._set_pos_sizes` method validates signal IDs and applies modifications according to bounds checks.

Sources: [src/pybroker/strategy.py:427-461](), [src/pybroker/context.py:519-533]()

---

## Data Access in Position Size Handler

The `PosSizeContext` provides data access properties for portfolio state, indicators, predictions, and custom session records across all registered symbols.

Sources: [src/pybroker/context.py:51-326]()

---

## Common Position Sizing Strategies

Strategies such as equal weight allocation, fixed dollar amounts, and volatility-adjusted risk parity can be implemented by iterating over `ctx.signals()` and invoking `ctx.set_shares()`.

Sources: [tests/test_strategy.py:147-153]()

---

## Execution Order: Cover, Buy, Sell

Position sizing applies to three categories of signals in strict order:
1. **Cover signals**: Buy orders closing short positions (`ctx.cover_shares`)
2. **Buy signals**: Buy orders opening long positions (`ctx.buy_shares`)
3. **Sell signals**: Sell orders opening short positions (`ctx.sell_shares`)

Sources: [src/pybroker/strategy.py:275-288](), [src/pybroker/context.py:389]()

---

## Position Limits and Scoring

Signals are sorted descending by score and truncated to `max_long_positions` or `max_short_positions` before being exposed to `PosSizeContext.signals()`.

Sources: [src/pybroker/strategy.py:263-274](), [src/pybroker/context.py:455-510]()

---

## Error Handling

The position sizing system validates signal ID ranges, ensures `buy_shares` or `sell_shares` are non-null when expected, and raises `ValueError` on invalid configurations or inputs.

Sources: [src/pybroker/strategy.py:438-461](), [src/pybroker/context.py:468-494]()

---

## Testing Position Sizing

The test suite validates basic handler invocation, cover signal handling, and session data access within `test_strategy.py` and `test_context.py`.

Sources: [tests/test_strategy.py:147-309](), [tests/test_context.py:897-999]()

---

## Implementation Notes

Share quantities are stored internally as `Decimal` instances via `to_decimal()`, and contexts are reused across backtest bars with state updated via `set_pos_size_ctx_data`.

Sources: [src/pybroker/strategy.py:223-235](), [src/pybroker/strategy.py:427-461]()

---

# Page: Portfolio Management

# Portfolio Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



## Purpose and Scope

This document provides a high-level overview of PyBroker's portfolio management system, which handles order execution, position tracking, cash management, fee calculations, slippage models, and leverage accounting during strategy backtesting. The `Portfolio` class serves as the central orchestration engine for managing capital and positions.

For detailed technical implementations and deep dives, refer to the child pages:
- **Orders and Positions**: See [Orders and Positions](#8.1) for order types (market/limit/stop), position tracking (long/short), entries, FIFO accounting, and the trade lifecycle.
- **Stop Orders**: See [Stop Orders](#8.2) for the stop order system (`BAR`, `LOSS`, `PROFIT`, `TRAILING`), exit conditions, and limit prices.
- **Portfolio State Tracking**: See [Portfolio State Tracking](#8.3) for `PortfolioBar` and `PositionBar` snapshots, MAE/MFE tracking, and cash/equity calculations.
- **Fees and Slippage**: See [Fees and Slippage](#8.4) for fee calculation modes, `FeeInfo`, and slippage models (`FixedSlippageModel`, `VolumeSlippageModel`, `VolatilitySlippageModel`, `SlippageContext`).
- **Margin and Leverage**: See [Margin and Leverage](#8.5) for margin loans, buying power, interest accrual, and leverage-aware target share calculations.

Sources: [src/pybroker/portfolio.py:1-422]()

---

## Portfolio Core Architecture

The portfolio management system centers around the `Portfolio` class, which interacts with `Position`, `Entry`, `Order`, and `Trade` data structures to maintain accurate accounting throughout backtesting.

Title: "Portfolio Management Code Entity Architecture"
```mermaid
graph TB
    subgraph "Portfolio Engine"
        Portfolio["Portfolio"]
    end
    
    subgraph "Holdings & Queues"
        LongPositions["long_positions<br/>dict[str, Position]"]
        ShortPositions["short_positions<br/>dict[str, Position]"]
        Orders["orders<br/>deque[Order]"]
        Trades["trades<br/>deque[Trade]"]
    end
    
    subgraph "Position & Entry Components"
        Position["Position<br/>- symbol: str<br/>- shares: Decimal<br/>- type: str<br/>- entries: deque[Entry]"]
        Entry["Entry<br/>- id: int<br/>- shares: Decimal<br/>- price: Decimal<br/>- mae: Decimal<br/>- mfe: Decimal<br/>- stops: list[Stop]"]
        Stop["Stop<br/>- id: int<br/>- stop_type: StopType<br/>- percent: Decimal<br/>- points: Decimal<br/>- bars: int"]
    end

    Portfolio --> LongPositions
    Portfolio --> ShortPositions
    Portfolio --> Orders
    Portfolio --> Trades
    
    LongPositions --> Position
    ShortPositions --> Position
    Position --> Entry
    Entry --> Stop
```

Sources: [src/pybroker/portfolio.py:79-245](), [src/pybroker/portfolio.py:334-422]()

---

## Orders and Positions

PyBroker tracks long and short positions separately using FIFO (First-In-First-Out) accounting [src/pybroker/portfolio.py:152-180](). When buy or sell executions occur, the `Portfolio` class validates cash or margin constraints, creates `Order` records, and updates `Position` instances containing `Entry` objects [src/pybroker/portfolio.py:605-827]().

For detailed information on order creation, execution semantics, FIFO queue management, and the trade lifecycle, see [Orders and Positions](#8.1).

Sources: [src/pybroker/portfolio.py:152-245](), [src/pybroker/portfolio.py:605-827]()

---

## Stop Orders

Stop orders are attached directly to individual `Entry` objects [src/pybroker/portfolio.py:175]() and are evaluated on every bar via `Portfolio.check_stops()` [src/pybroker/portfolio.py:1131-1151](). PyBroker supports multiple stop types including time-based (`BAR`), absolute or percentage adverse price movement (`LOSS`), favorable price targets (`PROFIT`), and dynamic tracking (`TRAILING`).

Title: "Stop Order Evaluation Workflow"
```mermaid
graph TD
    CheckStops["Portfolio.check_stops()"]
    IterateEntries["Iterate Position Entries"]
    EvaluateStops["Evaluate Stop Conditions"]
    Triggered{"Stop Triggered?"}
    ExitPosition["Exit Position / Close Entry"]
    RecordTrade["Generate Trade Record"]
    
    CheckStops --> IterateEntries
    IterateEntries --> EvaluateStops
    EvaluateStops --> Triggered
    Triggered -->|Yes| ExitPosition
    Triggered -->|No| IterateEntries
    ExitPosition --> RecordTrade
```

For detailed specifications on stop triggers, limit fill prices, and per-bar recording, see [Stop Orders](#8.2).

Sources: [src/pybroker/portfolio.py:79-152](), [src/pybroker/portfolio.py:1131-1311]()

---

## Portfolio State Tracking

Throughout a backtest, the portfolio records historical performance and risk metrics via `PortfolioBar` and `PositionBar` snapshots [src/pybroker/portfolio.py:975-1065](). This includes tracking Maximum Adverse Excursion (MAE) and Maximum Favorable Excursion (MFE) for open entries, alongside cash, equity, market value, and unrealized profit-and-loss calculations.

For details on state snapshot generation, metric formulas, and MAE/MFE tracking, see [Portfolio State Tracking](#8.3).

Sources: [src/pybroker/portfolio.py:377-421](), [src/pybroker/portfolio.py:975-1065]()

---

## Fees and Slippage

Execution costs are managed via configurable fee modes (`FeeMode`) and fee amounts encapsulated in `FeeInfo` [src/pybroker/common.py:17-18](). Additionally, realistic execution prices can be modeled using pluggable slippage classes such as `FixedSlippageModel`, `VolumeSlippageModel`, and `VolatilitySlippageModel` accessed through `SlippageContext` [src/pybroker/slippage.py:101-107]().

For details on fee structures, calculation modes, and custom slippage implementations, see [Fees and Slippage](#8.4).

Sources: [src/pybroker/portfolio.py:350-375](), [src/pybroker/slippage.py:101-107]()

---

## Margin and Leverage

PyBroker supports margin trading, borrowing costs, buying power checks, and leverage-aware position sizing [src/pybroker/portfolio.py:350-422](). When trading with leverage exceeding 1.0, the portfolio calculates margin requirements for short and long positions, accruing interest and enforcing leverage limits during target share calculations.

For details on leverage mechanics, margin calculations, and buying power limits, see [Margin and Leverage](#8.5).

Sources: [src/pybroker/portfolio.py:350-422]()

---

# Page: Orders and Positions

# Orders and Positions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



This page details how orders are executed and positions are managed in PyBroker, including the structure of orders, how positions are created and maintained, FIFO accounting, and the trade lifecycle. For information about risk management with stops and slippage, see [Stop Orders](#8.2) and [Fees and Slippage](#8.4).

Sources: [src/pybroker/portfolio.py:1-2134]()

## Overview

PyBroker's portfolio system (`Portfolio`) tracks positions (`Position`, `Entry`), orders (`Order`), and trades (`Trade`) throughout a strategy's execution. The process begins when a strategy generates buy or sell signals via `ExecContext`, which are converted to orders. When orders are filled, they create or modify positions in the portfolio. Positions can later be closed through subsequent orders, creating completed trades using FIFO accounting.

Sources: [src/pybroker/portfolio.py:334-427]()

## Class Structure

The portfolio system is built around several key classes defined in `pybroker.portfolio`:

Title: Portfolio and Order Class Hierarchy
```mermaid
classDiagram
    class Portfolio {
        +Decimal cash
        +dict[str, Position] long_positions
        +dict[str, Position] short_positions
        +deque[Order] orders
        +deque[Trade] trades
        +buy(np.datetime64 date, str symbol, Decimal shares, _BarStopFillPrice fill_price, Optional[Decimal] limit_price, Optional[Iterable[Stop]] stops) Order
        +sell(np.datetime64 date, str symbol, Decimal shares, _BarStopFillPrice fill_price, Optional[Decimal] limit_price, Optional[Iterable[Stop]] stops) Order
        +exit_position(np.datetime64 date, str symbol, _BarStopFillPrice buy_fill_price, _BarStopFillPrice sell_fill_price, Optional[Literal["long", "short"]] pos_type) Optional[Order]
        +check_stops(np.datetime64 date, BarData bar) list[Order]
        +capture_bar(np.datetime64 date, BarData bar) void
        +_cover(np.datetime64 date, str symbol, Decimal shares, Decimal fill_price, Optional[Decimal] limit_price) Optional[Order]
        +_long(np.datetime64 date, str symbol, Decimal shares, Decimal fill_price, Optional[Decimal] limit_price, Optional[Iterable[Stop]] stops) Order
        +_short(np.datetime64 date, str symbol, Decimal shares, Decimal fill_price, Optional[Decimal] limit_price, Optional[Iterable[Stop]] stops) Order
        +_sell_existing(np.datetime64 date, str symbol, Decimal shares, Decimal fill_price, Optional[Decimal] limit_price) Optional[Order]
    }
    
    class Position {
        +str symbol
        +Decimal shares
        +Literal["long", "short"] type
        +Decimal close
        +Decimal equity
        +Decimal market_value
        +Decimal margin
        +Decimal pnl
        +deque[Entry] entries
        +int bars
    }
    
    class Entry {
        +int id
        +np.datetime64 date
        +str symbol
        +Decimal shares
        +Decimal price
        +Literal["long", "short"] type
        +int bars
        +int sym_bars
        +list[Stop] stops
        +Decimal mae
        +Decimal mfe
    }
    
    class Stop {
        +int id
        +str symbol
        +StopType stop_type
        +Literal["long", "short"] pos_type
        +Optional[Decimal] percent
        +Optional[Decimal] points
        +Optional[int] bars
        +Optional[Any] fill_price
        +Optional[Decimal] limit_price
        +Optional[PriceType] exit_price
    }
    
    class Order {
        +int id
        +Literal["buy", "sell"] type
        +str symbol
        +np.datetime64 date
        +Optional[np.datetime64] created
        +str order_type
        +Optional[str] intent
        +Decimal shares
        +Optional[Decimal] limit_price
        +Decimal market_price
        +Decimal fill_price
        +Decimal fees
    }
    
    class Trade {
        +int id
        +Literal["long", "short"] type
        +str symbol
        +np.datetime64 entry_date
        +np.datetime64 exit_date
        +Decimal entry
        +Decimal exit
        +Decimal shares
        +Decimal pnl
        +Decimal return_pct
        +Decimal agg_pnl
        +int bars
        +Decimal pnl_per_bar
        +Optional[str] stop
        +Decimal mae
        +Decimal mfe
    }
    
    Portfolio "1" --> "*" Position : "long_positions / short_positions"
    Position "1" --> "*" Entry : "entries"
    Entry "1" --> "*" Stop : "stops"
    Portfolio "1" --> "*" Order : "orders"
    Portfolio "1" --> "*" Trade : "trades"
```

Sources: [src/pybroker/portfolio.py:41-220](), [src/pybroker/portfolio.py:334-427]()

## Orders

Orders represent buy or sell instructions that have been filled. PyBroker models orders via the `Order` class.

### Order Properties

The `Order` class contains the following attributes:

| Property | Type | Description |
|----------|------|-------------|
| `id` | `int` | Unique identifier |
| `type` | `Literal["buy", "sell"]` | Type of order |
| `symbol` | `str` | Ticker symbol |
| `date` | `np.datetime64` | Date order was filled |
| `created` | `Optional[np.datetime64]` | Creation date for pending orders |
| `order_type` | `str` | Order execution type (e.g., `"market"`, `"limit"`) |
| `intent` | `Optional[str]` | Order intent (e.g., `"buy_to_open"`, `"buy_to_close"`) |
| `shares` | `Decimal` | Number of shares |
| `limit_price` | `Optional[Decimal]` | Limit price (if used) |
| `market_price` | `Decimal` | Market price at execution |
| `fill_price` | `Decimal` | Price order was filled at |
| `fees` | `Decimal` | Brokerage fees |

Sources: [src/pybroker/portfolio.py:223-280]()

### Placing Orders

Orders are placed through `Portfolio` methods such as `Portfolio.buy()` and `Portfolio.sell()`.

Title: Order Placement and Execution Code Mapping
```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        BP["Buy Order Processing"] --> BC["Cover existing short or open long"]
        SP["Sell Order Processing"] --> SC["Close existing long or open short"]
    end

    subgraph CodeSpace["Code Entity Space"]
        BP --> PortfolioBuy["Portfolio.buy() [src/pybroker/portfolio.py:610]"]
        PortfolioBuy --> VerifyInput["Portfolio._verify_input()"]
        VerifyInput --> LimitCheck{"Limit Price Check"}
        LimitCheck -->|"Passes"| CoverMethod["Portfolio._cover() [src/pybroker/portfolio.py:691]"]
        CoverMethod --> LongMethod["Portfolio._long() [src/pybroker/portfolio.py:731]"]
        LongMethod --> AddOrder["Portfolio._add_order()"]

        SP --> PortfolioSell["Portfolio.sell() [src/pybroker/portfolio.py:783]"]
        PortfolioSell --> VerifySell["Portfolio._verify_input()"]
        VerifySell --> SellLimitCheck{"Limit Price Check"}
        SellLimitCheck -->|"Passes"| SellExisting["Portfolio._sell_existing() [src/pybroker/portfolio.py:834]"]
        SellExisting --> ShortMethod["Portfolio._short() [src/pybroker/portfolio.py:926]"]
        ShortMethod --> AddOrderSell["Portfolio._add_order()"]
    end
```

Sources: [src/pybroker/portfolio.py:610-690](), [src/pybroker/portfolio.py:783-832]()

## Positions

Positions represent open holdings in a portfolio (`Position`). PyBroker maintains separate dictionaries for long (`Portfolio.long_positions`) and short (`Portfolio.short_positions`) positions, both keyed by symbol.

### Position Properties

The `Position` class contains:

| Property | Type | Description |
|----------|------|-------------|
| `symbol` | `str` | Ticker symbol |
| `shares` | `Decimal` | Total shares in position |
| `type` | `Literal["long", "short"]` | Type of position |
| `close` | `Decimal` | Last close price |
| `equity` | `Decimal` | Equity in the position |
| `market_value` | `Decimal` | Market value of position |
| `margin` | `Decimal` | Amount of margin in position |
| `pnl` | `Decimal` | Unrealized profit/loss |
| `entries` | `deque[Entry]` | Queue of position entries (FIFO) |
| `bars` | `int` | Number of bars since position opened |

Sources: [src/pybroker/portfolio.py:153-210]()

### Position Entries and FIFO Accounting

Each `Position` contains a `deque` of `Entry` objects. When multiple buy (or sell for short) orders occur for the same symbol without closing the position, new `Entry` instances are appended. When closing a position partially or fully, PyBroker uses **FIFO (First-In, First-Out)** accounting: entries at the front of `position.entries` are closed first.

Title: FIFO Position Entry Processing
```mermaid
flowchart TD
    subgraph PositionStructure["Position and Entry Queue"]
        P1["Position (SPY, long)"] --> E1["Entry #1: 100 shares @ $400"]
        P1 --> E2["Entry #2: 50 shares @ $405"]
        P1 --> E3["Entry #3: 75 shares @ $410"]
    end

    subgraph FIFOExit["FIFO Exit Processing"]
        ExitCall["Sell order closes 120 shares"] --> CloseE1["Close Entry #1 (100 shares)"]
        CloseE1 --> Remainder["Remaining 20 shares to close"]
        Remainder --> CloseE2["Partially close Entry #2 (20 of 50 shares)"]
        CloseE2 --> UpdatedE2["Entry #2 updated: 30 shares remaining"]
    end
```

Sources: [src/pybroker/portfolio.py:116-192](), [src/pybroker/portfolio.py:520-590]()

## Trade Lifecycle

When positions or portions of positions are closed, PyBroker automatically creates `Trade` objects (`Trade`) recording the completed transaction.

Title: Trade Lifecycle and Metrics Calculation
```mermaid
sequenceDiagram
    participant Strategy as "Strategy"
    participant Portfolio as "Portfolio"
    participant Position as "Position"
    participant Trade as "Trade"

    Strategy->>Portfolio: buy() / sell() / exit_position()
    Portfolio->>Position: Match against entries (FIFO)
    Position->>Portfolio: Return closed shares & entry price
    Portfolio->>Portfolio: Calculate PnL, return %, MAE, MFE
    Portfolio->>Trade: Instantiate Trade object [src/pybroker/portfolio.py:182]
    Portfolio->>Portfolio: Append to portfolio.trades deque
    Portfolio->>Portfolio: Update win/loss metrics & cash
```

Sources: [src/pybroker/portfolio.py:182-220](), [src/pybroker/portfolio.py:520-562]()

## Stop Management

The `Portfolio` class manages stop orders via `Portfolio.check_stops()`, evaluating all active stops on each bar and triggering exits when conditions are met.

Supported stop types (`StopType`):
- **`BAR`**: Triggers after a specified number of bars (`sym_bars`).
- **`LOSS`**: Stop loss at a percentage or point amount from entry.
- **`PROFIT`**: Take profit at a percentage or point amount from entry.
- **`TRAILING`**: Trailing stop adjusting with favorable price movement.

Sources: [src/pybroker/portfolio.py:1136-1317](), [src/pybroker/common.py:129-142]()

## Position Sizing and Restrictions

PyBroker supports several mechanisms for controlling position sizes:
1. Maximum positions (`max_long_positions`, `max_short_positions`) configured via `StrategyConfig`.
2. Cash constraints: Orders are resized or rejected if there is insufficient cash (`Portfolio._verify_input()`).
3. Fractional shares: Supported via decimal share quantities (`Decimal`).
4. Position mode (`PositionMode`): Restricting to long-only, short-only, or both.

Sources: [src/pybroker/portfolio.py:731-761](), [src/pybroker/portfolio.py:926-954]()

## Fee Handling

PyBroker handles fees via `FeeInfo` and `FeeMode`:
- **`ORDER_PERCENT`**: Fee is a percentage of the order amount.
- **`PER_ORDER`**: Fixed fee per order.
- **`PER_SHARE`**: Fee per share in the order.
- Custom callable functions for custom fee structures.

Sources: [src/pybroker/portfolio.py:428-457](), [src/pybroker/common.py:145-174]()

---

# Page: Stop Orders

# Stop Orders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



## Purpose and Scope

This document describes the stop order system in PyBroker, which provides automated exit mechanisms for positions. Stop orders automatically close positions when specified conditions are met, enabling risk management and profit-taking strategies.

For information about placing initial buy and sell orders, see [Orders and Positions](). For portfolio state tracking, see [Portfolio State Tracking]().

Sources: `[src/pybroker/portfolio.py:79-191](), [src/pybroker/context.py:63-156]()`

---

## Stop Order Types

PyBroker supports four types of stop orders, defined by the `StopType` enumeration:

| Stop Type | Purpose | Trigger Condition |
|-----------|---------|-------------------|
| `BAR` | Time-based exit | Position held for specified number of bars |
| `LOSS` | Risk management | Price moves against position by specified amount |
| `PROFIT` | Profit taking | Price moves in favor of position by specified amount |
| `TRAILING` | Dynamic profit protection | Trailing stop that adjusts with favorable price movement |

**Stop Type Characteristics (Code Entity Bridge):**

```mermaid
graph TD
    StopType["StopType (pybroker.common)"]
    
    BAR["StopType.BAR"]
    LOSS["StopType.LOSS"]
    PROFIT["StopType.PROFIT"]
    TRAILING["StopType.TRAILING"]
    
    StopType --> BAR
    StopType --> LOSS
    StopType --> PROFIT
    StopType --> TRAILING
    
    BAR --> BarCond["Triggers after N bars"]
    LOSS --> LossCond["Triggers when price drops below threshold"]
    PROFIT --> ProfitCond["Triggers when price rises above threshold"]
    TRAILING --> TrailCond["Adjusts with price, triggers on reversal"]
```

Sources: `[src/pybroker/common.py](), [src/pybroker/portfolio.py:79-116]()`

---

## Stop Data Structure

### Stop NamedTuple

The `Stop` class defines the complete specification for a stop order:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `int` | Unique identifier for the stop |
| `symbol` | `str` | Ticker symbol of the stop |
| `stop_type` | `StopType` | Type of stop (BAR, LOSS, PROFIT, TRAILING) |
| `pos_type` | `Literal["long", "short"]` | Position type the stop applies to |
| `percent` | `Optional[Decimal]` | Percentage from entry price (e.g., 10 for 10%) |
| `points` | `Optional[Decimal]` | Absolute price distance from entry |
| `bars` | `Optional[int]` | Number of bars for BAR stops |
| `fill_price` | `Optional[Union[...]]` | Price or PriceType to use for fill |
| `limit_price` | `Optional[Decimal]` | Limit price constraint for exit |
| `exit_price` | `Optional[PriceType]` | PriceType to check and exit at |

Sources: `[src/pybroker/portfolio.py:79-116]()`

### StopRecord NamedTuple

The `StopRecord` class captures per-bar snapshots of stop state when `record_stops=True`:

| Field | Type | Description |
|-------|------|-------------|
| `date` | `np.datetime64` | Date of the bar |
| `stop_id` | `int` | Unique identifier |
| `curr_value` | `Optional[Decimal]` | Current stop value (for LOSS/PROFIT/TRAILING) |
| `curr_bars` | `Optional[int]` | Current bar count (for BAR stops) |

Sources: `[src/pybroker/portfolio.py:118-153]()`

---

## Setting Stops via ExecContext

### Stop Configuration Attributes

Stops are configured in strategy execution functions by setting attributes on the `ExecContext` object (`[src/pybroker/context.py:63-156]()`). Each stop type has corresponding attributes for amount specification and optional parameters:

```mermaid
graph LR
    ExecContext["ExecContext"]
    
    subgraph "Loss Stops"
        StopLoss["stop_loss"]
        StopLossPct["stop_loss_pct"]
        StopLossLimit["stop_loss_limit"]
        StopLossExit["stop_loss_exit_price"]
    end
    
    subgraph "Profit Stops"
        StopProfit["stop_profit"]
        StopProfitPct["stop_profit_pct"]
        StopProfitLimit["stop_profit_limit"]
        StopProfitExit["stop_profit_exit_price"]
    end
    
    subgraph "Trailing Stops"
        StopTrailing["stop_trailing"]
        StopTrailingPct["stop_trailing_pct"]
        StopTrailingLimit["stop_trailing_limit"]
        StopTrailingExit["stop_trailing_exit_price"]
    end
    
    subgraph "Bar Stops"
        HoldBars["hold_bars"]
    end
    
    ExecContext --> StopLoss
    ExecContext --> StopLossPct
    ExecContext --> StopLossLimit
    ExecContext --> StopLossExit
    
    ExecContext --> StopProfit
    ExecContext --> StopProfitPct
    ExecContext --> StopProfitLimit
    ExecContext --> StopProfitExit
    
    ExecContext --> StopTrailing
    ExecContext --> StopTrailingPct
    ExecContext --> StopTrailingLimit
    ExecContext --> StopTrailingExit
    
    ExecContext --> HoldBars
```

Sources: `[src/pybroker/context.py:63-156]()`

### Stop Creation Process

```mermaid
sequenceDiagram
    participant User as "exec_fn"
    participant ExecContext
    participant _get_stops
    participant _create_stop
    participant Stop
    
    User->>ExecContext: "Set buy_shares/sell_shares"
    User->>ExecContext: "Set stop_loss_pct=10"
    User->>ExecContext: "Set stop_profit=20"
    User->>ExecContext: "Call to_result()"
    ExecContext->>_get_stops: "Collect stop settings"
    _get_stops->>_create_stop: "Create LOSS stop"
    _create_stop->>Stop: "Stop(id, LOSS, percent=10)"
    _get_stops->>_create_stop: "Create PROFIT stop"
    _create_stop->>Stop: "Stop(id, PROFIT, points=20)"
    _get_stops->>ExecContext: "Return frozenset[Stop]"
    ExecContext->>ExecContext: "Package into ExecResult"
```

Sources: `[src/pybroker/context.py:63-156]()`

---

## Stop Attachment to Entries

### Entry-Stop Relationship

Stops are attached to specific `Entry` objects (`[src/pybroker/portfolio.py:154-191]()`) within a `Position`. Each entry maintains its own list of stops, enabling granular control:

```mermaid
graph TB
    Position["Position"]
    Entry1["Entry 1"]
    Entry2["Entry 2"]
    
    Stop1["Stop(LOSS)"]
    Stop2["Stop(PROFIT)"]
    Stop3["Stop(TRAILING)"]
    Stop4["Stop(BAR)"]
    
    Position --> Entry1
    Position --> Entry2
    
    Entry1 --> Stop1
    Entry1 --> Stop2
    
    Entry2 --> Stop3
    Entry2 --> Stop4
```

Sources: `[src/pybroker/portfolio.py:79-191]()`

---

## Stop Triggering Mechanism

### Stop Checking Flow

The `Portfolio.check_stops()` method evaluates all active stops each bar:

```mermaid
graph TD
    Start["check_stops()"]
    IteratePos["Iterate positions"]
    TriggerStop["_trigger_stop()"]
    Triggered{"Triggered?"}
    RecordStop["_capture_stop()"]
    QueueExec["Queue execution"]
    
    Start --> IteratePos
    IteratePos --> TriggerStop
    TriggerStop --> Triggered
    Triggered -->|"Yes"| RecordStop
    Triggered -->|"No"| QueueExec
    RecordStop --> QueueExec
```

Sources: `[src/pybroker/portfolio.py:79-191]()`

---

## Stop Management Operations

Stops can be canceled by their unique ID via `ExecContext.cancel_stop()` or `Portfolio.remove_stop()`. Batch cancellations are supported via `cancel_stops()` which filters by symbol, position, entry, or `StopType`.

Sources: `[src/pybroker/context.py:63-156](), [src/pybroker/portfolio.py:79-191]()`

---

## Stop-Related Code Entity Map

```mermaid
graph TB
    subgraph "Data Structures"
        Stop["Stop"]
        StopRecord["StopRecord"]
        Entry["Entry"]
    end
    
    subgraph "Enumerations"
        StopType["StopType"]
        PriceType["PriceType"]
    end
    
    subgraph "Context"
        ExecContext["ExecContext"]
    end
    
    subgraph "Portfolio Engine"
        Portfolio["Portfolio"]
        CheckStops["check_stops()"]
        TriggerStop["_trigger_stop()"]
    end
    
    Stop --> Entry
    StopRecord --> Portfolio
    Entry --> Portfolio
    StopType --> Stop
    PriceType --> Stop
    ExecContext --> Portfolio
    Portfolio --> CheckStops
    CheckStops --> TriggerStop
```

Sources: `[src/pybroker/portfolio.py](), [src/pybroker/context.py](), [src/pybroker/common.py]()`

---

# Page: Portfolio State Tracking

# Portfolio State Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



This page explains how PyBroker captures and maintains portfolio state over time during backtests and walkforward analysis. State tracking provides time-series data for performance analysis and includes portfolio-level metrics, position-level metrics, and trade quality metrics like Maximum Adverse/Favorable Excursion (MAE/MFE).

For information about order execution and trade lifecycle, see [Orders and Positions](). For details on stop order tracking, see [Stop Orders](). For performance metric calculations based on captured state, see [Performance Metrics]().

## State Snapshot Classes

PyBroker maintains two types of state snapshots that are captured on every bar during strategy execution:

### PortfolioBar

The `PortfolioBar` class captures portfolio-level state for a single bar:

| Field | Type | Description |
|-------|------|-------------|
| `date` | `np.datetime64` | Date of the bar |
| `cash` | `Decimal` | Cash balance |
| `equity` | `Decimal` | Total equity (cash + long position values) |
| `margin` | `Decimal` | Margin held in short positions |
| `market_value` | `Decimal` | Equity + unrealized PnL of short positions |
| `pnl` | `Decimal` | Realized profit and loss |
| `unrealized_pnl` | `Decimal` | Unrealized profit and loss across all positions |
| `fees` | `Decimal` | Cumulative brokerage fees |

Sources: [src/pybroker/portfolio.py:247-269]()

### PositionBar

The `PositionBar` class captures per-symbol position state for a single bar:

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | `str` | Ticker symbol |
| `date` | `np.datetime64` | Date of the bar |
| `long_shares` | `Decimal` | Number of long shares |
| `short_shares` | `Decimal` | Number of short shares |
| `close` | `Decimal` | Close price |
| `equity` | `Decimal` | Equity in long positions |
| `market_value` | `Decimal` | Total market value |
| `margin` | `Decimal` | Margin in short positions |
| `unrealized_pnl` | `Decimal` | Unrealized PnL for this symbol |

Sources: [src/pybroker/portfolio.py:272-295]()

## State Snapshot Relationships

```mermaid
classDiagram
    class Portfolio {
        +Decimal cash
        +Decimal equity
        +Decimal market_value
        +Decimal margin
        +Decimal pnl
        +deque~PortfolioBar~ bars
        +deque~PositionBar~ position_bars
        +dict~str,Position~ long_positions
        +dict~str,Position~ short_positions
        +capture_bar(date, df)
        +incr_bars()
    }
    
    class PortfolioBar {
        +np.datetime64 date
        +Decimal cash
        +Decimal equity
        +Decimal margin
        +Decimal market_value
        +Decimal pnl
        +Decimal unrealized_pnl
        +Decimal fees
    }
    
    class PositionBar {
        +str symbol
        +np.datetime64 date
        +Decimal long_shares
        +Decimal short_shares
        +Decimal close
        +Decimal equity
        +Decimal market_value
        +Decimal margin
        +Decimal unrealized_pnl
    }
    
    class Position {
        +str symbol
        +Decimal shares
        +Literal type
        +Decimal close
        +Decimal equity
        +Decimal market_value
        +Decimal margin
        +Decimal pnl
        +deque~Entry~ entries
        +int bars
    }
    
    class Entry {
        +int id
        +np.datetime64 date
        +str symbol
        +Decimal shares
        +Decimal price
        +Literal type
        +int bars
        +Decimal mae
        +Decimal mfe
    }
    
    Portfolio "1" --> "*" PortfolioBar : captures
    Portfolio "1" --> "*" PositionBar : captures
    Portfolio "1" --> "*" Position : maintains
    Position "1" --> "*" Entry : contains
```

Sources: [src/pybroker/portfolio.py:247-295](), [src/pybroker/portfolio.py:152-179](), [src/pybroker/portfolio.py:116-142]()

## State Capture Process

The `Portfolio.capture_bar()` method is called once per bar to record portfolio state. This method performs several calculations based on current market prices and open positions.

### Portfolio State Capture Flow

```mermaid
flowchart TD
    Start["Portfolio.capture_bar(date, df)"] --> InitVars["Initialize totals:<br/>total_equity = cash<br/>total_market_value = cash<br/>total_margin = 0"]
    
    InitVars --> LoopSyms["For each symbol in portfolio.symbols"]
    
    LoopSyms --> FetchPrices["Fetch close, low, high from df<br/>at (symbol, date) index"]
    
    FetchPrices --> CheckLong{"Symbol in<br/>long_positions?"}
    
    CheckLong -->|Yes| CalcLongPnL["_calculate_pnl_mae_mfe()<br/>pos.equity = shares * close<br/>pos.market_value = equity"]
    
    CalcLongPnL --> UpdateLongTotals["total_equity += pos.equity<br/>total_market_value += pos.equity"]
    
    CheckLong -->|No| CheckShort
    UpdateLongTotals --> CheckShort
    
    CheckShort{"Symbol in<br/>short_positions?"}
    
    CheckShort -->|Yes| CalcShortPnL["_calculate_pnl_mae_mfe()<br/>pos.margin = close * shares<br/>pos.market_value = margin + pnl"]
    
    CalcShortPnL --> UpdateShortTotals["total_margin += pos.margin<br/>total_market_value += pos.pnl"]
    
    CheckShort -->|No| AppendPosBar
    UpdateShortTotals --> AppendPosBar
    
    AppendPosBar["Append PositionBar to<br/>portfolio.position_bars"]
    
    AppendPosBar --> MoreSyms{"More symbols?"}
    
    MoreSyms -->|Yes| LoopSyms
    MoreSyms -->|No| UpdatePortfolio
    
    UpdatePortfolio["portfolio.equity = total_equity<br/>portfolio.market_value = total_market_value<br/>portfolio.margin = total_margin"]
    
    UpdatePortfolio --> AppendPortBar["Append PortfolioBar to<br/>portfolio.bars"]
    
    AppendPortBar --> End["End"]
```

Sources: [src/pybroker/portfolio.py:975-1065]()

### Key Calculations

The state capture process computes different metrics for long and short positions:

**Long Positions:**
- `equity = shares × close_price`
- `market_value = equity`
- `pnl = (close_price - entry_price) × shares`

**Short Positions:**
- `margin = shares × close_price` (amount required to cover)
- `market_value = margin + pnl`
- `pnl = (entry_price - close_price) × shares`

Sources: [src/pybroker/portfolio.py:1005-1048]()

## MAE/MFE Tracking

Maximum Adverse Excursion (MAE) and Maximum Favorable Excursion (MFE) track the worst and best unrealized profit/loss that occurred during a trade. These metrics help assess trade quality and optimal exit timing.

### MAE/MFE Calculation Logic

```mermaid
flowchart TD
    Start["_calculate_pnl_mae_mfe(pos, close, low, high)"] --> CheckType{"Position type?"}
    
    CheckType -->|"Long"| CalcLongPnL["For each entry:<br/>pnl = (close - entry.price) * shares<br/>loss = low - entry.price<br/>profit = high - entry.price"]
    
    CheckType -->|"Short"| CalcShortPnL["For each entry:<br/>pnl = (entry.price - close) * shares<br/>loss = entry.price - high<br/>profit = entry.price - low"]
    
    CalcLongPnL --> UpdateMAE
    CalcShortPnL --> UpdateMAE
    
    UpdateMAE["If loss < 0 and loss < entry.mae:<br/>entry.mae = loss"]
    
    UpdateMAE --> UpdateMFE["If profit > 0 and profit > entry.mfe:<br/>entry.mfe = profit"]
    
    UpdateMFE --> UpdatePosPnL["pos.pnl = sum of all entry pnls"]
    
    UpdatePosPnL --> End["End"]
```

Sources: [src/pybroker/portfolio.py:303-331]()

### MAE/MFE on Trade Completion

When a position is closed, the final MAE/MFE values from the `Entry` are transferred to the `Trade` record. The logic ensures MAE/MFE reflect the actual exit price if it is more extreme than previous values:

```mermaid
flowchart TD
    Start["Exit position<br/>(exit_long or exit_short)"] --> CalcExitPnL["pnl = fill_price - entry.price<br/>(for long; reversed for short)"]
    
    CalcExitPnL --> CheckMAE{"pnl < 0 and<br/>pnl < entry.mae?"}
    
    CheckMAE -->|Yes| UseExitMAE["mae = pnl"]
    CheckMAE -->|No| UseEntryMAE["mae = entry.mae"]
    
    UseExitMAE --> CheckMFE
    UseEntryMAE --> CheckMFE
    
    CheckMFE{"pnl > 0 and<br/>pnl > entry.mfe?"}
    
    CheckMFE -->|Yes| UseExitMFE["mfe = pnl"]
    CheckMFE -->|No| UseEntryMFE["mfe = entry.mfe"]
    
    UseExitMFE --> CreateTrade
    UseEntryMFE --> CreateTrade
    
    CreateTrade["Create Trade with<br/>mae and mfe values"]
    
    CreateTrade --> End["End"]
```

Sources: [src/pybroker/portfolio.py:858-895](), [src/pybroker/portfolio.py:687-724]()

### MAE/MFE Example

For a long position:
- Entry at $100
- During holding period: low = $95, high = $110
- Exit at $105

The calculations would be:
- **MAE** = $95 - $100 = -$5 (worst unrealized loss)
- **MFE** = $110 - $100 = $10 (best unrealized gain)
- **Final PnL** = $105 - $100 = $5

Since the exit PnL ($5) is not worse than MAE and not better than MFE, the final trade records MAE = -$5 and MFE = $10.

Sources: [tests/test_portfolio.py:3516-3536]()

## Bar Counter Management

PyBroker tracks the number of bars held for both positions and individual entries. This information is used for bar-based stops and trade analysis.

### Bar Increment Process

The `Portfolio.incr_bars()` method is called once per bar (before checking stops) to increment bar counters:

```mermaid
flowchart TD
    Start["Portfolio.incr_bars()"] --> IterLong["For each position in long_positions"]
    
    IterLong --> IncrPosLong["pos.bars += 1"]
    
    IncrPosLong --> IterEntriesLong["For each entry in pos.entries"]
    
    IterEntriesLong --> IncrEntryLong["entry.bars += 1"]
    
    IncrEntryLong --> MoreEntriesLong{"More entries?"}
    
    MoreEntriesLong -->|Yes| IterEntriesLong
    MoreEntriesLong -->|No| MoreLong
    
    MoreLong{"More long positions?"}
    
    MoreLong -->|Yes| IterLong
    MoreLong -->|No| IterShort
    
    IterShort["For each position in short_positions"]
    
    IterShort --> IncrPosShort["pos.bars += 1"]
    
    IncrPosShort --> IterEntriesShort["For each entry in pos.entries"]
    
    IterEntriesShort --> IncrEntryShort["entry.bars += 1"]
    
    IncrEntryShort --> MoreEntriesShort{"More entries?"}
    
    MoreEntriesShort -->|Yes| IterEntriesShort
    MoreEntriesShort -->|No| MoreShort
    
    MoreShort{"More short positions?"}
    
    MoreShort -->|Yes| IterShort
    MoreShort -->|No| End["End"]
```

Sources: [src/pybroker/portfolio.py:1067-1074]()

### Bar Counter Usage

Bar counters serve multiple purposes:

1. **Bar Stops**: `Stop.bars` defines when to exit based on time held. The stop triggers when `entry.bars >= stop.bars`.
2. **Trade Duration**: When creating a `Trade` record, the `bars` field records how long the position was held, enabling analysis of holding period profitability.
3. **PnL per Bar**: Trade records include `pnl_per_bar = pnl / bars` to normalize profit by holding period.

Sources: [src/pybroker/portfolio.py:1238-1252](), [src/pybroker/portfolio.py:515-556]()

## Portfolio Metrics Calculations

### Equity vs Market Value

PyBroker maintains two distinct valuation metrics:

**Equity:**
- Formula: `cash + sum(long_position_values)`
- Represents the liquidation value if all long positions were sold at current prices
- Does not include unrealized PnL from short positions

**Market Value:**
- Formula: `equity + sum(short_position_unrealized_pnl)`
- Represents total portfolio value including both long and short positions
- For shorts: `position_market_value = margin + pnl` where `pnl = (entry_price - close) × shares`

Sources: [src/pybroker/portfolio.py:982-1064]()

### Cash Flow Tracking

Cash changes occur during:

1. **Buy Orders (Long)**: `cash -= shares × fill_price + fees`
2. **Sell Orders (Closing Long)**: `cash += shares × fill_price - fees`
3. **Sell Orders (Short)**: No immediate cash change (margin is tracked separately)
4. **Buy Orders (Covering Short)**: `cash += pnl - fees` where `pnl = (entry_price - fill_price) × shares`

Sources: [src/pybroker/portfolio.py:758-776](), [src/pybroker/portfolio.py:867-895](), [src/pybroker/portfolio.py:687-724]()

## State Access in Strategy Execution

The captured state snapshots are stored in:

- `Portfolio.bars`: A `deque[PortfolioBar]` containing all portfolio snapshots in chronological order
- `Portfolio.position_bars`: A `deque[PositionBar]` containing all position snapshots in chronological order

These collections are included in the `TestResult` object returned by `Strategy.backtest()` and `Strategy.walkforward()`, enabling post-execution analysis and visualization.

Sources: [src/pybroker/portfolio.py:411-412]()

## Example: Complete State Capture

```python
# From test_portfolio.py demonstrating state capture for a long position

portfolio = Portfolio(cash=100_000)
portfolio.buy(DATE_1, "SPY", shares=100, fill_price=Decimal("16.72"))

# DataFrame with current bar's market data
df = pd.DataFrame(
    [["SPY", DATE_1, Decimal("16.7"), Decimal("15.00"), Decimal("18.00")]],
    columns=["symbol", "date", "close", "low", "high"],
).set_index(["symbol", "date"])

portfolio.capture_bar(DATE_1, df)

# Portfolio-level state
bar = portfolio.bars[0]
assert bar.cash == Decimal("100_000") - 100 * Decimal("16.72")
assert bar.equity == Decimal("100_000") + bar.pnl
assert bar.pnl == (Decimal("16.7") - Decimal("16.72")) * 100
assert bar.unrealized_pnl == bar.pnl

# Position-level state
pos_bar = portfolio.position_bars[0]
assert pos_bar.symbol == "SPY"
assert pos_bar.long_shares == 100
assert pos_bar.close == Decimal("16.7")
assert pos_bar.unrealized_pnl == (Decimal("16.7") - Decimal("16.72")) * 100

# MAE/MFE tracking
pos = portfolio.long_positions["SPY"]
assert pos.entries[0].mae == Decimal("15.00") - Decimal("16.72")  # -1.72
assert pos.entries[0].mfe == Decimal("18.00") - Decimal("16.72")  # 1.28
```

Sources: [tests/test_portfolio.py:3446-3490]()

---

# Page: Fees and Slippage

# Fees and Slippage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/pybroker.slippage.rst](docs/source/reference/pybroker.slippage.rst)
- [src/pybroker/common.py](src/pybroker/common.py)
- [src/pybroker/optimize.py](src/pybroker/optimize.py)
- [src/pybroker/slippage.py](src/pybroker/slippage.py)
- [tests/test_common.py](tests/test_common.py)
- [tests/test_optimize.py](tests/test_optimize.py)
- [tests/test_slippage.py](tests/test_slippage.py)

</details>



## Purpose and Scope

This page documents PyBroker's simulation of realistic trading costs through **brokerage fees** and **slippage models**. These mechanisms allow backtests to reflect real-world transaction frictions, execution delays, and market impact by deducting fees and adjusting fill prices or share quantities.

- **Fees**: Brokerage charges applied per order based on configurable modes (percentage, per-order, per-share, or custom callables taking `FeeInfo`).
- **Slippage**: Imperfect fill adjustments via `SlippageModel` implementations (`FixedSlippageModel`, `VolumeSlippageModel`, `VolatilitySlippageModel`) governed by `SlippageContext`.

Sources: [src/pybroker/common.py](), [src/pybroker/portfolio.py](), [src/pybroker/slippage.py:36-184]()

---

## Fee System

### Fee Calculation Modes

PyBroker supports multiple fee calculation modes through the `FeeMode` configuration and `Portfolio` fee evaluation logic. 

| Fee Mode | Description | Calculation Formula |
|----------|-------------|---------------------|
| `FeeMode.ORDER_PERCENT` | Fee as a percentage of order fill value | `(fee_amount / 100) * fill_price * shares` |
| `FeeMode.PER_ORDER` | Fixed fee per order execution | `fee_amount` |
| `FeeMode.PER_SHARE` | Fixed fee per share filled | `fee_amount * shares` |
| Custom Callable | User-defined function | `custom_fn(FeeInfo) -> Decimal` |

Sources: [src/pybroker/common.py](), [src/pybroker/portfolio.py:423-452]()

### FeeInfo Structure

When using a custom fee function, PyBroker passes a `FeeInfo` named tuple containing execution details to the callable:

```python
class FeeInfo(NamedTuple):
    symbol: str
    shares: Decimal
    fill_price: Decimal
    order_type: Literal["buy", "sell"]
```

Sources: [src/pybroker/common.py]()

### Fee Calculation and Portfolio Impact Flow

```mermaid
graph TB
    subgraph "Fee Calculation"
    A["Portfolio._add_order()"] --> B["Portfolio._calculate_fees()"]
    B --> C{"Check fee_mode"}
    C -->|"ORDER_PERCENT"| D["(fee_amount / 100) * fill_price * shares"]
    C -->|"PER_ORDER"| E["fee_amount"]
    C -->|"PER_SHARE"| F["fee_amount * shares"]
    C -->|"Callable"| G["custom_fn(FeeInfo)"]
    C -->|"None"| H["Decimal(0)"]
    end

    subgraph "Portfolio Application"
    D --> I["Add fees to Order.fees"]
    E --> I
    F --> I
    G --> I
    H --> I
    I --> J["Portfolio.fees += fees"]
    I --> K["Portfolio.cash -= fees"]
    end
```
**Diagram: Fee Calculation and Portfolio Deduction Flow**

Sources: [src/pybroker/portfolio.py:423-513]()

---

## Slippage System

### SlippageContext

`SlippageContext` is passed to slippage models during fill evaluation, providing data access to bar metrics, indicator scopes, and order attributes [src/pybroker/slippage.py:36-73]().

```python
@dataclass(frozen=True)
class SlippageContext:
    side: Literal["buy", "sell"]
    symbol: str
    shares: Decimal
    fill_price: Decimal
    col_scope: Optional[ColumnScope]
    ind_scope: Optional[IndicatorScope]
    sym_end_index: Optional[Mapping[str, int]]
    enable_fractional_shares: bool = True
```

Sources: [src/pybroker/slippage.py:36-73]()

### SlippageModel Base Class

The abstract base class `SlippageModel` defines the interface for adjusting fill prices and share quantities [src/pybroker/slippage.py:101-170]().

```mermaid
classDiagram
    class SlippageModel {
        <<abstract>>
        +bool is_fill_noop
        +apply_slippage(ctx: SlippageContext) tuple[Decimal, Decimal]
        +adjust_fill(side, symbol, shares, fill_price, col_scope, ind_scope, ...) tuple[Decimal, Decimal]
        +validate(strategy: Strategy)
    }
    class FixedSlippageModel {
        +float bps
        +apply_slippage(ctx: SlippageContext) tuple[Decimal, Decimal]
    }
    class VolumeSlippageModel {
        +float scale
        +apply_slippage(ctx: SlippageContext) tuple[Decimal, Decimal]
    }
    class VolatilitySlippageModel {
        +int atr_period
        +float scale
        +apply_slippage(ctx: SlippageContext) tuple[Decimal, Decimal]
    }

    SlippageModel <|-- FixedSlippageModel
    SlippageModel <|-- VolumeSlippageModel
    SlippageModel <|-- VolatilitySlippageModel
```
**Diagram: SlippageModel Class Hierarchy**

Sources: [src/pybroker/slippage.py:101-184]()

### Built-in Slippage Models

1. **`FixedSlippageModel`**: Applies deterministic fixed-basis-point (bps) slippage on fill prices. Buy fills are adjusted upward, and sell fills are adjusted downward [src/pybroker/slippage.py:171-184]().
2. **`VolumeSlippageModel`**: Adjusts fill execution based on volume participation rates fetched via `col_scope`.
3. **`VolatilitySlippageModel`**: Computes fill-bar True Range / Average True Range (`atr_period`) and scales the adverse price adjustment by `scale` [src/pybroker/slippage.py:129-160]().

Sources: [src/pybroker/slippage.py:101-184](), [tests/test_slippage.py:69-193]()

### Slippage Application Flow

```mermaid
graph LR
    A["ExecContext order placement"] --> B{"SlippageModel configured?"}
    B -->|"Yes"| C["SlippageModel.adjust_fill()<br/>Builds SlippageContext"]
    C --> D["SlippageModel.apply_slippage()<br/>Adjusts price/shares"]
    B -->|"No"| E["Portfolio order queue"]
    D --> E
    E --> F["Portfolio order execution"]
```
**Diagram: Slippage Application Lifecycle**

Sources: [src/pybroker/slippage.py:131-165]()

---

## Code Entity Reference

| Entity | Type | Location | Role |
|--------|------|----------|------|
| `FeeInfo` | `NamedTuple` | `src/pybroker/common.py` | Order metadata passed to custom fee callables |
| `SlippageContext` | `dataclass` | `src/pybroker/slippage.py:36-73` | Context container for fill price and volume/indicator scopes |
| `SlippageModel` | `ABC` | `src/pybroker/slippage.py:101-170` | Abstract base class for custom and built-in slippage logic |
| `FixedSlippageModel` | Class | `src/pybroker/slippage.py:171-184` | Fixed bps adverse price adjustment model |
| `VolumeSlippageModel` | Class | `src/pybroker/slippage.py` | Volume-impact execution adjustment model |
| `VolatilitySlippageModel` | Class | `src/pybroker/slippage.py` | ATR-based volatility price adjustment model |

Sources: [src/pybroker/common.py](), [src/pybroker/slippage.py:36-184]()

---

# Page: Margin and Leverage

# Margin and Leverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/notebooks/13. Margin Trading.po](docs/locales/zh_CN/LC_MESSAGES/notebooks/13. Margin Trading.po)
- [skills/pybroker-model-trainer/references/wiki-06-training-a-model.md](skills/pybroker-model-trainer/references/wiki-06-training-a-model.md)
- [skills/pybroker-multi-interval/references/wiki-06-training-a-model.md](skills/pybroker-multi-interval/references/wiki-06-training-a-model.md)
- [skills/pybroker-optimize/references/wiki-03-evaluating-with-bootstrap-metrics.md](skills/pybroker-optimize/references/wiki-03-evaluating-with-bootstrap-metrics.md)
- [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md](skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md)
- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



## Purpose and Scope
This page details PyBroker's implementation of margin loans, buying power scaling, interest accrual on borrowed funds, short position collateral tracking, and leverage-aware target share calculations. 

---

## 1. Configuring Leverage and Margin

Margin trading is controlled via `StrategyConfig` [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:9] by setting the `leverage` parameter. The default value is `1.0` (cash-only), while values greater than `1.0` scale buying power for both long and short positions [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:20].

```python
from pybroker import StrategyConfig

config = StrategyConfig(
    initial_cash=100_000,
    leverage=2.0,
    interest_rate=6.0,
    bars_per_year=252
)
```

PyBroker does not model margin calls; instead, orders are restricted at fill time by the available buying power [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:26].

Sources: [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:9-26]()

---

## 2. Portfolio Bar Balances and Margin Tracking

Every bar of a backtest records portfolio state via `PortfolioBar` [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:58]. The core balance equations governing margin accounts are:

* **Collateral / Cash Required:** When opening a levered position, a portion of the entry cost (`entry cost / leverage`) is posted as cash collateral [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:58].
* **Margin Loan (`margin_loan`):** The borrowed remainder (`entry cost - collateral`) is tracked as a margin loan [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:58].
* **Net Cash Balance (`net_cash_balance`):** Defined as `cash - margin_loan` [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:58].
* **Short Margin (`margin`):** A separate tracking column for the current market value of open short positions [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:60].

### Data Flow: Margin & Leverage Calculations

```mermaid
graph TD
    A["StrategyConfig(leverage=2.0)"] --> B["ExecContext.calc_target_shares()"]
    B --> C["Portfolio.buy() / Portfolio.sell()"]
    C --> D["Calculate Collateral: cost / leverage"]
    C --> E["Calculate Loan: cost - collateral"]
    D --> F["PortfolioBar: cash & collateral"]
    E --> G["PortfolioBar: margin_loan"]
    F & G --> H["PortfolioBar: net_cash_balance = cash - margin_loan"]
```
Sources: [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:58-60]()

---

## 3. Leverage-Aware Target Share Calculations

Position sizing methods such as `ctx.calc_target_shares()` leverage deployable capital, which is computed as total equity multiplied by `leverage` [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:42]. 

For example, targeting 25% across four assets with a `leverage` of `2.0` deploys up to roughly 2x the portfolio's equity [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:44]:

```python
def trend_follow(ctx):
    sma = ctx.indicator("sma_50")[-1]
    if ctx.long_pos() is None and ctx.close[-1] > sma:
        # calc_target_shares scales with leverage
        ctx.buy_shares = ctx.calc_target_shares(0.25)
    elif ctx.long_pos() is not None and ctx.close[-1] < sma:
        ctx.sell_all_shares()
```

Sources: [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:34-44]()

---

## 4. Margin Interest Accrual

Financing costs are simulated using `interest_rate` (an annual percentage rate) and `bars_per_year` in `StrategyConfig` [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:98]. 

* **Accrual Logic:** Interest accrues once per bar at `interest_rate / bars_per_year` [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:98].
* **Net Cash Sign:** Interest is charged when net cash is negative (margin loan exceeds cash) and credited when positive [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:100].
* **Balance Updates:** Accrued interest is added directly to the `margin_loan` balance on each bar [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:126].

### Component Mapping: Margin & Interest Runtime

```mermaid
classDiagram
    class StrategyConfig {
        +float leverage
        +float interest_rate
        +int bars_per_year
    }
    class Portfolio {
        +Decimal cash
        +Decimal margin_loan
        +Decimal equity
        +accrual_interest()
    }
    class PortfolioBar {
        +Decimal cash
        +Decimal margin_loan
        +Decimal net_cash_balance
        +Decimal margin
        +Decimal notional
    }
    StrategyConfig --> Portfolio : "configures"
    Portfolio --> PortfolioBar : "snapshots state"
```
Sources: [skills/pybroker-strategy-creator/references/wiki-13-margin-trading.md:96-126]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/config.py](src/pybroker/config.py)
- [src/pybroker/eval.py](src/pybroker/eval.py)
- [tests/test_eval.py](tests/test_eval.py)

</details>



The Evaluation System is responsible for computing comprehensive performance metrics, risk-adjusted returns, and statistical analysis of backtesting results in PyBroker. It processes portfolio state snapshots and trade history produced by the execution lifecycle to generate performance summaries, trade statistics, and confidence intervals [src/pybroker/eval.py:809-952]().

For information on how evaluation results are triggered during strategy execution, see [Backtesting](#3.2). For portfolio state tracking that feeds into evaluation, see [Portfolio State Tracking](#8.3).

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["System Components"]
    Strategy["Strategy Engine"]
    Portfolio["Portfolio State Tracking"]
    Evaluation["Evaluation System"]
    end

    subgraph CodeEntitySpace ["Code Entities"]
    StratClass["pybroker.strategy.Strategy"]
    PortClass["pybroker.portfolio.Portfolio"]
    EvalMixin["pybroker.eval.EvaluateMixin"]
    EvalResultClass["pybroker.eval.EvalResult"]
    end

    Strategy -->|uses| StratClass
    Portfolio -->|uses| PortClass
    Evaluation -->|implements| EvalMixin
    EvalMixin -->|returns| EvalResultClass

    StratClass -->|captures bars| PortClass
    PortClass -->|feeds trades & portfolio_df| EvalMixin
```
Sources: [src/pybroker/eval.py:809-952](), [src/pybroker/config.py:16-124]()

## Core Data Structures

The evaluation system organizes its output into structured data classes defined in `src/pybroker/eval.py`. The top-level container is `EvalResult`, which bundles `EvalMetrics` and optional bootstrap results [src/pybroker/eval.py:809-819]().

```mermaid
classDiagram
    class EvalResult {
        +EvalMetrics metrics
        +Optional[BootstrapResult] bootstrap
    }
    
    class EvalMetrics {
        +int trade_count
        +float total_return_pct
        +float sharpe
        +float sortino
        +float profit_factor
        +float max_drawdown
        +float win_rate
    }
    
    class BootstrapResult {
        +DataFrame conf_intervals
        +DataFrame drawdown_conf
        +BootConfIntervals profit_factor
        +BootConfIntervals sharpe
        +DrawdownMetrics drawdown
    }

    EvalResult --> EvalMetrics
    EvalResult --> BootstrapResult
```
Sources: [src/pybroker/eval.py:664-819]()

## 9.1 Performance Metrics

The evaluation system computes over 40 distinct performance metrics spanning portfolio returns, risk-adjusted ratios, drawdowns, and trade statistics. These metrics are calculated via NumPy and Numba-accelerated functions in `pybroker.eval` and returned inside `EvalMetrics` [src/pybroker/eval.py:684-791]().

For details on specific calculations for the Sharpe ratio, Sortino ratio, Calmar ratio, max drawdown, win rate, profit factor, Ulcer Index, and UPI, see [Performance Metrics](#9.1).

Sources: [src/pybroker/eval.py:1-217](), [src/pybroker/eval.py:684-791]()

## 9.2 Bootstrap Analysis

To evaluate the statistical robustness of a trading strategy, PyBroker supports bootstrap resampling using the Bias-Corrected and Accelerated (BCa) method with jackknife acceleration. This generates confidence intervals for key metrics like the Sharpe ratio, profit factor, and maximum drawdown [src/pybroker/eval.py:41-141]().

For details on BCa bootstrap resampling, seed management, jackknife acceleration, and confidence interval bounds, see [Bootstrap Analysis](#9.2).

Sources: [src/pybroker/eval.py:41-141](), [src/pybroker/eval.py:664-682]()

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/config.py](src/pybroker/config.py)
- [src/pybroker/eval.py](src/pybroker/eval.py)
- [tests/test_eval.py](tests/test_eval.py)

</details>



Performance metrics quantify the effectiveness of a trading strategy after backtesting or walkforward analysis. PyBroker computes a comprehensive set of metrics covering profitability, risk, drawdown, win rates, and risk-adjusted returns. These metrics are packaged in the `EvalMetrics` dataclass and automatically calculated when a strategy execution completes.

For information about bootstrap confidence intervals for metrics, see [Parallelization](#10.2). For details on the overall evaluation system, see [Multi-Interval and Parallel Execution](#10).

## Overview

Performance metrics are computed by the `EvaluateMixin.evaluate()` method, which takes portfolio state snapshots and completed trades as input. The method returns an `EvalResult` containing the `EvalMetrics` dataclass with all computed metrics.

All metrics are stored as attributes of the `EvalMetrics` dataclass [src/pybroker/eval.py:684-791](), which contains various performance measures organized into several categories: trade statistics, profitability, drawdown, win/loss rates, averages, risk-adjusted returns, and statistical measures.

## Metric Categories and Data Structure

The `EvalMetrics` dataclass organizes metrics into logical groups:

| Category | Metrics |
|----------|---------|
| **Basic Trade Info** | `trade_count` |
| **Portfolio Values** | `initial_market_value`, `end_market_value`, `total_pnl`, `unrealized_pnl` |
| **Returns** | `total_return_pct`, `annual_return_pct`, `total_profit`, `total_loss`, `total_fees` |
| **Drawdown** | `max_drawdown`, `max_drawdown_pct`, `max_drawdown_date` |
| **Win/Loss Rates** | `win_rate`, `loss_rate`, `winning_trades`, `losing_trades` |
| **Trade Averages** | `avg_pnl`, `avg_return_pct`, `avg_trade_bars`, `avg_profit`, `avg_profit_pct`, `avg_winning_trade_bars`, `avg_loss`, `avg_loss_pct`, `avg_losing_trade_bars` |
| **Extremes** | `largest_win`, `largest_win_pct`, `largest_win_bars`, `largest_loss`, `largest_loss_pct`, `largest_loss_bars`, `max_wins`, `max_losses` |
| **Risk-Adjusted** | `sharpe`, `sortino`, `calmar`, `profit_factor`, `ulcer_index`, `upi` |
| **Statistical** | `equity_r2`, `std_error`, `annual_std_error`, `annual_volatility_pct` |

Sources: [src/pybroker/eval.py:684-791]()

## Metric Computation Flow

```mermaid
graph TB
    subgraph "Input Data"
        PortfolioDF["Portfolio DataFrame<br/>(market_value, fees per bar)"]
        TradesDF["Trades DataFrame<br/>(pnl, return_pct, bars per trade)"]
    end
    
    subgraph "Data Preparation"
        BarReturns["_calc_bar_returns()<br/>Returns per bar"]
        BarChanges["_calc_bar_changes()<br/>Value changes per bar"]
        PortfolioDF --> BarReturns
        PortfolioDF --> BarChanges
    end
    
    subgraph "Metric Computation"
        TradeMetrics["Trade Metrics<br/>win_rate, avg_pnl, etc."]
        ReturnMetrics["Return Metrics<br/>total_return_pct, etc."]
        DrawdownMetrics["Drawdown Metrics<br/>max_drawdown, etc."]
        RiskMetrics["Risk-Adjusted Metrics<br/>sharpe, sortino, etc."]
        StatMetrics["Statistical Metrics<br/>equity_r2, std_error, etc."]
        
        TradesDF --> TradeMetrics
        BarReturns --> ReturnMetrics
        BarReturns --> DrawdownMetrics
        BarReturns --> RiskMetrics
        BarChanges --> DrawdownMetrics
        BarChanges --> RiskMetrics
        PortfolioDF --> StatMetrics
    end
    
    subgraph "Output"
        EvalMetrics["EvalMetrics dataclass<br/>All computed metrics"]
        TradeMetrics --> EvalMetrics
        ReturnMetrics --> EvalMetrics
        DrawdownMetrics --> EvalMetrics
        RiskMetrics --> EvalMetrics
        StatMetrics --> EvalMetrics
    end
```

Sources: [src/pybroker/eval.py:835-952](), [src/pybroker/eval.py:954-962](), [src/pybroker/eval.py:963-1103]()

## Trade Statistics Metrics

### Trade Count
- **Attribute:** `trade_count`
- **Description:** Total number of completed trades (positions that were opened and closed)
- **Calculation:** Count of rows in trades DataFrame

### Winning and Losing Trades
- **Attributes:** `winning_trades`, `losing_trades`
- **Description:** Counts of profitable and unprofitable trades
- **Calculation:** Computed by `winning_losing_trades()` [src/pybroker/eval.py:520-533]()
- **Formula:** 
  - `winning_trades = count(pnls > 0)`
  - `losing_trades = count(pnls < 0)`

### Win and Loss Rates
- **Attributes:** `win_rate`, `loss_rate`
- **Description:** Percentage of trades that were winners or losers
- **Calculation:** Computed by `win_loss_rate()` [src/pybroker/eval.py:502-518]()
- **Formula:**
  - `win_rate = (winning_trades / total_trades) * 100`
  - `loss_rate = (losing_trades / total_trades) * 100`

### Maximum Consecutive Wins/Losses
- **Attributes:** `max_wins`, `max_losses`
- **Description:** Longest streak of consecutive winning or losing trades
- **Calculation:** Computed by `max_wins_losses()` [src/pybroker/eval.py:588-610]()
- **Implementation:** Uses a JIT-compiled loop to track consecutive sequences

Sources: [src/pybroker/eval.py:502-533](), [src/pybroker/eval.py:520-533](), [src/pybroker/eval.py:588-610]()

## Profitability Metrics

### Total Profit and Loss
- **Attribute:** `total_pnl`
- **Description:** Sum of all realized profit and loss across all trades
- **Formula:** `total_pnl = sum(trade_pnls)`

### Unrealized PnL
- **Attribute:** `unrealized_pnl`
- **Description:** Profit/loss from open positions at end of backtest
- **Formula:** `unrealized_pnl = end_market_value - initial_market_value - total_pnl`

### Total Profit and Total Loss
- **Attributes:** `total_profit`, `total_loss`
- **Calculation:** Computed by `total_profit_loss()` [src/pybroker/eval.py:535-550]()
- **Formula:**
  - `total_profit = sum(pnls where pnl > 0)`
  - `total_loss = sum(pnls where pnl < 0)`

### Average Profit and Loss
- **Attributes:** `avg_pnl`, `avg_return_pct`
- **Description:** Mean profit/loss per trade in cash and percentage terms
- **Formula:**
  - `avg_pnl = mean(trade_pnls)`
  - `avg_return_pct = mean(trade_return_pcts)`

### Average Profit and Average Loss
- **Attributes:** `avg_profit`, `avg_loss`, `avg_profit_pct`, `avg_loss_pct`
- **Calculation:** Computed by `avg_profit_loss()` [src/pybroker/eval.py:552-568]()
- **Formula:**
  - `avg_profit = mean(pnls where pnl > 0)`
  - `avg_loss = mean(pnls where pnl < 0)`

### Largest Win and Loss
- **Attributes:** `largest_win`, `largest_loss`, `largest_win_pct`, `largest_loss_pct`, `largest_win_bars`, `largest_loss_bars`
- **Calculation:** Computed by `largest_win_loss()` [src/pybroker/eval.py:570-585]()
- **Description:** The single most profitable and least profitable trades

### Total Fees
- **Attribute:** `total_fees`
- **Description:** Cumulative brokerage fees paid
- **Source:** Final value from portfolio DataFrame fees column

Sources: [src/pybroker/eval.py:535-585](), [src/pybroker/eval.py:963-1103]()

## Return Metrics

### Total Return Percentage
- **Attribute:** `total_return_pct`
- **Calculation:** Computed by `total_return_percent()` [src/pybroker/eval.py:612-622]()
- **Formula:** `((total_pnl + initial_value) / initial_value - 1) * 100`

### Annual Return Percentage
- **Attribute:** `annual_return_pct`
- **Calculation:** Computed by `annual_total_return_percent()` [src/pybroker/eval.py:624-643]()
- **Formula:** `(((pnl + initial_value) / initial_value) ^ (bars_per_year / total_bars) - 1) * 100`
- **Note:** Only computed when `bars_per_year` parameter is provided

Sources: [src/pybroker/eval.py:612-643]()

## Drawdown Metrics

### Maximum Drawdown (Cash)
- **Attribute:** `max_drawdown`
- **Calculation:** Computed by `max_drawdown()` [src/pybroker/eval.py:255-276]()
- **Description:** Largest peak-to-trough decline in portfolio value measured in cash
- **Algorithm:** JIT-compiled function that tracks cumulative value and maximum equity, computing the largest loss from peak

```mermaid
graph LR
    subgraph "Maximum Drawdown Calculation"
        Input["Bar Changes Array<br/>(value differences)"]
        Cumulative["Track Cumulative Value"]
        Peak["Track Maximum Equity"]
        Compare["Compare Current vs Peak"]
        MaxDD["Return Max Drawdown"]
        
        Input --> Cumulative
        Cumulative --> Peak
        Peak --> Compare
        Compare --> MaxDD
    end
```

Sources: [src/pybroker/eval.py:255-276]()

### Maximum Drawdown (Percentage)
- **Attribute:** `max_drawdown_pct`
- **Calculation:** Computed by `max_drawdown_percent()` [src/pybroker/eval.py:294-324]()
- **Description:** Largest peak-to-trough decline measured as percentage loss
- **Returns:** Tuple of `(drawdown_percent, index_of_max_drawdown)`
- **Formula:** `((cumulative / max_equity - 1) * 100)` at lowest point

### Maximum Drawdown Date
- **Attribute:** `max_drawdown_date`
- **Description:** Date when maximum drawdown occurred
- **Source:** Extracted from bar return dates using the index returned by `max_drawdown_percent()`

Sources: [src/pybroker/eval.py:294-324]()

## Risk-Adjusted Return Metrics

### Sharpe Ratio
- **Attribute:** `sharpe`
- **Calculation:** Computed by `sharpe_ratio()` [src/pybroker/eval.py:180-204]()
- **Description:** Risk-adjusted return measuring excess return per unit of volatility
- **Formula:** `mean(returns) / std(returns) * sqrt(obs)`
- **Parameters:**
  - `returns`: Array of bar returns centered at 0
  - `obs`: Optional number of observations per year for annualization (e.g., 252 for daily)
- **Implementation:** JIT-compiled for performance

### Sortino Ratio
- **Attribute:** `sortino`
- **Calculation:** Computed by `sortino_ratio()` [src/pybroker/eval.py:206-219]()
- **Description:** Similar to Sharpe but only penalizes downside volatility
- **Formula:** `mean(returns) / std(downside_returns) * sqrt(obs)`
- **Implementation:** Calls `sharpe_ratio()` with `downside_only=True` flag

### Calmar Ratio
- **Attribute:** `calmar`
- **Calculation:** Computed by `calmar_ratio()` [src/pybroker/eval.py:278-291]()
- **Description:** Return divided by maximum drawdown
- **Formula:** `mean(returns) * bars_per_year / abs(max_drawdown)`
- **Note:** Only computed when `bars_per_year` is provided

### Profit Factor
- **Attribute:** `profit_factor`
- **Calculation:** Computed by `profit_factor()` [src/pybroker/eval.py:145-166]()
- **Description:** Ratio of gross profit to gross loss
- **Formula:** `sum(wins) / abs(sum(losses))`
- **Implementation:** Adds small epsilon values to avoid division by zero
- **Note:** Can optionally return log-transformed value via `log_profit_factor()` [src/pybroker/eval.py:169-177]()

```mermaid
graph TB
    subgraph "Risk-Adjusted Metrics"
        BarReturns["Bar Returns Array"]
        BarChanges["Bar Changes Array"]
        
        BarReturns --> Sharpe["sharpe_ratio()<br/>mean/std * sqrt(obs)"]
        BarReturns --> Sortino["sortino_ratio()<br/>mean/downside_std * sqrt(obs)"]
        BarReturns --> Calmar["calmar_ratio()<br/>mean * bars_per_year / max_dd"]
        BarChanges --> ProfitFactor["profit_factor()<br/>sum(wins) / sum(losses)"]
        
        Sharpe --> Metrics["EvalMetrics"]
        Sortino --> Metrics
        Calmar --> Metrics
        ProfitFactor --> Metrics
    end
```

Sources: [src/pybroker/eval.py:145-166](), [src/pybroker/eval.py:169-219](), [src/pybroker/eval.py:278-291]()

## Volatility and Risk Metrics

### Ulcer Index
- **Attribute:** `ulcer_index`
- **Calculation:** Computed by `ulcer_index()` [src/pybroker/eval.py:465-481]()
- **Description:** Measures downside volatility based on drawdown depth and duration
- **Formula:** `sqrt(mean(squared_percent_drawdowns))`
- **Parameters:** `period` (default 14) for rolling maximum window

### Ulcer Performance Index (UPI)
- **Attribute:** `upi`
- **Calculation:** Computed by `upi()` [src/pybroker/eval.py:484-500]()
- **Description:** Return per unit of Ulcer Index
- **Formula:** `mean(returns_pct) / ulcer_index`

### Standard Error
- **Attributes:** `std_error`, `annual_std_error`
- **Description:** Standard deviation of portfolio market values
- **Formula:**
  - `std_error = std(market_values)`
  - `annual_std_error = std_error * sqrt(bars_per_year)`

### Annual Volatility Percentage
- **Attribute:** `annual_volatility_pct`
- **Description:** Annualized volatility of returns
- **Formula:** `std(bar_returns * 100) * sqrt(bars_per_year)`

Sources: [src/pybroker/eval.py:465-500]()

## Statistical Quality Metrics

### Equity Curve R-Squared
- **Attribute:** `equity_r2`
- **Calculation:** Computed by `r_squared()` [src/pybroker/eval.py:645-662]()
- **Description:** Coefficient of determination measuring linearity of equity curve
- **Formula:** `1 - SSres / SStot` where residual sum of squares and total sum of squares are evaluated against a linear regression fit.

### Relative Entropy
- **Function:** `relative_entropy()` [src/pybroker/eval.py:419-448]()
- **Description:** Measures randomness/unpredictability in return distribution

### Interquartile Range (IQR)
- **Function:** `iqr()` [src/pybroker/eval.py:450-462]()
- **Description:** Difference between 75th and 25th percentiles (`Q3 - Q1`)

Sources: [src/pybroker/eval.py:419-462](), [src/pybroker/eval.py:645-662]()

## Evaluation Process

The `EvaluateMixin.evaluate()` method orchestrates the metric computation:

```mermaid
graph TB
    subgraph "evaluate() Method Flow"
        Input["Portfolio & Trades DataFrames"]
        Seed["Set Random Seed<br/>(if provided)"]
        
        Input --> Seed
        Seed --> Extract["Extract Arrays<br/>market_values, fees, pnls, etc."]
        Extract --> CalcReturns["_calc_bar_returns()<br/>Per-bar returns"]
        Extract --> CalcChanges["_calc_bar_changes()<br/>Per-bar value changes"]
        
        CalcReturns --> Validate["Validate Data Length"]
        CalcChanges --> Validate
        
        Validate --> Early["Return Empty Metrics<br/>(if no data)"]
        Validate --> ProcessTrades["Process Trade Statistics<br/>Largest win/loss, bars, etc."]
        
        ProcessTrades --> ComputeMetrics["_calc_eval_metrics()<br/>Compute all metrics"]
        CalcReturns --> ComputeMetrics
        CalcChanges --> ComputeMetrics
        
        ComputeMetrics --> CheckBootstrap{"Bootstrap<br/>Enabled?"}
        CheckBootstrap -->|No| ReturnNoBootstrap["Return EvalResult<br/>(metrics, None)"]
        CheckBootstrap -->|Yes| Bootstrap["Compute Bootstrap<br/>Confidence Intervals"]
        Bootstrap --> ReturnWithBootstrap["Return EvalResult<br/>(metrics, bootstrap)"]
    end
```

Sources: [src/pybroker/eval.py:835-952]()

## Code Entity Reference

| Concept | Code Entity | Location |
|---------|-------------|----------|
| All Metrics Container | `EvalMetrics` dataclass | [src/pybroker/eval.py:684-791]() |
| Evaluation Orchestrator | `EvaluateMixin.evaluate()` | [src/pybroker/eval.py:835-952]() |
| Profit Factor | `profit_factor()` | [src/pybroker/eval.py:145-166]() |
| Sharpe Ratio | `sharpe_ratio()` | [src/pybroker/eval.py:180-204]() |
| Sortino Ratio | `sortino_ratio()` | [src/pybroker/eval.py:206-219]() |
| Max Drawdown (Cash) | `max_drawdown()` | [src/pybroker/eval.py:255-276]() |
| Max Drawdown (%) | `max_drawdown_percent()` | [src/pybroker/eval.py:294-324]() |
| Calmar Ratio | `calmar_ratio()` | [src/pybroker/eval.py:278-291]() |
| Ulcer Index | `ulcer_index()` | [src/pybroker/eval.py:465-481]() |
| UPI | `upi()` | [src/pybroker/eval.py:484-500]() |
| Win/Loss Rates | `win_loss_rate()` | [src/pybroker/eval.py:502-518]() |
| Trade Counts | `winning_losing_trades()` | [src/pybroker/eval.py:520-533]() |
| Profit/Loss Totals | `total_profit_loss()` | [src/pybroker/eval.py:535-550]() |
| Profit/Loss Averages | `avg_profit_loss()` | [src/pybroker/eval.py:552-568]() |
| Largest Win/Loss | `largest_win_loss()` | [src/pybroker/eval.py:570-585]() |
| Max Consecutive Wins/Losses | `max_wins_losses()` | [src/pybroker/eval.py:588-610]() |
| Total Return | `total_return_percent()` | [src/pybroker/eval.py:612-622]() |
| Annual Return | `annual_total_return_percent()` | [src/pybroker/eval.py:624-643]() |
| R-Squared | `r_squared()` | [src/pybroker/eval.py:645-662]() |

Sources: [src/pybroker/eval.py:145-791](), [src/pybroker/eval.py:835-952]()

---

# Page: Bootstrap Analysis

# Bootstrap Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/config.py](src/pybroker/config.py)
- [src/pybroker/eval.py](src/pybroker/eval.py)
- [tests/test_eval.py](tests/test_eval.py)

</details>



The bootstrap analysis system computes statistical confidence intervals for trading performance metrics using randomized resampling. PyBroker implements the bias-corrected and accelerated (BCa) bootstrap method along with jackknife acceleration to calculate robust confidence bounds for profit factor, Sharpe ratio, and maximum drawdown.

For general evaluation metrics, see section 9.1. For strategy configuration regarding bootstrap samples, see section 12.1.

## Overview

Bootstrap analysis operates on bar-level portfolio returns and cash changes to estimate the empirical distribution of performance metrics. The system generates randomized resamples with replacement, computing metrics across replicates to establish confidence intervals at 90%, 95%, and 97.5% levels. 

Calculations are accelerated using Numba JIT-compiled routines defined in `src/pybroker/eval.py` [src/pybroker/eval.py:1-217]().

**Bootstrap Analysis Execution Flow**

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        EVAL["EvaluateMixin.evaluate()"]
        CALC_BARS["_calc_bar_returns() / _calc_bar_changes()"]
        CONF_INTERVALS["_calc_conf_intervals()"]
        DD_CONF["_calc_drawdown_conf()"]
        BCA_BOOT["bca_boot_conf()"]
        DD_CONF_FUNC["drawdown_conf()"]
    end
    
    subgraph "DataFlow"
        PORTFOLIO_DF["portfolio_df"] --> EVAL
        EVAL --> CALC_BARS
        CALC_BARS --> CONF_INTERVALS
        CALC_BARS --> DD_CONF
        CONF_INTERVALS --> BCA_BOOT
        DD_CONF --> DD_CONF_FUNC
    end
    
    EVAL --> BOOTSTRAP_RESULT["BootstrapResult"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure: High-level data flow through `EvaluateMixin` and bootstrap estimation functions.*

Sources: [src/pybroker/eval.py:835-952](), [src/pybroker/eval.py:1104-1124]()

## Core Bootstrap Components and Data Structures

### BootConfIntervals

The `BootConfIntervals` named tuple [src/pybroker/eval.py:23-40]() stores lower and upper bounds for bootstrap confidence intervals across multiple significance tiers:

- `low_2p5`, `high_2p5`: Lower and upper bounds of the 97.5% confidence interval.
- `low_5`, `high_5`: Lower and upper bounds of the 95% confidence interval.
- `low_10`, `high_10`: Lower and upper bounds of the 90% confidence interval.

### Low-Level Resampling Kernels

To avoid materializing large memory buffers for massive time series (e.g., minute bars), PyBroker draws bootstrap indices row-by-row inside JIT-compiled Numba functions:

- `_fill_bootstrap_row(idx, n)` [src/pybroker/eval.py:44-55](): Fills an index array with random integers sampled with replacement from `[0, n)`.
- `_seed_bootstrap(seed)` [src/pybroker/eval.py:58-67](): Seeds Numba's internal random number generator state.
- `_bca_clamp(k, n_boot)` [src/pybroker/eval.py:70-71](): Clamps percentile indices within valid bounds `[0, n_boot - 1]`.

Sources: [src/pybroker/eval.py:23-71]()

## BCa Bootstrap and Jackknife Acceleration

The BCa bootstrap method corrects for both median bias ($z_0$) and skewness via acceleration ($\text{accel}$). Acceleration is computed using leave-one-out jackknife estimates.

**BCa and Jackknife Processing Pipeline**

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        FILL_ROW["_fill_bootstrap_row()"]
        JACK_SHARPE["_jackknife_sharpe()"]
        JACK_PF["_jackknife_profit_factor()"]
        BCA_INTERVALS["_bca_intervals_from_boot()"]
    end
    
    subgraph "AlgorithmSteps"
        INPUT["x: NDArray[np.float64]"] --> FILL_ROW
        INPUT --> JACK_SHARPE
        INPUT --> JACK_PF
        FILL_ROW --> BOOT_REPLICATES["Bootstrap Replicates"]
        JACK_SHARPE --> ACCEL_CALC["Acceleration Factor accel"]
        JACK_PF --> ACCEL_CALC
        BOOT_REPLICATES --> BCA_INTERVALS
        ACCEL_CALC --> BCA_INTERVALS
        BCA_INTERVALS --> CONF_STRUCT["BootConfIntervals"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure: Detailed mapping of BCa bootstrap and jackknife functions.*

### Jackknife Kernels

PyBroker provides specialized JIT-compiled jackknife functions to calculate leave-one-out parameter distributions efficiently:

- `_jackknife_sharpe(x)` [src/pybroker/eval.py:130-148](): Computes leave-one-out Sharpe ratios across input array `x`.
- `_jackknife_profit_factor(x, use_log)` [src/pybroker/eval.py:101-126](): Computes leave-one-out profit factors with optional logarithmic transformation.
- `_jackknife_log_profit_factor(x)` [src/pybroker/eval.py:75-97](): Computes leave-one-out log profit factors.

The acceleration factor $\text{accel}$ is derived from the jackknife values within `_bca_intervals_from_boot` [src/pybroker/eval.py:152-200]() using skewness of the leave-one-out distribution:

$$\text{accel} = \frac{\sum_{i=1}^{n} (\hat{\theta}_{(\cdot)} - \hat{\theta}_{(i)})^3}{6 \left( \sum_{i=1}^{n} (\hat{\theta}_{(\cdot)} - \hat{\theta}_{(i)})^2 \right)^{3/2}}$$

Sources: [src/pybroker/eval.py:44-200]()

## Drawdown Confidence Analysis

Drawdown bootstrap analysis evaluates the distribution of cash and percentage drawdowns using simultaneous resampling of changes and returns.

- `DrawdownConfs`: Holds confidence upper bounds (`q_001`, `q_01`, `q_05`, `q_10`) corresponding to 99.9%, 99%, 95%, and 90% confidence levels.
- `DrawdownMetrics`: Combines cash drawdown confidence (`confs`) and percentage drawdown confidence (`pct_confs`) [src/pybroker/eval.py:333-360]().

Sources: [src/pybroker/eval.py:333-360]()

## Configuration and Integration

Bootstrap sampling is configured via `StrategyConfig.bootstrap_samples` [src/pybroker/config.py:109]() (defaulting to `10_000` samples). During execution, `EvaluateMixin` [src/pybroker/eval.py:835-952]() extracts return and change series, executes the confidence interval routines, and constructs the final `BootstrapResult` container [src/pybroker/eval.py:664-681]().

Sources: [src/pybroker/config.py:15-124](), [src/pybroker/eval.py:664-681](), [src/pybroker/eval.py:835-952]()

---

# Page: Multi-Interval and Parallel Execution

# Multi-Alignment and Parallel Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/interval.py](src/pybroker/interval.py)
- [src/pybroker/parallel.py](src/pybroker/parallel.py)
- [tests/test_interval.py](tests/test_interval.py)
- [tests/test_parallel.py](tests/test_parallel.py)

</details>



This page provides a high-level overview of advanced runtime features in PyBroker, including coarser timeframe compression for multi-interval indicators and models, parallel and distributed execution using `joblib` or `ray`, and Optuna-based parameter optimization. 

As a parent page, this document outlines how these capabilities integrate into the broader execution architecture. For deep technical details, implementation specifics, and usage guides, refer to the child pages:
- [Multiple Time Intervals](#10.1)
- [Parallelization](#10.2)
- [Parameter Optimization](#10.3)

---

## 10.1 Multiple Time Intervals

PyBroker supports multi-interval analysis, allowing strategies to compute indicators and run machine learning models on coarser timeframes (e.g., `5m`, `1h`, or calendar boundaries like `"weekly"` or `"monthly"`) alongside the base execution timeframe. 

Base bars are compressed into aggregated OHLCV structures using `compress_bars` and related helper functions defined in `[src/pybroker/interval.py:1-105]()`. Strategy execution contexts interact with these compressed frames through `IntervalContext` and interval-bound indicators or models (`IntervalBoundIndicator`/`Model`), ensuring that higher-timeframe features do not introduce lookahead bias during backtesting and walk-forward analysis.

For details, see [Multiple Time Intervals](#10.1).

```mermaid
graph TD
    A["BaseTimeframeData"] --> B["compress_bars()"]
    B --> C["TimeframeInterval"]
    C --> D["IntervalData"]
    D --> E["IntervalContext"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for multi-interval data compression.*

Sources: `[src/pybroker/interval.py:1-154]()`

---

## 10.2 Parallelization

To accelerate heavy computational workloads—such as batch indicator generation, multi-symbol model training, and parameter tuning—PyBroker integrates with `joblib` and supports distributed execution via `ray`.

Parallel configurations are managed through the `ParallelConfig` dataclass and modified globally via `set_parallel()` (`[src/pybroker/parallel.py:20-125]()`). Worker state propagation is handled seamlessly across background processes, with mechanisms to filter noisy log warnings (such as `_RayContextWarningFilter`) and ensure that parallel workloads execute safely without breaking strategy scoping.

For details, see [Parallelization](#10.2).

```mermaid
graph TD
    A["UserCall"] --> B["set_parallel()"]
    B --> C["ParallelConfig"]
    C --> D["parallel()"]
    D --> E["JoblibOrRayBackend"]
```
*Figure 2: Natural Language Space to Code Entity Space mapping for execution parallelization.*

Sources: `[src/pybroker/parallel.py:20-167]()`

---

## 10.3 Parameter Optimization

PyBroker integrates with Optuna to provide automated strategy tuning and hyperparameter optimization. Strategies can define search spaces using `Hyperparam` and `hyperparam()` descriptors, which are evaluated concurrently during optimization runs.

Optimization jobs construct objective functions via `make_objective()` and return structured results using `OptimizeResult` and `WindowOptimizeResult` classes. When combined with parallel backends, optimization trials scale across available CPU cores while preserving historical sequence integrity.

For details, see [Parameter Optimization](#10.3).

Sources: `[src/pybroker/parallel.py:20-46]()`

---

# Page: Multiple Time Intervals

# Multiple Time Intervals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/pybroker-multi-interval/SKILL.md](skills/pybroker-multi-interval/SKILL.md)
- [skills/pybroker-multi-interval/assets/multi_interval_template.py](skills/pybroker-multi-interval/assets/multi_interval_template.py)
- [skills/pybroker-multi-interval/references/multi-interval-patterns.md](skills/pybroker-multi-interval/references/multi-interval-patterns.md)
- [src/pybroker/interval.py](src/pybroker/interval.py)
- [tests/test_interval.py](tests/test_interval.py)

</details>



## Purpose and Scope

This wiki page documents PyBroker's multi-timeframe analysis capabilities, which allow trading strategies to execute on a base timeframe while simultaneously incorporating coarser, higher-level time intervals (such as weekly or monthly bars) for trend and regime confirmation. Topics covered include interval grammar, bar compression via `compress_bars`, interval normalization, execution scoping through `IntervalContext`, and lookahead-safe windowing.

Sources: [src/pybroker/interval.py:1-198](), [skills/pybroker-multi-interval/SKILL.md:1-35]()

---

## 1. Interval Grammar and Normalization

PyBroker supports flexible compression intervals via the `TimeframeInterval` type alias, which accepts integers greater than 1, duration strings, and calendar strings [src/pybroker/interval.py:32-42]().

### Interval Formats
- **Integer (`n > 1`)**: Groups every `n` base bars into a single compressed bar [src/pybroker/interval.py:35]().
- **Duration String**: Digits followed by a single unit letter (`s`, `m`, `h`, `d`), such as `"5m"`, `"1h"`, `"30s"`, or `"1d"` [src/pybroker/interval.py:36-37]().
- **Calendar String**: Aligned strictly to calendar boundaries (`"daily"`, `"weekly"`, `"monthly"`, `"quarterly"`, `"yearly"`). Weeks start on Monday, months on the first, quarters in January/April/July/October, and years on January 1 [src/pybroker/interval.py:38-41]().

### Normalization and Validation
Interval inputs are parsed and normalized via internal helper functions like `_normalize_duration_string` [src/pybroker/interval.py:191-198]() and validated against duplication or invalid granularity.

```mermaid
graph TD
    sub:Natural_Language_Space
        NL1["Every 5 Bars"]
        NL2["Duration 5 Minutes"]
        NL3["Calendar Weekly"]
    end

    sub:Code_Entity_Space
        CE1["normalize_interval(5)"]
        CE2["_normalize_duration_string('5m')"]
        CE3["normalize_interval('weekly')"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3

    style NL1 fill:none,stroke:none
    style NL2 fill:none,stroke:none
    style NL3 fill:none,stroke:none
    style CE1 fill:none,stroke:none
    style CE2 fill:none,stroke:none
    style CE3 fill:none,stroke:none
```
*Figure 1: Bridging natural language interval concepts to `pybroker.interval` functions.*

Sources: [src/pybroker/interval.py:32-42](), [src/pybroker/interval.py:191-198](), [tests/test_interval.py:94-146]()

---

## 2. Bar Compression (`compress_bars`)

The framework aggregates base OHLCV arrays and custom columns into higher timeframe bars using zero-copy column views (`_OhlcvArrays`) and structured containers (`CompressedBars`, `CompressedSymbolData`, `IntervalData`) [src/pybroker/interval.py:80-183]().

### Aggregation Semantics
When multiple base bars map to a single compressed interval bin:
- **Open**: First base bar's open price [skills/pybroker-multi-interval/references/multi-interval-patterns.md:98]().
- **High / Low**: Maximum high and minimum low across the bin [skills/pybroker-multi-interval/references/multi-interval-patterns.md:99]().
- **Close**: Last base bar's close price [skills/pybroker-multi-interval/references/multi-interval-patterns.md:100]().
- **Volume**: Sum of base volumes [skills/pybroker-multi-interval/references/multi-interval-patterns.md:101]().
- **Custom Columns**: Last value observed in the period [skills/pybroker-multi-interval/references/multi-interval-patterns.md:103]().

```mermaid
graph TD
    sub:Natural_Language_Space
        NLExtract["Raw Base OHLCV DataFrame"]
        NLAggregate["Group by Calendar or Bar Count"]
        NLStore["Compressed Symbol History"]
    end

    sub:Code_Entity_Space
        CECompress["compress_bars(df, interval)"]
        CEViews["_OhlcvArrays & CompressedBars"]
        CEData["IntervalData.slice_for_test()"]
    end

    NLExtract --> CECompress
    NLAggregate --> CEViews
    NLStore --> CEData

    style NLExtract fill:none,stroke:none
    style NLAggregate fill:none,stroke:none
    style NLStore fill:none,stroke:none
    style CECompress fill:none,stroke:none
    style CEViews fill:none,stroke:none
    style CEData fill:none,stroke:none
```
*Figure 2: Data flow mapping from raw frames to `CompressedBars` and `IntervalData` structures.*

Sources: [src/pybroker/interval.py:80-183](), [skills/pybroker-multi-interval/references/multi-interval-patterns.md:92-104]()

---

## 3. Interval Execution Context (`IntervalContext`)

During strategy execution, higher-timeframe data is accessed via `IntervalContext` objects retrieved through `ctx.interval(interval_name)` [skills/pybroker-multi-interval/references/multi-interval-patterns.md:35-47]().

### Properties and Methods
- `bars`: Count of completed compressed bars (`0` during warmup) [skills/pybroker-multi-interval/references/multi-interval-patterns.md:38]().
- `dates`, `open`, `high`, `low`, `close`, `volume`: NumPy arrays truncated to the last completed compressed bin [skills/pybroker-multi-interval/references/multi-interval-patterns.md:39-40]().
- `indicator(name)`: Retrieves bound indicator values evaluated on this interval [skills/pybroker-multi-interval/references/multi-interval-patterns.md:42]().
- `preds(name)` / `model(name)` / `input(name)`: Accesses model predictions, trained instances, and input feature matrices [skills/pybroker-multi-interval/references/multi-interval-patterns.md:43-44]().

Sources: [skills/pybroker-multi-interval/references/multi-interval-patterns.md:35-47](), [skills/pybroker-multi-interval/SKILL.md:33]()

---

## 4. Lookahead-Safe Interval Windows

To prevent lookahead bias, strategy execution only observes **completed** compressed bars [skills/pybroker-multi-interval/SKILL.md:28](). The trailing, still-forming interval bin is withheld until a base bar from the subsequent period arrives [skills/pybroker-multi-interval/references/multi-interval-patterns.md:105-109]().

- **Warmup Protection**: Interval arrays are empty during initial warmup periods, requiring explicit length guards (e.g., `if len(weekly.close) < 10: return`) [skills/pybroker-multi-interval/assets/multi_interval_template.py:60-61]().
- **Bound Computation**: Indicators and models bound via `.intervals(...)` execute directly on the compressed bars, maintaining strict temporal alignment [skills/pybroker-multi-interval/references/multi-interval-patterns.md:120-130]().

Sources: [skills/pybroker-multi-interval/SKILL.md:28-35](), [skills/pybroker-multi-interval/references/multi-interval-patterns.md:105-130]()

---

# Page: Parallelization

# Parallelization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/notebooks/11. Configuring Parallelization.ipynb](docs/source/notebooks/11. Configuring Parallelization.ipynb)
- [docs/source/notebooks/12. Parameter Optimization.ipynb](docs/source/notebooks/12. Parameter Optimization.ipynb)
- [docs/source/notebooks/13. Margin Trading.ipynb](docs/source/notebooks/13. Margin Trading.ipynb)
- [docs/source/notebooks/14. Modeling Slippage.ipynb](docs/source/notebooks/14. Modeling Slippage.ipynb)
- [docs/source/notebooks/16. Time Series Models.ipynb](docs/source/notebooks/16. Time Series Models.ipynb)
- [docs/source/notebooks/18. Dynamic Symbol Selection.ipynb](docs/source/notebooks/18. Dynamic Symbol Selection.ipynb)
- [src/pybroker/parallel.py](src/pybroker/parallel.py)
- [tests/test_parallel.py](tests/test_parallel.py)

</details>



## Purpose and Scope
PyBroker provides a robust parallel execution architecture built on top of [Joblib](https://joblib.readthedocs.io/) [docs/source/notebooks/11. Configuring Parallelization.ipynb:10-10]() and third-party distributed backends like [Ray](https://www.ray.io/). This engine accelerates compute-heavy workflows including technical indicator calculation, machine learning model training, and strategy parameter optimization across multiple CPU cores [src/pybroker/parallel.py:20-27](). This page details the configuration interface (`ParallelConfig`, `set_parallel`), backend management (`loky`, `ray`), worker state and scope propagation, and performance trade-offs.

---

## 1. Parallel Configuration API

PyBroker exposes global parallel configuration through the `ParallelConfig` dataclass and helper functions in `pybroker.parallel` [src/pybroker/parallel.py:20-129](). 

### `ParallelConfig`
The `ParallelConfig` dataclass holds the runtime configuration parameters governing how tasks are dispatched [src/pybroker/parallel.py:20-46]():
* `n_jobs`: The number of worker jobs. Setting this to `-1` (the default) utilizes all available CPU cores, while `1` forces sequential execution [src/pybroker/parallel.py:32-33]().
* `backend`: The underlying Joblib backend. Defaults to `'loky'`, which executes tasks in separate processes [src/pybroker/parallel.py:34-35]().
* `parallel`: An optional pre-constructed `joblib.Parallel` instance that overrides `n_jobs` and `backend` entirely [src/pybroker/parallel.py:37-40]().

### `set_parallel` and `get_parallel_config`
Global configuration is updated using `set_parallel()` and inspected using `get_parallel_config()` [src/pybroker/parallel.py:51-129]():
* `set_parallel(n_jobs=4)` updates the worker count while preserving the existing backend [tests/test_parallel.py:56-62]().
* It validates that custom `joblib.Parallel` instances return results in submission order (via `return_as='list'` or `'generator'`), protecting against silent data corruption where returned objects mismatch their inputs [src/pybroker/parallel.py:85-97]().
* The `'multiprocessing'` backend is explicitly rejected because its standard `pickle` serializer cannot serialize closure-based tasks dispatched by PyBroker [src/pybroker/parallel.py:100-111]().

```mermaid
graph TD
    A["UserCall: set_parallel"] --> B{{"Check Parameters"}}
    B -->|Parallel Instance| C["Validate return_as order"]
    B -->|n_jobs / backend| D["Validate Backend Availability"]
    D --> E["Reject multiprocessing"]
    D --> F["Store in _config: ParallelConfig"]
    
    sub: "Code Entities"
    style A fill:none,stroke:#333
    style F fill:none,stroke:#333
```
*Sources: [src/pybroker/parallel.py:20-129](), [tests/test_parallel.py:39-81]()*

---

## 2. Joblib and Ray Backends

By default, PyBroker relies on Joblib's `'loky'` backend, which spawns robust worker processes capable of serializing closures via `cloudpickle` [src/pybroker/parallel.py:34-35](), [tests/test_parallel.py:71-74](). 

### External Backends (Ray Integration)
PyBroker supports distributed execution via third-party Joblib backends such as Ray [src/pybroker/parallel.py:35-36](). By initializing Ray and registering its Joblib backend (`ray.util.joblib.register_ray()`), users can seamlessly route parallel indicator computations and optimizations across a Ray cluster [tests/test_parallel.py:84-100]():

```python
import ray
from ray.util.joblib import register_ray
from pybroker import set_parallel

ray.init()
register_ray()
set_parallel(backend="ray", n_jobs=4)
```

### Nesting Protection and Warning Filters
To prevent fork bombs and runaway process creation when parallel tasks spawn sub-tasks, PyBroker's `parallel()` context manager detects nested execution via `_is_nested()` and forces `n_jobs=1` for inner scopes [src/pybroker/parallel.py:157-164](). Additionally, an internal `_RayContextWarningFilter` suppresses harmless warnings emitted by Ray regarding joblib's `context` argument [src/pybroker/parallel.py:132-154]().

```mermaid
graph TD
    A["parallel() Context Manager"] --> B{{"_is_nested() Check"}}
    B -->|True| C["Yield joblib.Parallel(n_jobs=1)"]
    B -->|False| D{{"_config.parallel is not None?"}}
    D -->|Yes| E["Yield _config.parallel"]
    D -->|No| F["Enter joblib.parallel_backend"]

    sub: "Code Entities"
    style A fill:none,stroke:#333
    style F fill:none,stroke:#333
```
*Sources: [src/pybroker/parallel.py:132-199](), [tests/test_parallel.py:84-100]()`

---

## 3. Worker State Propagation and Scope System

When tasks are dispatched across worker boundaries (such as computing indicators per symbol or training machine learning models), global states and scope configurations must be preserved. PyBroker's scope architecture (`StaticScope`, `IndicatorScope`, etc.) ensures that read-only arrays stored in `SymbolArrayStore` are safely serialized or referenced within worker processes.

### Execution Flow and State Handlers
When a parallel dispatch occurs via `parallel()`, closures containing strategy definitions, indicator functions (`_decorate_indicator_fn`), or training callables are serialized and sent to workers [tests/test_parallel.py:109-115]().

```mermaid
graph TD
    A["MainProcess: Strategy Execution"] --> B["IndicatorSet Call / Optimize Trial"]
    B --> C["parallel() Context Manager"]
    C --> D["Joblib / Ray Backend Worker Pool"]
    D --> E["Worker Process: Execute Task Closure"]
    E --> F["Access Serialized Scope & BarData"]
    F --> G["Return Results in Submission Order"]

    sub: "Code Entity Space"
    style A fill:none,stroke:#333
    style D fill:none,stroke:#333
    style G fill:none,stroke:#333
```
*Sources: [src/pybroker/parallel.py:157-199](), [tests/test_parallel.py:109-175]()*

---

## 4. When Parallelism Helps (and Hurts)

Parallel execution is not universally optimal. Understanding workload characteristics prevents unnecessary inter-process communication (IPC) overhead.

### Workloads Benefiting from Parallelism
1. **Indicator Computation per Symbol**: Indicators are computed independently per symbol. Grouping all indicators for a given symbol into a single task and dispatching one task per symbol maximizes core utilization when trading large universes [docs/source/notebooks/11. Configuring Parallelization.ipynb:62-65]().
2. **Model Training**: Training distinct machine learning models or fitting pooled models across large feature matrices benefits greatly from multi-core parallelization.
3. **Parameter Optimization**: Running Optuna grid or random search trials evaluates dozens or hundreds of independent strategy backtests concurrently [docs/source/notebooks/12. Parameter Optimization.ipynb:152-156]().

### When Parallelism Hurts
For small datasets, trivial indicator calculations, or single-symbol backtests, the overhead of serializing data, spawning worker processes via `loky`, and gathering results across IPC channels can exceed the raw compute time. In such scenarios, setting `set_parallel(n_jobs=1)` ensures sequential execution avoids multiprocessing overhead [docs/source/notebooks/11. Configuring Parallelization.ipynb:48-55]().

*Sources: [docs/source/notebooks/11. Configuring Parallelization.ipynb:8-65](), [src/pybroker/parallel.py:20-41]()`

---

# Page: Parameter Optimization

# Parameter Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/notebooks/4. Ranking Long and Short Signals.po](docs/locales/zh_CN/LC_MESSAGES/notebooks/4. Ranking Long and Short Signals.po)
- [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.model.po](docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.model.po)
- [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.optimize.po](docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.optimize.po)
- [src/pybroker/optimize.py](src/pybroker/optimize.py)
- [src/pybroker/slippage.py](src/pybroker/slippage.py)
- [tests/test_optimize.py](tests/test_optimize.py)
- [tests/test_slippage.py](tests/test_slippage.py)

</details>



## Purpose and Scope
This page documents PyBroker's hyperparameter optimization subsystem, built around the Optuna optimization framework [src/pybroker/optimize.py:1-48](). It details how parameters are declared using `Hyperparam` and `hyperparam`, how search spaces and lattices are built and collected from strategies and indicators, how optimization objectives are constructed with `make_objective`, and how results are encapsulated within `OptimizeResult` and `WindowOptimizeResult` [tests/test_optimize.py:14-21]().

---

## 1. Hyperparameter Declaration and Registration (`Hyperparam`, `hyperparam`)
Tunable values for indicators and execution functions are declared using `Hyperparam` instances created via `hyperparam()` [src/pybroker/optimize.py:3-11](). Each hyperparameter is registered globally by name in `StaticScope` and resolves to a concrete `int` or `float` during backtesting or optimization [src/pybroker/optimize.py:3-5]().

The `Hyperparam` dataclass enforces strict validation during initialization (`__post_init__`):
- All fields (`default`, `low`, `high`, `step`) must be either all `int` or all `float` (booleans and other types raise `TypeError`) [src/pybroker/optimize.py:83-105]().
- `step` must be strictly positive [src/pybroker/optimize.py:106-109]().
- `low` cannot exceed `high`, and `high - low` must be an exact multiple of `step` when `low != high` to prevent lattice mismatch [src/pybroker/optimize.py:110-122]().

```mermaid
graph TD
    A["hyperparam(name, default, low, high, step)"] --> B["Hyperparam.__post_init__"]
    B --> C["Type & Bound Validation"]
    C --> D["Global StaticScope Registration"]
    D --> E["Indicator kwargs or Execution hyperparams"]

    sub-class ["Code Entity Space"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E default;
```
*Figure 1: Hyperparameter declaration and registration flow.*

Sources: `src/pybroker/optimize.py:52-123`, `tests/test_optimize.py:14-43`

---

## 2. Search Space Collection and Lattice Resolution
PyBroker inspects strategies, executions, and attached indicators to automatically assemble an Optuna search space [tests/test_optimize.py:71-109](). 

- `collect_hyperparams` gathers all hyperparameter names referenced across a strategy's executions and indicators [tests/test_optimize.py:18]().
- `collect_search_space` filters out fixed parameters (`low == high`) and constructs candidate lattices [tests/test_optimize.py:15,71-91]().
- For floating-point hyperparams, exact `Decimal` arithmetic is used to generate candidate steps, avoiding binary floating-point drift that `optuna.distributions.FloatDistribution` would otherwise reject [src/pybroker/optimize.py:127-142]().

```mermaid
graph TD
    A["Strategy.optimize"] --> B["collect_search_space"]
    B --> C["collect_hyperparams"]
    C --> D["Filter Fixed Parameters low == high"]
    D --> E["Build Decimal Lattice _lattice_values"]
    E --> F["Optuna Sampler Initialization"]

    sub-class ["Code Entity Space"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F default;
```
*Figure 2: Search space collection pipeline.*

Sources: `src/pybroker/optimize.py:124-191`, `tests/test_optimize.py:71-110`

---

## 3. Optimization Workflow and Optuna Integration (`optimize`, `make_objective`)
When `strategy.optimize()` is invoked, data supplied by the `DataSource` is split into training and test windows based on `train_size` [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.optimize.po:135-150]().

- Every Optuna trial evaluates a single combination of hyperparameter values against the training window using a user-provided scoring function (`score_fn`) [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.optimize.po:143-147]().
- `make_objective` packages the objective evaluation loop, handling trial pruning, parameter decoding, and error isolation (e.g., catching trial failures and surfacing descriptive errors rather than Optuna's internal "No trials are completed yet" exception) [tests/test_optimize.py:210-215]().
- The winning parameter set is subsequently replayed on the held-out test window, which `score_fn` never accesses during optimization [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.optimize.po:146-150]().

```mermaid
graph TD
    A["Strategy.optimize"] --> B["make_objective"]
    B --> C["Optuna Trial Loop"]
    C --> D["Backtest Train Window"]
    D --> E["Evaluate score_fn"]
    E --> F["Select Best Parameters"]
    F --> G["Replay on Held-out Test Window"]

    sub-class ["Code Entity Space"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F,G default;
```
*Figure 3: Optuna optimization lifecycle and data split.*

Sources: `tests/test_optimize.py:134-169`, `docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.optimize.po:132-163`

---

## 4. Optimization Results (`OptimizeResult`, `WindowOptimizeResult`)
Optimization execution produces structured result containers that hold study metrics, parameters, trades, orders, and optional bootstrap evaluations [tests/test_optimize.py:154-208]().

- `OptimizeResult`: Encapsulates the global output of an optimization run, including `best_params`, backtest performance metrics on the test set, trade logs, and JSON serialization methods (`to_json`, `to_json_str`) [tests/test_optimize.py:194-207]().
- `WindowOptimizeResult`: Manages window-specific outcomes when performing multi-window or walk-forward parameter tuning.

```mermaid
graph TD
    A["Strategy.optimize"] --> B["OptimizeResult"]
    B --> C["best_params"]
    B --> D["result (BacktestResult)"]
    B --> E["WindowOptimizeResult"]
    D --> F["metrics"]
    D --> G["trades / orders"]
    D --> H["bootstrap (optional)"]

    sub-class ["Code Entity Space"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F,G,H default;
```
*Figure 4: Result container hierarchy.*

Sources: `tests/test_optimize.py:14-21, 154-208`

---

# Page: Common Types and Utilities

# Common Types and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/common.py](src/pybroker/common.py)
- [tests/test_common.py](tests/test_common.py)

</details>



## Purpose and Scope

The `pybroker.common` module serves as the foundational layer of PyBroker, defining core data structures, type-safe enumerations, and utility functions used throughout the entire codebase. These components provide the standardized building blocks for bar data representation, model and indicator identification, order configuration, time-series parsing, and financial quantization.

As a parent page, this document provides a high-level architectural overview of these foundational components. For in-depth technical details, implementation specifics, and extended usage examples, refer to the child pages:
- For core data structures like `BarData`, `IndicatorSymbol`, `ModelSymbol`, `TrainedModel`, and `FeeInfo`, see [Data Types](#11.1).
- For enumerations such as `DataCol`, `PriceType`, `StopType`, `OrderType`, `PositionIntent`, `FeeMode`, `PositionMode`, and `Day`, see [Enumerations](#11.2).
- For parsing, conversion, and validation helpers, see [Utility Functions](#11.3).

**Sources:** [src/pybroker/common.py:1-40](), [src/pybroker/__init__.py:23-31]()

---

## Architectural Overview

The common types and utilities module integrates across all major PyBroker subsystems, providing consistent typing and data wrappers for data ingestion, indicator calculation, machine learning model management, execution contexts, and portfolio tracking.

```mermaid
graph TB
    subgraph "Foundation Layer"
        Common["pybroker.common"]
    end
    
    subgraph "Core Data Structures"
        BarData["BarData"]
        IndSym["IndicatorSymbol"]
        ModSym["ModelSymbol"]
        TrainedModel["TrainedModel"]
        FeeInfo["FeeInfo"]
    end
    
    subgraph "Enumerations"
        DataCol["DataCol"]
        PriceType["PriceType"]
        StopType["StopType"]
        OrderType["OrderType"]
        FeeMode["FeeMode"]
        PosMode["PositionMode"]
    end
    
    subgraph "Utilities"
        DateTime["to_datetime()"]
        Timeframe["parse_timeframe()<br/>to_seconds()"]
        Quantize["quantize()"]
        Validation["verify_data_source_columns()"]
    end
    
    Common --> BarData
    Common --> IndSym
    Common --> ModSym
    Common --> TrainedModel
    Common --> FeeInfo
    Common --> DataCol
    Common --> PriceType
    Common --> StopType
    Common --> OrderType
    Common --> FeeMode
    Common --> PosMode
    Common --> DateTime
    Common --> Timeframe
    Common --> Quantize
    Common --> Validation
```

**Diagram: Architectural relationship of common types and utilities across PyBroker**

**Sources:** [src/pybroker/common.py:1-384]()

---

## 1. Data Types Overview

PyBroker defines several immutable named tuples and structured classes to encapsulate domain objects with strict type safety. These include:
- `BarData` [src/pybroker/common.py:190-230](): Encapsulates OHLCV arrays, VWAP, and custom user columns for efficient vector-based strategy evaluation.
- `IndicatorSymbol` [src/pybroker/common.py:81-90]() and `ModelSymbol` [src/pybroker/common.py:93-102](): Serve as unique composite keys for caching and scoping computed indicators and trained models per ticker symbol.
- `TrainedModel` [src/pybroker/common.py:105-134](): Bundles a trained machine learning model instance with its prediction function (`predict_fn`), feature input columns (`input_cols`), and lag metadata.
- `FeeInfo` [src/pybroker/common.py:160-174](): Passes trade execution details (symbol, shares, fill price, order type) to custom fee calculation functions.

For detailed attributes, instantiation patterns, and usage code snippets, see [Data Types](#11.1).

**Sources:** [src/pybroker/common.py:81-134]()

---

## 2. Enumerations Overview

Enumeration classes in `pybroker.common` ensure valid, self-documenting configuration values across strategies, execution contexts, and portfolio managers:
- **Data Columns & Days**: `DataCol` [src/pybroker/common.py:135-146]() defines standard OHLCV column names (`date`, `symbol`, `open`, `high`, `low`, `close`, `volume`, `vwap`), while `Day` [src/pybroker/common.py:148-158]() maps weekdays to integer indices (`MON = 0` through `SUN = 6`).
- **Pricing and Stops**: `PriceType` [src/pybroker/common.py:160-180]() specifies order fill reference prices (`OPEN`, `CLOSE`, `LOW`, `HIGH`, `MIDDLE`, `AVERAGE`), and `StopType` [src/pybroker/common.py:182-196]() categorizes stop exits (`BAR`, `LOSS`, `PROFIT`, `TRAILING`).
- **Orders and Intent**: `OrderType` [src/pybroker/common.py:198-216]() and `PositionIntent` [src/pybroker/common.py:218-228]() track order classifications and position opening/closing directions.
- **Fees and Positions**: `FeeMode` [src/pybroker/common.py:145-158]() and `PositionMode` [src/pybroker/common.py:176-188]() configure brokerage fee structures (`ORDER_PERCENT`, `PER_ORDER`, `PER_SHARE`) and permitted position directions (`DEFAULT`, `LONG_ONLY`, `SHORT_ONLY`).

For complete mapping tables and configuration contexts, see [Enumerations](#11.2).

**Sources:** [src/pybroker/common.py:135-228]()

---

## 3. Utility Functions Overview

PyBroker provides a robust suite of utility helpers supporting data ingestion, time-series analysis, and numerical safety:
- **Time and Date Conversion**: `to_datetime()` [src/pybroker/common.py:232-246]() normalizes string, `datetime`, `np.datetime64`, and `pd.Timestamp` values into standard Python `datetime` objects.
- **Timeframe Parsing**: `parse_timeframe()` [src/pybroker/common.py:258-291]() and `to_seconds()` [src/pybroker/common.py:293-320]() convert human-readable timeframe strings (e.g., `"1h 30m"`) into structured unit tuples and total seconds.
- **Financial Quantization**: `quantize()` [src/pybroker/common.py:322-336]() rounds DataFrame monetary columns to cent precision using Python `Decimal` logic (`_CENTS`) [src/pybroker/common.py:78](), preventing floating-point drift.
- **Data Validation**: `verify_data_source_columns()` [src/pybroker/common.py:338-356]() and `verify_date_range()` [src/pybroker/common.py:358-365]() validate dataframes and temporal bounds prior to backtesting.

For function signatures, error handling, and test examples, see [Utility Functions](#11.3).

**Sources:** [src/pybroker/common.py:230-384]()

---

# Page: Data Types

# Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/common.py](src/pybroker/common.py)
- [tests/test_common.py](tests/test_common.py)

</details>



## Purpose and Scope

This page documents the fundamental data structures used throughout PyBroker to represent market data, identifiers, and metadata. These types are defined in `src/pybroker/common.py` [src/pybroker/common.py:1-229]() and serve as the foundation for data flow between system components.

This page covers:
- **Identifier types** (`IndicatorSymbol`, `ModelSymbol`) for uniquely identifying indicators and models
- **Model data types** (`TrainedModel`) for managing trained ML models
- **Bar data structures** (`BarData`) for time-series OHLCV data
- **Fee calculation types** (`FeeInfo`) for transaction cost modeling
- **Type conversion and validation utilities** for datetime, decimal, and column verification

For enumeration types (`DataCol`, `PriceType`, `StopType`, etc.), see [Enumerations](#11.2). For configuration data structures, see [Strategy Configuration](#12.1).

Sources: `[src/pybroker/common.py:1-229]()`

---

## Identifier Types

PyBroker uses lightweight `NamedTuple` types to create composite identifiers that uniquely identify entities across symbols. These identifiers serve as keys in caches and data structures throughout the system.

### IndicatorSymbol

The `IndicatorSymbol` class [src/pybroker/common.py:81-91]() pairs an indicator name with a ticker symbol, creating a unique identifier for indicator values computed for a specific symbol.

```python
class IndicatorSymbol(NamedTuple):
    ind_name: str
    symbol: str
```

**Usage Context:** This identifier is used as a key in indicator caches and scope dictionaries to store and retrieve computed indicator values. When a strategy requests an indicator by name for a symbol, the system internally uses `IndicatorSymbol` to look up cached values.

Sources: `[src/pybroker/common.py:81-91]()`

### ModelSymbol

The `ModelSymbol` class [src/pybroker/common.py:93-103]() pairs a model name with a ticker symbol, creating a unique identifier for models trained or predictions generated for a specific symbol.

```python
class ModelSymbol(NamedTuple):
    model_name: str
    symbol: str
```

**Usage Context:** This identifier is used as a key in model caches to store trained model instances and in prediction scopes to store model predictions per symbol.

Sources: `[src/pybroker/common.py:93-103]()`

### Diagram: Identifier Flow from Code Definition to Execution

```mermaid
graph "IdentifierFlow" {
  "indicator()" [label="IndicatorDefinitionFunction"]
  "model()" [label="ModelDefinitionFunction"]
  "IndicatorSymbol" [label="IndicatorSymbol(ind_name, symbol)"]
  "ModelSymbol" [label="ModelSymbol(model_name, symbol)"]
  "IndicatorScope" [label="IndicatorScope"]
  "PredictionScope" [label="PredictionScope"]

  "indicator()" --> "IndicatorSymbol"
  "model()" --> "ModelSymbol"
  "IndicatorSymbol" --> "IndicatorScope"
  "ModelSymbol" --> "PredictionScope"
}
```

Sources: `[src/pybroker/common.py:81-103]()`

---

## Model Data Types

### TrainedModel

The `TrainedModel` class [src/pybroker/common.py:105-133]() encapsulates a trained machine learning model instance along with its metadata and prediction configuration.

```python
class TrainedModel(NamedTuple):
    name: str
    instance: Any
    predict_fn: Optional[Callable[[Any, Union[pd.DataFrame, NDArray]], NDArray]]
    input_cols: Optional[tuple[str]]
    per_bar: bool = False
    lag_columns: Optional[tuple[str, ...]] = None
```

**Field Descriptions:**

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `str` | Unique name identifying the model |
| `instance` | `Any` | The trained model object |
| `predict_fn` | `Optional[Callable]` | Custom function to override default prediction |
| `input_cols` | `Optional[tuple[str]]` | Names of input columns for feature extraction |
| `per_bar` | `bool` | If `True`, predictions are made incrementally once per bar |
| `lag_columns` | `Optional[tuple[str, ...]]` | Names of columns that lag features were built from |

Sources: `[src/pybroker/common.py:105-133]()`

---

## Bar Data Structure

### BarData

The `BarData` class represents time-series OHLCV market data using NumPy arrays for optimal performance during vector computations and indicator execution. Unit tests verifying `BarData` and custom field attributes are located in `tests/test_common.py` [tests/test_common.py:30-51]().

```python
class BarData:
    def __init__(
        self,
        date: NDArray[np.datetime64],
        open: NDArray[np.float64],
        high: NDArray[np.float64],
        low: NDArray[np.float64],
        close: NDArray[np.float64],
        volume: Optional[NDArray[np.float64]],
        vwap: Optional[NDArray[np.float64]],
        **kwargs,
    ):
        ...
```

Sources: `[tests/test_common.py:30-51]()`

---

## Fee Calculation Types

### FeeInfo

Transaction fees and order costs are modeled using fee parameters and optional custom callback functions. The fee calculation context processes trade execution details to determine incurred costs.

Sources: `[src/pybroker/common.py:1-229]()`

---

## Type Conversion and Validation Utilities

PyBroker provides helper functions for parsing timeframes, converting datetime objects, handling decimals, quantizing values, and verifying data source columns.

- `parse_timeframe` [tests/test_common.py:135-147]()
- `to_datetime` [tests/test_common.py:208-212]()
- `to_decimal` [tests/test_common.py:190-204]()
- `quantize` [tests/test_common.py:219-245]()
- `verify_data_source_columns` [tests/test_common.py:25-27]()

### Diagram: Data Type and Utility Relationships

```mermaid
graph "TypeRelationships" {
  "BarData" [label="BarData(date, open, close)"]
  "IndicatorSymbol" [label="IndicatorSymbol(ind_name, symbol)"]
  "ModelSymbol" [label="ModelSymbol(model_name, symbol)"]
  "TrainedModel" [label="TrainedModel(name, instance, predict_fn)"]
  "to_datetime" [label="to_datetime(date_val)"]
  "quantize" [label="quantize(df, col, round)"]

  "BarData" --> "IndicatorSymbol"
  "TrainedModel" --> "ModelSymbol"
  "to_datetime" --> "BarData"
  "quantize" --> "BarData"
}
```

Sources: `[src/pybroker/common.py:1-229]`, `[tests/test_common.py:1-252]()`

---

# Page: Enumerations

# Enumerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/common.py](src/pybroker/common.py)
- [tests/test_common.py](tests/test_common.py)

</details>



## Purpose and Scope

This document describes the enumeration types defined in PyBroker that provide standardized constants for configuration, data access, and trading logic. These enumerations enforce type safety and consistency throughout the framework.

For information about other common types like `BarData`, `IndicatorSymbol`, and `TrainedModel`, see [Data Types](#11.1). For utility functions like date conversion and timeframe parsing, see [Utility Functions](#11.3).

All enumerations documented here are defined in [src/pybroker/common.py:135-228]().

---

## Enumeration Overview

PyBroker defines several enumeration classes that serve different purposes in the trading framework:

```mermaid
graph TB
    subgraph "Data Access"
        DataCol["DataCol<br/>Column Names"]
    end
    
    subgraph "Order Execution"
        PriceType["PriceType<br/>Fill Price Types"]
        StopType["StopType<br/>Stop Order Types"]
        OrderType["OrderType<br/>Order Type Classifications"]
        PositionIntent["PositionIntent<br/>Position Intent of an Order"]
    end
    
    subgraph "Portfolio Configuration"
        FeeMode["FeeMode<br/>Fee Calculation"]
        PositionMode["PositionMode<br/>Trading Modes"]
    end
    
    subgraph "Time Management"
        Day["Day<br/>Weekdays"]
    end
    
    DataCol --> DataSource[DataSource Implementations]
    DataCol --> Scope[Scope System]
    
    PriceType --> ExecContext[ExecContext]
    PriceType --> Portfolio[Portfolio]
    
    StopType --> ExecContext
    StopType --> Portfolio

    OrderType --> Portfolio
    PositionIntent --> Portfolio
    
    FeeMode --> StrategyConfig[StrategyConfig]
    FeeMode --> Portfolio
    
    PositionMode --> StrategyConfig
    PositionMode --> Portfolio
    
    Day --> Strategy[Strategy/Walkforward]
```

**Enumeration Categories and Usage**

| Enumeration | Category | Primary Usage |
|-------------|----------|---------------|
| `DataCol` | Data Access | Standardized column names for data sources |
| `PriceType` | Order Execution | Specifying fill prices in execution context |
| `StopType` | Order Execution | Defining stop order behavior |
| `OrderType` | Order Execution | Order classifications |
| `PositionIntent` | Order Execution | Position intent of an order |
| `FeeMode` | Portfolio Configuration | Fee calculation methodology |
| `PositionMode` | Portfolio Configuration | Long-only, short-only, or both |
| `Day` | Time Management | Day-of-week filtering |

**Sources:** [src/pybroker/common.py:135-228]()

---

## DataCol Enumeration

The `DataCol` enumeration defines standardized column names for market data used throughout PyBroker. All `DataSource` implementations must provide data with these column names.

### Definition

[src/pybroker/common.py:135-146]()

```python
class DataCol(Enum):
    """Default data column names."""

    DATE = "date"
    SYMBOL = "symbol"
    OPEN = "open"
    HIGH = "high"
    LOW = "low"
    CLOSE = "close"
    VOLUME = "volume"
    VWAP = "vwap"
```

### Column Descriptions

| Column | Value | Description | Required |
|--------|-------|-------------|----------|
| `DATE` | `"date"` | Timestamp of the bar | Yes |
| `SYMBOL` | `"symbol"` | Ticker symbol identifier | Yes |
| `OPEN` | `"open"` | Opening price of the bar | Yes |
| `HIGH` | `"high"` | Highest price during the bar | Yes |
| `LOW` | `"low"` | Lowest price during the bar | Yes |
| `CLOSE` | `"close"` | Closing price of the bar | Yes |
| `VOLUME` | `"volume"` | Trading volume during the bar | No |
| `VWAP` | `"vwap"` | Volume-weighted average price | No |

### Usage in Data Sources

The `DataCol` enumeration is used by data verification functions to validate that DataFrames contain all required columns:

```mermaid
flowchart LR
    DataSource["DataSource.query"] --> DataFrame["pandas.DataFrame"]
    DataFrame --> Validate["verify_data_source_columns"]
    Validate --> CheckCols["Check for:<br/>SYMBOL, DATE<br/>OPEN, HIGH<br/>LOW, CLOSE"]
    CheckCols --> Pass["Validation Pass"]
    CheckCols --> Fail["ValueError:<br/>Missing Columns"]
    Pass --> Scope["ColumnScope"]
```

**Sources:** [src/pybroker/common.py:135-146]()

---

## PriceType Enumeration

The `PriceType` enumeration specifies which price from a bar should be used as the fill price when placing orders through `ExecContext`.

### Definition

[src/pybroker/common.py:160-180]()

```python
class PriceType(Enum):
    """Enumeration of price types used to specify fill price with
    :class:`pybroker.context.ExecContext`.

    Attributes:
        OPEN: Open price of the current bar.
        LOW: Low price of the current bar.
        HIGH: High price of the current bar.
        CLOSE: Close price of the current bar.
        MIDDLE: Midpoint between low price and high price of the current bar.
        AVERAGE: Average of open, low, high, and close prices of the current
            bar.
    """

    OPEN = "open"
    LOW = "low"
    HIGH = "high"
    CLOSE = "close"
    MIDDLE = "middle"
    AVERAGE = "average"
```

### Price Calculation Methods

| PriceType | Value | Calculation | Use Case |
|-----------|-------|-------------|----------|
| `OPEN` | `"open"` | Bar open price | Simulate market-on-open orders |
| `LOW` | `"low"` | Bar low price | Conservative buy fills |
| `HIGH` | `"high"` | Bar high price | Conservative sell fills |
| `CLOSE` | `"close"` | Bar close price | Default fill price |
| `MIDDLE` | `"middle"` | `(high + low) / 2` | Mid-range estimate |
| `AVERAGE` | `"average"` | `(open + high + low + close) / 4` | Overall bar average |

### Usage with ExecContext

```mermaid
graph LR
    ExecFn["exec_fn<br/>(User Strategy)"] --> SetBuy["ctx.buy_shares = 100"]
    SetBuy --> SetPrice["ctx.fill_price = PriceType.MIDDLE"]
    SetPrice --> ExecResult["ExecResult"]
    ExecResult --> Portfolio["Portfolio.buy"]
    Portfolio --> PriceScope["PriceScope"]
    PriceScope --> Calculate["Calculate fill price:<br/>(high + low) / 2"]
    Calculate --> FillOrder["Fill Order"]
```

Users set the `fill_price` property on `ExecContext` using a `PriceType` value. The framework then calculates the actual price based on the bar's OHLC data.

**Sources:** [src/pybroker/common.py:160-180]()

---

## StopType Enumeration

The `StopType` enumeration defines the types of stop orders that can be attached to positions for automated exit conditions.

### Definition

[src/pybroker/common.py:182-196]()

```python
class StopType(Enum):
    """Stop types.

    Attributes:
        BAR: Stop that triggers after n bars.
        LOSS: Stop loss.
        PROFIT: Take profit.
        TRAILING: Trailing stop loss.
    """

    BAR = "bar"
    LOSS = "loss"
    PROFIT = "profit"
    TRAILING = "trailing"
```

### Stop Type Behaviors

| StopType | Value | Trigger Condition | Purpose |
|----------|-------|-------------------|---------|
| `BAR` | `"bar"` | After N bars elapsed | Time-based exit |
| `LOSS` | `"loss"` | Price moves against position by threshold | Limit losses |
| `PROFIT` | `"profit"` | Price moves in favor by threshold | Lock in profits |
| `TRAILING` | `"trailing"` | Price reverses from favorable peak | Follow trends |

**Sources:** [src/pybroker/common.py:182-196]()

---

## OrderType Enumeration

The `OrderType` enumeration classifies the types of orders generated and managed within the portfolio engine.

### Definition

[src/pybroker/common.py:198-216]()

```python
class OrderType(Enum):
    """Order type classifications.

    Attributes:
        MARKET: Market order.
        LIMIT: Limit order.
        STOP_BAR: Bar stop triggered order.
        STOP_LOSS: Stop loss triggered order.
        STOP_PROFIT: Take profit triggered order.
        STOP_TRAILING: Trailing stop triggered order.
    """

    MARKET = "market"
    LIMIT = "limit"
    STOP_BAR = "stop_bar"
    STOP_LOSS = "stop_loss"
    STOP_PROFIT = "stop_profit"
    STOP_TRAILING = "stop_trailing"
```

**Sources:** [src/pybroker/common.py:198-216]()

---

## PositionIntent Enumeration

The `PositionIntent` enumeration defines the intended direction and action of an order regarding long and short positions.

### Definition

[src/pybroker/common.py:218-228]()

*(Note: Additional members `SELL_TO_OPEN` and `SELL_TO_CLOSE` are defined in the codebase following line 228).*

```python
class PositionIntent(Enum):
    """Position intent of an order.

    Attributes:
        BUY_TO_OPEN: Buy to open a long position.
        BUY_TO_CLOSE: Buy to close a short position.
        SELL_TO_OPEN: Sell to open a short position.
        SELL_TO_CLOSE: Sell to close a long position.
    """

    BUY_TO_OPEN = "buy_to_open"
    BUY_TO_CLOSE = "buy_to_close"
```

**Sources:** [src/pybroker/common.py:218-228]()

---

## Day Enumeration

The `Day` enumeration provides named constants for days of the week, used primarily in walkforward analysis and date filtering.

### Definition

[src/pybroker/common.py:148-158]()

```python
class Day(Enum):
    """Enumeration of days."""

    MON = 0
    TUES = 1
    WEDS = 2
    THURS = 3
    FRI = 4
    SAT = 5
    SUN = 6
```

### Day Values

| Day | Value | Description |
|-----|-------|-------------|
| `MON` | `0` | Monday |
| `TUES` | `1` | Tuesday |
| `WEDS` | `2` | Wednesday |
| `THURS` | `3` | Thursday |
| `FRI` | `4` | Friday |
| `SAT` | `5` | Saturday |
| `SUN` | `6` | Sunday |

**Sources:** [src/pybroker/common.py:148-158]()

---

## Enumeration Usage Summary

The following diagram shows how major enumerations flow through the strategy execution lifecycle:

```mermaid
graph TB
    subgraph "Configuration Phase"
        StratConfig["StrategyConfig"]
    end
    
    subgraph "Data Phase"
        DataSource["DataSource.query"]
        DataSource --> CheckCols["Validate DataCol columns:<br/>SYMBOL, DATE, OPEN,<br/>HIGH, LOW, CLOSE"]
        CheckCols --> DataFrame["pandas.DataFrame"]
    end
    
    subgraph "Execution Phase"
        ExecContext["ExecContext"]
        ExecContext --> SetPrice["fill_price: PriceType"]
        ExecContext --> SetStops["Stops: StopType"]
        ExecContext --> Signals["buy_shares / sell_shares"]
    end
    
    subgraph "Portfolio Phase"
        Portfolio["Portfolio"]
        Portfolio --> GetPrice["Get Fill Price:<br/>Based on PriceType"]
        GetPrice --> FillOrder["Fill Order"]
        FillOrder --> CheckStops["Check StopType<br/>Conditions"]
    end
    
    DataFrame --> ExecContext
    SetPrice --> Portfolio
    SetStops --> Portfolio
    Signals --> Portfolio
```

**Sources:** [src/pybroker/common.py:135-228]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/common.py](src/pybroker/common.py)
- [tests/test_common.py](tests/test_common.py)

</details>



This page documents the utility functions provided by PyBroker for common operations throughout the framework. These utilities handle date/time conversion, timeframe parsing, numeric quantization, data validation, and parallel processing configuration.

For information about the core data types these utilities operate on, see [Data Types](#11.1). For the enumerations used as constants and configuration values, see [Enumerations](#11.2).

## Overview

PyBroker provides a collection of utility functions in `src/pybroker/common.py` that support various framework operations. These functions fall into five main categories:

| Category | Functions | Purpose |
|----------|-----------|---------|
| **Date/Time** | `to_datetime()`, `parse_timeframe()`, `to_seconds()` | Convert and parse date/time values and timeframe strings |
| **Numeric** | `to_decimal()`, `quantize()` | Convert and round numeric values for precise calculations |
| **Validation** | `verify_data_source_columns()`, `verify_date_range()` | Validate data integrity and configuration |
| **Parallel Processing** | `default_parallel()` | Configure joblib parallel execution |
| **Data Processing** | `get_unique_sorted_dates()` | Extract and process date sequences |

These utilities are used extensively throughout PyBroker's subsystems, providing consistent behavior for common operations across data sources, indicators, models, and strategy execution.

Sources: [src/pybroker/common.py:1-229](), [tests/test_common.py:1-252]()

## System Integration

The following diagram bridges the natural language conceptual space to the actual code entities in `src/pybroker/common.py` and dependent modules:

```mermaid
graph TB
    subgraph "CodeEntitySpace [src/pybroker/common.py]"
        DateUtils["to_datetime()<br/>parse_timeframe()<br/>to_seconds()"]
        NumUtils["to_decimal()<br/>quantize()"]
        ValidationUtils["verify_data_source_columns()<br/>verify_date_range()"]
        ParallelUtils["default_parallel()"]
        DataUtils["get_unique_sorted_dates()"]
    end
    
    subgraph "Subsystems"
        DataSource["DataSource Implementations"]
        Strategy["Strategy System"]
        IndicatorsMixin["IndicatorsMixin"]
        ModelsMixin["ModelsMixin"]
        Portfolio["Portfolio / Order Processing"]
    end
    
    DataSource --> ValidationUtils
    DataSource --> DateUtils
    DataSource --> DataUtils
    
    Strategy --> DateUtils
    Strategy --> ValidationUtils
    
    IndicatorsMixin --> ParallelUtils
    ModelsMixin --> ParallelUtils
    
    Portfolio --> NumUtils
```

Sources: [src/pybroker/common.py:1-229](), [tests/test_common.py:1-252]()

## Date and Time Utilities

### to_datetime()

The `to_datetime()` function provides unified conversion of various date representations to Python `datetime` objects. This ensures consistent date handling across different data sources and user inputs.

Sources: [src/pybroker/common.py:1-229](), [tests/test_common.py:190-217]()

**Supported Input Types:**

| Input Type | Conversion Method |
|------------|------------------|
| `str` | Parsed via `pd.to_datetime()` |
| `datetime` | Returned as-is |
| `np.datetime64` | Converted via `pd.Timestamp` |
| `pd.Timestamp` | Converted via `to_pydatetime()` |

**Error Handling:** Raises `TypeError` if an unsupported date type is provided.

### Timeframe Parsing

PyBroker uses a flexible timeframe string format to specify time periods. The `parse_timeframe()` and `to_seconds()` functions work together to interpret these strings using regex patterns (`_tf_pattern`) and unit mapping dictionaries (`_tf_abbr`, `_TF_UNITS`, `_TF_SECONDS`) [src/pybroker/common.py:62-77]().

```mermaid
flowchart LR
    Input["Timeframe String<br/>'1h 30m'"]
    Parse["parse_timeframe()"]
    Parts["List of Tuples<br/>[(1, 'hour'), (30, 'min')]"]
    Convert["to_seconds()"]
    Seconds["Total Seconds<br/>5400"]
    
    Input --> Parse
    Parse --> Parts
    Parts --> Convert
    Convert --> Seconds
    
    subgraph "Validation"
        Pattern["Regex Pattern<br/>_tf_pattern"]
        Abbr["Unit Abbreviations<br/>_tf_abbr"]
    end
    
    Parse --> Pattern
    Parse --> Abbr
```

Sources: [src/pybroker/common.py:62-77](), [tests/test_common.py:135-188]()

**Supported Time Units:**

| Abbreviation | Full Unit | Seconds |
|--------------|-----------|---------|
| `s` / `sec` | seconds | 1 |
| `m` / `min` | minutes | 60 |
| `h` / `hour` | hours | 3,600 |
| `d` / `day` | days | 86,400 |
| `w` / `week` | weeks | 604,800 |

**Example Timeframe Strings:**
- `"1h 30m"` → 5,400 seconds (1.5 hours)
- `"1day 2h 3min"` → 93,780 seconds
- `"10week"` → 6,048,000 seconds
- `"30s"` → 30 seconds

**Validation Rules:**
- Each unit can appear at most once
- Units must be separated by spaces
- Values must be positive integers
- Invalid formats raise `ValueError`

Sources: [src/pybroker/common.py:62-77](), [tests/test_common.py:135-188]()

## Numeric Conversion and Quantization

### to_decimal() and quantize()

The `to_decimal()` function converts numeric values to Python `Decimal` objects for precise financial calculations, avoiding floating-point precision issues [tests/test_common.py:23-27]().

The `quantize()` function rounds DataFrame column values using `Decimal` quantization (`_CENTS = Decimal(".01")`), which is essential for price calculations in backtesting [src/pybroker/common.py:78](), [tests/test_common.py:219-252]().

```mermaid
flowchart TD
    Input["Input Value<br/>int, float, or Decimal"]
    CheckType{"Type?"}
    
    Input --> CheckType
    
    CheckType -->|Decimal| ReturnAsIs["Return as-is"]
    CheckType -->|int| DirectConvert["Decimal(value)"]
    CheckType -->|float| StringConvert["Decimal(str(value))"]
    
    ReturnAsIs --> Output["Decimal Output"]
    DirectConvert --> Output
    StringConvert --> Output
```

**Parameters for `quantize()`:**
- `df`: DataFrame containing the column to quantize
- `col`: Name of the column to quantize
- `round`: If `True`, round to nearest cent (`_CENTS`); if `False`, convert without rounding

**Error Handling:** Raises `ValueError` if the specified column is not found in the DataFrame.

Sources: [src/pybroker/common.py:78](), [tests/test_common.py:23-27](), [tests/test_common.py:219-252]()

## Data Validation

Validation helpers ensure data integrity before executing backtests or loading data sources.

- **`verify_data_source_columns()`**: Validates that required columns (`symbol`, `date`, `open`, `high`, `low`, `close`) are present in input DataFrames [tests/test_common.py:25-25]().
- **`verify_date_range()`**: Validates that `start_date` is on or before `end_date` [tests/test_common.py:26-26]().

Sources: [tests/test_common.py:25-26]()

## Parallel Processing and Data Processing

PyBroker utilizes `joblib` for parallel execution via helper configuration functions, and extracts unique sorted dates for chronological bar iteration across Pandas versions.

```mermaid
flowchart LR
    IndicatorsMixin["IndicatorsMixin / ModelsMixin"] --> DefaultParallel["default_parallel()"]
    DefaultParallel --> Joblib["joblib.Parallel<br/>backend='loky'"]
    Joblib --> Workers["Worker Processes"]
```

Sources: [src/pybroker/common.py:1-229](), [tests/test_common.py:1-252]()

## Error Summary

| Function | Error Type | Condition |
|----------|-----------|-----------|
| `to_datetime()` | `TypeError` | Unsupported date type |
| `parse_timeframe()` | `ValueError` | Invalid timeframe format |
| `quantize()` | `ValueError` | Column not found in DataFrame |
| `verify_data_source_columns()` | `ValueError` | Missing required columns |
| `verify_date_range()` | `ValueError` | start_date > end_date |

Sources: [src/pybroker/common.py:1-229](), [tests/test_common.py:1-252]()

---

# Page: Configuration and Customization

# Configuration and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/pybroker.common.rst](docs/source/reference/pybroker.common.rst)
- [docs/source/reference/pybroker.config.rst](docs/source/reference/pybroker.config.rst)
- [docs/source/reference/pybroker.context.rst](docs/source/reference/pybroker.context.rst)
- [docs/source/reference/pybroker.eval.rst](docs/source/reference/pybroker.eval.rst)
- [docs/source/reference/pybroker.portfolio.rst](docs/source/reference/pybroker.portfolio.rst)
- [docs/source/reference/pybroker.scope.rst](docs/source/reference/pybroker.scope.rst)
- [docs/source/reference/pybroker.strategy.rst](docs/source/reference/pybroker.strategy.rst)
- [src/pybroker/config.py](src/pybroker/config.py)
- [src/pybroker/eval.py](src/pybroker/eval.py)
- [tests/test_eval.py](tests/test_eval.py)

</details>



PyBroker provides multiple configuration and customization mechanisms that control strategy execution behavior, global system settings, and execution flow. This page provides a high-level overview of configuration options across strategy settings, global parameters, and execution hooks. 

For detailed documentation, refer to the following child pages:
- [Strategy Configuration](#12.1) — Document StrategyConfig options including initial cash, fee modes, delays, position limits, margin, and bootstrap settings
- [Global Parameters and Scope](#12.2) — Explain StaticScope, param/clear_params, custom column registration, and logging/progress bar control
- [Execution Hooks](#12.3) — Detail before_exec, after_exec, and pos_size_handler hooks for customizing strategy execution flow

## Configuration Architecture

PyBroker's configuration system is organized into three primary layers that interact with core execution components.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserCode["User Application Code"]
    end
    
    subgraph "CodeEntitySpace"
        StrategyConfig["StrategyConfig<br/>[src/pybroker/config.py:15-124]()"]
        StaticScope["StaticScope<br/>[src/pybroker/scope.py:44-190]()"]
        Strategy["Strategy<br/>[src/pybroker/strategy.py:840-1092]()"]
        ExecContext["ExecContext<br/>[src/pybroker/context.py:4-150]()"]
        PosSizeContext["PosSizeContext<br/>[src/pybroker/context.py:151-200]()"]
    end
    
    UserCode --> StrategyConfig
    UserCode --> StaticScope
    StrategyConfig --> Strategy
    StaticScope --> Strategy
    Strategy --> ExecContext
    Strategy --> PosSizeContext
```

**Sources:** [src/pybroker/config.py:15-124](), [src/pybroker/scope.py:44-190](), [src/pybroker/strategy.py:840-1092]()

## 1. Strategy Configuration

Strategy behavior is governed by the `StrategyConfig` dataclass (`[src/pybroker/config.py:15-124]()`), which controls execution parameters such as initial capital, fee schedules, position limits, leverage, and order delays. These parameters are verified during strategy initialization (`[src/pybroker/strategy.py:871-899]()`) before backtesting or walkforward analysis commences.

For complete details on configuration properties, see [Strategy Configuration](#12.1).

**Sources:** [src/pybroker/config.py:15-124](), [src/pybroker/strategy.py:871-899]()

## 2. Global Parameters and Scope

Global system-wide configurations, registries, caching layers, and user-defined parameters are managed via the `StaticScope` singleton (`[src/pybroker/scope.py:44-190]()`). It handles custom column registrations, logging levels, progress bar visibility, and parameter states.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        StaticScope["StaticScope<br/>[src/pybroker/scope.py:44-190]()"]
        ParamAPI["param() / clear_params()<br/>[src/pybroker/scope.py:192-229]()"]
        Registries["_indicators / _model_sources<br/>[src/pybroker/scope.py:60-90]()"]
    end
    
    StaticScope --> ParamAPI
    StaticScope --> Registries
```

For complete details on global scope management, see [Global Parameters and Scope](#12.2).

**Sources:** [src/pybroker/scope.py:44-229]()

## 3. Execution Hooks

Custom callbacks allow users to inject custom logic into the per-bar execution lifecycle. Hooks such as `before_exec_fn`, `after_exec_fn`, and `pos_size_handler` interact directly with execution contexts (`[src/pybroker/context.py]`) to inspect portfolio state and alter trade execution flow.

For detailed documentation on hooks, see [Execution Hooks](#12.3).

**Sources:** [src/pybroker/strategy.py:275-461](), [src/pybroker/context.py:4-200]()

---

# Page: Strategy Configuration

# Strategy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/pybroker.common.rst](docs/source/reference/pybroker.common.rst)
- [docs/source/reference/pybroker.config.rst](docs/source/reference/pybroker.config.rst)
- [docs/source/reference/pybroker.context.rst](docs/source/reference/pybroker.context.rst)
- [docs/source/reference/pybroker.eval.rst](docs/source/reference/pybroker.eval.rst)
- [docs/source/reference/pybroker.portfolio.rst](docs/source/reference/pybroker.portfolio.rst)
- [docs/source/reference/pybroker.scope.rst](docs/source/reference/pybroker.scope.rst)
- [docs/source/reference/pybroker.strategy.rst](docs/source/reference/pybroker.strategy.rst)
- [src/pybroker/config.py](src/pybroker/config.py)
- [src/pybroker/eval.py](src/pybroker/eval.py)
- [tests/test_eval.py](tests/test_eval.py)

</details>



## Purpose and Scope

This document details the `StrategyConfig` class (`[src/pybroker/config.py:16-124]()`), which provides comprehensive control over backtesting behavior in PyBroker. The configuration options covered here control portfolio initialization, brokerage fee calculations, order execution timing, position limits, margin and leverage, interest accrual, and result/recording settings.

For information about global system parameters and scope management, see [Global Parameters and Scope](#12.2). For customizing execution flow with callback functions, see [Execution Hooks](#12.3).

Sources: `[src/pybroker/config.py:1-124]()`

---

## Overview

The `StrategyConfig` class is a dataclass that encapsulates all configuration parameters for strategy backtesting (`[src/pybroker/config.py:15-16]()`). When creating a `Strategy` instance, an optional `StrategyConfig` can be passed to customize backtesting behavior. If no config is provided, default values are used.

```mermaid
graph TB
    User["User Code"]
    Strategy["Strategy Instance"]
    Config["StrategyConfig"]
    Backtest["backtest_executions()"]
    Portfolio["Portfolio Instance"]
    
    User -->|"Creates with config parameter"| Strategy
    User -->|"Optionally creates"| Config
    Config -->|"Passed to __init__"| Strategy
    Strategy -->|"Uses config settings"| Backtest
    Strategy -->|"Initializes with config.initial_cash"| Portfolio
    Backtest -->|"Applies config.buy_delay"| Backtest
    Backtest -->|"Applies config.fee_mode"| Portfolio
    Backtest -->|"Enforces config.max_long_positions"| Portfolio
    
    style Config fill:#f9f9f9
```

**Diagram: StrategyConfig Integration with Strategy and Portfolio**

Sources: `[src/pybroker/config.py:16-124]()`

---

## Configuration Structure

The `StrategyConfig` dataclass contains categories of configuration options:

| Category | Configuration Options | Purpose |
|----------|----------------------|---------|
| Portfolio Initialization | `initial_cash` | Sets starting capital for backtests |
| Fee Structure | `fee_mode`, `fee_amount` | Controls brokerage fee calculations |
| Order Timing | `buy_delay`, `sell_delay` | Simulates realistic order execution delays |
| Position Limits | `max_long_positions`, `max_short_positions`, `position_mode` | Enforces portfolio position constraints |
| Margin & Leverage | `leverage`, `interest_rate`, `bars_per_year` | Configures buying power, loans, and interest accrual |
| Share Handling | `enable_fractional_shares`, `round_fill_price` | Controls share quantity precision and pricing |
| Exit Behavior | `exit_on_last_bar`, `exit_cover_fill_price`, `exit_sell_fill_price` | Defines end-of-backtest position handling |
| Result Options | `return_signals`, `return_stops`, `round_test_result`, `record_portfolio_bars`, `record_position_bars` | Includes additional data and snapshots in backtest results |
| Bootstrap | `bootstrap_samples` | Configures statistical confidence intervals |

Sources: `[src/pybroker/config.py:97-124]()`

---

## Portfolio Initialization

### initial_cash

**Type:** `float`  
**Default:** `100_000`  
**Validation:** Must be greater than 0 (`[src/pybroker/strategy.py:872-873]()`)

Sets the initial cash balance for the portfolio at the start of a backtest.

```python
config = StrategyConfig(initial_cash=50_000)
strategy = Strategy(data_source, start_date, end_date, config)
```

Sources: `[src/pybroker/config.py:97]()`, `[src/pybroker/strategy.py:872-873]()`

---

## Fee Configuration

PyBroker supports fee modes defined via `FeeMode` or custom callables (`[src/pybroker/config.py:98-100]()`):

- **`FeeMode.ORDER_PERCENT`**: Fee is a percentage of the order amount.
- **`FeeMode.PER_ORDER`**: Fee is a fixed amount per order.
- **`FeeMode.PER_SHARE`**: Fee is a constant amount per share in the order.
- **`Callable[[FeeInfo], Decimal]`**: Fees are calculated using a custom function receiving `FeeInfo` (`[src/pybroker/common.py:30-40]()`).
- **`None`**: Fees are disabled (default).

```python
def custom_fee(info: FeeInfo) -> Decimal:
    order_value = info.shares * info.fill_price
    return order_value * Decimal("0.001")

config = StrategyConfig(fee_mode=custom_fee)
```

Sources: `[src/pybroker/config.py:98-101]()`, `[src/pybroker/common.py:30-40]()`

---

## Order Execution Timing

### buy_delay and sell_delay

- **`buy_delay` (`int`, default `1`)**: Number of bars before placing an order for a buy signal (`[src/pybroker/config.py:107]()`).
- **`sell_delay` (`int`, default `1`)**: Number of bars before placing an order for a sell signal (`[src/pybroker/config.py:108]()`).

Both must be `> 0`.

Sources: `[src/pybroker/config.py:107-108]()`

---

## Position Limits and Position Mode

- **`max_long_positions` (`Optional[int]`, default `None`)**: Limits maximum concurrent long positions (`[src/pybroker/config.py:105]()`).
- **`max_short_positions` (`Optional[int]`, default `None`)**: Limits maximum concurrent short positions (`[src/pybroker/config.py:106]()`).
- **`position_mode` (`PositionMode`, default `PositionMode.DEFAULT`)**: Supports `DEFAULT`, `LONG_ONLY`, or `SHORT_ONLY` (`[src/pybroker/config.py:104]()`).

Sources: `[src/pybroker/config.py:104-106]()`

---

## Margin, Leverage, and Interest

### leverage

**Type:** `float`  
**Default:** `1.0`  
**Validation:** Must be `>= 1.0` (`[src/pybroker/config.py:121]()`)

Account leverage multiplier for buying power on long and short positions. `2.0` allows positions up to 2x equity.

### interest_rate and bars_per_year

- **`interest_rate` (`float`, default `0.0`)**: Annual interest rate applied to net cash balance (`cash - margin_loan`) (`[src/pybroker/config.py:122]()`).
- **`bars_per_year` (`Optional[int]`, default `None`)**: Number of observations per year used to annualize metrics and accrue interest per bar (`[src/pybroker/config.py:117]()`). Required when `interest_rate` is set.

Sources: `[src/pybroker/config.py:117-122]()`

---

## Share Handling

- **`enable_fractional_shares` (`bool`, default `False`)**: Allows trading fractional shares (useful for crypto) (`[src/pybroker/config.py:102]()`).
- **`round_fill_price` (`bool`, default `True`)**: Rounds fill prices to the nearest cent (`[src/pybroker/config.py:103]()`).

Sources: `[src/pybroker/config.py:102-103]()`

---

## Exit Behavior

- **`exit_on_last_bar` (`bool`, default `False`)**: Automatically exits open positions on the last bar (`[src/pybroker/config.py:110]()`).
- **`exit_cover_fill_price` / `exit_sell_fill_price`**: Fill price type or callable for closing positions on the last bar (`[src/pybroker/config.py:111-116]()`).

Sources: `[src/pybroker/config.py:110-116]()`

---

## Result and Recording Options

- **`return_signals` (`bool`, default `False`)**: Returns bar data, indicators, and predictions with test results (`[src/pybroker/config.py:118]()`).
- **`return_stops` (`bool`, default `False`)**: Returns stop information with test results (`[src/pybroker/config.py:119]()`).
- **`round_test_result` (`bool`, default `True`)**: Rounds test result values to the nearest cent (`[src/pybroker/config.py:120]()`).
- **`record_portfolio_bars` (`bool`, default `False`)**: Appends full `PortfolioBar` snapshots (`[src/pybroker/config.py:123]()`).
- **`record_position_bars` (`bool`, default `False`)**: Appends full `PositionBar` snapshots (`[src/pybroker/config.py:124]()`).

Sources: `[src/pybroker/config.py:118-124]()`

---

## Bootstrap Analysis Configuration

### bootstrap_samples

**Type:** `int`  
**Default:** `10_000` (`[src/pybroker/config.py:109]()`)

Number of samples used to compute bootstrap metrics and confidence intervals.

Sources: `[src/pybroker/config.py:109]()`

---

## Summary

The `StrategyConfig` class provides structured configuration across cash initialization, fee structures, delays, position limits, leverage, margin, and evaluation parameters (`[src/pybroker/config.py:16-124]()`).

Sources: `[src/pybroker/config.py:16-124]()`

---

# Page: Global Parameters and Scope

# Global Parameters and Scope

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/log.py](src/pybroker/log.py)
- [src/pybroker/scope.py](src/pybroker/scope.py)
- [tests/fixtures.py](tests/fixtures.py)
- [tests/test_log.py](tests/test_log.py)
- [tests/test_scope.py](tests/test_scope.py)

</details>



## Purpose

This document explains PyBroker's global state management system, centered around the `StaticScope` singleton class. It covers global parameter storage, custom data column registration, and logging control. These features allow users to configure system-wide settings and share state across strategy executions.

For strategy-specific configuration options like initial cash and fees, see [Strategy Configuration](#12.1). For execution hooks that customize per-bar strategy behavior, see [Execution Hooks](#12.3).

**Sources:** [src/pybroker/scope.py:1-230](), [src/pybroker/__init__.py:68-76]()

---

## StaticScope: The Global Registry

`StaticScope` is a singleton class that serves as PyBroker's central registry for global state and object references. It stores indicators, models, caches, data columns, parameters, and the logging configuration. All major subsystems access `StaticScope` to retrieve registered objects and settings.

**Sources:** [src/pybroker/scope.py:44-189]()

### Singleton Pattern

The `StaticScope` class implements the singleton pattern to ensure only one instance exists throughout the application lifecycle:

```python
@classmethod
def instance(cls) -> "StaticScope":
    """Returns singleton instance."""
    if cls.__instance is None:
        cls.__instance = StaticScope()
    return cls.__instance
```

All global functions (e.g., `param()`, `register_columns()`) internally call `StaticScope.instance()` to access the singleton.

**Sources:** [src/pybroker/scope.py:184-189]()

### Registry Contents

The following diagram shows what `StaticScope` stores and how different subsystems interact with it:

```mermaid
graph TB
    subgraph "StaticScope Singleton"
        Logger["logger<br/>Logger instance"]
        DataSourceCache["data_source_cache<br/>diskcache.Cache"]
        IndicatorCache["indicator_cache<br/>diskcache.Cache"]
        ModelCache["model_cache<br/>diskcache.Cache"]
        Indicators["_indicators<br/>dict[str, Indicator]"]
        ModelSources["_model_sources<br/>dict[str, ModelSource]"]
        DefaultCols["default_data_cols<br/>frozenset[str]"]
        CustomCols["custom_data_cols<br/>set[str]"]
        Params["_params<br/>dict[str, Any]"]
    end
    
    subgraph "Subsystems"
        Strategy["Strategy"]
        IndicatorsMixin["IndicatorsMixin"]
        ModelsMixin["ModelsMixin"]
        ColumnScope["ColumnScope"]
        ExecContext["ExecContext"]
    end
    
    Strategy -->|"lookup indicators"| Indicators
    Strategy -->|"lookup models"| ModelSources
    IndicatorsMixin -->|"cache computed values"| IndicatorCache
    ModelsMixin -->|"cache trained models"| ModelCache
    ColumnScope -->|"fetch data"| DataSourceCache
    ColumnScope -->|"validate columns"| DefaultCols
    ColumnScope -->|"validate columns"| CustomCols
    ExecContext -->|"read parameters"| Params
    Strategy -->|"log events"| Logger
```
*Diagram 1: StaticScope subsystem data and reference bindings.*

**Sources:** [src/pybroker/scope.py:66-89]()

### StaticScope Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `logger` | `Logger` | Event logging instance with progress bar support |
| `data_source_cache` | `Optional[Cache]` | Disk cache for data retrieved from `DataSource` |
| `data_source_cache_ns` | `str` | Namespace for data source cache |
| `indicator_cache` | `Optional[Cache]` | Disk cache for computed indicator values |
| `indicator_cache_ns` | `str` | Namespace for indicator cache |
| `model_cache` | `Optional[Cache]` | Disk cache for trained models |
| `model_cache_ns` | `str` | Namespace for model cache |
| `default_data_cols` | `frozenset[str]` | Default OHLCV columns (date, open, high, low, close, volume, vwap) |
| `custom_data_cols` | `set[str]` | User-registered custom data columns |
| `_indicators` | `dict[str, Indicator]` | Registry of indicator definitions by name |
| `_model_sources` | `dict[str, ModelSource]` | Registry of model sources by name |
| `_params` | `dict[str, Any]` | Global parameters accessible during strategy execution |
| `_cols_frozen` | `bool` | Flag preventing column registration when strategy is running |

**Sources:** [src/pybroker/scope.py:66-89]()

---

## Global Parameters

PyBroker provides a global parameter system for storing and retrieving configuration values that need to be shared across strategy executions or accessed from within execution functions.

**Sources:** [src/pybroker/scope.py:171-229]()

### Setting and Getting Parameters

The `param()` function both sets and retrieves global parameters:

```python
# Set a parameter
param('threshold', 0.75)

# Get a parameter
value = param('threshold')  # Returns 0.75

# Get non-existent parameter
result = param('nonexistent')  # Returns None
```

**Sources:** [src/pybroker/scope.py:222-224](), [tests/test_scope.py:105-120]()

### Parameter Use Cases

Common use cases for global parameters include:

1. **Sharing configuration across strategies**: Store thresholds, weights, or other values that multiple strategies need to access.

2. **Passing data to execution functions**: Since execution functions have a fixed signature, global parameters provide a way to pass additional configuration.

3. **Dynamic parameter updates**: Change parameter values between strategy runs without modifying code.

4. **Model hyperparameters**: Store model configuration that needs to be accessed during training or prediction.

### Implementation Details

The `param()` function delegates to `StaticScope.param()`:

```python
def param(name: str, value: Optional[Any] = _EMPTY_PARAM) -> Optional[Any]:
    """Get or set a global parameter."""
    return StaticScope.instance().param(name, value)
```

The implementation uses a sentinel value `_EMPTY_PARAM` to distinguish between getting and setting:

```python
def param(
    self, name: str, value: Optional[Any] = _EMPTY_PARAM
) -> Optional[Any]:
    """Get or set a global parameter."""
    if value is _EMPTY_PARAM:
        return self._params.get(name, None)
    self._params[name] = value
    return value
```

**Sources:** [src/pybroker/scope.py:41](), [src/pybroker/scope.py:171-178](), [src/pybroker/scope.py:222-224]()

### Clearing Parameters

Use `clear_params()` to remove all global parameters:

```python
param('alpha', 0.1)
param('beta', 0.2)

clear_params()

param('alpha')  # Returns None
```

**Sources:** [src/pybroker/scope.py:227-229](), [tests/test_scope.py:522-528]()

---

## Custom Data Column Registration

PyBroker maintains a registry of valid data column names to validate data from `DataSource` implementations. While default OHLCV columns are pre-registered, custom columns must be explicitly registered before use.

**Sources:** [src/pybroker/scope.py:76-87](), [src/pybroker/scope.py:133-155]()

### Default Data Columns

The following columns are registered by default:

| Column Name | DataCol Enum | Description |
|-------------|--------------|-------------|
| `date` | `DataCol.DATE` | Timestamp of the bar |
| `open` | `DataCol.OPEN` | Opening price |
| `high` | `DataCol.HIGH` | Highest price |
| `low` | `DataCol.LOW` | Lowest price |
| `close` | `DataCol.CLOSE` | Closing price |
| `volume` | `DataCol.VOLUME` | Trading volume |
| `vwap` | `DataCol.VWAP` | Volume-weighted average price |

**Sources:** [src/pybroker/scope.py:76-86]()

### Registering Custom Columns

Use `register_columns()` to add custom column names:

```python
from pybroker import register_columns

# Register single column
register_columns('adj_close')

# Register multiple columns
register_columns('rsi', 'macd', 'signal')

# Register from list
register_columns(['volume_sma', 'price_momentum'])
```

The function accepts flexible argument patterns:

```python
def register_columns(names: Union[str, Iterable[str]], *args):
    """Registers ``names`` of user-defined data columns."""
    StaticScope.instance().register_custom_cols(names, *args)
```

**Sources:** [src/pybroker/scope.py:212-214](), [tests/test_scope.py:45-52]()

### Unregistering Custom Columns

Use `unregister_columns()` to remove custom column names:

```python
from pybroker import unregister_columns

# Unregister single column
unregister_columns('adj_close')

# Unregister multiple columns
unregister_columns('rsi', 'macd')

# Unregister from list
unregister_columns(['volume_sma', 'price_momentum'])
```

**Sources:** [src/pybroker/scope.py:217-219](), [tests/test_scope.py:65-72]()

### Column Registration Lifecycle

The following diagram illustrates how column registration integrates with strategy execution:

```mermaid
stateDiagram-v2
    [*] --> Unfrozen: "InitialState"
    
    Unfrozen --> Unfrozen: "register_columns() allowed"
    Unfrozen --> Unfrozen: "unregister_columns() allowed"
    Unfrozen --> Frozen: "Strategy.backtest() or Strategy.walkforward() called"
    
    state Frozen {
        [*] --> Executing: "freeze_data_cols()"
        Executing --> Executing: "Column registration throws ValueError"
        Executing --> [*]: "Strategy completes"
    }
    
    Frozen --> Unfrozen: "unfreeze_data_cols()"
    Unfrozen --> [*]: "End"
```
*Diagram 2: State transitions for data column freezing and modification protections.*

**Sources:** [src/pybroker/scope.py:157-169]()

### Frozen Column Protection

During strategy execution, column registration is frozen to prevent mid-execution modifications:

```python
def _verify_unfrozen_cols(self):
    if self._cols_frozen:
        raise ValueError("Cannot modify columns when strategy is running.")
```

Attempting to register or unregister columns while a strategy is running raises a `ValueError`:

```python
# This will raise ValueError during strategy execution
register_columns('new_column')
# ValueError: Cannot modify columns when strategy is running.
```

**Sources:** [src/pybroker/scope.py:157-159](), [tests/test_scope.py:55-62](), [tests/test_scope.py:75-82]()

### Accessing All Columns

The `all_data_cols` property returns all registered column names:

```python
@property
def all_data_cols(self) -> frozenset[str]:
    """All registered data column names."""
    return self.default_data_cols | self.custom_data_cols
```

This property is used throughout the codebase to validate that data contains all expected columns.

**Sources:** [src/pybroker/scope.py:152-155]()

---

## Logging and Progress Bar Control

PyBroker provides global functions to control event logging and progress bar display. These functions modify the `Logger` instance stored in `StaticScope`.

**Sources:** [src/pybroker/scope.py:192-209]()

### Logging Control

Enable or disable event logging:

```python
from pybroker import enable_logging, disable_logging

# Enable logging (default)
enable_logging()

# Disable logging
disable_logging()
```

When logging is disabled, PyBroker suppresses informational messages but still raises exceptions for errors.

**Sources:** [src/pybroker/scope.py:192-199](), [tests/test_scope.py:85-92]()

### Progress Bar Control

Enable or disable progress bar display:

```python
from pybroker import enable_progress_bar, disable_progress_bar

# Enable progress bar (default)
enable_progress_bar()

# Disable progress bar
disable_progress_bar()
```

The progress bar appears during long-running operations like indicator computation, model training, and backtesting. Disabling it is useful in production environments or when output needs to be captured cleanly.

**Sources:** [src/pybroker/scope.py:202-209](), [tests/test_scope.py:95-102]()

### Global Function to StaticScope Mapping

The following diagram shows how global control functions map to `StaticScope` methods:

```mermaid
graph LR
    subgraph "PublicAPI"
        enable_logging["enable_logging()"]
        disable_logging["disable_logging()"]
        enable_progress_bar["enable_progress_bar()"]
        disable_progress_bar["disable_progress_bar()"]
        register_columns["register_columns()"]
        unregister_columns["unregister_columns()"]
        param_fn["param()"]
        clear_params_fn["clear_params()"]
    end
    
    subgraph "StaticScope"
        logger["logger.enable()"]
        logger_disable["logger.disable()"]
        logger_pb_enable["logger.enable_progress_bar()"]
        logger_pb_disable["logger.disable_progress_bar()"]
        register_custom_cols["register_custom_cols()"]
        unregister_custom_cols["unregister_custom_cols()"]
        param_method["param()"]
        clear_params_method["clear_params()"]
    end
    
    enable_logging --> logger
    disable_logging --> logger_disable
    enable_progress_bar --> logger_pb_enable
    disable_progress_bar --> logger_pb_disable
    register_columns --> register_custom_cols
    unregister_columns --> unregister_custom_cols
    param_fn --> param_method
    clear_params_fn --> clear_params_method
```
*Diagram 3: Mapping of global helper entrypoints to StaticScope methods.*

**Sources:** [src/pybroker/scope.py:192-229]()

---

## Integration with Strategy Execution

`StaticScope` plays a critical role throughout strategy execution. The following diagram shows how different execution phases interact with the global scope:

```mermaid
sequenceDiagram
    participant User
    participant Strategy
    participant StaticScope
    participant Indicator
    participant ModelSource
    participant ColumnScope
    participant ExecContext
    
    User->>StaticScope: "register_columns('custom_col')"
    User->>StaticScope: "param('threshold', 0.8)"
    
    User->>Indicator: "indicator('my_ind', fn)"
    Indicator->>StaticScope: "set_indicator(indicator)"
    
    User->>ModelSource: "model('my_model', train_fn, indicators)"
    ModelSource->>StaticScope: "set_model_source(source)"
    
    User->>Strategy: "backtest()"
    Strategy->>StaticScope: "freeze_data_cols()"
    
    Strategy->>StaticScope: "get_indicator('my_ind')"
    StaticScope-->>Strategy: "Indicator instance"
    
    Strategy->>StaticScope: "get_model_source('my_model')"
    StaticScope-->>Strategy: "ModelSource instance"
    
    Strategy->>ColumnScope: "bar_data_from_data_columns()"
    ColumnScope->>StaticScope: "all_data_cols"
    StaticScope-->>ColumnScope: "default_data_cols | custom_data_cols"
    
    Strategy->>ExecContext: "create context"
    ExecContext->>StaticScope: "param('threshold')"
    StaticScope-->>ExecContext: "0.8"
    
    Strategy->>StaticScope: "unfreeze_data_cols()"
```
*Diagram 4: Interaction sequence between components and StaticScope during backtest initialization and execution.*

**Sources:** [src/pybroker/scope.py:44-789]()

### Key Integration Points

1. **Indicator Registration**: When users define indicators via `indicator()`, the resulting `Indicator` object is stored in `StaticScope._indicators` by name.

2. **Model Registration**: When users define models via `model()`, the resulting `ModelSource` object is stored in `StaticScope._model_sources` by name.

3. **Column Validation**: `ColumnScope` queries `StaticScope.all_data_cols` to validate that all expected columns exist in the data.

4. **Parameter Access**: Execution functions can retrieve global parameters by calling `param()` within their logic.

5. **Cache Access**: All caching operations (data source, indicator, model) use the `Cache` instances stored in `StaticScope`.

**Sources:** [src/pybroker/scope.py:91-131](), [src/pybroker/scope.py:152-155](), [src/pybroker/scope.py:232-331]()

---

## API Reference

### Global Functions

| Function | Description |
|----------|-------------|
| `enable_logging()` | Enables event logging |
| `disable_logging()` | Disables event logging |
| `enable_progress_bar()` | Enables progress bar display |
| `disable_progress_bar()` | Disables progress bar display |
| `register_columns(names, *args)` | Registers custom data column names |
| `unregister_columns(names, *args)` | Unregisters custom data column names |
| `param(name, value=None)` | Gets or sets a global parameter |
| `clear_params()` | Clears all global parameters |

**Sources:** [src/pybroker/scope.py:192-229]()

### StaticScope Methods

| Method | Description |
|--------|-------------|
| `instance()` | Returns the singleton instance |
| `set_indicator(indicator)` | Stores an `Indicator` by name |
| `has_indicator(name)` | Checks if an `Indicator` is registered |
| `get_indicator(name)` | Retrieves an `Indicator` by name |
| `get_indicator_names(model_name)` | Returns indicator names for a model |
| `set_model_source(source)` | Stores a `ModelSource` by name |
| `has_model_source(name)` | Checks if a `ModelSource` is registered |
| `get_model_source(name)` | Retrieves a `ModelSource` by name |
| `register_custom_cols(names, *args)` | Registers custom column names |
| `unregister_custom_cols(names, *args)` | Unregisters custom column names |
| `freeze_data_cols()` | Prevents column modification |
| `unfreeze_data_cols()` | Allows column modification |
| `param(name, value)` | Gets or sets a parameter |
| `clear_params()` | Clears all parameters |

**Sources:** [src/pybroker/scope.py:91-182]()

---

# Page: Execution Hooks

# Execution Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



## Purpose and Scope

Execution hooks provide customization points in the per-bar execution flow of a strategy backtest. They enable cross-symbol logic and portfolio-level risk management that runs before, after, or instead of standard execution functions.

PyBroker supports three types of execution hooks:
- **before_exec**: Runs before all execution functions on each bar `[src/pybroker/strategy.py:318-319]()`
- **after_exec**: Runs after all execution functions on each bar `[src/pybroker/strategy.py:327-328]()`
- **pos_size_handler**: Determines position sizes for pending buy/sell signals `[src/pybroker/strategy.py:275-288]()`

For information about defining strategy execution functions, see [Creating Strategies](#3.1). For details on the complete execution lifecycle, see [Execution Lifecycle](#3.4).

Sources: [src/pybroker/strategy.py:275-390](), [src/pybroker/strategy.py:1002-1041]()

---

## Hook Registration

Execution hooks are registered on a `Strategy` instance using setter methods:

| Method | Hook Type | Parameter Type | Description |
|--------|-----------|----------------|-------------|
| `set_before_exec()` | before_exec | `Callable[[Mapping[str, ExecContext]], None]` | Sets function to run before execution functions |
| `set_after_exec()` | after_exec | `Callable[[Mapping[str, ExecContext]], None]` | Sets function to run after execution functions |
| `set_pos_size_handler()` | pos_size_handler | `Callable[[PosSizeContext], None]` | Sets function to determine position sizes |

All hooks are optional. Passing `None` to any setter disables that hook.

Sources: [src/pybroker/strategy.py:1002-1012](), [src/pybroker/strategy.py:1014-1024](), [src/pybroker/strategy.py:1030-1041]()

---

## Execution Order and Data Flow

```mermaid
stateDiagram-v2
    [*] --> CheckStops: "Bar N starts"
    
    CheckStops --> BeforeExec: "portfolio.check_stops()"
    
    BeforeExec --> ExecuteFunctions: "before_exec_fn(active_ctxs)"
    note right of BeforeExec
        Receives Mapping[str, ExecContext]
        Can modify context data
    end note
    
    ExecuteFunctions --> AfterExec: "exec_fn(ctx) for each symbol"
    note right of ExecuteFunctions
        Each exec_fn sets signals:
        buy_shares, sell_shares, etc.
    end note
    
    AfterExec --> CollectResults: "after_exec_fn(active_ctxs)"
    note right of AfterExec
        Receives Mapping[str, ExecContext]
        Can modify context data
    end note
    
    CollectResults --> PosSize: "ctx.to_result() per symbol"
    note right of CollectResults
        Converts ExecContext to ExecResult
        Collects buy/sell signals
    end note
    
    PosSize --> ScheduleOrders: "pos_size_handler(pos_ctx)"
    note right of PosSize
        Receives PosSizeContext
        Can modify share quantities
    end note
    
    ScheduleOrders --> [*]: "Orders scheduled for future execution"
    note right of ScheduleOrders
        Orders placed after buy_delay/sell_delay
    end note
```

**Execution Flow Details:**

1. **Check Stops**: Existing stop orders are evaluated and triggered if conditions are met `[src/pybroker/strategy.py:289-315]()`
2. **Before Exec**: `before_exec_fn` runs with all active symbols' contexts `[src/pybroker/strategy.py:318-319]()`
3. **Execute Functions**: Each symbol's `exec_fn` runs and sets buy/sell signals on its `ExecContext` `[src/pybroker/strategy.py:320-326]()`
4. **After Exec**: `after_exec_fn` runs with all active symbols' contexts `[src/pybroker/strategy.py:327-328]()`
5. **Collect Results**: Each `ExecContext` is converted to an `ExecResult` containing the signals `[src/pybroker/strategy.py:329-350]()`
6. **Position Sizing**: `pos_size_handler` runs with all pending signals and can adjust share quantities `[src/pybroker/strategy.py:275-288]()`
7. **Schedule Orders**: Orders are scheduled for execution on a future bar based on configured delays `[src/pybroker/strategy.py:351-390]()`

Sources: [src/pybroker/strategy.py:275-390](), [src/pybroker/strategy.py:318-328]()

---

## before_exec Hook

### Purpose

The `before_exec` hook runs before any execution functions on each bar. It receives a mapping of all active symbols to their `ExecContext` instances for the current bar `[src/pybroker/strategy.py:318-319]()`.

### Function Signature

```python
def before_exec_fn(contexts: Mapping[str, ExecContext]) -> None:
    """
    Args:
        contexts: Dict mapping ticker symbols to ExecContext instances
    """
    pass
```

### Use Cases

- **Cross-symbol analysis**: Access data from multiple symbols simultaneously
- **Pre-execution state checks**: Validate portfolio conditions before trading logic
- **Shared data preparation**: Calculate values used by multiple execution functions
- **Session initialization**: Set shared session variables

### Context Access

The `before_exec` function receives a read-write mapping where:
- **Keys**: Ticker symbols (strings) for all symbols with data on the current bar
- **Values**: `ExecContext` instances with bar data, indicators, predictions, and portfolio state `[src/pybroker/context.py:62-156]()`

Each `ExecContext` is mutable and changes made in `before_exec` persist into the execution functions.

### Execution Behavior

- Runs once per bar after stop checking but before any `exec_fn` calls `[src/pybroker/strategy.py:318-319]()`
- Only receives contexts for symbols with data on the current bar
- Has access to the same `ExecContext` instances that will be passed to execution functions
- Can read/write to `ctx.session` for each symbol to share data

Sources: [src/pybroker/strategy.py:318-319](), [src/pybroker/strategy.py:1002-1012](), [src/pybroker/context.py:62-156]()

---

## after_exec Hook

### Purpose

The `after_exec` hook runs after all execution functions on each bar. It receives the same mapping of symbols to `ExecContext` instances, allowing inspection or modification of signals before they are processed `[src/pybroker/strategy.py:327-328]()`.

### Function Signature

```python
def after_exec_fn(contexts: Mapping[str, ExecContext]) -> None:
    """
    Args:
        contexts: Dict mapping ticker symbols to ExecContext instances
    """
    pass
```

### Use Cases

- **Signal validation**: Review buy/sell signals before order placement
- **Cross-symbol signal filtering**: Cancel signals based on portfolio-wide conditions
- **Signal modification**: Adjust share quantities, fill prices, or stop settings
- **Logging and monitoring**: Record execution state for analysis

### Context Access

The `after_exec` function receives the same mapping as `before_exec`:
- **Keys**: Ticker symbols (strings) for all symbols with data on the current bar
- **Values**: `ExecContext` instances after execution functions have set signals `[src/pybroker/context.py:62-156]()`

At this point, each `ExecContext` may have buy/sell signals set via attributes like `buy_shares`, `sell_shares`, `stop_loss`, etc. `[src/pybroker/context.py:62-156]()`

### Execution Behavior

- Runs once per bar after all `exec_fn` calls complete `[src/pybroker/strategy.py:327-328]()`
- Only receives contexts for symbols with data on the current bar
- Can modify signals before they are converted to `ExecResult` instances
- Changes to `ExecContext` attributes affect the orders that get placed

Sources: [src/pybroker/strategy.py:327-328](), [src/pybroker/strategy.py:1014-1024](), [src/pybroker/context.py:62-156]()

---

## pos_size_handler Hook

### Purpose

The `pos_size_handler` hook determines the final share quantities for buy and sell signals. It receives a `PosSizeContext` containing all pending signals and can modify the number of shares for each order `[src/pybroker/strategy.py:275-288]()`.

### Function Signature

```python
def pos_size_handler(ctx: PosSizeContext) -> None:
    """
    Args:
        ctx: PosSizeContext with access to pending signals and portfolio state
    """
    pass
```

### Use Cases

- **Position limits**: Enforce maximum number of concurrent positions
- **Risk allocation**: Distribute capital across signals based on risk metrics
- **Kelly criterion**: Calculate optimal position sizes based on win rate and payoff
- **Equal weighting**: Set all positions to equal dollar amounts
- **Volatility-based sizing**: Adjust positions based on symbol volatility

### Execution Behavior

Position sizing occurs after all signals are collected and sorted by score:

```mermaid
graph LR
    A["CollectExecResults"] --> B["SortbyScore"]
    B --> C["CreatePosSizeContext"]
    C --> D["CallPosSizeHandler"]
    D --> E["ApplySetSharesChanges"]
    E --> F["ScheduleOrders"]
```

- Runs once per bar if there are any buy or sell signals `[src/pybroker/strategy.py:275-288]()`
- Buy signals and sell signals are sorted separately by score (highest first) `[src/pybroker/strategy.py:263-274]()`
- Respects position limits when iterating signals `[src/pybroker/strategy.py:263-274]()`
- Changes made via `set_shares()` modify the final order quantities `[src/pybroker/strategy.py:275-288]()`

Sources: [src/pybroker/strategy.py:263-288](), [src/pybroker/context.py:415-533]()

---

## Position Sizing Workflow

```mermaid
sequenceDiagram
    participant BM as "BacktestMixin"
    participant Signals as "ExecResultCollections"
    participant PSC as "PosSizeContext"
    participant Handler as "pos_size_handler"
    participant Portfolio as "Portfolio"

    BM->>BM: "Collect buy/sell signals"
    BM->>Signals: "Sort by score (highest first)"
    
    alt "Has pos_size_handler"
        BM->>PSC: "set_pos_size_ctx_data(buy_results, sell_results)"
        Note over PSC: "Creates ExecSignal instances<br/>from ExecResults"
        
        BM->>Handler: "pos_size_handler(pos_ctx)"
        
        Handler->>PSC: "signals() - iterate signals"
        PSC-->>Handler: "yield ExecSignal instances"
        
        Handler->>PSC: "set_shares(signal, new_shares)"
        Note over PSC: "Stores share changes<br/>in _signal_shares dict"
        
        PSC-->>BM: "Return (share changes applied)"
        
        BM->>BM: "Update ExecResult.buy_shares<br/>and ExecResult.sell_shares"
    end
    
    BM->>Portfolio: "buy()/sell() with final shares"
```

### Position Size Application

When a `pos_size_handler` is configured:

1. **Signal Collection**: All `ExecResult` instances are collected and separated into buy and sell lists `[src/pybroker/strategy.py:263-274]()`
2. **Score Sorting**: Each list is sorted by score in descending order `[src/pybroker/strategy.py:263-274]()`
3. **Context Creation**: A `PosSizeContext` is created with references to both lists `[src/pybroker/strategy.py:275-278]()`
4. **Handler Invocation**: The `pos_size_handler` function is called with the context `[src/pybroker/strategy.py:279-282]()`
5. **Share Modification**: Handler calls `set_shares()` to change quantities `[src/pybroker/strategy.py:279-282]()`
6. **Application**: Changes are written back to the corresponding `ExecResult` instances `[src/pybroker/strategy.py:283-288]()`
7. **Order Placement**: Orders are scheduled with the modified share quantities `[src/pybroker/strategy.py:351-390]()`

Sources: [src/pybroker/strategy.py:263-288](), [src/pybroker/strategy.py:351-390]()

---

## Example: Position Size Handler

Here is a reference implementation from the test suite showing how to use `pos_size_handler`:

[tests/test_strategy.py:147-153]()

```python
def pos_size_handler(ctx):
    signals = tuple(ctx.signals())
    ctx.set_shares(signals[0], shares=1000)
    ctx.set_shares(signals[1], shares=2000)
    assert isinstance(ctx.sessions["SPY"], dict)
    assert isinstance(ctx.sessions["AAPL"], dict)
```

This handler:
1. Retrieves all pending signals via `ctx.signals()`
2. Sets the first signal to 1000 shares
3. Sets the second signal to 2000 shares
4. Accesses session data for multiple symbols

The handler is registered on a `Strategy` instance:

[src/pybroker/strategy.py:1030-1041]()

```python
strategy.set_pos_size_handler(pos_size_handler)
```

### Testing Position Sizing

The test suite validates that position sizing correctly modifies share quantities:

[tests/test_strategy.py:156-237]()

Sources: [tests/test_strategy.py:147-237](), [src/pybroker/strategy.py:1030-1041]()

---

## Hook Interaction with Portfolio State

All three hook types have access to portfolio state through their context objects:

```mermaid
graph TB
    subgraph "ContextHierarchy"
        BC["BaseContext"]
        EC["ExecContext"]
        PSC["PosSizeContext"]
        
        BC --> EC
        BC --> PSC
    end
    
    subgraph "SharedPortfolioAccess"
        BC --> Portfolio
        Portfolio --> Equity["total_equity"]
        Portfolio --> Cash["cash"]
        Portfolio --> Margin["total_margin"]
        Portfolio --> LongPos["positions"]
        Portfolio --> ShortPos["short_positions"]
        Portfolio --> Orders["orders"]
        Portfolio --> Trades["trades"]
    end
    
    subgraph "HookUsage"
        BeforeExec["before_exec_fn"] --> EC
        AfterExec["after_exec_fn"] --> EC
        PosHandler["pos_size_handler"] --> PSC
    end
```

### Common Portfolio Operations in Hooks

**Check available cash:**
```python
def before_exec_fn(contexts):
    for ctx in contexts.values():
        if ctx.cash < 10000:
            # Skip trading if low cash
            pass
```

**Count open positions:**
```python
def pos_size_handler(ctx):
    long_count = len(list(ctx.positions(pos_type="long")))
    # Adjust sizing based on current exposure
```

**Access filled orders:**
```python
def after_exec_fn(contexts):
    for ctx in contexts.values():
        recent_orders = list(ctx.orders())[-5:]
        # Analyze recent order history
```

Sources: [src/pybroker/context.py:51-236]()

---

## Execution Hook Lifecycle Summary

| Phase | Hook | Receives | Can Modify | Runs |
|-------|------|----------|------------|------|
| Pre-execution | `before_exec` | `Mapping[str, ExecContext]` | Context session data, portfolio state (read-only) | Once per bar |
| Execution | (exec_fn) | Individual `ExecContext` per symbol | Buy/sell signals, stops | Once per symbol per bar |
| Post-execution | `after_exec` | `Mapping[str, ExecContext]` | Signals before conversion to ExecResult | Once per bar |
| Position sizing | `pos_size_handler` | `PosSizeContext` with all signals | Share quantities via `set_shares()` | Once per bar if signals exist |
| Order placement | (internal) | `ExecResult` instances | N/A (execution only) | Scheduled for future bars |

Sources: [src/pybroker/strategy.py:275-390](), [src/pybroker/strategy.py:121-139]()

---

# Page: Development, Testing, and Tooling

# Development, Testing, and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/python-versions.json](.github/python-versions.json)
- [.github/scripts/check_python_versions.py](.github/scripts/check_python_versions.py)
- [CLAUDE.md](CLAUDE.md)
- [asv.conf.json](asv.conf.json)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/reference/pybroker.indicator.rst](docs/source/reference/pybroker.indicator.rst)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)

</details>



This page provides an architectural overview of the development, testing, and tooling infrastructure supporting PyBroker [CLAUDE.md:1-26](). PyBroker relies on a strict modular layering ladder, automated quality gates, performance benchmarking, localized documentation builds, and structured agent skills [CLAUDE.md:84-126](). 

As a parent page, this document summarizes high-level sub-topics and links to detailed child pages for complete implementation specifics.

For comprehensive coverage, refer to the following child pages:
- [CI/CD Pipelines](#13.1) — GitHub Actions workflows, version matrix resolution, security auditing, and release publishing.
- [Testing and Benchmarking](#13.2) — The `pytest` suite, `tox` environments, and ASV benchmarking regression gates.
- [Documentation Build and Localization](#13.3) — Sphinx documentation pipeline, Jupyter notebook integration, and `zh_CN` localization.
- [Agent Skills](#13.4) — Layout of the `skills/` directory, domain-specific agent assets, and automated reference generation.

---

## 1. Repository Layout and Build Tooling

PyBroker's codebase is organized into core source modules (`src/pybroker/`), test suites (`tests/`), benchmarks (`benchmarks/`), and agent skills (`skills/`) [CLAUDE.md:21-25](). Configuration is centralized across `setup.cfg`, `pyproject.toml`, and `.github/python-versions.json` [setup.cfg:1-118](), [.github/python-versions.json:1-14]().

The single source of truth for supported Python interpreters is enforced across packaging and CI files via consistency validation scripts [-.github/scripts/check_python_versions.py:1-192]().

```mermaid
graph TB
    subgraph "Root Repository"
        setup["setup.cfg"]
        pyproject["pyproject.toml"]
        ssot[".github/python-versions.json"]
        asv["asv.conf.json"]
    end
    
    subgraph "Source & Tooling"
        src["src/pybroker/"]
        tests["tests/"]
        bench["benchmarks/"]
        skills["skills/"]
    end
    
    ssot -->|Enforces Matrix| setup
    ssot -->|Enforces Python| asv
    setup -->|Defines Tox Envs| tox["tox Environments"]
    pyproject -->|Configures Ruff| ruff["Lint / Format"]
```

**Sources:** [setup.cfg:1-118](), [.github/python-versions.json:1-14](), [.github/scripts/check_python_versions.py:1-192]()

---

## 2. CI/CD Pipelines

Continuous integration and deployment are orchestrated through automated GitHub Actions workflows that execute rigorous quality checks on every push and schedule [CLAUDE.md:41-46](). Code must successfully pass formatting (`ruff format`), linting (`ruff check`), type checking (`mypy`), and the multi-version test matrix before merging [CLAUDE.md:41-46]().

For detailed documentation on workflow definitions, version matrix resolution, and automated PyPI release publishing, see [CI/CD Pipelines](#13.1).

**Sources:** [setup.cfg:66-96](), [.github/python-versions.json:1-14]()

---

## 3. Testing and Benchmarking

PyBroker uses `pytest` for functional and unit validation across thousands of assertions, supported by parallel execution (`pytest-xdist`) and randomized ordering (`pytest-randomly`) [CLAUDE.md:33-40](). Performance regressions are tracked using Airspeed Velocity (ASV) benchmarks with a dual-axis regression gate that monitors execution speed across core Numba-accelerated loops [CLAUDE.md:47-53]().

For detailed information on test fixtures, `tox` test environments, and benchmark gate thresholds, see [Testing and Benchmarking](#13.2).

**Sources:** [setup.cfg:44-118](), [asv.conf.json:1-24]()

---

## 4. Documentation Build and Localization

Documentation is compiled using Sphinx via `tox -e docs` [setup.cfg:97-103](), incorporating MyParsers, interactive Jupyter notebooks via `nbsphinx`, and automated API stub generation [docs/source/conf.py:57-78](). The build pipeline runs under strict warnings-as-errors (`-W`) conditions [CLAUDE.md:54-60]() and supports multi-language gettext localization for Chinese (`zh_CN`) [docs/source/conf.py:107-112]().

For complete details on Sphinx extensions, `conf.py` overrides, and localization workflows, see [Documentation Build and Localization](#13.3).

**Sources:** [setup.cfg:97-103](), [docs/source/conf.py:1-123]()

---

## 5. Agent Skills

The `skills/` directory contains structured, domain-specific instruction sets and reference assets designed for AI coding agents. These include specialized modules for strategy creation, indicator design, model training, multi-interval handling, and rotational trading [CLAUDE.md:21-25](). References and assets within these directories are programmatically synchronized using generation scripts.

For instructions on working with skill definitions, referencing assets, and executing `gen_skill_refs.py`, see [Agent Skills](#13.4).

**Sources:** [CLAUDE.md:21-26]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-pybroker/action.yml](.github/actions/setup-pybroker/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/scripts/asv_gate.py](.github/scripts/asv_gate.py)
- [.github/workflows/asv-nightly.yml](.github/workflows/asv-nightly.yml)
- [.github/workflows/asv-pr.yml](.github/workflows/asv-pr.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/schedule.yml](.github/workflows/schedule.yml)
- [.github/zizmor.yml](.github/zizmor.yml)
- [docs/source/benchmarking.rst](docs/source/benchmarking.rst)
- [pyproject.toml](pyproject.toml)

</details>



This leaf page documents PyBroker's continuous integration and continuous deployment (CI/CD) pipelines, GitHub Actions workflows (`main.yml`, `schedule.yml`, `asv-pr.yml`, `asv-nightly.yml`), version matrix resolution via `.github/python-versions.json`, workflow auditing using `zizmor` and `pinact`, and automated release publishing.

---

## 1. GitHub Actions Workflows Overview

PyBroker uses multiple GitHub Actions workflows to govern pull requests, pushes to main/dev branches, automated schedules, and performance regression checks.

```mermaid
graph TD
    subgraph "Workflows"
        M["main.yml<br/>(Push / PR Gates)"]
        S["schedule.yml<br/>(Nightly Audit)"]
        AP["asv-pr.yml<br/>(PR Benchmarks)"]
        AN["asv-nightly.yml<br/>(Nightly Benchmarks)"]
    end

    subgraph "Shared Data"
        JSON[".github/python-versions.json"]
    end

    subgraph "Audit & Quality"
        Z["zizmor (Security)"]
        P["pinact (Action SHA Pins)"]
        R["Ruff / Mypy / Pytest / Sphinx"]
    end

    JSON --> M
    JSON --> S
    JSON --> AP
    JSON --> AN

    M --> P
    M --> Z
    M --> R

    S --> P
    S --> Z
    S --> R

    AP --> G[asv_gate.py]
    AN --> U[Upload ASV Artifacts]

    classDef default fill:none,stroke:#000,stroke-width:2px;
    classDef secondary fill:none,stroke:#666,stroke-width:1px;
```
*Sources: [.github/workflows/main.yml](), [.github/workflows/schedule.yml](), [.github/workflows/asv-pr.yml](), [.github/workflows/asv-nightly.yml]()*

---

## 2. Version Matrix Resolution and Single Source of Truth

To prevent drift across test matrices, benchmark configs, and verification scripts, all Python versions are declared in a single source of truth: `.github/python-versions.json`.

- **`versions`**: Drives the test matrix across supported interpreters.
- **`tooling`**: Pins the specific interpreter executing code formatting (`ruff`), linting, typechecking (`mypy`), documentation builds (`sphinx`), and sdist generation [.github/workflows/main.yml:12-21]().

Workflows read this file via `jq` during the initial `versions` job output generation [.github/workflows/main.yml:27-41](). Verification scripts such as `.github/scripts/check_python_versions.py` assert that all declaration sites match this matrix [.github/workflows/main.yml:44-59]().

```mermaid
graph LR
    JSON[".github/python-versions.json"] -->|jq read| Res["Resolve Python versions Job"]
    Res -->|matrix.python| Test["Test Matrix Job"]
    Res -->|outputs.tooling| Tool["Tooling / Lint / Docs Jobs"]
    JSON -->|checked by| Check["check_python_versions.py"]
    JSON -->|read by| ASV["asv.conf.json"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [.github/workflows/main.yml:12-59](), [docs/source/benchmarking.rst:112-114]()*

---

## 3. Workflow Auditing with `pinact` and `zizmor`

Workflows undergo automated security and dependency pinning audits to prevent supply-chain vulnerabilities and template injections [.github/workflows/main.yml:60-97]().

- **`pinact`**: Enforces that every external `uses:` action reference is pinned to a full commit SHA carrying a trailing `# <version>` comment (e.g., `actions/checkout@3d3c42e... # v7`) [.github/workflows/main.yml:60-84](). In `schedule.yml`, `--verify` cross-checks SHAs against upstream tags [.github/workflows/schedule.yml:82-88]().
- **`zizmor`**: Performs static analysis on GitHub Actions workflows for security anti-patterns such as improper token scopes, unprivileged credential persistence, template injections, and unsafe secret handling [.github/workflows/main.yml:60-97](). In `main.yml`, zizmor runs offline (`--offline`), whereas `schedule.yml` performs online audits using `GH_TOKEN` [.github/workflows/schedule.yml:96-103]().

```mermaid
graph TD
    WF[".github/workflows/*.yml"] --> Pin["pinact-action<br/>(SHA & Tag Verification)"]
    WF --> Ziz["zizmor (tox -e zizmor)<br/>(Security & Credential Audit)"]
    Pin --> Gate1["Pass / Fail Pin Check"]
    Ziz --> Gate2["Pass / Fail Security Check"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [.github/workflows/main.yml:60-97](), [.github/workflows/schedule.yml:61-103](), [.github/zizmor.yml:1-17]()*

---

## 4. Performance Regression Testing (`asv-pr` and `asv-nightly`)

PyBroker uses Airspeed Velocity (`asv`) to track performance across commits [docs/source/benchmarking.rst:4-7]().

### PR Benchmarks (`asv-pr.yml`)
1. Runs `asv continuous origin/<base_ref> HEAD` for each supported Python version [.github/workflows/asv-pr.yml:123-128]().
2. Employs `--interleave-rounds` to mitigate thermal throttling and noisy neighbor variances by interleaving execution rounds between base and head commits [docs/source/benchmarking.rst:61-68]().
3. Evaluates results via `.github/scripts/asv_gate.py`, enforcing a dual-axis regression gate [.github/workflows/asv-pr.yml:161-164]().

```mermaid
graph TD
    PR[Pull Request Trigger] --> Ver[Resolve Versions]
    Ver --> Bench["asv continuous<br/>(Interleaved Rounds)"]
    Bench --> GateScript[".github/scripts/asv_gate.py"]
    
    GateScript -->|Check Duration Floor & Ratio| Decision{Blocked?}
    Decision -->|Ratio >= 1.25 & >= 10ms| Fail[Fail PR Build]
    Decision -->|Ratio >= 1.1 (Report Only)| Report[Post Sticky PR Comment]
    Decision -->|Pass| Success[Green Check]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [.github/workflows/asv-pr.yml:37-47](), [.github/workflows/asv-pr.yml:106-128](), [.github/scripts/asv_gate.py:23-34]()*

### Dual-Axis Regression Gate
To eliminate microbenchmark noise on shared runners, `.github/scripts/asv_gate.py` gates regressions on two axes [.github/scripts/asv_gate.py:17-34]():
- **`GATE_FACTOR`**: `1.25` (25% slowdown threshold) [.github/workflows/asv-pr.yml:45]()
- **`GATE_MIN_SECONDS`**: `0.01` (10ms baseline runtime floor) [.github/workflows/asv-pr.yml:46]()
- **IO-Bound Exclusion**: Benchmarks performing heavy disk I/O (`IO_BOUND` tuples) are reported but never block, as duration reflects filesystem variance rather than code regression [.github/scripts/asv_gate.py:44-68]().

---

## 5. Release Publishing

Releases are managed via deployment pipelines (integrated into `main.yml` or publishing workflows), leveraging trusted publishing to authenticate with PyPI securely without storing static API tokens [.github/zizmor.yml:5-12]().

Sources:
- [.github/workflows/main.yml]()
- [.github/workflows/schedule.yml]()
- [.github/workflows/asv-pr.yml]()
- [.github/workflows/asv-nightly.yml]()
- [.github/scripts/asv_gate.py]()
- [docs/source/benchmarking.rst]()

---

# Page: Testing and Benchmarking

# Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-pybroker/action.yml](.github/actions/setup-pybroker/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/scripts/asv_gate.py](.github/scripts/asv_gate.py)
- [.github/workflows/asv-nightly.yml](.github/workflows/asv-nightly.yml)
- [.github/workflows/asv-pr.yml](.github/workflows/asv-pr.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/schedule.yml](.github/workflows/schedule.yml)
- [.github/zizmor.yml](.github/zizmor.yml)
- [benchmarks/bench_common.py](benchmarks/bench_common.py)
- [benchmarks/run_common_bench.py](benchmarks/run_common_bench.py)
- [docs/source/benchmarking.rst](docs/source/benchmarking.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/reference/pybroker.indicator.rst](docs/source/reference/pybroker.indicator.rst)
- [docs/source/reference/pybroker.interval.rst](docs/source/reference/pybroker.interval.rst)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/bench_interval.py](scripts/bench_interval.py)
- [setup.cfg](setup.cfg)
- [tests/conftest.py](tests/conftest.py)

</details>



This page explains the testing architecture, `pytest` configuration, `tox` environments, Airspeed Velocity (`asv`) benchmarking suite, and the custom dual-axis regression gate used to validate performance and correctness across PyBroker code changes.

## Purpose and Scope

The testing and benchmarking machinery ensures that PyBroker's high-performance algorithmic trading primitives, technical indicators, Numba JIT kernels, and machine learning pipelines remain correct, performant, and type-safe. 

Sources: `setup.cfg:34-118` [setup.cfg:34-118](), `docs/source/benchmarking.rst:1-129` [docs/source/benchmarking.rst:1-129]()

---

## Pytest Suite and Configuration

Pytest serves as the primary test runner for functional, unit, and integration tests located in the `tests/` directory. The test suite configuration is declared in `setup.cfg` under `[tool:pytest]` [setup.cfg:104-108]().

### Test Configuration Options
- `testpaths = tests`: Directs pytest to discover tests within the `tests/` directory [setup.cfg:105]().
- `addopts = --strict-markers`: Enforces strict registration of custom pytest markers [setup.cfg:106]().
- `xfail_strict = True`: Causes tests marked with `@pytest.mark.xfail` that unexpectedly pass to fail the build [setup.cfg:107]().

### Test Plugins and Dependencies
The test suite utilizes several pytest plugins configured via `extras_require` in `setup.cfg:34-43` [setup.cfg:34-43]():
- `pytest-cov`: Measures branch and line code coverage (`[coverage:run]` and `[coverage:report]` settings in `setup.cfg:109-118` [setup.cfg:109-118]()).
- `pytest-instafail`: Reports test failures instantly during execution.
- `pytest-randomly`: Randomizes test execution order to catch hidden state dependencies.
- `pytest-xdist`: Enables parallel test execution across multiple CPU cores.
- `arch`: Supports econometric evaluations in statistical test modules.

```mermaid
graph TD
    A["TestRunner"] -->|Discovers| B["tests/ Directory"]
    B -->|Executes with| C["pytest"]
    C -->|Uses Plugins| D["pytest-cov"]
    C -->|Uses Plugins| E["pytest-instafail"]
    C -->|Uses Plugins| F["pytest-randomly"]
    C -->|Uses Plugins| G["pytest-xdist"]
    C -->|Configured By| H["setup.cfg [tool:pytest]"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Pytest execution topology linking test runners to configuration and plugins.*

Sources: `setup.cfg:34-43` [setup.cfg:34-43](), `setup.cfg:104-118` [setup.cfg:104-118]()

---

## Tox Environments

`tox` automates environment creation and test execution across multiple Python runtimes and validation toolchains. The environment list (`envlist`) and specific test environments are defined in `setup.cfg:57-103` [setup.cfg:57-103]().

### Supported Environments
- `py311`, `py312`, `py313`, `py314`: Executes the pytest suite across Python versions 3.11 through 3.14 with test extras installed [setup.cfg:58-65]().
- `typecheck`: Runs `mypy` type annotations verification against `src/` [setup.cfg:66-74]().
- `format`: Executes `ruff format --diff` to check code formatting compliance [setup.cfg:76-82]().
- `lint`: Executes `ruff check` for static analysis and linting rules [setup.cfg:83-88]().
- `zizmor`: Audits GitHub Actions workflows for security and structural anti-patterns using `zizmor` [setup.cfg:90-96]().
- `docs`: Builds Sphinx documentation using `docs/source/` and `requirements.txt` [setup.cfg:97-103]().

```mermaid
graph TD
    Tox["tox Execution Engine"] --> PyMatrix["py311, py312, py313, py314"]
    Tox --> TypeCheck["typecheck (mypy)"]
    Tox --> Format["format (ruff format)"]
    Tox --> Lint["lint (ruff check)"]
    Tox --> Security["zizmor (Workflow Audit)"]
    Tox --> Docs["docs (sphinx-build)"]

    PyMatrix -->|Runs| Pytest["pytest"]
    TypeCheck -->|Inspects| SrcPy["src/pybroker"]
    Format -->|Validates| CodeFiles["src/ and tests/"]
    Lint -->|Checks| CodeFiles
    Security -->|Audits| GitHubActions[".github/workflows/"]
    Docs -->|Builds| DocSource["docs/source/"]

    style Tox fill:#fff,stroke:#333,stroke-width:2px
    style PyMatrix fill:#fff,stroke:#333,stroke-width:2px
    style TypeCheck fill:#fff,stroke:#333,stroke-width:2px
    style Format fill:#fff,stroke:#333,stroke-width:2px
    style Lint fill:#fff,stroke:#333,stroke-width:2px
    style Security fill:#fff,stroke:#333,stroke-width:2px
    style Docs fill:#fff,stroke:#333,stroke-width:2px
    style Pytest fill:#fff,stroke:#333,stroke-width:2px
    style SrcPy fill:#fff,stroke:#333,stroke-width:2px
    style CodeFiles fill:#fff,stroke:#333,stroke-width:2px
    style GitHubActions fill:#fff,stroke:#333,stroke-width:2px
    style DocSource fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Natural Language Space to Code Entity Space mapping for Tox validation pipelines.*

Sources: `setup.cfg:57-103` [setup.cfg:57-103]()

---

## ASV Benchmarking Suite Architecture

PyBroker uses Airspeed Velocity (`asv`) to monitor performance regressions across commits [docs/source/benchmarking.rst:4-8](). The benchmark suite is housed in the `benchmarks/` directory and structured across four primary modules [docs/source/benchmarking.rst:9-88]():

1. `bench_backtest.py`: Measures end-to-end walkforward execution (warm, cold, scaled, models, intervals, and slippage-free runs) along with microbenchmarks for indicator kernels, evaluation metrics, `SymbolArrayStore` memory structures, lag preparation, and cache layers. It computes a hash of walkforward equity to catch numerical divergence [docs/source/benchmarking.rst:89-92]().
2. `bench_common.py`: Benchmarks result-export quantization and timeframe interval compression [docs/source/benchmarking.rst:93]().
3. `bench_data.py`: Evaluates data-source cache I/O and `yfinance` reshaping routines on pinned fixtures [docs/source/benchmarking.rst:94-95]().
4. `bench_slippage.py`: Measures walkforward performance under volume and volatility slippage models [docs/source/benchmarking.rst:96-97]().

Walkforward benchmarks execute using `tests/testdata/daily_1.pkl` (4 symbols, 2 years of daily data, 2,020 rows), matching the test suite fixture [docs/source/benchmarking.rst:99-101](). `WalkforwardCold` and `WalkforwardProperCold` benchmarks intentionally include Numba JIT compilation overhead [docs/source/benchmarking.rst:102-104]().

Environment provisioning for ASV is managed by `.github/actions/setup-pybroker/action.yml` [__github/actions/setup-pybroker/action.yml:1-51]() and uses `virtualenv` isolation based on `setup.cfg` [docs/source/benchmarking.rst:108-111]().

Sources: `docs/source/benchmarking.rst:1-129` [docs/source/benchmarking.rst:1-129](), `.github/actions/setup-pybroker/action.yml:1-51` [__github/actions/setup-pybroker/action.yml:1-51]()

---

## Dual-Axis Regression Gate Implementation

Because shared CI runners exhibit high microbenchmark timing jitter (where sub-millisecond durations frequently fluctuate by 10% to 30% due to runner noise), a single-factor regression threshold causes false positives [__github/workflows/asv-pr.yml:14-47](). PyBroker solves this with a custom dual-axis regression gate implemented in `.github/scripts/asv_gate.py` and executed via `.github/workflows/asv-pr.yml` [__github/workflows/asv-pr.yml:1-286](), [.github/scripts/asv_gate.py:1-253]().

### Gate Logic and Thresholds
The gate evaluates benchmark changes across two criteria:
- **`GATE_FACTOR`** (set to `1.25`): The minimum slowdown ratio required to trigger a blocking failure [__github/workflows/asv-pr.yml:43-46]().
- **`GATE_MIN_SECONDS`** (set to `0.01` seconds / 10ms): The baseline runtime floor a benchmark must exceed before it is allowed to block [__github/workflows/asv-pr.yml:43-46](). Microbenchmarks faster than 10ms are reported (`REPORT_FACTOR` set to `1.1`) but never block PRs [__github/workflows/asv-pr.yml:37-46]().
- **`IO_BOUND` whitelist**: Benchmarks whose timing is dominated by disk I/O rather than CPU execution (such as `bench_data.DataSourceCacheRead`, `bench_data.DataSourceCacheWrite`, `bench_backtest.CacheHit`, and `bench_backtest.CacheDiskHit`) are exempt from blocking because filesystem latency reflects runner storage variation rather than PyBroker code regressions [__github/scripts/asv_gate.py:58-68]().

```mermaid
graph TD
    ASVRun["asv continuous / run"] --> LoadTimings["load_timings() (.asv/results/)"]
    LoadTimings --> Classify["classify() in asv_gate.py"]
    
    Classify --> CheckRatio{"ratio >= GATE_FACTOR (1.25)?"}
    CheckRatio -->|Yes| CheckFloor{"old >= GATE_MIN_SECONDS (0.01s)?"}
    CheckRatio -->|No| CheckReport{"ratio >= REPORT_FACTOR (1.1)?"}
    
    CheckFloor -->|Yes| CheckIO{"is_io_bound(name)?"}
    CheckFloor -->|No| Reported["Add to reported (non-blocking)"]
    
    CheckIO -->|Yes| Reported
    CheckIO -->|No| Blocking["Add to blocking (fails CI gate)"]
    
    CheckReport -->|Yes| Reported
    CheckReport -->|No| Improved["Add to improved"]

    style ASVRun fill:#fff,stroke:#333,stroke-width:2px
    style LoadTimings fill:#fff,stroke:#333,stroke-width:2px
    style Classify fill:#fff,stroke:#333,stroke-width:2px
    style CheckRatio fill:#fff,stroke:#333,stroke-width:2px
    style CheckFloor fill:#fff,stroke:#333,stroke-width:2px
    style CheckReport fill:#fff,stroke:#333,stroke-width:2px
    style CheckIO fill:#fff,stroke:#333,stroke-width:2px
    style Reported fill:#fff,stroke:#333,stroke-width:2px
    style Blocking fill:#fff,stroke:#333,stroke-width:2px
    style Improved fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 3: Natural Language Space to Code Entity Space mapping for the Dual-Axis ASV Regression Gate (`asv_gate.py`).*

### Key Functions in `asv_gate.py`
- `load_timings(results_dir: str, machine: str, commit: str) -> dict[str, float]`: Reads ASV JSON results via `iter_results_for_machine_and_hash` and extracts parameterized benchmark execution times [.github/scripts/asv_gate.py:91-121]().
- `classify(before: dict, after: dict, factor: float, floor: float, report_factor: float) -> Verdict`: Splits benchmark diffs into `blocking`, `reported`, and `improved` lists based on the dual-axis thresholds and I/O bound status [.github/scripts/asv_gate.py:132-163]().

Sources: `.github/workflows/asv-pr.yml:14-47` [__github/workflows/asv-pr.yml:14-47](), `.github/scripts/asv_gate.py:1-254` [.github/scripts/asv_gate.py:1-253]()

---

# Page: Documentation Build and Localization

# Documentation Build and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/locales/zh_CN/LC_MESSAGES/benchmarking.po](docs/locales/zh_CN/LC_MESSAGES/benchmarking.po)
- [docs/locales/zh_CN/LC_MESSAGES/changelog.po](docs/locales/zh_CN/LC_MESSAGES/changelog.po)
- [docs/locales/zh_CN/LC_MESSAGES/license.po](docs/locales/zh_CN/LC_MESSAGES/license.po)
- [docs/locales/zh_CN/LC_MESSAGES/reference/modules.po](docs/locales/zh_CN/LC_MESSAGES/reference/modules.po)
- [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.cache.po](docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.cache.po)
- [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.common.po](docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.common.po)
- [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.eval.po](docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.eval.po)
- [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.indicator.po](docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.indicator.po)
- [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.interval.po](docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.interval.po)
- [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.log.po](docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.log.po)
- [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.po](docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.po)
- [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.vect.po](docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.vect.po)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/reference/pybroker.indicator.rst](docs/source/reference/pybroker.indicator.rst)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)

</details>



## Purpose and Scope
This page details the documentation build pipeline, configuration customizations, Jupyter notebook integration, changelog structure, and gettext localization (`zh_CN`) for PyBroker. The documentation system combines Sphinx, `myst-parser` for Markdown, `nbsphinx` for interactive tutorial notebooks, and `sphinx-intl` for internationalization.

---

## Sphinx Documentation Pipeline
PyBroker automates documentation builds through Tox environments and Sphinx CLI flags. The primary build command is executed via the `docs` tox environment specified in `setup.cfg`:

```ini
[testenv:docs]
basepython = python3.12
deps =
    -r requirements.txt
commands =
    sphinx-build -n -W --keep-going -b html docs/source/ docs/_build/
```
[setup.cfg:97-103]()

Key build flags include:
- `-n`: Nit-picky mode, warning about all missing references.
- `-W`: Turn warnings into errors to maintain clean documentation.
- `--keep-going`: Continue processing even if warnings are encountered, allowing multiple errors to be surfaced simultaneously.
- `-b html`: Build target format as HTML.

Dependencies required for building docs include Sphinx, `sphinx_rtd_theme`, `sphinx-intl`, `myst-parser`, and `nbsphinx` [requirements.txt:7-23]().

```mermaid
graph TD
    A["requirements.txt"] --> B[sphinx-build]
    C["setup.cfg"] -->|tox -e docs| B
    B --> D["docs/source/"]
    D --> E["nbsphinx / myst-parser"]
    E --> F["docs/_build/ (HTML)"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Documentation Build Pipeline Architecture.*

Sources: [setup.cfg:97-103](), [requirements.txt:7-23]()

---

## conf.py Customizations
The Sphinx configuration file `docs/source/conf.py` implements custom environment handlers, extension integrations, and type-checking workarounds.

### Nitpicky Ignores (`nitpick_ignore`)
To prevent Sphinx from throwing warnings on external type annotations, generic aliases, or private modules, `conf.py` maintains an explicit `nitpick_ignore` mapping [docs/source/conf.py:11-47](). This covers internal NumPy scalar types (`numpy.float64`), pandas core classes (`pandas.core.frame.DataFrame`), Optuna trial types (`optuna.trial._trial.Trial`), and private store references (`pybroker.scope._StoreBacking`).

### Extensions Setup
Sphinx is configured with several active extensions [docs/source/conf.py:57-67]():
- `myst_parser`: Enables parsing of Markdown files alongside reStructuredText.
- `nbsphinx`: Integrates Jupyter notebooks directly into the documentation tree.
- `sphinx.ext.autodoc` & `autosummary`: Generates API documentation from docstrings.
- `sphinx.ext.intersphinx`: Links to external documentation (Python, NumPy, Pandas, Optuna).
- `sphinx.ext.napoleon`: Supports Google and NumPy style docstrings.

### Custom Document Transforms
`conf.py` defines programmatic post-processing functions that mutate the doctree and environment during the build phase:
1. `_omit_indicator_framework_from_toc`: Strips internal indicator framework classes (`Indicator`, `IndicatorSet`, `IndicatorsMixin`, `indicator`) from the index table of contents while retaining them on their module page [docs/source/conf.py:116-142]().
2. `_shorten_config_toc_names`: Iterates through the `StrategyConfig` reference page TOC and strips the redundant `StrategyConfig.` prefix for clean sidebar rendering [docs/source/conf.py:144-165]().

```mermaid
graph TD
    A["docs/source/conf.py"] -->|nitpick_ignore| B[Type Annotations Fixes]
    A -->|extensions| C["autodoc / myst / nbsphinx"]
    A -->|_omit_indicator_framework_from_toc| D[Indicator TOC Cleanup]
    A -->|_shorten_config_toc_names| E[Configuration TOC Shortening]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: `conf.py` Transformation and Extension Architecture.*

Sources: [docs/source/conf.py:1-165]()

---

## Notebook Integration
Tutorials and guides are authored as Jupyter notebooks (`.ipynb`) located within the documentation source tree and processed via `nbsphinx`. 
- Notebook execution is managed during Sphinx builds, ensuring code outputs and charts match current library behavior.
- `IPython.sphinxext.ipython_console_highlighting` is registered to syntax-highlight interactive console blocks [docs/source/conf.py:60]().
- Paths are configured so that `sys.path` includes the source directory and notebook directories [docs/source/conf.py:8-9]().

Sources: [docs/source/conf.py:8-9](), [docs/source/conf.py:57-60]()

---

## Changelog and Versioning
Release notes are maintained in `docs/source/changelog.rst` [docs/source/changelog.rst:1-82](). It follows a structured reStructuredText format recording features, breaking changes, bug fixes, and deprecations across versions (e.g., `2.0.1`, `2.0.0`). It links directly to reference pages, notebooks, and indicator functions via Sphinx cross-references.

Sources: [docs/source/changelog.rst:1-82]()

---

## zh_CN Gettext Localization
PyBroker supports internationalization using Sphinx's gettext localization framework combined with `sphinx-intl` and GNU gettext translation files (`.po`).

### Localization Configuration
Configured inside `docs/source/conf.py` [docs/source/conf.py:107-113]():
```python
language = "en"
locales = ["zh_CN"]
locale_dirs = ["../locales/"]
gettext_compact = False
gettext_uuid = True
```

### Translation Files Layout
Translation catalogs are stored under `docs/locales/zh_CN/LC_MESSAGES/`. For example:
- `changelog.po`: Translated release notes [docs/locales/zh_CN/LC_MESSAGES/changelog.po:1-175]()
- `reference/pybroker.indicator.po`: Translated docstrings and headers for `pybroker.indicator` [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.indicator.po:1-153]()
- `reference/pybroker.eval.po`: Translated evaluation metrics documentation [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.eval.po:1-132]()
- `reference/pybroker.vect.po`: Translated vectorized utility docs [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.vect.po:1-134]()

```mermaid
graph TD
    A["docs/source/*.rst"] -->|sphinx-build gettext| B[.pot Templates]
    B -->|sphinx-intl update| C["docs/locales/zh_CN/LC_MESSAGES/*.po"]
    C -->|Babel Compilation| D["HTML Build (zh_CN)"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
*Figure 3: Gettext Localization and Translation Pipeline.*

Sources: [docs/source/conf.py:107-113](), [docs/locales/zh_CN/LC_MESSAGES/changelog.po:1-25](), [docs/locales/zh_CN/LC_MESSAGES/reference/pybroker.indicator.po:1-37]()

---

# Page: Agent Skills

# Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/dependency-migration-triage/SKILL.md](.claude/skills/dependency-migration-triage/SKILL.md)
- [.claude/skills/dependency-migration-triage/references/case-studies.md](.claude/skills/dependency-migration-triage/references/case-studies.md)
- [docs/locales/zh_CN/LC_MESSAGES/agent-skills.po](docs/locales/zh_CN/LC_MESSAGES/agent-skills.po)
- [docs/locales/zh_CN/LC_MESSAGES/notebooks/15. Multiple Time Intervals.po](docs/locales/zh_CN/LC_MESSAGES/notebooks/15. Multiple Time Intervals.po)
- [docs/source/agent-skills.rst](docs/source/agent-skills.rst)
- [scripts/gen_skill_refs.py](scripts/gen_skill_refs.py)
- [skills/pybroker-indicator-creator/references/api-public-surface.md](skills/pybroker-indicator-creator/references/api-public-surface.md)
- [skills/pybroker-model-trainer/SKILL.md](skills/pybroker-model-trainer/SKILL.md)
- [skills/pybroker-model-trainer/assets/model_training_template.py](skills/pybroker-model-trainer/assets/model_training_template.py)
- [skills/pybroker-model-trainer/references/api-public-surface.md](skills/pybroker-model-trainer/references/api-public-surface.md)
- [skills/pybroker-model-trainer/references/model-training-patterns.md](skills/pybroker-model-trainer/references/model-training-patterns.md)
- [skills/pybroker-multi-interval/references/api-public-surface.md](skills/pybroker-multi-interval/references/api-public-surface.md)
- [skills/pybroker-optimize/references/api-public-surface.md](skills/pybroker-optimize/references/api-public-surface.md)
- [skills/pybroker-rotational-trading/agents/openai.yaml](skills/pybroker-rotational-trading/agents/openai.yaml)
- [skills/pybroker-rotational-trading/references/api-public-surface.md](skills/pybroker-rotational-trading/references/api-public-surface.md)
- [skills/pybroker-rotational-trading/references/pybroker_context.pyi](skills/pybroker-rotational-trading/references/pybroker_context.pyi)
- [skills/pybroker-rotational-trading/references/pybroker_strategy.pyi](skills/pybroker-rotational-trading/references/pybroker_strategy.pyi)
- [skills/pybroker-rotational-trading/references/pybroker_types.pyi](skills/pybroker-rotational-trading/references/pybroker_types.pyi)
- [skills/pybroker-strategy-creator/SKILL.md](skills/pybroker-strategy-creator/SKILL.md)
- [skills/pybroker-strategy-creator/assets/strategy_template.py](skills/pybroker-strategy-creator/assets/strategy_template.py)
- [skills/pybroker-strategy-creator/references/api-public-surface.md](skills/pybroker-strategy-creator/references/api-public-surface.md)
- [skills/pybroker-strategy-creator/references/pybroker-patterns.md](skills/pybroker-strategy-creator/references/pybroker-patterns.md)

</details>



This page documents the agent skills architecture under the `skills/` directory in PyBroker [docs/source/agent-skills.rst:11-12](). PyBroker provides standardized skill specifications (`SKILL.md`) [docs/source/agent-skills.rst:4-13] and automated reference generation tooling (`scripts/gen_skill_refs.py`) [scripts/gen_skill_refs.py:1-35] designed to equip coding agents (such as Claude Code, OpenAI Codex, Cursor, and programmatic agent SDKs) with robust workflows for building, debugging, and executing PyBroker trading strategies, indicators, models, and optimization pipelines.

---

## 1. Directory Structure and Skill Layout

PyBroker skills reside in the `skills/` directory at the repository root [docs/source/agent-skills.rst:11-12](). Each skill operates as an independent module containing its own instruction set, pattern documents, templates, and auto-generated reference material.

```
skills/
├── pybroker-strategy-creator/
│   ├── SKILL.md
│   ├── references/
│   │   ├── wiki-index.md
│   │   ├── pybroker-patterns.md
│   │   ├── api-public-surface.md
│   │   └── pybroker_*.pyi
│   └── assets/
│       └── strategy_template.py
├── pybroker-indicator-creator/
├── pybroker-model-trainer/
├── pybroker-optimize/
├── pybroker-multi-interval/
└── pybroker-rotational-trading/
```

- `SKILL.md`: Defines the skill name, description, step-by-step agent workflow, and strict implementation rules [skills/pybroker-strategy-creator/SKILL.md:1-40] [docs/source/agent-skills.rst:13]().
- `references/`: Houses local mirrors of documentation notebooks (`wiki-*.md`), API surfaces (`api-public-surface.md`), and reference type stubs (`pybroker_*.pyi`) [scripts/gen_skill_refs.py:6-19]().
- `assets/`: Contains runnable starter templates (e.g., `strategy_template.py`) [skills/pybroker-strategy-creator/assets/strategy_template.py:1-60]().

Sources: [docs/source/agent-skills.rst:11-13](), [scripts/gen_skill_refs.py:1-19](), [skills/pybroker-strategy-creator/SKILL.md:1-40]()

---

## 2. Skill Ecosystem and Installation

Coding agents discover and load skills via standard filesystem conventions or package harnesses [docs/source/agent-skills.rst:4-76](). 

### Installation Methods

1. **Skills CLI**: The recommended approach using `npx skills add edtechre/pybroker`, which prompts for target agents and copies skills to the appropriate workspace configuration directories [docs/source/agent-skills.rst:15-28]().
2. **Manual Symlinking**: Cloning the repository and symlinking individual skill folders into agent-specific directories [docs/source/agent-skills.rst:29-48]():
   - **Claude Code**: `.claude/skills/` [docs/source/agent-skills.rst:49-56]()
   - **OpenAI Codex**: `.agents/skills/` [docs/source/agent-skills.rst:57-62]()
   - **Cursor**: `.cursor/skills/` [docs/source/agent-skills.rst:63-68]()
3. **Agent SDK Integration**: Programmatic loading via the Claude Agent SDK (`claude-agent-sdk`) or Pydantic-AI (`pydantic-ai-harness`) [docs/source/agent-skills.rst:69-130]().

```mermaid
graph TD
    A["UserIntent"] --> B["SkillsCLI / add-skill"]
    B --> C["WorkspaceConfig"]
    C --> D["ClaudeCode: .claude/skills/"]
    C --> E["OpenAICodex: .agents/skills/"]
    C --> F["Cursor: .cursor/skills/"]
    C --> G["AgentSDK / PydanticAI"]
```
*Figure 1: Natural Language Space to Code Entity Space — Agent Skill Discovery and Installation Workflow*

Sources: [docs/source/agent-skills.rst:4-130]()

---

## 3. Catalog of Agent Skills

PyBroker bundles six core skills, each tailored to a specific domain of algorithmic trading development [docs/source/agent-skills.rst:131-210]().

### Strategy Creator (`pybroker-strategy-creator`)
- **Purpose**: Converts trading rules into complete PyBroker `Strategy` and `ExecContext` logic [skills/pybroker-strategy-creator/SKILL.md:1-10]().
- **Key Rules**: Enforces completed-bar array access (`ctx.close[-1]`), zero lookahead leakage, prohibition of pandas within indicators or execution functions, mandatory cache initialization (`pybroker.enable_data_source_cache`), and proper handling of fill prices (`PriceType.MIDDLE`) and end-of-data exits (`exit_on_last_bar=True`) [skills/pybroker-strategy-creator/SKILL.md:27-40]().

### Indicator Creator (`pybroker-indicator-creator`)
- **Purpose**: Defines technical indicators using vectorized NumPy operations or Numba `@njit` loops.
- **Key Rules**: Prevents negative indexing which wraps into future data, ensures memoization via `pybroker.indicator`, and coordinates parallel indicator computation (`parallel_indicators=True`).

### Model Trainer (`pybroker-model-trainer`)
- **Purpose**: Wires machine learning models (scikit-learn, XGBoost, LightGBM, CatBoost, PyTorch, statsmodels) into backtests via `pybroker.model` [skills/pybroker-model-trainer/SKILL.md:1-10]().
- **Key Rules**: Mandates out-of-band feature handling, per-symbol grouping for pooled models, correct `lookahead` offset handling, and time-series lag feature matrices [skills/pybroker-model-trainer/SKILL.md:25-41]().

### Optimizer (`pybroker-optimize`)
- **Purpose**: Performs hyperparameter optimization using Optuna integrations via `pybroker.optimize` and `hyperparam`.
- **Key Rules**: Configures search spaces and objective functions (`make_objective`) while avoiding data leakage across walk-forward parameter tuning windows.

### Multi-Interval (`pybroker-multi-interval`)
- **Purpose**: Implements multi-timeframe strategies combining base bars with coarser timeframes via `compress_bars`, `TimeframeInterval`, and `IntervalContext`.
- **Key Rules**: Binds indicators/models to specific time intervals (`.intervals(...)`) to maintain lookahead safety across differing aggregation boundaries.

### Rotational Trading (`pybroker-rotational-trading`)
- **Purpose**: Manages multi-symbol portfolio rotation using `RotationContext`, score ranking (`long_score`/`short_score`), `worst_rank_held` rotation, and periodic rebalancing [skills/pybroker-strategy-creator/SKILL.md:14-23]().

Sources: [docs/source/agent-skills.rst:131-210](), [skills/pybroker-strategy-creator/SKILL.md:1-40](), [skills/pybroker-model-trainer/SKILL.md:1-41]()

---

## 4. Reference Assets and API Stubs

To assist coding agents without requiring live network introspection, each skill bundles specialized reference files inside its `references/` directory [scripts/gen_skill_refs.py:1-19]():

- `api-public-surface.md`: Generated from `src/pybroker/` source signatures and docstrings, documenting core classes like `StrategyConfig`, `ExecContext`, `TestResult`, and cache managers [scripts/gen_skill_refs.py:9-10]().
- `pybroker_*.pyi`: Reference-only type stubs (`pybroker_context.pyi`, `pybroker_strategy.pyi`, `pybroker_types.pyi`, `pybroker_model.pyi`) providing valid type definitions for internal classes and functions [scripts/gen_skill_refs.py:11-16](). These are verified using `mypy --ignore-missing-imports` [scripts/gen_skill_refs.py:15-16]().

Sources: [scripts/gen_skill_refs.py:1-19]()

---

## 5. Reference Generation Pipeline (`gen_skill_refs.py`)

The script `scripts/gen_skill_refs.py` automates the maintenance of all reference assets bundled with PyBroker agent skills [scripts/gen_skill_refs.py:1-35]().

```mermaid
graph TD
    A["LocalNotebooks: docs/source/notebooks/"] --> B["gen_skill_refs.py"]
    C["SourceSignatures: src/pybroker/"] --> B
    B --> D["WikiMirrors: skills/*/references/wiki-*.md"]
    B --> E["APISurface: skills/*/references/api-public-surface.md"]
    B --> F["TypeStubs: skills/*/references/pybroker_*.pyi"]
```
*Figure 2: Code Entity Space — Reference Generation Pipeline Architecture (`scripts/gen_skill_refs.py`)*

### Key Mechanics

- **Configuration Mapping (`SKILLS`)**: Dictates which skills receive full documentation notebook mirrors (`all_wikis: True`) versus targeted subsets, and whether their index files are generator-owned [scripts/gen_skill_refs.py:68-104]().
- **Stub Definition (`STUBS`)**: Maps specific target `.pyi` files to source code paths and registered module symbols (classes, functions, and aliases) [scripts/gen_skill_refs.py:132-199]().
- **Validation Mode (`--check`)**: Rebuilds all references in memory and exits with a non-zero status code if any disk file differs, ensuring generated agent documentation stays strictly synchronized with the codebase [scripts/gen_skill_refs.py:26-34]().

Sources: [scripts/gen_skill_refs.py:1-199]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/common.py](src/pybroker/common.py)
- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/scope.py](src/pybroker/scope.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/fixtures.py](tests/fixtures.py)
- [tests/test_common.py](tests/test_common.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_scope.py](tests/test_scope.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



This page provides technical definitions for domain concepts, architectural terms, and codebase-specific jargon used throughout PyBroker. Each entry includes detailed explanations of its mechanics, role in the framework, and pointers to the relevant source code.

---

## 1. Walkforward Analysis and Lookahead Protection

### Walkforward Analysis
A validation methodology that simulates out-of-sample trading by splitting a dataset into sequential training and testing windows. PyBroker applies this to train machine learning models and select features without leaking future information.
- **Sources:** `[src/pybroker/strategy.py:53]()`, `[tests/test_strategy.py:48-53]()`

### Lookahead Bias
An error in backtesting where information from the future (e.g., test window data, future close prices, or post-split indicators) is inadvertently used to make trading or training decisions in the past. PyBroker enforces strict isolation between training frames and testing bars.
- **Sources:** `[src/pybroker/common.py:35-59]()`

### SymbolSelector
A callable function that selects a subset of ticker symbols dynamically per walkforward window based strictly on training data (`train_size`). This prevents lookahead bias by ensuring symbol selection occurs before test execution.
- **Sources:** `[src/pybroker/common.py:35-59]()`, `[tests/test_strategy.py:197-227]()`

```mermaid
graph TD
    "StrategyConfig" -->|"Defines Splits"| "WalkforwardMixin"
    "WalkforwardMixin" -->|"Passes Train Frame"| "SymbolSelector"
    "SymbolSelector" -->|"Returns Active Symbols"| "BacktestMixin"
    "BacktestMixin" -->|"Isolates Test Data"| "ExecContext"

    subkey["Sources: [src/pybroker/strategy.py:53](), [src/pybroker/common.py:35-59]()"]
```
Sources: `[src/pybroker/strategy.py:53]()`, `[src/pybroker/common.py:35-59]()`

---

## 2. Portfolio, Accounting, and Risk Metrics

### MAE / MFE (Maximum Adverse Excursion / Maximum Favorable Excursion)
Intra-trade risk and performance metrics tracked on every `Entry` and aggregated into `Trade` records. MAE measures the maximum unrealized loss experienced during a position's lifetime, while MFE measures the maximum unrealized gain.
- **Sources:** `[src/pybroker/portfolio.py:176-190](), [tests/test_portfolio.py:96-107]()`

### BCa Bootstrap (Bias-Corrected and Accelerated Bootstrap)
A resampling statistical technique used in performance evaluation to compute robust confidence intervals for trading metrics (e.g., Sharpe, Sortino) by correcting for bias and skewness in the empirical bootstrap distribution.
- **Sources:** `[src/pybroker/eval.py:50]()`

### Position Intent
An enumeration (`PositionIntent`) classifying orders by their portfolio lifecycle impact: `BUY_TO_OPEN`, `BUY_TO_CLOSE`, `SELL_TO_OPEN`, and `SELL_TO_CLOSE`.
- **Sources:** `[src/pybroker/common.py:218-229]()`, `[src/pybroker/portfolio.py:20-25]()`

---

## 3. Data Storage and Scope Architecture

### SymbolArrayStore
An optimized internal memory layout (`SymbolArrayStore`) that stores time-series arrays aligned by symbol and date to enable fast O(1) lookups and slicing during backtest execution.
- **Sources:** `[src/pybroker/strategy.py:81-88](), [src/pybroker/scope.py]()`

### Scope System
A hierarchy of read-only access contexts (`StaticScope`, `ColumnScope`, `IndicatorScope`, `ModelInputScope`, `PredictionScope`, `PriceScope`, `IntervalScope`, and `PendingOrderScope`) that expose strategy inputs without letting user functions mutate global state or peek ahead.
- **Sources:** `[src/pybroker/scope.py:130-148](), [src/pybroker/context.py:157-165]()`

```mermaid
graph TD
    "StaticScope" -->|"Manages Caches"| "ColumnScope"
    "ColumnScope" -->|"Provides Bar Data"| "IndicatorScope"
    "IndicatorScope" -->|"Computes Features"| "ModelInputScope"
    "ModelInputScope" -->|" Feeds Features"| "PredictionScope"
    "PredictionScope" -->|"Exposes Preds"| "ExecContext"

    subkey2["Sources: [src/pybroker/scope.py:130-148](), [src/pybroker/context.py:157-165]()"]
```
Sources: `[src/pybroker/scope.py:130-148]()`, `[src/pybroker/context.py:157-165]()`

---

## 4. Machine Learning and Feature Engineering

### Lag Warmup
The process of trimming initial bar rows where rolling lag feature matrices contain undefined values (`NaN`) due to insufficient historical lookback, ensuring models receive clean feature blocks.
- **Sources:** `[src/pybroker/model.py()`, `[src/pybroker/scope.py:59-60]()`

### Pooled Models
Machine learning models trained on combined data matrices spanning multiple symbols simultaneously rather than training isolated models for each individual ticker.
- **Sources:** `[src/pybroker/model.py]()`

### LagSeriesCache
An internal cache (`LagSeriesCache`) storing precomputed lag feature arrays for model training and incremental per-bar inference.
- **Sources:** `[src/pybroker/scope.py:59-60](), [src/pybroker/model.py]()`

---

## 5. Execution, Rotation, and Multi-Interval Concepts

### Rotational Trading and Rebalancing
A strategy pattern where assets are periodically ranked by long or short scores (`long_score`, `short_score`), and capital is rotated into top-ranked symbols using parameters like `worst_rank_held`.
- **Sources:** `[src/pybroker/context.py:63-120](), [src/pybroker/strategy.py:188-210]()`

### Interval-Bound Indicator / Model
Indicators (`IntervalBoundIndicator`) or models (`IntervalBoundModel`) tied explicitly to coarser timeframes (`TimeframeInterval`), allowing strategies to execute on base bars while referencing compressed higher-timeframe features safely.
- **Sources:** `[src/pybroker/strategy.py:52-63](), [src/pybroker/interval.py:90-102]()`

### PendingOrder
An order representation (`PendingOrder`) stored in `PendingOrderScope` that tracks limit orders or multi-bar retry orders waiting for execution across subsequent bars.
- **Sources:** `[src/pybroker/strategy.py:72-88](), [src/pybroker/context.py:25-34]()`

---
Sources: `[src/pybroker/strategy.py:1-120]()`, `[src/pybroker/portfolio.py:79-190]()`, `[src/pybroker/common.py:35-134]()`, `[src/pybroker/scope.py:1-148]()`