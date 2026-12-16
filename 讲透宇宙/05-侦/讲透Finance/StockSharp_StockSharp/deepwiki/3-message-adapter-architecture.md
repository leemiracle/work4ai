<!-- source: DeepWiki mcp.deepwiki.com · repo StockSharp/StockSharp · page 3 Message Adapter Architecture · fetched 2026-11-12 -->

# Market Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/BasketMessageAdapter.cs](Algo/BasketMessageAdapter.cs)
- [Algo/Connector.cs](Algo/Connector.cs)
- [Algo/Connector_ProcessMessage.cs](Algo/Connector_ProcessMessage.cs)
- [Algo/Connector_Raise.cs](Algo/Connector_Raise.cs)
- [Algo/Connector_Subscription.cs](Algo/Connector_Subscription.cs)
- [Algo/Connector_SubscriptionManager.cs](Algo/Connector_SubscriptionManager.cs)
- [Algo/EntityCache.cs](Algo/EntityCache.cs)
- [Algo/ExtendedMessageTypes.cs](Algo/ExtendedMessageTypes.cs)
- [Algo/FilteredMarketDepthAdapter.cs](Algo/FilteredMarketDepthAdapter.cs)
- [Algo/HeartbeatMessageAdapter.cs](Algo/HeartbeatMessageAdapter.cs)
- [Algo/Level1DepthBuilderAdapter.cs](Algo/Level1DepthBuilderAdapter.cs)
- [Algo/OfflineMessageAdapter.cs](Algo/OfflineMessageAdapter.cs)
- [Algo/OrderBookIncrementMessageAdapter.cs](Algo/OrderBookIncrementMessageAdapter.cs)
- [Algo/OrderBookTruncateMessageAdapter.cs](Algo/OrderBookTruncateMessageAdapter.cs)
- [Algo/OrderLogMessageAdapter.cs](Algo/OrderLogMessageAdapter.cs)
- [Algo/PartialDownloadMessageAdapter.cs](Algo/PartialDownloadMessageAdapter.cs)
- [Algo/SecurityRemoveMessage.cs](Algo/SecurityRemoveMessage.cs)
- [Algo/SubscriptionMessageAdapter.cs](Algo/SubscriptionMessageAdapter.cs)
- [Algo/SubscriptionOnlineMessageAdapter.cs](Algo/SubscriptionOnlineMessageAdapter.cs)
- [Algo/SubscriptionSecurityAllMessageAdapter.cs](Algo/SubscriptionSecurityAllMessageAdapter.cs)
- [Algo/Testing/BaseEmulationConnector.cs](Algo/Testing/BaseEmulationConnector.cs)
- [Algo/Testing/EmulationMessageAdapter.cs](Algo/Testing/EmulationMessageAdapter.cs)
- [Algo/Testing/HistoryEmulationConnector.cs](Algo/Testing/HistoryEmulationConnector.cs)
- [Algo/Testing/HistoryMessageAdapter.cs](Algo/Testing/HistoryMessageAdapter.cs)
- [Algo/Testing/MarketEmulator.cs](Algo/Testing/MarketEmulator.cs)
- [Algo/Testing/RealTimeEmulationTrader.cs](Algo/Testing/RealTimeEmulationTrader.cs)
- [Algo/TraderHelper.cs](Algo/TraderHelper.cs)
- [BusinessEntities/IConnector.cs](BusinessEntities/IConnector.cs)
- [Messages/Extensions.cs](Messages/Extensions.cs)
- [Messages/ILocalTimeMessage.cs](Messages/ILocalTimeMessage.cs)
- [Messages/IMessage.cs](Messages/IMessage.cs)
- [Messages/IMessageAdapter.cs](Messages/IMessageAdapter.cs)
- [Messages/IMessageAdapterWrapper.cs](Messages/IMessageAdapterWrapper.cs)
- [Messages/IOrderLogMarketDepthBuilder.cs](Messages/IOrderLogMarketDepthBuilder.cs)
- [Messages/Message.cs](Messages/Message.cs)
- [Messages/MessageAdapter.cs](Messages/MessageAdapter.cs)
- [Messages/PortfolioLookupMessage.cs](Messages/PortfolioLookupMessage.cs)
- [Messages/QuoteChange.cs](Messages/QuoteChange.cs)
- [Messages/QuoteChangeMessage.cs](Messages/QuoteChangeMessage.cs)
- [Messages/SecurityId.cs](Messages/SecurityId.cs)

