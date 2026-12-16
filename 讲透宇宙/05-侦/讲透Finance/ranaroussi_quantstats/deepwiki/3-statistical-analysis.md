<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/quantstats · page 3 Statistical Analysis · fetched 2026-11-12 -->

# Statistical Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quantstats/stats.py](quantstats/stats.py)
- [quantstats/utils.py](quantstats/utils.py)

</details>



The Statistical Analysis system is the computational core of QuantStats, providing comprehensive measurement and evaluation of investment performance. This page describes the statistical functions and metrics available in the `stats` module, which forms the foundation for portfolio analytics within the library.

For detailed information on specific types of metrics, see [Performance Metrics](#3.1), [Risk Metrics](#3.2), and [Benchmark Comparison](#3.3).

## Overview of Statistical Functionality

The `stats` module offers a diverse range of financial analytics functions, from basic return calculations to sophisticated risk-adjusted performance measures. These functions enable quantitative analysis of investment strategies, portfolio performance assessment, and risk evaluation.

```mermaid
flowchart TD
    subgraph "Statistical Analysis System"
        direction TB
        Input["Input Data<br>Returns/Prices"] --> Utils["Data Preparation<br>(utils module)"]
        Utils --> Stats["Stats Module<br>(stats.py)"]
        Stats --> Output["Performance Metrics<br>Risk Analysis<br>Benchmark Comparison"]
        
        subgraph "Stats Module Categories"
            BasicStats["Basic Statistics"] 
            PerformanceMetrics["Performance Metrics"]
            RiskMetrics["Risk Metrics"]
            BenchmarkComp["Benchmark Comparison"]
        end
        
        Stats --- BasicStats
        Stats --- PerformanceMetrics
        Stats --- RiskMetrics
        Stats --- BenchmarkComp
    end
    
    Output --> Reports["Reports Generation<br>(reports module)"]
```

Sources: [quantstats/stats.py:30-1084]()

## Statistical Categories

The statistical analysis functionality is organized into several major categories:

### Basic Statistics

These functions provide fundamental statistical operations on return data, including:

- **Cumulative and Compound Returns**: Functions to calculate compounded returns over various time periods
- **Return Distribution Analysis**: Calculating metrics like skewness, kurtosis, and outliers
- **Exposure Analysis**: Measuring market exposure time

```mermaid
classDiagram
    class "Basic Statistics" {
        compsum() : Calculate rolling compounded returns
        comp() : Calculate total compounded returns
        distribution() : Analyze return distributions
        expected_return() : Calculate expected return
        geometric_mean() : Get geometric mean of returns
        skew() : Measure asymmetry of returns
        kurtosis() : Measure peakedness of returns
    }
```

Sources: [quantstats/stats.py:33-86](), [quantstats/stats.py:547-564]()

### Performance Metrics

These functions evaluate investment performance through various metrics:

- **Return Analysis**: Functions like `win_rate`, `avg_return`, `best`, `worst`
- **Consistency Measures**: Tracking consecutive wins and losses
- **Annualized Performance**: CAGR (Compound Annual Growth Rate)

| Metric | Description | Function |
|--------|-------------|----------|
| Win Rate | Percentage of positive returns | `win_rate()` |
| CAGR | Compound Annual Growth Rate | `cagr()` |
| Avg Return | Average return per period | `avg_return()` |
| Avg Win | Average winning return | `avg_win()` |
| Avg Loss | Average losing return | `avg_loss()` |
| Consecutive Wins | Maximum consecutive winning periods | `consecutive_wins()` |
| Consecutive Losses | Maximum consecutive losing periods | `consecutive_losses()` |

Sources: [quantstats/stats.py:119-223](), [quantstats/stats.py:510-532]()

### Risk Metrics

These functions assess investment risk through various measures:

- **Volatility**: Standard deviation of returns
- **Drawdown Analysis**: Maximum drawdown and drawdown details
- **Value at Risk**: VaR and Conditional VaR (Expected Shortfall)
- **Risk Ratios**: Sharpe, Sortino, Calmar, etc.

| Metric | Description | Function |
|--------|-------------|----------|
| Volatility | Standard deviation of returns | `volatility()` |
| Max Drawdown | Maximum peak-to-trough decline | `max_drawdown()` |
| Sharpe Ratio | Risk-adjusted return | `sharpe()` |
| Sortino Ratio | Downside risk-adjusted return | `sortino()` |
| Calmar Ratio | Return / Max Drawdown | `calmar()` |
| VaR | Value at Risk | `value_at_risk()` |
| CVaR | Conditional Value at Risk | `conditional_value_at_risk()` |
| Ulcer Index | Downside risk measurement | `ulcer_index()` |

Sources: [quantstats/stats.py:226-362](), [quantstats/stats.py:576-587](), [quantstats/stats.py:621-661](), [quantstats/stats.py:764-768]()

### Benchmark Comparison

These functions compare strategy performance against benchmarks:

- **Alpha/Beta**: Measures of risk-adjusted outperformance
- **Information Ratio**: Excess return per unit of risk
- **R-Squared**: Measure of correlation with benchmark

```mermaid
flowchart LR
    Returns["Returns Data"] --> Comparison["Benchmark Comparison Functions"]
    Benchmark["Benchmark Data"] --> Comparison
    
    Comparison --> Alpha["Alpha<br>Excess Return"]
    Comparison --> Beta["Beta<br>Market Sensitivity"]
    Comparison --> InfoRatio["Information Ratio<br>Risk-Adjusted Excess Return"]
    Comparison --> R2["R-Squared<br>Correlation Measure"]
    
    subgraph "Key Functions"
        greeks["greeks()"]
        information_ratio["information_ratio()"]
        r_squared["r_squared()"]
        compare["compare()"]
    end
```

Sources: [quantstats/stats.py:883-1005]()

## Function Organization

The statistical functions in QuantStats are organized to handle different levels of analysis and metric calculation. Many functions offer convenience parameters to prepare return data, handle compounding, and support both series and dataframe inputs.

```mermaid
graph TD
    subgraph "Function Structure"
        Raw["Raw Data Input<br>Prices/Returns"]
        Prep["Data Preparation<br>prepare_returns=True"]
        Calc["Metric Calculation"]
        Format["Result Formatting"]
        Output["Return Value"]
        
        Raw --> Prep
        Prep --> Calc
        Calc --> Format
        Format --> Output
    end
    
    subgraph "Common Parameters"
        direction LR
        RF["Risk-Free Rate<br>rf=0.0"]
        Periods["Time Periods<br>periods=252"]
        Compound["Compounding<br>compounded=True"]
        Prepare["Auto Preparation<br>prepare_returns=True"]
    end
```

Sources: [quantstats/stats.py:33-1084]()

## Key Metrics Deep Dive

### Performance Evaluation Metrics

The QuantStats library provides a rich set of performance metrics to evaluate investment strategies:

1. **Return-Based Metrics**:
   - `cagr()`: Calculates the Compound Annual Growth Rate
   - `expected_return()`: Calculates expected return based on geometric mean
   - `win_rate()`: Calculates the percentage of winning periods

2. **Risk-Adjusted Performance Metrics**:
   - `sharpe()`: Calculates the Sharpe ratio (return / volatility)
   - `sortino()`: Calculates the Sortino ratio (return / downside deviation)
   - `calmar()`: Calculates the Calmar ratio (return / maximum drawdown)
   - `omega()`: Determines the probability-weighted ratio of gains vs losses

3. **Risk Metrics**:
   - `volatility()`: Calculates standard deviation of returns
   - `max_drawdown()`: Calculates maximum peak-to-trough decline
   - `value_at_risk()`: Calculates potential loss at a given confidence level
   - `conditional_value_at_risk()`: Calculates expected loss in the worst cases

4. **Benchmark Comparison Metrics**:
   - `greeks()`: Calculates alpha (excess return) and beta (market sensitivity)
   - `information_ratio()`: Measures excess return per unit of tracking risk
   - `r_squared()`: Measures how well the strategy correlates with benchmark

Sources: [quantstats/stats.py:119-223](), [quantstats/stats.py:226-362](), [quantstats/stats.py:576-661](), [quantstats/stats.py:764-768](), [quantstats/stats.py:883-1005]()

## Implementation Details

Most statistical functions follow a consistent pattern:

1. Accept returns data (Series or DataFrame)
2. Optionally prepare the returns (normalize, handle nulls)
3. Calculate the specific metric
4. Format and return the result

Many functions have optional parameters:
- `prepare_returns`: Whether to automatically prepare the input data
- `compounded`: Whether to use compounded returns for calculation
- `periods`: Number of periods per year (252 for daily trading days, 12 for monthly)
- `rf`: Risk-free rate for risk-adjusted metrics

Most metrics support both individual Series analysis and DataFrame analysis (processing multiple strategies simultaneously).

Sources: [quantstats/stats.py:33-1084]()

## Data Flow Through the Statistical System

```mermaid
flowchart TD
    InputData["Input Returns/Prices Data"] --> PrepUtils["Utils Preparation Functions<br>_prepare_returns()<br>_prepare_prices()"]
    
    PrepUtils --> BasicStats["Basic Statistics<br>comp()<br>distribution()<br>skew()<br>kurtosis()"]
    PrepUtils --> PerfMetrics["Performance Metrics<br>win_rate()<br>cagr()<br>avg_return()"]
    PrepUtils --> RiskMetrics["Risk Metrics<br>volatility()<br>max_drawdown()<br>value_at_risk()"]
    
    Benchmark["Benchmark Data"] --> BenchPrep["Benchmark Preparation<br>_prepare_benchmark()"]
    BenchPrep --> CompMetrics["Comparison Metrics<br>information_ratio()<br>greeks()<br>r_squared()"]
    
    BasicStats --> ReportingMetrics["Report-Ready Metrics"]
    PerfMetrics --> ReportingMetrics
    RiskMetrics --> ReportingMetrics
    CompMetrics --> ReportingMetrics
    
    ReportingMetrics --> ReportsModule["Reports Module"]
```

Sources: [quantstats/stats.py:33-1084]()

## Usage Patterns

The statistical functions can be used in several ways:

1. **Direct function calls**:
   ```python
   import quantstats as qs
   sharpe = qs.stats.sharpe(returns_series)
   ```

2. **Through pandas extensions** (after calling `qs.extend_pandas()`):
   ```python
   import quantstats as qs
   qs.extend_pandas()
   sharpe = returns_series.sharpe()
   ```

3. **Via the reports module**:
   ```python
   import quantstats as qs
   qs.reports.metrics(returns_series, benchmark_series)
   ```

The statistical functions form the computational foundation of QuantStats, providing the metrics that power the visualization and reporting components of the library.

Sources: [quantstats/stats.py:33-1084]()

---

