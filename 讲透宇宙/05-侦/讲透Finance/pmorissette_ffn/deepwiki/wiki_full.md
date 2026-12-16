# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [ffn/__init__.py](ffn/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive introduction to FFN (Financial Functions for Python), a library designed for quantitative finance analysis. FFN offers a wide range of utilities for financial data retrieval, performance evaluation, portfolio optimization, and visualization built on top of established scientific Python libraries.

## Purpose and Scope

FFN serves as a toolkit for financial analysts, quants, and data scientists working with financial time series data. It provides functions for:

- Retrieving financial data from external sources
- Calculating performance metrics and risk ratios
- Analyzing portfolio performance
- Optimizing portfolio weights
- Visualizing financial data

For installation instructions and basic usage examples, see [Installation and Getting Started](#1.1). For detailed information about specific analysis capabilities, see [Core Financial Analysis](#2).

## System Architecture

FFN is structured around a set of core modules that provide different aspects of financial analysis functionality:

```mermaid
graph TD
    subgraph "FFN Package"
        Init["__init__.py - Package Interface"]
        Core["core.py - Performance Stats & Analysis"]
        Data["data.py - Data Retrieval"]
        Utils["utils.py - Utility Functions"]
    end
    
    subgraph "External Dependencies"
        pandas["pandas - Data structures & analysis"]
        numpy["numpy - Numerical computing"]
        scipy["scipy - Statistical functions"]
        matplotlib["matplotlib - Visualization"]
        yfinance["yfinance - Yahoo Finance API"]
        tabulate["tabulate - Pretty-print tabular data"]
        sklearn["scikit-learn - Machine learning tools"]
    end
    
    Init --> Core
    Init --> Data
    Core --> Utils
    Data --> Utils
    
    Core --> pandas
    Core --> numpy
    Core --> scipy
    Core --> matplotlib
    Core --> tabulate
    Core --> sklearn
    Data --> yfinance
    Data --> pandas
```

Sources: [ffn/__init__.py](), [pyproject.toml:39-48]()

## Core Modules

FFN comprises several key modules, each with specific responsibilities:

1. **core.py**: Contains the primary financial analysis functionality, including the `PerformanceStats` and `GroupStats` classes for calculating financial metrics
2. **data.py**: Provides data retrieval capabilities, primarily through the `get()` function
3. **utils.py**: Houses utility functions for data manipulation and formatting
4. **__init__.py**: Exports the public API and extends pandas functionality

The package follows a modular design where each component handles a specific aspect of financial analysis. The `__init__.py` file imports and exposes functionality from these modules, making them available at the top level of the package.

Sources: [ffn/__init__.py:1-5](), [pyproject.toml:39-48]()

## Key Classes and Functions

FFN's functionality is primarily exposed through these key components:

```mermaid
classDiagram
    class PerformanceStats {
        +returns: DataFrame
        +calc_stats()
        +display()
        +plot()
        +to_drawdown_series()
        +calc_cagr()
        +calc_risk_return_ratio()
        +calc_sharpe()
        +calc_sortino()
        +calc_calmar()
    }
    
    class GroupStats {
        +prices: DataFrame
        +returns: DataFrame
        +calc_stats()
        +display()
        +plot()
        +plot_correlation()
        +plot_scatter_matrix()
    }
    
    class get {
        +symbols: str
        +provider: str
        +start: date
        +end: date
        +return: DataFrame
    }
    
    class DataTransformation {
        +to_returns()
        +to_log_returns()
        +to_price_index()
        +rebase()
        +to_drawdown_series()
        +to_monthly()
    }
    
    class PortfolioOptimization {
        +calc_mean_var_weights()
        +calc_equal_weights()
        +calc_min_var_weights()
        +calc_erc_weights()
        +calc_inv_vol_weights()
    }
    
    PerformanceStats <-- GroupStats
    DataTransformation --> PerformanceStats
    get --> DataTransformation
    PerformanceStats --> PortfolioOptimization
```

Sources: [README.md:14-31](), [pyproject.toml:39-48]()

## Data Flow

The typical workflow when using FFN involves these steps:

```mermaid
flowchart LR
    A["User Code"] -->|"ffn.get('aapl,msft')"| B["Data Retrieval"]
    B -->|"yfinance API"| C["External Data Source"]
    C -->|"Price Data"| D["Pandas DataFrame"]
    D -->|"to_returns()"| E["Returns Data"]
    E -->|"calc_stats()"| F["PerformanceStats/GroupStats"]
    F -->|"display()"| G["Performance Metrics Table"]
    F -->|"plot()"| H["Charts & Visualizations"]
    E -->|"calc_*_weights()"| I["Portfolio Weights"]
```

Sources: [README.md:21-31]()

## Extensions to pandas

FFN extends pandas with additional financial functions by adding methods to DataFrame and Series objects. This enables a fluent API design where financial transformations can be chained together in a readable manner:

```python
# Example of the fluent API design
returns = ffn.get('aapl,msft,c,gs,ge', start='2010-01-01').to_returns().dropna()
returns.calc_mean_var_weights().as_format('.2%')
```

The extension is performed when the package is imported through the `extend_pandas()` function call in `__init__.py`.

Sources: [ffn/__init__.py:5](), [README.md:21-31]()

## Dependencies

FFN builds upon several established Python libraries:

| Library | Purpose |
|---------|---------|
| pandas | Data structures and analysis tools |
| numpy | Numerical computing |
| scipy | Statistical functions |
| matplotlib | Visualization and plotting |
| scikit-learn | Machine learning algorithms used for optimization |
| yfinance | Yahoo Finance data retrieval |
| tabulate | Formatted text table output |

These dependencies enable FFN to provide sophisticated financial analysis capabilities without reinventing fundamental data handling and mathematical operations.

Sources: [pyproject.toml:39-48]()

## Integration with Other Projects

FFN serves as a foundation for other financial tools. Notably, it's used by [bt](https://github.com/pmorissette/bt), a backtesting framework that builds on FFN's functionality to provide comprehensive strategy testing capabilities.

Sources: [README.md:11-12]()

## License and Development Status

FFN is released under the MIT License, making it freely available for both personal and commercial use. The project is currently in beta status (Development Status :: 4 - Beta) and is actively maintained.

Sources: [LICENSE](), [pyproject.toml:27-38]()

---

This overview provides a foundation for understanding FFN's architecture and capabilities. For more specific information about individual components, refer to the relevant detailed documentation pages.

---

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/source/_themes/klink/klink/__init__.py](docs/source/_themes/klink/klink/__init__.py)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/quickstart.ipynb](docs/source/quickstart.ipynb)

</details>



