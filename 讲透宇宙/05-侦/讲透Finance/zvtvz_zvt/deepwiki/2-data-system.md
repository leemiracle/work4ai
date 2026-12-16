<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · page 2 Data System · fetched 2026-11-12 -->

# Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/package.yaml](.github/workflows/package.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [docs/imgs/big-picture.jpg](docs/imgs/big-picture.jpg)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/data/data_concepts.rst](docs/source/data/data_concepts.rst)
- [docs/source/data/extending_data.rst](docs/source/data/extending_data.rst)
- [docs/source/data/index.rst](docs/source/data/index.rst)
- [docs/source/data/record_and_query.rst](docs/source/data/record_and_query.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.MD](examples/README.MD)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/zvt/api/__init__.py](src/zvt/api/__init__.py)
- [src/zvt/api/intent.py](src/zvt/api/intent.py)
- [src/zvt/contract/register.py](src/zvt/contract/register.py)
- [src/zvt/contract/zvt_info.py](src/zvt/contract/zvt_info.py)
- [src/zvt/domain/meta/stock_meta.py](src/zvt/domain/meta/stock_meta.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/informer/inform_utils.py](src/zvt/informer/inform_utils.py)
- [src/zvt/recorders/exchange/exchange_stock_meta_recorder.py](src/zvt/recorders/exchange/exchange_stock_meta_recorder.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)
- [tests/api/test_intent.py](tests/api/test_intent.py)

</details>



The Data System is the foundation of ZVT (Zhou Variable Trading), providing a unified framework for financial data acquisition, storage, and access. It abstracts away the complexities of dealing with multiple data sources and formats, offering a consistent interface for working with financial data from diverse sources.

The Data System manages the entire lifecycle of financial data, from fetching from external providers to standardized storage and retrieval. It supports incremental updates, multiple data providers, and a flexible schema registration mechanism.

