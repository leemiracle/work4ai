<!-- source: DeepWiki mcp.deepwiki.com · repo StockSharp/StockSharp · page 4 Data Storage and Persistence · fetched 2026-11-12 -->

# Data Storage and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/Candles/BiggerTimeFrameCandleCompressor.cs](Algo/Candles/BiggerTimeFrameCandleCompressor.cs)
- [Algo/Candles/CandleHelper.cs](Algo/Candles/CandleHelper.cs)
- [Algo/Candles/Compression/CandleBuilder.cs](Algo/Candles/Compression/CandleBuilder.cs)
- [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs](Algo/Candles/Compression/CandleBuilderMessageAdapter.cs)
- [Algo/Candles/Compression/ICandleBuilder.cs](Algo/Candles/Compression/ICandleBuilder.cs)
- [Algo/Candles/Compression/ICandleBuilderSubscription.cs](Algo/Candles/Compression/ICandleBuilderSubscription.cs)
- [Algo/Candles/Compression/ICandleBuilderValueTransform.cs](Algo/Candles/Compression/ICandleBuilderValueTransform.cs)
- [Algo/Storages/BasketMarketDataStorage.cs](Algo/Storages/BasketMarketDataStorage.cs)
- [Algo/Storages/BufferMessageAdapter.cs](Algo/Storages/BufferMessageAdapter.cs)
- [Algo/Storages/DriveCache.cs](Algo/Storages/DriveCache.cs)
- [Algo/Storages/IMarketDataDrive.cs](Algo/Storages/IMarketDataDrive.cs)
- [Algo/Storages/IMarketDataMetaInfo.cs](Algo/Storages/IMarketDataMetaInfo.cs)
- [Algo/Storages/IMarketDataStorage.cs](Algo/Storages/IMarketDataStorage.cs)
- [Algo/Storages/IStorageRegistry.cs](Algo/Storages/IStorageRegistry.cs)
- [Algo/Storages/InMemoryMarketDataStorage.cs](Algo/Storages/InMemoryMarketDataStorage.cs)
- [Algo/Storages/LocalMarketDataDrive.cs](Algo/Storages/LocalMarketDataDrive.cs)
- [Algo/Storages/MarketDataStorage.cs](Algo/Storages/MarketDataStorage.cs)
- [Algo/Storages/Remote/RemoteStorageClient.cs](Algo/Storages/Remote/RemoteStorageClient.cs)
- [Algo/Storages/RemoteMarketDataDrive.cs](Algo/Storages/RemoteMarketDataDrive.cs)
- [Algo/Storages/StorageBuffer.cs](Algo/Storages/StorageBuffer.cs)
- [Algo/Storages/StorageCoreSettings.cs](Algo/Storages/StorageCoreSettings.cs)
- [Algo/Storages/StorageHelper.cs](Algo/Storages/StorageHelper.cs)
- [Algo/Storages/StorageMessageAdapter.cs](Algo/Storages/StorageMessageAdapter.cs)
- [Algo/Storages/StorageMetaInfoMessageAdapter.cs](Algo/Storages/StorageMetaInfoMessageAdapter.cs)
- [Algo/Storages/StorageRegistry.cs](Algo/Storages/StorageRegistry.cs)
- [Algo/Storages/Storages.cs](Algo/Storages/Storages.cs)
- [Algo/TransactionOrderingMessageAdapter.cs](Algo/TransactionOrderingMessageAdapter.cs)
- [Messages/CandleMessage.cs](Messages/CandleMessage.cs)
- [Messages/ChangePasswordMessage.cs](Messages/ChangePasswordMessage.cs)
- [Messages/ICandleMessage.cs](Messages/ICandleMessage.cs)
- [Messages/ResetMessage.cs](Messages/ResetMessage.cs)

</details>



## Purpose and Scope

This document describes the storage and persistence subsystem in StockSharp, which provides reliable, performant storage and retrieval of market data (ticks, order books, candles, transactions, etc.). The storage system supports multiple formats (binary, CSV), multiple backends (local filesystem, remote servers, in-memory), and multiple modes (incremental, snapshot). It integrates tightly with the message adapter chain to provide both historical data access and real-time data buffering.

For information about how strategies use historical data for backtesting, see [Historical Backtesting](#6.1). For candle building and compression logic, see [Candle Building System](#4.5).

---

## Storage Architecture Overview

The storage subsystem follows a layered architecture with clear separation between logical storage operations and physical storage implementations.

### High-Level Storage Flow

```mermaid
graph TB
    subgraph "Message Sources"
        LiveData["Live Market Data<br/>(ExecutionMessage, QuoteChangeMessage, etc.)"]
        HistRequest["Historical Data Request<br/>(MarketDataMessage)"]
    end
    
    subgraph "Storage Adapters"
        BufferAdapter["BufferMessageAdapter<br/>10-second batching"]
        StorageAdapter["StorageMessageAdapter<br/>Historical queries"]
        MetaInfoAdapter["StorageMetaInfoMessageAdapter<br/>Metadata queries"]
    end
    
    subgraph "Storage Buffer Layer"
        Buffer["StorageBuffer<br/>In-memory accumulation"]
        Timer["Storage Timer<br/>10-second interval"]
    end
    
    subgraph "Storage Registry"
        Registry["StorageRegistry<br/>Factory for all storage types"]
        Settings["StorageCoreSettings<br/>Modes & Configuration"]
    end
    
    subgraph "Market Data Storage"
        TickStorage["TradeStorage<br/>ExecutionMessage"]
        DepthStorage["MarketDepthStorage<br/>QuoteChangeMessage"]
        CandleStorage["CandleStorage<br/>CandleMessage"]
        Level1Storage["Level1Storage<br/>Level1ChangeMessage"]
        TransactionStorage["TransactionStorage<br/>Order/Trade history"]
    end
    
    subgraph "Physical Drives"
        LocalDrive["LocalMarketDataDrive<br/>File system"]
        RemoteDrive["RemoteMarketDataDrive<br/>Remote server"]
        InMemory["InMemoryMarketDataStorage<br/>Generated data"]
    end
    
    subgraph "Cache Layer"
        DriveCache["DriveCache<br/>Multi-drive manager"]
        StorageCache["MarketDataStorageCache<br/>LRU cache (1000 entries)"]
    end
    
    LiveData --> BufferAdapter
    BufferAdapter --> Buffer
    Timer --> Buffer
    Buffer --> Registry
    
    HistRequest --> StorageAdapter
    HistRequest --> MetaInfoAdapter
    StorageAdapter --> Registry
    MetaInfoAdapter --> Registry
    
    Registry --> Settings
    Registry --> TickStorage
    Registry --> DepthStorage
    Registry --> CandleStorage
    Registry --> Level1Storage
    Registry --> TransactionStorage
    
    TickStorage --> DriveCache
    DepthStorage --> DriveCache
    CandleStorage --> DriveCache
    Level1Storage --> DriveCache
    TransactionStorage --> DriveCache
    
    DriveCache --> LocalDrive
    DriveCache --> RemoteDrive
    DriveCache --> InMemory
    
    LocalDrive --> StorageCache
    StorageCache -.-> LocalDrive
```

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:1-499](), [Algo/Storages/StorageMessageAdapter.cs:1-63](), [Algo/Storages/StorageRegistry.cs:1-350](), [Algo/Storages/DriveCache.cs:1-120]()

