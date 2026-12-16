<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wondertrader · page 4 Data Management · fetched 2026-11-12 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/IDataManager.h](src/Includes/IDataManager.h)
- [src/Includes/IDataReader.h](src/Includes/IDataReader.h)
- [src/Includes/IRdmDtReader.h](src/Includes/IRdmDtReader.h)
- [src/Includes/RiskMonDefs.h](src/Includes/RiskMonDefs.h)
- [src/Includes/WTSDataDef.hpp](src/Includes/WTSDataDef.hpp)
- [src/Includes/WTSRiskDef.hpp](src/Includes/WTSRiskDef.hpp)
- [src/Includes/WTSStruct.h](src/Includes/WTSStruct.h)
- [src/WtDataStorage/DataDefine.h](src/WtDataStorage/DataDefine.h)
- [src/WtDataStorage/WtDataReader.cpp](src/WtDataStorage/WtDataReader.cpp)
- [src/WtDataStorage/WtDataReader.h](src/WtDataStorage/WtDataReader.h)
- [src/WtDataStorage/WtDataWriter.cpp](src/WtDataStorage/WtDataWriter.cpp)
- [src/WtDataStorage/WtDataWriter.h](src/WtDataStorage/WtDataWriter.h)
- [src/WtDataStorage/WtRdmDtReader.cpp](src/WtDataStorage/WtRdmDtReader.cpp)
- [src/WtDataStorage/WtRdmDtReader.h](src/WtDataStorage/WtRdmDtReader.h)
- [src/WtDtServo/CMakeLists.txt](src/WtDtServo/CMakeLists.txt)
- [src/WtDtServo/ParserAdapter.cpp](src/WtDtServo/ParserAdapter.cpp)
- [src/WtDtServo/PorterDefs.h](src/WtDtServo/PorterDefs.h)
- [src/WtDtServo/WtDataManager.cpp](src/WtDtServo/WtDataManager.cpp)
- [src/WtDtServo/WtDataManager.h](src/WtDtServo/WtDataManager.h)
- [src/WtDtServo/WtDtRunner.cpp](src/WtDtServo/WtDtRunner.cpp)
- [src/WtDtServo/WtDtRunner.h](src/WtDtServo/WtDtRunner.h)
- [src/WtDtServo/WtDtServo.cpp](src/WtDtServo/WtDtServo.cpp)
- [src/WtDtServo/WtDtServo.h](src/WtDtServo/WtDtServo.h)
- [src/WtDtServo/WtDtServo.vcxproj](src/WtDtServo/WtDtServo.vcxproj)
- [src/WtDtServo/WtDtServo.vcxproj.filters](src/WtDtServo/WtDtServo.vcxproj.filters)

</details>



The WonderTrader Data Management system is responsible for storing, retrieving, and managing both real-time and historical market data used throughout the trading framework. It provides mechanisms for data storage, retrieval, resampling, and subscription to various types of market data including ticks, bars (klines), order queues, order details, and transactions.

## Overview

The data management subsystem serves as the foundation for both backtesting and live trading in WonderTrader. It provides efficient, scalable storage and retrieval mechanisms for various types of financial market data with the following key features:

- Unified APIs for accessing both real-time and historical data
- Support for multiple data types (ticks, bars, order details, etc.)
- Optimized storage formats with compression capabilities
- Memory-mapped files for high-performance data access
- Support for complex data query patterns (by date, by range, by count)
- Extensible architecture for adding new data sources
- Support for hot contract rolling and adjusted data for continuous backtesting

