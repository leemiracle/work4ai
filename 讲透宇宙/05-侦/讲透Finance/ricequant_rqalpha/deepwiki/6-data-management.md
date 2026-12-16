<!-- source: DeepWiki mcp.deepwiki.com · repo ricequant/rqalpha · page 6 Data Management · fetched 2026-11-12 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [rqalpha/data/base_data_source/data_source.py](rqalpha/data/base_data_source/data_source.py)
- [rqalpha/data/base_data_source/storages.py](rqalpha/data/base_data_source/storages.py)
- [rqalpha/data/bundle.py](rqalpha/data/bundle.py)
- [rqalpha/data/data_proxy.py](rqalpha/data/data_proxy.py)
- [rqalpha/data/trading_dates_mixin.py](rqalpha/data/trading_dates_mixin.py)
- [rqalpha/environment.py](rqalpha/environment.py)
- [rqalpha/interface.py](rqalpha/interface.py)
- [rqalpha/model/instrument.py](rqalpha/model/instrument.py)
- [rqalpha/utils/datetime_func.py](rqalpha/utils/datetime_func.py)
- [setup.cfg](setup.cfg)
- [tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py](tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py)

</details>



## Purpose and Scope

This document describes RQAlpha's data management architecture, covering how market data is acquired, stored, and accessed during strategy execution. It explains the bundle system, data source abstraction layer, and caching mechanisms that enable efficient backtesting and simulation.

