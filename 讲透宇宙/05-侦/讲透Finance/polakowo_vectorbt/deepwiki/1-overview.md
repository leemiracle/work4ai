<!-- source: DeepWiki mcp.deepwiki.com · repo polakowo/vectorbt · page 1 Overview · fetched 2026-11-12 -->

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

