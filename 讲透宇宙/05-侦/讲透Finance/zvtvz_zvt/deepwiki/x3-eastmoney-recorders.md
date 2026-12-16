<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · extra page Eastmoney Recorders · fetched 2026-11-12 -->

# Eastmoney Recorders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-tests/tag/change_main_tag.http](api-tests/tag/change_main_tag.http)
- [src/zvt/contract/__init__.py](src/zvt/contract/__init__.py)
- [src/zvt/fill_project.py](src/zvt/fill_project.py)
- [src/zvt/recorders/__init__.py](src/zvt/recorders/__init__.py)
- [src/zvt/recorders/em/__init__.py](src/zvt/recorders/em/__init__.py)
- [src/zvt/recorders/em/em_api.py](src/zvt/recorders/em/em_api.py)
- [src/zvt/recorders/em/meta/__init__.py](src/zvt/recorders/em/meta/__init__.py)
- [src/zvt/recorders/em/quotes/em_kdata_recorder.py](src/zvt/recorders/em/quotes/em_kdata_recorder.py)
- [src/zvt/recorders/wb/__init__.py](src/zvt/recorders/wb/__init__.py)
- [tests/contract/test_add_provider_plugin.py](tests/contract/test_add_provider_plugin.py)
- [tests/recorders/common/test_china_stock_list_recorder.py](tests/recorders/common/test_china_stock_list_recorder.py)
- [tests/utils/test_utils.py](tests/utils/test_utils.py)

</details>



## Overview

Eastmoney Recorders are a collection of data acquisition components within the ZVT (Zhou Variable Trading) framework that interact with the Eastmoney financial data platform to fetch, process, and store various types of financial data. These recorders are specialized for the Chinese financial markets and provide comprehensive data for stocks, indices, blocks (sectors/industries), futures, currencies, and more.

This page documents the Eastmoney recorder system, including its architecture, available recorders, data flow, and implementation. For information about other data providers' recorders, see [JoinQuant Recorders](#2.3.2), [JQKA Recorders](#2.3.3), and [QMT Recorders](#2.3.4).

Sources: [src/zvt/recorders/em/__init__.py]()

## Eastmoney Recorders Architecture

Eastmoney Recorders follow the standard recorder architecture in ZVT but are specifically designed to interface with Eastmoney's API endpoints. The system consists of an API layer that handles HTTP communication with Eastmoney, and specialized recorder classes that transform and store the data.

```mermaid
flowchart TD
    subgraph "External Data Source"
        Eastmoney[["Eastmoney API"]]
    end

    subgraph "API Layer"
        EM_API["em_api.py"]
        ApiFunctions["get_kdata()\nget_tradable_list()\nget_holders()\netc."]
    end

    subgraph "Recorder Layer"
        MetaRecorders["Meta Recorders"]
        KdataRecorders["KData Recorders"]
        OtherRecorders["Other Recorders"]
    end

    subgraph "Storage Layer"
        Database[("SQLite Database")]
    end

    Eastmoney --> EM_API
    EM_API --> ApiFunctions
    ApiFunctions --> MetaRecorders & KdataRecorders & OtherRecorders
    MetaRecorders & KdataRecorders & OtherRecorders --> Database
```

Sources: [src/zvt/recorders/em/em_api.py](), [src/zvt/recorders/em/quotes/em_kdata_recorder.py]()

## Main Components

### 1. Eastmoney API Module

The Eastmoney API module (`em_api.py`) provides functions for fetching various types of data from Eastmoney. It handles HTTP requests, response parsing, and basic data transformation. Key functions include:

- `get_kdata()`: Fetches price and trading data
- `get_tradable_list()`: Fetches lists of tradable entities
- `get_block_stocks()`: Fetches stocks within a block/sector
- `get_holders()`: Fetches shareholder information
- `get_ii_holder()`: Fetches institutional investor holdings
- `get_news()`: Fetches news data

