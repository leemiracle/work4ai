<!-- source: DeepWiki mcp.deepwiki.com · repo mpquant/MyTT · page 3 Technical Indicators Reference · fetched 2026-11-12 -->

# Technical Indicators Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)
- [README.md](README.md)

</details>



This page provides a comprehensive reference for all technical indicators available in the MyTT library. For information about the library's architecture and function hierarchy, see [Core Library Architecture](#2). For implementation details of core functions used by these indicators, see [Level 0: Core Utility Functions](#2.1) and [Level 1: Application Functions](#2.2).

## Introduction

MyTT implements a wide range of technical indicators commonly used in stock market analysis. These indicators are designed to be compatible with Chinese trading platforms like TongDaXin (通达信) and TongHuaShun (同花顺), making it easy to port indicator formulas from these platforms to Python.

All indicators in the library are built on a three-level hierarchical architecture, with Level 2 (technical indicators) being implemented using Level 0 (core utility functions) and Level 1 (application functions).

## Indicator Organization

The technical indicators in MyTT are organized into four main categories:

| Category | Purpose | Examples |
|----------|---------|----------|
| Trend Indicators | Identify and follow market trends | MACD, DMI, BIAS, TRIX |
| Oscillators | Show overbought/oversold conditions | RSI, KDJ, CCI, WR |
| Volatility Indicators | Measure the rate of price movement | BOLL, ATR, KTN |
| Volume Indicators | Use volume data to confirm price movements | OBV, MFI, VR |

## Technical Indicator Architecture

### Indicator Category Hierarchy

```mermaid
flowchart TD
    subgraph "Technical Indicator Categories"
        root["MyTT Indicators"]
        
        trend["Trend Indicators"]
        oscillators["Oscillators"]
        volatility["Volatility Indicators"]
        volume["Volume Indicators"]
        
        root --> trend
        root --> oscillators
        root --> volatility
        root --> volume
        
        trend1["MACD, BIAS, TRIX, DMI"]
        trend2["BBI, DFMA, MTM, ROC, EXPMA"]
        trend --> trend1
        trend --> trend2
        
        osc1["RSI, KDJ, CCI, WR"]
        osc2["PSY, DPO, BRAR, ASI"]
        oscillators --> osc1
        oscillators --> osc2
        
        vol1["BOLL, ATR, KTN"]
        vol2["TAQ, MASS, XSII"]
        volatility --> vol1
        volatility --> vol2
        
        vm1["OBV, MFI, VR"]
        vm2["EMV, CR"]
        volume --> vm1
        volume --> vm2
    end
```

Sources: [MyTT.py:143-283]()

### Implementation Building Blocks

```mermaid
flowchart TD
    subgraph "Input Data"
        ID["OHLCV Price Data"]
    end
    
    subgraph "Level 0: Core Functions"
        L0A["Mathematical Functions<br>RD, ABS, LN, etc."]
        L0B["Series Operations<br>REF, DIFF, SUM, etc."]
        L0C["Moving Averages<br>MA, EMA, SMA, WMA"]
        L0D["Min/Max Functions<br>HHV, LLV, MAX, MIN"]
    end
    
    subgraph "Level 1: Application Functions"
        L1A["Condition Testing<br>COUNT, EVERY, EXIST"]
        L1B["Crossover Detection<br>CROSS, LONGCROSS"]
        L1C["Period Analysis<br>BARSLAST, TOPRANGE"]
    end
    
    subgraph "Level 2: Technical Indicators"
        L2A["MACD()"]
        L2B["KDJ()"]
        L2C["RSI()"]
        L2D["BOLL()"]
        L2E["ATR()"]
        L2F["OBV()"]
    end
    
    ID --> L0A & L0B & L0C & L0D
    L0A & L0B & L0C & L0D --> L1A & L1B & L1C
    L1A & L1B & L1C --> L2A & L2B & L2C & L2D & L2E & L2F
```

Sources: [MyTT.py:21-141](), [MyTT.py:143-283]()

## Trend Indicators

Trend indicators help traders identify and follow the direction of market trends.

### MACD (Moving Average Convergence Divergence)

A trend-following momentum indicator showing the relationship between two moving averages.

