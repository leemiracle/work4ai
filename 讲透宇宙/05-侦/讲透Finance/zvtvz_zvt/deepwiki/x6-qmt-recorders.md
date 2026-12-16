<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · extra page QMT Recorders · fetched 2026-11-12 -->

# QMT Recorders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/zvt/contract/recorder.py](src/zvt/contract/recorder.py)
- [src/zvt/domain/quotes/index/__init__.py](src/zvt/domain/quotes/index/__init__.py)
- [src/zvt/domain/quotes/index/index_1m_kdata.py](src/zvt/domain/quotes/index/index_1m_kdata.py)
- [src/zvt/recorders/qmt/__init__.py](src/zvt/recorders/qmt/__init__.py)
- [src/zvt/recorders/qmt/index/__init__.py](src/zvt/recorders/qmt/index/__init__.py)
- [src/zvt/recorders/qmt/index/qmt_index_recorder.py](src/zvt/recorders/qmt/index/qmt_index_recorder.py)
- [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py](src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py)
- [src/zvt/tasks/qmt_data_runner.py](src/zvt/tasks/qmt_data_runner.py)

</details>



## Overview

QMT Recorders are a specialized set of data collection components within ZVT (Zhou Variable Trading) that fetch financial data from QMT (Quantitative Master Trader), a third-party broker/data provider widely used in Chinese markets. These recorders download, transform, and persist various market data including stock prices (K-line data) and index values for use in the ZVT analysis and trading systems.

