<!-- source: DeepWiki mcp.deepwiki.com · repo gbeced/pyalgotrade · page 4 Technical Indicators · fetched 2026-11-12 -->

# Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyalgotrade/dataseries/__init__.py](pyalgotrade/dataseries/__init__.py)
- [pyalgotrade/feed/csvfeed.py](pyalgotrade/feed/csvfeed.py)
- [pyalgotrade/observer.py](pyalgotrade/observer.py)
- [pyalgotrade/technical/__init__.py](pyalgotrade/technical/__init__.py)
- [pyalgotrade/technical/highlow.py](pyalgotrade/technical/highlow.py)
- [pyalgotrade/technical/ma.py](pyalgotrade/technical/ma.py)
- [pyalgotrade/technical/rsi.py](pyalgotrade/technical/rsi.py)
- [pyalgotrade/technical/stats.py](pyalgotrade/technical/stats.py)
- [pyalgotrade/technical/stoch.py](pyalgotrade/technical/stoch.py)
- [pyalgotrade/technical/vwap.py](pyalgotrade/technical/vwap.py)
- [testcases/dataseries_test.py](testcases/dataseries_test.py)
- [testcases/dbfeed_test.py](testcases/dbfeed_test.py)
- [testcases/memfeed_test.py](testcases/memfeed_test.py)
- [testcases/observer_test.py](testcases/observer_test.py)
- [testcases/talib_test.py](testcases/talib_test.py)
- [testcases/technical_atr_test.py](testcases/technical_atr_test.py)
- [testcases/technical_bollinger_test.py](testcases/technical_bollinger_test.py)
- [testcases/technical_ma_test.py](testcases/technical_ma_test.py)
- [testcases/technical_rsi_test.py](testcases/technical_rsi_test.py)
- [testcases/technical_stats_test.py](testcases/technical_stats_test.py)
- [testcases/technical_stoch_test.py](testcases/technical_stoch_test.py)
- [testcases/technical_test.py](testcases/technical_test.py)
- [testcases/technical_vwap_test.py](testcases/technical_vwap_test.py)

</details>



## Overview

The Technical Indicators module in PyAlgoTrade provides a comprehensive set of financial indicators for algorithmic trading strategies. This document covers the architecture, available indicators, and usage patterns for incorporating technical analysis into your trading strategies.

