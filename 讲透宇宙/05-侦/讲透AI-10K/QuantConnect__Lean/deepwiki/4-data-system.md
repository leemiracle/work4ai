<!-- source: DeepWiki mcp.deepwiki.com · repo QuantConnect/Lean · page 4 Data System · fetched 2026-11-19 -->

# Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm/QCAlgorithm.Universe.cs](Algorithm/QCAlgorithm.Universe.cs)
- [Common/Data/UniverseSelection/FuncUniverse.cs](Common/Data/UniverseSelection/FuncUniverse.cs)
- [Common/Data/UniverseSelection/FuturesChainUniverse.cs](Common/Data/UniverseSelection/FuturesChainUniverse.cs)
- [Common/Data/UniverseSelection/OptionChainUniverse.cs](Common/Data/UniverseSelection/OptionChainUniverse.cs)
- [Common/Data/UniverseSelection/Universe.cs](Common/Data/UniverseSelection/Universe.cs)
- [Common/Data/UniverseSelection/UserDefinedUniverse.cs](Common/Data/UniverseSelection/UserDefinedUniverse.cs)
- [Engine/DataFeeds/FileSystemDataFeed.cs](Engine/DataFeeds/FileSystemDataFeed.cs)
- [Engine/DataFeeds/IDataFeed.cs](Engine/DataFeeds/IDataFeed.cs)
- [Engine/DataFeeds/LiveTradingDataFeed.cs](Engine/DataFeeds/LiveTradingDataFeed.cs)
- [Engine/DataFeeds/SubscriptionDataReader.cs](Engine/DataFeeds/SubscriptionDataReader.cs)
- [Engine/DataFeeds/UniverseSelection.cs](Engine/DataFeeds/UniverseSelection.cs)
- [Engine/HistoricalData/BrokerageHistoryProvider.cs](Engine/HistoricalData/BrokerageHistoryProvider.cs)
- [Engine/HistoricalData/SineHistoryProvider.cs](Engine/HistoricalData/SineHistoryProvider.cs)
- [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs](Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs)
- [Engine/HistoricalData/SynchronizingHistoryProvider.cs](Engine/HistoricalData/SynchronizingHistoryProvider.cs)
- [Tests/Engine/DataFeeds/LiveTradingDataFeedTests.cs](Tests/Engine/DataFeeds/LiveTradingDataFeedTests.cs)

</details>



The Data System in LEAN is responsible for the acquisition, processing, synchronization, and delivery of all market data to algorithm instances. It supports both backtesting and live trading, handling multiple asset classes, data resolutions, and data types. The system is modular, with clear separation between data acquisition, subscription management, universe selection, and data delivery.

## System Overview

The Data System manages:

- Acquisition of data from local files, brokerages, and custom sources.
- Data normalization, mapping, and transformation.
- Subscription management for securities and universes.
- Dynamic universe selection and security membership.
- Historical data requests and live data streaming.
- Time synchronization and delivery of data slices to algorithms.

### High-Level Data System Architecture

```mermaid
flowchart TD
    subgraph DataSources
        Files["Local Files"]
        APIs["Remote APIs"]
        Custom["Custom Data"]
    end

    subgraph DataFeeds ["Data Feeds Layer"]
        FileSystemDataFeed["FileSystemDataFeed"]
        LiveTradingDataFeed["LiveTradingDataFeed"]
    end

    subgraph DataManagement ["Data Management"]
        DataManager["DataManager"]
        SubscriptionManager["SubscriptionManager"]
        UniverseSelection["UniverseSelection"]
        SubscriptionSynchronizer["SubscriptionSynchronizer"]
    end

    subgraph Algorithm ["Algorithm Execution"]
        QCAlgorithm["QCAlgorithm"]
    end

    Files --> FileSystemDataFeed
    APIs --> LiveTradingDataFeed
    Custom --> FileSystemDataFeed
    Custom --> LiveTradingDataFeed

    FileSystemDataFeed --> DataManager
    LiveTradingDataFeed --> DataManager
    SubscriptionManager --> DataManager
    UniverseSelection --> DataManager
    DataManager --> SubscriptionSynchronizer
    SubscriptionSynchronizer --> QCAlgorithm
```

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:40-89](), [Engine/DataFeeds/LiveTradingDataFeed.cs:41-111](), [Engine/DataFeeds/UniverseSelection.cs:33-100]()

## Key Components

### DataManager

The `DataManager` class is the central coordinator for all data operations in LEAN. It manages the lifecycle of data subscriptions, coordinates with the data feed, handles universe selection, and provides the interface between the algorithm and the data system.

Sources: [Engine/DataFeeds/LiveTradingDataFeed.cs:100-103](), [Engine/DataFeeds/UniverseSelection.cs:77-93]()

### Data Feeds

Data feeds are responsible for acquiring and streaming data from various sources. LEAN provides two main implementations:

- `FileSystemDataFeed`: Reads historical data from local files for backtesting [Engine/DataFeeds/FileSystemDataFeed.cs:40-41]().
- `LiveTradingDataFeed`: Streams live data from brokerages and remote APIs for live trading [Engine/DataFeeds/LiveTradingDataFeed.cs:41-42]().

