<!-- source: DeepWiki mcp.deepwiki.com · repo pmorissette/ffn · page 1 Overview · fetched 2026-11-12 -->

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

