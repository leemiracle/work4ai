<!-- source: DeepWiki mcp.deepwiki.com · repo gbeced/pyalgotrade · page 3 Data Management · fetched 2026-11-12 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyalgotrade/bar.py](pyalgotrade/bar.py)
- [pyalgotrade/barfeed/__init__.py](pyalgotrade/barfeed/__init__.py)
- [pyalgotrade/barfeed/csvfeed.py](pyalgotrade/barfeed/csvfeed.py)
- [pyalgotrade/barfeed/membf.py](pyalgotrade/barfeed/membf.py)
- [pyalgotrade/barfeed/ninjatraderfeed.py](pyalgotrade/barfeed/ninjatraderfeed.py)
- [pyalgotrade/barfeed/resampled.py](pyalgotrade/barfeed/resampled.py)
- [pyalgotrade/barfeed/sqlitefeed.py](pyalgotrade/barfeed/sqlitefeed.py)
- [pyalgotrade/barfeed/yahoofeed.py](pyalgotrade/barfeed/yahoofeed.py)
- [pyalgotrade/dataseries/__init__.py](pyalgotrade/dataseries/__init__.py)
- [pyalgotrade/dataseries/resampled.py](pyalgotrade/dataseries/resampled.py)
- [pyalgotrade/feed/__init__.py](pyalgotrade/feed/__init__.py)
- [pyalgotrade/feed/csvfeed.py](pyalgotrade/feed/csvfeed.py)
- [pyalgotrade/feed/memfeed.py](pyalgotrade/feed/memfeed.py)
- [pyalgotrade/resamplebase.py](pyalgotrade/resamplebase.py)
- [pyalgotrade/tools/resample.py](pyalgotrade/tools/resample.py)
- [pyalgotrade/utils/dt.py](pyalgotrade/utils/dt.py)
- [testcases/dataseries_test.py](testcases/dataseries_test.py)
- [testcases/dbfeed_test.py](testcases/dbfeed_test.py)
- [testcases/memfeed_test.py](testcases/memfeed_test.py)
- [testcases/resample_test.py](testcases/resample_test.py)
- [testcases/talib_test.py](testcases/talib_test.py)
- [testcases/technical_bollinger_test.py](testcases/technical_bollinger_test.py)
- [testcases/technical_ma_test.py](testcases/technical_ma_test.py)
- [testcases/technical_stoch_test.py](testcases/technical_stoch_test.py)
- [testcases/technical_vwap_test.py](testcases/technical_vwap_test.py)

</details>



The data management system in PyAlgoTrade provides classes and mechanisms for ingesting, processing, storing, and accessing market data. This page explains the core data structures, data feeds, and operations that form the foundation of PyAlgoTrade's data pipeline.