**Calculation:**
```
DIF = EMA(CLOSE, SHORT) - EMA(CLOSE, LONG)
DEA = EMA(DIF, M)
MACD = (DIF - DEA) * 2
```

**Parameters:**
- `CLOSE`: Price series (usually close prices)
- `SHORT`: Short-term period (default: 12)
- `LONG`: Long-term period (default: 26)
- `M`: Signal line period (default: 9)

**Returns:**
- `DIF`: Difference line
- `DEA`: Signal line
- `MACD`: Histogram

**Implementation:** [MyTT.py:144-147]()

### BIAS (Bias Ratio)

Measures the deviation of the current price from its moving average.

**Calculation:**
```
BIAS1 = (CLOSE - MA(CLOSE, L1)) / MA(CLOSE, L1) * 100
BIAS2 = (CLOSE - MA(CLOSE, L2)) / MA(CLOSE, L2) * 100
BIAS3 = (CLOSE - MA(CLOSE, L3)) / MA(CLOSE, L3) * 100
```

**Parameters:**
- `CLOSE`: Price series
- `L1`, `L2`, `L3`: Time periods (defaults: 6, 12, 24)

**Returns:**
- `BIAS1`, `BIAS2`, `BIAS3`: Bias ratios for different periods

**Implementation:** [MyTT.py:163-167]()

### TRIX (Triple Exponential Average)

A momentum oscillator showing the percentage rate of change of a triple exponentially smoothed moving average.

**Calculation:**
```
TR = EMA(EMA(EMA(CLOSE, M1), M1), M1)
TRIX = (TR - REF(TR, 1)) / REF(TR, 1) * 100
TRMA = MA(TRIX, M2)
```

**Parameters:**
- `CLOSE`: Price series
- `M1`: EMA period (default: 12)
- `M2`: MA period (default: 20)

**Returns:**
- `TRIX`: TRIX line
- `TRMA`: TRIX moving average

**Implementation:** [MyTT.py:211-215]()

### DMI (Directional Movement Index)

Helps determine trend direction and strength through multiple components.