</details>



## Purpose and Scope

This document describes the market connectivity architecture in StockSharp - how the platform connects to various trading systems and exchanges. It covers the message-based communication system, adapter pipeline, subscription management, and connection handling mechanisms. For information about the actual storage of market data, see [Data Management](#4).

The market connectivity layer serves as the bridge between client applications and external trading systems, providing a unified interface for market data retrieval and order execution while abstracting away the complexities of different trading APIs.

## Architecture Overview

StockSharp's market connectivity is built on a message-based architecture utilizing a chain of specialized message adapters. Each adapter in the chain handles specific aspects of message processing, with messages flowing bidirectionally through this pipeline.

```mermaid
flowchart TD
    Client["Client Application"]
    Connector["Connector"]
    BasketAdapter["BasketMessageAdapter<br>(Routes to multiple connection adapters)"]
    AdapterChain["Adapter Pipeline<br>(Chain of specialized adapters)"]
    Exchange["Trading System/Exchange"]

    Client <--> Connector
    Connector <--> BasketAdapter
    BasketAdapter <--> AdapterChain
    AdapterChain <--> Exchange

    classDef emphasis fill:#f9f9f9,stroke:#333,stroke-width:2px
    class BasketAdapter,AdapterChain emphasis
```

**Diagram: High-Level Market Connectivity Architecture**

Sources: [Algo/SubscriptionMessageAdapter.cs](), [Algo/PartialDownloadMessageAdapter.cs]()

## Message Adapter Pipeline

The heart of StockSharp's market connectivity is the message adapter pipeline. Messages pass through a chain of specialized adapters, each responsible for a specific aspect of processing. This design follows the decorator pattern, where each adapter wraps another adapter and adds functionality without modifying the underlying implementation.

```mermaid
flowchart TD
    subgraph "Message Pipeline"
        Connector["Connector<br>(Client access point)"]
        BasketAdapter["BasketMessageAdapter<br>(Aggregates multiple adapters)"]
        
        subgraph "Adapter Pipeline"
            SubscriptionAdapter["SubscriptionMessageAdapter<br>(Subscription tracking)"]
            PartialDownloadAdapter["PartialDownloadMessageAdapter<br>(Splits large requests)"]
            HeartbeatAdapter["HeartbeatMessageAdapter<br>(Connection maintenance)"]
            OfflineAdapter["OfflineMessageAdapter<br>(Queues messages when offline)"]
            OrderLogAdapter["OrderLogMessageAdapter<br>(Order book building)"]
            IncrementAdapter["OrderBookIncrementMessageAdapter<br>(Processes incremental updates)"]
            SnapshotAdapter["SnapshotHolderMessageAdapter<br>(Manages market snapshots)"]
            FilteredAdapter["FilteredMarketDepthAdapter<br>(Filters market depth data)"]
        end
        
        Exchange["Trading System/Exchange"]
        
        Connector --> BasketAdapter
        BasketAdapter --> SubscriptionAdapter
        SubscriptionAdapter --> PartialDownloadAdapter
        PartialDownloadAdapter --> HeartbeatAdapter
        HeartbeatAdapter --> OfflineAdapter
        OfflineAdapter --> OrderLogAdapter
        OrderLogAdapter --> IncrementAdapter
        IncrementAdapter --> SnapshotAdapter
        SnapshotAdapter --> FilteredAdapter
        FilteredAdapter --> Exchange
        
        Exchange --> FilteredAdapter
        FilteredAdapter --> SnapshotAdapter
        SnapshotAdapter --> IncrementAdapter
        IncrementAdapter --> OrderLogAdapter
        OrderLogAdapter --> OfflineAdapter
        OfflineAdapter --> HeartbeatAdapter
        HeartbeatAdapter --> PartialDownloadAdapter
        PartialDownloadAdapter --> SubscriptionAdapter
        SubscriptionAdapter --> BasketAdapter
        BasketAdapter --> Connector
    end
    
    classDef emphasis fill:#f9f9f9,stroke:#333,stroke-width:2px
    class SubscriptionAdapter,HeartbeatAdapter emphasis
```

**Diagram: Message Adapter Pipeline**

Sources: [Algo/SubscriptionMessageAdapter.cs](), [Algo/PartialDownloadMessageAdapter.cs](), [Algo/HeartbeatMessageAdapter.cs](), [Algo/OfflineMessageAdapter.cs](), [Algo/OrderLogMessageAdapter.cs](), [Algo/OrderBookIncrementMessageAdapter.cs](), [Algo/SnapshotHolderMessageAdapter.cs](), [Algo/FilteredMarketDepthAdapter.cs]()

### Key Message Adapters

| Adapter | Description | Key Functionality |
|---------|-------------|-------------------|
| **SubscriptionMessageAdapter** | Manages the lifecycle of market data subscriptions | Tracks subscription states (Active, Online, Finished, Error), routes messages to appropriate subscribers |
| **PartialDownloadMessageAdapter** | Handles large historical data requests | Splits large requests into smaller chunks based on time intervals or count limits |
| **HeartbeatMessageAdapter** | Maintains connection to trading systems | Sends periodic heartbeats, handles reconnection with configurable retry policies |
| **OfflineMessageAdapter** | Manages the queue of pending messages | Stores messages when connection is offline, sends them when connection is restored |
| **OrderLogMessageAdapter** | Builds order books from order log data | Converts raw order log entries into market depth (order book) structure |
| **OrderBookIncrementMessageAdapter** | Processes incremental order book updates | Applies incremental updates to maintain full order book state |
| **FilteredMarketDepthAdapter** | Filters market depth data | Allows filtering specific quotes from order books |
| **SubscriptionSecurityAllMessageAdapter** | Handles "all securities" subscriptions | Manages subscriptions that apply to all instruments |

Sources: [Algo/SubscriptionMessageAdapter.cs](), [Algo/PartialDownloadMessageAdapter.cs](), [Algo/HeartbeatMessageAdapter.cs](), [Algo/OfflineMessageAdapter.cs](), [Algo/OrderLogMessageAdapter.cs](), [Algo/OrderBookIncrementMessageAdapter.cs](), [Algo/FilteredMarketDepthAdapter.cs](), [Algo/SubscriptionSecurityAllMessageAdapter.cs]()

## Subscription Management

Subscriptions are a fundamental concept in StockSharp's market connectivity system. They represent active requests for market data, such as order books, trades, or level 1 data for specific instruments. The `SubscriptionMessageAdapter` is responsible for managing these subscriptions.

```mermaid
stateDiagram-v2
    [*] --> Stopped: Create Subscription
    Stopped --> Active: Subscribe
    Active --> Online: First Data Received
    Online --> Stopped: Unsubscribe
    Active --> Error: Error
    Active --> Finished: Historical Data Complete
    Error --> [*]
    Stopped --> [*]
    Finished --> [*]
```

**Diagram: Subscription State Machine**

Sources: [Algo/SubscriptionMessageAdapter.cs:12-19](), [Algo/SubscriptionMessageAdapter.cs:85-88]()

### Subscription Types

Market data subscriptions are created using `MarketDataMessage` objects with different data types:

| Data Type | Description | Source Adapter |
|-----------|-------------|---------------|
| **MarketDepth** | Order book data (bids and asks) | OrderBookIncrementMessageAdapter |
| **Ticks** | Trade data | - |
| **OrderLog** | Raw order operations | OrderLogMessageAdapter |
| **Level1** | Best bid/ask and other fields | Level1DepthBuilderAdapter |
| **Candles** | Time-aggregated price data | CandleBuilderMessageAdapter |
| **Transactions** | Order and trade information | - |

Sources: [Algo/Level1DepthBuilderAdapter.cs](), [Algo/OrderLogMessageAdapter.cs](), [Messages/QuoteChangeMessage.cs]()

### Subscription Processing

The subscription system handles both the initial subscription request and the subsequent market data messages:

1. Client sends a `MarketDataMessage` with `IsSubscribe=true`
2. Message passes through the adapter chain
3. `SubscriptionMessageAdapter` registers the subscription and tracks its state
4. Market data messages flow back with subscription IDs
5. `SubscriptionMessageAdapter` ensures messages are routed to the appropriate subscribers
6. Client can unsubscribe by sending `MarketDataMessage` with `IsSubscribe=false`

```mermaid
sequenceDiagram
    participant Client
    participant SubscriptionAdapter as SubscriptionMessageAdapter
    participant Exchange

    Client->>SubscriptionAdapter: MarketDataMessage(IsSubscribe=true)
    SubscriptionAdapter->>SubscriptionAdapter: Register subscription
    SubscriptionAdapter->>Exchange: Forward subscription request
    Exchange->>SubscriptionAdapter: SubscriptionResponse
    SubscriptionAdapter->>Client: SubscriptionResponse
    
    loop For each data update
        Exchange->>SubscriptionAdapter: Data message
        SubscriptionAdapter->>SubscriptionAdapter: Add subscription IDs
        SubscriptionAdapter->>Client: Data message
    end
    
    Client->>SubscriptionAdapter: MarketDataMessage(IsSubscribe=false)
    SubscriptionAdapter->>Exchange: Forward unsubscription
    Exchange->>SubscriptionAdapter: SubscriptionResponse
    SubscriptionAdapter->>Client: SubscriptionResponse
```

**Diagram: Subscription Message Flow**

Sources: [Algo/SubscriptionMessageAdapter.cs:37-69](), [Algo/SubscriptionMessageAdapter.cs:90-242]()

## Connection Management

The `HeartbeatMessageAdapter` is responsible for maintaining connections to trading systems, detecting disconnections, and handling reconnection attempts.

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: Connect
    Connecting --> Connected: ConnectMessage(OK)
    Connecting --> Failed: Timeout/Error
    Connected --> Reconnecting: ConnectionLost
    Connected --> Disconnecting: Disconnect
    Reconnecting --> Connecting: ReconnectMessage
    Reconnecting --> Failed: Max attempts reached
    Disconnecting --> Disconnected: DisconnectMessage(OK)
    Failed --> [*]
```

**Diagram: Connection State Machine**

Sources: [Algo/HeartbeatMessageAdapter.cs:59-102](), [Algo/HeartbeatMessageAdapter.cs:344-447]()

### Reconnection Settings

The `HeartbeatMessageAdapter` uses a `ReConnectionSettings` object to control its behavior:

| Setting | Description |
|---------|-------------|
| `Interval` | Time between reconnection attempts |
| `AttemptCount` | Maximum number of reconnection attempts |
| `TimeOutInterval` | Timeout for connection/disconnection attempts |
| `WorkingTime` | Schedule during which reconnection attempts are allowed |

Sources: [Algo/HeartbeatMessageAdapter.cs:30-40](), [Algo/HeartbeatMessageAdapter.cs:394-426]()

### Offline Mode

The `OfflineMessageAdapter` complements the connection management by queuing messages when the connection is offline:

1. When connection is lost, messages are stored in the `_suspendedIn` queue
2. When connection is restored, messages are processed from the queue
3. Different message types can specify how they should be handled when offline via the `OfflineMode` property

Sources: [Algo/OfflineMessageAdapter.cs:14-16](), [Algo/OfflineMessageAdapter.cs:166-187](), [Algo/OfflineMessageAdapter.cs:308-323]()

## Order Book Processing

Order books (market depth) are a critical component of market data. StockSharp provides several adapters for building and processing order books:

### Building Order Books from Different Sources

```mermaid
flowchart TD
    subgraph "Order Book Sources"
        OrderLog["Order Log Data"]
        Level1["Level 1 Data<br>(BestBid/BestAsk)"]
        Incremental["Incremental Updates"]
        FullSnapshot["Full Snapshots"]
    end
    
    subgraph "Processing Adapters"
        OrderLogAdapter["OrderLogMessageAdapter"]
        Level1Adapter["Level1DepthBuilderAdapter"]
        IncrementAdapter["OrderBookIncrementMessageAdapter"]
        TruncateAdapter["OrderBookTruncateMessageAdapter"]
    end
    
    subgraph "Order Book Builders"
        OLBuilder["OrderLogMarketDepthBuilder"]
        IncrBuilder["OrderBookIncrementBuilder"]
    end
    
    OrderBook["Final Order Book<br>(QuoteChangeMessage)"]
    
    OrderLog --> OrderLogAdapter
    Level1 --> Level1Adapter
    Incremental --> IncrementAdapter
    FullSnapshot --> TruncateAdapter
    
    OrderLogAdapter --> OLBuilder
    IncrementAdapter --> IncrBuilder
    
    OLBuilder --> OrderBook
    IncrBuilder --> OrderBook
    Level1Adapter --> OrderBook
    TruncateAdapter --> OrderBook
    
    classDef emphasis fill:#f9f9f9,stroke:#333,stroke-width:2px
    class OrderBook emphasis
```

**Diagram: Order Book Processing**

Sources: [Algo/OrderLogMessageAdapter.cs](), [Algo/Level1DepthBuilderAdapter.cs](), [Algo/OrderBookIncrementMessageAdapter.cs](), [Algo/OrderBookTruncateMessageAdapter.cs](), [Messages/IOrderLogMarketDepthBuilder.cs]()

### Order Book Structure

Order books are represented using the `QuoteChangeMessage` class, which contains:

```mermaid
classDiagram
    class QuoteChangeMessage {
        +SecurityId: SecurityId
        +ServerTime: DateTimeOffset
        +Bids: QuoteChange[]
        +Asks: QuoteChange[]
        +State: QuoteChangeStates?
        +IsFiltered: bool
        +BuildFrom: DataType
    }
    
    class QuoteChange {
        +Price: decimal
        +Volume: decimal
        +OrdersCount: int?
        +Action: QuoteChangeActions?
        +StartPosition: int?
        +EndPosition: int?
        +Condition: QuoteConditions
    }
    
    QuoteChangeMessage "1" *-- "many" QuoteChange : contains
```

**Diagram: Order Book Data Model**

Sources: [Messages/QuoteChangeMessage.cs](), [Messages/QuoteChange.cs]()

## Common Message Types

StockSharp uses various message types for communication between the client and trading systems:

| Category | Message Types | Purpose |
|----------|--------------|---------|
| **Connection** | Connect, Disconnect, ConnectionLost, ConnectionRestored | Manage connection state |
| **Subscription** | MarketData, SubscriptionResponse, SubscriptionOnline, SubscriptionFinished | Manage market data subscriptions |
| **Market Data** | Level1Change, QuoteChange, Execution (trades) | Deliver market data to client |
| **Trading** | OrderRegister, OrderCancel, OrderReplace, Execution (transactions) | Send trading commands and receive confirmations |
| **Service** | Reset, Time, ProcessSuspended | System control messages |

Sources: [Algo/ExtendedMessageTypes.cs](), [Messages/QuoteChangeMessage.cs]()

## Extending the Market Connectivity System

StockSharp's market connectivity system is designed to be extensible. New adapters can be added to the chain to provide additional functionality or support for new trading systems.

To create a new message adapter:

1. Inherit from `MessageAdapterWrapper` or implement `IMessageAdapter`
2. Override `OnSendInMessage` to handle incoming messages
3. Override `OnInnerAdapterNewOutMessage` to handle outgoing messages
4. Implement `Clone` method to create copies of the adapter

Sources: [Algo/SubscriptionMessageAdapter.cs:435-446](), [Algo/PartialDownloadMessageAdapter.cs:576-583](), [Algo/HeartbeatMessageAdapter.cs:466-474]()

## Integration with Other Systems

The market connectivity system integrates with other components of StockSharp:

1. **Data Management**: Market data can be stored and retrieved using the Storage system
2. **Trading System**: Order and execution messages flow between the client and trading systems
3. **Strategy Framework**: Trading strategies subscribe to market data and send trading commands

For more details on these integrations, see [Data Management](#4) and [Trading System](#5).

---

