<!-- source: DeepWiki mcp.deepwiki.com · repo Haehnchen/crypto-trading-bot · page 3 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bot.sql](bot.sql)
- [src/modules/http.js](src/modules/http.js)
- [src/modules/services.js](src/modules/services.js)
- [src/utils/instance_util.js](src/utils/instance_util.js)
- [templates/layout.html.twig](templates/layout.html.twig)

</details>



This document outlines the core architecture of the crypto-trading-bot system, describing the fundamental components, their interactions, and the overall system design. It provides a technical overview of how the bot processes market data, generates trading signals, executes orders, and manages positions across multiple cryptocurrency exchanges.

For configuration details, see [Installation and Configuration](#2), and for specific exchange integration details, see [Exchange Integrations](#4).

## System Overview

The crypto-trading-bot implements a modular architecture built around a service locator pattern. This architecture enables loosely coupled components while providing centralized access to services.

The system is designed to support:
- Multiple cryptocurrency exchanges
- Various trading strategies
- Real-time market data processing
- Order execution and position management
- Risk management features
- Web-based monitoring and control

```mermaid
graph TD
    subgraph "Core Infrastructure"
        config["Configuration System"]
        db["SQLite Database<br>(bot.db)"]
        services["Service Locator<br>(modules/services.js)"]
        eventEmitter["Event Emitter<br>(Node.js events)"]
    end
    
    subgraph "Market Data Systems"
        ticker["Ticker Service<br>(storage/tickers.js)"]
        candleRepo["Candlestick Repository<br>(repository/candlestick_repository.js)"]
        ta["Technical Analysis<br>(modules/ta.js)"]
    end
    
    subgraph "Trading Logic"
        stratManager["Strategy Manager<br>(strategy/strategy_manager.js)"]
        strategies["Trading Strategies"]
        signalLogger["Signal Logger<br>(signal/signal_logger.js)"]
    end
    
    subgraph "Order Management"
        orderExec["Order Executor<br>(order/order_executor.js)"]
        pairStateManager["Pair State Manager<br>(pairs/pair_state_manager.js)"]
        riskCalc["Risk Calculators"]
    end
    
    subgraph "Exchange Integration"
        exManager["Exchange Manager<br>(exchange/exchange_manager.js)"]
        exchanges["Exchange Implementations"]
    end
    
    subgraph "Web Interface"
        http["HTTP Server<br>(modules/http.js)"]
        dashboard["Dashboard"]
        views["View Controllers"]
    end
    
    services --> ticker
    services --> candleRepo
    services --> stratManager
    services --> orderExec
    services --> exManager
    services --> http
    services --> eventEmitter
    
    ticker --> ta
    candleRepo --> ta
    
    ta --> stratManager
    stratManager --> strategies
    strategies --> signalLogger
    
    signalLogger --> orderExec
    pairStateManager --> orderExec
    
    orderExec --> exManager
    exManager --> exchanges
    
    http --> dashboard
    http --> views
    
    config --> services
    db --> services
```

Sources: [src/modules/services.js:126-763](), [bot.sql:1-84]()

## Service Locator Pattern

The core of the system uses a service locator pattern implemented in `services.js`. This module serves as a central registry for all system components, managing their lifecycle and dependencies.

### Key Features of the Service Locator:

- Lazy initialization of components (created only when needed)
- Singleton pattern for service instances
- Centralized configuration access
- Dependency injection for component construction

```mermaid
classDiagram
    class Services {
        +boot(projectDir)
        +getDatabase()
        +getTa()
        +getBacktest()
        +getStopLossCalculator()
        +getTickListener()
        +getExchangeManager()
        +getStrategyManager()
        +createWebserverInstance()
        +createTradeInstance()
        +getOrderExecutor()
        +getPairStateManager()
        +getConfig()
        +getInstances()
    }
    
    class TradeInstance {
        -eventEmitter
        -instances
        -notify
        -logger
        -tickListener
        -tickers
        +start()
    }
    
    class WebserverInstance {
        -systemUtil
        -ta
        -signalHttp
        -backtest
        -exchangeManager
        +start()
    }
    
    Services --> TradeInstance : creates
    Services --> WebserverInstance : creates
```

Sources: [src/modules/services.js:126-763]()

### Service Initialization Flow

The system initialization begins with loading configuration and setting up the service locator:

1. The main application loads the `instance.js` configuration file
2. The service locator is booted with the project directory path
3. Core services (database, event emitter, logger) are initialized
4. Other services are lazily initialized when first requested

This approach allows the system to start quickly and only initialize components as needed.

## Data Flow Architecture

The crypto trading bot processes data through several key stages, from market data collection to order execution.

```mermaid
flowchart LR
    subgraph "Data Acquisition"
        Exchange["Exchange APIs"] -->|"WebSockets & REST"| RawData["Raw Market Data"]
        RawData --> Ticker["Ticker Service<br>(storage/tickers.js)"]
        RawData --> Candles["Candlestick Repository<br>(repository/candlestick_repository.js)"]
    end
    
    subgraph "Data Processing"
        Ticker --> TickListener["Tick Listener<br>(listener/tick_listener.js)"]
        Candles --> TA["Technical Analysis<br>(modules/ta.js)"]
        TA --> Indicators["Technical Indicators"]
    end
    
    subgraph "Decision Making"
        TickListener --> StrategyManager["Strategy Manager<br>(strategy/strategy_manager.js)"]
        Indicators --> StrategyManager
        StrategyManager --> Strategies["Trading Strategies"]
        Strategies -->|"Generate"| Signal["Trading Signal"]
        Signal --> SignalLogger["Signal Logger<br>(signal/signal_logger.js)"]
    end
    
    subgraph "Execution"
        SignalLogger --> PairStateManager["Pair State Manager<br>(pairs/pair_state_manager.js)"]
        PairStateManager --> OrderExecutor["Order Executor<br>(order/order_executor.js)"]
        OrderExecutor --> ExchangeManager["Exchange Manager<br>(exchange/exchange_manager.js)"]
        ExchangeManager -->|"Place Order"| Exchange
    end
    
    subgraph "Risk Management"
        StopLossCalculator["Stop Loss Calculator<br>(order/stop_loss_calculator.js)"] --> OrderExecutor
        ExchangeOrderWatchdog["Exchange Order Watchdog<br>(listener/exchange_order_watchdog_listener.js)"] --> OrderExecutor
    end
```

Sources: [src/modules/services.js:209-252](), [src/modules/services.js:416-427](), [src/modules/services.js:464-489]()

### Key Data Flow Components:

1. **Ticker Service**: Stores and manages real-time price data
2. **Tick Listener**: Processes incoming ticker updates and triggers strategy evaluation
3. **Technical Analysis**: Computes indicators from candlestick data
4. **Strategy Manager**: Evaluates strategies based on technical indicators
5. **Signal Logger**: Records trading signals for execution and analysis
6. **Pair State Manager**: Manages the state of trading pairs (e.g., long, short, closed)
7. **Order Executor**: Creates and submits orders to exchanges

## Database Schema

The system uses SQLite as its primary data store, which maintains market data, trading signals, and system logs.

```mermaid
erDiagram
    candlesticks {
        integer id PK
        varchar exchange
        varchar symbol
        varchar period
        integer time
        real open
        real high
        real low
        real close
        real volume
    }
    
    ticker {
        integer id PK
        varchar exchange
        varchar symbol
        real ask
        real bid
        integer updated_at
    }
    
    signals {
        integer id PK
        varchar exchange
        varchar symbol
        real ask
        real bid
        text options
        varchar side
        varchar strategy
        bigint income_at
        varchar state
    }
    
    logs {
        varchar uuid PK
        varchar level
        text message
        integer created_at
    }
    
    candlesticks ||--o{ candlesticks_log : logs
    ticker ||--o{ ticker_log : logs
```

Sources: [bot.sql:1-84]()

### Key Database Tables:

- **candlesticks**: Stores price and volume data (OHLCV) for technical analysis
- **ticker**: Contains the latest market prices for all watched trading pairs
- **signals**: Records trading signals generated by strategies
- **logs**: System logs for debugging and auditing

The database schema includes appropriate indexes for optimizing common queries, particularly for time-based lookups and symbol/exchange filtering.

## Exchange Integration System

The bot supports multiple cryptocurrency exchanges through a flexible adapter system. Each exchange implementation conforms to a common interface while handling platform-specific details.

```mermaid
classDiagram
    class ExchangeManager {
        -exchanges
        -logger
        -instances
        +init()
        +get(name)
        +all()
        +getOrders(exchangeName, symbol)
        +getPositions(exchangeName, symbol)
        +getPosition(exchangeName, symbol)
    }
    
    class ExchangeInterface {
        <<interface>>
        +getName()
        +getCandles(symbol, period, start, limit)
        +getTickerPrice(symbol)
        +getOrders()
        +getOrdersForSymbol(symbol)
        +getPositions()
        +getPositionForSymbol(symbol)
        +order(order)
        +cancelOrder(id)
        +updateOrder(id, order)
    }
    
    class Binance {
        -client
        -eventEmitter
        -logger
        -tickers
        -orders
        +getName()
        +order(order)
        +positions()
        +getOrders()
    }
    
    class BinanceMargin {
        -client
        -eventEmitter
        -logger
        -tickers
        -orders
        +getName()
        +order(order)
        +positions()
        +getOrders()
    }
    
    class Bitmex {
        -client
        -eventEmitter
        -logger
        -tickers
        -orders
        +getName()
        +order(order)
        +positions()
        +getOrders()
    }
    
    ExchangeManager o-- ExchangeInterface
    ExchangeInterface <|.. Binance
    ExchangeInterface <|.. BinanceMargin
    ExchangeInterface <|.. Bitmex
```

Sources: [src/modules/services.js:613-699](), [src/utils/instance_util.js:9-748]()

The exchange integration system provides:

1. A common interface for accessing market data and placing orders
2. Websocket connections for real-time data where available
3. REST API fallbacks for exchanges without websocket support
4. Account balance and position tracking
5. Order management (create, update, cancel)

## Web Interface

The system includes a web-based user interface for monitoring and controlling the trading bot. The interface is built with Express.js and Twig templates.

```mermaid
graph TD
    subgraph "HTTP Server"
        express["Express.js Server<br>(modules/http.js)"]
        routes["API Routes"]
        middleware["Authentication<br>& Middleware"]
    end
    
    subgraph "Views"
        dashboard["Dashboard<br>(/)"]
        trades["Trades View<br>(/trades)"]
        pairs["Pairs Management<br>(/pairs)"]
        signals["Signals View<br>(/signals)"]
        backtest["Backtesting<br>(/backtest)"]
        orders["Orders View<br>(/orders)"]
    end
    
    express --> routes
    express --> middleware
    
    routes --> dashboard
    routes --> trades
    routes --> pairs
    routes --> signals
    routes --> backtest
    routes --> orders
    
    dashboard --> ta["Technical Analysis"]
    trades --> exManager["Exchange Manager"]
    pairs --> pairState["Pair State Manager"]
    signals --> signalRepo["Signal Repository"]
    backtest --> strategyManager["Strategy Manager"]
    orders --> orderExec["Order Executor"]
```

Sources: [src/modules/http.js:1-438](), [templates/layout.html.twig:1-134]()

### Key Web Interface Features:

- **Dashboard**: Overview of market conditions and active pairs
- **Trades View**: Current positions and orders
- **Pairs Management**: Enable/disable trading for specific pairs
- **Signals View**: Recent trading signals from strategies
- **Backtesting**: Test strategies against historical data
- **Orders View**: Manual order placement and management

The web interface provides both visualization of the trading system's state and control mechanisms for manual intervention when needed.

## Component Interactions

The system uses both direct method calls and an event-driven approach for communication between components.

### Event-Driven Communication

The system uses Node.js's built-in EventEmitter for asynchronous communication:

```mermaid
sequenceDiagram
    participant Exchange
    participant EventEmitter
    participant TickListener
    participant StrategyManager
    participant OrderExecutor
    
    Exchange->>EventEmitter: emit("ticker", tickerData)
    EventEmitter->>TickListener: onTicker(tickerData)
    TickListener->>StrategyManager: calculateStrategy(pair, ticker)
    StrategyManager-->>TickListener: signal
    TickListener->>OrderExecutor: executeSignal(signal)
    OrderExecutor->>Exchange: submitOrder(order)
    Exchange->>EventEmitter: emit("order_update", orderStatus)
```

Sources: [src/modules/services.js:222-235](), [src/modules/services.js:242-252](), [src/modules/services.js:594-603]()

Key events in the system include:

- **ticker**: New price data from an exchange
- **candle**: New candlestick data
- **order_update**: Order status changes
- **position_update**: Position updates
- **trader_state_update**: Trading state changes

### Service Dependencies

Most components have dependencies on other services, which are resolved through the service locator:

```mermaid
graph TD
    TradeInstance["Trade Instance"] --> EventEmitter
    TradeInstance --> TickListener
    TradeInstance --> TickerDatabaseListener
    TradeInstance --> OrderWatchdog
    
    TickListener --> Tickers
    TickListener --> StrategyManager
    TickListener --> PairStateManager
    TickListener --> OrderExecutor
    
    StrategyManager --> TechnicalAnalysis
    
    OrderExecutor --> ExchangeManager
    OrderExecutor --> Tickers
    
    PairStateManager --> OrderExecutor
    
    ExchangeManager --> Exchanges
```

Sources: [src/modules/services.js:702-720]()

This dependency graph shows how the various components are interconnected through the service locator, enabling modular design while maintaining clear component relationships.

## System Startup Flow

The bot's startup process follows a specific sequence to ensure all components are properly initialized:

1. Load configuration from `conf.json`
2. Initialize database connection
3. Set up core services (logger, event emitter)
4. Initialize exchange connections
5. Start data collection (tickers, candles)
6. Initialize trading components (strategies, order execution)
7. Start web server interface

This modular initialization allows for different parts of the system to be started independently, such as running only the backtesting component or only the web interface.

Sources: [src/modules/services.js:126-147](), [src/modules/services.js:702-720]()

## Conclusion

The crypto-trading-bot architecture is designed with modularity and extensibility in mind. The service locator pattern, event-driven communication, and clear component boundaries allow for easy maintenance and extension of the system. New exchanges, strategies, and features can be added with minimal changes to existing code.

For detailed information on implementing trading strategies, see [Trading Strategies](#6), and for order management details, see [Order Management](#7).

---

