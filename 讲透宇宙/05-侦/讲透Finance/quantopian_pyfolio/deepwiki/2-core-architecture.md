<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/pyfolio · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/plotting.py](pyfolio/plotting.py)
- [pyfolio/tears.py](pyfolio/tears.py)
- [pyfolio/tests/test_timeseries.py](pyfolio/tests/test_timeseries.py)
- [pyfolio/timeseries.py](pyfolio/timeseries.py)
- [pyfolio/utils.py](pyfolio/utils.py)

</details>



This document provides a high-level overview of pyfolio's core architecture, explaining how the different components interact to deliver portfolio performance and risk analysis. For information about how to use pyfolio for specific types of analysis, see [Tear Sheets](#2.1) and [Specialized Analysis Modules](#3).

## Component Overview

Pyfolio is built around a modular architecture that separates data processing, analysis, and visualization into distinct components. This design allows for flexibility in analyzing different aspects of portfolio performance while maintaining a consistent interface.

```mermaid
graph TD
    subgraph "Core Components"
        tears["tears.py"]
        plotting["plotting.py"]
        timeseries["timeseries.py"]
        utils["utils.py"]
        pos["pos.py"]
        txn["txn.py"]
        round_trips["round_trips.py"]
        perf_attrib["perf_attrib.py"]
        capacity["capacity.py"]
    end

    subgraph "External Dependencies"
        empyrical["empyrical"]
        pandas["pandas"]
        numpy["numpy"]
        matplotlib["matplotlib"]
        seaborn["seaborn"]
    end

    tears --> plotting
    tears --> timeseries
    tears --> utils
    tears --> pos
    tears --> txn
    tears --> round_trips
    tears --> capacity
    tears --> perf_attrib
    
    plotting --> utils
    timeseries --> empyrical
    pos --> utils
    txn --> utils
    
    empyrical --> pandas
    empyrical --> numpy
    plotting --> matplotlib
    plotting --> seaborn
```

The core architecture is organized around several key modules:

1. **tears.py** - Central orchestration module that coordinates the creation of tear sheets
2. **plotting.py** - Contains visualization functions for creating charts and plots
3. **timeseries.py** - Provides time series analysis of portfolio returns
4. **utils.py** - Contains utility functions used throughout the codebase
5. **pos.py** - Handles position analysis (portfolio allocations, exposures)
6. **txn.py** - Processes transaction data and calculates turnover
7. **round_trips.py** - Analyzes trade round trips (entry and exit pairs)
8. **perf_attrib.py** - Performs performance attribution analysis
9. **capacity.py** - Evaluates portfolio capacity

Sources: [pyfolio/tears.py:15-34](), [pyfolio/plotting.py:33-38](), [pyfolio/utils.py:26-29]()

## Data Flow

The data flow in pyfolio follows a consistent pattern from inputs through processing to visualization:

```mermaid
flowchart TD
    subgraph "Input Data"
        returns["Returns"]
        positions["Positions"]
        transactions["Transactions"]
        benchmark["Benchmark Returns"]
        factor_returns["Factor Returns"]
        market_data["Market Data"]
    end

    subgraph "Processing Modules"
        timeseries_proc["timeseries.py<br>Performance Metrics"]
        pos_proc["pos.py<br>Position Analysis"]
        txn_proc["txn.py<br>Transaction Analysis"]
        round_trips_proc["round_trips.py<br>Round Trip Analysis"]
        perf_attrib_proc["perf_attrib.py<br>Performance Attribution"]
        capacity_proc["capacity.py<br>Capacity Analysis"]
    end

    subgraph "Tear Sheet Generation"
        full_tear["create_full_tear_sheet()"]
        simple_tear["create_simple_tear_sheet()"]
        returns_tear["create_returns_tear_sheet()"]
        pos_tear["create_position_tear_sheet()"]
        txn_tear["create_txn_tear_sheet()"]
        round_trip_tear["create_round_trip_tear_sheet()"]
        perf_attrib_tear["create_perf_attrib_tear_sheet()"]
    end

    returns --> timeseries_proc
    positions --> pos_proc
    transactions --> txn_proc
    transactions --> round_trips_proc
    market_data --> capacity_proc
    factor_returns --> perf_attrib_proc
    
    timeseries_proc --> returns_tear
    pos_proc --> pos_tear
    txn_proc --> txn_tear
    round_trips_proc --> round_trip_tear
    perf_attrib_proc --> perf_attrib_tear
    capacity_proc --> full_tear
    
    returns_tear --> full_tear
    returns_tear --> simple_tear
    pos_tear --> full_tear
    pos_tear --> simple_tear
    txn_tear --> full_tear
    txn_tear --> simple_tear
    round_trip_tear --> full_tear
    perf_attrib_tear --> full_tear
```