For information about specific data sources and bar feeds, see [Bar Feeds and Data Sources](#3.1). For details on how data is stored and manipulated in series, see [Data Series and Resampling](#3.2).

## Core Data Concepts

PyAlgoTrade's data management system is built around several key abstractions:

1. **Bars** - Represent trading activity for a security in a specific time period
2. **Bar Feeds** - Provide bars from various data sources
3. **Data Series** - Store sequences of data points with associated timestamps
4. **Data Transformations** - Operations that convert data between formats or frequencies

```mermaid
flowchart TD
    subgraph "Data Management Overview"
        A["External Data Sources"] --> B["Bar Feeds"]
        B --> C["Bars"]
        C --> D["Data Series"]
        D --> E["Strategy"]
        D --> F["Technical Indicators"]
        D --> G["Data Transformations"]
        G --> D
    end
```

Sources: [pyalgotrade/bar.py:1-304](), [pyalgotrade/barfeed/__init__.py:1-202](), [pyalgotrade/dataseries/__init__.py:1-148]()

## Bar Representation

The fundamental unit of market data in PyAlgoTrade is the `Bar`, which represents trading activity for a security over a specific time period. Bars contain Open, High, Low, Close, Volume, and Adjusted Close data.

### Bar Structure

```mermaid
classDiagram
    class Bar {
        <<abstract>>
        +getDateTime()
        +getOpen(adjusted)
        +getHigh(adjusted)
        +getLow(adjusted)
        +getClose(adjusted)
        +getVolume()
        +getAdjClose()
        +getPrice()
        +getTypicalPrice()
        +getFrequency()
    }
    
    class BasicBar {
        -__dateTime
        -__open
        -__high
        -__low
        -__close
        -__volume
        -__adjClose
        -__frequency
        -__useAdjustedValue
        -__extra
        +setUseAdjustedValue(useAdjusted)
    }
    
    class Bars {
        -__barDict
        -__dateTime
        +getBar(instrument)
        +getInstruments()
        +getDateTime()
    }
    
    Bar <|-- BasicBar
    Bars o-- "many" BasicBar
```

Sources: [pyalgotrade/bar.py:49-114](), [pyalgotrade/bar.py:119-243](), [pyalgotrade/bar.py:245-304]()

### Frequency Constants

PyAlgoTrade defines standard constants for bar frequencies:

| Constant | Value | Description |
|----------|-------|-------------|
| Frequency.TRADE | -1 | Bar represents a single trade |
| Frequency.SECOND | 1 | 1-second bars |
| Frequency.MINUTE | 60 | 1-minute bars |
| Frequency.HOUR | 3600 | 1-hour bars |
| Frequency.DAY | 86400 | 1-day bars |
| Frequency.WEEK | 604800 | 1-week bars |
| Frequency.MONTH | 2678400 | 1-month bars (31 days) |

Sources: [pyalgotrade/bar.py:26-47]()

## Bar Feeds

Bar feeds provide access to market data from different sources. They implement a common interface that allows strategies to process bars regardless of the data source.

### Bar Feed Hierarchy

```mermaid
classDiagram
    class BaseFeed {
        <<abstract>>
        +start()
        +stop()
        +join()
        +getNextValues()
        +eof()
        +peekDateTime()
        +reset()
    }
    
    class BaseBarFeed {
        +getFrequency()
        +registerInstrument(instrument)
        +getRegisteredInstruments()
        +getDefaultInstrument()
        +getDataSeries(instrument)
        +getCurrentBars()
        +getLastBar(instrument)
        +barsHaveAdjClose()
    }
    
    class MemFeed {
        +addBarsFromSequence(instrument, bars)
    }
    
    class BarFeed {
        +addBarsFromCSV(instrument, path, rowParser)
        +setBarFilter(barFilter)
    }
    
    class GenericBarFeed {
        +setDateTimeFormat(format)
        +setColumnName(col, name)
        +setBarClass(barClass)
    }
    
    class Feed {
        +addBarsFromCSV(instrument, path, timezone)
    }
    
    BaseFeed <|-- BaseBarFeed
    BaseBarFeed <|-- MemFeed
    MemFeed <|-- BarFeed
    BarFeed <|-- GenericBarFeed
    BarFeed <|-- Feed
```

Sources: [pyalgotrade/feed/__init__.py:37-121](), [pyalgotrade/barfeed/__init__.py:33-153](), [pyalgotrade/barfeed/membf.py:35-119](), [pyalgotrade/barfeed/csvfeed.py:92-299](), [pyalgotrade/barfeed/yahoofeed.py:89-152]()

### Bar Feed Types

PyAlgoTrade includes several specialized bar feed implementations:

| Feed Type | Description | Source File |
|-----------|-------------|-------------|
| csvfeed.GenericBarFeed | For loading bars from generic CSV files | barfeed/csvfeed.py |
| yahoofeed.Feed | For Yahoo Finance CSV data | barfeed/yahoofeed.py |
| sqlitefeed.Feed | For SQLite database data | barfeed/sqlitefeed.py |
| ninjatraderfeed.Feed | For NinjaTrader exports | barfeed/ninjatraderfeed.py |
| OptimizerBarFeed | Used by the optimizer module | barfeed/__init__.py |

Sources: [pyalgotrade/barfeed/csvfeed.py:205-299](), [pyalgotrade/barfeed/yahoofeed.py:89-152](), [pyalgotrade/barfeed/sqlitefeed.py:142-156](), [pyalgotrade/barfeed/ninjatraderfeed.py:103-149](), [pyalgotrade/barfeed/__init__.py:157-201]()

## Data Series

Data series are collections of values associated with datetimes. They provide the foundation for accessing and manipulating time series data in PyAlgoTrade.

### Data Series Hierarchy

```mermaid
classDiagram
    class DataSeries {
        <<abstract>>
        +__len__()
        +__getitem__(key)
        +getValueAbsolute(pos)
        +getDateTimes()
    }
    
    class SequenceDataSeries {
        -__values
        -__dateTimes
        +append(value)
        +appendWithDateTime(dateTime, value)
        +setMaxLen(maxLen)
        +getMaxLen()
    }
    
    class BarDataSeries {
        +getOpenDataSeries()
        +getHighDataSeries()
        +getLowDataSeries()
        +getCloseDataSeries()
        +getVolumeDataSeries()
        +getAdjCloseDataSeries()
        +getPriceDataSeries()
    }
    
    DataSeries <|-- SequenceDataSeries
    SequenceDataSeries <|-- BarDataSeries
```

Sources: [pyalgotrade/dataseries/__init__.py:42-147](), [pyalgotrade/dataseries/bards.py]()

### Data Series Operations

Key operations available on data series include:

1. **Indexing** - Access values by position using array-like syntax
2. **Slicing** - Extract ranges of values
3. **Length** - Get the number of values in the series
4. **DateTime access** - Get timestamps associated with values
5. **Event subscription** - Subscribe to new value events

Sources: [pyalgotrade/dataseries/__init__.py:55-77](), [testcases/dataseries_test.py:33-65]()

## Data Flow

The following diagram illustrates how data flows through PyAlgoTrade's data management system:

```mermaid
sequenceDiagram
    participant Source as "Data Source"
    participant Feed as "Bar Feed"
    participant DS as "Data Series"
    participant Strategy as "Strategy"
    participant Indicator as "Technical Indicator"
    
    Source->>Feed: Data Input
    
    loop For each bar
        Feed->>Feed: Process Bar
        Feed->>DS: appendWithDateTime(dateTime, value)
        DS->>DS: Emit newValueEvent
        DS-->>Strategy: Notify New Value
        DS-->>Indicator: Notify New Value
        Feed->>Strategy: dispatch()
        Strategy->>Strategy: onBars(bars)
    end
```

Sources: [pyalgotrade/barfeed/__init__.py:152-152](), [pyalgotrade/feed/__init__.py:105-109](), [pyalgotrade/dataseries/__init__.py:144-144]()

## Data Transformation

PyAlgoTrade provides mechanisms for transforming data, with resampling being the most common transformation.

### Resampling

Resampling allows conversion between different frequencies (e.g., minute bars to hourly bars).

```mermaid
flowchart TD
    A["Original Data Series"] --> B["Resampler"]
    B --> C["Build Range"]
    B --> D["Create Grouper"]
    C --> E["Group Values"]
    D --> E
    E --> F["Generate New Values"]
    F --> G["Resampled Data Series"]
    
    subgraph "Key Classes"
        H["ResampledBarDataSeries"]
        I["ResampledDataSeries"]
        J["Grouper"]
        K["TimeRange"]
    end
```

Sources: [pyalgotrade/dataseries/resampled.py:27-159](), [pyalgotrade/resamplebase.py:1-160](), [pyalgotrade/tools/resample.py:1-108]()

### Resampling Process

1. **Range Building** - Determine the time range a value belongs to
2. **Grouping** - Collect values that belong to the same range
3. **Aggregation** - Apply aggregation functions to grouped values
4. **Output** - Generate new, resampled values

The library supports resampling for various frequencies:
- Intraday (seconds, minutes, hours)
- Daily
- Weekly
- Monthly

Sources: [pyalgotrade/resamplebase.py:28-109](), [pyalgotrade/dataseries/resampled.py:70-96]()

## Working with Data Management

### Loading Data

```python
# Example: Loading bar data from CSV file
from pyalgotrade.barfeed import csvfeed
from pyalgotrade import bar

# Create a bar feed
feed = csvfeed.GenericBarFeed(bar.Frequency.DAY)

# Add data for an instrument
feed.addBarsFromCSV("orcl", "orcl-2010.csv")
```

### Accessing Data

```python
# Getting a data series for an instrument
ds = feed.getDataSeries("orcl")

# Accessing values
firstBar = ds[0]  # First bar
lastBar = ds[-1]  # Last bar
recentBars = ds[-5:]  # Last 5 bars

# Extracting OHLCV values
open = ds.getOpenDataSeries()
high = ds.getHighDataSeries()
low = ds.getLowDataSeries()
close = ds.getCloseDataSeries()
volume = ds.getVolumeDataSeries()
```

### Resampling Data

```python
# Example: Resampling minute data to hourly data
from pyalgotrade.dataseries import resampled
from pyalgotrade import bar

# Create a resampled data series
hourlyDS = resampled.ResampledBarDataSeries(minuteDS, bar.Frequency.HOUR)

# Force a resample check with the current datetime
hourlyDS.checkNow(currentDateTime)
```

Sources: [pyalgotrade/dataseries/resampled.py:111-145](), [pyalgotrade/tools/resample.py:82-108]()

## Data Series Bounds and Performance

PyAlgoTrade's data series can be bounded to limit memory usage:

```python
# Creating a bounded data series
from pyalgotrade.dataseries import SequenceDataSeries
ds = SequenceDataSeries(maxLen=1000)  # Only keep last 1000 values
```

When a bounded data series reaches its maximum length, adding new values causes older values to be discarded.

The default maximum length is defined in `dataseries.DEFAULT_MAX_LEN` (1024 by default).

Sources: [pyalgotrade/dataseries/__init__.py:29-37](), [pyalgotrade/dataseries/__init__.py:91-95](), [testcases/dataseries_test.py:98-105]()

## Date and Time Handling

PyAlgoTrade provides utilities for working with datetimes:

1. **Timezone localization** - Convert naive datetimes to timezone-aware ones
2. **UTC conversion** - Convert datetimes to UTC for standardization
3. **Timestamp conversion** - Convert between datetime objects and Unix timestamps

```python
from pyalgotrade.utils import dt
import pytz

# Localize a datetime to a timezone
nyDateTime = dt.localize(datetime, pytz.timezone("US/Eastern"))

# Convert to UTC
utcDateTime = dt.as_utc(nyDateTime)
```

Sources: [pyalgotrade/utils/dt.py:25-67]()

## Integration with Technical Indicators

Data series integrate seamlessly with technical indicators, which take data series as inputs and produce new data series as outputs.

```mermaid
flowchart LR
    A["Bar Feed"] --> B["Data Series"]
    B --> C["Technical Indicator"]
    C --> D["New Data Series"]
    D --> E["Strategy Decision"]
```

Sources: [testcases/technical_ma_test.py:39-152](), [testcases/technical_stoch_test.py:40-95]()

---