**Calculation:**
```
TR = SUM(MAX(MAX(HIGH - LOW, ABS(HIGH - REF(CLOSE, 1))), ABS(LOW - REF(CLOSE, 1))), M1)
HD = HIGH - REF(HIGH, 1)
LD = REF(LOW, 1) - LOW
DMP = SUM(IF((HD > 0) & (HD > LD), HD, 0), M1)
DMM = SUM(IF((LD > 0) & (LD > HD), LD, 0), M1)
PDI = DMP * 100 / TR
MDI = DMM * 100 / TR
ADX = MA(ABS(MDI - PDI) / (PDI + MDI) * 100, M2)
ADXR = (ADX + REF(ADX, M2)) / 2
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `M1`: DI period (default: 14)
- `M2`: ADX period (default: 6)

**Returns:**
- `PDI`: Positive Directional Indicator
- `MDI`: Negative Directional Indicator
- `ADX`: Average Directional Index
- `ADXR`: Average Directional Index Rating

**Implementation:** [MyTT.py:191-199]()

### BBI (Bull and Bear Index)

Combines multiple moving averages to reflect market trends.

**Calculation:**
```
BBI = (MA(CLOSE, M1) + MA(CLOSE, M2) + MA(CLOSE, M3) + MA(CLOSE, M4)) / 4
```

**Parameters:**
- `CLOSE`: Price series
- `M1`, `M2`, `M3`, `M4`: Periods (defaults: 3, 6, 12, 20)

**Returns:**
- `BBI`: Bull and Bear Index value

**Implementation:** [MyTT.py:188-189]()

### DFMA (Difference Moving Average)

Calculates the difference between two moving averages and smooths it.

**Calculation:**
```
DIF = MA(CLOSE, N1) - MA(CLOSE, N2)
DIFMA = MA(DIF, M)
```

**Parameters:**
- `CLOSE`: Price series
- `N1`, `N2`, `M`: Periods (defaults: 10, 50, 10)

**Returns:**
- `DIF`: Difference between moving averages
- `DIFMA`: Smoothed difference

**Implementation:** [MyTT.py:240-242]()

### MTM (Momentum)

Measures the amount that a security's price has changed over a given time period.

**Calculation:**
```
MTM = CLOSE - REF(CLOSE, N)
MTMMA = MA(MTM, M)
```

**Parameters:**
- `CLOSE`: Price series
- `N`, `M`: Periods (defaults: 12, 6)

**Returns:**
- `MTM`: Momentum
- `MTMMA`: Smoothed momentum

**Implementation:** [MyTT.py:244-246]()

### ROC (Rate of Change)

Measures the percentage change in price from one period to the next.

**Calculation:**
```
ROC = 100 * (CLOSE - REF(CLOSE, N)) / REF(CLOSE, N)
MAROC = MA(ROC, M)
```

**Parameters:**
- `CLOSE`: Price series
- `N`, `M`: Periods (defaults: 12, 6)

**Returns:**
- `ROC`: Rate of Change
- `MAROC`: Smoothed Rate of Change

**Implementation:** [MyTT.py:253-255]()

### EXPMA (Exponential Moving Average)

Calculates two exponential moving averages of different periods.

**Calculation:**
```
EXPMA1 = EMA(CLOSE, N1)
EXPMA2 = EMA(CLOSE, N2)
```

**Parameters:**
- `CLOSE`: Price series
- `N1`, `N2`: Periods (defaults: 12, 50)

**Returns:**
- `EXPMA1`: First exponential moving average
- `EXPMA2`: Second exponential moving average

**Implementation:** [MyTT.py:257-258]()

Sources: [MyTT.py:144-147](), [MyTT.py:163-167](), [MyTT.py:211-215](), [MyTT.py:191-199](), [MyTT.py:188-189](), [MyTT.py:240-242](), [MyTT.py:244-246](), [MyTT.py:253-255](), [MyTT.py:257-258]()

## Oscillators

Oscillators move between two extremes to indicate overbought or oversold conditions.

### RSI (Relative Strength Index)

Measures the magnitude of recent price changes to evaluate overbought or oversold conditions.

**Calculation:**
```
DIF = CLOSE - REF(CLOSE, 1)
RSI = SMA(MAX(DIF, 0), N) / SMA(ABS(DIF), N) * 100
```

**Parameters:**
- `CLOSE`: Price series
- `N`: Period (default: 24)

**Returns:**
- `RSI`: Relative Strength Index value

**Implementation:** [MyTT.py:154-156]()

### KDJ (Stochastic Oscillator)

A technical indicator used to analyze overbought or oversold conditions.

**Calculation:**
```
RSV = (CLOSE - LLV(LOW, N)) / (HHV(HIGH, N) - LLV(LOW, N)) * 100
K = EMA(RSV, (M1*2-1))
D = EMA(K, (M2*2-1))
J = K*3 - D*2
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `N`: RSV period (default: 9)
- `M1`, `M2`: Smoothing factors (defaults: 3, 3)

**Returns:**
- `K`, `D`, `J`: KDJ indicator lines

**Implementation:** [MyTT.py:149-152]()

### CCI (Commodity Channel Index)

Measures the current price level relative to an average price level over a given period.

**Calculation:**
```
TP = (HIGH + LOW + CLOSE) / 3
CCI = (TP - MA(TP, N)) / (0.015 * AVEDEV(TP, N))
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `N`: Period (default: 14)

**Returns:**
- `CCI`: Commodity Channel Index value

**Implementation:** [MyTT.py:180-182]()

### WR (Williams %R)

Shows the current closing price in relation to the high and low of the past N days.

**Calculation:**
```
WR = (HHV(HIGH, N) - CLOSE) / (HHV(HIGH, N) - LLV(LOW, N)) * 100
WR1 = (HHV(HIGH, N1) - CLOSE) / (HHV(HIGH, N1) - LLV(LOW, N1)) * 100
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `N`, `N1`: Periods (defaults: 10, 6)

**Returns:**
- `WR`, `WR1`: Williams %R values for different periods

**Implementation:** [MyTT.py:158-161]()

### PSY (Psychological Line)

Measures the ratio of rising periods to the total number of periods.

**Calculation:**
```
PSY = COUNT(CLOSE > REF(CLOSE, 1), N) / N * 100
PSYMA = MA(PSY, M)
```

**Parameters:**
- `CLOSE`: Price series
- `N`, `M`: Periods (defaults: 12, 6)

**Returns:**
- `PSY`: Psychological Line
- `PSYMA`: Smoothed Psychological Line