---

## Storage Registry and Factory Pattern

The `StorageRegistry` class serves as the central factory for creating and managing all market data storage instances. It implements the `IStorageRegistry` interface and provides typed factory methods for each data type.

### Storage Registry Class Structure

```mermaid
graph TB
    IStorageRegistry["IStorageRegistry<br/>Interface"]
    StorageRegistry["StorageRegistry<br/>Implementation"]
    
    subgraph "Factory Methods"
        GetTick["GetTickMessageStorage()"]
        GetDepth["GetQuoteMessageStorage()"]
        GetCandle["GetCandleMessageStorage()"]
        GetLevel1["GetLevel1MessageStorage()"]
        GetOrderLog["GetOrderLogMessageStorage()"]
        GetTransaction["GetTransactionStorage()"]
        GetPosition["GetPositionMessageStorage()"]
        GetNews["GetNewsMessageStorage()"]
    end
    
    subgraph "Internal Caches"
        DepthCache["_depthStorages<br/>SynchronizedDictionary"]
        Level1Cache["_level1Storages<br/>SynchronizedDictionary"]
        CandleCache["_candleStorages<br/>SynchronizedDictionary"]
        ExecutionCache["_executionStorages<br/>SynchronizedDictionary"]
        NewsCache["_newsStorages<br/>SynchronizedDictionary"]
    end
    
    subgraph "Configuration"
        DefaultDrive["DefaultDrive<br/>IMarketDataDrive"]
        ExchangeInfo["ExchangeInfoProvider<br/>IExchangeInfoProvider"]
    end
    
    IStorageRegistry -.->|implements| StorageRegistry
    
    StorageRegistry --> GetTick
    StorageRegistry --> GetDepth
    StorageRegistry --> GetCandle
    StorageRegistry --> GetLevel1
    StorageRegistry --> GetOrderLog
    StorageRegistry --> GetTransaction
    StorageRegistry --> GetPosition
    StorageRegistry --> GetNews
    
    GetTick --> ExecutionCache
    GetDepth --> DepthCache
    GetCandle --> CandleCache
    GetLevel1 --> Level1Cache
    GetOrderLog --> ExecutionCache
    GetTransaction --> ExecutionCache
    GetPosition --> Level1Cache
    GetNews --> NewsCache
    
    StorageRegistry --> DefaultDrive
    StorageRegistry --> ExchangeInfo
```

The registry maintains synchronized dictionaries keyed by `(SecurityId, IMarketDataStorageDrive)` tuples to cache storage instances and avoid recreation. Each factory method follows this pattern:

1. Check if storage already exists in cache
2. If not, create `IMarketDataStorageDrive` from the drive
3. Create appropriate serializer (binary or CSV)
4. Instantiate typed storage implementation
5. Cache and return storage instance

**Key Implementation Details:**

- `StorageRegistry` is disposable and disposes the `DefaultDrive` on cleanup [Algo/Storages/StorageRegistry.cs:42-46]()
- Storage instances are cached by `(SecurityId, Drive)` tuple to avoid recreation [Algo/Storages/StorageRegistry.cs:13-20]()
- The `GetStorage()` method provides dynamic dispatch based on `DataType` [Algo/Storages/StorageRegistry.cs:299-340]()

**Sources:** [Algo/Storages/StorageRegistry.cs:1-350](), [Algo/Storages/IStorageRegistry.cs:1-150]()

---

## Market Data Drives

Drives represent physical or logical storage backends. StockSharp provides three main drive implementations:

### Drive Implementations

| Drive Type | Class | Purpose | Use Case |
|------------|-------|---------|----------|
| **Local** | `LocalMarketDataDrive` | File system storage | Primary production storage |
| **Remote** | `RemoteMarketDataDrive` | Server-based storage via network | Centralized storage, cloud scenarios |
| **In-Memory** | `InMemoryMarketDataStorage` | RAM-based storage | Generated/synthetic data, testing |

### LocalMarketDataDrive Architecture

```mermaid
graph TB
    subgraph "LocalMarketDataDrive"
        Drive["LocalMarketDataDrive<br/>Path management"]
        StorageDrive["LocalMarketDataStorageDrive<br/>Per-security/datatype"]
        Index["Index<br/>Fast lookup cache"]
    end
    
    subgraph "Directory Structure"
        Root["Root Path<br/>/data"]
        Letter["Letter Dir<br/>/data/A"]
        Security["Security Dir<br/>/data/A/AAPL@NASDAQ"]
        Date["Date Dir<br/>/data/A/AAPL@NASDAQ/2024_01_15"]
        Files["Data Files<br/>trades.bin<br/>depths.bin<br/>candles_5m.bin"]
    end
    
    subgraph "Metadata Files"
        DatesCache["Dates Cache<br/>trades.binDates2.bin"]
        IndexFile["Index File<br/>index.bin"]
    end
    
    subgraph "File Operations"
        LoadStream["LoadStream(date)<br/>Open file for reading"]
        SaveStream["SaveStream(date, stream)<br/>Write to file"]
        Delete["Delete(date)<br/>Remove date data"]
    end
    
    Drive --> StorageDrive
    Drive --> Index
    
    StorageDrive --> Root
    Root --> Letter
    Letter --> Security
    Security --> Date
    Date --> Files
    
    StorageDrive --> DatesCache
    Index --> IndexFile
    
    StorageDrive --> LoadStream
    StorageDrive --> SaveStream
    StorageDrive --> Delete
```

**Directory Naming Conventions:**

