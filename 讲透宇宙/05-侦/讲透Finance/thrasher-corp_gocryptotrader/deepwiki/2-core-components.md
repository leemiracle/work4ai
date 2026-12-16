<!-- source: DeepWiki mcp.deepwiki.com · repo thrasher-corp/gocryptotrader · page 2 Core Components · fetched 2026-11-12 -->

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