1. **Input Data**: Users provide portfolio data, which can include returns, positions, transactions, benchmark returns, factor returns, and market data.

2. **Processing Modules**: These modules analyze different aspects of portfolio performance:
   - `timeseries.py` calculates performance metrics like Sharpe ratio and drawdowns
   - `pos.py` analyzes portfolio positions and exposures
   - `txn.py` processes transaction data and calculates turnover
   - `round_trips.py` identifies and analyzes round-trip trades
   - `perf_attrib.py` attributes performance to different factors
   - `capacity.py` evaluates the capacity limits of a strategy

3. **Tear Sheet Generation**: Functions in `tears.py` generate visualizations using `plotting.py` to create different types of tear sheets.

Sources: [pyfolio/tears.py:55-227](), [pyfolio/timeseries.py:692-739](), [pyfolio/plotting.py:142-183]()

## Tear Sheet Orchestration

The tear sheet system is organized hierarchically, with the `create_full_tear_sheet()` function at the top level, coordinating the creation of specialized tear sheets:

```mermaid
graph TD
    create_full_tear["create_full_tear_sheet()"]
    create_simple_tear["create_simple_tear_sheet()"]
    
    subgraph "Specialized Tear Sheets"
        create_returns_tear["create_returns_tear_sheet()"]
        create_position_tear["create_position_tear_sheet()"]
        create_txn_tear["create_txn_tear_sheet()"]
        create_round_trip_tear["create_round_trip_tear_sheet()"]
        create_interesting_tear["create_interesting_times_tear_sheet()"]
        create_perf_attrib_tear["create_perf_attrib_tear_sheet()"]
        create_capacity_tear["create_capacity_tear_sheet()"]
    end
    
    create_full_tear --> create_returns_tear
    create_full_tear --> create_position_tear
    create_full_tear --> create_txn_tear
    create_full_tear --> create_round_trip_tear
    create_full_tear --> create_interesting_tear
    create_full_tear --> create_perf_attrib_tear
    create_full_tear --> create_capacity_tear
    
    create_simple_tear --> create_returns_tear
    create_simple_tear --> create_position_tear
    create_simple_tear --> create_txn_tear
```

The `create_full_tear_sheet()` function (in `tears.py`) orchestrates the creation of various specialized tear sheets:

1. **Returns Tear Sheet**: Created by `create_returns_tear_sheet()`, analyzes return performance metrics
2. **Position Tear Sheet**: Created by `create_position_tear_sheet()`, analyzes portfolio positions
3. **Transaction Tear Sheet**: Created by `create_txn_tear_sheet()`, analyzes trading activity
4. **Round Trip Tear Sheet**: Created by `create_round_trip_tear_sheet()`, analyzes complete trades
5. **Interesting Times Tear Sheet**: Created by `create_interesting_times_tear_sheet()`, examines performance during notable market events
6. **Performance Attribution Tear Sheet**: Created by `create_perf_attrib_tear_sheet()`, breaks down returns by factors
7. **Capacity Tear Sheet**: Created by `create_capacity_tear_sheet()`, analyzes strategy capacity

The `create_simple_tear_sheet()` provides a more streamlined analysis focusing on returns, positions, and transactions.

Sources: [pyfolio/tears.py:55-227](), [pyfolio/tears.py:230-406](), [pyfolio/tears.py:409-595]()

## Key Function Relationships

The following diagram shows the key function relationships in pyfolio, focusing on the most important functions and their dependencies:

```mermaid
flowchart TD
    subgraph "Tear Sheet Functions"
        create_full_tear["create_full_tear_sheet()"]
        create_returns_tear["create_returns_tear_sheet()"]
        show_perf_stats["show_perf_stats()"]
    end
    
    subgraph "Performance Analysis"
        perf_stats["perf_stats()"]
        calc_bootstrap["calc_bootstrap()"]
        rolling_beta["rolling_beta()"]
        rolling_sharpe["rolling_sharpe()"]
        gen_drawdown_table["gen_drawdown_table()"]
    end
    
    subgraph "Visualization Functions"
        plot_rolling_returns["plot_rolling_returns()"]
        plot_drawdown_periods["plot_drawdown_periods()"]
        plot_monthly_returns["plot_monthly_returns_heatmap()"]
        plot_annual_returns["plot_annual_returns()"]
    end
    
    create_full_tear --> create_returns_tear
    create_returns_tear --> show_perf_stats
    create_returns_tear --> plot_rolling_returns
    create_returns_tear --> plot_drawdown_periods
    create_returns_tear --> plot_monthly_returns
    create_returns_tear --> plot_annual_returns
    
    show_perf_stats --> perf_stats
    perf_stats --> calc_bootstrap
    plot_rolling_returns --> rolling_beta
    plot_drawdown_periods --> gen_drawdown_table
    show_perf_stats --> rolling_sharpe
```

This function hierarchy ensures that:

1. High-level tear sheet functions call specialized tear sheet functions
2. Specialized tear sheet functions call both analysis and visualization functions
3. Analysis functions calculate metrics which are then displayed by visualization functions

Sources: [pyfolio/tears.py:180-195](), [pyfolio/tears.py:466-472](), [pyfolio/plotting.py:520-583]()

## Data Structures and Interfaces

Pyfolio uses consistent data structures throughout the codebase to represent portfolio data:

| Data Type | Format | Description |
|-----------|--------|-------------|
| Returns | `pd.Series` | Daily non-cumulative returns with datetime index |
| Positions | `pd.DataFrame` | Daily position values with datetime index, securities as columns, and 'cash' column for cash position |
| Transactions | `pd.DataFrame` | Individual trades with columns for 'symbol', 'amount', 'price', and datetime index |
| Benchmark Returns | `pd.Series` | Daily non-cumulative returns of benchmark with datetime index |
| Factor Returns | `pd.DataFrame` | Daily non-cumulative returns of factors with datetime index and factors as columns |

Example position DataFrame:
```
                      'AAPL'      'MSFT'       cash
2004-01-09        13939.3800  -14012.9930   711.5585
2004-01-12        14492.6300  -14624.8700    27.1821
2004-01-13       -13853.2800   13653.6400   -43.6375
```

Example transaction DataFrame:
```
                           amount    price    symbol
2004-01-09 12:18:01          483    324.12    'AAPL'
2004-01-09 12:18:01          122     83.10    'MSFT'
2004-01-13 14:12:23          -75    340.43    'AAPL'
```

These standardized data structures allow pyfolio functions to work together seamlessly and provide a clear interface for users.

Sources: [pyfolio/tears.py:84-114](), [pyfolio/utils.py:114-167]()

## Integration with External Systems

Pyfolio is designed to integrate with external systems, particularly Zipline, a backtesting engine:

```mermaid
flowchart LR
    subgraph "External Systems"
        zipline["Zipline<br>Backtester"]
        empyrical["Empyrical<br>Performance Metrics"]
    end
    
    subgraph "Pyfolio"
        utils["utils.py"]
        extract_func["extract_rets_pos_txn_from_zipline()"]
        tears["tears.py"]
        timeseries["timeseries.py"]
    end
    
    zipline -- "Backtest Results" --> extract_func
    extract_func --> utils
    utils --> tears
    empyrical <--> timeseries
    
    tears -- "Tear Sheets" --> output["Visualizations"]
```

The integration is facilitated by several key functions:

1. `extract_rets_pos_txn_from_zipline()` in `utils.py` extracts returns, positions, and transactions from Zipline backtest results
2. Pyfolio leverages the `empyrical` package for many performance metrics rather than implementing them directly
3. The processed data is then passed to tear sheet functions to generate visualizations

This integration allows for a seamless workflow from backtesting to performance analysis without requiring data format conversions.

Sources: [pyfolio/utils.py:114-167](), [pyfolio/timeseries.py:15-35]()

## Visualization Framework

Pyfolio has a robust visualization framework built on matplotlib and seaborn, with customizations for financial analysis:

```mermaid
flowchart TD
    subgraph "Visualization Framework"
        customize["@customize Decorator"]
        plotting_context["plotting_context()"]
        axes_style["axes_style()"]
    end
    
    subgraph "Plot Functions"
        rolling_returns["plot_rolling_returns()"]
        drawdown["plot_drawdown_periods()"]
        monthly["plot_monthly_returns_heatmap()"]
        holdings["plot_holdings()"]
        exposures["plot_exposures()"]
    end
    
    customize --> plotting_context
    customize --> axes_style
    
    plotting_context --> rolling_returns
    plotting_context --> drawdown
    plotting_context --> monthly
    plotting_context --> holdings
    plotting_context --> exposures
```

Key components of the visualization framework:

1. **@customize Decorator**: Applied to tear sheet functions to set consistent plotting styles
2. **plotting_context()**: Sets up the plotting context for consistent appearance
3. **axes_style()**: Configures the axes style for all plots
4. **Plot Functions**: Specialized plotting functions for different aspects of portfolio analysis

This framework ensures that all visualizations have a consistent appearance and follow financial visualization best practices.

Sources: [pyfolio/plotting.py:43-140](), [pyfolio/plotting.py:712-836]()

## Error Handling and Validation

Pyfolio implements various validation and error handling mechanisms:

1. **Input Validation**: Checks for required inputs and their formats
2. **Data Alignment**: Ensures returns and benchmark data are properly aligned
3. **Intraday Detection**: Automatically detects and handles intraday strategies
4. **NaN Handling**: Robust handling of missing data in time series

For example, the `check_intraday()` function in `utils.py` intelligently detects if a strategy is intraday and adjusts position data accordingly:

```python
def check_intraday(estimate, returns, positions, transactions):
    """Logic for checking if a strategy is intraday and processing it."""
    if estimate == 'infer':
        if positions is not None and transactions is not None:
            if detect_intraday(positions, transactions):
                warnings.warn('Detected intraday strategy; inferring positions from transactions')
                return estimate_intraday(returns, positions, transactions)
            else:
                return positions
        else:
            return positions
    # [...more code...]
```

This ensures accurate analysis regardless of the trading frequency of the strategy.

Sources: [pyfolio/utils.py:240-312](), [pyfolio/tears.py:171-178]()

## Performance Considerations

Pyfolio implements several optimizations to ensure efficient performance analysis:

1. **Caching**: Avoids redundant calculations when generating multiple tear sheets
2. **Vectorization**: Uses pandas and numpy vectorized operations for efficient computation
3. **Lazy Evaluation**: Computes certain metrics only when needed
4. **Bootstrap Sampling**: Efficient implementation of bootstrap analysis for performance metrics

Performance-critical functions like `rolling_beta()` and `rolling_sharpe()` in `timeseries.py` are optimized for handling large datasets.

Sources: [pyfolio/timeseries.py:507-548](), [pyfolio/timeseries.py:1050-1074]()

## Summary

Pyfolio's architecture is designed around modular components that separate concerns:

1. **Data Processing**: Efficient handling of returns, positions, and transactions
2. **Analysis**: Calculation of performance metrics and risk indicators
3. **Visualization**: Generation of informative tear sheets and plots
4. **Integration**: Seamless connection with backtesting and other systems

This architecture allows users to analyze different aspects of portfolio performance with a consistent interface, while maintaining flexibility to extend the analysis as needed.

The main entry point for most users is the `create_full_tear_sheet()` function, which orchestrates the creation of specialized tear sheets to provide a comprehensive analysis of portfolio performance.

---

