<!-- source: DeepWiki mcp.deepwiki.com · repo polakowo/vectorbt · page 12 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/assets/images/usage_bbands.gif](docs/docs/assets/images/usage_bbands.gif)
- [docs/docs/assets/images/usage_dmac_heatmap.gif](docs/docs/assets/images/usage_dmac_heatmap.gif)
- [docs/docs/assets/images/usage_dmac_portfolio.svg](docs/docs/assets/images/usage_dmac_portfolio.svg)
- [docs/docs/assets/images/usage_rand_scatter.svg](docs/docs/assets/images/usage_rand_scatter.svg)
- [docs/docs/terms/index.md](docs/docs/terms/index.md)
- [tests/notebooks/portfolio.ipynb](tests/notebooks/portfolio.ipynb)
- [tests/notebooks/records.ipynb](tests/notebooks/records.ipynb)
- [vectorbt/_engine.py](vectorbt/_engine.py)
- [vectorbt/base/array_wrapper.py](vectorbt/base/array_wrapper.py)
- [vectorbt/indicators/dispatch.py](vectorbt/indicators/dispatch.py)
- [vectorbt/labels/dispatch.py](vectorbt/labels/dispatch.py)
- [vectorbt/labels/enums.py](vectorbt/labels/enums.py)
- [vectorbt/portfolio/enums.py](vectorbt/portfolio/enums.py)
- [vectorbt/portfolio/logs.py](vectorbt/portfolio/logs.py)
- [vectorbt/signals/enums.py](vectorbt/signals/enums.py)
- [vectorbt/utils/config.py](vectorbt/utils/config.py)

</details>



This page defines key terms, jargon, and abbreviations used throughout the vectorbt codebase. Understanding these terms is crucial for navigating the library's architecture and functionality.

## Core Concepts

### accessor
A pandas accessor is a way to extend pandas objects (Series and DataFrame) with custom functionality. In vectorbt, accessors are typically registered under the `.vbt` namespace, allowing users to call vectorbt-specific methods directly on pandas objects. For example, `price.vbt.ohlcv` provides OHLCV-related methods.
Sources: [vectorbt/base/array_wrapper.py:85-86]()

### ArrayWrapper
The `ArrayWrapper` class is a foundational component in vectorbt. It wraps NumPy arrays and attaches pandas metadata (index, columns, frequency) to them, enabling vectorbt to perform computations efficiently using NumPy/Numba/Rust while maintaining pandas-like indexing and labeling. It also integrates with `ColumnGrouper` for handling grouped data.
Sources: [vectorbt/base/array_wrapper.py:6-10]()

```mermaid
graph TD
    A[Pandas Series/DataFrame] --> B{Extract Data & Metadata};
    B --> C[NumPy Array];
    B --> D[Index];
    B --> E[Columns];
    B --> F[Frequency];
    C -- "Wrapped by" --> G[ArrayWrapper];
    D -- "Stored in" --> G;
    E -- "Stored in" --> G;
    F -- "Stored in" --> G;
    G -- "Provides methods like" --> H[wrap(array)];
    G -- "Provides methods like" --> I[wrap_reduced(array)];
    G -- "Integrates with" --> J[ColumnGrouper];
    H --> K[Pandas Series/DataFrame];
    I --> L[Pandas Series/DataFrame];
```
**ArrayWrapper Data Flow**

### ColumnGrouper
`ColumnGrouper` is a utility class that manages column grouping logic. It allows operations to be performed on groups of columns rather than individual columns, which is essential for multi-asset backtesting where assets might be grouped by sector, currency, or other criteria. It's tightly integrated with `ArrayWrapper`.
Sources: [vectorbt/base/array_wrapper.py:110-111]()

### ColumnMapper
`ColumnMapper` is a component within `Records` that helps map record entries to their corresponding columns and groups. It provides methods like `col_arr` and `col_range` to efficiently retrieve column and group indices for each record.
Sources: [tests/notebooks/records.ipynb:162-182]()

### MappedArray
`MappedArray` is a specialized array type used within the `Records` system. It allows for efficient field extraction, masking, sorting, and statistical reductions on structured NumPy arrays that represent records (e.g., orders, trades). It can be converted to a pandas DataFrame using `to_pd()`.
Sources: No direct definition, but its usage is implied by `Records` and its methods.

### Records
The `Records` class is a base class for storing sparse event data generated during portfolio simulations, such as orders, trades, and logs. It uses structured NumPy arrays for storage and provides methods for filtering, sorting, and analyzing these records. Subclasses include `Orders`, `Trades`, `EntryTrades`, `ExitTrades`, `Positions`, and `Logs`.
Sources: [vectorbt/portfolio/logs.py:6-8](), [vectorbt/records/base.py]()

