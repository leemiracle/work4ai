# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Gruntfile.js](Gruntfile.js)
- [README.md](README.md)
- [docs/web_ui_preview.png](docs/web_ui_preview.png)
- [npm-shrinkwrap.json](npm-shrinkwrap.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This page provides an introduction to Tribeca, a high-frequency cryptocurrency market making trading platform. It covers the system's purpose, architecture, key components, and basic workflow. For detailed information about specific subsystems, please refer to their respective documentation pages.

## What is Tribeca?

Tribeca is an open-source, low-latency cryptocurrency market making trading bot developed by Michael Grosner. The platform is designed to enable automated market making strategies across various cryptocurrency exchanges with sub-millisecond reaction times.

Market making involves continuously providing buy and sell quotes to the market, aiming to profit from the spread between bid and ask prices while managing inventory risk. For more detailed information about trading strategies, see [Quoting Engine](#4).

Sources: [package.json:1-5](), [README.md:5]()

## Key Features

- **High Performance**: Can react to market data by placing and canceling orders in under a millisecond on modern hardware
- **Web Administration Interface**: Full-featured interface for monitoring and controlling trading activity
- **Multiple Exchange Support**: Direct connectivity to several cryptocurrency exchanges including Coinbase, HitBTC, OKCoin, and Bitfinex
- **Backtesting Capabilities**: Test trading strategies on historical data
- **Configurable Trading Parameters**: Customizable settings for risk management and trading strategies
- **Real-time Monitoring**: Live updates of market data, orders, and positions

Sources: [README.md:5-7](), [README.md:52-59]()

## System Architecture Overview

Tribeca follows a modular architecture with clear separation between the frontend user interface, backend trading service, exchange integration, and data persistence layers.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Frontend"
        Admin["Admin UI (Angular)"]
        WebUI["Web UI (Port 3000)"]
    end
    
    subgraph "Backend"
        Main["Trading Service (main.ts)"]
        QE["Quoting Engine"]
        FV["Fair Value Engine"]
        Broker["Broker System"]
        Safety["Safety Calculator"]
        TBP["Target Base Position Manager"]
    end
    
    subgraph "Exchange Integration"
        EG["Exchange Gateways"]
        Coinbase["Coinbase Gateway"]
        HitBtc["HitBTC Gateway"]
        OkCoin["OkCoin Gateway"]
        Bitfinex["Bitfinex Gateway"]
        NullGw["Null Gateway (Test)"]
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

Sources: [package.json:1-75](), [README.md:5-9]()

## Key Components

### Trading Service (Main)
The core backend service that initializes and coordinates all system components. It handles the startup process, configuration loading, and coordination between various subsystems like the quoting engine, broker system, and exchange gateways.

### Quoting Engine
The heart of the trading system that generates and manages quotes (buy and sell orders). It uses market data and fair value calculations to determine optimal prices and sizes for orders according to configured parameters.

### Fair Value Engine
Calculates the current fair value of the traded asset based on market data. This serves as the foundation for the quoting engine's decision-making process.

### Broker System
Acts as an intermediary between the trading engine and exchanges. It consists of:
- **Market Data Broker**: Handles market data retrieval and processing
- **Order Broker**: Manages order submission, tracking, and updates
- **Position Broker**: Tracks and manages position information

For more details on the broker system, see [Broker System](#3).

### Exchange Integration
Provides standardized interfaces to interact with different cryptocurrency exchanges. Each exchange has its own gateway implementation that translates between the exchange's specific API and Tribeca's internal representation.

For more information about exchange integration, see [Exchange Integration](#5).

### Admin UI
Web-based user interface for configuring, monitoring, and controlling the trading system. It displays market data, order books, current positions, and allows adjustment of trading parameters.

For details about the web interface, see [Web Administration Interface](#6).

Sources: [README.md:115-120]()

## Data Flow

The following diagram illustrates how data flows through the Tribeca system, from market data ingestion to quote generation and order execution:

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

Sources: [README.md:52-65]()

## Messaging Architecture

Tribeca uses a publish-subscribe messaging system for communication between different components. This enables loose coupling and real-time updates between the backend systems and frontend UI.

```mermaid
graph LR
    subgraph "Message Topics"
        FV["FairValue"]
        Q["Quote"]
        OSR["OrderStatusReports"]
        T["Trades"]
        MT["MarketTrade"]
        P["Position"]
        TBP["TargetBasePosition"]
        TV["TradeSafetyValue"]
        QP["QuotingParametersChange"]
        AC["ActiveChange"]
    end
    
    subgraph "Publishers"
        FVE["FairValueEngine"] -->|"publishes to"| FV
        QE["QuotingEngine"] -->|"publishes to"| Q
        OB["OrderBroker"] -->|"publishes to"| OSR & T
        MTB["MarketTradeBroker"] -->|"publishes to"| MT
        PB["PositionBroker"] -->|"publishes to"| P
        TBPM["TargetBasePositionManager"] -->|"publishes to"| TBP
        SC["SafetyCalculator"] -->|"publishes to"| TV
    end
    
    subgraph "Subscribers"
        Admin["Admin UI"] -->|"subscribes to"| FV & Q & OSR & T & MT & P & TBP & TV
        Admin -->|"sends"| QP & AC
        Main["TradingService"] -->|"receives"| QP & AC
    end
```

For more information about the messaging system, see [Messaging Infrastructure](#2.3).

Sources: [README.md:115-120]()

## Broker System Architecture

The broker system serves as an intermediary layer between the trading engine and external exchanges, handling market data, order execution, and position management.

```mermaid
classDiagram
    class ExchangeBroker {
        +ConnectChanged: EventEmitter
        +exchange(): Exchange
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
    
    class CombinedGateway {
        +md: IMarketDataGateway
        +oe: IOrderEntryGateway
        +pg: IPositionGateway
        +base: IExchangeDetailsGateway
    }
    
    ExchangeBroker --> MarketDataBroker: provides gateways to
    ExchangeBroker --> OrderBroker: provides gateways to
    ExchangeBroker --> PositionBroker: provides gateway to
    
    MarketDataBroker --> CombinedGateway: uses market data gateway
    OrderBroker --> CombinedGateway: uses order entry gateway
    PositionBroker --> CombinedGateway: uses position gateway
```

For more details on the broker components, see [Broker System](#3).

Sources: [README.md:52-65]()

## Supported Exchanges

Tribeca supports direct integration with several cryptocurrency exchanges through its gateway architecture:

| Exchange | API Type | Environment Support |
|----------|----------|---------------------|
| Coinbase | WebSocket | Sandbox, Live |
| HitBTC | WebSocket + Socket.io | Dev, Prod |
| OKCoin | WebSocket | Production only |
| Bitfinex | REST | Production only |
| Null | In-memory (test) | All |

Each exchange gateway implements standardized interfaces for market data, order entry, and position management while handling exchange-specific details.

Sources: [README.md:52-65]()

## Supported Currency Pairs

Tribeca supports trading various cryptocurrency pairs, including:

| Base Currencies | Quote Currencies |
|-----------------|------------------|
| BTC, LTC, ETH, ZEC, DASH, XMR | USD, EUR, GBP, CNY |
| Multiple altcoins | BTC |

The specific pairs available depend on the exchange being used and its supported markets.

Sources: [README.md:73-105]()

## Deployment Options

Tribeca can be deployed in multiple ways:

### Docker Compose Installation
The recommended approach using containerized deployment with Docker Compose:
1. Install Docker Compose
2. Configure environment variables
3. Run `docker-compose up -d --build`

### Docker Installation
Manual Docker setup:
1. Install Docker
2. Set up MongoDB container
3. Configure environment variables
4. Build Tribeca image
5. Run the container

### Manual Installation
Traditional installation:
1. Install Node.js v7.8+, MongoDB v3+, TypeScript 2.2, Grunt
2. Clone the repository
3. Install dependencies and compile
4. Configure the application
5. Start the service

For detailed build and deployment instructions, see [Building and Deployment](#9).

Sources: [README.md:11-47](), [Dockerfile:1-15](), [Gruntfile.js:1-82]()

## Web Interface

The Tribeca web interface runs on port 3000 and provides a comprehensive administration UI for:
- Monitoring market data and orders
- Viewing positions and trade history
- Configuring trading parameters
- Starting and stopping trading activities

The UI is built with Angular and communicates with the backend via Socket.IO for real-time updates.

Sources: [README.md:115-120]()

## REST API

In addition to the web UI, Tribeca exposes a REST API that provides access to the same data:
- Market data: `/data/md`
- Order information
- Position data
- Trading metrics

This API allows integration with external systems or custom monitoring tools.

Sources: [README.md:122-124]()

---

# Page: System Architecture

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

# Page: Core Trading Service

# Core Trading Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/fair-value.ts](src/service/fair-value.ts)
- [src/service/main.ts](src/service/main.ts)
- [src/service/quoting-engine.ts](src/service/quoting-engine.ts)
- [src/service/utils.ts](src/service/utils.ts)

</details>



## Purpose and Scope

The Core Trading Service is the central coordination component of the Tribeca trading system. It initializes all system components, establishes communication channels between them, and manages the entire trading lifecycle from startup to shutdown. This module acts as the entry point for the application and orchestrates both live trading and backtesting modes.

This page focuses on the main service implementation, its initialization process, and how it coordinates system components. For information about the messaging infrastructure used for communication between components, see [Messaging Infrastructure](#2.3).

Sources: [src/service/main.ts:245-395]()

## Architecture Overview

The Core Trading Service follows a modular architecture pattern where specialized components handle different aspects of the trading process. The main service acts as the coordinator that initializes these components and establishes the connections between them.

```mermaid
flowchart TD
    subgraph "Core Trading Service"
        direction TB
        init["Initialization"]
        exchange["Exchange Selection"]
        messaging["Messaging Setup"]
        brokers["Broker Initialization"]
        engines["Trading Engines"]
        quoters["Quoting System"]
        safety["Safety Systems"]
        position["Position Management"]
        shutdown["Shutdown Handling"]
    end
    
    init --> exchange
    exchange --> messaging
    messaging --> brokers
    brokers --> engines
    engines --> quoters
    engines --> safety
    engines --> position
    init --> shutdown
    
    subgraph "External Systems"
        direction TB
        db[(MongoDB)]
        exchanges[("Exchange\nGateways")]
        ui["Admin UI"]
    end
    
    brokers <--> exchanges
    messaging <--> ui
    brokers <--> db
    position <--> db
    quoters <--> db
```

Sources: [src/service/main.ts:245-366]()

## Initialization Process

The Core Trading Service follows a specific initialization sequence to prepare the system for trading. This process differs slightly between live trading and backtesting modes.

```mermaid
sequenceDiagram
    participant Main as "main.ts (harness)"
    participant Config as "ConfigProvider"
    participant Setup as "Setup (live/backtest)"
    participant TradingSystem as "runTradingSystem"
    participant Components as "Trading Components"
    participant Gateway as "Exchange Gateway"
    
    Main->>Config: Load configuration
    Main->>+Setup: Determine mode (live/backtest)
    Setup->>-Main: Return simulation classes
    Main->>+TradingSystem: Initialize with simulation classes
    TradingSystem->>TradingSystem: Initialize persisters
    TradingSystem->>Gateway: Connect to exchange
    TradingSystem->>Components: Initialize brokers
    TradingSystem->>Components: Initialize engines
    TradingSystem->>Components: Initialize position managers
    TradingSystem->>Components: Initialize safety systems
    TradingSystem->>Components: Initialize quoters
    TradingSystem->>Components: Wire up event handlers
    TradingSystem->>-Main: Trading system ready
    
    alt Backtest Mode
        Main->>Gateway: Run backtest simulation
        Gateway->>Main: Return backtest results
    else Live Trading Mode
        Main->>Main: Handle exit signals
        Main->>TradingSystem: Monitor system
    end
```

Sources: [src/service/main.ts:410-451](), [src/service/main.ts:153-231](), [src/service/main.ts:120-151]()

### Environment Setup

The system can operate in two modes:
1. **Live Trading Mode**: Connects to real exchanges and processes real-time data
2. **Backtest Mode**: Uses historical data to simulate trading

The setup function (`liveTradingSetup` or `backTestSimulationSetup`) returns a `SimulationClasses` object that provides factories for creating the necessary components.

```typescript
interface SimulationClasses {
    exchange: Models.Exchange;
    startingActive: Models.SerializedQuotesActive;
    startingParameters: Models.QuotingParameters;
    timeProvider: Utils.ITimeProvider;
    getExch(orderCache: Broker.OrderStateCache): Promise<Interfaces.CombinedGateway>;
    getReceiver<T>(topic: string): Messaging.IReceive<T>;
    getPersister<T>(collectionName: string): Promise<Persister.ILoadAll<T>>;
    getRepository<T>(defValue: T, collectionName: string): Promise<Persister.ILoadLatest<T>>;
    getPublisher<T>(topic: string, persister?: Persister.ILoadAll<T>): Messaging.IPublish<T>;
}
```

Sources: [src/service/main.ts:233-243]()

## Core Components

The Core Trading Service initializes and coordinates the following key components:

| Component | Purpose | Initialization |
|-----------|---------|----------------|
| Exchange Broker | Provides interface to exchange | [main.ts:314]() |
| Order Broker | Manages order lifecycle | [main.ts:324-325]() |
| Market Data Broker | Processes market data | [main.ts:326]() |
| Position Broker | Tracks positions | [main.ts:327]() |
| Fair Value Engine | Calculates fair value | [main.ts:339]() |
| Quoting Engine | Generates quotes | [main.ts:360-361]() |
| Quote Sender | Sends quotes to exchange | [main.ts:362]() |
| Safety Calculator | Prevents excessive risk | [main.ts:332]() |
| Target Base Position Manager | Manages target position | [main.ts:359]() |
| Market Trade Broker | Processes market trades | [main.ts:364-365]() |

Sources: [src/service/main.ts:245-366]()

### Component Interactions

```mermaid
graph TD
    subgraph "Core Trading Service"
        direction LR
        TS["Trading Service\n(main.ts)"]
    end
    
    subgraph "Market Data Flow"
        MDB["MarketDataBroker"]
        FVE["FairValueEngine"]
        FILT["MarketFiltration"]
    end
    
    subgraph "Quoting System"
        QE["QuotingEngine"]
        QS["QuoteSender"]
        QTR["Quoter"]
    end
    
    subgraph "Order Management"
        OB["OrderBroker"]
        PB["PositionBroker"]
        SC["SafetyCalculator"]
    end
    
    subgraph "Position Management"
        TBP["TargetBasePositionManager"]
        PM["PositionManager"]
    end
    
    TS -->|initializes| MDB
    TS -->|initializes| OB
    TS -->|initializes| PB
    TS -->|initializes| FVE
    TS -->|initializes| QE
    TS -->|initializes| QS
    TS -->|initializes| SC
    TS -->|initializes| TBP
    
    MDB -->|market data| FILT
    FILT -->|filtered market| FVE
    FILT -->|filtered market| QE
    FVE -->|fair value| QE
    QE -->|quote| QS
    QS -->|send quote| QTR
    QTR -->|place order| OB
    PB -->|position| TBP
    PB -->|position| QE
    TBP -->|target position| QE
    SC -->|safety values| QE
    
    OB -->|execution| PB
```

Sources: [src/service/main.ts:314-366](), [src/service/quoting-engine.ts:52-76](), [src/service/fair-value.ts:46-56]()

## Messaging System

The Core Trading Service sets up a comprehensive messaging system to facilitate communication between components. It creates publishers for various topics and sets up event handlers to respond to messages.

```mermaid
graph LR
    subgraph "Publishers Setup"
        quoteP["Quote Publisher"]
        fvP["FairValue Publisher"]
        marketDataP["MarketData Publisher"]
        orderP["OrderStatus Publisher"]
        tradeP["Trade Publisher"]
        positionP["Position Publisher"]
        tbpP["TargetBasePosition Publisher"]
        safetyP["TradeSafety Publisher"]
    end
    
    subgraph "Receivers Setup"
        activeR["Active Change Receiver"]
        paramsR["QuotingParameters Receiver"]
        submitOrderR["SubmitNewOrder Receiver"]
        cancelOrderR["CancelOrder Receiver"]
        cancelAllR["CancelAllOrders Receiver"]
    end
    
    subgraph "Components"
        QE["QuotingEngine"]
        FVE["FairValueEngine"]
        OB["OrderBroker"]
        PB["PositionBroker"]
        TBP["TargetBasePositionManager"]
        SC["SafetyCalculator"]
    end
    
    QE -->|publishes to| quoteP
    FVE -->|publishes to| fvP
    OB -->|publishes to| orderP
    OB -->|publishes to| tradeP
    PB -->|publishes to| positionP
    TBP -->|publishes to| tbpP
    SC -->|publishes to| safetyP
    
    activeR -->|messages to| QE
    paramsR -->|messages to| QE
    paramsR -->|messages to| FVE
    submitOrderR -->|messages to| OB
    cancelOrderR -->|messages to| OB
    cancelAllR -->|messages to| OB
```

Sources: [src/service/main.ts:289-312]()

## Error Handling and Graceful Shutdown

The Core Trading Service implements robust error handling and graceful shutdown procedures to ensure the system can terminate properly without leaving open orders or corrupted state.

### Error Handling

- Unhandled exceptions are logged and trigger a graceful shutdown
- Unhandled promise rejections are caught and logged
- Event loop blocking is monitored to detect performance issues

Sources: [src/service/main.ts:85-93](), [src/service/main.ts:398-407]()

### Graceful Shutdown

When the service needs to shut down (either due to an error or user request), it:

1. Persists the current active state
2. Cancels all open orders
3. Completes any pending tasks within a timeout period
4. Exits the process

```mermaid
sequenceDiagram
    participant Process
    participant Main as "Main Service"
    participant Active as "Active Repository"
    participant Order as "Order Broker"
    participant DB as "Database"
    
    Process->>Main: SIGINT signal
    Main->>Main: performExit()
    Main->>Active: Save active state
    Active->>DB: Persist active state
    Main->>Order: cancelOpenOrders()
    Order->>Exchange: Cancel all open orders
    Order->>Main: Orders canceled
    Main->>Process: Exit with appropriate code
```

Sources: [src/service/main.ts:75-83](), [src/service/main.ts:389-395]()

## Time Provider

The Core Trading Service uses a time provider abstraction to facilitate both real-time operation and backtesting. This abstraction allows the system to operate with either:

- `RealTimeProvider`: Uses the actual system clock for live trading
- `BacktestTimeProvider`: Simulates time passing for backtesting

```typescript
export interface ITimeProvider {
    utcNow(): Date;
    setTimeout(action: () => void, time: moment.Duration);
    setImmediate(action: () => void);
    setInterval(action: () => void, time: moment.Duration);
}
```

Sources: [src/service/utils.ts:87-92](), [src/service/utils.ts:98-108]()

## Backtesting Support

The Core Trading Service includes specialized logic for backtesting, allowing traders to test their strategies against historical data without risking real capital.

Backtesting follows these steps:
1. Retrieve historical data from backtest server
2. Create a specialized backtest environment
3. Run the trading system with simulated time and market data
4. Collect and report results

Sources: [src/service/main.ts:410-448]()

## Configuration

The Core Trading Service uses a `ConfigProvider` to load settings that control system behavior. Key configuration options include:

- `TradedPair`: The currency pair to trade (e.g., "BTC/USD")
- `EXCHANGE`: The exchange to connect to (e.g., "coinbase", "hitbtc")
- `WebClientListenPort`: Port for the admin web interface
- `WebClientUsername` and `WebClientPassword`: Optional authentication for web interface
- `TRIBECA_MODE`: System operating mode (e.g., "prod", "dev")

Sources: [src/service/main.ts:71](), [src/service/main.ts:114](), [src/service/main.ts:174-182]()

## Summary

The Core Trading Service is the heart of the Tribeca trading system, orchestrating all components and managing the entire lifecycle of the trading process. It handles initialization, operation, and graceful shutdown while providing abstractions for both live trading and backtesting. The service's modular design allows different components to specialize in specific tasks while communicating through a well-defined messaging infrastructure.

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/models.ts](src/common/models.ts)

</details>



## Purpose and Scope

This document details the key data structures and models that form the foundation of the Tribeca cryptocurrency trading platform. These models represent the essential trading elements such as market data, orders, trades, positions, and configuration parameters that flow through the system's components.

For information about how these models are communicated between system components, see [Messaging Infrastructure](#2.3).

## Core Data Model Categories

The codebase employs several categories of data models to represent different aspects of trading operations.

```mermaid
classDiagram
    class "Core Models" {
        ITimestamped
        Timestamped~T~
        CurrencyPair
    }
    
    class "Market Data Models" {
        Market
        MarketSide
        FairValue
        MarketTrade
    }
    
    class "Order Models" {
        SubmitNewOrder
        OrderCancel
        CancelReplaceOrder
        OrderStatusReport
    }
    
    class "Position Models" {
        CurrencyPosition
        PositionReport
    }
    
    class "Quote Models" {
        Quote
        TwoSidedQuote
        TwoSidedQuoteStatus
    }
    
    class "Configuration Models" {
        QuotingParameters
    }
```

Sources: [src/common/models.ts:1-355]()

## Timestamped Interface

Most data models in the system implement the `ITimestamped` interface, providing a consistent way to track when data was created or updated.

```mermaid
classDiagram
    class ITimestamped {
        +time: Date
    }
    
    class Timestamped~T~ {
        +data: T
        +time: Date
        +toString()
    }
    
    ITimestamped <|-- Timestamped~T~
    ITimestamped <|-- Market
    ITimestamped <|-- FairValue
    ITimestamped <|-- MarketTrade
    ITimestamped <|-- Trade
    ITimestamped <|-- PositionReport
    ITimestamped <|-- TwoSidedQuote
    ITimestamped <|-- Message
```

Sources: [src/common/models.ts:4-14]()

## Market Data Models

These models represent the current state of the market, including order books and trades.

```mermaid
classDiagram
    class MarketSide {
        +price: number
        +size: number
        +toString()
    }
    
    class Market {
        +bids: MarketSide[]
        +asks: MarketSide[]
        +time: Date
        +toString()
    }
    
    class FairValue {
        +price: number
        +time: Date
    }
    
    class MarketTrade {
        +exchange: Exchange
        +pair: CurrencyPair
        +price: number
        +size: number
        +time: Date
        +quote: TwoSidedQuote
        +bid: MarketSide
        +ask: MarketSide
        +make_side: Side
    }
    
    class GatewayMarketTrade {
        +price: number
        +size: number
        +time: Date
        +onStartup: boolean
        +make_side: Side
    }
    
    ITimestamped <|-- Market
    ITimestamped <|-- FairValue
    ITimestamped <|-- MarketTrade
    ITimestamped <|-- GatewayMarketTrade
    Market o-- MarketSide
    MarketTrade o-- MarketSide
    MarketTrade o-- TwoSidedQuote
```

- `MarketSide`: Represents a single price level in an order book with price and size
- `Market`: Combines arrays of bids and asks to form a complete order book snapshot
- `FairValue`: Represents the calculated fair value of a trading pair
- `MarketTrade`: Represents a trade that occurred in the market with context

Sources: [src/common/models.ts:16-59](), [src/common/models.ts:251-253]()

## Order Models

These models handle order creation, modification, cancellation, and status tracking.

```mermaid
classDiagram
    class SubmitNewOrder {
        +side: Side
        +quantity: number
        +type: OrderType
        +price: number
        +timeInForce: TimeInForce
        +exchange: Exchange
        +generatedTime: Date
        +preferPostOnly: boolean
        +source: OrderSource
        +msg: string
    }
    
    class CancelReplaceOrder {
        +origOrderId: string
        +quantity: number
        +price: number
        +exchange: Exchange
        +generatedTime: Date
    }
    
    class OrderCancel {
        +origOrderId: string
        +exchange: Exchange
        +generatedTime: Date
    }
    
    class SentOrder {
        +sentOrderClientId: string
    }
    
    class OrderStatusReport {
        +pair: CurrencyPair
        +side: Side
        +quantity: number
        +type: OrderType
        +price: number
        +timeInForce: TimeInForce
        +orderId: string
        +exchangeId: string
        +orderStatus: OrderStatus
        +rejectMessage: string
        +time: Date
        +lastQuantity: number
        +lastPrice: number
        +leavesQuantity: number
        +cumQuantity: number
        +averagePrice: number
        +liquidity: Liquidity
        +exchange: Exchange
        +computationalLatency: number
        +version: number
        +preferPostOnly: boolean
        +source: OrderSource
        +partiallyFilled: boolean
        +pendingCancel: boolean
        +pendingReplace: boolean
        +cancelRejected: boolean
    }
    
    OrderStatusReport <.. OrderStatusUpdate
```

- `SubmitNewOrder`: Used to request a new order placement
- `CancelReplaceOrder`: Used to modify an existing order
- `OrderCancel`: Used to cancel an existing order
- `SentOrder`: Confirms an order has been sent to an exchange
- `OrderStatusReport`: Provides comprehensive information about an order's current status
- `OrderStatusUpdate`: Partial update to an order status

Sources: [src/common/models.ts:139-202]()

## Trade Model

The `Trade` model represents executions that have occurred from orders.

```mermaid
classDiagram
    class Trade {
        +tradeId: string
        +time: Date
        +exchange: Exchange
        +pair: CurrencyPair
        +price: number
        +quantity: number
        +side: Side
        +value: number
        +liquidity: Liquidity
        +feeCharged: number
    }
    
    ITimestamped <|-- Trade
```

Sources: [src/common/models.ts:203-214]()

## Position Models

These models track the current holdings and portfolio value.

```mermaid
classDiagram
    class CurrencyPosition {
        +amount: number
        +heldAmount: number
        +currency: Currency
        +toString()
    }
    
    class PositionReport {
        +baseAmount: number
        +quoteAmount: number
        +baseHeldAmount: number
        +quoteHeldAmount: number
        +value: number
        +quoteValue: number
        +pair: CurrencyPair
        +exchange: Exchange
        +time: Date
    }
    
    ITimestamped <|-- PositionReport
```

- `CurrencyPosition`: Represents the position in a single currency
- `PositionReport`: Represents the overall position for a trading pair across base and quote currencies

Sources: [src/common/models.ts:216-236]()

## Quote Models

Quote models represent the quotes generated by the quoting engine.

```mermaid
classDiagram
    class Quote {
        +price: number
        +size: number
    }
    
    class TwoSidedQuote {
        +bid: Quote
        +ask: Quote
        +time: Date
    }
    
    class QuoteStatus {
        <<enumeration>>
        Live
        Held
    }
    
    class TwoSidedQuoteStatus {
        +bidStatus: QuoteStatus
        +askStatus: QuoteStatus
    }
    
    ITimestamped <|-- TwoSidedQuote
    TwoSidedQuote o-- Quote
```

- `Quote`: Represents a single quote with price and size
- `TwoSidedQuote`: Combines bid and ask quotes into a pair
- `TwoSidedQuoteStatus`: Tracks the status of both sides of a quote

Sources: [src/common/models.ts:255-275]()

## Key Enumerations

The system uses numerous enumerations to represent discrete states and options.

```mermaid
classDiagram
    class Currency {
        <<enumeration>>
        USD
        BTC
        LTC
        EUR
        GBP
        CNY
        ETH
        ...many more
    }
    
    class Exchange {
        <<enumeration>>
        Null
        HitBtc
        OkCoin
        AtlasAts
        BtcChina
        Coinbase
        Bitfinex
    }
    
    class Side {
        <<enumeration>>
        Bid
        Ask
        Unknown
    }
    
    class OrderType {
        <<enumeration>>
        Limit
        Market
    }
    
    class TimeInForce {
        <<enumeration>>
        IOC
        FOK
        GTC
    }
    
    class OrderStatus {
        <<enumeration>>
        New
        Working
        Complete
        Cancelled
        Rejected
        Other
    }
    
    class QuotingMode {
        <<enumeration>>
        Top
        Mid
        Join
        InverseJoin
        InverseTop
        PingPong
        Depth
    }
    
    class FairValueModel {
        <<enumeration>>
        BBO
        wBBO
    }
```

These enumerations provide type safety and standardization throughout the codebase.

Sources: [src/common/models.ts:61-137](), [src/common/models.ts:255-291]()

## Configuration Models

These models define the parameters that control the trading system's behavior.

```mermaid
classDiagram
    class QuotingParameters {
        +width: number
        +size: number
        +mode: QuotingMode
        +fvModel: FairValueModel
        +targetBasePosition: number
        +positionDivergence: number
        +ewmaProtection: boolean
        +autoPositionMode: AutoPositionMode
        +aggressivePositionRebalancing: boolean
        +tradesPerMinute: number
        +tradeRateSeconds: number
        +longEwma: number
        +shortEwma: number
        +quotingEwma: number
        +aprMultiplier: number
        +stepOverSize: number
    }
```

- `QuotingParameters`: Comprehensive configuration for the quoting engine that determines how quotes are generated and positions are managed

Sources: [src/common/models.ts:293-310]()

## Currency Pairs and Related Models

The system uses a `CurrencyPair` model to represent trading pairs.

```mermaid
classDiagram
    class CurrencyPair {
        +base: Currency
        +quote: Currency
        +toString()
    }
    
    class Currency {
        <<enumeration>>
        USD
        BTC
        LTC
        EUR
        etc...
    }
    
    CurrencyPair o-- Currency
```

Sources: [src/common/models.ts:277-287]()

## Data Flow in the Trading System

The following diagram illustrates how these data models flow through the trading system:

```mermaid
graph TD
    subgraph "Market Data Flow"
        MDG["Exchange Gateway"] -->|"Market"| MDB["MarketDataBroker"]
        MDB -->|"Market"| FVE["FairValueEngine"]
        FVE -->|"FairValue"| QE["QuotingEngine"]
        QP["QuotingParameters"] -->|"configuration"| QE
        TBP["TargetBasePositionManager"] -->|"TargetBasePositionValue"| QE
        QE -->|"TwoSidedQuote"| OB["OrderBroker"]
    end
    
    subgraph "Order Flow"
        OB -->|"SubmitNewOrder"| OEG["OrderEntryGateway"]
        OEG -->|"OrderStatusReport"| OB
        OEG -->|"Trade"| PB["PositionBroker"]
        PB -->|"PositionReport"| TBP
    end
```

Sources: [src/common/models.ts:1-355]()

## Exchange Message Wrappers

The system uses specialized message wrappers for exchange-specific data:

```mermaid
classDiagram
    class ExchangePairMessage~T~ {
        +exchange: Exchange
        +pair: CurrencyPair
        +data: T
    }
    
    class ProductAdvertisement {
        +exchange: Exchange
        +pair: CurrencyPair
        +environment: string
        +minTick: number
    }
```

Sources: [src/common/models.ts:324-330]()

## Data Model Relationships

This diagram illustrates the relationships between the main data model categories in the system:

```mermaid
classDiagram
    class "Market Data" {
        Market
        MarketSide
        FairValue
    }
    
    class "Order Management" {
        SubmitNewOrder
        OrderStatusReport
        OrderCancel
    }
    
    class "Position Tracking" {
        CurrencyPosition
        PositionReport
    }
    
    class "Quote Management" {
        Quote
        TwoSidedQuote
    }
    
    class "Configuration" {
        QuotingParameters
    }
    
    class "Common Types" {
        CurrencyPair
        Enumerations
    }
    
    "Market Data" --> "Quote Management" : influences
    "Market Data" --> "Order Management" : informs
    "Quote Management" --> "Order Management" : generates
    "Order Management" --> "Position Tracking" : updates
    "Position Tracking" --> "Quote Management" : constrains
    "Configuration" --> "Quote Management" : controls
    "Common Types" --> "Market Data" : uses
    "Common Types" --> "Order Management" : uses
    "Common Types" --> "Position Tracking" : uses
    "Common Types" --> "Quote Management" : uses
```

Sources: [src/common/models.ts:1-355]()

---

# Page: Messaging Infrastructure

# Messaging Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/admin/shared_directives.ts](src/admin/shared_directives.ts)
- [src/common/messaging.ts](src/common/messaging.ts)

</details>



## Purpose and Scope

This document describes the messaging infrastructure in Tribeca, which enables communication between the various components of the trading system. The messaging system follows a publish-subscribe pattern using Socket.IO, allowing for real-time bidirectional event-based communication between the backend trading services and the frontend admin interface.

For information about the broker system that uses this messaging infrastructure, see [Broker System](#3).

## Messaging Architecture Overview

The messaging infrastructure is built on a topic-based publish-subscribe pattern. Components can publish messages to specific topics, and other components can subscribe to these topics to receive updates. The system also supports snapshots, which provide the current state of a topic when a subscriber first connects.

```mermaid
graph TD
    subgraph "Backend Components"
        FVE["FairValueEngine"]
        QE["QuotingEngine"]
        OB["OrderBroker"]
        PB["PositionBroker"]
        TBP["TargetBasePositionManager"]
        SC["SafetyCalculator"]
    end

    subgraph "Messaging Infrastructure"
        PS["Publisher/Subscriber System"]
        T["Topics Registry"]
        SOCK["Socket.IO Server"]
    end

    subgraph "Frontend Components"
        ADMIN["Admin UI"]
        SUB["EvalAsyncSubscriber"]
        FIRE["Fire"]
    end

    FVE -->|"publish()"| PS
    QE -->|"publish()"| PS
    OB -->|"publish()"| PS
    PB -->|"publish()"| PS
    TBP -->|"publish()"| PS
    SC -->|"publish()"| PS
    
    PS -->|"uses"| T
    PS <-->|"emit/on"| SOCK
    
    SOCK <-->|"Socket.IO Client"| SUB
    SOCK <-->|"Socket.IO Client"| FIRE
    
    SUB -->|"updates"| ADMIN
    ADMIN -->|"sends commands"| FIRE
```

Sources: [src/common/messaging.ts:11-231](), [src/admin/shared_directives.ts:54-94]()

## Core Components

The messaging infrastructure consists of several key components that work together to enable communication between different parts of the system.

### Interfaces and Classes Hierarchy

```mermaid
classDiagram
    class IPublish~T~ {
        <<interface>>
        +publish(msg: T): void
        +registerSnapshot(generator: () => T[]): IPublish~T~
    }
    
    class Publisher~T~ {
        -topic: string
        -_io: SocketIO.Server
        -_snapshot: () => T[]
        -_log: (...args: any[]) => void
        +publish(msg: T): void
        +registerSnapshot(generator: () => T[]): IPublish~T~
    }
    
    class NullPublisher~T~ {
        +publish(msg: T): void
        +registerSnapshot(generator: () => T[]): IPublish~T~
    }
    
    class ISubscribe~T~ {
        <<interface>>
        +registerSubscriber(incrementalHandler: (msg: T) => void, snapshotHandler: (msgs: T[]) => void): ISubscribe~T~
        +registerDisconnectedHandler(handler: () => void): ISubscribe~T~
        +registerConnectHandler(handler: () => void): ISubscribe~T~
        +connected: boolean
        +disconnect(): void
    }
    
    class Subscriber~T~ {
        -topic: string
        -_socket: SocketIOClient.Socket
        -_log: (...args: any[]) => void
        +connected: boolean
        +disconnect(): void
        +registerSubscriber(incrementalHandler: (msg: T) => void, snapshotHandler: (msgs: T[]) => void): ISubscribe~T~
        +registerDisconnectedHandler(handler: () => void): ISubscribe~T~
        +registerConnectHandler(handler: () => void): ISubscribe~T~
    }
    
    class EvalAsyncSubscriber~T~ {
        -_scope: ng.IScope
        -_wrapped: ISubscribe~T~
        +connected: boolean
        +disconnect(): void
        +registerSubscriber(incrementalHandler: (msg: T) => void, snapshotHandler: (msgs: T[]) => void): ISubscribe~T~
        +registerDisconnectedHandler(handler: () => void): ISubscribe~T~
        +registerConnectHandler(handler: () => void): ISubscribe~T~
    }
    
    class IFire~T~ {
        <<interface>>
        +fire(msg: T): void
    }
    
    class Fire~T~ {
        -topic: string
        -_socket: SocketIOClient.Socket
        +fire(msg: T): void
    }
    
    class IReceive~T~ {
        <<interface>>
        +registerReceiver(handler: (msg: T) => void): void
    }
    
    class Receiver~T~ {
        -topic: string
        -_handler: (msg: T) => void
        +registerReceiver(handler: (msg: T) => void): void
    }
    
    class NullReceiver~T~ {
        +registerReceiver(handler: (msg: T) => void): void
    }
    
    IPublish <|.. Publisher
    IPublish <|.. NullPublisher
    ISubscribe <|.. Subscriber
    ISubscribe <|.. EvalAsyncSubscriber
    IFire <|.. Fire
    IReceive <|.. Receiver
    IReceive <|.. NullReceiver
```

Sources: [src/common/messaging.ts:11-231](), [src/admin/shared_directives.ts:70-94]()

### Publisher

The `Publisher<T>` class implements the `IPublish<T>` interface and is responsible for publishing messages on a specific topic. It also supports registering a snapshot generator function that provides the current state when a subscriber connects.

Key features:
- Publishes messages to a specific topic
- Registers a snapshot generator for providing state to new subscribers
- Handles socket connections and disconnections

```typescript
// Example of creating a Publisher
const fairValuePublisher = new Publisher<Models.FairValue>(
    Topics.FairValue,
    socketServer,
    () => [currentFairValue],
    logger.info
);

// Publishing a message
fairValuePublisher.publish(newFairValue);
```

Sources: [src/common/messaging.ts:16-59]()

### Subscriber

The `Subscriber<T>` class implements the `ISubscribe<T>` interface and allows components to subscribe to messages on a specific topic. It can register handlers for incremental updates, snapshots, connections, and disconnections.

Key features:
- Subscribes to messages on a specific topic
- Handles incremental updates and snapshots
- Manages connection and disconnection events

```typescript
// Example of creating a Subscriber
const fairValueSubscriber = new Subscriber<Models.FairValue>(
    Topics.FairValue,
    socketClient,
    logger.info
);

// Registering handlers
fairValueSubscriber.registerSubscriber(
    (fv) => handleFairValueUpdate(fv),
    (fvs) => handleFairValueSnapshot(fvs)
);
```

Sources: [src/common/messaging.ts:74-174]()

### EvalAsyncSubscriber

The `EvalAsyncSubscriber<T>` class extends the functionality of `Subscriber<T>` by ensuring that handlers are executed within Angular's digest cycle. This is used in the frontend admin interface.

Key features:
- Wraps a standard Subscriber
- Ensures handlers run within Angular's digest cycle
- Maintains the same API as Subscriber

Sources: [src/admin/shared_directives.ts:70-94]()

### Fire and Receiver

The `Fire<T>` class implements the `IFire<T>` interface and provides a way to send messages on a specific topic. The `Receiver<T>` class implements the `IReceive<T>` interface and receives messages on a specific topic.

These components are primarily used for command messages from the frontend to the backend.

Sources: [src/common/messaging.ts:176-231](), [src/admin/shared_directives.ts:54-59]()

### Message Prefixes

The system uses message prefixes to distinguish between different types of messages:
- `SUBSCRIBE` (prefix "u"): Used when subscribing to a topic
- `SNAPSHOT` (prefix "n"): Used for snapshot messages
- `MESSAGE` (prefix "m"): Used for regular (incremental) messages

Sources: [src/common/messaging.ts:5-9]()

## Message Flow

### Publisher-Subscriber Flow

```mermaid
sequenceDiagram
    participant C as Component
    participant P as Publisher
    participant S as Socket.IO Server
    participant SC as Socket.IO Client
    participant SUB as Subscriber
    participant H as Handler Component

    C->>P: publish(message)
    P->>S: emit(MESSAGE-topic, message)
    S->>SC: emit(MESSAGE-topic, message)
    SC->>SUB: onIncremental(message)
    SUB->>H: incrementalHandler(message)
    
    Note over SUB,S: Connection Process
    SUB->>SC: connect()
    SC->>S: connect
    SUB->>SC: emit(SUBSCRIBE-topic)
    SC->>S: emit(SUBSCRIBE-topic)
    S->>P: request snapshot
    P->>S: emit(SNAPSHOT-topic, snapshotData)
    S->>SC: emit(SNAPSHOT-topic, snapshotData)
    SC->>SUB: onSnapshot(snapshotData)
    SUB->>H: snapshotHandler(snapshotData)
```

Sources: [src/common/messaging.ts:16-174]()

### Command Flow (Fire-Receiver)

```mermaid
sequenceDiagram
    participant C as Admin UI Component
    participant F as Fire
    participant SC as Socket.IO Client
    participant S as Socket.IO Server
    participant R as Receiver
    participant H as Handler Component

    C->>F: fire(command)
    F->>SC: emit(MESSAGE-topic, command)
    SC->>S: emit(MESSAGE-topic, command)
    S->>R: onMessage(command)
    R->>H: handler(command)
```

Sources: [src/common/messaging.ts:176-231]()

## Message Topics

The system defines a number of predefined topics in the `Topics` class:

| Topic | Description | Used For |
|-------|-------------|----------|
| `FairValue` | Current fair value | Fair value updates |
| `Quote` | Quote data | Quote updates |
| `ActiveSubscription` | Active subscription information | Subscription status |
| `ActiveChange` | Changes to active status | Activity state changes |
| `MarketData` | Market data | Market data updates |
| `QuotingParametersChange` | Changes to quoting parameters | Configuration changes |
| `SafetySettings` | Safety settings | Safety configuration |
| `Product` | Product information | Product details |
| `OrderStatusReports` | Order status reports | Order status updates |
| `ProductAdvertisement` | Product advertisements | Product marketing information |
| `Position` | Position information | Position updates |
| `ExchangeConnectivity` | Exchange connectivity status | Connectivity updates |
| `SubmitNewOrder` | New order submission | Submitting new orders |
| `CancelOrder` | Cancel order command | Canceling orders |
| `MarketTrade` | Market trade information | Market trade updates |
| `Trades` | Trade information | Trade updates |
| `Message` | General messages | System messages |
| `ExternalValuation` | External valuation information | External valuations |
| `QuoteStatus` | Quote status | Quote status updates |
| `TargetBasePosition` | Target base position | Position targeting |
| `TradeSafetyValue` | Trade safety value | Safety monitoring |
| `CancelAllOrders` | Cancel all orders command | Canceling all orders |

Sources: [src/common/messaging.ts:233-256]()

## Frontend Integration

The frontend admin UI integrates with the messaging system through Angular services and factories that wrap the core messaging components:

- `FireFactory`: Creates `Fire` instances for sending commands
- `SubscriberFactory`: Creates `EvalAsyncSubscriber` instances for receiving updates
- `socket`: A factory that provides a Socket.IO client instance

```typescript
// Angular service registrations
angular.module(sharedDirectives, ['ui.bootstrap'])
       // ...
       .factory("socket", () => io())
       .service("subscriberFactory", SubscriberFactory)
       .service("fireFactory", FireFactory)
       // ...
```

Sources: [src/admin/shared_directives.ts:54-108]()

## Usage Examples

### Backend: Creating a Publisher

```typescript
// Create a publisher for fair value updates
const fairValuePublisher = new Publisher<Models.FairValue>(
    Topics.FairValue,
    socketServer,
    () => [currentFairValue],
    logger.info
);

// Publish a new fair value
fairValuePublisher.publish(newFairValue);
```

### Backend: Creating a Receiver

```typescript
// Create a receiver for new order submissions
const submitOrderReceiver = new Receiver<Models.OrderRequestFromUI>(
    Topics.SubmitNewOrder,
    socketServer,
    logger.info
);

// Register a handler for new order submissions
submitOrderReceiver.registerReceiver((order) => {
    // Process the new order
    orderProcessor.processNewOrder(order);
});
```

### Frontend: Creating a Subscriber

```typescript
// In an Angular controller
class FairValueController {
    constructor(private $scope: ng.IScope, private subscriberFactory: SubscriberFactory) {
        const fairValueSubscriber = subscriberFactory.getSubscriber<Models.FairValue>($scope, Topics.FairValue);
        
        fairValueSubscriber.registerSubscriber(
            (fv) => this.handleFairValueUpdate(fv),
            (fvs) => this.handleFairValueSnapshot(fvs)
        );
    }
    
    private handleFairValueUpdate(fv: Models.FairValue) {
        // Update UI with new fair value
    }
    
    private handleFairValueSnapshot(fvs: Models.FairValue[]) {
        // Initialize UI with snapshot data
    }
}
```

### Frontend: Sending Commands

```typescript
// In an Angular controller
class OrderController {
    constructor(private fireFactory: FireFactory) {
        this.submitOrderFire = fireFactory.getFire<Models.OrderRequestFromUI>(Topics.SubmitNewOrder);
    }
    
    public submitOrder(order: Models.OrderRequestFromUI) {
        this.submitOrderFire.fire(order);
    }
}
```

Sources: [src/common/messaging.ts:16-231](), [src/admin/shared_directives.ts:54-94]()

---

# Page: Broker System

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

# Page: Market Data Broker

# Market Data Broker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/broker.ts](src/service/broker.ts)
- [src/service/markettrades.ts](src/service/markettrades.ts)
- [src/service/position-management.ts](src/service/position-management.ts)

</details>



## Purpose and Scope

The Market Data Broker is a core component of the Tribeca trading platform that handles the retrieval, processing, and distribution of market data from cryptocurrency exchanges. It serves as an intermediary between the exchange gateways and other trading system components, providing a consistent interface to access order book data.

For information about order execution and management, see [Order Broker](#3.2). For details on position tracking, see [Position Broker](#3.3).

## Overview

The Market Data Broker is responsible for:
- Receiving raw market data from exchange gateways
- Maintaining an up-to-date order book (bids and asks)
- Publishing market data to other system components
- Persisting market data for historical analysis
- Monitoring connectivity with exchange gateways

```mermaid
flowchart TD
    subgraph "Market Data Broker System"
        MDG["Exchange Market Data Gateway"] -->|"Raw market data"| MDB["MarketDataBroker"]
        MDB -->|"Processed market data"| OTHER["Other Components"]
        MDB -->|"Persist order book"| PERS["Market Data Persistence"]
        MDB -->|"Publish updates"| PUB["Market Data Publisher"]
        MDG -->|"Connectivity status"| MDB
    end
    
    OTHER -->|"Use for quoting"| QE["Quoting Engine"]
    OTHER -->|"Use for fair value"| FVE["Fair Value Engine"]
    OTHER -->|"Use for position calculation"| PB["Position Broker"]
```

Sources: [src/service/broker.ts:22-55]()

## Class Structure

The `MarketDataBroker` class implements the `IMarketDataBroker` interface and provides methods to access and manage market data.

```mermaid
classDiagram
    class IMarketDataBroker {
        <<interface>>
        +MarketData: Evt~Market~
        +currentBook: Market
    }
    
    class MarketDataBroker {
        +MarketData: Evt~Market~
        +currentBook: Market
        -_currentBook: Market
        -_mdGateway: IMarketDataGateway
        -_messages: MessagesPubisher
        -handleMarketData(book: Market): void
        +constructor(time, mdGateway, publisher, persister, messages)
    }
    
    IMarketDataBroker <|.. MarketDataBroker
```

Sources: [src/service/broker.ts:22-55]()

### Properties and Methods

| Property/Method | Type | Description |
|-----------------|------|-------------|
| `MarketData` | `Utils.Evt<Models.Market>` | Event emitter that triggers when market data updates |
| `currentBook` | `Models.Market` | Getter for the current order book |
| `_currentBook` | `Models.Market` | Private storage of current order book state |
| `handleMarketData` | `Function` | Processes incoming market data from gateway |

Sources: [src/service/broker.ts:22-30]()

## Implementation Details

### Initialization and Event Handling

The `MarketDataBroker` constructor:
1. Sets up a periodic interval to publish and persist market data
2. Registers a snapshot handler for market data
3. Subscribes to market data events from the gateway
4. Sets up connectivity change handling

```typescript
constructor(time: Utils.ITimeProvider,
            private _mdGateway : Interfaces.IMarketDataGateway,
            rawMarketPublisher : Messaging.IPublish<Models.Market>,
            persister: Persister.IPersist<Models.Market>,
            private _messages : Messages.MessagesPubisher) {
    // Implementation...
}
```

Sources: [src/service/broker.ts:32-54]()

### Market Data Processing

When new market data is received from the gateway, the `handleMarketData` method:
1. Updates the internal `_currentBook` state
2. Triggers the `MarketData` event to notify subscribers

```typescript
private handleMarketData = (book : Models.Market) => {
    this._currentBook = book;
    this.MarketData.trigger(this.currentBook);
};
```

Sources: [src/service/broker.ts:27-30]()

### Data Persistence

Market data is persisted on a regular interval (every second):
- Only persists if current book is available
- Takes only the top 3 bids and asks to conserve storage
- Includes a timestamp with each persisted entry

```mermaid
sequenceDiagram
    participant TP as TimeProvider
    participant MDB as MarketDataBroker
    participant PUB as RawMarketPublisher
    participant PER as MarketPersister
    
    TP->>MDB: Interval trigger (1 second)
    alt currentBook exists
        MDB->>PUB: publish(currentBook)
        MDB->>PER: persist(trimmedBook)
    end
```

Sources: [src/service/broker.ts:38-45]()

## Integration with Other Components

The Market Data Broker interacts with several other system components:

### Fair Value Engine

The Fair Value Engine subscribes to market data updates to calculate the fair value of the cryptocurrency pair being traded.

```mermaid
sequenceDiagram
    participant MDB as MarketDataBroker
    participant FVE as FairValueEngine
    
    MDB->>FVE: MarketData.trigger(currentBook)
    FVE->>FVE: Calculate fair value
```

Sources: [src/service/broker.ts:29]()

### Position Broker

The Position Broker uses market data to calculate the current position value:

```typescript
if (typeof basePosition === "undefined"
    || typeof quotePosition === "undefined"
    || this._mdBroker.currentBook === null
    || this._mdBroker.currentBook.bids.length === 0
    || this._mdBroker.currentBook.asks.length === 0)
    return;

const mid = (this._mdBroker.currentBook.bids[0].price + this._mdBroker.currentBook.asks[0].price) / 2.0;
```

Sources: [src/service/broker.ts:419-426]()

### Market Trade Broker

The Market Trade Broker uses market data to provide context for market trades:

```typescript
const mkt = u.onStartup ? null : this._mdBroker.currentBook;
const t = new Models.MarketTrade(this._base.exchange(), this._base.pair, px, u.size, u.time, qt, 
    mkt === null ? null : mkt.bids[0], mkt === null ? null : mkt.asks[0], u.make_side);
```

Sources: [src/service/markettrades.ts:33-37]()

## Data Flow

The complete data flow through the Market Data Broker is shown below:

```mermaid
flowchart TD
    subgraph "Exchange"
        RAW["Raw Exchange Data"]
    end
    
    subgraph "Exchange Gateway"
        MDG["IMarketDataGateway"]
    end
    
    subgraph "Market Data Broker"
        HANDLER["handleMarketData()"]
        CURRENT["_currentBook: Market"]
        EVENT["MarketData: Evt<Market>"]
    end
    
    subgraph "Consumers"
        FVE["FairValueEngine"]
        PB["PositionBroker"]
        MTB["MarketTradeBroker"]
        QE["QuotingEngine"]
    end
    
    subgraph "Persistence"
        PUB["RawMarketPublisher"]
        PERS["MarketPersister"]
        DB[(Database)]
    end
    
    RAW -->|"Market updates"| MDG
    MDG -->|"MarketData.on"| HANDLER
    HANDLER -->|"Update"| CURRENT
    HANDLER -->|"Trigger"| EVENT
    EVENT -->|"Subscribe"| FVE
    EVENT -->|"Subscribe"| QE
    CURRENT -->|"Query"| PB
    CURRENT -->|"Query"| MTB
    CURRENT -->|"Publish periodic"| PUB
    CURRENT -->|"Persist periodic"| PERS
    PERS -->|"Store"| DB
```

Sources: [src/service/broker.ts:22-55](), [src/service/markettrades.ts:31-37](), [src/service/broker.ts:419-428]()

## Handling Connectivity Changes

The Market Data Broker listens for connectivity status changes from the gateway:
- When disconnected, it clears the current book
- It publishes connectivity status messages to the message system

```typescript
this._mdGateway.ConnectChanged.on(s => {
    if (s == Models.ConnectivityStatus.Disconnected) this._currentBook = null;
    _messages.publish("MD gw " + Models.ConnectivityStatus[s]);
});
```

Sources: [src/service/broker.ts:50-53]()

## Summary

The Market Data Broker is a critical component in the Tribeca trading system that:
1. Provides a consistent interface to access market data
2. Maintains an up-to-date order book
3. Distributes market data to other system components
4. Persists market data for historical analysis and backtesting
5. Manages connectivity with exchange gateways

Its simple but effective design enables the rest of the trading system to work with market data in a uniform way, regardless of which exchange is being used.

---

# Page: Order Broker

# Order Broker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/broker.ts](src/service/broker.ts)
- [src/service/quoter.ts](src/service/quoter.ts)

</details>



The Order Broker is a core component in Tribeca's trading architecture responsible for managing the entire lifecycle of orders across cryptocurrency exchanges. It serves as an intermediary between the trading strategies (like the Quoting Engine) and the exchange-specific order entry gateways, providing a unified interface for submitting, tracking, canceling, and monitoring orders.

For information about market data processing, see [Market Data Broker](#3.1). For details on position management, see [Position Broker](#3.3).

## Purpose and Responsibilities

The Order Broker has several key responsibilities:

1. **Order Management** - Create, submit, modify, and cancel orders
2. **State Tracking** - Maintain the current state of all orders
3. **Trade Processing** - Process executions and generate trade records
4. **Event Publishing** - Emit events when order status changes or trades occur
5. **Order Persistence** - Store order information for historical tracking

## Architecture and Position in the System

The Order Broker sits between trading strategy components and exchange-specific gateways:

```mermaid
flowchart TD
    subgraph "Trading Strategies"
        QE["QuotingEngine"]
        UI["Admin UI"]
    end

    subgraph "Broker System"
        OB["OrderBroker"]
        OSC["OrderStateCache"]
    end

    subgraph "Gateway Layer"
        OEG["OrderEntryGateway"]
    end

    subgraph "External"
        EX["Exchange"]
    end

    QE -->|"sendOrder()"| OB
    UI -->|"Order requests"| OB
    OB -->|"submit/cancel"| OEG
    OB <-->|"store/retrieve"| OSC
    OEG <-->|"API calls"| EX
    EX -->|"Order updates"| OEG -->|"Status updates"| OB
    OB -->|"OrderUpdate event"| QE
    OB -->|"OrderUpdate event"| UI
```

Sources: [src/service/broker.ts:62-395]()

## Order Broker Class Structure

The Order Broker works with several related classes to manage orders:

```mermaid
classDiagram
    class OrderBroker {
        +OrderUpdate: EventEmitter
        +Trade: EventEmitter
        +sendOrder()
        +replaceOrder()
        +cancelOrder()
        +cancelOpenOrders()
        +updateOrderState()
    }
    
    class OrderStateCache {
        +allOrders: Map
        +exchIdsToClientIds: Map
    }
    
    class SubmitNewOrder {
        +side: Side
        +quantity: number
        +type: OrderType
        +price: number
        +timeInForce: TimeInForce
        +exchange: Exchange
        +source: OrderSource
    }
    
    class OrderStatusReport {
        +orderId: string
        +exchangeId: string
        +orderStatus: OrderStatus
        +side: Side
        +quantity: number
        +price: number
        +time: Date
        +pendingCancel: boolean
        +pendingReplace: boolean
    }
    
    OrderBroker --> OrderStateCache: uses
    OrderBroker --> SubmitNewOrder: creates
    OrderBroker --> OrderStatusReport: updates
```

Sources: [src/service/broker.ts:57-60](), [src/service/broker.ts:62-395]()

## Order Lifecycle Management

### Order Creation and Submission

When a trading component needs to place an order, it calls the `sendOrder()` method with order parameters:

```mermaid
sequenceDiagram
    participant QE as QuotingEngine
    participant OB as OrderBroker
    participant OEG as OrderEntryGateway
    participant EX as Exchange
    
    QE->>OB: sendOrder(SubmitNewOrder)
    OB->>OB: Generate client order ID
    OB->>OB: Create initial OrderStatusReport
    OB->>OB: updateOrderState()
    OB->>OEG: sendOrder(order)
    OEG->>EX: Submit order
    OB-->>QE: Return SentOrder
```

The Order Broker handles the entire workflow:

1. Generates a client order ID using the Order Entry Gateway
2. Creates an initial order status report with "New" status
3. Updates internal order state
4. Submits the order to the exchange via the gateway
5. Returns a `SentOrder` object with the client order ID

Sources: [src/service/broker.ts:106-127](), [src/service/quoter.ts:106-118]()

### Order State Tracking

The Order Broker maintains the current state of all orders in an `OrderStateCache`, which contains:

- `allOrders`: A map of client order IDs to order status reports
- `exchIdsToClientIds`: A map of exchange order IDs to client order IDs

This dual mapping enables the system to track orders by both internal IDs and exchange-assigned IDs.

Sources: [src/service/broker.ts:57-60](), [src/service/broker.ts:174-286]()

### Order Status Updates

When the exchange sends an update for an order, the Order Broker:

1. Receives the update via the Order Entry Gateway
2. Updates the order's state in the cache
3. Triggers the `OrderUpdate` event
4. Persists the updated order status
5. Publishes the order status (if appropriate)

```mermaid
flowchart TD
    OEG["OrderEntryGateway"] -->|"OrderUpdate event"| OB["OrderBroker"]
    OB -->|"updateOrderState()"| OB
    OB -->|"Update"| OSC["OrderStateCache"]
    OB -->|"OrderUpdate event"| Subscribers
    OB -->|"persist()"| OP["OrderPersister"]
    OB -->|"publish()"| OSP["OrderStatusPublisher"]
```

Sources: [src/service/broker.ts:174-286](), [src/service/broker.ts:387]()

### Order Cancellation

The Order Broker supports canceling individual orders or all open orders:

```mermaid
sequenceDiagram
    participant UI as Admin UI
    participant OB as OrderBroker
    participant OEG as OrderEntryGateway
    participant EX as Exchange
    
    Note over UI,OB: Single Order Cancellation
    UI->>OB: cancelOrder(OrderCancel)
    OB->>OB: Create cancel status update
    OB->>OB: updateOrderState()
    OB->>OEG: cancelOrder(order)
    OEG->>EX: Cancel order
    
    Note over UI,OB: Cancel All Orders
    UI->>OB: cancelOpenOrders()
    alt Exchange supports cancelAll
        OB->>OEG: cancelAllOpenOrders()
        OEG->>EX: Cancel all orders
    else Cancel individually
        loop For each open order
            OB->>OB: cancelOrder(order)
            OB->>OEG: cancelOrder(order)
            OEG->>EX: Cancel order
        end
    end
```

Sources: [src/service/broker.ts:65-94](), [src/service/broker.ts:149-172]()

## Trade Processing

When an order execution (trade) occurs, the Order Broker:

1. Detects the execution from an order status update with a non-zero `lastQuantity`
2. Calculates trade value and any fees/rebates based on liquidity (maker/taker)
3. Creates a `Trade` object with execution details
4. Triggers the `Trade` event
5. Publishes and persists the trade information

This trade information is then used for position management and performance tracking.

Sources: [src/service/broker.ts:265-283]()

## Interface with the Quoting Engine

The Order Broker is a key dependency of the Quoting Engine, which uses it to convert market making quotes into actual orders:

```mermaid
sequenceDiagram
    participant QE as QuotingEngine
    participant Q as Quoter
    participant EQ as ExchangeQuoter
    participant OB as OrderBroker
    
    QE->>Q: updateQuote(quote, side)
    Q->>EQ: updateQuote(quote)
    
    alt No active quote
        EQ->>EQ: start(quote)
        EQ->>OB: sendOrder(newOrder)
        OB-->>EQ: Return SentOrder
        EQ->>EQ: Store QuoteOrder
    else Has active quote
        EQ->>EQ: modify(quote)
        EQ->>OB: cancelOrder(existingOrder)
        EQ->>OB: sendOrder(newOrder)
    end
    
    OB->>EQ: OrderUpdate event
    EQ->>EQ: Update quote status
```

Sources: [src/service/quoter.ts:1-130]()

## Message-Based Communication

The Order Broker communicates with other system components through a messaging system:

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| OrderStatusReport | Outgoing | Updates on order status changes |
| Trade | Outgoing | Information about executed trades |
| OrderRequestFromUI | Incoming | New order requests from the admin UI |
| OrderStatusReport (cancel) | Incoming | Cancel order requests from the admin UI |
| CancelAllOrdersRequest | Incoming | Request to cancel all open orders |

Sources: [src/service/broker.ts:342-344](), [src/service/broker.ts:345-347](), [src/service/broker.ts:358-394]()

## Order Routing and Fee Management

The Order Broker also handles exchange-specific details like:

1. **Price Rounding** - Ensures order prices comply with exchange tick sizes
2. **Fee Calculation** - Computes maker/taker fees for executed trades
3. **Exchange Connectivity** - Monitors connection status to exchanges
4. **Error Handling** - Manages rejected orders and connectivity issues

Sources: [src/service/broker.ts:102-104](), [src/service/broker.ts:265-275]()

## Implementation Details

### Key Methods

- `sendOrder()` - Creates and submits new orders
- `replaceOrder()` - Modifies existing orders
- `cancelOrder()` - Cancels individual orders
- `cancelOpenOrders()` - Cancels all open orders
- `updateOrderState()` - Core method for updating order status

Sources: [src/service/broker.ts:65-172](), [src/service/broker.ts:174-286]()

### Error Handling

The Order Broker implements several error handling mechanisms:

1. **Order ID Mapping** - Uses both client and exchange IDs to track orders
2. **Connectivity Management** - Tracks connection status to exchanges
3. **Late Cancellations** - Handles race conditions in cancellation requests
4. **Cleanup** - Periodically removes completed orders from memory

The broker uses a "pending removal" system to keep completed orders in memory briefly before removing them, helping avoid race conditions during high-frequency trading.

Sources: [src/service/broker.ts:97-98](), [src/service/broker.ts:152-158](), [src/service/broker.ts:288-318]()

## Conclusion

The Order Broker is a critical component in Tribeca's trading infrastructure, providing reliable order management across different cryptocurrency exchanges. It handles the complex lifecycle of orders, from creation to execution or cancellation, while maintaining a detailed order state and generating trade records.

By abstracting exchange-specific details, the Order Broker allows higher-level components like the Quoting Engine to focus on trading strategy implementation rather than order handling mechanics.

---

# Page: Position Broker

# Position Broker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/broker.ts](src/service/broker.ts)
- [src/service/markettrades.ts](src/service/markettrades.ts)
- [src/service/position-management.ts](src/service/position-management.ts)

</details>



## Purpose and Scope

The Position Broker is a core component of Tribeca's broker system responsible for tracking, calculating, and reporting cryptocurrency positions across trading pairs. It aggregates position information from exchanges, values positions at current market prices, and provides this information to other components of the trading system for decision-making.

This document details the design, functionality, and integration points of the Position Broker. For information about related components, see [Broker System](#3) for the overall broker architecture and [Order Broker](#3.2) for details on order management.

## Architecture Overview

The Position Broker serves as the central point for position management within Tribeca. It receives raw position data from exchange-specific position gateways, combines this with current market data to value positions, and publishes comprehensive position reports to other system components.

```mermaid
classDiagram
    class IPositionBroker {
        +NewReport: EventEmitter
        +latestReport: PositionReport
        +getPosition(currency): CurrencyPosition
    }
    
    class PositionBroker {
        -_currencies: Map~Currency, CurrencyPosition~
        -_report: PositionReport
        +NewReport: EventEmitter
        +latestReport(): PositionReport
        +getPosition(currency): CurrencyPosition
        -onPositionUpdate(rpt): void
    }
    
    class PositionGateway {
        +PositionUpdate: EventEmitter
    }
    
    class MarketDataBroker {
        +currentBook: Market
    }
    
    class PositionReport {
        +baseAmount: number
        +quoteAmount: number
        +baseHeldAmount: number
        +quoteHeldAmount: number
        +value: number
        +quoteValue: number
        +pair: CurrencyPair
        +exchange: Exchange
        +time: Date
    }
    
    class CurrencyPosition {
        +amount: number
        +heldAmount: number
        +currency: Currency
    }
    
    IPositionBroker <|.. PositionBroker: implements
    PositionBroker --> PositionGateway: receives positions from
    PositionBroker --> MarketDataBroker: gets market prices from
    PositionBroker --> PositionReport: produces
    PositionBroker o-- CurrencyPosition: manages
```

Sources: [src/service/broker.ts:397-455]()

## Core Components

### PositionBroker Class

The `PositionBroker` implements the `IPositionBroker` interface and serves as the central position management component:

```mermaid
flowchart TD
    subgraph "Position Broker System"
        PG["PositionGateway"] -->|"PositionUpdate event"| PB["PositionBroker"]
        PB -->|"stores positions"| CP["_currencies Map"]
        MDB["MarketDataBroker"] -->|"provides market prices"| PB
        PB -->|"calculates"| PR["PositionReport"]
        PB -->|"triggers NewReport"| NR["NewReport Event"]
        PB -->|"publishes"| PP["PositionPublisher"]
        PB -->|"persists"| PPersist["PositionPersister"]
        NR -.->|"consumed by"| TBPM["TargetBasePositionManager"]
    end
    
    style PB fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [src/service/broker.ts:397-455](), [src/service/position-management.ts:77-122]()

### Key Data Structures

The Position Broker manages two primary data structures:

1. **CurrencyPosition**: Represents the amount held of a specific currency
2. **PositionReport**: A comprehensive report containing position information across a trading pair

| Field | Type | Description |
|-------|------|-------------|
| baseAmount | number | Amount of base currency held |
| quoteAmount | number | Amount of quote currency held |
| baseHeldAmount | number | Amount of base currency reserved in orders |
| quoteHeldAmount | number | Amount of quote currency reserved in orders |
| value | number | Total position value in base currency |
| quoteValue | number | Total position value in quote currency |
| pair | CurrencyPair | The trading pair this position belongs to |
| exchange | Exchange | The exchange where this position is held |
| time | Date | Timestamp when the position was calculated |

Sources: [src/service/broker.ts:397-455]()

## Position Calculation Process

The Position Broker calculates comprehensive position reports through the following process:

1. Receives currency position updates via the `onPositionUpdate` method
2. Updates the internal `_currencies` map with the latest position for each currency
3. Retrieves the current market data to get pricing information
4. Calculates the total position value in both base and quote currencies
5. Creates a new `PositionReport` with the calculated values
6. Publishes the report to subscribers via the `NewReport` event
7. Persists the position report for historical reference

Key calculation logic:

```
baseValue = baseAmount + quoteAmount/midPrice + baseHeldAmount + quoteHeldAmount/midPrice
quoteValue = baseAmount*midPrice + quoteAmount + baseHeldAmount*midPrice + quoteHeldAmount
```

Where `midPrice` is calculated as the average of the best bid and ask prices.

Sources: [src/service/broker.ts:412-443]()

## Integration Points

The Position Broker integrates with several other components in the Tribeca system:

```mermaid
flowchart TD
    subgraph "Position Tracking and Management"
        PB["PositionBroker"]
        PG["PositionGateway"] -->|"currency position updates"| PB
        MDB["MarketDataBroker"] -->|"market prices"| PB
        PB -->|"position reports"| TBPM["TargetBasePositionManager"]
        TBPM -->|"position targets"| QE["QuotingEngine"]
        PB -->|"position data"| UI["Admin UI"]
        PB -->|"persists"| DB["MongoDB"]
    end
    
    style PB fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [src/service/broker.ts:397-455](), [src/service/position-management.ts:77-122]()

### Constructor Dependencies

The Position Broker depends on several components injected through its constructor:

| Parameter | Type | Purpose |
|-----------|------|---------|
| _timeProvider | Utils.ITimeProvider | Provides timestamps for position reports |
| _base | Interfaces.IBroker | Provides exchange and pair information |
| _posGateway | Interfaces.IPositionGateway | Source of position updates |
| _positionPublisher | Messaging.IPublish<Models.PositionReport> | Publishes position reports |
| _positionPersister | Persister.IPersist<Models.PositionReport> | Persists position reports |
| _mdBroker | Interfaces.IMarketDataBroker | Provides market data for position valuation |

Sources: [src/service/broker.ts:445-454]()

## Position Update Workflow

The position update process follows a specific workflow that starts with the position gateway and ends with the publication of a new position report:

```mermaid
sequenceDiagram
    participant PG as PositionGateway
    participant PB as PositionBroker
    participant MDB as MarketDataBroker
    participant PP as PositionPublisher
    participant PPersist as PositionPersister
    participant TBPM as TargetBasePositionManager
    
    PG->>PB: PositionUpdate event with CurrencyPosition
    PB->>PB: Update _currencies map
    PB->>MDB: Request currentBook
    MDB-->>PB: Return current market data
    PB->>PB: Calculate position values
    PB->>PB: Create new PositionReport
    alt Position changed significantly
        PB->>PB: Update _report
        PB->>PP: Publish position report
        PB->>PPersist: Persist position report
        PB->>TBPM: Trigger NewReport event
    end
```

Sources: [src/service/broker.ts:412-443]()

## Position Data Flow in the System

The position data flows from the exchange gateways through the Position Broker and ultimately influences trading decisions:

```mermaid
flowchart LR
    subgraph "Exchange Integration"
        PG["Position Gateway"]
    end
    
    subgraph "Broker System"
        PB["PositionBroker"]
        MDB["MarketDataBroker"]
    end
    
    subgraph "Position Management"
        TBPM["TargetBasePositionManager"]
        PM["PositionManager"]
    end
    
    subgraph "Trading Logic"
        QE["QuotingEngine"]
        SC["Safety Calculator"]
    end
    
    PG -->|"Position updates"| PB
    MDB -->|"Market prices"| PB
    PB -->|"Position reports"| TBPM
    PM -->|"Target position"| TBPM
    TBPM -->|"Base position target"| QE
    TBPM -->|"Position information"| SC
```

Sources: [src/service/broker.ts:397-455](), [src/service/position-management.ts:77-122]()

## Performance Considerations

The Position Broker implements optimization to reduce unnecessary updates:

1. Position reports are only published when there is a significant change (>2e-2) in position value or held amounts
2. This reduces system load and network traffic while ensuring all components have up-to-date position information when meaningful changes occur

Sources: [src/service/broker.ts:432-437]()

---

# Page: Quoting Engine

# Quoting Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/fair-value.ts](src/service/fair-value.ts)
- [src/service/quoter.ts](src/service/quoter.ts)
- [src/service/quoting-engine.ts](src/service/quoting-engine.ts)
- [src/service/utils.ts](src/service/utils.ts)

</details>



## Purpose and Scope

The Quoting Engine is a core component of the Tribeca cryptocurrency market making bot. It is responsible for calculating and generating price quotes for both buy (bid) and sell (ask) sides of the market. The engine takes market data, fair values, position information, and configurable parameters as inputs to produce optimal quotes that maximize profit while managing risk according to configured strategies.

This document focuses on the Quoting Engine's architecture, quote generation process, and integration with other system components. For information about Fair Value calculation, see [Fair Value Calculation](#4.1), and for information about Trade Safety mechanisms, see [Trade Safety](#4.2).

Sources: [src/service/quoting-engine.ts:36-220]()

## Architecture Overview

The Quoting Engine sits at the heart of Tribeca's trading logic, consuming data from multiple sources and producing quotes that drive the trading strategy.

```mermaid
flowchart TD
    subgraph "Inputs"
        FM["MarketFiltration"]
        FVE["FairValueEngine"]
        QP["QuotingParameters"]
        EWMA["EWMA Calculator"]
        TBP["TargetBasePositionManager"]
        SC["SafetyCalculator"]
    end

    subgraph "Quoting Engine"
        QE["QuotingEngine"]
        QSR["QuotingStyleRegistry"]
        QC["Quote Computation"]
    end

    subgraph "Output"
        QB["QuotePublisher"]
    end

    FM -->|"FilteredMarket"| QE
    FVE -->|"FairValue"| QE
    QP -->|"Parameters"| QE
    EWMA -->|"Moving Averages"| QE
    TBP -->|"Position Targets"| QE
    SC -->|"Safety Limits"| QE

    QE -->|"Quote Request"| QSR
    QSR -->|"Style-specific Quote"| QC
    QC -->|"Adjusted Quote"| QE
    QE -->|"TwoSidedQuote"| QB
```

The Quoting Engine receives filtered market data, fair values, and various parameters as input, and produces quotes that are published to the rest of the system. The engine uses different quoting styles based on the configured parameters, and adjusts quotes based on position management rules, safety checks, and other factors.

Sources: [src/service/quoting-engine.ts:52-76]()

## Core Components

### QuotingEngine Class

The `QuotingEngine` class is the main implementation of the quoting engine. It handles the quote generation logic, adjusts quotes based on various factors, and publishes the resulting quotes.

```mermaid
classDiagram
    class QuotingEngine {
        +QuoteChanged: Evt<TwoSidedQuote>
        -_latest: TwoSidedQuote
        +latestQuote: TwoSidedQuote
        +recalcQuote(t: Date)
        -computeQuote(filteredMkt, fv)
        -quotesAreSame(newQ, prevTwoSided, side)
    }

    class QuotingStyleRegistry {
        +Get(mode): QuotingStyle
    }

    class QuoteInput {
        +market: Market
        +fv: FairValue
        +params: QuotingParameters
        +minTick: number
    }

    QuotingEngine --> QuotingStyleRegistry: uses
    QuotingEngine --> QuoteInput: creates
```

The `QuotingEngine` interacts with multiple components:

- **QuotingStyleRegistry**: Provides access to different quoting strategies
- **MarketFiltration**: Supplies filtered market data
- **FairValueEngine**: Provides fair value calculations
- **QuotingParametersRepository**: Supplies configurable parameters
- **PositionManagement**: Provides position targets
- **SafetyCalculator**: Supplies safety constraints

Sources: [src/service/quoting-engine.ts:36-76](), [src/service/quoting-engine.ts:165-190]()

### Quoter Classes

The `Quoter` and `ExchangeQuoter` classes handle the translation of generated quotes into actual orders sent to exchanges.

```mermaid
classDiagram
    class Quoter {
        -_bidQuoter: ExchangeQuoter
        -_askQuoter: ExchangeQuoter
        +updateQuote(q, side)
        +cancelQuote(s)
        +quotesSent(s)
    }

    class ExchangeQuoter {
        -_activeQuote: QuoteOrder
        -_exchange: Exchange
        +quotesSent: QuoteOrder[]
        +updateQuote(q)
        +cancelQuote(t)
        -handleOrderUpdate(o)
        -modify(q)
        -start(q)
        -stop(t)
    }

    class QuoteOrder {
        +quote: Quote
        +orderId: string
    }

    Quoter --> ExchangeQuoter: contains
    ExchangeQuoter --> QuoteOrder: manages
```

The `Quoter` class manages separate quoters for the bid and ask sides, while `ExchangeQuoter` handles the actual interaction with the order broker to place and manage orders that represent the quotes.

Sources: [src/service/quoter.ts:17-53](), [src/service/quoter.ts:56-130]()

## Quote Generation Process

The quote generation process is a core function of the Quoting Engine and follows these steps:

```mermaid
sequenceDiagram
    participant External as "External Events"
    participant QE as "QuotingEngine"
    participant FVE as "FairValueEngine"
    participant MF as "MarketFiltration"
    participant QSR as "QuotingStyleRegistry"
    participant QB as "QuotePublisher"

    External->>QE: Trigger Quote Recalculation
    QE->>FVE: Get Latest FairValue
    QE->>MF: Get Latest FilteredMarket
    QE->>QE: computeQuote(filteredMkt, fv)
    QE->>QSR: Get(mode).GenerateQuote(input)
    QE->>QE: Apply EWMA Protection
    QE->>QE: Apply Position Management
    QE->>QE: Apply Safety Constraints
    QE->>QE: Round Prices and Sizes
    QE->>QE: Apply Flickering Prevention
    QE->>QB: Publish Quote
```

The quote generation process is triggered by various events:
1. Market data changes
2. Parameter changes
3. Order execution
4. EWMA updates
5. Target position changes
6. Safety value changes
7. Regular time intervals

The engine then retrieves the latest fair value and filtered market data, computes a quote using the appropriate quoting style, and applies various adjustments before publishing the result.

Sources: [src/service/quoting-engine.ts:165-190](), [src/service/quoting-engine.ts:65-75]()

## Quote Calculation Logic

The `computeQuote` method in the `QuotingEngine` class implements the core quote calculation logic:

1. **Base Quote Generation**: Obtain a basic quote from the appropriate quoting style based on the configured mode
2. **EWMA Protection**: Adjust quotes based on exponentially weighted moving averages if enabled
3. **Position Management**: Modify quotes based on current position relative to target
4. **Safety Constraints**: Apply trade safety limits
5. **PingPong Mode Adjustment**: Special handling for PingPong quoting mode
6. **Price Rounding**: Ensure prices conform to exchange tick size
7. **Size Rounding**: Ensure sizes meet minimum requirements

```mermaid
flowchart TD
    A["Start Quote Computation"] --> B["Get Quoting Style from Registry"]
    B --> C["Generate Base Quote"]
    C --> D["Apply EWMA Protection?"]
    D -- "Yes" --> E["Adjust Prices Based on EWMA"]
    D -- "No" --> F["Check Position vs Target"]
    E --> F
    F -- "Below Target" --> G["Null Ask Quote\nPossibly Increase Bid Size"]
    F -- "Above Target" --> H["Null Bid Quote\nPossibly Increase Ask Size"]
    F -- "Within Range" --> I["Apply Safety Constraints"]
    G --> I
    H --> I
    I --> J["Apply PingPong Adjustments if Needed"]
    J --> K["Round Prices and Sizes"]
    K --> L["Return Final Quote"]
```

This calculation process ensures that quotes are optimized for the current market conditions while respecting position limits, safety constraints, and exchange requirements.

Sources: [src/service/quoting-engine.ts:78-163]()

## Position Management in Quoting

The Quoting Engine adjusts quotes based on the current position relative to the target position:

1. When the current position is below the target position (minus a divergence tolerance):
   - The ask side quote is nullified (no selling)
   - If aggressive position rebalancing is enabled, the bid size is increased

2. When the current position is above the target position (plus a divergence tolerance):
   - The bid side quote is nullified (no buying)
   - If aggressive position rebalancing is enabled, the ask size is increased

This mechanism helps maintain the desired inventory level for the trading strategy.

Sources: [src/service/quoting-engine.ts:97-119]()

## Safety Constraints

The Quoting Engine applies safety constraints to prevent excessive trading:

1. The engine retrieves safety values from the SafetyCalculator
2. If trades per minute on the sell side exceeds the configured limit, the ask quote is nullified
3. If trades per minute on the buy side exceeds the configured limit, the bid quote is nullified

These constraints help prevent the system from trading too aggressively in rapidly changing market conditions.

Sources: [src/service/quoting-engine.ts:121-140]()

## Quote Execution

Once the Quoting Engine has generated a quote, it must be translated into actual orders on the exchange. This is handled by the `Quoter` and `ExchangeQuoter` classes.

The process follows these steps:

```mermaid
sequenceDiagram
    participant QE as "QuotingEngine"
    participant Q as "Quoter"
    participant EQ as "ExchangeQuoter"
    participant OB as "OrderBroker"
    
    QE->>Q: updateQuote(quote, side)
    Q->>EQ: updateQuote(quote)
    
    alt Has Active Quote
        EQ->>EQ: modify(quote)
        EQ->>EQ: stop(time)
        EQ->>OB: cancelOrder(orderId)
        EQ->>EQ: start(quote)
        EQ->>OB: sendOrder(newOrder)
    else No Active Quote
        EQ->>EQ: start(quote)
        EQ->>OB: sendOrder(newOrder)
    end
    
    OB-->>EQ: OrderUpdate events
    EQ->>EQ: handleOrderUpdate(report)
```

The `Quoter` class maintains separate quoters for the bid and ask sides, and the `ExchangeQuoter` class handles the actual interaction with the order broker to place and manage orders that represent the quotes.

Sources: [src/service/quoter.ts:17-53](), [src/service/quoter.ts:56-130]()

## Quote Change Detection

The Quoting Engine implements logic to detect meaningful changes in quotes and prevent unnecessary updates:

1. **Price Threshold**: Changes smaller than the minimum tick increment are ignored
2. **Size Threshold**: Size changes smaller than 0.001 are ignored
3. **Flickering Prevention**: Quotes that "widen" (worse prices) within 300ms of the previous quote are ignored

This ensures that only significant quote changes trigger updates to the exchange, reducing unnecessary network traffic and potential exchange fees.

Sources: [src/service/quoting-engine.ts:192-219](), [src/service/quoting-engine.ts:222-243]()

## Integration with Other Components

The Quoting Engine integrates with several other system components:

| Component | Interaction |
|-----------|-------------|
| **MarketFiltration** | Provides filtered market data for quote calculation |
| **FairValueEngine** | Supplies fair value calculations that serve as the basis for quotes |
| **QuotingParametersRepository** | Provides configurable parameters that control quoting behavior |
| **OrderBroker** | Executes the generated quotes as actual orders |
| **PositionBroker** | Provides current position information for position management |
| **SafetyCalculator** | Supplies safety constraints to prevent excessive trading |
| **TargetPositionManager** | Provides position targets for position management |
| **EWMA Calculator** | Supplies moving averages for EWMA protection |

The engine subscribes to events from these components to trigger recalculation of quotes when relevant data changes.

Sources: [src/service/quoting-engine.ts:52-76](), [src/service/quoting-engine.ts:65-75]()

## Summary

The Quoting Engine is a central component of the Tribeca market making system, responsible for generating optimal quotes based on market conditions, fair values, position targets, and various constraints. It implements sophisticated logic for quote calculation, position management, safety enforcement, and change detection to optimize the market making strategy. The engine integrates with multiple system components to create a comprehensive market making solution.

---

# Page: Fair Value Calculation

# Fair Value Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/fair-value.ts](src/service/fair-value.ts)
- [src/service/quoting-engine.ts](src/service/quoting-engine.ts)
- [src/service/utils.ts](src/service/utils.ts)

</details>



## Overview

Fair Value Calculation is a fundamental component of Tribeca's market making system. It provides the baseline price reference that drives quote generation and trading decisions. This page documents how Tribeca determines the "fair value" of an asset pair, which represents the system's best estimate of the true market price at any given moment.

For information about how fair values are used to generate quotes, see [Quoting Engine](#4).

Sources: [src/service/fair-value.ts:28-91]()

## Architecture and Data Flow

The Fair Value calculation subsystem receives filtered market data from the [Market Filtration](#3.1) component, applies the configured calculation model, and outputs a fair value that serves as input to the [Quoting Engine](#4).

```mermaid
flowchart TD
    subgraph "Fair Value Calculation Flow"
        MF["MarketFiltration"] -->|"FilteredMarketChanged event"| FVE["FairValueEngine"]
        QP["QuotingParametersRepository"] -->|"NewParameters event"| FVE
        FVE -->|"Calculate FV"| FV["Fair Value"]
        FVE -->|"Publish"| MP["FairValueChanged event"]
        FVE -->|"Persist"| P["FairValue Persister"]
        FV -->|"Input to"| QE["QuotingEngine"]
    end
```

Sources: [src/service/fair-value.ts:46-56]()

## Core Components

### FairValueEngine

The `FairValueEngine` class is the primary component responsible for calculating and managing fair values. It monitors the filtered market book, applies the selected calculation model, and publishes updates when significant changes occur.

Key properties:
- `latestFairValue`: Holds the most recent calculated fair value
- `FairValueChanged`: Event triggered when a new fair value is calculated

Key methods:
- `recalcFairValue`: Recalculates the fair value based on current market data
- `ComputeFV`: Applies the selected model to calculate and round the fair value

Sources: [src/service/fair-value.ts:28-44](), [src/service/fair-value.ts:67-70](), [src/service/fair-value.ts:72-90]()

## Fair Value Models

Tribeca supports multiple models for fair value calculation that can be selected through configuration:

```mermaid
classDiagram
    class FairValueModel {
        <<enumeration>>
        BBO
        wBBO
    }
    
    class FairValueEngine {
        +latestFairValue: FairValue
        +FairValueChanged: Evt
        +ComputeFV(ask, bid, model)
        -recalcFairValue(time)
    }
    
    FairValueEngine --> FairValueModel: uses
```

### BBO (Best Bid and Offer)

The BBO model calculates fair value as the simple midpoint between the best bid and best ask prices:

```
FairValue = (BestBidPrice + BestAskPrice) / 2
```

This model gives equal weight to both the bid and ask sides, regardless of their sizes.

### wBBO (Weighted Best Bid and Offer)

The wBBO model calculates fair value as a weighted average of the best bid and ask prices, where the weights are determined by their respective sizes:

```
FairValue = (BestBidPrice * BestBidSize + BestAskPrice * BestAskSize) / (BestBidSize + BestAskSize)
```

This model accounts for order book imbalance, giving more weight to prices with larger sizes.

Sources: [src/service/fair-value.ts:58-65]()

## Implementation Details

### Fair Value Calculation Process

The calculation of fair value follows these steps:

1. Receive filtered market data from `MarketFiltration`
2. Check if valid bid and ask data exists
3. Apply the configured fair value model (BBO or wBBO)
4. Round the result to the nearest tick increment
5. Check if the new value differs significantly from the previous value
6. If significant change detected, update the `latestFairValue` property
7. Trigger the `FairValueChanged` event
8. Publish and persist the new fair value

```mermaid
sequenceDiagram
    participant MF as MarketFiltration
    participant FVE as FairValueEngine
    participant QE as QuotingEngine
    participant MP as MessagePublisher
    
    MF->>FVE: FilteredMarketChanged event
    activate FVE
    FVE->>FVE: recalcFairValue()
    FVE->>FVE: ComputeFV(ask, bid, model)
    FVE->>FVE: Check if significantly different
    FVE->>FVE: Update latestFairValue
    FVE->>MP: Publish fair value
    FVE-->>QE: FairValueChanged event
    deactivate FVE
```

Sources: [src/service/fair-value.ts:72-90]()

### Rounding and Noise Filtering

To prevent excessive updates and ensure price consistency, the FairValueEngine:

1. Rounds calculated values to the nearest tick increment using `Utils.roundNearest`
2. Skips updates when the price change is less than the minimum tick increment
3. Only publishes new values when a significant change is detected

Sources: [src/service/fair-value.ts:33-36](), [src/service/fair-value.ts:67-70]()

## Integration with Quoting Engine

The calculated fair value serves as a critical input to the `QuotingEngine`, which uses it to determine appropriate bid and ask quotes. The quoting engine receives fair value updates via the `FairValueChanged` event.

Key considerations:
- The quoting engine will not generate quotes if no valid fair value exists
- Various quoting modes use fair value as their starting point, applying spreads and other adjustments
- The EWMA protection can override quotes based on fair value when market trends are strong

```mermaid
flowchart LR
    subgraph "Fair Value to Quote Generation"
        FVE["FairValueEngine"] -->|"FairValue"| QE["QuotingEngine"]
        QE -->|"Apply quoting model"| UQ["Unrounded quotes"]
        UQ -->|"Apply safety constraints"| RQ["Rounded quotes"]
        RQ -->|"Publish"| FQ["Final quotes"]
    end
```

Sources: [src/service/quoting-engine.ts:77-85](), [src/service/quoting-engine.ts:165-171]()

## Configuration

Fair value calculation can be configured through the `QuotingParameters` system. The key parameter is `fvModel`, which determines which fair value model (BBO or wBBO) is used.

When changing the fair value model, the system immediately recalculates the fair value and propagates the change through the system, potentially leading to new quotes.

Sources: [src/service/fair-value.ts:46-56](), [src/service/fair-value.ts:88]()

## Impact on Trading

The fair value calculation directly impacts:

1. Where quotes are placed relative to the market
2. How the system responds to market imbalances
3. The effectiveness of the overall market making strategy

Choosing the appropriate fair value model and ensuring accurate calculations are critical for achieving optimal trading performance.

Sources: [src/service/quoting-engine.ts:77-85]()

---

# Page: Trade Safety

# Trade Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/interfaces.ts](src/service/interfaces.ts)
- [src/service/safety.ts](src/service/safety.ts)

</details>



## Purpose and Overview

The Trade Safety component in Tribeca provides risk management mechanisms that help prevent excessive exposure and maintain trading stability. This subsystem tracks and analyzes trading activities to calculate safety metrics, which are then used to inform trading decisions made by the Quoting Engine.

Trade Safety focuses exclusively on risk assessment based on recent trading history. For information about order execution, see [Order Broker](#3.2), and for position management, see [Position Broker](#3.3).

Sources: [src/service/safety.ts:19-134]()

## System Context

The Trade Safety component operates as part of the backend trading infrastructure, receiving trade data and publishing safety values that influence the system's trading behavior.

```mermaid
flowchart TD
    subgraph "Broker System"
        OB["OrderBroker"]
    end
    
    subgraph "Trading Engine"
        SC["SafetyCalculator"]
        QE["QuotingEngine"]
        QP["QuotingParameters"]
    end
    
    subgraph "Persistence & Communication"
        PS["Persister"]
        PB["TradeSafety Publisher"]
    end
    
    OB -->|"Trade events"| SC
    QP -->|"Configuration parameters"| SC
    SC -->|"Safety values"| QE
    SC -->|"Persist values"| PS
    SC -->|"Publish updates"| PB
```

Sources: [src/service/safety.ts:39-52](), [src/service/interfaces.ts:103-111]()

## Safety Calculator Component

The central component of the Trade Safety system is the `SafetyCalculator` class, which processes trades and calculates safety metrics.

```mermaid
classDiagram
    class SafetyCalculator {
        -_latest: TradeSafety
        -_buys: Trade[]
        -_sells: Trade[]
        +NewValue: Evt
        +onTrade(trade: Trade)
        -computeQtyLimit()
        -isOlderThan(trade, settings)
    }
    
    class TradeSafety {
        +buySide: number
        +sellSide: number
        +combined: number
        +buyPing: number
        +sellPong: number
        +time: Date
    }
    
    SafetyCalculator --> TradeSafety: produces
```

Sources: [src/service/safety.ts:19-34](), [src/service/safety.ts:35-52]()

## Data Flow

The Safety Calculator processes trade information to produce safety metrics that can be consumed by other components.

```mermaid
flowchart LR
    subgraph "Input"
        T["Trade Events"]
        QP["Quoting Parameters"]
    end
    
    subgraph "SafetyCalculator"
        TF["Trade Filtering"]
        BP["Buy/Sell Processing"]
        SC["Safety Calculation"]
    end
    
    subgraph "Output"
        SV["TradeSafety Value"]
    end
    
    T --> TF
    QP --> TF
    TF --> BP
    BP --> SC
    SC --> SV
```

Sources: [src/service/safety.ts:54-66](), [src/service/safety.ts:73-133]()

## Trade Processing Logic

The Safety Calculator maintains two separate collections of recent trades (buys and sells) and processes them to calculate safety metrics.

### Trade Filtering and Age Management

Trades are filtered based on age, with older trades being excluded from safety calculations. The age threshold is determined by the `tradeRateSeconds` parameter from the QuotingParameters repository.

```
Trade Age Filter = current time - trade time > tradeRateSeconds * 1000
```

Sources: [src/service/safety.ts:68-71](), [src/service/safety.ts:99-104]()

### Safety Value Calculation

Safety values are calculated as ratios of accumulated trade quantities to a configured size limit. The calculation includes three components:

1. **Buy Safety**: Accumulated quantity from buy trades / configured size
2. **Sell Safety**: Accumulated quantity from sell trades / configured size  
3. **Combined Safety**: Total accumulated quantity from all trades / configured size

Additionally, the system calculates weighted average prices:

- **Buy Ping**: Weighted average price of buy trades
- **Sell Pong**: Weighted average price of sell trades

Sources: [src/service/safety.ts:73-133]()

## Trade Offset Logic

The Safety Calculator implements a sophisticated mechanism to "offset" matching buy and sell trades, which helps identify net risk exposure:

```mermaid
flowchart TD
    start["Start trade processing"]
    sort["Sort buys by price (descending) <br> Sort sells by price (ascending)"]
    check["Check if highest sell price >= lowest buy price"]
    offset["Offset quantities between matching trades"]
    remove["Remove trades with near-zero quantity"]
    next["Move to next set of trades"]
    done["Calculate safety values on remaining trades"]
    
    start --> sort
    sort --> check
    check -->|"Yes (good trade pair)"| offset
    check -->|"No (no more matches)"| done
    offset --> remove
    remove --> next
    next --> check
```

This process ensures that "good trades" (where sell price ≥ buy price) are not counted against safety limits, as they represent balanced risk.

Sources: [src/service/safety.ts:109-127]()

## Safety Calculation Example

Here's how the system calculates safety values:

1. Filter out old trades based on `tradeRateSeconds`
2. Sort buy trades by price (descending) and sell trades by price (ascending)
3. Offset matching "good trades" where sell price ≥ buy price
4. Calculate safety values as the ratio of remaining trade quantities to the configured size parameter

For example, if after offsetting there are buy trades totaling 0.5 BTC and the configured size is 1.0 BTC, the buy safety value would be 0.5.

Sources: [src/service/safety.ts:129-132]()

## Safety Value Publication

The Safety Calculator publishes updated safety values when significant changes occur:

| Condition | Action |
|-----------|--------|
| First calculation | Publish safety value |
| Combined safety change > 0.001 | Publish safety value |
| Buy ping change ≥ 0.01 | Publish safety value |
| Sell pong change ≥ 0.01 | Publish safety value |

When published, safety values are:
1. Persisted to storage
2. Published through the messaging system to other components

Sources: [src/service/safety.ts:24-34]()

## Integration with Quoting Engine

Safety values are used by the Quoting Engine to adjust trading behavior based on risk exposure. Higher safety values indicate greater risk exposure, which may cause the Quoting Engine to:

1. Adjust quote sizes
2. Widen spreads 
3. Temporarily pause quoting

This integration allows the system to dynamically respond to changing risk conditions.

Sources: [src/service/safety.ts:19-23](), [src/service/interfaces.ts:103-111]()

## Configuration Parameters

The Safety Calculator uses these configuration parameters from the QuotingParameters repository:

| Parameter | Description |
|-----------|-------------|
| tradeRateSeconds | Maximum age of trades to include in safety calculations |
| size | Reference size used to normalize safety calculations |

These parameters can be adjusted through the admin interface to fine-tune risk sensitivity.

Sources: [src/service/safety.ts:74-75](), [src/service/safety.ts:129]()

---

# Page: Exchange Integration

# Exchange Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/gateways/bitfinex.ts](src/service/gateways/bitfinex.ts)
- [src/service/gateways/coinbase.ts](src/service/gateways/coinbase.ts)
- [src/service/gateways/hitbtc.ts](src/service/gateways/hitbtc.ts)
- [src/service/gateways/nullgw.ts](src/service/gateways/nullgw.ts)
- [src/service/gateways/okcoin.ts](src/service/gateways/okcoin.ts)

</details>



This page provides an overview of the exchange integration system in Tribeca, explaining how the trading bot connects to various cryptocurrency exchanges. The document covers the gateway architecture, implementation of exchange-specific components, and how data flows between exchanges and the trading engine. For information about the broker system that uses these gateways, see [Broker System](#3).

## Overview

Tribeca's exchange integration layer provides a unified interface to interact with different cryptocurrency exchanges, abstracting away the differences in their APIs, data formats, and authentication mechanisms. The system follows a modular design pattern where each exchange has its own implementation of standard gateway interfaces.

The exchange integration layer serves three primary functions:
- Retrieving market data (order books, trades)
- Executing trading operations (submitting, canceling, and replacing orders)
- Managing position information (account balances)

### Gateway Architecture Diagram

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
        +MarketTrade: EventEmitter
        +ConnectChanged: EventEmitter
    }
    
    class IOrderEntryGateway {
        +OrderUpdate: EventEmitter
        +ConnectChanged: EventEmitter
        +sendOrder()
        +cancelOrder()
        +replaceOrder()
        +cancelsByClientOrderId: boolean
    }
    
    class IPositionGateway {
        +PositionUpdate: EventEmitter
    }
    
    class IExchangeDetailsGateway {
        +hasSelfTradePrevention: boolean
        +exchange(): Exchange
        +makeFee(): number
        +takeFee(): number
        +name(): string
    }
    
    CombinedGateway --> IMarketDataGateway
    CombinedGateway --> IOrderEntryGateway
    CombinedGateway --> IPositionGateway
    CombinedGateway --> IExchangeDetailsGateway
    
    IMarketDataGateway <|.. CoinbaseMarketDataGateway
    IMarketDataGateway <|.. HitBtcMarketDataGateway
    IMarketDataGateway <|.. BitfinexMarketDataGateway
    IMarketDataGateway <|.. OkCoinMarketDataGateway
    IMarketDataGateway <|.. NullMarketDataGateway
    
    IOrderEntryGateway <|.. CoinbaseOrderEntryGateway
    IOrderEntryGateway <|.. HitBtcOrderEntryGateway
    IOrderEntryGateway <|.. BitfinexOrderEntryGateway
    IOrderEntryGateway <|.. OkCoinOrderEntryGateway
    IOrderEntryGateway <|.. NullOrderGateway
    
    IPositionGateway <|.. CoinbasePositionGateway
    IPositionGateway <|.. HitBtcPositionGateway
    IPositionGateway <|.. BitfinexPositionGateway
    IPositionGateway <|.. OkCoinPositionGateway
    IPositionGateway <|.. NullPositionGateway
    
    IExchangeDetailsGateway <|.. CoinbaseBaseGateway
    IExchangeDetailsGateway <|.. HitBtcBaseGateway
    IExchangeDetailsGateway <|.. BitfinexBaseGateway
    IExchangeDetailsGateway <|.. OkCoinBaseGateway
    IExchangeDetailsGateway <|.. NullGatewayDetails
```

Sources: [src/service/gateways/coinbase.ts](), [src/service/gateways/hitbtc.ts](), [src/service/gateways/bitfinex.ts](), [src/service/gateways/okcoin.ts](), [src/service/gateways/nullgw.ts]()

## Core Gateway Interfaces

The exchange integration layer is built around four key interfaces that every exchange must implement:

### IMarketDataGateway

Responsible for retrieving and processing market data from exchanges.

```typescript
interface IMarketDataGateway {
    MarketData: Evt<Models.Market>;            // Order book updates
    MarketTrade: Evt<Models.GatewayMarketTrade>; // Trade executions
    ConnectChanged: Evt<Models.ConnectivityStatus>; // Connection status
}
```

### IOrderEntryGateway

Handles all order-related operations.

```typescript
interface IOrderEntryGateway {
    OrderUpdate: Evt<Models.OrderStatusUpdate>; // Order status events
    ConnectChanged: Evt<Models.ConnectivityStatus>; // Connection status
    generateClientOrderId(): string;  // Generate unique order IDs
    cancelsByClientOrderId: boolean;  // Whether exchange uses client IDs for cancels
    sendOrder(order: Models.OrderStatusReport);
    cancelOrder(cancel: Models.OrderStatusReport);
    replaceOrder(replace: Models.OrderStatusReport);
    supportsCancelAllOpenOrders(): boolean;
    cancelAllOpenOrders(): Q.Promise<number>;
}
```

### IPositionGateway

Manages and reports account position information.

```typescript
interface IPositionGateway {
    PositionUpdate: Evt<Models.CurrencyPosition>; // Balance updates
}
```

### IExchangeDetailsGateway

Provides exchange-specific constants and properties.

```typescript
interface IExchangeDetailsGateway {
    hasSelfTradePrevention: boolean; // Whether exchange prevents self-trades
    exchange(): Models.Exchange;      // Exchange identifier
    makeFee(): number;                // Fee for makers
    takeFee(): number;                // Fee for takers
    name(): string;                   // Human-readable name
    minTickIncrement: number;         // Minimum price increment
}
```

Sources: [src/service/gateways/coinbase.ts:797-818](), [src/service/gateways/hitbtc.ts:584-606](), [src/service/gateways/bitfinex.ts:487-509](), [src/service/gateways/okcoin.ts:439-461](), [src/service/gateways/nullgw.ts:117-139]()

## Combined Gateway

The `CombinedGateway` class serves as a facade that brings together the four gateway interfaces, providing a unified access point for the trading system to interact with exchanges.

```mermaid
flowchart TD
    TradingEngine["Trading Engine"]
    CG["CombinedGateway"]
    MDG["IMarketDataGateway"]
    OEG["IOrderEntryGateway"]
    PG["IPositionGateway"]
    EDG["IExchangeDetailsGateway"]
    Exchange["Exchange API"]
    
    TradingEngine <--> CG
    
    CG --> MDG
    CG --> OEG
    CG --> PG
    CG --> EDG
    
    MDG <-- "Market Data" --> Exchange
    OEG <-- "Orders" --> Exchange
    PG <-- "Positions" --> Exchange
    
    classDef primary fill:#f9f,stroke:#333,stroke-width:1px
    class CG,MDG,OEG,PG,EDG primary
```

Each exchange implementation follows the factory pattern, with a create function (e.g., `createCoinbase`, `createHitBtc`) that:
1. Reads configuration parameters
2. Initializes API clients
3. Creates the appropriate gateway components
4. Returns a combined gateway instance

Sources: [src/service/gateways/coinbase.ts:828-870](), [src/service/gateways/hitbtc.ts:616-658](), [src/service/gateways/bitfinex.ts:519-558](), [src/service/gateways/okcoin.ts:474-495]()

## Supported Exchanges

Tribeca currently supports the following exchanges:

| Exchange | Market Data Method | Order Entry Method | Authentication |
|----------|-------------------|-------------------|----------------|
| Coinbase | WebSocket API     | REST API          | API Key, Secret, Passphrase |
| HitBTC   | WebSocket API     | WebSocket API     | API Key, Secret |
| Bitfinex | REST API          | REST API          | API Key, Secret |
| OkCoin   | WebSocket API     | WebSocket API     | API Key, Secret Key |
| Null (test) | Simulated      | Simulated        | None           |

### Exchange-Specific Implementations

#### Coinbase

The Coinbase implementation uses WebSocket for market data and REST for order operations.

Key components:
- `CoinbaseOrderBook`: Manages the order book state
- `CoinbaseMarketDataGateway`: Processes market data from WebSocket
- `CoinbaseOrderEntryGateway`: Sends orders via REST API
- `CoinbasePositionGateway`: Retrieves account balances

Market data is handled through a WebSocket connection, which receives updates for order book and trade information. The system maintains a local order book that is updated based on these messages.

Sources: [src/service/gateways/coinbase.ts:363-468](), [src/service/gateways/coinbase.ts:481-762](), [src/service/gateways/coinbase.ts:765-793]()

#### HitBTC

HitBTC integration uses WebSocket for both market data and order operations.

Key components:
- `HitBtcMarketDataGateway`: Processes market data from WebSocket
- `HitBtcOrderEntryGateway`: Sends orders via WebSocket
- `HitBtcPositionGateway`: Retrieves account balances via REST

The HitBTC gateway authenticates WebSocket connections for order operations using a signature-based mechanism.

Sources: [src/service/gateways/hitbtc.ts:169-290](), [src/service/gateways/hitbtc.ts:293-513](), [src/service/gateways/hitbtc.ts:522-581]()

#### Bitfinex

Bitfinex implementation uses REST API for all operations.

Key components:
- `BitfinexMarketDataGateway`: Polls market data via REST
- `BitfinexOrderEntryGateway`: Sends orders via REST
- `BitfinexPositionGateway`: Retrieves account balances
- `BitfinexHttp`: Common HTTP client with authentication

The Bitfinex gateway includes rate limiting via the `RateLimitMonitor` to prevent exceeding API limits.

Sources: [src/service/gateways/bitfinex.ts:72-132](), [src/service/gateways/bitfinex.ts:201-336](), [src/service/gateways/bitfinex.ts:465-485](), [src/service/gateways/bitfinex.ts:364-456]()

#### OkCoin

OkCoin uses WebSocket for market data and order operations.

Key components:
- `OkCoinWebsocket`: Manages WebSocket connection
- `OkCoinMarketDataGateway`: Processes market data
- `OkCoinOrderEntryGateway`: Sends orders
- `OkCoinPositionGateway`: Retrieves account balances via REST
- `OkCoinMessageSigner`: Signs API requests

Sources: [src/service/gateways/okcoin.ts:77-138](), [src/service/gateways/okcoin.ts:140-187](), [src/service/gateways/okcoin.ts:190-333](), [src/service/gateways/okcoin.ts:404-437]()

#### Null Gateway

The Null Gateway provides a simulated exchange for testing purposes.

Key components:
- `NullOrderGateway`: Simulates order operations
- `NullPositionGateway`: Simulates position updates
- `NullMarketDataGateway`: Generates fake market data
- `NullGatewayDetails`: Provides exchange details

Sources: [src/service/gateways/nullgw.ts:13-74](), [src/service/gateways/nullgw.ts:76-83](), [src/service/gateways/nullgw.ts:85-115](), [src/service/gateways/nullgw.ts:117-139]()

## Data Flow in Exchange Integration

The following diagram illustrates how data flows through the exchange gateway layer:

```mermaid
sequenceDiagram
    participant TE as "Trading Engine"
    participant CG as "CombinedGateway"
    participant MDG as "Market Data Gateway"
    participant OEG as "Order Entry Gateway"
    participant PG as "Position Gateway"
    participant EX as "Exchange API"
    
    EX ->> MDG: Market data updates
    MDG ->> CG: Processed market data
    CG ->> TE: Market data events
    
    TE ->> CG: Send order request
    CG ->> OEG: Forward order request
    OEG ->> EX: Submit order to exchange
    EX ->> OEG: Order acknowledgment
    OEG ->> CG: Order status update
    CG ->> TE: Order update event
    
    EX ->> OEG: Trade execution notification
    OEG ->> CG: Trade update
    CG ->> TE: Trade event
    
    CG ->> PG: Request position update
    PG ->> EX: Query account balances
    EX ->> PG: Account balance data
    PG ->> CG: Position update
    CG ->> TE: Position event
```

Sources: [src/service/gateways/coinbase.ts:363-468](), [src/service/gateways/coinbase.ts:481-762](), [src/service/gateways/coinbase.ts:765-793]()

## Common Gateway Implementation Patterns

Despite different exchange APIs, the gateway implementations follow common patterns:

### Market Data Processing

1. Connect to exchange data source (WebSocket or REST)
2. Parse incoming data into standardized format
3. Maintain local order book state (where applicable)
4. Emit events when market data changes

### Order Management

1. Convert internal order model to exchange-specific format
2. Send order to exchange
3. Track order status based on exchange notifications
4. Emit events for order updates

### Position Management

1. Periodically query exchange for account balances
2. Convert exchange-specific position format to internal model
3. Emit events when positions change

### Authentication

Each exchange requires different authentication mechanisms:

| Exchange | Authentication Method |
|----------|----------------------|
| Coinbase | API Key, Secret, Passphrase |
| HitBTC   | API Key, HMAC-SHA512 signature |
| Bitfinex | API Key, HMAC-SHA384 signature |
| OkCoin   | API Key, MD5 signature |

Sources: [src/service/gateways/coinbase.ts:851-853](), [src/service/gateways/hitbtc.ts:440-451](), [src/service/gateways/bitfinex.ts:398-400](), [src/service/gateways/okcoin.ts:359-367]()

## Exchange Configuration

Exchange integration requires configuration parameters for:
- API endpoints (WebSocket URLs, REST URLs)
- Authentication credentials
- Trading pairs
- Order routing destinations

These are loaded from the configuration system and provided to the exchange factory functions.

## Error Handling and Reconnection

Exchange gateways implement error handling and reconnection logic:
- Connection status monitoring
- Message sequence validation
- Order acknowledgment tracking
- Retry logic for transient errors

Example from Coinbase gateway:
```typescript
if (msg === "You have exceeded your request rate of 5 r/s." || msg === "BadRequest") {
    this._timeProvider.setTimeout(() => this.cancelOrder(cancel), moment.duration(500));
}
```

Sources: [src/service/gateways/coinbase.ts:534-536]()

## Adding New Exchange Support

To add a new exchange, you must implement:
1. Market Data Gateway
2. Order Entry Gateway
3. Position Gateway
4. Exchange Details Gateway
5. Factory function that creates and returns a Combined Gateway

The implementation must handle:
- Exchange-specific authentication
- Exchange-specific API formats and protocols
- Mapping between internal models and exchange formats
- Connection management and error handling

Each gateway must emit events according to the interface specifications to ensure proper integration with the rest of the system.

---

# Page: Exchange Gateway Architecture

# Exchange Gateway Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/gateways/bitfinex.ts](src/service/gateways/bitfinex.ts)
- [src/service/gateways/coinbase.ts](src/service/gateways/coinbase.ts)
- [src/service/gateways/hitbtc.ts](src/service/gateways/hitbtc.ts)
- [src/service/gateways/nullgw.ts](src/service/gateways/nullgw.ts)
- [src/service/gateways/okcoin.ts](src/service/gateways/okcoin.ts)

</details>



## Purpose and Scope

This document describes the architecture of the exchange gateway system in Tribeca. The exchange gateway provides a standardized interface for interacting with different cryptocurrency exchanges, abstracting away the specific APIs and protocols of each exchange. This document covers the core interfaces, implementation patterns, and exchange-specific adaptations.

For information about the broker system that uses these gateways, see [Broker System](#3).

## Overview

The exchange gateway architecture follows an adapter pattern where each supported exchange implements a common set of interfaces. This abstraction allows the rest of the trading system to work with any exchange without specific knowledge of their APIs.

### Key Components Diagram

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
        +MarketTrade: EventEmitter
        +ConnectChanged: EventEmitter
    }
    
    class IOrderEntryGateway {
        +OrderUpdate: EventEmitter
        +ConnectChanged: EventEmitter
        +sendOrder()
        +cancelOrder()
        +replaceOrder()
        +cancelAllOpenOrders()
    }
    
    class IPositionGateway {
        +PositionUpdate: EventEmitter
    }
    
    class IExchangeDetailsGateway {
        +exchange(): Exchange
        +makeFee(): number
        +takeFee(): number
        +name(): string
        +hasSelfTradePrevention: boolean
    }
    
    CombinedGateway --> IMarketDataGateway
    CombinedGateway --> IOrderEntryGateway
    CombinedGateway --> IPositionGateway
    CombinedGateway --> IExchangeDetailsGateway
```

Sources: [src/service/interfaces.ts](), [src/service/gateways/coinbase.ts:828-849](), [src/service/gateways/hitbtc.ts:616-634](), [src/service/gateways/bitfinex.ts:519-534](), [src/service/gateways/okcoin.ts:474-490]()

## Gateway Interfaces

The exchange gateway system is built around four key interfaces that define the contract between the trading system and exchange-specific implementations:

### IMarketDataGateway

Responsible for receiving and processing market data from exchanges:

- **MarketData Event**: Provides order book updates (bids and asks)
- **MarketTrade Event**: Provides individual trade notifications
- **ConnectChanged Event**: Notifies about connectivity status changes

### IOrderEntryGateway

Handles order submission, cancellation, and status updates:

- **OrderUpdate Event**: Provides updates on order status
- **ConnectChanged Event**: Notifies about connectivity status changes
- **Methods**: sendOrder(), cancelOrder(), replaceOrder(), cancelAllOpenOrders()

### IPositionGateway

Provides information about account balances:

- **PositionUpdate Event**: Notifies about account position changes

### IExchangeDetailsGateway

Provides exchange-specific metadata:

- **exchange()**: Returns the exchange identifier
- **makeFee()/takeFee()**: Returns fee information
- **name()**: Returns the exchange name
- **hasSelfTradePrevention**: Indicates if the exchange prevents self-trading

## CombinedGateway Pattern

All exchange implementations utilize a `CombinedGateway` class that composes the four interface implementations into a single unified gateway.

```mermaid
classDiagram
    class Interfaces.CombinedGateway {
        +md: IMarketDataGateway
        +oe: IOrderEntryGateway
        +pg: IPositionGateway
        +base: IExchangeDetailsGateway
    }
    
    class Coinbase {
    }
    
    class HitBtc {
    }
    
    class Bitfinex {
    }
    
    class OkCoin {
    }
    
    class NullGateway {
    }
    
    Interfaces.CombinedGateway <|-- Coinbase
    Interfaces.CombinedGateway <|-- HitBtc
    Interfaces.CombinedGateway <|-- Bitfinex
    Interfaces.CombinedGateway <|-- OkCoin
    Interfaces.CombinedGateway <|-- NullGateway
```

Sources: [src/service/gateways/coinbase.ts:828-849](), [src/service/gateways/hitbtc.ts:616-634](), [src/service/gateways/bitfinex.ts:519-534](), [src/service/gateways/okcoin.ts:474-490](), [src/service/gateways/nullgw.ts:141-150]()

## Exchange Implementation Pattern

Each exchange follows a similar implementation pattern:

1. **Exchange-Specific Data Models**: Each exchange defines its own data structures matching the exchange API
2. **Conversion Functions**: Translate between exchange-specific and internal data models
3. **Gateway Component Implementations**: Each exchange implements the four gateway interfaces
4. **Factory Method**: A function to create and configure the exchange gateway

```mermaid
flowchart TD
    subgraph "Exchange Gateway Creation Flow"
        CF["createXXX() Factory Function"] -->|"1. Read config"| Config["Configuration"]
        CF -->|"2. Setup connections"| Connection["Exchange Connection Setup"]
        CF -->|"3. Create gateway components"| Components["Gateway Components"]
        Components -->|"Create MarketDataGateway"| MDG["XXXMarketDataGateway"]
        Components -->|"Create OrderEntryGateway"| OEG["XXXOrderEntryGateway"]
        Components -->|"Create PositionGateway"| PG["XXXPositionGateway"]
        Components -->|"Create BaseGateway"| BG["XXXBaseGateway"]
        MDG & OEG & PG & BG -->|"4. Combine into gateway"| CG["CombinedGateway"]
        CG -->|"5. Return gateway"| Return["Return Gateway to System"]
    end
```

Sources: [src/service/gateways/coinbase.ts:851-870](), [src/service/gateways/hitbtc.ts:647-657](), [src/service/gateways/bitfinex.ts:547-557](), [src/service/gateways/okcoin.ts:493-495]()

## Market Data Handling

The market data handling follows a consistent pattern across exchanges:

1. Connect to exchange market data feed
2. Process incoming market data
3. Convert to standard format
4. Trigger events with normalized data

```mermaid
sequenceDiagram
    participant T as "Trading Service"
    participant MDG as "MarketDataGateway"
    participant E as "Exchange API"
    
    T->>MDG: Create gateway
    MDG->>E: Connect to market data feed
    E-->>MDG: Connection established
    MDG-->>T: ConnectChanged(Connected)
    loop Market Data Updates
        E->>MDG: Raw market data
        MDG->>MDG: Process and normalize data
        MDG-->>T: MarketData.trigger(Market)
    end
    loop Trade Updates
        E->>MDG: Trade notification
        MDG->>MDG: Process trade data
        MDG-->>T: MarketTrade.trigger(GatewayMarketTrade)
    end
```

Sources: [src/service/gateways/coinbase.ts:363-478](), [src/service/gateways/hitbtc.ts:169-290](), [src/service/gateways/bitfinex.ts:72-133](), [src/service/gateways/okcoin.ts:140-187]()

## Order Management

The order management follows a consistent pattern across exchanges:

1. Convert internal order models to exchange-specific formats
2. Submit orders to the exchange
3. Receive and process order acknowledgements, updates, and fills
4. Notify the trading system of order status changes

```mermaid
sequenceDiagram
    participant T as "Trading Service"
    participant OEG as "OrderEntryGateway"
    participant E as "Exchange API"
    
    T->>OEG: sendOrder(order)
    OEG->>OEG: Convert to exchange format
    OEG->>E: Submit order request
    OEG-->>T: OrderUpdate(computationalLatency)
    E-->>OEG: Order acknowledgment
    OEG-->>T: OrderUpdate(Working)
    
    T->>OEG: cancelOrder(order)
    OEG->>E: Submit cancel request
    OEG-->>T: OrderUpdate(computationalLatency)
    E-->>OEG: Cancel acknowledgment
    OEG-->>T: OrderUpdate(Cancelled)
    
    E->>OEG: Order filled notification
    OEG->>OEG: Process fill data
    OEG-->>T: OrderUpdate(lastQuantity, lastPrice)
```

Sources: [src/service/gateways/coinbase.ts:481-762](), [src/service/gateways/hitbtc.ts:293-513](), [src/service/gateways/bitfinex.ts:201-336](), [src/service/gateways/okcoin.ts:190-333]()

## Position Management

The position gateway is responsible for querying and reporting account balances:

1. Periodically poll the exchange for account information
2. Process and normalize the position data
3. Notify the trading system of position updates

```mermaid
sequenceDiagram
    participant T as "Trading Service"
    participant PG as "PositionGateway"
    participant E as "Exchange API"
    
    T->>PG: Create position gateway
    
    loop Position Updates
        PG->>E: Request account information
        E-->>PG: Account balances
        PG->>PG: Process and normalize data
        PG-->>T: PositionUpdate.trigger(CurrencyPosition)
    end
```

Sources: [src/service/gateways/coinbase.ts:765-794](), [src/service/gateways/hitbtc.ts:522-582](), [src/service/gateways/bitfinex.ts:465-485](), [src/service/gateways/okcoin.ts:404-437]()

## Supported Exchanges

The system currently supports the following exchanges, each with its own implementation:

| Exchange | Class | Key Features |
|----------|-------|-------------|
| Coinbase | `Coinbase` | WebSocket API for market data and order updates, REST API for positions |
| HitBTC | `HitBtc` | WebSocket API for market data and orders, REST API for positions |
| Bitfinex | `Bitfinex` | REST API with polling for market data, orders, and positions |
| OkCoin | `OkCoin` | WebSocket API for market data and orders, REST API for positions |
| Null Gateway | `NullGateway` | Testing implementation that simulates an exchange |

Each exchange implementation handles the exchange's specific API requirements, data formats, and authentication methods.

Sources: [src/service/gateways/coinbase.ts:828-870](), [src/service/gateways/hitbtc.ts:616-657](), [src/service/gateways/bitfinex.ts:519-557](), [src/service/gateways/okcoin.ts:474-495](), [src/service/gateways/nullgw.ts:141-154]()

## Exchange Factory Pattern

Each exchange implements a factory function (`createXXX`) that:

1. Reads exchange-specific configuration
2. Retrieves symbol information from the exchange
3. Creates gateway component implementations
4. Constructs and returns a `CombinedGateway` instance

```mermaid
flowchart LR
    subgraph "Gateway Creation System"
        Main["main.ts"] -->|"Creates specific gateway"| Factory["createXXX() Factory"]
        Factory -->|"Returns gateway"| Gateway["CombinedGateway"]
        Config["Config Provider"] -->|"Provides config"| Factory
        Pair["CurrencyPair"] -->|"Specifies trading pair"| Factory
    end
```

Sources: [src/service/gateways/coinbase.ts:851-870](), [src/service/gateways/hitbtc.ts:647-657](), [src/service/gateways/bitfinex.ts:547-557](), [src/service/gateways/okcoin.ts:493-495]()

## Exchange-Specific Adaptations

Each exchange requires specific adaptations to work with its API:

### Coinbase

- Uses WebSockets for real-time data and order updates
- Implements a detailed order book that tracks price levels
- Handles partial fills and self-trade prevention
- Supports multiple order types and time-in-force options

Sources: [src/service/gateways/coinbase.ts:363-862]()

### HitBTC

- Uses separate WebSocket connections for market data and order entry
- Implements a sorted map for efficient order book management
- Handles the exchange's sequence numbering for market data consistency

Sources: [src/service/gateways/hitbtc.ts:169-657]()

### Bitfinex

- Uses REST API with polling for market data and orders
- Implements rate limiting to comply with API restrictions
- Handles nonce-based authentication and potential race conditions

Sources: [src/service/gateways/bitfinex.ts:72-557]()

### OkCoin

- Uses WebSockets with custom message signing
- Provides separate channels for different data types
- Handles exchange-specific order status codes

Sources: [src/service/gateways/okcoin.ts:140-495]()

## Null Gateway

The system includes a Null Gateway implementation for testing purposes:

- Simulates exchange behavior without actual API calls
- Generates synthetic market data and order responses
- Useful for development, testing, and simulation

Sources: [src/service/gateways/nullgw.ts:13-154]()

## Error Handling and Connectivity

All gateway implementations include error handling and connectivity management:

- Track and report connection status changes
- Handle and log API errors
- Implement reconnection logic when disconnected
- Buffer or retry operations during reconnection

This ensures the trading system has visibility into gateway health and can respond appropriately to connectivity issues.

Sources: [src/service/gateways/coinbase.ts:174-176](), [src/service/gateways/hitbtc.ts:232-239](), [src/service/gateways/bitfinex.ts:365-366](), [src/service/gateways/okcoin.ts:126-137]()

---

# Page: Supported Exchanges

# Supported Exchanges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/gateways/bitfinex.ts](src/service/gateways/bitfinex.ts)
- [src/service/gateways/coinbase.ts](src/service/gateways/coinbase.ts)
- [src/service/gateways/hitbtc.ts](src/service/gateways/hitbtc.ts)
- [src/service/gateways/nullgw.ts](src/service/gateways/nullgw.ts)
- [src/service/gateways/okcoin.ts](src/service/gateways/okcoin.ts)

</details>



## Overview

This page documents the cryptocurrency exchanges supported by Tribeca, how they are integrated into the system, and their specific implementation details. Tribeca follows a consistent integration pattern across exchanges while accommodating their unique APIs and features. For information about the general exchange gateway architecture, see [Exchange Gateway Architecture](#5.1).

## Exchange Integration Framework

Tribeca implements a standardized approach to exchange connectivity through a series of interfaces that abstract exchange-specific functionality. Each supported exchange implements the same core interfaces to provide a consistent experience across different trading venues.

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
        +MarketTrade: EventEmitter
        +ConnectChanged: EventEmitter
    }

    class IOrderEntryGateway {
        +OrderUpdate: EventEmitter
        +ConnectChanged: EventEmitter
        +sendOrder()
        +cancelOrder()
        +replaceOrder()
        +generateClientOrderId()
    }

    class IPositionGateway {
        +PositionUpdate: EventEmitter
    }

    class IExchangeDetailsGateway {
        +hasSelfTradePrevention: boolean
        +exchange(): Exchange
        +name(): string
        +makeFee(): number
        +takeFee(): number
    }

    CombinedGateway --> IMarketDataGateway
    CombinedGateway --> IOrderEntryGateway
    CombinedGateway --> IPositionGateway
    CombinedGateway --> IExchangeDetailsGateway
```

**Title: Common Exchange Gateway Interface Hierarchy**

Sources: [src/service/gateways/coinbase.ts:824-849](), [src/service/gateways/hitbtc.ts:616-634](), [src/service/gateways/bitfinex.ts:519-534](), [src/service/gateways/okcoin.ts:474-490]()

## Supported Exchange Implementations

The following exchanges are currently supported by Tribeca:

```mermaid
flowchart LR
    subgraph "Exchange Implementations"
        Coinbase["Coinbase Gateway"]
        HitBtc["HitBTC Gateway"]
        Bitfinex["Bitfinex Gateway"]
        OkCoin["OkCoin Gateway"]
        NullGw["Null Gateway (Test)"]
    end
    
    subgraph "Factory Functions"
        createCoinbase["createCoinbase()"]
        createHitBtc["createHitBtc()"]
        createBitfinex["createBitfinex()"]
        createOkCoin["createOkCoin()"]
        createNullGateway["createNullGateway()"]
    end
    
    createCoinbase --> Coinbase
    createHitBtc --> HitBtc
    createBitfinex --> Bitfinex
    createOkCoin --> OkCoin
    createNullGateway --> NullGw
```

**Title: Exchange Gateway Factory Functions**

Sources: [src/service/gateways/coinbase.ts:851-870](), [src/service/gateways/hitbtc.ts:647-657](), [src/service/gateways/bitfinex.ts:547-557](), [src/service/gateways/okcoin.ts:493-495](), [src/service/gateways/nullgw.ts:152-154]()

### Coinbase

Coinbase integration connects to Coinbase Pro (formerly GDAX) and provides full trading functionality.

#### Implementation Details

The Coinbase gateway uses both WebSocket and REST APIs:
- WebSocket for real-time market data and order events
- REST API for account information and order management
- Maintains a local order book for efficient market data processing

```mermaid
classDiagram
    class Coinbase {
        constructor(authClient, config, orders, timeProvider, symbolProvider, quoteIncrement)
    }
    
    class CoinbaseMarketDataGateway {
        -_orderBook: CoinbaseOrderBook
        -_client: CoinbaseOrderEmitter
        +MarketData: EventEmitter
        +MarketTrade: EventEmitter
    }
    
    class CoinbaseOrderEntryGateway {
        -_authClient: CoinbaseAuthenticatedClient
        +OrderUpdate: EventEmitter
        +sendOrder()
        +cancelOrder()
        +replaceOrder()
    }
    
    class CoinbasePositionGateway {
        -_authClient: CoinbaseAuthenticatedClient
        +PositionUpdate: EventEmitter
    }
    
    class CoinbaseBaseGateway {
        +minTickIncrement: number
        +hasSelfTradePrevention: boolean
        +makeFee(): number
        +takeFee(): number
    }
    
    Coinbase --> CoinbaseMarketDataGateway
    Coinbase --> CoinbaseOrderEntryGateway
    Coinbase --> CoinbasePositionGateway
    Coinbase --> CoinbaseBaseGateway
```

**Title: Coinbase Gateway Class Structure**

Sources: [src/service/gateways/coinbase.ts:824-849](), [src/service/gateways/coinbase.ts:363-479](), [src/service/gateways/coinbase.ts:481-763](), [src/service/gateways/coinbase.ts:765-794](), [src/service/gateways/coinbase.ts:796-818]()

#### Coinbase Symbol Handling

Tribeca uses a specialized symbol provider to convert between internal currency pairs and Coinbase-specific symbols.

```mermaid
classDiagram
    class CoinbaseSymbolProvider {
        +symbol: string
        +constructor(pair: CurrencyPair)
    }
    
    note for CoinbaseSymbolProvider "Converts internal currency\npairs to Coinbase format\n(e.g., BTC-USD)"
```

**Title: Coinbase Symbol Format Conversion**

Sources: [src/service/gateways/coinbase.ts:820-826]()

### HitBTC

HitBTC integration provides trading through both WebSocket and REST APIs.

#### Implementation Details

```mermaid
classDiagram
    class HitBtc {
        constructor(config, symbolProvider, step, pair)
    }
    
    class HitBtcMarketDataGateway {
        -_marketDataWs: WebSocket
        -_tradesClient: Socket
        +MarketData: EventEmitter
        +MarketTrade: EventEmitter
    }
    
    class HitBtcOrderEntryGateway {
        -_orderEntryWs: WebSocket
        -_apiKey: string
        -_secret: string
        +OrderUpdate: EventEmitter
        +sendOrder()
        +cancelOrder()
        +replaceOrder()
    }
    
    class HitBtcPositionGateway {
        -_apiKey: string
        -_secret: string
        -_pullUrl: string
        +PositionUpdate: EventEmitter
    }
    
    class HitBtcBaseGateway {
        +minTickIncrement: number
        +hasSelfTradePrevention: boolean
        +makeFee(): number
        +takeFee(): number
    }
    
    HitBtc --> HitBtcMarketDataGateway
    HitBtc --> HitBtcOrderEntryGateway
    HitBtc --> HitBtcPositionGateway
    HitBtc --> HitBtcBaseGateway
```

**Title: HitBTC Gateway Class Structure**

Sources: [src/service/gateways/hitbtc.ts:616-634](), [src/service/gateways/hitbtc.ts:169-291](), [src/service/gateways/hitbtc.ts:293-514](), [src/service/gateways/hitbtc.ts:522-582](), [src/service/gateways/hitbtc.ts:584-606]()

#### Special Features

- Maintains a sorted order book using efficient data structures
- Uses WebSocket for market data and order entry
- Uses REST API for position information
- Supports both live and demo environments

Sources: [src/service/gateways/hitbtc.ts:169-291](), [src/service/gateways/hitbtc.ts:624-627]()

### Bitfinex

Bitfinex integration uses HTTP APIs with polling for updates rather than WebSockets.

#### Implementation Details

```mermaid
classDiagram
    class Bitfinex {
        constructor(timeProvider, config, symbol, pricePrecision)
    }
    
    class BitfinexMarketDataGateway {
        -_http: BitfinexHttp
        -_symbolProvider: BitfinexSymbolProvider
        +MarketData: EventEmitter
        +MarketTrade: EventEmitter
        -downloadMarketData()
        -downloadMarketTrades()
    }
    
    class BitfinexOrderEntryGateway {
        -_http: BitfinexHttp
        -_symbolProvider: BitfinexSymbolProvider
        +OrderUpdate: EventEmitter
        +sendOrder()
        +cancelOrder()
        +replaceOrder()
    }
    
    class BitfinexPositionGateway {
        -_http: BitfinexHttp
        +PositionUpdate: EventEmitter
    }
    
    class BitfinexBaseGateway {
        +minTickIncrement: number
        +hasSelfTradePrevention: boolean
        +makeFee(): number
        +takeFee(): number
    }
    
    class BitfinexHttp {
        -_apiKey: string
        -_secret: string
        -_nonce: number
        +get()
        +post()
    }
    
    class RateLimitMonitor {
        -_queue: Deque
        -_number: number
        -_durationMs: number
        +add()
    }
    
    Bitfinex --> BitfinexMarketDataGateway
    Bitfinex --> BitfinexOrderEntryGateway
    Bitfinex --> BitfinexPositionGateway
    Bitfinex --> BitfinexBaseGateway
    BitfinexMarketDataGateway --> BitfinexHttp
    BitfinexOrderEntryGateway --> BitfinexHttp
    BitfinexPositionGateway --> BitfinexHttp
    BitfinexHttp --> RateLimitMonitor
```

**Title: Bitfinex Gateway Class Structure**

Sources: [src/service/gateways/bitfinex.ts:519-534](), [src/service/gateways/bitfinex.ts:72-133](), [src/service/gateways/bitfinex.ts:201-336](), [src/service/gateways/bitfinex.ts:465-485](), [src/service/gateways/bitfinex.ts:487-509](), [src/service/gateways/bitfinex.ts:364-456](), [src/service/gateways/bitfinex.ts:339-362]()

#### Special Features

- Rate limiting monitor to prevent API rate limit violations
- Retry mechanism for handling nonce race conditions
- Polling-based architecture instead of WebSockets

Sources: [src/service/gateways/bitfinex.ts:339-362](), [src/service/gateways/bitfinex.ts:382-391]()

### OkCoin

OkCoin integration uses WebSockets for real-time data and order management.

#### Implementation Details

```mermaid
classDiagram
    class OkCoin {
        constructor(config, pair)
    }
    
    class OkCoinMarketDataGateway {
        -_socket: OkCoinWebsocket
        -_symbolProvider: OkCoinSymbolProvider
        +MarketData: EventEmitter
        +MarketTrade: EventEmitter
    }
    
    class OkCoinOrderEntryGateway {
        -_socket: OkCoinWebsocket
        -_signer: OkCoinMessageSigner
        -_symbolProvider: OkCoinSymbolProvider
        +OrderUpdate: EventEmitter
        +sendOrder()
        +cancelOrder()
        +replaceOrder()
    }
    
    class OkCoinPositionGateway {
        -_http: OkCoinHttp
        +PositionUpdate: EventEmitter
    }
    
    class OkCoinBaseGateway {
        +minTickIncrement: number
        +hasSelfTradePrevention: boolean
        +makeFee(): number
        +takeFee(): number
    }
    
    class OkCoinWebsocket {
        -_ws: WebSocket
        +send()
        +setHandler()
    }
    
    class OkCoinMessageSigner {
        -_secretKey: string
        -_api_key: string
        +signMessage()
    }
    
    class OkCoinHttp {
        -_baseUrl: string
        -_signer: OkCoinMessageSigner
        +post()
    }
    
    OkCoin --> OkCoinMarketDataGateway
    OkCoin --> OkCoinOrderEntryGateway
    OkCoin --> OkCoinPositionGateway
    OkCoin --> OkCoinBaseGateway
    OkCoinMarketDataGateway --> OkCoinWebsocket
    OkCoinOrderEntryGateway --> OkCoinWebsocket
    OkCoinOrderEntryGateway --> OkCoinMessageSigner
    OkCoinPositionGateway --> OkCoinHttp
    OkCoinHttp --> OkCoinMessageSigner
```

**Title: OkCoin Gateway Class Structure**

Sources: [src/service/gateways/okcoin.ts:474-490](), [src/service/gateways/okcoin.ts:140-188](), [src/service/gateways/okcoin.ts:190-334](), [src/service/gateways/okcoin.ts:404-437](), [src/service/gateways/okcoin.ts:439-461](), [src/service/gateways/okcoin.ts:77-138](), [src/service/gateways/okcoin.ts:336-368](), [src/service/gateways/okcoin.ts:370-396]()

#### Special Features

- Channel-based WebSocket API for subscriptions
- Signed message authentication for API security
- Robust handling of trade and market data events

Sources: [src/service/gateways/okcoin.ts:77-138](), [src/service/gateways/okcoin.ts:336-368]()

### Null Gateway

The Null Gateway provides a mock implementation for testing purposes, simulating exchange responses without connecting to an actual exchange.

#### Implementation Details

```mermaid
classDiagram
    class NullGateway {
        constructor(config, pair)
    }
    
    class NullMarketDataGateway {
        -_minTick: number
        +MarketData: EventEmitter
        +MarketTrade: EventEmitter
        -generateMarketData()
        -genMarketTrade()
    }
    
    class NullOrderGateway {
        +OrderUpdate: EventEmitter
        +sendOrder()
        +cancelOrder()
        +replaceOrder()
        -trigger()
    }
    
    class NullPositionGateway {
        +PositionUpdate: EventEmitter
    }
    
    class NullGatewayDetails {
        +minTickIncrement: number
        +hasSelfTradePrevention: boolean
        +makeFee(): number
        +takeFee(): number
    }
    
    NullGateway --> NullMarketDataGateway
    NullGateway --> NullOrderGateway
    NullGateway --> NullPositionGateway
    NullGateway --> NullGatewayDetails
```

**Title: Null Gateway Class Structure**

Sources: [src/service/gateways/nullgw.ts:141-150](), [src/service/gateways/nullgw.ts:85-115](), [src/service/gateways/nullgw.ts:13-74](), [src/service/gateways/nullgw.ts:76-83](), [src/service/gateways/nullgw.ts:117-139]()

#### Usage

The Null Gateway is useful for:
- Testing the trading system without real exchange connectivity
- Simulating market data and trade execution
- Developing new features without risking real assets

Sources: [src/service/gateways/nullgw.ts:13-74](), [src/service/gateways/nullgw.ts:85-115]()

## Exchange Feature Comparison

The following table provides a comparison of features supported by each exchange integration:

| Feature | Coinbase | HitBTC | Bitfinex | OkCoin | Null Gateway |
|---------|----------|--------|----------|--------|--------------|
| Real-time market data | WebSocket | WebSocket | Polling | WebSocket | Simulated |
| Order execution | WebSocket | WebSocket | HTTP API | WebSocket | Simulated |
| Position updates | HTTP API | HTTP API | HTTP API | HTTP API | Simulated |
| Self-trade prevention | Yes | No | No | No | No |
| Maker fee | 0% | -0.01% | 0.1% | 0.1% | 0% |
| Taker fee | 0% | 0.1% | 0.2% | 0.2% | 0% |
| Cancel all orders | Yes | No | No | No | No |

Sources: [src/service/gateways/coinbase.ts:796-818](), [src/service/gateways/hitbtc.ts:584-606](), [src/service/gateways/bitfinex.ts:487-509](), [src/service/gateways/okcoin.ts:439-461](), [src/service/gateways/nullgw.ts:117-139]()

## Gateway Initialization Process

All exchange gateways follow a similar initialization pattern using async factory functions that return a promise to a `CombinedGateway` instance.

```mermaid
sequenceDiagram
    participant Main as "Main Trading Service"
    participant Factory as "Exchange Factory Function"
    participant API as "Exchange API"
    participant Gateway as "Exchange Gateway"
    
    Main->>Factory: Call create[Exchange](config, pair)
    Factory->>API: Request exchange-specific info
    API-->>Factory: Return symbol details, tick sizes
    Factory->>Gateway: Instantiate gateway with config
    Gateway->>API: Initialize connections
    Gateway-->>Factory: Return initialized gateway
    Factory-->>Main: Return CombinedGateway
```

**Title: Exchange Gateway Initialization Flow**

Sources: [src/service/gateways/coinbase.ts:851-870](), [src/service/gateways/hitbtc.ts:647-657](), [src/service/gateways/bitfinex.ts:547-557](), [src/service/gateways/okcoin.ts:493-495]()

## Configuration Requirements

Each exchange requires specific configuration parameters to be set in the config file:

### Coinbase Configuration
- `CoinbaseApiKey` - API key for authentication
- `CoinbaseSecret` - Secret for API authentication
- `CoinbasePassphrase` - API passphrase
- `CoinbaseRestUrl` - REST API endpoint URL
- `CoinbaseWebsocketUrl` - WebSocket API endpoint URL
- `CoinbaseOrderDestination` - Set to "Coinbase" to enable order execution

Sources: [src/service/gateways/coinbase.ts:852-853](), [src/service/gateways/coinbase.ts:834-834](), [src/service/gateways/coinbase.ts:836-838]()

### HitBTC Configuration
- `HitBtcApiKey` - API key for authentication
- `HitBtcSecret` - Secret for API authentication
- `HitBtcOrderEntryUrl` - WebSocket API endpoint for order entry
- `HitBtcMarketDataUrl` - WebSocket API endpoint for market data
- `HitBtcSocketIoUrl` - Socket.IO URL for trades
- `HitBtcPullUrl` - REST API endpoint URL
- `HitBtcOrderDestination` - Set to "HitBtc" to enable order execution

Sources: [src/service/gateways/hitbtc.ts:506-507](), [src/service/gateways/hitbtc.ts:508-512](), [src/service/gateways/hitbtc.ts:261-265](), [src/service/gateways/hitbtc.ts:267-270](), [src/service/gateways/hitbtc.ts:619-621]()

### Bitfinex Configuration
- `BitfinexKey` - API key for authentication
- `BitfinexSecret` - Secret for API authentication
- `BitfinexHttpUrl` - HTTP API endpoint URL
- `BitfinexOrderDestination` - Set to "Bitfinex" to enable order execution

Sources: [src/service/gateways/bitfinex.ts:448-450](), [src/service/gateways/bitfinex.ts:525-527]()

### OkCoin Configuration
- `OkCoinApiKey` - API key for authentication
- `OkCoinSecretKey` - Secret key for API authentication
- `OkCoinWsUrl` - WebSocket API endpoint URL
- `OkCoinHttpUrl` - HTTP API endpoint URL
- `OkCoinOrderDestination` - Set to "OkCoin" to enable order execution

Sources: [src/service/gateways/okcoin.ts:365-366](), [src/service/gateways/okcoin.ts:132-133](), [src/service/gateways/okcoin.ts:400-401](), [src/service/gateways/okcoin.ts:481-483]()

## Adding New Exchange Support

While this documentation focuses on currently supported exchanges, the Gateway architecture is designed to make adding new exchanges straightforward. To add a new exchange, you would need to:

1. Create a new gateway implementation file
2. Implement the standard interfaces:
   - IMarketDataGateway
   - IOrderEntryGateway
   - IPositionGateway
   - IExchangeDetailsGateway
3. Create a combined gateway class
4. Implement a factory function

The standardized interface approach ensures that Tribeca can work with any exchange as long as the appropriate gateway implementations are provided.

---

# Page: Web Administration Interface

# Web Administration Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/admin/client.ts](src/admin/client.ts)
- [src/admin/pair.ts](src/admin/pair.ts)
- [src/static/index.html](src/static/index.html)

</details>



## Purpose and Scope

This document details the web-based user interface provided by Tribeca for monitoring and controlling the cryptocurrency market making system. The administration interface allows traders to view market data, manage orders, adjust quoting parameters, and monitor trading performance in real-time. For information about the underlying trading components that this interface controls, see [Core Trading Service](#2.1) and [Quoting Engine](#4).

## Architecture Overview

The Web Administration Interface is built using Angular and communicates with the backend trading service via Socket.IO. It provides a real-time dashboard for monitoring and controlling all aspects of the trading system.

```mermaid
graph TD
    subgraph "Web Administration Interface"
        UI["Angular UI Components"]
        Client["Client Controller (uiCtrl)"]
        Socket["Socket.IO Client"]
    end
    
    subgraph "Backend Services"
        SocketServer["Socket.IO Server"]
        Messaging["Messaging System"]
        Trading["Trading Service"]
    end
    
    UI <--> Client
    Client <--> Socket
    Socket <--> SocketServer
    SocketServer <--> Messaging
    Messaging <--> Trading
```

Sources: [src/admin/client.ts:1-146](), [src/static/index.html:1-304]()

## Main Components

The web interface consists of several key component areas:

```mermaid
flowchart TD
    Main["Main Interface (uiCtrl)"]
    Main --> Nav["Navigation Bar"]
    Main --> Pair["Trading Pair Display"]
    
    Nav --> OrderSubmit["Order Submission"]
    Nav --> CancelAll["Cancel All Orders"]
    Nav --> TBP["Target Base Position"]
    Nav --> Safety["Trade Safety"]
    
    Pair --> Status["Connection Status"]
    Pair --> MarketData["Market Data Display"]
    Pair --> QParams["Quoting Parameters"]
    Pair --> Orders["Order List"]
    Pair --> Trades["Trade List"]
    Pair --> Position["Position Information"]
    
    MarketData --> Book["Order Book Levels"]
    MarketData --> FV["Fair Value"]
    MarketData --> Quotes["Current Quotes"]
```

Sources: [src/static/index.html:112-302](), [src/admin/client.ts:34-132]()

## Connection and State Management

The interface maintains connection state with both the trading service and the exchange. It visually indicates connection status and provides error messages when disconnected.

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> ConnectedToServer: Server connection established
    ConnectedToServer --> FullyConnected: Exchange connection established
    FullyConnected --> ConnectedToServer: Exchange connection lost
    ConnectedToServer --> Disconnected: Server connection lost
    FullyConnected --> Disconnected: All connections lost
```

Sources: [src/admin/pair.ts:92-138]()

## Main UI Components

### Navigation Bar

The navigation bar provides quick access to key functions and important information:
- Target Base Position display
- Trade Safety indicator
- Order submission form
- Cancel All Orders button

Sources: [src/static/index.html:114-144]()

### Trading Pair Display

The main display area shows information about the current trading pair:
- Connection status (indicated by background color)
- Trading pair activation toggle
- Current positions in base and quote currencies
- Market data and quotes
- Order book visualization

Sources: [src/static/index.html:148-178](), [src/admin/pair.ts:91-167]()

### Quoting Parameters Control

A key component that allows traders to modify the behavior of the automated market maker:

| Parameter | Description |
|-----------|-------------|
| Mode | Quoting mode (determines how orders are placed) |
| FV | Fair value model for price determination |
| apMode | Auto position mode |
| Width | Spread width |
| Size | Order size |
| tbp | Target base position |
| pDiv | Position divergence |
| ewma? | EWMA protection enabled |
| apr? | Aggressive position rebalancing enabled |
| trds | Trades per minute limit |
| /sec | Trade rate seconds |

The interface provides indicators to show whether changes are pending or applied.

Sources: [src/static/index.html:180-293](), [src/admin/pair.ts:64-89]()

### Order List

Displays all active and recent orders with their statuses.

Sources: [src/static/index.html:295-299]()

## Communication with Backend

The interface uses a publish/subscribe pattern to communicate with the backend service:

```mermaid
classDiagram
    class SubscriberFactory {
        +getSubscriber()
    }
    
    class FireFactory {
        +getFire()
    }
    
    class ISubscribe {
        +registerSubscriber()
        +registerConnectHandler()
        +registerDisconnectedHandler()
        +connected: boolean
        +disconnect()
    }
    
    class IFire {
        +fire()
    }
    
    class FormViewModel {
        +master: T
        +display: T
        +pending: boolean
        +connected: boolean
        +reset()
        +update()
        +submit()
    }
    
    class DisplayPair {
        +name: string
        +connected: boolean
        +connectedToExchange: boolean
        +connectedToServer: boolean
        +connectionMessage: string
        +active: QuotingButtonViewModel
        +quotingParameters: DisplayQuotingParameters
        +dispose()
        +updateParameters()
    }
    
    SubscriberFactory --> ISubscribe: creates
    FireFactory --> IFire: creates
    DisplayPair --> FormViewModel: uses
    DisplayPair --> ISubscribe: subscribes via
    DisplayPair --> IFire: fires via
```

The interface subscribes to multiple message topics from the backend:
- Exchange connectivity status
- Fair value updates
- Quote changes
- Order status reports
- Trade executions
- Position updates
- Quoting parameter changes

It can also send messages to the backend to:
- Submit new orders
- Cancel orders
- Modify quoting parameters
- Enable/disable active quoting

Sources: [src/admin/pair.ts:12-49](), [src/admin/client.ts:85-129]()

## User Interaction Flow

The typical workflow for a trader using the web interface is:

```mermaid
sequenceDiagram
    actor Trader
    participant UI as Web Interface
    participant Backend as Trading Service
    participant Exchange
    
    Trader->>UI: Access web interface
    UI->>Backend: Connect via Socket.IO
    Backend->>UI: Send product advertisement
    UI->>Trader: Display trading interface
    
    Backend->>Exchange: Connect to exchange
    Exchange->>Backend: Market data updates
    Backend->>UI: Market data & position updates
    UI->>Trader: Display market & position info
    
    Note over Trader,UI: Configure trading parameters
    Trader->>UI: Update quoting parameters
    UI->>Backend: Send parameter updates
    Backend->>UI: Confirm parameters applied
    
    Note over Trader,UI: Activate trading
    Trader->>UI: Toggle active button
    UI->>Backend: Send active state change
    Backend->>Exchange: Begin automated trading
    
    Note over Exchange,Backend: Automated trading loop
    Exchange->>Backend: Market updates
    Backend->>Exchange: Place/cancel orders
    Backend->>UI: Send order/trade updates
    UI->>Trader: Display orders and trades
    
    Note over Trader,UI: Manual order management
    Trader->>UI: Submit manual order
    UI->>Backend: Send order request
    Backend->>Exchange: Place order
    Exchange->>Backend: Order confirmation
    Backend->>UI: Order status update
    UI->>Trader: Display updated order
```

Sources: [src/admin/client.ts:81-132](), [src/admin/pair.ts:91-167]()

## Order Submission Form

The interface includes a form for manual order submission:

| Field | Description |
|-------|-------------|
| Side | Buy or Sell |
| Price | Order price |
| Size | Order quantity |
| TIF | Time in force |
| Type | Order type (limit, market, etc.) |

Sources: [src/static/index.html:69-96](), [src/admin/client.ts:44-80]()

## Position and Risk Display

The interface shows current positions and provides risk metrics:
- Base currency position (available and held)
- Quote currency position (available and held)
- Position value
- Trade safety indicators

Sources: [src/static/index.html:98-110]()

## Market Data Display

The market data section shows:
- Order book depth visualization
- Fair value and spread
- Current quotes (bid/ask prices and sizes)
- Visual indicators for when quotes are live in the market

Sources: [src/static/index.html:37-67]()

## Implementation Details

The web interface is implemented using:
- Angular.js framework
- Bootstrap for styling
- UI-Grid for tabular data display
- Socket.IO for real-time communication

The main file structure includes:
- `client.ts`: Main Angular module and controller
- `pair.ts`: Trading pair display and management
- `index.html`: HTML template and layout

Sources: [src/admin/client.ts:1-146](), [src/admin/pair.ts:1-167](), [src/static/index.html:1-304]()

---

# Page: Trading Pair Display

# Trading Pair Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/admin/pair.ts](src/admin/pair.ts)
- [src/static/index.html](src/static/index.html)

</details>



## Purpose and Scope

This document describes the Trading Pair Display component of the Tribeca cryptocurrency market making platform. The Trading Pair Display provides a comprehensive user interface for monitoring and controlling a specific cryptocurrency trading pair, allowing traders to view market data, manage positions, configure quoting parameters, and control the trading activity.

For information about monitoring specific orders and trades, see [Order and Trade Monitoring](#6.2).

## Component Architecture

The Trading Pair Display integrates several components that work together to provide a functional interface for managing trading pairs.

```mermaid
classDiagram
    class "DisplayPair" {
        +name: string
        +connected: boolean
        +connectedToExchange: boolean
        +connectedToServer: boolean
        +connectionMessage: string
        +active: QuotingButtonViewModel
        +quotingParameters: DisplayQuotingParameters
        +dispose()
        +updateParameters()
    }
    
    class "FormViewModel~T~" {
        +master: T
        +display: T
        +pending: boolean
        +connected: boolean
        +reset()
        +update()
        +submit()
    }
    
    class "QuotingButtonViewModel" {
        +getClass()
    }
    
    class "DisplayQuotingParameters" {
        +availableQuotingModes: array
        +availableFvModels: array
        +availableAutoPositionModes: array
    }
    
    "DisplayPair" --> "QuotingButtonViewModel"
    "DisplayPair" --> "DisplayQuotingParameters"
    "QuotingButtonViewModel" --|> "FormViewModel~T~"
    "DisplayQuotingParameters" --|> "FormViewModel~T~"
```

Sources: [src/admin/pair.ts:91-167](), [src/admin/pair.ts:12-49](), [src/admin/pair.ts:51-62](), [src/admin/pair.ts:64-89]()

## Data Flow and Messaging

The Trading Pair Display communicates with the backend trading service through a messaging system based on topics. The component subscribes to multiple topics to receive updates and publishes changes initiated by user interactions.

```mermaid
sequenceDiagram
    participant "UI" as "Web Interface"
    participant "DP" as "DisplayPair"
    participant "MS" as "Messaging System"
    participant "TS" as "Trading Service"
    
    "UI"->"DP": Initialize DisplayPair
    "DP"->"MS": Subscribe to topics
    "MS"->"TS": Forward subscriptions
    "TS"->>"MS": Publish ExchangeConnectivity updates
    "MS"->>"DP": Handle connectivity updates
    "DP"->>"UI": Update connection status display
    
    "UI"->"DP": Toggle active state
    "DP"->"MS": Fire ActiveChange message
    "MS"->"TS": Process active change
    "TS"->>"MS": Confirm active change
    "MS"->>"DP": Update active status
    "DP"->>"UI": Update UI state
    
    "UI"->"DP": Modify quoting parameters
    "UI"->"DP": Submit parameters
    "DP"->"MS": Fire QuotingParametersChange
    "MS"->"TS": Process parameter change
    "TS"->>"MS": Confirm parameter change
    "MS"->>"DP": Update parameters
    "DP"->>"UI": Update UI state
```

Sources: [src/admin/pair.ts:134-156]()

## UI Components and Layout

The Trading Pair Display is organized into several UI sections that present different aspects of the trading pair.

```mermaid
graph TD
    subgraph "Trading Pair Display"
        CS["Connection Status Panel"]
        ATB["Active Toggle Button"]
        PG["Position Grid"]
        MQG["Market Quoting Grid"]
        MG["Messages Grid"]
        TL["Trade List"]
        MTG["Market Trade Grid"]
        QPF["Quoting Parameters Form"]
        OL["Order List"]
    end
    
    CS --- ATB
    CS --- PG
    CS --- MQG
    CS --- MG
    CS --- TL
    CS --- MTG
    CS --- QPF
    CS --- OL
```

Sources: [src/static/index.html:148-300]()

### Connection Status Panel

The connection status panel indicates whether the trading pair is connected to both the exchange and the Tribeca server. It displays a green background when connected and a red background with an error message when disconnected.

Sources: [src/static/index.html:148-157](), [src/admin/pair.ts:108-122]()

### Active Toggle Button

The active toggle button allows traders to start or stop trading for the displayed pair. It changes appearance based on the current state:
- Green: Active trading
- Red: Inactive trading
- Yellow: Pending state change

Sources: [src/static/index.html:152-154](), [src/admin/pair.ts:51-62]()

### Position Grid

Displays current positions in both base and quote currencies, including:
- Quote currency position and held amount
- Base currency position and held amount
- Total position value

Sources: [src/static/index.html:162](), [src/static/index.html:98-110]()

### Market Quoting Grid

Displays the current market data and quoting information, including:
- Bid and ask prices/sizes from the market
- The trader's own quotes (if active)
- Fair value calculation
- Current spread

Sources: [src/static/index.html:167](), [src/static/index.html:37-67]()

## Quoting Parameters Form

The central feature of the Trading Pair Display is the quoting parameters form, which allows detailed configuration of the trading strategy.

| Parameter | Description |
|-----------|-------------|
| mode | Quoting algorithm mode |
| fv | Fair value calculation model |
| apMode | Auto position mode |
| width | Spread width for quotes |
| size | Size of quotes |
| tbp | Target base position |
| pDiv | Position divergence tolerance |
| ewma? | EWMA protection toggle |
| apr? | Aggressive position rebalancing toggle |
| trds | Trades per minute |
| /sec | Trade rate seconds |

The form includes:
- Dropdown selectors for enumeration values (modes, models)
- Numeric inputs for quantities and thresholds
- Checkboxes for boolean options
- Reset and Save buttons

The form also displays its current status:
- "Applied" (green): Current parameters are active
- "Pending" (yellow): Parameters are being processed
- "Not Connected" (red): Cannot update parameters due to connection issues

Sources: [src/static/index.html:183-290](), [src/admin/pair.ts:64-89]()

## Data Management

### FormViewModel Pattern

The Trading Pair Display uses a `FormViewModel` pattern to handle data binding between the UI and the backend. This pattern:

1. Maintains two copies of data:
   - `master`: The current server-side state
   - `display`: The editable client-side state
2. Manages submission process and state:
   - `pending`: Indicates a change is being processed
   - `connected`: Indicates if connected to the messaging system
3. Provides consistent methods:
   - `reset()`: Revert display to master state
   - `update()`: Update both master and display when server state changes
   - `submit()`: Send changes to the server

Sources: [src/admin/pair.ts:12-49]()

### Connection Management

The `DisplayPair` class monitors connection status to both the exchange and the server:

```mermaid
stateDiagram-v2
    [*] --> Initializing
    Initializing --> Connected: Both exchange and server connected
    Initializing --> DisconnectedFromExchange: Server connected, exchange disconnected
    Initializing --> DisconnectedFromServer: Server disconnected
    
    Connected --> DisconnectedFromExchange: Exchange disconnects
    Connected --> DisconnectedFromServer: Server disconnects
    
    DisconnectedFromExchange --> Connected: Exchange reconnects
    DisconnectedFromServer --> Connected: Server reconnects and exchange connected
    DisconnectedFromServer --> DisconnectedFromExchange: Server reconnects, exchange still disconnected
```

Sources: [src/admin/pair.ts:108-132]()

## Implementation Details

### Quoting Button Visual States

The `QuotingButtonViewModel` provides consistent visual states for the active toggle button:

```javascript
public getClass = () => {
    if (this.pending) return "btn btn-warning";
    if (this.display) return "btn btn-success";
    return "btn btn-danger";
}
```

This ensures the button always provides clear visual feedback about the current state.

Sources: [src/admin/pair.ts:57-61]()

### Parameter Enumeration Handling

The `DisplayQuotingParameters` class automatically converts enum values for dropdown display using a mapping function:

```javascript
private static getMapping<T>(enumObject: T) {
    const names = [];
    for (let mem in enumObject) {
        if (!enumObject.hasOwnProperty(mem)) continue;
        const val = parseInt(mem, 10);
        if (val >= 0) {
            names.push({ 'str': enumObject[mem], 'val': val });
        }
    }
    return names;
}
```

This creates user-friendly dropdown options from the underlying enumeration values.

Sources: [src/admin/pair.ts:78-88]()

## User Interaction Workflow

### Toggling Trading Activity

1. User clicks the trading pair button
2. Button enters pending state (yellow)
3. Active status change request is sent to the server
4. Server processes the change and confirms
5. Button updates to show new state (green if active, red if inactive)

### Updating Quoting Parameters

1. User modifies parameters in the form
2. User clicks "Save" button
3. Parameters enter pending state
4. Changes are sent to the server
5. Server processes and confirms the changes
6. Form updates to show "Applied" status

If the user decides not to save changes, clicking "Reset" reverts all form fields to their current server values.

Sources: [src/admin/pair.ts:34-48](), [src/static/index.html:272-285]()

## Integration with Messaging System

The Trading Pair Display integrates with the Tribeca messaging system via several key topics:

| Topic | Direction | Purpose |
|-------|-----------|---------|
| ExchangeConnectivity | Subscribe | Monitor connection to exchange |
| ActiveChange | Subscribe/Publish | Monitor and control trading status |
| QuotingParametersChange | Subscribe/Publish | Monitor and update quoting parameters |

This messaging pattern ensures the UI remains synchronized with the actual trading system state.

Sources: [src/admin/pair.ts:134-156]()

---

# Page: Order and Trade Monitoring

# Order and Trade Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/admin/market-quoting.ts](src/admin/market-quoting.ts)
- [src/admin/market-trades.ts](src/admin/market-trades.ts)
- [src/admin/messages.ts](src/admin/messages.ts)
- [src/admin/orderlist.ts](src/admin/orderlist.ts)
- [src/admin/position.ts](src/admin/position.ts)
- [src/admin/target-base-position.ts](src/admin/target-base-position.ts)
- [src/admin/trade-safety.ts](src/admin/trade-safety.ts)
- [src/admin/trades.ts](src/admin/trades.ts)

</details>



## Purpose and Scope

This document describes the Order and Trade Monitoring components in the Tribeca cryptocurrency trading platform. These components provide real-time visibility into orders, trades, and market data through the web administration interface. The monitoring interface helps traders track the performance of the trading system, monitor positions, and identify potential issues.

This page focuses on the UI components that display order and trade information. For details about the broker system that manages orders and trades, see [Broker System](#3). For information about the web administration interface as a whole, see [Web Administration Interface](#6).

## Monitoring Components Overview

The Order and Trade Monitoring system consists of several UI components that display different aspects of trading activity:

```mermaid
flowchart TD
    subgraph "Order and Trade Monitoring"
        OL["Order List"]
        TL["Trade List"]
        MT["Market Trades"]
        MQ["Market Quoting"]
        POS["Position Display"]
        TS["Trade Safety"]
        TBP["Target Base Position"]
        MSG["Message Log"]
    end
    
    OL -->|"displays"| OSR["Order Status Reports"]
    TL -->|"displays"| TR["Trade Reports"]
    MT -->|"displays"| MTR["Market Trades"]
    MQ -->|"displays"| MD["Market Data"]
    MQ -->|"displays"| Q["Quotes"]
    MQ -->|"displays"| FV["Fair Value"]
    POS -->|"displays"| PR["Position Reports"]
    TS -->|"displays"| TSV["Trade Safety Values"]
    TBP -->|"displays"| TBPV["Target Base Position Values"]
    MSG -->|"displays"| M["System Messages"]
```

Sources: [src/admin/orderlist.ts](), [src/admin/trades.ts](), [src/admin/market-trades.ts](), [src/admin/market-quoting.ts](), [src/admin/position.ts](), [src/admin/trade-safety.ts](), [src/admin/target-base-position.ts](), [src/admin/messages.ts]()

## Component Architecture

The monitoring components follow a consistent architectural pattern using Angular directives and controllers, with a publish-subscribe messaging system for real-time updates:

```mermaid
classDiagram
    class "Angular Directive" {
        +template
        +controller
        +scope
    }
    
    class "Controller" {
        +initialize data structures
        +subscribe to topics
        +update UI on message
    }
    
    class "Data Model" {
        +format data for display
        +transform raw data
    }
    
    class "Subscriber" {
        +connect to topic
        +register handlers
        +disconnect on destroy
    }
    
    class "UI Grid" {
        +columnDefs
        +data binding
        +sorting
        +formatting
    }
    
    "Angular Directive" --> "Controller" : uses
    "Controller" --> "Subscriber" : creates
    "Controller" --> "Data Model" : creates instances
    "Controller" --> "UI Grid" : configures
    "Subscriber" --> "Data Model" : updates
    "Data Model" --> "UI Grid" : displayed in
```

Sources: [src/admin/orderlist.ts:82-152](), [src/admin/trades.ts:44-88]()

## Order Monitoring

The Order List component displays current and historical orders with their statuses. It shows order details such as ID, price, quantity, side, and status, allowing traders to track the lifecycle of orders.

### Order List Data Model

```mermaid
classDiagram
    class DisplayOrderStatusReport {
        +orderId: string
        +time: moment.Moment
        +orderStatus: string
        +price: number
        +quantity: number
        +side: string
        +orderType: string
        +tif: string
        +computationalLatency: number
        +lastQuantity: number
        +lastPrice: number
        +leavesQuantity: number
        +cumQuantity: number
        +averagePrice: number
        +liquidity: string
        +rejectMessage: string
        +version: number
        +trackable: string
        +updateWith(osr)
        +cancel()
    }
    
    class OrderStatusReport {
        +orderId: string
        +side: Side
        +price: number
        +quantity: number
        +type: OrderType
        +timeInForce: TimeInForce
        +orderStatus: OrderStatus
        +time: Date
        +computationalLatency: number
        +lastQuantity: number
        +lastPrice: number
        +leavesQuantity: number
        +cumQuantity: number
        +averagePrice: number
        +liquidity: Liquidity
        +rejectMessage: string
        +version: number
        +pendingCancel: boolean
        +pendingReplace: boolean
        +partiallyFilled: boolean
        +cancelRejected: boolean
    }
    
    DisplayOrderStatusReport --> OrderStatusReport : wraps
```

The Order List UI component shows a grid with the following columns:

| Column | Description |
|--------|-------------|
| time | Timestamp of the order status update |
| id | Order ID |
| v | Version of the order status |
| status | Current status of the order |
| px | Price of the order |
| qty | Quantity of the order |
| side | Side of the order (Buy/Sell) |
| type | Order type (Limit/Market) |
| tif | Time in force |
| lat | Computational latency |
| lQty | Last fill quantity |
| lPx | Last fill price |
| lvQty | Leaves quantity (remaining) |
| cum | Cumulative filled quantity |
| avg | Average fill price |
| liq | Liquidity (Added/Removed) |
| msg | Rejection message (if any) |
| cxl | Cancel button |

Sources: [src/admin/orderlist.ts:16-80](), [src/admin/orderlist.ts:90-119]()

### Order List Implementation

The Order List implementation consists of several key components:

1. `DisplayOrderStatusReport` class: Transforms raw order status reports into a format suitable for display
2. `OrderListController`: Manages the order list UI grid and subscribes to order status messages
3. `orderList` directive: Creates the UI component

The component subscribes to the `OrderStatusReports` topic via the messaging system and updates the display in real-time as orders are created, updated, and filled.

Sources: [src/admin/orderlist.ts:142-144](), [src/admin/orderlist.ts:154-163]()

## Trade Monitoring

The Trade List component displays executed trades, showing details such as trade ID, time, price, quantity, and side.

### Trade List Data Model

```mermaid
classDiagram
    class DisplayTrade {
        +tradeId: string
        +time: moment.Moment
        +price: number
        +quantity: number
        +side: string
        +value: number
        +liquidity: string
    }
    
    class Trade {
        +tradeId: string
        +time: Date
        +price: number
        +quantity: number
        +side: Side
        +value: number
        +liquidity: Liquidity
    }
    
    DisplayTrade --> Trade : wraps
```

The Trade List UI component shows a grid with the following columns:

| Column | Description |
|--------|-------------|
| t | Timestamp of the trade |
| px | Price of the trade |
| qty | Quantity of the trade |
| side | Side of the trade (Buy/Sell) |
| liq | Liquidity (Added/Removed) |
| val | Value of the trade |

Sources: [src/admin/trades.ts:18-42](), [src/admin/trades.ts:46-74]()

### Trade List Implementation

The Trade List implementation consists of:

1. `DisplayTrade` class: Transforms raw trade data into a format suitable for display
2. `TradesListController`: Manages the trade list UI grid and subscribes to trade messages
3. `tradeList` directive: Creates the UI component

The component subscribes to the `Trades` topic via the messaging system and updates the display in real-time as trades occur.

Sources: [src/admin/trades.ts:79-81](), [src/admin/trades.ts:91-104]()

## Market Data Display Components

### Market Quoting Grid

The Market Quoting Grid displays market data, quotes, and fair value information:

1. Current order book with bid and ask levels
2. System's current quotes with highlighting to show active quotes
3. Fair value calculation
4. Spread information

This component allows traders to see how the system's quotes relate to the current market.

Sources: [src/admin/market-quoting.ts:36-201]()

### Market Trades Grid

The Market Trades Grid displays trades occurring in the market with related quote and market data:

```mermaid
classDiagram
    class MarketTradeViewModel {
        +price: number
        +size: number
        +time: moment.Moment
        +qA: number
        +qB: number
        +qAz: number
        +qBz: number
        +mA: number
        +mB: number
        +mAz: number
        +mBz: number
        +make_side: string
    }
    
    class MarketTrade {
        +price: number
        +size: number
        +time: Date
        +quote: TwoSidedQuote
        +bid: MarketSide
        +ask: MarketSide
        +make_side: Side
    }
    
    MarketTradeViewModel --> MarketTrade : wraps
```

The Market Trades Grid shows:
- Trade price and size
- System's quotes at the time of the trade (qA, qB, qAz, qBz)
- Market levels at the time of the trade (mA, mB, mAz, mBz)
- The making side of the trade

Sources: [src/admin/market-trades.ts:12-57](), [src/admin/market-trades.ts:65-111]()

## Position and Safety Monitoring

### Position Display

The Position Display component shows the current positions in base and quote currencies:

- Base currency amount
- Quote currency amount
- Base currency held amount (in open orders)
- Quote currency held amount (in open orders)
- Position value
- Quote value

This component gives traders visibility into their current exposure and available funds.

Sources: [src/admin/position.ts:26-61]()

### Trade Safety Display

The Trade Safety Display shows the current trade safety values, which are used by the system to determine safe trading levels:

- Buy safety value
- Sell safety value
- Combined safety value

Trade safety values help prevent the system from making trades that would create excessive risk.

Sources: [src/admin/trade-safety.ts:20-44]()

### Target Base Position Display

The Target Base Position Display shows the system's target position in the base currency. This value is used by the quoting engine to adjust quotes to achieve the desired position.

Sources: [src/admin/target-base-position.ts:18-34]()

## Integration with Messaging System

All monitoring components integrate with the Tribeca messaging system to receive real-time updates. The pattern used across components is:

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant Sub as "Subscriber"
    participant Msg as "Messaging System"
    participant BE as "Backend Service"
    
    UI->>Sub: Create subscriber
    Sub->>Msg: Connect to topic
    Msg->>Sub: Confirm connection
    BE->>Msg: Publish update
    Msg->>Sub: Deliver update
    Sub->>UI: Process update
    UI->>UI: Update display
    
    Note over UI,Sub: On component destroy
    UI->>Sub: Disconnect
    Sub->>Msg: Unsubscribe from topic
```

Sources: [src/admin/orderlist.ts:142-149](), [src/admin/trades.ts:79-86](), [src/admin/market-quoting.ts:183-198]()

## UI Layout and Integration

The monitoring components are integrated into the web administration interface, with different components placed in appropriate sections of the UI:

1. Order List - Shows recent orders and their statuses
2. Trade List - Shows executed trades
3. Market Quoting Grid - Shows market data and quotes
4. Position Display - Shows current positions
5. Trade Safety Display - Shows safety values
6. Message Log - Shows system messages

Each component is implemented as an Angular directive that can be placed in the UI layout.

Sources: [src/admin/orderlist.ts:154-163](), [src/admin/trades.ts:91-104](), [src/admin/market-quoting.ts:205-215]()

## Refresh Mechanisms

The monitoring components automatically update when new data is received through the messaging system. Updates are handled in the following ways:

1. For Order List: New orders are added to the list, and existing orders are updated when their status changes
2. For Trade List: New trades are added to the list when they occur
3. For Market Data: The display is updated with each new market data message

This real-time update mechanism ensures that traders always have the latest information.

Sources: [src/admin/orderlist.ts:122-135](), [src/admin/trades.ts:77](), [src/admin/market-quoting.ts:82-102]()

---

# Page: Data Persistence

# Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/persister.ts](src/service/persister.ts)
- [src/service/web.ts](src/service/web.ts)

</details>



This document describes the data persistence mechanisms used in Tribeca to store and retrieve market data, orders, trades, positions, and other trading-related information. The persistence layer provides reliable storage for historical data and enables the system to recover its state after restarts.

## Overview

Tribeca uses MongoDB as its primary storage system for persisting application data. The persistence implementation provides both immediate and batch-based persistence strategies, along with methods for retrieving the latest data entry or querying historical data with various filters.

```mermaid
graph TD
    subgraph "Components"
        TS["Trading Service"]
        MS["Messaging System"]
        EB["Exchange Brokers"]
    end
    
    subgraph "Persistence Layer"
        PI["Persistence Interfaces"]
        RP["RepositoryPersister"]
        P["Persister"]
        WP["StandaloneHttpPublisher"]
    end
    
    subgraph "Storage"
        DB[(MongoDB)]
    end
    
    subgraph "External Access"
        API["HTTP API /data/..."]
        UI["Web UI"]
    end
    
    TS --> PI
    MS --> PI
    EB --> PI
    
    PI --> RP
    PI --> P
    
    RP --> DB
    P --> DB
    
    WP --> P
    API --> WP
    UI --> API
```

Sources: [src/service/persister.ts](), [src/service/web.ts]()

## Persistence Architecture

The persistence architecture is built around a set of interfaces and implementations that provide flexible storage and retrieval capabilities. Data objects that need to be persisted typically implement the `Persistable` interface, which includes common properties like timestamp, currency pair, and exchange.

```mermaid
classDiagram
    class Persistable {
        <<interface>>
        time?: Date
        pair?: CurrencyPair
        exchange?: Exchange
    }
    
    class IPersist~T~ {
        <<interface>>
        persist(data: T): void
    }
    
    class ILoadLatest~T~ {
        <<interface>>
        loadLatest(): Promise~T~
    }
    
    class ILoadAll~T~ {
        <<interface>>
        loadAll(limit?: number, query?: Object): Promise~T[]~
    }
    
    class RepositoryPersister~T~ {
        -collection: mongodb.Collection
        -_defaultParameter: T
        -_dbName: string
        -_exchange: Exchange
        -_pair: CurrencyPair
        +loadLatest(): Promise~T~
        +persist(report: T): void
    }
    
    class Persister~T~ {
        -collection: mongodb.Collection
        -_persistQueue: T[]
        -_dbName: string
        -_exchange: Exchange
        -_pair: CurrencyPair
        +loadAll(limit?: number, query?: Object): Promise~T[]~
        +persist(report: T): void
    }
    
    class StandaloneHttpPublisher~T~ {
        -_wrapped: IPublish~T~
        -route: string
        -_httpApp: express.Application
        -_persister: ILoadAll~T~
        +publish(): void
        +registerSnapshot(generator: () => T[]): void
    }
    
    IPersist <|-- ILoadLatest
    IPersist <|-- ILoadAll
    ILoadLatest <|.. RepositoryPersister
    ILoadAll <|.. Persister
    Persistable <-- Persister
    ILoadAll <-- StandaloneHttpPublisher
```

Sources: [src/service/persister.ts:21-37](), [src/service/persister.ts:39-156](), [src/service/web.ts:16-51]()

## Core Persistence Components

### Persistence Interfaces

The persistence system is built on several key interfaces:

1. **Persistable** - Base interface for objects that can be persisted
   ```typescript
   export interface Persistable {
       time?: Date;
       pair?: Models.CurrencyPair;
       exchange?: Models.Exchange;
   }
   ```

2. **IPersist\<T\>** - Basic interface for persisting data
   ```typescript
   export interface IPersist<T> {
       persist(data: T): void;
   }
   ```

3. **ILoadLatest\<T\>** - Interface for loading the most recent record
   ```typescript
   export interface ILoadLatest<T> extends IPersist<T> {
       loadLatest(): Promise<T>;
   }
   ```

4. **ILoadAll\<T\>** - Interface for loading multiple records
   ```typescript
   export interface ILoadAll<T> extends IPersist<T> {
       loadAll(limit?: number, query?: Object): Promise<T[]>;
   }
   ```

These interfaces provide a standardized way to persist and retrieve data across the application.

Sources: [src/service/persister.ts:21-37]()

### Repository Persister

The `RepositoryPersister` class implements the `ILoadLatest<T>` interface and is designed for persisting configuration or repository data where only the latest record is relevant.

Key features:
- Persists data immediately to MongoDB upon calling `persist()`
- Provides `loadLatest()` to retrieve the most recent record for a specific exchange and currency pair
- Sets default exchange and pair for records if not specified

Sources: [src/service/persister.ts:39-81]()

### Batch Persister

The `Persister` class implements the `ILoadAll<T>` interface and is designed for time-series data where historical records are important (trades, orders, market data, etc.).

Key features:
- Uses a batch persistence approach with a queue
- Flushes the queue to MongoDB every 10 seconds
- Provides `loadAll()` method with support for limit and query parameters
- Automatically adds timestamps and exchange/pair information if not present

The batch approach reduces database load for high-frequency data.

Sources: [src/service/persister.ts:83-156]()

## Persistence Workflow

The following sequence diagram illustrates how data moves through the persistence system:

```mermaid
sequenceDiagram
    participant TC as "Trading Component"
    participant P as "Persister<T>"
    participant DB as "MongoDB"
    
    TC->>P: persist(data)
    Note over P: Add to _persistQueue
    
    loop Every 10 seconds
        P->>P: Process _persistQueue
        opt Queue not empty
            P->>P: Convert data (add time/exchange/pair if needed)
            P->>DB: collection.insertMany(docs)
            alt Successful insertion
                Note over P: Empty _persistQueue
            else Error
                Note over P: Keep data in queue for retry
            end
        end
    end
    
    Note over TC,DB: Data Retrieval Flow
    
    TC->>P: loadAll(limit, query)
    P->>DB: find(selector)
    opt Apply limit
        P->>DB: count(selector)
        P->>DB: limit(n).skip(count-limit)
    end
    DB->>P: Return documents
    P->>P: Convert documents
    P->>TC: Return converted data
```

Sources: [src/service/persister.ts:86-112](), [src/service/persister.ts:114-154]()

## Database Connection

The system connects to MongoDB using the connection URL specified in the application configuration:

```typescript
export function loadDb(config: Config.IConfigProvider) {
    return mongodb.MongoClient.connect(config.GetString("MongoDbUrl"));
}
```

This connection is established during the application startup and is used throughout the system for data persistence.

Sources: [src/service/persister.ts:17-19]()

## HTTP API for Persisted Data

The `StandaloneHttpPublisher` class extends the persistence system by providing HTTP endpoints to access persisted data. It wraps a regular publisher and a persister implementation to enable data access through REST API endpoints.

Key features:
- Creates HTTP endpoints under the `/data/` path for each registered route
- Supports query parameters:
  - `max`: Maximum number of records to return
  - `start_time`: Filter records starting from a specific time
- Integrates with the messaging system's publish/subscribe mechanism

Example URL: `/data/trades?max=100&start_time=2023-01-01T00:00:00Z`

Sources: [src/service/web.ts:16-51]()

## Data Access Patterns

```mermaid
flowchart TD
    subgraph "Access Patterns"
        direction LR
        LP["Load Latest"] --> RP["RepositoryPersister.loadLatest()"]
        HP["Historical Data"] --> BP["Persister.loadAll()"]
        WA["Web Access"] --> SHP["StandaloneHttpPublisher"]
    end
    
    subgraph "Query Parameters"
        direction LR
        L["limit: number"] --> BP
        Q["query: Object"] --> BP
        MAX["max: number"] --> SHP
        ST["start_time: Date"] --> SHP
    end
    
    subgraph "DB Operations"
        RP --> F1["find().limit(1).sort({$natural: -1})"]
        BP --> F2["find(selector).limit(n).skip(m)"]
        SHP --> BP
    end
```

Sources: [src/service/persister.ts:42-55](), [src/service/persister.ts:86-112](), [src/service/web.ts:23-42]()

## Persistence Properties

The system automatically adds the following properties to persisted data if they're not already present:

| Property | Description | Added By |
|----------|-------------|----------|
| `time` | Timestamp when the data was created | Persister |
| `exchange` | Exchange identifier | RepositoryPersister, Persister |
| `pair` | Currency pair identifier | RepositoryPersister, Persister |

These properties serve as the basic identifiers for querying and retrieving data from the database.

Sources: [src/service/persister.ts:66-72](), [src/service/persister.ts:119-127]()

## Integration with the Overall System

The persistence layer integrates with other components of the Tribeca system:

1. **Trading Components** - Use persistence to store orders, trades, positions
2. **Market Data Components** - Persist market data for analysis and backtesting
3. **Configuration Components** - Store and retrieve system configuration
4. **Web UI** - Access persisted data through HTTP endpoints for display

For information about the messaging system that works alongside the persistence layer, see [Messaging Infrastructure](#2.3).

Sources: [src/service/persister.ts](), [src/service/web.ts]()

---

# Page: Backtesting

# Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service/backtest.ts](src/service/backtest.ts)

</details>



## Introduction

The backtesting system in Tribeca allows traders to evaluate trading strategies using historical market data without risking actual funds. This page documents the architecture and components of the backtesting functionality, explaining how it simulates market conditions, order execution, and position management to provide realistic performance metrics for strategy evaluation.

For information about the actual trading execution, see [Core Trading Service](#2.1) and [Quoting Engine](#4).

Sources: [src/service/backtest.ts:1-406]()

## Backtesting Architecture

The backtesting system in Tribeca simulates the entire trading environment, including market data feeds, order execution, and time progression. It replaces the live exchange gateways with simulated versions that process historical data and simulate order matching.

```mermaid
flowchart TD
    subgraph "Backtesting Components"
        BTP["BacktestTimeProvider"]
        BGW["BacktestGateway"]
        BGD["BacktestGatewayDetails"]
        BE["BacktestExchange"]
        BP["BacktestParameters"]
        BPR["BacktestPersister"]
    end
    
    subgraph "Interfaces"
        TP["IBacktestingTimeProvider"]
        IMDG["IMarketDataGateway"]
        IOEG["IOrderEntryGateway"]
        IPG["IPositionGateway"]
        IEDG["IExchangeDetailsGateway"]
    end
    
    subgraph "Trading System"
        QE["QuotingEngine"]
        FVE["FairValueEngine"]
        TB["Trading Broker"]
    end
    
    MD["Historical Market Data"] --> BGW
    BP --> BE
    
    BTP -.implements.-> TP
    BGW -.implements.-> IMDG
    BGW -.implements.-> IOEG
    BGW -.implements.-> IPG
    BGD -.implements.-> IEDG
    
    BE -->|combines| BGW
    BE -->|combines| BGD
    
    QE --> TB
    FVE --> QE
    TB --> BE
    
    BE -->|provides time simulation| BTP
```

Sources: [src/service/backtest.ts:33-322]()

## Time Simulation

The backtesting system uses a specialized time provider (`BacktestTimeProvider`) that simulates the passage of time. This allows the trading algorithms to operate in a controlled environment where time can be advanced as needed to process historical data.

```mermaid
sequenceDiagram
    participant BD as "Backtest Driver"
    participant BTP as "BacktestTimeProvider"
    participant BGW as "BacktestGateway"
    participant TS as "Trading System"
    
    BD->>BTP: create(startTime, endTime)
    loop For each historical data point
        BD->>BTP: scrollTimeTo(dataPointTime)
        BTP->>BTP: process immediates
        BTP->>BTP: process due timeouts
        BTP->>BGW: process market data
        BGW->>TS: trigger market data events
        TS->>BGW: send orders
        BGW->>BGW: match orders against market data
        BGW->>TS: trigger order updates
    end
```

The `BacktestTimeProvider` implements methods like `setTimeout`, `setInterval`, and `setImmediate` that mimic their standard JavaScript counterparts but operate in simulated time. When `scrollTimeTo()` is called, the provider executes any scheduled actions that would have occurred by that time.

Sources: [src/service/backtest.ts:33-81]()

## Market Simulation

The `BacktestGateway` simulates an exchange by:

1. Processing historical market data
2. Simulating order execution by matching against historical data
3. Tracking positions and holdings
4. Generating appropriate events for the trading system

### Order Matching Simulation

```mermaid
flowchart TD
    subgraph "Order Matching Process"
        MD["Market Data Input"]
        MT["Market Trade Input"]
        
        OM["tryToMatch()"]
        
        OB["Open Bid Orders"]
        OA["Open Ask Orders"]
        
        MD -->|for each market update| OM
        MT -->|for each trade| OM
        
        OB -->|orders to match| OM
        OA -->|orders to match| OM
        
        OM -->|unmatched orders| OB
        OM -->|unmatched orders| OA
        
        OM -->|order updates| OU["OrderUpdate Events"]
        OM -->|position changes| PC["Position Calculation"]
    end
```

The simulated order matching:
- Compares open orders against incoming market data
- Executes trades when price conditions are met
- Updates positions and generates order status updates
- Simulates partial fills when appropriate

Sources: [src/service/backtest.ts:83-252](), [src/service/backtest.ts:158-203]()

## Position Management

The `BacktestGateway` tracks simulated positions in both base and quote currencies through the backtest process:

| Position Component | Description |
|-------------------|-------------|
| `_baseAmount` | Available base currency (e.g., BTC) |
| `_baseHeld` | Base currency reserved in open orders |
| `_quoteAmount` | Available quote currency (e.g., USD) |
| `_quoteHeld` | Quote currency reserved in open orders |

These values are updated when:
- Orders are placed (currency is moved from available to held)
- Orders are canceled (held currency is returned to available)
- Orders are executed (currency is exchanged based on the trade)

The `recomputePosition()` method periodically triggers position updates to the trading system.

Sources: [src/service/backtest.ts:212-216](), [src/service/backtest.ts:218-219]()

## Backtest Configuration

Backtests are configured using `BacktestParameters`:

```mermaid
classDiagram
    class BacktestParameters {
        +startingBasePosition: number
        +startingQuotePosition: number
        +quotingParameters: QuotingParameters
        +id: string
    }
    
    class QuotingParameters {
        +mode: QuotingMode
        +fvModel: FairValueModel
        +width: number
        +size: number
        ... (other strategy parameters)
    }
    
    BacktestParameters --> QuotingParameters
```

The parameters define:
- Starting positions in base and quote currencies
- Strategy parameters via `quotingParameters`
- A unique identifier for the backtest run

Sources: [src/service/backtest.ts:278-283]()

## Backtest Execution Flow

```mermaid
flowchart TB
    subgraph "Backtest Execution"
        direction TB
        
        HD["Load Historical Data"] --> BP["Configure Backtest Parameters"]
        BP --> BE["Create BacktestExchange"]
        BE --> BTP["Create BacktestTimeProvider"]
        BE --> BGW["Create BacktestGateway"]
        
        BGW --> Run["Run Backtest"]
        Run --> Process["Process All Historical Data Points"]
        Process --> Results["Collect Results"]
    end
    
    subgraph "For Each Data Point"
        direction TB
        
        ST["Scroll Time to Data Point Time"] --> PMD["Process Market Data/Trades"] 
        PMD --> MO["Match Orders"]
        MO --> UP["Update Positions"]
    end
    
    Process --> "For Each Data Point"
```

During execution:
1. Historical data is loaded
2. A simulated exchange environment is created
3. The system processes each historical data point sequentially
4. Orders are matched against market data
5. Positions are updated
6. Results are collected

Sources: [src/service/backtest.ts:227-251]()

## Distributed Backtesting Server

Tribeca includes a dedicated server for running distributed backtests, allowing multiple parameter combinations to be evaluated in parallel.

```mermaid
flowchart TD
    subgraph "Backtest Server"
        EP["Express Server (Port 5001)"]
        
        Params["Load Parameter File"]
        Data["Load Market Data File"]
        
        EP -->|"/inputData" GET| ServeData["Serve Market Data"]
        EP -->|"/nextParameters" GET| ServeParams["Serve Next Parameter Set"]
        EP -->|"/result" POST| CollectResults["Collect & Save Results"]
        
        Params --> ServeParams
        Data --> ServeData
        CollectResults --> ResultFile["Results File"]
    end
    
    subgraph "Backtest Client 1"
        C1["Tribeca Backtest"]
    end
    
    subgraph "Backtest Client 2"
        C2["Tribeca Backtest"]
    end
    
    C1 -->|request data| ServeData
    C1 -->|request parameters| ServeParams
    C1 -->|submit results| CollectResults
    
    C2 -->|request data| ServeData
    C2 -->|request parameters| ServeParams
    C2 -->|submit results| CollectResults
```

### Server API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/inputData` | GET | Provides historical market data to clients |
| `/nextParameters` | GET | Serves the next parameter set for testing |
| `/result` | POST | Collects backtest results from clients |

The server tracks progress to allow resuming interrupted backtest batches and collects results in the specified result file.

Sources: [src/service/backtest.ts:329-402]()

## Persistence Simulation

The `BacktestPersister` class simulates data persistence during backtesting, implementing the same interfaces as the live system's persistence components. This allows the trading system to function normally while using pre-loaded historical data instead of database queries.

Sources: [src/service/backtest.ts:285-314]()

## Usage Example

To run a backtest:

1. Prepare historical market data file
2. Create a parameters file with strategy configurations to test
3. Start the backtest server with environment variables:
   - `MD_FILE`: path to market data file
   - `PARAM_FILE`: path to parameters file
   - `RESULT_FILE`: path to save results (optional)
   - `PROGRESS_FILE`: path to track progress (optional)
4. Connect backtest clients to the server to run tests
5. Analyze the collected results

Sources: [src/service/backtest.ts:329-402]()

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Gruntfile.js](Gruntfile.js)
- [README.md](README.md)
- [docs/web_ui_preview.png](docs/web_ui_preview.png)
- [npm-shrinkwrap.json](npm-shrinkwrap.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides detailed instructions for building and deploying the Tribeca cryptocurrency trading platform. It covers the build process, deployment options, and configuration requirements to get the system up and running. For information about the system architecture, refer to [System Architecture](#2).

## System Requirements

Tribeca has the following prerequisites for successful building and deployment:

- Node.js v7.8 or greater
- MongoDB v3 or greater
- TypeScript 2.2 or later
- Grunt build tool
- Forever (optional, for production deployment)

Sources: [README.md:9-9](), [README.md:33-33]()

## Build Process Overview

The build process for Tribeca involves compiling TypeScript code to JavaScript, copying static assets, and bundling client-side code. This process is automated using Grunt tasks.

```mermaid
flowchart TD
    subgraph "Build Process"
        TS["TypeScript Files"] --> TSC["TypeScript Compiler"]
        TSC --> JS["JavaScript Files"]
        Static["Static Assets"] --> Copy["Copy Task"]
        Copy --> Public["Public Assets"]
        JS --> Browserify["Browserify"]
        Browserify --> Bundle["Bundle.min.js"]
    end
```

Sources: [Gruntfile.js:1-82](), [package.json:43-49]()

### Grunt Tasks

Tribeca uses Grunt to automate its build process. The main tasks are:

1. **ts** - Compiles TypeScript files to JavaScript
   - **ts:service** - Compiles service-related files
   - **ts:admin** - Compiles admin interface files
2. **copy** - Copies static assets to the output directory
3. **browserify** - Bundles JavaScript files for the admin interface
4. **watch** - Monitors file changes and triggers appropriate tasks

The complete build can be run with:

```bash
grunt compile
```

Sources: [Gruntfile.js:74-81](), [Gruntfile.js:11-71]()

### TypeScript Compilation

TypeScript compilation is configured to output ES6 compatible JavaScript code. The source files are organized as:

- **Common files**: Shared code between service and admin components
- **Service files**: Backend trading service code
- **Admin files**: Frontend admin interface code

```mermaid
graph TD
    subgraph "Source Structure"
        SRC["src/"]
        COMMON["common/"] 
        SERVICE["service/"]
        ADMIN["admin/"]
        STATIC["static/"]
        
        SRC --> COMMON
        SRC --> SERVICE
        SRC --> ADMIN
        SRC --> STATIC
    end
    
    subgraph "Output Structure"
        OUT["tribeca/"]
        SERVICEOUT["service/"]
        ADMINJS["service/admin/js/"]
        ADMINASSETS["service/admin/"]
        
        OUT --> SERVICEOUT
        SERVICEOUT --> ADMINJS
        SERVICEOUT --> ADMINASSETS
    end
    
    COMMON --"ts:service"--> OUT
    SERVICE --"ts:service"--> OUT
    ADMIN --"ts:admin"--> ADMINJS
    STATIC --"copy"--> ADMINASSETS
    ADMINJS --"browserify"--> ADMINASSETS
```

Sources: [Gruntfile.js:3-7](), [Gruntfile.js:29-54](), [tsconfig.json:1-11]()

## Deployment Options

Tribeca provides three deployment options:

1. Docker Compose (recommended)
2. Docker
3. Manual installation

Each option is suitable for different environments and requirements.

### Docker Compose Deployment

This is the recommended method for deploying Tribeca, as it simplifies environment setup and configuration.

```mermaid
flowchart TD
    subgraph "Docker Compose Deployment"
        ENV["Edit env file"] --> COMPOSE["Run docker-compose up -d --build"]
        COMPOSE --> RUNNING["Containers Running"]
        RUNNING --> WEB["Access Web UI on port 3000"]
    end
```

**Steps:**

1. Install Docker Compose
2. Configure the `env` file with your exchange details, account information, and MongoDB credentials
3. Run `docker-compose up -d --build`
4. Verify containers are running with `docker-compose ps`

Sources: [README.md:11-17]()

### Docker Deployment

An alternative containerized deployment approach using Docker directly.

```mermaid
flowchart TD
    subgraph "Docker Deployment"
        DOCKER_MONGO["Run MongoDB container"] --> ENV["Edit env file"]
        ENV --> BUILD["Build Tribeca image"]
        BUILD --> RUN["Run Tribeca container"]
        RUN --> ACCESS["Access Web UI on port 3000"]
    end
```

**Steps:**

1. Install Docker (at least version 1.7.1)
2. Start a MongoDB container: `docker run -p 27017:27017 --name tribeca-mongo -d mongo`
3. Configure the `env` file with your settings
4. Build the Tribeca image: `docker build -t tribeca .`
5. Run the container: `docker run -p 3000:3000 --link tribeca-mongo:mongo --env-file ./env --name tribeca -d tribeca`

Sources: [README.md:19-29](), [Dockerfile:1-15]()

### Manual Installation

For users who prefer to run the application directly on their system without containerization.

```mermaid
flowchart TD
    subgraph "Manual Installation"
        PREREQ["Install Node.js, MongoDB, TypeScript, Grunt"] --> CLONE["Clone repository"]
        CLONE --> NPM["Run npm install"]
        NPM --> GRUNT["Run grunt compile"]
        GRUNT --> CD["Change to tribeca/service directory"]
        CD --> CONFIG["Create tribeca.json configuration"]
        CONFIG --> ENV["Set TRIBECA_CONFIG_FILE environment variable"]
        ENV --> RUN["Run forever start main.js"]
    end
```

**Steps:**

1. Install Node.js v7.8+, MongoDB v3+, TypeScript 2.2, Grunt, and optionally Forever
   ```bash
   npm install -g grunt-cli typescript forever
   ```
2. Clone the repository
3. Install dependencies: `npm install`
4. Compile the code: `grunt compile`
5. Navigate to the output directory: `cd tribeca/service`
6. Create a `tribeca.json` configuration file based on the provided samples
7. Set the `TRIBECA_CONFIG_FILE` environment variable to the full path of your `tribeca.json` file
8. Start the application: `forever start main.js`

Sources: [README.md:31-47]()

## Configuration

Proper configuration is essential for Tribeca to connect to exchanges and operate correctly.

### Configuration Methods

There are two primary ways to configure Tribeca:

1. **Environment Variables** (for Docker and Docker Compose deployments)
   - Configure through the `env` file

2. **Configuration File** (for manual deployment)
   - Create a `tribeca.json` file based on sample files
   - Set the `TRIBECA_CONFIG_FILE` environment variable

### Essential Configuration Parameters

| Parameter | Description | Required |
|-----------|-------------|----------|
| EXCHANGE | Which exchange to use (coinbase, hitbtc, okcoin, bitfinex, null) | Yes |
| TRIBECA_MODE | Operating mode (prod, dev) | Yes |
| MongoDbUrl | Connection URL for MongoDB | Yes |
| ShowAllOrders | Show all orders in UI (impacts performance) | No |
| TradedPair | Currency pair for trading | Yes |
| WebClientUsername | Username for web interface access | No |
| WebClientPassword | Password for web interface access | No |

Additionally, you need to configure exchange-specific settings including API keys and account details.

```mermaid
graph TD
    subgraph "Configuration Flow"
        CONFIG["Configuration"] --> ENV["Environment Variables"]
        CONFIG --> FILE["tribeca.json File"]
        ENV --> APP["Tribeca Application"]
        FILE --> APP
        APP --> EXCHANGE["Exchange Gateway"]
        APP --> MONGODB["MongoDB"]
        APP --> WEBUI["Web UI (Port 3000)"]
    end
```

Sources: [README.md:49-108]()

## Running the Application

After deployment, the application will be accessible through its web interface.

1. Access the web UI by connecting to port 3000 of the machine running Tribeca
2. If prompted, enter the configured WebClientUsername and WebClientPassword
3. Configure trading parameters through the UI
4. Click the currency pair button (e.g., "BTC/USD") to turn it green and start making markets

```mermaid
flowchart TD
    subgraph "Application Runtime"
        START["Start Tribeca"] --> WEBUI["Access Web UI (Port 3000)"]
        WEBUI --> AUTH["Authenticate (if configured)"]
        AUTH --> CONFIG["Configure Trading Parameters"]
        CONFIG --> TOGGLE["Enable Trading (Click Currency Pair Button)"]
        TOGGLE --> RUNNING["Trading Active"]
    end
```

Sources: [README.md:110-120](), [Dockerfile:11-11]()

## REST API Access

In addition to the web interface, Tribeca exposes a REST API that provides access to the same data available in the UI.

**Example Endpoint:**
- Market Data: `http://localhost:3000/data/md`

This API can be used for integrating with other applications or creating custom monitoring solutions.

Sources: [README.md:122-124]()

## Troubleshooting

Common issues and their solutions:

1. **Connection to MongoDB fails**
   - For Docker on Mac/Windows: Replace "tribeca-mongo" with the output of `boot2docker ip`
   - Verify MongoDB is running and accessible

2. **TypeScript compilation errors**
   - Ensure you're using a compatible version of TypeScript (2.2+)
   - Run `npm install` to ensure all dependencies are installed

3. **Exchange connectivity issues**
   - Verify API keys and credentials are correct
   - Check network connectivity to the exchange
   - Confirm the exchange's API is operational

Sources: [README.md:69-69]()