Sources: [src/zvt/recorders/em/em_api.py:313-383]()

### 2. KData Recorders

KData (price and trading data) recorders are used to fetch and store price and trading data for various entity types. They extend the base `BaseEMStockKdataRecorder` class:

```mermaid
classDiagram
    FixedCycleDataRecorder <|-- BaseEMStockKdataRecorder
    BaseEMStockKdataRecorder <|-- EMStockKdataRecorder
    BaseEMStockKdataRecorder <|-- EMStockusKdataRecorder
    BaseEMStockKdataRecorder <|-- EMStockhkKdataRecorder
    BaseEMStockKdataRecorder <|-- EMIndexKdataRecorder
    BaseEMStockKdataRecorder <|-- EMIndexusKdataRecorder
    BaseEMStockKdataRecorder <|-- EMBlockKdataRecorder
    BaseEMStockKdataRecorder <|-- EMFutureKdataRecorder
    BaseEMStockKdataRecorder <|-- EMCurrencyKdataRecorder
    
    class BaseEMStockKdataRecorder {
        +entity_provider: str
        +provider: str
        +record(entity, start, end, size, timestamps)
        +on_finish_entity(entity)
    }
    
    class EMStockKdataRecorder {
        +entity_schema: Stock
        +data_schema: StockKdataCommon
    }
    
    class EMStockusKdataRecorder {
        +entity_schema: Stockus
        +data_schema: StockusKdataCommon
    }
    
    class EMStockhkKdataRecorder {
        +entity_schema: Stockhk
        +data_schema: StockhkKdataCommon
    }
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:30-188]()

### 3. Metadata Recorders

Metadata recorders fetch and store basic information about entities, such as their name, listing date, and other attributes. They are organized by entity type in the `meta` package:

- `em_stock_meta_recorder.py`: Stock metadata
- `em_index_meta_recorder.py`: Index metadata
- `em_block_meta_recorder.py`: Block/sector metadata
- `em_future_meta_recorder.py`: Future metadata
- And others for different entity types

Sources: [src/zvt/recorders/em/meta/__init__.py]()

## Data Types and Schemas

Eastmoney recorders support a variety of entity types and data schemas:

| Entity Type | Description | KData Schema | Recorder Class |
|-------------|-------------|--------------|----------------|
| Stock       | A-shares (China) | StockKdataCommon | EMStockKdataRecorder |
| Stockus     | US stocks | StockusKdataCommon | EMStockusKdataRecorder |
| Stockhk     | Hong Kong stocks | StockhkKdataCommon | EMStockhkKdataRecorder |
| Index       | Market indices | IndexKdataCommon | EMIndexKdataRecorder |
| Indexus     | US market indices | IndexusKdataCommon | EMIndexusKdataRecorder |
| Block       | Industry/concept blocks | BlockKdataCommon | EMBlockKdataRecorder |
| Future      | Futures contracts | FutureKdataCommon | EMFutureKdataRecorder |
| Currency    | Currency exchange rates | CurrencyKdataCommon | EMCurrencyKdataRecorder |

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:119-188](), [src/zvt/fill_project.py:13-86]()

## Data Flow Process

The process of data acquisition through Eastmoney recorders follows this sequence:

```mermaid
sequenceDiagram
    participant Recorder as "EMKdataRecorder"
    participant EMAPI as "em_api"
    participant Eastmoney as "Eastmoney API"
    participant DB as "SQLite Database"
    
    Recorder->>Recorder: Initialize with entity_ids, timeframe, etc.
    Recorder->>EMAPI: get_kdata(entity_id, adjust_type, level)
    EMAPI->>Eastmoney: HTTP Request
    Eastmoney-->>EMAPI: JSON Response
    EMAPI->>EMAPI: Transform to DataFrame
    EMAPI-->>Recorder: Return DataFrame
    Recorder->>DB: df_to_db(DataFrame, schema)
    Recorder->>Recorder: on_finish_entity() updates entity metadata
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:85-92](), [src/zvt/recorders/em/em_api.py:500-569]()

