<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/pyfolio · page 3 Specialized Analysis Modules · fetched 2026-11-12 -->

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

