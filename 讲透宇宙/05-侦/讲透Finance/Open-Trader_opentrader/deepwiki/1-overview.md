<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Trader/opentrader · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/dull-drinks-allow.md](.changeset/dull-drinks-allow.md)
- [.changeset/four-papayas-hear.md](.changeset/four-papayas-hear.md)
- [.changeset/hungry-yaks-burn.md](.changeset/hungry-yaks-burn.md)
- [.changeset/pre.json](.changeset/pre.json)
- [.changeset/silly-lizards-grin.md](.changeset/silly-lizards-grin.md)
- [.changeset/slow-ways-doubt.md](.changeset/slow-ways-doubt.md)
- [.changeset/tender-seahorses-reply.md](.changeset/tender-seahorses-reply.md)
- [.changeset/wild-suns-refuse.md](.changeset/wild-suns-refuse.md)
- [.changeset/wild-wolves-camp.md](.changeset/wild-wolves-camp.md)
- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.github/images/logo-dark-rounded.png](.github/images/logo-dark-rounded.png)
- [.github/workflows/dev.yml](.github/workflows/dev.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [bin/docker-entry.sh](bin/docker-entry.sh)
- [docker-compose.yml](docker-compose.yml)
- [package.json](package.json)
- [packages/backtesting/package.json](packages/backtesting/package.json)
- [packages/bot-processor/package.json](packages/bot-processor/package.json)
- [packages/bot-store/package.json](packages/bot-store/package.json)
- [packages/bot-templates/package.json](packages/bot-templates/package.json)
- [packages/bot-templates/src/server/custom-strategies.ts](packages/bot-templates/src/server/custom-strategies.ts)
- [packages/bot/package.json](packages/bot/package.json)
- [packages/daemon/package.json](packages/daemon/package.json)
- [packages/daemon/src/index.ts](packages/daemon/src/index.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/trpc.ts](packages/daemon/src/trpc.ts)
- [packages/db/package.json](packages/db/package.json)
- [packages/event-bus/package.json](packages/event-bus/package.json)
- [packages/exchanges/package.json](packages/exchanges/package.json)
- [packages/indicators/package.json](packages/indicators/package.json)
- [packages/logger/package.json](packages/logger/package.json)
- [packages/prisma/package.json](packages/prisma/package.json)
- [packages/prisma/seed.mjs](packages/prisma/seed.mjs)
- [packages/processing/package.json](packages/processing/package.json)
- [packages/tools/package.json](packages/tools/package.json)
- [packages/trpc/package.json](packages/trpc/package.json)
- [packages/types/package.json](packages/types/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pro.Dockerfile](pro.Dockerfile)

</details>



OpenTrader is an open-source, self-hosted cryptocurrency trading bot platform that enables automated trading across multiple exchanges. It features built-in trading strategies, technical indicator integration, high-frequency trading capabilities, and support for 100+ exchanges through the CCXT library.

This page provides a high-level overview of the OpenTrader system architecture, its core components, and how they interact. For installation instructions, see [Getting Started](#1.3).

## System Architecture

OpenTrader is designed as a modular platform with several key subsystems organized in a monorepo structure. The platform follows a clean separation of concerns, with each package handling specific responsibilities.

```mermaid
flowchart TD
    User["User"] -->|interacts with| UI["UI / Web Interface"]
    User -->|commands| CLI["CLI Interface"]
    
    UI -->|requests| API["API Server (Fastify)"]
    CLI -->|commands| Platform["Platform"]
    
    API -->|calls| Platform
    
    subgraph "Core Components"
        Platform -->|manages| BotManager["BotManager"]
        Platform -->|uses| ExchangeProvider["ExchangeProvider"]
        Platform -->|uses| Database["Database (Prisma)"]
        
        BotManager -->|creates/manages| Bot["Bot Instances"]
        Bot -->|executes| Strategies["Trading Strategies"]
        Bot -->|processes| MarketData["Market Data"]
        
        Strategies -->|creates| SmartTrades["Smart Trades"]
        SmartTrades -->|executed on| ExchangeProvider
        
        ExchangeProvider -->|connects to| Exchanges["External Exchanges (CCXT)"]
        ExchangeProvider -->|provides| MarketData
    end
    
    Database -->|stores| BotConfig["Bot Configurations"]
    Database -->|stores| OrderData["Orders & Trades"]
    Database -->|stores| ExchangeAccounts["Exchange Accounts"]
```

Sources: [packages/daemon/src/index.ts](), [packages/daemon/src/server.ts](), [README.md]()

## Core Components

### Platform and Daemon

The Platform is the central orchestration component of OpenTrader. It's bootstrapped by the Daemon, which manages the API server lifecycle.

The Daemon handles:
- Starting and stopping the Platform
- Serving the API endpoints
- Managing the web UI

```mermaid
classDiagram
    class Daemon {
        -platform: Platform
        -server: ReturnType~createServer~
        +create(params): Promise~Daemon~
        +restart(): Promise~void~
        +shutdown(): Promise~void~
    }
    
    class Platform {
        -botManager: BotManager
        -exchangeProvider: ExchangeProvider
        +initialize(): Promise~void~
        +shutdown(): Promise~void~
    }
    
    Daemon --> Platform: manages
```

Sources: [packages/daemon/src/index.ts](), [packages/daemon/src/server.ts]()

### Trading Engine

The Trading Engine consists of the Bot, BotManager, and related components that implement the core trading logic.

```mermaid
flowchart TD
    BotManager["BotManager"] -->|creates/manages| Bot["Bot"]
    
    Bot -->|uses| BotTemplate["BotTemplate"]
    Bot -->|creates| Trades["Trades"]
    Bot -->|subscribes to| MarketData["Market Data"]
    
    BotTemplate -->|defines| Strategy["Trading Strategy"]
    BotTemplate -->|defines| RunPolicy["Run Policy"]
    
    Strategy -->|uses| EffectRunner["Effect Runner"]
    EffectRunner -->|executes effects like| UseDca["useDca"]
    UseDca -->|creates| SmartTrade["Smart Trade"]
    
    SmartTrade -->|executed by| Executor["Trade Executor"]
    Executor -->|places orders on| Exchange["Exchange"]
```

Sources: [packages/bot/package.json](), [packages/bot-templates/package.json]()

### Exchange Integration

The exchange integration layer provides a unified interface to interact with cryptocurrency exchanges using the CCXT library, as well as paper trading and backtesting capabilities.

```mermaid
flowchart TD
    ExchangeProvider["ExchangeProvider"] -->|creates & manages| ExchangeInstances["Exchange Instances"]
    
    ExchangeInstances -->|implements| IExchange["IExchange Interface"]
    
    IExchange -->|implemented by| CCXTExchange["CCXTExchange"]
    IExchange -->|implemented by| PaperExchange["PaperExchange"]
    IExchange -->|implemented by| MemoryExchange["MemoryExchange"]
    
    CCXTExchange -->|uses| CCXT["CCXT Library"]
    CCXTExchange -->|normalizes data with| Normalize["Normalize Functions"]
    
    CCXT -->|connects to| RealExchanges["Real Exchanges"]
    
    PaperExchange -->|simulates trading| Database["Database"]
    MemoryExchange -->|used for| Backtesting["Backtesting"]
```

Sources: [packages/exchanges/package.json]()

### Bot Templates and Strategies

OpenTrader comes with several built-in trading strategies and allows for custom strategy development:

| Strategy | Description | Implementation |
|----------|-------------|----------------|
| Grid | Creates a grid of buy and sell orders to profit from price fluctuations | `grid-bot.ts` |
| DCA (Dollar Cost Averaging) | Accumulates a position with multiple orders at different price levels | `dca.ts` |
| RSI | Places orders based on the Relative Strength Index (RSI) technical indicator | `rsi.ts` |
| Custom | Custom strategies can be implemented and loaded dynamically | `custom-strategies.ts` |

Sources: [packages/bot-templates/package.json](), [README.md](), [packages/bot-templates/src/server/custom-strategies.ts]()

### Market Data Pipeline

The market data pipeline handles the acquisition, processing, and storage of market data from exchanges.

```mermaid
flowchart LR
    Exchange["Exchange API"] -->|raw data| Streams["Data Streams"]
    
    subgraph "Data Streams"
        CandlesStream["CandlesStream"]
        OrderbookStream["OrderbookStream"]
        TickerStream["TickerStream"]
        TradesStream["TradesStream"]
        OrdersStream["OrdersStream"]
    end
    
    CandlesStream -->|processed by| CandlesAggregator["CandlesAggregator"]
    OrdersStream -->|processed by| OrderSynchronizer["OrderSynchronizer"]
    
    subgraph "Watchers"
        CandlesWatcher["CandlesWatcher"]
        OrderbookWatcher["OrderbookWatcher"]
        TickerWatcher["TickerWatcher"]
        TradesWatcher["TradesWatcher"]
    end
    
    CandlesWatcher -->|monitors| CandlesStream
    OrderbookWatcher -->|monitors| OrderbookStream
    TickerWatcher -->|monitors| TickerStream
    TradesWatcher -->|monitors| TradesStream
    
    Streams -->|consumed by| Bot["Bot Strategy"]
```

Sources: [packages/processing/package.json]()

### API and Server

The API server is implemented using Fastify with tRPC for type-safe API endpoints.

```mermaid
flowchart TD
    Client["Client Application"] -->|HTTP/WebSocket| Server["Fastify Server"]
    CLI["CLI"] -->|commands| Daemon["Daemon"]
    
    Server -->|hosts| TRPC["tRPC Router"]
    Server -->|serves| Frontend["Frontend Static Files"]
    
    Daemon -->|manages| Server
    Daemon -->|bootstraps| Platform["Trading Platform"]
    
    TRPC -->|defines endpoints for| BotRouter["Bot Router"]
    TRPC -->|defines endpoints for| ExchangeRouter["Exchange Router"]
    TRPC -->|defines endpoints for| GridBotRouter["Grid Bot Router"]
    
    BotRouter -->|creates/manages| Bots["Bot Instances"]
    ExchangeRouter -->|manages| ExchangeAccounts["Exchange Accounts"]
    
    TRPC -->|authenticated with| Context["Request Context"]
    Context -->|checks| AdminPassword["Admin Password"]
```

Sources: [packages/daemon/src/server.ts](), [packages/daemon/src/trpc.ts](), [packages/trpc/package.json]()

## Technical Stack

OpenTrader is built using modern JavaScript/TypeScript technologies:

| Component | Technology |
|-----------|------------|
| Language | TypeScript |
| Package Management | pnpm workspaces |
| Build System | Moon |
| API Server | Fastify |
| API Endpoints | tRPC |
| Database | Prisma with SQLite (default) |
| Exchange Integration | CCXT |
| Technical Indicators | technicalindicators library |
| Containerization | Docker |

Sources: [package.json](), [pnpm-lock.yaml](), [packages/prisma/package.json]()

## Database Schema

OpenTrader uses a relational database (SQLite by default) with the following core entities:

```mermaid
erDiagram
    User ||--o{ ExchangeAccount : "has"
    User ||--o{ Bot : "owns"
    User ||--o{ SmartTrade : "creates"
    
    ExchangeAccount ||--o{ Bot : "used by"
    ExchangeAccount ||--o{ SmartTrade : "executes"
    ExchangeAccount ||--o{ Order : "places"
    
    Bot ||--o{ SmartTrade : "initiates"
    Bot ||--o{ BotLog : "generates"
    
    SmartTrade ||--o{ Order : "contains"
    
    Bot {
        int id
        string type
        string template
        boolean enabled
        boolean processing
        json settings
        json state
    }
    
    SmartTrade {
        int id
        string type
        string status
        float quantity
        json settings
    }
    
    Order {
        int id
        string type
        string status
        float price
        float quantity
        string side
    }
```

Sources: [packages/prisma/package.json](), [packages/db/package.json]()

## Deployment Options

OpenTrader can be deployed in several ways:

1. **NPM Global Installation**:
   - Simplest deployment method
   - Install using `npm install -g opentrader`
   - Run with `opentrader` commands

2. **Docker Deployment**:
   - Containerized deployment
   - Uses Docker Compose for orchestration
   - Configurable via environment variables

3. **Development Setup**:
   - Clone the repository
   - Install dependencies with `pnpm install`
   - Run with development scripts

```mermaid
flowchart TD
    subgraph "NPM Installation"
        NpmInstall["npm install -g opentrader"]
        NpmConfig["Configure with CLI commands"]
        NpmRun["Run with 'opentrader' commands"]
    end
    
    subgraph "Docker Deployment"
        DockerCompose["docker-compose up"]
        DockerConfig["Configure with environment variables"]
        DockerVolumes["Data persistence with volumes"]
    end
    
    subgraph "Development Setup"
        GitClone["git clone"]
        PnpmInstall["pnpm install"]
        DevScripts["Run with 'pnpm dev'"]
    end
    
    NpmInstall --> NpmConfig --> NpmRun
    DockerCompose --> DockerConfig --> DockerVolumes
    GitClone --> PnpmInstall --> DevScripts
```

Sources: [README.md](), [Dockerfile](), [docker-compose.yml](), [.env.example]()

## Project Structure

OpenTrader is organized as a monorepo with multiple packages, each responsible for specific functionality:

| Package | Description |
|---------|-------------|
| `app` | Main application entry point |
| `packages/backtesting` | Backtesting functionality |
| `packages/bot` | Core trading bot implementation |
| `packages/bot-processor` | Processing for bot operations |
| `packages/bot-store` | Bot state management |
| `packages/bot-templates` | Strategy templates (Grid, DCA, RSI) |
| `packages/daemon` | API server and platform lifecycle |
| `packages/db` | Database access layer |
| `packages/event-bus` | Event-driven communication |
| `packages/exchanges` | Exchange integration layer |
| `packages/indicators` | Technical indicators implementation |
| `packages/logger` | Logging infrastructure |
| `packages/prisma` | Database schema and ORM |
| `packages/processing` | Market data processing |
| `packages/tools` | Shared utilities |
| `packages/trpc` | API endpoints and typesafe RPC |
| `packages/types` | Shared TypeScript types |

Sources: [package.json](), [pnpm-lock.yaml]()

---

