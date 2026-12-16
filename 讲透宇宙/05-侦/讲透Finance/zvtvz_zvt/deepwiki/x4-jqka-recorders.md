<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · extra page JQKA Recorders · fetched 2026-11-12 -->

# JQKA Recorders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/zvt/api/utils.py](src/zvt/api/utils.py)
- [src/zvt/recorders/em/meta/em_stock_meta_recorder.py](src/zvt/recorders/em/meta/em_stock_meta_recorder.py)
- [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py](src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py)
- [src/zvt/recorders/jqka/jqka_api.py](src/zvt/recorders/jqka/jqka_api.py)

</details>



## Purpose and Scope

This document describes the JQKA Recorders subsystem in ZVT, which is responsible for fetching and storing market emotion data from the JQKA (同花顺) financial data provider. JQKA Recorders focus primarily on limit-up and limit-down stock information, which serves as indicators of market sentiment and trading opportunities.

For information about other data providers in ZVT, see:
- [Eastmoney Recorders](#2.3.1)
- [JoinQuant Recorders](#2.3.2)
- [QMT Recorders](#2.3.4)

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:24-204]()

## System Overview

JQKA Recorders are specialized components within ZVT's data recording infrastructure that fetch data from the JQKA (同花顺) financial data platform. These recorders focus on market emotion data, primarily capturing information about limit-up (涨停) and limit-down (跌停) stocks, which are valuable indicators of market sentiment in Chinese stock markets.

### Architecture of JQKA Recorders

```mermaid
flowchart TD
    subgraph "JQKA Data Sources"
        jqkaAPI["JQKA Web API"]
    end

    subgraph "JQKA API Client"
        getLimit["get_limit_up()"]
        getLimitDown["get_limit_down()"]
        getLimitStats["get_limit_stats()"]
        getContinuous["get_continuous_limit_up()"]
        getJQKAData["get_jqka_data()"]
    end

    subgraph "Recorder Classes"
        JqkaLimitUpRecorder["JqkaLimitUpRecorder"]
        JqkaLimitDownRecorder["JqkaLimitDownRecorder"]
        JqkaEmotionRecorder["JqkaEmotionRecorder"]
    end

    subgraph "Data Schemas"
        LimitUpInfo["LimitUpInfo"]
        LimitDownInfo["LimitDownInfo"]
        Emotion["Emotion"]
    end

    subgraph "ZVT Database"
        emotionDB[("Emotion DB")]
    end

    %% Connections
    jqkaAPI --> getLimit & getLimitDown & getLimitStats & getContinuous
    getLimit & getLimitDown & getLimitStats & getContinuous --> getJQKAData
    
    getLimit --> JqkaLimitUpRecorder
    getLimitDown --> JqkaLimitDownRecorder
    getLimitStats --> JqkaEmotionRecorder
    getContinuous --> JqkaEmotionRecorder
    
    JqkaLimitUpRecorder --> LimitUpInfo
    JqkaLimitDownRecorder --> LimitDownInfo
    JqkaEmotionRecorder --> Emotion
    
    LimitUpInfo & LimitDownInfo & Emotion --> emotionDB
```

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:24-204](), [src/zvt/recorders/jqka/jqka_api.py:27-92]()

## JQKA API Client

The JQKA API client provides functions for fetching different types of market emotion data from the JQKA platform.

### Core API Functions

| Function | Purpose | Usage |
|----------|---------|-------|
| `get_limit_up(date)` | Fetches stocks that hit the upper price limit on a given date | Used by `JqkaLimitUpRecorder` |
| `get_limit_down(date)` | Fetches stocks that hit the lower price limit on a given date | Used by `JqkaLimitDownRecorder` |
| `get_limit_stats(date)` | Fetches statistics about limit up/down stocks on a given date | Used by `JqkaEmotionRecorder` |
| `get_continuous_limit_up(date)` | Fetches data on stocks with continuous limit-up days | Used by `JqkaEmotionRecorder` |
| `get_jqka_data(url, pn, ps, fetch_all, headers)` | Generic function to fetch paginated data from any JQKA API endpoint | Used by all specific API functions |

### API Request Flow

```mermaid
sequenceDiagram
    participant Recorder as "JQKA Recorder"
    participant API as "JQKA API Client"
    participant Server as "JQKA Server"
    
    Recorder->>API: Call specific fetch function (e.g., get_limit_up(date))
    API->>API: Format date and construct URL
    API->>API: Call get_jqka_data()
    
    API->>Server: HTTP GET request with custom headers
    Note over API,Server: Custom headers include referrer and user agent
    
    Server->>API: JSON response with paginated data
    
    loop For each page if fetch_all=True
        API->>Server: Request next page
        Server->>API: Next page JSON data
        API->>API: Combine with existing data
    end
    
    API->>Recorder: Return processed data array
    Recorder->>Recorder: Transform to DataFrame and store in database
```

Sources: [src/zvt/recorders/jqka/jqka_api.py:27-92]()

## Recorder Classes

### Common Traits

All JQKA Recorders share these common characteristics:

1. They inherit from `TimestampsDataRecorder`
2. They use a fake entity (stock_sz_000001) to trigger data recording
3. They define a provider ("jqka") and target data schema
4. They implement intelligent timestamp initialization to avoid redundant data fetching
5. They transform API data into DataFrame records and store them in the database

### JqkaLimitUpRecorder

Records information about stocks that hit their upper price limit on a given trading day. This includes:

- Basic stock info (code, name)
- Limit-up statistics (first limit-up time, last limit-up time, open count)
- Trading statistics (order amount, turnover rate, currency value)
- Analysis data (success rate, reason, high days count)

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:24-85]()

