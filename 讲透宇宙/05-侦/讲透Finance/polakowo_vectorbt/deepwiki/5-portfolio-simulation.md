<!-- source: DeepWiki mcp.deepwiki.com · repo polakowo/vectorbt · page 5 Portfolio Simulation · fetched 2026-11-12 -->

# Portfolio Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/portfolio/__init__.py](vectorbt/portfolio/__init__.py)
- [vectorbt/portfolio/base.py](vectorbt/portfolio/base.py)
- [vectorbt/records/__init__.py](vectorbt/records/__init__.py)

</details>



This page describes the portfolio backtesting engine in vectorbt: its simulation workflow, three simulation modes, and how the resulting `Portfolio` object is structured for analysis. For details on specific simulation modes and parameters, see [Portfolio Class and Simulation Modes](#5.1). For the low-level Numba order execution pipeline, see [Order Execution Engine](#5.2). For the records model that stores simulation outputs, see [Records and Analysis](#6).

---

## Purpose

The `Portfolio` class in [vectorbt/portfolio/base.py]() is the primary interface for modeling a strategy's performance. It takes price data and order instructions, runs a Numba-compiled simulation, and produces a rich set of risk/performance metrics derived from the resulting order, trade, and position records.

Sources: [vectorbt/portfolio/base.py:4-15]()

---

## Simulation Workflow

Every simulation passes through four phases:

**Simulation Phase Flow**

```mermaid
flowchart TD
    A["Preparation\n(Portfolio class method)"] --> B["Simulation\n(Numba-compiled function)"]
    B --> C["Construction\n(Portfolio object created)"]
    C --> D["Analysis\n(metrics, stats, plots)"]

    A --> |"broadcast arrays\nresolve defaults\nvalidate inputs"| A
    B --> |"traverse rows × columns\ngenerate orders\nupdate state\nappend records"| B
    C --> |"wrap order_records\nin Portfolio"| C
    D --> |"orders, trades,\npositions, drawdowns,\nreturns"| D
```

Sources: [vectorbt/portfolio/base.py:36-62]()

| Phase | Location | Description |
|---|---|---|
| Preparation | `Portfolio.from_orders`, `from_signals`, `from_order_func` | Broadcast arrays, resolve defaults from `vbt.settings.portfolio`, validate inputs |
| Simulation | `portfolio/nb.py` Numba functions | Row-by-row, column-by-column traversal; generate and fill orders; update state |
| Construction | `Portfolio.from_orders` etc. | Receive order records; instantiate `Portfolio` |
| Analysis | `Portfolio` instance methods | Compute equity curve, trades, drawdowns, returns, stats |

Sources: [vectorbt/portfolio/base.py:36-62]()

---

## Three Simulation Modes

vectorbt provides three class methods on `Portfolio` for running simulations. They differ in flexibility and performance:

**Simulation Mode Comparison**

```mermaid
graph TD
    subgraph "vectorbt.portfolio.base"
        FS["Portfolio.from_signals()"]
        FO["Portfolio.from_orders()"]
        FOF["Portfolio.from_order_func()"]
    end

    subgraph "vectorbt.portfolio.nb"
        SN["signals_simulate_nb()"]
        ON["simulate_nb() / flex_simulate_nb()"]
    end

    FS -->|"adds signal abstraction\nstop loss / take profit\naccumulation logic"| FO
    FO -->|"array broadcasting\nfills Order tuples\nper element"| ON
    FOF -->|"flexible=False → simulate_nb\nflexible=True → flex_simulate_nb"| ON
    ON -->|"calls execute_order_nb()\nprocess_order_nb()"| ON
```

Sources: [vectorbt/portfolio/base.py:64-195](), [vectorbt/portfolio/nb.py:367-535]()

### `Portfolio.from_orders`

The fastest mode. Accepts order parameters (`size`, `price`, `fees`, `slippage`, `direction`, etc.) as arrays and broadcasts them against each other. Each element of the broadcasted array becomes one `Order` named tuple passed to the execution engine.

- Best for: predefined trade schedules with no conditional logic.
- Key feature: flexible indexing with `flex_select_auto_nb` avoids materializing large broadcast arrays in memory.

Sources: [vectorbt/portfolio/base.py:67-108]()

### `Portfolio.from_signals`

Adds a signal abstraction layer on top of `from_orders`. Accepts boolean `entries` and `exits` arrays and converts them into orders with configurable rules:

- Prevents re-entry while in a position (unless `accumulate=True`)
- Supports stop-loss (`sl_stop`), trailing stop (`tsl_stop`), and take-profit (`tp_stop`) orders
- Handles signal conflicts via `ConflictMode`, `DirectionConflictMode`, `OppositeEntryMode`

Sources: [vectorbt/portfolio/base.py:109-144]()

### `Portfolio.from_order_func`

The most flexible mode. Accepts a user-defined Numba-compiled callback (`order_func_nb`) that is called once per element (or once per bar in flex mode). Additional lifecycle callbacks are available:

| Callback | When called |
|---|---|
| `pre_sim_func_nb` | Once before the simulation begins |
| `pre_group_func_nb` | Before each group of columns |
| `pre_segment_func_nb` | Before processing each row within a group |
| `order_func_nb` | For each column in each row (returns an `Order`) |
| `post_order_func_nb` | After each order is processed |
| `post_segment_func_nb` | After processing each row within a group |
| `post_group_func_nb` | After each group of columns |
| `post_sim_func_nb` | Once after the simulation completes |

When `flexible=True`, `flex_simulate_nb` is used instead, allowing multiple orders per bar per column.

Sources: [vectorbt/portfolio/base.py:146-195](), [vectorbt/portfolio/enums.py:614-641]()

---

## Key Data Structures

**Core Named Tuples and Enums**

```mermaid
classDiagram
    class Order {
        +float size
        +float price
        +int size_type
        +int direction
        +float fees
        +float fixed_fees
        +float slippage
        +float min_size
        +float max_size
        +float size_granularity
        +float reject_prob
        +bool lock_cash
        +bool allow_partial
        +bool raise_reject
        +bool log
    }

    class OrderResult {
        +float size
        +float price
        +float fees
        +int side
        +int status
        +int status_info
    }

    class ProcessOrderState {
        +float cash
        +float position
        +float debt
        +float free_cash
        +float val_price
        +float value
        +int oidx
        +int lidx
    }

    class ExecuteOrderState {
        +float cash
        +float position
        +float debt
        +float free_cash
    }

    Order --> OrderResult : "execute_order_nb()"
    ProcessOrderState --> ExecuteOrderState : "after execution"
```

Sources: [vectorbt/portfolio/enums.py:578-612]()

### `SizeType` Enum

Controls how the `size` field of an `Order` is interpreted:

| Value | Meaning |
|---|---|
| `Amount` | Number of asset units |
| `Value` | Asset value in cash terms |
| `Percent` | Fraction of available resources |
| `TargetAmount` | Target total position size |
| `TargetValue` | Target total position value |
| `TargetPercent` | Target fraction of portfolio value |

Sources: [vectorbt/portfolio/enums.py:363-410]()

### `OrderStatus` and `OrderStatusInfo`

Every order attempt results in one of three statuses:

| Status | Meaning |
|---|---|
| `Filled` | Order was executed |
| `Ignored` | No effect (e.g., size is zero or NaN) |
| `Rejected` | Constraint violated (e.g., `NoCashLong`, `MinSizeNotReached`) |

When `raise_reject=True` on the `Order`, a `RejectedOrderError` is raised on rejection. The `status_info` field provides the specific reason code from `OrderStatusInfo`.

Sources: [vectorbt/portfolio/enums.py:435-523]()

---

## Broadcasting and Flexible Indexing

`Portfolio` follows vectorbt's broadcasting rules to align inputs of different shapes. Rather than materializing full 2D arrays, `flex_select_auto_nb` from `vectorbt/base/reshape_fns.py` performs in-place element selection at simulation time.

**Supported input shapes for parameters like `fees`, `slippage`, `size`:**

| Shape | Interpretation |
|---|---|
| Scalar | Same value for all elements |
| 1-D, length = `n_rows` | Per row (time step) |
| 1-D, length = `n_cols` | Per column (asset) |
| 2-D `(n_rows, n_cols)` | Per element |

This applies to `from_orders` and `from_signals`. For `from_order_func`, the user is responsible for indexing arrays manually inside the callback.

Sources: [vectorbt/portfolio/base.py:257-309]()

---

## Column Grouping and Cash Sharing

Columns can be grouped using the `group_by` parameter, which accepts column level names, position arrays, or arbitrary index objects. Groups serve two purposes:

1. **Shared capital**: when `cash_sharing=True`, all columns in a group share a single cash balance.
2. **Combined metrics**: even without cash sharing, groups allow computing aggregate performance across columns.

**Grouping Data Flow**

```mermaid
flowchart LR
    subgraph "Inputs"
        GBY["group_by\n(array or index)"]
        CS["cash_sharing\n(bool)"]
    end

    subgraph "SimulationContext (nb.py)"
        GL["group_lens\n(Array1d)"]
        IC["init_cash\n(per group or per column)"]
        CALLSEQ["call_seq\n(Array2d)"]
    end

    subgraph "Analysis"
        PF["Portfolio.total_profit()"]
        STATS["Portfolio.stats()"]
    end

    GBY --> GL
    CS --> IC
    GL --> CALLSEQ
    IC --> PF
    GL --> STATS
```

The `call_seq` array controls the order in which columns within a group are processed per row. This matters when cash is shared: using `CallSeqType.Auto` sorts columns by order value to avoid running out of cash on high-value orders placed later.

Sources: [vectorbt/portfolio/base.py:324-375](), [vectorbt/portfolio/enums.py:614-695]()

---

## Initial Cash Modes

The `init_cash` parameter accepts a numeric value or one of:

| Mode | Behavior |
|---|---|
| `InitCashMode.Auto` | Cash is `np.inf` during simulation; set to total cash spent afterward |
| `InitCashMode.AutoAlign` | Like `Auto`, but aligned across all columns so they all start with the same initial cash |

Sources: [vectorbt/portfolio/enums.py:67-84]()

---

## Logging

Pass `log=True` (or a per-element boolean array) to any simulation method to populate log records. Each processed order generates one log record, regardless of whether it was filled, ignored, or rejected.

Log records are exposed as `Portfolio.logs`, an instance of the `Logs` class defined in [vectorbt/portfolio/logs.py](). The `Logs` class extends `Records` and captures full before/after state for every order attempt:

- Pre-execution state: `cash`, `position`, `debt`, `free_cash`, `val_price`, `value`
- Order request: all fields of the `Order` named tuple
- Post-execution state: `new_cash`, `new_position`, etc.
- Result: `res_size`, `res_price`, `res_fees`, `res_side`, `res_status`, `res_status_info`

Logging can slow down simulation. It should be used selectively, e.g., for debugging or auditing specific strategies.

Sources: [vectorbt/portfolio/base.py:411-463](), [vectorbt/portfolio/logs.py:106-228]()

---

## Simulation Output Structure

After simulation, the `Portfolio` object holds:

```mermaid
flowchart TD
    PF["Portfolio instance"]

    PF --> OR["orders\n(Orders records)"]
    PF --> LR["logs\n(Logs records)"]
    PF --> TR["trades\n(Trades / EntryTrades / ExitTrades)"]
    PF --> POS["positions\n(Positions records)"]
    PF --> DRW["drawdowns\n(Drawdowns records)"]

    OR --> |"derived from order_records"| TR
    TR --> |"grouped"| POS
    PF --> RET["returns()\n(pd.Series/DataFrame)"]
    PF --> VAL["value()\n(pd.Series/DataFrame)"]
    PF --> STATS["stats()\n(pd.Series)"]
    PF --> PLOTS["plots()\n(plotly figure)"]
```

Sources: [vectorbt/portfolio/__init__.py:6-11](), [vectorbt/portfolio/base.py:1-15]()

All record objects (`Orders`, `Trades`, `Positions`, `Drawdowns`, `Logs`) are structured NumPy record arrays wrapped in a class that extends `Records` from [vectorbt/records/base.py](). See [Records and Analysis](#6) for the full details.

Sources: [vectorbt/portfolio/__init__.py:6-11](), [vectorbt/records/__init__.py:10]()

---

## Default Settings

Most parameters on the `Portfolio` class methods default to `None`, which instructs vectorbt to pull the value from `vbt.settings.portfolio`. Key defaults include:

| Setting key | Default value | Purpose |
|---|---|---|
| `size` | `np.inf` | Default order size |
| `fees` | `0.0` | Proportional fees |
| `fixed_fees` | `0.0` | Fixed fees per order |
| `slippage` | `0.0` | Proportional slippage |
| `reject_prob` | `0.0` | Probability of random rejection |
| `min_size` | `1e-8` | Minimum fill size |
| `allow_partial` | `True` | Allow partial fills |
| `init_cash` | `100.0` | Starting capital per column |
| `fillna_close` | `True` | Forward-fill close prices for valuation |
| `attach_call_seq` | `False` | Store call sequence in Portfolio |

Sources: [vectorbt/_settings.py:480-560]()

---

## Caching

`Portfolio` uses `@cached_property` and `@cached_method` decorators extensively. Because caching is pervasive, `Portfolio` instances are treated as immutable. To change any attribute, use `Portfolio.copy(attr=new_value)`.

To control caching at a fine-grained level, use `vbt.settings.caching` with `CacheCondition` entries for `whitelist` and `blacklist`. For memory-constrained scenarios, compute and store specific derived series (e.g., `pf.returns`) before discarding the `Portfolio` object.

Sources: [vectorbt/portfolio/base.py:468-574]()

---

## Save and Load

`Portfolio` extends `vectorbt.utils.config.Pickleable`, so instances can be persisted:

```python
pf.save('my_portfolio')
pf = vbt.Portfolio.load('my_portfolio')
```

Saved files do not include cached results or resolved global defaults. Parameters that were passed as `None` at construction time will remain `None` after loading.

Sources: [vectorbt/portfolio/base.py:579-614]()

---

## Stats

The `Portfolio.stats()` method is provided via the `StatsBuilderMixin` and returns a `pd.Series` of performance metrics. Key behavior:

- **Column selection**: pass `column=<name>` to get stats for a single column or group.
- **Aggregation**: with multiple columns and no selection, metrics are aggregated using `agg_func` (default: `np.mean`). Pass `agg_func=None` to return a DataFrame.
- **Grouping**: pass `group_by=True` (or a label array) to override the grouping on the fly.
- **Metric selection**: pass `metrics=[...]` or `tags=...` to filter the output.
- **Settings**: pass `settings=dict(freq='d', risk_free=0.01, ...)` to override shared parameters.
- **Frequency**: setting `freq` when constructing the portfolio avoids object copies and allows caching.

Available metrics include: Start, End, Period, Start Value, End Value, Total Return, Benchmark Return, Max Gross Exposure, Total Fees Paid, Max Drawdown, Total Trades, Win Rate, Best/Worst Trade, Sharpe Ratio, Sortino Ratio, Calmar Ratio, Omega Ratio, and others.

Sources: [vectorbt/portfolio/base.py:616-900]()

---

