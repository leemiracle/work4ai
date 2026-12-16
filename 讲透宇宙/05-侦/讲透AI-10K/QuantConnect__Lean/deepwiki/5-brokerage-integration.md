<!-- source: DeepWiki mcp.deepwiki.com · repo QuantConnect/Lean · page 5 Brokerage Integration · fetched 2026-11-19 -->

# Brokerage Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Brokerages/Brokerage.cs](Brokerages/Brokerage.cs)
- [Common/Brokerages/BloombergFixBrokerageModel.cs](Common/Brokerages/BloombergFixBrokerageModel.cs)
- [Common/Brokerages/BrokerageExtensions.cs](Common/Brokerages/BrokerageExtensions.cs)
- [Common/Brokerages/QuantBridgeBrokerageModel.cs](Common/Brokerages/QuantBridgeBrokerageModel.cs)
- [Common/Brokerages/TerminalLinkBrokerageModel.cs](Common/Brokerages/TerminalLinkBrokerageModel.cs)
- [Common/Interfaces/IBrokerage.cs](Common/Interfaces/IBrokerage.cs)
- [Common/Interfaces/IBrokerageCashSynchronizer.cs](Common/Interfaces/IBrokerageCashSynchronizer.cs)
- [Common/Orders/BloombergFixOrderProperties.cs](Common/Orders/BloombergFixOrderProperties.cs)
- [Common/Orders/FixOrderProperites.cs](Common/Orders/FixOrderProperites.cs)
- [Common/Orders/FixOrderProperties.cs](Common/Orders/FixOrderProperties.cs)
- [Common/Orders/QuantBridgeOrderProperties.cs](Common/Orders/QuantBridgeOrderProperties.cs)
- [Common/Orders/TerminalLinkOrderProperties.cs](Common/Orders/TerminalLinkOrderProperties.cs)
- [Common/Orders/TradingTechnologiesOrderProperties.cs](Common/Orders/TradingTechnologiesOrderProperties.cs)
- [Engine/TransactionHandlers/BrokerageTransactionHandler.cs](Engine/TransactionHandlers/BrokerageTransactionHandler.cs)
- [Tests/Algorithm/AlgorithmLiveTradingTests.cs](Tests/Algorithm/AlgorithmLiveTradingTests.cs)
- [Tests/Common/Brokerages/BloombergFixBrokerageModelTests.cs](Tests/Common/Brokerages/BloombergFixBrokerageModelTests.cs)
- [Tests/Common/Brokerages/BrokerageModelTests.cs](Tests/Common/Brokerages/BrokerageModelTests.cs)
- [Tests/Common/Brokerages/QuantBridgeBrokerageModelTests.cs](Tests/Common/Brokerages/QuantBridgeBrokerageModelTests.cs)
- [Tests/Common/Orders/FixOrderPropertiesTests.cs](Tests/Common/Orders/FixOrderPropertiesTests.cs)
- [Tests/Common/Orders/QuantBridgeOrderPropertiesTests.cs](Tests/Common/Orders/QuantBridgeOrderPropertiesTests.cs)
- [Tests/Engine/BrokerageTransactionHandlerTests/BrokerageTransactionHandlerTests.cs](Tests/Engine/BrokerageTransactionHandlerTests/BrokerageTransactionHandlerTests.cs)

</details>



## Purpose and Scope

This document describes the brokerage integration layer in LEAN, which provides a unified interface for connecting algorithms to both real brokerages (for live trading) and simulated brokerages (for backtesting). The brokerage integration layer handles order placement, execution, cash synchronization, and position management.