**Implementation:** [MyTT.py:175-178]()

### DPO (Detrended Price Oscillator)

Designed to remove trend from price to better identify cycles.

**Calculation:**
```
DPO = CLOSE - REF(MA(CLOSE, M1), M2)
MADPO = MA(DPO, M3)
```

**Parameters:**
- `CLOSE`: Price series
- `M1`, `M2`, `M3`: Periods (defaults: 20, 10, 6)

**Returns:**
- `DPO`: Detrended Price Oscillator
- `MADPO`: Smoothed DPO

**Implementation:** [MyTT.py:231-233]()

### BRAR (BR and AR)

Calculates BR (Buy Ratio) and AR (Activity Ratio) to measure market sentiment.

**Calculation:**
```
AR = SUM(HIGH - OPEN, M1) / SUM(OPEN - LOW, M1) * 100
BR = SUM(MAX(0, HIGH - REF(CLOSE, 1)), M1) / SUM(MAX(0, REF(CLOSE, 1) - LOW), M1) * 100
```

**Parameters:**
- `OPEN`, `CLOSE`, `HIGH`, `LOW`: Price series
- `M1`: Period (default: 26)

**Returns:**
- `AR`: Activity Ratio
- `BR`: Buy Ratio

**Implementation:** [MyTT.py:235-238]()

### ASI (Accumulative Swing Index)

A momentum indicator that shows the long-term trend of a security's price.

**Calculation:**
```
LC = REF(CLOSE, 1)
AA = ABS(HIGH - LC)
BB = ABS(LOW - LC)
CC = ABS(HIGH - REF(LOW, 1))
DD = ABS(LC - REF(OPEN, 1))
R = IF((AA > BB) & (AA > CC), AA + BB/2 + DD/4, IF((BB > CC) & (BB > AA), BB + AA/2 + DD/4, CC + DD/4))
X = (CLOSE - LC + (CLOSE - OPEN)/2 + LC - REF(OPEN, 1))
SI = 16 * X/R * MAX(AA, BB)
ASI = SUM(SI, M1)
ASIT = MA(ASI, M2)
```

**Parameters:**
- `OPEN`, `CLOSE`, `HIGH`, `LOW`: Price series
- `M1`, `M2`: Periods (defaults: 26, 10)

**Returns:**
- `ASI`: Accumulative Swing Index
- `ASIT`: Smoothed ASI

**Implementation:** [MyTT.py:268-274]()

Sources: [MyTT.py:154-156](), [MyTT.py:149-152](), [MyTT.py:180-182](), [MyTT.py:158-161](), [MyTT.py:175-178](), [MyTT.py:231-233](), [MyTT.py:235-238](), [MyTT.py:268-274]()

## Volatility Indicators

Volatility indicators measure the rate of price movement, regardless of direction.

### BOLL (Bollinger Bands)

Consists of a middle band and two outer bands that expand and contract based on volatility.

**Calculation:**
```
MID = MA(CLOSE, N)
UPPER = MID + STD(CLOSE, N) * P
LOWER = MID - STD(CLOSE, N) * P
```

**Parameters:**
- `CLOSE`: Price series
- `N`: Period (default: 20)
- `P`: Standard deviation factor (default: 2)

**Returns:**
- `UPPER`: Upper Bollinger Band
- `MID`: Middle Bollinger Band
- `LOWER`: Lower Bollinger Band

**Implementation:** [MyTT.py:169-173]()

### ATR (Average True Range)

Measures market volatility by decomposing the entire range of an asset price for that period.

**Calculation:**
```
TR = MAX(MAX((HIGH - LOW), ABS(REF(CLOSE, 1) - HIGH)), ABS(REF(CLOSE, 1) - LOW))
ATR = MA(TR, N)
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `N`: Period (default: 20)

**Returns:**
- `ATR`: Average True Range value

**Implementation:** [MyTT.py:184-186]()

### KTN (Keltner Channel)

A volatility-based envelope indicator that uses ATR to set channel width.

**Calculation:**
```
MID = EMA((HIGH + LOW + CLOSE) / 3, N)
ATRN = ATR(CLOSE, HIGH, LOW, M)
UPPER = MID + 2 * ATRN
LOWER = MID - 2 * ATRN
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `N`: EMA period (default: 20)
- `M`: ATR period (default: 10)

