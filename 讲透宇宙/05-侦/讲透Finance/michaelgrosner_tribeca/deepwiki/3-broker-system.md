<!-- source: DeepWiki mcp.deepwiki.com · repo michaelgrosner/tribeca · page 3 Broker System · fetched 2026-11-12 -->

# Broker System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/active-state.ts](src/service/active-state.ts)
- [src/service/broker.ts](src/service/broker.ts)
- [src/service/market-filtration.ts](src/service/market-filtration.ts)
- [src/service/quoting-parameters.ts](src/service/quoting-parameters.ts)
- [src/service/statistics.ts](src/service/statistics.ts)

</details>



The Broker System serves as the intermediary layer between Tribeca's trading logic and external cryptocurrency exchanges. It handles three core responsibilities:

1. **Market Data Handling**: Processing order book data from exchanges
2. **Order Management**: Submitting, tracking, and canceling orders
3. **Position Management**: Monitoring and calculating currency balances

This component abstracts exchange-specific implementations and provides a consistent interface for the trading engine. For details about specific exchange integrations, see [Exchange Integration](#5).

## Architecture Overview

The Broker System consists of four main components working together to interface with cryptocurrency exchanges:

```mermaid
classDiagram
    class ExchangeBroker {
        +ConnectChanged: EventEmitter
        +exchange(): Exchange
        +connectStatus: ConnectivityStatus
        +pair: CurrencyPair
        +minTickIncrement: number
    }
    
    class MarketDataBroker {
        +MarketData: EventEmitter
        +currentBook: Market
    }
    
    class OrderBroker {
        +OrderUpdate: EventEmitter
        +Trade: EventEmitter
        +sendOrder()
        +cancelOrder()
        +cancelOpenOrders()
    }
    
    class PositionBroker {
        +NewReport: EventEmitter
        +latestReport: PositionReport
        +getPosition()
    }
    
    class OrderStateCache {
        +allOrders: Map<string, OrderStatusReport>
        +exchIdsToClientIds: Map<string, string>
    }
    
    ExchangeBroker --> MarketDataBroker: "provides gateway to"
    ExchangeBroker --> OrderBroker: "provides gateway to"
    ExchangeBroker --> PositionBroker: "provides gateway to"
    OrderBroker --> OrderStateCache: "uses"
```

Sources: [src/service/broker.ts:457-530](), [src/service/broker.ts:22-55](), [src/service/broker.ts:62-395](), [src/service/broker.ts:397-455]()

## Combined Gateway Interface

At the core of the Broker System is a unified gateway interface that provides access to different exchange functionalities:

```mermaid
classDiagram
    class CombinedGateway {
        +md: IMarketDataGateway
        +oe: IOrderEntryGateway
        +pg: IPositionGateway
        +base: IExchangeDetailsGateway
    }
    
    class IMarketDataGateway {
        +MarketData: EventEmitter
        +ConnectChanged: EventEmitter
    }
    
    class IOrderEntryGateway {
        +OrderUpdate: EventEmitter
        +ConnectChanged: EventEmitter
        +sendOrder()
        +cancelOrder()
    }
    
    class IPositionGateway {
        +PositionUpdate: EventEmitter
    }
    
    class IExchangeDetailsGateway {
        +exchange(): Exchange
        +makeFee(): number
        +takeFee(): number
        +minTickIncrement: number
    }
    
    CombinedGateway --> IMarketDataGateway: "implements"
    CombinedGateway --> IOrderEntryGateway: "implements"
    CombinedGateway --> IPositionGateway: "implements"
    CombinedGateway --> IExchangeDetailsGateway: "implements"
```

Sources: [src/service/broker.ts:457-530]()

## Key Components

### ExchangeBroker

The ExchangeBroker ([src/service/broker.ts:457-530]()) serves as the central connection point to an exchange, managing:

- Connectivity status for both market data and order entry channels
- Access to exchange-specific details (fees, tick sizes)
- The trading pair configuration

Key methods and properties:
- `exchange()`: Returns the exchange identifier
- `connectStatus`: Current connectivity status
- `ConnectChanged`: Event emitter for connectivity status changes
- `pair`: The currency pair being traded
- `minTickIncrement`: Minimum price increment for the exchange

The ExchangeBroker monitors connectivity to both market data and order entry gateways, and calculates an overall connectivity status that is published to other components:

```typescript
public onConnect = (gwType: Models.GatewayType, cs: Models.ConnectivityStatus) => {
    // Update gateway-specific status
    if (gwType === Models.GatewayType.MarketData) {
        this.mdConnected = cs;
    }
    if (gwType === Models.GatewayType.OrderEntry) {
        this.oeConnected = cs;
    }

    // Calculate overall status
    const newStatus = this.mdConnected === Models.ConnectivityStatus.Connected && 
                     this.oeConnected === Models.ConnectivityStatus.Connected
        ? Models.ConnectivityStatus.Connected
        : Models.ConnectivityStatus.Disconnected;

    this._connectStatus = newStatus;
    this.ConnectChanged.trigger(newStatus);
    this._connectivityPublisher.publish(this.connectStatus);
};
```

Sources: [src/service/broker.ts:457-530]()

### MarketDataBroker

The MarketDataBroker ([src/service/broker.ts:22-55]()) processes and distributes market data by:

- Receiving order book data from the market data gateway
- Maintaining the latest market book in the `currentBook` property
- Triggering the `MarketData` event when new data arrives
- Persisting market data at regular intervals

```mermaid
flowchart TD
    subgraph "MarketDataBroker"
        MDG["Market Data Gateway"] -->|"Raw market data"| HMD["handleMarketData()"]
        HMD -->|"Sets"| CB["currentBook"]
        HMD -->|"Triggers event"| MDE["MarketData Event"]
        TI["Time Interval"] -->|"Every second"| PMD["Persist Market Data"]
        CB -->|"Current book"| PMD
    end

    MDE -->|"Notifies"| FVE["Fair Value Engine"]
    MDE -->|"Notifies"| QE["Quoting Engine"]
    PMD -->|"Stores"| DB["Database"]
```

The central method is `handleMarketData`, which processes incoming market data:

```typescript
private handleMarketData = (book: Models.Market) => {
    this._currentBook = book;
    this.MarketData.trigger(this.currentBook);
};
```

Sources: [src/service/broker.ts:22-55]()

### OrderBroker

The OrderBroker ([src/service/broker.ts:62-395]()) manages the full lifecycle of orders:

- Submitting new orders to exchanges
- Canceling existing orders
- Tracking order status updates
- Processing trade executions
- Maintaining an in-memory cache of order states
- Persisting order and trade information

Key methods:
- `sendOrder(order: SubmitNewOrder)`: Submits a new order
- `cancelOrder(cancel: OrderCancel)`: Cancels an existing order
- `cancelOpenOrders()`: Cancels all open orders
- `updateOrderState(osr: OrderStatusUpdate)`: Updates order state based on exchange feedback

```mermaid
flowchart TB
    subgraph "OrderBroker"
        SO["sendOrder()"] --> UOS["updateOrderState()"]
        CO["cancelOrder()"] --> UOS
        COO["cancelOpenOrders()"] --> CO
        OEG["OrderEntryGateway"] -->|"Order updates"| UOS
        UOS --> OSC["OrderStateCache"]
        UOS -->|"Triggers"| OUE["OrderUpdate Event"]
        UOS -->|"If executed"| TE["Trade Event"]
        UOS --> OP["Order Persistence"]
        UOS --> TP["Trade Persistence"]
    end
```

The OrderBroker maintains orders using an `OrderStateCache`, which maps order IDs to their status reports and exchange IDs to client IDs:

```typescript
export class OrderStateCache implements Interfaces.IOrderStateCache {
    public allOrders = new Map<string, Models.OrderStatusReport>();
    public exchIdsToClientIds = new Map<string, string>();
}
```

Sources: [src/service/broker.ts:62-395](), [src/service/broker.ts:57-60]()

### PositionBroker

The PositionBroker ([src/service/broker.ts:397-455]()) tracks and calculates positions across different currencies:

- Monitors currency balances via the position gateway
- Calculates position values based on current market prices
- Publishes consolidated position reports
- Persists position information

Key methods and properties:
- `getPosition(currency: Currency)`: Returns position for a specific currency
- `latestReport`: Latest consolidated position report
- `NewReport`: Event emitter for position updates

The `onPositionUpdate` method processes position updates from the gateway:

```typescript
private onPositionUpdate = (rpt: Models.CurrencyPosition) => {
    this._currencies[rpt.currency] = rpt;
    
    // Get base and quote positions
    const basePosition = this.getPosition(this._base.pair.base);
    const quotePosition = this.getPosition(this._base.pair.quote);
    
    // Calculate values using market prices
    // ...
    
    // Create and publish position report
    this._report = positionReport;
    this.NewReport.trigger(positionReport);
    this._positionPublisher.publish(positionReport);
    this._positionPersister.persist(positionReport);
};
```

Sources: [src/service/broker.ts:397-455]()

## Data Flow

The Broker System handles bidirectional data flow between the trading engine and exchanges:

```mermaid
sequenceDiagram
    participant Exchange as "Cryptocurrency Exchange"
    participant Gateways as "Exchange Gateways"
    participant Brokers as "Broker Components"
    participant Engine as "Trading Engine"
    
    Note over Exchange,Engine: "Market Data Flow"
    Exchange->>Gateways: "Raw market data"
    Gateways->>Brokers: "Processed market data"
    Brokers->>Engine: "MarketData event"
    
    Note over Exchange,Engine: "Order Flow"
    Engine->>Brokers: "Submit/cancel order request"
    Brokers->>Gateways: "Formatted order request"
    Gateways->>Exchange: "Execute order request"
    
    Note over Exchange,Engine: "Order Status Flow"
    Exchange->>Gateways: "Order status/execution"
    Gateways->>Brokers: "Order status update"
    Brokers->>Engine: "OrderUpdate/Trade event"
    
    Note over Exchange,Engine: "Position Flow"
    Exchange->>Gateways: "Account balance update"
    Gateways->>Brokers: "Position update"
    Brokers->>Engine: "NewReport event"
```

Sources: [src/service/broker.ts:22-55](), [src/service/broker.ts:62-395](), [src/service/broker.ts:397-455]()

## Integration with Trading Components

The Broker System integrates with several other components in Tribeca:

| Component | Integration Point | Purpose |
|-----------|-------------------|---------|
| Quoting Engine | MarketDataBroker, OrderBroker | Receives market data for quote calculation, submits orders |
| Fair Value Engine | MarketDataBroker | Uses market data to calculate fair values |
| Safety Calculator | PositionBroker | Uses position data to calculate risk metrics |
| Target Base Position Manager | PositionBroker | Uses position data to adjust target positions |
| Active State Manager | ExchangeBroker | Monitors connectivity status to control quoting activity |

```mermaid
graph TD
    subgraph "Broker System"
        EB["ExchangeBroker"]
        MDB["MarketDataBroker"]
        OB["OrderBroker"]
        PB["PositionBroker"]
    end
    
    subgraph "Trading Components"
        FVE["FairValueEngine"]
        QE["QuotingEngine"]
        SC["SafetyCalculator"]
        TBPM["TargetBasePositionManager"]
        ASM["ActiveStateManager"]
    end
    
    MDB -->|"Market data"| FVE
    MDB -->|"Market data"| QE
    FVE -->|"Fair value"| QE
    QE -->|"Order requests"| OB
    OB -->|"Order/trade events"| QE
    PB -->|"Position data"| SC
    PB -->|"Position data"| TBPM
    SC -->|"Safety values"| QE
    TBPM -->|"Target position"| QE
    EB -->|"Connectivity status"| ASM
    ASM -->|"Active state"| QE
```

Sources: [src/service/broker.ts:457-530](), [src/service/active-state.ts:15-67]()

## Messaging Infrastructure

The Broker System leverages a pub/sub messaging system for communication:

| Broker Component | Publishers | Subscribers |
|------------------|------------|-------------|
| ExchangeBroker | ConnectivityStatus | ActiveStateManager |
| MarketDataBroker | Market | FairValueEngine, QuotingEngine |
| OrderBroker | OrderStatusReport, Trade | QuotingEngine, UI |
| PositionBroker | PositionReport | SafetyCalculator, TargetBasePositionManager, UI |

Each broker component publishes events that other components can subscribe to, creating a loosely coupled architecture. For more details on the messaging system, see [Messaging Infrastructure](#2.3).

Sources: [src/service/broker.ts:22-55](), [src/service/broker.ts:62-395](), [src/service/broker.ts:397-455](), [src/service/broker.ts:457-530]()

---