- **Letter directories:** First letter of security code (A, B, C...) for distribution
- **Security directories:** SecurityId with special character replacement [Algo/Storages/StorageHelper.cs:693-713]()
  - `/` → `__` (e.g., `USD/EUR` → `USD__EUR`)
  - `*` → `##STAR##`
  - `:` → `##COLON##`
  - `|` → `##VBAR##`
  - `?` → `##QSTN##`
  - `\\` → `##BS##`
- **Date directories:** `YYYY_MM_DD` format
- **Data files:** `{datatype}{format}.{ext}` (e.g., `trades.bin`, `depths.csv`)

**Index System:**

The `LocalMarketDataDrive.Index` class maintains a binary-serialized index for fast lookups without scanning directories:

```mermaid
graph LR
    Index["Index<br/>In-memory cache"]
    SecurityMap["SecurityId Map<br/>Dictionary"]
    FormatMap["StorageFormats Map<br/>Dictionary"]
    DataTypeMap["DataType Map<br/>Dictionary"]
    DateSet["Available Dates<br/>HashSet"]
    
    Index --> SecurityMap
    SecurityMap --> FormatMap
    FormatMap --> DataTypeMap
    DataTypeMap --> DateSet
```

The index is saved to `index.bin` in the drive root and automatically updated when dates are added or removed [Algo/Storages/LocalMarketDataDrive.cs:410-672]().

**Sources:** [Algo/Storages/LocalMarketDataDrive.cs:1-1090](), [Algo/Storages/StorageHelper.cs:693-736](), [Algo/Storages/RemoteMarketDataDrive.cs:1-280](), [Algo/Storages/DriveCache.cs:1-120]()

---

## Storage Types and Implementations

All storage implementations derive from `MarketDataStorage<TMessage, TId>`, which provides common functionality for saving, loading, and deleting data organized by date.

### Storage Implementation Hierarchy

```mermaid
graph TB
    IMarketDataStorage["IMarketDataStorage<br/>Interface"]
    IMarketDataStorageT["IMarketDataStorage&lt;TMessage&gt;<br/>Generic interface"]
    MarketDataStorage["MarketDataStorage&lt;TMessage, TId&gt;<br/>Base implementation"]
    
    subgraph "Execution Storages"
        TradeStorage["TradeStorage<br/>DataType.Ticks"]
        OrderLogStorage["OrderLogStorage<br/>DataType.OrderLog"]
        TransactionStorage["TransactionStorage<br/>DataType.Transactions"]
    end
    
    subgraph "Order Book Storage"
        MarketDepthStorage["MarketDepthStorage<br/>DataType.MarketDepth"]
    end
    
    subgraph "Level1 Storage"
        Level1Storage["Level1Storage<br/>DataType.Level1"]
    end
    
    subgraph "Candle Storages"
        CandleStorageT["CandleStorage&lt;TCandleMessage&gt;<br/>Generic candle storage"]
        TimeFrameCandle["TimeFrameCandleMessage"]
        VolumeCandle["VolumeCandleMessage"]
        TickCandle["TickCandleMessage"]
    end
    
    subgraph "Other Storages"
        PositionStorage["PositionChangeStorage<br/>DataType.PositionChanges"]
        NewsStorage["NewsStorage<br/>DataType.News"]
        BoardStateStorage["BoardStateStorage<br/>DataType.BoardState"]
    end
    
    IMarketDataStorage --> IMarketDataStorageT
    IMarketDataStorageT -.->|implements| MarketDataStorage
    
    MarketDataStorage --> TradeStorage
    MarketDataStorage --> OrderLogStorage
    MarketDataStorage --> TransactionStorage
    MarketDataStorage --> MarketDepthStorage
    MarketDataStorage --> Level1Storage
    MarketDataStorage --> CandleStorageT
    MarketDataStorage --> PositionStorage
    MarketDataStorage --> NewsStorage
    MarketDataStorage --> BoardStateStorage
    
    CandleStorageT --> TimeFrameCandle
    CandleStorageT --> VolumeCandle
    CandleStorageT --> TickCandle
```

**Key Storage Features:**

1. **Append-Only Mode:** `AppendOnlyNew` property filters out data older than last saved time [Algo/Storages/MarketDataStorage.cs:37-38]()
2. **Date-Based Organization:** All data grouped by date for efficient access [Algo/Storages/MarketDataStorage.cs:54-114]()
3. **Metadata Tracking:** `IMarketDataMetaInfo` tracks count, first/last time, price/volume steps [Algo/Storages/MarketDataStorage.cs:116-212]()
4. **Incremental State Validation:** Market depth storage validates incremental vs. snapshot consistency [Algo/Storages/MarketDataStorage.cs:160-189]()

**Sources:** [Algo/Storages/MarketDataStorage.cs:1-350](), [Algo/Storages/Storages.cs:1-200](), [Algo/Storages/IMarketDataMetaInfo.cs:1-100]()

---

## Storage Formats and Serialization

StockSharp supports two primary serialization formats: **Binary** (optimized for size and speed) and **CSV** (human-readable, interoperable).

### Serializer Architecture

```mermaid
graph TB
    IMarketDataSerializer["IMarketDataSerializer<br/>Base interface"]
    IMarketDataSerializerT["IMarketDataSerializer&lt;TMessage&gt;<br/>Generic interface"]
    
    subgraph "Binary Serializers"
        TickBin["TickBinarySerializer"]
        DepthBin["QuoteBinarySerializer"]
        OrderLogBin["OrderLogBinarySerializer"]
        Level1Bin["Level1BinarySerializer"]
        CandleBin["CandleBinarySerializer&lt;T&gt;"]
        TransactionBin["TransactionBinarySerializer"]
    end
    
    subgraph "CSV Serializers"
        TickCsv["TickCsvSerializer"]
        DepthCsv["MarketDepthCsvSerializer"]
        OrderLogCsv["OrderLogCsvSerializer"]
        Level1Csv["Level1CsvSerializer"]
        CandleCsv["CandleCsvSerializer&lt;T&gt;"]
        TransactionCsv["TransactionCsvSerializer"]
    end
    
    subgraph "Serializer Features"
        Serialize["Serialize(stream, data, metaInfo)"]
        Deserialize["Deserialize(stream, metaInfo)"]
        CreateMeta["CreateMetaInfo(date)"]
        TimePrecision["TimePrecision property"]
    end
    
    IMarketDataSerializer --> IMarketDataSerializerT
    
    IMarketDataSerializerT -.-> TickBin
    IMarketDataSerializerT -.-> DepthBin
    IMarketDataSerializerT -.-> OrderLogBin
    IMarketDataSerializerT -.-> Level1Bin
    IMarketDataSerializerT -.-> CandleBin
    IMarketDataSerializerT -.-> TransactionBin
    
    IMarketDataSerializerT -.-> TickCsv
    IMarketDataSerializerT -.-> DepthCsv
    IMarketDataSerializerT -.-> OrderLogCsv
    IMarketDataSerializerT -.-> Level1Csv
    IMarketDataSerializerT -.-> CandleCsv
    IMarketDataSerializerT -.-> TransactionCsv
    
    IMarketDataSerializerT --> Serialize
    IMarketDataSerializerT --> Deserialize
    IMarketDataSerializerT --> CreateMeta
    IMarketDataSerializerT --> TimePrecision
```