```mermaid
graph TD
    subgraph "Data Storage Components"
        WDS["WtDataStorage<br>Storage Engine"]
        WDR["WtDataReader<br>Data Access"]
        WRDR["WtRdmDtReader<br>Random Access Reader"]
        WDW["WtDataWriter<br>Data Writing"]
    end

    subgraph "Data Service Layer"
        WDM["WtDataManager<br>Data Management"]
        WDR["WtDtRunner<br>Service Runner"]
        WDS["WtDtServo<br>Service API"]
    end

    subgraph "Data Sources"
        Parser["Parser Adapters"]
        ExtLoader["External Data Loaders"]
    end

    subgraph "Consumers"
        BT["Backtesting Engine"]
        RT["Real-time Strategies"]
        Tools["Analysis Tools"]
    end

    Parser --> WDW
    ExtLoader --> WDR
    ExtLoader --> WRDR
    
    WDW --> WDS
    WDS --> WDR
    WDS --> WRDR
    
    WDR --> WDM
    WRDR --> WDM
    
    WDM --> WDS
    
    WDM --> BT
    WDM --> RT
    WDM --> Tools
```

Sources: [src/WtDataStorage/WtDataReader.cpp:1-421](), [src/WtDataStorage/WtDataWriter.cpp:1-150](), [src/WtDtServo/WtDtRunner.cpp:1-100](), [src/WtDtServo/WtDataManager.cpp:1-100]()

## Data Models

WonderTrader supports multiple types of market data, each serving different purposes within the trading system:

| Data Type | Description | Main Structure | Primary Use Cases |
|-----------|-------------|----------------|-------------------|
| Ticks | Real-time price updates | `WTSTickStruct` | Real-time trading, bar generation |
| Bars (Klines) | Time-aggregated price data | `WTSBarStruct` | Strategy signals, technical analysis |
| Order Queues | Order book data | `WTSOrdQueStruct` | Analyzing market depth |
| Order Details | Detailed order information | `WTSOrdDtlStruct` | Analyzing order flow |
| Transactions | Trade executions | `WTSTransStruct` | Analyzing trade flow |

All these data types support both real-time and historical storage and retrieval. Bars can be generated at various time intervals (1-minute, 5-minute, daily) and can also be resampled to custom timeframes.

Sources: [src/Includes/WTSDataDef.hpp:197-433](). [src/Includes/WTSStruct.h:24-83]()

## Storage Architecture

### Storage Directory Structure

WonderTrader organizes market data in a hierarchical directory structure based on data type, exchange, and time:

```mermaid
graph TD
    subgraph "Storage Root"
        Root["Base Directory"]
        
        subgraph "Real-time Data"
            RT["rt/"]
            RT_Ticks["ticks/&lt;exchange&gt;/&lt;code&gt;.dmb"]
            RT_Min1["min1/&lt;exchange&gt;/&lt;code&gt;.dmb"]
            RT_Min5["min5/&lt;exchange&gt;/&lt;code&gt;.dmb"]
            RT_Queue["queue/&lt;exchange&gt;/&lt;code&gt;.dmb"]
            RT_Orders["orders/&lt;exchange&gt;/&lt;code&gt;.dmb"]
            RT_Trans["trans/&lt;exchange&gt;/&lt;code&gt;.dmb"]
        end
        
        subgraph "Historical Data"
            HIS["his/"]
            HIS_Ticks["ticks/&lt;exchange&gt;/&lt;date&gt;/&lt;code&gt;.dsb"]
            HIS_Min1["min1/&lt;exchange&gt;/&lt;code&gt;.dsb"]
            HIS_Min5["min5/&lt;exchange&gt;/&lt;code&gt;.dsb"]
            HIS_Day["day/&lt;exchange&gt;/&lt;code&gt;.dsb"]
            HIS_Queue["queue/&lt;exchange&gt;/&lt;date&gt;/&lt;code&gt;.dsb"]
            HIS_Orders["orders/&lt;exchange&gt;/&lt;date&gt;/&lt;code&gt;.dsb"]
            HIS_Trans["trans/&lt;exchange&gt;/&lt;date&gt;/&lt;code&gt;.dsb"]
        end

        RT_Cache["cache.dmb (Tick Cache)"]
        Marker["marker.ini (Session Markers)"]
    end

    Root --> RT
    Root --> HIS
    Root --> RT_Cache
    Root --> Marker

    RT --> RT_Ticks
    RT --> RT_Min1
    RT --> RT_Min5
    RT --> RT_Queue
    RT --> RT_Orders
    RT --> RT_Trans

    HIS --> HIS_Ticks
    HIS --> HIS_Min1
    HIS --> HIS_Min5
    HIS --> HIS_Day
    HIS --> HIS_Queue
    HIS --> HIS_Orders
    HIS --> HIS_Trans
```

