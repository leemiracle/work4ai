<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/quantstats · page 4 Data Preparation · fetched 2026-11-12 -->

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quantstats/_compat.py](quantstats/_compat.py)
- [quantstats/utils.py](quantstats/utils.py)

</details>



## Purpose and Scope

This document covers the data preparation layer in QuantStats, which is responsible for validating, transforming, and normalizing input data before it flows into statistical calculations and visualizations. The data preparation system is implemented primarily in the `utils.py` module (importance score 80.29) and works closely with the `_compat.py` compatibility layer to ensure consistent behavior across different versions of pandas and numpy.

The data preparation layer serves as the critical bridge between raw user inputs (prices, returns, ticker symbols) and the clean, validated data structures required by the statistical and plotting modules. This includes:

- **Input validation** to ensure data integrity
- **Format conversion** between prices and returns
- **Caching** for performance optimization (10-100x speedup)
- **Timezone normalization** to prevent comparison errors
- **Benchmark alignment** with strategy data
- **Data acquisition** from external sources (yfinance)

For detailed information about specific transformation functions, see [Data Transformation](#4.1). For validation and internal preparation functions, see [Data Validation and Preparation](#4.2). For portfolio construction utilities, see [Portfolio Construction](#4.3).

---

## Data Flow Architecture

The data preparation pipeline follows a consistent flow from raw inputs through validation, transformation, and normalization stages before being consumed by downstream modules.

### End-to-End Data Pipeline

```mermaid
graph TB
    subgraph "Input Sources"
        UserPrices["User Price Data<br/>(pd.Series/DataFrame)"]
        UserReturns["User Returns Data<br/>(pd.Series/DataFrame)"]
        Ticker["Ticker Symbol<br/>(str)"]
    end
    
    subgraph "Data Acquisition - utils.py"
        DownloadReturns["download_returns()<br/>line 661"]
        SafeYF["safe_yfinance_download()<br/>_compat.py:365"]
    end
    
    subgraph "Validation Layer - utils.py"
        ValidateInput["validate_input()<br/>line 65"]
        CheckType["Check pd.Series/DataFrame"]
        CheckEmpty["Check not empty"]
        CheckIndex["Check DatetimeIndex"]
    end
    
    subgraph "Core Preparation - utils.py"
        PrepareReturns["_prepare_returns()<br/>line 580<br/>LRU cached"]
        PrepareBench["_prepare_benchmark()<br/>line 699"]
        PreparePrices["_prepare_prices()<br/>line 539"]
    end
    
    subgraph "Caching System - utils.py"
        CacheKey["_generate_cache_key()<br/>line 111"]
        CacheStore["_PREPARE_RETURNS_CACHE<br/>line 106"]
        CacheCheck["Check cache<br/>line 599-603"]
        CacheClear["_clear_cache_if_full()<br/>line 146"]
    end
    
    subgraph "Normalization - utils.py & _compat.py"
        TZNorm["normalize_timezone()<br/>_compat.py:59"]
        InfReplace["Replace inf with NaN<br/>line 622"]
        FillNA["fillna(0)<br/>line 626"]
    end
    
    subgraph "Clean Output"
        CleanReturns["Validated Returns<br/>pd.Series/DataFrame"]
        CleanBench["Aligned Benchmark<br/>pd.Series"]
    end
    
    subgraph "Downstream Consumers"
        StatsModule["stats.py<br/>50+ metrics"]
        PlotsModule["plots.py<br/>visualizations"]
        ReportsModule["reports.py<br/>HTML tearsheets"]
    end
    
    Ticker --> DownloadReturns
    DownloadReturns --> SafeYF
    SafeYF --> ValidateInput
    
    UserPrices --> ValidateInput
    UserReturns --> ValidateInput
    
    ValidateInput --> CheckType
    CheckType --> CheckEmpty
    CheckEmpty --> CheckIndex
    
    CheckIndex --> PrepareReturns
    CheckIndex --> PrepareBench
    CheckIndex --> PreparePrices
    
    PrepareReturns --> CacheCheck
    CacheCheck -->|"cache miss"| CacheKey
    CacheKey --> CacheStore
    CacheCheck -->|"cache hit"| CleanReturns
    
    PrepareReturns --> TZNorm
    PrepareBench --> TZNorm
    PreparePrices --> TZNorm
    
    TZNorm --> InfReplace
    InfReplace --> FillNA
    FillNA --> CacheStore
    
    CacheStore --> CleanReturns
    PrepareBench --> CleanBench
    
    CacheClear -.->|"if full"| CacheStore
    
    CleanReturns --> StatsModule
    CleanReturns --> PlotsModule
    CleanReturns --> ReportsModule
    
    CleanBench --> StatsModule
    CleanBench --> PlotsModule
    CleanBench --> ReportsModule
```

**Sources:** [quantstats/utils.py:65-102](), [quantstats/utils.py:580-658](), [quantstats/utils.py:699-740](), [quantstats/_compat.py:59-86](), [quantstats/_compat.py:365-426]()

---

## Core Preparation Functions

The data preparation layer provides three primary functions that handle the conversion and normalization of input data. These functions are the workhorses of the preparation pipeline and are called by nearly all statistical and plotting functions.

### Function Hierarchy and Relationships

```mermaid
graph TB
    subgraph "Public API - utils.py"
        ToReturns["to_returns(prices, rf)<br/>line 281<br/>Convenience wrapper"]
        ToPrices["to_prices(returns, base)<br/>line 300<br/>Convert to price series"]
        ToLogReturns["to_log_returns(returns, rf, nperiods)<br/>line 344<br/>Log return calculation"]
        ToExcessReturns["to_excess_returns(returns, rf, nperiods)<br/>line 507<br/>Subtract risk-free rate"]
        Rebase["rebase(prices, base)<br/>line 398<br/>Normalize to base value"]
        AggregateReturns["aggregate_returns(returns, period, compounded)<br/>line 440<br/>Time period grouping"]
    end
    
    subgraph "Internal Preparation - utils.py"
        PrepareReturns["_prepare_returns(data, rf, nperiods)<br/>line 580<br/>CORE FUNCTION<br/>With LRU caching"]
        PreparePrices["_prepare_prices(data, base)<br/>line 539<br/>Price conversion"]
        PrepareBench["_prepare_benchmark(benchmark, period, rf, prepare_returns)<br/>line 699<br/>Benchmark alignment"]
    end
    
    subgraph "Caching Layer - utils.py"
        GenerateKey["_generate_cache_key(data, rf, nperiods)<br/>line 111<br/>Hash-based key generation"]
        CacheLookup["Cache lookup with threading.Lock<br/>line 599-603"]
        CacheStore["Store result in _PREPARE_RETURNS_CACHE<br/>line 641-656"]
        ClearCache["_clear_cache_if_full()<br/>line 146<br/>FIFO eviction"]
    end
    
    subgraph "Conversion Logic - utils.py"
        PctChange["pct_change(fill_method=None)<br/>line 616, 619"]
        FillNA["fillna(0)<br/>line 626"]
        ReplaceInf["replace([np.inf, -np.inf], NaN)<br/>line 622"]
        Compsum["stats.compsum(returns)<br/>line 320"]
    end
    
    subgraph "Compatibility - _compat.py"
        NormalizeTZ["normalize_timezone(data)<br/>line 59<br/>UTC → naive conversion"]
        SafeResample["safe_resample(data, freq, func_name)<br/>line 89<br/>Frequency aliases"]
    end
    
    subgraph "Output"
        CleanReturns["Clean Returns<br/>pd.Series/DataFrame<br/>- No NaN<br/>- No inf<br/>- Naive timezone<br/>- Validated index"]
    end
    
    ToReturns --> PrepareReturns
    ToLogReturns --> PrepareReturns
    ToExcessReturns --> PrepareReturns
    ToPrices --> Compsum
    
    PrepareReturns --> CacheLookup
    CacheLookup -->|"miss"| GenerateKey
    GenerateKey --> PctChange
    
    PctChange --> ReplaceInf
    ReplaceInf --> FillNA
    FillNA --> NormalizeTZ
    
    NormalizeTZ --> CacheStore
    CacheStore --> CleanReturns
    CacheLookup -->|"hit"| CleanReturns
    
    ClearCache -.->|"check size"| CacheStore
    
    PreparePrices --> ToPrices
    PrepareBench --> PrepareReturns
    PrepareBench --> ToPrices
    PrepareBench --> SafeResample
    
    AggregateReturns --> SafeResample
```

**Sources:** [quantstats/utils.py:281-297](), [quantstats/utils.py:300-320](), [quantstats/utils.py:344-369](), [quantstats/utils.py:507-536](), [quantstats/utils.py:580-658](), [quantstats/_compat.py:59-86]()

### `_prepare_returns()` - The Core Preparation Function

The `_prepare_returns()` function is the most critical component of the data preparation layer. It handles conversion between prices and returns, applies risk-free rate adjustments, and ensures data cleanliness. This function is called by virtually every statistical calculation in QuantStats.

**Key features:**
- **Automatic format detection**: Determines if input is prices (values > 1) or returns (values ≤ 1)
- **Bidirectional conversion**: Converts prices to returns using `pct_change(fill_method=None)` [quantstats/utils.py:616-619]()
- **LRU caching**: Caches prepared results for 10-100x speedup on repeated calls
- **Thread-safe**: Uses `threading.Lock` for cache access [quantstats/utils.py:108]()
- **Timezone normalization**: Converts UTC to naive datetimes to prevent comparison errors
- **Selective rf adjustment**: Skips excess return calculation for specific functions [quantstats/utils.py:629-645]()

**Sources:** [quantstats/utils.py:580-658](), [quantstats/utils.py:105-159]()

### `_prepare_benchmark()` - Benchmark Alignment

The `_prepare_benchmark()` function handles the special case of benchmark data, which must be aligned with the strategy's date range and frequency. This is critical for accurate benchmark-relative calculations (alpha, beta, information ratio).

**Key features:**
- **Ticker download**: If a string ticker is provided, downloads data via `download_returns()` [quantstats/utils.py:710-711]()
- **Frequency alignment**: Resamples benchmark to match strategy dates using `reindex()` [quantstats/utils.py:721-728]()
- **Date range filtering**: Ensures benchmark only includes dates present in strategy [quantstats/utils.py:729]()
- **Timezone normalization**: Applies same UTC → naive conversion as strategy data [quantstats/utils.py:733-734]()

**Sources:** [quantstats/utils.py:699-740]()

### `_prepare_prices()` - Price Series Preparation

The `_prepare_prices()` function converts returns to prices and normalizes price series for visualization and comparison purposes.

**Key features:**
- **Returns detection**: Checks if data contains negative values or values < 1 [quantstats/utils.py:560-566]()
- **Price calculation**: Uses `to_prices()` which applies `stats.compsum()` for compounded growth [quantstats/utils.py:320]()
- **DataFrame column processing**: Handles each column independently [quantstats/utils.py:557-562]()

**Sources:** [quantstats/utils.py:539-577]()

---

## LRU Caching System

The caching system in `_prepare_returns()` provides significant performance improvements, particularly when generating reports that call the same preparation function multiple times with identical data. The CHANGELOG notes 10-100x speedup improvements from this caching mechanism.

### Cache Architecture

```mermaid
graph TB
    subgraph "Cache Configuration - utils.py"
        CacheDict["_PREPARE_RETURNS_CACHE = {}<br/>line 106<br/>Global dictionary"]
        MaxSize["_CACHE_MAX_SIZE = 100<br/>line 107<br/>Entry limit"]
        CacheLock["_cache_lock = threading.Lock()<br/>line 108<br/>Thread safety"]
    end
    
    subgraph "Cache Key Generation - utils.py:111-143"
        InputData["Input: (data, rf, nperiods)"]
        HashCalc["pd.util.hash_pandas_object(data).sum()<br/>line 132-136"]
        KeyFormat["key = f'{data_hash}_{rf}_{nperiods}'<br/>line 139"]
        ErrorHandle["Return None on hash failure<br/>line 141-143"]
    end
    
    subgraph "Cache Operations - utils.py"
        Lookup["Cache lookup with lock<br/>line 599-603"]
        Hit["Return cached copy<br/>line 603"]
        Miss["Compute result"]
        Store["Store with lock<br/>line 641-656"]
        Evict["_clear_cache_if_full()<br/>line 146-158"]
    end
    
    subgraph "Eviction Strategy - utils.py:146-158"
        CheckSize["len(cache) >= MAX_SIZE?<br/>line 154"]
        FIFO["Remove oldest half<br/>line 156-158"]
        KeepRecent["Keep most recent 50 entries"]
    end
    
    InputData --> HashCalc
    HashCalc --> KeyFormat
    KeyFormat --> Lookup
    ErrorHandle -.->|"skip cache"| Miss
    
    Lookup -->|"hit"| Hit
    Lookup -->|"miss"| Miss
    
    Miss --> Store
    Store --> CheckSize
    CheckSize -->|"yes"| Evict
    CheckSize -->|"no"| CacheDict
    Evict --> FIFO
    FIFO --> CacheDict
    
    CacheLock -.->|"protects"| Lookup
    CacheLock -.->|"protects"| Store
    CacheLock -.->|"protects"| Evict
```

**Sources:** [quantstats/utils.py:105-159](), [quantstats/utils.py:599-603](), [quantstats/utils.py:641-656]()

### Cache Key Generation

The cache key is generated using pandas' `hash_pandas_object()` function, which creates a hash of the entire data structure combined with the function parameters:

| Component | Source | Purpose |
|-----------|--------|---------|
| `data_hash` | `pd.util.hash_pandas_object(data).sum()` | Unique identifier for data content |
| `rf` parameter | Risk-free rate value | Different rf values need different results |
| `nperiods` parameter | Periods per year | Affects deannualization |
| Combined key | `f"{data_hash}_{rf}_{nperiods}"` | Final cache lookup key |

The hash function handles both `pd.Series` and `pd.DataFrame` inputs [quantstats/utils.py:131-136](). If hashing fails (e.g., due to unhashable data types), the function returns `None` and skips caching [quantstats/utils.py:141-143]().

**Sources:** [quantstats/utils.py:111-143]()

### Cache Eviction Policy

When the cache reaches 100 entries, a simple FIFO (First-In-First-Out) eviction policy removes the oldest 50 entries, keeping the most recent half [quantstats/utils.py:154-158](). This strategy balances memory usage with cache hit rate optimization.

**Sources:** [quantstats/utils.py:146-158]()

---

## Input Validation Layer

The `validate_input()` function serves as the gatekeeper for all data entering QuantStats, ensuring data integrity before processing begins. This validation prevents cryptic pandas errors downstream.

### Validation Checklist

```mermaid
graph TB
    subgraph "validate_input() - utils.py:65-102"
        Input["Input Data"]
        CheckNone["Check data is not None<br/>line 81-82"]
        CheckType["Check isinstance(data, pd.Series/DataFrame)<br/>line 84-87"]
        CheckEmpty["Check len(data) > 0 (unless allow_empty)<br/>line 89-90"]
        CheckNaN["Check data.dropna() not empty<br/>line 92-93"]
        CheckIndex["Check DatetimeIndex or RangeIndex<br/>line 96-100"]
        ConvertIndex["Try pd.to_datetime(data.index)<br/>line 98"]
        Success["Return True"]
        RaiseError["Raise DataValidationError"]
    end
    
    Input --> CheckNone
    CheckNone -->|"is None"| RaiseError
    CheckNone -->|"not None"| CheckType
    CheckType -->|"wrong type"| RaiseError
    CheckType -->|"correct"| CheckEmpty
    CheckEmpty -->|"empty"| RaiseError
    CheckEmpty -->|"not empty"| CheckNaN
    CheckNaN -->|"all NaN"| RaiseError
    CheckNaN -->|"has data"| CheckIndex
    CheckIndex -->|"invalid"| ConvertIndex
    CheckIndex -->|"valid"| Success
    ConvertIndex -->|"success"| Success
    ConvertIndex -->|"fails"| RaiseError
```

**Sources:** [quantstats/utils.py:65-102]()

### Custom Exception Hierarchy

QuantStats defines a hierarchy of custom exceptions for clear error reporting:

```python
QuantStatsError (base)
├── DataValidationError    # Input validation failures
├── CalculationError       # Statistical calculation errors
├── PlottingError         # Visualization failures
└── BenchmarkError        # Benchmark data issues
```

These exceptions are defined in [quantstats/utils.py:35-62]() and used throughout the codebase for precise error categorization.

**Sources:** [quantstats/utils.py:35-62]()

---

## Timezone Normalization

Timezone handling is one of the most critical aspects of data preparation. Inconsistent timezone information causes "Cannot compare dtypes datetime64[ns] and datetime64[ns, UTC]" errors that plagued earlier versions of QuantStats.

### Normalization Strategy

The library follows a consistent strategy: **convert all timezone-aware data to UTC, then strip timezone information to create naive datetimes**. This ensures all data can be compared and aligned without timezone conflicts.

```mermaid
graph TB
    subgraph "Timezone Normalization Flow"
        Input["Input Data<br/>pd.Series/DataFrame"]
        CheckTZ["Check data.index.tz<br/>_compat.py:76-86"]
        IsAware["Timezone-aware?"]
        Convert["data.tz_convert('UTC')<br/>_compat.py:82"]
        Localize["data.tz_localize(None)<br/>_compat.py:82"]
        Naive["Already naive"]
        Output["Naive DateTime Index<br/>All timestamps timezone-free"]
    end
    
    subgraph "Normalization Points - utils.py"
        PrepReturns["_prepare_returns()<br/>line 649-650"]
        PrepBench["_prepare_benchmark()<br/>line 733-734"]
        PrepPrices["_prepare_prices()<br/>line 575-576"]
        Aggregate["aggregate_returns()<br/>line 460-461"]
        ExcessRet["to_excess_returns()<br/>line 535"]
        Download["download_returns()<br/>line 695"]
    end
    
    Input --> CheckTZ
    CheckTZ --> IsAware
    IsAware -->|"yes"| Convert
    IsAware -->|"no"| Naive
    Convert --> Localize
    Localize --> Output
    Naive --> Output
    
    PrepReturns --> CheckTZ
    PrepBench --> CheckTZ
    PrepPrices --> CheckTZ
    Aggregate --> CheckTZ
    ExcessRet --> CheckTZ
    Download --> CheckTZ
```

**Sources:** [quantstats/_compat.py:59-86](), [quantstats/utils.py:460-461](), [quantstats/utils.py:535](), [quantstats/utils.py:575-576](), [quantstats/utils.py:649-650](), [quantstats/utils.py:695](), [quantstats/utils.py:733-734]()

### Implementation in _compat.py

The `normalize_timezone()` function provides the standardized normalization logic:

```python
def normalize_timezone(data):
    # Check if timezone aware
    if data.index.tz is not None:
        # Convert to UTC, then strip timezone
        result = data.copy()
        result.index = result.index.tz_convert('UTC').tz_localize(None)
        return result
    # Already naive, return as-is
    return data
```

This function is called throughout the preparation pipeline at strategic points [quantstats/_compat.py:59-86]().

**Sources:** [quantstats/_compat.py:59-86]()

---

## Data Format Conversion

QuantStats provides several conversion functions that transform data between different formats (prices ↔ returns, simple ↔ log, gross ↔ excess).

### Conversion Function Matrix

| Function | Input | Output | Use Case |
|----------|-------|--------|----------|
| `to_returns()` | Prices | Simple returns | Convert price series to returns |
| `to_prices()` | Returns | Prices | Reconstruct price series for plotting |
| `to_log_returns()` | Returns | Log returns | For certain statistical calculations |
| `to_excess_returns()` | Returns + rf | Excess returns | Subtract risk-free rate |
| `rebase()` | Prices | Rebased prices | Normalize to common starting value |
| `aggregate_returns()` | Returns + period | Aggregated returns | Group by time period (M/Q/Y) |

**Sources:** [quantstats/utils.py:281-297](), [quantstats/utils.py:300-320](), [quantstats/utils.py:344-369](), [quantstats/utils.py:398-407](), [quantstats/utils.py:440-504](), [quantstats/utils.py:507-536]()

### Price-Return Detection Heuristic

The preparation functions use a simple heuristic to detect whether data represents prices or returns:

```python
# Prices: all non-negative and maximum > 1
if data.min() >= 0 and data.max() > 1:
    # Treat as prices, convert to returns
    data = data.pct_change(fill_method=None)

# Returns: minimum < 0 OR maximum < 1  
elif data.min() < 0 or data.max() < 1:
    # Already returns format
    pass
```

This logic appears in both `_prepare_returns()` [quantstats/utils.py:614-619]() and `_prepare_prices()` [quantstats/utils.py:560-566]().

**Sources:** [quantstats/utils.py:560-566](), [quantstats/utils.py:614-619]()

---

## Integration with Compatibility Layer

The data preparation system depends heavily on the `_compat.py` module to handle version differences in pandas and numpy. This integration ensures that QuantStats works consistently across pandas 1.5.0 through 2.2.0+.

### Key Compatibility Functions Used

```mermaid
graph TB
    subgraph "utils.py - Data Preparation"
        Download["download_returns()"]
        Aggregate["aggregate_returns()"]
        MakeIndex["make_index()"]
        MakePortfolio["make_portfolio()"]
        MultiShift["multi_shift()"]
    end
    
    subgraph "_compat.py - Compatibility Layer"
        SafeYF["safe_yfinance_download()<br/>line 365<br/>Proxy handling"]
        SafeResample["safe_resample()<br/>line 89<br/>Frequency aliases"]
        SafeConcat["safe_concat()<br/>line 170<br/>sort parameter"]
        GetFreqAlias["get_frequency_alias()<br/>line 33<br/>M→ME, Q→QE, A→YE"]
        NormTZ["normalize_timezone()<br/>line 59<br/>UTC → naive"]
    end
    
    subgraph "Version Handling - _compat.py"
        PandasVer["PANDAS_VERSION<br/>line 19"]
        FreqMap["FREQUENCY_ALIASES<br/>line 25-30"]
        Check22["Check >= 2.2.0"]
    end
    
    Download --> SafeYF
    Aggregate --> SafeResample
    Aggregate --> NormTZ
    MakeIndex --> SafeResample
    MakePortfolio --> SafeConcat
    MultiShift --> SafeConcat
    
    SafeYF --> PandasVer
    SafeResample --> GetFreqAlias
    GetFreqAlias --> FreqMap
    GetFreqAlias --> Check22
    SafeConcat --> PandasVer
```

**Sources:** [quantstats/_compat.py:19-30](), [quantstats/_compat.py:33-56](), [quantstats/_compat.py:59-86](), [quantstats/_compat.py:89-167](), [quantstats/_compat.py:170-204](), [quantstats/_compat.py:365-426]()

### Frequency Alias Translation

One of the most important compatibility features is frequency alias translation for pandas 2.2.0+, which deprecated 'M', 'Q', 'A' in favor of 'ME', 'QE', 'YE':

| Old Alias | New Alias (2.2.0+) | Description |
|-----------|-------------------|-------------|
| M | ME | Month End |
| Q | QE | Quarter End |
| A or Y | YE | Year End |
| D | D | Daily (unchanged) |
| W | W | Weekly (unchanged) |

The `get_frequency_alias()` function [quantstats/_compat.py:33-56]() automatically maps old aliases to new ones based on the installed pandas version, preventing FutureWarnings.

**Sources:** [quantstats/_compat.py:19-30](), [quantstats/_compat.py:33-56]()

---

## Data Acquisition

The data preparation layer includes utilities for downloading financial data from external sources, primarily through the yfinance integration.

### Download Pipeline

```mermaid
graph TB
    subgraph "User Input"
        Ticker["Ticker Symbol<br/>(str, e.g., 'SPY')"]
        Period["Period<br/>('max', '1y', '6mo', etc.)"]
        Proxy["Optional Proxy<br/>(str)"]
    end
    
    subgraph "download_returns() - utils.py:661-696"
        SetupParams["Setup yfinance params<br/>line 680-691"]
        ParsePeriod["Parse period type<br/>line 688-691"]
        CallYF["Call safe_yfinance_download()<br/>line 694"]
        ExtractClose["Extract 'Close' column<br/>line 694"]
        CalcReturns["pct_change(fill_method=None)<br/>line 694"]
        FillNA["fillna(0).tz_localize(None)<br/>line 695"]
    end
    
    subgraph "safe_yfinance_download() - _compat.py:365-426"
        CheckProxy["Check proxy parameter<br/>line 401"]
        NewMethod["yf.set_config(proxy)<br/>line 406<br/>For yfinance with set_config"]
        OldMethod["Pass proxy in kwargs<br/>line 412<br/>For older yfinance"]
        Suppress["Suppress FutureWarnings<br/>line 416-417"]
        CallDownload["yf.download(tickers, **kwargs)<br/>line 419"]
        HandleNone["Handle None result<br/>line 422-424"]
    end
    
    subgraph "Output"
        Returns["Daily Returns<br/>pd.Series<br/>- Naive timezone<br/>- NaN filled with 0"]
    end
    
    Ticker --> SetupParams
    Period --> ParsePeriod
    Proxy --> SetupParams
    
    SetupParams --> CallYF
    ParsePeriod --> CallYF
    
    CallYF --> CheckProxy
    CheckProxy --> NewMethod
    CheckProxy --> OldMethod
    NewMethod --> Suppress
    OldMethod --> Suppress
    Suppress --> CallDownload
    CallDownload --> HandleNone
    HandleNone --> ExtractClose
    
    ExtractClose --> CalcReturns
    CalcReturns --> FillNA
    FillNA --> Returns
```

**Sources:** [quantstats/utils.py:661-696](), [quantstats/_compat.py:365-426]()

### yfinance Proxy Compatibility

The `safe_yfinance_download()` function handles differences in how yfinance accepts proxy configuration across versions:

- **New yfinance versions** (with `set_config`): Use `yf.set_config(proxy=proxy)` [quantstats/_compat.py:406]()
- **Old yfinance versions** (without `set_config`): Pass `proxy` directly to `yf.download()` [quantstats/_compat.py:412]()

This dual-path approach ensures compatibility across yfinance versions while preventing "unexpected keyword argument" errors.

**Sources:** [quantstats/_compat.py:401-412]()

---

## Performance Considerations

The data preparation layer includes several performance optimizations:

### Cache Performance Impact

According to the CHANGELOG, the LRU caching in `_prepare_returns()` provides:
- **10-100x speedup** for report generation where the same data is processed multiple times
- **Thread-safe access** using `threading.Lock` prevents race conditions [quantstats/utils.py:108]()
- **FIFO eviction** keeps memory usage bounded while maintaining high hit rates [quantstats/utils.py:146-158]()

### Memory Optimization

The `multi_shift()` function was optimized to use dictionary comprehension and direct column assignment instead of creating intermediate copies [quantstats/utils.py:263-278]():

```python
# Memory-efficient approach
result = df.copy()
for i in range(1, shift):
    shifted = df.shift(i)
    shifted.columns = [f"{col}{i}" for col in shifted.columns]
    result = safe_concat([result, shifted], axis=1, sort=True)
```

**Sources:** [quantstats/utils.py:262-278]()

### Avoiding Repeated Computation

The preparation functions cache dropna operations to avoid repeated computation [quantstats/utils.py:559](), [quantstats/utils.py:613]():

```python
col_clean = data[col].dropna()  # Cache the result
if col_clean.min() >= 0 and col_clean.max() > 1:
    # Use col_clean for checks
```

**Sources:** [quantstats/utils.py:559](), [quantstats/utils.py:613]()

---

## Summary

The data preparation layer serves as the foundation of QuantStats, ensuring that all data entering the analytical and visualization modules is validated, normalized, and properly formatted. Key architectural decisions include:

1. **Unified preparation pipeline** through `_prepare_returns()`, `_prepare_benchmark()`, and `_prepare_prices()`
2. **LRU caching** for 10-100x performance improvements on repeated data processing
3. **Timezone normalization** to UTC → naive to prevent comparison errors
4. **Automatic format detection** between prices and returns using heuristics
5. **Compatibility layer integration** for cross-version support of pandas 1.5.0-2.2.0+
6. **Thread-safe caching** using `threading.Lock` for concurrent access

For detailed information about specific subsystems:
- Data transformation functions (to_returns, to_prices, etc.): see [Data Transformation](#4.1)
- Validation and internal preparation details: see [Data Validation and Preparation](#4.2)
- Portfolio construction utilities (make_index, make_portfolio): see [Portfolio Construction](#4.3)

**Sources:** [quantstats/utils.py:1-1000](), [quantstats/_compat.py:1-427]()

---