This page guides you through installing the ffn (Financial Functions for Python) library and provides basic examples to get you started. For more advanced usage and detailed API documentation, see [Core Financial Analysis](#2).

## Purpose and Scope

The ffn library is a Python package that provides tools for quantitative finance, including performance measurement, evaluation, and data visualization. This guide covers:

1. Installing ffn through different methods
2. Basic library setup
3. First steps with data retrieval and manipulation
4. Simple performance analysis examples

## Installation Options

There are two primary methods to install ffn:

### Using pip

The easiest way to install ffn is from the Python Package Index (PyPI) using pip:

```bash
pip install ffn
```

Sources: [README.md:35-41](), [docs/source/install.rst:5-11]()

### Using conda

ffn is also available on Conda Forge, and can be installed via:

```bash
conda install ffn --channel conda-forge
```

Sources: [docs/source/install.rst:14-19]()

### System Requirements

- Python >= 3.7
- ffn has many dependencies, so it's recommended to install the Anaconda Scientific Python Distribution which comes with many required packages pre-installed

Sources: [README.md:43](), [docs/source/install.rst:12-13](), [docs/source/install.rst:21]()

## Installation Flow Diagram

```mermaid
flowchart TD
    Start["Start Installation"] --> Decision{"Choose Installation Method"}
    Decision -->|"Option 1"| Pip["Install with pip"]
    Decision -->|"Option 2"| Conda["Install with conda"]
    
    Pip --> RunPip["pip install ffn"]
    Conda --> RunConda["conda install ffn --channel conda-forge"]
    
    RunPip --> CheckInstall["Verify Installation"]
    RunConda --> CheckInstall
    
    CheckInstall --> ImportFFN["Import ffn in Python"]
    ImportFFN --> End["Installation Complete"]
    
    style Start fill:white,stroke:black
    style End fill:white,stroke:black
```

Sources: [README.md:35-41](), [docs/source/install.rst:5-19]()

## Getting Started

### Importing the Library

Start by importing the ffn library in your Python script or notebook:

```python
import ffn
```

Sources: [docs/source/quickstart.ipynb:9](), [README.md:22]()

### Basic Data Retrieval

The main method for data retrieval is the `get` function. This function downloads financial data and returns it as a pandas DataFrame:

```python
# Get historical price data for multiple securities
data = ffn.get('agg,hyg,spy,eem,efa', start='2010-01-01', end='2014-01-01')
print(data.head())
```

Sources: [docs/source/quickstart.ipynb:56-57](), [README.md:23]()

You can also specify specific fields for each ticker using the format `{ticker}:{field}`:

```python
# Get Open, High, Low, Close prices for Apple
apple_data = ffn.get('aapl:Open,aapl:High,aapl:Low,aapl:Close', 
                     start='2010-01-01', end='2014-01-01')
print(apple_data.head())
```

Sources: [docs/source/quickstart.ipynb:87]()

### Basic Data Flow

```mermaid
flowchart LR
    Import["Import ffn"] --> Retrieve["Retrieve Data\nffn.get()"]
    Retrieve --> Transform["Transform Data\ne.g., to_returns()"]
    Transform --> Analyze["Analyze Performance\ne.g., calc_stats()"]
    Analyze --> Visualize["Visualize Results\ne.g., plot()"]
    
    style Import fill:white,stroke:black
    style Retrieve fill:white,stroke:black
    style Transform fill:white,stroke:black
    style Analyze fill:white,stroke:black
    style Visualize fill:white,stroke:black
```

Sources: [docs/source/quickstart.ipynb](), [README.md:22-31]()

### Data Transformation

After retrieving data, you can transform it for analysis. For example, to calculate returns:

```python
# Convert prices to log returns
returns = data.to_log_returns().dropna()
print(returns.head())
```

Sources: [docs/source/quickstart.ipynb:155-156](), [README.md:23]()

### Simple Analysis Example

Calculate mean-variance optimal weights for a portfolio:

```python
# Calculate mean-variance portfolio weights
weights = returns.calc_mean_var_weights()
print(weights.as_format('.2%'))
```

Output example:
```
aapl    62.54%
c       -0.00%
ge      36.19%
gs      -0.00%
msft     1.26%
dtype: object
```

Sources: [README.md:23-31]()

## Core Components and Functionality

The following diagram shows the main components of ffn that you'll interact with when getting started:

```mermaid
graph TD
    User["User Code"] --> ffn["ffn Package"]
    
    ffn --> DataRetrieval["Data Retrieval\nffn.get()"]
    ffn --> DataTransform["Data Transformation\nto_returns(), to_log_returns(),\nrebase(), etc."]
    ffn --> Analysis["Performance Analysis\ncalc_stats(), calc_mean_var_weights(),\netc."]
    ffn --> Visualization["Data Visualization\nplot_correlation(), plot_histograms(),\netc."]
    
    DataRetrieval --> DataFrame["pandas DataFrame"]
    DataFrame --> DataTransform
    DataTransform --> Analysis
    Analysis --> PerformanceStats["PerformanceStats\nand GroupStats objects"]
    PerformanceStats --> Visualization
    
    style User fill:white,stroke:black
    style ffn fill:white,stroke:black
    style DataRetrieval fill:white,stroke:black
    style DataTransform fill:white,stroke:black
    style Analysis fill:white,stroke:black
    style Visualization fill:white,stroke:black
    style DataFrame fill:white,stroke:black
    style PerformanceStats fill:white,stroke:black
```

Sources: [README.md:16-19]()

## Important Note on Pandas Integration

Upon importing, ffn modifies the `pandas.core.base.PandasObject` to provide additional functionality to pandas objects, including DataFrames. This means that after importing ffn, your pandas DataFrames will have additional methods available.

Sources: [docs/source/quickstart.ipynb:24-33]()

## Next Steps

After getting familiar with the basic functionality of ffn, you can explore more advanced features:

1. [Core Financial Analysis](#2) - Learn about PerformanceStats and GroupStats classes
2. [Portfolio Weight Calculations](#2.3) - Explore different portfolio optimization methods
3. [Financial Metrics and Ratios](#2.4) - Understand the various financial metrics calculated by ffn
4. [Visualization Functions](#2.5) - Discover advanced plotting capabilities

For complete API documentation, visit the [official ffn documentation](http://pmorissette.github.io/ffn).

Sources: [README.md:45-50]()

---

# Page: Core Financial Analysis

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

# Page: PerformanceStats

# PerformanceStats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/intro.ipynb](docs/source/intro.ipynb)
- [ffn/core.py](ffn/core.py)
- [tests/test_core.py](tests/test_core.py)

</details>



The `PerformanceStats` class is a core component of the ffn library that provides comprehensive performance evaluation for financial price series. It calculates a wide range of descriptive statistics and performance metrics, enabling detailed analysis of investment returns, risk, and other financial characteristics.

For comparing multiple price series, see [GroupStats](#2.2), which extends the functionality to handle multiple securities simultaneously.

## Overview

`PerformanceStats` takes a price series (such as stock prices) and automatically calculates numerous financial metrics including returns, volatility, drawdowns, Sharpe ratios, and more. It provides methods for displaying these statistics in tabular format and visualizing them through various plots.

```mermaid
graph TD
    subgraph "PerformanceStats Class"
        PS["PerformanceStats"] --> Input["Input: Price Series"]
        PS --> Parameters["Parameters:<br>- rf (risk-free rate)<br>- annualization_factor"]
        PS --> Stats["Calculated Statistics:<br>- Returns<br>- Risk Metrics<br>- Ratios<br>- Drawdowns"]
        PS --> Display["Display Methods:<br>- display()<br>- display_monthly_returns()<br>- display_lookback_returns()"]
        PS --> Plots["Plotting Methods:<br>- plot()<br>- plot_histogram()"]
    end
    
    Input --> Prices["self.prices"]
    Prices --> DailyPrices["self.daily_prices"]
    Prices --> MonthlyPrices["self.monthly_prices"] 
    Prices --> YearlyPrices["self.yearly_prices"]
    
    DailyPrices --> Returns["self.returns"]
    Returns --> Calculations["Performance Calculations"]
    Calculations --> ResultStats["self.stats"]
    Calculations --> ReturnTable["self.return_table"]
    Calculations --> LookbackReturns["self.lookback_returns"]
```

Sources: [ffn/core.py:35-767]()

## Class Structure

The `PerformanceStats` class is implemented as follows:

```mermaid
classDiagram
    class PerformanceStats {
        +prices: Series
        +name: str
        +rf: float/Series
        +annualization_factor: int
        +daily_prices: Series
        +monthly_prices: Series
        +yearly_prices: Series
        +returns: Series
        +stats: Series
        +return_table: DataFrame
        +lookback_returns: Series
        +__init__(prices, rf, annualization_factor)
        +_update(obj)
        +_calculate(obj)
        +_stats()
        +set_date_range(start, end)
        +set_riskfree_rate(rf)
        +display()
        +display_monthly_returns()
        +display_lookback_returns()
        +plot(freq, figsize, title, logy)
        +plot_histogram(freq, figsize, title, bins)
        +_get_series(freq)
        +_create_stats_series()
        +to_csv(sep, path)
    }
```

Sources: [ffn/core.py:35-767]()

## Initialization and Parameters

### Basic Initialization

The `PerformanceStats` class is initialized with a price series and optional parameters:

```python
stats = ffn.PerformanceStats(prices, rf=0.0, annualization_factor=None)
```

Where:
- `prices` (Series): A pandas Series containing price data with a datetime index
- `rf` (float or Series): Risk-free rate used in various calculations (default: 0.0)
- `annualization_factor` (int): Factor used to annualize returns (default: 252 trading days)

When initialized, the class automatically calculates all statistics based on the input price series.

Sources: [ffn/core.py:59-69](), [ffn/core.py:1182-1195]()

### Risk-Free Rate Configuration

The risk-free rate can be set after initialization using:

```python
stats.set_riskfree_rate(0.02)  # Set annual risk-free rate to 2%
```

This will recalculate all performance metrics using the new risk-free rate.

Sources: [ffn/core.py:71-83]()

### Date Range Adjustment

You can update the date range for analysis:

```python
stats.set_date_range(start='2020-01-01', end='2020-12-31')
```

This will recalculate all statistics based on the new date range.

Sources: [ffn/core.py:480-493]()

## Calculated Metrics

The `PerformanceStats` class calculates a comprehensive set of performance metrics across different time periods (daily, monthly, yearly). These are stored in the `stats` property as a pandas Series.

### Return Metrics

| Category | Metrics |
|----------|---------|
| Total Return | Overall price appreciation from start to end |
| Periodic Returns | Daily, monthly, yearly mean returns (annualized) |
| Time-based Returns | MTD, 3m, 6m, YTD, 1Y, 3Y, 5Y, 10Y, since inception |
| Best/Worst Periods | Best/worst day, month, year |
| Up/Down Stats | Average up/down month, win year percentage |

Sources: [ffn/core.py:128-176](), [ffn/core.py:422-475]()

### Risk Metrics

| Category | Metrics |
|----------|---------|
| Volatility | Daily, monthly, yearly volatility (annualized) |
| Drawdown | Maximum drawdown, average drawdown, drawdown details |
| Higher Moments | Skewness and kurtosis (daily, monthly, yearly) |

Sources: [ffn/core.py:142-144](), [ffn/core.py:238-244]()

### Performance Ratios

| Ratio | Description |
|-------|-------------|
| Sharpe Ratio | Risk-adjusted return (daily, monthly, yearly) |
| Sortino Ratio | Downside risk-adjusted return (daily, monthly, yearly) |
| Calmar Ratio | Return divided by maximum drawdown |

Sources: [ffn/core.py:224-232](), [ffn/core.py:249-250]()

### Return Table

The class generates a monthly return table in the `return_table` property, showing returns for each month with YTD figures for every year.

Sources: [ffn/core.py:91-108](), [ffn/core.py:292-320]()

### Lookback Returns

The `lookback_returns` property contains returns for different lookback periods (MTD, 3m, 6m, YTD, 1Y, 3Y, 5Y, 10Y, since inception).

Sources: [ffn/core.py:110-124]()

## Display Methods

### Summary Statistics Display

The `display()` method outputs a formatted summary of key statistics:

```python
stats.display()
```

This shows:
- Summary: Total Return, Sharpe, CAGR, Max Drawdown
- Annualized Returns: mtd, 3m, 6m, ytd, 1y, 3y, 5y, 10y, inception
- Periodic Stats: sharpe, mean, vol, skew, kurt, best, worst (daily, monthly, yearly)
- Drawdowns: max, avg, # days
- Misc: avg up/down month, up year %, 12m up %

Sources: [ffn/core.py:495-594]()

### Monthly Returns Display

```python
stats.display_monthly_returns()
```

Shows a table of monthly returns with YTD figures for each year.

Sources: [ffn/core.py:596-622]()

### Lookback Returns Display

```python
stats.display_lookback_returns()
```

Displays the current lookback returns (mtd, 3m, 6m, ytd, 1y, 3y, 5y, 10y, inception).

Sources: [ffn/core.py:624-628]()

## Visualization Methods

### Price Series Plot

```python
stats.plot(freq=None, figsize=(15, 5), title=None, logy=False)
```

Plots the price series with optional parameters:
- `freq`: Data frequency to display (e.g., 'D' for daily, 'M' for monthly)
- `figsize`: Size of the figure
- `title`: Custom title
- `logy`: Whether to use a logarithmic scale for the y-axis

Sources: [ffn/core.py:636-652]()

### Return Histogram

```python
stats.plot_histogram(freq=None, figsize=(15, 5), title=None, bins=20)
```

Plots a histogram of returns for the given frequency.

Sources: [ffn/core.py:654-683]()

## Data Extraction Methods

### Export to CSV

```python
stats.to_csv(sep=',', path=None)
```

Returns a CSV string with formatted statistics. If `path` is provided, saves to a file.

Sources: [ffn/core.py:716-765]()

## Internal Calculation Flow

The following diagram shows how calculations are performed internally:

```mermaid
flowchart TD
    A["__init__(prices, rf, annualization_factor)"] --> B["_update(prices)"]
    B --> C["_calculate(prices)"]
    C --> D1["Calculate daily stats"]
    C --> D2["Calculate monthly stats"]
    C --> D3["Calculate yearly stats"]
    C --> D4["Calculate drawdowns"]
    D1 --> E1["daily_mean, daily_vol, daily_sharpe, etc."]
    D2 --> E2["monthly_mean, monthly_vol, monthly_sharpe, etc."]
    D3 --> E3["yearly_mean, yearly_vol, yearly_sharpe, etc."]
    D4 --> E4["max_drawdown, avg_drawdown, etc."]
    B --> F["Create return_table"]
    B --> G["Create lookback_returns"]
    B --> H["Create stats Series"]
    F --> I["self.return_table"]
    G --> J["self.lookback_returns"]
    H --> K["self.stats"]
```

Sources: [ffn/core.py:85-126](), [ffn/core.py:128-420]()

## Integration with Other ffn Components

The `PerformanceStats` class is a foundational component in the ffn library. Here's how it relates to other parts:

```mermaid
flowchart TD
    subgraph "Core Components"
        PC["Price Data"] --> PS["PerformanceStats"]
        PS --> GS["GroupStats"]
        PC --> RFns["Return Functions<br>to_returns()<br>to_log_returns()"]
        PC --> DDfns["Drawdown Functions<br>to_drawdown_series()<br>calc_max_drawdown()"]
        RFns --> PS
        DDfns --> PS
    end
    
    subgraph "Utility Functions"
        UF["calc_stats()"] --> |Single Series| PS
        UF --> |Multiple Series| GS
        PS --> CSV["to_csv()"]
    end
    
    subgraph "Visualization"
        PS --> P1["plot()"]
        PS --> P2["plot_histogram()"]
        GS --> P3["plot()"]
        GS --> P4["plot_correlation()"]
    end
```

Sources: [ffn/core.py:1182-1195](), [ffn/core.py:1198-1214]()

## Usage Examples

### Basic Usage

```python
import ffn
import pandas as pd

# Get price data
prices = pd.Series([100, 102, 103, 101, 104], 
                  index=pd.date_range('2020-01-01', periods=5), 
                  name='MyStock')

# Calculate stats
stats = ffn.PerformanceStats(prices)

# Display results
stats.display()
stats.display_monthly_returns()

# Plot results
stats.plot()
stats.plot_histogram()
```

### With Risk-Free Rate

```python
# Set risk-free rate to 2%
stats = ffn.PerformanceStats(prices, rf=0.02)

# Or set it after initialization
stats.set_riskfree_rate(0.03)
```

### Using calc_stats Convenience Function

```python
# For a single price series
stats = ffn.calc_stats(prices)

# For multiple price series, returns GroupStats object
prices_df = pd.DataFrame({
    'Stock1': [100, 102, 103, 101, 104],
    'Stock2': [100, 101, 102, 103, 102]
}, index=pd.date_range('2020-01-01', periods=5))

group_stats = ffn.calc_stats(prices_df)
```

Sources: [ffn/core.py:1182-1214](), [tests/test_core.py:814-827]()

## Key Implementation Details

### Handling Different Time Frequencies

The class automatically detects the frequency of the input data and calculates appropriate metrics based on it. Daily, monthly, and yearly statistics are only calculated if there is sufficient data available at those frequencies.

Sources: [ffn/core.py:221-222](), [ffn/core.py:271-272](), [ffn/core.py:350-352]()

### Performance Considerations

For large datasets, the most computation-intensive operations are:
1. Calculating drawdowns
2. Computing Sharpe and Sortino ratios
3. Generating the return table

Sources: [ffn/core.py:238-245](), [ffn/core.py:292-320]()

---

# Page: GroupStats

# GroupStats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/intro.ipynb](docs/source/intro.ipynb)
- [ffn/core.py](ffn/core.py)
- [tests/test_core.py](tests/test_core.py)

</details>



The `GroupStats` class is a central component of the ffn library, designed for comparing multiple financial price series side by side. It acts as a container of `PerformanceStats` objects (one for each price series), providing unified access to performance metrics and visualization tools for comparative analysis.

For information about analyzing a single price series, see [PerformanceStats](#2.1).

## Overview

`GroupStats` is a dictionary-like object where each key is a price series name and each value is the corresponding `PerformanceStats` object. This structure allows for convenient access to individual series' statistics while also providing methods for collective analysis and visualization.

```mermaid
flowchart TD
    subgraph "GroupStats Key Components"
        G["GroupStats<br>(Dictionary-like container)"]
        S["stats<br>(DataFrame of all statistics)"]
        L["lookback_returns<br>(DataFrame of return periods)"]
        P["prices<br>(Merged price data)"]
        V["Visualization Methods"]

        G --> S
        G --> L
        G --> P
        G --> V
        
        G --> PS1["PerformanceStats<br>(Series 1)"]
        G --> PS2["PerformanceStats<br>(Series 2)"]
        G --> PS3["PerformanceStats<br>(Series n)"]
    end
```

Sources: [ffn/core.py:768-787]()

## Architecture

`GroupStats` inherits from Python's built-in `dict` class, extending it with financial analysis capabilities. It serves as a bridge between multiple price series and their detailed performance metrics.

```mermaid
flowchart TD
    User["User Code"] -->|"GroupStats(*prices)"| GS["GroupStats"]
    GS -->|"Creates for each series"| PS["PerformanceStats"]
    PS -->|"Calculates"| FinancialMetrics["Financial Metrics<br>(Sharpe, Drawdown, etc.)"]
    GS -->|"Compiles into"| MetricsTable["Statistics DataFrame"]
    GS -->|"Generates"| Viz["Visualizations<br>(Plots, Heatmaps, etc.)"]
    
    subgraph "Access Methods"
        GS -->|"gs['AAPL']"| IndividualStats["Individual PerformanceStats"]
        GS -->|"gs.stats"| AllStats["All Statistics"]
        GS -->|"gs.lookback_returns"| LookbackReturns["Lookback Returns"]
        GS -->|"gs.prices"| PriceData["Price Data"]
    end
```

Sources: [ffn/core.py:768-826]()

## Key Features

### Initialization and Basic Usage

The `GroupStats` constructor accepts multiple price series (either as individual Series objects or as columns in a DataFrame) and creates a `PerformanceStats` object for each series:

```python
# Create GroupStats from multiple series
gs = ffn.GroupStats(series1, series2, series3)

# Or from a DataFrame with multiple columns
gs = ffn.GroupStats(df)

# Access individual PerformanceStats by name
apple_stats = gs['AAPL']

# Access by index position
first_series_stats = gs[0]

# Access compiled statistics
all_stats = gs.stats
```

Sources: [ffn/core.py:791-826]()

### Statistical Analysis

`GroupStats` provides convenient access to a wide range of financial statistics for all series:

| Feature | Description |
|---------|-------------|
| `stats` | DataFrame containing all calculated statistics |
| `lookback_returns` | Returns for different lookback periods (1m, 3m, 6m, YTD, etc.) |
| `display()` | Prints a formatted table of statistics |
| `display_lookback_returns()` | Displays lookback returns in a formatted table |
| `set_riskfree_rate(rate)` | Updates risk-free rate for calculations |
| `set_date_range(start, end)` | Updates date range for all calculations |

Sources: [ffn/core.py:838-939](), [ffn/core.py:941-985]()

### Visualization Methods

`GroupStats` provides multiple visualization methods for comparative analysis:

```mermaid
flowchart LR
    GS["GroupStats"]
    
    GS --> plot["plot()<br>Equity progression"]
    GS --> scatter["plot_scatter_matrix()<br>Return relationships"]
    GS --> hist["plot_histograms()<br>Return distributions"]
    GS --> corr["plot_correlation()<br>Correlation heatmap"]
    
    subgraph "Common Parameters"
        freq["freq (Optional frequency)"]
        figsize["figsize (Plot dimensions)"]
        title["title (Custom title)"]
    end
    
    plot --> Display1["Matplotlib Figure"]
    scatter --> Display2["Matplotlib Figure"]
    hist --> Display3["Matplotlib Figure"]
    corr --> Display4["Matplotlib Figure"]
```

Sources: [ffn/core.py:987-1065]()

### Data Export

`GroupStats` provides a method to export results to CSV:

```python
# Export to string
csv_string = gs.to_csv()

# Export to file
gs.to_csv(path='performance_stats.csv')
```

Sources: [ffn/core.py:1075-1123]()

## Internal Structure

`GroupStats` maintains several important internal data structures:

```mermaid
classDiagram
    class GroupStats {
        +dict _prices
        +list _names
        +DataFrame prices
        +DataFrame stats
        +DataFrame lookback_returns
        +__init__(*prices)
        +__getitem__(key)
        +_update(data)
        +_calculate(data)
        +_stats()
        +_update_stats()
        +set_riskfree_rate(rf)
        +set_date_range(start, end)
        +display()
        +display_lookback_returns()
        +plot(freq, figsize, title, logy)
        +plot_scatter_matrix(freq, title, figsize)
        +plot_histograms(freq, title, figsize)
        +plot_correlation(freq, title, figsize)
        +_get_series(freq)
        +to_csv(sep, path)
    }
```

Sources: [ffn/core.py:768-1123]()

## Data Flow

The following diagram illustrates how data flows through the `GroupStats` class:

```mermaid
flowchart TD
    Input["Input Price Series"] --> init["Constructor"]
    init --> merge["Merge Prices"]
    merge --> store["Store Original Prices"]
    store --> validate["Validate (No Duplicates)"]
    validate --> calculate["Create PerformanceStats<br>for each series"]
    calculate --> compile["Compile Stats & Lookback Returns"]
    
    User["User Code"] --> access["Access Methods"]
    access --> individual["Individual Stats<br>(gs['AAPL'])"]
    access --> aggregated["Aggregated Stats<br>(gs.stats)"]
    access --> lookback["Lookback Returns<br>(gs.lookback_returns)"]
    access --> visualize["Visualization<br>(gs.plot(), etc.)"]
    access --> export["Export<br>(gs.to_csv())"]
```

Sources: [ffn/core.py:791-836](), [ffn/core.py:898-902]()

## Usage Examples

### Basic Usage

```python
# Import the library
import ffn

# Get price data (example)
data = ffn.get('spy,agg,aapl,msft', start='2010-01-01')

# Create GroupStats
gs = ffn.GroupStats(data)

# Display statistics
gs.display()

# Show lookback returns
print(gs.display_lookback_returns())

# Plot equity progression
gs.plot(logy=True)

# Plot correlation heatmap
gs.plot_correlation()
```

### Setting Risk-Free Rate

```python
# Set annual risk-free rate (e.g., 2%)
gs.set_riskfree_rate(0.02)

# Display updated statistics with new risk-free rate
gs.display()
```

### Focusing on a Specific Time Period

```python
# Analyze only a specific time period
gs.set_date_range(start='2020-01-01', end='2021-01-01')

# Display statistics for this period
gs.display()

# Reset to full date range
gs.set_date_range()
```

Sources: [ffn/core.py:910-939]()

## Relationship with PerformanceStats

While `PerformanceStats` analyzes a single price series, `GroupStats` enables side-by-side comparison of multiple series. The relationship is illustrated below:

```mermaid
flowchart TD
    PriceSeries1["Price Series 1<br>(e.g., AAPL)"] --> PS1["PerformanceStats 1"]
    PriceSeries2["Price Series 2<br>(e.g., MSFT)"] --> PS2["PerformanceStats 2"]
    PriceSeries3["Price Series 3<br>(e.g., SPY)"] --> PS3["PerformanceStats 3"]
    
    PS1 --> GS["GroupStats"]
    PS2 --> GS
    PS3 --> GS
    
    PS1 --> |"Individual Analysis"| IndStats["Single Series<br>Statistics & Plots"]
    GS --> |"Comparative Analysis"| CompStats["Multi-Series<br>Statistics & Plots"]
    
    CompStats --> T["Tabular Comparisons"]
    CompStats --> V["Visual Comparisons"]
    
    V --> EP["Equity Progression"]
    V --> SM["Scatter Matrix"]
    V --> H["Histograms"]
    V --> CH["Correlation Heatmap"]
```

Sources: [ffn/core.py:768-787](), [ffn/core.py:35-57]()

## Advanced Features

### Customizing Visualizations

All visualization methods accept parameters to customize the output:

```python
# Custom frequency (monthly)
gs.plot(freq='M', figsize=(15, 8), title='Monthly Performance Comparison')

# Log scale for better visualization of long-term performance
gs.plot(logy=True)

# Custom correlation heatmap
gs.plot_correlation(figsize=(12, 12), title='Return Correlation Matrix')
```

Sources: [ffn/core.py:987-1065]()

### Data Frequency Handling

`GroupStats` can handle data at different frequencies through the `freq` parameter in several methods:

```python
# Daily data (default)
gs.plot()

# Monthly data
gs.plot(freq='M')

# Annual data
gs.plot(freq='Y')
```

The `_get_series` method internally handles resampling the data to the requested frequency.

Sources: [ffn/core.py:1067-1073]()

## Summary

`GroupStats` is a powerful tool for comparative financial analysis, providing:

1. A unified container for multiple `PerformanceStats` objects
2. Comprehensive statistical comparison capabilities
3. Rich visualization methods for comparative analysis
4. Flexible data export options

It forms a core component of the ffn library's performance analysis toolkit, enabling efficient comparison and evaluation of multiple financial instruments.

---

# Page: Portfolio Weight Calculations

# Portfolio Weight Calculations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ffn/core.py](ffn/core.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This page documents the portfolio weight calculation methods available in the FFN library. These functions allow you to create portfolios with different weighting methodologies, including inverse volatility weighting, mean-variance optimization, and equal risk contribution (risk parity). These methods are essential for portfolio construction and allocation.

For information about calculating performance metrics and ratios, see [Financial Metrics and Ratios](#2.4).

## Overview of Portfolio Weight Calculations

Portfolio weight calculation is a critical aspect of portfolio construction that determines how capital should be allocated across different assets. The FFN library provides several methods for calculating portfolio weights, each with different assumptions and objectives.

```mermaid
flowchart LR
    subgraph "Portfolio Weight Calculation Methods"
        IV["Inverse Volatility\nWeighting"]
        MV["Mean-Variance\nOptimization"]
        ERC["Equal Risk\nContribution"]
    end
    
    R["Returns Data"] --> IV
    R --> MV
    R --> ERC
    
    IV --> W["Portfolio\nWeights"]
    MV --> W
    ERC --> W
```

Sources: [ffn/core.py:1532-1789]()

## Inverse Volatility Weighting

Inverse volatility weighting is a simple risk-based weighting approach where each asset's weight is proportional to the inverse of its volatility. This method allocates more capital to less volatile assets and less capital to more volatile assets, resulting in a portfolio where each position has approximately the same level of volatility contribution.

```mermaid
flowchart TD
    R["Returns Series"] --> V["Calculate\nVolatilities"]
    V --> IV["Compute Inverse\nVolatilities (1/σ)"]
    IV --> N["Handle Infinite Values\n(Set to NaN)"]
    N --> S["Sum Inverse\nVolatilities"]
    S --> W["Calculate Weights\n(wi = (1/σi)/Σ(1/σj))"]
```

Sources: [ffn/core.py:1532-1550]()

### Implementation Details

The `calc_inv_vol_weights` function implements this method:

```python
def calc_inv_vol_weights(returns):
    """
    Calculates weights proportional to inverse volatility of each column.
    
    Returns weights that are inversely proportional to the column's
    volatility resulting in a set of portfolio weights where each position
    has the same level of volatility.
    
    Note, that assets with returns all equal to NaN or 0 are excluded from
    the portfolio (their weight is set to NaN).
    
    Returns:
        Series {col_name: weight}
    """
```

The calculation involves:
1. Computing the standard deviation of returns for each asset
2. Taking the reciprocal of these standard deviations
3. Normalizing the weights so they sum to 1

### Usage Example

```python
import ffn
import pandas as pd

# Create a DataFrame of returns
returns = pd.DataFrame(...)

# Calculate inverse volatility weights
weights = returns.calc_inv_vol_weights()
# or
weights = ffn.calc_inv_vol_weights(returns)
```

The function returns a pandas Series with asset names as indices and corresponding weights as values.

Sources: [ffn/core.py:1532-1550](), [tests/test_core.py:258-280]()

## Mean-Variance Optimization

Mean-variance optimization is based on Modern Portfolio Theory developed by Harry Markowitz. It seeks to find the optimal portfolio weights that maximize the expected return for a given level of risk, or equivalently, minimize risk for a given level of expected return. In FFN, the implementation maximizes the Sharpe ratio (risk-adjusted return).

```mermaid
flowchart TD
    R["Returns Data"] --> ER["Calculate Expected\nReturns (Mean)"]
    R --> CM["Calculate\nCovariance Matrix"]
    
    subgraph "Optimization Process"
        IW["Initialize Weights\n(Equal Weight)"]
        OF["Define Objective Function\n(Maximize Sharpe Ratio)"]
        C["Apply Constraints\n(Sum of Weights = 1)"]
        BND["Apply Bounds\n(Min/Max Weight per Asset)"]
        OPT["Run SLSQP Optimizer"]
    end
    
    ER --> OF
    CM --> OF
    IW --> OPT
    OF --> OPT
    C --> OPT
    BND --> OPT
    
    OPT --> FW["Final Optimized\nWeights"]
```

Sources: [ffn/core.py:1553-1614]()

### Implementation Details

The `calc_mean_var_weights` function implements mean-variance optimization:

```python
def calc_mean_var_weights(returns, weight_bounds=(0.0, 1.0), rf=0.0, 
                         covar_method='ledoit-wolf', options=None):
    """
    Calculates the mean-variance weights given a DataFrame of returns.
    
    Args:
        * returns (DataFrame): Returns for multiple securities.
        * weight_bounds ((low, high)): Weigh limits for optimization.
        * rf (float): Risk-free rate used in utility calculation
        * covar_method (str): Covariance matrix estimation method.
            Currently supported:
                - ledoit-wolf
                - standard
        * options (dict): options for minimizing, e.g. {'maxiter': 10000 }
    
    Returns:
        Series {col_name: weight}
    """
```

Key features:
1. Uses SciPy's `minimize` function with SLSQP (Sequential Least Squares Programming) method
2. Supports both standard sample covariance and Ledoit-Wolf shrinkage estimator for improved stability
3. Allows for weight constraints through `weight_bounds` parameter
4. Optimizes for maximum Sharpe ratio

The optimization process:
1. Calculate expected returns (mean returns)
2. Estimate the covariance matrix
3. Set up the optimization problem with constraints and bounds
4. Find the weights that maximize the Sharpe ratio [(mean return - risk-free rate) / standard deviation]

Sources: [ffn/core.py:1553-1614](), [tests/test_core.py:283-296]()

### Covariance Matrix Estimation

Two methods are supported for covariance matrix estimation:

1. **Standard method**: Uses the sample covariance matrix calculated directly from returns
2. **Ledoit-Wolf method**: A shrinkage estimator that improves stability for high-dimensional problems

The Ledoit-Wolf method is the default and recommended approach, especially when the number of assets is large relative to the number of return observations.

## Equal Risk Contribution (ERC) / Risk Parity

The Equal Risk Contribution (ERC) approach, also known as Risk Parity, aims to create a portfolio where each asset contributes equally to the overall portfolio risk. Unlike inverse volatility weighting, ERC accounts for correlations between assets.

```mermaid
flowchart TD
    R["Returns Data"] --> CM["Calculate\nCovariance Matrix"]
    
    subgraph "Optimization Methods"
        direction LR
        CCD["Cyclical Coordinate\nDescent (CCD)"]
        SLSQP["Sequential Least Squares\nProgramming (SLSQP)"]
    end
    
    CM --> IW["Initialize Weights\n(Default: Inverse Volatility)"]
    IW --> CCD
    IW --> SLSQP
    
    CCD --> FW["Final ERC\nWeights"]
    SLSQP --> FW
```

Sources: [ffn/core.py:1617-1789]()

### Implementation Details

The main function for ERC calculation is `calc_erc_weights`:

```python
def calc_erc_weights(returns, initial_weights=None, risk_weights=None,
                    covar_method='ledoit-wolf', risk_parity_method='ccd',
                    maximum_iterations=100, tolerance=1e-8):
    """
    Calculates the equal risk contribution / risk parity weights given a
    DataFrame of returns.
    
    Args:
        * returns (DataFrame): Returns for multiple securities.
        * initial_weights (list): Starting asset weights [default inverse vol].
        * risk_weights (list): Risk target weights [default equal weight].
        * covar_method (str): Covariance matrix estimation method.
            Currently supported:
                - ledoit-wolf [default]
                - standard
        * risk_parity_method (str): Risk parity estimation method.
            Currently supported:
                - ccd (cyclical coordinate descent)[default]
                - slsqp (scipy's implementation of sequential least squares programming)
        * maximum_iterations (int): Maximum iterations in iterative solutions.
        * tolerance (float): Tolerance level in iterative solutions.
    
    Returns:
        Series {col_name: weight}
    """
```

Two optimization methods are supported:

1. **Cyclical Coordinate Descent (CCD)**: A specialized algorithm for ERC portfolios that is generally faster and more efficient. This is the default method.
2. **Sequential Least Squares Programming (SLSQP)**: A more general-purpose optimization approach.

The ERC approach aims to find weights where the total risk contribution from each asset is equal:
- Total risk contribution of asset i = w_i * (Σ w_j * σ_ij) / σ_p
- where w_i is the weight of asset i, σ_ij is the covariance between assets i and j, and σ_p is the portfolio standard deviation

Sources: [ffn/core.py:1617-1789](), [tests/test_core.py:298-350]()

## Weight Constraints and Utility Functions

FFN provides additional functions to help with weight manipulation and portfolio simulation.

### Limiting Weights

The `limit_weights` function allows you to constrain weights to a certain maximum value:

```python
def limit_weights(weights, limit=0.1):
    """
    Limits weights and redistributes excedent amount
    proportionally.
    
    ex:
        - weights are {a: 0.7, b: 0.2, c: 0.1}
        - call with limit=0.5
        - excess 0.2 in a is ditributed to b and c
            proportionally.
            - result is {a: 0.5, b: 0.33, c: 0.167}
    
    Args:
        * weights (Series): A series describing the weights
        * limit (float): Maximum weight allowed
    """
```

When a weight exceeds the specified limit, the excess is redistributed to the other weights proportionally to their original values.

Sources: [ffn/core.py:1992-2029](), [tests/test_core.py:414-445]()

### Random Weights

For portfolio simulation and benchmarking, FFN provides the `random_weights` function:

```python
def random_weights(n, bounds=(0.0, 1.0), total=1.0):
    """
    Generate pseudo-random weights.
    
    Returns a list of random weights that is of length
    n, where each weight is in the range bounds, and
    where the weights sum up to total.
    
    Useful for creating random portfolios when benchmarking.
    
    Args:
        * n (int): number of random weights
        * bounds ((low, high)): bounds for each weight
        * total (float): total sum of the weights
    """
```

This function generates n random weights that sum to a specified total (default 1.0) and respect the given bounds. It's useful for Monte Carlo simulations and comparing different portfolio optimization methods.

Sources: [ffn/core.py:2032-2074](), [tests/test_core.py:447-517]()

## Comparison of Weight Calculation Methods

The following table summarizes the key differences between the portfolio weight calculation methods:

| Method | Risk Consideration | Correlations | Optimization Approach | Complexity | Use Case |
|--------|-------------------|-------------|---------------------|------------|----------|
| Inverse Volatility | Individual asset volatility | No | Direct calculation | Low | Simple risk-based weighting |
| Mean-Variance | Portfolio variance | Yes | Maximize Sharpe ratio | Medium-High | Maximum risk-adjusted return |
| Equal Risk Contribution | Risk contribution | Yes | Equal risk contribution | Medium | Balanced risk allocation |

```mermaid
flowchart LR
    subgraph "Weighting Complexity vs Risk Consideration"
        direction TB
        IV["Inverse Volatility"] --- MV["Mean-Variance"]
        MV --- ERC["Equal Risk Contribution"]
        
        subgraph "Risk Consideration"
            direction LR
            A1["Individual Asset\nVolatility Only"] --- A2["Portfolio Variance\n(Including Correlations)"] --- A3["Equal Risk\nContribution"]
        end
        
        IV -.-> A1
        MV -.-> A2  
        ERC -.-> A3
    end
```

Sources: [ffn/core.py:1532-1789]()

## Integration with Other FFN Components

The portfolio weight calculation functions are designed to work seamlessly with other FFN components for a complete portfolio analysis workflow.

```mermaid
flowchart TD
    D["Data Retrieval\nffn.get()"] --> R["Return Calculation\nto_returns()"]
    R --> W["Weight Calculation\ncalc_*_weights()"]
    W --> P["Portfolio Construction\nrebase(), merge()"]
    P --> S["Performance Analysis\ncalc_stats()"]
    S --> V["Visualization\nplot(), plot_heatmap()"]
```

The calculated weights can be used to:
1. Create weighted portfolio returns
2. Compare different weighting strategies
3. Analyze the risk/return characteristics of different portfolio allocations

Sources: [ffn/core.py:1532-1789](), [ffn/core.py:2465-2503]()

## Summary

The FFN library provides a comprehensive set of portfolio weight calculation methods, from simple inverse volatility weighting to more complex mean-variance optimization and equal risk contribution approaches. These methods can be used with different covariance estimation techniques and optimization algorithms to create portfolios with desired risk/return characteristics.

Each method has its own strengths and use cases:
- Inverse volatility weighting is simple and computationally efficient
- Mean-variance optimization aims to maximize risk-adjusted returns
- Equal risk contribution ensures balanced risk allocation

The implementation allows for flexibility in weight constraints, initialization, and optimization parameters, making it suitable for a wide range of portfolio construction scenarios.

---

# Page: Financial Metrics and Ratios

# Financial Metrics and Ratios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ffn/core.py](ffn/core.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This document provides a comprehensive overview of the financial metrics and ratios available in the FFN library. These metrics are essential for evaluating investment performance, assessing risk, and comparing different investment strategies. For information about portfolio weight calculations, see [Portfolio Weight Calculations](#2.3), and for visualization functions, see [Visualization Functions](#2.5).

## Table of Contents

1. [Overview of Metrics Categories](#overview-of-metrics-categories)
2. [Return Metrics](#return-metrics)
3. [Risk Metrics](#risk-metrics)
4. [Risk-Adjusted Return Ratios](#risk-adjusted-return-ratios)
5. [Statistical Measures](#statistical-measures)
6. [Performance Metrics](#performance-metrics)
7. [Usage Examples](#usage-examples)

## Overview of Metrics Categories

FFN organizes financial metrics into several categories, each serving a specific purpose in investment analysis:

```mermaid
graph TD
    A["Financial Metrics & Ratios"] --> B["Return Metrics"]
    A --> C["Risk Metrics"]
    A --> D["Risk-Adjusted Return Ratios"]
    A --> E["Statistical Measures"]
    A --> F["Performance Metrics"]
    
    B --> B1["Total Return"]
    B --> B2["CAGR"]
    B --> B3["Periodic Returns<br>(daily, monthly, yearly)"]
    B --> B4["Period-to-Date Returns<br>(MTD, YTD, etc.)"]
    
    C --> C1["Volatility/Standard Deviation"]
    C --> C2["Maximum Drawdown"]
    C --> C3["Average Drawdown"]
    C --> C4["Drawdown Duration"]
    C --> C5["Ulcer Index"]
    
    D --> D1["Sharpe Ratio"]
    D --> D2["Sortino Ratio"]
    D --> D3["Calmar Ratio"]
    D --> D4["Information Ratio"]
    D --> D5["Ulcer Performance Index"]
    
    E --> E1["Skewness"]
    E --> E2["Kurtosis"]
    
    F --> F1["Best/Worst Periods"]
    F --> F2["Win Rate Percentages"]
    F --> F3["Up/Down Month Average"]
```

Sources: [ffn/core.py:35-767]()

## Return Metrics

Return metrics quantify the performance of an investment over various time periods. FFN provides multiple functions to calculate different types of returns:

### Total Return

The total return represents the overall percentage change in value from the beginning to the end of a period.

```python
total_return = (final_price / initial_price) - 1
```

Source: [ffn/core.py:1428-1435]()

### CAGR (Compound Annual Growth Rate)

CAGR measures the mean annual growth rate of an investment over a specified time period longer than one year.

```python
cagr = (final_price / initial_price) ^ (1 / years) - 1
```

Source: [ffn/core.py:1346-1358]()

### Periodic Returns

FFN calculates returns over different time periods:

| Period | Description | Annualization Factor |
|--------|-------------|---------------------|
| Daily | Day-to-day price changes | 252 (default) |
| Monthly | Month-to-month price changes | 12 |
| Yearly | Year-to-year price changes | 1 |

The annualization factor can be customized to accommodate different markets (e.g., crypto with 360 trading days).

```mermaid
flowchart LR
    P["Price Series"] --> R["to_returns()"]
    R --> DR["Daily Returns"]
    R --> MR["Monthly Returns"]
    R --> YR["Yearly Returns"]
    
    DR --> |"calculate_stats()"| DS["Daily Stats<br>mean, vol, sharpe, etc."]
    MR --> |"calculate_stats()"| MS["Monthly Stats<br>mean, vol, sharpe, etc."]
    YR --> |"calculate_stats()"| YS["Yearly Stats<br>mean, vol, sharpe, etc."]
```

Sources: [ffn/core.py:1126-1137](), [ffn/core.py:1139-1149]()

### Period-to-Date Returns

FFN calculates various lookback period returns:

| Return Type | Description |
|-------------|-------------|
| MTD | Month-to-date return |
| YTD | Year-to-date return |
| 3M | Three-month return |
| 6M | Six-month return |
| 1Y | One-year return |
| 3Y | Three-year annualized return |
| 5Y | Five-year annualized return |
| 10Y | Ten-year annualized return |
| Since Inception | Return since beginning of data, annualized |

Sources: [ffn/core.py:1256-1277]()

## Risk Metrics

Risk metrics quantify the potential variability and downside of an investment.

### Volatility (Standard Deviation)

Volatility measures the dispersion of returns and is typically annualized:

```python
annualized_volatility = std_dev(returns) * sqrt(annualization_factor)
```

### Maximum Drawdown

Maximum drawdown measures the largest percentage drop from a peak to a subsequent trough:

```python
drawdown = prices / maximum_so_far - 1
max_drawdown = min(drawdown)
```

FFN also provides detailed drawdown analysis with the `drawdown_details` function:

```python
drawdown_details = ffn.drawdown_details(drawdown_series)
```

This returns a DataFrame with start date, end date, length (in days), and depth of each drawdown.

Sources: [ffn/core.py:1217-1252](), [ffn/core.py:1280-1286](), [ffn/core.py:1288-1343]()

### Ulcer Index

The Ulcer Index measures downside risk by considering both the depth and duration of drawdowns:

```python
drawdowns = ((prices - max_values) / max_values) * 100
squared_drawdowns = np.square(drawdowns)
ulcer_index = sqrt(mean(squared_drawdowns))
```

Sources: [ffn/core.py:2368-2398]()

## Risk-Adjusted Return Ratios

Risk-adjusted return ratios combine return and risk metrics to provide a more comprehensive view of investment performance.

```mermaid
graph TD
    subgraph "Risk-Adjusted Ratios"
        R["Returns"] --> SR["Sharpe Ratio"]
        RF["Risk-Free Rate"] --> SR
        STDEV["Standard Deviation<br>(All Returns)"] --> SR
        
        R --> SOR["Sortino Ratio"]
        RF --> SOR
        DDEV["Downside Deviation<br>(Negative Returns Only)"] --> SOR
        
        R --> CR["Calmar Ratio"]
        MDD["Maximum Drawdown"] --> CR
        
        R --> IR["Information Ratio"]
        BR["Benchmark Returns"] --> IR
        TR["Tracking Error"] --> IR
        
        R --> UPI["Ulcer Performance Index"]
        UI["Ulcer Index"] --> UPI
        RF --> UPI
    end
```

### Sharpe Ratio

The Sharpe Ratio measures the excess return per unit of risk:

```python
sharpe_ratio = (mean_return - risk_free_rate) / standard_deviation
```

If annualization is requested:

```python
annualized_sharpe = sharpe_ratio * sqrt(periods_per_year)
```

Sources: [ffn/core.py:1369-1399]()

### Sortino Ratio

The Sortino Ratio is similar to the Sharpe Ratio but uses only downside deviation instead of total standard deviation:

```python
sortino_ratio = (mean_return - risk_free_rate) / downside_deviation
```

Sources: [ffn/core.py:2300-2330]()

### Calmar Ratio

The Calmar Ratio divides the annualized return by the maximum drawdown:

```python
calmar_ratio = cagr / abs(maximum_drawdown)
```

Sources: [ffn/core.py:2357-2366]()

### Information Ratio

The Information Ratio measures the active return divided by the tracking error:

```python
excess_returns = returns - benchmark_returns
information_ratio = mean(excess_returns) / std_dev(excess_returns)
```

Sources: [ffn/core.py:1402-1412]()

### Ulcer Performance Index

The Ulcer Performance Index relates excess return to the Ulcer Index:

```python
ulcer_performance_index = excess_return / ulcer_index
```

Sources: [ffn/core.py:2400-2422]()

## Statistical Measures

FFN calculates various statistical properties of return distributions:

### Skewness

Skewness measures the asymmetry of the return distribution:
- Positive skewness: more extreme positive returns than expected in a normal distribution
- Negative skewness: more extreme negative returns than expected in a normal distribution

### Kurtosis

Kurtosis measures the "tailedness" of the return distribution:
- High kurtosis: higher probability of extreme values ("fat tails")
- Low kurtosis: lower probability of extreme values

These measures are calculated at daily, monthly, and yearly frequencies.

Sources: [ffn/core.py:422-476]()

## Performance Metrics

FFN provides various metrics to assess the historical performance characteristics of investments:

### Best/Worst Periods

- Best/worst day, month, and year returns

### Win Rate Percentages

- Percentage of winning years
- Percentage of winning 12-month periods

### Up/Down Month Analysis

- Average up month return
- Average down month return
- Percentage of positive months

Sources: [ffn/core.py:422-476]()

## Usage Examples

The most common way to access these metrics is through the `PerformanceStats` class for single series or the `GroupStats` class for multiple series.

### Single Series Example

```python
import ffn

# Get performance statistics for a price series
stats = ffn.calc_stats(price_series)

# Access specific metrics
sharpe_ratio = stats.daily_sharpe
max_drawdown = stats.max_drawdown
cagr = stats.cagr

# Display a summary of all metrics
stats.display()
```

### Multiple Series Example

```python
import ffn

# Get performance statistics for multiple price series
group_stats = ffn.calc_stats(price_dataframe)

# Access statistics for a specific series
apple_stats = group_stats['AAPL']
apple_sharpe = apple_stats.daily_sharpe

# Compare metrics across all series
group_stats.display()
```

FFN also provides helper methods for pandas Series and DataFrames through its `extend_pandas()` function, which adds methods like `calc_sharpe()`, `calc_sortino_ratio()`, and `calc_calmar_ratio()` directly to pandas objects.

Sources: [ffn/core.py:2453-2504](), [ffn/core.py:1182-1214]()

---

# Page: Visualization Functions

# Visualization Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/intro.ipynb](docs/source/intro.ipynb)
- [ffn/core.py](ffn/core.py)
- [tests/test_core.py](tests/test_core.py)

</details>



## Purpose and Scope

This document provides comprehensive information about the visualization capabilities in the ffn library. These functions enable users to visualize financial time series data, performance metrics, and statistical analyses through various chart types. The visualization functions are primarily associated with the `PerformanceStats` and `GroupStats` classes and are designed to help analyze and interpret financial data more effectively.

Sources: [ffn/core.py:36-767](), [ffn/core.py:768-1123]()

## Overview of Visualization Capabilities

FFN's visualization functions can be grouped into two main categories:

1. **Individual Series Visualization** - Methods in the `PerformanceStats` class for visualizing single financial time series
2. **Multi-Series Visualization** - Methods in the `GroupStats` class for comparing multiple financial time series

```mermaid
flowchart TD
    subgraph "Visualization Capabilities"
        direction TB
        V["FFN Visualization Functions"]
        
        V --> PS["PerformanceStats Visualizations"]
        V --> GS["GroupStats Visualizations"]
        
        PS --> PS1["plot() - Price Series"]
        PS --> PS2["plot_histogram() - Return Distribution"]
        
        GS --> GS1["plot() - Rebased Price Comparison"]
        GS --> GS2["plot_scatter_matrix() - Return Relationships"]
        GS --> GS3["plot_histograms() - Multiple Return Distributions"]
        GS --> GS4["plot_correlation() - Correlation Heatmap"]
    end
```

Sources: [ffn/core.py:636-691](), [ffn/core.py:987-1065]()

## Individual Series Visualization with PerformanceStats

The `PerformanceStats` class provides visualization methods for analyzing a single financial time series, which is useful for understanding the characteristics and performance of an individual asset.

### Price Series Plot

The `plot` method creates a basic line plot of the price series over time:

```mermaid
sequenceDiagram
    participant User
    participant PS as "PerformanceStats"
    participant Matplotlib as "Matplotlib"
    
    User->>PS: plot(freq=None, figsize=(15, 5), title=None, logy=False, **kwargs)
    PS->>PS: _get_default_plot_title()
    PS->>PS: _get_series(freq)
    PS->>Matplotlib: plot the series with parameters
    Matplotlib-->>User: display figure
```

**Key Parameters:**
- `freq`: Data frequency for display (e.g., 'd' for daily, 'm' for monthly)
- `figsize`: Figure size as (width, height) tuple
- `title`: Custom title (default is automatically generated)
- `logy`: Whether to use logarithmic scale for y-axis
- `**kwargs`: Additional arguments passed to pandas' plot method

Sources: [ffn/core.py:636-652]()

### Return Histogram

The `plot_histogram` method visualizes the distribution of returns for the price series:

```mermaid
sequenceDiagram
    participant User
    participant PS as "PerformanceStats"
    participant Matplotlib as "Matplotlib"
    
    User->>PS: plot_histogram(freq=None, figsize=(15, 5), title=None, bins=20, **kwargs)
    PS->>PS: _get_default_plot_title()
    PS->>PS: _get_series(freq).to_returns().dropna()
    PS->>Matplotlib: create histogram
    PS->>Matplotlib: add vertical line at 0
    PS->>Matplotlib: add kernel density estimate
    Matplotlib-->>User: display figure
```

**Key Parameters:**
- `freq`: Data frequency (affects return calculation period)
- `figsize`: Figure size as (width, height) tuple
- `title`: Custom title (default is automatically generated)
- `bins`: Number of histogram bins
- `**kwargs`: Additional arguments passed to pandas' hist method

Sources: [ffn/core.py:654-683]()

## Multi-Series Visualization with GroupStats

The `GroupStats` class provides methods for visualizing and comparing multiple price series, allowing for comparative analysis between different assets.

### Rebased Price Comparison

The `plot` method in `GroupStats` creates a plot of multiple price series rebased to a common starting value:

```mermaid
sequenceDiagram
    participant User
    participant GS as "GroupStats"
    participant Matplotlib as "Matplotlib"
    
    User->>GS: plot(freq=None, figsize=(15, 5), title=None, logy=False, **kwargs)
    GS->>GS: _get_default_plot_title()
    GS->>GS: _get_series(freq).rebase()
    GS->>Matplotlib: plot the rebased series
    Matplotlib-->>User: display figure
```

**Key Parameters:**
- Similar to the `PerformanceStats.plot` method

The rebasing operation normalizes all price series to start at the same value (default 100), making it easier to compare relative performance.

Sources: [ffn/core.py:987-1005]()

### Scatter Matrix

The `plot_scatter_matrix` method visualizes the relationships between multiple return series:

```mermaid
sequenceDiagram
    participant User
    participant GS as "GroupStats"
    participant Pandas as "pandas"
    participant Matplotlib as "Matplotlib"
    
    User->>GS: plot_scatter_matrix(freq=None, title=None, figsize=(10, 10), **kwargs)
    GS->>GS: _get_default_plot_title()
    GS->>GS: _get_series(freq).to_returns().dropna()
    GS->>Pandas: call scatter_matrix or plotting.scatter_matrix
    Pandas->>Matplotlib: create scatter matrix
    GS->>Matplotlib: add title
    Matplotlib-->>User: display figure
```

This visualization helps identify correlations and dependencies between different assets.

Sources: [ffn/core.py:1007-1028]()

### Multiple Return Histograms

The `plot_histograms` method creates histograms for multiple return series:

```mermaid
sequenceDiagram
    participant User
    participant GS as "GroupStats"
    participant Pandas as "pandas"
    participant Matplotlib as "Matplotlib"
    
    User->>GS: plot_histograms(freq=None, title=None, figsize=(10, 10), **kwargs)
    GS->>GS: _get_default_plot_title()
    GS->>GS: _get_series(freq).to_returns().dropna()
    GS->>Pandas: call hist method
    Pandas->>Matplotlib: create histograms
    GS->>Matplotlib: add title
    Matplotlib-->>User: display figure
```

Sources: [ffn/core.py:1030-1048]()

### Correlation Heatmap

The `plot_correlation` method visualizes the correlation matrix between multiple series:

```mermaid
sequenceDiagram
    participant User
    participant GS as "GroupStats"
    participant Pandas as "pandas"
    participant Matplotlib as "Matplotlib"
    
    User->>GS: plot_correlation(freq=None, title=None, figsize=(12, 6), **kwargs)
    GS->>GS: _get_default_plot_title()
    GS->>GS: _get_series(freq).to_returns().dropna()
    GS->>Pandas: call plot_corr_heatmap
    Pandas->>Matplotlib: create heatmap
    Matplotlib-->>User: display figure
```

This visualization is valuable for asset allocation and diversification analysis.

Sources: [ffn/core.py:1050-1065]()

## Common Visualization Framework

Both `PerformanceStats` and `GroupStats` classes share a common structure for handling frequency-based visualizations:

```mermaid
classDiagram
    class PerformanceStats {
        +plot(freq, figsize, title, logy, **kwargs)
        +plot_histogram(freq, figsize, title, bins, **kwargs)
        -_get_default_plot_title(name, freq, kind)
        -_get_series(freq)
    }
    
    class GroupStats {
        +plot(freq, figsize, title, logy, **kwargs)
        +plot_scatter_matrix(freq, title, figsize, **kwargs)
        +plot_histograms(freq, title, figsize, **kwargs)
        +plot_correlation(freq, title, figsize, **kwargs)
        -_get_default_plot_title(freq, kind)
        -_get_series(freq)
    }
    
    PerformanceStats -- GroupStats : Similar interface
```

Both classes provide:
- A common approach to handling frequency resampling through `_get_series(freq)`
- Automatic title generation via `_get_default_plot_title`
- Standard figure sizing defaults
- Pass-through of additional keyword arguments to underlying plotting functions

Sources: [ffn/core.py:630-691](), [ffn/core.py:904-1073]()

## Customization Options

The visualization methods in ffn support various customization options:

| Parameter | Description | Default Value | Applicable Methods |
|-----------|-------------|---------------|-------------------|
| `freq` | Data frequency for visualization | `None` (use original frequency) | All visualization methods |
| `figsize` | Figure size as (width, height) tuple | Varies by method | All visualization methods |
| `title` | Plot title | Auto-generated based on plot type | All visualization methods |
| `logy` | Use logarithmic scale for y-axis | `False` | `plot` methods |
| `bins` | Number of histogram bins | `20` | `plot_histogram` |

Additionally, all visualization methods accept arbitrary keyword arguments (`**kwargs`) that are passed directly to the underlying pandas/matplotlib plotting functions, allowing for extensive customization.

Sources: [ffn/core.py:636-683](), [ffn/core.py:987-1065]()

## Integration with Financial Analysis Workflow

The visualization functions are designed to work seamlessly with ffn's financial analysis workflow:

```mermaid
flowchart LR
    subgraph "FFN Analysis & Visualization Flow"
        direction LR
        A["1. Data\nRetrieval"] --> B["2. Performance\nCalculation"]
        B --> C["3. Statistical\nAnalysis"]
        C --> D["4. Visualization"]
        
        A1["ffn.get()"] --> A
        B1["calc_stats()"] --> B
        B2["PerformanceStats/\nGroupStats"] --> B
        C1["Various metrics\nand ratios"] --> C 
        D1["plot()\nplot_histogram()\nplot_correlation()"] --> D
    end
```

This integration allows users to:
1. Retrieve financial data (see [Data Retrieval and Processing](#3))
2. Calculate performance statistics (see [PerformanceStats](#2.1) and [GroupStats](#2.2))
3. Analyze financial metrics (see [Financial Metrics and Ratios](#2.4))
4. Visualize results using the methods described in this document

Sources: [ffn/core.py:35-1790]()

## Technical Implementation Notes

The visualization functions in ffn are built on top of:

1. **Pandas visualization tools** - For dataframe and series plotting capabilities
2. **Matplotlib** - For the underlying plotting system
3. **NumPy** - For numerical operations

Version-specific handling is implemented for compatibility with different matplotlib versions (line 675-679):

```python
if Version(matplotlib.__version__) >= Version("2"):
    # normed deprecated
    ax = ser.hist(bins=bins, figsize=figsize, density=True, **kwargs)
else:
    ax = ser.hist(bins=bins, figsize=figsize, normed=True, **kwargs)
```

Sources: [ffn/core.py:675-679](), [ffn/core.py:3-16]()

## Best Practices

When using ffn's visualization functions:

1. **Frequency Selection** - Choose an appropriate frequency (`freq`) parameter to match your analysis timeframe:
   - Daily (`'d'`) for short-term analysis
   - Monthly (`'m'`) for medium-term trends
   - Yearly (`'y'` or `'a'`) for long-term performance

2. **Figure Sizing** - Adjust the `figsize` parameter based on the complexity of the data and desired detail level.

3. **Logarithmic Scale** - Use `logy=True` when visualizing long-term price series with significant growth to better represent percentage changes.

4. **Statistical Context** - Combine visualizations with numerical statistics for a complete analysis. For example, pair a return histogram with statistics like mean, standard deviation, and skewness.

Sources: [ffn/core.py:636-652](), [ffn/core.py:987-1005]()

---

# Page: Data Retrieval and Processing

# Data Retrieval and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/ffn.rst](docs/source/ffn.rst)
- [ffn/data.py](ffn/data.py)

</details>



## Purpose and Scope

This document covers FFN's data retrieval and processing capabilities, which enable users to fetch financial data from various sources (primarily Yahoo Finance) and prepare it for analysis. These functions serve as the foundation for most financial analyses performed with FFN.

For information about analyzing the retrieved data using performance metrics and statistics, see [Core Financial Analysis](#2).

## Overview of Data Retrieval System

FFN provides a streamlined interface for retrieving financial data through the `get()` function in the `data.py` module. This function serves as the primary entry point for obtaining financial time series data that can be used with FFN's analytical capabilities.

```mermaid
graph TD
    A["User Code"] -->|"ffn.get(tickers)"| B["get() function"]
    B --> C["Provider Selection"]
    C -->|"DEFAULT_PROVIDER"| D["yf() function"]
    C -->|"provider=csv"| E["csv() function"]
    D -->|"yfinance.download()"| F["Yahoo Finance API"]
    E -->|"pd.read_csv()"| G["Local CSV File"]
    B --> H["Data Processing"]
    H -->|"common_dates=True"| I["df.dropna()"]
    H -->|"forward_fill=True"| J["df.fillna(method='ffill')"]
    H -->|"clean_tickers=True"| K["utils.clean_ticker()"]
    B --> L["Return pandas.DataFrame"]
```

Sources: [ffn/data.py:13-102]()

## Data Providers

FFN supports multiple data providers through a flexible provider system. Each provider is implemented as a function that retrieves data for a specific ticker.

### Provider Architecture

```mermaid
classDiagram
    class get {
        +tickers: Sequence[str]
        +provider: function
        +common_dates: bool
        +forward_fill: bool
        +clean_tickers: bool
        +column_names: list
        +ticker_field_sep: str
        +mrefresh: bool
        +existing: DataFrame
    }
    
    class DataProvider {
        <<interface>>
        +__call__(ticker, field, **kwargs)
    }
    
    class yf {
        +ticker: str
        +field: str
        +start: date
        +end: date
        +mrefresh: bool
    }
    
    class csv {
        +ticker: str
        +path: str
        +field: str
        +mrefresh: bool
    }
    
    class web {
        +ticker: str
        +field: str
        +start: date
        +end: date
        +mrefresh: bool
        +source: str
    }
    
    get --> DataProvider : uses
    DataProvider <|.. yf : implements
    DataProvider <|.. csv : implements
    DataProvider <|.. web : implements
    web --> yf : delegates to
    
    note for web "Deprecated"
```

Sources: [ffn/data.py:105-160]()

### Yahoo Finance Provider

The `yf()` function wraps the `yfinance` library to retrieve data from Yahoo Finance. This is the default provider (`DEFAULT_PROVIDER`).

Key features:
- Retrieves historical price data for the specified ticker
- Can specify a particular field (e.g., "Adj Close", "Open", "High", "Low", "Volume")
- Supports date range filtering with `start` and `end` parameters
- Uses memoization for performance optimization

```python
# Example usage:
data = ffn.get("AAPL,MSFT")  # Uses yf provider by default
```

Sources: [ffn/data.py:120-132](), [ffn/data.py:160]()

### CSV Provider

The `csv()` function allows loading data from local CSV files.

Key features:
- Loads data from a specified CSV file
- Automatically handles date parsing and index column selection
- Can select a specific field for the given ticker
- Uses memoization for performance optimization

```python
# Example usage:
data = ffn.get("AAPL,MSFT", provider=ffn.data.csv, path="my_data.csv")
```

Sources: [ffn/data.py:136-157]()

## The `get()` Function

The central function for data retrieval is `get()`, which provides a flexible interface for retrieving financial data as a pandas DataFrame.

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `tickers` | Sequence[str] | Tickers to download (list, string, or comma-separated string) |
| `provider` | function | Provider to use (default: `yf`) |
| `common_dates` | bool | Keep only dates common to all tickers (default: True) |
| `forward_fill` | bool | Forward fill missing values (default: False) |
| `clean_tickers` | bool | Clean ticker names (default: True) |
| `column_names` | list | Custom column names for the returned DataFrame |
| `ticker_field_sep` | str | Separator between ticker and field (default: ":") |
| `mrefresh` | bool | Ignore memoization cache (default: False) |
| `existing` | DataFrame | Existing DataFrame to append data to |
| `**kwargs` | dict | Additional arguments passed to the provider |

Sources: [ffn/data.py:13-102]()

### Data Flow Process

```mermaid
sequenceDiagram
    participant User
    participant get as get() function
    participant Provider as Data Provider
    participant DataFrame as pandas DataFrame
    
    User->>get: Call with tickers and options
    get->>get: Parse tickers using utils.parse_arg()
    loop For each ticker
        get->>get: Check for ticker:field format
        get->>Provider: Request data
        Provider->>get: Return Series data
        get->>get: Remove duplicated indices
        get->>get: Convert DataFrame to Series if needed
    end
    get->>DataFrame: Create DataFrame from collected Series
    alt common_dates is True
        get->>DataFrame: Drop NA values (df.dropna())
    end
    alt forward_fill is True
        get->>DataFrame: Forward fill values (df.fillna(method="ffill"))
    end
    alt column_names is provided
        get->>DataFrame: Set custom column names
    else clean_tickers is True
        get->>DataFrame: Clean column names with utils.clean_ticker()
    end
    get->>User: Return processed DataFrame
```

Sources: [ffn/data.py:13-102]()

## Ticker and Field Specification

FFN allows specifying both tickers and fields using a separator (default: ":"). This enables retrieving specific aspects of a security.

Example:
```python
# Get adjusted close prices for AAPL and MSFT (default field)
df = ffn.get("AAPL,MSFT")

# Get high and low prices for AAPL
df = ffn.get("AAPL:High,AAPL:Low")
```

The parsing of tickers and fields happens in lines 59-66 of the `get()` function:

```python
# check for field
bits = ticker.split(ticker_field_sep, 1)
if len(bits) == 2:
    t = bits[0]  # ticker
    f = bits[1]  # field
```

Sources: [ffn/data.py:59-66]()

## Data Processing Options

### Common Dates

When `common_dates=True` (default), the returned DataFrame will only include dates that have data for all tickers. This ensures that all columns have the same number of rows and there are no missing values.

```python
# Only include dates with data for all tickers
df = ffn.get("AAPL,MSFT", common_dates=True)
```

Implementation:
```python
if common_dates:
    df = df.dropna()
```

Sources: [ffn/data.py:88-89]()

### Forward Fill

When `forward_fill=True`, missing values will be filled with the last available value. This is useful when working with securities that may not trade on all days.

```python
# Fill missing values with last available value
df = ffn.get("AAPL,MSFT", common_dates=False, forward_fill=True)
```

Note that this option only has an effect when `common_dates=False`, as `common_dates=True` will remove all rows with missing values.

Implementation:
```python
if forward_fill:
    df = df.fillna(method="ffill")
```

Sources: [ffn/data.py:91-92]()

### Ticker Cleaning

When `clean_tickers=True` (default), ticker symbols are "cleaned" to remove special characters and standardize to lowercase using the `utils.clean_ticker()` function.

Examples:
- `^VIX` becomes `vix`
- `SPY.US` becomes `spy`

For full control over column names, use the `column_names` parameter to specify custom names.

Implementation:
```python
if column_names:
    cnames = utils.parse_arg(column_names)
    if len(cnames) != len(df.columns):
        raise ValueError("column_names must be of same length as tickers")
    df.columns = cnames
elif clean_tickers:
    df.columns = map(utils.clean_ticker, df.columns)
```

Sources: [ffn/data.py:94-100]()

## Memoization for Performance

All data retrieval functions in FFN use memoization (caching) to improve performance when the same data is requested multiple times. The `@utils.memoize` decorator is applied to the `get()`, `yf()`, and `csv()` functions.

The `mrefresh` parameter can be used to ignore the cache and force a fresh download:

```python
# Force fresh download, ignoring cache
df = ffn.get("AAPL,MSFT", mrefresh=True)
```

Sources: [ffn/data.py:12](), [ffn/data.py:119](), [ffn/data.py:135]()

## Integration with Analysis Functions

The data retrieval system is designed to integrate seamlessly with FFN's analysis functions. The following diagram illustrates the typical workflow:

```mermaid
graph TD
    A["User Code"] -->|"ffn.get()"| B["Data Retrieval (data.py)"]
    B --> C["Price Data (pandas.DataFrame)"]
    C -->|"to_returns()"| D["Returns Data"]
    D -->|"calc_stats()"| E["Performance Stats (core.py)"]
    E -->|"display()"| F["Performance Metrics Table"]
    E -->|"plot()"| G["Charts & Visualizations"]
```

Example workflow:
```python
# Get data for multiple tickers
prices = ffn.get("SPY,AAPL,MSFT")

# Convert to returns
returns = prices.to_returns()

# Calculate performance statistics
stats = returns.calc_stats()

# Display performance metrics
stats.display()
```

For more information on financial analysis capabilities, see [Core Financial Analysis](#2) and [Data Transformations](#3.2).

Sources: [ffn/data.py:13-102]()

## Practical Usage Examples

### Basic Data Retrieval

```python
# Get adjusted close prices for multiple tickers
df = ffn.get("SPY,AAPL,MSFT")
```

### Retrieving Specific Fields

```python
# Get high and low prices for AAPL
df = ffn.get("AAPL:High,AAPL:Low")
```

### Date Range Filtering

```python
# Get data for a specific date range
df = ffn.get("AAPL,MSFT", start="2020-01-01", end="2020-12-31")
```

### Custom Column Names

```python
# Use custom column names
df = ffn.get("AAPL,MSFT", column_names=["Apple", "Microsoft"])
```

### Loading from CSV

```python
# Set CSV as the provider
df = ffn.get("AAPL,MSFT", provider=ffn.data.csv, path="my_data.csv")
```

### Combining Data from Multiple Sources

```python
# First get data from Yahoo Finance
df1 = ffn.get("AAPL,MSFT")

# Then add data from a CSV file
df2 = ffn.get("GLD,SLV", provider=ffn.data.csv, path="commodities.csv", existing=df1)
```

Sources: [ffn/data.py:13-102]()

## Limitations and Considerations

- The `web()` function is deprecated and should not be used in new code.
- Yahoo Finance (the default provider) may have limitations on data availability, especially for less common securities or very long historical periods.
- When working with multiple tickers with different trading calendars, consider whether to use `common_dates=True` (more consistent data) or `common_dates=False` with `forward_fill=True` (more data points but potentially stale values).
- The system is designed for daily data and may not be optimized for intraday or tick data.

Sources: [ffn/data.py:105-116]()

---

# Page: Data Sources and Providers

# Data Sources and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ffn/data.py](ffn/data.py)

</details>



This document details the data retrieval capabilities of the FFN library, focusing on how to connect to and use different financial data sources. For information about transforming retrieved data (like calculating returns), see [Data Transformations](#3.2).

## Overview

The FFN library provides a flexible framework for retrieving financial data from various sources. The primary interface for data retrieval is the `get()` function, which uses provider functions to fetch data from external sources and return it as a pandas DataFrame. The default data provider is Yahoo Finance, but FFN also supports CSV files and can be extended to support additional sources.

```mermaid
flowchart LR
    A["User Code"] -->|"ffn.get(tickers)"| B["get() Function"]
    B -->|"provider(ticker)"| C["Data Provider"]
    C -->|"fetch data"| D["External Data Source"]
    D -->|"raw data"| C
    C -->|"Series/DataFrame"| B
    B -->|"process data"| E["DataFrame"]
    E -->|"return"| A
    
    subgraph "Provider Options"
        P1["Yahoo Finance (yf)"]
        P2["CSV (csv)"]
        P3["Custom Provider"]
    end
    
    C -.-> P1
    C -.-> P2
    C -.-> P3
```

**Diagram: Data Retrieval Architecture in FFN**

Sources: [ffn/data.py:13-102]()

## Core Data Retrieval Function

The central function for data retrieval in FFN is `get()`, which provides a unified interface for fetching data from any provider.

### Function Signature

```python
get(
    tickers,
    provider=None,
    common_dates=True,
    forward_fill=False,
    clean_tickers=True,
    column_names=None,
    ticker_field_sep=":",
    mrefresh=False,
    existing=None,
    **kwargs
) -> pd.DataFrame
```

Sources: [ffn/data.py:13-24]()

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tickers` | list, str, csv str | - | Securities to download data for |
| `provider` | function | `yf` | Provider function used to fetch data |
| `common_dates` | bool | `True` | Keep only dates common to all tickers |
| `forward_fill` | bool | `False` | Forward fill missing values |
| `clean_tickers` | bool | `True` | Clean ticker symbols in output DataFrame |
| `column_names` | list | `None` | Custom column names for output DataFrame |
| `ticker_field_sep` | str | `:` | Separator for ticker and field specification |
| `mrefresh` | bool | `False` | Ignore memoization cache |
| `existing` | DataFrame | `None` | Existing DataFrame to append data to |

Sources: [ffn/data.py:28-48]()

## Built-in Data Providers

FFN includes several built-in data providers that can be used with the `get()` function.

```mermaid
classDiagram
    class Provider{
        +function call(ticker, field, **kwargs)
        +returns Series/DataFrame
    }
    
    class YahooFinanceProvider{
        +yf(ticker, field, start, end, mrefresh)
        +uses yfinance library
        +returns price data
    }
    
    class CSVProvider{
        +csv(ticker, path, field, mrefresh, **kwargs)
        +uses pandas.read_csv
        +returns data from CSV file
    }
    
    class WebProvider{
        +web(ticker, field, start, end, mrefresh, source)
        +DEPRECATED
        +redirects to yf for Yahoo Finance
    }
    
    Provider <|-- YahooFinanceProvider
    Provider <|-- CSVProvider
    Provider <|-- WebProvider
    
    note for YahooFinanceProvider "Default provider in FFN"
```

**Diagram: Data Providers in FFN**

Sources: [ffn/data.py:105-160]()

### Yahoo Finance Provider (yf)

The default data provider in FFN is `yf`, which retrieves data from Yahoo Finance using the `yfinance` library.

```python
yf(ticker, field=None, start=None, end=None, mrefresh=False) -> Union[pd.Series, pd.DataFrame]
```

- When no `field` is specified, defaults to "Adj Close"
- Supports date filtering via `start` and `end` parameters
- Implements memoization for better performance

Example usage:
```python
# Get Apple's adjusted closing prices
apple_prices = ffn.get('AAPL')

# Get multiple ticker data
stocks = ffn.get(['AAPL', 'MSFT', 'GOOG'])
```

Sources: [ffn/data.py:119-132]()

### CSV Provider (csv)

The `csv` provider allows loading data from CSV files.

```python
csv(ticker, path="data.csv", field="", mrefresh=False, **kwargs) -> pd.Series
```

- Requires a CSV file with tickers in columns and dates in the index
- Additional pandas `read_csv` parameters can be passed through `**kwargs`
- Expects the column name to match the ticker name

Example usage:
```python
# Load data from a CSV file
data = ffn.get('AAPL', provider=ffn.data.csv, path='my_data.csv')

# Load data with custom read_csv parameters
data = ffn.get('AAPL', provider=ffn.data.csv, path='my_data.csv', 
               skiprows=1, thousands=',')
```

Sources: [ffn/data.py:135-157]()

### Deprecated Web Provider (web)

The `web` function is deprecated and currently redirects to `yf` for Yahoo Finance data.

```python
web(ticker, field=None, start=None, end=None, mrefresh=False, source="yahoo")
```

- Issues a deprecation warning when used
- Only supports "yahoo" as a source
- Users should use `yf()` directly instead

Sources: [ffn/data.py:105-116]()

## Advanced Data Retrieval

### Ticker-Field Specification

FFN allows retrieving specific fields for each ticker using the `ticker_field_sep` parameter:

```python
# Get 'High' and 'Low' prices for Apple
data = ffn.get(['AAPL:High', 'AAPL:Low'])

# Use a different separator
data = ffn.get(['AAPL|High', 'AAPL|Low'], ticker_field_sep='|')
```

The library parses these specifications internally and passes the appropriate field parameter to the provider.

Sources: [ffn/data.py:60-66]()

### Data Processing Options

The `get()` function includes several options for processing the retrieved data:

1. `common_dates=True` (default): Keeps only dates common to all tickers, removing rows with any NaN values
2. `forward_fill=False` (default): When set to `True`, fills missing values by carrying forward the last known value
3. `clean_tickers=True` (default): Standardizes ticker symbols in the output DataFrame
4. `column_names=None` (default): Allows specifying custom column names for the output DataFrame

Sources: [ffn/data.py:85-100]()

## Creating Custom Data Providers

Users can create custom data providers for use with FFN's `get()` function. A provider must:

1. Accept a `ticker` parameter and an optional `field` parameter
2. Return a pandas Series or DataFrame with a datetime index
3. Optionally support memoization via the `@utils.memoize` decorator

```mermaid
flowchart LR
    A["get() Function"] -->|"calls"| B["Custom Provider"]
    B -->|"returns"| C["pd.Series/DataFrame"]
    
    subgraph "Custom Provider Implementation"
        D["1. Accept ticker & field parameters"]
        E["2. Fetch data from source"]
        F["3. Process into pd.Series/DataFrame"]
        G["4. Apply optional memoization"]
        
        D --> E --> F --> G
    end
```

**Diagram: Custom Provider Implementation**

Example of a custom provider:

```python
@utils.memoize
def my_provider(ticker, field=None, **kwargs):
    # Fetch data from your source
    # ...
    
    # Return as a pandas Series with datetime index
    return pd.Series(data, index=dates, name=ticker)
```

To use a custom provider:

```python
data = ffn.get(['AAPL', 'MSFT'], provider=my_provider)
```

Sources: [ffn/data.py:12-72]()

## Data Provider Selection and Configuration

The default provider in FFN is set to `yf` (Yahoo Finance):

```python
DEFAULT_PROVIDER = yf
```

Sources: [ffn/data.py:160]()

When no provider is specified in the `get()` function, this default provider is used. To change the provider for a specific call:

```python
# Use CSV provider instead of default
data = ffn.get(['AAPL', 'MSFT'], provider=ffn.data.csv, path='my_data.csv')
```

## Performance Optimization

FFN uses memoization to improve performance when the same data is requested multiple times. The `@utils.memoize` decorator is applied to the `get()`, `yf()`, and `csv()` functions.

If you need to refresh the data (ignore the cache), use the `mrefresh=True` parameter:

```python
# Force refresh cached data
fresh_data = ffn.get(['AAPL', 'MSFT'], mrefresh=True)
```

Sources: [ffn/data.py:12](), [ffn/data.py:119](), [ffn/data.py:135]()

## Combining Multiple Data Sources

The `get()` function includes an `existing` parameter that allows appending data from a new source to an existing DataFrame:

```python
# Get data from Yahoo Finance
yahoo_data = ffn.get(['AAPL', 'MSFT'])

# Add data from a CSV file
combined_data = ffn.get(['GLD', 'SLV'], 
                        provider=ffn.data.csv, 
                        path='commodities.csv',
                        existing=yahoo_data)
```

This enables combining data from multiple sources into a single DataFrame for analysis.

Sources: [ffn/data.py:22](), [ffn/data.py:85-86]()

---

# Page: Data Transformations

# Data Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ffn/core.py](ffn/core.py)
- [ffn/data.py](ffn/data.py)
- [tests/test_core.py](tests/test_core.py)

</details>



## Purpose and Scope

This document covers the data transformation capabilities in the FFN (Financial Functions for Python) library. These transformations allow you to convert financial time series data between different formats and representations commonly used in financial analysis. The transformations primarily operate on pandas Series and DataFrame objects containing price or return data.

The page focuses on the core transformations that convert between prices, returns, indices, and specialized financial representations like drawdowns. For information about data retrieval from external sources, see [Data Sources and Providers](#3.1).

## Overview of Data Transformations in FFN

FFN provides a range of transformation functions that are essential for financial analysis. These transformations can be grouped into several categories:

```mermaid
flowchart TD
    A["Price Data"] --> B["Return Transformations"]
    A --> C["Rebasing Transformations"]
    A --> D["Drawdown Transformations"]
    A --> E["Time Period Transformations"]
    
    B --> B1["to_returns()"]
    B --> B2["to_log_returns()"]
    B1 --> B3["to_price_index()"]
    
    C --> C1["rebase()"]
    
    D --> D1["to_drawdown_series()"]
    D1 --> D2["drawdown_details()"]
    
    E --> E1["calc_mtd()"]
    E --> E2["calc_ytd()"]
    E --> E3["to_monthly()"]
    E --> E4["asfreq_actual()"]
```

Sources: [ffn/core.py:1126-1179](), [ffn/core.py:1217-1253](), [ffn/core.py:1256-1275]()

The library extends pandas Series and DataFrame objects with these transformation methods through monkey patching, allowing you to call them directly on your data objects.

## Price-Return Transformations

These transformations convert between price series and return series, which are the fundamental data formats in financial analysis.

### to_returns()

Calculates the simple arithmetic returns of a price series using the formula:

$r_t = \frac{p_t}{p_{t-1}} - 1$

Where:
- $r_t$ is the return at time $t$
- $p_t$ is the price at time $t$
- $p_{t-1}$ is the price at time $t-1$

```python
# Example usage
price_series.to_returns()  # Returns a new series with returns
```

Sources: [ffn/core.py:1126-1136]()

### to_log_returns()

Calculates the natural logarithmic returns of a price series using the formula:

$r_t = \ln(\frac{p_t}{p_{t-1}})$

Log returns are useful for financial modeling as they are additive across time.

```python
# Example usage
price_series.to_log_returns()  # Returns a new series with log returns
```

Sources: [ffn/core.py:1139-1148]()

### to_price_index()

Converts a series of returns back to a price index with a specified starting value (default is 100). This is useful for comparing relative performance of multiple securities.

The formula is:
$p_t = p_0 \cdot \prod_{i=1}^t (1 + r_i)$

Where:
- $p_t$ is the price index at time $t$
- $p_0$ is the starting value
- $r_i$ is the return at time $i$

```python
# Example usage
returns_series.to_price_index(start=100)  # Returns a new series with price index
```

Sources: [ffn/core.py:1152-1164]()

## Rebasing Transformations

### rebase()

Rebases all series to a given initial value, making it easier to compare the relative performance of multiple series. It normalizes all price series to start at the same value.

```python
# Example usage
price_series.rebase(value=100)  # Returns a new series with rebased prices
```

Sources: [ffn/core.py:1167-1179]()

## Data Transformation Flow

The diagram below illustrates how these transformations can be chained together in a typical financial analysis workflow:

```mermaid
flowchart LR
    A["Raw Price Data"] -->|"to_returns()"| B["Returns Data"]
    A -->|"rebase(100)"| C["Rebased Prices"]
    A -->|"to_drawdown_series()"| D["Drawdown Series"]
    B -->|"to_price_index(100)"| C
    B --> E["Correlation Analysis"]
    B --> F["Risk Metrics"]
    D -->|"drawdown_details()"| G["Drawdown Statistics"]
    C --> H["Performance Comparison"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
    style D fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [ffn/core.py:1126-1253]()

## Drawdown Transformations

Drawdowns measure the decline from a historical peak and are critical for risk assessment.

### to_drawdown_series()

Calculates a drawdown series from a price series. When the price is at an all-time high, the drawdown is 0. When prices are below the high water mark, the drawdown is the percentage decline from that peak.

The formula is:
$d_t = \frac{p_t}{\max(p_1, p_2, ..., p_t)} - 1$

```python
# Example usage
price_series.to_drawdown_series()  # Returns a drawdown series
```

Sources: [ffn/core.py:1217-1253]()

### drawdown_details()

Analyzes a drawdown series to provide detailed information about each drawdown period, including:
- Start date
- End date
- Duration (length in days)
- Drawdown magnitude

```python
# Example usage
drawdown_series = price_series.to_drawdown_series()
drawdown_details(drawdown_series)  # Returns a DataFrame with drawdown details
```

Sources: [ffn/core.py:1288-1343]()

## Time Period Transformations

FFN provides functions to calculate returns over specific time periods and to resample data to different frequencies.

### calc_mtd() and calc_ytd()

These functions calculate month-to-date and year-to-date returns, respectively.

```python
# Example usage
calc_mtd(daily_prices, monthly_prices)  # Returns MTD return
calc_ytd(daily_prices, yearly_prices)   # Returns YTD return
```

Sources: [ffn/core.py:1256-1275]()

### to_monthly() and asfreq_actual()

These functions resample data to monthly frequency or any other specified frequency, while preserving the actual dates on which data was recorded.

```python
# Example usage
price_series.to_monthly()  # Resamples to month-end frequency
price_series.asfreq_actual(freq='W')  # Resamples to weekly frequency
```

Sources: [ffn/core.py:1498-1529]()

## Code Integration: Data Transformation Methods

The following diagram illustrates how FFN's transformation methods are integrated with pandas objects:

```mermaid
classDiagram
    class PandasSeries {
        to_returns()
        to_log_returns()
        to_price_index()
        rebase()
        to_drawdown_series()
        calc_max_drawdown()
        calc_total_return()
        calc_sharpe()
        to_monthly()
        asfreq_actual()
    }
    
    class PandasDataFrame {
        to_returns()
        to_log_returns()
        to_price_index()
        rebase()
        to_drawdown_series()
        calc_max_drawdown()
        calc_total_return()
        calc_sharpe()
        to_monthly()
        asfreq_actual()
    }
    
    class FFNTransformationFunctions {
        to_returns()
        to_log_returns()
        to_price_index()
        rebase()
        to_drawdown_series()
        calc_max_drawdown()
        calc_mtd()
        calc_ytd()
        drawdown_details()
        to_monthly()
        asfreq_actual()
    }
    
    FFNTransformationFunctions <.. PandasSeries : extends
    FFNTransformationFunctions <.. PandasDataFrame : extends
```

Sources: [ffn/core.py:1126-1529]()

## Usage Patterns and Examples

The table below shows common transformation patterns and their typical use cases:

| Transformation Pattern | Use Case | Example |
|------------------------|----------|---------|
| `price_series.to_returns()` | Calculate periodic returns | Analyzing daily/monthly returns |
| `price_series.to_log_returns()` | Calculate compoundable returns | Statistical analysis, option pricing |
| `returns_series.to_price_index()` | Convert returns to comparative index | Performance visualization |
| `prices.rebase(100)` | Normalize multiple series to same starting point | Comparing multiple assets |
| `prices.to_drawdown_series()` | Analyze downside risk | Risk management, maximum drawdown |
| `to_monthly()` | Reduce noise in daily data | Long-term trend analysis |
| `asfreq_actual()` | Resample while preserving actual dates | Custom frequency analysis |

Sources: [ffn/core.py:1126-1529](), [tests/test_core.py:73-142]()

## Implementation Details

### Return Calculation Methods

```mermaid
flowchart TD
    A["Price Series"] --> B["Simple Returns"]
    A --> C["Log Returns"]
    B --> D["to_returns(): p_t/p_{t-1} - 1"]
    C --> E["to_log_returns(): ln(p_t/p_{t-1})"]
    
    F["Returns Series"] --> G["Price Index"]
    G --> H["to_price_index(): start * cumprod(1+r)"]
```

Sources: [ffn/core.py:1126-1164]()

The implementation of these methods is straightforward and efficient:
- `to_returns()` divides each price by the previous period's price and subtracts 1
- `to_log_returns()` calculates the natural logarithm of the price ratio
- `to_price_index()` computes the cumulative product of (1 + return)

### Drawdown Calculation

The drawdown calculation process:

```mermaid
flowchart LR
    A["Price Series"] --> B["Copy Price Series"]
    B --> C["Fill NaN Values (ffill)"]
    C --> D["Calculate Running Maximum"]
    D --> E["Price / Running Max - 1"]
    E --> F["Drawdown Series"]
    F --> G["Find Start Dates (zero to non-zero transitions)"]
    G --> H["Find End Dates (non-zero to zero transitions)"]
    H --> I["Calculate Drawdown Details DataFrame"]
```

Sources: [ffn/core.py:1217-1343]()

## Extension System Design

FFN extends pandas objects with its transformation methods using monkey patching, which is implemented in the library's initialization. This design choice allows for a fluid, intuitive API where transformations can be chained directly on pandas objects.

```python
# Example of method chaining with FFN transformations
result = (price_series
          .to_returns()
          .rolling(20)
          .mean()
          .to_price_index(100))
```

Sources: [ffn/core.py:1126-1529]()

## Conclusion

FFN's data transformation capabilities provide a powerful toolkit for financial data analysis. By extending pandas objects with financial-specific transformations, FFN allows analysts to work efficiently with price and return series, performing common financial calculations with minimal code.

The transformations covered in this document form the foundation for more advanced financial analyses, including performance evaluation, risk assessment, and portfolio optimization, which are covered in other sections of this documentation.

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ffn/utils.py](ffn/utils.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/data/test_data.csv](tests/data/test_data.csv)
- [tests/test_utils.py](tests/test_utils.py)

</details>



The `ffn` library includes a collection of utility functions that perform common tasks like formatting numbers, cleaning ticker symbols, and data transformation. These utilities support the core financial analysis functionality and provide consistent handling of financial data throughout the library.

## Overview of Utility Functions

```mermaid
graph TD
    utils["ffn.utils module"]
    
    subgraph "Data Transformation"
        parse["parse_arg()"]
        clean_tick["clean_ticker()"]
        clean_ticks["clean_tickers()"]
        scale_func["scale()"]
    end
    
    subgraph "Formatting"
        fmtp_func["fmtp()"]
        fmtpn_func["fmtpn()"]
        fmtn_func["fmtn()"]
        as_format_func["as_format()"]
    end
    
    subgraph "Function Utilities"
        memoize_func["memoize()"]
    end
    
    subgraph "Pandas Utilities"
        get_freq["get_freq_name()"]
    end
    
    utils --> parse
    utils --> clean_tick
    utils --> clean_ticks
    utils --> scale_func
    utils --> fmtp_func
    utils --> fmtpn_func
    utils --> fmtn_func
    utils --> as_format_func
    utils --> memoize_func
    utils --> get_freq
```

Sources: [ffn/utils.py]()

## Function Utilities

### Memoization

The `memoize` decorator provides a caching mechanism for function results based on their input parameters, which can significantly improve performance for expensive operations that are called repeatedly with the same inputs.

```python
@memoize
def expensive_function(param1, param2, mrefresh=False):
    # Function calculation here
    return result
```

The `mrefresh` parameter allows bypassing the cache when needed. This is particularly useful for financial data calculations that don't change frequently but need occasional refreshing.

Sources: [ffn/utils.py:11-43]()

## Data Transformation

### Argument Parsing

The `parse_arg` function standardizes different input formats (strings, CSV strings, lists, tuples) into a list format for consistent handling throughout the library.

```mermaid
graph TD
    input["Input Argument"] --> check["Type Check"]
    check --> string["String Input"]
    check --> collection["List/Tuple Input"]
    string --> csv["Contains Comma?"]
    csv --> yes["Split by Comma"] --> clean["Clean Whitespace"] --> output["Output List"]
    csv --> no["Create Single-Item List"] --> output
    collection --> output
```

This function is crucial for providing a flexible API that accepts various input formats for financial tickers and other parameters.

Sources: [ffn/utils.py:46-64](), [tests/test_utils.py:5-22]()

### Ticker Symbol Cleaning

The `clean_ticker` and `clean_tickers` functions standardize financial ticker symbols by:
- Removing special characters
- Converting to lowercase
- Handling common formats like "AAPL US Equity" or "^VIX"

```python
clean_ticker('^VIX')       # Returns 'vix'
clean_ticker('SPX Index')  # Returns 'spx'
```

These functions ensure consistent handling of ticker symbols across different data sources and APIs.

Sources: [ffn/utils.py:67-88](), [tests/test_utils.py:25-39]()

### Value Scaling

The `scale` function maps values from one numerical range to another with optional clipping:

```python
scale(50, (0.0, 100.0), (0.0, 1.0))  # Returns 0.5
scale(-5, (0.0, 99.0), (-1.0, 1.0))  # Returns -1.0 (clipped)
```

This function is useful for normalizing data ranges and creating visually comparable metrics.

Sources: [ffn/utils.py:153-169](), [tests/test_utils.py:81-85]()

## Number Formatting

The library provides three core formatting functions:

| Function | Purpose | Example Input | Example Output |
|----------|---------|---------------|----------------|
| `fmtp()` | Format as percentage | 0.2364 | "23.64%" |
| `fmtpn()` | Format as percentage without % sign | 0.2364 | "23.64" |
| `fmtn()` | Format as decimal with 2 places | 0.2364 | "0.24" |

All these functions handle `NaN` values gracefully by returning "-" instead of causing errors.

```mermaid
graph TD
    input["Input Number"] --> nan_check["Is NaN?"]
    nan_check --> is_nan["Yes"] --> dash["-"]
    nan_check --> not_nan["No"] --> format["Apply Format"]
    format --> fmtp["fmtp: 23.64%"]
    format --> fmtpn["fmtpn: 23.64"]
    format --> fmtn["fmtn: 0.24"]
```

Sources: [ffn/utils.py:91-115](), [tests/test_utils.py:42-78]()

### Pandas Object Formatting

The `as_format` function applies formatting to entire pandas Series or DataFrames:

```python
# Format all values with 2 decimal places
df.as_format('.2f')

# Format as percentages
series.as_format('.2%')
```

This function handles version differences in pandas (>= 2.1.0 uses 'map' instead of 'applymap') for backward compatibility.

Sources: [ffn/utils.py:172-190](), [tests/test_utils.py:88-108]()

## Pandas Utilities

### Frequency Name Translation

The `get_freq_name` function converts pandas frequency strings to human-readable descriptions:

```python
get_freq_name('D')  # Returns 'daily'
get_freq_name('M')  # Returns 'monthly'
get_freq_name('Q')  # Returns 'quarterly'
```

This is useful for automatically generating labels for time series data and reports.

Sources: [ffn/utils.py:118-150]()

## Integration with Core FFN Components

```mermaid
graph TD
    user["User Code"] --> core["ffn.core"]
    user --> data["ffn.data"]
    
    subgraph "Utility Functions"
        memoize["memoize()"]
        parse_arg["parse_arg()"]
        clean_ticker["clean_ticker()"]
        format["Formatting Functions"]
        scale["scale()"]
    end
    
    core -- "Uses for performance optimization" --> memoize
    core -- "Uses for readable output" --> format
    core -- "Uses for data normalization" --> scale
    
    data -- "Uses for handling inputs" --> parse_arg
    data -- "Uses for ticker standardization" --> clean_ticker
```

The utility functions integrate with other ffn components to provide:

1. **Performance optimization**: Through memoization of expensive calculations
2. **Consistent formatting**: For financial metrics and results
3. **Data standardization**: Ensuring ticker symbols and inputs are normalized
4. **User-friendly interfaces**: By accepting flexible input formats

Sources: [ffn/utils.py]()

## Usage Examples

### Data Transformation

```python
import ffn

# Parse different input formats
tickers = ffn.utils.parse_arg('AAPL, MSFT, GOOG')  # ['AAPL', 'MSFT', 'GOOG']
ticker = ffn.utils.parse_arg('SPY')                # ['SPY']

# Clean ticker symbols
clean = ffn.utils.clean_ticker('^VIX Index')       # 'vix'
cleans = ffn.utils.clean_tickers(['AAPL US', '^SPX'])  # ['aapl', 'spx']

# Scale values
normalized = ffn.utils.scale(75, (0, 100), (0, 1))  # 0.75
```

### Formatting 

```python
import ffn
import pandas as pd

# Format individual values
ffn.utils.fmtp(0.1523)     # '15.23%'
ffn.utils.fmtpn(0.1523)    # '15.23'
ffn.utils.fmtn(1234.567)   # '1234.57'

# Format pandas objects
df = pd.DataFrame({'AAPL': [0.05, 0.06], 'MSFT': [0.03, 0.04]})
formatted = df.as_format('.2%')  # Apply percentage formatting
```

### Performance Optimization

```python
import ffn
from ffn.utils import memoize

@memoize
def calculate_metric(data, param, mrefresh=False):
    # Expensive calculation
    return result

# First call - performs calculation
result1 = calculate_metric(data, 0.5)

# Second call with same parameters - returns cached result
result2 = calculate_metric(data, 0.5)

# Force refresh of calculation
result3 = calculate_metric(data, 0.5, mrefresh=True)
```

Sources: [ffn/utils.py](), [tests/test_utils.py]()

## Summary

The utility functions in ffn provide a consistent foundation for the library's financial analysis capabilities. They handle common tasks like data formatting, transformation, and optimization that would otherwise require repetitive boilerplate code. By understanding and leveraging these utility functions, users can write more concise and maintainable financial analysis code.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/regression.yml](.github/workflows/regression.yml)
- [Makefile](Makefile)

</details>



This guide provides essential information for developers who want to contribute to the FFN (Financial Functions for Python) library. It covers setting up a development environment, making changes, testing, building, and deploying the library. For user-focused documentation, see [Overview](#1) or [Core Financial Analysis](#2).

## Setting Up Development Environment

### Requirements

To contribute to FFN, you need:

- Python 3.9 or later
- Git
- Make (for running development commands)

### Installation for Development

Clone the repository and install the package in development mode:

```bash
git clone https://github.com/pmorissette/ffn.git
cd ffn
make develop
```

This executes `python -m pip install -e .[dev]` which installs FFN in development mode with all required development dependencies.

Sources: [Makefile:5-6]()

### Development Workflow

The diagram below illustrates the typical development workflow for contributing to FFN:

```mermaid
graph TD
    Clone["Fork/Clone Repository"] --> Setup["Set Up Development Environment"]
    Setup --> FeatureBranch["Create Feature Branch"]
    FeatureBranch --> CodeChanges["Make Code Changes"]
    CodeChanges --> RunTests["Run Tests (make test)"]
    RunTests -->|"Tests Pass"| RunLint["Run Linting (make lint)"]
    RunTests -->|"Tests Fail"| CodeChanges
    RunLint -->|"Linting Passes"| PR["Submit Pull Request"]
    RunLint -->|"Linting Fails"| FixLint["Fix Linting Issues (make fix)"]
    FixLint --> RunLint
    PR --> CI["GitHub Actions Workflows Run"]
    CI -->|"CI Passes"| Review["Maintainer Review"]
    CI -->|"CI Fails"| CodeChanges
    Review -->|"Approved"| Merge["Merge to master"]
    Review -->|"Changes Requested"| CodeChanges
```

Sources: [Makefile:8-17](), [.github/workflows/build.yml:3-9]()

## Development Commands

FFN provides a comprehensive set of Makefile commands to streamline the development process:

```mermaid
graph TD
    subgraph "Makefile_Commands"
    Develop["make develop"] --> InstallDev["python -m pip install -e .[dev]"]
    Test["make test"] --> RunTests["pytest with coverage"]
    Lint["make lint"] --> CheckCode["ruff check & format --check"]
    Fix["make fix"] --> FixCode["ruff check --fix & format"]
    Dist["make dist"] --> BuildDist["build -s -w & twine check"]
    Docs["make docs"] --> BuildDocs["Sphinx HTML build"]
    Serve["make serve"] --> ServeDocs["HTTP server on port 9087"]
    Notebooks["make notebooks"] --> RunJupyter["Jupyter notebook server"]
    end
```

Sources: [Makefile:3-51]()

### Testing

Run the test suite with coverage reporting:

```bash
make test
```

This executes pytest with options to generate coverage reports in both terminal output and XML format.

Sources: [Makefile:8-9]()

### Code Style and Linting

FFN uses Ruff for code linting and formatting. To check your code style:

```bash
make lint
```

To automatically fix linting issues:

```bash
make fix
```

Sources: [Makefile:11-17]()

### Building the Package

Build distribution packages (source and wheel):

```bash
make dist
```

This creates packages in the `dist/` directory and validates them using twine.

Sources: [Makefile:23-25]()

## Project Structure

The following diagram shows the high-level structure of the FFN project:

```mermaid
graph TD
    FFN["ffn Package"] --> CoreModules["Core Modules"]
    FFN --> BuildSystem["Build System"]
    FFN --> Documentation["Documentation"]
    FFN --> CI_CD["CI/CD"]
    
    subgraph "Core_Modules"
    CoreModules --> Init["__init__.py: Package Interface"]
    CoreModules --> Core["core.py: Financial Analysis"]
    CoreModules --> Data["data.py: Data Retrieval"]
    CoreModules --> Utils["utils.py: Utility Functions"]
    end
    
    subgraph "Build_System"
    BuildSystem --> Pyproject["pyproject.toml: Package Metadata"]
    BuildSystem --> Makefile["Makefile: Development Commands"]
    end
    
    subgraph "Documentation"
    Documentation --> Sphinx["Sphinx Configuration"]
    Documentation --> RST["reStructuredText Files"]
    Documentation --> Notebooks["Jupyter Notebooks"]
    end
    
    subgraph "CI_CD"
    CI_CD --> BuildYML["build.yml: CI Workflow"]
    CI_CD --> DeployYML["deploy.yml: Deployment Workflow"]
    CI_CD --> RegressionYML["regression.yml: Dependency Testing"]
    end
```

Sources: Files listed in the system overview diagram

## CI/CD Pipeline

FFN employs GitHub Actions for Continuous Integration and Deployment. The following diagram illustrates the CI/CD pipeline:

```mermaid
graph TD
    CodeChange["Code Change"] --> PushEvent["Push Event Type"]
    PushEvent -->|"Push to master/PR"| BuildWorkflow["build.yml Workflow"]
    PushEvent -->|"Tag (v*)"| DeployWorkflow["deploy.yml Workflow"]
    
    subgraph "build_yml_Workflow"
    BuildWorkflow --> SetupPython1["Setup Python"]
    SetupPython1 --> InstallDeps1["make develop"]
    InstallDeps1 --> RunLint1["make lint"]
    RunLint1 --> RunTests1["make test"]
    RunTests1 --> BuildPkg1["make dist"]
    end
    
    subgraph "deploy_yml_Workflow"
    DeployWorkflow --> SetupPython2["Setup Python"]
    SetupPython2 --> InstallDeps2["make develop"]
    InstallDeps2 --> RunLint2["make lint"]
    RunLint2 --> RunTests2["make test"]
    RunTests2 --> BuildPkg2["make dist"]
    BuildPkg2 --> Upload["Upload Distribution"]
    end
    
    subgraph "regression_yml_Workflow"
    CodeChange --> RegressionTests["Test different dependency versions"]
    end
```

Sources: [.github/workflows/build.yml:1-45](), [.github/workflows/deploy.yml:1-51](), [.github/workflows/regression.yml:1-50]()

### CI Workflow (build.yml)

The CI workflow runs on:
- Pushes to the master branch
- Pull requests
- Manual triggers (workflow_dispatch)

It performs the following steps:
1. Checkout the code
2. Set up Python
3. Install dependencies (`make develop`)
4. Run linting (`make lint`)
5. Run tests (`make test`)
6. Build the package (`make dist`)

The workflow runs on multiple operating systems (Ubuntu, macOS, Windows) with Python 3.9.

Sources: [.github/workflows/build.yml:1-45]()

### Deployment Workflow (deploy.yml)

The deployment workflow runs when:
- A tag starting with 'v' is pushed (e.g., v0.1.0)
- It's manually triggered (workflow_dispatch)

It performs similar steps to the CI workflow but additionally uploads the distribution packages as an artifact.

Sources: [.github/workflows/deploy.yml:1-51]()

### Regression Testing (regression.yml)

FFN includes a regression testing workflow that tests against different combinations of pandas and numpy versions to ensure compatibility. The workflow matrix excludes incompatible combinations (numpy >=2 with pandas <2).

Sources: [.github/workflows/regression.yml:1-50]()

## Documentation

### Building Documentation

To build the Sphinx documentation locally:

```bash
make docs
```

This generates HTML documentation in `docs/build/html/`.

To serve the documentation locally on port 9087:

```bash
make serve
```

Sources: [Makefile:30-46]()

### Working with Jupyter Notebooks

Documentation includes Jupyter notebooks. To work on these:

```bash
make notebooks
```

This starts a Jupyter notebook server in the `docs/source` directory.

Sources: [Makefile:48-50]()

### Publishing Documentation

To publish the documentation to GitHub Pages:

```bash
make pages
```

This copies the built documentation to the gh-pages branch and pushes it to GitHub.

Sources: [Makefile:34-43]()

## Release Process

The diagram below illustrates the release process for FFN:

```mermaid
graph TD
    UpdateVersion["Update Version in pyproject.toml"] --> UpdateChangelog["Update Changelog"]
    UpdateChangelog --> CommitChanges["Commit Changes"]
    CommitChanges --> CreateTag["Create Git Tag (v*)"]
    CreateTag --> PushTag["Push Tag to GitHub"]
    PushTag --> DeployWorkflow["deploy.yml Workflow Triggers"]
    DeployWorkflow --> RunChecks["Run Tests and Checks"]
    RunChecks --> BuildDist["Build Distribution"]
    BuildDist --> UploadPyPI["Upload to PyPI"]
```

Sources: [.github/workflows/deploy.yml:3-7]()

### Creating a Release

1. Update version number in `pyproject.toml`
2. Update the changelog if applicable
3. Commit changes
4. Create and push a tag:
   ```bash
   git tag v0.x.x
   git push origin v0.x.x
   ```
5. The deployment workflow will automatically run tests and build the package
6. To manually upload the package to PyPI:
   ```bash
   make upload
   ```

Sources: [Makefile:27-28](), [.github/workflows/deploy.yml:1-51]()

## Conclusion

This Developer Guide provides a comprehensive overview of contributing to the FFN library. By following the provided instructions and using the available development commands, contributors can efficiently make changes, run tests, and build the package.

For more detailed information on specific subsystems, refer to:
- [Building and Testing](#5.1)
- [CI/CD Pipeline](#5.2)
- [Documentation System](#5.3)
- [Package Configuration](#5.4)

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document provides instructions for setting up a development environment, running tests, checking code quality, and building distribution packages for the ffn library. It's intended for contributors who want to work on the codebase. For information about the automated CI/CD pipeline, see [CI/CD Pipeline](#5.2).

## Development Setup

FFN uses a modern Python packaging approach with `pyproject.toml` as the primary configuration file and a Makefile to simplify development tasks.

### Prerequisites

- Python 3.9 or newer
- Git for version control
- pip for package management

### Setting Up a Development Environment

```bash
# Clone the repository
git clone https://github.com/pmorissette/ffn.git
cd ffn

# Install in development mode
make develop
```

The `make develop` command installs the package in editable mode and includes all development dependencies.

Sources: [Makefile:5-6]()

### Development Dependencies

FFN requires several development dependencies, defined in the project configuration:

| Dependency | Purpose |
|------------|---------|
| build | Python package builder |
| ruff | Modern Python linter and formatter |
| pytest | Testing framework |
| pytest-cov | Test coverage reporting |
| setuptools | Packaging utilities |
| twine | Package publishing tool |
| wheel | Built-package format |

Sources: [pyproject.toml:51-59]()

## Development Workflow

```mermaid
flowchart TD
    A["Setup Development Environment"] --> B["Make Code Changes"]
    B --> C["Run Tests"]
    C --> D{"Tests Pass?"}
    D -->|"No"| B
    D -->|"Yes"| E["Run Linting"]
    E --> F{"Linting Passes?"}
    F -->|"No"| G["Fix Linting Issues"]
    G --> E
    F -->|"Yes"| H["Build Package"]
    H --> I["Commit Changes"]
    I --> J["Create Pull Request"]
```

Sources: [Makefile:3-27]()

## Testing

FFN uses pytest for testing. The test suite is located in the `tests/` directory.

### Running Tests

To run the full test suite:

```bash
make test
```

This executes pytest with coverage reporting and generates:
- Terminal output showing test results
- XML coverage report for CI tools
- Branch coverage reporting
- JUnit XML report for CI integration

Sources: [Makefile:8-9](), [pyproject.toml:60-63]()

### Testing Process

```mermaid
flowchart LR
    A["test files in tests/"] --> B["pytest"]
    B --> C["test execution"]
    C --> D["coverage reporting"]
    D --> E["JUnit XML"]
    D --> F["Coverage XML"]
    D --> G["Terminal Output"]
```

Sources: [Makefile:8-9]()

## Code Quality

FFN uses Ruff for code linting and formatting.

### Checking Code Quality

To check the code quality without making changes:

```bash
make lint
```

This verifies that the codebase conforms to the project's style guidelines.

Sources: [Makefile:11-13]()

### Fixing Code Quality Issues

To automatically fix linting and formatting issues:

```bash
make fix
```

This command attempts to fix style issues automatically.

Sources: [Makefile:15-17]()

### Ruff Configuration

Ruff is configured in the `pyproject.toml` file with the following settings:

- Line length is set to 180 characters
- Special ignores for `__init__.py` files:
  - F401: Module imported but unused
  - F403: 'from module import *' used

Sources: [pyproject.toml:69-73]()

## Building and Distribution

### Building Package Distributions

To build distribution packages (source distribution and wheel):

```bash
make dist
```

This creates both source (`.tar.gz`) and wheel (`.whl`) distributions and validates them with twine.

Sources: [Makefile:23-25]()

### Cleaning Build Artifacts

To clean up build artifacts:

```bash
make clean
```

This removes the `dist/` directory and the `ffn.egg-info` directory.

Sources: [Makefile:19-21]()

### Uploading to PyPI

To upload the built packages to PyPI:

```bash
make upload
```

This cleans existing builds, creates new distributions, and uploads them to PyPI.

Sources: [Makefile:27-28]()

## Package Building Architecture

```mermaid
flowchart TD
    A["FFN Source Code"] --> B["Build Process"]
    B --> C["Distribution Packages"]
    C --> C1["Source Distribution (.tar.gz)"]
    C --> C2["Wheel Distribution (.whl)"]
    
    D["pyproject.toml"] --> |"Configures"| B
    E["setup.py"] --> |"Compatibility Shim"| B
    
    F["Dependencies"] --> |"Specified in pyproject.toml"| B
    
    B1["make dist"] --> |"Triggers"| B
    B2["make upload"] --> |"Uploads to PyPI"| C
    
    H["Development Setup"] --> I["Editable Install (make develop)"]
    I --> |"Links to"| A
```

Sources: [pyproject.toml:1-48](), [setup.py:1-3](), [Makefile:5-6](), [Makefile:23-28]()

## Makefile Targets

The Makefile provides various targets to simplify common development tasks:

| Target | Description | Command |
|--------|-------------|---------|
| `develop` | Setup development environment | `python -m pip install -e .[dev]` |
| `test` | Run test suite with coverage | `python -m pytest -vvv tests --cov=ffn --junitxml=python_junit.xml --cov-report=xml --cov-branch --cov-report term` |
| `lint` | Check code quality | `python -m ruff check ffn setup.py docs/source/conf.py` <br> `python -m ruff format --check ffn setup.py docs/source/conf.py` |
| `fix` | Fix code quality issues | `python -m ruff check --fix ffn setup.py docs/source/conf.py` <br> `python -m ruff format ffn setup.py docs/source/conf.py` |
| `clean` | Remove build artifacts | `rm -rf dist` <br> `rm -rf ffn.egg-info` |
| `dist` | Build distribution packages | `python -m build -s -w` <br> `python -m twine check dist/*` |
| `upload` | Upload to PyPI | `make clean` <br> `make dist` <br> `python -m twine upload dist/* --skip-existing` |
| `docs` | Build documentation | `$(MAKE) -C docs/ clean` <br> `$(MAKE) -C docs/ html` |
| `pages` | Update GitHub Pages | Complex multi-step process |
| `serve` | Serve documentation locally | `python -m http.server 9087` |
| `notebooks` | Start Jupyter notebook server | `jupyter notebook --no-browser --ip=*` |

Sources: [Makefile:3-54]()

## Build System Configuration

```mermaid
flowchart TD
    A["pyproject.toml"] --> B["build-system"]
    A --> C["project"]
    A --> D["tool.ruff"]
    
    B --> B1["requires"]
    B --> B2["build-backend"]
    
    C --> C1["metadata"]
    C --> C2["dependencies"]
    C --> C3["optional-dependencies"]
    
    B1 --> B1_1["numpy, setuptools, wheel"]
    
    B2 --> B2_1["setuptools.build_meta"]
    
    C2 --> C2_1["Runtime dependencies"]
    
    C3 --> C3_1["dev"]
    C3 --> C3_2["test"]
```

The `pyproject.toml` file specifies:

1. **Build System Requirements**:
   - oldest-supported-numpy
   - setuptools
   - wheel
   - Build backend: setuptools.build_meta

2. **Project Metadata**:
   - Package name, description, version
   - Python compatibility (>=3.9)
   - Author information
   - License (MIT)

3. **Dependencies**:
   - Runtime dependencies (matplotlib, numpy, pandas, etc.)
   - Optional dependencies for development and testing

Sources: [pyproject.toml:1-48](), [pyproject.toml:50-63]()

## Summary

FFN uses modern Python packaging tools and practices:

1. **Development Setup**: Simple setup using `make develop` for an editable install with all development dependencies.
2. **Testing**: Comprehensive testing with pytest and coverage reporting.
3. **Code Quality**: Linting and formatting with Ruff.
4. **Building**: Distribution packages created with the Python build module.
5. **Distribution**: Publishing to PyPI handled with twine.

The Makefile provides a simple interface for all these tasks, making it easy for contributors to work with the codebase.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/regression.yml](.github/workflows/regression.yml)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the FFN library. It covers the automated build, testing, linting, and deployment processes implemented through GitHub Actions. For information about local building and testing, see [Building and Testing](#5.1), and for package configuration details, see [Package Configuration](#5.4).

## Overview

The FFN project utilizes GitHub Actions for automated CI/CD workflows. The pipeline ensures code quality through automated testing across multiple platforms, linting, and validation before building and deployment.

```mermaid
flowchart TD
    commit["Code Commit/PR"] --> push["Push to GitHub"]
    push --> |"Push to master\nor PR"| build["Build Workflow\n(build.yml)"]
    push --> |"Push tag v*"| deploy["Deploy Workflow\n(deploy.yml)"]
    push --> |"Push to master\nor PR"| regression["Regression Testing\n(regression.yml)"]
    
    build --> install_deps1["Install Dependencies"]
    build --> lint1["Lint Code"]
    build --> test1["Run Tests"]
    build --> package1["Package & Check"]
    
    deploy --> install_deps2["Install Dependencies"]
    deploy --> lint2["Lint Code"]
    deploy --> test2["Run Tests"]
    deploy --> package2["Package & Check"]
    deploy --> check_dist["Check Distribution"]
    deploy --> upload["Upload Artifacts"]
    
    regression --> install_deps3["Install Dependencies"]
    regression --> |"Multiple dependency\nversions"| test3["Run Tests"]
```

Sources: [.github/workflows/build.yml](), [.github/workflows/deploy.yml](), [.github/workflows/regression.yml]()

## Workflow Files

The CI/CD pipeline consists of three main GitHub Actions workflow files:

| Workflow File | Purpose | Trigger |
|--------------|---------|---------|
| `build.yml` | Validates code quality on multiple platforms | Push to master, PRs, manual |
| `deploy.yml` | Builds and prepares distribution packages | Tags starting with 'v', manual |
| `regression.yml` | Tests compatibility with different dependency versions | Push to master, PRs, manual |

Sources: [.github/workflows/build.yml](), [.github/workflows/deploy.yml](), [.github/workflows/regression.yml]()

## Build Workflow

The build workflow (`build.yml`) is the primary CI process that runs whenever code is pushed to the master branch or a pull request is opened.

### Workflow Configuration

This workflow runs on multiple operating systems to ensure cross-platform compatibility.

```mermaid
flowchart LR
    subgraph "Matrix Configuration"
        os["OS:\n- ubuntu-latest\n- macos-latest\n- windows-latest"]
        py["Python Version:\n- 3.9"]
    end
    
    subgraph "Build Steps"
        checkout["actions/checkout@v4"]
        setup["actions/setup-python@v5"]
        install["make develop"]
        lint["make lint"]
        test["make test"]
        package["make dist"]
    end
    
    os --> build["Build Job"]
    py --> build
    build --> checkout
    checkout --> setup
    setup --> install
    install --> lint
    lint --> test
    test --> package
```

### Key Steps

1. **Checkout**: Fetches the repository code
2. **Setup Python**: Sets up the specified Python version with dependency caching
3. **Install Dependencies**: Runs `make develop` to install all required packages
4. **Lint**: Runs `make lint` to check code style and quality
5. **Test**: Runs `make test` to execute the test suite
6. **Package**: Runs `make dist` to build the distribution package

Sources: [.github/workflows/build.yml:14-44]()

## Deploy Workflow

The deploy workflow (`deploy.yml`) handles the release process when a new version tag is created.

### Workflow Configuration

This workflow is triggered when a tag starting with 'v' is pushed, signaling a new version release.

```mermaid
flowchart TD
    tag["Tag Push (v*)"] --> env["Environment: dev"]
    env --> matrix["Matrix:\n- OS: ubuntu-latest\n- Python: 3.9"]
    matrix --> steps
    
    subgraph steps["Deploy Steps"]
        checkout["Checkout Repository"]
        setup["Setup Python"]
        install["Install Dependencies"]
        lint["Lint Code"]
        test["Run Tests"]
        package["Build Package"]
        check["Check sdist"]
        upload["Upload Artifacts"]
    end
    
    checkout --> setup
    setup --> install
    install --> lint
    lint --> test
    test --> package
    package --> check
    check --> upload
```

### Key Steps

1. **Checkout and Setup**: Similar to the build workflow
2. **Validate**: Runs linting and tests to ensure the release is valid
3. **Build**: Creates the distribution package
4. **Check**: Validates the distribution package with `twine check`
5. **Upload**: Uploads the distribution artifacts

Sources: [.github/workflows/deploy.yml:9-50]()

## Regression Testing Workflow

The regression workflow (`regression.yml`) tests FFN against different versions of key dependencies to ensure compatibility.

### Matrix Configuration

This workflow tests different combinations of pandas and numpy versions:

```mermaid
flowchart TD
    subgraph "Regression Test Matrix"
        py["Python: 3.9"]
        os["OS: ubuntu-latest"]
        pandas["Pandas Versions:\n- >=2.2\n- <2"]
        numpy["NumPy Versions:\n- <2\n- >=2"]
    end
    
    subgraph "Excluded Combinations"
        exclude["numpy >=2 with pandas <2"]
    end
    
    py --> job["Regression Test Job"]
    os --> job
    pandas --> job
    numpy --> job
    exclude -.-> |"Exclude"| job
    
    job --> checkout["Checkout Code"]
    checkout --> setup["Setup Python"]
    setup --> install["Install Dependencies"]
    install --> install_specific["Install Specific Dependency Versions"]
    install_specific --> test["Run Tests"]
```

The workflow explicitly excludes incompatible combinations (numpy >=2 with pandas <2) to avoid known conflicts.

### Purpose

This workflow ensures that FFN remains compatible with both current and future versions of its key dependencies. It helps to:

1. Detect breaking changes early
2. Ensure backward compatibility
3. Prepare for future dependency updates

Sources: [.github/workflows/regression.yml:14-50]()

## Integration with Local Development

The CI/CD pipeline integrates with local development through the `Makefile` commands. The same commands used in the GitHub Actions workflows can be run locally:

| GitHub Action Step | Local Command | Purpose |
|-------------------|--------------|---------|
| `make develop` | `make develop` | Install development dependencies |
| `make lint` | `make lint` | Check code style and quality |
| `make test` | `make test` | Run the test suite |
| `make dist` | `make dist` | Build distribution package |

This consistency ensures that developers can verify their changes locally before pushing to GitHub.

## Workflow Execution Diagram

The following diagram illustrates how the different workflows interact with the development and release process:

```mermaid
stateDiagram-v2
    [*] --> Development
    Development --> PullRequest: Create PR
    Development --> TagRelease: Create version tag
    
    PullRequest --> BuildWorkflow: Triggers
    TagRelease --> DeployWorkflow: Triggers
    
    state BuildWorkflow {
        [*] --> CheckoutCode
        CheckoutCode --> InstallDeps
        InstallDeps --> Lint
        Lint --> Test
        Test --> Package
        Package --> [*]
    }
    
    state DeployWorkflow {
        [*] --> CheckoutCode2
        CheckoutCode2 --> InstallDeps2
        InstallDeps2 --> Lint2
        Lint2 --> Test2
        Test2 --> Package2
        Package2 --> CheckSDist
        CheckSDist --> UploadArtifact
        UploadArtifact --> [*]
    }
    
    BuildWorkflow --> MergeDecision
    MergeDecision --> Merged: Pass
    MergeDecision --> FixIssues: Fail
    FixIssues --> Development
    
    DeployWorkflow --> Release
    
    Merged --> Development
```

Sources: [.github/workflows/build.yml](), [.github/workflows/deploy.yml](), [.github/workflows/regression.yml]()

## Continuous Integration Process Flow

The diagram below shows how code changes flow through the CI/CD system and maps to actual GitHub Actions workflow files and jobs:

```mermaid
flowchart TD
    dev["Developer\nCode Changes"] --> pr["Pull Request"]
    dev --> tag["Version Tag (v*)"]
    
    pr --> build_wf["build.yml Workflow"]
    pr --> regression_wf["regression.yml Workflow"]
    tag --> deploy_wf["deploy.yml Workflow"]
    
    subgraph "build_job"
        build_co["Checkout"]
        build_setup["Setup Python"]
        build_deps["make develop"]
        build_lint["make lint"]
        build_test["make test"]
        build_pkg["make dist"]
        
        build_co --> build_setup
        build_setup --> build_deps
        build_deps --> build_lint
        build_lint --> build_test
        build_test --> build_pkg
    end
    
    subgraph "deploy_job"
        deploy_co["Checkout"]
        deploy_setup["Setup Python"]
        deploy_deps["make develop"]
        deploy_lint["make lint"]
        deploy_test["make test"]
        deploy_pkg["make dist"]
        deploy_check["twine check dist/*"]
        deploy_upload["Upload Artifact"]
        
        deploy_co --> deploy_setup
        deploy_setup --> deploy_deps
        deploy_deps --> deploy_lint
        deploy_lint --> deploy_test
        deploy_test --> deploy_pkg
        deploy_pkg --> deploy_check
        deploy_check --> deploy_upload
    end
    
    subgraph "regression_job"
        reg_co["Checkout"]
        reg_setup["Setup Python"]
        reg_deps["make develop"]
        reg_versions["Install Specific\nDependency Versions"]
        reg_test["make test"]
        
        reg_co --> reg_setup
        reg_setup --> reg_deps
        reg_deps --> reg_versions
        reg_versions --> reg_test
    end
    
    build_wf --> build_job
    deploy_wf --> deploy_job
    regression_wf --> regression_job
```

Sources: [.github/workflows/build.yml](), [.github/workflows/deploy.yml](), [.github/workflows/regression.yml]()

## Conclusion

The FFN CI/CD pipeline provides automated building, testing, and deployment through GitHub Actions. It ensures code quality by running tests on multiple platforms and with different dependency versions. The pipeline is designed to catch issues early in the development process and streamline the release of new versions.

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/_static/favicon.ico](docs/source/_static/favicon.ico)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/modules.rst](docs/source/modules.rst)

</details>



## Purpose and Scope

This document describes the documentation system used in the FFN library. It covers the architecture, build processes, and workflows for maintaining, building, and publishing the project's documentation. For information about the CI/CD pipeline used for automated testing and deployment, see [CI/CD Pipeline](#5.2).

## Documentation Architecture

The FFN documentation system is built around Sphinx, a powerful documentation generation tool, with additional components for enhanced functionality and presentation. The system provides comprehensive API documentation and usage examples.

```mermaid
flowchart TD
    subgraph "Documentation Sources"
        RST["RST Files (.rst)"]
        NB["Jupyter Notebooks (.ipynb)"]
        PY["Python Source Code"]
    end

    subgraph "Build System"
        SPHINX["Sphinx"]
        KLINK["Klink Theme"]
        MAKE["Make Targets"]
    end

    subgraph "Output Formats"
        HTML["HTML Documentation"]
        PDF["PDF Documentation"]
        OTHER["Other Formats"]
    end

    subgraph "Hosting"
        GHP["GitHub Pages"]
    end

    RST --> SPHINX
    NB --> KLINK
    KLINK --> SPHINX
    PY --> SPHINX
    SPHINX --> HTML
    SPHINX --> PDF
    SPHINX --> OTHER
    HTML --> GHP
    
    MAKE --> SPHINX
```

Sources: [Makefile:30-46](). [docs/source/conf.py:25-39](). [docs/Makefile:1-153]().

## Documentation Components

The documentation system consists of several key components that work together to generate the final documentation.

| Component | Description | Location |
|-----------|-------------|----------|
| Sphinx | Core documentation generator | External dependency |
| Klink | Custom theme and notebook converter | docs/source/_themes/klink |
| RST files | reStructuredText documentation source | docs/source/*.rst |
| Jupyter notebooks | Interactive documentation examples | docs/source/*.ipynb |
| Configuration | Sphinx build configuration | docs/source/conf.py |
| Makefiles | Build automation | Makefile, docs/Makefile |
| GitHub Pages | Documentation hosting | Published via `make pages` |

Sources: [docs/source/conf.py:1-263](). [Makefile:30-53]().

## Documentation Source Files

The FFN documentation is sourced from multiple file types that serve different documentation purposes.

```mermaid
classDiagram
    class "Documentation Sources" {
        +RST Files
        +Jupyter Notebooks
        +Python Docstrings
    }
    
    class "RST Files" {
        +index.rst
        +modules.rst
        +ffn.rst
        +Other content pages
    }
    
    class "Jupyter Notebooks" {
        +Interactive tutorials
        +Code examples
        +Usage demonstrations
    }
    
    class "Python Docstrings" {
        +Class documentation
        +Function documentation
        +Module documentation
    }
    
    "Documentation Sources" --> "RST Files"
    "Documentation Sources" --> "Jupyter Notebooks"
    "Documentation Sources" --> "Python Docstrings"
```

Sources: [docs/source/modules.rst:1-7](). [docs/source/conf.py:32-34]().

## Build Process

The documentation build process involves several steps that transform the source files into formatted documentation.

### Configuration

The Sphinx configuration file (`docs/source/conf.py`) defines the documentation build settings:

- Theme configuration (Klink)
- Extensions (autodoc, intersphinx, viewcode)
- Project metadata
- Output settings
- Notebook integration

Sources: [docs/source/conf.py:34-48](). [docs/source/conf.py:60-65]().

### Build Commands

Documentation builds are managed through Make targets:

```mermaid
flowchart TD
    subgraph "Main Makefile"
        DOCS["make docs"]
        PAGES["make pages"]
        SERVE["make serve"]
        NOTEBOOKS["make notebooks"]
    end
    
    subgraph "Docs Makefile"
        HTML["make html"]
        PDF["make latexpdf"]
        CLEAN["make clean"]
        OTHER["Other formats..."]
    end
    
    DOCS --> CLEAN
    DOCS --> HTML
    PAGES --> DOCS
    PAGES --> GHPUBLISH["GitHub Pages Publish"]
    SERVE --> LOCALSERVER["HTTP Server"]
    NOTEBOOKS --> JUPYTERSTART["Jupyter Notebook Server"]
```

Sources: [Makefile:30-46](). [docs/Makefile:41-153]().

### Build Workflow

To build the documentation:

1. Run `make docs` from the project root
2. Sphinx processes all the source files
3. The Klink extension converts notebooks to HTML
4. Sphinx generates HTML output in `docs/build/html/`

To publish documentation to GitHub Pages:

1. Run `make pages` from the project root
2. The script clones the gh-pages branch
3. Updated documentation is copied to the cloned repository
4. Changes are committed and pushed to GitHub

Sources: [Makefile:30-43](). [docs/Makefile:44-47]().

## Local Development

For documentation development, several utilities are provided:

- `make serve` - Starts a local HTTP server on port 9087 to preview the documentation
- `make notebooks` - Launches Jupyter Notebook server for editing notebook-based documentation

These tools allow contributors to develop and test documentation changes locally before committing.

Sources: [Makefile:44-50]().

## Documentation Structure

The FFN documentation follows a standard structure with several key sections:

1. **Overview and Installation** - Introduction to the library and getting started
2. **API Documentation** - Generated from Python docstrings
3. **Examples and Tutorials** - Jupyter notebook-based examples
4. **Developer Documentation** - Guidelines for contributors

The API documentation is automatically generated using Sphinx's autodoc extension, which extracts documentation from docstrings in the Python code.

Sources: [docs/source/modules.rst:1-7](). [docs/source/conf.py:47]().

## Jupyter Notebook Integration

Jupyter notebooks serve as interactive documentation in the FFN project. The integration is handled by the Klink theme/extension.

```mermaid
sequenceDiagram
    participant NB as "Jupyter Notebook"
    participant Klink as "Klink Converter"
    participant Sphinx as "Sphinx"
    participant HTML as "HTML Output"
    
    NB->>Klink: Source notebook (.ipynb)
    Klink->>Sphinx: Converted content
    Sphinx->>HTML: Rendered documentation
    
    Note over Klink: convert_notebooks() function
```

The `klink.convert_notebooks()` function in `docs/source/conf.py` processes notebooks during the documentation build. This allows the inclusion of executable code examples and interactive tutorials in the documentation.

Sources: [docs/source/conf.py:31-34]().

## Theme Customization

The FFN documentation uses the Klink theme for styling and additional functionality:

```python
html_theme_path = ["_themes/klink"]
html_theme = "klink"
html_theme_options = {"github": "pmorissette/ffn", "analytics_id": "UA-52308448-1"}
```

The theme provides GitHub integration and Google Analytics tracking for the documentation site.

Sources: [docs/source/conf.py:36-38]().

## Contributing to Documentation

To contribute to the FFN documentation:

1. Set up the development environment with `make develop`
2. Make changes to RST files, notebooks, or Python docstrings
3. Build documentation locally with `make docs`
4. Preview changes with `make serve`
5. Submit a pull request with your changes

Documentation should follow the existing style and structure to maintain consistency.

Sources: [Makefile:5-6](). [Makefile:30-46]().

---

# Page: Package Configuration

# Package Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page documents the package configuration system for the FFN library, focusing on how the package is structured, built, and distributed. This information is essential for maintainers and contributors who need to understand the build system and packaging process. For information about building and testing the package, see [Building and Testing](#5.1), and for details about the automated build process, see [CI/CD Pipeline](#5.2).

## Configuration Files Overview

FFN uses modern Python packaging tools and standards, with three key configuration files:

```mermaid
graph LR
    A["pyproject.toml"] --> B["Python Package Build System"]
    C["setup.py"] --> B
    D["MANIFEST.in"] --> B
    B --> E["Python Package Distributions"]
```

**Diagram: FFN Package Configuration Files**

Sources: [pyproject.toml:1-74](), [setup.py:1-3](), [MANIFEST.in:1-17]()

## Primary Configuration (pyproject.toml)

The `pyproject.toml` file is the central configuration file for FFN, following Python packaging standards (PEP 517/518). It defines the build system requirements, project metadata, dependencies, and tool configurations.

### Build System Configuration

```mermaid
graph TD
    A["pyproject.toml [build-system]"] --> B["setuptools.build_meta"]
    A --> C["Build Requirements"]
    C --> D["oldest-supported-numpy"]
    C --> E["setuptools"]
    C --> F["wheel"]
```

**Diagram: Build System Configuration**

Sources: [pyproject.toml:1-7]()

### Project Metadata and Dependencies

The project metadata section defines essential information about the package:

| Metadata Item | Value |
|---------------|-------|
| Name | ffn |
| Description | Financial functions for Python |
| Version | 1.1.2 |
| License | MIT License |
| Python Requirement | >=3.9 |
| Author | Philippe Morissette |

The package has the following runtime dependencies:

| Package | Version Requirement |
|---------|---------------------|
| decorator | >=5.0.7 |
| matplotlib | >=1 |
| numpy | (any version) |
| pandas | >=0.19 |
| scikit-learn | >=0.15 |
| scipy | >=0.15 |
| tabulate | >=0.7.5 |
| yfinance | >=0.2 |

Sources: [pyproject.toml:9-48]()

### Optional Dependencies

FFN defines two sets of optional dependencies:

1. **Development Dependencies** (`dev`):
   - build
   - ruff (>=0.5.0,<0.12)
   - pytest
   - pytest-cov
   - setuptools
   - twine
   - wheel

2. **Testing Dependencies** (`test`):
   - pytest
   - pytest-cov

These can be installed with `pip install ffn[dev]` or `pip install ffn[test]` respectively.

Sources: [pyproject.toml:50-63]()

### Project URLs

```mermaid
graph LR
    A["FFN Package"] --> B["GitHub Repository<br>github.com/pmorissette/ffn"]
    A --> C["Documentation<br>pmorissette.github.io/ffn"]
```

**Diagram: Project URLs**

Sources: [pyproject.toml:65-67]()

### Code Quality Tools Configuration

FFN uses Ruff for linting and code formatting with the following configuration:
- Maximum line length: 180 characters
- Special exceptions for `__init__.py` files:
  - F401: Unused imports (allowed)
  - F403: Wildcard imports (allowed)

Sources: [pyproject.toml:69-73]()

## Compatibility Shim (setup.py)

The `setup.py` file serves as a minimal compatibility shim for tools that still expect this file to be present:

```
# setup.py shim for use with applications that require it.
__import__("setuptools").setup()
```

This approach maintains backward compatibility while keeping all actual configuration in `pyproject.toml`.

Sources: [setup.py:1-3]()

## Source Distribution Configuration (MANIFEST.in)

The `MANIFEST.in` file controls what files are included in or excluded from the source distribution.

```mermaid
graph TD
    A["MANIFEST.in"] --> B["Include"]
    A --> C["Exclude"]
    
    B --> D["FFN Package<br>graft ffn"]
    B --> E["LICENSE"]
    B --> F["README.md"]
    B --> G["pyproject.toml"]
    
    C --> H["Documentation<br>prune docs"]
    C --> I["Tests<br>prune tests"]
    C --> J["Temporary Files<br>global-exclude"]
```

**Diagram: Source Distribution File Selection**

Sources: [MANIFEST.in:1-17]()

## Package Build and Distribution Workflow

The following diagram illustrates how the configuration files interact with the build system:

```mermaid
graph TD
    A["Source Code"] --> B["Build Process"]
    C["pyproject.toml"] --> B
    D["setup.py"] --> B
    E["MANIFEST.in"] --> B
    
    B --> F["Source Distribution<br>.tar.gz"]
    B --> G["Wheel Distribution<br>.whl"]
    
    F --> H["PyPI"]
    G --> H
    
    H --> I["End User<br>pip install ffn"]
    
    J["Development Mode<br>pip install -e ."] --> A
```

**Diagram: Package Build and Distribution Workflow**

Sources: [pyproject.toml:1-74](), [setup.py:1-3](), [MANIFEST.in:1-17]()

## Integration with Development Workflow

The package configuration integrates with the development workflow as follows:

```mermaid
graph TD
    A["Developer"] --> B["Clone Repository"]
    B --> C["Install Dev Dependencies<br>pip install -e .[dev]"]
    C --> D["Make Changes"]
    D --> E["Run Tests<br>pytest"]
    E --> F["Lint Code<br>ruff check"]
    F --> G["Build Package<br>python -m build"]
    G --> H["Create Pull Request"]
```

**Diagram: Development Workflow**

Sources: [pyproject.toml:50-63]()

## Relationship to CI/CD Pipeline

The package configuration is closely linked to the CI/CD pipeline (detailed in [CI/CD Pipeline](#5.2)). The CI pipeline uses the configuration in `pyproject.toml` to:

1. Install dependencies
2. Run tests
3. Perform code quality checks
4. Build distribution packages
5. Deploy to PyPI (for tagged releases)

Sources: [pyproject.toml:1-74]()