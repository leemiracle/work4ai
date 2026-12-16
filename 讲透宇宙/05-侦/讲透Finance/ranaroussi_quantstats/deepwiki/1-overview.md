<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/quantstats · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/2026-modernization-plan.md](.claude/2026-modernization-plan.md)
- [.claude/PROJECT.md](.claude/PROJECT.md)
- [.travis.yml](.travis.yml)
- [quantstats/__init__.py](quantstats/__init__.py)

</details>



## Purpose and Scope

QuantStats is a Python library for portfolio analytics that provides 50+ performance metrics, visualization functions, and HTML tearsheet generation for quantitative trading strategies. This page introduces the library's architecture, core components, and data flow patterns.

For installation instructions and basic usage examples, see [Getting Started](#2). For detailed documentation of specific subsystems, see [Statistical Analysis](#3), [Data Preparation](#4), [Visualization System](#5), and [Report Generation](#6).

**Sources:** [quantstats/__init__.py:1-27](), [.claude/PROJECT.md:5-9]()

---

## What QuantStats Does

QuantStats analyzes financial return series (pandas Series or DataFrame) to produce:

1. **Performance Metrics**: CAGR, Sharpe ratio, Sortino ratio, maximum drawdown, Value at Risk (VaR), and 45+ other statistics
2. **Visual Analysis**: Returns plots, drawdown charts, rolling metrics, distribution histograms, monthly heatmaps
3. **HTML Tearsheets**: Self-contained reports with embedded metrics tables and SVG/base64 plots
4. **Benchmark Comparison**: Strategy performance relative to a benchmark index (alpha, beta, R-squared, Information Ratio)

The library operates on return series with datetime indices. It automatically handles data preparation, timezone normalization, and frequency resampling through compatibility layers that support pandas 1.5+ through 2.2+ and numpy 1.24+.

**Sources:** [quantstats/__init__.py:1-4](), [.claude/PROJECT.md:8](), [quantstats/reports.py](), [quantstats/stats.py]()

---

## Core Module Architecture

```mermaid
graph TB
    subgraph "User Interface"
        User["User Code"]
        ExtPandas["extend_pandas()<br/>Optional pandas extensions"]
    end
    
    subgraph "Public API Modules"
        Stats["stats.py<br/>50+ metrics<br/>sharpe, sortino, cagr, etc."]
        Plots["plots.py<br/>Facade to _plotting"]
        Reports["reports.py<br/>html, full, basic, metrics"]
        Utils["utils.py<br/>Data prep & downloads"]
    end
    
    subgraph "Internal Systems"
        PlottingCore["_plotting/core.py<br/>Matplotlib rendering"]
        PlottingWrap["_plotting/wrappers.py<br/>18+ plot functions"]
        MonteCarlo["_montecarlo.py<br/>Simulation engine"]
        Compat["_compat.py<br/>pandas compatibility"]
        NumpyCompat["_numpy_compat.py<br/>numpy compatibility"]
    end
    
    User --> Reports
    User --> Stats
    User --> Plots
    User --> Utils
    ExtPandas -.-> Stats
    ExtPandas -.-> Plots
    ExtPandas -.-> Utils
    
    Reports --> Stats
    Reports --> PlottingWrap
    Reports --> Utils
    
    Stats --> Utils
    Stats --> Compat
    Stats --> NumpyCompat
    Stats --> MonteCarlo
    
    Plots --> PlottingWrap
    PlottingWrap --> PlottingCore
    PlottingWrap --> Stats
    PlottingWrap --> Utils
    
    Utils --> Compat
    
    PlottingCore -.-> Compat
```

**Diagram: Core module organization with primary dependencies**

The library consists of four user-facing modules exposed through `quantstats.__init__.py`:

- **`stats.py`**: Statistical calculation engine containing 50+ functions organized into return metrics, risk metrics, risk-adjusted ratios, benchmark-relative metrics, rolling calculations, and win/loss analysis
- **`plots.py`**: Visualization facade that delegates to `_plotting/wrappers.py` for high-level plot functions
- **`reports.py`**: Report generation orchestrator with four entry points: `html()`, `full()`, `basic()`, and `metrics()`
- **`utils.py`**: Data acquisition (yfinance integration), transformation (returns ↔ prices), validation, and preparation with LRU caching

Three internal modules provide critical support:

- **`_plotting/`**: Two-tier visualization system with wrappers (high-level API) and core (matplotlib rendering)
- **`_montecarlo.py`**: Monte Carlo simulation engine returning `MonteCarloResult` dataclass instances
- **`_compat.py` and `_numpy_compat.py`**: Compatibility shims for pandas 1.5-2.2+ and numpy 1.24+ version differences

The `extend_pandas()` function (disabled by default at line 160) can inject QuantStats methods directly into pandas DataFrame/Series objects for method chaining like `df.sharpe()` or `df.plot_snapshot()`.

**Sources:** [quantstats/__init__.py:20-28](), [quantstats/__init__.py:33-158](), [.claude/PROJECT.md:44-58]()

---

## Data Flow Pipeline

```mermaid
graph LR
    subgraph "Input Sources"
        Ticker["Ticker<br/>string"]
        RawReturns["Returns<br/>Series/DataFrame"]
        RawPrices["Prices<br/>Series/DataFrame"]
    end
    
    subgraph "utils.py - Data Preparation"
        Download["download_returns()<br/>yfinance fetch"]
        PrepReturn["_prepare_returns()<br/>LRU cached"]
        PrepBench["_prepare_benchmark()"]
        Validate["validate_input()"]
        ToReturns["to_returns()<br/>prices → returns"]
    end
    
    subgraph "_compat.py - Normalization"
        TZNorm["normalize_timezone()<br/>UTC → naive"]
        SafeResample["safe_resample()<br/>freq alias mapping"]
    end
    
    subgraph "Processing"
        StatsCalc["stats.py functions<br/>sharpe, max_drawdown, etc."]
        PlotGen["_plotting/wrappers.py<br/>snapshot, drawdown, etc."]
        ReportGen["reports.py<br/>html, full, basic"]
    end
    
    subgraph "Output"
        Metrics["Metrics<br/>float/Series"]
        Plots["Plots<br/>matplotlib figures"]
        HTML["HTML<br/>tearsheet files"]
    end
    
    Ticker --> Download
    Download --> PrepReturn
    RawPrices --> ToReturns
    ToReturns --> PrepReturn
    RawReturns --> Validate
    Validate --> PrepReturn
    
    PrepReturn --> TZNorm
    TZNorm --> SafeResample
    SafeResample --> StatsCalc
    SafeResample --> PlotGen
    
    PrepBench --> TZNorm
    
    StatsCalc --> Metrics
    PlotGen --> Plots
    ReportGen --> HTML
    
    StatsCalc --> ReportGen
    PlotGen --> ReportGen
```

**Diagram: Data flow from raw inputs through preparation to outputs**

All data enters the system through one of three paths:

1. **Ticker symbols**: Passed to `download_returns()` which fetches historical data via yfinance
2. **Price series**: Converted to returns via `to_returns()` (percentage change calculation)
3. **Return series**: Direct input, most common path

The `_prepare_returns()` function at [quantstats/utils.py]() is the central normalization point. It:
- Validates input structure with `validate_input()` (checks for pandas Series/DataFrame with datetime index)
- Normalizes timezones via `_compat.normalize_timezone()` (converts UTC-aware to naive to prevent comparison errors)
- Applies frequency resampling via `_compat.safe_resample()` (handles pandas 2.2+ frequency alias changes like M→ME)
- Implements LRU caching (10-100x speedup for repeated calculations)

The prepared data then flows to three processing layers:
- **`stats.py`**: Calculates numerical metrics (returns scalar for Series, Series for DataFrame)
- **`_plotting/wrappers.py`**: Generates matplotlib figures by calling `_plotting/core.py` primitives
- **`reports.py`**: Orchestrates both stats and plotting to produce HTML/console output

**Sources:** [quantstats/utils.py](), [quantstats/_compat.py](), [quantstats/stats.py](), [quantstats/_plotting/wrappers.py](), [quantstats/reports.py]()

---

## Statistics Engine: stats.py

The `stats.py` module contains 50+ functions organized into six analytical categories:

| Category | Key Functions | Purpose |
|----------|--------------|---------|
| **Return Metrics** | `cagr()`, `comp()`, `expected_return()`, `best()`, `worst()` | Measure absolute performance |
| **Risk Metrics** | `volatility()`, `max_drawdown()`, `value_at_risk()`, `conditional_value_at_risk()`, `ulcer_index()` | Quantify risk dimensions |
| **Risk-Adjusted Ratios** | `sharpe()`, `sortino()`, `calmar()`, `omega()` | Combine return and risk |
| **Benchmark-Relative** | `greeks()`, `information_ratio()`, `treynor_ratio()`, `r_squared()` | Compare to baseline |
| **Rolling Calculations** | `rolling_sharpe()`, `rolling_sortino()`, `rolling_volatility()`, `rolling_greeks()` | Time-series analysis |
| **Win/Loss Analysis** | `win_rate()`, `payoff_ratio()`, `profit_factor()`, `consecutive_wins()` | Period-based outcomes |

Each function accepts both Series (single strategy) and DataFrame (multiple strategies) inputs. For DataFrames, operations are applied column-wise. The functions include comprehensive divide-by-zero protection (added in v0.0.71) and return NaN rather than raising exceptions when calculations are undefined.

Special function variants:
- **`smart_sharpe()` / `smart_sortino()`**: Apply autocorrelation penalty to account for return smoothing
- **`probabilistic_sharpe_ratio()` / `probabilistic_sortino_ratio()`**: Return probability that observed ratio exceeds threshold
- **`compare()`**: Generate side-by-side comparison DataFrames for multiple strategies and benchmarks

All functions depend on `_prepare_returns()` for input normalization and use compatibility layers (`_compat.py`, `_numpy_compat.py`) to handle pandas/numpy version differences.

**Sources:** [quantstats/stats.py](), [quantstats/__init__.py:40-136](), [.claude/PROJECT.md:16-18]()

---

## Visualization System: plots.py and _plotting/

```mermaid
graph TB
    subgraph "High-Level API: _plotting/wrappers.py"
        Snapshot["snapshot()<br/>3-panel overview"]
        Returns["returns() / log_returns()<br/>Cumulative performance"]
        Yearly["yearly_returns()<br/>Annual bars"]
        Histogram["histogram() / distribution()<br/>Return distribution"]
        Drawdown["drawdown() / drawdowns_periods()<br/>Underwater analysis"]
        RollingMetrics["rolling_sharpe()<br/>rolling_sortino()<br/>rolling_volatility()<br/>rolling_beta()"]
        Monthly["monthly_heatmap()<br/>Calendar view"]
        MC["montecarlo()<br/>montecarlo_distribution()"]
    end
    
    subgraph "Core Rendering: _plotting/core.py"
        PlotTimeseries["plot_timeseries()<br/>Line plots"]
        PlotBars["plot_returns_bars()<br/>Bar charts"]
        PlotHist["plot_histogram()<br/>Histograms"]
        PlotDist["plot_distribution()<br/>Box plots"]
        PlotRollStats["plot_rolling_stats()<br/>Rolling windows"]
        PlotRollBeta["plot_rolling_beta()<br/>Beta over time"]
        PlotDD["plot_longest_drawdowns()<br/>Period highlights"]
    end
    
    subgraph "Styling"
        Colors["_get_colors()<br/>FLATUI/GRAYSCALE"]
        Formatters["format_cur_axis()<br/>format_pct_axis()"]
    end
    
    Snapshot --> PlotTimeseries
    Returns --> PlotTimeseries
    Yearly --> PlotBars
    Histogram --> PlotHist
    Drawdown --> PlotTimeseries
    RollingMetrics --> PlotRollStats
    Monthly --> PlotHist
    
    PlotTimeseries --> Colors
    PlotBars --> Formatters
    PlotHist --> Colors
```

**Diagram: Two-tier plotting architecture with function mappings**

The visualization system uses a two-layer design:

**Layer 1: `_plotting/wrappers.py`** (18+ functions)
- High-level convenience API organized by analytical purpose
- Handles data preparation by calling `_prepare_returns()` and `_prepare_benchmark()`
- Performs statistical calculations by calling `stats.py` functions (e.g., `stats.compsum()`, `stats.to_drawdown_series()`)
- Delegates rendering to Layer 2 core functions
- Examples: `snapshot()`, `drawdown()`, `monthly_heatmap()`, `rolling_beta()`

**Layer 2: `_plotting/core.py`** (10+ functions)
- Low-level matplotlib rendering primitives
- Direct interaction with `matplotlib.pyplot` and `seaborn`
- No data preparation or statistical logic
- Examples: `plot_timeseries()`, `plot_returns_bars()`, `plot_rolling_stats()`

The `plots.py` module is a thin facade that re-exports functions from `_plotting/wrappers.py`. Users import via `quantstats.plots.snapshot()` but the implementation lives in the `_plotting/` subpackage.

Styling is centralized through:
- **`_get_colors()`**: Returns color palettes (FLATUI for color displays, GRAYSCALE for print)
- **`format_cur_axis()` / `format_pct_axis()`**: Format axis labels as currency or percentages
- **Seaborn theme**: Applied via `seaborn.set(font_scale=..., style="white")` for consistent visual appearance

**Sources:** [quantstats/plots.py](), [quantstats/_plotting/wrappers.py](), [quantstats/_plotting/core.py]()

---

## Report Generation: reports.py

The `reports.py` module provides four entry points with different output formats:

| Function | Purpose | Output Format | Use Case |
|----------|---------|---------------|----------|
| `html()` | Comprehensive tearsheet | HTML file or download | Full analysis for archiving |
| `full()` | Detailed analysis | Console/Jupyter display | Interactive exploration |
| `basic()` | Simplified analysis | Console/Jupyter display | Quick overview |
| `metrics()` | Metrics only | pandas DataFrame | Programmatic access |

### HTML Report Generation Flow

```mermaid
graph TB
    Input["Returns + Benchmark<br/>+ Configuration"]
    
    subgraph "reports.html() Orchestration"
        LoadTemplate["Load report.html template"]
        CalcMetrics["Calculate 50+ metrics<br/>via stats.py"]
        CompTable["Generate comparison tables<br/>stats.compare()"]
        DDTable["Generate drawdown details<br/>stats.drawdown_details()"]
        GenPlots["Generate 10+ plots<br/>_plotting/wrappers.py"]
        EmbedPlots["Embed plots as SVG/base64"]
        Replace["Replace {{placeholders}}"]
    end
    
    Output["Self-contained HTML file"]
    
    Input --> LoadTemplate
    LoadTemplate --> CalcMetrics
    CalcMetrics --> CompTable
    CompTable --> DDTable
    DDTable --> GenPlots
    GenPlots --> EmbedPlots
    EmbedPlots --> Replace
    Replace --> Output
```

**Diagram: HTML report generation pipeline**

The `html()` function at [quantstats/reports.py]() implements a template-based approach:

1. **Load Template**: Reads `report.html` containing placeholders like `{{metrics}}`, `{{plot_snapshot}}`, `{{eoy_returns}}`
2. **Calculate Metrics**: Calls 40+ functions from `stats.py` to populate metrics dictionary
3. **Generate Tables**: 
   - End-of-year returns via `stats.compare()` (preserves original benchmark for accurate yearly calculations)
   - Drawdown details via `stats.drawdown_details()` (top 5 longest drawdowns with recovery times)
4. **Generate Plots**: Calls plotting functions (returns, histogram, drawdown, rolling metrics, etc.)
5. **Embed Media**: Converts matplotlib figures to SVG strings or base64-encoded images
6. **Template Substitution**: Replaces all `{{placeholder}}` markers with generated content
7. **Output**: Saves HTML file or triggers browser download (via `_download_html()`)

Critical implementation details:
- **Benchmark Preservation** (v0.0.76): Original benchmark is used for EOY calculations to ensure consistency regardless of strategy trading calendar
- **DataFrame Handling** (v0.0.74): Properly detects multi-strategy DataFrames and generates comparison tables
- **Error Protection**: All metric calculations wrapped in try/except to prevent single failures from breaking entire report

The `full()` and `basic()` functions follow similar orchestration but output to console/Jupyter using formatted tables and inline plots instead of HTML.

**Sources:** [quantstats/reports.py](), [quantstats/report.html](), [.claude/2026-modernization-plan.md:104-105]()

---

## Data Utilities: utils.py

The `utils.py` module handles data acquisition, transformation, and validation:

### Data Transformation Functions

| Function | Purpose | Example |
|----------|---------|---------|
| `to_returns()` | Convert prices → returns | `(prices / prices.shift(1)) - 1` |
| `to_prices()` | Convert returns → prices | `(1 + returns).cumprod() * starting_value` |
| `to_log_returns()` | Convert to log returns | `np.log(prices / prices.shift(1))` |
| `rebase()` | Normalize to 100 starting value | Comparative visualization |
| `aggregate_returns()` | Resample to different frequency | Daily → monthly returns |
| `to_excess_returns()` | Subtract risk-free rate | For Sharpe calculation |

### Data Acquisition Functions

- **`download_returns()`**: Fetches historical data from Yahoo Finance via yfinance, handling proxy configuration differences through `_compat.safe_yfinance_download()`
- **`make_portfolio()`**: Constructs weighted portfolio from multiple tickers
- **`make_index()`**: Creates equal-weighted index from multiple tickers

### Data Preparation Functions

The core preparation function is **`_prepare_returns()`** at [quantstats/utils.py](). It implements:

1. **Input Validation**: Checks for valid pandas Series/DataFrame with datetime index via `validate_input()`
2. **Timezone Normalization**: Converts UTC-aware to naive via `_compat.normalize_timezone()` to prevent "Cannot compare dtypes datetime64[ns] and datetime64[ns, UTC]" errors
3. **Frequency Resampling**: Applies `_compat.safe_resample()` which handles pandas 2.2+ frequency alias changes (M→ME, Q→QE, A→YE)
4. **LRU Caching**: Uses `functools.lru_cache` for 10-100x speedup on repeated calculations (per CHANGELOG)

The **`_prepare_benchmark()`** function performs similar normalization plus alignment: it reindexes the benchmark to match the strategy's date range and fills missing values.

**Sources:** [quantstats/utils.py](), [quantstats/_compat.py](), [.claude/PROJECT.md:20-21]()

---

## Compatibility Architecture

```mermaid
graph TB
    subgraph "External Dependencies"
        Pandas["pandas 1.5.0 - 2.2.0+"]
        Numpy["numpy 1.24.0 - 1.26.0+"]
        YFinance["yfinance"]
    end
    
    subgraph "_compat.py - pandas Compatibility"
        FreqAlias["get_frequency_alias()<br/>M→ME, Q→QE, A→YE"]
        SafeResample["safe_resample()<br/>Handle freq changes"]
        TZNorm["normalize_timezone()<br/>UTC → naive"]
        SafeYF["safe_yfinance_download()<br/>Proxy param handling"]
    end
    
    subgraph "_numpy_compat.py - numpy Compatibility"
        Product["product()<br/>Alias to np.prod"]
        SafePercentile["safe_percentile()<br/>safe_quantile()"]
    end
    
    subgraph "Core Modules"
        Stats["stats.py"]
        Utils["utils.py"]
        Plotting["_plotting/"]
    end
    
    Pandas --> FreqAlias
    Pandas --> SafeResample
    Pandas --> TZNorm
    YFinance --> SafeYF
    Numpy --> Product
    Numpy --> SafePercentile
    
    FreqAlias --> SafeResample
    SafeResample --> Stats
    SafeResample --> Utils
    TZNorm --> Stats
    TZNorm --> Utils
    SafeYF --> Utils
    Product --> Stats
    SafePercentile --> Stats
```

**Diagram: Compatibility layer architecture handling version differences**

Two compatibility modules insulate the core codebase from breaking changes in pandas and numpy:

### _compat.py - pandas Compatibility

Handles three major compatibility issues:

1. **Frequency Alias Changes (pandas 2.2.0+)**
   - **Problem**: pandas deprecated offset aliases M/Q/A in favor of ME/QE/YE (month-end, quarter-end, year-end)
   - **Solution**: `get_frequency_alias()` maps old → new aliases based on pandas version
   - **Usage**: All resampling operations route through `safe_resample()` which applies correct aliases

2. **Timezone Comparison Errors**
   - **Problem**: "Cannot compare dtypes datetime64[ns] and datetime64[ns, UTC]"
   - **Solution**: `normalize_timezone()` strips timezone info to create naive datetime
   - **Usage**: Applied in `_prepare_returns()` and `_prepare_benchmark()`

3. **yfinance API Changes**
   - **Problem**: Proxy parameter handling changed between versions
   - **Solution**: `safe_yfinance_download()` wraps download with proper parameter passing
   - **Usage**: Called by `download_returns()`

### _numpy_compat.py - numpy Compatibility

Handles numpy 1.25+ deprecations:

1. **`product()` Function Deprecation**
   - **Problem**: `np.product()` deprecated in favor of `np.prod()`
   - **Solution**: `product()` function aliases to `np.prod()`
   - **Usage**: Used in statistical calculations in `stats.py`

2. **Percentile/Quantile Functions**
   - **Problem**: API changes and deprecation warnings
   - **Solution**: `safe_percentile()`, `safe_nanpercentile()`, `safe_quantile()` wrappers
   - **Usage**: Used in VaR/CVaR calculations

The CI/CD system validates compatibility across a matrix defined in [.github/workflows/test-compatibility.yml](): pandas 1.5.0-2.2.0, numpy 1.21.0-1.26.0, Python 3.8-3.13.

**Sources:** [quantstats/_compat.py](), [quantstats/_numpy_compat.py](), [.claude/2026-modernization-plan.md:44-54]()

---

## Package Entry Point: __init__.py

The `quantstats/__init__.py` module serves three purposes:

### 1. Module Export

Lines 25-27 expose the four main modules:
```python
from . import stats, utils, plots, reports
__all__ = ["stats", "plots", "reports", "utils", "extend_pandas"]
```

Users access functionality via:
- `quantstats.stats.sharpe(returns)`
- `quantstats.plots.snapshot(returns)`
- `quantstats.reports.html(returns, benchmark)`
- `quantstats.utils.download_returns("SPY")`

### 2. Automatic Notebook Configuration

Line 30 detects Jupyter environments and enables matplotlib inline:
```python
utils._in_notebook(matplotlib_inline=True)
```

This allows plots to display directly in notebooks without explicit `%matplotlib inline` magic.

### 3. Pandas Extension Mechanism

The `extend_pandas()` function (lines 33-158) injects QuantStats methods into pandas objects:

```python
from pandas.core.base import PandasObject as _po

_po.sharpe = stats.sharpe
_po.plot_snapshot = plots.snapshot
_po.metrics = reports.metrics
# ... 50+ more assignments
```

After calling `quantstats.extend_pandas()`, users can chain methods:
```python
returns.sharpe(rf=0.02, periods=252)
returns.plot_drawdown()
returns.metrics(mode='full')
```

**Note**: `extend_pandas()` is disabled by default (line 160 is commented out). Users must explicitly call it to enable this mode. This design prevents namespace pollution and potential conflicts with other libraries.

**Sources:** [quantstats/__init__.py:1-161](), [.claude/PROJECT.md:24]()

---

## Technical Foundation

### Dependencies

Core requirements (from `pyproject.toml`):

| Dependency | Version | Purpose |
|------------|---------|---------|
| **pandas** | ≥1.5.0 | DataFrame/Series data structures, time series operations |
| **numpy** | ≥1.24.0 | Numerical computations, array operations |
| **scipy** | ≥1.7.0 | Statistical functions, rolling calculations |
| **matplotlib** | ≥3.3.0 | Base plotting library |
| **seaborn** | ≥0.11.0 | Statistical visualizations, styling |
| **yfinance** | ≥0.2.28 | Market data downloads |
| **tabulate** | ≥0.8.0 | Console table formatting |

Optional dependencies:
- **plotly** ≥5.0: Interactive plots (future feature)

### Python Version Requirements

- **Minimum**: Python 3.10+ (as of v0.0.78 modernization)
- **Tested**: Python 3.10, 3.11, 3.12, 3.13
- **Previous**: Python 3.8-3.9 supported through v0.0.77

Python 3.10+ enables modern type hints (`X | Y` unions) and better error messages. The codebase uses these features throughout as of v0.0.78.

### Version Information

Version string stored in `quantstats/version.py`:
```python
version = "0.0.78"
```

Imported by `__init__.py` and exposed as `quantstats.__version__`.

**Sources:** [pyproject.toml](), [quantstats/version.py](), [.claude/2026-modernization-plan.md:9-53]()

---

## Architectural Design Patterns

### 1. Facade Pattern
- **`plots.py`**: Thin facade re-exporting `_plotting/wrappers.py` functions
- **Purpose**: Stable public API while allowing internal refactoring

### 2. Layered Architecture
- **Layer 1**: User-facing modules (stats, plots, reports, utils)
- **Layer 2**: Internal systems (_plotting, _montecarlo)
- **Layer 3**: Compatibility shims (_compat, _numpy_compat)

### 3. Dependency Injection
- Functions accept `returns` and `benchmark` parameters rather than fetching data internally
- Allows testing with synthetic data and supports multiple data sources

### 4. Caching Strategy
- **`_prepare_returns()`**: LRU cache prevents redundant normalization
- **Critical for**: Report generation where same data processed multiple times
- **Performance impact**: 10-100x speedup per CHANGELOG

### 5. Graceful Degradation
- Divide-by-zero returns NaN rather than raising exceptions
- Missing benchmark data handled gracefully in reports
- Plot generation errors don't crash entire report

### 6. Template Method Pattern
- **`reports.html()`**: Fixed algorithm with customizable steps
- Template file defines structure, metrics/plots customizable

**Sources:** [quantstats/plots.py](), [quantstats/utils.py](), [quantstats/reports.py]()

---

## System Boundaries

**QuantStats focuses on:**
- Portfolio-level analysis (returns, risk, performance)
- Single or multiple strategy comparison
- HTML/console report generation
- Benchmark-relative metrics

**QuantStats does NOT handle:**
- Trade execution or order management
- Position sizing or portfolio construction (beyond simple weighting)
- Real-time data streaming
- Multi-asset attribution analysis
- Factor analysis or style attribution
- Backtesting framework (use with zipline, backtrader, etc.)

For trade-level analysis, note that metrics like `win_rate()`, `consecutive_wins()`, and `payoff_ratio()` operate on return periods (daily, hourly, etc.) not individual trades. This is documented in issue #493 and clarified in v0.0.78 README.

**Sources:** [.claude/PROJECT.md:17](), [.claude/2026-modernization-plan.md:100]()

---