```mermaid
graph TD
    A[Portfolio Simulation] --> B[Raw Event Data];
    B --> C[Structured NumPy Array];
    C -- "Wrapped by" --> D[Records];
    D -- "Uses" --> E[ColumnMapper];
    D -- "Provides access to" --> F[MappedArray];
    D -- "Subclasses" --> G[Orders];
    D -- "Subclasses" --> H[Trades];
    D -- "Subclasses" --> I[Logs];
    F -- "Operations" --> J[Field Extraction];
    F -- "Operations" --> K[Filtering];
    F -- "Operations" --> L[Statistical Reductions];
```
**Records System Overview**

### nb module
The `nb` module (e.g., `vectorbt/portfolio/nb.py`, `vectorbt/indicators/nb.py`) contains Numba-compiled functions. These functions are optimized for performance and are used for core computational logic across various parts of the library, such as portfolio simulation, indicator calculations, and signal generation.
Sources: [vectorbt/labels/dispatch.py:43-45](), [vectorbt/indicators/dispatch.py:32-34]()

### dispatch module
The `dispatch` module (e.g., `vectorbt/portfolio/dispatch.py`, `vectorbt/indicators/dispatch.py`) acts as an engine-neutral layer. It routes function calls to either the Numba-compiled functions (`nb` module) or the Rust-compiled functions (from `vectorbt_rust`) based on the configured `engine` setting.
Sources: [vectorbt/labels/dispatch.py:4-5](), [vectorbt/indicators/dispatch.py:4-5]()

### engine ('auto'/'numba'/'rust')
The `engine` setting controls which computational backend vectorbt uses.
- `'auto'`: Automatically selects the best available engine (prefers Rust if `vectorbt-rust` is installed and compatible, otherwise falls back to Numba).
- `'numba'`: Forces the use of Numba-compiled functions.
- `'rust'`: Forces the use of Rust-compiled functions. This requires the `vectorbt-rust` package to be installed.
Sources: [vectorbt/_engine.py:30-31](), [vectorbt/labels/dispatch.py:27-37](), [vectorbt/indicators/dispatch.py:25-31]()

### RustSupport
A dataclass that encapsulates the result of checking whether a particular function call is compatible with the Rust engine. It indicates if Rust is `supported`, provides a `reason` if not, and lists any `conversions` required for arrays before dispatching to Rust.
Sources: [vectorbt/_engine.py:29-49]()

### flexible indexing
Flexible indexing refers to vectorbt's ability to handle various input shapes and automatically broadcast them to match the expected dimensions for computations. This is managed by `ArrayWrapper` and related utility functions, allowing users to pass scalars, 1D arrays, or 2D arrays where appropriate.
Sources: No direct definition, but implied by `ArrayWrapper`'s role in reshaping and handling different dimensions.

### broadcasting
Broadcasting in vectorbt extends NumPy's broadcasting rules to pandas objects. It allows operations between arrays of different shapes by automatically expanding the smaller array along singleton dimensions to match the larger array's shape. This is crucial for applying parameters or signals across multiple assets or timeframes.
Sources: No direct definition, but implied by `ArrayWrapper`'s role in reshaping and handling different dimensions.

### call_seq
`call_seq` (call sequence) determines the order in which orders are processed within a single time step when multiple orders occur simultaneously across different columns or groups. Options include `Default` (left to right), `Reversed` (right to left), `Random`, and `Auto` (dynamically based on order value). This is particularly relevant in portfolio simulations with `cash_sharing`.
Sources: [vectorbt/portfolio/enums.py:90-113](), [tests/notebooks/portfolio.ipynb:157-160]()

### segment
In the context of portfolio simulation, a `segment` refers to a contiguous block of time steps where a position is held. The simulation engine processes data in segments, and state variables are updated per segment.
Sources: No direct definition, but implied by `SegmentContext` in [vectorbt/portfolio/enums.py:38]().

### group_lens
`group_lens` is an array that specifies the number of columns belonging to each group when column grouping is enabled. It's used by `ColumnGrouper` to manage grouped data.
Sources: No direct definition, but implied by `ColumnGrouper`'s functionality.

### cash sharing
`cash_sharing` is a feature in portfolio simulation where multiple columns (assets) within a group share a single cash balance. This allows for more realistic multi-asset strategies where capital can be reallocated between instruments.
Sources: [tests/notebooks/portfolio.ipynb:137-141]()

