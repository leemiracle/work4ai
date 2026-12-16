<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/czsc · page 11 Technical Analysis Library · fetched 2026-11-12 -->

# Technical Analysis Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [czsc/__init__.py](czsc/__init__.py)
- [czsc/traders/rwc.py](czsc/traders/rwc.py)
- [czsc/traders/weight_backtest.py](czsc/traders/weight_backtest.py)
- [czsc/utils/__init__.py](czsc/utils/__init__.py)
- [czsc/utils/cross.py](czsc/utils/cross.py)
- [czsc/utils/ta.py](czsc/utils/ta.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test/test_utils.py](test/test_utils.py)

</details>



This page documents the comprehensive technical indicator library (`czsc.utils.ta`) that provides 60+ technical analysis indicators with a dual implementation strategy. The library attempts to use TA-Lib's C-accelerated functions when available, falling back to pure Python implementations for portability.

The technical analysis library is used extensively by signal generation functions (see [Signal Generation Framework](#3)), particularly the `tas_*` signal family which computes technical indicators for trading decisions. For data management and caching infrastructure that supports indicator calculation, see [Data Management and Utilities](#8).

## Library Architecture and Dual Implementation

The `czsc.utils.ta` module implements a hybrid approach that balances performance and portability through optional dependency management.

```mermaid
graph TB
    subgraph "Import Layer"
        IMPORT_REQUEST["from czsc.utils.ta import MACD"]
        MODULE_LOAD["Load czsc/utils/ta.py"]
    end
    
    subgraph "Implementation Selection"
        PYTHON_DEF["Define Pure Python<br/>def MACD(real, fastperiod, slowperiod):<br/>    ema12 = EMA(real, fastperiod)<br/>    ema26 = EMA(real, slowperiod)<br/>    diff = ema12 - ema26"]
        
        TRY_TALIB["try:<br/>    import talib as ta<br/>    MACD = ta.MACD"]
        
        EXCEPT_BLOCK["except ImportError:<br/>    print('ta-lib not installed')<br/>    # Use Python implementation"]
    end
    
    subgraph "Function Resolution"
        HAS_TALIB{"ta-lib<br/>installed?"}
        USE_TALIB["Use ta.MACD<br/>C-accelerated"]
        USE_PYTHON["Use Python MACD<br/>Pure numpy"]
    end
    
    subgraph "Consumer Code"
        SIGNAL_FUNC["Signal Function<br/>tas_ma_base_V230101"]
        CALC["result = MACD(close, 12, 26, 9)"]
    end
    
    IMPORT_REQUEST --> MODULE_LOAD
    MODULE_LOAD --> PYTHON_DEF
    PYTHON_DEF --> TRY_TALIB
    TRY_TALIB --> HAS_TALIB
    HAS_TALIB -->|Yes| USE_TALIB
    HAS_TALIB -->|No| EXCEPT_BLOCK
    EXCEPT_BLOCK --> USE_PYTHON
    
    USE_TALIB --> SIGNAL_FUNC
    USE_PYTHON --> SIGNAL_FUNC
    SIGNAL_FUNC --> CALC
```

**Diagram: TA-Lib Dual Implementation Resolution**

The module uses a try-except pattern at the module level to override Python implementations with TA-Lib when available:

1. **Phase 1: Define Python Implementations** - All indicators first defined using pure NumPy/Pandas
2. **Phase 2: Attempt TA-Lib Import** - Try to import talib and override function definitions
3. **Phase 3: Fallback Handling** - On ImportError, print message and continue with Python versions
4. **Phase 4: Transparent Usage** - Consumer code imports functions without knowing which implementation is active

This design ensures that code using `from czsc.utils.ta import MACD` works identically regardless of whether TA-Lib is installed, while gaining significant performance improvements (10-100x faster) when the C library is available.

**Sources**: [czsc/utils/ta.py:1-493](), [czsc/__init__.py:17]()

## Installation and Dependencies

The technical analysis library has a tiered dependency structure:

| Dependency | Status | Purpose | Installation |
|------------|--------|---------|--------------|
| **numpy** | Required | Core array operations for Python implementations | `pip install numpy` |
| **pandas** | Required | Series/DataFrame operations | `pip install pandas` |
| **ta-lib** | Optional | C-accelerated indicator functions | `pip install ta-lib-everywhere` |
| **pandas_ta** | Optional | Extended indicators (CHOP) | `pip install pandas_ta` |

**Installing TA-Lib**:

For Python 3.10+, the `ta-lib-everywhere` package provides pre-compiled binaries:
```bash
pip install ta-lib-everywhere
```

For older Python versions or custom builds, see the official TA-Lib installation guide at https://blog.csdn.net/qaz2134560/article/details/98484091

When TA-Lib is not available, the module automatically falls back to Python implementations with a console warning:
```
ta-lib 没有正确安装，将使用自定义分析函数。建议安装 ta-lib，可以大幅提升计算速度。
```

**Sources**: [czsc/utils/ta.py:8-14](), [czsc/utils/ta.py:488-492](), [requirements.txt:29]()

## Indicator Categories and Function Reference

The library provides 60+ technical indicators organized into functional categories. Each indicator has identical function signatures whether using TA-Lib or Python implementation.

### Core Indicator Categories

| Category | Functions | Description |
|----------|-----------|-------------|
| **Moving Averages** | `SMA`, `EMA`, `WMA`, `KAMA`, `TEMA`, `TRIMA`, `DEMA`, `T3`, `HT_TRENDLINE` | Simple, exponential, weighted, and adaptive moving averages |
| **Momentum** | `MACD`, `PPO`, `RSI`, `CMO`, `ROCR`, `ROCR100`, `TRIX`, `ULTOSC`, `WILLR` | Momentum oscillators and rate of change indicators |
| **Volatility** | `ATR`, `BBANDS`, `RS_VOLATILITY`, `PK_VOLATILITY` | Average true range, Bollinger bands, volatility measures |
| **Trend** | `ADX`, `ADXR`, `PLUS_DI`, `MINUS_DI`, `AROON`, `AROONOSC`, `DX` | Directional movement and trend strength indicators |
| **Volume** | `MFI`, `BOP`, `rolling_obv`, `rolling_pvt`, `rolling_pvi`, `rolling_vwap` | Money flow and volume-based indicators |
| **Statistical** | `BETA`, `LINEARREG`, `LINEARREG_ANGLE`, `LINEARREG_SLOPE`, `LINEARREG_INTERCEPT` | Linear regression and correlation measures |
| **Stochastic** | `STOCH`, `STOCHF`, `STOCHRSI`, `KDJ` | Stochastic oscillators and variants |
| **Pattern** | `CCI`, `SNR`, `CHOP`, `RSQ` | Commodity channel index, signal-to-noise ratio, choppiness index |

### Python Implementation Examples

The pure Python implementations use NumPy for array operations. Key examples:

**SMA (Simple Moving Average)** - [czsc/utils/ta.py:19-37]()
```
For each position i:
  - If i < timeperiod: average from start to current position
  - Otherwise: average of last timeperiod values
Returns: np.array of rolling means
```

**EMA (Exponential Moving Average)** - [czsc/utils/ta.py:60-77]()
```
For each position i:
  - If i == 0: EMA[0] = close[0]
  - Otherwise: EMA[i] = (2*close[i] + EMA[i-1]*(timeperiod-1)) / (timeperiod+1)
Returns: np.array with exponential smoothing
```

**MACD (Moving Average Convergence Divergence)** - [czsc/utils/ta.py:80-100]()
```
1. Calculate EMA12 and EMA26
2. DIFF = EMA12 - EMA26
3. DEA = EMA(DIFF, 9)
4. MACD = (DIFF - DEA) * 2
Returns: (diff, dea, macd) as three np.arrays
```

**KDJ Indicator** - [czsc/utils/ta.py:103-146]()
```
1. Calculate 9-period highest high (HV) and lowest low (LV)
2. RSV = (close - LV) / (HV - LV) * 100
3. K = (2/3) * K[i-1] + (1/3) * RSV[i]
4. D = (2/3) * D[i-1] + (1/3) * K[i]
5. J = 3*K - 2*D
Returns: (k, d, j) as three np.arrays
```

These Python implementations provide identical results to TA-Lib but with slower performance. The trade-off allows the system to function without compiled dependencies during development or on platforms where TA-Lib is unavailable.

## Custom Indicators and Extensions

Beyond the standard TA-Lib indicators, the library includes custom indicators designed for specific trading scenarios and research applications.

### Volatility Estimators

**RS_VOLATILITY** - Rogers-Satchell Volatility [czsc/utils/ta.py:409-422]()
```
Calculation:
  log_h_c = log(high / close)
  log_h_o = log(high / open)
  log_l_c = log(low / close)
  log_l_o = log(low / open)
  x = log_h_c * log_h_o + log_l_c * log_l_o
  RS_VOL = sqrt(mean(x, window=timeperiod))
  
Returns: pd.Series with volatility estimates
Usage: Captures intraday volatility without assuming zero drift
```

**PK_VOLATILITY** - Parkinson Volatility [czsc/utils/ta.py:425-434]()
```
Calculation:
  log_h_l = log(high / low)^2
  mean_hl = sum(log_h_l, window) / (4 * timeperiod * log(2))
  PK_VOL = sqrt(mean_hl)
  
Returns: pd.Series with high-low based volatility
Usage: Efficient volatility estimator using only high-low range
```

### Directional Trading Signals

**DOUBLE_SMA_LS** - Dual Moving Average Long/Short [czsc/utils/ta.py:369-377]()
```
Logic:
  short_ma = SMA(series, n)
  long_ma = SMA(series, m)
  signal = sign(short_ma - long_ma)
  
Returns: {1: long, 0: neutral, -1: short}
Usage: Classic trend-following signal
```

**BOLL_LS** - Bollinger Band Long/Short [czsc/utils/ta.py:380-391]()
```
Logic:
  mid = SMA(series, n)
  std = STD(series, n)
  upper = mid + s * std
  lower = mid - s * std
  signal = 1 if series > upper else (-1 if series < lower else 0)
  
Returns: {1: long, 0: neutral, -1: short}
Usage: Mean-reversion breakout signal
```

**SMA_MIN_MAX_SCALE** - Normalized Moving Average [czsc/utils/ta.py:394-406]()
```
Logic:
  ma = SMA(series, timeperiod)
  ma_min = min(ma, window)
  ma_max = max(ma, window)
  scaled = (ma - ma_min) / (ma_max - ma_min)
  result = scaled * 2 - 1  # Scale to [-1, 1]
  
Returns: pd.Series normalized to [-1, 1] range
Usage: Regime-normalized trend strength
```

### Advanced Signal Processing

**ultimate_smoother** - John Ehlers' Ultimate Smoother [czsc/utils/ta.py:826-860]()
```
Implementation:
  a1 = exp(-1.414 * π / period)
  b1 = 2 * a1 * cos(1.414 * 180 / period)
  c2 = b1
  c3 = -a1 * a1
  c1 = (1 + c2 - c3) / 4
  
  us[i] = (1-c1)*price[i] + (2*c1-c2)*price[i-1] 
          - (c1+c3)*price[i-2] + c2*us[i-1] + c3*us[i-2]
          
Returns: np.array with ultra-smooth trend line
Usage: Low-lag filter that removes high-frequency noise
```

**CHOP** - Choppiness Index [czsc/utils/ta.py:495-533]()
```
Calculation (via pandas_ta):
  HH = rolling_max(high, length)
  LL = rolling_min(low, length)
  ATR_SUM = sum(ATR(drift), length)
  CHOP = scalar * (LOG10(ATR_SUM) - LOG10(HH-LL)) / LOG10(length)
  
Returns: pd.Series in range [0, 100]
Usage: Identifies choppy (high values) vs trending (low values) markets
```

**SNR** - Signal-to-Noise Ratio [czsc/utils/ta.py:437-439](), [czsc/utils/ta.py:536-538]()
```
Calculation:
  price_change = real.diff(timeperiod)
  noise = real.diff().abs().rolling(window=timeperiod).sum()
  SNR = price_change / noise
  
Returns: pd.Series with signal strength measure
Usage: High SNR indicates strong directional trends
```

**Sources**: [czsc/utils/ta.py:369-533](), [czsc/utils/ta.py:826-870]()

## Rolling Window Analytics

The library provides extensive rolling window functions for time-series analysis. These functions compute statistics over sliding windows and are used heavily in signal generation. See [Rolling Window Analytics](#11.2) for detailed documentation.

### Rolling Statistical Functions

| Category | Functions | Description |
|----------|-----------|-------------|
| **Regression** | `rolling_polyfit`, `rolling_rsq` | Polynomial fitting and R-squared in rolling windows |
| **Correlation** | `rolling_corr`, `rolling_cov`, `rolling_auto_corr` | Correlation, covariance, and autocorrelation |
| **Risk Metrics** | `rolling_beta`, `rolling_alpha`, `rolling_mdd` | Beta, alpha, and maximum drawdown |
| **Ranking** | `rolling_rank`, `rolling_rank_sub`, `rolling_rank_div` | Percentile ranking operations |
| **Normalization** | `rolling_zscore`, `rolling_ir` | Z-score and information ratio |
| **Extrema** | `rolling_argmax`, `rolling_argmin`, `rolling_max`, `rolling_min` | Position and value of extrema |
| **Moments** | `rolling_std`, `rolling_skew`, `rolling_kurt`, `rolling_ptp` | Standard deviation, skewness, kurtosis, range |
| **Volume-based** | `rolling_vwap`, `rolling_obv`, `rolling_pvt`, `rolling_pvi` | VWAP, OBV, PVT, and positive volume index |

Brief examples:

**rolling_beta(x, y, window=20)** - [czsc/utils/ta.py:615-623]()
```
Calculation: rolling_cov(x, y) / rolling_cov(y, y)
Returns: pd.Series with rolling beta coefficient
```

**rolling_mdd(x, window=20)** - [czsc/utils/ta.py:717-724]()
```
Calculation: 1 - min(x / cummax(x)) for each window
Returns: pd.Series with rolling maximum drawdown
```

**rolling_vwap(close, volume, window=20)** - [czsc/utils/ta.py:771-779]()
```
Calculation: sum(close * volume) / sum(volume)
Returns: pd.Series with volume-weighted average price
```

These functions are designed for use with pandas Series and return Series with the same index as the input, enabling seamless integration into signal generation pipelines.

**Sources**: [czsc/utils/ta.py:541-824]()

## Caching Integration with Signal Generation

The technical analysis library integrates with the CZSC signal generation system through a sophisticated caching mechanism that prevents redundant indicator calculations.

```mermaid
graph TB
    subgraph "Bar Data Structure"
        BAR["RawBar or NewBar"]
        CACHE["bar.cache<br/>OrderedDict<br/>stores computed indicators"]
    end
    
    subgraph "Signal Function tas_ma_base_V230101"
        ENTRY["def tas_ma_base_V230101(c: CZSC, **kwargs)"]
        GET_BARS["bars = get_sub_elements(...)<br/>Retrieve last N bars"]
        CHECK{"'ma5' in<br/>bar.cache?"}
        
        COMPUTE["from czsc.utils import ta<br/>close = [b.close for b in bars]<br/>ma = ta.SMA(close, 5)"]
        
        STORE["for i, bar in enumerate(bars):<br/>    bar.cache['ma5'] = ma[i]"]
        
        RETRIEVE["ma5_values = [b.cache['ma5']<br/>               for b in bars]"]
    end
    
    subgraph "Multi-Signal Optimization"
        SIG1["tas_ma_base_V230101<br/>needs ma5"]
        SIG2["tas_ma_cross_V230101<br/>needs ma5, ma20"]
        SIG3["tas_macd_base_V230101<br/>needs macd"]
        
        CACHE_HIT["Cached indicators<br/>reused across signals"]
    end
    
    BAR --> CACHE
    CACHE --> ENTRY
    ENTRY --> GET_BARS
    GET_BARS --> CHECK
    
    CHECK -->|No| COMPUTE
    CHECK -->|Yes| RETRIEVE
    
    COMPUTE --> STORE
    STORE --> RETRIEVE
    
    RETRIEVE --> SIG1
    SIG1 --> CACHE_HIT
    SIG2 --> CACHE_HIT
    SIG3 --> CACHE_HIT
```

**Diagram: Technical Indicator Caching in Signal Generation**

### Caching Workflow

**Cache Structure**: Each `RawBar` and `NewBar` object contains a `cache` attribute (OrderedDict) that stores computed technical indicators. The cache persists for the lifetime of the bar object.

**Cache Key Naming Convention**:
- Simple moving averages: `ma5`, `ma10`, `ma20`, etc.
- MACD components: `macd_dif_12_26_9`, `macd_dea_12_26_9`, `macd_macd_12_26_9`
- Bollinger bands: `boll_upper_20_2`, `boll_mid_20_2`, `boll_lower_20_2`
- RSI: `rsi_6`, `rsi_12`, `rsi_24`

**Cache Population**:
1. Signal function requests bars using `get_sub_elements(c.bars_raw, di=1, n=100)`
2. Signal checks if required indicator exists in first bar's cache
3. If missing, calculate indicator for entire bar sequence using `czsc.utils.ta` functions
4. Store result in each bar's cache with descriptive key
5. Return computed values for signal logic

**Performance Benefits**:
- **Elimination of Redundant Calculation**: When 10 signals need `ma5`, it's computed once
- **Cross-Frequency Efficiency**: Different timeframes maintain separate cache spaces
- **Memory Efficiency**: Cache only stores indicators actually used by active signals
- **Lazy Evaluation**: Only most recent bars are typically recalculated when new data arrives

**Cache Invalidation**:
- New bars: Only affects most recent 5-10 bars depending on indicator lookback
- Bar updates: When `update()` is called on CZSC object, affected bars have cache cleared
- Explicit clearing: Not typically needed due to bar replacement on updates

### Example: Multi-Signal Cache Sharing

Consider three signals running simultaneously:
```python
# Signal 1: tas_ma_base_V230101
ma5 = ta.SMA(close, 5)  # Computes and caches as 'ma5'

# Signal 2: tas_ma_cross_V230101  
ma5 = [b.cache['ma5'] for b in bars]   # Retrieves from cache
ma20 = ta.SMA(close, 20)                # Computes and caches as 'ma20'

# Signal 3: tas_double_ma_V230101
ma5 = [b.cache['ma5'] for b in bars]   # Retrieves from cache
ma20 = [b.cache['ma20'] for b in bars] # Retrieves from cache
```

Result: `ma5` computed once, `ma20` computed once, both reused across three signals.

**Sources**: [czsc/core/analyze.py:1-50](), [czsc/signals/tas.py:1-100]()

## TA-Lib Function Override Pattern

The module uses a specific pattern to transparently replace Python implementations with TA-Lib:

**Module-Level Override Strategy** - [czsc/utils/ta.py:442-492]()

```python
# Step 1: Define all Python implementations first (lines 19-440)
def SMA(close, timeperiod=5):
    # Pure Python implementation using numpy
    ...

def EMA(close, timeperiod=5):
    # Pure Python implementation
    ...

# Step 2: Attempt to import and override with TA-Lib (lines 442-486)
try:
    import talib as ta
    
    # Override function references
    SMA = ta.SMA
    EMA = ta.EMA
    MACD = ta.MACD
    PPO = ta.PPO
    ATR = ta.ATR
    # ... 40+ more function overrides
    
except ImportError:
    print("ta-lib 没有正确安装，将使用自定义分析函数。")
```

**Key Implementation Details**:

1. **Function-Level Replacement**: Each function name is rebound to the TA-Lib version, not at the module level but as individual function objects
2. **No Conditional Logic in Functions**: Consumer code doesn't use `if has_talib:` checks; resolution happens at import time
3. **Identical Signatures**: Python implementations match TA-Lib signatures exactly for transparent swapping
4. **Return Type Consistency**: Both implementations return numpy arrays or tuples of arrays with identical shapes

This pattern ensures that:
- Code using `from czsc.utils.ta import MACD` works identically regardless of TA-Lib availability
- No runtime performance penalty from checking which implementation to use
- Development environments without TA-Lib can still run all functionality
- Production environments automatically benefit from C acceleration when TA-Lib is installed

**Sources**: [czsc/utils/ta.py:442-492]()

## Statistical and Analysis Functions

The `czsc.utils.analysis` module provides performance analytics and statistical measures.

### Performance Functions

```mermaid
graph LR
    RETURNS["Daily Returns<br/>pd.Series"]
    
    DAILY_PERF["daily_performance()<br/>Calculate metrics"]
    
    subgraph "Output Metrics"
        ANN_RETURN["年化收益率<br/>Annualized Return"]
        SHARPE["夏普比率<br/>Sharpe Ratio"]
        CALMAR["卡玛比率<br/>Calmar Ratio"]
        MAX_DD["最大回撤<br/>Max Drawdown"]
        WIN_RATE["胜率<br/>Win Rate"]
    end
    
    TOP_DD["top_drawdowns()<br/>N largest drawdowns"]
    
    RETURNS --> DAILY_PERF
    DAILY_PERF --> ANN_RETURN
    DAILY_PERF --> SHARPE
    DAILY_PERF --> CALMAR
    DAILY_PERF --> MAX_DD
    DAILY_PERF --> WIN_RATE
    
    RETURNS --> TOP_DD
```

**Diagram: Performance Analysis Functions**

**daily_performance(daily_return)**

Calculates comprehensive performance statistics from daily return series:
- **年化收益**: Annualized total return
- **夏普比率**: Risk-adjusted return (assumes 0% risk-free rate)
- **最大回撤**: Maximum peak-to-trough decline
- **卡玛比率**: Return / max drawdown
- **年化波动率**: Annualized volatility
- **盈亏平衡点**: Break-even point
- **胜率**: Percentage of positive return days
- **日胜率**: Win rate for positive days
- **年化换手**: Estimated annual turnover

**top_drawdowns(daily_return, n=5)**

Identifies the N largest drawdown periods with start date, end date, duration, and magnitude.

**holds_performance(df, **kwargs)**

Portfolio holdings performance with configurable cost parameters:
- `fee`: Transaction fee rate (default 0.0002)
- `T0`: Whether T+0 trading allowed (default False)

Returns DataFrame with cumulative returns and transaction costs.

### Statistical Functions

| Function | Purpose | Output |
|----------|---------|--------|
| `nmi_matrix(df, x_cols)` | Normalized mutual information matrix | NxN correlation matrix |
| `single_linear(x, y, **kwargs)` | Linear regression analysis | Slope, intercept, R², p-value |
| `cross_sectional_ic(df, x_col, y_col)` | Rolling cross-sectional IC | Time series of IC values |
| `psi(expected, actual, bins=10)` | Population Stability Index | Single PSI value for distribution drift |
| `rolling_daily_performance(df, **kwargs)` | Rolling window performance | DataFrame with rolling metrics |

**cross_sectional_ic** calculates Information Coefficient (IC) - the correlation between factor values and forward returns across securities at each time period. This is a key metric for evaluating factor effectiveness in quantitative strategies.

**psi** (Population Stability Index) measures distribution drift between two samples, commonly used for model monitoring:
- PSI < 0.1: No significant change
- 0.1 ≤ PSI < 0.2: Slight change
- PSI ≥ 0.2: Significant change requiring investigation

**Sources**: [czsc/utils/analysis.py:1-350](), [czsc/__init__.py:44-48]()

## Configuration and Environment Integration

Utilities respect global configuration through the `czsc.envs` module:

| Environment Variable | Default | Purpose |
|---------------------|---------|---------|
| `CZSC_USE_PYTHON` | `False` | Force Python implementations even if Rust/TA-Lib available |
| `czsc_verbose` | `False` | Enable verbose logging in utility functions |
| `czsc_min_bi_len` | `7` | Minimum pen length (affects pattern recognition) |
| `czsc_max_bi_num` | `50` | Maximum pens to retain (memory management) |

The `CZSC_USE_PYTHON` variable is particularly important for utilities:
- When `True`: Forces Python implementations of WeightBacktest, daily_performance, etc.
- When `False`: Attempts to use Rust (rs_czsc) or TA-Lib accelerated versions
- Checked at import time in [czsc/__init__.py:8-19]()

This enables consistent behavior across development (where compiled extensions may not be available) and production (where performance is critical).

**Sources**: [czsc/__init__.py:8-19](), [czsc/envs.py:1-50]()

---