Sources: [src/WtDataStorage/WtDataWriter.cpp:160-170](). [src/WtDataStorage/WtDataReader.cpp:160-170]()

### File Formats

WonderTrader employs specialized file formats for efficient data storage:

- `.dmb` (Data Memory Block): Used for real-time data, memory-mapped for fast access
- `.dsb` (Data Storage Block): Used for historical data, supports compression
- `cache.dmb`: Special file for caching real-time tick data

Each file format contains a header with metadata followed by the actual data structures:

```mermaid
classDiagram
    class BlockHeader {
        +char _blk_flag[8]
        +uint32_t _version
        +uint32_t _type
        +uint32_t _size
        +uint32_t _capacity
    }
    
    class RTDayBlockHeader {
        +char _blk_flag[8]
        +uint32_t _version
        +uint32_t _type
        +uint32_t _size
        +uint32_t _capacity
        +uint32_t _date
    }
    
    class RTTickBlock {
        +RTDayBlockHeader(Header)
        +WTSTickStruct[] _ticks
    }
    
    class RTKlineBlock {
        +BlockHeader(Header)
        +WTSBarStruct[] _bars
    }
    
    class HisTickBlockV2 {
        +char _blk_flag[8]
        +uint32_t _version
        +uint32_t _type
        +uint32_t _size
        +byte[] _data(compressed)
    }
    
    BlockHeader <|-- RTDayBlockHeader
    RTDayBlockHeader <|-- RTTickBlock
    BlockHeader <|-- RTKlineBlock
    BlockHeader <|-- HisTickBlockV2
```

Sources: [src/WtDataStorage/DataDefine.h:1-50]()

## Data Reading

The data management subsystem provides multiple interfaces for reading data:

### Data Readers

- **WtDataReader**: Primary reader for sequential access to both real-time and historical data
- **WtRdmDtReader**: Specialized reader for random access to data
- **WtDataManager**: High-level manager that coordinates between readers and provides caching

### Reading Patterns

The system supports several reading patterns to accommodate different usage scenarios:

```mermaid
graph TD
    subgraph "Data Access Patterns"
        byDate["By Date<br>(Single Day)"]
        byRange["By Time Range<br>(Start/End Time)"]
        byCount["By Count<br>(N Most Recent Items)"]
    end
    
    subgraph "Data Slices"
        WTSTickSlice["WTSTickSlice<br>(Tick Data)"]
        WTSKlineSlice["WTSKlineSlice<br>(Bar Data)"]
        WTSOrdQueSlice["WTSOrdQueSlice<br>(Order Queue)"]
        WTSOrdDtlSlice["WTSOrdDtlSlice<br>(Order Details)"]
        WTSTransSlice["WTSTransSlice<br>(Transactions)"]
    end
    
    byDate --> WTSTickSlice
    byDate --> WTSKlineSlice
    byRange --> WTSTickSlice
    byRange --> WTSKlineSlice
    byRange --> WTSOrdQueSlice
    byRange --> WTSOrdDtlSlice
    byRange --> WTSTransSlice
    byCount --> WTSTickSlice
    byCount --> WTSKlineSlice
```

Sources: [src/WtDataStorage/WtDataReader.cpp:289-417](). [src/WtDtServo/WtDataManager.cpp:111-190]()

### Data Slices

When data is read, it's returned as a "slice" object that provides convenient access methods:

- `WTSTickSlice`: Collection of tick data
- `WTSKlineSlice`: Collection of bar data
- `WTSOrdQueSlice`: Collection of order queue data
- `WTSOrdDtlSlice`: Collection of order detail data
- `WTSTransSlice`: Collection of transaction data

These slice objects provide methods for accessing data by index and extracting specific fields.

Sources: [src/Includes/WTSDataDef.hpp:196-433]()

## Data Writing

The data writing subsystem is responsible for efficiently storing market data and organizing it properly.

### WtDataWriter

The `WtDataWriter` class is the primary component for writing data to storage. It handles:

1. Writing real-time ticks, bars, order queues, order details, and transactions
2. Automatically creating required directory structure
3. Managing file sizes and resizing when needed
4. Transferring real-time data to historical storage

```mermaid
sequenceDiagram
    participant Parser as "Parser Adapter"
    participant Writer as "WtDataWriter"
    participant RTStorage as "Real-time Storage"
    participant Cache as "Tick Cache"
    participant HisStorage as "Historical Storage"
    
    Parser->>Writer: writeTick(tickData)
    Writer->>Writer: procTick(tickData)
    Writer->>Cache: updateCache(tickData)
    Writer->>RTStorage: pipeToTicks(tickData)
    Writer->>RTStorage: pipeToKlines(tickData)
    
    Note over Writer,HisStorage: At session end
    Writer->>Writer: transHisData(sessionId)
    Writer->>HisStorage: dump_bars_to_file(contractInfo)
```

Sources: [src/WtDataStorage/WtDataWriter.cpp:362-670](). [src/WtDataStorage/WtDataWriter.h:52-65]()

### Async Processing

The data writer supports asynchronous processing to minimize the impact on real-time data feed processing:

1. When async is enabled, data is queued for processing
2. A background thread processes the queued data
3. This prevents blocking the main thread during write operations

Sources: [src/WtDataStorage/WtDataWriter.cpp:574-618]()

## Data Service

The Data Service provides a convenient interface for accessing data from other components, particularly for backtesting and strategy development.

### WtDtServo

The Data Service exposes several APIs:

1. **Initialization and Configuration**
   - `initialize`: Initialize the data service with configuration

2. **Data Reading**
   - `get_bars_by_range`: Get bars within a time range
   - `get_ticks_by_range`: Get ticks within a time range
   - `get_bars_by_count`: Get a specific number of recent bars
   - `get_ticks_by_count`: Get a specific number of recent ticks
   - `get_bars_by_date`: Get bars for a specific date
   - `get_ticks_by_date`: Get ticks for a specific date

3. **Data Subscription**
   - `subscribe_tick`: Subscribe to real-time tick data
   - `subscribe_bar`: Subscribe to real-time bar data

4. **Utility**
   - `clear_cache`: Clear the data cache

Sources: [src/WtDtServo/WtDtServo.cpp:54-240](). [src/WtDtServo/WtDtServo.h:19-41]()

### WtDtRunner

The `WtDtRunner` class is responsible for:
1. Initializing the data service
2. Loading base data (contracts, sessions, hot rules)
3. Managing parser adapters for real-time data
4. Processing incoming ticks and generating bars
5. Handling data subscriptions

```mermaid
graph TD
    subgraph "WtDtRunner"
        Init["initialize()"]
        ProcTick["proc_tick()"]
        TriggerTick["trigger_tick()"]
        SubTick["sub_tick()"]
        SubBar["sub_bar()"]
        GetBars["get_bars_by_range()"]
        GetTicks["get_ticks_by_range()"]
    end
    
    subgraph "Components"
        BaseDataMgr["BaseDataMgr<br>(Contracts, Sessions)"]
        HotMgr["HotMgr<br>(Hot Contract Rules)"]
        DataMgr["DataManager<br>(Data Operations)"]
        Parsers["ParserAdapterMgr<br>(Data Parsers)"]
    end
    
    Init --> BaseDataMgr
    Init --> HotMgr
    Init --> DataMgr
    Init --> Parsers
    
    ProcTick --> TriggerTick
    TriggerTick --> DataMgr
    SubTick --> DataMgr
    SubBar --> DataMgr
    GetBars --> DataMgr
    GetTicks --> DataMgr
```

