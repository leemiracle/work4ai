<!-- source: DeepWiki mcp.deepwiki.com · repo kernc/backtesting.py · page 6 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/_util.py](backtesting/_util.py)
- [backtesting/lib.py](backtesting/lib.py)

</details>



This page documents advanced capabilities in backtesting.py that extend beyond basic strategy backtesting. These features support sophisticated scenarios including fractional share trading, parallel execution across multiple instruments, multi-timeframe analysis, specialized strategy patterns, and performance optimization through shared memory.

For basic strategy development, see [Strategy Development](#3). For performance metrics and standard visualization, see [Visualization & Statistics](#5). For optimization techniques, see [Strategy Optimization](#3.3).

---

## Overview of Extension Architecture

The `backtesting.lib` module provides a collection of composable building blocks that extend the core framework. These extensions follow the open-closed principle: they extend functionality without modifying the core engine.

**Extension Module Structure**

```mermaid
graph TB
    subgraph "Core Framework"
        Strategy["Strategy<br/>(backtesting.py)"]
        Backtest["Backtest<br/>(backtesting.py)"]
    end
    
    subgraph "lib.py Extensions"
        SignalStrategy["SignalStrategy<br/>Signal-based trading"]
        TrailingStrategy["TrailingStrategy<br/>Trailing stop-loss"]
        FractionalBacktest["FractionalBacktest<br/>Fractional shares"]
        MultiBacktest["MultiBacktest<br/>Multi-dataset parallel"]
    end
    
    subgraph "Utility Functions"
        resample_apply["resample_apply()<br/>Multi-timeframe"]
        compute_stats["compute_stats()<br/>Custom metrics"]
        plot_heatmaps["plot_heatmaps()<br/>Optimization viz"]
        crossover["crossover()<br/>Signal detection"]
        barssince["barssince()<br/>Bar counting"]
        quantile["quantile()<br/>Distribution stats"]
        random_ohlc_data["random_ohlc_data()<br/>Test data gen"]
    end
    
    subgraph "Aggregation Dictionaries"
        OHLCV_AGG["OHLCV_AGG<br/>OHLC resampling"]
        TRADES_AGG["TRADES_AGG<br/>Trade resampling"]
        _EQUITY_AGG["_EQUITY_AGG<br/>Equity resampling"]
    end
    
    Strategy --> SignalStrategy
    Strategy --> TrailingStrategy
    Backtest --> FractionalBacktest
    Backtest --> MultiBacktest
    
    resample_apply -.->|"used in"| Strategy
    crossover -.->|"used in"| Strategy
    barssince -.->|"used in"| Strategy
    quantile -.->|"used in"| Strategy
    
    OHLCV_AGG -.->|"used by"| resample_apply
    TRADES_AGG -.->|"used by"| compute_stats
```

**Sources:** [backtesting/lib.py:1-32](), [backtesting/lib.py:375-507](), [backtesting/lib.py:509-560](), [backtesting/lib.py:568-636]()

---

## Specialized Strategy Classes

The `lib` module provides two composable strategy base classes that implement common trading patterns. These can be extended directly or used as reference implementations.

### SignalStrategy

`SignalStrategy` enables vectorized backtesting by operating on pre-computed entry/exit signals. This pattern simplifies strategy implementation by separating signal generation from execution logic.

**SignalStrategy Architecture**

```mermaid
graph LR
    subgraph "Strategy Development"
        UserInit["User Strategy.init()"]
        SignalGen["Generate Signals<br/>entry_size, exit_portion"]
        SetSignal["set_signal()<br/>Register signals"]
    end
    
    subgraph "SignalStrategy Base"
        StoredEntry["__entry_signal<br/>Entry indicator"]
        StoredExit["__exit_signal<br/>Exit indicator"]
        NextMethod["next()<br/>Execute on signals"]
    end
    
    subgraph "Execution"
        CheckExit["Check exit_portion[-1]"]
        ClosePositions["Close trades<br/>by portion"]
        CheckEntry["Check entry_size[-1]"]
        PlaceOrders["buy() or sell()"]
    end
    
    UserInit --> SignalGen
    SignalGen --> SetSignal
    SetSignal --> StoredEntry
    SetSignal --> StoredExit
    
    StoredEntry --> NextMethod
    StoredExit --> NextMethod
    
    NextMethod --> CheckExit
    CheckExit --> ClosePositions
    ClosePositions --> CheckEntry
    CheckEntry --> PlaceOrders
```

**Sources:** [backtesting/lib.py:375-445]()

**Key Methods:**

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `set_signal()` | `entry_size`, `exit_portion`, `plot` | Register entry/exit signal arrays |
| `next()` | None | Execute trades based on current signal values |

The `entry_size` parameter follows `Order.size` semantics: positive values indicate long entries, negative values indicate short entries. The `exit_portion` parameter specifies what fraction of the position to close (positive for long trades, negative for short).

**Usage Pattern:**

```python
class MySignalStrategy(SignalStrategy):
    def init(self):
        super().init()
        # Generate signals (vectorized computation)
        sma_fast = self.I(SMA, self.data.Close, 10)
        sma_slow = self.I(SMA, self.data.Close, 20)
        
        # Entry when fast > slow, size = 1.0 (full position)
        entry = np.where(sma_fast > sma_slow, 1.0, 0.0)
        # Exit when fast < slow, close 100% of position
        exit = np.where(sma_fast < sma_slow, 1.0, 0.0)
        
        self.set_signal(entry, exit)
```

**Sources:** [backtesting/lib.py:375-445]()

### TrailingStrategy

`TrailingStrategy` implements automatic trailing stop-loss based on Average True Range (ATR). This reduces boilerplate for strategies that use trailing stops.

**TrailingStrategy Components**

```mermaid
graph TB
    subgraph "Initialization"
        Init["init()"]
        SetATR["set_atr_periods(periods)<br/>Default: 100 bars"]
        ComputeATR["Compute ATR<br/>max(hi-lo, |prev_c-hi|, |prev_c-lo|)"]
        StoreATR["Store __atr array"]
    end
    
    subgraph "Configuration"
        SetTrailingSL["set_trailing_sl(n_atr)<br/>Default: 6.0"]
        SetTrailingPct["set_trailing_pct(pct)<br/>Convert % to ATR units"]
    end
    
    subgraph "Execution Per Bar"
        Next["next()"]
        IterateTrades["For each open trade"]
        UpdateSL["Update trade.sl<br/>price ± (atr * n_atr)"]
    end
    
    Init --> SetATR
    SetATR --> ComputeATR
    ComputeATR --> StoreATR
    
    SetTrailingSL --> Next
    SetTrailingPct --> SetTrailingSL
    
    Next --> IterateTrades
    IterateTrades --> UpdateSL
```

**Sources:** [backtesting/lib.py:447-507]()

**Key Methods:**

| Method | Parameters | Default | Purpose |
|--------|-----------|---------|---------|
| `set_atr_periods()` | `periods: int` | 100 | Set ATR lookback period |
| `set_trailing_sl()` | `n_atr: float` | 6.0 | Set stop distance as ATR multiple |
| `set_trailing_pct()` | `pct: float` | 0.05 | Set stop distance as percentage |
| `next()` | None | - | Update trailing stops for all trades |

The stop-loss is automatically adjusted on every bar to trail the current price. For long positions, `trade.sl = max(trade.sl, close - atr * n_atr)`. For short positions, `trade.sl = min(trade.sl, close + atr * n_atr)`.

**Sources:** [backtesting/lib.py:447-507]()

---

## Fractional Trading Support

`FractionalBacktest` enables backtesting strategies that trade fractional shares (e.g., cryptocurrency trading where fractional units are common). For details, see [Fractional Trading](#6.3).

### FractionalBacktest Implementation

The implementation works by transforming data into fractional units, running the backtest, then transforming results back to original units:

**Fractional Trading Data Flow**

```mermaid
graph LR
    subgraph "Input Data"
        OrigData["Original OHLC<br/>data: DataFrame"]
    end
    
    subgraph "FractionalBacktest.__init__"
        CopyData["Shallow copy data"]
        TransformPrices["prices *= fractional_unit<br/>Open, High, Low, Close"]
        TransformVolume["volume /= fractional_unit"]
        StoreUnit["Store _fractional_unit"]
        InitSuper["Call Backtest.__init__()"]
    end
    
    subgraph "FractionalBacktest.run"
        PatchData["Patch self._data"]
        RunSuper["Call Backtest.run()"]
        TransformTrades["Transform trades back<br/>Size *= unit<br/>Prices /= unit"]
        TransformIndicators["Transform overlay indicators<br/>values /= unit"]
        ReturnResult["Return results"]
    end
    
    OrigData --> CopyData
    CopyData --> TransformPrices
    TransformPrices --> TransformVolume
    TransformVolume --> StoreUnit
    StoreUnit --> InitSuper
    
    InitSuper --> PatchData
    PatchData --> RunSuper
    RunSuper --> TransformTrades
    TransformTrades --> TransformIndicators
    TransformIndicators --> ReturnResult
```

**Sources:** [backtesting/lib.py:509-560]()

**Transformation Details:**

| Component | Transformation | Purpose |
|-----------|---------------|---------|
| Price columns (OHLC) | `price * fractional_unit` | Scale to smallest tradeable unit |
| Volume | `volume / fractional_unit` | Adjust volume proportionally |
| Trade sizes | `size * fractional_unit` (on output) | Convert back to original units |
| Trade prices | `price / fractional_unit` (on output) | Convert back to original units |
| Overlay indicators | `value / fractional_unit` (on output) | Convert price indicators back |

**Sources:** [backtesting/lib.py:509-560]()

---

## Parallel Backtesting with MultiBacktest

`MultiBacktest` runs a strategy across multiple instruments in parallel, enabling efficient comparative analysis and portfolio-level backtesting. For details, see [Parallel Backtesting](#6.2).

### MultiBacktest Architecture

**Parallel Execution Flow**

```mermaid
graph TB
    subgraph "Initialization"
        DFList["df_list: List[DataFrame]"]
        StrategyClass["strategy_cls: Type[Strategy]"]
        BTKwargs["**bt_kwargs<br/>Backtest parameters"]
        Init["MultiBacktest.__init__()"]
    end
    
    subgraph "run() Method"
        StartPool["Pool() context"]
        StartSMM["SharedMemoryManager()"]
        ConvertToSHM["df2shm() each DataFrame"]
        BatchData["_batch() into chunks"]
        MapTasks["pool.imap(_mp_task_run)"]
        CollectResults["Collect results with _tqdm"]
        TransposeDF["pd.DataFrame().transpose()"]
    end
    
    subgraph "Worker Process: _mp_task_run"
        ReceiveSHM["Receive SharedMemory refs"]
        ConvertDF["shm2df() to DataFrame"]
        RunBacktest["Backtest(df, strategy).run()"]
        FilterStats["Filter stats (^[^_])"]
        CloseMemory["Close SharedMemory"]
        ReturnStats["Return stats list"]
    end
    
    subgraph "optimize() Method"
        LoopDatasets["For each DataFrame"]
        CreateBT["Backtest(df, strategy)"]
        OptimizeBT["bt.optimize(return_heatmap=True)"]
        CollectHeatmaps["Collect heatmaps"]
        CombineDF["pd.DataFrame(heatmaps)"]
    end
    
    DFList --> Init
    StrategyClass --> Init
    BTKwargs --> Init
    
    Init --> StartPool
    StartPool --> StartSMM
    StartSMM --> ConvertToSHM
    ConvertToSHM --> BatchData
    BatchData --> MapTasks
    MapTasks --> ReceiveSHM
    
    ReceiveSHM --> ConvertDF
    ConvertDF --> RunBacktest
    RunBacktest --> FilterStats
    FilterStats --> CloseMemory
    CloseMemory --> ReturnStats
    
    ReturnStats --> CollectResults
    CollectResults --> TransposeDF
    
    Init --> LoopDatasets
    LoopDatasets --> CreateBT
    CreateBT --> OptimizeBT
    OptimizeBT --> CollectHeatmaps
    CollectHeatmaps --> CombineDF
```

**Sources:** [backtesting/lib.py:568-636](), [backtesting/_util.py:273-338]()

**Key Methods:**

| Method | Returns | Purpose |
|--------|---------|---------|
| `__init__(df_list, strategy_cls, **kwargs)` | None | Initialize with list of DataFrames and strategy |
| `run(**kwargs)` | `pd.DataFrame` | Run strategy on all datasets in parallel |
| `optimize(**kwargs)` | `pd.DataFrame` | Optimize strategy on all datasets (sequential) |

**Sources:** [backtesting/lib.py:568-636]()

---

## Shared Memory for Performance Optimization

`SharedMemoryManager` provides efficient inter-process data sharing for parallel backtesting operations. This is critical for `MultiBacktest` performance when processing large datasets. For details, see [Shared Memory & Inter-Process Communication](#6.4).

### SharedMemoryManager Implementation

**Shared Memory Lifecycle**

```mermaid
graph TB
    subgraph "Manager Context"
        Create["SharedMemoryManager()"]
        Enter["__enter__()"]
    end
    
    subgraph "DataFrame to SharedMemory"
        DF["pd.DataFrame"]
        DF2SHM["df2shm(df)"]
        ExtractColumns["For each column + index"]
        Arr2SHM["arr2shm(values)"]
        CreateSHM["SharedMemory(size=bytes, create=True)"]
        CopyToBuffer["Copy array to shm.buf"]
        StoreMetadata["Return (name, shape, dtype)"]
    end
    
    subgraph "SharedMemory to DataFrame"
        Metadata["(col, name, shape, dtype) tuples"]
        SHM2DF["shm2df(metadata)"]
        OpenSHM["SharedMemory(name, create=False, track=False)"]
        CreateArray["np.ndarray(shape, dtype, buffer=shm.buf)"]
        SetReadOnly["arr.setflags(write=False)"]
        BuildDF["pd.DataFrame from arrays"]
        SetIndex["Set __bt_index as index"]
    end
    
    subgraph "Cleanup"
        Exit["__exit__()"]
        CloseSHM["shm.close()"]
        UnlinkSHM["shm.unlink() if create=True"]
    end
    
    Create --> Enter
    DF --> DF2SHM
    DF2SHM --> ExtractColumns
    ExtractColumns --> Arr2SHM
    Arr2SHM --> CreateSHM
    CreateSHM --> CopyToBuffer
    CopyToBuffer --> StoreMetadata
    
    Metadata --> SHM2DF
    SHM2DF --> OpenSHM
    OpenSHM --> CreateArray
    CreateArray --> SetReadOnly
    SetReadOnly --> BuildDF
    BuildDF --> SetIndex
    
    Enter --> Exit
    Exit --> CloseSHM
    CloseSHM --> UnlinkSHM
```

**Sources:** [backtesting/_util.py:273-338]()

**Performance Benefits:**

- **Zero-copy**: Child processes access data via memory mapping, not serialization.
- **Scalability**: Enables processing of datasets larger than available RAM per process.
- **Efficiency**: Eliminates pickling overhead for large DataFrames.

**Sources:** [backtesting/_util.py:273-338](), [backtesting/lib.py:591-617]()

---

## Trading with Machine Learning

Machine learning models can be integrated into `Strategy` classes by training models in `init()` or using pre-trained models to generate signals in `next()`. For details, see [Trading with Machine Learning](#6.1).

---

## Multi-Timeframe Analysis

The `resample_apply()` function enables applying indicators on higher timeframes while maintaining the original data frequency.

### resample_apply() Workflow

**Multi-Timeframe Processing**

```mermaid
graph TB
    subgraph "Input Parameters"
        Rule["rule: str<br/>e.g., 'D', '4H', 'W'"]
        Func["func: Callable<br/>Indicator function"]
        Series["series: pd.Series/DataFrame/_Array"]
        Agg["agg: str/dict<br/>Aggregation method"]
    end
    
    subgraph "Series Conversion"
        CheckType["Check series type"]
        ConvertArray["_Array → pd.Series via .s"]
        KeepPandas["Keep pd.Series/DataFrame"]
    end
    
    subgraph "Aggregation Setup"
        CheckAgg{"agg provided?"}
        UseDefault["Use OHLCV_AGG[name] or 'last'"]
        UseProvided["Use provided agg"]
        DFAgg["For DataFrame: agg per column"]
    end
    
    subgraph "Resampling"
        Resample["series.resample(rule, label='right')"]
        ApplyAgg["Apply agg function"]
        DropNA["dropna()"]
        SetName["name = 'series[rule]'"]
    end
    
    subgraph "Strategy.I Detection"
        CheckFrame["Inspect call stack (3 levels)"]
        FindStrategy{"Called from Strategy.init?"}
        GetStrategyI["Extract Strategy.I wrapper"]
        UsePassthrough["Use passthrough wrapper"]
    end
    
    subgraph "Function Application"
        WrapFunc["Create wrap_func"]
        ApplyFunc["func(resampled, *args, **kwargs)"]
        ConvertResult["Convert result to Series/DataFrame"]
        Reindex["Reindex to original index with ffill"]
    end
    
    subgraph "Output"
        CallStrategyI["strategy.I(wrap_func, resampled, ...)"]
        ReturnArray["Return _Array indicator"]
    end
    
    Rule --> Resample
    Func --> ApplyFunc
    Series --> CheckType
    Agg --> CheckAgg
    
    CheckType --> ConvertArray
    CheckType --> KeepPandas
    ConvertArray --> Resample
    KeepPandas --> Resample
    
    CheckAgg -->|No| UseDefault
    CheckAgg -->|Yes| UseProvided
    UseDefault --> ApplyAgg
    UseProvided --> ApplyAgg
    UseDefault --> DFAgg
    
    Resample --> ApplyAgg
    ApplyAgg --> DropNA
    DropNA --> SetName
    
    SetName --> CheckFrame
    CheckFrame --> FindStrategy
    FindStrategy -->|Yes| GetStrategyI
    FindStrategy -->|No| UsePassthrough
    
    GetStrategyI --> WrapFunc
    UsePassthrough --> WrapFunc
    
    WrapFunc --> ApplyFunc
    ApplyFunc --> ConvertResult
    ConvertResult --> Reindex
    
    Reindex --> CallStrategyI
    CallStrategyI --> ReturnArray
```

**Sources:** [backtesting/lib.py:207-336]()

**Key Features:**

1. **Automatic reindexing**: Results are forward-filled to match original data frequency.
2. **Strategy.I integration**: Automatically wraps result if called from `Strategy.init()`.
3. **Right-label alignment**: Uses `label='right'` to avoid look-ahead bias.

**Sources:** [backtesting/lib.py:207-336](), [backtesting/lib.py:34-70]()

---

## Helper Utilities

The `lib` module provides several utility functions for common trading logic patterns.

### Signal Detection Functions

**Signal Detection Utilities**

```mermaid
graph LR
    subgraph "crossover(s1, s2)"
        CO_Check["Check s1[-2] < s2[-2]<br/>AND s1[-1] > s2[-1]"]
        CO_Return["Return True if crossed above"]
    end
    
    subgraph "cross(s1, s2)"
        C_CheckOver["crossover(s1, s2)"]
        C_CheckUnder["crossover(s2, s1)"]
        C_Or["Return True if either"]
    end
    
    subgraph "barssince(condition)"
        BS_Reverse["Reverse condition array"]
        BS_Compress["compress(range, reversed)"]
        BS_Next["next() → first True index"]
        BS_Default["Return default if none"]
    end
    
    CO_Check --> CO_Return
    C_CheckOver --> C_Or
    C_CheckUnder --> C_Or
    BS_Reverse --> BS_Compress
    BS_Compress --> BS_Next
    BS_Next --> BS_Default
```

**Sources:** [backtesting/lib.py:73-116]()

| Function | Parameters | Returns | Purpose |
|----------|-----------|---------|---------|
| `crossover(s1, s2)` | Two series | `bool` | True if `s1` crossed above `s2` on last bar |
| `cross(s1, s2)` | Two series | `bool` | True if series crossed (above or below) |
| `barssince(condition, default)` | Boolean sequence | `int` | Bars since condition was last True |
| `quantile(series, q)` | Series, optional quantile | `float` | Quantile value or rank of last element |

**Sources:** [backtesting/lib.py:73-172]()

### Custom Statistics Computation

The `compute_stats()` function enables recomputing performance metrics for trade subsets or with custom parameters.

**Recompute Statistics Workflow**

```mermaid
graph LR
    subgraph "Input"
        Stats["Original stats: pd.Series"]
        Data["OHLC data: pd.DataFrame"]
        Trades["Trade subset: pd.DataFrame"]
        RFR["risk_free_rate: float"]
    end
    
    subgraph "Processing"
        ExtractEquity["Extract equity curve"]
        FilterTrades["Use trades subset or all"]
        RecalcEquity["Recalculate equity if trades filtered"]
        CallCompute["_compute_stats()"]
    end
    
    subgraph "Output"
        NewStats["Recomputed pd.Series"]
    end
    
    Stats --> ExtractEquity
    Data --> CallCompute
    Trades --> FilterTrades
    RFR --> CallCompute
    
    ExtractEquity --> RecalcEquity
    FilterTrades --> RecalcEquity
    RecalcEquity --> CallCompute
    CallCompute --> NewStats
```

**Sources:** [backtesting/lib.py:174-205]()

---

### Test Data Generation

The `random_ohlc_data()` generator creates synthetic OHLC data with similar statistical properties to input data, useful for Monte Carlo simulations and robustness testing.

**Random Data Generation Process**

```mermaid
graph TB
    subgraph "Input"
        ExampleData["example_data: DataFrame"]
        Frac["frac: float (sampling rate)"]
        RandomState["random_state: int"]
    end
    
    subgraph "Generator Loop"
        Shuffle1["shuffle(example_data)"]
        ResetIndex["Reset to original index"]
        CalcPadding["padding = Close - Open.shift(-1)"]
        ShuffleGaps["shuffle(Open.shift(-1) - Close)"]
        CalcDeltas["deltas = (padding + gaps).cumsum()"]
        AdjustOHLC["Add deltas to all OHLC columns"]
        Yield["Yield transformed DataFrame"]
    end
    
    subgraph "Output"
        SyntheticData["Synthetic OHLC<br/>Similar statistics<br/>Different sequence"]
    end
    
    ExampleData --> Shuffle1
    Frac --> Shuffle1
    RandomState --> Shuffle1
    
    Shuffle1 --> ResetIndex
    ResetIndex --> CalcPadding
    CalcPadding --> ShuffleGaps
    ShuffleGaps --> CalcDeltas
    CalcDeltas --> AdjustOHLC
    AdjustOHLC --> Yield
    Yield --> SyntheticData
    SyntheticData --> Shuffle1
```

**Sources:** [backtesting/lib.py:338-373]()

---

## Performance Considerations

| Feature | Memory Impact | CPU Impact | Use Case |
|---------|--------------|------------|----------|
| `SignalStrategy` | Low | Low | Pre-computed signals, vectorized logic |
| `TrailingStrategy` | Low | Low | Automatic stop-loss management |
| `FractionalBacktest` | Low | Low | Cryptocurrency, fractional shares |
| `MultiBacktest` | High (shared mem) | High (parallel) | Portfolio analysis, multi-instrument |
| `resample_apply()` | Medium | Medium | Multi-timeframe indicators |
| `SharedMemoryManager` | High (shared) | Low overhead | Efficient parallel data sharing |

**Sources:** [backtesting/lib.py:568-636](), [backtesting/_util.py:68-73](), [backtesting/_util.py:273-338]()

---

