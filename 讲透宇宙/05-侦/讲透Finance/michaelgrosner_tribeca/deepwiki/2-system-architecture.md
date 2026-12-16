<!-- source: DeepWiki mcp.deepwiki.com · repo michaelgrosner/tribeca · page 2 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/admin/shared_directives.ts](src/admin/shared_directives.ts)
- [src/common/messaging.ts](src/common/messaging.ts)
- [src/common/models.ts](src/common/models.ts)
- [src/service/main.ts](src/service/main.ts)

</details>



This document provides a high-level overview of the Tribeca system architecture, outlining the core components and their interactions within the cryptocurrency market making bot. It covers the fundamental structure, communication patterns, data flow, and integration points that form the backbone of the trading system.

For details about specific components, please refer to the corresponding child pages: [Core Trading Service](#2.1), [Data Models](#2.2), and [Messaging Infrastructure](#2.3).

## High-Level Architecture Overview

Tribeca is designed as a modular system with clear separation of concerns between components. The architecture follows a message-based approach where independent modules communicate through a publish-subscribe messaging system.

### Overall System Architecture

```mermaid
graph TD
    subgraph "Frontend"
        Admin["Admin UI (Angular)"]
        WebUI["Web UI (Port 3000)"]
    end
    
    subgraph "Backend"
        Main["TradingService (main.ts)"]
        QE["QuotingEngine"]
        FV["FairValueEngine"]
        Broker["ExchangeBroker"]
        Safety["SafetyCalculator"]
        TBP["TargetBasePositionManager"]
    end
    
    subgraph "Exchange Integration"
        EG["Exchange Gateways"]
        Coinbase["CoinbaseGateway"]
        HitBtc["HitBtcGateway"]
        OkCoin["OkCoinGateway"]
        Bitfinex["BitfinexGateway"]
        NullGw["NullGateway (Test)"]
    end
    
    subgraph "Persistence & Communication"
        MongoDB["MongoDB"]
        Messaging["Messaging System"]
        Socket["Socket.IO"]
    end
    
    Admin <--> WebUI
    WebUI <--> Socket
    Socket <--> Messaging
    Messaging <--> Main
    
    Main --> QE
    Main --> FV
    Main --> Broker
    Main --> Safety
    Main --> TBP
    
    QE --> Broker
    FV --> QE
    
    Broker --> EG
    EG --> Coinbase
    EG --> HitBtc
    EG --> OkCoin
    EG --> Bitfinex
    EG --> NullGw
    
    Broker <--> MongoDB
    Main <--> MongoDB
```

Sources: [src/service/main.ts:245-396]()

## Core Components

The system consists of several key components that work together to implement market making strategies:

### Trading Service (main.ts)

The Trading Service acts as the central coordinator for the entire system. It initializes all components, establishes connections to exchanges, and manages the lifecycle of the application. The service is responsible for:

1. Setting up the web server and Socket.IO for frontend communication
2. Initializing brokers and gateways
3. Configuring the quoting engine and fair value calculator
4. Managing persistence through MongoDB
5. Coordinating the messaging system

Sources: [src/service/main.ts:64-104](), [src/service/main.ts:245-396]()

### Broker System

The Broker System provides an abstraction layer between the trading logic and external exchanges. It consists of three main components:

```mermaid
classDiagram
    class ExchangeBroker {
        +exchange: Exchange
        +pair: CurrencyPair
        +ConnectChanged: EventEmitter
        +connectStatus: ConnectivityStatus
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
    
    ExchangeBroker --> MarketDataBroker
    ExchangeBroker --> OrderBroker
    ExchangeBroker --> PositionBroker
```

Sources: [src/service/main.ts:314-327]()

### Quoting Engine

The Quoting Engine is responsible for generating quotes based on market conditions, fair value calculations, and trading parameters. It implements various quoting strategies (e.g., mid-market, top-join, depth) and is configurable through the QuotingParameters object.

Sources: [src/service/main.ts:360-362]()

### Fair Value Engine

The Fair Value Engine calculates the fair value of the traded currency pair, which serves as the basis for generating quotes. It supports different fair value models (BBO, weighted BBO) and takes into account market filtration.

Sources: [src/service/main.ts:339]()

## Data Flow Architecture

The following diagram illustrates how data flows through the trading system:

```mermaid
flowchart TD
    subgraph "Market Data Flow"
        MDG["Exchange Market Data Gateway"] -->|"Raw market data"| MDB["MarketDataBroker"]
        MDB -->|"Filtered market data"| FVE["FairValueEngine"]
        FVE -->|"Fair value"| QE["QuotingEngine"]
        MDB -->|"Market depth"| MF["MarketFiltration"]
        MF -->|"Filtered market"| QE
        EWMA["EWMA Calculator"] -->|"Statistical data"| QE
        QP["QuotingParameters"] -->|"Config parameters"| QE
        TBP["TargetBasePositionManager"] -->|"Position targets"| QE
        QE -->|"Generate quote"| Q["Quoter"]
        Q -->|"Send order"| OB["OrderBroker"]
        OB -->|"Execute order"| OEG["OrderEntryGateway"]
        OEG -->|"Order status"| OB
        OB -->|"Trade execution"| PB["PositionBroker"]
        PG["PositionGateway"] -->|"Position updates"| PB
    end
```

Sources: [src/service/main.ts:313-366]()

## Messaging Infrastructure

The Tribeca system uses a publish-subscribe messaging system to facilitate communication between components. This design allows for loose coupling and enhances modularity.

### Messaging System Overview

```mermaid
graph LR
    subgraph "Publishers"
        P1["FairValueEngine"]
        P2["QuotingEngine"]
        P3["OrderBroker"]
        P4["PositionBroker"]
    end
    
    subgraph "Topics"
        T1["FairValue"]
        T2["Quote"]
        T3["OrderStatusReports"]
        T4["Position"]
        T5["MarketData"]
    end
    
    subgraph "Subscribers"
        S1["Frontend UI"]
        S2["QuotingEngine"]
        S3["SafetyCalculator"]
    end
    
    P1 -->|"publish"| T1
    P2 -->|"publish"| T2
    P3 -->|"publish"| T3
    P4 -->|"publish"| T4
    
    T1 -->|"subscribe"| S1
    T1 -->|"subscribe"| S2
    T2 -->|"subscribe"| S1
    T3 -->|"subscribe"| S1
    T3 -->|"subscribe"| S3
    T4 -->|"subscribe"| S1
    T5 -->|"subscribe"| S2
```

The messaging system is implemented with the following components:

1. **Publishers**: Components that emit messages on specific topics
2. **Subscribers**: Components that listen for messages on specific topics
3. **Topics**: Named channels for message distribution
4. **Receivers**: Components that handle incoming messages from external sources (like UI)

Sources: [src/common/messaging.ts:11-231](), [src/service/main.ts:288-312]()

### Key Message Topics

| Topic Name | Description | Published By | Subscribed By |
|------------|-------------|--------------|---------------|
| FairValue | Current fair value calculations | FairValueEngine | QuotingEngine, UI |
| Quote | Generated price quotes | QuotingEngine | QuoteSender, UI |
| OrderStatusReports | Status updates for orders | OrderBroker | UI, SafetyCalculator |
| Trades | Executed trades | OrderBroker | UI |
| MarketTrade | Market trades from exchange | MarketTradeBroker | UI |
| Position | Current position information | PositionBroker | UI, TargetBasePositionManager |
| TargetBasePosition | Target position calculations | TargetBasePositionManager | UI, QuotingEngine |
| TradeSafetyValue | Safety metrics | SafetyCalculator | UI, QuotingEngine |
| QuotingParametersChange | Parameter updates | UI | QuotingParametersRepository |
| ActiveChange | Enable/disable trading | UI | ActiveRepository |

Sources: [src/common/messaging.ts:233-256](), [src/service/main.ts:288-312]()

## System Initialization Process

The system initialization sequence in `main.ts` follows these steps:

```mermaid
sequenceDiagram
    participant Main as TradingService
    participant DB as MongoDB
    participant Gateway as ExchangeGateway
    participant Brokers as Broker System
    participant QE as QuotingEngine
    participant FVE as FairValueEngine
    
    Main->>DB: Initialize persistence
    Main->>+Gateway: Connect to exchange
    Gateway-->>-Main: Connection established
    Main->>+Brokers: Initialize brokers
    Brokers-->>-Main: Brokers ready
    Main->>+FVE: Initialize fair value engine
    FVE-->>-Main: FVE ready
    Main->>+QE: Initialize quoting engine
    QE-->>-Main: QE ready
    Main->>Main: Register message handlers
    Main->>Main: Start trading system
```

Sources: [src/service/main.ts:245-366]()

## Exchange Integration Architecture

Tribeca supports multiple cryptocurrency exchanges through a common gateway interface. 

```mermaid
classDiagram
    class IExchangeDetailsGateway {
        +name: string
        +makeFee(): number
        +takeFee(): number
        +exchange(): Exchange
        +supportedCurrencyPairs(): CurrencyPair[]
    }
    
    class IMarketDataGateway {
        +MarketData: EventEmitter
        +ConnectChanged: EventEmitter
    }
    
    class IOrderEntryGateway {
        +sendOrder()
        +cancelOrder()
        +replaceOrder()
        +OrderUpdate: EventEmitter
    }
    
    class IPositionGateway {
        +PositionUpdate: EventEmitter
    }
    
    class CombinedGateway {
        +md: IMarketDataGateway
        +oe: IOrderEntryGateway
        +pg: IPositionGateway
        +base: IExchangeDetailsGateway
    }
    
    IExchangeDetailsGateway <|-- CombinedGateway
    IMarketDataGateway <|-- CombinedGateway
    IOrderEntryGateway <|-- CombinedGateway
    IPositionGateway <|-- CombinedGateway
    
    CombinedGateway <|-- CoinbaseGateway
    CombinedGateway <|-- HitBtcGateway
    CombinedGateway <|-- OkCoinGateway
    CombinedGateway <|-- BitfinexGateway
    CombinedGateway <|-- NullGateway
```

The system determines which exchange implementation to use based on configuration:

```typescript
const getExch = (orderCache: Broker.OrderStateCache): Promise<Interfaces.CombinedGateway> => {
    switch (exchange) {
        case Models.Exchange.HitBtc: return HitBtc.createHitBtc(config, pair);
        case Models.Exchange.Coinbase: return Coinbase.createCoinbase(config, orderCache, timeProvider, pair);
        case Models.Exchange.OkCoin: return OkCoin.createOkCoin(config, pair);
        case Models.Exchange.Null: return NullGw.createNullGateway(config, pair);
        case Models.Exchange.Bitfinex: return Bitfinex.createBitfinex(timeProvider, config, pair);
        default: throw new Error("no gateway provided for exchange " + exchange);
    }
};
```

Sources: [src/service/main.ts:174-197]()

## Web Administration Interface

The system includes a web-based administration interface for monitoring and controlling the trading system. The interface is built with Angular and communicates with the backend through Socket.IO.

```mermaid
graph TD
    subgraph "Admin UI Architecture"
        UI["Angular UI"]
        Socket["Socket.IO Client"]
        SharedDirectives["Shared Directives"]
        Subscribers["Subscribers"]
        Publishers["Publishers"]
    end
    
    UI --> Socket
    UI --> SharedDirectives
    SharedDirectives --> Subscribers
    Socket --> Subscribers
    Socket --> Publishers
    
    subgraph "Backend Communication"
        Server["HTTP Server"]
        SocketServer["Socket.IO Server"]
        Express["Express App"]
    end
    
    Socket <--> SocketServer
    SocketServer <--> Server
    Express --> Server
```

Sources: [src/admin/shared_directives.ts:54-94](), [src/service/main.ts:156-172]()

## Configuration and Environment Setup

The system uses a configuration provider to manage settings, which can be specified through environment variables. The main trading pair and exchange are configured at startup:

```typescript
const config = new Config.ConfigProvider();
const pair = ParseCurrencyPair(config.GetString("TradedPair"));
const exchange = getExchange();
```

For testing purposes, the system also supports a backtest mode that simulates trading on historical data.

Sources: [src/service/main.ts:71-114](), [src/service/main.ts:367-387]()

## Error Handling and Graceful Shutdown

Tribeca includes error handling mechanisms to manage exceptions and ensure graceful shutdown:

```typescript
process.on("uncaughtException", err => {
    mainLog.error(err, "Unhandled exception!");
    performExit();
});

process.on("unhandledRejection", (reason, p) => {
    mainLog.error(reason, "Unhandled promise rejection!", p);
    performExit();
});

process.on("SIGINT", () => {
    mainLog.info("Handling SIGINT");
    performExit();
});
```

The exit process ensures that open orders are canceled before shutdown.

Sources: [src/service/main.ts:73-102](), [src/service/main.ts:389-395]()

---

