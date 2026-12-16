<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/pyfolio · page 4 Integration with External Systems · fetched 2026-11-12 -->

# Integration with External Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/examples/single_stock_example.ipynb](pyfolio/examples/single_stock_example.ipynb)
- [pyfolio/examples/slippage_example.ipynb](pyfolio/examples/slippage_example.ipynb)
- [pyfolio/examples/zipline_algo_example.ipynb](pyfolio/examples/zipline_algo_example.ipynb)
- [pyfolio/utils.py](pyfolio/utils.py)

</details>



This page documents how pyfolio integrates with external systems such as Zipline (backtesting framework), Empyrical (performance metrics), data providers, and visualization tools. It covers the integration mechanisms, key functions, and workflows that allow pyfolio to work seamlessly with these external components.

## Overview of Integration Architecture

Pyfolio is designed with modular integration points that enable it to work with various external systems. The library primarily integrates with:

1. **Zipline** - For consuming backtest results directly
2. **Empyrical** - For performance metric calculations
3. **Custom Data Sources** - Through the returns function registration mechanism
4. **Pandas & Matplotlib** - For data manipulation and visualization

### Integration Architecture Diagram

```mermaid
flowchart TB
    subgraph "External Systems"
        zipline["Zipline Backtesting"]
        empyrical["Empyrical Metrics"]
        data["Custom Data Sources"]
        pandas["Pandas"]
        matplotlib["Matplotlib"]
    end
    
    subgraph "PyFolio"
        utils["utils.py"]
        tears["tears.py"]
        timeseries["timeseries.py"]
        plotting["plotting.py"]
        perf_attrib["perf_attrib.py"]
    end
    
    zipline -->|"Backtest Results"| utils
    utils -->|"extract_rets_pos_txn_from_zipline"| tears
    
    data -->|"Custom Data"| utils
    utils -->|"register_return_func/get_symbol_rets"| tears
    
    empyrical -->|"Performance Metrics"| timeseries
    empyrical -->|"Factor Analysis"| perf_attrib
    
    pandas -->|"Data Structures"| utils
    pandas -->|"Data Manipulation"| tears
    
    matplotlib -->|"Visualization"| plotting
```

Sources: [pyfolio/utils.py:114-167](), [pyfolio/examples/zipline_algo_example.ipynb:49-59]()

## Zipline Integration

Zipline is a popular backtesting library that allows users to develop and test trading algorithms. Pyfolio integrates with Zipline by providing functionality to directly consume Zipline backtest results and generate performance analysis tear sheets.

### Zipline Data Extraction

The core of this integration is the `extract_rets_pos_txn_from_zipline` function in `utils.py`, which extracts returns, positions, and transactions from Zipline backtest results. This function processes the backtest output and converts it into a format that pyfolio can analyze.

```mermaid
sequenceDiagram
    participant User
    participant Zipline as "Zipline"
    participant Utils as "utils.py"
    participant Tears as "tears.py"
    participant Output as "Tear Sheets"
    
    User->>Zipline: Run backtest algorithm
    Zipline->>User: Return backtest data
    User->>Utils: extract_rets_pos_txn_from_zipline(backtest)
    Utils->>Utils: Process returns data
    Utils->>Utils: Extract positions data
    Utils->>Utils: Format transactions data
    Utils->>User: returns, positions, transactions
    User->>Tears: create_full_tear_sheet(returns, positions, transactions)
    Tears->>Output: Generate performance analysis
```

Sources: [pyfolio/utils.py:114-167](), [pyfolio/examples/zipline_algo_example.ipynb:49-59]()

### Example Zipline Integration Workflow

The typical workflow for integrating Zipline with pyfolio involves:

1. Running a trading algorithm using Zipline
2. Extracting performance data using `extract_rets_pos_txn_from_zipline`
3. Passing the extracted data to one of pyfolio's tear sheet functions

The following code pattern demonstrates this workflow:

```python
# Run Zipline backtest
backtest = my_algo.run()

# Extract data for pyfolio
returns, positions, transactions = pyfolio.utils.extract_rets_pos_txn_from_zipline(backtest)

# Generate performance analysis
pyfolio.tears.create_full_tear_sheet(returns, positions, transactions)
```

Sources: [pyfolio/utils.py:141-147](), [pyfolio/examples/zipline_algo_example.ipynb:49-59]()

## Custom Data Source Integration

Pyfolio provides a flexible mechanism for integrating with custom data sources through its `register_return_func` and `get_symbol_rets` functions. This allows users to define how pyfolio retrieves return data, enabling integration with any data provider.

### Returns Function Registration

The `register_return_func` function allows users to register a custom function for retrieving returns data. This function will be called whenever pyfolio needs to fetch returns for a particular asset.

```mermaid
flowchart LR
    subgraph "Custom Data Sources"
        yahoo["Yahoo Finance"]
        quandl["Quandl"]
        user_source["User Data Source"]
    end
    
    subgraph "PyFolio"
        register["register_return_func()"]
        settings["SETTINGS Dict"]
        get_rets["get_symbol_rets()"]
        tearsheets["Tear Sheet Functions"]
    end
    
    yahoo -->|"Custom Adapter"| register
    quandl -->|"Custom Adapter"| register
    user_source -->|"Custom Adapter"| register
    
    register -->|"Stores function"| settings
    get_rets -->|"Retrieves function"| settings
    get_rets -->|"Fetches data"| tearsheets
```

