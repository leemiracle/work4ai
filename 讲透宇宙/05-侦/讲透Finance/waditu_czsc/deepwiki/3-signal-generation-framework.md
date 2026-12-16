<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/czsc · page 3 Signal Generation Framework · fetched 2026-11-12 -->

# Signal Generation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [czsc/__init__.py](czsc/__init__.py)
- [czsc/signals/__init__.py](czsc/signals/__init__.py)
- [czsc/signals/bar.py](czsc/signals/bar.py)
- [czsc/signals/cxt.py](czsc/signals/cxt.py)
- [czsc/signals/jcc.py](czsc/signals/jcc.py)
- [czsc/signals/pos.py](czsc/signals/pos.py)
- [czsc/signals/tas.py](czsc/signals/tas.py)
- [czsc/traders/rwc.py](czsc/traders/rwc.py)
- [czsc/traders/weight_backtest.py](czsc/traders/weight_backtest.py)
- [czsc/utils/__init__.py](czsc/utils/__init__.py)
- [czsc/utils/cross.py](czsc/utils/cross.py)
- [examples/signals_dev/signal_match.py](examples/signals_dev/signal_match.py)
- [test/test_utils.py](test/test_utils.py)

</details>



## Purpose and Scope

The Signal Generation Framework is the core analytical engine in CZSC that transforms market data and technical patterns into structured trading signals. This framework encompasses 300+ signal functions organized into categories (bar_*, cxt_*, tas_*, pos_*), a technical indicator caching system, signal configuration parsing, and multi-frequency signal generation utilities. The framework provides a standardized interface for signal definition, computation, and retrieval across all trading strategies.

