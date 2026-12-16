<!-- source: DeepWiki mcp.deepwiki.com · repo polakowo/vectorbt · page 6 Records and Analysis · fetched 2026-11-12 -->

# Records and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/portfolio/__init__.py](vectorbt/portfolio/__init__.py)
- [vectorbt/records/__init__.py](vectorbt/records/__init__.py)
- [vectorbt/records/base.py](vectorbt/records/base.py)

</details>



## Purpose and Scope

The Records and Analysis system provides the infrastructure for capturing, storing, and analyzing sparse event data generated during portfolio simulation. This includes orders, trades, positions, and drawdowns. Records offer a memory-efficient alternative to matrix representations, storing only the events that occurred rather than maintaining dense arrays with mostly empty values.

This page provides an overview of the records architecture. For specific topics, see:
- **[Records Base System](#6.1)** - Core `Records` class and `MappedArray` storage mechanism
- **[MappedArray Operations](#6.2)** - Operations on `MappedArray` instances
- **[Orders, Trades, and Positions](#6.3)** - Order execution records, trade lifecycle, and position analysis
- **[Drawdowns and Returns Analysis](#6.4)** - Drawdown analysis and comprehensive returns metrics

For information about generating these records through portfolio simulation, see **[Portfolio Simulation](#5)**.

**Sources:** [vectorbt/records/__init__.py:1-15](), [vectorbt/records/base.py:1-50]()

---

## Record Type Hierarchy

The records system is built on a class hierarchy with `Records` as the base class, providing common functionality for all record types.

### Class Hierarchy Diagram

```mermaid
graph TB
    Records["Records<br/>(base class)"]
    Orders["Orders<br/>(order records)"]
    Ranges["Ranges<br/>(range-based records)"]
    Trades["Trades<br/>(base for trades)"]
    EntryTrades["EntryTrades<br/>(entry-based)"]
    ExitTrades["ExitTrades<br/>(exit-based)"]
    Positions["Positions<br/>(aggregated trades)"]
    Drawdowns["Drawdowns<br/>(equity curves)"]
    
    MappedArray["MappedArray<br/>(field accessor)"]
    
    Records --> Orders
    Records --> Ranges
    Ranges --> Trades
    Ranges --> Drawdowns
    Trades --> EntryTrades
    Trades --> ExitTrades
    Trades --> Positions
    
    Records -.->|"uses for fields"| MappedArray
    
    style Records fill:#f9f9f9
    style MappedArray fill:#f9f9f9
```

**Key Classes:**

| Class | Location | Purpose |
|-------|----------|---------|
| `Records` | [vectorbt/records/base.py:444-865]() | Base class for all record types; provides mapping, filtering, and reduction operations |
| `MappedArray` | [vectorbt/records/mapped_array.py:405-1212]() | Efficient sparse data storage and operations on record fields |
| `Orders` | [vectorbt/portfolio/orders.py:180-417]() | Represents filled orders from simulation |
| `Ranges` | [vectorbt/generic/ranges.py]() | Base class for range-based records (trades, drawdowns) |
| `Trades` | [vectorbt/portfolio/trades.py:607-1275]() | Base class for trade records |
| `EntryTrades` | [vectorbt/portfolio/trades.py:1278-1393]() | Trades created from entry orders |
| `ExitTrades` | [vectorbt/portfolio/trades.py:1396-1491]() | Trades created from exit orders |
| `Positions` | [vectorbt/portfolio/trades.py:1491]() | Aggregated sequences of trades |
| `Drawdowns` | [vectorbt/generic/drawdowns.py:251-788]() | Drawdown periods extracted from time series |

**Sources:** [vectorbt/records/base.py:444-489](), [vectorbt/portfolio/trades.py:1-50](), [vectorbt/portfolio/orders.py:1-105](), [vectorbt/generic/drawdowns.py:1-165]()

---

## Data Flow: Simulation to Analysis

Records are generated during portfolio simulation and flow through a processing pipeline to enable analysis.

### Simulation to Analysis Pipeline

```mermaid
graph LR
    subgraph "Simulation Layer"
        SimEngine["simulate_nb<br/>simulate_from_signals_nb<br/>simulate_from_orders_nb"]
        OrderExec["execute_order_nb<br/>buy_nb / sell_nb"]
    end
    
    subgraph "Record Generation"
        OrderRecs["Order Records<br/>(order_records_nb)"]
        LogRecs["Log Records<br/>(log array)"]
        StateArrays["State Arrays<br/>(cash, value, position)"]
    end
    
    subgraph "Record Construction"
        BuildTrades["build_trades_nb<br/>(from orders)"]
        BuildPos["build_positions_nb<br/>(from trades)"]
    end
    
    subgraph "Record Objects"
        OrdersObj["Orders"]
        TradesObj["Trades<br/>(Entry/Exit)"]
        PositionsObj["Positions"]
        LogsObj["Logs"]
    end
    
    subgraph "Analysis Layer"
        MappedFields["MappedArray<br/>(per-field access)"]
        Stats["stats()<br/>(metrics calculation)"]
        Plots["plots()<br/>(visualization)"]
    end
    
    SimEngine --> OrderExec
    OrderExec --> OrderRecs
    OrderExec --> LogRecs
    OrderExec --> StateArrays
    
    OrderRecs --> BuildTrades
    BuildTrades --> BuildPos
    
    OrderRecs --> OrdersObj
    LogRecs --> LogsObj
    BuildTrades --> TradesObj
    BuildPos --> PositionsObj
    
    OrdersObj --> MappedFields
    TradesObj --> MappedFields
    PositionsObj --> MappedFields
    
    MappedFields --> Stats
    MappedFields --> Plots
```

**Key Steps:**

1. **Simulation Execution** - [vectorbt/portfolio/nb.py]() contains Numba-compiled simulation functions that execute the strategy row-by-row
2. **Order Recording** - Each filled order is appended to the order records array [vectorbt/portfolio/enums.py:order_dt]()
3. **Trade Construction** - `build_trades_nb` aggregates orders into entry/exit trades [vectorbt/portfolio/nb.py]()
4. **Position Construction** - `build_positions_nb` aggregates trades into positions [vectorbt/portfolio/nb.py]()
5. **Object Wrapping** - Raw record arrays are wrapped in `Records` subclasses with metadata [vectorbt/records/base.py:444-545]()
6. **Field Access** - Individual fields are accessed via `MappedArray` for efficient operations [vectorbt/records/mapped_array.py:405-434]()

**Sources:** [vectorbt/portfolio/trades.py:1-50](), [vectorbt/records/base.py:114-175](), [vectorbt/portfolio/orders.py:1-36]()

---

## Efficient Storage: MappedArray

Records use structured NumPy arrays for storage, with each field accessible as a `MappedArray` for efficient operations without expanding to dense matrices.

### MappedArray Architecture

```mermaid
graph TB
    subgraph "Record Storage"
        RecArr["records_arr<br/>(structured array)"]
        ColArr["col_arr<br/>(column indices)"]
        IdArr["id_arr<br/>(record IDs)"]
        IdxArr["idx_arr<br/>(timestamp indices)"]
    end
    
    subgraph "MappedArray Components"
        Values["mapped_arr<br/>(field values)"]
        ColMapper["ColumnMapper<br/>(column mapping)"]
    end
    
    subgraph "Operations"
        Reduce["reduce()<br/>(per-column aggregation)"]
        Apply["apply()<br/>(per-column transformation)"]
        Filter["apply_mask()<br/>(filtering)"]
        Expand["to_pd()<br/>(expand to DataFrame)"]
    end
    
    RecArr --> Values
    ColArr --> ColMapper
    IdArr --> Values
    IdxArr --> Values
    
    Values --> Reduce
    Values --> Apply
    Values --> Filter
    Values --> Expand
    
    ColMapper --> Reduce
    ColMapper --> Apply
```

**Storage Efficiency Example:**

Consider 100 trades across 3 strategies over 1000 time periods:
- **Matrix form**: 1000 rows × 3 columns × 10 fields = 30,000 values (mostly NaN)
- **Record form**: 100 records × 10 fields = 1,000 values (only actual events)

**Key Features:**

| Feature | Method | Description |
|---------|--------|-------------|
| **Mapping** | `map_field()` | Convert a record field to `MappedArray` [vectorbt/records/base.py:732-737]() |
| **Reduction** | `reduce()` | Aggregate values per column/group [vectorbt/records/mapped_array.py:716-789]() |
| **Application** | `apply()` | Transform values per column/group [vectorbt/records/mapped_array.py:694-714]() |
| **Filtering** | `apply_mask()` | Filter records by boolean mask [vectorbt/records/mapped_array.py:594-611]() |
| **Expansion** | `to_pd()` | Expand to pandas DataFrame (expensive) [vectorbt/records/mapped_array.py:652-692]() |

**Sources:** [vectorbt/records/base.py:1-50](), [vectorbt/records/mapped_array.py:1-355]()

---

## Record Field Configuration

Each record type has a field configuration defining the schema, data types, and metadata for each field.

### Field Configuration Structure

```mermaid
graph LR
    subgraph "Field Config"
        DType["dtype<br/>(NumPy dtype)"]
        Settings["settings dict"]
    end
    
    subgraph "Per-Field Settings"
        Name["name<br/>(array field name)"]
        Title["title<br/>(display name)"]
        Mapping["mapping<br/>(enum or index)"]
        Ignore["ignore<br/>(exclude from display)"]
    end
    
    Settings --> Name
    Settings --> Title
    Settings --> Mapping
    Settings --> Ignore
    
    DType --> Settings
```

**Example: Order Field Configuration**

The `Orders` class defines its schema in `orders_field_config` [vectorbt/portfolio/orders.py:123-147]():

```python
# order_dt dtype from vectorbt/portfolio/enums.py
order_dt = np.dtype([
    ('id', np.int64),
    ('col', np.int64),
    ('idx', np.int64),
    ('size', np.float64),
    ('price', np.float64),
    ('fees', np.float64),
    ('side', np.int64)
])
```

The configuration maps these fields to user-friendly names and behaviors:

| Field | Name | Title | Mapping | Description |
|-------|------|-------|---------|-------------|
| `id` | id | Order Id | - | Unique order identifier |
| `col` | col | Column | columns | Column index |
| `idx` | idx | Timestamp | index | Timestamp index |
| `size` | size | Size | - | Order size |
| `price` | price | Price | - | Execution price |
| `fees` | fees | Fees | - | Transaction fees |
| `side` | side | Side | OrderSide enum | Buy or Sell |

**Sources:** [vectorbt/portfolio/orders.py:123-173](), [vectorbt/records/base.py:467-489]()

---

## Record Types and Their Relationships

### Orders

`Orders` captures every filled order during simulation. Each order record contains execution details.

**Key Fields:** [vectorbt/portfolio/enums.py:order_dt]()
- `id`: Unique identifier
- `idx`: Timestamp of execution
- `size`: Quantity traded
- `price`: Execution price
- `fees`: Transaction costs
- `side`: Buy (0) or Sell (1)

**Filtering:** Orders can be filtered by side using attached properties [vectorbt/portfolio/orders.py:157-165]():
- `orders.buy` - Buy orders only
- `orders.sell` - Sell orders only

**Sources:** [vectorbt/portfolio/orders.py:1-106]()

### Trades

Trades aggregate orders into meaningful entry-exit pairs or partial positions.

**Trade Types:**

1. **Entry Trades** - Created from each opening order [vectorbt/portfolio/trades.py:24-36]()
   - Large buy + multiple sells = 1 entry trade with averaged exit info
   - Multiple buys + large sell = N entry trades with fractional exit info

2. **Exit Trades** - Created from each closing order [vectorbt/portfolio/trades.py:38-43]()
   - Multiple buys + large sell = 1 exit trade with averaged entry info
   - Large buy + multiple sells = N exit trades with fractional entry info

3. **Positions** - Sequences of entry or exit trades [vectorbt/portfolio/trades.py:45-50]()
   - Aggregates all trades that occur consecutively without reversing direction

**Key Fields:** [vectorbt/portfolio/enums.py:trade_dt]()
- Entry information: `entry_idx`, `entry_price`, `entry_fees`
- Exit information: `exit_idx`, `exit_price`, `exit_fees`
- Performance: `pnl`, `return`
- Metadata: `direction` (Long/Short), `status` (Open/Closed), `parent_id`

**Construction:** [vectorbt/portfolio/trades.py:1278-1491]()

**Sources:** [vectorbt/portfolio/trades.py:1-246]()

### Drawdowns

`Drawdowns` captures peak-to-valley-to-recovery sequences in equity curves.

**Key Fields:** [vectorbt/generic/enums.py:drawdown_dt]()
- `peak_idx`, `peak_val`: Highest point before decline
- `valley_idx`, `valley_val`: Lowest point during drawdown
- `end_idx`, `end_val`: Recovery point or current value
- `status`: Recovered (0) or Active (1)

**Generation:** Built from time series using `Drawdowns.from_ts()` [vectorbt/generic/drawdowns.py:288-300]()

**Sources:** [vectorbt/generic/drawdowns.py:1-165]()

---

## Analysis Capabilities

All record types support comprehensive analysis through standardized methods.

### Analysis Method Categories

```mermaid
graph TB
    RecordObject["Record Object<br/>(Orders/Trades/Positions)"]
    
    subgraph "Inspection"
        Records["records<br/>(raw DataFrame)"]
        Readable["records_readable<br/>(human-friendly)"]
        Count["count()<br/>(records per column)"]
    end
    
    subgraph "Field Access"
        MapField["map_field()<br/>(field to MappedArray)"]
        GetField["get_field_arr()<br/>(raw field array)"]
    end
    
    subgraph "Filtering"
        ApplyMask["apply_mask()<br/>(filter by condition)"]
        Filters["Attached filters<br/>(e.g., winning, losing)"]
    end
    
    subgraph "Statistics"
        Stats["stats()<br/>(summary statistics)"]
        Metrics["Custom metrics<br/>(via _metrics config)"]
    end
    
    subgraph "Visualization"
        Plots["plots()<br/>(interactive charts)"]
        Subplots["Custom subplots<br/>(via _subplots config)"]
    end
    
    RecordObject --> Records
    RecordObject --> Readable
    RecordObject --> Count
    RecordObject --> MapField
    RecordObject --> GetField
    RecordObject --> ApplyMask
    RecordObject --> Filters
    RecordObject --> Stats
    RecordObject --> Metrics
    RecordObject --> Plots
    RecordObject --> Subplots
```

**Sources:** [vectorbt/records/base.py:783-831](), [vectorbt/portfolio/trades.py:734-906]()

### Statistical Metrics

Record classes define metrics through the `_metrics` class attribute, which configures the `stats()` method output.

**Common Metrics Across Record Types:**

| Category | Metrics | Example Classes |
|----------|---------|----------------|
| **Temporal** | Start, End, Period | All records [vectorbt/records/base.py:799-826]() |
| **Count** | Total records, filtered counts | All records [vectorbt/records/base.py:820-824]() |
| **Performance** | Win rate, profit factor, expectancy, SQN | Trades [vectorbt/portfolio/trades.py:831-898]() |
| **Drawdown** | Max/avg drawdown, duration, recovery | Drawdowns [vectorbt/generic/drawdowns.py:489-621]() |
| **Order** | Size statistics, fee statistics, buy/sell counts | Orders [vectorbt/portfolio/orders.py:236-338]() |

**Trade-Specific Metrics Example:** [vectorbt/portfolio/trades.py:750-906]()
- `win_rate`: Percentage of profitable trades [vectorbt/portfolio/trades.py:679-687]()
- `profit_factor`: Ratio of gross profit to gross loss [vectorbt/portfolio/trades.py:690-704]()
- `expectancy`: Average profitability per trade [vectorbt/portfolio/trades.py:707-721]()
- `sqn`: System Quality Number [vectorbt/portfolio/trades.py:724-732]()

**Sources:** [vectorbt/records/base.py:799-831](), [vectorbt/portfolio/trades.py:750-906]()

### Grouping Support

Records support grouping operations, allowing analysis across multiple columns as if they were a single column.

**Grouping Methods:**

1. **At construction** - Pass `group_by` to `ArrayWrapper` [vectorbt/records/base.py:200-211]()
2. **Via regrouping** - Use `.regroup(group_by)` [vectorbt/records/base.py:212-220]()
3. **In operations** - Pass `group_by` to individual methods [vectorbt/records/base.py:221-229]()

**Example:** Analyzing combined performance of multiple strategies:
```python
# Individual strategies
trades.stats(column='strategy_a')

# Combined across strategies
trades.stats(group_by=['strategy_a', 'strategy_b'])
```

**Sources:** [vectorbt/records/base.py:193-242]()

---

## Integration with Portfolio

Records are automatically generated when creating a `Portfolio` instance and accessed as properties.

### Portfolio Record Properties

```mermaid
graph LR
    Portfolio["Portfolio instance"]
    
    subgraph "Record Properties"
        OrdersProp["orders"]
        LogsProp["logs"]
        EntryTradesProp["entry_trades"]
        ExitTradesProp["exit_trades"]
        TradesProp["trades"]
        PositionsProp["positions"]
    end
    
    subgraph "Construction Methods"
        FromOrders["from_orders()"]
        BuildTrades["Trades.from_orders()"]
        BuildPos["Positions.from_trades()"]
    end
    
    Portfolio --> OrdersProp
    Portfolio --> LogsProp
    Portfolio --> EntryTradesProp
    Portfolio --> ExitTradesProp
    Portfolio --> TradesProp
    Portfolio --> PositionsProp
    
    FromOrders --> OrdersProp
    OrdersProp --> BuildTrades
    BuildTrades --> EntryTradesProp
    BuildTrades --> ExitTradesProp
    BuildTrades --> TradesProp
    EntryTradesProp --> BuildPos
    ExitTradesProp --> BuildPos
    BuildPos --> PositionsProp
```

**Access Pattern:**

```python
# Create portfolio
pf = vbt.Portfolio.from_signals(close, entries, exits)

# Access records
orders = pf.orders          # Orders instance
trades = pf.trades          # Trades instance (entry-based by default)
entry_trades = pf.entry_trades  # EntryTrades instance
exit_trades = pf.exit_trades   # ExitTrades instance
positions = pf.positions     # Positions instance
logs = pf.logs              # Logs instance
```

**Sources:** [vectorbt/portfolio/base.py](), [vectorbt/portfolio/trades.py:35-50](), [vectorbt/portfolio/__init__.py:6-11]()

---

## Performance Considerations

### Memory Efficiency

Records are optimized for sparse data:

**Comparison for 1000 time periods, 10 strategies, 100 total trades:**

| Representation | Memory Usage | Access Pattern |
|----------------|--------------|----------------|
| Dense matrix | ~80 KB (10,000 elements) | Direct indexing |
| Records | ~8 KB (1,000 elements) | Via column mapping |
| **Savings** | **90%** | Minimal overhead |

### Operation Efficiency

Records avoid pandas overhead for many operations:

1. **Column-wise aggregation** - Uses Numba-compiled functions [vectorbt/records/nb.py]()
2. **Filtering** - Boolean mask on 1D array, not 2D DataFrame [vectorbt/records/base.py:699-705]()
3. **Field access** - Direct NumPy array access [vectorbt/records/base.py:645-647]()
4. **Grouping** - Column mapping without data duplication [vectorbt/records/col_mapper.py]()

**Trade-off:** Expansion to pandas (`to_pd()`) is expensive and should be used only when necessary [vectorbt/records/mapped_array.py:652-692]()

**Sources:** [vectorbt/records/base.py:1-50](), [vectorbt/records/mapped_array.py:1-100]()

---

## Summary

The Records and Analysis system provides:

1.  **Efficient Storage** - Sparse record arrays via `MappedArray` use 10-100x less memory than dense matrices
2.  **Type Hierarchy** - `Records` base class with specialized subclasses for orders, trades, positions, and drawdowns
3.  **Rich Analysis** - Built-in metrics, statistics, filtering, and visualization for all record types
4.  **Seamless Integration** - Automatic generation from portfolio simulation with property-based access
5.  **Flexible Grouping** - Multi-column analysis as single entities for portfolio-level metrics

**Next Steps:**
- **[Records Base System](#6.1)** - Deep dive into `Records` and `MappedArray` implementation
- **[MappedArray Operations](#6.2)** - Working with `MappedArray` for field extraction, masking, and reductions
- **[Orders, Trades, and Positions](#6.3)** - Detailed documentation of `Orders`, `Trades`, `EntryTrades`, `ExitTrades`, and `Positions`
- **[Drawdowns and Returns Analysis](#6.4)** - Comprehensive analysis of drawdowns and portfolio returns

**Sources:** [vectorbt/records/__init__.py:1-15](), [vectorbt/records/base.py:1-390](), [vectorbt/portfolio/trades.py:1-481]()

---

