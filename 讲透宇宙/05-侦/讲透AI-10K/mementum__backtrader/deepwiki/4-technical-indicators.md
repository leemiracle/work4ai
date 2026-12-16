<!-- source: DeepWiki mcp.deepwiki.com · repo mementum/backtrader · page 4 Technical Indicators · fetched 2026-11-19 -->

# Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/indicators/__init__.py](backtrader/indicators/__init__.py)
- [backtrader/indicators/aroon.py](backtrader/indicators/aroon.py)
- [backtrader/indicators/atr.py](backtrader/indicators/atr.py)
- [backtrader/indicators/basicops.py](backtrader/indicators/basicops.py)
- [backtrader/indicators/bollinger.py](backtrader/indicators/bollinger.py)
- [backtrader/indicators/cci.py](backtrader/indicators/cci.py)
- [backtrader/indicators/crossover.py](backtrader/indicators/crossover.py)
- [backtrader/indicators/deviation.py](backtrader/indicators/deviation.py)
- [backtrader/indicators/directionalmove.py](backtrader/indicators/directionalmove.py)
- [backtrader/indicators/dpo.py](backtrader/indicators/dpo.py)
- [backtrader/indicators/dv2.py](backtrader/indicators/dv2.py)
- [backtrader/indicators/macd.py](backtrader/indicators/macd.py)
- [backtrader/indicators/momentum.py](backtrader/indicators/momentum.py)
- [backtrader/indicators/rsi.py](backtrader/indicators/rsi.py)
- [backtrader/indicators/stochastic.py](backtrader/indicators/stochastic.py)
- [backtrader/indicators/williams.py](backtrader/indicators/williams.py)
- [tests/test_ind_dv2.py](tests/test_ind_dv2.py)
- [tests/test_ind_williamsad.py](tests/test_ind_williamsad.py)

</details>



