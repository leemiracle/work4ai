<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/alphalens · page 5 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [alphalens/performance.py](alphalens/performance.py)
- [alphalens/plotting.py](alphalens/plotting.py)
- [alphalens/tears.py](alphalens/tears.py)
- [alphalens/utils.py](alphalens/utils.py)

</details>



## Overview

This page documents the main functions and classes that make up the Alphalens API. Alphalens is a Python library for analyzing and evaluating alpha factors (predictive signals) in quantitative trading strategies. This reference covers the key functionality provided by each module.

For a general overview of Alphalens, see [Overview](#1). For details on installation, see [Installation and Setup](#2).

## Module Structure

```mermaid
graph TD
    subgraph "Alphalens API"
        U["utils.py"]
        P["performance.py"]
        PL["plotting.py"]
        T["tears.py"]
        
        U --> P
        U --> PL
        P --> PL
        P --> T
        PL --> T
    end
    
    U -->|"Data preparation\nand cleaning"| D["Clean factor data"]
    P -->|"Compute performance\nmetrics"| M["Performance metrics"]
    PL -->|"Create visualizations"| V["Plots and charts"]
    T -->|"Generate comprehensive\nreports"| R["Tear sheets"]
```

Sources: [alphalens/utils.py:1-842](), [alphalens/performance.py:1-1166](), [alphalens/plotting.py:1-934](), [alphalens/tears.py:1-733]()

## Utils Module API

The `utils` module provides functions for data preparation, cleaning, and basic data manipulation required for alpha factor analysis.

### Key Functions

#### `get_clean_factor_and_forward_returns()`

```python
get_clean_factor_and_forward_returns(factor, prices, groupby=None, 
                                    binning_by_group=False, quantiles=5, 
                                    bins=None, periods=(1, 5, 10), 
                                    filter_zscore=20, groupby_labels=None, 
                                    max_loss=0.35, zero_aware=False, 
                                    cumulative_returns=True)
```

Formats factor data, pricing data, and group mappings into a MultiIndex DataFrame suitable for Alphalens analysis.

**Parameters:**
- `factor`: Factor values MultiIndex Series (date, asset)
- `prices`: Asset pricing DataFrame
- `groupby`: Group mappings for assets
- `binning_by_group`: Whether to compute quantile buckets separately by group
- `quantiles`: Number of quantile buckets or custom quantile values
- `bins`: Number of equal-width bins or custom bin edges
- `periods`: Periods to compute forward returns
- `filter_zscore`: Removes outliers beyond specified z-score
- `groupby_labels`: Display names for groups
- `max_loss`: Maximum allowable data loss
- `zero_aware`: Whether to compute quantiles separately for positive/negative values
- `cumulative_returns`: Whether to compute cumulative or single-period returns

**Returns:**
- MultiIndex DataFrame with factor data, forward returns, quantile assignments, and optional group info

Sources: [alphalens/utils.py:665-841]()

#### `compute_forward_returns()`

```python
compute_forward_returns(factor, prices, periods=(1, 5, 10), 
                       filter_zscore=None, cumulative_returns=True)
```

Computes N-period forward returns for each asset in the factor data.

**Parameters:**
- `factor`: Factor values MultiIndex Series
- `prices`: Asset pricing DataFrame
- `periods`: Periods to compute forward returns
- `filter_zscore`: Removes outliers
- `cumulative_returns`: Whether to compute cumulative or single-period returns

**Returns:**
- DataFrame with forward returns columns

Sources: [alphalens/utils.py:216-343]()

#### `quantize_factor()`

```python
quantize_factor(factor_data, quantiles=5, bins=None, by_group=False, 
               no_raise=False, zero_aware=False)
```

Assigns quantile or bin labels to factor values.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `quantiles`: Number of quantile buckets or custom quantile values
- `bins`: Number of equal-width bins or custom bin edges
- `by_group`: Whether to compute quantiles separately for each group
- `no_raise`: Suppress exceptions
- `zero_aware`: Whether to compute quantiles separately for positive/negative values

**Returns:**
- Series with factor quantile/bin assignments

Sources: [alphalens/utils.py:84-170]()

## Performance Module API

The `performance` module provides functions for calculating various performance metrics for alpha factors.

### Information Coefficient Functions

#### `factor_information_coefficient()`

```python
factor_information_coefficient(factor_data, group_adjust=False, by_group=False)
```

Computes the Spearman Rank Correlation between factor values and forward returns.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `group_adjust`: Whether to demean returns by group
- `by_group`: Whether to compute IC separately by group

**Returns:**
- DataFrame with Information Coefficient values

Sources: [alphalens/performance.py:28-74]()

#### `mean_information_coefficient()`

```python
mean_information_coefficient(factor_data, group_adjust=False, 
                            by_group=False, by_time=None)
```

Computes mean IC values by specified groupings.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `group_adjust`: Whether to demean returns by group
- `by_group`: Whether to compute IC separately by group
- `by_time`: Time window for aggregation

**Returns:**
- DataFrame with mean IC values

Sources: [alphalens/performance.py:77-126]()

### Returns Analysis Functions

#### `mean_return_by_quantile()`

```python
mean_return_by_quantile(factor_data, by_date=False, by_group=False, 
                       demeaned=True, group_adjust=False)
```

Computes mean returns for factor quantiles.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `by_date`: Whether to compute returns separately by date
- `by_group`: Whether to compute returns separately by group
- `demeaned`: Whether to compute demeaned returns
- `group_adjust`: Whether to demean returns by group

**Returns:**
- Mean returns and standard error by quantile

Sources: [alphalens/performance.py:453-517]()

#### `factor_returns()`

```python
factor_returns(factor_data, demeaned=True, group_adjust=False, 
              equal_weight=False, by_asset=False)
```

Computes returns for a portfolio weighted by factor values.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `demeaned`: Whether to demean factor weights
- `group_adjust`: Whether to neutralize by group
- `equal_weight`: Whether to equal-weight positions
- `by_asset`: Whether to return asset-level returns

**Returns:**
- DataFrame with portfolio returns

Sources: [alphalens/performance.py:208-255]()

### Turnover Analysis Functions

#### `quantile_turnover()`

```python
quantile_turnover(quantile_factor, quantile, period=1)
```

Computes proportion of assets that moved into or out of a factor quantile.

**Parameters:**
- `quantile_factor`: Series with factor quantile assignments
- `quantile`: Quantile to analyze
- `period`: Number of periods over which to calculate turnover

**Returns:**
- Series with turnover values for the quantile

Sources: [alphalens/performance.py:568-598]()

#### `factor_rank_autocorrelation()`

```python
factor_rank_autocorrelation(factor_data, period=1)
```

Computes autocorrelation of factor ranks over time.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `period`: Periods to lag for autocorrelation calculation

**Returns:**
- Series with autocorrelation values

Sources: [alphalens/performance.py:601-639]()

### Portfolio Simulation Functions

#### `create_pyfolio_input()`

```python
create_pyfolio_input(factor_data, period, capital=None, long_short=True, 
                    group_neutral=False, equal_weight=False, quantiles=None, 
                    groups=None, benchmark_period='1D')
```

Creates portfolio performance data for analysis with Pyfolio.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `period`: Forward return period to use
- `capital`: Portfolio capital amount
- `long_short`: Whether to create a dollar-neutral portfolio
- `group_neutral`: Whether to create a group-neutral portfolio
- `equal_weight`: Whether to equal-weight positions
- `quantiles`: Specific quantiles to include
- `groups`: Specific groups to include
- `benchmark_period`: Period for benchmark returns

**Returns:**
- Returns, positions, and benchmark data for Pyfolio

Sources: [alphalens/performance.py:1008-1166]()

## Data Flow Process

```mermaid
flowchart TD
    F["Raw Factor Data"] --> U["utils.get_clean_factor_and_forward_returns()"]
    P["Asset Prices"] --> U
    G["Optional Group Data"] --> U
    
    U --> C["Clean Factor Data"]
    
    C --> IC["performance.factor_information_coefficient()"]
    C --> R["performance.mean_return_by_quantile()"]
    C --> FR["performance.factor_returns()"]
    C --> TO["performance.quantile_turnover()"]
    
    IC --> PIC["plotting.plot_ic_ts()"]
    R --> PR["plotting.plot_quantile_returns_bar()"]
    FR --> PFR["plotting.plot_cumulative_returns()"]
    TO --> PTO["plotting.plot_top_bottom_quantile_turnover()"]
    
    PIC & PR & PFR & PTO --> TF["tears.create_full_tear_sheet()"]
```

Sources: [alphalens/utils.py:665-841](), [alphalens/performance.py:28-1166](), [alphalens/plotting.py:133-933](), [alphalens/tears.py:488-527]()

## Plotting Module API

The `plotting` module provides functions for visualizing alpha factor performance.

### Plot Customization Functions

#### `customize()`

```python
@customize
def plot_function():
    ...
```

Decorator that sets plotting context and style during function call.

Sources: [alphalens/plotting.py:34-48]()

#### `plotting_context()`

```python
plotting_context(context='notebook', font_scale=1.5, rc=None)
```

Creates Alphalens default plotting style context.

**Parameters:**
- `context`: Seaborn context name
- `font_scale`: Font scaling factor
- `rc`: Config flags

**Returns:**
- Seaborn plotting context

Sources: [alphalens/plotting.py:51-92]()

### Visualization Functions

#### `plot_returns_table()`

```python
plot_returns_table(alpha_beta, mean_ret_quantile, mean_ret_spread_quantile)
```

Plots a table of returns analysis.

Sources: [alphalens/plotting.py:134-147]()

#### `plot_quantile_returns_bar()`

```python
plot_quantile_returns_bar(mean_ret_by_q, by_group=False, ylim_percentiles=None, ax=None)
```

Plots mean returns for factor quantiles.

Sources: [alphalens/plotting.py:341-409]()

#### `plot_cumulative_returns()`

```python
plot_cumulative_returns(factor_returns, period, freq=None, title=None, ax=None)
```

Plots cumulative returns of a factor-weighted portfolio.

Sources: [alphalens/plotting.py:714-757]()

#### `plot_information_table()`

```python
plot_information_table(ic_data)
```

Plots a table of information coefficient statistics.

Sources: [alphalens/plotting.py:166-179]()

## Tears Module API

The `tears` module provides functions for generating comprehensive factor analysis tear sheets.

### Tear Sheet Functions

#### `create_full_tear_sheet()`

```python
create_full_tear_sheet(factor_data, long_short=True, group_neutral=False, by_group=False)
```

Creates a comprehensive tear sheet for analyzing a factor.

**Parameters:**
- `factor_data`: Factor data DataFrame
- `long_short`: Whether to analyze as a long-short portfolio
- `group_neutral`: Whether to analyze as group-neutral
- `by_group`: Whether to display analysis by group

Sources: [alphalens/tears.py:488-527]()

#### `create_returns_tear_sheet()`

```python
create_returns_tear_sheet(factor_data, long_short=True, group_neutral=False, by_group=False)
```

Creates a tear sheet focused on returns analysis.

Sources: [alphalens/tears.py:178-345]()

#### `create_information_tear_sheet()`

```python
create_information_tear_sheet(factor_data, group_neutral=False, by_group=False)
```

Creates a tear sheet focused on information analysis.

Sources: [alphalens/tears.py:347-406]()

#### `create_turnover_tear_sheet()`

```python
create_turnover_tear_sheet(factor_data, turnover_periods=None)
```

Creates a tear sheet for turnover analysis.

Sources: [alphalens/tears.py:409-485]()

#### `create_summary_tear_sheet()`

```python
create_summary_tear_sheet(factor_data, long_short=True, group_neutral=False)
```

Creates a small summary tear sheet with key metrics.

Sources: [alphalens/tears.py:61-176]()

## Helper Classes

### `GridFigure`

```python
class GridFigure(object)
```

Helper class for creating grid plots in tear sheets.

**Methods:**
- `__init__(rows, cols)`: Initialize with grid dimensions
- `next_row()`: Get the next row for plotting
- `next_cell()`: Get the next cell for plotting
- `close()`: Close the figure

Sources: [alphalens/tears.py:26-59]()

## Common Parameter Patterns

Many functions in Alphalens share common parameters:

| Parameter | Description |
|-----------|-------------|
| `factor_data` | MultiIndex DataFrame containing factor values, forward returns, quantile assignments |
| `long_short` | Whether to analyze as a dollar-neutral long-short portfolio |
| `group_neutral` | Whether to analyze with group neutralization |
| `by_group` | Whether to compute metrics separately for each group |
| `periods` | Forward return periods to analyze (e.g., '1D', '5D', '10D') |
| `quantiles` | Number of equal-sized quantile buckets or custom quantile values |
| `bins` | Number of equal-width bins or custom bin edges |

Sources: [alphalens/utils.py:665-841](), [alphalens/performance.py:28-1166](), [alphalens/tears.py:488-527]()

## Tear Sheet Generation Process

```mermaid
flowchart TD
    F["Clean Factor Data"] --> TS["tears.py"]
    
    TS --> RT["create_returns_tear_sheet()"]
    TS --> IT["create_information_tear_sheet()"] 
    TS --> TT["create_turnover_tear_sheet()"]
    
    RT --> QS["Plot Quantile Statistics"]
    RT --> CR["Plot Cumulative Returns"]
    RT --> QR["Plot Quantile Returns"]
    
    IT --> IC["Plot Information Coefficient"]
    IT --> ICH["Plot IC Histograms"]
    IT --> ICM["Plot Monthly IC Heatmap"]
    
    TT --> AT["Plot Autocorrelation"]
    TT --> QT["Plot Quantile Turnover"]
    
    QS & CR & QR & IC & ICH & ICM & AT & QT --> FT["create_full_tear_sheet()"]
```

Sources: [alphalens/tears.py:61-733]()

## Example Usage

The typical workflow using the Alphalens API follows these steps:

1. Prepare factor and price data
2. Use `get_clean_factor_and_forward_returns()` to create analysis data
3. Either:
   - Call individual performance and plotting functions to analyze specific aspects
   - Use one of the tear sheet functions to generate comprehensive reports

```python
# Example workflow (pseudocode)
factor_data = alphalens.utils.get_clean_factor_and_forward_returns(
    factor=factor_values,
    prices=asset_prices,
    periods=(1, 5, 10),
    quantiles=5
)

# For comprehensive analysis
alphalens.tears.create_full_tear_sheet(factor_data)

# For specific metrics
ic = alphalens.performance.factor_information_coefficient(factor_data)
alphalens.plotting.plot_ic_ts(ic)
```

Sources: [alphalens/utils.py:665-841](), [alphalens/tears.py:488-527]()

---

