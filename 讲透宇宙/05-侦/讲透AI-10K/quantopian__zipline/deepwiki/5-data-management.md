<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/zipline · page 5 Data Management · fetched 2026-11-19 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/test_adjustments.py](tests/data/test_adjustments.py)
- [tests/data/test_daily_bars.py](tests/data/test_daily_bars.py)
- [tests/data/test_hdf5_daily_bars.py](tests/data/test_hdf5_daily_bars.py)
- [tests/data/test_minute_bars.py](tests/data/test_minute_bars.py)
- [tests/data/test_resample.py](tests/data/test_resample.py)
- [tests/pipeline/test_us_equity_pricing_loader.py](tests/pipeline/test_us_equity_pricing_loader.py)
- [zipline/currency.py](zipline/currency.py)
- [zipline/data/_adjustments.pyx](zipline/data/_adjustments.pyx)
- [zipline/data/_equities.pyx](zipline/data/_equities.pyx)
- [zipline/data/_minute_bar_internal.pyx](zipline/data/_minute_bar_internal.pyx)
- [zipline/data/_resample.pyx](zipline/data/_resample.pyx)
- [zipline/data/adjustments.py](zipline/data/adjustments.py)
- [zipline/data/bar_reader.py](zipline/data/bar_reader.py)
- [zipline/data/bcolz_daily_bars.py](zipline/data/bcolz_daily_bars.py)
- [zipline/data/hdf5_daily_bars.py](zipline/data/hdf5_daily_bars.py)
- [zipline/data/in_memory_daily_bars.py](zipline/data/in_memory_daily_bars.py)
- [zipline/data/minute_bars.py](zipline/data/minute_bars.py)
- [zipline/data/resample.py](zipline/data/resample.py)
- [zipline/data/session_bars.py](zipline/data/session_bars.py)
- [zipline/pipeline/loaders/synthetic.py](zipline/pipeline/loaders/synthetic.py)

</details>



This page documents the data management infrastructure in Zipline, explaining how market data is stored, organized, accessed, and processed. The focus is on the various storage formats, data readers/writers, and mechanisms for handling price data, adjustments for corporate actions, and currency-aware operations.

