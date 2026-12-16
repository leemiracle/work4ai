<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/czsc · page 5 Trading Strategy Orchestration · fetched 2026-11-12 -->

# Trading Strategy Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [czsc/__init__.py](czsc/__init__.py)
- [czsc/traders/rwc.py](czsc/traders/rwc.py)
- [czsc/traders/weight_backtest.py](czsc/traders/weight_backtest.py)
- [czsc/utils/__init__.py](czsc/utils/__init__.py)
- [czsc/utils/cross.py](czsc/utils/cross.py)
- [test/test_bar_generator.py](test/test_bar_generator.py)
- [test/test_objects.py](test/test_objects.py)
- [test/test_utils.py](test/test_utils.py)

</details>



## Purpose and Scope

This page describes how trading strategies are executed in CZSC through **multi-timeframe analysis** and **position management**. Strategy orchestration refers to the coordinated process of:

1. Processing K-line data across multiple timeframes (via `BarGenerator`)
2. Generating signals from each timeframe (via signal functions)
3. Matching signals to events and managing positions (via `CzscTrader`)
4. Combining multiple positions into ensemble weights (via `get_ensemble_weight`)
5. Publishing weights for execution (via `RedisWeightsClient` or `ClickHouseWeightsClient`)

For details on specific components:
- **BarGenerator** implementation: See [5.1](#5.1)
- **CzscTrader** execution engine: See [5.2](#5.2)
- **Signal generation framework**: See [3](#3)
- **Signal-Event-Position logic**: See [4](#4)
- **Weight persistence**: See [7](#7)

This page focuses on the **orchestration pattern** that ties these components together.

---

## Strategy Orchestration Architecture

The following diagram shows how data flows through the orchestration layers to produce trading weights:

```mermaid
graph TB
    subgraph "Input Layer"
        RawData["Raw Market Data<br/>(OHLCV bars)"]
    end
    
    subgraph "Multi-Timeframe Processing"
        BG["BarGenerator<br/>base_freq → freqs[]<br/>Maintains bars dict"]
        F1["bars['1分钟']"]
        F5["bars['5分钟']"]
        F30["bars['30分钟']"]
        FD["bars['日线']"]
    end
    
    subgraph "Analysis & Signal Generation"
        CZSC1["CZSC('1分钟')<br/>Fractals, Pens, Centers"]
        CZSC5["CZSC('5分钟')<br/>Fractals, Pens, Centers"]
        CZSC30["CZSC('30分钟')<br/>Fractals, Pens, Centers"]
        CZSCD["CZSC('日线')<br/>Fractals, Pens, Centers"]
        
        SigGen["generate_czsc_signals()<br/>Signal Dictionary<br/>{freq_k1_k2_k3: v1_v2_v3}"]
    end
    
    subgraph "Strategy Execution (CzscTrader)"
        Trader["CzscTrader<br/>symbol, freqs, sigs_module"]
        Positions["positions[]<br/>Multiple Position objects"]
        EventMatch["Event Matching<br/>signals_all/any/not"]
        PosLogic["Position Logic<br/>opens/exits/interval"]
    end
    
    subgraph "Ensemble & Output"
        Ensemble["get_ensemble_weight()<br/>method: mean/max/min/vote"]
        StopLoss["stoploss_by_direction()<br/>Risk Management"]
        WeightDF["Weight DataFrame<br/>dt, symbol, weight, price"]
    end
    
    subgraph "Persistence"
        RWC["RedisWeightsClient<br/>publish_dataframe()"]
        CWC["ClickHouseWeightsClient<br/>save_weights()"]
    end
    
    RawData --> BG
    BG --> F1
    BG --> F5
    BG --> F30
    BG --> FD
    
    F1 --> CZSC1
    F5 --> CZSC5
    F30 --> CZSC30
    FD --> CZSCD
    
    CZSC1 --> SigGen
    CZSC5 --> SigGen
    CZSC30 --> SigGen
    CZSCD --> SigGen
    
    SigGen --> Trader
    Trader --> Positions
    Positions --> EventMatch
    EventMatch --> PosLogic
    PosLogic --> Positions
    
    Positions --> Ensemble
    Ensemble --> StopLoss
    StopLoss --> WeightDF
    
    WeightDF --> RWC
    WeightDF --> CWC
```

**Sources:** [czsc/__init__.py:18-35](), [czsc/traders/weight_backtest.py:19-84](), [test/test_bar_generator.py:355-382]()

---

## Key Components and Roles

The following table summarizes the primary classes and functions involved in strategy orchestration:

| Component | Type | Role | Key Methods/Attributes |
|-----------|------|------|------------------------|
| `BarGenerator` | Class | Multi-timeframe K-line processing | `update(bar)`, `bars`, `end_dt` |
| `CzscTrader` | Class | Strategy execution coordinator | `update(bar)`, `positions`, `s`, `check_operates()` |
| `Position` | Class | Single position manager | `holds`, `pos`, `opens`, `exits`, `evaluate()` |
| `get_ensemble_weight()` | Function | Combine multiple positions | Takes `CzscTrader`, returns weight DataFrame |
| `stoploss_by_direction()` | Function | Apply directional stop-loss | Takes weight DataFrame, returns modified weights |
| `generate_czsc_signals()` | Function | Generate signals from CZSC | Takes CZSC object, returns signal dict |
| `RedisWeightsClient` | Class | Real-time weight publisher | `publish_dataframe()`, `get_last_weights()` |

**Sources:** [czsc/__init__.py:18-35](), [czsc/traders/weight_backtest.py:16-17]()

---

## Multi-Timeframe Processing Pipeline

The orchestration begins with `BarGenerator`, which maintains synchronized K-line bars across multiple timeframes. This enables **multi-level联立 (combined multi-level) decision analysis**, a core principle in Chan Theory.

### BarGenerator Workflow

```mermaid
graph LR
    subgraph "BarGenerator State"
        BaseFreq["base_freq<br/>(e.g., '1分钟')"]
        FreqsList["freqs<br/>['5分钟', '30分钟', '日线']"]
        BarsDict["bars: dict<br/>freq → List[RawBar]"]
        EndDt["end_dt<br/>Current timestamp"]
    end
    
    subgraph "Update Process"
        NewBar["New RawBar<br/>(base_freq)"]
        CheckDt["Check bar.dt<br/>vs end_dt"]
        UpdateBase["Update base freq bars"]
        ResampleUp["Resample to<br/>higher frequencies"]
        UpdateHigher["Update higher freq bars"]
    end
    
    BaseFreq --> BarsDict
    FreqsList --> BarsDict
    
    NewBar --> CheckDt
    CheckDt -->|"bar.dt > end_dt"| UpdateBase
    CheckDt -->|"bar.dt <= end_dt"| Skip["Skip (duplicate)"]
    UpdateBase --> ResampleUp
    ResampleUp --> UpdateHigher
    UpdateHigher --> BarsDict
    UpdateHigher --> EndDt
```

**Key characteristics:**
- **Incremental updates**: Each new base-frequency bar triggers resampling to all higher frequencies
- **Synchronization**: All frequencies share the same `end_dt` timestamp
- **Deduplication**: Bars with `dt <= end_dt` are automatically filtered
- **Market-aware**: Supports different market trading hours (A股, 期货, etc.)

**Sources:** [test/test_bar_generator.py:355-382](), [czsc/py/bar_generator.py]() (imported via test)

---

## CzscTrader Execution Flow

`CzscTrader` is the central orchestration engine. It coordinates:
1. **CZSC analysis** for each frequency
2. **Signal generation** across all frequencies
3. **Position management** through multiple `Position` objects
4. **Operating signal detection** (LO/LE/SO/SE)

### CzscTrader Internal Architecture

```mermaid
graph TB
    subgraph "CzscTrader Attributes"
        Symbol["symbol: str"]
        Freqs["freqs: List[str]"]
        SigsModule["sigs_module: module"]
        BG["bg: BarGenerator"]
        CzscDict["kas: dict<br/>freq → CZSC"]
        PosList["positions: List[Position]"]
        SigDict["s: dict<br/>Signal dictionary"]
    end
    
    subgraph "update() Method Flow"
        InputBar["Input: RawBar"]
        UpdateBG["bg.update(bar)"]
        UpdateCZSC["Update each kas[freq]"]
        GenSigs["generate_czsc_signals()<br/>for each freq"]
        MergeSigs["Merge into self.s"]
        EvalPos["Evaluate each position"]
        CheckOps["check_operates()<br/>Scan for open/close events"]
    end
    
    subgraph "Position Evaluation"
        PosOpens["position.opens<br/>List[Event]"]
        PosExits["position.exits<br/>List[Event]"]
        PosLogic["Position state machine<br/>0 → 1/-1 → 0"]
        PosHolds["position.holds<br/>List[{dt, pos, price}]"]
    end
    
    Symbol --> CzscDict
    Freqs --> CzscDict
    BG --> CzscDict
    CzscDict --> GenSigs
    SigsModule --> GenSigs
    
    InputBar --> UpdateBG
    UpdateBG --> UpdateCZSC
    UpdateCZSC --> GenSigs
    GenSigs --> MergeSigs
    MergeSigs --> SigDict
    SigDict --> EvalPos
    
    EvalPos --> PosOpens
    EvalPos --> PosExits
    PosOpens --> PosLogic
    PosExits --> PosLogic
    PosLogic --> PosHolds
    PosHolds --> PosList
    
    PosList --> CheckOps
```

**Sources:** [czsc/__init__.py:18-20]()

### Signal Dictionary Structure

After each update, `CzscTrader.s` contains signals from all frequencies in the format:

```
{
    "1分钟_倒0笔_方向": "向上_其他_其他_0",
    "1分钟_倒0笔_长度": "大于5_其他_其他_0",
    "5分钟_倒1笔_RSQ状态": "小于0.2_其他_其他_0",
    "30分钟_D1#SMA#40MO10_BS辅助V230313": "看多_任意_任意_0",
    "日线_倒0笔_三K形态": "顶分型_其他_其他_0",
    ...
}
```

These signals are continuously updated and used by each `Position` object to evaluate whether its open/exit events are triggered.

**Sources:** [test/test_objects.py:96-108]()

---

## Multi-Level Decision Analysis

A key feature of CZSC strategy orchestration is **multi-level联立决策 (combined multi-level decision)**, where signals from different timeframes jointly determine trading actions.

### Example: Three-Level Strategy

```mermaid
graph TB
    subgraph "Level 1: 日线 (Trend)"
        D_Sig["日线_倒0笔_方向_向上"]
        D_Eval["Trend is bullish"]
    end
    
    subgraph "Level 2: 30分钟 (Position)"
        F30_Sig["30分钟_D1#SMA#40MO10_BS辅助V230313_看多"]
        F30_Eval["Position signal confirms"]
    end
    
    subgraph "Level 3: 5分钟 (Entry)"
        F5_Sig1["5分钟_倒0笔_方向_向上"]
        F5_Sig2["5分钟_倒0笔_长度_大于5"]
        F5_Eval["Entry pattern formed"]
    end
    
    subgraph "Position.opens Event"
        Event["Event:<br/>name='三级共振开多'<br/>operate=Operate.LO<br/>signals_all=[...]"]
        Match["Event.is_match(trader.s)"]
        OpenPos["Position changes:<br/>0 → 1"]
    end
    
    D_Sig --> D_Eval
    F30_Sig --> F30_Eval
    F5_Sig1 --> F5_Eval
    F5_Sig2 --> F5_Eval
    
    D_Eval --> Event
    F30_Eval --> Event
    F5_Eval --> Event
    
    Event --> Match
    Match -->|"All signals match"| OpenPos
```

This pattern allows strategies to:
- Use **higher timeframes** for trend direction
- Use **middle timeframes** for position timing
- Use **lower timeframes** for precise entry/exit

**Sources:** [test/test_objects.py:96-143]()

---

## Ensemble Weight Construction

After `CzscTrader` processes data and maintains multiple `Position` objects, the final step is to combine these positions into a single weight value for execution.

### get_ensemble_weight() Process

```mermaid
graph LR
    subgraph "Input: CzscTrader"
        Pos1["Position 1<br/>holds: List[dict]"]
        Pos2["Position 2<br/>holds: List[dict]"]
        PosN["Position N<br/>holds: List[dict]"]
    end
    
    subgraph "Merge to DataFrame"
        MergeDF["Merge by dt<br/>DataFrame columns:<br/>dt, pos1, pos2, ..., posN, price"]
    end
    
    subgraph "Ensemble Methods"
        Mean["method='mean'<br/>weight = mean(pos1...posN)"]
        Max["method='max'<br/>weight = max(pos1...posN)"]
        Min["method='min'<br/>weight = min(pos1...posN)"]
        Vote["method='vote'<br/>weight = sign(sum(pos1...posN))"]
        Custom["method=callable<br/>weight = func({pos1:val, ...})"]
    end
    
    subgraph "Output"
        OutputDF["DataFrame:<br/>dt, symbol, weight, price"]
    end
    
    Pos1 --> MergeDF
    Pos2 --> MergeDF
    PosN --> MergeDF
    
    MergeDF --> Mean
    MergeDF --> Max
    MergeDF --> Min
    MergeDF --> Vote
    MergeDF --> Custom
    
    Mean --> OutputDF
    Max --> OutputDF
    Min --> OutputDF
    Vote --> OutputDF
    Custom --> OutputDF
```

**Ensemble method comparison:**

| Method | Formula | Use Case |
|--------|---------|----------|
| `mean` | `weight = Σ(pos) / N` | Balanced combination of all positions |
| `max` | `weight = max(pos₁, pos₂, ..., posₙ)` | Most aggressive position wins |
| `min` | `weight = min(pos₁, pos₂, ..., posₙ)` | Most conservative position wins |
| `vote` | `weight = sign(Σ(pos))` | Democratic vote, output ∈ {-1, 0, 1} |
| `callable` | `weight = custom_func(dict)` | Custom logic defined by user |

**Sources:** [czsc/traders/weight_backtest.py:19-84]()

---

## Stop-Loss and Risk Management

The `stoploss_by_direction()` function applies directional stop-loss rules to weight DataFrames. It tracks cumulative returns for each trading order and zeroes weights after a threshold breach.

### stoploss_by_direction() Logic

```mermaid
graph TB
    subgraph "Input Processing"
        InputDF["Input DataFrame<br/>dt, symbol, weight, price"]
        GroupSym["Group by symbol"]
        DetectDir["Detect direction changes<br/>direction = sign(weight)"]
        AssignOrder["Assign order_id<br/>Each direction sequence<br/>gets unique order_id"]
    end
    
    subgraph "Return Calculation"
        CalcN1B["n1b = price[t+1]/price[t] - 1"]
        CalcRet["returns = n1b * weight"]
        CumRet["hold_returns =<br/>cumsum(returns) per order_id"]
        MinRet["min_hold_returns =<br/>cummin(hold_returns) per order_id"]
    end
    
    subgraph "Stop-Loss Trigger"
        CheckStop["is_stop =<br/>min_hold_returns < -stoploss"]
        ZeroWeight["Set weight = 0<br/>for all subsequent bars<br/>in same order_id"]
    end
    
    subgraph "Output"
        OutputDF["DataFrame with columns:<br/>dt, symbol, weight,<br/>raw_weight, returns,<br/>hold_returns, order_id, is_stop"]
    end
    
    InputDF --> GroupSym
    GroupSym --> DetectDir
    DetectDir --> AssignOrder
    
    AssignOrder --> CalcN1B
    CalcN1B --> CalcRet
    CalcRet --> CumRet
    CumRet --> MinRet
    
    MinRet --> CheckStop
    CheckStop --> ZeroWeight
    ZeroWeight --> OutputDF
```

**Key features:**
- **Directional tracking**: Stop-loss is applied per direction (long/short separately)
- **Order-based logic**: Each continuous direction sequence is one "order"
- **Cumulative returns**: Tracks returns since order opened
- **One-way zeroing**: Once stopped, weight stays 0 until direction changes

**Example scenario:**
```python
# Input: 10 bars with weight=1.0, stoploss=0.03
# If cumulative loss reaches -3%, all subsequent bars in same order_id get weight=0
```

**Sources:** [czsc/traders/weight_backtest.py:87-143]()

---

## Complete Orchestration Example

The following diagram shows a complete orchestration flow from raw data to persisted weights:

```mermaid
graph TB
    subgraph "Step 1: Initialize Strategy"
        InitBG["bg = BarGenerator(<br/>  base_freq='1分钟',<br/>  freqs=['5分钟', '30分钟', '日线']<br/>)"]
        InitTrader["trader = CzscTrader(<br/>  symbol='SFIF9001',<br/>  freqs=bg.freqs,<br/>  sigs_module=czsc.signals<br/>)"]
    end
    
    subgraph "Step 2: Feed Data"
        FeedBars["for bar in bars:<br/>  trader.update(bar)"]
        InternalUpdate["1. bg.update(bar)<br/>2. Update all kas[freq]<br/>3. generate_czsc_signals()<br/>4. Evaluate positions"]
    end
    
    subgraph "Step 3: Extract Weights"
        GetWeights["dfw = get_ensemble_weight(<br/>  trader,<br/>  method='mean'<br/>)"]
        DFWColumns["dfw columns:<br/>dt, symbol, weight, price"]
    end
    
    subgraph "Step 4: Apply Risk Management"
        ApplyStop["dfw = stoploss_by_direction(<br/>  dfw,<br/>  stoploss=0.03<br/>)"]
    end
    
    subgraph "Step 5: Publish Weights"
        InitRWC["rwc = RedisWeightsClient(<br/>  strategy_name='MyStrategy',<br/>  redis_url=url<br/>)"]
        Publish["rwc.publish_dataframe(dfw)"]
    end
    
    InitBG --> InitTrader
    InitTrader --> FeedBars
    FeedBars --> InternalUpdate
    InternalUpdate --> GetWeights
    GetWeights --> DFWColumns
    DFWColumns --> ApplyStop
    ApplyStop --> InitRWC
    InitRWC --> Publish
```

**Sources:** [czsc/__init__.py:18-35](), [czsc/traders/weight_backtest.py:16-143](), [czsc/traders/rwc.py:1-24]()

---

## Weight DataFrame Format

The output of strategy orchestration is a standardized weight DataFrame used throughout the CZSC ecosystem:

| Column | Type | Description |
|--------|------|-------------|
| `dt` | `pd.Timestamp` | K-line end time, must be monotonic increasing |
| `symbol` | `str` | Trading symbol (e.g., 'SFIF9001', '000001') |
| `weight` | `float` | Position weight: positive=long, negative=short, 0=flat |
| `price` | `float` | Execution price (close price, next open, TWAP, etc.) |

**Additional columns** (when using `stoploss_by_direction`):
- `raw_weight`: Original weight before stop-loss
- `returns`: Bar-by-bar returns
- `hold_returns`: Cumulative returns per order
- `min_hold_returns`: Minimum cumulative returns per order
- `order_id`: Unique identifier for each directional position
- `is_stop`: Boolean indicating if stop-loss triggered

**Usage downstream:**
- **Backtesting**: `WeightBacktest(dfw, ...)` computes performance metrics
- **Production**: `RedisWeightsClient.publish_dataframe(dfw)` publishes to Redis
- **Storage**: `ClickHouseWeightsClient.save_weights(dfw)` saves to ClickHouse
- **Analysis**: `PairsPerformance(dfw, ...)` analyzes trade pairs

**Sources:** [czsc/traders/weight_backtest.py:87-143](), [czsc/traders/rwc.py:174-241]()

---

## Orchestration Patterns and Best Practices

### Pattern 1: Single-Symbol Strategy
```python
# Create trader for one symbol
trader = CzscTrader(
    symbol='000001',
    freqs=['1分钟', '5分钟', '30分钟', '日线'],
    sigs_module=my_signals_module
)

# Feed data
for bar in bars:
    trader.update(bar)

# Extract weights
dfw = get_ensemble_weight(trader, method='mean')
```

### Pattern 2: Multi-Symbol Portfolio
```python
# Create traders for multiple symbols
traders = {
    symbol: CzscTrader(symbol=symbol, freqs=freqs, sigs_module=sigs)
    for symbol in symbols
}

# Feed data to each trader
for symbol, symbol_bars in bars_by_symbol.items():
    for bar in symbol_bars:
        traders[symbol].update(bar)

# Combine weights from all traders
dfw = pd.concat([
    get_ensemble_weight(trader, method='mean')
    for trader in traders.values()
], ignore_index=True)
```

### Pattern 3: Multi-Strategy Ensemble
```python
# Create multiple traders with different strategies
trader_a = CzscTrader(..., sigs_module=strategy_a)
trader_b = CzscTrader(..., sigs_module=strategy_b)

# Feed same data to all traders
for bar in bars:
    trader_a.update(bar)
    trader_b.update(bar)

# Get weights from each strategy
dfw_a = get_ensemble_weight(trader_a, method='mean')
dfw_b = get_ensemble_weight(trader_b, method='vote')

# Combine strategies (custom logic)
dfw_combined = merge_and_ensemble([dfw_a, dfw_b], method='mean')
```

**Sources:** [czsc/traders/weight_backtest.py:19-84]()

---

## Integration with Weight Management Systems

The orchestration output integrates with CZSC's production weight management infrastructure:

### Redis Integration (Real-time)
```python
# Initialize Redis client
rwc = RedisWeightsClient(
    strategy_name='MultiLevel_SFIF9001',
    redis_url='redis://localhost:6379/0',
    send_heartbeat=True  # Monitor strategy liveness
)

# Set metadata
rwc.set_metadata(
    base_freq='1分钟',
    description='三级联立趋势跟踪策略',
    author='trader_01',
    outsample_sdt='20230101'
)

# Publish weights
rwc.publish_dataframe(dfw, overwrite=False)
```

### ClickHouse Integration (Historical)
```python
# Initialize ClickHouse client
cwc = ClickHouseWeightsClient(
    strategy_name='MultiLevel_SFIF9001',
    host='localhost',
    port=9000
)

# Save weights with metadata
cwc.save_weights(
    dfw,
    weight_type='ts',  # time-series strategy
    status='实盘'      # production status
)
```

**Sources:** [czsc/traders/rwc.py:17-106]()

---

## Performance Considerations

### Optimization Strategies

1. **Bar caching**: `BarGenerator` maintains a `max_count` limit to prevent unbounded memory growth
2. **Signal caching**: Technical indicators are cached in `RawBar.cache` to avoid recomputation
3. **Incremental updates**: Only new bars trigger CZSC re-analysis, previous structures are preserved
4. **Parallel processing**: Multiple symbols can be processed in parallel (separate `CzscTrader` instances)
5. **Rust acceleration**: Critical paths in `CZSC` and `WeightBacktest` have Rust implementations

### Memory Management

| Component | Memory Impact | Mitigation |
|-----------|---------------|------------|
| `BarGenerator.bars` | O(max_count × num_freqs) | Set appropriate `max_count` (default 2000) |
| `CZSC.bi`, `CZSC.zs` | O(max_bi_num) | Environment variable `czsc_max_bi_num` |
| `Position.holds` | O(num_bars) | Periodic cleanup after position closes |
| `CzscTrader.s` | O(num_signals) | Constant, ~100-500 signals per update |

**Sources:** [test/test_bar_generator.py:355-382]()

---

## Summary

**Strategy orchestration in CZSC** is a multi-layered process that:

1. **Processes data** across multiple timeframes via `BarGenerator`
2. **Analyzes patterns** using Chan Theory via `CZSC` objects for each frequency
3. **Generates signals** via signal functions that consume CZSC structures
4. **Executes strategy** via `CzscTrader`, which coordinates positions based on events
5. **Combines positions** via `get_ensemble_weight()` to produce final weights
6. **Applies risk management** via `stoploss_by_direction()` for protection
7. **Publishes weights** via `RedisWeightsClient` or `ClickHouseWeightsClient` for execution

The output is a **standardized weight DataFrame** with columns `[dt, symbol, weight, price]` that can be used for backtesting, production trading, or further analysis.

For detailed implementation:
- **BarGenerator mechanics**: See [5.1](#5.1)
- **CzscTrader internals**: See [5.2](#5.2)
- **Signal generation**: See [3](#3)
- **Position management**: See [4.2](#4.2)

**Sources:** [czsc/__init__.py:18-35](), [czsc/traders/weight_backtest.py:16-143](), [czsc/traders/rwc.py:17-106]()

---