For detailed information on specific subsystems:
- Bundle generation and update processes: see [Data Bundle System](#6.1)
- Data access patterns and caching strategies: see [Data Proxy & Access](#6.2)
- Trading calendar utilities: see [Trading Calendar System](#6.3)

## Architecture Overview

RQAlpha's data management system follows a layered architecture that separates data acquisition, storage, and access:

```mermaid
graph TB
    subgraph "Data Acquisition"
        RQDatac[RQDatac API]
        BundleGen["bundle.py<br/>Bundle Generation"]
        CLI["CLI Commands<br/>download-bundle<br/>update-bundle"]
    end
    
    subgraph "Storage Layer"
        Bundle[("~/.rqalpha/bundle/<br/>HDF5 & Pickle Files")]
        InstrumentsPk["instruments.pk"]
        StocksH5["stocks.h5"]
        FuturesH5["futures.h5"]
        DividendsH5["dividends.h5"]
        TradingDatesNpy["trading_dates.npy"]
    end
    
    subgraph "Data Source Layer"
        Storages["storages.py<br/>DayBarStore<br/>DividendStore<br/>InstrumentStore"]
        BaseDataSource["data_source.py<br/>BaseDataSource"]
        Cache["LRU Caches<br/>_all_day_bars_of<br/>_filtered_day_bars"]
    end
    
    subgraph "Access Layer"
        DataProxy["data_proxy.py<br/>DataProxy"]
        TradingDatesMixin["trading_dates_mixin.py<br/>TradingDatesMixin"]
    end
    
    subgraph "Consumer Layer"
        Strategy["User Strategy<br/>history_bars()<br/>instruments()"]
        Environment["Environment<br/>Global State"]
    end
    
    CLI --> BundleGen
    RQDatac --> BundleGen
    BundleGen --> Bundle
    
    Bundle --> InstrumentsPk
    Bundle --> StocksH5
    Bundle --> FuturesH5
    Bundle --> DividendsH5
    Bundle --> TradingDatesNpy
    
    InstrumentsPk --> Storages
    StocksH5 --> Storages
    FuturesH5 --> Storages
    DividendsH5 --> Storages
    TradingDatesNpy --> Storages
    
    Storages --> BaseDataSource
    BaseDataSource --> Cache
    Cache --> DataProxy
    TradingDatesMixin --> DataProxy
    
    DataProxy --> Strategy
    DataProxy --> Environment
    
    style Bundle fill:#f9f9f9
    style BaseDataSource fill:#e1f5ff
    style DataProxy fill:#ffe1f5
```

**Diagram: Data Management Architecture Layers**

Sources: [rqalpha/data/bundle.py:1-635](), [rqalpha/data/data_proxy.py:1-349](), [rqalpha/data/base_data_source/data_source.py:1-600](), [rqalpha/data/base_data_source/storages.py:1-313]()

## Data Flow Pipeline

The following diagram illustrates how data flows from acquisition to strategy consumption:

```mermaid
graph LR
    subgraph "Acquisition Phase"
        A1["rqdatac.all_instruments()"]
        A2["rqdatac.get_price()"]
        A3["rqdatac.get_dividend()"]
    end
    
    subgraph "Generation Phase"
        B1["GenerateDayBarTask"]
        B2["GenerateDividendBundle"]
        B3["gen_instruments()"]
        B4["gen_trading_dates()"]
    end
    
    subgraph "Storage Phase"
        C1["h5py.File.create_dataset()"]
        C2["pickle.dump()"]
        C3["np.save()"]
    end
    
    subgraph "Load Phase"
        D1["DayBarStore.get_bars()"]
        D2["DividendStore.get_dividend()"]
        D3["load_instruments_from_pkl()"]
        D4["ExchangeTradingCalendarStore"]
    end
    
    subgraph "Cache Phase"
        E1["@lru_cache<br/>_all_day_bars_of()"]
        E2["@lru_cache<br/>_filtered_day_bars()"]
    end
    
    subgraph "Access Phase"
        F1["DataProxy.history_bars()"]
        F2["DataProxy.instruments()"]
        F3["DataProxy.get_dividend()"]
    end
    
    A1 --> B3
    A2 --> B1
    A3 --> B2
    
    B1 --> C1
    B2 --> C1
    B3 --> C2
    B4 --> C3
    
    C1 --> D1
    C1 --> D2
    C2 --> D3
    C3 --> D4
    
    D1 --> E1
    E1 --> E2
    
    E1 --> F1
    D3 --> F2
    D2 --> F3
```

**Diagram: Data Flow from Acquisition to Access**

Sources: [rqalpha/data/bundle.py:43-519](), [rqalpha/data/base_data_source/storages.py:199-313](), [rqalpha/data/base_data_source/data_source.py:217-367]()

## Data Source Abstraction

The `AbstractDataSource` interface defines the contract for data providers, allowing custom implementations while maintaining compatibility:

```mermaid
classDiagram
    class AbstractDataSource {
        <<interface>>
        +get_instruments(id_or_syms, types) Iterable~Instrument~
        +get_trading_calendars() Dict
        +get_dividend(instrument) ndarray
        +get_split(instrument) ndarray
        +get_bar(instrument, dt, frequency) ndarray
        +history_bars(instrument, bar_count, frequency, fields, dt) ndarray
        +history_ticks(instrument, count, dt) List~TickObject~
        +current_snapshot(instrument, frequency, dt) TickObject
        +is_suspended(order_book_id, dates) List~bool~
        +is_st_stock(order_book_id, dates) List~bool~
    }
    
    class BaseDataSource {
        -_id_instrument_map: Dict
        -_sym_instrument_map: Dict
        -_grouped_instruments: DefaultDict
        -_day_bar_stores: Dict
        -_dividend_stores: Dict
        -_calendar_stores: Dict
        +register_day_bar_store(type, store, market)
        +register_instruments(instruments)
        +register_dividend_store(type, store, market)
        +register_calendar_store(type, store)
        +get_dividend(instrument) ndarray
        +history_bars(...) ndarray
        +get_bar(instrument, dt, frequency) ndarray
    }
    
    class DayBarStore {
        -_path: str
        +get_bars(order_book_id) ndarray
        +get_date_range(order_book_id) Tuple
    }
    
    class DividendStore {
        -_path: str
        +get_dividend(order_book_id) ndarray
    }
    
    class ExchangeTradingCalendarStore {
        -_f: str
        +get_trading_calendar() DatetimeIndex
    }
    
    AbstractDataSource <|.. BaseDataSource
    BaseDataSource --> DayBarStore: uses
    BaseDataSource --> DividendStore: uses
    BaseDataSource --> ExchangeTradingCalendarStore: uses
```

**Diagram: Data Source Class Hierarchy**

Sources: [rqalpha/interface.py:286-584](), [rqalpha/data/base_data_source/data_source.py:88-367](), [rqalpha/data/base_data_source/storages.py:57-313]()

## Storage Layer Implementation

RQAlpha uses specialized storage classes for different data types:

| Storage Class | File Format | Data Type | Key Methods |
|---------------|-------------|-----------|-------------|
| `DayBarStore` | HDF5 (.h5) | Daily bars (OHLCV) | `get_bars(order_book_id)` |
| `FutureDayBarStore` | HDF5 (.h5) | Futures bars + open_interest | `get_bars(order_book_id)` |
| `DividendStore` | HDF5 (.h5) | Dividend records | `get_dividend(order_book_id)` |
| `SimpleFactorStore` | HDF5 (.h5) | Split factors, ex-cum factors | `get_factors(order_book_id)` |
| `YieldCurveStore` | HDF5 (.h5) | Treasury yield curves | `get_yield_curve(start, end, tenor)` |
| `InstrumentStore` | Pickle (.pk) | Instrument metadata | `load_instruments_from_pkl()` |
| `ExchangeTradingCalendarStore` | NumPy (.npy) | Trading dates | `get_trading_calendar()` |
| `DateSet` | HDF5 (.h5) | Suspended/ST days | `contains(order_book_id, dates)` |
| `FutureInfoStore` | JSON (.json) | Futures contract params | `get_future_info(obid, symbol)` |
| `ShareTransformationStore` | JSON (.json) | Stock transformations | `get_share_transformation(obid)` |

Sources: [rqalpha/data/base_data_source/storages.py:199-313]()

## BaseDataSource Registration Pattern

`BaseDataSource` uses a registration pattern to associate instrument types with their storage implementations:

```mermaid
graph TB
    subgraph "BaseDataSource.__init__()"
        Init["Load Configuration"]
        Init --> RegInst["register_instruments()"]
        Init --> RegDayBar["register_day_bar_store()"]
        Init --> RegDiv["register_dividend_store()"]
        Init --> RegCal["register_calendar_store()"]
    end
    
    subgraph "Registration Dictionaries"
        InstMap["_id_instrument_map<br/>_sym_instrument_map<br/>_grouped_instruments"]
        DayBarMap["_day_bar_stores<br/>(INSTRUMENT_TYPE, MARKET) -> Store"]
        DivMap["_dividend_stores<br/>(INSTRUMENT_TYPE, MARKET) -> Store"]
        CalMap["_calendar_stores<br/>TRADING_CALENDAR_TYPE -> Store"]
    end
    
    subgraph "Default Registrations"
        D1["CS -> DayBarStore(stocks.h5)"]
        D2["INDX -> DayBarStore(indexes.h5)"]
        D3["FUTURE -> FutureDayBarStore(futures.h5)"]
        D4["ETF/LOF/REITs -> DayBarStore(funds.h5)"]
        D5["CS/ETF/LOF -> DividendStore(dividends.h5)"]
        D6["CN_STOCK -> ExchangeTradingCalendarStore"]
    end
    
    RegInst --> InstMap
    RegDayBar --> DayBarMap
    RegDiv --> DivMap
    RegCal --> CalMap
    
    DayBarMap --> D1
    DayBarMap --> D2
    DayBarMap --> D3
    DayBarMap --> D4
    DivMap --> D5
    CalMap --> D6
```

**Diagram: BaseDataSource Registration Mechanism**

Sources: [rqalpha/data/base_data_source/data_source.py:94-148]()

## Caching Strategy

`BaseDataSource` employs LRU caching to optimize repeated data access:

```python
# Core caching methods in BaseDataSource
@lru_cache(None)
def _all_day_bars_of(self, instrument):
    """Cache all bars for an instrument (no size limit)"""
    return self._day_bar_stores[instrument.type, instrument.market].get_bars(instrument.order_book_id)

@lru_cache(None)
def _filtered_day_bars(self, instrument):
    """Cache filtered bars (volume > 0) for an instrument"""
    bars = self._all_day_bars_of(instrument)
    return bars[bars['volume'] > 0]

@lru_cache(2048)
def get_dividend(self, instrument):
    """Cache dividend data (max 2048 instruments)"""
    dividend_store = self._dividend_stores[instrument.type, instrument.market]
    return dividend_store.get_dividend(instrument.order_book_id)
```

**Cache Hierarchy:**

```mermaid
graph TB
    Strategy["Strategy calls<br/>history_bars()"]
    
    DP["DataProxy.history_bars()"]
    
    BDS["BaseDataSource.history_bars()"]
    
    Cache1["@lru_cache(None)<br/>_all_day_bars_of()"]
    Cache2["@lru_cache(None)<br/>_filtered_day_bars()"]
    
    Store["DayBarStore.get_bars()"]
    
    H5["HDF5 File I/O"]
    
    Strategy --> DP
    DP --> BDS
    BDS --> Cache1
    BDS --> Cache2
    Cache1 --> Store
    Cache2 --> Cache1
    Store --> H5
    
    Cache1 -."|Unlimited size<br/>Never evicted".-> Cache1
    Cache2 -."|Unlimited size<br/>Never evicted".-> Cache2
```

**Diagram: Data Access Caching Hierarchy**

Sources: [rqalpha/data/base_data_source/data_source.py:217-367]()

## DataProxy Facade

`DataProxy` provides a simplified interface for strategy code, delegating to `BaseDataSource` and adding convenience methods:

```mermaid
graph LR
    subgraph "Strategy APIs"
        S1["history_bars()"]
        S2["instruments()"]
        S3["get_dividend()"]
        S4["is_suspended()"]
        S5["get_bar()"]
    end
    
    subgraph "DataProxy Methods"
        DP1["DataProxy.history_bars()"]
        DP2["DataProxy.instruments()"]
        DP3["DataProxy.get_dividend()"]
        DP4["DataProxy.is_suspended()"]
        DP5["DataProxy.get_bar()"]
    end
    
    subgraph "BaseDataSource Methods"
        BDS1["BaseDataSource.history_bars()"]
        BDS2["BaseDataSource.get_instruments()"]
        BDS3["BaseDataSource.get_dividend()"]
        BDS4["BaseDataSource.is_suspended()"]
        BDS5["BaseDataSource.get_bar()"]
    end
    
    subgraph "Additional Processing"
        A1["Adjustment<br/>(adjust_type='pre')"]
        A2["Instrument lookup<br/>(order_book_id)"]
        A3["Date conversion"]
    end
    
    S1 --> DP1
    S2 --> DP2
    S3 --> DP3
    S4 --> DP4
    S5 --> DP5
    
    DP1 --> A1
    DP1 --> A2
    A1 --> BDS1
    A2 --> BDS2
    
    DP2 --> BDS2
    DP3 --> A2
    A2 --> BDS3
    DP4 --> A3
    A3 --> BDS4
    DP5 --> BDS5
```

**Diagram: DataProxy Method Delegation**

Sources: [rqalpha/data/data_proxy.py:40-349]()

## Data Adjustment

RQAlpha supports three adjustment types for historical bars:

| Adjustment Type | Description | Use Case |
|-----------------|-------------|----------|
| `'pre'` | Forward adjustment from `adjust_orig` date | Standard backtesting (default) |
| `'post'` | Backward adjustment from current date | Comparing with real historical prices |
| `'none'` | No adjustment applied | Futures, indices, raw price analysis |

The adjustment logic uses ex-cumulative factors stored in `ex_cum_factor.h5`:

```python
# Adjustment process
def adjust_bars(bars, ex_cum_factor, fields, adjust_type, adjust_orig):
    """
    Apply adjustment factors to historical bars
    
    bars: numpy structured array of bar data
    ex_cum_factor: cumulative adjustment factors from BaseDataSource.get_ex_cum_factor()
    fields: fields to adjust (e.g., 'open', 'close', 'high', 'low')
    adjust_type: 'pre', 'post', or 'none'
    adjust_orig: datetime for forward adjustment origin
    """
```

Sources: [rqalpha/data/base_data_source/adjust.py](), [rqalpha/data/base_data_source/data_source.py:270-367]()

## Data Types and Formats

### Bar Data Structure

```python
# Default DTYPE for daily bars (stocks, ETF, LOF, indices)
DEFAULT_DTYPE = np.dtype([
    ('datetime', np.uint64),      # Format: YYYYMMDDHHMMSS
    ('open', np.float64),
    ('close', np.float64),
    ('high', np.float64),
    ('low', np.float64),
    ('volume', np.float64),
])

# Futures bar DTYPE (extends DEFAULT_DTYPE)
FUTURE_DTYPE = np.dtype([
    ('datetime', np.uint64),
    ('open', np.float64),
    ('close', np.float64),
    ('high', np.float64),
    ('low', np.float64),
    ('volume', np.float64),
    ('open_interest', np.float64),  # Additional field for futures
])
```

Sources: [rqalpha/data/base_data_source/storages.py:199-232]()

### Dividend Data Structure

```python
# Dividend DTYPE
DIVIDEND_DTYPE = [
    ('book_closure_date', '<i8'),        # 股权登记日 YYYYMMDD
    ('announcement_date', '<i8'),        # 公告日 YYYYMMDD  
    ('dividend_cash_before_tax', '<f8'), # 税前现金分红
    ('ex_dividend_date', '<i8'),         # 除权除息日 YYYYMMDD
    ('payable_date', '<i8'),             # 派息日 YYYYMMDD
    ('round_lot', '<f8'),                # 分红单位 (每N股派发)
]
```

Sources: [rqalpha/interface.py:320-351](), [rqalpha/data/bundle.py:84-111]()

### Instrument Metadata

Instruments are stored as pickled dictionaries with the following key fields:

| Field | Description | Example |
|-------|-------------|---------|
| `order_book_id` | Unique identifier | "000001.XSHE" |
| `symbol` | Display name | "平安银行" |
| `type` | Instrument type | "CS", "Future", "ETF" |
| `listed_date` | Listing date | datetime(2016, 1, 4) |
| `de_listed_date` | Delisting date | datetime(2999, 12, 31) |
| `exchange` | Exchange code | "XSHE", "XSHG", "CFFEX" |
| `contract_multiplier` | Futures multiplier | 300.0 |
| `underlying_symbol` | Futures underlying | "IF" |
| `market_tplus` | T+N settlement | 1 |

Sources: [rqalpha/model/instrument.py:36-494](), [rqalpha/data/bundle.py:43-48]()

## Trading Calendar Management

The `TradingDatesMixin` provides calendar operations for `DataProxy`:

```mermaid
graph TB
    subgraph "TradingDatesMixin Methods"
        M1["get_trading_calendar(type)"]
        M2["get_trading_dates(start, end, type)"]
        M3["get_previous_trading_date(date, n, type)"]
        M4["get_next_trading_date(date, n, type)"]
        M5["is_trading_date(date, type)"]
        M6["count_trading_dates(start, end, type)"]
        M7["get_future_trading_date(dt)"]
    end
    
    subgraph "Calendar Storage"
        Store["ExchangeTradingCalendarStore"]
        NPY["trading_dates.npy"]
    end
    
    subgraph "Cache"
        Cache1["@lru_cache(64)<br/>get_previous_trading_date()"]
        Cache2["@lru_cache(64)<br/>get_next_trading_date()"]
        Cache3["@lru_cache(512)<br/>_get_future_trading_date()"]
    end
    
    M1 --> Store
    Store --> NPY
    
    M3 --> Cache1
    M4 --> Cache2
    M7 --> Cache3
    
    Cache1 --> M1
    Cache2 --> M1
    Cache3 --> M1
```

**Diagram: Trading Calendar Access Pattern**

Sources: [rqalpha/data/trading_dates_mixin.py:34-120]()

### Calendar Types

RQAlpha supports multiple trading calendar types:

```python
class TRADING_CALENDAR_TYPE:
    CN_STOCK = "CN_STOCK"           # China A-share market
    HK_STOCK = "HK_STOCK"           # Hong Kong stock market  
    SOUTHBOUND = "SOUTHBOUND"       # Southbound trading calendar
```

Each calendar type can be registered independently with its own trading dates array.

Sources: [rqalpha/const.py](), [rqalpha/data/trading_dates_mixin.py:39-42]()

## Automatic Update Bundle

For real-time data updates during strategy execution, RQAlpha provides `AutomaticUpdateBundle`:

```mermaid
sequenceDiagram
    participant Strategy
    participant AutoBundle as AutomaticUpdateBundle
    participant Lock as FileLock
    participant H5 as HDF5 File
    participant RQDatac
    
    Strategy->>AutoBundle: get_data(instrument, dt)
    AutoBundle->>AutoBundle: Check if instrument in updated list
    
    alt Not Yet Updated
        AutoBundle->>Lock: acquire(file.lock)
        AutoBundle->>H5: Check last_date in file
        
        alt Data is Stale
            AutoBundle->>RQDatac: fetch new data via API
            RQDatac-->>AutoBundle: return DataFrame
            AutoBundle->>H5: append new data
        end
        
        AutoBundle->>Lock: release()
        AutoBundle->>AutoBundle: Mark as updated
    end
    
    AutoBundle->>H5: Read data for (instrument, dt)
    AutoBundle-->>Strategy: Return ndarray
```

**Diagram: Automatic Update Bundle Flow**

The `AutomaticUpdateBundle` class automatically updates missing data during strategy execution:

```python
class AutomaticUpdateBundle:
    def __init__(self, path, filename, api, fields, end_date, start_date=START_DATE):
        """
        path: Directory to store the bundle
        filename: HDF5 filename (e.g., "open_auction_volume.h5")
        api: Callable to fetch data (e.g., rqdatac.get_open_auction_info)
        fields: List of fields to fetch
        end_date: End date for data range
        """
    
    def get_data(self, instrument, dt):
        """
        Get data for instrument at date dt, auto-updating if missing
        Returns: numpy.ndarray or None
        """
    
    @lru_cache(128)
    def _get_data_all_time(self, instrument):
        """Cached access to all historical data for instrument"""
    
    def _auto_update_task(self, instrument):
        """Update bundle with missing data using FileLock for concurrency"""
```

Sources: [rqalpha/data/bundle.py:537-635]()

## Bundle Generation Pipeline

The bundle generation process uses parallel task execution:

```mermaid
graph TB
    subgraph "CLI Command"
        CMD["rqalpha download-bundle<br/>rqalpha update-bundle"]
    end
    
    subgraph "Task Gathering"
        Gather["gather_tasks()"]
        T1["GenerateDayBarTask (stocks)"]
        T2["GenerateDayBarTask (indexes)"]
        T3["GenerateDayBarTask (futures)"]
        T4["GenerateDayBarTask (funds)"]
        T5["GenerateFileTask (instruments)"]
        T6["GenerateFileTask (trading_dates)"]
        T7["GenerateFileTask (GenerateDividendBundle)"]
        T8["GenerateFileTask (GenerateSplitBundle)"]
        T9["GenerateFileTask (GenerateExFactorBundle)"]
    end
    
    subgraph "Parallel Execution"
        Pool["ProgressedProcessPoolExecutor"]
        Worker1["Process 1"]
        Worker2["Process 2"]
        Worker3["Process N"]
    end
    
    subgraph "Data Sources"
        RQ1["rqdatac.get_price()"]
        RQ2["rqdatac.all_instruments()"]
        RQ3["rqdatac.get_dividend()"]
        RQ4["rqdatac.get_split()"]
        RQ5["rqdatac.get_ex_factor()"]
    end
    
    CMD --> Gather
    
    Gather --> T1
    Gather --> T2
    Gather --> T3
    Gather --> T4
    Gather --> T5
    Gather --> T6
    Gather --> T7
    Gather --> T8
    Gather --> T9
    
    T1 --> Pool
    T2 --> Pool
    T3 --> Pool
    T4 --> Pool
    T5 --> Pool
    T6 --> Pool
    T7 --> Pool
    T8 --> Pool
    T9 --> Pool
    
    Pool --> Worker1
    Pool --> Worker2
    Pool --> Worker3
    
    Worker1 --> RQ1
    Worker2 --> RQ2
    Worker3 --> RQ3
    Worker1 --> RQ4
    Worker2 --> RQ5
```

**Diagram: Bundle Generation Task Execution**

Sources: [rqalpha/data/bundle.py:489-534]()

## Key Classes and Methods Reference

### BaseDataSource
- **Location:** [rqalpha/data/base_data_source/data_source.py:88-420]()
- **Key Methods:**
  - `register_day_bar_store(instrument_type, store, market)` - Register bar data storage
  - `register_instruments(instruments)` - Register instrument metadata
  - `history_bars(instrument, bar_count, frequency, fields, dt, ...)` - Fetch historical bars
  - `get_bar(instrument, dt, frequency)` - Get single bar
  - `get_dividend(instrument)` - Get dividend history

### DataProxy
- **Location:** [rqalpha/data/data_proxy.py:40-349]()
- **Key Methods:**
  - `history_bars(order_book_id, bar_count, frequency, field, dt, ...)` - Strategy-facing bar access
  - `instruments(sym_or_ids)` - Get instrument(s) by ID or symbol
  - `get_dividend(order_book_id)` - Get dividend data
  - `is_suspended(order_book_id, dt, count)` - Check suspension status
  - `get_bar(order_book_id, dt, frequency)` - Get bar wrapped in BarObject

### Storage Classes
- **DayBarStore:** [rqalpha/data/base_data_source/storages.py:199-228]()
- **DividendStore:** [rqalpha/data/base_data_source/storages.py:234-244]()
- **ExchangeTradingCalendarStore:** [rqalpha/data/base_data_source/storages.py:57-64]()
- **FutureInfoStore:** [rqalpha/data/base_data_source/storages.py:66-126]()

### Bundle Generation
- **GenerateDayBarTask:** [rqalpha/data/bundle.py:370-398]()
- **GenerateDividendBundle:** [rqalpha/data/bundle.py:84-111]()
- **UpdateDayBarTask:** [rqalpha/data/bundle.py:400-473]()
- **update_bundle():** [rqalpha/data/bundle.py:532-534]()

### TradingDatesMixin
- **Location:** [rqalpha/data/trading_dates_mixin.py:34-120]()
- **Key Methods:**
  - `get_trading_calendar(trading_calendar_type)` - Get DatetimeIndex of trading dates
  - `get_previous_trading_date(date, n, type)` - Navigate trading calendar backwards
  - `get_next_trading_date(date, n, type)` - Navigate trading calendar forwards
  - `is_trading_date(date, type)` - Check if date is trading day

Sources: [rqalpha/data/bundle.py:1-635](), [rqalpha/data/data_proxy.py:1-349](), [rqalpha/data/base_data_source/data_source.py:1-600](), [rqalpha/data/base_data_source/storages.py:1-313](), [rqalpha/data/trading_dates_mixin.py:1-120]()

---

