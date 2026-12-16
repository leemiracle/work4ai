<!-- source: DeepWiki mcp.deepwiki.com · repo kernc/backtesting.py · page 9 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [backtesting/_plotting.py](backtesting/_plotting.py)
- [backtesting/_stats.py](backtesting/_stats.py)
- [backtesting/_util.py](backtesting/_util.py)
- [backtesting/backtesting.py](backtesting/backtesting.py)
- [backtesting/lib.py](backtesting/lib.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the `backtesting.py` framework. It serves as a technical reference for engineers to understand the internal nomenclature and implementation details.

## Core Domain Terms

### OHLCV
Standard financial data format representing **O**pen, **H**igh, **L**ow, **C**lose, and **V**olume for a given time period (bar). The framework expects a `pandas.DataFrame` with these columns as input to the `Backtest` class [backtesting/backtesting.py:163-164]().

### Indicator
A derived data series (or tuple of series) calculated from OHLC data. In `backtesting.py`, indicators are wrapped in the `_Indicator` class, which extends `_Array` to provide optimized NumPy access while maintaining a link to the original data index [backtesting/_util.py:152-153](). Indicators are declared using the `Strategy.I()` method [backtesting/backtesting.py:77-80]().

### Equity Curve
A time-series representing the total account value (cash + unrealized PnL) over the duration of the backtest. It is returned in the results `pd.Series` under the key `_equity_curve` [backtesting/backtesting.py:530-534]().

### Drawdown
The peak-to-trough decline during a specific period for an investment. The framework tracks `DrawdownPct` and `DrawdownDuration` within the equity curve data [backtesting/_stats.py:47-54]().

---

## Technical Jargon & Internal Classes

### `_Data`
An internal accessor class that wraps the input `pd.DataFrame`. It converts columns into optimized `_Array` (NumPy ndarray) objects for faster access during the backtest loop [backtesting/_util.py:156-168](). It simulates a DataFrame-like API (e.g., `data.Close`) but avoids the overhead of pandas Series indexing [backtesting/_util.py:220-233]().

### `_Broker`
The internal simulation engine responsible for order execution, margin management, and commission calculation. It maintains the current `position` and a list of `trades` [backtesting/backtesting.py:702-710]().

### Warm-up Period
The initial number of bars required for indicators to produce valid (non-NaN) values. The backtest execution is delayed until all declared indicators have at least one valid value [backtesting/_util.py:87-93](). This is handled by `_indicator_warmup_nbars` [backtesting/backtesting.py:120-125]().

### Vectorized vs. Step-based
*   **Vectorized:** Calculations performed on entire arrays at once (e.g., indicator generation in `Strategy.init`).
*   **Step-based:** Logic executed bar-by-bar (e.g., trade logic in `Strategy.next`).

---

## System Mapping: Natural Language to Code

The following diagrams bridge conceptual trading terms to their specific implementations in the `backtesting.py` codebase.

### Data Flow and Accessors
This diagram shows how raw pandas data is transformed into internal optimized structures for strategy consumption.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input CSV/DataFrame"]
        B["Price Series"]
        C["Technical Indicator"]
    end

    subgraph "Code Entity Space"
        A --> D["pd.DataFrame"]
        D --> E["backtesting._util._Data"]
        E --> F["backtesting._util._Array"]
        C --> G["backtesting.backtesting.Strategy.I()"]
        G --> H["backtesting._util._Indicator"]
    end

    F -- "Accessed via" --> I["self.data.Close"]
    H -- "Accessed via" --> J["self.sma"]
```
**Sources:** [backtesting/_util.py:156-168](), [backtesting/backtesting.py:77-80](), [backtesting/_util.py:96-105]()

### Order Execution and Trade Lifecycle
This diagram maps the lifecycle of a trade from strategy command to internal broker execution.

```mermaid
graph LR
    subgraph "Strategy Interface"
        K["self.buy()"]
        L["self.sell()"]
    end

    subgraph "Broker Internals"
        K --> M["_Broker.new_order()"]
        L --> M
        M --> N["backtesting.backtesting.Order"]
        N -- "On Fill" --> O["backtesting.backtesting.Trade"]
        O -- "On Close" --> P["backtesting.backtesting.Position"]
    end

    subgraph "Output Statistics"
        O --> Q["stats._trades"]
        P --> R["stats._equity_curve"]
    end
```
**Sources:** [backtesting/backtesting.py:702-710](), [backtesting/backtesting.py:1022-1030](), [backtesting/backtesting.py:1140-1150]()

---

## Statistical Abbreviations

| Abbreviation | Full Name | Description | Implementation Pointer |
| :--- | :--- | :--- | :--- |
| **PnL / PL** | Profit and Loss | The net gain or loss on a trade or position. | [backtesting/backtesting.py:1165-1170]() |
| **CAGR** | Compound Annual Growth Rate | The mean annual growth rate of an investment over a specified period of time longer than one year. | [backtesting/_stats.py:146-147]() |
| **SQN** | System Quality Number | A measure of the "tradability" of a system developed by Van Tharp. | [backtesting/_stats.py:246-248]() |
| **SL / TP** | Stop-Loss / Take-Profit | Price levels set to automatically close a trade to limit loss or lock in profit. | [backtesting/backtesting.py:1035-1045]() |
| **SAMBO** | - | A model-based optimization method used in `Backtest.optimize`. | [backtesting/backtesting.py:840-845]() |

**Sources:** [backtesting/_stats.py:100-250](), [backtesting/backtesting.py:830-850]()

## Performance Metrics Definitions

### Exposure Time
The percentage of time (in bars) that the strategy had an active market position [backtesting/_stats.py:109]().

### Sharpe Ratio
A measure for calculating risk-adjusted return. It is calculated using annualized return and annualized volatility [backtesting/_stats.py:150]().

### Sortino Ratio
A variation of the Sharpe ratio that only considers downside volatility [backtesting/_stats.py:153]().

### Calmar Ratio
The ratio of annualized return to the maximum drawdown [backtesting/_stats.py:155]().

**Sources:** [backtesting/_stats.py:37-43](), [backtesting/_stats.py:135-158]()