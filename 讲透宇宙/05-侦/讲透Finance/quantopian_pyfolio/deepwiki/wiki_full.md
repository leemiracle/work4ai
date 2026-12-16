# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [WHATSNEW.md](WHATSNEW.md)
- [docs/whatsnew.md](docs/whatsnew.md)
- [pyfolio/__init__.py](pyfolio/__init__.py)
- [setup.py](setup.py)
- [versioneer.py](versioneer.py)

</details>



PyFolio is a Python library for performance and risk analysis of financial portfolios. Developed by Quantopian Inc., it provides a comprehensive set of tools to evaluate trading strategies through visualizations and statistical metrics. This document provides a high-level overview of PyFolio's architecture, components, and functionality.

At its core, PyFolio takes portfolio performance data (such as returns, positions, and transactions) and generates "tear sheets" - collections of visualizations and metrics that help assess different aspects of trading strategy performance. PyFolio works seamlessly with the [Zipline](https://www.zipline.io/) backtesting library but can be used independently with any source of portfolio data.

For detailed information about specific components, see [Core Architecture](#2) or [Specialized Analysis Modules](#3).

Sources: [setup.py:9-21](), [README.md:8-20]()

## System Architecture

PyFolio follows a modular architecture where distinct components work together to process financial data and generate performance visualizations. The system is organized around core analysis modules and a tear sheet generation system that orchestrates the creation of various reports.

```mermaid
graph TD
    subgraph "Core Components"
        tears["tears.py (Tear Sheet Generation)"]
        plotting["plotting.py (Visualization)"]
        timeseries["timeseries.py (Returns Analysis)"]
        utils["utils.py (Helper Functions)"]
        pos["pos.py (Position Analysis)"]
        txn["txn.py (Transaction Analysis)"]
        perf_attrib["perf_attrib.py (Performance Attribution)"]
        round_trips["round_trips.py (Round Trip Analysis)"]
        capacity["capacity.py (Strategy Capacity)"]
    end

    subgraph "External Dependencies"
        empyrical["empyrical (Performance Metrics)"]
        pandas["pandas (Data Structures)"]
        numpy["numpy (Numerical Operations)"]
        matplotlib["matplotlib (Base Plotting)"]
        seaborn["seaborn (Enhanced Visualization)"]
    end

    tears --> plotting
    tears --> timeseries
    tears --> pos
    tears --> txn
    tears --> perf_attrib
    tears --> round_trips
    tears --> capacity
    tears --> utils
    
    plotting --> utils
    timeseries --> empyrical
    pos --> utils
    txn --> utils
    perf_attrib --> empyrical
    round_trips --> txn
    capacity --> txn
```

The architecture centers around the tear sheet generation system (`tears.py`), which coordinates the creation of various reports by calling specialized analysis modules. Each module focuses on a specific aspect of portfolio analysis:

- **tears.py**: Central orchestration for creating comprehensive tear sheets
- **plotting.py**: Visualization functions for creating plots
- **timeseries.py**: Time series analysis of returns data
- **pos.py**: Analysis of portfolio positions and exposures
- **txn.py**: Transaction analysis and turnover calculations
- **perf_attrib.py**: Performance attribution to factors
- **round_trips.py**: Analysis of completed trades
- **capacity.py**: Assessment of strategy capacity
- **utils.py**: Utility functions supporting other modules

Sources: [pyfolio/__init__.py:1-19](), [setup.py:44-54]()

## Data Flow

PyFolio processes financial data through a pipeline that transforms raw inputs into visual tear sheets. Understanding this data flow is essential to effectively using the library.

```mermaid
flowchart LR
    subgraph "Input Data"
        returns["Returns Time Series"]
        positions["Position Records"]
        transactions["Transaction Records"]
        benchmark["Benchmark Returns"]
        factors["Risk Factors"]
    end
    
    subgraph "Processing Pipeline"
        process_returns["Returns Analysis\n(timeseries.py)"]
        process_positions["Position Analysis\n(pos.py)"]
        process_transactions["Transaction Analysis\n(txn.py)"]
        process_roundtrips["Round Trip Analysis\n(round_trips.py)"]
        process_attribution["Performance Attribution\n(perf_attrib.py)"]
        process_capacity["Capacity Analysis\n(capacity.py)"]
    end
    
    subgraph "Visualization (Tear Sheets)"
        returns_tear["Returns Tear Sheet"]
        positions_tear["Positions Tear Sheet"]
        txn_tear["Transactions Tear Sheet"]
        roundtrip_tear["Round Trip Tear Sheet"]
        perf_attrib_tear["Performance Attribution Tear Sheet"]
        capacity_tear["Capacity Tear Sheet"]
        full_tear["Full Tear Sheet"]
    end
    
    returns --> process_returns
    positions --> process_positions
    transactions --> process_transactions
    transactions --> process_roundtrips
    returns --> process_attribution
    factors --> process_attribution
    transactions --> process_capacity
    positions --> process_capacity
    
    process_returns --> returns_tear
    process_positions --> positions_tear
    process_transactions --> txn_tear
    process_roundtrips --> roundtrip_tear
    process_attribution --> perf_attrib_tear
    process_capacity --> capacity_tear
    
    returns_tear --> full_tear
    positions_tear --> full_tear
    txn_tear --> full_tear
    roundtrip_tear --> full_tear
    perf_attrib_tear --> full_tear
    capacity_tear --> full_tear
```

The data flow begins with various input data types:
- **Returns**: Time series of portfolio returns (required)
- **Positions**: Records of portfolio holdings over time (optional)
- **Transactions**: Records of trades (optional)
- **Benchmark Returns**: Returns of a comparison benchmark (optional)
- **Risk Factors**: Factor returns for attribution analysis (optional)

These inputs are processed by specialized analysis modules, which calculate metrics and prepare data for visualization. The results are then rendered as tear sheets - comprehensive visual reports that help evaluate different aspects of portfolio performance.

Sources: [README.md:15-21]()

## Tear Sheet Hierarchy

Tear sheets are the primary output of PyFolio. They provide visualizations and metrics to assess different aspects of portfolio performance. PyFolio offers several specialized tear sheets that can be used individually or combined into a comprehensive full tear sheet.

```mermaid
graph TD
    full["create_full_tear_sheet\n(Comprehensive Analysis)"]
    simple["create_simple_tear_sheet\n(Basic Analysis)"]
    returns["create_returns_tear_sheet\n(Returns Analysis)"]
    positions["create_position_tear_sheet\n(Position Analysis)"]
    txn["create_txn_tear_sheet\n(Transaction Analysis)"]
    roundtrip["create_round_trip_tear_sheet\n(Round Trip Analysis)"]
    interesting["create_interesting_times_tear_sheet\n(Performance During Key Events)"]
    capacity["create_capacity_tear_sheet\n(Strategy Capacity)"]
    perf_attrib["create_perf_attrib_tear_sheet\n(Factor Attribution)"]
    
    full --> returns
    full --> positions
    full --> txn
    full --> roundtrip
    full --> interesting
    full --> capacity
    full --> perf_attrib
    
    simple --> returns
    simple --> positions
    simple --> txn
    
    subgraph "Key Visualizations"
        plot_returns["plot_returns"]
        plot_rolling_returns["plot_rolling_returns"]
        plot_drawdown["plot_drawdown_periods"]
        plot_monthly["plot_monthly_returns_heatmap"]
        plot_holdings["plot_holdings"]
        plot_positions["plot_position_exposures"]
        plot_turnover["plot_turnover"]
    end
    
    returns --> plot_returns
    returns --> plot_rolling_returns
    returns --> plot_drawdown
    returns --> plot_monthly
    positions --> plot_holdings
    positions --> plot_positions
    txn --> plot_turnover
```

The tear sheet hierarchy shows how different reports are related:

1. **Full Tear Sheet** - A comprehensive analysis combining all specialized tear sheets
2. **Simple Tear Sheet** - A streamlined version focusing on returns, positions, and transactions
3. **Specialized Tear Sheets**:
   - **Returns Tear Sheet** - Analysis of returns, drawdowns, and distribution
   - **Position Tear Sheet** - Analysis of holdings and exposures
   - **Transaction Tear Sheet** - Analysis of trading activity and turnover
   - **Round Trip Tear Sheet** - Analysis of completed trades
   - **Interesting Times Tear Sheet** - Performance during specific market events
   - **Capacity Tear Sheet** - Assessment of strategy capacity
   - **Performance Attribution Tear Sheet** - Decomposition of returns into factor components

Each tear sheet incorporates various plotting functions that visualize specific aspects of portfolio performance.

Sources: [WHATSNEW.md:7-16](), [WHATSNEW.md:29-43]()

## Integration with External Systems

PyFolio is designed to work with other financial analysis systems, particularly Zipline, but can be used with any source of portfolio data.

```mermaid
sequenceDiagram
    participant User
    participant Zipline as "Zipline (Backtesting)"
    participant PyFolio as "PyFolio (Analysis)"
    participant DataSource as "Other Data Sources"
    
    User->>Zipline: Run trading algorithm backtest
    Zipline->>PyFolio: extract_rets_pos_txn_from_zipline()
    Note over PyFolio: Process backtest results
    
    alt Direct Analysis
        User->>DataSource: Get portfolio data
        DataSource->>User: Returns, positions, transactions
        User->>PyFolio: Input portfolio data
    end
    
    PyFolio->>PyFolio: Generate tear sheets
    PyFolio->>User: Display performance visualizations
```

PyFolio integrates with external systems in the following ways:

1. **Zipline Integration**:
   - Directly consumes Zipline backtest results
   - Uses utility functions to extract returns, positions, and transactions

2. **Empyrical Integration**:
   - Leverages the Empyrical library for performance metrics calculations
   - Shares consistent risk and return calculations with Zipline

3. **Custom Data Sources**:
   - Accepts pandas DataFrames from any source
   - Can work with CSV files, databases, APIs, or other data providers

This integration flexibility allows PyFolio to fit into various financial analysis workflows and accommodate different data sources.

Sources: [setup.py:44-54](), [README.md:10-11]()

## Key Features and Capabilities

PyFolio provides a comprehensive suite of portfolio analysis tools. The table below summarizes the key features available:

| Feature | Description | Module |
|---------|-------------|--------|
| Returns Analysis | Analyze return distributions, drawdowns, volatility, and risk-adjusted performance | timeseries.py |
| Benchmark Comparison | Compare strategy performance against market benchmarks | timeseries.py |
| Position Analysis | Examine portfolio holdings, exposures, and concentration | pos.py |
| Transaction Analysis | Analyze trading activity, turnover, and costs | txn.py |
| Round Trip Analysis | Evaluate completed trades (entry to exit) | round_trips.py |
| Performance Attribution | Decompose returns into factor exposures | perf_attrib.py |
| Capacity Analysis | Assess how much capital can be traded on a strategy | capacity.py |
| Bayesian Analysis | Apply Bayesian methods to performance evaluation | Various |
| Interesting Times Analysis | Examine performance during specific market events | tears.py |

PyFolio offers both Bayesian and frequentist approaches to performance analysis, allowing for robust statistical assessment of trading strategies. The library continues to evolve with new features being added in each release.

Sources: [WHATSNEW.md:29-43](), [WHATSNEW.md:158-183]()

## Version and Development

PyFolio is an open-source project maintained by Quantopian Inc. The library is continuously improved with new features and bug fixes. Key development milestones include:

- Addition of performance attribution tear sheets
- Support for international equities and alternative data sets
- Improved turnover calculation
- Enhanced visualization capabilities
- Integration with the Empyrical library for performance metrics

For a full history of changes, see the [Development Guide](#6) section.

Sources: [README.md:65-81](), [WHATSNEW.md:5-23]()

---

# Page: Core Architecture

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

# Page: Tear Sheets

# Tear Sheets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/simple_tear_0.png](docs/simple_tear_0.png)
- [docs/simple_tear_1.png](docs/simple_tear_1.png)
- [pyfolio/plotting.py](pyfolio/plotting.py)
- [pyfolio/tears.py](pyfolio/tears.py)
- [pyfolio/tests/matplotlibrc](pyfolio/tests/matplotlibrc)
- [pyfolio/tests/test_tears.py](pyfolio/tests/test_tears.py)

</details>



Tear sheets are the primary output system of pyfolio, providing comprehensive performance and risk analysis reports for financial portfolios. They generate standardized, information-rich visualizations organized by analysis type. For information about the metrics used in these visualizations, see [Performance and Risk Analysis](#2.2).

## Overview

Tear sheets in pyfolio follow a hierarchical structure that allows users to generate either comprehensive analyses or targeted reports focused on specific aspects of portfolio performance. Each tear sheet combines multiple visualizations and statistics to provide insights into different dimensions of trading strategy performance.

```mermaid
graph TD
    subgraph "Tear Sheet Hierarchy"
        full["create_full_tear_sheet"]
        simple["create_simple_tear_sheet"]
        returns["create_returns_tear_sheet"]
        position["create_position_tear_sheet"]
        txn["create_txn_tear_sheet"]
        interesting["create_interesting_times_tear_sheet"]
        round_trip["create_round_trip_tear_sheet"]
        capacity["create_capacity_tear_sheet"]
        perf_attrib["create_perf_attrib_tear_sheet"]
        
        full --> returns
        full --> position
        full --> txn
        full --> interesting
        full --> round_trip
        full --> capacity
        full --> perf_attrib
        
        simple --> returns
        simple --> position
        simple --> txn
    end
```

Sources: [pyfolio/tears.py:55-227](), [pyfolio/tears.py:231-406]()

## Main Tear Sheet Types

PyFolio provides several specialized tear sheets as well as two combined tear sheets for comprehensive analysis:

### Full Tear Sheet

The most comprehensive analysis, created by `create_full_tear_sheet()`, which includes:
- Returns analysis
- Analysis during interesting historical time periods
- Position analysis (when position data is available)
- Transaction analysis (when transaction data is available)
- Round trip analysis (optional)
- Capacity analysis (when market data is available)
- Performance attribution (when factor returns and loadings are available)

### Simple Tear Sheet

A streamlined version of the full tear sheet, created by `create_simple_tear_sheet()`, displaying:
- Performance statistics table
- Rolling returns
- Rolling beta (if benchmark returns provided)
- Rolling Sharpe ratio
- Drawdown underwater plot
- Position exposures (if position data available)
- Top positions (if position data available)
- Holdings (if position data available)
- Long/short holdings (if position data available)
- Daily turnover (if transaction data available)
- Transaction timing histogram (if transaction data available)

All visualizations are displayed on a single figure for a quick overview of performance.

### Specialized Tear Sheets

PyFolio offers several specialized tear sheets for focused analysis:

| Tear Sheet Type | Function | Purpose |
|-----------------|----------|---------|
| Returns | `create_returns_tear_sheet()` | Analyzes returns distribution, drawdowns, and rolling metrics |
| Position | `create_position_tear_sheet()` | Examines portfolio positions and exposures |
| Transaction | `create_txn_tear_sheet()` | Analyzes trading activity, turnover, and costs |
| Round Trip | `create_round_trip_tear_sheet()` | Analyzes completed trades from entry to exit |
| Interesting Times | `create_interesting_times_tear_sheet()` | Evaluates performance during historical market events |
| Capacity | `create_capacity_tear_sheet()` | Estimates strategy capacity constraints |
| Performance Attribution | `create_perf_attrib_tear_sheet()` | Attributes returns to different risk factors |

Sources: [pyfolio/tears.py:55-227](), [pyfolio/tears.py:231-406](), [pyfolio/tears.py:409-595](), [pyfolio/tears.py:599-690](), [pyfolio/tears.py:694-776](), [pyfolio/tears.py:780-866](), [pyfolio/tears.py:870-957]()

## Tear Sheet Generation Process

The tear sheet generation process follows a consistent pattern across different tear sheet types:

```mermaid
flowchart TD
    subgraph "Tear Sheet Generation Process"
        inputs["Input Data\n(returns, positions, transactions, etc.)"]
        processing["Data Processing & Analysis"]
        plotting["Plot Generation"]
        output["Output Display"]
        
        inputs --> processing
        processing --> plotting
        plotting --> output
    end
    
    subgraph "Processing Components"
        calc_metrics["Calculate Performance Metrics"]
        format_data["Format Data for Plots"]
        create_figures["Create Figure Canvas"]
        add_subplots["Add Subplot Axes"]
        generate_plots["Generate Individual Plots"]
        customize["Apply Visual Styling"]
        
        calc_metrics --> format_data
        format_data --> create_figures
        create_figures --> add_subplots
        add_subplots --> generate_plots
        generate_plots --> customize
    end
    
    processing --> calc_metrics
    customize --> plotting
```

Sources: [pyfolio/tears.py:55-227](), [pyfolio/plotting.py:143-283](), [pyfolio/plotting.py:539-662]()

## Key Components and Data Flow

The tear sheet system integrates multiple components of pyfolio for data analysis and visualization:

```mermaid
graph TD
    subgraph "Tear Sheet Data Flow"
        input_data["Input Data\n(returns, positions, transactions)"]
        tears["tears.py\n(Tear Sheet Generation)"]
        plotting["plotting.py\n(Visualization Functions)"]
        ts["timeseries.py\n(Returns Analysis)"]
        pos_mod["pos.py\n(Position Analysis)"]
        txn_mod["txn.py\n(Transaction Analysis)"]
        
        input_data --> tears
        tears --> ts
        tears --> pos_mod
        tears --> txn_mod
        tears --> plotting
        ts --> plotting
        pos_mod --> plotting
        txn_mod --> plotting
        plotting --> output["Visualizations & Stats"]
    end
```

Sources: [pyfolio/tears.py:15-34](), [pyfolio/tears.py:180-227](), [pyfolio/plotting.py:25-40]()

## Common Input Parameters

Tear sheet functions accept various input parameters that control the analysis:

| Parameter | Description | Used In |
|-----------|-------------|---------|
| `returns` | Daily returns of the strategy (non-cumulative) | All tear sheets |
| `positions` | Daily net position values | Position-based tear sheets |
| `transactions` | Executed trade volumes and fill prices | Transaction-based tear sheets |
| `benchmark_rets` | Daily returns of a benchmark | Return comparison tear sheets |
| `live_start_date` | Date when strategy began live trading | Backtest/live comparison |
| `cone_std` | Standard deviation for cone plots | Returns tear sheet |
| `bootstrap` | Whether to perform bootstrap analysis | Returns tear sheet |
| `sector_mappings` | Security ID to sector mapping | Position & round trip tear sheets |
| `factor_returns` | Returns by factor | Performance attribution |
| `factor_loadings` | Factor loadings for all days | Performance attribution |

Sources: [pyfolio/tears.py:55-169](), [pyfolio/tears.py:409-461]()

## Visualization Components

Each tear sheet uses various plotting functions from `plotting.py` to create visualizations:

| Tear Sheet | Key Visualizations |
|------------|-------------------|
| Returns | Cumulative returns, rolling metrics, drawdowns, return distribution |
| Position | Exposures, holdings, concentration, gross leverage |
| Transaction | Turnover, volume, timing |
| Round Trip | Trade lifetimes, profit probability, holding time |
| Interesting Times | Returns during specific historical events |
| Capacity | Liquidity constraints, market impact |
| Performance Attribution | Factor contribution, risk exposures |

Sources: [pyfolio/tears.py:480-587](), [pyfolio/plotting.py:143-456](), [pyfolio/plotting.py:665-956]()

## Usage Examples

Tear sheets are typically used in a Jupyter notebook environment, where they can display interactive visualizations. Here's how different tear sheets might be used:

```python
# For full comprehensive analysis
create_full_tear_sheet(returns, positions, transactions, benchmark_rets)

# For quick overview
create_simple_tear_sheet(returns, positions, transactions)

# For focused analysis on returns
create_returns_tear_sheet(returns, benchmark_rets)

# For focused analysis on positions
create_position_tear_sheet(returns, positions)

# For focused analysis on transactions
create_txn_tear_sheet(returns, positions, transactions)
```

Each tear sheet function can be customized with additional parameters to tailor the analysis to specific needs.

Sources: [pyfolio/tests/test_tears.py:38-123]()

## Customization and Styling

PyFolio tear sheets use a consistent visual style, implemented through the `@customize` decorator which applies plotting context and axes style during function execution. This ensures all visualizations have a consistent appearance.

```python
@plotting.customize
def create_returns_tear_sheet(returns, positions=None, ...):
    # Implementation
```

The decorator sets up the plotting context with specific font scales and style parameters, making the tear sheets visually clear and consistent.

Sources: [pyfolio/plotting.py:43-55](), [pyfolio/plotting.py:58-100](), [pyfolio/plotting.py:103-140]()

## Integration with External Systems

Tear sheets are designed to work with data from various sources, including:

1. Direct input of returns, positions, and transactions data
2. Zipline backtest results (via utility functions)
3. External factor data for performance attribution

This flexibility allows users to apply pyfolio's tear sheets to different trading systems and data sources.

Sources: [pyfolio/tears.py:55-169](), [pyfolio/tears.py:223-227]()

The tear sheet system forms the core of pyfolio's analysis capabilities, providing standardized, comprehensive performance reporting for financial portfolios and trading strategies.

---

# Page: Performance and Risk Analysis

# Performance and Risk Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/tests/test_timeseries.py](pyfolio/tests/test_timeseries.py)
- [pyfolio/timeseries.py](pyfolio/timeseries.py)

</details>



## Purpose and Scope

This document describes PyFolio's performance and risk analysis system, which provides the quantitative foundation for portfolio evaluation. This module consists of functions for calculating key performance metrics, risk indicators, and statistical analysis of investment returns data. The functions in this module are primarily used by PyFolio's tear sheet generation system to produce comprehensive performance reports.

For information about how these analytics are visualized, see [Plotting Functions](#2.3). For information about how these analytics are integrated into reports, see [Tear Sheets](#2.1).

Sources: [pyfolio/timeseries.py:15-123]()

## System Overview

PyFolio's performance and risk analysis functionality revolves around the calculation of financial metrics from portfolio returns data. The system is primarily implemented in the `timeseries.py` module, which provides functions for analyzing time series data of portfolio returns. Many calculations rely on the external `empyrical` library, which is a specialized package for performance and risk metrics.

```mermaid
flowchart TD
    subgraph "Data Input"
        returns["Portfolio Returns"]
        benchmark["Benchmark Returns"]
        positions["Portfolio Positions"]
        transactions["Transactions"]
    end

    subgraph "Performance Analytics"
        perf_metrics["Performance Metrics
        - annual_return
        - cum_returns_final
        - stability_of_timeseries"]
        
        drawdown_analysis["Drawdown Analysis
        - max_drawdown
        - get_top_drawdowns
        - gen_drawdown_table"]

        rolling_stats["Rolling Statistics
        - rolling_volatility
        - rolling_sharpe
        - rolling_beta"]
    end

    subgraph "Risk Analytics"
        risk_metrics["Risk Metrics
        - annual_volatility
        - value_at_risk"]
        
        risk_ratios["Risk Ratios
        - sharpe_ratio
        - sortino_ratio
        - calmar_ratio
        - omega_ratio"]
        
        factor_analysis["Factor Analysis
        - alpha_beta
        - rolling_regression"]
    end

    subgraph "Statistical Analysis"
        bootstrap["Bootstrap Analysis
        - calc_bootstrap
        - perf_stats_bootstrap"]
        
        distribution["Distribution Statistics
        - calc_distribution_stats"]
        
        forecasting["Forecasting
        - forecast_cone_bootstrap
        - simulate_paths"]
    end

    returns --> perf_metrics
    returns --> drawdown_analysis
    returns --> rolling_stats
    returns --> risk_metrics
    returns --> risk_ratios
    benchmark --> factor_analysis
    returns --> factor_analysis
    returns --> bootstrap
    bootstrap --> distribution
    returns --> forecasting
    positions --> perf_metrics
    transactions --> perf_metrics
```

Sources: [pyfolio/timeseries.py:60-690]()

## Core Performance Metrics

PyFolio calculates a variety of performance metrics to evaluate portfolio performance. These metrics provide insights into the returns characteristics of a portfolio.

### Key Performance Metrics

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Annual Return | Compounded Annual Growth Rate (CAGR) | `annual_return()` |
| Cumulative Returns | Total return over the investment period | `cum_returns()` |
| Stability | R-squared of linear fit to cumulative log returns | `stability_of_timeseries()` |
| Maximum Drawdown | Largest peak-to-trough decline | `max_drawdown()` |
| Common Sense Ratio | Product of tail ratio and gain-to-pain ratio | `common_sense_ratio()` |

The function `perf_stats()` calculates a comprehensive set of performance metrics for portfolio analysis, combining multiple individual metric calculations into a single result set.

Sources: [pyfolio/timeseries.py:85-108](), [pyfolio/timeseries.py:385-435](), [pyfolio/timeseries.py:458-482](), [pyfolio/timeseries.py:692-739]()

## Risk Analysis Functions

Risk analysis functions assess the potential for loss and the volatility of portfolio returns. PyFolio implements several metrics for quantifying portfolio risk.

```mermaid
flowchart LR
    subgraph "Risk Metrics"
        direction TB
        vol["annual_volatility()"]
        var["value_at_risk()"]
        max_dd["max_drawdown()"]
        drawdown_table["gen_drawdown_table()"]
    end
    
    subgraph "Risk Ratios"
        direction TB
        sharpe["sharpe_ratio()"]
        sortino["sortino_ratio()"]
        calmar["calmar_ratio()"]
        omega["omega_ratio()"]
        tail_r["tail_ratio()"]
        dside_risk["downside_risk()"]
    end
    
    subgraph "Factor Risk"
        direction TB
        alpha_beta["alpha_beta()"]
        roll_beta["rolling_beta()"]
        roll_reg["rolling_regression()"]
    end
    
    returns["Portfolio Returns"] --> vol
    returns --> var
    returns --> max_dd
    max_dd --> drawdown_table
    
    returns --> sharpe
    returns --> sortino
    returns --> calmar
    returns --> omega
    returns --> tail_r
    returns --> dside_risk
    
    returns --> alpha_beta
    benchmark["Benchmark Returns"] --> alpha_beta
    returns --> roll_beta
    benchmark --> roll_beta
    returns --> roll_reg
    factor_returns["Factor Returns"] --> roll_reg
```

Sources: [pyfolio/timeseries.py:110-132](), [pyfolio/timeseries.py:200-410](), [pyfolio/timeseries.py:626-648](), [pyfolio/timeseries.py:870-971]()

### Drawdown Analysis

Drawdown analysis is a key component of risk assessment that focuses on measuring the magnitude, duration, and frequency of portfolio losses from previous peaks.

The function `gen_drawdown_table()` creates a comprehensive table of drawdown information, capturing peak dates, valley dates, recovery dates, and drawdown percentages. This function builds on lower-level functions like `get_max_drawdown()` and `get_top_drawdowns()` that identify and analyze drawdown periods.

```python
# Example structure of drawdown table output
"""
   Net drawdown in %   Peak date   Valley date  Recovery date  Duration
0               25.0  2000-01-03    2000-01-05     2000-01-09         4
1               10.0  2000-01-12    2000-01-15     2000-01-20         6
"""
```

Sources: [pyfolio/timeseries.py:870-971](), [pyfolio/timeseries.py:974-1026](), [pyfolio/tests/test_timeseries.py:20-201]()

### Risk Ratios

Risk ratios provide standardized measures that allow for comparison between different portfolios by relating returns to various risk metrics.

| Ratio | Description | Implementation |
|-------|-------------|----------------|
| Sharpe Ratio | Return per unit of volatility | `sharpe_ratio()` |
| Sortino Ratio | Return per unit of downside risk | `sortino_ratio()` |
| Calmar Ratio | Return per unit of maximum drawdown | `calmar_ratio()` |
| Omega Ratio | Probability-weighted ratio of gains to losses | `omega_ratio()` |
| Tail Ratio | Ratio between right (95%) and left tail (5%) | `tail_ratio()` |

Sources: [pyfolio/timeseries.py:135-196](), [pyfolio/timeseries.py:200-410]()

## Statistical Analysis and Bootstrapping

PyFolio provides functions for statistical analysis of returns distributions and bootstrap analysis to estimate the robustness of performance metrics.

### Bootstrap Analysis

Bootstrap analysis creates sampling distributions for performance metrics by repeatedly sampling from historical returns data. This helps assess the stability and statistical significance of performance measurements.

Key bootstrap functions include:

- `calc_bootstrap()`: Performs bootstrap analysis on a user-defined function returning a summary statistic
- `perf_stats_bootstrap()`: Applies bootstrap analysis to multiple performance metrics
- `calc_distribution_stats()`: Calculates distribution statistics from bootstrap samples

Sources: [pyfolio/timeseries.py:742-867](), [pyfolio/tests/test_timeseries.py:315-350]()

## Forecasting and Simulation

PyFolio includes tools for forecasting future performance and creating confidence intervals based on historical returns data.

```mermaid
flowchart TD
    returns["Historical Returns"] --> simulate["simulate_paths()"]
    simulate --> summarize["summarize_paths()"]
    summarize --> cone["forecast_cone_bootstrap()"]
    
    returns --> forecast["forecast_cone_bootstrap()"]
    
    subgraph "Path Simulation"
        simulate
        summarize
    end
    
    subgraph "Forecast Output"
        cone
    end
    
    cone --> plot["Cone Plot
    (Upper/Lower Bounds at
    Different Confidence Levels)"]
```

The `forecast_cone_bootstrap()` function creates probability cones for future cumulative returns. This is useful for visualizing the potential range of outcomes for a portfolio based on its historical performance characteristics.

Sources: [pyfolio/timeseries.py:1077-1204](), [pyfolio/tests/test_timeseries.py:288-313]()

## Rolling Analysis

Rolling metrics provide insights into how performance and risk characteristics change over time, rather than just providing a single value for the entire period.

Key rolling analysis functions include:

- `rolling_volatility()`: Calculates volatility over a rolling window
- `rolling_sharpe()`: Calculates the Sharpe ratio over a rolling window
- `rolling_beta()`: Calculates beta relative to a benchmark over a rolling window
- `rolling_regression()`: Performs multivariate factor regression over a rolling window

Sources: [pyfolio/timeseries.py:507-603](), [pyfolio/timeseries.py:1028-1074]()

## Integration with Other Systems

The performance and risk analysis functions in the `timeseries.py` module are primarily used by PyFolio's tear sheet generation system. The calculated metrics are passed to plotting functions to create visualizations for tear sheets.

```mermaid
flowchart LR
    subgraph "Data Input"
        returns["Returns Data"]
        benchmark["Benchmark Data"]
        positions["Positions Data"]
        transactions["Transactions Data"]
    end
    
    subgraph "timeseries.py"
        perf_stats["perf_stats()"]
        gen_drawdown["gen_drawdown_table()"]
        rolling_metrics["Rolling Metrics Functions"]
    end
    
    subgraph "Tear Sheet Generation"
        tears["tears.py Functions"]
    end
    
    subgraph "Visualization"
        plotting["plotting.py Functions"]
    end
    
    returns --> perf_stats
    benchmark --> perf_stats
    positions --> perf_stats
    transactions --> perf_stats
    
    returns --> gen_drawdown
    returns --> rolling_metrics
    
    perf_stats --> tears
    gen_drawdown --> tears
    rolling_metrics --> tears
    
    tears --> plotting
```

The primary integration point is the `perf_stats()` function, which calculates a comprehensive set of performance metrics that are used in various tear sheets. This function serves as a bridge between raw returns data and the visualization components of PyFolio.

Sources: [pyfolio/timeseries.py:692-739]()

## Performance Constants and Settings

PyFolio defines several constants and lists of functions that are used for standardized performance reporting:

```python
# Lists of performance functions used for reporting
SIMPLE_STAT_FUNCS = [
    ep.annual_return,
    ep.cum_returns_final,
    ep.annual_volatility,
    ep.sharpe_ratio,
    ep.calmar_ratio,
    ep.stability_of_timeseries,
    ep.max_drawdown,
    ep.omega_ratio,
    ep.sortino_ratio,
    stats.skew,
    stats.kurtosis,
    ep.tail_ratio,
    value_at_risk
]

FACTOR_STAT_FUNCS = [
    ep.alpha,
    ep.beta,
]
```

These lists define the standard set of metrics included in performance reports and are used by the `perf_stats()` function to calculate performance statistics.

Sources: [pyfolio/timeseries.py:651-689]()

## Deprecated Functions and Empyrical Integration

Many functions in `timeseries.py` are marked as deprecated, with a recommendation to use the equivalent functions from the `empyrical` package. PyFolio now serves as a wrapper around `empyrical` for many core calculations, with the deprecated functions forwarding to their `empyrical` equivalents.

For current development, it's recommended to use the `empyrical` functions directly for core calculations, while still using PyFolio's higher-level analysis and visualization capabilities.

Sources: [pyfolio/timeseries.py:30-36](), [pyfolio/timeseries.py:60-410]()

---

# Page: Plotting Functions

# Plotting Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/plotting.py](pyfolio/plotting.py)
- [pyfolio/tears.py](pyfolio/tears.py)

</details>



## Purpose and Scope

This document details the plotting functions in PyFolio, which form the visualization backbone of the portfolio performance analysis toolkit. These functions create various charts and graphs that help analyze investment strategy performance, risk metrics, positions, and transactions. 

The plotting functions in PyFolio are primarily contained in the `plotting.py` module and are consumed by the tear sheet generation functions in `tears.py`. They handle the visualization layer of the performance analytics pipeline, converting processed numerical data into visual representations that make performance patterns and insights more apparent.

For information about the tear sheets that utilize these plotting functions, see [Tear Sheets](#2.1). For details on the underlying performance metrics calculations, see [Performance and Risk Analysis](#2.2).

## Plotting Function Organization

The plotting functions in PyFolio are organized into several categories, each focused on visualizing different aspects of portfolio performance.

```mermaid
flowchart TD
    subgraph "PyFolio Plotting System"
        plotting["plotting.py Module"]
        
        subgraph "Utility Functions"
            utilities["Plotting Utilities"]
        end
        
        subgraph "Plot Categories"
            returns["Returns Plots"]
            risk["Risk Metrics Plots"]
            positions["Position Plots"]
            transactions["Transaction Plots"]
            round_trips["Round Trip Plots"]
            capacity["Capacity Analysis Plots"]
        end
        
        plotting --> utilities
        plotting --> returns
        plotting --> risk
        plotting --> positions
        plotting --> transactions
        plotting --> round_trips
        plotting --> capacity
    end
```

Sources: [pyfolio/plotting.py:1-1961]()

## Core Plotting Utilities

PyFolio provides customization and styling functions to ensure consistent visualization throughout the application.

### Style and Customization

PyFolio uses a decorator pattern to apply consistent styling to plots:

- `customize`: A decorator that sets up plotting context and axes style
- `plotting_context`: Creates a default plotting style context (based on seaborn)
- `axes_style`: Configures default axes styling

These utilities allow for both global style consistency and per-function customization.

```mermaid
flowchart LR
    subgraph "Style System"
        customize["@customize Decorator"]
        context["plotting_context()"]
        style["axes_style()"]
        
        customize -->|"Wraps"| plot_function["Plot Function"]
        plot_function -->|"Uses"| context
        plot_function -->|"Uses"| style
    end
    
    subgraph "Style Parameters"
        font["Font Scale"]
        dark["Darkgrid Style"]
        line_width["Line Width"]
    end
    
    context --- font
    context --- line_width
    style --- dark
```

Sources: [pyfolio/plotting.py:43-141]()

## Returns Visualization Functions

These functions visualize strategy returns across different time frames and formats.

### Key Returns Plotting Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `plot_returns` | Plots raw daily returns | `returns`, `live_start_date` |
| `plot_rolling_returns` | Shows cumulative returns with benchmark comparison | `returns`, `factor_returns`, `cone_std` |
| `plot_monthly_returns_heatmap` | Creates a heatmap of monthly returns | `returns` |
| `plot_annual_returns` | Creates a bar chart of yearly returns | `returns` |
| `plot_monthly_returns_dist` | Shows distribution of monthly return values | `returns` |
| `plot_return_quantiles` | Displays box plots of return distributions | `returns` |

The returns visualization functions provide both absolute performance views and comparative analysis against benchmarks. They often include special handling for backtest vs. live trading periods.

```mermaid
flowchart TD
    subgraph "Returns Visualization Flow"
        returns_data["Returns Series"]
        factor_returns["Benchmark Returns"]
        
        plot_raw["plot_returns()"]
        plot_rolling["plot_rolling_returns()"]
        plot_monthly["plot_monthly_returns_heatmap()"]
        plot_annual["plot_annual_returns()"]
        plot_dist["plot_monthly_returns_dist()"]
        plot_quantiles["plot_return_quantiles()"]
        
        returns_data --> plot_raw & plot_rolling & plot_monthly & plot_annual & plot_dist & plot_quantiles
        factor_returns --> plot_rolling
    end
```

Sources: [pyfolio/plotting.py:143-283](), [pyfolio/plotting.py:665-833](), [pyfolio/plotting.py:1273-1323]()

## Risk Metrics Visualization Functions

These functions visualize risk metrics such as drawdowns, volatility, and risk-adjusted returns.

### Key Risk Plotting Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `plot_rolling_beta` | Plots rolling beta to benchmark | `returns`, `factor_returns` |
| `plot_rolling_volatility` | Shows volatility over time | `returns`, `factor_returns` |
| `plot_rolling_sharpe` | Displays Sharpe ratio over time | `returns` |
| `plot_drawdown_periods` | Highlights largest drawdown periods | `returns`, `top` |
| `plot_drawdown_underwater` | Shows drawdown magnitude over time | `returns` |

These functions help analyze the risk characteristics of a strategy, both in absolute terms and relative to benchmarks.

```mermaid
flowchart TD
    subgraph "Risk Metrics Visualization"
        returns["Returns Data"]
        factor_returns["Benchmark/Factor Returns"]
        
        beta["plot_rolling_beta()"]
        volatility["plot_rolling_volatility()"]
        sharpe["plot_rolling_sharpe()"]
        drawdown["plot_drawdown_periods()"]
        underwater["plot_drawdown_underwater()"]
        
        returns --> beta & volatility & sharpe & drawdown & underwater
        factor_returns --> beta & volatility
    end
```

Sources: [pyfolio/plotting.py:403-490](), [pyfolio/plotting.py:839-1023]()

## Position Analysis Visualization Functions

These functions visualize portfolio positions, exposures, and allocations.

### Key Position Plotting Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `plot_holdings` | Shows number of positions over time | `returns`, `positions` |
| `plot_long_short_holdings` | Displays long vs. short exposures | `returns`, `positions` |
| `plot_exposures` | Shows net and gross exposures over time | `returns`, `positions` |
| `plot_max_median_position_concentration` | Visualizes position concentration | `positions` |
| `plot_sector_allocations` | Shows sector exposures over time | `returns`, `sector_alloc` |
| `show_and_plot_top_positions` | Displays top holdings over time | `returns`, `positions_alloc` |
| `plot_gross_leverage` | Shows gross leverage over time | `returns`, `positions` |

These functions help understand portfolio composition, concentration, and exposure characteristics.

```mermaid
flowchart TD
    subgraph "Position Visualization"
        data["Position Data"]
        returns["Returns Data"]
        
        holdings["plot_holdings()"]
        long_short["plot_long_short_holdings()"]
        exposures["plot_exposures()"]
        concentration["plot_max_median_position_concentration()"]
        sectors["plot_sector_allocations()"]
        top_positions["show_and_plot_top_positions()"]
        leverage["plot_gross_leverage()"]
        
        data --> holdings & long_short & exposures & concentration & sectors & top_positions & leverage
        returns --> holdings & long_short & exposures & sectors & top_positions & leverage
    end
```

Sources: [pyfolio/plotting.py:286-401](), [pyfolio/plotting.py:1026-1269]()

## Transaction Analysis Visualization Functions

These functions visualize trading activity, turnover, and transaction impacts.

### Key Transaction Plotting Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `plot_turnover` | Shows portfolio turnover over time | `returns`, `transactions`, `positions` |
| `plot_daily_volume` | Displays trading volume by day | `returns`, `transactions` |
| `plot_daily_turnover_hist` | Displays turnover distribution | `transactions`, `positions` |
| `plot_slippage_sweep` | Shows return impact of various slippage levels | `returns`, `positions`, `transactions` |
| `plot_slippage_sensitivity` | Displays return sensitivity to slippage | `returns`, `positions`, `transactions` |
| `plot_txn_time_hist` | Shows distribution of transaction times | `transactions` |

These functions help analyze trading behavior, market impact, and execution efficiency.

```mermaid
flowchart TD
    subgraph "Transaction Visualization"
        returns["Returns Data"]
        positions["Position Data"]
        transactions["Transaction Data"]
        
        turnover["plot_turnover()"]
        volume["plot_daily_volume()"]
        turnover_hist["plot_daily_turnover_hist()"]
        slippage["plot_slippage_sweep()"]
        sensitivity["plot_slippage_sensitivity()"]
        time_hist["plot_txn_time_hist()"]
        
        returns --> turnover & volume & slippage & sensitivity
        positions --> turnover & turnover_hist & slippage & sensitivity
        transactions --> turnover & volume & turnover_hist & slippage & sensitivity & time_hist
    end
```

Sources: [pyfolio/plotting.py:1327-1651]()

## Round Trip Analysis Visualization Functions

These functions visualize the characteristics of completed trades (from entry to exit).

### Key Round Trip Plotting Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `plot_round_trip_lifetimes` | Shows duration of round trip trades | `round_trips` |
| `plot_prob_profit_trade` | Visualizes probability of profitable trades | `round_trips` |
| `show_profit_attribution` | Displays profit contribution by symbol | `round_trips` |

These functions help analyze trade duration, profitability, and attribution of returns to specific trades.

```mermaid
flowchart TD
    subgraph "Round Trip Visualization"
        round_trips["Round Trip Data"]
        
        lifetimes["plot_round_trip_lifetimes()"]
        probability["plot_prob_profit_trade()"]
        attribution["show_profit_attribution()"]
        
        round_trips --> lifetimes & probability & attribution
    end
```

Sources: [pyfolio/plotting.py:1735-1818]()

## Integration with Tear Sheets

The plotting functions in PyFolio are primarily used by the tear sheet generation functions in `tears.py`. The tear sheets combine multiple plots into comprehensive dashboards for portfolio analysis.

```mermaid
flowchart TD
    subgraph "Tear Sheet System"
        tears["tears.py Module"]
        
        full["create_full_tear_sheet()"]
        returns["create_returns_tear_sheet()"]
        positions["create_position_tear_sheet()"]
        transactions["create_txn_tear_sheet()"]
        round_trips["create_round_trip_tear_sheet()"]
        interesting["create_interesting_times_tear_sheet()"]
        capacity["create_capacity_tear_sheet()"]
        
        tears --> full
        full --> returns & positions & transactions & round_trips & interesting & capacity
    end
    
    subgraph "Plotting Functions"
        plotting["plotting.py Module"]
        
        returns_plots["Returns Plots"]
        risk_plots["Risk Plots"]
        position_plots["Position Plots"]
        transaction_plots["Transaction Plots"]
        round_trip_plots["Round Trip Plots"]
        capacity_plots["Capacity Plots"]
    end
    
    returns --> returns_plots & risk_plots
    positions --> position_plots
    transactions --> transaction_plots
    round_trips --> round_trip_plots
    capacity --> capacity_plots
```

Sources: [pyfolio/tears.py:55-227](), [pyfolio/tears.py:408-595](), [pyfolio/tears.py:598-690](), [pyfolio/tears.py:693-776](), [pyfolio/tears.py:779-866]()

## Common Parameters and Return Values

Most plotting functions share common parameters and return patterns:

### Common Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `returns` | `pd.Series` | Daily returns of the strategy, non-cumulative |
| `positions` | `pd.DataFrame` | Daily net position values |
| `transactions` | `pd.DataFrame` | Executed trade volumes and prices |
| `ax` | `matplotlib.Axes` | Optional axes to plot on, created if not provided |
| `live_start_date` | `datetime` | Point at which strategy began live trading |

### Common Return Value

Most plotting functions return a `matplotlib.Axes` object, allowing for further customization or for integration into more complex plotting layouts.

Sources: [pyfolio/plotting.py:143-1920]()

## Technical Implementation

The plotting functions in PyFolio are built on top of matplotlib and seaborn. They follow a consistent pattern:

1. Check if an axes object was provided, create one if not
2. Process input data into visualization-ready format
3. Create the plot using matplotlib/seaborn functions
4. Add labels, titles, legends, and other visual enhancements
5. Return the axes object

The `@customize` decorator applies consistent styling to most plotting functions, ensuring visual coherence across the entire reporting system.

```mermaid
flowchart LR
    subgraph "Plotting Function Flow"
        inputs["Input Data"]
        check_ax["Check/Create Axes"]
        process["Process Data"]
        plot["Create Plot"]
        enhance["Add Labels/Titles"]
        return_ax["Return Axes"]
        
        inputs --> check_ax --> process --> plot --> enhance --> return_ax
    end
```

Sources: [pyfolio/plotting.py:43-55](), [pyfolio/plotting.py:143-1920]()

## Summary

The plotting functions in PyFolio provide a comprehensive toolkit for visualizing portfolio performance and characteristics. They are the visual layer of the analysis pipeline, converting numeric data into intuitive charts and graphs. These functions are highly customizable while maintaining a consistent visual style through the use of decorators and styling utilities.

The functions are organized into logical categories based on what aspect of portfolio performance they visualize: returns, risk metrics, positions, transactions, and round trips. They are primarily consumed by the tear sheet functions, which combine multiple plots into cohesive dashboards for comprehensive portfolio analysis.

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/utils.py](pyfolio/utils.py)

</details>



The PyFolio utility functions provide essential supporting operations for portfolio performance and risk analysis. These functions handle tasks such as formatting data for display, processing time series, managing intraday strategies, and integrating with the Zipline backtesting library.

For information about the main tear sheet generation system, see [Tear Sheets](#2.1). For performance metrics calculation functions, see [Performance and Risk Analysis](#2.2). For visualization functions, see [Plotting Functions](#2.3).

## Function Categories and Relationships

The utility functions in PyFolio are categorized based on their purpose and role in the analysis workflow:

```mermaid
graph TD
    format["Formatting Functions"]
    process["Data Processing Functions"]
    zipline["Zipline Integration"]
    intraday["Intraday Strategy Handling"]
    returns["Returns Function Registry"]
    constants["Constants and Configuration"]
    
    format --> print_table["print_table()"]
    format --> format_ticks["one_dec_places(), two_dec_places(), percentage()"]
    format --> format_asset["format_asset()"]
    format --> legend["configure_legend()"]
    
    process --> standardize["standardize_data()"]
    process --> vectorize["vectorize()"]
    process --> clip["clip_returns_to_benchmark()"]
    process --> convert["to_utc(), to_series()"]
    
    zipline --> extract["extract_rets_pos_txn_from_zipline()"]
    
    intraday --> detect["detect_intraday()"]
    intraday --> check["check_intraday()"]
    intraday --> estimate["estimate_intraday()"]
    
    returns --> register["register_return_func()"]
    returns --> get["get_symbol_rets()"]
    
    constants --> time["APPROX_BDAYS_PER_MONTH, APPROX_BDAYS_PER_YEAR"]
    constants --> periods["DAILY, WEEKLY, MONTHLY, YEARLY"]
    constants --> annualize["ANNUALIZATION_FACTORS"]
    constants --> colors["COLORMAP, COLORS"]
```

Sources: [pyfolio/utils.py:31-54](), [pyfolio/utils.py:57-541]()

## Constants and Configuration

PyFolio defines constants used throughout the library for time periods, annualization factors, and visualization settings.

### Time Constants and Period Identifiers

| Constant | Value | Purpose |
|----------|-------|---------|
| `APPROX_BDAYS_PER_MONTH` | 21 | Business days per month |
| `APPROX_BDAYS_PER_YEAR` | 252 | Business days per year |
| `MONTHS_PER_YEAR` | 12 | Months per year |
| `WEEKS_PER_YEAR` | 52 | Weeks per year |
| `DAILY` | 'daily' | Daily frequency identifier |
| `WEEKLY` | 'weekly' | Weekly frequency identifier |
| `MONTHLY` | 'monthly' | Monthly frequency identifier |
| `YEARLY` | 'yearly' | Yearly frequency identifier |

### Annualization Factors

The `ANNUALIZATION_FACTORS` dictionary maps time frequencies to their annualization factors for use in performance calculations:

```python
ANNUALIZATION_FACTORS = {
    DAILY: APPROX_BDAYS_PER_YEAR,
    WEEKLY: WEEKS_PER_YEAR,
    MONTHLY: MONTHS_PER_YEAR
}
```

### Display and Visualization Constants

Constants for visualization formatting:
- `MM_DISPLAY_UNIT`: Display unit for millions (1,000,000)
- `COLORMAP`: Default colormap ('Paired')
- `COLORS`: List of color codes for plots

Sources: [pyfolio/utils.py:31-54]()

## Formatting Functions

These functions format data for display in tear sheets and plots.

### Tick Formatting

Functions for formatting plot tick labels:
- `one_dec_places(x, pos)`: Formats with one decimal place
- `two_dec_places(x, pos)`: Formats with two decimal places
- `percentage(x, pos)`: Formats as percentages

Sources: [pyfolio/utils.py:57-78]()

### Asset Formatting

The `format_asset(asset)` function formats Zipline asset objects for display, showing the asset's symbol instead of the object representation.

Sources: [pyfolio/utils.py:81-96]()

### Table Formatting

The `print_table()` function pretty-prints pandas DataFrames or Series as HTML tables:

```python
print_table(table, name=None, float_format=None, formatters=None, header_rows=None)
```

Parameters:
- `table`: pandas DataFrame or Series to display
- `name`: Optional table name for the upper left corner
- `float_format`: Optional formatter for floating-point values
- `formatters`: Optional dictionary of column-specific formatters
- `header_rows`: Optional dictionary of additional header rows

Sources: [pyfolio/utils.py:170-219]()

### Legend Configuration

The `configure_legend()` function customizes plot legends:

```python
configure_legend(ax, autofmt_xdate=True, change_colors=False, rotation=30, ha='right')
```

This function:
- Positions the legend to the right of the plot
- Orders legend entries to match graph lines
- Optionally sets colors and rotates x-axis labels

Sources: [pyfolio/utils.py:489-530]()

### Color Sampling

The `sample_colormap(cmap_name, n_samples)` function samples colors from a matplotlib colormap for visualizations.

Sources: [pyfolio/utils.py:532-541]()

## Data Processing Functions

These functions help with data manipulation and preprocessing for analysis.

### Data Standardization

The `standardize_data(x)` function standardizes an array by subtracting the mean and dividing by the standard deviation, useful for normalizing data before analysis.

Sources: [pyfolio/utils.py:222-237]()

### Function Vectorization

The `vectorize(func)` decorator allows functions written for pandas Series to work with DataFrames by applying the function to each column.

Sources: [pyfolio/utils.py:99-111]()

### Time Zone and Type Conversion

- `to_utc(df)`: Converts a DataFrame's index to UTC timezone
- `to_series(df)`: Converts a DataFrame's first column to a Series

Sources: [pyfolio/utils.py:406-424]()

### Benchmark Alignment

The `clip_returns_to_benchmark(rets, benchmark_rets)` function aligns the date range of returns with benchmark returns to ensure proper comparison.

Sources: [pyfolio/utils.py:376-403]()

## Zipline Integration

PyFolio integrates with the Zipline backtesting library through specialized functions:

```mermaid
flowchart TD
    subgraph "Zipline Integration"
        backtest["Zipline Backtest Result"]
        extract["extract_rets_pos_txn_from_zipline()"]
        returns["Returns Series"]
        positions["Positions DataFrame"]
        transactions["Transactions DataFrame"]
    end

    backtest --> extract
    extract --> returns
    extract --> positions
    extract --> transactions

    returns --> tears["PyFolio Tear Sheets"]
    positions --> tears
    transactions --> tears
```

The `extract_rets_pos_txn_from_zipline(backtest)` function:
- Extracts returns, positions, and transactions from Zipline backtest results
- Normalizes and localizes timestamps to UTC
- Formats the data for use with PyFolio's tear sheet functions

Sources: [pyfolio/utils.py:114-167]()

## Intraday Strategy Functions

These specialized functions handle intraday trading strategies that don't maintain overnight positions.

```mermaid
flowchart TD
    subgraph "Intraday Strategy Handling"
        check["check_intraday()"]
        detect["detect_intraday()"]
        estimate["estimate_intraday()"]
        
        check --> detect
        check --> estimate
    end
    
    subgraph "Process Flow"
        input["Input: returns, positions, transactions"]
        ratio["Calculate positions to transactions ratio"]
        threshold["Compare to threshold (0.25)"]
        find_max["Find point of maximum daily exposure"]
        adjust["Adjust positions based on maximum exposure"]
        output["Output: Adjusted position values"]
    end
    
    input --> check
    detect --> ratio --> threshold
    estimate --> find_max --> adjust
    adjust --> output
```

### Intraday Detection

The `detect_intraday(positions, transactions, threshold=0.25)` function determines if a strategy is intraday by calculating the ratio of positions held overnight to unique stocks traded.

Sources: [pyfolio/utils.py:240-266]()

### Intraday Processing

The `check_intraday(estimate, returns, positions, transactions)` function determines whether to process a strategy as intraday based on the `estimate` parameter:
- If 'infer', it uses `detect_intraday()` to decide
- If True, it always processes as intraday
- If False, it uses the original positions

Sources: [pyfolio/utils.py:269-312]()

### Intraday Position Estimation

The `estimate_intraday(returns, positions, transactions, EOD_hour=23)` function:
- Finds the point in each day with maximum market exposure
- Uses this point to estimate representative positions
- Rebalances position values to better reflect intraday activity

Sources: [pyfolio/utils.py:315-373]()

## Returns Function Registry

PyFolio provides a registry system for customizing how returns data is retrieved.

### Function Registration and Retrieval

```mermaid
flowchart LR
    user["User Code"]
    register["register_return_func()"]
    settings["SETTINGS Dictionary"]
    get["get_symbol_rets()"]
    returns["Returns Data"]
    
    user --> register
    register --> settings
    user --> get
    settings --> get
    get --> returns
```

The registry consists of two main functions:

1. `register_return_func(func)`: Registers a custom function for retrieving returns data
    - The registered function must accept a symbol and optional start/end dates
    - Stores the function in the `SETTINGS` dictionary

2. `get_symbol_rets(symbol, start=None, end=None)`: Calls the registered returns function
    - Retrieves returns data for the specified symbol
    - Uses the function stored in `SETTINGS['returns_func']`

Sources: [pyfolio/utils.py:427-486]()

## Integration with PyFolio Modules

The utility functions support the other modules in PyFolio:

```mermaid
graph TD
    subgraph "Utility Module"
        utils["utils.py"]
    end
    
    subgraph "Core Modules"
        tears["tears.py"]
        plotting["plotting.py"]
        timeseries["timeseries.py"]
    end
    
    subgraph "Specialized Modules"
        pos["pos.py"]
        txn["txn.py"]
        perf_attrib["perf_attrib.py"]
        round_trips["round_trips.py"]
    end
    
    tears --> utils
    plotting --> utils
    timeseries --> utils
    pos --> utils
    txn --> utils
    perf_attrib --> utils
    round_trips --> utils
    
    utils --> pos
    utils --> txn
```

Sources: [pyfolio/utils.py:28-29]()

## Utility Functions in Portfolio Analysis Workflow

This sequence diagram illustrates how utility functions are used in a typical portfolio analysis workflow:

```mermaid
sequenceDiagram
    participant User
    participant Zipline
    participant Utils as "utils.py"
    participant Tears as "tears.py"
    participant Plot as "plotting.py"
    
    User->>Zipline: Run backtest
    Zipline->>Utils: backtest results
    Utils->>Utils: extract_rets_pos_txn_from_zipline()
    Utils->>Tears: returns, positions, transactions
    Tears->>Utils: check_intraday()
    alt Intraday strategy
        Utils->>Utils: estimate_intraday()
        Utils->>Tears: adjusted positions
    end
    Tears->>Utils: clip_returns_to_benchmark()
    Tears->>Plot: Create plots
    Plot->>Utils: print_table()
    Plot->>Utils: configure_legend()
    Plot->>User: Display tear sheets
```

Sources: [pyfolio/utils.py:114-167](), [pyfolio/utils.py:269-312](), [pyfolio/utils.py:376-403](), [pyfolio/utils.py:170-219](), [pyfolio/utils.py:489-530]()

## Example Usage

Here's an example of how the utility functions work together in a typical analysis flow:

```python
# Run a Zipline backtest
backtest = my_algo.run()

# Extract returns, positions, and transactions
returns, positions, transactions = pyfolio.utils.extract_rets_pos_txn_from_zipline(backtest)

# Get benchmark returns
benchmark_returns = pyfolio.utils.get_symbol_rets('SPY')

# Align returns with benchmark
returns = pyfolio.utils.clip_returns_to_benchmark(returns, benchmark_returns)

# Process intraday strategy if needed
positions = pyfolio.utils.check_intraday('infer', returns, positions, transactions)

# Generate tear sheets
pyfolio.tears.create_full_tear_sheet(returns, positions=positions, transactions=transactions)
```

This example demonstrates the typical workflow for processing Zipline backtest results using PyFolio's utility functions.

Sources: [pyfolio/utils.py:114-167](), [pyfolio/utils.py:461-486](), [pyfolio/utils.py:376-403](), [pyfolio/utils.py:269-312]()

---

# Page: Specialized Analysis Modules

# Specialized Analysis Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/capacity.py](pyfolio/capacity.py)
- [pyfolio/interesting_periods.py](pyfolio/interesting_periods.py)
- [pyfolio/perf_attrib.py](pyfolio/perf_attrib.py)
- [pyfolio/pos.py](pyfolio/pos.py)
- [pyfolio/round_trips.py](pyfolio/round_trips.py)
- [pyfolio/tests/test_capacity.py](pyfolio/tests/test_capacity.py)
- [pyfolio/tests/test_perf_attrib.py](pyfolio/tests/test_perf_attrib.py)
- [pyfolio/tests/test_pos.py](pyfolio/tests/test_pos.py)
- [pyfolio/tests/test_round_trips.py](pyfolio/tests/test_round_trips.py)
- [pyfolio/tests/test_txn.py](pyfolio/tests/test_txn.py)
- [pyfolio/txn.py](pyfolio/txn.py)

</details>



PyFolio includes several specialized analysis modules that enhance portfolio evaluation beyond basic performance metrics. These modules enable detailed analysis of positions, transactions, round-trip trades, portfolio capacity, and factor-based performance attribution. This page provides an overview of these specialized modules, their key functions, and how they integrate with the core PyFolio architecture.

For information about the core architecture, see [Core Architecture](#2). For usage examples of these modules, see [Usage Examples](#5).

## Module Overview

```mermaid
flowchart TB
    subgraph "Specialized Analysis Modules"
        pos["Position Analysis<br>(pos.py)"]
        txn["Transaction Analysis<br>(txn.py)"]
        round_trips["Round Trip Analysis<br>(round_trips.py)"]
        capacity["Capacity Analysis<br>(capacity.py)"]
        perf_attrib["Performance Attribution<br>(perf_attrib.py)"]
    end
    
    pos --> txn
    txn --> round_trips
    txn --> capacity
    pos --> capacity
    pos --> perf_attrib
    txn --> perf_attrib
```

Sources: [pyfolio/pos.py](), [pyfolio/txn.py](), [pyfolio/round_trips.py](), [pyfolio/capacity.py](), [pyfolio/perf_attrib.py]()

## Position Analysis

The position analysis module (`pos.py`) provides functions for analyzing portfolio positions, allocations, and exposures. This module serves as a foundational component for other specialized modules.

Key functionalities include:
- Computing percentage allocations of positions
- Identifying top long, short, and absolute positions
- Analyzing sector exposures
- Measuring position concentration

```mermaid
classDiagram
    class PositionFunctions {
        get_percent_alloc()
        get_top_long_short_abs()
        get_max_median_position_concentration()
        extract_pos()
        get_sector_exposures()
        get_long_short_pos()
    }
```

Sources: [pyfolio/pos.py:32-236]()

### Example Position Analysis Function

The `get_percent_alloc` function calculates the percentage allocation of each position relative to the total portfolio value:

```python
# Converts raw position values to percentage allocations
positions_percent = pos.get_percent_alloc(positions)
```

The `get_sector_exposures` function aggregates positions by sector:

```python
# Groups positions by sector using a mapping dictionary
sector_exposures = pos.get_sector_exposures(positions, symbol_sector_map)
```

Sources: [pyfolio/pos.py:32-50](), [pyfolio/pos.py:160-208]()

## Transaction Analysis

The transaction analysis module (`txn.py`) provides functions for analyzing trade transactions, calculating turnover, and adjusting returns for transaction costs.

Key functionalities include:
- Processing transaction data
- Calculating transaction volume
- Measuring portfolio turnover
- Adjusting returns for slippage costs

```mermaid
classDiagram
    class TransactionFunctions {
        map_transaction()
        make_transaction_frame()
        get_txn_vol()
        adjust_returns_for_slippage()
        get_turnover()
    }
```

Sources: [pyfolio/txn.py:20-206]()

### Portfolio Turnover Calculation

The `get_turnover` function calculates the portfolio turnover rate, which measures how frequently assets are bought and sold:

```python
# Calculate turnover based on positions and transactions
turnover = txn.get_turnover(positions, transactions, denominator='AGB')
```

This function can use either the Actual Gross Book (AGB) or the total portfolio value as the denominator when calculating turnover rates.

Sources: [pyfolio/txn.py:149-206]()

## Round Trip Analysis

The round trip analysis module (`round_trips.py`) groups buy and sell transactions into round-trip trades and calculates statistics for these trades.

Key functionalities include:
- Extracting round-trip trades from transaction data
- Calculating profit and loss for round trips
- Generating summary statistics for round-trip trades
- Categorizing round trips by duration and returns

```mermaid
flowchart TD
    transactions["Transaction Data"] --> group["_groupby_consecutive()"]
    group --> extract["extract_round_trips()"]
    extract --> stats["gen_round_trip_stats()"]
    stats --> summary["Round Trip Statistics<br>- PnL<br>- Duration<br>- Returns<br>- Win/Loss Ratio"]
```

Sources: [pyfolio/round_trips.py:93-147](), [pyfolio/round_trips.py:149-273](), [pyfolio/round_trips.py:351-379]()

### Round Trip Statistics

The module calculates various statistics for round-trip trades, including:

| Statistic Category | Metrics Included |
| ------------------ | ---------------- |
| PnL Stats | Total profit, Gross profit/loss, Profit factor, Average winning/losing trade |
| Summary Stats | Total number of round trips, Percent profitable, Number of winning/losing trades |
| Return Stats | Average/median returns (all, winning, losing), Largest winning/losing trade |
| Duration Stats | Average/median/longest/shortest duration |

Sources: [pyfolio/round_trips.py:25-73](), [pyfolio/round_trips.py:351-379]()

## Capacity Analysis

The capacity analysis module (`capacity.py`) evaluates how portfolio size and market liquidity constraints affect trading strategy performance.

Key functionalities include:
- Estimating the time required to liquidate positions
- Identifying low-liquidity transactions
- Applying slippage penalties based on position size
- Analyzing market impact on returns

```mermaid
flowchart TD
    positions["Position Data"] --> dtlp["days_to_liquidate_positions()"]
    market_data["Market Data<br>(Volume & Price)"] --> dtlp
    dtlp --> max_days["get_max_days_to_liquidate_by_ticker()"]
    
    transactions["Transaction Data"] --> txn_bar["daily_txns_with_bar_data()"]
    market_data --> txn_bar
    txn_bar --> low_liq["get_low_liquidity_transactions()"]
    txn_bar --> slippage["apply_slippage_penalty()"]
    returns["Returns"] --> slippage
```

Sources: [pyfolio/capacity.py:10-246]()

### Liquidation Analysis

The `days_to_liquidate_positions` function estimates how many days would be required to fully liquidate positions based on historical trading volume:

```python
# Estimate days to liquidate positions with 20% max daily volume consumption
days_to_liquidate = capacity.days_to_liquidate_positions(
    positions, 
    market_data, 
    max_bar_consumption=0.2
)
```

Sources: [pyfolio/capacity.py:46-98]()

## Performance Attribution

The performance attribution module (`perf_attrib.py`) decomposes portfolio returns into components attributable to various risk factors and specific returns (alpha).

Key functionalities include:
- Attributing performance to risk factors
- Computing factor exposures
- Calculating specific returns (alpha)
- Visualizing factor contributions

```mermaid
flowchart TD
    subgraph "Inputs"
        returns["Portfolio Returns"]
        positions["Positions"]
        factor_returns["Factor Returns"]
        factor_loadings["Factor Loadings"]
    end
    
    subgraph "Processing"
        perf_attrib_func["perf_attrib()"]
        compute_exposures["compute_exposures()"]
        create_stats["create_perf_attrib_stats()"]
    end
    
    subgraph "Outputs"
        risk_exposures["Risk Exposures"]
        common_returns["Common Returns<br>(Factor-Driven)"]
        specific_returns["Specific Returns<br>(Alpha)"]
        perf_attrib_stats["Performance Attribution Stats"]
    end
    
    returns --> perf_attrib_func
    positions --> perf_attrib_func
    factor_returns --> perf_attrib_func
    factor_loadings --> perf_attrib_func
    
    perf_attrib_func --> risk_exposures
    perf_attrib_func --> common_returns
    perf_attrib_func --> specific_returns
    
    risk_exposures --> create_stats
    common_returns --> create_stats
    specific_returns --> create_stats
    
    create_stats --> perf_attrib_stats
```

Sources: [pyfolio/perf_attrib.py:30-148](), [pyfolio/perf_attrib.py:151-216](), [pyfolio/perf_attrib.py:219-265]()

### Performance Attribution Components

The module breaks down portfolio returns into the following components:

| Component | Description |
|-----------|-------------|
| Common Returns | Returns attributable to risk factors |
| Specific Returns | Returns not explained by risk factors (alpha) |
| Risk Exposures | Portfolio exposure to each risk factor |
| Factor Contributions | Individual contribution of each factor to returns |

Sources: [pyfolio/perf_attrib.py:30-148]()

## Integration with Tear Sheet System

The specialized analysis modules integrate with PyFolio's tear sheet system, allowing users to generate comprehensive reports that include these advanced analytics.

```mermaid
flowchart LR
    subgraph "Specialized Analysis"
        pos["Position Analysis"]
        txn["Transaction Analysis"]
        round_trips["Round Trip Analysis"]
        capacity["Capacity Analysis"]
        perf_attrib["Performance Attribution"]
    end
    
    subgraph "Tear Sheets"
        full["create_full_tear_sheet()"]
        position_ts["create_position_tear_sheet()"]
        txn_ts["create_txn_tear_sheet()"]
        round_trip_ts["create_round_trip_tear_sheet()"]
        capacity_ts["create_capacity_tear_sheet()"]
        perf_attrib_ts["create_perf_attrib_tear_sheet()"]
    end
    
    pos --> position_ts
    txn --> txn_ts
    round_trips --> round_trip_ts
    capacity --> capacity_ts
    perf_attrib --> perf_attrib_ts
    
    position_ts --> full
    txn_ts --> full
    round_trip_ts --> full
    capacity_ts --> full
    perf_attrib_ts --> full
```

Sources: Based on the system architecture diagrams provided in the context information.

## Common Data Structures

The specialized analysis modules operate on several common data structures:

| Data Structure | Description | Format |
|----------------|-------------|--------|
| Returns | Time series of portfolio returns | pandas.Series with DatetimeIndex |
| Positions | Daily position values | pandas.DataFrame with DatetimeIndex and assets as columns |
| Transactions | Individual trade details | pandas.DataFrame with columns for amount, price, and symbol |
| Factor Returns | Returns of risk factors | pandas.DataFrame with DatetimeIndex and factors as columns |
| Factor Loadings | Asset exposures to risk factors | pandas.DataFrame with MultiIndex (date, ticker) and factors as columns |

These data structures serve as inputs to the analysis functions and allow for consistent integration between different modules.

Sources: [pyfolio/perf_attrib.py:50-93](), [pyfolio/round_trips.py:180-197](), [pyfolio/pos.py:36-40](), [pyfolio/txn.py:89-98]()

## Conclusion

The specialized analysis modules in PyFolio provide powerful tools for in-depth analysis of investment strategies. They build upon the core performance metrics to offer insights into position exposures, trading activity, execution quality, capacity constraints, and factor attribution. Understanding these modules and how they interact is key to fully leveraging PyFolio's analytical capabilities.

For detailed information about each module, see the following pages:
- [Position Analysis](#3.1)
- [Transaction Analysis](#3.2)
- [Round Trip and Capacity Analysis](#3.3)
- [Performance Attribution](#3.4)

---

# Page: Position Analysis

# Position Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/interesting_periods.py](pyfolio/interesting_periods.py)
- [pyfolio/pos.py](pyfolio/pos.py)
- [pyfolio/tests/test_pos.py](pyfolio/tests/test_pos.py)

</details>



## Purpose and Scope

This document details the Position Analysis system within PyFolio, which provides functionality for analyzing portfolio allocations, exposures, and concentrations. The Position Analysis module enables users to understand how capital is distributed across different assets and sectors in a portfolio, identify significant position concentrations, and analyze long versus short exposures.

Position Analysis focuses specifically on examining the composition of portfolio holdings, as distinct from analyzing transactions (see [Transaction Analysis](#3.2)) or evaluating round-trip trades (see [Round Trip and Capacity Analysis](#3.3)).

## System Overview

The Position Analysis system provides several specialized functions for examining portfolio positions, typically working with position values organized in DataFrames with securities as columns and dates as the index.

```mermaid
graph TD
    subgraph "Position Analysis Functions"
        percent_alloc["get_percent_alloc()"]
        top_positions["get_top_long_short_abs()"]
        concentration["get_max_median_position_concentration()"]
        extract["extract_pos()"]
        sector_exp["get_sector_exposures()"]
        long_short["get_long_short_pos()"]
    end
    
    subgraph "Input Data"
        pos_values["Position Values"]
        backtest["Backtest Results"]
        sector_map["Symbol-Sector Mapping"]
    end
    
    subgraph "Output Results"
        allocations["Percentage Allocations"]
        top_holdings["Top Holdings"]
        conc_metrics["Concentration Metrics"]
        formatted_pos["Formatted Positions"]
        sector_exposure["Sector Exposures"]
        long_short_exp["Long/Short Exposure"]
    end
    
    pos_values --> percent_alloc --> allocations
    pos_values --> top_positions --> top_holdings
    pos_values --> concentration --> conc_metrics
    backtest --> extract --> formatted_pos
    pos_values --> sector_exp --> sector_exposure
    sector_map --> sector_exp
    pos_values --> long_short --> long_short_exp
```

Sources: [pyfolio/pos.py:32-236]()

## Position Analysis in the PyFolio Workflow

Position analysis functions are primarily used in creating position tear sheets, but they also support other analyses within PyFolio.

```mermaid
flowchart TD
    subgraph "Input Data"
        returns["Returns"]
        positions["Positions"]
        transactions["Transactions"]
    end
    
    subgraph "Core PyFolio Functions"
        tears["tears.py"]
        pos_tear["create_position_tear_sheet()"]
        full_tear["create_full_tear_sheet()"]
    end
    
    subgraph "Position Analysis Module"
        pos_functions["pos.py Functions"]
        get_percent_alloc["get_percent_alloc()"]
        get_top_positions["get_top_long_short_abs()"]
        get_concentration["get_max_median_position_concentration()"]
        get_sector_exp["get_sector_exposures()"]
        get_ls_pos["get_long_short_pos()"]
    end
    
    subgraph "Visualization"
        plotting["plotting.py"]
        plot_holdings["plot_holdings()"]
        plot_positions["plot_position_exposures()"]
        plot_sectors["plot_sector_allocations()"]
    end
    
    positions --> pos_functions
    pos_functions --> pos_tear
    pos_tear --> full_tear
    
    pos_functions --> plotting
    get_percent_alloc --> plot_holdings
    get_ls_pos --> plot_positions
    get_sector_exp --> plot_sectors
    
    tears --> pos_tear
    tears --> full_tear
```

Sources: [pyfolio/pos.py:32-236]()

## Key Position Analysis Functions

### Position Allocation Percentage

The `get_percent_alloc` function calculates the percentage allocation of each position relative to the total portfolio value for each time period.

```python
def get_percent_alloc(values):
    """
    Determines a portfolio's allocations.
    """
    return values.divide(
        values.sum(axis='columns'),
        axis='rows'
    )
```

This function is critical for normalizing position values to allow comparison across different time periods, regardless of changes in overall portfolio size.

Sources: [pyfolio/pos.py:32-50]()

### Top Positions Analysis

The `get_top_long_short_abs` function identifies the most significant positions in a portfolio:

```python
def get_top_long_short_abs(positions, top=10):
    """
    Finds the top long, short, and absolute positions.
    """
    positions = positions.drop('cash', axis='columns')
    df_max = positions.max()
    df_min = positions.min()
    df_abs_max = positions.abs().max()
    df_top_long = df_max[df_max > 0].nlargest(top)
    df_top_short = df_min[df_min < 0].nsmallest(top)
    df_top_abs = df_abs_max.nlargest(top)
    return df_top_long, df_top_short, df_top_abs
```

This function returns three separate DataFrames containing:
1. Top long positions (largest positive values)
2. Top short positions (largest negative values)
3. Top absolute positions (largest positions regardless of direction)

Sources: [pyfolio/pos.py:53-81]()

### Position Concentration Analysis

The `get_max_median_position_concentration` function calculates metrics to measure how concentrated a portfolio is:

```python
def get_max_median_position_concentration(positions):
    """
    Finds the max and median long and short position concentrations
    in each time period specified by the index of positions.
    """
    expos = get_percent_alloc(positions)
    expos = expos.drop('cash', axis=1)
    
    longs = expos.where(expos.applymap(lambda x: x > 0))
    shorts = expos.where(expos.applymap(lambda x: x < 0))
    
    alloc_summary = pd.DataFrame()
    alloc_summary['max_long'] = longs.max(axis=1)
    alloc_summary['median_long'] = longs.median(axis=1)
    alloc_summary['median_short'] = shorts.median(axis=1)
    alloc_summary['max_short'] = shorts.min(axis=1)
    
    return alloc_summary
```

This function produces time series data showing:
- Maximum long position concentration
- Median long position concentration
- Median short position concentration
- Maximum short position concentration

These metrics help identify potential concentration risks in a portfolio.

Sources: [pyfolio/pos.py:84-113]()

### Position Extraction

The `extract_pos` function converts raw position data from a backtest into a standardized format for analysis:

```python
def extract_pos(positions, cash):
    """
    Extract position values from backtest object as returned by
    get_backtest() on the Quantopian research platform.
    """
    positions = positions.copy()
    positions['values'] = positions.amount * positions.last_sale_price
    
    cash.name = 'cash'
    
    values = positions.reset_index().pivot_table(index='index',
                                                columns='sid',
                                                values='values')
    
    if ZIPLINE:
        for asset in values.columns:
            if type(asset) in [Equity, Future]:
                values[asset] = values[asset] * asset.price_multiplier
    
    values = values.join(cash).fillna(0)
    
    # NOTE: Set name of DataFrame.columns to sid, to match the behavior
    # of DataFrame.join in earlier versions of pandas.
    values.columns.name = 'sid'
    
    return values
```

This function handles special considerations like applying price multipliers for futures contracts when using Zipline.

Sources: [pyfolio/pos.py:116-157]()

### Sector Exposure Analysis

The `get_sector_exposures` function groups positions by sector to analyze sector allocation:

```python
def get_sector_exposures(positions, symbol_sector_map):
    """
    Sum position exposures by sector.
    """
    cash = positions['cash']
    positions = positions.drop('cash', axis=1)
    
    unmapped_pos = np.setdiff1d(positions.columns.values,
                               list(symbol_sector_map.keys()))
    if len(unmapped_pos) > 0:
        warn_message = """Warning: Symbols {} have no sector mapping.
        They will not be included in sector allocations""".format(
            ", ".join(map(str, unmapped_pos)))
        warnings.warn(warn_message, UserWarning)
    
    sector_exp = positions.groupby(
        by=symbol_sector_map, axis=1).sum()
    
    sector_exp['cash'] = cash
    
    return sector_exp
```

This function takes a positions DataFrame and a mapping of symbols to sectors, then aggregates position values by sector. It handles unmapped positions by issuing a warning.

Sources: [pyfolio/pos.py:160-208]()

### Long-Short Position Analysis

The `get_long_short_pos` function calculates the proportion of the portfolio allocated to long and short positions:

```python
def get_long_short_pos(positions):
    """
    Determines the long and short allocations in a portfolio.
    """
    pos_wo_cash = positions.drop('cash', axis=1)
    longs = pos_wo_cash[pos_wo_cash > 0].sum(axis=1).fillna(0)
    shorts = pos_wo_cash[pos_wo_cash < 0].sum(axis=1).fillna(0)
    cash = positions.cash
    net_liquidation = longs + shorts + cash
    df_pos = pd.DataFrame({'long': longs.divide(net_liquidation, axis='index'),
                          'short': shorts.divide(net_liquidation,
                                               axis='index')})
    df_pos['net exposure'] = df_pos['long'] + df_pos['short']
    return df_pos
```

This function provides a time series showing the percentages of the portfolio allocated to long positions, short positions, and the resulting net exposure.

Sources: [pyfolio/pos.py:211-236]()

## Data Structure Details

The position analysis functions in PyFolio work with standardized data structures. Understanding these structures is essential for using the module effectively.

### Position DataFrame Format

Most position analysis functions expect a DataFrame with the following structure:

| Date       | Asset1 | Asset2 | ... | AssetN | cash |
|------------|--------|--------|-----|--------|------|
| 2023-01-01 | 1000.0 | -500.0 | ... | 750.0  | 2000.0 |
| 2023-01-02 | 1050.0 | -450.0 | ... | 800.0  | 1800.0 |
| ...        | ...    | ...    | ... | ...    | ...  |

Where:
- The index consists of dates
- Each column (except 'cash') represents an asset
- Values represent the dollar value of each position
- Positive values indicate long positions
- Negative values indicate short positions
- The 'cash' column shows uninvested capital

Sources: [pyfolio/pos.py:32-236](), [pyfolio/tests/test_pos.py:32-146]()

### Symbol-Sector Mapping Format

For sector analysis, a mapping between symbols and sectors is required. This can be provided as either:

1. A dictionary: `{'AAPL': 'Technology', 'MSFT': 'Technology', 'XOM': 'Energy'}`
2. A pandas Series: `pd.Series(['Technology', 'Technology', 'Energy'], index=['AAPL', 'MSFT', 'XOM'])`

Sources: [pyfolio/pos.py:160-208](), [pyfolio/tests/test_pos.py:88-124]()

## Testing and Validation

PyFolio includes comprehensive tests for position analysis functions in `test_pos.py`. These tests verify that:

1. `get_percent_alloc` correctly calculates position percentages
2. `extract_pos` properly transforms raw position data
3. `get_sector_exposures` correctly groups positions by sector
4. `get_max_median_position_concentration` accurately calculates concentration metrics

The tests also cover edge cases like handling of NaN values and symbols without sector mappings.

Sources: [pyfolio/tests/test_pos.py:32-146]()

## Integration with Interesting Time Periods

Position analysis can be combined with predefined interesting time periods (market events) to analyze how portfolio composition changes during significant market events. These periods are defined in `interesting_periods.py` and include events like:

- The Dotcom bubble
- The 2008 Financial Crisis
- The Flash Crash of 2010
- Market regime changes

This integration allows users to examine how portfolio allocations and exposures shifted during important market events.

Sources: [pyfolio/interesting_periods.py:15-78]()

## Summary

The Position Analysis module provides essential tools for understanding portfolio composition and allocation. These functions enable portfolio managers to:

1. Identify concentration risks through top position and concentration analysis
2. Understand sector exposures and biases
3. Monitor the balance between long and short positions
4. Track changes in portfolio allocation over time

When combined with PyFolio's visualization and tear sheet capabilities, these functions provide powerful insights into portfolio construction and risk management.

---

# Page: Transaction Analysis

# Transaction Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/tests/test_txn.py](pyfolio/tests/test_txn.py)
- [pyfolio/txn.py](pyfolio/txn.py)

</details>



This page documents the transaction analysis functionality in PyFolio, which provides tools for analyzing trading transactions, calculating portfolio turnover rates, and adjusting returns for slippage costs. For information about analyzing round trip trades, see [Round Trip and Capacity Analysis](#3.3).

## Overview

Transaction analysis in PyFolio focuses on processing and analyzing trade data to provide insights into trading activity. The module transforms raw transaction data into formats suitable for analysis, calculates trading volume metrics, and determines how actively a portfolio is being traded through turnover analysis.

```mermaid
flowchart TD
    subgraph "Transaction Analysis"
        transaction_processing["Transaction Processing"]
        turnover_calculation["Turnover Calculation"]
        slippage_adjustment["Slippage Adjustment"]
    end

    raw_transactions["Raw Transaction Data"] --> transaction_processing
    transaction_processing --> txn_frame["Formatted Transaction DataFrame"]
    txn_frame --> turnover_calculation
    txn_frame --> slippage_adjustment
    
    positions["Portfolio Positions"] --> turnover_calculation
    positions --> slippage_adjustment
    returns["Portfolio Returns"] --> slippage_adjustment
    
    turnover_calculation --> turnover_rates["Turnover Rates"]
    slippage_adjustment --> adjusted_returns["Slippage-Adjusted Returns"]
```

Sources: [pyfolio/txn.py:1-207]()

## Key Functions

The transaction analysis module provides several key functions that handle different aspects of transaction processing and analysis.

### Transaction Processing

Processing raw transaction data is the first step in transaction analysis.

#### map_transaction

The `map_transaction` function converts a single transaction row into a standardized dictionary format.

```python
# Input: Transaction object
# Output: Dictionary with standardized transaction fields
{
    'sid': security_id,
    'symbol': security_symbol,
    'price': transaction_price,
    'order_id': order_identifier,
    'amount': shares_traded,
    'commission': commission_cost,
    'dt': transaction_datetime
}
```

Sources: [pyfolio/txn.py:20-48]()

#### make_transaction_frame

The `make_transaction_frame` function creates a properly formatted DataFrame from transaction data, adding a `txn_dollars` column that represents the dollar value of each transaction.

Sources: [pyfolio/txn.py:51-80]()

#### get_txn_vol

The `get_txn_vol` function extracts daily transaction volume data from the transaction objects. It normalizes the transaction dates, calculates the absolute amounts, and aggregates them by day to determine daily transaction shares and volumes.

Sources: [pyfolio/txn.py:83-110]()

```mermaid
flowchart TD
    txn["Transaction Data"] --> normalize["Normalize Dates"]
    normalize --> calculate["Calculate Values"]
    calculate --> aggregate["Aggregate by Day"]
    aggregate --> result["Daily Transaction Volume DataFrame"]
    
    subgraph "Calculate Values"
        abs_amounts["Absolute Amounts"]
        prices["Prices"]
        values["Values = Amounts * Prices"]
    end
```

Sources: [pyfolio/txn.py:83-110]()

### Turnover Analysis

Portfolio turnover measures how actively the portfolio is being traded.

#### get_turnover

The `get_turnover` function calculates portfolio turnover rates - the value of purchases and sales divided by either the actual gross book (AGB) or the portfolio value.

Two denominator options are available:
- **AGB (default)**: The gross market value of the portfolio, excluding cash. Using AGB, swapping an entire portfolio of stocks for another yields 200% turnover.
- **portfolio_value**: The total value of the portfolio including cash.

```mermaid
flowchart TD
    inputs["Inputs: Positions, Transactions"] --> get_txn_vol["get_txn_vol()"]
    get_txn_vol --> traded_value["Traded Value"]
    
    inputs --> select_denominator{"Select Denominator"}
    
    select_denominator -- "AGB" --> calculate_agb["Calculate Gross Market Value\n(excluding cash)"]
    calculate_agb --> rolling_mean["Calculate Rolling Mean\n(2-period)"]
    
    select_denominator -- "portfolio_value" --> sum_positions["Sum All Positions\n(including cash)"]
    
    rolling_mean --> calculate_turnover["Calculate Turnover:\ntraded_value / denominator"]
    sum_positions --> calculate_turnover
    
    calculate_turnover --> output["Output: Daily Turnover Rates"]
```

Sources: [pyfolio/txn.py:149-206](), [pyfolio/tests/test_txn.py:16-65]()

### Slippage Adjustment

Trading costs due to slippage can significantly impact portfolio returns, especially for strategies with high turnover.

#### adjust_returns_for_slippage

The `adjust_returns_for_slippage` function applies a slippage penalty to daily returns based on the dollar amount traded.

```mermaid
flowchart TD
    inputs["Inputs:\nReturns, Positions,\nTransactions, Slippage BPS"] --> calculate_slippage["Calculate Slippage\n(BPS/10000)"]
    
    inputs --> calculate_portfolio["Calculate Portfolio Value"]
    calculate_portfolio --> calculate_pnl["Calculate PnL\n(Portfolio Value * Returns)"]
    
    inputs --> get_txn_vol["get_txn_vol()"]
    get_txn_vol --> calculate_traded["Calculate Traded Value"]
    
    calculate_slippage --> calculate_slippage_dollars["Calculate Slippage Dollars\n(Traded Value * Slippage)"]
    calculate_traded --> calculate_slippage_dollars
    
    calculate_pnl --> adjust_pnl["Adjust PnL\n(PnL - Slippage Dollars)"]
    calculate_slippage_dollars --> adjust_pnl
    
    adjust_pnl --> calculate_adjusted_returns["Calculate Adjusted Returns\n(Returns * Adjusted PnL / PnL)"]
    calculate_pnl --> calculate_adjusted_returns
    
    calculate_adjusted_returns --> output["Output:\nSlippage-Adjusted Returns"]
```

Sources: [pyfolio/txn.py:113-146](), [pyfolio/tests/test_txn.py:67-86]()

## Integration with PyFolio

The transaction analysis module integrates with the larger PyFolio system as shown below.

```mermaid
flowchart TD
    subgraph "PyFolio Core"
        tears["tears.py"]
        plotting["plotting.py"]
        utils["utils.py"]
    end
    
    subgraph "Transaction Analysis"
        txn["txn.py"]
    end
    
    subgraph "Dependent Modules"
        round_trips["round_trips.py"]
        capacity["capacity.py"]
    end
    
    txn -- "Uses" --> utils
    tears -- "Creates Tear Sheets" --> txn
    plotting -- "Creates Plots" --> txn
    round_trips -- "Analyzes Round Trips" --> txn
    capacity -- "Analyzes Capacity" --> txn
```

The transaction analysis functions are primarily used in:

1. **Transaction Tear Sheets**: Created by `create_txn_tear_sheet` in the tears module
2. **Round Trip Analysis**: Uses transaction data to analyze complete trade cycles
3. **Capacity Analysis**: Uses transaction data to determine portfolio capacity

Sources: [pyfolio/txn.py:1-207]()

## Data Requirements

To use the transaction analysis functionality, the following data inputs are typically required:

| Input | Description | Format |
|-------|-------------|--------|
| Transactions | Record of all trades | DataFrame with columns for security identifier, amount (positive for buys, negative for sells), price, and datetime |
| Positions | Daily portfolio holdings | DataFrame with securities as columns, dates as index, and position values as data |
| Returns | Portfolio returns | Series with dates as index and returns as values |

Sources: [pyfolio/txn.py:20-206]()

## Use Cases

The transaction analysis module supports several common use cases:

1. **Turnover Analysis**: Assessing how actively a portfolio is traded, which impacts transaction costs
2. **Trading Cost Analysis**: Adjusting returns for slippage to get a more realistic performance assessment
3. **Transaction Volume Analysis**: Understanding trading patterns and volume over time

For more comprehensive analysis of trading strategies that includes transaction analysis alongside position analysis and returns analysis, see [Core Architecture](#2) and [Tear Sheets](#2.1).

Sources: [pyfolio/txn.py:1-207]()

---

# Page: Round Trip and Capacity Analysis

# Round Trip and Capacity Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/capacity.py](pyfolio/capacity.py)
- [pyfolio/round_trips.py](pyfolio/round_trips.py)
- [pyfolio/tests/test_capacity.py](pyfolio/tests/test_capacity.py)
- [pyfolio/tests/test_round_trips.py](pyfolio/tests/test_round_trips.py)

</details>



## Purpose and Scope

This document describes the Round Trip and Capacity Analysis systems within PyFolio. These components provide functionality for analyzing individual trade performance from entry to exit (round trips) and evaluating portfolio capacity constraints based on market liquidity. The system allows users to understand trade-specific metrics and estimate the maximum scale at which their trading strategy can operate effectively before market impact becomes prohibitive.

For general performance metrics and risk analysis, see [Performance and Risk Analysis](#2.2). For transaction-level analytics without round trip pairing, see [Transaction Analysis](#3.2).

## System Overview

```mermaid
flowchart TD
    subgraph "Input Data"
        txns["Transactions Data"]
        pos["Portfolio Positions"]
        mkt_data["Market Data (Price & Volume)"]
    end

    subgraph "Round Trip Analysis"
        extract["extract_round_trips()"]
        rt_stats["gen_round_trip_stats()"]
        print_stats["print_round_trip_stats()"]
    end

    subgraph "Capacity Analysis"
        dtl["days_to_liquidate_positions()"]
        max_dtl["get_max_days_to_liquidate_by_ticker()"]
        txn_bar["daily_txns_with_bar_data()"]
        low_liq["get_low_liquidity_transactions()"]
        slippage["apply_slippage_penalty()"]
    end

    txns --> extract
    txns --> txn_bar
    pos --> dtl
    mkt_data --> dtl
    mkt_data --> txn_bar
    
    extract --> rt_stats
    rt_stats --> print_stats
    
    dtl --> max_dtl
    txn_bar --> low_liq
    txn_bar --> slippage
```

Sources: [pyfolio/round_trips.py:149-273](), [pyfolio/capacity.py:10-246]()

## 1. Round Trip Analysis

The round trip analysis system tracks trades from position entry to exit, allowing for detailed analysis of trade performance independent of portfolio context.

### 1.1 What is a Round Trip?

A round trip is defined as a complete trade cycle that involves entering and exiting a position. The system reconstructs individual shares in a portfolio and matches trades in a FIFO (First-In-First-Out) order.

Example of a round trip:
```
Date                     Amount   Price    Symbol
2004-01-09 12:18:01       10       50      'AAPL'
2004-01-09 15:12:53       10      100      'AAPL'
2004-01-13 14:41:23      -10      100      'AAPL'
2004-01-13 15:23:34      -10      200      'AAPL'
```

In this example, 20 shares are bought (in two transactions) and later sold (in two transactions), creating a complete round trip with a profit/loss calculation.

Sources: [pyfolio/round_trips.py:149-197]()

### 1.2 Round Trip Extraction Process

```mermaid
flowchart TD
    txns["Raw Transactions"]
    grouped["Grouped Transactions"]
    round_trips["Round Trip Dataframe"]
    stats["Round Trip Statistics"]

    subgraph "Transaction Processing"
        group["_groupby_consecutive()"]
        extract["extract_round_trips()"]
    end

    subgraph "FIFO Matching Process"
        direction["Identify Direction (Long/Short)"]
        stack["Maintain Price & DateTime Stacks"]
        match["Match Opening/Closing Trades"]
        calculate["Calculate PnL & Duration"]
    end

    subgraph "Statistics Generation"
        gen_stats["gen_round_trip_stats()"]
        print_stats["print_round_trip_stats()"]
    end

    txns --> group
    group --> grouped
    grouped --> extract
    
    extract --> direction
    direction --> stack
    stack --> match
    match --> calculate
    calculate --> round_trips
    
    round_trips --> gen_stats
    gen_stats --> stats
    stats --> print_stats
```

Sources: [pyfolio/round_trips.py:93-148](), [pyfolio/round_trips.py:149-273](), [pyfolio/round_trips.py:351-414]()

### 1.3 Key Round Trip Metrics

The system calculates several categories of statistics for round trips:

**PnL Statistics:**
- Total profit/loss
- Gross profit/loss
- Profit factor
- Average winning/losing trade
- Win-to-loss ratio

**Summary Statistics:**
- Total number of round trips
- Percent profitable
- Count of winning/losing round trips

**Return Statistics:**
- Average/median returns (overall, winning, losing)
- Largest winning/losing trade returns

**Duration Statistics:**
- Average/median duration
- Longest/shortest trade duration

Sources: [pyfolio/round_trips.py:25-73](), [pyfolio/round_trips.py:351-414]()

### 1.4 Sector Analysis for Round Trips

Round trips can be mapped to sectors for sector-level performance analysis using the `apply_sector_mappings_to_round_trips()` function, which translates securities to their corresponding sectors.

Sources: [pyfolio/round_trips.py:324-348]()

## 2. Portfolio Capacity Analysis

The capacity analysis system evaluates how market liquidity constrains portfolio size and the potential market impact of trades.

### 2.1 Liquidity Assessment Process

```mermaid
flowchart TD
    subgraph "Inputs"
        pos["Positions"]
        txns["Transactions"]
        mkt_data["Market Data (Price & Volume)"]
    end

    subgraph "Daily Transaction Processing"
        txn_bar["daily_txns_with_bar_data()"]
        txn_daily["Daily Transaction Totals with Bar Data"]
    end

    subgraph "Days to Liquidate Analysis"
        dtl["days_to_liquidate_positions()"]
        max_dtl["get_max_days_to_liquidate_by_ticker()"]
        liquidation_days["Days Required to Liquidate Positions"]
        worst_case["Max Days to Liquidate by Ticker"]
    end

    subgraph "Liquidity Impact Analysis"
        low_liq["get_low_liquidity_transactions()"]
        slippage["apply_slippage_penalty()"]
        max_bar_consumed["Max % of Bar Volume Consumed"]
        adj_returns["Slippage-Adjusted Returns"]
    end

    txns --> txn_bar
    mkt_data --> txn_bar
    txn_bar --> txn_daily
    
    pos --> dtl
    mkt_data --> dtl
    dtl --> liquidation_days
    liquidation_days --> max_dtl
    max_dtl --> worst_case
    
    txn_daily --> low_liq
    low_liq --> max_bar_consumed
    
    txn_daily --> slippage
    slippage --> adj_returns
```

Sources: [pyfolio/capacity.py:10-246]()

### 2.2 Days to Liquidate Analysis

This analysis estimates how many days would be required to fully liquidate positions based on market volume, using the following parameters:

- **Maximum bar consumption**: Max proportion of daily trading volume that can be consumed (typically 0.1-0.2 or 10-20%)
- **Mean volume window**: Trailing window for calculating average daily volume
- **Portfolio allocation**: Position size relative to overall portfolio

The function `days_to_liquidate_positions()` computes this metric for each position on each day, while `get_max_days_to_liquidate_by_ticker()` identifies the worst-case scenarios for each security.

Sources: [pyfolio/capacity.py:46-158]()

### 2.3 Transaction Liquidity Analysis

The system also analyzes historical transactions against market volume to identify instances where trades consumed a significant portion of daily volume:

```
Function: get_low_liquidity_transactions()
Purpose: Find daily transaction totals that consumed the greatest proportion of daily bar volume for each traded security
Metric: max_pct_bar_consumed = (transaction_amount / daily_volume) * 100
```

This helps identify potential liquidity bottlenecks in the strategy.

Sources: [pyfolio/capacity.py:161-194]()

### 2.4 Slippage Modeling

The `apply_slippage_penalty()` function estimates how returns would be affected at different capital bases by applying a quadratic slippage model:

1. Scale transaction amounts based on the target capital base
2. Calculate what percentage of daily volume would be consumed at that scale
3. Apply a quadratic slippage penalty based on volume share
4. Adjust daily returns to reflect this penalty

This allows for estimating the maximum strategy capacity before returns significantly deteriorate.

Sources: [pyfolio/capacity.py:197-246]()

## 3. Data Structures

### 3.1 Round Trip Data Structure

| Field | Description |
|-------|-------------|
| `pnl` | Profit/loss in currency units |
| `open_dt` | Timestamp when position was opened |
| `close_dt` | Timestamp when position was closed |
| `duration` | Time between open and close |
| `returns` | Returns relative to portfolio value |
| `rt_returns` | Returns relative to capital invested in round trip |
| `long` | Boolean indicating long (True) or short (False) position |
| `symbol` | Security identifier |

Sources: [pyfolio/round_trips.py:149-273]()

### 3.2 Capacity Analysis Data Structures

**Days to Liquidate DataFrame:**
- Index: Dates
- Columns: Security symbols
- Values: Number of days required to liquidate position

**Max Days to Liquidate by Ticker:**
- Index: Security symbols
- Columns: 'days_to_liquidate', 'pos_alloc_pct', 'date'
- Values: Maximum days to liquidate and corresponding position allocation

**Low Liquidity Transactions:**
- Index: Security symbols
- Columns: 'date', 'max_pct_bar_consumed'
- Values: Date and percentage of bar volume consumed

Sources: [pyfolio/capacity.py:46-194]()

## 4. Integration with PyFolio Ecosystem

```mermaid
flowchart TD
    subgraph "PyFolio Core"
        tears["tears.py"]
        plotting["plotting.py"]
    end
    
    subgraph "Analysis Modules"
        timeseries["timeseries.py"]
        pos["pos.py"]
        txn["txn.py"]
        rt["round_trips.py"]
        cap["capacity.py"]
    end
    
    subgraph "Tear Sheets"
        full_tear["create_full_tear_sheet()"]
        round_trip_tear["create_round_trip_tear_sheet()"]
        capacity_tear["create_capacity_tear_sheet()"]
    end
    
    rt ---> tears
    cap ---> tears
    rt ---> round_trip_tear
    cap ---> capacity_tear
    round_trip_tear --> full_tear
    capacity_tear --> full_tear
    txn --> rt
    pos --> cap
    tears --> full_tear
```

Sources: [pyfolio/round_trips.py:1-415](), [pyfolio/capacity.py:1-246]()

## 5. Usage Examples

### 5.1 Round Trip Analysis

To extract and analyze round trips from transaction data:

```python
# Extract round trips from transactions
round_trips = extract_round_trips(transactions, portfolio_value)

# Generate statistics
stats = gen_round_trip_stats(round_trips)

# Print formatted statistics
print_round_trip_stats(round_trips)
```

The resulting statistics include PnL metrics, duration metrics, and return metrics broken down by all trades, long trades, and short trades.

### 5.2 Capacity Analysis

To analyze position liquidity and estimate capacity:

```python
# Calculate days to liquidate for each position
days_to_liquidate = days_to_liquidate_positions(
    positions, 
    market_data,
    max_bar_consumption=0.2,
    capital_base=1e6
)

# Find worst liquidation cases by ticker
max_days = get_max_days_to_liquidate_by_ticker(
    positions, 
    market_data
)

# Identify transactions with high bar consumption
low_liq_txns = get_low_liquidity_transactions(
    transactions, 
    market_data
)

# Apply slippage penalty to simulate larger capital base
adj_returns = apply_slippage_penalty(
    returns, 
    txn_daily,
    simulate_starting_capital=1e8,
    backtest_starting_capital=1e6
)
```

These analyses help determine the maximum strategy capacity and identify potential liquidity constraints.

### 5.3 Closing Open Positions

For complete round-trip analysis, it's often useful to add synthetic closing transactions for positions still open at the end of the backtest:

```python
# Add closing transactions for open positions
closed_txns = add_closing_transactions(positions, transactions)

# Now extract round trips with these closing transactions
round_trips = extract_round_trips(closed_txns, portfolio_value)
```

This ensures all positions are considered in the round-trip analysis.

Sources: [pyfolio/round_trips.py:276-321](), [pyfolio/round_trips.py:351-414](), [pyfolio/capacity.py:46-246]()

## 6. Limitations and Considerations

1. The FIFO methodology for matching trades may not reflect actual trading intent in all cases
2. Capacity estimates depend on assumptions about maximum volume consumption
3. Slippage modeling uses a quadratic model which is an approximation of real-world impact
4. Liquidity analysis requires high-quality market volume data

Understanding these limitations is important when interpreting the results of round trip and capacity analyses.

---

# Page: Performance Attribution

# Performance Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/perf_attrib.py](pyfolio/perf_attrib.py)
- [pyfolio/tests/test_perf_attrib.py](pyfolio/tests/test_perf_attrib.py)

</details>



## Purpose and Scope

The Performance Attribution system in PyFolio provides functionality to decompose portfolio returns into their factor-driven components. This system enables quantitative analysts and portfolio managers to understand which risk factors (such as momentum, value, sector exposures, etc.) are driving their returns and to what degree. For transaction-specific analysis, see [Transaction Analysis](#3.2), and for position-based analysis, see [Position Analysis](#3.1).

```mermaid
flowchart TD
    subgraph "Performance Attribution System"
        input["Input Data"]
        calc["Attribution Calculation"]
        stats["Statistics Generation"]
        viz["Visualization"]
    end
    
    input --> calc
    calc --> stats
    stats --> viz
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [pyfolio/perf_attrib.py:30-148]()

## System Overview

Performance attribution in PyFolio refers to a methodology that breaks down a portfolio's returns into components that can be attributed to various risk factors versus idiosyncratic (stock-specific) returns. The system primarily relies on the `perf_attrib` module and integrates with the empyrical library for core calculations.

```mermaid
graph TD
    subgraph "PyFolio"
        tears["tears.py"]
        perf_attrib["perf_attrib.py"]
        pos["pos.py"]
        txn["txn.py"]
        utils["utils.py"]
    end
    
    subgraph "External"
        empyrical["empyrical"]
        matplotlib["matplotlib"]
    end
    
    tears --> perf_attrib
    perf_attrib --> pos
    perf_attrib --> txn
    perf_attrib --> utils
    perf_attrib --> empyrical
    perf_attrib --> matplotlib
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [pyfolio/perf_attrib.py:15-25]()

## Key Components

### Data Flow and Transformation

The performance attribution system processes several inputs through a series of transformations to produce analyzable outputs:

```mermaid
flowchart LR
    subgraph "Inputs"
        returns["Returns Series"]
        positions["Positions DataFrame"]
        factor_returns["Factor Returns DataFrame"]
        factor_loadings["Factor Loadings DataFrame"]
        transactions["Transactions DataFrame (optional)"]
    end
    
    subgraph "Processing"
        align["_align_and_warn()"]
        stack["_stack_positions()"]
        compute["ep.perf_attrib()"]
    end
    
    subgraph "Outputs"
        exposures["Risk Exposures Portfolio"]
        attribution["Performance Attribution"]
    end
    
    returns --> align
    positions --> align
    factor_returns --> align
    factor_loadings --> align
    transactions --> align
    
    align --> stack
    stack --> compute
    
    compute --> exposures
    compute --> attribution
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [pyfolio/perf_attrib.py:30-148](), [pyfolio/perf_attrib.py:505-614](), [pyfolio/perf_attrib.py:617-644]()

### Core Functions

The performance attribution system is built around several core functions:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `perf_attrib()` | Main function to attribute performance to risk factors | returns, positions, factor_returns, factor_loadings |
| `compute_exposures()` | Calculate risk exposures for a portfolio | positions, factor_loadings |
| `create_perf_attrib_stats()` | Generate summary statistics from attribution results | perf_attrib, risk_exposures |
| `show_perf_attrib_stats()` | Display formatted attribution statistics | returns, positions, factor_returns, factor_loadings |

Sources: [pyfolio/perf_attrib.py:30-148](), [pyfolio/perf_attrib.py:151-216](), [pyfolio/perf_attrib.py:219-265](), [pyfolio/perf_attrib.py:268-323]()

## Detailed Functionality

### Performance Attribution Process

The performance attribution process involves the following steps:

```mermaid
sequenceDiagram
    participant User
    participant perf_attrib as perf_attrib()
    participant align as _align_and_warn()
    participant stack as _stack_positions()
    participant ep_perf_attrib as empyrical.perf_attrib()
    
    User->>perf_attrib: provide returns, positions, factor_returns, factor_loadings
    perf_attrib->>align: align data and validate
    align-->>perf_attrib: raise warnings for missing data
    align-->>perf_attrib: high turnover warning if applicable
    perf_attrib->>stack: convert positions to percentages
    stack-->>perf_attrib: stacked positions
    perf_attrib->>ep_perf_attrib: call empyrical's implementation
    ep_perf_attrib-->>perf_attrib: return exposures and attribution
    perf_attrib-->>User: return (risk_exposures_portfolio, perf_attribution)
```

Sources: [pyfolio/perf_attrib.py:30-148](), [pyfolio/perf_attrib.py:505-614]()

### Input Requirements

For proper performance attribution, the system requires the following inputs:

1. **returns** (pd.Series): Daily returns of the portfolio
2. **positions** (pd.DataFrame): Holdings for each asset, either in dollars or percentages
3. **factor_returns** (pd.DataFrame): Returns for each risk factor
4. **factor_loadings** (pd.DataFrame): Factor loadings for each asset and date
5. **transactions** (pd.DataFrame, optional): Used to check portfolio turnover

The system performs data validation and alignment before processing:
- Checks for missing assets in factor loadings
- Checks for missing dates in factor loadings
- Warns about high turnover if applicable

Sources: [pyfolio/perf_attrib.py:30-148](), [pyfolio/perf_attrib.py:505-614]()

### Output Structure

The performance attribution system produces two main outputs:

1. **risk_exposures_portfolio** (pd.DataFrame): Daily exposures to each risk factor
2. **perf_attribution** (pd.DataFrame): Attribution of returns including:
   - Factor-specific returns (columns for each factor)
   - Common returns (returns explained by factors)
   - Specific returns (returns not explained by factors, or alpha)
   - Total returns (sum of common and specific returns)

```mermaid
classDiagram
    class RiskExposures {
        +DatetimeIndex index
        +Factor1 float
        +Factor2 float
        +... float
    }
    
    class PerfAttribution {
        +DatetimeIndex index
        +Factor1 float
        +Factor2 float
        +... float
        +common_returns float
        +specific_returns float
        +total_returns float
    }
    
    class PerfAttribStats {
        +Annualized Specific Return float
        +Annualized Common Return float
        +Annualized Total Return float
        +Specific Sharpe Ratio float
        +Cumulative Specific Return float
        +Cumulative Common Return float
        +Total Returns float
    }
    
    class ExposureStats {
        +Index: factor names
        +Average Risk Factor Exposure float
        +Annualized Return float
        +Cumulative Return float
    }
    
    PerfAttribution --> PerfAttribStats: create_perf_attrib_stats()
    RiskExposures --> ExposureStats: create_perf_attrib_stats()
```

Sources: [pyfolio/perf_attrib.py:219-265]()

## Visualization Functions

The performance attribution system includes several functions for visualizing results:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `plot_returns()` | Plot total, specific, and common returns | perf_attrib_data, cost, ax |
| `plot_alpha_returns()` | Plot histogram of alpha returns | alpha_returns, ax |
| `plot_factor_contribution_to_perf()` | Plot each factor's contribution | perf_attrib_data, ax, title |
| `plot_risk_exposures()` | Plot daily risk factor exposures | exposures, ax, title |

Sources: [pyfolio/perf_attrib.py:326-386](), [pyfolio/perf_attrib.py:389-416](), [pyfolio/perf_attrib.py:419-469](), [pyfolio/perf_attrib.py:472-502]()

## Usage Example

The typical workflow for using the performance attribution system:

```mermaid
flowchart TD
    input["Prepare inputs:
    - returns
    - positions
    - factor_returns
    - factor_loadings"]
    
    perf_attrib["Call perf_attrib()"]
    
    analyze["Analysis options"]
    
    stats["Generate statistics with
    create_perf_attrib_stats()"]
    
    display["Display statistics with
    show_perf_attrib_stats()"]
    
    vis1["Visualize with plot_returns()"]
    vis2["Visualize with plot_alpha_returns()"]
    vis3["Visualize with plot_factor_contribution_to_perf()"]
    vis4["Visualize with plot_risk_exposures()"]
    
    input --> perf_attrib
    perf_attrib --> analyze
    
    analyze --> stats
    analyze --> display
    analyze --> vis1
    analyze --> vis2
    analyze --> vis3
    analyze --> vis4
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [pyfolio/perf_attrib.py:268-323](), [pyfolio/perf_attrib.py:326-386](), [pyfolio/perf_attrib.py:389-416](), [pyfolio/perf_attrib.py:419-469](), [pyfolio/perf_attrib.py:472-502]()

## Special Considerations

### High Turnover Warning

The performance attribution system is designed for portfolios with relatively stable holdings. For portfolios with high turnover (defined as average turnover above 0.25 or 25%), the system issues a warning because:

1. Performance attribution is calculated based on end-of-day holdings
2. Intraday trading activity is not fully accounted for
3. Results may be less accurate for high-frequency trading strategies

Sources: [pyfolio/perf_attrib.py:598-612]()

### Missing Data Handling

The system handles missing data by:

1. Identifying assets that are missing factor loadings
2. Warning the user about the percentage of missing assets
3. Identifying dates that are missing factor loadings
4. Truncating the date range to only include dates with factor loadings
5. Raising an exception if all assets are missing factor loadings

Sources: [pyfolio/perf_attrib.py:505-614]()

## Integration with Tear Sheets

The performance attribution functionality is integrated into PyFolio's tear sheet system, allowing for easy incorporation into the broader analysis workflow. The main integration points are:

1. The `create_perf_attrib_tear_sheet()` function in `tears.py`
2. The `show_perf_attrib_stats()` function for displaying formatted statistics
3. The various plotting functions for visualization

This integration allows performance attribution analysis to be included in comprehensive portfolio analysis reports alongside returns analysis, position analysis, and transaction analysis.

Sources: [pyfolio/perf_attrib.py:268-323]()

---

# Page: Integration with External Systems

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

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/examples/bayesian.ipynb](pyfolio/examples/bayesian.ipynb)
- [pyfolio/examples/fama_french_benchmark.ipynb](pyfolio/examples/fama_french_benchmark.ipynb)
- [pyfolio/examples/round_trip_tear_sheet_example.ipynb](pyfolio/examples/round_trip_tear_sheet_example.ipynb)
- [pyfolio/examples/sector_mappings_example.ipynb](pyfolio/examples/sector_mappings_example.ipynb)
- [pyfolio/examples/single_stock_example.ipynb](pyfolio/examples/single_stock_example.ipynb)
- [pyfolio/examples/slippage_example.ipynb](pyfolio/examples/slippage_example.ipynb)
- [pyfolio/examples/zipline_algo_example.ipynb](pyfolio/examples/zipline_algo_example.ipynb)

</details>



This page provides practical examples of how to use PyFolio for performance and risk analysis of financial portfolios. You'll learn how to analyze single stocks, trading algorithms, and more complex investment strategies using PyFolio's various tear sheet types and analysis tools.

For information about the underlying architecture and components of PyFolio, see [Core Architecture](#2).

## Available Example Notebooks

PyFolio includes several example notebooks in the `pyfolio/examples/` directory:

| Example Notebook | Description |
|------------------|-------------|
| `single_stock_example.ipynb` | Simple analysis of a single stock's returns |
| `zipline_algo_example.ipynb` | Analysis of a Zipline trading algorithm |
| `bayesian.ipynb` | Bayesian performance analysis for uncertainty quantification |
| `round_trip_tear_sheet_example.ipynb` | Analysis of round-trip trades (entry and exit) |
| `slippage_example.ipynb` | Impact of trading costs on strategy performance |
| `fama_french_benchmark.ipynb` | Using Fama-French factors as benchmarks |

## Common Analysis Workflow

The typical workflow for using PyFolio follows these steps:

```mermaid
flowchart TD
    A["Data Preparation"] --> B["Import PyFolio"]
    B --> C["Load/Prepare Returns Data"]
    C --> D["Create Tear Sheet"]
    D --> E["Analyze Results"]
    
    subgraph "Data Sources"
    F["Single Stock"] --> A
    G["Zipline Algorithm"] --> A
    H["Custom Strategy"] --> A
    end
    
    subgraph "Tear Sheet Types"
    D --> I["pf.create_returns_tear_sheet()"]
    D --> J["pf.create_full_tear_sheet()"]
    D --> K["pf.create_bayesian_tear_sheet()"]
    D --> L["pf.create_round_trip_tear_sheet()"]
    D --> M["pf.create_perf_attrib_tear_sheet()"]
    end
```

Sources: [pyfolio/examples/single_stock_example.ipynb](), [pyfolio/examples/zipline_algo_example.ipynb](), [pyfolio/examples/bayesian.ipynb]()

## Single Stock Analysis

The simplest use case is analyzing a single stock's performance.

### Basic Usage

```python
import pyfolio as pf
%matplotlib inline

# Fetch the daily returns for a stock
stock_rets = pf.utils.get_symbol_rets('FB')

# Create a returns tear sheet
pf.create_returns_tear_sheet(stock_rets)
```

### Key Outputs

The returns tear sheet provides:

1. **Performance statistics table** with metrics like:
   - Annual return, Sharpe ratio, Sortino ratio
   - Volatility, max drawdown, Calmar ratio
   - Alpha, beta to benchmark

2. **Worst drawdowns table** showing:
   - Net drawdown percentage
   - Peak, valley, and recovery dates
   - Drawdown duration

3. **Returns visualization plots** including:
   - Cumulative returns
   - Annual/monthly returns
   - Rolling statistics
   - Drawdowns

This analysis gives a comprehensive view of the stock's risk and return characteristics.

Sources: [pyfolio/examples/single_stock_example.ipynb:24-47]()

## Zipline Algorithm Analysis

For users who develop trading algorithms with Zipline, PyFolio offers seamless integration.

### Basic Usage

```python
import pyfolio as pf
import zipline
%matplotlib inline

# Run a Zipline algorithm
# ...

# Extract analysis data
returns, positions, transactions = pf.utils.extract_rets_pos_txn_from_zipline(results)

# Create a full tear sheet
pf.create_full_tear_sheet(
    returns, 
    positions=positions, 
    transactions=transactions
)
```

### Zipline-PyFolio Integration

The integration between Zipline and PyFolio is illustrated in this diagram:

```mermaid
flowchart LR
    subgraph "Zipline"
        algo["Trading Algorithm"] --> backtest["Backtest Results"]
    end
    
    subgraph "Data Extraction"
        backtest --> extract["pf.utils.extract_rets_pos_txn_from_zipline()"]
        extract --> returns["Returns Time Series"]
        extract --> positions["Positions DataFrame"]
        extract --> transactions["Transactions DataFrame"]
    end
    
    subgraph "PyFolio Analysis"
        returns --> tear_sheet["pf.create_full_tear_sheet()"]
        positions --> tear_sheet
        transactions --> tear_sheet
        tear_sheet --> analysis["Complete Performance Analysis"]
    end
```

The full tear sheet provides comprehensive analysis including:
- Returns analysis (performance metrics, drawdowns)
- Position analysis (exposures, concentrations)
- Transaction analysis (turnover, costs)
- Risk metrics (factor exposures)

Sources: [pyfolio/examples/zipline_algo_example.ipynb:48-71]()

## Bayesian Analysis

PyFolio provides Bayesian performance analysis for uncertainty quantification through the `create_bayesian_tear_sheet()` function.

### Basic Usage

```python
import pyfolio as pf
%matplotlib inline

# Fetch returns for a stock
stock_rets = pf.utils.get_symbol_rets('FB')

# Optional: Define an out-of-sample period
out_of_sample = stock_rets.index[-40]

# Create a Bayesian tear sheet
pf.create_bayesian_tear_sheet(stock_rets, out_of_sample=out_of_sample)
```

### Key Benefits

The Bayesian tear sheet includes:
- Posterior distributions of alpha and beta
- Bayesian BEST analysis (Bayesian Estimation Supersedes the t-Test)
- Posterior predictive performance
- Bayesian VaR estimates

The key advantage of Bayesian analysis is uncertainty quantification. Traditional performance metrics like the Sharpe ratio are point estimates, but Bayesian analysis provides probability distributions that express the uncertainty in these estimates.

Sources: [pyfolio/examples/bayesian.ipynb:30-71]()

## Round Trip Trade Analysis

Round trip analysis helps evaluate the frequency, duration, and profitability of individual trades.

### Basic Usage

```python
import pyfolio as pf
%matplotlib inline

# Create round trip tear sheet
pf.create_round_trip_tear_sheet(
    returns, 
    positions, 
    transactions, 
    sector_mappings=sect_map
)
```

### Key Insights

The round trip tear sheet provides:

1. **Trade statistics**:
   - Total number of round trips
   - Percent profitable
   - Winning/losing/even round trips

2. **PnL statistics**:
   - Total profit
   - Gross profit/loss
   - Profit factor
   - Average trade profit
   - Average winning/losing trade

3. **Duration statistics**:
   - Average/median duration
   - Longest/shortest duration

4. **Sector analysis** (if sector mappings provided):
   - PnL by sector
   - Returns by sector
   - Number of trades by sector

This analysis helps distinguish strategies that profited from a few lucky trades versus those with consistent alpha generation.

Sources: [pyfolio/examples/round_trip_tear_sheet_example.ipynb:44-70]()

## Slippage Analysis

To evaluate the impact of trading costs on strategy performance, PyFolio allows incorporating slippage into the analysis.

### Basic Usage

```python
import pyfolio as pf
%matplotlib inline

# Create tear sheet with slippage analysis
pf.create_full_tear_sheet(
    returns, 
    positions=positions, 
    transactions=transactions, 
    slippage=5  # 5 basis points of slippage
)
```

The slippage parameter (in basis points) allows analysis of how different levels of implementation shortfall affect strategy performance. This is particularly important for high-frequency strategies or those trading less liquid securities.

The slippage plots in the transactions tear sheet will display returns with slippage added to the unadjusted returns, showing how sensitive performance is to trading costs.

Sources: [pyfolio/examples/slippage_example.ipynb:15-20]()

## Performance Attribution with Fama-French Factors

For factor-based performance attribution, PyFolio can decompose returns into factor exposures as demonstrated in the `fama_french_benchmark.ipynb` notebook.

### Basic Usage

```python
import pyfolio as pf
%matplotlib inline

# Fetch returns for a stock
stock_rets = pf.utils.get_symbol_rets('FB')

# Plot rolling factor betas
pf.plotting.plot_rolling_fama_french(stock_rets)
```

This analysis helps understand:
- Which factors are driving returns
- How factor exposures change over time
- Whether alpha exists after accounting for factor exposures

Sources: [pyfolio/examples/fama_french_benchmark.ipynb:67-70]()

## PyFolio Analysis Process

This diagram illustrates how the different components of PyFolio's analysis process work together:

```mermaid
flowchart TD
    subgraph "Input Data"
        returns["Returns Time Series"]
        positions["Position Values"]
        transactions["Trade Executions"]
        benchmark["Benchmark Returns"]
        factors["Factor Returns"]
    end
    
    subgraph "PyFolio Tear Sheet Functions"
        returns --> full["pf.create_full_tear_sheet()"]
        positions --> full
        transactions --> full
        benchmark --> full
        
        returns --> returns_ts["pf.create_returns_tear_sheet()"]
        benchmark --> returns_ts
        
        returns --> bayesian["pf.create_bayesian_tear_sheet()"]
        
        returns --> perf_attrib["pf.create_perf_attrib_tear_sheet()"]
        positions --> perf_attrib
        factors --> perf_attrib
        
        returns --> round_trip["pf.create_round_trip_tear_sheet()"]
        positions --> round_trip
        transactions --> round_trip
    end
    
    subgraph "Analysis Outputs"
        full --> metrics["Performance Metrics"]
        returns_ts --> metrics
        
        full --> drawdowns["Drawdown Analysis"]
        returns_ts --> drawdowns
        
        full --> exposure["Position Exposure"]
        
        full --> turnover["Turnover Analysis"]
        
        bayesian --> uncertainty["Uncertainty Quantification"]
        
        perf_attrib --> attribution["Factor Attribution"]
        
        round_trip --> trade_stats["Trade Statistics"]
    end
```

Sources: [pyfolio/examples/single_stock_example.ipynb](), [pyfolio/examples/zipline_algo_example.ipynb](), [pyfolio/examples/bayesian.ipynb](), [pyfolio/examples/round_trip_tear_sheet_example.ipynb](), [pyfolio/examples/slippage_example.ipynb](), [pyfolio/examples/fama_french_benchmark.ipynb]()

## Summary

These examples demonstrate PyFolio's versatility for analyzing different types of investment strategies. The library provides tools for both simple descriptive statistics and sophisticated statistical analyses like Bayesian inference.

For more detailed information on specific analysis components:
- For position analysis details, see [Position Analysis](#3.1)
- For transaction analysis details, see [Transaction Analysis](#3.2)
- For round trip analysis details, see [Round Trip and Capacity Analysis](#3.3)
- For performance attribution details, see [Performance Attribution](#3.4)

---

# Page: Single Stock Analysis

# Single Stock Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/convert_nbs_to_md.sh](docs/convert_nbs_to_md.sh)
- [docs/index.md](docs/index.md)
- [docs/notebooks/single_stock_example.ipynb](docs/notebooks/single_stock_example.ipynb)
- [docs/notebooks/zipline_algo_example.ipynb](docs/notebooks/zipline_algo_example.ipynb)
- [pyfolio/examples/single_stock_example.ipynb](pyfolio/examples/single_stock_example.ipynb)
- [pyfolio/examples/slippage_example.ipynb](pyfolio/examples/slippage_example.ipynb)
- [pyfolio/examples/zipline_algo_example.ipynb](pyfolio/examples/zipline_algo_example.ipynb)

</details>



This page provides a comprehensive guide on using PyFolio for analyzing individual stocks. Unlike portfolio analysis that examines multiple assets and transactions, single stock analysis focuses on the performance and risk characteristics of a specific security. This approach is valuable for understanding individual instruments before incorporating them into a portfolio or for evaluating standalone equity investments.

For analyzing trading algorithms with multiple positions and transactions, see [Zipline Algorithm Analysis](#5.2).

## Workflow Overview

The process of analyzing a single stock in PyFolio follows these straightforward steps:

```mermaid
flowchart TD
    A["Import PyFolio"] --> B["Fetch Stock Returns\nutils.get_symbol_rets()"]
    B --> C["Create Returns Tear Sheet\ntears.create_returns_tear_sheet()"]
    C --> D1["Performance Metrics Table"]
    C --> D2["Drawdown Table"]
    C --> D3["Returns Visualizations"]
```

Sources: [pyfolio/examples/single_stock_example.ipynb:25-47]()

## Component Integration

The following diagram illustrates how single stock analysis components integrate within PyFolio's architecture:

```mermaid
flowchart TD
    A["Stock Symbol\n(e.g., 'FB')"] --> B["utils.get_symbol_rets(symbol)"]
    B --> C["pandas.Series of Returns"]
    C --> D["tears.create_returns_tear_sheet(returns)"]
    D --> E1["timeseries.perf_stats(returns)"]
    D --> E2["timeseries.gen_drawdown_table(returns)"]
    D --> E3["plotting.plot_returns(returns)"]
    D --> E4["plotting.plot_drawdowns(returns)"]
    D --> E5["plotting.plot_monthly_returns_heatmap(returns)"]
```

Sources: [pyfolio/examples/single_stock_example.ipynb:25-47]()

## Implementation Example

Here's a simple example demonstrating how to perform single stock analysis in PyFolio:

```python
import pyfolio as pf
%matplotlib inline

# Silence warnings
import warnings
warnings.filterwarnings('ignore')

# Fetch returns for a single stock (Facebook in this example)
stock_rets = pf.utils.get_symbol_rets('FB')

# Create a returns tear sheet for the stock
pf.create_returns_tear_sheet(stock_rets)
```

Sources: [pyfolio/examples/single_stock_example.ipynb:25-30](), [pyfolio/examples/single_stock_example.ipynb:46-47]()

## Generated Outputs

A single stock analysis produces several important outputs:

### 1. Performance Metrics

The tear sheet provides comprehensive performance metrics including:

| Metric | All | In-sample | Out-of-sample |
|--------|-----|-----------|---------------|
| Annual return | 32.8% | 32.9% | 32.6% |
| Cumulative returns | 343.7% | 172.7% | 62.7% |
| Annual volatility | 38.0% | 43.2% | 24.3% |
| Sharpe ratio | 0.93 | 0.87 | 1.28 |
| Calmar ratio | 0.61 | 0.61 | 2.38 |
| Max drawdown | -53.6% | -53.6% | -13.7% |
| Sortino ratio | 1.50 | 1.39 | 2.09 |
| Alpha | 0.20 | 0.21 | 0.18 |
| Beta | 1.04 | 1.01 | 1.11 |

Sources: [pyfolio/examples/single_stock_example.ipynb:74-216]()

### 2. Drawdown Analysis

A detailed analysis of the worst drawdown periods is provided:

| Worst drawdown periods | Net drawdown in % | Peak date | Valley date | Recovery date | Duration |
|------------------------|-------------------|-----------|-------------|---------------|----------|
| 0 | 47.90 | 2012-05-21 | 2012-09-04 | 2013-07-25 | 309 |
| 1 | 22.06 | 2014-03-10 | 2014-04-28 | 2014-07-24 | 99 |
| 2 | 17.34 | 2013-10-18 | 2013-11-25 | 2013-12-17 | 43 |
| 3 | 16.57 | 2015-07-21 | 2015-08-24 | 2015-10-19 | 65 |
| 4 | 13.68 | 2016-10-24 | 2016-12-30 | 2017-02-08 | 78 |

Sources: [pyfolio/examples/single_stock_example.ipynb:218-307]()

### 3. Visualizations

The tear sheet generates several visualizations that provide insight into the stock's performance:

1. **Cumulative returns plot**: Shows the growth of the investment over time
2. **Drawdown plot**: Illustrates periods of decline from previous peaks
3. **Monthly returns heatmap**: Displays returns by month and year
4. **Annual returns plot**: Shows returns for each calendar year
5. **Return distribution plot**: Provides a histogram of return frequencies
6. **Rolling statistics**: Shows metrics like beta and Sharpe ratio over rolling windows

Sources: [pyfolio/examples/single_stock_example.ipynb:310-310]()

## Time Period Analysis

PyFolio automatically segments the analysis into multiple timeframes:
- **Full history**: Complete performance over the entire data range
- **In-sample/Out-of-sample**: Allows comparison between different time periods
- **Annual breakdown**: Performance metrics by calendar year

This enables more nuanced analysis of how performance characteristics may have changed over time.

Sources: [pyfolio/examples/single_stock_example.ipynb:68-72]()

## Advantages and Limitations

### Advantages
- Simple to implement with minimal data requirements (only returns needed)
- Provides comprehensive performance and risk metrics
- Useful for initial screening of individual securities
- Serves as a benchmark for more complex portfolio analysis

### Limitations
- Does not include position sizing or transaction costs
- No explicit sector or factor exposure analysis
- Limited to historical return patterns

For more advanced analyses that include positions, transactions, and multi-asset portfolios, refer to [Zipline Algorithm Analysis](#5.2).

Sources: [pyfolio/examples/single_stock_example.ipynb](), [pyfolio/examples/zipline_algo_example.ipynb]()

---

# Page: Zipline Algorithm Analysis

# Zipline Algorithm Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/examples/single_stock_example.ipynb](pyfolio/examples/single_stock_example.ipynb)
- [pyfolio/examples/slippage_example.ipynb](pyfolio/examples/slippage_example.ipynb)
- [pyfolio/examples/zipline_algo_example.ipynb](pyfolio/examples/zipline_algo_example.ipynb)

</details>



This document explains how to analyze algorithmic trading strategies developed in Zipline using pyfolio. It covers the process of running a Zipline backtest and analyzing its performance with pyfolio's analysis tools. For information about single stock analysis, see [Single Stock Analysis](#5.1), and for information about Bayesian analysis techniques, see [Bayesian Analysis](#5.3).

## Overview

Zipline is a Python library for algorithmic trading that enables users to backtest trading strategies with historical data. pyfolio complements Zipline by providing comprehensive performance and risk analysis tools for evaluating backtest results. Together, they form a powerful toolchain for developing and analyzing trading algorithms.

```mermaid
flowchart TD
    subgraph "Zipline Algorithm Analysis Process"
        A["Develop Trading Algorithm"] --> B["Run Zipline Backtest"]
        B --> C["Extract Results\n(returns, positions, transactions)"]
        C --> D["Analyze with pyfolio"]
        D --> E["Refine Algorithm"]
        E --> A
    end
```

Sources: [pyfolio/examples/zipline_algo_example.ipynb:1-67]()

## Integration Between Zipline and pyfolio

pyfolio is designed to seamlessly integrate with Zipline. After running a backtest in Zipline, the results can be directly fed into pyfolio for analysis without requiring significant data transformation.

```mermaid
flowchart LR
    subgraph "Zipline"
        A["Trading Algorithm"] --> B["Backtest Engine"]
        B --> C["Backtest Results"]
    end
    
    subgraph "pyfolio"
        D["extract_rets_pos_txn_from_zipline"] --> E["Tear Sheet Generator"]
        E --> F["Performance Metrics"]
        E --> G["Risk Analysis"]
        E --> H["Transaction Analysis"]
    end
    
    C -- "Returns\nPositions\nTransactions" --> D
```

Sources: [pyfolio/examples/zipline_algo_example.ipynb:48-59]()

### Data Flow

The key data elements passed from Zipline to pyfolio are:

1. **Returns** - Daily or cumulative returns of the strategy
2. **Positions** - Holdings over time
3. **Transactions** - Individual trades made by the algorithm

pyfolio uses these inputs to generate comprehensive tear sheets that provide insights into the performance, risk, and behavior of the trading strategy.

## Running a Zipline Algorithm

To analyze a Zipline algorithm with pyfolio, you first need to run a backtest in Zipline. The example below shows how to set up and run a basic algorithm in Zipline.

### Setting Up the Environment

```python
import pyfolio as pf
%matplotlib inline

# For silencing warnings
import warnings
warnings.filterwarnings('ignore')

import zipline
%load_ext zipline
!zipline ingest  # Ingest data for backtesting
```

Sources: [pyfolio/examples/zipline_algo_example.ipynb:28-58]()

### Defining and Running an Algorithm

When creating a Zipline algorithm, you'll typically define:

1. `initialize()` - Set up the algorithm parameters
2. `handle_data()` - Logic executed on each trading bar
3. `analyze()` - Post-processing after the backtest is complete

After running the algorithm, Zipline generates a DataFrame containing performance metrics which can be further analyzed with pyfolio.

```mermaid
flowchart TD
    subgraph "Zipline Algorithm Structure"
        A["initialize()"] --> B["handle_data()"]
        B --> C["analyze()"]
        C --> D["Performance Results"]
    end
    
    D -- "Extracted Data" --> E["pyfolio Analysis"]
```

Sources: [pyfolio/examples/zipline_algo_example.ipynb:69-131]()

## Analyzing Results with pyfolio

Once you have run your Zipline algorithm, you can analyze the results using pyfolio's tear sheets.

### Extracting Data from Zipline

pyfolio provides a utility function to extract the required data from Zipline results:

```python
returns, positions, transactions = pf.utils.extract_rets_pos_txn_from_zipline(perf)
```

This function extracts returns, positions, and transactions from the Zipline performance object, which are then used to generate tear sheets.

Sources: [pyfolio/examples/zipline_algo_example.ipynb:48-59]()

### Generating Tear Sheets

pyfolio offers several types of tear sheets for analyzing different aspects of a strategy:

1. **Full Tear Sheet** - Comprehensive analysis including returns, positions, transactions, etc.
2. **Returns Tear Sheet** - Focused on return metrics and distributions
3. **Position Tear Sheet** - Analysis of position sizes and exposures
4. **Transaction Tear Sheet** - Details about trades and turnover

```python
# Generate a full tear sheet
pf.create_full_tear_sheet(returns, positions=positions, transactions=transactions)
```

Sources: [pyfolio/examples/zipline_algo_example.ipynb:65-67]()

## Key Performance Metrics

pyfolio computes numerous performance metrics to evaluate trading strategies. Some of the key metrics include:

| Metric | Description |
|--------|-------------|
| Annual Return | Average annual return of the strategy |
| Cumulative Returns | Total return over the entire backtest period |
| Annual Volatility | Standard deviation of annual returns |
| Sharpe Ratio | Risk-adjusted return (excess return per unit of risk) |
| Maximum Drawdown | Largest peak-to-trough decline |
| Calmar Ratio | Annual return divided by maximum drawdown |
| Omega Ratio | Probability-weighted ratio of gains versus losses |
| Sortino Ratio | Risk-adjusted return focusing on downside risk |
| Alpha | Excess return compared to the benchmark |
| Beta | Measure of strategy's volatility compared to the benchmark |

Sources: [pyfolio/examples/zipline_algo_example.ipynb:76-226]()

## Transaction Analysis

The transaction tear sheet provides insights into trading activity, including:

1. **Daily Turnover** - Percentage of portfolio value traded each day
2. **Transaction Costs** - Impact of slippage and commissions on returns
3. **Volume Participation** - Strategy's trading volume relative to market volume
4. **Trade Analysis** - Statistics on profitable vs. unprofitable trades

```mermaid
flowchart TD
    subgraph "Transaction Analysis Flow"
        A["Raw Transactions"] --> B["Transaction Cost Analysis"]
        A --> C["Turnover Analysis"]
        A --> D["Trade Distribution Analysis"]
        B --> E["Impact on Returns"]
        C --> F["Portfolio Stability"]
        D --> G["Trade Characteristics"]
    end
```

Sources: [pyfolio/examples/slippage_example.ipynb:7-20]()

## Slippage Analysis

Slippage refers to the difference between expected price and executed price when a trade is placed. pyfolio allows you to analyze how sensitive your strategy is to different levels of slippage.

The slippage sweep plots display strategy performance under various slippage assumptions. Additional per-dollar slippage can be applied to returns by providing the `slippage` parameter (in basis points) to the `create_full_tear_sheet` function.

```python
# Apply 5 basis points of slippage
pf.create_full_tear_sheet(returns, positions, transactions, slippage=5)
```

It's important to note that if your performance data already includes slippage, any additional slippage parameter will be applied on top of the existing slippage.

Sources: [pyfolio/examples/slippage_example.ipynb:14-20]()

## Position Analysis

The position tear sheet provides insights into the portfolio's composition and exposures over time:

1. **Sector Exposures** - Breakdown of positions by sector
2. **Position Concentration** - Analysis of largest positions
3. **Holdings Distribution** - Statistics on position sizes
4. **Turnover** - How frequently positions change

This analysis helps identify potential concentration risks and understand the diversification characteristics of the strategy.

## Best Practices

When analyzing Zipline algorithms with pyfolio, consider these best practices:

1. **Realistic Assumptions** - Use realistic transaction costs, slippage, and market impact models
2. **Benchmark Comparison** - Always compare performance to relevant benchmarks
3. **Out-of-Sample Testing** - Test strategies on data not used during development
4. **Parameter Sensitivity** - Test how sensitive the strategy is to parameter changes
5. **Multiple Time Periods** - Analyze performance across different market conditions

## Conclusion

Zipline Algorithm Analysis with pyfolio provides a powerful framework for developing, testing, and refining trading strategies. By leveraging these tools together, you can gain deep insights into the performance, risk, and behavior of your algorithms.

The iterative process of developing algorithms, backtesting with Zipline, analyzing with pyfolio, and refining the strategy helps create more robust and reliable trading algorithms.

---

# Page: Bayesian Analysis

# Bayesian Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/examples/bayesian.ipynb](pyfolio/examples/bayesian.ipynb)

</details>



## Purpose and Scope

This document explains the Bayesian analysis features available in pyfolio, which provide probabilistic methods for assessing portfolio performance under uncertainty. Bayesian analysis allows users to incorporate prior knowledge and generate posterior distributions for various performance metrics, providing a more nuanced view of portfolio performance beyond point estimates. For more general performance analysis methods, see [Performance and Risk Analysis](#2.2).

## Overview of Bayesian Analysis in Portfolio Evaluation

Bayesian analysis in pyfolio offers a statistical framework for quantifying uncertainty in performance metrics. Rather than relying solely on point estimates, Bayesian methods produce probability distributions that reflect the degree of confidence in performance metrics given the available data.

```mermaid
flowchart TD
    subgraph "Bayesian Performance Analysis"
        returns["Returns Data"] --> bayes_tearsheet["create_bayesian_tear_sheet()"]
        benchmark["Benchmark Returns"] --> bayes_tearsheet
        bayes_tearsheet --> posterior_plots["Posterior Plots"]
        bayes_tearsheet --> simulation_plots["MCMC Simulation Plots"]
        bayes_tearsheet --> conf_intervals["Confidence Intervals"]
    end
    
    subgraph "PyFolio Integration"
        bayes_tearsheet --> full_tearsheet["create_full_tear_sheet()"]
        posterior_plots --> alpha_beta["Alpha/Beta Analysis"]
        posterior_plots --> sharpe["Sharpe Ratio Analysis"]
        conf_intervals --> perf_metrics["Performance Metrics"]
    end
```

Sources: System architecture diagrams provided in the context

## Key Components and Workflow

The Bayesian analysis functionality in pyfolio is centered around the `create_bayesian_tear_sheet()` function, which processes returns data to generate posterior distributions for key performance metrics.

```mermaid
sequenceDiagram
    participant User
    participant PyFolio as "PyFolio Bayesian Analysis"
    participant MCMC as "MCMC Sampling Engine"
    participant Visualization as "Bayesian Visualizations"
    
    User->>PyFolio: Returns data
    User->>PyFolio: Benchmark returns
    User->>PyFolio: Prior specifications (optional)
    PyFolio->>MCMC: Configure model
    MCMC->>MCMC: Sample posterior distributions
    MCMC->>PyFolio: Posterior samples
    PyFolio->>Visualization: Generate posterior plots
    PyFolio->>Visualization: Create MCMC diagnostics
    PyFolio->>Visualization: Calculate credible intervals
    Visualization->>User: Display Bayesian tear sheet
```

Sources: System architecture diagrams provided in the context

## Bayesian Performance Metrics

The Bayesian analysis in pyfolio focuses on calculating posterior distributions for key performance metrics, providing a more comprehensive view of uncertainty.

| Metric | Description | Traditional Approach | Bayesian Approach |
|--------|-------------|---------------------|-------------------|
| Alpha | Excess return relative to benchmark | Point estimate | Posterior distribution |
| Beta | Market sensitivity | Point estimate | Posterior distribution |
| Sharpe Ratio | Risk-adjusted return | Point estimate | Posterior distribution |
| Annual Volatility | Return standard deviation | Point estimate | Posterior distribution |
| Drawdown | Maximum peak-to-trough decline | Historical observation | Probabilistic assessment |

Sources: System architecture diagrams and content structure provided

## Using the Bayesian Tear Sheet

The Bayesian tear sheet can be generated as a standalone analysis or incorporated into the full tear sheet workflow. The primary function for Bayesian analysis is `create_bayesian_tear_sheet()`.

### Function Signature and Parameters

The `create_bayesian_tear_sheet()` function typically accepts the following parameters:

- `returns`: Daily returns of the portfolio
- `benchmark_returns`: Daily returns of the benchmark
- `live_start_date`: Date when the strategy began live trading
- `samples`: Number of MCMC samples to draw
- `burn`: Number of initial MCMC samples to discard
- `beta_prior`: Prior for the beta distribution (optional)
- `sharpe_prior`: Prior for the Sharpe ratio distribution (optional)

### Integration with Full Tear Sheet

```mermaid
graph TD
    subgraph "PyFolio Tear Sheets"
        full["create_full_tear_sheet()"]
        returns["create_returns_tear_sheet()"]
        position["create_position_tear_sheet()"]
        txn["create_txn_tear_sheet()"]
        bayes["create_bayesian_tear_sheet()"]
        round_trip["create_round_trip_tear_sheet()"]
    end
    
    full --> returns
    full --> position
    full --> txn
    full --> bayes
    full --> round_trip
    
    subgraph "Bayesian Tear Sheet Components"
        bayes --> alpha_beta["Posterior Alpha/Beta"]
        bayes --> sharpe["Posterior Sharpe Ratio"]
        bayes --> vol["Posterior Volatility"]
        bayes --> trace["MCMC Trace Plots"]
        bayes --> diag["MCMC Diagnostics"]
    end
```

Sources: System architecture diagrams provided in the context

## Bayesian Model Implementation

The Bayesian analysis in pyfolio typically uses Markov Chain Monte Carlo (MCMC) methods to sample from posterior distributions. The implementation likely uses PyMC3 or a similar probabilistic programming framework.

```mermaid
graph TD
    subgraph "Bayesian Model Architecture"
        data["Portfolio & Benchmark Returns"]
        prior["Prior Distributions"]
        model["Bayesian Model"]
        mcmc["MCMC Sampling"]
        post["Posterior Distributions"]
        vis["Visualization"]
    end
    
    data --> model
    prior --> model
    model --> mcmc
    mcmc --> post
    post --> vis
    
    subgraph "Model Components"
        model --> market["Market Model: r_p = α + β·r_m + ε"]
        model --> vol_model["Volatility Model"]
        model --> sharpe_model["Sharpe Ratio Model"]
    end
```

Sources: System architecture diagrams provided in the context

## Interpretation of Bayesian Results

Bayesian analysis provides several advantages for portfolio analysis:

1. **Uncertainty Quantification**: Instead of point estimates, you get full probability distributions.
2. **Incorporation of Prior Knowledge**: Allows integration of domain expertise through prior distributions.
3. **Probabilistic Forecasting**: Enables statements about the probability of future performance.
4. **Small Sample Robustness**: Provides more reliable estimates with limited data.

### Example: Interpreting Posterior Distributions

When examining posterior distributions in the tear sheet:

- **Wide distributions** indicate high uncertainty in the estimate
- **Narrow distributions** suggest more confidence in the estimate
- **Multimodal distributions** may indicate regime-dependent performance
- **Credible intervals** show the range where the true parameter likely falls with a specified probability

## Practical Example Workflow

A typical workflow for Bayesian analysis in pyfolio might look like:

1. Prepare returns and benchmark data
2. Optionally specify prior distributions based on domain knowledge
3. Generate the Bayesian tear sheet
4. Analyze posterior distributions for key metrics
5. Make probabilistic statements about performance
6. Use results to inform decision-making under uncertainty

Sources: System architecture diagrams and content structure provided

## Limitations and Considerations

When using Bayesian analysis in pyfolio, be aware of:

1. **Computational Intensity**: MCMC sampling can be computationally expensive
2. **Prior Sensitivity**: Results may be sensitive to prior specifications
3. **Model Assumptions**: Understand the underlying model assumptions
4. **Convergence Issues**: Check MCMC diagnostics to ensure proper convergence
5. **Interpretation Complexity**: Requires understanding of Bayesian statistics

## Conclusion

The Bayesian analysis features in pyfolio provide a robust framework for quantifying uncertainty in portfolio performance metrics. By generating posterior distributions rather than point estimates, users can make more informed decisions that account for the inherent uncertainty in financial markets. This approach is particularly valuable for strategies with limited track records or in market regimes with high uncertainty.

Sources: System architecture diagrams and content structure provided

---

# Page: Sector Analysis and Round Trips

# Sector Analysis and Round Trips

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyfolio/examples/fama_french_benchmark.ipynb](pyfolio/examples/fama_french_benchmark.ipynb)
- [pyfolio/examples/round_trip_tear_sheet_example.ipynb](pyfolio/examples/round_trip_tear_sheet_example.ipynb)
- [pyfolio/examples/sector_mappings_example.ipynb](pyfolio/examples/sector_mappings_example.ipynb)

</details>



## Overview and Purpose

This document provides a detailed explanation of pyfolio's round trip analysis and sector-based profitability reporting capabilities. Round trip analysis helps quantify the frequency, duration, and profitability of individual trades, while sector analysis allows breaking down performance by security sectors to identify sector exposure and concentration risks.

These analytics are crucial for differentiating between strategies that profit from genuine alpha versus those that rely on a few lucky trades. They provide valuable insights for universe selection, position sizing, and risk management.

For general performance analysis, see [Performance and Risk Analysis](#2.2). For transaction analysis without round trips, see [Transaction Analysis](#3.2).

## What are Round Trip Trades?

A round trip trade refers to a complete trading cycle where a position is opened and then later partially or completely closed out. In pyfolio, a round trip starts when a new long or short position is established. When that position is later reduced or closed, pyfolio calculates the profit/loss, duration, and returns for that specific round trip.

Round trip analysis reconstructs the complete portfolio based on transaction data. When processing trades, pyfolio checks if shares are already present in the portfolio purchased at certain prices, then computes the PnL, returns, and duration when those positions are reduced or closed.

```mermaid
graph TD
    subgraph "Round Trip Concept"
        A["Open Position"] -->|"Time Elapses"| B["Position Held"]
        B -->|"Close Position"| C["Round Trip Complete"]
        C --> D["Metrics: PnL, Duration, Returns"]
    end
```

Sources: [pyfolio/examples/round_trip_tear_sheet_example.ipynb:12-18]()

## Data Flow and Architecture

Round trip analysis in pyfolio takes transaction and position data as input, processes them to identify and calculate metrics for round trips, and optionally incorporates sector mappings to provide sector-level analysis.

```mermaid
flowchart TD
    A["Transaction Data"] --> C["extract_round_trips()"]
    B["Position Data"] --> C
    D["Sector Mappings\n(Optional)"] -.-> E["gen_round_trip_stats()"]
    
    C --> E
    E --> F["Create Round Trip Tear Sheet"]
    
    subgraph "round_trips.py"
        C
        E
    end
    
    subgraph "tears.py"
        F
    end
    
    F --> G1["Summary Stats"]
    F --> G2["PnL Stats"]
    F --> G3["Duration Stats"]
    F --> G4["Return Stats"]
    F --> G5["Symbol Stats"]
    F --> G6["Profitability per Name/Sector"]
```

Sources: [pyfolio/examples/round_trip_tear_sheet_example.ipynb:43-49](), [pyfolio/examples/round_trip_tear_sheet_example.ipynb:57-62]()

## Using Round Trip Analysis

The simplest way to run round trip analysis is to call `create_round_trip_tear_sheet()` with your transaction and position data. You can also pass `round_trips=True` to `create_full_tear_sheet()` to include round trip analysis with other analytics.

```python
# Basic usage
pf.create_round_trip_tear_sheet(transactions, positions, returns)

# With sector mapping
sector_map = {'AAPL': 'Technology', 'JNJ': 'Healthcare', 'XOM': 'Energy'}
pf.create_round_trip_tear_sheet(transactions, positions, returns, sector_map=sector_map)

# As part of a full tear sheet
pf.create_full_tear_sheet(returns, positions=positions, transactions=transactions, 
                         round_trips=True, sector_map=sector_map)
```

Sources: [pyfolio/examples/round_trip_tear_sheet_example.ipynb:71-74]()

## Sector Mapping

Sector mapping enhances round trip analysis by grouping securities into sectors, providing insights into sector-level performance and concentration. This helps identify if outperformance is due to skillful security selection or simply sector exposure.

To use sector mapping, you provide a dictionary or pandas Series mapping security symbols to their corresponding sectors:

```python
# Example sector mapping
sect_map = {
    'COST': 'Consumer Goods', 
    'INTC': 'Technology', 
    'CERN': 'Healthcare', 
    'GPS': 'Technology',
    'MMM': 'Construction', 
    'DELL': 'Technology', 
    'AMD': 'Technology'
}
```

The tear sheet will then include profitability aggregated by sector, helping identify which sectors contributed most to overall performance.

Sources: [pyfolio/examples/round_trip_tear_sheet_example.ipynb:57-62]()

## Understanding the Output

The round trip tear sheet provides comprehensive statistics broken down into several tables:

### 1. Summary Statistics

| Statistic | Description |
|-----------|-------------|
| Total number of round trips | Count of all completed trades |
| Percent profitable | Ratio of winning trades to total trades |
| Winning/Losing/Even round trips | Counts by outcome |

### 2. PnL (Profit and Loss) Statistics

| Statistic | Description |
|-----------|-------------|
| Total profit | Sum of all profits and losses |
| Gross profit/loss | Sum of only profits/losses |
| Profit factor | Ratio of gross profit to gross loss |
| Average trade net profit | Mean profit per trade |
| Average winning/losing trade | Mean profit of winning/losing trades |
| Win:Loss ratio | Ratio of average win to average loss |
| Largest winning/losing trade | Maximum profit/loss |

### 3. Duration Statistics

| Statistic | Description |
|-----------|-------------|
| Average duration | Mean holding period for all trades |
| Median duration | Median holding period |
| Longest/Shortest duration | Extremes of holding periods |

### 4. Return Statistics

| Statistic | Description |
|-----------|-------------|
| Average returns | Mean returns for all, winning, and losing trades |
| Median returns | Median returns for all, winning, and losing trades |
| Largest winning/losing returns | Maximum returns/losses |

### 5. Symbol Statistics

Similar statistics broken down by individual security.

### 6. Profitability by Security and Sector

Tables showing the percentage contribution of each security and sector to overall profitability.

Sources: [pyfolio/examples/round_trip_tear_sheet_example.ipynb:78-702]()

## Implementation Details

Round trip analysis is implemented primarily in the `round_trips.py` module, which depends on the `txn.py` module for transaction processing functionality. The `tears.py` module provides the tear sheet generation capabilities.

The core workflow involves:

1. Extracting round trips from transaction and position data
2. Generating round trip statistics, with optional sector mapping
3. Creating visualizations in the tear sheet

```mermaid
graph LR
    subgraph "Core Implementation"
        A["extract_round_trips()"] --> B["gen_round_trip_stats()"]
        B --> C["create_round_trip_tear_sheet()"]
    end
    
    subgraph "Module Organization"
        D["round_trips.py"] --> E["tears.py"]
        F["txn.py"] --> D
    end
```

Key implementation points:
- Position closing transactions are appended at the last timestamp in the positions data
- This closing transaction realizes the PnL from any open positions as completed round trips
- The analysis tracks both long and short positions separately
- Duration is calculated to the precision available in the timestamp data

Sources: [pyfolio/examples/round_trip_tear_sheet_example.ipynb:12-18]()

## Practical Applications

Round trip and sector analysis provide valuable insights for strategy development and evaluation:

1. **Alpha Verification**: Determine if profitability comes from a few lucky trades or consistent edge
2. **Universe Selection**: Identify which securities or sectors contribute most to profitability
3. **Risk Identification**: Spot concentration risks where performance depends on few names/sectors
4. **Trade Duration Optimization**: Analyze if longer or shorter holding periods are more profitable
5. **Position Sizing**: Evaluate if larger positions have better or worse returns than smaller ones

By combining insights from round trip analysis with other pyfolio analytics, you can develop a comprehensive understanding of your strategy's strengths and weaknesses.

Sources: [pyfolio/examples/round_trip_tear_sheet_example.ipynb:12-18]()

## Integration with Other pyfolio Components

Round trip analysis complements other pyfolio tear sheets by providing transaction-level details that cannot be observed from aggregated returns alone. It fits into the broader pyfolio analysis workflow as follows:

```mermaid
graph TD
    A["Input Data\n(returns, positions, transactions)"] --> B["Returns Analysis\ncreate_returns_tear_sheet()"]
    A --> C["Position Analysis\ncreate_position_tear_sheet()"]
    A --> D["Transaction Analysis\ncreate_txn_tear_sheet()"]
    A --> E["Round Trip Analysis\ncreate_round_trip_tear_sheet()"]
    
    B --> F["Full Analysis\ncreate_full_tear_sheet()"]
    C --> F
    D --> F
    E --> F
```

Round trip analysis is particularly useful when combined with position and transaction analysis to get a complete picture of trading behavior and performance.

Sources: [pyfolio/examples/round_trip_tear_sheet_example.ipynb:71-74]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [conda/bld.bat](conda/bld.bat)
- [conda/build.sh](conda/build.sh)
- [conda/meta.yaml](conda/meta.yaml)
- [mkdocs.yml](mkdocs.yml)
- [pyfolio/__init__.py](pyfolio/__init__.py)
- [pyfolio/ipycompat.py](pyfolio/ipycompat.py)
- [pyfolio/tests/test_nbs.py](pyfolio/tests/test_nbs.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This guide provides essential information for developers who want to contribute to PyFolio. It covers development environment setup, testing procedures, documentation practices, and contribution workflows. For information about using PyFolio in your own projects, refer to the [Overview](#1) and [Usage Examples](#5).

## Installation and Setup for Development

### Setting Up a Development Environment

To set up PyFolio for development, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/quantopian/pyfolio.git
   cd pyfolio
   ```

2. Install development dependencies:
   ```bash
   pip install -e .[all]
   ```

   This command installs PyFolio in development mode with all the dependencies needed for testing.

### Dependencies

PyFolio has several dependencies that need to be installed for development:

```mermaid
graph TD
    subgraph "Development Dependencies"
        core["Core Dependencies"]
        test["Test Dependencies"]
        all["All Dependencies"]
    end
    
    subgraph "Core Requirements"
        ipython["ipython"]
        matplotlib["matplotlib>=1.4.0"]
        numpy["numpy>=1.11.1"]
        pandas["pandas>=0.18.1"]
        pytz["pytz>=2014.10"]
        scipy["scipy>=0.14.0"]
        sklearn["scikit-learn>=0.16.1"]
        seaborn["seaborn>=0.7.1"]
        empyrical["empyrical>=0.5.0"]
    end
    
    subgraph "Test Requirements"
        nose["nose>=1.3.7"]
        nose_param["nose-parameterized>=0.5.0"]
        runipy["runipy>=0.1.3"]
    end
    
    core --> ipython
    core --> matplotlib
    core --> numpy
    core --> pandas
    core --> pytz
    core --> scipy
    core --> sklearn
    core --> seaborn
    core --> empyrical
    
    test --> nose
    test --> nose_param
    test --> runipy
    
    all --> core
    all --> test
```

Sources: [setup.py:44-61]()

### Python Version Compatibility

PyFolio supports Python 2.7, 3.4, and 3.5. The CI system tests against these versions to ensure compatibility.

Sources: [setup.py:29-40](), [.travis.yml:4-6]()

## Repository Structure

The PyFolio repository is organized as follows:

```mermaid
graph TD
    root["Repository Root"]
    pyfolio["pyfolio/"]
    tests["pyfolio/tests/"]
    examples["examples/"]
    conda["conda/"]
    docs["docs/"]
    
    root --> pyfolio
    root --> examples
    root --> conda
    root --> docs
    
    pyfolio --> tests
    
    subgraph "Core Modules"
        tears["tears.py"]
        plotting["plotting.py"]
        timeseries["timeseries.py"]
        utils["utils.py"]
        pos["pos.py"]
        txn["txn.py"]
        perf_attrib["perf_attrib.py"]
        roundtrips["round_trips.py"]
        capacity["capacity.py"]
    end
    
    pyfolio --> tears
    pyfolio --> plotting
    pyfolio --> timeseries
    pyfolio --> utils
    pyfolio --> pos
    pyfolio --> txn
    pyfolio --> perf_attrib
    pyfolio --> roundtrips
    pyfolio --> capacity
```

Sources: [pyfolio/__init__.py:1-19](), [setup.py:74-75]()

## Testing Framework

PyFolio uses `nose` as its testing framework. Tests are located in the `pyfolio/tests/` directory.

### Running Tests

To run the tests:

```bash
nosetests
```

For a specific test file:

```bash
nosetests pyfolio/tests/test_file.py
```

### Notebook Tests

PyFolio includes a system to test example notebooks using `runipy`:

```mermaid
graph TD
    test_nbs["test_nbs.py"]
    notebook_runner["NotebookRunner"]
    examples["example/*.ipynb files"]
    
    test_nbs --> notebook_runner
    notebook_runner --> examples
    
    subgraph "Testing Process"
        find["Find all notebooks"]
        read["Read notebook"]
        run["Run notebook"]
        validate["Validate no exceptions"]
    end
    
    find --> read
    read --> run
    run --> validate
```

The notebook testing system loads each notebook in the `examples/` directory and executes all cells, checking for exceptions.

Sources: [pyfolio/tests/test_nbs.py:1-22](), [setup.py:56]()

### Continuous Integration

PyFolio uses Travis CI for continuous integration testing. The CI configuration is defined in `.travis.yml` and tests:

- Python 2.7 with pandas 0.18.1
- Python 3.7 with pandas 0.25.0

The CI process also includes a linting step using `flake8` to ensure code quality.

Sources: [.travis.yml:1-55]()

## Documentation

PyFolio's documentation is built using MkDocs, a Markdown-based documentation system.

### Documentation Structure

The documentation is organized as follows:

```mermaid
graph TD
    mkdocs["mkdocs.yml"]
    index["docs/index.md"]
    whatsnew["docs/whatsnew.md"]
    
    tutorials["Tutorial notebooks"]
    single_stock["Single stock example"]
    zipline_algo["Zipline algorithm example"]
    sector["Sector analysis example"]
    round_trip["Round trip analysis example"]
    slippage["Slippage analysis example"]
    
    mkdocs --> index
    mkdocs --> whatsnew
    mkdocs --> tutorials
    
    tutorials --> single_stock
    tutorials --> zipline_algo
    tutorials --> sector
    tutorials --> round_trip
    tutorials --> slippage
```

Sources: [mkdocs.yml:1-16]()

### Building Documentation

To build the documentation:

1. Install MkDocs:
   ```bash
   pip install mkdocs
   ```

2. Build the documentation:
   ```bash
   mkdocs build
   ```

3. To preview the documentation locally:
   ```bash
   mkdocs serve
   ```

### Documentation Guidelines

When adding or updating documentation:

1. Use Markdown syntax for all documentation files
2. Place example notebooks in the `examples/` directory
3. Add notebook references to `mkdocs.yml` if they should appear in the documentation
4. Ensure all public functions have proper docstrings

## Contribution Workflow

The recommended workflow for contributing to PyFolio is:

```mermaid
graph LR
    fork["Fork repository"]
    clone["Clone fork locally"]
    branch["Create feature branch"]
    develop["Make changes"]
    test["Run tests"]
    document["Update documentation"]
    push["Push changes"]
    pr["Create pull request"]
    
    fork --> clone
    clone --> branch
    branch --> develop
    develop --> test
    test --> document
    document --> push
    push --> pr
    
    subgraph "Quality Checks"
        style_check["Run flake8"]
        unit_tests["Run unit tests"]
        notebook_tests["Run notebook tests"]
    end
    
    test --> style_check
    test --> unit_tests
    test --> notebook_tests
```

### Pull Request Guidelines

When submitting a pull request:

1. Create a feature branch for your changes
2. Ensure all tests pass by running `nosetests`
3. Add tests for new functionality
4. Update documentation as needed
5. Follow the existing code style
6. Add an entry to the changelog if appropriate

### Code Style

PyFolio follows PEP 8 Python style guidelines. Use `flake8` to check your code for style issues:

```bash
flake8 pyfolio
```

This is the same check that's run in the CI process.

Sources: [.travis.yml:43-44]()

## Package Distribution

PyFolio is distributed through PyPI and Conda. The package configuration is managed through `setup.py` and Conda recipe files.

### Building a conda package

The conda recipe is located in the `conda/` directory. To build a conda package:

```bash
cd conda
conda build .
```

Sources: [conda/meta.yaml:1-44](), [conda/build.sh:1-10](), [conda/bld.bat:1-9]()

## IPython Compatibility

PyFolio maintains compatibility with different versions of IPython through its `ipycompat.py` module. This module handles importing from different locations depending on the IPython version.

Sources: [pyfolio/ipycompat.py:1-20]()

---

This development guide provides the essential information needed to start contributing to PyFolio. For more detailed information about the system architecture and components, refer to the [Core Architecture](#2) documentation.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [conda/bld.bat](conda/bld.bat)
- [conda/build.sh](conda/build.sh)
- [conda/meta.yaml](conda/meta.yaml)
- [pyfolio/__init__.py](pyfolio/__init__.py)
- [setup.py](setup.py)

</details>



This document outlines the process for installing PyFolio for development purposes. It covers prerequisites, installation methods, and verification steps to ensure a properly functioning development environment. For information about running tests after installation, see [Testing](#6.2).

## Purpose

PyFolio is a Python library for performance and risk analysis of financial portfolios. This guide specifically focuses on setting up the development environment, which allows you to modify the codebase, run tests, and contribute to the project.

## Prerequisites

Before installing PyFolio for development, ensure you have the following:

1. Python environment (supports Python 2.7, 3.4, 3.5, and 3.7)
2. Git for version control
3. Package management tool (pip or conda)

## Installation Methods

There are several ways to install PyFolio depending on your requirements and preferred workflow.

### Dependency Structure

The diagram below illustrates PyFolio's core dependencies that will be installed:

```mermaid
graph TD
    subgraph "PyFolio Dependencies"
        pyfolio["pyfolio"]
        ipython["ipython >=3.2.3"]
        matplotlib["matplotlib >=1.4.0"]
        numpy["numpy >=1.11.1"]
        pandas["pandas >=0.18.1"]
        pytz["pytz >=2014.10"]
        scipy["scipy >=0.14.0"]
        sklearn["scikit-learn >=0.16.1"]
        seaborn["seaborn >=0.7.1"]
        empyrical["empyrical >=0.5.0"]
    end
    
    pyfolio --> ipython
    pyfolio --> matplotlib
    pyfolio --> numpy
    pyfolio --> pandas
    pyfolio --> pytz
    pyfolio --> scipy
    pyfolio --> sklearn
    pyfolio --> seaborn
    pyfolio --> empyrical
    
    subgraph "Test Dependencies"
        nose["nose >=1.3.7"]
        nose_param["nose-parameterized >=0.5.0"]
        runipy["runipy >=0.1.3"]
    end
    
    pyfolio -..-> nose
    pyfolio -..-> nose_param
    pyfolio -..-> runipy
```

Sources: [setup.py:44-61]()

### Development Installation Process

```mermaid
flowchart TD
    start["Start Installation"]
    clone["Clone Repository"]
    setupenv["Set Up Environment"]
    installdev["Install in Development Mode"]
    verify["Verify Installation"]
    end["Installation Complete"]
    
    start --> clone
    clone --> setupenv
    setupenv --> installdev
    installdev --> verify
    verify --> end
    
    subgraph "Clone Repository Steps"
        git_clone["git clone https://github.com/quantopian/pyfolio.git"]
        change_dir["cd pyfolio"]
    end
    
    subgraph "Environment Setup Options"
        conda_env["Create Conda Environment"]
        venv["Create Python Virtual Environment"]
    end
    
    subgraph "Development Installation"
        pip_install["pip install -e .[all]"]
    end
    
    clone --> git_clone
    git_clone --> change_dir
    
    setupenv --> conda_env
    setupenv --> venv
    
    installdev --> pip_install
```

Sources: [setup.py:63-81](), [.travis.yml:38-41]()

### Option 1: Development Installation with pip

For development work, install PyFolio in editable mode using pip:

1. Clone the repository:
   ```bash
   git clone https://github.com/quantopian/pyfolio.git
   cd pyfolio
   ```

2. Install in development mode with all dependencies:
   ```bash
   pip install -e .[all]
   ```

   This installs PyFolio in "editable" mode, meaning changes to the source code will be immediately reflected without needing to reinstall.

Sources: [setup.py:58-61]()

### Option 2: Development Installation with conda

PyFolio can also be installed using conda, which is particularly useful for managing complex dependencies:

1. Clone the repository:
   ```bash
   git clone https://github.com/quantopian/pyfolio.git
   cd pyfolio
   ```

2. Create a conda environment:
   ```bash
   conda create -n pyfolio-dev python=3.7 ipython numpy scipy matplotlib pandas seaborn scikit-learn
   conda activate pyfolio-dev
   ```

3. Install PyFolio in development mode:
   ```bash
   pip install -e .[all]
   ```

Sources: [.travis.yml:38-41](), [conda/meta.yaml:13-28]()

## Dependency Details

The table below provides details about PyFolio's dependencies:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| ipython | 3.2.3 | Interactive computing and notebook support |
| matplotlib | 1.4.0 | Plotting and visualization |
| numpy | 1.11.1 | Numerical computations |
| pandas | 0.18.1 | Data manipulation and analysis |
| pytz | 2014.10 | Timezone handling |
| scipy | 0.14.0 | Scientific computing functions |
| scikit-learn | 0.16.1 | Machine learning algorithms |
| seaborn | 0.7.1 | Enhanced visualization |
| empyrical | 0.5.0 | Financial risk and performance analytics |

For testing, additional dependencies are required:

| Test Dependency | Minimum Version | Purpose |
|-----------------|-----------------|---------|
| nose | 1.3.7 | Testing framework |
| nose-parameterized | 0.5.0 | Parameterized test support |
| runipy | 0.1.3 | Running IPython notebooks |

Sources: [setup.py:44-56]()

## Package Structure

PyFolio's package structure is organized as follows:

```mermaid
graph TD
    pyfolio["pyfolio/"]
    init["__init__.py"]
    utils["utils.py"]
    timeseries["timeseries.py"]
    pos["pos.py"]
    txn["txn.py"]
    interesting["interesting_periods.py"]
    capacity["capacity.py"]
    round_trips["round_trips.py"]
    perf_attrib["perf_attrib.py"]
    tears["tears.py"]
    plotting["plotting.py"]
    tests["tests/"]
    
    pyfolio --> init
    pyfolio --> utils
    pyfolio --> timeseries
    pyfolio --> pos
    pyfolio --> txn
    pyfolio --> interesting
    pyfolio --> capacity
    pyfolio --> round_trips
    pyfolio --> perf_attrib
    pyfolio --> tears
    pyfolio --> plotting
    pyfolio --> tests
```

Sources: [pyfolio/__init__.py:1-19](), [setup.py:74-75]()

## Verifying Installation

After installing PyFolio, verify the installation by:

1. Importing the package in Python:
   ```python
   import pyfolio
   print(pyfolio.__version__)
   ```

2. Running basic tests:
   ```bash
   nosetests pyfolio
   ```

## Troubleshooting Common Issues

### Python Version Compatibility

PyFolio has specific version requirements for dependencies based on your Python version:

- For Python 2.7, 3.4, and 3.5: All dependencies should work as specified
- For Python versions ≥ 3.3: IPython 6+ is supported
- For Python versions < 3.3: IPython must be < 6

Sources: [setup.py:42-45]()

### Pandas Version Compatibility

The Travis CI configuration shows specific Pandas version testing:

- Python 2.7 is tested with Pandas 0.18.1
- Python 3.7 is tested with Pandas 0.25.0

This indicates potential compatibility issues if using different combinations.

Sources: [.travis.yml:8-17]()

### Conda Environment Issues

If you encounter issues with the conda installation, try:

1. Making sure conda is updated:
   ```bash
   conda update -n base -c defaults conda
   ```

2. Creating a clean environment:
   ```bash
   conda create -n pyfolio-dev-clean --yes python=3.7
   conda activate pyfolio-dev-clean
   conda install --yes ipython numpy scipy matplotlib pandas seaborn scikit-learn
   pip install -e .[all]
   ```

Sources: [.travis.yml:32-35]()

## Next Steps

After installing PyFolio for development, you may want to:

1. Run the test suite to ensure everything is working properly (see [Testing](#6.2))
2. Review and build the documentation (see [Documentation](#6.3))
3. Explore the example notebooks to understand how PyFolio is used

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/simple_tear_0.png](docs/simple_tear_0.png)
- [docs/simple_tear_1.png](docs/simple_tear_1.png)
- [pyfolio/tests/matplotlibrc](pyfolio/tests/matplotlibrc)
- [pyfolio/tests/test_tears.py](pyfolio/tests/test_tears.py)

</details>



This page documents the testing framework used in PyFolio to ensure the reliability and functionality of its core components, particularly the tear sheet generation system.

## Purpose and Scope

The purpose of the testing framework in PyFolio is to verify that the various tear sheet functions can handle different parameter combinations without errors. These tests ensure that the main outputs of PyFolio (the tear sheets that visualize portfolio performance) are robust and reliable. This document covers the testing structure, test data management, test cases, running tests, and guidelines for adding new tests.

## Test Files

PyFolio's test suite consists of the following files:

| File | Description |
|------|-------------|
| `test_tears.py` | Tests for the tear sheet generation functions |
| `matplotlibrc` | Configuration file for matplotlib, setting the backend to 'Agg' for non-interactive testing |

Sources:
- [pyfolio/tests/test_tears.py]()
- [pyfolio/tests/matplotlibrc]()

## Testing Architecture

PyFolio uses a combination of Python's `unittest` framework and the `nose_parameterized` library for its testing infrastructure. The tests for tear sheet functions also use matplotlib's testing utilities to handle the cleanup of plot resources.

### Testing Framework Diagram

```mermaid
graph TD
    subgraph "Testing Framework Components"
        unittest["unittest.TestCase"]
        nose_parameterized["nose_parameterized.parameterized"]
        matplotlib_cleanup["matplotlib.testing.decorators.cleanup"]
    end
    
    subgraph "PyFolio Tests"
        test_tears["pyfolio/tests/test_tears.py"]
        positions_test_case["PositionsTestCase"]
        test_methods["Test Methods for Tear Sheets"]
    end
    
    unittest --> positions_test_case
    nose_parameterized --> test_methods
    matplotlib_cleanup --> test_methods
    positions_test_case --> test_methods
    test_tears --> positions_test_case
```

Sources: 
- [pyfolio/tests/test_tears.py:1-4]() - Import of TestCase and parameterized
- [pyfolio/tests/test_tears.py:1]() - Import of cleanup decorator from matplotlib.testing.decorators
- [pyfolio/tests/test_tears.py:21-24]() - PositionsTestCase class definition
- [pyfolio/tests/matplotlibrc]() - Configuration for matplotlib Agg backend

## Test Data Management

The tests use sample data files stored in the `test_data` directory. The `PositionsTestCase` class loads and prepares this data for use in the tests.

### Test Data Flow Diagram

```mermaid
graph TD
    subgraph "Test Data Files"
        returns_csv["test_data/test_returns.csv.gz"]
        txn_csv["test_data/test_txn.csv.gz"]
        pos_csv["test_data/test_pos.csv.gz"]
    end
    
    subgraph "Data Processing Functions"
        to_utc["pyfolio.utils.to_utc"]
        to_series["pyfolio.utils.to_series"]
    end
    
    subgraph "PositionsTestCase Properties"
        test_returns["self.test_returns"]
        test_txn["self.test_txn"]
        test_pos["self.test_pos"]
    end
    
    returns_csv --> to_utc
    to_utc --> to_series
    to_series --> test_returns
    
    txn_csv --> to_utc
    to_utc --> test_txn
    
    pos_csv --> to_utc
    to_utc --> test_pos
```

Sources:
- [pyfolio/tests/test_tears.py:25-36]() - Loading of test data
- [pyfolio/tests/test_tears.py:11]() - Import of utility functions

## Test Cases

The `PositionsTestCase` class contains test methods for each of the tear sheet creation functions. These tests use `parameterized.expand` to run with different parameter combinations, ensuring that the functions work correctly in various scenarios.

### Test Methods Diagram

```mermaid
graph TD
    subgraph "PositionsTestCase Test Methods"
        test_full["test_create_full_tear_sheet_breakdown"]
        test_simple["test_create_simple_tear_sheet_breakdown"]
        test_returns["test_create_returns_tear_sheet_breakdown"]
        test_position["test_create_position_tear_sheet_breakdown"]
        test_txn["test_create_txn_tear_sheet_breakdown"]
        test_round_trip["test_create_round_trip_tear_sheet_breakdown"]
        test_interesting["test_create_interesting_times_tear_sheet_breakdown"]
    end
    
    subgraph "PyFolio Tear Sheet Functions"
        create_full["create_full_tear_sheet"]
        create_simple["create_simple_tear_sheet"]
        create_returns["create_returns_tear_sheet"]
        create_position["create_position_tear_sheet"]
        create_txn["create_txn_tear_sheet"]
        create_round_trip["create_round_trip_tear_sheet"]
        create_interesting["create_interesting_times_tear_sheet"]
    end
    
    test_full -- "calls with various parameters" --> create_full
    test_simple -- "calls with various parameters" --> create_simple
    test_returns -- "calls with various parameters" --> create_returns
    test_position -- "calls with various parameters" --> create_position
    test_txn -- "calls with various parameters" --> create_txn
    test_round_trip -- "calls with various parameters" --> create_round_trip
    test_interesting -- "calls with various parameters" --> create_interesting
```

Sources:
- [pyfolio/tests/test_tears.py:38-123]() - Test methods for tear sheet functions
- [pyfolio/tests/test_tears.py:12-18]() - Import of tear sheet functions

## Parameter Testing

The tests use a parameterized approach to verify that tear sheet functions work with different parameter combinations. This table shows some of the key parameters tested:

| Parameter | Description | Tested Values |
|-----------|-------------|---------------|
| slippage | Slippage rate | 0, 1 |
| live_start_date | Date to start "live" analysis | None, test_returns.index[-20] |
| round_trips | Whether to include round trip analysis | True, False |
| hide_positions | Whether to hide positions | True, False |
| cone_std | Cone standard deviation | 1, default |
| bootstrap | Whether to use bootstrap | True, False |
| show_and_plot_top_pos | Number of top positions to plot | 0, 1 |
| unadjusted_returns | Unadjusted returns | None, test_returns |
| sector_mappings | Sector mappings dictionary | {}, default |
| legend_loc | Legend location | 1, default |

Sources:
- [pyfolio/tests/test_tears.py:38-46]() - Parameters for full tear sheet tests
- [pyfolio/tests/test_tears.py:55-57]() - Parameters for simple tear sheet tests
- [pyfolio/tests/test_tears.py:67-72]() - Parameters for returns tear sheet tests
- [pyfolio/tests/test_tears.py:80-84]() - Parameters for position tear sheet tests
- [pyfolio/tests/test_tears.py:92-94]() - Parameters for transaction tear sheet tests
- [pyfolio/tests/test_tears.py:103-105]() - Parameters for round trip tear sheet tests
- [pyfolio/tests/test_tears.py:114-116]() - Parameters for interesting times tear sheet tests

## Relationship to Core Architecture

The tests in `test_tears.py` focus on the tear sheet generation functionality, which is the primary output of PyFolio. The tear sheets combine various analyses into comprehensive reports.

### Tests in System Architecture Diagram

```mermaid
graph TD
    subgraph "Core Components"
        tears["tears.py"]
        plotting["plotting.py"]
        timeseries["timeseries.py"]
        utils["utils.py"]
        pos["pos.py"]
        txn["txn.py"]
        perf_attrib["perf_attrib.py"]
        round_trips["round_trips.py"]
        capacity["capacity.py"]
    end
    
    subgraph "Tests"
        test_tears["test_tears.py"]
    end
    
    test_tears -- "tests" --> tears
    tears --> plotting
    tears --> timeseries
    tears --> utils
    tears --> pos
    tears --> txn
    tears --> perf_attrib
    tears --> round_trips
    tears --> capacity
```

Sources:
- System architecture information provided

## Running Tests

To run the tests, you can use Python's unittest framework or a test runner like nose or pytest:

```bash
# To run all tests
python -m unittest discover pyfolio/tests

# To run a specific test file
python -m unittest pyfolio/tests/test_tears.py
```

Sources:
- Standard Python unittest practices

## Adding New Tests

To add new tests for PyFolio, follow these guidelines:

1. Create a new test file in the `pyfolio/tests` directory if you're testing a new module
2. Extend the existing test cases if you're adding tests for existing modules
3. Use `parameterized.expand` for tests that should run with different parameters
4. Use the `@cleanup` decorator for tests that generate matplotlib plots
5. Use the sample data from the `test_data` directory or create new sample data as needed

For example, to add a new test for a tear sheet function:

```python
@parameterized.expand([({},),
                      ({'new_param': True},),
                      ])
@cleanup
def test_create_new_tear_sheet_breakdown(self, kwargs):
    create_new_tear_sheet(self.test_returns,
                         positions=self.test_pos,
                         transactions=self.test_txn,
                         **kwargs
                         )
```

Sources:
- [pyfolio/tests/test_tears.py:38-46]() - Example of parameterized test method
- [pyfolio/tests/test_tears.py:1]() - Import of cleanup decorator
- [pyfolio/tests/test_tears.py:47]() - Usage of cleanup decorator

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs.yml](mkdocs.yml)
- [pyfolio/ipycompat.py](pyfolio/ipycompat.py)
- [pyfolio/tests/test_nbs.py](pyfolio/tests/test_nbs.py)

</details>



## Purpose and Scope

This document explains the documentation system used in pyfolio, including how documentation is structured, built, tested, and maintained. It covers the tools and workflows needed for developers who want to contribute to pyfolio's documentation. For information about installing pyfolio for development, see [Installation and Setup](#6.1). For details on running tests, see [Testing](#6.2).

## Documentation Structure

Pyfolio uses MkDocs, a static site generator specifically designed for project documentation. The documentation structure is defined in the mkdocs.yml configuration file.

```mermaid
graph TD
    subgraph "Documentation Structure"
        root["Documentation Root"]
        overview["Overview (index.md)"]
        releases["Releases (whatsnew.md)"]
        tutorial["Tutorial Section"]
        
        singleStock["Single Stock Example"]
        ziplineAlgo["Zipline Algorithm Example"]
        sectorAnalysis["Sector Analysis"]
        roundTrip["Round Trip Analysis"]
        slippage["Slippage Analysis"]
        
        root --> overview
        root --> releases
        root --> tutorial
        
        tutorial --> singleStock
        tutorial --> ziplineAlgo
        tutorial --> sectorAnalysis
        tutorial --> roundTrip
        tutorial --> slippage
    end
```

Sources: [mkdocs.yml:5-14]()

The documentation consists of:
- An overview page (index.md) serving as the landing page
- A releases page documenting version changes
- A tutorial section containing multiple Jupyter notebook examples converted to markdown

## Documentation Tools and Files

The documentation system in pyfolio relies on several key components:

```mermaid
graph LR
    subgraph "Documentation System Components"
        mkdocs["MkDocs"]
        jupyter["Jupyter Notebooks"]
        runipy["RunIPy"]
        markdown["Markdown Files"]
        
        jupyter -- "Converted to" --> markdown
        markdown -- "Processed by" --> mkdocs
        runipy -- "Tests" --> jupyter
        mkdocs -- "Generates" --> site["Static Documentation Site"]
    end
```

Sources: [mkdocs.yml:1-16](), [pyfolio/tests/test_nbs.py:1-23]()

Components include:
- **MkDocs**: The static site generator that converts markdown files to HTML
- **Jupyter Notebooks**: Used for tutorials and examples
- **RunIPy**: Used to test the Jupyter notebooks
- **Markdown Files**: The primary format for documentation content

## Building the Documentation

To build the pyfolio documentation locally, you need to have MkDocs installed. The documentation build process converts the source files into a static website.

```mermaid
flowchart TD
    subgraph "Documentation Build Process"
        install["Install MkDocs and dependencies"]
        clone["Clone pyfolio repository"]
        navigate["Navigate to repository root"]
        build["Run 'mkdocs build'"]
        serve["Run 'mkdocs serve' (optional)"]
        
        install --> clone
        clone --> navigate
        navigate --> build
        build --> serve
        
        serve -- "Preview at http://127.0.0.1:8000" --> browser["Web Browser"]
    end
```

Sources: [mkdocs.yml:1-16]()

The build process:
1. Install MkDocs and necessary dependencies
2. Clone the pyfolio repository 
3. Navigate to the repository root
4. Run `mkdocs build` to generate the site
5. Optionally run `mkdocs serve` to preview locally

## Jupyter Notebooks as Documentation

Pyfolio makes extensive use of Jupyter notebooks for examples and tutorials. These notebooks serve dual purposes:

1. As interactive tutorials that users can run
2. As source material for the documentation website

```mermaid
flowchart LR
    subgraph "Notebook Documentation Workflow"
        notebook["Jupyter Notebook (.ipynb)"]
        markdown["Markdown (.md)"]
        docs["Documentation Site"]
        
        notebook -- "Convert to Markdown" --> markdown
        markdown -- "MkDocs Build Process" --> docs
    end
```

Sources: [mkdocs.yml:8-13](), [pyfolio/tests/test_nbs.py:1-23]()

The tutorial section of the documentation includes notebooks demonstrating:
- Single stock analysis
- Zipline algorithm analysis
- Sector analysis
- Round trip analysis
- Slippage analysis

## Testing Documentation

Documentation testing focuses primarily on ensuring that example notebooks run without errors. The `test_nbs.py` script automates this process.

```mermaid
flowchart TD
    subgraph "Documentation Testing Process"
        test["test_nbs.py"]
        notebooks["Example Notebooks"]
        runipy["NotebookRunner (RunIPy)"]
        
        test -- "Finds notebooks" --> notebooks
        notebooks -- "Loaded via IPython compatibility layer" --> runipy
        runipy -- "Executes each cell" --> results["Test Results"]
        
        results -- "Passes if no exceptions" --> pass["Documentation Valid"]
        results -- "Fails if exceptions occur" --> fail["Documentation Errors"]
    end
```

Sources: [pyfolio/tests/test_nbs.py:1-23](), [pyfolio/ipycompat.py:1-20]()

The testing process:
1. The `test_nbs.py` script locates all `.ipynb` files in the examples directory
2. Each notebook is loaded using the IPython compatibility layer in `ipycompat.py`
3. The `NotebookRunner` executes each cell in the notebook
4. If any cell raises an exception, the test fails
5. All notebooks must execute without errors for the documentation to be considered valid

## Contributing to Documentation

When contributing to pyfolio's documentation, follow these key principles:

```mermaid
flowchart LR
    subgraph "Documentation Contribution Workflow"
        fork["Fork Repository"]
        branch["Create Branch"]
        changes["Make Documentation Changes"]
        build["Build Documentation Locally"]
        test["Run Notebook Tests"]
        pr["Create Pull Request"]
        
        fork --> branch
        branch --> changes
        changes --> build
        build --> test
        test --> pr
    end
```

Sources: [mkdocs.yml:1-16](), [pyfolio/tests/test_nbs.py:1-23]()

Key documentation files to be aware of:
- `mkdocs.yml`: Defines the documentation structure and settings
- `.md` files: Standard markdown documentation files
- `.ipynb` files in the examples directory: Executable notebooks that are part of the documentation

When creating or modifying documentation:
1. Ensure markdown syntax is correct
2. If modifying notebooks, ensure they run without errors
3. Build and preview changes locally before submitting
4. Make sure documentation changes are consistent with the API they're describing

## Documentation-Code Relationship

The documentation in pyfolio directly relates to the codebase structure, with specific documentation components mapping to code modules.

```mermaid
graph TD
    subgraph "Documentation-Code Mapping"
        subgraph "Core Documentation"
            overviewDoc["Overview"]
            tutorialDoc["Tutorials"]
            apiDoc["API Documentation"]
        end
        
        subgraph "Code Organization"
            tears["tears.py"]
            plotting["plotting.py"]
            timeseries["timeseries.py"]
            pos["pos.py"]
            txn["txn.py"]
            utils["utils.py"]
        end
        
        overviewDoc -.-> tears
        tutorialDoc -.-> tears
        tutorialDoc -.-> plotting
        apiDoc -.-> tears
        apiDoc -.-> plotting
        apiDoc -.-> timeseries
        apiDoc -.-> pos
        apiDoc -.-> txn
        apiDoc -.-> utils
    end
```

Sources: [mkdocs.yml:5-14]()

The pyfolio documentation structure reflects the organization of the codebase:
- The overview introduces the high-level functionality provided by the main modules
- Tutorials demonstrate real-world usage of different capabilities
- Each core module has corresponding API documentation

## Version and Release Documentation

Documentation for new releases is maintained in the `whatsnew.md` file, which catalogs changes, enhancements, and bug fixes for each version.

```mermaid
flowchart TD
    subgraph "Release Documentation Process"
        develop["Development Work"]
        docChanges["Update Documentation"]
        changelog["Update whatsnew.md"]
        version["Update Version Numbers"]
        release["Release"]
        
        develop --> docChanges
        docChanges --> changelog
        changelog --> version
        version --> release
    end
```

Sources: [mkdocs.yml:7]()

When preparing a new release:
1. Ensure all new features are documented
2. Update existing documentation to reflect any API changes
3. Add entry to `whatsnew.md` describing the changes in the new version
4. Update version numbers in appropriate files
5. Build and verify the documentation before finalizing the release