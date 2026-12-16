<!-- source: DeepWiki mcp.deepwiki.com · repo askmike/gekko · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gekko.js](gekko.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins.js](plugins.js)
- [plugins/blotter.js](plugins/blotter.js)
- [sample-config.js](sample-config.js)

</details>



This document provides a comprehensive introduction to Gekko, an open-source Bitcoin trading bot platform designed for cryptocurrency technical analysis, backtesting, and automated trading. Gekko connects to popular cryptocurrency exchanges, allowing users to implement custom trading strategies and execute trades both in simulation and live environments.

Sources: [package.json:1-60](), [README.md:17-26]()

## What is Gekko?

Gekko is a Node.js application that enables automated cryptocurrency trading and strategy backtesting. It's designed with a modular architecture that separates market data collection, strategy execution, and trade execution into distinct components. The system can operate in multiple modes:

- **Backtesting Mode**: Test trading strategies against historical data
- **Paper Trading Mode**: Simulate trading in real-time without using real funds
- **Live Trading Mode**: Execute actual trades on supported cryptocurrency exchanges

Gekko comes with a web-based interface for configuration and monitoring, as well as a command-line interface for more advanced users.

Sources: [gekko.js:1-21](), [sample-config.js:1-9]()

## System Architecture

Gekko uses an event-driven, plugin-based architecture to process market data, execute trading strategies, and perform trades. Below is a high-level overview of the system:

### Core System Components

```mermaid
graph TD
    subgraph "Core Components"
        GekkoJS["gekko.js (Main Entry Point)"]
        Pipeline["Pipeline"]
        GekkoStream["GekkoStream"]
        Market["Market"]
        Config["Configuration"]
    end
    
    subgraph "Exchange Interface"
        ExchangeWrappers["Exchange Wrappers"]
        GekkoBroker["Gekko Broker"]
        OrderManager["Order Manager"]
    end
    
    subgraph "Trading Logic"
        TradingAdvisor["Trading Advisor"]
        BaseTradingMethod["Base Trading Method"]
        Strategies["Trading Strategies"]
        Indicators["Technical Indicators"]
    end
    
    subgraph "Data Storage"
        DataImporters["Data Importers"]
        Databases["Database Adapters"]
        CandleStore["Candle Storage"]
    end
    
    subgraph "User Interface"
        WebServer["Web Server (Koa)"]
        VueUI["Vue.js UI"]
        API["REST API"]
        WebSockets["WebSockets"]
    end
    
    GekkoJS --> Config
    GekkoJS --> Pipeline
    Pipeline --> Market
    Pipeline --> GekkoStream
    
    Market --> ExchangeWrappers
    ExchangeWrappers --> GekkoBroker
    GekkoBroker --> OrderManager
    
    GekkoStream --> TradingAdvisor
    TradingAdvisor --> BaseTradingMethod
    BaseTradingMethod --> Strategies
    Strategies --> Indicators
    
    Market --> DataImporters
    DataImporters --> Databases
    CandleStore --> Databases
    
    GekkoJS --> WebServer
    WebServer --> VueUI
    WebServer --> API
    WebServer --> WebSockets
```

Sources: [gekko.js:34-62](), [sample-config.js:10-33]()

## Data Flow Through The System

The following diagram shows how data flows through Gekko from market sources to trading decisions:

```mermaid
flowchart LR
    subgraph "Data Sources"
        Exchange["Exchange APIs"]
        LocalDB["Local Database"]
    end
    
    subgraph "Data Processing"
        Importer["Exchange Importer"]
        MarketFetcher["Market Fetcher"]
        TradeBatcher["Trade Batcher"]
        CandleBatcher["Candle Batcher"]
    end
    
    subgraph "Trading Logic"
        TradingAdvisor["Trading Advisor"]
        Strategy["Strategy"]
        Indicators["Indicators (Native/TA-Lib/Tulip)"]
    end
    
    subgraph "Trading Execution"
        PaperTrader["Paper Trader"]
        Trader["Live Trader"]
        GekkoBroker["Gekko Broker"]
    end
    
    Exchange --> Importer
    Exchange --> MarketFetcher
    Importer --> LocalDB
    
    MarketFetcher --> TradeBatcher
    TradeBatcher --> CandleBatcher
    LocalDB --> CandleBatcher
    
    CandleBatcher --> TradingAdvisor
    TradingAdvisor --> Strategy
    Strategy <--> Indicators
    
    Strategy -- "advice()" --> PaperTrader
    Strategy -- "advice()" --> Trader
    Trader --> GekkoBroker
    GekkoBroker --> Exchange
```

