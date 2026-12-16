<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/empyrical · page 2 Core Statistical Functions · fetched 2026-11-12 -->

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