## Enums and Types

### SizeType
An enumeration (`SizeType`) defining how an order size is interpreted:
- `Amount`: Absolute amount.
- `Percent`: Percentage of current portfolio value.
- `TargetAmount`: Target absolute amount for the position.
- `TargetPercent`: Target percentage of portfolio value for the position.
Sources: [vectorbt/portfolio/enums.py:19-25]() (not shown in full, but implied by `req_size_type` in `logs_field_config`)

### Direction
An enumeration (`Direction`) defining the direction of a trade or position:
- `Long`: Buy to open, sell to close.
- `Short`: Sell to open, buy to close.
- `Both`: Can take both long and short positions.
Sources: [vectorbt/portfolio/enums.py:26-30]() (not shown in full, but implied by `req_direction` in `logs_field_config`)

### AccumulationMode
An enumeration (`AccumulationMode`) that controls how positions are accumulated or reduced:
- `Disabled`: No accumulation.
- `Both`: Allow both adding to and removing from the position.
- `AddOnly`: Only allow adding to the position.
- `RemoveOnly`: Only allow removing from the position.
Sources: [vectorbt/portfolio/enums.py:116-148]()

### ConflictMode
An enumeration (`ConflictMode`) that defines how to handle simultaneous entry and exit signals:
- `Ignore`: Ignore both signals.
- `Entry`: Execute the entry signal.
- `Exit`: Execute the exit signal.
- `Adjacent`: Execute the adjacent signal (if in position).
- `Opposite`: Execute the opposite signal (if in position).
Sources: [vectorbt/portfolio/enums.py:151-182]()

### StopType
An enumeration (`StopType`) defining different types of stop orders:
- `StopLoss`: A fixed stop-loss.
- `TrailStop`: A trailing stop.
- `TakeProfit`: A take-profit order.
Sources: [vectorbt/signals/enums.py:19-35]()

## Analysis and Metrics

### partition
The `partition` method (e.g., on `Records` objects) divides records into groups based on a specified field or condition, allowing for segmented analysis.
Sources: No direct definition, but implied by `Records` functionality.

### pos_rank
`pos_rank` (position rank) is a method used in signal generation to rank signals based on their position within a group or across all columns. This can be useful for selecting the top N signals.
Sources: No direct definition, but implied by signal generation context.

### in-outputs
Refers to the input and output parameters of indicator and signal functions. `IndicatorFactory` and `SignalFactory` define `input_names` and `output_names` to manage these.
Sources: No direct definition, but implied by `IndicatorFactory`'s construction parameters.

### param product
`param product` (parameter product) refers to the Cartesian product of parameters. When running backtests or indicators with multiple parameters, vectorbt can generate all possible combinations of these parameters, creating a grid of results. This is often used for hyperparameter optimization.
Sources: No direct definition, but implied by `IndicatorFactory`'s parameter grid broadcasting.

### run_unique
`run_unique` is a method (e.g., on `IndicatorFactory`) that optimizes parameter grid computations by identifying and running only the unique combinations of parameters, thus avoiding redundant calculations.
Sources: No direct definition, but implied by `IndicatorFactory`'s `run_unique` functionality.

### StatsBuilderMixin
A mixin class that provides a standardized way to define and compute statistics for various vectorbt objects. Classes inheriting from `StatsBuilderMixin` expose a `stats()` method and a `stats_defaults` property.
Sources: [vectorbt/portfolio/logs.py:186-197]()

### PlotsBuilderMixin
A mixin class that provides a standardized way to define and generate plots for various vectorbt objects. Classes inheriting from `PlotsBuilderMixin` expose a `plots()` method and a `subplots` property.
Sources: [vectorbt/portfolio/logs.py:81-82]()

### drawdown
A `drawdown` is a peak-to-trough decline in an investment, account, or fund during a specific period. Vectorbt provides tools to calculate and analyze drawdowns from portfolio returns.
Sources: No direct definition, but implied by `Drawdowns` record class.

### expectancy
`expectancy` is a metric used in trading to quantify the average profit or loss expected per trade. It's calculated as `(winning_trades_percentage * average_win) - (losing_trades_percentage * average_loss)`.
Sources: No direct definition, but implied by `Trades` record class.

### SQN
`SQN` (System Quality Number) is a performance metric developed by Van K. Tharp. It measures the quality of a trading system by comparing the average profit per trade to the standard deviation of trade profits. A higher SQN indicates a more robust system.
Sources: No direct definition, but implied by `Trades` record class.