For details, see [Data Feed Architecture](#4.1).

#### Data Feed Class Hierarchy

```mermaid
classDiagram
    class IDataFeed {
        +bool IsActive
        +Initialize()
        +CreateSubscription()
        +RemoveSubscription()
        +Exit()
    }
    class FileSystemDataFeed {
        -IAlgorithm _algorithm
        -ITimeProvider _timeProvider
        -IDataProvider _dataProvider
        -SubscriptionCollection _subscriptions
        +CreateSubscription()
        +RemoveSubscription()
        #CreateEnumerator()
    }
    class LiveTradingDataFeed {
        -LiveNodePacket _job
        -IDataQueueHandler _dataQueueHandler
        -BaseDataExchange _customExchange
        +CreateSubscription()
        +RemoveSubscription()
    }
    IDataFeed <|-- FileSystemDataFeed
    FileSystemDataFeed <|-- LiveTradingDataFeed
```

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:40-115](), [Engine/DataFeeds/LiveTradingDataFeed.cs:41-155]()

### Data Types and Formats

LEAN uses a hierarchical data structure based on the `BaseData` class. Common types include `Tick`, `TradeBar`, and `QuoteBar`. Data is typically stored in CSV format and serialized/deserialized using the `LeanData` utility class.

For details, see [Data Types and Formats](#4.2).

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:40-89]()

### Universe Selection

The `UniverseSelection` class manages the dynamic addition and removal of securities. It applies selection logic (coarse, fine, or custom) to filter symbols and updates the algorithm's security collection.

For details, see [Universe Selection](#4.3).

Sources: [Engine/DataFeeds/UniverseSelection.cs:33-45](), [Engine/DataFeeds/UniverseSelection.cs:101-145]()

### Market Hours and Symbol Properties

The system relies on external databases (`market-hours-database.json` and `symbol-properties-database.csv`) to manage exchange hours, time zones, and asset-specific properties like lot sizes and pip values via `MarketHoursDatabase` and `SymbolPropertiesDatabase`.

For details, see [Market Hours and Symbol Properties](#4.4).

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:88-88]()

### Subscription Management

The `SubscriptionSynchronizer` bundles data from multiple subscriptions into a `TimeSlice`. It uses a pipeline of enumerators to handle fill-forward logic, corporate actions (splits/dividends), and synchronization across different time zones.

For details, see [Subscription Management](#4.5).

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:40-89](), [Engine/DataFeeds/SubscriptionDataReader.cs:39-165]()

## Data Flow Architecture

The Data System uses a pipeline architecture, where data flows from source to algorithm through several processing and synchronization stages.

### Data Flow Pipeline

```mermaid
flowchart LR
    subgraph DataSources
        LocalFiles["Local Files"]
        RemoteAPIs["Remote APIs"]
        CustomSources["Custom Sources"]
    end

    subgraph DataFeedLayer ["Data Feed Layer"]
        FileSystemDataFeed["FileSystemDataFeed"]
        LiveTradingDataFeed["LiveTradingDataFeed"]
    end

    subgraph DataReading ["Data Reading Layer"]
        SubscriptionDataReader["SubscriptionDataReader"]
        IDataQueueHandler["IDataQueueHandler"]
    end

    subgraph DataProcessing ["Data Processing Layer"]
        CorporateEventEnumerator["CorporateEventEnumerator"]
        FillForwardEnumerator["FillForwardEnumerator"]
        TimeSliceFactory["TimeSliceFactory"]
    end

    subgraph DataDelivery ["Data Delivery"]
        TimeSlice["TimeSlice"]
        Slice["Slice"]
    end

    LocalFiles --> FileSystemDataFeed
    RemoteAPIs --> LiveTradingDataFeed
    FileSystemDataFeed --> SubscriptionDataReader
    LiveTradingDataFeed --> IDataQueueHandler
    
    SubscriptionDataReader --> CorporateEventEnumerator
    IDataQueueHandler --> CorporateEventEnumerator
    
    CorporateEventEnumerator --> FillForwardEnumerator
    FillForwardEnumerator --> TimeSliceFactory
    TimeSliceFactory --> TimeSlice
    TimeSlice --> Slice
```

Sources: [Engine/DataFeeds/FileSystemDataFeed.cs:95-107](), [Engine/DataFeeds/LiveTradingDataFeed.cs:102-103](), [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs:148-165]()

### Subscription Creation Flow

When an algorithm requests data for a security, the `DataManager` forwards the request to the active `IDataFeed`, which initializes the necessary readers and enumerators.

```mermaid
sequenceDiagram
    participant Alg as QCAlgorithm
    participant DM as DataManager
    participant DF as IDataFeed
    participant SDR as SubscriptionDataReader

    Alg->>DM: AddEquity("SPY")
    DM->>DF: CreateSubscription(request)
    DF->>SDR: Initialize(config)
    SDR-->>DF: IEnumerator<BaseData>
    DF-->>DM: Subscription
    DM-->>Alg: Security
```

Sources: [Engine/DataFeeds/LiveTradingDataFeed.cs:118-136](), [Engine/DataFeeds/FileSystemDataFeed.cs:115-169](), [Engine/DataFeeds/SubscriptionDataReader.cs:172-185]()

## History Provider System

The `IHistoryProvider` system allows algorithms to fetch historical data for warming up indicators or performing analysis. `SubscriptionDataReaderHistoryProvider` specifically uses the local file system to fulfill these requests.

Sources: [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs:37-80](), [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs:87-98]()

---

