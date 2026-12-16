# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [etc/README.md](etc/README.md)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



Krypto-trading-bot (K) is an open-source cryptocurrency trading platform designed for low-latency market making across multiple exchanges. This document provides a high-level overview of the system architecture, components, and their interactions. For detailed information about specific aspects, please refer to the dedicated pages for [Architecture](#2), [Building and Installation](#3), and [Trading Bots](#4).

## Purpose and Key Features

K is built to enable algorithmic trading on cryptocurrency markets with:

- Low latency order execution (measured in milliseconds)
- Support for multiple exchanges through a unified gateway API
- Multiple trading bot strategies for different market conditions
- Fully featured web interface for monitoring and control
- Persistence through SQLite database
- Cross-platform compatibility (Unix-like systems, Windows via MSYS2)

Sources: [README.md:11-28](), [Makefile:1-13]()

## System Architecture Overview

### High-Level Component Architecture

```mermaid
graph TD
    subgraph "Core Framework"
        KryptoNinja["KryptoNinja Base Class"]
        ApiClasses["Gateway API Classes<br>GwExchangeData, GwExchange, Gw"]
        Utilities["Utility Classes<br>Loop, Events, Curl"]
    end

    subgraph "Trading Bots"
        TradingBot["TradingBot<br>(Market Making)"]
        ScalingBot["ScalingBot<br>(Position Scaling)"]
        StableBot["StableBot<br>(Fixed Price)"]
        Portfolios["Portfolios<br>(Balance Management)"]
        HelloWorld["HelloWorld<br>(Simple Example)"]
    end

    subgraph "Exchange Gateways"
        GwBinance["GwBinance"]
        GwCoinbase["GwCoinbase"]
        GwBitmex["GwBitmex"]
        OtherGateways["Other Exchange<br>Gateways"]
    end

    subgraph "Web Interface"
        WebUI["Angular UI Components"]
        DataDisplay["Market Data Display"]
        OrderManagement["Order Management"]
    end

    KryptoNinja --> TradingBot
    KryptoNinja --> ScalingBot
    KryptoNinja --> StableBot
    KryptoNinja --> Portfolios
    KryptoNinja --> HelloWorld
    
    ApiClasses --> GwBinance
    ApiClasses --> GwCoinbase
    ApiClasses --> GwBitmex
    ApiClasses --> OtherGateways
    
    TradingBot --> WebUI
    ScalingBot --> WebUI
    StableBot --> WebUI
    Portfolios --> WebUI
    
    GwBinance --> TradingBot
    GwCoinbase --> TradingBot
    GwBitmex --> TradingBot
    OtherGateways --> TradingBot
    
    WebUI --> DataDisplay
    WebUI --> OrderManagement
```

Sources: [src/lib/Krypto.ninja-apis.h:4-616](), [src/lib/Krypto.ninja-bots.h:4-520](), [README.md:31-63]()

### Bot Implementation Hierarchy

```mermaid
classDiagram
    KryptoNinja <|-- TradingBot
    KryptoNinja <|-- ScalingBot
    KryptoNinja <|-- StableBot
    KryptoNinja <|-- Portfolios
    KryptoNinja <|-- HelloWorld
    
    class KryptoNinja {
        +display() Terminal UI
        +events() Event handling
        +arguments() Command line handling
    }
    
    class TradingBot {
        +Manages complex market making
        +Implements multiple quoting styles
    }
    
    class ScalingBot {
        +Implements incremental position scaling
    }
    
    class StableBot {
        +Implements fixed price trading
    }
    
    class Portfolios {
        +Manages exchange balances
        +Shows portfolio overview
    }
    
    class HelloWorld {
        +Simple example bot
        +Outputs current prices
    }
```

Sources: [Makefile:17](), [README.md:31-62]()

## Key Components

### Core Framework

The core framework is built around the `KryptoNinja` base class, which provides common functionality for all bot implementations:

1. **Terminal Display Management** - Handles CLI interface with formatted output
2. **Event Processing** - Processes system events and signals
3. **Command-Line Argument Parsing** - Handles configuration options
4. **Exchange Communication** - Interfaces with exchange gateways

The framework is designed to be extensible, allowing developers to create custom trading strategies by inheriting from the base classes.

Sources: [src/lib/Krypto.ninja-bots.h:152-268](), [src/lib/Krypto.ninja-lang.h:1-224]()

### Gateway Architecture

```mermaid
classDiagram
    GwExchangeData <|-- GwExchange
    GwExchange <|-- Gw
    Gw <|-- GwApiWs
    GwApiWs <|-- GwBinance
    GwApiWs <|-- GwCoinbase
    GwApiWs <|-- GwBitmex
    
    class GwExchangeData {
        +data(DataEvent) Process data events
        +place(Order) Place orders
        +replace(Order) Modify orders
        +cancel(Order) Cancel orders
        +balance() Get wallet data
    }
    
    class GwExchange {
        +exchange, apikey, secret String credentials
        +base, quote, symbol String trading pairs
        +handshake() Initialize exchange connection
        +end() Close exchange connection
        +report() Generate status reports
    }
    
    class Gw {
        +static new_Gw(exchange) Factory method
    }
    
    class GwApiWs {
        +WebSocket communication
        +ask_for_data() Request data
        +wait_for_data() Process responses
        #subscribe() Subscribe to data channels
        #consume(json) Process JSON messages
    }
    
    class GwBinance {
        +Binance-specific implementation
    }
    
    class GwCoinbase {
        +Coinbase-specific implementation
    }
    
    class GwBitmex {
        +BitMEX-specific implementation
    }
```

The gateway architecture provides a uniform interface to different cryptocurrency exchanges. Key components include:

- **`GwExchangeData`** - Base class defining the interface for exchange data
- **`GwExchange`** - Adds exchange-specific properties and methods
- **`Gw`** - Factory class for creating concrete gateway implementations
- **`GwApiWs`** - Implements WebSocket communication with exchanges
- **Exchange-specific implementations** - Classes like `GwBinance`, `GwCoinbase`, etc.

Sources: [src/lib/Krypto.ninja-apis.h:209-504](), [src/lib/Krypto.ninja-apis.h:505-576](), [src/lib/Krypto.ninja-apis.h:664-674]()

### Data Structures

The system uses several key data structures to represent market data and trading information:

1. **`Level`** - Represents a price level on the orderbook with price and size
2. **`Levels`** - Contains arrays of bid and ask levels
3. **`Ticker`** - Represents market ticker data including price, spread, etc.
4. **`Wallet`** - Represents wallet balances for a currency
5. **`Trade`** - Represents a completed trade
6. **`Order`** - Represents an order placed on an exchange

These structures are used throughout the system to pass data between components.

Sources: [src/lib/Krypto.ninja-apis.h:11-207]()

## Operational Flow

### Data Flow Between Components

```mermaid
sequenceDiagram
    participant Exchange as "Cryptocurrency Exchange"
    participant Gateway as "Exchange Gateway (GwExchange)"
    participant Bot as "Trading Bot (KryptoNinja)"
    participant WebUI as "Web Interface"
    participant User as "User"
    
    Exchange->>Gateway: Market data (prices, orderbook)
    Gateway->>Bot: Process market data
    Bot->>Bot: Calculate trading signals
    
    Bot->>Gateway: Place/replace/cancel orders
    Gateway->>Exchange: Execute orders
    Exchange->>Gateway: Order confirmations
    Gateway->>Bot: Update order status
    
    Bot->>WebUI: Send market and order updates
    WebUI->>User: Display trading information
    User->>WebUI: Input trading parameters
    WebUI->>Bot: Update trading strategy
```

The system's operational flow involves:

1. **Exchange Connectivity** - Establishing connections to cryptocurrency exchanges
2. **Market Data Processing** - Collecting and processing market data
3. **Strategy Execution** - Executing trading strategies based on market conditions
4. **Order Management** - Placing, replacing, and canceling orders
5. **Monitoring and Control** - Providing a user interface for monitoring and controlling the trading bots

Sources: [src/lib/Krypto.ninja-apis.h:242-257](), [src/lib/Krypto.ninja-apis.h:258-282]()

## Deployment and Configuration

### Deployment Options

The system can be deployed in several ways:

1. **Native Installation** - Using `make install` for direct installation
2. **Docker** - Using the provided Dockerfile for containerized deployment
3. **Vagrant** - Using the Vagrantfile for virtualized development environment

Sources: [Makefile:79-119](), [README.md:104-120](), [etc/README.md:7-34]()

### Configuration

The system is configured through:

1. **Command-line Arguments** - Provided when starting the application
2. **Configuration Files** - Using `K.sh` shell scripts to define parameters
3. **Web Interface** - Adjusting parameters through the UI during runtime

Key configuration parameters include:

- Exchange credentials (API key, secret)
- Trading pair (base/quote currencies)
- Network settings (port, SSL options)
- Bot-specific trading parameters

Sources: [etc/K.sh.dist:1-111](), [src/lib/Krypto.ninja-bots.h:314-552]()

## Supported Exchanges

K currently supports multiple exchanges, including:

| Exchange    | API Type               | Features                          |
|-------------|------------------------|-----------------------------------|
| Coinbase    | REST + 2 WebSockets    | Full market data & order management |
| Binance     | REST + 1 WebSocket     | Full market data & order management |
| Binance.US  | REST + 1 WebSocket     | Full market data & order management |
| BitMEX      | REST + 1 WebSocket     | Full market data & order management |

Each exchange integration handles the specific requirements and idiosyncrasies of the exchange's API, providing a consistent interface for the trading bots.

Sources: [README.md:64-70](), [src/lib/Krypto.ninja-apis.h:664-674]()

---

# Page: Features

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [src/bin/+portfolios/+portfolios.client/Client.ts](src/bin/+portfolios/+portfolios.client/Client.ts)
- [src/bin/+portfolios/+portfolios.client/Orders.ts](src/bin/+portfolios/+portfolios.client/Orders.ts)
- [src/bin/+portfolios/+portfolios.client/Settings.ts](src/bin/+portfolios/+portfolios.client/Settings.ts)
- [src/bin/+portfolios/+portfolios.data.h](src/bin/+portfolios/+portfolios.data.h)
- [src/bin/+portfolios/+portfolios.main.h](src/bin/+portfolios/+portfolios.main.h)
- [src/bin/scaling-bot/scaling-bot.data.h](src/bin/scaling-bot/scaling-bot.data.h)
- [src/bin/scaling-bot/scaling-bot.main.h](src/bin/scaling-bot/scaling-bot.main.h)
- [src/bin/stable--bot/stable--bot.data.h](src/bin/stable--bot/stable--bot.data.h)
- [src/bin/stable--bot/stable--bot.main.h](src/bin/stable--bot/stable--bot.main.h)
- [src/bin/trading-bot/trading-bot.data.h](src/bin/trading-bot/trading-bot.data.h)
- [src/bin/trading-bot/trading-bot.main.h](src/bin/trading-bot/trading-bot.main.h)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss](src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss)
- [src/lib/Krypto.ninja-client/www/css/bootstrap.scss](src/lib/Krypto.ninja-client/www/css/bootstrap.scss)
- [src/lib/Krypto.ninja-client/www/js/Models.ts](src/lib/Krypto.ninja-client/www/js/Models.ts)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



This page details the key features and capabilities of the Krypto-trading-bot (K) platform. This document focuses on what the system can do, while [Architecture](#2) provides details on how the system is designed.

## Core Trading Bots

K provides a family of specialized trading bots designed for different trading strategies and market scenarios. Each bot inherits from the base `KryptoNinja` class and implements a specific trading strategy.

### Trading Bot Variants

Krypto-trading-bot includes the following bot implementations:

| Bot Type | Purpose | Key Features | Main Implementation |
|----------|---------|--------------|---------------------|
| Trading Bot | Complex market making | Quoting parameters, safety modes, EWMA-based pricing | [src/bin/trading-bot/trading-bot.main.h]() |
| Scaling Bot | Incremental position scaling | Scale in/out based on price movements | [src/bin/scaling-bot/scaling-bot.main.h]() |
| Stable Bot | Fixed price trading | Static buy/sell levels | [src/bin/stable--bot/stable--bot.main.h]() |
| Portfolios | Portfolio management | Balance tracking across exchanges/currencies | [src/bin/+portfolios/+portfolios.main.h]() |
| Hello World Bot | Simple price display | Minimal functionality example | Mentioned in [README.md:43-57]() |

**Bot Selection Diagram**

```mermaid
flowchart TD
    User[/"User Trading Requirements"/]
    KryptoNinja["KryptoNinja Base Class"]
    
    User --> Decision["Trading Strategy Decision"]
    Decision -->|"Complex Market Making"| TradingBot["trading-bot\nComplex dynamic quoting\nMultiple safety modes"]
    Decision -->|"Scaling Positions"| ScalingBot["scaling-bot\nIncremental entry/exit\nPrice deviation tracking"]
    Decision -->|"Fixed Price Trading"| StableBot["stable--bot\nStatic ask/bid prices\nSimple order placement"]
    Decision -->|"Portfolio Tracking"| Portfolios["+portfolios\nWallet management\nMultiple currency balances"]
    
    KryptoNinja --> TradingBot
    KryptoNinja --> ScalingBot
    KryptoNinja --> StableBot
    KryptoNinja --> Portfolios
    
    TradingBot --> tribeca["tribeca::Engine"]
    ScalingBot --> analpaper1["analpaper::Engine"]
    StableBot --> analpaper2["analpaper::Engine"]
    Portfolios --> analpaper3["analpaper::Engine"]
```

Sources: [src/bin/trading-bot/trading-bot.main.h](), [src/bin/scaling-bot/scaling-bot.main.h](), [src/bin/stable--bot/stable--bot.main.h](), [src/bin/+portfolios/+portfolios.main.h](), [README.md:31-62]()

## Exchange Connectivity

The system connects to multiple cryptocurrency exchanges through a standardized gateway interface, allowing trades to be executed across various platforms while maintaining a consistent API for the trading bots.

### Supported Exchanges

K supports connectivity to the following exchanges:

| Exchange | Status | API Types | Notes |
|----------|--------|-----------|-------|
| Coinbase | Active | REST + 2 WebSockets | Primary recommended exchange |
| Binance / Binance.US | Active | REST + 1 WebSocket | |
| BitMEX | Active | REST + 1 WebSocket | |
| Kraken | Development/Maintenance | REST + 2 WebSockets | |
| KuCoin | Development/Maintenance | REST + 1 WebSocket | |
| Plus several others | Various | Various | See [README.md:64-70]() |

**Exchange Gateway Architecture**

```mermaid
classDiagram
    GwExchangeData <|-- GwExchange
    GwExchange <|-- Gw
    Gw <|-- GwApiWs
    GwApiWs <|-- GwBinance
    GwApiWs <|-- GwCoinbase
    GwApiWs <|-- GwBitmex
    
    class GwExchangeData {
        +data(DataEvent)
        +place(Order)
        +replace(Order)
        +cancel(Order)
        +balance()
    }
    
    class GwExchange {
        +string exchange, apikey, secret
        +string base, quote, symbol
        +handshakes()
        +handshake()
        +end()
        +report()
        +pairs()
        +web()
    }
    
    class Gw {
        +static new_Gw(exchange: string)
    }
    
    class GwApiWs {
        +ask_for_data()
        +wait_for_data()
    }
    
    class GwBinance {
        #handshakes()
        #handshake()
        #pairs()
        #subscribe()
        #consume(json)
    }
    
    class GwCoinbase {
        #handshakes()
        #handshake()
        #pairs()
        #subscribe()
        #consume(json)
    }
    
    class GwBitmex {
        #handshakes()
        #handshake()
        #pairs()
        #subscribe()
        #consume(json)
    }
```

Sources: [src/lib/Krypto.ninja-apis.h:209-663](), [README.md:64-70]()

## Market Making Capabilities

The trading bot provides sophisticated market making functionality with multiple parameters and strategies to adapt to different market conditions.

### Quoting Modes

The system offers various quoting modes to determine how orders are placed relative to the market:

| Mode | Description |
|------|-------------|
| Top | Places orders at the top of the order book |
| Mid | Places orders at the mid-price between bid/ask |
| Join | Joins existing orders in the book |
| InverseJoin | Inverse of Join mode |
| InverseTop | Inverse of Top mode |
| HamelinRat | Complex adaptive quoting algorithm |
| Depth | Places orders based on order book depth |

### Safety Mechanisms

To protect against adverse market conditions, the system includes multiple safety modes:

| Safety Mode | Description |
|-------------|-------------|
| PingPong | Alternates between passive and aggressive orders |
| Boomerang | Advanced safety algorithm for volatile markets |
| AK47 | Aggressive safety strategy for rapid market changes |

**Market Making Decision Flow**

```mermaid
flowchart TD
    MarketData["Market Data Input"] --> FairValue["Fair Value Calculation\nBBO, wBBO, rwBBO models"]
    FairValue --> QuotingModes["Quoting Mode Selection\nTop, Mid, Join, etc."]
    QuotingModes --> SafetyCheck["Safety Check\nPingPong, Boomerang, AK47"]
    SafetyCheck --> OrderGeneration["Order Generation"]
    OrderGeneration --> OrderPlacement["Order Placement\nvia Exchange Gateway"]
    
    MarketLevels["Market Levels\nsrc/bin/trading-bot/trading-bot.data.h"] --> FairValue
    QuotingParams["Quoting Parameters\nsrc/bin/trading-bot/trading-bot.data.h:45-230"] --> QuotingModes
    QuotingParams --> SafetyCheck
    QuotingSafety["Safety Parameters\nsrc/bin/trading-bot/trading-bot.data.h:66"] --> SafetyCheck
    
    OrderPlacement --> ExchangeGateway["Exchange Gateway\nsrc/lib/Krypto.ninja-apis.h"]
```

Sources: [src/bin/trading-bot/trading-bot.data.h:5-42](), [src/bin/trading-bot/trading-bot.data.h:45-230]()

## Position Management

The system provides sophisticated position management capabilities to maintain target positions based on various strategies.

### Auto-Position Modes

| Mode | Description |
|------|-------------|
| Manual | Manual position management |
| EWMA_LS | Position based on long/short exponential moving averages |
| EWMA_LMS | Position based on long/medium/short moving averages |
| EWMA_4 | Position based on four moving average periods |

### Position Divergence Modes

| Mode | Description |
|------|-------------|
| Manual | Manual divergence setting |
| Linear | Linear scaling of divergence |
| Sine | Sinusoidal scaling of divergence |
| SQRT | Square root scaling of divergence |
| Switch | Binary switching of divergence |

**Position Management Flow**

```mermaid
flowchart TD
    TargetPosition["Target Base Position Setting"] --> DivergenceMode["Position Divergence Mode\nManual, Linear, Sine, SQRT, Switch"]
    DivergenceMode --> AutoPositionMode["Auto Position Mode\nManual, EWMA_LS, EWMA_LMS, EWMA_4"]
    AutoPositionMode --> PositionCalculation["Position Calculation"]
    PositionCalculation --> QuoteGeneration["Quote Generation\nBased on Target Position"]
    
    MarketData["Market Data"] --> AutoPositionMode
    Wallet["Wallet Balance"] --> PositionCalculation
    APR["Aggressive Position Rebalancing\nOff, Size, SizeWidth"] --> QuoteGeneration
```

Sources: [src/bin/trading-bot/trading-bot.data.h:14-28](), [src/bin/trading-bot/trading-bot.data.h:71-85]()

## Web Interface

K includes a full-featured web interface for monitoring and controlling the trading bots, built using Angular and displaying data through WebSocket connections.

### UI Components

| Component | Purpose |
|-----------|---------|
| Market Data | Display of current market levels and trades |
| Order Book | Management of current open orders |
| Position | Overview of current portfolio positions |
| Parameters | Configuration of quoting parameters |
| Trades | History of executed trades |
| Charts | Visualization of market data and performance |

**Web UI Architecture**

```mermaid
flowchart TD
    subgraph Backend
        Engine["Bot Engine\n(tribeca::Engine or analpaper::Engine)"]
        WebSocket["WebSocket Server"]
        DataStreams["Data Streams\nMarket, Orders, Wallet, etc."]
    end
    
    subgraph Frontend
        AngularApp["Angular App"]
        subgraph Components
            Client["Client Component\nsrc/bin/+portfolios/+portfolios.client/Client.ts"]
            Orders["Orders Component\nsrc/bin/+portfolios/+portfolios.client/Orders.ts"]
            Settings["Settings Component\nsrc/bin/+portfolios/+portfolios.client/Settings.ts"]
            Markets["Markets Component"]
            Wallets["Wallets Component"]
        end
        AgGrid["AG-Grid Tables"]
        Charts["Chart Visualizations"]
    end
    
    Engine --> DataStreams
    DataStreams --> WebSocket
    WebSocket --> AngularApp
    AngularApp --> Components
    Components --> AgGrid
    Components --> Charts
```

Sources: [src/bin/+portfolios/+portfolios.client/Client.ts](), [src/bin/+portfolios/+portfolios.client/Orders.ts](), [src/bin/+portfolios/+portfolios.client/Settings.ts](), [src/lib/Krypto.ninja-client/www/css/bootstrap.scss](), [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss]()

## Data Persistence

The system uses SQLite databases to store configuration, order history, and other persistent data. Each currency pair of each exchange uses a separate database file.

### Database Features

- WAL (Write-Ahead Logging) mode for improved performance and reliability
- Storage of quoting parameters for persistent configuration
- Order and trade history for analysis and reporting
- Located at `/var/lib/K/db/K-*.db*` for easy backup and migration

**Database Architecture**

```mermaid
flowchart TD
    KryptoNinja["KryptoNinja Core"] --> SqliteDB["SQLite Databases\n/var/lib/K/db/K-*.db*"]
    
    subgraph DBFiles ["Database Files"]
        ExchangeDB1["K-binance.BTC.USD.db"]
        ExchangeDB2["K-coinbase.ETH.USD.db"]
        ExchangeDB3["K-bitmex.BTC.USD.db"]
    end
    
    SqliteDB --> DBFiles
    
    subgraph StoredData ["Stored Data"]
        QuotingParams["Quoting Parameters"]
        OrderHistory["Order History"]
        TradeHistory["Trade History"]
        Wallets["Wallet Snapshots"]
    end
    
    DBFiles --> StoredData
```

Sources: [README.md:232-245]()

## Cross-Platform Compatibility

K is designed to run on multiple platforms with consistent behavior.

### Supported Platforms

| Platform | Build Architecture | Notes |
|----------|-------------------|-------|
| Linux | x86_64-linux-gnu | Primary target platform |
| ARM Linux | arm-linux-gnueabihf | Raspberry Pi support |
| ARM64 Linux | aarch64-linux-gnu | ARM64 server support |
| macOS | x86_64-apple-darwin23.5 | Apple Silicon support |
| Windows | x86_64-w64-mingw32 | Via MSYS2 |

**Build System**

```mermaid
flowchart TD
    MakeFile["Makefile"] --> BuildTargets["Build Targets"]
    
    subgraph BuildTargets
        All["all: Build all sources"]
        Lib["lib: Build dependencies"]
        IndividualBots["Individual Bot Targets:\ntrading-bot, scaling-bot, etc."]
        Install["install: Install application"]
        Docker["docker: Docker deployment"]
    end
    
    BuildTargets --> Dependencies["Dependencies"]
    
    subgraph Dependencies
        ZLib["zlib"]
        OpenSSL["OpenSSL"]
        Curl["cURL"]
        SQLite["SQLite"]
        JsonLib["JSON library"]
    end
    
    Dependencies --> Platforms["Platform-specific Builds"]
    
    subgraph Platforms
        Linux["Linux Builds"]
        Darwin["macOS Builds"]
        Win32["Windows Builds"]
    end
```

Sources: [Makefile:1-343](), [src/lib/Makefile:1-129]()

## Command-Line Interface

The system provides a comprehensive command-line interface for configuration, control, and monitoring.

### Key Command-Line Arguments

| Argument | Purpose | Example |
|----------|---------|---------|
| --exchange | Set exchange for trading | --exchange COINBASE |
| --currency | Set currency pair for trading | --currency BTC/USD |
| --apikey | Set API key for exchange | --apikey YOUR_API_KEY |
| --secret | Set API secret for exchange | --secret YOUR_API_SECRET |
| --apikeyid | Set API key ID (for certain exchanges) | --apikeyid YOUR_API_KEY_ID |
| --port | Set port for web UI | --port 3000 |
| --database | Set custom database path | --database custom_path.db |

The arguments can be set in a configuration file (e.g., `K.sh`) or passed directly to the executable.

Sources: [etc/K.sh.dist:1-111](), [src/lib/Krypto.ninja-bots.h:313-530]()

## Quoting Protection Mechanisms

The system includes various protections to prevent poor trades in unfavorable market conditions.

### Protection Features

| Feature | Description |
|---------|-------------|
| EWMA Protection | Price protection based on exponential weighted moving averages |
| STDEV Protection | Standard deviation protection against volatility |
| Bollinger Bands | Protection based on Bollinger Band indicators |
| Trend Protection | Protection against adverse market trends |

**Protection Logic Flow**

```mermaid
flowchart TD
    MarketData["Market Data Input"] --> EWMA["EWMA Calculations\nMultiple period lengths"]
    EWMA --> STDEV["Standard Deviation Calculation"]
    STDEV --> BollingerBands["Bollinger Bands Calculation"]
    BollingerBands --> TrendAnalysis["Trend Analysis"]
    TrendAnalysis --> ProtectionDecision["Protection Decision"]
    ProtectionDecision -->|"Protection Triggered"| ModifyQuotes["Modify or Cancel Quotes"]
    ProtectionDecision -->|"No Protection Needed"| NormalQuoting["Normal Quoting Process"]
    
    QuotingParams["Quoting Parameters\nsrc/bin/trading-bot/trading-bot.data.h:87-94"] --> STDEV
    QuotingParams --> BollingerBands
```

Sources: [src/bin/trading-bot/trading-bot.data.h:87-106]()

## Event-Driven Architecture

The system uses an event-driven architecture to handle market data, orders, and user interactions.

### Event Types

| Event Type | Purpose | Origin |
|------------|---------|--------|
| Connectivity | Connection status changes | Exchange gateways |
| Ticker | Market ticker updates | Exchange gateways |
| Wallet | Wallet balance updates | Exchange gateways |
| Levels | Order book updates | Exchange gateways |
| Order | Order status updates | Exchange gateways |
| Trade | Trade execution events | Exchange gateways |
| Timer | Regular interval events | Internal timer |

**Event Flow Architecture**

```mermaid
flowchart TD
    ExchangeAPI["Exchange API"] --> GatewayClasses["Gateway Classes\nsrc/lib/Krypto.ninja-apis.h"]
    GatewayClasses --> EventSystem["Event System\nsrc/lib/Krypto.ninja-data.h"]
    
    subgraph EventSystem
        AsyncEvents["Async Event Handling"]
        TimerEvents["Timer Events"]
        LoopEvents["Event Loop"]
    end
    
    EventSystem --> BotEngines["Bot Engines\ntribeca::Engine or analpaper::Engine"]
    
    subgraph BotEngines
        EventHandlers["Event Handlers\nread() and timer_1s() methods"]
        QuoteGeneration["Quote Generation"]
        OrderManagement["Order Management"]
    end
    
    BotEngines --> GatewayClasses
```

Sources: [src/lib/Krypto.ninja-data.h:125-445](), [src/lib/Krypto.ninja-bots.h:61-150](), [src/bin/trading-bot/trading-bot.main.h:1-31]()

## Additional Features

### Trading Bot Analytics

- Real-time fair value calculation
- EWMA calculations with multiple period lengths
- Trade statistics and performance metrics
- Position targeting and profit calculation

### Safety Features

- Automatic cancellation of aged orders
- Cleaning of completed trades
- Protection against API failures
- Configurable lifetime for orders

### UI Enhancements

- Light and dark themes with automatic switching based on time of day
- Responsive design for different screen sizes
- Real-time data visualization
- Order editing directly from the UI

Sources: [src/lib/Krypto.ninja-client/www/css/bootstrap.scss](), [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss](), [src/lib/Krypto.ninja-client/www/js/Models.ts]()

---

# Page: Supported Exchanges

# Supported Exchanges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [etc/README.md](etc/README.md)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



This page documents the cryptocurrency exchanges supported by the Krypto-trading-bot (K) system, their integration architecture, and configuration requirements. For information about exchange-specific trading features, see [Trading Bots](#4).

## Overview

Krypto-trading-bot connects to various cryptocurrency exchanges through a unified gateway architecture, providing a consistent interface for market data access and order execution regardless of the underlying exchange. The system supports both REST APIs and WebSocket connections for real-time data streaming.

```mermaid
flowchart TD
    subgraph "K Trading Bot"
        BE["Bot Engine"]
        GWF["Gateway Factory (Gw)"]
        GI["Gateway Interface (GwExchange)"]
    end
    
    subgraph "Exchange Implementations"
        CB["GwCoinbase"]
        BN["GwBinance"]
        BX["GwBitmex"]
        OT["Other Exchange Gateways"]
    end
    
    subgraph "External Exchanges"
        CBAPI["Coinbase API"]
        BNAPI["Binance API"]
        BXAPI["BitMEX API"]
        OTAPI["Other Exchange APIs"]
    end
    
    BE --> GWF
    GWF --> GI
    GI --> CB & BN & BX & OT
    CB --> CBAPI
    BN --> BNAPI
    BX --> BXAPI
    OT --> OTAPI
```

Sources: [src/lib/Krypto.ninja-apis.h:209-663](), [README.md:64-70]()

## Exchange Architecture

The exchange gateway architecture in Krypto-trading-bot is designed to abstract away exchange-specific details while providing a uniform interface for market data access and order execution.

### Gateway Class Hierarchy

```mermaid
classDiagram
    class GwExchangeData {
        +data(DataEvent)
        +place(Order)
        +replace(Order)
        +cancel(Order)
        +balance()
        #async_wallet()
        #sync_wallet()
        #online(Connectivity)
    }

    class GwExchange {
        +string exchange, apikey, secret, apikeyid
        +string base, quote, symbol
        +handshakes(nocache: bool)
        +handshake(nocache: bool)
        +end()
        +report(Report notes, nocache: bool)
        +latency(function)
        +pairs()
        +web(orders: bool)
    }

    class Gw {
        +static new_Gw(exchange: string)
    }

    class GwApiWs {
        +ask_for_data(tick: unsigned int)
        +wait_for_data(loop: Loop*)
        #subscribe()
        #consume(json)
    }

    GwExchangeData <|-- GwExchange
    GwExchange <|-- Gw
    Gw <|-- GwApiWs
    GwApiWs <|-- GwBinance
    GwApiWs <|-- GwCoinbase
    GwApiWs <|-- GwBitmex

    class GwBinance {
        +GwBinance()
        #handshakes()
        #handshake()
        #pairs()
        #subscribe()
        #consume(json)
    }

    class GwCoinbase {
        +GwCoinbase()
        #handshakes()
        #handshake()
        #pairs()
        #subscribe()
        #consume(json)
    }

    class GwBitmex {
        +GwBitmex()
        #handshakes()
        #handshake()
        #pairs()
        #subscribe()
        #consume(json)
    }
```

Sources: [src/lib/Krypto.ninja-apis.h:209-504]()

### Data Communication Flow

The bot exchanges data with cryptocurrency exchanges using a combination of REST API calls and WebSocket connections. The following diagram illustrates this communication flow:

```mermaid
sequenceDiagram
    participant Bot as Bot Engine
    participant GW as Gateway (GwExchange)
    participant Exchange as Exchange API

    Bot->>GW: Initialize with credentials
    GW->>Exchange: Handshake request
    Exchange->>GW: Exchange capabilities, limits
    GW->>Bot: Exchange details (tickSize, minSize, etc.)
    
    Note over Bot,Exchange: Connection established

    loop Data Streaming
        Exchange->>GW: Market data via WebSocket
        GW->>Bot: Processed market data
        Bot->>GW: Order request
        GW->>Exchange: REST/WebSocket order command
        Exchange->>GW: Order confirmation
        GW->>Bot: Order status update
    end
    
    Bot->>GW: end()
    GW->>Exchange: Close connection
```

Sources: [src/lib/Krypto.ninja-apis.h:242-308](), [src/lib/Krypto.ninja-apis.h:505-575]()

## Supported Exchange List

The Krypto-trading-bot currently supports the following exchanges:

| Exchange | Status | API Type | WebSocket Support | Notes |
|----------|--------|----------|-------------------|-------|
| **Coinbase** | Maintained | REST + 2 WebSockets | Yes | Advanced Trade API |
| **Binance** | Maintained | REST + 1 WebSocket | Yes | Global exchange |
| **Binance.US** | Maintained | REST + 1 WebSocket | Yes | US version |
| **BitMEX** | Maintained | REST + 1 WebSocket | Yes | |
| **Kraken** | Development | REST + 2 WebSockets | Yes | |
| **KuCoin** | Development | REST + 1 WebSocket | Yes | |
| **Bitfinex** | Development | REST + 1 WebSocket | Yes | Spot trading |
| **Ethfinex** | Development | REST + 1 WebSocket | Yes | |
| **Gate.io** | Development | REST + 1 WebSocket | Yes | |
| **HitBTC** | Development | REST + 1 WebSocket | Yes | |
| **Bequant** | Development | REST + 1 WebSocket | Yes | |
| **Poloniex** | Development | REST + 1 WebSocket | Yes | |

Sources: [README.md:68](), [etc/K.sh.dist:47-60]()

## Exchange-Specific Implementations

Each exchange has its own implementation that inherits from the gateway base classes. Here's a closer look at the Binance implementation as an example:

```mermaid
flowchart TD
    subgraph "Binance Implementation"
        direction TB
        GB["GwBinance Class"]
        HND["handshake() method"]
        HNDS["handshakes() method"]
        SUB["subscribe() method"]
        CONS["consume(json) method"]
        
        GB --> HND
        GB --> HNDS
        GB --> SUB
        GB --> CONS
    end
    
    subgraph "Exchange"
        direction TB
        API["Binance API"]
        REST["REST Endpoints"]
        WS["WebSocket Stream"]
        
        API --> REST
        API --> WS
    end
    
    HND -->|"Gets symbol details"| REST
    HNDS -->|"Gets all tradable pairs"| REST
    SUB -->|"Subscribes to data streams"| WS
    WS -->|"Pushes data"| CONS
```

Sources: [src/lib/Krypto.ninja-apis.h:664-703]()

## Configuration Requirements

Each exchange requires specific configuration parameters to establish a connection:

### Common Requirements
- **Exchange name**: Identifier for the exchange (e.g., "COINBASE", "BINANCE")
- **Currency pair**: Trading pair in format "BASE/QUOTE" (e.g., "BTC/USD")
- **API Key**: Authentication key provided by the exchange
- **API Secret**: Authentication secret provided by the exchange

### Exchange-Specific Requirements
- **Coinbase** and **KuCoin**: Require an additional `API_KEY_ID` parameter
- **Other exchanges**: Only require the common parameters

Example configuration in `K.sh`:

```bash
API_EXCHANGE="COINBASE"
API_CURRENCY="BTC/USD"
API_KEY="your_api_key"
API_SECRET="your_api_secret"
API_KEY_ID="your_api_key_id"  # Only for Coinbase and KuCoin
```

Sources: [etc/K.sh.dist:44-91]()

## Exchange Features and Capabilities

Different exchanges support different features and have various limitations:

### Data Available from Exchanges
- Market data (order book levels)
- Wallet balances
- Trade executions
- Order status updates

### Order Types
Most exchanges support:
- Limit orders
- Market orders (where available)
- Order cancellation and modification

### Exchange-Specific Limitations
- **Tick Size**: Minimum price increment (varies by exchange and currency pair)
- **Min Size**: Minimum order size (varies by exchange and currency pair)
- **Min Value**: Minimum order value in quote currency (varies by exchange)
- **Fees**: Maker and taker fees (varies by exchange)

The bot automatically adapts to these limitations during the handshake process with each exchange.

Sources: [src/lib/Krypto.ninja-apis.h:360-402](), [src/lib/Krypto.ninja-apis.h:408-423]()

## Using the Exchange List Command

To see all available currency pairs for a specific exchange, use the `--list` command-line argument:

```bash
./K.sh --exchange BINANCE --list
```

This will display all tradable currency pairs available on the specified exchange.

Sources: [README.md:66](), [Makefile:95-100]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [etc/README.md](etc/README.md)
- [src/bin/+portfolios/+portfolios.main.h](src/bin/+portfolios/+portfolios.main.h)
- [src/bin/scaling-bot/scaling-bot.data.h](src/bin/scaling-bot/scaling-bot.data.h)
- [src/bin/scaling-bot/scaling-bot.main.h](src/bin/scaling-bot/scaling-bot.main.h)
- [src/bin/stable--bot/stable--bot.data.h](src/bin/stable--bot/stable--bot.data.h)
- [src/bin/stable--bot/stable--bot.main.h](src/bin/stable--bot/stable--bot.main.h)
- [src/bin/trading-bot/trading-bot.data.h](src/bin/trading-bot/trading-bot.data.h)
- [src/bin/trading-bot/trading-bot.main.h](src/bin/trading-bot/trading-bot.main.h)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-client/www/js/Models.ts](src/lib/Krypto.ninja-client/www/js/Models.ts)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



This document provides a comprehensive overview of the Krypto-trading-bot (K) system architecture, including its core components, their interactions, and implementation details. It serves as a technical reference for understanding how the system is structured and how the various parts fit together.

For information about building and installing the system, see [Building and Installation](#3).

## System Architecture Overview

The Krypto-trading-bot system is architected as a modular application with four primary subsystems that work together to provide cryptocurrency trading functionality.

```mermaid
graph TB
    subgraph "Core Framework"
        CoreLibs["Core Libraries\nKrypto.ninja-*.h"]
        KryptoNinja["KryptoNinja\nBase Class"]
        BuildSystem["Build System\nMakefile"]
    end

    subgraph "Exchange Gateways"
        GwBase["Gateway Base Classes\nGwExchangeData\nGwExchange\nGw"]
        GwImplementations["Exchange Implementations\nGwBinance, GwCoinbase, etc."]
        Communication["Communication Classes\nGwApiWs, GwApiWsWs, GwApiWsFix"]
    end

    subgraph "Trading Bots"
        TradingBot["TradingBot\nComplex Market Making"]
        ScalingBot["ScalingBot\nIncremental Scaling"]
        StableBot["StableBot\nFixed Price Trading"]
        Portfolios["Portfolios\nPortfolio Management"]
        Engine["Engine Classes\ntribeca::Engine\nanalpaper::Engine"]
    end

    subgraph "Web Client"
        ClientUI["Angular UI Components"]
        WebSocket["WebSocket Communication"]
        ClientLogic["Client Logic & State Management"]
    end

    CoreLibs --> KryptoNinja
    KryptoNinja --> TradingBot
    KryptoNinja --> ScalingBot
    KryptoNinja --> StableBot
    KryptoNinja --> Portfolios
    BuildSystem --> CoreLibs

    GwBase --> GwImplementations
    Communication --> GwImplementations
    
    TradingBot --> Engine
    ScalingBot --> Engine
    StableBot --> Engine
    Portfolios --> Engine
    
    GwImplementations --> Engine
    Engine --> WebSocket
    WebSocket --> ClientLogic
    ClientLogic --> ClientUI
```

Sources: [src/lib/Krypto.ninja-bots.h](), [src/lib/Krypto.ninja-apis.h](), [src/bin/trading-bot/trading-bot.main.h](), [src/bin/scaling-bot/scaling-bot.main.h](), [src/bin/stable--bot/stable--bot.main.h](), [src/bin/+portfolios/+portfolios.main.h]()

The system consists of:

1. **Core Framework**: Provides foundational classes and utilities used by all other components
2. **Exchange Gateways**: Abstract interfaces to cryptocurrency exchanges that handle communication and data conversion
3. **Trading Bots**: Different bot implementations that implement various trading strategies
4. **Web Client**: User interface for monitoring and controlling the trading bots

## Core Framework Architecture

The Core Framework provides the foundation for the entire system and consists of several key components:

```mermaid
classDiagram
    class KryptoNinja {
        +display: Terminal
        +events: EventHandlers
        +arguments: ArgumentHandlers
        +arg<T>(name: string): T
        +log(prefix, reason, highlight)
        +warn(prefix, reason, ratelimit)
    }
    
    class Terminal {
        +display: DisplayConfig
        +repaint(spin: bool)
        +log(prefix, reason, highlight)
        +warn(prefix, reason, ratelimit)
        +beep()
    }
    
    class Ending {
        +ending(QuitEvent)
    }
    
    class Option {
        +arguments: ArgumentOptions
        +arg<T>(name: string): T
        +optional_setup(argc, argv, proactive, blackhole, unmounted)
    }
    
    class Rollout {
        +changelog(): string
    }
    
    Rollout <|-- Ending
    Terminal <|-- Option
    Option <|-- KryptoNinja
    Ending <|-- KryptoNinja
```

Sources: [src/lib/Krypto.ninja-bots.h:4-150]()

The core of the framework is the `KryptoNinja` class, which all bot implementations inherit from. It provides common functionality like:

- Command-line argument parsing via the `Option` class
- Terminal UI capabilities via the `Terminal` class
- Application lifecycle management via the `Ending` class
- Logging and warning functions
- Event handling for exchange data

### Key Framework Components

1. **KryptoNinja**: The base class that all bot implementations inherit from
2. **Terminal**: Handles terminal display and user interaction
3. **Option**: Manages command-line arguments and configuration
4. **Ending**: Manages application lifecycle and graceful shutdown
5. **Rollout**: Provides version information and changelog functionality

## Bot Implementation Architecture

The system includes multiple bot implementations, each designed for different trading strategies. All bots inherit from the `KryptoNinja` base class and use an "Engine" class to implement their specific trading logic.

```mermaid
classDiagram
    KryptoNinja <|-- TradingBot
    KryptoNinja <|-- ScalingBot
    KryptoNinja <|-- StableBot
    KryptoNinja <|-- Portfolios
    
    TradingBot *-- "tribeca::Engine"
    ScalingBot *-- "analpaper::Engine"
    StableBot *-- "analpaper::Engine"
    Portfolios *-- "analpaper::Engine"
    
    class KryptoNinja {
        +display: Terminal
        +events: EventHandlers
        +arguments: ArgumentHandlers
    }
    
    class TradingBot {
        +engine: tribeca::Engine
        +terminal(): string
    }
    
    class ScalingBot {
        +engine: analpaper::Engine
        +terminal(): string
    }
    
    class StableBot {
        +engine: analpaper::Engine
    }
    
    class Portfolios {
        +engine: analpaper::Engine
        +terminal(): string
    }
    
    class "tribeca::Engine" {
        +broker: Broker
        +levels: MarketLevels
        +wallet: Wallets
        +orders: Orders
        +read(Connectivity)
        +read(Wallet)
        +read(Levels)
        +read(Order)
        +timer_1s(tick)
    }
    
    class "analpaper::Engine" {
        +broker: Broker
        +levels: MarketLevels
        +wallet: Wallets
        +orders: Orders
        +read(Connectivity)
        +read(Wallet)
        +read(Levels)
        +read(Order)
        +timer_1s(tick)
    }
```

Sources: [src/bin/trading-bot/trading-bot.main.h](), [src/bin/scaling-bot/scaling-bot.main.h](), [src/bin/stable--bot/stable--bot.main.h](), [src/bin/+portfolios/+portfolios.main.h]()

### Trading Bot Types

1. **TradingBot**: Implements complex market making strategies using the `tribeca::Engine`
2. **ScalingBot**: Implements incremental position scaling using the `analpaper::Engine`
3. **StableBot**: Implements fixed price trading using the `analpaper::Engine`
4. **Portfolios**: Implements portfolio management using the `analpaper::Engine`

Each bot type handles specific trading scenarios:

- **TradingBot**: The most sophisticated bot with complex market making capabilities, position management, and various quoting parameters.
- **ScalingBot**: Focused on gradually scaling into and out of positions as prices change.
- **StableBot**: Maintains fixed buy and sell prices regardless of market conditions.
- **Portfolios**: Provides an overview of balances across currencies and markets.

### Engine Components

Each bot uses an Engine class, which contains:

| Component | Description |
|-----------|-------------|
| MarketLevels | Processes and stores market data (order book) |
| Wallets | Manages wallet balances and position information |
| Orders | Handles order creation, tracking, and management |
| Broker | Coordinates order placement and manages trading state |
| QuoteCalculator | Calculates optimal order quotes based on strategy |

Sources: [src/bin/trading-bot/trading-bot.data.h](), [src/bin/scaling-bot/scaling-bot.data.h](), [src/bin/stable--bot/stable--bot.data.h]()

## Exchange Gateway Architecture

The Exchange Gateway subsystem provides a unified interface to interact with different cryptocurrency exchanges. It follows a hierarchical class structure that allows for exchange-specific implementations while sharing common functionality.

```mermaid
classDiagram
    GwExchangeData <|-- GwExchange
    GwExchange <|-- Gw
    Gw <|-- GwApiWs
    GwApiWs <|-- GwBinance
    GwApiWs <|-- GwCoinbase
    GwApiWs <|-- GwBitmex
    GwApiWs <|-- GwApiWsWs
    GwApiWs <|-- GwApiWsFix
    
    class GwExchangeData {
        +data(DataEvent)
        +place(Order)
        +replace(Order)
        +cancel(Order)
        +balance()
        #async_wallet()
        #sync_wallet()
        #online(Connectivity)
    }

    class GwExchange {
        +exchange, apikey, secret, apikeyid
        +base, quote, symbol
        +handshakes(nocache: bool)
        +handshake(nocache: bool)
        +end()
        +report(Report notes, nocache: bool)
        +latency(function)
        +pairs()
    }

    class Gw {
        +static new_Gw(exchange: string)
    }

    class GwApiWs {
        +ask_for_data(tick: unsigned int)
        +wait_for_data(loop: Loop*)
        #subscribe()
        #consume(json)
    }
    
    class GwApiWsWs {
        +beam(string)
        #twin(string): string
    }
    
    class GwApiWsFix {
        +beam(string, string)
        #logon(): string
    }

    class GwBinance {
        #handshakes()
        #handshake()
        #pairs()
        #subscribe()
        #consume(json)
    }
```

Sources: [src/lib/Krypto.ninja-apis.h:209-664]()

### Gateway Class Hierarchy

1. **GwExchangeData**: Base class that defines the interface for exchange data operations
2. **GwExchange**: Adds exchange-specific properties and common functionality
3. **Gw**: Factory class for creating concrete gateway implementations
4. **GwApiWs**: Provides WebSocket communication capabilities
5. **GwApiWsWs**: For exchanges requiring dual WebSocket connections
6. **GwApiWsFix**: For exchanges using the FIX protocol
7. **Exchange-specific implementations**: (GwBinance, GwCoinbase, etc.) that handle the details of each exchange's API

### Exchange Communication

The gateways use different communication mechanisms depending on the exchange:

- **WebSocket**: Primary communication channel for real-time market data and order updates
- **REST API**: Used for account information, placing orders, and other non-streaming operations
- **FIX Protocol**: Used by some exchanges for order management

## Data Flow Architecture

The data flow in the system follows a clear path from the exchange to the user interface and back. This section describes the main data flow patterns.

```mermaid
sequenceDiagram
    participant Exchange
    participant Gateway as "GwExchange"
    participant Engine as "Engine (tribeca/analpaper)"
    participant Bot as "Bot (Trading/Scaling/etc.)"
    participant WebClient as "Web Client"
    participant User
    
    Exchange->>Gateway: Market data (Levels)
    Gateway->>Engine: read(Levels)
    Engine->>Engine: Process market data
    Engine->>Engine: Calculate fair value
    
    Exchange->>Gateway: Wallet updates
    Gateway->>Engine: read(Wallet)
    Engine->>Engine: Update position calculations
    
    Engine->>Engine: Calculate quotes
    Engine->>Gateway: place/replace/cancel orders
    Gateway->>Exchange: API calls
    Exchange->>Gateway: Order confirmations
    Gateway->>Engine: read(Order)
    
    Engine->>Bot: Update state
    Bot->>WebClient: WebSocket updates
    WebClient->>User: UI updates
    
    User->>WebClient: User actions
    WebClient->>Bot: WebSocket commands
    Bot->>Engine: Process commands
    Engine->>Gateway: Execute commands
```

Sources: [src/lib/Krypto.ninja-apis.h](), [src/bin/trading-bot/trading-bot.data.h](), [src/bin/scaling-bot/scaling-bot.data.h]()

### Key Data Flows

1. **Market Data Flow**:
   - Exchange sends market data to Gateway
   - Gateway forwards data to Engine via `read(Levels)`
   - Engine processes data and calculates fair value
   - Engine updates state and sends to Web Client

2. **Order Flow**:
   - Engine calculates optimal quotes
   - Engine sends orders to Gateway
   - Gateway places orders with Exchange
   - Exchange confirms orders
   - Gateway forwards confirmations to Engine
   - Engine updates order state

3. **Wallet Flow**:
   - Exchange sends wallet updates to Gateway
   - Gateway forwards updates to Engine via `read(Wallet)`
   - Engine updates position calculations and safety limits

4. **User Command Flow**:
   - User interacts with Web Client
   - Web Client sends commands to Bot
   - Bot forwards commands to Engine
   - Engine processes commands and updates state

## Data Structures

The system uses several core data structures to represent market data, orders, and other trading concepts.

```mermaid
classDiagram
    class Level {
        +price: Price
        +size: Amount
    }
    
    class Levels {
        +bids: vector<Level>
        +asks: vector<Level>
        +static reduce(max, levels): Levels
        +static update(side, price, size, levels)
    }
    
    class Order {
        +symbol: string
        +orderId: string
        +exchangeId: string
        +side: Side
        +price: Price
        +quantity: Amount
        +time: Clock
        +isPong: bool
        +status: Status
        +qtyFilled: Amount
        +type: OrderType
        +timeInForce: TimeInForce
        +static update(raw, order): Order*
        +static replace(price, isPong, order): bool
        +static cancel(order): bool
    }
    
    class Wallet {
        +amount: Amount
        +held: Amount
        +currency: string
        +total: Amount
        +value: Amount
        +profit: double
    }
    
    class Trade {
        +side: Side
        +price: Price
        +quantity: Amount
        +time: Clock
    }
```

Sources: [src/lib/Krypto.ninja-apis.h:11-196]()

### Key Data Structures

1. **Level**: Represents a price level in the order book with price and size
2. **Levels**: Contains arrays of bid and ask levels that make up the order book
3. **Order**: Represents an order in the system with all relevant properties
4. **Wallet**: Represents balance information for a specific currency
5. **Trade**: Represents a trade that has occurred on the exchange

## Web Client Architecture

The Web Client is implemented as an Angular application that communicates with the server via WebSocket. It provides a user interface for monitoring and controlling the trading bots.

```mermaid
classDiagram
    class WebSocketService {
        -socket: WebSocket
        +connect()
        +send(data)
        +subscribe(topic, callback)
    }
    
    class Models {
        +Topics
        +Market
        +MarketStats
        +Order
        +Trade
        +Wallet
        +QuotingParams
    }
    
    class KComponent {
        +subscriber: WebSocketService
    }
    
    class ClientComponent {
        +orders: Order[]
        +trades: Trade[]
        +market: Market
        +wallet: Wallet
        +submitOrder()
        +cancelOrder()
    }
    
    WebSocketService --> Models
    KComponent *-- WebSocketService
    KComponent <|-- ClientComponent
```

Sources: [src/lib/Krypto.ninja-client/www/js/Models.ts]()

### Web Client Components

1. **WebSocketService**: Handles WebSocket communication with the server
2. **Models**: Data models that match the server-side structures
3. **KComponent**: Base component that provides WebSocket subscription functionality
4. **ClientComponent**: Main component that displays trading information and controls

### Client-Server Communication

The Web Client communicates with the server using a WebSocket connection. Messages are sent using a topic-based system, where each topic corresponds to a specific type of data:

| Topic | Description |
|-------|-------------|
| FairValue | Current calculated fair value |
| Connectivity | Connection status |
| MarketData | Order book data |
| OrderStatusReports | Order status updates |
| Position | Current position information |
| Trades | Trade history |
| QuoteStatus | Status of quotes |

## SQLite Database Architecture

The system uses SQLite for persistent storage of trading data, configuration, and history. Each currency pair of each exchange uses a different database file.

```mermaid
graph TD
    DB["SQLite Databases\n/var/lib/K/db/K-*.db*"]
    
    subgraph "Database Tables"
        Config["Configuration Table\nStores QuotingParams"]
        Orders["Orders Table\nStores order history"]
        Trades["Trades Table\nStores completed trades"]
        Stats["Statistics Table\nStores performance metrics"]
    end
    
    Engine --> DB
    DB --> Config
    DB --> Orders
    DB --> Trades
    DB --> Stats
```

Sources: [README.md:232-246]()

Key database characteristics:

1. Each currency pair of each exchange uses a separate database file
2. Files are stored at `/var/lib/K/db/K-*.db*`
3. WAL (Write-Ahead Logging) mode is enabled for better performance
4. In-memory databases can be used with the `--database=:memory:` option
5. Even with in-memory databases, quoting parameters are loaded from and saved to the file database

## Build System

The build system uses a Makefile to compile the application and its dependencies.

```mermaid
graph TD
    Make["Makefile"]
    
    subgraph "Build Targets"
        All["all/K: Build all sources"]
        Lib["lib: Build libraries"]
        Source["src: Build source files"]
        Clean["clean: Remove build files"]
        Check["check: Verify dependency versions"]
        Test["test: Run tests"]
    end
    
    subgraph "Dependencies"
        Zlib["zlib"]
        SSL["OpenSSL"]
        Curl["cURL"]
        SQLite["SQLite"]
        JSON["nlohmann/json"]
        UV["libuv (Windows/macOS)"]
    end
    
    Make --> All
    Make --> Lib
    Make --> Source
    Make --> Clean
    Make --> Check
    Make --> Test
    
    Lib --> Zlib
    Lib --> SSL
    Lib --> Curl
    Lib --> SQLite
    Lib --> JSON
    Lib --> UV
```

Sources: [Makefile](), [src/lib/Makefile]()

Key build system features:

1. Main build targets:
   - `all`, `K`: Build all sources
   - `lib`: Build dependencies
   - `src`: Build source files
   - `clean`: Remove build files
   - `test`: Run tests
   - `install`: Install the application

2. Cross-platform support for:
   - Linux (x86_64, ARM, AArch64)
   - macOS
   - Windows (via MinGW)

3. Dependencies built from source:
   - zlib
   - OpenSSL
   - cURL
   - SQLite
   - nlohmann/json
   - libuv (for Windows and macOS)

## Conclusion

The Krypto-trading-bot architecture provides a flexible framework for implementing various cryptocurrency trading strategies. Its modular design allows for adding new exchange integrations and bot implementations while reusing common components.

Key architectural strengths:

1. **Modularity**: Clear separation between bot logic, exchange communication, and user interface
2. **Extensibility**: Easy to add new exchange integrations and bot implementations
3. **Cross-platform**: Runs on Linux, macOS, and Windows
4. **Persistence**: SQLite databases provide reliable storage with good performance
5. **Real-time**: WebSocket communication enables real-time market data and order updates

For further details on specific components, refer to the other sections of this documentation.

---

# Page: Bot Architecture

# Bot Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/+portfolios/+portfolios.client/Client.ts](src/bin/+portfolios/+portfolios.client/Client.ts)
- [src/bin/+portfolios/+portfolios.client/Orders.ts](src/bin/+portfolios/+portfolios.client/Orders.ts)
- [src/bin/+portfolios/+portfolios.client/Settings.ts](src/bin/+portfolios/+portfolios.client/Settings.ts)
- [src/bin/+portfolios/+portfolios.data.h](src/bin/+portfolios/+portfolios.data.h)
- [src/bin/+portfolios/+portfolios.main.h](src/bin/+portfolios/+portfolios.main.h)
- [src/bin/scaling-bot/scaling-bot.data.h](src/bin/scaling-bot/scaling-bot.data.h)
- [src/bin/scaling-bot/scaling-bot.main.h](src/bin/scaling-bot/scaling-bot.main.h)
- [src/bin/stable--bot/stable--bot.data.h](src/bin/stable--bot/stable--bot.data.h)
- [src/bin/stable--bot/stable--bot.main.h](src/bin/stable--bot/stable--bot.main.h)
- [src/bin/trading-bot/trading-bot.data.h](src/bin/trading-bot/trading-bot.data.h)
- [src/bin/trading-bot/trading-bot.main.h](src/bin/trading-bot/trading-bot.main.h)
- [src/bin/trading-bot/trading-bot.test.h](src/bin/trading-bot/trading-bot.test.h)
- [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss](src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss)
- [src/lib/Krypto.ninja-client/www/css/bootstrap.scss](src/lib/Krypto.ninja-client/www/css/bootstrap.scss)
- [src/lib/Krypto.ninja-client/www/js/Models.ts](src/lib/Krypto.ninja-client/www/js/Models.ts)

</details>



This document provides a detailed explanation of the internal architecture of the different bot implementations in the Krypto-trading-bot framework. It covers the core components, class hierarchy, and data flow within the bot system. For information about exchange gateways, see [Gateway Architecture](#2.2).

## Overview

The Krypto-trading-bot framework consists of multiple bot implementations built on a common foundation. Each bot is designed for specific trading strategies:

1. **TradingBot**: Complex market making with multiple strategy options
2. **ScalingBot**: Incremental position scaling based on price movements
3. **StableBot**: Fixed price trading with constant bid/ask prices
4. **Portfolios**: Portfolio management and monitoring across currencies

Each bot implementation follows a similar architecture pattern while implementing different trading logic.

## Core Architecture

The bot architecture is built around a central inheritance structure with `KryptoNinja` as the base class. Each bot variant extends this base class and contains its own `Engine` instance to implement specific trading strategies.

### Bot Inheritance Hierarchy

```mermaid
classDiagram
    class KryptoNinja {
        +display()
        +events()
        +arguments()
    }
    
    KryptoNinja <|-- TradingBot
    KryptoNinja <|-- ScalingBot
    KryptoNinja <|-- StableBot
    KryptoNinja <|-- Portfolios
    
    class TradingBot {
        +tribeca::Engine engine
    }
    
    class ScalingBot {
        +analpaper::Engine engine
    }
    
    class StableBot {
        +analpaper::Engine engine
    }
    
    class Portfolios {
        +analpaper::Engine engine
    }
    
    TradingBot --> "1" tribeca::Engine
    ScalingBot --> "1" analpaper::Engine
    StableBot --> "1" analpaper::Engine
    Portfolios --> "1" analpaper::Engine
```

Sources: [src/bin/trading-bot/trading-bot.main.h:1-30](), [src/bin/scaling-bot/scaling-bot.main.h:1-99](), [src/bin/stable--bot/stable--bot.main.h:1-44](), [src/bin/+portfolios/+portfolios.main.h:1-20]()

Each bot implementation follows a similar pattern:
1. Extends `KryptoNinja` base class
2. Creates an appropriate `Engine` instance (either `tribeca::Engine` or `analpaper::Engine`)
3. Configures event handlers to pass exchange data to the engine
4. Defines and validates command-line arguments

For example, the `TradingBot` implementation:

```
class TradingBot: public KryptoNinja {
  public:
    tribeca::Engine engine;
  public:
    TradingBot()
      : engine(*this)
    {
      display   = { terminal };
      events    = {
        [&](const Connectivity &rawdata) { engine.read(rawdata);  },
        [&](const Wallet       &rawdata) { engine.read(rawdata);  },
        [&](const Levels       &rawdata) { engine.read(rawdata);  },
        [&](const Order        &rawdata) { engine.read(rawdata);  },
        [&](const Trade        &rawdata) { engine.read(rawdata);  },
        [&](const unsigned int &tick   ) { engine.timer_1s(tick); },
        [&](                           ) { engine.quit();         }
      };
      // ... argument definitions
    };
};
```

## Engine Architecture

The engines are the core components that implement the specific trading strategies. There are two main engine implementations:

1. **tribeca::Engine**: Used by TradingBot for complex market making
2. **analpaper::Engine**: Used by ScalingBot, StableBot, and Portfolios with strategy-specific variations

### Engine Components

```mermaid
classDiagram
    class Engine {
        -read(Connectivity)
        -read(Wallet)
        -read(Levels)
        -read(Order)
        -timer_1s(unsigned int)
        -quit()
    }
    
    class MarketLevels {
        +fairValue: Price
        +read_from_gw(Levels)
        +ready()
    }
    
    class Orders {
        +read_from_gw(Order)
        +working(bool)
        +resetFilters()
    }
    
    class Wallets {
        +base: Wallet
        +quote: Wallet
        +read_from_gw(Wallet)
        +ready()
    }
    
    class Broker {
        +calcQuotes()
        +ready()
        +quit()
    }
    
    class AntonioCalculon {
        +calcQuotes()
        +calcRawQuotes()
        +applyQuotingParameters()
    }
    
    Engine --> "1" MarketLevels
    Engine --> "1" Orders
    Engine --> "1" Wallets
    Engine --> "1" Broker
    Broker --> "1" AntonioCalculon
```

Sources: [src/bin/trading-bot/trading-bot.data.h:587-632](), [src/bin/scaling-bot/scaling-bot.data.h:587-632](), [src/bin/stable--bot/stable--bot.data.h:327-368]()

The engine architecture consists of several key components:

1. **MarketLevels**: Tracks market data including order book levels and calculates fair value
2. **Orders**: Manages open orders and handles order updates from the exchange
3. **Wallets**: Tracks wallet balances for base and quote currencies
4. **Broker**: Coordinates trading activities, including quote calculation and order placement
5. **AntonioCalculon** (in ScalingBot/StableBot): Calculates quotes based on market data and quotation parameters

### Engine Data Flow

```mermaid
sequenceDiagram
    participant Exchange
    participant KryptoNinja as KryptoNinja
    participant Engine as Engine
    participant MarketLevels as MarketLevels
    participant Wallets as Wallets
    participant Orders as Orders
    participant Broker as Broker
    participant AntonioCalculon as AntonioCalculon
    
    Exchange->>KryptoNinja: Market data
    KryptoNinja->>Engine: read(Levels)
    Engine->>MarketLevels: read_from_gw(Levels)
    MarketLevels->>MarketLevels: filter()
    MarketLevels->>MarketLevels: calcFairValue()
    
    Exchange->>KryptoNinja: Wallet updates
    KryptoNinja->>Engine: read(Wallet)
    Engine->>Wallets: read_from_gw(Wallet)
    
    Engine->>Broker: calcQuotes()
    Broker->>AntonioCalculon: calcQuotes()
    AntonioCalculon->>AntonioCalculon: calcRawQuotes()
    AntonioCalculon->>AntonioCalculon: applyQuotingParameters()
    AntonioCalculon-->>Broker: Quotes
    
    Broker->>KryptoNinja: place(Order)
    KryptoNinja->>Exchange: Place order
    
    Exchange->>KryptoNinja: Order updates
    KryptoNinja->>Engine: read(Order)
    Engine->>Orders: read_from_gw(Order)
    
    KryptoNinja->>Engine: timer_1s(tick)
    Engine->>MarketLevels: timer_1s()
    Engine->>Broker: timer_1s()
```

Sources: [src/bin/scaling-bot/scaling-bot.data.h:587-632](), [src/bin/scaling-bot/scaling-bot.data.h:426-586](), [src/bin/stable--bot/stable--bot.data.h:235-324]()

The data flow in the engine is event-driven:

1. Exchange data (market data, wallet updates, order updates) is received by the `KryptoNinja` class
2. `KryptoNinja` passes the data to the `Engine` through the `read()` methods
3. `Engine` distributes the data to the appropriate components:
   - Market data to `MarketLevels`
   - Wallet updates to `Wallets`
   - Order updates to `Orders`
4. When appropriate conditions are met, `Broker` calculates quotes using `AntonioCalculon`
5. `Broker` places orders through `KryptoNinja`
6. Periodic processing is triggered by timer events

## Bot Implementations

### TradingBot

TradingBot implements complex market making strategies using the `tribeca::Engine`. It offers extensive configuration options through various quoting parameters.

#### Key Features

- Multiple quoting modes (Top, Mid, Join, etc.)
- Safety mechanisms (PingPong, Boomerang, AK47)
- Position management based on target positions
- EWMA-based fair value calculations
- Advanced market analysis using statistical metrics (EWMA, STDEV)

```mermaid
flowchart TD
    subgraph TradingBot ["TradingBot Components"]
        tribecaEngine["tribeca::Engine"]
        QuotingParams["QuotingParams"]
        MarketStats["MarketStats"]
        FairLevelsPrice["FairLevelsPrice"]
        Ewma["Ewma"]
        Stdevs["Stdevs"]
        tribecaOrders["Orders"]
        tribecaMarketLevels["MarketLevels"]
    end
    
    tribecaEngine --> QuotingParams
    tribecaEngine --> tribecaMarketLevels
    tribecaEngine --> tribecaOrders
    tribecaMarketLevels --> MarketStats
    tribecaMarketLevels --> FairLevelsPrice
    MarketStats --> Ewma
    MarketStats --> Stdevs
```

Sources: [src/bin/trading-bot/trading-bot.data.h:45-230](), [src/bin/trading-bot/trading-bot.data.h:334-502](), [src/bin/trading-bot/trading-bot.data.h:523-648]()

### ScalingBot

ScalingBot implements a simpler strategy focused on incremental position scaling based on price movements. It places orders (pings) and complementary orders (pongs) as prices move.

#### Key Features

- Places ping orders at configurable distances from fair value
- Places pong orders when ping orders are filled
- Optional position scaling based on price deviations
- Supports scalation limits to prevent excessive position buildup
- Simple fair value calculation based on midpoint of bid/ask spread

```mermaid
flowchart TD
    subgraph ScalingBot ["ScalingBot Components"]
        analypaperEngine["analpaper::Engine"]
        Deviation["Deviation"]
        Pongs["Pongs"]
        scalingOrders["Orders"]
        scalingMarketLevels["MarketLevels"]
        AntonioCalculon["AntonioCalculon"]
    end
    
    analypaperEngine --> scalingMarketLevels
    analypaperEngine --> scalingOrders
    scalingMarketLevels --> Deviation
    scalingOrders --> Pongs
    analypaperEngine --> AntonioCalculon
```

Sources: [src/bin/scaling-bot/scaling-bot.data.h:5-95](), [src/bin/scaling-bot/scaling-bot.data.h:139-197](), [src/bin/scaling-bot/scaling-bot.data.h:229-388]()

### StableBot

StableBot implements a fixed-price trading strategy, placing orders at constant bid and ask prices regardless of market movements.

#### Key Features

- Places orders at fixed prices defined by command-line arguments
- Simple fair value calculation based on midpoint of bid/ask spread
- Basic order management without complex position tracking
- Suitable for stable markets or market-making with fixed spreads

```mermaid
flowchart TD
    subgraph StableBot ["StableBot Components"]
        stableEngine["analpaper::Engine"]
        stableOrders["Orders"]
        stableMarketLevels["MarketLevels"]
        stableWallets["Wallets"]
        stableAntonioCalculon["AntonioCalculon"]
    end
    
    stableEngine --> stableMarketLevels
    stableEngine --> stableOrders
    stableEngine --> stableWallets
    stableEngine --> stableAntonioCalculon
```

Sources: [src/bin/stable--bot/stable--bot.data.h:5-46](), [src/bin/stable--bot/stable--bot.data.h:48-99](), [src/bin/stable--bot/stable--bot.data.h:101-233]()

### Portfolios

Portfolios focuses on tracking and managing funds across multiple currencies, rather than active trading.

#### Key Features

- Multi-currency wallet tracking
- Market data aggregation
- Order management across multiple exchanges
- Web-based portfolio visualization
- Configurable base currency for value calculations

```mermaid
flowchart TD
    subgraph Portfolios ["Portfolios Components"]
        portfoliosEngine["analpaper::Engine"]
        PortfolioSettings["Settings"]
        Markets["Markets"]
        Tickers["Tickers"]
        portfoliosWallets["Wallets"]
        portfoliosOrders["Orders"]
    end
    
    portfoliosEngine --> PortfolioSettings
    portfoliosEngine --> Markets
    portfoliosEngine --> Tickers
    portfoliosEngine --> portfoliosWallets
    portfoliosEngine --> portfoliosOrders
```

Sources: [src/bin/+portfolios/+portfolios.data.h:5-50](), [src/bin/+portfolios/+portfolios.data.h:67-126](), [src/bin/+portfolios/+portfolios.data.h:157-195]()

## Client-Server Architecture

The bot implements a client-server architecture where the server (bot) communicates with the web client through WebSocket connections.

```mermaid
flowchart TD
    subgraph Server ["Server Components"]
        KN["KryptoNinja"]
        Engine["Engine"]
        Broadcast["Client::Broadcast"]
        Socket["WebSocket Server"]
    end
    
    subgraph Client ["Web Client"]
        Angular["Angular App"]
        ClientComponent["ClientComponent"]
        OrdersComponent["OrdersComponent"]
        SettingsComponent["SettingsComponent"]
        WalletsComponent["WalletsComponent"]
        SocketSubscriber["Socket.Subscriber"]
    end
    
    KN --> Engine
    Engine --> Broadcast
    Broadcast --> Socket
    Socket --> SocketSubscriber
    SocketSubscriber --> ClientComponent
    ClientComponent --> OrdersComponent
    ClientComponent --> SettingsComponent
    ClientComponent --> WalletsComponent
```

Sources: [src/bin/+portfolios/+portfolios.client/Client.ts:1-70](), [src/bin/+portfolios/+portfolios.client/Orders.ts:1-287](), [src/bin/+portfolios/+portfolios.client/Settings.ts:1-47]()

### Data Flow

1. Data objects (Orders, Wallets, Market data) in the server implement the `Client::Broadcast` interface
2. When data changes, the `broadcast()` method is called
3. The WebSocket server sends the serialized data to connected clients
4. Client components subscribe to specific topics using `Socket.Subscriber`
5. When data is received, client components update their state and render the UI

```mermaid
sequenceDiagram
    participant Engine
    participant Broadcast as Client::Broadcast
    participant WebSocket
    participant Client
    participant Component
    
    Engine->>Broadcast: Update data
    Broadcast->>Broadcast: broadcast()
    Broadcast->>WebSocket: Send JSON
    WebSocket->>Client: WebSocket message
    Client->>Client: Parse message
    Client->>Component: Notify subscribers
    Component->>Component: Update UI
```

Sources: [src/lib/Krypto.ninja-client/www/js/Models.ts:1-28](), [src/bin/+portfolios/+portfolios.client/Client.ts:52-68]()

## Key Interfaces and Base Classes

### KryptoNinja

The `KryptoNinja` base class provides common functionality for all bot implementations:

- Event handling for exchange data
- Command-line argument parsing and validation
- Logging and display
- WebSocket server for client communications
- Gateway management for exchange communications

### Client::Broadcast

The `Client::Broadcast` interface is implemented by data objects that need to be sent to the client:

- `about()`: Returns the topic for the broadcast
- `blob()`: Returns the JSON serialization of the data
- `broadcast()`: Sends the data to all connected clients
- `hello()`: Returns the initial state for new client connections

### System::Orderbook

The `System::Orderbook` base class provides common functionality for managing orders:

- `working(bool)`: Returns the list of working orders
- `resetFilters(map*, map*)`: Populates maps with orders that need to be filtered from market data
- `at(Side)`: Returns orders for a specific side (bid/ask)
- `open()`: Returns all open orders

## Conclusion

The Krypto-trading-bot architecture provides a flexible framework for implementing various trading strategies. The shared base classes and interfaces ensure consistency across different bot implementations, while the strategy-specific logic is encapsulated in the respective Engine classes. This architecture allows for easy extension and customization of trading strategies while maintaining a common foundation for exchange connectivity, data management, and client communications.

---

# Page: Gateway Architecture

# Gateway Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [etc/README.md](etc/README.md)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



The Gateway Architecture provides a uniform interface for the Krypto-trading-bot to interact with different cryptocurrency exchanges. This module handles exchange communication, market data retrieval, order execution, and wallet information processing. It abstracts away the specific API details of each exchange, allowing the bot to operate consistently across multiple trading platforms.

For information about how clients interact with the system as a whole, see [Client-Server Interaction](#2.3). For details on the bot architecture that uses these gateways, see [Bot Architecture](#2.1).

## Gateway Class Hierarchy

The gateway system follows a hierarchical object-oriented design that promotes code reuse while enabling exchange-specific implementations.

### Class Hierarchy Diagram

```mermaid
classDiagram
    class GwExchangeData {
        +curl_socket_t loopfd
        +data(DataEvent)
        +place(Order*)
        +replace(Order*)
        +cancel(Order*)
        +balance()
        #async_wallet()
        #sync_wallet()
        #online(Connectivity)
    }

    class GwExchange {
        +string exchange, apikey, secret, apikeyid
        +string base, quote, symbol
        +handshakes(nocache: bool)
        +handshake(nocache: bool)
        +end()
        +report(Report notes, nocache: bool)
        +latency(function)
        +pairs()
        +web(orders: bool)
    }

    class Gw {
        +static new_Gw(exchange: string)
    }

    class GwApiWs {
        +ask_for_data(tick: unsigned int)
        +wait_for_data(loop: Loop*)
        #subscribe()
        #consume(json)
    }

    class GwApiWsWs {
        #connected()
        #connect()
        #disconnect()
        #emit(string)
        #beam(string)
    }

    class GwApiWsFix {
        +GwApiWsFix(string t)
        #connected()
        #logon()
        #connect()
        #disconnect()
        #beam(string, string)
    }

    class GwBinance {
        +GwBinance()
        #nonce()
        #handshakes()
        #handshake()
        #pairs()
        #subscribe()
        #consume(json)
    }

    GwExchangeData <|-- GwExchange
    GwExchange <|-- Gw
    Gw <|-- GwApiWs
    GwApiWs <|-- GwApiWsWs
    GwApiWs <|-- GwApiWsFix
    GwApiWs <|-- GwBinance
```

Sources: [src/lib/Krypto.ninja-apis.h:209-312](), [src/lib/Krypto.ninja-apis.h:312-496](), [src/lib/Krypto.ninja-apis.h:498-504](), [src/lib/Krypto.ninja-apis.h:505-575](), [src/lib/Krypto.ninja-apis.h:576-614](), [src/lib/Krypto.ninja-apis.h:616-662](), [src/lib/Krypto.ninja-apis.h:664-703]()

### Base Classes

#### GwExchangeData
This fundamental base class defines the core interface for exchange data operations. It handles:

- Processing various data events through callback functions
- Order management (place, replace, cancel)
- Wallet balance retrieval
- Exchange connectivity status

The class defines a `DataEvent` type using a variant to process different types of exchange data:

```cpp
using DataEvent = variant<
  function<void(const Connectivity&)>,
  function<void(const Ticker&)>,
  function<void(const Wallet&)>,
  function<void(const Levels&)>,
  function<void(const Order&)>,
  function<void(const Trade&)>
>;
```

Sources: [src/lib/Krypto.ninja-apis.h:209-312]()

#### GwExchange
This class extends `GwExchangeData` with exchange-specific properties and operations:

- Exchange identification (`exchange`, `apikey`, `secret`, `apikeyid`)
- Market symbols (`base`, `quote`, `symbol`)
- Handshaking to configure exchange-specific parameters
- Precision settings for order prices and quantities
- Web links to exchange URLs

The `handshakes` and `handshake` methods include caching mechanisms to reduce API calls while maintaining current data:

```cpp
void handshakes(const bool &nocache) {
  // Check cache validity
  // Fetch current data if needed
  // Store precision settings for each symbol
  // Update cache for future use
}
```

Sources: [src/lib/Krypto.ninja-apis.h:312-496]()

#### Gw (Factory)
This factory class provides a method to create exchange-specific gateway instances:

- `new_Gw(exchange)`: Creates and returns a gateway instance for the specified exchange

This method is implemented in an external library (`build-*/lib/K-*.a`), allowing for easy addition of new exchange implementations.

Sources: [src/lib/Krypto.ninja-apis.h:498-504]()

## Communication Layer Classes

### GwApiWs (WebSocket)
Base class for WebSocket-based exchange communication:

- `ask_for_data`: Periodically requests data based on tick intervals
- `wait_for_data`: Processes incoming asynchronous data
- `subscribe`: Sends WebSocket subscription messages
- `consume`: Processes incoming WebSocket messages

This class utilizes the `WebSocketFrames` class to handle WebSocket frame encoding and decoding.

Sources: [src/lib/Krypto.ninja-apis.h:505-575](), [src/lib/Krypto.ninja-data.h:5-66]()

### GwApiWsWs (Dual WebSocket)
This class extends `GwApiWs` with support for dual WebSocket connections:

- Primary WebSocket for market data
- Secondary WebSocket for order operations

This approach is used by exchanges like Coinbase that separate market data and order operations into different WebSocket endpoints.

Sources: [src/lib/Krypto.ninja-apis.h:576-614]()

### GwApiWsFix (FIX Protocol)
This class extends `GwApiWs` with support for the Financial Information eXchange (FIX) protocol:

- WebSocket for market data
- FIX protocol for order operations

It uses the `FixFrames` class to encode and decode FIX protocol messages, which follow this format:
```
8=FIX.4.2|9=<length>|35=<type>|34=<sequence>|49=<sender>|56=<target>|...|10=<checksum>|
```

Sources: [src/lib/Krypto.ninja-apis.h:616-662](), [src/lib/Krypto.ninja-data.h:68-123]()

## Data Flow Architecture

The gateway architecture facilitates bidirectional data flow between the trading bot and exchanges.

### Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Exchange"
        MarketData["Market Data\n(Levels, Trades)"]
        OrderExecution["Order Execution\n(Place, Replace, Cancel)"]
        WalletInfo["Wallet Information"]
    end

    subgraph "Gateway Layer"
        GwImpl["Exchange Implementation\n(GwBinance, GwCoinbase, etc.)"]
        WSComm["WebSocket/FIX Communication"]
        RESTComm["REST API Communication"]
        
        subgraph "Event System"
            ConnEvent["Connectivity Events"]
            LevelEvent["Market Level Events"]
            OrderEvent["Order Events"]
            TradeEvent["Trade Events"]
            WalletEvent["Wallet Events"]
            TickerEvent["Ticker Events"]
        end
    end

    subgraph "Bot Engine"
        BrokerComponent["Broker Component"]
        WalletManager["Wallet Manager"]
        LevelManager["Market Level Manager"]
        OrderManager["Order Manager"]
    end

    MarketData -->|"WebSocket"| WSComm
    WSComm --> GwImpl
    GwImpl --> LevelEvent
    GwImpl --> TradeEvent
    LevelEvent --> LevelManager
    TradeEvent --> BrokerComponent
    
    BrokerComponent --> OrderManager
    OrderManager -->|"place()/replace()/cancel()"| GwImpl
    GwImpl -->|"HTTP/WebSocket/FIX"| OrderExecution
    
    WalletInfo -->|"HTTP/WebSocket"| GwImpl
    GwImpl --> WalletEvent
    WalletEvent --> WalletManager
    
    OrderExecution -->|"Confirmations"| GwImpl
    GwImpl --> OrderEvent
    OrderEvent --> OrderManager
    
    GwImpl -->|"online()"| ConnEvent
    ConnEvent --> BrokerComponent
```

Sources: [src/lib/Krypto.ninja-apis.h:233-257](), [src/lib/Krypto.ninja-apis.h:258-287](), [src/lib/Krypto.ninja-data.h:146-196]()

### Asynchronous Event System

The gateway uses an asynchronous event system to process different types of data:

```cpp
struct {
  Loop::Async::Event<Connectivity> connectivity;
  Loop::Async::Event<Ticker>       ticker;
  Loop::Async::Event<Wallet>       wallet;
  Loop::Async::Event<Levels>       levels;
  Loop::Async::Event<Order>        orders;
  Loop::Async::Event<Trade>        trades;
} async;
```

This event system allows the bot to:
1. Register callback functions for different event types
2. Process events asynchronously
3. Maintain a clean separation between exchange communication and bot logic

The `Loop` class provides the foundation for the event system, with platform-specific implementations for different operating systems.

Sources: [src/lib/Krypto.ninja-apis.h:233-257](), [src/lib/Krypto.ninja-data.h:125-445]()

## Exchange Implementation Details

Each supported exchange has its own implementation that inherits from the appropriate communication class based on the exchange's API structure.

### Exchange Support Table

| Exchange | Gateway Class | Communication Method | Base Classes |
|----------|--------------|---------------------|-------------|
| Binance | `GwBinance` | WebSocket + REST | `GwApiWs` |
| Binance.US | `GwBinance` | WebSocket + REST | `GwApiWs` |
| Coinbase | `GwCoinbase` | Dual WebSocket + REST | `GwApiWsWs` |
| BitMEX | `GwBitmex` | WebSocket + FIX | `GwApiWsFix` |
| Others | Various | Various | Various |

Sources: [README.md:64-68](), [src/lib/Krypto.ninja-apis.h:664-703]()

### Exchange-Specific Implementation Example

The `GwBinance` class demonstrates a typical exchange implementation:

```cpp
class GwBinance: public GwApiWs {
  public:
    GwBinance() {
      http       = "https://api.binance.com";
      ws         = "wss://stream.binance.com:9443/ws";
      randId     = Random::uuid36Id;
      webMarket  = "https://www.binance.com/en/trade/";
      webOrders  = "https://www.binance.com/en/my/orders/exchange";
    };
    
  protected:
    string nonce() const override {
      return to_string(Tstamp) + "&recvWindow=21000";
    };
    
    json handshakes() const override {
      // Fetch exchange information and parse precision settings
    };
    
    json handshake() const override {
      // Fetch symbol-specific information
    };
    
    // Additional exchange-specific methods
};
```

Each implementation customizes:
- API endpoints
- Authentication methods
- Message formats
- Symbol information parsing
- WebSocket subscription logic
- Message processing

Sources: [src/lib/Krypto.ninja-apis.h:664-703]()

## Gateway Configuration and Initialization

Gateways are configured through command-line arguments or the `K.sh` configuration file.

### Configuration Parameters

Essential parameters:

```bash
API_EXCHANGE="BINANCE"            # Exchange identifier
API_CURRENCY="BTC/EUR"            # Trading pair in BASE/QUOTE format
API_KEY="your-api-key"            # API key for authentication
API_SECRET="your-api-secret"      # API secret for authentication
API_KEY_ID="your-api-key-id"      # API key ID (for COINBASE, KUCOIN)
```

Optional parameters:

```bash
--http="https://alternative-api-endpoint.com"  # Alternative HTTP API endpoint
--wss="wss://alternative-ws-endpoint.com"      # Alternative WebSocket endpoint
--nocache                                      # Disable caching of handshakes
--interface="192.168.1.1"                      # Bind to specific network interface
--ipv6                                         # Use IPv6 when possible
```

Sources: [etc/K.sh.dist:44-92](), [src/lib/Krypto.ninja-bots.h:362-377]()

### Gateway Initialization Process

The gateway initialization follows these steps:

1. The application creates a gateway instance via `Gw::new_Gw(exchange)`
2. Exchange-specific parameters are configured (API endpoints, credentials)
3. Handshaking is performed to obtain exchange info and symbol details
4. WebSocket connection is established and subscriptions are sent
5. Asynchronous event handlers are registered for different data types
6. The gateway begins processing exchange data

The initialization includes caching mechanisms to improve performance and reduce API calls:

```cpp
void handshake(const bool &nocache) {
  // Check for cached symbol information
  // If not cached or expired, call handshake()
  // Extract precision settings and symbol details
  // Update cache for future use
}
```

Sources: [src/lib/Krypto.ninja-apis.h:329-360](), [src/lib/Krypto.ninja-apis.h:361-403]()

## Supported Data Structures

The gateway architecture uses several key data structures to represent exchange data.

### Market Data Structures

#### Levels
Represents the order book with bids and asks:

```cpp
struct Levels {
  vector<Level> bids,
               asks;
  // Methods for order book manipulation
};

struct Level {
  Price price = 0;
  Amount size = 0;
};
```

#### Trade
Represents a market trade:

```cpp
struct Trade {
  Side side     = (Side)0;
  Price price   = 0;
  Amount quantity = 0;
  Clock time    = 0;
};
```

#### Ticker
Represents market summary information:

```cpp
struct Ticker {
  string symbol  = "";
  string base    = "";
  string quote   = "";
  Price price    = 0,
        bestask  = 0,
        bestbid  = 0,
        spread   = 0;
  double open    = 0;
  Amount volume  = 0;
};
```

### Order Management Structures

#### Order
Represents an order in the system:

```cpp
struct Order {
  string symbol         = "";
  Side side             = (Side)0;
  Price price           = 0;
  Amount quantity       = 0;
  Clock time            = 0;
  bool isPong           = false;
  string orderId        = "",
         exchangeId     = "";
  Status status         = (Status)0;
  Amount qtyFilled      = 0;
  OrderType type        = (OrderType)0;
  TimeInForce timeInForce = (TimeInForce)0;
  // Methods for order management
};
```

#### Wallet
Represents wallet balance information:

```cpp
struct Wallet {
  Amount amount   = 0,
         held     = 0;
  string currency = "";
  Amount total    = 0,
         value    = 0;
  double profit   = 0;
};
```

Sources: [src/lib/Krypto.ninja-apis.h:11-196]()

## Summary

The Gateway Architecture provides a flexible and extensible system for connecting the Krypto-trading-bot to multiple cryptocurrency exchanges. Its key features include:

1. Hierarchical class design for code reuse and exchange-specific customization
2. Support for different communication protocols (WebSocket, FIX, REST)
3. Asynchronous event system for handling exchange data
4. Caching mechanisms to optimize API usage
5. Unified interface for the bot to interact with exchanges

This architecture allows the trading bot to operate consistently across different exchanges while accommodating the unique requirements of each exchange's API.

---

# Page: Client-Server Interaction

# Client-Server Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/+portfolios/+portfolios.client/Client.ts](src/bin/+portfolios/+portfolios.client/Client.ts)
- [src/bin/+portfolios/+portfolios.client/Markets.ts](src/bin/+portfolios/+portfolios.client/Markets.ts)
- [src/bin/+portfolios/+portfolios.client/Orders.ts](src/bin/+portfolios/+portfolios.client/Orders.ts)
- [src/bin/+portfolios/+portfolios.client/Settings.ts](src/bin/+portfolios/+portfolios.client/Settings.ts)
- [src/bin/+portfolios/+portfolios.client/Wallets.ts](src/bin/+portfolios/+portfolios.client/Wallets.ts)
- [src/bin/+portfolios/+portfolios.data.h](src/bin/+portfolios/+portfolios.data.h)
- [src/bin/trading-bot/trading-bot.client/Client.ts](src/bin/trading-bot/trading-bot.client/Client.ts)
- [src/bin/trading-bot/trading-bot.client/Market.ts](src/bin/trading-bot/trading-bot.client/Market.ts)
- [src/bin/trading-bot/trading-bot.client/Orders.ts](src/bin/trading-bot/trading-bot.client/Orders.ts)
- [src/bin/trading-bot/trading-bot.client/Stats.ts](src/bin/trading-bot/trading-bot.client/Stats.ts)
- [src/bin/trading-bot/trading-bot.client/Takers.ts](src/bin/trading-bot/trading-bot.client/Takers.ts)
- [src/bin/trading-bot/trading-bot.client/Trades.ts](src/bin/trading-bot/trading-bot.client/Trades.ts)
- [src/bin/trading-bot/trading-bot.test.h](src/bin/trading-bot/trading-bot.test.h)
- [src/lib/Krypto.ninja-client/Makefile](src/lib/Krypto.ninja-client/Makefile)
- [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss](src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss)
- [src/lib/Krypto.ninja-client/www/css/bootstrap.scss](src/lib/Krypto.ninja-client/www/css/bootstrap.scss)
- [src/lib/Krypto.ninja-client/www/js/Shared.ts](src/lib/Krypto.ninja-client/www/js/Shared.ts)

</details>



This page documents how the client (web UI) and server components in Krypto-trading-bot communicate with each other. It covers the communication protocols, subscription models, message types, and data flow patterns used to maintain real-time trading operations. For information about the web UI components specifically, see [Web Client](#5).

## Communication Architecture Overview

Krypto-trading-bot uses a WebSocket-based communication model for bidirectional, real-time data exchange between the server (trading bot) and client (browser UI). This approach enables:

1. Real-time market data updates
2. Immediate order execution and status reporting
3. Wallet balance updates
4. Trading parameter synchronization
5. System status notifications

```mermaid
flowchart TD
    subgraph Server ["Trading Bot Server"]
        Engine["Trading Engine"]
        Gateway["Exchange Gateway"]
        Broadcaster["Client::Broadcast"]
        ClientHandler["Socket Handler"]
    end
    
    subgraph Client ["Web Client"]
        SocketClient["Socket.Client"]
        Subscribers["Socket.Subscriber"]
        FireEvents["Socket.Fire"]
        Components["Angular Components"]
    end
    
    Exchange[("Exchange API")] <--> Gateway
    Gateway --> Engine
    Engine --> Broadcaster
    Broadcaster --> ClientHandler
    ClientHandler <--> SocketClient
    SocketClient --> Subscribers
    Subscribers --> Components
    Components --> FireEvents
    FireEvents --> ClientHandler
    ClientHandler --> Engine
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:94-115](). [src/bin/+portfolios/+portfolios.client/Client.ts:54-68]()

## WebSocket Implementation

### Client-Side Socket

The client-side WebSocket implementation is handled through three main classes:

1. **Socket.Client**: Establishes and maintains the WebSocket connection
2. **Socket.Subscriber**: Allows components to subscribe to specific message topics
3. **Socket.Fire**: Enables components to send commands to the server

```mermaid
classDiagram
    class Socket {
        +Client
        +Subscriber
        +Fire
    }
    
    class Client {
        -connect()
        -reconnect()
        -events()
    }
    
    class Subscriber {
        -topic: Models.Topics
        +registerSubscriber(handler)
        +registerDisconnectedHandler(handler)
    }
    
    class Fire~T~ {
        -topic: Models.Topics
        +fire(data: T)
    }
    
    Socket --> Client
    Socket --> Subscriber
    Socket --> Fire
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:94-115]()

### Initialization Flow

When the web client loads, the following sequence establishes the client-server connection:

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant KComponent as KComponent
    participant Socket as Socket.Client
    participant Server
    
    User->>Browser: Load application
    Browser->>KComponent: Initialize
    KComponent->>Socket: new Socket.Client()
    Socket->>Server: WebSocket connection
    KComponent->>Socket: new Socket.Subscriber(Topics.ProductAdvertisement)
    KComponent->>Socket: new Socket.Subscriber(Topics.Connectivity)
    KComponent->>Socket: new Socket.Subscriber(Topics.ApplicationState)
    Server->>Socket: Initial data
    Socket->>KComponent: Update state
    KComponent->>Browser: Render UI
    Browser->>User: Display interface
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:94-107]()

## Subscription Model

The system uses a topic-based subscription model where components subscribe to specific topics to receive updates.

### Message Topics

Topics are defined in the `Models.Topics` enumeration and include:

| Topic Category | Examples | Description |
|----------------|----------|-------------|
| Market Data | `FairValue`, `MarketData` | Price, order book, and fair value info |
| Orders | `OrderStatusReports`, `SubmitNewOrder` | Order status and management |
| Wallet | `Position`, `TradeSafetyValue` | Wallet balances and safety metrics |
| System | `ProductAdvertisement`, `Connectivity` | Product info and connection status |
| Parameters | `QuotingParametersChange` | Trading parameter updates |

Sources: [src/bin/+portfolios/+portfolios.client/Client.ts:54-68]()

### Client-Side Subscription Process

```mermaid
sequenceDiagram
    participant Component as Angular Component
    participant Subscriber as Socket.Subscriber
    participant Socket as Socket.Client
    participant Server
    
    Component->>Subscriber: new Socket.Subscriber(topic)
    Subscriber->>Subscriber: registerSubscriber(handler)
    Subscriber->>Socket: Register for topic
    Server->>Socket: Message on topic
    Socket->>Subscriber: Forward message
    Subscriber->>Component: Call handler with data
    Component->>Component: Update view
```

Sources: [src/bin/+portfolios/+portfolios.client/Client.ts:54-68](), [src/bin/trading-bot/trading-bot.client/Client.ts:197-237]()

## Server-Side Broadcasting

The server uses the `Client::Broadcast` class to send updates to subscribed clients.

### Broadcast Implementation

```mermaid
classDiagram
    class Client {
        +Broadcast
        +Clickable
    }
    
    class Broadcast~T~ {
        -broadcast()
        -hello()
        -read()
        +about() Models.Matter
    }
    
    class Clickable {
        +click(json)
        +about() Models.Matter
    }
    
    Client --> Broadcast
    Client --> Clickable
```

Various data structures in the system inherit from `Client::Broadcast` to enable automatic broadcasting of their state changes:

```mermaid
classDiagram
    class Client_Broadcast {
        +broadcast()
        +about() Models.Matter
    }
    
    class Portfolios {
        +settings: Settings
        +portfolio: unordered_map
        +calc()
        +ready()
    }
    
    class Markets {
        +market: unordered_map
        +add(Ticker)
        +calc(string, string, Price, Price)
    }
    
    class Orders {
        +read_from_gw(Order)
        +blob()
    }
    
    class Memory {
        +orders_60s: unsigned int
        +timer_60s()
        +to_json()
    }
    
    Client_Broadcast <|-- Portfolios
    Client_Broadcast <|-- Markets
    Client_Broadcast <|-- Orders
    Client_Broadcast <|-- Memory
```

Sources: [src/bin/+portfolios/+portfolios.data.h:67-126](), [src/bin/+portfolios/+portfolios.data.h:157-198](), [src/bin/+portfolios/+portfolios.data.h:266-294](), [src/bin/+portfolios/+portfolios.data.h:363-396]()

## Command Flow

### Client-to-Server Commands

Users interact with the UI to initiate commands that are sent to the server:

```mermaid
sequenceDiagram
    participant User
    participant Component as Angular Component
    participant Fire as Socket.Fire
    participant Server
    
    User->>Component: Click action (e.g., place order)
    Component->>Fire: fire(command data)
    Fire->>Server: Send command via WebSocket
    Server->>Server: Process command
    Server->>Component: Broadcast updates
    Component->>User: Update UI
```

Common commands include:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| Submit Order | Create a new order | `ButtonSubmitNewOrder.click()` |
| Cancel Order | Cancel an existing order | `ButtonCancelOrder.click()` |
| Edit Order | Modify an existing order | `InputEditOrder.click()` |
| Change Parameters | Update trading parameters | Various settings components |

Sources: [src/bin/+portfolios/+portfolios.data.h:398-457]()

### Server-Side Command Processing

```mermaid
sequenceDiagram
    participant Client
    participant Server as Server
    participant Clickable as Client::Clickable
    participant Engine as Trading Engine
    participant Gateway as Exchange Gateway
    
    Client->>Server: Command (e.g., place order)
    Server->>Clickable: Find handler for command
    Clickable->>Engine: Process command
    Engine->>Gateway: Execute on exchange
    Gateway->>Engine: Confirm execution
    Engine->>Server: Broadcast update
    Server->>Client: Send update
```

Sources: [src/bin/+portfolios/+portfolios.data.h:470-488]()

## Data Flow and State Management

The full data flow between client and server involves multiple layers and components:

```mermaid
flowchart TD
    subgraph Exchange ["Exchange"]
        ExData[("Market Data")]
        ExOrders[("Orders")]
        ExWallet[("Wallet")]
    end

    subgraph Server ["Server Components"]
        Gateway["GwExchange"]
        Engine["Engine"]
        Broker["Broker"]
        Orders["Orders"]
        Wallet["Wallet"]
        Levels["MarketLevels"]
        Memory["Memory"]
    end

    subgraph Client ["Client Components"]
        Socket["Socket.Client"]
        SocketSub["Socket.Subscriber"]
        SocketFire["Socket.Fire"]
        KComponent["KComponent"]
        ClientComponent["ClientComponent"]
        MarketComponent["MarketComponent"]
        OrdersComponent["OrdersComponent"]
        WalletComponent["WalletComponent"]
    end

    ExData --> Gateway
    ExOrders --> Gateway
    ExWallet --> Gateway
    
    Gateway --> Levels
    Gateway --> Orders
    Gateway --> Wallet
    
    Levels --> Engine
    Orders --> Engine
    Wallet --> Engine
    
    Engine --> Broker
    Engine --> Memory
    
    Broker --> Socket
    Memory --> Socket
    
    Socket --> SocketSub
    SocketSub --> KComponent
    KComponent --> ClientComponent
    
    ClientComponent --> MarketComponent
    ClientComponent --> OrdersComponent
    ClientComponent --> WalletComponent
    
    MarketComponent --> SocketFire
    OrdersComponent --> SocketFire
    WalletComponent --> SocketFire
    
    SocketFire --> Broker
```

Sources: [src/bin/+portfolios/+portfolios.data.h:490-524]()

## Data Types and Structures

The communication between client and server uses structured data types:

### Market Data

```mermaid
classDiagram
    class Market {
        +string web
        +string base
        +string quote
        +string symbol
        +Price price
        +Price spread
        +Price raw_spread
        +Price ask
        +Price bid
        +double open
        +Amount volume
        +Amount raw_volume
    }
    
    class MarketSide {
        +Price price
        +Amount size
    }
    
    class FairValue {
        +Price price
    }
```

### Order Management

```mermaid
classDiagram
    class Order {
        +string orderId
        +string exchangeId
        +Side side
        +Price price
        +Amount quantity
        +OrderType type
        +TimeInForce timeInForce
        +bool isPong
        +time_t time
    }
    
    class OrderCancelRequestFromUI {
        +string orderId
        +string exchange
    }
    
    class OrderEditRequestFromUI {
        +string orderId
        +Price price
        +Amount quantity
        +Side side
        +string symbol
    }
```

Sources: [src/bin/+portfolios/+portfolios.client/Orders.ts:193-201]()

## Example Interaction Flows

### Market Data Subscription Flow

```mermaid
sequenceDiagram
    participant Exchange
    participant Gateway as Gateway
    participant Engine as Engine
    participant Client as Client Component
    
    Exchange->>Gateway: Market data update
    Gateway->>Engine: read_from_gw(MarketLevels)
    Engine->>Engine: Calculate fair value
    Engine->>Client: Broadcast market data via WebSocket
    Client->>Client: Update market view
```

Sources: [src/bin/+portfolios/+portfolios.data.h:507-512]()

### Order Placement Flow

```mermaid
sequenceDiagram
    participant User
    participant Client as Client Component
    participant Server as Server
    participant Engine as Engine
    participant Gateway as Gateway
    participant Exchange
    
    User->>Client: Fill order form and submit
    Client->>Server: Submit order via Socket.Fire
    Server->>Engine: Process order request
    Engine->>Gateway: Place order
    Gateway->>Exchange: Submit order API call
    Exchange->>Gateway: Order confirmation
    Gateway->>Engine: Update order status
    Engine->>Server: Broadcast order update
    Server->>Client: Send order status
    Client->>User: Display order status
```

Sources: [src/bin/+portfolios/+portfolios.data.h:398-422](), [src/bin/+portfolios/+portfolios.client/Orders.ts:193-201]()

## Error Handling and Connection Management

The system includes mechanisms for handling connection issues and reconnecting:

```mermaid
stateDiagram-v2
    [*] --> Connected
    Connected --> Disconnected: Connection lost
    Disconnected --> Reconnecting: Automatic retry
    Reconnecting --> Connected: Connection restored
    Reconnecting --> Disconnected: Retry failed
    Connected --> [*]: Application closed
```

When disconnected, client components display appropriate status information and reset their data models. Upon reconnection, the server sends the latest state to refresh the client.

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:94-115]()

## Summary

The client-server interaction in Krypto-trading-bot uses a WebSocket-based communication system with topic-based subscriptions and broadcasts. This architecture enables real-time updates of market data, orders, and wallet information, which is crucial for a trading application. The system uses structured data models and a clear separation between UI components and communication logic.

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [etc/README.md](etc/README.md)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



This document provides comprehensive instructions for building and installing the Krypto-trading-bot (K) system. It covers various installation methods, configuration steps, and how to run the application. For details about the architecture and functionality of the bot, refer to [Architecture](#2).

## Prerequisites

Before installing Krypto-trading-bot, ensure your system has the following dependencies:

- C++ compiler (g++ v12 or higher)
- `make`
- `curl`
- `git` (for Git-based installation)
- Unix-like system (Linux, macOS, or Windows with MSYS2)

## Installation Options

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["Choose Installation Method"]
        A -->|"Quick setup"| B["Manual ZIP Installation"]
        A -->|"Development setup"| C["Manual GIT Installation"]
        A -->|"Containerized setup"| D["Docker Installation"]
        A -->|"Windows setup"| E["Windows Installation"]
        A -->|"VM setup"| F["Vagrant Installation"]
    end
    
    subgraph "Build Process"
        B --> G["Download Source"]
        C --> G
        G --> H["Execute make install"]
        H --> I["Build Dependencies/Libraries"]
        I --> J["Compile Executables"]
        J --> K["Install Binaries"]
    end
    
    subgraph "Configuration"
        K --> L["Edit K.sh Configuration"]
        L --> M["Define API Credentials"]
        L --> N["Set Trading Parameters"]
    end
    
    subgraph "Run Application"
        M --> O["Run ./K.sh"]
        N --> O
        O --> P["Access Web UI (port 3000)"]
    end
```

Sources: [README.md:78-154](), [Makefile:78-217]()

### Manual GIT Installation

The recommended installation method for developers or users who want to track the source code:

1. Ensure you agree to install collaborative non-free software (see Unlock section in the README).

2. Make sure your system has `git` and `make` installed.

3. Clone the repository and run the installer:
```
$ git clone ssh://git@github.com/ctubio/Krypto-trading-bot K
$ cd K
$ make install
```

4. Open and edit the config file `K.sh` in your favorite text editor:
```
$ vim K.sh
```

Sources: [README.md:114-132]()

### Manual ZIP Installation

For users who prefer not to use git:

1. Ensure you agree to install collaborative non-free software.

2. Make sure your system has `curl` and `make` installed.

3. Create a directory, download the Makefile, and run the installer:
```
$ mkdir K
$ cd K
$ curl -O krypto.ninja/Makefile
$ make install
```

4. Open and edit the config file `K.sh` in your text editor:
```
$ vim K.sh
```

Sources: [README.md:134-153]()

### Docker Installation

To run K in a containerized environment:

1. Install [Docker](https://www.docker.com/) (at least version 1.7.1).

2. Copy the Dockerfile from the repository into an empty directory.

3. Edit the environment variables (named `API_*`) in the Dockerfile to match your desired configuration.

4. Build and run the Docker container:
```
$ cd path/to/Dockerfile
$ docker build --no-cache -t ksh .
$ docker run -p 3000:3000 --name Ksh -t -d ksh
```

5. To persist data, mount a local folder to the container's `/data` folder:
```
$ docker run -p 3000:3000 -v /path/to/data:/data --name Ksh -t -d ksh
```

Sources: [README.md:104-106](), [etc/README.md:8-26]()

### Windows Installation

For Windows users:

1. Install [MSYS2](https://www.msys2.org/).

2. Use MSYS2 Terminal to install `make`:
```
pacman -S make
```

3. Proceed with either the Manual GIT or Manual ZIP installation methods as described above.

Sources: [README.md:108-113]()

### Vagrant Installation

To create a portable development environment:

1. Install [VirtualBox](https://www.virtualbox.org/wiki/Downloads) and [Vagrant](https://www.vagrantup.com/downloads.html).

2. Set up and start the Vagrant environment:
```
$ cd path/to/K
$ cp etc/Vagrantfile Vagrantfile
$ vagrant up
$ vagrant ssh
```

Sources: [etc/README.md:27-35]()

## Build System

The build system of Krypto-trading-bot is based on a comprehensive Makefile that handles dependency management, compilation, and installation.

```mermaid
flowchart TD
    subgraph "Build Targets"
        A["make install"] --> B["Download pre-compiled binaries"]
        A --> C["Prompt user for architecture"]
        
        D["make"] --> E["Compile all sources"]
        D --> F["Execute 'make K'"]
        
        G["make K"] --> H["Compile src for target platform"]
        G --> I["Install to /usr/local/bin"]
        
        J["make lib"] --> K["Build dependencies"]
        K --> L["zlib"]
        K --> M["openssl"]
        K --> N["curl"]
        K --> O["sqlite"]
        K --> P["json"]
        K --> Q["catch"]
        K --> R["uv"]
        
        S["make reinstall"] --> T["Fetch latest code"]
        S --> U["Execute 'make install'"]
        
        V["make clean"] --> W["Remove external src files"]
    end
```

Sources: [Makefile:78-129](), [Makefile:165-188]()

### Main Build Targets

The Makefile provides several important targets for building and managing the application:

| Target | Description |
|--------|-------------|
| `make` or `make K` | Compile all source files |
| `make lib` | Compile dependencies |
| `make packages` | Install system dependencies using package manager |
| `make install` | Download and install pre-compiled binaries |
| `make docker` | Install in Docker environment |
| `make reinstall` | Upgrade to the latest version |
| `make clean` | Remove external source files |
| `make uninstall` | Remove installed binaries from /usr/local/bin |

Sources: [Makefile:79-121]()

### Build Process Details

The build process involves several stages:

1. **Dependency Resolution**: The `make lib` target builds necessary dependencies (zlib, OpenSSL, cURL, SQLite, etc.).

2. **Compilation**: The source files are compiled using g++ with C++23 standard.

3. **Installation**: Compiled binaries are installed to `/usr/local/bin` and configuration files are set up.

The build system automatically detects the host platform and builds the appropriate binaries for that platform. It supports cross-compilation for different architectures:
- x86_64-linux-gnu
- arm-linux-gnueabihf
- aarch64-linux-gnu
- x86_64-apple-darwin23.5
- x86_64-w64-mingw32

Sources: [Makefile:17-25](), [Makefile:126-188]()

## Configuration

After installation, you need to configure the application by editing the `K.sh` file.

```mermaid
flowchart TD
    subgraph "K.sh Configuration"
        A["K.sh"] --> B["I. Binary Selection"]
        A --> C["II. Optional Arguments"]
        A --> D["III. API Credentials"]
        A --> E["IV. Application Launch"]
        
        B --> B1["Select trading bot binary"]
        B1 --> B2["K-trading-bot"]
        B1 --> B3["K-+portfolios"]
        B1 --> B4["K-hello-world"]
        B1 --> B5["K-scaling-bot"]
        B1 --> B6["K-stable--bot"]
        
        C --> C1["Define command-line flags"]
        C1 --> C2["--colors, --naked, etc."]
        
        D --> D1["API_EXCHANGE"]
        D --> D2["API_CURRENCY"]
        D --> D3["API_KEY"]
        D --> D4["API_SECRET"]
        D --> D5["API_KEY_ID"]
        
        E --> E1["Executes selected binary"]
        E1 --> E2["Passes all configurations"]
    end
```

Sources: [etc/K.sh.dist:1-111]()

### Configuration File Structure

The K.sh configuration file is divided into four main sections:

1. **Binary Selection**: Choose which bot implementation to run:
   - K-trading-bot (default)
   - K-+portfolios
   - K-hello-world
   - K-scaling-bot
   - K-stable--bot

2. **Optional Arguments**: Define command-line flags:
   - --colors
   - --naked
   - --heartbeat
   - --autobot (for automatic trading)
   - etc.

3. **API Credentials**: Configure exchange API access:
   - API_EXCHANGE (exchange platform)
   - API_CURRENCY (trading pair)
   - API_KEY (API key)
   - API_SECRET (API secret)
   - API_KEY_ID (required for some exchanges)

4. **Application Launch**: The script that executes the selected binary with all configurations.

Sources: [etc/K.sh.dist:18-105]()

### Command Line Arguments

The application supports numerous command-line arguments for customization:

| Category | Key Arguments |
|----------|---------------|
| Information | --help, --version, --latency, --list |
| Credentials | --exchange, --currency, --apikey, --secret, --apikeyid |
| Network | --nocache, --interface, --ipv6 |
| UI Related | --headless, --without-ssl, --port, --user, --pass |
| Bot Behavior | --autobot, --market-limit, --lifetime |
| Debugging | --heartbeat, --debug-orders, --debug-quotes, --debug-secret, --debug |

Sources: [src/lib/Krypto.ninja-bots.h:338-410]()

## Running the Application

After installation and configuration, you can run the application using the K.sh script.

```mermaid
flowchart TD
    subgraph "Application Runtime Management"
        A["Start Application"] --> B["./K.sh"]
        A --> C["make start"]
        
        D["Monitor Application"] --> E["make screen"]
        
        F["Stop Application"] --> G["make stop"]
        F --> H["CTRL+C"]
        
        I["Restart Application"] --> J["make restart"]
        
        K["Multiple Instances"] --> L["Create multiple *.sh files"]
        L --> M["K=X.sh make start"]
        
        N["List Running Instances"] --> O["make list"]
        
        P["Manage All Instances"] --> Q["make startall"]
        P --> R["make stopall"]
        P --> S["make restartall"]
    end
```

Sources: [README.md:162-219](), [Makefile:235-271]()

### Starting and Stopping

There are multiple ways to run the application:

1. **Direct execution**:
```
$ ./K.sh
```

2. **Background execution using `screen`**:
```
$ make start
```

3. **Viewing the output of a background instance**:
```
$ make screen
```

4. **Stopping the application**:
```
$ make stop
```

5. **Restarting the application**:
```
$ make restart
```

Sources: [README.md:162-168](), [Makefile:238-271]()

### Managing Multiple Instances

You can run multiple instances of the bot with different configurations:

1. Create a new config file:
```
$ cp etc/K.sh.dist X.sh && chmod +x X.sh
```

2. Edit the new config file:
```
$ vim X.sh
```

3. Run the new instance:
```
$ ./X.sh
```

4. Or run in the background:
```
$ K=X.sh make start
```

5. To manage all instances:
```
$ make startall    # Start all instances
$ make stopall     # Stop all instances
$ make restartall  # Restart all instances
```

6. List running instances:
```
$ make list
```

Sources: [README.md:200-218](), [Makefile:247-252]()

## Upgrading

The application provides mechanisms for upgrading to the latest version.

### Upgrade Under Manual ZIP Installation

To upgrade a ZIP installation:
```
$ make reinstall
```

This will download the upgraded source and executable files.

Sources: [README.md:186-188]()

### Upgrade Under Manual GIT Installation

For GIT installations, you can:

1. Check for new upgrades:
```
$ make diff
```

2. Upgrade to the latest version:
```
$ make upgrade
```

3. Or directly reinstall:
```
$ make reinstall
```

4. Recompile your own modified source files without upgrading:
```
$ make lib K
```
or simply
```
$ make
```

Sources: [README.md:190-198](), [Makefile:273-292]()

### Post-Upgrade Steps

After upgrading, you need to restart any running instances to use the latest version:
```
$ make restart
```
or
```
$ make restartall
```

Sources: [README.md:184](), [Makefile:242-245]()

## Troubleshooting

Common issues and their solutions:

1. **No wallet data**: Double-check currency symbols with `--list` argument.

2. **PATH issues**: Ensure `/usr/local/bin` is in your PATH.

3. **Permission issues**: Ensure proper permissions for `/usr/local/bin` directory.

4. **Missing dependencies**: Run `make packages` to install required system dependencies.

5. **Compiler version**: Ensure you have g++ v12 or higher installed.

Sources: [README.md:170-176](), [Makefile:204-208]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [etc/README.md](etc/README.md)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



This page documents the various methods available for deploying the Krypto-trading-bot (K) system. It covers manual installation methods, containerized deployments, platform-specific considerations, and multi-instance configuration. For information about configuring the bot after installation, see [Configuration](#3.2).

## Deployment Overview

Krypto-trading-bot offers flexible deployment options to accommodate different operating environments and user preferences. The system can be deployed through:

1. Manual Git installation
2. Manual ZIP installation
3. Docker containerization
4. Vagrant virtual machine
5. Windows-specific installation

```mermaid
flowchart TD
    subgraph "Deployment Methods"
        A["Choose Deployment Method"]
        B["Manual Deployment"]
        C["Containerized Deployment"]
        D["Platform-Specific Deployment"]
        
        A --> B
        A --> C
        A --> D
        
        B --> B1["Git Installation"]
        B --> B2["ZIP Installation"]
        
        C --> C1["Docker"]
        C --> C2["Vagrant VM"]
        
        D --> D1["Windows (MSYS2)"]
        D --> D2["macOS"]
        D --> D3["Linux"]
    end
    
    subgraph "Post-Installation"
        E["Configure K.sh"]
        F["Start Bot"]
        G["Create Multiple Instances (Optional)"]
        
        B1 --> E
        B2 --> E
        C1 --> E
        C2 --> E
        D1 --> E
        D2 --> E
        D3 --> E
        
        E --> F
        F --> G
    end
```

Sources: [README.md:74-86](), [README.md:104-107](), [README.md:108-113](), [etc/README.md:7-35]()

## Manual Deployment

### Git Installation

To install using Git:

1. Ensure your target machine has `git` and `make` installed
2. Clone the repository:
   ```
   $ git clone ssh://git@github.com/ctubio/Krypto-trading-bot K
   $ cd K
   $ make install
   ```
3. Open and edit the config file `K.sh`:
   ```
   $ vim K.sh
   ```

Sources: [README.md:114-132]()

### ZIP Installation

If you prefer not to use Git:

1. Ensure your target machine has `curl` and `make` installed
2. Create a directory and download the Makefile:
   ```
   $ mkdir K
   $ cd K
   $ curl -O krypto.ninja/Makefile
   $ make install
   ```
3. Open and edit the config file `K.sh`:
   ```
   $ vim K.sh
   ```

Sources: [README.md:134-151]()

### Post-Installation Configuration

After manual installation:

1. Edit `K.sh` to configure exchange API credentials and options
2. Execute the script to start the bot:
   ```
   $ ./K.sh
   ```
3. Alternatively, use `make start` to run in the background using `screen`

The template configuration file can be found at `etc/K.sh.dist`. To view the output when running in background, attach to the screen with `make screen`.

Sources: [README.md:155-168](), [etc/K.sh.dist:1-111]()

## Containerized Deployment

### Docker Installation

To deploy using Docker:

1. Install [Docker](https://www.docker.com/) for your system
2. Copy the [Dockerfile](https://raw.githubusercontent.com/ctubio/Krypto-trading-bot/master/etc/Dockerfile) into a new directory
3. Edit the environment variables (named `API_*`) in the Dockerfile to match your configuration
4. Build and run the container:
   ```
   $ cd path/to/Dockerfile
   $ docker build --no-cache -t ksh .
   $ docker run -p 3000:3000 --name Ksh -t -d ksh
   ```

For data persistence, mount a local folder into the container's `/data` folder:
```
$ docker run -p 3000:3000 -v /path/to/data:/data --name Ksh -t -d ksh
```

Sources: [README.md:104-106](), [etc/README.md:7-26]()

### Vagrant VM Installation

To create a portable development environment:

1. Install [VirtualBox](https://www.virtualbox.org/wiki/Downloads) and [Vagrant](https://www.vagrantup.com/downloads.html)
2. Navigate to your K directory and copy the Vagrantfile:
   ```
   $ cd path/to/K
   $ cp etc/Vagrantfile Vagrantfile
   $ vagrant up
   $ vagrant ssh
   ```

This creates a fully configured virtual machine with all dependencies pre-installed.

Sources: [etc/README.md:27-35]()

## Deployment Architecture

The following diagram illustrates how the components of Krypto-trading-bot interact when deployed:

```mermaid
graph TD
    subgraph "Runtime Components"
        Config["Configuration (K.sh)"]
        Binary["K Binary Executable"]
        Database["SQLite Database\n/var/lib/K/db/K-*.db"]
        WebUI["Web UI\n(Port 3000)"]
        
        Config --> Binary
        Binary --> Database
        Binary --> WebUI
    end
    
    subgraph "External Systems"
        Exchange["Exchange APIs"]
        Browser["Web Browser"]
        
        Binary <--> Exchange
        WebUI <--> Browser
    end
    
    subgraph "File System Structure"
        HomeDir["K_HOME\n(/var/lib/K)"]
        CacheDir["Cache Directory\n/var/lib/K/cache"]
        DbDir["Database Directory\n/var/lib/K/db"]
        
        HomeDir --> CacheDir
        HomeDir --> DbDir
        DbDir --> Database
    end
```

Sources: [Makefile:33-35](), [README.md:232-247](), [src/lib/Krypto.ninja-apis.h:330-366]()

## Platform-Specific Deployment

### Windows Installation

Windows deployment requires additional steps:

1. Ensure your target machine has Windows 7 or greater
2. Install [MSYS2](https://www.msys2.org/)
3. Use MSYS2 Terminal to install `make`:
   ```
   $ pacman -S make
   ```
4. Proceed with the standard manual installation method

Sources: [README.md:108-113](), [src/lib/Krypto.ninja-lang.h:29-44]()

### macOS and Linux Deployment

macOS and Linux deployments follow the standard installation procedures described in the Manual Deployment section. The build system automatically detects the platform and builds with appropriate options.

```mermaid
flowchart LR
    subgraph "Build System Detection"
        Make["Makefile"]
        CHOST["CHOST Detection\nLine 24-25"]
        BuildDir["Build Directory Creation\nLine 31"]
        
        Make --> CHOST
        CHOST --> BuildDir
    end
    
    subgraph "Platform-Specific Builds"
        Linux["Linux Build\nLines 166-177"]
        Darwin["macOS Build\nLines 179-182"]
        Win32["Windows Build\nLines 184-188"]
        
        BuildDir --> Linux
        BuildDir --> Darwin
        BuildDir --> Win32
    end
    
    subgraph "Installation"
        SystemInstall["System Installation\nLines 204-215"]
        
        Linux --> SystemInstall
        Darwin --> SystemInstall
        Win32 --> SystemInstall
    end
```

Sources: [Makefile:17-188](), [Makefile:204-215]()

## Multiple Instances Deployment

Krypto-trading-bot supports running multiple instances on a single machine:

1. Create a new config file:
   ```
   $ cp etc/K.sh.dist X.sh && chmod +x X.sh
   ```
2. Edit the new config file:
   ```
   $ vim X.sh
   ```
3. Run the new instance:
   ```
   $ ./X.sh
   ```
   or in the background:
   ```
   $ K=X.sh make start
   ```

The environment variable `K` specifies the filename of the config file you want to use. You can also manage all instances using:
- `make startall` - start all instances
- `make stopall` - stop all instances
- `make restartall` - restart all instances

Note: Config files with filenames starting with underscore "_" will be skipped by these commands.

Sources: [README.md:200-219](), [Makefile:235-252]()

## Deployment Configuration

The configuration file `K.sh` is a shell script that defines environment variables and executes the bot binary with appropriate arguments. The main components of this file are:

| Section | Purpose | Example |
|---------|---------|---------|
| K_BINARY_FILE | Specifies the executable file | `K_BINARY_FILE="K-trading-bot"` |
| OPTIONAL_ARGUMENTS | Command-line arguments | `OPTIONAL_ARGUMENTS="--colors --naked --heartbeat"` |
| API_EXCHANGE | Exchange to connect to | `API_EXCHANGE="COINBASE"` |
| API_CURRENCY | Currency pair to trade | `API_CURRENCY="BTC/EUR"` |
| API_KEY | API key for authentication | `API_KEY="cdp_exampleapikey"` |
| API_SECRET | API secret for authentication | `API_SECRET="exampleapisecret"` |
| API_KEY_ID | API key ID (for some exchanges) | `API_KEY_ID="exampleapikeyid"` |

The executable is then run with these parameters at the end of the file.

Sources: [etc/K.sh.dist:1-111](), [README.md:155-168]()

## Build Process

The build process is managed by the Makefile and varies depending on the target platform:

```mermaid
flowchart TD
    subgraph "Build Process"
        Make["make command"]
        
        Make --> MakeLib["make lib\nCompile Dependencies"]
        Make --> MakeSrc["make src\nCompile Source Code"]
        Make --> MakeInstall["make install\nInstall Binaries"]
        
        MakeLib --> Zlib["zlib"]
        MakeLib --> OpenSSL["OpenSSL"]
        MakeLib --> Curl["cURL"]
        MakeLib --> SQLite["SQLite"]
        MakeLib --> JSON["JSON Library"]
        MakeLib --> UV["libuv (Windows/macOS)"]
        
        MakeSrc --> DetectOS["Detect OS"]
        DetectOS --> CompileLinux["Compile for Linux"]
        DetectOS --> CompileDarwin["Compile for macOS"]
        DetectOS --> CompileWin32["Compile for Windows"]
        
        CompileLinux --> BinaryOutput["K Binary"]
        CompileDarwin --> BinaryOutput
        CompileWin32 --> BinaryOutput
        
        MakeInstall --> MakeDownload["Download Pre-built Binaries"]
        MakeInstall --> SystemInstall["Install to /usr/local/bin"]
        
        BinaryOutput --> SystemInstall
        MakeDownload --> SystemInstall
    end
```

Sources: [Makefile:79-230](), [src/lib/Makefile:1-129]()

## Database Configuration

Krypto-trading-bot uses SQLite databases for persistence:

- Each currency pair of each exchange uses a different database file
- Database files are located at `/var/lib/K/db/K-*.db*`
- WAL (Write-Ahead Logging) mode is enabled for improved performance
- Database files can be copied for migration or backup
- An in-memory database option is available with `--database=:memory:`

Note that even when using an in-memory database, quoting parameters are always loaded from and saved to the file database.

Sources: [README.md:232-247](), [src/lib/Krypto.ninja-bots.h:527-541]()

## Security Considerations

When deploying Krypto-trading-bot, consider these security aspects:

1. API keys and secrets are sensitive - never share them
2. SSL/TLS can be configured for the web interface:
   - Use your own certificate with `--ssl-crt` and `--ssl-key` arguments
   - The built-in certificate is insecure and requires manual authorization
   - HTTP-only mode is available with `--without-ssl`
3. HTTP Basic Authentication can be used with `--user` and `--pass`
4. IP whitelisting can restrict access with the `--whitelist` argument

Sources: [README.md:176-182](), [src/lib/Krypto.ninja-bots.h:363-379]()

## Upgrade Process

To upgrade an existing installation:

### For ZIP Installation
```
$ make reinstall
```

### For Git Installation
1. Check for new upgrades:
   ```
   $ make diff
   ```
2. Perform the upgrade:
   ```
   $ make upgrade
   ```
   or directly:
   ```
   $ make reinstall
   ```

After upgrading, restart any running instances with:
```
$ make restart
```
or
```
$ make restartall
```

Sources: [README.md:182-198](), [Makefile:229-234](), [Makefile:242-252]()

## Troubleshooting

Common issues that may arise during deployment:

1. If there is no wallet data on a given exchange, double-check the currency symbols with `--list` argument
2. SSL certificate issues may require manual authorization in your browser
3. Path issues can be resolved by adding `/usr/local/bin` to your PATH
4. Build errors may occur if GCC/G++ version is below v12 (see Makefile line 35)

For further help, consult the output of:
```
$ ./K.sh --help
```
or
```
$ make help
```

Sources: [README.md:170-177](), [Makefile:35-38](), [Makefile:80-126]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [etc/README.md](etc/README.md)
- [src/bin/+portfolios/+portfolios.main.h](src/bin/+portfolios/+portfolios.main.h)
- [src/bin/scaling-bot/scaling-bot.data.h](src/bin/scaling-bot/scaling-bot.data.h)
- [src/bin/scaling-bot/scaling-bot.main.h](src/bin/scaling-bot/scaling-bot.main.h)
- [src/bin/stable--bot/stable--bot.data.h](src/bin/stable--bot/stable--bot.data.h)
- [src/bin/stable--bot/stable--bot.main.h](src/bin/stable--bot/stable--bot.main.h)
- [src/bin/trading-bot/trading-bot.data.h](src/bin/trading-bot/trading-bot.data.h)
- [src/bin/trading-bot/trading-bot.main.h](src/bin/trading-bot/trading-bot.main.h)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-client/www/js/Models.ts](src/lib/Krypto.ninja-client/www/js/Models.ts)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



This page explains how to configure Krypto-trading-bot for different environments, exchanges, and trading strategies. Configuration in this system happens at multiple levels - from initial setup files to command-line arguments to persistent database parameters. For information about building and installing the system, see [Building and Installation](#3).

## Configuration Overview

The Krypto-trading-bot system uses a layered configuration approach where settings are defined in several places:

```mermaid
flowchart TD
    K["K.sh Script"]
    CmdLine["Command-line Arguments"]
    DB["Database Parameters"]
    
    K -->|"Executes with"| CmdLine
    CmdLine -->|"Starts"| Bot["Bot Instance"]
    DB -->|"Persists settings for"| Bot
    Bot -->|"Writes changes to"| DB
```

Sources: [etc/K.sh.dist](), [Makefile:125-146](), [README.md:155-164]()

## K.sh Configuration Script

The primary configuration file is `K.sh`, which is created during installation based on the template `etc/K.sh.dist`. This shell script sets up basic configuration and launches the appropriate binary.

```mermaid
flowchart LR
    KScript["K.sh Script"]
    
    subgraph "Bot Selection"
        BinaryFile["K_BINARY_FILE"]
        TP["K-trading-bot"]
        PF["K-+portfolios"]
        HW["K-hello-world"]
        SB["K-scaling-bot"]
        ST["K-stable--bot"]
    end
    
    subgraph "API Configuration"
        ApiExch["API_EXCHANGE"]
        ApiCurr["API_CURRENCY"]
        ApiKey["API_KEY"]
        ApiSecret["API_SECRET"]
        ApiKeyId["API_KEY_ID"]
    end
    
    subgraph "Runtime Settings"
        OptArgs["OPTIONAL_ARGUMENTS"]
    end
    
    KScript --> BinaryFile
    BinaryFile --> TP
    BinaryFile --> PF
    BinaryFile --> HW
    BinaryFile --> SB
    BinaryFile --> ST
    
    KScript --> ApiExch
    KScript --> ApiCurr
    KScript --> ApiKey
    KScript --> ApiSecret
    KScript --> ApiKeyId
    
    KScript --> OptArgs
```

Sources: [etc/K.sh.dist:21-27](), [etc/K.sh.dist:37-38](), [etc/K.sh.dist:47-60](), [etc/K.sh.dist:66](), [etc/K.sh.dist:74](), [etc/K.sh.dist:81](), [etc/K.sh.dist:91]()

### K.sh Configuration Variables

| Variable | Description | Example |
|----------|-------------|---------|
| K_BINARY_FILE | The executable bot binary | "K-trading-bot" |
| OPTIONAL_ARGUMENTS | Default command-line arguments | "--colors --naked --heartbeat" |
| API_EXCHANGE | Exchange name (must match one of the supported exchanges) | "COINBASE" |
| API_CURRENCY | Trading pair in format "AAA/ZZZ" | "BTC/EUR" |
| API_KEY | API key for the exchange (never share!) | "cdp_exampleapikey" |
| API_SECRET | API secret for the exchange (never share!) | "-----BEGIN EC PRIVATE KEY-----\n..." |
| API_KEY_ID | API key ID for COINBASE/KUCOIN only | "exampleapikeyid" |

Sources: [etc/K.sh.dist:23-27](), [etc/K.sh.dist:38](), [etc/K.sh.dist:47-60](), [etc/K.sh.dist:66](), [etc/K.sh.dist:74](), [etc/K.sh.dist:81](), [etc/K.sh.dist:91]()

### Multiple Configuration Files

You can create multiple `*.sh` configuration files to run different instances of the bot:

```bash
cp etc/K.sh.dist X.sh && chmod +x X.sh
vim X.sh   # Edit configuration variables
./X.sh     # Run directly
# OR
K=X.sh make start  # Run in the background
```

Sources: [README.md:200-218](), [etc/K.sh.dist:108-110]()

## Command-line Arguments

Krypto-trading-bot supports a wide range of command-line arguments that can be passed directly or via the `OPTIONAL_ARGUMENTS` variable in the K.sh file.

```mermaid
flowchart TD
    CmdArgs["Command-line Arguments"]
    
    subgraph "Information"
        Help["--help"]
        Version["--version"]
        Latency["--latency"]
        List["--list"]
    end
    
    subgraph "Credentials"
        Exchange["--exchange"]
        Currency["--currency"]
        ApiKey["--apikey"]
        Secret["--secret"]
        ApiKeyId["--apikeyid"]
    end
    
    subgraph "Network/Web UI"
        Port["--port"]
        SSL["--ssl-crt, --ssl-key"]
        Auth["--user, --pass"]
        Interface["--interface"]
        Ipv6["--ipv6"]
        WithoutSsl["--without-ssl"]
        Whitelist["--whitelist"]
    end
    
    subgraph "Data/Performance"
        Database["--database"]
        MarketLimit["--market-limit"]
        Lifetime["--lifetime"]
    end
    
    subgraph "Display"
        Colors["--colors"]
        Naked["--naked"]
        Heartbeat["--heartbeat"]
        Debug["--debug*"]
    end
    
    CmdArgs --> Help
    CmdArgs --> Version
    CmdArgs --> Latency
    CmdArgs --> List
    
    CmdArgs --> Exchange
    CmdArgs --> Currency
    CmdArgs --> ApiKey
    CmdArgs --> Secret
    CmdArgs --> ApiKeyId
    
    CmdArgs --> Port
    CmdArgs --> SSL
    CmdArgs --> Auth
    CmdArgs --> Interface
    CmdArgs --> Ipv6
    CmdArgs --> WithoutSsl
    CmdArgs --> Whitelist
    
    CmdArgs --> Database
    CmdArgs --> MarketLimit
    CmdArgs --> Lifetime
    
    CmdArgs --> Colors
    CmdArgs --> Naked
    CmdArgs --> Heartbeat
    CmdArgs --> Debug
```

Sources: [src/lib/Krypto.ninja-bots.h:342-403](), [Makefile:81-121]()

### Common Command-line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| --help | Display help information and exit | |
| --version | Display version information and exit | |
| --exchange | Set exchange for trading (required) | |
| --currency | Set currency pair for trading (required) | |
| --apikey | Set API key for trading (required) | |
| --secret | Set API secret for trading (required) | |
| --apikeyid | Set API key ID (for some exchanges) | |
| --port | Set port for the web UI | 3000 |
| --user, --pass | Set credentials for web UI authentication | |
| --database | Set custom database path or use ":memory:" | `K_HOME/db/K-*.db` |
| --market-limit | Set maximum market levels in memory | 321 |
| --colors | Use colored output in terminal | |
| --naked | Don't display CLI interface, print to stdout | |
| --heartbeat | Show detailed output about important data | |
| --debug | Show detailed output about everything | |

Sources: [src/lib/Krypto.ninja-bots.h:342-403](), [Makefile:81-121](), [src/lib/Krypto.ninja-bots.h:526-541]()

## Database Configuration

Krypto-trading-bot uses SQLite databases to store settings, orders, and other persistent data.

```mermaid
flowchart TD
    DB["Database Files"]
    DbFile["K_HOME/db/K-*.db*"]
    ExchangeDb["Exchange-specific DB"]
    MemDb["In-memory Database"]
    
    DB --> DbFile
    DbFile --> ExchangeDb
    DB --> MemDb
    
    ExchangeDb -->|"Format"| DbFormat["K-{exchange}.{base}.{quote}.db"]
    MemDb -->|"Special argument"| MemArg["--database=:memory:"]
```

Sources: [README.md:232-246](), [src/lib/Krypto.ninja-bots.h:530-541]()

### Database Location and Format

By default, database files are stored in `/var/lib/K/db/` with filenames following the pattern `K-{exchange}.{base}.{quote}.db`. Each currency pair on each exchange uses a separate SQLite database file.

You can specify a custom database location using the `--database` argument:

```bash
./K.sh --database=/path/to/custom.db
# OR for in-memory database (no persistence)
./K.sh --database=:memory:
```

Even when using an in-memory database, quoting parameters are always loaded from and saved to the persistent file database.

Sources: [README.md:232-246](), [src/lib/Krypto.ninja-bots.h:530-541]()

## Bot-specific Configuration

Each bot type has specific configuration parameters suited to its trading strategy.

### Trading Bot Configuration

The Trading Bot uses the most complex configuration, managed through the `QuotingParams` class.

```mermaid
flowchart TD
    QuotingParams["QuotingParams"]
    
    subgraph "Width and Size Parameters"
        WidthPing["widthPing"]
        WidthPong["widthPong"]
        BestWidth["bestWidth"]
        BuySize["buySize/sellSize"]
    end
    
    subgraph "Quoting Strategy"
        Mode["mode (QuotingMode)"]
        Safety["safety (QuotingSafety)"]
        PingAt["pingAt"]
        PongAt["pongAt"]
        FvModel["fvModel (FairValueModel)"]
    end
    
    subgraph "Position Management"
        TargetBasePos["targetBasePosition"]
        PosDivergence["positionDivergence"]
        AutoPosMode["autoPositionMode"]
        APR["aggressivePositionRebalancing"]
    end
    
    subgraph "Protection Parameters"
        ProtectionEWMA["protectionEwmaWidthPing"]
        StdevProtection["quotingStdevProtection"]
        TrendProtection["quotingEwmaTrendProtection"]
    end
    
    QuotingParams --> WidthPing
    QuotingParams --> WidthPong
    QuotingParams --> BestWidth
    QuotingParams --> BuySize
    
    QuotingParams --> Mode
    QuotingParams --> Safety
    QuotingParams --> PingAt
    QuotingParams --> PongAt
    QuotingParams --> FvModel
    
    QuotingParams --> TargetBasePos
    QuotingParams --> PosDivergence
    QuotingParams --> AutoPosMode
    QuotingParams --> APR
    
    QuotingParams --> ProtectionEWMA
    QuotingParams --> StdevProtection
    QuotingParams --> TrendProtection
```

Sources: [src/bin/trading-bot/trading-bot.data.h:45-230](), [src/bin/trading-bot/trading-bot.main.h:1-146]()

Trading Bot parameters are configured through the web UI and stored in the database. The key parameter groups include:

| Parameter Group | Description | Examples |
|-----------------|-------------|----------|
| Width and Size | Controls order placement distances and sizes | widthPing, widthPong, buySize, sellSize |
| Quoting Strategy | Defines how quotes are placed and managed | mode, safety, pingAt, pongAt |
| Position Management | Manages target position and rebalancing | targetBasePosition, autoPositionMode |
| Protection | Implements safety mechanisms | quotingStdevProtection, protectionEwmaWidthPing |
| EWMA Parameters | Exponential moving averages for market analysis | veryLongEwmaPeriods, longEwmaPeriods |

Additional command-line options specific to the Trading Bot:

| Argument | Description | Default |
|----------|-------------|---------|
| --maker-fee | Custom percentage of maker fee | 0 |
| --taker-fee | Custom percentage of taker fee | 0 |
| --min-size | Custom minimum order size | 0 |
| --wallet-limit | Limit wallet balance used for trading | 0 (full balance) |

Sources: [src/bin/trading-bot/trading-bot.data.h:45-230](), [src/bin/trading-bot/trading-bot.main.h:19-25]()

### Scaling Bot Configuration

The Scaling Bot is designed to open/close positions while price decrements/increments. It's configured primarily through command-line arguments.

```mermaid
flowchart TD
    ScalingConfig["Scaling Bot Configuration"]
    
    subgraph "Order Parameters"
        BidsSize["--bids-size"]
        AsksSize["--asks-size"]
        PingWidth["--ping-width"]
        PongWidth["--pong-width"]
    end
    
    subgraph "Trading Controls"
        PongScale["--pong-scale"]
        QuitAfter["--quit-after"]
    end
    
    subgraph "Market Conditions"
        WaitWidth["--wait-width"]
        WaitPrice["--wait-price"]
        TimePrice["--time-price"]
    end
    
    ScalingConfig --> BidsSize
    ScalingConfig --> AsksSize
    ScalingConfig --> PingWidth
    ScalingConfig --> PongWidth
    
    ScalingConfig --> PongScale
    ScalingConfig --> QuitAfter
    
    ScalingConfig --> WaitWidth
    ScalingConfig --> WaitPrice
    ScalingConfig --> TimePrice
```

Sources: [src/bin/scaling-bot/scaling-bot.main.h:17-96](), [src/bin/scaling-bot/scaling-bot.data.h:5-376]()

Key command-line arguments for the Scaling Bot:

| Argument | Description | Default |
|----------|-------------|---------|
| --bids-size | Size in base currency for ping bid orders | 0 |
| --asks-size | Size in base currency for ping ask orders | 0 |
| --ping-width | Price width to place pings away from fair value | 0 |
| --pong-width | Price width to place pongs away from pings | 0 |
| --pong-scale | Place new pongs away from last pongs | Off |
| --quit-after | Number of filled pings before quitting | 0 (unlimited) |
| --wait-width | Price width from last pong before start | 0 |
| --wait-price | Fair value price deviation before start | 0 |
| --time-price | Seconds to measure price deviation | 0 |

Sources: [src/bin/scaling-bot/scaling-bot.main.h:17-96]()

### Stable Bot Configuration

The Stable Bot is designed for flat markets with constant buy/sell prices. It's configured through simple command-line arguments.

```mermaid
flowchart TD
    StableConfig["Stable Bot Configuration"]
    
    OrderSize["--order-size"]
    AskPrice["--ask-price"]
    BidPrice["--bid-price"]
    
    StableConfig --> OrderSize
    StableConfig --> AskPrice
    StableConfig --> BidPrice
```

Sources: [src/bin/stable--bot/stable--bot.main.h:1-45](), [src/bin/stable--bot/stable--bot.data.h:1-238]()

Key command-line arguments for the Stable Bot:

| Argument | Description | Default |
|----------|-------------|---------|
| --order-size | Size in base currency for orders | 0 |
| --ask-price | Price for ask orders | 0 |
| --bid-price | Price for bid orders | 0 |

Sources: [src/bin/stable--bot/stable--bot.main.h:17-40]()

### Portfolios Bot Configuration

The Portfolios Bot shows all balances from one exchange. It has minimal configuration beyond the standard exchange connection parameters.

Sources: [src/bin/+portfolios/+portfolios.main.h:1-80]()

## Configuration Examples

### Basic Trading Bot Configuration

```bash
# In K.sh
K_BINARY_FILE="K-trading-bot"
API_EXCHANGE="COINBASE"
API_CURRENCY="BTC/USD"
API_KEY="your_api_key"
API_SECRET="your_api_secret"
API_KEY_ID="your_api_key_id"
OPTIONAL_ARGUMENTS="--colors --heartbeat"
```

### Scaling Bot with Custom Parameters

```bash
# In scaling.sh
K_BINARY_FILE="K-scaling-bot"
API_EXCHANGE="BINANCE"
API_CURRENCY="ETH/BTC"
API_KEY="your_api_key"
API_SECRET="your_api_secret"
OPTIONAL_ARGUMENTS="--colors --bids-size 0.1 --asks-size 0.1 --ping-width 10 --pong-width 5 --pong-scale"
```

### Stable Bot Configuration

```bash
# In stable.sh
K_BINARY_FILE="K-stable--bot"
API_EXCHANGE="KRAKEN"
API_CURRENCY="XRP/EUR"
API_KEY="your_api_key"
API_SECRET="your_api_secret"
OPTIONAL_ARGUMENTS="--colors --order-size 100 --ask-price 0.55 --bid-price 0.45"
```

### In-Memory Database with Custom Port

```bash
# In memory.sh
K_BINARY_FILE="K-trading-bot"
API_EXCHANGE="COINBASE"
API_CURRENCY="BTC/USD"
API_KEY="your_api_key"
API_SECRET="your_api_secret"
OPTIONAL_ARGUMENTS="--colors --database=:memory: --port 3001"
```

Sources: [etc/K.sh.dist:23-105](), [src/bin/trading-bot/trading-bot.main.h:1-146](), [src/bin/scaling-bot/scaling-bot.main.h:1-133](), [src/bin/stable--bot/stable--bot.main.h:1-45]()

---

# Page: Trading Bots

# Trading Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/+portfolios/+portfolios.client/Client.ts](src/bin/+portfolios/+portfolios.client/Client.ts)
- [src/bin/+portfolios/+portfolios.client/Orders.ts](src/bin/+portfolios/+portfolios.client/Orders.ts)
- [src/bin/+portfolios/+portfolios.client/Settings.ts](src/bin/+portfolios/+portfolios.client/Settings.ts)
- [src/bin/+portfolios/+portfolios.data.h](src/bin/+portfolios/+portfolios.data.h)
- [src/bin/+portfolios/+portfolios.main.h](src/bin/+portfolios/+portfolios.main.h)
- [src/bin/scaling-bot/scaling-bot.data.h](src/bin/scaling-bot/scaling-bot.data.h)
- [src/bin/scaling-bot/scaling-bot.main.h](src/bin/scaling-bot/scaling-bot.main.h)
- [src/bin/stable--bot/stable--bot.data.h](src/bin/stable--bot/stable--bot.data.h)
- [src/bin/stable--bot/stable--bot.main.h](src/bin/stable--bot/stable--bot.main.h)
- [src/bin/trading-bot/trading-bot.data.h](src/bin/trading-bot/trading-bot.data.h)
- [src/bin/trading-bot/trading-bot.main.h](src/bin/trading-bot/trading-bot.main.h)
- [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss](src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss)
- [src/lib/Krypto.ninja-client/www/css/bootstrap.scss](src/lib/Krypto.ninja-client/www/css/bootstrap.scss)
- [src/lib/Krypto.ninja-client/www/js/Models.ts](src/lib/Krypto.ninja-client/www/js/Models.ts)

</details>



This page provides a comprehensive overview of the different trading bot implementations available in the Krypto-trading-bot platform. Each bot is designed for a specific trading strategy, from complex market making to simple fixed-price trading. For information about exchange connectivity and API integration, see [Gateway Architecture](#2.2).

## Bot Hierarchy

All trading bots in the system inherit from the `KryptoNinja` base class, which provides common functionality including event handling, display, and argument parsing. Each bot contains an `Engine` class that implements its specific trading logic.

### Bot Class Hierarchy Diagram

```mermaid
classDiagram
    KryptoNinja <|-- TradingBot
    KryptoNinja <|-- ScalingBot
    KryptoNinja <|-- StableBot
    KryptoNinja <|-- Portfolios
    
    TradingBot *-- "tribeca::Engine" : contains
    ScalingBot *-- "analpaper::Engine" : contains
    StableBot *-- "analpaper::Engine" : contains
    Portfolios *-- "analpaper::Engine" : contains
    
    class KryptoNinja {
        +display()
        +events()
        +arguments()
    }
    
    class TradingBot {
        +tribeca::Engine engine
        +terminal()
    }
    
    class ScalingBot {
        +analpaper::Engine engine
        +terminal()
    }
    
    class StableBot {
        +analpaper::Engine engine
    }
    
    class Portfolios {
        +analpaper::Engine engine
        +terminal()
    }
```

Sources: 
- [src/bin/trading-bot/trading-bot.main.h:1-30]()
- [src/bin/scaling-bot/scaling-bot.main.h:1-99]()
- [src/bin/stable--bot/stable--bot.main.h:1-44]()
- [src/bin/+portfolios/+portfolios.main.h:1-17]()

## Common Engine Architecture

Although each bot implements different trading strategies, all bot engines follow a similar architecture with these key components:

### Generic Bot Engine Architecture Diagram

```mermaid
graph TB
    subgraph "Bot Engine"
        Engine["Engine Class"]
        MarketLevels["Market Levels"]
        Orders["Orders Management"]
        Wallet["Wallet Tracking"]
        Broker["Broker"]
        AntonioCalculon["Quote Calculator"]
    end
    
    Exchange["Exchange Gateway"] --> Engine
    Engine --> MarketLevels
    Engine --> Orders
    Engine --> Wallet
    Engine --> Broker
    
    MarketLevels --> AntonioCalculon
    Wallet --> AntonioCalculon
    Broker --> AntonioCalculon
    
    AntonioCalculon --> Broker
    Broker --> Orders
    Orders --> Exchange
```

Sources:
- [src/bin/trading-bot/trading-bot.data.h:374-501]()
- [src/bin/scaling-bot/scaling-bot.data.h:587-632]()
- [src/bin/stable--bot/stable--bot.data.h:327-367]()
- [src/bin/+portfolios/+portfolios.data.h:490-523]()

### Event-Driven Processing

All bot engines implement an event-driven architecture, handling these key events:

| Event Type | Description | Handler |
|------------|-------------|---------|
| `Connectivity` | Exchange connection status | `read(Connectivity)` |
| `Wallet` | Balance updates | `read(Wallet)` |
| `Levels` | Order book updates | `read(Levels)` |
| `Order` | Order status changes | `read(Order)` |
| `Trade` | Market trade updates | `read(Trade)` (TradingBot only) |
| `Timer` | Periodic processing | `timer_1s(tick)` |

The engine processes these events to update its internal state and execute trading decisions.

Sources:
- [src/bin/trading-bot/trading-bot.main.h:8-17]()
- [src/bin/scaling-bot/scaling-bot.main.h:8-16]()
- [src/bin/stable--bot/stable--bot.main.h:8-15]()
- [src/bin/+portfolios/+portfolios.main.h:8-14]()

## TradingBot (Complex Market Making)

The TradingBot is the most sophisticated implementation, providing complex market making with numerous configurable parameters. It operates using fair value calculations, EWMA trends, safety mechanisms, and various quoting modes.

### TradingBot Component Structure Diagram

```mermaid
classDiagram
    class tribeca::Engine {
        +MarketLevels levels
        +Orders orders
        +Wallets wallet
        +Broker broker
        +QuotingParams qp
        +MarketStats stats
        +read(Connectivity)
        +read(Wallet)
        +read(Levels)
        +read(Order)
        +read(Trade)
        +timer_1s()
        +quit()
    }
    
    class QuotingParams {
        +QuotingMode mode
        +QuotingSafety safety
        +FairValueModel fvModel
        +AutoPositionMode autoPositionMode
        +PingAt pingAt
        +PongAt pongAt
        +STDEV quotingStdevProtection
        +... (many other parameters)
    }
    
    class MarketLevels {
        +Price fairValue
        +LevelsDiff diff
        +MarketStats stats
        +calcFairValue()
        +calcQuotesWidth()
    }
    
    class Broker {
        +Semaphore semaphore
        +AntonioCalculon quotes
        +calcQuotes()
        +quote2orders()
    }
    
    class MarketStats {
        +Ewma ewma
        +Stdevs stdev
        +MarketTakers takerTrades
    }
    
    tribeca::Engine *-- MarketLevels
    tribeca::Engine *-- Broker
    tribeca::Engine *-- QuotingParams
    tribeca::Engine *-- MarketStats
    MarketLevels *-- MarketStats
```

Sources:
- [src/bin/trading-bot/trading-bot.data.h:4-44]()
- [src/bin/trading-bot/trading-bot.data.h:45-230]()
- [src/bin/trading-bot/trading-bot.data.h:760-837]()
- [src/bin/trading-bot/trading-bot.data.h:657-682]()

### Quoting Modes

The TradingBot supports multiple quoting modes, each implementing a different market making strategy:

| Mode | Description |
|------|-------------|
| Top | Places orders at the top (most competitive) price level of the order book |
| Mid | Places orders at the mid-point between best bid and best ask |
| Join | Joins existing orders in the book at their price levels |
| InverseJoin | Inverse of Join mode |
| InverseTop | Inverse of Top mode |
| HamelinRat | Advanced custom quoting strategy with special logic |
| Depth | Uses order book depth for price determination |

Sources:
- [src/bin/trading-bot/trading-bot.data.h:5-7]()

### Safety Mechanisms

Multiple safety mechanisms are available to control risk:

| Safety Mode | Description |
|-------------|-------------|
| Off | No safety mechanisms, continuously quotes |
| PingPong | Basic trading strategy, places a pong after a ping is filled |
| PingPoing | Variant of PingPong with different behavior |
| Boomerang | Advanced safety with return to original position logic |
| AK47 | Aggressive safety mechanism with rapid order placement |

Sources:
- [src/bin/trading-bot/trading-bot.data.h:11-13]()

### EWMA Calculations

The TradingBot uses Exponentially Weighted Moving Averages (EWMA) for various calculations:

```mermaid
graph TD
    FairValue["Fair Value Data"] --> EWMA["EWMA Calculation"]
    EWMA --> VeryLong["Very Long EWMA"]
    EWMA --> Long["Long EWMA"]
    EWMA --> Medium["Medium EWMA"]
    EWMA --> Short["Short EWMA"]
    EWMA --> ExtraShort["Extra Short EWMA"]
    EWMA --> UltraShort["Ultra Short EWMA"]
    
    VeryLong --> Trend["Trend Detection"]
    Long --> Trend
    Medium --> Trend
    Short --> Trend
    ExtraShort --> Trend
    UltraShort --> Trend
    
    Trend --> PositionMgmt["Position Management"]
    Trend --> QuoteAdjustment["Quote Adjustment"]
```

Sources:
- [src/bin/trading-bot/trading-bot.data.h:523-647]()

## ScalingBot (Incremental Scaling)

The ScalingBot implements an incremental position scaling strategy, placing "ping" orders at a specified distance from fair value, and when filled, placing "pong" orders to capture profit or exit positions.

### ScalingBot Ping-Pong Strategy Diagram

```mermaid
graph TD
    A["Market Data"] --> B["Calculate Fair Value"]
    B --> C{"Configure Trading Sides"}
    C -->|"bids-size > 0"| D["Place Ping Bid Orders"]
    C -->|"asks-size > 0"| E["Place Ping Ask Orders"]
    D --> F["Wait for Ping Fill"]
    E --> G["Wait for Ping Fill"]
    F -->|"Filled"| H["Place Pong Ask Order"]
    G -->|"Filled"| I["Place Pong Bid Order"]
    H --> J["Wait for Pong Fill"]
    I --> K["Wait for Pong Fill"]
    J -->|"Filled"| L["Profit Realized"]
    K -->|"Filled"| M["Profit Realized"]
    L --> D
    M --> E
```

Sources:
- [src/bin/scaling-bot/scaling-bot.data.h:5-43]()
- [src/bin/scaling-bot/scaling-bot.data.h:80-92]()
- [src/bin/scaling-bot/scaling-bot.data.h:508-523]()

### Key Components

| Component | Description |
|-----------|-------------|
| Pongs | Tracks maximum bid and minimum ask prices for pong orders |
| Orders | Processes order updates and calculates appropriate pong prices |
| Deviation | Monitors price deviation to control trading activity |
| AntonioCalculon | Quote calculator that determines order prices and sizes |
| Broker | Manages order placement, replacement, and cancellation |

Sources:
- [src/bin/scaling-bot/scaling-bot.data.h:5-43]()
- [src/bin/scaling-bot/scaling-bot.data.h:45-93]()
- [src/bin/scaling-bot/scaling-bot.data.h:95-138]()
- [src/bin/scaling-bot/scaling-bot.data.h:229-388]()
- [src/bin/scaling-bot/scaling-bot.data.h:426-585]()

### Configuration Parameters

The ScalingBot has several key configuration parameters:

| Parameter | Description |
|-----------|-------------|
| bids-size | Size of bid (buy) orders to place |
| asks-size | Size of ask (sell) orders to place |
| ping-width | Price distance from fair value for ping orders |
| pong-width | Price distance for pong orders from ping orders |
| pong-scale | When enabled, places new pongs relative to existing pongs |
| wait-width | Minimum price separation between orders |
| wait-price | Required price deviation before trading |
| time-price | Time window for price deviation measurement |

Sources:
- [src/bin/scaling-bot/scaling-bot.main.h:18-30]()
- [src/bin/scaling-bot/scaling-bot.main.h:32-97]()

## StableBot (Fixed Price Trading)

The StableBot is a simpler implementation that places orders at fixed, predefined prices regardless of market movement. It's useful for executing trades at specific price levels.

### StableBot Architecture Diagram

```mermaid
classDiagram
    class Engine {
        +Orders orders
        +MarketLevels levels
        +Wallets wallet
        +Broker broker
        +read(Connectivity)
        +read(Wallet)
        +read(Levels)
        +read(Order)
        +timer_1s()
        +quit()
    }
    
    class AntonioCalculon {
        +Quote bid
        +Quote ask
        +calcQuotes()
        +applyStableSide()
        +applyBestWidth()
        +applyRoundPrice()
        +applyRoundSize()
        +applyDepleted()
    }
    
    class MarketLevels {
        +Price fairValue
        +calcFairValue()
    }
    
    class Broker {
        +Connectivity greenGateway
        +AntonioCalculon quotes
        +calcQuotes()
        +quote2orders()
    }
    
    Engine *-- MarketLevels
    Engine *-- Broker
    Broker *-- AntonioCalculon
```

Sources:
- [src/bin/stable--bot/stable--bot.data.h:327-367]()
- [src/bin/stable--bot/stable--bot.data.h:101-234]()
- [src/bin/stable--bot/stable--bot.data.h:48-99]()
- [src/bin/stable--bot/stable--bot.data.h:236-325]()

### Configuration Parameters

The StableBot has three main configuration parameters:

| Parameter | Description |
|-----------|-------------|
| order-size | Size of orders to place (in base currency) |
| ask-price | Fixed price for ask (sell) orders |
| bid-price | Fixed price for bid (buy) orders |

Sources:
- [src/bin/stable--bot/stable--bot.main.h:16-21]()
- [src/bin/stable--bot/stable--bot.main.h:22-42]()

### Quote Calculation

Unlike other bots, the StableBot's quote calculation is straightforward:

1. Use the configured fixed prices for bid and ask orders
2. Apply best width to avoid crossing the order book
3. Round prices and sizes according to exchange requirements
4. Check for sufficient funds before placing orders

Sources:
- [src/bin/stable--bot/stable--bot.data.h:136-147]()
- [src/bin/stable--bot/stable--bot.data.h:148-155]()

## Portfolios (Portfolio Management)

The Portfolios implementation is not a trading bot per se, but a portfolio management tool that tracks balances across currencies, calculates values, and provides market data visualization.

### Portfolios Architecture Diagram

```mermaid
classDiagram
    class Engine {
        +Portfolios portfolios
        +Tickers ticker
        +Wallets wallet
        +Buttons button
        +Orders orders
        +Broker broker
        +read(Connectivity)
        +read(Ticker)
        +read(Wallet)
        +read(Order)
        +timer_1s()
    }
    
    class Portfolios {
        +Settings settings
        +unordered_map~string_Portfolio~ portfolio
        +calc()
    }
    
    class Portfolio {
        +Wallet wallet
        +unordered_map~string_Price~ prices
        +Price price
    }
    
    class Settings {
        +string currency
        +bool zeroed
    }
    
    class Markets {
        +unordered_map~string_Market~ market
        +add()
        +calc()
    }
    
    Engine *-- Portfolios
    Engine *-- Tickers
    Portfolios *-- Settings
    Portfolios o-- "1..*" Portfolio
    Tickers *-- Markets
```

Sources:
- [src/bin/+portfolios/+portfolios.data.h:490-523]()
- [src/bin/+portfolios/+portfolios.data.h:67-126]()
- [src/bin/+portfolios/+portfolios.data.h:51-57]()
- [src/bin/+portfolios/+portfolios.data.h:4-49]()
- [src/bin/+portfolios/+portfolios.data.h:157-198]()

### Key Features

- **Multi-currency wallet tracking**: Monitors balances across various cryptocurrencies
- **Portfolio valuation**: Calculates total value in a selected base currency
- **Market data visualization**: Displays market data for tracked trading pairs
- **Order management**: View and manage open orders across exchanges

Sources:
- [src/bin/+portfolios/+portfolios.data.h:67-126]()
- [src/bin/+portfolios/+portfolios.data.h:157-198]()
- [src/bin/+portfolios/+portfolios.data.h:266-293]()

### Web Interface

The Portfolios implementation includes a web interface for portfolio monitoring and management:

```mermaid
graph TD
    Client["ClientComponent"] --> Settings["SettingsComponent"]
    Client --> Wallets["WalletsComponent"]
    Client --> Orders["OrdersComponent"]
    Client --> SubmitOrder["SubmitOrderComponent"]
    
    Settings --> PortfolioParams["Portfolio Parameters"]
    Orders --> OrderManagement["Order Management"]
    SubmitOrder --> NewOrders["New Order Placement"]
```

Sources:
- [src/bin/+portfolios/+portfolios.client/Client.ts:1-70]()
- [src/bin/+portfolios/+portfolios.client/Settings.ts:1-47]()
- [src/bin/+portfolios/+portfolios.client/Orders.ts:1-287]()

## Bot Strategy Comparison

Each bot is designed for different market conditions and trading goals:

| Bot | Best Used For | Key Strengths |
|-----|---------------|---------------|
| TradingBot | Active market making in liquid markets | Sophisticated strategies, extensive parameterization, multiple safety mechanisms |
| ScalingBot | Scaling into/out of positions as price moves | Gradual position building, profit capturing via ping-pong strategy |
| StableBot | Fixed price trading, limit orders at specific levels | Simplicity, predictable order placement |
| Portfolios | Portfolio monitoring and management | Multi-currency tracking, valuation in common base currency |

### Strategy Selection Guide

- **For active market making**: Use TradingBot with appropriate quoting mode for market conditions
- **For position building during trends**: Use ScalingBot to gradually scale in/out
- **For specific price targets**: Use StableBot to place orders at predetermined levels
- **For monitoring holdings across exchanges**: Use Portfolios

## Bot Events Flow

All bots follow a similar event flow pattern for processing market data and executing trades:

```mermaid
sequenceDiagram
    participant Exchange
    participant Engine
    participant MarketLevels
    participant QuoteCalculator
    participant Broker
    participant OrderManager
    
    Exchange->>Engine: Market Data
    Engine->>MarketLevels: read(Levels)
    MarketLevels->>MarketLevels: Calculate Fair Value
    Exchange->>Engine: Wallet Updates
    Engine->>Wallet: read(Wallet)
    Engine->>Broker: Trigger Quote Calculation
    Broker->>QuoteCalculator: calcQuotes()
    QuoteCalculator->>QuoteCalculator: Apply Parameters
    QuoteCalculator->>Broker: Return Quotes
    Broker->>OrderManager: Place/Replace/Cancel Orders
    OrderManager->>Exchange: Submit Orders
    Exchange->>Engine: Order Confirmations
    Engine->>OrderManager: read(Order)
```

Sources:
- [src/bin/trading-bot/trading-bot.main.h:9-16]()
- [src/bin/scaling-bot/scaling-bot.main.h:9-15]()
- [src/bin/stable--bot/stable--bot.main.h:9-14]()

## Conclusion

The Krypto-trading-bot platform provides a versatile set of trading bots suitable for different strategies and market conditions. Each bot follows a similar architectural pattern but implements different trading logic. The implementations range from simple fixed-price trading (StableBot) to complex market making (TradingBot) with numerous configuration options.

When selecting a bot, consider your trading goals, market conditions, and desired level of complexity. Each bot can be configured through command-line parameters to fine-tune its behavior for specific trading scenarios.

---

# Page: TradingBot

# TradingBot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/+portfolios/+portfolios.main.h](src/bin/+portfolios/+portfolios.main.h)
- [src/bin/scaling-bot/scaling-bot.data.h](src/bin/scaling-bot/scaling-bot.data.h)
- [src/bin/scaling-bot/scaling-bot.main.h](src/bin/scaling-bot/scaling-bot.main.h)
- [src/bin/stable--bot/stable--bot.data.h](src/bin/stable--bot/stable--bot.data.h)
- [src/bin/stable--bot/stable--bot.main.h](src/bin/stable--bot/stable--bot.main.h)
- [src/bin/trading-bot/trading-bot.data.h](src/bin/trading-bot/trading-bot.data.h)
- [src/bin/trading-bot/trading-bot.main.h](src/bin/trading-bot/trading-bot.main.h)
- [src/bin/trading-bot/trading-bot.test.h](src/bin/trading-bot/trading-bot.test.h)
- [src/lib/Krypto.ninja-client/www/js/Models.ts](src/lib/Krypto.ninja-client/www/js/Models.ts)

</details>



TradingBot is the primary trading bot implementation in the Krypto-trading-bot platform. It provides sophisticated market making capabilities using various quoting modes, position management strategies, and safety mechanisms. This documentation covers the TradingBot's architecture, components, and functionality.

For information about other bot implementations, see [ScalingBot](#4.2) for incremental position scaling or [StableBot](#4.3) for fixed price trading.

## Architecture Overview

TradingBot inherits from the KryptoNinja base class and integrates various components through the tribeca::Engine class. The engine orchestrates data flow between components and implements the bot's trading logic.

```mermaid
classDiagram
    KryptoNinja <|-- TradingBot
    TradingBot *-- "1" tribeca::Engine
    
    tribeca::Engine *-- "1" QuotingParams
    tribeca::Engine *-- "1" Orders
    tribeca::Engine *-- "1" MarketLevels
    tribeca::Engine *-- "1" Wallet
    tribeca::Engine *-- "1" Broker
    
    MarketLevels *-- "1" LevelsDiff
    MarketLevels *-- "1" MarketStats
    MarketLevels *-- "1" FairLevelsPrice
    
    MarketStats *-- "1" Ewma
    MarketStats *-- "1" Stdevs
    MarketStats *-- "1" MarketTakers
    
    Broker --> QuotingParams
    Broker --> Orders
    Broker --> MarketLevels
    Broker --> Wallet
    
    class KryptoNinja {
        +display()
        +events()
        +arguments()
    }
    
    class TradingBot {
        +tribeca::Engine engine
        +terminal()
    }
    
    class tribeca::Engine {
        +QuotingParams qp
        +Orders orders
        +MarketLevels levels
        +Wallet wallet
        +Broker broker
        +read(rawdata)
        +timer_1s(tick)
        +quit()
    }
```

Sources: [src/bin/trading-bot/trading-bot.main.h:1-30](), [src/bin/trading-bot/trading-bot.data.h:4-302]()

## Data Flow

The TradingBot processes data from the exchange through a well-defined pipeline, calculating fair values, analyzing market conditions, and generating quotes.

```mermaid
flowchart TD
    Exchange["Exchange API"] -->|"Market Data"| MarketLevels
    Exchange -->|"Order Updates"| Orders
    Exchange -->|"Wallet Updates"| Wallet
    Exchange -->|"Trade Updates"| MarketTakers
    
    MarketLevels -->|"Fair Value"| FairLevelsPrice
    MarketLevels -->|"Market Stats"| MarketStats
    
    MarketStats -->|"EWMA, STDEV"| Broker
    FairLevelsPrice --> Broker
    Orders --> Broker
    Wallet -->|"Position, Safety"| Safety
    Safety --> Broker
    QuotingParams -->|"Strategy Parameters"| Broker
    
    Broker -->|"Place, Cancel, Replace"| Exchange
```

Sources: [src/bin/trading-bot/trading-bot.main.h:8-17](), [src/bin/trading-bot/trading-bot.data.h:759-837]()

## Core Components

### QuotingParams

QuotingParams defines the trading strategy parameters. It includes settings for quoting modes, order sizes, fair value models, position management, and safety mechanisms.

Key parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| mode | Quoting mode (Top, Mid, Join, etc.) | QuotingMode::Top |
| safety | Safety mechanism (PingPong, Boomerang, etc.) | QuotingSafety::PingPong |
| fvModel | Fair value model (BBO, wBBO, rwBBO) | FairValueModel::BBO |
| autoPositionMode | Auto position mode (Manual, EWMA_LS, etc.) | AutoPositionMode::EWMA_LS |
| widthPing | Price width to place pings away from fair value | 300.0 |
| widthPong | Price width to place pongs | 300.0 |
| buySize/sellSize | Size of buy/sell orders | 0.02/0.01 |
| targetBasePosition | Target base currency position | 1.0 |

Sources: [src/bin/trading-bot/trading-bot.data.h:45-230]()

### MarketLevels

MarketLevels processes market order book data, calculates fair values, and manages market statistics. It filters out the bot's own orders from the order book to get an accurate market view.

Key functions:
- `read_from_gw()`: Processes raw market data
- `filter()`: Filters out bot's orders from the order book
- `calcFairValue()`: Calculates fair value based on configured model
- `calcQuotesWidth()`: Calculates width for quotes

Sources: [src/bin/trading-bot/trading-bot.data.h:760-838]()

### Orders

The Orders component manages order state, tracks working orders, and processes order updates from the exchange.

Key functions:
- `read_from_gw()`: Updates order state based on exchange data
- `working()`: Returns currently working orders
- `resetFilters()`: Updates filters for order book processing

Sources: [src/bin/trading-bot/trading-bot.data.h:305-329]()

### Wallet

Wallet tracks available funds, positions, and calculates values based on current fair prices.

Key attributes:
- `base`: Base currency wallet
- `quote`: Quote currency wallet
- `target`: Target position management
- `safety`: Trade safety calculations

Sources: [src/bin/trading-bot/trading-bot.data.h:145-205]()

## Market Analysis

### Fair Value Calculation

TradingBot supports three fair value models:

1. **BBO (Best Bid and Offer)**: Simple average of best bid and best ask
2. **wBBO (Weighted BBO)**: Weighted average based on order sizes
3. **rwBBO (Reverse Weighted BBO)**: Reverse weighted average giving more weight to smaller side

```mermaid
flowchart TD
    subgraph FairValueCalculation
        direction TB
        OrderBook["Order Book Data"] --> Filter["Filter Bot Orders"]
        Filter --> FVModel["Fair Value Model"]
        FVModel -->|"BBO"| BBO["(Best Bid + Best Ask) / 2"]
        FVModel -->|"wBBO"| WBBO["Weighted by Volume"]
        FVModel -->|"rwBBO"| RWBBO["Reverse Weighted by Volume"]
        BBO --> FairValue["Fair Value"]
        WBBO --> FairValue
        RWBBO --> FairValue
    end
```

Sources: [src/bin/trading-bot/trading-bot.data.h:14-16](), [src/bin/trading-bot/trading-bot.test.h:74-93]()

### EWMA (Exponential Weighted Moving Average)

EWMA calculates time-weighted averages of fair values over different periods. These values are used for trend detection, position management, and quote protection.

Key periods:
- `veryLongEwmaPeriods`: 400 periods by default
- `longEwmaPeriods`: 200 periods by default
- `mediumEwmaPeriods`: 100 periods by default
- `shortEwmaPeriods`: 50 periods by default
- `extraShortEwmaPeriods`: 12 periods by default
- `ultraShortEwmaPeriods`: 3 periods by default

Sources: [src/bin/trading-bot/trading-bot.data.h:523-656]()

### Stdevs (Standard Deviations)

Stdevs calculates standard deviations of market prices to detect abnormal market conditions and adjust quotes accordingly.

Key functions:
- `timer_1s()`: Updates standard deviation calculations
- `calc()`: Calculates standard deviations for different price points

Sources: [src/bin/trading-bot/trading-bot.data.h:404-502]()

## Quoting Strategies

### Quoting Modes

TradingBot implements seven different quoting modes:

| Mode | Description |
|------|-------------|
| Top | Places orders at the top of the book with `widthPing` spacing |
| Mid | Places orders based on fair value with `widthPing` spacing |
| Join | Joins the best orders in the book |
| InverseJoin | Joins the best orders with inverse logic |
| InverseTop | Like Top mode but with inverse logic |
| HamelinRat | Follows other market makers with additional intelligence |
| Depth | Places orders based on order book depth |

Sources: [src/bin/trading-bot/trading-bot.data.h:5-7]()

### Safety Mechanisms

TradingBot includes several safety mechanisms to protect against adverse market conditions:

| Safety Mode | Description |
|-------------|-------------|
| Off | No safety mechanisms |
| PingPong | Only allows order placement after previous order is filled |
| PingPoing | Enhanced PingPong with additional checks |
| Boomerang | Advanced safety with dynamic position management |
| AK47 | Maximum safety with rapid-fire order adjustments |

The safety system also monitors recent trades, trade rates, and position limits to prevent excessive risk.

Sources: [src/bin/trading-bot/trading-bot.data.h:11-13]()

### Position Management

TradingBot can automatically manage positions using EWMA-based models:

| Auto Position Mode | Description |
|--------------------|-------------|
| Manual | Manual position management |
| EWMA_LS | Based on ratio of short to long EWMA |
| EWMA_LMS | Based on trend and EWMA crossings |
| EWMA_4 | Four-factor model using multiple EWMAs |

The bot also supports Aggressive Position Rebalancing (APR) which actively works to achieve the target position.

Sources: [src/bin/trading-bot/trading-bot.data.h:17-19]()

## Operational Flow

The TradingBot follows a specific operational flow when processing market data and making trading decisions:

```mermaid
sequenceDiagram
    participant Exchange
    participant TradingBot
    participant MarketLevels
    participant Wallet
    participant Broker
    
    Exchange->>TradingBot: Market Data
    TradingBot->>MarketLevels: read(Levels)
    MarketLevels->>MarketLevels: filter()
    MarketLevels->>MarketLevels: calcFairValue()
    MarketLevels->>MarketStats: update stats
    
    Exchange->>TradingBot: Wallet Update
    TradingBot->>Wallet: read(Wallet)
    Wallet->>Wallet: calculate position
    Wallet->>Safety: update safety
    
    TradingBot->>Broker: calcQuotes()
    Broker->>Broker: processQuotes()
    Broker->>TradingBot: placeOrders()
    TradingBot->>Exchange: submit orders
    
    Exchange->>TradingBot: Order Update
    TradingBot->>Orders: read(Order)
    Orders->>Broker: update order state
```

Sources: [src/bin/trading-bot/trading-bot.main.h:8-17]()

## Configuration

TradingBot can be configured through the QuotingParams structure, which provides extensive customization options. Key parameter categories include:

1. **Order Sizing and Pricing**
   - `widthPing`, `widthPong`: Order placement widths
   - `buySize`, `sellSize`: Order sizes
   - `bestWidth`: Use best width from market

2. **Quoting Strategy**
   - `mode`: Quoting mode
   - `safety`: Safety mechanism
   - `fvModel`: Fair value model

3. **Position Management**
   - `targetBasePosition`: Target position
   - `autoPositionMode`: Auto position strategy
   - `positionDivergenceMode`: Position divergence handling

4. **Market Analysis**
   - `protectionEwmaWidthPing`: Use EWMA for width protection
   - `quotingStdevProtection`: Use STDEV for quote protection
   - `veryLongEwmaPeriods`, `longEwmaPeriods`, etc.: EWMA period settings

5. **Operational Parameters**
   - `delayUI`: UI update delay
   - `lifetime`: Order lifetime
   - `cancelOrdersAuto`: Auto cancel orders

Sources: [src/bin/trading-bot/trading-bot.data.h:45-230]()

## UI and Monitoring

TradingBot provides a terminal-based UI that displays:
- Current market status
- Bot state (online/offline)
- Working orders
- Wallet balances
- Key statistics

The UI can be disabled with the `--headless` option for server deployments.

```mermaid
flowchart TD
    subgraph UI["Terminal UI"]
        direction TB
        Header["Bot Status Header"]
        Balances["Wallet Balances"]
        Orders["Working Orders"]
        Stats["Key Statistics"]
        Logs["System Logs"]
    end
    
    subgraph Data["Data Sources"]
        direction TB
        MarketData["Market Data"]
        WalletData["Wallet Data"]
        OrderData["Order Data"]
        SystemState["System State"]
    end
    
    MarketData --> Stats
    WalletData --> Balances
    OrderData --> Orders
    SystemState --> Header
    SystemState --> Logs
```

Sources: [src/bin/trading-bot/trading-bot.main.h:32-146]()

## Differences from Other Bots

TradingBot differs from other bots in the platform in several key ways:

| Feature | TradingBot | ScalingBot | StableBot |
|---------|------------|------------|-----------|
| Namespace | tribeca | analpaper | analpaper |
| Primary Purpose | Complex market making | Incremental position scaling | Fixed price trading |
| Strategy Complexity | High (multiple modes) | Medium | Low |
| Position Management | Advanced (EWMA-based) | Simple (deviation-based) | None |
| Fair Value Models | Multiple | Simple midpoint | Simple midpoint |
| Safety Mechanisms | Multiple | Basic | Basic |

The TradingBot is designed for sophisticated market making with continuous quote adjustments, while ScalingBot and StableBot serve more specialized trading purposes.

Sources: [src/bin/trading-bot/trading-bot.data.h:4](), [src/bin/scaling-bot/scaling-bot.data.h:4](), [src/bin/stable--bot/stable--bot.data.h:4]()

---

# Page: ScalingBot

# ScalingBot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/+portfolios/+portfolios.main.h](src/bin/+portfolios/+portfolios.main.h)
- [src/bin/scaling-bot/scaling-bot.data.h](src/bin/scaling-bot/scaling-bot.data.h)
- [src/bin/scaling-bot/scaling-bot.main.h](src/bin/scaling-bot/scaling-bot.main.h)
- [src/bin/stable--bot/stable--bot.data.h](src/bin/stable--bot/stable--bot.data.h)
- [src/bin/stable--bot/stable--bot.main.h](src/bin/stable--bot/stable--bot.main.h)
- [src/bin/trading-bot/trading-bot.data.h](src/bin/trading-bot/trading-bot.data.h)
- [src/bin/trading-bot/trading-bot.main.h](src/bin/trading-bot/trading-bot.main.h)
- [src/lib/Krypto.ninja-client/www/js/Models.ts](src/lib/Krypto.ninja-client/www/js/Models.ts)

</details>



ScalingBot is a specialized trading bot implementation in the Krypto-trading-bot framework that focuses on incremental position scaling. Unlike the more complex TradingBot (see [TradingBot](#4.1)), ScalingBot operates with a simpler strategy designed to open and close positions as prices incrementally change, making it suitable for trending markets where controlled accumulation or distribution of assets is desired.

## 1. Overview

ScalingBot implements a ping-pong strategy that places orders ("pings") at specified price distances from the fair value, and when these orders are filled, it places counter orders ("pongs") to close the positions at profitable prices. The bot can be configured to operate on one or both sides of the market (buy/sell) and includes mechanisms to control order placement based on price deviations.

```mermaid
flowchart TD
    subgraph "ScalingBot System"
        direction LR
        FV["Fair Value Calculation"]
        PD["Price Deviation Detection"]
        PS["Ping Order Placement"]
        PG["Pong Order Placement"]
        SC["Scaling Logic"]
        
        FV --> PD
        PD --> PS
        PS --> |"Filled Ping"| PG
        PG --> |"Order Filled"| SC
        SC --> PS
    end
```

Sources: [src/bin/scaling-bot/scaling-bot.data.h:3-633](), [src/bin/scaling-bot/scaling-bot.main.h:1-218]()

## 2. Architecture

ScalingBot follows the common architecture pattern used in the Krypto-trading-bot framework, inheriting from the `KryptoNinja` base class and utilizing the `analpaper::Engine` for its core functionality.

```mermaid
classDiagram
    KryptoNinja <|-- ScalingBot
    ScalingBot *-- "analpaper::Engine" engine
    
    class ScalingBot {
        +analpaper::Engine engine
        +terminal()
    }
    
    class "analpaper::Engine" {
        +Orders orders
        +MarketLevels levels
        +Wallets wallet
        +Broker broker
        +read(Connectivity)
        +read(Wallet)
        +read(Levels)
        +read(Order)
        +timer_1s()
    }
    
    "analpaper::Engine" *-- Orders
    "analpaper::Engine" *-- MarketLevels
    "analpaper::Engine" *-- Wallets
    "analpaper::Engine" *-- Broker
    
    Orders *-- Pongs
    MarketLevels *-- Deviation
    Broker *-- AntonioCalculon
    Broker *-- Semaphore
```

Sources: [src/bin/scaling-bot/scaling-bot.main.h:1-7](), [src/bin/scaling-bot/scaling-bot.data.h:587-632]()

## 3. Key Components

### 3.1 Engine Class

The `analpaper::Engine` class serves as the central coordinator for the ScalingBot, managing the interactions between various components:

```mermaid
flowchart TD
    Engine["analpaper::Engine"]
    Orders["Orders"]
    Levels["MarketLevels"]
    Wallet["Wallets"]
    Broker["Broker"]
    
    Engine --> Orders
    Engine --> Levels
    Engine --> Wallet
    Engine --> Broker
    
    subgraph "Data Flow"
        direction LR
        Read["read() methods"]
        Timer["timer_1s()"]
        
        Read --> Engine
        Timer --> Engine
    end
```

Sources: [src/bin/scaling-bot/scaling-bot.data.h:587-632]()

### 3.2 Orders and Pongs

The `Orders` class manages all order-related functionality, tracking open orders and maintaining the `Pongs` structure which is responsible for tracking pong orders and their price levels.

#### Pongs

The `Pongs` class tracks maximum bid and minimum ask prices of active pong orders, ensuring that new pongs don't overlap with existing ones within the `wait-width` parameter.

```mermaid
flowchart TD
    Pongs["Pongs"]
    MaxBid["maxBid: Maximum Bid Price"]
    MinAsk["minAsk: Minimum Ask Price"]
    OrderMgmt["Order Management"]
    
    Pongs --> MaxBid
    Pongs --> MinAsk
    Pongs --> OrderMgmt
    
    OrderMgmt --> |"maxmin()"| Pongs
    OrderMgmt --> |"limit()"| Pongs
```

Sources: [src/bin/scaling-bot/scaling-bot.data.h:5-43]()

### 3.3 MarketLevels and Deviation

`MarketLevels` maintains the market order book data and calculates the fair value. It also contains the `Deviation` component which monitors price changes over time.

#### Deviation Monitoring

The `Deviation` class tracks fair value changes to detect significant price movements that meet the configured deviation thresholds before allowing order placement.

```mermaid
flowchart TD
    Deviation["Deviation"]
    FairValues["fairValues: Vector of Recent Prices"]
    Bid["bid: Boolean Flag"]
    Ask["ask: Boolean Flag"]
    
    Deviation --> FairValues
    Deviation --> Bid
    Deviation --> Ask
    
    Timer["timer_1s()"] --> |"Add New FV"| FairValues
    FairValues --> |"Calculate Min/Max"| Calc["calc()"]
    Calc --> |"Compare Deviation"| Bid
    Calc --> |"Compare Deviation"| Ask
```

Sources: [src/bin/scaling-bot/scaling-bot.data.h:95-138](), [src/bin/scaling-bot/scaling-bot.data.h:139-197]()

### 3.4 Wallets

The `Wallets` class tracks the base and quote currency balances and performs value calculations.

```mermaid
flowchart TD
    Wallets["Wallets"]
    Base["base: Wallet"]
    Quote["quote: Wallet"]
    FairValue["fairValue"]
    
    Wallets --> Base
    Wallets --> Quote
    FairValue --> |"Used for Value Calculation"| Wallets
    
    Update["read_from_gw()"] --> Wallets
    Wallets --> |"calcValues()"| Base
    Wallets --> |"calcValues()"| Quote
```

Sources: [src/bin/scaling-bot/scaling-bot.data.h:199-227]()

### 3.5 Broker and Quote Generation

The `Broker` class orchestrates the trading process, calculating quotes via `AntonioCalculon` and managing the connectivity status through `Semaphore`.

```mermaid
flowchart TD
    Broker["Broker"]
    Quotes["AntonioCalculon: quotes"]
    Semaphore["Semaphore"]
    Orders["orders"]
    Levels["levels"]
    Wallet["wallet"]
    
    Broker --> Quotes
    Broker --> Semaphore
    Broker --> Orders
    Broker --> Levels
    Broker --> Wallet
    
    Semaphore --> |"ready()"| Broker
    Broker --> |"calcQuotes()"| Quotes
    Quotes --> |"quote2orders()"| Broker
    Broker --> |"place/cancel/replace"| Orders
```

Sources: [src/bin/scaling-bot/scaling-bot.data.h:427-584]()

## 4. Quote Calculation Process

The `AntonioCalculon` class is responsible for calculating quotes based on market conditions, wallet balances, and configuration parameters.

```mermaid
flowchart TD
    AntonioCalculon["AntonioCalculon"]
    CalcRawQuotes["calcRawQuotes()"]
    ApplyParams["applyQuotingParameters()"]
    
    AntonioCalculon --> CalcRawQuotes
    CalcRawQuotes --> ApplyParams
    
    subgraph "Quote Processing Steps"
        ApplyScaleSide["applyScaleSide()"]
        ApplyPongsScalation["applyPongsScalation()"]
        ApplyDeviation["applyFairValueDeviation()"]
        ApplyBestWidth["applyBestWidth()"]
        ApplyRoundPrice["applyRoundPrice()"]
        ApplyRoundSize["applyRoundSize()"]
        ApplyDepleted["applyDepleted()"]
        
        ApplyParams --> ApplyScaleSide
        ApplyScaleSide --> ApplyPongsScalation
        ApplyPongsScalation --> ApplyDeviation
        ApplyDeviation --> ApplyBestWidth
        ApplyBestWidth --> ApplyRoundPrice
        ApplyRoundPrice --> ApplyRoundSize
        ApplyRoundSize --> ApplyDepleted
    end
```

Sources: [src/bin/scaling-bot/scaling-bot.data.h:229-387]()

### 4.1 Quote States

Quotes can be in various states depending on market conditions and configuration:

| State | Description |
|-------|-------------|
| `ScaleSided` | One side (bid/ask) is disabled in configuration |
| `ScalationLimit` | Orders are paused due to nearby pong orders |
| `DeviationLimit` | Orders are paused due to insufficient price deviation |
| `DepletedFunds` | Insufficient funds available for order placement |
| `WaitingFunds` | Pong order is pending to be placed |
| `Live` | Quote is active and ready to be placed |

Sources: [src/bin/scaling-bot/scaling-bot.data.h:229-387](), [src/lib/Krypto.ninja-client/www/js/Models.ts:205-212]()

## 5. Ping-Pong Trading Strategy

The core strategy of ScalingBot is based on ping-pong order pairs:

1. **Ping Orders**: Initial orders placed at a specified distance (`ping-width`) from the current fair value
2. **Pong Orders**: Counter orders placed when pings are filled, at specified distance (`pong-width`) from the ping price

```mermaid
sequenceDiagram
    participant Market as Market
    participant Bot as ScalingBot
    participant Engine as analpaper::Engine
    participant Orders as Orders
    participant Broker as Broker
    
    Market->>Bot: Market Data
    Bot->>Engine: read(Levels)
    Engine->>Broker: calcQuotes()
    Broker->>Market: Place Ping Order
    Market->>Bot: Ping Order Filled
    Bot->>Engine: read(Order)
    Engine->>Orders: read_from_gw()
    Orders->>Engine: qtyFilled
    Engine->>Broker: scale()
    Broker->>Market: Place Pong Order
```

Sources: [src/bin/scaling-bot/scaling-bot.data.h:508-523](), [src/bin/scaling-bot/scaling-bot.data.h:80-92]()

### 5.1 Scaling Logic

The ScalingBot can be configured to operate in a scaling mode where each new pong order is positioned relative to the previous pong orders rather than from the original ping price. This creates a cascading effect of orders that can help accumulate or distribute positions at incrementally better prices.

```mermaid
flowchart TD
    Ping1["Ping Order (Bid)"]
    Ping2["Ping Order (Bid)"]
    Pong1["Pong Order (Ask)"]
    Pong2["Pong Order (Ask)"]
    
    Ping1 --> |"Filled"| Pong1
    Ping2 --> |"Filled"| Pong2
    
    subgraph "Normal Mode"
        Pong1 --> |"Price = Ping Price + pong-width"| PongPrice1["Fixed Pong Price"]
        Pong2 --> |"Price = Ping Price + pong-width"| PongPrice2["Fixed Pong Price"]
    end
    
    subgraph "Scaling Mode (pong-scale=1)"
        Pong1 --> |"Price = Ping Price + pong-width"| ScalePong1["Initial Pong Price"]
        ScalePong1 --> Pong2
        Pong2 --> |"Price relative to previous pong"| ScalePong2["Scaled Pong Price"]
    end
```

Sources: [src/bin/scaling-bot/scaling-bot.data.h:80-92]()

## 6. Configuration Parameters

ScalingBot is highly configurable through command-line parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `bids-size` | Size of bid orders in base currency | 0 (disabled) |
| `asks-size` | Size of ask orders in base currency | 0 (disabled) |
| `ping-width` | Price distance for placing ping orders from fair value | Required |
| `pong-width` | Price distance for placing pong orders from ping price | 0 (disabled) |
| `pong-scale` | Enable placing pongs relative to previous pongs | 0 (disabled) |
| `quit-after` | Quit after specified number of filled pings | 0 (unlimited) |
| `wait-width` | Minimum price width between pong orders | 0 (disabled) |
| `wait-price` | Required price deviation before placing orders | 0 (disabled) |
| `time-price` | Time window in seconds to measure price deviation | 0 (disabled) |

Sources: [src/bin/scaling-bot/scaling-bot.main.h:17-42]()

## 7. Data Flow and Event Handling

The `ScalingBot` class sets up event handlers for different types of data updates and timers:

```mermaid
flowchart TD
    Events["ScalingBot::events"]
    Connectivity["Connectivity Event"]
    Wallet["Wallet Event"]
    Levels["Levels Event"]
    Order["Order Event"]
    Timer["Timer Event"]
    Quit["Quit Event"]
    
    Events --> Connectivity
    Events --> Wallet
    Events --> Levels
    Events --> Order
    Events --> Timer
    Events --> Quit
    
    Connectivity --> |"engine.read()"| ConnHandler["Process Connectivity Update"]
    Wallet --> |"engine.read()"| WalletHandler["Process Wallet Update"]
    Levels --> |"engine.read()"| LevelsHandler["Process Market Data Update"]
    Order --> |"engine.read()"| OrderHandler["Process Order Update"]
    Timer --> |"engine.timer_1s()"| TimerHandler["Process Timer Tick"]
    Quit --> |"engine.quit()"| QuitHandler["Graceful Shutdown"]
```

Sources: [src/bin/scaling-bot/scaling-bot.main.h:8-16]()

## 8. Terminal Interface

ScalingBot provides a terminal-based interface displaying critical information about the trading state:

1. Current asset values in both base and quote currencies
2. Exchange connection status
3. Bot status (running/paused)
4. Current fair value
5. Open orders with details
6. Log messages

The interface also offers basic controls:
- `ESC`: Toggle between Start and Stop states
- `q` or `Q`: Quit the application

Sources: [src/bin/scaling-bot/scaling-bot.main.h:104-218]()

## 9. Differences from Other Bots

In contrast to the other bot implementations in the Krypto-trading-bot framework:

| Bot | Primary Purpose | Strategy Complexity |
|-----|----------------|---------------------|
| ScalingBot | Incremental position scaling | Medium |
| TradingBot | Complex market making | High |
| StableBot | Fixed price trading | Low |
| Portfolios | Portfolio management | Low |

The ScalingBot is uniquely designed for trending markets, where it can accumulate or distribute positions at increasingly favorable prices as the market moves in the expected direction.

Sources: [src/bin/scaling-bot/scaling-bot.data.h:2-2](), [src/bin/trading-bot/trading-bot.data.h:2-2](), [src/bin/stable--bot/stable--bot.data.h:2-2]()

---

# Page: StableBot

# StableBot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/+portfolios/+portfolios.main.h](src/bin/+portfolios/+portfolios.main.h)
- [src/bin/scaling-bot/scaling-bot.data.h](src/bin/scaling-bot/scaling-bot.data.h)
- [src/bin/scaling-bot/scaling-bot.main.h](src/bin/scaling-bot/scaling-bot.main.h)
- [src/bin/stable--bot/stable--bot.data.h](src/bin/stable--bot/stable--bot.data.h)
- [src/bin/stable--bot/stable--bot.main.h](src/bin/stable--bot/stable--bot.main.h)
- [src/bin/trading-bot/trading-bot.data.h](src/bin/trading-bot/trading-bot.data.h)
- [src/bin/trading-bot/trading-bot.main.h](src/bin/trading-bot/trading-bot.main.h)
- [src/lib/Krypto.ninja-client/www/js/Models.ts](src/lib/Krypto.ninja-client/www/js/Models.ts)

</details>



StableBot is a specialized trading bot implementation designed for flat or stable markets where constant buy/sell prices are desired. Unlike [TradingBot](#4.1) which implements complex market making strategies or [ScalingBot](#4.2) which focuses on incrementally scaling positions based on price movements, StableBot maintains fixed-price orders regardless of market fluctuations.

## Overview

StableBot is designed to place and maintain orders at specific fixed prices configured by the user. This makes it ideal for:

- Markets with low volatility where consistent pricing is desired
- Establishing firm price boundaries for trading
- Simple trading strategies that don't require dynamic price adjustments
- Providing liquidity at predetermined price levels

```mermaid
flowchart TD
    subgraph "StableBot System"
        SB["StableBot"]
        Engine["analpaper::Engine"]
        Orders["Orders"]
        MarketLevels["MarketLevels"]
        Wallets["Wallets"]
        AntonioCalculon["AntonioCalculon\n(Quote Calculator)"]
        Broker["Broker"]
    end

    SB --> Engine
    Engine --> Orders
    Engine --> MarketLevels
    Engine --> Wallets
    Engine --> Broker
    Broker --> AntonioCalculon
    AntonioCalculon --> MarketLevels
    AntonioCalculon --> Wallets
    
    subgraph "External Systems"
        Exchange["Exchange Gateway"]
        UI["Web Interface"]
    end
    
    Exchange <--> Engine
    UI <--> SB
```

Sources: [src/bin/stable--bot/stable--bot.main.h:1-44](), [src/bin/stable--bot/stable--bot.data.h:1-368]()

## Architecture

StableBot is built on the KryptoNinja framework and uses a simplified version of the analpaper engine compared to ScalingBot. It maintains a set of fixed-price orders without the dynamic position scaling or price deviation monitoring found in other bots.

```mermaid
classDiagram
    class KryptoNinja {
        +display()
        +events()
        +arguments()
    }
    
    class StableBot {
        -analpaper::Engine engine
    }
    
    class Engine {
        -Orders orders
        -MarketLevels levels
        -Wallets wallet
        -Broker broker
        +read(Connectivity)
        +read(Wallet)
        +read(Levels)
        +read(Order)
        +timer_1s()
        +quit()
    }
    
    class Orders {
        +read_from_gw(Order)
    }
    
    class MarketLevels {
        +Price fairValue
        +read_from_gw(Levels)
        +ready()
    }
    
    class Wallets {
        +Wallet base
        +Wallet quote
        +read_from_gw(Wallet)
        +ready()
    }
    
    class AntonioCalculon {
        +calcRawQuotes()
        +applyQuotingParameters()
    }
    
    class Broker {
        +AntonioCalculon quotes
        +read_from_gw(Connectivity)
        +ready()
        +calcQuotes()
        +timer_60s()
        +quit()
    }
    
    KryptoNinja <|-- StableBot
    StableBot *-- Engine
    Engine *-- Orders
    Engine *-- MarketLevels
    Engine *-- Wallets
    Engine *-- Broker
    Broker *-- AntonioCalculon
```

Sources: [src/bin/stable--bot/stable--bot.main.h:1-44](), [src/bin/stable--bot/stable--bot.data.h:327-367]()

## Component Details

### StableBot Class

The `StableBot` class is the main application class that initializes the system and sets up event handlers. It inherits from `KryptoNinja` and configures the necessary arguments for operating with fixed prices.

```
StableBot
├── engine (analpaper::Engine)
├── events (event handlers)
│   ├── Connectivity handler
│   ├── Wallet handler
│   ├── Levels handler
│   ├── Order handler
│   ├── Timer handler
│   └── Quit handler
└── arguments (command-line options)
    ├── order-size
    ├── ask-price
    └── bid-price
```

Sources: [src/bin/stable--bot/stable--bot.main.h:1-44]()

### Engine

The `Engine` class orchestrates all components and serves as the central coordinator for the bot's operations. It processes market data, wallet information, and order updates.

```mermaid
sequenceDiagram
    participant Exchange
    participant Engine
    participant Components as "Engine Components"
    
    Exchange->>Engine: Connectivity data
    Engine->>Components: Update connectivity status
    
    Exchange->>Engine: Wallet data
    Engine->>Components: Update wallet information
    
    Exchange->>Engine: Market Levels data
    Engine->>Components: Update market levels
    Engine->>Engine: Calculate quotes
    
    Exchange->>Engine: Order updates
    Engine->>Components: Process order updates
    
    Note over Engine: Every second
    Engine->>Engine: timer_1s()
    Engine->>Components: Update timers
    Engine->>Engine: Calculate quotes
```

Sources: [src/bin/stable--bot/stable--bot.data.h:327-367]()

### Orders

The `Orders` class manages order tracking and processing. It extends the `System::Orderbook` class and is responsible for:

1. Processing order updates from the exchange
2. Tracking order status
3. Logging filled trades

Unlike the more complex bots, StableBot's Orders class is simplified and doesn't contain pong order management or position scaling functionality.

Sources: [src/bin/stable--bot/stable--bot.data.h:26-46]()

### MarketLevels

The `MarketLevels` class processes market data and calculates the fair value based on the best bid and ask prices. It:

1. Filters out the bot's own orders from market data
2. Calculates the fair value as the midpoint of the best bid and ask prices
3. Provides market readiness status

```mermaid
flowchart TD
    RawMarketData["Raw Market Data"] --> MarketLevels
    MarketLevels --> FilterOwnOrders["Filter Own Orders"]
    FilterOwnOrders --> CalcFairValue["Calculate Fair Value\n(bid+ask)/2"]
    CalcFairValue --> UpdatedMarketLevels["Updated Market Levels"]
```

Sources: [src/bin/stable--bot/stable--bot.data.h:48-99]()

### Wallets

The `Wallets` class manages base and quote currency wallets. It:

1. Processes wallet updates from the exchange
2. Tracks available balances for trading
3. Provides wallet readiness status

Sources: [src/bin/stable--bot/stable--bot.data.h:5-24]()

### AntonioCalculon

The `AntonioCalculon` class is responsible for calculating quotes. It:

1. Determines order prices based on configured fixed prices
2. Applies various parameters and safeguards to quotes
3. Handles order sizing based on available funds

The quote calculation process follows these steps:

```mermaid
flowchart TD
    Start["Start Quote Calculation"] --> CalcRawQuotes["Calculate Raw Quotes"]
    CalcRawQuotes --> ApplyStableSide["Apply Stable Side\n(Skip disabled sides)"]
    ApplyStableSide --> ApplyBestWidth["Apply Best Width\n(Improve prices if possible)"]
    ApplyBestWidth --> ApplyRoundPrice["Apply Round Price\n(Conform to exchange precision)"]
    ApplyRoundPrice --> ApplyRoundSize["Apply Round Size\n(Conform to exchange limits)"]
    ApplyRoundSize --> ApplyDepleted["Apply Depleted\n(Check sufficient funds)"]
    ApplyDepleted --> FinalQuotes["Final Quotes"]
```

Sources: [src/bin/stable--bot/stable--bot.data.h:101-234]()

### Broker

The `Broker` class orchestrates the trading process by:

1. Monitoring exchange connectivity
2. Requesting quote calculations
3. Converting quotes to orders
4. Managing the order lifecycle
5. Providing heartbeat information
6. Handling graceful shutdown

Sources: [src/bin/stable--bot/stable--bot.data.h:236-325]()

## Configuration

StableBot is configured primarily through command-line arguments:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--order-size` | AMOUNT | 0 | The size (in base currency) for both buy and sell orders |
| `--ask-price` | AMOUNT | 0 | The fixed price at which to place sell orders |
| `--bid-price` | AMOUNT | 0 | The fixed price at which to place buy orders |
| `--lifetime` | NUMBER | 0 | Maximum lifetime for orders in seconds (inherited from KryptoNinja) |

Additionally, StableBot inherits common configuration parameters from the KryptoNinja framework, such as exchange connection settings, API credentials, and logging options.

Sources: [src/bin/stable--bot/stable--bot.main.h:16-42]()

## Order Processing

StableBot follows a different order placement strategy compared to other bots in the framework:

```mermaid
flowchart TD
    Start["Start"] --> CheckReady{"Check System Ready?"}
    CheckReady -->|No| Wait["Wait for system readiness"]
    CheckReady -->|Yes| CalcQuotes["Calculate Quotes"]
    CalcQuotes --> ProcessBidQuote["Process Bid Quote"]
    CalcQuotes --> ProcessAskQuote["Process Ask Quote"]
    
    ProcessBidQuote --> CheckExistingBids{"Check Existing Bids"}
    ProcessAskQuote --> CheckExistingAsks{"Check Existing Asks"}
    
    CheckExistingBids -->|Need to cancel| CancelBids["Cancel out-of-range bids"]
    CheckExistingBids -->|Replace| ReplaceBid["Replace bid with new price"]
    CheckExistingBids -->|Place new| PlaceBid["Place new bid order"]
    
    CheckExistingAsks -->|Need to cancel| CancelAsks["Cancel out-of-range asks"]
    CheckExistingAsks -->|Replace| ReplaceAsk["Replace ask with new price"]
    CheckExistingAsks -->|Place new| PlaceAsk["Place new ask order"]
```

Sources: [src/bin/stable--bot/stable--bot.data.h:284-324]()

## Key Differences from Other Bots

StableBot differs from other bots in several key ways:

1. **Fixed Pricing**: Places orders at constant prices regardless of market movements
2. **Simplified Logic**: No position scaling or complex trading strategies
3. **No UI Terminal**: Uses a simpler implementation without a terminal UI display
4. **No Pong Orders**: Doesn't implement the ping-pong mechanics found in [ScalingBot](#4.2)
5. **No Market Trend Analysis**: Doesn't track or respond to market trends
6. **No Position Management**: Doesn't actively manage a target position like [TradingBot](#4.1)

Sources: [src/bin/stable--bot/stable--bot.data.h:1-368](), [src/bin/stable--bot/stable--bot.main.h:1-44]()

## Usage Example

To start StableBot with fixed buy and sell prices:

```bash
./K.sh --exchange=coinbase --currency=BTC/USD --market stable \
  --order-size=0.01 --bid-price=19500 --ask-price=20500
```

This command launches StableBot to trade BTC/USD on Coinbase with:
- 0.01 BTC for each order
- Buy orders at $19,500
- Sell orders at $20,500

Sources: [src/bin/stable--bot/stable--bot.main.h:16-42]()

## Data Flow

The overall data flow within StableBot follows this pattern:

```mermaid
sequenceDiagram
    participant Exchange as "Exchange"
    participant StableBot as "StableBot"
    participant Engine as "Engine"
    participant Broker as "Broker"
    participant AntonioCalculon as "AntonioCalculon"
    participant Orders as "Orders"
    
    Exchange->>StableBot: Market data, orders, wallet updates
    StableBot->>Engine: Process updates
    
    Engine->>Orders: Update order status
    Engine->>Broker: Check readiness
    
    Note over Engine: Every second
    Engine->>Broker: Request quote calculation
    Broker->>AntonioCalculon: Calculate quotes
    
    AntonioCalculon-->>Broker: Return quotes
    Broker->>Orders: Convert quotes to orders
    
    Broker->>Exchange: Place/cancel orders
    Exchange->>StableBot: Order confirmations
```

Sources: [src/bin/stable--bot/stable--bot.data.h:327-367]()

---

# Page: Portfolio Management

# Portfolio Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/+portfolios/+portfolios.client/Client.ts](src/bin/+portfolios/+portfolios.client/Client.ts)
- [src/bin/+portfolios/+portfolios.client/Orders.ts](src/bin/+portfolios/+portfolios.client/Orders.ts)
- [src/bin/+portfolios/+portfolios.client/Settings.ts](src/bin/+portfolios/+portfolios.client/Settings.ts)
- [src/bin/+portfolios/+portfolios.data.h](src/bin/+portfolios/+portfolios.data.h)
- [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss](src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss)
- [src/lib/Krypto.ninja-client/www/css/bootstrap.scss](src/lib/Krypto.ninja-client/www/css/bootstrap.scss)

</details>



The Portfolio Management system in Krypto-trading-bot provides a comprehensive solution for monitoring and managing cryptocurrency assets across multiple exchanges and tokens. This module allows traders to view their entire portfolio with normalized values in a single currency, track market data across various trading pairs, and manage open orders from a unified interface.

For information about specific trading strategies, see [TradingBot](#4.1), [ScalingBot](#4.2), and [StableBot](#4.3).

## 1. Overview

The Portfolio Management module serves as an asset management dashboard rather than an active trading strategy. Its primary functions include:

- Consolidating wallet balances across multiple cryptocurrencies
- Converting values to a common base currency for easier portfolio assessment
- Displaying and managing open orders across multiple trading pairs
- Providing real-time market data visualization
- Supporting manual order entry for any configured trading pair

Unlike the other trading bots in the system which implement specific strategies, the Portfolio Management module focuses on providing a unified view of your trading activities and positions.

Sources: [src/bin/+portfolios/+portfolios.data.h:1-49]()

## 2. Architecture

The Portfolio Management system follows the same architectural patterns as other components in the Krypto-trading-bot, inheriting from the core framework while implementing specialized functionality for portfolio tracking.

### 2.1 Component Structure

```mermaid
classDiagram
    KryptoNinja <|-- Portfolios
    
    Portfolios *-- analpaper::Engine
    
    class KryptoNinja {
        +display()
        +events()
        +arguments()
    }
    
    class Portfolios {
        +analpaper::Engine engine
        +terminal()
    }
    
    class "analpaper::Engine" {
        +Portfolios portfolios
        +Tickers ticker
        +Wallets wallet
        +Buttons button
        +Orders orders
        +Broker broker
        +read(Connectivity)
        +read(Ticker)
        +read(Wallet)
        +read(Order)
        +timer_1s()
    }
    
    class "analpaper::Portfolios" {
        +Settings settings
        +unordered_map<string, Portfolio> portfolio
        +Price calc(string)
        +void calc()
        +bool ready()
    }
    
    class "analpaper::Portfolio" {
        +Wallet wallet
        +unordered_map<string, Price> prices
        +Price price
        +pair<Price, Amount> precision
    }
    
    class "analpaper::Settings" {
        +string currency
        +bool zeroed
        +void from_json()
        +void click()
    }
    
    class "analpaper::Markets" {
        +unordered_map<string, unordered_map<string, Market>> market
        +void add(Ticker)
        +void calc()
    }
    
    "analpaper::Engine" *-- "analpaper::Portfolios"
    "analpaper::Engine" *-- "analpaper::Tickers"
    "analpaper::Engine" *-- "analpaper::Wallets"
    "analpaper::Engine" *-- "analpaper::Orders"
    "analpaper::Engine" *-- "analpaper::Broker"
    
    "analpaper::Portfolios" *-- "analpaper::Settings"
    "analpaper::Portfolios" *-- "analpaper::Portfolio"
```

Sources: [src/bin/+portfolios/+portfolios.data.h:51-57](), [src/bin/+portfolios/+portfolios.data.h:67-118](), [src/bin/+portfolios/+portfolios.data.h:490-523]()

### 2.2 Integration with Exchange Gateways

The Portfolio Management module interfaces with exchange gateways to receive market data, wallet updates, and order information. It normalizes this data across different currencies and provides a unified view to the user.

```mermaid
sequenceDiagram
    participant Exchange
    participant Gateway as "GwExchange"
    participant Engine as "analpaper::Engine"
    participant Portfolios as "analpaper::Portfolios"
    participant WebClient as "Angular Client"
    participant User

    Exchange->>Gateway: Market data (Tickers)
    Gateway->>Engine: read(Ticker)
    Engine->>Engine: ticker.read_from_gw(Ticker)
    
    Exchange->>Gateway: Wallet updates
    Gateway->>Engine: read(Wallet)
    Engine->>Engine: wallet.read_from_gw(Wallet)
    Engine->>Portfolios: calc()
    
    Exchange->>Gateway: Order updates
    Gateway->>Engine: read(Order)
    Engine->>Engine: orders.read_from_gw(Order)
    
    Portfolios->>WebClient: Broadcast updates
    WebClient->>User: Display portfolio data
    
    User->>WebClient: Submit order
    WebClient->>Engine: Place order
    Engine->>Gateway: Submit order
    Gateway->>Exchange: Place order API call
```

Sources: [src/bin/+portfolios/+portfolios.data.h:507-518]()

## 3. Key Components

### 3.1 Portfolio Data Model

The Portfolio Management system is built around several core data structures:

| Structure | Purpose |
|-----------|---------|
| `Portfolio` | Stores wallet balance, price information, and precision settings for a single currency |
| `Portfolios` | Manages a collection of portfolios with calculation methods to normalize values |
| `Settings` | User configuration for base currency and display preferences |
| `Market` | Market data for a trading pair including price, spread, volume, etc. |
| `Markets` | Collection of market data across multiple trading pairs |

Each currency in a user's portfolio is represented by a `Portfolio` object, which includes the wallet balance, current price in various other currencies, and precision settings for display. The `Portfolios` class manages these portfolios and provides methods to calculate normalized values.

Sources: [src/bin/+portfolios/+portfolios.data.h:51-57](), [src/bin/+portfolios/+portfolios.data.h:67-118]()

### 3.2 Portfolio Calculation Engine

The core functionality of the Portfolio Management system is its ability to normalize values across different currencies. This is handled by the `calc` methods in the `Portfolios` class:

```mermaid
flowchart TD
    A["Start calc()"] --> B["For each portfolio item"]
    B --> C["Calculate price in target currency"]
    C --> D["Calculate value = price * total balance"]
    D --> E["Set precision based on currency pair"]
    E --> F["More items?"]
    F -->|"Yes"| B
    F -->|"No"| G["Broadcast updates to UI"]
    G --> H["End calc()"]
    
    I["calc(from)"] --> J["Direct conversion available?"]
    J -->|"Yes"| K["Return direct price"]
    J -->|"No"| L["Try one-hop conversion"]
    L --> M["Found conversion path?"]
    M -->|"Yes"| N["Return calculated price"]
    M -->|"No"| O["Try two-hop conversion"]
    O --> P["Found conversion path?"]
    P -->|"Yes"| Q["Return calculated price"]
    P -->|"No"| R["Return 0 (no conversion path)"]
```

The system attempts to find conversion paths between currencies:
1. Direct conversion (e.g., BTC → USD)
2. One-hop conversion (e.g., XRP → BTC → USD)
3. Two-hop conversion (e.g., XLM → BTC → ETH → USD)

Sources: [src/bin/+portfolios/+portfolios.data.h:78-105]()

### 3.3 Order Management

The Portfolio Management module includes comprehensive order management functionality:

1. Viewing open orders across all trading pairs
2. Filtering orders by trading pair
3. Canceling existing orders
4. Editing order parameters (price)
5. Submitting new orders

The `Orders` class handles order data storage and broadcasting to the client, while the client-side `OrdersComponent` provides the user interface for interacting with orders.

Sources: [src/bin/+portfolios/+portfolios.data.h:266-293](), [src/bin/+portfolios/+portfolios.client/Orders.ts:1-287]()

### 3.4 Web Client Interface

The web client interface is built using Angular components:

| Component | Purpose |
|-----------|---------|
| `ClientComponent` | Main container component for the portfolio management UI |
| `OrdersComponent` | Displays and manages orders |
| `SettingsComponent` | Manages portfolio display settings |
| `WalletsComponent` | Displays wallet balances |

The UI components subscribe to data streams from the server and provide a real-time view of the portfolio data.

Sources: [src/bin/+portfolios/+portfolios.client/Client.ts:1-70](), [src/bin/+portfolios/+portfolios.client/Settings.ts:1-47]()

## 4. Data Flow

The Portfolio Management system processes data through several stages:

### 4.1 Market Data Processing

```mermaid
flowchart TD
    A["Exchange sends Ticker"] --> B["Gateway processes Ticker"]
    B --> C["Engine.read(Ticker)"]
    C --> D["ticker.read_from_gw(Ticker)"]
    D --> E["Add base/quote price to portfolio"]
    E --> F["Calculate inverse price"]
    F --> G["portfolios.calc()"]
    G --> H["markets.add(Ticker)"]
    H --> I["markets.calc(...)"]
    I --> J["Broadcast to client"]
```

Market data arrives as tickers from the exchange gateway and is processed to update portfolio prices, calculate derived values, and update the UI.

Sources: [src/bin/+portfolios/+portfolios.data.h:214-231]()

### 4.2 Wallet Balance Processing

```mermaid
flowchart TD
    A["Exchange sends Wallet update"] --> B["Gateway processes Wallet"]
    B --> C["Engine.read(Wallet)"]
    C --> D["wallet.read_from_gw(Wallet)"]
    D --> E["Update portfolio[currency].wallet"]
    E --> F["portfolios.calc()"]
    F --> G["Calculate normalized values"]
    G --> H["Broadcast to client"]
```

Wallet balance updates from exchanges update the corresponding `Portfolio` objects and trigger recalculation of normalized values across the entire portfolio.

Sources: [src/bin/+portfolios/+portfolios.data.h:253-264]()

### 4.3 Order Processing

```mermaid
flowchart TD
    A["Exchange sends Order update"] --> B["Gateway processes Order"]
    B --> C["Engine.read(Order)"]
    C --> D["orders.read_from_gw(Order)"]
    D --> E["Update order book"]
    E --> F["Broadcast to client"]
    
    G["User submits new Order"] --> H["client fires SubmitNewOrder"]
    H --> I["ButtonSubmitNewOrder.click()"]
    I --> J["Gateway places order"]
    
    K["User cancels Order"] --> L["client fires CancelOrder"]
    L --> M["ButtonCancelOrder.click()"]
    M --> N["Gateway cancels order"]
```

Order updates flow from exchanges to the client UI, and user actions on orders are processed by the respective handler components.

Sources: [src/bin/+portfolios/+portfolios.data.h:266-293](), [src/bin/+portfolios/+portfolios.data.h:398-468]()

## 5. Configuration Options

The Portfolio Management module provides the following configuration options:

1. **Base Currency**: The currency in which all portfolio values are displayed.
   - Can be set to any currency in your portfolio
   - Default is the quote currency of the currently connected exchange

2. **Display Options**:
   - Show/hide zero balances: Toggle display of currencies with zero balance

These settings are managed by the `Settings` class and can be adjusted through the web UI.

Sources: [src/bin/+portfolios/+portfolios.data.h:5-49](), [src/bin/+portfolios/+portfolios.client/Settings.ts:1-47]()

## 6. Usage Guide

To use the Portfolio Management module:

1. Start the Krypto-trading-bot with the portfolios binary
2. Connect to at least one exchange with valid API keys
3. Access the web UI to view your portfolio data

The Portfolio Management view will automatically display:
- Your wallet balances converted to your chosen base currency
- Current market data for all available trading pairs
- Open orders across all trading pairs
- Total portfolio value in your base currency

To change the base currency, use the dropdown selector in the settings panel.

## 7. Integration Points

The Portfolio Management module integrates with the following parts of the Krypto-trading-bot system:

| System | Integration Point |
|--------|------------------|
| Exchange Gateways | Receives market data, wallet updates, and order information |
| Web UI | Provides a real-time view of portfolio data and order management |
| Client WebSocket | Broadcasts portfolio updates and receives user commands |
| Database | Stores portfolio settings |

This integration creates a seamless experience for managing cryptocurrency assets across multiple exchanges from a single interface.

---

# Page: Web Client

# Web Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/+portfolios/+portfolios.client/Client.ts](src/bin/+portfolios/+portfolios.client/Client.ts)
- [src/bin/+portfolios/+portfolios.client/Markets.ts](src/bin/+portfolios/+portfolios.client/Markets.ts)
- [src/bin/+portfolios/+portfolios.client/Orders.ts](src/bin/+portfolios/+portfolios.client/Orders.ts)
- [src/bin/+portfolios/+portfolios.client/Settings.ts](src/bin/+portfolios/+portfolios.client/Settings.ts)
- [src/bin/+portfolios/+portfolios.client/Wallets.ts](src/bin/+portfolios/+portfolios.client/Wallets.ts)
- [src/bin/+portfolios/+portfolios.data.h](src/bin/+portfolios/+portfolios.data.h)
- [src/bin/trading-bot/trading-bot.client/Client.ts](src/bin/trading-bot/trading-bot.client/Client.ts)
- [src/bin/trading-bot/trading-bot.client/Market.ts](src/bin/trading-bot/trading-bot.client/Market.ts)
- [src/bin/trading-bot/trading-bot.client/Orders.ts](src/bin/trading-bot/trading-bot.client/Orders.ts)
- [src/bin/trading-bot/trading-bot.client/Stats.ts](src/bin/trading-bot/trading-bot.client/Stats.ts)
- [src/bin/trading-bot/trading-bot.client/Takers.ts](src/bin/trading-bot/trading-bot.client/Takers.ts)
- [src/bin/trading-bot/trading-bot.client/Trades.ts](src/bin/trading-bot/trading-bot.client/Trades.ts)
- [src/lib/Krypto.ninja-client/Makefile](src/lib/Krypto.ninja-client/Makefile)
- [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss](src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss)
- [src/lib/Krypto.ninja-client/www/css/bootstrap.scss](src/lib/Krypto.ninja-client/www/css/bootstrap.scss)
- [src/lib/Krypto.ninja-client/www/js/Shared.ts](src/lib/Krypto.ninja-client/www/js/Shared.ts)

</details>



The Web Client in Krypto-trading-bot provides the user interface for monitoring and controlling the trading bots. It is built with Angular and offers real-time visualization of market data, orders, trades, and portfolio positions. This document explains the architecture, components, and functionality of the web interface.

For information about the Trading Bot implementation, see [Trading Bots](#4), and for Exchange Gateway details, see [Gateway Architecture](#2.2).

## Architecture Overview

The Web Client follows a component-based architecture using Angular. It communicates with the server through WebSockets to receive real-time updates and send commands.

### Component Hierarchy and Data Flow

```mermaid
flowchart TD
    subgraph "Client Entry Point"
        KComponent["KComponent (Main Component)"]
    end
    
    subgraph "Bot Client Components"
        TradingClient["Trading Bot Client"]
        PortfolioClient["Portfolio Client"]
    end
    
    subgraph "Display Components"
        Orders["OrdersComponent"]
        Trades["TradesComponent"]
        Wallets["WalletsComponent"]
        Markets["MarketsComponent"]
        Takers["TakersComponent"]
        Stats["StatsComponent"]
    end
    
    subgraph "Input Components"
        Settings["SettingsComponent"]
        Submit["SubmitOrderComponent"]
    end
    
    subgraph "WebSocket Communication"
        Socket["Socket Client"]
        Subscriber["Socket.Subscriber"]
        Fire["Socket.Fire"]
    end
    
    KComponent --> Socket
    Socket --> Subscriber
    Socket --> Fire
    
    KComponent --> TradingClient
    KComponent --> PortfolioClient
    
    TradingClient --> Orders
    TradingClient --> Trades
    TradingClient --> Stats
    TradingClient --> Markets
    TradingClient --> Takers
    TradingClient --> Settings
    TradingClient --> Submit
    
    PortfolioClient --> Orders
    PortfolioClient --> Wallets
    PortfolioClient --> Markets
    PortfolioClient --> Settings
    PortfolioClient --> Submit
    
    Orders -.-> Fire
    Settings -.-> Fire
    Submit -.-> Fire
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:16-187](), [src/bin/+portfolios/+portfolios.client/Client.ts:1-70](), [src/bin/trading-bot/trading-bot.client/Client.ts:1-398]()

### Client-Server Communication Pattern

```mermaid
sequenceDiagram
    participant User
    participant Client as "Web Client (Angular)"
    participant Socket as "Socket Client"
    participant Server as "Server (Bot Engine)"
    
    User->>Client: Load application
    Client->>Socket: Initialize WebSocket
    Socket->>Server: Connect
    Server->>Socket: Send initial data
    
    Socket->>Client: Register subscribers
    
    loop Continuous Updates
        Server->>Socket: Send market data, orders, trades, etc.
        Socket->>Client: Notify registered components
        Client->>User: Update UI
    end
    
    User->>Client: User action (e.g., submit order)
    Client->>Socket: Fire event (Topic)
    Socket->>Server: Send command
    Server->>Socket: Send confirmation
    Socket->>Client: Update UI with result
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:94-105](), [src/bin/+portfolios/+portfolios.client/Client.ts:54-68](), [src/bin/trading-bot/trading-bot.client/Client.ts:198-237]()

## Core Components

### KComponent

The `KComponent` serves as the main entry point and container for the application. It:

1. Initializes the WebSocket client connection
2. Registers global event subscribers
3. Manages application state (connectivity, product information)
4. Handles theme switching (light/dark)
5. Provides layout for client components

```mermaid
classDiagram
    class KComponent {
        +Socket.Client client
        +Models.ExchangeState state
        +Models.ProductAdvertisement product
        +ngOnInit()
        +onProduct()
        +onAppState()
        +changeTheme()
        +openMatryoshka()
    }
    
    class Shared {
        +bootstrapModule()
        +bytesToSize()
        +playAudio()
        +resetRowData()
    }
    
    KComponent --> Shared
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:16-187](), [src/lib/Krypto.ninja-client/www/js/Shared.ts:189-204]()

### Socket Communication

The Socket module provides the communication mechanism between client and server:

1. `Socket.Client` - Establishes and maintains the WebSocket connection
2. `Socket.Subscriber` - Subscribes to specific topic updates from the server
3. `Socket.Fire` - Sends commands to the server

Components register subscribers for data they're interested in and use the Fire interface to send commands back to the server.

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:94-105](), [src/bin/+portfolios/+portfolios.client/Client.ts:54-68]()

### Client Components

The application has two main client components:

1. **Trading Bot Client** - Used for controlling and monitoring individual trading bots
2. **Portfolio Client** - Used for managing portfolios across multiple currencies

These components load and display different specialized components based on their purpose.

Sources: [src/bin/+portfolios/+portfolios.client/Client.ts:1-70](), [src/bin/trading-bot/trading-bot.client/Client.ts:1-398]()

## Display Components

### OrdersComponent

Displays open orders with key information such as:
- Price and quantity
- Side (bid/ask)
- Order type and time-in-force
- Exchange ID and latency

Provides functionality to:
- Cancel orders
- Edit orders (in Portfolio view)
- Filter orders by symbol

```mermaid
flowchart LR
    subgraph "Orders Component"
        Grid["AG-Grid Table"]
        CancelBtn["Cancel Button"]
        EditBtn["Edit Button (Portfolio only)"]
    end
    
    subgraph "Data Flow"
        Socket["Socket.Subscriber<br>(Models.Topics.OrderStatusReports)"]
        CancelFire["Socket.Fire<br>(Models.Topics.CancelOrder)"]
        EditFire["Socket.Fire<br>(Models.Topics.EditOrder)"]
    end
    
    Socket --> Grid
    Grid --> CancelBtn
    Grid --> EditBtn
    CancelBtn --> CancelFire
    EditBtn --> EditFire
```

Sources: [src/bin/+portfolios/+portfolios.client/Orders.ts:1-287](), [src/bin/trading-bot/trading-bot.client/Orders.ts:1-156]()

### TradesComponent (Trading Bot only)

Displays executed trades with:
- Time, price, and quantity
- Side (bid/ask)
- Trade value
- Matched trades (pongs)

Also provides audio feedback for executed trades and feeds data to the trade chart.

Sources: [src/bin/trading-bot/trading-bot.client/Trades.ts:1-262]()

### WalletsComponent (Portfolio only)

Displays wallet information across different currencies:
- Available and held amounts
- Total balance
- Current price in the selected currency
- Portfolio percentage

Uses AG-Grid with highlighting for value changes and expandable rows for market details.

Sources: [src/bin/+portfolios/+portfolios.client/Wallets.ts:1-243]()

### MarketComponent (Trading Bot only)

Shows market data including:
- Order book with bids and asks
- Fair value calculation
- Market spread and width
- Position information

Visually highlights:
- Current quotes
- Market dynamics (through color coding)
- Trading safety parameters

Sources: [src/bin/trading-bot/trading-bot.client/Market.ts:1-296]()

### MarketsComponent (Portfolio only)

Displays market data across different trading pairs:
- Price
- Spread
- 24-hour change
- Volume

Allows for filtering and sorting of market data.

Sources: [src/bin/+portfolios/+portfolios.client/Markets.ts:1-161]()

### TakersComponent (Trading Bot only)

Shows recent market trades (taker orders) with:
- Time and price
- Quantity
- Side (bid/ask)

Provides context for market activity outside the bot's own trading.

Sources: [src/bin/trading-bot/trading-bot.client/Takers.ts:1-121]()

### StatsComponent (Trading Bot only)

Provides visual charts for:
- Fair value with EWMA lines
- Market trades
- Wallet balance over time
- Target position

Uses Highcharts for visualization with synchronized time axes.

Sources: [src/bin/trading-bot/trading-bot.client/Stats.ts:1-590]()

## Input Components

### SettingsComponent

Allows configuration of:
- Trading parameters (for Trading Bot)
- Portfolio display parameters (for Portfolio view)

Communicates changes to the server through WebSocket events.

Sources: [src/bin/+portfolios/+portfolios.client/Settings.ts:1-47]()

## Data Visualization

### AG-Grid Integration

The web client uses AG-Grid for tabular data display with features like:
1. Real-time data updates with cell flash highlighting
2. Custom cell rendering for currency values
3. Sorting, filtering, and pagination
4. Dynamic styling based on data values (e.g., bid/ask coloring)

All grid components implement custom cell renderers for specialized data display, particularly for currency amounts and pricing information.

Sources: [src/bin/+portfolios/+portfolios.client/Orders.ts:69-181](), [src/bin/+portfolios/+portfolios.client/Wallets.ts:60-177]()

### Highcharts Integration

For time-series data visualization, the web client uses Highcharts with:
1. Multiple synchronized charts with shared time axes
2. Custom tooltips for detailed information
3. Multiple data series overlay (e.g., fair value, EWMA, trades)
4. Interactive zoom and pan

The StatsComponent demonstrates extensive use of Highcharts for visualizing market data, order execution, and wallet balances over time.

Sources: [src/bin/trading-bot/trading-bot.client/Stats.ts:109-518]()

## UI and Styling

### Responsive Design

The web client uses Bootstrap for responsive layout:
1. Grid system for adapting to different screen sizes
2. Components sized relative to container dimensions
3. Mobile-friendly navigation and interaction patterns

### Theme Support

The application supports both light and dark themes:
1. Theme detection based on time of day or user preference
2. Synchronized theming across all components, including AG-Grid and Highcharts
3. High-contrast color schemes for improved readability

```mermaid
flowchart TD
    ThemeDetection["Theme Detection"]
    UserPreference["User Preference"]
    TimeOfDay["Time of Day<br>(9am-9pm = Light)"]
    
    ThemeDetection --> UserPreference
    ThemeDetection --> TimeOfDay
    
    UserPreference -- "Override" --> ThemeSelection
    TimeOfDay -- "Default" --> ThemeSelection
    
    subgraph "Theme Application"
        ThemeSelection["Theme Selection<br>(Light/Dark)"]
        BodyClass["Document Body Class"]
        GridTheme["AG-Grid Theme"]
        ChartTheme["Highcharts Theme"]
        BackgroundStyle["Background Style"]
    end
    
    ThemeSelection --> BodyClass
    ThemeSelection --> GridTheme
    ThemeSelection --> ChartTheme
    ThemeSelection --> BackgroundStyle
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:132-155](), [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss:1-298]()

## Bootstrap Process

The application bootstrap sequence follows these steps:

1. Load main JavaScript bundle
2. Initialize `KComponent` as the root component
3. Register all client components and dependencies
4. Establish WebSocket connection
5. Subscribe to initial data feeds (product, connectivity)
6. Render the appropriate client component based on the application type

```mermaid
flowchart TD
    Entry["Entry Point (Main.ts)"]
    Bootstrap["bootstrapModule()"]
    KComponent["KComponent Initialization"]
    SocketClient["Socket.Client Creation"]
    Subscribe["Register Subscribers"]
    
    subgraph "Component Tree"
        ClientComponent["Load Client Component<br>(Trading or Portfolio)"]
        DisplayComponents["Load Display Components"]
        InputComponents["Load Input Components"]
    end
    
    Entry --> Bootstrap
    Bootstrap --> KComponent
    KComponent --> SocketClient
    SocketClient --> Subscribe
    Subscribe --> ClientComponent
    ClientComponent --> DisplayComponents
    ClientComponent --> InputComponents
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:189-204](), [src/lib/Krypto.ninja-client/Makefile:41-47]()

## WebSocket Communication Details

The WebSocket communication follows a publish-subscribe pattern:

1. Components register subscribers for specific topics
2. The server pushes updates for those topics
3. Subscribers notify registered components of updates
4. Components render the updated data
5. User actions trigger events through the Fire interface
6. The server processes these events and sends appropriate responses

```mermaid
classDiagram
    class Socket {
        +Client
        +Subscriber
        +Fire
    }
    
    class Client {
        +constructor()
    }
    
    class Subscriber {
        +constructor(topic)
        +registerSubscriber(handler)
        +registerDisconnectedHandler(handler)
    }
    
    class Fire {
        +constructor(topic)
        +fire(data)
    }
    
    class Topics {
        +OrderStatusReports
        +MarketData
        +FairValue
        +Position
        +Trades
        +QuotingParametersChange
        +SubmitNewOrder
        +CancelOrder
        +Connectivity
        +ProductAdvertisement
        +ApplicationState
    }
    
    Socket *-- Client
    Socket *-- Subscriber
    Socket *-- Fire
    Subscriber --> Topics
    Fire --> Topics
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:94-105](), [src/bin/+portfolios/+portfolios.client/Client.ts:54-68]()

## Build and Bundling

The Web Client build process:

1. Uses TypeScript for type-safe development
2. Compiles to JavaScript using the TypeScript compiler
3. Bundles modules using esbuild
4. Minifies the bundle using uglifyjs
5. Compresses CSS using Sass
6. Packages static assets (fonts, images)

This process is managed by Make targets in the Makefile.

Sources: [src/lib/Krypto.ninja-client/Makefile:1-119]()

## Conclusion

The Web Client provides a comprehensive user interface for monitoring and controlling trading bots and managing portfolios. Its component-based architecture using Angular enables modular development and maintenance, while real-time WebSocket communication ensures timely updates of market data and trading activity. The responsive design and theme support make it usable across different devices and user preferences.

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/+portfolios/+portfolios.client/Markets.ts](src/bin/+portfolios/+portfolios.client/Markets.ts)
- [src/bin/+portfolios/+portfolios.client/Wallets.ts](src/bin/+portfolios/+portfolios.client/Wallets.ts)
- [src/bin/trading-bot/trading-bot.client/Client.ts](src/bin/trading-bot/trading-bot.client/Client.ts)
- [src/bin/trading-bot/trading-bot.client/Market.ts](src/bin/trading-bot/trading-bot.client/Market.ts)
- [src/bin/trading-bot/trading-bot.client/Orders.ts](src/bin/trading-bot/trading-bot.client/Orders.ts)
- [src/bin/trading-bot/trading-bot.client/Stats.ts](src/bin/trading-bot/trading-bot.client/Stats.ts)
- [src/bin/trading-bot/trading-bot.client/Takers.ts](src/bin/trading-bot/trading-bot.client/Takers.ts)
- [src/bin/trading-bot/trading-bot.client/Trades.ts](src/bin/trading-bot/trading-bot.client/Trades.ts)
- [src/bin/trading-bot/trading-bot.test.h](src/bin/trading-bot/trading-bot.test.h)
- [src/lib/Krypto.ninja-client/Makefile](src/lib/Krypto.ninja-client/Makefile)
- [src/lib/Krypto.ninja-client/www/js/Shared.ts](src/lib/Krypto.ninja-client/www/js/Shared.ts)

</details>



This document details the user interface components of the Krypto-trading-bot system. It covers the Angular-based frontend architecture, component hierarchy, and how these components display and interact with trading data. For information about data visualization specifically, see [Data Visualization](#5.2).

## Technology Stack

The Krypto-trading-bot UI is built using the following technologies:

| Technology | Purpose |
|------------|---------|
| Angular | Component framework for UI |
| ag-Grid | Data grid for displaying orders, trades, and market data |
| Highcharts | Interactive charting for price and trade visualization |
| Bootstrap | Basic styling and layout |
| WebSockets | Real-time data communication with the server |
| SASS | CSS preprocessing for styling |
| TypeScript | Type-safe JavaScript for application logic |

Sources: [src/lib/Krypto.ninja-client/Makefile:76-113]()

## Component Architecture

The UI follows a hierarchical component structure with the `KComponent` serving as the root component that bootstraps the application.

```mermaid
classDiagram
    class "KComponent" {
        +Root component
        +Manages connection state
        +Controls theme
        +Main application layout
    }
    class "ClientComponent" {
        +Main dashboard
        +Manages component layout
        +Handles UI events
    }
    class "OrdersComponent" {
        +Displays open orders
        +Allows order cancellation
    }
    class "TradesComponent" {
        +Shows filled orders
        +Displays matched trades
    }
    class "MarketComponent" {
        +Shows order book
        +Displays market data
    }
    class "StatsComponent" {
        +Charts for price data
        +Visualizes positions
    }
    class "TakersComponent" {
        +Shows market trades
    }
    class "WalletsComponent" {
        +Displays balance data
    }
    class "MarketsComponent" {
        +Shows market pairs
    }
    class "Socket.Client" {
        +WebSocket communication
    }

    "KComponent" --> "ClientComponent"
    "KComponent" --> "Socket.Client"
    "ClientComponent" --> "OrdersComponent"
    "ClientComponent" --> "TradesComponent"
    "ClientComponent" --> "MarketComponent"
    "ClientComponent" --> "StatsComponent"
    "ClientComponent" --> "TakersComponent"
    "WalletsComponent" --> "MarketsComponent"
```

Sources: 
- [src/lib/Krypto.ninja-client/www/js/Shared.ts:16-187]()
- [src/bin/trading-bot/trading-bot.client/Client.ts:5-154]()

## UI Layout and Data Flow

The following diagram illustrates how data flows from the server to the UI components and how the components are organized in the layout:

```mermaid
flowchart TD
    subgraph "Server"
        ServerData["Trading Bot Engine"]
    end
    
    subgraph "WebSocket Communication"
        Socket["Socket.Client"]
    end
    
    subgraph "UI Components"
        KComponent["KComponent\n(Root Container)"]
        
        subgraph "Main Dashboard"
            Client["ClientComponent"]
            
            subgraph "Left Panel"
                StateButton["State & Controls"]
                Wallet["Wallet Summary"]
            end
            
            subgraph "Center Panel"
                Market["MarketComponent\n(Order Book)"]
                Orders["OrdersComponent\n(Open Orders)"]
                Trades["TradesComponent\n(Filled Orders)"]
            end
            
            subgraph "Right Panel"
                Takers["TakersComponent\n(Market Trades)"]
            end
            
            subgraph "Charts Panel"
                Stats["StatsComponent\n(Charts & Graphs)"]
            end
        end
        
        subgraph "Portfolio View"
            Wallets["WalletsComponent"]
            Markets["MarketsComponent"]
        end
    end
    
    ServerData --> Socket
    Socket --> KComponent
    KComponent --> Client
    KComponent --> Wallets
    
    Client --> StateButton
    Client --> Wallet
    Client --> Market
    Client --> Orders
    Client --> Trades
    Client --> Takers
    Client --> Stats
    
    Wallets --> Markets
```

Sources:
- [src/lib/Krypto.ninja-client/www/js/Shared.ts:94-186]()
- [src/bin/trading-bot/trading-bot.client/Client.ts:6-153]()

## Key Component Details

### KComponent (Root Component)

The `KComponent` serves as the application entry point and provides:

1. Application bootstrapping
2. WebSocket connection management
3. Exchange connection status display
4. Theme switching (light/dark mode)
5. Container for all other components

Key functionality:
- Registers subscribers for exchange data
- Manages the application state
- Controls the UI theme based on user preference or time of day
- Handles Matryoshka mode (embedding another instance)

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:16-187]()

### ClientComponent

The `ClientComponent` functions as the main dashboard container and manages:

1. Layout of trading interface elements
2. Component interactions
3. User control actions
4. Configuration interface

Key functionality:
- Order management (cancel, clean)
- Display toggles (settings, takers, stats)
- Trading frequency and position metrics
- CryptoWatch embedding for external chart views

Sources: [src/bin/trading-bot/trading-bot.client/Client.ts:6-398]()

### OrdersComponent

The `OrdersComponent` displays active orders in an ag-Grid table showing:

1. Order status and details
2. Cancellation controls
3. Order timing and latency

```mermaid
graph LR
    subgraph "OrdersComponent"
        Grid["ag-Grid-angular"]
        CancelButton["Cancel Button"]
        OrderData["Order Data\n- Side\n- Price\n- Quantity\n- Type\n- Time\n- Latency"]
    end
    
    Socket["Socket.IFire\nModels.CancelOrder"] <-- "Cancel\nRequest" --- CancelButton
    
    OrderData --> Grid
```

Sources: [src/bin/trading-bot/trading-bot.client/Orders.ts:1-156]()

### TradesComponent

The `TradesComponent` displays completed trades with:

1. Trade history in an ag-Grid table
2. Matched trades (pongs) when using safety modes
3. Trade execution details
4. Profit/loss calculation

Key functionality:
- Trade cleanup
- Trade matching visualization
- Audio alerts for completed trades
- Emissions of trade data for charts

Sources: [src/bin/trading-bot/trading-bot.client/Trades.ts:1-262]()

### MarketComponent

The `MarketComponent` presents the current market state:

1. Order book visualization
2. Bid/ask price levels
3. Market width metrics
4. Quote status indicators

Key features:
- Visual order book with bid/ask levels
- Size visualization using gradient backgrounds
- Own order highlighting
- Fair value and trading safety indicators

Sources: [src/bin/trading-bot/trading-bot.client/Market.ts:1-296]()

### StatsComponent

The `StatsComponent` provides visual data representation using Highcharts:

1. Fair value and trade charts
2. Position and wallet balance charts
3. EWMA (Exponentially Weighted Moving Average) indicators
4. Market size visualization

Key charts:
- Fair value chart with trades overlay
- Base wallet position and target
- Quote wallet position and value
- Technical indicators for trading decisions

Sources: [src/bin/trading-bot/trading-bot.client/Stats.ts:1-590]()

### WalletsComponent and MarketsComponent

Used in the portfolio view:

1. `WalletsComponent`: Displays account balances across currencies
2. `MarketsComponent`: Shows available trading markets for selected currencies

Key features:
- Currency selection
- Balance visualization
- Market pair details
- Price and spread information

Sources:
- [src/bin/+portfolios/+portfolios.client/Wallets.ts:1-243]()
- [src/bin/+portfolios/+portfolios.client/Markets.ts:1-161]()

## Data Grid Implementation

The Krypto-trading-bot UI extensively uses ag-Grid for tabular data display. The implementation includes:

| Feature | Description |
|---------|-------------|
| Custom Cell Renderers | Format prices, sizes, and times with appropriate styling |
| Real-time Updates | Cell flashing for changed values |
| Row Selection | Interactive rows for detailed views |
| Sorting and Filtering | Data organization capabilities |
| Responsive Layout | Adapts to screen sizes |

Example grid configuration from OrdersComponent:

```typescript
// Grid options configuration pattern used throughout the application
private grid: GridOptions = <GridOptions>{
  suppressNoRowsOverlay: true,
  defaultColDef: { sortable: true, resizable: true, flex: 1 },
  rowHeight: 28,
  headerHeight: 25,
  columnDefs: [
    // Column definitions with formatters
    // Action columns
    // Data columns with type-specific rendering
  ]
};
```

Sources:
- [src/bin/trading-bot/trading-bot.client/Orders.ts:29-119]()
- [src/bin/trading-bot/trading-bot.client/Trades.ts:43-174]()
- [src/bin/+portfolios/+portfolios.client/Wallets.ts:60-177]()

## Real-time Data Binding

Data flows through the application using a WebSocket-based subscription model:

```mermaid
sequenceDiagram
    participant Server as "Trading Bot Engine"
    participant Socket as "Socket.Client"
    participant Subscriber as "Socket.Subscriber"
    participant Component as "UI Component"
    
    Server->>Socket: Market data updates
    Socket->>Subscriber: Data message
    Subscriber->>Component: registerSubscriber callback
    Component->>Component: Update UI state
    
    Component->>Socket.Fire: User action
    Socket.Fire->>Server: Command message
    Server->>Server: Process command
    Server->>Socket: Updated state
    Socket->>Subscriber: Updated data message
    Subscriber->>Component: registerSubscriber callback
```

Key implementation patterns:

1. Components subscribe to topics using `Socket.Subscriber`
2. Data is pushed to components when received
3. User actions are sent via `Socket.Fire`
4. Disconnection handling via `registerDisconnectedHandler`

Example from ClientComponent:

```typescript
// Subscription pattern used in components
new Socket.Subscriber(Models.Topics.QuotingParametersChange)
  .registerSubscriber((o: Models.QuotingParameters) => { 
    this.quotingParameters = o; 
  });
```

Sources:
- [src/lib/Krypto.ninja-client/www/js/Shared.ts:94-102]()
- [src/bin/trading-bot/trading-bot.client/Client.ts:198-237]()

## Theming and Styling

The UI supports both light and dark themes with:

1. Dynamic theme switching
2. Time-based automatic theme selection
3. Grid theme coordination with application theme
4. Responsive layout for different screen sizes

Theme implementation details:
- CSS classes for theme-specific styling
- Dynamic background generation
- Persistence of user theme preference
- CSS transitions for smooth appearance changes

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:132-146]()

## Bootstrap and Initialization

The application initialization follows this process:

1. Angular bootstrapping through `bootstrapModule` function
2. Component registration and module creation
3. WebSocket connection establishment
4. Initial data loading from server
5. UI rendering and theme application

```typescript
// Bootstrap pattern used in the application
export function bootstrapModule(declarations: any[]) {
  @NgModule({
    imports: [
      BrowserModule,
      FormsModule,
      HighchartsChartModule,
      AgGridModule
    ],
    declarations: [KComponent].concat(declarations),
    bootstrap: [KComponent]
  })
  class KModule {};

  enableProdMode();
  platformBrowserDynamic().bootstrapModule(KModule);
};
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:189-204]()

---

# Page: Data Visualization

# Data Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/+portfolios/+portfolios.client/Client.ts](src/bin/+portfolios/+portfolios.client/Client.ts)
- [src/bin/+portfolios/+portfolios.client/Markets.ts](src/bin/+portfolios/+portfolios.client/Markets.ts)
- [src/bin/+portfolios/+portfolios.client/Orders.ts](src/bin/+portfolios/+portfolios.client/Orders.ts)
- [src/bin/+portfolios/+portfolios.client/Settings.ts](src/bin/+portfolios/+portfolios.client/Settings.ts)
- [src/bin/+portfolios/+portfolios.client/Wallets.ts](src/bin/+portfolios/+portfolios.client/Wallets.ts)
- [src/bin/+portfolios/+portfolios.data.h](src/bin/+portfolios/+portfolios.data.h)
- [src/bin/trading-bot/trading-bot.client/Client.ts](src/bin/trading-bot/trading-bot.client/Client.ts)
- [src/bin/trading-bot/trading-bot.client/Market.ts](src/bin/trading-bot/trading-bot.client/Market.ts)
- [src/bin/trading-bot/trading-bot.client/Orders.ts](src/bin/trading-bot/trading-bot.client/Orders.ts)
- [src/bin/trading-bot/trading-bot.client/Stats.ts](src/bin/trading-bot/trading-bot.client/Stats.ts)
- [src/bin/trading-bot/trading-bot.client/Takers.ts](src/bin/trading-bot/trading-bot.client/Takers.ts)
- [src/bin/trading-bot/trading-bot.client/Trades.ts](src/bin/trading-bot/trading-bot.client/Trades.ts)
- [src/lib/Krypto.ninja-client/Makefile](src/lib/Krypto.ninja-client/Makefile)
- [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss](src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss)
- [src/lib/Krypto.ninja-client/www/css/bootstrap.scss](src/lib/Krypto.ninja-client/www/css/bootstrap.scss)
- [src/lib/Krypto.ninja-client/www/js/Shared.ts](src/lib/Krypto.ninja-client/www/js/Shared.ts)

</details>



This document provides an overview of the data visualization components and techniques used in the Krypto-trading-bot system. It covers the various visualization methods, their implementation, data flow, and how real-time trading data is presented to users.

For information about the web client interface in general, see [Web Client](#5).
For information about the specific UI components without focusing on data visualization, see [UI Components](#5.1).

## Visualization Architecture

The Krypto-trading-bot employs a reactive visualization architecture that transforms real-time trading data into interactive visual components. The system uses two main visualization libraries:

1. **AG-Grid**: For tabular data such as orders, trades, market depth, and portfolio information
2. **Highcharts**: For time-series charts of prices, wallet values, and other metrics

### Visualization Component Structure

```mermaid
graph TD
    subgraph "ClientComponent"
        Client["ClientComponent<br>(Layout Container)"]
        Client -->|"[orders]"| Orders["OrdersComponent<br>(Order Tables)"]
        Client -->|"[trade]"| Trades["TradesComponent<br>(Trade History)"]
        Client -->|"[market]"| Market["MarketComponent<br>(Market Data)"]
        Client -->|"[wallets]"| Wallets["WalletsComponent<br>(Portfolio Data)"]
        Client -->|"[tradesChart, marketChart]"| Stats["StatsComponent<br>(Charts)"]
    end
    
    subgraph "Data Sources"
        Models["Socket.Subscriber<br>(WebSocket Data)"]
    end
    
    Models -->|"OrderStatusReports"| Client
    Models -->|"Position"| Client
    Models -->|"MarketData"| Client
    Models -->|"Trades"| Client
    Models -->|"FairValue"| Client
```

Sources: [src/bin/trading-bot/trading-bot.client/Client.ts:154-192](), [src/bin/+portfolios/+portfolios.client/Client.ts:34-70]()

### Data Flow for Visualization

```mermaid
sequenceDiagram
    participant Server as "Engine (Server)"
    participant Socket as "Socket.Subscriber"
    participant Component as "Client Component"
    participant Visual as "Visualization Component"
    participant UI as "UI (AG-Grid/Highcharts)"
    
    Server->>Socket: Send data update (WebSocket)
    Socket->>Component: Notify of update (Callback)
    Component->>Visual: Pass new data ([Input] binding)
    Visual->>Visual: Transform data (addRowData/updateCharts)
    Visual->>UI: Update visualization (API call)
    UI-->>Visual: Render complete
```

Sources: [src/bin/trading-bot/trading-bot.client/Client.ts:197-237](), [src/lib/Krypto.ninja-client/www/js/Shared.ts:94-112]()

## Grid-Based Visualizations

The system extensively uses AG-Grid for tabular data display. Each grid is customized with specific column definitions, formatters, and interaction handlers.

### Orders Grid

The Orders grid displays open orders with details like price, quantity, side, and value. It includes functionality for canceling orders and editing order details.

Key features:
- Interactive cancel buttons for each order
- Conditional formatting for buy/sell orders
- Real-time updates with visual indicators for changes
- Ability to edit orders with double-click

```mermaid
graph TD
    subgraph "Orders Component"
        OrdersGrid["AG-Grid Instance"]
        OrderData["Order Data Array"]
        CancelHandler["Cancel Order Handler"]
        EditHandler["Edit Order Handler"]
    end
    
    OrderData -->|"setRowData()"| OrdersGrid
    OrdersGrid -->|"cellClicked"| CancelHandler
    OrdersGrid -->|"cellValueChanged"| EditHandler
    CancelHandler -->|"Socket.Fire"| CancelRequest["CancelOrder Request"]
    EditHandler -->|"Socket.Fire"| EditRequest["EditOrder Request"]
```

Sources: [src/bin/+portfolios/+portfolios.client/Orders.ts:39-286](), [src/bin/trading-bot/trading-bot.client/Orders.ts:17-155]()

### Trades Grid

The Trades grid displays executed trades with details about execution time, price, quantity, and value. It also shows matched trades (pings/pongs) for certain trading strategies.

Key features:
- Visual distinction between buys and sells
- Matched trade highlighting (pongs)
- Trade metrics (P&L calculations)
- Clean trade functionality

Sources: [src/bin/trading-bot/trading-bot.client/Trades.ts:17-262]()

### Market Data Grid

The Market component displays the order book with bid and ask levels. It dynamically updates as market data changes and highlights the current quotes.

Key features:
- Split view for bids and asks
- Visual size indicators
- Highlighting for current quoting levels
- Dynamic updating with minimal DOM changes

Sources: [src/bin/trading-bot/trading-bot.client/Market.ts:76-296]()

### Portfolio/Wallets Grid

The Wallets component displays portfolio balances with details on available, held, and total amounts. It calculates value in the currently selected currency.

Key features:
- Expandable rows to show market details
- Value calculation in selected currency
- Percentage allocation display
- Visual indicators for balance changes

```mermaid
graph TD
    subgraph "Wallets Component"
        WalletsGrid["AG-Grid Instance"]
        PortfolioData["Portfolio Data"]
        MarketData["Market Data"]
        RowExpandHandler["Row Expand Handler"]
        MarketsComponent["Markets Component<br>(Nested Grid)"]
    end
    
    PortfolioData -->|"setRowData()"| WalletsGrid
    WalletsGrid -->|"rowClicked"| RowExpandHandler
    RowExpandHandler -->|"setRowHeight()"| WalletsGrid
    RowExpandHandler -->|"[market]='selection'"| MarketsComponent
    MarketData -->|"[markets]"| MarketsComponent
```

Sources: [src/bin/+portfolios/+portfolios.client/Wallets.ts:27-242](), [src/bin/+portfolios/+portfolios.client/Markets.ts:17-161]()

## Chart-Based Visualizations

The system uses Highcharts for time-series data visualization. Charts are configured in the `StatsComponent` and update in real-time as new data arrives.

### Fair Value and Trades Chart

The main chart displays fair value, market width, executed trades, and various EWMA lines:

- Fair value line
- Market width range
- Buy/sell trades as bubbles
- EWMA lines (short, medium, long, very long)
- Statistical indicators (STDEV)
- Market size columns

```mermaid
graph TD
    subgraph "Stats Component"
        FVChart["Fair Value Chart<br>(Highcharts)"]
        TradesData["Trades Data"]
        FairValueData["Fair Value Data"]
        MarketWidthData["Market Width Data"]
        EWMAData["EWMA Data"]
    end
    
    TradesData -->|"addPoint()"| FVChart
    FairValueData -->|"addPoint()"| FVChart
    MarketWidthData -->|"addPoint()"| FVChart
    EWMAData -->|"addPoint()"| FVChart
```

Sources: [src/bin/trading-bot/trading-bot.client/Stats.ts:109-351]()

### Wallet Value Charts

Two additional charts display wallet values over time:
- Base wallet chart (cryptocurrency amounts)
- Quote wallet chart (fiat currency values)

Each chart shows:
- Total value
- Target position
- Available and held amounts
- Position divergence ranges

Sources: [src/bin/trading-bot/trading-bot.client/Stats.ts:354-434](), [src/bin/trading-bot/trading-bot.client/Stats.ts:436-516]()

## Real-Time Updates and Data Flow

The visualization system is built around real-time data updates through WebSockets. The `Socket.Subscriber` class is used to subscribe to specific data topics, and components update their displays when new data arrives.

### WebSocket Subscription Flow

```mermaid
graph TD
    subgraph "Server Side"
        Engine["Engine"]
        subgraph "Data Types"
            MarketData["Market Data"]
            OrderData["Order Data"]
            TradeData["Trade Data"] 
            WalletData["Wallet Data"]
            FairValueData["Fair Value Data"]
        end
    end
    
    subgraph "Client Side"
        SocketClient["Socket.Client"]
        subgraph "Topic Subscribers"
            MarketSubscriber["MarketData Subscriber"]
            OrderSubscriber["OrderStatusReports Subscriber"]
            TradeSubscriber["Trades Subscriber"]
            WalletSubscriber["Position Subscriber"]
            FVSubscriber["FairValue Subscriber"]
        end
        subgraph "Visualization Components"
            MarketComponent["MarketComponent"]
            OrdersComponent["OrdersComponent"]
            TradesComponent["TradesComponent"]
            WalletsComponent["WalletsComponent"]
            StatsComponent["StatsComponent"]
        end
    end
    
    Engine --> MarketData
    Engine --> OrderData
    Engine --> TradeData
    Engine --> WalletData
    Engine --> FairValueData
    
    MarketData -->|"WebSocket"| SocketClient
    OrderData -->|"WebSocket"| SocketClient
    TradeData -->|"WebSocket"| SocketClient
    WalletData -->|"WebSocket"| SocketClient
    FairValueData -->|"WebSocket"| SocketClient
    
    SocketClient --> MarketSubscriber
    SocketClient --> OrderSubscriber
    SocketClient --> TradeSubscriber
    SocketClient --> WalletSubscriber
    SocketClient --> FVSubscriber
    
    MarketSubscriber -->|"Callback"| MarketComponent
    OrderSubscriber -->|"Callback"| OrdersComponent
    TradeSubscriber -->|"Callback"| TradesComponent
    WalletSubscriber -->|"Callback"| WalletsComponent
    FVSubscriber -->|"Callback"| StatsComponent
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:94-106](), [src/bin/trading-bot/trading-bot.client/Client.ts:197-237]()

### Component Update Pattern

Components use Angular's `@Input` properties to receive data updates, which trigger methods to update the visual representation:

```typescript
@Input() set orders(o: Models.Order[]) {
  this.addRowData(o);
};
```

The `addRowData()` method then transforms the data and updates the AG-Grid instance:

```typescript
private addRowData = (o: Models.Order[]) => {
  if (!this.api) return;
  
  // Transform data
  var add: any[] = [];
  o.forEach(o => {
    add.push({
      // Transform order data to display format
    });
  });
  
  // Update grid
  this.api.setGridOption('rowData', []);
  if (add.length) this.api.applyTransaction({add: add});
};
```

Similar patterns are used for chart updates in the `StatsComponent`:

```typescript
@Input() set tradesChart(o: Models.TradeChart) {
  if (!o.price) return;
  let time = new Date().getTime();
  this.Highcharts.charts[this.fvChart].series[...].addPoint([time, o.price], false);
  // More chart updates
  this.updateCharts(time);
};
```

Sources: [src/bin/trading-bot/trading-bot.client/Orders.ts:23-155](), [src/bin/trading-bot/trading-bot.client/Stats.ts:60-76]()

## Styling and Themes

The system supports both light and dark themes for data visualization, with specific styling for each visualization component.

### Theme Implementation

The system detects the user's preferred theme and applies appropriate styles:

```typescript
private setTheme = () => {
  if (this.system_theme==(document.body.classList.contains('theme-dark')?'dark':'light'))
    return;
  // Apply theme styles
  document.body.style.backgroundColor = this.system_theme=='dark' ? '#222' : '#FFF';
  // Update AG-Grid themes
  [...document.getElementsByTagName('ag-grid-angular')].forEach(o => {
    o.classList.add('ag-theme-alpine' + (this.system_theme=='dark'?'-dark':''));
    o.classList.remove('ag-theme-alpine' + (this.system_theme=='dark'?'':'-dark'));
  });
};
```

Charts also adapt to the current theme using customized styles and color schemes.

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:132-155](), [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss:1-298]()

## Data Formatting Utilities

The system includes several utilities for formatting data consistently across visualizations:

### Number Formatting

The `Shared.str()` function formats numbers with the appropriate decimal precision:

```typescript
export function str(val: number, decimals: number): string {
  return val.toLocaleString([].concat(navigator.languages), {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals
  });
};
```

### Row Data Updates

The `Shared.resetRowData()` function updates grid rows with visual indicators for value changes:

```typescript
export function resetRowData(name: string, val: string, node: RowNode): string[] {
  var dir   = '';
  var _val  = num(val);
  var _data = num(node.data[name]);
  if      (_val > _data) dir = 'up-data';
  else if (_val < _data) dir = 'down-data';
  if (dir != '') {
    node.data['dir_' + name] = dir;
    node.setDataValue(name, val);
  }
  return dir != '' ? [name] : [];
};
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:235-247](), [src/lib/Krypto.ninja-client/www/js/Shared.ts:222-233]()

## Responsive Design and Layout

The visualization components are designed to be responsive, adjusting to different screen sizes and resizing events:

```typescript
private onGridReady($event: any) {
  if ($event.api) this.api = $event.api;
};
```

Grid components include resize handlers:

```html
<ag-grid-angular
  class="ag-theme-alpine"
  style="height: 131px;width: 99.80%;"
  (window:resize)="onGridReady($event)"
  (gridReady)="onGridReady($event)"
  [gridOptions]="grid"></ag-grid-angular>
```

Sources: [src/bin/trading-bot/trading-bot.client/Orders.ts:9-15](), [src/bin/+portfolios/+portfolios.client/Wallets.ts:17-24]()

## Integration Points

The visualization components integrate with other parts of the system in several ways:

1. **Data Subscriptions**: Components subscribe to data topics via `Socket.Subscriber`
2. **Action Firing**: Components fire actions (e.g., canceling orders) via `Socket.Fire`
3. **Event Propagation**: Components emit events to parent components via `@Output`
4. **Property Binding**: Components receive data from parent components via `@Input`

This integration allows for a responsive and interactive trading interface that updates in real-time as market conditions change.

Sources: [src/bin/trading-bot/trading-bot.client/Client.ts:197-237](), [src/bin/+portfolios/+portfolios.client/Orders.ts:39-47]()

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Krypto.ninja-test.h](src/lib/Krypto.ninja-test.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



This document describes the foundational data structures used throughout the Krypto-trading-bot system. These structures form the backbone of the trading platform, representing market data, orders, wallets, and communication abstractions. Understanding these core data structures is essential for developers working with the codebase or extending its functionality.

For information about system architecture, see [Architecture](#2). For details about client-server interaction, see [Client-Server Interaction](#2.3).

## Core Data Types

The system defines several fundamental data types that are used throughout the codebase:

```cpp
using Price  = double;
using Amount = double;
using Clock  = long long int;
```

These type aliases provide semantic meaning to otherwise generic numeric types:
- `Price`: Represents cryptocurrency price values (double precision)
- `Amount`: Represents cryptocurrency amounts/quantities (double precision)
- `Clock`: Represents time values in milliseconds since epoch (64-bit integer)

The system also defines several key enumerations:

| Enumeration | Values | Purpose |
|-------------|--------|---------|
| `Connectivity` | `Disconnected`, `Connected` | Represents connection state to exchange |
| `Status` | `Waiting`, `Working`, `Terminated` | Represents order processing status |
| `Side` | `Bid`, `Ask` | Represents trading direction (buy/sell) |
| `TimeInForce` | `GTC`, `IOC`, `FOK` | Represents order time-in-force policies |
| `OrderType` | `Limit`, `Market` | Represents order execution type |

Sources: [src/lib/Krypto.ninja-apis.h:4-9](), [src/lib/Krypto.ninja-lang.h:71-77]()

## Market Data Structures

### Level and Levels

The `Level` and `Levels` structures form the foundation for the orderbook representation.

```mermaid
classDiagram
    class Level {
        +Price price
        +Amount size
    }
    
    class Levels {
        +vector~Level~ bids
        +vector~Level~ asks
        +static Levels reduce(size_t max, Levels levels)
        +static void update(Side side, Price price, Amount size, Levels* levels)
    }

    Levels "1" o-- "many" Level : contains
```

The `Level` structure represents a single price level in the orderbook with:
- `price`: The price point
- `size`: The volume available at this price

The `Levels` structure maintains the complete orderbook with:
- `bids`: Collection of buy orders sorted by price (descending)
- `asks`: Collection of sell orders sorted by price (ascending)
- Static utility methods for reducing levels (limiting depth) and updating levels

Sources: [src/lib/Krypto.ninja-apis.h:11-65]()

### Ticker

The `Ticker` structure provides a snapshot of current market conditions for a trading pair:

```mermaid
classDiagram
    class Ticker {
        +string symbol
        +string base
        +string quote
        +Price price
        +Price bestask
        +Price bestbid
        +Price spread
        +double open
        +Amount volume
    }
```

This structure contains:
- Symbol and currency information (`symbol`, `base`, `quote`)
- Current market prices (`price`, `bestask`, `bestbid`, `spread`)
- Market activity metrics (`open`, `volume`)

Sources: [src/lib/Krypto.ninja-apis.h:67-90]()

## Order and Trading Structures

### Order Structure

The `Order` structure is one of the most critical data structures, representing trading orders with all their attributes and lifecycle state:

```mermaid
classDiagram
    class Order {
        +string symbol
        +Side side
        +Price price
        +Amount quantity
        +Clock time
        +bool isPong
        +string orderId
        +string exchangeId
        +Status status
        +Amount qtyFilled
        +OrderType type
        +TimeInForce timeInForce
        +bool manual
        +Clock latency
        +Price pricePrecision
        +Amount quantityPrecision
        +static Order* update(Order raw, Order* order)
        +static bool replace(Price price, bool isPong, Order* order)
        +static bool cancel(Order* order)
    }
```

Key attributes include:
- Order identification (`orderId`, `exchangeId`, `symbol`)
- Order parameters (`side`, `price`, `quantity`, `type`, `timeInForce`)
- Order state (`status`, `qtyFilled`, `time`, `latency`)
- Precision settings (`pricePrecision`, `quantityPrecision`)
- Metadata flags (`isPong` for ping-pong strategies, `manual` for user-submitted orders)

Static methods provide functionality for order lifecycle management:
- `update()`: Updates an existing order with new information
- `replace()`: Modifies an order's price
- `cancel()`: Marks an order for cancellation

Sources: [src/lib/Krypto.ninja-apis.h:131-207]()

### Trade Structure

The `Trade` structure represents completed trades:

```mermaid
classDiagram
    class Trade {
        +Side side
        +Price price
        +Amount quantity
        +Clock time
    }
```

This simpler structure captures essential trade information:
- `side`: Direction of the trade (buy/sell)
- `price`: Execution price
- `quantity`: Executed amount
- `time`: Timestamp of execution

Sources: [src/lib/Krypto.ninja-apis.h:116-129]()

## Wallet Structure

The `Wallet` structure tracks available and allocated funds:

```mermaid
classDiagram
    class Wallet {
        +Amount amount
        +Amount held
        +string currency
        +Amount total
        +Amount value
        +double profit
        +Wallet& operator=(Wallet raw)
    }
```

Key components:
- `amount`: Available funds (not allocated to orders)
- `held`: Funds allocated to open orders
- `currency`: The currency identifier
- `total`: Sum of available and held funds (`amount + held`)
- `value`: Calculated value in quote currency
- `profit`: Profit/loss tracking

Sources: [src/lib/Krypto.ninja-apis.h:92-114]()

## Gateway Abstraction Hierarchy

The system uses a sophisticated abstraction hierarchy to interact with different cryptocurrency exchanges:

```mermaid
classDiagram
    class GwExchangeData {
        +curl_socket_t loopfd
        +struct decimal
        +bool askForReplace
        +bool askForBalance
        +string (*randId)()
        #struct async
        +virtual void ask_for_data(unsigned int tick)
        +virtual void wait_for_data(Loop* loop)
        +void data(DataEvent ev)
        +void place(Order* order)
        +void replace(Order* order)
        +void cancel(Order* order)
        +void balance()
        #virtual bool async_wallet()
        #virtual vector~Wallet~ sync_wallet()
        #virtual void online(Connectivity connectivity)
    }
    
    class GwExchange {
        +string exchange, apikey, secret, apikeyid
        +string base, quote, symbol
        +string http, ws, unlock
        +Price tickPrice
        +Amount tickSize, minSize, minValue, makeFee, takeFee
        +int maxLevel
        +bool debug
        +Connectivity adminAgreement
        +unordered_map precisions
        +void handshakes(bool nocache)
        +json handshake(bool nocache)
        +void end()
        +void report(Report notes, bool nocache)
        +string latency(function fn)
        +string pairs()
        +virtual string web(string, string) const
        +string web(bool orders) const
        +void disclaimer() const
        +function printer
        +void print(string reason, string highlight) const
        #string webMarket, webOrders
        #virtual void disconnect()
        #virtual bool connected() const
        #virtual json handshakes() const
        #virtual json handshake() const
        #virtual void pairs(string&) const
        #virtual string nonce() const
    }
    
    class Gw {
        +static Gw* new_Gw(string)
    }
    
    class GwApiWs {
        -unsigned int countdown
        -bool subscription
        +void ask_for_data(unsigned int tick)
        +void wait_for_data(Loop* loop)
        #virtual string subscribe()
        #virtual void consume(json)
        #bool connected() const
        #virtual void connect()
        #void emit(string msg)
        #void disconnect()
        #void reconnect(string reason)
        #bool subscribed()
        #bool accept_msg(string msg)
    }

    GwExchangeData <|-- GwExchange
    GwExchange <|-- Gw
    Gw <|-- GwApiWs
```

The gateway classes form the foundation for exchange integration:

1. `GwExchangeData`: Base class that defines data events and core communication methods
   - Handles async events for connectivity, ticker, wallet, levels, orders, and trades
   - Provides interface for placing, replacing, and canceling orders
   - Manages exchange data retrieval

2. `GwExchange`: Extends `GwExchangeData` with exchange-specific information
   - Stores exchange credentials and configuration
   - Manages handshaking with exchanges
   - Provides reporting and monitoring capabilities

3. `Gw`: Factory class for creating specific exchange implementations
   - Provides the `new_Gw` factory method to instantiate appropriate exchange gateway

4. `GwApiWs`: WebSocket-based implementation for exchanges
   - Manages WebSocket connection lifecycle
   - Processes subscription and message handling

Sources: [src/lib/Krypto.ninja-apis.h:209-503]()

### Exchange Connectivity

The system implements several specialized gateway classes to handle different communication protocols:

```mermaid
classDiagram
    GwApiWs <|-- GwApiWsWs
    GwApiWs <|-- GwApiWsFix
    GwApiWs <|-- GwBinance

    class GwApiWsWs {
        #bool connected() const
        #void connect()
        #void disconnect()
        #void emit(string msg)
        #void beam(string msg)
    }
    
    class GwApiWsFix {
        +GwApiWsFix(string t)
        #bool connected() const
        #virtual string logon()
        #void connect()
        #void disconnect()
        #void beam(string msg, string type)
    }
    
    class GwBinance {
        +GwBinance()
        +string web(string base, string quote) const
        #string nonce() const
        #json handshakes() const
        #json handshake() const
    }
```

These specialized classes handle different exchange connectivity requirements:

1. `GwApiWsWs`: For exchanges requiring dual WebSocket connections
2. `GwApiWsFix`: For exchanges using the FIX protocol alongside WebSockets
3. `GwBinance`: Example of a specific exchange implementation

Sources: [src/lib/Krypto.ninja-apis.h:576-673]()

## Communication Protocol Structures

### WebSocket Frame Handling

The `WebSocketFrames` class provides methods for encoding and decoding WebSocket frames:

```mermaid
classDiagram
    class WebSocketFrames {
        #string frame(string data, int opcode, bool mask)
        #string unframe(string& data, string& pong, bool& drop)
    }
```

Key methods:
- `frame()`: Encodes data into a WebSocket frame
- `unframe()`: Decodes incoming WebSocket frames

Sources: [src/lib/Krypto.ninja-data.h:5-66]()

### FIX Protocol Frame Handling

The `FixFrames` class handles Financial Information eXchange (FIX) protocol message encoding and decoding:

```mermaid
classDiagram
    class FixFrames {
        -string target
        -string sender
        +FixFrames(string t, string s)
        #string frame(string data, string type, unsigned long sequence)
        #string unframe(string& data, string& pong, bool& drop)
    }
```

Key methods:
- `frame()`: Creates FIX protocol messages
- `unframe()`: Parses incoming FIX messages

Sources: [src/lib/Krypto.ninja-data.h:68-123]()

## Event Loop and Asynchronous Operations

The system implements a comprehensive event-driven architecture:

```mermaid
classDiagram
    class Loop {
        +class Timer
        +class Async
        +class Poll
        +virtual void timer_ticks_factor(unsigned int) const
        +virtual void timer_1s(TimeEvent)
        +virtual Async* async(function~void()~)
        #virtual curl_socket_t poll()
        #virtual void walk()
        #virtual void end()
    }

    class Timer {
        -unsigned int tick
        -unsigned int ticks
        -vector~TimeEvent~ jobs
        +void ticks_factor(unsigned int factor)
        +void timer_1s()
        +void push_back(TimeEvent data)
    }

    class Async {
        -function~void()~ job
        +Async(function~void()~ data)
        +virtual void wakeup()
        +void ready()
        +void link(function~void()~ data)
    }

    class Poll {
        #curl_socket_t sockfd
        +Poll(curl_socket_t s)
        +virtual void start(curl_socket_t, function~void()~)
        +virtual void stop()
        #virtual void change(int, function~void()~)
    }

    class Events {
        +class Timer
        +class Async
        +class Poll
        -curl_socket_t sockfd
        -Timer timer
        -list~Async~ jobs
        -epoll_event ready[32]
        +Events()
        +void timer_ticks_factor(unsigned int factor) const
        +void timer_1s(TimeEvent data)
        +Loop::Async* async(function~void()~ data)
        #curl_socket_t poll()
        #void walk()
        #void end()
    }

    Loop <|-- Events
    Loop *-- "1" Timer : contains
    Loop *-- "many" Async : contains
    Loop *-- "many" Poll : contains
```

The event loop system provides:

1. `Loop`: Abstract base class defining the event loop interface
   - Manages timers for periodic events
   - Handles asynchronous operations
   - Provides socket polling capabilities

2. `Timer`: Handles periodic events
   - Maintains a collection of callback functions
   - Triggers events on 1-second intervals

3. `Async`: Manages asynchronous operations
   - Provides a mechanism for non-blocking execution
   - Supports callbacks for completion notification

4. `Poll`: Handles socket polling
   - Monitors sockets for I/O readiness
   - Executes callbacks when data is available

5. `Events`: Platform-specific implementation of the event loop
   - Provides concrete implementations for different platforms

Sources: [src/lib/Krypto.ninja-data.h:125-446]()

## Curl HTTP and WebSocket Implementation

The system uses libcurl for HTTP and WebSocket communications:

```mermaid
classDiagram
    class Curl {
        +class WebSocket
        +class WebSocketTwin
        +class FixSocket
        +class Easy
        +class Web
    }

    class Easy {
        #string in
        -string out
        -unique_ptr~CURL~ curl
        #void cleanup()
        #bool connected()
        #CURLcode connect(string url, string header, string res1, string res2)
        #CURLcode send_recv()
        #CURLcode emit(string data)
    }

    class WebSocket {
        +WebSocket()
        +bool connected() const
        +CURLcode connect(string url)
        +void start(curl_socket_t fd, function~void()~ fn)
        +CURLcode send_recv()
        +CURLcode emit(string data, unsigned int opcode)
        +string unframe()
        +void cleanup()
    }

    class WebSocketTwin {
        +WebSocketTwin()
        +bool connected() const
        +CURLcode connect(string url)
        +void start(curl_socket_t fd, function~void()~ fn)
        +CURLcode send_recv()
        +CURLcode emit(string data, unsigned int opcode)
        +string unframe()
        +void cleanup()
    }

    class FixSocket {
        +FixSocket(string target, string sender)
        +bool connected() const
        +CURLcode connect(string url, string logon)
        +void start(curl_socket_t fd, function~void()~ fn)
        +CURLcode send_recv()
        +CURLcode emit(string data, string type)
        +string unframe()
        +void cleanup()
    }

    class Web {
        +static json xfer(string url, string post, Map headers, bool debug)
        +static string document(string path)
        +static string next(string path)
    }

    Curl *-- Easy
    Curl *-- WebSocket
    Curl *-- WebSocketTwin
    Curl *-- FixSocket
    Curl *-- Web
    Easy <|-- WebSocket
    WebSocket <|-- WebSocketTwin
    WebSocket <|-- FixSocket
```

The `Curl` namespace provides several classes for HTTP and WebSocket communications:

1. `Curl::Easy`: Base class for HTTP communication
   - Manages curl handles and connection state
   - Handles data sending and receiving

2. `Curl::WebSocket`: WebSocket client implementation
   - Extends `Easy` with WebSocket protocol handling
   - Manages frame encoding and decoding

3. `Curl::WebSocketTwin`: Dual WebSocket connection manager
   - Used for exchanges requiring multiple WebSocket connections

4. `Curl::FixSocket`: FIX protocol over socket implementation
   - Handles FIX protocol message formatting and parsing

5. `Curl::Web`: Static methods for HTTP operations
   - Provides synchronous HTTP requests
   - Handles document loading

Sources: [src/lib/Krypto.ninja-data.h:458-1035]()

## Bot Framework Components

The framework provides several core components for bot operation:

```mermaid
classDiagram
    class Rollout {
        +Rollout()
        #static string changelog()
        -static void version()
    }

    class Ending {
        +using QuitEvent
        +Ending()
        +void ending(QuitEvent fn)
        -static void meh(int sig)
        -static void halt(int code)
        -static void die(int)
        -static void err(int)
        -static void wtf(int sig)
    }

    class Terminal {
        +struct display
        #bool gobeep
        -Clock warned
        -vector~string~ clogs
        -unsigned int frame
        -vector~string~ spinner
        +void resize() const
        +void repaint(bool spin) const
        +void log(string prefix, string reason, string highlight) const
        +void warn(string prefix, string reason, Clock ratelimit) const
        +void beep() const
        +string spin()
        +string logs(unsigned int rows, string prefix)
        #bool windowed()
        #void with_goodbye()
        -string lines(string reason) const
        -void puke_rainbow(string rain) const
        -string stamp() const
    }

    class Option {
        #using MutableUserArguments
        #struct arguments
        -MutableUserArguments args
        +template<typename T> T arg(string name) const
        #void optional_setup(int argc, char** argv, bool proactive, bool blackhole, bool unmounted)
        -void tidy()
        -void help(vector~Argument~ options, bool proactive, bool unmounted)
    }

    Rollout <|-- Ending
    Terminal <|-- Option
```

These components provide:

1. `Rollout`: Handles version information and changelog
   - Displays version information at startup
   - Retrieves and formats changelog information

2. `Ending`: Manages graceful shutdown and signal handling
   - Registers signal handlers for clean termination
   - Provides error reporting and debugging information

3. `Terminal`: Handles terminal output and formatting
   - Manages screen layout and updates
   - Provides logging and warning functions
   - Handles terminal colors and formatting

4. `Option`: Processes command-line options
   - Parses and validates command-line arguments
   - Provides access to configuration settings

Sources: [src/lib/Krypto.ninja-bots.h:21-530]()

## Data Flow Integration

The following diagram illustrates how the core data structures interact within the system:

```mermaid
flowchart TD
    subgraph "Exchange API"
        ExchangeAPI["Exchange API Endpoints"]
    end

    subgraph "Gateway Layer"
        GwImpl["Exchange Gateway\n(GwBinance, etc.)"]
        WsFrames["WebSocketFrames"]
        FixFrames["FixFrames"]
    end

    subgraph "Core Data Structures"
        MarketData["Market Data\n(Levels, Ticker)"]
        OrderData["Order Management\n(Order, Trade)"]
        AccountData["Account Management\n(Wallet)"]
    end

    subgraph "Event System"
        EventLoop["Event Loop\n(Loop, Events)"]
        AsyncEvents["Async Events\n(Timer, Async, Poll)"]
    end

    subgraph "Trading Bot"
        BotFramework["Bot Framework\n(Terminal, Option)"]
        TradingLogic["Trading Logic"]
    end

    ExchangeAPI <--> |"HTTP/WebSocket/FIX"| GwImpl
    GwImpl --> |"frame/unframe"| WsFrames
    GwImpl --> |"frame/unframe"| FixFrames
    GwImpl --> |"update"| MarketData
    GwImpl --> |"update"| OrderData
    GwImpl --> |"update"| AccountData
    GwImpl <--> |"socket events"| EventLoop
    EventLoop <--> AsyncEvents
    MarketData --> TradingLogic
    OrderData <--> TradingLogic
    AccountData --> TradingLogic
    TradingLogic --> |"place/cancel orders"| GwImpl
    BotFramework --> |"configure"| TradingLogic
    EventLoop --> |"timer events"| TradingLogic
```

This diagram shows:
1. How market data flows from exchange APIs through the gateway layer to the core data structures
2. How the event system orchestrates asynchronous operations
3. How trading logic interacts with market data and order management
4. How the bot framework configures and monitors the trading logic

Sources: [src/lib/Krypto.ninja-apis.h](), [src/lib/Krypto.ninja-data.h](), [src/lib/Krypto.ninja-bots.h]()

## Database Integration

The system uses SQLite for persistent storage of trading data and configuration:

```mermaid
classDiagram
    class Sqlite {
        -sqlite3* db
        -string dbPath
        -bool inmemory
        -unsigned long long dbSize
        +Sqlite(string path, string mode)
        +~Sqlite()
        +void backup()
        +void tables(string q)
        +void backup(string filename)
        +unsigned long long size()
        +vector~string~ select(string q, string column)
        +json select(string q)
        +void insert(string table, json row, bool rm, function fn, string only)
        +void insert(string table, json row, bool rm, function fn)
        +void insert(string table, json row, bool rm)
        +void insert(string table, json row)
        +void insert(string table, json row, bool rm, string only)
        +unsigned int autoincrement(string table)
    }
```

The `Sqlite` class provides:
- Database connection management
- Query execution for select and insert operations
- Database backup and maintenance functions
- JSON integration for data storage and retrieval

Database files are stored at `/var/lib/K/db/K-*.db*` to ensure they survive reinstallations or code updates.

Sources: [src/lib/Krypto.ninja-data.h:1037-1105](), [README.md:233-246]()

## Memory Management and Performance Considerations

The core data structures are designed with performance in mind:

1. **Minimal allocations**: Structures like `Level`, `Trade`, and `Order` use fixed-size memory layouts to minimize heap allocations during high-frequency operations.

2. **Immutable patterns**: Many operations return new copies of data structures rather than modifying them in place to avoid race conditions in multithreaded contexts.

3. **Static utility methods**: Classes like `Levels` and `Order` provide static utility methods to operate on instances, allowing functional-style programming patterns.

4. **Efficient container usage**: The system uses appropriate STL containers based on access patterns - vectors for ordered data (like price levels), unordered_maps for key-lookup data.

5. **Careful string handling**: String operations are minimized in the hot path, with most string formatting deferred to I/O boundaries.

These design choices ensure the system can handle high-frequency trading operations with minimal latency overhead.

Sources: [src/lib/Krypto.ninja-apis.h](), [src/lib/Krypto.ninja-data.h](), [README.md:11]()

---

# Page: Market and Order Data

# Market and Order Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [src/bin/+portfolios/+portfolios.main.h](src/bin/+portfolios/+portfolios.main.h)
- [src/bin/scaling-bot/scaling-bot.data.h](src/bin/scaling-bot/scaling-bot.data.h)
- [src/bin/scaling-bot/scaling-bot.main.h](src/bin/scaling-bot/scaling-bot.main.h)
- [src/bin/stable--bot/stable--bot.data.h](src/bin/stable--bot/stable--bot.data.h)
- [src/bin/stable--bot/stable--bot.main.h](src/bin/stable--bot/stable--bot.main.h)
- [src/bin/trading-bot/trading-bot.data.h](src/bin/trading-bot/trading-bot.data.h)
- [src/bin/trading-bot/trading-bot.main.h](src/bin/trading-bot/trading-bot.main.h)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-client/www/js/Models.ts](src/lib/Krypto.ninja-client/www/js/Models.ts)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Krypto.ninja-test.h](src/lib/Krypto.ninja-test.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



This page documents the core data structures, representation, and lifecycle for market data and orders in the Krypto-trading-bot system. It explains how market data is received from exchanges, transformed into internal representations, and how orders are created, managed, and tracked.

For wallet and position management information, see [Wallet and Position Management](#6.2).

## Core Data Structures

The system defines several fundamental data structures to represent market and order information:

### Level and Levels

The foundation of market data is based on the `Level` and `Levels` structures, which represent the orderbook:

```mermaid
classDiagram
    class Level {
        +Price price
        +Amount size
    }
    
    class Levels {
        +vector<Level> bids
        +vector<Level> asks
        +static update(Side, Price, Amount, Levels*)
        +static reduce(size_t, Levels)
    }
    
    Levels "1" o-- "many" Level: contains
```

The `Level` struct represents an individual price level in the orderbook with a price and size. The `Levels` struct contains vectors of bids and asks, along with static methods for updating and reducing the data.

Sources: [src/lib/Krypto.ninja-apis.h:11-65]()

### Orders

Orders are represented by the `Order` struct, which contains comprehensive information about a trade order:

```mermaid
classDiagram
    class Order {
        +string symbol
        +Side side
        +Price price
        +Amount quantity
        +Clock time
        +bool isPong
        +string orderId
        +string exchangeId
        +Status status
        +Amount qtyFilled
        +OrderType type
        +TimeInForce timeInForce
        +bool manual
        +Clock latency
        +Price pricePrecision
        +Amount quantityPrecision
        +static update(Order, Order*)
        +static replace(Price, bool, Order*)
        +static cancel(Order*)
    }
    
    class Status {
        <<enumeration>>
        Waiting
        Working
        Terminated
    }
    
    class Side {
        <<enumeration>>
        Bid
        Ask
    }
    
    class OrderType {
        <<enumeration>>
        Limit
        Market
    }
    
    class TimeInForce {
        <<enumeration>>
        GTC
        IOC
        FOK
    }
    
    Order --> Status: has
    Order --> Side: has
    Order --> OrderType: has 
    Order --> TimeInForce: has
```

The `Order` struct contains fields for order identification (`orderId`, `exchangeId`), order parameters (`price`, `quantity`, `side`), order state (`status`, `qtyFilled`), and execution details (`type`, `timeInForce`). It also provides static methods to update, replace, or cancel orders.

Sources: [src/lib/Krypto.ninja-apis.h:131-178](), [src/lib/Krypto.ninja-apis.h:5-9]()

### Trades

Trade executions are represented by the `Trade` struct:

```mermaid
classDiagram
    class Trade {
        +Side side
        +Price price
        +Amount quantity
        +Clock time
    }
```

This structure captures the essential information about an executed trade, including the side (buy/sell), price, quantity, and timestamp.

Sources: [src/lib/Krypto.ninja-apis.h:116-129]()

### Wallet

The `Wallet` struct tracks balances for a specific currency:

```mermaid
classDiagram
    class Wallet {
        +Amount amount
        +Amount held
        +string currency
        +Amount total
        +Amount value
        +double profit
        +operator=(Wallet)
    }
```

It includes fields for available amount, amount held in orders, currency code, total balance (amount + held), value in terms of another currency, and profit calculation.

Sources: [src/lib/Krypto.ninja-apis.h:92-114]()

## Data Flow Architecture

The system follows a well-defined flow for handling market and order data:

```mermaid
flowchart TD
    subgraph "Exchange"
        ExchangeAPI["Exchange API"]
    end
    
    subgraph "Gateway Layer"
        GwExchangeData["GwExchangeData"]
        GwExchange["GwExchange"]
        GwApiWs["GwApiWs"]
        GwImplementation["Exchange Implementation\n(GwBinance, GwCoinbase, etc.)"]
        
        GwExchangeData <-- "inherits" --> GwExchange
        GwExchange <-- "inherits" --> GwApiWs
        GwApiWs <-- "inherits" --> GwImplementation
    end
    
    subgraph "Engine Layer"
        MarketLevels["MarketLevels"]
        Orders["Orders"]
        Wallets["Wallets"]
        Broker["Broker/Engine"]
    end
    
    subgraph "UI Layer"
        WebClient["Web Client"]
    end
    
    ExchangeAPI -- "Market Data" --> GwImplementation
    ExchangeAPI -- "Order Updates" --> GwImplementation
    ExchangeAPI -- "Wallet Updates" --> GwImplementation
    
    GwImplementation -- "Levels" --> MarketLevels
    GwImplementation -- "Order" --> Orders
    GwImplementation -- "Wallet" --> Wallets
    
    MarketLevels -- "Fair Value" --> Broker
    Orders -- "Order Status" --> Broker
    Wallets -- "Balance" --> Broker
    
    Broker -- "Create/Cancel Orders" --> GwImplementation
    Broker -- "UI Updates" --> WebClient
    WebClient -- "User Commands" --> Broker
```

Sources: [src/lib/Krypto.ninja-apis.h:209-576]()

## Exchange Data Gateway

The system uses a layered approach to interact with exchanges:

### GwExchangeData

`GwExchangeData` is the foundation class that provides the core functionality for exchange data handling. It defines the `DataEvent` variant type that can hold callbacks for different types of data events (Connectivity, Ticker, Wallet, Levels, Order, Trade).

```cpp
using DataEvent = variant<
  function<void(const Connectivity&)>,
  function<void(const Ticker&)>,
  function<void(const Wallet&)>,
  function<void(const Levels&)>,
  function<void(const Order&)>,
  function<void(const Trade&)>
>;
```

The class includes methods to register callbacks for these events and methods to place, replace, and cancel orders.

Sources: [src/lib/Krypto.ninja-apis.h:209-310]()

### GwExchange

`GwExchange` extends `GwExchangeData` to provide exchange-specific functionality. It adds properties for exchange details (exchange name, currency pair, API credentials) and methods for exchange operations (handshaking, reporting, latency testing).

Sources: [src/lib/Krypto.ninja-apis.h:312-496]()

### GwApiWs

`GwApiWs` extends `GwExchange` to add WebSocket functionality. It provides methods to connect to WebSocket APIs, subscribe to data feeds, and process incoming messages.

Sources: [src/lib/Krypto.ninja-apis.h:505-575]()

### Exchange Implementations

Concrete exchange implementations (like `GwBinance`, `GwCoinbase`) extend `GwApiWs` to provide exchange-specific functionality. They implement methods to handle exchange-specific formats and protocols.

Sources: [src/lib/Krypto.ninja-apis.h:664-673]()

## Market Data Processing

### Reception and Parsing

Market data begins its journey when received from an exchange through one of these pathways:

1. **WebSocket API**: Real-time updates received through WebSocket connections
2. **REST API**: Initial data loading and periodic updates via HTTP requests

The exchange gateway implementation (`GwBinance`, `GwCoinbase`, etc.) receives the raw data and transforms it into standardized internal structures.

### Orderbook Management

The system maintains an orderbook using the `Levels` structure. Market updates are applied to this structure using the static `update` method:

```cpp
static void update(const Side &side, const Price &price, const Amount &size, Levels *const levels) {
  vector<Level> *const level = side == Side::Bid
                             ? &levels->bids
                             : &levels->asks;
  auto it = find_if(
    level->begin(), level->end(),
    [&](const Level &it) { return price == it.price; }
  );
  if (it == level->end()) {
    if (size)
      level->insert(
        side == Side::Bid
          ? find_if(
              level->begin(), level->end(),
              [&](const Level &it) { return price > it.price; }
            )
          : find_if(
              level->begin(), level->end(),
              [&](const Level &it) { return price < it.price; }
            ),
        {price, size}
      );
  } else if (size)
    it->size = size;
  else level->erase(it);
}
```

This method:
1. Determines whether to update bids or asks based on the side
2. Searches for the price level in the appropriate vector
3. Inserts a new level if the price doesn't exist and size > 0
4. Updates the size if the price exists and size > 0
5. Removes the level if size = 0

Sources: [src/lib/Krypto.ninja-apis.h:33-58]()

### Fair Value Calculation

The `MarketLevels` classes in various bots calculate fair value from orderbook data. The simplest implementation calculates it as the midpoint between the best bid and best ask:

```cpp
fairValue = (bids.cbegin()->price + asks.cbegin()->price) / 2;
```

More sophisticated implementations may use weighted averages or other algorithms.

Sources: [src/bin/scaling-bot/scaling-bot.data.h:179-180](), [src/bin/stable--bot/stable--bot.data.h:81-82]()

## Order Lifecycle

Orders in the system follow a defined lifecycle, represented by the `Status` enum:

```mermaid
stateDiagram-v2
    [*] --> Waiting: Create Order
    Waiting --> Working: Exchange Confirmation
    Working --> Working: Update/Replace
    Working --> Terminated: Cancel
    Working --> Terminated: Fill
    Terminated --> [*]

    note right of Waiting: Order created but not yet confirmed
    note right of Working: Active order on the exchange
    note right of Terminated: Order filled or canceled
```

### Order Creation

Orders are created with a unique `orderId` and sent to the exchange. They start in the `Waiting` status until confirmed by the exchange.

### Order Confirmation

When an order is confirmed by the exchange, it receives an `exchangeId` and transitions to the `Working` status. The `latency` field is updated to track the time between order creation and confirmation.

### Order Updates

Working orders can be updated using the `replace` method, which modifies the price and/or isPong status:

```cpp
static bool replace(const Price &price, const bool &isPong, Order *const order) {
  if (!order
    or order->exchangeId.empty()
  ) return false;
  order->price  = price;
  order->isPong = isPong;
  order->time   = Tstamp;
  return true;
}
```

Sources: [src/lib/Krypto.ninja-apis.h:160-168]()

### Order Cancellation

Orders can be canceled using the `cancel` method, which sets the status to `Waiting` (to indicate waiting for cancellation confirmation):

```cpp
static bool cancel(Order *const order) {
  if (!order
    or order->exchangeId.empty()
    or order->status == Status::Waiting
  ) return false;
  order->status = Status::Waiting;
  order->time   = Tstamp;
  return true;
}
```

Sources: [src/lib/Krypto.ninja-apis.h:169-177]()

### Order Termination

When an order is filled or successfully canceled, its status is set to `Terminated`. For filled orders, the `qtyFilled` field is updated to reflect the filled quantity.

## Trading Bot Integration

The trading bots use market and order data to make trading decisions:

### TradingBot

The TradingBot (`trading-bot`) uses a more complex market-making approach with support for various quoting modes, safety features, and auto-position management.

Sources: [src/bin/trading-bot/trading-bot.data.h:4-44](), [src/bin/trading-bot/trading-bot.main.h:1-146]()

### ScalingBot

The ScalingBot (`scaling-bot`) implements a scaling strategy that places orders at increasing price increments to build or reduce a position.

Sources: [src/bin/scaling-bot/scaling-bot.data.h:5-346](), [src/bin/scaling-bot/scaling-bot.main.h:1-115]()

### StableBot

The StableBot (`stable--bot`) implements a simple strategy with fixed buy and sell prices.

Sources: [src/bin/stable--bot/stable--bot.data.h:4-223](), [src/bin/stable--bot/stable--bot.main.h:1-45]()

## Data Persistence

Market and order data is stored in SQLite databases for historical analysis and reporting:

```mermaid
flowchart LR
    Engine["Trading Engine"]
    DB[(SQLite Database)]
    
    Engine -->|"Write Market Data"| DB
    Engine -->|"Write Order History"| DB
    Engine -->|"Write Trade History"| DB
    Engine -->|"Read Configuration"| DB
    DB -->|"Read Historical Data"| Engine
```

Each currency pair on each exchange uses a separate database file located at `/var/lib/K/db/K-*.db*`.

Sources: [README.md:232-247]()

## Client-Side Representation

Market and order data is sent to the web client for visualization and user interaction:

```mermaid
classDiagram
    class MarketSide {
        +price: number
        +size: number
        +cssMod: number
    }
    
    class Market {
        +bids: MarketSide[]
        +asks: MarketSide[]
        +diff: boolean
    }
    
    class MarketStats {
        +fv: number
        +bid: number
        +ask: number
        +time: number
    }
    
    class Order {
        +symbol: string
        +orderId: string
        +exchangeId: string
        +side: Side
        +quantity: number
        +type: OrderType
        +isPong: boolean
        +price: number
        +timeInForce: TimeInForce
        +status: OrderStatus
        +time: number
        +latency: number
        +pricePrecision: number
        +quantityPrecision: number
    }
    
    Market "1" o-- "many" MarketSide: contains
```

The web client uses these models to display the orderbook, current orders, and trading statistics.

Sources: [src/lib/Krypto.ninja-client/www/js/Models.ts:30-195]()

## Summary

The Market and Order Data system forms the backbone of the Krypto-trading-bot platform. It provides robust structures for representing market data and orders, a flexible event-driven architecture for processing data, and powerful tools for order management. The system's layered approach to exchange integration allows for easy extension to new exchanges, while its data persistence capabilities enable historical analysis and reporting.

---

# Page: Wallet and Position Management

# Wallet and Position Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [src/bin/+portfolios/+portfolios.client/Client.ts](src/bin/+portfolios/+portfolios.client/Client.ts)
- [src/bin/+portfolios/+portfolios.client/Orders.ts](src/bin/+portfolios/+portfolios.client/Orders.ts)
- [src/bin/+portfolios/+portfolios.client/Settings.ts](src/bin/+portfolios/+portfolios.client/Settings.ts)
- [src/bin/+portfolios/+portfolios.data.h](src/bin/+portfolios/+portfolios.data.h)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss](src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss)
- [src/lib/Krypto.ninja-client/www/css/bootstrap.scss](src/lib/Krypto.ninja-client/www/css/bootstrap.scss)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



This page documents the wallet and position management system within the Krypto-trading-bot framework. It explains how the bot tracks currency balances, manages trading positions, and calculates portfolio values across different exchanges and currency pairs.

For information on market and order data structure, see [Market and Order Data](#6.1).

## 1. Core Wallet Structure

At the heart of the system is the `Wallet` structure, which provides a standardized representation of currency balances across all supported exchanges.

```mermaid
classDiagram
    class Wallet {
        +Amount amount
        +Amount held
        +string currency
        +Amount total
        +Amount value
        +double profit
        +operator=(const Wallet&)
    }
    
    note for Wallet "amount = available balance\nheld = locked in orders\ntotal = amount + held\nvalue = total in base currency"
```

The `Wallet` structure manages currency balances with these key properties:

- `amount`: Available balance that can be used for new orders
- `held`: Amount currently locked in open orders
- `currency`: The currency code (e.g., "BTC", "EUR")
- `total`: Sum of available and held amounts (`amount + held`)
- `value`: The total balance converted to the base currency (for portfolio calculations)
- `profit`: Calculated profit value

This structure provides a unified representation of balances across the system, regardless of the underlying exchange implementation.

Sources: [src/lib/Krypto.ninja-apis.h:92-114]()

## 2. Data Flow for Wallet Updates

Wallet information flows from exchanges through the gateway layer to the trading bot's engine, which uses this data to make trading decisions.

```mermaid
sequenceDiagram
    participant Exchange as "Exchange API"
    participant Gateway as "Exchange Gateway (GwExchange)"
    participant Bot as "Bot Engine"
    participant UI as "Web UI"
    
    Exchange->>Gateway: Raw balance data
    Gateway->>Gateway: async_wallet() or sync_wallet()
    Gateway->>Bot: read(Wallet) event
    Bot->>Bot: Update internal wallet state
    Bot->>Bot: Calculate position value
    Bot->>Bot: Update trading limits
    Bot->>UI: WebSocket updates
```

The data flow process includes:

1. Exchange gateways receive balance updates from exchange APIs
2. Gateways transform raw data into standard `Wallet` objects
3. The bot engine processes wallet updates to recalculate positions and risk parameters
4. Updated wallet information is broadcast to the UI via WebSockets

Sources: [src/lib/Krypto.ninja-apis.h:209-310](), [src/lib/Krypto.ninja-apis.h:293-295]()

## 3. Wallet Access Methods

The bot accesses wallet data through the gateway layer, which provides both synchronous and asynchronous methods:

```mermaid
classDiagram
    class GwExchangeData {
        +data(DataEvent)
        #async_wallet()
        #sync_wallet()
        +balance()
    }
    
    class GwExchange {
        +handshake()
        +end()
    }
    
    GwExchangeData <|-- GwExchange
    
    note for GwExchangeData "async_wallet(): Request wallet data asynchronously\nsync_wallet(): Get wallet data synchronously\nbalance(): Trigger wallet data update"
```

The gateway provides two key methods for accessing wallet data:

- `async_wallet()`: Asynchronously requests wallet data from the exchange
- `sync_wallet()`: Synchronously retrieves wallet data (typically used during initialization)
- `balance()`: High-level method that requests a wallet update

These methods abstract away the differences between exchange APIs and provide a unified interface for wallet data access.

Sources: [src/lib/Krypto.ninja-apis.h:283-309]()

## 4. Portfolio Management

The `+portfolios` bot extends the basic wallet functionality with comprehensive portfolio management:

```mermaid
classDiagram
    class Wallet {
        +Amount amount
        +Amount held
        +string currency
        +Amount total
        +Amount value
        +double profit
    }
    
    class Portfolio {
        +Wallet wallet
        +unordered_map~string, Price~ prices
        +unordered_map~string, pair~ precisions
        +Price price
        +pair~Price, Amount~ precision
    }
    
    class Portfolios {
        +Settings settings
        +unordered_map~string, Portfolio~ portfolio
        +Price calc(string)
        +void calc()
        +bool ready()
    }
    
    class Wallets {
        +read_from_gw(Wallet)
    }
    
    Portfolio *-- Wallet
    Portfolios *-- "many" Portfolio
    Wallets --> Portfolios
```

The portfolio management system consists of:

- `Portfolio`: Extends `Wallet` with price information and precision settings
- `Portfolios`: Manages a collection of portfolios for different currencies
- `Wallets`: Handles wallet updates from the gateway

Portfolio management enables tracking balances across multiple currencies, calculating their value in the user's preferred base currency, and providing a holistic view of the user's assets.

Sources: [src/bin/+portfolios/+portfolios.data.h:51-57](), [src/bin/+portfolios/+portfolios.data.h:67-126](), [src/bin/+portfolios/+portfolios.data.h:253-264]()

## 5. Portfolio Value Calculation

The portfolio value calculation converts all currencies to a common base currency:

```mermaid
flowchart TD
    A["Receive wallet update for currency X"] --> B["Update Portfolio[X].wallet"]
    B --> C["For each currency"]
    C --> D["Calculate exchange rate to base currency"]
    D --> E["Set Portfolio[X].price = exchange rate"]
    E --> F["Calculate Portfolio[X].wallet.value = total * price"]
    F --> G["Broadcast updated portfolio data"]
```

The calculation process:

1. When a wallet update is received, the corresponding portfolio is updated
2. For each currency, the exchange rate to the base currency is calculated
3. This may involve direct conversion or multi-hop conversion through intermediary currencies
4. The portfolio's value is calculated as the total balance multiplied by the exchange rate
5. Updated portfolio data is broadcast to the UI

The `calc()` method in the `Portfolios` class handles these calculations, supporting both direct conversions and multi-hop conversions when necessary.

Sources: [src/bin/+portfolios/+portfolios.data.h:78-105]()

## 6. Position Tracking with Held Amounts

The wallet system distinguishes between available funds and funds committed to open orders:

```mermaid
flowchart TD
    A["Total Balance"] --> B["Available (amount)"]
    A --> C["Held in Orders (held)"]
    
    B -->|"Place Order"| D["Decrease Available\nIncrease Held"]
    C -->|"Fill/Cancel Order"| E["Decrease Held\nIncrease Available (for cancel)\nor update total (for fill)"]
```

The position tracking system:

- When an order is placed, funds are moved from `amount` to `held`
- When an order is filled, `held` decreases and the total may change depending on the trade
- When an order is canceled, funds move from `held` back to `amount`
- This system ensures accurate tracking of funds and prevents over-trading

The distinction between available and held amounts is critical for proper risk management, especially in high-frequency trading scenarios.

Sources: [src/lib/Krypto.ninja-apis.h:92-114]()

## 7. Web UI for Wallet Management

The web interface provides comprehensive views of wallet information and portfolio status:

```mermaid
componentDiagram
    component WalletDisplay {
        component "Settings" as WS
        component "Portfolios Grid" as WP
    }
    
    component OrderManagement {
        component "Submit Order" as OS
        component "Orders Grid" as OG
    }
    
    component BackendData {
        component "Wallet Updates" as WU
        component "Market Data" as MD
    }
    
    WU --> WP : "Update balances"
    MD --> WP : "Update prices"
    WS --> WP : "Filter currency"
    WP --> OS : "Available balance"
    OS --> OG : "Placed orders"
```

The web UI components include:

- **Settings**: Controls display preferences (currency selection, zeroed balance visibility)
- **Portfolios Grid**: Displays wallet information for all currencies
- **Submit Order**: Interface for creating new orders with available balance validation
- **Orders Grid**: Displays active orders with their impact on held balances

These components provide a real-time view of the user's wallet status and position across multiple currencies, allowing for informed trading decisions.

Sources: [src/bin/+portfolios/+portfolios.client/Client.ts:1-70](), [src/bin/+portfolios/+portfolios.client/Settings.ts:1-47]()

## 8. Order Placement and Wallet Impact

When an order is placed, the system updates the wallet to reflect the committed funds:

```mermaid
sequenceDiagram
    participant UI as "Web UI"
    participant OS as "Order System"
    participant WM as "Wallet Manager"
    participant GW as "Gateway"
    participant EX as "Exchange"
    
    UI->>OS: Submit order
    OS->>WM: Check available balance
    WM-->>OS: Balance confirmation
    OS->>GW: place(Order)
    GW->>EX: Place order API call
    EX-->>GW: Order confirmation
    GW->>WM: Update wallet (move from amount to held)
    WM-->>UI: Update wallet display
```

The order placement process:

1. The UI submits an order request
2. The system checks if sufficient funds are available
3. The order is sent to the exchange via the gateway
4. When confirmed, funds are moved from `amount` to `held` in the wallet
5. The wallet display is updated to reflect the new balances

This ensures that the system always has an accurate view of available and committed funds, preventing over-trading and other risk management issues.

Sources: [src/lib/Krypto.ninja-apis.h:258-282](), [src/bin/+portfolios/+portfolios.client/Orders.ts:40-267]()

## 9. Portfolio Configuration

The `+portfolios` bot allows configuration of how wallet balances are displayed:

```mermaid
classDiagram
    class Settings {
        +string currency
        +bool zeroed
        +from_json(json)
        +click(json)
    }
    
    class SettingsComponent {
        +ProductAdvertisement product
        +PortfolioParameters params
        +submitSettings()
    }
    
    Settings <-- SettingsComponent : "UI representation"
```

Configuration options include:

- **Base Currency**: The currency used for value calculations (set via `currency` parameter)
- **Zeroed Balances**: Whether to display wallets with zero balance (controlled by `zeroed` parameter)

These settings allow users to customize their portfolio view to focus on the most relevant information for their trading strategy.

Sources: [src/bin/+portfolios/+portfolios.data.h:5-49](), [src/bin/+portfolios/+portfolios.client/Settings.ts:1-47]()

## 10. Integration with Exchange Gateways

The wallet system integrates with exchange gateways to retrieve and update balance information:

```mermaid
classDiagram
    class GwExchangeData {
        #async_wallet()
        #sync_wallet()
        +balance()
    }
    
    class GwExchange {
        +string exchange
        +string base
        +string quote
        +handshake()
    }
    
    class Gw {
        +static new_Gw(string)
    }
    
    class GwBinance {
        +GwBinance()
        #async_wallet()
        #sync_wallet()
    }
    
    class GwCoinbase {
        +GwCoinbase()
        #async_wallet()
        #sync_wallet()
    }
    
    GwExchangeData <|-- GwExchange
    GwExchange <|-- Gw
    Gw <|-- GwBinance
    Gw <|-- GwCoinbase
    
    note for GwExchangeData "Base class for all exchange gateways\nProvides wallet data access methods"
    note for GwExchange "Common exchange functionality\nHandles API credentials and symbols"
    note for Gw "Factory class for gateway instances"
    note for GwBinance "Binance-specific implementation"
    note for GwCoinbase "Coinbase-specific implementation"
```

Each exchange gateway implements the `async_wallet()` and `sync_wallet()` methods to provide wallet data from their respective APIs. The base `GwExchangeData` class provides a uniform interface for wallet data, regardless of the underlying exchange implementation.

This abstraction allows the bot to work with multiple exchanges while maintaining a consistent view of wallet data and trading positions.

Sources: [src/lib/Krypto.ninja-apis.h:209-310](), [src/lib/Krypto.ninja-apis.h:312-452](), [src/lib/Krypto.ninja-apis.h:498-503]()

## 11. Wallet Update Events

Wallet updates are propagated through the system using a reactive event system:

```mermaid
sequenceDiagram
    participant EX as "Exchange API"
    participant GW as "Gateway"
    participant AS as "Async Event System"
    participant CB as "Callback Handler"
    participant UI as "Web UI"
    
    EX->>GW: Balance update
    GW->>AS: async.wallet.try_write(wallet)
    AS->>CB: Call registered callback
    CB->>UI: Update UI with new wallet data
```

The event system includes:

1. Exchanges provide updates through their APIs
2. Gateways translate these updates into standard `Wallet` objects
3. Updates are written to the async event system
4. Registered callbacks are called with the updated wallet data
5. UI components update to display the new information

This reactive architecture ensures that wallet information is always up-to-date throughout the system, allowing for accurate trading decisions and real-time position management.

Sources: [src/lib/Krypto.ninja-apis.h:232-240](), [src/lib/Krypto.ninja-apis.h:245-257](), [src/lib/Krypto.ninja-data.h:125-232]()

## Conclusion

The wallet and position management system in Krypto-trading-bot provides a comprehensive solution for tracking balances, managing positions, and calculating portfolio values across multiple currencies and exchanges. 

The system distinguishes between available and held funds, provides real-time updates through a reactive event architecture, and offers a customizable web interface for monitoring and managing trading positions.

This infrastructure enables accurate risk management and informed trading decisions, which are essential for algorithmic trading systems.

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/hooks/.prepare-commit-msg](.github/hooks/.prepare-commit-msg)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Krypto.ninja-test.h](src/lib/Krypto.ninja-test.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



This page provides comprehensive guidance for developers contributing to the Krypto-trading-bot project. It covers development environment setup, build processes, testing frameworks, and continuous integration workflows. For information about the system architecture, see [Architecture](#2).

## Development Environment Setup

### Prerequisites

To develop Krypto-trading-bot, you need the following tools installed on your system:

- **g++** (version 12 or greater)
- **make**
- **git** (for version control)
- Additional dependencies that will be automatically managed by the build system

```mermaid
graph TD
    subgraph "Development Prerequisites"
        A["g++ v12+"] --> D[Development Environment]
        B["make"] --> D
        C["git"] --> D
        E["Required Libraries"] --> D
    end
    D --> F["Ready for Development"]
```

Sources: [Makefile:35-36]()

### Directory Structure

The project follows a well-defined directory structure that separates core libraries, bots, and test code:

```mermaid
graph TD
    Root["Repository Root"] --> SrcDir["src/"]
    Root --> Test["test/"]
    Root --> Doc["doc/"]
    Root --> Etc["etc/"]
    
    SrcDir --> LibDir["src/lib/"]
    SrcDir --> BinDir["src/bin/"]
    
    LibDir --> CoreLib["Krypto.ninja-*.h<br/>(Core Libraries)"]
    BinDir --> BotDir["*/"]
    
    BotDir --> TradingBot["trading-bot/"]
    BotDir --> ScalingBot["scaling-bot/"]
    BotDir --> StableBot["stable--bot/"]
    BotDir --> Portfolios["+portfolios/"]
    BotDir --> HelloWorld["hello-world/"]
```

Sources: [Makefile:17](), [README.md:11-62]()

## Build System

The project uses a sophisticated Makefile-based build system that handles dependencies, compilation, and cross-platform builds.

### Build Targets

| Target | Description |
|--------|-------------|
| `make` or `make K` | Compile all K sources |
| `make lib` | Compile K dependencies |
| `make packages` | Install system dependencies |
| `make install` | Install K application |
| `make docker` | Install K application in Docker |
| `make test` | Run tests |
| `make test-c` | Run static code analysis |

Sources: [Makefile:79-121]()

### Build Process Flow

```mermaid
flowchart TD
    Start["Developer Workstation"] --> Deps["Dependencies"]
    Deps -->|"make lib"| Zlib["zlib"]
    Deps -->|"make lib"| OpenSSL["OpenSSL"]
    Deps -->|"make lib"| Curl["curl"]
    Deps -->|"make lib"| SQLite["SQLite"]
    Deps -->|"make lib"| JSON["JSON Library"]
    Deps -->|"make lib"| Catch["Catch2 Test Framework"]
    Deps -->|"make lib"| UV["libuv (if needed)"]
    
    Start -->|"make K"| CompileK["Compile K Source"]
    CompileK --> KTypes["K Binary Types"]
    KTypes --> TradingBot["K-trading-bot"]
    KTypes --> ScalingBot["K-scaling-bot"]
    KTypes --> StableBot["K-stable--bot"]
    KTypes --> Portfolios["K-+portfolios"]
    KTypes --> HelloWorld["K-hello-world"]
    
    Zlib & OpenSSL & Curl & SQLite & JSON & Catch & UV --> CompileK
```

Sources: [Makefile:134-188](), [src/lib/Makefile:5-11]()

### Cross-Platform Compilation

The build system supports multiple target architectures:

```mermaid
graph LR
    A[Build System] --> B["x86_64-linux-gnu"]
    A --> C["arm-linux-gnueabihf"]
    A --> D["aarch64-linux-gnu"]
    A --> E["x86_64-apple-darwin"]
    A --> F["x86_64-w64-mingw32"]
```

Sources: [Makefile:18-22]()

## Testing Framework

The project employs multiple testing approaches to ensure code quality, including unit testing and static code analysis.

### Unit Testing with Catch2

The project uses the Catch2 framework for unit testing. Tests are defined in test header files and can be executed with the `make test` command.

```mermaid
graph TD
    TestRun["make test"] --> Catch2["Catch2 Framework"]
    Catch2 --> TestFiles["Test Files"]
    TestFiles --> KryptoTest["src/lib/Krypto.ninja-test.h"]
    TestFiles --> BotTest["src/bin/*/*.test.h"]
    KryptoTest --> TestScenarios["Test Scenarios"]
    TestScenarios --> ConnectivityTests["Connectivity Tests"]
    TestScenarios --> LevelTests["Level Tests"]
    TestScenarios --> LevelsTests["Levels Tests"]
```

Sources: [src/lib/Krypto.ninja-test.h:1-106](), [Makefile:123-124]()

### Static Code Analysis

Static code analysis is performed with PVS-Studio and clang-tidy:

```mermaid
flowchart TD
    StaticAnalysis["make test-c"] --> PVS["PVS-Studio Analyzer"]
    StaticAnalysis --> ClangTidy["clang-tidy"]
    
    PVS --> Warnings["Static Analysis Warnings"]
    ClangTidy --> Modernize["Modernize C++ Code"]
    
    Warnings --> Report["Analysis Report"]
    Modernize --> Report
```

Sources: [Makefile:283-294]()

## CI/CD Pipeline

The project utilizes GitHub Actions for continuous integration and testing. The workflow builds the project, runs tests, and reports code coverage.

```mermaid
flowchart TD
    Start["Code Push/PR"] --> GHActions["GitHub Actions Workflow"]
    GHActions --> Setup["Setup Environment"]
    Setup --> InstallDeps["Install Dependencies"]
    InstallDeps --> Build["Build with KUNITS=1"]
    Build --> RunTests["Run Tests"]
    RunTests --> TestC["make test-c<br/>(Static Analysis)"]
    RunTests --> TestUnit["make test<br/>(Unit Tests)"]
    TestC & TestUnit --> Coverage["Code Coverage Analysis"]
    Coverage --> CoverallsReport["Report to Coveralls"]
    Coverage --> CodacyReport["Report to Codacy"]
```

Sources: [.github/workflows/test.yml:1-59]()

## Writing Tests

When contributing to the project, it's important to write tests for new functionality. This section provides guidance on writing effective tests.

### Unit Test Structure

Unit tests should follow the Catch2 BDD-style format with `SCENARIO`, `GIVEN`, `WHEN`, and `THEN` sections:

```
SCENARIO("component name") {
  GIVEN("initial state") {
    // Setup code
    WHEN("action occurs") {
      // Action code
      THEN("expected outcome") {
        // Assertions
        REQUIRE(condition);
      }
    }
  }
}
```

Sources: [src/lib/Krypto.ninja-test.h:8-106]()

### Test Compilation

Tests are automatically compiled when building with `KUNITS=1`:

```
KUNITS=1 make K
```

This causes test units to be executed before the application exits.

Sources: [Makefile:274-278](), [README.md:274-278]()

## Development Workflow

### Code Contribution Process

1. Fork the repository
2. Make your changes in a feature branch
3. Ensure tests pass with `make test`
4. Run static analysis with `make test-c`
5. Submit a pull request

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Repo as Local Repository
    participant CI as CI/CD Pipeline
    participant GitHub as GitHub Repository
    
    Dev->>Repo: Fork repository
    Dev->>Repo: Create feature branch
    Dev->>Repo: Make code changes
    Dev->>Repo: Run tests locally
    Dev->>Repo: Run static analysis
    Dev->>GitHub: Push changes & create PR
    GitHub->>CI: Trigger CI workflow
    CI->>CI: Build project
    CI->>CI: Run tests
    CI->>CI: Run static analysis
    CI->>CI: Generate code coverage
    CI->>GitHub: Report results
    GitHub->>Dev: Provide feedback
```

Sources: [README.md:446-452](), [.github/hooks/.prepare-commit-msg:1-17]()

### Version Management

The project uses semantic versioning with the following components:

| Component | Purpose |
|-----------|---------|
| MAJOR | Major version for incompatible API changes |
| MINOR | Minor version for backwards-compatible functionality |
| PATCH | Patch version for backwards-compatible bug fixes |
| BUILD | Build number for incremental changes |

Sources: [Makefile:2-5](), [Makefile:302-322]()

## Debugging and Profiling

### Debug Build

To build a debug version of the application:

```
make KTEST="-DCATCH_CONFIG_FAST_COMPILE test/unit_testing_framework.cxx"
```

This builds the application with test units and debug symbols.

Sources: [Makefile:169-170]()

### Monitoring Performance

The application includes built-in latency checks that can be run with:

```
./K.sh --latency
```

This measures HTTP request/response time to evaluate network performance.

Sources: [Makefile:424-439]()

## Development Tools

### IDE Integration

The project can be integrated with various IDEs and code editors. Key files to configure for proper integration:

- `Makefile` - Main build configuration
- `.github/workflows/test.yml` - CI pipeline configuration
- `src/lib/Krypto.ninja-test.h` - Test framework

### Useful Make Commands for Development

| Command | Description |
|---------|-------------|
| `make help` | Show available make commands |
| `make diff` | Show commits and versions |
| `make changelog` | Show commits |
| `make upgrade` | Show commits and reinstall |

Sources: [Makefile:81-121]()

---

# Page: Unit Testing

# Unit Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/hooks/.prepare-commit-msg](.github/hooks/.prepare-commit-msg)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [src/lib/Krypto.ninja-test.h](src/lib/Krypto.ninja-test.h)

</details>



This page documents the unit testing framework and methodology used in the Krypto-trading-bot project. It covers how tests are structured, written, executed, and integrated with continuous integration. For information about the complete CI/CD pipeline, see [CI/CD Pipeline](#7.2).

## Testing Framework Overview

The Krypto-trading-bot uses the Catch2 testing framework, which provides a behavior-driven development (BDD) style syntax for writing expressive and readable tests. Unit tests are compiled conditionally when the `KUNITS=1` flag is specified, allowing for selective test compilation.

```mermaid
graph TD
    subgraph "Test Architecture"
        CatchHeader["catch.h\nTesting Framework"]
        TestFiles["Krypto.ninja-test.h\nTest Specifications"]
        MakeTests["Makefile\nTest Targets"]
        CIWorkflow["GitHub Actions\ntest.yml"]
    end
    
    subgraph "Test Process Flow"
        Compile["Compile with KUNITS=1"]
        RunTests["Run Tests\nmake test / make test-c"]
        Coverage["Generate Coverage\nlcov"]
        Report["Report Results\nCoveralls/Codacy"]
    end
    
    CatchHeader --> TestFiles
    TestFiles --> Compile
    MakeTests --> Compile
    Compile --> RunTests
    RunTests --> Coverage
    Coverage --> Report
    CIWorkflow --> Compile
```

Sources: [src/lib/Krypto.ninja-test.h](), [.github/workflows/test.yml]()

## BDD Test Structure

Tests in the Krypto-trading-bot follow Catch2's BDD-style structure, which organizes tests in a hierarchical manner that reflects how the system should behave.

```mermaid
graph TD
    SCENARIO["SCENARIO(description)"] --> GIVEN
    GIVEN["GIVEN(context)"] --> WHEN
    WHEN["WHEN(action)"] --> THEN
    THEN["THEN(outcome)"] --> Requirements
    
    subgraph "Requirements"
        REQUIRE["REQUIRE(condition)"]
        REQUIRE_NOTHROW["REQUIRE_NOTHROW(expression)"]
        REQUIRE_FALSE["REQUIRE_FALSE(condition)"]
    end
```

The test structure includes:
- `SCENARIO`: Describes the feature or component being tested
- `GIVEN`: Sets up the initial test context or state
- `WHEN`: Describes an action or event that occurs
- `THEN`: Specifies the expected outcomes
- Assertions like `REQUIRE`, `REQUIRE_NOTHROW`, and `REQUIRE_FALSE` verify expected behavior

Sources: [src/lib/Krypto.ninja-test.h:8-106]()

## Writing Unit Tests

### Example Test Case

Here's an example of a test for the `Level` component from the codebase:

```cpp
GIVEN("Level") {
  Level level;
  WHEN("assigned") {
    REQUIRE_NOTHROW(level = {
      1234.56,
      0.12345678
    });
    THEN("values") {
      REQUIRE(level.price == 1234.56);
      REQUIRE(level.size == 0.12345678);
    }
    THEN("not empty") {
      REQUIRE_FALSE((!level.size or !level.price));
    }
    THEN("to json") {
      REQUIRE(((json)level).dump() == "{"
        "\"price\":1234.56,"
        "\"size\":0.12345678"
      "}");
    }
  }
}
```

This test verifies:
1. A `Level` object can be created and assigned values without exceptions
2. The assigned values are correctly stored in the object's properties
3. The object is correctly identified as not empty after assignment
4. The JSON serialization works as expected

Sources: [src/lib/Krypto.ninja-test.h:25-64]()

### Core Component Tests

The project includes tests for fundamental data structures that form the foundation of the trading system:

| Component | Test Coverage |
|-----------|--------------|
| Connectivity | Tests connection state enumeration and boolean operations |
| Level | Tests price/size assignment, emptiness checks, and JSON serialization |
| Levels | Tests collections of market levels (bids and asks), manipulations, and JSON representation |

These tests ensure that the core data structures behave correctly and consistently throughout the application.

Sources: [src/lib/Krypto.ninja-test.h:8-106]()

## Running Tests

### Local Test Execution

To run tests locally, follow these steps:

1. Compile the code with unit tests enabled:
   ```bash
   KUNITS=1 make install lib K
   ```

2. Run all tests:
   ```bash
   make test
   ```

3. For C++-specific tests only:
   ```bash
   make test-c
   ```

Sources: [.github/workflows/test.yml:29-40]()

### CI/CD Test Integration

```mermaid
sequenceDiagram
    participant Developer as "Developer"
    participant GitHub as "GitHub"
    participant Actions as "GitHub Actions"
    participant Coverage as "Coverage Services"
    
    Developer->>GitHub: Push changes or create PR
    GitHub->>Actions: Trigger test workflow
    
    Actions->>Actions: Install g++-12 and dependencies
    Actions->>Actions: KUNITS=1 make install lib K
    Actions->>Actions: make check
    Actions->>Actions: make test & make test-c
    
    Actions->>Actions: Generate coverage with lcov
    Actions->>Coverage: Upload to Coveralls
    Actions->>Coverage: Upload to Codacy
    
    Actions->>GitHub: Report test results
    GitHub->>Developer: Notify test status
```

The project automatically runs tests on every push and pull request using GitHub Actions. The workflow:

1. Sets up the build environment with the required compiler (g++-12) and dependencies
2. Compiles the code with unit tests enabled
3. Runs code quality checks with `make check`
4. Executes the tests with `make test` and `make test-c`
5. Generates code coverage reports with lcov
6. Uploads coverage data to monitoring services (Coveralls and Codacy)

Sources: [.github/workflows/test.yml:5-58]()

## Code Coverage Analysis

Code coverage analysis helps identify untested parts of the codebase. The project uses lcov to generate coverage reports, which are then processed and uploaded to monitoring services.

```mermaid
graph TD
    TestExecution["Test Execution"] --> LCov["lcov Coverage Generation"]
    LCov --> FilterHeaders["Filter System Headers"]
    FilterHeaders --> GenerateReport["Generate Coverage Report"]
    GenerateReport --> CoverallsUpload["Upload to Coveralls"]
    GenerateReport --> CodacyUpload["Upload to Codacy"]
```

The coverage report generation process:
1. Collects coverage data with lcov using gcov
2. Filters out system headers and external code
3. Generates a readable report of coverage statistics
4. Uploads the data to external services for tracking

Sources: [.github/workflows/test.yml:42-58]()

## Test Integration with Trading System Components

The unit tests integrate with the trading system's components to verify behavior at various levels:

```mermaid
graph TD
    subgraph "Test Organization"
        direction LR
        CoreTests["Core Data Structure Tests"]
        GatewayTests["Gateway Interface Tests"]
        EngineTests["Trading Engine Tests"]
        UITests["Client Interface Tests"]
    end
    
    subgraph "System Components"
        direction LR
        CoreStructures["Core Structures\nConnectivity, Level, Levels"]
        GatewayClasses["Gateway Classes\nGwExchange, GwApiWs"]
        EngineClasses["Engine Classes\ntribeca::Engine, analpaper::Engine"]
        UIComponents["UI Components\nAngular Client"]
    end
    
    CoreTests -->|"Tests"| CoreStructures
    GatewayTests -->|"Tests"| GatewayClasses
    EngineTests -->|"Tests"| EngineClasses
    UITests -->|"Tests"| UIComponents
```

The testing strategy follows the system's architecture (as shown in [Architecture](#2)), with tests focused on:

1. Core data structures that represent market data, orders, and connectivity
2. Gateway interfaces for exchange communications
3. Trading engine components that implement trading algorithms
4. Client interface elements that present data to users

Sources: [src/lib/Krypto.ninja-test.h]()

## Best Practices for Writing Tests

When writing tests for the Krypto-trading-bot, follow these best practices:

| Practice | Description |
|----------|-------------|
| Isolation | Test each component independently, minimizing dependencies |
| Coverage | Test normal operation, edge cases, and error conditions |
| Specificity | Each test should verify a specific behavior or requirement |
| Descriptiveness | Use clear, descriptive BDD-style descriptions |
| Independence | Tests should not depend on the results of other tests |
| Simplicity | Keep tests simple and focused on a single aspect |

### Sample Test-Writing Process

1. Identify the component to test
2. Define the scenarios that should be tested
3. For each scenario, define the initial context (GIVEN)
4. Specify the action that triggers the behavior (WHEN)
5. Define the expected outcomes (THEN)
6. Implement assertions to verify outcomes (REQUIRE)
7. Run the tests to confirm they pass

Sources: [src/lib/Krypto.ninja-test.h:8-106]()

## Conclusion

The unit testing framework in Krypto-trading-bot provides a structured approach to verifying the behavior of system components. By using the Catch2 framework with BDD-style syntax, tests serve as both verification tools and documentation of expected system behavior. The integration with CI/CD ensures that tests are run consistently, maintaining code quality as the project evolves.

For more information on the continuous integration and deployment process, see [CI/CD Pipeline](#7.2).

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/hooks/.prepare-commit-msg](.github/hooks/.prepare-commit-msg)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline used in the Krypto-trading-bot project. The pipeline automates building, testing, and code quality analysis to ensure stability and reliability of the codebase. For information about unit testing specifics, see [Unit Testing](#7.1).

## Pipeline Overview

The Krypto-trading-bot uses GitHub Actions to implement its CI/CD pipeline. This automated workflow runs on every code push and pull request to validate changes before they are merged into the main codebase.

```mermaid
flowchart TD
    subgraph "GitHub Events"
        push["Code Push"]
        pr["Pull Request"]
    end
    
    subgraph "GitHub Actions"
        workflow["test.yml Workflow"]
        build["build Job"]
    end
    
    subgraph "Build Steps"
        setup["Environment Setup"]
        install["Installation (make install)"]
        check["Code Checks (make check)"]
        test["Testing (make test)"]
        coverage["Code Coverage Analysis"]
        report["External Reporting"]
    end
    
    push --> workflow
    pr --> workflow
    workflow --> build
    build --> setup
    setup --> install
    install --> check
    check --> test
    test --> coverage
    coverage --> report
```

Sources: [.github/workflows/test.yml:1-59]()

## Workflow Configuration

The CI/CD pipeline is configured in the `.github/workflows/test.yml` file, which defines the workflow triggers, environment, and execution steps.

### Trigger Events

The workflow is triggered automatically on:
- Any push to the repository
- Any pull request to the repository

This ensures all code changes are validated before being merged.

Sources: [.github/workflows/test.yml:3-3]()

### Execution Environment

The workflow runs on the latest Ubuntu environment with the following components:

- Node.js (for web client dependencies)
- G++ 12 compiler (for C++ components)
- Code coverage tools (gcov, lcov)
- Additional testing utilities

```mermaid
flowchart TD
    subgraph "ubuntu-latest Environment"
        node["actions/setup-node"]
        gpp["G++ 12 Compiler"]
        gcov["gcov Code Coverage"]
        tools["Testing Utilities"]
    end
    
    subgraph "Configuration Steps"
        cfg_gpp["configure-g++"]
        cfg_gcov["configure-gcov"]
        cfg_test["configure-test"]
    end
    
    ubuntu["GitHub Runner: ubuntu-latest"] --> checkout["actions/checkout@main"]
    checkout --> node
    checkout --> cfg_gpp
    cfg_gpp --> gpp
    checkout --> cfg_gcov
    cfg_gcov --> gcov
    checkout --> cfg_test
    cfg_test --> tools
```

Sources: [.github/workflows/test.yml:7-27]()

## Build and Installation Process

The build process installs dependencies and compiles the source code using the project's Makefile.

```mermaid
flowchart LR
    env["Environment Variable: KUNITS=1"] --> make["make install lib K"]
    make --> deps["Install Dependencies"]
    make --> lib["Compile Library"]
    make --> k["Build K Trading Bot"]
```

The `KUNITS=1` environment variable enables unit testing during the build process.

Sources: [.github/workflows/test.yml:29-30]()

## Testing Strategy

The testing phase consists of several steps that validate different aspects of the codebase:

| Command | Purpose | Description |
|---------|---------|-------------|
| `make check` | Code quality checks | Verifies code quality and formatting |
| `ncu` | Dependency audit | Checks for outdated Node.js dependencies |
| `make test-c` | C++ unit tests | Runs C++ specific unit tests |
| `make test` | Integration tests | Runs all tests and validates functionality |

```mermaid
flowchart TD
    subgraph "Test Commands"
        check["make check"]
        ncu["ncu (npm-check-updates)"]
        test_c["make test-c"]
        test["make test"]
    end
    
    check --> format["Code Quality Verification"]
    ncu --> deps["Dependency Version Check"]
    test_c --> cpp_tests["C++ Unit Tests"]
    test --> all_tests["Integration Tests"]
    
    format --> report["Test Reports"]
    deps --> report
    cpp_tests --> report
    all_tests --> report
```

Sources: [.github/workflows/test.yml:32-40]()

## Code Coverage Analysis

After the tests complete, code coverage analysis is performed to measure how much of the codebase is tested:

1. `lcov` generates coverage data from the executed tests
2. Coverage data is filtered to exclude system libraries and headers
3. Coverage information is displayed in the build log

```mermaid
flowchart LR
    tests["Test Execution"] --> lcov1["lcov -c -d . --gcov-tool /usr/bin/gcov"]
    lcov1 --> lcov2["lcov -r lcov.info '/usr/*' '*/include/*'"]
    lcov2 --> lcov3["lcov -l lcov.info"]
    lcov3 --> report["Coverage Report"]
```

Sources: [.github/workflows/test.yml:42-46]()

## External Reporting

The workflow integrates with external services to track code coverage and quality metrics:

| Service | Purpose | Integration Method |
|---------|---------|-------------------|
| Coveralls | Code coverage tracking | GitHub Action (coverallsapp/github-action) |
| Codacy | Code quality analysis | GitHub Action (codacy/codacy-coverage-reporter-action) |

These integrations provide visibility into code coverage trends and help identify areas for improvement.

```mermaid
flowchart TD
    lcov["lcov.info Coverage Data"] --> coveralls["coverallsapp/github-action"]
    lcov --> codacy["codacy/codacy-coverage-reporter-action"]
    
    coveralls --> coveralls_report["Coveralls Report"]
    codacy --> codacy_report["Codacy Quality Report"]
```

Sources: [.github/workflows/test.yml:48-58]()

## Repository Structure and CI/CD

The CI/CD pipeline interacts with the repository structure defined in `.gitignore`:

```mermaid
flowchart TD
    repo["Krypto-trading-bot Repository"] --> doc["doc/ (Documentation)"]
    repo --> etc["etc/ (Configuration)"]
    repo --> src["src/ (Source Code)"]
    repo --> test["test/ (Test Files)"]
    repo --> makefile["Makefile (Build System)"]
    
    subgraph "CI/CD Pipeline"
        workflow["GitHub Actions Workflow"]
        build["Build Process"]
        tests["Testing Process"]
        coverage["Coverage Analysis"]
    end
    
    workflow --> build
    build --> tests
    tests --> coverage
    
    src --> build
    test --> tests
    makefile --> build
    makefile --> tests
```

Sources: [.gitignore:1-10]()

## Commit Hooks and Quality Controls

In addition to the CI/CD pipeline, the repository includes pre-commit hooks that help maintain code quality standards:

```mermaid
flowchart LR
    commit["Developer Commit"] --> hook[".prepare-commit-msg Hook"]
    hook --> sob["Add Signed-off-by Line"]
    hook --> btc["Add Custom Message"]
    sob --> final["Final Commit Message"]
    btc --> final
```

The pre-commit hook ensures all commits include:
- A "Signed-off-by" line with the author's identity
- Information about creating GitHub issues for feature requests or bug reports

Sources: [.github/hooks/.prepare-commit-msg:1-17]()

## CI/CD Pipeline Benefits

The CI/CD pipeline provides several benefits for the Krypto-trading-bot project:

1. **Automated Validation**: All code changes are automatically built and tested
2. **Quality Assurance**: Code coverage and quality metrics are tracked over time
3. **Early Detection**: Issues are identified before they reach the main codebase
4. **Contributor Confidence**: Contributors can see if their changes pass all tests
5. **Project Stability**: Helps maintain a stable and reliable trading bot

By automating these processes, the pipeline ensures the Krypto-trading-bot remains robust and reliable for cryptocurrency trading operations.