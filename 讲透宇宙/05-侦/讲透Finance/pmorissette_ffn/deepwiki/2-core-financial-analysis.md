<!-- source: DeepWiki mcp.deepwiki.com · repo pmorissette/ffn · page 2 Core Financial Analysis · fetched 2026-11-12 -->

# Core Financial Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/ffn.rst](docs/source/ffn.rst)
- [ffn/core.py](ffn/core.py)
- [tests/test_core.py](tests/test_core.py)

</details>



The Core Financial Analysis system is the heart of the ffn library, providing comprehensive tools for analyzing financial time series data, calculating performance metrics, optimizing portfolios, and visualizing results. This document covers the key components and functionality of ffn's core financial analysis capabilities.

For data retrieval functionality, see [Data Retrieval and Processing](#3), and for utility functions, see [Utility Functions](#4).

## 1. Overview of Core Components

The financial analysis system is built around two primary classes: `PerformanceStats` for analyzing individual price series and `GroupStats` for comparing multiple series. These classes provide a comprehensive suite of financial metrics and visualization tools.

```mermaid
flowchart TD
    subgraph "Core Financial Analysis Components"
        PS["PerformanceStats"]
        GS["GroupStats"]
        
        PS --> |"calculates"|ReturnMetrics["Return Metrics
        - Daily/Monthly/Yearly Returns
        - CAGR
        - Total Return"]
        
        PS --> |"calculates"|RiskMetrics["Risk Metrics
        - Volatility
        - Drawdowns
        - VaR"]
        
        PS --> |"calculates"|PerformanceRatios["Performance Ratios
        - Sharpe
        - Sortino
        - Calmar"]
        
        PS --> |"provides"|Visualization["Visualization
        - Equity curve
        - Drawdowns
        - Return histograms"]
        
        GS --> |"contains"|PS
        GS --> |"provides"|Comparison["Comparison Tools
        - Correlation analysis
        - Performance tables
        - Scatter matrices"]
        
        WeightFunctions["Portfolio Weight Functions
        - Inverse volatility
        - Mean-variance
        - Equal risk contribution"]
        
        TransformFunctions["Data Transformation
        - to_returns()
        - to_log_returns()
        - to_drawdown_series()
        - rebase()"]
    end
```

Sources: [ffn/core.py:35-767](), [ffn/core.py:768-1123](), [ffn/core.py:1532-1788](), [ffn/core.py:1126-1179]()

## 2. Performance Measurement

### 2.1 PerformanceStats Class

The `PerformanceStats` class is the primary engine for calculating performance metrics on a single price series. It automatically computes a wide range of statistics at different time frequencies (daily, monthly, yearly).

```mermaid
classDiagram
    class PerformanceStats {
        +prices: Series
        +name: string
        +daily_returns: Series
        +monthly_returns: Series
        +yearly_returns: Series
        +stats: Series
        +drawdown: Series
        +daily_sharpe: float
        +monthly_sharpe: float
        +yearly_sharpe: float
        +cagr: float
        +max_drawdown: float
        +__init__(prices, rf, annualization_factor)
        +display()
        +plot()
        +plot_histogram()
        +display_monthly_returns()
        +set_date_range(start, end)
        +set_riskfree_rate(rf)
    }
```

Sources: [ffn/core.py:35-767]()

Key features of the `PerformanceStats` class:

- **Constructor**: Takes a price series, risk-free rate, and annualization factor
- **Return calculations**: Calculates returns across multiple timeframes (daily, monthly, yearly)
- **Risk metrics**: Volatility, drawdowns, skewness, kurtosis
- **Performance ratios**: Sharpe, Sortino, Calmar
- **Display methods**: Tabular display of statistics and returns
- **Plotting**: Equity curves, histograms, drawdowns

Usage example:
```python
# Create a PerformanceStats object
stats = ffn.PerformanceStats(price_series)

# Display performance overview
stats.display()

# Display monthly returns table
stats.display_monthly_returns()

# Plot the price series
stats.plot()
```

### 2.2 GroupStats Class

The `GroupStats` class extends functionality to compare multiple price series. It's essentially a wrapper around multiple `PerformanceStats` objects with added comparison methods.

```mermaid
classDiagram
    class GroupStats {
        +stats: DataFrame
        +lookback_returns: DataFrame
        +prices: DataFrame
        +__init__(*prices)
        +display()
        +plot()
        +plot_scatter_matrix()
        +plot_correlation()
        +plot_histograms()
        +set_date_range(start, end)
        +set_riskfree_rate(rf)
    }
    GroupStats o-- "many" PerformanceStats
```

Sources: [ffn/core.py:768-1123]()

Key features of the `GroupStats` class:

- **Constructor**: Takes multiple price series or DataFrames
- **Indexing**: Access individual `PerformanceStats` objects by name or position
- **Cross-sectional analysis**: Compare statistics across multiple assets
- **Visualization**: Correlation heatmaps, scatter matrices, histogram matrices

Usage example:
```python
# Create a GroupStats object
group_stats = ffn.GroupStats(series1, series2, series3)
# or directly from a DataFrame
group_stats = df.calc_stats()

# Display comparison stats
group_stats.display()

# Plot correlation heatmap
group_stats.plot_correlation()
```

Sources: [ffn/core.py:35-1123]()

## 3. Portfolio Weight Calculations

FFN provides several methods for calculating optimal portfolio weights:

```mermaid
flowchart TD
    input["Input: Returns DataFrame"] --> inv_vol["calc_inv_vol_weights()"]
    input --> mean_var["calc_mean_var_weights()"]
    input --> erc["calc_erc_weights()"]
    
    inv_vol --> |"Weights proportional to\n1/volatility"| inv_vol_out["Inverse Volatility Weights"]
    mean_var --> |"Maximizes Sharpe ratio\nusing optimization"| mean_var_out["Mean-Variance Weights"]
    erc --> |"Equal risk contribution\nusing iterative methods"| erc_out["Equal Risk Contribution Weights"]
    
    subgraph "Risk Parity Methods"
        ccd["CCD method (default)"]
        slsqp["SLSQP method"]
    end
    
    erc --> ccd
    erc --> slsqp
```

Sources: [ffn/core.py:1532-1788]()

### 3.1 Inverse Volatility Weighting

Inverse volatility weighting allocates portfolio weights proportionally to the inverse of each asset's volatility. Assets with lower volatility receive higher weights.

```python
# Calculate inverse volatility weights
weights = ffn.calc_inv_vol_weights(returns)
```

### 3.2 Mean-Variance Optimization

Mean-variance optimization finds the portfolio weights that maximize the Sharpe ratio (mean return divided by standard deviation).

```python
# Calculate mean-variance weights
weights = ffn.calc_mean_var_weights(returns, weight_bounds=(0.0, 1.0), rf=0.0)
```

### 3.3 Equal Risk Contribution

Equal risk contribution (also known as risk parity) allocates weights so that each asset contributes equally to the total portfolio risk.

```python
# Calculate equal risk contribution weights
weights = ffn.calc_erc_weights(returns)
```

Sources: [ffn/core.py:1532-1788](), [tests/test_core.py:258-350]()

## 4. Data Transformation Functions

FFN provides several utility functions for transforming price and return data:

```mermaid
flowchart LR
    price["Price Series"] --> to_returns["to_returns()"]
    price --> to_log_returns["to_log_returns()"]
    price --> rebase["rebase()"]
    price --> to_drawdown_series["to_drawdown_series()"]
    
    returns["Returns Series"] --> to_price_index["to_price_index()"]
    
    to_returns --> |"(p1/p0) - 1"| arithmetic_returns["Arithmetic Returns"]
    to_log_returns --> |"ln(p1/p0)"| log_returns["Log Returns"]
    rebase --> |"normalize to\ninitial value"| price_index["Rebased Price"]
    to_drawdown_series --> |"calculate\ndrawdowns"| drawdowns["Drawdown Series"]
    to_price_index --> |"convert returns\nto price index"| prices_from_returns["Price Index"]
```

Sources: [ffn/core.py:1126-1235]()

Key transformation functions:

- **to_returns()**: Calculates simple arithmetic returns
- **to_log_returns()**: Calculates logarithmic returns
- **to_price_index()**: Converts returns to a price index
- **rebase()**: Rebases series to a given initial value
- **to_drawdown_series()**: Calculates drawdown series from prices

These functions are available as both standalone functions and as pandas extensions, allowing them to be called directly on Series and DataFrame objects:

```python
# As standalone functions
returns = ffn.to_returns(prices)

# As pandas extensions
returns = prices.to_returns()
```

Sources: [ffn/core.py:1126-1235](), [tests/test_core.py:73-183]()

## 5. Financial Metrics and Ratios

FFN calculates a wide range of financial metrics and ratios to evaluate investment performance:

```mermaid
flowchart TD
    subgraph "Return Metrics"
        total_return["Total Return"]
        cagr["CAGR"]
        period_returns["Period Returns
        - MTD/YTD
        - 1m/3m/6m
        - 1y/3y/5y/10y"]
    end
    
    subgraph "Risk Metrics"
        volatility["Volatility
        - Daily/Monthly/Yearly"]
        drawdowns["Drawdown Analysis
        - Max Drawdown
        - Avg Drawdown
        - Drawdown Length"]
        higher_moments["Higher Moments
        - Skewness
        - Kurtosis"]
    end
    
    subgraph "Performance Ratios"
        sharpe["Sharpe Ratio"]
        sortino["Sortino Ratio"]
        calmar["Calmar Ratio"]
        information["Information Ratio"]
    end
    
    calc_stats["calc_stats()"] --> total_return
    calc_stats --> cagr
    calc_stats --> period_returns
    calc_stats --> volatility
    calc_stats --> drawdowns
    calc_stats --> higher_moments
    calc_stats --> sharpe
    calc_stats --> sortino
    calc_stats --> calmar
    calc_stats --> information
```

Sources: [ffn/core.py:422-476](), [ffn/core.py:1180-1444]()

### 5.1 Return Metrics

- **Total Return**: Total percentage gain or loss over the entire period
- **CAGR (Compound Annual Growth Rate)**: Annualized return over the period
- **Period Returns**: Returns over specific periods (monthly, quarterly, yearly, etc.)

### 5.2 Risk Metrics

- **Volatility**: Standard deviation of returns (daily, monthly, yearly)
- **Drawdown Analysis**: Maximum drawdown, average drawdown, drawdown duration
- **Higher Moments**: Skewness and kurtosis of return distribution

### 5.3 Performance Ratios

- **Sharpe Ratio**: Excess return per unit of risk
- **Sortino Ratio**: Excess return per unit of downside risk
- **Calmar Ratio**: CAGR divided by maximum drawdown
- **Information Ratio**: Excess return relative to benchmark per unit of tracking error

Sources: [ffn/core.py:1347-1444](), [tests/test_core.py:361-687]()

## 6. Visualization Functions

Both `PerformanceStats` and `GroupStats` provide visualization methods for analyzing performance:

```mermaid
flowchart TD
    PS["PerformanceStats"] --> plot_ps["plot()
    Equity curve"]
    PS --> plot_hist_ps["plot_histogram()
    Return distribution"]
    
    GS["GroupStats"] --> plot_gs["plot()
    Multiple equity curves"]
    GS --> plot_scatter["plot_scatter_matrix()
    Return scatter matrix"]
    GS --> plot_corr["plot_correlation()
    Correlation heatmap"]
    GS --> plot_hist_gs["plot_histograms()
    Return histogram matrix"]
```

Sources: [ffn/core.py:636-684](), [ffn/core.py:1007-1066]()

Key visualization functions:

- **Equity curves**: Plot price series over time
- **Return distributions**: Histogram of returns with normal distribution overlay
- **Correlation analysis**: Heatmap of correlations between multiple series
- **Scatter matrices**: Scatter plot matrix of returns between multiple series

These visualization functions leverage matplotlib to generate insightful charts for analyzing financial performance.

Example usage:
```python
# Plot equity curve
stats.plot()

# Plot return histogram
stats.plot_histogram()

# Plot correlation heatmap
group_stats.plot_correlation()
```

Sources: [ffn/core.py:636-684](), [ffn/core.py:1007-1066]()

## 7. Calculation Workflow

The following diagram illustrates the typical workflow for performing financial analysis with ffn:

```mermaid
flowchart TD
    price_data["Price Data"] --> transform["Data Transformation
    - to_returns()
    - rebase()"]
    
    transform --> single["Single Series Analysis"]
    transform --> multiple["Multiple Series Analysis"]
    
    single --> ps["PerformanceStats
    - stats
    - display()
    - plot()"]
    
    multiple --> gs["GroupStats
    - stats
    - display()
    - plot_correlation()"]
    
    transform --> weights["Portfolio Weights
    - calc_inv_vol_weights()
    - calc_mean_var_weights()
    - calc_erc_weights()"]
    
    ps --> results_single["Analysis Results
    - Performance metrics
    - Risk metrics
    - Charts"]
    
    gs --> results_multiple["Comparison Results
    - Cross-sectional analysis
    - Correlation analysis
    - Charts"]
    
    weights --> portfolio["Optimized Portfolio
    - Asset allocation
    - Risk contribution"]
```

Sources: [ffn/core.py:35-1788]()

## Summary

The Core Financial Analysis system in ffn provides a comprehensive suite of tools for analyzing financial time series data:

1. **Performance measurement** through the `PerformanceStats` and `GroupStats` classes
2. **Portfolio optimization** with multiple weight calculation methods
3. **Financial metrics and ratios** for evaluating investment performance
4. **Data transformation utilities** for working with price and return data
5. **Visualization functions** for generating insightful charts

These components work together to enable sophisticated financial analysis in a user-friendly Python interface, making it suitable for both simple performance evaluation and complex portfolio optimization tasks.

---

