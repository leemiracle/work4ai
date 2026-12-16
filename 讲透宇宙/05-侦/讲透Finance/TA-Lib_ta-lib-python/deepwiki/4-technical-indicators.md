<!-- source: DeepWiki mcp.deepwiki.com · repo TA-Lib/ta-lib-python · page 4 Technical Indicators · fetched 2026-11-12 -->

# Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [CHANGELOG](CHANGELOG)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [talib/_func.pxi](talib/_func.pxi)
- [talib/_stream.pxi](talib/_stream.pxi)

</details>



The ta-lib-python wrapper provides access to over 200 technical analysis functions from the TA-Lib C library. These functions are organized into 10 functional categories and are accessible through three API paradigms: Function API, Abstract API, and Streaming API.

This page provides a comprehensive reference to all available indicators, their organization into functional categories, naming conventions, parameter patterns, and typical usage. The indicators span traditional technical analysis (moving averages, oscillators), candlestick pattern recognition, statistical functions, and mathematical operations.

**Indicator Library Structure**
```mermaid
graph TB
    TALIB["TA-Lib C Library<br/>~200 technical analysis functions"]
    
    subgraph "Price-Based Analysis"
        OS["Overlap Studies<br/>17 functions<br/>SMA, EMA, BBANDS"]
        MI["Momentum Indicators<br/>30 functions<br/>RSI, MACD, STOCH"]
        VOL["Volatility Indicators<br/>3 functions<br/>ATR, NATR, TRANGE"]
        PT["Price Transform<br/>4 functions<br/>AVGPRICE, TYPPRICE"]
    end
    
    subgraph "Volume and Pattern Analysis"
        VI["Volume Indicators<br/>3 functions<br/>AD, ADOSC, OBV"]
        PR["Pattern Recognition<br/>61 functions<br/>CDLDOJI, CDLHAMMER"]
    end
    
    subgraph "Advanced Analysis"
        CI["Cycle Indicators<br/>5 functions<br/>HT_DCPERIOD, HT_SINE"]
        SF["Statistic Functions<br/>9 functions<br/>BETA, CORREL, STDDEV"]
    end
    
    subgraph "Mathematical Operations"
        MT["Math Transform<br/>15 functions<br/>ACOS, ASIN, LOG, SQRT"]
        MO["Math Operators<br/>11 functions<br/>ADD, SUB, MULT, DIV"]
    end
    
    TALIB --> OS
    TALIB --> MI
    TALIB --> VOL
    TALIB --> PT
    TALIB --> VI
    TALIB --> PR
    TALIB --> CI
    TALIB --> SF
    TALIB --> MT
    TALIB --> MO
```

**Sources:** [README.md:1-31](), [README.md:550-750]()

