<!-- source: DeepWiki mcp.deepwiki.com · repo michaelgrosner/tribeca · page 1 Overview · fetched 2026-11-12 -->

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

