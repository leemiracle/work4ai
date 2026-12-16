<!-- source: DeepWiki mcp.deepwiki.com · repo askmike/gekko · page 3 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/internals/events.md](docs/internals/events.md)
- [gekko.js](gekko.js)
- [plugins/eventLogger.js](plugins/eventLogger.js)
- [plugins/tradingAdvisor/baseTradingMethod.js](plugins/tradingAdvisor/baseTradingMethod.js)
- [plugins/tradingAdvisor/tradingAdvisor.js](plugins/tradingAdvisor/tradingAdvisor.js)
- [subscriptions.js](subscriptions.js)

</details>



## Purpose and Scope

This document describes the core architecture of Gekko, a Bitcoin trading bot that supports multiple exchanges, strategies, and modes of operation. It explains how data flows through the system, how components communicate with each other, and the main architectural patterns used. For information about configuring and running Gekko, see [Getting Started](#2), and for details on extending Gekko, see [Extending Gekko](#10).

## Overview

Gekko is built on a modular, event-driven architecture. The main components include:

1. **Core Pipeline**: Handles data flow through the system
2. **Event System**: Enables communication between components
3. **Market Data Management**: Processes market data from exchanges
4. **Trading Advisor**: Evaluates strategies and generates advice
5. **Plugin System**: Enables extensibility through plugins

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Core Components"
        GekkoJS["gekko.js (Main Entry Point)"]
        Pipeline["Pipeline"]
        GekkoStream["GekkoStream"]
        MarketManager["Market"]
        Config["Configuration"]
    end
    
    subgraph "Event System"
        EventEmitter["Event Emitter"]
        EventSubscriptions["Subscriptions System"]
    end
    
    subgraph "Trading Logic"
        TradingAdvisor["TradingAdvisor"]
        BaseTradingMethod["BaseTradingMethod"]
        Strategies["Trading Strategies"]
        Indicators["Technical Indicators"]
    end
    
    subgraph "Market Interface"
        MarketFetcher["Market Fetcher"]
        CandleBatcher["Candle Batcher"]
    end
    
    subgraph "Plugins"
        Trader["Trader"]
        PaperTrader["Paper Trader"]
        PerformanceAnalyzer["Performance Analyzer"]
    end
    
    GekkoJS -->|initializes| Config
    GekkoJS -->|creates| Pipeline
    Pipeline -->|manages| MarketManager
    Pipeline -->|creates| GekkoStream
    GekkoStream -->|flows through| EventEmitter
    
    MarketManager -->|produces| MarketFetcher
    MarketFetcher -->|emits candles| EventEmitter
    
    EventEmitter -->|propagates events| EventSubscriptions
    EventSubscriptions -->|routes to| TradingAdvisor
    EventSubscriptions -->|routes to| Plugins
    
    TradingAdvisor -->|uses| CandleBatcher
    TradingAdvisor -->|wraps| BaseTradingMethod
    BaseTradingMethod -->|implements| Strategies
    Strategies -->|use| Indicators
    
    Strategies -->|emit advice| EventEmitter
    EventEmitter -->|routes advice to| Trader
    EventEmitter -->|routes advice to| PaperTrader
    Trader -->|emits results| EventEmitter
    PaperTrader -->|emits results| EventEmitter
    EventEmitter -->|routes performance data to| PerformanceAnalyzer
```

Sources: [gekko.js:21-62](), [plugins/tradingAdvisor/tradingAdvisor.js:1-122](), [subscriptions.js:1-114]()

## Pipeline Architecture

The Pipeline is the backbone of Gekko, responsible for processing data from market sources through various components. The flow starts from the main entry point `gekko.js` which creates and configures the pipeline.

### Pipeline Data Flow

```mermaid
flowchart LR
    subgraph "Data Sources"
        Exchange["Exchange APIs"]
        LocalDB["Local Database"]
    end
    
    subgraph "Pipeline Components"
        Market["Market"]
        MarketFetcher["Market Fetcher"]
        CandleBatcher["Candle Batcher"]
        GekkoStream["Gekko Stream"]
    end
    
    subgraph "Consumers"
        TradingAdvisor["Trading Advisor"]
        OtherPlugins["Other Plugins"]
    end
    
    Exchange -->|raw data| Market
    LocalDB -->|historical data| Market
    
    Market -->|1m candles| MarketFetcher
    MarketFetcher -->|candle events| GekkoStream
    GekkoStream -->|1m candles| CandleBatcher
    
    CandleBatcher -->|strategy timeframe candles| TradingAdvisor
    GekkoStream -->|events| OtherPlugins
```

The Pipeline process works as follows:

1. **Initialization**: `gekko.js` creates the pipeline with a configuration and mode
2. **Market Data Acquisition**: Market component fetches data from exchanges or local databases
3. **Candle Processing**: Market data is converted into standardized 1-minute candles
4. **Candle Batching**: For strategies requiring larger timeframes, candles are batched (e.g., into 5m, 15m, or 1h candles)
5. **Event Distribution**: Processed data is emitted as events to various subscribers

Sources: [gekko.js:46-62](), [plugins/tradingAdvisor/tradingAdvisor.js:19-35]()

## Event System

Gekko operates on an event-driven architecture, where components communicate by emitting and subscribing to events. This approach provides loose coupling between components and makes the system highly extensible.

### Event System Architecture

```mermaid
graph TD
    subgraph "Event Emitters"
        Market["Market"]
        TradingAdvisor["Trading Advisor"]
        Trader["Trader"]
        PaperTrader["Paper Trader"]
        PerformanceAnalyzer["Performance Analyzer"]
    end
    
    subgraph "Event Subscription System"
        Subscriptions["subscriptions.js"]
    end
    
    subgraph "Event Handlers"
        Plugin1["Plugin 1"]
        Plugin2["Plugin 2"]
        PluginN["Plugin N"]
    end
    
    Market -->|"emits(candle, marketUpdate, etc.)"| Subscriptions
    TradingAdvisor -->|"emits(advice, stratUpdate, etc.)"| Subscriptions
    Trader -->|"emits(tradeCompleted, portfolioChange, etc.)"| Subscriptions
    PaperTrader -->|"emits(tradeCompleted, portfolioChange, etc.)"| Subscriptions
    PerformanceAnalyzer -->|"emits(performanceReport, roundtrip, etc.)"| Subscriptions
    
    Subscriptions -->|"routes to processCandle()"| Plugin1
    Subscriptions -->|"routes to processAdvice()"| Plugin2
    Subscriptions -->|"routes to process*()"| PluginN
```

Key events in the system include:

| Event | Emitter | Purpose |
|-------|---------|---------|
| `candle` | Market | Provides market data in candle format |
| `stratWarmupCompleted` | TradingAdvisor | Signals that strategy has enough data to operate |
| `advice` | TradingAdvisor | Trading signal (long/short) from strategy |
| `stratUpdate` | TradingAdvisor | Updates on strategy indicators |
| `tradeInitiated` | Trader/PaperTrader | Signals that a trade is being executed |
| `tradeCompleted` | Trader/PaperTrader | Details of a completed trade |
| `portfolioChange` | Trader/PaperTrader | Updates to portfolio content |
| `performanceReport` | PerformanceAnalyzer | Trading performance summary |

The subscription system maps events to handler methods in plugins. When an event is emitted, the system finds all plugins that have registered to handle that event and calls their corresponding handler methods.

Sources: [docs/internals/events.md:1-359](), [subscriptions.js:1-114](), [plugins/eventLogger.js:1-20]()

## Market Data Management

The Market component is responsible for collecting, processing, and distributing market data. It can obtain data from live exchanges or historical databases, convert it to a standardized format, and emit it as events.

### Market Data Flow

```mermaid
sequenceDiagram
    participant Exchange as "Exchange API"
    participant Market as "Market"
    participant MarketFetcher as "MarketFetcher"
    participant GekkoStream as "GekkoStream"
    participant CandleBatcher as "CandleBatcher"
    participant TradingAdvisor as "TradingAdvisor"
    participant Strategy as "Strategy"
    
    Exchange->>Market: Raw trade data
    Market->>MarketFetcher: Process data
    MarketFetcher->>GekkoStream: emit 'candle' event
    GekkoStream->>TradingAdvisor: processCandle(candle)
    TradingAdvisor->>CandleBatcher: write([candle])
    
    Note over CandleBatcher: Accumulates candles until batch complete
    
    CandleBatcher->>TradingAdvisor: emit 'candle' (batched)
    TradingAdvisor->>Strategy: tick(candle)
    
    Note over Strategy: Processes candle with indicators
    
    Strategy->>TradingAdvisor: emit 'advice' (optional)
```

The Market Data Management process involves:

1. **Data Acquisition**: The Market component fetches data from an exchange or database
2. **Normalization**: Data is converted into standardized candles with open, high, low, close, volume
3. **Emission**: Candles are emitted as events
4. **Batching**: For strategies requiring larger timeframes, the CandleBatcher aggregates candles
5. **Processing**: Batched candles are sent to the TradingAdvisor and then to the Strategy

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:78-104]()

## Trading Advisor System

The Trading Advisor is responsible for loading the configured trading strategy, processing candles, and relaying trading advice to other components. It uses a strategy wrapper (BaseTradingMethod) that provides a common interface for all strategies.

### Trading Advisor Architecture

```mermaid
classDiagram
    class TradingAdvisor {
        -strategy
        -batcher
        -strategyName
        +processCandle(candle)
        +emitStratCandle(candle)
        +relayAdvice(advice)
    }
    
    class BaseTradingMethod {
        -indicators
        -requiredHistory
        -age
        +addIndicator(name, type, parameters)
        +addTalibIndicator(name, type, parameters)
        +addTulipIndicator(name, type, parameters)
        +update(candle)
        +tick(candle)
        +check(candle)
        +advice(direction)
    }
    
    class Strategy {
        +init()
        +check(candle)
        +update(candle)
    }
    
    class CandleBatcher {
        -size
        -candles
        +write(candles)
        +flush()
    }
    
    TradingAdvisor --> BaseTradingMethod : creates
    BaseTradingMethod <|-- Strategy : extends
    TradingAdvisor --> CandleBatcher : uses
```

The Trading Advisor workflow:

1. **Strategy Loading**: The configured strategy is loaded and wrapped with BaseTradingMethod
2. **Candle Processing**: 1-minute candles from Market are batched to the strategy's timeframe
3. **Strategy Execution**: Batched candles are passed to the strategy for analysis
4. **Advice Relaying**: When the strategy makes a trading decision, it's relayed as an advice event
5. **Event Subscription**: Other components (like Trader or PaperTrader) act on the advice

Each strategy can use various technical indicators:
- **Native Indicators**: Simple indicators implemented in JavaScript
- **Talib Indicators**: Indicators from the Technical Analysis Library
- **Tulip Indicators**: Indicators from the Tulip Indicators Library

Sources: [plugins/tradingAdvisor/tradingAdvisor.js:1-122](), [plugins/tradingAdvisor/baseTradingMethod.js:1-334]()

## Plugin System

Gekko's plugin system allows for extending functionality without modifying the core code. Plugins subscribe to events and can react to them, allowing features like trading execution, performance analysis, and notifications.

### Plugin Architecture

```mermaid
graph TD
    subgraph "Core Event System"
        Events["Event Emitter"]
        Subscriptions["subscriptions.js"]
    end
    
    subgraph "Plugin Types"
        subgraph "Input Plugins"
            TradingAdvisor["Trading Advisor"]
            CandleWriter["Candle Writer"]
        end
        
        subgraph "Processing Plugins"
            PaperTrader["Paper Trader"]
            Trader["Trader"]
        end
        
        subgraph "Output Plugins"
            PerformanceAnalyzer["Performance Analyzer"]
            Mailer["Mailer"]
            TelegramBot["Telegram Bot"]
        end
    end
    
    Events -->|"emits events"| Subscriptions
    Subscriptions -->|"routes to handlers"| TradingAdvisor
    Subscriptions -->|"routes to handlers"| CandleWriter
    Subscriptions -->|"routes to handlers"| PaperTrader
    Subscriptions -->|"routes to handlers"| Trader
    Subscriptions -->|"routes to handlers"| PerformanceAnalyzer
    Subscriptions -->|"routes to handlers"| Mailer
    Subscriptions -->|"routes to handlers"| TelegramBot
    
    TradingAdvisor -->|"emits advice"| Events
    Trader -->|"emits trade results"| Events
    PaperTrader -->|"emits simulated trade results"| Events
```

The plugin system works as follows:

1. **Registration**: Each plugin registers methods to handle specific events
2. **Subscription**: The subscription system maps events to plugin handler methods
3. **Event Handling**: When an event occurs, subscribed plugins' handlers are called
4. **Event Emission**: Plugins can also emit their own events for other plugins to consume

Common plugin types include:

| Plugin Type | Role | Examples |
|-------------|------|----------|
| Input | Process market data | Trading Advisor, Candle Writer |
| Processing | Act on trading signals | Paper Trader, Trader, Portfolio Manager |
| Output | Provide information to users | Performance Analyzer, Notification Plugins |

The plugin architecture makes Gekko highly extensible, allowing users to add features like:
- New trading strategies
- Support for additional exchanges
- Custom notification systems
- Performance visualization tools
- Risk management modules

Sources: [subscriptions.js:1-114](), [plugins/eventLogger.js:1-20]()

## Conclusion

Gekko's core architecture is built around a flexible event-driven system with a modular plugin architecture. This design allows for:

1. **Separation of Concerns**: Each component has a specific role
2. **Loose Coupling**: Components communicate via events rather than direct dependencies
3. **Extensibility**: New features can be added through plugins without modifying core code
4. **Flexibility**: Different market data sources, strategies, and execution methods can be swapped easily

This architecture makes Gekko a powerful, adaptable platform for cryptocurrency trading strategy development, backtesting, and execution.

Sources: [gekko.js:1-62](), [docs/internals/events.md:1-359](), [plugins/tradingAdvisor/baseTradingMethod.js:1-334]()

---

