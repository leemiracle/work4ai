<!-- source: DeepWiki mcp.deepwiki.com · repo ctubio/Krypto-trading-bot · page 2 Architecture · fetched 2026-11-12 -->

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