For details on specific brokerage implementations, see [Brokerage Architecture](#5.1). For order processing and transaction handling, see [Transaction Handling](#5.2). For fee calculation and order fill simulation, see [Fee, Fill and Slippage Models](#5.3).

The brokerage integration layer sits between the algorithm and the execution environment, ensuring that algorithms can run identically in both backtesting and live trading with minimal configuration changes.

---

## Core Architecture

### IBrokerage Interface

The `IBrokerage` interface defines the contract that all brokerage implementations must fulfill [Common/Interfaces/IBrokerage.cs:26-30](). It provides methods for:
- Connection management (`Connect()`, `Disconnect()`, `IsConnected`) [Common/Interfaces/IBrokerage.cs:86-137]()
- Order operations (`PlaceOrder()`, `UpdateOrder()`, `CancelOrder()`, `GetOpenOrders()`) [Common/Interfaces/IBrokerage.cs:91-127]()
- Account data (`GetAccountHoldings()`, `GetCashBalance()`) [Common/Interfaces/IBrokerage.cs:96-106]()
- Event notifications (order status changes, account updates, option assignments) [Common/Interfaces/IBrokerage.cs:33-79]()

**Brokerage Class Hierarchy**
```mermaid
graph TB
    subgraph "IBrokerage Interface"
        IBrokerage["IBrokerage<br/>(Interface)"]
    end
    
    subgraph "Base Implementation"
        Brokerage["Brokerage<br/>(Abstract Base Class)"]
    end
    
    subgraph "Backtesting"
        BacktestingBrokerage["BacktestingBrokerage"]
        BacktestingBrokerageFactory["BacktestingBrokerageFactory"]
    end
    
    subgraph "Live Trading"
        LiveBrokerages["Live Brokerage Implementations<br/>(IB, GDAX, Oanda, etc.)"]
        BrokerageFactories["IBrokerageFactory Implementations"]
    end
    
    subgraph "Transaction Layer"
        BrokerageTransactionHandler["BrokerageTransactionHandler"]
    end
    
    subgraph "Setup Layer"
        BrokerageSetupHandler["BrokerageSetupHandler<br/>(Live Trading)"]
        BacktestingSetupHandler["BacktestingSetupHandler<br/>(Backtesting)"]
    end
    
    IBrokerage --> Brokerage
    Brokerage --> BacktestingBrokerage
    Brokerage --> LiveBrokerages
    
    BacktestingBrokerageFactory -.creates.-> BacktestingBrokerage
    BrokerageFactories -.creates.-> LiveBrokerages
    
    BrokerageTransactionHandler --> IBrokerage
```

**Sources**: [Brokerages/Brokerage.cs:39-150](), [Common/Interfaces/IBrokerage.cs:26-161](), [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-54]()

### Event-Driven Architecture

The brokerage layer uses an event-driven architecture to communicate state changes back to the engine:

| Event | Purpose | Handler |
|-------|---------|---------|
| `OrdersStatusChanged` | Notifies when order status changes (filled, cancelled, etc.) | `BrokerageTransactionHandler.HandleOrderEvents()` [Brokerages/Brokerage.cs:61]() |
| `AccountChanged` | Notifies of cash balance or position changes | `BrokerageTransactionHandler.HandleAccountChanged()` [Brokerages/Brokerage.cs:94]() |
| `OptionPositionAssigned` | Notifies of option assignment | `BrokerageTransactionHandler.HandlePositionAssigned()` [Brokerages/Brokerage.cs:74]() |
| `OptionNotification` | Notifies of option position changes | `BrokerageTransactionHandler.HandleOptionNotification()` [Brokerages/Brokerage.cs:79]() |
| `OrderIdChanged` | Notifies when brokerage order ID changes | `BrokerageTransactionHandler.HandlerBrokerageOrderIdChangedEvent()` [Brokerages/Brokerage.cs:56]() |
| `OrderUpdated` | Notifies of order parameter updates (e.g., trailing stop price) | `BrokerageTransactionHandler.HandleOrderUpdated()` [Brokerages/Brokerage.cs:69]() |
| `NewBrokerageOrderNotification` | Notifies of externally placed orders | `BrokerageTransactionHandler.HandleNewBrokerageSideOrder()` [Brokerages/Brokerage.cs:84]() |
| `DelistingNotification` | Notifies of security delistings | `BrokerageTransactionHandler.HandleDelistingNotification()` [Brokerages/Brokerage.cs:89]() |
| `Message` | General brokerage messages (errors, warnings) | Algorithm's `IBrokerageMessageHandler` [Brokerages/Brokerage.cs:99]() |

**Sources**: [Brokerages/Brokerage.cs:56-99](), [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-126]()

---

## Backtesting vs Live Trading

### Brokerage Initialization Flow

```mermaid
sequenceDiagram
    participant Setup as ISetupHandler
    participant Factory as IBrokerageFactory
    participant Brokerage as IBrokerage
    participant Algorithm as IAlgorithm
    participant TransHandler as BrokerageTransactionHandler
    
    Note over Setup: CreateBrokerage() called
    
    alt Backtesting
        Setup->>Factory: BacktestingBrokerageFactory
        Factory->>Brokerage: new BacktestingBrokerage(algorithm)
        Note over Brokerage: Always connected<br/>Simulates fills<br/>No real broker interaction
    else Live Trading
        Setup->>Factory: Resolve from Composer<br/>based on job.Brokerage
        Factory->>Brokerage: CreateBrokerage(liveJob, algorithm)
        Brokerage->>Brokerage: Connect()
        Note over Brokerage: Real broker connection<br/>Load cash & holdings<br/>Sync account state
        Brokerage->>Algorithm: GetCashBalance()
        Brokerage->>Algorithm: GetAccountHoldings()
        Brokerage->>Algorithm: GetOpenOrders()
    end
    
    Setup->>TransHandler: Initialize(algorithm, brokerage, resultHandler)
    TransHandler->>Brokerage: Subscribe to events<br/>(OrdersStatusChanged, AccountChanged, etc.)
```

**Sources**: [Brokerages/Brokerage.cs:39-150](), [Common/Interfaces/IBrokerage.cs:26-161](), [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-126]()

### BacktestingBrokerage Characteristics

The `BacktestingBrokerage` class simulates a brokerage for backtesting:

- **Always Connected**: The `IsConnected` property always returns `true`.
- **Local Order Management**: Maintains active orders and processes scans for simulation fills.
- **Account State**: Retrieves account holdings and cash balance directly from the algorithm's portfolio.
- **Order Placement**: Fires initial submission notifications upon placing valid orders.

**Sources**: [Brokerages/Brokerage.cs:39-150](), [Common/Interfaces/IBrokerage.cs:26-161]()

---

## Transaction Handler Integration

### BrokerageTransactionHandler Overview

The `BrokerageTransactionHandler` serves as the intermediary between the algorithm and the brokerage, managing order lifecycle and concurrent processing [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-44]().

**Transaction Entity Mapping**
```mermaid
graph TB
    subgraph "Algorithm Layer"
        Algorithm["QCAlgorithm"]
        Transactions["SecurityTransactionManager"]
    end
    
    subgraph "Transaction Handler"
        BTH["BrokerageTransactionHandler"]
        ProcessingThreads["OrderRequestProcessingPool"]
        
        CompleteOrders["_completeOrders<br/>ConcurrentDictionary&lt;int, Order&gt;"]
        OpenOrders["_openOrders<br/>ConcurrentDictionary&lt;int, OpenOrderState&gt;"]
        OrderTickets["_completeOrderTickets<br/>ConcurrentDictionary&lt;int, OrderTicket&gt;"]
    end
    
    subgraph "Brokerage Layer"
        Brokerage["IBrokerage"]
    end
    
    Algorithm --> Transactions
    Transactions --> BTH
    BTH --> ProcessingThreads
    ProcessingThreads --> Brokerage
    
    BTH --> CompleteOrders
    BTH --> OpenOrders
    BTH --> OrderTickets
    
    Brokerage -.OrdersStatusChanged.-> BTH
    Brokerage -.AccountChanged.-> BTH
```

**Sources**: [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-152]()

### Order Processing Pipeline

The order processing pipeline handles requests via thread-safe queues to ensure orderly execution.

```mermaid
sequenceDiagram
    participant Algo as QCAlgorithm
    participant Handler as BrokerageTransactionHandler
    participant Thread as OrderRequestProcessingPool
    participant Broker as IBrokerage
    
    Algo->>Handler: Process(SubmitOrderRequest)
    Handler->>Handler: Create OrderTicket
    
    alt Valid Order
        Handler->>Thread: Enqueue request
        Handler->>Algo: Return OrderTicket (Status: New)
        
        Thread->>Handler: HandleOrderRequest()
        Handler->>Broker: PlaceOrder(order)
        Broker-->>Handler: OrderEvent (Status: Submitted)
        Handler->>Algo: OnOrderEvent(submitted)
        
        Note over Broker: Order fills in market
        Broker-->>Handler: OrderEvent (Status: Filled)
        Handler->>Handler: Update order state
        Handler->>Algo: OnOrderEvent(filled)
    else Invalid Order
        Handler->>Algo: Return OrderTicket (Status: Invalid)
    end
```

**Sources**: [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-152]()

---

## Cash Synchronization

### Live Trading Cash Sync

The `Brokerage` base class and `BrokerageTransactionHandler` provide automatic cash synchronization for live trading:

**Cash Sync Logic**:
- **Daily Sync**: Typically scheduled around 7:45 AM New York time [Brokerages/Brokerage.cs:41-42]().
- **Fill Safety**: Tracks `_lastFillTimeTicks` to prevent synchronization collisions during heavy fill activity [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:69]().
- **Failure Handling**: Tracks `_failedCashSyncAttempts` to limit repetitive failed synchronization calls [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:71-72]().
- **Reentrance Guard**: Employs `_performCashSyncReentranceGuard` to avoid overlapping cash updates [Brokerages/Brokerage.cs:44]().

**Sources**: [Brokerages/Brokerage.cs:41-47](), [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:68-73]()

---

## Order State Management

### Order Lifecycle Collections

The `BrokerageTransactionHandler` maintains primary thread-safe collections for order tracking:

| Collection | Type | Purpose |
|------------|------|---------|
| `_completeOrders` | `ConcurrentDictionary<int, Order>` | Permanent storage for all processed orders [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:93]() |
| `_openOrders` | `ConcurrentDictionary<int, OpenOrderState>` | Tracks orders with active status (New, Submitted, PartiallyFilled, etc.) [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:99]() |
| `_completeOrderTickets` | `ConcurrentDictionary<int, OrderTicket>` | Holds tickets used by the algorithm to reference or modify/cancel orders [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:106]() |

**Sources**: [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:87-107]()

### Order Cleanup

The transaction handler monitors processed order counts using `_totalOrderCount` to keep track of overall processing metrics [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:58-59]().

---

## Key Classes and Interfaces

### Core Brokerage Types

| Type | Purpose | Location |
|------|---------|----------|
| `IBrokerage` | Interface defining standard brokerage methods and events | [Common/Interfaces/IBrokerage.cs:29-160]() |
| `Brokerage` | Abstract base class providing common logging and event invocation | [Brokerages/Brokerage.cs:39-40]() |

### Transaction Handler Types

| Type | Purpose | Location |
|------|---------|----------|
| `BrokerageTransactionHandler` | Manages order requests, threading queues, and order event lifecycles | [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-44]() |
| `OrderEvent` | Represents status changes, fills, or rejections of orders | [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:87]() |
| `OrderTicket` | Algorithm-facing reference handle for active order controls | [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:106]() |

**Sources**: [Common/Interfaces/IBrokerage.cs:29-160](), [Brokerages/Brokerage.cs:39-40](), [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:43-107]()

---

