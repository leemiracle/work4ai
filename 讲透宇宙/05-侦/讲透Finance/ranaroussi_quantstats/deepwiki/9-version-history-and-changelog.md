<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/quantstats · page 9 Version History and Changelog · fetched 2026-11-12 -->

# Version History and Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [quantstats/version.py](quantstats/version.py)

</details>



This page documents the complete version history of QuantStats, including breaking changes, feature additions, bug fixes, and migration guidance. The version history reflects the library's evolution from a basic portfolio analytics tool to a mature, performant system supporting modern pandas/numpy versions with comprehensive compatibility layers.

For information about the current architecture and how version compatibility is handled at runtime, see [Compatibility Layers](#7.3). For development and release processes, see [Release Process](#8.3).

---

## Version Information Management

QuantStats follows semantic versioning with a `MAJOR.MINOR.PATCH` format (currently 0.0.x series, indicating pre-1.0 development status). The version string is centrally defined and referenced throughout the build system.

```mermaid
graph TB
    VersionSource["version.py:1<br/>version = '0.0.78'"]
    
    subgraph "Build System"
        SetupPy["setup.py<br/>imports version"]
        InitPy["__init__.py<br/>exports __version__"]
        PyProject["pyproject.toml<br/>references version"]
    end
    
    subgraph "Version Checks"
        MinPython["Python 3.10+<br/>required"]
        MinPandas["pandas 2.0.0+<br/>required"]
        MinNumpy["numpy 1.24.0+<br/>required"]
    end
    
    subgraph "Compatibility System"
        CompatPy["_compat.py<br/>pandas version detection"]
        NumpyCompatPy["_numpy_compat.py<br/>numpy version detection"]
    end
    
    VersionSource --> SetupPy
    VersionSource --> InitPy
    VersionSource --> PyProject
    
    SetupPy --> MinPython
    SetupPy --> MinPandas
    SetupPy --> MinNumpy
    
    MinPandas --> CompatPy
    MinNumpy --> NumpyCompatPy
    
    CompatPy --> RuntimeAdaptation["Runtime API adaptation<br/>safe_resample, get_frequency_alias"]
    NumpyCompatPy --> RuntimeAdaptation
    
    style VersionSource fill:#f9f9f9
    style RuntimeAdaptation fill:#f9f9f9
```

**Sources:** [quantstats/version.py:1](), [CHANGELOG.md:1-522]()

---

## Major Release Timeline

The following table summarizes significant releases and their primary themes:

| Version | Release Theme | Key Changes | Breaking Changes |
|---------|---------------|-------------|------------------|
| **0.0.78** | 2026 Modernization | Type hints (Python 3.10+ syntax), simplified compatibility | Dropped Python <3.10, pandas <2.0, numpy <1.24 |
| **0.0.76-77** | DataFrame Stability | Fixed CVaR for DataFrames, benchmark EOY consistency, timezone handling | None |
| **0.0.71-75** | Error Resilience | Comprehensive divide-by-zero protection, FutureWarning fixes | None |
| **0.0.64** | Major Compatibility Overhaul | LRU caching (10-100x speedup), pandas 2.x compatibility, numpy compatibility | None (backward compatible) |
| **0.0.60** | Multi-Strategy Support | DataFrame inputs for unified reports, pandas 2.0 initial support | API extensions (backward compatible) |
| **0.0.51** | Probabilistic Metrics | Probabilistic Sharpe/Sortino ratios, correlation to benchmark | None |
| **0.0.38** | Smart Ratios | `smart_sharpe()`, `smart_sortino()` with autocorrelation penalty | None |
| **0.0.37** | Rolling Metrics | `rolling_sharpe()`, `rolling_sortino()`, `rolling_volatility()` | **BREAKING:** `trading_year_days` → `periods_per_year` |
| **0.0.10** | yfinance Migration | Switched from `fix_yahoo_finance` to `yfinance` | Changed download backend |

**Sources:** [CHANGELOG.md:4-522]()

---

## Breaking Changes and Migration Guide

### v0.0.78: Python 3.10+ and Modern Type Hints

**Breaking Changes:**
- Minimum Python version raised to 3.10+
- Minimum pandas version raised to 2.0.0+
- Minimum numpy version raised to 1.24.0+
- Removed compatibility shims for older versions

**Migration:**
```python
# Before: Python 3.8+ supported
import quantstats as qs

# After: Python 3.10+ required, update environment
# pip install --upgrade python>=3.10 pandas>=2.0.0 numpy>=1.24.0
```

**Impact:** Type hints now use modern union syntax (`X | Y` instead of `Union[X, Y]`). Added `Returns` type alias (`pd.Series | pd.DataFrame`) for cleaner function signatures. See [CHANGELOG.md:9-23]() for complete list of typed functions.

```mermaid
graph LR
    subgraph "Type System Changes"
        OldUnion["Union[Series, DataFrame]<br/>typing module"]
        NewUnion["Series | DataFrame<br/>native Python 3.10+"]
        TypeAlias["Returns = Series | DataFrame<br/>cleaner signatures"]
    end
    
    subgraph "Affected Functions"
        GHPR["ghpr()"]
        Outliers["outliers(), remove_outliers()"]
        BestWorst["best(), worst()"]
        Consecutive["consecutive_wins(), consecutive_losses()"]
        Exposure["exposure()"]
        WinMetrics["win_rate(), avg_return(), avg_win(), avg_loss()"]
        RollingVol["rolling_volatility(), implied_volatility()"]
        SmartRatios["smart_sharpe(), smart_sortino()"]
        RollingRatios["rolling_sharpe(), rolling_sortino()"]
        ProbRatios["probabilistic_sharpe_ratio(), probabilistic_sortino_ratio()"]
    end
    
    OldUnion --> NewUnion
    NewUnion --> TypeAlias
    
    TypeAlias --> GHPR
    TypeAlias --> Outliers
    TypeAlias --> BestWorst
    TypeAlias --> Consecutive
    TypeAlias --> Exposure
    TypeAlias --> WinMetrics
    TypeAlias --> RollingVol
    TypeAlias --> SmartRatios
    TypeAlias --> RollingRatios
    TypeAlias --> ProbRatios
    
    style TypeAlias fill:#f9f9f9
```

**Sources:** [CHANGELOG.md:4-23](), [quantstats/version.py:1]()

---

### v0.0.37: Parameter Rename (periods_per_year)

**Breaking Change:**
The `trading_year_days` parameter was renamed to `periods_per_year` across all functions for clearer semantics.

**Migration:**
```python
# Before v0.0.37
qs.reports.html(returns, benchmark, trading_year_days=252)
qs.stats.sharpe(returns, rf=0.0, trading_year_days=252)

# After v0.0.37
qs.reports.html(returns, benchmark, periods_per_year=252)
qs.stats.sharpe(returns, rf=0.0, periods_per_year=252)
```

**Rationale:** The parameter name `periods_per_year` better reflects that it represents any periodic frequency (daily=252, hourly=252*6.5, crypto=365*24) rather than just "trading days."

**Sources:** [CHANGELOG.md:339]()

---

### v0.0.10: yfinance Backend Migration

**Breaking Change:**
Switched from `fix_yahoo_finance` to `yfinance` for market data downloads.

**Migration:**
```python
# Update dependencies
# pip uninstall fix_yahoo_finance
# pip install yfinance

# Code changes: None required (API maintained)
qs.utils.download_returns('SPY')  # Still works
```

**Sources:** [CHANGELOG.md:471]()

---

## Critical Bug Fixes by Category

### DataFrame vs Series Handling (v0.0.71-0.0.77)

A series of releases addressed "truth value of Series is ambiguous" errors when using DataFrames (multi-strategy analysis) with reports:

```mermaid
graph TB
    subgraph "Problem Pattern"
        DFInput["DataFrame input<br/>(multi-strategy)"]
        SeriesCalc["Calculation returns Series<br/>(one value per strategy)"]
        ScalarCheck["Scalar comparison<br/>if result < 0, if result == 0"]
        Error["ValueError: truth value<br/>of Series is ambiguous"]
    end
    
    subgraph "Fixed Functions (v0.0.71-0.0.77)"
        V77["v0.0.77: conditional_value_at_risk()"]
        V74["v0.0.74: kelly_criterion(), recovery_factor()"]
        V73["v0.0.73: payoff_ratio()"]
        V72["v0.0.72: sortino(), outlier_win_ratio(),<br/>outlier_loss_ratio(), risk_return_ratio(),<br/>ulcer_performance_index(), serenity_index(),<br/>gain_to_pain_ratio()"]
        V71["v0.0.71: tail_ratio() + div-by-zero fixes"]
    end
    
    subgraph "Solution Pattern"
        TypeCheck["isinstance(result, pd.Series)"]
        BranchLogic["Series path vs scalar path"]
        ProperReturn["Return Series for DataFrame input<br/>Return scalar for Series input"]
    end
    
    DFInput --> SeriesCalc
    SeriesCalc --> ScalarCheck
    ScalarCheck --> Error
    
    Error --> V77
    Error --> V74
    Error --> V73
    Error --> V72
    Error --> V71
    
    V77 --> TypeCheck
    V74 --> TypeCheck
    V73 --> TypeCheck
    V72 --> TypeCheck
    V71 --> TypeCheck
    
    TypeCheck --> BranchLogic
    BranchLogic --> ProperReturn
    
    style Error fill:#f9f9f9
    style ProperReturn fill:#f9f9f9
```

**Example Fix Pattern:**
```python
# Before (v0.0.72 and earlier) - causes error with DataFrames
def payoff_ratio(returns):
    avg_loss = avg_loss(returns[returns < 0])  # Returns Series for DataFrame
    if avg_loss == 0:  # ERROR: "truth value of Series is ambiguous"
        return np.nan
    return avg_win(returns[returns > 0]) / abs(avg_loss)

# After (v0.0.73+) - handles both Series and DataFrame
def payoff_ratio(returns):
    avg_loss_val = avg_loss(returns[returns < 0])
    # Properly handle Series result
    if isinstance(avg_loss_val, pd.Series):
        result = avg_win(returns[returns > 0]) / abs(avg_loss_val)
        result[avg_loss_val == 0] = np.nan
        return result
    # Scalar path
    if avg_loss_val == 0:
        return np.nan
    return avg_win(returns[returns > 0]) / abs(avg_loss_val)
```

**Sources:** [CHANGELOG.md:27-31](), [CHANGELOG.md:68-77](), [CHANGELOG.md:81-86](), [CHANGELOG.md:90-99](), [CHANGELOG.md:103-124]()

---

### Divide-by-Zero Protection (v0.0.71)

Comprehensive protection against `RuntimeWarning: divide by zero` and `RuntimeWarning: invalid value encountered` added to 13+ functions:

| Function | Protected Condition | Return on Error |
|----------|---------------------|-----------------|
| `gain_to_pain_ratio` | `downside == 0` (no negative returns) | `np.nan` |
| `recovery_factor` | `max_dd == 0` (no drawdown) | `np.nan` |
| `sortino` | `downside_deviation == 0` | `np.nan` |
| `calmar` | `max_drawdown == 0` | `np.nan` |
| `ulcer_performance_index` | `ulcer_index == 0` | `np.nan` |
| `serenity_index` | `std == 0` or `denominator == 0` | `np.nan` |
| `payoff_ratio` | `avg_loss == 0` | `np.nan` |
| `outlier_win_ratio` | No positive returns | `np.nan` |
| `outlier_loss_ratio` | No negative returns | `np.nan` |
| `risk_return_ratio` | `std == 0` | `np.nan` |
| `kelly_criterion` | `win_loss_ratio == 0` or `NaN` | `np.nan` |
| `greeks` (beta) | `benchmark_variance == 0` | `np.nan` |
| `tail_ratio` | `lower_quantile == 0` or quantiles are `NaN` | `np.nan` |

**Sources:** [CHANGELOG.md:103-124]()

---

### Benchmark Consistency (v0.0.76)

**Problem:** Benchmark EOY (End-of-Year) returns changed when compared against strategies with different trading calendars.

**Root Cause:** When aligning benchmark to strategy dates for calculations, the resampled benchmark data was used for EOY aggregation, causing inconsistent yearly returns.

**Solution:** Preserve original benchmark data for aggregation while still aligning to strategy index for statistical calculations.

```python
# In reports.py - preserves original benchmark for EOY calculations
original_benchmark = benchmark.copy()  # Preserve original
benchmark_aligned = _prepare_benchmark(benchmark, returns.index)  # Aligned for stats

# Use original_benchmark for:
# - aggregate_returns(original_benchmark, 'A')  # EOY returns
# Use benchmark_aligned for:
# - stats.sharpe(returns, benchmark_aligned)    # Statistical comparisons
```

**Sources:** [CHANGELOG.md:40-45]()

---

### Timezone Handling (v0.0.76)

**Problem:** "Cannot compare dtypes datetime64[ns] and datetime64[ns, UTC]" errors when mixing timezone-aware and timezone-naive data.

**Solution:** All resampling operations now normalize timezones via `_compat.normalize_timezone()`:

```python
# In _compat.py
def normalize_timezone(series_or_index):
    """Convert timezone-aware datetime to naive (UTC-based)"""
    if hasattr(series_or_index, 'tz') and series_or_index.tz is not None:
        return series_or_index.tz_convert('UTC').tz_localize(None)
    return series_or_index
```

Applied in: `safe_resample()`, `_prepare_returns()`, `_prepare_benchmark()`.

**Sources:** [CHANGELOG.md:46-50]()

---

### CAGR Calculation (v0.0.70)

**Problem:** CAGR values drastically reduced due to using calendar days instead of trading periods.

**Incorrect:**
```python
years = (returns.index[-1] - returns.index[0]).days / 365.25  # Calendar days
```

**Correct:**
```python
years = len(returns) / periods_per_year  # Trading periods
```

**Impact:** For daily returns with `periods_per_year=252`, using calendar days would show ~365/252 = 1.45x fewer years, inflating CAGR by ~1.45x.

**Sources:** [CHANGELOG.md:129]()

---

## v0.0.64: Major Compatibility and Performance Release

Version 0.0.64 was a comprehensive modernization addressing 23+ community issues. This diagram shows the major subsystems affected:

```mermaid
graph TB
    subgraph "Compatibility Improvements"
        PandasCompat["pandas Compatibility Layer<br/>_compat.py"]
        FreqAliases["Frequency Alias Mapping<br/>M→ME, Q→QE, A→YE"]
        SafeResample["safe_resample()<br/>Handles UnsupportedFunctionCall"]
        YFProxy["safe_yfinance_download()<br/>Proxy config compatibility"]
        
        NumpyCompat["numpy Compatibility Layer<br/>_numpy_compat.py"]
        ProductFix["np.product → np.prod<br/>Deprecated function routing"]
    end
    
    subgraph "Performance Improvements"
        LRUCache["LRU Cache on _prepare_returns<br/>10-100x speedup"]
        VectorizedAutocorr["Vectorized autocorrelation<br/>numpy operations"]
        OptimizedRollingSortino["Optimized rolling_sortino<br/>Memory reduction"]
        OptimizedMultiShift["Optimized multi_shift<br/>Incremental concat"]
        CachedDropna["Intelligent dropna caching<br/>Eliminate redundant calls"]
        VectorizedReplace["Replaced iterrows<br/>Vectorized operations"]
    end
    
    subgraph "Reliability Improvements"
        InputValidation["Comprehensive input validation<br/>public functions"]
        CustomExceptions["Custom exception classes<br/>Specific error types"]
        SafeErrorHandling["Replaced broad exceptions<br/>Specific exception types"]
    end
    
    subgraph "Visualization Fixes"
        SeabornCompat["sns.set() → sns.set_theme()<br/>Modern seaborn"]
        LegendHandling["Fixed legend rendering"]
        MonthlyHeatmap["Fixed monthly_heatmap display"]
    end
    
    PandasCompat --> FreqAliases
    PandasCompat --> SafeResample
    PandasCompat --> YFProxy
    
    NumpyCompat --> ProductFix
    
    LRUCache --> Reports["reports.html()<br/>Repeated _prepare_returns calls"]
    VectorizedAutocorr --> SmartRatios["smart_sharpe(), smart_sortino()"]
    OptimizedRollingSortino --> RollingCalcs["rolling_sortino()"]
    
    InputValidation --> AllPublicFunctions["All public stats functions"]
    CustomExceptions --> ErrorMessages["Clear error messages"]
    
    SeabornCompat --> PlottingCore["_plotting/core.py"]
    
    style LRUCache fill:#f9f9f9
    style PandasCompat fill:#f9f9f9
    style InputValidation fill:#f9f9f9
```

**Performance Impact:**
- **10-100x faster** for large datasets (via LRU caching)
- **5-10x memory reduction** (optimized rolling calculations)
- **Zero compatibility warnings** (eliminated all FutureWarnings/DeprecationWarnings)

**Sources:** [CHANGELOG.md:160-205]()

---

## Minor Version History (Selected)

### v0.0.75: Frequency Alias Default Update
- Updated `make_index()` default from `"1M"` to `"1ME"` for pandas 2.2.0+ compatibility
- Backward compatible via `_compat.get_frequency_alias()`

**Sources:** [CHANGELOG.md:57-64]()

---

### v0.0.69: Calmar Ratio Customization
- Added `periods` parameter to `calmar()` for custom annualization
- Ensures consistency with other annualized metrics

**Sources:** [CHANGELOG.md:132-138]()

---

### v0.0.67: NumPy 2.0.0+ Support
- Added compatibility for NumPy 2.0.0+ release
- Updated `_numpy_compat.py` to handle new API changes

**Sources:** [CHANGELOG.md:145-148]()

---

### v0.0.62: Compounding Consistency
- `serenity_index` and `recovery_factor` changed to simple sum (from compounded)
- Reports pass `compounded` parameter to all supporting methods
- Fixed `monthly_heatmap` display bug

**Sources:** [CHANGELOG.md:210-215]()

---

### v0.0.60: Multi-Strategy Reports
Major feature addition allowing unified reports for multiple strategies:

```python
# Single strategy (Series)
qs.reports.html(strategy_returns, benchmark)

# Multi-strategy (DataFrame) - NEW in v0.0.60
strategies_df = pd.DataFrame({
    'Strategy A': returns_a,
    'Strategy B': returns_b,
    'Strategy C': returns_c
})
qs.reports.html(strategies_df, benchmark)  # Single unified report
```

Additional improvements:
- Request proxy support with yfinance
- Custom periods for CAGR
- Pandas 2.0 initial compatibility
- Timezone comparison fixes

**Sources:** [CHANGELOG.md:220-234]()

---

### v0.0.51: Probabilistic Metrics
Added statistical confidence to risk-adjusted ratios:

- `probabilistic_sharpe_ratio()`: Statistical confidence that Sharpe > threshold
- `probabilistic_sortino_ratio()`: Statistical confidence for Sortino
- Added correlation to benchmark in reports
- Max consecutive wins/losses tracking

**Sources:** [CHANGELOG.md:269-277]()

---

### v0.0.38: Smart Ratios with Autocorrelation
Introduced autocorrelation-adjusted ratios:

- `smart_sharpe()`: Sharpe ratio penalized for return autocorrelation
- `smart_sortino()`: Sortino ratio with autocorrelation adjustment
- Addresses serial correlation in returns that inflates traditional ratios

**Sources:** [CHANGELOG.md:330-333]()

---

### v0.0.37: Rolling Metrics Introduction
Added time-series analysis capabilities:

- `rolling_sharpe()`, `rolling_sortino()`, `rolling_volatility()`
- `distribution()` for return distribution analysis
- Omega ratio implementation
- **BREAKING:** Renamed `trading_year_days` to `periods_per_year`

**Sources:** [CHANGELOG.md:334-341]()

---

## Deprecation Timeline

| Deprecated | Replacement | Removed In | Reason |
|------------|-------------|------------|--------|
| `fix_yahoo_finance` | `yfinance` | v0.0.10 | Upstream package sunset |
| `pandas.DataFrame.append()` | `pd.concat()` | v0.0.64+ (via compat) | pandas 2.0 deprecation |
| `sns.set()` | `sns.set_theme()` | v0.0.64 | seaborn API modernization |
| `np.product` | `np.prod` | v0.0.64+ (via compat) | numpy 1.25+ deprecation |
| Frequency aliases `M`, `Q`, `A` | `ME`, `QE`, `YE` | v0.0.64+ (via compat) | pandas 2.2+ deprecation |
| `mode.use_inf_as_null` | Modern NaN handling | v0.0.64 | pandas option deprecation |
| Python 3.8-3.9 | Python 3.10+ | v0.0.78 | Type hints modernization |
| pandas <2.0 | pandas 2.0+ | v0.0.78 | Simplified compatibility |
| numpy <1.24 | numpy 1.24+ | v0.0.78 | Simplified compatibility |

**Sources:** [CHANGELOG.md:1-522]()

---

## Testing Across Versions

The CI/CD system validates compatibility using a matrix approach:

```mermaid
graph LR
    subgraph "CI Matrix (pre-v0.0.78)"
        PythonVersions["Python<br/>3.8, 3.9, 3.10, 3.11, 3.12, 3.13"]
        PandasVersions["pandas<br/>1.5.0, 2.0.0, 2.1.0, 2.2.0"]
        NumpyVersions["numpy<br/>1.21.0, 1.24.0, 1.25.0, 1.26.0"]
    end
    
    subgraph "Compatibility System"
        CompatLayer["_compat.py<br/>Runtime detection"]
        NumpyCompatLayer["_numpy_compat.py<br/>Runtime detection"]
    end
    
    subgraph "CI Matrix (v0.0.78+)"
        ModernPython["Python 3.10+"]
        ModernPandas["pandas 2.0+"]
        ModernNumpy["numpy 1.24+"]
    end
    
    PythonVersions --> CompatLayer
    PandasVersions --> CompatLayer
    NumpyVersions --> NumpyCompatLayer
    
    CompatLayer --> TestSuite["pytest Suite<br/>All combinations tested"]
    NumpyCompatLayer --> TestSuite
    
    ModernPython --> SimplifiedTests["Simplified Testing<br/>Fewer combinations"]
    ModernPandas --> SimplifiedTests
    ModernNumpy --> SimplifiedTests
    
    style CompatLayer fill:#f9f9f9
    style SimplifiedTests fill:#f9f9f9
```

**Testing workflow:**
- `.github/workflows/test-compatibility.yml`: Matrix testing across versions
- `.travis.yml`: Legacy CI configuration (being phased out)
- Compatibility layers ensure same test suite passes across all matrix combinations

**Sources:** [CHANGELOG.md:19-23]()

---

## Future Direction

Based on the changelog evolution, anticipated future directions include:

1. **Type Safety**: Complete mypy/pyright validation with strict mode (v0.0.78 added type hints)
2. **Performance**: Further vectorization opportunities in rolling calculations
3. **API Stability**: Move toward 1.0.0 release with stability guarantees
4. **Async Support**: Potential async variants for data fetching operations
5. **Extended Backends**: Beyond yfinance for broader data source support

**Note:** These are inferred from trends, not committed roadmap items.

---

## Summary of Key Milestones

```mermaid
timeline
    title QuantStats Version Milestones
    0.0.01-0.0.09 : Initial Development
                  : Basic metrics and plots
    0.0.10 : yfinance Migration
           : Switched from fix_yahoo_finance
    0.0.37 : Rolling Metrics
           : BREAKING: periods_per_year rename
    0.0.38 : Smart Ratios
           : Autocorrelation penalties
    0.0.51 : Probabilistic Metrics
           : Statistical confidence intervals
    0.0.60 : Multi-Strategy
           : DataFrame support for reports
    0.0.64 : MAJOR OVERHAUL
           : 10-100x performance
           : Comprehensive compatibility
    0.0.71-0.77 : Stability Phase
                : DataFrame bug fixes
                : Divide-by-zero protection
    0.0.78 : 2026 Modernization
           : Type hints
           : Python 3.10+ minimum
```

**Sources:** [CHANGELOG.md:1-522](), [quantstats/version.py:1]()