**Format Selection:**

The format is specified via the `StorageFormats` enum when obtaining storage from `StorageRegistry`:

```csharp
// Binary format (default)
var storage = registry.GetTickMessageStorage(securityId, drive, StorageFormats.Binary);

// CSV format
var storage = registry.GetTickMessageStorage(securityId, drive, StorageFormats.Csv);
```

**Binary Format Advantages:**
- Compact size (10-20x smaller than CSV)
- Fast serialization/deserialization
- Preserves full precision
- Default for production

**CSV Format Advantages:**
- Human-readable
- Easy to inspect and edit
- Interoperable with external tools
- Useful for debugging and data export

**File Extensions:** Binary uses `.bin`, CSV uses `.csv` [Algo/Storages/LocalMarketDataDrive.cs:969-976]()

**Sources:** [Algo/Storages/StorageRegistry.cs:137-295](), [Algo/Storages/LocalMarketDataDrive.cs:969-976]()

---

## Storage Modes

StockSharp supports two primary storage modes that can be combined:

### Storage Mode Comparison

| Mode | Description | Data Structure | Use Case |
|------|-------------|----------------|----------|
| **Incremental** | Append-only log of all changes | Time-ordered sequence | Full history, audit trail, backtesting |
| **Snapshot** | Latest state only | Key-value store | Real-time state, quick lookups |

```mermaid
graph TB
    subgraph "Storage Modes"
        Settings["StorageCoreSettings<br/>Mode configuration"]
        None["StorageModes.None<br/>No storage"]
        Incremental["StorageModes.Incremental<br/>Append-only log"]
        Snapshot["StorageModes.Snapshot<br/>Latest state"]
        Both["Incremental | Snapshot<br/>Combined mode"]
    end
    
    subgraph "Incremental Storage"
        IncTicks["Ticks (ExecutionMessage)<br/>Time-ordered sequence"]
        IncDepth["Market Depth (QuoteChangeMessage)<br/>Time-ordered sequence"]
        IncLevel1["Level1 (Level1ChangeMessage)<br/>Time-ordered sequence"]
        IncTrans["Transactions (ExecutionMessage)<br/>Time-ordered sequence"]
    end
    
    subgraph "Snapshot Storage"
        SnapDepth["Latest Market Depth<br/>SecurityId → QuoteChangeMessage"]
        SnapLevel1["Latest Level1<br/>SecurityId → Level1ChangeMessage"]
        SnapTrans["Latest Orders/Trades<br/>TransactionId → ExecutionMessage"]
        SnapPos["Latest Positions<br/>(SecurityId, Portfolio) → PositionChangeMessage"]
    end
    
    Settings --> None
    Settings --> Incremental
    Settings --> Snapshot
    Settings --> Both
    
    Incremental --> IncTicks
    Incremental --> IncDepth
    Incremental --> IncLevel1
    Incremental --> IncTrans
    
    Snapshot --> SnapDepth
    Snapshot --> SnapLevel1
    Snapshot --> SnapTrans
    Snapshot --> SnapPos
```

**Mode Configuration:**

```csharp
var settings = new StorageCoreSettings
{
    StorageRegistry = registry,
    Drive = drive,
    Format = StorageFormats.Binary,
    Mode = StorageModes.Incremental | StorageModes.Snapshot  // Combined mode
};
```

**Incremental Mode Details:**

- All messages saved in time order to date-based files
- Supports full replay for backtesting
- Can reconstruct any historical state
- Implemented by `IMarketDataStorage<TMessage>.Save()` [Algo/Storages/MarketDataStorage.cs:54-114]()

**Snapshot Mode Details:**

- Only latest state saved in snapshot registry
- Fast lookup by key (SecurityId, TransactionId, etc.)
- Updated via `ISnapshotStorage.Update()` method
- Transactions separated into orders and trades [Algo/Storages/BufferMessageAdapter.cs:455-489]()

**Sources:** [Algo/Storages/StorageCoreSettings.cs:1-100](), [Algo/Storages/BufferMessageAdapter.cs:268-452](), [Algo/Storages/MarketDataStorage.cs:54-114]()

---

## Storage Adapters in Message Chain

Three adapters integrate storage functionality into the message processing pipeline:

### Storage Adapter Chain

```mermaid
graph LR
    Client["Client Code<br/>(Strategy)"]
    
    subgraph "Storage Adapters"
        BufferAdapter["BufferMessageAdapter<br/>Batch writes every 10s"]
        StorageAdapter["StorageMessageAdapter<br/>Historical data queries"]
        MetaInfoAdapter["StorageMetaInfoMessageAdapter<br/>Security/Portfolio metadata"]
    end
    
    subgraph "Storage Components"
        Buffer["StorageBuffer<br/>In-memory accumulation"]
        Processor["StorageProcessor<br/>Query execution"]
        Registry["StorageRegistry<br/>Storage factory"]
    end
    
    InnerAdapter["Inner Adapter<br/>(e.g., BasketMessageAdapter)"]
    
    Client --> BufferAdapter
    BufferAdapter --> StorageAdapter
    StorageAdapter --> MetaInfoAdapter
    MetaInfoAdapter --> InnerAdapter
    
    BufferAdapter --> Buffer
    StorageAdapter --> Processor
    MetaInfoAdapter --> Processor
    
    Buffer --> Registry
    Processor --> Registry
```

### BufferMessageAdapter

Accumulates incoming market data in memory and periodically flushes to storage every 10 seconds.

**Key Features:**