For information about other data provider recorders, see the documentation for [Eastmoney Recorders](#2.3.1), [JoinQuant Recorders](#2.3.2), and [JQKA Recorders](#2.3.3).

## QMT Recorders Architecture

QMT Recorders are implemented as subclasses of `FixedCycleDataRecorder`, which itself is part of ZVT's general data recording framework. This architecture enables consistent data collection patterns across different data providers.

### Class Hierarchy

```mermaid
classDiagram
    class "Recorder" {
        +provider: str
        +data_schema: Mixin
        +run()
    }
    class "EntityEventRecorder" {
        +entity_provider: str
        +entity_schema: TradableEntity
        +init_entities()
    }
    class "TimeSeriesDataRecorder" {
        +evaluate_start_end_size_timestamps()
        +record()
        +get_latest_saved_record()
    }
    class "FixedCycleDataRecorder" {
        +level: IntervalLevel
        +kdata_use_begin_time: bool
        +one_day_trading_minutes: int
    }
    class "BaseQmtKdataRecorder" {
        +provider = "qmt"
        +entity_provider = "qmt"
        +adjust_type: AdjustType
        +record()
    }
    class "QMTStockKdataRecorder" {
        +entity_schema = Stock
        +data_schema = StockKdataCommon
    }
    class "QmtIndexRecorder" {
        +provider = "qmt"
        +entity_provider = "em"
        +data_schema = IndexKdataCommon
        +download_history_data: bool
    }
    
    Recorder <|-- EntityEventRecorder
    EntityEventRecorder <|-- TimeSeriesDataRecorder
    TimeSeriesDataRecorder <|-- FixedCycleDataRecorder
    FixedCycleDataRecorder <|-- BaseQmtKdataRecorder
    FixedCycleDataRecorder <|-- QmtIndexRecorder
    BaseQmtKdataRecorder <|-- QMTStockKdataRecorder
```

Sources: [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py:17-171](), [src/zvt/recorders/qmt/index/qmt_index_recorder.py:16-151](), [src/zvt/contract/recorder.py:40-542](), [src/zvt/contract/recorder.py:544-640]()

## Key QMT Recorder Components

ZVT implements two primary QMT recorders:

1. **QMTStockKdataRecorder**: Records stock K-line data (price, volume, etc.)
2. **QmtIndexRecorder**: Records market index data (e.g., Shanghai Composite Index)

### Data Flow

```mermaid
flowchart TD
    subgraph "Data Source"
        QMT["QMT Broker API"]
    end

    subgraph "QMT Recorders"
        QMTStock["QMTStockKdataRecorder"]
        QMTIndex["QmtIndexRecorder"]
    end

    subgraph "Database Storage"
        StockDB[("Stock K-data DB\n(stock_1d_kdata)")]
        IndexDB[("Index K-data DB\n(index_1m_kdata, index_1d_kdata)")]
    end

    QMT -->|"get_kdata()"| QMTStock
    QMT -->|"get_kdata()"| QMTIndex
    
    QMTStock -->|"df_to_db()"| StockDB
    QMTIndex -->|"df_to_db()"| IndexDB
```

Sources: [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py:144-162](), [src/zvt/recorders/qmt/index/qmt_index_recorder.py:86-107]()

## QMTStockKdataRecorder

The `QMTStockKdataRecorder` is responsible for fetching and storing stock price data from QMT.

### Implementation Details

- Base class: `BaseQmtKdataRecorder` (which extends `FixedCycleDataRecorder`)
- Entity schema: `Stock`
- Data schema: `StockKdataCommon`
- Supports different adjustment types (qfq = forward adjusted price)

### Key Features

1. **Automatic Data Adjustment Detection**: Checks if previously downloaded forward-adjusted (qfq) data needs to be recalculated due to corporate actions like dividends or splits
2. **Incremental Updates**: Only downloads new data since the last recorded timestamp
3. **Data Transformation**: Converts QMT's data format to ZVT's standardized schema

### Usage Example

```python
# Record data for a specific stock with forward price adjustment
QMTStockKdataRecorder(
    entity_id="stock_sz_301611",
    adjust_type=AdjustType.qfq
).run()
```

Sources: [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py:168-170](), [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py:106-138]()

## QmtIndexRecorder

The `QmtIndexRecorder` captures market index data from QMT.

### Implementation Details

- Directly extends `FixedCycleDataRecorder`
- Entity provider: "em" (Eastmoney)
- Entity schema: `Index`
- Data schema: `IndexKdataCommon`
- Supports both historical data download and incremental updates

### Key Features

1. **Multi-timeframe Support**: Can record 1-minute or daily index data
2. **Historical Data Download**: Option to download complete historical data
3. **Configurable Entity Selection**: Can focus on specific indices (e.g., major market indices)

### Usage Example

```python
# Record 1-minute data for important indices
QmtIndexRecorder(
    codes=IMPORTANT_INDEX,
    level=IntervalLevel.LEVEL_1MIN,
    download_history_data=True
).run()
```

Sources: [src/zvt/recorders/qmt/index/qmt_index_recorder.py:174-185](), [src/zvt/domain/quotes/index/index_1m_kdata.py:12-16]()

## Integration with ZVT Data System

QMT Recorders integrate with ZVT's data registry system. The data they collect is registered with specific providers and database schemas:

```mermaid
flowchart TD
    subgraph "QMT Recorders"
        QMTStockKdataRecorder
        QmtIndexRecorder
    end

    subgraph "Schema Registration"
        register_schema
    end

    subgraph "Domain Models"
        IndexKdataCommon
        StockKdataCommon
        Index1mKdata["Index1mKdata\n(table: index_1m_kdata)"]
    end

    QMTStockKdataRecorder -->|"Uses data schema"| StockKdataCommon
    QmtIndexRecorder -->|"Uses data schema"| IndexKdataCommon
    
    IndexKdataCommon -->|"Base for"| Index1mKdata
    register_schema -->|"Registers"| Index1mKdata
    register_schema -->|"providers=['em', 'sina', 'qmt']"| Index1mKdata
```

Sources: [src/zvt/domain/quotes/index/index_1m_kdata.py:12-16](), [src/zvt/recorders/qmt/index/__init__.py:1-15](), [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py:168-170]()

## Data Download Process

The QMT recorders are typically used in a scheduled data download process. The module `qmt_data_runner.py` implements an automated download workflow:

1. Download sector (industry classification) data
2. Get list of all stocks via `get_qmt_stocks()`
3. Download daily K-line data with progress tracking
4. Record stock metadata via `QMTStockRecorder`
5. Record stock K-line data via `QMTStockKdataRecorder`
6. Download financial data (capital structure)
7. Optionally download tick data

This process can be scheduled to run automatically after market close.

### Task Scheduling Example

```python
# Set up scheduled daily data download
sched = BackgroundScheduler()
download_data()  # Run immediately once
sched.add_job(
    func=download_data, 
    trigger="cron", 
    hour=15, 
    minute=30, 
    day_of_week="mon-fri"  # Run at 15:30 on weekdays
)
```

Sources: [src/zvt/tasks/qmt_data_runner.py:17-77](), [src/zvt/tasks/qmt_data_runner.py:83-87]()

## Handling Data Consistency and Updates

QMT recorders implement several mechanisms for maintaining data consistency:

### Forward-Adjusted Price Validation

For `QMTStockKdataRecorder` with `adjust_type=AdjustType.qfq`, the recorder checks if previously recorded data needs adjustment:

1. Fetch a sample point from both the database and QMT
2. Compare the close prices (rounded to 2 decimal places)
3. If they differ, delete all existing data for that stock and re-download

This ensures that corporate actions (like dividends or splits) are correctly reflected in historical prices.

### Incremental Updates

Both recorders track the latest timestamp of recorded data and only request new data from that point forward, optimizing the data download process and reducing redundant operations.

Sources: [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py:110-138](), [src/zvt/contract/recorder.py:612-641]()

## Data Schema and Storage

The QMT recorders persist data to the following database tables:

| Recorder | Entity Type | Table(s) | Provider | 
|----------|-------------|----------|----------|
| QMTStockKdataRecorder | stock | stock_1d_kdata | qmt |
| QmtIndexRecorder | index | index_1m_kdata, index_1d_kdata | qmt |

The data includes standard OHLCV fields (Open, High, Low, Close, Volume) along with additional fields like turnover and change percentage.

Sources: [src/zvt/domain/quotes/index/index_1m_kdata.py:12-16](), [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py:155-162]()

---

