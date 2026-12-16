<!-- source: DeepWiki mcp.deepwiki.com · repo kernc/backtesting.py · page 8 API Reference Quick Links · fetched 2026-11-12 -->

# API Reference Quick Links

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/_plotting.py](backtesting/_plotting.py)
- [backtesting/_stats.py](backtesting/_stats.py)
- [backtesting/_util.py](backtesting/_util.py)
- [backtesting/backtesting.py](backtesting/backtesting.py)
- [backtesting/lib.py](backtesting/lib.py)

</details>



This page provides organized quick reference links to all public classes, methods, and functions in backtesting.py. Each entry includes the file location and line numbers for direct code lookup.

For detailed explanations of core concepts, see [Core Components](#2). For strategy development guidance, see [Strategy Development](#3). For examples and tutorials, see [Quick Start Guide](#1.2).

---

## Core API Overview

The following diagram maps user-facing API concepts to their concrete implementations in the codebase:

```mermaid
graph TB
    subgraph "User Entry Points"
        UserBacktest["Backtest class<br/>(main orchestrator)"]
        UserStrategy["Strategy class<br/>(user subclasses)"]
    end
    
    subgraph "Backtest Methods [backtesting.py:1096-1564]"
        BT_init["__init__()<br/>line 1180"]
        BT_run["run()<br/>line 1256"]
        BT_optimize["optimize()<br/>line 1371"]
        BT_plot["plot()<br/>line 1562"]
    end
    
    subgraph "Strategy Methods [backtesting.py:40-323]"
        S_init["init()<br/>line 182"]
        S_next["next()<br/>line 197"]
        S_I["I()<br/>line 77"]
        S_buy["buy()<br/>line 216"]
        S_sell["sell()<br/>line 239"]
    end
    
    subgraph "Strategy Properties [backtesting.py:270-323]"
        S_data["data<br/>line 276"]
        S_equity["equity<br/>line 271"]
        S_position["position<br/>line 305"]
        S_orders["orders<br/>line 310"]
        S_trades["trades<br/>line 315"]
        S_closed_trades["closed_trades<br/>line 320"]
    end
    
    UserBacktest --> BT_init
    UserBacktest --> BT_run
    UserBacktest --> BT_optimize
    UserBacktest --> BT_plot
    
    UserStrategy --> S_init
    UserStrategy --> S_next
    UserStrategy --> S_I
    UserStrategy --> S_buy
    UserStrategy --> S_sell
    
    UserStrategy --> S_data
    UserStrategy --> S_equity
    UserStrategy --> S_position
    UserStrategy --> S_orders
    UserStrategy --> S_trades
    UserStrategy --> S_closed_trades
```

**Sources:** [backtesting/backtesting.py:40-1564]()

---

## Core Classes Reference

### Backtest Class

Primary class for running backtests. Initialize with data and strategy, then call `run()` or `optimize()`.

| Method/Property | Line Numbers | Purpose |
|----------------|--------------|---------|
| `__init__(data, strategy, ...)` | [backtesting/backtesting.py:1180-1254]() | Initialize backtest with OHLC data and Strategy class |
| `run(**kwargs)` | [backtesting/backtesting.py:1256-1369]() | Run backtest with strategy parameters, returns statistics Series |
| `optimize(*, maximize, method, ...)` | [backtesting/backtesting.py:1371-1564]() | Optimize strategy parameters using grid search or SAMBO |
| `plot(**kwargs)` | [backtesting/backtesting.py:1562-1564]() | Plot backtest results with Bokeh |

**Key Parameters:**
- `cash`: Initial capital (default: 10,000)
- `commission`: Commission rate or callable (default: 0.0)
- `margin`: Margin requirement ratio (default: 1.0)
- `trade_on_close`: Fill market orders on current bar close (default: False)
- `hedging`: Allow simultaneous long/short positions (default: False)
- `exclusive_orders`: Each new order closes previous position (default: False)

**Sources:** [backtesting/backtesting.py:1096-1564]()

---

### Strategy Class

Abstract base class for trading strategies. Users subclass and implement `init()` and `next()`.

```mermaid
graph LR
    subgraph "Strategy Lifecycle"
        A["__init__<br/>(internal)"]
        B["init()<br/>User implements<br/>line 182"]
        C["next()<br/>User implements<br/>line 197"]
    end
    
    subgraph "Available in init()"
        D["self.I()<br/>Declare indicators<br/>line 77"]
        E["self.data<br/>Full OHLC arrays<br/>line 276"]
    end
    
    subgraph "Available in next()"
        F["self.buy()<br/>line 216"]
        G["self.sell()<br/>line 239"]
        H["self.data<br/>Up to current bar<br/>line 276"]
        I["self.position<br/>line 305"]
        J["self.orders<br/>line 310"]
        K["self.trades<br/>line 315"]
    end
    
    A --> B
    B --> C
    B -.->|"called once"| D
    B -.->|"called once"| E
    C -.->|"called every bar"| F
    C -.->|"called every bar"| G
    C -.->|"called every bar"| H
    C -.->|"called every bar"| I
    C -.->|"called every bar"| J
    C -.->|"called every bar"| K
```

| Method/Property | Line Numbers | Purpose |
|----------------|--------------|---------|
| `init()` | [backtesting/backtesting.py:182-194]() | Initialize strategy, declare indicators (called once) |
| `next()` | [backtesting/backtesting.py:197-210]() | Trading logic for each bar (called every iteration) |
| `I(func, *args, **kwargs)` | [backtesting/backtesting.py:77-179]() | Declare and register indicator |
| `buy(*, size, limit, stop, sl, tp, tag)` | [backtesting/backtesting.py:216-237]() | Place long order |
| `sell(*, size, limit, stop, sl, tp, tag)` | [backtesting/backtesting.py:239-268]() | Place short order |
| `data` property | [backtesting/backtesting.py:276-302]() | Access OHLC data and custom columns |
| `equity` property | [backtesting/backtesting.py:271-273]() | Current account equity (cash + assets) |
| `position` property | [backtesting/backtesting.py:305-307]() | Current position (Position instance) |
| `orders` property | [backtesting/backtesting.py:310-312]() | List of pending orders |
| `trades` property | [backtesting/backtesting.py:315-317]() | List of active trades |
| `closed_trades` property | [backtesting/backtesting.py:320-322]() | List of settled trades |

**Sources:** [backtesting/backtesting.py:40-323]()

---

### Order Class

Represents a placed order (created via `Strategy.buy()` or `Strategy.sell()`).

| Method/Property | Line Numbers | Purpose |
|----------------|--------------|---------|
| `cancel()` | [backtesting/backtesting.py:453-463]() | Cancel this order |
| `size` property | [backtesting/backtesting.py:468-476]() | Order size (negative for short) |
| `limit` property | [backtesting/backtesting.py:479-487]() | Limit price (None for market orders) |
| `stop` property | [backtesting/backtesting.py:490-497]() | Stop price for stop orders |
| `sl` property | [backtesting/backtesting.py:500-506]() | Stop-loss price for resulting trade |
| `tp` property | [backtesting/backtesting.py:509-515]() | Take-profit price for resulting trade |
| `tag` property | [backtesting/backtesting.py:522-527]() | User-defined tag for tracking |
| `is_long` property | [backtesting/backtesting.py:534-536]() | True if order is long |
| `is_short` property | [backtesting/backtesting.py:539-541]() | True if order is short |
| `is_contingent` property | [backtesting/backtesting.py:544-557]() | True if this is SL/TP bracket order |

**Sources:** [backtesting/backtesting.py:403-558]()

---

### Trade Class

Represents an executed position (created when Order is filled).

| Method/Property | Line Numbers | Purpose |
|----------------|--------------|---------|
| `close(portion=1.)` | [backtesting/backtesting.py:590-596]() | Close portion of this trade |
| `size` property | [backtesting/backtesting.py:601-603]() | Trade size (negative for short) |
| `entry_price` property | [backtesting/backtesting.py:606-608]() | Entry price |
| `exit_price` property | [backtesting/backtesting.py:611-613]() | Exit price (None if still active) |
| `entry_bar` property | [backtesting/backtesting.py:616-618]() | Bar index when entered |
| `exit_bar` property | [backtesting/backtesting.py:621-626]() | Bar index when exited (None if active) |
| `entry_time` property | [backtesting/backtesting.py:652-654]() | Datetime when entered |
| `exit_time` property | [backtesting/backtesting.py:657-661]() | Datetime when exited (None if active) |
| `tag` property | [backtesting/backtesting.py:629-639]() | User-defined tag inherited from Order |
| `is_long` property | [backtesting/backtesting.py:664-666]() | True if trade is long |
| `is_short` property | [backtesting/backtesting.py:669-671]() | True if trade is short |
| `pl` property | [backtesting/backtesting.py:674-680]() | Profit/loss in cash units |
| `pl_pct` property | [backtesting/backtesting.py:683-690]() | Profit/loss in percent |
| `value` property | [backtesting/backtesting.py:693-696]() | Trade value (size × price) |
| `sl` property (get/set) | [backtesting/backtesting.py:701-713]() | Stop-loss price (writable) |
| `tp` property (get/set) | [backtesting/backtesting.py:716-728]() | Take-profit price (writable) |

**Sources:** [backtesting/backtesting.py:560-741]()

---

### Position Class

Aggregates all active trades into a single position view.

| Method/Property | Line Numbers | Purpose |
|----------------|--------------|---------|
| `close(portion=1.)` | [backtesting/backtesting.py:388-393]() | Close portion of all active trades |
| `size` property | [backtesting/backtesting.py:363-365]() | Net position size (negative if short) |
| `pl` property | [backtesting/backtesting.py:368-370]() | Total unrealized P&L |
| `pl_pct` property | [backtesting/backtesting.py:373-376]() | Total unrealized P&L in percent |
| `is_long` property | [backtesting/backtesting.py:379-381]() | True if net position is long |
| `is_short` property | [backtesting/backtesting.py:384-386]() | True if net position is short |

**Sources:** [backtesting/backtesting.py:346-397]()

---

## Data Access API

The following diagram shows how data flows from DataFrames to Strategy code:

```mermaid
graph TB
    subgraph "Input Data"
        DF["pd.DataFrame<br/>OHLC + custom cols"]
    end
    
    subgraph "Internal Wrapper [_util.py]"
        DataObj["_Data class<br/>line 156-241"]
        ArrayObj["_Array class<br/>line 96-150"]
    end
    
    subgraph "Strategy Access [backtesting.py:276-302]"
        DataProp["self.data"]
        OHLC["data.Open<br/>data.High<br/>data.Low<br/>data.Close<br/>data.Volume"]
        CustomCols["data.CustomColumn<br/>(any additional columns)"]
        Index["data.index<br/>(datetime/range index)"]
        PipProp["data.pip<br/>(smallest price unit)"]
        SeriesAccessor["array.s<br/>(pandas Series view)"]
        DFAccessor["data.df<br/>(pandas DataFrame view)"]
    end
    
    DF --> DataObj
    DataObj --> DataProp
    DataProp --> OHLC
    DataProp --> CustomCols
    DataProp --> Index
    DataProp --> PipProp
    OHLC --> SeriesAccessor
    DataProp --> DFAccessor
```

| Access Pattern | Description | Example |
|----------------|-------------|---------|
| `self.data.Close` | NumPy array of Close prices | `self.data.Close[-1]` (last close) |
| `self.data.Close.s` | Pandas Series view | `self.data.Close.s.rolling(20).mean()` |
| `self.data.df` | Full DataFrame view | `self.data.df.resample('1H').agg(...)` |
| `self.data.index` | DateTime/Range index | `self.data.index[-1]` (last timestamp) |
| `self.data.pip` | Smallest price unit | `sl = price - 10 * self.data.pip` |
| `self.data.CustomCol` | Access custom columns | `self.data.Sentiment[-5:]` |

**In `init()`:** All arrays have full length for vectorized indicator computation.  
**In `next()`:** Arrays are limited to current bar index, simulating gradual revelation.

**Sources:** [backtesting/backtesting.py:276-302](), [backtesting/_util.py:96-241]()

---

## Indicator Declaration API

| Method | Line Numbers | Purpose |
|--------|--------------|---------|
| `Strategy.I(func, *args, **kwargs)` | [backtesting/backtesting.py:77-179]() | Declare indicator with automatic revelation |

**Key Parameters:**
- `func`: Callable that returns indicator array(s)
- `name`: Override label in plot legend
- `plot`: Plot indicator (default: True)
- `overlay`: Plot on price chart vs separate panel (default: auto-detect)
- `color`: Line color (hex or X11 name)
- `scatter`: Use scatter markers instead of lines (default: False)

**Sources:** [backtesting/backtesting.py:77-179]()

---

## Optimization API

| Method Parameter | Type | Purpose |
|-----------------|------|---------|
| `maximize` | str or callable | Metric to maximize (default: 'SQN') |
| `method` | str | 'grid' or 'sambo' (default: 'grid') |
| `max_tries` | int or float | Max evaluations (int) or fraction of grid (0-1) |
| `constraint` | callable | Function that accepts params dict, returns bool |
| `return_heatmap` | bool | Return MultiIndex Series of all results (default: False) |
| `return_optimization` | bool | Return raw OptimizeResult (sambo only, default: False) |
| `random_state` | int | Random seed for reproducibility |
| `**kwargs` | - | Strategy parameters as sequences of values |

**Sources:** [backtesting/backtesting.py:1371-1564]()

---

## Utility Functions (lib.py)

### Signal Detection

| Function | Line Numbers | Purpose |
|----------|--------------|---------|
| `crossover(s1, s2)` | [backtesting/lib.py:96-115]() | True if s1 crossed above s2 |
| `cross(s1, s2)` | [backtesting/lib.py:84-93]() | True if s1 and s2 crossed (any direction) |
| `barssince(condition, default=np.inf)` | [backtesting/lib.py:73-81]() | Bars since condition was last True |
| `quantile(series, quantile=None)` | [backtesting/lib.py:150-171]() | Quantile rank or value of series |

**Sources:** [backtesting/lib.py:73-171]()

### Multi-Timeframe Analysis

| Function | Line Numbers | Purpose |
|----------|--------------|---------|
| `resample_apply(rule, func, series, *args, **kwargs)` | [backtesting/lib.py:207-335]() | Apply indicator on resampled timeframe |

**Sources:** [backtesting/lib.py:207-335]()

### Data Aggregation Constants

| Constant | Line Numbers | Purpose |
|----------|--------------|---------|
| `OHLCV_AGG` | [backtesting/lib.py:34-45]() | Dictionary for resampling OHLCV data |
| `TRADES_AGG` | [backtesting/lib.py:47-64]() | Dictionary for aggregating trades |

**Sources:** [backtesting/lib.py:34-64]()

### Statistics Computation

| Function | Line Numbers | Purpose |
|----------|--------------|---------|
| `compute_stats(*, stats, data, trades=None, risk_free_rate=0.)` | [backtesting/lib.py:174-204]() | Recompute metrics for trade subset |

**Sources:** [backtesting/lib.py:174-204]()

---

## Extension Classes (lib.py)

### SignalStrategy

Base class for vectorized signal-based strategies.

| Method | Line Numbers | Purpose |
|--------|--------------|---------|
| `set_signal(entry_size, exit_portion=None, *, plot=True)` | [backtesting/lib.py:400-425]() | Set entry/exit signal arrays |

**Sources:** [backtesting/lib.py:375-444]()

### TrailingStrategy

Base class with automatic trailing stop-loss functionality.

| Method | Line Numbers | Purpose |
|--------|--------------|---------|
| `set_atr_periods(periods=100)` | [backtesting/lib.py:466-474]() | Set ATR lookback period |
| `set_trailing_sl(n_atr=6)` | [backtesting/lib.py:476-481]() | Set trailing SL as multiple of ATR |
| `set_trailing_pct(pct=0.05)` | [backtesting/lib.py:483-494]() | Set trailing SL as percentage |

**Sources:** [backtesting/lib.py:447-507]()

### FractionalBacktest

Backtest variant supporting fractional share trading (e.g., cryptocurrencies).

**Sources:** [backtesting/lib.py:509-559]()

### MultiBacktest

Run same strategy across multiple instruments in parallel.

| Method | Line Numbers | Purpose |
|--------|--------------|---------|
| `__init__(df_list, strategy_cls, **kwargs)` | [backtesting/lib.py:581-584]() | Initialize with list of DataFrames |
| `run(**kwargs)` | [backtesting/lib.py:586-604]() | Run strategy on all datasets, return DataFrame |
| `optimize(**kwargs)` | [backtesting/lib.py:618-635]() | Optimize across all datasets, return heatmap DataFrame |

**Sources:** [backtesting/lib.py:568-635]()

---

## Visualization API

### Main Plot Function

| Function | Line Numbers | Purpose |
|----------|--------------|---------|
| `plot(*, results, df, indicators, ...)` | [backtesting/_plotting.py:190-718]() | Generate interactive Bokeh plots |

**Sources:** [backtesting/_plotting.py:190-718]()

### Heatmap Plotting

| Function | Line Numbers | Purpose |
|----------|--------------|---------|
| `plot_heatmaps(heatmap, agg, ncols, ...)` | [backtesting/lib.py:118-147]() | Plot optimization heatmaps |
| `plot_heatmaps(heatmap, agg, ncols, ...)` (internal) | [backtesting/_plotting.py:721-785]() | Internal implementation |

**Sources:** [backtesting/lib.py:118-147](), [backtesting/_plotting.py:721-785]()

### Bokeh Output Control

| Function | Line Numbers | Purpose |
|----------|--------------|---------|
| `set_bokeh_output(notebook=False)` | [backtesting/_plotting.py:63-70]() | Set output to notebook or file |

**Sources:** [backtesting/_plotting.py:63-70]()

---

## Statistics & Metrics

The `pd.Series` returned by `Backtest.run()` contains performance metrics computed in `_stats.py`.

### Special Keys in Results

| Key | Type | Description |
|-----|------|-------------|
| `_strategy` | Strategy | Strategy instance with indicators |
| `_equity_curve` | DataFrame | Equity, drawdown, duration columns |
| `_trades` | DataFrame | All closed trades with details |

**Trade DataFrame Columns:**
- `Size`: Trade size (negative for short)
- `EntryBar`, `ExitBar`: Bar indices [backtesting/_stats.py:63-64]()
- `EntryPrice`, `ExitPrice`: Execution prices [backtesting/_stats.py:65-66]()
- `PnL`: Profit/loss in currency units [backtesting/_stats.py:69]()
- `ReturnPct`: Return as percentage [backtesting/_stats.py:71]()
- `EntryTime`, `ExitTime`: Timestamps [backtesting/_stats.py:72-73]()
- `Duration`: Time in trade [backtesting/_stats.py:75]()
- `Tag`: User-defined tag (if set) [backtesting/_stats.py:76]()

**Sources:** [backtesting/_stats.py:1-170]()

---

## Internal Components Reference

### _Broker Class

Internal order execution simulator.

| Method | Line Numbers | Purpose |
|--------|--------------|---------|
| `new_order(...)` | [backtesting/backtesting.py:782-830]() | Create and queue new order |
| `next()` | [backtesting/backtesting.py:854-869]() | Process orders, update equity |

**Sources:** [backtesting/backtesting.py:743-1094]()

### _Data Class

Internal optimized data access wrapper.

**Sources:** [backtesting/_util.py:156-241]()

### _Indicator Class

Internal indicator array with metadata.

**Sources:** [backtesting/_util.py:152-153]()

---

**Sources:** [backtesting/backtesting.py:1-1564](), [backtesting/lib.py:1-647](), [backtesting/_plotting.py:1-786](), [backtesting/_stats.py:1-200](), [backtesting/_util.py:1-241]()

---

