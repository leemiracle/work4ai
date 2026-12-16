<!-- source: DeepWiki mcp.deepwiki.com · repo polakowo/vectorbt · page 3 Indicators · fetched 2026-11-12 -->

# Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vectorbt/indicators/__init__.py](vectorbt/indicators/__init__.py)
- [vectorbt/indicators/basic.py](vectorbt/indicators/basic.py)
- [vectorbt/indicators/factory.py](vectorbt/indicators/factory.py)
- [vectorbt/indicators/nb.py](vectorbt/indicators/nb.py)

</details>



This page is an overview of the vectorbt indicators subsystem: its architecture, the factory-based pattern for defining and running indicators, the built-in indicator classes, and the bridges to third-party technical analysis libraries. For deep technical detail on `IndicatorFactory` internals, see [IndicatorFactory System](#3.1). For the built-in indicators, see [Built-in Technical Indicators](#3.2). For third-party library integration, see [External Library Integration](#3.3). For writing your own indicators from scratch, see [Creating Custom Indicators](#10.1).

---

## Purpose

The indicator subsystem provides a uniform interface for defining, executing, and analyzing technical indicators across arbitrary combinations of inputs and parameters. The core design goal is to decouple indicator *logic* from the mechanics of broadcasting, parameter grid expansion, caching, and output labeling. Users write a calculation function; the factory handles everything else.

All public symbols are exported from `vectorbt/indicators/__init__.py` and are accessible as `vbt.MA`, `vbt.BBANDS`, `vbt.IndicatorFactory`, `vbt.talib()`, etc.

Sources: [vectorbt/indicators/__init__.py:1-32]()

---

## Module Structure

**Module layout diagram: indicators subsystem**

```mermaid
graph TD
    init["vectorbt/indicators/__init__.py\nPublic exports:\nMA MSTD BBANDS RSI STOCH MACD ATR OBV\nIndicatorFactory talib() pandas_ta() ta()"]
    factory["vectorbt/indicators/factory.py\nIndicatorFactory\nIndicatorBase\nrun_pipeline()"]
    basic["vectorbt/indicators/basic.py\nMA MSTD BBANDS RSI\nSTOCH MACD ATR OBV"]
    nb["vectorbt/indicators/nb.py\nNumba-compiled functions:\nma_nb mstd_nb rsi_*_nb\nstoch_*_nb macd_*_nb\natr_*_nb obv_custom_nb"]
    configs["vectorbt/indicators/configs.py\nflex_col_param_config\nflex_elem_param_config"]
    generic_nb["vectorbt/generic/nb.py\nrolling_mean_nb\newm_mean_nb etc."]
    dispatch["vectorbt/indicators/dispatch.py\nEngine dispatch for indicators"]

    init --> factory
    init --> basic
    basic --> factory
    basic --> nb
    basic --> dispatch
    factory --> configs
    nb --> generic_nb
```

Sources: [vectorbt/indicators/__init__.py:1-32](), [vectorbt/indicators/basic.py:1-70](), [vectorbt/indicators/nb.py:1-30]()

---

## The Factory Pattern

Every indicator in vectorbt, including the built-in ones, is produced by `IndicatorFactory` defined in [vectorbt/indicators/factory.py](). The factory accepts a *configuration* (input names, parameter names, output names, calculation function) and returns a fully-formed Python class.

**Factory instantiation flow**

```mermaid
flowchart LR
    A["IndicatorFactory(...)"] --> B["from_apply_func(apply_func_nb, ...)\nor from_custom_func(custom_func, ...)"]
    B --> C["Generated class\ne.g. MA BBANDS RSI"]
    C --> D["MyInd.run(...)\nor MyInd.run_combs(...)"]
    D --> E["run_pipeline()"]
    E --> F["broadcast inputs/params\ncache_func\napply per param\nconcatenate outputs"]
    F --> G["IndicatorBase instance\n.ma .rsi .upper etc."]
```

Sources: [vectorbt/indicators/factory.py:1-176]()

The two main factory entry points:

| Method | Use case |
|---|---|
| `from_apply_func(apply_func_nb, ...)` | Numba-compiled or plain Python function called once per parameter combination |
| `from_custom_func(custom_func, ...)` | Full control: receives all parameter combinations at once |

A third class method, `from_talib` / `from_pandas_ta` / `from_ta`, wraps external library functions automatically. These are exposed as `vbt.talib()`, `vbt.pandas_ta()`, and `vbt.ta()` via [vectorbt/indicators/__init__.py:14-26]().

---

## Built-in Indicators

All built-in indicators are defined in [vectorbt/indicators/basic.py]() and their Numba kernels live in [vectorbt/indicators/nb.py](). The pattern is identical for each: create an `IndicatorFactory` instance, call `from_apply_func` or `from_custom_func`, then subclass the result to attach a `plot()` method and docstring.

**Built-in indicator class map**

```mermaid
graph LR
    MA["MA\nclose -> ma\nparams: window ewm\ncache: ma_cache_nb\napply: ma_apply_nb"]
    MSTD["MSTD\nclose -> mstd\nparams: window ewm\ncache: mstd_cache_nb\napply: mstd_apply_nb"]
    BBANDS["BBANDS\nclose -> middle upper lower\n+percent_b bandwidth\nparams: window ewm alpha\ncache: bb_cache_nb\napply: bb_apply_nb"]
    RSI["RSI\nclose -> rsi\nparams: window ewm\ncache: rsi_cache_nb\napply: rsi_apply_nb"]
    STOCH["STOCH\nhigh low close -> percent_k percent_d\nparams: k_window d_window d_ewm\ncache: stoch_cache_nb\napply: stoch_apply_nb"]
    MACD["MACD\nclose -> macd signal\n+hist\nparams: fast_window slow_window signal_window macd_ewm signal_ewm\ncache: macd_cache_nb\napply: macd_apply_nb"]
    ATR["ATR\nhigh low close -> tr atr\nparams: window ewm\ncache: atr_cache_nb\napply: atr_apply_nb"]
    OBV["OBV\nclose volume -> obv\nno params\ncustom: obv_custom_nb"]
```

Sources: [vectorbt/indicators/basic.py:76-807](), [vectorbt/indicators/nb.py:23-214]()

### Summary table

| Class | Inputs | Parameters | Outputs | Notes |
|---|---|---|---|---|
| `MA` | `close` | `window`, `ewm` | `ma` | SMA or EMA via `ewm` flag |
| `MSTD` | `close` | `window`, `ewm` | `mstd` | Rolling or EW std deviation |
| `BBANDS` | `close` | `window`, `ewm`, `alpha` | `middle`, `upper`, `lower` | Also exposes `percent_b`, `bandwidth` as lazy props |
| `RSI` | `close` | `window`, `ewm` | `rsi` | Default window=14 |
| `STOCH` | `high`, `low`, `close` | `k_window`, `d_window`, `d_ewm` | `percent_k`, `percent_d` | Default k=14, d=3 |
| `MACD` | `close` | `fast_window`, `slow_window`, `signal_window`, `macd_ewm`, `signal_ewm` | `macd`, `signal` | Also exposes `hist` as lazy prop |
| `ATR` | `high`, `low`, `close` | `window`, `ewm` | `tr`, `atr` | Default ewm=True |
| `OBV` | `close`, `volume` | *(none)* | `obv` | Uses `from_custom_func` |

Sources: [vectorbt/indicators/basic.py:76-807]()

### Caching in built-in indicators

Each indicator with a `window` parameter uses a separate `cache_func` that pre-computes all unique (window, ewm) combinations before the per-parameter `apply_func` runs. This prevents redundant computation when scanning many parameter values.

For example, `MA` uses `ma_cache_nb` which iterates the full list of window/ewm combos and stores results keyed by `hash((window, ewm))`. The apply function `ma_apply_nb` then simply looks up the cached result.

Sources: [vectorbt/indicators/nb.py:40-65]()

---

## Running an Indicator

Once a factory-built class exists, there are two run methods.

### `run()`

Runs the indicator for all supplied parameter combinations. Inputs are broadcast to a common shape; parameters are broadcast to a common count.

```
fast_ma = vbt.MA.run(price, window=10)
slow_ma = vbt.MA.run(price, window=50)
```

Passing a list to any parameter produces multiple output columns, one per value:

```
ma = vbt.MA.run(price, window=[10, 20, 50])
```

The output `ma.ma` will be a DataFrame with a multi-level column index encoding the parameter values. Each built-in indicator's output property mirrors its `output_names` entry.

### `run_combs()`

Generates all *r*-combinations of parameters and returns multiple indicator instances. These can be compared directly (e.g. for crossover signals). Uses `run_unique=True` internally so that each unique parameter value is computed only once.

```
fast, slow = vbt.MA.run_combs(price, window=np.arange(2, 101), r=2,
                               short_names=["fast", "slow"])
entries = fast.ma_crossed_above(slow.ma)
```

Sources: [vectorbt/indicators/factory.py:123-170]()

---

## Signal Generation from Outputs

For each name in `input_names`, `output_names`, `in_output_names`, and `custom_output_props`, the factory generates comparison and crossover helper methods automatically. The exact set of methods depends on the `dtype` declared in `attr_settings`.

| dtype | Generated methods |
|---|---|
| `np.float64` | `{name}_above`, `{name}_below`, `{name}_equal`, `{name}_stats` |
| `np.bool_` | `{name}_and`, `{name}_or`, `{name}_xor`, `{name}_stats` |
| Enum (namedtuple) | `{name}_readable`, `{name}_stats` |

Crossover methods like `{name}_crossed_above` and `{name}_crossed_below` are also generated for float outputs, using vectorbt's signal utilities internally.

```
entries = fast_ma.ma_crossed_above(slow_ma)
exits  = fast_ma.ma_crossed_below(slow_ma)
```

Sources: [vectorbt/indicators/factory.py:987-1060]()

---

## Indexing

Every indicator instance supports pandas-style indexing for selecting a specific parameter and column subset:

```
ma = vbt.MA.run(price, [2, 3])
ma[(2, 'b')]        # single column by (window, asset)
ma.window_loc[2]    # all columns for window=2
```

This works because the indicator class inherits from `IndicatorBase`, which uses `ArrayWrapper` for index and column management and attaches `{param}_loc` indexers via `build_param_indexer`.

Sources: [vectorbt/indicators/factory.py:1063-1090]()

---

## Third-party Library Shortcuts

The three factory class methods for wrapping external libraries are also available as module-level shortcuts:

| Shortcut | Factory method | Library |
|---|---|---|
| `vbt.talib("BBANDS")` | `IndicatorFactory.from_talib` | TA-Lib |
| `vbt.pandas_ta("bbands")` | `IndicatorFactory.from_pandas_ta` | pandas-ta |
| `vbt.ta("BollingerBands")` | `IndicatorFactory.from_ta` | ta |

Each of these returns a fully-formed indicator class with the same `.run()` interface, parameter broadcasting, and output properties as any native vectorbt indicator.

Sources: [vectorbt/indicators/__init__.py:14-26]()

---

## Integration with the Broader System

**How indicators fit into a strategy pipeline**

```mermaid
flowchart TD
    data["YFData / CCXTData\n.get('Close') etc."]
    ind["IndicatorFactory-built class\ne.g. MA BBANDS RSI"]
    signals["SignalsAccessor\nentries exits\nvia _crossed_above etc."]
    portfolio["Portfolio.from_signals()\n.stats() .plot()"]

    data -->|"price Series/DataFrame"| ind
    ind -->|"output arrays\n.ma .rsi .upper etc."| signals
    signals --> portfolio
```

The indicator outputs are plain pandas DataFrames (wrapped by `ArrayWrapper`), so they integrate directly with the `.vbt` accessor and any pandas operation. Parameter-level column indices from the indicator are preserved throughout the portfolio simulation and appear in `stats()` output.

Sources: [vectorbt/indicators/factory.py:1-30](), [vectorbt/indicators/basic.py:1-25](), [vectorbt/indicators/__init__.py:1-7]()

---