### JqkaLimitDownRecorder

Records information about stocks that hit their lower price limit. Data captured includes:

- Basic stock info (code, name)
- Whether it's a new stock or has multiple limit-downs
- Trading statistics (currency value, change percentage, turnover rate)

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:87-138]()

### JqkaEmotionRecorder

Records overall market emotion data based on limit-up/down statistics:

- Limit-up count and open count
- Limit-up success rate
- Limit-down count and open count
- Limit-down success rate
- Maximum "height" of continuous limit-ups
- Continuous limit-up power (a derived metric)

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:151-204]()

## Data Processing Flow

The recorders follow a consistent pattern for data processing and storage, as illustrated below:

```mermaid
flowchart TD
    subgraph "Initialization"
        init["init_entities()"]
        initTimestamps["init_timestamps()"]
    end
    
    subgraph "Data Fetching and Processing"
        record["record(entity, start, end, size, timestamps)"]
        getAPI["jqka_api function calls"]
        transform["Transform to DataFrame"]
    end
    
    subgraph "Data Storage"
        dfToDB["df_to_db()"]
        database[("SQLite Database")]
    end
    
    init --> initTimestamps
    initTimestamps --> record
    record --> getAPI
    getAPI --> transform
    transform --> dfToDB
    dfToDB --> database
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class init,initTimestamps,record,getAPI,transform,dfToDB process;
```

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:24-204]()

## Data Models

The JQKA Recorders use three primary data schemas to store the fetched information:

1. **LimitUpInfo**: Stores information about stocks hitting their upper price limit
2. **LimitDownInfo**: Stores information about stocks hitting their lower price limit
3. **Emotion**: Stores aggregate market emotion data

### Entity ID Generation

Stock entity IDs are generated using the `china_stock_code_to_id` function which converts a stock code to the format `stock_<exchange>_<code>`:

```
Entity ID = "stock_" + get_china_exchange(code) + "_" + code
```

For example, stock code "600000" becomes `stock_sh_600000`.

Sources: [src/zvt/api/utils.py:57-58]()

## Usage Examples

To manually run JQKA recorders, you can use the following examples:

### Recording Limit Down Information for a Specific Date Range

```python
from zvt.domain.emotion.emotion import LimitDownInfo

# Record data from Feb 2 to Feb 16, 2024 (force update even if already exists)
LimitDownInfo.record_data(start_timestamp="2024-02-02", end_timestamp="2024-02-16", force_update=True)
```

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:207-209]()

## Integration with ZVT System

JQKA Recorders integrate with the broader ZVT data system as follows:

```mermaid
flowchart LR
    subgraph "External Data Sources"
        JQKA["JQKA Platform"]
    end
    
    subgraph "Data Recorders"
        JqkaAPI["JQKA API Client"]
        JqkaRecorders["JQKA Recorders"]
    end
    
    subgraph "Data Storage"
        EmotionData["Emotion & Limit Data"]
    end
    
    subgraph "Analysis Layer"
        TechnicalFactors["Technical Factors"]
        EmotionAnalysis["Market Emotion Analysis"]
    end
    
    subgraph "Application Layer"
        Reporting["Reporting System"]
        TradingStrategy["Trading Strategies"]
    end
    
    JQKA --> JqkaAPI
    JqkaAPI --> JqkaRecorders
    JqkaRecorders --> EmotionData
    EmotionData --> TechnicalFactors & EmotionAnalysis
    EmotionAnalysis --> Reporting & TradingStrategy
    TechnicalFactors --> Reporting & TradingStrategy
```

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:24-204](), [src/zvt/recorders/jqka/jqka_api.py:27-92]()

## Best Practices

1. **Error Handling**: The JQKA API client implements error handling by raising RuntimeError when requests fail, which should be caught at a higher level.

2. **Timestamp Management**: All recorders implement intelligent timestamp initialization to avoid redundant fetching of data. They only fetch data for days not already in the database (unless `force_update=True`).

3. **Data Deduplication**: All database write operations use `drop_duplicates=True` to prevent duplicate records based on their ID.

4. **Date Formatting**: When working with JQKA APIs, dates are consistently formatted using the `to_time_str` function to ensure compatibility.

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:24-204](), [src/zvt/recorders/jqka/jqka_api.py:27-92]()

---

