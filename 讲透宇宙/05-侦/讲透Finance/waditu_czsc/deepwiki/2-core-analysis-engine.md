<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/czsc · page 2 Core Analysis Engine · fetched 2026-11-12 -->

# Core Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [czsc/__init__.py](czsc/__init__.py)
- [czsc/traders/rwc.py](czsc/traders/rwc.py)
- [czsc/traders/weight_backtest.py](czsc/traders/weight_backtest.py)
- [czsc/utils/__init__.py](czsc/utils/__init__.py)
- [czsc/utils/cross.py](czsc/utils/cross.py)
- [test/test_analyze.py](test/test_analyze.py)
- [test/test_utils.py](test/test_utils.py)

</details>



## Purpose and Scope

The Core Analysis Engine is the fundamental pattern recognition system that processes K-line data according to Chan Theory (缠中说禅). It transforms raw market bars into hierarchical structures including fractals (分型), strokes (笔), line segments (线段), and centers (中枢).

This page covers:
- Architecture and components of the core engine
- Key data transformations and algorithms
- Integration points with other systems

For detailed documentation on:
- Data structures (RawBar, NewBar, FX, BI), see [Data Structures: RawBar, NewBar, FX, BI](#2.1)
- CZSC class lifecycle and state management, see [CZSC Object and Analysis Lifecycle](#2.2)
- Pattern recognition algorithms, see [Pattern Recognition Pipeline](#2.3)
- Performance optimization with Rust, see [Rust Acceleration with rs-czsc](#2.4)
- Bar generation and frequency management, see [BarGenerator: Multi-Timeframe K-line Processing](#5.1)
- Signal generation, see [Signal Generation Framework](#3)
- Theoretical foundations, see [Chan Theory Foundations](#1.3)

## Architecture Overview

The Core Analysis Engine sits at the center of the CZSC system, transforming raw market data into Chan Theory patterns through a multi-stage pipeline. The public entry point is `czsc.core`, which dispatches to either the pure Python implementation in `czsc/py/analyze.py` or the Rust extension `rs_czsc`, depending on environment configuration. Data structures are defined in `czsc/py/objects.py`.

### Module and Class Layout

```mermaid
graph TB
    subgraph "czsc.core [entry point]"
        core["czsc/core.py\nCZSC, format_standard_kline\nDirection, Freq"]
    end

    subgraph "czsc/py/analyze.py [Python impl]"
        PyAnalyze["CZSC class\nremove_include()\ncheck_fx()\ncheck_fxs()\ncheck_bi()"]
    end

    subgraph "czsc/py/objects.py [data structures]"
        PyObjects["RawBar, NewBar\nFX, BI, ZS\nFakeBI, Signal\nEvent, Position"]
    end

    subgraph "rs_czsc [optional Rust impl]"
        RustImpl["CZSC (Rust)\nWeightBacktest\ndaily_performance"]
    end

    core -->|"dispatches via CZSC_USE_PYTHON"| PyAnalyze
    core -->|"or"| RustImpl
    PyAnalyze -->|"uses"| PyObjects
```

Sources: [czsc/py/analyze.py:1-10](), [czsc/py/objects.py:1-20](), [test/test_analyze.py:11-16]()

### Component Architecture

**Analysis pipeline — from raw bars to strokes:**

```mermaid
graph TB
    subgraph "Input"
        DF["DataFrame\ndt,open,close,high,low,vol,amount"]
        FmtStd["format_standard_kline(df, freq)\nczsc.core"]
        RB["RawBar\nsymbol, id, dt, freq\nopen,close,high,low,vol,amount"]
    end

    subgraph "czsc/py/analyze.py"
        RI["remove_include(k1,k2,k3)\nMerge inclusion relationships"]
        NB["NewBar\nelements: List[RawBar]"]
        CFX["check_fx(k1,k2,k3)\nDetect top/bottom fractal"]
        CFXS["check_fxs(bars)\nScan all fractals in bar list"]
        CBI["check_bi(bars)\nFind one stroke from bars_ubi"]
        FXObj["FX\nmark: Mark.G / Mark.D\nfx, high, low, elements"]
        BIObj["BI\nfx_a, fx_b, direction\nbars: List[NewBar]"]
    end

    subgraph "CZSC state"
        CZSCState["CZSC\nbars_raw: List[RawBar]\nbars_ubi: List[NewBar]\nbi_list: List[BI]\nsignals: dict or None\ncache: OrderedDict"]
        UpdateMethod["update(bar: RawBar)\n__update_bi()"]
    end

    DF --> FmtStd --> RB
    RB --> RI --> NB
    NB --> CFX --> FXObj
    NB --> CFXS --> FXObj
    FXObj --> CBI --> BIObj
    NB --> CZSCState
    BIObj --> CZSCState
    CZSCState --> UpdateMethod
```

Sources: [czsc/py/analyze.py:16-177](), [czsc/py/objects.py:44-378]()

## Core Data Flow

The analysis engine processes market data through three major stages: preprocessing (inclusion removal), pattern recognition (fractal and stroke identification), and state aggregation (CZSC object management).

### Incremental Update Lifecycle (`CZSC.update`)

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant Update as "CZSC.update(bar)"
    participant RI as "remove_include(k1,k2,k3)"
    participant UBI as "__update_bi()"
    participant CBI as "check_bi(bars_ubi)"
    participant CFXS as "check_fxs(bars)"
    participant GetSig as "get_signals(c)"

    Caller->>Update: "RawBar"
    Update->>Update: "Append/replace in bars_raw"
    loop "For each raw bar in last_bars"
        Update->>RI: "k1=bars_ubi[-2], k2=bars_ubi[-1], k3=RawBar"
        alt "Inclusion detected"
            RI-->>Update: "True, merged NewBar → bars_ubi[-1] replaced"
        else "No inclusion"
            RI-->>Update: "False, new NewBar → bars_ubi appended"
        end
    end
    Update->>UBI: "Trigger stroke update"
    UBI->>CFXS: "check_fxs(bars_ubi)"
    CFXS-->>UBI: "List[FX]"
    UBI->>CBI: "check_bi(bars_ubi)"
    CBI-->>UBI: "BI or None, remaining bars"
    UBI->>UBI: "Append BI to bi_list\nCheck if last BI broken → pop"
    Update->>Update: "Trim bi_list to max_bi_num\nTrim bars_raw to match"
    Update->>GetSig: "get_signals(c=self) if get_signals"
    GetSig-->>Update: "signals dict (or OrderedDict())"
```

Sources: [czsc/py/analyze.py:209-253](), [czsc/py/analyze.py:254-301]()

## Key Components

### Entry Point: `format_standard_kline`

The `format_standard_kline` function is the standardized entry point for converting DataFrames into `RawBar` objects that the engine can process.

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `format_standard_kline` | Convert DataFrame to `List[RawBar]` | DataFrame with OHLCV columns + `freq` | `List[RawBar]` |

Usage in tests: `bars = format_standard_kline(df, freq=freq)` — imported from `czsc.core`.

Sources: [test/test_analyze.py:16](), [test/test_analyze.py:56]()

### Inclusion Relationship Handler: `remove_include`

`remove_include` eliminates inclusion relationships between K-lines (a core Chan Theory preprocessing step) to simplify fractal detection.

**Signature:** `remove_include(k1: NewBar, k2: NewBar, k3: RawBar) -> Tuple[bool, NewBar]`

**Returns:**
- `bool`: `True` if `k3` is included in `k2` (or vice versa), `False` otherwise
- `NewBar`: The merged or newly created bar

**Merge rules (when inclusion is detected):**
- Determine `direction` from relative position of `k1.high` vs `k2.high`
- If `direction == Up`: take `max(high)` and `max(low)` from `k2` and `k3`
- If `direction == Down`: take `min(high)` and `min(low)` from `k2` and `k3`
- Accumulated `elements` list is capped at 100 raw bars to prevent unbounded growth

Sources: [czsc/py/analyze.py:16-74]()

### Fractal Detector: `check_fx` and `check_fxs`

`check_fx` examines three consecutive `NewBar` objects to detect a single fractal point (分型).

**Signature:** `check_fx(k1: NewBar, k2: NewBar, k3: NewBar) -> Optional[FX]`

**Detection rules (both high and low conditions must hold):**

| Fractal Type | Condition |
|---|---|
| Top fractal `Mark.G` | `k1.high < k2.high > k3.high` AND `k1.low < k2.low > k3.low` |
| Bottom fractal `Mark.D` | `k1.low > k2.low < k3.low` AND `k1.high > k2.high < k3.high` |

`check_fxs(bars: List[NewBar]) -> List[FX]` iterates over the whole bar list and enforces alternating top/bottom ordering in the output.

**Key `FX` object fields:**

| Field / Property | Description |
|---|---|
| `mark` | `Mark.G` (top) or `Mark.D` (bottom) |
| `fx` | Fractal price level (high for top, low for bottom) |
| `elements` | The three `NewBar` objects that form the fractal |
| `power_str` | Strength: `"强"`, `"中"`, or `"弱"` based on closing behavior |
| `power_volume` | Sum of volume of the three constituent bars |
| `has_zs` | Whether the three bars form an overlapping range |

Sources: [czsc/py/analyze.py:77-133](), [czsc/py/objects.py:97-156]()

### Stroke Constructor: `check_bi`

`check_bi` scans a list of `NewBar` objects (the current `bars_ubi`) to identify one complete stroke (笔, BI).

**Signature:** `check_bi(bars: List[NewBar]) -> Tuple[Optional[BI], List[NewBar]]`

**Construction rules:**
1. Run `check_fxs` to get the alternating fractal list
2. Take the first fractal `fx_a`; find the most extreme opposite fractal `fx_b` (max high for up, min low for down), with `fx_b.fx > fx_a.fx` (up) or `fx_b.fx < fx_a.fx` (down)
3. Require no inclusion relationship between `fx_a` and `fx_b` price ranges
4. Require `len(bars_a) >= min_bi_len` (configurable via `czsc_min_bi_len`, default 7)
5. Returns the `BI` and the remaining bars from `fx_b`'s last element onward

Sources: [czsc/py/analyze.py:136-176]()

### Central State Manager: `CZSC` Class

The `CZSC` class (defined in `czsc/py/analyze.py`, exposed via `czsc.core`) maintains the complete state of Chan Theory analysis for a single timeframe.

**Constructor:** `CZSC(bars: List[RawBar], get_signals=None, max_bi_num=envs.get_max_bi_num())`

**Core Instance Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `symbol` | `str` | Instrument identifier, e.g. `"000001"` |
| `freq` | `Freq` | Timeframe enum (`Freq.D`, `Freq.F1`, etc.) |
| `bars_raw` | `List[RawBar]` | Original input bars (trimmed to match `bi_list` window) |
| `bars_ubi` | `List[NewBar]` | No-inclusion bars for the current unfinished stroke |
| `bi_list` | `List[BI]` | Identified strokes, limited to `max_bi_num` |
| `signals` | `dict` or `None` | Output of `get_signals(c=self)`; `None` initially; `OrderedDict()` when no `get_signals` (Python) |
| `cache` | `OrderedDict` | Shared cache dict for signal function intermediate results |
| `max_bi_num` | `int` | Maximum number of strokes to retain in memory |

**Key Properties:**

| Property | Returns | Description |
|----------|---------|-------------|
| `ubi` | `dict` or `None` | Unfinished stroke: keys `direction`, `high`, `low`, `high_bar`, `low_bar`, `bars`, `raw_bars`, `fxs`, `fx_a` |
| `ubi_fxs` | `List[FX]` | Fractals within `bars_ubi` |
| `fx_list` | `List[FX]` | All fractals from `bi_list` plus `bars_ubi` |
| `finished_bis` | `List[BI]` | All complete strokes (excludes last if fewer than 5 bars remain in `bars_ubi`) |
| `last_bi_extend` | `bool` | `True` if the last stroke is being extended past its endpoint |

The test suite validates post-construction state:

```python
# test/test_analyze.py:60-90
c = CZSC(bars)
assert c.symbol == "000001"
assert c.freq == Freq.D
assert len(c.bars_raw) > 0
assert len(c.bars_ubi) > 0
assert len(c.bi_list) > 0
# signals is None (Rust) or empty OrderedDict (Python) when no get_signals provided
assert c.signals is None or isinstance(c.signals, dict)
```

Sources: [czsc/py/analyze.py:179-207](), [test/test_analyze.py:60-90]()

### UBI (Unfinished BI) Properties

The `ubi` property gives a snapshot of the stroke currently being formed in `bars_ubi`. It returns `None` if no prior completed stroke exists.

```python
ubi = c.ubi
assert 'direction' in ubi       # Direction enum (Up or Down)
assert 'high_bar' in ubi        # RawBar at the highest price
assert 'low_bar' in ubi         # RawBar at the lowest price
assert isinstance(ubi['direction'], Direction)
```

Sources: [czsc/py/analyze.py:392-416](), [test/test_analyze.py:81-90]()

## Integration with Multi-Frequency Analysis

The Core Analysis Engine processes each timeframe independently. Higher-level components coordinate multiple CZSC instances for multi-level analysis.

```mermaid
graph LR
    subgraph "BarGenerator Coordination"
        BaseFreq["Base Frequency<br/>e.g., 1-minute bars"]
        Resample["Resample Logic"]
        F1["1-min bars"]
        F5["5-min bars"]
        F15["15-min bars"]
        D["Daily bars"]
    end
    
    subgraph "Independent CZSC Instances"
        CZSC1["CZSC freq=F1<br/>bars_ubi, bi_list"]
        CZSC5["CZSC freq=F5<br/>bars_ubi, bi_list"]
        CZSC15["CZSC freq=F15<br/>bars_ubi, bi_list"]
        CZSC_D["CZSC freq=D<br/>bars_ubi, bi_list"]
    end
    
    subgraph "Signal Aggregation Layer"
        CzscSignals["CzscSignals<br/>Multi-level signals dict"]
    end
    
    BaseFreq --> Resample
    Resample --> F1
    Resample --> F5
    Resample --> F15
    Resample --> D
    
    F1 --> CZSC1
    F5 --> CZSC5
    F15 --> CZSC15
    D --> CZSC_D
    
    CZSC1 --> CzscSignals
    CZSC5 --> CzscSignals
    CZSC15 --> CzscSignals
    CZSC_D --> CzscSignals
```

Each CZSC instance operates independently with its own `bars_ubi`, `fx_list`, and `bi_list`. The `CzscSignals` class (see [Multi-Frequency Signal Generation](#3.3)) aggregates signals across frequencies for multi-level decision-making.

For detailed information on:
- Multi-frequency coordination: [BarGenerator: Multi-Timeframe K-line Processing](#5.1)
- Signal aggregation: [Multi-Frequency Signal Generation](#3.3)
- Trading execution: [CzscTrader: Strategy Execution Engine](#5.2)

Sources: [test/test_analyze.py:14-43]()

## Analysis Lifecycle

The CZSC analysis follows an incremental update pattern, processing new bars as they arrive from the market in real-time or batch historical data during initialization.

### Initialization Phase

```mermaid
stateDiagram-v2
    [*] --> "format_standard_kline(df, freq)"
    "format_standard_kline(df, freq)" --> "Loop: CZSC.update(bar)"
    "Loop: CZSC.update(bar)" --> "remove_include → bars_ubi"
    "remove_include → bars_ubi" --> "__update_bi()"
    "__update_bi()" --> "check_fxs + check_bi → bi_list"
    "check_fxs + check_bi → bi_list" --> "Trim bi_list / bars_raw"
    "Trim bi_list / bars_raw" --> "get_signals(c) → signals"
    "get_signals(c) → signals" --> "Loop: CZSC.update(bar)"
    "Loop: CZSC.update(bar)" --> "CZSC ready"
    "CZSC ready" --> [*]
```

**Initialization Steps:**
1. Convert raw DataFrame to `RawBar` objects via `format_standard_kline`
2. For each `RawBar`, call `CZSC.update(bar)` which runs the full pipeline
3. `remove_include` builds `bars_ubi`; `__update_bi()` calls `check_fxs` then `check_bi` to update `bi_list`
4. After each update: trim `bi_list` to `max_bi_num`, trim `bars_raw` to match the window
5. If `get_signals` is provided, compute and store `signals`; otherwise `signals` is `OrderedDict()`

Sources: [czsc/py/analyze.py:179-207](), [czsc/py/analyze.py:254-301]()

### Update Phase

The `CZSC.update(bar)` method supports incremental processing. Each call:

1. Appends or replaces the last `RawBar` in `bars_raw` (handles bar updates within the same timestamp)
2. Runs `remove_include` on the affected bars to update `bars_ubi`
3. Calls `__update_bi()`, which runs `check_fxs` and `check_bi` on all of `bars_ubi`
4. Checks if the last completed stroke has been broken (new bar exceeds its high/low); if so, merges it back into `bars_ubi` and pops it from `bi_list`
5. Trims `bi_list` to `max_bi_num` and trims `bars_raw` accordingly
6. Calls `get_signals(c=self)` if provided

The incremental design avoids reprocessing history beyond the current `bars_ubi` window.

For implementation details, see [CZSC Object and Analysis Lifecycle](2.2).

Sources: [czsc/py/analyze.py:254-301]()

## Environment Configuration

The Core Analysis Engine behavior can be controlled through environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `CZSC_USE_PYTHON` | `1` | When set to `0`, attempts to use Rust implementation (rs_czsc) for performance-critical operations |
| `czsc_verbose` | Not set | Controls logging verbosity level |
| `czsc_min_bi_len` | Implementation-specific | Minimum length requirement for valid strokes (笔) |
| `czsc_max_bi_num` | Implementation-specific | Maximum number of strokes to retain in memory |

**Example:**
```bash
export CZSC_USE_PYTHON=0  # Enable Rust acceleration
export czsc_min_bi_len=7   # Require at least 7 bars per stroke
```

For Rust acceleration details and fallback behavior, see [Rust Acceleration with rs-czsc](#2.4).

For complete environment configuration, see [Environment Configuration](#13).

## Testing Patterns

The test suite in `test/test_analyze.py` demonstrates key usage patterns for the Core Analysis Engine.

### Basic CZSC Initialization and Validation

See [test/test_analyze.py:60-70]() for the canonical test:

```python
bars = format_standard_kline(df, freq=Freq.D)
c = CZSC(bars)

assert c.symbol == "000001"
assert c.freq == Freq.D
assert len(c.bars_raw) > 0
assert len(c.bars_ubi) > 0
assert len(c.bi_list) > 0
```

### Signals Behavior Without `get_signals`

See [test/test_analyze.py:72-78]():

```python
c = CZSC(bars)
# Python impl: signals = OrderedDict(); Rust impl: signals = None
assert c.signals is None or isinstance(c.signals, dict)
```

### UBI Properties Validation

See [test/test_analyze.py:81-90]():

```python
ubi = c.ubi
assert 'direction' in ubi
assert 'high_bar' in ubi
assert 'low_bar' in ubi
assert isinstance(ubi['direction'], Direction)
```

Sources: [test/test_analyze.py:60-90]()

## Performance Considerations

The Core Analysis Engine is the most performance-critical component in the CZSC system, as it runs on every market tick across multiple timeframes (typically 6+ frequencies). Key optimization strategies:

| Optimization | Implementation | Impact |
|--------------|----------------|---------|
| **Incremental Processing** | Only reprocess affected portions on updates | Reduces computation from O(n) to O(1) per update |
| **Rust Acceleration** | Optional rs_czsc module for compute-intensive operations | 10-100x speedup for large datasets |
| **State Caching** | Pre-calculated signals avoid redundant computation | Enables sub-millisecond signal lookups |
| **Bounded Lists** | `czsc_max_bi_num` limits memory usage | Prevents unbounded memory growth in long-running processes |

The dual Python/Rust implementation strategy (controlled by `CZSC_USE_PYTHON` environment variable) provides:
- **Fallback capability**: Pure Python when Rust bindings unavailable
- **Development flexibility**: Easy debugging with Python implementation
- **Production performance**: Significant speedup with Rust in production

For production deployment considerations and Rust compilation details, see [Rust Acceleration with rs-czsc](#2.4).

## Code Location Reference

| Component | File | Key Classes / Functions |
|-----------|------|------------------------|
| Public entry point | `czsc/core.py` | `CZSC`, `format_standard_kline`, `Direction`, `Freq` |
| Python analysis implementation | `czsc/py/analyze.py` | `CZSC`, `remove_include()`, `check_fx()`, `check_fxs()`, `check_bi()` |
| Data structure definitions | `czsc/py/objects.py` | `RawBar`, `NewBar`, `FX`, `BI`, `ZS`, `FakeBI`, `Signal`, `Event`, `Position` |
| Enum definitions | `czsc/py/enum.py` | `Mark`, `Direction`, `Freq`, `Operate` |
| Environment config | `czsc/envs.py` | `get_min_bi_len()`, `get_max_bi_num()`, `get_verbose()` |
| Unit tests | `test/test_analyze.py` | `test_czsc_basic`, `test_czsc_signals`, `test_czsc_ubi_properties` |

## Related Documentation

- **Data Structures**: Detailed specifications of RawBar, NewBar, FX, BI objects - [Data Structures: RawBar, NewBar, FX, BI](#2.1)
- **CZSC Lifecycle**: State management and update mechanisms - [CZSC Object and Analysis Lifecycle](#2.2)
- **Pattern Recognition**: Algorithm details for remove_include, check_fx, stroke construction - [Pattern Recognition Pipeline](#2.3)
- **Rust Acceleration**: Performance optimization with rs_czsc - [Rust Acceleration with rs-czsc](#2.4)
- **Bar Generation**: Multi-frequency aggregation - [BarGenerator: Multi-Timeframe K-line Processing](#5.1)
- **Signal System**: Using CZSC output for trading signals - [Signal Generation Framework](#3)
- **Strategy Execution**: Real-time trading with CzscTrader - [CzscTrader: Strategy Execution Engine](#5.2)
- **Chan Theory Foundations**: Theoretical background - [Chan Theory Foundations](#1.3)

---

Sources: [test/test_analyze.py:1-148]()

---

