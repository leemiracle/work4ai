<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/pyfolio · page 1 Overview · fetched 2026-11-12 -->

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