**Returns:**
- `UPPER`: Upper Keltner Channel
- `MID`: Middle Keltner Channel
- `LOWER`: Lower Keltner Channel

**Implementation:** [MyTT.py:205-209]()

### TAQ (Turtles' Trading Channel)

Represents the Turtle Trading Channel, commonly used in trend-following trading systems.

**Calculation:**
```
UP = HHV(HIGH, N)
DOWN = LLV(LOW, N)
MID = (UP + DOWN) / 2
```

**Parameters:**
- `HIGH`, `LOW`: Price series
- `N`: Period (default parameter position)

**Returns:**
- `UP`: Upper Channel
- `MID`: Middle Channel
- `DOWN`: Lower Channel

**Implementation:** [MyTT.py:201-203]()

### MASS (Mass Index)

Identifies trend reversals by measuring the narrowing and widening of the range between high and low prices.

**Calculation:**
```
MASS = SUM(MA(HIGH - LOW, N1) / MA(MA(HIGH - LOW, N1), N1), N2)
MA_MASS = MA(MASS, M)
```

**Parameters:**
- `HIGH`, `LOW`: Price series
- `N1`, `N2`, `M`: Periods (defaults: 9, 25, 6)

**Returns:**
- `MASS`: Mass Index
- `MA_MASS`: Smoothed Mass Index

**Implementation:** [MyTT.py:248-251]()

### XSII (XueSi Channel II)

A channel indicator based on dynamic moving averages.

**Calculation:**
```
AA = MA((2*CLOSE + HIGH + LOW)/4, 5)
TD1 = AA*N/100
TD2 = AA*(200-N)/100
CC = ABS((2*CLOSE + HIGH + LOW)/4 - MA(CLOSE, 20))/MA(CLOSE, 20)
DD = DMA(CLOSE, CC)
TD3 = (1+M/100)*DD
TD4 = (1-M/100)*DD
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `N`: Channel width parameter (default: 102)
- `M`: Percentage factor (default: 7)

**Returns:**
- `TD1`, `TD2`, `TD3`, `TD4`: Channel lines

**Implementation:** [MyTT.py:276-281]()

Sources: [MyTT.py:169-173](), [MyTT.py:184-186](), [MyTT.py:205-209](), [MyTT.py:201-203](), [MyTT.py:248-251](), [MyTT.py:276-281]()

## Volume Indicators

Volume indicators use volume data to confirm price movements.

### OBV (On-Balance Volume)

A technical trading momentum indicator that uses volume flow to predict changes in stock price.

**Calculation:**
```
OBV = SUM(IF(CLOSE > REF(CLOSE, 1), VOL, IF(CLOSE < REF(CLOSE, 1), -VOL, 0)), 0) / 10000
```

**Parameters:**
- `CLOSE`: Close price series
- `VOL`: Volume series

**Returns:**
- `OBV`: On-Balance Volume value

**Implementation:** [MyTT.py:260-261]()

### MFI (Money Flow Index)

A technical oscillator that uses price and volume to identify overbought or oversold conditions.

**Calculation:**
```
TYP = (HIGH + LOW + CLOSE) / 3
V1 = SUM(IF(TYP > REF(TYP, 1), TYP * VOL, 0), N) / SUM(IF(TYP < REF(TYP, 1), TYP * VOL, 0), N)
MFI = 100 - (100 / (1 + V1))
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`, `VOL`: Price and volume series
- `N`: Period (default: 14)

**Returns:**
- `MFI`: Money Flow Index value

**Implementation:** [MyTT.py:263-266]()

### VR (Volume Ratio)

Shows the ratio of rising volume to falling volume.

**Calculation:**
```
LC = REF(CLOSE, 1)
VR = SUM(IF(CLOSE > LC, VOL, 0), M1) / SUM(IF(CLOSE <= LC, VOL, 0), M1) * 100
```

**Parameters:**
- `CLOSE`: Close price series
- `VOL`: Volume series
- `M1`: Period (default: 26)

**Returns:**
- `VR`: Volume Ratio value

**Implementation:** [MyTT.py:217-219]()

### EMV (Ease of Movement)

Relates an asset's price change to its volume, emphasizing the relationship between the two.

**Calculation:**
```
VOLUME = MA(VOL, N) / VOL
MID = 100 * (HIGH + LOW - REF(HIGH + LOW, 1)) / (HIGH + LOW)
EMV = MA(MID * VOLUME * (HIGH - LOW) / MA(HIGH - LOW, N), N)
MAEMV = MA(EMV, M)
```

**Parameters:**
- `HIGH`, `LOW`, `VOL`: Price and volume series
- `N`, `M`: Periods (defaults: 14, 9)

**Returns:**
- `EMV`: Ease of Movement Value
- `MAEMV`: Smoothed EMV

**Implementation:** [MyTT.py:225-228]()

### CR (Capacity Ratio)

A momentum indicator that measures the strength of buying and selling pressure.

**Calculation:**
```
MID = REF(HIGH + LOW + CLOSE, 1) / 3
CR = SUM(MAX(0, HIGH - MID), N) / SUM(MAX(0, MID - LOW), N) * 100
```

**Parameters:**
- `CLOSE`, `HIGH`, `LOW`: Price series
- `N`: Period (default: 20)

**Returns:**
- `CR`: Capacity Ratio value

**Implementation:** [MyTT.py:221-223]()

Sources: [MyTT.py:260-261](), [MyTT.py:263-266](), [MyTT.py:217-219](), [MyTT.py:225-228](), [MyTT.py:221-223]()

## Using Technical Indicators

### Data Preparation

To use the technical indicators in MyTT, first prepare your price data:

```python
from MyTT import *