Sources: [src/WtDtServo/WtDtRunner.cpp:25-100](). [src/WtDtServo/WtDtRunner.h:26-87]()

## Configuration

The Data Management system is configured through a JSON configuration file provided when initializing the service. Below is an example configuration structure:

```json
{
  "path": "<base_dir>",       // Base directory for data storage
  "his_path": "<his_dir>",    // Directory for historical data (optional)
  "cache": "cache.dmb",       // Tick cache file name
  "async": true,              // Enable async processing
  "groupsize": 1000,          // Log group size
  "disabletick": false,       // Disable tick storage
  "disablemin1": false,       // Disable 1-minute bar storage
  "disablemin5": false,       // Disable 5-minute bar storage
  "disableday": false,        // Disable daily bar storage
  "disabletrans": false,      // Disable transaction storage
  "disableordque": false,     // Disable order queue storage
  "disableorddtl": false,     // Disable order detail storage
  "minbar_price_mode": 0,     // Price mode for minute bars
  "adjfactor": "adjfactor.json" // Stock adjustment factor file
}
```

Sources: [src/WtDataStorage/WtDataWriter.cpp:113-169](). [src/WtDataStorage/WtDataReader.cpp:151-186]()

## Advanced Features

### Stock Adjustment Factors

For stocks, the system supports price adjustments for dividends and splits. This is configured through an adjustment factor file that specifies adjustment factors for different dates.

```mermaid
graph TD
    subgraph "Stock Adjustment"
        AdjFactorFile["Adjustment Factor File<br>(adjfactor.json)"]
        AdjFactorMap["Adjustment Factor Map<br>(_adj_factors)"]
        DataReader["WtDataReader"]
        
        subgraph "Adjustment Types"
            QFQ["Forward Adjustment<br>(SUFFIX_QFQ)"]
            HFQ["Backward Adjustment<br>(SUFFIX_HFQ)"]
        end
    end
    
    AdjFactorFile --> DataReader
    DataReader --> AdjFactorMap
    AdjFactorMap --> QFQ
    AdjFactorMap --> HFQ
```

Sources: [src/WtDataStorage/WtDataReader.cpp:189-289]()

### Hot Contract Management

For futures, the system supports hot contract rolling to provide continuous contract data:

1. Hot contract rules are defined in a configuration file
2. The system matches the appropriate underlying contract for a given date
3. When reading historical data, it stitches together data from different contracts

Sources: [src/WtDataStorage/WtDataReader.cpp:850-1170]()

### Bar Generation and Resampling

The system can generate bars from tick data and resample existing bars to different time frames:

1. **Real-time Bar Generation**: As ticks arrive, they update real-time bars
2. **Historical Bar Generation**: Bars can be generated from historical tick data
3. **Bar Resampling**: Base period bars (e.g., 1-minute) can be resampled to custom periods (e.g., 3-minute)

Sources: [src/WtDtServo/WtDataManager.cpp:158-280]()

## Integration with Other Components

The Data Management system integrates with several other components of WonderTrader:

1. **Parser Adapters**: Provide real-time market data from various sources
2. **External Data Loaders**: Load data from external sources
3. **Base Data Manager**: Provides contract and session information
4. **Hot Manager**: Manages hot contract rolling rules
5. **Strategy Engines**: Consume data for trading decisions
6. **Backtesting Engine**: Uses historical data for strategy testing

This integration enables a seamless flow of data throughout the trading system, supporting both real-time trading and backtesting with the same data access interfaces.

Sources: [src/WtDtServo/WtDtRunner.cpp:71-101](). [src/WtDtServo/WtDataManager.cpp:90-101]()

---

