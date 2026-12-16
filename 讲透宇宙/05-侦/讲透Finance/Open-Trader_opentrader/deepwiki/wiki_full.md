# Page: Overview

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

# Page: Project Structure

# Project Structure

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
- [.github/images/logo.png](.github/images/logo.png)
- [.github/images/ui.png](.github/images/ui.png)
- [.github/workflows/dev.yml](.github/workflows/dev.yml)
- [.moon/toolchain.yml](.moon/toolchain.yml)
- [.moon/workspace.yml](.moon/workspace.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [bin/clean.sh](bin/clean.sh)
- [bin/docker-entry.sh](bin/docker-entry.sh)
- [docker-compose.yml](docker-compose.yml)
- [package.json](package.json)
- [packages/backtesting/package.json](packages/backtesting/package.json)
- [packages/bot-processor/package.json](packages/bot-processor/package.json)
- [packages/bot-store/package.json](packages/bot-store/package.json)
- [packages/bot-templates/package.json](packages/bot-templates/package.json)
- [packages/bot/package.json](packages/bot/package.json)
- [packages/daemon/package.json](packages/daemon/package.json)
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



This page documents the organization and structure of the OpenTrader repository, explaining the monorepo layout, package relationships, and key directories. For details about how these components interact functionally, see [System Architecture](#1.2).

## Monorepo Organization

OpenTrader is organized as a monorepo using pnpm workspaces and Moon build tool. This approach allows for modular development while maintaining everything in a single repository.

### Repository Structure Diagram

```mermaid
graph TD
    Root["Root (/)"] --> App["app/"]
    Root --> Packages["packages/"]
    Root --> Pro["pro/ (private)"]
    Root --> Config["Configuration Files"]
    
    Packages --> BacktestingPkg["backtesting"]
    Packages --> BotPkg["bot"]
    Packages --> BotProcessorPkg["bot-processor"]
    Packages --> BotStorePkg["bot-store"]
    Packages --> BotTemplatesPkg["bot-templates"]
    Packages --> DaemonPkg["daemon"]
    Packages --> DbPkg["db"]
    Packages --> EventBusPkg["event-bus"]
    Packages --> ExchangesPkg["exchanges"]
    Packages --> IndicatorsPkg["indicators"]
    Packages --> LoggerPkg["logger"]
    Packages --> PrismaPkg["prisma"]
    Packages --> ProcessingPkg["processing"]
    Packages --> ToolsPkg["tools"]
    Packages --> TrpcPkg["trpc"]
    Packages --> TsconfigPkg["tsconfig"]
    Packages --> TypesPkg["types"]
    
    Config --> PackageJson["package.json"]
    Config --> PnpmLock["pnpm-lock.yaml"]
    Config --> MoonConfig[".moon/"]
    Config --> DockerFiles["Dockerfile, docker-compose.yml"]
    Config --> GitHubActions[".github/workflows/"]
```

The repository is organized into three main workspace areas:

1. **app/**: Contains the main application entry point and CLI interface
2. **packages/**: Contains reusable modules that implement core functionality
3. **pro/**: Contains premium/private components (not publicly accessible)

Sources: [package.json](), [pnpm-lock.yaml:1-825](), [.moon/workspace.yml:10-17]()

## System Components to Code Mapping

This diagram maps the conceptual components of the system to their implementation in the codebase:

```mermaid
graph TD
    TradingBot["Trading Bot System"] --> BotClass["Bot class (packages/bot)"]
    TradingBot --> BotManager["BotManager (packages/bot)"]
    TradingBot --> Platform["Platform (packages/bot)"]
    
    Strategies["Trading Strategies"] --> BotTemplate["BotTemplate (packages/bot-templates)"]
    Strategies --> DCAStrategy["DCA Strategy (packages/bot-templates/src/templates/dca.ts)"]
    Strategies --> GridStrategy["Grid Strategy (packages/bot-templates/src/templates/grid-bot.ts)"]
    Strategies --> RSIStrategy["RSI Strategy (packages/bot-templates/src/templates/rsi.ts)"]
    
    ExchangeIntegration["Exchange Integration"] --> IExchange["IExchange (packages/exchanges)"]
    ExchangeIntegration --> CCXTExchange["CCXTExchange (packages/exchanges)"]
    ExchangeIntegration --> PaperExchange["PaperExchange (packages/exchanges)"]
    ExchangeIntegration --> MemoryExchange["MemoryExchange (packages/exchanges)"]
    
    APIServer["API Server"] --> Daemon["Daemon (packages/daemon)"]
    APIServer --> TRPCRouter["tRPC Router (packages/trpc)"]
    APIServer --> Fastify["Fastify Server (packages/daemon)"]
    
    Database["Database"] --> PrismaClient["Prisma Client (packages/prisma)"]
    Database --> DbModels["Database Models (packages/db)"]
```

Sources: [packages/bot/package.json:1-36](), [packages/bot-templates/package.json:1-32](), [packages/exchanges/package.json:1-30](), [packages/daemon/package.json:1-33](), [packages/prisma/package.json:1-31]()

## Package Dependency Structure

OpenTrader consists of multiple packages with specific dependencies. This organization allows for modular development and clear separation of concerns.

```mermaid
graph TD
    Bot["@opentrader/bot"] --> BotStore["@opentrader/bot-store"]
    Bot --> BotTemplates["@opentrader/bot-templates"]
    Bot --> Db["@opentrader/db"]
    Bot --> EventBus["@opentrader/event-bus"]
    Bot --> Exchanges["@opentrader/exchanges"]
    Bot --> Logger["@opentrader/logger"]
    Bot --> Processing["@opentrader/processing"]
    Bot --> Tools["@opentrader/tools"]
    
    BotTemplates --> BotProcessor["@opentrader/bot-processor"]
    BotTemplates --> Exchanges
    BotTemplates --> Logger
    BotTemplates --> Tools
    
    BotStore --> BotProcessor
    BotStore --> Db
    BotStore --> EventBus
    
    BotProcessor --> Exchanges
    BotProcessor --> Indicators["@opentrader/indicators"]
    BotProcessor --> Tools
    
    Exchanges --> Db
    Exchanges --> Tools
    
    Processing --> BotProcessor
    Processing --> BotTemplates
    Processing --> Db
    Processing --> Exchanges
    Processing --> Logger
    Processing --> Tools
    
    Trpc["@opentrader/trpc"] --> Backtesting["@opentrader/backtesting"]
    Trpc --> Bot
    Trpc --> BotProcessor
    Trpc --> BotTemplates
    Trpc --> Db
    Trpc --> EventBus
    Trpc --> Exchanges
    Trpc --> Prisma["@opentrader/prisma"]
    Trpc --> Processing
    Trpc --> Tools
    
    Daemon["@opentrader/daemon"] --> Bot
    Daemon --> Db
    Daemon --> Logger
    Daemon --> Trpc
    
    Db --> Prisma
```

Sources: [packages/bot/package.json:22-34](), [packages/trpc/package.json:19-35](), [packages/daemon/package.json:21-31](), [packages/bot-templates/package.json:25-30](), [packages/exchanges/package.json:25-28]()

## Core Package Descriptions

| Package | Description | Key Dependencies |
|---------|-------------|------------------|
| bot | Core trading bot implementation | bot-store, bot-templates, event-bus, exchanges |
| bot-templates | Pre-defined trading strategies | bot-processor, exchanges |
| bot-processor | Trading logic processing | exchanges, indicators, tools |
| exchanges | Exchange integrations using CCXT | db, tools |
| trpc | API endpoints | bot, exchanges, processing, tools |
| daemon | Server process management | fastify, bot, db, trpc |
| prisma | Database schema and client | prisma, zod |
| db | Database access layer | prisma |
| backtesting | Strategy backtesting engine | bot-processor, exchanges |

Sources: [pnpm-lock.yaml:160-581](), [packages/bot/package.json:22-34](), [packages/exchanges/package.json:25-28]()

## Trading Engine Components

The trading engine is implemented across several packages that work together to execute trading strategies:

```mermaid
graph TD
    Platform["Platform (bot)"] --> BotManager["BotManager (bot)"]
    Platform --> EventBus["EventBus (event-bus)"]
    
    BotManager --> Bot["Bot"]
    
    Bot --> BotTemplate["BotTemplate (bot-templates)"]
    Bot --> SmartTrade["SmartTrade (processing)"]
    Bot --> BotStore["BotStore (bot-store)"]
    
    BotTemplate --> DCA["DCA Strategy"]
    BotTemplate --> GridBot["Grid Bot Strategy"]
    BotTemplate --> RSI["RSI Strategy"]
    
    SmartTrade --> TradeExecutor["TradeExecutor"]
    
    TradeExecutor --> Exchange["Exchange Interface"]
    
    Exchange --> CCXTExchange["CCXT Exchange"]
    Exchange --> PaperExchange["Paper Exchange"]
    Exchange --> MemoryExchange["Memory Exchange"]
```

Sources: [packages/bot/package.json:22-34](), [packages/bot-templates/package.json:25-30](), [packages/exchanges/package.json:25-28](), [packages/processing/package.json:20-28]()

## Directory Structure

The project follows a well-defined directory structure to organize code:

```
/
├── app/                    # Main application and CLI
├── packages/               # Core packages
│   ├── backtesting/        # Backtesting engine
│   ├── bot/                # Bot core functionality
│   ├── bot-processor/      # Trading logic processing
│   ├── bot-store/          # Bot state management
│   ├── bot-templates/      # Trading strategies
│   ├── daemon/             # Server daemon
│   ├── db/                 # Database access
│   ├── event-bus/          # Event handling
│   ├── exchanges/          # Exchange integrations
│   ├── indicators/         # Technical indicators
│   ├── logger/             # Logging utilities
│   ├── prisma/             # Database schema and ORM
│   ├── processing/         # Data processing
│   ├── tools/              # Utility functions
│   ├── trpc/               # API endpoints
│   ├── tsconfig/           # TypeScript configuration
│   └── types/              # Type definitions
├── pro/                    # Premium features (private)
├── bin/                    # Scripts and binaries
├── .moon/                  # Moon build configuration
└── docker-compose.yml      # Docker Compose configuration
```

Sources: [README.md:153-157](), [CONTRIBUTING.md:127-131](), [package.json:6-9]()

## Build System and Tools

OpenTrader uses several tools to manage building, development, and deployment:

```mermaid
graph TD
    Moon["Moon Build Tool"] --> BuildScripts["Build Scripts"]
    Moon --> TaskRunning["Task Running"]
    Moon --> WorkspaceManagement["Workspace Management"]
    
    Pnpm["PNPM"] --> PackageManagement["Package Management"]
    Pnpm --> Workspaces["Workspaces"]
    
    TypeScript["TypeScript"] --> TypeChecking["Type Checking"]
    TypeScript --> Compilation["Code Compilation"]
    
    Docker["Docker"] --> Containerization["Containerization"]
    Docker --> DockerCompose["Docker Compose"]
    
    GitHub["GitHub Actions"] --> CI["Continuous Integration"]
```

### Build Scripts

The root `package.json` defines several scripts to streamline development:

- `dev`: Run development mode with Moon
- `build`: Build all packages
- `lint`: Run ESLint on codebase
- `test`: Run Vitest tests
- `typecheck`: Type check TypeScript code
- `release`: Build packages and create a release

Sources: [package.json:31-42](), [.moon/toolchain.yml:1-11](), [.moon/workspace.yml:1-30]()

## Deployment Options

OpenTrader provides several deployment options through Docker:

```mermaid
graph TD
    DockerCompose["docker-compose.yml"] --> DevEnv["Development Environment"]
    DockerCompose --> Monolith["Monolith Deployment"]
    DockerCompose --> Processor["Processor Service"]
    DockerCompose --> Frontend["Frontend Service"]
    DockerCompose --> Database["Database Service"]
    
    Dockerfile["Dockerfile"] --> CLIBuild["CLI Build"]
    
    ProDockerfile["pro.Dockerfile"] --> ProBuild["Pro Version Build"]
    
    DockerEntry["docker-entry.sh"] --> Migration["Database Migration"]
    DockerEntry --> Seeding["Database Seeding"]
    DockerEntry --> AppStart["App Startup"]
```

The `docker-compose.yml` file defines several services:

1. **dev**: Development environment
2. **monolith**: Complete application with all components
3. **processor**: Trading engine processor
4. **frontend**: User interface
5. **database**: PostgreSQL database (optional)

Sources: [docker-compose.yml:1-69](), [Dockerfile:1-61](), [pro.Dockerfile:1-68](), [bin/docker-entry.sh:1-16]()

## CLI and Entry Points

The OpenTrader CLI provides commands for interacting with the trading bot:

```mermaid
graph TD
    CLI["CLI (bin/cli.sh)"] --> Up["up (Start server)"]
    CLI --> Down["down (Stop server)"]
    CLI --> Trade["trade (Run strategy)"]
    CLI --> Backtest["backtest (Run backtest)"]
    CLI --> SetPassword["set-password (Set admin)"]
    
    Up --> Daemon["Daemon Service"]
    Trade --> Bot["Bot Management"]
    Backtest --> BacktestEngine["Backtesting Engine"]
```

Sources: [README.md:61-90](), [package.json:14-17]()

## Configuration

### Key Configuration Files

- **package.json**: Root package configuration and scripts
- **pnpm-lock.yaml**: Dependency lock file
- **.moon/workspace.yml**: Moon workspace configuration
- **.moon/toolchain.yml**: Moon toolchain configuration 
- **docker-compose.yml**: Docker Compose service definitions
- **.env**: Environment variables (from .env.example)

### Environment Variables

OpenTrader can be configured with several environment variables:

- `DATABASE_URL`: Database connection URL
- `ADMIN_PASSWORD`: Password for admin access
- `HOST`: Host to bind server (default: localhost)
- `PORT`: Port to run server on (default: 4000)
- `CCXT_VERBOSE`: CCXT library verbose logging
- `CUSTOM_STRATEGIES_PATH`: Path to custom strategies

Sources: [.env.example:1-15](), [package.json:10-30]()

## Database Schema

The database schema is defined using Prisma ORM. The main models include:

- **User**: User accounts
- **ExchangeAccount**: Exchange API credentials
- **Bot**: Bot configurations and state
- **SmartTrade**: Individual trades
- **Order**: Exchange orders

The database is automatically initialized with an admin user during setup via the seed script.

Sources: [packages/prisma/package.json:28-31](), [packages/prisma/seed.mjs:18-45]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/backtesting/src/exchange/memory-exchange.ts](packages/backtesting/src/exchange/memory-exchange.ts)
- [packages/bot-templates/src/server/custom-strategies.ts](packages/bot-templates/src/server/custom-strategies.ts)
- [packages/bot/src/bot.manager.ts](packages/bot/src/bot.manager.ts)
- [packages/bot/src/bot.ts](packages/bot/src/bot.ts)
- [packages/bot/src/platform.ts](packages/bot/src/platform.ts)
- [packages/bot/src/trade.manager.ts](packages/bot/src/trade.manager.ts)
- [packages/bot/src/trade.ts](packages/bot/src/trade.ts)
- [packages/daemon/src/index.ts](packages/daemon/src/index.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/trpc.ts](packages/daemon/src/trpc.ts)
- [packages/event-bus/src/index.ts](packages/event-bus/src/index.ts)
- [packages/exchanges/src/exchanges/ccxt/exchange.ts](packages/exchanges/src/exchanges/ccxt/exchange.ts)
- [packages/exchanges/src/exchanges/ccxt/normalize.ts](packages/exchanges/src/exchanges/ccxt/normalize.ts)
- [packages/exchanges/src/exchanges/ccxt/paper-exchange.ts](packages/exchanges/src/exchanges/ccxt/paper-exchange.ts)
- [packages/exchanges/src/types/exchange.interface.ts](packages/exchanges/src/types/exchange.interface.ts)
- [packages/exchanges/src/types/normalize.interface.ts](packages/exchanges/src/types/normalize.interface.ts)
- [packages/exchanges/src/utils/next/fetcher.ts](packages/exchanges/src/utils/next/fetcher.ts)
- [packages/types/src/exchange/index.ts](packages/types/src/exchange/index.ts)
- [packages/types/src/exchange/market-data/get-orderbook.ts](packages/types/src/exchange/market-data/get-orderbook.ts)
- [packages/types/src/exchange/market-data/get-ticker.ts](packages/types/src/exchange/market-data/get-ticker.ts)
- [packages/types/src/exchange/trade/place-market-order.ts](packages/types/src/exchange/trade/place-market-order.ts)
- [packages/types/src/exchange/trade/place-order.ts](packages/types/src/exchange/trade/place-order.ts)

</details>



This document describes the high-level architecture of OpenTrader, explaining the relationship between the major components of the system including the server layer, trading engine, exchange integration, and market data pipeline.

For information on setting up and running the system, see [Getting Started](#1.3). For detailed project structure and organization, see [Project Structure](#1.1).

## 1. System Overview

OpenTrader is built as a modular cryptocurrency trading bot platform with a layered architecture. The system consists of several key components that work together to enable automated trading strategies across different cryptocurrency exchanges.

```mermaid
graph TD
    User[User] -->|interacts with| API["API Server (Fastify)"]
    User -->|uses| CLI["CLI Interface"]
    
    API -->|drives| Platform["Platform"]
    CLI -->|controls| Platform
    
    Platform -->|manages| BotManager["Bot Manager"]
    Platform -->|manages| TradeManager["Trade Manager"]
    Platform -->|subscribes to| EventBus["Event Bus"]
    
    BotManager -->|creates/manages| Bot["Bot Instances"]
    TradeManager -->|executes| Trade["Trade Instances"]
    
    Bot -->|uses| ExchangeProvider["Exchange Provider"] 
    Trade -->|uses| ExchangeProvider
    
    ExchangeProvider -->|creates| CCXTExchange["CCXT Exchange"]
    ExchangeProvider -->|creates| PaperExchange["Paper Exchange"]
    ExchangeProvider -->|creates| MemoryExchange["Memory Exchange"]
    
    Bot -->|consumes| Markets["Markets Stream"]
    Bot -->|monitors| Orders["Orders Stream"]
    
    Platform -->|initializes| Markets
    Platform -->|initializes| Orders

    CCXTExchange -->|connects to| RealExchanges["Real Cryptocurrency Exchanges"]

    subgraph "Core Runtime"
        Platform
        BotManager
        TradeManager
        EventBus
        Markets
        Orders
    end
```

**Diagram: High-level System Architecture**

Sources: [packages/daemon/src/index.ts:27-78](), [packages/bot/src/platform.ts:20-229](), [packages/bot/src/bot.manager.ts:8-79]()

## 2. Core Components

### 2.1 Server and Daemon

The server layer is the entry point for user interactions with OpenTrader. It consists of:

- **Daemon**: Manages the lifecycle of the entire application including bootstrapping the platform and shutting it down gracefully.
- **Fastify Server**: Hosts the HTTP API and WebSocket connections for the frontend.
- **tRPC Router**: Provides type-safe API endpoints for bot management, exchange accounts, and trading.

```mermaid
graph TD
    Client[Client Application] -->|HTTP/WebSocket| FastifyServer["Fastify Server"]
    CLI[CLI] -->|commands| Daemon["Daemon"]
    
    Daemon -->|creates| FastifyServer
    Daemon -->|bootstraps| Platform["Platform"]
    
    FastifyServer -->|hosts| TRPC["tRPC Router"]
    FastifyServer -->|serves| Frontend["Frontend Static Files"]
    
    TRPC -->|authenticated with| Context["Request Context"]
    Context -->|checks| AdminPassword["Admin Password"]
    
    TRPC -->|defines endpoints for| BotMgmt["Bot Management"]
    TRPC -->|defines endpoints for| ExchMgmt["Exchange Management"]
    TRPC -->|defines endpoints for| TradeMgmt["Trade Management"]
    
    Platform -->|provides services to| TRPC
```

**Diagram: Server and Daemon Architecture**

Sources: [packages/daemon/src/server.ts:14-59](), [packages/daemon/src/index.ts:23-78](), [packages/daemon/src/trpc.ts:1-29]()

### 2.2 Platform

The Platform is the central orchestrator of the OpenTrader system, managing bot execution, market data streams, and trade execution.

Key responsibilities of the Platform include:
- Bootstrapping the trading system
- Managing event subscriptions
- Coordinating bot and trade lifecycles
- Handling cleanup of orphaned bots

```mermaid
classDiagram
    class Platform {
        -ordersStream: OrdersStream
        -marketStream: MarketsStream
        -botManager: BotManager
        -tradeManager: TradeManager
        +bootstrap()
        +shutdown()
        -cleanOrphanedBots()
        -loadCustomStrategies()
        -subscribeToEventBus()
    }
    class BotManager {
        -bots: Bot[]
        +start(id: number)
        +stop(id: number)
        +stopAll()
    }
    class TradeManager {
        -trades: Trade[]
        +place(id: number)
        +cancel(id: number)
    }
    class OrdersStream {
        +on(event, handler)
        +off(event, handler)
        +addExchangeAccount()
        +removeExchangeAccount()
    }
    class MarketsStream {
        +on(event, handler)
        +off(event, handler)
        +add(bot)
        +clean(bots)
    }
    
    Platform --> BotManager : manages
    Platform --> TradeManager : manages
    Platform --> OrdersStream : owns
    Platform --> MarketsStream : owns
    BotManager --> "0..*" Bot : manages
    TradeManager --> "0..*" Trade : manages
```

**Diagram: Platform Class Structure**

Sources: [packages/bot/src/platform.ts:20-229](), [packages/bot/src/bot.manager.ts:8-79](), [packages/bot/src/trade.manager.ts:7-59]()

### 2.3 Exchange Integration

OpenTrader connects to cryptocurrency exchanges through a flexible exchange integration layer. This layer abstracts the complexities of exchange APIs and provides a unified interface for trading operations.

```mermaid
graph TD
    ExchangeProvider["Exchange Provider"] -->|creates & manages| Exchange["IExchange Interface"]
    
    Exchange -->|implemented by| CCXTExchange["CCXTExchange"]
    Exchange -->|implemented by| PaperExchange["PaperExchange"]
    Exchange -->|implemented by| MemoryExchange["MemoryExchange"]
    
    CCXTExchange -->|uses| CCXT["CCXT Library"]
    CCXTExchange -->|uses| Normalize["Normalize Functions"]
    
    PaperExchange -->|extends| CCXTExchange
    PaperExchange -->|simulates on| Database[(Database)]
    
    MemoryExchange -->|simulates with| MarketSimulator["Market Simulator"]
    
    CCXT -->|connects to| RealExchanges["Real Cryptocurrency Exchanges"]
    
    ExchangeAccount["Exchange Account"] -->|credentials for| ExchangeProvider
    
    subgraph "Exchange Methods"
        Orders["Order Management"]
        MarketData["Market Data"]
        AccountData["Account Data"]
    end
    
    Exchange -->|provides| Orders
    Exchange -->|provides| MarketData
    Exchange -->|provides| AccountData
```

**Diagram: Exchange Integration Architecture**

Sources: [packages/exchanges/src/types/exchange.interface.ts:36-65](), [packages/exchanges/src/exchanges/ccxt/exchange.ts:60-255](), [packages/exchanges/src/exchanges/ccxt/paper-exchange.ts:50-379](), [packages/backtesting/src/exchange/memory-exchange.ts:35-212]()

The exchange integration layer consists of:

1. **IExchange Interface**: Defines a common interface for all exchange implementations with methods for:
   - Order management (placing, canceling, and querying orders)
   - Market data access (price, orderbook, trades, candles)
   - Account information (balances)

2. **Exchange Implementations**:
   - **CCXTExchange**: Real exchange integration using the CCXT library
   - **PaperExchange**: Paper trading implementation that simulates trading
   - **MemoryExchange**: Used for backtesting with historical data

3. **Normalize Functions**: Standardize data formats between CCXT and OpenTrader

Detailed functionality table:

| Exchange Type | Purpose | Real API Calls | Order Execution |
|---------------|---------|----------------|-----------------|
| CCXTExchange | Real trading | Yes | Real market orders |
| PaperExchange | Paper trading | Yes (for market data only) | Simulated in database |
| MemoryExchange | Backtesting | No | Simulated with historical data |

Sources: [packages/exchanges/src/types/normalize.interface.ts:37-134](), [packages/exchanges/src/exchanges/ccxt/normalize.ts:7-298]()

### 2.4 Trading Engine

The trading engine is responsible for executing trading strategies and managing bot lifecycles.

```mermaid
graph TD
    Bot["Bot"] -->|executes| Strategy["Trading Strategy"]
    Bot -->|uses| BotProcessing["Bot Processing"]
    Bot -->|monitors| MarketEvents["Market Events"]
    Bot -->|monitors| OrderEvents["Order Events"]
    
    Strategy -->|creates| SmartTrade["Smart Trade"]
    
    Trade["Trade"] -->|executes| SmartTradeExecutor["Smart Trade Executor"]
    Trade -->|monitors| TickerWatcher["Ticker Watcher"]
    
    SmartTrade -->|executed by| Trade
    
    SmartTradeExecutor -->|places orders via| Exchange["Exchange"]
    TickerWatcher -->|watches price via| Exchange
    
    MarketEvents -->|triggers| Bot
    OrderEvents -->|triggers| Bot
    OrderEvents -->|triggers| Trade
```

**Diagram: Trading Engine Components**

Sources: [packages/bot/src/bot.ts:28-202](), [packages/bot/src/trade.ts:24-128]()

Key components of the trading engine:

1. **Bot**: Represents a running trading bot with a specific strategy
   - Manages its own lifecycle (start/stop)
   - Processes market and order events
   - Uses a queue system to handle strategy execution

2. **Trade**: Handles the execution of smart trades
   - Monitors order status
   - Executes trading logic steps
   - Communicates with exchanges via IExchange interface

3. **BotProcessing**: Handles the processing of bot strategy logic
   - Applies strategy templates to market conditions
   - Creates and manages smart trades

### 2.5 Event System

OpenTrader uses an event-driven architecture for communication between components. The Event Bus is the central messaging system that enables loosely coupled interactions.

```mermaid
graph TD
    Platform["Platform"] -->|subscribes to| EventBus["Event Bus"]
    
    BotManager["Bot Manager"] -->|emits| EventBus
    Bot["Bot"] -->|emits| EventBus
    TradeManager["Trade Manager"] -->|emits| EventBus
    Trade["Trade"] -->|emits| EventBus
    
    EventBus -->|notifies| Platform
    EventBus -->|notifies| BotManager
    EventBus -->|notifies| TradeManager
    
    subgraph "Bot Events"
        StartBot["startBot"]
        StopBot["stopBot"]
        BotStarted["onBotStarted"]
        BotStopped["onBotStopped"]
    end
    
    subgraph "Trade Events"
        PlaceTrade["placeTrade"]
        CancelTrade["cancelTrade"]
        TradeCreated["onTradeCreated"]
        TradeCompleted["onTradeCompleted"]
    end
    
    subgraph "Exchange Account Events"
        AccountCreated["onExchangeAccountCreated"]
        AccountDeleted["onExchangeAccountDeleted"]
        AccountUpdated["onExchangeAccountUpdated"]
    end
    
    EventBus -->|dispatches| StartBot
    EventBus -->|dispatches| StopBot
    EventBus -->|dispatches| BotStarted
    EventBus -->|dispatches| BotStopped
    EventBus -->|dispatches| PlaceTrade
    EventBus -->|dispatches| CancelTrade
    EventBus -->|dispatches| TradeCreated
    EventBus -->|dispatches| TradeCompleted
    EventBus -->|dispatches| AccountCreated
    EventBus -->|dispatches| AccountDeleted
    EventBus -->|dispatches| AccountUpdated
```

**Diagram: Event Bus System**

Sources: [packages/event-bus/src/index.ts:19-43](), [packages/bot/src/platform.ts:147-219]()

The event system handles events such as:

- Bot lifecycle events (start, stop)
- Trade events (create, update, complete)
- Exchange account events (create, update, delete)
- Market data events (price changes, orderbook updates)

## 3. Data Flow Architecture

### 3.1 Market Data Pipeline

The Market Data Pipeline is responsible for collecting, processing, and distributing market data from exchanges to the trading strategies.

```mermaid
graph LR
    Exchange["Exchange API"] -->|raw data| DataStreams["Data Streams"]
    
    subgraph "Data Streams"
        MarketsStream["Markets Stream"]
        OrdersStream["Orders Stream"]
        CandlesStream["Candles Stream"]
        OrderbookStream["Orderbook Stream"]
        TickerStream["Ticker Stream"]
        TradesStream["Trades Stream"]
    end
    
    Exchange -->|candles| CandlesStream
    Exchange -->|orderbook| OrderbookStream
    Exchange -->|ticker| TickerStream
    Exchange -->|trades| TradesStream
    Exchange -->|orders| OrdersStream
    
    CandlesStream -->|aggregated into| MarketsStream
    OrderbookStream -->|aggregated into| MarketsStream
    TickerStream -->|aggregated into| MarketsStream
    TradesStream -->|aggregated into| MarketsStream
    
    MarketsStream -->|consumed by| Bot["Bot"]
    OrdersStream -->|consumed by| Bot
    MarketsStream -->|updates| BotStore["Bot Store"]
    
    Bot -->|reads from| BotStore
```

**Diagram: Market Data Pipeline**

Sources: [packages/bot/src/streams/markets.stream.js](), [packages/bot/src/streams/orders.stream.js]()

The market data pipeline consists of:

1. **Data Streams**: Collection of streams for different types of market data
   - CandlesStream: Price candlestick data
   - OrderbookStream: Order book depth data
   - TickerStream: Real-time price ticker data
   - TradesStream: Public trade data
   - OrdersStream: User's order updates

2. **Markets Stream**: Aggregates market data from multiple sources and distributes to bots

3. **Bot Store**: In-memory storage of market data for consumption by trading strategies

### 3.2 Order Execution Flow

```mermaid
sequenceDiagram
    participant Bot as Bot
    participant Trade as Trade
    participant Exchange as Exchange
    participant EventBus as Event Bus
    
    Bot->>Trade: Create SmartTrade
    Trade->>Exchange: Place Initial Order
    Exchange-->>Trade: Order Placed Confirmation
    Trade->>EventBus: Emit onTradeCreated
    
    loop Order Monitoring
        Exchange-->>Trade: Order Status Update
        Trade->>Trade: Process Status Change
        
        alt Order Filled
            Trade->>Exchange: Place Next Order (if any)
            Exchange-->>Trade: Next Order Confirmation
        end
    end
    
    alt Trade Complete
        Trade->>EventBus: Emit onTradeCompleted
        EventBus-->>Bot: Notify Trade Completion
    end
```

**Diagram: Order Execution Flow**

Sources: [packages/bot/src/trade.ts:24-128](), [packages/bot/src/bot.ts:28-202]()

The order execution flow involves:

1. **Bot** initiating a smart trade based on strategy conditions
2. **Trade** executing the smart trade by placing orders on the exchange
3. **Exchange** providing order status updates
4. **Trade** processing these updates and taking appropriate actions
5. **EventBus** notifying relevant components about trade status changes

## 4. Implementation Details

### 4.1 Exchange Interface

The `IExchange` interface defines the contract that all exchange implementations must follow:

```typescript
export interface IExchange {
  isPaper: boolean;
  ccxt: Exchange;
  exchangeCode: ExchangeCode;
  
  destroy: () => Promise<void>;
  loadMarkets: () => Promise<Record<string, Market>>;
  
  // Account methods
  accountAssets: () => Promise<IAccountAsset[]>;
  
  // Order methods
  placeOrder: (body: IPlaceOrderRequest) => Promise<IPlaceOrderResponse>;
  placeLimitOrder: (body: IPlaceLimitOrderRequest) => Promise<IPlaceLimitOrderResponse>;
  placeMarketOrder: (body: IPlaceMarketOrderRequest) => Promise<IPlaceMarketOrderResponse>;
  placeStopOrder: (body: IPlaceStopOrderRequest) => Promise<IPlaceStopOrderResponse>;
  cancelLimitOrder: (body: ICancelLimitOrderRequest) => Promise<ICancelLimitOrderResponse>;
  getLimitOrder: (body: IGetLimitOrderRequest) => Promise<IGetLimitOrderResponse>;
  getOpenOrders: (body: IGetOpenOrdersRequest) => Promise<IGetOpenOrdersResponse>;
  getClosedOrders: (body: IGetClosedOrdersRequest) => Promise<IGetClosedOrdersResponse>;
  
  // Market data methods
  getTicker: (symbol: string) => Promise<ITicker>;
  getMarketPrice: (params: IGetMarketPriceRequest) => Promise<IGetMarketPriceResponse>;
  getCandlesticks: (params: IGetCandlesticksRequest) => Promise<ICandlestick[]>;
  getSymbols: () => Promise<ISymbolInfo[]>;
  getSymbol: (params: IGetSymbolInfoRequest) => Promise<ISymbolInfo>;
  
  // Websocket methods
  watchOrders: (params?: IWatchOrdersRequest) => Promise<IWatchOrdersResponse>;
  watchCandles: (symbol: IWatchCandlesRequest) => Promise<ICandlestick[]>;
  watchTrades: (symbol: IWatchTradesRequest) => Promise<IWatchTradesResponse>;
  watchOrderbook: (symbol: string) => Promise<IOrderbook>;
  watchTicker: (symbol: string) => Promise<ITicker>;
}
```

Sources: [packages/exchanges/src/types/exchange.interface.ts:36-65]()

### 4.2 Bot Processing Model

The Bot class implements a queue-based processing model for handling market events:

```mermaid
flowchart TD
    A["Market Event"] -->|added to| B["Event Queue"]
    C["Order Event"] -->|added to| B
    B -->|processed by| D["Queue Handler"]
    D -->|executes| E["Bot Strategy"]
    E -->|may create| F["Smart Trade"]
    F -->|executed by| G["Trade Manager"]
    G -->|places orders on| H["Exchange"]
    
    subgraph "Bot Instance"
        B
        D
        E
    end
```

**Diagram: Bot Event Processing**

Sources: [packages/bot/src/bot.ts:28-202]()

The Bot processing model:

1. Receives market events (price changes, orderbook updates) and order events
2. Adds these events to a processing queue
3. Processes events in batches to prevent overloading
4. Executes trading strategy based on the events
5. Creates smart trades when strategy conditions are met
6. Monitors trade execution through order updates

## 5. Deployment Architecture

OpenTrader is designed to run as a daemon process with a web server component:

```mermaid
graph TD
    User["User Browser"] -->|HTTP/WebSocket| Server["Fastify Server"]
    CLI["Command Line Interface"] -->|Commands| Daemon["Daemon Process"]
    
    Daemon -->|starts/manages| Server
    Daemon -->|bootstraps| Platform["Trading Platform"]
    
    Platform -->|manages| Database[(Database)]
    Platform -->|connects to| Exchanges["Cryptocurrency Exchanges"]
    
    Server -->|serves| StaticFiles["Frontend UI"]
    Server -->|provides| API["tRPC API"]
    
    API -->|authenticated with| AdminPassword["Admin Password"]
    API -->|controls| Platform
```

**Diagram: Deployment Architecture**

Sources: [packages/daemon/src/index.ts:27-78](), [packages/daemon/src/server.ts:14-59]()

Key deployment components:

1. **Daemon Process**: Main application process that manages the entire system
2. **Fastify Server**: Web server that hosts the API and frontend
3. **Trading Platform**: Core trading engine that handles bot execution
4. **Database**: Stores configuration, orders, and trade history
5. **Frontend UI**: Web interface for controlling the system

## Summary

The OpenTrader architecture is built around the following key principles:

1. **Modularity**: Components are separated with clear interfaces
2. **Extensibility**: New exchange integrations and trading strategies can be added
3. **Event-driven**: Components communicate through an event bus
4. **Queue-based processing**: Prevents overloading during high-volume trading
5. **Abstraction layers**: Exchange integration is abstracted behind a common interface

This architecture allows OpenTrader to support multiple exchanges, trading strategies, and deployment configurations while maintaining a clean separation of concerns between system components.

Sources: [packages/bot/src/platform.ts:20-229](), [packages/daemon/src/index.ts:27-78](), [packages/exchanges/src/types/exchange.interface.ts:36-65]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.github/images/logo-dark-rounded.png](.github/images/logo-dark-rounded.png)
- [.github/images/logo.png](.github/images/logo.png)
- [.github/images/ui.png](.github/images/ui.png)
- [.github/workflows/dev.yml](.github/workflows/dev.yml)
- [.gitignore](.gitignore)
- [.moon/toolchain.yml](.moon/toolchain.yml)
- [.moon/workspace.yml](.moon/workspace.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [bin/clean.sh](bin/clean.sh)
- [bin/docker-entry.sh](bin/docker-entry.sh)
- [docker-compose.yml](docker-compose.yml)
- [packages/prisma/seed.mjs](packages/prisma/seed.mjs)
- [pro.Dockerfile](pro.Dockerfile)
- [scripts/release.mjs](scripts/release.mjs)
- [scripts/utils/generate-package-json.mjs](scripts/utils/generate-package-json.mjs)

</details>



This page provides instructions for setting up and running OpenTrader, including prerequisites, installation methods, configuration steps, and basic usage examples. For information about the system architecture, see [System Architecture](#1.2), and for details on project structure, refer to [Project Structure](#1.1).

## Prerequisites

Before installing OpenTrader, ensure your system meets the following requirements:

- **Node.js**: Version 22 or higher
- **NPM**: Latest version recommended

You can check your Node.js version with:

```bash
node -v
```

Sources: [README.md:64-65]()

## Installation Methods

OpenTrader can be installed in several ways depending on your needs. Choose the method that best suits your environment.

### Method 1: NPM Global Installation

The simplest method for most users is to install OpenTrader globally using NPM:

```bash
npm install -g opentrader
```

After installation, set an administrator password:

```bash
opentrader set-password <your-password>
```

Start the OpenTrader application:

```bash
opentrader up
```

The application will start the RPC server and listen on port 8000 by default. To run it as a daemon, use:

```bash
opentrader up -d
```

To stop the daemon:

```bash
opentrader down
```

Sources: [README.md:67-91]()

### Method 2: Docker Installation

OpenTrader can also be run using Docker for containerized deployment.

```mermaid
flowchart TD
    subgraph "Docker Deployment"
        B["Build Docker Image"] --> R["Run Container"]
        R --> V["Mount Volume for Persistence"]
        V --> E["Access Web UI on Port 5000"]
    end
```

1. Clone the repository:

```bash
git clone https://github.com/Open-Trader/opentrader.git
cd opentrader
```

2. Create and start the Docker container using docker-compose:

```bash
docker-compose up -d dev
```

This will:
- Build the Docker image using the Dockerfile
- Create a container named `opentrader-dev`
- Map port 5000 to the host
- Mount a volume for data persistence
- Set the default admin password to "opentrader"

You can access the OpenTrader UI at http://localhost:5000

Sources: [docker-compose.yml:1-31](), [Dockerfile:1-62](), [bin/docker-entry.sh:1-17]()

### Method 3: Development Setup

For contributors or developers who want to modify OpenTrader:

1. Ensure you have the required tools:
   - Node.js v22.12 or higher
   - PNPM v9.15 or higher
   - Moon CLI

2. Clone the repository:

```bash
git clone git@github.com:Open-Trader/opentrader.git
```

3. Create environment file:

```bash
cp .env.example .env
```

4. Install dependencies:

```bash
pnpm install
```

5. Run database migrations:

```bash
moon run prisma:migrate
```

6. Seed the database:

```bash
moon run prisma:seed
```

7. Build the project:

```bash
moon run :build
```

Sources: [CONTRIBUTING.md:1-68](), [.moon/toolchain.yml:1-12]()

## System Architecture Overview

The following diagram illustrates the core components and their relationships within OpenTrader:

```mermaid
flowchart TD
    User["User"] --"interacts with"--> UI["Web UI (localhost:8000)"]
    User --"uses"--> CLI["CLI Interface"]
    
    UI --"API calls"--> Server["API Server"]
    CLI --"commands"--> Server
    
    Server --"manages"--> TradingEngine["Trading Engine"]
    
    TradingEngine --"creates/manages"--> Bots["Bot Instances"]
    TradingEngine --"executes"--> Strategies["Trading Strategies"]
    TradingEngine --"uses"--> ExchangeConn["Exchange Connections"]
    
    ExchangeConn --"connects to"--> ExternalExchanges["External Exchanges"]
    
    Bots --"use"--> Config["Configuration Files"]
    
    Config --"includes"--> ExchangesFile["exchanges.json5"]
    Config --"includes"--> StrategiesFile["config.json5"]
    Config --"includes"--> EnvFile[".env"]
```

Sources: [README.md:14-30](), [README.md:153-158]()

## Configuration

After installation, you need to configure OpenTrader before use.

### Administrator Password

If you installed via NPM, you should have already set the admin password. If not, run:

```bash
opentrader set-password <your-password>
```

For Docker installation, the default password is "opentrader" (as specified in docker-compose.yml).

### Environment Variables

OpenTrader uses the following environment variables that can be configured in the `.env` file:

| Variable | Description | Default |
|----------|-------------|---------|
| DATABASE_URL | Path to the SQLite database | "file:../../../dev.db" |
| ADMIN_PASSWORD | Administrator password | "opentrader" |
| CCXT_VERBOSE | Logging level for CCXT (true/false) | "" |
| HOST | Host address to bind to | "localhost" |
| PORT | Port number to listen on | 4000 |
| CUSTOM_STRATEGIES_PATH | Full path to custom strategies directory | "" |

Sources: [.env.example:1-16]()

### Connecting to Exchanges

Create an `exchanges.json5` file by copying the sample:

```bash
cp exchanges.sample.json5 exchanges.json5
```

Then add your exchange API keys to this file. OpenTrader supports:
- OKX
- BYBIT
- BINANCE
- KRAKEN
- COINBASE
- GATEIO
- BITGET

```mermaid
flowchart LR
    subgraph "Exchange Configuration Flow"
        A["Create exchanges.json5"] --> B["Add API Keys"]
        B --> C["Restart OpenTrader"]
        C --> D["Exchange Available in UI/CLI"]
    end
```

Sources: [README.md:103-108]()

### Strategy Configuration

Create a `config.json5` file for your trading strategy configuration. Here's an example for the Grid strategy:

```json5
{
  // Grid strategy params
  settings: {
    highPrice: 70000, // upper price of the grid
    lowPrice: 60000, // lower price of the grid
    gridLevels: 20, // number of grid levels
    quantityPerGrid: 0.0001, // quantity in base currency per each grid
  },
  pair: "BTC/USDT",
  exchange: "DEFAULT",
}
```

OpenTrader currently supports the following strategies:
- `grid`: Grid trading strategy
- `dca`: Dollar-cost averaging strategy
- `rsi`: RSI-based strategy
- `custom`: Custom strategy (requires setup)

Sources: [README.md:110-128]()

## Using OpenTrader

After installation and configuration, you can interact with OpenTrader through either the web UI or CLI.

### Web UI

The web UI provides a graphical interface for managing bots, viewing statistics, and monitoring trades.

![UI Preview](.github/images/ui.png)

Access the OpenTrader UI at:
- NPM installation: http://localhost:8000
- Docker installation: http://localhost:5000

Sources: [README.md:94-100]()

### CLI Commands

The CLI provides powerful commands for managing OpenTrader:

#### Running a Backtest

To test a strategy against historical data:

```bash
opentrader backtest <strategy> --from <date> --to <date> -t <timeframe>
```

Example:

```bash
opentrader backtest grid --from 2024-03-01 --to 2024-06-01 -t 1h
```

For more accurate results, use a smaller timeframe (e.g., `1m`), though this will take longer to download data.

#### Running Live Trading

To start live trading with a strategy:

```bash
opentrader trade <strategy>
```

Example:

```bash
opentrader trade grid
```

To stop live trading:

```bash
opentrader stop
```

```mermaid
flowchart LR
    subgraph "Trading Flow"
        Config["Configure Strategy\n(config.json5)"] --> Backtest["Run Backtest\n(opentrader backtest)"]
        Backtest --> Analyze["Analyze Results"]
        Analyze --> Live["Start Live Trading\n(opentrader trade)"]
        Live --> Monitor["Monitor Performance"]
    end
```

Sources: [README.md:129-151]()

## Database Structure

OpenTrader uses SQLite as its default database to store user data, exchange accounts, bot configurations, and trading history. The database file is located at the path specified in the `DATABASE_URL` environment variable, with the default being `dev.db` in the root directory.

```mermaid
erDiagram
    User ||--o{ ExchangeAccount : "has many"
    User ||--o{ Bot : "owns many"
    ExchangeAccount ||--o{ Bot : "used by"
    Bot ||--o{ SmartTrade : "creates"
    SmartTrade ||--o{ Order : "contains"
    
    User {
        int id
        string email
        string displayName
        string role
    }
    
    ExchangeAccount {
        int id
        string exchange
        json credentials
    }
    
    Bot {
        int id
        string type
        string template
        boolean enabled
        json settings
        json state
    }
    
    SmartTrade {
        int id
        string type
        string status
        float quantity
    }
    
    Order {
        int id
        string type
        string status
        float price
        float quantity
    }
```

Sources: [packages/prisma/seed.mjs:18-45]()

## Troubleshooting

### Common Issues

1. **Command not found**: If you get "command not found" after NPM installation, ensure your NPM global bin directory is in your PATH.

2. **Database connection error**: If you encounter database connection issues, check if:
   - The `DATABASE_URL` is correctly set in your `.env` file
   - The database migrations have been run

3. **Exchange connection error**: If OpenTrader can't connect to an exchange:
   - Verify your API keys are correct in `exchanges.json5`
   - Check if the exchange is currently operational
   - Ensure your IP isn't restricted on the exchange's API settings

## Next Steps

After successfully setting up OpenTrader, consider:

1. Exploring different trading strategies - See [Trading Strategies](#2.2)
2. Learning about bot management - See [Bot Management](#2.1)
3. Understanding trade execution - See [Trade Execution](#2.3)
4. Setting up custom strategies - See [Custom Strategies](#2.4)

Sources: [README.md:25-30](), [README.md:153-158]()

---

# Page: Trading Engine

# Trading Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/bot-processor/src/types/bot/bot-template.type.ts](packages/bot-processor/src/types/bot/bot-template.type.ts)
- [packages/bot-templates/src/templates/grid-bot.ts](packages/bot-templates/src/templates/grid-bot.ts)
- [packages/bot-templates/src/templates/grid.ts](packages/bot-templates/src/templates/grid.ts)
- [packages/bot-templates/src/templates/index.ts](packages/bot-templates/src/templates/index.ts)
- [packages/bot-templates/src/templates/rsi.ts](packages/bot-templates/src/templates/rsi.ts)
- [packages/bot-templates/src/templates/test/buySell.ts](packages/bot-templates/src/templates/test/buySell.ts)
- [packages/bot-templates/src/templates/test/debug.ts](packages/bot-templates/src/templates/test/debug.ts)
- [packages/bot-templates/src/templates/test/rsi.ts](packages/bot-templates/src/templates/test/rsi.ts)
- [packages/bot-templates/src/templates/test/state.ts](packages/bot-templates/src/templates/test/state.ts)
- [packages/bot/src/bot.manager.ts](packages/bot/src/bot.manager.ts)
- [packages/bot/src/bot.ts](packages/bot/src/bot.ts)
- [packages/bot/src/platform.ts](packages/bot/src/platform.ts)
- [packages/bot/src/trade.manager.ts](packages/bot/src/trade.manager.ts)
- [packages/bot/src/trade.ts](packages/bot/src/trade.ts)
- [packages/db/src/types/bot-logs/bot-log.schema.ts](packages/db/src/types/bot-logs/bot-log.schema.ts)
- [packages/event-bus/src/index.ts](packages/event-bus/src/index.ts)
- [packages/processing/src/strategy/runPolicy.ts](packages/processing/src/strategy/runPolicy.ts)
- [packages/trpc/src/routers/private/bot/get-bot-logs/handler.ts](packages/trpc/src/routers/private/bot/get-bot-logs/handler.ts)
- [packages/trpc/src/routers/private/bot/get-strategies/handler.ts](packages/trpc/src/routers/private/bot/get-strategies/handler.ts)
- [packages/types/src/strategy-runner/context.ts](packages/types/src/strategy-runner/context.ts)

</details>



The Trading Engine is the core execution system of OpenTrader, responsible for defining, managing and executing trading bots and strategies. This document explains the architecture, components and execution flow of the trading engine, which is the central processing unit that turns trading strategies into actual orders on cryptocurrency exchanges.

For information about Exchange Integration, see [Exchange Integration](#3). For details on the Market Data Pipeline that feeds data to the Trading Engine, see [Market Data Pipeline](#4).

## Overview

The Trading Engine consists of several interconnected components that work together to execute trading strategies based on market data. At its core, the engine uses a generator-based approach for strategy definition, allowing for clear, sequential trading logic while handling asynchronous operations.

```mermaid
flowchart TD
    subgraph "Trading Engine"
        Platform["Platform"] -->|"manages"| BotManager["BotManager"]
        Platform -->|"manages"| TradeManager["TradeManager"]
        Platform -->|"manages"| Markets["MarketsStream"]
        Platform -->|"manages"| Orders["OrdersStream"]
        
        BotManager -->|"creates/manages"| Bot["Bot instances"]
        TradeManager -->|"creates/manages"| Trade["Trade instances"]
        
        Bot -->|"executes"| Strategy["Trading Strategy"]
        Bot -->|"creates"| SmartTrade["Smart Trade"]
        Bot -->|"listens to"| Markets
        Bot -->|"listens to"| Orders
        
        Trade -->|"executes"| SmartTrade
        
        EventBus["Event Bus"] <-->|"events"| Platform
        EventBus <-->|"events"| Bot
        EventBus <-->|"events"| TradeManager
    end
    
    subgraph "External Systems"
        Markets -->|"receives data from"| ExchangeIntegration["Exchange Integration"]
        Orders -->|"receives data from"| ExchangeIntegration
        Trade -->|"places orders via"| ExchangeIntegration
        
        Bot -->|"stores data in"| Database["Database"]
        TradeManager -->|"stores data in"| Database
    end
```

Sources: [packages/bot/src/platform.ts:20-229](), [packages/bot/src/bot.manager.ts:8-79](), [packages/bot/src/bot.ts:28-202](), [packages/bot/src/trade.manager.ts:7-58]()

## Core Components

### Platform

The Platform class serves as the main entry point and orchestrator for the Trading Engine. It initializes and manages all other components, handles loading of custom strategies, and subscribes to system-wide events.

```mermaid
classDiagram
    class Platform {
        -ordersStream: OrdersStream
        -marketStream: MarketsStream
        -botManager: BotManager
        -tradeManager: TradeManager
        +bootstrap()
        +shutdown()
        +stopEnabledBots()
        +cleanOrphanedBots()
        +loadCustomStrategies()
    }
    
    Platform --> BotManager
    Platform --> TradeManager
    Platform --> OrdersStream
    Platform --> MarketsStream
```

Key responsibilities:
- Bootstrapping the entire trading system
- Loading custom trading strategies
- Managing bot lifecycle events 
- Gracefully shutting down the system
- Cleaning up orphaned bots after unexpected shutdowns

Sources: [packages/bot/src/platform.ts:20-229]()

### BotManager

The BotManager is responsible for creating, starting, and stopping bot instances. It maintains a collection of all running bots and orchestrates their lifecycle.

```typescript
export class BotManager {
  bots: Bot[] = [];
  
  async start(id: number) { /* ... */ }
  async stop(id: number) { /* ... */ }
  async stopAll() { /* ... */ }
}
```

Sources: [packages/bot/src/bot.manager.ts:8-79]()

### Bot

The Bot class represents a single trading bot instance. It encapsulates a trading strategy, processes market events, and makes trading decisions.

```mermaid
flowchart TB
    subgraph "Bot Instance"
        BotClass["Bot"] -->|"executes"| Strategy["Strategy"]
        BotClass -->|"manages"| Queue["Event Queue"]
        BotClass -->|"listens to"| MarketEvents["Market Events"]
        BotClass -->|"listens to"| OrderEvents["Order Events"]
        
        Queue -->|"processes"| EventHandler["queueHandler()"]
        EventHandler -->|"runs"| BotProcessor["BotProcessing"]
        
        MarketEvents -->|"triggers"| DecisionMaker["strategyDecisionMaker()"]
        OrderEvents -->|"triggers"| DecisionMaker
        
        DecisionMaker -->|"enqueues events"| Queue
    end
```

Key aspects:
- Loads and executes the appropriate trading strategy
- Processes market events through a queue to prevent race conditions
- Makes decisions on when to execute the strategy based on watchers and run policies
- Emits events during its lifecycle (start, stop, trade creation)

Sources: [packages/bot/src/bot.ts:28-202]()

### TradeManager and Trade

The TradeManager coordinates the creation, execution, and cancellation of trades across the system. The Trade class represents a specific trade being executed on an exchange.

```mermaid
classDiagram
    class TradeManager {
        -trades: Trade[]
        +place(id: number)
        +cancel(id: number)
    }
    
    class Trade {
        -smartTrade: SmartTradeWithOrders
        -exchange: IExchange
        -queue: QueueObject
        +place()
        +cancel()
        +next()
    }
    
    TradeManager "1" --> "*" Trade : manages
    Trade --> SmartTradeExecutor : uses
```

Key responsibilities:
- TradeManager: Maintains a collection of active trades and coordinates their execution
- Trade: Handles the execution logic for a specific trade, including order placement and monitoring

Sources: [packages/bot/src/trade.manager.ts:7-58](), [packages/bot/src/trade.ts:17-128]()

### Event Bus

The Event Bus facilitates communication between components using a publish-subscribe pattern. It enables loose coupling between the Platform, BotManager, Bots, and other system components.

Key events:
- Bot lifecycle events: `startBot`, `onBotStarted`, `stopBot`, `onBotStopped`
- Trade events: `placeTrade`, `onTradeCreated`, `onTradeCompleted`
- Exchange account events: `onExchangeAccountCreated`, `onExchangeAccountUpdated`

Sources: [packages/event-bus/src/index.ts:22-43]()

## Bot Templates and Strategies

### BotTemplate Interface

The BotTemplate interface defines the structure and metadata for trading strategies. It leverages TypeScript's type system to provide a standardized way to define bot behaviors.

```typescript
export interface BotTemplate<T extends IBotConfiguration> {
  (ctx: TBotContext<T>): Generator<unknown, unknown>;
  displayName?: string;
  description?: string;
  requiredHistory?: number | ((botConfig: T) => number | undefined);
  timeframe?: BarSize | null | ((botConfig: T) => BarSize | null | undefined);
  schema: ZodObject<any, any, any>;
  hidden?: boolean;
  watchers?: {
    watchTrades?: WatchCondition<T>;
    watchOrderbook?: WatchCondition<T>;
    watchTicker?: WatchCondition<T>;
    watchCandles?: WatchCondition<T>;
  };
  runPolicy?: {
    onCandleClosed?: boolean | ((botConfig: T) => boolean);
    onPublicTrade?: boolean | ((botConfig: T) => boolean);
    onOrderbookChange?: boolean | ((botConfig: T) => boolean);
    onTickerChange?: boolean | ((botConfig: T) => boolean);
    onOrderFilled?: boolean | ((botConfig: T) => boolean);
    onTradeCompleted?: boolean | ((botConfig: T) => boolean);
  };
}
```

Key components:
- **Main function**: A generator function that defines the strategy logic
- **Metadata**: `displayName`, `description`, and `hidden` properties for UI presentation
- **Schema**: Zod schema defining the configuration parameters
- **Watchers**: Define which market data the strategy needs to watch
- **Run policy**: Define when the strategy should execute based on event types

Sources: [packages/bot-processor/src/types/bot/bot-template.type.ts:6-102]()

### Built-in Strategies

OpenTrader provides several built-in strategies that traders can use and customize:

| Strategy | Description | Key Features |
|----------|-------------|--------------|
| Grid Bot | Places buy and sell orders at predetermined intervals | Capitalizes on market volatility and price fluctuations |
| RSI | Relative Strength Index-based strategy | Buys when RSI is oversold, sells when overbought |
| DCA | Dollar Cost Averaging | Accumulates assets by buying at regular intervals |

Here's an example of the Grid Bot strategy implementation:

```mermaid
flowchart TB
    subgraph "Grid Bot Strategy"
        Grid["grid()"] -->|"wraps"| GridBot["gridBot()"]
        Grid -->|"calculates"| GridLines["calcGridLines()"]
        
        GridBot -->|"uses"| Exchange["useExchange()"]
        GridBot -->|"uses"| SmartTrade["useSmartTrade()"]
        GridBot -->|"cancels trades on stop"| CancelTrade["cancelSmartTrade()"]
        
        GridLines -->|"creates"| BuyOrders["Buy orders at grid levels"]
        GridLines -->|"creates"| SellOrders["Sell orders at grid levels"]
    end
```

Sources: [packages/bot-templates/src/templates/index.ts:1-5](), [packages/bot-templates/src/templates/grid-bot.ts:13-79](), [packages/bot-templates/src/templates/grid.ts:11-49](), [packages/bot-templates/src/templates/rsi.ts:9-129]()

### Strategy Run Policies

Run policies determine when a strategy should execute based on market events. The `shouldRunStrategy` function evaluates whether a given event should trigger strategy execution.

```typescript
// Example run policy from RSI strategy
rsi.runPolicy = {
  onCandleClosed: true
};

// Example run policy from Grid Bot
gridBot.runPolicy = {
  onTradeCompleted: true
};
```

Event types that can trigger strategy execution:
- `onCandleClosed`: When a new candle is formed
- `onPublicTrade`: When a new trade occurs on the market
- `onOrderbookChange`: When the orderbook changes
- `onTickerChange`: When the ticker price updates
- `onOrderFilled`: When an order placed by the bot is filled
- `onTradeCompleted`: When a trade is completed

Sources: [packages/types/src/strategy-runner/context.ts:20-28](), [packages/processing/src/strategy/runPolicy.ts:15-39]()

## Execution Flow

### Bot Lifecycle

The bot lifecycle consists of three main phases: start, process, and stop.

```mermaid
sequenceDiagram
    participant User
    participant Platform
    participant BotManager
    participant Bot
    participant Strategy
    participant TradeManager
    
    User->>Platform: Start Bot
    Platform->>EventBus: emit "startBot"
    EventBus->>BotManager: start(botId)
    BotManager->>Bot: new Bot()
    BotManager->>Bot: start()
    
    Bot->>EventBus: emit "onBeforeBotStarted"
    Bot->>Strategy: process("start")
    Strategy-->>Bot: Pending Trades
    Bot->>EventBus: emit "placeTrade"
    EventBus->>TradeManager: place(tradeId)
    Bot->>Bot: Subscribe to events
    Bot->>EventBus: emit "onBotStarted"
    
    loop While Bot is running
        EventBus->>Bot: Market/Order event
        Bot->>Bot: strategyDecisionMaker()
        Bot->>Bot: Queue event
        Bot->>Strategy: process(event)
        Strategy-->>Bot: Pending Trades
        Bot->>EventBus: emit "placeTrade"
    end
    
    User->>Platform: Stop Bot
    Platform->>EventBus: emit "stopBot"
    EventBus->>BotManager: stop(botId)
    BotManager->>Bot: stop()
    
    Bot->>EventBus: emit "onBeforeBotStopped"
    Bot->>Bot: Unsubscribe from events
    Bot->>Strategy: process("stop")
    Bot->>Bot: Disable bot in database
    Bot->>EventBus: emit "onBotStopped"
```

Sources: [packages/bot/src/bot.ts:145-201](), [packages/bot/src/platform.ts:149-220]()

### Event Processing

Bots process events through a queue system to prevent race conditions and ensure sequential processing. The strategyDecisionMaker function determines which events should trigger strategy execution based on watchers and run policies.

1. Event is received (market event, order event, or trade event)
2. The event is passed to strategyDecisionMaker
3. If the event matches the bot's watchers and run policies, it's added to the queue
4. The queue processor executes the strategy with the event context
5. Any resulting trades are sent to the TradeManager for execution

Sources: [packages/bot/src/bot.ts:78-143]()

### Trade Execution

Trade execution follows these steps:

1. A bot creates a SmartTrade through its strategy
2. The TradeManager places the trade on the exchange
3. The Trade instance monitors market events and order status
4. When conditions are met (e.g., orders filled), the Trade executes the next step
5. When the trade is completed, it emits an onTradeCompleted event

```mermaid
flowchart TB
    subgraph "Trade Execution Flow"
        Bot["Bot"] -->|"creates"| SmartTrade["SmartTrade"]
        Bot -->|"emits"| PlaceTradeEvent["placeTrade event"]
        
        EventBus["Event Bus"] -->|"handles"| PlaceTradeEvent
        EventBus -->|"notifies"| TradeManager["TradeManager"]
        
        TradeManager -->|"creates"| Trade["Trade instance"]
        Trade -->|"places on"| Exchange["Exchange"]
        
        Exchange -->|"order events"| OrdersStream["OrdersStream"]
        OrdersStream -->|"notifies"| Trade
        
        TickerWatcher["TickerWatcher"] -->|"ticker events"| Trade
        
        Trade -->|"processes events via"| Queue["Queue"]
        Queue -->|"executes"| SmartTradeExecutor["SmartTradeExecutor"]
        
        SmartTradeExecutor -->|"updates"| SmartTrade
        SmartTradeExecutor -->|"completed? emits"| TradeCompletedEvent["onTradeCompleted event"]
    end
```

Sources: [packages/bot/src/trade.ts:24-127](), [packages/bot/src/trade.manager.ts:20-58]()

## Integration with Other Systems

### Market Data Streams

The Trading Engine consumes market data through two primary streams:

1. **MarketsStream**: Provides real-time market data like candles, tickers, and trades
2. **OrdersStream**: Tracks order status changes from exchanges

Bots subscribe to these streams based on their watchers configuration and process relevant events according to their run policies.

Sources: [packages/bot/src/platform.ts:30-34]()

### Exchange Integration

The Trading Engine interacts with exchanges through the exchangeProvider, which creates and manages exchange instances. The Trade class uses these exchange instances to place and monitor orders.

Sources: [packages/bot/src/trade.ts:29]()

### Database Interaction

The Trading Engine persists bot and trade state to the database using the xprisma client. This includes:

- Storing bot configuration and state
- Tracking trade status and orders
- Logging bot activity for analysis

Sources: [packages/bot/src/bot.ts:152-156](), [packages/bot/src/bot.ts:190-194]()

## Bot Templates Example

Below is a simplified example of how a trading strategy is defined using the BotTemplate interface:

```typescript
// RSI Strategy example
export function* rsi(ctx: TBotContext<RsiParams, RsiState>) {
  const { config: { settings: params }, state } = ctx;

  if (ctx.onStart) {
    logger.info(params, "[RSI] Bot started with params");
    return;
  }

  if (ctx.onStop) {
    logger.info("[RSI] Bot stopped");
    yield cancelSmartTrade();
    return;
  }

  // Initialize state if needed
  if (!state.trend) {
    state.trend = {
      direction: "none",
      duration: 0,
      persisted: false,
      adviced: false,
    };
  }

  // Get RSI value using effect
  const rsi: number = yield useRSI(params.periods);
  
  // Execute trading logic based on RSI value
  if (rsi > params.high) {
    // ... Handle high RSI (potential sell)
    yield sell({ quantity: params.quantity, orderType: "Market" });
  } else if (rsi < params.low) {
    // ... Handle low RSI (potential buy)
    yield buy({ quantity: params.quantity, orderType: "Market" });
  }
}

// Strategy metadata
rsi.displayName = "RSI Strategy";
rsi.schema = z.object({
  high: z.number().min(0).max(100).default(70),
  low: z.number().min(0).max(100).default(30),
  periods: z.number().positive().default(14),
  persistence: z.number().positive().default(1),
  quantity: z.number().positive().default(0.0001),
});
rsi.requiredHistory = 15;
rsi.runPolicy = { onCandleClosed: true };
rsi.watchers = { watchCandles: ({ symbol }) => symbol };
```

Sources: [packages/bot-templates/src/templates/rsi.ts:9-117]()

## Conclusion

The Trading Engine is the core of OpenTrader, orchestrating the execution of trading strategies based on market data. It uses a generator-based approach for defining strategies, which allows for clear, sequential trading logic while handling asynchronous operations. The main components—Platform, BotManager, Bot, and TradeManager—work together to manage the bot lifecycle, process market events, and execute trades on exchanges.

For more detailed information about specific aspects of the Trading Engine, refer to the following pages:
- [Bot Management](#2.1) - Detailed explanation of bot lifecycle and management
- [Trading Strategies](#2.2) - Information about strategy definition and built-in strategies
- [Trade Execution](#2.3) - Details on how trades are executed and managed

---

# Page: Bot Management

# Bot Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/bot/src/bot.manager.ts](packages/bot/src/bot.manager.ts)
- [packages/bot/src/bot.ts](packages/bot/src/bot.ts)
- [packages/bot/src/platform.ts](packages/bot/src/platform.ts)
- [packages/bot/src/trade.manager.ts](packages/bot/src/trade.manager.ts)
- [packages/bot/src/trade.ts](packages/bot/src/trade.ts)
- [packages/event-bus/src/index.ts](packages/event-bus/src/index.ts)
- [packages/trpc/src/index.ts](packages/trpc/src/index.ts)
- [packages/trpc/src/routers/private/bot/create-bot/handler.ts](packages/trpc/src/routers/private/bot/create-bot/handler.ts)
- [packages/trpc/src/routers/private/bot/start-bot/handler.ts](packages/trpc/src/routers/private/bot/start-bot/handler.ts)
- [packages/trpc/src/routers/private/bot/stop-bot/handler.ts](packages/trpc/src/routers/private/bot/stop-bot/handler.ts)
- [packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts](packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts)
- [packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts](packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts)
- [packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts](packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts)

</details>



## Purpose and Scope

This document explains the bot management system in OpenTrader, focusing on how trading bots are created, started, stopped, and managed throughout their lifecycle. The bot management components are responsible for orchestrating the execution of trading strategies and maintaining the state of trading bots within the system.

For information about specific trading strategies and how to implement them, see [Trading Strategies](#2.2).

## Bot Management Architecture

The bot management system in OpenTrader is structured around three primary components: the Platform, BotManager, and individual Bot instances. These components work together to manage the lifecycle of trading bots from creation to termination.

```mermaid
graph TD
    subgraph "Bot Management Architecture"
        Platform["Platform"] -->|"manages"| BotManager["BotManager"]
        Platform -->|"initializes"| OrdersStream["OrdersStream"]
        Platform -->|"initializes"| MarketsStream["MarketsStream"]
        Platform -->|"subscribes to"| EventBus["EventBus"]
        
        BotManager -->|"creates/manages"| Bot1["Bot Instance 1"]
        BotManager -->|"creates/manages"| Bot2["Bot Instance 2"]
        BotManager -->|"creates/manages"| BotN["Bot Instance N"]
        
        Bot1 -->|"uses"| Strategy1["Trading Strategy"]
        Bot1 -->|"emits events to"| EventBus
        Bot1 -->|"consumes data from"| MarketsStream
        Bot1 -->|"monitors"| OrdersStream
        
        TradeManager["TradeManager"] -->|"executes trades for"| Bot1
        TradeManager -->|"executes trades for"| Bot2
        TradeManager -->|"executes trades for"| BotN
        
        EventBus -->|"notifies"| Platform
        EventBus -->|"triggers actions on"| BotManager
    end
```

Sources: [packages/bot/src/platform.ts:20-229](), [packages/bot/src/bot.manager.ts:8-79](), [packages/bot/src/bot.ts:28-202]()

## Bot Lifecycle

Trading bots in OpenTrader go through a defined lifecycle, managed by the BotManager and Platform components:

```mermaid
stateDiagram-v2
    [*] --> Created: "Create Bot"
    Created --> Running: "startBot event"
    Running --> Stopped: "stopBot event"
    Stopped --> Running: "startBot event"
    Running --> [*]: "System Shutdown"
    Stopped --> [*]: "Delete Bot"
    
    state Created {
        [*] --> Initialized: "Bot record created in DB"
        Initialized --> StrategyValidated: "Strategy validated"
    }
    
    state Running {
        [*] --> StartCommandExecuted: "process 'start' command"
        StartCommandExecuted --> EventListenersAttached: "attach event listeners"
        EventListenersAttached --> StrategyExecuting: "execute strategy"
    }
    
    state Stopped {
        [*] --> EventListenersDetached: "detach event listeners"
        EventListenersDetached --> StopCommandExecuted: "process 'stop' command"
        StopCommandExecuted --> DisabledInDB: "marked as disabled in DB"
    }
```

Sources: [packages/bot/src/bot.ts:145-201](), [packages/bot/src/bot.manager.ts:17-62]()

### Bot Creation

Bot creation begins with a request to the API to create a new bot with specific configuration parameters. The process involves:

1. **Validation**: The system validates the provided template and settings against available strategies
2. **Database Entry**: A new bot record is created in the database
3. **Event Emission**: An `onBotCreated` event is emitted to notify the system of the new bot

The bot is initially created in a disabled state and must be explicitly started to begin trading.

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Router as "tRPC Router"
    participant DB as "Database"
    participant EventBus as "Event Bus"
    
    Client->>Router: "createBot(template, settings, exchangeAccountId)"
    Router->>Router: "Find and validate strategy"
    Router->>Router: "Parse settings using strategy schema"
    Router->>DB: "Create bot record"
    DB-->>Router: "Bot record created"
    Router->>EventBus: "emit 'onBotCreated'"
    Router-->>Client: "Return created bot data"
```

Sources: [packages/trpc/src/routers/private/bot/create-bot/handler.ts:15-74]()

### Starting a Bot

Starting a bot involves:

1. **API Request**: A client sends a request to start a specific bot
2. **Event Emission**: The system emits a `startBot` event
3. **BotManager Processing**: The BotManager creates a Bot instance and calls its `start()` method
4. **Strategy Initialization**: The bot's strategy's `start` command is processed
5. **Event Subscription**: The bot subscribes to market and order events
6. **Database Update**: The bot is marked as enabled in the database

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Router as "tRPC Router"
    participant EventBus as "Event Bus"
    participant BotManager as "BotManager"
    participant Bot as "Bot Instance"
    participant DB as "Database"
    
    Client->>Router: "startBot(botId)"
    Router->>Router: "Validate bot status"
    Router->>EventBus: "emit 'startBot' event"
    EventBus->>BotManager: "start(botId)"
    BotManager->>DB: "Fetch bot data"
    DB-->>BotManager: "Bot data"
    BotManager->>Bot: "create new Bot instance"
    BotManager->>Bot: "start()"
    Bot->>EventBus: "emit 'onBeforeBotStarted'"
    Bot->>Bot: "process strategy start command"
    Bot->>DB: "Update bot status to enabled"
    Bot->>Bot: "Subscribe to market and order events"
    Bot->>EventBus: "emit 'onBotStarted'"
    EventBus-->>Router: "Bot started successfully"
    Router-->>Client: "Success response"
```

Sources: [packages/bot/src/bot.manager.ts:17-41](), [packages/bot/src/bot.ts:145-171](), [packages/trpc/src/routers/private/bot/start-bot/handler.ts:13-25]()

### Stopping a Bot

Stopping a bot follows a similar pattern:

1. **API Request**: A client sends a request to stop a specific bot
2. **Event Emission**: The system emits a `stopBot` event
3. **BotManager Processing**: The BotManager finds the Bot instance and calls its `stop()` method
4. **Event Unsubscription**: The bot unsubscribes from market and order events
5. **Strategy Cleanup**: The bot's strategy's `stop` command is processed
6. **Database Update**: The bot is marked as disabled in the database

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Router as "tRPC Router"
    participant EventBus as "Event Bus"
    participant BotManager as "BotManager"
    participant Bot as "Bot Instance"
    participant DB as "Database"
    
    Client->>Router: "stopBot(botId)"
    Router->>Router: "Validate bot status"
    Router->>EventBus: "emit 'stopBot' event"
    EventBus->>BotManager: "stop(botId)"
    BotManager->>Bot: "stop()"
    Bot->>EventBus: "emit 'onBeforeBotStopped'"
    Bot->>Bot: "Unsubscribe from events"
    Bot->>Bot: "Stop trade executors"
    Bot->>DB: "Update bot status to disabled"
    Bot->>Bot: "Process strategy stop command"
    Bot->>EventBus: "emit 'onBotStopped'"
    BotManager->>BotManager: "Remove bot from active bots list"
    EventBus-->>Router: "Bot stopped successfully"
    Router-->>Client: "Success response"
```

Sources: [packages/bot/src/bot.manager.ts:43-62](), [packages/bot/src/bot.ts:173-201](), [packages/trpc/src/routers/private/bot/stop-bot/handler.ts:13-25]()

## Key Components

### The Platform Class

The `Platform` class serves as the main orchestrator for the OpenTrader system. It:

1. Initializes the necessary streams and managers
2. Bootstraps the system, including loading custom trading strategies
3. Handles system-wide event subscriptions
4. Manages system startup and shutdown

The Platform is responsible for initializing the BotManager and setting up the event handlers that trigger bot lifecycle changes.

| Method | Purpose |
|--------|---------|
| `bootstrap()` | Initializes the system, loads custom strategies, and sets up event subscriptions |
| `shutdown()` | Gracefully shuts down all bots and system components |
| `stopEnabledBots()` | Stops all enabled bots in the system |
| `cleanOrphanedBots()` | Handles cleanup of bots that might have been left in an invalid state |
| `loadCustomStrategies()` | Loads custom trading strategies from a specified directory |

Sources: [packages/bot/src/platform.ts:20-229]()

### The BotManager Class

The `BotManager` class is responsible for the direct management of bot instances. It:

1. Maintains a list of active bot instances
2. Provides methods to start and stop individual bots
3. Handles clean shutdown of all bots when needed

```typescript
class BotManager {
  bots: Bot[] = []; // List of active bot instances
  
  // Start a bot with the given ID
  async start(id: number): Promise<void>;
  
  // Stop a bot with the given ID
  async stop(id: number): Promise<void>;
  
  // Stop all active bots
  async stopAll(): Promise<void>;
}
```

The BotManager is initialized by the Platform and uses the OrdersStream, MarketsStream, and TradeManager to support bot operations.

Sources: [packages/bot/src/bot.manager.ts:8-79]()

### The Bot Class

The `Bot` class represents an individual trading bot instance. Each bot:

1. Runs a specific trading strategy
2. Processes market and order events
3. Manages its own queue for processing events
4. Handles starting and stopping operations

```mermaid
classDiagram
    class Bot {
        +bot: TBotWithExchangeAccount
        +strategy: ReturnType<typeof findStrategy>
        +queue: QueueObject<QueueEvent>
        +stopped: boolean
        +start()
        +stop()
        -handleOrderEvent()
        -handleMarketEvent()
        -handleTradeCompletedEvent()
        -strategyDecisionMaker()
        -queueHandler()
    }
    
    Bot --> "1" OrdersStream: monitors
    Bot --> "1" MarketsStream: consumes data from
    Bot --> "1" TradeManager: uses for trade execution
    Bot --> "1" Strategy: executes
```

Key methods in the Bot class include:

| Method | Purpose |
|--------|---------|
| `start()` | Initializes the bot, processes the strategy's start command, and subscribes to events |
| `stop()` | Cleans up resources, unsubscribes from events, and processes the strategy's stop command |
| `strategyDecisionMaker()` | Decides whether to process an event based on the strategy's requirements |
| `queueHandler()` | Processes queued events to execute strategy logic |

Sources: [packages/bot/src/bot.ts:28-202]()

### Event-Based Communication

The bot management system heavily relies on an event-based architecture for communication between components. The `eventBus` is used to emit and listen for events that trigger bot lifecycle changes.

Key bot-related events include:

| Event | Description |
|-------|-------------|
| `onBotCreated` | Emitted when a new bot is created |
| `startBot` | Triggers the start of a bot |
| `onBeforeBotStarted` | Emitted before a bot starts |
| `onBotStarted` | Emitted after a bot has successfully started |
| `stopBot` | Triggers the stop of a bot |
| `onBeforeBotStopped` | Emitted before a bot stops |
| `onBotStopped` | Emitted after a bot has successfully stopped |

```mermaid
flowchart TD
    subgraph "Event Flow for Bot Lifecycle"
        API["API Endpoint"] -->|"triggers"| startBot["startBot event"]
        startBot -->|"handled by"| Platform["Platform"]
        Platform -->|"calls"| BotManagerStart["BotManager.start()"]
        BotManagerStart -->|"creates"| BotInstance["Bot Instance"]
        BotInstance -->|"emits"| onBeforeBotStarted["onBeforeBotStarted event"]
        BotInstance -->|"emits"| onBotStarted["onBotStarted event"]
        
        API -->|"triggers"| stopBot["stopBot event"]
        stopBot -->|"handled by"| Platform
        Platform -->|"calls"| BotManagerStop["BotManager.stop()"]
        BotManagerStop -->|"finds"| BotInstance
        BotInstance -->|"emits"| onBeforeBotStopped["onBeforeBotStopped event"]
        BotInstance -->|"emits"| onBotStopped["onBotStopped event"]
    end
```

Sources: [packages/event-bus/src/index.ts:19-44](), [packages/bot/src/platform.ts:148-219]()

## API Integration

The bot management system is exposed through the API layer, which provides endpoints for creating, starting, and stopping bots. These API endpoints use the tRPC framework to interface with the bot management system.

The API endpoints emit events to the eventBus, which are then handled by the Platform and BotManager components to execute the requested operations.

| API Route | Description | Implementation |
|-----------|-------------|----------------|
| `createBot` | Creates a new bot with the specified configuration | `packages/trpc/src/routers/private/bot/create-bot/handler.ts` |
| `startBot` | Starts a bot with the specified ID | `packages/trpc/src/routers/private/bot/start-bot/handler.ts` |
| `stopBot` | Stops a bot with the specified ID | `packages/trpc/src/routers/private/bot/stop-bot/handler.ts` |

Sources: [packages/trpc/src/routers/private/bot/create-bot/handler.ts:15-74](), [packages/trpc/src/routers/private/bot/start-bot/handler.ts:13-25](), [packages/trpc/src/routers/private/bot/stop-bot/handler.ts:13-25]()

## System Resilience

The bot management system includes mechanisms to ensure resilience and proper cleanup:

1. **Orphaned Bot Cleanup**: During system startup, the Platform checks for any bots that might have been left in an enabled state from a previous crashed process and performs cleanup.
2. **Error Handling**: Bots use a queue system with error handling and retry mechanisms to recover from transient errors.
3. **Graceful Shutdown**: The Platform provides a shutdown method that gracefully stops all bots during system termination.

Sources: [packages/bot/src/platform.ts:112-121](), [packages/bot/src/bot.ts:41-51]()

## Integration with Exchange Accounts

Bots are associated with exchange accounts, which provide the credentials needed to interact with cryptocurrency exchanges. When an exchange account is created, updated, or deleted, events are emitted to update the relevant components:

```mermaid
flowchart LR
    subgraph "Exchange Account Management"
        CreateAccount["Create Exchange Account"] -->|"emit onExchangeAccountCreated"| EventBus["Event Bus"]
        UpdateAccount["Update Exchange Account"] -->|"emit onExchangeAccountUpdated"| EventBus
        DeleteAccount["Delete Exchange Account"] -->|"emit onExchangeAccountDeleted"| EventBus
        
        EventBus -->|"handled by"| Platform["Platform"]
        Platform -->|"updates"| OrdersStream["Orders Stream"]
        Platform -->|"updates"| ExchangeProvider["Exchange Provider"]
    end
```

Sources: [packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts:14-39](), [packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts:14-38](), [packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts:13-23]()

---

# Page: Trading Strategies

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/bot-processor/src/effect-runner.ts](packages/bot-processor/src/effect-runner.ts)
- [packages/bot-processor/src/effects/useDca.ts](packages/bot-processor/src/effects/useDca.ts)
- [packages/bot-processor/src/types/bot/bot-template.type.ts](packages/bot-processor/src/types/bot/bot-template.type.ts)
- [packages/bot-processor/src/types/trade/create-trade.ts](packages/bot-processor/src/types/trade/create-trade.ts)
- [packages/bot-templates/src/templates/dca.ts](packages/bot-templates/src/templates/dca.ts)
- [packages/bot-templates/src/templates/grid-bot.ts](packages/bot-templates/src/templates/grid-bot.ts)
- [packages/bot-templates/src/templates/grid.ts](packages/bot-templates/src/templates/grid.ts)
- [packages/bot-templates/src/templates/index.ts](packages/bot-templates/src/templates/index.ts)
- [packages/bot-templates/src/templates/rsi.ts](packages/bot-templates/src/templates/rsi.ts)
- [packages/bot-templates/src/templates/test/buySell.ts](packages/bot-templates/src/templates/test/buySell.ts)
- [packages/bot-templates/src/templates/test/dca.ts](packages/bot-templates/src/templates/test/dca.ts)
- [packages/bot-templates/src/templates/test/debug.ts](packages/bot-templates/src/templates/test/debug.ts)
- [packages/bot-templates/src/templates/test/rsi.ts](packages/bot-templates/src/templates/test/rsi.ts)
- [packages/bot-templates/src/templates/test/state.ts](packages/bot-templates/src/templates/test/state.ts)
- [packages/db/src/extension/models/dca-bot.model.ts](packages/db/src/extension/models/dca-bot.model.ts)
- [packages/db/src/types/bot-logs/bot-log.schema.ts](packages/db/src/types/bot-logs/bot-log.schema.ts)
- [packages/db/src/types/dca-bot/dca-bot.schema.ts](packages/db/src/types/dca-bot/dca-bot.schema.ts)
- [packages/db/src/types/dca-bot/index.ts](packages/db/src/types/dca-bot/index.ts)
- [packages/processing/src/executors/arb/arb.executor.ts](packages/processing/src/executors/arb/arb.executor.ts)
- [packages/processing/src/executors/dca/dca.executor.ts](packages/processing/src/executors/dca/dca.executor.ts)
- [packages/processing/src/executors/smart-trade.executor.ts](packages/processing/src/executors/smart-trade.executor.ts)
- [packages/processing/src/strategy/runPolicy.ts](packages/processing/src/strategy/runPolicy.ts)
- [packages/trpc/src/routers/private/bot/get-bot-logs/handler.ts](packages/trpc/src/routers/private/bot/get-bot-logs/handler.ts)
- [packages/trpc/src/routers/private/bot/get-strategies/handler.ts](packages/trpc/src/routers/private/bot/get-strategies/handler.ts)
- [packages/trpc/src/routers/private/dca-bot/create-bot/handler.ts](packages/trpc/src/routers/private/dca-bot/create-bot/handler.ts)
- [packages/trpc/src/routers/private/dca-bot/create-bot/schema.ts](packages/trpc/src/routers/private/dca-bot/create-bot/schema.ts)
- [packages/trpc/src/routers/private/dca-bot/get-bot/handler.ts](packages/trpc/src/routers/private/dca-bot/get-bot/handler.ts)
- [packages/trpc/src/routers/private/dca-bot/update-bot/handler.ts](packages/trpc/src/routers/private/dca-bot/update-bot/handler.ts)
- [packages/types/src/strategy-runner/context.ts](packages/types/src/strategy-runner/context.ts)

</details>



This document covers the trading strategy system in OpenTrader, explaining how trading bots are defined, configured, and executed. It details the BotTemplate architecture, built-in strategies like DCA and Grid Bot, and how to create custom strategies.

For information about how trades are executed after a strategy decides to enter or exit a position, see [Trade Execution](#2.3).

## Strategy Architecture

At the core of OpenTrader's trading system is the `BotTemplate` interface, which defines the structure and behavior of all trading strategies.

```mermaid
classDiagram
    class "BotTemplate" {
        "generator function(ctx: TBotContext)"
        "displayName?: string"
        "description?: string"
        "schema: ZodObject"
        "requiredHistory?: number | function"
        "timeframe?: BarSize | null | function"
        "hidden?: boolean"
        "watchers?: object"
        "runPolicy?: object"
    }

    class "TBotContext" {
        "config: IBotConfiguration"
        "state: Record<string, any>"
        "market: MarketData"
        "exchange: IExchange"
        "onStart?: boolean"
        "onStop?: boolean"
    }
    
    class "Strategy Implementations" {
        "dca()"
        "gridBot()"
        "grid()"
        "rsi()"
    }
    
    "BotTemplate" --> "TBotContext": "operates on"
    "Strategy Implementations" --|> "BotTemplate": "implements"
```

Sources: [packages/bot-processor/src/types/bot/bot-template.type.ts:1-102]()

The `BotTemplate` interface defines:

1. A generator function that receives a context and yields effects
2. Metadata about the strategy (name, description, etc.)
3. A schema for validating configuration
4. Execution policies and data watchers

The Bot Context (`TBotContext`) contains:
- `config`: The bot's configuration
- `state`: Persistent state storage
- `market`: Market data (candles, trades, etc.)
- `exchange`: Exchange API client
- `onStart`/`onStop`: Flags for initialization/cleanup

## Strategy Execution Flow

Strategies in OpenTrader use a generator-based effect system to perform asynchronous operations like placing orders or fetching data. Here's how strategies are executed:

```mermaid
sequenceDiagram
    participant "Bot Runner" as Runner
    participant "Strategy (Generator)" as Strategy
    participant "Effect Runner" as EffectRunner
    participant "Exchange" as Exchange
    participant "Market Data" as Market
    
    Runner->>Strategy: "start()"
    Note over Strategy: "Runs until yield effect"
    Strategy-->>Runner: "yield useIndicators()"
    Runner->>EffectRunner: "run(useIndicators effect)"
    EffectRunner->>Market: "get indicator values"
    Market-->>EffectRunner: "indicator results"
    EffectRunner-->>Runner: "return processed data"
    Runner->>Strategy: "resume with data"
    
    Note over Strategy: "Evaluates conditions"
    Strategy-->>Runner: "yield useDca(options)"
    Runner->>EffectRunner: "run(useDca effect)"
    EffectRunner->>Exchange: "create smart trade"
    Exchange-->>EffectRunner: "smart trade details"
    EffectRunner-->>Runner: "return SmartTradeService"
    Runner->>Strategy: "resume with trade"
    
    Note over Strategy: "Strategy completes"
    Strategy-->>Runner: "return"
```

Sources: [packages/bot-processor/src/effect-runner.ts:1-378](), [packages/bot-templates/src/templates/dca.ts:15-57]()

When a market event occurs that matches the strategy's `runPolicy` (e.g., a candle closes), the strategy generator is executed and processes market data to make trading decisions. The strategy yields effects, which are processed by the effect runner, which performs the actual operations and returns results back to the strategy.

## Built-in Strategies

OpenTrader includes several built-in strategy templates ready for use.

### DCA (Dollar-Cost Averaging) Strategy

The DCA strategy creates a smart trade that:
1. Places an entry order at the specified price
2. Places safety orders at lower prices (for averaging down)
3. Sets a take profit target at a percentage above the average entry price
4. Optionally sets a stop loss

```mermaid
flowchart TB
    subgraph "DCA Strategy Logic"
        Start["Strategy Starts"] --> Init["Initialize"]
        Init --> Eval["Evaluate Entry Conditions"]
        
        Eval -- "Conditions Met" --> CreateTrade["Create DCA Smart Trade"]
        CreateTrade --> Place["Place Orders"]
        Eval -- "Conditions Not Met" --> Done
        
        Place -- "Trade Completed" --> Replace["Replace Trade"]
        Place --> Done["Done"]
    end
    
    subgraph "DCA Smart Trade"
        EntryOrder["Entry Order"]
        SafetyOrders["Safety Orders"]
        TPOrder["Take Profit Order"]
        SLOrder["Stop Loss Order (Optional)"]
        
        EntryOrder --> |"Filled"| TPOrder
        EntryOrder --> |"Price Drops"| SafetyOrders
        SafetyOrders --> |"Filled"| UpdateTP["Adjust TP"]
        SLOrder --> |"Triggered"| Exit["Exit Position"]
        TPOrder --> |"Filled"| ExitTP["Exit Position"]
    end
```

Sources: [packages/bot-templates/src/templates/dca.ts:1-104](), [packages/processing/src/executors/dca/dca.executor.ts:1-361](), [packages/bot-processor/src/effects/useDca.ts:1-38]()

#### Configuration Options

| Parameter | Type | Description |
|-----------|------|-------------|
| `entry.quantity` | number | Quantity of the Entry Order in base currency |
| `entry.type` | XOrderType | Entry with Limit or Market order |
| `entry.price` | number (optional) | Limit price for entry |
| `entry.conditions` | object (optional) | Technical indicators conditions for entry |
| `tp.percent` | number | Take Profit from entry order price in % |
| `sl.percent` | number (optional) | Stop Loss drop from entry order price in % |
| `safetyOrders` | array | Array of safety orders |
| `safetyOrders[].quantity` | number | Quantity of the Safety Order in base currency |
| `safetyOrders[].priceDeviation` | number | Price deviation from the Entry Order price in % |

Sources: [packages/db/src/types/dca-bot/dca-bot.schema.ts:8-48]()

### Grid Bot Strategy

The Grid Bot strategy places a series of buy/sell orders at regular price intervals:

```mermaid
flowchart TB
    subgraph "Grid Strategy Logic"
        Start["Strategy Starts"] --> FetchPrice["Fetch Current Price"]
        FetchPrice --> CreateGrids["Compute Grid Levels"]
        CreateGrids --> Iterate["Iterate Through Grid Levels"]
        Iterate --> CreateST["Create Smart Trade for Each Level"]
        CreateST --> Done["Done"]
    end
    
    subgraph "Grid Levels"
        Level1["Level 1: Buy at price - 5%"]
        Level2["Level 2: Buy at price - 4%"]
        Level3["Level 3: Buy at price - 3%"]
        Level4["Level 4: Buy at price - 2%"]
        Level5["Level 5: Buy at price - 1%"]
        Level6["Level 6: Buy at price"]
        Level7["Level 7: Sell at price + 1%"]
        Level8["Level 8: Sell at price + 2%"]
        Level9["Level 9: Sell at price + 3%"]
        
        Level1 -.- Level9
    end
```

Sources: [packages/bot-templates/src/templates/grid-bot.ts:1-79](), [packages/bot-templates/src/templates/grid.ts:1-49]()

#### Grid Bot Configuration 

| Parameter | Type | Description |
|-----------|------|-------------|
| `highPrice` | number | Highest price of the grid |
| `lowPrice` | number | Lowest price of the grid |
| `gridLevels` | number | Number of grid lines |
| `quantityPerGrid` | number | Quantity of base currency per each grid |

Sources: [packages/bot-templates/src/templates/grid.ts:35-45]()

### RSI Strategy

The RSI strategy uses the Relative Strength Index indicator to determine entry and exit points:

```mermaid
flowchart TB
    Start["Strategy Starts"] --> CalcRSI["Calculate RSI"]
    
    CalcRSI --> CheckRSI{"Check RSI Value"}
    CheckRSI -- "RSI > highThreshold" --> HighTrend["Record High Trend"]
    CheckRSI -- "RSI < lowThreshold" --> LowTrend["Record Low Trend"]
    CheckRSI -- "RSI between thresholds" --> NoTrend["Record No Trend"]
    
    HighTrend --> CheckHighDuration{"Duration >= persistence?"}
    CheckHighDuration -- "Yes" --> CheckHighAdviced{"Already advised?"}
    CheckHighAdviced -- "No" --> Sell["Execute Sell"]
    
    LowTrend --> CheckLowDuration{"Duration >= persistence?"}
    CheckLowDuration -- "Yes" --> CheckLowAdviced{"Already advised?"}
    CheckLowAdviced -- "No" --> Buy["Execute Buy"]
    
    Sell --> Done["Done"]
    Buy --> Done
    NoTrend --> Done
    CheckHighAdviced -- "Yes" --> Done
    CheckLowAdviced -- "Yes" --> Done
    CheckHighDuration -- "No" --> Done
    CheckLowDuration -- "No" --> Done
```

Sources: [packages/bot-templates/src/templates/rsi.ts:1-128]()

## Strategy Execution Details

### Run Policies

Strategies define when they should be executed through the `runPolicy` property:

```typescript
runPolicy: {
  onCandleClosed: true,
  onOrderFilled: true,
  onTradeCompleted: false,
  onPublicTrade: false,
  onOrderbookChange: false,
  onTickerChange: false
}
```

These policies determine which market events trigger the strategy.

Sources: [packages/bot-processor/src/types/bot/bot-template.type.ts:90-101](), [packages/processing/src/strategy/runPolicy.ts:1-39]()

### Data Watchers

Strategies can specify which market data they need through the `watchers` property:

```typescript
watchers: {
  watchCandles: ({ symbol }) => symbol,
  watchTrades: null,
  watchOrderbook: null,
  watchTicker: null
}
```

This determines which data streams the bot subscribes to.

Sources: [packages/bot-processor/src/types/bot/bot-template.type.ts:84-89](), [packages/bot-templates/src/templates/dca.ts:98-100]()

## Available Effects

Strategies use effects to interact with the system. Here are the key effects available:

| Effect | Description |
|--------|-------------|
| `useExchange()` | Get exchange client |
| `useIndicators()` | Calculate technical indicators |
| `useRSI()` | Calculate RSI indicator |
| `useDca()` | Create a DCA smart trade |
| `useSmartTrade()` | Create a basic smart trade |
| `useArbTrade()` | Create an arbitrage trade |
| `buy()` | Place a buy order |
| `sell()` | Place a sell order |
| `cancelSmartTrade()` | Cancel an existing smart trade |

Sources: [packages/bot-processor/src/effect-runner.ts:59-78]()

## Creating Custom Strategies

To create a custom strategy, you need to:

1. Define a generator function that follows the `BotTemplate` interface
2. Define a configuration schema using Zod
3. Set the runPolicy and watchers
4. Export the strategy for registration

Here's the basic structure:

```typescript
// Example skeleton for custom strategy
export function* myCustomStrategy(ctx: TBotContext<MyStrategyConfig>) {
  const { config, onStart, onStop } = ctx;
  
  if (onStart) {
    // Initialization logic
    return;
  }
  
  if (onStop) {
    // Cleanup logic
    return;
  }
  
  // Strategy logic using effects
  const rsi: number = yield useRSI(14);
  
  if (rsi < 30) {
    yield buy({ quantity: config.settings.quantity });
  } else if (rsi > 70) {
    yield sell({ quantity: config.settings.quantity });
  }
}

// Add metadata
myCustomStrategy.displayName = "My Custom Strategy";
myCustomStrategy.description = "This strategy buys when RSI is below 30 and sells when above 70";
myCustomStrategy.schema = z.object({
  quantity: z.number().positive()
});
myCustomStrategy.requiredHistory = 20;
myCustomStrategy.runPolicy = {
  onCandleClosed: true
};
myCustomStrategy.watchers = {
  watchCandles: ({ symbol }) => symbol
};
```

Sources: [packages/bot-templates/src/templates/rsi.ts:9-128](), [packages/bot-templates/src/templates/test/buySell.ts:1-47]()

## Strategy Registration

Custom strategies are automatically discovered and registered from the `@opentrader/bot-templates` package.

Sources: [packages/trpc/src/routers/private/bot/get-strategies/handler.ts:1-53]()

---

# Page: Trade Execution

# Trade Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/bot-processor/src/effect-runner.ts](packages/bot-processor/src/effect-runner.ts)
- [packages/bot-processor/src/effects/useDca.ts](packages/bot-processor/src/effects/useDca.ts)
- [packages/bot-processor/src/types/trade/create-trade.ts](packages/bot-processor/src/types/trade/create-trade.ts)
- [packages/bot-templates/src/templates/dca.ts](packages/bot-templates/src/templates/dca.ts)
- [packages/bot-templates/src/templates/test/dca.ts](packages/bot-templates/src/templates/test/dca.ts)
- [packages/bot/src/bot.manager.ts](packages/bot/src/bot.manager.ts)
- [packages/bot/src/bot.ts](packages/bot/src/bot.ts)
- [packages/bot/src/platform.ts](packages/bot/src/platform.ts)
- [packages/bot/src/trade.manager.ts](packages/bot/src/trade.manager.ts)
- [packages/bot/src/trade.ts](packages/bot/src/trade.ts)
- [packages/db/src/entities/order.entity.ts](packages/db/src/entities/order.entity.ts)
- [packages/db/src/entities/smart-trade.entity.ts](packages/db/src/entities/smart-trade.entity.ts)
- [packages/db/src/extension/models/custom-bot.model.ts](packages/db/src/extension/models/custom-bot.model.ts)
- [packages/db/src/extension/models/dca-bot.model.ts](packages/db/src/extension/models/dca-bot.model.ts)
- [packages/db/src/extension/models/grid-bot.model.ts](packages/db/src/extension/models/grid-bot.model.ts)
- [packages/db/src/extension/models/order.model.ts](packages/db/src/extension/models/order.model.ts)
- [packages/db/src/extension/models/smart-trade.model.ts](packages/db/src/extension/models/smart-trade.model.ts)
- [packages/db/src/index.ts](packages/db/src/index.ts)
- [packages/db/src/types/bot/bot.schema.ts](packages/db/src/types/bot/bot.schema.ts)
- [packages/db/src/types/bot/index.ts](packages/db/src/types/bot/index.ts)
- [packages/db/src/types/dca-bot/dca-bot.schema.ts](packages/db/src/types/dca-bot/dca-bot.schema.ts)
- [packages/db/src/types/dca-bot/index.ts](packages/db/src/types/dca-bot/index.ts)
- [packages/db/src/types/exchange-account/exchange-account-with-credentials.ts](packages/db/src/types/exchange-account/exchange-account-with-credentials.ts)
- [packages/db/src/types/grid-bot/grid-bot.schema.ts](packages/db/src/types/grid-bot/grid-bot.schema.ts)
- [packages/db/tsconfig.json](packages/db/tsconfig.json)
- [packages/event-bus/src/index.ts](packages/event-bus/src/index.ts)
- [packages/processing/src/executors/arb/arb.executor.ts](packages/processing/src/executors/arb/arb.executor.ts)
- [packages/processing/src/executors/dca/dca.executor.ts](packages/processing/src/executors/dca/dca.executor.ts)
- [packages/processing/src/executors/smart-trade.executor.ts](packages/processing/src/executors/smart-trade.executor.ts)
- [packages/trpc/src/routers/private/dca-bot/create-bot/handler.ts](packages/trpc/src/routers/private/dca-bot/create-bot/handler.ts)
- [packages/trpc/src/routers/private/dca-bot/create-bot/schema.ts](packages/trpc/src/routers/private/dca-bot/create-bot/schema.ts)
- [packages/trpc/src/routers/private/dca-bot/get-bot/handler.ts](packages/trpc/src/routers/private/dca-bot/get-bot/handler.ts)
- [packages/trpc/src/routers/private/dca-bot/update-bot/handler.ts](packages/trpc/src/routers/private/dca-bot/update-bot/handler.ts)
- [packages/trpc/src/routers/private/grid-bot/get-bot/handler.ts](packages/trpc/src/routers/private/grid-bot/get-bot/handler.ts)

</details>



This document explains how OpenTrader executes trades on cryptocurrency exchanges, covering the entire trade execution pipeline from strategy decisions to order placement and management. It details the Smart Trade system that handles various trade types, the order lifecycle, and how different executors implement specific trading strategies. For information about trading strategies themselves, see [Trading Strategies](#2.2).

## Smart Trade System Overview

The OpenTrader trade execution system is built around the concept of Smart Trades - a high-level abstraction that represents a complete trading operation consisting of multiple related orders. Smart Trades encapsulate the logic needed to execute complex trading strategies across various exchanges.

```mermaid
graph TD
    Strategy["Trading Strategy"] -->|"creates via effects\n(useDca, useSmartTrade)"| EffectRunner["Effect Runner"]
    EffectRunner -->|"processes effects"| SmartTradeService["Smart Trade Service"]
    SmartTradeService -->|"creates/updates"| DB[(Database)]
    
    EventBus["Event Bus"] -->|"placeTrade event"| TradeManager["Trade Manager"]
    TradeManager -->|"creates & manages"| Trade["Trade Instance"]
    Trade -->|"executes"| SmartTradeExecutor["Smart Trade Executor"]
    
    SmartTradeExecutor -->|"type-specific execution"| Executors{{"Trade Type Executors"}}
    Executors -->|"DCA"| DcaExecutor["DCA Executor"]
    Executors -->|"Simple"| TradeExecutor["Trade Executor"]
    Executors -->|"Arbitrage"| ArbExecutor["ARB Executor"]
    
    DcaExecutor -->|"places & monitors"| OrderExecutor["Order Executor"]
    TradeExecutor -->|"places & monitors"| OrderExecutor
    ArbExecutor -->|"places & monitors"| OrderExecutor
    
    OrderExecutor -->|"interacts with"| Exchange["Exchange API"]
```

Sources:
- [packages/bot/src/platform.ts:36-37]()
- [packages/bot-processor/src/effect-runner.ts:59-79]()
- [packages/processing/src/executors/smart-trade.executor.ts:14-54]()
- [packages/bot/src/trade.manager.ts:8-58]()

## Smart Trade Types

OpenTrader supports several types of Smart Trades, each designed for specific trading strategies:

### Simple Trade
A basic trade with an entry order and optional take profit and stop loss orders.

### DCA (Dollar-Cost Averaging) Trade
A more complex trade that involves:
- An initial entry order to establish a position
- Multiple safety orders at lower prices to average down the position cost
- A take profit order at a target percentage above the average entry price
- An optional stop loss order to limit downside risk

### ARB (Arbitrage) Trade
A trade that exploits price differences between exchanges by buying on one exchange and selling on another simultaneously.

```mermaid
classDiagram
    class SmartTrade {
        +id: number
        +type: string ["Trade", "DCA", "ARB"]
        +symbol: string
        +status: string
        +orders: Order[]
        +ref: string
        +botId: number
        +exchangeAccountId: number
    }
    
    class Order {
        +id: number
        +entityType: string ["EntryOrder", "TakeProfitOrder", "StopLossOrder", "SafetyOrder"]
        +side: string ["Buy", "Sell"]
        +type: string ["Market", "Limit"]
        +status: string ["Idle", "Placed", "Filled", "Canceled"]
        +price: number
        +quantity: number
        +relativePrice: number
        +exchangeOrderId: string
        +filledPrice: number
        +filledAt: Date
    }
    
    SmartTrade "1" -- "*" Order
```

Sources:
- [packages/bot-processor/src/types/trade/create-trade.ts:26-46]()
- [packages/db/src/entities/smart-trade.entity.ts:6-168]()
- [packages/db/src/entities/order.entity.ts:1-192]()

## Trade Execution Flow

### From Strategy to Execution

When a trading strategy decides to enter a position, it uses effects like `useDca` to initiate a trade. Here's how the process flows:

```mermaid
sequenceDiagram
    participant Strategy as Trading Strategy
    participant EffectRunner as Effect Runner
    participant DB as Database
    participant EventBus as Event Bus
    participant TradeManager as Trade Manager
    participant Executor as Smart Trade Executor
    participant Exchange as Exchange API
    
    Strategy->>EffectRunner: yield useDca(options)
    EffectRunner->>DB: Create SmartTrade record
    EffectRunner->>DB: Create Order records (Entry, TP, SL, Safety)
    EffectRunner->>Strategy: Return SmartTradeService
    Strategy->>EventBus: emit placeTrade event
    EventBus->>TradeManager: handleTradePlacement(trade)
    TradeManager->>DB: Fetch trade with orders
    TradeManager->>Executor: Create appropriate executor
    Executor->>Exchange: Place initial orders
    Exchange-->>Executor: Order confirmation
    Executor->>DB: Update order status to "Placed"
    
    loop Monitor and adjust
        Exchange-->>Executor: Order filled notification
        Executor->>Exchange: Place follow-up orders
        Executor->>DB: Update trade status
    end
    
    Executor->>EventBus: emit onTradeCompleted event
    EventBus->>TradeManager: handleTradeCompleted(trade)
```

Sources:
- [packages/bot-templates/src/templates/dca.ts:32-54]()
- [packages/bot-processor/src/effect-runner.ts:154-191]()
- [packages/bot/src/trade.manager.ts:20-47]()
- [packages/bot/src/trade.ts:24-128]()

### DCA Trade Example

Let's examine how a DCA trade is executed:

1. Strategy creates a DCA trade using the `useDca` effect
2. Effect Runner processes the effect and creates database records
3. Trade Manager places the entry order on the exchange
4. When the entry order fills:
   - Take profit order is placed at the target price
   - Safety orders are placed at lower prices
5. If price drops and safety orders fill:
   - The take profit order is adjusted based on the new average entry price
6. When the take profit order fills, the trade is completed

```mermaid
graph TD
    Entry["Entry Order (Buy)"] -->|"Filled"| TP["Take Profit Order\n(+x% from avg entry)"]
    Entry -->|"Place when entry fills"| SO1["Safety Order 1\n(-1% from entry)"]
    Entry -->|"Place when entry fills"| SO2["Safety Order 2\n(-2% from entry)"]
    
    SO1 -->|"Filled"| UpdateTP1["Update TP price & quantity"]
    SO2 -->|"Filled"| UpdateTP2["Update TP price & quantity"]
    
    UpdateTP1 -.-> TP
    UpdateTP2 -.-> TP
    
    Entry -->|"If price drops below\nstop-loss threshold"| SL["Stop Loss\n(Optional)"]
    
    TP -->|"Filled"| Complete["Trade Completed"]
    SL -->|"Triggered"| Complete
```

Sources:
- [packages/processing/src/executors/dca/dca.executor.ts:84-287]()
- [packages/bot-templates/src/templates/dca.ts:16-56]()

## Order Management

Orders are the fundamental building blocks of Smart Trades. Each order has a specific role (Entry, Take Profit, Stop Loss, Safety) and goes through various states during its lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Idle: Order created in DB
    Idle --> Placed: Placed on exchange
    Placed --> Filled: Executed on exchange
    Placed --> Canceled: Manually canceled
    Placed --> Revoked: Rejected by exchange
    Idle --> Deleted: Removed before placement
    Filled --> [*]: Order complete
    Canceled --> [*]: Order terminated
    Revoked --> [*]: Order invalid
    Deleted --> [*]: Order removed
```

Sources:
- [packages/db/src/entities/order.entity.ts:20-50]()
- [packages/processing/src/executors/dca/dca.executor.ts:84-287]()

## Smart Trade Executors

Each type of Smart Trade has a dedicated executor that implements the specific logic for that trade type:

### DCA Executor

The DCA Executor handles Dollar-Cost Averaging trades, implementing logic for:

- Placing the initial entry order
- Placing take profit and safety orders when the entry order fills
- Updating the take profit order when safety orders fill to reflect the new average entry price
- Monitoring stop loss conditions
- Canceling remaining orders when the trade completes

### Trade Executor

The Trade Executor handles simple buy/sell trades with optional take profit and stop loss orders.

### ARB Executor

The ARB Executor manages arbitrage trades between different exchanges, placing coordinated orders across multiple exchanges.

```mermaid
graph TD
    SmartTradeExecutor["SmartTradeExecutor.create()"] -->|"type === 'Trade'"| TradeExecutor
    SmartTradeExecutor -->|"type === 'DCA'"| DcaExecutor
    SmartTradeExecutor -->|"type === 'ARB'"| ArbExecutor
    
    subgraph "Trade Executor Capabilities"
        TradeExecutor -->|"next()"| PlaceEntry["Place entry order"]
        TradeExecutor -->|"onOrderFilled()"| PlaceTP["Place take profit"]
        TradeExecutor -->|"cancelOrders()"| CancelTradeOrders["Cancel all orders"]
    end
    
    subgraph "DCA Executor Capabilities"
        DcaExecutor -->|"next()"| PlaceDCAEntry["Place entry order"]
        DcaExecutor -->|"onOrderFilled()"| ProcessFill["Process order fill"]
        DcaExecutor -->|"onTicker()"| MonitorSL["Monitor stop loss"]
        ProcessFill -->|"Entry filled"| PlaceSafetyAndTP["Place safety orders & TP"]
        ProcessFill -->|"Safety filled"| AdjustTP["Adjust take profit"]
        DcaExecutor -->|"cancelOrders()"| CancelDCAOrders["Cancel all orders"]
    end
    
    subgraph "ARB Executor Capabilities"
        ArbExecutor -->|"next()"| PlaceBothOrders["Place entry & TP\non different exchanges"]
        ArbExecutor -->|"cancelOrders()"| CancelArbOrders["Cancel all orders"]
    end
```

Sources:
- [packages/processing/src/executors/smart-trade.executor.ts:14-54]()
- [packages/processing/src/executors/dca/dca.executor.ts:10-361]()
- [packages/processing/src/executors/arb/arb.executor.ts:8-166]()

## Trade Manager

The Trade Manager is responsible for creating, placing, and monitoring trades. It handles:

1. Creating new Trade instances when a `placeTrade` event is received
2. Managing active trades throughout their lifecycle
3. Cleaning up trades when they complete
4. Providing an interface for canceling trades

```mermaid
sequenceDiagram
    participant Bot as Bot
    participant EventBus as Event Bus
    participant TradeManager as Trade Manager
    participant Trade as Trade Instance
    participant Executor as Smart Trade Executor
    participant DB as Database
    participant Exchange as Exchange API
    
    Bot->>EventBus: emit placeTrade(smartTrade)
    EventBus->>TradeManager: handleTradePlacement(smartTrade)
    TradeManager->>DB: Fetch SmartTrade with Orders
    TradeManager->>Trade: new Trade(smartTrade, ordersStream)
    TradeManager->>Trade: place()
    Trade->>Executor: SmartTradeExecutor.create()
    Trade->>Executor: next()
    Executor->>Exchange: Place orders
    
    Exchange-->>Trade: Order events via OrdersStream
    Trade->>Executor: Handle events (onOrderFilled, etc)
    Executor->>Exchange: Place additional orders
    
    Executor->>EventBus: emit onTradeCompleted
    EventBus->>TradeManager: handleTradeCompleted
    TradeManager->>Trade: destroy()
```

Sources:
- [packages/bot/src/trade.manager.ts:8-58]()
- [packages/bot/src/trade.ts:24-128]()
- [packages/bot/src/platform.ts:36-37]()

## Integration with Trading Strategies

Trading strategies interact with the trade execution system through effects like `useDca`, `useSmartTrade`, `buy`, and `sell`. The Effect Runner translates these high-level instructions into concrete trade execution.

### Example: DCA Strategy Effect

```typescript
// Strategy creates a DCA trade
const trade = yield useDca({
  quantity: 0.001,  // Entry order size
  price: 50000,     // Entry price (optional, if omitted = market order)
  tpPercent: 0.03,  // Take profit at +3% from entry
  slPercent: 0.05,  // Stop loss at -5% from entry
  safetyOrders: [
    { relativePrice: -0.01, quantity: 0.002 },  // 1% below entry
    { relativePrice: -0.02, quantity: 0.004 },  // 2% below entry
  ]
});
```

The Effect Runner processes this by:
1. Creating a Smart Trade record with type "DCA"
2. Creating Order records for entry, take profit, stop loss, and safety orders
3. Returning a SmartTradeService that allows the strategy to monitor and manage the trade
4. Emitting events that cause the Trade Manager to execute the trade

Sources:
- [packages/bot-templates/src/templates/dca.ts:16-56]()
- [packages/bot-processor/src/effects/useDca.ts:4-38]()
- [packages/bot-processor/src/effect-runner.ts:154-191]()

## Order Creation and Placement

When a Smart Trade is executed, the system follows these steps to place orders:

1. The Trade Manager creates a Trade instance for the Smart Trade
2. The Trade uses the appropriate executor (DCA, Trade, ARB) based on the trade type
3. The executor processes the orders and places them on the exchange
4. Orders are updated in the database as they progress through their lifecycle

### Database Models for Orders and Trades

The system uses several database models to track orders and trades:

| Model | Purpose |
|-------|---------|
| SmartTrade | Represents a complete trading operation |
| Order | Represents a single order on an exchange |
| OrderModel | Database extension for order operations |
| SmartTradeModel | Database extension for smart trade operations |

Sources:
- [packages/db/src/extension/models/order.model.ts:4-84]()
- [packages/db/src/extension/models/smart-trade.model.ts:3-34]()
- [packages/db/src/entities/order.entity.ts:1-192]()
- [packages/db/src/entities/smart-trade.entity.ts:1-168]()

## Summary

The Trade Execution system in OpenTrader provides a robust framework for executing various trading strategies across different exchanges. The Smart Trade abstraction allows complex strategies like DCA and arbitrage to be implemented with a simple API while handling the complexities of order management automatically.

The system's architecture enables:
1. Clear separation of trading strategy decisions from execution details
2. Support for different types of trading strategies
3. Reliable trade execution and monitoring
4. Comprehensive handling of the entire order lifecycle

By understanding how trade execution works in OpenTrader, developers can create advanced trading strategies that leverage the platform's robust execution capabilities.

---

# Page: Exchange Integration

# Exchange Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exchanges.sample.json5](exchanges.sample.json5)
- [packages/backtesting/src/exchange/memory-exchange.ts](packages/backtesting/src/exchange/memory-exchange.ts)
- [packages/exchanges/eslint.config.js](packages/exchanges/eslint.config.js)
- [packages/exchanges/src/cache.ts](packages/exchanges/src/cache.ts)
- [packages/exchanges/src/client/cache/providers/memory-cache.provider.ts](packages/exchanges/src/client/cache/providers/memory-cache.provider.ts)
- [packages/exchanges/src/client/constants.ts](packages/exchanges/src/client/constants.ts)
- [packages/exchanges/src/client/index.ts](packages/exchanges/src/client/index.ts)
- [packages/exchanges/src/exchange.provider.ts](packages/exchanges/src/exchange.provider.ts)
- [packages/exchanges/src/exchanges/ccxt/exchange.ts](packages/exchanges/src/exchanges/ccxt/exchange.ts)
- [packages/exchanges/src/exchanges/ccxt/factory.ts](packages/exchanges/src/exchanges/ccxt/factory.ts)
- [packages/exchanges/src/exchanges/ccxt/normalize.ts](packages/exchanges/src/exchanges/ccxt/normalize.ts)
- [packages/exchanges/src/exchanges/ccxt/paper-exchange.ts](packages/exchanges/src/exchanges/ccxt/paper-exchange.ts)
- [packages/exchanges/src/exchanges/index.ts](packages/exchanges/src/exchanges/index.ts)
- [packages/exchanges/src/index.ts](packages/exchanges/src/index.ts)
- [packages/exchanges/src/server/cache/providers/prisma-cache.provider.ts](packages/exchanges/src/server/cache/providers/prisma-cache.provider.ts)
- [packages/exchanges/src/types/exchange-credentials.interface.ts](packages/exchanges/src/types/exchange-credentials.interface.ts)
- [packages/exchanges/src/types/exchange.interface.ts](packages/exchanges/src/types/exchange.interface.ts)
- [packages/exchanges/src/types/index.ts](packages/exchanges/src/types/index.ts)
- [packages/exchanges/src/types/normalize.interface.ts](packages/exchanges/src/types/normalize.interface.ts)
- [packages/exchanges/src/utils/next/fetcher.ts](packages/exchanges/src/utils/next/fetcher.ts)
- [packages/exchanges/tsconfig.json](packages/exchanges/tsconfig.json)
- [packages/types/src/common/enums.ts](packages/types/src/common/enums.ts)
- [packages/types/src/exchange/index.ts](packages/types/src/exchange/index.ts)
- [packages/types/src/exchange/market-data/get-orderbook.ts](packages/types/src/exchange/market-data/get-orderbook.ts)
- [packages/types/src/exchange/market-data/get-ticker.ts](packages/types/src/exchange/market-data/get-ticker.ts)
- [packages/types/src/exchange/trade/place-market-order.ts](packages/types/src/exchange/trade/place-market-order.ts)
- [packages/types/src/exchange/trade/place-order.ts](packages/types/src/exchange/trade/place-order.ts)

</details>



This page documents how OpenTrader connects to and interacts with cryptocurrency exchanges. The exchange integration layer provides a unified interface for trading operations, market data retrieval, and account management across different exchanges. For specific details on implementing trading strategies using exchange data, see [Trading Strategies](#2.2), and for information about the market data pipeline, see [Market Data Pipeline](#4).

## Architecture Overview

The exchange integration system is built around a core interface (`IExchange`) with multiple implementations for different scenarios (real trading, paper trading, and backtesting). An `ExchangeProvider` manages instances of these exchanges to optimize resource usage.

```mermaid
classDiagram
    class IExchange {
        <<interface>>
        +isPaper: boolean
        +exchangeCode: ExchangeCode
        +destroy() Promise~void~
        +accountAssets() Promise~IAccountAsset[]~
        +placeOrder() Promise~IPlaceOrderResponse~
        +placeLimitOrder() Promise~IPlaceLimitOrderResponse~
        +placeMarketOrder() Promise~IPlaceMarketOrderResponse~
    }

    class CCXTExchange {
        +isPaper: boolean
        +exchangeCode: ExchangeCode
        +ccxt: Exchange
        +constructor(exchangeCode, credentials)
    }

    class PaperExchange {
        +isPaper: boolean
        +constructor(exchangeCode)
        -match() Promise~void~
    }

    class MemoryExchange {
        +ccxt: any
        +exchangeCode: ExchangeCode
        +isPaper: boolean
        +constructor(marketSimulator)
    }

    class ExchangeProvider {
        -privateExchanges: Map
        -publicExchanges: Map
        +fromAccount(exchangeAccount) IExchange
        +fromCode(exchangeCode) IExchange
        +removeByAccountId(id) void
    }

    IExchange <|.. CCXTExchange
    IExchange <|.. MemoryExchange
    CCXTExchange <|-- PaperExchange
    ExchangeProvider ..> IExchange : "creates & manages"
```

Sources: [packages/exchanges/src/types/exchange.interface.ts](), [packages/exchanges/src/exchanges/ccxt/exchange.ts](), [packages/exchanges/src/exchanges/ccxt/paper-exchange.ts](), [packages/backtesting/src/exchange/memory-exchange.ts](), [packages/exchanges/src/exchange.provider.ts]()

## Exchange Interface

The `IExchange` interface defines the standard methods for interacting with cryptocurrency exchanges. This allows the trading engine to work with different exchange implementations interchangeably.

Key methods include:
- Account operations: `accountAssets()`
- Order placement: `placeOrder()`, `placeLimitOrder()`, `placeMarketOrder()`, `placeStopOrder()`
- Order management: `getLimitOrder()`, `cancelLimitOrder()`, `getOpenOrders()`, `getClosedOrders()`
- Market data: `getTicker()`, `getMarketPrice()`, `getCandlesticks()`, `getSymbol()`, `getSymbols()`
- WebSocket streams: `watchOrders()`, `watchCandles()`, `watchTrades()`, `watchOrderbook()`, `watchTicker()`

Sources: [packages/exchanges/src/types/exchange.interface.ts:36-65]()

## Exchange Implementations

### CCXTExchange

The primary exchange implementation that uses the CCXT library to communicate with real cryptocurrency exchanges. CCXT provides a unified interface to interact with multiple exchanges through a single API.

```mermaid
flowchart LR
    subgraph ExchangeIntegration ["OpenTrader Exchange Integration"]
        CCXTExchange["CCXTExchange"]
        normalize["normalize functions"]
    end

    subgraph CCXT ["CCXT Library"]
        ccxtExchange["Exchange class (e.g., okx, binance)"]
        ccxtMethods["API methods"]
    end
    
    subgraph Exchange ["Crypto Exchange"]
        api["REST/WebSocket API"]
    end

    CCXTExchange -->|"instantiates"| ccxtExchange
    CCXTExchange -->|"transforms data with"| normalize
    ccxtExchange -->|"calls"| ccxtMethods
    ccxtMethods -->|"communicates with"| api
```

Key features:
- Creates and configures a CCXT Pro instance for the specified exchange
- Maps internal request formats to CCXT parameters
- Normalizes CCXT responses back to internal data structures
- Handles authentication with exchange credentials
- Supports sandbox/testnet modes

Sources: [packages/exchanges/src/exchanges/ccxt/exchange.ts:60-255](), [packages/exchanges/src/exchanges/ccxt/normalize.ts]()

### PaperExchange

The paper trading exchange extends CCXTExchange to provide simulated trading. It uses real market data from the exchange but simulates order execution without using real funds.

Key features:
- Stores simulated orders and assets in the database
- Implements an order matching engine to simulate fills based on real market prices
- Emits order updates via WebSocket similar to real exchanges
- Useful for testing strategies without financial risk

Paper trading simulates limit order execution by watching real market data and triggering fills when price conditions are met:

```mermaid
sequenceDiagram
    participant User as "Trading Engine"
    participant Paper as "PaperExchange"
    participant CCXT as "CCXT (Market Data)"
    participant DB as "Database"
    
    User->>Paper: placeLimitOrder()
    Paper->>DB: Create order record
    Paper->>User: Return order ID
    
    loop Order matching
        Paper->>CCXT: watchTickers()
        CCXT-->>Paper: Real-time price updates
        
        alt Price conditions met
            Paper->>DB: Update order status to filled
            Paper->>User: Emit order update
        end
    end
```

Sources: [packages/exchanges/src/exchanges/ccxt/paper-exchange.ts:50-379]()

### MemoryExchange

A lightweight exchange implementation used specifically for backtesting. It provides minimal implementations of the exchange interface methods, focusing only on what's needed during backtesting.

Sources: [packages/backtesting/src/exchange/memory-exchange.ts:35-212]()

## Exchange Provider

The `ExchangeProvider` class manages exchange instances, creating and caching them as needed to avoid unnecessary duplication and improve performance.

```mermaid
flowchart TD
    subgraph Trading ["Trading Engine"]
        bot["Bot"]
        trades["Smart Trades"]
    end
    
    subgraph Provider ["ExchangeProvider"]
        fromAccount["fromAccount()"]
        fromCode["fromCode()"]
        privateCache["privateExchanges cache"]
        publicCache["publicExchanges cache"]
    end
    
    subgraph Exchanges ["Exchange Implementations"]
        ccxt["CCXTExchange"]
        paper["PaperExchange"]
    end
    
    bot -->|"uses"| fromAccount
    trades -->|"uses"| fromAccount
    
    fromAccount -->|"checks"| privateCache
    fromCode -->|"checks"| publicCache
    
    privateCache -->|"returns cached or creates"| ccxt
    privateCache -->|"returns cached or creates"| paper
    publicCache -->|"returns cached or creates"| ccxt
```

Key features:
- `fromAccount()`: Gets or creates an exchange instance for a specific exchange account with credentials
- `fromCode()`: Gets or creates a public-only exchange instance for general market data
- `removeByAccountId()`: Cleans up and removes exchange instances when no longer needed
- Caches instances to prevent excessive object creation and API connections

Sources: [packages/exchanges/src/exchange.provider.ts:31-107]()

## Data Normalization

A key component of the exchange integration is the normalization system that translates between CCXT's data formats and OpenTrader's internal data structures.

```mermaid
flowchart LR
    subgraph InternalSystem ["OpenTrader Internal Types"]
        iRequest["IPlaceOrderRequest"]
        iResponse["IPlaceOrderResponse"]
    end
    
    subgraph NormalizeModule ["normalize functions"]
        requestNormalizer["normalize.placeOrder.request()"]
        responseNormalizer["normalize.placeOrder.response()"]
    end
    
    subgraph CCXT ["CCXT Types"]
        ccxtParams["CCXT Parameters Array"]
        ccxtResponse["CCXT Order Object"]
    end
    
    iRequest -->|"transforms to"| requestNormalizer
    requestNormalizer -->|"outputs"| ccxtParams
    ccxtResponse -->|"transforms to"| responseNormalizer
    responseNormalizer -->|"outputs"| iResponse
```

The normalization module provides functions for:
- Transforming internal request objects to CCXT parameter arrays
- Converting CCXT response objects to internal response types
- Standardizing data structures across different exchanges
- Handling exchange-specific quirks in a central location

Sources: [packages/exchanges/src/exchanges/ccxt/normalize.ts:7-298](), [packages/exchanges/src/types/normalize.interface.ts:37-134]()

## Supported Exchanges

OpenTrader currently supports the following cryptocurrency exchanges:

| Exchange Code | Exchange Name | Implementation |
|---------------|---------------|----------------|
| OKX | OKX | CCXTExchange |
| BYBIT | Bybit | CCXTExchange |
| BITGET | Bitget | CCXTExchange |
| BINANCE | Binance | CCXTExchange |
| KRAKEN | Kraken | CCXTExchange |
| COINBASE | Coinbase | CCXTExchange |
| GATEIO | Gate.io | CCXTExchange |

Sources: [packages/exchanges/src/exchanges/index.ts:5-13](), [packages/types/src/common/enums.ts:15-26]()

## Market Data Caching

To optimize performance and reduce API calls, the exchange integration implements a caching system for market data:

```mermaid
flowchart TD
    subgraph Exchange ["Exchange Class"]
        loadMarkets["loadMarkets()"]
        getSymbols["getSymbols()"]
    end
    
    subgraph CacheSystem ["Cache System"]
        provider["CacheProvider"]
        getMarkets["getMarkets()"]
        cacheMarkets["cacheMarkets()"]
    end
    
    subgraph Storage ["Storage Options"]
        memory["MemoryCacheProvider"]
        prisma["PrismaCacheProvider"]
    end
    
    loadMarkets -->|"calls"| getMarkets
    getSymbols -->|"uses cached data from"| loadMarkets
    
    getMarkets -->|"checks cache"| memory
    
    alt "Cache miss"
        getMarkets -->|"fetches from exchange"| exchange["CCXT Exchange"]
        exchange -->|"returns"| markets["Market Data"]
        markets -->|"stored by"| cacheMarkets
        cacheMarkets -->|"saves to"| memory
    end
```

Key features:
- In-memory caching of market data to reduce API calls
- Optional persistent caching with database storage
- Configurable cache providers (Memory or Prisma)
- Significant performance improvements for frequently accessed data

Sources: [packages/exchanges/src/client/cache/providers/memory-cache.provider.ts](), [packages/exchanges/src/server/cache/providers/prisma-cache.provider.ts]()

## Exchange Account Configuration

Exchange accounts require the following configuration:

```json
{
  "name": "Exchange Account Name",
  "apiKey": "YOUR_API_KEY",
  "secretKey": "YOUR_SECRET_KEY",
  "password": "YOUR_PASSWORD", // Required for some exchanges like OKX
  "exchangeCode": "OKX", // Exchange identifier
  "isDemoAccount": false, // Use exchange's sandbox/testnet
  "isPaperAccount": false // Use internal paper trading simulation
}
```

Sources: [packages/exchanges/src/types/exchange-credentials.interface.ts](), [exchanges.sample.json5]()

## Data Flow in Exchange Operations

The following diagram illustrates the typical data flow for an exchange operation (e.g., placing an order):

```mermaid
sequenceDiagram
    participant Trading as "Trading Engine"
    participant Provider as "ExchangeProvider"
    participant Exchange as "Exchange Instance"
    participant Normalize as "Normalize Functions"
    participant CCXT as "CCXT Library"
    participant API as "Exchange API"

    Trading->>Provider: Get exchange instance
    Provider-->>Trading: Return exchange instance
    
    Trading->>Exchange: placeOrder(params)
    Exchange->>Normalize: normalize.placeOrder.request(params)
    Normalize-->>Exchange: Normalized parameters
    
    Exchange->>CCXT: createOrder(...args)
    CCXT->>API: HTTP/WS API request
    API-->>CCXT: Response
    
    CCXT-->>Exchange: Order data
    Exchange->>Normalize: normalize.placeOrder.response(data)
    Normalize-->>Exchange: Normalized response
    Exchange-->>Trading: Order response
```

Sources: [packages/exchanges/src/exchanges/ccxt/exchange.ts:112-117](), [packages/exchanges/src/exchanges/ccxt/normalize.ts:40-56]()

## Method Reference Table

The following table lists key methods available on exchange implementations:

| Method | Description | Parameter Example | Response Example |
|--------|-------------|-------------------|------------------|
| `accountAssets()` | Retrieves account balances | N/A | `[{ currency: 'BTC', balance: 0.1, availableBalance: 0.1 }]` |
| `placeOrder()` | Places a market or limit order | `{ symbol: 'BTC/USDT', side: 'buy', quantity: 0.1, type: 'limit', price: 50000 }` | `{ orderId: '1234' }` |
| `placeLimitOrder()` | Places a limit order | `{ symbol: 'BTC/USDT', side: 'buy', quantity: 0.1, price: 50000 }` | `{ orderId: '1234' }` |
| `placeMarketOrder()` | Places a market order | `{ symbol: 'BTC/USDT', side: 'buy', quantity: 0.1 }` | `{ orderId: '1234' }` |
| `cancelLimitOrder()` | Cancels a limit order | `{ orderId: '1234', symbol: 'BTC/USDT' }` | `{ orderId: '1234' }` |
| `getOpenOrders()` | Retrieves open orders | `{ symbol: 'BTC/USDT' }` | `[{ exchangeOrderId: '1234', side: 'buy', ... }]` |
| `getMarketPrice()` | Gets current market price | `{ symbol: 'BTC/USDT' }` | `{ symbol: 'BTC/USDT', price: 50000 }` |
| `getCandlesticks()` | Retrieves candlestick data | `{ symbol: 'BTC/USDT', bar: '1h', limit: 100 }` | `[{ timestamp: 1234, open: 50000, ... }]` |
| `watchOrderbook()` | Streams orderbook data | `'BTC/USDT'` | `{ bids: [...], asks: [...] }` |

Sources: [packages/exchanges/src/types/exchange.interface.ts:36-65](), [packages/types/src/exchange/index.ts]()

## Usage Examples

### Creating an Exchange Instance

```typescript
// From an exchange account (authenticated)
const exchange = exchangeProvider.fromAccount(exchangeAccount);

// Public-only instance
const publicExchange = exchangeProvider.fromCode(ExchangeCode.BINANCE);
```

### Placing Orders

```typescript
// Limit order
const limitOrderResult = await exchange.placeLimitOrder({
  symbol: 'BTC/USDT',
  side: OrderSide.Buy,
  quantity: 0.01,
  price: 50000,
});

// Market order
const marketOrderResult = await exchange.placeMarketOrder({
  symbol: 'BTC/USDT',
  side: OrderSide.Buy,
  quantity: 0.01,
});
```

### Getting Market Data

```typescript
// Get current price
const price = await exchange.getMarketPrice({ symbol: 'BTC/USDT' });

// Get candlestick data
const candles = await exchange.getCandlesticks({
  symbol: 'BTC/USDT',
  bar: BarSize.ONE_HOUR,
  limit: 100,
});
```

## Related Documentation

- For specific exchange interface implementations, see [Exchange Interface](#3.1)
- For exchange account management, see [Account Management](#3.3)
- For market data pipeline built on top of exchange integration, see [Market Data Pipeline](#4)
- For trading strategy implementation using exchange integrations, see [Trading Strategies](#2.2)

---

# Page: Exchange Interface

# Exchange Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/backtesting/src/exchange/memory-exchange.ts](packages/backtesting/src/exchange/memory-exchange.ts)
- [packages/exchanges/src/exchanges/ccxt/exchange.ts](packages/exchanges/src/exchanges/ccxt/exchange.ts)
- [packages/exchanges/src/exchanges/ccxt/normalize.ts](packages/exchanges/src/exchanges/ccxt/normalize.ts)
- [packages/exchanges/src/exchanges/ccxt/paper-exchange.ts](packages/exchanges/src/exchanges/ccxt/paper-exchange.ts)
- [packages/exchanges/src/types/exchange.interface.ts](packages/exchanges/src/types/exchange.interface.ts)
- [packages/exchanges/src/types/normalize.interface.ts](packages/exchanges/src/types/normalize.interface.ts)
- [packages/exchanges/src/utils/next/fetcher.ts](packages/exchanges/src/utils/next/fetcher.ts)
- [packages/types/src/exchange/index.ts](packages/types/src/exchange/index.ts)
- [packages/types/src/exchange/market-data/get-orderbook.ts](packages/types/src/exchange/market-data/get-orderbook.ts)
- [packages/types/src/exchange/market-data/get-ticker.ts](packages/types/src/exchange/market-data/get-ticker.ts)
- [packages/types/src/exchange/trade/place-market-order.ts](packages/types/src/exchange/trade/place-market-order.ts)
- [packages/types/src/exchange/trade/place-order.ts](packages/types/src/exchange/trade/place-order.ts)

</details>



The Exchange Interface defines the standardized API that OpenTrader uses to interact with cryptocurrency exchanges. This interface provides a consistent way to access market data, place orders, and manage positions across different exchange platforms. This page documents the `IExchange` interface and its implementations, including `CCXTExchange`, `PaperExchange`, and `MemoryExchange`.

For information about how exchange instances are managed and provided to other parts of the system, see [Exchange Provider](#3.2).

## Interface Overview

The Exchange Interface acts as an abstraction layer between OpenTrader's trading engine and various cryptocurrency exchanges. It normalizes the differences between exchange-specific APIs, providing a unified interface for all exchange operations.

```mermaid
classDiagram
    class "IExchange" {
        +boolean isPaper
        +Exchange ccxt
        +ExchangeCode exchangeCode
        +destroy()
        +loadMarkets()
        +accountAssets()
        +getLimitOrder()
        +placeOrder()
        +placeLimitOrder()
        +placeMarketOrder()
        +placeStopOrder()
        +cancelLimitOrder()
        +getOpenOrders()
        +getClosedOrders()
        +getTicker()
        +getMarketPrice()
        +getCandlesticks()
        +getSymbols()
        +getSymbol()
        +watchOrders()
        +watchCandles()
        +watchTrades()
        +watchOrderbook()
        +watchTicker()
    }
    
    "IExchange" <|-- "CCXTExchange"
    "CCXTExchange" <|-- "PaperExchange"
    "IExchange" <|-- "MemoryExchange"
    
    class "CCXTExchange" {
        +constructor(exchangeCode, credentials)
        +normalization methods
    }
    
    class "PaperExchange" {
        +boolean matchingEnabled
        -match()
        -emitOrder()
    }
    
    class "MemoryExchange" {
        -MarketSimulator marketSimulator
    }

    "CCXTExchange" --> "normalize"
    "normalize" --> "CCXT Library"
```

Sources: [packages/exchanges/src/types/exchange.interface.ts:36-65](), [packages/exchanges/src/exchanges/ccxt/exchange.ts:60-255](), [packages/exchanges/src/exchanges/ccxt/paper-exchange.ts:50-379](), [packages/backtesting/src/exchange/memory-exchange.ts:35-212]()

## Exchange Implementations

OpenTrader provides three implementations of the `IExchange` interface:

1. **CCXTExchange**: Connects to real cryptocurrency exchanges using the CCXT library
2. **PaperExchange**: Simulates trading for paper trading (extends CCXTExchange)
3. **MemoryExchange**: Used for backtesting with historical data

### CCXTExchange

The `CCXTExchange` class provides a standardized way to interact with real cryptocurrency exchanges using the CCXT library. It handles the authentication, normalization, and API interactions with the exchanges.

```typescript
// Example of creating a CCXTExchange instance
const exchange = new CCXTExchange(
  ExchangeCode.Binance, 
  { 
    apiKey: 'your-api-key', 
    secretKey: 'your-secret-key' 
  }
);

// Example of fetching market data
const ticker = await exchange.getTicker('BTC/USDT');
```

Sources: [packages/exchanges/src/exchanges/ccxt/exchange.ts:60-255]()

### PaperExchange

The `PaperExchange` extends `CCXTExchange` to provide paper trading capabilities. It simulates order execution by watching real market prices but using simulated balances and orders stored in the database.

Key features:
- Simulated market and limit order execution
- Order matching based on real-time price data
- Maintenance of a local order book for paper trading

Sources: [packages/exchanges/src/exchanges/ccxt/paper-exchange.ts:50-379]()

### MemoryExchange

The `MemoryExchange` implements the `IExchange` interface for backtesting purposes. It uses historical data and a market simulator to test trading strategies without connecting to real exchanges.

Sources: [packages/backtesting/src/exchange/memory-exchange.ts:35-212]()

## Data Flow and Normalization

One of the key aspects of the Exchange Interface is the normalization of data to and from exchange-specific formats. This is handled by the `normalize.ts` file for the CCXT integration.

```mermaid
flowchart TD
    subgraph "Trading Engine"
        "Bot" --> "Trade Executor"
        "Trade Executor" --> "IExchange Methods"
    end
    
    subgraph "Exchange Interface Layer"
        "IExchange Methods" --> "Request Normalization"
        "Response Normalization" --> "IExchange Methods"
    end
    
    subgraph "Exchange Integration"
        "Request Normalization" --> "CCXT Methods"
        "CCXT Methods" --> "Response Normalization"
        "CCXT Methods" --> "Exchange APIs"
        "Exchange APIs" --> "CCXT Methods"
    end
    
    "Exchange APIs" --> "Cryptocurrency Exchanges"
    "Cryptocurrency Exchanges" --> "Exchange APIs"
```

Sources: [packages/exchanges/src/exchanges/ccxt/normalize.ts:1-298](), [packages/exchanges/src/types/normalize.interface.ts:1-135]()

### Normalization Process

The normalization process converts between OpenTrader's internal data formats and the formats required by exchanges. The `normalize.ts` file defines normalization functions for both requests and responses for each method in the `IExchange` interface.

Example of normalization for placing a limit order:

```mermaid
sequenceDiagram
    participant Trading as Trading Engine
    participant IExchange as IExchange Method
    participant Normalize as Normalize Functions
    participant CCXT as CCXT Library
    participant Exchange as Cryptocurrency Exchange
    
    Trading->>IExchange: placeLimitOrder(params)
    IExchange->>Normalize: normalize.placeLimitOrder.request(params)
    Normalize-->>IExchange: [symbol, side, quantity, price]
    IExchange->>CCXT: createLimitOrder(...)
    CCXT->>Exchange: API Request
    Exchange-->>CCXT: Response Data
    CCXT-->>IExchange: Order Data
    IExchange->>Normalize: normalize.placeLimitOrder.response(data)
    Normalize-->>IExchange: {orderId, clientOrderId}
    IExchange-->>Trading: Response
```

Sources: [packages/exchanges/src/exchanges/ccxt/normalize.ts:58-64](), [packages/exchanges/src/types/normalize.interface.ts:53-56]()

## Interface Methods

The `IExchange` interface provides various methods categorized by functionality:

### Market Data Methods

| Method | Description | Return Type |
|--------|-------------|-------------|
| `getTicker` | Gets current ticker data for a symbol | `Promise<ITicker>` |
| `getMarketPrice` | Gets current market price for a symbol | `Promise<IGetMarketPriceResponse>` |
| `getCandlesticks` | Gets historical OHLCV candlestick data | `Promise<ICandlestick[]>` |
| `getSymbols` | Gets information about all available symbols | `Promise<ISymbolInfo[]>` |
| `getSymbol` | Gets detailed information about a specific symbol | `Promise<ISymbolInfo>` |
| `watchOrderbook` | Subscribes to orderbook updates | `Promise<IOrderbook>` |
| `watchTicker` | Subscribes to ticker updates | `Promise<ITicker>` |
| `watchCandles` | Subscribes to candlestick updates | `Promise<ICandlestick[]>` |
| `watchTrades` | Subscribes to trade updates | `Promise<IWatchTradesResponse>` |

Sources: [packages/exchanges/src/types/exchange.interface.ts:55-64](), [packages/types/src/exchange/market-data/get-ticker.ts:1-16](), [packages/types/src/exchange/market-data/get-orderbook.ts:1-22]()

### Trading Methods

| Method | Description | Return Type |
|--------|-------------|-------------|
| `placeOrder` | Places a market or limit order | `Promise<IPlaceOrderResponse>` |
| `placeLimitOrder` | Places a limit order | `Promise<IPlaceLimitOrderResponse>` |
| `placeMarketOrder` | Places a market order | `Promise<IPlaceMarketOrderResponse>` |
| `placeStopOrder` | Places a stop order | `Promise<IPlaceStopOrderResponse>` |
| `cancelLimitOrder` | Cancels a limit order | `Promise<ICancelLimitOrderResponse>` |

Sources: [packages/exchanges/src/types/exchange.interface.ts:48-52](), [packages/types/src/exchange/trade/place-order.ts:1-38](), [packages/types/src/exchange/trade/place-market-order.ts:1-28]()

### Order Management Methods

| Method | Description | Return Type |
|--------|-------------|-------------|
| `getLimitOrder` | Gets information about a specific order | `Promise<IGetLimitOrderResponse>` |
| `getOpenOrders` | Gets all open orders for a symbol | `Promise<IGetOpenOrdersResponse>` |
| `getClosedOrders` | Gets all closed orders for a symbol | `Promise<IGetClosedOrdersResponse>` |
| `watchOrders` | Subscribes to order updates | `Promise<IWatchOrdersResponse>` |

Sources: [packages/exchanges/src/types/exchange.interface.ts:47-54](), [packages/exchanges/src/types/exchange.interface.ts:60]()

### Account Methods

| Method | Description | Return Type |
|--------|-------------|-------------|
| `accountAssets` | Gets account balance information | `Promise<IAccountAsset[]>` |
| `loadMarkets` | Loads market definitions from the exchange | `Promise<Record<string, Market>>` |
| `destroy` | Closes connections and cleans up resources | `Promise<void>` |

Sources: [packages/exchanges/src/types/exchange.interface.ts:42-46]()

## CCXT Integration

The `CCXTExchange` implementation uses the CCXT library to interact with cryptocurrency exchanges. CCXT provides a unified API for trading on various cryptocurrency exchanges.

```mermaid
flowchart TD
    subgraph "OpenTrader Exchange System"
        "IExchange Interface" --> "CCXTExchange Implementation"
        "CCXTExchange Implementation" --> "normalize.ts"
    end
    
    "CCXTExchange Implementation" --> "CCXT Pro Library"
    "CCXT Pro Library" --> "Exchange APIs"
    
    subgraph "Supported Exchanges"
        "Exchange APIs" --> "Binance"
        "Exchange APIs" --> "Coinbase"
        "Exchange APIs" --> "OKX"
        "Exchange APIs" --> "Bybit"
        "Exchange APIs" --> "Other Exchanges"
    end
```

The integration with CCXT involves several key components:

1. **Exchange Instance Creation**: The `CCXTExchange` constructor creates a CCXT exchange instance based on the provided exchange code and credentials.

2. **Request Normalization**: Before sending requests to CCXT, the `CCXTExchange` normalizes the request parameters.

3. **Response Normalization**: After receiving responses from CCXT, the data is normalized to OpenTrader's format.

4. **Error Handling**: The implementation handles CCXT-specific errors and converts them to OpenTrader's error format.

Sources: [packages/exchanges/src/exchanges/ccxt/exchange.ts:60-88](), [packages/exchanges/src/utils/next/fetcher.ts:1-10]()

## Conclusion

The Exchange Interface provides a unified way to interact with cryptocurrency exchanges in OpenTrader. By abstracting away the differences between exchanges, it allows the rest of the system to operate on a consistent API, regardless of which exchange is being used.

The interface supports three implementations:
- `CCXTExchange` for real trading
- `PaperExchange` for simulated trading
- `MemoryExchange` for backtesting

Each implementation provides the same API, making it easy to switch between different modes of operation without changing the rest of the codebase.

---

# Page: Exchange Provider

# Exchange Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exchanges.sample.json5](exchanges.sample.json5)
- [packages/bot/src/channels/candles/candles.watcher.ts](packages/bot/src/channels/candles/candles.watcher.ts)
- [packages/bot/src/channels/index.ts](packages/bot/src/channels/index.ts)
- [packages/bot/src/index.ts](packages/bot/src/index.ts)
- [packages/bot/tsconfig.json](packages/bot/tsconfig.json)
- [packages/exchanges/eslint.config.js](packages/exchanges/eslint.config.js)
- [packages/exchanges/src/cache.ts](packages/exchanges/src/cache.ts)
- [packages/exchanges/src/client/cache/providers/memory-cache.provider.ts](packages/exchanges/src/client/cache/providers/memory-cache.provider.ts)
- [packages/exchanges/src/client/constants.ts](packages/exchanges/src/client/constants.ts)
- [packages/exchanges/src/client/index.ts](packages/exchanges/src/client/index.ts)
- [packages/exchanges/src/exchange.provider.ts](packages/exchanges/src/exchange.provider.ts)
- [packages/exchanges/src/exchanges/ccxt/factory.ts](packages/exchanges/src/exchanges/ccxt/factory.ts)
- [packages/exchanges/src/exchanges/index.ts](packages/exchanges/src/exchanges/index.ts)
- [packages/exchanges/src/index.ts](packages/exchanges/src/index.ts)
- [packages/exchanges/src/server/cache/providers/prisma-cache.provider.ts](packages/exchanges/src/server/cache/providers/prisma-cache.provider.ts)
- [packages/exchanges/src/types/exchange-credentials.interface.ts](packages/exchanges/src/types/exchange-credentials.interface.ts)
- [packages/exchanges/src/types/index.ts](packages/exchanges/src/types/index.ts)
- [packages/exchanges/tsconfig.json](packages/exchanges/tsconfig.json)
- [packages/processing/src/exchange-account/exchange-account.processor.ts](packages/processing/src/exchange-account/exchange-account.processor.ts)
- [packages/types/src/common/enums.ts](packages/types/src/common/enums.ts)

</details>



The Exchange Provider is a central component in OpenTrader's exchange integration system. It manages and caches exchange instances to optimize performance and prevent hitting exchange rate limits. This page documents the Exchange Provider's architecture, usage patterns, and integration with other system components.

For information about exchange implementation details and the exchange interface, see [Exchange Interface](#3.1). For details on how exchange accounts are configured and stored, see [Account Management](#3.3).

## Purpose and Functionality

The Exchange Provider serves several key purposes in the OpenTrader system:

1. **Instance Caching**: Creates and caches exchange instances to avoid unnecessary reconnections and market data refetching
2. **Rate Limit Management**: Prevents hitting exchange rate limits by reusing existing connections
3. **Exchange Access**: Provides unified access to both public and private exchange endpoints
4. **Instance Lifecycle**: Manages the lifecycle of exchange connections

The provider differentiates between private exchanges (requiring credentials) and public exchanges (for accessing public endpoints only).

Sources:
[packages/exchanges/src/exchange.provider.ts:30-39]()

## Architecture

The Exchange Provider is implemented as a singleton class that maintains two separate caches: one for private exchanges (associated with specific exchange accounts) and another for public exchanges (identified by exchange code only).

```mermaid
classDiagram
    class ExchangeProvider {
        -privateExchanges: Map<ExchangeAccountId, IExchange>
        -publicExchanges: Map<ExchangeCode, IExchange>
        +fromAccount(exchangeAccount): IExchange
        +fromCode(exchangeCode): IExchange
        +removeByAccountId(id): void
    }
    
    class IExchange {
        <<interface>>
    }
    
    ExchangeProvider --> "0..*" IExchange : manages

    class exchanges {
        <<object>>
        +OKX: function
        +BYBIT: function
        +BITGET: function
        +BINANCE: function
        +KRAKEN: function
        +COINBASE: function
        +GATEIO: function
    }
    
    ExchangeProvider --> exchanges : uses to create instances
```

The ExchangeProvider is created as a singleton instance, making it globally available throughout the application:

```mermaid
graph TD
    subgraph "Exchange Provider System"
        exchangeProvider["exchangeProvider (singleton)"]
        ExchangeProviderClass["ExchangeProvider class"]
        exchangeProvider --> ExchangeProviderClass
        
        subgraph "Exchange Instances"
            privateExchanges["privateExchanges (with credentials)"]
            publicExchanges["publicExchanges (public API only)"]
        end
        
        ExchangeProviderClass --> privateExchanges
        ExchangeProviderClass --> publicExchanges
    end
    
    subgraph "Exchange Creation"
        exchanges["exchanges factory object"]
        createExchange["createExchange factory function"]
        CCXTExchange["CCXTExchange class"]
        PaperExchange["PaperExchange class"]
        
        exchanges --> createExchange
        createExchange --> CCXTExchange
        createExchange --> PaperExchange
    end
    
    ExchangeProviderClass --> exchanges : "creates instances using"
    
    subgraph "Consumers"
        ExchangeAccountProcessor["ExchangeAccountProcessor"]
        CandlesWatcher["CandlesWatcher"]
        OtherComponents["Other Components"]
    end
    
    exchangeProvider --> ExchangeAccountProcessor : "used by"
    exchangeProvider --> CandlesWatcher : "used by"
    exchangeProvider --> OtherComponents : "used by"
```

Sources:
[packages/exchanges/src/exchange.provider.ts:31-109]()
[packages/exchanges/src/exchanges/index.ts:1-16]()
[packages/exchanges/src/exchanges/ccxt/factory.ts:1-13]()

## Key Components

### Private vs Public Exchanges

The Exchange Provider maintains two separate caches:

1. **Private Exchanges**: Accessed via `fromAccount()`, these instances require account credentials and are identified by exchange account ID
2. **Public Exchanges**: Accessed via `fromCode()`, these instances access only public endpoints and are identified by exchange code

This separation allows for efficient reuse of connections based on the specific requirements.

Sources:
[packages/exchanges/src/exchange.provider.ts:35-39]()

### Exchange Creation Process

When an exchange instance is requested, the provider follows this process:

1. Check if a matching instance already exists in the cache
2. If found, return the cached instance
3. If not found, create a new instance using the appropriate factory function
4. Store the new instance in the cache
5. Return the new instance

This ensures each unique combination of exchange code and credentials only creates one exchange instance.

Sources:
[packages/exchanges/src/exchange.provider.ts:41-89]()

## Using the Exchange Provider

### Obtaining an Exchange Instance

There are two primary methods to obtain exchange instances:

#### From an Exchange Account

Used when you need to interact with an exchange using specific account credentials:

```typescript
const exchange = exchangeProvider.fromAccount(exchangeAccount);
```

This method requires an `ExchangeAccountWithCredentials` object containing the account's exchange code and credentials.

Sources:
[packages/exchanges/src/exchange.provider.ts:41-67]()
[packages/processing/src/exchange-account/exchange-account.processor.ts:22-25]()

#### From an Exchange Code

Used when you only need to access public endpoints of an exchange:

```typescript
const exchange = exchangeProvider.fromCode(exchangeCode);
```

This method requires only an `ExchangeCode` value (e.g., "BINANCE", "OKX").

Sources:
[packages/exchanges/src/exchange.provider.ts:69-89]()

### Removing Exchange Instances

When an exchange connection is no longer needed (e.g., when an exchange account is deleted), it can be properly cleaned up:

```typescript
exchangeProvider.removeByAccountId(accountId);
```

This properly destroys the exchange instance and removes it from the cache.

Sources:
[packages/exchanges/src/exchange.provider.ts:91-106]()

## Integration with System Components

```mermaid
graph TD
    subgraph "Exchange Provider System"
        exchangeProvider["exchangeProvider"]
        privateCache["Private Exchanges Cache"]
        publicCache["Public Exchanges Cache"]
        
        exchangeProvider --> privateCache
        exchangeProvider --> publicCache
    end
    
    subgraph "Exchange Implementations"
        CCXTExchange["CCXTExchange"]
        PaperExchange["PaperExchange"]
        
        CCXTExchange --> CCXT["CCXT Library"]
        PaperExchange --> CCXTExchange
    end
    
    privateCache --> CCXTExchange : "contains"
    privateCache --> PaperExchange : "contains"
    publicCache --> CCXTExchange : "contains"
    
    subgraph "Consumers"
        ExchangeAccountProcessor["ExchangeAccountProcessor"]
        CandlesWatcher["CandlesWatcher"]
        OrdersStream["OrdersStream"]
        TickerWatcher["TickerWatcher"]
    end
    
    ExchangeAccountProcessor --> exchangeProvider : "1. Gets exchange"
    ExchangeAccountProcessor --> SyncOrders["2. Syncs orders"]
    
    CandlesWatcher --> exchangeProvider : "1. Gets exchange"
    CandlesWatcher --> WatchCandles["2. Watches candles"]
    
    MemoryCache["MemoryCacheProvider"]
    PrismaCache["PrismaCacheProvider"]
    Cache["cache"]
    
    Cache --> MemoryCache : "default"
    Cache --> PrismaCache : "alternative"
    
    CCXTExchange --> Cache : "uses for markets caching"
```

### Exchange Account Processor

The `ExchangeAccountProcessor` uses the Exchange Provider to obtain exchange instances for order synchronization and other operations:

```typescript
class ExchangeAccountProcessor {
  private exchange: IExchange;
  
  constructor(exchangeAccount: ExchangeAccountWithCredentials) {
    this.exchange = exchangeProvider.fromAccount(exchangeAccount);
  }
  
  // Methods that use the exchange instance...
}
```

The processor uses the obtained exchange instance to synchronize orders between the exchange and the database, fetch order information, and perform other exchange-related operations.

Sources:
[packages/processing/src/exchange-account/exchange-account.processor.ts:16-183]()

### Market Data Watchers

Components like `CandlesWatcher` use exchange instances (which may be obtained through the Exchange Provider) to watch for market data changes:

```typescript
class CandlesWatcher extends EventEmitter {
  constructor(symbol: string, exchange: IExchange) {
    super();
    this.symbol = symbol;
    this.exchange = exchange;
  }
  
  // Methods that use the exchange instance...
}
```

These watchers establish websocket connections through the exchange instances to receive real-time updates.

Sources:
[packages/bot/src/channels/candles/candles.watcher.ts:12-78]()

## Caching System

The Exchange Provider works alongside a caching system for market data to further optimize performance. This system includes:

- **MemoryCacheProvider**: Default cache provider that stores market data in memory
- **PrismaCacheProvider**: Alternative cache provider that stores market data in the database

These cache providers help reduce the number of API calls to exchanges by caching market data, complementing the instance caching provided by the Exchange Provider.

Sources:
[packages/exchanges/src/client/cache/providers/memory-cache.provider.ts:1-57]()
[packages/exchanges/src/server/cache/providers/prisma-cache.provider.ts:1-54]()
[packages/exchanges/src/cache.ts:1-19]()

## Supported Exchanges

The Exchange Provider supports the following exchanges through integration with the CCXT library:

| Exchange Code | Description |
|---------------|-------------|
| OKX           | OKX Exchange |
| BYBIT         | Bybit Exchange |
| BITGET        | Bitget Exchange |
| BINANCE       | Binance Exchange |
| KRAKEN        | Kraken Exchange |
| COINBASE      | Coinbase Exchange |
| GATEIO        | Gate.io Exchange |

Sources:
[packages/exchanges/src/exchanges/index.ts:1-16]()
[packages/types/src/common/enums.ts:15-25]()
[packages/exchanges/src/client/constants.ts:1-16]()

## Sample Configuration

An example of exchange credentials configuration:

```json
{
  "DEFAULT": {
    "name": "OKX Live",
    "apiKey": "exchange_api_key",
    "secretKey": "exchange_secret_key",
    "password": "exchange_password",
    "exchangeCode": "OKX"
  }
}
```

Sources:
[exchanges.sample.json5:1-10]()

---

# Page: Account Management

# Account Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/bot/src/channels/candles/candles.watcher.ts](packages/bot/src/channels/candles/candles.watcher.ts)
- [packages/bot/src/channels/index.ts](packages/bot/src/channels/index.ts)
- [packages/bot/src/index.ts](packages/bot/src/index.ts)
- [packages/bot/tsconfig.json](packages/bot/tsconfig.json)
- [packages/processing/src/exchange-account/exchange-account.processor.ts](packages/processing/src/exchange-account/exchange-account.processor.ts)

</details>



This document describes how OpenTrader manages exchange accounts, including account configuration, storage of exchange credentials, and synchronization of orders between the trading platform and exchanges. For information on the exchange interfaces and API implementations, see [Exchange Interface](#3.1). For details on how exchange instances are created and managed, see [Exchange Provider](#3.2).

## Overview

Account management in OpenTrader revolves around the `ExchangeAccountProcessor` class, which provides a bridge between the database representation of exchange accounts and the actual exchange API. This processor handles order synchronization, status updates, and manages the communication with cryptocurrency exchanges.

```mermaid
graph TD
    subgraph "Exchange Account Management"
        ExchangeAccountProcessor["ExchangeAccountProcessor"]
        ExchangeCredentials["Exchange Credentials"]
        OrderSync["Order Synchronization"]
    end

    subgraph "Database Layer"
        ExchangeAccount["ExchangeAccount Model"]
        Order["Order Model"]
        SmartTrade["SmartTrade Model"]
    end

    subgraph "Exchange Layer"
        ExchangeProvider["Exchange Provider"]
        IExchange["IExchange Interface"]
        CCXTExchange["CCXT Exchange"]
    end

    subgraph "Trading Engine"
        Bot["Bot"]
        TradeExecution["Trade Execution"]
    end

    ExchangeAccountProcessor -->|"uses"| ExchangeProvider
    ExchangeAccountProcessor -->|"syncs"| Order
    ExchangeAccountProcessor -->|"manages"| ExchangeCredentials
    
    ExchangeProvider -->|"creates"| IExchange
    IExchange -->|"implements"| CCXTExchange
    
    ExchangeAccount -->|"referenced by"| SmartTrade
    ExchangeAccount -->|"referenced by"| Bot
    
    SmartTrade -->|"creates"| Order
    Bot -->|"creates"| SmartTrade
    
    TradeExecution -->|"uses"| ExchangeAccountProcessor
```

Sources: [packages/processing/src/exchange-account/exchange-account.processor.ts:16-25]()

## Account Data Structure

Exchange accounts in OpenTrader contain both the connection details for the exchange and the user's API credentials. The system protects sensitive information while providing a unified interface to interact with various cryptocurrency exchanges.

```mermaid
erDiagram
    ExchangeAccount {
        int id
        string name
        string exchangeCode
        boolean enabled
        json test
    }
    
    ExchangeCredentials {
        string apiKey
        string secret
        string password
        string uid
    }
    
    User ||--o{ ExchangeAccount : "owns"
    ExchangeAccount ||--|| ExchangeCredentials : "has"
    ExchangeAccount ||--o{ SmartTrade : "executes"
    ExchangeAccount ||--o{ Bot : "used by"
    
    Bot ||--o{ SmartTrade : "creates"
    SmartTrade ||--o{ Order : "contains"
```

Sources: [packages/processing/src/exchange-account/exchange-account.processor.ts:2-3]()

## Order Synchronization Process

One of the primary functions of account management is keeping orders in sync between the OpenTrader database and the exchange. The `ExchangeAccountProcessor` handles this process through its `syncOrders` method.

```mermaid
sequenceDiagram
    participant Platform as "Trading Platform"
    participant Processor as "ExchangeAccountProcessor"
    participant DB as "Database (xprisma)"
    participant Exchange as "Exchange API"
    
    Platform->>Processor: syncOrders()
    Processor->>DB: findMany placed orders
    DB-->>Processor: orders with status "Placed"
    
    loop For each order
        Processor->>Processor: fetchExchangeOrder(order)
        Processor->>Processor: getOrders(symbol)
        
        alt Orders cached
            Processor-->>Processor: Return cached orders
        else Not cached
            Processor->>Exchange: getOpenOrders()
            Exchange-->>Processor: openOrders
            Processor->>Exchange: getClosedOrders()
            Exchange-->>Processor: closedOrders
            Processor->>Processor: Cache combined orders
        end
        
        Processor->>Processor: findFromCache(order)
        
        alt Order not in cache
            Processor->>Exchange: getLimitOrder()
            Exchange-->>Processor: exchangeOrder
        end
        
        Processor->>Processor: Check status change
        
        alt Status changed
            Processor->>DB: Update order status
            
            alt Filled
                Processor->>Platform: Execute onFilled callback
            else Canceled
                Processor->>Platform: Execute onCanceled callback
            end
        end
    end
    
    Processor-->>Platform: Return affected bot IDs
```

Sources: [packages/processing/src/exchange-account/exchange-account.processor.ts:27-80](), [packages/processing/src/exchange-account/exchange-account.processor.ts:132-182]()

## ExchangeAccountProcessor

The `ExchangeAccountProcessor` class is the core component for account management, responsible for synchronizing orders and managing the exchange connection.

### Construction and Initialization

Each `ExchangeAccountProcessor` instance is associated with a specific exchange account and obtains the appropriate exchange interface from the exchange provider.

```mermaid
classDiagram
    class ExchangeAccountProcessor {
        -exchangeAccount: ExchangeAccountWithCredentials
        -exchange: IExchange
        -cachedOrders: Record~SymbolId, IGetLimitOrderResponse[]~
        +constructor(exchangeAccount)
        +syncOrders(params): Promise~{affectedBotsIds}~
        -fetchExchangeOrder(order): Promise~{exchangeOrder, newStatus, statusChanged}~
        -updateStatus(order, exchangeOrder, status): Promise~void~
        -fetchClosedOrder(order): Promise~IGetLimitOrderResponse~
        -findFromCache(order): Promise~IGetLimitOrderResponse~
        -getOrders(symbol): Promise~IGetLimitOrderResponse[]~
    }
```

Sources: [packages/processing/src/exchange-account/exchange-account.processor.ts:16-25]()

### Order Status Management

The processor tracks order statuses and ensures the database is updated when an order's status changes on the exchange. The table below shows the possible order statuses and their transitions:

| Database Status | Exchange Status | Description |
|----------------|-----------------|-------------|
| Idle           | N/A             | Order is created but not yet sent to exchange |
| Placed         | open            | Order is placed on the exchange and awaiting execution |
| Filled         | filled          | Order has been executed completely |
| Canceled       | canceled        | Order was canceled by user or system |
| Deleted        | N/A             | Order not found on exchange (deleted remotely) |
| Revoked        | N/A             | Order revoked by system before being placed |

Sources: [packages/processing/src/exchange-account/exchange-account.processor.ts:107-130]()

## Order Caching Mechanism

To optimize performance and reduce API calls, the `ExchangeAccountProcessor` implements a caching mechanism for orders. Orders are cached by symbol, and the cache is populated when the first order for a particular symbol is processed.

```mermaid
graph TD
    SyncOrders["syncOrders()"] -->|"for each order"| FetchExchangeOrder["fetchExchangeOrder()"]
    FetchExchangeOrder --> FetchClosedOrder["fetchClosedOrder()"]
    FetchClosedOrder --> FindFromCache["findFromCache()"]
    
    FindFromCache --> GetOrders["getOrders()"]
    
    GetOrders -->|"check cache"| CacheExists{"Cache exists?"}
    
    CacheExists -->|"Yes"| ReturnCache["Return cached orders"]
    CacheExists -->|"No"| FetchOpenOrders["Fetch open orders"]
    
    FetchOpenOrders --> FetchClosedOrders["Fetch closed orders"]
    FetchClosedOrders --> CombineOrders["Combine and cache orders"]
    CombineOrders --> ReturnOrders["Return orders"]
    
    FindFromCache -->|"order not found"| FetchDirect["Direct fetch from exchange"]
```

Sources: [packages/processing/src/exchange-account/exchange-account.processor.ts:150-182]()

## Integration with Trading Engine

Exchange accounts are a critical link between the trading engine and external cryptocurrency exchanges. Bots use exchange accounts to execute trades, and the account processor ensures that order status changes are properly reflected in the system.

```mermaid
graph TD
    subgraph "Trading Platform"
        Bot["Bot"] -->|"creates"| SmartTrade["Smart Trade"]
        SmartTrade -->|"places"| Order["Order"]
        
        Platform["Platform"] -->|"manages"| BotManager["Bot Manager"]
        BotManager -->|"controls"| Bot
    end
    
    subgraph "Account Management"
        ExchangeAccountProcessor["ExchangeAccountProcessor"] -->|"syncs"| Order
        ExchangeAccountProcessor -->|"uses"| Exchange["IExchange"]
    end
    
    subgraph "External"
        Exchange -->|"connects to"| ExternalExchange["Cryptocurrency Exchange"]
    end
    
    Order -->|"executed on"| ExchangeAccount["Exchange Account"]
    ExchangeAccount -->|"processed by"| ExchangeAccountProcessor
    
    ExchangeAccountProcessor -->|"notifies affected bots"| Platform
```

Sources: [packages/processing/src/exchange-account/exchange-account.processor.ts:27-80]()

## Callbacks for Status Changes

The `syncOrders` method accepts optional callbacks that are executed when an order's status changes to filled or canceled. This allows the trading engine to react to order status changes and update the bot's state accordingly.

```mermaid
sequenceDiagram
    participant Platform as "Platform"
    participant Processor as "ExchangeAccountProcessor"
    participant Exchange as "Exchange"
    
    Platform->>Processor: syncOrders({onFilled, onCanceled})
    Processor->>Exchange: Check order status
    Exchange-->>Processor: Order status
    
    alt Order is filled
        Processor->>Processor: updateStatusToFilled
        Processor->>Platform: onFilled(exchangeOrder, order)
    else Order is canceled
        Processor->>Processor: updateStatus("Canceled")
        Processor->>Platform: onCanceled(exchangeOrder, order)
    end
```

Sources: [packages/processing/src/exchange-account/exchange-account.processor.ts:11-14](), [packages/processing/src/exchange-account/exchange-account.processor.ts:65-69]()

## Error Handling

The account processor implements error handling for common exchange API issues, such as network errors, timeouts, and missing orders. When an order is not found on the exchange, it is marked as "Deleted" in the database.

Sources: [packages/processing/src/exchange-account/exchange-account.processor.ts:96-104]()

---

# Page: Market Data Pipeline

# Market Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/bot-store/src/index.ts](packages/bot-store/src/index.ts)
- [packages/bot-templates/src/templates/test/candle.ts](packages/bot-templates/src/templates/test/candle.ts)
- [packages/bot/src/channels/candles/candles.aggregator.test.ts](packages/bot/src/channels/candles/candles.aggregator.test.ts)
- [packages/bot/src/channels/candles/candles.aggregator.ts](packages/bot/src/channels/candles/candles.aggregator.ts)
- [packages/bot/src/channels/candles/utils.ts](packages/bot/src/channels/candles/utils.ts)
- [packages/bot/src/channels/orders/order-synchronizer-ws.watcher.ts](packages/bot/src/channels/orders/order-synchronizer-ws.watcher.ts)
- [packages/bot/src/market-data/ccxt-candles.provider.ts](packages/bot/src/market-data/ccxt-candles.provider.ts)
- [packages/bot/src/streams/candles.stream.ts](packages/bot/src/streams/candles.stream.ts)
- [packages/bot/src/streams/markets.stream.ts](packages/bot/src/streams/markets.stream.ts)
- [packages/bot/src/streams/orderbook.stream.ts](packages/bot/src/streams/orderbook.stream.ts)
- [packages/bot/src/streams/orders.stream.ts](packages/bot/src/streams/orders.stream.ts)
- [packages/bot/src/streams/ticker.stream.ts](packages/bot/src/streams/ticker.stream.ts)
- [packages/bot/src/streams/trades.stream.ts](packages/bot/src/streams/trades.stream.ts)
- [packages/processing/src/strategy/getWatchers.ts](packages/processing/src/strategy/getWatchers.ts)
- [packages/tools/src/candlesticks/aggregateCandles.ts](packages/tools/src/candlesticks/aggregateCandles.ts)
- [packages/tools/src/mocks/candlesticks.ts](packages/tools/src/mocks/candlesticks.ts)
- [packages/types/src/exchange/market-data/get-candlesticks.ts](packages/types/src/exchange/market-data/get-candlesticks.ts)
- [packages/types/src/market/events.ts](packages/types/src/market/events.ts)

</details>



This page documents the Market Data Pipeline of OpenTrader, which is responsible for acquiring, processing, and distributing market data from cryptocurrency exchanges to trading bots in the system. The pipeline handles real-time data such as candlestick charts, orderbooks, tickers, and public trades.

For information about Exchange Integration, see [Exchange Integration](#3).

## Overview

The Market Data Pipeline is a critical component of OpenTrader that ensures trading bots have access to accurate and timely market data. It follows an event-driven architecture where data flows from exchanges through various processing components before reaching the bots.

```mermaid
flowchart TB
    subgraph "External"
        Exchanges["Cryptocurrency Exchanges"]
    end

    subgraph "Market Data Pipeline"
        direction TB
        Channels["Data Channels"]
        Watchers["Data Watchers"]
        Aggregators["Data Aggregators"]
        Streams["Data Streams"]
        MarketStore["BotStore"]
    end

    subgraph "Consumers"
        TradingBots["Trading Bots"]
    end

    Exchanges --> Channels
    Channels --> Watchers
    Watchers --> Aggregators
    Aggregators --> Streams
    Watchers --> Streams
    Streams --> MarketStore
    MarketStore --> TradingBots
```

Sources: [packages/bot/src/streams/markets.stream.ts:1-107](), [packages/bot-store/src/index.ts:1-141]()

## Architecture

The Market Data Pipeline consists of several interconnected components organized in a hierarchical structure. At the highest level is the `MarketsStream`, which orchestrates the flow of different types of market data.

```mermaid
classDiagram
    class MarketsStream {
        +candlesStream: CandlesStream
        +orderbookStream: OrderbookStream
        +tradesStream: TradesStream
        +tickerStream: TickerStream
        +create()
        +add(bot)
        +clean(bots)
        +destroy()
    }

    class CandlesStream {
        +channels: CandlesChannel[]
        +create()
        +addBot(bot)
        +cleanStaleChannels(bots)
        +destroy()
    }

    class OrderbookStream {
        +channels: OrderbookChannel[]
        +create()
        +addBot(bot)
        +cleanStaleChannels(bots)
        +destroy()
    }

    class TradesStream {
        +channels: TradesChannel[]
        +create()
        +addBot(bot)
        +cleanStaleChannels(bots)
        +destroy()
    }

    class TickerStream {
        +channels: TickerChannel[]
        +create()
        +addBot(bot)
        +cleanStaleChannels(bots)
        +destroy()
    }

    class CandlesAggregator {
        +timeframe: BarSize
        +bucketSize: number
        +bucket: ICandlestick[]
        +candlesHistory: ICandlestick[]
        +init(requiredHistory)
        +enable()
        +disable()
        -aggregate()
        -aggregateAndEmit()
        -downloadLastCandle()
        -warmup(requiredHistory)
    }

    MarketsStream "1" --* "1" CandlesStream
    MarketsStream "1" --* "1" OrderbookStream
    MarketsStream "1" --* "1" TradesStream
    MarketsStream "1" --* "1" TickerStream
    CandlesStream "1" --* "n" CandlesChannel
    CandlesChannel "1" --* "n" CandlesWatcher
    CandlesChannel "1" --* "n" CandlesAggregator
```

Sources: [packages/bot/src/streams/markets.stream.ts:1-107](), [packages/bot/src/streams/candles.stream.ts:1-158](), [packages/bot/src/channels/candles/candles.aggregator.ts:1-354]()

## Data Flow

The Market Data Pipeline processes data through multiple layers, starting from the exchange APIs down to the bot trading strategies.

```mermaid
flowchart TD
    Exchange["Exchange API"] -->|"raw data"| Channel["Exchange Channels"]
    
    Channel -->|"symbol-specific data"| Watcher["Data Watchers"]
    Watcher -->|"standardized events"| Stream["Data Streams"]
    
    Watcher -->|"1m candles"| Aggregator["CandlesAggregator"]
    Aggregator -->|"aggregated timeframes"| Stream
    
    Stream -->|"market events"| MarketsStream["MarketsStream"]
    MarketsStream -->|"uniform market events"| BotStore["BotStore"]
    
    BotStore -->|"stored market data"| Bot["Bot Strategy"]
    
    Bot -->|"useMarket, useCandle, etc."| MarketData["MarketData"]
```

Sources: [packages/bot/src/streams/markets.stream.ts:1-107](), [packages/bot-store/src/index.ts:1-141](), [packages/bot-templates/src/templates/test/candle.ts:1-38]()

## Components

### Streams

Streams are the high-level components responsible for managing the flow of market data. Each stream specializes in a particular type of market data.

#### MarketsStream

The `MarketsStream` class is the central hub that aggregates data from all specialized streams and emits standardized market events.

```typescript
// Creates different stream types and manages their lifecycle
MarketsStream {
  candlesStream: CandlesStream;
  orderbookStream: OrderbookStream;
  tradesStream: TradesStream;
  tickerStream: TickerStream;
}
```

Sources: [packages/bot/src/streams/markets.stream.ts:21-38]()

#### CandlesStream

Manages candlestick data for different symbols and timeframes.

```typescript
// Handles candle data across multiple exchanges
CandlesStream {
  private channels: CandlesChannel[];
  private bots: TBotWithExchangeAccount[];
}
```

Sources: [packages/bot/src/streams/candles.stream.ts:16-23]()

#### OrderbookStream

Manages orderbook data for different symbols.

```typescript
// Handles orderbook data across multiple exchanges
OrderbookStream {
  private channels: OrderbookChannel[];
  private bots: TBotWithExchangeAccount[];
}
```

Sources: [packages/bot/src/streams/orderbook.stream.ts:16-23]()

#### TradesStream

Manages public trade data for different symbols.

```typescript
// Handles trade data across multiple exchanges
TradesStream {
  private channels: TradesChannel[];
  private bots: TBotWithExchangeAccount[];
}
```

Sources: [packages/bot/src/streams/trades.stream.ts:17-24]()

#### TickerStream

Manages ticker data for different symbols.

```typescript
// Handles ticker data across multiple exchanges
TickerStream {
  private channels: TickerChannel[];
  private bots: TBotWithExchangeAccount[];
}
```

Sources: [packages/bot/src/streams/ticker.stream.ts:16-23]()

#### OrdersStream

Handles order-related events, which is slightly different from the other streams as it deals with user orders rather than public market data.

```typescript
// Monitors order status changes
OrdersStream {
  private channels: OrdersChannel[];
  private initialExchangeAccounts: ExchangeAccountWithCredentials[];
}
```

Sources: [packages/bot/src/streams/orders.stream.ts:20-27]()

### Channels

Channels establish connections to specific exchanges and manage the data watchers for different symbols.

Each channel:
1. Connects to a specific exchange
2. Creates and manages watchers for individual symbols
3. Relays exchange-specific data to the appropriate watchers

Sources: [packages/bot/src/channels/candles/candles.aggregator.ts:32-325]()

### Watchers

Watchers are specialized components that monitor specific data types for individual symbols.

#### CandlesWatcher

Watches for candlestick data updates for a specific symbol.

#### OrderbookWatcher

Watches for orderbook changes for a specific symbol.

#### TradesWatcher

Watches for public trades for a specific symbol.

#### TickerWatcher

Watches for ticker updates for a specific symbol.

#### OrderSynchronizerWatcher

Monitors and synchronizes order status changes.

```typescript
// Uses WebSockets to watch for order updates
OrderSynchronizerWsWatcher {
  protocol = "ws";
  async disable();
  protected async watchOrders();
}
```

Sources: [packages/bot/src/channels/orders/order-synchronizer-ws.watcher.ts:24-117]()

### Aggregators

Aggregators are responsible for processing raw data into more useful forms.

#### CandlesAggregator

The `CandlesAggregator` is a key component that aggregates 1-minute candles into higher timeframes (e.g., 5 minutes, 15 minutes, 1 hour).

```typescript
/**
 * Aggregates 1m candles to higher timeframes.
 *
 * Emits:
 * - candle(lastCandle: `ICandlestick`, candlesHistory: ICandlestick[]): void
 */
CandlesAggregator {
  private exchange: IExchange;
  public timeframe: BarSize;
  private readonly bucketSize: number;
  private bucket: ICandlestick[] = [];
  private candlesHistory: ICandlestick[] = [];
}
```

The aggregator works by:
1. Collecting 1-minute candles in a "bucket"
2. When enough candles are collected (based on the desired timeframe), it aggregates them into a single candle
3. Emits the aggregated candle and adds it to the history
4. Supports features like gap filling for missing candles
5. Provides warmup capabilities to load historical data

Sources: [packages/bot/src/channels/candles/candles.aggregator.ts:32-325]()

## Data Types

The Market Data Pipeline handles several types of market data:

### Candlestick Data (OHLCV)

Candlestick data represents price movements over specific time intervals.

```typescript
interface ICandlestick {
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  timestamp: number;
}
```

Sources: [packages/types/src/exchange/market-data/get-candlesticks.ts:19-37]()

### Orderbook Data

Orderbook data represents the current buy and sell orders in the market.

### Ticker Data

Ticker data provides a snapshot of the current market state, including the latest price.

### Trade Data

Trade data represents individual trades that have occurred in the market.

## Event Types

The Market Data Pipeline uses several event types to communicate data changes:

```typescript
// Different types of market events
export type MarketEvent =
  | CandleClosedMarketEvent
  | PublicTradeMarketEvent
  | OrderbookChangeMarketEvent
  | TickerChangeMarketEvent;
```

Sources: [packages/types/src/market/events.ts:30-34]()

## BotStore

The `BotStore` class serves as a central repository for market data, making it available to bots.

```typescript
// Stores market data for bots to consume
BotStore {
  bots: TBotWithExchangeAccount[];
  state: Record<BotId, BotState>;
  processing: Record<BotId, boolean>;
  markets: Record<MarketId, MarketData>;
  
  getMarket(marketId: MarketId): MarketData | undefined;
  updateMarket(data: MarketEvent);
}
```

The BotStore:
1. Stores the latest market data for each symbol and timeframe
2. Provides methods for bots to access this data
3. Updates data when new market events are received

Sources: [packages/bot-store/src/index.ts:26-138]()

## Bot Market Data Consumption

Trading bots consume market data through specialized hooks provided by the bot processor:

```typescript
// Example of a bot consuming market data
export function* testCandle(ctx: TBotContext<any>) {
  // Get exchange instance
  const exchange: IExchange = yield useExchange();
  
  // Get market data including candles, orderbook, etc.
  const market: MarketData = yield useMarket();
  
  // Get just the latest candle
  const candle: MarketData["candle"] = yield useCandle();
}
```

Sources: [packages/bot-templates/src/templates/test/candle.ts:8-34]()

## Adding a New Data Type

To add a new type of market data to the pipeline:

1. Define the data structure in the types package
2. Create a new stream class to manage the data flow
3. Create channel and watcher classes to handle exchange-specific implementations
4. Update the `MarketsStream` to include the new stream
5. Update the `BotStore` to store the new data type
6. Add hooks in the bot processor to allow bots to access the new data

## Performance Considerations

The Market Data Pipeline is designed to be efficient and scalable:

1. Data is only fetched from exchanges when at least one bot is actively using it
2. Unused watchers and channels are automatically cleaned up
3. The aggregation process minimizes memory usage while providing access to historical data
4. WebSockets are used where possible to reduce API load and latency

Sources: [packages/bot/src/streams/candles.stream.ts:84-135](), [packages/bot/src/streams/orderbook.stream.ts:74-109](), [packages/bot/src/streams/ticker.stream.ts:73-108](), [packages/bot/src/streams/trades.stream.ts:68-102]()

## Troubleshooting

Common issues with the Market Data Pipeline include:

1. **Missing candles**: Check if the exchange provides data for the requested timeframe
2. **Delayed data**: Verify WebSocket connections are functioning properly
3. **Inconsistent data**: Some exchanges may not support all data types or may provide them in different formats

The pipeline includes extensive logging to help diagnose issues:

```typescript
// Example of logging in the CandlesAggregator
logger.debug(
  `[${this.symbol}#${this.timeframe}] Pushed ${isFirstCandle ? "first " : ""}candle ${new Date(candle.timestamp).toISOString()}. Bucket length is ${this.bucket.length}/${this.bucketSize}`
);
```

Sources: [packages/bot/src/channels/candles/candles.aggregator.ts:119-121]()

---

# Page: Candles and Price Data

# Candles and Price Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/bot-templates/src/templates/test/candle.ts](packages/bot-templates/src/templates/test/candle.ts)
- [packages/bot/src/channels/candles/candles.aggregator.test.ts](packages/bot/src/channels/candles/candles.aggregator.test.ts)
- [packages/bot/src/channels/candles/candles.aggregator.ts](packages/bot/src/channels/candles/candles.aggregator.ts)
- [packages/bot/src/channels/candles/utils.ts](packages/bot/src/channels/candles/utils.ts)
- [packages/bot/src/market-data/ccxt-candles.provider.ts](packages/bot/src/market-data/ccxt-candles.provider.ts)
- [packages/tools/src/candlesticks/aggregateCandles.ts](packages/tools/src/candlesticks/aggregateCandles.ts)
- [packages/tools/src/mocks/candlesticks.ts](packages/tools/src/mocks/candlesticks.ts)
- [packages/types/src/exchange/market-data/get-candlesticks.ts](packages/types/src/exchange/market-data/get-candlesticks.ts)

</details>



This document explains how OpenTrader processes, manages, and utilizes candlestick price data for cryptocurrency trading. It covers the data model for candlesticks, how candles are sourced from exchanges, the aggregation process for different timeframes, and how this data is made available to trading bots.

For information about other types of market data streams like order books and ticker data, see [Data Streams](#4.2).

## 1. Candlestick Data Model

In OpenTrader, candlestick data follows the standard OHLCV format (Open, High, Low, Close, Volume) with timestamps. The system uses the `ICandlestick` interface to represent this data:

```typescript
interface ICandlestick {
  open: number;         // Opening price
  high: number;         // Highest price during the period
  low: number;          // Lowest price during the period
  close: number;        // Closing price
  volume: number;       // Volume in base currency
  timestamp: number;    // Candle opening time in milliseconds (Unix timestamp)
}
```

Candlestick data is the fundamental building block for technical analysis and most trading strategies. OpenTrader handles candlesticks of various timeframes, from 1-minute to daily candles.

Sources: [packages/types/src/exchange/market-data/get-candlesticks.ts:19-37]()

## 2. Candle Data Flow Architecture

The following diagram illustrates how candle data flows through the OpenTrader system:

```mermaid
flowchart TD
    subgraph "Exchange Layer"
        Exchange["IExchange Implementation"]
        CCXT["CCXT Library"]
    end

    subgraph "Data Providers"
        CCXTCandlesProvider["CCXTCandlesProvider"]
        ExchangeAPI["Exchange API Methods"]
    end

    subgraph "Candle Processing"
        CandlesWatcher["CandlesWatcher"]
        CandlesAggregator["CandlesAggregator"]
    end

    subgraph "Consumption Layer"
        BotStrategy["Bot Strategy"]
        useCandle["useCandle() Effect"]
        useMarket["useMarket() Effect"]
    end

    Exchange -->|"getCandlesticks()"| ExchangeAPI
    CCXT -->|"fetchOHLCV()"| CCXTCandlesProvider
    ExchangeAPI -->|"emits candle events"| CandlesWatcher
    CCXTCandlesProvider -->|"emits candle events"| CandlesWatcher
    CandlesWatcher -->|"1m candles"| CandlesAggregator
    CandlesAggregator -->|"aggregated candles\n(1m, 5m, 15m, etc.)"| BotStrategy
    BotStrategy -->|"access candle data"| useCandle
    BotStrategy -->|"access market data"| useMarket
```

Sources: 
- [packages/bot/src/channels/candles/candles.aggregator.ts:32-35]()
- [packages/bot/src/market-data/ccxt-candles.provider.ts:8-11]()
- [packages/bot-templates/src/templates/test/candle.ts:8-34]()

## 3. Candle Data Components

### 3.1 CandlesWatcher

The `CandlesWatcher` is responsible for monitoring and emitting candlestick data from exchanges. It acts as the initial entry point for candle data in the system. While not fully detailed in the provided files, we can see it:

- Watches for candle updates for a specific symbol
- Emits candle events when new data arrives
- Is initialized with an exchange instance and symbol

### 3.2 CandlesAggregator

The `CandlesAggregator` is a key component that transforms 1-minute candles into higher timeframes. It:

- Aggregates 1-minute candles to create candles of higher timeframes (5m, 15m, 1h, etc.)
- Maintains buckets of 1-minute candles for aggregation
- Handles gaps in candle data by filling missing candles
- Provides historical candle data

```mermaid
classDiagram
    class CandlesAggregator {
        -IExchange exchange
        -BarSize timeframe
        -number bucketSize
        -ICandlestick[] bucket
        -ICandlestick[] candlesHistory
        -CandlesWatcher candlesWatcher
        -boolean enabled
        +constructor(timeframe, candlesWatcher, exchange)
        +init(requiredHistory?)
        +enable()
        +disable()
        -handleCandle(candle)
        -aggregateAndEmit()
        -aggregate()
        -fillGaps(lastCandle, recentCandle)
        -downloadLastCandle()
        -warmup(requiredHistory)
    }
```

The aggregation process works by:
1. Collecting 1-minute candles in a bucket
2. When enough candles are collected (based on the target timeframe), they are aggregated
3. The aggregated candle is emitted and stored in history
4. The process continues for new incoming candles

Sources: 
- [packages/bot/src/channels/candles/candles.aggregator.ts:33-325]()
- [packages/bot/src/channels/candles/candles.aggregator.test.ts:61-237]()

### 3.3 CCXTCandlesProvider

The `CCXTCandlesProvider` fetches historical candlestick data from exchanges using the CCXT library. It:

- Retrieves candles for a specific symbol and timeframe
- Normalizes candle data from CCXT format to `ICandlestick` format
- Emits candle events for each fetched candle
- Provides mechanisms for pagination and date range filtering

Sources: [packages/bot/src/market-data/ccxt-candles.provider.ts:8-143]()

## 4. Candle Aggregation Process

The candle aggregation process is central to OpenTrader's handling of price data. This diagram illustrates how 1-minute candles are aggregated into higher timeframes:

```mermaid
sequenceDiagram
    participant Exchange as "Exchange"
    participant CandlesWatcher as "CandlesWatcher"
    participant CandlesAggregator as "CandlesAggregator"
    participant BotStrategy as "Bot Strategy"

    Exchange->>CandlesWatcher: New 1m candle
    CandlesWatcher->>CandlesAggregator: emit "candle" event
    Note over CandlesAggregator: Add to bucket
    
    alt Bucket full (e.g., 5 candles for 5m timeframe)
        CandlesAggregator->>CandlesAggregator: Aggregate candles
        CandlesAggregator->>CandlesAggregator: Add to candlesHistory
        CandlesAggregator->>BotStrategy: emit "candle" event with aggregated candle
    else Bucket not full
        CandlesAggregator->>CandlesAggregator: Continue collecting
    end
    
    Note over CandlesAggregator: Handle edge cases:<br>- Gap filling<br>- Duplicate timestamps<br>- Out-of-order candles
```

The actual aggregation logic creates a higher timeframe candle with:
- Open price from the first candle in the bucket
- Highest high from all candles
- Lowest low from all candles
- Close price from the last candle
- Sum of all volumes

```typescript
function aggregateCandles(candles: ICandlestick[]) {
  return {
    open: candles[0].open,
    high: candles.reduce((acc, candle) => Math.max(acc, candle.high), 0),
    low: candles.reduce((acc, candle) => Math.min(acc, candle.low), Infinity),
    close: candles[candles.length - 1].close,
    timestamp: candles[0].timestamp,
    volume: candles.reduce((acc, candle) => acc + candle.volume, 0),
  };
}
```

Sources: 
- [packages/bot/src/channels/candles/candles.aggregator.ts:148-152](), [packages/bot/src/channels/candles/candles.aggregator.ts:327-336]()
- [packages/tools/src/candlesticks/aggregateCandles.ts:9-34]()

## 5. Handling Edge Cases in Candle Data

The `CandlesAggregator` includes sophisticated handling for various edge cases that can occur with real-time market data:

### 5.1 Missing Candles and Gap Filling

When candles are missed (e.g., due to connection issues), the aggregator fills the gaps by creating synthetic candles using the last known price:

```mermaid
graph LR
    subgraph "Gap Filling Process"
        A["Last Known Candle\nt=1000"] --> B["Missing Candle\nt=1060\n(synthesized)"]
        B --> C["Missing Candle\nt=1120\n(synthesized)"]
        C --> D["New Received Candle\nt=1180"]
    end
```

The gap filling uses the close price of the last candle to create synthetic candles for all missing periods.

Sources: [packages/bot/src/channels/candles/candles.aggregator.ts:180-193]()

### 5.2 Out-of-Order and Duplicate Candles

The system handles candles that arrive:
- Out of order (older than the last processed candle) - these are ignored
- With the same timestamp (updates to an existing candle) - these update the OHLC values

Sources: [packages/bot/src/channels/candles/candles.aggregator.ts:71-90]()

## 6. Using Candle Data in Bot Strategies

Bot strategies can access candle data through specialized effect functions:

### 6.1 Accessing Candle Data with `useCandle()`

The `useCandle()` effect provides access to the latest candle for the strategy's trading pair:

```typescript
function* botStrategy(ctx: TBotContext<any>) {
  // ...
  const candle: MarketData["candle"] = yield useCandle();
  
  // Now you can access candle data
  const { open, high, low, close, timestamp } = candle;
  // ... implement strategy logic
}
```

### 6.2 Accessing Market Data with `useMarket()`

The `useMarket()` effect provides access to broader market data including candles:

```typescript
function* botStrategy(ctx: TBotContext<any>) {
  // ...
  const market: MarketData = yield useMarket();
  
  // Access to candle and other market data
  const { candle, ticker, orderbook } = market;
  // ... implement strategy logic
}
```

Sources: [packages/bot-templates/src/templates/test/candle.ts:8-34]()

## 7. Historical Data and Backtesting

OpenTrader provides functionality for downloading historical candle data, which is essential for:

1. Initializing strategies with enough historical context
2. Warming up indicators that require historical data
3. Backtesting strategies against historical price movements

The `CandlesAggregator` includes methods for:
- Downloading the last closed candle (`downloadLastCandle()`)
- Warming up with a required number of historical candles (`warmup()`)

These methods fetch 1-minute candles from the exchange and aggregate them to the required timeframe.

Sources: 
- [packages/bot/src/channels/candles/candles.aggregator.ts:194-254]()
- [packages/bot/src/channels/candles/candles.aggregator.ts:256-320]()

## Summary

The Candles and Price Data subsystem in OpenTrader provides a robust foundation for accessing, processing, and utilizing candlestick price data. It handles the complexities of real-time market data, including aggregation, gap-filling, and historical data retrieval. This data is made accessible to trading strategies through standardized interfaces, enabling developers to implement sophisticated technical analysis and trading algorithms.

---

# Page: Data Streams

# Data Streams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/bot-store/src/index.ts](packages/bot-store/src/index.ts)
- [packages/bot/src/channels/orders/order-synchronizer-ws.watcher.ts](packages/bot/src/channels/orders/order-synchronizer-ws.watcher.ts)
- [packages/bot/src/streams/candles.stream.ts](packages/bot/src/streams/candles.stream.ts)
- [packages/bot/src/streams/markets.stream.ts](packages/bot/src/streams/markets.stream.ts)
- [packages/bot/src/streams/orderbook.stream.ts](packages/bot/src/streams/orderbook.stream.ts)
- [packages/bot/src/streams/orders.stream.ts](packages/bot/src/streams/orders.stream.ts)
- [packages/bot/src/streams/ticker.stream.ts](packages/bot/src/streams/ticker.stream.ts)
- [packages/bot/src/streams/trades.stream.ts](packages/bot/src/streams/trades.stream.ts)
- [packages/processing/src/strategy/getWatchers.ts](packages/processing/src/strategy/getWatchers.ts)
- [packages/types/src/market/events.ts](packages/types/src/market/events.ts)

</details>



The Data Streams module forms a critical part of OpenTrader's market data pipeline, responsible for acquiring, processing, and distributing various types of real-time exchange data to trading bots. This document explains the stream architecture, available stream types, and how data flows through the system.

For information about higher-level market data processing, see [Candles and Price Data](#4.1).

## Overview

OpenTrader utilizes an event-driven architecture for market data, with specialized streams handling different types of data from cryptocurrency exchanges. Each stream manages connections to exchanges, processes incoming data, and emits standardized events that bots can consume.

```mermaid
flowchart TD
    subgraph "External Exchanges"
        CCXT["Exchange APIs via CCXT"]
    end

    subgraph "Data Streams Layer"
        MS["MarketsStream"]
        CS["CandlesStream"]
        OS["OrderbookStream"] 
        TS["TradesStream"]
        TKS["TickerStream"]
        ORS["OrdersStream"]
    end

    subgraph "Data Consumers"
        BS["BotStore"]
        BOTS["Trading Bots"]
    end

    CCXT --> CS
    CCXT --> OS
    CCXT --> TS
    CCXT --> TKS
    CCXT --> ORS

    CS --> MS
    OS --> MS
    TS --> MS
    TKS --> MS
    
    MS --> BS
    ORS --> BOTS
    BS --> BOTS
```

Sources: [packages/bot/src/streams/markets.stream.ts:1-107](), [packages/bot-store/src/index.ts:1-141]()

## Stream Architecture

Each data stream follows a consistent architecture pattern built on Node.js EventEmitters with a manager-worker relationship between streams and channels.

```mermaid
classDiagram
    class EventEmitter {
        +on(event, listener)
        +emit(event, data)
        +off(event, listener)
    }
    
    class BaseStream {
        -channels[]
        +create()
        +destroy()
        +addBot(bot)
        +cleanStaleChannels(bots)
    }
    
    class Channel {
        -watchers[]
        +add(symbol)
        +removeWatcher(watcher)
        +getWatchers()
        +destroy()
    }
    
    EventEmitter <|-- BaseStream
    BaseStream <|-- CandlesStream
    BaseStream <|-- OrderbookStream
    BaseStream <|-- TradesStream
    BaseStream <|-- TickerStream
    BaseStream <|-- OrdersStream
    
    BaseStream *-- Channel
```

Sources: [packages/bot/src/streams/candles.stream.ts:1-158](), [packages/bot/src/streams/orderbook.stream.ts:1-133](), [packages/bot/src/streams/trades.stream.ts:1-124](), [packages/bot/src/streams/ticker.stream.ts:1-130](), [packages/bot/src/streams/orders.stream.ts:1-155]()

## Available Data Streams

OpenTrader provides several specialized data streams, each focused on a specific type of market data:

| Stream Type | Description | Key Data Elements | Primary Use Cases |
|-------------|-------------|-------------------|-------------------|
| CandlesStream | Price chart data in various timeframes | Open, High, Low, Close, Volume | Technical analysis, trend identification |
| OrderbookStream | Market depth information | Bids, Asks at different price levels | Order placement optimization, market liquidity analysis |
| TradesStream | Individual public trades | Price, Amount, Side | Real-time trade analysis, volume profiling |
| TickerStream | Summary price information | Last price, 24h high/low, volume | Quick price references, UI displays |
| OrdersStream | Status updates for bot orders | Order status (open, filled, canceled) | Trade execution tracking |
| MarketsStream | Unified market events | Aggregated data from all streams | Central access point for bot strategies |

Sources: [packages/bot/src/streams/markets.stream.ts:1-107]()

## Data Stream Implementation

### MarketsStream

The `MarketsStream` serves as the central coordinator for all market data streams. It:
1. Initializes and manages individual data streams
2. Standardizes events from all streams into a unified market event format
3. Provides a single subscription point for trading bots

```mermaid
sequenceDiagram
    participant Bot as "Trading Bot"
    participant MS as "MarketsStream"
    participant CS as "CandlesStream"
    participant OS as "OrderbookStream"
    participant TS as "TradesStream"
    participant TKS as "TickerStream"
    
    Bot->>MS: add(bot)
    
    MS->>CS: addBot(bot) [if watchCandles]
    MS->>OS: addBot(bot) [if watchOrderbook]
    MS->>TS: addBot(bot) [if watchTrades]
    MS->>TKS: addBot(bot) [if watchTicker]
    
    CS-->>MS: emit("candle", data)
    MS-->>Bot: emit("market", standardizedData)
    
    OS-->>MS: emit("orderbook", data)
    MS-->>Bot: emit("market", standardizedData)
```

The `MarketsStream` class:
- Creates instances of all specialized streams
- Maps their individual events to standardized market events
- Ensures streams are created and destroyed appropriately based on bot requirements

Sources: [packages/bot/src/streams/markets.stream.ts:21-106]()

### Individual Stream Implementation

Each specialized stream follows a similar implementation pattern:

1. **Initialization**: Stream is created with a list of bots
2. **Channel Management**: Creates appropriate channels for each exchange needed
3. **Bot Subscription**: Analyzes bot requirements and subscribes to necessary data
4. **Event Handling**: Processes raw exchange data and emits standardized events
5. **Cleanup**: Removes unused channels when bots are stopped

Example from `CandlesStream`:

```mermaid
flowchart TD
    CS["CandlesStream"]
    CC1["CandlesChannel (Exchange1)"]
    CC2["CandlesChannel (Exchange2)"]
    W1["Watcher (Symbol1)"]
    W2["Watcher (Symbol2)"]
    W3["Watcher (Symbol3)"]
    A1["Aggregator (Symbol1, 1h)"]
    A2["Aggregator (Symbol1, 4h)"]
    
    CS --> CC1
    CS --> CC2
    CC1 --> W1
    CC1 --> W2
    CC2 --> W3
    W1 --> A1
    W1 --> A2
```

Sources: [packages/bot/src/streams/candles.stream.ts:16-157]()

## Data Flow

### Watcher Configuration

Bot strategy templates define what market data they need using watcher configurations:

```mermaid
flowchart LR
    subgraph "Bot Template"
        W["watchers: {
            watchCandles: [symbols],
            watchOrderbook: [symbols],
            watchTrades: [symbols],
            watchTicker: [symbols]
        }"]
    end
    
    subgraph "Processing"
        GW["getWatchers()"]
    end
    
    subgraph "Stream System"
        MS["MarketsStream"]
        CS["CandlesStream"]
        OS["OrderbookStream"]
        TS["TradesStream"]
        TKS["TickerStream"]
    end
    
    W --> GW
    GW --> MS
    MS --> CS
    MS --> OS
    MS --> TS
    MS --> TKS
```

Sources: [packages/processing/src/strategy/getWatchers.ts:1-80]()

### Market Events

All streams emit standardized market events that are consumed by the `BotStore`:

```mermaid
flowchart TD
    subgraph "MarketsStream Events"
        CE["CandleClosedMarketEvent"]
        OE["OrderbookChangeMarketEvent"]
        TE["PublicTradeMarketEvent"]
        TKE["TickerChangeMarketEvent"]
    end
    
    subgraph "BotStore"
        UM["updateMarket(event)"]
        MD["markets: Record<MarketId, MarketData>"]
    end
    
    CE --> UM
    OE --> UM
    TE --> UM
    TKE --> UM
    
    UM --> MD
```

Sources: [packages/bot-store/src/index.ts:108-137](), [packages/types/src/market/events.ts:1-35]()

## OrdersStream Special Case

The `OrdersStream` differs from other streams as it tracks a bot's own orders rather than public market data:

```mermaid
flowchart TD
    subgraph "Exchange"
        EO["Exchange Orders"]
    end
    
    subgraph "OrdersStream"
        OC["OrdersChannel"]
        OSW["OrderSynchronizerWatcher"]
        OS["OrdersStream"]
    end
    
    subgraph "Events"
        OF["onOrderFilled"]
        OC2["onOrderCanceled"]
        OP["onOrderPlaced"]
    end
    
    subgraph "Database"
        XP["xprisma.order"]
    end
    
    EO --> OSW
    OSW --> OC
    OC --> OS
    
    OS --> OF
    OS --> OC2
    OS --> OP
    
    OF --> XP
    OC2 --> XP
```

The `OrdersStream`:
- Monitors user's own orders on exchanges
- Detects status changes (filled, canceled, placed)
- Updates the database with current order status
- Emits events for order lifecycle management

Sources: [packages/bot/src/streams/orders.stream.ts:20-154](), [packages/bot/src/channels/orders/order-synchronizer-ws.watcher.ts:24-117]()

## Stream Lifecycle Management

All streams implement proper cleanup mechanisms to avoid resource leaks:

1. **Channel Creation**: Channels are created on-demand when bots need specific market data
2. **Stale Channel Removal**: Channels are removed when no bots need them
3. **Bot-specific Watchers**: Each bot subscribes only to the data it needs
4. **Resource Disposal**: All connections are properly closed on system shutdown

Sources: [packages/bot/src/streams/markets.stream.ts:91-105](), [packages/bot/src/streams/candles.stream.ts:85-150](), [packages/bot/src/streams/orderbook.stream.ts:76-126](), [packages/bot/src/streams/ticker.stream.ts:74-124](), [packages/bot/src/streams/trades.stream.ts:68-118](), [packages/bot/src/streams/orders.stream.ts:56-82]()

## Integration with Trading Engine

The Data Streams system integrates with the trading engine by:

1. Trading bots specify required market data through watcher configurations
2. The `MarketsStream` subscribes to appropriate data sources
3. Market data is stored in the `BotStore`
4. Bot strategies access market data through the store during execution
5. Order execution is tracked through the `OrdersStream`

This architecture ensures efficient data distribution, with each bot receiving only the market data it needs for its specific strategy.

Sources: [packages/bot-store/src/index.ts:92-107](), [packages/bot/src/streams/markets.stream.ts:40-48]()

---

# Page: API and Server

# API and Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/bot-templates/src/server/custom-strategies.ts](packages/bot-templates/src/server/custom-strategies.ts)
- [packages/daemon/src/index.ts](packages/daemon/src/index.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/trpc.ts](packages/daemon/src/trpc.ts)
- [packages/trpc/src/index.ts](packages/trpc/src/index.ts)
- [packages/trpc/src/routers/private/bot/create-bot/handler.ts](packages/trpc/src/routers/private/bot/create-bot/handler.ts)
- [packages/trpc/src/routers/private/bot/start-bot/handler.ts](packages/trpc/src/routers/private/bot/start-bot/handler.ts)
- [packages/trpc/src/routers/private/bot/stop-bot/handler.ts](packages/trpc/src/routers/private/bot/stop-bot/handler.ts)
- [packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts](packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts)
- [packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts](packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts)
- [packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts](packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts)

</details>



This document outlines the API server architecture and components in the OpenTrader platform. It covers the server implementation, API endpoints, authentication mechanism, and how the API integrates with other components of the system. For information about the Trading Engine that the API interacts with, see [Trading Engine](#2).

## 1. Server Architecture Overview

The API and server components form the interface layer between users and the OpenTrader trading platform. The server architecture is based on Fastify with tRPC integration for type-safe API endpoints.

```mermaid
graph TD
    Client["Client Applications"] -->|"HTTP/WebSocket"| FastifyServer["Fastify Server"]
    CLI["Command Line Interface"] -->|"Commands"| Daemon["Daemon"]
    
    Daemon -->|"Manages"| FastifyServer
    Daemon -->|"Bootstraps"| Platform["Trading Platform"]
    
    FastifyServer -->|"Hosts"| TRPC["tRPC Router"]
    FastifyServer -->|"Serves"| Frontend["Frontend Static Files"]
    
    TRPC -->|"Routes Requests"| APIEndpoints["API Endpoints"]
    
    APIEndpoints -->|"Interacts with"| Platform
    APIEndpoints -->|"Emits Events via"| EventBus["Event Bus"]
    
    Platform -->|"Listens to Events via"| EventBus
    
    subgraph "Authentication"
        Context["Request Context"]
        AdminPassword["Admin Password"]
        Context -->|"Validates against"| AdminPassword
    end
    
    TRPC -->|"Verifies"| Context
```

The server architecture consists of two primary components:

1. **Daemon** - Orchestrates the server lifecycle and bootstraps the trading platform
2. **Fastify Server** - Handles HTTP/WebSocket requests and hosts the tRPC API

Sources: 
- [packages/daemon/src/index.ts:27-78]()
- [packages/daemon/src/server.ts:14-59]()

## 2. Daemon Implementation

The Daemon class is responsible for creating and managing the server instance and the trading platform.

```typescript
class Daemon {
  constructor(private platform: Platform, private server: ReturnType<typeof createServer>)
  
  static async create(params: DaemonParams): Promise<Daemon>
  async restart()
  async shutdown()
}
```

The Daemon provides methods for:
- **Creating** a new daemon instance with a bootstrapped platform and server
- **Restarting** the trading platform
- **Shutting down** both the server and platform gracefully

Sources:
- [packages/daemon/src/index.ts:27-78]()

## 3. Fastify Server Configuration

The server is implemented using Fastify with the following key features:

1. **tRPC integration** for type-safe API endpoints
2. **Static file serving** for the frontend UI
3. **CORS support** for cross-origin requests

```mermaid
classDiagram
    class CreateServerOptions {
        +string frontendDistPath
        +number port
        +string host
    }
    
    class ServerInstance {
        +Fastify app
        +Server server
        +Function listen()
        +Function close()
    }
    
    CreateServerOptions --> ServerInstance : creates
```

The `createServer` function configures the Fastify server with all necessary plugins:

```typescript
export const createServer = (params: CreateServerOptions) => {
  const fastify = Fastify({ ... });
  
  // Register CORS middleware
  fastify.register(fastifyCors, { origin: true });
  
  // Serve static frontend files
  fastify.register(fastifyStatic, { ... });
  
  // Register tRPC plugin
  fastify.register(fastifyTRPCPlugin, { ... });
  
  return { app, server, listen, close };
}
```

Sources:
- [packages/daemon/src/server.ts:14-59]()

## 4. Authentication Mechanism

The server uses a simple authentication mechanism based on an admin password provided in the request headers:

```typescript
export const createContext = ({ req }: CreateFastifyContextOptions): Context => {
  const password = req.headers.authorization;

  if (password === process.env.ADMIN_PASSWORD) {
    return ctx; // authenticated context with admin user
  }

  return { user: null }; // unauthenticated context
};
```

Every API request is authenticated using this mechanism, providing a context that contains user information when authenticated.

Sources:
- [packages/daemon/src/trpc.ts:1-29]()

## 5. API Structure with tRPC

The API is built using tRPC, which provides end-to-end type safety between the server and client.

```mermaid
graph TD
    AppRouter["appRouter (Root Router)"] -->|"Includes"| PrivateRouter["Private Router"]
    AppRouter -->|"Includes"| PublicRouter["Public Router"]
    
    PrivateRouter -->|"Contains"| BotRouter["Bot Router"]
    PrivateRouter -->|"Contains"| ExchangeRouter["Exchange Router"]
    PrivateRouter -->|"Contains"| GridBotRouter["Grid Bot Router"]
    
    BotRouter -->|"Implements"| BotEndpoints["Bot Endpoints"]
    ExchangeRouter -->|"Implements"| ExchangeEndpoints["Exchange Endpoints"]
    GridBotRouter -->|"Implements"| GridBotEndpoints["Grid Bot Endpoints"]
    
    subgraph "Bot Endpoints"
        CreateBot["createBot"]
        StartBot["startBot"]
        StopBot["stopBot"]
    end
    
    subgraph "Exchange Endpoints"
        CreateAccount["createAccount"]
        UpdateAccount["updateAccount"]
        DeleteAccount["deleteAccount"]
    end
```

The API structure follows a modular organization:
- **Private routers** - Require authentication
- **Public routers** - Available without authentication

Sources:
- [packages/trpc/src/index.ts:1-21]()
- [packages/trpc/src/routers/private/bot/create-bot/handler.ts:1-74]()
- [packages/trpc/src/routers/private/bot/start-bot/handler.ts:1-26]()
- [packages/trpc/src/routers/private/bot/stop-bot/handler.ts:1-26]()
- [packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts:1-40]()
- [packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts:1-39]()
- [packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts:1-24]()

## 6. Core API Endpoints

The API provides several key endpoints for interacting with the trading platform:

### 6.1 Bot Management Endpoints

| Endpoint | Description | Key Operations |
|----------|-------------|----------------|
| `createBot` | Creates a new trading bot | - Validate exchange account<br>- Find and validate strategy<br>- Save bot configuration<br>- Emit `onBotCreated` event |
| `startBot` | Starts a trading bot | - Check bot is not already running<br>- Check bot is not processing<br>- Emit `startBot` event |
| `stopBot` | Stops a trading bot | - Check bot is not already stopped<br>- Check bot is not processing<br>- Emit `stopBot` event |

Sources:
- [packages/trpc/src/routers/private/bot/create-bot/handler.ts:1-74]()
- [packages/trpc/src/routers/private/bot/start-bot/handler.ts:1-26]()
- [packages/trpc/src/routers/private/bot/stop-bot/handler.ts:1-26]()

### 6.2 Exchange Account Endpoints

| Endpoint | Description | Key Operations |
|----------|-------------|----------------|
| `createExchangeAccount` | Creates a new exchange account | - Save account credentials<br>- Validate credentials<br>- Emit `onExchangeAccountCreated` event |
| `updateExchangeAccount` | Updates an existing exchange account | - Update account details<br>- Emit `onExchangeAccountUpdated` event<br>- Validate credentials<br>- Update expiration status |
| `deleteExchangeAccount` | Deletes an exchange account | - Delete account<br>- Emit `onExchangeAccountDeleted` event |

Sources:
- [packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts:1-40]()
- [packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts:1-39]()
- [packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts:1-24]()

## 7. Event-Driven Architecture

The API layer integrates with the event bus to maintain loose coupling with the trading platform:

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Server as "API Server"
    participant Handler as "Endpoint Handler"
    participant EventBus as "Event Bus"
    participant Platform as "Trading Platform"
    
    Client->>Server: HTTP Request
    Server->>Handler: Process Request
    Handler->>EventBus: Emit Domain Event
    EventBus->>Platform: Notify of Event
    Platform->>EventBus: Emit Status Update
    Handler->>Server: Return Response
    Server->>Client: HTTP Response
```

Instead of direct method calls, the API emits events that the trading platform listens to:
- `onBotCreated` - When a new bot is created
- `startBot` - When a bot should be started
- `stopBot` - When a bot should be stopped
- `onExchangeAccountCreated` - When an exchange account is created
- `onExchangeAccountUpdated` - When an exchange account is updated
- `onExchangeAccountDeleted` - When an exchange account is deleted

This event-driven approach allows for better separation of concerns and loose coupling between the API layer and the trading engine.

Sources:
- [packages/trpc/src/routers/private/bot/create-bot/handler.ts:71]()
- [packages/trpc/src/routers/private/bot/start-bot/handler.ts:20]()
- [packages/trpc/src/routers/private/bot/stop-bot/handler.ts:20]()
- [packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts:36]()
- [packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts:25]()
- [packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts:20]()

## 8. Custom Strategy Loading

The API server supports loading custom trading strategies from the filesystem, allowing users to extend the platform with their own strategies:

```typescript
export async function loadCustomStrategies(path: string) {
  // Read all strategy files from the specified directory
  // Load each strategy and register it in the customStrategies object
}
```

Custom strategies must:
- Be ES modules with `.mjs` extension
- Export a `BotTemplate` instance as the default export
- Include proper validation schema

Sources:
- [packages/bot-templates/src/server/custom-strategies.ts:18-56]()

## 9. Integration with Front-end

The server not only provides API endpoints but also serves the static files for the front-end application:

```typescript
fastify.register(fastifyStatic, {
  root: staticDir,
  prefix: "/",
});
```

This allows the entire application (both API and UI) to be served from a single server instance.

Sources:
- [packages/daemon/src/server.ts:36-39]()

---

# Page: Daemon and Server

# Daemon and Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/bot-templates/src/server/custom-strategies.ts](packages/bot-templates/src/server/custom-strategies.ts)
- [packages/daemon/src/index.ts](packages/daemon/src/index.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/trpc.ts](packages/daemon/src/trpc.ts)

</details>



This document describes the server infrastructure of OpenTrader, focusing on the Daemon component and the API server that it manages. The Daemon serves as the main entry point for running OpenTrader, responsible for bootstrapping the trading platform and starting the HTTP/WebSocket server that exposes the API and serves the frontend interface.

For information about specific API endpoints available in the server, see [API Endpoints](#5.2).

## Overview

The Daemon component orchestrates the lifecycle of both the trading platform and the API server. It is designed to:

1. Bootstrap the trading platform with all necessary components
2. Create and manage the API server
3. Provide methods for controlled restart and shutdown

```mermaid
graph TD
    subgraph "Daemon"
        D["Daemon Class"]
        P["Platform Instance"]
        S["Server Instance"]
    end

    C["CLI/External Application"] -->|"create(params)"| D
    D -->|"manages"| P
    D -->|"manages"| S
    
    S -->|"serves"| API["API Endpoints /api/trpc"]
    S -->|"serves"| UI["Frontend UI"]
    
    P -->|"runs"| TP["Trading Platform"]
    
    API -->|"interacts with"| TP
    UI -->|"user interface for"| TP
```

Sources: [packages/daemon/src/index.ts:27-78](), [packages/daemon/src/server.ts:25-59]()

## Daemon Component

The `Daemon` class is the central component that manages both the trading platform and the server. It's designed as a singleton that should be created using its static `create` method.

### Initialization

The `Daemon` is initialized with the following process:

1. The platform is bootstrapped via the `bootstrapPlatform` function
2. A server instance is created using `createServer` function
3. The server starts listening on the specified port
4. A new `Daemon` instance is returned with references to both the platform and server

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Daemon as "Daemon.create()"
    participant Platform as "bootstrapPlatform()"
    participant Server as "createServer()"
    
    Client->>Daemon: create({server: options})
    Daemon->>Platform: bootstrapPlatform()
    Platform-->>Daemon: platform instance
    Daemon->>Server: createServer(options)
    Server-->>Daemon: server instance
    Daemon->>Server: server.listen()
    Server-->>Daemon: listening confirmation
    Daemon-->>Client: new Daemon(platform, server)
```

Sources: [packages/daemon/src/index.ts:44-55]()

### Daemon Methods

The `Daemon` class provides the following key methods:

1. `static create(params)`: Creates a new `Daemon` instance with bootstrapped platform and server
2. `restart()`: Shuts down the platform and bootstraps it again
3. `shutdown()`: Gracefully shuts down both the server and platform

Sources: [packages/daemon/src/index.ts:59-77]()

## Server Component

The server component is created using the `createServer` function, which configures and returns a Fastify server instance with specific plugins and routes.

### Server Configuration

The `createServer` function takes the following parameters:

```typescript
type CreateServerOptions = {
  frontendDistPath: string;  // Path to the frontend static files
  port: number;              // Port to listen on
  host: string;              // Host address to bind to
};
```

Sources: [packages/daemon/src/server.ts:14-18]()

### Server Initialization

The server is configured with the following features:

1. CORS support enabled for all origins
2. Static file serving for the frontend UI
3. tRPC plugin for API endpoints under `/api/trpc`

```mermaid
graph TD
    subgraph "Server Configuration"
        CS["createServer()"]
        F["Fastify Instance"]
        FC["fastifyCors"]
        FS["fastifyStatic"]
        FT["fastifyTRPC"]
    end
    
    CS -->|"creates"| F
    F -->|"registers"| FC
    F -->|"registers"| FS
    F -->|"registers"| FT
    
    FS -->|"serves from"| SP["Static Path (Frontend)"]
    FT -->|"exposes"| AR["appRouter"]
    FT -->|"uses"| CC["createContext"]
    
    F -->|"returns"| SI["Server Interface"]
    
    subgraph "Server Interface"
        APP["app: fastify"]
        SVR["server: fastify.server"]
        LSN["listen(): Promise<void>"]
        CLS["close(): Promise<void>"]
    end
```

Sources: [packages/daemon/src/server.ts:25-59]()

## Authentication

Authentication for API endpoints is handled by the `createContext` function in the tRPC configuration. It uses a simple authentication mechanism based on an admin password.

The authentication flow works as follows:

1. Each request has its authorization header checked
2. If it matches the `ADMIN_PASSWORD` environment variable, the user is authenticated as admin
3. If not, a context with `user: null` is returned, limiting access to API endpoints

```mermaid
graph TD
    subgraph "Authentication Flow"
        R["API Request"]
        CC["createContext()"]
        AH["Authorization Header Check"]
        AD["ADMIN_PASSWORD"]
    end
    
    R -->|"processed by"| CC
    CC -->|"extracts"| AH
    AH -->|"compares with"| AD
    
    AH -->|"if matches"| AC["Admin Context"]
    AH -->|"if no match"| NC["Null Context"]
    
    AC -->|"allows"| FA["Full API Access"]
    NC -->|"restricts"| RA["API Access"]
```

Sources: [packages/daemon/src/trpc.ts:15-25]()

## Integration with Platform

The Daemon works closely with the trading platform by:

1. Bootstrapping the platform during initialization
2. Managing platform lifecycle (restart/shutdown)
3. Providing API endpoints that interact with the platform via tRPC

The API server exposes the platform functionality to external interfaces while the Daemon ensures proper lifecycle management of both components.

```mermaid
graph TD
    subgraph "System Components"
        D["Daemon"]
        S["Server"]
        P["Platform"]
        TR["tRPC Router"]
        UI["Frontend UI"]
    end
    
    D -->|"creates/manages"| S
    D -->|"bootstraps/manages"| P
    
    S -->|"serves"| UI
    S -->|"exposes"| TR
    
    UI -->|"interacts with"| TR
    TR -->|"interacts with"| P
    
    subgraph "External Clients"
        WB["Web Browser"]
        CLI["Command Line Tools"]
        EA["External Applications"]
    end
    
    WB -->|"accesses"| UI
    CLI -->|"calls"| TR
    EA -->|"calls"| TR
```

Sources: [packages/daemon/src/index.ts:27-78](), [packages/daemon/src/server.ts:41-47]()

## Usage Example

The Daemon is typically started from a command-line interface or a bootstrapping script. Here's an example of how it would be initialized:

```typescript
import { Daemon } from "@opentrader/daemon";

async function startApplication() {
  const daemon = await Daemon.create({
    server: {
      frontendDistPath: "../frontend/dist",
      port: 3000,
      host: "0.0.0.0"
    }
  });
  
  // The application is now running
  
  // To handle shutdown (e.g., on SIGINT)
  process.on('SIGINT', async () => {
    await daemon.shutdown();
    process.exit(0);
  });
}

startApplication().catch(console.error);
```

Sources: [packages/daemon/src/index.ts:44-55]()

## Custom Strategy Loading

The server can also load custom trading strategies from a specified directory. This is typically done during the platform bootstrapping process:

```mermaid
graph TD
    subgraph "Custom Strategy Loading"
        BS["bootstrapPlatform()"]
        LC["loadCustomStrategies()"]
        RD["readdir()"]
        IM["import()"]
        CS["customStrategies object"]
    end
    
    BS -->|"calls"| LC
    LC -->|"reads directory with"| RD
    LC -->|"for each .mjs file"| IM
    IM -->|"stores in"| CS
    
    CS -->|"available to"| P["Platform"]
```

Sources: [packages/bot-templates/src/server/custom-strategies.ts:31-56]()

The custom strategies are loaded from `.mjs` files in a specified directory. Each file should export a default `BotTemplate` function that defines the trading strategy. These strategies are then made available to the platform for bot creation.

## Summary

The Daemon and Server components provide the infrastructure for running OpenTrader:

1. The Daemon manages the lifecycle of both the platform and server
2. The Server provides HTTP/WebSocket interfaces for API access and serves the frontend UI
3. Authentication is handled via a simple admin password mechanism
4. The tRPC router exposes platform functionality to external interfaces
5. Custom trading strategies can be loaded and made available to the platform

Together, these components enable OpenTrader to function as both a backend trading system and a user-accessible application with a web interface.

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trpc/src/index.ts](packages/trpc/src/index.ts)
- [packages/trpc/src/routers/private/bot/create-bot/handler.ts](packages/trpc/src/routers/private/bot/create-bot/handler.ts)
- [packages/trpc/src/routers/private/bot/start-bot/handler.ts](packages/trpc/src/routers/private/bot/start-bot/handler.ts)
- [packages/trpc/src/routers/private/bot/stop-bot/handler.ts](packages/trpc/src/routers/private/bot/stop-bot/handler.ts)
- [packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts](packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts)
- [packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts](packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts)
- [packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts](packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts)
- [packages/trpc/src/routers/private/grid-bot/get-form-options/handler.ts](packages/trpc/src/routers/private/grid-bot/get-form-options/handler.ts)
- [packages/trpc/src/routers/private/grid-bot/get-form-options/schema.ts](packages/trpc/src/routers/private/grid-bot/get-form-options/schema.ts)
- [packages/trpc/src/routers/private/grid-bot/router.ts](packages/trpc/src/routers/private/grid-bot/router.ts)
- [packages/trpc/src/routers/private/symbols/get-symbol-price/handler.ts](packages/trpc/src/routers/private/symbols/get-symbol-price/handler.ts)
- [packages/trpc/src/routers/private/symbols/get-symbol/handler.ts](packages/trpc/src/routers/private/symbols/get-symbol/handler.ts)
- [packages/trpc/src/routers/private/symbols/get-symbols/handler.ts](packages/trpc/src/routers/private/symbols/get-symbols/handler.ts)

</details>



This documentation covers the tRPC API endpoints provided by OpenTrader for managing bots, exchange accounts, grid bots, and accessing market data. For information about the server and daemon that run these endpoints, see [Daemon and Server](#5.1).

## Overview

OpenTrader uses tRPC to provide type-safe API endpoints that allow for seamless interaction between the client and server. All API endpoints require authentication and are organized into logical router groups based on their functionality.

```mermaid
graph TD
    subgraph "OpenTrader API Structure"
        Client["Client Application"]
        TRPC["tRPC Router"]
        
        Client -->|"Makes type-safe requests"| TRPC
        
        TRPC --> BotRouter["Bot Router"]
        TRPC --> GridBotRouter["Grid Bot Router"]
        TRPC --> ExchangeAccountRouter["Exchange Account Router"]
        TRPC --> SymbolRouter["Symbol Router"]

        BotRouter -->|"create, start, stop, etc."| BotHandlers["Bot Handlers"]
        GridBotRouter -->|"list, getOne, create, update, formOptions"| GridBotHandlers["Grid Bot Handlers"]
        ExchangeAccountRouter -->|"create, update, delete, etc."| ExchangeAccountHandlers["Exchange Account Handlers"]
        SymbolRouter -->|"getSymbols, getSymbol, getSymbolPrice"| SymbolHandlers["Symbol Handlers"]
    end
```

Sources: [packages/trpc/src/routers/private/grid-bot/router.ts]()

## Authentication and Request Context

All API endpoints are secured and require a valid authentication context. The context contains user information which is used to authorize requests and ensure data isolation between users.

```mermaid
flowchart LR
    subgraph "Request Authentication Flow"
        Request["API Request"] -->|"with auth credentials"| Context["Context Creation"]
        Context -->|"verify credentials"| Auth["Authentication"]
        Auth -->|"success"| Procedure["authorizedProcedure"]
        Auth -->|"failure"| Error["Error Response"]
        Procedure -->|"execute with ctx.user"| Handler["Request Handler"]
    end
```

Sources: [packages/trpc/src/index.ts]()

## Bot Management Endpoints

The bot management endpoints handle the lifecycle of trading bots, from creation to operation control.

| Endpoint | Description | Input |
|----------|-------------|-------|
| `create` | Creates a new trading bot | Exchange account ID, bot template, settings |
| `start` | Starts a bot | Bot ID |
| `stop` | Stops a running bot | Bot ID |

### Bot Creation

```mermaid
sequenceDiagram
    participant Client
    participant TRPCRouter as "tRPC Router"
    participant CreateBotHandler as "createBot Handler"
    participant Database as "xprisma"
    participant EventBus as "eventBus"
    
    Client->>TRPCRouter: Request to create bot
    TRPCRouter->>CreateBotHandler: Forward request with context
    CreateBotHandler->>Database: Find exchange account
    Database-->>CreateBotHandler: Return exchange account
    CreateBotHandler->>CreateBotHandler: Validate strategy & params
    CreateBotHandler->>Database: Create bot
    Database-->>CreateBotHandler: Return created bot
    CreateBotHandler->>EventBus: Emit "onBotCreated" event
    CreateBotHandler-->>TRPCRouter: Return bot data
    TRPCRouter-->>Client: Return response
```

The `createBot` handler validates the bot template and settings before creating the bot in the database. Once created, an event is emitted to notify other parts of the system.

Sources: [packages/trpc/src/routers/private/bot/create-bot/handler.ts]()

### Bot Control

The `startBot` and `stopBot` endpoints allow control over a bot's execution state. Both handlers verify the bot's current state before proceeding to ensure that the operation is valid.

Sources: 
- [packages/trpc/src/routers/private/bot/start-bot/handler.ts]()
- [packages/trpc/src/routers/private/bot/stop-bot/handler.ts]()

## Grid Bot Endpoints

Grid bots are a specialized type of trading bot that uses a grid strategy. These endpoints provide specific functionality for managing grid bots.

| Endpoint | Description | Input |
|----------|-------------|-------|
| `list` | Lists all grid bots | None |
| `getOne` | Gets a specific grid bot | Bot ID |
| `create` | Creates a new grid bot | Bot config |
| `update` | Updates a grid bot | Bot ID, updated config |
| `formOptions` | Gets options for the grid bot form | Symbol ID |

```mermaid
classDiagram
    class "gridBotRouter" {
        +list()
        +getOne(botId)
        +create(config)
        +update(botId, config)
        +formOptions(symbolId)
    }
    
    class "getFormOptions" {
        +symbolId
        -calcHighLowPrice()
        +return highPrice, lowPrice
    }
    
    "gridBotRouter" --> "getFormOptions"
```

The `formOptions` endpoint is particularly useful for providing default or recommended values when configuring a grid bot. It calculates suggested high and low price values based on the current market price.

Sources: 
- [packages/trpc/src/routers/private/grid-bot/router.ts]()
- [packages/trpc/src/routers/private/grid-bot/get-form-options/handler.ts]()

## Exchange Account Endpoints

Exchange accounts store the credentials and settings needed to interact with cryptocurrency exchanges.

| Endpoint | Description | Input |
|----------|-------------|-------|
| `create` | Creates a new exchange account | Exchange credentials |
| `update` | Updates an exchange account | Account ID, updated credentials |
| `delete` | Deletes an exchange account | Account ID |

```mermaid
flowchart TD
    subgraph "Exchange Account Operations"
        Create["createExchangeAccount"] -->|"creates account in DB"| Check["checkExchangeCredentials"]
        Check -->|"updates expired status"| Emit["emit onExchangeAccountCreated"]
        
        Update["updateExchangeAccount"] -->|"updates account in DB"| EmitUpdate["emit onExchangeAccountUpdated"]
        EmitUpdate -->|"invalidates cache"| CheckUpdate["checkExchangeCredentials"]
        
        Delete["deleteExchangeAccount"] -->|"deletes from DB"| EmitDelete["emit onExchangeAccountDeleted"]
    end
```

When creating or updating an exchange account, the credentials are validated by attempting to connect to the exchange. If the connection fails, the account is marked as expired. Events are emitted to notify other parts of the system about changes to exchange accounts.

Sources:
- [packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts]()
- [packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts]()
- [packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts]()

## Symbol Endpoints

Symbol endpoints provide access to market data and information about trading pairs on exchanges.

| Endpoint | Description | Input |
|----------|-------------|-------|
| `getSymbols` | Gets all symbols for an exchange | Exchange code |
| `getSymbol` | Gets information about a specific symbol | Symbol ID |
| `getSymbolPrice` | Gets the current price of a symbol | Symbol ID |

```mermaid
sequenceDiagram
    participant Client
    participant SymbolRouter as "Symbol Router"
    participant Handler as "Handler"
    participant ExchangeProvider as "exchangeProvider"
    participant Exchange as "Exchange Service"
    
    Client->>SymbolRouter: Request symbol data
    SymbolRouter->>Handler: Forward request
    Handler->>Handler: decomposeSymbolId (if needed)
    Handler->>ExchangeProvider: Get exchange service
    ExchangeProvider-->>Handler: Return exchange service
    Handler->>Exchange: Request data from exchange
    Exchange-->>Handler: Return requested data
    Handler-->>SymbolRouter: Return formatted data
    SymbolRouter-->>Client: Return response
```

The symbol ID format used by these endpoints encodes both the exchange code and the currency pair symbol. The `decomposeSymbolId` function is used to extract these components.

Sources:
- [packages/trpc/src/routers/private/symbols/get-symbols/handler.ts]()
- [packages/trpc/src/routers/private/symbols/get-symbol/handler.ts]()
- [packages/trpc/src/routers/private/symbols/get-symbol-price/handler.ts]()

## Event-Driven Architecture

The API endpoints emit events using the `eventBus` to notify other parts of the system about important changes. This event-driven architecture helps maintain loose coupling between components.

```mermaid
flowchart LR
    subgraph "Event-Driven Communication"
        API["API Endpoints"] -->|"emit events"| EventBus["eventBus"]
        EventBus -->|"onBotCreated"| BotManager["Bot Manager"]
        EventBus -->|"startBot/stopBot"| BotController["Bot Controller"]
        EventBus -->|"onExchangeAccountCreated/Updated/Deleted"| ExchangeProvider["Exchange Provider"]
    end
```

Important events include:
- `onBotCreated`: When a new bot is created
- `startBot`: When a bot should be started
- `stopBot`: When a bot should be stopped
- `onExchangeAccountCreated`, `onExchangeAccountUpdated`, `onExchangeAccountDeleted`: When exchange account information changes

Sources:
- [packages/trpc/src/routers/private/bot/create-bot/handler.ts:71-71]()
- [packages/trpc/src/routers/private/bot/start-bot/handler.ts:20-20]()
- [packages/trpc/src/routers/private/bot/stop-bot/handler.ts:20-20]()
- [packages/trpc/src/routers/private/exchange-accounts/create-account/handler.ts:36-36]()
- [packages/trpc/src/routers/private/exchange-accounts/update-account/handler.ts:25-25]()
- [packages/trpc/src/routers/private/exchange-accounts/delete-account/handler.ts:20-20]()

## Integration with Other Components

The API endpoints integrate with several other components of the OpenTrader system:

1. **Database Layer**: Uses `xprisma` for database operations
2. **Exchange Integration**: Uses `exchangeProvider` to interact with cryptocurrency exchanges
3. **Event Bus**: Emits events to notify other components
4. **Bot Templates**: Validates bot configurations against strategy templates

```mermaid
graph TD
    subgraph "API Integration with System Components"
        API["API Endpoints"]
        
        API -->|"store/retrieve data"| DB["xprisma Database"]
        API -->|"interact with exchanges"| EP["exchangeProvider"]
        API -->|"emit events"| EB["eventBus"]
        API -->|"validate strategies"| BT["Bot Templates"]
        
        EP -->|"access"| Exchanges["Cryptocurrency Exchanges"]
    end
```

Sources:
- [packages/trpc/src/routers/private/bot/create-bot/handler.ts]()
- [packages/trpc/src/routers/private/symbols/get-symbol-price/handler.ts]()
- [packages/trpc/src/routers/private/grid-bot/get-form-options/handler.ts]()

## Conclusion

The OpenTrader API provides a comprehensive set of tRPC endpoints for managing all aspects of the trading bot system. The type-safe design ensures that API consumers receive immediate feedback about any errors in their requests, while the event-driven architecture ensures that changes propagate throughout the system efficiently.

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/backtesting/src/backtesting.ts](packages/backtesting/src/backtesting.ts)
- [packages/bot-processor/src/strategy-runner.ts](packages/bot-processor/src/strategy-runner.ts)
- [packages/bot-processor/src/types/bot/bot-context.type.ts](packages/bot-processor/src/types/bot/bot-context.type.ts)
- [packages/bot-processor/src/utils/createContext.ts](packages/bot-processor/src/utils/createContext.ts)
- [packages/bot-templates/src/templates/test/index.ts](packages/bot-templates/src/templates/test/index.ts)
- [packages/bot-templates/src/templates/test/testError.ts](packages/bot-templates/src/templates/test/testError.ts)
- [packages/bot-templates/src/templates/test/testMarketOrder.ts](packages/bot-templates/src/templates/test/testMarketOrder.ts)
- [packages/db/src/entities/order.entity.ts](packages/db/src/entities/order.entity.ts)
- [packages/db/src/entities/smart-trade.entity.ts](packages/db/src/entities/smart-trade.entity.ts)
- [packages/db/src/extension/models/custom-bot.model.ts](packages/db/src/extension/models/custom-bot.model.ts)
- [packages/db/src/extension/models/grid-bot.model.ts](packages/db/src/extension/models/grid-bot.model.ts)
- [packages/db/src/extension/models/order.model.ts](packages/db/src/extension/models/order.model.ts)
- [packages/db/src/extension/models/smart-trade.model.ts](packages/db/src/extension/models/smart-trade.model.ts)
- [packages/db/src/index.ts](packages/db/src/index.ts)
- [packages/db/src/types/bot/bot.schema.ts](packages/db/src/types/bot/bot.schema.ts)
- [packages/db/src/types/bot/index.ts](packages/db/src/types/bot/index.ts)
- [packages/db/src/types/exchange-account/exchange-account-with-credentials.ts](packages/db/src/types/exchange-account/exchange-account-with-credentials.ts)
- [packages/db/src/types/grid-bot/grid-bot.schema.ts](packages/db/src/types/grid-bot/grid-bot.schema.ts)
- [packages/db/src/xprisma.ts](packages/db/src/xprisma.ts)
- [packages/db/tsconfig.json](packages/db/tsconfig.json)
- [packages/prisma/src/schema.prisma](packages/prisma/src/schema.prisma)
- [packages/processing/src/bot/bot.processing.ts](packages/processing/src/bot/bot.processing.ts)
- [packages/trpc/src/routers/private/grid-bot/get-bot/handler.ts](packages/trpc/src/routers/private/grid-bot/get-bot/handler.ts)

</details>



This page documents the database schema used in OpenTrader, describing the core data models, their relationships, and how they're accessed in the codebase. It covers the Prisma schema definition, model extensions, and integration with the trading engine. For information about the API that interacts with this database, see [API and Server](#5).

## Database Configuration

OpenTrader uses Prisma as its ORM (Object-Relational Mapping) tool with SQLite as the default database provider. 

```mermaid
graph TD
    PrismaClient["PrismaClient"] --> xprisma["xprisma (Extended Client)"]
    
    xprisma --> BotModels["Bot Models"]
    xprisma --> OrderModel["Order Model"]
    xprisma --> SmartTradeModel["SmartTrade Model"]
    
    subgraph "Bot Model Extensions"
        BotModels --> GridBotModel["Grid Bot Model"]
        BotModels --> DcaBotModel["DCA Bot Model"]
        BotModels --> CustomBotModel["Custom Bot Model"]
    end
    
    subgraph "Core Database Models"
        User
        ExchangeAccount
        Bot
        SmartTrade
        Order
        BotLog
        Markets
        PaperAsset
        PaperOrder
    end
    
    Core["Core Trading Engine"] --> xprisma
```

The database configuration is defined in the Prisma schema file, which specifies the models, relationships, and data sources.

Sources: [packages/prisma/src/schema.prisma:1-28](), [packages/db/src/xprisma.ts:1-114]()

## Entity Relationship Diagram

The following diagram shows the key entities in the database and their relationships:

```mermaid
erDiagram
    User ||--o{ ExchangeAccount : "owns"
    User ||--o{ Bot : "owns"
    User ||--o{ SmartTrade : "owns"
    
    ExchangeAccount ||--o{ Bot : "primary for"
    ExchangeAccount }o--o{ Bot : "additional for"
    ExchangeAccount ||--o{ SmartTrade : "used by"
    ExchangeAccount ||--o{ Order : "places"
    
    Bot ||--o{ SmartTrade : "creates"
    Bot ||--o{ BotLog : "generates"
    
    SmartTrade ||--o{ Order : "consists of"
    
    Markets {
        string exchangeCode PK
        string markets
        datetime updatedAt
    }
    
    PaperAsset {
        string currency PK
        float balance
    }
    
    PaperOrder {
        int id PK
        string type
        string symbol
        string side
        float quantity
        float price
        string status
    }
```

Sources: [packages/prisma/src/schema.prisma:92-263]()

## Core Data Models

### User Model

The `User` model represents a user of the trading system with their associated trading entities.

```mermaid
classDiagram
    class User {
        +int id
        +string email
        +string? displayName
        +string role
        +ExchangeAccount[] exchangeAccounts
        +SmartTrade[] smartTrades
        +Bot[] bots
    }
```

Sources: [packages/prisma/src/schema.prisma:92-101]()

### ExchangeAccount Model

The `ExchangeAccount` model stores credentials and configuration for connecting to cryptocurrency exchanges.

```mermaid
classDiagram
    class ExchangeAccount {
        +int id
        +string name
        +string? label
        +string exchangeCode
        +string apiKey
        +string secretKey
        +string? password
        +boolean isDemoAccount
        +boolean isPaperAccount
        +int ownerId
        +datetime createdAt
        +datetime updatedAt
        +boolean expired
    }
```

Each exchange account is owned by a user and can be used by multiple bots and smart trades. The model includes fields for API credentials, account type (paper or real), and metadata.

Sources: [packages/prisma/src/schema.prisma:103-129](), [packages/db/src/types/exchange-account/exchange-account-with-credentials.ts:1-7]()

### SmartTrade Model

The `SmartTrade` model represents a trading operation with specific entry and exit strategies.

```mermaid
classDiagram
    class SmartTrade {
        +int id
        +string type
        +string entryType
        +string takeProfitType
        +string symbol
        +string? ref
        +int exchangeAccountId
        +int? botId
        +int ownerId
        +datetime createdAt
        +datetime updatedAt
        +Order[] orders
    }
```

Key characteristics:
- Each SmartTrade has a type (e.g., "Trade" or "DCA")
- Entry types include "Order" or "Ladder"
- Take profit types include "Order", "Ladder", or "None"
- Contains multiple orders for execution
- Can be created manually or by a bot

Sources: [packages/prisma/src/schema.prisma:131-154](), [packages/db/src/entities/smart-trade.entity.ts:1-168](), [packages/db/src/extension/models/smart-trade.model.ts:1-35]()

### Order Model

The `Order` model represents an order placed on an exchange.

```mermaid
classDiagram
    class Order {
        +int id
        +string status
        +string type
        +string entityType
        +string side
        +float? price
        +float? stopPrice
        +float? relativePrice
        +float? filledPrice
        +float? fee
        +string symbol
        +int exchangeAccountId
        +string? exchangeOrderId
        +float quantity
        +int smartTradeId
        +datetime createdAt
        +datetime? placedAt
        +datetime? syncedAt
        +datetime? filledAt
        +datetime updatedAt
    }
```

Key characteristics:
- Tracks complete order lifecycle (Idle, Placed, Filled, Canceled, etc.)
- Supports different order types (Limit, Market)
- Records execution details (filled price, fee, timestamps)
- Part of a SmartTrade

Sources: [packages/prisma/src/schema.prisma:156-183](), [packages/db/src/entities/order.entity.ts:1-192](), [packages/db/src/extension/models/order.model.ts:1-85]()

### Bot Model

The `Bot` model represents a trading bot with specific settings and state.

```mermaid
classDiagram
    class Bot {
        +int id
        +string type
        +string name
        +string? label
        +string symbol
        +boolean enabled
        +boolean logging
        +string template
        +string? timeframe
        +boolean processing
        +datetime createdAt
        +string settings
        +string state
        +int exchangeAccountId
        +int ownerId
    }
```

Key characteristics:
- Supports different bot types (e.g., Grid Bot, DCA Bot)
- Settings and state are stored as JSON strings
- Links to a template that defines its behavior
- Can operate on a specific timeframe

Sources: [packages/prisma/src/schema.prisma:185-225](), [packages/db/src/extension/models/grid-bot.model.ts:1-149](), [packages/db/src/extension/models/custom-bot.model.ts:1-143](), [packages/processing/src/bot/bot.processing.ts:1-249]()

### BotLog Model

The `BotLog` model records bot actions and errors for debugging and auditing.

```mermaid
classDiagram
    class BotLog {
        +int id
        +string action
        +string? triggerEventType
        +string? context
        +string? error
        +datetime startedAt
        +datetime endedAt
        +datetime createdAt
        +int botId
    }
```

Sources: [packages/prisma/src/schema.prisma:227-238]()

### Paper Trading Models

The system includes models for paper trading simulation:

```mermaid
classDiagram
    class PaperAsset {
        +string currency
        +float balance
    }
    
    class PaperOrder {
        +int id
        +string type
        +string symbol
        +string side
        +float quantity
        +float? price
        +float? filledPrice
        +datetime lastTradeTimestamp
        +string status
        +float fee
        +datetime createdAt
    }
```

Sources: [packages/prisma/src/schema.prisma:246-263]()

## Model Extensions

OpenTrader extends the basic Prisma models with custom functionality through model extensions in the `xprisma` client.

### Extended Prisma Client (xprisma)

The `xprisma` client extends the base PrismaClient to add specialized methods and type-safe access:

```mermaid
graph TD
    Client["PrismaClient"] -->|extends| xprisma["xprisma"]
    
    xprisma --> BotExt["Bot Extensions"]
    xprisma --> OrderExt["Order Extensions"]
    xprisma --> STExt["SmartTrade Extensions"]
    
    BotExt --> GridBot["grid: Type-safe Grid Bot methods"]
    BotExt --> DcaBot["dca: Type-safe DCA Bot methods"]
    BotExt --> CustomBot["custom: Type-safe Custom Bot methods"]
    BotExt --> SetProcess["setProcessing: Update processing state"]
    BotExt --> UpdateState["updateState: Update bot state"]
    
    OrderExt --> FindByExchange["findByExchangeOrderId"]
    OrderExt --> RemoveRef["removeRef"]
    OrderExt --> UpdateStatus["updateStatus"]
    OrderExt --> FilledStatus["updateStatusToFilled"]
    OrderExt --> SyncedAt["updateSyncedAt"]
    
    STExt --> ClearRef["clearRef"]
    STExt --> SetRef["setRef"]
    STExt --> FindByExOrder["findByExchangeOrderId"]
```

Sources: [packages/db/src/xprisma.ts:1-114]()

### Bot Model Extensions

Bot model extensions provide type-safe access to different types of bots:

1. **Grid Bot Model**: Handles Grid Bot specific settings and operations
   - Parses Grid Bot settings JSON using the `ZGridBotSettings` schema
   - Enforces type checking on Grid Bot operations

2. **Custom Bot Model**: Handles generic bot settings and operations
   - Parses generic bot settings JSON using the `ZBotSettings` schema
   - Provides methods for managing bot state

Sources: [packages/db/src/extension/models/grid-bot.model.ts:1-149](), [packages/db/src/extension/models/custom-bot.model.ts:1-143]()

### Order Model Extension

The Order model extension provides specialized methods for order operations:

```typescript
// Methods available on xprisma.order
{
  findByExchangeOrderId(exchangeOrderId: string)
  removeRef(orderId: number)
  updateStatus(status: "Canceled" | "Revoked" | "Deleted", orderId: number)
  updateStatusToFilled({ orderId, filledPrice, filledAt, fee })
  updateSyncedAt(orderId: number)
}
```

Sources: [packages/db/src/extension/models/order.model.ts:1-85]()

### SmartTrade Model Extension

The SmartTrade model extension provides specialized methods for SmartTrade operations:

```typescript
// Methods available on xprisma.smartTrade
{
  clearRef(id: number)
  setRef(id: number, ref: string | null)
  findByExchangeOrderId(exchangeOrderId: string)
}
```

Sources: [packages/db/src/extension/models/smart-trade.model.ts:1-35]()

## Entity Type Safety

OpenTrader includes entity builders that convert database records to type-safe entities:

### Order Entity

The `OrderEntity` provides type-safe handling of orders based on their type and status:

```mermaid
graph TD
    OrderModel["Order (Database Model)"] -->|toOrderEntity| OrderEntity["OrderEntity"]
    
    OrderEntity --> LimitOrder["LimitOrder"]
    OrderEntity --> MarketOrder["MarketOrder"]
    
    LimitOrder --> LimitIdle["LimitOrderIdle"]
    LimitOrder --> LimitPlaced["LimitOrderPlaced"]
    LimitOrder --> LimitFilled["LimitOrderFilled"]
    LimitOrder --> LimitCanceled["LimitOrderCanceled"]
    LimitOrder --> LimitRevoked["LimitOrderRevoked"]
    LimitOrder --> LimitDeleted["LimitOrderDeleted"]
    
    MarketOrder --> MarketIdle["MarketOrderIdle"]
    MarketOrder --> MarketPlaced["MarketOrderPlaced"]
    MarketOrder --> MarketFilled["MarketOrderFilled"]
    MarketOrder --> MarketCanceled["MarketOrderCanceled"]
    MarketOrder --> MarketRevoked["MarketOrderRevoked"]
    MarketOrder --> MarketDeleted["MarketOrderDeleted"]
```

Sources: [packages/db/src/entities/order.entity.ts:1-192]()

### SmartTrade Entity

The `SmartTradeEntity` provides type-safe access to SmartTrades based on their entry and take-profit types:

```mermaid
graph TD
    STModel["SmartTrade (Database Model)"] -->|toSmartTradeEntity| STEntity["SmartTradeEntity"]
    
    STEntity --> OrderNone["SmartTradeEntity_Order_None"]
    STEntity --> OrderOrder["SmartTradeEntity_Order_Order"]
    STEntity --> OrderLadder["SmartTradeEntity_Order_Ladder"]
    STEntity --> LadderOrder["SmartTradeEntity_Ladder_Order"]
    STEntity --> LadderLadder["SmartTradeEntity_Ladder_Ladder"]
```

Sources: [packages/db/src/entities/smart-trade.entity.ts:1-168]()

## Integration with Trading Engine

The database schema integrates with the trading engine through the bot processing system:

```mermaid
sequenceDiagram
    participant TE as "Trading Engine"
    participant BP as "BotProcessing"
    participant DB as "xprisma (Database)"
    participant SR as "StrategyRunner"
    participant ST as "SmartTradeExecutor"
    
    TE->>BP: process(botId)
    BP->>DB: Load bot with exchangeAccount
    BP->>DB: Set processing=true
    BP->>SR: Start/Process/Stop
    SR->>ST: Create SmartTrade
    ST->>DB: Store SmartTrade and Orders
    SR-->>BP: Complete execution
    BP->>DB: Update bot state
    BP->>DB: Set processing=false
    BP->>DB: Log execution
```

The `BotProcessing` class manages the interaction between bots and the database, handling state persistence, order creation, and event logging.

Sources: [packages/processing/src/bot/bot.processing.ts:1-249](), [packages/bot-processor/src/strategy-runner.ts:1-111]()

## JSON Serialization

Several database fields store structured data as JSON strings:

1. **Bot Settings**: Stores bot configuration
   - Grid Bot settings use `ZGridBotSettings` schema
   - Generic bot settings use `ZBotSettings` schema
   - Settings are validated on save and parsed on load

2. **Bot State**: Stores bot execution state
   - Persisted between bot executions
   - Allows bots to maintain state across restarts

3. **BotLog Context**: Stores market data for debugging
   - Records the market conditions that triggered a bot action
   - Helps with debugging and analysis

Sources: [packages/db/src/extension/models/grid-bot.model.ts:31-39](), [packages/db/src/extension/models/custom-bot.model.ts:26-32](), [packages/db/src/xprisma.ts:59-70]()

## Practical Database Operations

Here are examples of common database operations in the codebase:

1. **Loading a Bot**:
```typescript
const bot = await xprisma.bot.grid.findUniqueOrThrow({
  where: { id: botId },
  include: { exchangeAccount: true }
});
```

2. **Updating Bot State**:
```typescript
await xprisma.bot.updateState(botState, botId);
```

3. **Creating Bot Log**:
```typescript
await xprisma.botLog.log({
  startedAt: new Date(t0),
  endedAt: new Date(),
  botId: bot.id,
  context: market,
  action: command,
  triggerEventType
});
```

4. **Finding Orders by Exchange ID**:
```typescript
const order = await xprisma.order.findByExchangeOrderId(exchangeOrderId);
```

Sources: [packages/processing/src/bot/bot.processing.ts:22-27](), [packages/processing/src/bot/bot.processing.ts:107](), [packages/processing/src/bot/bot.processing.ts:109-118](), [packages/db/src/extension/models/order.model.ts:5-13]()

## Testing and Backtesting Support

The database schema includes support for backtesting through the `MemoryStore` and `MemoryExchange` components, which simulate database operations during backtesting without persisting data.

```mermaid
graph TD
    BT["Backtesting"] --> MS["MarketSimulator"]
    BT --> ME["MemoryExchange"]
    BT --> MST["MemoryStore"]
    
    ME --> MS
    MST --> MS
    
    BT --> SR["StrategyRunner"]
    SR --> ME
    SR --> MST
```

Sources: [packages/backtesting/src/backtesting.ts:1-96]()

---

# Page: Core Schema

# Core Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/backtesting/src/backtesting.ts](packages/backtesting/src/backtesting.ts)
- [packages/bot-processor/src/strategy-runner.ts](packages/bot-processor/src/strategy-runner.ts)
- [packages/bot-processor/src/types/bot/bot-context.type.ts](packages/bot-processor/src/types/bot/bot-context.type.ts)
- [packages/bot-processor/src/utils/createContext.ts](packages/bot-processor/src/utils/createContext.ts)
- [packages/bot-templates/src/templates/test/index.ts](packages/bot-templates/src/templates/test/index.ts)
- [packages/bot-templates/src/templates/test/testError.ts](packages/bot-templates/src/templates/test/testError.ts)
- [packages/bot-templates/src/templates/test/testMarketOrder.ts](packages/bot-templates/src/templates/test/testMarketOrder.ts)
- [packages/db/src/xprisma.ts](packages/db/src/xprisma.ts)
- [packages/prisma/src/schema.prisma](packages/prisma/src/schema.prisma)
- [packages/processing/src/bot/bot.processing.ts](packages/processing/src/bot/bot.processing.ts)

</details>



This document outlines the core database schema and data models used in OpenTrader. It describes the primary entities, their relationships, and how they function together to support the trading bot platform's operations. For information about custom model extensions built on top of this schema, see [Model Extensions](#6.2).

## Database Configuration

OpenTrader uses SQLite as its default database, though the schema also supports PostgreSQL with commented configuration options. The database configuration is defined through Prisma, an ORM (Object-Relational Mapping) tool that provides type-safe database access.

```mermaid
graph TD
    subgraph "Database Configuration"
        schema["schema.prisma"] --> sqlite[(SQLite Database)]
        schema --> generators["Code Generators"]
    end
    
    subgraph "Generators"
        generators --> prismaClient["Prisma Client Generator"]
        generators --> zodGenerator["Zod Schema Generator"]
    end
    
    sqlite --> models["Core Data Models"]
```

Sources: [packages/prisma/src/schema.prisma:1-28]()

## Primary Data Models

The core schema defines several primary models that represent the fundamental entities in the trading system.

### User Model

The `User` model represents system users who can own exchange accounts, bots, and smart trades.

```mermaid
classDiagram
    class User {
        +id: Int @id @default(autoincrement())
        +email: String @unique
        +displayName: String?
        +role: String @default("User")
    }
    User "1" --> "*" ExchangeAccount : owns
    User "1" --> "*" SmartTrade : owns
    User "1" --> "*" Bot : owns
```

Sources: [packages/prisma/src/schema.prisma:92-101]()

### ExchangeAccount Model

The `ExchangeAccount` model represents a connection to a cryptocurrency exchange, storing credentials and configuration.

```mermaid
classDiagram
    class ExchangeAccount {
        +id: Int @id @default(autoincrement())
        +name: String
        +label: String? @unique
        +exchangeCode: String
        +apiKey: String
        +secretKey: String
        +password: String?
        +isDemoAccount: Boolean @default(false)
        +isPaperAccount: Boolean @default(false)
        +ownerId: Int
        +createdAt: DateTime @default(now())
        +updatedAt: DateTime @updatedAt
        +expired: Boolean @default(false)
    }
    ExchangeAccount "1" --> "*" SmartTrade : used_by
    ExchangeAccount "1" --> "*" Order : places
    ExchangeAccount "1" --> "*" Bot : primary_for
    ExchangeAccount "*" --> "*" Bot : additional_for
```

Sources: [packages/prisma/src/schema.prisma:103-129]()

### SmartTrade Model

The `SmartTrade` model represents a trading operation, which can be standalone or part of a bot strategy.

```mermaid
classDiagram
    class SmartTrade {
        +id: Int @id @default(autoincrement())
        +type: String
        +entryType: String
        +takeProfitType: String
        +symbol: String
        +ref: String?
        +exchangeAccountId: Int
        +botId: Int?
        +ownerId: Int
        +createdAt: DateTime @default(now())
        +updatedAt: DateTime @updatedAt
    }
    SmartTrade "1" --> "*" Order : contains
    SmartTrade "*" --> "1" ExchangeAccount : uses
    SmartTrade "*" --> "0..1" Bot : created_by
```

Sources: [packages/prisma/src/schema.prisma:131-154]()

### Order Model

The `Order` model represents individual trading orders that make up SmartTrades.

```mermaid
classDiagram
    class Order {
        +id: Int @id @default(autoincrement())
        +status: String @default("Idle")
        +type: String
        +entityType: String
        +side: String
        +price: Float?
        +stopPrice: Float?
        +relativePrice: Float?
        +filledPrice: Float?
        +fee: Float?
        +symbol: String
        +exchangeAccountId: Int
        +exchangeOrderId: String?
        +quantity: Float
        +smartTradeId: Int
        +createdAt: DateTime @default(now())
        +placedAt: DateTime?
        +syncedAt: DateTime? @default(now())
        +filledAt: DateTime?
        +updatedAt: DateTime @updatedAt
    }
    Order "*" --> "1" SmartTrade : part_of
    Order "*" --> "1" ExchangeAccount : placed_on
```

Sources: [packages/prisma/src/schema.prisma:156-183]()

### Bot Model

The `Bot` model represents automated trading strategies that can create and manage SmartTrades.

```mermaid
classDiagram
    class Bot {
        +id: Int @id @default(autoincrement())
        +type: String
        +name: String
        +label: String? @unique
        +symbol: String
        +enabled: Boolean @default(false)
        +logging: Boolean @default(true)
        +template: String
        +timeframe: String?
        +processing: Boolean @default(false)
        +createdAt: DateTime @default(now())
        +settings: String
        +state: String @default("{}")
        +exchangeAccountId: Int
        +ownerId: Int
    }
    Bot "1" --> "*" SmartTrade : creates
    Bot "1" --> "*" BotLog : generates
    Bot "*" --> "1" ExchangeAccount : primary_account
    Bot "*" --> "*" ExchangeAccount : additional_accounts
    Bot "*" --> "1" User : owned_by
```

Sources: [packages/prisma/src/schema.prisma:185-225]()

### BotLog Model

The `BotLog` model tracks the execution history and performance of bots.

```mermaid
classDiagram
    class BotLog {
        +id: Int @id @default(autoincrement())
        +action: String
        +triggerEventType: String?
        +context: String?
        +error: String?
        +startedAt: DateTime
        +endedAt: DateTime
        +createdAt: DateTime @default(now())
        +botId: Int
    }
    BotLog "*" --> "1" Bot : logged_for
```

Sources: [packages/prisma/src/schema.prisma:227-238]()

### Additional Models

The schema also includes:

- **Markets**: Stores information about available markets on exchanges
- **PaperAsset**: Tracks assets in paper trading accounts
- **PaperOrder**: Records orders placed in paper trading mode

Sources: [packages/prisma/src/schema.prisma:240-263]()

## Entity Relationships

The following diagram illustrates the relationships between the primary entities in the OpenTrader database schema:

```mermaid
erDiagram
    User ||--o{ ExchangeAccount : "owns"
    User ||--o{ Bot : "owns"
    User ||--o{ SmartTrade : "owns"
    
    ExchangeAccount ||--o{ Bot : "primary_for"
    ExchangeAccount }|--o{ Bot : "additional_for"
    ExchangeAccount ||--o{ SmartTrade : "used_by"
    ExchangeAccount ||--o{ Order : "places"
    
    Bot ||--o{ SmartTrade : "creates"
    Bot ||--o{ BotLog : "generates"
    
    SmartTrade ||--o{ Order : "contains"
```

Sources: [packages/prisma/src/schema.prisma:92-183]()

## Data Flow in the System

The following diagram illustrates how data flows through the core schema during the operation of trading bots:

```mermaid
graph TD
    subgraph "User Management"
        User --> |creates| ExchangeAccount
        User --> |configures| Bot
    end
    
    subgraph "Bot Operation"
        Bot --> |generates| BotLog
        Bot --> |creates| SmartTrade
        BotProcessing["BotProcessing"] --> |manages| Bot
        BotProcessing --> |places| PendingOrders["Pending Orders"]
    end
    
    subgraph "Trade Execution"
        SmartTrade --> |consists of| Order
        Order --> |executed on| Exchange
        SmartTradeExecutor["SmartTradeExecutor"] --> |processes| SmartTrade
    end
    
    ExchangeAccount --> |credentials for| Exchange
    PendingOrders --> SmartTradeExecutor
```

Sources: [packages/processing/src/bot/bot.processing.ts:45-247]()

## Prisma Client Extensions

OpenTrader extends the base Prisma client with additional functionality through the `xprisma` extension, which adds custom methods and model extensions.

```mermaid
graph TD
    PrismaClient["PrismaClient"] --> |extends| xprisma["xprisma Client"]
    
    subgraph "Model Extensions"
        xprisma --> gridBotModel["gridBotModel"]
        xprisma --> dcaBotModel["dcaBotModel"]
        xprisma --> orderModel["orderModel"]
        xprisma --> smartTradeModel["smartTradeModel"]
        xprisma --> customBotModel["customBotModel"]
    end
    
    subgraph "Helper Methods"
        xprisma --> setBotProcessing["bot.setProcessing()"]
        xprisma --> updateBotState["bot.updateState()"]
        xprisma --> logBotAction["botLog.log()"]
    end
```

Sources: [packages/db/src/xprisma.ts:1-115]()

## Bot State Management

The core schema integrates with the bot processing system through state management. Bot states are stored as JSON strings in the database and converted to objects during runtime.

```mermaid
sequenceDiagram
    participant BD as "Bot Database Record"
    participant BP as "BotProcessing"
    participant SR as "StrategyRunner"
    participant ST as "State (JSON)"
    
    BP->>BD: Load bot data
    BD->>BP: Return bot with state
    BP->>SR: Initialize with state
    SR->>BP: Update state after processing
    BP->>ST: JSON.stringify(state)
    BP->>BD: Update state field
```

Sources: [packages/processing/src/bot/bot.processing.ts:45-107](), [packages/bot-processor/src/strategy-runner.ts:34-73]()

## Integration with Trading Engine

The core schema serves as the data persistence layer for the trading engine. The trading engine uses the schema to:

1. Store and retrieve bot configurations
2. Track order status and history
3. Log bot execution results
4. Manage exchange credentials

```mermaid
graph TD
    subgraph "Trading Engine"
        BotProcessing["BotProcessing"]
        StrategyRunner["StrategyRunner"]
        SmartTradeExecutor["SmartTradeExecutor"]
    end
    
    subgraph "Database Layer"
        xprisma["xprisma Client"]
        BotModel["Bot Model"]
        SmartTradeModel["SmartTrade Model"]
        OrderModel["Order Model"]
    end
    
    BotProcessing --> |loads/updates| BotModel
    BotProcessing --> |creates| SmartTradeExecutor
    StrategyRunner --> |used by| BotProcessing
    SmartTradeExecutor --> |creates/updates| SmartTradeModel
    SmartTradeExecutor --> |creates/updates| OrderModel
    
    BotModel --> xprisma
    SmartTradeModel --> xprisma
    OrderModel --> xprisma
```

Sources: [packages/processing/src/bot/bot.processing.ts:168-231](), [packages/bot-processor/src/strategy-runner.ts:74-95]()

## Usage in Bot Templates

Bot templates use the core schema indirectly through the bot processor, which provides a context containing the bot configuration and state loaded from the database.

```mermaid
graph TD
    subgraph "Bot Template System"
        BotTemplate["Bot Template"]
        BotContext["Bot Context"]
        EffectRunners["Effect Runners"]
    end
    
    subgraph "Database"
        BotRecord["Bot Record"]
        StateField["state field (JSON)"]
        SettingsField["settings field (JSON)"]
    end
    
    BotRecord --> |loads| StateField
    BotRecord --> |loads| SettingsField
    StateField --> |deserialized to| BotContext
    SettingsField --> |deserialized to| BotContext
    BotContext --> BotTemplate
    BotTemplate --> |yields effects| EffectRunners
    EffectRunners --> |create| SmartTrades["Smart Trades"]
    SmartTrades --> |stored in| Database
```

Sources: [packages/bot-processor/src/types/bot/bot-context.type.ts:1-41](), [packages/bot-templates/src/templates/test/testMarketOrder.ts:1-44]()

## Summary

The Core Schema of OpenTrader provides the foundation for data persistence and state management across the platform. It defines the structure for storing user data, exchange connections, trading bots, and order history. The schema is implemented using Prisma ORM with SQLite as the default database, though it can be configured to use PostgreSQL as well.

The primary entities (User, ExchangeAccount, Bot, SmartTrade, and Order) form a comprehensive model for managing automated cryptocurrency trading operations. The schema extensions and custom methods provided by `xprisma` enhance the functionality of these models to support the complex requirements of the trading engine.

Sources: [packages/prisma/src/schema.prisma:1-263]()

---

# Page: Model Extensions

# Model Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/db/src/entities/order.entity.ts](packages/db/src/entities/order.entity.ts)
- [packages/db/src/entities/smart-trade.entity.ts](packages/db/src/entities/smart-trade.entity.ts)
- [packages/db/src/extension/models/custom-bot.model.ts](packages/db/src/extension/models/custom-bot.model.ts)
- [packages/db/src/extension/models/grid-bot.model.ts](packages/db/src/extension/models/grid-bot.model.ts)
- [packages/db/src/extension/models/order.model.ts](packages/db/src/extension/models/order.model.ts)
- [packages/db/src/extension/models/smart-trade.model.ts](packages/db/src/extension/models/smart-trade.model.ts)
- [packages/db/src/index.ts](packages/db/src/index.ts)
- [packages/db/src/types/bot/bot.schema.ts](packages/db/src/types/bot/bot.schema.ts)
- [packages/db/src/types/bot/index.ts](packages/db/src/types/bot/index.ts)
- [packages/db/src/types/exchange-account/exchange-account-with-credentials.ts](packages/db/src/types/exchange-account/exchange-account-with-credentials.ts)
- [packages/db/src/types/grid-bot/grid-bot.schema.ts](packages/db/src/types/grid-bot/grid-bot.schema.ts)
- [packages/db/tsconfig.json](packages/db/tsconfig.json)
- [packages/trpc/src/routers/private/grid-bot/get-bot/handler.ts](packages/trpc/src/routers/private/grid-bot/get-bot/handler.ts)

</details>



Model Extensions in OpenTrader provide specialized database access patterns beyond the standard Prisma ORM operations. These extensions encapsulate common query patterns, add type safety for complex JSON fields, and implement domain-specific operations for different entity types.

The model extensions layer sits between the application logic and the Prisma ORM, handling JSON parsing/serialization and providing consistent filtering for different entity types.

## Overview of Model Extensions

Model extensions enhance the base Prisma models with additional functionality specific to OpenTrader's domain entities like bots, orders, and smart trades.

```mermaid
flowchart TB
    subgraph "Application Layer"
        APIRouters["API Routers"]
        BotManager["Bot Manager"]
        TradeEngine["Trade Engine"]
    end
    
    subgraph "Model Extensions Layer"
        GridBotModel["gridBotModel"]
        OrderModel["orderModel"]
        CustomBotModel["customBotModel"]
        SmartTradeModel["smartTradeModel"]
    end
    
    subgraph "Prisma ORM Layer"
        PrismaClient["PrismaClient"]
    end
    
    subgraph "Database"
        BotTable["Bot Table"]
        OrderTable["Order Table"]
        SmartTradeTable["SmartTrade Table"]
    end
    
    APIRouters --> GridBotModel
    APIRouters --> OrderModel
    BotManager --> CustomBotModel
    TradeEngine --> SmartTradeModel
    
    GridBotModel --> PrismaClient
    OrderModel --> PrismaClient
    CustomBotModel --> PrismaClient
    SmartTradeModel --> PrismaClient
    
    PrismaClient --> BotTable
    PrismaClient --> OrderTable
    PrismaClient --> SmartTradeTable
```

Sources: [packages/db/src/extension/models/grid-bot.model.ts](), [packages/db/src/extension/models/order.model.ts](), [packages/db/src/extension/models/custom-bot.model.ts](), [packages/db/src/extension/models/smart-trade.model.ts]()

## Key Features of Model Extensions

Model extensions provide several key capabilities:

1. **Type Safety for JSON Fields**: Automatically parse and validate JSON fields stored in the database
2. **Entity-Type Filtering**: Consistently filter records by entity type (e.g., `type: "GridBot"`)
3. **Specialized Operations**: Implement domain-specific operations beyond basic CRUD
4. **Entity Transformation**: Convert database records to rich entity objects with proper TypeScript types

## Grid Bot Model Extension

The Grid Bot model extension provides specialized methods for interacting with Grid Bot records.

```mermaid
classDiagram
    class "gridBotModel" {
        +findUnique(args)
        +findUniqueOrThrow(args)
        +findFirstOrThrow(args)
        +findMany(args)
        +create(args)
        +update(args)
    }
    
    class "ZGridBotSettings" {
        +symbol: string
        +exchangeAccountId: number
        +upperPrice: number
        +lowerPrice: number
        +gridsCount: number
        +investment: number
        +...other properties
    }
    
    class "NarrowBotType" {
        +id: number
        +type: "GridBot"
        +settings: TGridBotSettings
        +state: TBotState
        +...other properties
    }
    
    "gridBotModel" --> "ZGridBotSettings" : validates
    "gridBotModel" --> "NarrowBotType" : returns
```

Sources: [packages/db/src/extension/models/grid-bot.model.ts:18-148]()

### Grid Bot Model Methods

The Grid Bot model extension includes the following methods:

| Method | Purpose | Key Features |
|--------|---------|-------------|
| `findUnique` | Find a single Grid Bot by unique identifier | Adds `type: "GridBot"` filter, parses settings and state |
| `findUniqueOrThrow` | Find a Grid Bot or throw if not found | Same as above but throws when not found |
| `findFirstOrThrow` | Find the first matching Grid Bot | Adds type filter and parses JSON fields |
| `findMany` | Find multiple Grid Bots | Adds type filter and parses JSON fields for all results |
| `create` | Create a new Grid Bot | Validates settings before creation, adds correct type |
| `update` | Update an existing Grid Bot | Validates settings if provided, ensures correct type |

Each method returns properly typed objects where the `settings` field is parsed from JSON into a `TGridBotSettings` object and `state` into a `TBotState` object.

Sources: [packages/db/src/extension/models/grid-bot.model.ts:21-147]()

### Grid Bot Model Usage

Grid Bot model is typically used in API handlers and bot management code:

```typescript
// Example usage in an API handler
const bot = await xprisma.bot.grid.findUniqueOrThrow({
  where: {
    id,
    owner: {
      id: userId,
    },
  },
});
```

Sources: [packages/trpc/src/routers/private/grid-bot/get-bot/handler.ts:13-20]()

## Order Model Extension

The Order model extension provides specialized methods for working with order records in the database.

```mermaid
classDiagram
    class "orderModel" {
        +findByExchangeOrderId(exchangeOrderId)
        +removeRef(orderId)
        +updateStatus(status, orderId)
        +updateStatusToFilled(data)
        +updateSyncedAt(orderId)
    }
    
    class "OrderEntity" {
        +id: number
        +type: "Limit" | "Market"
        +status: XOrderStatus
        +price: number | null
        +filledPrice: number | null
        +filledAt: Date | null
        +...other properties
    }
    
    "orderModel" --> "OrderEntity" : manipulates
```

Sources: [packages/db/src/extension/models/order.model.ts:4-84]()

### Order Model Methods

The Order model extension provides specialized methods for order management:

| Method | Purpose | Behavior |
|--------|---------|----------|
| `findByExchangeOrderId` | Find an order by its exchange-assigned ID | Includes related `smartTrade` |
| `removeRef` | Remove reference to a smart trade | Sets `ref` to null |
| `updateStatus` | Update an order's status | For canceled/revoked/deleted statuses |
| `updateStatusToFilled` | Mark an order as filled | Sets filled price, time, and fee |
| `updateSyncedAt` | Update the last sync timestamp | Updates `syncedAt` to current time |

These methods encapsulate common patterns for order management in the trading system.

Sources: [packages/db/src/extension/models/order.model.ts:4-84]()

## Custom Bot Model Extension

The Custom Bot model extension provides methods for working with generic bot types.

```mermaid
classDiagram
    class "customBotModel" {
        +findFirst(args)
        +findUnique(args)
        +findUniqueOrThrow(args)
        +findFirstOrThrow(args)
        +findMany(args)
        +create(args)
        +update(args)
        +setProcessing(value, botId)
    }
    
    class "ZBotSettings" {
        +symbol: string
        +exchangeAccountId: number
        +...other properties
    }
    
    class "NarrowBotType" {
        +id: number
        +settings: TBotSettings
        +state: TBotState
        +...other properties
    }
    
    "customBotModel" --> "ZBotSettings" : validates
    "customBotModel" --> "NarrowBotType" : returns
```

Sources: [packages/db/src/extension/models/custom-bot.model.ts:18-142]()

### Custom Bot Model Methods

Similar to the Grid Bot model, Custom Bot model provides standard database operations but with:

1. Proper parsing of `settings` and `state` JSON fields
2. Type narrowing to ensure correct types are returned
3. Additional `setProcessing` method for updating a bot's processing state

Sources: [packages/db/src/extension/models/custom-bot.model.ts:18-142]()

## Smart Trade Model Extension

The Smart Trade model extension provides specialized methods for smart trade operations.

```mermaid
classDiagram
    class "smartTradeModel" {
        +clearRef(id)
        +setRef(id, ref)
        +findByExchangeOrderId(exchangeOrderId)
    }
    
    class "SmartTradeEntity" {
        +id: number
        +entryType: XEntryType
        +takeProfitType: XTakeProfitType
        +entryOrder?: OrderEntity
        +entryOrders?: OrderEntity[]
        +takeProfitOrder?: OrderEntity
        +takeProfitOrders?: OrderEntity[]
        +...other properties
    }
    
    "smartTradeModel" --> "SmartTradeEntity" : manipulates
```

Sources: [packages/db/src/extension/models/smart-trade.model.ts:3-34]()

### Smart Trade Model Methods

The Smart Trade model extension provides methods specific to smart trade management:

| Method | Purpose |
|--------|---------|
| `clearRef` | Remove reference identifier |
| `setRef` | Set reference identifier |
| `findByExchangeOrderId` | Find a smart trade by contained order's exchange ID |

Sources: [packages/db/src/extension/models/smart-trade.model.ts:3-34]()

## Model Extensions Integration with Entities

OpenTrader uses entity classes that work alongside model extensions to provide rich domain objects with proper typing.

```mermaid
flowchart LR
    subgraph "Database Records"
        OrderRecord["Order Record"]
        SmartTradeRecord["SmartTrade Record"]
    end
    
    subgraph "Model Extensions"
        OrderModel["orderModel"]
        SmartTradeModel["smartTradeModel"]
    end
    
    subgraph "Entity Factories"
        ToOrderEntity["toOrderEntity()"]
        ToSmartTradeEntity["toSmartTradeEntity()"]
    end
    
    subgraph "Entity Types"
        OrderEntity["OrderEntity (LimitOrder | MarketOrder)"]
        SmartTradeEntity["SmartTradeEntity"]
    end
    
    OrderRecord --> OrderModel
    SmartTradeRecord --> SmartTradeModel
    
    OrderModel --> ToOrderEntity
    SmartTradeModel --> ToSmartTradeEntity
    
    ToOrderEntity --> OrderEntity
    ToSmartTradeEntity --> SmartTradeEntity
```

Sources: [packages/db/src/entities/order.entity.ts](), [packages/db/src/entities/smart-trade.entity.ts]()

### Entity Type Safety

The entity layer works with model extensions to provide sophisticated type safety features:

1. **Conditional Properties**: Properties that only exist based on entity status or type
2. **Discriminated Unions**: Different entity types based on discriminator values
3. **Non-Nullable Guarantees**: Ensuring critical fields are never null when in certain states

For example, the Order Entity ensures that:
- Limit orders always have a price but Market orders don't
- Filled orders always have filledPrice and filledAt fields
- Placed orders always have a placedAt timestamp

Sources: [packages/db/src/entities/order.entity.ts:6-191]()

## How to Use Model Extensions

Model extensions are accessed through the extended Prisma client (`xprisma`), which is defined in the `@opentrader/db` package:

```typescript
// Import the extended prisma client
import { xprisma } from "@opentrader/db";

// Use a model extension
const gridBot = await xprisma.bot.grid.findUniqueOrThrow({
  where: { id }
});

// Use a model extension with entity transformation
const order = await xprisma.order.findByExchangeOrderId(exchangeOrderId);
```

Sources: [packages/db/src/index.ts:18]()

## Conclusion

Model Extensions in OpenTrader provide a layer of abstraction over the basic Prisma ORM operations, offering domain-specific functionality, type safety for complex JSON structures, and consistent behavior for different entity types. They bridge the gap between the raw database schema and the rich domain objects used in the application logic.

---

# Page: Deployment and Configuration

# Deployment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.github/images/logo-dark-rounded.png](.github/images/logo-dark-rounded.png)
- [.github/workflows/dev.yml](.github/workflows/dev.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [bin/docker-entry.sh](bin/docker-entry.sh)
- [docker-compose.yml](docker-compose.yml)
- [packages/prisma/seed.mjs](packages/prisma/seed.mjs)
- [pro.Dockerfile](pro.Dockerfile)
- [scripts/release.mjs](scripts/release.mjs)
- [scripts/utils/generate-package-json.mjs](scripts/utils/generate-package-json.mjs)

</details>



This document describes the deployment options and configuration methods for OpenTrader, explaining how to set up and run the platform in different environments. This includes instructions for deploying via NPM, Docker, or Docker Compose, along with configuration options and build pipeline details.

For information about the development environment setup, see [Development Guide](#8).

## Prerequisites

Before deploying OpenTrader, ensure you have the following prerequisites:

- Node.js v22 or higher (`node -v` to check version)
- NPM or Docker, depending on your deployment method
- Sufficient disk space for database storage
- API keys for the cryptocurrency exchanges you plan to use

Sources: [README.md:64-65]()

## Deployment Methods

OpenTrader offers several deployment methods to suit different environments and needs.

### NPM Global Installation

The simplest way to install OpenTrader is via NPM as a global package:

```bash
# Install OpenTrader globally
npm install -g opentrader

# Set an admin password
opentrader set-password <password>

# Start the OpenTrader app
opentrader up
```

By default, the application will start the RPC server on port 8000. You can then access the UI at http://localhost:8000.

To run as a daemon process:

```bash
opentrader up -d
```

To stop the daemon:

```bash
opentrader down
```

Sources: [README.md:69-91]()

### Docker Deployment

OpenTrader can be deployed using Docker containers, which provides better isolation and easier dependency management.

#### Docker Deployment Architecture

```mermaid
flowchart TB
    subgraph "OpenTrader Docker Container"
        node["Node.js Runtime"]
        app["OpenTrader App"]
        prisma["Prisma Client"]
    end
    
    subgraph "Volumes"
        data["/app/data Volume"]
    end
    
    subgraph "Configuration"
        env["Environment Variables"]
    end
    
    user["User Browser"] <--> app
    app <--> prisma
    prisma <--> data
    env --> app
    
    classDef container fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef volume fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef config fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef user fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class user user;
    class container container;
    class volume volume;
    class config config;
```

To build and run the Docker image:

```bash
# Build the Docker image
docker build -t opentrader .

# Run the container
docker run -p 8000:8000 -v ./opentrader_data:/app/data -e ADMIN_PASSWORD=yourpassword opentrader
```

The Docker build process uses a multi-stage build to minimize the final image size and includes only the necessary files for production.

Sources: [Dockerfile:1-62](), [docker-compose.yml:1-69](), [bin/docker-entry.sh:1-17]()

### Docker Compose Deployment

For more complex deployments with multiple services, OpenTrader provides a Docker Compose configuration:

```mermaid
flowchart TB
    subgraph "OpenTrader Deployment"
        monolith["Monolith Service"]
        processor["Processor Service"]
        frontend["Frontend Service"]
        database["Database Service"]
    end
    
    user["User"] <--> frontend
    frontend <--> processor
    processor <--> monolith
    monolith <--> database
    
    subgraph "Volumes"
        postgres["Postgres Volume"]
        data["OpenTrader Data Volume"]
    end
    
    database <--> postgres
    monolith <--> data
```

To deploy using Docker Compose:

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

The Docker Compose configuration defines several service options:

| Service | Description | Ports | Volumes |
|---------|-------------|-------|---------|
| dev | Development service | 5000 | ./opentrader_data:/app/data |
| monolith | Production monolith service | 5000 | ./opentrader_data:/app/data |
| processor | Trade processor service | 4000 | - |
| frontend | Frontend UI service | 3000 | - |
| database | PostgreSQL database | 5432 | postgres-db volume |

Sources: [docker-compose.yml:1-69](), [pro.Dockerfile:1-69]()

## Configuration

OpenTrader offers multiple configuration options through environment variables, configuration files, and CLI commands.

### Environment Variables

The main configuration is done through environment variables, which can be set in a `.env` file or passed directly when running the application:

| Variable | Description | Default | Example |
|----------|-------------|---------|---------|
| DATABASE_URL | Database connection string | file:../../../dev.db | file:/app/data/dev.db |
| ADMIN_PASSWORD | Password for admin access | - | opentrader |
| CCXT_VERBOSE | Enable verbose logging for CCXT | - | true |
| HOST | Server host address | localhost | 0.0.0.0 |
| PORT | Server port | 4000 | 5000 |
| CUSTOM_STRATEGIES_PATH | Path to custom strategies | - | /path/to/strategies |

Example `.env` file:

```
DATABASE_URL="file:/app/data/dev.db"
ADMIN_PASSWORD=opentrader
HOST=0.0.0.0
PORT=5000
```

Sources: [.env.example:1-15](), [docker-compose.yml:10-30]()

### Exchange Configuration

To connect to cryptocurrency exchanges, you need to configure the exchange credentials. Copy the sample configuration file and add your API keys:

```bash
# Copy the sample file
cp exchanges.sample.json5 exchanges.json5
```

Then edit the `exchanges.json5` file to include your exchange API keys. Supported exchanges include OKX, BYBIT, BINANCE, KRAKEN, COINBASE, GATEIO, and BITGET.

Sources: [README.md:103-107]()

### Bot Configuration

Trading bots are configured using a `config.json5` file that specifies the strategy, parameters, trading pair, and exchange:

```json5
{
  // Strategy-specific parameters
  settings: {
    // Configuration parameters vary by strategy
  },
  pair: "BTC/USDT",
  exchange: "DEFAULT",
}
```

Each strategy has its own specific configuration parameters. For example, the grid strategy requires:

```json5
{
  settings: {
    highPrice: 70000,    // upper price of the grid
    lowPrice: 60000,     // lower price of the grid
    gridLevels: 20,      // number of grid levels
    quantityPerGrid: 0.0001, // quantity per grid level
  },
  pair: "BTC/USDT",
  exchange: "DEFAULT",
}
```

Sources: [README.md:109-125]()

## Build Pipeline

OpenTrader uses a structured build pipeline for creating releases and deployable packages.

```mermaid
flowchart TD
    subgraph "Build Process"
        release["release.mjs Script"]
        generatePackageJson["generatePackageJson Function"]
        copy["Copy Files"]
        shrinkwrap["Generate npm-shrinkwrap.json"]
    end
    
    subgraph "Input Files"
        appDist["app/dist/"]
        binDir["app/bin/"]
        scriptsDir["app/scripts/"]
        prismaSchema["packages/prisma/src/schema.prisma"]
        prismaMigrations["packages/prisma/src/migrations/"]
        prismaSeed["packages/prisma/seed.mjs"]
        frontendDist["pro/frontend/dist/"]
        readme["README.md"]
    end
    
    subgraph "Output Files"
        releaseDist["release/dist/"]
        releaseBin["release/bin/"]
        releaseScripts["release/scripts/"]
        releaseSchema["release/schema.prisma"]
        releaseMigrations["release/migrations/"]
        releaseSeed["release/seed.mjs"]
        releaseFrontend["release/frontend/"]
        releaseReadme["release/README.md"]
        releasePackageJson["release/package.json"]
        releaseShrinkwrap["release/npm-shrinkwrap.json"]
    end
    
    release --> generatePackageJson
    release --> copy
    release --> shrinkwrap
    
    appDist --> copy
    binDir --> copy
    scriptsDir --> copy
    prismaSchema --> copy
    prismaMigrations --> copy
    prismaSeed --> copy
    frontendDist --> copy
    readme --> copy
    
    copy --> releaseDist
    copy --> releaseBin
    copy --> releaseScripts
    copy --> releaseSchema
    copy --> releaseMigrations
    copy --> releaseSeed
    copy --> releaseFrontend
    copy --> releaseReadme
    
    generatePackageJson --> releasePackageJson
    shrinkwrap --> releaseShrinkwrap
```

The build process consists of several key steps:

1. Cleaning the release directory
2. Copying distribution files from various packages
3. Copying binaries and scripts
4. Copying Prisma schema and migrations
5. Copying frontend assets
6. Generating a consolidated package.json with all dependencies
7. Creating an npm-shrinkwrap.json file for dependency locking

The build process is executed using the `release.mjs` script:

```bash
node scripts/release.mjs
```

After the build is complete, the release can be published to NPM:

```bash
cd release && npm publish
```

Sources: [scripts/release.mjs:1-56](), [scripts/utils/generate-package-json.mjs:1-96]()

## Docker Build Process

The Docker build process uses a multi-stage approach to minimize image size and optimize the build:

```mermaid
flowchart TD
    subgraph "Docker Build Process"
        base["base Stage:
        Node.js Alpine + moon"]
        skeleton["skeleton Stage:
        Copy repo & scaffold"]
        build["build Stage:
        Install deps & build"]
        runner["runner Stage:
        Final slim image"]
    end
    
    subgraph "Executor"
        dockerEntry["docker-entry.sh:
        Run migrations & start app"]
        appStart["Start OpenTrader"]
    end
    
    base --> skeleton
    skeleton --> build
    build --> runner
    runner --> dockerEntry
    dockerEntry --> appStart
```

The build process consists of four stages:

1. **base**: Sets up Node.js and Moon toolchain
2. **skeleton**: Copies repository and scaffolds workspace
3. **build**: Installs dependencies and builds the application
4. **runner**: Creates the final slim image with only necessary files

When the container starts, the `docker-entry.sh` script runs database migrations before starting the application.

Sources: [Dockerfile:1-62](), [bin/docker-entry.sh:1-17](), [.dockerignore:1-7]()

## CI/CD Pipeline

OpenTrader includes GitHub Actions workflows for building and publishing Docker images:

```mermaid
flowchart TB
    subgraph "GitHub Actions"
        push["Push to dev branch"]
        checkout["Checkout code"]
        login["Login to DockerHub"]
        build["Build Docker image"]
        push_image["Push to DockerHub"]
    end
    
    push --> checkout
    checkout --> login
    login --> build
    build --> push_image
```

The CI/CD pipeline automatically builds the Docker image when changes are pushed to the dev branch and publishes it to DockerHub as `opentrader/opentrader:latest`.

Sources: [.github/workflows/dev.yml:1-32]()

## Production Deployment Considerations

When deploying OpenTrader in a production environment, consider the following:

1. **Database persistence**: Ensure database files are stored on persistent volumes
2. **Security**: 
   - Set a strong ADMIN_PASSWORD
   - Secure your exchange API keys
   - Run behind a reverse proxy with HTTPS
3. **Monitoring**: Set up monitoring for the application and system resources
4. **Backup**: Regularly backup your database and configuration files
5. **Updating**: Have a process for safely updating to new versions

For Docker deployments, use named volumes to ensure data persistence:

```bash
docker run -p 8000:8000 -v opentrader_data:/app/data opentrader
```

For Docker Compose deployments, the volumes are defined in the docker-compose.yml file:

```yaml
volumes:
  postgres-db:
  opentrader_data:
```

Sources: [docker-compose.yml:67-69](), [Dockerfile:46-53]()

## Troubleshooting

If you encounter issues during deployment or configuration:

1. **Database connection errors**:
   - Check DATABASE_URL environment variable
   - Ensure the database directory is writable

2. **Server binding issues**:
   - Verify the PORT is available
   - Check if HOST is correctly set for network binding

3. **Docker container fails to start**:
   - Check logs with `docker logs <container_id>`
   - Ensure volumes are correctly mounted

4. **Authentication problems**:
   - Verify ADMIN_PASSWORD is correctly set
   - Reset password using `opentrader set-password <password>`

Sources: [README.md:74-78](), [.env.example:1-15]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.github/images/logo-dark-rounded.png](.github/images/logo-dark-rounded.png)
- [.github/workflows/dev.yml](.github/workflows/dev.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [bin/docker-entry.sh](bin/docker-entry.sh)
- [docker-compose.yml](docker-compose.yml)
- [packages/prisma/seed.mjs](packages/prisma/seed.mjs)
- [pro.Dockerfile](pro.Dockerfile)

</details>



This page explains how to deploy OpenTrader using Docker containers, covering both development and production environments. It details the Docker configuration, available environment options, and deployment procedures. For information about the general build pipeline, see [Build Pipeline](#7.2).

## Overview

OpenTrader provides several Docker deployment options to suit different needs:

1. **Development container** - For testing and development
2. **Monolith container** - Single container deployment (includes Pro version features)
3. **Microservices deployment** - Separate containers for frontend, processor, and database

### Deployment Architecture

```mermaid
flowchart TD
    subgraph "Docker Environment"
        subgraph "Standard Deployment"
            DevContainer["Development Container"]
        end
        
        subgraph "Monolith Deployment"
            MonolithContainer["Monolith Container"]
        end
        
        subgraph "Microservices Deployment"
            FrontendContainer["Frontend Container"]
            ProcessorContainer["Processor Container"]
            DatabaseContainer["PostgreSQL Container"]
            
            ProcessorContainer --> DatabaseContainer
            FrontendContainer --> ProcessorContainer
        end
        
        VolumeMounting["Docker Volumes: 
                     - opentrader_data
                     - postgres-db"]
        
        DevContainer -.-> VolumeMounting
        MonolithContainer -.-> VolumeMounting
        DatabaseContainer -.-> VolumeMounting
    end
    
    Client["Web Browser"] --> FrontendContainer
    Client --> MonolithContainer
    Client --> DevContainer
```

Sources: [docker-compose.yml:1-70](), [Dockerfile:1-62](), [pro.Dockerfile:1-69]()

## Docker Compose Configuration

OpenTrader uses Docker Compose to manage multi-container deployments. The `docker-compose.yml` file defines several services that can be run independently or together.

### Available Services

| Service    | Description                            | Port  | Based On              |
|------------|----------------------------------------|-------|------------------------|
| dev        | Development environment                | 5000  | Standard Dockerfile   |
| monolith   | Full application (Pro version)         | 5000  | pro.Dockerfile        |
| processor  | Backend processing service             | 4000  | processor Dockerfile  |
| frontend   | Frontend UI service                    | 3000  | frontend Dockerfile   |
| database   | PostgreSQL database                    | 5432  | postgres:latest image |

Sources: [docker-compose.yml:1-70]()

### Volume Mappings

Docker volumes are used to persist data outside of containers:

- `./opentrader_data:/app/data` - Maps the local `opentrader_data` directory to the container's `/app/data` directory, storing the SQLite database and other persistent data
- `postgres-db:/var/lib/postgresql/data` - Named volume for PostgreSQL data when using the database service

Sources: [docker-compose.yml:10-11](), [docker-compose.yml:64-65](), [docker-compose.yml:68-69]()

## Docker Build Process

The build process uses a multi-stage approach to create optimized Docker images.

### Build Stages Diagram

```mermaid
flowchart TD
    subgraph "Docker Build Process"
        Base["1. Base Stage
              - Node.js Alpine
              - Moon & pnpm Installation"]
        
        Skeleton["2. Skeleton Stage
                  - Copy Repository
                  - Moon Docker Scaffold"]
        
        Build["3. Build Stage
               - Install Dependencies
               - Build Application
               - Moon Docker Prune"]
        
        Runner["4. Runner Stage
                - Minimal Node.js Image
                - Copy Built Artifacts
                - Database Migration Setup"]
        
        Base --> Skeleton
        Skeleton --> Build
        Build --> Runner
        
        DockerEntry["docker-entry.sh
                    - Run DB Migrations
                    - Execute Seed Script
                    - Start Application"]
        
        Runner --> DockerEntry
    end
```

Sources: [Dockerfile:1-62](), [bin/docker-entry.sh:1-17]()

## Environment Configuration

OpenTrader containers can be configured using environment variables passed to Docker.

### Common Environment Variables

| Variable              | Description                           | Default     | Example                   |
|-----------------------|---------------------------------------|-------------|---------------------------|
| DATABASE_URL          | SQLite or PostgreSQL connection URL   | -           | file:/app/data/dev.db     |
| ADMIN_PASSWORD        | Password for admin access             | -           | opentrader                |
| HOST                  | Host to bind the server to            | localhost   | 0.0.0.0                   |
| PORT                  | Port to run the server on             | 4000        | 5000                      |
| CCXT_VERBOSE          | Enable verbose logging for CCXT       | -           | true                      |
| CUSTOM_STRATEGIES_PATH| Path to custom strategies directory   | -           | /app/strategies           |

Sources: [.env.example:1-15](), [docker-compose.yml:11-15](), [docker-compose.yml:27-30]()

## Deployment Instructions

### Standard Development Deployment

To run OpenTrader in a development environment:

1. Clone the repository
2. Run the development container:

```bash
docker-compose up dev
```

Access the UI at http://localhost:5000

Sources: [docker-compose.yml:1-15](), [README.md:86-89]()

### Monolith Deployment (Pro Version)

This deployment requires access to the private Pro repository:

```bash
docker-compose up monolith
```

Or build and run manually:

```bash
docker build \
  --build-arg ADMIN_PASSWORD=yourpassword \
  --build-arg GITHUB_TOKEN=your_github_token \
  -f pro.Dockerfile \
  -t opentrader:latest .

docker run -p 5000:5000 \
  -v ./opentrader_data:/app/data \
  -e DATABASE_URL=file:/app/data/dev.db \
  -e ADMIN_PASSWORD=yourpassword \
  opentrader:latest
```

Sources: [pro.Dockerfile:1-69](), [docker-compose.yml:16-30](), [.github/workflows/dev.yml:22-28]()

### Microservices Deployment

For a more scalable setup with separate components:

```bash
# Start only the database
docker-compose up database

# Start the processor service
docker-compose up processor

# Start the frontend service
docker-compose up frontend
```

Or start all services together:

```bash
docker-compose up database processor frontend
```

Sources: [docker-compose.yml:34-67]()

## Database Migration and Seeding

The Docker containers automatically handle database setup through the `docker-entry.sh` script, which:

1. Creates necessary data directories
2. Runs Prisma migrations
3. Seeds the database with initial data
4. Starts the application

```mermaid
sequenceDiagram
    participant "Docker Container" as Container
    participant "docker-entry.sh" as Entrypoint
    participant "Prisma Client" as Prisma
    participant "Database" as DB
    participant "Application" as App
    
    Container->>Entrypoint: Start container
    Entrypoint->>Entrypoint: Create data directory
    Entrypoint->>Prisma: Run migrations
    Prisma->>DB: Apply schema changes
    Entrypoint->>Prisma: Run seed script
    Prisma->>DB: Create initial user
    Entrypoint->>App: Start application
```

Sources: [bin/docker-entry.sh:1-17](), [packages/prisma/seed.mjs:18-46]()

## Official Docker Images

OpenTrader provides official Docker images on Docker Hub that are built automatically through GitHub Actions workflows:

```bash
# Pull the latest image
docker pull opentrader/opentrader:latest

# Run the container
docker run -p 5000:5000 \
  -v ./opentrader_data:/app/data \
  -e DATABASE_URL=file:/app/data/dev.db \
  -e ADMIN_PASSWORD=yourpassword \
  opentrader/opentrader:latest
```

Sources: [.github/workflows/dev.yml:1-32]()

## Troubleshooting Docker Deployments

### Common Issues

1. **Database connection errors**: Ensure the volume paths are correctly mapped and have appropriate permissions
2. **Port conflicts**: If ports are already in use, map to different host ports in docker-compose.yml
3. **Missing environment variables**: Check that all required environment variables are set

To view container logs:

```bash
docker-compose logs -f service_name
```

Sources: [docker-compose.yml:1-70](), [.env.example:1-15]()

---

# Page: Build Pipeline

# Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scripts/release.mjs](scripts/release.mjs)
- [scripts/utils/generate-package-json.mjs](scripts/utils/generate-package-json.mjs)

</details>



This document describes the build and release pipeline for OpenTrader, which is responsible for compiling and packaging the application for distribution on NPM. The build pipeline transforms the monorepo codebase into a single distributable package with all necessary dependencies correctly bundled.

For information on Docker-based deployment after building, see [Docker Deployment](#7.1).

## Overview of the Build Process

OpenTrader uses a custom build process managed through a release script that handles the compilation, bundling, and packaging of the application. The process involves collecting compiled code from various packages in the monorepo, copying necessary files, and generating a consolidated package.json with all the required dependencies.

```mermaid
flowchart TD
    A["Start Release Process"] --> B["Clean 'release' Directory"]
    B --> C["Copy app/dist to release/"]
    C --> D["Copy Binaries & Scripts"]
    D --> E["Copy Prisma Schema & Migrations"]
    E --> F["Copy Frontend"]
    F --> G["Copy README.md"]
    G --> H["Generate Consolidated package.json"]
    H --> I["Create npm-shrinkwrap.json"]
    I --> J["Release Ready for Publishing"]
```

Sources: [scripts/release.mjs:1-56]()

## Monorepo Structure and Release Preparation

OpenTrader is organized as a monorepo with multiple packages that need to be compiled and consolidated for release. The build pipeline navigates this structure to gather all necessary artifacts.

```mermaid
flowchart TD
    A["OpenTrader Repository"] --> B["app/"]
    A --> C["packages/"]
    A --> D["pro/"]

    B --> B1["dist/"]
    B --> B2["bin/"]
    B --> B3["scripts/"]
    B --> B4["package.json"]

    C --> C1["prisma/"]
    C1 --> C2["src/schema.prisma"]
    C1 --> C3["src/migrations/"]
    C1 --> C4["seed.mjs"]

    D --> D1["frontend/"]
    D1 --> D2["dist/"]

    E["release/ Directory"] --> E1["dist/ (from app)"]
    E --> E2["bin/ (from app)"]
    E --> E3["scripts/ (from app)"]
    E --> E4["schema.prisma (from prisma)"]
    E --> E5["migrations/ (from prisma)"]
    E --> E6["seed.mjs (from prisma)"]
    E --> E7["frontend/ (from pro/frontend)"]
    E --> E8["README.md"]
    E --> E9["package.json (generated)"]
    E --> E10["npm-shrinkwrap.json"]
```

Sources: [scripts/release.mjs:7-34]()

## Release Script Execution

The release process is managed by `release.mjs`, which orchestrates the entire build pipeline. This script:

1. Cleans and creates the release directory
2. Copies compiled code from the app package
3. Copies binaries and scripts
4. Copies Prisma database schema and migrations
5. Copies the frontend assets
6. Copies the README file
7. Generates a consolidated package.json
8. Creates an npm shrinkwrap file for dependency locking

During this process, the script executes several shell commands to handle file operations and dependency management.

| Step | Command | Purpose |
|------|---------|---------|
| Clean | `rm -rf release` | Remove any existing release directory |
| Create | `mkdir release` | Create a fresh release directory |
| Copy app dist | `cp -r app/dist release/` | Copy compiled backend code |
| Copy binaries | `cp -r app/bin release/` | Copy executable scripts |
| Copy scripts | `cp -r app/scripts release/` | Copy utility scripts |
| Copy Prisma schema | `cp packages/prisma/src/schema.prisma release/schema.prisma` | Copy database schema |
| Copy migrations | `cp -r packages/prisma/src/migrations release/` | Copy database migrations |
| Copy seed | `cp packages/prisma/seed.mjs release/seed.mjs` | Copy database seed script |
| Copy frontend | `cp -r pro/frontend/dist release/frontend` | Copy compiled frontend |
| Copy README | `cp README.md release/README.md` | Copy documentation |

Sources: [scripts/release.mjs:6-34]()

## Package.json Generation

One of the most critical parts of the build pipeline is generating a consolidated `package.json` that includes all dependencies from across the monorepo. This is handled by the `generatePackageJson` function.

```mermaid
flowchart TD
    A["generatePackageJson()"] --> B["Read app/package.json"]
    A --> C["Find package.json files in packages/"]
    
    C --> D["For each package.json"]
    D --> E["Extract dependencies"]
    E --> F["Merge into consolidated dependencies"]
    
    B --> G["Extract app dependencies"]
    G --> F
    
    F --> H["Remove devDependencies"]
    H --> I["Add postinstall script"]
    I --> J["Add Prisma config"]
    J --> K["Write to release/package.json"]
```

The package.json generation follows these steps:

1. Reads the main `package.json` from the app directory
2. Finds all `package.json` files in the packages directory
3. Merges all dependencies while excluding internal `@opentrader` packages
4. Resolves any version conflicts (with warnings)
5. Removes development dependencies
6. Adds a postinstall script and Prisma configuration
7. Writes the consolidated package.json to the release directory

Sources: [scripts/utils/generate-package-json.mjs:16-95]()

## Dependency Management

The build pipeline handles dependencies carefully to ensure the final package has all necessary external dependencies while avoiding duplication. The key aspects of dependency management include:

1. Identifying and merging unique dependencies from multiple packages
2. Excluding internal `@opentrader` dependencies (as they're already bundled in the release)
3. Detecting and warning about dependency version conflicts
4. Generating an npm shrinkwrap file to lock dependency versions

### Dependency Merging Process

The dependency merging function handles the complex task of combining dependencies from multiple package.json files:

```javascript
// Function to merge dependencies, excluding specified packages
const mergeDependencies = (source, target) => {
  for (const [key, value] of Object.entries(source)) {
    if (!key.startsWith("@opentrader/")) {
      if (!target[key]) {
        target[key] = value;
      } else if (target[key] !== value) {
        console.warn(`Version conflict for ${key}: ${target[key]} vs ${value}`);
      }
    }
  }
};
```

Sources: [scripts/utils/generate-package-json.mjs:21-31]()

## Finalizing the Release

After all the files are copied and the package.json is generated, the build pipeline creates an npm-shrinkwrap.json file to lock the dependency versions. This ensures that installations of the package will use the exact same dependencies that were tested during development.

```mermaid
flowchart LR
    A["release/package.json"] --> B["npm install --package-lock-only"]
    B --> C["npm shrinkwrap"]
    C --> D["npm-shrinkwrap.json"]
    D --> E["Ready for npm publish"]
```

The final step in the build pipeline is to run:

```bash
cd release && npm publish
```

This publishes the compiled and packaged application to NPM, making it available for installation via npm/yarn/pnpm.

Sources: [scripts/release.mjs:38-55]()

## Release Directory Structure

After the build pipeline completes, the release directory contains a fully prepared package ready for distribution. The directory structure is as follows:

| Path | Origin | Purpose |
|------|--------|---------|
| `dist/` | app/dist | Compiled backend code |
| `bin/` | app/bin | Executable scripts |
| `scripts/` | app/scripts | Utility scripts |
| `schema.prisma` | packages/prisma/src/schema.prisma | Database schema |
| `migrations/` | packages/prisma/src/migrations | Database migrations |
| `seed.mjs` | packages/prisma/seed.mjs | Database seed script |
| `frontend/` | pro/frontend/dist | Compiled frontend |
| `README.md` | Repository root | Documentation |
| `package.json` | Generated | Package metadata and dependencies |
| `npm-shrinkwrap.json` | Generated | Locked dependency versions |

Sources: [scripts/release.mjs:6-34](), [.gitignore:11-12]()

## Integration with Development Workflow

The build pipeline is designed to work with OpenTrader's development workflow, which uses Moon as a build tool for the monorepo structure. The release process assumes that all packages have already been built using Moon's commands.

```mermaid
flowchart TD
    A["Development in Monorepo"] --> B["moon run :build"]
    B --> C["All packages compiled"]
    C --> D["scripts/release.mjs"]
    D --> E["Release package ready"]
    E --> F["npm publish"]
```

Development artifacts like `.moon/cache` and TypeScript build information are excluded from the release as specified in the `.gitignore` file.

Sources: [.gitignore:23-33]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/images/logo.png](.github/images/logo.png)
- [.github/images/ui.png](.github/images/ui.png)
- [.moon/toolchain.yml](.moon/toolchain.yml)
- [.moon/workspace.yml](.moon/workspace.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [bin/clean.sh](bin/clean.sh)
- [packages/bot-templates/src/server/dynamic-import.d.ts](packages/bot-templates/src/server/dynamic-import.d.ts)
- [packages/tsconfig/esm.json](packages/tsconfig/esm.json)
- [packages/tsconfig/package.json](packages/tsconfig/package.json)

</details>



This guide provides comprehensive information for developers who want to contribute to or extend the OpenTrader cryptocurrency trading bot platform. It covers development environment setup, project structure, build tools, and workflows. For deployment information, see [Deployment and Configuration](#7), and for API integration details, see [API and Server](#5).

## Development Environment Setup

Setting up your development environment is the first step to contributing to OpenTrader. The project uses a modern JavaScript stack with specific version requirements.

### Requirements

OpenTrader has the following requirements for development:

```mermaid
graph TD
    Node["NodeJS v22.12+"] -->|manages| Dependencies["Project Dependencies"]
    PNPM["PNPM v9.15+"] -->|handles| PackageManagement["Package Management"]
    Moon["Moon Build Tool"] -->|orchestrates| BuildProcess["Build Process"]
    Moon -->|manages| Tasks["Tasks & Workflows"]
    Docker["Docker (optional)"] -->|enables| ContainerizedDev["Containerized Development"]
    
    Dependencies --> DevEnvironment["Development Environment"]
    PackageManagement --> DevEnvironment
    BuildProcess --> DevEnvironment
    Tasks --> DevEnvironment
    ContainerizedDev --> DevEnvironment
```

Sources: [CONTRIBUTING.md:1-15](), [.moon/toolchain.yml:1-8]()

### Installation Steps

Follow these steps to set up your development environment:

1. **Clone the repository**:
   ```bash
   git clone git@github.com:Open-Trader/opentrader.git
   ```

2. **Create and configure the environment file**:
   ```bash
   cp .env.example .env
   ```
   Update the `ADMIN_PASSWORD` if you plan to expose the application externally.

3. **Install dependencies**:
   ```bash
   pnpm install
   ```

4. **Run database migrations**:
   ```bash
   moon run prisma:migrate
   ```

5. **Seed the database**:
   ```bash
   moon run prisma:seed
   ```

6. **Build the project**:
   ```bash
   moon run :build
   ```

Sources: [CONTRIBUTING.md:17-67]()

## Project Structure

OpenTrader uses a monorepo structure managed with Moon, allowing for shared code and coordinated builds across multiple packages.

### Monorepo Organization

```mermaid
graph TD
    subgraph "OpenTrader Monorepo"
        Root["Repository Root"] --> App["app/"]
        Root --> Packages["packages/"]
        Root --> Pro["pro/ (private)"]
        Root --> Bin["bin/"]
        Root --> Moon[".moon/"]
        
        App --> BackendApp["Backend Application"]
        
        Packages --> BotTemplates["bot-templates"]
        Packages --> Indicators["indicators"]
        Packages --> Exchanges["exchanges"]
        Packages --> TsConfig["tsconfig"]
        Packages --> OtherPackages["Other Packages..."]
        
        Pro --> FrontendApp["Frontend Application (Private)"]
        
        Bin --> CLIScripts["CLI Scripts"]
        Bin --> UtilityScripts["Utility Scripts"]
        
        Moon --> Configs["Moon Configuration"]
    end
```

Sources: [CONTRIBUTING.md:127-132](), [.moon/workspace.yml:1-31](), [bin/clean.sh:1-32]()

### Key Directories

The repository is organized into several key directories:

| Directory | Description |
|-----------|-------------|
| `app/` | Contains the main application |
| `packages/` | Contains shared packages and libraries |
| `packages/bot-templates/` | Trading strategies implementation |
| `packages/indicators/` | Technical indicators for trading |
| `packages/exchanges/` | Exchange connectors for different platforms |
| `packages/tsconfig/` | Shared TypeScript configurations |
| `pro/` | Private code (UI implementation) |
| `bin/` | CLI and utility scripts |
| `.moon/` | Moon build system configuration |

Sources: [CONTRIBUTING.md:127-132](), [.moon/workspace.yml:10-17]()

## Development Workflow

This section covers the common development workflows when working with OpenTrader.

### Building the Project

To build the entire project:

```bash
moon run :build
```

To clean the build artifacts:

```bash
./bin/clean.sh
```

Sources: [CONTRIBUTING.md:63-67](), [bin/clean.sh:1-32]()

### Running the Application

OpenTrader can be run in multiple ways:

1. **CLI Mode**:
   ```bash
   # Start the daemon
   ./bin/cli.sh up
   
   # Running Grid bot strategy
   ./bin/cli.sh trade grid
   
   # Running RSI strategy
   ./bin/cli.sh trade rsi
   ```

2. **Development Mode** (if you have access to the UI):
   ```bash
   # Run both frontend and backend
   moon run :dev
   
   # Or run them separately
   moon run frontend:dev  # In one terminal
   moon run backend:dev   # In another terminal
   ```

Sources: [CONTRIBUTING.md:69-119]()

### Development Servers

When running in development mode, the following services are available:

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | UI interface |
| Backend | http://localhost:4000 | API server |
| CLI | http://localhost:8000 | CLI interface |

Sources: [CONTRIBUTING.md:121-125]()

## TypeScript Configuration

OpenTrader uses TypeScript to provide type safety across the codebase. The project includes shared TypeScript configurations in the `packages/tsconfig` package.

```mermaid
graph TD
    subgraph "TypeScript Configuration"
        TsConfig["packages/tsconfig/"] --> ESM["esm.json"]
        TsConfig --> PackageJson["package.json"]
        
        ESM -->|extends| Projects["Project tsconfig files"]
        
        ESM -->|configures| ModuleSystem["Module System (ESM)"]
        ESM -->|configures| CompilerOptions["Compiler Options"]
        ESM -->|enables| ProjectReferences["Project References"]
    end
    
    MoonConfig[".moon/toolchain.yml"] -->|configures| TsRefs["TypeScript Project References"]
    
    TsRefs -->|enables| SyncProjectRefs["Sync Project References"]
    TsRefs -->|enables| SyncProjectRefsToPaths["Sync Project References to Paths"]
```

Sources: [packages/tsconfig/esm.json:1-15](), [packages/tsconfig/package.json:1-19](), [.moon/toolchain.yml:9-11]()

### TypeScript ESM Configuration

The core TypeScript configuration is defined in `packages/tsconfig/esm.json`:

```json
{
  "$schema": "https://json.schemastore.org/tsconfig",
  "display": "TypeScript configuration using ESM",
  "compilerOptions": {
    "lib": ["es2023", "DOM"],
    "module": "NodeNext",
    "target": "es2022",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "moduleResolution": "NodeNext",
    "composite": true
  }
}
```

Key aspects of this configuration:

- Uses ECMAScript Modules (ESM) via `module: "NodeNext"`
- Targets ES2022
- Enables strict type checking
- Supports TypeScript project references with `composite: true`

Sources: [packages/tsconfig/esm.json:1-15]()

## Moon Workspace Configuration

OpenTrader uses the Moon build system to manage the monorepo. It provides task running, dependency management, and coordinated builds across packages.

```mermaid
graph TD
    subgraph "Moon Configuration"
        Workspace[".moon/workspace.yml"] --> Projects["Projects Configuration"]
        Workspace --> VCS["Version Control System Config"]
        
        Toolchain[".moon/toolchain.yml"] --> NodeConfig["Node.js Configuration"]
        Toolchain --> PnpmConfig["PNPM Configuration"]
        Toolchain --> TypeScriptConfig["TypeScript Configuration"]
        
        Projects -->|defines| ProjectPaths["Project Paths (app, packages/*)"]
        VCS -->|defines| GitConfig["Git Configuration"]
        
        NodeConfig -->|specifies| NodeVersion["Node.js v22.12"]
        PnpmConfig -->|specifies| PnpmVersion["PNPM v9.15"]
        TypeScriptConfig -->|enables| ProjectRefSync["Project References Sync"]
    end
```

Sources: [.moon/workspace.yml:1-31](), [.moon/toolchain.yml:1-11]()

### Moon Commands

Moon provides a consistent way to run tasks across the monorepo. Common Moon commands include:

| Command | Description |
|---------|-------------|
| `moon run :build` | Build all packages |
| `moon run :dev` | Run the application in development mode |
| `moon run frontend:dev` | Run the frontend in development mode |
| `moon run backend:dev` | Run the backend in development mode |
| `moon run prisma:migrate` | Run database migrations |
| `moon run prisma:seed` | Seed the database |

Sources: [CONTRIBUTING.md:53-67](), [CONTRIBUTING.md:102-118]()

## Dynamic Imports

OpenTrader uses dynamic imports in certain places, particularly for loading trading strategies. This is facilitated by a utility for dynamically importing modules.

```mermaid
graph TD
    subgraph "Dynamic Import System"
        DynamicImport["dynamicImport() Function"] -->|enables| LazyLoading["Lazy Loading"]
        
        LazyLoading -->|loads| Strategies["Trading Strategies"]
        LazyLoading -->|loads| Templates["Bot Templates"]
        
        DynamicImport -->|defined in| DynamicImportFile["bot-templates/src/server/dynamic-import.d.ts"]
    end
```

Sources: [packages/bot-templates/src/server/dynamic-import.d.ts:1]()

## Contributing Guidelines

When contributing to OpenTrader, follow these guidelines:

### Commit Standards

OpenTrader uses Conventional Commits standard for all commit messages:

```
feat: add new feature
fix: bug fix
docs: update documentation
chore: maintenance tasks
refactor: code refactoring without functionality changes
test: add or update tests
```

Adhering to this standard ensures clear, consistent, and meaningful commit messages that make the project history easier to understand.

Sources: [CONTRIBUTING.md:133-137]()

### Development Workflow

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Ensure the code builds (`moon run :build`)
5. Submit a pull request

### Cleaning the Workspace

When you need to clean your workspace completely:

```bash
./bin/clean.sh
```

This script removes directories like `node_modules`, `dist`, `out`, `release`, and Moon cache directories from all packages.

Sources: [bin/clean.sh:1-32]()

## Troubleshooting

If you encounter build issues, try these steps:

1. Clean the project: `./bin/clean.sh`
2. Reinstall dependencies: `pnpm install`
3. Run Moon cache clean: `moon clean`
4. Rebuild: `moon run :build`

Source: [bin/clean.sh:1-32]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/images/logo.png](.github/images/logo.png)
- [.github/images/ui.png](.github/images/ui.png)
- [.moon/toolchain.yml](.moon/toolchain.yml)
- [.moon/workspace.yml](.moon/workspace.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [bin/clean.sh](bin/clean.sh)

</details>



This document provides comprehensive guidance for setting up and working with the development environment for OpenTrader. It covers the required tools, repository configuration, build processes, and development workflows needed to effectively contribute to the codebase. For information about TypeScript configuration specifically, see [TypeScript Configuration](#8.2).

## Required Tools

Before you can start developing OpenTrader, you need to install the following prerequisites:

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | v22.12 or higher | JavaScript runtime |
| PNPM | v9.15 or higher | Package manager |
| Moon | Latest | Build system and workspace manager |
| Docker | Latest (optional) | Container runtime for deployment testing |

You can verify your installations with the following commands:

```bash
# Verify Node.js version
node -v

# Verify PNPM version
pnpm -v

# Verify Moon installation
moon --version

# Verify Docker installation (optional)
docker -v
```

Sources: [CONTRIBUTING.md:3-15]()

## Development Environment Setup

The following diagram illustrates the setup process for OpenTrader's development environment:

```mermaid
flowchart TD
    subgraph "Setup Process"
        A["Clone Repository"] --> B["Setup Environment Variables"]
        B --> C["Install Dependencies"]
        C --> D["Run Database Migrations"]
        D --> E["Seed Database"]
        E --> F["Build Project"]
    end

    subgraph "Required Tools"
        G["Node.js v22.12+"]
        H["PNPM v9.15+"]
        I["Moon"]
        J["Docker (optional)"]
    end

    G --> A
    H --> A
    I --> C
    J -.-> F
```

### 1. Clone the Repository

```bash
git clone git@github.com:bludnic/opentrader.git
```

If you have access to the private UI repository (optional):

```bash
git submodule update --init
```

Sources: [CONTRIBUTING.md:19-29]()

### 2. Environment Configuration

The project uses a central `.env` file in the root directory. Some packages may contain symlinks to this file.

1. Create the environment file by copying the example:

```bash
cp .env.example .env
```

2. Update the `ADMIN_PASSWORD` if you plan to expose the application externally.

Sources: [CONTRIBUTING.md:31-42]()

### 3. Install Dependencies

```bash
pnpm install
```

Sources: [CONTRIBUTING.md:46-49]()

### 4. Database Setup

Run database migrations and seed the database:

```bash
# Run migrations
moon run prisma:migrate

# Seed the database
moon run prisma:seed
```

Sources: [CONTRIBUTING.md:51-61]()

### 5. Build the Project

```bash
moon run :build
```

Sources: [CONTRIBUTING.md:63-67]()

## Project Structure

OpenTrader uses a monorepo structure managed by Moon. The repository is organized as follows:

```mermaid
graph TD
    subgraph "Repository Structure"
        root["Repository Root"] --> app["app/"]
        root --> packages["packages/"]
        root --> pro["pro/"]
        root --> dotmoon[".moon/"]
        root --> bin["bin/"]
        
        packages --> bot_templates["bot-templates/"]
        packages --> indicators["indicators/"]
        packages --> exchanges["exchanges/"]
        packages --> other_packages["Other packages..."]
        
        dotmoon --> workspace["workspace.yml"]
        dotmoon --> toolchain["toolchain.yml"]
        dotmoon --> cache["cache/"]
        dotmoon --> docker["docker/"]
        
        bin --> cli["cli.sh"]
        bin --> clean["clean.sh"]
    end
    
    classDef folder fill:#fff,stroke:#000;
    classDef file fill:#fff,stroke:#000;
    class root,app,packages,pro,dotmoon,bin,bot_templates,indicators,exchanges,other_packages,cache,docker folder;
    class workspace,toolchain,cli,clean file;
```

Key directories and their purposes:

| Directory | Purpose |
|-----------|---------|
| `app/` | Contains application code |
| `packages/` | Contains shared packages and libraries |
| `packages/bot-templates/` | Trading strategy templates |
| `packages/indicators/` | Technical indicators for analysis |
| `packages/exchanges/` | Exchange connectors |
| `pro/` | Contains private UI code (if available) |
| `.moon/` | Moon workspace configuration |
| `bin/` | Shell scripts for development utilities |

Sources: [CONTRIBUTING.md:127-132](), [.moon/workspace.yml:14-17](), [bin/clean.sh:1-32]()

## Moon Workspace Configuration

OpenTrader uses Moon for build orchestration and workspace management. The configuration files are located in the `.moon/` directory:

### workspace.yml

This file defines the projects within the workspace:

```yaml
projects:
  - "app"
  - "packages/*"
  - "pro/*"
```

It also configures version control settings:

```yaml
vcs:
  manager: "git"
  defaultBranch: "dev"
```

Sources: [.moon/workspace.yml:1-31]()

### toolchain.yml

This file specifies the required tools and their versions:

```yaml
node:
  version: "22.12"
  packageManager: "pnpm"
  pnpm:
    version: "9.15"

typescript:
  syncProjectReferences: true
  syncProjectReferencesToPaths: true
```

Sources: [.moon/toolchain.yml:1-12]()

## Development Workflow

The following diagram illustrates the typical development workflow when working with OpenTrader:

```mermaid
flowchart TD
    subgraph "Development Workflow"
        A["Make Code Changes"] --> B["Build Project"]
        B --> C["Test via CLI"]
        B --> D["Run UI Development Mode"]
        C --> E["Verify Changes"]
        D --> E
        E --> A
    end

    subgraph "Moon Commands"
        F["moon run :build"]
        G["moon run :dev"]
        H["moon run frontend:dev"]
        I["moon run backend:dev"]
    end

    subgraph "CLI Commands"
        J["./bin/cli.sh up"]
        K["./bin/cli.sh trade <strategy>"]
    end

    F --> B
    G --> D
    H --> D
    I --> D
    J --> C
    K --> C
```

### CLI Development

You can interact with the application using the CLI. After making code changes, remember to rebuild the project with `moon run :build`.

```bash
# View available commands
./bin/cli.sh --help

# Start the daemon
./bin/cli.sh up

# Run a Grid bot strategy
./bin/cli.sh trade grid

# Run an RSI strategy
./bin/cli.sh trade rsi
```

Sources: [CONTRIBUTING.md:72-91]()

### UI Development

You can run the UI for development in two ways:

**Option 1**: Run both frontend and backend in a single terminal:

```bash
moon run :dev
```

**Option 2**: Run each in separate terminals:

```bash
# Terminal 1
moon run frontend:dev

# Terminal 2
moon run backend:dev
```

The development servers are available at:
- Frontend: http://localhost:3000
- Backend: http://localhost:4000
- CLI: http://localhost:8000

Sources: [CONTRIBUTING.md:96-126]()

## Utility Scripts

The repository includes utility scripts to help with development tasks.

### Clean Script

The `bin/clean.sh` script removes build artifacts and dependency directories:

```bash
./bin/clean.sh
```

This script removes the following directories throughout the project:
- `node_modules`
- `dist`
- `out`
- `release`
- `.moon/cache`
- `.moon/docker`

Sources: [bin/clean.sh:1-32]()

## Relationship Between Development Tools and Codebase

The following diagram illustrates how the various development tools interact with the OpenTrader codebase:

```mermaid
graph TD
    subgraph "Development Tools"
        node["Node.js Runtime"]
        pnpm["PNPM Package Manager"]
        moon["Moon Build System"]
        docker["Docker"]
    end

    subgraph "Build Process"
        deps["Install Dependencies"]
        build["Build Projects"]
        test["Run Tests"]
        migrations["Database Migrations"]
    end

    subgraph "Codebase Components"
        backend["Backend"]
        frontend["Frontend"]
        bots["Bot Templates"]
        indicators["Indicators"]
        exchanges["Exchange Connectors"]
        db["Database"]
    end

    node --> backend
    node --> frontend
    
    pnpm --> deps
    deps --> backend
    deps --> frontend
    deps --> bots
    deps --> indicators
    deps --> exchanges
    
    moon --> build
    moon --> test
    moon --> migrations
    
    build --> backend
    build --> frontend
    build --> bots
    build --> indicators
    build --> exchanges
    
    migrations --> db
    
    docker --> backend
    docker --> db
```

Sources: [CONTRIBUTING.md:3-15](), [CONTRIBUTING.md:43-67](), [.moon/toolchain.yml:1-12]()

## Commit Guidelines

When contributing to OpenTrader, please follow the [Conventional Commits](https://conventionalcommits.org) standard to keep commit messages clear, consistent, and meaningful.

Sources: [CONTRIBUTING.md:134-137]()

---

# Page: TypeScript Configuration

# TypeScript Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/bot-processor/src/types/bot/bot-configuration.interface.ts](packages/bot-processor/src/types/bot/bot-configuration.interface.ts)
- [packages/bot-templates/src/server/dynamic-import.d.ts](packages/bot-templates/src/server/dynamic-import.d.ts)
- [packages/logger/src/formatters.ts](packages/logger/src/formatters.ts)
- [packages/tsconfig/esm.json](packages/tsconfig/esm.json)
- [packages/tsconfig/package.json](packages/tsconfig/package.json)

</details>



This page documents the TypeScript configuration used in the OpenTrader project, explaining the shared configuration setup, compiler options, and how TypeScript is structured across the monorepo. For information about setting up the development environment, see [Development Environment](#8.1).

## Overview

OpenTrader uses TypeScript as its primary language to provide type safety and better developer experience across the codebase. The project maintains a dedicated TypeScript configuration package that serves as a single source of truth for TypeScript settings across all packages in the monorepo.

```mermaid
graph TD
    subgraph "TypeScript Configuration System"
        TsConfig["@opentrader/tsconfig"]
        ESMConfig["esm.json"]
    end
    
    subgraph "Package Dependencies"
        BotProcessor["@opentrader/bot-processor"]
        Logger["@opentrader/logger"]
        BotTemplates["@opentrader/bot-templates"]
        OtherPackages["Other Packages..."]
    end
    
    TsConfig -->|contains| ESMConfig
    BotProcessor -->|depends on| TsConfig
    Logger -->|depends on| TsConfig
    BotTemplates -->|depends on| TsConfig
    OtherPackages -->|depend on| TsConfig
```

Sources: [packages/tsconfig/package.json](), [packages/tsconfig/esm.json]()

## Shared Configuration Package

OpenTrader centralizes TypeScript configuration in a dedicated package called `@opentrader/tsconfig`, which provides reusable configuration files that can be referenced by other packages within the monorepo.

### Package Structure

```mermaid
graph LR
    TSConfig["@opentrader/tsconfig"]
    ESM["esm.json (ESM Configuration)"]
    PackageJSON["package.json"]
    
    TSConfig -->|contains| ESM
    TSConfig -->|contains| PackageJSON
```

Sources: [packages/tsconfig/package.json](), [packages/tsconfig/esm.json]()

The `@opentrader/tsconfig` package includes:

- **esm.json**: TypeScript configuration for ECMAScript Modules
- **package.json**: Package metadata and repository information

This structure allows for consistent TypeScript configuration across the project while enabling package-specific customizations when needed.

## ESM Configuration Details

The ESM configuration file (`esm.json`) defines the core TypeScript settings used for packages that work with ECMAScript Modules:

| Option | Value | Purpose |
|--------|-------|---------|
| lib | ["es2023", "DOM"] | Specifies JavaScript feature set to use |
| module | "NodeNext" | Uses Node.js-specific ES module format |
| target | "es2022" | Compiles to ES2022 JavaScript features |
| strict | true | Enables strict type checking |
| esModuleInterop | true | Enables better compatibility with CommonJS modules |
| skipLibCheck | true | Skips type checking of declaration files for performance |
| moduleResolution | "NodeNext" | Uses Node.js module resolution algorithm |
| composite | true | Enables project references for better build performance |

Sources: [packages/tsconfig/esm.json:3-14]()

The configuration enables modern JavaScript features while ensuring type safety through strict type checking.

## TypeScript in the Monorepo Structure

OpenTrader uses TypeScript throughout its monorepo. Here's how the TypeScript configuration relates to the overall project structure:

```mermaid
flowchart TD
    subgraph "Source Code Structure"
        TypeDefs["TypeScript Type Definitions"]
        Interfaces["Interfaces"]
        Classes["Classes"]
        Utils["Utility Functions"]
    end
    
    subgraph "TypeScript Configuration"
        TsConfig["@opentrader/tsconfig"]
        ESMConfig["esm.json"]
    end
    
    subgraph "Package Implementation"
        TSFiles["TypeScript Source Files (.ts)"]
        DeclarationFiles["Declaration Files (.d.ts)"]
        TSXFiles["TypeScript React Files (.tsx)"]
    end
    
    TsConfig -->|defines rules for| TypeDefs
    TsConfig -->|defines rules for| Interfaces
    TsConfig -->|defines rules for| Classes
    TsConfig -->|defines rules for| Utils
    
    TypeDefs -->|implemented in| TSFiles
    Interfaces -->|implemented in| TSFiles
    Classes -->|implemented in| TSFiles
    Utils -->|implemented in| TSFiles
    
    TSFiles -->|may have| DeclarationFiles
    
    ESMConfig -->|configures| TsConfig
```

Sources: [packages/tsconfig/esm.json](), [packages/bot-processor/src/types/bot/bot-configuration.interface.ts](), [packages/bot-templates/src/server/dynamic-import.d.ts]()

## Type Usage Examples

OpenTrader makes extensive use of TypeScript's typing system. Here are some examples from the codebase:

### Bot Configuration Interface

```typescript
// Bot configuration interface used for typed bot settings
export type IBotConfiguration<T = any> = {
  id: number;
  symbol: string;
  exchangeCode?: ExchangeCode; // Optional exchange code
  settings: T;                  // Generic settings type
  timeframe?: BarSize | null;   // Optional timeframe
};
```

Sources: [packages/bot-processor/src/types/bot/bot-configuration.interface.ts:3-9]()

### Type Imports and Function Signatures

```typescript
// Import types from another package
import type { ICandlestick } from "@opentrader/types";

// Function with typed parameters and implicit return type
export function candle({ open, high, low, close }: ICandlestick) {
  // Function implementation
}
```

Sources: [packages/logger/src/formatters.ts:1-13]()

### Declaration Files

Declaration files (.d.ts) are used to provide type information for JavaScript code or to define ambient module types:

```typescript
// Type declaration for a dynamic import function
export default function dynamicImport(path: string): any;
```

Sources: [packages/bot-templates/src/server/dynamic-import.d.ts:1]()

## Using TypeScript Configuration in Packages

To use the shared TypeScript configuration in a package, developers should extend the base configuration in their package's `tsconfig.json` file:

```json
{
  "extends": "@opentrader/tsconfig/esm.json",
  "compilerOptions": {
    "outDir": "dist",
    "rootDir": "src"
    // Package-specific customizations
  },
  "include": ["src/**/*"]
}
```

This approach ensures consistency while allowing for package-specific customizations when needed.

## Best Practices

When working with TypeScript in the OpenTrader project, follow these best practices:

1. **Use strict typing**: Avoid `any` types when possible and define explicit interfaces
2. **Leverage type imports**: Use `import type` for importing only type definitions
3. **Maintain declaration files**: Keep `.d.ts` files updated for public APIs
4. **Extend the shared configuration**: Always extend from `@opentrader/tsconfig` rather than creating independent configurations
5. **Document complex types**: Add comments to explain the purpose of complex type definitions

## Integration with Build System

The TypeScript configuration integrates with the project's build system (Moon) to ensure that TypeScript compilation is handled correctly during the build process:

```mermaid
flowchart LR
    subgraph "Build Process"
        MoonTool["Moon Build Tool"]
        TSCompilation["TypeScript Compilation"]
        Output["Compiled JavaScript"]
    end
    
    subgraph "TypeScript Configuration"
        TSConfig["@opentrader/tsconfig"]
        ESMConfig["esm.json"]
    end
    
    TSConfig -->|configures| TSCompilation
    ESMConfig -->|defines options for| TSCompilation
    MoonTool -->|orchestrates| TSCompilation
    TSCompilation -->|produces| Output
```

Sources: [packages/tsconfig/esm.json]()

By centralizing TypeScript configuration in a dedicated package, OpenTrader ensures consistency across the codebase while simplifying maintenance and updates to the TypeScript configuration.