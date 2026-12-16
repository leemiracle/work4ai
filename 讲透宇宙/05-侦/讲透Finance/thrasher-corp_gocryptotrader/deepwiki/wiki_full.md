# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/exchange_wrapper_standards/exchange_wrapper_standards_test.go](cmd/exchange_wrapper_standards/exchange_wrapper_standards_test.go)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [config/config_types.go](config/config_types.go)
- [config_example.json](config_example.json)
- [engine/engine.go](engine/engine.go)
- [engine/engine_test.go](engine/engine_test.go)
- [engine/helpers.go](engine/helpers.go)
- [engine/helpers_test.go](engine/helpers_test.go)
- [engine/portfolio_manager.go](engine/portfolio_manager.go)
- [exchanges/exchange.go](exchanges/exchange.go)
- [exchanges/exchange_test.go](exchanges/exchange_test.go)
- [gctscript/modules/wrapper_types.go](gctscript/modules/wrapper_types.go)
- [gctscript/wrappers/gct/exchange/exchange.go](gctscript/wrappers/gct/exchange/exchange.go)
- [gctscript/wrappers/gct/exchange/exchange_test.go](gctscript/wrappers/gct/exchange/exchange_test.go)
- [gctscript/wrappers/validator/validator_test.go](gctscript/wrappers/validator/validator_test.go)
- [main.go](main.go)
- [testdata/configtest.json](testdata/configtest.json)

</details>



GoCryptoTrader is a cryptocurrency trading bot supporting multiple exchanges written in Golang. It provides a unified interface for interacting with various cryptocurrency exchanges, portfolio management, order management, and other trading-related functionalities. The system is designed with modularity in mind, allowing for flexible configuration and extension.

## System Architecture

The GoCryptoTrader system is built around a modular architecture with a central Engine that coordinates all subsystems.

```mermaid
graph TB
    subgraph "Core Engine"
        direction TB
        Engine["Engine (engine.go)"]
        Config["Config (config.go)"]
        ExchangeMgr["Exchange Manager"]
        OrderMgr["Order Manager"]
        PortfolioMgr["Portfolio Manager"]
        ComMgr["Communication Manager"]
    end
    
    subgraph "Exchange Implementations"
        ExBase["Exchange Base"]
        Binance["Binance"]
        Huobi["Huobi"]
        Kraken["Kraken"]
        OKX["OKX"]
        BTSE["BTSE"]
        BitFinex["BitFinex"]
        GateIO["GateIO"]
        Others["Other Exchanges..."]
    end
    
    subgraph "Data Transport Systems"
        SubMgr["Subscription Manager"]
        WebSocket["WebSocket Implementations"]
        RESTClients["REST API Clients"]
    end
    
    subgraph "User Interfaces"
        WebUI["Web UI (Angular/Electron)"]
        CLI["Command Line Interface"]
        RPC["gRPC Server"]
        RESTProxy["REST API Proxy"]
    end
    
    subgraph "Utility Systems"
        Common["Common Utilities"]
        Portfolio["Portfolio Tracking"]
        Currency["Currency Management"]
    end
    
    Engine --> Config
    Engine --> ExchangeMgr
    Engine --> OrderMgr
    Engine --> PortfolioMgr
    Engine --> ComMgr
    
    ExchangeMgr --> ExBase
    ExBase --> Binance
    ExBase --> Huobi
    ExBase --> Kraken
    ExBase --> OKX
    ExBase --> BTSE
    ExBase --> BitFinex
    ExBase --> GateIO
    ExBase --> Others
    
    Exchanges <--> DataSystems
    Exchanges --> SubMgr
    
    Engine <--> Interface
    Interface --> WebUI
    Interface --> CLI
    Interface --> RPC
    RPC --> RESTProxy
    
    Engine --> Utilities
    OrderMgr --> Utilities
    PortfolioMgr --> Utilities
```

Sources: [main.go:27-159](), [engine/engine.go:32-56](), [README.md:9-77]()

## Core Components

### Engine

The Engine is the central coordinator of the GoCryptoTrader system, responsible for initializing and managing all subsystems. It orchestrates the operation of all components and handles startup, shutdown, and inter-component communication.

```mermaid
graph TB
    Bot["Engine.Bot (Global Instance)"]
    
    subgraph "Core Engine Components"
        Config["Configuration"]
        ExchangeMgr["Exchange Manager"]
        OrderMgr["Order Manager"]
        PortfolioMgr["Portfolio Manager"]
        DatabaseMgr["Database Manager"]
        CommunicationsMgr["Communications Manager"]
        ConnectionMgr["Connection Manager"]
        SyncMgr["Currency Pair Syncer"]
        DataHistoryMgr["Data History Manager"]
        CurrencyStateMgr["Currency State Manager"]
        WebsocketMgr["Websocket Routine Manager"]
        WithdrawMgr["Withdraw Manager"]
        DepositAddrMgr["Deposit Address Manager"]
        gctScriptMgr["GCTScript Manager"]
    end
    
    Bot --> Config
    Bot --> ExchangeMgr
    Bot --> OrderMgr
    Bot --> PortfolioMgr
    Bot --> DatabaseMgr
    Bot --> CommunicationsMgr
    Bot --> ConnectionMgr
    Bot --> SyncMgr
    Bot --> DataHistoryMgr
    Bot --> CurrencyStateMgr
    Bot --> WebsocketMgr
    Bot --> WithdrawMgr
    Bot --> DepositAddrMgr
    Bot --> gctScriptMgr
```

Sources: [engine/engine.go:32-56](), [main.go:135-139]()

### Exchange Manager

The Exchange Manager loads and manages exchange implementations. It provides an interface for accessing and interacting with all configured exchanges. The manager supports enabling/disabling exchanges and maintains the lifecycle of exchange objects.

Sources: [engine/helpers.go:397-437]()

### Order Manager

The Order Manager handles the lifecycle of orders across all exchanges. It provides:
- Order submission to exchanges
- Order cancellation
- Order status tracking
- Order history

Sources: [engine/helpers.go:155-165]()

### Portfolio Manager

The Portfolio Manager keeps track of your cryptocurrency holdings across different exchanges and wallet addresses. It:
- Retrieves balances from exchanges
- Tracks portfolio value over time
- Updates holdings periodically
- Supports both exchange-held and personal wallet addresses

Sources: [engine/portfolio_manager.go:27-55]()

## Exchange Integration

GoCryptoTrader provides a standardized interface for exchange integration through the `IBotExchange` interface, which exchanges must implement to interact with the system.

```mermaid
graph TB
    subgraph "Exchange Integration Layer"
        ExchangeWrapper["Exchange Wrapper (e.g., binance_wrapper.go)"]
        ExchangeBase["Exchange Base Implementation"]
        RESTImplementation["REST API Implementation (e.g., binance.go)"]
        WebSocketImplementation["WebSocket Implementation (e.g., binance_websocket.go)"]
        TypeDefinitions["Type Definitions (e.g., binance_types.go)"]
        TypeConversion["Type Conversion (e.g., type_convert.go)"]
    end
    
    subgraph "Data Flow"
        MarketData["Market Data (Tickers, Orderbooks, Trades)"]
        OrderOperations["Order Operations (Submit, Cancel, Modify)"]
        AccountData["Account Data (Balances, Positions)"]
        OtherEndpoints["Other Endpoints (Funding, Withdrawal, etc.)"]
    end
    
    subgraph "Exchange Manager"
        SetupExchanges["Setup Exchanges"]
        LoadExchange["Load Exchange"]
        UnloadExchange["Unload Exchange"]
        GetExchangeByName["Get Exchange By Name"]
    end
    
    subgraph "Subscription"
        SubscriptionManager["Subscription Manager"]
        TemplateExpansion["Template Expansion"]
        SubscriptionList["Subscription List"]
    end
    
    ExchangeWrapper --> ExchangeBase
    ExchangeWrapper --> RESTImplementation
    ExchangeWrapper --> WebSocketImplementation
    ExchangeWrapper --> TypeDefinitions
    ExchangeWrapper --> TypeConversion
    
    RESTImplementation --> MarketData
    RESTImplementation --> OrderOperations
    RESTImplementation --> AccountData
    RESTImplementation --> OtherEndpoints
    
    WebSocketImplementation --> MarketData
    WebSocketImplementation --> AccountData
    
    ExchangeManager --> ExchangeWrapper
    
    WebSocketImplementation <--> Subscription
    SubscriptionManager --> TemplateExpansion
    SubscriptionManager --> SubscriptionList
```

Sources: [exchanges/exchange.go:67-386]()

GoCryptoTrader currently supports over 30 exchanges, including:

| Exchange | REST API | Streaming API | FIX API |
|----------|------|-----------|-----|
| Binance | Yes | Yes | NA |
| Bitfinex | Yes | Yes | NA |
| Bitstamp | Yes | Yes | No |
| Kraken | Yes | Yes | NA |
| Huobi.Pro | Yes | Yes | NA |
| Coinbase Pro | Yes | Yes | No |
| BTSE | Yes | Yes | NA |
| OKX | Yes | Yes | NA |
| and many more... | | | |

Sources: [README.md:19-48]()

## Data Flow and Order Management

```mermaid
graph LR
    subgraph "Client Applications"
        WebClient["Web UI"]
        CLIClient["CLI"]
        ProgrammaticClient["Programmatic API"]
    end
    
    subgraph "Interface Layer"
        GRPC["gRPC Server"]
        REST["REST API Proxy"]
    end
    
    subgraph "Core Engine"
        OrderManager["Order Manager"]
        PortfolioManager["Portfolio Manager"]
        ExchangeManager["Exchange Manager"]
        CommunicationManager["Communication Manager"]
    end
    
    subgraph "Exchange"
        ExchangeWrapper["Exchange Wrapper"]
        OrderSubmission["Order Submission"]
        OrderCancellation["Order Cancellation"]
        OrderTracking["Order Tracking"]
    end
    
    subgraph "Storage"
        OrderStore["Order Store"]
        PortfolioStore["Portfolio Store"]
        ExchangeData["Exchange Data Cache"]
    end
    
    Client --> InterfaceLayer
    InterfaceLayer --> Core
    
    OrderManager --> ExchangeManager
    OrderManager --> OrderStore
    OrderManager --> CommunicationManager
    
    ExchangeManager --> Exchange
    
    Exchange --> OrderSubmission
    Exchange --> OrderCancellation
    Exchange --> OrderTracking
    
    OrderSubmission --> OrderStore
    OrderCancellation --> OrderStore
    OrderTracking --> OrderStore
    
    PortfolioManager --> PortfolioStore
    PortfolioManager --> ExchangeManager
    
    ExchangeWrapper --> ExchangeData
```

Sources: [engine/engine.go:32-56](), [engine/order_manager.go](), [engine/portfolio_manager.go]()

## Configuration System

GoCryptoTrader uses a JSON-based configuration system that allows for extensive customization.

```mermaid
graph TD
    subgraph "Configuration Definition"
        ConfigTypes["Config Types (config_types.go)"]
        CoreConfig["Core Configuration"]
        ExchangeConfig["Exchange Configuration"]
        CommunicationsConfig["Communications Configuration"]
        DatabaseConfig["Database Configuration"]
        PortfolioConfig["Portfolio Configuration"]
        CurrencyConfig["Currency Configuration"]
    end
    
    subgraph "Configuration Loading"
        LoadConfig["Load Config from JSON"]
        CommandLineFlags["Command Line Flags"]
        EnvironmentVars["Environment Variables"]
        DefaultSettings["Default Settings"]
    end
    
    subgraph "Configuration Usage"
        EngineSetup["Engine Setup"]
        ExchangeSetup["Exchange Setup"]
        ManagerSetup["Manager Setup"]
        ConnectionSetup["Connection Setup"]
    end
    
    ConfigTypes --> CoreConfig
    ConfigTypes --> ExchangeConfig
    ConfigTypes --> CommunicationsConfig
    ConfigTypes --> DatabaseConfig
    ConfigTypes --> PortfolioConfig
    ConfigTypes --> CurrencyConfig
    
    LoadConfig --> ConfigTypes
    CommandLineFlags --> ConfigTypes
    EnvironmentVars --> ConfigTypes
    DefaultSettings --> ConfigTypes
    
    ConfigTypes --> EngineSetup
    ExchangeConfig --> ExchangeSetup
    CoreConfig --> ManagerSetup
    CoreConfig --> ConnectionSetup
```

Sources: [config/config.go:33-446](), [config/config_types.go:20-196](), [config_example.json:1-594]()

The configuration system supports:
- Loading from a JSON file
- Command line flag overrides (over 60 supported flags)
- Validation of exchange configurations
- Encrypted storage of sensitive information like API keys
- Default settings for each subsystem

## Getting Started

To run GoCryptoTrader:

```bash
# Linux/macOS
git clone https://github.com/thrasher-corp/gocryptotrader.git
cd gocryptotrader
go build
mkdir ~/.gocryptotrader
cp config_example.json ~/.gocryptotrader/config.json
# Edit config.json with your preferred settings
./gocryptotrader
```

```bash
# Windows
git clone https://github.com/thrasher-corp/gocryptotrader.git
cd gocryptotrader
go build
mkdir %AppData%\GoCryptoTrader
copy config_example.json %APPDATA%\GoCryptoTrader\config.json
# Edit config.json with your preferred settings
gocryptotrader.exe
```

Common command-line flags:
- `--config`: Specify a config file path
- `--datadir`: Set the data directory
- `--enableallexchanges`: Enable all exchanges
- `--enableallpairs`: Enable all pairs for enabled exchanges
- `--dryrun`: Run without saving config changes

Sources: [main.go:29-66](), [README.md:103-129]()

## Communication Systems

GoCryptoTrader provides multiple ways for external systems to interact with it:

1. **gRPC Server**: Primary API for programmatic interaction
2. **WebSocket RPC**: Real-time communication interface
3. **REST API Proxy**: HTTP-based API that proxies gRPC calls
4. **CLI**: Command-line interaction tools

It also supports notifications through:
- Slack
- Email (SMTP)
- Telegram
- SMS (via SMSGlobal)

Sources: [config_example.json:138-199](), [main.go:42-46]()

This overview provides a high-level understanding of GoCryptoTrader. For more detailed information about specific subsystems, please refer to the corresponding wiki pages.

Sources: [engine/engine.go:32-56](), [main.go:27-159](), [README.md:9-77](), [config/config.go:33-446]()

---

# Page: Architectural Overview

# Architectural Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/exchange_wrapper_standards/exchange_wrapper_standards_test.go](cmd/exchange_wrapper_standards/exchange_wrapper_standards_test.go)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [config/config_types.go](config/config_types.go)
- [config_example.json](config_example.json)
- [engine/engine.go](engine/engine.go)
- [engine/engine_test.go](engine/engine_test.go)
- [engine/helpers.go](engine/helpers.go)
- [engine/helpers_test.go](engine/helpers_test.go)
- [engine/portfolio_manager.go](engine/portfolio_manager.go)
- [exchanges/binance/binance.go](exchanges/binance/binance.go)
- [exchanges/binance/binance_cfutures.go](exchanges/binance/binance_cfutures.go)
- [exchanges/binance/binance_test.go](exchanges/binance/binance_test.go)
- [exchanges/binance/binance_types.go](exchanges/binance/binance_types.go)
- [exchanges/binance/binance_ufutures.go](exchanges/binance/binance_ufutures.go)
- [exchanges/binance/binance_websocket.go](exchanges/binance/binance_websocket.go)
- [exchanges/binance/binance_wrapper.go](exchanges/binance/binance_wrapper.go)
- [exchanges/binance/cfutures_types.go](exchanges/binance/cfutures_types.go)
- [exchanges/binance/ufutures_types.go](exchanges/binance/ufutures_types.go)
- [exchanges/bitfinex/bitfinex_wrapper.go](exchanges/bitfinex/bitfinex_wrapper.go)
- [exchanges/bithumb/bithumb_wrapper.go](exchanges/bithumb/bithumb_wrapper.go)
- [exchanges/bitmex/bitmex_wrapper.go](exchanges/bitmex/bitmex_wrapper.go)
- [exchanges/bitstamp/bitstamp_wrapper.go](exchanges/bitstamp/bitstamp_wrapper.go)
- [exchanges/btcmarkets/btcmarkets_wrapper.go](exchanges/btcmarkets/btcmarkets_wrapper.go)
- [exchanges/coinbasepro/coinbasepro_wrapper.go](exchanges/coinbasepro/coinbasepro_wrapper.go)
- [exchanges/coinut/coinut_wrapper.go](exchanges/coinut/coinut_wrapper.go)
- [exchanges/exchange.go](exchanges/exchange.go)
- [exchanges/exchange_test.go](exchanges/exchange_test.go)
- [exchanges/gemini/gemini_wrapper.go](exchanges/gemini/gemini_wrapper.go)
- [exchanges/hitbtc/hitbtc_wrapper.go](exchanges/hitbtc/hitbtc_wrapper.go)
- [exchanges/huobi/huobi_wrapper.go](exchanges/huobi/huobi_wrapper.go)
- [exchanges/kraken/kraken_wrapper.go](exchanges/kraken/kraken_wrapper.go)
- [exchanges/poloniex/poloniex_wrapper.go](exchanges/poloniex/poloniex_wrapper.go)
- [gctscript/modules/wrapper_types.go](gctscript/modules/wrapper_types.go)
- [gctscript/wrappers/gct/exchange/exchange.go](gctscript/wrappers/gct/exchange/exchange.go)
- [gctscript/wrappers/gct/exchange/exchange_test.go](gctscript/wrappers/gct/exchange/exchange_test.go)
- [gctscript/wrappers/validator/validator_test.go](gctscript/wrappers/validator/validator_test.go)
- [main.go](main.go)
- [testdata/configtest.json](testdata/configtest.json)

</details>



This document provides a high-level overview of the GoCryptoTrader architecture, explaining the fundamental components, their interactions, and the overall system design. It serves as a starting point for understanding the codebase structure and how different components work together to power the cryptocurrency trading bot.

For specific implementation details of individual components, refer to their respective wiki pages in the subsequent sections.

## System Purpose and Scope

GoCryptoTrader is a cryptocurrency trading bot supporting multiple exchanges written in Go. It provides a unified interface for interacting with various cryptocurrency exchanges, allowing users to:

- Monitor market data across exchanges
- Execute trades programmatically
- Track portfolio performance
- Receive alerts and notifications
- Analyze historical data
- Automate trading strategies

The system features a modular architecture that separates exchange-specific implementations from the core trading functionality, making it extensible and configurable.

## High-Level Architecture

GoCryptoTrader follows a component-based architecture with several key subsystems that work together to provide a comprehensive trading platform.

```mermaid
graph TB
    subgraph "Core Engine"
        direction TB
        Engine["Engine (engine.go)"]
        Config["Config Management"]
        ExchangeMgr["Exchange Manager"]
        OrderMgr["Order Manager"]
        PortfolioMgr["Portfolio Manager"]
        ComMgr["Communication Manager"]
        EventMgr["Event Manager"]
        WithdrawMgr["Withdraw Manager"]
        DatabaseMgr["Database Manager"]
        CurrencyStateMgr["Currency State Manager"]
        NTPMgr["NTP Manager"]
    end
    
    subgraph "Exchange Layer"
        ExBase["Exchange Base Interface"]
        ExImplementations["Exchange Implementations"]
        Binance["Binance"]
        Huobi["Huobi"]
        Bitfinex["Bitfinex"]
        Kraken["Kraken"]
        OtherEx["Other Exchanges..."]
    end
    
    subgraph "Data Transport"
        REST["REST API Clients"]
        WebSocket["WebSocket Implementations"]
        SubMgr["Subscription Manager"]
    end
    
    subgraph "User Interfaces"
        WebUI["Web UI (Angular/Electron)"]
        CLI["Command Line Interface"]
        GRPC["gRPC Server"]
        RESTProxy["REST API Proxy"]
        WebsocketRPC["WebSocket RPC"]
    end
    
    Engine --> Config
    Engine --> ExchangeMgr
    Engine --> OrderMgr
    Engine --> PortfolioMgr
    Engine --> ComMgr
    Engine --> EventMgr
    Engine --> WithdrawMgr
    Engine --> DatabaseMgr
    Engine --> CurrencyStateMgr
    Engine --> NTPMgr
    
    ExchangeMgr --> ExBase
    ExBase --> ExImplementations
    ExImplementations --> Binance
    ExImplementations --> Huobi
    ExImplementations --> Bitfinex
    ExImplementations --> Kraken
    ExImplementations --> OtherEx
    
    ExImplementations <--> REST
    ExImplementations <--> WebSocket
    WebSocket <--> SubMgr
    
    Engine <--> GRPC
    GRPC --> RESTProxy
    GRPC --> WebUI
    GRPC --> CLI
    GRPC --> WebsocketRPC
```

Sources: [main.go:27-165](), [engine/engine.go:32-56](), [exchanges/exchange.go:60-196](), [exchanges/binance/binance_wrapper.go:39-202]()

## Core Engine

The Core Engine is the central component of GoCryptoTrader, coordinating activities between various subsystems. It initializes and manages specialized managers, each responsible for a specific aspect of the system's functionality.

```mermaid
graph TD
    subgraph "Engine Component"
        Engine["Engine (engine.go)"]
        Init["Bot.Start()"]
        Shutdown["Bot.Stop()"]
    end
    
    subgraph "Primary Managers"
        ExchangeMgr["Exchange Manager<br>- Manages exchange instances<br>- Provides unified access"]
        OrderMgr["Order Manager<br>- Process orders<br>- Track order status"]
        PortfolioMgr["Portfolio Manager<br>- Track assets<br>- Calculate balance"]
        ComMgr["Communications Manager<br>- Send notifications<br>- Alert users"]
    end
    
    subgraph "Supporting Managers"
        CurrencyMgr["Currency State Manager<br>- Track currencies<br>- Monitor status"]
        WithdrawMgr["Withdraw Manager<br>- Handle withdrawals<br>- Verify addresses"]
        DatabaseMgr["Database Manager<br>- Persistent storage<br>- Historical data"]
        WebsocketMgr["Websocket Manager<br>- Manage connections<br>- Handle subscriptions"]
        SyncMgr["Sync Manager<br>- Currency pair syncing<br>- Exchange data sync"]
        EventMgr["Event Manager<br>- Process events<br>- Trigger actions"]
    end
    
    Engine --> Init
    Init --> ExchangeMgr
    Init --> OrderMgr
    Init --> PortfolioMgr
    Init --> ComMgr
    Init --> CurrencyMgr
    Init --> WithdrawMgr
    Init --> DatabaseMgr
    Init --> WebsocketMgr
    Init --> SyncMgr
    Init --> EventMgr
    
    Engine --> Shutdown
```

Sources: [engine/engine.go:32-56](), [engine/engine.go:237-293](), [main.go:136-158]()

The engine is created during application startup and initialized with settings from the configuration file and command-line parameters. The main engine functions include:

- Initializing and configuring all subsystems
- Setting up exchange connections
- Managing the lifecycle of exchanges and services
- Coordinating communication between different components
- Handling startup and shutdown procedures

## Exchange Integration Architecture

GoCryptoTrader uses a standardized approach to integrate with different cryptocurrency exchanges. This allows for consistent interaction with various exchanges while accommodating their unique features and APIs.

```mermaid
graph TB
    subgraph "Exchange Base Layer"
        Base["Base Exchange Interface"]
        Features["Features Support"]
        Config["Exchange Config"]
        PairManager["Currency Pair Manager"]
    end
    
    subgraph "Exchange-Specific Implementation"
        Wrapper["Exchange Wrapper<br>(e.g., binance_wrapper.go)"]
        REST["REST Implementation<br>(e.g., binance.go)"]
        WebSocket["WebSocket Implementation<br>(e.g., binance_websocket.go)"]
        Types["Type Definitions<br>(e.g., binance_types.go)"]
    end
    
    subgraph "Exchange Functionality"
        Setup["Setup & Configuration"]
        Ticker["Ticker Operations"]
        Orderbook["Orderbook Management"]
        Trades["Trade Operations"]
        Orders["Order Management"]
        Account["Account Operations"]
        Pairs["Currency Pair Management"]
    end
    
    Base --> Wrapper
    Features --> Wrapper
    Config --> Wrapper
    PairManager --> Wrapper
    
    Wrapper --> REST
    Wrapper --> WebSocket
    Wrapper --> Types
    
    REST --> Ticker
    REST --> Orderbook
    REST --> Trades
    REST --> Orders
    REST --> Account
    REST --> Pairs
    
    WebSocket --> Ticker
    WebSocket --> Orderbook
    WebSocket --> Trades
    WebSocket --> Account
    
    Setup --> Wrapper
```

Sources: [exchanges/exchange.go:60-196](), [exchanges/binance/binance_wrapper.go:39-202](), [exchanges/binance/binance.go:26-73](), [exchanges/binance/binance_websocket.go:30-72]()

Key aspects of the exchange integration:

1. **Base Exchange Interface**: All exchanges implement a common interface defined in the `exchange` package, which standardizes operations across exchanges.

2. **Exchange Wrapper**: Each exchange has a wrapper file (e.g., `binance_wrapper.go`) that implements the interface and coordinates between REST and WebSocket implementations.

3. **Feature Declaration**: Exchanges declare their supported features (REST, WebSocket capabilities, order types, etc.) allowing GoCryptoTrader to know what functionality is available.

4. **Currency Pair Management**: A sophisticated system for handling different exchange formatting for currency pairs (delimiters, case sensitivity, etc.).

5. **Type Conversion**: Each exchange implements conversion between exchange-specific data formats and GoCryptoTrader's standardized structures.

## Data Flow and Order Management

Understanding how data flows through the system is essential, particularly for order management, which is a core functionality of GoCryptoTrader.

```mermaid
graph LR
    subgraph "Client Applications"
        WebUI["Web UI"]
        CLI["Command Line Interface"]
        API["Programmatic API"]
    end
    
    subgraph "Interface Layer"
        GRPC["gRPC Server<br>(gctrpc)"]
        RESTProxy["REST API Proxy"]
    end
    
    subgraph "Core Engine"
        OrderMgr["Order Manager"]
        ExchangeMgr["Exchange Manager"]
        PortfolioMgr["Portfolio Manager"]
        EventMgr["Event Manager"]
    end
    
    subgraph "Exchange Layer"
        Exchanges["Exchange Implementations"]
        OrderSubmit["Order Submission"]
        OrderCancel["Order Cancellation"]
        OrderStatus["Order Status Tracking"]
    end
    
    subgraph "Storage"
        Database["Database"]
        OrderStore["Order Storage"]
        TradeStore["Trade Storage"]
    end
    
    WebUI --> GRPC
    CLI --> GRPC
    API --> GRPC
    GRPC --> RESTProxy
    
    GRPC --> OrderMgr
    
    OrderMgr --> ExchangeMgr
    OrderMgr --> EventMgr
    OrderMgr --> PortfolioMgr
    OrderMgr --> OrderStore
    
    ExchangeMgr --> Exchanges
    Exchanges --> OrderSubmit
    Exchanges --> OrderCancel
    Exchanges --> OrderStatus
    
    OrderSubmit --> OrderStore
    OrderCancel --> OrderStore
    OrderStatus --> OrderStore
    
    OrderStore --> Database
    TradeStore --> Database
```

Sources: [exchanges/order/order.go](), [engine/order_manager.go](), [exchanges/binance/binance_wrapper.go:1260-1500]()

The order flow process:

1. **Order Initiation**: Client applications send order requests through the gRPC interface.
2. **Order Validation**: The Order Manager validates the order parameters.
3. **Order Submission**: The Exchange Manager routes the order to the appropriate exchange.
4. **Order Tracking**: The system monitors the order status via REST or WebSocket.
5. **Order Updates**: Status changes trigger events that update the order store and notify relevant components.
6. **Portfolio Updates**: Completed orders update the portfolio balances.

## Configuration System

GoCryptoTrader uses a comprehensive configuration system allowing users to customize virtually every aspect of its operation. The configuration is primarily stored in a JSON file, with the ability to override settings via command-line flags.

```mermaid
graph TD
    subgraph "Configuration Sources"
        ConfigFile["config.json"]
        CmdFlags["Command Line Flags"]
        EnvVars["Environment Variables"]
        Defaults["Default Settings"]
    end
    
    subgraph "Config Definition"
        CoreConfig["Core Configuration"]
        ExchangeConfig["Exchange Configuration"]
        CurrencyConfig["Currency Configuration"]
        CommunicationsConfig["Communications Config"]
        DatabaseConfig["Database Config"]
        PortfolioConfig["Portfolio Config"]
        RemoteControlConfig["Remote Control Config"]
    end
    
    subgraph "Config Usage"
        Engine["Engine Initialization"]
        ExchangeSetup["Exchange Setup"]
        ManagerSetup["Manager Setup"]
        APISetup["API Setup"]
    end
    
    ConfigFile --> CoreConfig
    CmdFlags --> CoreConfig
    EnvVars --> CoreConfig
    Defaults --> CoreConfig
    
    CoreConfig --> ExchangeConfig
    CoreConfig --> CurrencyConfig
    CoreConfig --> CommunicationsConfig
    CoreConfig --> DatabaseConfig
    CoreConfig --> PortfolioConfig
    CoreConfig --> RemoteControlConfig
    
    CoreConfig --> Engine
    ExchangeConfig --> ExchangeSetup
    CommunicationsConfig --> ManagerSetup
    RemoteControlConfig --> APISetup
    DatabaseConfig --> ManagerSetup
    PortfolioConfig --> ManagerSetup
    CurrencyConfig --> ManagerSetup
```

Sources: [config/config.go:34-200](), [config_example.json:1-100](), [main.go:28-113]()

The configuration system includes:

1. **Core Settings**: General settings like name, data directory, HTTP timeouts, etc.
2. **Exchange Settings**: Configuration for each supported exchange, including:
   - API credentials
   - Enabled/disabled status
   - Supported currency pairs
   - WebSocket settings
   - Feature toggles
3. **Currency Settings**: Configuration for currency pairs, forex providers, etc.
4. **Communications Settings**: Configuration for notification channels (Slack, Email, Telegram, etc.)
5. **Database Settings**: Configuration for database connections
6. **Portfolio Settings**: Settings for portfolio management
7. **Remote Control Settings**: Configuration for the gRPC server and other APIs

## Subscription System

The subscription system is a key component that manages data streams from exchanges, particularly for WebSocket connections. It provides a standardized way to subscribe to real-time market data across different exchanges.

```mermaid
graph TB
    subgraph "Subscription Management"
        SubMgr["Subscription Manager"]
        Templates["Subscription Templates"]
        Buffer["Subscription Buffer"]
    end
    
    subgraph "Exchange WebSockets"
        WSManager["WebSocket Manager"]
        WSConn["WebSocket Connections"]
        WSHandler["WebSocket Event Handlers"]
    end
    
    subgraph "Data Consumers"
        Ticker["Ticker Updates"]
        Orderbook["Orderbook Updates"]
        Trades["Trade Updates"]
        Kline["Candle/Kline Updates"]
    end
    
    SubMgr --> Templates
    SubMgr --> Buffer
    
    Templates --> WSManager
    WSManager --> WSConn
    WSConn --> WSHandler
    
    WSHandler --> Buffer
    Buffer --> Ticker
    Buffer --> Orderbook
    Buffer --> Trades
    Buffer --> Kline
```

Sources: [exchanges/subscription/subscription.go](), [exchanges/websocket/websocket.go](), [exchanges/binance/binance_websocket.go:30-72]()

Key aspects of the subscription system:

1. **Subscription Templates**: Define the format for subscribing to different types of data on each exchange.
2. **WebSocket Manager**: Manages WebSocket connections to exchanges and handles reconnection logic.
3. **Event Buffering**: Buffers incoming events to prevent data loss during processing.
4. **Data Mapping**: Maps exchange-specific data formats to standardized internal formats.
5. **Consumer Routing**: Routes data to appropriate consumers (orderbook manager, ticker manager, etc.).

## Remote Control Interfaces

GoCryptoTrader provides several interfaces for remote control and monitoring, allowing users to interact with the system programmatically or via user interfaces.

```mermaid
graph TB
    subgraph "Remote Control Interfaces"
        GRPC["gRPC Server"]
        RESTProxy["REST API Proxy"]
        WebsocketRPC["WebSocket RPC"]
        DeprecatedRPC["Deprecated RPC"]
    end
    
    subgraph "Client Applications"
        WebUI["Web UI (Angular/Electron)"]
        CLI["Command Line Interface (gctcli)"]
        ThirdParty["Third-Party Applications"]
    end
    
    subgraph "Core Engine"
        Engine["Engine"]
        ExchangeMgr["Exchange Manager"]
        OrderMgr["Order Manager"]
        PortfolioMgr["Portfolio Manager"]
    end
    
    GRPC --> Engine
    GRPC --> ExchangeMgr
    GRPC --> OrderMgr
    GRPC --> PortfolioMgr
    
    RESTProxy --> GRPC
    WebsocketRPC --> GRPC
    DeprecatedRPC --> Engine
    
    WebUI --> GRPC
    CLI --> GRPC
    ThirdParty --> RESTProxy
    ThirdParty --> WebsocketRPC
    ThirdParty --> GRPC
```

Sources: [main.go:42-46](), [config_example.json:182-222]()

The primary interfaces include:

1. **gRPC Server**: The main programmatic interface, providing comprehensive access to all system functionality.
2. **REST API Proxy**: An HTTP proxy for the gRPC server, allowing RESTful access to system functionality.
3. **WebSocket RPC**: A WebSocket-based RPC interface for real-time communication.
4. **Command Line Interface**: A CLI tool (`gctcli`) for interacting with the gRPC server.
5. **Web UI**: An Angular/Electron-based web interface (now discontinued) for user-friendly interaction.

## Database and Persistence

GoCryptoTrader supports persistent storage of data through its database system. This allows for historical data analysis, order tracking, and portfolio management.

```mermaid
graph TB
    subgraph "Database Management"
        DBManager["Database Manager"]
        Drivers["Database Drivers"]
        SQLite["SQLite Driver"]
        Postgres["PostgreSQL Driver"]
    end
    
    subgraph "Data Stores"
        OrderStore["Order Store"]
        TradeStore["Trade Store"]
        CandleStore["Candle/OHLCV Store"]
        PortfolioStore["Portfolio Store"]
        ExchangeDataStore["Exchange Data Store"]
    end
    
    subgraph "Data Sources"
        OrderMgr["Order Manager"]
        TradeMgr["Trade Manager"]
        Exchanges["Exchange Implementations"]
        PortfolioMgr["Portfolio Manager"]
    end
    
    DBManager --> Drivers
    Drivers --> SQLite
    Drivers --> Postgres
    
    OrderMgr --> OrderStore
    TradeMgr --> TradeStore
    Exchanges --> CandleStore
    Exchanges --> ExchangeDataStore
    PortfolioMgr --> PortfolioStore
    
    OrderStore --> DBManager
    TradeStore --> DBManager
    CandleStore --> DBManager
    PortfolioStore --> DBManager
    ExchangeDataStore --> DBManager
```

Sources: [database/database.go](), [config_example.json:5-18]()

Key aspects of the database system:

1. **Multiple Driver Support**: Supports SQLite and PostgreSQL database backends.
2. **Structured Data Storage**: Stores data in structured tables for efficient querying.
3. **Historical Data**: Retains historical market data (candles, trades, etc.) for analysis.
4. **Order Tracking**: Maintains a record of all orders and their status changes.
5. **Portfolio History**: Tracks portfolio balances and changes over time.

## Conclusion

GoCryptoTrader employs a modular, component-based architecture that offers flexibility and extensibility. The core engine coordinates various specialized managers, each handling different aspects of cryptocurrency trading. The standardized exchange interface allows for consistent interaction with numerous exchanges, while the subscription system enables efficient real-time data processing.

The system is highly configurable through its comprehensive configuration system, and provides multiple interfaces for remote control and monitoring. The database system enables persistent storage of trading data for historical analysis and record-keeping.

This architectural design allows GoCryptoTrader to serve as a robust platform for cryptocurrency trading, suitable for both individual traders and automated trading systems.

Sources: [main.go](), [engine/engine.go](), [config/config.go](), [exchanges/exchange.go]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/gctcli/commands.go](cmd/gctcli/commands.go)
- [cmd/gctcli/main.go](cmd/gctcli/main.go)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [config_example.json](config_example.json)
- [engine/rpcserver.go](engine/rpcserver.go)
- [engine/rpcserver_test.go](engine/rpcserver_test.go)
- [exchanges/exchange.go](exchanges/exchange.go)
- [exchanges/exchange_test.go](exchanges/exchange_test.go)
- [gctrpc/rpc.pb.go](gctrpc/rpc.pb.go)
- [gctrpc/rpc.pb.gw.go](gctrpc/rpc.pb.gw.go)
- [gctrpc/rpc.proto](gctrpc/rpc.proto)
- [gctrpc/rpc.swagger.json](gctrpc/rpc.swagger.json)
- [gctrpc/rpc_grpc.pb.go](gctrpc/rpc_grpc.pb.go)
- [main.go](main.go)
- [testdata/configtest.json](testdata/configtest.json)
- [web/README.md](web/README.md)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/app/app-routing.module.ts](web/src/app/app-routing.module.ts)
- [web/src/app/app.component.html](web/src/app/app.component.html)
- [web/src/app/app.component.scss](web/src/app/app.component.scss)
- [web/src/app/app.module.ts](web/src/app/app.module.ts)
- [web/src/app/pages/dashboard/dashboard.component.html](web/src/app/pages/dashboard/dashboard.component.html)
- [web/src/app/pages/dashboard/dashboard.component.scss](web/src/app/pages/dashboard/dashboard.component.scss)
- [web/src/app/pages/home/home.component.html](web/src/app/pages/home/home.component.html)
- [web/src/app/pages/settings/settings.component.html](web/src/app/pages/settings/settings.component.html)
- [web/src/app/pages/settings/settings.component.scss](web/src/app/pages/settings/settings.component.scss)
- [web/src/app/pages/wallet/wallet.component.html](web/src/app/pages/wallet/wallet.component.html)
- [web/src/app/shared/navbar/navbar.component.html](web/src/app/shared/navbar/navbar.component.html)
- [web/src/styles.scss](web/src/styles.scss)

</details>



This guide provides step-by-step instructions for installing, configuring, and running GoCryptoTrader, a cryptocurrency trading bot supporting multiple exchanges written in Go. This document will help you get a working installation and understand the basic command-line parameters and configuration options.

For a high-level overview of the architecture, see [Architectural Overview](#1.1).

## Prerequisites

Before installing GoCryptoTrader, ensure you have the following:

1. **Go Programming Language**: Version 1.19 or later recommended
2. **Git**: For cloning the repository
3. **Internet Connection**: For downloading dependencies and communicating with exchanges

Sources: [README.md:105-106]()

## Installation

### Linux/macOS

```bash
git clone https://github.com/thrasher-corp/gocryptotrader.git
cd gocryptotrader
go build
mkdir ~/.gocryptotrader
cp config_example.json ~/.gocryptotrader/config.json
```

### Windows

```bash
git clone https://github.com/thrasher-corp/gocryptotrader.git
cd gocryptotrader
go build
mkdir %AppData%\GoCryptoTrader
copy config_example.json %APPDATA%\GoCryptoTrader\config.json
```

Sources: [README.md:108-125]()

### Optional: Building with Sonic JSON Support

GoCryptoTrader can optionally use the Sonic JSON library for improved performance:

```bash
go build -tags=sonic_on
```

Sources: [README.md:132-139]()

## Basic Configuration

After installation, you'll need to configure GoCryptoTrader by editing the `config.json` file. The configuration file is extensive, but here are the key sections to focus on initially:

### Minimal Configuration Diagram

```mermaid
flowchart TD
    A["config.json"] --> B["Basic Settings"]
    A --> C["Exchange Configuration"]
    A --> D["Currency Settings"]
    A --> E["Communication Settings"]
    
    B --> B1["Name"]
    B --> B2["Data Directory"]
    B --> B3["Log Settings"]
    
    C --> C1["API Credentials"]
    C --> C2["Enabled Exchanges"]
    C --> C3["Currency Pairs"]
    
    D --> D1["Default Fiat Currency"]
    D --> D2["Forex Provider"]
    
    E --> E1["gRPC Settings"]
    E --> E2["WebSocket Settings"]
```

Sources: [config_example.json:1-100](), [config.go:40-350]()

### Essential Configuration Steps

1. **Enable Exchanges**: Set `enabled: true` for the exchanges you want to use
2. **Add API Credentials**: For each exchange, configure the API credentials in the following section:
   ```json
   "api": {
     "authenticatedSupport": true,
     "credentials": {
       "key": "your-api-key",
       "secret": "your-api-secret"
     }
   }
   ```
3. **Configure Currency Pairs**: For each exchange, set the currency pairs you want to trade in the `currencyPairs` section
4. **Set Fiat Currency**: Set your preferred fiat currency in `currencyConfig.fiatDisplayCurrency`

Sources: [config_example.json:278-511](), [config/config.go:750-795]()

## Running GoCryptoTrader

### Basic Usage

After configuring, you can run GoCryptoTrader with:

```bash
./gocryptotrader
```

Sources: [main.go:27-165]()

### Command-Line Flags

GoCryptoTrader supports numerous command-line flags to customize its behavior:

| Flag | Description | Default |
|------|-------------|---------|
| `-config` | Path to config file | `~/.gocryptotrader/config.json` or `%APPDATA%\GoCryptoTrader\config.json` |
| `-datadir` | Data directory | OS-specific default |
| `-dryrun` | Run bot without saving config | `false` |
| `-enableallexchanges` | Enable all exchanges | `false` |
| `-enableallpairs` | Enable all pairs for enabled exchanges | `false` |
| `-grpc` | Enable gRPC server | `true` |
| `-grpcproxy` | Enable gRPC proxy server | `false` |
| `-websocketrpc` | Enable websocket RPC server | `true` |
| `-verbose` | Increases logging verbosity | `false` |

Example with flags:

```bash
./gocryptotrader -config=/path/to/config.json -verbose -enableallexchanges
```

Sources: [main.go:29-65]()

## Architecture Overview

Understanding the architecture will help you navigate the system better:

```mermaid
graph TD
    subgraph "User Interfaces"
        A1["CLI"] --> B1
        A2["Web UI"] --> B1
        A3["gRPC API Client"] --> B1
    end
    
    subgraph "Core System"
        B1["Engine"]
        B1 --> B2["Exchange Manager"]
        B1 --> B3["Order Manager"]
        B1 --> B4["Portfolio Manager"]
        B1 --> B5["Config Manager"]
        B1 --> B6["Communication Manager"]
    end
    
    subgraph "Exchanges"
        B2 --> C1["Exchange 1 (e.g. Binance)"]
        B2 --> C2["Exchange 2 (e.g. Kraken)"]
        B2 --> C3["Exchange N (...)"]
    end
    
    subgraph "Data Storage"
        B1 -.-> D1["Database"]
        B4 -.-> D1
    end
```

Sources: [engine/rpcserver.go:84-228](), [exchange/exchange.go:41-255](), [config/config.go:40-100]()

## Subsystems and Features

GoCryptoTrader consists of several subsystems that can be enabled or disabled via configuration or command-line flags:

1. **Exchange Support**: Connect to 40+ cryptocurrency exchanges
2. **Portfolio Management**: Track your balances across exchanges and wallets
3. **Order Management**: Place, track, and manage orders
4. **Data History Management**: Store and analyze historical data
5. **WebSocket Support**: Real-time data from exchanges
6. **REST API Support**: Request data from exchanges
7. **gRPC Service**: Programmatic control of GoCryptoTrader
8. **Web Interface**: User-friendly GUI for managing your trading

Sources: [README.md:52-80](), [main.go:35-63]()

## Using the Command-Line Interface

GoCryptoTrader includes a command-line interface (gctcli) for interacting with a running GoCryptoTrader instance:

### Install gctcli

```bash
cd cmd/gctcli
go install
```

### Basic gctcli Commands

| Command | Description |
|---------|-------------|
| `gctcli getinfo` | Get basic information about the running instance |
| `gctcli getsubsystems` | Get status of all subsystems |
| `gctcli getexchanges` | List all enabled exchanges |
| `gctcli getticker -e=binance -p=BTC/USDT` | Get current ticker for a pair |

Sources: [cmd/gctcli/main.go:1-20](), [cmd/gctcli/commands.go:25-55]()

## Using the Web Interface

GoCryptoTrader includes a web interface built with Angular:

```mermaid
graph TD
    A["Browser"] --> B["Web UI Server"]
    B --> C["gRPC API"]
    C --> D["GoCryptoTrader Engine"]
    
    subgraph "Web UI Components"
        B1["Dashboard"]
        B2["Wallet View"]
        B3["Trading View"]
        B4["Settings"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
```

### Accessing the Web Interface

By default, the web interface is available at:
- gRPC: https://localhost:9052
- gRPC Proxy: https://localhost:9053 (if enabled)
- Websocket RPC: https://localhost:9051

Sources: [web/README.md:1-17](), [web/src/app/app.component.html:1-45](), [web/src/app/app.module.ts:35-42](), [config_example.json:183-222]()

## Next Steps

Once you have GoCryptoTrader running, you might want to:

1. **Configure Additional Exchanges**: Add more exchanges in your config file
2. **Set Up Automated Trading**: Use the gRPC API to implement trading strategies
3. **Enable Data Syncing**: Configure the data history manager to store historical data
4. **Explore the Web UI**: Use the web interface to monitor and control your trading

For more detailed information about specific components, refer to the other sections of this wiki.

Sources: [README.md:52-80](), [engine/rpcserver.go:129-215]()

## Troubleshooting

### Common Issues

1. **Config File Not Found**: Ensure the config file exists at the default location or specify its path with `-config`
2. **API Authentication Failures**: Verify your exchange API keys and secrets
3. **Exchange Not Responding**: Check your internet connection and the exchange's status
4. **WebSocket Connection Issues**: Some exchanges may have websocket limitations or require authentication

### Logs

By default, logs are output to the console. You can increase verbosity with the `-verbose` flag.

To configure file-based logging, modify the logging section in your config file:

```json
"logging": {
  "enabled": true,
  "output": "file",
  "fileSettings": {
    "filename": "log.txt",
    "rotate": true,
    "maxsize": 250
  }
}
```

Sources: [config_example.json:18-39](), [main.go:48]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/exchange_wrapper_standards/exchange_wrapper_standards_test.go](cmd/exchange_wrapper_standards/exchange_wrapper_standards_test.go)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [config/config_types.go](config/config_types.go)
- [config_example.json](config_example.json)
- [engine/engine.go](engine/engine.go)
- [engine/engine_test.go](engine/engine_test.go)
- [engine/helpers.go](engine/helpers.go)
- [engine/helpers_test.go](engine/helpers_test.go)
- [engine/portfolio_manager.go](engine/portfolio_manager.go)
- [exchanges/exchange.go](exchanges/exchange.go)
- [exchanges/exchange_test.go](exchanges/exchange_test.go)
- [gctscript/modules/wrapper_types.go](gctscript/modules/wrapper_types.go)
- [gctscript/wrappers/gct/exchange/exchange.go](gctscript/wrappers/gct/exchange/exchange.go)
- [gctscript/wrappers/gct/exchange/exchange_test.go](gctscript/wrappers/gct/exchange/exchange_test.go)
- [gctscript/wrappers/validator/validator_test.go](gctscript/wrappers/validator/validator_test.go)
- [main.go](main.go)
- [testdata/configtest.json](testdata/configtest.json)

</details>



This document outlines the core components that power GoCryptoTrader, explaining their fundamental architecture, responsibilities, and interactions. It focuses on the central engine, managers, and subsystems that form the backbone of the trading bot framework.

For information on exchange-specific implementations, see [Exchange Integrations](#3). For user interfaces and API connectivity, see [RPC Server and API](#2.3).

## Engine Overview

The Engine is the central orchestrator that coordinates all GoCryptoTrader's subsystems. It initializes, starts, and manages the lifecycle of various components like the Exchange Manager, Order Manager, Portfolio Manager, etc.

```mermaid
graph TB
    subgraph "Bot Engine"
        Engine["Engine"]
        Config["Config"]

        subgraph "Core Managers"
            ExchangeManager["ExchangeManager"]
            OrderManager["OrderManager"]
            PortfolioManager["portfolioManager"]
            CommunicationManager["CommunicationsManager"]
            ConnectionManager["connectionManager"]
            NTPManager["ntpManager"]
            DatabaseManager["DatabaseManager"]
            DataHistoryManager["dataHistoryManager"]
            CurrencyStateManager["currencyStateManager"]
            GCTScriptManager["gctScriptManager"]
        end
        
        subgraph "API Servers"
            APIServer["apiServer"]
            WebsocketRPC["WebsocketRPC"]
            GRPC["gRPC"]
            RESTProxy["RESTProxy"]
            DeprecatedRPC["DeprecatedRPC"]
        end
    end
    
    Engine --> Config
    Engine --> ExchangeManager
    Engine --> OrderManager
    Engine --> PortfolioManager
    Engine --> CommunicationManager
    Engine --> ConnectionManager
    Engine --> NTPManager
    Engine --> DatabaseManager
    Engine --> DataHistoryManager
    Engine --> CurrencyStateManager
    Engine --> GCTScriptManager
    Engine --> APIServer
```

The engine is instantiated via `New()` or `NewFromSettings()` methods and exposed as a global variable named `Bot`. This allows system-wide access to its services and functionality.

Sources: [engine/engine.go:32-56](). [main.go:27-158]().

## Configuration System

The Configuration System drives the entire application, defining exchange parameters, API credentials, enabled features, and subsystem behavior.

```mermaid
graph TD
    subgraph "Config Loading Process"
        FlagParsing["Command Line Flag Parsing"]
        ConfigReading["Config File Reading"]
        Validation["Config Validation"]
        DefaultsSetup["Defaults Setup"]
        ConfigValidation["Final Validation"]
    end

    subgraph "Key Config Elements"
        CoreSettings["Core Settings"]
        ExchangeConfigs["Exchange Configs"]
        DatabaseConfig["Database Config"]
        CurrencyConfig["Currency Config"]
        CommunicationConfig["Communication Config"]
        RemoteControlConfig["Remote Control (API) Config"]
        PortfolioConfig["Portfolio Config"]
    end

    FlagParsing --> ConfigReading
    ConfigReading --> Validation
    Validation --> DefaultsSetup
    DefaultsSetup --> ConfigValidation

    CoreSettings --> ExchangeConfigs
    CoreSettings --> DatabaseConfig
    CoreSettings --> CurrencyConfig
    CoreSettings --> CommunicationConfig
    CoreSettings --> RemoteControlConfig
    CoreSettings --> PortfolioConfig
```

The configuration file (`config.json`) is typically loaded at startup, but settings can be overridden through command-line parameters. The system supports encryption of the config file to protect sensitive information like API keys.

Key configuration components include:

| Component | Description |
|-----------|-------------|
| Exchanges | Individual exchange configurations including API credentials, enabled pairs, and features |
| Currency | Currency format, provider settings, and forex conversions |
| Communications | Notification settings for email, Slack, Telegram, etc. |
| Portfolio | Wallet address tracking and balance monitoring |
| RemoteControl | API settings for gRPC, REST, WebSocket |
| Database | Database connection settings |

Sources: [config/config.go:40-96](). [config/config_types.go:90-113](). [main.go:28-112]().

## Exchange Manager

The Exchange Manager coordinates all exchange interactions, managing the lifecycle of exchange instances and providing a unified interface to interact with them.

```mermaid
graph TB
    subgraph "Exchange Manager"
        ExchangeMgr["ExchangeManager"]
        ExchSetup["SetupExchanges()"]
        LoadExch["LoadExchange()"]
        UnloadExch["UnloadExchange()"]
        GetExch["GetExchangeByName()"]
    end
    
    subgraph "Exchange Instances"
        Binance["Binance"]
        Bitfinex["Bitfinex"]
        Kraken["Kraken"]
        OtherExchanges["Other Exchanges..."]
    end
    
    ExchangeMgr --> ExchSetup
    ExchangeMgr --> LoadExch
    ExchangeMgr --> UnloadExch
    ExchangeMgr --> GetExch
    
    LoadExch --> Binance
    LoadExch --> Bitfinex
    LoadExch --> Kraken
    LoadExch --> OtherExchanges
    
    Binance --> |"Implements"| IBotExchange["IBotExchange Interface"]
    Bitfinex --> |"Implements"| IBotExchange
    Kraken --> |"Implements"| IBotExchange
    OtherExchanges --> |"Implements"| IBotExchange
```

The Exchange Manager maintains a registry of exchange instances, handling their initialization based on configuration settings. It ensures that each exchange implements the required interfaces for ticker updates, orderbook management, trade history, and order execution.

Key responsibilities:
- Loading and initializing configured exchanges
- Providing methods to access exchange instances by name
- Managing exchange status (enabled/disabled)
- Coordinating exchange operations across the system

Sources: [engine/engine.go:37](). [engine/exchange_manager.go]().

## Order Manager

The Order Manager handles the complete lifecycle of orders across all exchanges, from submission to completion, with support for various order types and exchange-specific requirements.

```mermaid
graph TB
    subgraph "Order Manager"
        OrderMgr["OrderManager"]
        OrderProcess["ProcessOrders()"]
        OrderSubmit["Submit()"]
        OrderCancel["Cancel()"]
        OrderGet["GetOrderInfo()"]
        OrderTrack["TrackOrders()"]
    end
    
    subgraph "Order States"
        Validation["Validation"]
        Submission["Submission"]
        Tracking["Tracking"]
        Completion["Completion"]
    end
    
    subgraph "Storage"
        OrderStore["Order Repository"]
    end
    
    OrderMgr --> OrderProcess
    OrderMgr --> OrderSubmit
    OrderMgr --> OrderCancel
    OrderMgr --> OrderGet
    OrderMgr --> OrderTrack
    
    OrderSubmit --> Validation
    Validation --> Submission
    Submission --> Tracking
    Tracking --> Completion
    
    OrderProcess --> OrderStore
    OrderSubmit --> OrderStore
    OrderCancel --> OrderStore
    OrderGet <--> OrderStore
    OrderTrack <--> OrderStore
```

The Order Manager provides a consistent interface for executing and monitoring orders across different exchanges. It handles order validation, submission, tracking, and cancellation through a unified API.

Key features:
- Support for various order types (market, limit, stop, etc.)
- Order tracking and status updates
- Error handling and retry logic
- Notification of order status changes

Sources: [engine/engine.go:46](). [engine/order_manager.go]().

## Portfolio Manager

The Portfolio Manager tracks holdings across exchanges and external wallet addresses, providing a comprehensive view of the user's cryptocurrency portfolio.

```mermaid
graph TB
    subgraph "Portfolio Manager"
        PortfolioMgr["portfolioManager"]
        UpdateHoldings["UpdatePortfolioAddresses()"]
        UpdateExchangeBalances["UpdateExchangeAccountInfo()"]
        GetPortfolio["GetPortfolioSummary()"]
    end
    
    subgraph "Data Sources"
        Exchanges["Exchange Account Balances"]
        Wallets["Blockchain Wallet Addresses"]
    end
    
    subgraph "Portfolio Data"
        Addresses["Address Holdings"]
        ExchBalances["Exchange Balances"]
        TotalHoldings["Aggregated Holdings"]
    end
    
    PortfolioMgr --> UpdateHoldings
    PortfolioMgr --> UpdateExchangeBalances
    PortfolioMgr --> GetPortfolio
    
    UpdateHoldings --> Wallets
    UpdateExchangeBalances --> Exchanges
    
    Wallets --> Addresses
    Exchanges --> ExchBalances
    
    Addresses --> TotalHoldings
    ExchBalances --> TotalHoldings
```

The Portfolio Manager periodically queries exchange APIs for account balances and monitors blockchain addresses for holdings. It aggregates this data to provide a complete overview of a user's cryptocurrency assets.

Key capabilities:
- Tracking exchange account balances
- Monitoring blockchain wallet addresses
- Currency conversion for portfolio valuation
- Historical portfolio data tracking

Sources: [engine/engine.go:46](). [engine/portfolio_manager.go:21-54]().

## Communications Manager

The Communications Manager handles notifications and alerts through various channels such as email, SMS, Slack, and Telegram.

```mermaid
graph TB
    subgraph "Communications Manager"
        CommManager["CommunicationsManager"]
        PushEvent["PushEvent()"]
    end
    
    subgraph "Communication Channels"
        Email["SMTP Email"]
        SMS["SMS Global"]
        Slack["Slack"]
        Telegram["Telegram"]
    end
    
    subgraph "Event Types"
        OrderEvents["Order Events"]
        ExchangeEvents["Exchange Events"]
        SystemEvents["System Events"]
        ErrorEvents["Error Events"]
    end
    
    CommManager --> PushEvent
    
    PushEvent --> Email
    PushEvent --> SMS
    PushEvent --> Slack
    PushEvent --> Telegram
    
    OrderEvents --> CommManager
    ExchangeEvents --> CommManager
    SystemEvents --> CommManager
    ErrorEvents --> CommManager
```

The Communications Manager allows the system to notify users about important events like order completions, price alerts, system status, and errors through multiple communication channels.

Key features:
- Support for multiple communication methods
- Configurable event filtering
- Template-based message formatting
- Rate limiting to prevent notification spam

Sources: [engine/engine.go:37](). [engine/communications_manager.go]().

## Connection Manager

The Connection Manager monitors internet connectivity to ensure the trading system can communicate with exchanges reliably.

```mermaid
graph TB
    subgraph "Connection Manager"
        ConnMgr["connectionManager"]
        CheckConnection["CheckConnection()"]
        MonitorConnections["MonitorConnections()"]
    end
    
    subgraph "Monitoring Methods"
        DNSCheck["DNS Queries"]
        HTTPCheck["HTTP Requests"]
        PingCheck["ICMP Ping"]
    end
    
    subgraph "Status"
        Online["Online Status"]
        Offline["Offline Status"]
    end
    
    ConnMgr --> CheckConnection
    ConnMgr --> MonitorConnections
    
    CheckConnection --> DNSCheck
    CheckConnection --> HTTPCheck
    CheckConnection --> PingCheck
    
    DNSCheck --> Online
    DNSCheck --> Offline
    HTTPCheck --> Online
    HTTPCheck --> Offline
    PingCheck --> Online
    PingCheck --> Offline
    
    Online --> |"Notify"| System["System Components"]
    Offline --> |"Notify"| System
```

The Connection Manager periodically checks internet connectivity using DNS queries, HTTP requests, and ICMP pings to ensure the system can communicate with exchanges. It notifies other components when connectivity changes.

Key capabilities:
- Multiple connectivity verification methods
- Configurable check intervals
- Detection of connectivity changes
- System-wide notification of connection status

Sources: [engine/engine.go:38](). [engine/connection_manager.go]().

## NTP Manager

The NTP (Network Time Protocol) Manager ensures accurate system time, which is critical for trading operations, especially for exchanges with time-sensitive API requirements.

```mermaid
graph TB
    subgraph "NTP Manager"
        NTPMgr["ntpManager"]
        CheckTimeOffset["CheckTimeOffset()"]
        GetOffset["GetOffset()"]
    end
    
    subgraph "NTP Servers"
        NTPServer1["NTP Server 1"]
        NTPServer2["NTP Server 2"]
        NTPServerN["NTP Server N"]
    end
    
    subgraph "Time Status"
        InSync["Time In Sync"]
        OutOfSync["Time Out of Sync"]
    end
    
    NTPMgr --> CheckTimeOffset
    NTPMgr --> GetOffset
    
    CheckTimeOffset --> NTPServer1
    CheckTimeOffset --> NTPServer2
    CheckTimeOffset --> NTPServerN
    
    NTPServer1 --> |"Time Offset"| TimeCalculation["Calculate Drift"]
    NTPServer2 --> |"Time Offset"| TimeCalculation
    NTPServerN --> |"Time Offset"| TimeCalculation
    
    TimeCalculation --> InSync
    TimeCalculation --> OutOfSync
    
    OutOfSync --> |"Notify"| System["System Components"]
```

The NTP Manager periodically checks the system clock against NTP servers to detect time drift. This is crucial for accurate trading as many exchange APIs require timestamps within a specific tolerance.

Key functions:
- Querying multiple NTP servers
- Calculating time drift
- Alerting when time drift exceeds configured thresholds
- Supporting exchange operations requiring precise timing

Sources: [engine/engine.go:44](). [engine/ntp_manager.go]().

## Database Manager

The Database Manager handles database connections and operations, supporting both SQLite and PostgreSQL for data storage.

```mermaid
graph TB
    subgraph "Database Manager"
        DBMgr["DatabaseManager"]
        Connect["Connect()"]
        Disconnect["Disconnect()"]
        IsConnected["IsConnected()"]
    end
    
    subgraph "Database Types"
        SQLite["SQLite"]
        PostgreSQL["PostgreSQL"]
    end
    
    subgraph "Data Operations"
        OrderStorage["Order Storage"]
        TradeHistory["Trade History"]
        CandleData["Candle/OHLCV Data"]
        ExchangeData["Exchange Data"]
    end
    
    DBMgr --> Connect
    DBMgr --> Disconnect
    DBMgr --> IsConnected
    
    Connect --> SQLite
    Connect --> PostgreSQL
    
    SQLite --> OrderStorage
    SQLite --> TradeHistory
    SQLite --> CandleData
    SQLite --> ExchangeData
    
    PostgreSQL --> OrderStorage
    PostgreSQL --> TradeHistory
    PostgreSQL --> CandleData
    PostgreSQL --> ExchangeData
```

The Database Manager provides a consistent interface for database operations regardless of the underlying database type. It supports storing exchange data, order history, trade information, and OHLCV data.

Key features:
- Support for multiple database types
- Connection management
- Query interfaces for other system components
- Data migration capabilities

Sources: [engine/engine.go:40](). [engine/database_manager.go]().

## Other Core Subsystems

GoCryptoTrader includes several other core subsystems that provide essential functionality:

### Currency State Manager

Manages and tracks the state of different currencies across exchanges, monitoring deposit/withdrawal status, circuit breakers, and other currency-specific conditions.

### Data History Manager

Handles the retrieval and storage of historical market data, including candle (OHLCV) data, for analysis and backtesting purposes.

### GCTScript Manager

Manages scripting capabilities through the GCTScript virtual machine, allowing users to write custom trading strategies and automation scripts.

### WebSocket Routine Manager

Coordinates WebSocket connections to exchanges, managing subscriptions and ensuring data flows reliably from exchange WebSocket endpoints.

### Withdraw Manager

Handles cryptocurrency withdrawals across exchanges, managing the withdrawal process and tracking transaction status.

Sources: [engine/engine.go:42-52](). [engine/currency_state_manager.go](). [engine/data_history_manager.go](). [engine/websocket_routine_manager.go](). [engine/withdraw_manager.go]().

## System Startup and Shutdown

The engine manages the lifecycle of all subsystems, ensuring proper initialization, startup sequence, and graceful shutdown.

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Config as "Configuration"
    participant Engine as "Engine"
    participant Managers as "Subsystem Managers"
    participant Exchanges as "Exchanges"
    participant API as "API Servers"
    
    Main->>Engine: NewFromSettings()
    Engine->>Config: LoadConfig()
    Config-->>Engine: Config Loaded
    
    Engine->>Managers: Initialize Subsystems
    Managers-->>Engine: Subsystems Ready
    
    Engine->>Exchanges: SetupExchanges()
    Exchanges-->>Engine: Exchanges Ready
    
    Engine->>API: Start API Servers
    API-->>Engine: APIs Running
    
    Main->>Engine: Start()
    Engine->>Managers: Start Subsystems
    Managers-->>Engine: Subsystems Started
    
    Main->>Engine: waitForInterrupt()
    
    Note over Main,API: System Running
    
    Main->>Engine: Stop()
    Engine->>API: Stop API Servers
    Engine->>Managers: Stop Subsystems
    Engine->>Exchanges: Release Resources
```

During startup, the system loads configuration, initializes all required subsystems, sets up exchanges, and starts API servers. On shutdown, it gracefully stops all components to ensure data integrity.

Key steps in the process:
1. Load and validate configuration
2. Initialize subsystem managers
3. Load and configure exchanges
4. Start all subsystems in proper order
5. Wait for shutdown signal
6. Gracefully stop all components

Sources: [main.go:27-158](). [engine/engine.go:147-286]().

## Component Relationships and Dependencies

The core components interact in a structured manner, with the Engine acting as the central coordinator.

```mermaid
graph TB
    subgraph "External Systems"
        ExternalExchanges["Exchange APIs"]
        UI["User Interfaces"]
        Blockchain["Blockchain Networks"]
    end
    
    subgraph "GoCryptoTrader Core"
        Engine["Engine"]
        
        ExchangeManager["Exchange Manager"]
        OrderManager["Order Manager"]
        PortfolioManager["Portfolio Manager"]
        CommunicationManager["Communications Manager"]
        
        Config["Configuration"]
        
        DatabaseManager["Database Manager"]
        CurrencyStateManager["Currency State Manager"]
        DataHistoryManager["Data History Manager"]
        
        APIServer["API Servers"]
    end
    
    % Core relationships
    Engine --> ExchangeManager
    Engine --> OrderManager
    Engine --> PortfolioManager
    Engine --> CommunicationManager
    Engine --> DatabaseManager
    Engine --> CurrencyStateManager
    Engine --> DataHistoryManager
    Engine --> APIServer
    
    % Component interdependencies
    ExchangeManager --> OrderManager
    OrderManager --> DatabaseManager
    OrderManager --> CommunicationManager
    PortfolioManager --> ExchangeManager
    DataHistoryManager --> ExchangeManager
    DataHistoryManager --> DatabaseManager
    
    % External dependencies
    ExchangeManager <--> ExternalExchanges
    PortfolioManager <--> Blockchain
    APIServer <--> UI
```

All core components share access to the configuration and can interact with each other through the Engine interface. This modular design allows for flexible scaling and extension of the system.

Key relationships:
- The Exchange Manager provides exchange interfaces to other components
- The Order Manager depends on Exchange Manager to execute orders
- The Portfolio Manager uses Exchange Manager to retrieve balances
- The Communications Manager receives notifications from multiple components
- API Servers expose core functionality to external systems

Sources: [engine/engine.go:32-56](). [engine/engine.go:147-286]().

## Summary

The Core Components of GoCryptoTrader form a comprehensive framework for cryptocurrency trading automation. The modular architecture allows for flexibility, extensibility, and maintainability, with clear separation of concerns between different components.

The Engine acts as the central orchestrator, managing the lifecycle of all subsystems and coordinating their interactions. The Configuration system provides a flexible way to customize the behavior of all components. The various managers handle specific aspects of the trading process, from exchange communication to order management and portfolio tracking.

This architecture enables GoCryptoTrader to support multiple exchanges with varying APIs while providing a consistent experience for users interacting with the system.

---

# Page: Engine

# Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/exchange_wrapper_standards/exchange_wrapper_standards_test.go](cmd/exchange_wrapper_standards/exchange_wrapper_standards_test.go)
- [config/config_types.go](config/config_types.go)
- [engine/engine.go](engine/engine.go)
- [engine/engine_test.go](engine/engine_test.go)
- [engine/helpers.go](engine/helpers.go)
- [engine/helpers_test.go](engine/helpers_test.go)
- [engine/portfolio_manager.go](engine/portfolio_manager.go)
- [gctscript/modules/wrapper_types.go](gctscript/modules/wrapper_types.go)
- [gctscript/wrappers/gct/exchange/exchange.go](gctscript/wrappers/gct/exchange/exchange.go)
- [gctscript/wrappers/gct/exchange/exchange_test.go](gctscript/wrappers/gct/exchange/exchange_test.go)
- [gctscript/wrappers/validator/validator_test.go](gctscript/wrappers/validator/validator_test.go)

</details>



The Engine in GoCryptoTrader serves as the central coordinator for the entire trading system, managing and orchestrating multiple subsystems including exchange connections, portfolio tracking, order management, and data synchronization. It acts as the core runtime environment that ties together all the components necessary for cryptocurrency trading operations.

For information about configuring the engine, see [Configuration System](#2.2).

## Architecture Overview

The Engine operates as a central hub that initializes, coordinates, and manages various specialized subsystems. When started, it bootstraps all enabled components based on the provided configuration settings and manages their lifecycles throughout the application's runtime.

```mermaid
graph TB
    subgraph "Engine Core"
        direction TB
        Engine["Engine Struct"]
        Settings["Settings"]
        Config["Configuration"]
        Start["Start()"]
        Stop["Stop()"]
    end
    
    subgraph "Management Subsystems"
        ExchangeMgr["ExchangeManager"]
        OrderMgr["OrderManager"]
        PortfolioMgr["portfolioManager"]
        WithdrawMgr["WithdrawManager"]
        DepositMgr["DepositAddressManager"]
        CurrencyStateMgr["currencyStateManager"]
        DataHistoryMgr["dataHistoryManager"]
    end
    
    subgraph "Communication Subsystems"
        CommunicationsMgr["CommunicationsManager"]
        APIServer["apiServer"]
        WebsocketRoutineMgr["WebsocketRoutineManager"]
        GRPCServer["GRPC Server"]
    end
    
    subgraph "Utility Subsystems"
        ConnectionMgr["connectionManager"]
        DatabaseMgr["DatabaseManager"]
        SyncMgr["currencyPairSyncer"]
        NTPMgr["ntpManager"]
        EventMgr["eventManager"]
        GCTScriptMgr["gctScriptManager"]
    end
    
    Engine --> Settings
    Engine --> Config
    Engine --> Start
    Engine --> Stop
    
    Engine --> ExchangeMgr
    Engine --> OrderMgr
    Engine --> PortfolioMgr
    Engine --> WithdrawMgr
    Engine --> DepositMgr
    Engine --> CurrencyStateMgr
    Engine --> DataHistoryMgr
    
    Engine --> CommunicationsMgr
    Engine --> APIServer
    Engine --> WebsocketRoutineMgr
    Engine --> GRPCServer
    
    Engine --> ConnectionMgr
    Engine --> DatabaseMgr
    Engine --> SyncMgr
    Engine --> NTPMgr
    Engine --> EventMgr
    Engine --> GCTScriptMgr
```

Sources: [engine/engine.go:32-56]()

## Engine Structure

The Engine is defined by the `Engine` struct, which contains references to all subsystems it manages:

```mermaid
classDiagram
    class Engine {
        +Config *config.Config
        +apiServer *apiServerManager
        +CommunicationsManager *CommunicationManager
        +connectionManager *connectionManager
        +currencyPairSyncer *SyncManager
        +DatabaseManager *DatabaseConnectionManager
        +DepositAddressManager *DepositAddressManager
        +eventManager *eventManager
        +ExchangeManager *ExchangeManager
        +ntpManager *ntpManager
        +OrderManager *OrderManager
        +portfolioManager *portfolioManager
        +gctScriptManager *GctScriptManager
        +WebsocketRoutineManager *WebsocketRoutineManager
        +WithdrawManager *WithdrawManager
        +dataHistoryManager *DataHistoryManager
        +currencyStateManager *CurrencyStateManager
        +Settings Settings
        +uptime time.Time
        +GRPCShutdownSignal chan struct{}
        +ServicesWG sync.WaitGroup
    }
```

Sources: [engine/engine.go:32-56]()

## Engine Initialization

The Engine can be created in two ways:

1. Using `New()`: Creates a default engine with the default configuration file
2. Using `NewFromSettings()`: Creates an engine with specific settings supplied by the caller

```mermaid
sequenceDiagram
    participant App
    participant Engine
    participant Config
    
    Note over App: Engine Creation
    
    alt Using New()
        App->>Engine: New()
        Engine->>Config: LoadConfig("", false)
    else Using NewFromSettings()
        App->>Engine: NewFromSettings(settings, flagSet)
        Engine->>Config: loadConfigWithSettings(settings, flagSet)
        Engine->>Engine: validateSettings()
    end
    
    Note over App: Engine Ready for Start
```

Sources: [engine/engine.go:62-124](), [engine/engine.go:164-266]()

### Engine Settings

The `Settings` struct controls which components get enabled and how they behave. It includes flags for:

- Exchange settings (which ones to enable, verbosity, etc.)
- Connectivity options (HTTP timeout, proxy settings)
- Feature toggles for different subsystems
- Remote control service settings (gRPC, WebSockets)
- Synchronization options for market data

Source: [engine/engine.go:164-266]()

## Engine Lifecycle

### Starting the Engine

The `Start()` method bootstraps all subsystems in a specific order:

```mermaid
flowchart TD
    start[Start]
    setupDB[Setup Database Manager]
    startDispatch[Start Dispatcher]
    setupConnection[Setup Connection Manager]
    setupNTP[Setup NTP Manager]
    setupExchanges[Setup Exchanges]
    setupComms[Setup Communications Manager]
    currencyStorage[Run Currency Storage Updater]
    startRPC[Start RPC Server]
    setupPortfolio[Setup Portfolio Manager]
    setupDataHistory[Setup Data History Manager]
    setupWithdraw[Setup Withdraw Manager]
    setupAPI[Setup API Server]
    setupDeposit[Setup Deposit Address Manager]
    setupOrder[Setup Order Manager]
    setupSync[Setup Sync Manager]
    setupEvent[Setup Event Manager]
    setupWebsocket[Setup Websocket Manager]
    setupScript[Setup GCTScript Manager]
    setupCurrency[Setup Currency State Manager]
    finish[Engine Running]
    
    start --> setupDB
    setupDB --> startDispatch
    startDispatch --> setupConnection
    setupConnection --> setupNTP
    setupNTP --> setupExchanges
    setupExchanges --> setupComms
    setupComms --> currencyStorage
    currencyStorage --> startRPC
    startRPC --> setupPortfolio
    setupPortfolio --> setupDataHistory
    setupDataHistory --> setupWithdraw
    setupWithdraw --> setupAPI
    setupAPI --> setupDeposit
    setupDeposit --> setupOrder
    setupOrder --> setupSync
    setupSync --> setupEvent
    setupEvent --> setupWebsocket
    setupWebsocket --> setupScript
    setupScript --> setupCurrency
    setupCurrency --> finish
```

Sources: [engine/engine.go:296-579]()

Each component is initialized only if it is enabled in the settings. The startup process:

1. Records engine start time
2. Sets up database connections (if enabled)
3. Starts the dispatcher system
4. Establishes internet connectivity monitoring
5. Initializes NTP time synchronization
6. Sets up and connects to exchanges
7. Configures communications channels
8. Sets up currency conversion services
9. Starts remote control interfaces (gRPC, REST, WebSocket)
10. Initializes portfolio management
11. Sets up data history tracking
12. Configures withdrawal management
13. Prepares deposit address management
14. Initializes order management
15. Sets up currency pair synchronization
16. Initializes event management
17. Configures WebSocket routines
18. Sets up scripting environment
19. Initializes currency state tracking

### Stopping the Engine

The `Stop()` method shuts down all subsystems in a controlled manner:

```mermaid
sequenceDiagram
    participant App
    participant Engine
    participant Subsystems
    participant Exchanges
    participant Config
    
    App->>Engine: Stop()
    
    Note over Engine: Save Portfolio State
    
    Engine->>Subsystems: Stop All Subsystems
    Note over Subsystems: In reverse order of initialization
    
    Engine->>Exchanges: Shutdown(timeout)
    Engine->>Config: SaveConfigToFile (if not in dry run)
    
    Engine->>Engine: Wait for ServicesWG
    Engine->>Engine: Close Logger
    
    Note over App: Engine Stopped
```

Sources: [engine/engine.go:582-690]()

The shutdown process:
1. Stops all subsystems in reverse order of initialization
2. Shuts down exchange connections with a timeout
3. Saves configuration to file (unless in dry run mode)
4. Waits for all services to finish their shutdown
5. Closes the logger

## Exchange Management

A primary function of the Engine is managing exchanges. The Engine provides methods for:

### Setting Up Exchanges

The `SetupExchanges()` method:
- Determines which exchanges to load based on configuration and settings
- Applies any command-line overrides to exchange settings
- Uses parallel loading to initialize multiple exchanges simultaneously
- Validates that at least one exchange has been loaded

Source: [engine/engine.go:848-935]()

### Loading an Exchange

The `LoadExchange()` method handles individual exchange initialization:

```mermaid
flowchart TD
    start[LoadExchange]
    createExch[Create exchange instance]
    setDefaults[Set exchange defaults]
    getConfig[Get exchange config]
    applySettings[Apply settings overrides]
    setupExch[Setup exchange with config]
    addExch[Add to ExchangeManager]
    validateAPI[Validate API credentials]
    bootstrap[Bootstrap exchange]
    finish[Exchange Ready]
    
    start --> createExch
    createExch --> setDefaults
    setDefaults --> getConfig
    getConfig --> applySettings
    applySettings --> setupExch
    setupExch --> addExch
    addExch --> validateAPI
    validateAPI --> bootstrap
    bootstrap --> finish
```

Sources: [engine/engine.go:726-833]()

### Exchange Interaction

The Engine provides several methods for working with exchanges:

- `GetExchangeByName()`: Retrieves an exchange instance by name
- `GetExchanges()`: Returns all loaded exchange instances
- `UnloadExchange()`: Removes an exchange from the system
- `GetExchangeOTPs()`: Generates OTP codes for exchanges that use 2FA
- `GetAuthAPISupportedExchanges()`: Lists exchanges with auth support
- `GetAllAvailablePairs()`: Retrieves all currency pairs across exchanges
- `GetExchangeNamesByCurrency()`: Finds exchanges supporting specific pairs

Sources: [engine/engine.go:693-721](), [engine/helpers.go:68-491]()

## Subsystem Management

The Engine provides methods to check and control subsystem status:

- `GetSubsystemsStatus()`: Returns a map of all subsystems and their running status
- `SetSubsystem()`: Enables or disables a specific subsystem at runtime
- `GetRPCEndpoints()`: Returns information about active RPC interfaces

A key feature is the ability to dynamically enable or disable subsystems, allowing for runtime reconfiguration of the application.

Sources: [engine/helpers.go:68-311]()

## WebSocket Management

The WebSocket management system handles real-time data from exchanges:

- `RegisterWebsocketDataHandler()`: Registers custom handlers for WebSocket data
- `SetDefaultWebsocketDataHandler()`: Restores the default data handler

The system allows for custom processing of WebSocket notifications across all enabled exchanges.

Sources: [engine/engine.go:947-961]()

## Using the Engine in Applications

The typical lifecycle of the Engine in an application follows this pattern:

```go
// Create engine instance
bot, err := engine.New() // or engine.NewFromSettings()
if err != nil {
    // Handle error
}

// Configure engine if needed
// ...

// Start the engine
err = bot.Start()
if err != nil {
    // Handle error
}

// Use the engine
exchange, err := bot.GetExchangeByName("Binance")
// Perform operations...

// Shut down when done
bot.Stop()
```

## Integration with Other Systems

The Engine integrates with multiple subsystems, each providing specialized functionality:

- **Portfolio Management**: Tracks balances across exchanges and wallets ([Portfolio Management](#2.4))
- **Order Management**: Handles order lifecycle ([Order Management](#2.5))
- **Exchange Integration**: Communicates with cryptocurrency exchanges ([Exchange Integrations](#3))
- **Data Synchronization**: Keeps market data synchronized across the system
- **Currency Management**: Tracks currency conversion rates and availability
- **Remote Control**: Provides external interfaces (gRPC, REST, WebSocket)

Sources: [engine/engine.go:296-579]()

## Bot Global Instance

The package maintains a global Engine instance named `Bot` that can be accessed by various components:

```go
var Bot *Engine
```

This allows different parts of the application to access the Engine's functionality without passing the Engine reference explicitly.

Source: [engine/engine.go:58-60]()

## Error Handling

The Engine uses a combination of explicit error returns and logging to handle errors:

- Critical errors are returned directly from method calls
- Non-critical errors are logged but don't interrupt operation
- Subsystem failures are logged and may trigger graceful degradation

The `log` package provides different log levels (debug, info, warn, error) to indicate severity.

Sources: [engine/engine.go:296-579](), [engine/engine.go:582-690]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/exchange_wrapper_standards/exchange_wrapper_standards_test.go](cmd/exchange_wrapper_standards/exchange_wrapper_standards_test.go)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [config/config_types.go](config/config_types.go)
- [config_example.json](config_example.json)
- [engine/engine.go](engine/engine.go)
- [engine/engine_test.go](engine/engine_test.go)
- [engine/helpers.go](engine/helpers.go)
- [engine/helpers_test.go](engine/helpers_test.go)
- [engine/portfolio_manager.go](engine/portfolio_manager.go)
- [exchanges/exchange.go](exchanges/exchange.go)
- [exchanges/exchange_test.go](exchanges/exchange_test.go)
- [gctscript/modules/wrapper_types.go](gctscript/modules/wrapper_types.go)
- [gctscript/wrappers/gct/exchange/exchange.go](gctscript/wrappers/gct/exchange/exchange.go)
- [gctscript/wrappers/gct/exchange/exchange_test.go](gctscript/wrappers/gct/exchange/exchange_test.go)
- [gctscript/wrappers/validator/validator_test.go](gctscript/wrappers/validator/validator_test.go)
- [main.go](main.go)
- [testdata/configtest.json](testdata/configtest.json)

</details>



The Configuration System in GoCryptoTrader provides a comprehensive framework for managing all aspects of the trading bot's behavior. This document covers the structure and organization of the configuration, how it's loaded and initialized, methods for accessing and modifying configuration settings, and security considerations.

The configuration system serves as the central control point for all bot components, including exchange connections, trading parameters, portfolio management, communications, and more.

## Configuration Structure Overview

The GoCryptoTrader configuration is organized hierarchically, with the main `Config` struct containing all settings for the application.

```mermaid
graph TD
    Config["Config (Main Configuration)"] --> CoreSettings["Core Settings (Name, DataDir, etc.)"]
    Config --> Exchanges["Exchange Configurations[]"]
    Config --> Currency["Currency Config"]
    Config --> Communications["Communications Config"]
    Config --> RemoteControl["Remote Control Config"]
    Config --> Portfolio["Portfolio Settings"]
    Config --> Database["Database Config"]
    Config --> SyncManager["SyncManager Config"]
    Config --> ConnectionMonitor["ConnectionMonitor Config"]
    Config --> OrderManager["OrderManager Config"]
    Config --> OtherSubsystems["Other Subsystem Settings"]
```

Sources: [config/config_types.go:89-114]()

## Configuration Loading Process

The configuration is loaded during application startup following this hierarchy:

```mermaid
sequenceDiagram
    participant Default as "Default Values"
    participant File as "Config File"
    participant Flags as "Command Line Flags"
    participant Runtime as "Runtime Updates"
    
    Default->>File: Provide fallback values
    File->>Flags: Load file settings
    Flags->>Runtime: Override with flags
    Runtime->>Final: Apply runtime changes
```

GoCryptoTrader first looks for a configuration file at the default path or at a path specified with the `-config` flag. If found, it loads the settings; otherwise, it creates a default configuration.

The default configuration file path is:
- Windows: `%APPDATA%\GoCryptoTrader\config.json`
- Linux/macOS: `~/.gocryptotrader/config.json`

Sources: [main.go:27-165](), [engine/engine.go:126-150]()

## Command Line Flags

The application supports numerous command-line flags to override configuration settings at startup. These provide flexibility to modify the bot's behavior without changing the base configuration file.

```
Usage of ./gocryptotrader:
  -config string
        config file to load (default "~/.gocryptotrader/config.json")
  -datadir string
        default data directory for GoCryptoTrader files
  -dryrun
        dry runs bot, doesn't save config file
  -enableallexchanges
        enables all exchanges
  -enableallpairs
        enables all pairs for enabled exchanges
  -portfoliomanager
        enables the portfolio manager (default true)
  -grpc
        enables the gRPC server (default true)
  ...
```

Sources: [main.go:32-96]()

## Configuration File Structure

The configuration file is a JSON document containing all settings for the application. Here's a simplified representation of the major configuration sections:

| Section | Description |
|---------|-------------|
| `name` | Bot instance name |
| `dataDirectory` | Where data files are stored |
| `encryptConfig` | Whether config file should be encrypted |
| `globalHTTPTimeout` | Default timeout for HTTP requests |
| `database` | Database connection settings |
| `logging` | Log configuration settings |
| `syncManager` | Settings for exchange data synchronization |
| `connectionMonitor` | Network connectivity monitoring settings |
| `currencyConfig` | Currency pair and forex provider settings |
| `communications` | Settings for notifications (Slack, email, etc.) |
| `remoteControl` | API and RPC server configuration |
| `exchanges` | Array of exchange configurations |
| `portfolioAddresses` | Cryptocurrency addresses for portfolio tracking |
| `bankAccounts` | Banking details for fiat transactions |

Sources: [config_example.json:1-945]()

## Exchange Configuration

Each exchange has its own configuration section containing API credentials, enabled currency pairs, feature settings, and more. This is one of the most important parts of the configuration as it defines how the bot interacts with each trading platform.

```mermaid
graph TD
    Exchange["Exchange Config"] --> BasicSettings["Basic Settings (Name, Enabled, Timeouts)"]
    Exchange --> API["API Config"]
    Exchange --> CurrencyPairs["Currency Pairs Config"]
    Exchange --> Features["Features Config"]
    Exchange --> BankAccounts["Bank Accounts"]
    Exchange --> Orderbook["Orderbook Config"]
    
    API --> Auth["Authentication Settings"]
    API --> Endpoints["API Endpoints"]
    API --> Credentials["API Credentials"]
    
    CurrencyPairs --> Format["Pair Formats"]
    CurrencyPairs --> AssetTypes["Asset Types (spot, futures, etc.)"]
    CurrencyPairs --> Pairs["Available/Enabled Pairs"]
    
    Features --> Support["Supported Features"]
    Features --> Enabled["Enabled Features"]
```

Example of an exchange configuration:

```json
{
  "name": "Binance",
  "enabled": true,
  "verbose": false,
  "httpTimeout": 15000000000,
  "baseCurrencies": "USD",
  "currencyPairs": {
    "requestFormat": { "uppercase": true },
    "configFormat": { "uppercase": true, "delimiter": "-" },
    "useGlobalFormat": true,
    "pairs": {
      "spot": {
        "enabled": "BTC-USDT,ETH-USDT",
        "available": "BTC-USDT,ETH-USDT,LTC-USDT,..."
      }
    }
  },
  "api": {
    "authenticatedSupport": false,
    "credentials": {
      "key": "YourAPIKey",
      "secret": "YourAPISecret"
    }
  }
}
```

Sources: [config_example.json:278-511](), [exchanges/exchange.go:301-366]()

## Working with Configuration Programmatically

### Accessing Configuration

The configuration can be accessed through various methods provided by the `config` package:

```go
// Get exchange configuration
exchangeConfig, err := config.GetExchangeConfig("Binance")

// Get currency pair configuration
pairConfig, err := config.GetCurrencyPairConfig("Binance", asset.Spot)

// Get enabled pairs for an exchange
pairs, err := config.GetEnabledPairs("Binance", asset.Spot)

// Get communications configuration
commsConfig := config.GetCommunicationsConfig()
```

Sources: [config/config.go:810-821](), [config/config.go:403-415](), [config/config.go:741-762](), [config/config.go:176-182]()

### Modifying Configuration

The configuration can be modified through setter methods:

```go
// Update exchange configuration
err := config.UpdateExchangeConfig(exchangeConfig)

// Set currency pairs for an exchange
err := config.SetPairs("Binance", asset.Spot, true, pairs)

// Update communications configuration
config.UpdateCommunicationsConfig(&newCommsConfig)
```

Sources: [config/config.go:822-833](), [config/config.go:388-400](), [config/config.go:184-190]()

## Configuration Validation and Checking

The configuration system includes various validation methods to ensure that the settings are valid and consistent:

```go
// Check exchange configuration values
config.CheckExchangeConfigValues()

// Check currency pair consistency
config.CheckPairConsistency(exchangeName)

// Check currency pair formats
config.CheckPairConfigFormats(exchangeName)
```

Sources: [config/config.go:837-2130](), [config/config.go:473-609](), [config/config.go:418-469]()

## Security Considerations

### API Credentials Management

API credentials (keys, secrets) are stored in the configuration file but can be handled securely:

```go
// Purge API credentials from configuration
config.PurgeExchangeAPICredentials()
```

This method removes sensitive credential information from the configuration, replacing them with default placeholder values. This is useful when you want to distribute a sanitized configuration.

Sources: [config/config.go:149-174]()

### Configuration Encryption

The configuration file can be encrypted for additional security by setting the `encryptConfig` field to `1` in the configuration:

```json
{
  "encryptConfig": 1,
  "name": "Skynet",
  ...
}
```

When this is enabled, the configuration will be saved in an encrypted format (`config.dat`), and you'll be prompted for a password when loading the configuration.

Sources: [config/config_types.go:25-27]()

## Default Values and Constants

The configuration system defines several important default values that are used when specific settings are not provided:

```go
const (
    DefaultHTTPTimeout                   = time.Second * 15
    DefaultWebsocketOrderbookBufferLimit = 5
    DefaultConnectionMonitorDelay        = time.Second * 2
    DefaultAPIKey                        = "Key"
    DefaultAPISecret                     = "Secret"
    DefaultAPIClientID                   = "ClientID"
    DefaultSyncerWorkers                 = 15
    DefaultSyncerTimeoutREST             = time.Second * 15
    DefaultSyncerTimeoutWebsocket        = time.Minute
)
```

These defaults ensure that the system has sensible values to work with when explicit configuration is not provided.

Sources: [config/config_types.go:19-56]()

## Configuration Initialization in Engine

The bot engine initializes itself based on the configuration:

```mermaid
flowchart TD
    Start["Start Application"] --> ParseFlags["Parse Command Line Flags"]
    ParseFlags --> LoadConfig["Load Configuration File"]
    LoadConfig --> ApplyFlags["Apply Flag Overrides"]
    ApplyFlags --> ValidateConfig["Validate Configuration"]
    ValidateConfig --> InitEngine["Initialize Engine Components"]
    InitEngine --> StartSubsystems["Start Configured Subsystems"]
```

During initialization, the engine applies the configuration to set up various subsystems like the exchange manager, portfolio manager, order manager, and communication systems.

Sources: [engine/engine.go:76-124](), [main.go:121-158]()

## Relationship with Other Components

The configuration system is central to the operation of all other GoCryptoTrader components:

```mermaid
graph TD
    Config["Configuration System"] --> ExchangeMgr["Exchange Manager"]
    Config --> PortfolioMgr["Portfolio Manager"]
    Config --> OrderMgr["Order Manager"]
    Config --> CommsMgr["Communications Manager"]
    Config --> DatabaseMgr["Database Manager"]
    Config --> SyncMgr["Sync Manager"]
    Config --> API["API/RPC Servers"]
    
    ExchangeMgr --> Exchanges["Exchange Implementations"]
    PortfolioMgr --> Assets["Asset Management"]
    OrderMgr --> Orders["Order Processing"]
    CommsMgr --> Notifications["Notification Channels"]
    DatabaseMgr --> Storage["Data Storage"]
    SyncMgr --> DataSync["Exchange Data Synchronization"]
    API --> RemoteControl["Remote Control Interfaces"]
```

Each component accesses its relevant configuration section to determine how it should operate, making the configuration system the central control point for the entire trading bot.

Sources: [engine/engine.go:32-56](), [exchanges/exchange.go:258-269]()

## Conclusion

The Configuration System in GoCryptoTrader provides a robust framework for controlling all aspects of the trading bot's behavior. By understanding its structure and mechanisms, users can effectively customize the bot to meet their specific trading requirements and preferences.

---

# Page: RPC Server and API

# RPC Server and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/gctcli/commands.go](cmd/gctcli/commands.go)
- [cmd/gctcli/main.go](cmd/gctcli/main.go)
- [engine/rpcserver.go](engine/rpcserver.go)
- [engine/rpcserver_test.go](engine/rpcserver_test.go)
- [gctrpc/rpc.pb.go](gctrpc/rpc.pb.go)
- [gctrpc/rpc.pb.gw.go](gctrpc/rpc.pb.gw.go)
- [gctrpc/rpc.proto](gctrpc/rpc.proto)
- [gctrpc/rpc.swagger.json](gctrpc/rpc.swagger.json)
- [gctrpc/rpc_grpc.pb.go](gctrpc/rpc_grpc.pb.go)

</details>



This document describes the RPC (Remote Procedure Call) server and API implementation in GoCryptoTrader, which provides external applications with secure access to the trading engine's functionality. The RPC server enables programmatic control of the trading system through well-defined interfaces.

For UI-related interfaces, see [User Interfaces](#4). For exchange-specific integration details, see [Exchange Integrations](#3).

## Architecture Overview

The RPC server in GoCryptoTrader is implemented using gRPC (Google Remote Procedure Call) with an optional REST proxy through gRPC Gateway. This architecture allows both traditional programmatic access via gRPC clients and web-based access through standard HTTP requests.

```mermaid
graph TB
    subgraph "Client Applications"
        CLI["CLI Client (gctcli)"]
        WebClient["Web Client"]
        CustomClient["Custom Application"]
    end

    subgraph "RPC Server Components"
        GRPC["gRPC Server (StartRPCServer)"]
        Auth["Authentication Layer (authenticateClient)"]
        RESTProxy["REST API Proxy (StartRPCRESTProxy)"]
    end

    subgraph "GoCryptoTrader Core"
        Engine["GCT Engine"]
        ExchangeMgr["Exchange Manager"]
        PortfolioMgr["Portfolio Manager"]
        OrderMgr["Order Manager"]
        SubSystems["Other Subsystems"]
    end

    CLI -- "gRPC calls" --> GRPC
    WebClient -- "REST API calls" --> RESTProxy
    CustomClient -- "gRPC calls" --> GRPC
    
    RESTProxy -- "Translates to gRPC" --> GRPC
    GRPC -- "Authenticate" --> Auth
    Auth -- "Verified requests" --> Engine
    Engine --> ExchangeMgr
    Engine --> PortfolioMgr
    Engine --> OrderMgr
    Engine --> SubSystems
```

Sources: [engine/rpcserver.go:84-87](), [engine/rpcserver.go:129-170](), [engine/rpcserver.go:173-215]()

## Server Implementation

The RPC server is implemented in the `engine/rpcserver.go` file as the `RPCServer` struct, which embeds the unimplemented service definitions from the protobuf-generated code and references the main GoCryptoTrader Engine.

```mermaid
flowchart TD
    StartRPCServer["StartRPCServer()"] --> CheckCerts["CheckCerts()"]
    CheckCerts -->|"Certificates valid"| CreateListener["net.Listen()"]
    CreateListener --> LoadTLSCreds["credentials.NewServerTLSFromFile()"]
    LoadTLSCreds --> CreateServerStruct["Create RPCServer struct"]
    CreateServerStruct --> SetupInterceptors["Configure auth interceptors"]
    SetupInterceptors --> CreateGRPCServer["grpc.NewServer()"]
    CreateGRPCServer --> RegisterService["RegisterGoCryptoTraderServiceServer()"]
    RegisterService --> ServeInGoroutine["Start server.Serve() in goroutine"]
    ServeInGoroutine -->|"If EnableGRPCProxy=true"| StartRESTProxy["StartRPCRESTProxy()"]
    StartRESTProxy --> CreateMux["runtime.NewServeMux()"]
    CreateMux --> RegisterHandlers["RegisterGoCryptoTraderServiceHandlerFromEndpoint()"]
    RegisterHandlers --> StartHTTPServer["Start HTTPS server in goroutine"]
```

Sources: [engine/rpcserver.go:129-169](), [engine/rpcserver.go:173-215]()

### Authentication

The RPC server implements authentication through basic auth interceptors. All requests are authenticated before being processed:

```mermaid
sequenceDiagram
    participant Client as "RPC Client"
    participant Server as "RPC Server"
    participant Auth as "authenticateClient()"
    participant Handler as "Request Handler"
    
    Client->>Server: gRPC request with auth header
    Server->>Auth: Extract metadata
    Auth->>Auth: Extract & decode Basic Auth
    Auth->>Auth: Validate username & password
    alt Authentication Successful
        Auth->>Handler: Forward to handler
        Handler->>Client: Return response
    else Authentication Failed
        Auth->>Client: Return auth error
    end
```

Sources: [engine/rpcserver.go:90-127]()

## API Structure

The RPC API is defined in the `rpc.proto` file and implemented in the `RPCServer` struct. The API endpoints are organized into several functional categories:

| Category | Purpose | Example Endpoints |
|----------|---------|-------------------|
| System | System-level information and control | GetInfo, GetSubsystems, EnableSubsystem |
| Exchange | Exchange management | GetExchanges, EnableExchange, DisableExchange |
| Market Data | Access to market data | GetTicker, GetOrderbook, GetHistoricCandles |
| Account | Account information and management | GetAccountInfo, UpdateAccountInfo |
| Trading | Order submission and management | GetOrders, SubmitOrder, CancelOrder |
| Portfolio | Portfolio tracking and management | GetPortfolio, GetPortfolioSummary |
| Wallet | Cryptocurrency deposits and withdrawals | GetCryptocurrencyDepositAddress, WithdrawCryptocurrencyFunds |
| Scripting | GCTScript execution and management | GCTScriptExecute, GCTScriptStatus |

Sources: [gctrpc/rpc.proto:10-1136](), [engine/rpcserver.go:230-297]()

## Client Interaction

Clients interact with the RPC server either through gRPC calls or REST API requests. The primary client implementation is the command-line tool `gctcli`:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "gctcli"
    participant Conn as "gRPC Connection"
    participant Server as "RPC Server"
    participant Engine as "GoCryptoTrader Engine"
    
    User->>CLI: Execute command
    CLI->>CLI: Parse arguments
    CLI->>CLI: Setup client credentials
    CLI->>Conn: Create TLS connection
    Conn->>Server: Send gRPC request
    Server->>Server: Authenticate request
    Server->>Engine: Forward to engine method
    Engine->>Server: Return result
    Server->>CLI: Return gRPC response
    CLI->>User: Display formatted result
```

Sources: [cmd/gctcli/main.go:46-72](), [cmd/gctcli/commands.go:26-49]()

### REST API Proxy

The REST API proxy translates HTTP/JSON requests to gRPC calls, allowing web applications to interact with the system using standard REST conventions. The proxy is automatically generated from the gRPC service definition using the gRPC Gateway framework.

```mermaid
flowchart LR
    subgraph "HTTP Client"
        REST["REST Request"]
    end
    
    subgraph "REST Proxy"
        GW["gRPC Gateway"]
        Mux["HTTP Mux"]
        Auth["Auth Middleware"]
    end
    
    subgraph "gRPC Server"
        GRPC["gRPC Service"]
    end
    
    REST --> Mux
    Mux --> Auth
    Auth --> GW
    GW --> GRPC
```

Sources: [engine/rpcserver.go:173-215](), [engine/rpcserver.go:217-228](), [gctrpc/rpc.pb.gw.go:38-54]()

## Key API Endpoints

### System Management

| Endpoint | Purpose | Request | Response |
|----------|---------|---------|----------|
| GetInfo | Get system information | Empty | System information including uptime, exchanges, and subsystems |
| GetSubsystems | Get subsystem status | Empty | Map of subsystems and their enabled status |
| EnableSubsystem | Enable a subsystem | Subsystem name | Success/failure status |
| DisableSubsystem | Disable a subsystem | Subsystem name | Success/failure status |

Sources: [engine/rpcserver.go:230-296]()

### Exchange Management

| Endpoint | Purpose | Request | Response |
|----------|---------|---------|----------|
| GetExchanges | List exchanges | Enabled flag | List of exchange names |
| EnableExchange | Enable an exchange | Exchange name | Success/failure status |
| DisableExchange | Disable an exchange | Exchange name | Success/failure status |
| GetExchangeInfo | Get exchange details | Exchange name | Detailed exchange information |

Sources: [engine/rpcserver.go:316-396]()

### Market Data

| Endpoint | Purpose | Request | Response |
|----------|---------|---------|----------|
| GetTicker | Get ticker for a pair | Exchange, pair, asset | Ticker information |
| GetOrderbook | Get orderbook for a pair | Exchange, pair, asset | Orderbook data |
| GetHistoricCandles | Get historical candles | Exchange, pair, asset, interval, time range | Candle data |

Sources: [engine/rpcserver.go:398-508](), [engine/rpcserver.go:509-558]()

### Account and Trading

| Endpoint | Purpose | Request | Response |
|----------|---------|---------|----------|
| GetAccountInfo | Get account balances | Exchange, asset | Account balances |
| GetOrders | Get active orders | Exchange, pair, asset | List of orders |
| SubmitOrder | Submit a new order | Order details | Order submission result |
| CancelOrder | Cancel an existing order | Order ID | Cancellation result |

Sources: [engine/rpcserver.go:559-710](), [engine/rpcserver.go:871-1074]()

### Streaming Endpoints

The RPC server also supports streaming endpoints for real-time data:

| Endpoint | Purpose | Response Stream |
|----------|---------|----------------|
| GetAccountInfoStream | Stream account updates | Real-time account information |
| GetOrderbookStream | Stream orderbook updates | Real-time orderbook data |
| GetTickerStream | Stream ticker updates | Real-time ticker data |

Sources: [engine/rpcserver.go:639-710]()

## Command-Line Interface

The `gctcli` tool provides a command-line interface to the RPC server with commands for all API endpoints:

```bash
# Get system information
gctcli getinfo

# Enable an exchange
gctcli enableexchange --exchange=binance

# Get ticker data
gctcli getticker --exchange=binance --pair=BTC-USDT --asset=spot

# Get account information
gctcli getaccountinfo --exchange=binance --asset=spot
```

Sources: [cmd/gctcli/commands.go:26-49](), [cmd/gctcli/commands.go:224-261]()

## Security Considerations

The RPC server implements several security features:

1. **TLS Encryption**: All communication is encrypted using TLS certificates
2. **Basic Authentication**: Username and password authentication for all requests
3. **IP Binding**: The server can be bound to specific network interfaces
4. **Credential Isolation**: Exchange API credentials are passed securely

Sources: [engine/rpcserver.go:90-127](), [engine/rpcserver.go:142-147]()

## Configuration

The RPC server is configured through the GoCryptoTrader configuration system:

| Setting | Purpose |
|---------|---------|
| Enabled | Enable/disable the RPC server |
| ListenAddress | Address and port for the gRPC server |
| Username/Password | Authentication credentials |
| EnableGRPCProxy | Enable/disable the REST proxy |
| GRPCProxyListenAddress | Address and port for the REST proxy |

Sources: [engine/rpcserver.go:114-116](), [engine/rpcserver.go:174-175]()

## Integration in the GoCryptoTrader System

The RPC server is a key component in the GoCryptoTrader architecture, providing the primary interface for external control and monitoring. It integrates with all other subsystems through the Engine reference:

```mermaid
graph TD
    subgraph "External Interface"
        CLI["gctcli"]
        API["REST API Clients"]
        CustomClient["Custom gRPC Clients"]
    end

    subgraph "RPC Server"
        gRPC["RPCServer"]
        RestProxy["REST Proxy"]
    end

    subgraph "GoCryptoTrader Core"
        Engine["Engine"]
        ExchangeMgr["ExchangeManager"]
        OrderMgr["OrderManager"]
        PortfolioMgr["PortfolioManager"]
        ComMgr["CommunicationsManager"]
        Config["Configuration"]
    end

    CLI --> gRPC
    API --> RestProxy
    CustomClient --> gRPC
    RestProxy --> gRPC
    gRPC --> Engine
    Engine --> ExchangeMgr
    Engine --> OrderMgr
    Engine --> PortfolioMgr
    Engine --> ComMgr
    Engine --> Config
```

Sources: [engine/rpcserver.go:84-87](), [engine/rpcserver.go:230-296]()

## Conclusion

The RPC Server and API provide a secure, standardized interface for programmatic control of the GoCryptoTrader system. Through a combination of gRPC and REST endpoints, it enables a wide range of integration scenarios, from command-line control to web interfaces and automated trading systems.

---

# Page: Portfolio Management

# Portfolio Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/common.go](common/common.go)
- [common/common_test.go](common/common_test.go)
- [portfolio/portfolio.go](portfolio/portfolio.go)
- [portfolio/portfolio_test.go](portfolio/portfolio_test.go)
- [portfolio/portfolio_types.go](portfolio/portfolio_types.go)

</details>



This page documents the Portfolio Management system in GoCryptoTrader, which tracks cryptocurrency holdings across exchange accounts and personal wallet addresses. It provides functionality for monitoring balances, updating portfolios automatically, and generating portfolio summaries with distribution analytics.

For information about specific order management, see [Order Management](#2.5).

## Overview

The Portfolio Management system consists of several components that work together to provide a comprehensive view of cryptocurrency assets. It operates independently of exchange-specific implementations, focusing on aggregating balance data and providing analytical capabilities.

```mermaid
graph TB
    subgraph "Portfolio System"
        Base["Portfolio Base"]
        Addresses["Addresses Collection"]
        Providers["API Providers"]
        Watcher["Portfolio Watcher"]
        
        Base --> Addresses
        Base --> Providers
        Base --> Watcher
    end
    
    subgraph "External Services"
        Ethplorer["Ethplorer API"]
        XRPScan["XRPScan API"]
        CryptoID["CryptoID API"]
    end
    
    subgraph "Balance Sources"
        ExchangeAccounts["Exchange Accounts"]
        PersonalWallets["Personal Wallets"]
    end
    
    Providers --> Ethplorer
    Providers --> XRPScan
    Providers --> CryptoID
    
    ExchangeAccounts --> Addresses
    PersonalWallets --> Addresses
    
    Watcher --> Providers
```

Sources: [portfolio/portfolio.go:26-42](), [portfolio/portfolio_types.go:11-20]()

## Core Components

### Base Structure

The `Base` structure serves as the foundation of the portfolio system, containing all addresses, provider configurations, and functional methods:

```go
type Base struct {
    Addresses []Address
    Providers providers
    Verbose   bool
    
    mtx                 sync.RWMutex
    cryptoIDLimiter     *rate.Limiter
    cryptoIDLimiterOnce sync.Once
}
```

### Address Structure

Each address in the portfolio is represented by an `Address` structure:

```go
type Address struct {
    Address            string
    AddressTag         string
    CoinType           currency.Code
    Balance            float64
    Description        string
    WhiteListed        bool
    ColdStorage        bool
    SupportedExchanges string
}
```

The `Description` field typically contains either `"Exchange"` or `"Personal"` to indicate the address type.

Sources: [portfolio/portfolio_types.go:11-32]()

### Address Types

The portfolio system uses two constants to identify address types:
- `ExchangeAddress`: Represents holdings on cryptocurrency exchanges (value: "Exchange")
- `PersonalAddress`: Represents holdings in personal wallet addresses (value: "Personal")

Sources: [portfolio/portfolio.go:27-30]()

## Portfolio Data Flow

The following diagram illustrates how data flows through the portfolio management system:

```mermaid
sequenceDiagram
    participant User
    participant Base as "Portfolio Base"
    participant Providers as "API Providers"
    participant ExternalAPIs as "External APIs"
    
    User->>Base: AddAddress / AddExchangeAddress
    Note over Base: Store address in portfolio
    
    User->>Base: StartPortfolioWatcher
    activate Base
    loop Every interval
        Base->>Base: GetPortfolioAddressesGroupedByCoin
        Base->>Providers: Query balance (UpdatePortfolio)
        Providers->>ExternalAPIs: API Request
        ExternalAPIs-->>Providers: Balance Response
        Providers-->>Base: Return Balance
        Base->>Base: Update Address Balance
    end
    deactivate Base
    
    User->>Base: GetPortfolioSummary
    Base-->>User: Summary (totals, exchange/personal breakdown)
```

Sources: [portfolio/portfolio.go:506-541](), [portfolio/portfolio.go:403-488]()

## Address Management

### Adding and Removing Addresses

The portfolio system provides methods for managing addresses:

```go
// Add an address to the portfolio
func (b *Base) AddAddress(address, description string, coinType currency.Code, balance float64) error

// Remove an address from the portfolio
func (b *Base) RemoveAddress(address, description string, coinType currency.Code) error

// Add an exchange address
func (b *Base) AddExchangeAddress(exchangeName string, coinType currency.Code, balance float64)

// Remove an exchange address
func (b *Base) RemoveExchangeAddress(exchangeName string, coinType currency.Code)
```

Sources: [portfolio/portfolio.go:166-182](), [portfolio/portfolio.go:197-204](), [portfolio/portfolio.go:220-249](), [portfolio/portfolio.go:253-273]()

### Updating Balances

The system supports both manual and automated balance updates:

```go
// Manually update an address balance
func (b *Base) UpdateAddressBalance(address string, amount float64)

// Manually update an exchange address balance
func (b *Base) UpdateExchangeAddressBalance(exchangeName string, coinType currency.Code, balance float64)

// Update portfolio balances by querying blockchain APIs
func (b *Base) UpdatePortfolio(ctx context.Context, addresses []string, coinType currency.Code) error
```

Sources: [portfolio/portfolio.go:184-194](), [portfolio/portfolio.go:208-217](), [portfolio/portfolio.go:276-328]()

## External API Providers

The portfolio system integrates with several external API providers to query blockchain address balances:

```mermaid
graph LR
    subgraph "Portfolio.Providers"
        direction TB
        Ethplorer["Ethplorer Provider"]
        XRPScan["XRPScan Provider"]
        CryptoID["CryptoID Provider"]
    end
    
    subgraph "External APIs"
        EthplorerAPI["api.ethplorer.io"]
        XRPScanAPI["api.xrpscan.com"]
        CryptoIDAPI["chainz.cryptoid.info"]
    end
    
    Ethplorer --> EthplorerAPI
    XRPScan --> XRPScanAPI
    CryptoID --> CryptoIDAPI
    
    subgraph "Cryptocurrency Support"
        ETH["Ethereum (ETH)"]
        XRP["Ripple (XRP)"]
        BTC["Bitcoin (BTC)"]
        LTC["Litecoin (LTC)"]
    end
    
    EthplorerAPI --> ETH
    XRPScanAPI --> XRP
    CryptoIDAPI --> BTC
    CryptoIDAPI --> LTC
```

Sources: [portfolio/portfolio.go:20-25](), [portfolio/portfolio.go:44-102]()

### Provider Configuration

Each provider is represented by a `provider` structure:

```go
type provider struct {
    Name    string
    Enabled bool
    APIKey  string
}
```

Providers must be enabled for the portfolio system to use them, and some providers (like CryptoID) require an API key.

Sources: [portfolio/portfolio_types.go:170-176]()

## Portfolio Analysis

### Portfolio Summary

The `GetPortfolioSummary()` method generates a comprehensive summary of the portfolio:

```go
// Get a complete summary of the portfolio
func (b *Base) GetPortfolioSummary() Summary
```

The resulting `Summary` structure contains:
- Totals: Overall holdings by coin
- Online: Exchange holdings with percentage breakdown
- Offline: Personal wallet holdings with percentage breakdown
- OnlineSummary: Detailed exchange-by-exchange breakdown
- OfflineSummary: Detailed address-by-address breakdown

Sources: [portfolio/portfolio.go:403-488](), [portfolio/portfolio_types.go:128-135]()

### Portfolio Queries

The system provides several methods for querying portfolio information:

```go
// Get holdings for a specific exchange
func (b *Base) GetPortfolioByExchange(exchangeName string) map[currency.Code]float64

// Get all exchange holdings
func (b *Base) GetExchangePortfolio() map[currency.Code]float64

// Get all personal address holdings
func (b *Base) GetPersonalPortfolio() map[currency.Code]float64
```

Sources: [portfolio/portfolio.go:331-382]()

## Portfolio Monitoring

### Portfolio Watcher

The `StartPortfolioWatcher()` method initiates a background process that periodically updates address balances:

```go
func (b *Base) StartPortfolioWatcher(ctx context.Context, interval time.Duration) error
```

The watcher:
1. Groups addresses by cryptocurrency
2. Queries blockchain APIs for current balances
3. Updates the portfolio with the latest balances
4. Repeats at a specified interval (defaulting to 10 seconds if not specified)

The watcher can be stopped by canceling the provided context.

Sources: [portfolio/portfolio.go:506-541]()

## Address Verification and Classification

The portfolio system includes methods for verifying and classifying addresses:

```go
// Check if an address exists
func (b *Base) AddressExists(address string) bool

// Check if an exchange exists in the portfolio
func (b *Base) ExchangeExists(exchangeName string) bool

// Check if an exchange address for a specific coin exists
func (b *Base) ExchangeAddressCoinExists(exchangeName string, coinType currency.Code) bool

// Check if an exchange is supported by an address
func (b *Base) IsExchangeSupported(exchange, address string) bool

// Check if an address is for cold storage
func (b *Base) IsColdStorage(address string) bool

// Check if an address is whitelisted for withdrawals
func (b *Base) IsWhiteListed(address string) bool
```

Sources: [portfolio/portfolio.go:134-154](), [portfolio/portfolio.go:544-575]()

## Integration Example

Here's a simplified example of how the portfolio system might be used:

```go
// Create a new portfolio base
portfolio := &portfolio.Base{
    Providers: []portfolio.provider{
        {
            Name:    "Ethplorer",
            Enabled: true,
        },
        {
            Name:    "XRPScan",
            Enabled: true,
        },
        {
            Name:    "CryptoID",
            Enabled: true,
            APIKey:  "your-api-key",
        },
    },
}

// Add exchange addresses
portfolio.AddExchangeAddress("Binance", currency.BTC, 0.5)
portfolio.AddExchangeAddress("Kraken", currency.ETH, 5.0)

// Add personal addresses
portfolio.AddAddress("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa", "Personal", currency.BTC, 1.0)
portfolio.AddAddress("0xb794f5ea0ba39494ce839613fffba74279579268", "Personal", currency.ETH, 10.0)

// Start the portfolio watcher to automatically update balances
ctx, cancel := context.WithCancel(context.Background())
defer cancel()
go portfolio.StartPortfolioWatcher(ctx, time.Minute)

// Get a summary of the portfolio
summary := portfolio.GetPortfolioSummary()
fmt.Printf("Total BTC: %f\n", summary.Totals[0].Balance)
```

## Limitations and Considerations

1. **Supported Cryptocurrencies**: For personal address tracking, the system currently only supports:
   - Bitcoin (BTC)
   - Litecoin (LTC)
   - Ethereum (ETH)
   - Ripple (XRP)

2. **API Dependencies**: The system relies on third-party APIs which may:
   - Have rate limits (CryptoID has a built-in rate limiter)
   - Require API keys
   - Occasionally be unavailable

3. **Thread Safety**: All portfolio methods use mutex locks to ensure thread safety when accessing or modifying the portfolio.

Sources: [portfolio/portfolio.go:276-300](), [portfolio/portfolio_types.go:18-19]()

## Summary Table: Portfolio Methods

| Category | Methods | Description |
|----------|---------|-------------|
| Address Management | `AddAddress`, `RemoveAddress`, `AddExchangeAddress`, `RemoveExchangeAddress` | Add and remove addresses from the portfolio |
| Balance Management | `UpdateAddressBalance`, `UpdateExchangeAddressBalance`, `UpdatePortfolio` | Update address balances manually or via APIs |
| Portfolio Analysis | `GetPortfolioSummary`, `GetPortfolioByExchange`, `GetExchangePortfolio`, `GetPersonalPortfolio` | Analyze portfolio composition |
| Address Verification | `AddressExists`, `ExchangeExists`, `ExchangeAddressCoinExists` | Verify address existence |
| Address Classification | `IsExchangeSupported`, `IsColdStorage`, `IsWhiteListed` | Classify addresses by properties |
| Monitoring | `StartPortfolioWatcher` | Automatically update address balances |

Sources: [portfolio/portfolio.go]()

---

# Page: Order Management

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtester/engine/setup.go](backtester/engine/setup.go)
- [engine/order_manager.go](engine/order_manager.go)
- [engine/order_manager_test.go](engine/order_manager_test.go)
- [engine/order_manager_types.go](engine/order_manager_types.go)
- [exchanges/order/order_test.go](exchanges/order/order_test.go)
- [exchanges/order/order_types.go](exchanges/order/order_types.go)
- [exchanges/order/orders.go](exchanges/order/orders.go)

</details>



The Order Management system in GoCryptoTrader is responsible for managing and tracking orders across multiple cryptocurrency exchanges. It provides a unified interface for order submission, cancellation, modification, and status tracking. This component ensures consistent order handling and serves as a central repository for order information throughout the application.

For information about Portfolio Management, which handles account balances and position management, see [Portfolio Management](#2.4).

## Core Components

The Order Management system consists of several key components that work together to provide comprehensive order handling capabilities.

```mermaid
graph TB
    subgraph "Order Management System"
        OrderManager["OrderManager"]
        OrderStore["OrderStore"]
        OrderOperations["Order Operations"]
    end
    
    subgraph "Order Types"
        OrderDetail["Order Detail"]
        OrderSubmit["Order Submit"]
        OrderCancel["Order Cancel"]
        OrderModify["Order Modify"]
        OrderFilter["Order Filter"]
    end
    
    subgraph "External Systems"
        ExchangeManager["Exchange Manager"]
        CommunicationManager["Communication Manager"]
        Exchanges["Exchanges"]
    end
    
    OrderManager --> OrderStore
    OrderManager --> OrderOperations
    
    OrderOperations --> |"Submit"| OrderSubmit
    OrderOperations --> |"Cancel"| OrderCancel
    OrderOperations --> |"Modify"| OrderModify
    OrderOperations --> |"Query"| OrderFilter
    
    OrderStore --> OrderDetail
    
    OrderManager --> ExchangeManager
    OrderManager --> CommunicationManager
    ExchangeManager --> Exchanges
```

Sources: [engine/order_manager.go:28-96](). [engine/order_manager_types.go:14-76]()

## Order Types and Data Structures

The Order Management system uses several core data structures to represent different aspects of order handling.

### Key Order Types

```mermaid
classDiagram
    class Submit {
        +Exchange string
        +Type Type
        +Side Side
        +Pair currency.Pair
        +AssetType asset.Item
        +Price float64
        +Amount float64
        +QuoteAmount float64
        +TriggerPrice float64
        +ClientOrderID string
        +Validate() error
    }
    
    class Detail {
        +Exchange string
        +OrderID string
        +InternalOrderID uuid.UUID
        +Type Type
        +Side Side
        +Status Status
        +Pair currency.Pair
        +AssetType asset.Item
        +Price float64
        +Amount float64
        +ExecutedAmount float64
        +RemainingAmount float64
        +Date time.Time
        +LastUpdated time.Time
        +Trades []TradeHistory
    }
    
    class Cancel {
        +Exchange string
        +OrderID string
        +ClientOrderID string
        +Type Type
        +Side Side
        +AssetType asset.Item
        +Pair currency.Pair
    }
    
    class Modify {
        +Exchange string
        +OrderID string
        +Price float64
        +Amount float64
        +Type Type
        +Side Side
        +AssetType asset.Item
        +Pair currency.Pair
    }
    
    class Filter {
        +Exchange string
        +OrderID string
        +Type Type
        +Side Side
        +Status Status
        +AssetType asset.Item
        +Pair currency.Pair
    }
    
    Submit --> Detail : "derives"
    Detail --> Cancel : "derives"
    Detail --> Modify : "derives"
```

Sources: [exchanges/order/order_types.go:38-181](). [exchanges/order/order_types.go:206-247](). [exchanges/order/order_types.go:249-264](). [exchanges/order/order_types.go:269-282]()

### Order Status and Types

The system defines a comprehensive set of order statuses and types to represent various order states and configurations.

```mermaid
graph TB
    subgraph "Order Status"
        New["New"]
        Active["Active"]
        PartiallyFilled["PartiallyFilled"]
        Filled["Filled"]
        Cancelled["Cancelled"]
        PendingCancel["PendingCancel"]
        Rejected["Rejected"]
        Expired["Expired"]
    end
    
    subgraph "Order Types"
        Limit["Limit"]
        Market["Market"]
        StopLimit["StopLimit"]
        StopMarket["StopMarket"]
        TrailingStop["TrailingStop"]
        FillOrKill["FillOrKill"]
        ImmediateOrCancel["ImmediateOrCancel"]
        PostOnly["PostOnly"]
    end
    
    subgraph "Order Sides"
        Buy["Buy"]
        Sell["Sell"]
        Bid["Bid"]
        Ask["Ask"]
        Long["Long"]
        Short["Short"]
    end
```

Sources: [exchanges/order/order_types.go:334-356](). [exchanges/order/order_types.go:362-387](). [exchanges/order/order_types.go:393-413]()

## Order Manager Architecture

The OrderManager is the central coordinating component that manages order operations and state tracking.

```mermaid
graph TB
    subgraph "OrderManager"
        Start["Start()"]
        Stop["Stop()"]
        Submit["Submit()"]
        Cancel["Cancel()"]
        Modify["Modify()"]
        GetOrderInfo["GetOrderInfo()"]
        GetOrdersFiltered["GetOrdersFiltered()"]
        ProcessOrders["processOrders()"]
    end
    
    subgraph "OrderStore"
        Add["add()"]
        Get["get()"]
        GetByExchangeAndID["getByExchangeAndID()"]
        UpdateExisting["updateExisting()"]
        Upsert["upsert()"]
        GetFilteredOrders["getFilteredOrders()"]
    end
    
    subgraph "External"
        ExchangeManager["ExchangeManager"]
        CommunicationsManager["CommunicationsManager"]
        Exchange["Exchange"]
    end
    
    Start --> ProcessOrders
    Submit --> Add
    Cancel --> GetByExchangeAndID
    Cancel --> UpdateExisting
    Modify --> GetByExchangeAndID
    Modify --> UpdateExisting
    GetOrderInfo --> Upsert
    GetOrdersFiltered --> GetFilteredOrders
    
    OrderStore --> ExchangeManager
    Submit --> Exchange
    Cancel --> Exchange
    Modify --> Exchange
    GetOrderInfo --> Exchange
    
    Submit --> CommunicationsManager
    Cancel --> CommunicationsManager
    Modify --> CommunicationsManager
```

Sources: [engine/order_manager.go:28-135](). [engine/order_manager.go:162-229](). [engine/order_manager.go:282-352](). [engine/order_manager.go:382-449](). [engine/order_manager.go:453-625]()

## Order Lifecycle

Orders in GoCryptoTrader follow a defined lifecycle from creation to completion, with various status transitions along the way.

```mermaid
stateDiagram-v2
    [*] --> New: Submit Order
    New --> Active: Exchange Accepts
    Active --> PartiallyFilled: Partial Fill
    PartiallyFilled --> Filled: Complete Fill
    PartiallyFilled --> PendingCancel: Cancel Request
    Active --> PendingCancel: Cancel Request
    Active --> Filled: Complete Fill
    PendingCancel --> Cancelled: Cancel Confirmed
    Active --> Cancelled: Cancel Confirmed
    New --> Rejected: Exchange Rejects
    Active --> Expired: Time Limit Reached
    PartiallyFilled --> PartiallyFilledCancelled: Partial Cancel
    PartiallyFilled --> Expired: Time Limit Reached
    
    Filled --> [*]
    Cancelled --> [*]
    Rejected --> [*]
    Expired --> [*]
    PartiallyFilledCancelled --> [*]
```

Sources: [exchanges/order/orders.go:30-33](). [exchanges/order/orders.go:419-447](). [exchanges/order/order_types.go:334-356]()

## Order Operations

### Order Submission

The order submission process involves several validation and processing steps:

1. **Validation**: Ensure the order meets basic requirements and exchange-specific constraints
2. **Exchange Submission**: Send the order to the exchange
3. **Response Processing**: Process the exchange response
4. **Storage**: Store the order details in the order store

```mermaid
sequenceDiagram
    participant Client
    participant OrderManager
    participant ExchangeManager
    participant Exchange
    participant OrderStore
    participant CommunicationsManager
    
    Client->>OrderManager: Submit(order)
    OrderManager->>ExchangeManager: GetExchangeByName()
    ExchangeManager-->>OrderManager: Exchange
    OrderManager->>OrderManager: validate(exchange, order)
    OrderManager->>Exchange: CheckOrderExecutionLimits()
    Exchange-->>OrderManager: Validation Result
    OrderManager->>Exchange: CanTradePair()
    Exchange-->>OrderManager: Tradable Status
    OrderManager->>Exchange: SubmitOrder()
    Exchange-->>OrderManager: SubmitResponse
    OrderManager->>OrderManager: processSubmittedOrder()
    OrderManager->>OrderStore: add(orderDetail)
    OrderManager->>CommunicationsManager: PushEvent()
    OrderManager-->>Client: OrderSubmitResponse
```

Sources: [engine/order_manager.go:453-505](). [engine/order_manager.go:584-625](). [exchanges/order/orders.go:62-131]()

### Order Cancellation

Canceling an order involves:

1. **Locating the Order**: Find the order in the order store
2. **Exchange Cancellation**: Send a cancellation request to the exchange
3. **Status Update**: Update the order status to cancelled in the order store

```mermaid
sequenceDiagram
    participant Client
    participant OrderManager
    participant Exchange
    participant OrderStore
    participant CommunicationsManager
    
    Client->>OrderManager: Cancel(cancel)
    OrderManager->>Exchange: CancelOrder()
    Exchange-->>OrderManager: Cancellation Result
    OrderManager->>OrderStore: getByExchangeAndID()
    OrderStore-->>OrderManager: OrderDetail
    OrderManager->>OrderStore: Update Status (Cancelled)
    OrderManager->>CommunicationsManager: PushEvent()
    OrderManager-->>Client: Success/Error
```

Sources: [engine/order_manager.go:162-229](). [exchanges/order/orders.go:674-690]()

### Order Modification

Modifying an order involves:

1. **Locating the Order**: Find the order in the order store
2. **Exchange Modification**: Send a modification request to the exchange
3. **Update Storage**: Update the order details in the order store

```mermaid
sequenceDiagram
    participant Client
    participant OrderManager
    participant Exchange
    participant OrderStore
    participant CommunicationsManager
    
    Client->>OrderManager: Modify(modify)
    OrderManager->>OrderStore: getByExchangeAndID()
    OrderStore-->>OrderManager: OrderDetail
    OrderManager->>Exchange: ModifyOrder()
    Exchange-->>OrderManager: ModifyResponse
    OrderManager->>OrderStore: modifyExisting()
    OrderManager->>CommunicationsManager: PushEvent()
    OrderManager-->>Client: ModifyResponse
```

Sources: [engine/order_manager.go:382-449](). [engine/order_manager.go:132-160]()

## Filtering and Querying Orders

The Order Management system provides methods to filter and query orders based on various criteria:

```mermaid
graph TB
    subgraph "Filtering Methods"
        FilterOrdersByType["FilterOrdersByType()"]
        FilterOrdersBySide["FilterOrdersBySide()"]
        FilterOrdersByTimeRange["FilterOrdersByTimeRange()"]
        FilterOrdersByPairs["FilterOrdersByPairs()"]
    end
    
    subgraph "Sorting Methods"
        SortOrdersByPrice["SortOrdersByPrice()"]
        SortOrdersByDate["SortOrdersByDate()"]
        SortOrdersByCurrency["SortOrdersByCurrency()"]
        SortOrdersBySide["SortOrdersBySide()"]
        SortOrdersByType["SortOrdersByType()"]
    end
    
    subgraph "Query Functions"
        GetOrdersFiltered["GetOrdersFiltered()"]
        GetOrdersActive["GetOrdersActive()"]
        GetOrdersSnapshot["GetOrdersSnapshot()"]
    end
    
    GetOrdersFiltered --> FilterOrdersByType
    GetOrdersFiltered --> FilterOrdersBySide
    GetOrdersFiltered --> FilterOrdersByTimeRange
    GetOrdersFiltered --> FilterOrdersByPairs
    
    GetOrdersFiltered --> SortOrdersByPrice
    GetOrdersFiltered --> SortOrdersByDate
    GetOrdersFiltered --> SortOrdersByCurrency
    GetOrdersFiltered --> SortOrdersBySide
    GetOrdersFiltered --> SortOrdersByType
```

Sources: [exchanges/order/orders.go:898-955](). [exchanges/order/orders.go:984-1067](). [engine/order_manager.go:542-572]()

## Futures Position Tracking

The Order Management system includes functionality for tracking futures positions:

```mermaid
graph TB
    subgraph "Futures Position Functions"
        GetFuturesPositionsForExchange["GetFuturesPositionsForExchange()"]
        GetOpenFuturesPosition["GetOpenFuturesPosition()"]
        GetAllOpenFuturesPositions["GetAllOpenFuturesPositions()"]
        ClearFuturesTracking["ClearFuturesTracking()"]
        UpdateOpenPositionUnrealisedPNL["UpdateOpenPositionUnrealisedPNL()"]
    end
    
    subgraph "Position Processing"
        ProcessFuturesPositions["processFuturesPositions()"]
        TrackNewOrder["TrackNewOrder()"]
    end
    
    subgraph "OrderManager"
        ProcessOrders["processOrders()"]
    end
    
    ProcessOrders --> ProcessFuturesPositions
    ProcessFuturesPositions --> TrackNewOrder
    
    GetFuturesPositionsForExchange --> |"Query"| TrackNewOrder
    GetOpenFuturesPosition --> |"Query"| TrackNewOrder
    GetAllOpenFuturesPositions --> |"Query"| TrackNewOrder
    ClearFuturesTracking --> |"Clear"| TrackNewOrder
    UpdateOpenPositionUnrealisedPNL --> |"Update"| TrackNewOrder
```

Sources: [engine/order_manager.go:234-312](). [engine/order_manager.go:755-783]()

## Integration with Other Systems

The Order Management system integrates with several other components within GoCryptoTrader:

```mermaid
graph TB
    subgraph "Core Systems"
        OrderManager["OrderManager"]
        ExchangeManager["ExchangeManager"]
        CommunicationsManager["CommunicationsManager"]
    end
    
    subgraph "Exchanges"
        Exchange1["Exchange 1"]
        Exchange2["Exchange 2"]
        Exchange3["Exchange 3"]
    end
    
    subgraph "Related Systems"
        PortfolioManager["Portfolio Manager"]
        BackTester["Backtester"]
        WebInterface["Web Interface"]
        CommandLine["Command Line Interface"]
    end
    
    OrderManager --> ExchangeManager
    OrderManager --> CommunicationsManager
    
    ExchangeManager --> Exchange1
    ExchangeManager --> Exchange2
    ExchangeManager --> Exchange3
    
    PortfolioManager --> OrderManager
    BackTester --> OrderManager
    WebInterface --> OrderManager
    CommandLine --> OrderManager
```

Sources: [engine/order_manager.go:28-96](). [backtester/engine/setup.go:210-221]()

## Key Interfaces and Methods

### OrderManager Methods

| Method | Description |
|--------|-------------|
| Start() | Starts the order manager service |
| Stop() | Stops the order manager service |
| Submit() | Submits a new order to an exchange |
| Cancel() | Cancels an existing order |
| Modify() | Modifies an existing order |
| GetOrderInfo() | Retrieves information about a specific order |
| GetOrdersFiltered() | Retrieves orders that match a filter |
| GetOrdersActive() | Retrieves active orders |
| GetOrdersSnapshot() | Gets a snapshot of all orders |

Sources: [engine/order_manager.go:66-96](). [engine/order_manager.go:162-229](). [engine/order_manager.go:316-352](). [engine/order_manager.go:382-449](). [engine/order_manager.go:453-505](). [engine/order_manager.go:542-572]()

### Order Methods

| Method | Description |
|--------|-------------|
| Validate() | Validates an order submission |
| DeriveSubmitResponse() | Creates a submit response from order submission |
| DeriveDetail() | Derives order details from submission response |
| DeriveCancel() | Creates a cancel request from order details |
| DeriveModify() | Creates a modify request from order details |
| UpdateOrderFromDetail() | Updates order details from another order detail |
| InferCostsAndTimes() | Infers costs and times from order execution details |

Sources: [exchanges/order/orders.go:62-131](). [exchanges/order/orders.go:484-523](). [exchanges/order/orders.go:586-620](). [exchanges/order/orders.go:674-690](). [exchanges/order/orders.go:635-648](). [exchanges/order/orders.go:152-318](). [exchanges/order/orders.go:869-896]()

## Error Handling

The Order Management system defines several specific errors to handle various failure scenarios:

| Error | Description |
|-------|-------------|
| ErrOrdersAlreadyExists | Returned when trying to add an order that already exists |
| ErrOrderIDCannotBeEmpty | Returned when an order ID is required but not provided |
| ErrOrderNotFound | Returned when an order cannot be found |
| ErrSubmissionIsNil | Returned when a nil order submission is provided |
| ErrCancelOrderIsNil | Returned when a nil cancel order is provided |
| ErrOrderDetailIsNil | Returned when a nil order detail is provided |
| ErrPairIsEmpty | Returned when an order pair is empty |
| ErrAssetNotSet | Returned when an order asset type is not set |
| ErrSideIsInvalid | Returned when an order side is invalid |
| ErrTypeIsInvalid | Returned when an order type is invalid |
| ErrAmountIsInvalid | Returned when an order amount is invalid |

Sources: [engine/order_manager_types.go:16-21](). [exchanges/order/order_types.go:14-33]()

## Thread Safety and Concurrency

The Order Management system is designed to be thread-safe, using synchronization mechanisms to protect shared data:

```mermaid
graph TB
    subgraph "OrderManager"
        AtomicFlags["Atomic Flags (started, processingOrders)"]
        MutexProtection["Mutex Protection (store.m)"]
    end
    
    subgraph "Order Store"
        ReadLock["ReadLock Operations (get, getByExchangeAndID)"]
        WriteLock["WriteLock Operations (add, updateExisting)"]
    end
    
    subgraph "Concurrency Features"
        BackgroundProcessing["Background Processing (processOrders)"]
        ShutdownHandling["Graceful Shutdown"]
    end
    
    AtomicFlags --> BackgroundProcessing
    MutexProtection --> ReadLock
    MutexProtection --> WriteLock
    BackgroundProcessing --> ShutdownHandling
```

Sources: [engine/order_manager.go:76-84](). [engine/order_manager.go:629-632](). [engine/order_manager.go:116-130]()

---

# Page: Exchange Integrations

# Exchange Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [config_example.json](config_example.json)
- [exchanges/binance/binance.go](exchanges/binance/binance.go)
- [exchanges/binance/binance_cfutures.go](exchanges/binance/binance_cfutures.go)
- [exchanges/binance/binance_test.go](exchanges/binance/binance_test.go)
- [exchanges/binance/binance_types.go](exchanges/binance/binance_types.go)
- [exchanges/binance/binance_ufutures.go](exchanges/binance/binance_ufutures.go)
- [exchanges/binance/binance_websocket.go](exchanges/binance/binance_websocket.go)
- [exchanges/binance/binance_wrapper.go](exchanges/binance/binance_wrapper.go)
- [exchanges/binance/cfutures_types.go](exchanges/binance/cfutures_types.go)
- [exchanges/binance/ufutures_types.go](exchanges/binance/ufutures_types.go)
- [exchanges/bitfinex/bitfinex_wrapper.go](exchanges/bitfinex/bitfinex_wrapper.go)
- [exchanges/bithumb/bithumb_wrapper.go](exchanges/bithumb/bithumb_wrapper.go)
- [exchanges/bitmex/bitmex_wrapper.go](exchanges/bitmex/bitmex_wrapper.go)
- [exchanges/bitstamp/bitstamp_wrapper.go](exchanges/bitstamp/bitstamp_wrapper.go)
- [exchanges/btcmarkets/btcmarkets_wrapper.go](exchanges/btcmarkets/btcmarkets_wrapper.go)
- [exchanges/coinbasepro/coinbasepro_wrapper.go](exchanges/coinbasepro/coinbasepro_wrapper.go)
- [exchanges/coinut/coinut_wrapper.go](exchanges/coinut/coinut_wrapper.go)
- [exchanges/exchange.go](exchanges/exchange.go)
- [exchanges/exchange_test.go](exchanges/exchange_test.go)
- [exchanges/gemini/gemini_wrapper.go](exchanges/gemini/gemini_wrapper.go)
- [exchanges/hitbtc/hitbtc_wrapper.go](exchanges/hitbtc/hitbtc_wrapper.go)
- [exchanges/huobi/huobi_wrapper.go](exchanges/huobi/huobi_wrapper.go)
- [exchanges/kraken/kraken_wrapper.go](exchanges/kraken/kraken_wrapper.go)
- [exchanges/poloniex/poloniex_wrapper.go](exchanges/poloniex/poloniex_wrapper.go)
- [main.go](main.go)
- [testdata/configtest.json](testdata/configtest.json)

</details>



The Exchange Integrations component forms the core infrastructure of GoCryptoTrader, providing a unified interface for interacting with multiple cryptocurrency exchanges. This document explains the architecture, implementation details, and how to work with the exchange integration system.

For information about specific exchange implementations like Binance or Kraken, see the respective exchange documentation pages such as [Binance Integration](#3.4) and [Huobi Integration](#3.5).

## Architecture Overview

The exchange integration system uses a modular architecture with a common interface that all exchange implementations must adhere to. This ensures consistent behavior while allowing for exchange-specific functionality.

```mermaid
graph TB
    subgraph "Core Components"
        IBotExchange["IBotExchange Interface"]
        Base["Base Struct"]
        Config["Exchange Config"]
    end

    subgraph "Exchange Implementation"
        ExMain["Exchange Main File\n(e.g., binance.go)"]
        ExWrapper["Exchange Wrapper\n(e.g., binance_wrapper.go)"]
        ExTypes["Exchange Types\n(e.g., binance_types.go)"]
        ExWS["Exchange WebSocket\n(e.g., binance_websocket.go)"]
    end

    subgraph "Protocol Implementations"
        REST["REST API Client"]
        WebSocket["WebSocket Client"]
    end

    IBotExchange --> Base
    Base --> ExWrapper
    Config --> ExWrapper
    ExWrapper --> ExMain
    ExMain --> ExTypes
    ExMain --> REST
    ExWS --> WebSocket
    ExWrapper --> ExWS
```

Sources: [exchanges/exchange.go](/exchanges/exchange.go), [exchanges/binance/binance_wrapper.go](/exchanges/binance/binance_wrapper.go)

## Base Exchange Interface

All exchanges implement a common interface (`IBotExchange`) defined in the exchange package. The `Base` struct provides default implementations that can be embedded by exchange-specific implementations.

Key components of the base interface include:

- Exchange metadata (name, enabled status)
- Feature support flags
- API endpoint management
- Asset type support (spot, margin, futures)
- Common trading operations

```mermaid
classDiagram
    class IBotExchange {
        +Setup(config) error
        +Start() error
        +SetDefaults()
        +GetName() string
        +IsEnabled() bool
        +GetAssetTypes() asset.Items
        +FetchTradablePairs() currency.Pairs
        +UpdateTicker() *ticker.Price
        +UpdateOrderbook() *orderbook.Base
        +FetchOrderbook() *orderbook.Base
        +GetOrderbookContext() orderbook.Provider
        +UpdateTrades() []trade.Data
        +SubmitOrder() *order.SubmitResponse
        +ModifyOrder() *order.ModifyResponse
        +CancelOrder() error
        +CancelAllOrders() *order.CancelAllResponse
        +GetOrderInfo() *order.Detail
        +GetActiveOrders() ([]order.Detail, error)
        +GetOrderHistory() ([]order.Detail, error)
        +GetHistoricCandles() (kline.Item, error)
        +GetHistoricCandlesExtended() (kline.Item, error)
        +GetFundingRates() ([]fundingrate.Rate, error)
        +GetLatestFundingRate() (fundingrate.Rate, error)
        +GetMarginLeverage() (float64, error)
        +GetMarginRates() (margin.Rate, error)
        +UpdateAccountInfo() (account.Holdings, error)
        +FetchDepositInfo() (deposit.Info, error)
        +WithdrawCryptocurrencyFunds() (*withdraw.Response, error)
        +WithdrawFiatFunds() (*withdraw.Response, error)
        +WithdrawFiatFundsToInternationalBank() (*withdraw.Response, error)
        +SetCredentials(key, secret, clientID, pinCode string)
    }
    
    class Base {
        +Name string
        +Enabled bool
        +Verbose bool
        +Websocket websocket.Manager
        +API API
        +Requester *request.Requester
        +Config *config.Exchange
        +Features Features
    }

    IBotExchange <|-- Base
```

Sources: [exchanges/exchange.go:60-386](/exchanges/exchange.go:60-386)

## Exchange Configuration

Exchange configurations are managed through the `config` package. The system loads exchange configurations from a JSON file and makes them available to the exchange implementations.

Each exchange has its own configuration section that includes:

- Basic settings (name, enabled status)
- API credentials and endpoints
- WebSocket settings
- Supported currency pairs
- Feature flags

Here's a simplified example of the exchange configuration structure:

```
{
  "name": "Binance",
  "enabled": true,
  "verbose": false,
  "httpTimeout": 15000000000,
  "websocketResponseCheckTimeout": 30000000,
  "websocketResponseMaxLimit": 7000000000,
  "websocketTrafficTimeout": 30000000000,
  "websocketOrderbookBufferLimit": 5,
  "baseCurrencies": "USD",
  "currencyPairs": {
    "requestFormat": {
      "uppercase": true
    },
    "configFormat": {
      "uppercase": true,
      "delimiter": "-"
    },
    "useGlobalFormat": true,
    "pairs": {
      "spot": {
        "enabled": "BTC-USDT,ETH-USDT",
        "available": "ETH-BTC,LTC-BTC,BNB-BTC,NEO-BTC,..."
      }
    }
  },
  "api": {
    "authenticatedSupport": false,
    "authenticatedWebsocketApiSupport": false,
    "endpoints": {
      "url": "https://api.binance.com",
      "websocketURL": "wss://stream.binance.com:9443/stream"
    },
    "credentials": {
      "key": "Key",
      "secret": "Secret"
    }
  },
  "features": {
    "supports": {
      "restAPI": true,
      "restCapabilities": {
        "tickerBatching": true,
        "autoPairUpdates": true
      },
      "websocketAPI": true,
      "websocketCapabilities": {}
    },
    "enabled": {
      "autoPairUpdates": true,
      "websocketAPI": false
    }
  }
}
```

Sources: [config/config.go:840-876](/config/config.go:840-876), [config_example.json:278-511](/config_example.json:278-511)

## Exchange Implementation Pattern

Each exchange follows a common implementation pattern with the following key files:

1. **Exchange Main File** (`[exchange].go`): Contains the primary exchange struct and API methods
2. **Exchange Wrapper** (`[exchange]_wrapper.go`): Implements the `IBotExchange` interface
3. **Exchange Types** (`[exchange]_types.go`): Defines exchange-specific data structures
4. **Exchange WebSocket** (`[exchange]_websocket.go`): Implements WebSocket functionality

Let's look at these components in detail:

### Exchange Wrapper

The exchange wrapper implements the `IBotExchange` interface, providing the bridge between the common interface and exchange-specific implementation. Key functions include:

- `SetDefaults()`: Initializes default settings for the exchange
- `Setup()`: Configures the exchange based on the user's configuration
- `FetchTradablePairs()`: Gets available currency pairs from the exchange
- `UpdateTradablePairs()`: Updates the exchange's available pairs
- `UpdateTicker()`: Updates ticker information for a currency pair
- `UpdateOrderbook()`: Updates the orderbook for a currency pair

Example from Binance implementation:

```go
// SetDefaults sets the basic defaults for Binance
func (b *Binance) SetDefaults() {
    b.Name = "Binance"
    b.Enabled = true
    b.Verbose = true
    b.API.CredentialsValidator.RequiresKey = true
    b.API.CredentialsValidator.RequiresSecret = true
    
    // Set asset formats for different markets
    for a, ps := range defaultAssetPairStores {
        if err := b.SetAssetPairStore(a, ps); err != nil {
            log.Errorf(log.ExchangeSys, "%s error storing `%s` default asset formats: %s", b.Name, a, err)
        }
    }
    
    // Set supported features
    b.Features = exchange.Features{
        Supports: exchange.FeaturesSupported{
            REST: true,
            Websocket: true,
            // ...other supported features
        },
        Enabled: exchange.FeaturesEnabled{
            AutoPairUpdates: true,
            // ...other enabled features
        },
    }
    
    // Configure requester and endpoints
    b.Requester, err = request.New(b.Name,
        common.NewHTTPClientWithTimeout(exchange.DefaultHTTPTimeout),
        request.WithLimiter(GetRateLimits()))
    // ...
}
```

Sources: [exchanges/binance/binance_wrapper.go:62-202](/exchanges/binance/binance_wrapper.go:62-202)

### Exchange Main File

The exchange main file contains the primary struct and API methods for interacting with the exchange. It typically handles:

- API endpoint definitions 
- REST API request construction
- Response parsing
- Authentication logic

Example from Binance implementation:

```go
// Binance is the overarching type across the Binance package
type Binance struct {
    exchange.Base
    obm *orderbookManager
}

// GetExchangeInfo returns exchange information
func (b *Binance) GetExchangeInfo(ctx context.Context) (ExchangeInfo, error) {
    var resp ExchangeInfo
    path := exchangeInfo
    return resp, b.SendHTTPRequest(ctx, http.MethodGet, path, &resp, exchangeExchangeInfo)
}

// GetOrderbook returns orderbook for requested symbol
func (b *Binance) GetOrderbook(ctx context.Context, symbol currency.Pair, limit int) (*OrderBook, error) {
    symbolValue, err := b.FormatSymbol(symbol, asset.Spot)
    if err != nil {
        return nil, err
    }

    params := url.Values{}
    params.Set("symbol", symbolValue)
    if limit > 0 && limit <= 5000 {
        params.Set("limit", strconv.Itoa(limit))
    }

    var orderbookData OrderBook
    path := orderBookDepth + params.Encode()
    return &orderbookData, b.SendHTTPRequest(ctx, http.MethodGet, path, &orderbookData, orderBookWeight)
}
```

Sources: [exchanges/binance/binance.go:26-54](/exchanges/binance/binance.go:26-54)

### Exchange Types

The exchange types file defines data structures specific to the exchange, including:

- Request and response structures
- Enumerations for order types, status codes, etc.
- Constants and helper functions

Example from Binance types:

```go
// withdrawals status codes description
const (
    EmailSent = iota
    Cancelled
    AwaitingApproval
    Rejected
    Processing
    Failure
    Completed
)

// FilterType defines the type of filter
type filterType string

// Exchange filter types
const (
    priceFilter              filterType = "PRICE_FILTER"
    lotSizeFilter            filterType = "LOT_SIZE"
    icebergPartsFilter       filterType = "ICEBERG_PARTS"
    marketLotSizeFilter      filterType = "MARKET_LOT_SIZE"
    // ... other filter types
)

// ExchangeInfo represents exchange information response
type ExchangeInfo struct {
    Timezone        string        `json:"timezone"`
    ServerTime      int64         `json:"serverTime"`
    RateLimits      []RateLimit   `json:"rateLimits"`
    Symbols         []Symbol      `json:"symbols"`
    ExchangeFilters []interface{} `json:"exchangeFilters"`
}

// Symbol contains market symbol information
type Symbol struct {
    Symbol                  string                   `json:"symbol"`
    Status                  string                   `json:"status"`
    BaseAsset               string                   `json:"baseAsset"`
    BaseAssetPrecision      int                      `json:"baseAssetPrecision"`
    QuoteAsset              string                   `json:"quoteAsset"`
    QuotePrecision          int                      `json:"quotePrecision"`
    OrderTypes              []string                 `json:"orderTypes"`
    IcebergAllowed          bool                     `json:"icebergAllowed"`
    OcoAllowed              bool                     `json:"ocoAllowed"`
    IsSpotTradingAllowed    bool                     `json:"isSpotTradingAllowed"`
    IsMarginTradingAllowed  bool                     `json:"isMarginTradingAllowed"`
    Filters                 []interface{}            `json:"filters"`
    Permissions             []string                 `json:"permissions"`
    DefaultSelfTradePreventionMode string            `json:"defaultSelfTradePreventionMode"`
    AllowedSelfTradePreventionModes []string         `json:"allowedSelfTradePreventionModes"`
}
```

Sources: [exchanges/binance/binance_types.go:13-35](/exchanges/binance/binance_types.go:13-35)

### Exchange WebSocket

The exchange WebSocket file handles real-time data streaming, including:

- Connection management
- Subscription handling
- Message parsing
- Reconnection logic

Example from Binance WebSocket implementation:

```go
const (
    binanceDefaultWebsocketURL = "wss://stream.binance.com:9443/stream"
    pingDelay                  = time.Minute * 9
    wsSubscribeMethod          = "SUBSCRIBE"
    wsUnsubscribeMethod        = "UNSUBSCRIBE"
    wsListSubscriptionsMethod  = "LIST_SUBSCRIPTIONS"
)

// WsConnect connects to the websocket API
func (b *Binance) WsConnect() error {
    if !b.Websocket.IsEnabled() || !b.IsEnabled() {
        return errors.New(exchange.WebsocketNotEnabled)
    }

    var dialer *gws.Dialer
    err := b.Websocket.Conn.Dial(&dialer, http.Header{})
    if err != nil {
        return err
    }

    b.Websocket.Conn.SetupPingHandler(websocket.PingHandler{
        MessageType: gws.PingMessage,
        Delay:       pingDelay,
    })

    b.Websocket.Wg.Add(1)
    go b.wsReadData()
    return nil
}

// Subscribe sends a websocket message to receive data from the channel
func (b *Binance) Subscribe(subs []subscription.Subscribe) error {
    channels := make([]string, 0, len(subs))
    for i := range subs {
        // ... format subscription channels
    }
    
    subscribe := wsCmd{
        Method: wsSubscribeMethod,
        Params: channels,
        ID:     b.Websocket.Conn.GenerateMessageID(false),
    }
    
    resp, err := b.Websocket.Conn.SendMessageReturnResponse(subscribe.ID, subscribe)
    if err != nil {
        return err
    }
    
    var sub wsSubscribeResp
    err = json.Unmarshal(resp, &sub)
    if err != nil {
        return err
    }
    
    if sub.Result == nil {
        return fmt.Errorf("unexpected response: %v", string(resp))
    }
    return nil
}
```

Sources: [exchanges/binance/binance_websocket.go:29-106](/exchanges/binance/binance_websocket.go:29-106)

## Exchange Management Flow

The following diagram illustrates the process flow for initializing and using exchanges in GoCryptoTrader:

```mermaid
sequenceDiagram
    participant App as Application
    participant EM as Exchange Manager
    participant EX as Exchange Implementation
    participant API as Exchange API

    App->>EM: Initialize exchanges
    loop For each enabled exchange
        EM->>EX: SetDefaults()
        EM->>EX: Setup(config)
        EX->>EX: Initialize components
        EM->>EX: Start()
        EX->>API: Connect WebSocket (if enabled)
        EX->>API: Fetch initial market data
    end
    
    App->>EM: Request market data
    EM->>EX: Process request
    EX->>API: Send API request
    API-->>EX: Return response
    EX-->>EM: Process response
    EM-->>App: Return data
    
    App->>EM: Submit order
    EM->>EX: Process order
    EX->>API: Send order request
    API-->>EX: Return order response
    EX-->>EM: Process order response
    EM-->>App: Return order confirmation
```

Sources: [main.go:136-154](/main.go:136-154)

## Working with Currency Pairs

GoCryptoTrader uses a standardized approach to handle currency pairs across different exchanges. Each exchange can have its own format for currency pairs (e.g., "BTC-USDT" vs "BTCUSDT"), and the system handles the conversion between these formats.

Key functions for working with currency pairs include:

- `FormatExchangeCurrency()`: Formats a currency pair for exchange-specific API requests
- `FormatSymbol()`: Formats a currency pair as a string for an exchange
- `GetPairFormat()`: Gets the exchange's currency pair format
- `GetAvailablePairs()`: Gets the exchange's available currency pairs
- `GetEnabledPairs()`: Gets the exchange's enabled currency pairs

Example of currency pair handling:

```go
// FormatExchangeCurrency formats a currency pair for exchange API requests
func (b *Base) FormatExchangeCurrency(p currency.Pair, a asset.Item) (currency.Pair, error) {
    if p.IsEmpty() {
        return p, currency.ErrCurrencyPairEmpty
    }
    
    pairFmt, err := b.GetPairFormat(a, false)
    if err != nil {
        return p, err
    }
    
    if b.Config.Currency.Convention == nil || *b.Config.Currency.Convention == "" {
        return p.Format(pairFmt.Delimiter, pairFmt.Uppercase), nil
    }
    
    // Additional convention handling logic
    return p, nil
}
```

Sources: [exchanges/exchange.go:2146-2189](/exchanges/exchange.go:2146-2189)

## Supported Exchanges

GoCryptoTrader supports a wide range of cryptocurrency exchanges. The following table shows the major supported exchanges and their supported features:

| Exchange | REST API | Streaming API | Authentication | Order Submission |
|----------|---------|--------------|----------------|-----------------|
| Alphapoint | Yes | Yes | Yes | Yes |
| Binance | Yes | Yes | Yes | Yes |
| Binance.US | Yes | Yes | Yes | Yes |
| Bitfinex | Yes | Yes | Yes | Yes |
| Bitflyer | Yes | No | Yes | Yes |
| Bithumb | Yes | Yes | Yes | Yes |
| BitMEX | Yes | Yes | Yes | Yes |
| Bitstamp | Yes | Yes | Yes | Yes |
| BTCMarkets | Yes | Yes | Yes | Yes |
| BTSE | Yes | Yes | Yes | Yes |
| Bybit | Yes | Yes | Yes | Yes |
| CoinbasePro | Yes | Yes | Yes | Yes |
| COINUT | Yes | Yes | Yes | Yes |
| Deribit | Yes | Yes | Yes | Yes |
| Exmo | Yes | No | Yes | Yes |
| GateIO | Yes | Yes | Yes | Yes |
| Gemini | Yes | Yes | Yes | Yes |
| HitBTC | Yes | Yes | Yes | Yes |
| Huobi.Pro | Yes | Yes | Yes | Yes |
| Kraken | Yes | Yes | Yes | Yes |
| Kucoin | Yes | Yes | Yes | Yes |
| Lbank | Yes | No | Yes | Yes |
| Okx | Yes | Yes | Yes | Yes |
| Poloniex | Yes | Yes | Yes | Yes |
| Yobit | Yes | No | Yes | Yes |

Sources: [README.md:17-47](/README.md:17-47)

## Asset Type Support

GoCryptoTrader supports various asset types, including:

- `asset.Spot`: Standard spot trading
- `asset.Margin`: Margin trading
- `asset.CoinMarginedFutures`: Futures contracts settled in cryptocurrencies
- `asset.USDTMarginedFutures`: Futures contracts settled in USDT
- `asset.MarginFunding`: Margin funding and lending

Each exchange implementation specifies which asset types it supports through the `GetAssetTypes()` method.

```mermaid
graph TD
    subgraph "Asset Types"
        Spot["asset.Spot"]
        Margin["asset.Margin"]
        CoinFutures["asset.CoinMarginedFutures"]
        USDTFutures["asset.USDTMarginedFutures"]
        MarginFunding["asset.MarginFunding"]
    end
    
    subgraph "Exchange Support"
        Binance --> Spot
        Binance --> Margin
        Binance --> CoinFutures
        Binance --> USDTFutures
        
        Bitfinex --> Spot
        Bitfinex --> Margin
        Bitfinex --> MarginFunding
        
        Kraken --> Spot
        Kraken --> Futures
    end
```

Sources: [exchanges/binance/binance_wrapper.go:38-60](/exchanges/binance/binance_wrapper.go:38-60), [exchanges/bitfinex/bitfinex_wrapper.go:44-53](/exchanges/bitfinex/bitfinex_wrapper.go:44-53)

## Adding a New Exchange

To add a new exchange to GoCryptoTrader, follow these steps:

1. **Create the Exchange Package**:
   - Create a new directory under `exchanges/` for your exchange
   - Create the main files: `[exchange].go`, `[exchange]_wrapper.go`, `[exchange]_types.go`
   - Add WebSocket support if applicable: `[exchange]_websocket.go`

2. **Implement the Exchange Interface**:
   - Implement the `IBotExchange` interface in the wrapper file
   - Start by embedding the `exchange.Base` struct
   - Implement required methods like `SetDefaults()` and `Setup()`

3. **Implement Exchange-Specific Logic**:
   - Add API endpoint definitions
   - Implement request/response handling
   - Add authentication logic
   - Implement WebSocket functionality if supported

4. **Update Configuration**:
   - Add the exchange to the default configuration
   - Define supported features and default settings

5. **Testing**:
   - Add tests for the exchange implementation
   - Test with real API credentials if available

Example skeleton for a new exchange:

```go
// newexchange/newexchange_wrapper.go
package newexchange

import (
    // Import required packages
    "github.com/thrasher-corp/gocryptotrader/exchange"
    // Other imports
)

// NewExchange represents the NewExchange exchange
type NewExchange struct {
    exchange.Base
    // Exchange-specific fields
}

// SetDefaults sets default values for the exchange
func (n *NewExchange) SetDefaults() {
    n.Name = "NewExchange"
    n.Enabled = true
    n.Verbose = true
    n.API.CredentialsValidator.RequiresKey = true
    n.API.CredentialsValidator.RequiresSecret = true
    
    // Configure asset types, features, etc.
}

// Setup sets user configuration
func (n *NewExchange) Setup(exch *config.Exchange) error {
    // Implement setup logic
}

// FetchTradablePairs gets available pairs
func (n *NewExchange) FetchTradablePairs(ctx context.Context, a asset.Item) (currency.Pairs, error) {
    // Implement fetching tradable pairs
}

// Other required interface methods
```

Sources: [exchanges/binance/binance_wrapper.go:62-202](/exchanges/binance/binance_wrapper.go:62-202), [exchanges/huobi/huobi_wrapper.go:37-173](/exchanges/huobi/huobi_wrapper.go:37-173)

## Conclusion

The Exchange Integrations component is a core part of GoCryptoTrader, providing a standardized way to interact with numerous cryptocurrency exchanges. By abstracting away exchange-specific details, it allows the rest of the application to work with a common API, simplifying development and maintenance.

The modular architecture, with a common interface and exchange-specific implementations, makes it easy to add support for new exchanges and extend functionality for existing ones.

Sources: [exchanges/exchange.go](/exchanges/exchange.go), [config/config.go](/config/config.go), [main.go](/main.go)

---

# Page: Subscription System

# Subscription System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/documentation/exchanges_templates/subscription.tmpl](cmd/documentation/exchanges_templates/subscription.tmpl)
- [exchanges/subscription/fixtures_test.go](exchanges/subscription/fixtures_test.go)
- [exchanges/subscription/interface_test.go](exchanges/subscription/interface_test.go)
- [exchanges/subscription/list.go](exchanges/subscription/list.go)
- [exchanges/subscription/list_test.go](exchanges/subscription/list_test.go)
- [exchanges/subscription/template.go](exchanges/subscription/template.go)
- [exchanges/subscription/template_test.go](exchanges/subscription/template_test.go)
- [exchanges/subscription/testdata/errors.tmpl](exchanges/subscription/testdata/errors.tmpl)
- [exchanges/subscription/testdata/subscriptions.tmpl](exchanges/subscription/testdata/subscriptions.tmpl)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



## Purpose and Scope

The Subscription System in GoCryptoTrader is responsible for managing real-time data streams from cryptocurrency exchanges via WebSocket connections. It provides a standardized, template-based approach for subscribing to various types of market data (such as tickers, orderbooks, and trades) across different exchanges, each with their own unique subscription protocols and requirements.

This page explains the architecture and components of the Subscription System, how subscription templates are expanded, and how exchanges integrate with this system. For information about the actual WebSocket communication implementation, see [WebSocket Communication](#3.2).

Sources: [exchanges/subscription/list.go:12-26](), [exchanges/subscription/template.go:12-28]()

## System Architecture

```mermaid
graph TD
    subgraph "GoCryptoTrader Core"
        Engine["Engine"]
        ExMgr["Exchange Manager"]
    end
    
    subgraph "Subscription System"
        SubList["List (container of subscriptions)"]
        TplExpan["Template Expansion"]
        SubStore["Subscription Store"]
    end
    
    subgraph "Exchange Implementations"
        ExchangeBase["Exchange Base"]
        ExchangeWrapper["Exchange Wrapper (e.g., binance_wrapper.go)"]
        WSImplementation["WebSocket Implementation \n(e.g., binance_websocket.go)"]
    end
    
    Engine --> ExMgr
    ExMgr --> ExchangeWrapper
    WSImplementation -- "Uses" --> SubList
    SubList --> TplExpan
    TplExpan -- "Requires" --> ExchangeWrapper
    ExchangeBase --> ExchangeWrapper
    ExchangeWrapper --> WSImplementation
```

The Subscription System serves as an intermediary between the Exchange WebSocket implementations and the core engine, providing a standardized way to manage data stream subscriptions.

Sources: [exchanges/subscription/list.go:12-26](), [exchanges/subscription/template.go:37-81]()

## Key Components

### Subscription and List

The foundation of the system is the `Subscription` structure, which represents a single subscription to a data channel (like ticker, orderbook, or trades) for specific assets and currency pairs.

```mermaid
classDiagram
    class Subscription {
        Channel: string
        QualifiedChannel: string
        Asset: asset.Item
        Pairs: currency.Pairs
        Authenticated: bool
        Enabled: bool
        State: State
        Interval: kline.Interval
        Levels: int
        Params: map[string]interface{}
        Key: MatchableKey
    }
    
    class List {
        []*Subscription
        Strings() []string
        GroupPairs() List
        GroupByPairs() []List
        Clone() List
        QualifiedChannels() []string
        SetStates(state State) error
        Enabled() List
        Private() List
        Public() List
        ExpandTemplates(IExchange) (List, error)
    }
    
    List "1" -- "0..*" Subscription : contains
```

`List` is a container type for managing collections of `Subscription` pointers. It provides methods to:
- Group subscriptions by various criteria (`GroupPairs`, `GroupByPairs`)
- Filter subscriptions (`Enabled`, `Private`, `Public`)
- Track and manage subscription states
- Expand subscription templates into concrete subscriptions

Sources: [exchanges/subscription/list.go:12-15](), [exchanges/subscription/list.go:27-158]()

### Template Expansion System

The Template Expansion System is the core of the Subscription System, allowing exchanges to define custom templates for their subscription formats using Go's text/template system.

```mermaid
flowchart TD
    subgraph "Template Expansion Process"
        InitSub["Initial Subscription"]
        
        subgraph "ExpandTemplates Function"
            CheckQC["Check QualifiedChannel"]
            GetAP["Get AssetPairs from Exchange"]
            ForEach["Process Each Subscription"]
        end
        
        subgraph "expandTemplate Function"
            GetTpl["Get Template from Exchange"]
            SetupCtx["Setup Template Context"]
            ExecTpl["Execute Template"]
            ParseOut["Parse Template Output"]
            CreateSubs["Create New Subscriptions"]
        end
        
        InitSub --> CheckQC
        CheckQC --> GetAP
        GetAP --> ForEach
        ForEach --> GetTpl
        GetTpl --> SetupCtx
        SetupCtx --> ExecTpl
        ExecTpl --> ParseOut
        ParseOut --> CreateSubs
    end

    classDef process fill:#f6f6f6,stroke:#333,stroke-width:1px;
    class ExpandTemplates,expandTemplate process;
```

The template system uses special separators to structure the output:
- `AssetSeparator` - Separates sections related to different assets
- `PairSeparator` - Separates sections related to different pairs
- `BatchSize` - Indicates pairs have been batched to a specific size

Sources: [exchanges/subscription/template.go:16-27](), [exchanges/subscription/template.go:37-200]()

### IExchange Interface

Exchanges must implement the `IExchange` interface to integrate with the Subscription System:

```mermaid
classDiagram
    class IExchange {
        <<interface>>
        GetAssetTypes(enabled bool) asset.Items
        GetEnabledPairs(asset.Item) (currency.Pairs, error)
        GetPairFormat(asset.Item, bool) (currency.PairFormat, error)
        GetSubscriptionTemplate(*Subscription) (*template.Template, error)
        CanUseAuthenticatedWebsocketEndpoints() bool
        IsAssetWebsocketSupported(a asset.Item) bool
    }
    
    class ExchangeWrapper {
        Implements IExchange
    }
    
    IExchange <|.. ExchangeWrapper
```

This interface ensures that exchanges provide the necessary functionality for the Subscription System to work with them.

Sources: [exchanges/subscription/list.go:17-25](), [exchanges/subscription/interface_test.go:12-16]()

## Workflow

### Template Expansion Workflow

The template expansion process is a key workflow in the Subscription System:

```mermaid
sequenceDiagram
    participant App as Application
    participant List as List
    participant Exchange as IExchange
    participant Template as text/template
    
    App->>List: Create initial subscriptions
    App->>List: Call ExpandTemplates(exchange)
    
    alt QualifiedChannel already set
        List-->>App: Return cloned list (skip processing)
    else QualifiedChannel empty
        List->>Exchange: Check CanUseAuthenticatedWebsocketEndpoints()
        List->>List: Filter out authenticated subs if needed
        List->>Exchange: Get assetPairs (GetAssetTypes, GetEnabledPairs)
        
        loop For each subscription
            List->>Exchange: GetSubscriptionTemplate(sub)
            Exchange-->>List: Return template
            List->>Template: Execute template with context
            Template-->>List: Return formatted output
            List->>List: Parse output with separators
            List->>List: Create expanded subscriptions
        end
        
        List-->>App: Return expanded subscription list
    end
```

1. Application creates initial subscriptions with Channel, Asset, Pairs, etc.
2. `List.ExpandTemplates()` is called with an exchange implementation
3. For each subscription without a QualifiedChannel:
   - Request a template from the exchange
   - Execute the template with subscription context
   - Parse the output using separators
   - Create new concrete subscriptions

Sources: [exchanges/subscription/template.go:37-81](), [exchanges/subscription/template.go:83-200]()

## Template System Details

The template system uses special directives to communicate how to handle its output:

```
tplCtx {
  S              *Subscription    // Original subscription
  AssetPairs     assetPairs       // Map of asset.Item to currency.Pairs
  PairSeparator  string           // Separator for pair records
  AssetSeparator string           // Separator for asset records
  BatchSize      string           // Directive for batching pairs
}
```

Exchange implementations define templates that use this context to generate appropriate subscription formats:

```
{{- range $asset, $pairs := $.AssetPairs }}
    {{- range $pair := $pairs -}}
        {{ assetName $asset }}-{{ $pair.String -}}-ticker
        {{- $.PairSeparator -}}
    {{- end -}}
    {{- $.AssetSeparator -}}
{{- end -}}
```

This example template would generate a separate ticker subscription for each asset and pair.

Sources: [exchanges/subscription/template.go:30-36](), [cmd/documentation/exchanges_templates/subscription.tmpl:17-31]()

## Batching and Grouping

The system provides various ways to organize and optimize subscriptions:

### Batching Pairs

Many exchanges support subscribing to multiple pairs in a single subscription. The template system supports this with the BatchSize directive:

```
{{- range $asset, $pairs := $.AssetPairs }}
    {{- range $batch := batch $pairs 10 -}}
        {{ assetName $asset }}-ticker-{{ $batch.Join "," }}
        {{- $.PairSeparator -}}
    {{- end -}}
    {{- $.BatchSize -}} 10
    {{- $.AssetSeparator -}}
{{- end -}}
```

### Grouping Subscriptions

The `List` type provides methods to group subscriptions:

- `GroupPairs()` - Groups subscriptions which are identical apart from the Pairs
- `GroupByPairs()` - Groups subscriptions which have the same Pairs

Sources: [exchanges/subscription/list.go:37-49](), [exchanges/subscription/list.go:52-65](), [cmd/documentation/exchanges_templates/subscription.tmpl:33-40]()

## State Management

Subscriptions go through various states during their lifecycle:

1. Initial state after creation
2. SubscribingState when subscription is being sent
3. SubscribedState when successfully subscribed
4. Unsubscribing/Unsubscribed when ending a subscription

The `List.SetStates()` method allows for bulk state management across a list of subscriptions.

Sources: [exchanges/subscription/list.go:89-95]()

## Exchange Integration Requirements

To integrate with the Subscription System, exchanges must:

1. Implement the `IExchange` interface
2. Provide a template for subscription formatting through `GetSubscriptionTemplate()`
3. Handle the expanded subscriptions in their WebSocket implementation

This standardized approach allows the core engine to work with any exchange implementation consistently, regardless of the exchange's specific subscription requirements.

Sources: [exchanges/subscription/list.go:17-25](), [exchanges/subscription/interface_test.go:12-16](), [cmd/documentation/exchanges_templates/subscription.tmpl:11-15]()

## Usage Example

Here's a simplified example of how the Subscription System is typically used:

1. Create a list of subscription definitions:
```go
subs := subscription.List{
    {Channel: "ticker", Asset: asset.Spot, Pairs: currency.Pairs{btcusd, ethusd}},
    {Channel: "orderbook", Asset: asset.Futures, Pairs: currency.Pairs{btcusd}},
}
```

2. Expand the templates using the exchange implementation:
```go
expandedSubs, err := subs.ExpandTemplates(exchange)
if err != nil {
    // Handle error
}
```

3. Use the expanded subscriptions in the WebSocket implementation:
```go
for _, sub := range expandedSubs {
    // Subscribe using the QualifiedChannel and other properties
    ws.Subscribe(sub.QualifiedChannel)
}
```

Sources: [exchanges/subscription/template_test.go:23-36](), [exchanges/subscription/template_test.go:71-95]()

---

# Page: WebSocket Communication

# WebSocket Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exchanges/binance/binance.go](exchanges/binance/binance.go)
- [exchanges/binance/binance_cfutures.go](exchanges/binance/binance_cfutures.go)
- [exchanges/binance/binance_test.go](exchanges/binance/binance_test.go)
- [exchanges/binance/binance_types.go](exchanges/binance/binance_types.go)
- [exchanges/binance/binance_ufutures.go](exchanges/binance/binance_ufutures.go)
- [exchanges/binance/binance_websocket.go](exchanges/binance/binance_websocket.go)
- [exchanges/binance/binance_wrapper.go](exchanges/binance/binance_wrapper.go)
- [exchanges/binance/cfutures_types.go](exchanges/binance/cfutures_types.go)
- [exchanges/binance/ufutures_types.go](exchanges/binance/ufutures_types.go)
- [exchanges/bitfinex/bitfinex_websocket.go](exchanges/bitfinex/bitfinex_websocket.go)
- [exchanges/bitfinex/bitfinex_wrapper.go](exchanges/bitfinex/bitfinex_wrapper.go)
- [exchanges/bithumb/bithumb_wrapper.go](exchanges/bithumb/bithumb_wrapper.go)
- [exchanges/bitmex/bitmex_test.go](exchanges/bitmex/bitmex_test.go)
- [exchanges/bitmex/bitmex_websocket.go](exchanges/bitmex/bitmex_websocket.go)
- [exchanges/bitmex/bitmex_wrapper.go](exchanges/bitmex/bitmex_wrapper.go)
- [exchanges/bitstamp/bitstamp_websocket.go](exchanges/bitstamp/bitstamp_websocket.go)
- [exchanges/bitstamp/bitstamp_wrapper.go](exchanges/bitstamp/bitstamp_wrapper.go)
- [exchanges/btcmarkets/btcmarkets_wrapper.go](exchanges/btcmarkets/btcmarkets_wrapper.go)
- [exchanges/coinbasepro/coinbasepro_websocket.go](exchanges/coinbasepro/coinbasepro_websocket.go)
- [exchanges/coinbasepro/coinbasepro_wrapper.go](exchanges/coinbasepro/coinbasepro_wrapper.go)
- [exchanges/coinut/coinut_websocket.go](exchanges/coinut/coinut_websocket.go)
- [exchanges/coinut/coinut_wrapper.go](exchanges/coinut/coinut_wrapper.go)
- [exchanges/gemini/gemini_wrapper.go](exchanges/gemini/gemini_wrapper.go)
- [exchanges/hitbtc/hitbtc_websocket.go](exchanges/hitbtc/hitbtc_websocket.go)
- [exchanges/hitbtc/hitbtc_wrapper.go](exchanges/hitbtc/hitbtc_wrapper.go)
- [exchanges/huobi/huobi_websocket.go](exchanges/huobi/huobi_websocket.go)
- [exchanges/huobi/huobi_wrapper.go](exchanges/huobi/huobi_wrapper.go)
- [exchanges/kraken/kraken_websocket.go](exchanges/kraken/kraken_websocket.go)
- [exchanges/kraken/kraken_wrapper.go](exchanges/kraken/kraken_wrapper.go)
- [exchanges/poloniex/poloniex_websocket.go](exchanges/poloniex/poloniex_websocket.go)
- [exchanges/poloniex/poloniex_wrapper.go](exchanges/poloniex/poloniex_wrapper.go)

</details>



This documentation covers the WebSocket implementation in GoCryptoTrader, focusing on how the system manages real-time data communication with various cryptocurrency exchanges. WebSockets enable the platform to receive market data, orderbook updates, ticker information, and account status changes in real-time without the overhead of repeated REST API calls.

## Overview of WebSocket Architecture

GoCryptoTrader implements a modular WebSocket system with a common manager interface that standardizes how the application connects to and processes data from different exchanges, each with their own WebSocket implementations.

```mermaid
graph TB
    subgraph "WebSocket System"
        direction TB
        WSManager["WebSocket Manager"]
        WSConnections["Connection Pool"]
        WSBuffer["Data Buffer"]
        SubManager["Subscription Manager"]
        WSDataHandler["Data Handler"]
        WSRouter["Message Router"]
    end
    
    subgraph "Exchange Interface"
        WsConnect["WsConnect()"]
        Subscribe["Subscribe()"]
        Unsubscribe["Unsubscribe()"]
        GenerateSubs["generateSubscriptions()"]
        HandleData["wsHandleData()"]
    end
    
    subgraph "Exchange Implementations"
        BinanceWS["Binance WebSocket"]
        HuobiWS["Huobi WebSocket"]
        BitfinexWS["Bitfinex WebSocket"]
        KrakenWS["Kraken WebSocket"]
        Others["Other Exchanges..."]
    end
    
    WSManager --> WSConnections
    WSManager --> WSBuffer
    WSManager --> SubManager
    WSManager --> WSDataHandler
    WSManager --> WSRouter
    
    WSManager <--> Exchange Interface
    Exchange Interface <--> Exchange Implementations
```

Sources: [exchanges/binance/binance_wrapper.go:168-203]()), [exchanges/huobi/huobi_wrapper.go:163-174]()), [exchanges/binance/binance_websocket.go:53-103]()), [exchanges/bitfinex/bitfinex_websocket.go:124-227]())

## WebSocket Manager

The WebSocket manager is responsible for handling all WebSocket connections across the platform. It's initialized during an exchange's setup process and provides a common interface regardless of the specific exchange implementation.

```mermaid
classDiagram
    class websocket.Manager {
        +Conn *websocket.Conn
        +DataHandler chan interface{}
        +ShutdownC chan struct{}
        +Wg sync.WaitGroup
        +ShutdownWg sync.WaitGroup
        +Subscriptions subscription.List
        +IsConnected() bool
        +Connect() error
        +Shutdown() error
        +SetupNewConnection() error
        +SetupManager() error
    }
    
    class exchange.Base {
        +Websocket *websocket.Manager
        +WsConnect() error
        +Subscribe() error
        +Unsubscribe() error
        +wsReadData()
        +wsHandleData()
    }
    
    exchange.Base --> websocket.Manager : Contains
```

Sources: [exchanges/binance/binance_wrapper.go:168-203]()), [exchanges/huobi/huobi_wrapper.go:157-175]()), [exchanges/bitfinex/bitfinex_wrapper.go:170-173]())

## Connection Flow

The connection process follows a standardized pattern that handles connection setup, authentication, and subscription initialization.

```mermaid
sequenceDiagram
    participant Exchange as Exchange
    participant WS as WebSocket Manager
    participant API as Exchange WS API
    
    Exchange->>WS: Setup()
    Note over Exchange,WS: Configure WebSocket parameters
    
    Exchange->>WS: WsConnect()
    activate WS
    
    WS->>WS: Check if WebSocket is enabled
    WS->>WS: Create WebSocket dialer
    
    alt Authentication Required
        WS->>API: Get auth token/key
        API-->>WS: Return auth credentials
        WS->>WS: Setup auth parameters
    end
    
    WS->>API: Dial connection
    API-->>WS: Connection established
    
    WS->>WS: Setup ping handler
    
    alt Authentication Succeeded
        WS->>WS: Start auth keep-alive routine
    end
    
    WS->>WS: Start data reading goroutine
    WS-->>Exchange: Connection complete
    deactivate WS
    
    Exchange->>WS: Subscribe to channels
    WS->>API: Send subscription messages
    API-->>WS: Subscription confirmations
    
    loop While Connected
        API->>WS: Incoming data
        WS->>Exchange: Process & route data
    end
```

Sources: [exchanges/binance/binance_websocket.go:53-103]()), [exchanges/bitfinex/bitfinex_websocket.go:124-227]()), [exchanges/huobi/huobi_websocket.go]())

## Subscription System

The subscription system is responsible for managing the streams of data a client wants to receive from an exchange. It handles formatting subscription requests according to each exchange's requirements and managing the lifecycle of these subscriptions.

### Subscription Process

```mermaid
graph TD
    subgraph "Subscription Management"
        Setup["Setup subscription parameters"] --> Generate["Generate formatted subscriptions"]
        Generate --> Send["Send subscription messages"]
        Send --> Confirm["Receive confirmation"]
        Confirm --> Track["Track active subscriptions"]
    end
    
    subgraph "Subscription Types"
        Ticker["Ticker updates"]
        Orderbook["Orderbook updates"]
        Trades["Trade updates"]
        Candles["Kline/Candle updates"]
        UserData["User account updates"]
    end
    
    Generate --> Ticker
    Generate --> Orderbook
    Generate --> Trades
    Generate --> Candles
    Generate --> UserData
```

Sources: [exchanges/binance/binance_websocket.go:490-538]()), [exchanges/subscription/subscription.go]())

### Subscription Templates

GoCryptoTrader uses templating to dynamically generate subscription messages based on the exchange's requirements:

```go
// Example template format (from Binance)
{
  "method": "SUBSCRIBE",
  "params": [
    "btcusdt@ticker",
    "ethusdt@depth"
  ],
  "id": 1
}
```

Sources: [exchanges/binance/binance_websocket.go:526-538]()), [exchanges/bitfinex/bitfinex_websocket.go:557-620]())

## Data Processing

Once data is received through WebSocket connections, it goes through a standardized processing flow:

```mermaid
flowchart TD
    Receive["Receive raw message"] --> Parse["Parse JSON/Binary data"]
    Parse --> Route["Route based on message type"]
    
    Route -->|"Ticker data"| ProcessTicker["Process ticker update"]
    Route -->|"Orderbook data"| ProcessOrderbook["Process orderbook update"]
    Route -->|"Trade data"| ProcessTrades["Process trade update"]
    Route -->|"Kline data"| ProcessKlines["Process kline update"]
    Route -->|"User data"| ProcessUserData["Process user account update"]
    Route -->|"System message"| ProcessSystem["Process system message"]
    
    ProcessTicker --> DataHandler["Send to data handler channel"]
    ProcessOrderbook --> DataHandler
    ProcessTrades --> DataHandler
    ProcessKlines --> DataHandler
    ProcessUserData --> DataHandler
    ProcessSystem --> DataHandler
    
    DataHandler --> Application["Application processes data"]
```

Sources: [exchanges/binance/binance_websocket.go:167-488]()), [exchanges/bitfinex/bitfinex_websocket.go:620-875]())

## Exchange-Specific Implementations

While the WebSocket manager provides a unified interface, each exchange has its own implementation details for establishing connections, formatting subscriptions, and processing messages.

### Comparison of Exchange Implementations

| Exchange | WebSocket URL | Authentication Method | Key Features |
|----------|---------------|----------------------|-------------|
| Binance | wss://stream.binance.com:9443/stream | Listen Key | Combined streams, extensive event types |
| Bitfinex | wss://api-pub.bitfinex.com/ws/2 | API Key + Signature | Checksum verification, heartbeats |
| Huobi | wss://api.huobi.pro/ws | API Key + Signature | GZIP compression, ping-pong mechanism |
| Kraken | wss://ws.kraken.com | API Key + Signature | Token-based auth, message correlation |
| Poloniex | wss://ws.poloniex.com | API Key | Channel subscription model |

Sources: [exchanges/binance/binance_websocket.go:30-37]()), [exchanges/bitfinex/bitfinex_websocket.go:38-40]()), [exchanges/huobi/huobi_wrapper.go:164]()), [exchanges/kraken/kraken_websocket.go:35-37]())

## Orderbook Management

A specialized component of the WebSocket system is the orderbook manager, which handles real-time orderbook updates:

```mermaid
graph TD
    subgraph "Orderbook Management"
        ReceiveUpdate["Receive orderbook update"] --> CheckInitial["Check if initial sync needed"]
        
        CheckInitial -->|"Yes"| FetchSnapshot["Fetch orderbook snapshot via REST"]
        CheckInitial -->|"No"| ApplyUpdate["Apply incremental update"]
        
        FetchSnapshot --> InitialSync["Perform initial sync"]
        InitialSync --> ApplyBuffered["Apply buffered updates"]
        
        ApplyUpdate --> Validate["Validate update sequence"]
        ApplyBuffered --> Validate
        
        Validate -->|"Valid"| Process["Process update"]
        Validate -->|"Invalid"| Resync["Re-sync orderbook"]
        
        Process --> PublishUpdate["Publish updated orderbook"]
    end
```

Sources: [exchanges/binance/binance_websocket.go:105-162]()), [exchanges/orderbook/orderbook.go]())

## Authentication and Security

WebSocket connections that require authentication implement various security measures:

1. **API Key Authentication**: Most exchanges require API keys for private data
2. **Signature-based Authentication**: Cryptographic signatures to verify requests
3. **Session Token Management**: Managing auth tokens with automatic renewal
4. **Keep-alive Mechanisms**: Maintaining authenticated connections

Sources: [exchanges/binance/binance_websocket.go:130-149]()), [exchanges/bitfinex/bitfinex_websocket.go:180-202]())

## Error Handling and Reconnection

The WebSocket system includes robust error handling and automatic reconnection logic:

```mermaid
flowchart TD
    Monitor["Monitor connection"] --> CheckStatus["Check connection status"]
    
    CheckStatus -->|"Connection lost"| Reconnect["Initiate reconnection"]
    CheckStatus -->|"Authentication expired"| Reauthenticate["Refresh authentication"]
    
    Reconnect --> BackoffDelay["Apply exponential backoff"]
    BackoffDelay --> AttemptConnection["Attempt to reconnect"]
    
    AttemptConnection -->|"Success"| Resubscribe["Resubscribe to channels"]
    AttemptConnection -->|"Failure"| BackoffDelay
    
    Reauthenticate --> RefreshToken["Refresh authentication token"]
    RefreshToken -->|"Success"| ContinueSession["Continue session"]
    RefreshToken -->|"Failure"| Reconnect
```

Sources: [exchanges/binance/binance_websocket.go:130-149]()), [exchanges/websocket/websocket.go]())

## Integration with Trading Systems

WebSocket data integrates with the trading system to drive real-time decision making:

1. **Market Data Updates**: Provides current market conditions
2. **Order Execution Feedback**: Real-time updates on order status
3. **Position Management**: Track positions and account changes
4. **Algorithmic Trading**: Feed data into trading algorithms
5. **Risk Management**: Monitor account status and position risk

Sources: [exchanges/binance/binance_wrapper.go:514-570]()), [exchanges/binance/binance_websocket.go:266-362]())

## Performance Considerations

The WebSocket system is designed with several performance optimizations:

1. **Connection Pooling**: Manage multiple connections efficiently
2. **Message Buffering**: Buffer messages to handle high throughput
3. **Goroutine Management**: Proper management of concurrent operations
4. **Resource Cleanup**: Ensure proper cleanup on shutdown
5. **Rate Limiting**: Respect exchange rate limits for subscriptions

Sources: [exchanges/binance/binance_websocket.go:53-103]()), [exchanges/websocket/websocket.go]())

## Conclusion

The WebSocket communication system in GoCryptoTrader provides a robust foundation for real-time market data and trading operations across multiple exchanges. By standardizing the interface while accommodating exchange-specific requirements, the system enables efficient and reliable streaming data processing throughout the application.

For information about REST API communication with exchanges, see [REST API Communication](#3.3).

---

# Page: REST API Communication

# REST API Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exchanges/bitfinex/bitfinex.go](exchanges/bitfinex/bitfinex.go)
- [exchanges/bitfinex/bitfinex_test.go](exchanges/bitfinex/bitfinex_test.go)
- [exchanges/bitfinex/bitfinex_types.go](exchanges/bitfinex/bitfinex_types.go)
- [exchanges/bitstamp/bitstamp.go](exchanges/bitstamp/bitstamp.go)
- [exchanges/btcmarkets/btcmarkets.go](exchanges/btcmarkets/btcmarkets.go)
- [exchanges/coinut/coinut.go](exchanges/coinut/coinut.go)
- [exchanges/coinut/coinut_test.go](exchanges/coinut/coinut_test.go)
- [exchanges/gemini/gemini.go](exchanges/gemini/gemini.go)
- [exchanges/gemini/gemini_test.go](exchanges/gemini/gemini_test.go)
- [exchanges/gemini/gemini_types.go](exchanges/gemini/gemini_types.go)
- [exchanges/huobi/huobi.go](exchanges/huobi/huobi.go)
- [exchanges/huobi/huobi_cfutures.go](exchanges/huobi/huobi_cfutures.go)
- [exchanges/huobi/huobi_futures.go](exchanges/huobi/huobi_futures.go)
- [exchanges/huobi/huobi_test.go](exchanges/huobi/huobi_test.go)
- [exchanges/huobi/huobi_types.go](exchanges/huobi/huobi_types.go)
- [exchanges/kraken/kraken.go](exchanges/kraken/kraken.go)
- [exchanges/kraken/kraken_test.go](exchanges/kraken/kraken_test.go)
- [exchanges/kraken/kraken_types.go](exchanges/kraken/kraken_types.go)
- [exchanges/poloniex/poloniex.go](exchanges/poloniex/poloniex.go)
- [exchanges/poloniex/poloniex_test.go](exchanges/poloniex/poloniex_test.go)
- [exchanges/poloniex/poloniex_types.go](exchanges/poloniex/poloniex_types.go)
- [testdata/http_mock/gemini/gemini.json](testdata/http_mock/gemini/gemini.json)
- [testdata/http_mock/poloniex/poloniex.json](testdata/http_mock/poloniex/poloniex.json)

</details>



This page explains how GoCryptoTrader communicates with cryptocurrency exchange REST APIs. It covers the architecture, request flow, authentication mechanisms, and common patterns used across different exchange integrations. For information about WebSocket communication, see [WebSocket Communication](#3.2).

## Overview

The GoCryptoTrader platform interfaces with multiple cryptocurrency exchanges through their REST APIs. This allows the system to:

- Fetch market data (tickers, orderbooks, trades)
- Place and manage orders
- Retrieve account information and balances
- Manage deposits and withdrawals

The REST API communication is designed to be modular and consistent, accommodating the differences between exchanges while providing a unified interface for the core application.

```mermaid
graph TD
    subgraph "GoCryptoTrader"
        Client["Client Application"]
        Engine["Core Engine"]
        ExMgr["Exchange Manager"]
        
        subgraph "Exchange Layer"
            ExBase["Exchange Base"]
            ExImpl["Exchange Implementations"]
            AuthMech["Authentication Mechanisms"]
        end
        
        subgraph "Request Layer"
            ReqBuilder["Request Builder"]
            RateLimit["Rate Limiter"]
            HTTPClient["HTTP Client"]
        end
    end
    
    subgraph "External Exchanges"
        BinanceAPI["Binance API"]
        KrakenAPI["Kraken API"] 
        HuobiAPI["Huobi API"]
        OtherExchanges["Other Exchanges..."]
    end
    
    Client --> Engine
    Engine --> ExMgr
    ExMgr --> ExImpl
    ExImpl --> ExBase
    ExImpl --> AuthMech
    ExImpl --> ReqBuilder
    ReqBuilder --> RateLimit
    RateLimit --> HTTPClient
    HTTPClient --> BinanceAPI
    HTTPClient --> KrakenAPI
    HTTPClient --> HuobiAPI
    HTTPClient --> OtherExchanges
```

Sources: [exchanges/bitfinex/bitfinex.go](), [exchanges/huobi/huobi.go](), [exchanges/kraken/kraken.go]()

## REST API Communication Architecture

The REST API communication in GoCryptoTrader follows a three-tier architecture:

1. **Exchange Interface Layer**: Provides standardized methods for market data, trading, and account operations
2. **Exchange Implementation Layer**: Implements exchange-specific request formats and response parsing
3. **Request Layer**: Handles HTTP connections, rate limiting, and retries

```mermaid
classDiagram
    class IBotExchange {
        <<interface>>
        +Setup(config)
        +GetTicker(pair, assetType)
        +UpdateOrderbook(pair, assetType)
        +GetOrderInfo(id, pair, assetType)
        +SubmitOrder(order)
        +GetAccountInfo()
        ...()
    }
    
    class Base {
        +Name string
        +API APIConfig
        +HTTPClient *http.Client
        +Websocket WebsocketConnection
        +RateLimiters map[string]RateLimiter
        +SendHTTPRequest(ctx, endpoint, result)
        +SendAuthHTTPRequest(ctx, method, endpoint, params, result)
        ...()
    }
    
    class Bitfinex {
        +exchange.Base
        +SendHTTPRequest(ctx, path, result, rate)
        +SendAuthenticatedHTTPRequest(ctx, method, path, params, result)
        +GetTicker(ctx, symbol)
        +GetOrderbook(ctx, symbol)
        ...()
    }
    
    class Kraken {
        +exchange.Base
        +SendHTTPRequest(ctx, path, result)
        +SendAuthenticatedHTTPRequest(ctx, endpoint, params, result)
        +GetTicker(ctx, symbol)
        +GetDepth(ctx, symbol)
        ...()
    }
    
    class HUOBI {
        +exchange.Base
        +AccountID string
        +SendHTTPRequest(ctx, endpoint, result)
        +SendAuthenticatedHTTPRequest(ctx, method, endpoint, values, params, result)
        +GetTicker(ctx, symbol)
        +GetOrderbook(ctx, symbol)
        ...()
    }
    
    IBotExchange <|.. Base
    Base <|-- Bitfinex
    Base <|-- Kraken
    Base <|-- HUOBI
```

Sources: [exchanges/bitfinex/bitfinex.go](), [exchanges/huobi/huobi.go](), [exchanges/kraken/kraken.go]()

## REST Request Flow

The request flow typically follows these steps:

1. An operation is initiated (e.g., get ticker, place order)
2. The exchange-specific implementation prepares the request
3. Request is authenticated if needed
4. The request goes through rate limiting checks
5. HTTP client sends the request
6. Response is received, parsed, and returned

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Exchange as "Exchange Implementation"
    participant Base as "Exchange Base"
    participant RateLimit as "Rate Limiter"
    participant HTTP as "HTTP Client"
    participant API as "Exchange API"
    
    Client->>Exchange: Call API Method (e.g., GetTicker)
    Exchange->>Exchange: Format Symbol
    Exchange->>Base: SendHTTPRequest
    
    alt Authenticated Request
        Exchange->>Exchange: Generate Nonce
        Exchange->>Exchange: Create Signature
        Exchange->>Base: SendAuthenticatedHTTPRequest
    end
    
    Base->>RateLimit: Check Rate Limit
    
    alt Rate Limit Exceeded
        RateLimit-->>Base: Wait or Error
    end
    
    Base->>HTTP: Send Request
    HTTP->>API: HTTP Request
    API-->>HTTP: HTTP Response
    HTTP-->>Base: Raw Response
    Base->>Base: Parse JSON
    Base->>Base: Check for Errors
    Base-->>Exchange: Parsed Result
    Exchange-->>Client: Formatted Result
```

Sources: [exchanges/bitfinex/bitfinex.go](), [exchanges/bitfinex/bitfinex_test.go:123-124](), [exchanges/kraken/kraken.go]()

## Authentication Mechanisms

Different exchanges require different authentication approaches, but they generally follow these patterns:

1. **API Key & Secret**: Credentials provided in request headers or parameters
2. **Nonce**: Increasing timestamp or counter to prevent replay attacks
3. **Signature**: HMAC hash of request parameters using the API secret

```mermaid
graph TD
    subgraph "Authentication Process"
        A["Start Authentication"] --> B["Get API Key & Secret"]
        B --> C["Generate Nonce"]
        C --> D["Create Signature Payload"]
        
        subgraph "Exchange-Specific Signing"
            D --> E1["Bitfinex: HMAC-SHA384 of payload with API secret"]
            D --> E2["Kraken: SHA256(nonce + SHA256(path + params))"]
            D --> E3["Huobi: SHA256-HMAC of payload with API secret"]
        end
        
        E1 --> F["Add Authentication to Headers/Parameters"]
        E2 --> F
        E3 --> F
        F --> G["Send Authenticated Request"]
    end
```

Sources: [exchanges/bitfinex/bitfinex.go:1256-1330](), [exchanges/huobi/huobi.go:1223-1322](), [exchanges/kraken/kraken.go:1255-1316]()

## Key Implementation Components

### SendHTTPRequest Method

This is the core method for making REST API calls. It constructs and sends HTTP requests, then parses the responses. Here's a simplified representation of how it's typically implemented:

```
SendHTTPRequest:
1. Construct the full URL using the base API URL and endpoint
2. Create an HTTP request with the appropriate method (GET, POST, etc.)
3. Add any required headers (Content-Type, User-Agent, etc.)
4. Execute the request through the HTTP client
5. Check response status code for errors
6. Read and parse the response body (typically JSON)
7. Unmarshal the response into the provided result type
8. Return the result or any error that occurred
```

Sources: [exchanges/bitfinex/bitfinex.go:118-126](), [exchanges/huobi/huobi.go:1170-1221](), [exchanges/kraken/kraken.go:924-1255]()

### SendAuthenticatedHTTPRequest Method

This extends the basic HTTP request method to include authentication:

```
SendAuthenticatedHTTPRequest:
1. Check if authentication is enabled
2. Generate a nonce (timestamp or counter)
3. Prepare the payload with the request parameters
4. Create a signature using the exchange's specific method
5. Add authentication headers/parameters (API key, signature, nonce)
6. Call SendHTTPRequest with the authenticated request
7. Process and return the result
```

Sources: [exchanges/bitfinex/bitfinex.go:1256-1330](), [exchanges/huobi/huobi.go:1223-1322](), [exchanges/kraken/kraken.go:1255-1316]()

## Exchange-Specific Implementation Example

Each exchange implements methods to interact with its specific API endpoints. For example, retrieving a ticker:

| Exchange | Implementation Differences |
|----------|----------------------------|
| Bitfinex | Uses `/v2/ticker/[symbol]` endpoint, processes 10-field array response |
| Kraken   | Uses `/0/public/Ticker` endpoint, handles nested JSON with custom fields |
| Huobi    | Uses `/market/detail/merged` endpoint, extracts data from nested JSON structures |

Sources: [exchanges/bitfinex/bitfinex.go:84-138](), [exchanges/huobi/huobi.go:129-157](), [exchanges/kraken/kraken.go:108-139]()

## Error Handling

Error handling in REST API communication occurs at multiple levels:

1. **HTTP-level errors**: Connection issues, timeouts, non-200 status codes
2. **Exchange error responses**: Exchanges often return errors in a successful HTTP response
3. **Data parsing errors**: When response format doesn't match expected structure

Error processing typically follows this pattern:

```
Error Handling Process:
1. Check HTTP response status code
2. Parse response body even on error (may contain error details)
3. Check for exchange-specific error fields in response
4. Standardize error format for consistent handling in higher layers
5. Optionally retry certain types of failures (network issues, rate limits)
```

Sources: [exchanges/bitfinex/bitfinex.go:118-126](), [exchanges/huobi/huobi.go:1170-1221](), [exchanges/kraken/kraken.go:924-1255]()

## Rate Limiting

Rate limiting is crucial for maintaining compliance with exchange API limits:

```mermaid
graph TD
    A["Request Initiated"] --> B["Check Rate Limit Status"]
    B -->|"Limit Not Reached"| C["Proceed with Request"]
    B -->|"Limit Reached"| D["Apply Backoff Strategy"]
    D --> E["Wait or Reduce Request Rate"]
    E --> B
    
    C --> F["Send Request"]
    F --> G["Check Response Headers"]
    G --> H["Update Rate Limit Counters"]
    
    H -->|"Near Limit"| I["Adjust Request Frequency"]
    H -->|"Under Limit"| J["Continue Normal Operation"]
    
    I --> K["Apply Self-throttling"]
    K --> J
```

Rate limiting components include:

1. **Rate tracking**: Counting requests per time interval
2. **Header monitoring**: Reading rate limit information from response headers
3. **Backoff strategies**: Exponential backoff or fixed delays when limits are approached
4. **Rate buckets**: Different limits for different API endpoints

Sources: [exchanges/bitfinex/bitfinex_test.go:47-68](), [exchanges/huobi/huobi.go:1170-1221](), [exchanges/kraken/kraken.go:71-74]()

## Conclusion

GoCryptoTrader's REST API communication system provides a flexible yet consistent approach to interacting with diverse cryptocurrency exchange APIs. By abstracting the common patterns and isolating exchange-specific implementations, the design allows for easy extension to new exchanges while maintaining a unified interface for the core trading engine.

The combination of standardized request flows, exchange-specific authentication, robust error handling, and intelligent rate limiting creates a resilient system capable of reliable communication with multiple exchange endpoints.

Sources: [exchanges/bitfinex/bitfinex.go](), [exchanges/huobi/huobi.go](), [exchanges/kraken/kraken.go](), [exchanges/gemini/gemini.go](), [exchanges/poloniex/poloniex.go]()

---

# Page: Binance Integration

# Binance Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exchanges/binance/binance.go](exchanges/binance/binance.go)
- [exchanges/binance/binance_cfutures.go](exchanges/binance/binance_cfutures.go)
- [exchanges/binance/binance_test.go](exchanges/binance/binance_test.go)
- [exchanges/binance/binance_types.go](exchanges/binance/binance_types.go)
- [exchanges/binance/binance_ufutures.go](exchanges/binance/binance_ufutures.go)
- [exchanges/binance/binance_websocket.go](exchanges/binance/binance_websocket.go)
- [exchanges/binance/binance_wrapper.go](exchanges/binance/binance_wrapper.go)
- [exchanges/binance/cfutures_types.go](exchanges/binance/cfutures_types.go)
- [exchanges/binance/ufutures_types.go](exchanges/binance/ufutures_types.go)

</details>



This document provides a technical overview of the Binance exchange integration within the GoCryptoTrader system. It describes how Binance's API is implemented, the supported features, and how the integration connects to the core trading engine.

## Overview

The Binance integration supports multiple asset types including Spot, Margin, USDT-Margined Futures, and Coin-Margined Futures markets. It implements both REST API and WebSocket connectivity to enable trading operations and real-time market data streaming.

Sources:
- [exchanges/binance/binance_wrapper.go:1-10]()
- [exchanges/binance/binance.go:26-32]()

## Architecture

The Binance integration follows GoCryptoTrader's exchange interface pattern, where each exchange implements a common set of methods defined by the exchange interface. This allows the core engine to interact with different exchanges in a consistent manner.

```mermaid
graph TB
    subgraph "Exchange Manager"
        ExchangeMgr["Exchange Manager"]
    end
    
    subgraph "Binance Integration"
        BinanceWrapper["Binance Wrapper\n(binance_wrapper.go)"]
        BinanceBase["Binance Base\n(binance.go)"]
        WebSocketImpl["WebSocket Implementation\n(binance_websocket.go)"]
        RESTImpl["REST Implementation"]
        TypeDefinitions["Type Definitions\n(binance_types.go)"]
        UFutures["USDT Futures\n(binance_ufutures.go)"]
        CFutures["Coin Futures\n(binance_cfutures.go)"]
    end
    
    subgraph "Core Engine"
        OrderMgr["Order Manager"]
        PortfolioMgr["Portfolio Manager"]
        SubMgr["Subscription Manager"]
    end
    
    ExchangeMgr --> BinanceWrapper
    BinanceWrapper --> BinanceBase
    BinanceBase --> WebSocketImpl
    BinanceBase --> RESTImpl
    BinanceBase --> UFutures
    BinanceBase --> CFutures
    BinanceBase --> TypeDefinitions
    
    OrderMgr -.-> BinanceWrapper
    PortfolioMgr -.-> BinanceWrapper
    BinanceWrapper -.-> SubMgr
```

Sources:
- [exchanges/binance/binance_wrapper.go:39-177]()
- [exchanges/binance/binance.go:26-31]()

## Implementation Components

### Core Structure

The Binance implementation consists of several key components:

1. **`Binance` Struct**: The main struct implementing the exchange interface
   ```go
   type Binance struct {
       exchange.Base
       obm *orderbookManager
   }
   ```

2. **Type Definitions**: Extensive type definitions for API responses and requests
3. **Asset-specific Implementations**: Separate implementations for different asset types
4. **Wrapper Functions**: Methods that implement the exchange interface

Sources:
- [exchanges/binance/binance.go:26-31]()
- [exchanges/binance/binance_types.go:1-40]()

### Exchange Configuration and Setup

The Binance exchange is configured and initialized through two primary methods:

```mermaid
sequenceDiagram
    participant Engine as "GoCryptoTrader Engine"
    participant Binance as "Binance Exchange"
    participant Websocket as "Websocket Manager"
    
    Engine->>Binance: "SetDefaults()"
    Note over Binance: "Initialize default settings"
    Binance->>Binance: "Configure asset pairs"
    Binance->>Binance: "Set features & capabilities"
    Binance->>Binance: "Initialize requester"
    
    Engine->>Binance: "Setup(exch *config.Exchange)"
    Binance->>Binance: "Validate configuration"
    Binance->>Binance: "Setup defaults"
    Binance->>Websocket: "Setup websocket connection"
    Binance->>Websocket: "Setup orderbook manager"
```

1. **SetDefaults**: Initializes the exchange with default settings, feature flags, and API endpoints.
   - Sets exchange name and default properties
   - Configures asset pair formats for different markets
   - Defines supported features (REST and WebSocket capabilities)
   - Initializes the requester with rate limiting

2. **Setup**: Configures the exchange with user-provided settings and establishes connections.
   - Validates the configuration
   - Sets up the WebSocket connectivity
   - Initializes the orderbook manager

Sources:
- [exchanges/binance/binance_wrapper.go:62-202]()
- [exchanges/binance/binance_wrapper.go:204-244]()

### Supported Asset Types

The integration supports multiple asset types, each with its own API endpoints and behavior:

| Asset Type | Description | Configuration | API Base URL |
|------------|-------------|---------------|-------------|
| Spot | Standard spot trading | Default asset | `https://api.binance.com` |
| Margin | Margin trading | Requires specific settings | `https://api.binance.com` |
| USDT-Margined Futures | Futures contracts settled in USDT | Requires futures setup | `https://fapi.binance.com` |
| Coin-Margined Futures | Futures contracts settled in cryptocurrency | Requires futures setup | `https://dapi.binance.com` |

Sources:
- [exchanges/binance/binance.go:32-37]()
- [exchanges/binance/binance_wrapper.go:39-60]()

### REST API Implementation

The Binance integration implements REST API endpoints for all supported operations:

```mermaid
graph TD
    subgraph "REST API Endpoints"
        MarketData["Market Data\n- GetExchangeInfo()\n- GetOrderBook()\n- GetMostRecentTrades()\n- GetAggregatedTrades()"]
        Trading["Trading\n- NewOrder()\n- CancelExistingOrder()\n- QueryOrder()"]
        AccountData["Account Data\n- GetAccount()\n- GetMarginAccount()\n- UpdateAccountInfo()"]
        Futures["Futures\n- UExchangeInfo()\n- UFuturesOrderbook()\n- GetFuturesAccountInfo()"]
    end
    
    subgraph "HTTP Layer"
        Requester["Requester\n(with rate limiting)"]
        Auth["Authentication Handler"]
    end
    
    MarketData --> Requester
    Trading --> Auth --> Requester
    AccountData --> Auth --> Requester
    Futures --> Auth --> Requester
    
    Requester --> BinanceAPI["Binance API"]
```

Key components of the REST implementation:

1. **HTTP Request Handling**: Uses the `request` package with rate limiting
2. **Authentication**: Implements Binance's HMAC-SHA256 authentication for private endpoints
3. **Rate Limiting**: Implements Binance's various rate limit tiers
4. **Data Parsing**: Converts JSON responses to Go structs

Sources:
- [exchanges/binance/binance.go:111-179]()
- [exchanges/binance/binance_ufutures.go:70-86]()
- [exchanges/binance/binance_cfutures.go:79-148]()

### WebSocket Implementation

The WebSocket implementation provides real-time market data and account updates:

```mermaid
graph TB
    subgraph "WebSocket Components"
        WSConnect["WsConnect()"]
        WSReadData["wsReadData()"]
        WSHandleData["wsHandleData()"]
        SubscriptionMgmt["Subscription Management"]
    end
    
    subgraph "Data Handling"
        OrderbookBuffer["Orderbook Buffer"]
        ProcessUpdate["ProcessUpdate()"]
        DataHandler["Websocket.DataHandler"]
    end
    
    subgraph "Connection Management"
        PingHandler["Ping/Pong Handler"]
        AuthKeepAlive["KeepAuthKeyAlive()"]
    end
    
    WSConnect --> SubscriptionMgmt
    WSConnect --> WSReadData
    WSConnect --> PingHandler
    WSConnect --> AuthKeepAlive
    WSReadData --> WSHandleData
    WSHandleData --> OrderbookBuffer
    WSHandleData --> ProcessUpdate
    WSHandleData --> DataHandler
```

Key features of the WebSocket implementation:

1. **Connection Management**: Establishes and maintains WebSocket connections
2. **Authentication**: Manages authentication for private data streams
3. **Subscription System**: Handles channel subscriptions for different data feeds
4. **Data Processing**: Processes incoming messages and distributes to appropriate handlers
5. **Orderbook Management**: Special handling for orderbook updates with buffering and synchronization

Sources:
- [exchanges/binance/binance_websocket.go:52-104]()
- [exchanges/binance/binance_websocket.go:152-425]()
- [exchanges/binance/binance_websocket.go:558-614]()

### Market Data Handling

The integration provides extensive market data capabilities across all asset types:

1. **Orderbook**: Full and partial orderbook retrieval and updates
2. **Trades**: Recent and historical trade data
3. **Klines/Candles**: Price candle data with various intervals
4. **Tickers**: 24-hour price statistics
5. **Futures-specific Data**: Funding rates, mark prices, open interest

Sources:
- [exchanges/binance/binance_wrapper.go:515-570]()
- [exchanges/binance/binance.go:119-179]()
- [exchanges/binance/binance_ufutures.go:89-158]()

### Order Management

The order management system supports various order types across all asset classes:

```mermaid
graph TB
    subgraph "Order Operations"
        SubmitOrder["SubmitOrder()"]
        CancelOrder["CancelOrder()"]
        CancelAllOrders["CancelAllOrders()"]
        GetOrderInfo["GetOrderInfo()"]
    end
    
    subgraph "Asset Types"
        SpotOrders["Spot Orders"]
        MarginOrders["Margin Orders"]
        UFuturesOrders["USDT Futures Orders"]
        CFuturesOrders["Coin Futures Orders"]
    end
    
    subgraph "Order Types"
        Market["Market"]
        Limit["Limit"]
        StopLoss["Stop Loss"]
        TakeProfit["Take Profit"]
        TrailingStop["Trailing Stop"]
    end
    
    SubmitOrder --> SpotOrders
    SubmitOrder --> MarginOrders
    SubmitOrder --> UFuturesOrders
    SubmitOrder --> CFuturesOrders
    
    SpotOrders --- Market
    SpotOrders --- Limit
    MarginOrders --- Market
    MarginOrders --- Limit
    UFuturesOrders --- Market
    UFuturesOrders --- Limit
    UFuturesOrders --- StopLoss
    UFuturesOrders --- TakeProfit
    UFuturesOrders --- TrailingStop
    CFuturesOrders --- Market
    CFuturesOrders --- Limit
    CFuturesOrders --- StopLoss
    CFuturesOrders --- TakeProfit
    CFuturesOrders --- TrailingStop
```

The implementation supports:

1. **Order Types**: Market, limit, stop, take-profit orders
2. **Order Options**: Reduce-only, close position, time-in-force options
3. **Order Tracking**: Order status updates via WebSocket
4. **Order History**: Retrieving historical order information

Sources:
- [exchanges/binance/binance_wrapper.go:848-1019]()
- [exchanges/binance/binance_wrapper.go:1127-1177]()
- [exchanges/binance/binance_ufutures.go:392-606]()

### Account Management

The integration provides comprehensive account data access:

1. **Balance Information**: Retrieval of balances across all asset types
2. **Position Information**: Futures position details
3. **Account Settings**: Leverage, margin type, and other account-specific settings
4. **Income History**: Funding fees, realized PnL, and other income sources

Sources:
- [exchanges/binance/binance_wrapper.go:572-678]()
- [exchanges/binance/binance_ufutures.go:505-619]()
- [exchanges/binance/binance_cfutures.go:970-1186]()

## Configuration

To configure the Binance exchange in GoCryptoTrader, the following settings are required in the configuration file:

```json
{
  "name": "Binance",
  "enabled": true,
  "verbose": false,
  "httpTimeout": 15000000000,
  "httpUserAgent": "gct",
  "websocketResponseCheckTimeout": 300000000,
  "websocketResponseMaxLimit": 300000000,
  "websocketTrafficTimeout": 300000000,
  "websocketOrderbookBufferLimit": 5,
  "apiURL": "https://api.binance.com",
  "apiKey": "your-api-key",
  "apiSecret": "your-api-secret",
  "apiCredentialsValidator": {
    "requiresKey": true,
    "requiresSecret": true
  },
  "supportsAutoPairUpdates": true,
  "pairs": {
    "assetEnabled": true,
    "enabled": "BTC-USDT,ETH-USDT",
    "requestFormat": {
      "uppercase": true
    },
    "configFormat": {
      "delimiter": "-",
      "uppercase": true
    }
  }
}
```

Sources:
- [exchanges/binance/binance_wrapper.go:204-244]()

## Usage Examples

### Initializing Binance Exchange

```go
// Create new Binance instance
b := new(binance.Binance)

// Set defaults
b.SetDefaults()

// Setup with configuration
err := b.Setup(&config.ExchangeConfig{
    Name:                    "Binance",
    Enabled:                 true,
    APIKey:                  "your-api-key",
    APISecret:               "your-api-secret",
    Verbose:                 false,
    UseSandbox:              false,
    HTTPTimeout:             15 * time.Second,
    HTTPUserAgent:           "gct",
    WebsocketResponseMaxLimit: 300 * time.Millisecond,
})
```

### Fetching Market Data

```go
// Get orderbook for BTC-USDT pair
orderbook, err := b.UpdateOrderbook(
    context.Background(),
    currency.NewPair(currency.BTC, currency.USDT),
    asset.Spot,
)

// Get ticker information
ticker, err := b.UpdateTicker(
    context.Background(),
    currency.NewPair(currency.BTC, currency.USDT),
    asset.Spot,
)

// Get recent trades
trades, err := b.GetRecentTrades(
    context.Background(),
    currency.NewPair(currency.BTC, currency.USDT),
    asset.Spot,
)
```

### Placing and Managing Orders

```go
// Submit a market buy order
order := &order.Submit{
    Pair:      currency.NewPair(currency.BTC, currency.USDT),
    Side:      order.Buy,
    Type:      order.Market,
    Amount:    0.001,
    AssetType: asset.Spot,
}
result, err := b.SubmitOrder(context.Background(), order)

// Submit a limit sell order
limitOrder := &order.Submit{
    Pair:      currency.NewPair(currency.BTC, currency.USDT),
    Side:      order.Sell,
    Type:      order.Limit,
    Amount:    0.001,
    Price:     50000,
    AssetType: asset.Spot,
}
result, err := b.SubmitOrder(context.Background(), limitOrder)

// Cancel an order
cancelOrder := &order.Cancel{
    OrderID:   "123456",
    Pair:      currency.NewPair(currency.BTC, currency.USDT),
    AssetType: asset.Spot,
}
err := b.CancelOrder(context.Background(), cancelOrder)
```

Sources:
- [exchanges/binance/binance_wrapper.go:515-570]()
- [exchanges/binance/binance_wrapper.go:848-1019]()
- [exchanges/binance/binance_wrapper.go:1058-1126]()

## Advanced Features

### WebSocket Subscriptions

The Binance integration supports WebSocket subscriptions for real-time data:

```mermaid
graph TD
    subgraph "Subscription System"
        SubscriptionManager["Subscription Manager"]
        TemplateExpansion["Template Expansion"]
        WsConnect["WsConnect()"]
        Subscribe["Subscribe()"]
        Unsubscribe["Unsubscribe()"]
    end
    
    subgraph "Subscription Channels"
        Ticker["ticker@&lt;symbol&gt;"]
        Trades["trade@&lt;symbol&gt;"]
        Klines["kline_&lt;interval&gt;@&lt;symbol&gt;"]
        Orderbook["depth@&lt;symbol&gt;@&lt;interval&gt;"]
        UserData["User Data Stream"]
    end
    
    SubscriptionManager --> TemplateExpansion
    TemplateExpansion --> Subscribe
    Subscribe --> BinanceWS["Binance WebSocket API"]
    WsConnect --> BinanceWS
    Unsubscribe --> BinanceWS
    
    Ticker --> DataHandler["Data Handler"]
    Trades --> DataHandler
    Klines --> DataHandler
    Orderbook --> OrderbookBuffer["Orderbook Buffer"]
    UserData --> DataHandler
```

Supported WebSocket channels:

1. **Market data channels**:
   - Ticker updates
   - Trade execution data
   - Kline/candlestick updates
   - Orderbook updates

2. **User data channels** (requires authentication):
   - Account updates
   - Balance changes
   - Order updates

Sources:
- [exchanges/binance/binance_websocket.go:512-614]()
- [exchanges/binance/binance_wrapper.go:171-177]()

### Futures-Specific Features

The Binance integration supports advanced futures trading features:

1. **Leverage and Margin Type**:
   - Setting leverage level
   - Changing margin type (isolated/cross)

2. **Position Management**:
   - Position information
   - Modifying position margin
   - Auto-deleveraging (ADL) queue information

3. **Funding Rate Data**:
   - Current and historical funding rates
   - Predicted funding rates
   - Funding rate notifications

4. **Advanced Order Types**:
   - Trailing stop orders
   - Take profit and stop loss orders
   - Reduce-only orders

Sources:
- [exchanges/binance/binance_ufutures.go:523-606]()
- [exchanges/binance/binance_cfutures.go:807-969]()

## Troubleshooting

### Common Issues

1. **Rate Limiting**:
   - The Binance API has strict rate limits
   - Implement proper request pacing
   - Handle 429 status codes appropriately

2. **WebSocket Disconnections**:
   - Implement reconnection logic
   - Handle ping/pong messages correctly
   - Monitor connection health

3. **Order Placement Failures**:
   - Verify sufficient balance
   - Check order parameters against symbol limits
   - Ensure proper error handling

4. **Orderbook Synchronization**:
   - Initial sync must be handled correctly
   - Buffer updates during synchronization
   - Apply updates in the correct sequence

Sources:
- [exchanges/binance/binance_websocket.go:52-104]()
- [exchanges/binance/binance_wrapper.go:848-1019]()

## Conclusion

The Binance integration provides a comprehensive implementation of the Binance API within the GoCryptoTrader framework. It supports all major features of the exchange across multiple asset types and provides both REST and WebSocket connectivity.

For information about other exchange integrations, see [Exchange Integrations](#3) and for details on how the subscription system works, see [Subscription System](#3.1).

---

# Page: Huobi Integration

# Huobi Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exchanges/bitfinex/bitfinex_wrapper.go](exchanges/bitfinex/bitfinex_wrapper.go)
- [exchanges/bithumb/bithumb_wrapper.go](exchanges/bithumb/bithumb_wrapper.go)
- [exchanges/bitmex/bitmex_wrapper.go](exchanges/bitmex/bitmex_wrapper.go)
- [exchanges/bitstamp/bitstamp_wrapper.go](exchanges/bitstamp/bitstamp_wrapper.go)
- [exchanges/btcmarkets/btcmarkets_wrapper.go](exchanges/btcmarkets/btcmarkets_wrapper.go)
- [exchanges/coinbasepro/coinbasepro_wrapper.go](exchanges/coinbasepro/coinbasepro_wrapper.go)
- [exchanges/coinut/coinut_wrapper.go](exchanges/coinut/coinut_wrapper.go)
- [exchanges/gemini/gemini_wrapper.go](exchanges/gemini/gemini_wrapper.go)
- [exchanges/hitbtc/hitbtc_wrapper.go](exchanges/hitbtc/hitbtc_wrapper.go)
- [exchanges/huobi/huobi.go](exchanges/huobi/huobi.go)
- [exchanges/huobi/huobi_cfutures.go](exchanges/huobi/huobi_cfutures.go)
- [exchanges/huobi/huobi_futures.go](exchanges/huobi/huobi_futures.go)
- [exchanges/huobi/huobi_test.go](exchanges/huobi/huobi_test.go)
- [exchanges/huobi/huobi_types.go](exchanges/huobi/huobi_types.go)
- [exchanges/huobi/huobi_wrapper.go](exchanges/huobi/huobi_wrapper.go)
- [exchanges/kraken/kraken_wrapper.go](exchanges/kraken/kraken_wrapper.go)
- [exchanges/poloniex/poloniex_wrapper.go](exchanges/poloniex/poloniex_wrapper.go)

</details>



This document provides a detailed technical overview of the Huobi exchange integration within the GoCryptoTrader framework. It covers the architecture, components, supported features, and implementation details of the Huobi exchange wrapper. The integration enables trading on Huobi's spot markets, coin-margined futures, and futures contracts through a standardized interface.

For general information about exchange integrations, see [Exchange Integrations](#3) and for information about the subscription system used by exchanges, see [Subscription System](#3.1).

## Overview

The Huobi integration implements the standard exchange interfaces defined by GoCryptoTrader, providing access to Huobi's trading platforms including spot markets, futures, and coin-margined futures. The implementation supports both REST API and WebSocket connections for real-time data and trading operations.

```mermaid
graph TB
    subgraph "Huobi Integration"
        direction TB
        HUOBI["HUOBI Struct"]
        HuobiWrapper["Exchange Wrapper Implementation"]
        REST["REST API Implementation"]
        WS["WebSocket Implementation"]
        Types["Type Definitions"]
        Futures["Futures Trading"]
        CFutures["Coin-Margined Futures"]
    end
    
    HUOBI --> HuobiWrapper
    HUOBI --> REST
    HUOBI --> WS
    HUOBI --> Types
    HUOBI --> Futures
    HUOBI --> CFutures
    
    subgraph "GoCryptoTrader Framework"
        ExchangeInterface["Exchange Interface"]
        OrderManager["Order Management"]
        AccountManager["Account Management"]
        MarketDataManager["Market Data"]
    end
    
    HuobiWrapper --> ExchangeInterface
    HuobiWrapper --> OrderManager
    HuobiWrapper --> AccountManager
    HuobiWrapper --> MarketDataManager
```

Sources: [exchanges/huobi/huobi_wrapper.go:36-173](). [exchanges/huobi/huobi.go:1-34](), [exchanges/huobi/huobi_futures.go:1-26](), [exchanges/huobi/huobi_cfutures.go:1-17]()

## Supported Features

The Huobi integration supports a comprehensive set of trading and market data features across multiple asset types:

| Feature Category | Supported Capabilities |
|-----------------|------------------------|
| REST API | Ticker fetching, Kline data, Trades, Orderbooks, Account info, Order management |
| WebSocket | Orderbook updates, Kline data, Trades, Account info, Authentication |
| Asset Types | Spot, Futures, Coin-Margined Futures |
| Order Types | Limit, Market, Stop, Post-Only |
| Account Functions | Balance retrieval, Position information, Transfer between sub-accounts |
| Market Data | Real-time tickers, Historical klines, Order book depth, Trading history |
| Special Features | Funding rates, Open interest data, Tiered adjustment factors |

Sources: [exchanges/huobi/huobi_wrapper.go:66-149]()

## Exchange Configuration

The Huobi integration is initialized and configured through the `SetDefaults()` and `Setup()` methods. These methods establish the connection parameters, capabilities, and behavior of the exchange integration.

```mermaid
sequenceDiagram
    participant Engine as "GoCryptoTrader Engine"
    participant HUOBI as "HUOBI Struct"
    participant REST as "REST Requester"
    participant WS as "Websocket Manager"
    
    Engine->>HUOBI: SetDefaults()
    activate HUOBI
    HUOBI->>HUOBI: Configure asset pairs
    HUOBI->>HUOBI: Set exchange features
    HUOBI->>REST: Initialize REST Requester
    HUOBI->>HUOBI: Set API endpoints
    HUOBI->>WS: Initialize Websocket Manager
    deactivate HUOBI
    
    Engine->>HUOBI: Setup(exchangeConfig)
    activate HUOBI
    HUOBI->>HUOBI: Validate config
    HUOBI->>HUOBI: Apply configuration settings
    HUOBI->>WS: Setup WebSocket connection
    HUOBI->>WS: Configure public connection
    HUOBI->>WS: Configure authenticated connection
    deactivate HUOBI
    
    Engine->>HUOBI: Bootstrap()
    Note over HUOBI: Load contract expiry codes for futures if needed
```

Sources: [exchanges/huobi/huobi_wrapper.go:36-184](), [exchanges/huobi/huobi_wrapper.go:175-235]()

## Asset Types and Trading Pairs

The Huobi integration supports multiple asset types with specific formatting requirements for each:

| Asset Type | Description | Format Example |
|------------|-------------|----------------|
| Spot | Standard spot trading | BTC-USDT |
| Coin-Margined Futures | Perpetual contracts using crypto as margin | BTC-USD |
| Futures | Dated futures contracts | BTC-CW (current week), BTC-NW (next week), BTC-CQ (current quarter) |

The integration fetches available trading pairs through the `FetchTradablePairs()` method, which calls different Huobi API endpoints depending on the asset type:

```mermaid
flowchart TD
    Start["FetchTradablePairs()"]
    CheckAsset{"Check Asset Type"}
    SpotAPI["Get Spot Symbols"]
    SwapAPI["Get Swap Markets"]
    FuturesAPI["Get Futures Contract Info"]
    ProcessPairs["Process and Format Pairs"]
    ReturnPairs["Return Currency Pairs"]
    
    Start --> CheckAsset
    CheckAsset -->|Spot| SpotAPI
    CheckAsset -->|Coin-Margined Futures| SwapAPI
    CheckAsset -->|Futures| FuturesAPI
    SpotAPI --> ProcessPairs
    SwapAPI --> ProcessPairs
    FuturesAPI --> ProcessPairs
    ProcessPairs --> ReturnPairs
```

Sources: [exchanges/huobi/huobi_wrapper.go:238-314]()

## API Integration Architecture

### REST API Implementation

The Huobi integration uses a structured approach to communicate with different Huobi API endpoints:

```mermaid
graph TB
    subgraph "REST API Integration"
        direction TB
        HuobiWrapper["Huobi Wrapper"]
        Requester["HTTP Requester"]
        Endpoints["API Endpoints"]
        
        subgraph "Endpoint Categories"
            SpotEndpoints["Spot Endpoints"]
            FuturesEndpoints["Futures Endpoints"]
            SwapEndpoints["Swap Endpoints"]
            AuthEndpoints["Authenticated Endpoints"]
        end
        
        HuobiWrapper --> Requester
        Requester --> Endpoints
        Endpoints --> SpotEndpoints
        Endpoints --> FuturesEndpoints
        Endpoints --> SwapEndpoints
        Endpoints --> AuthEndpoints
    end
    
    subgraph "Data Processing"
        Marshaling["JSON Marshaling/Unmarshaling"]
        TypeConversion["Type Conversion"]
        ErrorHandling["Error Handling"]
    end
    
    Requester --> Marshaling
    Marshaling --> TypeConversion
    TypeConversion --> ErrorHandling
    ErrorHandling --> HuobiWrapper
```

Sources: [exchanges/huobi/huobi.go:24-97](), [exchanges/huobi/huobi_futures.go:26-80](), [exchanges/huobi/huobi_cfutures.go:18-53]()

### WebSocket Implementation

The Huobi WebSocket integration supports real-time data streams and authenticated operations:

```mermaid
graph TB
    subgraph "WebSocket Integration"
        direction TB
        WSManager["Websocket Manager"]
        Connection["WS Connection"]
        Subscription["Subscription Handler"]
        MessageProcessor["Message Processor"]
        
        WSManager --> Connection
        Connection --> Subscription
        Connection --> MessageProcessor
        
        subgraph "Channels"
            MarketData["Market Data Channel"]
            Orderbook["Orderbook Channel"]
            Trades["Trades Channel"]
            Klines["Klines Channel"]
            Auth["Authenticated Channel"]
        end
        
        MessageProcessor --> MarketData
        MessageProcessor --> Orderbook
        MessageProcessor --> Trades
        MessageProcessor --> Klines
        MessageProcessor --> Auth
    end
    
    subgraph "Data Handlers"
        TickerHandler["Ticker Handler"]
        OrderbookHandler["Orderbook Handler"]
        TradeHandler["Trade Handler"]
        KlineHandler["Kline Handler"]
        AccountHandler["Account Handler"]
        OrderHandler["Order Handler"]
    end
    
    MarketData --> TickerHandler
    Orderbook --> OrderbookHandler
    Trades --> TradeHandler
    Klines --> KlineHandler
    Auth --> AccountHandler
    Auth --> OrderHandler
```

Sources: [exchanges/huobi/huobi_wrapper.go:159-172](), [exchanges/huobi/huobi_wrapper.go:185-235]()

## Key Components

### HUOBI Struct

The `HUOBI` struct is the main component implementing the exchange interfaces:

```mermaid
classDiagram
    class HUOBI {
        +SetDefaults()
        +Setup(config)
        +Bootstrap(ctx)
        +UpdateTradablePairs(ctx, force)
        +UpdateTicker(ctx, pair, asset)
        +UpdateOrderbook(ctx, pair, asset)
        +UpdateAccountInfo(ctx, asset)
        +FetchTradablePairs(ctx, asset)
        +SubmitOrder(ctx, order)
        +CancelOrder(ctx, order)
        +CancelAllOrders(ctx, order)
        +GetOrderInfo(ctx, orderID, pair, asset)
        +GetRecentTrades(ctx, pair, asset)
    }
    
    class exchange~Interface~ {
        <<interface>>
        +SetDefaults()
        +Setup(config)
        +Start(wg)
        +GetName()
        +IsEnabled()
        +GetTickerPrice(ctx, pair, asset)
        +UpdateTicker(ctx, pair, asset)
        +UpdateOrderbook(ctx, pair, asset)
        +UpdateAccountInfo(ctx, asset)
        +SubmitOrder(ctx, order)
        +CancelOrder(ctx, order)
    }
    
    exchange~Interface~ <|-- HUOBI
```

Sources: [exchanges/huobi/huobi_wrapper.go:36-1303]()

### Trading Operations

The Huobi integration supports a variety of order types and trading operations:

```mermaid
flowchart TD
    SubmitOrder["SubmitOrder()"]
    ValidateOrder["Validate Order Parameters"]
    AssetCheck{"Check Asset Type"}
    SpotOrder["Process Spot Order"]
    FuturesOrder["Process Futures Order"]
    CoinMarginedOrder["Process Coin-Margined Order"]
    SendToAPI["Send to API"]
    ProcessResponse["Process Response"]
    ReturnResult["Return Order Result"]
    
    SubmitOrder --> ValidateOrder
    ValidateOrder --> AssetCheck
    AssetCheck -->|Spot| SpotOrder
    AssetCheck -->|Futures| FuturesOrder
    AssetCheck -->|Coin-Margined| CoinMarginedOrder
    SpotOrder --> SendToAPI
    FuturesOrder --> SendToAPI
    CoinMarginedOrder --> SendToAPI
    SendToAPI --> ProcessResponse
    ProcessResponse --> ReturnResult
```

Sources: [exchanges/huobi/huobi_wrapper.go:950-1079](), [exchanges/huobi/huobi_wrapper.go:1080-1141]()

### Market Data Operations

The integration retrieves and processes various types of market data:

```mermaid
graph TB
    subgraph "Market Data Operations"
        UpdateTicker["UpdateTicker()"]
        UpdateOrderbook["UpdateOrderbook()"]
        GetRecentTrades["GetRecentTrades()"]
        GetHistoricalKlines["GetHistoricalKlines()"]
        
        UpdateTicker --> FetchTickerData
        UpdateOrderbook --> FetchOrderbookData
        GetRecentTrades --> FetchTradeData
        GetHistoricalKlines --> FetchKlineData
        
        FetchTickerData --> ProcessTicker
        FetchOrderbookData --> ProcessOrderbook
        FetchTradeData --> ProcessTrades
        FetchKlineData --> ProcessKlines
    end
    
    subgraph "Asset-Specific Handling"
        SpotData["Process Spot Data"]
        FuturesData["Process Futures Data"]
        SwapData["Process Swap Data"]
    end
    
    ProcessTicker --> SpotData
    ProcessTicker --> FuturesData
    ProcessTicker --> SwapData
    
    ProcessOrderbook --> SpotData
    ProcessOrderbook --> FuturesData
    ProcessOrderbook --> SwapData
    
    ProcessTrades --> SpotData
    ProcessTrades --> FuturesData
    ProcessTrades --> SwapData
```

Sources: [exchanges/huobi/huobi_wrapper.go:333-547]()

## Account Management

The Huobi integration provides comprehensive account management functionality:

```mermaid
graph TB
    subgraph "Account Management"
        UpdateAccountInfo["UpdateAccountInfo()"]
        GetAccountID["GetAccountID()"]
        GetWithdrawalsHistory["GetWithdrawalsHistory()"]
        
        subgraph "Asset-Specific Account Operations"
            SpotAccount["Spot Account Operations"]
            FuturesAccount["Futures Account Operations"]
            SwapAccount["Swap Account Operations"]
        end
        
        UpdateAccountInfo --> CheckAssetType
        CheckAssetType -->|Spot| SpotAccount
        CheckAssetType -->|Futures| FuturesAccount
        CheckAssetType -->|Coin-Margined| SwapAccount
        
        GetAccountID --> UpdateAccountInfo
        UpdateAccountInfo --> ProcessAccountInfo
    end
```

Sources: [exchanges/huobi/huobi_wrapper.go:643-812]()

## Futures Trading

The Huobi integration supports both standard futures and coin-margined futures (swap) trading:

### Futures Contracts

```mermaid
graph TB
    subgraph "Futures Trading Features"
        ContractInfo["Contract Information"]
        FundingRates["Funding Rates"]
        OpenInterest["Open Interest Data"]
        PositionManagement["Position Management"]
        RiskManagement["Risk Management"]
        
        ContractInfo --> GetContractInfo
        FundingRates --> GetFundingRate
        OpenInterest --> GetOpenInterest
        PositionManagement --> GetPositions
        PositionManagement --> ModifyPosition
        RiskManagement --> AdjustLeverage
        RiskManagement --> SetPositionMode
    end
    
    subgraph "Contract Types"
        ThisWeek["This Week Contracts"]
        NextWeek["Next Week Contracts"]
        Quarter["Quarterly Contracts"]
        Perpetual["Perpetual Contracts"]
    end
    
    GetContractInfo --> ThisWeek
    GetContractInfo --> NextWeek
    GetContractInfo --> Quarter
    GetContractInfo --> Perpetual
```

### Coin-Margined Futures (Swap)

```mermaid
graph TB
    subgraph "Coin-Margined Futures"
        SwapMarkets["Swap Markets"]
        SwapFunding["Funding Information"]
        SwapPositions["Position Management"]
        SwapAccountInfo["Account Information"]
        SwapOrderManagement["Order Management"]
        
        SwapMarkets --> GetSwapMarkets
        SwapFunding --> GetSwapFundingRate
        SwapPositions --> GetSwapPositions
        SwapAccountInfo --> GetSwapAccountInfo
        SwapOrderManagement --> PlaceSwapOrders
        SwapOrderManagement --> CancelSwapOrders
    end
```

Sources: [exchanges/huobi/huobi_futures.go:26-77](), [exchanges/huobi/huobi_cfutures.go:18-53](), [exchanges/huobi/huobi_wrapper.go:1139-1251]()

## Type System and Data Handling

The Huobi integration defines numerous data structures to handle the exchange API responses:

```mermaid
graph TB
    subgraph "Type System"
        BaseTypes["Basic Type Definitions"]
        RequestTypes["Request Structures"]
        ResponseTypes["Response Structures"]
        ConversionUtils["Type Conversion Utilities"]
    end
    
    subgraph "Asset-Specific Types"
        SpotTypes["Spot Trading Types"]
        FuturesTypes["Futures Trading Types"]
        SwapTypes["Swap Trading Types"]
    end
    
    BaseTypes --> SpotTypes
    BaseTypes --> FuturesTypes
    BaseTypes --> SwapTypes
    
    RequestTypes --> REST["REST API Requests"]
    ResponseTypes --> REST["REST API Responses"]
    RequestTypes --> WS["WebSocket Messages"]
    ResponseTypes --> WS["WebSocket Messages"]
    
    REST --> ConversionUtils
    WS --> ConversionUtils
    ConversionUtils --> "GoCryptoTrader Standard Types"
```

Sources: [exchanges/huobi/huobi_types.go:1-66]()

## Error Handling and Validation

The integration includes comprehensive error handling and validation:

```mermaid
graph TB
    Request["API Request"]
    Response["API Response"]
    ErrorCheck["Check for API Errors"]
    ValidationCheck["Validate Data"]
    ProcessResponse["Process Response"]
    ReturnError["Return Error"]
    ReturnData["Return Processed Data"]
    
    Request --> Response
    Response --> ErrorCheck
    ErrorCheck -->|Error| ReturnError
    ErrorCheck -->|No Error| ValidationCheck
    ValidationCheck -->|Invalid| ReturnError
    ValidationCheck -->|Valid| ProcessResponse
    ProcessResponse --> ReturnData
```

Sources: [exchanges/huobi/huobi.go:207-230](), [exchanges/huobi/huobi_wrapper.go:1051-1079]()

## Integration with GoCryptoTrader Framework

The Huobi integration interacts with several core components of the GoCryptoTrader framework:

```mermaid
graph TB
    subgraph "Huobi Integration"
        HUOBI["HUOBI Exchange Implementation"]
    end
    
    subgraph "GoCryptoTrader Core"
        Engine["Engine"]
        OrderManager["Order Manager"]
        PortfolioManager["Portfolio Manager"]
        CurrencyPairs["Currency Pairs"]
        ExchangeManager["Exchange Manager"]
    end
    
    HUOBI -->|Updates| CurrencyPairs
    HUOBI -->|Submits| OrderManager
    HUOBI -->|Updates| PortfolioManager
    ExchangeManager -->|Manages| HUOBI
    Engine -->|Coordinates| ExchangeManager
```

Sources: [exchanges/huobi/huobi_wrapper.go:315-332](), [exchanges/huobi/huobi_wrapper.go:950-1137]()

## Conclusion

The Huobi integration is a comprehensive implementation that provides access to Huobi's trading platforms through the standardized GoCryptoTrader interface. It supports multiple asset types, real-time data via WebSocket, and a wide range of trading operations. The modular design allows for easy maintenance and extension as Huobi's API evolves.

Key features of the integration include:
- Support for spot, futures, and coin-margined futures trading
- Real-time market data via WebSocket
- Comprehensive order management capabilities
- Account balance and position tracking
- Funding rate and open interest data for derivatives

The integration follows the standard patterns established by GoCryptoTrader, making it consistent with other exchange implementations in the framework.

---

# Page: Other Exchange Integrations

# Other Exchange Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exchanges/bitstamp/bitstamp.go](exchanges/bitstamp/bitstamp.go)
- [exchanges/btcmarkets/btcmarkets.go](exchanges/btcmarkets/btcmarkets.go)
- [exchanges/btse/btse.go](exchanges/btse/btse.go)
- [exchanges/btse/btse_test.go](exchanges/btse/btse_test.go)
- [exchanges/btse/btse_types.go](exchanges/btse/btse_types.go)
- [exchanges/btse/btse_websocket.go](exchanges/btse/btse_websocket.go)
- [exchanges/btse/btse_wrapper.go](exchanges/btse/btse_wrapper.go)
- [exchanges/btse/testdata/wsAllTrades.json](exchanges/btse/testdata/wsAllTrades.json)
- [exchanges/coinut/coinut.go](exchanges/coinut/coinut.go)
- [exchanges/coinut/coinut_test.go](exchanges/coinut/coinut_test.go)
- [exchanges/gemini/gemini.go](exchanges/gemini/gemini.go)
- [exchanges/gemini/gemini_test.go](exchanges/gemini/gemini_test.go)
- [exchanges/gemini/gemini_types.go](exchanges/gemini/gemini_types.go)
- [exchanges/okx/okx.go](exchanges/okx/okx.go)
- [exchanges/okx/okx_test.go](exchanges/okx/okx_test.go)
- [exchanges/okx/okx_type_convert.go](exchanges/okx/okx_type_convert.go)
- [exchanges/okx/okx_types.go](exchanges/okx/okx_types.go)
- [exchanges/okx/okx_websocket.go](exchanges/okx/okx_websocket.go)
- [exchanges/okx/okx_wrapper.go](exchanges/okx/okx_wrapper.go)
- [exchanges/okx/ratelimit.go](exchanges/okx/ratelimit.go)
- [exchanges/poloniex/poloniex.go](exchanges/poloniex/poloniex.go)
- [exchanges/poloniex/poloniex_test.go](exchanges/poloniex/poloniex_test.go)
- [exchanges/poloniex/poloniex_types.go](exchanges/poloniex/poloniex_types.go)
- [exchanges/sharedtestvalues/sharedtestvalues.go](exchanges/sharedtestvalues/sharedtestvalues.go)
- [testdata/http_mock/gemini/gemini.json](testdata/http_mock/gemini/gemini.json)
- [testdata/http_mock/poloniex/poloniex.json](testdata/http_mock/poloniex/poloniex.json)

</details>



This page provides a technical overview of how GoCryptoTrader integrates with various cryptocurrency exchanges outside of the major implementations that have their own dedicated pages. While Binance and Huobi integrations are covered in [Binance Integration](#3.4) and [Huobi Integration](#3.5) respectively, this page explores the architecture, implementation patterns, and specific details of other exchange integrations such as OKX, BTSE, Gemini, Poloniex, BTCMarkets, and more.

## Exchange Integration Architecture

GoCryptoTrader uses a consistent architectural pattern for all exchange integrations. Each exchange follows a similar structure, implementing a common interface that allows the rest of the system to interact with any exchange in a uniform way.

```mermaid
graph TB
    subgraph "Core GoCryptoTrader System"
        Engine["Engine"]
        ExchangeManager["ExchangeManager"]
    end
    
    subgraph "Exchange Integration Layer"
        ExchangeBase["exchange.Base"]
        ExchangeInterface["Exchange Interface"]
    end
    
    subgraph "Exchange Implementations"
        OKX["OKX Exchange"]
        BTSE["BTSE Exchange"]
        Gemini["Gemini Exchange"]
        Poloniex["Poloniex Exchange"]
        BTCMarkets["BTCMarkets Exchange"]
        Coinut["Coinut Exchange"]
        Bitstamp["Bitstamp Exchange"]
        Others["Other Exchanges..."]
    end
    
    Engine --> ExchangeManager
    ExchangeManager --> ExchangeInterface
    ExchangeInterface --> ExchangeBase
    
    ExchangeBase --> OKX
    ExchangeBase --> BTSE
    ExchangeBase --> Gemini
    ExchangeBase --> Poloniex
    ExchangeBase --> BTCMarkets
    ExchangeBase --> Coinut
    ExchangeBase --> Bitstamp
    ExchangeBase --> Others
```

Sources:
- [exchanges/okx/okx_wrapper.go:43-192]()
- [exchanges/btse/btse_wrapper.go:41-151]()
- [exchanges/gemini/gemini.go:31-57]()
- [exchanges/poloniex/poloniex.go:64-65]()

## Common Exchange Structure

Each exchange package follows a consistent file structure. The key components of each exchange implementation typically include:

```mermaid
graph TB
    subgraph "Exchange Package Structure"
        direction TB
        Wrapper["exchange_wrapper.go<br>(Implements Exchange Interface)"]
        Main["exchange.go<br>(API Methods)"]
        Types["exchange_types.go<br>(API Response Structures)"]
        WS["exchange_websocket.go<br>(WebSocket Client)"]
        Test["exchange_test.go<br>(Unit Tests)"]
        TypeConvert["exchange_type_convert.go<br>(Optional Type Conversions)"]
    end
    
    Wrapper --> Main
    Wrapper --> WS
    Main --> Types
    WS --> Types
    Main --> TypeConvert
```

Sources:
- [exchanges/okx/okx_wrapper.go]()
- [exchanges/okx/okx.go]()
- [exchanges/okx/okx_types.go]()
- [exchanges/okx/okx_websocket.go]()
- [exchanges/okx/okx_test.go]()
- [exchanges/okx/okx_type_convert.go]()

## Exchange Interface Requirements

All exchange implementations must satisfy the common Exchange interface. The interface requires implementing numerous methods to handle market data, trading operations, and account information.

| Category | Required Methods |
|----------|-----------------|
| Initialization | SetDefaults(), Setup() |
| Market Data | UpdateTicker(), UpdateOrderbook(), GetRecentTrades(), GetHistoricTrades() |
| Account Info | UpdateAccountInfo(), GetAccountFundingHistory(), GetWithdrawalsHistory() |
| Order Management | SubmitOrder(), CancelOrder(), GetOrderInfo(), ModifyOrder(), GetActiveOrders() |
| Trading Pairs | FetchTradablePairs(), UpdateTradablePairs(), UpdateOrderExecutionLimits() |
| Websocket | WsConnect(), Subscribe(), Unsubscribe(), GetSubscriptions() |

Sources:
- [exchanges/okx/okx_wrapper.go:43-193]()
- [exchanges/okx/okx_wrapper.go:384-520]()
- [exchanges/okx/okx_wrapper.go:627-666]()
- [exchanges/okx/okx_wrapper.go:859-1089]()

## OKX Exchange Integration

OKX is one of the most comprehensive exchange implementations in GoCryptoTrader, supporting spot, margin, futures, perpetual swaps, options, and spreads.

```mermaid
graph TB
    subgraph "OKX Exchange Structure"
        OkxWrapper["okx_wrapper.go<br>(Main Integration)"]
        OkxBase["exchange.Base<br>(Inherited Functionality)"]
        OkxResponseMultiplexer["WsResponseMultiplexer<br>(WebSocket Response Handling)"]
        OkxInstrumentMap["instrumentsInfoMap<br>(Market Data Cache)"]
    end
    
    subgraph "API Endpoints"
        RestAPI["REST API"]
        WebsocketPublic["WebSocket Public API"]
        WebsocketPrivate["WebSocket Private API"]
    end
    
    subgraph "Asset Types"
        Spot["Spot Trading"]
        Margin["Margin Trading"]
        Futures["Futures Trading"]
        PerpetualSwap["Perpetual Swaps"] 
        Options["Options Trading"]
        Spread["Spread Trading"]
    end
    
    OkxWrapper --> OkxBase
    OkxWrapper --> OkxResponseMultiplexer
    OkxWrapper --> OkxInstrumentMap
    
    OkxWrapper --> RestAPI
    OkxWrapper --> WebsocketPublic
    OkxWrapper --> WebsocketPrivate
    
    OkxWrapper --> Spot
    OkxWrapper --> Margin
    OkxWrapper --> Futures
    OkxWrapper --> PerpetualSwap
    OkxWrapper --> Options
    OkxWrapper --> Spread
```

### OKX Implementation Highlights

- Supports multiple asset types: spot, margin, futures, perpetual swaps, options, and spreads
- Advanced websocket implementation with public and private channels
- WebSocket response multiplexer for handling concurrent requests
- Comprehensive order management with support for various order types
- Support for funding rates and futures trading

Sources:
- [exchanges/okx/okx_wrapper.go:31-44]()
- [exchanges/okx/okx_wrapper.go:67-163]()
- [exchanges/okx/okx.go:31-44]()
- [exchanges/okx/okx_websocket.go:32-249]()
- [exchanges/okx/okx_test.go:50-104]()

## BTSE Exchange Integration

BTSE provides a relatively streamlined implementation with support for both spot and futures trading.

```mermaid
graph TB
    subgraph "BTSE Exchange Structure"
        BTSEWrapper["btse_wrapper.go<br>(Main Integration)"]
        BTSEBase["exchange.Base<br>(Inherited Functionality)"]
    end
    
    subgraph "API Endpoints"
        BTSERestAPI["REST API"]
        BTSEWebsocket["WebSocket API"]
    end
    
    subgraph "Asset Types"
        BTSESpot["Spot Trading"]
        BTSEFutures["Futures Trading"]
    end
    
    BTSEWrapper --> BTSEBase
    BTSEWrapper --> BTSERestAPI
    BTSEWrapper --> BTSEWebsocket
    BTSEWrapper --> BTSESpot
    BTSEWrapper --> BTSEFutures
```

### BTSE Implementation Highlights

- Supports both spot and futures trading
- Websocket implementation for real-time data
- REST API for order management and market data
- Funding rate history for futures contracts

Sources:
- [exchanges/btse/btse_wrapper.go:40-151]()
- [exchanges/btse/btse_wrapper.go:193-226]()
- [exchanges/btse/btse_websocket.go:27-80]()
- [exchanges/btse/btse_test.go:41-65]()

## Common Exchange Implementation Pattern

The following diagram illustrates the typical flow of a method implementation in the exchange wrappers:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Wrapper as "Exchange Wrapper"
    participant REST as "REST API Client"
    participant WS as "WebSocket Client"
    participant ExchAPI as "Exchange API"
    
    Client->>Wrapper: Call Method (e.g., UpdateTicker)
    Note over Wrapper: Validate Request
    
    alt WebSocket Available
        Wrapper->>WS: Request Data
        WS->>ExchAPI: WebSocket Request
        ExchAPI-->>WS: WebSocket Response
        WS-->>Wrapper: Processed Data
    else REST Fallback
        Wrapper->>REST: SendHTTPRequest
        REST->>ExchAPI: HTTP Request
        ExchAPI-->>REST: HTTP Response
        REST-->>Wrapper: Parsed Response
    end
    
    Note over Wrapper: Transform to Common Format
    Wrapper-->>Client: Standardized Response
```

Sources:
- [exchanges/okx/okx_wrapper.go:384-428]()
- [exchanges/btse/btse_wrapper.go:262-296]()
- [exchanges/okx/okx_websocket.go:284-366]()

## Other Exchange Implementations

### Gemini

Gemini provides a relatively straightforward API implementation with support for REST API endpoints and websocket connections.

Key features:
- Order placement and management
- Market data retrieval
- Trading history
- Account balances and transactions

Sources:
- [exchanges/gemini/gemini.go:31-57]()
- [exchanges/gemini/gemini.go:62-137]()
- [exchanges/gemini/gemini.go:175-271]()

### Poloniex

Poloniex is one of the older exchange implementations, supporting trading, order management, and lending operations.

Key features:
- Extended API functionality including margin trading
- Lending features for peer-to-peer lending
- Comprehensive market data endpoints
- Order management

Sources:
- [exchanges/poloniex/poloniex.go:64-65]()
- [exchanges/poloniex/poloniex.go:71-157]()
- [exchanges/poloniex/poloniex_types.go:11-40]()

### BTCMarkets, Coinut, and Bitstamp

These exchanges follow the same implementation pattern but with their own specific API endpoints and features:

- **BTCMarkets**: Australian exchange with spot trading functionality
- **Coinut**: Smaller exchange with options trading support
- **Bitstamp**: One of the oldest Bitcoin exchanges with straightforward API

Sources:
- [exchanges/btcmarkets/btcmarkets.go:100-144]()
- [exchanges/coinut/coinut.go:50-54]()
- [exchanges/bitstamp/bitstamp.go:62-69]()

## Exchange Data Flow

The following diagram illustrates how data flows through the exchange implementations in GoCryptoTrader:

```mermaid
graph TB
    subgraph "Client Applications"
        CLI["Command Line Interface"]
        WebUI["Web UI"]
        API["gRPC API"]
    end
    
    subgraph "GoCryptoTrader Core"
        Engine["Engine"]
        ExchangeManager["Exchange Manager"]
        OrderManager["Order Manager"]
        PortfolioManager["Portfolio Manager"]
    end
    
    subgraph "Exchange Integration Layer"
        ExchangeWrapper["Exchange Wrapper"]
        ExchangeBase["Exchange Base"]
        WSManager["WebSocket Manager"]
        RestClient["REST Client"]
    end
    
    subgraph "Exchange APIs"
        RestAPI["Exchange REST API"]
        WebsocketAPI["Exchange WebSocket API"]
    end
    
    CLI --> API
    WebUI --> API
    API --> Engine
    
    Engine --> ExchangeManager
    Engine --> OrderManager
    Engine --> PortfolioManager
    
    ExchangeManager --> ExchangeWrapper
    ExchangeWrapper --> ExchangeBase
    ExchangeWrapper --> WSManager
    ExchangeWrapper --> RestClient
    
    WSManager --> WebsocketAPI
    RestClient --> RestAPI
    
    WebsocketAPI --> WSManager
    RestAPI --> RestClient
```

Sources:
- [exchanges/okx/okx_wrapper.go:43-192]()
- [exchanges/okx/okx_websocket.go:251-366]()
- [exchanges/btse/btse_wrapper.go:41-151]()

## Exchange Initialization Process

The following diagram shows how exchange integrations are initialized in the GoCryptoTrader system:

```mermaid
sequenceDiagram
    participant Engine as "GoCryptoTrader Engine"
    participant ExchMgr as "Exchange Manager"
    participant Exch as "Exchange Implementation"
    participant Config as "Configuration"
    participant API as "Exchange API"
    
    Engine->>ExchMgr: Initialize Exchanges
    ExchMgr->>Exch: New Exchange()
    Exch->>Exch: SetDefaults()
    Note over Exch: Initialize structures<br>Set API endpoints<br>Configure features
    
    ExchMgr->>Exch: Setup(config)
    Exch->>Config: Load Configuration
    Exch->>Exch: Setup HTTP Requester
    Exch->>Exch: Setup WebSocket
    
    alt Authentication Enabled
        Exch->>Exch: Setup Credentials
    end
    
    Exch->>API: Connect & Fetch Initial Data
    Exch->>Exch: UpdateTradablePairs()
    Exch->>ExchMgr: Ready
```

Sources:
- [exchanges/okx/okx_wrapper.go:43-192]()
- [exchanges/okx/okx_wrapper.go:194-247]()
- [exchanges/btse/btse_wrapper.go:153-191]()

## Best Practices for Using Multiple Exchange Integrations

When working with multiple exchange integrations in GoCryptoTrader:

1. **Use the Exchange Interface**: Interact with exchanges through the standard interface methods rather than using exchange-specific code.

2. **Handle Exchange-Specific Features Carefully**: Some exchanges offer unique features not available across all implementations.

3. **Respect Rate Limits**: Each exchange has its own rate limiting, which is handled automatically by the request rate limiter.

4. **Properly Handle Authentication**: Authentication requirements vary across exchanges.

5. **Use WebSocket When Available**: Most exchanges support WebSocket for real-time data, which is preferred over REST API polling.

6. **Consider Asset Type Support**: Not all exchanges support all asset types (spot, futures, options, etc.).

Sources:
- [exchanges/okx/okx_wrapper.go:43-192]()
- [exchanges/btse/btse_wrapper.go:41-151]()
- [exchanges/okx/okx.go:31-44]()

## Implementing a New Exchange

While this page doesn't cover implementation details, the general process for adding a new exchange follows these steps:

1. Create a new package under `exchanges/`
2. Implement the required struct and methods defined by the Exchange interface
3. Define exchange-specific types and API endpoints
4. Implement REST API client functionality
5. Implement WebSocket client if supported
6. Add comprehensive tests

For detailed implementation guidance, refer to the existing exchange implementations as examples.

Sources:
- [exchanges/okx/okx_wrapper.go:43-192]()
- [exchanges/btse/btse_wrapper.go:41-151]()
- [exchanges/gemini/gemini.go:31-57]()

## Conclusion

GoCryptoTrader provides a robust framework for integrating with various cryptocurrency exchanges. Each exchange implementation follows a consistent pattern, implementing a common interface while handling the unique aspects of each exchange's API. This approach allows the system to work with multiple exchanges in a unified way while still supporting exchange-specific features.

The exchange integrations covered in this page (OKX, BTSE, Gemini, Poloniex, and others) demonstrate the flexibility of the GoCryptoTrader architecture in supporting diverse exchange APIs and features.

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/gctcli/commands.go](cmd/gctcli/commands.go)
- [cmd/gctcli/main.go](cmd/gctcli/main.go)
- [engine/rpcserver.go](engine/rpcserver.go)
- [engine/rpcserver_test.go](engine/rpcserver_test.go)
- [gctrpc/rpc.pb.go](gctrpc/rpc.pb.go)
- [gctrpc/rpc.pb.gw.go](gctrpc/rpc.pb.gw.go)
- [gctrpc/rpc.proto](gctrpc/rpc.proto)
- [gctrpc/rpc.swagger.json](gctrpc/rpc.swagger.json)
- [gctrpc/rpc_grpc.pb.go](gctrpc/rpc_grpc.pb.go)
- [web/README.md](web/README.md)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/app/app-routing.module.ts](web/src/app/app-routing.module.ts)
- [web/src/app/app.component.html](web/src/app/app.component.html)
- [web/src/app/app.component.scss](web/src/app/app.component.scss)
- [web/src/app/app.module.ts](web/src/app/app.module.ts)
- [web/src/app/pages/dashboard/dashboard.component.html](web/src/app/pages/dashboard/dashboard.component.html)
- [web/src/app/pages/dashboard/dashboard.component.scss](web/src/app/pages/dashboard/dashboard.component.scss)
- [web/src/app/pages/home/home.component.html](web/src/app/pages/home/home.component.html)
- [web/src/app/pages/settings/settings.component.html](web/src/app/pages/settings/settings.component.html)
- [web/src/app/pages/settings/settings.component.scss](web/src/app/pages/settings/settings.component.scss)
- [web/src/app/pages/wallet/wallet.component.html](web/src/app/pages/wallet/wallet.component.html)
- [web/src/app/shared/navbar/navbar.component.html](web/src/app/shared/navbar/navbar.component.html)
- [web/src/styles.scss](web/src/styles.scss)

</details>



This page provides a comprehensive overview of the user interfaces available in GoCryptoTrader. The platform offers multiple ways to interact with the trading engine, including a web-based graphical interface, a command-line tool, and programmatic access via gRPC and REST APIs. For information about the core engine these interfaces connect to, see [Core Components](#2).

## Overview of User Interface Options

GoCryptoTrader provides multiple interface options to accommodate different user preferences and use cases:

```mermaid
graph TD
    User[("User")]
    WebUI["Web UI (Angular/Electron)"]
    CLI["Command Line Interface (gctcli)"]
    gRPC["gRPC Server"]
    REST["REST API Proxy"]
    Core["Core Engine"]
    
    User --> WebUI
    User --> CLI
    User --> REST
    WebUI --> gRPC
    CLI --> gRPC
    REST --> gRPC
    gRPC --> Core
```

Sources: [engine/rpcserver.go:130-169](), [cmd/gctcli/main.go:74-104](), [web/package.json:1-106]()

## Web UI

The Web UI is a graphical interface built with Angular and packaged with Electron, providing a desktop application experience. 

**Note:** As of the current version, the Angular-based web UI is being replaced by a React implementation. Future development efforts should be directed to the React version.

### Features and Navigation

The Web UI provides a comprehensive dashboard and navigation to all major features:

```mermaid
graph TD
    Home["Home Screen"]
    Dashboard["Dashboard"]
    Wallet["Wallets"]
    Trading["Trading"]
    History["History"]
    Settings["Settings"]
    
    Home --> Dashboard
    Home --> Wallet
    Home --> Trading
    Home --> History
    Home --> Settings
    
    Dashboard --> TradeHistory["Trade History"]
    Dashboard --> PriceHistory["Price History"]
    Dashboard --> MyOrders["My Orders"]
    Dashboard --> OrderBook["Order Book"]
    
    Trading --> BuySell["Buy/Sell Interface"]
    Trading --> ExchangeGrid["Exchange Grid"]
    Trading --> CurrencyList["Currency List"]
    
    Wallet --> PortfolioView["Portfolio View"]
    Wallet --> CoinTotals["Coin Totals"]
    
    Settings --> ExchangeSettings["Exchange Settings"]
    Settings --> CurrencySettings["Currency Settings"]
    Settings --> NotificationSettings["Notification Settings"]
```

Sources: [web/src/app/app.component.html:1-72](), [web/src/app/app-routing.module.ts:1-62](), [web/src/app/pages/dashboard/dashboard.component.html:1-37]()

### Architecture

The Web UI is architected as an Angular application with the following key components:

- **Main Layout**: Sidebar and navbar for navigation
- **Dashboard**: Overview of market data and trading activities
- **Trading**: Interface for executing trades
- **Wallet**: Portfolio management and balance tracking
- **Settings**: Configuration of exchanges, currencies, and notifications

The UI connects to the backend through gRPC, with communication handled by service classes that wrap the API calls.

Sources: [web/src/app/app.module.ts:1-147](), [web/src/app/pages/settings/settings.component.html:1-114]()

### Installation and Setup

To set up the Web UI:

1. Install dependencies:
   ```bash
   npm install
   ```

2. For development:
   ```bash
   npm run start:web
   ```

3. For production build:
   ```bash
   npm run build:prod
   ```

4. To create desktop applications:
   ```bash
   npm run electron:windows  # For Windows
   npm run electron:linux    # For Linux
   npm run electron:mac      # For macOS
   ```

Sources: [web/README.md:25-72](), [web/package.json:29-48]()

## Command Line Interface (gctcli)

The Command Line Interface provides a text-based way to interact with GoCryptoTrader through the terminal.

### Command Structure

```mermaid
graph TD
    CLI["gctcli"]
    Info["getinfo - Gets system info"]
    Subsystems["getsubsystems - Gets subsystem status"]
    EnableSub["enablesubsystem - Enables a subsystem"]
    DisableSub["disablesubsystem - Disables a subsystem"]
    RPC["getrpcendpoints - Gets RPC endpoints"]
    Comms["getcommsrelayers - Gets communication relayers"]
    Exchanges["getexchanges - Lists exchanges"]
    EnableEx["enableexchange - Enables an exchange"]
    DisableEx["disableexchange - Disables an exchange"]
    ExOTP["getexchangeotp - Gets exchange OTP code"]
    ExOTPs["getexchangeotps - Gets all exchange OTP codes"]
    ExInfo["getexchangeinfo - Gets exchange info"]
    
    CLI --> Info
    CLI --> Subsystems
    CLI --> EnableSub
    CLI --> DisableSub
    CLI --> RPC
    CLI --> Comms
    CLI --> Exchanges
    CLI --> EnableEx
    CLI --> DisableEx
    CLI --> ExOTP
    CLI --> ExOTPs
    CLI --> ExInfo
```

Sources: [cmd/gctcli/commands.go:26-465](), [cmd/gctcli/main.go:76-104]()

### Authentication and Connection

The CLI authenticates to the gRPC server using credentials provided via command line flags:

```bash
gctcli --rpchost=localhost:9052 --rpcuser=admin --rpcpassword=Password <command>
```

The default connection timeout is 30 seconds but can be modified using the `--timeout` flag.

Sources: [cmd/gctcli/main.go:24-34](), [cmd/gctcli/main.go:46-72]()

### Example Usage

```bash
# Get system information
gctcli getinfo

# List enabled exchanges
gctcli getexchanges --enabled=true

# Enable a specific exchange
gctcli enableexchange --exchange=binance

# Get ticker information for a currency pair
gctcli getticker --exchange=binance --pair=BTC-USDT --asset=spot
```

Sources: [cmd/gctcli/commands.go:32-48](), [cmd/gctcli/commands.go:224-260]()

## gRPC Server

The gRPC server is the core communication layer for remote interaction with GoCryptoTrader. It exposes the trading engine's functionality through a well-defined API.

### Server Initialization

The gRPC server is started by the `StartRPCServer` function in the engine package. It creates a gRPC server with TLS authentication and registers the service implementation.

```mermaid
sequenceDiagram
    participant Engine as "Engine"
    participant RPCServer as "RPCServer"
    participant gRPC as "gRPC Framework"
    
    Engine->>RPCServer: StartRPCServer(engine)
    RPCServer->>RPCServer: CheckCerts(targetDir)
    RPCServer->>RPCServer: net.Listen(tcp, listenAddress)
    RPCServer->>RPCServer: credentials.NewServerTLSFromFile(...)
    RPCServer->>gRPC: grpc.NewServer(opts...)
    RPCServer->>gRPC: RegisterGoCryptoTraderServiceServer(server, &s)
    RPCServer->>gRPC: server.Serve(lis)
    Note over RPCServer: If EnableGRPCProxy is true
    RPCServer->>RPCServer: StartRPCRESTProxy()
```

Sources: [engine/rpcserver.go:130-169](), [engine/rpcserver.go:173-215]()

### Authentication

The gRPC server uses Basic Authentication to secure its endpoints:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Server as "RPCServer"
    participant Auth as "authenticateClient"
    participant Core as "Engine"
    
    Client->>Server: Request with Authorization header
    Server->>Auth: Extract metadata from context
    Auth->>Auth: Extract "authorization" from metadata
    Auth->>Auth: Base64 decode credentials
    Auth->>Auth: Check username/password against config
    
    alt Authentication Successful
        Auth->>Server: Return context with metadata
        Server->>Core: Process request
        Core->>Server: Return response
        Server->>Client: Send response
    else Authentication Failed
        Auth->>Server: Return error
        Server->>Client: Authorization error
    end
```

Sources: [engine/rpcserver.go:90-127]()

### Key API Endpoints

The gRPC server exposes a wide range of functionality, including:

- System information and management
- Exchange management
- Market data retrieval
- Order management
- Portfolio management
- Currency and wallet operations

The API is defined in the Protocol Buffer file and generated code provides the client and server interfaces.

Sources: [gctrpc/rpc.proto:10-888](), [gctrpc/rpc.pb.go:25-1500]()

## REST API Proxy

The REST API Proxy wraps the gRPC server with an HTTP interface, making it accessible via standard REST calls.

### Initialization

The REST proxy is started by the `StartRPCRESTProxy` method of the `RPCServer` class. It creates a gRPC-Gateway server that translates HTTP requests to gRPC calls.

```mermaid
graph TD
    StartProxy["StartRPCRESTProxy"]
    LoadCerts["Load TLS certificates"]
    NewMux["Create new HTTP Mux"]
    RegisterHandler["Register gRPC Gateway Handler"]
    CreateServer["Create HTTP Server"]
    StartServer["Start HTTPS Server"]
    
    StartProxy --> LoadCerts
    LoadCerts --> NewMux
    NewMux --> RegisterHandler
    RegisterHandler --> CreateServer
    CreateServer --> StartServer
```

Sources: [engine/rpcserver.go:173-215]()

### Authentication

The REST proxy uses the same Basic Authentication mechanism as the gRPC server. The `authClient` method wraps the HTTP handler and checks for valid credentials.

Sources: [engine/rpcserver.go:217-228]()

### API Documentation

The REST API is documented in the Swagger specification file, which describes all the available endpoints and their parameters.

The API follows RESTful conventions with endpoints grouped by functionality:

- `/v1/getinfo` - System information
- `/v1/getexchanges` - Exchange listing
- `/v1/getticker` - Market data retrieval
- `/v1/getaccountinfo` - Account information
- And many more

Sources: [gctrpc/rpc.swagger.json:18-500]()

## Integration Between Interfaces

All user interfaces ultimately interact with the same core engine through the gRPC server. This ensures consistency in behavior regardless of which interface is used.

```mermaid
graph TD
    subgraph "User Interfaces"
        WebUI["Web UI\n(Angular/Electron)"]
        CLI["Command Line\nInterface (gctcli)"]
        REST["REST API\nProxy"]
        External["External\nApplications"]
    end
    
    subgraph "Communication Layer"
        gRPC["gRPC Server\n(RPCServer)"]
    end
    
    subgraph "Core System"
        Engine["Engine"]
        ExchangeMgr["Exchange Manager"]
        OrderMgr["Order Manager"]
        PortfolioMgr["Portfolio Manager"]
    end
    
    WebUI --> gRPC
    CLI --> gRPC
    REST --> gRPC
    External --> REST
    External --> gRPC
    
    gRPC --> Engine
    Engine --> ExchangeMgr
    Engine --> OrderMgr
    Engine --> PortfolioMgr
```

Sources: [engine/rpcserver.go:84-261](), [cmd/gctcli/main.go:46-72](), [web/src/app/services/websocket/websocket.service.ts]()

## Security Considerations

All interfaces use TLS encryption for communication and Basic Authentication for access control. When deploying GoCryptoTrader, consider the following security practices:

1. Use strong, unique passwords for the gRPC server
2. Restrict network access to the gRPC and REST endpoints
3. Use properly secured TLS certificates
4. Regularly rotate credentials
5. Consider additional authentication mechanisms for production deployments

Sources: [engine/rpcserver.go:90-127](), [cmd/gctcli/main.go:47-48]()

## Conclusion

GoCryptoTrader provides multiple user interface options to suit different needs:

- **Web UI**: A graphical interface for users who prefer visual interaction
- **CLI**: A command-line tool for scripting and direct control
- **gRPC Server**: A programmatic interface for custom applications
- **REST API Proxy**: A web-friendly interface for HTTP clients

All interfaces provide access to the same core functionality, allowing users to choose the most appropriate interface for their specific use case.

Sources: [engine/rpcserver.go:130-169](), [cmd/gctcli/main.go:74-104](), [web/package.json:1-106]()

---

# Page: Web UI (Angular/Electron)

# Web UI (Angular/Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/README.md](web/README.md)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/app/app-routing.module.ts](web/src/app/app-routing.module.ts)
- [web/src/app/app.component.html](web/src/app/app.component.html)
- [web/src/app/app.component.scss](web/src/app/app.component.scss)
- [web/src/app/app.module.ts](web/src/app/app.module.ts)
- [web/src/app/pages/dashboard/dashboard.component.html](web/src/app/pages/dashboard/dashboard.component.html)
- [web/src/app/pages/dashboard/dashboard.component.scss](web/src/app/pages/dashboard/dashboard.component.scss)
- [web/src/app/pages/home/home.component.html](web/src/app/pages/home/home.component.html)
- [web/src/app/pages/settings/settings.component.html](web/src/app/pages/settings/settings.component.html)
- [web/src/app/pages/settings/settings.component.scss](web/src/app/pages/settings/settings.component.scss)
- [web/src/app/pages/wallet/wallet.component.html](web/src/app/pages/wallet/wallet.component.html)
- [web/src/app/shared/navbar/navbar.component.html](web/src/app/shared/navbar/navbar.component.html)
- [web/src/styles.scss](web/src/styles.scss)

</details>



This document describes the Web UI component of GoCryptoTrader, which provides a graphical user interface built with Angular and Electron. This interface allows users to interact with the GoCryptoTrader core functionalities through a desktop application.

**Note:** According to the README, this Angular implementation is being replaced by a React implementation and will no longer receive further development. All new development efforts are directed to the React branch.

## Architecture Overview

The Web UI fits into the overall GoCryptoTrader system as part of the Interface layer, providing a user-friendly way to interact with the Core Engine.

```mermaid
graph TD
    subgraph "Web UI Architecture"
        UI["Angular UI Components"]
        Services["Angular Services"]
        Routing["Routing Module"]
        Electron["Electron Wrapper"]
        
        UI --> Services
        UI --> Routing
        Electron --> UI
    end
    
    subgraph "Backend Integration"
        WebSocket["WebSocket Service"]
        RESTClient["REST Client"]
        ResponseHandler["WebSocket Response Handler"]
    end
    
    subgraph "Core Engine"
        GCTCore["GoCryptoTrader Core"]
    end
    
    Services --> WebSocket
    Services --> RESTClient
    WebSocket --> ResponseHandler
    ResponseHandler --> UI
    WebSocket --> GCTCore
    RESTClient --> GCTCore
```

Sources: [web/src/app/app.module.ts:1-146](), [web/src/app/app-routing.module.ts:1-66]()

## Technologies and Dependencies

The Web UI is built using the following key technologies:

| Technology | Version | Purpose |
|------------|---------|---------|
| Angular | 7.0.3 | Front-end framework |
| Electron | 11.5.0 | Desktop application wrapper |
| Angular Material | 7.0.3 | UI component library |
| TypeScript | 3.1.6 | Programming language |
| SASS | - | CSS preprocessor |
| amCharts | 2.2.2 | Charting library for price history |

Sources: [web/package.json:1-106]()

## Application Structure

The Angular application is organized into components, services, and modules that work together to provide a complete user experience.

```mermaid
graph TD
    subgraph "Main Module"
        AppModule["AppModule"]
        AppComponent["AppComponent"]
        AppRouting["AppRoutingModule"]
    end
    
    subgraph "Pages"
        Dashboard["DashboardComponent"]
        Wallet["WalletComponent"] 
        Trading["TradingComponent"]
        History["HistoryComponent"]
        Settings["SettingsComponent"]
        Donate["DonateComponent"]
        Home["HomeComponent"]
    end
    
    subgraph "Shared Components"
        Navbar["NavbarComponent"]
        ThemePicker["ThemePickerComponent"]
        BuySell["BuySellComponent"]
        TradeHistory["TradeHistoryComponent"]
        PriceHistory["PriceHistoryComponent"]
        Orders["OrdersComponent"]
        MyOrders["MyOrdersComponent"]
    end
    
    subgraph "Services"
        WebsocketService["WebsocketService"]
        WebsocketResponseHandler["WebsocketResponseHandlerService"]
        SidebarService["SidebarService"]
        ElectronService["ElectronService"]
        StyleManager["StyleManagerService"]
        ThemeStorage["ThemeStorageService"]
    end
    
    AppModule --> AppComponent
    AppModule --> AppRouting
    AppModule --> Pages
    AppModule --> "Shared Components"
    AppModule --> Services
    
    AppRouting --> Dashboard
    AppRouting --> Wallet
    AppRouting --> Trading
    AppRouting --> History
    AppRouting --> Settings
    AppRouting --> Donate
    AppRouting --> Home
```

Sources: [web/src/app/app.module.ts:34-73](), [web/src/app/app-routing.module.ts:17-59]()

## Navigation and UI Components

The application features a Material Design-based interface with a fixed navigation sidebar and top navbar. The sidebar provides access to all major sections of the application.

```mermaid
graph TD
    subgraph "Navigation Structure"
        Navbar["Top Navbar"]
        Sidebar["Side Navigation"]
        Router["Router Outlet"]
        
        Navbar --> Router
        Sidebar --> Router
    end
    
    subgraph "Sidebar Links"
        Dashboard["Dashboard"]
        Wallets["Wallets"]
        Trading["Trading"]
        History["History"]
        Settings["Settings"]
        Donate["Donate"]
        External["External Links"]
    end
    
    Sidebar --> Dashboard
    Sidebar --> Wallets
    Sidebar --> Trading
    Sidebar --> History
    Sidebar --> Settings
    Sidebar --> Donate
    Sidebar --> External
    
    External --> GitHub["GitHub Repository"]
    External --> Wiki["Documentation Wiki"]
    External --> Kanban["Project Kanban"]
    External --> Slack["Slack Community"]
    External --> BugReport["Report a Bug"]
```

Sources: [web/src/app/app.component.html:1-72](), [web/src/app/shared/navbar/navbar.component.html:1-13]()

## Key Features and Pages

### Dashboard

The dashboard provides a comprehensive overview of trading activities with a grid-based layout of cards displaying:
- Trade history
- Price history charts
- Active orders
- Market orders

Users can expand individual tiles for a better view and can also open floating buy/sell panels for quick trading.

Sources: [web/src/app/pages/dashboard/dashboard.component.html:1-38](), [web/src/app/pages/dashboard/dashboard.component.scss:1-77]()

### Wallet Management

The wallet page displays:
- Cryptocurrency holdings across all configured wallets
- Breakdown of online and offline coins
- Balance and percentage summaries for each cryptocurrency
- Address details for offline wallets

Sources: [web/src/app/pages/wallet/wallet.component.html:1-85]()

### Settings

The settings page provides a comprehensive configuration interface with expandable panels for:
- User credentials and websocket settings
- Forex provider configuration
- Communication channels (SMS, Slack, SMTP, Telegram)
- Wallet address management
- Exchange API settings and enabled currency pairs

Sources: [web/src/app/pages/settings/settings.component.html:1-247](), [web/src/app/pages/settings/settings.component.scss:1-25]()

## Data Flow

The Web UI communicates with the GoCryptoTrader core using WebSocket connections and REST API calls, allowing real-time updates and command execution.

```mermaid
sequenceDiagram
    participant UI as "Angular UI Components"
    participant Service as "Angular Services"
    participant WebSocket as "WebSocket Service"
    participant Core as "GoCryptoTrader Core"
    
    UI->>Service: User interaction
    Service->>WebSocket: Request data/action
    WebSocket->>Core: Send command
    Core->>WebSocket: Return response
    WebSocket->>Service: Process response
    Service->>UI: Update display
    
    Core-->>WebSocket: Push notifications
    WebSocket-->>Service: Handle notification
    Service-->>UI: Update in real-time
```

Sources: [web/src/app/app.module.ts:50-55]()

## Styling and Themes

The application supports multiple themes using Angular Material's theming system. Users can select different themes through the theme picker component in the navbar.

The application uses SASS for styling with:
- Global styles defined in styles.scss
- Component-specific styles in their respective .scss files
- Material Design icons and components throughout the interface

Sources: [web/src/styles.scss:1-172](), [web/src/app/app.component.scss:1-53]()

## Building and Deployment

The Web UI can be built and packaged for different platforms:

| Command | Purpose |
|---------|---------|
| `npm run start:web` | Start development server for web browser |
| `npm run build:prod` | Build production version |
| `npm run electron:local` | Build and run as local Electron app |
| `npm run electron:windows` | Build Windows executable |
| `npm run electron:linux` | Build Linux package |
| `npm run electron:mac` | Build macOS application |

Sources: [web/package.json:29-48](), [web/README.md:38-71]()

## Environment Configuration

The application supports different environment configurations:

- Local environment: `npm start` or `cross-env ENV=local npm start`
- Development environment: `cross-env ENV=dev npm start`
- Production environment: `cross-env ENV=prod npm start`

This allows for different backend endpoints and configuration based on the deployment target.

Sources: [web/README.md:55-58]()

## Future Development

As noted in the README, this Angular implementation is being replaced by a React implementation. No further development will occur on this Angular version, and all new development is focused on the React implementation.

Sources: [web/README.md:22-23]()

## Integration with GoCryptoTrader Core

The Web UI serves as one of several interfaces to interact with the GoCryptoTrader Core Engine. It relies on the same backend APIs as the CLI and programmatic clients, but provides a more visual and user-friendly experience.

```mermaid
graph LR
    subgraph "Client Applications"
        WebUI["Web UI (Angular/Electron)"]
        CLI["Command Line Interface"]
        API["Programmatic API"]
    end
    
    subgraph "Interface Layer"
        gRPC["gRPC Server"]
        REST["REST API Proxy"]
    end
    
    subgraph "Core Engine"
        Engine["Engine"]
        ExchangeMgr["Exchange Manager"]
        OrderMgr["Order Manager"]
        PortfolioMgr["Portfolio Manager"]
    end
    
    WebUI --> gRPC
    WebUI --> REST
    CLI --> gRPC
    API --> gRPC
    
    gRPC --> Engine
    REST --> Engine
    
    Engine --> ExchangeMgr
    Engine --> OrderMgr
    Engine --> PortfolioMgr
```

Sources: [web/src/app/app.module.ts:50-55](), [web/src/app/services/websocket/websocket.service.ts]() (inferred)

The Angular Web UI offers a comprehensive and user-friendly way to interact with GoCryptoTrader's powerful trading engine, although it's important to note that future development will focus on the React implementation rather than this Angular version.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/gctcli/commands.go](cmd/gctcli/commands.go)
- [cmd/gctcli/main.go](cmd/gctcli/main.go)
- [engine/rpcserver.go](engine/rpcserver.go)
- [engine/rpcserver_test.go](engine/rpcserver_test.go)
- [gctrpc/rpc.pb.go](gctrpc/rpc.pb.go)
- [gctrpc/rpc.pb.gw.go](gctrpc/rpc.pb.gw.go)
- [gctrpc/rpc.proto](gctrpc/rpc.proto)
- [gctrpc/rpc.swagger.json](gctrpc/rpc.swagger.json)
- [gctrpc/rpc_grpc.pb.go](gctrpc/rpc_grpc.pb.go)

</details>



This document explains the Command Line Interface (CLI) tool for GoCryptoTrader, which provides a powerful way to interact with a running GoCryptoTrader instance through the command line. The CLI allows users to query system information, manage exchanges, access market data, execute trades, and monitor portfolios without needing to use the Web UI.

For information about the Web UI, see [Web UI (Angular/Electron)](#4.1).

## Architecture Overview

The CLI (`gctcli`) is built as a gRPC client that connects to the GoCryptoTrader gRPC server. It serves as a bridge between the user's terminal and the GoCryptoTrader engine.

```mermaid
graph TB
    subgraph "User Interface Layer"
        direction TB
        CLI["gctcli Command Line Tool"]
        WebUI["Web UI (Angular/Electron)"]
    end
    
    subgraph "Interface Layer"
        direction TB
        gRPCServer["gRPC Server"]
        RESTProxy["REST API Proxy"]
    end
    
    subgraph "Core Engine"
        direction TB
        Engine["Core Engine"]
        ExchangeMgr["Exchange Manager"]
        OrderMgr["Order Manager"]
        PortfolioMgr["Portfolio Manager"]
    end
    
    CLI -- "gRPC requests" --> gRPCServer
    WebUI -- "HTTP requests" --> RESTProxy
    RESTProxy --> gRPCServer
    gRPCServer --> Engine
    Engine --> ExchangeMgr
    Engine --> OrderMgr
    Engine --> PortfolioMgr
```

The CLI tool communication flow:

```mermaid
sequenceDiagram
    participant User
    participant CLI as gctcli
    participant Client as gRPC Client
    participant Server as gRPC Server
    participant Engine as GoCryptoTrader Engine
    
    User->>CLI: Invoke command with arguments
    CLI->>Client: Setup gRPC client with credentials
    Client->>Server: Send authenticated gRPC request
    Server->>Server: Validate authentication
    Server->>Engine: Execute requested operation
    Engine->>Server: Return result
    Server->>Client: Return gRPC response
    Client->>CLI: Format response
    CLI->>User: Display JSON output
```

Sources: [cmd/gctcli/main.go:46-73](), [engine/rpcserver.go:130-170]()

## Installation and Configuration

The CLI is included in the GoCryptoTrader distribution and is available as the `gctcli` command after installation.

### Global Flags

The CLI supports several global flags that can be used with any command:

| Flag | Description | Default Value |
|------|-------------|---------------|
| `--rpchost` | The gRPC host to connect to | `localhost:9052` |
| `--rpcuser` | The gRPC username | `admin` |
| `--rpcpassword` | The gRPC password | `Password` |
| `--delimiter` | Currency pair delimiter | `-` |
| `--cert` | Path to TLS certificate | `{datadir}/tls/cert.pem` |
| `--timeout` | Request timeout | `30s` |
| `--apikey` | Override config API key | |
| `--apisecret` | Override config API secret | |
| `--apisubaccount` | Override config API subaccount | |
| `--apiclientid` | Override config API client ID | |
| `--apipemkey` | Override config API PEM key | |
| `--apionetimepassword` | Override config API OTP | |
| `--verbose` | Enable verbose output | `false` |
| `--ignoretimeout` | Ignore context timeout | `false` |

Sources: [cmd/gctcli/main.go:81-158]()

## Authentication and Security

The CLI communicates with the GoCryptoTrader gRPC server using TLS for encryption and basic authentication for access control. This implementation ensures secure communication between the CLI and the server.

```mermaid
sequenceDiagram
    participant CLI as gctcli
    participant TLS as "TLS Layer"
    participant Auth as "Auth Middleware"
    participant Server as "gRPC Server"
    
    CLI->>TLS: Connect with TLS certificate
    TLS->>Auth: Provide Basic Auth credentials
    Auth->>Auth: Validate username/password
    Auth->>Server: Forward authenticated request
    Server->>CLI: Process request and respond
```

Sources: [cmd/gctcli/main.go:46-73](), [engine/rpcserver.go:90-127]()

## Available Commands

The CLI provides an extensive set of commands organized into functional categories:

### System Information and Management

| Command | Description |
|---------|-------------|
| `getinfo` | Get basic information about the GoCryptoTrader instance |
| `getsubsystems` | Get the status of all subsystems |
| `enablesubsystem` | Enable a specific subsystem |
| `disablesubsystem` | Disable a specific subsystem |
| `getrpcendpoints` | Get all available RPC endpoints |
| `getcommsrelayers` | Get communication relayer information |
| `shutdown` | Shut down the GoCryptoTrader instance |

Sources: [cmd/gctcli/commands.go:26-215]()

### Exchange Management

| Command | Description |
|---------|-------------|
| `getexchanges` | Get a list of exchanges |
| `enableexchange` | Enable an exchange |
| `disableexchange` | Disable an exchange |
| `getexchangeinfo` | Get information about an exchange |
| `getexchangeotp` | Get an exchange's OTP code |
| `getexchangeotps` | Get all exchange OTP codes |
| `getexchangepairs` | Get currency pairs for an exchange |
| `setexchangepair` | Configure a currency pair for an exchange |
| `setexchangeasset` | Enable/disable an asset type for an exchange |
| `getexchangeassets` | List assets supported by an exchange |

Sources: [cmd/gctcli/commands.go:224-464]()

### Market Data

| Command | Description |
|---------|-------------|
| `getticker` | Get ticker information for a currency pair |
| `gettickers` | Get all tickers for enabled exchanges |
| `getorderbook` | Get orderbook for a currency pair |
| `getorderbooks` | Get all orderbooks for enabled exchanges |
| `gettickerstream` | Stream real-time ticker data |
| `getorderbookstream` | Stream real-time orderbook data |
| `gethistoriccandles` | Get historical candlestick data |
| `getrecenttrades` | Get recent trades for a currency pair |
| `gethistorictrades` | Get historical trades for a currency pair |
| `getsavedtrades` | Get saved trade data from the database |

Sources: [cmd/gctcli/commands.go:467-576]()

### Account Information

| Command | Description |
|---------|-------------|
| `getaccountinfo` | Get account information from an exchange |
| `updateaccountinfo` | Update account information from an exchange |
| `getaccountinfostream` | Stream account information updates |
| `getcryptocurrencydepositaddresses` | Get deposit addresses for cryptocurrencies |
| `getcryptocurrencydepositaddress` | Get a specific deposit address |
| `getavailabletransferchains` | Get available transfer chains for a cryptocurrency |

Sources: [cmd/gctcli/commands.go:578-707]()

### Portfolio Management

| Command | Description |
|---------|-------------|
| `getportfolio` | Get portfolio information |
| `getportfoliosummary` | Get portfolio summary |
| `addportfolioaddress` | Add a portfolio address |
| `removeportfolioaddress` | Remove a portfolio address |
| `getforexproviders` | Get forex provider information |
| `getforexrates` | Get forex exchange rates |

Sources: [cmd/gctcli/commands.go:709-814]()

### Trading Operations

| Command | Description |
|---------|-------------|
| `getorders` | Get orders from an exchange |
| `getmanagedorders` | Get orders from the order manager |
| `getorder` | Get a specific order |
| `submitorder` | Submit a new order |
| `simulateorder` | Simulate an order without execution |
| `cancelorder` | Cancel an existing order |
| `cancelbatchorders` | Cancel multiple orders |
| `cancelallorders` | Cancel all open orders |
| `modifyorder` | Modify an existing order |

Sources: [cmd/gctcli/commands.go:816-1074]()

### Data Management

| Command | Description |
|---------|-------------|
| `converttradestocandles` | Convert trade data to candlestick format |
| `findmissingsavedcandleintervals` | Find missing intervals in candle data |
| `findmissingsavedtradeintervals` | Find missing intervals in trade data |
| `setexchangetradeprocessing` | Enable/disable trade processing for an exchange |

Sources: [cmd/gctcli/commands.go:1076-1143]()

## Command Structure and Implementation

Each CLI command follows a consistent structure using the `urfave/cli/v2` package:

```mermaid
graph TD
    Command["Command Definition"] --> Flags["Command-specific Flags"]
    Command --> ActionFunc["Action Function"]
    ActionFunc --> SetupClient["Setup gRPC Client"]
    SetupClient --> SendRequest["Send gRPC Request"]
    SendRequest --> ProcessResponse["Process Response"]
    ProcessResponse --> JSONOutput["JSON Output"]
```

A typical command definition in the codebase follows this pattern:

```
var commandName = &cli.Command{
    Name:      "commandname",
    Usage:     "Description of what the command does",
    ArgsUsage: "<required_args>",
    Action:    commandHandler,
    Flags: []cli.Flag{
        &cli.StringFlag{
            Name:  "parameter",
            Usage: "parameter description",
        },
        // Additional flags...
    },
}
```

The action handler function sets up the gRPC client, sends the request, and formats the response:

```
func commandHandler(c *cli.Context) error {
    // Setup gRPC client
    conn, cancel, err := setupClient(c)
    if err != nil {
        return err
    }
    defer closeConn(conn, cancel)

    // Create gRPC client
    client := gctrpc.NewGoCryptoTraderServiceClient(conn)
    
    // Send request and get response
    result, err := client.SomeMethod(c.Context, &gctrpc.SomeRequest{
        // Request parameters
    })
    if err != nil {
        return err
    }

    // Output response as JSON
    jsonOutput(result)
    return nil
}
```

Sources: [cmd/gctcli/commands.go:26-75](), [cmd/gctcli/main.go:38-44]()

## Usage Examples

Here are some examples demonstrating common CLI usage patterns:

### System Management

```bash
# Get system information
gctcli getinfo

# Check subsystem status
gctcli getsubsystems

# Enable a subsystem
gctcli enablesubsystem --subsystem "portfolio"
```

### Exchange Management

```bash
# List all enabled exchanges
gctcli getexchanges --enabled

# Enable an exchange
gctcli enableexchange --exchange "Binance"

# Get exchange information
gctcli getexchangeinfo --exchange "Binance"
```

### Market Data

```bash
# Get ticker for a currency pair
gctcli getticker --exchange "Binance" --pair "BTC-USDT" --asset "spot"

# Get orderbook for a currency pair
gctcli getorderbook --exchange "Binance" --pair "BTC-USDT" --asset "spot"
```

### Trading

```bash
# View open orders
gctcli getorders --exchange "Binance" --asset "spot" --pair "BTC-USDT"

# Submit a buy order
gctcli submitorder --exchange "Binance" --pair "BTC-USDT" --side "buy" --ordertype "limit" --amount 0.001 --price 50000 --asset "spot"

# Cancel an order
gctcli cancelorder --exchange "Binance" --orderid "123456789" --pair "BTC-USDT" --asset "spot"
```

### Account and Portfolio Management

```bash
# Get account information
gctcli getaccountinfo --exchange "Binance" --asset "spot"

# View portfolio summary
gctcli getportfoliosummary

# Add a portfolio address
gctcli addportfolioaddress --address "bc1abc..." --coin-type "BTC" --description "Cold Storage" --balance 1.0
```

## Extending the CLI

The CLI can be extended by adding new commands to the codebase. To add a new command:

1. Define a new command variable in `cmd/gctcli/commands.go`
2. Implement the command handler function
3. Register the command in the `app.Commands` slice in `cmd/gctcli/main.go`

Example command definition structure:

```go
var myNewCommand = &cli.Command{
    Name:      "mynewcommand",
    Usage:     "Description of the command",
    ArgsUsage: "<required_arg>",
    Action:    myNewCommandHandler,
    Flags: []cli.Flag{
        &cli.StringFlag{
            Name:  "param",
            Usage: "parameter description",
        },
    },
}

func myNewCommandHandler(c *cli.Context) error {
    // Command implementation
    return nil
}
```

Then add the command to the command list in `main.go`:

```go
app.Commands = []*cli.Command{
    // Existing commands...
    myNewCommand,
}
```

Sources: [cmd/gctcli/main.go:160-223]()

## Troubleshooting

### Connection Issues

If you're having trouble connecting to the gRPC server:

1. Verify that the GoCryptoTrader instance is running
2. Check that the host and port are correct (`--rpchost` flag)
3. Ensure the username and password are correct (`--rpcuser` and `--rpcpassword` flags)
4. Verify the TLS certificate path is correct (`--cert` flag)
5. Check for firewalls or network issues that might block the connection

### Timeouts

If commands are timing out:

1. Increase the timeout value using the `--timeout` flag
2. For long-running operations, use the `--ignoretimeout` flag

### Authentication Issues

If you're getting authentication errors:

1. Verify that the username and password match those in the GoCryptoTrader configuration
2. Check that the TLS certificate is valid and not expired
3. Ensure that the correct API credentials are provided for exchange-specific operations

Sources: [cmd/gctcli/main.go:46-73](), [engine/rpcserver.go:90-127]()

## Integration with GoCryptoTrader

The CLI provides a complete interface to the GoCryptoTrader system. It communicates through the same gRPC interface that powers the REST API and Web UI, giving you consistent access to the full functionality of the trading engine.

```mermaid
graph TB
    subgraph "Client Applications"
        direction TB
        CLI["gctcli Command Line Interface"]
        WebClient["Web UI"]
        ProgramClient["Programmatic API Client"]
    end
    
    subgraph "Interface Layer"
        direction TB
        GRPC["gRPC Server (engine/rpcserver.go)"]
        REST["REST API Proxy"]
    end
    
    subgraph "Core Engine"
        direction TB
        Engine["Core Engine"]
        ExchangeMgr["Exchange Manager"]
        OrderMgr["Order Manager"]
        PortfolioMgr["Portfolio Manager"]
        ComMgr["Communication Manager"]
    end
    
    CLI --> GRPC
    WebClient --> REST
    REST --> GRPC
    ProgramClient --> GRPC
    
    GRPC --> Engine
    Engine --> ExchangeMgr
    Engine --> OrderMgr
    Engine --> PortfolioMgr
    Engine --> ComMgr
```

Sources: [cmd/gctcli/main.go:76-238](), [engine/rpcserver.go:130-215]()

## Summary

The GoCryptoTrader CLI provides a powerful and flexible interface for interacting with a GoCryptoTrader instance. It offers a comprehensive set of commands that cover all aspects of the trading engine, from system management to exchange interactions and trading operations. The CLI is particularly useful for automation, scripting, and server environments where a graphical interface is not available or desired.

The CLI uses gRPC with TLS encryption and basic authentication to ensure secure communication with the GoCryptoTrader engine. Each command follows a consistent structure, making the tool easy to learn and extend.

Sources: [cmd/gctcli/main.go:76-238](), [cmd/gctcli/commands.go:26-1143](), [engine/rpcserver.go:84-258]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/amd64.Dockerfile](.github/workflows/amd64.Dockerfile)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.github/workflows/proto-lint.yml](.github/workflows/proto-lint.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.golangci.yml](.golangci.yml)
- [Makefile](Makefile)
- [common/common.go](common/common.go)
- [common/common_test.go](common/common_test.go)
- [currency/coinmarketcap/coinmarketcap.go](currency/coinmarketcap/coinmarketcap.go)
- [database/testhelpers/test_helpers.go](database/testhelpers/test_helpers.go)
- [gctscript/vm/vm_test.go](gctscript/vm/vm_test.go)
- [portfolio/portfolio.go](portfolio/portfolio.go)
- [portfolio/portfolio_test.go](portfolio/portfolio_test.go)
- [portfolio/portfolio_types.go](portfolio/portfolio_types.go)

</details>



This document provides guidance for developers who want to contribute to the GoCryptoTrader project. It covers development environment setup, coding standards, testing procedures, and contribution workflows.

## Setting Up Development Environment

### Prerequisites

To contribute to GoCryptoTrader, you'll need:

- Go 1.24.x or later
- Git
- Make (optional, but recommended)
- PostgreSQL (for database-related development and testing)

### Getting the Code

```bash
# Clone the repository
git clone https://github.com/thrasher-corp/gocryptotrader.git

# Change to project directory
cd gocryptotrader

# Download dependencies
go mod download
```

### Building the Project

GoCryptoTrader provides several Make targets for common development tasks:

```bash
# Build the project
make build

# Install the binary
make install

# Run tests
make test

# Run linter and tests
make check

# Format code
make fmt

# Update dependencies
make update_deps
```

You can also build with Sonic JSON support for improved performance:

```bash
make sonic
```

Sources: [Makefile:1-84]()

## Code Standards and Guidelines

### Linting and Code Style

GoCryptoTrader uses golangci-lint to enforce coding standards. The configured linters are defined in `.golangci.yml`. Run the linter using:

```bash
make linter
```

The project enforces consistent formatting through the CI/CD pipeline. Before submitting a pull request, make sure to run:

```bash
make fmt
```

### Custom JSON Package

The project uses a custom JSON package that allows switching between the standard encoding/json package and the high-performance sonic JSON library. When handling JSON, always import:

```go
import "github.com/thrasher-corp/gocryptotrader/encoding/json"
```

instead of `encoding/json`.

Sources: [.golangci.yml:1-204]()

## Testing Framework

### Running Tests

Tests can be run using:

```bash
# Run all tests
make test

# Run with race detection (default for most platforms)
go test -race ./...

# Run tests for a specific package
go test ./path/to/package

# Run specific test
go test ./path/to/package -run TestName
```

### Test Database Setup

For tests requiring a database, the project provides helper functions in the `database/testhelpers` package:

```go
// Get a test database connection
dbConn, err := testhelpers.ConnectToDatabase(testhelpers.PostgresTestDatabase)
```

The CI pipeline uses a PostgreSQL instance for test execution.

Sources: [database/testhelpers/test_helpers.go:1-94](), [.github/workflows/tests.yml:1-184]()

## Contribution Process

### Contribution Workflow

```mermaid
flowchart TB
    subgraph Development["Development Process"]
        direction TB
        Fork["Fork Repository"]
        Clone["Clone Locally"]
        Branch["Create Feature Branch"]
        Code["Implement Changes"]
        Test["Run Tests Locally"]
        Lint["Run Linter"]
        Commit["Commit Changes"]
        Push["Push to Fork"]
        PR["Create Pull Request"]
    end
    
    subgraph CI["Continuous Integration"]
        direction TB
        TestCI["Run Tests"]
        LintCI["Run Linter"]
        ProtoBuf["Check Protocol Buffers"]
        CheckGo["Check Go Version"]
        DockerTest["Run Docker Tests"]
        FrontendTest["Check Frontend"]
    end
    
    subgraph Review["Review Process"]
        direction TB
        CodeReview["Code Review"]
        Address["Address Feedback"]
        Approve["Approval"]
        Merge["Merge to Main"]
    end
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Code
    Code --> Test
    Test --> Lint
    Lint --> Commit
    Commit --> Push
    Push --> PR
    
    PR --> CI
    TestCI --> LintCI
    LintCI --> ProtoBuf
    ProtoBuf --> CheckGo
    CheckGo --> DockerTest
    DockerTest --> FrontendTest
    
    CI --> Review
    CodeReview --> Address
    Address --> Approve
    Approve --> Merge
```

Sources: [.github/workflows/tests.yml:1-184](), [.github/workflows/linter.yml:1-15](), [.github/workflows/proto-lint.yml:1-47]()

### Pull Request Guidelines

When submitting a pull request:

1. Ensure all tests pass locally
2. Make sure linting checks pass
3. Write tests for new functionality
4. Document any new features or changes
5. Keep changes focused on a single issue
6. Follow the existing code style and structure

## CI/CD Pipeline

GoCryptoTrader uses GitHub Actions for continuous integration. The main workflows include:

### Test Workflow

The test workflow runs on every push and pull request, testing the code on multiple operating systems and architectures:

- Ubuntu (amd64, 386, arm64)
- macOS (arm64)
- Windows (amd64)
- With and without Sonic JSON optimization

Tests are run with race detection (except on 386 architecture). Code coverage is reported to Codecov.

### Linting Workflow

The lint workflow runs golangci-lint to check code quality:

```yaml
name: golangci-lint
on: [push, pull_request]
jobs:
  golangci:
    name: lint
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version: '1.24.x'
      - name: golangci-lint
        uses: golangci/golangci-lint-action@v7
        with:
          version: v2.0.2
```

### Protocol Buffer Checks

For gRPC-related changes, a separate workflow checks protocol buffer files:

```yaml
name: proto-checks
on:
  - push
  - pull_request
jobs:
  proto-lint:
    name: proto-checks
    runs-on: ubuntu-latest
    steps:
      # ... steps for checking protocol buffers ...
```

Sources: [.github/workflows/tests.yml:1-184](), [.github/workflows/linter.yml:1-15](), [.github/workflows/proto-lint.yml:1-47]()

## Key Components for Development

```mermaid
graph TB
    subgraph CommonUtilities["Common Utilities (common/)"]
        direction TB
        HTTPClient["HTTP Client"]
        ErrorHandling["Error Handling"]
        FileOperations["File Operations"]
        StringUtils["String Utilities"]
        TypeHelpers["Type Helpers"]
    end
    
    subgraph TestingTools["Testing Tools"]
        direction TB
        TestHelpers["Database Test Helpers"]
        MockData["Mock Data Generation"]
        TestConfigs["Test Configurations"]
    end
    
    subgraph BuildSystem["Build System"]
        direction TB
        Makefile["Makefile Commands"]
        GolangCI["golangci-lint Config"]
        Docker["Docker Support"]
        GoModules["Go Modules"]
    end
    
    subgraph CISystem["CI System"]
        direction TB
        GithubActions["GitHub Actions"]
        TestMatrix["Test Matrix"]
        CodeCoverage["Code Coverage"]
    end
    
    Developer[("Developer")] --> CommonUtilities
    Developer --> TestingTools
    Developer --> BuildSystem
    Developer --> CISystem
```

Sources: [common/common.go:1-683](), [Makefile:1-84](), [.github/workflows/tests.yml:1-184](), [database/testhelpers/test_helpers.go:1-94]()

## Common Utilities for Development

The `common` package provides many utilities that will help with contributions. Here are some of the most useful ones:

### HTTP Client and Request Functions

The package provides a centralized HTTP client with configurable timeouts and helper functions for making HTTP requests:

```go
// Make an HTTP request
contents, err := common.SendHTTPRequest(ctx, http.MethodGet, url, headers, body, verbose)
```

### Error Handling

The package includes robust error handling with helper functions:

```go
// Append errors together
err = common.AppendError(existingErr, newErr)

// Check for nil pointers
err = common.NilGuard(ptr1, ptr2, ptr3)
```

### File System Operations

Helpers for common file system operations:

```go
// Get default data directory
dir := common.GetDefaultDataDir(runtime.GOOS)

// Create directory
err := common.CreateDir(path)
```

Sources: [common/common.go:108-309](), [common/common.go:354-404](), [common/common.go:486-545]()

## Portfolio Package as Example

The portfolio package provides a good example of the project's code structure and patterns. It demonstrates:

- Proper error handling with custom error types
- Thread-safe operations with mutex protection
- Clean API design with well-defined methods
- Comprehensive test coverage

Looking at this package can help understand the coding conventions used throughout the project.

Sources: [portfolio/portfolio.go:1-586](), [portfolio/portfolio_test.go:1-397](), [portfolio/portfolio_types.go:1-177]()

## Running Tests in Docker

For consistent test environments across different platforms, you can use Docker:

```bash
docker build -t gct-test -f .github/workflows/amd64.Dockerfile .
docker run --rm gct-test
```

Sources: [.github/workflows/amd64.Dockerfile:1-13](), [.github/workflows/tests.yml:121-159]()

## Virtual Machine and Scripting Support

GoCryptoTrader includes a custom scripting system (GCTScript). When making changes that affect the scripting system, be sure to test script execution thoroughly.

Sources: [gctscript/vm/vm_test.go:1-580]()

## Documentation Standards

### Code Comments

All exported functions, types, and constants should have proper documentation comments. Follow Go standard practices:

```go
// FunctionName does something specific.
// It returns an error if something goes wrong.
func FunctionName() error {
    // Implementation
}
```

### Writing Tests

Tests should cover both successful and error cases. Use the standard `testing` package and assertions from the `testify` package:

```go
func TestSomething(t *testing.T) {
    result, err := SomeFunction()
    assert.NoError(t, err)
    assert.Equal(t, expectedValue, result)
    
    // Test error case
    _, err = SomeFunction(invalidInput)
    assert.Error(t, err)
}
```

Sources: [common/common_test.go:1-748](), [portfolio/portfolio_test.go:1-397]()

## Additional Development Tools

### Profiling

The Makefile includes commands for profiling:

```bash
# Profile heap
make profile_heap

# Profile CPU
make profile_cpu
```

### Database Model Generation

For changes to database schema:

```bash
# Generate database models for PostgreSQL
make gen_db_models DRIVER=psql

# Generate database models for SQLite
make gen_db_models DRIVER=sqlite3
```

Sources: [Makefile:43-63]()

## Continuous Integration Matrix

The CI system tests on a diverse set of platforms and configurations:

| OS | Architecture | PostgreSQL | Skip Wrapper Tests | Sonic |
|----|--------------|------------|-------------------|-------|
| Ubuntu | amd64 | Yes | No | No |
| Ubuntu | 386 | Yes | Yes | No |
| Ubuntu | arm64 | No | Yes | No |
| macOS | arm64 | Yes | Yes | No |
| Windows | amd64 | Yes | Yes | No |
| Ubuntu | amd64 | Yes | No | Yes |

This ensures the code works consistently across different environments.

Sources: [.github/workflows/tests.yml:6-41]()

Remember that contributions are welcome and the maintainers are committed to providing feedback and assistance. By following these guidelines, you can help improve GoCryptoTrader for everyone.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/amd64.Dockerfile](.github/workflows/amd64.Dockerfile)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.github/workflows/proto-lint.yml](.github/workflows/proto-lint.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.golangci.yml](.golangci.yml)
- [Makefile](Makefile)
- [currency/coinmarketcap/coinmarketcap.go](currency/coinmarketcap/coinmarketcap.go)
- [database/testhelpers/test_helpers.go](database/testhelpers/test_helpers.go)
- [gctscript/vm/vm_test.go](gctscript/vm/vm_test.go)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for GoCryptoTrader. The pipeline ensures code quality, runs tests across multiple platforms and architectures, and validates builds before they are merged into the codebase.

For information about the testing framework itself, see [Testing Framework](#5.2).

## Overview of CI/CD Components

GoCryptoTrader uses GitHub Actions as the primary CI/CD platform, with additional local development tools provided through a Makefile. The system is designed to validate code changes automatically on every push and pull request.

```mermaid
flowchart TB
    subgraph "CI/CD Components"
        direction TB
        
        githubActions["GitHub Actions"]
        makefile["Makefile"]
        linters["Linters"]
        testFramework["Test Framework"]
        codecov["Code Coverage"]
        
        subgraph "GitHub Actions Workflows"
            mainTests["tests.yml"]
            lintingChecks["linter.yml"]
            protoChecks["proto-lint.yml"]
        end
    end
    
    githubActions --> mainTests
    githubActions --> lintingChecks
    githubActions --> protoChecks
    
    makefile --- githubActions
    linters --- lintingChecks
    testFramework --- mainTests
    mainTests --> codecov
```

Sources: [.github/workflows/tests.yml](), [.github/workflows/linter.yml](), [.github/workflows/proto-lint.yml](), [Makefile]()

## GitHub Actions Workflows

### Main Testing Workflow

The main testing workflow, defined in `tests.yml`, runs tests across multiple platforms and architectures.

```mermaid
flowchart TB
    subgraph "Main Testing Workflow"
        trigger["Push/Pull Request"]
        
        subgraph "Backend Tests Matrix"
            setup["Setup Environment"]
            postgres["Configure PostgreSQL"]
            test["Run Tests with Race Detection"]
            coverage["Upload Coverage to Codecov"]
        end
        
        subgraph "Docker Tests"
            dockerBuild["Build Docker Test Image"]
            dockerRun["Run Tests in Container"]
        end
        
        subgraph "Frontend Tests"
            nodeSetup["Setup Node.js"]
            npmInstall["Install Dependencies"]
            npmLint["Run Frontend Linting"]
            npmBuild["Build Frontend"]
        end
    end
    
    trigger --> setup
    setup --> postgres
    postgres --> test
    test --> coverage
    
    trigger --> dockerBuild
    dockerBuild --> dockerRun
    
    trigger --> nodeSetup
    nodeSetup --> npmInstall
    npmInstall --> npmLint
    npmLint --> npmBuild
```

The workflow runs tests using a matrix strategy that covers:

| Operating System | Architecture | PostgreSQL | Skip Wrapper Tests | Sonic JSON |
|------------------|--------------|------------|-------------------|-----------|
| Ubuntu           | amd64        | Yes        | No                | No        |
| Ubuntu           | 386          | Yes        | Yes               | No        |
| Ubuntu ARM       | arm64        | No         | Yes               | No        |
| macOS            | arm64        | Yes        | Yes               | No        |
| Windows          | amd64        | Yes        | Yes               | No        |
| Ubuntu (Sonic)   | amd64        | Yes        | No                | Yes       |

* Sonic JSON is a high-performance JSON parsing library that's only tested on Linux/amd64 due to compatibility issues

Sources: [.github/workflows/tests.yml:1-184]()

### Linting Workflow

The linting workflow enforces code quality standards using golangci-lint.

```mermaid
flowchart TB
    subgraph "Linting Workflow"
        triggerLint["Push/Pull Request"]
        setupGo["Setup Go 1.24.x"]
        runLinter["Run golangci-lint v2.0.2"]
    end
    
    triggerLint --> setupGo
    setupGo --> runLinter
```

The linter configuration in `.golangci.yml` enables numerous checks including:
- Error checking (errcheck, govet)
- Code style (whitespace, gofumpt)
- Security analysis (gosec)
- Performance optimizations (prealloc)

Sources: [.github/workflows/linter.yml:1-15](), [.golangci.yml:1-204]()

### Protocol Buffer Validation

This workflow validates Protocol Buffer definitions that are used for gRPC communication.

```mermaid
flowchart TB
    subgraph "Protocol Buffer Validation Workflow"
        triggerProto["Push/Pull Request"]
        setupGoProto["Setup Go"]
        installDeps["Install Protocol Buffer Tools"]
        bufSetup["Setup Buf Tool"]
        
        subgraph "Main Protocol Buffer Checks"
            bufGenerate["Generate gRPC Code"]
            bufLint["Lint Protocol Buffers"]
            bufFormat["Check Protocol Buffer Format"]
        end
        
        subgraph "Backtester Protocol Buffer Checks"
            btGenerate["Generate Backtester gRPC Code"]
            btLint["Lint Backtester Protocol Buffers"]
            btFormat["Check Backtester Format"]
        end
    end
    
    triggerProto --> setupGoProto
    setupGoProto --> installDeps
    installDeps --> bufSetup
    
    bufSetup --> bufGenerate
    bufGenerate --> bufLint
    bufLint --> bufFormat
    
    bufFormat --> btGenerate
    btGenerate --> btLint
    btLint --> btFormat
```

The workflow installs necessary tools for protocol buffer validation, including:
- protoc-gen-grpc-gateway
- protoc-gen-openapiv2
- protoc-gen-go
- protoc-gen-go-grpc

Sources: [.github/workflows/proto-lint.yml:1-47]()

## Docker-based Testing

To ensure consistency across environments, the CI pipeline also includes a Docker-based testing workflow.

```mermaid
flowchart TB
    subgraph "Docker Testing Workflow"
        checkout["Checkout Code"]
        setupBuildx["Setup Docker Buildx"]
        cacheRestore["Restore Layer Cache"]
        buildImage["Build Test Image"]
        runTests["Run Tests in Container"]
    end
    
    checkout --> setupBuildx
    setupBuildx --> cacheRestore
    cacheRestore --> buildImage
    buildImage --> runTests
```

The Docker image is defined in `.github/workflows/amd64.Dockerfile` and uses `golang:1.24-alpine` as the base image with necessary build dependencies installed.

Sources: [.github/workflows/tests.yml:121-158](), [.github/workflows/amd64.Dockerfile:1-13]()

## Local Development Tools

Developers can use the project's Makefile to run the same checks locally that are executed in CI.

```mermaid
flowchart TB
    subgraph "Makefile CI Targets"
        direction TB
        all["make all (check + build)"]
        check["make check (linter + test)"]
        linter["make linter"]
        test["make test"]
        build["make build"]
        fmt["make fmt"]
        updateDeps["make update_deps"]
    end
    
    all --> check
    all --> build
    check --> linter
    check --> test
```

The Makefile provides several targets for different CI tasks:

| Target | Description |
|--------|-------------|
| `all` | Run checks and build the binary |
| `check` | Run linter and tests |
| `linter` | Run golangci-lint checks |
| `test` | Run tests with race detection and coverage |
| `build` | Build the binary |
| `fmt` | Format Go code |
| `update_deps` | Update and vendor dependencies |

Sources: [Makefile:1-84]()

## Code Coverage Reporting

The CI pipeline includes code coverage reporting through Codecov:

```mermaid
flowchart TB
    subgraph "Code Coverage Process"
        runTests["Run Tests with -coverprofile"]
        generateReport["Generate Coverage Report"]
        uploadCodecov["Upload to Codecov"]
        displayResults["Display Results on PR"]
    end
    
    runTests --> generateReport
    generateReport --> uploadCodecov
    uploadCodecov --> displayResults
```

Test coverage is captured using Go's built-in coverage tools with the `-coverprofile` flag:

```
go test -race -coverprofile coverage.txt -covermode atomic ./...
```

This data is then uploaded to Codecov for tracking and visualization.

Sources: [.github/workflows/tests.yml:104-119]()

## Platform-Specific Considerations

The CI/CD pipeline handles platform-specific considerations to ensure tests run correctly across all environments:

### Architecture-Specific Settings

- For 386 architecture:
  - Installs gcc-multilib
  - Sets CGO_ENABLED=1
  - Disables race detection tests

- For ARM64:
  - Uses Ubuntu-24.04-arm runner
  - Disables PostgreSQL tests (not supported)

- For macOS:
  - Sets CGO_ENABLED=1

### Sonic JSON Testing

The Sonic JSON library (a high-performance JSON parser) is only tested on Linux/amd64 due to compatibility issues on other platforms. When enabled, it uses a special build tag:

```
GOFLAGS=${GOFLAGS} -tags=sonic_on
```

Sources: [.github/workflows/tests.yml:77-102]()

## Database Testing Setup

For platforms that support database testing, PostgreSQL is automatically set up:

```mermaid
flowchart TB
    subgraph "PostgreSQL Test Setup"
        setupPostgres["Setup PostgreSQL"]
        createTestDB["Create Test Database"]
        configureEnv["Configure Environment Variables"]
        runDBTests["Run Database Tests"]
    end
    
    setupPostgres --> createTestDB
    createTestDB --> configureEnv
    configureEnv --> runDBTests
```

Environment variables are set for database tests:
- PSQL_USER
- PSQL_PASS
- PSQL_HOST
- PSQL_DBNAME
- PSQL_TESTDBNAME
- PSQL_SSLMODE

Sources: [.github/workflows/tests.yml:51-68](), [database/testhelpers/test_helpers.go:1-94]()

## Conclusion

The GoCryptoTrader CI/CD pipeline provides comprehensive validation of code changes through automated testing, linting, and coverage reporting. By running tests across multiple platforms and architectures, it ensures the codebase remains robust and compatible across different environments.

The workflow is designed to catch issues early in the development process, with automated checks running on every push and pull request. This helps maintain high code quality and prevents regressions from being introduced into the codebase.

For more information about the testing framework used in the CI/CD pipeline, see [Testing Framework](#5.2). For information about the common utilities used in tests, see [Common Utilities](#5.3).

Sources: [.github/workflows/tests.yml](), [.github/workflows/linter.yml](), [.github/workflows/proto-lint.yml](), [Makefile]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/amd64.Dockerfile](.github/workflows/amd64.Dockerfile)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.github/workflows/proto-lint.yml](.github/workflows/proto-lint.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.golangci.yml](.golangci.yml)
- [Makefile](Makefile)
- [backtester/engine/setup.go](backtester/engine/setup.go)
- [currency/coinmarketcap/coinmarketcap.go](currency/coinmarketcap/coinmarketcap.go)
- [database/testhelpers/test_helpers.go](database/testhelpers/test_helpers.go)
- [engine/order_manager.go](engine/order_manager.go)
- [engine/order_manager_test.go](engine/order_manager_test.go)
- [engine/order_manager_types.go](engine/order_manager_types.go)
- [exchanges/huobi/huobi.go](exchanges/huobi/huobi.go)
- [exchanges/huobi/huobi_cfutures.go](exchanges/huobi/huobi_cfutures.go)
- [exchanges/huobi/huobi_futures.go](exchanges/huobi/huobi_futures.go)
- [exchanges/huobi/huobi_test.go](exchanges/huobi/huobi_test.go)
- [exchanges/huobi/huobi_types.go](exchanges/huobi/huobi_types.go)
- [exchanges/order/order_test.go](exchanges/order/order_test.go)
- [exchanges/order/order_types.go](exchanges/order/order_types.go)
- [exchanges/order/orders.go](exchanges/order/orders.go)
- [gctscript/vm/vm_test.go](gctscript/vm/vm_test.go)

</details>



This document describes the testing framework and practices used in the GoCryptoTrader repository. It covers how tests are organized, executed, and the various utilities that help maintain code quality. For information about the CI/CD pipeline, see [CI/CD Pipeline](#5.1).

## Overview

GoCryptoTrader employs a comprehensive testing strategy utilizing Go's standard testing package alongside several testing utilities and customized helpers. The codebase relies on both unit and integration tests, with significant emphasis on test coverage across exchange implementations, order management, and core components.

Sources: [.github/workflows/tests.yml:1-184](), [Makefile:22-26]()

## Test Organization

Tests are organized alongside the implementation code following Go's convention, where test files are named with the `_test.go` suffix. Each test file contains test functions that begin with `Test`, benchmark functions that begin with `Benchmark`, and sometimes helper functions.

### Test Directory Structure

```mermaid
flowchart TD
    subgraph "test_structure["Test Structure"]"
        direction LR
        code["Source File (.go)"] --- test["Test File (_test.go)"]
        test --- helpers["Test Helpers"]
        test --- testdata["testdata/ Directory"]
    end
    
    subgraph "helper_packages["Helper Packages"]"
        direction LR
        testValues["sharedtestvalues"] 
        internal["internal/testing/"] 
        internal --- exchange["exchange"]
        internal --- websocket["websocket"]
        internal --- subscriptions["subscriptions"]
    end
```

Sources: [exchanges/huobi/huobi_test.go:1-50](), [exchanges/order/order_test.go:1-30]()

## Test Execution

### Local Test Execution

Tests can be run locally using either the standard Go commands or the project's Makefile:

```bash
# Using go test directly
go test -race ./...

# Using Makefile
make test
```

The Makefile target adds coverage reporting:

```bash
go test $(RACE_FLAG) -coverprofile=coverage.txt -covermode=atomic  ./...
```

Sources: [Makefile:22-26]()

### CI/CD Test Execution

The project uses GitHub Actions for continuous integration testing across multiple platforms and configurations:

```mermaid
flowchart TD
    commit["Git Commit"] --> workflow["GitHub Actions Workflow"]
    
    subgraph "ci_matrix["Test Matrix"]"
        direction TB
        linux_amd64["Ubuntu AMD64<br>PostgreSQL"]
        linux_386["Ubuntu 386<br>PostgreSQL"]
        linux_arm64["Ubuntu ARM64"]
        macos["macOS ARM64<br>PostgreSQL"]
        windows["Windows AMD64<br>PostgreSQL"]
        sonic["Linux AMD64<br>Sonic JSON"]
    end
    
    workflow --> ci_matrix
    ci_matrix --> test["Run Tests<br>go test -race -coverprofile"]
    test --> coverage["Upload Coverage<br>to Codecov"]
```

The CI pipeline runs tests in various configurations including:
- Multiple operating systems (Ubuntu, macOS, Windows)
- Multiple architectures (AMD64, 386, ARM64)
- With and without PostgreSQL database support
- With and without the Sonic JSON encoder

Sources: [.github/workflows/tests.yml:6-117](), [.github/workflows/tests.yml:121-158]()

## Testing Utilities

### Testify Framework

The project extensively uses the [testify](https://github.com/stretchr/testify) framework for assertions and mocks:

```mermaid
flowchart LR
    test["Test Function"] --> assert["assert<br>Soft Assertions"]
    test --> require["require<br>Hard Assertions"]
    
    subgraph "assertion_examples["Common Assertions"]"
        direction TB
        equal["assert.Equal()"]
        errorIs["assert.ErrorIs()"]
        noError["require.NoError()"]
        true["assert.True()"]
        greaterThan["assert.Greater()"]
    end
    
    assert --> assertion_examples
    require --> assertion_examples
```

- `assert` functions continue test execution on failure
- `require` functions stop test execution on failure

Sources: [exchanges/huobi/huobi_test.go:83-88](), [exchanges/order/order_test.go:248-251]()

### Specialized Test Helpers

The codebase includes several specialized test helpers:

1. **Exchange Test Helpers**:
   - `testexch.Setup()` - Configures an exchange for testing
   - `sharedtestvalues.SkipTestIfCredentialsUnset()` - Skips tests requiring credentials

2. **Mocks**:
   - `mockws` - Mock WebSocket implementations
   - Custom mock exchanges that implement the `IBotExchange` interface

3. **Database Test Helpers**:
   - Connection to test databases
   - Migration utilities

Sources: [exchanges/huobi/huobi_test.go:203-211](), [exchanges/huobi/huobi_test.go:868-875]()

## Testing Patterns

### Table-Driven Tests

Table-driven tests are widely used throughout the codebase to test multiple scenarios with a single test function:

```go
// Example pattern (simplified)
func TestSomething(t *testing.T) {
    testCases := []struct {
        name     string
        input    string
        expected string
        err      error
    }{
        {"valid case", "input1", "expected1", nil},
        {"error case", "invalid", "", errors.New("error")},
    }
    
    for _, tc := range testCases {
        t.Run(tc.name, func(t *testing.T) {
            result, err := FunctionUnderTest(tc.input)
            assert.Equal(t, tc.expected, result)
            assert.ErrorIs(t, err, tc.err)
        })
    }
}
```

Sources: [exchanges/order/order_test.go:26-252](), [exchanges/order/order_test.go:870-906]()

### Parallel Test Execution

Most tests are designed to run in parallel to speed up test execution:

```go
func TestSomething(t *testing.T) {
    t.Parallel() // Makes this test run in parallel with other tests
    
    // Test implementation
}
```

Sources: [exchanges/huobi/huobi_test.go:82](), [exchanges/order/order_test.go:26]()

### Benchmarks

The codebase includes benchmarks to measure and track performance:

```go
// BenchmarkFilterOrdersByType benchmark
//
// 392455	      3226 ns/op	   15840 B/op	       5 allocs/op // PREV
// 9486490	       109.5 ns/op	       0 B/op	       0 allocs/op // CURRENT
func BenchmarkFilterOrdersByType(b *testing.B) {
    for b.Loop() {
        FilterOrdersByType(filterOrdersByTypeBenchmark, Limit)
    }
}
```

Benchmark comments often include before/after metrics to track performance improvements.

Sources: [exchanges/order/order_test.go:483-491](), [exchanges/order/order_test.go:535-543](), [exchanges/order/order_test.go:989-995]()

## Test Setup Patterns

### TestMain Function

Many packages use the `TestMain` function for common setup and teardown of tests:

```go
func TestMain(m *testing.M) {
    // Setup before tests
    h.SetDefaults()
    cfg := config.GetConfig()
    err := cfg.LoadConfig("../../testdata/configtest.json", true)
    if err != nil {
        log.Fatal("Huobi load config error", err)
    }
    hConfig, err := cfg.GetExchangeConfig("Huobi")
    if err != nil {
        log.Fatal("Huobi Setup() init error")
    }
    
    // Run tests
    os.Exit(m.Run())
}
```

Sources: [exchanges/huobi/huobi_test.go:58-79]()

### Integration Test Helpers

For integration tests that interact with databases or external services, the codebase provides several helpers:

```mermaid
flowchart TD
    testInit["Test Setup"] --> dbConfig["Database Config"]
    dbConfig --> connect["Connect to Database"]
    connect --> migrate["Run Migrations"]
    migrate --> runTest["Run Tests"]
    runTest --> cleanup["Cleanup Resources"]
    
    subgraph "db_helpers["Database Test Helpers"]"
        direction LR
        connHelper["ConnectToDatabase()"]
        migrateHelper["migrateDB()"]
        closeHelper["CloseDatabase()"]
    end
```

Sources: [database/testhelpers/test_helpers.go:43-78](), [database/testhelpers/test_helpers.go:84-86]()

## Skipping Tests

Tests that require specific conditions (like API credentials) are designed to be skipped when those conditions aren't met:

```go
func TestGetAccountBalance(t *testing.T) {
    t.Parallel()
    sharedtestvalues.SkipTestIfCredentialsUnset(t, h, canManipulateRealOrders)
    
    // Test implementation
}
```

The project uses several skipping mechanisms:
- Environment variable checks (like `SKIP_WRAPPER_CI_TESTS`)
- API credential checks
- Platform-specific skips in CI

Sources: [exchanges/huobi/huobi_test.go:996-1005](), [.github/workflows/tests.yml:78-82]()

## Mock Objects

The codebase implements several mock objects for testing:

```mermaid
flowchart LR
    test["Test"] --> mockExchange["Mock Exchange<br>Implements IBotExchange"]
    test --> mockWS["Mock WebSocket<br>mockws"]
    
    subgraph "mock_exchange_operations["Mock Exchange Operations"]"
        direction TB
        GetOrderInfo["GetOrderInfo()"]
        GetActiveOrders["GetActiveOrders()"]
        CancelOrder["CancelOrder()"]
        ModifyOrder["ModifyOrder()"]
    end
    
    mockExchange --> mock_exchange_operations
```

Custom mock implementations allow testing without actual API calls or with simulated responses.

Sources: [engine/order_manager_test.go:26-160]()

## Code Coverage

Code coverage is an important part of the testing strategy:

1. Local coverage reports can be generated with:
   ```bash
   go test -coverprofile=coverage.txt -covermode=atomic ./...
   ```

2. CI pipeline automatically generates and uploads coverage reports to Codecov.

3. Coverage visualization tools can identify areas needing more tests.

Sources: [.github/workflows/tests.yml:104-111](), [.github/workflows/tests.yml:116-118](), [Makefile:26]()

## Linting

Alongside testing, the project uses extensive linting to maintain code quality:

```mermaid
flowchart TD
    code["Source Code"] --> golangci["golangci-lint"]
    golangci --> linters["Enabled Linters"]
    
    subgraph "linter_types["Linter Categories"]"
        direction TB
        errCheck["Error Checking<br>errcheck"]
        staticAnalysis["Static Analysis<br>staticcheck"]
        style["Style Checks<br>revive, gocritic"]
        security["Security Checks<br>gosec"]
        performance["Performance<br>prealloc"]
    end
    
    linters --> linter_types
```

The project uses golangci-lint with a comprehensive set of linters configured in `.golangci.yml`.

Sources: [.github/workflows/linter.yml:1-15](), [.golangci.yml:6-114]()

## Proto Linting

For protobuf definitions, the project uses a separate linting workflow:

```mermaid
flowchart LR
    proto["Proto Files"] --> bufSetup["buf Setup"]
    bufSetup --> bufGenerate["buf Generate"]
    bufGenerate --> bufLint["buf Lint"]
    bufLint --> bufFormat["buf Format"]
```

This ensures consistent protobuf API definitions.

Sources: [.github/workflows/proto-lint.yml:1-47]()

## Best Practices

The testing framework follows several best practices:

1. **Parallel Testing**: Most tests use `t.Parallel()` to allow concurrent execution
2. **Test Isolation**: Tests are designed to be independent and not rely on each other
3. **Table-Driven Tests**: Testing multiple scenarios with a single test function
4. **Assertions**: Using `require` for critical assertions and `assert` for others
5. **TestMain**: Using `TestMain` for common setup and teardown
6. **Benchmark Comments**: Including before/after metrics in benchmark comments
7. **Selective Test Skipping**: Skipping tests that require specific conditions
8. **Mock Objects**: Using mock objects for external dependencies

By following these practices, the codebase maintains high test quality and coverage while keeping test execution reasonably fast.

Sources: [exchanges/huobi/huobi_test.go:82](), [exchanges/order/order_test.go:26-252](), [exchanges/order/order_test.go:483-491]()

---

# Page: Common Utilities

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/common.go](common/common.go)
- [common/common_test.go](common/common_test.go)
- [portfolio/portfolio.go](portfolio/portfolio.go)
- [portfolio/portfolio_test.go](portfolio/portfolio_test.go)
- [portfolio/portfolio_types.go](portfolio/portfolio_types.go)

</details>



The Common Utilities package provides a centralized collection of helper functions, types, and constants that are used throughout the GoCryptoTrader codebase. These utilities handle common tasks such as HTTP communication, file management, string manipulation, error handling, and data validation, enabling consistent behavior across the application.

The utilities are primarily defined in the `common` package and serve as the foundational building blocks for higher-level functionality in the trading system.

## Overview

```mermaid
flowchart TB
    subgraph "Common Utilities Package"
        HttpUtils["HTTP Utilities"]
        FileUtils["File & Path Utilities"]
        StringUtils["String Utilities"]
        ErrorUtils["Error Handling"]
        CryptoUtils["Crypto Address Utilities"]
        SliceUtils["Collection Utilities"]
        Counter["Thread-safe Counter"]
    end

    subgraph "Core Components"
        Engine["Engine"]
        ExchangeMgr["Exchange Manager"]
        OrderMgr["Order Manager"]
        PortfolioMgr["Portfolio Manager"]
    end

    subgraph "Exchange Implementations"
        REST["REST API Clients"]
        WebSocket["WebSocket Implementations"]
    end

    HttpUtils --> REST
    HttpUtils --> WebSocket
    HttpUtils --> Engine

    FileUtils --> Engine
    FileUtils --> PortfolioMgr

    ErrorUtils --> ExchangeMgr
    ErrorUtils --> OrderMgr
    ErrorUtils --> PortfolioMgr

    CryptoUtils --> PortfolioMgr

    SliceUtils --> ExchangeMgr
    SliceUtils --> PortfolioMgr
    
    StringUtils --> ExchangeMgr
    StringUtils --> PortfolioMgr
    StringUtils --> OrderMgr
```

Sources: [common/common.go:3-28](), [portfolio/portfolio.go:13-17]()

## HTTP Utilities

The HTTP utilities provide a standardized way to interact with external APIs, enabling consistent request handling across different exchange integrations.

### HTTP Client Configuration

The HTTP client can be customized with different timeouts and user agents to ensure efficient communication with external services.

```mermaid
flowchart TB
    subgraph "HTTP Client Management"
        direction LR
        Config["Client Configuration"]
        Client["HTTP Client"]
        UserAgent["User Agent"]
        Request["Request Generation"]
    end

    Config -->|"SetHTTPClientWithTimeout()"| Client
    Config -->|"SetHTTPUserAgent()"| UserAgent
    Config -->|"SetHTTPClient()"| Client
    Client --> Request
    UserAgent --> Request
    Request -->|"SendHTTPRequest()"| ExternalAPI["External APIs"]

    subgraph "Key Functions"
        direction TB
        NewHTTPClientWithTimeout["NewHTTPClientWithTimeout()"]
        SendHTTPRequest["SendHTTPRequest()"]
        EncodeURLValues["EncodeURLValues()"]
    end
```

Sources: [common/common.go:109-159](), [common/common.go:248-309](), [common/common.go:313-319]()

The HTTP client is initialized with sane defaults but can be customized:

- **Timeout Configuration**: Custom timeouts can be set to control connection timeouts and idle connection timeouts
- **User Agent**: Custom user agents can be set to identify the client to external services
- **Thread Safety**: HTTP client management is implemented in a thread-safe manner using mutex locks

Key functions include:

| Function | Description |
|----------|-------------|
| `SetHTTPClientWithTimeout` | Sets a new HTTP client with a specified timeout |
| `SetHTTPUserAgent` | Sets the user agent for HTTP requests |
| `SetHTTPClient` | Sets a completely custom HTTP client |
| `NewHTTPClientWithTimeout` | Creates a new HTTP client with specified timeout |
| `SendHTTPRequest` | Sends an HTTP request and returns the response body |
| `EncodeURLValues` | Concatenates URL values onto a URL string |

Sources: [common/common.go:109-159](), [common/common.go:248-309]()

## File and Path Utilities

File and path utilities handle common operations related to file system interaction, such as path manipulation, directory creation, and permission management.

```mermaid
flowchart LR
    subgraph "File and Path Operations"
        GetExecutablePath["GetExecutablePath()"]
        GetDefaultDataDir["GetDefaultDataDir()"]
        CreateDir["CreateDir()"]
        ChangePermission["ChangePermission()"]
    end

    subgraph "Path Manipulation"
        ExtractHost["ExtractHost()"]
        ExtractPort["ExtractPort()"]
        GetURIPath["GetURIPath()"]
    end

    GetExecutablePath --> AppInit["Application Initialization"]
    GetDefaultDataDir --> ConfigDir["Configuration Directory"]
    ConfigDir --> CreateDir
    CreateDir --> ChangePermission
    
    ExtractHost --> NetworkOps["Network Operations"]
    ExtractPort --> NetworkOps
    GetURIPath --> APIRequests["API Requests"]
```

Sources: [common/common.go:322-404]()

Key path-related functions:

| Function | Description |
|----------|-------------|
| `GetExecutablePath` | Returns the executable's launch path |
| `GetDefaultDataDir` | Returns the default data directory based on OS |
| `CreateDir` | Creates a directory if it doesn't exist |
| `ChangePermission` | Changes permissions on files and directories |
| `ExtractHost` | Extracts hostname from an address string |
| `ExtractPort` | Extracts port from an address string |
| `GetURIPath` | Returns the path of a URL given a URI |

Sources: [common/common.go:322-404]()

## String and Text Utilities

String utilities provide various functions for string manipulation, validation, and formatting.

```mermaid
flowchart TB
    subgraph "String Utilities"
        StringCompare["String Comparison"]
        StringFormat["String Formatting"]
        StringValidation["String Validation"]
        RandomGen["Random String Generation"]
    end

    subgraph "String Comparison"
        StringSliceContains["StringSliceContains()"]
        StringSliceCompareInsensitive["StringSliceCompareInsensitive()"]
        StringSliceContainsInsensitive["StringSliceContainsInsensitive()"]
    end

    subgraph "String Formatting"
        AddPaddingOnUpperCase["AddPaddingOnUpperCase()"]
        IsEnabled["IsEnabled()"]
    end

    subgraph "String Validation"
        MatchesEmailPattern["MatchesEmailPattern()"]
        YesOrNo["YesOrNo()"]
    end

    subgraph "Random Generation"
        GenerateRandomString["GenerateRandomString()"]
    end

    StringCompare --> StringSliceContains
    StringCompare --> StringSliceCompareInsensitive
    StringCompare --> StringSliceContainsInsensitive
    
    StringFormat --> AddPaddingOnUpperCase
    StringFormat --> IsEnabled
    
    StringValidation --> MatchesEmailPattern
    StringValidation --> YesOrNo
    
    RandomGen --> GenerateRandomString
```

Sources: [common/common.go:101-107](), [common/common.go:179-207](), [common/common.go:239-246](), [common/common.go:405-435](), [common/common.go:602-624]()

Key string utility functions:

| Function | Description |
|----------|-------------|
| `StringSliceContains` | Checks if a string slice contains a substring (case sensitive) |
| `StringSliceCompareInsensitive` | Checks if a string slice contains an exact match (case insensitive) |
| `StringSliceContainsInsensitive` | Checks if a string slice contains a substring (case insensitive) |
| `AddPaddingOnUpperCase` | Adds padding to a string at uppercase letter boundaries |
| `IsEnabled` | Converts a boolean to "Enabled" or "Disabled" string |
| `MatchesEmailPattern` | Validates an email address format |
| `YesOrNo` | Checks if input is "y" or "yes" (case insensitive) |
| `GenerateRandomString` | Generates a random string with specified characters and length |

Sources: [common/common.go:101-107](), [common/common.go:179-207](), [common/common.go:239-246](), [common/common.go:405-435](), [common/common.go:602-624]()

## Error Handling Utilities

The error handling utilities provide mechanisms for collecting, combining, and filtering errors in a consistent manner.

```mermaid
flowchart TB
    subgraph "Error Handling Flow"
        AppendError["AppendError()"]
        ExcludeError["ExcludeError()"]
        ErrorCollector["ErrorCollector{C, Wg}"]
        MultiError["multiError{errs[]}"]
        FmtError["fmtError{errs[], msg}"]
        NilGuard["NilGuard()"]
    end
    
    Error1["Error 1"] --> AppendError
    Error2["Error 2"] --> AppendError
    AppendError --> MultiError
    MultiError --> ExcludeError
    ExcludeError --> FilteredError["Filtered Error"]
    
    goroutine1["Goroutine 1"] --> ErrorCollector
    goroutine2["Goroutine 2"] --> ErrorCollector
    goroutine3["Goroutine 3"] --> ErrorCollector
    ErrorCollector -->|"Collect()"| CombinedError["Combined Error"]
    
    Ptr1["*pointer1"] --> NilGuard
    Ptr2["*pointer2"] --> NilGuard
    NilGuard -->|"ptr == nil"| ErrNilPointer["ErrNilPointer"]
```

Sources: [common/common.go:438-578](), [common/common.go:85-99]()

The error utilities consist of several components:

1. **Error Types**:
   - `multiError`: Holds multiple errors as a slice
   - `fmtError`: Holds a formatted message and the errors that formatted it

2. **Error Manipulation Functions**:
   - `AppendError`: Appends an error to a list of existing errors
   - `ExcludeError`: Returns a new error excluding any errors matching a specified error
   - `NilGuard`: Returns an error if any of the provided pointers are nil

3. **Concurrent Error Collection**:
   - `ErrorCollector`: Allows collecting errors from concurrent goroutines
   - `CollectErrors`: Returns an ErrorCollector with WaitGroup and Channel buffer
   - `Collect`: Waits for all goroutines to complete and returns a combined error

Sources: [common/common.go:438-578](), [common/common.go:85-99]()

The error handling system is designed to make error management more ergonomic, with functions to combine multiple errors and filter out specific errors when needed.

## Cryptocurrency Utilities

Cryptocurrency utilities provide functions for validating and working with cryptocurrency addresses and related operations.

```mermaid
flowchart TB
    subgraph "Crypto Address Validation"
        IsValidCryptoAddress["IsValidCryptoAddress()"]
        BTC["BTC Address Pattern"]
        LTC["LTC Address Pattern"]
        ETH["ETH Address Pattern"]
    end
    
    Address["Cryptocurrency Address"] --> IsValidCryptoAddress
    IsValidCryptoAddress --> BTC
    IsValidCryptoAddress --> LTC
    IsValidCryptoAddress --> ETH
    
    BTC -->|"Valid"| ValidBTC["Valid BTC Address"]
    BTC -->|"Invalid"| InvalidBTC["Invalid Address Error"]
    
    LTC -->|"Valid"| ValidLTC["Valid LTC Address"]
    LTC -->|"Invalid"| InvalidLTC["Invalid Address Error"]
    
    ETH -->|"Valid"| ValidETH["Valid ETH Address"]
    ETH -->|"Invalid"| InvalidETH["Invalid Address Error"]
```

Sources: [common/common.go:210-236]()

The `IsValidCryptoAddress` function validates cryptocurrency addresses against known patterns:

- **Bitcoin (BTC)**: Supports legacy, SegWit, and Bech32 address formats
- **Litecoin (LTC)**: Validates Litecoin address formats
- **Ethereum (ETH)**: Validates Ethereum address format (0x followed by 40 hex characters)

This validation is used in the portfolio management system to verify addresses before performing operations like balance retrieval.

Sources: [common/common.go:210-236](), [portfolio/portfolio.go:46-47](), [portfolio/portfolio.go:72-73]()

## Collection Utilities

Collection utilities provide functions for manipulating and processing collections like slices and maps.

```mermaid
flowchart TB
    subgraph "Collection Utilities"
        SliceDifference["SliceDifference()"]
        Batch["Batch()"]
        SortStrings["SortStrings()"]
        Counter["Counter{n}"]
    end
    
    Slice1["Slice 1"] --> SliceDifference
    Slice2["Slice 2"] --> SliceDifference
    SliceDifference --> DiffSlice["Elements in one slice but not both"]
    
    LargeSlice["Large Slice"] --> Batch
    Batch -->|"batchSize"| Batch1["Batch 1"]
    Batch -->|"batchSize"| Batch2["Batch 2"]
    Batch -->|"batchSize"| BatchN["Batch N"]
    
    UnsortedStrings["Unsorted Strings"] --> SortStrings
    SortStrings --> SortedStrings["Sorted Strings"]
    
    Counter -->|"IncrementAndGet()"| NextID["Next Unique ID"]
```

Sources: [common/common.go:162-682]()

Key collection utility functions:

| Function | Description |
|----------|-------------|
| `SliceDifference` | Returns elements that are in one slice but not both |
| `Batch` | Divides a slice into batches of specified size |
| `SortStrings` | Sorts a slice of fmt.Stringer implementers |
| `Counter` | Thread-safe counter for generating unique IDs |

Sources: [common/common.go:162-176](), [common/common.go:639-657](), [common/common.go:660-666](), [common/common.go:669-682]()

## Time and Date Utilities

The common package provides utilities for working with time and date values, particularly for validating time ranges.

```mermaid
flowchart LR
    subgraph "Time Validation"
        StartEndTimeCheck["StartEndTimeCheck()"]
        Start["Start Time"] --> StartEndTimeCheck
        End["End Time"] --> StartEndTimeCheck
    end
    
    StartEndTimeCheck -->|"start.IsZero()"| ErrDateUnset["ErrDateUnset"]
    StartEndTimeCheck -->|"end.IsZero()"| ErrDateUnset
    StartEndTimeCheck -->|"start.After(end)"| ErrStartAfterEnd["ErrStartAfterEnd"]
    StartEndTimeCheck -->|"start.Equal(end)"| ErrStartEqualsEnd["ErrStartEqualsEnd"]
    StartEndTimeCheck -->|"start.After(time.Now())"| ErrStartAfterTimeNow["ErrStartAfterTimeNow"]
    StartEndTimeCheck -->|"Valid Range"| Valid["Valid Time Range"]
```

Sources: [common/common.go:580-600]()

The `StartEndTimeCheck` function performs several validations on start and end times:

1. Checks if either time is zero/unset
2. Ensures start time is before end time
3. Ensures start and end times are not equal
4. Ensures start time is not in the future

This is particularly useful in various parts of the codebase that need to work with time ranges, such as fetching historical trade data.

Sources: [common/common.go:580-600]()

## Usage Examples

### HTTP Request Example

```go
// Example of sending an HTTP request to an exchange API
headers := make(map[string]string)
headers["Content-Type"] = "application/json"

response, err := common.SendHTTPRequest(
    context.Background(),
    http.MethodGet,
    "https://api.exchange.com/markets",
    headers,
    nil,
    false
)
```

### Error Handling Example

```go
// Collecting errors from multiple operations
collector := common.CollectErrors(3)

// In goroutine 1
go func() {
    if err := doSomething(); err != nil {
        collector.C <- err
    } else {
        collector.C <- nil
    }
    collector.Wg.Done()
}()

// Repeat for other goroutines...

// Collect all errors
if err := collector.Collect(); err != nil {
    log.Error(err)
}
```

### Crypto Address Validation Example

```go
// Validating a Bitcoin address
if err := common.IsValidCryptoAddress("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa", "btc"); err != nil {
    log.Error("Invalid Bitcoin address:", err)
}
```

## Integration with Other Systems

The common utilities package is extensively used throughout the GoCryptoTrader system. Here are some examples of how it integrates with other components:

1. **Portfolio Management**: Uses crypto address validation, HTTP utilities for retrieving balances, and error handling for combining errors from multiple API calls.

2. **Exchange Implementations**: Use HTTP utilities for communicating with exchange APIs, error handling for managing API errors, and string utilities for processing responses.

3. **Engine**: Uses file utilities for configuration management and HTTP utilities for communication with external services.

The utilities provide a consistent foundation for the entire system, ensuring that common operations are performed consistently and reliably across all components.

Sources: [portfolio/portfolio.go:46-47](), [portfolio/portfolio.go:57-67](), [portfolio/portfolio.go:319-327]()