- **Batching:** Groups messages by type and security for efficient bulk writes [Algo/Storages/BufferMessageAdapter.cs:268-452]()
- **Timer:** Background thread triggered every 10 seconds [Algo/Storages/BufferMessageAdapter.cs:279-452]()
- **Transaction Processing:** Special handling for orders/trades with state tracking [Algo/Storages/BufferMessageAdapter.cs:306-376]()
- **Snapshot Updates:** Maintains latest state in snapshot storage [Algo/Storages/BufferMessageAdapter.cs:378-427]()

**Buffer Structure:**

```mermaid
graph TB
    StorageBuffer["StorageBuffer"]
    
    subgraph "Buffered Data Types"
        Ticks["Ticks Buffer<br/>SecurityId → List&lt;ExecutionMessage&gt;"]
        OrderLog["Order Log Buffer<br/>SecurityId → List&lt;ExecutionMessage&gt;"]
        Depths["Order Books Buffer<br/>SecurityId → List&lt;QuoteChangeMessage&gt;"]
        Level1["Level1 Buffer<br/>SecurityId → List&lt;Level1ChangeMessage&gt;"]
        Transactions["Transactions Buffer<br/>SecurityId → List&lt;ExecutionMessage&gt;"]
        Candles["Candles Buffer<br/>(SecurityId, DataType) → List&lt;CandleMessage&gt;"]
        Positions["Positions Buffer<br/>SecurityId → List&lt;PositionChangeMessage&gt;"]
        News["News Buffer<br/>List&lt;NewsMessage&gt;"]
        BoardStates["Board States Buffer<br/>List&lt;BoardStateMessage&gt;"]
    end
    
    StorageBuffer --> Ticks
    StorageBuffer --> OrderLog
    StorageBuffer --> Depths
    StorageBuffer --> Level1
    StorageBuffer --> Transactions
    StorageBuffer --> Candles
    StorageBuffer --> Positions
    StorageBuffer --> News
    StorageBuffer --> BoardStates
```

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:1-499](), [Algo/Storages/StorageBuffer.cs:1-330]()

### StorageMessageAdapter

Handles historical data queries by loading from storage instead of forwarding to exchange adapter.

**Query Processing Flow:**

```mermaid
sequenceDiagram
    participant Strategy
    participant StorageAdapter
    participant Processor as StorageProcessor
    participant Registry as StorageRegistry
    participant Storage as IMarketDataStorage
    
    Strategy->>StorageAdapter: MarketDataMessage<br/>(From/To dates)
    StorageAdapter->>Processor: ProcessMarketData()
    Processor->>Registry: GetStorage(secId, dataType)
    Registry->>Storage: Create/Return storage
    
    Processor->>Storage: Load(from, to)
    Storage-->>Processor: IEnumerable<Message>
    
    loop For each message
        Processor->>Strategy: Message
    end
    
    Processor->>Strategy: SubscriptionFinishedMessage
```

**Supported Query Types:**

- Ticks, Order Log, Market Depth, Level1
- Candles (all types)
- Transactions, Positions
- News, Board States
- Can build candles from source data if not stored [Algo/Storages/StorageHelper.cs:901-1020]()

**Sources:** [Algo/Storages/StorageMessageAdapter.cs:1-63](), [Algo/Storages/StorageHelper.cs:740-1200]()

### StorageMetaInfoMessageAdapter

Responds to metadata queries (securities, boards, portfolios) from entity storage.

**Metadata Sources:**

- `ISecurityStorage` - Securities from CSV
- `IPositionStorage` - Positions from storage
- `IExchangeInfoProvider` - Exchange boards

**Sources:** [Algo/Storages/StorageMetaInfoMessageAdapter.cs:1-250]()

---

## File Organization and Data Layout

### Physical Directory Structure

```mermaid
graph TB
    Root["Root Drive Path<br/>/home/user/marketdata"]
    
    subgraph "Letter Directories"
        A["A/"]
        B["B/"]
        M["M/"]
        S["S/"]
    end
    
    subgraph "A/* Security Directories"
        AAPL["AAPL@NASDAQ/"]
        AMZN["AMZN@NASDAQ/"]
    end
    
    subgraph "AAPL@NASDAQ/* Date Directories"
        Date1["2024_01_15/"]
        Date2["2024_01_16/"]
        Date3["2024_01_17/"]
    end
    
    subgraph "2024_01_15/* Data Files"
        Trades["trades.bin<br/>Tick data"]
        Depths["depths.bin<br/>Order books"]
        OrderLog["orderLog.bin<br/>Order log"]
        Level1["level1.bin<br/>Level1 data"]
        Candles5["candles_5m.bin<br/>5-minute candles"]
        Candles1h["candles_1h.bin<br/>1-hour candles"]
    end
    
    subgraph "Metadata Files"
        TradesDates["trades.binDates2.bin<br/>Available dates cache"]
        DepthsDates["depths.binDates2.bin<br/>Available dates cache"]
        IndexFile["index.bin<br/>Drive-wide index"]
    end
    
    Root --> A
    Root --> B
    Root --> M
    Root --> S
    Root --> IndexFile
    
    A --> AAPL
    A --> AMZN
    
    AAPL --> Date1
    AAPL --> Date2
    AAPL --> Date3
    AAPL --> TradesDates
    AAPL --> DepthsDates
    
    Date1 --> Trades
    Date1 --> Depths
    Date1 --> OrderLog
    Date1 --> Level1
    Date1 --> Candles5
    Date1 --> Candles1h
```

**File Naming Convention:**

- **Data files:** `{datatype}{format}.{ext}`
  - Ticks: `trades.bin` or `trades.csv`
  - Market Depth: `depths.bin` or `depths.csv`
  - Order Log: `orderLog.bin` or `orderLog.csv`
  - Level1: `level1.bin` or `level1.csv`
  - Candles: `candles_{arg}.bin` (e.g., `candles_5m.bin`, `candles_1h.bin`)
  - Transactions: `transactions.bin`
  - Positions: `positionChanges.bin`

- **Date cache files:** `{datatype}{format}Dates2.bin`
  - Binary serialization of available dates for fast lookups
  - Version 2 format (older formats: `*Dates.bin`, `*Dates.txt`)

**File Content Structure:**

Each data file contains:
1. **Metadata header** - `IMarketDataMetaInfo` with count, date, first/last time, price/volume steps
2. **Message data** - Serialized sequence of messages

**Sources:** [Algo/Storages/LocalMarketDataDrive.cs:14-293](), [Algo/Storages/LocalMarketDataDrive.cs:982-1030]()

---

## Caching and Performance Optimization

The storage system employs multiple caching layers for optimal performance.