Related topics: [Indicator Categories](#4.1), [Common Usage Patterns](#4.2), [APIs](#3)
</old_str>

<old_str>
## Discovering Available Indicators

The library provides functions to programmatically list all available indicators and their functional groupings.

```python
import talib

# Get list of all function names
all_functions = talib.get_functions()
print(f"Total indicators: {len(all_functions)}")
# Returns: ['ACOS', 'AD', 'ADD', 'ADOSC', 'ADX', 'ADXR', ...]

# Get functions organized by group
function_groups = talib.get_function_groups()
for group_name, function_names in function_groups.items():
    print(f"\n{group_name} ({len(function_names)} functions):")
    for func_name in function_names:
        print(f"  - {func_name}")

# Example output:
# Overlap Studies (17 functions):
#   - BBANDS
#   - DEMA
#   - EMA
#   ...
```

The `get_function_groups()` function returns a dictionary mapping category names to lists of function names, making it easy to discover indicators by purpose.

**Sources:** [README.md:556-568]()
</old_str>
<new_str>
## Category Overview

The technical indicators are organized into 10 functional categories. Each category serves a distinct purpose in market analysis, and complete function listings for each category are provided in [Indicator Categories](#4.1).

| Category | Function Count | Typical Inputs | Output Type | Primary Purpose |
|----------|----------------|----------------|-------------|-----------------|
| **Overlap Studies** | 17 | Close or OHLC | Real arrays | Trend-following, moving averages, bands |
| **Momentum Indicators** | 30 | Close or HLC | Real arrays | Oscillators, divergence, strength |
| **Volume Indicators** | 3 | OHLCV | Real arrays | Volume-price relationship analysis |
| **Volatility Indicators** | 3 | HLC | Real arrays | Risk measurement, volatility bands |
| **Price Transform** | 4 | OHLC | Real arrays | Price averaging formulas |
| **Cycle Indicators** | 5 | Close | Real/Integer | Market cycle detection (Hilbert Transform) |
| **Pattern Recognition** | 61 | OHLC | Integer arrays | Candlestick pattern identification |
| **Statistic Functions** | 9 | Any price data | Real arrays | Mathematical and statistical calculations |
| **Math Transform** | 15 | Any array | Real arrays | Trigonometric and logarithmic operations |
| **Math Operators** | 11 | Any arrays | Real arrays | Arithmetic operations on arrays |

**Sources:** [README.md:570-750]()

### Key Characteristics by Category

**Price-Based Indicators** (Overlap, Momentum, Volatility)
- Most widely used for technical analysis
- Typically require close prices or OHLC data
- Output continuous real values for charting
- Examples: `SMA(close, 20)`, `RSI(close, 14)`, `ATR(high, low, close, 14)`

**Pattern Recognition** (61 functions)
- Largest single category
- All require OHLC data
- Output integer values: -100 (bearish), 0 (no pattern), +100 (bullish)
- All function names prefixed with `CDL`
- Examples: `CDLDOJI(open, high, low, close)`, `CDLHAMMER(open, high, low, close)`

**Advanced Analysis** (Cycle, Statistics)
- Specialized mathematical techniques
- Cycle indicators use Hilbert Transform (`HT_` prefix)
- Statistical functions for correlation, regression, variance
- Examples: `HT_DCPERIOD(close)`, `BETA(high, low, 5)`, `CORREL(high, low, 30)`

**Utility Functions** (Math Transform, Math Operators)
- Support functions for custom calculations
- Allow building composite indicators
- Examples: `ADD(array1, array2)`, `SQRT(close)`, `LOG10(volume)`

**Sources:** [README.md:580-750](), [talib/_func.pxi:144-end]()

## Naming Conventions

All indicator functions follow consistent naming patterns across the three API paradigms (Function, Abstract, Streaming). Understanding these patterns helps identify indicator types and locate related functions.

**Naming Pattern Categories**
```mermaid
graph TB
    NAMES["All Function Names"]
    
    subgraph "Pattern Types"
        STANDARD["Standard Names<br/>65 functions<br/>SMA, RSI, MACD, ADX"]
        CDL["CDL Prefix<br/>61 functions<br/>CDLDOJI, CDLHAMMER"]
        HT["HT_ Prefix<br/>5 functions<br/>HT_DCPERIOD, HT_SINE"]
        MATH["Math Functions<br/>26 functions<br/>ACOS, ADD, SQRT"]
    end
    
    subgraph "API Access Patterns"
        FUNC["Function API<br/>talib.SMA(close, 20)"]
        ABS["Abstract API<br/>Function('SMA')(inputs, 20)"]
        STREAM["Streaming API<br/>stream.SMA(close, 20)"]
    end
    
    NAMES --> STANDARD
    NAMES --> CDL
    NAMES --> HT
    NAMES --> MATH
    
    STANDARD --> FUNC
    STANDARD --> ABS
    STANDARD --> STREAM
    
    CDL --> FUNC
    CDL --> ABS
    CDL --> STREAM
```

**Sources:** [README.md:397-548](), [README.md:570-735]()

### Naming Pattern Rules

| Prefix/Pattern | Count | Description | Examples | Output Type |
|----------------|-------|-------------|----------|-------------|
| **Standard** | ~65 | No special prefix, descriptive abbreviation | `SMA`, `EMA`, `RSI`, `MACD`, `BBANDS`, `STOCH` | Real arrays or tuples |
| **CDL*** | 61 | Candlestick pattern detection | `CDLDOJI`, `CDLHAMMER`, `CDL2CROWS`, `CDLENGULFING` | Integer arrays (-100, 0, 100) |
| **HT_*** | 5 | Hilbert Transform cycle analysis | `HT_DCPERIOD`, `HT_SINE`, `HT_TRENDLINE`, `HT_PHASOR` | Real or integer arrays |
| **Math** | ~26 | Trigonometric, arithmetic, logarithmic | `ACOS`, `ADD`, `SQRT`, `LOG10`, `MAX`, `MIN` | Real arrays |

**Important:** All function names are case-sensitive and must be **UPPERCASE**. `talib.SMA()` works, but `talib.sma()` will raise an error.

**Sources:** [README.md:570-735](), [talib/_func.pxi:144-end]()

### Name Interpretation Guide

Function names generally describe their purpose or the technique used:

- **Abbreviations**: Most standard indicators use well-known abbreviations
  - `SMA` = Simple Moving Average
  - `EMA` = Exponential Moving Average  
  - `RSI` = Relative Strength Index
  - `MACD` = Moving Average Convergence Divergence
  - `ATR` = Average True Range

- **Descriptive Names**: Some use descriptive words
  - `AROON` = Aroon indicator
  - `WILLR` = Williams' %R
  - `STOCH` = Stochastic
  - `BBANDS` = Bollinger Bands

- **Pattern Names**: Candlestick patterns describe the visual formation
  - `CDLDOJI` = Doji pattern (open equals close)
  - `CDLHAMMER` = Hammer pattern (small body, long lower shadow)
  - `CDL3BLACKCROWS` = Three Black Crows (bearish reversal)

**Sources:** [README.md:580-735]()

## Indicator Categories

The TA-Lib library organizes technical indicators into seven main functional groups, each serving different analytical purposes in financial market analysis.

```mermaid
graph TB
    subgraph "TA-Lib Indicator Categories"
        OS["Overlap Studies<br/>Price-based moving averages<br/>and trend-following indicators"]
        MI["Momentum Indicators<br/>Oscillators measuring<br/>price momentum and strength"]
        VI["Volume Indicators<br/>Volume-price relationship<br/>analysis tools"]
        VOL["Volatility Indicators<br/>Market volatility and<br/>risk measurement tools"]
        PT["Price Transform<br/>Price averaging and<br/>transformation functions"]
        CI["Cycle Indicators<br/>Hilbert Transform-based<br/>cycle analysis tools"]
        PR["Pattern Recognition<br/>Candlestick pattern<br/>identification functions"]
        SF["Statistic Functions<br/>Mathematical and<br/>statistical calculations"]
    end
    
    OS --> Examples1["SMA, EMA, BBANDS<br/>KAMA, SAR, T3"]
    MI --> Examples2["RSI, MACD, STOCH<br/>ADX, CCI, MOM"]
    VI --> Examples3["AD, ADOSC, OBV"]
    VOL --> Examples4["ATR, NATR, TRANGE"]
    PT --> Examples5["AVGPRICE, MEDPRICE<br/>TYPPRICE, WCLPRICE"]
    CI --> Examples6["HT_DCPERIOD, HT_SINE<br/>HT_TRENDLINE, HT_PHASOR"]
    PR --> Examples7["CDL2CROWS, CDLDOJI<br/>CDLHAMMER, CDLENGULFING"]
    SF --> Examples8["BETA, CORREL<br/>LINEARREG, STDDEV"]
```

**Sources:** [README.md:563-735](), [talib/_ta_lib.pyi:6-1000]()

### Indicator Distribution

The following table shows the distribution and key characteristics of each indicator category:

| Category | Count | Input Types | Output Types | Key Features |
|----------|-------|-------------|--------------|--------------|
| Overlap Studies | 17 | OHLC, Close | Real arrays | Trend-following, smoothing |
| Momentum Indicators | 30 | OHLCV combinations | Real arrays, tuples | Oscillators, divergence analysis |
| Volume Indicators | 3 | OHLCV | Real arrays | Volume-price relationships |
| Volatility Indicators | 3 | HLC | Real arrays | Risk and volatility measurement |
| Price Transform | 4 | OHLC combinations | Real arrays | Price averaging formulas |
| Cycle Indicators | 5 | Close only | Real/integer arrays | Hilbert Transform analysis |
| Pattern Recognition | 61 | OHLC | Integer arrays (-100, 0, 100) | Candlestick pattern detection |
| Statistic Functions | 9 | Various | Real arrays | Mathematical calculations |

**Sources:** [README.md:573-735](), [talib/_func.pxi:144-end]()

## Function Signatures and Parameters

Technical indicator functions accept various combinations of input arrays and parameters. Understanding common signature patterns helps with using the indicator library effectively.

**Common Function Signature Patterns**
```mermaid
graph TB
    subgraph "Single Input Functions"
        S1["talib.SMA(real, timeperiod=30)"]
        S2["talib.RSI(real, timeperiod=14)"]
        S3["talib.ROC(real, timeperiod=10)"]
    end
    
    subgraph "Dual Input Functions"
        D1["talib.AROON(high, low, timeperiod=14)"]
        D2["talib.BETA(real0, real1, timeperiod=5)"]
        D3["talib.ADD(real0, real1)"]
    end
    
    subgraph "Triple Input Functions (HLC)"
        T1["talib.ADX(high, low, close, timeperiod=14)"]
        T2["talib.CCI(high, low, close, timeperiod=14)"]
        T3["talib.ATR(high, low, close, timeperiod=14)"]
    end
    
    subgraph "Quad Input Functions (OHLC)"
        Q1["talib.CDLDOJI(open, high, low, close)"]
        Q2["talib.BOP(open, high, low, close)"]
        Q3["talib.AVGPRICE(open, high, low, close)"]
    end
    
    subgraph "Five Input Functions (OHLCV)"
        F1["talib.AD(high, low, close, volume)"]
        F2["talib.ADOSC(high, low, close, volume, fastperiod, slowperiod)"]
    end
```

**Sources:** [README.md:412-437](), [talib/_func.pxi:144-600]()

### Parameter Types

Most indicators accept one or more of these parameter types:

| Parameter Name | Type | Purpose | Typical Range | Example Functions |
|----------------|------|---------|---------------|-------------------|
| `timeperiod` | `int` | Number of periods for calculation | 2-200, default varies | `SMA`, `RSI`, `ADX`, `ATR` |
| `fastperiod` | `int` | Fast period for dual-period indicators | 2-100, default ~12 | `MACD`, `APO`, `PPO` |
| `slowperiod` | `int` | Slow period for dual-period indicators | 5-200, default ~26 | `MACD`, `APO`, `STOCH` |
| `matype` | `int` | Moving average type (0-8) | See MA_Type enum | `BBANDS`, `STOCH`, `APO` |
| `nbdevup` / `nbdevdn` | `double` | Standard deviation multipliers | 0.0-10.0, default 2.0 | `BBANDS`, `ACCBANDS` |
| `penetration` | `double` | Penetration threshold | 0.0-1.0, default ~0.3 | `CDLABANDONEDBABY`, `CDLDARKCLOUDCOVER` |

**Default Parameter Behavior**: Most parameters have sensible defaults. If omitted or set to their sentinel values (e.g., `-2**31` for integers, `-4e37` for floats), the TA-Lib C library applies its default values. Common defaults include:
- `timeperiod=14` for most single-period indicators
- `timeperiod=30` for some moving averages
- `fastperiod=12, slowperiod=26` for MACD
- `nbdevup=2.0, nbdevdn=2.0` for Bollinger Bands

**Sources:** [talib/_func.pxi:144-700](), [README.md:425-437]()

### MA_Type Enumeration

Many indicators accept a `matype` parameter specifying the moving average calculation method:

```python
from talib import MA_Type

# Available moving average types
MA_Type.SMA = 0      # Simple Moving Average
MA_Type.EMA = 1      # Exponential Moving Average  
MA_Type.WMA = 2      # Weighted Moving Average
MA_Type.DEMA = 3     # Double Exponential Moving Average
MA_Type.TEMA = 4     # Triple Exponential Moving Average
MA_Type.TRIMA = 5    # Triangular Moving Average
MA_Type.KAMA = 6     # Kaufman Adaptive Moving Average
MA_Type.MAMA = 7     # MESA Adaptive Moving Average
MA_Type.T3 = 8       # Triple Exponential Moving Average (T3)

# Example: Bollinger Bands with EMA instead of default SMA
upper, middle, lower = talib.BBANDS(close, timeperiod=20, matype=MA_Type.EMA)

# Example: APO with T3 moving average
apo = talib.APO(close, fastperiod=12, slowperiod=26, matype=MA_Type.T3)
```

**Sources:** [README.md:421-431]()

## Input and Output Patterns

Technical indicators follow predictable patterns for inputs and outputs, which helps with understanding and using the complete indicator library.

**Common Input/Output Patterns**
```mermaid
graph TB
    subgraph "Single Input Indicators"
        SI["Single price array"]
        SI_EX["SMA(close)<br/>RSI(close)<br/>MOM(close)"]
    end
    
    subgraph "OHLC Input Indicators"
        OHLC["Open, High, Low, Close"]
        OHLC_EX["CDL2CROWS(o,h,l,c)<br/>CDLDOJI(o,h,l,c)"]
    end
    
    subgraph "HLC Input Indicators"
        HLC["High, Low, Close"]
        HLC_EX["ADX(h,l,c)<br/>ATR(h,l,c)<br/>CCI(h,l,c)"]
    end
    
    subgraph "Single Output"
        SO["Single numpy array"]
        SO_EX["SMA -> array<br/>RSI -> array"]
    end
    
    subgraph "Multiple Output"
        MO["Tuple of arrays"]
        MO_EX["BBANDS -> (upper, mid, lower)<br/>MACD -> (macd, signal, hist)"]
    end
    
    SI --> SI_EX
    OHLC --> OHLC_EX
    HLC --> HLC_EX
    SO --> SO_EX
    MO --> MO_EX
```

**Sources:** [README.md:412-437](), [talib/_func.pxi:144-1860]()

### Output Type Classification

| Output Type | Description | Return Value | Example Functions |
|-------------|-------------|--------------|-------------------|
| Single Real | One floating-point array | `np.ndarray` | `SMA`, `EMA`, `RSI`, `ADX` |
| Multiple Real | Multiple floating-point arrays | `tuple[np.ndarray, ...]` | `BBANDS` (3), `MACD` (3), `STOCH` (2) |
| Integer | Pattern detection flags | `np.ndarray` of int32 | All `CDL*` functions (-100, 0, 100) |

**Sources:** [talib/_func.pxi:121-139]()

## Parameter Types

Technical indicators accept various parameter types that control calculation behavior. Understanding these parameter patterns helps with using the complete indicator library efficiently.

### Common Parameter Types

| Parameter | Type | Purpose | Example Functions |
|-----------|------|---------|-------------------|
| `timeperiod` | `int` | Number of periods for calculation | `SMA`, `RSI`, `ADX`, `ATR` |
| `fastperiod` / `slowperiod` | `int` | Dual period specifications | `MACD`, `APO`, `PPO`, `STOCH` |
| `matype` | `int` | Moving average type (0-8) | `BBANDS`, `APO`, `STOCH` |
| `nbdevup` / `nbdevdn` | `float` | Standard deviation multipliers | `BBANDS` |
| `penetration` | `float` | Penetration threshold for patterns | `CDLABANDONEDBABY`, `CDLDARKCLOUDCOVER` |

**Sources:** [README.md:412-437]()

### MA_Type Enumeration Values

Many indicators accept a `matype` parameter using the `MA_Type` enumeration:

```python
from talib import MA_Type

# Available moving average types
MA_Type.SMA = 0      # Simple Moving Average
MA_Type.EMA = 1      # Exponential Moving Average  
MA_Type.WMA = 2      # Weighted Moving Average
MA_Type.DEMA = 3     # Double Exponential Moving Average
MA_Type.TEMA = 4     # Triple Exponential Moving Average
MA_Type.TRIMA = 5    # Triangular Moving Average
MA_Type.KAMA = 6     # Kaufman Adaptive Moving Average
MA_Type.MAMA = 7     # MESA Adaptive Moving Average
MA_Type.T3 = 8       # Triple Exponential Moving Average (T3)

# Example usage
upper, middle, lower = talib.BBANDS(close, matype=MA_Type.EMA)
```

**Sources:** [README.md:421-431]()


## Usage with Different Data Types

While indicators fundamentally operate on NumPy arrays, the wrapper layer provides transparent support for pandas and polars data structures through the `_wrapper` function in [talib/__init__.py]().

```python
import numpy as np
import pandas as pd
import talib

# NumPy array (native)
close_np = np.random.random(100)
sma_np = talib.SMA(close_np, timeperiod=20)  # Returns np.ndarray

# Pandas Series (automatically converted)
close_pd = pd.Series(close_np)
sma_pd = talib.SMA(close_pd, timeperiod=20)  # Returns pd.Series with same index

# The conversion is transparent:
# 1. Input pd.Series -> converted to np.ndarray
# 2. Indicator calculated on np.ndarray  
# 3. Output np.ndarray -> converted back to pd.Series
# 4. Original index preserved
```

This wrapper behavior is documented in detail in [Data Format Support](#3.4).

**Sources:** [README.md:397-437]()

## Next Steps

- **[Indicator Categories](#4.1)** - Complete listings of all functions in each category with descriptions and parameter details
- **[Common Usage Patterns](#4.2)** - Practical examples showing typical usage patterns with real market data scenarios
- **[APIs](#3)** - Learn about the three API paradigms for accessing indicators (Function, Abstract, Streaming)
- **[Function API](#3.1)** - Direct function call interface with NumPy arrays
- **[Abstract API](#3.2)** - Dynamic instantiation with DataFrame support

## Lookback Periods and Output Structure

All technical indicators require a minimum number of historical data points (the "lookback period") before they can produce valid output values. Understanding lookback behavior is essential for correct interpretation of indicator results.

**Lookback Period Behavior**
```mermaid
graph LR
    subgraph "Input Array (100 elements)"
        I["close[0...99]"]
    end
    
    subgraph "Indicator Calculation"
        LOOKBACK["SMA(close, timeperiod=30)<br/>Requires 29 prior values"]
    end
    
    subgraph "Output Array Structure"
        NAN_REGION["Indices 0-28: NaN<br/>(Insufficient data)"]
        VALID_REGION["Indices 29-99: Valid values<br/>(Sufficient history)"]
    end
    
    I --> LOOKBACK
    LOOKBACK --> NAN_REGION
    LOOKBACK --> VALID_REGION
```

**Sources:** [README.md:439-466](), [talib/_func.pxi:59-140]()

### Understanding Lookback Requirements

The lookback period varies by indicator and its parameters:

```python
import numpy as np
import talib

close = np.random.random(100)

# Example 1: SMA with timeperiod=30 requires 29 prior values
sma30 = talib.SMA(close, timeperiod=30)
print(f"First valid index: 29")
print(f"NaN values: {np.isnan(sma30[:29]).all()}")   # True
print(f"Valid values: {np.isnan(sma30[29:]).any()}")  # False

# Example 2: RSI with timeperiod=14 requires 14 prior values  
rsi14 = talib.RSI(close, timeperiod=14)
print(f"First valid index: 14")

# Example 3: MACD has longer lookback due to multiple periods
macd, signal, hist = talib.MACD(close, fastperiod=12, slowperiod=26, signalperiod=9)
print(f"MACD lookback: ~33 (slowperiod + signalperiod)")
```

### Common Lookback Periods

| Indicator | Typical Parameters | Lookback Period | Formula |
|-----------|-------------------|-----------------|---------|
| `SMA` | `timeperiod=N` | N-1 | Requires N-1 prior values |
| `EMA` | `timeperiod=N` | N-1 | Requires N-1 prior values |
| `RSI` | `timeperiod=14` | ~14 | Internal smoothing requires timeperiod |
| `MACD` | `fastperiod=12, slowperiod=26, signalperiod=9` | ~33 | slowperiod + signalperiod - 1 |
| `BBANDS` | `timeperiod=20` | 19 | Based on MA timeperiod |
| `STOCH` | `fastk_period=5, slowk_period=3, slowd_period=3` | ~8 | Sum of all periods |
| `ATR` | `timeperiod=14` | 14 | Requires timeperiod for smoothing |

**Sources:** [talib/_func.pxi:121-140]()

### NaN Handling in Input Data

The library automatically handles NaN values in input data by finding the first valid (non-NaN) index:

```python
import numpy as np
import talib

# Input with leading NaN values
close = np.array([np.nan, np.nan, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0])

# SMA with timeperiod=3 
sma = talib.SMA(close, timeperiod=3)

# Output structure:
# Indices 0-1: NaN (input has NaN)
# Indices 2-4: NaN (lookback period for SMA)
# Indices 5-9: Valid SMA calculations

# The function skips input NaN values and calculates from first valid data
print(np.isnan(sma[:5]))  # All True
print(np.isnan(sma[5:]))  # All False (valid calculations)
```

This behavior is implemented by `check_begidx*()` functions in [talib/_func.pxi:59-119](), which scan the input arrays to find the first index where all required inputs have non-NaN values.

**Sources:** [README.md:439-466](), [talib/_func.pxi:59-119]()

## Output Patterns

Indicator functions return either single arrays or tuples of arrays, depending on whether they produce one or multiple related output values. Additionally, pattern recognition functions use a special integer output encoding.

**Output Type Patterns**
```mermaid
graph TB
    INDICATORS["Technical Indicators"]
    
    subgraph "Single Real Output"
        SINGLE["Most indicators<br/>~130 functions"]
        S_EX["SMA, RSI, ADX, ATR<br/>Returns: np.ndarray"]
    end
    
    subgraph "Multiple Real Outputs"
        MULTIPLE["Composite indicators<br/>~20 functions"]
        M_EX["BBANDS: (upper, middle, lower)<br/>MACD: (macd, signal, hist)<br/>STOCH: (slowk, slowd)"]
    end
    
    subgraph "Integer Pattern Outputs"
        PATTERN["Pattern recognition<br/>61 functions"]
        P_EX["All CDL* functions<br/>Returns: np.ndarray[int32]<br/>Values: -100, 0, +100"]
    end
    
    INDICATORS --> SINGLE
    INDICATORS --> MULTIPLE
    INDICATORS --> PATTERN
    
    SINGLE --> S_EX
    MULTIPLE --> M_EX
    PATTERN --> P_EX
```

**Sources:** [README.md:412-548](), [talib/_func.pxi:121-139]()

### Output Type Reference

| Output Pattern | Count | Return Type | Value Range | Examples |
|----------------|-------|-------------|-------------|----------|
| Single real array | ~130 | `np.ndarray` (float64) | Continuous values | `SMA`, `EMA`, `RSI`, `ADX`, `ATR` |
| Tuple of 2 arrays | ~10 | `tuple[np.ndarray, np.ndarray]` | Continuous values | `AROON`, `STOCH`, `STOCHF`, `MAMA` |
| Tuple of 3 arrays | ~5 | `tuple[np.ndarray, np.ndarray, np.ndarray]` | Continuous values | `BBANDS`, `MACD`, `MACDEXT`, `ACCBANDS` |
| Integer array | 61 | `np.ndarray` (int32) | -100, 0, or +100 | All `CDL*` pattern functions |

**Sources:** [talib/_func.pxi:121-139]()

### Pattern Recognition Output Values

All candlestick pattern recognition functions (`CDL*`) return integer arrays with three possible values:

| Value | Meaning | Interpretation |
|-------|---------|----------------|
| `+100` | Bullish pattern detected | Pattern suggests upward price movement |
| `0` | No pattern detected | No recognizable candlestick pattern at this index |
| `-100` | Bearish pattern detected | Pattern suggests downward price movement |

```python
import numpy as np
import talib

# Generate sample OHLC data
open = np.random.random(100) * 100
high = np.random.random(100) * 100 + 5
low = np.random.random(100) * 100 - 5
close = np.random.random(100) * 100

# Detect Doji patterns
doji = talib.CDLDOJI(open, high, low, close)

# Find bullish Doji occurrences
bullish_doji_indices = np.where(doji == 100)[0]
print(f"Bullish Doji at indices: {bullish_doji_indices}")

# Find bearish Doji occurrences
bearish_doji_indices = np.where(doji == -100)[0]
print(f"Bearish Doji at indices: {bearish_doji_indices}")

# Find any Doji (bullish or bearish)
any_doji_indices = np.where(doji != 0)[0]
print(f"Any Doji at indices: {any_doji_indices}")
```

**Sources:** [README.md:659-735](), [talib/_func.pxi:768-end]()

### Multi-Output Indicator Examples

Some indicators return multiple related output arrays as tuples:

```python
import numpy as np
import talib

close = np.random.random(100)
high = np.random.random(100) + 1
low = np.random.random(100) - 1

# Bollinger Bands returns 3 arrays
upperband, middleband, lowerband = talib.BBANDS(close, timeperiod=20)

# MACD returns 3 arrays
macd, macdsignal, macdhist = talib.MACD(close, fastperiod=12, slowperiod=26, signalperiod=9)

# Stochastic returns 2 arrays
slowk, slowd = talib.STOCH(high, low, close, 
                            fastk_period=5, 
                            slowk_period=3, 
                            slowd_period=3)

# AROON returns 2 arrays
aroondown, aroonup = talib.AROON(high, low, timeperiod=14)
```

When functions return multiple outputs, they are always returned as tuples in a consistent order documented in the function's docstring.

**Sources:** [README.md:412-437]()

## Moving Average Types

Many indicators accept a `matype` parameter that specifies the moving average calculation method using the `MA_Type` enumeration.

```mermaid
graph TB
    subgraph "MA_Type Enumeration"
        SMA["MA_Type.SMA = 0<br/>Simple Moving Average"]
        EMA["MA_Type.EMA = 1<br/>Exponential Moving Average"] 
        WMA["MA_Type.WMA = 2<br/>Weighted Moving Average"]
        DEMA["MA_Type.DEMA = 3<br/>Double Exponential MA"]
        TEMA["MA_Type.TEMA = 4<br/>Triple Exponential MA"]
        TRIMA["MA_Type.TRIMA = 5<br/>Triangular Moving Average"]
        KAMA["MA_Type.KAMA = 6<br/>Kaufman Adaptive MA"]
        MAMA["MA_Type.MAMA = 7<br/>MESA Adaptive MA"]
        T3["MA_Type.T3 = 8<br/>Triple Exponential T3"]
    end
    
    subgraph "Usage Examples"
        BB["talib.BBANDS(close,<br/>matype=MA_Type.EMA)"]
        APO["talib.APO(close,<br/>matype=MA_Type.T3)"]
        STOCH["talib.STOCH(high, low, close,<br/>slowk_matype=MA_Type.SMA)"]
    end
    
    SMA --> BB
    T3 --> APO
    SMA --> STOCH
```

**Sources:** [talib/_ta_lib.pyi:6-16](), [README.md:421-424]()

## Common Usage Patterns

Technical indicators follow predictable usage patterns based on their input requirements and output characteristics.

### Single Input, Single Output
```python
# Simple indicators requiring only one price series
rsi = talib.RSI(close, timeperiod=14)
sma = talib.SMA(close, timeperiod=20)
momentum = talib.MOM(close, timeperiod=10)
```

### Multiple Input, Single Output
```python
# Indicators requiring OHLC data
adx = talib.ADX(high, low, close, timeperiod=14)
cci = talib.CCI(high, low, close, timeperiod=14)
willr = talib.WILLR(high, low, close, timeperiod=14)
```

### Multiple Input, Multiple Output
```python
# Indicators returning multiple related values
upperband, middleband, lowerband = talib.BBANDS(close)
macd, macdsignal, macdhist = talib.MACD(close)
slowk, slowd = talib.STOCH(high, low, close)
```

**Sources:** [README.md:405-430](), [README.md:412-430]()

This technical indicators system provides a comprehensive suite of financial analysis tools through a consistent, well-structured interface that maintains compatibility with the underlying TA-Lib C library while offering Python-native conveniences.

---

