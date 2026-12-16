<!-- source: DeepWiki mcp.deepwiki.com · repo thrasher-corp/gocryptotrader · page 1 Overview · fetched 2026-11-12 -->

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

