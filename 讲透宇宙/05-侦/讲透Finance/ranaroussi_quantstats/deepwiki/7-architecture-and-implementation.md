<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/quantstats · page 7 Architecture and Implementation · fetched 2026-11-12 -->

# Architecture and Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quantstats/__init__.py](quantstats/__init__.py)
- [quantstats/report.html](quantstats/report.html)
- [quantstats/reports.py](quantstats/reports.py)
- [quantstats/stats.py](quantstats/stats.py)
- [quantstats/utils.py](quantstats/utils.py)

</details>



## Overview

This page provides a technical deep-dive into QuantStats architecture, covering module organization, data flow, design patterns, and internal systems. It focuses on implementation details including the compatibility layer system, error handling mechanisms, and the pandas extension architecture.

Related pages: [Statistical Analysis](#3) for metrics details, [Data Preparation](#4) for data processing, [Visualization System](#5) for plotting architecture, [Report Generation](#6) for HTML tearsheet implementation.

## High-Level Architecture

QuantStats implements a modular architecture with four core modules, two compatibility layers, and a pandas extension mechanism. The system processes financial returns data through a pipeline of validation, calculation, and presentation.

### Core Module Dependencies

```mermaid
graph TB
    subgraph "User Interface Layer"
        Init["__init__.py<br/>extend_pandas()"]
        ReportsAPI["reports.html()<br/>reports.full()<br/>reports.basic()"]
    end
    
    subgraph "Core Computation"
        Stats["stats.py<br/>sharpe(), cagr(), max_drawdown()<br/>50+ metrics"]
        Utils["utils.py<br/>_prepare_returns()<br/>_prepare_benchmark()"]
    end
    
    subgraph "Visualization"
        Plots["plots.py<br/>Facade to _plotting/"]
        PlotWrap["_plotting/wrappers.py<br/>snapshot(), returns(), drawdown()"]
        PlotCore["_plotting/core.py<br/>matplotlib rendering"]
    end
    
    subgraph "Compatibility & Support"
        Compat["_compat.py<br/>safe_resample()<br/>normalize_timezone()"]
        NumpyCompat["_numpy_compat.py<br/>safe_percentile()<br/>product alias"]
        MC["_montecarlo.py<br/>MonteCarloResult"]
    end
    
    ReportsAPI --> Stats
    ReportsAPI --> PlotWrap
    ReportsAPI --> Utils
    
    Stats --> Utils
    Stats --> Compat
    Stats --> NumpyCompat
    Stats --> MC
    
    PlotWrap --> PlotCore
    PlotWrap --> Stats
    PlotWrap --> Utils
    PlotWrap --> Compat
    
    Utils --> Compat
    
    Init -.->|"adds methods to<br/>pd.Series/DataFrame"| Stats
    Init -.->|"adds methods to<br/>pd.Series/DataFrame"| Utils
    Init -.->|"adds methods to<br/>pd.Series/DataFrame"| Plots
```

Sources:
- [quantstats/__init__.py:25-27]()
- [quantstats/reports.py:27]()
- [quantstats/stats.py:40]()
- [quantstats/utils.py:23-25]()

### Layered Architecture Pattern

The system follows a strict layered architecture:

1. **Compatibility Layer**: `_compat.py` and `_numpy_compat.py` handle version differences across pandas 1.5+, 2.0+, 2.2+ and numpy 1.21+, 1.24+
2. **Data Preparation Layer**: `utils.py` with `_prepare_returns()` and `_prepare_benchmark()` functions that include LRU caching
3. **Computation Layer**: `stats.py` with 50+ metrics organized into return, risk, risk-adjusted, benchmark-relative, and rolling categories
4. **Presentation Layer**: `reports.py` orchestrates `stats` and `plots` to generate HTML tearsheets and console output
5. **Extension Layer**: `__init__.py` with `extend_pandas()` adds all functions as methods on pandas objects

Sources:
- [quantstats/utils.py:580-658]() - `_prepare_returns()` with caching
- [quantstats/_compat.py:1-200]() - Compatibility layer
- [quantstats/stats.py:1-3000]() - Full metrics suite
- [quantstats/reports.py:109-706]() - HTML generation

## Module Organization

### File Structure and Responsibilities

QuantStats organizes code into focused modules with clear boundaries:

| Module | Lines | Purpose | Key Functions |
|--------|-------|---------|---------------|
| `stats.py` | 3000+ | Statistical calculations | `sharpe()`, `sortino()`, `cagr()`, `max_drawdown()`, `greeks()`, `compare()` |
| `reports.py` | 2100+ | Report generation | `html()`, `full()`, `basic()`, `metrics()`, `plots()` |
| `utils.py` | 1000+ | Data preparation | `_prepare_returns()`, `_prepare_benchmark()`, `to_returns()`, `download_returns()` |
| `_plotting/wrappers.py` | 1600+ | High-level plots | `snapshot()`, `returns()`, `drawdown()`, `monthly_heatmap()` |
| `_plotting/core.py` | 1200+ | Plot rendering | `plot_timeseries()`, `plot_returns_bars()`, `plot_rolling_stats()` |
| `_compat.py` | 200+ | pandas compatibility | `safe_resample()`, `normalize_timezone()`, `get_frequency_alias()` |
| `_numpy_compat.py` | 150+ | numpy compatibility | `safe_percentile()`, `product()`, `safe_random_seed()` |
| `_montecarlo.py` | 300+ | Simulations | `MonteCarloResult`, simulation logic |

Sources:
- [quantstats/stats.py:1-3000]()
- [quantstats/reports.py:1-2100]()
- [quantstats/utils.py:1-1000]()
- [quantstats/_compat.py:1-200]()
- [quantstats/_numpy_compat.py:1-150]()

### Import Dependency Graph

```mermaid
graph TB
    subgraph "External Dependencies"
        Pandas["pandas 2.0+"]
        Numpy["numpy 1.24+"]
        YFinance["yfinance"]
        Matplotlib["matplotlib"]
        Seaborn["seaborn"]
    end
    
    subgraph "Core Modules"
        Stats["stats.py"]
        Reports["reports.py"]
        Utils["utils.py"]
        Plots["plots.py"]
    end
    
    subgraph "Support Modules"
        Compat["_compat.py"]
        NumpyCompat["_numpy_compat.py"]
        PlotWrap["_plotting/wrappers.py"]
        PlotCore["_plotting/core.py"]
        MC["_montecarlo.py"]
    end
    
    Stats --> Utils
    Stats --> Compat
    Stats --> NumpyCompat
    Stats --> MC
    
    Reports --> Stats
    Reports --> Utils
    Reports --> PlotWrap
    
    Utils --> Compat
    Utils --> YFinance
    
    Plots --> PlotWrap
    PlotWrap --> PlotCore
    PlotWrap --> Stats
    PlotWrap --> Utils
    PlotWrap --> Compat
    
    PlotCore --> Matplotlib
    PlotCore --> Seaborn
    
    Compat --> Pandas
    NumpyCompat --> Numpy
    
    Stats --> Pandas
    Stats --> Numpy
    Utils --> Pandas
    Utils --> Numpy
```

Sources:
- [quantstats/stats.py:20-42]()
- [quantstats/reports.py:20-30]()
- [quantstats/utils.py:19-27]()
- [quantstats/_compat.py:1-50]()

### stats.py Organization

The `stats.py` module contains 50+ functions organized by analytical category:

```mermaid
graph TD
    subgraph "stats.py Function Categories"
        StatsRoot["stats.py"]
        
        StatsRoot --> BasicStats["Basic Statistics"]
        StatsRoot --> ReturnMetrics["Return Metrics"]
        StatsRoot --> RiskMetrics["Risk Metrics"]
        StatsRoot --> RiskAdjusted["Risk-Adjusted Ratios"]
        StatsRoot --> BenchmarkRel["Benchmark-Relative"]
        StatsRoot --> Rolling["Rolling Calculations"]
        StatsRoot --> MonteCarlo["Monte Carlo"]
        
        BasicStats --> BS["compsum()<br/>comp()<br/>pct_rank()"]
        
        ReturnMetrics --> RM["cagr()<br/>expected_return()<br/>best(), worst()<br/>consecutive_wins()<br/>win_rate()<br/>avg_win(), avg_loss()"]
        
        RiskMetrics --> Risk["volatility()<br/>max_drawdown()<br/>to_drawdown_series()<br/>drawdown_details()<br/>value_at_risk(), cvar()<br/>ulcer_index()"]
        
        RiskAdjusted --> RA["sharpe(), smart_sharpe()<br/>sortino(), smart_sortino()<br/>calmar()<br/>omega()<br/>probabilistic_sharpe_ratio()"]
        
        BenchmarkRel --> BR["greeks()<br/>information_ratio()<br/>r_squared()<br/>treynor_ratio()<br/>compare()"]
        
        Rolling --> Roll["rolling_sharpe()<br/>rolling_sortino()<br/>rolling_volatility()<br/>rolling_greeks()"]
        
        MonteCarlo --> MC["montecarlo()<br/>montecarlo_sharpe()<br/>montecarlo_drawdown()"]
    end
```

**Key Implementation Details:**

- **Type Hints**: All functions use Python 3.10+ type hints with `Returns = pd.Series | pd.DataFrame` type alias
- **Validation**: `validate_input()` checks for valid pandas objects with datetime indices
- **Dual Input**: Most functions handle both `pd.Series` (single strategy) and `pd.DataFrame` (multiple strategies)
- **Smart Variants**: `smart_sharpe()` and `smart_sortino()` apply `autocorr_penalty()` for autocorrelated returns
- **Divide-by-Zero**: Comprehensive protection added in v0.0.71 using `.replace(0, np.nan)` patterns

Sources:
- [quantstats/stats.py:51-119]() - Basic statistics functions
- [quantstats/stats.py:324-681]() - Return and win/loss metrics
- [quantstats/stats.py:683-836]() - Risk metrics
- [quantstats/stats.py:841-1269]() - Risk-adjusted ratios
- [quantstats/stats.py:1271-1550]() - Benchmark-relative metrics
- [quantstats/stats.py:1552-1800]() - Rolling calculations

### utils.py Organization

The `utils.py` module provides data preparation, transformation, and validation:

```mermaid
graph TD
    subgraph "utils.py Function Categories"
        UtilsRoot["utils.py"]
        
        UtilsRoot --> Validation["Input Validation"]
        UtilsRoot --> Conversion["Data Conversion"]
        UtilsRoot --> Preparation["Data Preparation"]
        UtilsRoot --> Aggregation["Aggregation"]
        UtilsRoot --> Portfolio["Portfolio Tools"]
        UtilsRoot --> Helpers["Helper Functions"]
        
        Validation --> V["validate_input()<br/>DataValidationError<br/>CalculationError"]
        
        Conversion --> C["to_returns()<br/>to_prices()<br/>to_log_returns()<br/>log_returns()<br/>to_excess_returns()"]
        
        Preparation --> P["_prepare_returns()<br/>_prepare_benchmark()<br/>_prepare_prices()<br/>download_returns()"]
        
        Aggregation --> A["aggregate_returns()<br/>group_returns()<br/>rebase()"]
        
        Portfolio --> Port["make_index()<br/>make_portfolio()"]
        
        Helpers --> H["_file_stream()<br/>_in_notebook()<br/>_count_consecutive()<br/>multi_shift()"]
    end
```

**Key Implementation Details:**

- **LRU Cache**: `_prepare_returns()` implements thread-safe LRU caching with `_PREPARE_RETURNS_CACHE` dict (max 100 entries)
- **Cache Key**: `_generate_cache_key()` hashes data using `pd.util.hash_pandas_object()`
- **Auto-Detection**: `_prepare_returns()` detects prices vs returns by checking `if data.min() >= 0 and data.max() > 1`
- **Timezone Normalization**: All functions normalize timezone-aware data to UTC then strip timezone
- **Exception Hierarchy**: Custom exceptions (`DataValidationError`, `CalculationError`, `BenchmarkError`) inherit from `QuantStatsError`

Sources:
- [quantstats/utils.py:35-102]() - Exception classes and validation
- [quantstats/utils.py:105-159]() - Caching system
- [quantstats/utils.py:281-370]() - Conversion functions
- [quantstats/utils.py:580-658]() - `_prepare_returns()` with caching
- [quantstats/utils.py:661-741]() - Benchmark preparation

### reports.py Organization

The `reports.py` module orchestrates metrics and plots to generate comprehensive reports:

```mermaid
graph TD
    subgraph "reports.py Functions"
        ReportsRoot["reports.py"]
        
        ReportsRoot --> MainFuncs["Main Report Functions"]
        ReportsRoot --> SupportFuncs["Support Functions"]
        
        MainFuncs --> HTML["html()<br/>Generates self-contained HTML tearsheet<br/>with embedded SVG/PNG plots"]
        MainFuncs --> Full["full()<br/>Displays comprehensive analysis<br/>in console/notebook"]
        MainFuncs --> Basic["basic()<br/>Displays simplified analysis<br/>in console/notebook"]
        MainFuncs --> Metrics["metrics()<br/>Returns DataFrame of calculated metrics<br/>mode='basic' or 'full'"]
        MainFuncs --> Plots["plots()<br/>Generates suite of plots<br/>mode='basic' or 'full'"]
        
        SupportFuncs --> SF["_get_trading_periods()<br/>_match_dates()<br/>_html_table()<br/>_embed_figure()<br/>_download_html()"]
    end
```

**Key Implementation Details:**

- **Template System**: `html()` loads `report.html` template and replaces `{{placeholder}}` tags with generated content
- **Benchmark Preservation**: `html()` stores `benchmark_original` before date alignment to preserve accurate EOY returns (v0.0.76 fix)
- **Plot Embedding**: Plots embedded as base64-encoded SVG or PNG using `_embed_figure()`
- **Multi-Strategy**: Both `pd.Series` and `pd.DataFrame` inputs supported with column-wise processing
- **Safe Template Loading**: Uses `pathlib.Path` with `.resolve()` and existence validation
- **Metric Calculation**: `metrics()` calls 40+ stats functions and returns formatted DataFrame

Sources:
- [quantstats/reports.py:109-706]() - `html()` function
- [quantstats/reports.py:708-917]() - `full()` function
- [quantstats/reports.py:919-1048]() - `basic()` function
- [quantstats/reports.py:1050-1328]() - `metrics()` function
- [quantstats/reports.py:1330-1520]() - `plots()` function
- [quantstats/reports.py:38-107]() - Helper functions

## Data Flow Through the System

### End-to-End Data Pipeline

```mermaid
flowchart TD
    Input["Raw Input<br/>pd.Series/DataFrame<br/>or ticker string"]
    
    Input --> Validate["validate_input()<br/>Check type, index, NaN"]
    
    Validate --> CacheCheck["Cache Check<br/>_generate_cache_key()<br/>Check _PREPARE_RETURNS_CACHE"]
    
    CacheCheck -->|"Cache Hit"| CachedData["Return Cached Result"]
    CacheCheck -->|"Cache Miss"| Detect["Auto-Detect Data Type<br/>if max > 1: prices<br/>else: returns"]
    
    Detect -->|"Prices"| Convert["pct_change(fill_method=None)"]
    Detect -->|"Returns"| Clean["fillna(0)<br/>replace([inf, -inf], NaN)"]
    
    Convert --> TZ["Timezone Normalization<br/>normalize_timezone()<br/>UTC → naive"]
    Clean --> TZ
    
    TZ -->|"rf > 0"| ExcessRet["to_excess_returns()<br/>returns - rf/nperiods"]
    TZ -->|"rf == 0"| StoreCache["Store in Cache<br/>_PREPARE_RETURNS_CACHE[key]"]
    
    ExcessRet --> StoreCache
    
    StoreCache --> StatsCalc["stats.py Functions<br/>sharpe(), cagr(), etc."]
    StoreCache --> PlotGen["_plotting/wrappers.py<br/>returns(), drawdown(), etc."]
    
    StatsCalc --> ReportMetrics["reports.metrics()<br/>Calculate all metrics"]
    PlotGen --> ReportPlots["reports.plots()<br/>Generate all plots"]
    
    ReportMetrics --> HTMLGen["reports.html()<br/>Embed in template"]
    ReportPlots --> HTMLGen
    
    HTMLGen --> Output["HTML Tearsheet<br/>or console display"]
```

Sources:
- [quantstats/utils.py:65-102]() - `validate_input()`
- [quantstats/utils.py:111-159]() - Cache system
- [quantstats/utils.py:580-658]() - `_prepare_returns()` with auto-detection
- [quantstats/utils.py:507-536]() - `to_excess_returns()`
- [quantstats/reports.py:109-706]() - `html()` orchestration

### Data Preparation with Caching

The `_prepare_returns()` function implements an LRU cache for 10-100x speedup:

```mermaid
flowchart LR
    subgraph "First Call (Cache Miss)"
        Input1["returns data"] --> Hash1["_generate_cache_key()<br/>hash using pd.util.hash_pandas_object()"]
        Hash1 --> Process1["Process data:<br/>1. Detect type<br/>2. Convert if needed<br/>3. Normalize timezone<br/>4. Calculate excess returns"]
        Process1 --> Store["Store in _PREPARE_RETURNS_CACHE<br/>with thread lock"]
        Store --> Return1["Return processed data"]
    end
    
    subgraph "Subsequent Calls (Cache Hit)"
        Input2["same returns data"] --> Hash2["_generate_cache_key()<br/>same hash"]
        Hash2 --> Lookup["Lookup in cache<br/>with thread lock"]
        Lookup --> Return2["Return cached copy<br/>10-100x faster"]
    end
```

**Cache Management:**
- Max size: 100 entries (`_CACHE_MAX_SIZE`)
- Eviction: FIFO, keeps most recent 50 when full
- Thread safety: Uses `threading.Lock()` via `_cache_lock`
- Key generation: `f"{data_hash}_{rf}_{nperiods}"`

Sources:
- [quantstats/utils.py:105-159]() - Cache implementation
- [quantstats/utils.py:580-658]() - `_prepare_returns()` with caching

### Benchmark Data Alignment

The system carefully preserves benchmark data for accurate EOY calculations:

```mermaid
flowchart TD
    BenchInput["Benchmark Input<br/>ticker string or pd.Series"]
    
    BenchInput -->|"string"| Download["download_returns(ticker)<br/>via yfinance"]
    BenchInput -->|"Series"| Copy["benchmark.copy()"]
    
    Download --> StoreOrig["Store benchmark_original<br/>(preserves all dates)"]
    Copy --> StoreOrig
    
    StoreOrig --> PrepBench["_prepare_benchmark()<br/>align with returns.index"]
    
    PrepBench -->|"match_dates=True"| MatchDates["_match_dates()<br/>start from latest non-zero"]
    PrepBench -->|"match_dates=False"| Aligned["Aligned benchmark"]
    
    MatchDates --> Aligned
    
    Aligned --> UseAligned["Use aligned benchmark<br/>for metrics & plots"]
    StoreOrig --> UseOriginal["Use benchmark_original<br/>for stats.compare() EOY table"]
    
    UseAligned --> MetricsCalc["Calculate metrics"]
    UseOriginal --> EOYTable["EOY returns comparison"]
```

**Why Two Benchmarks?**
- `benchmark` (aligned): Used for metrics/plots to match strategy trading calendar
- `benchmark_original`: Used for `stats.compare()` to preserve accurate yearly returns including non-trading days

Sources:
- [quantstats/reports.py:224-260]() - Benchmark preservation logic
- [quantstats/reports.py:341-357]() - EOY comparison using original benchmark
- [quantstats/utils.py:699-741]() - `_prepare_benchmark()` alignment
- [quantstats/reports.py:69-106]() - `_match_dates()` function

## Pandas Extension Mechanism

QuantStats provides an optional extension mechanism that adds methods directly to pandas objects:

### Extension Architecture

```mermaid
graph TB
    subgraph "Extension System"
        ExtFunc["extend_pandas() function<br/>in __init__.py"]
        
        ExtFunc --> PandasObj["pandas.core.base.PandasObject<br/>(base class for Series/DataFrame)"]
        
        PandasObj --> StatsExt["Stats Extensions<br/>60+ methods"]
        PandasObj --> UtilsExt["Utils Extensions<br/>15+ methods"]
        PandasObj --> PlotsExt["Plotting Extensions<br/>15+ methods"]
        PandasObj --> ReportsExt["Report Extensions<br/>1 method"]
    end
    
    subgraph "Usage Examples"
        StatsExt --> Ex1["returns.sharpe()<br/>returns.cagr()<br/>returns.max_drawdown()"]
        UtilsExt --> Ex2["prices.to_returns()<br/>returns.aggregate_returns()<br/>returns.rebase()"]
        PlotsExt --> Ex3["returns.plot_returns()<br/>returns.plot_drawdown()<br/>returns.plot_snapshot()"]
        ReportsExt --> Ex4["returns.metrics()"]
    end
```

### Implementation Details

The `extend_pandas()` function dynamically adds attributes to `PandasObject`:

**Categories of Extended Methods:**

| Category | Methods Added | Example |
|----------|---------------|---------|
| Basic Stats | `compsum`, `comp`, `pct_rank`, `best`, `worst` | `df.compsum()` |
| Return Metrics | `expected_return`, `consecutive_wins`, `win_rate`, `avg_win` | `df.win_rate()` |
| Risk Metrics | `volatility`, `max_drawdown`, `value_at_risk`, `cvar` | `df.max_drawdown()` |
| Risk-Adjusted | `sharpe`, `sortino`, `calmar`, `omega`, `ulcer_index` | `df.sharpe()` |
| Rolling | `rolling_sharpe`, `rolling_sortino`, `rolling_volatility` | `df.rolling_sharpe()` |
| Benchmark | `r_squared`, `information_ratio`, `greeks`, `compare` | `df.greeks(benchmark)` |
| Monte Carlo | `montecarlo`, `montecarlo_sharpe`, `montecarlo_drawdown` | `df.montecarlo()` |
| Utils | `to_returns`, `to_prices`, `log_returns`, `rebase` | `df.to_returns()` |
| Plots | `plot_returns`, `plot_drawdown`, `plot_snapshot` | `df.plot_returns()` |

**Activation:**

```python
import quantstats as qs
qs.extend_pandas()  # Now all methods available on pd.Series/DataFrame

# Example usage:
returns.sharpe()  # Instead of qs.stats.sharpe(returns)
returns.plot_returns()  # Instead of qs.plots.returns(returns)
```

**Implementation Pattern:**

```python
# In __init__.py
def extend_pandas():
    from pandas.core.base import PandasObject as _po
    
    # Add stats methods
    _po.sharpe = stats.sharpe
    _po.cagr = stats.cagr
    # ... 60+ more assignments
    
    # Add utils methods  
    _po.to_returns = utils.to_returns
    # ... 15+ more assignments
    
    # Add plotting methods
    _po.plot_returns = plots.returns
    # ... 15+ more assignments
```

**Design Considerations:**

- **Opt-in**: Users must call `extend_pandas()` explicitly (not done by default)
- **Namespace Safety**: All methods prefixed with `plot_` for plotting to avoid conflicts
- **Type Compatibility**: Works with both `pd.Series` and `pd.DataFrame` inputs
- **No Monkey Patching**: Uses official pandas extension point (`PandasObject`)

Sources:
- [quantstats/__init__.py:33-159]() - Complete `extend_pandas()` implementation

## Compatibility Layer System

QuantStats maintains compatibility across multiple versions of pandas (1.5+, 2.0+, 2.2+) and numpy (1.21+, 1.24+) through two compatibility modules.

### _compat.py: pandas Compatibility

The `_compat.py` module handles pandas version differences:

```mermaid
graph TB
    subgraph "_compat.py Functions"
        CompatRoot["_compat.py"]
        
        CompatRoot --> FreqAlias["get_frequency_alias()<br/>M→ME, Q→QE, A→YE<br/>for pandas 2.2+"]
        CompatRoot --> SafeResample["safe_resample()<br/>Handles UnsupportedFunctionCall<br/>tries resample, falls back to asfreq"]
        CompatRoot --> SafeConcat["safe_concat()<br/>Handles sort parameter differences<br/>pandas 1.x vs 2.x"]
        CompatRoot --> SafeAppend["safe_append()<br/>Replaces deprecated DataFrame.append<br/>uses pd.concat"]
        CompatRoot --> TZNorm["normalize_timezone()<br/>UTC → naive conversion<br/>prevents comparison errors"]
        CompatRoot --> SafeYF["safe_yfinance_download()<br/>Handles proxy param differences<br/>yfinance 0.1.x vs 0.2.x"]
    end
    
    subgraph "Breaking Changes Handled"
        Pandas22["pandas 2.2.0<br/>FutureWarning for M/Q/A"] --> FreqAlias
        Pandas20["pandas 2.0.0<br/>Deprecated append()"] --> SafeAppend
        TZIssue["Timezone comparison errors<br/>datetime64[ns] vs datetime64[ns, UTC]"] --> TZNorm
        YFProxy["yfinance proxy parameter<br/>changed across versions"] --> SafeYF
    end
```

**Key Functions:**

1. **`get_frequency_alias(freq: str) -> str`**
   - Maps deprecated aliases: `M` → `ME`, `Q` → `QE`, `A` → `YE`
   - Prevents FutureWarning in pandas 2.2+
   - Used by: `safe_resample()`, `aggregate_returns()`

2. **`safe_resample(series, freq)`**
   - Tries `resample(freq).last()` first
   - Falls back to `asfreq()` if UnsupportedFunctionCall raised
   - Handles frequency compatibility across pandas versions

3. **`normalize_timezone(data)`**
   - Converts timezone-aware data: `UTC → naive`
   - Prevents: "Cannot compare dtypes datetime64[ns] and datetime64[ns, UTC]"
   - Called by: `_prepare_returns()`, `_prepare_benchmark()`, `aggregate_returns()`

4. **`safe_yfinance_download(**kwargs)`**
   - Detects yfinance version
   - Handles proxy parameter: `proxy=` vs `proxies=`
   - Returns downloaded data with proper handling

Sources:
- [quantstats/_compat.py:1-200]() - Complete compatibility module
- [quantstats/utils.py:461]() - Usage in `aggregate_returns()`
- [quantstats/utils.py:649]() - Usage in `_prepare_returns()`
- [quantstats/utils.py:732]() - Usage in `_prepare_benchmark()`

### _numpy_compat.py: numpy Compatibility

The `_numpy_compat.py` module handles numpy version differences:

```mermaid
graph TB
    subgraph "_numpy_compat.py Functions"
        NumpyRoot["_numpy_compat.py"]
        
        NumpyRoot --> Product["product<br/>Alias for np.prod<br/>numpy 1.25+ deprecated np.product"]
        NumpyRoot --> SafeOp["safe_numpy_operation()<br/>Routes to correct function<br/>based on numpy version"]
        NumpyRoot --> SafePercentile["safe_percentile()<br/>safe_nanpercentile()<br/>safe_quantile()"]
        NumpyRoot --> SafeRandom["safe_random_seed()<br/>Uses np.random.default_rng()<br/>instead of deprecated np.random.seed()"]
    end
    
    subgraph "Breaking Changes Handled"
        Numpy125["numpy 1.25.0<br/>Deprecated np.product"] --> Product
        NumpyRandom["numpy 1.17+<br/>New random API"] --> SafeRandom
        NumpyPercentile["Percentile functions<br/>behavior changes"] --> SafePercentile
    end
```

**Key Functions:**

1. **`product`**
   - Alias for `np.prod` (numpy 1.25+ removed `np.product`)
   - Used by: `stats.comp()`, `stats.expected_return()`

2. **`safe_percentile(arr, q, **kwargs)`**
   - Wrapper for `np.percentile()` with consistent behavior
   - Handles axis parameter differences
   - Used by: `stats.value_at_risk()`, `stats.conditional_value_at_risk()`

3. **`safe_random_seed(seed: int)`**
   - Uses new API: `np.random.default_rng(seed)`
   - Replaces deprecated: `np.random.seed(seed)`
   - Used by: `_montecarlo.py` simulation functions

Sources:
- [quantstats/_numpy_compat.py:1-150]() - Complete numpy compatibility module
- [quantstats/stats.py:99-118]() - Usage of `product` alias

### Compatibility Testing Matrix

The CI/CD system validates compatibility across versions:

| pandas Version | numpy Version | Python Version | Status |
|----------------|---------------|----------------|--------|
| 1.5.0-1.5.3 | 1.21.0-1.23.5 | 3.8-3.11 | ✓ Supported |
| 2.0.0-2.1.4 | 1.24.0-1.26.0 | 3.9-3.12 | ✓ Supported |
| 2.2.0+ | 1.26.0+ | 3.10-3.13 | ✓ Supported |

Sources:
- [.github/workflows/test-compatibility.yml:1-100]() - CI/CD matrix testing

## Error Handling and Validation

QuantStats implements comprehensive error handling and validation throughout the system.

### Exception Hierarchy

```mermaid
graph TB
    BaseError["QuantStatsError<br/>(base exception)"]
    
    BaseError --> DataValidation["DataValidationError<br/>Invalid input data"]
    BaseError --> Calculation["CalculationError<br/>Calculation failures"]
    BaseError --> Plotting["PlottingError<br/>Visualization errors"]
    BaseError --> Benchmark["BenchmarkError<br/>Benchmark data issues"]
    
    DataValidation --> Ex1["None input<br/>Empty data<br/>Invalid index type"]
    Calculation --> Ex2["Division by zero<br/>NaN results<br/>Missing required params"]
    Plotting --> Ex3["Matplotlib errors<br/>Invalid figure format"]
    Benchmark --> Ex4["Download failures<br/>Misaligned dates"]
```

Sources:
- [quantstats/utils.py:34-62]() - Exception class definitions

### Input Validation System

The `validate_input()` function performs comprehensive checks:

```mermaid
flowchart TD
    Input["Input Data"] --> CheckNone["Check if None"]
    CheckNone -->|"is None"| RaiseNone["raise DataValidationError<br/>'Input data cannot be None'"]
    CheckNone -->|"not None"| CheckType["Check Type"]
    
    CheckType -->|"not Series/DataFrame"| RaiseType["raise DataValidationError<br/>'Must be pandas Series or DataFrame'"]
    CheckType -->|"is Series/DataFrame"| CheckEmpty["Check if Empty"]
    
    CheckEmpty -->|"len == 0"| RaiseEmpty["raise DataValidationError<br/>'Input data cannot be empty'"]
    CheckEmpty -->|"len > 0"| CheckAllNaN["Check All NaN"]
    
    CheckAllNaN -->|"dropna().empty"| RaiseNaN["raise DataValidationError<br/>'Contains only NaN values'"]
    CheckAllNaN -->|"has data"| CheckIndex["Check Index Type"]
    
    CheckIndex -->|"not DatetimeIndex"| TryConvert["Try pd.to_datetime(index)"]
    CheckIndex -->|"is DatetimeIndex"| Valid["✓ Valid Input"]
    
    TryConvert -->|"Success"| Valid
    TryConvert -->|"Exception"| RaiseIndex["raise DataValidationError<br/>'Must have valid datetime index'"]
```

**Validation Points:**

1. **Type Check**: `isinstance(data, (pd.Series, pd.DataFrame))`
2. **Empty Check**: `len(data) == 0` or `data.dropna().empty`
3. **Index Check**: `isinstance(data.index, (pd.DatetimeIndex, pd.RangeIndex))`
4. **Auto-conversion**: Attempts `pd.to_datetime(data.index)` for string indices

Sources:
- [quantstats/utils.py:65-102]() - `validate_input()` implementation

### Divide-by-Zero Protection

v0.0.71 added comprehensive divide-by-zero protection across all ratio calculations:

**Pattern Used Throughout stats.py:**

```python
# Before (could raise ZeroDivisionError)
ratio = numerator / denominator

# After (v0.0.71+)
if isinstance(denominator, pd.Series):
    ratio = numerator / denominator.replace(0, np.nan)
else:
    if denominator == 0:
        ratio = np.nan
    else:
        ratio = numerator / denominator
```

**Functions Protected:**
- `sharpe()`, `sortino()`, `calmar()`, `omega()`: Replace zero volatility/drawdown with NaN
- `information_ratio()`: Handle zero tracking error
- `payoff_ratio()`: Handle zero average loss
- `profit_factor()`: Handle zero total losses

Sources:
- [quantstats/stats.py:841-1050]() - Sharpe/Sortino with protection
- [quantstats/stats.py:1155-1200]() - Calmar with protection
- [quantstats/stats.py:1785-1850]() - Payoff ratio with protection

### DataFrame vs Series Ambiguity Resolution

QuantStats handles the "truth value of Series is ambiguous" error with careful conditional logic:

**Pattern for Conditional Checks:**

```python
# Unsafe (raises ValueError with Series input)
if returns.mean() > 0:
    ...

# Safe (handles both Series and scalar)
mean_returns = returns.mean()
if isinstance(mean_returns, pd.Series):
    # Handle Series case
    result = mean_returns.apply(lambda x: x if x > 0 else 0)
else:
    # Handle scalar case
    result = mean_returns if mean_returns > 0 else 0
```

**Common Resolutions:**

1. **Use `.any()` or `.all()`**: `if (returns > 0).any()`
2. **Check type first**: `if isinstance(result, pd.Series)`
3. **Use `.replace()`**: `result.replace(0, np.nan)` instead of `result if result != 0`

Sources:
- [quantstats/stats.py:1036-1050]() - Series handling in `sortino()`
- [quantstats/reports.py:95-100]() - DataFrame detection in reports

### NaN Handling Strategy

QuantStats uses a consistent NaN handling strategy:

1. **Drop NaN at Input**: `returns.dropna()` in preparation functions
2. **Propagate NaN in Calculations**: Let pandas/numpy propagate NaN naturally
3. **Filter NaN at Output**: `.dropna()` before final aggregations
4. **Replace Invalid with NaN**: `.replace([np.inf, -np.inf], float('NaN'))`

**Example from `_prepare_returns()`:**

```python
# Clean data by removing infinite values
data = data.replace([np.inf, -np.inf], float("NaN"))

# Fill NaN with 0 for returns (missing days = no return)
if isinstance(data, (pd.DataFrame, pd.Series)):
    data = data.fillna(0).replace([np.inf, -np.inf], float("NaN"))
```

Sources:
- [quantstats/utils.py:622-626]() - NaN handling in `_prepare_returns()`
- [quantstats/utils.py:317-318]() - NaN handling in `to_prices()`

## Architecture Strengths and Considerations

### Strengths

1. **Modularity**: Clear separation of concerns between data preparation, analysis, visualization, and reporting
2. **Extensibility**: Pandas extension mechanism provides an intuitive API
3. **Versatility**: Support for both simple and complex analysis workflows

### Considerations

1. **In-Memory Processing**: All data is processed in memory, which could be limiting for very large datasets
2. **Synchronous Execution**: Operations are executed synchronously, which may impact performance for heavy computations

## Integration Points

QuantStats provides multiple integration points for extending its functionality:

1. **Data Sources**: Integration with external data sources through the utils module
2. **Benchmark Comparison**: Integration with benchmark data for comparative analysis
3. **Custom Metrics**: Ability to calculate custom metrics using the existing framework
4. **Visualization Customization**: Extensible visualization capabilities

Sources:
- [quantstats/utils.py:238-288]() - Benchmark preparation function
- [quantstats/utils.py:340-410]() - Portfolio construction from external data

---

