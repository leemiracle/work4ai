# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [empyrical/__init__.py](empyrical/__init__.py)
- [setup.py](setup.py)

</details>



Empyrical is a Python library that provides common financial risk and performance metrics used in quantitative finance. Developed by Quantopian Inc., the library offers a comprehensive suite of functions for calculating investment returns, measuring risk, evaluating performance, and conducting factor analysis.

## Purpose and Scope

This document provides an overview of the empyrical library, including its architecture, core functionality, and integration patterns. Empyrical focuses specifically on statistical calculations for financial analysis, allowing users to evaluate investment strategies with standard industry metrics.

For detailed information about specific categories of functions, see:
- [Core Statistical Functions](#2)
- [Utility Functions](#3)
- [Performance Attribution](#4)

Sources: [setup.py:20-23](), [README.md:5-7]()

## Architecture Overview

Empyrical is organized into several core modules, each with distinct responsibilities:

```mermaid
graph TD
    subgraph "Main Package Structure"
        A["empyrical/__init__.py"] --> B["empyrical/stats.py"]
        A --> C["empyrical/utils.py"]
        A --> D["empyrical/perf_attrib.py"]
        A --> E["empyrical/periods.py"]
    end
    
    B --> |"exports"| F["Statistical Functions"]
    E --> |"exports"| G["Time Period Constants"]
    D --> |"exports"| H["Performance Attribution"]
    C --> |"provides"| I["Utility Functions"]
```

The library's architecture follows a modular design:

- **stats.py**: Core module containing the majority of financial metrics functions
- **periods.py**: Defines time period constants (DAILY, WEEKLY, MONTHLY, etc.)
- **perf_attrib.py**: Contains functions for performance attribution analysis
- **utils.py**: Provides utility functions (note: some data reading utilities are deprecated)

Sources: [empyrical/__init__.py:21-84](), [setup.py:87-88]()

## Core Functionality

Empyrical provides the following categories of financial metrics:

| Category | Description | Key Functions |
|----------|-------------|---------------|
| Return Calculations | Functions for calculating and transforming investment returns | `simple_returns`, `cum_returns`, `annual_return`, `cagr` |
| Risk Metrics | Measurements of investment risk | `annual_volatility`, `max_drawdown`, `downside_risk`, `value_at_risk` |
| Performance Ratios | Risk-adjusted performance metrics | `sharpe_ratio`, `sortino_ratio`, `calmar_ratio`, `omega_ratio` |
| Factor Analysis | Metrics for evaluating against benchmarks | `alpha`, `beta`, `alpha_beta` |
| Capture Ratios | Performance analysis in up/down markets | `capture`, `up_capture`, `down_capture`, `up_down_capture` |
| Rolling Metrics | Moving window calculations | `roll_max_drawdown`, `roll_sharpe_ratio`, `roll_beta` |
| Performance Attribution | Breaking down returns by factors | `perf_attrib`, `compute_exposures` |

Sources: [empyrical/__init__.py:21-70](), [empyrical/__init__.py:81-84](), [README.md:24-64]()

## Data Flow Architecture

The library processes financial data through a consistent flow pattern:

```mermaid
flowchart TD
    A["Input Data"] --> B["Price Series"]
    A --> C["Returns Series"]
    
    B --> |"simple_returns()"| C
    
    C --> D["Statistical Functions"]
    
    D --> E["Single-Period Metrics"]
    D --> F["Rolling Metrics"]
    
    subgraph "Performance Attribution Flow"
        G["Portfolio Returns"] --> J["Performance Attribution"]
        H["Factor Returns"] --> J
        I["Factor Loadings"] --> J
        J --> K["Performance Breakdown"]
    end
```

Key aspects of data flow:
- Accepts either price series or returns series as input
- Converts prices to returns when needed using `simple_returns`
- Processes returns through various statistical functions
- Returns metrics as NumPy arrays or pandas objects (matching input type)

Sources: [README.md:24-64]()

## Supported Data Types

Empyrical is designed to work with different numerical data structures:

```mermaid
graph TD
    subgraph "Input Data Types"
        A["NumPy Arrays"] --> C["Empyrical Functions"]
        B["pandas Series/DataFrames"] --> C
    end
    
    C --> D["Matching Output Types"]
    D --> E["NumPy Arrays"]
    D --> F["pandas Series/DataFrames"]
```

The library intelligently handles both NumPy arrays and pandas objects, returning results in the same format as the inputs. This makes the library flexible for integration with different data analysis workflows.

Sources: [README.md:52-64]()

## Dependencies

Empyrical relies on the following core Python libraries:

- **NumPy** (≥1.9.2): For numerical computations
- **pandas** (≥0.16.1): For data manipulation and time series functionality
- **SciPy** (≥0.15.1): For advanced statistical functions
- **Six**: For Python 2/3 compatibility
- **pandas-datareader** (≥0.2): For data retrieval (note: some functionality is deprecated)

Sources: [setup.py:59-64]()

## Basic Usage Examples

Empyrical can be used for both simple calculations and rolling window analysis:

**Simple Statistics:**
```python
import numpy as np
from empyrical import max_drawdown, alpha_beta

returns = np.array([.01, .02, .03, -.4, -.06, -.02])
benchmark_returns = np.array([.02, .02, .03, -.35, -.05, -.01])

# Calculate the max drawdown
max_drawdown(returns)

# Calculate alpha and beta
alpha, beta = alpha_beta(returns, benchmark_returns)
```

**Rolling Metrics:**
```python
import numpy as np
from empyrical import roll_max_drawdown

returns = np.array([.01, .02, .03, -.4, -.06, -.02])

# Calculate the rolling max drawdown
roll_max_drawdown(returns, window=3)
```

**With pandas:**
```python
import pandas as pd
from empyrical import roll_up_capture, capture

returns = pd.Series([.01, .02, .03, -.4, -.06, -.02])

# Calculate a capture ratio
capture(returns)

# Calculate capture for up markets on a rolling 60 day basis
roll_up_capture(returns, window=60)
```

Sources: [README.md:24-64]()

## Installation

Empyrical can be installed via pip:

```
pip install empyrical
```

For development installations, additional requirements can be installed using:

```
pip install empyrical[dev]
```

Sources: [README.md:17-20](), [setup.py:67-73]()

---

# Page: Core Statistical Functions

# Core Statistical Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [empyrical/__init__.py](empyrical/__init__.py)
- [empyrical/stats.py](empyrical/stats.py)

</details>



The empyrical library provides a comprehensive suite of financial risk and performance measurement functions used to evaluate investment strategies. This page provides an overview of the core statistical functions available in the library.

For details on utility functions that support these calculations, see [Utility Functions](#3). For information about performance attribution analysis, see [Performance Attribution](#4).

## Overview of Statistical Function Categories

The empyrical library organizes its statistical functions into several key categories:

```mermaid
flowchart TD
    A["Core Statistical Functions"]
    
    A --> B["Return Calculations"]
    A --> C["Risk Metrics"]
    A --> D["Performance Ratios"]
    A --> E["Alpha & Beta Analysis"]
    A --> F["Capture Ratios"]
    A --> G["Rolling Metrics"]
    
    B --> B1["simple_returns()"]
    B --> B2["cum_returns()"]
    B --> B3["annual_return()/cagr()"]
    B --> B4["aggregate_returns()"]
    
    C --> C1["annual_volatility()"]
    C --> C2["max_drawdown()"]
    C --> C3["downside_risk()"]
    C --> C4["value_at_risk()"]
    C --> C5["conditional_value_at_risk()"]
    
    D --> D1["sharpe_ratio()"]
    D --> D2["sortino_ratio()"]
    D --> D3["calmar_ratio()"]
    D --> D4["omega_ratio()"]
    
    E --> E1["alpha()"]
    E --> E2["beta()"]
    E --> E3["alpha_beta()"]
    
    F --> F1["capture()"]
    F --> F2["up_capture()"]
    F --> F3["down_capture()"]
    F --> F4["up_down_capture()"]
    
    G --> G1["roll_max_drawdown()"]
    G --> G2["roll_sharpe_ratio()"]
    G --> G3["roll_alpha_beta()"]
    G --> G4["roll_up_down_capture()"]
```

Sources: [empyrical/stats.py:16-2171](), [empyrical/__init__.py:21-70]()

## Data Processing Flow

Before diving into individual functions, it's important to understand the typical data flow when using the empyrical library:

```mermaid
flowchart TD
    A["Investment Data"]
    A --> B["Price Series"]
    A --> C["Return Series"]
    
    B --> D["simple_returns()"]
    D --> C
    
    C --> E["Statistical Functions"]
    
    E --> F["Risk Metrics"]
    E --> G["Performance Ratios"]
    E --> H["Market Analysis"]
    
    F --> F1["Volatility"]
    F --> F2["Drawdowns"]
    F --> F3["Downside Risk"]
    
    G --> G1["Sharpe Ratio"]
    G --> G2["Sortino Ratio"]
    G --> G3["Calmar Ratio"]
    
    H --> H1["Alpha"]
    H --> H2["Beta"]
    H --> H3["Capture Ratios"]
```

Sources: [empyrical/stats.py:193-216](), [empyrical/stats.py:219-277]()

## Return Calculations

The foundation of all financial analysis starts with calculating returns from price data or working with pre-calculated returns.

### Key Return Calculation Functions

| Function | Description | Input | Output |
|----------|------------|-------|--------|
| `simple_returns()` | Calculates percentage change in prices | Price series | Return series |
| `cum_returns()` | Calculates cumulative returns from simple returns | Return series | Cumulative return series |
| `cum_returns_final()` | Calculates total return over entire period | Return series | Single value |
| `annual_return()` | Calculates annualized return (CAGR) | Return series | Single value |
| `cagr()` | Alias for annual_return | Return series | Single value |
| `aggregate_returns()` | Combines returns into weekly, monthly, or yearly periods | Return series | Aggregated return series |

Sources: [empyrical/stats.py:193-349](), [empyrical/stats.py:408-481]()

### Return Calculation Dependencies

These functions build upon each other in a hierarchical manner:

```mermaid
flowchart TD
    A["Price Series"] --> B["simple_returns()"]
    B --> C["Return Series"]
    C --> D["cum_returns()"]
    C --> E["aggregate_returns()"]
    C --> F["annual_return()/cagr()"]
    D --> G["cum_returns_final()"]
    
    classDef default stroke-width:1px;
```

Sources: [empyrical/stats.py:193-216](), [empyrical/stats.py:219-313](), [empyrical/stats.py:316-349](), [empyrical/stats.py:408-481]()

## Risk Metrics

Risk metrics quantify various aspects of investment risk, from volatility to downside exposure.

### Key Risk Metric Functions

| Function | Description | 
|----------|------------|
| `annual_volatility()` | Annualized standard deviation of returns |
| `max_drawdown()` | Maximum peak-to-trough decline |
| `downside_risk()` | Standard deviation of negative returns |
| `value_at_risk()` | Cut-off value for worst percentile of returns |
| `conditional_value_at_risk()` | Expected return in worst percentile of returns |
| `gpd_risk_estimates()` | Uses extreme value theory for tail risk estimation |

Sources: [empyrical/stats.py:352-402](), [empyrical/stats.py:487-540](), [empyrical/stats.py:811-888](), [empyrical/stats.py:2095-2141](), [empyrical/stats.py:1675-1789]()

### Risk Metric Parameters

Most risk metrics accept similar parameters:

```
returns : pd.Series or np.ndarray
    Daily returns of the strategy, noncumulative.
period : str, optional
    Defines the periodicity of the returns data ('daily', 'weekly', 'monthly')
annualization : int, optional
    Custom annualization factor 
```

Sources: [empyrical/stats.py:487-540](), [empyrical/stats.py:352-402]()

## Performance Ratios

Performance ratios combine return and risk metrics to provide risk-adjusted performance measures.

### Key Performance Ratio Functions

| Function | Description | Formula |
|----------|------------|---------|
| `sharpe_ratio()` | Ratio of excess returns to volatility | Returns / Volatility |
| `sortino_ratio()` | Ratio of excess returns to downside risk | Returns / Downside risk |
| `calmar_ratio()` | Ratio of returns to maximum drawdown | Returns / Max drawdown |
| `omega_ratio()` | Ratio of returns above threshold to returns below threshold | Gains / Losses |

Sources: [empyrical/stats.py:652-721](), [empyrical/stats.py:727-805](), [empyrical/stats.py:548-596](), [empyrical/stats.py:599-649]()

### Performance Ratio Relationships

```mermaid
flowchart TD
    A["Return Series"] --> B["annual_return()"]
    A --> C["annual_volatility()"]
    A --> D["max_drawdown()"]
    A --> E["downside_risk()"]
    
    B --> F["sharpe_ratio()"]
    C --> F
    
    B --> G["sortino_ratio()"]
    E --> G
    
    B --> H["calmar_ratio()"]
    D --> H
    
    A --> I["omega_ratio()"]
```

Sources: [empyrical/stats.py:652-721](), [empyrical/stats.py:727-805](), [empyrical/stats.py:548-596]()

## Alpha and Beta Analysis

These functions analyze a strategy's performance relative to a benchmark or market.

### Key Alpha and Beta Functions

| Function | Description |
|----------|------------|
| `alpha()` | Annualized excess return beyond what would be predicted by beta |
| `beta()` | Measure of volatility/systemic risk relative to a benchmark |
| `alpha_beta()` | Calculates both alpha and beta together |
| `stability_of_timeseries()` | R-squared of linear fit to cumulative log returns |

Sources: [empyrical/stats.py:1154-1213](), [empyrical/stats.py:1314-1345](), [empyrical/stats.py:1004-1055](), [empyrical/stats.py:1471-1498]()

### Alpha and Beta Calculation Flow

```mermaid
flowchart TD
    A["Strategy Returns"] --> C["alpha_beta()"]
    B["Benchmark Returns"] --> C
    
    C --> D["alpha()"]
    C --> E["beta()"]
    
    subgraph "Internal Process"
        F["Align Series"] --> G["Calculate Beta"]
        G --> H["Calculate Alpha Using Beta"]
    end
```

Sources: [empyrical/stats.py:1004-1055](), [empyrical/stats.py:1086-1146]()

## Capture Ratios

Capture ratios analyze performance during specific market conditions (up or down markets).

### Key Capture Ratio Functions

| Function | Description |
|----------|------------|
| `capture()` | Overall capture ratio (strategy returns / benchmark returns) |
| `up_capture()` | Performance capture during positive benchmark periods |
| `down_capture()` | Performance capture during negative benchmark periods |
| `up_down_capture()` | Ratio of up capture to down capture |

Sources: [empyrical/stats.py:1531-1983]()

### Capture Ratio Implementation

The library implements these capture functions by filtering returns based on benchmark performance:

```mermaid
flowchart TD
    A["Strategy Returns"] --> B["capture()"]
    C["Benchmark Returns"] --> B
    B --> D["Overall Capture Ratio"]
    
    A --> E["Filter for Up Markets"]
    C --> E
    E --> F["up_capture()"]
    
    A --> G["Filter for Down Markets"]
    C --> G
    G --> H["down_capture()"]
    
    F --> I["up_down_capture()"]
    H --> I
```

Sources: [empyrical/stats.py:1887-1983](), [empyrical/utils.py]()

## Rolling Metrics

Rolling metrics apply statistical functions over sliding windows of data to observe how metrics evolve over time.

### Key Rolling Functions

| Base Function | Rolling Version | Description |
|---------------|-----------------|-------------|
| `max_drawdown()` | `roll_max_drawdown()` | Rolling window maximum drawdown |
| `sharpe_ratio()` | `roll_sharpe_ratio()` | Rolling window Sharpe ratio |
| `sortino_ratio()` | `roll_sortino_ratio()` | Rolling window Sortino ratio |
| `alpha_beta()` | `roll_alpha_beta()` | Rolling window alpha and beta |
| `up_capture()` | `roll_up_capture()` | Rolling window up capture |
| `down_capture()` | `roll_down_capture()` | Rolling window down capture |

Sources: [empyrical/stats.py:31-74](), [empyrical/stats.py:77-127](), [empyrical/stats.py:405](), [empyrical/stats.py:724](), [empyrical/stats.py:808](), [empyrical/stats.py:1058-1083](), [empyrical/stats.py:2020-2092]()

### Rolling Function Implementation

The library implements rolling functions using vectorized operations for efficiency:

```mermaid
flowchart TD
    A["Return Series"] --> B["rolling_window()"]
    B --> C["Apply Metric Function to Each Window"]
    C --> D["Rolling Metric Series"]
    
    subgraph "Rolling Function Factory"
        E["_create_unary_vectorized_roll_function()"] --> F["roll_function()"]
        G["_create_binary_vectorized_roll_function()"] --> H["roll_function()"]
    end
```

Sources: [empyrical/stats.py:31-74](), [empyrical/stats.py:77-127](), [empyrical/utils.py:roll]()

## Function Categorization

The library internally categorizes its functions into two main groups:

1. **Simple Statistics Functions** - Functions that operate on a single return series
2. **Factor Statistics Functions** - Functions that analyze returns compared to a benchmark/factor

```python
SIMPLE_STAT_FUNCS = [
    cum_returns_final, annual_return, annual_volatility, sharpe_ratio,
    calmar_ratio, stability_of_timeseries, max_drawdown, omega_ratio,
    sortino_ratio, stats.skew, stats.kurtosis, tail_ratio, cagr,
    value_at_risk, conditional_value_at_risk,
]

FACTOR_STAT_FUNCS = [
    excess_sharpe, alpha, beta, beta_fragility_heuristic,
    gpd_risk_estimates, capture, up_capture, down_capture
]
```

Sources: [empyrical/stats.py:2144-2171]()

This categorization helps understand which functions need benchmark/factor data and which can work with a standalone return series.

---

# Page: Return Calculations

# Return Calculations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [empyrical/periods.py](empyrical/periods.py)
- [empyrical/stats.py](empyrical/stats.py)

</details>



This document covers the core return calculation functions in the empyrical library. It explains how to convert price data into returns, calculate cumulative returns, aggregate returns across different time periods, and compute annualized return metrics.

For information about risk metrics derived from returns, see [Risk Metrics](#2.2).

## Overview

The empyrical library provides a suite of functions for calculating and manipulating investment returns, which serve as the foundation for more complex performance metrics. These functions handle both pandas objects (Series and DataFrames) and numpy arrays seamlessly.

```mermaid
flowchart TD
    subgraph "Return Calculation Flow"
        P["Price Series"] --> |"simple_returns()"| R["Simple Returns"]
        R --> |"cum_returns()"| CR["Cumulative Returns"]
        R --> |"aggregate_returns()"| AR["Aggregated Returns"]
        R --> |"annual_return()/cagr()"| CAGR["Annual Return/CAGR"]
        CR --> |"cum_returns_final()"| FV["Final Value"]
    end
```

Sources: [empyrical/stats.py:193-216](), [empyrical/stats.py:219-277](), [empyrical/stats.py:280-313](), [empyrical/stats.py:316-349](), [empyrical/stats.py:408-447]()

## Simple Returns

Simple returns represent the percentage change in value over a period and are the foundation for all other calculations in the library.

### Simple Returns Function

The `simple_returns` function converts a time series of prices into percentage returns:

```mermaid
flowchart LR
    subgraph "Input Formats"
        PDS["Pandas Series"]
        PDF["Pandas DataFrame"]
        NPA["NumPy Array"]
    end
    
    subgraph "simple_returns() Function"
        PDS --> |"pct_change()"| RS["Returns Series"]
        PDF --> |"pct_change()"| RD["Returns DataFrame"]
        NPA --> |"np.diff() & division"| RA["Returns Array"]
    end
```

Sources: [empyrical/stats.py:193-216]()

### Usage Example

For a price series with values [100, 110, 105], the simple returns would be [0.10, -0.045], representing a 10% gain followed by a 4.5% loss.

### Implementation Details

The function handles different input types:
- For pandas Series or DataFrame: Uses the built-in `pct_change()` method
- For numpy arrays: Calculates `(price_t - price_t-1) / price_t-1`

## Cumulative Returns

Cumulative returns measure the total return over a period, accounting for compounding effects.

### Cumulative Returns Functions

The library provides two main functions for calculating cumulative returns:

1. `cum_returns`: Computes the entire series of cumulative returns
2. `cum_returns_final`: Computes only the final cumulative return value

```mermaid
flowchart TD
    subgraph "Cumulative Return Calculation"
        R["Returns"] --> |"Add 1"| RA["Returns + 1"]
        RA --> |"cumprod()"| CP["Cumulative Product"]
        CP --> C1["Option 1: Subtract 1"] --> CR1["Cumulative Returns"]
        CP --> C2["Option 2: Multiply by starting_value"] --> CR2["Cumulative Returns"]
    end
```

Sources: [empyrical/stats.py:219-277](), [empyrical/stats.py:280-313]()

### Mathematical Formula

If r₁, r₂, ..., rₙ are simple returns, the cumulative return is calculated as:

- With starting_value = 0: ((1 + r₁) × (1 + r₂) × ... × (1 + rₙ)) - 1
- With starting_value ≠ 0: starting_value × ((1 + r₁) × (1 + r₂) × ... × (1 + rₙ))

### Implementation Details

The `cum_returns` function:
- Handles NaN values by replacing them with zeros
- Preserves the original data structure (Series or DataFrame)
- Allows specifying a starting value
- Provides optional output buffer for performance

The `cum_returns_final` function:
- Returns only the final value of cumulative returns
- Returns a scalar for 1D input or array for 2D input

## Aggregating Returns

The `aggregate_returns` function converts returns from one frequency to a lower frequency (e.g., daily to monthly).

```mermaid
flowchart LR
    subgraph "Return Aggregation"
        DR["Daily Returns"] --> AGG["aggregate_returns()"]
        AGG --> |"convert_to='weekly'"| WR["Weekly Returns"]
        AGG --> |"convert_to='monthly'"| MR["Monthly Returns"]
        AGG --> |"convert_to='quarterly'"| QR["Quarterly Returns"]
        AGG --> |"convert_to='yearly'"| YR["Yearly Returns"]
    end
```

Sources: [empyrical/stats.py:316-349](), [empyrical/periods.py:1-20]()

### Implementation Details

The function:
1. Groups returns by the specified period
2. Applies `cum_returns` to each group
3. Returns the final value of each group's cumulative returns

### Time Period Constants

The library defines constants for various time periods in `periods.py`:

| Constant  | Value        | Annualization Factor |
|-----------|--------------|----------------------|
| DAILY     | 'daily'      | 252                  |
| WEEKLY    | 'weekly'     | 52                   |
| MONTHLY   | 'monthly'    | 12                   |
| QUARTERLY | 'quarterly'  | 4                    |
| YEARLY    | 'yearly'     | 1                    |

Sources: [empyrical/periods.py:1-20]()

## Annual Returns and CAGR

The Compound Annual Growth Rate (CAGR) represents the annualized rate of return accounting for compounding effects.

### Annual Return Functions

Two equivalent functions for calculating annualized returns:
1. `annual_return`: Main function
2. `cagr`: Alias for `annual_return`

```mermaid
flowchart TD
    subgraph "Annual Return Calculation"
        R["Returns"] --> |"cum_returns_final()"| CR["Total Cumulative Return"]
        CR --> |"Power(1/num_years)"| AR["Annualized Return"]
        
        subgraph "Annualization Factor Determination"
            P["Period"] --> |"daily"| AF1["252"]
            P --> |"weekly"| AF2["52"]
            P --> |"monthly"| AF3["12"]
            P --> |"quarterly"| AF4["4"]
            P --> |"yearly"| AF5["1"]
            P --> |"or custom"| AFC["User-specified"]
        end
    end
```

Sources: [empyrical/stats.py:408-447](), [empyrical/stats.py:450-481](), [empyrical/stats.py:153-190]()

### Mathematical Formula

CAGR = (Final Value / Initial Value)^(1/Years) - 1

In the implementation:
- Initial Value is implicitly 1
- Final Value is computed using `cum_returns_final`
- Years is determined by `len(returns) / annualization_factor`

### Annualization Factor

The `annualization_factor` function determines the scaling factor to convert returns from their native frequency to an annual basis. Default factors are:

- Daily returns: 252 (approximating trading days per year)
- Weekly returns: 52
- Monthly returns: 12
- Quarterly returns: 4
- Yearly returns: 1

## Returns in the Overall System

Returns calculations serve as the foundation for multiple other metrics in the empyrical library.

```mermaid
flowchart TD
    subgraph "Return Calculations" 
        S["simple_returns()"] --> C["cum_returns()"]
        C --> CF["cum_returns_final()"]
        S --> A["aggregate_returns()"]
        S --> AR["annual_return()/cagr()"]
    end
    
    subgraph "Risk Metrics"
        C --> MD["max_drawdown()"]
        S --> AV["annual_volatility()"]
        S --> DR["downside_risk()"]
    end
    
    subgraph "Performance Ratios"
        AR --> SR["sharpe_ratio()"]
        MD --> CR["calmar_ratio()"]
        DR --> SOR["sortino_ratio()"]
    end
```

Sources: [empyrical/stats.py:193-216](), [empyrical/stats.py:219-277](), [empyrical/stats.py:280-313](), [empyrical/stats.py:316-349](), [empyrical/stats.py:408-447](), [empyrical/stats.py:487-540](), [empyrical/stats.py:648-721](), [empyrical/stats.py:726-805](), [empyrical/stats.py:811-888]()

## Key Considerations

When working with the return calculation functions:

1. **Input Data**: Functions accept pandas Series/DataFrames or numpy arrays
2. **NaN Handling**: The functions handle NaN values differently:
   - `simple_returns` preserves NaNs
   - `cum_returns` replaces NaNs with zeros
   - `cum_returns_final` uses numpy's nanprod to ignore NaNs
3. **Dimensionality**: Most functions work with both 1D and 2D data
4. **Output Type**: Functions try to preserve the input type (Series → Series, DataFrame → DataFrame)
5. **Performance Optimization**: Many functions accept an optional `out` parameter to reuse memory

---

# Page: Risk Metrics

# Risk Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [empyrical/stats.py](empyrical/stats.py)

</details>



## Purpose and Scope

This page documents the risk metrics available in the empyrical library. Risk metrics are quantitative measures used to assess investment risk, providing insights into potential losses and volatility associated with investment strategies. These metrics are essential for evaluating the risk-adjusted performance of portfolios and investment strategies.

For information about performance ratios that utilize these risk metrics, see [Performance Ratios](#2.3).

## Risk Metrics Overview

Empyrical provides a suite of functions for measuring different aspects of investment risk. These metrics help answer critical questions about the potential downside of investments:

```mermaid
flowchart TD
    subgraph "Risk Measurement Framework"
        A["Returns Data"] --> B["Risk Metrics"]
        B --> C1["Volatility Measures"]
        B --> C2["Drawdown Measures"]
        B --> C3["Tail Risk Measures"]
        
        C1 --> D1["annual_volatility()"]
        
        C2 --> D2["max_drawdown()"]
        
        C3 --> D3["downside_risk()"]
        C3 --> D4["value_at_risk()"]
        C3 --> D5["conditional_value_at_risk()"]
        C3 --> D6["tail_ratio()"]
        C3 --> D7["beta_fragility_heuristic()"]
        C3 --> D8["gpd_risk_estimates()"]
    end
```

Sources: [empyrical/stats.py:352-402](), [empyrical/stats.py:487-540](), [empyrical/stats.py:811-889](), [empyrical/stats.py:2095-2141]()

## Core Risk Metrics

### Maximum Drawdown

Maximum drawdown quantifies the largest percentage drop from a peak to a trough in the cumulative returns of an investment strategy.

```mermaid
flowchart LR
    A["Cumulative Returns"] --> B["Locate Peaks"]
    B --> C["Calculate Peak-to-Trough Drops"]
    C --> D["Find Maximum Drop"]
    D --> E["Return as Percentage"]
```

**Function Signature:**
```python
max_drawdown(returns, out=None)
```

**Parameters:**
- `returns`: Daily returns of the strategy, noncumulative
- `out`: Optional output buffer

**Returns:**
- Float value representing the maximum drawdown

**Implementation Notes:**
- Returns a value between 0 and -1 (e.g., -0.3 means a 30% maximum drawdown)
- The function handles NaN values appropriately
- There is also a rolling version: `roll_max_drawdown`

Sources: [empyrical/stats.py:352-402](), [empyrical/stats.py:405]()

### Annual Volatility

Annual volatility measures the standard deviation of returns, annualized to provide a yearly estimate of volatility.

```mermaid
flowchart LR
    A["Returns Data"] --> B["Calculate Standard Deviation"]
    B --> C["Apply Annualization Factor"]
    C --> D["Apply Scaling Relation"]
    D --> E["Return Annual Volatility"]
```

**Function Signature:**
```python
annual_volatility(returns, period=DAILY, alpha=2.0, annualization=None, out=None)
```

**Parameters:**
- `returns`: Daily returns of the strategy, noncumulative
- `period`: Periodicity of the returns data ('daily', 'weekly', 'monthly')
- `alpha`: Scaling relation (Levy stability exponent)
- `annualization`: Used to override default annualization factors
- `out`: Optional output buffer

**Returns:**
- Float value representing the annualized volatility

**Implementation Notes:**
- Higher values indicate greater volatility
- The annualization factor is 252 for daily returns, 52 for weekly, 12 for monthly
- There is also a rolling version: `roll_annual_volatility`

Sources: [empyrical/stats.py:487-540](), [empyrical/stats.py:543-545]()

### Downside Risk

Downside risk measures the standard deviation of returns below a minimum acceptable return (MAR), providing insight into the risk of not meeting investment goals.

```mermaid
flowchart TD
    A["Returns Data"] --> B["Identify Returns Below Required Return"]
    B --> C["Square Negative Deviations"]
    C --> D["Calculate Mean of Squared Deviations"]
    D --> E["Take Square Root"]
    E --> F["Apply Annualization Factor"]
    F --> G["Return Downside Risk"]
```

**Function Signature:**
```python
downside_risk(returns, required_return=0, period=DAILY, annualization=None, out=None)
```

**Parameters:**
- `returns`: Daily returns of the strategy, noncumulative
- `required_return`: Minimum acceptable return
- `period`: Periodicity of the returns data ('daily', 'weekly', 'monthly')
- `annualization`: Used to override default annualization factors
- `out`: Optional output buffer

**Returns:**
- Float or Series representing the annualized downside risk

**Implementation Notes:**
- Used in calculating the Sortino ratio
- Only considers returns below the required_return threshold
- There is also a rolling version: `roll_downside_risk`

Sources: [empyrical/stats.py:811-889](), [empyrical/stats.py:891]()

### Value at Risk (VaR)

Value at Risk estimates the maximum expected loss over a specified time period at a given confidence level.

**Function Signature:**
```python
value_at_risk(returns, cutoff=0.05)
```

**Parameters:**
- `returns`: Daily returns of the strategy, noncumulative
- `cutoff`: Decimal representing the percentage cutoff (default 0.05 or 5%)

**Returns:**
- Float value representing the VaR

**Implementation Notes:**
- For a cutoff of 0.05, VaR represents the worst 5% of returns
- Implemented using the percentile function
- A larger negative value indicates greater risk

Sources: [empyrical/stats.py:2095-2112]()

### Conditional Value at Risk (CVaR)

Conditional Value at Risk (also known as Expected Shortfall) measures the expected loss in the worst-case scenarios beyond the VaR threshold.

**Function Signature:**
```python
conditional_value_at_risk(returns, cutoff=0.05)
```

**Parameters:**
- `returns`: Daily returns of the strategy, noncumulative
- `cutoff`: Decimal representing the percentage cutoff (default 0.05 or 5%)

**Returns:**
- Float value representing the CVaR

**Implementation Notes:**
- CVaR is the mean of returns below the VaR threshold
- Generally provides a more complete picture of tail risk than VaR
- Often used in risk management for stress testing

Sources: [empyrical/stats.py:2115-2141]()

### Tail Ratio

Tail ratio provides a measure of the relative size of the right tail (gains) compared to the left tail (losses).

**Function Signature:**
```python
tail_ratio(returns)
```

**Parameters:**
- `returns`: Daily returns of the strategy, noncumulative

**Returns:**
- Float value representing the tail ratio

**Implementation Notes:**
- Calculated as the ratio of the absolute value of the 95th percentile to the absolute value of the 5th percentile
- A ratio of 1.0 means gains and losses are symmetric
- A ratio less than 1.0 means losses are larger than gains
- A ratio greater than 1.0 means gains are larger than losses

Sources: [empyrical/stats.py:1501-1528]()

## Advanced Risk Metrics

### Beta Fragility Heuristic

Beta fragility heuristic estimates the potential for losses that could follow volatility in beta, capturing the non-linear relationship between an asset's returns and market factors.

```mermaid
flowchart TD
    A["Returns & Factor Returns"] --> B["Sort Pairs by Factor Returns"]
    B --> C["Identify Start, Mid, End Points"]
    C --> D["Calculate Weights"]
    D --> E["Compute Fragility Heuristic"]
```

**Function Signature:**
```python
beta_fragility_heuristic(returns, factor_returns)
```

**Parameters:**
- `returns`: Daily returns of the strategy, noncumulative
- `factor_returns`: Daily returns of the factor (benchmark)

**Returns:**
- Float value representing the beta fragility

**Implementation Notes:**
- A negative return value indicates potential losses could follow volatility in beta
- The magnitude of the negative value indicates the size of the potential loss
- Based on the IMF Working Paper "A New Heuristic Measure of Fragility and Tail Risks"

Sources: [empyrical/stats.py:1565-1600](), [empyrical/stats.py:1602-1672]()

### GPD Risk Estimates

GPD Risk Estimates uses the Generalized Pareto Distribution to model extreme events and estimate Value at Risk and Expected Shortfall more accurately for tail events.

```mermaid
flowchart TD
    A["Returns Data"] --> B["Identify Losses"]
    B --> C["Set Threshold"]
    C --> D["Estimate GPD Parameters"]
    D --> E["Calculate VaR & ES Estimates"]
```

**Function Signature:**
```python
gpd_risk_estimates(returns, var_p=0.01)
```

**Parameters:**
- `returns`: Daily returns of the strategy, noncumulative
- `var_p`: The percentile to use for estimating VaR and ES (default 0.01 or 1%)

**Returns:**
- List containing [threshold, scale_param, shape_param, var_estimate, es_estimate]

**Implementation Notes:**
- More suitable for fat-tailed return distributions than traditional VaR
- Requires sufficient data for accurate parameter estimation
- Based on Extreme Value Theory (EVT)

Sources: [empyrical/stats.py:1675-1711](), [empyrical/stats.py:1714-1789]()

## Using Rolling Risk Metrics

Empyrical provides rolling window versions of most risk metrics, allowing for time-varying analysis.

```mermaid
flowchart TD
    subgraph "Rolling Risk Analysis"
        A["Returns Time Series"] --> B["Apply Rolling Window"]
        B --> C["Calculate Risk Metric in Each Window"]
        C --> D["Return Series of Risk Metrics"]
    end
```

The rolling versions follow the naming pattern `roll_[metric_name]` and typically add a `window` parameter:

- `roll_max_drawdown`
- `roll_annual_volatility`
- `roll_downside_risk`

**Example Usage:**
```python
# Calculate 30-day rolling volatility
rolling_vol = roll_annual_volatility(returns, window=30)

# Calculate 60-day rolling maximum drawdown
rolling_dd = roll_max_drawdown(returns, window=60)
```

Sources: [empyrical/stats.py:31-74](), [empyrical/stats.py:405](), [empyrical/stats.py:543-545](), [empyrical/stats.py:891]()

## Risk Metrics Relationships

The following diagram illustrates how various risk metrics relate to each other and how they are used in further calculations:

```mermaid
flowchart TD
    subgraph "Risk Metrics Relationships"
        A["Returns"] --> B1["annual_volatility"]
        A --> B2["max_drawdown"]
        A --> B3["downside_risk"]
        A --> B4["value_at_risk"]
        A --> B5["conditional_value_at_risk"]
        
        B1 --> C1["sharpe_ratio"]
        B3 --> C2["sortino_ratio"] 
        B2 --> C3["calmar_ratio"]
        
        B4 --> D1["Risk Management"]
        B5 --> D1
        
        A --> E1["tail_ratio"]
        A --> E2["beta_fragility_heuristic"]
        A --> E3["gpd_risk_estimates"]
        
        E2 --> D2["Stress Testing"]
        E3 --> D2
    end
```

Sources: [empyrical/stats.py:2144-2171]()

## Implementation Considerations

When using risk metrics, consider the following:

1. **Data Quality**: Most risk metrics are sensitive to outliers and data quality issues.

2. **Time Period**: The choice of time period can significantly affect the results. Longer periods may smooth out short-term fluctuations but might miss recent trends.

3. **Periodicity**: The library supports different periodicities (daily, weekly, monthly) through the `period` parameter.

4. **NaN Handling**: The functions are designed to handle NaN values appropriately.

5. **Return Types**: Functions can accept either pandas Series/DataFrame or numpy arrays as input.

6. **Performance**: For large datasets, consider using the `out` parameter to reuse memory buffers.

Sources: [empyrical/stats.py:16-129]()

---

# Page: Performance Ratios

# Performance Ratios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [empyrical/stats.py](empyrical/stats.py)

</details>



## Overview

Performance ratios are risk-adjusted metrics that help evaluate investment strategies by considering both return and risk characteristics. The empyrical library provides several common financial performance ratios used by portfolio managers and investment analysts to measure the quality of investment returns relative to risk taken.

This page documents the implementation of key performance ratio functions in the empyrical library, including Sharpe ratio, Sortino ratio, Calmar ratio, and Omega ratio. For information about factor analysis metrics like alpha and beta, see [Alpha and Beta](#2.4). For information about risk metrics used in these ratios, see [Risk Metrics](#2.2).

Sources: [empyrical/stats.py:652-942]()

## Key Performance Ratios

The empyrical library implements the following performance ratios:

| Ratio | Description | Risk Measure | Function |
|-------|-------------|--------------|----------|
| Sharpe Ratio | Measures excess return per unit of overall volatility | Standard Deviation | `sharpe_ratio` |
| Sortino Ratio | Measures excess return per unit of downside risk | Downside Deviation | `sortino_ratio` |
| Calmar Ratio | Measures excess return per unit of maximum drawdown | Maximum Drawdown | `calmar_ratio` |
| Omega Ratio | Measures probability-weighted ratio of gains versus losses | Required Return Threshold | `omega_ratio` |
| Excess Sharpe | Simplified Information Ratio using tracking error | Tracking Error | `excess_sharpe` |

Sources: [empyrical/stats.py:652-942]()

## Ratio Components and Relationships

```mermaid
flowchart TB
    subgraph "Return Metrics"
        A["annual_return"]
    end

    subgraph "Risk Metrics"
        B["annual_volatility"]
        C["max_drawdown"]
        D["downside_risk"]
    end

    subgraph "Performance Ratios"
        E["sharpe_ratio"]
        F["sortino_ratio"]
        G["calmar_ratio"]
        H["omega_ratio"]
        I["excess_sharpe"]
    end

    A --> E
    B --> E
    A --> F
    D --> F
    A --> G
    C --> G
    A --> I
```

Sources: [empyrical/stats.py:652-805]()

## Implementation Details

### Sharpe Ratio

The Sharpe ratio measures excess return per unit of risk, defined as:

Sharpe Ratio = (Portfolio Return - Risk-Free Rate) / Portfolio Volatility

```mermaid
flowchart LR
    A["returns"] --> C["returns_risk_adj"]
    B["risk_free"] --> C
    
    C --> D["mean of risk-adjusted returns"]
    C --> E["std of risk-adjusted returns"]
    
    D --> F["ratio"]
    E --> F
    
    F --> G["annualized Sharpe ratio"]
    H["annualization_factor"] --> G
```

The `sharpe_ratio` function is implemented in [empyrical/stats.py:652-721]() and calculates the Sharpe ratio for a given returns series:

#### Parameters:
- `returns`: Daily returns of the strategy (non-cumulative)
- `risk_free`: Constant daily risk-free return (default: 0)
- `period`: Periodicity of returns data for annualization (default: DAILY)
- `annualization`: Optional custom annualization factor

#### Implementation highlights:
- Adjusts returns by subtracting the risk-free rate
- Calculates the mean and standard deviation of adjusted returns
- Annualizes the ratio based on the specified period
- Returns NaN for insufficient data or zero standard deviation

Sources: [empyrical/stats.py:652-721]()

### Sortino Ratio

The Sortino ratio is similar to the Sharpe ratio but uses downside deviation instead of standard deviation, focusing only on harmful volatility:

Sortino Ratio = (Portfolio Return - Required Return) / Downside Deviation

```mermaid
flowchart LR
    A["returns"] --> C["adjusted_returns"]
    B["required_return"] --> C
    
    C --> D["annual_return"]
    C --> E["downside_risk"]
    
    D --> F["sortino_ratio"]
    E --> F
    
    G["annualization_factor"] --> D
    G --> E
```

The `sortino_ratio` function is implemented in [empyrical/stats.py:727-805]() and calculates the ratio of return to downside risk:

#### Parameters:
- `returns`: Daily returns of the strategy (non-cumulative)
- `required_return`: Minimum acceptable return (default: 0)
- `period`: Periodicity of returns data for annualization (default: DAILY)
- `annualization`: Optional custom annualization factor

#### Implementation highlights:
- Adjusts returns by subtracting the required return
- Calculates the annualized average return of adjusted returns
- Uses `downside_risk` function to calculate the denominator
- Returns NaN for insufficient data

Sources: [empyrical/stats.py:727-805]()

### Calmar Ratio

The Calmar ratio measures return relative to maximum drawdown risk:

Calmar Ratio = Annual Return / Maximum Drawdown

The `calmar_ratio` function is implemented in [empyrical/stats.py:548-596]() and calculates the ratio of return to maximum drawdown:

#### Parameters:
- `returns`: Daily returns of the strategy (non-cumulative)
- `period`: Periodicity of returns data for annualization (default: DAILY)
- `annualization`: Optional custom annualization factor

#### Implementation highlights:
- Calculates maximum drawdown using `max_drawdown` function
- Calculates annualized return using `annual_return` function
- Divides annual return by the absolute value of maximum drawdown
- Returns NaN if maximum drawdown is 0 (no drawdown) or if ratio is infinite

Sources: [empyrical/stats.py:548-596]()

### Omega Ratio

The Omega ratio represents the probability-weighted ratio of gains versus losses for a return distribution, with respect to a threshold:

Omega Ratio = Sum of Returns above Threshold / Absolute Sum of Returns below Threshold

The `omega_ratio` function is implemented in [empyrical/stats.py:599-649]() and calculates this probability-weighted ratio:

#### Parameters:
- `returns`: Daily returns of the strategy (non-cumulative)
- `risk_free`: Constant risk-free return (default: 0)
- `required_return`: Minimum acceptance return (default: 0)
- `annualization`: Factor to convert required_return to daily value (default: 252)

#### Implementation highlights:
- Adjusts the required return to the returns' periodicity
- Adjusts returns by subtracting risk-free rate and required threshold
- Calculates sum of positive adjusted returns for numerator
- Calculates negative sum of negative adjusted returns for denominator
- Returns NaN for insufficient data or zero denominator

Sources: [empyrical/stats.py:599-649]()

### Excess Sharpe

The Excess Sharpe is a simplified Information Ratio that uses tracking error as the denominator:

Excess Sharpe = Mean(Returns - Factor Returns) / StdDev(Returns - Factor Returns)

The `excess_sharpe` function is implemented in [empyrical/stats.py:894-942]():

#### Parameters:
- `returns`: Daily returns of the strategy (non-cumulative)
- `factor_returns`: Benchmark returns to compare against

#### Implementation highlights:
- Calculates active return (difference between strategy and benchmark)
- Calculates tracking error (standard deviation of active return)
- Returns the ratio of mean active return to tracking error
- Returns NaN for insufficient data

Sources: [empyrical/stats.py:894-942]()

## Rolling Performance Ratios

The library also provides rolling versions of performance ratios that calculate the metric over a moving window:

```mermaid
flowchart LR
    subgraph "Performance Ratios"
        A["sharpe_ratio"]
        B["sortino_ratio"]
    end
    
    subgraph "Rolling Functions"
        C["roll_sharpe_ratio"]
        D["roll_sortino_ratio"]
    end
    
    A --> C
    B --> D
    
    E["_create_unary_vectorized_roll_function"] --> C
    E --> D
```

Rolling performance ratios include:
- `roll_sharpe_ratio`: Calculates Sharpe ratio over a rolling window
- `roll_sortino_ratio`: Calculates Sortino ratio over a rolling window
- `roll_excess_sharpe`: Calculates Excess Sharpe over a rolling window

These rolling functions are created using the utility function `_create_unary_vectorized_roll_function` or `_create_binary_vectorized_roll_function` which generates a function that calculates the metric over a rolling window.

Sources: [empyrical/stats.py:724-808](), [empyrical/stats.py:31-127]()

## Usage Examples

Here are some typical usage patterns for the performance ratio functions:

### Basic Usage

```python
# Calculate Sharpe ratio with default parameters
sharpe = empyrical.sharpe_ratio(returns)

# Calculate Sortino ratio with a required return of 0.01
sortino = empyrical.sortino_ratio(returns, required_return=0.01)

# Calculate Calmar ratio with monthly data
calmar = empyrical.calmar_ratio(returns, period='monthly')

# Calculate Omega ratio with a minimum acceptable return of 5% annually
omega = empyrical.omega_ratio(returns, required_return=0.05)
```

### Rolling Performance Ratios

```python
# Calculate Sharpe ratio over a 60-day rolling window
rolling_sharpe = empyrical.roll_sharpe_ratio(returns, window=60)

# Calculate Sortino ratio over a 20-day rolling window
rolling_sortino = empyrical.roll_sortino_ratio(returns, window=20)
```

## Common Parameters

Most performance ratio functions share these common parameters:

1. `returns`: The returns series to evaluate (non-cumulative)
2. `period`: Periodicity of returns data for annualization purposes (daily, weekly, monthly)
3. `annualization`: Custom annualization factor (overrides period)
4. `risk_free` or `required_return`: Threshold return for the calculation

The annualization factors used in the library are:
- Daily: 252 (trading days per year)
- Weekly: 52
- Monthly: 12
- Quarterly: 4
- Yearly: 1

Sources: [empyrical/stats.py:652-805](), [empyrical/periods.py]()

---

# Page: Alpha and Beta

# Alpha and Beta

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [empyrical/stats.py](empyrical/stats.py)

</details>



This document provides a comprehensive overview of the alpha and beta calculation functions in the empyrical library. Alpha and beta are key metrics in factor analysis that help quantify investment performance relative to benchmarks. For related performance metrics like Sharpe ratio and other risk-adjusted metrics, see [Performance Ratios](#2.3).

## Introduction to Alpha and Beta

Alpha and beta are fundamental concepts in portfolio performance evaluation:

- **Alpha**: Represents the excess return of an investment relative to a benchmark. A positive alpha indicates the portfolio outperformed the benchmark on a risk-adjusted basis.
- **Beta**: Measures the sensitivity of a portfolio's returns to movements in the benchmark. A beta of 1 means the portfolio moves with the market, less than 1 indicates lower volatility than the market, and greater than 1 indicates higher volatility.

```mermaid
flowchart LR
    subgraph "Factor Analysis Concepts"
        A["Alpha"] --> |"Excess Return"| P["Portfolio Performance"]
        B["Beta"] --> |"Market Sensitivity"| P
    end
    
    subgraph "Risk-Adjusted Evaluation"
        C["CAPM Model"] --- A
        C --- B
        D["Benchmark Comparison"] --- A
        E["Risk Assessment"] --- B
    end
```

Sources: [empyrical/stats.py:1004-1055](), [empyrical/stats.py:1154-1213](), [empyrical/stats.py:1314-1346]()

## Core Alpha and Beta Functions

The empyrical library provides several functions for calculating alpha and beta metrics, with variations to handle different input formats and calculation needs.

### Alpha Calculation

```mermaid
flowchart TD
    returns["Portfolio Returns"] --> alpha
    factor_returns["Benchmark Returns"] --> alpha
    risk_free["Risk-Free Rate"] --> alpha
    
    subgraph "alpha function"
        alpha["alpha()"] --> aligned["_aligned_series()"]
        aligned --> alpha_aligned["alpha_aligned()"]
        
        subgraph "Internal Calculations"
            alpha_aligned --> adj_returns["_adjust_returns()"]
            alpha_aligned --> ann_factor["annualization_factor()"]
            alpha_aligned --> beta_calc["beta_aligned() if _beta=None"]
            
            adj_returns --> alpha_series["alpha_series = adj_returns - (_beta * adj_factor_returns)"]
            alpha_series --> mean["nanmean(alpha_series)"]
            mean --> annualize["annualize result with ann_factor"]
        end
    end
    
    alpha --> result["Annualized Alpha"]
```

Sources: [empyrical/stats.py:1154-1213](), [empyrical/stats.py:1219-1308]()

The primary function for calculating alpha is `alpha()`, which takes the following parameters:

- `returns`: Daily returns of the strategy (noncumulative)
- `factor_returns`: Daily returns of the benchmark (noncumulative)
- `risk_free`: Constant risk-free return rate (default: 0.0)
- `period`: Periodicity of returns data ('daily', 'weekly', 'monthly')
- `annualization`: Optional custom annualization factor

Alpha calculation adjusts returns by the risk-free rate, calculates beta (if not provided), and determines the excess returns above what would be predicted by beta exposure to the benchmark.

### Beta Calculation

```mermaid
flowchart TD
    returns["Portfolio Returns"] --> beta
    factor_returns["Benchmark Returns"] --> beta
    risk_free["Risk-Free Rate"] --> beta
    
    subgraph "beta function"
        beta["beta()"] --> aligned["_aligned_series()"]
        aligned --> beta_aligned["beta_aligned()"]
        
        subgraph "Internal Calculations"
            beta_aligned --> independent["independent = factor_returns with same nan pattern as returns"]
            independent --> ind_residual["ind_residual = independent - nanmean(independent)"]
            ind_residual --> covariances["covariances = nanmean(ind_residual * returns)"]
            ind_residual --> variances["independent_variances = nanmean(ind_residual^2)"]
            covariances --> divide["beta = covariances / independent_variances"]
            variances --> divide
        end
    end
    
    beta --> result["Beta"]
```

Sources: [empyrical/stats.py:1314-1346](), [empyrical/stats.py:1352-1466]()

The primary function for calculating beta is `beta()`, which takes the following parameters:

- `returns`: Daily returns of the strategy (noncumulative)
- `factor_returns`: Daily returns of the benchmark (noncumulative)
- `risk_free`: Constant risk-free return rate (default: 0.0)

Beta is calculated as the covariance between the portfolio returns and benchmark returns, divided by the variance of the benchmark returns. This represents the sensitivity of portfolio returns to movements in the benchmark.

### Combined Alpha-Beta Calculation

The `alpha_beta()` function calculates both metrics simultaneously for efficiency:

```mermaid
flowchart TD
    returns["Portfolio Returns"] --> alpha_beta
    factor_returns["Benchmark Returns"] --> alpha_beta
    risk_free["Risk-Free Rate"] --> alpha_beta
    
    subgraph "alpha_beta function"
        alpha_beta["alpha_beta()"] --> aligned["_aligned_series()"]
        aligned --> alpha_beta_aligned["alpha_beta_aligned()"]
        
        alpha_beta_aligned --> b["Calculate beta first: beta_aligned()"]
        alpha_beta_aligned --> a["Calculate alpha with known beta: alpha_aligned()"]
        
        b --> result["[alpha, beta]"]
        a --> result
    end
```

Sources: [empyrical/stats.py:1004-1055](), [empyrical/stats.py:1086-1146]()

## Aligned Functions

For each primary function, there's an "_aligned" version that assumes returns and factor_returns have already been properly aligned. These functions skip the alignment step and are more efficient when working with pre-aligned data:

- `alpha_aligned()`
- `beta_aligned()`
- `alpha_beta_aligned()`

These functions are useful in performance-critical contexts or when the data has already been aligned in a prior step.

## Rolling Window Analysis

The library provides rolling window versions of the alpha and beta calculations:

| Function | Description | Parameters |
|----------|-------------|------------|
| `roll_alpha_beta()` | Computes alpha and beta over a rolling window | `returns`, `factor_returns`, `window` |
| `roll_alpha()` | Computes alpha over a rolling window | `returns`, `factor_returns`, `window` |
| `roll_beta()` | Computes beta over a rolling window | `returns`, `factor_returns`, `window` |

Example usage of rolling window functions:

```python
# Calculate 30-day rolling alpha and beta
rolling_alpha_beta = roll_alpha_beta(returns, benchmark_returns, window=30)
```

Rolling calculations are useful for observing how alpha and beta metrics evolve over time and identifying regime changes in performance.

Sources: [empyrical/stats.py:1058-1083](), [empyrical/stats.py:1149-1151](), [empyrical/stats.py:1216](), [empyrical/stats.py:1349]()

## Up/Down Market Analysis

The library includes functions for analyzing alpha and beta specifically during up or down market periods:

```mermaid
flowchart LR
    returns["Portfolio Returns"] --> up_alpha_beta
    factor_returns["Benchmark Returns"] --> up_alpha_beta
    returns --> down_alpha_beta
    factor_returns --> down_alpha_beta
    
    subgraph "Market Condition Analysis"
        up_alpha_beta["up_alpha_beta()"] --> up["up() utility"]
        up --> alpha_beta_aligned["alpha_beta_aligned()"]
        
        down_alpha_beta["down_alpha_beta()"] --> down["down() utility"]
        down --> alpha_beta_aligned
    end
    
    up_alpha_beta --> up_result["Alpha/Beta during up markets"]
    down_alpha_beta --> down_result["Alpha/Beta during down markets"]
```

Sources: [empyrical/stats.py:1986-2001](), [empyrical/stats.py:2004-2017]()

These functions help analyze how a portfolio behaves differently in rising versus falling markets, potentially revealing defensive or aggressive characteristics:

- `up_alpha_beta()`: Calculates alpha and beta only for periods when the benchmark returns are positive
- `down_alpha_beta()`: Calculates alpha and beta only for periods when the benchmark returns are negative

## Beta Fragility

The library provides a specialized metric for analyzing potential risks related to changes in beta:

```mermaid
flowchart TD
    returns["Portfolio Returns"] --> beta_fragility
    factor_returns["Benchmark Returns"] --> beta_fragility
    
    subgraph "Beta Fragility Analysis"
        beta_fragility["beta_fragility_heuristic()"] --> aligned["_aligned_series()"]
        aligned --> beta_fragility_aligned["beta_fragility_heuristic_aligned()"]
        
        beta_fragility_aligned --> sort["Sort pairs by factor returns"]
        sort --> points["Extract start, mid, end points"]
        points --> weights["Calculate convex combination weights"]
        weights --> heuristic["heuristic = (start_weight * start_returns) + (end_weight * end_returns) - mid_returns"]
    end
    
    beta_fragility --> result["Fragility heuristic value"]
```

Sources: [empyrical/stats.py:1565-1599](), [empyrical/stats.py:1602-1671]()

The `beta_fragility_heuristic()` function:
- Estimates potential losses that could follow volatility in beta
- Returns a negative value to indicate potential losses (more negative = larger potential loss)
- Is based on a convex combination of returns at different points in the distribution of factor returns

## Implementation Details

The functions in the empyrical library handle a variety of input formats (pandas Series, DataFrames, numpy arrays) and address edge cases such as:

1. Handling missing data (NaNs) appropriately
2. Proper alignment of time series data
3. Vectorized operations for performance
4. Output buffer options for memory efficiency

### Function Relationships

```mermaid
flowchart TD
    subgraph "Core Functions"
        alpha["alpha()"]
        beta["beta()"]
        alpha_beta["alpha_beta()"]
    end
    
    subgraph "Aligned Variants"
        alpha_aligned["alpha_aligned()"]
        beta_aligned["beta_aligned()"]
        alpha_beta_aligned["alpha_beta_aligned()"]
    end
    
    subgraph "Rolling Variants"
        roll_alpha["roll_alpha()"]
        roll_beta["roll_beta()"]
        roll_alpha_beta["roll_alpha_beta()"]
    end
    
    subgraph "Market Condition Variants"
        up_alpha_beta["up_alpha_beta()"]
        down_alpha_beta["down_alpha_beta()"]
    end
    
    subgraph "Specialized Metrics"
        beta_fragility["beta_fragility_heuristic()"]
    end
    
    alpha --> alpha_aligned
    beta --> beta_aligned
    alpha_beta --> alpha_beta_aligned
    
    alpha --> roll_alpha
    beta --> roll_beta
    alpha_beta --> roll_alpha_beta
    
    alpha_beta_aligned --> up_alpha_beta
    alpha_beta_aligned --> down_alpha_beta
    
    beta --> beta_fragility
```

Sources: [empyrical/stats.py:1004-1671]()

## Usage Patterns

When working with alpha and beta calculations, consider the following usage patterns:

1. For basic factor analysis:
   ```python
   # Calculate alpha and beta together
   alpha_value, beta_value = alpha_beta(returns, benchmark_returns)
   
   # Or calculate them individually
   alpha_value = alpha(returns, benchmark_returns)
   beta_value = beta(returns, benchmark_returns)
   ```

2. For time-varying analysis:
   ```python
   # Calculate rolling 60-day alpha and beta
   rolling_metrics = roll_alpha_beta(returns, benchmark_returns, window=60)
   ```

3. For conditional market analysis:
   ```python
   # Analyze behavior in up and down markets
   up_alpha, up_beta = up_alpha_beta(returns, benchmark_returns)
   down_alpha, down_beta = down_alpha_beta(returns, benchmark_returns)
   ```

The alpha and beta functions are foundational to performance attribution analysis and are key components in evaluating investment strategies against benchmarks.

---

# Page: Capture Ratios

# Capture Ratios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [empyrical/stats.py](empyrical/stats.py)

</details>



## Overview

Capture ratios measure how well an investment strategy captures benchmark returns during different market conditions. They are essential metrics for evaluating investment performance and understanding how strategies behave in various market environments. This page documents the capture ratio calculations available in the Empyrical library.

For related performance metrics, see [Performance Ratios](#2.3) and [Alpha and Beta](#2.4).

Sources: [empyrical/stats.py:1531-1562](), [empyrical/stats.py:1887-1983]()

## Capture Ratio Types

The Empyrical library provides four main types of capture ratios:

| Ratio Type | Description | Function | 
|------------|-------------|----------|
| Capture Ratio | Measures how much of the benchmark's returns the strategy captures overall | `capture()` |
| Up Capture Ratio | Measures how much of the benchmark's returns the strategy captures during up markets | `up_capture()` |
| Down Capture Ratio | Measures how much of the benchmark's returns the strategy captures during down markets | `down_capture()` |
| Up/Down Capture Ratio | Ratio of Up Capture to Down Capture | `up_down_capture()` |

Each of these metrics has a corresponding rolling version that calculates the measure over a moving window of time.

Sources: [empyrical/stats.py:1531-1562](), [empyrical/stats.py:1887-1983](), [empyrical/stats.py:2020-2092]()

## Calculation Method

### Capture Ratio Calculation Workflow

```mermaid
flowchart TD
    subgraph "Inputs"
        A["Strategy Returns"]
        B["Benchmark Returns"]
    end

    subgraph "Calculation Process"
        C["Annual Return Calculation"]
        D["Ratio Computation"]
        E["Market Condition Filtering"]
    end

    subgraph "Outputs"
        F["Capture Ratio"]
        G["Up Capture Ratio"]
        H["Down Capture Ratio"]
        I["Up/Down Capture Ratio"]
    end

    A --> C
    B --> C
    C --> D
    D --> F
    
    A --> E
    B --> E
    E -- "Positive Benchmark Returns" --> G
    E -- "Negative Benchmark Returns" --> H
    G --> I
    H --> I
```

Sources: [empyrical/stats.py:1531-1562](), [empyrical/stats.py:1887-1983]()

### Function Implementation

The overall capture ratio is calculated as:

```mermaid
flowchart LR
    subgraph "capture(returns, factor_returns, period)"
        A["annual_return(returns, period)"]
        B["annual_return(factor_returns, period)"]
        C["Divide: A / B"]
    end
    
    A --> C
    B --> C
    C --> D["Capture Ratio"]
```

Sources: [empyrical/stats.py:1531-1562]()

Up and down capture ratios use utility functions to filter returns based on market conditions before calculating the capture ratio:

```mermaid
flowchart TD
    subgraph "up_capture / down_capture"
        A["Filter Returns by Market Condition"]
        B["Calculate Capture on Filtered Returns"]
    end
    
    A -- "up: When benchmark > 0<br>down: When benchmark < 0" --> B
    B --> C["Up/Down Capture Ratio"]
```

Sources: [empyrical/stats.py:1887-1952]()

## Core Functions

### Basic Capture Ratio

The `capture` function calculates how much of the benchmark's returns the strategy captures:

```python
capture(returns, factor_returns, period=DAILY)
```

Parameters:
- `returns`: Returns of the strategy (noncumulative)
- `factor_returns`: Returns of the benchmark (noncumulative)
- `period`: Defines the periodicity of returns ('daily', 'weekly', 'monthly')

Returns:
- A float representing the capture ratio

Sources: [empyrical/stats.py:1531-1562]()

### Up and Down Capture Ratios

These functions calculate capture ratios for specific market conditions:

```python
up_capture(returns, factor_returns, **kwargs)
down_capture(returns, factor_returns, **kwargs)
```

Parameters:
- Same as `capture`, with additional keyword arguments passed through

Sources: [empyrical/stats.py:1887-1952]()

### Up/Down Capture Ratio

This function calculates the ratio of up capture to down capture:

```python
up_down_capture(returns, factor_returns, **kwargs)
```

This metric indicates whether a strategy performs better in up markets relative to down markets.

Sources: [empyrical/stats.py:1955-1983]()

## Rolling Capture Ratios

The rolling versions of capture ratios calculate the metric over a moving window, useful for analyzing how the relationship between strategy and benchmark evolves over time.

```python
roll_up_capture(returns, factor_returns, window=10, **kwargs)
roll_down_capture(returns, factor_returns, window=10, **kwargs)
roll_up_down_capture(returns, factor_returns, window=10, **kwargs)
```

Parameters:
- Same as their non-rolling counterparts
- `window`: Size of the rolling window (number of periods)

Sources: [empyrical/stats.py:2020-2092]()

## Interpretation

### Capture Ratio Values

```mermaid
flowchart TD
    subgraph "Capture Ratio Interpretation"
        A["Capture Ratio = 1.0"] --> A1["Strategy captures exactly the same returns as benchmark"]
        A["Capture Ratio = 1.0"] --> A2["Perfect correlation with benchmark"]
        
        B["Capture Ratio > 1.0"] --> B1["Strategy outperforms benchmark"]
        B["Capture Ratio > 1.0"] --> B2["Captures more than 100% of benchmark returns"]
        
        C["Capture Ratio < 1.0"] --> C1["Strategy underperforms benchmark"]
        C["Capture Ratio < 1.0"] --> C2["Captures less than 100% of benchmark returns"]
        
        D["Capture Ratio < 0"] --> D1["Strategy moves in opposite direction to benchmark"]
    end
```

### Up/Down Capture Analysis

| Up Capture | Down Capture | Interpretation |
|------------|--------------|----------------|
| > 1.0 | < 1.0 | Ideal scenario: Outperforms in up markets, loses less in down markets |
| > 1.0 | > 1.0 | Amplified returns: Better in up markets but worse in down markets |
| < 1.0 | < 1.0 | Dampened returns: Underperforms in up markets but loses less in down markets |
| < 1.0 | > 1.0 | Worst scenario: Underperforms in up markets, loses more in down markets |

Up/Down Capture Ratio interpretation:
- Values > 1.0: Strategy performs relatively better in up markets than down markets
- Values < 1.0: Strategy performs relatively better in down markets than up markets

Sources: [empyrical/stats.py:1887-1983]()

## Usage Examples

### Basic Usage

```python
# Calculate capture ratio
capture_ratio = capture(strategy_returns, benchmark_returns, period='daily')

# Calculate up and down capture
up_cap = up_capture(strategy_returns, benchmark_returns)
down_cap = down_capture(strategy_returns, benchmark_returns)

# Calculate up/down capture ratio
up_down_cap = up_down_capture(strategy_returns, benchmark_returns)
```

### Rolling Analysis

```python
# Calculate 60-day rolling up capture
rolling_up_cap = roll_up_capture(strategy_returns, benchmark_returns, window=60)

# Calculate 30-day rolling up/down capture ratio
rolling_up_down_cap = roll_up_down_capture(strategy_returns, benchmark_returns, window=30)
```

## Related Functions

The capture ratio functions are part of a larger suite of performance metrics in the Empyrical library. They are included in the `FACTOR_STAT_FUNCS` list, which collects functions that analyze a strategy's returns relative to a benchmark or factor:

```python
FACTOR_STAT_FUNCS = [
    excess_sharpe,
    alpha,
    beta,
    beta_fragility_heuristic,
    gpd_risk_estimates,
    capture,
    up_capture,
    down_capture
]
```

Sources: [empyrical/stats.py:2162-2171]()

## Dependencies and Implementation Details

The capture ratio functions ultimately depend on the `annual_return` function to calculate annualized returns for both the strategy and benchmark. For market condition filtering, they use utility functions from the `utils` module:

- `up`: Filters for periods when benchmark returns are positive
- `down`: Filters for periods when benchmark returns are negative
- `roll`: Applies functions over a rolling window

These utility functions ensure that capture ratios properly reflect performance in the desired market conditions.

Sources: [empyrical/stats.py:26](), [empyrical/stats.py:1531-1562](), [empyrical/stats.py:1887-1983]()

---

# Page: Rolling Metrics

# Rolling Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [empyrical/stats.py](empyrical/stats.py)
- [empyrical/utils.py](empyrical/utils.py)

</details>



## Purpose and Scope

Rolling metrics in the empyrical library provide the ability to calculate financial performance and risk metrics over moving time windows rather than across an entire dataset. This allows users to observe how metrics evolve over time, revealing changes in performance characteristics that would otherwise be obscured when looking at a single value calculated over the entire period.

For basic statistical functions, see [Core Statistical Functions](#2). For information about utilities supporting these calculations, see [Utility Functions](#3).

## Overview of Rolling Metrics System

The rolling metrics system in empyrical consists of factory functions that create specialized rolling versions of the core statistical functions, along with utility functions that facilitate efficient computation over rolling windows.

```mermaid
flowchart TD
    subgraph "Rolling Framework"
        A["_create_unary_vectorized_roll_function"] --> B["roll_max_drawdown, roll_cagr, etc."]
        C["_create_binary_vectorized_roll_function"] --> D["roll_alpha_beta, roll_sharpe_ratio, etc."]
        E["utils.roll"] --> F["Rolling calculation implementation"]
        G["utils.rolling_window"] --> H["Fast numpy view for rolling windows"]
        F --> B
        F --> D
        H --> F
    end
    
    subgraph "Consumption Pattern"
        I["User code"] --> J["roll_sharpe_ratio(returns, window=60)"]
        J --> K["Time series of Sharpe ratios"]
    end
```

Sources: [empyrical/stats.py:31-127](), [empyrical/utils.py:78-118](), [empyrical/utils.py:498-575]()

## Core Components

### Factory Functions

Two primary factory functions create specialized rolling metric functions:

1. **Unary Factory** - Creates rolling functions that operate on a single returns series:
   - Takes a single array of returns
   - Computes the metric over each window
   - Returns a series of metrics

2. **Binary Factory** - Creates rolling functions that operate on two series (typically returns and benchmark/factor returns):
   - Takes two aligned arrays (e.g., strategy returns and benchmark returns)
   - Computes the metric over each window
   - Returns a series of metrics

```mermaid
classDiagram
    class "_create_unary_vectorized_roll_function" {
        +function(arr, window, **kwargs)
        -Creates rolling statistics from unary functions
    }
    
    class "_create_binary_vectorized_roll_function" {
        +function(lhs, rhs, window, **kwargs)
        -Creates rolling statistics from binary functions
    }
    
    class "roll_sharpe_ratio" {
        +function(returns, window, risk_free, period, **kwargs)
        -Rolling Sharpe ratio calculation
    }
    
    class "roll_alpha_beta" {
        +function(returns, factor_returns, window, **kwargs)
        -Rolling alpha and beta calculation
    }
    
    "_create_unary_vectorized_roll_function" --> "roll_sharpe_ratio" : creates
    "_create_binary_vectorized_roll_function" --> "roll_alpha_beta" : creates
```

Sources: [empyrical/stats.py:31-74](), [empyrical/stats.py:77-127]()

### Rolling Window Implementation

The core utility function `rolling_window` creates efficient numpy views into the original data arrays, enabling fast calculation of metrics over sliding windows without copying data:

```mermaid
flowchart LR
    A["Original array\n[a, b, c, d, e]"] --> B["rolling_window(array, 3)"]
    B --> C["Rolling view:\n[a, b, c]\n[b, c, d]\n[c, d, e]"]
    C --> D["Apply metrics function\nto each window"]
    D --> E["Series of metrics"]
```

Sources: [empyrical/utils.py:498-575]()

## Available Rolling Metrics

The empyrical library provides rolling versions of most of its core metrics. These are created using the factory functions described above.

### Unary Rolling Metrics

These metrics operate on a single returns series:

| Rolling Function | Description | Base Function |
|------------------|-------------|--------------|
| `roll_max_drawdown` | Maximum percentage decline over a rolling window | `max_drawdown` |
| `roll_cagr` | Compound annual growth rate over rolling windows | `cagr` |
| `roll_annual_volatility` | Annualized volatility over rolling windows | `annual_volatility` |
| `roll_downsize_risk` | Downside risk over rolling windows | `downside_risk` |

Sources: [empyrical/stats.py:405](), [empyrical/stats.py:484](), [empyrical/stats.py:543-545](), [empyrical/stats.py:891]()

### Binary Rolling Metrics

These metrics operate on two series (typically strategy returns and benchmark/factor returns):

| Rolling Function | Description | Base Function |
|------------------|-------------|--------------|
| `roll_sharpe_ratio` | Risk-adjusted return over rolling windows | `sharpe_ratio` |
| `roll_sortino_ratio` | Return per unit of downside risk over rolling windows | `sortino_ratio` |
| `roll_excess_sharpe` | Excess Sharpe ratio vs benchmark over rolling windows | `excess_sharpe` |
| `roll_alpha` | Excess return not explained by market over rolling windows | `alpha` |
| `roll_beta` | Correlation with market returns over rolling windows | `beta` |
| `roll_alpha_beta` | Combined alpha and beta over rolling windows | `alpha_beta` |
| `roll_up_capture` | Upside capture ratio over rolling windows | `up_capture` |
| `roll_down_capture` | Downside capture ratio over rolling windows | `down_capture` |
| `roll_up_down_capture` | Ratio of up to down capture over rolling windows | `up_down_capture` |

Sources: [empyrical/stats.py:724](), [empyrical/stats.py:808](), [empyrical/stats.py:943](), [empyrical/stats.py:1216](), [empyrical/stats.py:1349](), [empyrical/stats.py:1058-1083](), [empyrical/stats.py:2020-2092]()

## Usage Examples

### Basic Usage Pattern

All rolling metrics follow a similar usage pattern:

```python
# Calculate rolling Sharpe ratio with a 60-day window
rolling_sharpe = roll_sharpe_ratio(returns, window=60)

# Calculate rolling alpha/beta with a 252-day window
rolling_alpha_beta = roll_alpha_beta(returns, factor_returns, window=252)
```

### Input and Output Types

Rolling metrics preserve the input type in their output:

- When inputs are pandas Series, returns a pandas Series with the same index
- When inputs are numpy arrays, returns a numpy array

This allows for easy plotting and further analysis of the rolling metrics.

## Implementation Details

### Factory Function Mechanism

The factory functions work by creating new functions that:

1. Accept a returns series and a window size
2. Create rolling windows of the appropriate size
3. Apply the base metric to each window
4. Return the results as a series

```mermaid
sequenceDiagram
    participant User
    participant roll_function as "roll_sharpe_ratio"
    participant factory as "_create_unary_vectorized_roll_function"
    participant window as "rolling_window"
    participant base as "sharpe_ratio"
    
    User->>roll_function: Call with returns, window=60
    roll_function->>window: Create rolling windows
    window-->>roll_function: Return windowed views
    
    loop For each window
        roll_function->>base: Calculate metric on window
        base-->>roll_function: Return metric value
    end
    
    roll_function-->>User: Return series of metrics
```

Sources: [empyrical/stats.py:31-74](), [empyrical/stats.py:77-127](), [empyrical/utils.py:498-575]()

### Performance Considerations

The rolling metrics implementation makes use of numpy's stride tricks to create efficient views into the data without copying it. This makes the calculation much faster than naively recalculating the metric for each window.

However, users should be aware that:

1. For very large datasets, memory usage can still be significant
2. Some metrics (like Sortino ratio) may require more computation than others
3. The window size affects both performance and the statistical significance of the results

## Differences Between Core and Rolling Metrics

When using rolling metrics, keep in mind these key differences from their non-rolling counterparts:

1. Rolling metrics produce a series of values rather than a single value
2. Early values in the series will have fewer data points in their calculation window
3. Rolling metrics may require larger window sizes to produce stable results

## Conclusion

Rolling metrics provide a powerful way to analyze how financial metrics evolve over time. By using the rolling metrics in the empyrical library, users can gain insights into how performance and risk characteristics change during different market conditions or as investment strategies evolve.

All rolling metric functions follow consistent patterns in their implementation and usage, making them easy to incorporate into performance analysis workflows.

---

# Page: Utility Functions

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

# Page: Time Period Handling

# Time Period Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [empyrical/periods.py](empyrical/periods.py)
- [empyrical/utils.py](empyrical/utils.py)

</details>



## Purpose and Scope

The Time Period Handling module in Empyrical provides constants and utilities for standardizing calculations across different time frequencies. Financial calculations often need to be normalized or annualized across different time periods (daily, weekly, monthly, etc.), and this module provides the foundation for that functionality.

This page documents the time period constants, annualization factors, and related utilities that are used throughout the library to ensure consistent handling of time-based financial metrics. For information about the specific statistical functions that use these time period constants, see [Core Statistical Functions](#2).

Sources: [empyrical/periods.py:1-20]()

## Time Period Constants

The library defines standard time period identifiers as string constants:

```
DAILY = 'daily'
WEEKLY = 'weekly'
MONTHLY = 'monthly'
QUARTERLY = 'quarterly'
YEARLY = 'yearly'
```

These constants are used as parameters in various statistical functions to specify the frequency of the input data or desired output.

Sources: [empyrical/periods.py:8-12]()

## Business Day Constants

For financial calculations that operate on business day frequencies, the library provides constants for estimating the number of business days in different time periods:

```
APPROX_BDAYS_PER_MONTH = 21
APPROX_BDAYS_PER_YEAR = 252
```

Additionally, the library defines constants for other time period conversions:

```
MONTHS_PER_YEAR = 12
WEEKS_PER_YEAR = 52
QTRS_PER_YEAR = 4
```

Sources: [empyrical/periods.py:1-6]()

## Annualization Factors

A key component of the time period handling system is the `ANNUALIZATION_FACTORS` dictionary, which maps each time period to its corresponding annualization factor:

```python
ANNUALIZATION_FACTORS = {
    DAILY: APPROX_BDAYS_PER_YEAR,
    WEEKLY: WEEKS_PER_YEAR,
    MONTHLY: MONTHS_PER_YEAR,
    QUARTERLY: QTRS_PER_YEAR,
    YEARLY: 1
}
```

These factors are crucial for normalizing financial metrics (like returns or volatility) that are calculated at different frequencies to an annual basis for consistent comparison.

Sources: [empyrical/periods.py:14-20]()

### Time Period Hierarchy

```mermaid
flowchart TD
    Y["YEARLY (1 per year)"] --> Q["QUARTERLY (4 per year)"]
    Q --> M["MONTHLY (12 per year)"]
    M --> W["WEEKLY (52 per year)"]
    W --> D["DAILY (252 business days per year)"]
```

Sources: [empyrical/periods.py:1-20]()

## Business Day Utilities

The library provides utilities for handling business days in time series analysis:

```python
_1_bday = BDay()  # One business day offset
```

This constant is used by the `_1_bday_ago()` function, which returns the previous business day:

```python
def _1_bday_ago():
    return pd.Timestamp.now().normalize() - _1_bday
```

These utilities are particularly useful for functions that need to work with the most recent business day.

Sources: [empyrical/utils.py:249-253]()

## Integration with Financial Calculations

The time period constants and annualization factors integrate with statistical functions throughout the Empyrical library. The following diagram illustrates how these components interact with other parts of the system:

```mermaid
flowchart LR
    subgraph "Time Period Constants"
        P1["DAILY"]
        P2["WEEKLY"]
        P3["MONTHLY"]
        P4["QUARTERLY"]
        P5["YEARLY"]
    end

    subgraph "Annualization Factors"
        A["ANNUALIZATION_FACTORS Dictionary"]
    end

    subgraph "Statistical Functions"
        S1["annual_return"]
        S2["annual_volatility"]
        S3["sharpe_ratio"]
        S4["sortino_ratio"]
        S5["Other Metrics"]
    end

    P1 --> A
    P2 --> A
    P3 --> A
    P4 --> A
    P5 --> A
    
    A --> S1
    A --> S2
    A --> S3
    A --> S4
    A --> S5
```

Sources: [empyrical/periods.py:14-20]()

## Usage in Calculations

The time period constants and annualization factors are primarily used in:

1. **Return Annualization**: Converting returns from one frequency to an annual basis
2. **Volatility Scaling**: Scaling volatility measures by the square root of the annualization factor
3. **Period Aggregation**: Aggregating data from one frequency to another

For example, when annualizing volatility, a calculation might multiply the period volatility by the square root of the annualization factor:

```
annual_volatility = period_volatility * sqrt(ANNUALIZATION_FACTORS[period])
```

Similarly, for annualizing returns:

```
annual_return = ((1 + period_return) ** ANNUALIZATION_FACTORS[period]) - 1
```

Sources: [empyrical/periods.py:14-20]()

## Relationship to Data Frequencies

The following table illustrates how the time period constants relate to common pandas frequency strings and the corresponding annualization factors:

| Empyrical Constant | Description | Approximate Pandas Freq | Annualization Factor |
|--------------------|-------------|-------------------------|----------------------|
| DAILY              | Business day frequency | 'B' | 252 |
| WEEKLY             | Weekly frequency | 'W' | 52 |
| MONTHLY            | Monthly frequency | 'M' | 12 |
| QUARTERLY          | Quarterly frequency | 'Q' | 4 |
| YEARLY             | Annual frequency | 'A' | 1 |

Sources: [empyrical/periods.py:1-20]()

## Code Relationship Diagram

```mermaid
classDiagram
    class periods {
        +APPROX_BDAYS_PER_MONTH : int
        +APPROX_BDAYS_PER_YEAR : int
        +MONTHS_PER_YEAR : int
        +WEEKS_PER_YEAR : int
        +QTRS_PER_YEAR : int
        +DAILY : str
        +WEEKLY : str
        +MONTHLY : str
        +QUARTERLY : str
        +YEARLY : str
        +ANNUALIZATION_FACTORS : dict
    }
    
    class stats {
        +annual_return()
        +annual_volatility()
        +sharpe_ratio()
        +sortino_ratio()
        +calmar_ratio()
        +Other metrics...
    }
    
    class utils {
        +_1_bday : BDay
        +_1_bday_ago()
        +Other utilities...
    }
    
    stats --> periods : Uses constants
    utils --> periods : May reference
```

Sources: [empyrical/periods.py:1-20](), [empyrical/utils.py:249-253]()

---

# Page: Performance Attribution

# Performance Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [empyrical/perf_attrib.py](empyrical/perf_attrib.py)
- [empyrical/tests/test_perf_attrib.py](empyrical/tests/test_perf_attrib.py)

</details>



## Purpose and Scope

The Performance Attribution module provides tools for attributing portfolio returns to various risk factors. It enables investors and analysts to understand how much of their portfolio's performance is explained by exposure to different factors (such as market, size, value, momentum, etc.) versus security-specific returns. This page documents the performance attribution system within the empyrical library, its core functions, data requirements, and usage patterns.

For information about basic performance metrics like Sharpe ratio or maximum drawdown, see [Core Statistical Functions](#2).

Sources: [empyrical/perf_attrib.py:9-84]()

## System Overview

The performance attribution system analyzes how much of a portfolio's returns can be attributed to:

1. **Common factor returns** - Returns explained by exposure to specified risk factors
2. **Specific returns** - Returns not explained by the factor model (also called idiosyncratic or alpha returns)

Common returns are further broken down into:
- **Tilt returns** - Returns from average exposure to factors over time
- **Timing returns** - Returns from varying factor exposures over time

### Performance Attribution Architecture

```mermaid
flowchart TD
    subgraph "Inputs"
        A["Portfolio Returns"] 
        B["Portfolio Positions"]
        C["Factor Returns"]
        D["Factor Loadings"]
    end
    
    subgraph "Processing" 
        E["compute_exposures()"]
        F["perf_attrib()"]
    end
    
    subgraph "Outputs"
        G["Risk Exposures"]
        H["Performance Breakdown"]
    end
    
    B --> E
    D --> E
    E --> G
    
    A --> F
    B --> F
    C --> F
    D --> F
    G --> H
    F --> H
```

Sources: [empyrical/perf_attrib.py:5-117]()

### Returns Decomposition

```mermaid
flowchart TD
    A["Total Returns"] --> B["Common Returns"]
    A --> C["Specific Returns"]
    B --> D["Factor 1 Returns"]
    B --> E["Factor 2 Returns"]
    B --> F["Factor n Returns"]
    B --> G["Tilt Returns"]
    B --> H["Timing Returns"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

Sources: [empyrical/perf_attrib.py:100-107](), [empyrical/perf_attrib.py:108-114]()

## Core Functions

The Performance Attribution module consists of two main functions:

### 1. perf_attrib()

The `perf_attrib()` function is the primary entry point that attributes portfolio performance to risk factors.

**Function Signature:**
```python
perf_attrib(returns, positions, factor_returns, factor_loadings)
```

**Parameters:**
- `returns`: Daily portfolio returns (pd.Series)
- `positions`: Daily holdings as percentages (pd.Series with MultiIndex)
- `factor_returns`: Daily returns for each factor (pd.DataFrame)
- `factor_loadings`: Factor loadings for each security (pd.DataFrame with MultiIndex)

**Returns:**
- A tuple containing:
  - Risk exposures (pd.DataFrame)
  - Performance attribution (pd.DataFrame)

Sources: [empyrical/perf_attrib.py:5-117]()

### 2. compute_exposures()

The `compute_exposures()` function calculates daily risk factor exposures for the portfolio.

**Function Signature:**
```python
compute_exposures(positions, factor_loadings)
```

**Parameters:**
- `positions`: Daily holdings as percentages (pd.Series with MultiIndex)
- `factor_loadings`: Factor loadings for each security (pd.DataFrame with MultiIndex)

**Returns:**
- Risk exposures (pd.DataFrame)

Sources: [empyrical/perf_attrib.py:120-161]()

## Data Requirements

### Input Data Formats

1. **Portfolio Returns**

Daily returns series for the portfolio:

| Date       | Return    |
|------------|-----------|
| 2017-01-01 | -0.017098 |
| 2017-01-02 |  0.002683 |
| 2017-01-03 | -0.008669 |

2. **Portfolio Positions**

Holdings as percentages with a MultiIndex of date and ticker:

| Date       | Ticker | Position  |
|------------|--------|-----------|
| 2017-01-01 | AAPL   |  0.417582 |
| 2017-01-01 | TLT    |  0.010989 |
| 2017-01-01 | XOM    |  0.571429 |
| 2017-01-02 | AAPL   |  0.202381 |
| 2017-01-02 | TLT    |  0.535714 |
| 2017-01-02 | XOM    |  0.261905 |

3. **Factor Returns**

Daily returns for each risk factor:

| Date       | momentum | reversal |
|------------|----------|----------|
| 2017-01-01 |  0.002779| -0.005453|
| 2017-01-02 |  0.001096|  0.010290|

4. **Factor Loadings**

Exposures of each security to each factor with a MultiIndex of date and ticker:

| Date       | Ticker | momentum  | reversal  |
|------------|--------|-----------|-----------|
| 2017-01-01 | AAPL   | -1.592914 |  0.852830 |
| 2017-01-01 | TLT    |  0.184864 |  0.895534 |
| 2017-01-01 | XOM    |  0.993160 |  1.149353 |
| 2017-01-02 | AAPL   | -0.140009 | -0.524952 |
| 2017-01-02 | TLT    | -1.066978 |  0.185435 |
| 2017-01-02 | XOM    | -1.798401 |  0.761549 |

Sources: [empyrical/perf_attrib.py:20-58]()

### Output Data

1. **Risk Exposures**

Daily portfolio exposure to each factor:

| Date       | momentum  | reversal  |
|------------|-----------|-----------|
| 2017-01-01 | -0.238655 |  0.077123 |
| 2017-01-02 |  0.821872 |  1.520515 |

2. **Performance Attribution**

Breakdown of returns by factor and component:

| Date       | momentum | reversal | common_returns | specific_returns | tilt_returns | timing_returns | total_returns |
|------------|----------|----------|----------------|------------------|--------------|----------------|---------------|
| 2017-01-01 |  0.249087|  0.935925|        1.185012|          1.185012|      0.050000|        0.000000|       0.100000|
| 2017-01-02 | -0.003194| -0.400786|       -0.403980|         -0.403980|      0.050000|        0.000000|       0.100000|

Sources: [empyrical/perf_attrib.py:64-79](), [empyrical/tests/test_perf_attrib.py:43-55]()

## Calculation Methodology

The performance attribution process follows these steps:

```mermaid
flowchart TD
    A["1. Compute Portfolio Factor Exposures"] --> B["2. Calculate Attribution by Factor"]
    B --> C["3. Calculate Common Returns"]
    C --> D["4. Calculate Tilt Exposure"]
    D --> E["5. Calculate Tilt Returns"]
    E --> F["6. Calculate Timing Returns"]
    C --> G["7. Calculate Specific Returns"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

1. **Compute Portfolio Factor Exposures**:
   - Calculate daily exposures to each factor by multiplying positions by factor loadings
   - Aggregate by date to get portfolio-level exposures

2. **Calculate Attribution by Factor**:
   - Multiply factor exposures by factor returns to get return contribution of each factor

3. **Calculate Common Returns**:
   - Sum all factor contributions to get returns explained by the factor model

4. **Calculate Tilt Exposure**:
   - Calculate average factor exposures over time

5. **Calculate Tilt Returns**:
   - Multiply average exposures by factor returns to get returns from static factor exposures

6. **Calculate Timing Returns**:
   - Subtract tilt returns from common returns to isolate returns from changing exposures

7. **Calculate Specific Returns**:
   - Subtract common returns from total returns to get unexplained (specific) returns

Sources: [empyrical/perf_attrib.py:97-106]()

## Usage Examples

### Basic Usage

```python
# Import the function
from empyrical.perf_attrib import perf_attrib

# Calculate performance attribution
risk_exposures, perf_attribution = perf_attrib(
    returns=portfolio_returns,
    positions=portfolio_positions,
    factor_returns=risk_factor_returns,
    factor_loadings=security_factor_loadings
)

# Analyze the results
print("Risk exposures:\n", risk_exposures.head())
print("\nPerformance attribution:\n", perf_attribution.head())

# Calculate what percentage of returns are explained by the factor model
explained_ratio = perf_attribution['common_returns'].sum() / perf_attribution['total_returns'].sum()
print(f"Percentage of returns explained by factors: {explained_ratio:.2%}")
```

Sources: [empyrical/tests/test_perf_attrib.py:64-67](), [empyrical/tests/test_perf_attrib.py:179-184]()

## Integration with Empyrical

The Performance Attribution module fits into the larger Empyrical library as follows:

```mermaid
graph TD
    subgraph "Empyrical Library"
        A["Basic Returns Processing<br>stats.py"] --> B["Risk Metrics<br>stats.py"]
        B --> C["Performance Ratios<br>stats.py"]
        A --> D["Performance Attribution<br>perf_attrib.py"]
        E["Time Period Handling<br>periods.py"] --> A
        E --> D
        F["Utilities<br>utils.py"] --> A
        F --> D
    end
    
    style D fill:white,stroke:black,stroke-width:2px
```

Performance attribution provides a more advanced analysis than the basic statistical functions, allowing for deeper understanding of portfolio performance drivers.

Sources: [empyrical/perf_attrib.py:1-161]()

## Practical Considerations

When using the performance attribution system, keep in mind:

1. **Factor Selection**: The quality of attribution depends on selecting relevant factors that explain the investment strategy.

2. **Data Alignment**: All inputs must have aligned dates. The function handles this by filtering to the date range of the returns series.

3. **Interpretation**:
   - High specific returns may indicate stock selection skill or missing factors in the model
   - High timing returns suggest successful factor timing
   - Negative specific returns with positive common returns may indicate poor stock selection within factors

4. **Limitations**:
   - The system assumes a linear factor model
   - Factor correlations are not explicitly addressed
   - Results are only as good as the factor model specified

Sources: [empyrical/perf_attrib.py:83-84](), [empyrical/perf_attrib.py:86-90]()

---

# Page: Developers Guide

# Developers Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [LICENSE](LICENSE)
- [setup.py](setup.py)

</details>



This guide provides essential information for developers who want to contribute to or extend the empyrical library. It covers the development environment setup, code organization, testing infrastructure, and contribution workflow. For information about using the library's functionality, please refer to the [Core Statistical Functions](#2) documentation.

## Development Environment Setup

### Prerequisites

Before starting development on empyrical, ensure you have the following installed:

- Python (supports 2.7, 3.4, 3.5+)
- Git

### Installation for Development

To set up empyrical for development:

```bash
# Clone the repository
git clone https://github.com/quantopian/empyrical.git
cd empyrical

# Install in development mode with dev dependencies
pip install -e .[dev]
```

The development installation includes additional dependencies for testing and linting.

#### Dependencies

empyrical has the following dependencies:

| Dependency | Minimum Version | Purpose |
|------------|----------------|---------|
| numpy | 1.9.2 | Numerical calculations |
| pandas | 0.16.1 | Time series data structures |
| scipy | 0.15.1 | Scientific calculations |
| six | - | Python 2/3 compatibility |
| pandas-datareader | 0.2 | Data acquisition |

**Development Dependencies:**

- nose (1.3.7) - Testing framework
- parameterized (0.6.1) - Parameterized testing
- flake8 (2.5.1) - Code linting

Sources: [setup.py:53-73]()

## Project Structure

```mermaid
graph TD
    subgraph "Package Structure"
        A["empyrical/"] --> B["__init__.py"]
        A --> C["stats.py"]
        A --> D["utils.py"]
        A --> E["perf_attrib.py"]
        A --> F["periods.py"]
        A --> G["tests/"]
        G --> H["test_stats.py"]
        G --> I["test_perf_attrib.py"]
        G --> J["test_utils.py"]
    end
    
    subgraph "Project Files"
        K["setup.py"]
        L[".travis.yml"]
        M["LICENSE"]
        N[".gitignore"]
    end
```

**Main Package Structure:**

- `__init__.py`: Package entry point, exports functions from other modules
- `stats.py`: Core statistical functions for performance and risk metrics
- `utils.py`: Utility functions supporting the main calculations
- `perf_attrib.py`: Performance attribution functionality
- `periods.py`: Time period handling constants and functions
- `tests/`: Contains all test modules that verify library functionality

Sources: [setup.py:87]()

## Testing

The empyrical library uses `nose` as its testing framework. Tests are organized in the `empyrical/tests/` directory, with separate test modules corresponding to the main modules.

### Running Tests

To run the complete test suite:

```bash
nosetests
```

To run specific test modules:

```bash
nosetests empyrical/tests/test_stats.py
```

### Testing Architecture

```mermaid
graph TD
    subgraph "Test Components"
        A["BaseTestCase"] --> B["TestStats"]
        A --> C["TestHelpers"]
        A --> D["TestPerfAttrib"]
        
        B --> E["TestStatsArrays"]
        B --> F["TestStatsIntIndex"]
    end
    
    subgraph "Test Data Flow"
        G["Test Input Data"] --> H["Test Proxies"]
        H --> I["Function Under Test"]
        I --> J["Assertions"]
    end
    
    subgraph "Proxy Pattern"
        K["ReturnTypeEmpyricalProxy"]
        L["ConvertPandasEmpyricalProxy"]
        M["PassArraysEmpyricalProxy"]
    end
```

The testing architecture uses a base test case class that implements common functionality, with specialized test classes inheriting from it. The proxy pattern is employed to test functions with different input types.

Sources: [.travis.yml:41](), [setup.py:53-56](), [setup.py:92]()

## Code Style and Linting

The project uses `flake8` for code style checking. The style guidelines follow standard Python PEP 8 conventions.

To run the linter:

```bash
flake8 .
```

Sources: [.travis.yml:38](), [setup.py:71]()

## Continuous Integration

### Travis CI Configuration

empyrical uses Travis CI for continuous integration. The configuration tests multiple Python versions with various dependency versions to ensure compatibility.

```mermaid
flowchart TD
    A["Travis CI Build"] --> B["Environment Setup"]
    B --> C["Install Dependencies"]
    C --> D["Lint Code"]
    D --> E["Run Tests"]
    E --> F["Build Success/Failure"]
    
    subgraph "Test Matrix"
        G["Python 2.7 + older deps"]
        H["Python 3.6 + newer deps"]
        I["Python 3.6 + older deps"]
        J["Python 3.7 + newer deps"]
    end
```

The Travis CI build process:
1. Sets up the environment with the specified Python version
2. Installs dependencies using conda and pip
3. Runs flake8 for code style checking
4. Executes the test suite with nosetests
5. Reports build success or failure

Sources: [.travis.yml:1-49]()

## Development Workflow

### Contribution Process

```mermaid
sequenceDiagram
    participant D as Developer
    participant R as Repository
    participant CI as Travis CI
    
    D->>D: Fork repository
    D->>D: Create feature branch
    D->>D: Make changes
    D->>D: Run tests locally
    D->>R: Submit pull request
    R->>CI: Trigger CI build
    CI->>R: Report build status
    R->>D: Request changes if needed
    R->>R: Merge if approved
```

To contribute to the empyrical library:

1. Fork the repository
2. Create a feature branch
3. Make your changes, adding tests for new functionality
4. Ensure all tests pass and code meets style guidelines
5. Submit a pull request to the main repository
6. Address any feedback from maintainers

Sources: [.travis.yml:47-49]()

## Packaging and Release

### Building the Package

The project uses setuptools for packaging. To build a distribution package:

```bash
python setup.py sdist bdist_wheel
```

### Package Configuration

The package configuration is defined in `setup.py`, which specifies:

- Package metadata (name, description, author)
- Version information (using versioneer)
- Dependencies
- Package structure
- Test requirements

Sources: [setup.py:16-93]()

## License

empyrical is licensed under the Apache License, Version 2.0. All contributions to the project must be compatible with this license.

Sources: [LICENSE:1-201](), [setup.py:35]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [empyrical/tests/test_perf_attrib.py](empyrical/tests/test_perf_attrib.py)
- [empyrical/tests/test_stats.py](empyrical/tests/test_stats.py)
- [runtests.py](runtests.py)

</details>



This document provides an overview of the testing infrastructure in the empyrical library. It covers how tests are organized, how to run them, and guidelines for writing new tests. For information about installing the library for development purposes, see [Installation and Packaging](#5.2).

## Testing Architecture

The empyrical library uses Python's unittest framework with parameterized tests to verify the correctness of financial metric calculations. Tests are organized into a hierarchy of classes that handle different input and output types.

### Test Class Hierarchy

```mermaid
classDiagram
    class BaseTestCase {
        +assert_indexes_match(result, expected)
    }
    class TestStats {
        +test_data_sets
        +test_statistics_functions()
    }
    class TestStatsArrays {
        +empyrical
        +assert_indexes_match()
    }
    class TestStatsIntIndex {
        +empyrical
        +assert_indexes_match()
    }
    class TestHelpers {
        +test_utility_functions()
    }
    class Test2DStats {
        +test_dataframe_outputs()
    }
    class Test2DStatsArrays {
        +empyrical
        +assert_indexes_match()
    }
    
    BaseTestCase <|-- TestStats
    BaseTestCase <|-- TestHelpers
    BaseTestCase <|-- Test2DStats
    TestStats <|-- TestStatsArrays
    TestStats <|-- TestStatsIntIndex
    Test2DStats <|-- Test2DStatsArrays
```

Sources: [empyrical/tests/test_stats.py:30-1602]()

### Proxy Pattern for Type Checking

The test suite implements a proxy pattern to ensure functions handle different input types correctly and return the expected types.

```mermaid
classDiagram
    class ReturnTypeEmpyricalProxy {
        -test_case
        -return_types
        +__call__(**kwargs)
        +__getattr__(item)
        +_check_return_type(func)
        +_check_input_not_mutated(func)
    }
    class ConvertPandasEmpyricalProxy {
        -converter
    }
    class PassArraysEmpyricalProxy {
        +convert_to_arrays(args, kwargs)
    }
    
    ReturnTypeEmpyricalProxy <|-- ConvertPandasEmpyricalProxy
    ConvertPandasEmpyricalProxy <|-- PassArraysEmpyricalProxy
    
    note for ReturnTypeEmpyricalProxy "Wraps empyrical module\nto verify return types"
    note for ConvertPandasEmpyricalProxy "Converts pandas objects\nto specific formats"
    note for PassArraysEmpyricalProxy "Ensures functions work\nwith NumPy arrays"
```

Sources: [empyrical/tests/test_stats.py:1604-1640]()

## Test Data Sets

The test suite defines various types of return series to test functions with different edge cases and characteristics:

| Data Set | Description | Purpose |
|----------|-------------|---------|
| `simple_benchmark` | Series with alternating 0% and 1% returns | Baseline test case |
| `positive_returns` | All positive returns with small variance | Test performance metrics with positive returns |
| `negative_returns` | All negative returns | Test performance metrics with negative returns |
| `mixed_returns` | Mix of positive and negative returns with NaN | Test handling of mixed return patterns |
| `flat_line_1` | Constant returns of 1% | Test behavior with zero volatility |
| `noise` | Random normal noise | Test with realistic random returns |

Sources: [empyrical/tests/test_stats.py:47-136]()

## Running Tests

You can run the entire test suite using the provided `runtests.py` script:

```bash
python runtests.py
```

This script discovers and runs all tests, while suppressing certain RuntimeWarnings.

To run specific test files or test cases:

```bash
# Run a specific test file
python -m unittest empyrical.tests.test_stats

# Run a specific test case
python -m unittest empyrical.tests.test_stats.TestStats

# Run a specific test method
python -m unittest empyrical.tests.test_stats.TestStats.test_sharpe_ratio
```

Sources: [runtests.py:1-13]()

## Writing Tests

### Test Methods Structure

Tests for statistical functions follow a consistent pattern using parameterized tests:

```python
@parameterized.expand([
    (input_data_1, arg_1, expected_output_1),
    (input_data_2, arg_2, expected_output_2),
    # More test cases...
])
def test_some_function(self, returns, arg, expected):
    result = self.empyrical.some_function(returns, arg)
    assert_almost_equal(result, expected, DECIMAL_PLACES)
    self.assert_indexes_match(result, returns)
```

Key elements include:
- Multiple test cases using `parameterized.expand`
- Assertion of numerical equality with specified precision
- Verification that index structures are preserved (where applicable)

Sources: [empyrical/tests/test_stats.py:163-172](), [empyrical/tests/test_stats.py:183-194]()

### Testing Different Input/Output Types

To test a function with different input types (Pandas Series, NumPy arrays, int-indexed Series), you should:

1. Write the core test in the `TestStats` class
2. The test will automatically be executed by subclasses like `TestStatsArrays` and `TestStatsIntIndex` with different input types

This approach ensures that functions work correctly regardless of input format.

Sources: [empyrical/tests/test_stats.py:1404-1436]()

### Testing DataFrame Outputs

For functions that return DataFrames, use the `Test2DStats` class:

```python
@parameterized.expand([
    (df_input, arg, expected_df_output),
    # More test cases...
])
def test_dataframe_function(self, returns, arg, expected):
    result = self.empyrical.dataframe_function(returns, arg)
    assert_almost_equal(np.asarray(result), np.asarray(expected), DECIMAL_PLACES)
    self.assert_indexes_match(result, returns)
```

Sources: [empyrical/tests/test_stats.py:1506-1541](), [empyrical/tests/test_stats.py:1542-1572]()

## Performance Attribution Testing

The library includes specialized tests for performance attribution functionality, which has its own test case class:

```mermaid
flowchart TD
    A["Test Input Data"] --> B["PerfAttribTestCase"]
    B --> C1["test_perf_attrib_simple()"]
    B --> C2["test_perf_attrib_regression()"]
    C1 --> D1["Simple scenarios\nwith expected outputs"]
    C2 --> D2["Regression testing with\nCSV test data files"]
```

Performance attribution tests verify:
1. Exposure calculations for simple portfolios
2. Common and specific returns decomposition
3. Behavior with long and short positions
4. Regression tests against known good outputs

Sources: [empyrical/tests/test_perf_attrib.py:8-222]()

## Best Practices for Contributing Tests

When adding new tests to the empyrical library, follow these guidelines:

1. **Use parameterized tests** to test multiple edge cases with the same test logic

2. **Test edge cases** including:
   - Empty return series
   - Single-value series
   - Series with NaN values
   - Different frequencies (daily, weekly, monthly)
   - Positive-only, negative-only, and mixed returns

3. **Test input types**:
   - Place the main test in `TestStats` class
   - The test will automatically run with different input types through inheritance

4. **Numerical precision**:
   - Use `assert_almost_equal` with appropriate decimal places (typically 8)
   - Be aware of floating-point precision issues in financial calculations

5. **Property testing**:
   - Test mathematical properties like translation invariance
   - For example, test that adding a constant to both returns and required_return doesn't change the Sharpe ratio

Sources: [empyrical/tests/test_stats.py:384-405](), [empyrical/tests/test_stats.py:427-440](), [empyrical/tests/test_stats.py:500-513]()

---

# Page: Installation and Packaging

# Installation and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [MANIFEST.in](MANIFEST.in)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [versioneer.py](versioneer.py)

</details>



This document covers the installation process and packaging configuration for the empyrical library. It details the package structure, dependencies, installation methods, and version management. For information on testing the library after installation, please refer to [Testing](#5.1).

## Package Overview

Empyrical is a Python library that provides performance and risk statistics commonly used in quantitative finance. It's designed to be used both as a standalone package and as a component in larger systems like [Zipline](https://zipline.io) or [pyfolio](https://quantopian.github.io/pyfolio/).

```mermaid
graph TD
    subgraph "Package Structure"
        empyrical["empyrical Package"] --> stats["stats.py<br>Core Statistics"]
        empyrical --> utils["utils.py<br>Utility Functions"]
        empyrical --> perf_attrib["perf_attrib.py<br>Performance Attribution"]
        empyrical --> periods["periods.py<br>Time Period Definitions"]
        empyrical --> version["_version.py<br>Version Information"]
    end
    
    subgraph "Package Configuration"
        setup["setup.py<br>Installation Script"] --> empyrical
        manifest["MANIFEST.in<br>File Inclusion Rules"] --> setup
        setupcfg["setup.cfg<br>Configuration Settings"] --> setup
        versioneer["versioneer.py<br>Version Management"] --> version
    end
```

Sources: [setup.py:1-94](), [MANIFEST.in:1-4]()

## Dependencies

The empyrical library has several dependencies that are automatically installed when using pip. These dependencies are defined in the `setup.py` file.

### Core Dependencies

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| numpy | 1.9.2 | Numerical computations |
| pandas | 0.16.1 | Data manipulation and analysis |
| scipy | 0.15.1 | Scientific computing |
| six | - | Python 2/3 compatibility |
| pandas-datareader | 0.2 | Data retrieval from external sources |

### Development Dependencies

Additional dependencies for development and testing:

| Dependency | Version | Purpose |
|------------|---------|---------|
| nose | 1.3.7 | Testing framework |
| parameterized | 0.6.1 | Parameterized testing |
| flake8 | 2.5.1 | Code linting |

Sources: [setup.py:53-73]()

## Installation Methods

### Installing from PyPI

The recommended way to install empyrical is using pip:

```
pip install empyrical
```

### Installing with Development Dependencies

To install empyrical with development dependencies:

```
pip install empyrical[dev]
```

### Installing from Source

To install from source:

1. Clone the repository: `git clone https://github.com/quantopian/empyrical.git`
2. Navigate to the directory: `cd empyrical`
3. Install the package: `python setup.py install`

### Development Installation

For development work, install in editable mode:

```
python setup.py develop
```

or

```
pip install -e .
```

```mermaid
flowchart TD
    start["Installation Start"] --> method{"Installation Method"}
    
    method -->|"pip install empyrical"| pypi["PyPI Installation"]
    method -->|"pip install empyrical[dev]"| pypidev["PyPI with Dev Dependencies"]
    method -->|"python setup.py install"| source["Source Installation"]
    method -->|"python setup.py develop"| dev["Development Installation"]
    
    pypi --> deps["Install Core Dependencies"]
    pypidev --> depsDev["Install Core + Dev Dependencies"]
    source --> buildDist["Build Distribution"]
    buildDist --> deps
    dev --> linkSrc["Create Editable Link to Source"]
    
    deps --> finish["Installation Complete"]
    depsDev --> finish
    linkSrc --> finish
```

Sources: [setup.py:59-73](), [setup.py:77-93]()

## Package Configuration

The empyrical package uses several configuration files to define its packaging and installation behavior.

### setup.py

The primary configuration file for the package, defining metadata, dependencies, and installation parameters. Key components include:

1. Basic package information (name, description, author, etc.)
2. Version management using versioneer
3. Dependencies and extras requirements
4. Package discovery and included subpackages

### MANIFEST.in

Defines additional non-Python files to be included in the distribution:

- versioneer.py
- empyrical/_version.py
- LICENSE

### setup.cfg

Contains configuration settings for various tools:

- Metadata: description file and license file
- Versioneer configuration for version management

Sources: [setup.py:1-94](), [MANIFEST.in:1-4](), [setup.cfg:1-14]()

## Version Management

Empyrical uses versioneer to automate version numbering based on Git tags. This system ensures that version numbers are consistent across development, testing, and production environments.

```mermaid
flowchart TD
    subgraph "Version Sources"
        git["Git Repository"] -->|"Tagged Release"| tag["Git Tags<br>(e.g., '0.5.0')"]
        git -->|"Between Tags"| describe["git describe<br>(e.g., '0.5.0+2.g1a2b3c')"]
        tar["Source Tarball"] -->|"Embedded Version Info"| embedded["Embedded Version String"]
    end
    
    subgraph "Version Flow"
        tag --> versioneer["versioneer.py"]
        describe --> versioneer
        embedded --> versioneer
        
        versioneer --> version["_version.py"]
        version --> setup["setup.py"]
        version --> init["empyrical/__init__.py<br>(__version__)"]
    end
    
    subgraph "User Access"
        setup -->|"python setup.py --version"| cmdline["Command Line Version"]
        init -->|"import empyrical"| api["API Version<br>empyrical.__version__"]
    end
```

### How Versioneer Works

1. During development, versioneer queries Git for tag information
2. When building packages, version information is embedded in `_version.py`
3. For released packages, the embedded version is used
4. The version is accessible via `empyrical.__version__` in code

### Versioneer Configuration

The versioneer configuration is stored in `setup.cfg`:

- **VCS**: git
- **Style**: pep440
- **Version file source**: empyrical/_version.py
- **Version file build**: empyrical/_version.py
- **Tag prefix**: "" (no prefix)
- **Parentdir prefix**: empyrical-

Sources: [versioneer.py:4-25](), [setup.cfg:5-14](), [.gitattributes:1-2]()

## Python Compatibility

Empyrical supports multiple Python versions:

- Python 2.7
- Python 3.4
- Python 3.5

The package is configured to be compatible with both Python 2 and Python 3 environments, using the `six` library to bridge any compatibility gaps.

Sources: [setup.py:37-50]()

## Distribution

### Creating Source Distribution

To create a source distribution:

```
python setup.py sdist
```

This will create a tarball in the `dist/` directory that can be uploaded to PyPI or installed locally.

### Creating Wheel Distribution

To create a wheel distribution:

```
python setup.py bdist_wheel
```

### Publishing to PyPI

To publish the package to PyPI:

```
python setup.py sdist bdist_wheel
twine upload dist/*
```

Sources: [setup.py:77-93]()