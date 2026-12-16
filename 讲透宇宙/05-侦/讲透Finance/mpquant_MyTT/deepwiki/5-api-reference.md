<!-- source: DeepWiki mcp.deepwiki.com · repo mpquant/MyTT · page 5 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)
- [README.md](README.md)

</details>



This document provides a comprehensive reference of all functions available in the MyTT library. MyTT (My-麦语言-T通达信-T同花顺) is a Python library that implements technical indicators commonly used in stock market analysis, with particular focus on compatibility with Chinese trading platforms like 通达信 (TongDaXin) and 同花顺 (TongHuaShun).

For a general overview of the library, see [Overview](#1). For specific examples of using these functions in practice, refer to [Quick Start Guide](#1.2).

## Function Hierarchy Overview

The MyTT library is organized in a three-level hierarchical structure:

```mermaid
flowchart TD
    subgraph "Level 0: Core Utility Functions"
        L0A["Math Operations<br>(RD, ABS, LN, etc.)"]
        L0B["Series Operations<br>(REF, DIFF, SUM, etc.)"]
        L0C["Moving Averages<br>(MA, EMA, SMA, WMA)"]
        L0D["Min/Max Functions<br>(HHV, LLV, MAX, MIN)"]
        L0E["Statistics<br>(STD, AVEDEV, SLOPE)"]
    end
    
    subgraph "Level 1: Application Functions"
        L1A["Condition Testing<br>(COUNT, EVERY, EXIST)"]
        L1B["Period Analysis<br>(BARSLAST, BARSLASTCOUNT)"]
        L1C["Crossover Detection<br>(CROSS, LONGCROSS)"]
        L1D["Range Functions<br>(TOPRANGE, LOWRANGE)"]
    end
    
    subgraph "Level 2: Technical Indicators"
        L2A["Trend Indicators<br>(MACD, TRIX, BIAS)"]
        L2B["Oscillators<br>(RSI, KDJ, CCI)"]
        L2C["Volatility<br>(BOLL, ATR, KTN)"]
        L2D["Volume<br>(OBV, MFI, VR)"]
    end
    
    L0A & L0B & L0C & L0D & L0E --> L1A & L1B & L1C & L1D
    L1A & L1B & L1C & L1D --> L2A & L2B & L2C & L2D
```

Sources: [MyTT.py:21-143](), [README.md:87-146]()

## Function Call Flow

This diagram illustrates how data flows through the MyTT function hierarchy when calculating technical indicators:

```mermaid
sequenceDiagram
    participant UD as "User Data<br>(OHLCV Arrays)"
    participant L0 as "Level 0<br>Core Functions"
    participant L1 as "Level 1<br>Application Functions"
    participant L2 as "Level 2<br>Indicators"
    participant UR as "User Results"

    Note over UD: Example: df.close.values
    UD->>L0: Input to basic operations
    Note over L0: e.g., MA(CLOSE, 5)
    L0->>L1: Processed by Level 1
    Note over L1: e.g., CROSS(MA5, MA10)
    L1->>L2: Used in indicators
    Note over L2: e.g., MACD, RSI, BOLL
    L2->>UR: Return indicator values
    Note over UR: Typically multiple<br>series as tuple
```

Sources: [MyTT.py:143-282](), [README.md:180-301]()

## Level 0: Core Utility Functions

These are the fundamental functions that serve as building blocks for all higher-level functions.

### Mathematical Operations

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `RD(N, D=3)` | Round to D decimal places | N: value or array, D: decimal places | Rounded value or array |
| `RET(S, N=1)` | Return the Nth-to-last value in array S | S: array, N: position from end | Single value |
| `ABS(S)` | Absolute value | S: value or array | Absolute value or array |
| `LN(S)` | Natural logarithm | S: value or array | Log value or array |
| `POW(S, N)` | Power function | S: base value/array, N: exponent | Power result |
| `SQRT(S)` | Square root | S: value or array | Square root result |
| `SIN(S)` | Sine function | S: value or array (radians) | Sine value or array |
| `COS(S)` | Cosine function | S: value or array (radians) | Cosine value or array |
| `TAN(S)` | Tangent function | S: value or array (radians) | Tangent value or array |
| `MAX(S1, S2)` | Maximum of two arrays | S1, S2: arrays of same length | Array of maximums |
| `MIN(S1, S2)` | Minimum of two arrays | S1, S2: arrays of same length | Array of minimums |
| `IF(S, A, B)` | Conditional choice | S: boolean array, A: true result, B: false result | Array of selections |

Sources: [MyTT.py:22-33]()

### Series Operations

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `REF(S, N=1)` | Reference to previous value | S: array, N: periods back | Shifted array with NaN |
| `DIFF(S, N=1)` | Difference between values | S: array, N: difference interval | Differenced array |
| `SUM(S, N)` | N-period sum or cumulative sum | S: array, N: periods (0 for cumulative) | Sum array |
| `CONST(S)` | Create constant array | S: array | Array filled with S's last value |

Sources: [MyTT.py:36-49]()

### Min/Max and Range Functions

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `HHV(S, N)` | Highest high value | S: array, N: periods | N-period maximum array |
| `LLV(S, N)` | Lowest low value | S: array, N: periods | N-period minimum array |
| `HHVBARS(S, N)` | Periods since highest value | S: array, N: lookback periods | Periods count array |
| `LLVBARS(S, N)` | Periods since lowest value | S: array, N: lookback periods | Periods count array |

Sources: [MyTT.py:51-61]()

### Moving Averages

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `MA(S, N)` | Simple moving average | S: array, N: periods | N-period MA array |
| `EMA(S, N)` | Exponential moving average | S: array, N: periods | N-period EMA array |
| `SMA(S, N, M=1)` | Chinese-style SMA | S: array, N: periods, M: weight | SMA array |
| `WMA(S, N)` | Weighted moving average | S: array, N: periods | WMA array |
| `DMA(S, A)` | Dynamic moving average | S: array, A: alpha or alpha array | DMA array |

Sources: [MyTT.py:63-79]()

### Statistics Functions

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `STD(S, N)` | Standard deviation | S: array, N: periods | STD array |
| `AVEDEV(S, N)` | Average absolute deviation | S: array, N: periods | AVEDEV array |
| `SLOPE(S, N)` | Linear regression slope | S: array, N: periods | Slope array |
| `FORCAST(S, N)` | Linear regression forecast | S: array, N: periods | Forecast array |
| `LAST(S, A, B)` | Test if condition held from A to B periods ago | S: bool array, A: start, B: end | Boolean array |

Sources: [MyTT.py:42-92]()

## Level 1: Application Functions

These functions build on Level 0 functions to provide more complex analysis capabilities.

### Condition Testing

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `COUNT(S, N)` | Count of True in last N periods | S: boolean array, N: periods | Count array |
| `EVERY(S, N)` | Test if True for all of last N periods | S: boolean array, N: periods | Boolean array |
| `EXIST(S, N)` | Test if True for any of last N periods | S: boolean array, N: periods | Boolean array |
| `FILTER(S, N)` | Filter out signals for next N periods after S is True | S: boolean array, N: periods | Filtered boolean array |
| `BETWEEN(S, A, B)` | Test if S is between A and B | S, A, B: arrays | Boolean array |

Sources: [MyTT.py:94-130]()

### Period Analysis

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `BARSLAST(S)` | Periods since last True | S: boolean array | Periods count array |
| `BARSLASTCOUNT(S)` | Count of consecutive True periods | S: boolean array | Count array |
| `BARSSINCEN(S, N)` | Periods since first True in N periods | S: boolean array, N: periods | Periods count array |
| `TOPRANGE(S)` | Periods since value was exceeded | S: array | Periods count array |
| `LOWRANGE(S)` | Periods since value was undercut | S: array | Periods count array |

Sources: [MyTT.py:107-140]()

### Crossover Detection

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `CROSS(S1, S2)` | True when S1 crosses above S2 | S1, S2: arrays | Boolean array |
| `LONGCROSS(S1, S2, N)` | True when S1 crosses above S2 after being below for N periods | S1, S2: arrays, N: periods | Boolean array |
| `VALUEWHEN(S, X)` | Value of X when S was last True | S: boolean array, X: value array | Value array |

Sources: [MyTT.py:120-127]()

## Level 2: Technical Indicators

These are complete technical indicators built using Level 0 and Level 1 functions. They typically return multiple values (often as tuples).

### Trend Indicators

```mermaid
graph TD
    subgraph "Trend Indicators Implementation"
        MACD_fn["MACD(CLOSE, SHORT, LONG, M)"]
        BIAS_fn["BIAS(CLOSE, L1, L2, L3)"]
        TRIX_fn["TRIX(CLOSE, M1, M2)"]
        BBI_fn["BBI(CLOSE, M1, M2, M3, M4)"]
        DMI_fn["DMI(CLOSE, HIGH, LOW, M1, M2)"]
        MTM_fn["MTM(CLOSE, N, M)"]
        ROC_fn["ROC(CLOSE, N, M)"]
        EXPMA_fn["EXPMA(CLOSE, N1, N2)"]
        DPO_fn["DPO(CLOSE, M1, M2, M3)"]
        DFMA_fn["DFMA(CLOSE, N1, N2, M)"]
    end
    
    subgraph "Core Functions Used"
        EMA_fn["EMA()"]
        MA_fn["MA()"]
        SUM_fn["SUM()"]
        REF_fn["REF()"]
        MAX_fn["MAX()"]
        ABS_fn["ABS()"]
    end
    
    EMA_fn --> MACD_fn
    EMA_fn --> TRIX_fn
    MA_fn --> BIAS_fn
    MA_fn --> BBI_fn
    MA_fn --> DMI_fn
    MA_fn --> MTM_fn
    MA_fn --> ROC_fn
    EMA_fn --> EXPMA_fn
    MA_fn --> DPO_fn
    MA_fn --> DFMA_fn
    REF_fn --> MTM_fn
    REF_fn --> ROC_fn
    REF_fn --> MACD_fn
    MAX_fn --> DMI_fn
    ABS_fn --> DMI_fn
    SUM_fn --> DMI_fn
```

Sources: [MyTT.py:144-147](), [MyTT.py:163-167](), [MyTT.py:188-189](), [MyTT.py:191-199](), [MyTT.py:211-215](), [MyTT.py:231-242](), [MyTT.py:244-246](), [MyTT.py:253-258]()

| Indicator | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `MACD(CLOSE, SHORT=12, LONG=26, M=9)` | Moving Average Convergence Divergence | CLOSE: array, SHORT/LONG/M: periods | (DIF, DEA, MACD) |
| `BIAS(CLOSE, L1=6, L2=12, L3=24)` | Bias ratio (price deviation) | CLOSE: array, L1/L2/L3: periods | (BIAS1, BIAS2, BIAS3) |
| `TRIX(CLOSE, M1=12, M2=20)` | Triple Exponential Average | CLOSE: array, M1/M2: periods | (TRIX, TRMA) |
| `BBI(CLOSE, M1=3, M2=6, M3=12, M4=20)` | Bull and Bear Index | CLOSE: array, M1-M4: periods | BBI array |
| `DMI(CLOSE, HIGH, LOW, M1=14, M2=6)` | Directional Movement Index | CLOSE/HIGH/LOW: arrays, M1/M2: periods | (PDI, MDI, ADX, ADXR) |
| `MTM(CLOSE, N=12, M=6)` | Momentum | CLOSE: array, N/M: periods | (MTM, MTMMA) |
| `ROC(CLOSE, N=12, M=6)` | Rate of Change | CLOSE: array, N/M: periods | (ROC, MAROC) |
| `EXPMA(CLOSE, N1=12, N2=50)` | Exponential Moving Average | CLOSE: array, N1/N2: periods | (EMA1, EMA2) |
| `DPO(CLOSE, M1=20, M2=10, M3=6)` | Detrended Price Oscillator | CLOSE: array, M1/M2/M3: periods | (DPO, MADPO) |
| `DFMA(CLOSE, N1=10, N2=50, M=10)` | Difference of Moving Averages | CLOSE: array, N1/N2/M: periods | (DIF, DIFMA) |

### Oscillators and Momentum Indicators

| Indicator | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `RSI(CLOSE, N=24)` | Relative Strength Index | CLOSE: array, N: periods | RSI array |
| `KDJ(CLOSE, HIGH, LOW, N=9, M1=3, M2=3)` | KDJ Stochastic Oscillator | CLOSE/HIGH/LOW: arrays, N/M1/M2: parameters | (K, D, J) |
| `WR(CLOSE, HIGH, LOW, N=10, N1=6)` | Williams %R | CLOSE/HIGH/LOW: arrays, N/N1: periods | (WR, WR1) |
| `CCI(CLOSE, HIGH, LOW, N=14)` | Commodity Channel Index | CLOSE/HIGH/LOW: arrays, N: periods | CCI array |
| `PSY(CLOSE, N=12, M=6)` | Psychological Line | CLOSE: array, N/M: periods | (PSY, PSYMA) |
| `BRAR(OPEN, CLOSE, HIGH, LOW, M1=26)` | BR and AR Index | OPEN/CLOSE/HIGH/LOW: arrays, M1: periods | (AR, BR) |
| `CR(CLOSE, HIGH, LOW, N=20)` | Continuation Rate | CLOSE/HIGH/LOW: arrays, N: periods | CR array |
| `ASI(OPEN, CLOSE, HIGH, LOW, M1=26, M2=10)` | Accumulation Swing Index | OPEN/CLOSE/HIGH/LOW: arrays, M1/M2: periods | (ASI, ASIT) |

Sources: [MyTT.py:149-152](), [MyTT.py:154-156](), [MyTT.py:158-161](), [MyTT.py:175-182](), [MyTT.py:221-223](), [MyTT.py:235-238](), [MyTT.py:268-274]()

### Volatility Indicators

| Indicator | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `BOLL(CLOSE, N=20, P=2)` | Bollinger Bands | CLOSE: array, N: periods, P: std multiplier | (UPPER, MID, LOWER) |
| `ATR(CLOSE, HIGH, LOW, N=20)` | Average True Range | CLOSE/HIGH/LOW: arrays, N: periods | ATR array |
| `KTN(CLOSE, HIGH, LOW, N=20, M=10)` | Keltner Channel | CLOSE/HIGH/LOW: arrays, N/M: periods | (UPPER, MID, LOWER) |
| `TAQ(HIGH, LOW, N)` | Turtle Trading Channel | HIGH/LOW: arrays, N: periods | (UP, MID, DOWN) |
| `EMV(HIGH, LOW, VOL, N=14, M=9)` | Ease of Movement | HIGH/LOW/VOL: arrays, N/M: periods | (EMV, MAEMV) |
| `MASS(HIGH, LOW, N1=9, N2=25, M=6)` | Mass Index | HIGH/LOW: arrays, N1/N2/M: periods | (MASS, MA_MASS) |
| `XSII(CLOSE, HIGH, LOW, N=102, M=7)` | XS II Channel | CLOSE/HIGH/LOW: arrays, N/M: parameters | (TD1, TD2, TD3, TD4) |

Sources: [MyTT.py:169-173](), [MyTT.py:184-186](), [MyTT.py:201-203](), [MyTT.py:205-209](), [MyTT.py:225-228](), [MyTT.py:248-251](), [MyTT.py:276-281]()

### Volume Indicators

| Indicator | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `OBV(CLOSE, VOL)` | On-Balance Volume | CLOSE/VOL: arrays | OBV array |
| `MFI(CLOSE, HIGH, LOW, VOL, N=14)` | Money Flow Index | CLOSE/HIGH/LOW/VOL: arrays, N: periods | MFI array |
| `VR(CLOSE, VOL, M1=26)` | Volume Ratio | CLOSE/VOL: arrays, M1: periods | VR array |

Sources: [MyTT.py:260-266](), [MyTT.py:217-219]()

## Usage Examples

### Basic Function Usage

```python
# Access the last value of an indicator
MA5 = MA(CLOSE, 5)
last_value = RET(MA5)  # Same as MA5[-1]

# Check for a crossover
is_golden_cross = RET(CROSS(MA(CLOSE, 5), MA(CLOSE, 10)))

# Test if conditions have been true
bullish_5days = EVERY(CLOSE > OPEN, 5)
```

### Technical Indicator Examples

```python
# Calculate MACD values
DIF, DEA, MACD_line = MACD(CLOSE)

# Get Bollinger Bands
upper, middle, lower = BOLL(CLOSE)

# Calculate RSI
rsi = RSI(CLOSE, 14)
```

Sources: [README.md:48-61](), [README.md:180-301]()

## Compatibility Notes

The library is designed to be compatible with formulas from Chinese trading platforms:

1. Python syntax differences from trading platforms:
   - Use `=` instead of `:=` for assignment
   - Use `&` for logical AND instead of `AND`
   - Use `|` for logical OR instead of `OR`

2. Formula conversion examples:
   ```
   # TongDaXin: VAR1:=(C>REF(C,1) AND C>REF(C,2))
   # Python: VAR1 = (CLOSE>REF(CLOSE,1)) & (CLOSE>REF(CLOSE,2))
   
   # TongDaXin: C > MA(C, 10) AND MA(C, 10) > MA(C, 20)
   # Python: (CLOSE > MA(CLOSE, 10)) & (MA(CLOSE, 10) > MA(CLOSE, 20))
   ```

Sources: [README.md:307-319]()

The implementation aims to produce identical results to TongDaXin and TongHuaShun platforms, typically matching to two decimal places.

Sources: [README.md:19](), [MyTT.py:1-4]()

---