For information about using this data for analysis, see [Analysis System](#3).

## Architecture Overview

The Data System consists of several interconnected components that work together to provide a seamless data experience.

```mermaid
flowchart TD
    subgraph "External Data Sources"
        EM["East Money API"]
        JQ["JoinQuant API"]
        SN["Sina Financial"]
        EX["Stock Exchanges"]
        QT["QMT Broker"]
        JK["JQKA"]
    end

    subgraph "Data Layer"
        DR["Data Recorders"]
        DB["SQLite Databases"]
        SR["Schema Registry"]
    end

    subgraph "Data Access API"
        QA["query_data()"]
        RA["record_data()"]
    end

    EM & JQ & SN & EX & QT & JK --> DR
    DR --> DB
    SR -- "registers schemas" --> DB
    DB -- "provides data" --> QA
    RA -- "triggers" --> DR
```

Sources: [setup.py:43-63](), [README.md:117-238]()

## Core Concepts

### Entity Model

The Data System revolves around two primary concepts:

```mermaid
classDiagram
    class TradableEntity {
        +entity_type: str
        +exchange: str
        +code: str
        +name: str
        +list_date: date
        +end_date: date
    }
    
    class Mixin {
        +id: str
        +entity_id: str
        +timestamp: datetime
        +created_timestamp: datetime
        +updated_timestamp: datetime
    }
    
    class EntityEvent {
        +entity_id: str
        +timestamp: datetime
    }
    
    TradableEntity <|-- Stock
    TradableEntity <|-- Etf
    TradableEntity <|-- Index
    TradableEntity <|-- Stockus
    TradableEntity <|-- Stockhk
    
    Mixin <|-- EntityEvent
    Mixin <|-- TradableEntity
    
    EntityEvent <|-- Stock1dKdata
    EntityEvent <|-- FinanceFactor
    EntityEvent <|-- BalanceSheet
```

1. **TradableEntity**: Anything that can be traded in markets (stocks, ETFs, indices)
   - Uniquely identified by `entity_type`, `exchange`, and `code`
   - Example: A stock with code "000001" on the Shenzhen exchange is identified as `stock_sz_000001`

2. **EntityEvent**: Any data point or event related to a tradable entity (price data, financial data)
   - Always associated with an entity through `entity_id`
   - Always has a `timestamp` indicating when the event occurred
   - Example: Daily price data for stock "000001" on January 1, 2021 is identified as `stock_sz_000001_2021-01-01`

Sources: [src/zvt/domain/meta/stock_meta.py:12-20](), [README.md:240-253]()

### Standardized IDs

All entities and events in the system use standardized ID formats:

- **Entity ID**: `{entity_type}_{exchange}_{code}`
  
  Examples: 
  - `stock_sz_000001` (Ping An Bank, A-share)
  - `stockus_nasdaq_AAPL` (Apple Inc., US stock)
  - `stockhk_hk_00700` (Tencent Holdings, Hong Kong stock)

- **Event ID**: Typically `{entity_id}_{timestamp}`
  
  Example: `stock_sz_000001_2021-01-01` (Event for Ping An Bank on January 1, 2021)

Sources: [README.md:126-163]()

## Schema Registry System

The Schema Registry is responsible for managing all data schemas and their relationships in the system.

### Registration Mechanism

ZVT provides two key functions for registering entities and schemas:

1. `register_entity`: Registers a tradable entity type

```python
@register_entity(entity_type="stock")
class Stock(StockMetaBase, TradableEntity):
    __tablename__ = "stock"
    # Fields specific to stocks
```

2. `register_schema`: Registers a data schema for specific providers and databases

```python
register_schema(
    providers=["exchange", "joinquant", "eastmoney", "em", "qmt"], 
    db_name="stock_meta", 
    schema_base=StockMetaBase
)
```

Sources: [src/zvt/contract/register.py:19-95]()

### Context Management

The `zvt_context` object maintains the global registry of all schemas and providers:

- `zvt_context.schemas`: All registered schemas
- `zvt_context.providers`: All registered data providers
- `zvt_context.tradable_entity_types`: All registered tradable entity types
- `zvt_context.tradable_schema_map`: Maps entity types to their schemas
- `zvt_context.dbname_map_schemas`: Maps database names to their schemas
- `zvt_context.provider_map_dbnames`: Maps providers to their database names

This context is automatically populated when schemas are registered and allows for easy discovery of available data types.

```python
# Example of accessing registered tradable entity types
from zvt.contract import zvt_context
zvt_context.tradable_schema_map
# {'stock': Stock, 'etf': Etf, 'index': Index, 'stockus': Stockus, ...}
```

Sources: [README.md:215-230](), [src/zvt/contract/register.py:34-38]()

## Data Storage System

ZVT stores all data in SQLite databases, with automatic management of database files, tables, and indexes.

### Database Organization

Databases are organized by provider and data type:

```
{zvt_home}/data/
├── em_stock_meta.db       # Stock metadata from Eastmoney
├── em_stock_1d_kdata.db   # Daily stock data from Eastmoney
├── joinquant_finance.db   # Financial data from JoinQuant
└── ...
```

Each database file follows the naming pattern: `{provider}_{db_name}.db`

Sources: [src/zvt/contract/register.py:92-97]()

### Automatic Schema Migration

The system automatically:
- Creates tables for new schemas
- Adds indexes for commonly queried fields (`timestamp`, `entity_id`, `code`, etc.)
- Adds new columns to existing tables when schemas are updated

```python
# Indexes are created automatically for fields like:
# timestamp, entity_id, code, report_period, created_timestamp, updated_timestamp
```

Sources: [src/zvt/contract/register.py:101-158]()

## Data Providers

The system supports multiple data providers, allowing for redundancy and comprehensive coverage.

| Provider | Description |
|----------|-------------|
| `em`, `eastmoney` | Popular Chinese financial data provider |
| `joinquant` | Chinese quantitative trading platform |
| `exchange` | Direct stock exchange data |
| `sina` | Chinese financial news and data provider |
| `jqka` | Another Chinese financial data provider |
| `qmt` | Broker's trading platform |

Each schema can be associated with multiple providers, and you can query data from any provider:

```python
# Query stock data from Eastmoney
df = Stock.query_data(provider="em")

# Query the same schema from JoinQuant
df = Stock.query_data(provider="joinquant")
```

Sources: [requirements.txt:1-19](), [README.md:395-406]()

## Data Recorders

Recorders are responsible for fetching data from external sources and storing it in the database.

### Recorder Structure

Each recorder is associated with:
- A specific schema (what type of data it records)
- A specific provider (where it gets the data from)
- An implementation of data fetching logic

```python
class ExchangeStockMetaRecorder(Recorder):
    data_schema = Stock
    provider = "exchange"
    
    def run(self):
        # Implementation to fetch stock list from the exchange
        # and store it in the database
```

Sources: [src/zvt/recorders/exchange/exchange_stock_meta_recorder.py:15-95]()

### Incremental Updates

The system supports incremental updates, meaning recorders only fetch and store new data, saving bandwidth and time.

```python
# This will only fetch and store data that hasn't been recorded yet
Stock1dKdata.record_data(code='000338', provider='em')
```

Sources: [README.md:426-427]()

## Data Types

The Data System supports various types of financial data:

### Market Data

Market data (price quotes) follows a standardized naming convention:

```
{entity_schema}{level}{adjust_type}Kdata
```

Where:
- `entity_schema`: The type of entity (Stock, Index, Etf)
- `level`: The time interval (1d for daily, 1wk for weekly)
- `adjust_type`: The price adjustment type (empty for pre-adjustment, Hfq for post-adjustment)

Examples:
- `Stock1dKdata`: Daily stock data with pre-adjustment
- `Stock1dHfqKdata`: Daily stock data with post-adjustment
- `Index1wkKdata`: Weekly index data

Sources: [README.md:240-301]()

### Financial Data

Financial data includes:

- `FinanceFactor`: Financial ratios and indicators (ROE, profit margin, etc.)
- `BalanceSheet`: Balance sheet data (assets, liabilities, equity)
- `IncomeStatement`: Income statement data (revenue, expenses, profit)
- `CashFlowStatement`: Cash flow statement data (operating, investing, financing cash flows)

Sources: [README.md:325-370]()

### Other Data Types

The system also supports:
- `DividendFinancing`: Dividend and financing events
- `StockActorSummary`: Institutional investor holdings
- `Block`: Stock sectors and industry classifications
- Various other event types

Sources: [README.md:371-377]()

## Data Access API

ZVT provides a unified API for recording and querying data.

### Recording Data

To record data, use the `record_data` method on the schema class:

```python
# Record all A-share stocks
Stock.record_data(provider="em")

# Record data for a specific stock
Stock1dHfqKdata.record_data(code='000338', provider='em')

# Record data for multiple stocks
entity_ids = ["stock_sz_000001", "stock_sz_000338", "stock_sh_601318"]
Stock1dHfqKdata.record_data(provider="em", entity_ids=entity_ids)
```

Sources: [README.md:116-123](), [README.md:378-392]()

### Querying Data

To query data, use the `query_data` method on the schema class:

```python
# Query all stocks
df = Stock.query_data(provider="em", index='code')

# Query specific stock data
df = Stock1dHfqKdata.query_data(code='000338', provider='em')

# Query with filters
df = FinanceFactor.query_data(
    filters=[
        FinanceFactor.roe > 0.08,
        FinanceFactor.report_period == 'year',
        FinanceFactor.op_income_growth_yoy > 0.08
    ],
    start_timestamp='2019-01-01',
    order=FinanceFactor.roe.desc(),
    limit=20,
    columns=["code"] + FinanceFactor.important_cols(),
    index='code'
)
```

Sources: [README.md:432-447]()

## Data Flow

The following diagram illustrates the data flow through the system:

```mermaid
sequenceDiagram
    participant User
    participant Schema
    participant Recorder
    participant Provider
    participant Database
    
    User->>Schema: record_data(provider, codes)
    Schema->>Schema: Find recorder for provider
    Schema->>Recorder: Trigger recording
    Recorder->>Provider: Fetch data
    Provider-->>Recorder: Return data
    Recorder->>Database: Store data
    Database-->>Schema: Confirm storage
    Schema-->>User: Done
    
    User->>Schema: query_data(filters, columns)
    Schema->>Database: Query with filters
    Database-->>Schema: Return raw data
    Schema-->>User: Return DataFrame
```

Sources: [src/zvt/tasks/stock_pool_runner.py:43-97](), [README.md:378-392](), [README.md:432-447]()

## Extending the Data System

### Adding a New Data Schema

To add a new data schema:

1. Define a new SQLAlchemy model class that inherits from `Mixin`
2. Register the schema using `register_schema`

Example:

```python
from sqlalchemy import Column, String
from sqlalchemy.orm import declarative_base
from zvt.contract import Mixin
from zvt.contract.register import register_schema

NewsBase = declarative_base()

class StockNews(NewsBase, Mixin):
    __tablename__ = "stock_news"
    news_title = Column(String)

register_schema(
    providers=["em"], 
    db_name="stock_news", 
    schema_base=NewsBase, 
    entity_type="stock"
)
```

Sources: [docs/source/data/extending_data.rst:122-162]()

### Adding a New Data Recorder

To add a new data recorder:

1. Create a new recorder class that implements the `Recorder` interface
2. Implement the data fetching and processing logic

Example:

```python
from zvt.contract.recorder import FixedCycleDataRecorder
from zvt.domain import Stock

class EMStockNewsRecorder(FixedCycleDataRecorder):
    entity_schema = Stock
    data_schema = StockNews
    provider = "em"
    
    def record(self, entity, start, end, size, timestamps):
        # Implementation to fetch and store news data
        pass
```

Sources: [docs/source/data/extending_data.rst:168-202]()

### Adding a New TradableEntity

To add a new tradable entity type:

1. Define a new entity class that inherits from `TradableEntity`
2. Register it using `register_entity`

Example:

```python
@register_entity(entity_type="country")
class Country(CountryMetaBase, TradableEntity):
    __tablename__ = "country"
    region = Column(String(length=128))
    capital_city = Column(String(length=128))
    # ...

register_schema(providers=["wb"], db_name="country_meta", schema_base=CountryMetaBase)
```

Sources: [docs/source/data/extending_data.rst:244-279]()

## Summary

The Data System in ZVT provides a robust foundation for financial data management with the following key features:

- Unified interfaces for recording and querying data
- Support for multiple data providers and data types
- Standardized entity and event identification
- Incremental updates to minimize network usage
- Automatic schema migration and index creation
- Extensible architecture for adding new data types and sources

This modular, well-organized system enables efficient data management for quantitative financial analysis and trading strategies, forming the backbone of the entire ZVT framework.

Sources: [README.md:112-115](), [requirements.txt:1-19](), [src/zvt/contract/register.py:19-95]()

---