For information about how signals are used in trading strategies, see [Signal-Event-Position Framework](#4). For performance analysis of signal-based strategies, see [Backtesting and Performance Analysis](#6).

## Signal Function Categories

The signal generation framework organizes functions into six primary categories based on their analytical focus:

| Category | Prefix | Count | Purpose | Example Functions |
|----------|--------|-------|---------|-------------------|
| K-line Patterns | `bar_*` | 40+ | Basic candlestick pattern recognition and price/volume analysis | `bar_accelerate_V221110`, `bar_zdt_V230331`, `bar_triple_V230506` |
| Chan Theory Patterns | `cxt_*` | 50+ | Chan theory structure identification (fractals, pens, centers) | `cxt_first_buy_V221126`, `cxt_bi_end_V230222`, `cxt_second_bs_V230320` |
| Technical Indicators | `tas_*` | 80+ | TA-Lib and custom technical indicator signals | `tas_macd_base_V221028`, `tas_ma_base_V221101`, `tas_boll_vt_V230212` |
| Position Management | `pos_*` | 20+ | Post-entry position tracking and exit signals | `pos_fx_stop_V230414`, `pos_holds_V230414`, `pos_fix_exit_V230624` |
| Japanese Candlesticks | `jcc_*` | 20+ | Classical Japanese candlestick pattern recognition | `jcc_san_xing_xian_V221023`, `jcc_three_crow_V221108` |
| Volume Analysis | `vol_*` | 10+ | Volume-based pattern identification | `vol_single_ma_V230214`, `vol_ti_suo_V221216` |

```mermaid
graph TB
    subgraph SignalCategories["Signal Function Categories"]
        BAR["bar_* Functions<br/>K-line Patterns<br/>40+ signals"]
        CXT["cxt_* Functions<br/>Chan Theory Patterns<br/>50+ signals"]
        TAS["tas_* Functions<br/>Technical Indicators<br/>80+ signals"]
        POS["pos_* Functions<br/>Position Management<br/>20+ signals"]
        JCC["jcc_* Functions<br/>Japanese Candlesticks<br/>20+ signals"]
        VOL["vol_* Functions<br/>Volume Analysis<br/>10+ signals"]
    end
    
    subgraph DataInputs["Data Inputs"]
        CZSC_OBJ["CZSC Object<br/>bars_raw, bi_list, fx_list"]
        TRADER_OBJ["CzscTrader Object<br/>positions, kas"]
    end
    
    subgraph CacheLayer["Cache Layer"]
        MA_CACHE["MA Cache<br/>update_ma_cache()"]
        MACD_CACHE["MACD Cache<br/>update_macd_cache()"]
        BOLL_CACHE["BOLL Cache<br/>update_boll_cache()"]
        KDJ_CACHE["KDJ Cache<br/>update_kdj_cache()"]
    end
    
    subgraph OutputStructure["Signal Output"]
        SIGNAL_DICT["OrderedDict<br/>k1_k2_k3: str<br/>v1_v2_v3: str"]
    end
    
    CZSC_OBJ --> BAR
    CZSC_OBJ --> CXT
    CZSC_OBJ --> TAS
    TRADER_OBJ --> POS
    
    CacheLayer --> TAS
    
    BAR --> SIGNAL_DICT
    CXT --> SIGNAL_DICT
    TAS --> SIGNAL_DICT
    POS --> SIGNAL_DICT
    JCC --> SIGNAL_DICT
    VOL --> SIGNAL_DICT
```

**Sources:** [czsc/signals/__init__.py:1-299](), [czsc/signals/bar.py:1-50](), [czsc/signals/cxt.py:1-20](), [czsc/signals/tas.py:1-30](), [czsc/signals/pos.py:1-15]()

## Signal Structure and Naming Convention

All signal functions follow a standardized structure that ensures consistency and interpretability across the system.

### Signal Function Signature

```python
def signal_function_name(c: CZSC, **kwargs) -> OrderedDict:
    """Signal description and parameter template"""
```

Every signal function accepts a `CZSC` object (or `CzscTrader` for position signals) and returns an `OrderedDict` with exactly this structure:

```mermaid
graph LR
    subgraph SignalFunction["Signal Function"]
        INPUT["Input:<br/>CZSC or CzscTrader<br/>**kwargs parameters"]
        PROCESSING["Processing:<br/>Pattern recognition<br/>Indicator calculation<br/>Condition evaluation"]
        OUTPUT["Output:<br/>OrderedDict with<br/>k1_k2_k3 key<br/>v1_v2_v3 values"]
    end
    
    INPUT --> PROCESSING
    PROCESSING --> OUTPUT
    
    subgraph SignalKey["Signal Key Structure"]
        K1["k1: freq<br/>15分钟, 日线"]
        K2["k2: params<br/>D1N20M5"]
        K3["k3: version<br/>突破V221216"]
    end
    
    subgraph SignalValues["Signal Values"]
        V1["v1: primary<br/>看多, 看空, 其他"]
        V2["v2: secondary<br/>optional detail"]
        V3["v3: tertiary<br/>optional detail"]
    end
    
    OUTPUT --> SignalKey
    OUTPUT --> SignalValues
```

### Parameter Template Format

Each signal function declares its parameter template in the docstring:

**Format:** `"{freq}_D{di}N{n}M{m}_SignalNameVersion"`

**Components:**
- `{freq}`: Frequency indicator (from CZSC object)
- `D{di}`: Lookback position (倒数第di根K线)
- `N{n}`, `M{m}`, etc.: Numeric parameters
- `Version`: Function version identifier (e.g., V221216)

### Signal Return Structure

```python
# Example from bar_fake_break_V230204
Signal('15分钟_D1N20M5_假突破_看空_任意_任意_0')
#      └─k1──┘ └─k2──┘ └─k3─┘ └v1┘ └v2┘ └v3┘ └score

OrderedDict({
    "15分钟_D1N20M5_假突破": {
        "freq": "15分钟",
        "v1": "看空",
        "v2": "任意", 
        "v3": "任意",
        "score": 0
    }
})
```

The `create_single_signal` utility function standardizes signal creation:

[czsc/utils/sig.py:600-650]() - The `create_single_signal` function ensures all signals follow the same format and automatically handles edge cases.

**Sources:** [czsc/signals/bar.py:20-60](), [czsc/signals/cxt.py:20-60](), [czsc/utils/sig.py:600-650]()

## Technical Indicator Cache System

The cache system optimizes performance by avoiding redundant technical indicator calculations across signal functions.

```mermaid
graph TB
    subgraph CacheArchitecture["Cache Architecture"]
        BAR_RAW["bars_raw: List[RawBar]<br/>Each RawBar has .cache dict"]
        
        subgraph UpdateFunctions["Cache Update Functions"]
            UPDATE_MA["update_ma_cache()<br/>MA, EMA, WMA, KAMA"]
            UPDATE_MACD["update_macd_cache()<br/>DIF, DEA, MACD"]
            UPDATE_BOLL["update_boll_cache()<br/>上轨, 中线, 下轨"]
            UPDATE_KDJ["update_kdj_cache()<br/>K, D, J values"]
        end
        
        subgraph CacheKeys["Cache Key Format"]
            MA_KEY["SMA#20<br/>EMA#12"]
            MACD_KEY["MACD12#26#9<br/>{dif, dea, macd}"]
            BOLL_KEY["BOLL20S20<br/>{上轨, 中线, 下轨}"]
        end
    end
    
    subgraph CacheLogic["Cache Update Logic"]
        CHECK["Check last bar cache"]
        DECISION{"Cache exists?"}
        INIT["Initialize:<br/>Full calculation"]
        INCR["Incremental:<br/>Update last 5 bars"]
    end
    
    BAR_RAW --> UpdateFunctions
    UpdateFunctions --> CacheKeys
    
    UpdateFunctions --> CHECK
    CHECK --> DECISION
    DECISION -->|No| INIT
    DECISION -->|Yes| INCR
    
    INIT --> BAR_RAW
    INCR --> BAR_RAW
```

### Cache Update Strategy

The cache system uses a two-phase update strategy:

1. **Initialization Phase**: When a cache key doesn't exist or insufficient data, performs full calculation
   [czsc/signals/tas.py:62-70]()

2. **Incremental Phase**: When cache exists, only updates the last 5 bars
   [czsc/signals/tas.py:72-79]()

### Cache Key Examples

| Indicator | Cache Key Format | Value Structure | Update Function |
|-----------|-----------------|-----------------|-----------------|
| Moving Average | `{MA_TYPE}#{period}` | `float` | `update_ma_cache()` |
| MACD | `MACD{fast}#{slow}#{signal}` | `{"dif": float, "dea": float, "macd": float}` | `update_macd_cache()` |
| Bollinger Bands | `BOLL{period}` or `BOLL{period}S{nbdev}` | `{"上轨": float, "中线": float, "下轨": float}` | `update_boll_cache()` |
| KDJ | `KDJ{period}` | `{"k": float, "d": float, "j": float}` | `update_kdj_cache()` |

### Usage Pattern in Signal Functions

```python
# 1. Update cache and get key
cache_key = update_ma_cache(c, ma_type="SMA", timeperiod=20)

# 2. Access cached values
ma_value = c.bars_raw[-1].cache[cache_key]

# 3. Use in signal logic
if c.bars_raw[-1].close > ma_value:
    v1 = "多头"
```

**Sources:** [czsc/signals/tas.py:33-240](), [czsc/signals/bar.py:260-314]()

## Signal Configuration and Parsing

The `SignalsParser` class provides a mechanism to convert signal strings into executable configurations.

```mermaid
graph TB
    subgraph InputSpace["Input: Signal Strings"]
        SIG_LIST["Signal List<br/>['15分钟_D1N20M5_假突破_看空_任意_任意_0',<br/>'日线_D1#SMA#21_BS2辅助V230320_二买_任意_任意_0']"]
    end
    
    subgraph ParsingEngine["SignalsParser"]
        INIT["__init__(signals_module)<br/>Import signal module<br/>Build sig_name_map"]
        PARSE["parse(signals_seq)<br/>Extract function names<br/>Parse parameters"]
        MATCH["Pattern Matching<br/>Regex extraction<br/>Parameter mapping"]
    end
    
    subgraph FunctionMapping["Function Mapping"]
        SIG_MAP["sig_name_map<br/>{pattern: function_name}"]
        IMPORT["import_by_name()<br/>Dynamic function loading"]
    end
    
    subgraph OutputSpace["Output: Signal Config"]
        CONFIG["List[dict]<br/>[{<br/>  'name': func_name,<br/>  'function': callable,<br/>  'freq': '15分钟',<br/>  'params': {di: 1, n: 20}<br/>}]"]
    end
    
    SIG_LIST --> PARSE
    INIT --> SIG_MAP
    SIG_MAP --> MATCH
    PARSE --> MATCH
    MATCH --> IMPORT
    IMPORT --> CONFIG
```

### SignalsParser Workflow

The parser operates in three stages:

1. **Function Discovery**: Scans the signals module and builds a mapping of signal patterns to function names
   [czsc/traders/sig_parse.py:50-100]()

2. **Parameter Extraction**: Uses regex patterns to extract parameters from signal strings
   [czsc/traders/sig_parse.py:150-200]()

3. **Configuration Generation**: Creates executable configuration dictionaries
   [czsc/traders/sig_parse.py:200-250]()

### Configuration Structure

```python
{
    "name": "bar_fake_break_V230204",
    "function": <function bar_fake_break_V230204>,
    "freq": "15分钟",
    "params": {
        "di": 1,
        "n": 20,
        "m": 5
    }
}
```

### Helper Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `get_signals_config(signals_seq)` | Parse signal list to configuration | [czsc/traders/__init__.py:29]() |
| `get_signals_freqs(signals_seq)` | Extract unique frequencies from signals | [czsc/traders/__init__.py:30]() |
| `get_unique_signals(signals)` | Deduplicate signal definitions | [czsc/traders/__init__.py:23]() |

**Sources:** [czsc/traders/sig_parse.py:1-300](), [czsc/__init__.py:28-35](), [examples/signals_dev/signal_match.py:1-57]()

## Signal Generation Workflow

The `generate_czsc_signals` function orchestrates the complete signal generation process from raw bars to signal DataFrame.

```mermaid
graph TB
    subgraph InputData["Input Data"]
        BARS["bars: List[RawBar]<br/>Standardized K-line data"]
        CONFIG["signals_config: List[dict]<br/>Parsed signal configurations"]
        SDT["sdt: Optional[str]<br/>Start date filter"]
    end
    
    subgraph BarGenerator["Multi-Frequency Bar Generation"]
        BASE_FREQ["Base Frequency<br/>e.g., 1分钟"]
        BG_INIT["BarGenerator.__init__()<br/>Initialize frequency mapping"]
        RESAMPLE["Resample bars<br/>1分钟 → 5分钟 → 30分钟 → 日线"]
        BG_UPDATE["bg.update(bar)<br/>Incremental update"]
    end
    
    subgraph CZSCConstruction["CZSC Object Construction"]
        CZSC_INIT["CZSC.__init__()<br/>For each frequency"]
        CZSC_UPDATE["czsc.update(bars)<br/>Pattern recognition"]
        MULTI_CZSC["kas: Dict[str, CZSC]<br/>{freq: czsc_object}"]
    end
    
    subgraph SignalExecution["Signal Function Execution"]
        FILTER["Filter signals by freq"]
        EXECUTE["Execute signal function<br/>func(czsc, **params)"]
        COLLECT["Collect OrderedDict results"]
    end
    
    subgraph OutputFormat["Output Formatting"]
        MERGE["Merge all signals"]
        DATAFRAME["Convert to DataFrame<br/>dt, symbol, signal columns"]
    end
    
    BARS --> BG_INIT
    CONFIG --> BG_INIT
    
    BG_INIT --> BASE_FREQ
    BASE_FREQ --> RESAMPLE
    RESAMPLE --> BG_UPDATE
    
    BG_UPDATE --> CZSC_INIT
    CZSC_INIT --> CZSC_UPDATE
    CZSC_UPDATE --> MULTI_CZSC
    
    MULTI_CZSC --> FILTER
    CONFIG --> FILTER
    FILTER --> EXECUTE
    EXECUTE --> COLLECT
    
    COLLECT --> MERGE
    MERGE --> DATAFRAME
    SDT --> DATAFRAME
```

### Core Components

**1. BarGenerator Setup** [czsc/py/bar_generator.py:100-200]()

The `BarGenerator` manages multi-frequency K-line resampling:

```python
# Initialization
bg = BarGenerator(base_freq='1分钟', freqs=['5分钟', '30分钟', '日线'])

# Incremental update
for bar in bars:
    bg.update(bar)
    # bg.bars contains resampled bars for all frequencies
```

**2. CZSC Object Creation** [czsc/core/czsc.py:50-150]()

Each frequency requires its own CZSC object for pattern recognition:

```python
kas = {}
for freq in freqs:
    kas[freq] = CZSC(bars_raw=bg.bars[freq])
```

**3. Signal Execution** [czsc/traders/base.py:600-700]()

Signals are executed per frequency:

```python
for sig_config in signals_config:
    if sig_config['freq'] in kas:
        result = sig_config['function'](kas[sig_config['freq']], **sig_config['params'])
        signals_dict.update(result)
```

### Return Format Options

The function supports two return formats:

| Format | Parameter | Return Type | Use Case |
|--------|-----------|-------------|----------|
| Dictionary | `df=False` | `List[dict]` | Direct integration into trading logic |
| DataFrame | `df=True` | `pd.DataFrame` | Analysis and backtesting |

**Sources:** [czsc/traders/base.py:550-750](), [czsc/py/bar_generator.py:1-300](), [examples/signals_dev/signal_match.py:40-57]()

## Multi-Frequency Signal Generation

Multi-frequency analysis is central to Chan Theory and enables联立 (joint) decision making across timeframes.

```mermaid
graph TB
    subgraph TimeframeHierarchy["Timeframe Hierarchy"]
        F1["1分钟<br/>Base Frequency"]
        F5["5分钟<br/>Derived"]
        F30["30分钟<br/>Derived"]
        FD["日线<br/>Derived"]
    end
    
    subgraph BarGeneratorProcess["BarGenerator Process"]
        INPUT_BAR["Input: 1分钟 bar"]
        CHECK_END{"End of period?"}
        MERGE["Merge bars"]
        OUTPUT_BAR["Output: Higher freq bar"]
    end
    
    subgraph CZSCPerFreq["CZSC Analysis Per Frequency"]
        CZSC1["CZSC('1分钟')<br/>High resolution patterns"]
        CZSC5["CZSC('5分钟')<br/>Short-term structure"]
        CZSC30["CZSC('30分钟')<br/>Medium-term structure"]
        CZSCDAY["CZSC('日线')<br/>Long-term structure"]
    end
    
    subgraph SignalGeneration["Signal Generation"]
        SIG1["bar_*, cxt_*, tas_*<br/>1分钟 signals"]
        SIG5["bar_*, cxt_*, tas_*<br/>5分钟 signals"]
        SIG30["bar_*, cxt_*, tas_*<br/>30分钟 signals"]
        SIGD["bar_*, cxt_*, tas_*<br/>日线 signals"]
    end
    
    subgraph CombinedSignals["Combined Signal Set"]
        ALL_SIGS["All frequencies combined<br/>300+ signals per timestamp"]
    end
    
    F1 --> INPUT_BAR
    INPUT_BAR --> CHECK_END
    CHECK_END -->|Yes| MERGE
    CHECK_END -->|No| F1
    MERGE --> OUTPUT_BAR
    OUTPUT_BAR --> F5
    F5 --> F30
    F30 --> FD
    
    F1 --> CZSC1
    F5 --> CZSC5
    F30 --> CZSC30
    FD --> CZSCDAY
    
    CZSC1 --> SIG1
    CZSC5 --> SIG5
    CZSC30 --> SIG30
    CZSCDAY --> SIGD
    
    SIG1 --> ALL_SIGS
    SIG5 --> ALL_SIGS
    SIG30 --> ALL_SIGS
    SIGD --> ALL_SIGS
```

### Frequency Configuration

The `get_signals_freqs` function extracts required frequencies from signal configurations:

```python
signals = [
    '1分钟_D1_信号名称',
    '5分钟_D1_信号名称',
    '日线_D1_信号名称'
]

freqs = get_signals_freqs(signals)
# Returns: ['1分钟', '5分钟', '日线']
```

### BarGenerator Frequency Mapping

[czsc/py/bar_generator.py:50-100]()

The `BarGenerator` maintains sorted frequency relationships:

```python
# Frequency hierarchy (ascending order)
sorted_freqs = [
    "Tick", "1分钟", "2分钟", "3分钟", "4分钟", "5分钟",
    "6分钟", "10分钟", "12分钟", "15分钟", "20分钟", "30分钟",
    "60分钟", "120分钟", "日线", "周线", "月线", "季线", "年线"
]
```

### Multi-Frequency Signal Example

A typical multi-frequency configuration:

```python
signals_config = [
    # Base frequency patterns
    {'name': 'bar_accelerate_V221110', 'freq': '1分钟', 'params': {'di': 1, 'window': 10}},
    
    # Medium-term structure
    {'name': 'cxt_first_buy_V221126', 'freq': '30分钟', 'params': {'di': 1}},
    
    # Long-term trend
    {'name': 'tas_ma_base_V221101', 'freq': '日线', 'params': {'di': 1, 'timeperiod': 20}},
]
```

### CzscTrader Integration

The `CzscTrader` class manages multi-frequency CZSC objects:

[czsc/traders/base.py:100-200]()

```python
class CzscTrader:
    def __init__(self, bg: BarGenerator, signals_config: List[dict]):
        self.bg = bg
        self.kas: Dict[str, CZSC] = {}  # Frequency -> CZSC mapping
        
    def update(self, bar: RawBar):
        self.bg.update(bar)
        for freq, czsc in self.kas.items():
            czsc.update(self.bg.bars[freq])
```

**Sources:** [czsc/traders/base.py:1-300](), [czsc/py/bar_generator.py:1-300](), [czsc/utils/__init__.py:38-58](), [czsc/__init__.py:18-35]()

## Signal Function Development Guidelines

### Standard Signal Function Template

```python
def signal_name_version(c: CZSC, **kwargs) -> OrderedDict:
    """Brief description
    
    参数模板："{freq}_D{di}K{n}_SignalNameVersion"
    
    **信号逻辑：**
    
    1. Logic step 1
    2. Logic step 2
    
    **信号列表：**
    
    - Signal('15分钟_D1K20_SignalNameVersion_value1_任意_任意_0')
    - Signal('15分钟_D1K20_SignalNameVersion_value2_任意_任意_0')
    
    :param c: CZSC对象
    :param kwargs: 参数字典
        - di: Description of parameter
        - n: Description of parameter
    :return: 信号识别结果
    """
    # 1. Extract parameters
    di = int(kwargs.get("di", 1))
    n = int(kwargs.get("n", 20))
    
    # 2. Build signal key
    k1, k2, k3 = f"{c.freq.value}_D{di}K{n}_SignalNameVersion".split("_")
    
    # 3. Default value
    v1 = "其他"
    
    # 4. Early return check
    if len(c.bars_raw) < di + n + 5:
        return create_single_signal(k1=k1, k2=k2, k3=k3, v1=v1)
    
    # 5. Main logic
    bars = get_sub_elements(c.bars_raw, di=di, n=n)
    # ... pattern recognition ...
    
    # 6. Return signal
    return create_single_signal(k1=k1, k2=k2, k3=k3, v1=v1)
```

### Common Utilities

| Utility | Purpose | Example |
|---------|---------|---------|
| `get_sub_elements(seq, di, n)` | Extract n elements ending at position -di | `bars = get_sub_elements(c.bars_raw, di=1, n=20)` |
| `create_single_signal(k1, k2, k3, v1, v2, v3)` | Standardize signal output format | `return create_single_signal(k1=k1, k2=k2, k3=k3, v1=v1)` |
| `update_*_cache(c, **kwargs)` | Update technical indicator cache | `cache_key = update_ma_cache(c, ma_type='SMA', timeperiod=20)` |

**Sources:** [czsc/signals/bar.py:23-120](), [czsc/utils/sig.py:1-700](), [czsc/signals/tas.py:33-240]()

---