For information about integrating data into the Pipeline API, see [Pipeline API](#3). For details about the execution systems that use this data, see [Execution System](#4).

## Overview of Data Management in Zipline

Zipline's data management system handles three main types of financial data:

1. **Price data (OHLCV)** at both minute and daily frequencies
2. **Corporate actions data** (splits, dividends, mergers)
3. **Asset metadata** with supporting information

The architecture emphasizes efficient storage and retrieval through specialized formats, properly adjusted historical prices, and support for multiple currencies and countries.

```mermaid
graph TD
    subgraph "Data Storage Formats"
        HDF5["HDF5 Daily Bars (.h5)"]
        Bcolz["BColz Minute Bars (.bcolz)"]
        SQLite["SQLite Adjustments DB"]
    end
    
    subgraph "Writer Classes"
        HDF5DailyBarWriter --> HDF5
        BcolzMinuteBarWriter --> Bcolz
        SQLiteAdjustmentWriter --> SQLite
    end
    
    subgraph "Reader Classes"
        HDF5 --> HDF5DailyBarReader
        HDF5 --> MultiCountryDailyBarReader
        Bcolz --> BcolzMinuteBarReader
        SQLite --> SQLiteAdjustmentReader
    end
    
    subgraph "Data Consumers"
        HDF5DailyBarReader --> TradingAlgorithm
        MultiCountryDailyBarReader --> TradingAlgorithm
        BcolzMinuteBarReader --> TradingAlgorithm
        SQLiteAdjustmentReader --> TradingAlgorithm
        
        HDF5DailyBarReader --> PipelineEngine
        BcolzMinuteBarReader --> PipelineEngine
        SQLiteAdjustmentReader --> PipelineEngine
    end
```

Sources: [zipline/data/hdf5_daily_bars.py:1-20](). [zipline/data/minute_bars.py:1-20](). [zipline/data/adjustments.py:1-20]().

## Storage Formats

### HDF5 Daily Bars

Daily bar data is stored in HDF5 format, organizing price information hierarchically by country:

```mermaid
graph TD
    HDF5File["HDF5 File (.h5)"]
    
    subgraph "Country US"
        US_Data["data/"]
        US_Index["index/"]
        US_Lifetimes["lifetimes/"]
        US_Currency["currency/"]
        
        US_Data_Open["open"] 
        US_Data_High["high"]
        US_Data_Low["low"] 
        US_Data_Close["close"]
        US_Data_Volume["volume"]
        
        US_Index_Sid["sid"]
        US_Index_Day["day"]
        
        US_Lifetimes_Start["start_date"]
        US_Lifetimes_End["end_date"]
        
        US_Currency_Code["code"]
    end
    
    HDF5File --> US["US/"]
    HDF5File --> CA["CA/"]
    
    US --> US_Data
    US --> US_Index
    US --> US_Lifetimes
    US --> US_Currency
    
    US_Data --> US_Data_Open
    US_Data --> US_Data_High
    US_Data --> US_Data_Low
    US_Data --> US_Data_Close
    US_Data --> US_Data_Volume
    
    US_Index --> US_Index_Sid
    US_Index --> US_Index_Day
    
    US_Lifetimes --> US_Lifetimes_Start
    US_Lifetimes --> US_Lifetimes_End
    
    US_Currency --> US_Currency_Code
```

Key features:
- OHLCV data stored as scaled uint32 values (using scaling factors for precision)
- Organized with a row per sid and column per session
- Indexed by both assets (sids) and days
- Tracks asset lifetimes (start/end dates)
- Stores currency code for each asset
- Multi-country support with separate groups for each country code

Sources: [zipline/data/hdf5_daily_bars.py:1-98](). [zipline/data/hdf5_daily_bars.py:150-170]().

### BColz Minute Bars

Minute-level price data uses BColz format for efficient compression and access:

```mermaid
graph TD
    RootDir["Root Directory"]
    
    Metadata["metadata.json"]
    subgraph "Asset Directory Structure"
        SidDir0["00/"]
        SidDir1["00/"]
        SidSubdir["00/000001.bcolz/"]
        
        Columns["Columns:"]
        Open["open"]
        High["high"]
        Low["low"]
        Close["close"]
        Volume["volume"]
    end
    
    RootDir --> Metadata
    RootDir --> SidDir0
    SidDir0 --> SidDir1
    SidDir1 --> SidSubdir
    SidSubdir --> Columns
    Columns --> Open
    Columns --> High
    Columns --> Low
    Columns --> Close
    Columns --> Volume
```

Key features:
- Separate bcolz directory for each asset (sid)
- Organized subdirectory structure for filesystem efficiency
- Columns for each OHLCV field
- Asset-specific scaling factors for price fields
- Metadata including:
  - Trading calendar information
  - Start/end session dates
  - Minutes per day
  - OHLC ratio (scaling factor)

Sources: [zipline/data/minute_bars.py:184-437](). [zipline/data/minute_bars.py:52-58]().

### SQLite Adjustments Database

Corporate actions are stored in a SQLite database with dedicated tables:

```mermaid
graph TD
    AdjustmentsDB["SQLite Adjustments DB"]
    
    AdjustmentsDB --> Splits["splits table<br/>sid, ratio, effective_date"]
    AdjustmentsDB --> Mergers["mergers table<br/>sid, ratio, effective_date"]
    AdjustmentsDB --> Dividends["dividends table<br/>sid, ratio, effective_date"]
    
    AdjustmentsDB --> DivPayouts["dividend_payouts table<br/>sid, ex_date, declared_date,<br/>record_date, pay_date, amount"]
    AdjustmentsDB --> StockDivPayouts["stock_dividend_payouts table<br/>sid, ex_date, declared_date,<br/>record_date, pay_date,<br/>payment_sid, ratio"]
```

Key features:
- Tables for splits, mergers, and dividends
- Additional tables for dividend and stock dividend payouts
- Dates stored as seconds since epoch
- Ratios for adjustments (e.g., split ratio, dividend amount)
- Support for querying by date ranges and assets

Sources: [zipline/data/adjustments.py:28-75](). [zipline/data/adjustments.py:87-140]().

## Core Interfaces

Zipline uses a set of abstract base classes to define interfaces for accessing data:

```mermaid
classDiagram
    class BarReader {
        <<abstract>>
        +data_frequency
        +load_raw_arrays()
        +last_available_dt
        +trading_calendar
        +first_trading_day
    }
    
    class MinuteBarReader {
        +data_frequency = "minute"
    }
    
    class SessionBarReader {
        +data_frequency = "session"
        +sessions
    }
    
    class CurrencyAwareSessionBarReader {
        +currency_codes(sids)
    }
    
    BarReader <|-- MinuteBarReader
    BarReader <|-- SessionBarReader
    SessionBarReader <|-- CurrencyAwareSessionBarReader
    
    CurrencyAwareSessionBarReader <|-- HDF5DailyBarReader
    CurrencyAwareSessionBarReader <|-- MultiCountryDailyBarReader
    CurrencyAwareSessionBarReader <|-- BcolzDailyBarReader
    
    MinuteBarReader <|-- BcolzMinuteBarReader
```

Key interfaces:
- **BarReader**: Base abstract class for all data readers
- **MinuteBarReader**: Interface for minute frequency data
- **SessionBarReader**: Interface for daily/session data
- **CurrencyAwareSessionBarReader**: Extends SessionBarReader to handle multiple currencies

Sources: [zipline/data/bar_reader.py:18-42](). [zipline/data/session_bars.py:19-58](). [zipline/data/minute_bars.py:67-71]().

## Reading and Writing Data

### Data Readers

Data readers provide consistent interfaces for accessing price and adjustment data:

```mermaid
graph TD
    subgraph "BarReaders"
        BcolzReader["BcolzMinuteBarReader"]
        HDF5Reader["HDF5DailyBarReader"]
        MultiReader["MultiCountryDailyBarReader"]
    end
    
    subgraph "Methods"
        LoadRawArrays["load_raw_arrays()"]
        GetValue["get_value()"]
        LastTraded["get_last_traded_dt()"]
        Currency["currency_codes()"]
    end
    
    BcolzReader --> LoadRawArrays
    BcolzReader --> GetValue
    BcolzReader --> LastTraded
    
    HDF5Reader --> LoadRawArrays
    HDF5Reader --> GetValue
    HDF5Reader --> LastTraded
    HDF5Reader --> Currency
    
    MultiReader --> LoadRawArrays
    MultiReader --> GetValue
    MultiReader --> LastTraded
    MultiReader --> Currency
    
    subgraph "AdjustmentReaders"
        SQLiteReader["SQLiteAdjustmentReader"]
    end
    
    subgraph "AdjustmentMethods"
        LoadAdj["load_adjustments()"]
        LoadPricing["load_pricing_adjustments()"]
        DividendsExDate["get_dividends_with_ex_date()"]
        StockDividends["get_stock_dividends_with_ex_date()"]
    end
    
    SQLiteReader --> LoadAdj
    SQLiteReader --> LoadPricing
    SQLiteReader --> DividendsExDate
    SQLiteReader --> StockDividends
```

Key features:
- Consistent interface for loading data arrays
- Methods for querying individual values by datetime and asset
- Support for finding the last traded date
- Currency code lookups for assets
- Adjustment readers provide methods for various adjustment types

Sources: [zipline/data/hdf5_daily_bars.py:493-769](). [zipline/data/minute_bars.py:493-883](). [zipline/data/adjustments.py:141-336]().

### Data Writers

Writer classes handle the conversion and storage of data into appropriate formats:

```mermaid
graph TD
    subgraph "Writers"
        BcolzWriter["BcolzMinuteBarWriter"]
        HDF5Writer["HDF5DailyBarWriter"]
        SQLiteWriter["SQLiteAdjustmentWriter"]
    end
    
    subgraph "Input Data"
        OHLCV_Data["OHLCV Data Frames"]
        AdjustmentData["Adjustment Data (splits, dividends, mergers)"]
    end
    
    OHLCV_Data --> BcolzWriter
    OHLCV_Data --> HDF5Writer
    AdjustmentData --> SQLiteWriter
    
    subgraph "Storage"
        BcolzFiles[".bcolz directories"]
        HDF5Files[".h5 files"]
        SQLiteDB["SQLite database"]
    end
    
    BcolzWriter --> BcolzFiles
    HDF5Writer --> HDF5Files
    SQLiteWriter --> SQLiteDB
```

Key operations:
- Validating input data
- Scaling floating-point values for efficient storage
- Writing data to appropriate file formats
- Creating necessary metadata
- Handling edge cases like empty data sets

Sources: [zipline/data/hdf5_daily_bars.py:214-336](). [zipline/data/minute_bars.py:353-446](). [zipline/data/adjustments.py:338-940]().

## Data Processing and Resampling

Zipline includes utilities for processing and resampling data between frequencies:

### Minute to Session Conversion

Methods for aggregating minute data to daily/session bars:

```mermaid
graph TD
    MinuteData["Minute Data"] --> Resampler["minute_to_session functions"]
    
    Resampler --> OpenFunc["_minute_to_session_open"]
    Resampler --> HighFunc["_minute_to_session_high"]
    Resampler --> LowFunc["_minute_to_session_low"]
    Resampler --> CloseFunc["_minute_to_session_close"]
    Resampler --> VolumeFunc["_minute_to_session_volume"]
    
    OpenFunc --> Daily["Daily OHLCV Data"]
    HighFunc --> Daily
    LowFunc --> Daily
    CloseFunc --> Daily
    VolumeFunc --> Daily
```

Key operations:
- First value of day for open
- Maximum value of day for high
- Minimum value of day for low
- Last value of day for close
- Sum of values for volume
- Handling of missing data

Sources: [zipline/data/resample.py:42-100](). [zipline/data/_resample.pyx:18-100]().

### Daily History Aggregator

The `DailyHistoryAggregator` provides on-the-fly aggregation of minute data to daily bars:

```mermaid
graph TD
    MinuteReader["MinuteBarReader"] --> DHA["DailyHistoryAggregator"]
    
    DHA --> Opens["opens(assets, dt)"]
    DHA --> Highs["highs(assets, dt)"]
    DHA --> Lows["lows(assets, dt)"]
    DHA --> Closes["closes(assets, dt)"]
    DHA --> Volumes["volumes(assets, dt)"]
    
    Opens --> History["Algorithm history() calls"]
    Highs --> History
    Lows --> History
    Closes --> History
    Volumes --> History
```

Key features:
- Aggregates minute data on-demand for history calls
- Maintains caching to avoid redundant calculations
- Implements OHLCV aggregation logic for each field
- Handles asset lifetimes and missing data
- Supports sliding window aggregation as simulation progresses

Sources: [zipline/data/resample.py:103-608]().

## Currency Awareness

Zipline supports assets denominated in different currencies:

```mermaid
graph TD
    Assets["Asset Data"] --> Currency["Currency Code (e.g., USD, CAD)"]
    
    Currency --> CurrencyReader["CurrencyAwareSessionBarReader"]
    
    CurrencyReader --> HDF5Reader["HDF5DailyBarReader"]
    CurrencyReader --> MultiReader["MultiCountryDailyBarReader"]
    
    HDF5Reader --> Algorithm["Trading Algorithm"]
    MultiReader --> Algorithm
```

Key features:
- Currency codes stored with assets
- Reader interfaces to access currency information
- Support for multiple countries with different currencies
- ISO-4217 currency representation

Sources: [zipline/data/hdf5_daily_bars.py:147-151](). [zipline/data/session_bars.py:38-58](). [zipline/currency.py:8-77]().

## Error Handling and Edge Cases

The data management system handles various error cases:

```mermaid
graph TD
    Request["Data Request"] --> Validation["Data Validation"]
    
    Validation -->|Valid| Data["Return Data"]
    Validation -->|Invalid| Errors["Error Cases"]
    
    Errors --> NoDataForSid["NoDataForSid"]
    Errors --> NoDataOnDate["NoDataOnDate"]
    Errors --> NoDataBeforeDate["NoDataBeforeDate"]
    Errors --> NoDataAfterDate["NoDataAfterDate"]
    Errors --> WindowLengthTooLong["WindowLengthTooLong"]
```

Common error cases:
- Requesting data for non-existent assets
- Attempting to access data before asset's start date
- Attempting to access data after asset's end date
- Requesting data for non-trading days
- Excessive window lengths for history calls

Sources: [zipline/data/bar_reader.py:18-36](). [zipline/data/hdf5_daily_bars.py:669-680]().

## Usage Patterns

Common usage patterns for the data management system:

### Reading Data for Backtesting

```python
# Creating a daily bar reader from an HDF5 file
reader = HDF5DailyBarReader.from_path('daily_bars.h5', 'US')

# Loading daily OHLCV data for a date range and assets
arrays = reader.load_raw_arrays(
    ['open', 'high', 'low', 'close', 'volume'],
    start_date,
    end_date,
    [1, 2, 3]  # Asset IDs
)

# Getting individual price values
close_price = reader.get_value(sid=1, dt=some_date, field='close')

# Getting last traded date for an asset
last_date = reader.get_last_traded_dt(asset, some_date)
```

### Handling Adjustments

```python
# Loading an adjustments database
adj_reader = SQLiteAdjustmentReader('adjustments.db')

# Getting adjustments for a date range
adjustments = adj_reader.load_adjustments(
    dates,
    assets,
    should_include_splits=True,
    should_include_mergers=True,
    should_include_dividends=True,
    adjustment_type='all'
)

# Getting dividends with a specific ex-date
dividends = adj_reader.get_dividends_with_ex_date(
    assets,
    ex_date,
    asset_finder
)
```

### Data Resampling

```python
# Converting minute data to session data
daily_frame = minute_frame_to_session_frame(minute_frame, calendar)

# Using DailyHistoryAggregator for on-the-fly aggregation
aggregator = DailyHistoryAggregator(
    market_opens,
    minute_reader,
    trading_calendar
)

# Getting daily close prices from minute data
daily_closes = aggregator.closes(assets, dt)
```

Sources: [zipline/data/hdf5_daily_bars.py:554-769](). [zipline/data/adjustments.py:142-205](). [zipline/data/resample.py:42-67]().

---

