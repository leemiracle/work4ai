<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/empyrical · page 3 Utility Functions · fetched 2026-11-12 -->

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [empyrical/utils.py](empyrical/utils.py)

</details>



The Empyrical library provides a set of utility functions that support the main statistical calculations documented in [Core Statistical Functions](#2). These utilities handle common operations such as processing missing values, performing calculations over rolling windows, filtering data based on market conditions, and manipulating time-related data.

## Overview of Utility Categories

```mermaid
flowchart TD
    subgraph "Empyrical Utilities"
        A["NaN Handling"]
        B["Rolling Windows"]
        C["Market Condition Filtering"]
        D["Time Utilities"]
        E["Array Manipulation"]
        F["Deprecated Data Access"]
    end

    A -->|"Supports"| G["Statistical Functions"]
    B -->|"Enables"| G
    C -->|"Refines"| G
    D -->|"Supports"| G
    E -->|"Enhances"| B
    F -.-x|"Legacy"| G

    classDef defaultStyle stroke:#333,stroke-width:1px
    class A,B,C,D,E,F,G defaultStyle
```

Sources: [empyrical/utils.py:42-75](), [empyrical/utils.py:78-189](), [empyrical/utils.py:121-170](), [empyrical/utils.py:225-253](), [empyrical/utils.py:498-575]()

## NaN Handling Functions

The library provides optimized functions for handling NaN (Not a Number) values in numerical computations. These functions are crucial for financial calculations which often contain missing data points.

```mermaid
flowchart LR
    subgraph "NaN Handling Functions"
        A["nanmean"] --> B["bottleneck.nanmean"]
        C["nanstd"] --> D["bottleneck.nanstd"]
        E["nansum"] --> F["bottleneck.nansum"]
        G["nanmax"] --> H["bottleneck.nanmax"]
        I["nanmin"] --> J["bottleneck.nanmin"]
        K["nanargmax"] --> L["bottleneck.nanargmax"]
        M["nanargmin"] --> N["bottleneck.nanargmin"]
    end

    O["Fallback to numpy equivalents"] -.- A
    O -.- C
    O -.- E
    O -.- G
    O -.- I
    O -.- K
    O -.- M

    classDef defaultStyle stroke:#333,stroke-width:1px
    class A,B,C,D,E,F,G,H,I,J,K,L,M,N,O defaultStyle
```

The library attempts to use the `bottleneck` package for faster NaN operations. If `bottleneck` is not available, it falls back to standard NumPy functions.

| Function | Purpose | Bottleneck Version | NumPy Fallback |
|----------|---------|-------------------|---------------|
| `nanmean` | Calculate mean ignoring NaN values | `bn.nanmean` | `np.nanmean` |
| `nanstd` | Calculate standard deviation ignoring NaN values | `bn.nanstd` | `np.nanstd` |
| `nansum` | Calculate sum ignoring NaN values | `bn.nansum` | `np.nansum` |
| `nanmax` | Find maximum value ignoring NaN values | `bn.nanmax` | `np.nanmax` |
| `nanmin` | Find minimum value ignoring NaN values | `bn.nanmin` | `np.nanmin` |
| `nanargmax` | Find index of maximum value ignoring NaN values | `bn.nanargmax` | `np.nanargmax` |
| `nanargmin` | Find index of minimum value ignoring NaN values | `bn.nanargmin` | `np.nanargmin` |

Sources: [empyrical/utils.py:42-75]()

## Rolling Window Operations

### The `roll` Function

The `roll` function calculates a given statistic across a rolling time period, supporting both NumPy arrays and pandas Series/DataFrames.

```mermaid
flowchart TD
    A["roll(returns, factor_returns, function=func, window=N, **kwargs)"] 
    A -->|"Input type check"| B{"Input type?"}
    B -->|"numpy.ndarray"| C["_roll_ndarray"]
    B -->|"pandas.Series/DataFrame"| D["_roll_pandas"]
    
    C -->|"For each window"| E["Apply function to window"]
    D -->|"For each window"| F["Apply function to window"]
    
    E --> G["Return numpy.ndarray"]
    F --> H["Return pandas.Series"]

    classDef defaultStyle stroke:#333,stroke-width:1px
    class A,B,C,D,E,F,G,H defaultStyle
```

**Key parameters:**
- `returns`: Daily returns of the strategy (non-cumulative)
- `factor_returns`: (Optional) Benchmark return to compare against
- `function`: The function to run for each rolling window
- `window`: Number of periods in each calculation window
- Additional keyword arguments passed to the function

Sources: [empyrical/utils.py:78-118](), [empyrical/utils.py:173-189]()

### The `rolling_window` Function

The `rolling_window` function provides lower-level array manipulation by restriding an array to create overlapping windows. It's particularly useful for vectorized operations on rolling data.

**Example transformation:**
```
Original array (5x5):
[[ 0,  1,  2,  3,  4],
 [ 5,  6,  7,  8,  9],
 [10, 11, 12, 13, 14],
 [15, 16, 17, 18, 19],
 [20, 21, 22, 23, 24]]

After rolling_window(array, 2):
[[[ 0,  1,  2,  3,  4],
  [ 5,  6,  7,  8,  9]],
 [[ 5,  6,  7,  8,  9],
  [10, 11, 12, 13, 14]],
 [[10, 11, 12, 13, 14],
  [15, 16, 17, 18, 19]],
 [[15, 16, 17, 18, 19],
  [20, 21, 22, 23, 24]]]
```

The function uses NumPy's `as_strided` to create views into the original array, which is memory-efficient but requires careful handling as modifications to the result can affect the original array.

Sources: [empyrical/utils.py:498-575]()

## Market Condition Filtering Functions

These functions enable analysis of performance during specific market conditions:

```mermaid
flowchart LR
    A["Returns Data"] --> B["up()"]
    A --> C["down()"]
    D["Factor Returns"] --> B
    D --> C
    
    B -->|"Filter positive factor periods"| E["up(returns, factor_returns, function=func, **kwargs)"]
    C -->|"Filter negative factor periods"| F["down(returns, factor_returns, function=func, **kwargs)"]
    
    E --> G["Apply function to filtered data"]
    F --> H["Apply function to filtered data"]

    classDef defaultStyle stroke:#333,stroke-width:1px
    class A,B,C,D,E,F,G,H defaultStyle
```

| Function | Purpose | Filter Condition |
|----------|---------|-----------------|
| `up` | Calculates a statistic only during positive factor return periods | `factor_returns > 0` |
| `down` | Calculates a statistic only during negative factor return periods | `factor_returns < 0` |

These functions are particularly useful for analyzing how a strategy performs in different market environments (e.g., up markets vs. down markets).

Sources: [empyrical/utils.py:121-170]()

## Date and Time Utilities

The library provides utilities for handling dates and times in financial calculations:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `get_utc_timestamp` | Converts or localizes timestamps to UTC | Uses pandas `tz_localize` or `tz_convert` |
| `_1_bday_ago` | Returns timestamp for one business day before current date | Uses pandas `BDay` offset |

These functions ensure consistent timezone handling and business day calculations for financial analysis.

Sources: [empyrical/utils.py:225-253]()

## Data Structure Connections

```mermaid
flowchart TD
    subgraph "Input Data Types"
        A["numpy.ndarray"]
        B["pandas.Series"]
        C["pandas.DataFrame"]
    end
    
    subgraph "Utility Functions"
        D["NaN Functions"]
        E["roll()"]
        F["up()/down()"]
        G["rolling_window()"]
        H["get_utc_timestamp()"]
    end
    
    A -->|"Used with"| D
    B -->|"Used with"| D
    C -->|"Used with"| D
    
    A -->|"Processed by"| E
    B -->|"Processed by"| E
    C -->|"Processed by"| E
    
    B -->|"Filtered by"| F
    C -->|"Filtered by"| F
    
    A -->|"Restrided by"| G
    
    B -->|"Timezone handled by"| H
    C -->|"Timezone handled by"| H
    
    E -->|"Internal implementation for arrays"| I["_roll_ndarray()"]
    E -->|"Internal implementation for pandas"| J["_roll_pandas()"]

    classDef defaultStyle stroke:#333,stroke-width:1px
    class A,B,C,D,E,F,G,H,I,J defaultStyle
```

Sources: [empyrical/utils.py:42-575]()

## Deprecated Data Fetching and Caching Functions

The library contains a set of deprecated functions for data fetching and caching. These functions were originally designed to access data from sources like Yahoo Finance, Google Finance, and FRED, but due to API changes in these services, they are now deprecated.

Notable deprecated functions include:
- `cache_dir`, `data_path`, `ensure_directory`: File system utilities for caching
- `get_fama_french`, `load_portfolio_risk_factors`: Fama-French factor data retrieval
- `get_treasury_yield`: Treasury yield data from FRED
- `get_symbol_returns_from_yahoo`, `default_returns_func`: Stock data retrieval

All these deprecated functions display a warning message indicating that data reading functionality has been deprecated and will be removed in a future version.

Sources: [empyrical/utils.py:192-495]()

## Integration with Core Statistics

The utility functions documented on this page are designed to support the main statistical functions in the Empyrical library. For the core statistical calculations that utilize these utilities, see [Core Statistical Functions](#2).

| Utility Function | Supports |
|------------------|----------|
| NaN handling functions | All statistical calculations involving missing data |
| `roll()` | All rolling window calculations (e.g., rolling Sharpe ratio) |
| `up()`/`down()` | Up/down market capture ratio calculations |
| `get_utc_timestamp()` | Time-series alignment and normalization |
| `rolling_window()` | Advanced vectorized statistical operations |

---