Sources: [sample-config.js:26-50](), [plugins.js:39-151]()

## Plugin System

Gekko is highly extensible through its plugin system. Plugins handle specific functions like trading, data storage, notifications, and analysis. They are loaded based on the configuration and the mode of operation.

### Plugin Architecture

```mermaid
graph TD
    subgraph "Core System"
        Pipeline["Pipeline"]
        Market["Market"]
        GekkoStream["Gekko Stream"]
    end
    
    subgraph "Plugin Categories"
        subgraph "Input Plugins"
            CandleWriter["Candle Writer"]
            TradingAdvisor["Trading Advisor"]
        end
        
        subgraph "Processing Plugins"
            PaperTrader["Paper Trader"]
            Trader["Trader"]
        end
        
        subgraph "Output Plugins"
            PerformanceAnalyzer["Performance Analyzer"]
            Notifiers["Notification Plugins"]
        end
    end
    
    Pipeline --> Market
    Market --> GekkoStream
    GekkoStream --> CandleWriter
    GekkoStream --> TradingAdvisor
    
    TradingAdvisor --> PaperTrader
    TradingAdvisor --> Trader
    
    PaperTrader --> PerformanceAnalyzer
    Trader --> PerformanceAnalyzer
    
    PerformanceAnalyzer --> Notifiers
    
    subgraph "Notification Examples"
        Notifiers --> Telegram["Telegram Bot"]
        Notifiers --> Email["Mailer"]
        Notifiers --> Slack["Slack"]
        Notifiers --> Twitter["Twitter"]
        Notifiers --> IFTTT["IFTTT"]
    end
```

Sources: [plugins.js:1-261](), [sample-config.js:59-263]()

### Available Plugins

Gekko includes numerous plugins that extend its functionality:

| Plugin Category | Examples | Purpose |
|-----------------|----------|---------|
| Data Management | Candle Writer, Candle Uploader | Store or upload market data |
| Trading | Trading Advisor, Paper Trader, Trader | Calculate advice and execute trades |
| Performance | Performance Analyzer | Analyze trading results |
| Notification | Mailer, Telegram, Slack, Twitter | Send notifications about trades |
| Reporting | Blotter, Advice Logger, Event Logger | Log trades and events |

Sources: [plugins.js:28-258](), [sample-config.js:60-290]()

## Exchange Integration

Gekko abstracts cryptocurrency exchange interactions through a common interface, allowing strategies to work across multiple exchanges without modification.

### Exchange Integration Architecture

```mermaid
classDiagram
    class Exchange {
        <<interface>>
        +getCapabilities() static
        +getTrades(since, callback, descending)
        +getTicker(callback)
        +getFee(callback)
        +getPortfolio(callback)
        +buy(amount, price, callback)
        +sell(amount, price, callback)
        +getOrder(order, callback)
        +checkOrder(order, callback)
        +cancelOrder(order, callback)
        +roundPrice(rawPrice)
        +roundAmount(rawAmount)
    }
    
    class GekkoBroker {
        -api
        -portfolio
        -orders
        +createOrder()
        +sync()
        +setTicker()
        +isValidOrder()
    }
    
    class ExchangeWrappers {
        +Binance
        +Bitfinex
        +GDAX
        +Kraken
        +Poloniex
        +Others...
    }
    
    Exchange <|-- ExchangeWrappers
    GekkoBroker o-- Exchange : uses
```

Sources: [sample-config.js:83-92]()

## Configuration System

Gekko is configured through a JavaScript configuration file that defines all aspects of the system's operation:

```mermaid
graph TD
    subgraph "Configuration"
        WatchConfig["Watch Configuration"]
        TraderConfig["Trading Advisor Configuration"]
        PluginConfig["Plugin Configuration"]
        AdapterConfig["Database Adapter Configuration"]
        BacktestConfig["Backtest Configuration"]
        ImporterConfig["Importer Configuration"]
        StrategyConfig["Strategy-specific Configuration"]
    end
    
    subgraph "System Components"
        Market["Market"]
        TradingAdvisor["Trading Advisor"]
        Plugins["Plugins"]
        Database["Database Adapters"]
        Backtest["Backtest Module"]
        Importer["Importer Module"]
        Strategies["Trading Strategies"]
    end
    
    WatchConfig --> Market
    TraderConfig --> TradingAdvisor
    PluginConfig --> Plugins
    AdapterConfig --> Database
    BacktestConfig --> Backtest
    ImporterConfig --> Importer
    StrategyConfig --> Strategies
```

Sources: [sample-config.js:10-537]()

## Operational Modes

Gekko operates in several distinct modes:

### Backtesting Mode
In this mode, Gekko tests trading strategies against historical market data to evaluate performance without risking real funds. The backtest results can be analyzed through the Performance Analyzer plugin.

### Paper Trading Mode
Paper trading simulates real-time trading without executing actual trades. This mode is useful for testing strategies in current market conditions without financial risk.

### Live Trading Mode
In live trading mode, Gekko connects to exchanges and executes real trades based on the configured strategy. This requires API keys from the exchange and careful configuration.

### Import Mode
This mode is used to collect and store historical market data for later use in backtesting.

Sources: [sample-config.js:340-365](), [gekko.js:46-62]()

## Trading Strategy System

Trading strategies are the core of Gekko's decision-making process. The Trading Advisor plugin manages strategies and their indicators:

```mermaid
sequenceDiagram
    participant Market
    participant TradingAdvisor
    participant CandleBatcher
    participant Strategy
    participant Indicators
    participant Trader
    
    Market->>TradingAdvisor: emit "candle"
    TradingAdvisor->>CandleBatcher: write([candle])
    
    alt If batch complete
        CandleBatcher->>TradingAdvisor: emit "candle"
        TradingAdvisor->>Strategy: tick(candle)
        Strategy->>Indicators: update(candle)
        
        alt If warmup completed
            Strategy->>Strategy: check(candle)
            Strategy->>TradingAdvisor: emit "advice"
            TradingAdvisor->>Trader: processAdvice(advice)
        end
    end
```

Sources: [sample-config.js:28-50](), [sample-config.js:372-503]()

## Gekko's User Interface

Gekko provides a web-based user interface for configuration, monitoring, and analysis:

```mermaid
graph TD
    subgraph "Client Side"
        VueUI["Vue.js UI"]
        VueComponents["Vue Components"]
        VueRouter["Vue Router"]
        VuexStore["Vuex Store"]
        WebSocketClient["WebSocket Client"]
    end
    
    subgraph "Server Side"
        WebServer["Web Server (Koa)"]
        APIRoutes["API Routes"]
        WebSocketServer["WebSocket Server"]
        GekkoManager["Gekko Manager"]
    end
    
    VueUI --> VueComponents
    VueUI --> VueRouter
    VueUI --> VuexStore
    VuexStore <--> WebSocketClient
    
    WebSocketClient <--> WebSocketServer
    
    WebServer --> APIRoutes
    WebServer --> WebSocketServer
    
    APIRoutes --> GekkoManager
    GekkoManager --> WebSocketServer
```

Sources: [gekko.js:42-44]()

## Summary

Gekko is a comprehensive cryptocurrency trading platform with a modular, event-driven architecture. Its plugin system allows for extensive customization and extension, while its exchange abstraction layer enables strategy reuse across multiple exchanges. The system supports backtesting, paper trading, and live trading, making it suitable for both strategy development and actual trading.

For detailed information about specific aspects of Gekko, please refer to the following pages:
- For installation and configuration, see [Getting Started](#2)
- For detailed explanation of the core architecture, see [Core Architecture](#3)
- For exchange integration details, see [Exchange Integration](#4)
- For information about trading strategies, see [Trading Strategies](#5)
- For plugin system details, see [Plugin System](#6)

Sources: [README.md:25-36](), [gekko.js:3-10]()

---

