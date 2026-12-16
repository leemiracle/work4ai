<!-- source: DeepWiki mcp.deepwiki.com · repo mementum/backtrader · page 3 Data Handling System · fetched 2026-11-19 -->

# Data Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/dataseries.py](backtrader/dataseries.py)
- [backtrader/feed.py](backtrader/feed.py)
- [backtrader/feeds/vchartcsv.py](backtrader/feeds/vchartcsv.py)
- [backtrader/feeds/yahoo.py](backtrader/feeds/yahoo.py)
- [backtrader/indicator.py](backtrader/indicator.py)
- [backtrader/linebuffer.py](backtrader/linebuffer.py)
- [backtrader/lineiterator.py](backtrader/lineiterator.py)
- [backtrader/lineroot.py](backtrader/lineroot.py)
- [backtrader/lineseries.py](backtrader/lineseries.py)
- [backtrader/metabase.py](backtrader/metabase.py)
- [tests/test_metaclass.py](tests/test_metaclass.py)

</details>



## Purpose and Overview

The Data Handling System is the core architecture responsible for loading, managing, and providing market data to the various components of Backtrader. It provides the foundation for all time series data operations, from simple price data access to complex filtering and resampling operations. This page explains the key concepts, components, and relationships that make up the data handling architecture.

For information on how to create strategies that use this data, see [Strategy](#2.2). For details on creating custom technical indicators that process this data, see [Creating Custom Indicators](#4.3).

## Key Concepts

The data handling system is built around several core concepts:

1. **Lines** - Time series data structures that represent financial data over time
2. **Data Feeds** - Sources of financial data (files, APIs, etc.)
3. **Line Buffers** - The underlying array-like structures that store the actual values
4. **Time Frames** - Temporal units for data (days, minutes, ticks, etc.)
5. **Data Processing** - Systems for filtering, resampling, and replaying data

## Architecture: Line Hierarchy

Backtrader's data system is built on a hierarchical structure of line-based classes:

```mermaid
classDiagram
    LineRoot <|-- LineSingle
    LineRoot <|-- LineMultiple
    LineSingle <|-- LineBuffer
    LineMultiple <|-- LineSeries
    LineSeries <|-- DataSeries
    DataSeries <|-- OHLC
    OHLC <|-- OHLCDateTime
    OHLCDateTime <|-- AbstractDataBase
    AbstractDataBase <|-- DataBase
    
    class LineRoot {
        +_minperiod: int
        +setminperiod()
        +updateminperiod()
    }
    
    class LineSingle {
        +addminperiod()
        +incminperiod()
    }
    
    class LineBuffer {
        +array
        +idx: int
        +forward()
        +backwards()
        +home()
        +advance()
    }
    
    class LineMultiple {
        +lines: list
        +reset()
    }
    
    class LineSeries {
        +plotinfo
        +__getattr__()
    }
    
    class DataSeries {
        +Close, Low, High, Open, Volume, OpenInterest, DateTime
        +LineOrder
    }
    
    class OHLC {
        +close, low, high, open, volume, openinterest
    }
    
    class OHLCDateTime {
        +datetime
    }
    
    class AbstractDataBase {
        +_load()
        +next()
        +addfilter()
        +resample()
        +replay()
    }
    
    class DataBase {
    }
```

Sources: [backtrader/lineroot.py](), [backtrader/linebuffer.py](), [backtrader/lineseries.py](), [backtrader/dataseries.py](), [backtrader/feed.py]()

## LineBuffer: The Fundamental Structure

The `LineBuffer` is the most important data structure in Backtrader. It represents a single time series with unique indexing characteristics:

- **Index 0** always points to the current value in the time series
- **Positive indices** (e.g., `[1]`, `[2]`) access historical values
- **Negative indices** can access future values if they've been loaded

This indexing system makes it easy for strategies and indicators to access data without tracking array indices.

```mermaid
graph TD
    subgraph "LineBuffer Indexing"
        direction LR
        i2["[2]\n2 bars ago"] --> i1["[1]\n1 bar ago"] --> i0["[0]\nCurrent bar"] --> im1["[-1]\nFuture bar"]
    end
    
    Strategy["Strategy or Indicator"] --"close[0]"--> i0
    Strategy --"close[1]"--> i1
    Strategy --"close[2]"--> i2
```

Sources: [backtrader/linebuffer.py:162-197]()

Key methods of `LineBuffer` include:

- `forward()` - Moves the index pointer forward, adding a new value
- `backwards()` - Moves the index backward, removing the current value
- `home()` - Resets the index pointer to the beginning
- `advance()` - Moves the index forward without adding new values

## Data Series

While `LineBuffer` handles a single time series, financial data typically includes multiple series (open, high, low, close, etc.). To handle this, Backtrader uses:

- `LineMultiple` - Base class for objects with multiple lines
- `LineSeries` - Extends `LineMultiple` with financial data functionality
- `DataSeries` - Specializes `LineSeries` for standard OHLCV financial data

The `DataSeries` class defines standard financial data points:

```python
Close, Low, High, Open, Volume, OpenInterest, DateTime = range(7)
LineOrder = [DateTime, Open, High, Low, Close, Volume, OpenInterest]
```

Sources: [backtrader/dataseries.py:67-69]()

This allows code to access data in a natural way:

```python
current_close = data.close[0]
previous_high = data.high[1]
```

## Data Feed System

Data feeds are responsible for loading data from various sources and making it available to the Backtrader system:

```mermaid
classDiagram
    MetaParams <|-- FeedBase
    FeedBase <|-- CSVFeedBase
    CSVFeedBase <|-- YahooFinanceCSV
    
    AbstractDataBase <|-- DataBase
    DataBase <|-- CSVDataBase
    CSVDataBase <|-- YahooFinanceCSVData
    CSVDataBase <|-- VChartCSVData
    
    FeedBase "1" -- "*" DataBase : creates
    CSVFeedBase "1" -- "*" CSVDataBase : creates
    YahooFinanceCSV -- YahooFinanceCSVData : DataCls
    
    class FeedBase {
        +getdata()
        +_getdata()
        +start()
        +stop()
    }
    
    class CSVFeedBase {
        +basepath
    }
    
    class YahooFinanceCSV {
        +DataCls = YahooFinanceCSVData
    }
    
    class AbstractDataBase {
        +_load()
        +next()
        +start()
        +addfilter()
    }
    
    class CSVDataBase {
        +_loadline()
        +preload()
    }
    
    class YahooFinanceCSVData {
        +adjclose
        +_loadline()
    }
    
    class VChartCSVData {
        +_loadline()
    }
```

Sources: [backtrader/feed.py:599-634](), [backtrader/feeds/yahoo.py](), [backtrader/feeds/vchartcsv.py]()

### AbstractDataBase and DataBase

The `AbstractDataBase` class inherits from `OHLCDateTime` and provides critical methods:

- `_load()` - Loads the next data point from the source (abstract method)
- `next()` - Processes the next data point, potentially loading it
- `addfilter()` - Adds a filter for data preprocessing
- `resample()`/`replay()` - Adds resampling/replaying functionality

The `DataBase` class extends `AbstractDataBase` without adding functionality, serving as a concrete base class.

### FeedBase

The `FeedBase` class acts as a factory for data feed instances:

- `getdata()` - Creates, stores, and returns a data feed instance
- `_getdata()` - Creates a data feed without storing it

### Data Loading Flow

The data loading process follows this sequence:

```mermaid
flowchart TD
    Start[Start] --> Load["_load()"]
    Load --> Check1{"Past\nfromdate?"}
    Check1 -- No --> Backwards["backwards()\nDiscard bar"]
    Check1 -- Yes --> Check2{"Beyond\ntodate?"}
    Backwards --> Load
    Check2 -- Yes --> End["Return False\nNo more data"]
    Check2 -- No --> Filters["Apply filters"]
    Filters --> Check3{"Filter\nremoved bar?"}
    Check3 -- Yes --> Load
    Check3 -- No --> Return["Return True\nBar available"]
```

Sources: [backtrader/feed.py:471-536]()

## Data Processing

Backtrader provides powerful data processing capabilities through its filter system:

### Filters

Filters are processors that can modify or discard data bars:

```python
def addfilter(self, p, *args, **kwargs):
    if inspect.isclass(p):
        pobj = p(self, *args, **kwargs)
        self._filters.append((pobj, [], {}))
        
        if hasattr(pobj, 'last'):
            self._ffilters.append((pobj, [], {}))
    else:
        self._filters.append((p, args, kwargs))
```

Sources: [backtrader/feed.py:330-339]()

### Resampling and Replaying

Resampling converts data to a different timeframe (e.g., minutes to days):

```python
def resample(self, **kwargs):
    self.addfilter(Resampler, **kwargs)

def replay(self, **kwargs):
    self.addfilter(Replayer, **kwargs)
```

Sources: [backtrader/feed.py:592-596]()

These methods add appropriate filters that aggregate data into larger timeframes or provide special handling for tick data.

## TimeFrame and DateTime Handling

The `TimeFrame` class defines standard timeframes:

```python
(Ticks, MicroSeconds, Seconds, Minutes,
 Days, Weeks, Months, Years, NoTimeFrame) = range(1, 10)

Names = ['', 'Ticks', 'MicroSeconds', 'Seconds', 'Minutes',
         'Days', 'Weeks', 'Months', 'Years', 'NoTimeFrame']
```

Sources: [backtrader/dataseries.py:33-40]()

Each data feed has an associated timeframe and compression value. For example, a 5-minute data feed would have:
- `timeframe = TimeFrame.Minutes`
- `compression = 5`

DateTime values are stored as numeric values for efficiency, with conversion methods for human-readable formats:

```python
def datetime(self, ago=0, tz=None, naive=True):
    return num2date(self.array[self.idx + ago],
                    tz=tz or self._tz, naive=naive)
```

Sources: [backtrader/linebuffer.py:386-388]()

## Data Flow Mechanism

The following diagram illustrates how data flows through the system:

```mermaid
flowchart TD
    Sources["External Data Sources\n(CSV, Yahoo Finance, APIs)"] --> Feed["Data Feed\n(CSVDataBase, YahooFinanceData)"]
    Feed --> Load["_load() / _loadline()"]
    Load --> Filter["Filters\n(Resampler, Replayer, Custom)"]
    Filter --> DataBuffer["Data Buffers\n(LineBuffer arrays)"]
    DataBuffer --> Strategy["Strategy\n(next() method)"]
    DataBuffer --> Indicators["Indicators\n(MA, RSI, etc.)"]
    
    subgraph "Data Processing Pipeline"
        Load
        Filter
        DataBuffer
    end
```

Sources: [backtrader/feed.py](), [backtrader/lineiterator.py]()

## Common Usage Patterns

### Adding Data to Cerebro

```python
# Basic data addition
cerebro.adddata(bt.feeds.YahooFinanceData(dataname='AAPL'))

# With timeframe specification
data = bt.feeds.YahooFinanceData(
    dataname='AAPL',
    fromdate=datetime(2019, 1, 1),
    todate=datetime(2019, 12, 31),
    timeframe=bt.TimeFrame.Days
)
cerebro.adddata(data)

# With resampling
data = bt.feeds.YahooFinanceData(dataname='AAPL')
data.resample(timeframe=bt.TimeFrame.Weeks, compression=1)
cerebro.adddata(data)
```

### Accessing Data in Strategies

```python
def next(self):
    # Current values
    current_close = self.data.close[0]
    current_high = self.data.high[0]
    
    # Historical values
    prev_close = self.data.close[1]
    prev_high = self.data.high[1]
    
    # Multiple data feeds
    aapl_close = self.datas[0].close[0]
    msft_close = self.datas[1].close[0]
    
    # Date/time access
    current_date = self.data.datetime.date(0)
    current_time = self.data.datetime.time(0)
```

This data handling system is designed to be both intuitive for simple use cases and flexible for advanced scenarios.

---