### Cache Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        Strategy["Strategy<br/>Requesting data"]
    end
    
    subgraph "Storage Cache Layer"
        StorageCache["MarketDataStorageCache<br/>LRU cache, 1000 entries"]
        CacheWrapper["CacheableMarketDataStorage<br/>Transparent wrapper"]
    end
    
    subgraph "Drive Cache Layer"
        DriveCache["DriveCache<br/>IMarketDataDrive instances"]
        DriveLookup["Path → Drive mapping"]
    end
    
    subgraph "Date Cache Layer"
        DatesCache["Dates Cache Files<br/>*.binDates2.bin"]
        IndexCache["Index Cache<br/>index.bin"]
    end
    
    subgraph "Physical Storage"
        FileSystem["File System<br/>Actual data files"]
    end
    
    Strategy --> StorageCache
    StorageCache --> CacheWrapper
    CacheWrapper -->|Cache miss| FileSystem
    CacheWrapper -->|Cache hit| StorageCache
    
    CacheWrapper --> DriveCache
    DriveCache --> DriveLookup
    
    CacheWrapper --> DatesCache
    CacheWrapper --> IndexCache
    
    DatesCache --> FileSystem
    IndexCache --> FileSystem
```

### MarketDataStorageCache

LRU cache for loaded data with configurable capacity:

```csharp
public class MarketDataStorageCache
{
    // Default capacity: 1000 entries
    private readonly LruCache<(SecurityId, DataType, DateTime), IEnumerable<Message>> _cache;
    
    // Allocation strategies
    public CacheAllocationStrategies AllocationMode { get; set; }
}
```

**Allocation Strategies:**

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `FullPartition` | Evenly distribute capacity across securities | Many securities |
| `FullCache` | Use full capacity per security | Few securities, memory available |
| `StrategyPartition` | Allocate per strategy | Multi-strategy scenarios |

**Cache Wrapper:**

`CacheableMarketDataStorage` wraps any `IMarketDataStorage` to add transparent caching [Algo/Storages/BasketMarketDataStorage.cs:84-86]().

**Sources:** [Algo/Storages/BasketMarketDataStorage.cs:84-86](), [Algo/Storages/DriveCache.cs:1-120]()

### Date Cache Optimization

To avoid scanning directories on every access, the system maintains date caches:

1. **Per-datatype cache:** `trades.binDates2.bin` contains all dates with tick data for a security
2. **Index cache:** `index.bin` contains all securities, data types, and dates for entire drive
3. **In-memory cache:** Lazy-loaded and cached in `LocalMarketDataStorageDrive._datesDict` [Algo/Storages/LocalMarketDataDrive.cs:45-85]()

**Cache Invalidation:**

- Automatically updated when data is saved or deleted
- Can be manually cleared via `ClearDatesCache()` [Algo/Storages/LocalMarketDataDrive.cs:96-109]()
- Index needs saving via `Index.NeedSave()` check [Algo/Storages/LocalMarketDataDrive.cs:622-626]()

**Sources:** [Algo/Storages/LocalMarketDataDrive.cs:45-109](), [Algo/Storages/LocalMarketDataDrive.cs:385-672]()

---

## Integration with Candle Building

The storage system integrates with the candle building subsystem to enable building candles from stored source data.

### Candle Building from Storage

```mermaid
graph TB
    Request["MarketDataMessage<br/>Request for 1h candles"]
    
    subgraph "CandleBuilderMessageAdapter"
        Check["Check candle support"]
        TryBuild["TrySubscribeBuild()"]
        CreateSub["Create subscription"]
    end
    
    subgraph "Source Selection"
        CheckTF["Check smaller timeframe<br/>availability"]
        CheckTicks["Check tick storage"]
        CheckOrderLog["Check order log storage"]
        CheckLevel1["Check level1 storage"]
    end
    
    subgraph "Storage Access"
        LoadTicks["Load ticks from storage"]
        LoadOrderLog["Load order log from storage"]
        LoadLevel1["Load level1 from storage"]
        LoadSmallTF["Load smaller TF candles"]
    end
    
    subgraph "Compression"
        Transform["ICandleBuilderValueTransform"]
        Builder["ICandleBuilder.Process()"]
        Compressor["BiggerTimeFrameCandleCompressor<br/>(for TF building)"]
    end
    
    Output["Stream of CandleMessages"]
    
    Request --> Check
    Check -->|Not supported| TryBuild
    TryBuild --> CreateSub
    
    CreateSub --> CheckTF
    CheckTF -->|Available| LoadSmallTF
    CheckTF -->|Not available| CheckTicks
    CheckTicks -->|Available| LoadTicks
    CheckTicks -->|Not available| CheckOrderLog
    CheckOrderLog -->|Available| LoadOrderLog
    CheckOrderLog -->|Not available| CheckLevel1
    CheckLevel1 -->|Available| LoadLevel1
    
    LoadTicks --> Transform
    LoadOrderLog --> Transform
    LoadLevel1 --> Transform
    Transform --> Builder
    
    LoadSmallTF --> Compressor
    Compressor --> Builder
    
    Builder --> Output
```

**Source Priority for Candle Building:**

1. **Smaller timeframe candles** - Fastest, already aggregated [Algo/Storages/StorageHelper.cs:453-459]()
2. **Tick trades** - High quality, complete data [Algo/Storages/StorageHelper.cs:948-953]()
3. **Order log** - Comprehensive, includes depth [Algo/Storages/StorageHelper.cs:954-972]()
4. **Level1** - Less granular but widely available [Algo/Storages/StorageHelper.cs:973-985]()

**Buildable Candle Storage:**

`CandleMessageBuildableStorage` wraps regular candle storage to automatically build from smaller timeframes when requested timeframe is not stored [Algo/Storages/StorageHelper.cs:422-616]().

```csharp
// Automatically builds 1h candles from 5m if 1h not stored
var storage = candleBuilderProvider.GetCandleMessageBuildableStorage(
    registry, securityId, TimeSpan.FromHours(1), drive, format);