This page focuses specifically on the indicators themselves and their implementation. For information about data management that feeds these indicators, see [Data Management](#3).

Sources: [pyalgotrade/technical/__init__.py:17-98]()

## Core Architecture

Technical indicators in PyAlgoTrade are built on an event-driven architecture that efficiently processes time series data. Indicators recalculate only when new values arrive, making the system performant even with large datasets.

### Event-Based Indicator Model

```mermaid
classDiagram
    class EventWindow {
        +getValues()
        +getWindowSize()
        +windowFull()
        +onNewValue(dateTime, value)
        +getValue()
    }
    
    class EventBasedFilter {
        +getDataSeries()
        +getEventWindow()
    }
    
    class DataSeries {
        +getValueAbsolute(pos)
        +getDateTimes()
        +getNewValueEvent()
    }
    
    class SequenceDataSeries {
        +append(value)
        +appendWithDateTime(dateTime, value)
    }
    
    class TechnicalIndicator {
        +getValue()
        +getDateTimes()
    }
    
    DataSeries <|-- SequenceDataSeries
    EventBasedFilter --|> TechnicalIndicator
    EventBasedFilter o-- DataSeries : filters
    EventBasedFilter o-- EventWindow : uses
    EventWindow --> EventWindow : calculates
```

The diagram illustrates how technical indicators connect to data sources. When new values are added to a `DataSeries`, events propagate to the indicators through the `EventBasedFilter` class, which uses an `EventWindow` to perform calculations over a sliding window of values.

Sources: [pyalgotrade/technical/__init__.py:25-98](), [pyalgotrade/dataseries/__init__.py:40-147]()

### Indicator Calculation Flow

```mermaid
sequenceDiagram
    participant DataSeries
    participant EventBasedFilter
    participant EventWindow
    
    DataSeries->>DataSeries: appendWithDateTime(dateTime, value)
    activate DataSeries
    DataSeries->>EventBasedFilter: onNewValue(dateTime, value)
    activate EventBasedFilter
    EventBasedFilter->>EventWindow: onNewValue(dateTime, value)
    activate EventWindow
    EventWindow->>EventWindow: Recalculate
    EventWindow-->>EventBasedFilter: getValue()
    deactivate EventWindow
    EventBasedFilter->>EventBasedFilter: appendWithDateTime(dateTime, newValue)
    deactivate EventBasedFilter
    deactivate DataSeries
```

This sequence shows how a new value propagates through the system, triggering recalculation of the indicator and appending the result to the indicator's own data series.

Sources: [pyalgotrade/technical/__init__.py:66-92](), [pyalgotrade/dataseries/__init__.py:125-144]()

## Available Indicators

PyAlgoTrade includes a wide range of technical indicators, organized into several categories:

### Moving Averages

Moving averages smooth price data to identify trends. PyAlgoTrade provides several types:

| Indicator | Class | Description | Parameters |
|-----------|-------|-------------|------------|
| Simple Moving Average | `SMA` | Arithmetic average of prices over a period | `dataSeries`, `period`, `maxLen` |
| Exponential Moving Average | `EMA` | Weighted average giving more importance to recent prices | `dataSeries`, `period`, `maxLen` |
| Weighted Moving Average | `WMA` | Average with custom weights for each price | `dataSeries`, `weights`, `maxLen` |

Example usage:
```python
from pyalgotrade.technical import ma
# Create a 20-period Simple Moving Average
sma = ma.SMA(priceDataSeries, 20)
```

Sources: [pyalgotrade/technical/ma.py:25-149](), [testcases/technical_ma_test.py:38-201]()

### Momentum Indicators

Momentum indicators measure the rate of price changes to identify overbought or oversold conditions.

| Indicator | Class | Description | Parameters |
|-----------|-------|-------------|------------|
| Relative Strength Index | `RSI` | Measures speed and change of price movements (0-100) | `dataSeries`, `period`, `maxLen` |
| Stochastic Oscillator | `StochasticOscillator` | Compares closing price to price range over a period | `barDataSeries`, `period`, `dSMAPeriod`, `useAdjustedValues`, `maxLen` |

Example usage:
```python
from pyalgotrade.technical import rsi
# Create a 14-period RSI
rsiIndicator = rsi.RSI(priceDataSeries, 14)
```

Sources: [pyalgotrade/technical/rsi.py:25-126](), [pyalgotrade/technical/stoch.py:20-85](), [testcases/technical_rsi_test.py:27-82](), [testcases/technical_stoch_test.py:32-127]()

### Volatility Indicators

Volatility indicators measure the rate and magnitude of price changes.

| Indicator | Class | Description | Parameters |
|-----------|-------|-------------|------------|
| Bollinger Bands | `BollingerBands` | Price channels based on standard deviations | `dataSeries`, `period`, `numStdDev`, `maxLen` |
| Average True Range | `ATR` | Measures market volatility | `barDataSeries`, `period`, `useAdjusted`, `maxLen` |

Example usage:
```python
from pyalgotrade.technical import bollinger
# Create Bollinger Bands with 2 standard deviations
bBands = bollinger.BollingerBands(priceDataSeries, 20, 2)
```

Sources: [testcases/technical_bollinger_test.py:29-77](), [testcases/technical_atr_test.py:33-72]()

### Volume Indicators

Volume indicators incorporate trading volume to confirm price movements.

| Indicator | Class | Description | Parameters |
|-----------|-------|-------------|------------|
| Volume Weighted Average Price | `VWAP` | Average price weighted by volume | `barDataSeries`, `period`, `useTypicalPrice`, `maxLen` |

Example usage:
```python
from pyalgotrade.technical import vwap
# Create a 5-day VWAP
vwapIndicator = vwap.VWAP(barDataSeries, 5)
```

Sources: [pyalgotrade/technical/vwap.py:20-66](), [testcases/technical_vwap_test.py:29-100]()

### Statistical Indicators

Statistical indicators apply statistical concepts to price data.

| Indicator | Class | Description | Parameters |
|-----------|-------|-------------|------------|
| Standard Deviation | `StdDev` | Measures price dispersion | `dataSeries`, `period`, `ddof`, `maxLen` |
| Z-Score | `ZScore` | Measures how many standard deviations a price is from the mean | `dataSeries`, `period`, `ddof`, `maxLen` |

Example usage:
```python
from pyalgotrade.technical import stats
# Create a 20-period Standard Deviation
stdDev = stats.StdDev(priceDataSeries, 20)
```

Sources: [pyalgotrade/technical/stats.py:20-89](), [testcases/technical_stats_test.py:29-72]()

### Price Range Indicators

Indicators that track price extremes within a period.

| Indicator | Class | Description | Parameters |
|-----------|-------|-------------|------------|
| High | `High` | Tracks highest price over a period | `dataSeries`, `period`, `maxLen` |
| Low | `Low` | Tracks lowest price over a period | `dataSeries`, `period`, `maxLen` |

Example usage:
```python
from pyalgotrade.technical import highlow
# Track the highest price over 10 periods
highestPrice = highlow.High(priceDataSeries, 10)
```

Sources: [pyalgotrade/technical/highlow.py:20-71]()

## Technical Indicator Hierarchy

```mermaid
graph TD
    subgraph "Base Classes"
        A["EventWindow"] --> B1["SMAEventWindow"]
        A --> B2["EMAEventWindow"]
        A --> B3["WMAEventWindow"]
        A --> B4["RSIEventWindow"]
        A --> B5["SOEventWindow"]
        A --> B6["VWAPEventWindow"]
        A --> B7["StdDevEventWindow"]
        A --> B8["ZScoreEventWindow"]
        A --> B9["HighLowEventWindow"]
    end
    
    subgraph "Filter Classes"
        C["EventBasedFilter"] --> D1["SMA"]
        C --> D2["EMA"]
        C --> D3["WMA"]
        C --> D4["RSI"]
        C --> D5["StochasticOscillator"]
        C --> D6["VWAP"]
        C --> D7["StdDev"]
        C --> D8["ZScore"]
        C --> D9["High/Low"]
        C --> D10["BollingerBands"]
        C --> D11["ATR"]
    end
    
    B1 --> D1
    B2 --> D2
    B3 --> D3
    B4 --> D4
    B5 --> D5
    B6 --> D6
    B7 --> D7
    B8 --> D8
    B9 --> D9
```

The diagram shows the inheritance hierarchy of technical indicators in PyAlgoTrade. All indicators inherit from the `EventBasedFilter` class, which processes events from a `DataSeries`. Each indicator has a corresponding `EventWindow` implementation that defines how values are calculated over a window of data.

Sources: [pyalgotrade/technical/__init__.py:25-98](), [pyalgotrade/technical/ma.py:42-149](), [pyalgotrade/technical/rsi.py:72-126](), [pyalgotrade/technical/stoch.py:37-85](), [pyalgotrade/technical/vwap.py:25-66](), [pyalgotrade/technical/stats.py:24-89](), [pyalgotrade/technical/highlow.py:24-71]()

## Using Technical Indicators

Technical indicators are typically used in a strategy implementation to generate trading signals. Here's how they're commonly integrated:

### Basic Usage Pattern

1. **Create DataSeries**: Obtain a price DataSeries from a BarFeed or create a custom one
2. **Initialize Indicators**: Create the desired technical indicators using the DataSeries
3. **Process Updates**: As new data arrives, indicators automatically update
4. **Generate Signals**: Use indicator values to make trading decisions

```mermaid
flowchart LR
    A["Data Source\n(BarFeed)"] -->|feed| B["BarDataSeries"]
    B -->|input| C["Technical Indicators"]
    C -->|signals| D["Trading Strategy"]
    D -->|orders| E["Broker"]
```

Sources: [pyalgotrade/technical/__init__.py:66-92]()

### Indicator Combination Example

```mermaid
graph TD
    A["PriceDataSeries"] -->|input| B["SMA(20)"]
    A -->|input| C["SMA(50)"]
    B -->|fast MA| D["Crossover Signal"]
    C -->|slow MA| D
    D -->|trade signal| E["Strategy"]
```

This diagram illustrates how multiple indicators can be combined to generate trading signals, in this case using two Simple Moving Averages of different periods to create a crossover signal.

Sources: [pyalgotrade/technical/ma.py:66-80]()

## Performance Considerations

Technical indicators in PyAlgoTrade are designed for efficiency, but there are some considerations for optimal performance:

1. **Memory Usage**: Each indicator maintains its own DataSeries, which can consume memory with large datasets. Use the `maxLen` parameter to limit this.

2. **Calculation Efficiency**: 
   - SMA implements an optimized calculation that avoids recalculating the entire sum for each new value
   - EMA and other indicators use similar optimizations where possible

3. **Bounded Length**: All indicators support a `maxLen` parameter that limits the number of values stored, which is useful for long-running strategies or with limited memory

Sources: [pyalgotrade/technical/ma.py:42-64](), [pyalgotrade/dataseries/__init__.py:103-106](), [testcases/technical_ma_test.py:75-81]()

## Extending with Custom Indicators

PyAlgoTrade makes it straightforward to create custom technical indicators by extending the base classes.

### Creating a Custom Indicator

To create a custom indicator:

1. Create a new `EventWindow` subclass that implements the calculation logic
2. Create an `EventBasedFilter` subclass that uses your custom EventWindow

Example structure for a custom indicator:

```python
# 1. Define the event window with calculation logic
class MyCustomEventWindow(technical.EventWindow):
    def __init__(self, period):
        super(MyCustomEventWindow, self).__init__(period)
        
    def getValue(self):
        # Implement custom calculation here
        return calculated_value

# 2. Define the indicator class
class MyCustomIndicator(technical.EventBasedFilter):
    def __init__(self, dataSeries, period, maxLen=None):
        super(MyCustomIndicator, self).__init__(dataSeries, 
                                               MyCustomEventWindow(period), 
                                               maxLen)
```

Sources: [pyalgotrade/technical/__init__.py:25-98](), [pyalgotrade/technical/ma.py:42-80]()

## TA-Lib Integration

PyAlgoTrade can be integrated with TA-Lib for additional technical indicators not included in the core library.

```python
from pyalgotrade.talibext import indicator

# Create a MACD using TA-Lib
macdLine, signalLine, histogram = indicator.MACD(priceDataSeries, maxLen, 
                                                12, 26, 9)
```

The integration wraps TA-Lib functions to work with PyAlgoTrade's event-driven architecture.

Sources: [testcases/talib_test.py:374-388]()

## Common Patterns and Best Practices

1. **Chain indicators**: Feed one indicator's output as input to another
   ```python
   # EMA of an SMA creates a smoothed moving average
   sma = ma.SMA(priceDataSeries, 10)
   smoothedMA = ma.EMA(sma, 5)
   ```

2. **Combine indicators for robust signals**:
   ```python
   # Using both trend and momentum indicators
   sma = ma.SMA(priceDataSeries, 50)  # Trend
   rsiIndicator = rsi.RSI(priceDataSeries, 14)  # Momentum
   # Generate signal when both align
   ```

3. **Use indicators with complementary information**:
   ```python
   # Bollinger Bands for volatility + RSI for momentum
   bBands = bollinger.BollingerBands(priceDataSeries, 20, 2)
   rsiIndicator = rsi.RSI(priceDataSeries, 14)
   ```

Sources: [pyalgotrade/technical/stoch.py:75-84]()

## Conclusion

Technical indicators are a fundamental component of PyAlgoTrade, providing a flexible and efficient system for technical analysis in algorithmic trading strategies. The event-driven architecture ensures indicators update efficiently as new data arrives, while the object-oriented design makes it easy to combine indicators or create custom ones.

By understanding the technical indicator subsystem, you can leverage PyAlgoTrade's capabilities to implement sophisticated trading strategies based on technical analysis.

---