Technical indicators in Backtrader are the cornerstone of technical analysis, allowing traders to calculate and visualize mathematical formulas based on price and volume data. This page explains the technical indicator system architecture and describes the built-in indicators provided by the framework. For information about using indicators in strategies, see [Strategy](#2.2), and for creating custom indicators, see [Creating Custom Indicators](#4.3).

## Indicator Architecture

Backtrader's indicator system is built on a flexible architecture that leverages the Line Series system described in [Line Series and Buffers](#3.1). All indicators inherit from the base `Indicator` class, and they use line buffers to store and access time series data.

```mermaid
classDiagram
    LineIterator <|-- Indicator
    Indicator <|-- SimpleOperations
    Indicator <|-- MovingAverages
    Indicator <|-- Oscillators
    Indicator <|-- VolatilityIndicators
    Indicator <|-- TrendIndicators
    
    class LineIterator {
        +lines
        +next()
        +prenext()
        +nextstart()
    }
    
    class Indicator {
        +lines
        +params
        +plotinfo
        +plotlines
        +__init__()
        +_plotlabel()
        +_plotinit()
    }
    
    class SimpleOperations {
        +SumN
        +Highest
        +Lowest
        +Average
    }
    
    class MovingAverages {
        +SMA
        +EMA
        +WMA
        +SMMA
    }
    
    class Oscillators {
        +RSI
        +Stochastic
        +MACD
        +Williams%R
    }
    
    class VolatilityIndicators {
        +BollingerBands
        +ATR
        +StandardDeviation
    }
    
    class TrendIndicators {
        +DirectionalMovement
        +Aroon
        +CCI
    }
```

Sources: [backtrader/indicators/__init__.py:1-91](), [backtrader/indicators/basicops.py:1-495]()

### Key Components

Each indicator in Backtrader typically defines:

1. **Lines** - Output values that represent the calculated indicator values
2. **Parameters** - Configurable options that affect the calculation
3. **Plot information** - Settings that control how the indicator is visualized

Indicators automatically handle:
- Period handling (minimum required data)
- Line buffer management
- Integration with the Backtrader plotting system

```mermaid
flowchart TD
    subgraph "Indicator Lifecycle"
        Create["Create Indicator Instance"]
        Init["Initialize (Calculate)"]
        Add["Add to Cerebro"]
        Prenext["prenext() called until\nminimum periods satisfied"]
        Next["next() called for\neach new price bar"]
        Plot["Automatically plotted\nwith data feed"]
        
        Create --> Init
        Init --> Add
        Add --> Prenext
        Prenext --> Next
        Next --> Plot
    end
    
    subgraph "Indicator Components"
        Lines["Lines\n(Output values)"]
        Params["Parameters\n(Configuration)"]
        PlotInfo["Plot Information\n(Visual settings)"]
        Calculation["Calculation Logic\n(__init__, next, once)"]
        
        Lines --- Params
        Params --- PlotInfo
        PlotInfo --- Calculation
    end
```

Sources: [backtrader/indicators/atr.py:96-122](), [backtrader/indicators/bollinger.py:27-64]()

## Basic Operations

The foundation of Backtrader's indicator system is a set of basic operations that perform fundamental calculations on data.

### Period-Based Operations

These operations perform calculations over a specified period of data:

| Operation | Description | Formula |
|-----------|-------------|---------|
| `SumN` | Sum of values over a period | `sum(data, period)` |
| `Highest` | Highest value in a period | `max(data, period)` |
| `Lowest` | Lowest value in a period | `min(data, period)` |
| `Average` | Arithmetic mean over a period | `sum(data, period) / period` |
| `AnyN` | True if any value in period is true | `any(data, period)` |
| `AllN` | True if all values in period are true | `all(data, period)` |

Example usage:
```python
highest_high = Highest(data.high, period=20)
lowest_low = Lowest(data.low, period=20)
```

Sources: [backtrader/indicators/basicops.py:103-128](), [backtrader/indicators/basicops.py:162-173](), [backtrader/indicators/basicops.py:341-364]()

### Smoothing Operations

Backtrader provides several smoothing operations for time series data:

| Operation | Description | Formula |
|-----------|-------------|---------|
| `ExponentialSmoothing` | Exponential smoothing | `prev * (1 - alpha) + data * alpha` |
| `WeightedAverage` | Weighted average using custom weights | `coef * sum(data * weights)` |

Sources: [backtrader/indicators/basicops.py:367-456](), [backtrader/indicators/basicops.py:458-494]()

## Moving Averages

Moving averages are among the most common indicators. Backtrader provides multiple types of moving averages that all share a common interface.

```mermaid
classDiagram
    Indicator <|-- MovingAverage
    MovingAverage <|-- SimpleMovingAverage
    MovingAverage <|-- ExponentialMovingAverage
    MovingAverage <|-- WeightedMovingAverage
    MovingAverage <|-- SmoothedMovingAverage
    MovingAverage <|-- DoubleExponentialMovingAverage
    MovingAverage <|-- TripleExponentialMovingAverage
    MovingAverage <|-- HullMovingAverage
    
    class MovingAverage {
        +period
        +lines.ma
    }
    
    class SimpleMovingAverage {
        +alias: "SMA"
        +formula: "sum(data) / period"
    }
    
    class ExponentialMovingAverage {
        +alias: "EMA"
        +formula: "prev * (1-alpha) + data * alpha"
    }
    
    class WeightedMovingAverage {
        +alias: "WMA"
        +formula: "sum(data * weights) / sum(weights)"
    }
    
    class SmoothedMovingAverage {
        +alias: "SMMA"
        +formula: "Wilder's smoothing"
    }
    
    class DoubleExponentialMovingAverage {
        +alias: "DEMA"
        +formula: "2 * EMA - EMA(EMA)"
    }
    
    class HullMovingAverage {
        +alias: "HMA"
        +formula: "WMA(2*WMA(n/2) - WMA(n), sqrt(n))"
    }
```

Sources: [backtrader/indicators/__init__.py:32-46]()

Common moving averages include:

| Moving Average | Alias | Description |
|----------------|-------|-------------|
| Simple Moving Average | `SMA` | Arithmetic mean over period |
| Exponential Moving Average | `EMA` | Weighted average giving more importance to recent values |
| Smoothed Moving Average | `SMMA` | Wilder's smoothing method |
| Weighted Moving Average | `WMA` | Linear weighted moving average |
| Double Exponential MA | `DEMA` | Reduced lag version of EMA |
| Hull Moving Average | `HMA` | Even less lag with better smoothing |

Usage example:
```python
sma20 = bt.indicators.SMA(data, period=20)
ema50 = bt.indicators.EMA(data, period=50)
```

## Oscillators

Oscillators are indicators that fluctuate within a bounded range, helping to identify overbought or oversold conditions, momentum, and potential reversals.

### Relative Strength Index (RSI)

RSI measures momentum by calculating the ratio of higher closes to lower closes:

```python
# RSI calculation
upday = UpDay(data, period=lookback)
downday = DownDay(data, period=lookback)
maup = MovAv(upday, period=period)
madown = MovAv(downday, period=period)
rs = maup / madown
rsi = 100.0 - 100.0 / (1.0 + rs)
```

Parameters:
- `period`: Calculation period (default: 14)
- `movav`: Moving average type (default: Smoothed)
- `upperband`: Upper band for overbought (default: 70)
- `lowerband`: Lower band for oversold (default: 30)

Sources: [backtrader/indicators/rsi.py:122-232]()

### Stochastic Oscillator

Stochastic compares the current price to its range over a period:

```python
# Stochastic calculation
highesthigh = Highest(data.high, period=period)
lowestlow = Lowest(data.low, period=period)
knum = data.close - lowestlow
kden = highesthigh - lowestlow
k = 100.0 * (knum / kden)
d = MovAv(k, period=period_dfast)
```

Variants available:
- `StochasticFast`: Raw K and D lines
- `Stochastic`: (Slow) Uses smoothed D line as K
- `StochasticFull`: Shows all lines (K, D, and slow D)

Sources: [backtrader/indicators/stochastic.py:27-148]()

### MACD (Moving Average Convergence/Divergence)

MACD measures the distance between two moving averages:

```python
# MACD calculation
me1 = MovAv(data, period=period_me1)
me2 = MovAv(data, period=period_me2)
macd = me1 - me2
signal = MovAv(macd, period=period_signal)
```

Variants:
- `MACD`: Basic MACD with signal line
- `MACDHisto`: Adds histogram showing difference between MACD and signal

Sources: [backtrader/indicators/macd.py:27-84]()

## Volatility Indicators

Volatility indicators measure the rate of price movement, regardless of direction.

### Bollinger Bands

Bollinger Bands place bands around a moving average at a distance of standard deviations:

```python
# Bollinger Bands calculation
midband = MovAv(data, period=period)
stddev = devfactor * StdDev(data, midband, period=period)
topband = midband + stddev
botband = midband - stddev
```

Parameters:
- `period`: Calculation period (default: 20)
- `devfactor`: Standard deviation factor (default: 2.0)
- `movav`: Moving average type (default: Simple)

Sources: [backtrader/indicators/bollinger.py:27-76]()

### Average True Range (ATR)

ATR measures market volatility by calculating the moving average of the true range:

```python
# True Range calculation
truerange = TrueRange(data)
atr = MovAv(truerange, period=period)
```

The True Range represents the greatest of:
1. Current high - current low
2. Current high - previous close
3. Previous close - current low

Sources: [backtrader/indicators/atr.py:96-122]()

## Trend Indicators

Trend indicators help determine the direction and strength of a trend.

### Directional Movement Index (DMI/ADX)

The Directional Movement system helps identify trend strength and direction:

```python
# DMI calculation
upmove = data.high - data.high(-1)
downmove = data.low(-1) - data.low
plus = And(upmove > downmove, upmove > 0.0)
minus = And(downmove > upmove, downmove > 0.0)
plusDM = If(plus, upmove, 0.0)
minusDM = If(minus, downmove, 0.0)
plusDI = 100.0 * MovAv(plusDM, period=period) / atr
minusDI = 100.0 * MovAv(minusDM, period=period) / atr
dx = abs(plusDI - minusDI) / (plusDI + minusDI)
adx = 100.0 * MovAv(dx, period=period)
```

Available indicators in this family:
- `PlusDI`: +DI component only
- `MinusDI`: -DI component only
- `ADX`: Average Directional Index
- `ADXR`: ADX Rating (average of current ADX and past ADX)
- `DM`: Full system with +DI, -DI, ADX, and ADXR

Sources: [backtrader/indicators/directionalmove.py:69-384]()

### Commodity Channel Index (CCI)

CCI measures the variation of price from its statistical mean:

```python
# CCI calculation
tp = (data.high + data.low + data.close) / 3.0
tpmean = MovAv(tp, period=period)
dev = tp - tpmean
meandev = MeanDev(tp, tpmean, period=period)
cci = dev / (factor * meandev)
```

Parameters:
- `period`: Calculation period (default: 20)
- `factor`: Scaling factor (default: 0.015)

Sources: [backtrader/indicators/cci.py:27-70]()

### Aroon Indicators

Aroon indicators measure the time between highs and lows over a given time period:

```python
# Aroon Up/Down calculation
hhidx = FindFirstIndexHighest(data.high, period=period+1)
aroonup = (100.0 / period) * (period - hhidx)
llidx = FindFirstIndexLowest(data.low, period=period+1)
aroondown = (100.0 / period) * (period - llidx)
```

Available indicators:
- `AroonUp`: Measures time since highest high
- `AroonDown`: Measures time since lowest low
- `AroonUpDown`: Shows both up and down components
- `AroonOscillator`: Shows difference between up and down

Sources: [backtrader/indicators/aroon.py:27-198]()

## Crossover Indicators

Crossover indicators help identify when one data series crosses another, which can signal trading opportunities.

```mermaid
flowchart TD
    subgraph "Crossover System"
        CrossUp["CrossUp\n(Data crosses above another)"]
        CrossDown["CrossDown\n(Data crosses below another)"]
        CrossOver["CrossOver\n(Combined: +1 up, -1 down)"]
        
        CrossUp --> CrossOver
        CrossDown --> CrossOver
    end
    
    subgraph "Example Usage"
        FastMA["Fast MA\n(e.g., SMA(10))"]
        SlowMA["Slow MA\n(e.g., SMA(30))"]
        Cross["CrossOver(FastMA, SlowMA)"]
        Strategy["Strategy Decision\n(Buy when Cross > 0)"]
        
        FastMA --> Cross
        SlowMA --> Cross
        Cross --> Strategy
    end
```

Sources: [backtrader/indicators/crossover.py:62-139]()

## Momentum Indicators

Momentum indicators measure the rate of change in price movements.

### Rate of Change (ROC)

Rate of Change measures the percentage change in price over a specified period:

```python
# ROC calculation
roc = (data - data(-period)) / data(-period)
roc100 = 100.0 * roc  # Percentage version
```

Sources: [backtrader/indicators/momentum.py:79-126]()

### Williams %R

Williams %R is a momentum indicator that measures overbought and oversold levels:

```python
# Williams %R calculation
highesthigh = Highest(data.high, period=period)
lowestlow = Lowest(data.low, period=period)
percR = -100.0 * (highesthigh - data.close) / (highesthigh - lowestlow)
```

Sources: [backtrader/indicators/williams.py:28-62]()

## Using Indicators in Your Strategy

Indicators are typically created in the `__init__` method of a strategy:

```python
def __init__(self):
    # Simple Moving Average
    self.sma = bt.indicators.SMA(self.data, period=20)
    
    # Bollinger Bands
    self.boll = bt.indicators.BollingerBands(self.data, period=20)
    
    # Relative Strength Index
    self.rsi = bt.indicators.RSI(self.data)
    
    # MACD
    self.macd = bt.indicators.MACD(self.data)
    
    # Crossover signal
    self.crossover = bt.indicators.CrossOver(self.data, self.sma)
```

You can then access indicator values in the `next` method:

```python
def next(self):
    # Current values
    current_sma = self.sma[0]
    current_rsi = self.rsi[0]
    
    # Previous values (1 bar ago)
    previous_sma = self.sma[-1]
    
    # Indicator lines
    top_band = self.boll.top[0]
    mid_band = self.boll.mid[0]
    bottom_band = self.boll.bot[0]
    
    # Accessing MACD components
    macd_line = self.macd.macd[0]
    signal_line = self.macd.signal[0]
    
    # Using a crossover signal
    if self.crossover > 0:  # Price crossed above SMA
        self.buy()
    elif self.crossover < 0:  # Price crossed below SMA
        self.sell()
```

For more information on implementing strategies with indicators, see [Strategy](#2.2).

## Indicator Chaining

Indicators can be chained together to create more complex calculations:

```python
# Moving average of an RSI
rsi = bt.indicators.RSI(self.data, period=14)
rsi_sma = bt.indicators.SMA(rsi, period=9)

# Bollinger Bands on an SMA instead of price
sma = bt.indicators.SMA(self.data, period=20)
sma_bands = bt.indicators.BollingerBands(sma, period=20)
```

This composable architecture allows for sophisticated technical analysis systems.

## Line Indexing

All indicators in Backtrader use a zero-indexed buffer system:

| Index | Meaning |
|-------|---------|
| `[0]` | Current bar value |
| `[-1]` | Previous bar value |
| `[-2]` | Two bars ago value |
| ... | ... |

You can access multiple lines from multi-line indicators:

```python
bbands = bt.indicators.BollingerBands(self.data, period=20)
top = bbands.top[0]  # Current top band value
mid = bbands.mid[0]  # Current middle band value
bot = bbands.bot[0]  # Current bottom band value
```

For more information on line indexing, see [Line Series and Buffers](#3.1).

Sources: [backtrader/indicators/bollinger.py:27-64](), [backtrader/indicators/macd.py:27-84]()

---