var candles = storage.Load(date);  // Seamlessly builds if needed
```

**Sources:** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:360-415](), [Algo/Storages/StorageHelper.cs:422-631](), [Algo/Storages/StorageHelper.cs:746-1020]()

---

## Historical Data Queries

### Query Execution Flow

```mermaid
sequenceDiagram
    participant Client
    participant StorageAdapter
    participant Processor as StorageProcessor
    participant Registry
    participant Storage
    participant Drive
    
    Client->>StorageAdapter: MarketDataMessage<br/>{SecurityId, DataType, From, To}
    
    StorageAdapter->>Processor: ProcessMarketData()
    
    alt Historical range query (From != null)
        Processor->>Registry: GetStorage(secId, dataType)
        Registry-->>Processor: IMarketDataStorage
        
        Processor->>Storage: GetRange(from, to)
        Storage->>Drive: Check available dates
        Drive-->>Storage: Date list
        Storage-->>Processor: Range<DateTimeOffset>
        
        alt Data exists in range
            loop For each date in range
                Processor->>Storage: Load(date)
                Storage->>Drive: LoadStream(date)
                Drive-->>Storage: File stream
                Storage->>Storage: Deserialize messages
                Storage-->>Processor: IEnumerable<Message>
                
                loop For each message
                    Processor->>Client: Message<br/>(with subscription ID)
                end
            end
            
            Processor->>Client: SubscriptionFinishedMessage
        else No data in range
            Processor->>Client: SubscriptionResponseMessage<br/>(Error: No data)
        end
    else Real-time subscription (From == null)
        StorageAdapter->>Client: Forward to inner adapter
    end
```

**Range Calculation:**

The `StorageHelper.GetRange()` method determines the actual data range available [Algo/Storages/StorageHelper.cs:230-282]():

1. Get all available dates from storage
2. Load metadata for first and last dates to get precise time bounds
3. Intersect with requested `From`/`To` range
4. Apply time precision truncation
5. Return `null` if no overlap

**Loading Data:**

The `StorageHelper.Load()` method creates an enumerator that:
- Loads data date by date
- Filters by time bounds within each date
- Yields messages in chronological order [Algo/Storages/StorageHelper.cs:145-153]()

**Sources:** [Algo/Storages/StorageHelper.cs:145-282](), [Algo/Storages/StorageHelper.cs:746-1020](), [Algo/Storages/StorageMessageAdapter.cs:1-63]()

---

## Remote Storage

`RemoteMarketDataDrive` provides access to market data stored on a remote server via network protocol.

### Remote Storage Architecture

```mermaid
graph TB
    subgraph "Client Side"
        RemoteDrive["RemoteMarketDataDrive"]
        Client["RemoteStorageClient"]
        Cache["RemoteStorageCache"]
        Adapter["IMessageAdapter<br/>(FIX, Binary, etc.)"]
    end
    
    subgraph "Network"
        Protocol["Message Protocol<br/>(Async request/response)"]
    end
    
    subgraph "Server Side"
        ServerAdapter["Server Adapter"]
        ServerStorage["Local Storage<br/>(LocalMarketDataDrive)"]
    end
    
    RemoteDrive --> Client
    Client --> Cache
    Client --> Adapter
    Adapter --> Protocol
    Protocol --> ServerAdapter
    ServerAdapter --> ServerStorage
    
    ServerStorage -.->|Response| ServerAdapter
    ServerAdapter -.->|Response| Protocol
    Protocol -.->|Response| Adapter
    Adapter -.->|Response| Client
    Client -.->|Response| RemoteDrive
```

**Key Components:**

- **RemoteMarketDataDrive:** Drive implementation that delegates to remote client [Algo/Storages/RemoteMarketDataDrive.cs:1-280]()
- **RemoteStorageClient:** Handles request/response protocol with timeouts [Algo/Storages/Remote/RemoteStorageClient.cs:1-400]()
- **RemoteStorageCache:** Caches remote query results [Algo/Storages/Remote/RemoteStorageClient.cs:11-12]()

**Configuration:**

```csharp
var remoteDrive = new RemoteMarketDataDrive(endPoint)
{
    Credentials = 
    {
        Login = "user",
        Password = "password".Secure()
    },
    TargetCompId = "StockSharpHydraMD"
};

registry.DefaultDrive = remoteDrive;
```

**Supported Operations:**

- List available securities and data types [Algo/Storages/Remote/RemoteStorageClient.cs:99-262]()
- Query available dates [Algo/Storages/Remote/RemoteStorageClient.cs:269-283]()
- Load data streams [Algo/Storages/Remote/RemoteStorageClient.cs:306-326]()
- Save data streams [Algo/Storages/Remote/RemoteStorageClient.cs:286-304]()
- Delete data [Algo/Storages/Remote/RemoteStorageClient.cs:328-342]()

**Sources:** [Algo/Storages/RemoteMarketDataDrive.cs:1-280](), [Algo/Storages/Remote/RemoteStorageClient.cs:1-400]()

---

## Storage Buffer Details

The `StorageBuffer` class accumulates incoming market data in memory before batch writing to storage.

### Buffer Data Flow

```mermaid
graph LR
    subgraph "Incoming Messages"
        Tick["ExecutionMessage<br/>(Tick)"]
        Depth["QuoteChangeMessage"]
        Level1["Level1ChangeMessage"]
        Transaction["ExecutionMessage<br/>(Order/Trade)"]
        Candle["CandleMessage"]
        Position["PositionChangeMessage"]
    end
    
    subgraph "Buffer Processing"
        Process["ProcessInMessage()<br/>ProcessOutMessage()"]
        Filter["FilterSubscription?<br/>Check subscription IDs"]
        TypeCheck["Check message type"]
    end
    
    subgraph "Buffer Accumulation"
        TickBuffer["_ticksBuffer<br/>SecurityId → List"]
        DepthBuffer["_orderBooksBuffer<br/>SecurityId → List"]
        Level1Buffer["_level1Buffer<br/>SecurityId → List"]
        TransBuffer["_transactionsBuffer<br/>SecurityId → List"]
        CandleBuffer["_candleBuffer<br/>(SecurityId, DataType) → List"]
        PosBuffer["_positionChangesBuffer<br/>SecurityId → List"]
    end
    
    subgraph "Timer Thread"
        Timer["10-second timer"]
        GetData["Get accumulated data<br/>Clear buffers"]
        Save["Save to storage"]
    end
    
    Tick --> Process
    Depth --> Process
    Level1 --> Process
    Transaction --> Process
    Candle --> Process
    Position --> Process
    
    Process --> Filter
    Filter -->|Pass| TypeCheck
    
    TypeCheck -->|Tick| TickBuffer
    TypeCheck -->|Depth| DepthBuffer
    TypeCheck -->|Level1| Level1Buffer
    TypeCheck -->|Transaction| TransBuffer
    TypeCheck -->|Candle| CandleBuffer
    TypeCheck -->|Position| PosBuffer
    
    Timer --> GetData
    GetData --> TickBuffer
    GetData --> DepthBuffer
    GetData --> Level1Buffer
    GetData --> TransBuffer
    GetData --> CandleBuffer
    GetData --> PosBuffer
    
    GetData --> Save
