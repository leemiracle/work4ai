<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/czsc · page 4 Signal-Event-Position Framework · fetched 2026-11-12 -->

# Signal-Event-Position Framework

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



This page gives an overview of the rule-based trading abstraction layer that sits between raw signal data and position management. It covers the three core abstractions — `Signal`, `Event`, and `Position` — along with the optimization facilities that operate on them.

- For how signals are *computed* from K-line data, see the [Signal Generation Framework](#3).
- For how positions are executed inside the trader engine, see [CzscTrader: Strategy Execution Engine](#5.2).
- For detailed API documentation of `Signal` and `Event`, see [Signal and Event Objects](#4.1).
- For `Position` lifecycle documentation, see [Position Management and Lifecycle](#4.2).
- For optimization tooling, see [Strategy Optimization Framework](#4.3).

---

## What This Layer Does

The Signal-Event-Position framework provides the vocabulary for expressing *when* to trade and *how* to hold a position. It is intentionally rule-based rather than predictive: a user declares logical conditions over computed signals, and the framework evaluates those conditions against live signal dictionaries to produce trading actions.

The three-layer hierarchy is:

| Layer | Class | Responsibility |
|-------|-------|----------------|
| Condition | `Signal` | Matches a single key-value pair in a signal dict |
| Rule | `Event` | Combines multiple `Signal` conditions with AND/OR/NOT logic |
| Lifecycle | `Position` | Owns a pair of `Event` sets for opening and exiting |

---

## Core Abstraction: Signal

A `Signal` represents a single named market condition. It is a pair of a *key* (identifying which indicator/pattern produced it) and a *value* (the specific outcome to match against).

**String format:**

```
{k1}_{k2}_{k3}_{v1}_{v2}_{v3}_{score}
```

- **Key**: `{k1}_{k2}_{k3}` — three underscore-separated identifiers, typically `{frequency}_{lookback}_{category}`.
- **Value**: `{v1}_{v2}_{v3}_{score}` — three label parts plus a numeric score in the range `[0, 100]`.
- The wildcard `任意` in any value part matches any observed value.

**Implementation:**

Signal has both Python and Rust implementations:
- Rust implementation: `rs_czsc.Signal` (performance-optimized)
- Python implementation: `czsc.py.Signal` (fallback)
- Both are re-exported via `czsc.core.Signal` ([czsc/__init__.py:16]())

**Construction modes:**

```python
# From key + value separately
s = Signal(key="1分钟_倒1_形态", value="类一买_七笔_基础型_3")

# From a combined signal string
s = Signal(signal="1分钟_倒1_形态_类一买_七笔_基础型_3")
```

See [test/test_objects.py:74-93]() for construction and wildcard behavior tests.

Sources: [czsc/__init__.py:16](), [test/test_objects.py:74-93]()

**Matching:**

`Signal.is_match(s: dict) -> bool` checks that the signal dict contains the signal's key and that the stored value matches (with wildcard support). See [test/test_objects.py:82-84]().

---

## Core Abstraction: Event

An `Event` wraps a set of `Signal` conditions into a logical rule and associates the rule with an `Operate` action.

**Boolean logic over Signal lists:**

| Attribute | Semantics |
|-----------|-----------|
| `signals_all` | All signals must match (AND) |
| `signals_any` | At least one signal must match (OR) |
| `signals_not` | No signal must match (NOT) |

`Event.is_match(s: dict) -> bool` evaluates all three lists against the signal dict and returns `True` only when the combined Boolean condition holds.

**`Operate` enum values:**

| Enum member | Value (str) | Meaning |
|-------------|-------------|---------|
| `Operate.LO` | `"开多"` | Long Open |
| `Operate.LE` | `"平多"` | Long Exit |
| `Operate.SO` | `"开空"` | Short Open |
| `Operate.SE` | `"平空"` | Short Exit |

See [test/test_objects.py:19-25]() for `Operate` tests and [test/test_objects.py:96-226]() for `Event` construction and matching tests.

**Serialization:**

`Event.dump()` returns a plain dict; `Event.load(dict)` reconstructs an `Event`. Signal strings in `signals_all`/`signals_any`/`signals_not` may be bare strings or `Signal` objects — `load` handles both.

```python
raw = {
    "name": "开多",
    "operate": "开多",
    "signals_all": [
        "1分钟_D1_涨跌停V230331_任意_任意_任意_0",
        "5分钟_D1#SMA#40MO10_BS辅助V230313_看多_任意_任意_0"
    ]
}
event = Event.load(raw)
```

See [test/test_objects.py:215-226]() for a `get_signals_config` usage example.

**Implementation location:**

Event is implemented in Python at `czsc.py.Event` and re-exported via `czsc.core.Event` ([czsc/__init__.py:16]()).

Sources: [test/test_objects.py:125-226](), [czsc/__init__.py:16]()

---

## Core Abstraction: Position

`Position` represents the full lifecycle of a single trade direction (long or short). It owns:

- A list of `Event` objects that trigger position *opening* (`opens`)
- A list of `Event` objects that trigger position *closing* (`exits`)
- A running record of open/closed trades stored in two DataFrames:
  - `holds`: Time-series of position state (dt, pos, price)
  - `pairs`: Completed trade pairs with entry/exit details
- Configuration parameters:
  - `name`: Position identifier
  - `symbol`: Trading symbol this position tracks
  - `T0`: Whether same-day entry/exit is allowed (default: False for T+1 rule)
  - `timeout`: Maximum holding period in bars (optional)
  - `stop_loss`: Stop-loss threshold as a fraction (optional)
  - `interval`: Minimum bars between re-entries (optional)

**Position States:**

| Field | Type | Description |
|-------|------|-------------|
| `pos` | int | Current position: 0 (flat), 1 (long), -1 (short) |
| `operates` | list | History of all `Operate` actions taken |
| `holds` | list[dict] | Time-series: `[{'dt': ..., 'pos': ..., 'price': ...}, ...]` |
| `pairs` | list[dict] | Closed trades: `[{'标的': ..., '开仓时间': ..., '平仓时间': ..., '持仓K线数': ..., ...}, ...]` |

At each bar, `CzscTrader` evaluates each `Position`'s open and exit events against the current signal dict to decide whether to enter, hold, or exit. The position automatically enforces:
- T+1 trading rules (no same-day exit unless `T0=True`)
- Timeout-based exits (position closes after `timeout` bars)
- Interval constraints (no re-entry within `interval` bars of previous exit)
- Stop-loss rules (position closes when cumulative loss exceeds `stop_loss`)

**Implementation location:**

Position is implemented at `czsc.core.Position` and re-exported via the main module ([czsc/__init__.py:16]()). See [Position Management and Lifecycle](#4.2) for detailed lifecycle mechanics.

Sources: [czsc/__init__.py:16](), [czsc/traders/weight_backtest.py:19-84]()

---

## Architectural Diagram

**Signal-Event-Position Framework: Layers and Code Entities**

```mermaid
flowchart TD
    subgraph SG["Signal Generation (czsc/signals/)"]
        SIGFN["signal functions\ne.g. cxt_bi_end_V230222"]
        SDICT["signals dict\n{key: value, ...}"]
        SIGFN --> SDICT
    end

    subgraph SEP["Signal-Event-Position Layer (czsc.core)"]
        SIG["Signal\n(rs_czsc / czsc.py)"]
        EV["Event\n(czsc.py.Event)"]
        OP["Operate enum\nLO/LE/SO/SE"]
        POS["Position\nopens/exits/holds/pairs"]

        SIG --> EV
        OP --> EV
        EV --> POS
    end

    subgraph EVAL["Evaluation Methods"]
        IM["Event.is_match"]
        SM["Signal.is_match"]
        EV --> IM
        SIG --> SM
    end

    subgraph OPT["Optimization (czsc/traders)"]
        OO["OpensOptimize"]
        XO["ExitsOptimize"]
        POS --> OO
        POS --> XO
    end

    SDICT --> IM
    POS --> TRADER["CzscTrader\nczsc/traders/advanced.py"]
    TRADER --> WEIGHT["Weight Generation\nget_ensemble_weight"]
```

Sources: [czsc/__init__.py:16-35](), [test/test_objects.py:1-227](), [czsc/traders/weight_backtest.py:19-84]()

---

## Signal Matching Logic

The following diagram shows exactly how `Signal.is_match` and `Event.is_match` behave for a given signal dict:

**Event Evaluation Flow**

```mermaid
flowchart TD
    SDICT["signals dict\n{key: value}"]

    subgraph EM["Event.is_match"]
        ALL["signals_all\nall must match"]
        ANY["signals_any\nat least one match"]
        NOT["signals_not\nnone must match"]
        AND["AND logic"]
    end

    subgraph SM["Signal.is_match"]
        CK["Check:\nsignals_dict[key] == value\nOR value part == 任意"]
    end

    SDICT --> CK
    CK --> ALL
    CK --> ANY
    CK --> NOT
    ALL --> AND
    ANY --> AND
    NOT --> AND
    AND --> RES["bool result"]
```

**Wildcard Behavior:**

The special value `任意` matches any observed value at that position. For example:
- `Signal("15分钟_倒0笔_长度_任意_其他_其他_0")` matches any value of `v1` (the primary value label)
- This allows pattern matching without specifying all value components

**Score Validation:**

The score component must be an integer in the range `[0, 100]`. Attempting to create a signal with `score=101` raises a `ValueError` ([test/test_objects.py:90-93]()).

Sources: [test/test_objects.py:74-213]()

---

## Signal String Format Reference

| Part | Position | Example | Meaning |
|------|----------|---------|---------|
| `k1` | 1st | `15分钟` | Frequency |
| `k2` | 2nd | `倒0笔` | Lookback window |
| `k3` | 3rd | `方向` | Category / indicator name |
| `v1` | 4th | `向上` | Primary value label |
| `v2` | 5th | `其他` | Secondary value label |
| `v3` | 6th | `其他` | Tertiary value label |
| `score` | 7th | `0` | Numeric score, range `[0, 100]` |

- `key` = `{k1}_{k2}_{k3}`
- `value` = `{v1}_{v2}_{v3}_{score}`
- Any of `v1`, `v2`, `v3` may be `任意` to wildcard-match any observed value at that position.
- A `score` of `101` raises a `ValueError` — valid scores are integers `0` through `100`.

See [test/test_objects.py:77-93]() for construction tests confirming this.

---

## Serialization and Configuration

`Event` objects can be serialized to plain Python dicts for storage in JSON configuration files or database records. The format is:

```python
{
    "name": "事件名称",          # optional, defaults to operate string
    "operate": "开多",           # Operate enum value as string
    "signals_all": ["..."],      # list of signal strings (optional)
    "signals_any": ["..."],      # list of signal strings (optional)
    "signals_not": ["..."],      # list of signal strings (optional)
}
```

**Signal Configuration Discovery:**

`Event.get_signals_config()` returns the signal function configurations required to compute all signals referenced by the event ([test/test_objects.py:226]()). This feeds into `SignalsParser` (documented in [Signal Configuration and Parsing](#3.3)) to auto-discover which signal functions need to be called.

**Example signal config extraction:**

```python
event = Event.load({
    "name": "开多",
    "operate": "开多",
    "signals_all": [
        "1分钟_D1_涨跌停V230331_任意_任意_任意_0",
        "1分钟_D0停顿分型_BE辅助V230106_看空_强_任意_0",
        "5分钟_D1#SMA#40MO10_BS辅助V230313_看多_任意_任意_0"
    ]
})
configs = event.get_signals_config()
assert len(configs) == 3  # Returns 3 signal function configs
```

This enables automatic signal dependency resolution when constructing trading strategies from configuration files.

Sources: [test/test_objects.py:119-226]()

---

## How This Framework Fits in the Larger System

```mermaid
flowchart LR
    BARS["RawBar / NewBar\nczsc.core"]
    CZSC["CZSC analysis\nczsc.core.CZSC"]
    SIGFN["Signal functions\nczsc/signals/"]
    SDICT["signals dict"]
    SEP["Signal/Event/Position\nczsc.core"]
    TRADER["CzscTrader\nczsc/traders/advanced.py"]
    ENS["get_ensemble_weight\nczsc/traders/weight_backtest.py"]
    BT["WeightBacktest\nrs_czsc"]
    OPT["OpensOptimize\nExitsOptimize\nczsc/traders/"]

    BARS --> CZSC --> SIGFN --> SDICT --> SEP --> TRADER --> ENS --> BT
    SEP --> OPT --> BT
```

- **Upstream**: Signal functions consume `CZSC` analysis results (fractals, pens, centers) and write key-value entries into a signal dict.
- **This layer**: `Signal` matches entries in that dict; `Event` combines matches into Boolean rules; `Position` uses rules to decide open/hold/exit.
- **Downstream**: `CzscTrader` manages multiple `Position` objects, evaluates them each bar, and outputs position states. These are combined via `get_ensemble_weight` (mean/max/min/vote) and fed to `WeightBacktest` for performance analysis.

**Ensemble Weight Combination:**

Multiple positions can be combined into a single weight signal using `get_ensemble_weight(trader, method)` ([czsc/traders/weight_backtest.py:19-84]()). This function:
- Extracts the `holds` DataFrame from each position
- Merges them by timestamp
- Applies an aggregation method: `"mean"`, `"max"`, `"min"`, `"vote"`, or a custom callable
- Returns a DataFrame with columns `['dt', 'symbol', 'weight', 'price']`

Example methods:
- `"mean"`: Average of all position weights
- `"vote"`: Sign of the sum (majority vote)
- `"max"`: Take the maximum weight across positions
- Custom: Pass a callable that receives `{position_name: pos_value}` and returns a weight

Sources: [czsc/__init__.py:16-35](), [czsc/traders/weight_backtest.py:19-84](), [test/test_objects.py:1-227]()

---

## Child Pages

| Page | Title | Covers |
|------|-------|--------|
| [4.1](#4.1) | Signal and Event Objects | Full API for `Signal`, `Event`, wildcard logic, `Operate`, `dump`/`load` |
| [4.2](#4.2) | Position Management and Lifecycle | `Position` class, open/exit logic, holds and pairs DataFrames |
| [4.3](#4.3) | Strategy Optimization Framework | `OpensOptimize`, `ExitsOptimize`, candidate iteration, backtest reports |

---