## Interval Levels and Adjustment Types

Eastmoney recorders support various interval levels and adjustment types for price data:

### Interval Levels

- `LEVEL_1DAY`: Daily data
- `LEVEL_1WEEK`: Weekly data
- `LEVEL_1MON`: Monthly data
- And others defined in the `IntervalLevel` enum

### Adjustment Types

- `bfq`: No adjustment
- `qfq`: Pre-adjusted (forward adjustment)
- `hfq`: Post-adjusted (backward adjustment)

Sources: [src/zvt/contract/__init__.py:5-119](), [src/zvt/contract/__init__.py:121-136]()

## Example Usage

Here's an example of using the `EMStockKdataRecorder` to fetch daily price data for stocks on the Beijing Stock Exchange:

```python
from zvt.domain import Stock
from zvt.recorders.em.quotes.em_kdata_recorder import EMStockKdataRecorder
from zvt.contract import IntervalLevel, AdjustType

# Query stocks on the Beijing Stock Exchange
df = Stock.query_data(filters=[Stock.exchange == "bj"], provider="em")
entity_ids = df["entity_id"].tolist()

# Create and run the recorder
recorder = EMStockKdataRecorder(
    level=IntervalLevel.LEVEL_1DAY,
    entity_ids=entity_ids,
    sleeping_time=0,
    adjust_type=AdjustType.hfq
)
recorder.run()
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:191-197]()

## Implementation Details

### API Interaction

The Eastmoney API module uses specific URL patterns and parameters to fetch data. For KData, it uses the following pattern:

```
https://push2his.eastmoney.com/api/qt/stock/kline/get?secid={sec_id}&klt={level_flag}&fqt={fq_flag}&lmt={limit}&end=20500000&iscca=1&fields1=f1,f2,f3,f4,f5,f6,f7,f8&fields2=f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61,f62,f63,f64&ut=f057cbcbce2a86e2866ab8877db1d059&forcect=1
```

The function transforms the responses into pandas DataFrames with standard column names for storage.

Sources: [src/zvt/recorders/em/em_api.py:500-569]()

### Entity Type and Exchange Mapping

Eastmoney uses specific codes for different entity types and exchanges. The `em_api` module provides utility functions to convert between ZVT's entity IDs and Eastmoney's codes:

- `to_em_sec_id()`: Converts a ZVT entity ID to an Eastmoney security ID
- `get_exchange()`: Maps a stock code to its exchange
- `generate_filters()`: Generates filter strings for Eastmoney API requests

Sources: [src/zvt/recorders/em/em_api.py:264-309]()

## Extended Features

Besides basic price data, Eastmoney recorders can fetch additional information:

### Holder Information

The `EMStockKdataRecorder` fetches and updates controlling shareholder information when processing entities:

```python
# In on_finish_entity method
holder = em_api.get_controlling_shareholder(code=entity.code)
if holder:
    entity.controlling_holder = holder.get("holder")
    if holder.get("parent"):
        entity.controlling_holder_parent = holder.get("parent")
    else:
        entity.controlling_holder_parent = holder.get("holder")
    entity.holder_modified_date = current_date()
    self.entity_session.add(entity)
    self.entity_session.commit()
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:124-141]()

### Hot Topics and News

Eastmoney recorders can fetch hot topics and news related to stocks:

- `get_hot_topic()`: Fetches current hot topics in the market
- `get_news()`: Fetches news related to a specific entity

Sources: [src/zvt/recorders/em/em_api.py:877-983]()

## Conclusion

Eastmoney Recorders form a comprehensive system for fetching financial data from the Eastmoney platform for the Chinese markets and beyond. They support various entity types, data frequencies, and adjustment methods, making them a versatile tool within the ZVT framework for data acquisition. The modular design allows for easy extension to support additional data types or entity types as needed.

---