Sources: [pyfolio/utils.py:438-458](), [pyfolio/utils.py:461-486](), [pyfolio/examples/single_stock_example.ipynb:46]()

### Implementing a Custom Data Source

To implement a custom data source, users need to:

1. Create a function that retrieves returns data for a given symbol
2. Register this function using `register_return_func`
3. Use pyfolio's analysis functions which will automatically use the registered function

The custom function must have the following signature:

```python
def custom_returns_func(symbol, start=None, end=None):
    # Retrieve returns data for the symbol
    # Return a pandas Series with datetime index
```

After registration, all calls to `get_symbol_rets` will use the custom function:

```python
# Register custom function
pyfolio.utils.register_return_func(custom_returns_func)

# Use in analysis - will call custom_returns_func
returns = pyfolio.utils.get_symbol_rets('AAPL')
```

Sources: [pyfolio/utils.py:438-458](), [pyfolio/utils.py:461-486]()

## Empyrical Integration

Pyfolio integrates with Empyrical, a library for financial risk and performance metrics. This integration allows pyfolio to leverage sophisticated performance calculations without reimplementing them.

### Performance Metrics Integration

Pyfolio imports functions from Empyrical for calculating various performance metrics used in tear sheets. The primary integration point is through the `default_returns_func` import.

```mermaid
flowchart TB
    subgraph "Empyrical"
        emp_utils["empyrical.utils"]
        emp_metrics["Performance Metrics"]
        emp_factor["Factor Analysis"]
    end
    
    subgraph "PyFolio"
        utils["utils.py"]
        timeseries["timeseries.py"]
        perf_attrib["perf_attrib.py"]
        tears["tears.py"]
    end
    
    emp_utils -->|"default_returns_func"| utils
    emp_metrics -->|"Sharpe, Sortino, etc."| timeseries
    emp_factor -->|"Factor Analysis"| perf_attrib
    
    timeseries -->|"Performance Metrics"| tears
    perf_attrib -->|"Attribution Analysis"| tears
```

Sources: [pyfolio/utils.py:26](), [pyfolio/utils.py:427-429]()

## Visualization Integration

Pyfolio integrates with Matplotlib and Seaborn for visualization capabilities. This integration enables the creation of sophisticated performance visualizations in tear sheets.

### Matplotlib Integration

The library uses Matplotlib for generating all charts and plots in tear sheets. It provides custom formatting functions and helper utilities to create consistent visualizations.

```mermaid
flowchart LR
    subgraph "Visualization Libraries"
        matplotlib["Matplotlib"]
        cm["matplotlib.pyplot.cm"]
        seaborn["Seaborn"]
    end
    
    subgraph "PyFolio"
        plotting["plotting.py"]
        utils["utils.py"]
        tears["tears.py"]
    end
    
    matplotlib -->|"Plot creation"| plotting
    cm -->|"Color management"| utils
    seaborn -->|"Enhanced visuals"| plotting
    
    plotting -->|"Visualization functions"| tears
    utils -->|"Formatting helpers"| plotting
```

Sources: [pyfolio/utils.py:21-22](), [pyfolio/utils.py:489-541]()

## Integration Workflow Example

The following diagram shows a complete workflow integrating pyfolio with external systems:

```mermaid
sequenceDiagram
    participant User
    participant Zipline
    participant PyFolio
    participant Empyrical
    participant Matplotlib
    
    User->>Zipline: Configure and run trading algorithm
    Zipline->>User: Returns backtest results (returns, positions, transactions)
    User->>PyFolio: extract_rets_pos_txn_from_zipline(backtest)
    PyFolio->>PyFolio: Process data
    PyFolio->>Empyrical: Calculate performance metrics
    Empyrical->>PyFolio: Return metrics (Sharpe, drawdowns, etc.)
    PyFolio->>Matplotlib: Generate visualization
    Matplotlib->>PyFolio: Return plots
    PyFolio->>User: Display tear sheets
```

Sources: [pyfolio/utils.py:114-167](), [pyfolio/examples/zipline_algo_example.ipynb:49-59]()

## Format Conversion Utilities

Pyfolio provides several utility functions that facilitate integration by converting between different formats and data structures.

### Key Conversion Functions

- `extract_rets_pos_txn_from_zipline`: Converts Zipline backtest results into returns, positions, and transactions formats used by pyfolio
- `estimate_intraday`: Estimates intraday positions for strategies that don't hold positions overnight
- `check_intraday`: Determines if a strategy is intraday and processes the data accordingly
- `to_utc`: Converts timestamps to UTC timezone for consistency
- `format_asset`: Formats Zipline asset objects for display in tear sheets

Sources: [pyfolio/utils.py:81-96](), [pyfolio/utils.py:114-167](), [pyfolio/utils.py:315-373](), [pyfolio/utils.py:406-416]()

## Summary

Pyfolio's integration mechanisms allow it to work seamlessly with external systems:

1. **Zipline Integration**: Direct consumption of backtest results through the `extract_rets_pos_txn_from_zipline` function
2. **Custom Data Sources**: Flexible data retrieval through the `register_return_func` mechanism
3. **Empyrical Integration**: Leverage of sophisticated performance metrics through direct imports
4. **Visualization Integration**: Creation of informative charts through Matplotlib integration

These integration points make pyfolio a versatile tool that can be incorporated into various financial analysis workflows, whether using Zipline for backtesting or custom data sources for live trading analysis.

---

