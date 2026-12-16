<!-- source: DeepWiki mcp.deepwiki.com · repo polakowo/vectorbt · page 4 Signals · fetched 2026-11-12 -->

# Signals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_signals.py](tests/test_signals.py)
- [vectorbt/returns/nb.py](vectorbt/returns/nb.py)
- [vectorbt/signals/__init__.py](vectorbt/signals/__init__.py)
- [vectorbt/signals/accessors.py](vectorbt/signals/accessors.py)
- [vectorbt/signals/nb.py](vectorbt/signals/nb.py)

</details>



## Purpose and Scope

This page provides an overview of the signal generation, filtering, and ranking systems in vectorbt. Signals are boolean arrays that indicate when specific trading events should occur, most commonly entry and exit points for trades. The signals system provides tools to generate, clean, filter, rank, and analyze these boolean arrays.

For detailed usage of signal generation and processing methods, see [Signal Generation and Processing](#4.1). For stop-based exit signal generation, see [Stop-Based Exit Signals](#4.2). For creating custom signal generators using `SignalFactory`, see [SignalFactory and Generators](#4.3). For information about how signals are used in portfolio backtesting, see page 5.

Sources: [vectorbt/signals/accessors.py:1-192](), [vectorbt/signals/__init__.py:1-37]()

## Core Concepts

### Signal Arrays

Signals in vectorbt are represented as boolean pandas Series or DataFrames where `True` indicates a signal is present at that index. The system distinguishes between:

- **Entry signals**: Indicate when to enter a position (buy for long, sell for short)
- **Exit signals**: Indicate when to exit a position (sell for long, buy for short)
- **Generic signals**: Any boolean series used for analysis or filtering

All signal arrays must have dtype `np.bool_` and are processed using Numba-compiled functions for performance.

### Entry-Exit Pairs

Many signal operations work with entry-exit pairs, where each entry signal should be followed by an exit signal before the next entry. The `clean()` method enforces this constraint by removing redundant signals.

Sources: [vectorbt/signals/accessors.py:430-463](), [vectorbt/signals/nb.py:255-291]()

## System Architecture

**Diagram: Module and Class Layout of vectorbt.signals**

```mermaid
graph TB
    subgraph "signals/accessors.py"
        SignalsAccessor["SignalsAccessor"]
        SignalsSRAccessor["SignalsSRAccessor"]
        SignalsDFAccessor["SignalsDFAccessor"]
        SignalsSRAccessor --> SignalsAccessor
        SignalsDFAccessor --> SignalsAccessor
    end

    subgraph "Accessor Entry Points"
        SeriesVBT["pd.Series.vbt.signals"]
        DataFrameVBT["pd.DataFrame.vbt.signals"]
        SeriesVBT --> SignalsSRAccessor
        DataFrameVBT --> SignalsDFAccessor
    end

    subgraph "signals/nb.py — Numba Core"
        generate_nb["generate_nb()"]
        generate_ex_nb["generate_ex_nb()"]
        generate_enex_nb["generate_enex_nb()"]
        clean_enex_nb["clean_enex_nb()"]
        stop_choice_nb["stop_choice_nb()"]
        ohlc_stop_choice_nb["ohlc_stop_choice_nb()"]
        pos_rank_nb["pos_rank_nb()"]
    end

    subgraph "SignalsAccessor Methods"
        generate["generate()"]
        generate_both["generate_both()"]
        generate_exits["generate_exits()"]
        generate_random["generate_random()"]
        generate_stop_exits["generate_stop_exits()"]
        generate_ohlc_stop_exits["generate_ohlc_stop_exits()"]
        clean["clean()"]
        pos_rank["pos_rank()"]
        map_reduce_between["map_reduce_between()"]
    end

    SignalsAccessor --> generate
    SignalsAccessor --> generate_both
    SignalsAccessor --> generate_exits
    SignalsAccessor --> generate_random
    SignalsAccessor --> generate_stop_exits
    SignalsAccessor --> generate_ohlc_stop_exits
    SignalsAccessor --> clean
    SignalsAccessor --> pos_rank
    SignalsAccessor --> map_reduce_between

    generate --> generate_nb
    generate_both --> generate_enex_nb
    generate_exits --> generate_ex_nb
    clean --> clean_enex_nb
    generate_stop_exits --> stop_choice_nb
    generate_ohlc_stop_exits --> ohlc_stop_choice_nb
    pos_rank --> pos_rank_nb

    subgraph "signals/factory.py + generators.py"
        SignalFactory["SignalFactory"]
        RAND["RAND"]
        STX["STX / STCX"]
        OHLCSTX["OHLCSTX / OHLCSTCX"]
        SignalFactory --> RAND
        SignalFactory --> STX
        SignalFactory --> OHLCSTX
    end
```

The signal system is organized in layers:
1. **Entry points**: `.vbt.signals` accessor on `pd.Series` and `pd.DataFrame`
2. **Accessor layer**: `SignalsAccessor` (and `SignalsSRAccessor`, `SignalsDFAccessor`) in [vectorbt/signals/accessors.py]()
3. **Numba core**: Performance-critical functions in [vectorbt/signals/nb.py](), compiled with `@njit`
4. **Pre-built generators**: `SignalFactory`-created generators exported from [vectorbt/signals/generators.py]()

Sources: [vectorbt/signals/accessors.py:218-237](), [vectorbt/signals/__init__.py:6-20](), [vectorbt/signals/nb.py:38-90]()

## Main Components

### SignalsAccessor

The `SignalsAccessor` class extends `GenericAccessor` and provides the main interface for working with signals. It is accessible via the `.vbt.signals` namespace on pandas Series and DataFrames.

**Key characteristics:**
- Requires input arrays to have dtype `np.bool_`
- Does not utilize caching (signals are typically generated on-demand)
- Supports grouping only for methods that accept the `group_by` argument
- Provides both instance methods (operating on existing signals) and class methods (generating new signals)

For details, see [Signal Generation and Processing](#4.1).

Sources: [vectorbt/signals/accessors.py:218-237]()

### Choice Functions

Choice functions are the core building blocks for custom signal generation. They are Numba-compiled functions with the signature:

```python
@njit
def choice_func_nb(from_i: int, to_i: int, col: int, *args) -> np.ndarray:
    # Return array of indices in range [Signal Generation and Processing](#4.1).

Sources: [vectorbt/signals/nb.py:42-90](), [vectorbt/signals/accessors.py:261-301]()

### Signal Generation Functions

**Diagram: Accessor Methods mapped to Numba Functions and choice_func_nb interface**

```mermaid
graph LR
    subgraph "accessors.py — Public API"
        gen["generate()"]
        genBoth["generate_both()"]
        genExits["generate_exits()"]
    end

    subgraph "nb.py — Core Loop"
        generate_nb["generate_nb()"]
        generate_enex_nb["generate_enex_nb()"]
        generate_ex_nb["generate_ex_nb()"]
    end

    subgraph "nb.py — choice_func_nb implementations"
        custom["custom choice_func_nb"]
        rand_choice_nb["rand_choice_nb()"]
        stop_choice_nb["stop_choice_nb()"]
        ohlc_stop_choice_nb["ohlc_stop_choice_nb()"]
    end

    gen --> generate_nb
    genBoth --> generate_enex_nb
    genExits --> generate_ex_nb

    generate_nb -->|"calls per column"| custom
    generate_enex_nb -->|"calls per column"| custom
    generate_ex_nb -->|"calls per entry"| custom
    generate_nb --> rand_choice_nb
    generate_ex_nb --> rand_choice_nb
    generate_ex_nb --> stop_choice_nb
    generate_ex_nb --> ohlc_stop_choice_nb
```

The generation system provides three main patterns:
- **Single signal generation**: `generate()` calls a `choice_func_nb` once per column over the full row range
- **Entry-exit generation**: `generate_both()` alternates between entry and exit `choice_func_nb` calls per column
- **Exit-only generation**: `generate_exits()` calls an exit `choice_func_nb` once per entry signal

For details, see [Signal Generation and Processing](#4.1).

Sources: [vectorbt/signals/accessors.py:260-427](), [vectorbt/signals/nb.py:38-250]()

## Signal Generation Workflow

**Diagram: Signal Generation and Post-Processing Pipeline**

```mermaid
graph TB
    subgraph "Entry Points"
        Custom["Custom choice_func_nb"]
        Random["generate_random() / generate_random_both()"]
        Stop["generate_stop_exits()"]
        OHLC["generate_ohlc_stop_exits()"]
        Factory["SignalFactory-built generators"]
    end

    subgraph "Core nb.py Loop"
        NBLoop["Numba column loop"]
        ChoiceCall["call choice_func_nb(from_i, to_i, col, *args)"]
        SetSignals["set out[idxs, col] = True"]
    end

    Custom --> NBLoop
    Random --> NBLoop
    Stop --> NBLoop
    OHLC --> NBLoop
    Factory --> NBLoop

    NBLoop --> ChoiceCall
    ChoiceCall --> SetSignals

    subgraph "Post-Processing — accessors.py"
        RawBool["Raw np.bool_ 2D array"]
        CleanOp["clean() — clean_enex_nb()"]
        FilterOp["first() — pick first True per partition"]
        RankOp["pos_rank() — pos_rank_nb()"]
        WrapOp["ArrayWrapper.wrap() — returns pd.Series/DataFrame"]
    end

    SetSignals --> RawBool
    RawBool --> CleanOp
    RawBool --> FilterOp
    RawBool --> RankOp
    RawBool --> WrapOp
    CleanOp --> WrapOp
    FilterOp --> WrapOp
    RankOp --> WrapOp
```

Sources: [vectorbt/signals/accessors.py:260-1042](), [vectorbt/signals/nb.py:38-692]()

## Random Signal Generation

Random signal generation is useful for testing, benchmarking, and statistical validation. The system provides multiple approaches:

| Method | Description | Key Parameters |
|--------|-------------|----------------|
| `generate_random()` | Generate n random signals or signals by probability | `n` (count) or `prob` (probability) |
| `generate_random_both()` | Generate random entry-exit pairs | `n`, `entry_prob`, `exit_prob`, `entry_wait`, `exit_wait` |
| `generate_random_exits()` | Generate random exits after entries | `prob`, `wait`, `until_next`, `skip_until_exit` |

**Example pattern:**
```python
# Generate 3 random signals
signals = pd.DataFrame.vbt.signals.generate_random((100, 5), n=3, seed=42)

# Generate entry-exit pairs with 50% entry probability
entries, exits = pd.DataFrame.vbt.signals.generate_random_both(
    (100, 5), entry_prob=0.5, exit_prob=1.0, seed=42
)
```

For details, see [Signal Generation and Processing](#4.1).

Sources: [vectorbt/signals/accessors.py:466-634](), [vectorbt/signals/nb.py:297-549]()

## Stop-based Signal Generation

Stop-based signals automatically generate exits when price hits stop loss or take profit levels.

### Basic Stop Signals

`generate_stop_exits()` generates exits based on a single time series and stop level:

- **Stop loss**: Negative stop value (e.g., `-0.1` for 10% stop loss)
- **Take profit**: Positive stop value (e.g., `0.1` for 10% take profit)
- **Trailing**: Set `trailing=True` to use trailing stop

For details, see [Stop-Based Exit Signals](#4.2).

Sources: [vectorbt/signals/accessors.py:694-787](), [vectorbt/signals/nb.py:554-720]()

### OHLC Stop Signals

`generate_ohlc_stop_exits()` uses OHLC price data for more accurate intraday stop detection:

- Checks high/low prices within each bar
- Can combine stop loss and take profit simultaneously
- Tracks stop price and stop type (via `out_dict`)
- Supports `sl_stop`, `sl_trail`, `tp_stop`, and `reverse` parameters

**Key feature:** When both SL and TP are set, assumes SL triggers before TP (pessimistic assumption due to lack of intraday data).

For details, see [Stop-Based Exit Signals](#4.2).

Sources: [vectorbt/signals/accessors.py:789-1042](), [vectorbt/signals/nb.py:722-1029]()

## Signal Cleaning and Filtering

### Cleaning Entry-Exit Pairs

The `clean()` method ensures valid entry-exit sequences:

```python
# Single array: keep only first signal in each partition
cleaned = signals.vbt.signals.clean()

# Two arrays: ensure alternating entry-exit pattern
clean_entries, clean_exits = entries.vbt.signals.clean(exits)
```

With `entry_first=True` (default), the first signal must be an entry. Set `entry_first=False` to allow exits before first entry.

For details, see [Signal Generation and Processing](#4.1).

Sources: [vectorbt/signals/accessors.py:430-463](), [vectorbt/signals/nb.py:255-291]()

### Wait Parameters

Many generation methods support `wait` parameters to enforce minimum spacing between signals:

- `wait=0`: Signals can occur on the same bar (entry and exit together)
- `wait=1`: Requires at least one bar between signals (default for most methods)
- `entry_wait`, `exit_wait`: Separate wait times for entries and exits

Sources: [vectorbt/signals/nb.py:94-249]()

### Until Next and Skip Until Exit

When generating exits, these parameters control behavior:

- **`until_next=True`** (default): Only generate exits up to the next entry signal
- **`until_next=False`**: Allow exits beyond the next entry (may create ambiguity)
- **`skip_until_exit=True`**: Skip processing entries until an exit occurs (requires `until_next=False`)

Sources: [vectorbt/signals/nb.py:94-154]()

## Range and Partition Analysis

Signals can be converted to `Ranges` record objects for analysis of signal timing and spacing.

**Diagram: Signal Array to Ranges Object pipeline**

```mermaid
graph LR
    BoolArr["np.bool_ array\n(pd.Series/DataFrame)"]

    subgraph "SignalsAccessor — accessors.py"
        map_reduce_between["map_reduce_between()"]
        partition_ranges["partition_ranges()"]
        between_partition_ranges["between_partition_ranges()"]
    end

    BoolArr --> map_reduce_between
    BoolArr --> partition_ranges
    BoolArr --> between_partition_ranges

    subgraph "generic/ranges.py"
        Ranges["Ranges\n(Records subclass)"]
        duration["Ranges.duration"]
        coverage["Ranges.coverage"]
        stats["Ranges.stats()"]
    end

    map_reduce_between --> Ranges
    partition_ranges --> Ranges
    between_partition_ranges --> Ranges
    Ranges --> duration
    Ranges --> coverage
    Ranges --> stats
```

**Range types:**
- **`map_reduce_between()`**: Distance from each signal to the next signal of the same array (or `other` array)
- **`partition_ranges()`**: Continuous sequences of `True` values (partitions)
- **`between_partition_ranges()`**: Gaps between partitions

For details, see [Signal Generation and Processing](#4.1).

Sources: [vectorbt/signals/accessors.py:1046-1188]()

## Signal Ranking

The ranking system assigns numeric ranks to signals based on position or custom logic:

| Method | Description | Output |
|--------|-------------|--------|
| `pos_rank()` | Rank by position within partition | 0, 1, 2, ... within each partition |
| `part_pos_rank()` | Rank partitions by position | 0 for first partition, 1 for second, etc. |
| `rank()` | Custom ranking via `rank_func_nb` | User-defined ranks |

**Key parameters:**
- `reset_by`: Boolean array indicating where to reset ranking
- `after_false`: Ignore first partition if no False value precedes it
- `allow_gaps`: For `pos_rank()`, whether gaps reset the counter

For details, see [Signal Generation and Processing](#4.1).

Sources: [vectorbt/signals/accessors.py:1268-1394](), [vectorbt/signals/nb.py:1162-1220]()

## Pre-built Signal Generators

The `vectorbt.signals` module exports pre-configured signal generators created using `SignalFactory`:

| Generator | Description |
|-----------|-------------|
| `RAND` | Random signals with fixed count |
| `RANDX` | Random exits after entries |
| `RANDNX` | Random entry-exit pairs |
| `RPROB` | Random signals by probability |
| `RPROBX` | Random exits by probability |
| `RPROBCX` | Random entry-exit pairs by probability (chain) |
| `RPROBNX` | Random entry-exit pairs by probability |
| `STX` | Stop exits |
| `STCX` | Stop exits (chain mode) |
| `OHLCSTX` | OHLC stop exits |
| `OHLCSTCX` | OHLC stop exits (chain mode) |

These generators can be used directly or customized via `SignalFactory`. For details on creating custom generators, see [SignalFactory and Generators](#4.3).

Sources: [vectorbt/signals/__init__.py:8-20](), [vectorbt/signals/generators.py]()

## Integration with Portfolio System

Signals are primarily used to drive portfolio backtesting:

1. **Generate entry/exit signals** using any of the methods described above
2. **Pass to Portfolio.from_signals()** to simulate trading based on those signals
3. **Analyze results** using the portfolio's statistics and metrics

The portfolio system handles:
- Order execution at signal points
- Cash and position management
- Slippage and fees
- Stop loss and take profit (can also be integrated directly into signal generation)

For detailed information on portfolio simulation, see page 5.

Sources: [vectorbt/signals/accessors.py:1-192]()

## Statistics and Plotting

`SignalsAccessor` inherits statistics and plotting capabilities from `GenericAccessor`:

**Available statistics:**
- Total signal count and rate
- First/last signal index
- Normalized average index position
- Distance between signals (min, max, mean, std)
- Partition statistics (count, length, distance)
- Overlapping signals (when comparing two signal arrays)

**Usage:**
```python
# Get statistics for a signal column
stats = signals.vbt.signals.stats(column='a')

# Compare with another signal array
stats = signals.vbt.signals.stats(column='a', settings=dict(other=other_signals))

# Get plots
plots = signals.vbt.signals.plots()
```

Statistics can be configured to return timedelta or numeric duration values via the `to_timedelta` setting.

Sources: [vectorbt/signals/accessors.py:65-192]()

## Performance Considerations

### Numba Compilation

All core signal operations are implemented as Numba-compiled functions in [vectorbt/signals/nb.py](). This provides:
- Near-C performance for signal generation loops
- Efficient memory usage (in-place operations where possible)
- Thread-safe parallel execution (when appropriate)

Sources: [vectorbt/signals/nb.py:1-36]()

### Broadcasting

Signal generation methods support broadcasting of parameters:
- Stop values can be per-frame, per-column, per-row, or per-element
- Probability values can vary by position
- Parameters automatically broadcast to match the signal array shape

This enables efficient parameter sweeps without explicit loops.

Sources: [vectorbt/signals/accessors.py:750-787](), [vectorbt/signals/nb.py:566-691]()

### Memory Efficiency

- Boolean arrays use minimal memory (1 bit per element in theory, 1 byte in NumPy)
- Numba functions use pre-allocated temporary arrays (passed via `temp_idx_arr`)
- Range records use structured arrays for efficient storage

Sources: [vectorbt/signals/nb.py:298-411]()

---