# Extract price arrays from your DataFrame
CLOSE = df.close.values  # NumPy array of close prices
HIGH = df.high.values
LOW = df.low.values
OPEN = df.open.values
VOL = df.volume.values  # Volume data
```

### Calculation Example

```python
# Calculate MACD indicator
DIF, DEA, MACD = MACD(CLOSE)

# Calculate KDJ indicator
K, D, J = KDJ(CLOSE, HIGH, LOW)

# Calculate Bollinger Bands
UPPER, MID, LOWER = BOLL(CLOSE)

# Print the most recent values
print(f"MACD: DIF={DIF[-1]:.2f}, DEA={DEA[-1]:.2f}, MACD={MACD[-1]:.2f}")
print(f"KDJ: K={K[-1]:.2f}, D={D[-1]:.2f}, J={J[-1]:.2f}")
print(f"BOLL: UPPER={UPPER[-1]:.2f}, MID={MID[-1]:.2f}, LOWER={LOWER[-1]:.2f}")
```

### Trading Signal Example

```python
# Generate buy/sell signals using MACD and RSI
DIF, DEA, MACD = MACD(CLOSE)
RSI_VALUE = RSI(CLOSE)

# Buy when MACD crosses above signal line and RSI is below 30 (oversold)
BUY_SIGNAL = CROSS(DIF, DEA) & (RSI_VALUE < 30)

# Sell when MACD crosses below signal line and RSI is above 70 (overbought)
SELL_SIGNAL = CROSS(DEA, DIF) & (RSI_VALUE > 70)

# Count recent signals
RECENT_BUY = COUNT(BUY_SIGNAL, 5)  # Number of buy signals in last 5 periods
RECENT_SELL = COUNT(SELL_SIGNAL, 5)  # Number of sell signals in last 5 periods
```

### Indicator Visualization Framework

```mermaid
flowchart LR
    subgraph "Data Source"
        data["Price & Volume Data"]
    end
    
    subgraph "Indicator Calculation"
        calc["MyTT Indicators<br>MACD(), RSI(), BOLL(), etc."]
    end
    
    subgraph "Applications"
        vis["Visualization<br>Charts & Plots"]
        sig["Signal Generation<br>Buy/Sell Signals"]
        anal["Technical Analysis<br>Market Condition Assessment"]
    end
    
    data --> calc
    calc --> vis
    calc --> sig
    calc --> anal
```

Sources: [README.md:49-61](), [MyTT.py:143-147](), [MyTT.py:154-156](), [MyTT.py:169-173]()

For more detailed information about specific indicators and their implementation, you can explore the source code in MyTT.py or refer to the detailed category pages: [Trend Indicators](#3.1), [Oscillators](#3.2), [Volatility Indicators](#3.3), and [Volume Indicators](#3.4).

---

