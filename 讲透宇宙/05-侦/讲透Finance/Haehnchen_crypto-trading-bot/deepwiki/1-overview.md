<!-- source: DeepWiki mcp.deepwiki.com · repo Haehnchen/crypto-trading-bot · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bot.sql](bot.sql)
- [conf.json.dist](conf.json.dist)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides a technical overview of the crypto-trading-bot project, a comprehensive automated cryptocurrency trading system that supports multiple exchanges, trading strategies, and provides real-time market monitoring capabilities.

## Purpose and Scope

Crypto-trading-bot is an open-source platform designed to automate cryptocurrency trading across various exchanges including Binance, Bitmex, Bitfinex, Coinbase Pro, and Bybit. The system integrates with exchange APIs via websockets for real-time data processing, implements technical analysis functions, executes trading strategies, and provides order management with risk control mechanisms. For detailed installation instructions, see [Installation and Configuration](#2).

## System Architecture

```mermaid
graph TD
    subgraph "Core Infrastructure"
        config["Configuration System\nconf.json/instance.js"]
        db["SQLite Database\nbot.db"]
        services["Service Locator\nmodules/services.js"]
    end
    
    subgraph "Market Data Systems"
        ticker["Ticker Service"]
        candle["Candlestick Service"]
        backfill["Backfill Service"]
        ta["Technical Analysis\nutils/technical_analysis.js"]
    end
    
    subgraph "Trading Logic"
        stratman["Strategy Manager\nmodules/strategy/strategy_manager.js"]
        strategies["Trading Strategies\nmodules/strategy/strategies/"]
        watchdogs["Position Watchdogs\nmodules/order/risk/"]
        signal["Signal System"]
        ta --> stratman
    end
    
    subgraph "Order Management"
        orderexec["Order Executor\nmodules/order.js"]
        pairstate["Pair State Manager"]
        riskCalc["Risk Calculators"]
    end
    
    subgraph "Exchange Integration"
        exMgr["Exchange Manager\nmodules/exchange/exchange_manager.js"]
        binance["Binance\nmodules/exchange/binance.js"]
        bitmex["BitMEX\nmodules/exchange/bitmex.js"]
        bybit["Bybit\nmodules/exchange/bybit.js"]
        bitfinex["Bitfinex\nmodules/exchange/bitfinex.js"]
        coinbase["Coinbase Pro\nmodules/exchange/coinbase_pro.js"]
    end
    
    subgraph "Web Interface"
        http["HTTP Server\nmodules/http.js"]
        dashboard["Dashboard"]
        trades["Trades View"]
        signals["Signals View"]
        backtest["Backtesting UI"]
        pairs["Pairs Management"]
    end
    
    services --> ticker
    services --> candle
    services --> stratman
    services --> exMgr
    services --> orderexec
    services --> http
    
    ticker --> ta
    candle --> ta
    
    stratman --> strategies
    stratman --> signal
    
    signal --> orderexec
    watchdogs --> orderexec
    
    orderexec --> exMgr
    pairstate --> orderexec
    riskCalc --> watchdogs
    
    exMgr --> binance
    exMgr --> bitmex
    exMgr --> bybit
    exMgr --> bitfinex
    exMgr --> coinbase
    
    http --> dashboard
    http --> trades
    http --> signals
    http --> backtest
    http --> pairs
    
    config --> services
    db --> services
```

Sources: [README.md:1-434](), [package.json:1-106]()

## Key Components

### Configuration System

The bot uses two main configuration files:

1. **conf.json** - Contains exchange API credentials, notification settings, webserver configuration, and dashboard settings
2. **instance.js** - Defines trading pairs, strategies, timeframes, and risk management rules

```mermaid
classDiagram
    class ConfigurationSystem {
        +conf.json
        +instance.js
        +loadConfig()
        +createInstance()
    }
    
    class ExchangeConfig {
        +apiKey
        +secret
        +passphrase
    }
    
    class NotificationConfig {
        +slack
        +mail
        +telegram
    }
    
    class WebserverConfig {
        +ip
        +port
        +username
        +password
    }
    
    class InstanceConfig {
        +symbols[]
        +periods[]
        +trade
        +strategies[]
        +watchdogs[]
    }
    
    ConfigurationSystem --> ExchangeConfig
    ConfigurationSystem --> NotificationConfig
    ConfigurationSystem --> WebserverConfig
    ConfigurationSystem --> InstanceConfig
```

Sources: [conf.json.dist:1-162]()

### Exchange Integration System

The exchange integration system provides a uniform interface for interacting with different cryptocurrency exchanges. Each exchange adapter implements a common interface while handling exchange-specific behaviors.

```mermaid
classDiagram
    class ExchangeManager {
        +getExchangeInstance(name)
        +getPositions()
        +getOrders()
        +findOrderById()
    }
    
    class ExchangeInterface {
        <<interface>>
        +order(order)
        +cancelOrder(id)
        +updateOrder(id, order)
        +getPositions()
        +getOrders()
        +getName()
    }
    
    class Binance {
        -client
        -tickers
        -positions
        -orders
        -eventEmitter
        +order(order)
        +syncOrders()
        +syncBalances()
    }
    
    class BinanceMargin {
        -client
        -tickers
        -positions
        -orders
        +order(order)
    }
    
    class BinanceFutures {
        -client
        -tickers
        -positions
        -orders
        +syncPositionViaRestApi()
    }
    
    class Bitmex {
        -positions
        -orders
        -tickers
        +createOrderBody(order)
        +fullPositionsUpdate(positions)
    }
    
    class Bybit {
        -positions
        -orders
        -tickers
        -listenKey
        +initUserWebsocket()
        +syncPositionViaRestApi()
    }
    
    class BitfinexPro {
        -positions
        -orders
        -tickers
        +onPositionUpdate(position)
        +onOrderUpdate(orderUpdate)
    }
    
    class CoinbasePro {
        -positions
        -orders
        -tickers
        +calculateEntryOnFills(fills, size)
    }
    
    ExchangeManager --> ExchangeInterface
    ExchangeInterface <|-- Binance
    ExchangeInterface <|-- BinanceMargin
    ExchangeInterface <|-- BinanceFutures
    ExchangeInterface <|-- Bitmex
    ExchangeInterface <|-- Bybit
    ExchangeInterface <|-- BitfinexPro
    ExchangeInterface <|-- CoinbasePro
```

Sources: [README.md:22-32](), [package.json:23-30]()

### Database System

The bot uses SQLite for persistent storage of market data, signals, and logs. The database schema includes tables for candlesticks, tickers, signals, and system logs.

| Table Name | Purpose |
|------------|---------|
| candlesticks | Stores OHLCV (Open, High, Low, Close, Volume) data |
| candlesticks_log | Logs incoming candlestick data |
| ticker | Stores current price tickers |
| ticker_log | Logs price movements |
| signals | Records trading signals generated by strategies |
| logs | System logs for debugging and monitoring |

Sources: [bot.sql:1-84]()

### Technical Analysis System

The technical analysis system calculates market indicators using multiple libraries:

```mermaid
graph TD
    subgraph "Technical Analysis System"
        TA["TechnicalAnalysis Class\nutils/technical_analysis.js"]
        
        subgraph "Indicator Libraries"
            talib["TA-Lib\nAdvanced indicators"]
            tulind["Tulind\nPerformant indicators"]
            techind["TechnicalIndicators\nJS implementation"]
        end
        
        subgraph "Indicator Types"
            trend["Trend Indicators\nMA, EMA, MACD"]
            momentum["Momentum Indicators\nRSI, Stochastic"]
            volatility["Volatility Indicators\nBollinger Bands, ATR"]
            volume["Volume Indicators"]
        end
        
        TA --> talib
        TA --> tulind
        TA --> techind
        
        talib --> trend
        talib --> momentum
        talib --> volatility
        talib --> volume
        
        tulind --> trend
        tulind --> momentum
        
        techind --> trend
        techind --> momentum
    end
    
    Candles["Candlestick Data\nFrom SQLite"] --> TA
    TA --> IndicatorResult["Indicator Results\nFor Strategy Consumption"]
```

Sources: [README.md:42-44](), [package.json:48-50]()

### Strategy System

The strategy system executes trading logic to generate buy and sell signals based on market conditions and indicators.

```mermaid
graph TD
    subgraph "Strategy Management"
        StratManager["StrategyManager\nmodules/strategy/strategy_manager.js"]
        
        StratManager --> BuiltIn["Built-In Strategies"]
        StratManager --> Custom["Custom Strategies\nvar/strategies"]
        
        BuiltIn --> MACDStrat["MACD Strategy"]
        BuiltIn --> CCIStrat["CCI Strategy"]
        BuiltIn --> AwesomeStrat["Awesome Oscillator"]
        BuiltIn --> DipCatcher["Dip Catcher Strategy\nsrc/modules/strategy/strategies/dip_catcher"]
        BuiltIn --> DCADipper["DCA Dipper\nsrc/modules/strategy/strategies/dca_dipper"]
        
        Custom --> UserStrats["User-Defined Strategies"]
    end
    
    Indicators["Technical Indicators"] --> StratManager
    StratManager --> Signal["Trading Signals"]
    Signal --> OrderExecution["Order Execution"]
```

Sources: [README.md:201-221](), [README.md:283-332]()

### Order Management System

The order management system handles the execution of trades and implements risk management strategies.

```mermaid
graph TD
    subgraph "Order Management"
        OrderModule["Order Module\nmodules/order.js"]
        
        OrderModule --> OrderCreate["Order Creation"]
        OrderModule --> OrderExec["Order Execution"]
        OrderModule --> OrderTracking["Order Tracking"]
        
        subgraph "Risk Management"
            WatchDogs["Watchdogs\nmodules/order/risk"]
            WatchDogs --> StopLoss["Stop Loss\nmodules/order/risk/stoploss.js"]
            WatchDogs --> TrailingStop["Trailing Stop\nmodules/order/risk/trailing_stop.js"]
            WatchDogs --> RiskReward["Risk/Reward\nmodules/order/risk/risk_reward_ratio.js"]
            WatchDogs --> StopLossWatch["Stop Loss Watch\nmodules/order/risk/stoploss_watch.js"]
        end
        
        WatchDogs --> OrderModule
    end
    
    OrderModule --> Exchange["Exchange Manager"]
    
    PositionSize["Position Sizing\n(Capital Management)"] --> OrderCreate
    SignalSystem["Signal System"] --> OrderModule
```

Sources: [README.md:225-254](), [README.md:283-332]()

### Web Interface System

The bot includes a web server that provides a user interface for monitoring trades, managing pairs, and analyzing performance.

```mermaid
graph TD
    subgraph "Web Interface"
        HTTPServer["HTTP Server\nmodules/http.js"]
        
        HTTPServer --> DashboardRoute["Dashboard Route"]
        HTTPServer --> TradesRoute["Trades Route"]
        HTTPServer --> SignalsRoute["Signals Route"]
        HTTPServer --> BacktestRoute["Backtest Route"]
        HTTPServer --> PairsRoute["Pairs Management Route"]
        HTTPServer --> TradingViewRoute["TradingView Chart Route"]
        
        DashboardRoute --> DashboardView["Dashboard View\nbase.html.twig"]
        TradesRoute --> TradesView["Trades View\ntrades.vue"]
        SignalsRoute --> SignalsView["Signals View\nsignals.html.twig"]
        BacktestRoute --> BacktestView["Backtest View\nbacktest.html.twig"]
        PairsRoute --> PairsView["Pairs View\npairs.html.twig"]
        TradingViewRoute --> TradingViewChart["TradingView Chart\ntradingview.html.twig"]
    end
    
    DB[(SQLite Database)] --> HTTPServer
    AuthMiddleware["Basic Auth Middleware"] --> HTTPServer
```

Sources: [README.md:141-149](), [README.md:152-180](), [README.md:182-200]()

## Data Flow

The following diagram illustrates the core data flow through the system:

```mermaid
flowchart LR
    subgraph "Data Acquisition"
        Exchange["Exchange APIs"] -->|WebSockets & REST| RawData["Raw Market Data"]
        RawData --> Ticker["Ticker Data"]
        RawData --> Candles["Candlestick Data"]
    end
    
    subgraph "Data Processing"
        Ticker --> TickListener["Tick Listener"]
        Candles --> CandleImport["Candle Import"]
        CandleImport --> DB[(SQLite Database)]
        DB --> TA["Technical Analysis"]
    end
    
    subgraph "Decision Making"
        TickListener --> StrategyManager["Strategy Manager"]
        TA --> StrategyManager
        StrategyManager --> Strategies["Trading Strategies"]
        Strategies -->|Generate| Signal["Trading Signal"]
    end
    
    subgraph "Execution"
        Signal --> PairState["Pair State Manager"]
        PairState --> OrderExecutor["Order Executor"]
        OrderExecutor --> ExchangeManager["Exchange Manager"]
        ExchangeManager -->|Place Order| Exchange
    end
    
    subgraph "Risk Management"
        ExchangeWatchdog["Exchange Order Watchdog"] -->|Monitor| OrderExecutor
        PositionWatcher["Position Watcher"] -->|Monitor| PairState
        StopLoss["Stop Loss"] --> OrderExecutor
        RiskReward["Risk/Reward"] --> OrderExecutor
        TrailingStop["Trailing Stop"] --> OrderExecutor
    end
```

Sources: [README.md:5-20]()

## Exchanges Support

The bot supports multiple cryptocurrency exchanges with varying feature sets:

| Exchange | Spot Trading | Margin Trading | Futures Trading | Leverage |
|----------|:------------:|:-------------:|:---------------:|:--------:|
| Binance | ✓ | ✓ | ✓ | ✓ |
| Bitmex | ✓ | ✓ | ✓ | ✓ |
| Bybit | ✓ | ✓ | ✓ | ✓ |
| Bitfinex | ✓ | ✓ | ✗ | ✓ |
| Coinbase Pro | ✓ | ✗ | ✗ | ✗ |

Sources: [README.md:22-32](), [conf.json.dist:2-40]()

## Technical Dependencies

The system relies on several key libraries and technologies:

| Category | Dependencies |
|----------|-------------|
| Core Framework | Node.js, Express |
| Database | SQLite (better-sqlite3) |
| Technical Analysis | technicalindicators, tulipindicators (tulind), TA-Lib |
| UI | Twig templates, Bootstrap v4, TradingView widgets |
| Exchange APIs | binance-api-node, bitmex-realtime-api, bitfinex-api-node, coinbase-pro, bybit-api |
| Utilities | moment, lodash, winston (logging) |

Sources: [package.json:18-58](), [README.md:38-49]()

## Configuration Example

The system is configured through two main files:

1. **conf.json** - Contains API credentials, notification settings, and server configuration
2. **instance.js** - Defines trading pairs, strategies, and risk management rules

A basic instance.js configuration for trading might look like:

```
c.symbols = [
  {
    symbol: 'ETHUSDT',
    exchange: 'binance_futures',
    periods: ['1m', '15m', '1h'],
    trade: {
      currency_capital: 10,
      strategies: [
        {
          strategy: 'dip_catcher',
          interval: '15m',
          options: {
            period: '15m'
          }
        }
      ]
    },
    watchdogs: [
      {
        name: 'risk_reward_ratio',
        target_percent: 3.1,
        stop_percent: 2.1
      }
    ]
  }
];
```

Sources: [README.md:333-362](), [README.md:74-83]()

## Conclusion

The crypto-trading-bot is a comprehensive framework for automated cryptocurrency trading that combines real-time market data processing, technical analysis, strategy execution, and risk management. Its modular architecture allows for extension with custom strategies and integration with multiple exchanges. For information on how to install and configure the bot, see [Installation and Configuration](#2).

---