```

**Buffer Configuration:**

```csharp
public class StorageBuffer
{
    // Enable/disable flags
    public bool Enabled { get; set; } = true;
    public bool EnabledLevel1 { get; set; } = true;
    public bool EnabledOrderBook { get; set; } = true;
    public bool EnabledPositions { get; set; }
    public bool EnabledTransactions { get; set; } = true;
    
    // Subscription filtering
    public bool FilterSubscription { get; set; }
    
    // Ignore generated data
    public ISet<DataType> IgnoreGenerated { get; }
}
```

**Buffer Processing Logic:**

1. **Message Received:** `ProcessInMessage()` or `ProcessOutMessage()` called [Algo/Storages/StorageBuffer.cs:184-329]()
2. **Subscription Check:** If `FilterSubscription` enabled, verify message has subscription ID
3. **Generated Filter:** Check if message is generated and should be ignored
4. **Type Dispatch:** Route to appropriate buffer based on message type
5. **Accumulation:** Add to in-memory list for security/datatype

**Timer Processing:**

Every 10 seconds, the `BufferMessageAdapter` timer:
1. Calls buffer's `Get*()` methods to retrieve accumulated data [Algo/Storages/BufferMessageAdapter.cs:294-441]()
2. Saves incremental data to storages (if mode enabled)
3. Updates snapshot storage (if mode enabled)
4. Handles special transaction logic (cancellations, replacements, status requests)

**Sources:** [Algo/Storages/StorageBuffer.cs:1-330](), [Algo/Storages/BufferMessageAdapter.cs:268-453]()

---

## Transaction and Order Storage

Transaction storage has special handling for orders, trades, and their relationships.

### Transaction Storage Flow

```mermaid
graph TB
    subgraph "Incoming Transactions"
        Register["OrderRegisterMessage<br/>New order request"]
        Response["ExecutionMessage<br/>Order registered"]
        Cancel["OrderCancelMessage<br/>Cancel request"]
        CancelResp["ExecutionMessage<br/>Order cancelled"]
        Trade["ExecutionMessage<br/>Trade execution"]
    end
    
    subgraph "BufferMessageAdapter Processing"
        TrackReg["Track registration<br/>_secIds[TransId] = SecId"]
        TrackCancel["Track cancellation<br/>_cancellationTransactions"]
        Buffer["Add to _transactionsBuffer"]
    end
    
    subgraph "Incremental Storage"
        IncSave["Save to<br/>TransactionStorage"]
        TimeOrder["Time-ordered sequence"]
    end
    
    subgraph "Snapshot Storage"
        SnapCheck["Check transaction type"]
        FilterCancel["Filter cancellation commands"]
        OverrideId["Override with original TransId"]
        SeparateTrade["Separate combined order+trade"]
        SnapSave["ISnapshotStorage.Update()"]
    end
    
    subgraph "Snapshot Keys"
        OrderKey["Order: TransactionId → ExecutionMessage"]
        TradeKey["Trade: TransactionId → ExecutionMessage"]
    end
    
    Register --> TrackReg
    Response --> Buffer
    Cancel --> TrackCancel
    CancelResp --> Buffer
    Trade --> Buffer
    
    Buffer --> IncSave
    Buffer --> SnapCheck
    
    IncSave --> TimeOrder
    
    SnapCheck --> FilterCancel
    FilterCancel --> OverrideId
    OverrideId --> SeparateTrade
    SeparateTrade --> SnapSave
    
    SnapSave --> OrderKey
    SnapSave --> TradeKey
```

**Transaction ID Tracking:**

The buffer adapter maintains several tracking dictionaries [Algo/Storages/BufferMessageAdapter.cs:15-18]():

- `_orderStatusIds` - Track order status request IDs
- `_cancellationTransactions` - Map cancel TransId → original order TransId
- `_replaceTransactions` - Map replace TransId → replaced order TransId

**Snapshot Transaction Processing:**

When saving to snapshot storage [Algo/Storages/BufferMessageAdapter.cs:306-376]():

1. **Filter cancellations:** Don't store cancellation commands
2. **Resolve IDs:** Map cancel/replace response to original order TransId
3. **Separate combined:** Split messages with both order and trade info
4. **Update state:** Store order state, mark replaced orders as Done

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:1-499](), [Algo/Storages/Storages.cs:120-160]()

---

## Performance Considerations

### Write Performance

**Batching Benefits:**

- 10-second batching reduces I/O operations by ~100x vs. immediate write
- Bulk serialization more efficient than per-message
- File system benefits from sequential writes

**Optimization Strategies:**

1. **Binary format:** 10-20x smaller and faster than CSV
2. **Buffer size:** Default 10s good balance, can adjust via timer interval
3. **Disable unused types:** Set `Enabled*` flags to false for unneeded data
4. **Incremental vs. Snapshot:** Choose based on query patterns

### Read Performance

**Caching Strategies:**

1. **Storage Cache:** LRU cache for loaded date data [Algo/Storages/BasketMarketDataStorage.cs:84-86]()
2. **Date Cache:** Avoid directory scans [Algo/Storages/LocalMarketDataDrive.cs:45-85]()
3. **Index:** Fast security/datatype lookup [Algo/Storages/LocalMarketDataDrive.cs:385-672]()
4. **Drive Cache:** Reuse drive instances [Algo/Storages/DriveCache.cs:39-100]()

**Query Optimization:**

1. **Date-based filtering:** Only load relevant dates
2. **Time bounds:** Filter within date at deserialization
3. **Lazy loading:** IEnumerable pattern, don't load all into memory
4. **Parallel reading:** Multiple enumerators can read concurrently

### Storage Size

Typical compression ratios (binary format):

| Data Type | Size per Message | Compression vs. CSV |
|-----------|------------------|---------------------|
| Tick | ~30 bytes | 15-20x smaller |
| Market Depth (20 levels) | ~150 bytes | 10-15x smaller |
| Level1 (10 fields) | ~80 bytes | 8-12x smaller |
| Candle | ~70 bytes | 5-8x smaller |
| Transaction | ~100 bytes | 12-18x smaller |

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:268-453](), [Algo/Storages/BasketMarketDataStorage.cs:43-200](), [Algo/Storages/LocalMarketDataDrive.cs:385-672]()

---

