<!-- source: DeepWiki mcp.deepwiki.com · repo ctubio/Krypto-trading-bot · page 1 Overview · fetched 2026-11-12 -->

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

