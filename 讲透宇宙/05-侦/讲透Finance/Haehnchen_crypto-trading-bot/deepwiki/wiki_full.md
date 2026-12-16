# Page: Overview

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

# Page: Installation and Configuration

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conf.json.dist](conf.json.dist)
- [instance.js.dist](instance.js.dist)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [test/deploy.test.js](test/deploy.test.js)

</details>



This page guides you through the process of installing and configuring the crypto-trading-bot. It covers the prerequisites, installation methods, and detailed configuration of exchanges, trading pairs, and strategies. For information about the core architecture and how different components interact, see [Core Architecture](#3).

## Prerequisites

Before installing the crypto-trading-bot, ensure your system meets the following requirements:

- Node.js 20.0 or higher (as specified in [package.json:61-63]())
- SQLite3 database
- Git (for cloning the repository)

Additionally, the bot relies on several technical indicator libraries:
- technicalindicators
- tulind (tulipindicators)
- TA-Lib

Sources: [package.json:42-53]()

## Installation Process

### Standard Installation

The installation process follows several steps as outlined in the diagram below:

```mermaid
flowchart TD
    A["Prerequisites Check"] --> B["Install Build Tools (if using tulind)"]
    B --> C["Install Node Packages"]
    C --> D["Create Configuration Files"]
    D --> E["Setup SQLite Database"]
    E --> F["Start Bot"]

    style A stroke-width:2px
    style F stroke-width:2px
```

#### 1. Optional Preinstall

The tulip library (used for technical indicators) sometimes has compilation issues:

```bash
sudo apt-get install build-essential
```

#### 2. Install Packages

```bash
npm install --production
npm run postinstall
```

The `postinstall` script runs the patch-package tool, which applies patches to dependencies.

#### 3. Create Configuration Files

```bash
cp instance.js.dist instance.js
cp conf.json.dist conf.json
```

#### 4. Create SQLite Database

```bash
sqlite3 bot.db < bot.sql
```

#### 5. Start the Bot

```bash
npm start
```

This command executes `node index.js trade` as defined in [package.json:87]().

Sources: [README.md:51-96](), [package.json:87-92]()

### Docker Installation

For containerized deployment:

```bash
cp instance.js.dist instance.js && cp conf.json.dist conf.json && sqlite3 bot.db < bot.sql
docker-compose build
docker-compose up -d
```

This will provide a running bot accessible via http://127.0.0.1:8080

Sources: [README.md:97-107]()

## Configuration System

The crypto-trading-bot uses two primary configuration files:

```mermaid
graph TD
    subgraph "Configuration System"
        conf["conf.json
        Global Settings:
        - Exchange credentials
        - Notification settings
        - Webserver configuration
        - Logging options"]
        
        instance["instance.js
        Trading Configuration:
        - Trading pairs
        - Strategy selection
        - Capital allocation
        - Risk management rules"]
    end
    
    subgraph "Trading System"
        bot["Crypto Trading Bot"]
    end
    
    subgraph "Storage"
        db[(SQLite Database
        bot.db)]
    end
    
    conf --> bot
    instance --> bot
    bot --> db
```

Sources: [conf.json.dist](), [instance.js.dist]()

### Exchange Configuration (conf.json)

The `conf.json` file contains API credentials for all supported exchanges, notification settings, and webserver configuration.

Here's a simplified example:

```json
{
    "exchanges": {
        "binance": {
            "key": "YOUR_API_KEY",
            "secret": "YOUR_API_SECRET"
        },
        "bitmex": {
            "key": "YOUR_API_KEY",
            "secret": "YOUR_API_SECRET"
        }
    },
    "webserver": {
        "ip": "0.0.0.0",
        "port": 8080,
        "username": "admin",
        "password": "secure_password"
    }
}
```

#### Supported Exchanges

| Exchange | Type | Credentials Required | Special Parameters |
|----------|------|---------------------|-------------------|
| Binance | Spot | `key`, `secret` | - |
| Binance Margin | Margin | `key`, `secret` | - |
| Binance Futures | Futures | `key`, `secret` | - |
| BitMEX | Futures | `key`, `secret` | - |
| Bitfinex | Margin | `key`, `secret` | - |
| Coinbase Pro | Spot | `key`, `secret`, `passphrase` | Requires additional passphrase |
| Bybit | Futures | `key`, `secret` | - |

Sources: [conf.json.dist:2-40](), [README.md:21-33]()

### Trading Configuration (instance.js)

The `instance.js` file defines which trading pairs to monitor or trade, along with strategies and risk management settings.

Basic example of a trading pair configuration:

```javascript
c.symbols.push({
    'symbol': 'BTCUSDT',
    'periods': ['1m', '15m', '1h'],
    'exchange': 'binance',
    'state': 'watch',
    'strategies': [
        {
            'strategy': 'cci',
            'options': {
                'period': '15m'
            }
        }
    ]
})
```

Sources: [instance.js.dist:226-254]()

## Trading Pair Configuration

Each trading pair is configured with several options:

```mermaid
graph TD
    subgraph "Trading Pair Configuration"
        symbol["Symbol (e.g., BTCUSDT)"]
        exchange["Exchange (e.g., binance)"]
        periods["Time Periods to Track
        (e.g., 1m, 15m, 1h)"]
        state["State (watch or trade)"]
        
        capital["Capital Management
        - Fixed amount
        - Currency amount
        - Balance percentage"]
        
        strategies["Trading Strategies
        - Strategy selection
        - Strategy options
        - Execution intervals"]
        
        watchdogs["Risk Management
        - Stop loss
        - Take profit
        - Trailing stop"]
        
        extra["Exchange-Specific Settings
        - Leverage
        - Order sync interval"]
    end
    
    symbol --> pair
    exchange --> pair
    periods --> pair
    state --> pair
    capital --> pair
    strategies --> pair
    watchdogs --> pair
    extra --> pair
    
    subgraph "Trading System"
        pair["Trading Pair Instance"]
    end
```

### Capital Allocation

There are three ways to allocate capital for trading:

```javascript
c.symbols.push({
    // ... other settings
    'trade': {
        'capital': 0.015,  // Trade with 0.015 BTC
        // OR
        'currency_capital': 50,  // Trade with 50 EUR/USD
        // OR
        'balance_percent': 75,  // Use 75% of available balance (Bitfinex only)
    }
})
```

Sources: [instance.js.dist:149-151](), [README.md:285-299]()

### Strategy Configuration

Trading strategies define when to enter or exit positions:

```javascript
c.symbols.push({
    // ... other settings
    'strategies': [
        {
            'strategy': 'cci',
            'options': {
                'period': '15m'
            }
        },
        {
            'strategy': 'macd',
            'options': {
                'period': '1h'
            }
        }
    ]
})
```

For live trading, strategies must be specified inside the `trade` section:

```javascript
c.symbols.push({
    // ... other settings
    'trade': {
        'currency_capital': 10,
        'strategies': [
            {
                'strategy': 'dip_catcher',
                'interval': '15m',
                'options': {
                    'period': '15m'
                }
            }
        ]
    }
})
```

Sources: [instance.js.dist:163-178](), [README.md:301-322]()

### Tick Intervals

You can specify custom execution intervals for each strategy:

```javascript
'strategies': [
    {
        'strategy': 'cci',
        'interval': '15m'  // Run every 15 minutes
    },
    {
        'strategy': 'macd',
        'interval': '60m'  // Run every hour
    }
]
```

Supported units are "m" (minutes) and "s" (seconds).

Sources: [README.md:258-280]()

### Risk Management (Watchdogs)

Watchdogs provide risk management features to protect your capital:

```javascript
'watchdogs': [
    {
        'name': 'stoploss',
        'percent': 3,  // Stop loss at 3% below entry
    },
    {
        'name': 'risk_reward_ratio',
        'target_percent': 6,  // Take profit at 6% above entry
        'stop_percent': 3,  // Stop loss at 3% below entry
    }
]
```

Available watchdogs:

| Watchdog | Purpose | Parameters |
|----------|---------|------------|
| `stoploss` | Creates standard stop-loss order | `percent`: % below entry |
| `risk_reward_ratio` | Creates take-profit and stop-loss | `target_percent`: % above entry<br>`stop_percent`: % below entry |
| `stoploss_watch` | For exchanges without stop-loss orders | `stop`: % below entry |
| `trailing_stop` | Moving stop-loss that follows price | `target_percent`: Activation %<br>`stop_percent`: Trail distance % |

Sources: [instance.js.dist:194-199](), [README.md:227-254]()

### Exchange-Specific Settings

Some exchanges require additional configuration:

```javascript
'extra': {
    'bitmex_leverage': 5,  // Set BitMEX leverage to 5x
    'bitmex_rest_order_sync': 45000  // Order sync interval in ms
}
```

```javascript
'extra': {
    'bybit_leverage': 5  // Set Bybit leverage to 5x
}
```

Sources: [instance.js.dist:145-148](), [README.md:365-384]()

## Webserver Configuration

The bot includes a web interface accessible by default at http://127.0.0.1:8080

### Basic Settings

Configure the webserver in `conf.json`:

```json
"webserver": {
    "ip": "0.0.0.0",  // Listen on all interfaces
    "port": 8080,
    "username": "admin",  // Basic auth username
    "password": "secure_password"  // Basic auth password
}
```

Sources: [conf.json.dist:66-71](), [README.md:153-169]()

### Security for Public Servers

For public servers, it's recommended to use HTTPS with a reverse proxy like Nginx and restrict the webserver to localhost:

```json
"webserver": {
    "ip": "127.0.0.1",  // Only listen on localhost
    "port": 8080
}
```

Sample Nginx configuration:

```
server {
    server_name YOUR_HOST;

    location / {
        proxy_pass http://127.0.0.1:8080;
    }

    listen 443 ssl;
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
}
```

Sources: [README.md:153-180]()

## Notification Configuration

### Slack

Configure Slack notifications in `conf.json`:

```json
"notify": {
    "slack": {
        "webhook": "https://hooks.slack.com/services/YOUR/WEBHOOK/URL",
        "name": "crypto-bot",
        "icon_emoji": ":ghost:"
    }
}
```

### Email

Configure email notifications:

```json
"notify": {
    "mail": {
        "to": "recipient@example.com",
        "username": "sender@example.com",
        "password": "your_password",
        "server": "smtp.example.com",
        "port": 465
    }
}
```

### Telegram

Set up Telegram notifications:

```json
"notify": {
    "telegram": {
        "chat_id": "-1001118554477",
        "token": "your_bot_token"
    }
}
```

You can also configure Telegram for logging:

```json
"log": {
    "telegram": {
        "chatId": "-1001118554477",
        "token": "your_bot_token",
        "level": "info"
    }
}
```

For detailed instructions on setting up Telegram:
1. Create a bot via BotFather and get the token
2. Create a group and add the bot as administrator
3. Get the chat ID (invite @RawDataBot to your group)

Sources: [conf.json.dist:41-65](), [README.md:109-140]()

## Dashboard Configuration

The dashboard views can be customized in `conf.json`:

```json
"dashboard": {
    "periods": ["15m", "1h"]
}
```

You can also configure custom desks (trading views):

```json
"desks": [
    {
        "name": "Top 10",
        "grid": 4,
        "intervals": [15, 60, 1440],
        "height": 400,
        "pairs": [
            {"symbol": "bitmex:XBTUSD"},
            {"symbol": "binance:ETHUSDT"}
            // More pairs...
        ]
    }
]
```

Sources: [conf.json.dist:84-161]()

## Full Configuration Example

The full example configurations can be found in:
- [conf.json.dist]() - Template for main configuration
- [instance.js.dist]() - Template for trading pairs and strategies
- [instance.js.dist_trade]() (mentioned in README) - Example with live trading

Sources: [README.md:333-362]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conf.json.dist](conf.json.dist)
- [instance.js.dist](instance.js.dist)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [test/deploy.test.js](test/deploy.test.js)

</details>



This page documents the configuration files used in the crypto-trading-bot system. These files are essential for customizing the bot's behavior, setting up exchange connections, and defining trading strategies without modifying the core codebase.

## Overview

The bot relies on two primary configuration files:

1. **conf.json** - Contains global settings such as exchange API credentials, notification settings, webserver configuration, and UI options
2. **instance.js** - Defines trading pairs, strategies, and risk management settings (watchdogs)

These files are created by copying the provided templates (`conf.json.dist` and `instance.js.dist`) and customizing them for your specific trading needs.

## Configuration Workflow

### Configuration File Setup Process

```mermaid
flowchart TD
    confDist["conf.json.dist"] --> |"Copy"| conf["conf.json"]
    instanceDist["instance.js.dist"] --> |"Copy"| instance["instance.js"]
    conf --> |"Edit API keys,\nwebserver settings"| confCustom["Customized conf.json"]
    instance --> |"Define pairs,\nstrategies,\ntrading rules"| instanceCustom["Customized instance.js"]
    confCustom --> |"Load"| bot["Trading Bot"]
    instanceCustom --> |"Load"| bot
```

Sources: [conf.json.dist:1-163](), [instance.js.dist:1-255](), [README.md:76-83]()

## System Integration

### How Configuration Files Integrate with the System

```mermaid
graph TD
    subgraph "Configuration Files"
        conf["conf.json"] --> serviceConfig["Exchange Credentials,\nWebserver Settings,\nNotifications"]
        instance["instance.js"] --> tradingConfig["Trading Pairs,\nStrategies,\nWatchdogs"]
    end
    
    serviceConfig --> services["ServiceContainer\n(modules/services.js)"]
    tradingConfig --> services
    
    subgraph "Core Systems"
        services --> exchangeMgr["ExchangeManager"]
        services --> strategyMgr["StrategyManager"]
        services --> httpServer["HTTP Server"]
        services --> notifier["Notifier"]
        services --> tickerService["TickerService"]
        services --> candleService["CandleService"]
        
        exchangeMgr --> orderExec["OrderExecutor"]
        strategyMgr --> signalSystem["SignalSystem"]
        
        tickerService --> technicalAnalysis["TechnicalAnalysis"]
        candleService --> technicalAnalysis
        technicalAnalysis --> strategyMgr
        signalSystem --> orderExec
        orderExec --> exchangeMgr
    end
    
    subgraph "Exchange Integration"
        exchangeMgr --> binance["Binance"]
        exchangeMgr --> bitmex["BitMEX"]
        exchangeMgr --> bitfinex["Bitfinex"]
        exchangeMgr --> coinbase["Coinbase Pro"]
        exchangeMgr --> bybit["Bybit"]
    end
    
    subgraph "User Interface"
        httpServer --> dashboard["Dashboard"]
        httpServer --> tradesView["Trades View"]
        httpServer --> signalsView["Signals View"]
        httpServer --> backtestView["Backtesting"]
    end
```

Sources: [conf.json.dist:1-163](), [instance.js.dist:1-255](), [README.md:51-105]()

## conf.json Structure

The `conf.json` file contains global configuration settings organized into several main sections:

```json
{
    "exchanges": { ... },     // Exchange API credentials
    "notify": { ... },        // Notification settings
    "log": { ... },           // Logging configuration
    "webserver": { ... },     // Webserver settings
    "tick": { ... },          // Timing parameters
    "order": { ... },         // Order settings
    "dashboard": { ... },     // Dashboard configuration
    "desks": [ ... ]          // Trading desks configuration
}
```

Sources: [conf.json.dist:1-162]()

### Exchanges Section

The `exchanges` section contains API credentials for all supported exchanges:

```json
"exchanges": {
    "bitfinex": {
        "key": null,
        "secret": null
    },
    "bitmex": {
        "key": null,
        "secret": null
    },
    "binance": {
        "key": null,
        "secret": null
    },
    "binance_margin": {
        "key": null,
        "secret": null
    },
    "binance_futures": {
        "key": null,
        "secret": null
    },
    "coinbase_pro": {
        "key": null,
        "secret": null,
        "passphrase": null
    },
    "bybit": {
        "key": null,
        "secret": null
    }
}
```

Replace `null` values with your actual API credentials for the exchanges you want to use.

Sources: [conf.json.dist:2-40](), [README.md:22-33]()

### Notification Settings

The `notify` section configures notification channels:

```json
"notify": {
    "slack": {
        "webhook": null,
        "name": "crypto-bot",
        "icon_emoji": ":ghost:"
    },
    "mail": {
        "to": "example@example.de",
        "username": "foo@foo.de",
        "password": "bar",
        "server": null,
        "port": 465
    },
    "telegram" : {
        "chat_id": null,
        "token": null
    }
}
```

Sources: [conf.json.dist:41-58](), [README.md:109-139]()

### Logging Configuration

The `log` section configures logging to Telegram:

```json
"log": {
    "telegram": {
        "chatId": null,
        "token": null,
        "level": "debug"
    }
}
```

Sources: [conf.json.dist:59-65](), [README.md:137-139]()

### Webserver Settings

The `webserver` section configures the built-in web interface:

```json
"webserver": {
    "ip": "0.0.0.0",  // Listen on all interfaces
    "port": 8080,
    "username": null, // Set for basic authentication
    "password": null  // Set for basic authentication
}
```

Sources: [conf.json.dist:66-71](), [README.md:141-150](), [README.md:152-180]()

### Tick Settings

The `tick` section controls timing parameters for various operations:

```json
"tick": {
    "default": null,
    "warmup": null,
    "signal": null,
    "watchdog": null,
    "ordering": null,
    "pair_signal_concurrency": null
}
```

Sources: [conf.json.dist:72-79]()

### Order Settings

The `order` section configures order execution parameters:

```json
"order": {
    "retry": null,
    "retry_ms": null
}
```

Sources: [conf.json.dist:80-83]()

### Dashboard and Trading Desks Configuration

These sections configure the UI components:

```json
"dashboard": {
    "periods": ["15m", "1h"]
},
"desks": [
    {
        "name": "Top 10",
        "grid": 4,
        "intervals": [15, 60, 1440],
        "height": 400,
        "pairs": [
            {"symbol": "bitmex:XBTUSD"},
            {"symbol": "bitmex:ETHUSD"},
            ...
        ]
    }
]
```

The `desks` section defines panels in the UI for monitoring groups of trading pairs.

Sources: [conf.json.dist:84-161]()

## instance.js Structure

The `instance.js` file defines the trading pairs and their associated settings. It exports an object with a `symbols` array, where each item represents a trading pair configuration.

### Basic Structure

```javascript
var c = module.exports = {}

c.symbols = []

// Add trading pair configurations
c.symbols.push({
    'symbol': 'XBTUSD',
    'periods': ['1m', '15m', '1h'],
    'exchange': 'bitmex',
    'state': 'watch',
    'strategies': [ ... ],
    'watchdogs': [ ... ],
    'trade': { ... },
    'extra': { ... }
})
```

Sources: [instance.js.dist:1-254]()

### Symbol Configuration Properties

Each symbol configuration object can have the following properties:

| Property | Description | Example |
|----------|-------------|---------|
| `symbol` | The trading pair symbol | `'XBTUSD'`, `'BTCUSDT'` |
| `periods` | Time periods to track | `['1m', '15m', '1h']` |
| `exchange` | Exchange to use | `'bitmex'`, `'binance'`, `'bitfinex'` |
| `state` | Operating state | `'watch'` (monitoring), `'trade'` (active trading) |
| `strategies` | Array of strategy configurations | See below |
| `watchdogs` | Array of risk management configurations | See below |
| `trade` | Trading parameters | See below |
| `extra` | Exchange-specific settings | See below |

Sources: [instance.js.dist:134-181](), [instance.js.dist:184-224](), [instance.js.dist:226-254]()

### Strategy Configuration

The `strategies` property is an array of strategy configurations:

```javascript
'strategies': [
    {
        'strategy': 'cci',
        'options': {
            'period': '15m'
        }
    },
    {
        'strategy': 'macd',
        'options': {
            'period': '1h'
        }
    },
    {
        'strategy': 'obv_pump_dump'
    }
]
```

Each strategy configuration has:
- `strategy`: The strategy name (e.g., `'cci'`, `'macd'`, `'obv_pump_dump'`)
- `options`: Strategy-specific options (varies by strategy)

Sources: [instance.js.dist:163-178](), [instance.js.dist:206-221](), [instance.js.dist:236-251](), [README.md:201-221]()

### Watchdog Configuration

The `watchdogs` property configures risk management tools:

```javascript
'watchdogs': [
    {
        'name': 'stoploss',
        'percent': 3,
    },
    {
        'name': 'risk_reward_ratio',
        'target_percent': 3,
        'stop_percent': 3,
    }
]
```

Common watchdogs include:
- `stoploss`: Sets a stop-loss at a specified percentage
- `risk_reward_ratio`: Sets take-profit and stop-loss levels
- `stoploss_watch`: Monitors for price falls without placing orders
- `trailing_stop`: Implements a trailing stop strategy

Sources: [instance.js.dist:152-162](), [instance.js.dist:194-198](), [README.md:225-254]()

### Trading Configuration

The `trade` property configures trading parameters:

```javascript
'trade': {
    'capital': 0.015,           // Amount of asset to trade
    'currency_capital': 50,     // Amount of currency to use
    'balance_percent': 75,      // Percentage of balance to use
}
```

You can specify one of the following:
- `capital`: Fixed amount of the base asset to trade
- `currency_capital`: Fixed amount of the quote currency to use
- `balance_percent`: Percentage of available balance to use (Bitfinex only)

Sources: [instance.js.dist:149-151](), [instance.js.dist:203-205](), [README.md:284-299]()

### Exchange-Specific Configuration

The `extra` property provides exchange-specific settings:

```javascript
'extra': {
    'bitmex_leverage': 5,
    'bitmex_rest_order_sync': 45000
}
```

Common extra settings include:
- `bitmex_leverage`: Leverage level for BitMEX
- `bybit_leverage`: Leverage level for Bybit
- `bitmex_rest_order_sync`: Interval for syncing orders via REST API

Sources: [instance.js.dist:145-148](), [instance.js.dist:200-202](), [README.md:365-383]()

## Trading Strategy Configuration

For live trading, strategies must be defined inside the `trade` property:

```javascript
'trade': {
    'currency_capital': 50,
    'strategies': [
        {
            'strategy': 'dip_catcher',
            'interval': '15m',
            'options': {
                'period': '15m'
            }
        }
    ]
}
```

This configuration tells the bot to actively trade using the specified strategy.

Sources: [README.md:301-318](), [README.md:330-361]()

## Tick Intervals

By default, strategies are evaluated every full minute. You can customize this interval:

```javascript
{
    "strategy": "cci",
    "interval": "15m"  // Run every 15 minutes
}
```

Supported time units are "m" (minutes) and "s" (seconds).

Sources: [README.md:258-280]()

## Examples

### Basic Monitoring Configuration

```javascript
c.symbols.push({
    'symbol': 'BTCUSDT',
    'periods': ['1m', '15m', '1h'],
    'exchange': 'binance',
    'state': 'watch',
    'strategies': [
        {
            'strategy': 'cci',
            'options': {
                'period': '15m'
            }
        }
    ]
})
```

### Active Trading Configuration

```javascript
c.symbols.push({
    'symbol': 'BTCUSDT',
    'periods': ['1m', '15m', '1h'],
    'exchange': 'binance',
    'state': 'watch',
    'trade': {
        'currency_capital': 100,  // Use 100 USDT for trading
        'strategies': [
            {
                'strategy': 'dip_catcher',
                'interval': '15m',
                'options': {
                    'period': '15m'
                }
            }
        ]
    },
    'watchdogs': [
        {
            'name': 'stoploss',
            'percent': 3,
        }
    ]
})
```

Sources: [README.md:330-361]()

## Dynamic Configuration

The `instance.js` file can use utility functions for more advanced initialization:

```javascript
const InstanceUtil = require('./src/utils/instance_util');

c.init = async () => {
    // Initialize Binance futures pairs
    c.symbols.push(
        ...(await InstanceUtil.binanceFuturesInit(pair => {
            pair.trade = { currency_capital: 50 };
            return pair;
        }))
    );
}
```

This approach dynamically fetches available trading pairs from exchanges.

Sources: [instance.js.dist:5-60]()

## Summary

The configuration files (`conf.json` and `instance.js`) are the primary means of customizing the crypto-trading-bot. The `conf.json` file handles system-wide settings like exchange credentials and UI configuration, while `instance.js` defines which trading pairs to monitor or trade and what strategies to apply.

To get started:
1. Copy the template files: `cp conf.json.dist conf.json` and `cp instance.js.dist instance.js`
2. Edit `conf.json` to add your exchange API credentials and customize settings
3. Edit `instance.js` to define the trading pairs and strategies you want to use
4. Start the bot: `npm start`

For more detailed information on trading strategies, see page [Trading Strategies](#6).

---

# Page: Core Architecture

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

# Page: Service Locator Pattern

# Service Locator Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bot.sql](bot.sql)
- [src/modules/http.js](src/modules/http.js)
- [src/modules/services.js](src/modules/services.js)
- [src/utils/instance_util.js](src/utils/instance_util.js)

</details>



## Overview and Purpose

The Service Locator Pattern forms the core architectural foundation of the crypto-trading-bot system. This wiki page documents how the pattern is implemented, its role in managing dependencies, and how it facilitates the interaction between various components of the application.

The service locator in this codebase centralizes dependency management, acts as a factory for system services, and implements lazy initialization to optimize resource usage. It serves as the backbone for the entire application, handling everything from exchange connections to order execution and technical analysis.

For a broader view of the overall system architecture, see [Core Architecture](#3).

Sources: [src/modules/services.js:1-763]()

## Implementation Details

The service locator is implemented in the `services.js` file as a module that exposes methods for retrieving various services. It uses a lazy initialization approach, where services are only created when first requested, and then cached for future use.

```mermaid
flowchart TB
    subgraph "Service Locator Module"
        boot["boot() Method"]
        getters["Service Getter Methods"]
        instances["Service Instances (Cached)"]
        
        boot -->|"initializes"| config
        getters -->|"lazy initializes"| instances
        config -->|"configures"| instances
    end
    
    subgraph "External Components"
        server["Web Server"]
        trade["Trading Engine"]
        backtest["Backtesting System"]
    end
    
    server -->|"requests services"| getters
    trade -->|"requests services"| getters
    backtest -->|"requests services"| getters
```

The service locator performs these key functions:

1. **System Bootstrapping**: The `boot()` method loads configuration from `conf.json` and initializes the application environment
2. **Service Management**: Provides getter methods for all services with singleton pattern implementation
3. **Dependency Resolution**: Automatically resolves dependencies between services
4. **Resource Management**: Ensures efficient resource utilization through lazy initialization

Sources: [src/modules/services.js:126-762]()

## Service Registry Architecture

The service locator implements a registry of services that can be accessed throughout the application. Services are organized by functionality and dependencies are managed internally.

```mermaid
classDiagram
    class "ServiceLocator" {
        -database
        -eventEmitter
        -logger
        -config
        -tickers
        +boot()
        +getDatabase()
        +getEventEmitter()
        +getLogger()
        +getTickers()
        +getExchangeManager()
        +getStrategyManager()
        +getHttpPairs()
        +createWebserverInstance()
        +createTradeInstance()
    }
    
    class "Core Services" {
        Database
        EventEmitter
        Logger
        Config
    }
    
    class "Exchange Services" {
        ExchangeManager
        Binance
        BinanceFutures
        Bitmex
        Bybit
        Bitfinex
    }
    
    class "Trading Services" {
        OrderExecutor
        PairStateManager
        StopLossCalculator
        RiskRewardCalculator
    }
    
    class "Analysis Services" {
        TechnicalAnalysis
        StrategyManager
        CandlestickRepository
        SignalRepository
    }
    
    class "Web Services" {
        Http
        SignalHttp
        PairsHttp
        LogsHttp
    }
    
    "ServiceLocator" --> "Core Services" : creates/manages
    "ServiceLocator" --> "Exchange Services" : creates/manages
    "ServiceLocator" --> "Trading Services" : creates/manages
    "ServiceLocator" --> "Analysis Services" : creates/manages
    "ServiceLocator" --> "Web Services" : creates/manages
```

Sources: [src/modules/services.js:150-611]()

## Lazy Initialization Pattern

All services in the service locator use a lazy initialization pattern. This means services are only created when first requested, conserving system resources.

Here's a typical lazy initialization pattern used throughout the service locator:

```javascript
// Example of the pattern used for all services
getExampleService: function() {
  if (exampleService) {
    return exampleService;
  }

  return (exampleService = new ExampleService(
    this.getDependencyOne(),
    this.getDependencyTwo()
  ));
}
```

This pattern is consistently applied to all services, ensuring efficient resource usage and proper dependency resolution.

Sources: [src/modules/services.js:150-611]()

## Core Services

The following table lists the core services provided by the service locator:

| Service | Description | Method | Dependencies |
|---------|-------------|--------|-------------|
| Database | SQLite database access | `getDatabase()` | None |
| EventEmitter | Application event bus | `getEventEmitter()` | None |
| Logger | Logging service | `getLogger()` | Database, Config |
| Config | Application configuration | `getConfig()` | None |
| Tickers | Price ticker management | `getTickers()` | None |
| Queue | Task queue | `getQueue()` | None |
| SystemUtil | System utilities | `getSystemUtil()` | Config |

Sources: [src/modules/services.js:150-200](), [src/modules/services.js:294-362](), [src/modules/services.js:491-497](), [src/modules/services.js:547-561]()

## Exchange Integration Services

The service locator provides access to various exchange integrations:

```mermaid
flowchart TB
    ServiceLocator["ServiceLocator Module"]
    
    subgraph "Exchange Services"
        ExchangeManager["ExchangeManager\n(Manages all exchanges)"]
        
        subgraph "Exchange Implementations"
            Binance["Binance"]
            BinanceMargin["BinanceMargin"]
            BinanceFutures["BinanceFutures"]
            Bitmex["Bitmex"]
            Bybit["Bybit"]
            Bitfinex["Bitfinex"]
            CoinbasePro["CoinbasePro"]
            Noop["Noop (Testing)"]
        end
        
        ExchangePositionWatcher["ExchangePositionWatcher"]
        ExchangeOrderWatchdog["ExchangeOrderWatchdogListener"]
        ExchangeCandleCombine["ExchangeCandleCombine"]
    end
    
    ServiceLocator -->|"getExchangeManager()"| ExchangeManager
    ServiceLocator -->|"getExchanges()"| "Exchange Implementations"
    ServiceLocator -->|"getExchangePositionWatcher()"| ExchangePositionWatcher
    ServiceLocator -->|"getExchangeOrderWatchdogListener()"| ExchangeOrderWatchdog
    ServiceLocator -->|"getExchangeCandleCombine()"| ExchangeCandleCombine
    
    ExchangeManager --> "Exchange Implementations" : manages
```

Sources: [src/modules/services.js:403-414](), [src/modules/services.js:585-697](), [src/modules/services.js:238-252](), [src/modules/services.js:593-603]()

## Trading and Order Services

The service locator provides a range of services for trade execution and order management:

| Service | Description | Method | Key Dependencies |
|---------|-------------|--------|-----------------|
| OrderExecutor | Executes orders on exchanges | `getOrderExecutor()` | ExchangeManager, Tickers |
| OrderCalculator | Calculates order parameters | `getOrderCalculator()` | Tickers, ExchangeManager |
| PairStateManager | Manages trading pair states | `getPairStateManager()` | PairConfig, PairStateExecution |
| PairStateExecution | Executes pair state changes | `getPairStateExecution()` | ExchangeManager, OrderCalculator |
| StopLossCalculator | Calculates stop-loss levels | `getStopLossCalculator()` | Tickers |
| RiskRewardRatioCalculator | Calculates risk/reward ratios | `getRiskRewardRatioCalculator()` | Logger |
| PairConfig | Configuration for trading pairs | `getPairConfig()` | Instances |

Sources: [src/modules/services.js:416-461](), [src/modules/services.js:464-489](), [src/modules/services.js:185-199]()

## Technical Analysis and Strategy Services

The service locator provides services for technical analysis and trading strategies:

```mermaid
flowchart TB
    ServiceLocator["ServiceLocator Module"]
    
    subgraph "Analysis & Strategy"
        TA["Technical Analysis (TA)"]
        StrategyManager["StrategyManager"]
        CandlestickRepository["CandlestickRepository"]
        CandlestickResample["CandlestickResample"]
        SignalRepository["SignalRepository"]
        SignalLogger["SignalLogger"]
        TechnicalAnalysisValidator["TechnicalAnalysisValidator"]
    end
    
    ServiceLocator -->|"getTa()"| TA
    ServiceLocator -->|"getStrategyManager()"| StrategyManager
    ServiceLocator -->|"getCandlestickRepository()"| CandlestickRepository
    ServiceLocator -->|"getCandlestickResample()"| CandlestickResample
    ServiceLocator -->|"getSignalRepository()"| SignalRepository
    ServiceLocator -->|"getSignalLogger()"| SignalLogger
    ServiceLocator -->|"getTechnicalAnalysisValidator()"| TechnicalAnalysisValidator
    
    TA --> CandlestickRepository : uses
    StrategyManager --> TechnicalAnalysisValidator : validates with
    SignalLogger --> SignalRepository : writes to
    CandlestickResample --> CandlestickRepository : reads/writes
```

Sources: [src/modules/services.js:164-170](), [src/modules/services.js:373-384](), [src/modules/services.js:262-292](), [src/modules/services.js:499-505](), [src/modules/services.js:539-545]()

## Web Interface and HTTP Services

The service locator provides services for the web interface:

| Service | Description | Method | Key Dependencies |
|---------|-------------|--------|-----------------|
| Http | Web server | `createWebserverInstance()` | Multiple services |
| SignalHttp | Signal-related API | `getSignalHttp()` | SignalRepository |
| PairsHttp | Trading pairs API | `getHttpPairs()` | Instances, ExchangeManager |
| LogsHttp | Logs API | `getLogsHttp()` | LogsRepository |
| CandleExportHttp | Candle export API | `getCandleExportHttp()` | CandlestickRepository |
| OrdersHttp | Orders API | `getOrdersHttp()` | Multiple services |

Sources: [src/modules/services.js:386-400](), [src/modules/services.js:270-276](), [src/modules/services.js:442-453](), [src/modules/services.js:514-521](), [src/modules/services.js:563-569](), [src/modules/services.js:571-583]()

## Service Initialization Flow

The service locator's boot process initializes the application environment before any services are created:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SL as "ServiceLocator"
    participant Inst as "Instance.js"
    participant Config as "conf.json"
    participant DB as "SQLite Database"
    participant Service1 as "Service1"
    participant Service2 as "Service2"
    
    App->>SL: boot(projectDir)
    SL->>Inst: require('instance')
    Inst-->>SL: return instances
    SL->>Inst: instances.init() (if exists)
    SL->>Config: load and parse
    Config-->>SL: configuration object
    SL->>DB: initialize
    
    Note over SL,DB: Services not initialized until requested
    
    App->>SL: getService1()
    SL->>SL: check if Service1 exists
    SL->>Service1: new Service1(dependencies)
    Service1-->>SL: return service instance
    SL-->>App: return Service1 instance
    
    App->>SL: getService2()
    SL->>SL: check if Service2 exists
    SL->>Service2: new Service2(Service1, otherDeps)
    Service2->>SL: getService1()
    SL-->>Service2: Service1 instance (already created)
    Service2-->>SL: return service instance
    SL-->>App: return Service2 instance
```

Sources: [src/modules/services.js:127-148]()

## Application Initialization

When the application starts, it uses the service locator to bootstrap the system:

```javascript
// Example of how the application uses the service locator to start
const services = require('./modules/services');

(async () => {
  // Boot the service locator
  await services.boot(__dirname);

  // Create and start the web server
  const webserver = services.createWebserverInstance();
  webserver.start();

  // Create and start the trading instance
  const trade = services.createTradeInstance();
  trade.start();
})();
```

The `boot()` method initializes the system, but most services are only created when explicitly requested through their respective getter methods.

Sources: [src/modules/services.js:127-148](), [src/modules/services.js:702-721](), [src/modules/services.js:386-400]()

## Database Management

The service locator manages the SQLite database connection, ensuring a single connection is maintained throughout the application:

```mermaid
flowchart TB
    ServiceLocator["ServiceLocator Module"]
    
    subgraph "Database Services"
        DB["SQLite Database\n(bot.db)"]
        
        subgraph "Repositories"
            CandlestickRepo["CandlestickRepository"]
            SignalRepo["SignalRepository"]
            TickerRepo["TickerRepository"]
            LogsRepo["LogsRepository"]
            TickerLogRepo["TickerLogRepository"]
        end
    end
    
    ServiceLocator -->|"getDatabase()"| DB
    ServiceLocator -->|"getCandlestickRepository()"| CandlestickRepo
    ServiceLocator -->|"getSignalRepository()"| SignalRepo
    ServiceLocator -->|"getTickerRepository()"| TickerRepo
    ServiceLocator -->|"getLogsRepository()"| LogsRepo
    ServiceLocator -->|"getTickerLogRepository()"| TickerLogRepo
    
    CandlestickRepo --> DB : uses
    SignalRepo --> DB : uses
    TickerRepo --> DB : uses
    LogsRepo --> DB : uses
    TickerLogRepo --> DB : uses
```

The database schema includes tables for candlesticks, tickers, signals, and logs, as defined in the `bot.sql` file.

Sources: [src/modules/services.js:150-162](), [src/modules/services.js:278-292](), [src/modules/services.js:507-537](), [bot.sql:1-84]()

## Service Usage Examples

Here's how components in the application use the service locator to access services:

1. The HTTP module accesses multiple services through constructor injection:

```javascript
// src/modules/http.js - Constructor receiving services
constructor(systemUtil, ta, signalHttp, backtest, exchangeManager, 
           pairsHttp, logsHttp, candleExportHttp, candleImporter, 
           ordersHttp, tickers, projectDir) {
  this.systemUtil = systemUtil;
  this.ta = ta;
  // ... other service assignments
}
```

2. The service locator creates the HTTP instance with all dependencies:

```javascript
// services.js - Creating the HTTP instance
createWebserverInstance: function() {
  return new Http(
    this.getSystemUtil(),
    this.getTa(),
    this.getSignalHttp(),
    this.getBacktest(),
    this.getExchangeManager(),
    this.getHttpPairs(),
    this.getLogsHttp(),
    this.getCandleExportHttp(),
    this.getCandleImporter(),
    this.getOrdersHttp(),
    this.getTickers(),
    parameters.projectDir
  );
}
```

Sources: [src/modules/http.js:10-24](), [src/modules/services.js:386-400]()

## Best Practices and Usage Guidelines

When working with the service locator in this application:

1. **Avoid direct service instantiation** - Always use the service locator to get service instances
2. **Follow the lazy initialization pattern** when adding new services
3. **Maintain singleton behavior** - Services should only be instantiated once
4. **Properly resolve dependencies** - Use other getter methods to retrieve service dependencies
5. **Use constructor injection** - Pass services to constructors rather than importing the service locator

## Conclusion

The Service Locator Pattern provides a robust foundation for the crypto-trading-bot's architecture. It centralizes dependency management, ensures proper service initialization, and facilitates interaction between various components. By using lazy initialization, it also optimizes resource usage, creating services only when needed.

Understanding this pattern is crucial for working with the codebase effectively, whether you're enhancing existing functionality or adding new features.

Sources: [src/modules/services.js:1-763]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bot.sql](bot.sql)

</details>



This document describes the SQLite database schema used by the crypto-trading-bot system for storing market data, trading signals, and system logs. The database is a core component of the bot's architecture, providing persistent storage for historical analysis and operational functionality.

## Overview

The bot uses an SQLite database with six primary tables:

1. `candlesticks` - Stores OHLC price data for technical analysis
2. `candlesticks_log` - Records incoming candlestick data with timestamps
3. `ticker` - Maintains current market prices
4. `ticker_log` - Logs ticker data history
5. `signals` - Records trading signals generated by strategies
6. `logs` - Stores system operational logs

## Database Entity Relationship Diagram

```mermaid
erDiagram
    "candlesticks" {
        int id PK "PRIMARY KEY AUTOINCREMENT"
        string exchange "Exchange identifier"
        string symbol "Trading pair"
        string period "Timeframe (1m, 5m, 1h, etc.)"
        int time "Unix timestamp"
        real open "Opening price"
        real high "Highest price"
        real low "Lowest price"
        real close "Closing price"
        real volume "Trading volume"
    }
    
    "candlesticks_log" {
        int id PK "PRIMARY KEY AUTOINCREMENT"
        bigint income_at "Timestamp when received"
        string exchange "Exchange identifier"
        string symbol "Trading pair"
        string period "Timeframe"
        int time "Unix timestamp"
        real open "Opening price"
        real high "Highest price"
        real low "Lowest price"
        real close "Closing price"
        real volume "Trading volume"
    }
    
    "ticker" {
        int id PK "PRIMARY KEY AUTOINCREMENT"
        string exchange "Exchange identifier"
        string symbol "Trading pair"
        real ask "Current ask price"
        real bid "Current bid price"
        int updated_at "Last update timestamp"
    }
    
    "ticker_log" {
        int id PK "PRIMARY KEY AUTOINCREMENT"
        string exchange "Exchange identifier"
        string symbol "Trading pair"
        real ask "Ask price at time of record"
        real bid "Bid price at time of record"
        bigint income_at "Timestamp when received"
    }
    
    "signals" {
        int id PK "PRIMARY KEY AUTOINCREMENT"
        string exchange "Exchange identifier"
        string symbol "Trading pair"
        real ask "Ask price at signal time"
        real bid "Bid price at signal time"
        text options "JSON-encoded options"
        string side "Trading direction (long/short)"
        string strategy "Strategy identifier"
        bigint income_at "Timestamp when generated"
        string state "Signal state"
    }
    
    "logs" {
        string uuid PK "PRIMARY KEY"
        string level "Log level (info, error, etc.)"
        text message "Log content"
        int created_at "Creation timestamp"
    }
```

Sources: [bot.sql:1-84]()

## Table Structures

### Candlesticks Table

This table stores historical price data in OHLC (Open, High, Low, Close) format, which forms the foundation for technical analysis.

```sql
CREATE TABLE IF NOT EXISTS candlesticks (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  exchange   VARCHAR(255) NULL,
  symbol     VARCHAR(255) NULL,
  period     VARCHAR(255) NULL,
  time       INTEGER      NULL,
  open       REAL         NULL,
  high       REAL         NULL,
  low        REAL         NULL,
  close      REAL         NULL,
  volume     REAL         NULL
);
```

Indices:
- `unique_candle`: Unique constraint on (exchange, symbol, period, time)
- `time_idx`: Optimizes time-based queries
- `exchange_symbol_idx`: Improves filtering by exchange and symbol

Sources: [bot.sql:3-20]()

### Candlesticks Log Table

Records all incoming candlestick data with timestamp information, providing an audit trail of data acquisition.

```sql
CREATE TABLE IF NOT EXISTS candlesticks_log (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  income_at  BIGINT       NULL,
  exchange   VARCHAR(255) NULL,
  symbol     VARCHAR(255) NULL,
  period     VARCHAR(255) NULL,
  time       INTEGER      NULL,
  open       REAL         NULL,
  high       REAL         NULL,
  low        REAL         NULL,
  close      REAL         NULL,
  volume     REAL         NULL
);
```

Index:
- `candle_idx`: Facilitates querying by exchange, symbol, period, and time

Sources: [bot.sql:22-36]()

### Ticker Table

Maintains the current market prices (bid/ask) for trading pairs across different exchanges.

```sql
CREATE TABLE IF NOT EXISTS ticker (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  exchange   VARCHAR(255) NULL,
  symbol     VARCHAR(255) NULL,
  ask        REAL         NULL,
  bid        REAL         NULL,
  updated_at INT          NULL
);
```

Index:
- `ticker_unique`: Ensures only one current price record exists per exchange and symbol pair

Sources: [bot.sql:38-48]()

### Ticker Log Table

Records historical ticker data as it is received, providing a time series of price movements.

```sql
CREATE TABLE IF NOT EXISTS ticker_log (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  exchange   VARCHAR(255) NULL,
  symbol     VARCHAR(255) NULL,
  ask        REAL         NULL,
  bid        REAL         NULL,
  income_at  BIGINT       NULL
);
```

Indices:
- `ticker_log_idx`: Optimizes queries by exchange and symbol
- `ticker_log_time_idx`: Improves time series queries by exchange, symbol, and timestamp

Sources: [bot.sql:50-59]()

### Signals Table

Stores trading signals generated by the bot's strategies, which may lead to trade execution.

```sql
CREATE TABLE IF NOT EXISTS signals (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  exchange   VARCHAR(255) NULL,
  symbol     VARCHAR(255) NULL,
  ask        REAL         NULL,
  bid        REAL         NULL,
  options    TEXT         NULL,
  side       VARCHAR(50)  NULL,
  strategy   VARCHAR(50)  NULL,
  income_at  BIGINT       NULL,
  state      VARCHAR(50)  NULL
);
```

Index:
- `symbol_idx`: Optimizes queries filtering by exchange and symbol

Sources: [bot.sql:61-74]()

### Logs Table

Stores system logs for monitoring and debugging purposes.

```sql
CREATE TABLE IF NOT EXISTS logs (
  uuid       VARCHAR(64) PRIMARY KEY,
  level      VARCHAR(32) NOT NULL,
  message    TEXT NULL,
  created_at INT NOT NULL
);
```

Indices:
- `created_at_idx`: Facilitates time-based log queries
- `level_created_at_idx`: Optimizes filtering logs by level and time
- `level_idx`: Improves filtering logs by level only

Sources: [bot.sql:75-84]()

## Data Flow Through the Database

The following diagram illustrates how data flows into and out of the database within the trading bot system:

```mermaid
flowchart TD
    subgraph "ExchangeData"
        ExAPI["Exchange APIs"]
    end
    
    subgraph "DataAcquisition"
        CandleImporter["Candle Service"]
        TickerCollector["Ticker Service"]
    end
    
    subgraph "SQLiteDatabase"
        CandlesTable["candlesticks Table"]
        CandlesLogTable["candlesticks_log Table"]
        TickerTable["ticker Table"]
        TickerLogTable["ticker_log Table"]
        SignalsTable["signals Table"]
        LogsTable["logs Table"]
    end
    
    subgraph "TradingComponents"
        TechnicalAnalysis["Technical Analysis System"]
        StrategyManager["Strategy Manager"]
        SignalSystem["Signal System"]
        LogSystem["Log System"]
    end
    
    ExAPI -->|"OHLCV Data"| CandleImporter
    ExAPI -->|"Price Quotes"| TickerCollector
    
    CandleImporter -->|"INSERT INTO candlesticks"| CandlesTable
    CandleImporter -->|"INSERT INTO candlesticks_log"| CandlesLogTable
    
    TickerCollector -->|"INSERT/UPDATE ticker"| TickerTable
    TickerCollector -->|"INSERT INTO ticker_log"| TickerLogTable
    
    CandlesTable -->|"SELECT Historical Data"| TechnicalAnalysis
    TickerTable -->|"SELECT Current Prices"| StrategyManager
    
    TechnicalAnalysis -->|"Indicator Values"| StrategyManager
    StrategyManager -->|"Trade Signals"| SignalSystem
    SignalSystem -->|"INSERT INTO signals"| SignalsTable
    
    LogSystem -->|"INSERT INTO logs"| LogsTable
```

Sources: [bot.sql:1-84]()

## Database Schema Role in System Architecture

The database serves several critical functions within the trading bot architecture:

1. **Market Data Repository**: 
   - The `candlesticks` and `ticker` tables provide the foundational data for technical analysis.
   - Historical data enables backtesting and strategy optimization.

2. **Signal Persistence**:
   - The `signals` table maintains the history of generated trading signals, which is essential for:
     - Trade execution tracking
     - Strategy performance evaluation
     - Debugging and system auditing

3. **System Monitoring**:
   - The `logs` table enables system monitoring, troubleshooting, and performance analysis.

## Database Optimization Techniques

The schema incorporates several optimization techniques:

1. **Strategic Indexing**:
   - Indices are created on frequently queried columns and combinations
   - Unique constraints enforce data integrity while improving lookup performance

2. **Data Segregation**:
   - Separation of current data (main tables) from historical logs
   - Enables efficient access to the most relevant data

3. **Vacuum Configuration**:
   - `PRAGMA auto_vacuum = INCREMENTAL;` manages database file size efficiently
   - Reduces fragmentation and improves overall performance

Sources: [bot.sql:1]()

## Relationship to Other System Components

The database schema provides the foundation for several key systems in the trading bot:

- **Technical Analysis System**: Consumes candlestick data for indicator calculations
- **Strategy System**: Utilizes both current and historical data for decision-making
- **Signal System**: Records signals and their states for trade execution
- **Web Interface**: Displays data from various tables in the dashboard and reports

For more details on these systems, see:
- [Technical Analysis System](#5)
- [Trading Strategies](#6)
- [Web Interface](#8)

---

# Page: Exchange Integrations

# Exchange Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dict/order.js](src/dict/order.js)
- [src/exchange/binance.js](src/exchange/binance.js)
- [src/exchange/binance_margin.js](src/exchange/binance_margin.js)
- [src/exchange/bitfinex.js](src/exchange/bitfinex.js)
- [src/exchange/bybit.js](src/exchange/bybit.js)
- [src/exchange/coinbase_pro.js](src/exchange/coinbase_pro.js)
- [src/modules/listener/exchange_order_watchdog_listener.js](src/modules/listener/exchange_order_watchdog_listener.js)
- [src/modules/order/risk_reward_ratio_calculator.js](src/modules/order/risk_reward_ratio_calculator.js)
- [src/utils/common_util.js](src/utils/common_util.js)
- [src/utils/order_util.js](src/utils/order_util.js)
- [src/utils/queue.js](src/utils/queue.js)
- [test/exchange/binance.test.js](test/exchange/binance.test.js)
- [test/exchange/binance/account-info.json](test/exchange/binance/account-info.json)
- [test/exchange/binance/orders.json](test/exchange/binance/orders.json)
- [test/exchange/bitfinex.test.js](test/exchange/bitfinex.test.js)
- [test/exchange/bitmex.test.js](test/exchange/bitmex.test.js)
- [test/exchange/bybit.test.js](test/exchange/bybit.test.js)
- [test/exchange/bybit/ws-orders.json](test/exchange/bybit/ws-orders.json)
- [test/exchange/coinbase_pro.test.js](test/exchange/coinbase_pro.test.js)
- [test/modules/listener/exchange_order_watchdog_listener.test.js](test/modules/listener/exchange_order_watchdog_listener.test.js)
- [test/modules/listener/tick_listener.test.js](test/modules/listener/tick_listener.test.js)
- [test/modules/strategy/strategies/awesome_oscillator_cross_zero.test.js](test/modules/strategy/strategies/awesome_oscillator_cross_zero.test.js)

</details>



This document outlines how the crypto-trading-bot connects to and interacts with various cryptocurrency exchanges. It covers the exchange interface architecture, supported exchanges, common integration patterns, and specific implementation details.

For information about order management specifically, see [Order Management](#7).

## Exchange Interface Architecture

The trading bot uses a common interface pattern that allows it to interact with multiple cryptocurrency exchanges in a consistent way, while handling the specific implementation details for each exchange API.

```mermaid
classDiagram
    class ExchangeInterface {
        <<interface>>
        +getName()
        +start(config, symbols)
        +order(order)
        +updateOrder(id, order)
        +cancelOrder(id)
        +cancelAll(symbol)
        +getOrders()
        +findOrderById(id)
        +getOrdersForSymbol(symbol)
        +getPositions()
        +getPositionForSymbol(symbol)
        +calculatePrice(price, symbol)
        +calculateAmount(amount, symbol)
        +isInverseSymbol(symbol)
    }
    
    ExchangeInterface <|-- Binance
    ExchangeInterface <|-- BinanceMargin
    ExchangeInterface <|-- BinanceFutures
    ExchangeInterface <|-- Bitmex
    ExchangeInterface <|-- Bybit
    ExchangeInterface <|-- BitfinexPro
    ExchangeInterface <|-- CoinbasePro
    
    class Binance {
        -client
        -tickers
        -positions
        -orders
        -balances
        -orderbag
        +start(config, symbols)
        +syncOrders()
        +syncBalances()
        +syncPairInfo()
        +triggerOrder(order)
    }
    
    class Bybit {
        -client
        -tickers
        -positions
        -orders
        -throttler
        +syncOrdersViaRestApi(symbols)
        +syncPositionViaRestApi()
        +updateLeverage(symbol)
        +triggerOrder(order)
    }
    
    class BitfinexPro {
        -client
        -tickers
        -positions
        -orders
        -balances
        +openPublicWebsocketChunk(subscriptions)
        +openAuthenticatedPublicWebsocket(apiKey, apiSecret)
        +onPositionUpdate(position)
    }
    
    class CoinbasePro {
        -client
        -tickers
        -positions
        -orders
        -balances
        -fills
        +calculateEntryOnFills(fills, size)
        +syncSymbolDetails()
    }
```

Sources: 
- [src/exchange/binance.js:15-748](src/exchange/binance.js:15-748)
- [src/exchange/bybit.js:19-1162](src/exchange/bybit.js:19-1162)
- [src/exchange/bitfinex.js:16-603](src/exchange/bitfinex.js:16-603)
- [src/exchange/binance_margin.js:18-630](src/exchange/binance_margin.js:18-630)

## Exchange Communication Flow

Each exchange integration manages its own API communication, authentication, and data processing. The diagram below illustrates how the trading bot interacts with exchange APIs:

```mermaid
sequenceDiagram
    participant TB as "Trading Bot"
    participant EM as "Exchange Manager"
    participant EI as "Exchange Implementation"
    participant API as "Exchange API/WebSocket"
    
    Note over TB,API: Initialization
    TB->>EM: Get exchange by name
    EM->>EI: Initialize exchange
    EI->>API: Establish connections (REST/WebSocket)
    
    Note over TB,API: Market Data Flow
    API->>EI: Ticker updates (WebSocket)
    EI->>TB: Emit ticker events
    API->>EI: Candlestick updates
    EI->>TB: Process and store candles
    
    Note over TB,API: Trading Operations
    TB->>EI: Create/Update/Cancel order
    EI->>API: Send API request
    API->>EI: Return response
    EI->>TB: Return formatted result
    
    Note over TB,API: Position/Balance Updates
    API->>EI: Position updates (WebSocket)
    EI->>TB: Update internal positions
    API->>EI: Balance updates (WebSocket)
    EI->>TB: Update internal balances
```

Sources:
- [src/exchange/binance.js:32-150](src/exchange/binance.js:32-150)
- [src/exchange/bybit.js:40-292](src/exchange/bybit.js:40-292)
- [src/exchange/bitfinex.js:27-602](src/exchange/bitfinex.js:27-602)

## Supported Exchanges

The bot currently supports the following exchanges:

| Exchange | Implementation | Features | Notes |
|----------|----------------|----------|-------|
| Binance | Standard, Margin, Futures | Spot trading, Margin trading, Futures | Most comprehensive implementation |
| BitMEX | Standard | Perpetual contracts | Inverse pricing model |
| Bybit | Standard | Perpetual contracts | Supports leverage configuration |
| Bitfinex | Standard | Spot and margin trading | WebSocket chunking for subscription limits |
| Coinbase Pro | Standard | Spot trading | Uses fills for position entry price calculations |

Sources:
- [src/exchange/binance.js:15-748](src/exchange/binance.js:15-748)
- [src/exchange/binance_margin.js:18-630](src/exchange/binance_margin.js:18-630)
- [src/exchange/bybit.js:19-1162](src/exchange/bybit.js:19-1162)
- [src/exchange/bitfinex.js:16-603](src/exchange/bitfinex.js:16-603)
- [src/exchange/coinbase_pro.js:14-1039](src/exchange/coinbase_pro.js:14-1039)

## Common Implementation Patterns

### Exchange Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> Connecting
    Connecting --> Connected
    Connected --> DataSync
    DataSync --> Ready
    
    Ready --> OrderManagement
    Ready --> PositionTracking
    Ready --> MarketDataProcessing
    
    Connected --> Reconnecting
    Reconnecting --> Connected
    
    Ready --> ConnectionLost
    ConnectionLost --> Reconnecting
    
    state Initialization {
        [*] --> LoadConfig
        LoadConfig --> PrepareSymbols
        PrepareSymbols --> SetupQueues
    }
    
    state DataSync {
        [*] --> SyncBalances
        [*] --> SyncPositions
        [*] --> SyncOrders
        [*] --> SyncPairInfo
    }
```

Sources:
- [src/exchange/binance.js:32-83](src/exchange/binance.js:32-83)
- [src/exchange/bybit.js:40-61](src/exchange/bybit.js:40-61)

### Common Patterns Across Exchange Implementations

1. **WebSocket Connections**:
   - All exchanges use WebSockets for real-time data
   - Automatic reconnection handling
   - Subscription to specific channels (ticker, trades, orders, positions)

2. **REST API**:
   - Used for order management and data synchronization
   - Throttled requests to prevent rate limiting
   - Error handling with retry mechanisms

3. **State Management**:
   - Internal caching of orders, positions, and balances
   - Regular synchronization with exchange
   - Event-based updates for real-time changes

4. **Order Processing**:
   - Standardized order format conversion
   - Status mapping between exchange-specific and internal representation
   - Order tracking through `OrderBag` utility

Sources:
- [src/exchange/binance.js:539-578](src/exchange/binance.js:539-578)
- [src/exchange/bybit.js:127-228](src/exchange/bybit.js:127-228)
- [src/exchange/binance.js:580-597](src/exchange/binance.js:580-597)

## Exchange-Specific Implementation Details

### Binance Implementation

The Binance implementation supports three modes:
- Standard spot trading
- Margin trading
- Futures trading

Key features:
- WebSocket connection for real-time data
- Order management with proper status handling
- Position entry calculation based on trade history
- Regular synchronization with REST API

The implementation handles:
- Ticker data via WebSocket subscription
- Candlestick data both via backfill and real-time websocket
- Order updates via WebSocket events with REST API fallback
- Position tracking synthesized from balance and trade history

```javascript
// Example order creation
async order(order) {
  const payload = Binance.createOrderBody(order);
  let result;

  try {
    result = await this.client.order(payload);
  } catch (e) {
    this.logger.error(`Binance: order create error: ${JSON.stringify(e.code, e.message, order, payload)}`);

    if ((e.message && e.message.toLowerCase().includes('insufficient balance')) || (e.code && e.code === -2010)) {
      return ExchangeOrder.createRejectedFromOrder(order, `${e.code} - ${e.message}`);
    }

    return undefined;
  }

  const exchangeOrder = Binance.createOrders(result)[0];
  this.triggerOrder(exchangeOrder);
  return exchangeOrder;
}
```

Sources:
- [src/exchange/binance.js:152-170](src/exchange/binance.js:152-170)
- [src/exchange/binance.js:32-150](src/exchange/binance.js:32-150)

### Bybit Implementation

The Bybit implementation focuses on futures trading with leverage support.

Key features:
- Comprehensive WebSocket event handling
- Support for stop orders and conditional orders
- Position synchronization with profit calculation
- Leverage management

```javascript
// Leverage configuration
async updateLeverage(symbol) {
  const config = this.symbols.find(cSymbol => cSymbol.symbol === symbol);
  if (!config) {
    this.logger.error(`Bybit: Invalid leverage config for:${symbol}`);
    return;
  }

  // use default leverage to "3"
  const leverageSize = _.get(config, 'extra.bybit_leverage', 5);
  if (leverageSize < 0 || leverageSize > 100) {
    throw Error(`Invalid leverage size for: ${leverageSize} ${symbol}`);
  }

  // we dont get the selected leverage value in websocket or api endpoints
  // so we update them only in a given time window; system overload is often blocked
  if (symbol in this.leverageUpdated && this.leverageUpdated[symbol] > moment().subtract(45, 'minutes')) {
    this.logger.debug(`Bybit: leverage update not needed: ${symbol}`);
    return;
  }

  if (await this.getPositionForSymbol(symbol)) {
    this.logger.debug(`Bybit: leverage update with open position not needed: ${symbol}`);
    return;
  }

  // Implementation continues...
}
```

Sources:
- [src/exchange/bybit.js:607-677](src/exchange/bybit.js:607-677)
- [src/exchange/bybit.js:40-246](src/exchange/bybit.js:40-246)

### Bitfinex Implementation

Bitfinex implementation supports margin trading and handles the complex WebSocket API.

Key features:
- WebSocket chunking to handle subscription limits
- Separate authenticated and public WebSockets
- Position and order state management
- Trade and ticker processing

```javascript
// WebSocket chunking implementation
openPublicWebsocketChunk(subscriptions, index) {
  const me = this;

  me.logger.debug(`Bitfinex: public websocket ${index} chunks connecting: ${JSON.stringify(subscriptions)}`);

  const ws = new BFX({
    transform: true,
    ws: {
      autoReconnect: true,
      reconnectDelay: 10 * 1000,
      packetWDDelay: 60 * 1000 // - watch-dog forced reconnection delay
    }
  }).ws();

  // Additional WebSocket setup...
}
```

Sources:
- [src/exchange/bitfinex.js:423-518](src/exchange/bitfinex.js:423-518)
- [src/exchange/bitfinex.js:526-602](src/exchange/bitfinex.js:526-602)

### Coinbase Pro Implementation

Coinbase Pro implementation focuses on spot trading and has unique position tracking.

Key features:
- Fill-based position entry price calculation
- Candlestick generation from trades
- REST API synchronization
- WebSocket connection for real-time data

```javascript
// Unique position entry calculation from fills
static calculateEntryOnFills(fills, size) {
  // Sort by time descending, most recent first
  const sortedFills = _.orderBy(fills, ['created_at'], ['desc']);

  // Only consider fills from the last 7 days
  const recentFills = sortedFills.filter(fill => {
    return moment().diff(moment(fill.created_at), 'days') <= 7;
  });

  let remainingAmount = size;
  const entries = [];

  // Find fills that make up our position
  for (const fill of recentFills) {
    // Only consider buys for long positions
    if (fill.side !== 'buy') {
      continue;
    }

    const fillAmount = parseFloat(fill.size);
    
    // Position size exceeded or filled
    if (remainingAmount <= 0) {
      break;
    }

    // Add the fill data
    // Implementation continues...
  }

  // Calculate the entry price
  // Implementation continues...
}
```

Sources:
- [src/exchange/coinbase_pro.js:1-36](src/exchange/coinbase_pro.js:1-36)
- [test/exchange/coinbase_pro.test.js:8-39](test/exchange/coinbase_pro.test.js:8-39)

## Order Management Flow

```mermaid
flowchart TD
    StrategySystem["Strategy System"] -->|"Generates Signal"| OrderExecutor["Order Executor"]
    
    OrderExecutor -->|"Creates Order"| ExchangeManager["Exchange Manager"]
    ExchangeManager -->|"Routes to"| ExchangeImplementation["Exchange Implementation"]
    
    ExchangeImplementation -->|"Formats Order"| OrderBodyCreation["Order Body Creation"]
    OrderBodyCreation -->|"Sends to"| ExchangeAPI["Exchange API"]
    
    ExchangeAPI -->|"Returns Response"| OrderProcessing["Order Processing"]
    OrderProcessing -->|"Creates"| ExchangeOrder["Exchange Order Object"]
    
    ExchangeOrder -->|"Store in"| OrderBag["Order Bag"]
    
    WebSocketEvents["WebSocket Events"] -->|"Update"| OrderUpdateHandling["Order Update Handling"]
    OrderUpdateHandling -->|"Updates"| OrderBag
    
    subgraph "Order Creation Flow"
        OrderBodyCreation
        OrderProcessing
        ExchangeOrder
    end
    
    subgraph "Order State Management"
        OrderBag
        OrderUpdateHandling
    end
```

Sources:
- [src/exchange/binance.js:214-248](src/exchange/binance.js:214-248)
- [src/exchange/binance.js:250-377](src/exchange/binance.js:250-377)
- [src/exchange/binance.js:384-398](src/exchange/binance.js:384-398)

## Position Tracking

Each exchange has a different approach to position tracking:

1. **Binance Spot/Margin**:
   - Positions are derived from account balances
   - Entry prices calculated from trade history
   - Profit calculation using current ticker price

2. **Bybit and BitMEX**:
   - Native position tracking from exchange
   - WebSocket events for position updates
   - Regular REST API synchronization as fallback

3. **Bitfinex**:
   - Direct position subscription via WebSocket
   - Position events for creation, update, and close
   - Profit calculation on each ticker update

4. **Coinbase Pro**:
   - Synthesized from account balances
   - Entry price calculated from fill history
   - Periodic synchronization with REST API

Sources:
- [src/exchange/binance.js:430-516](src/exchange/binance.js:430-516)
- [src/exchange/bybit.js:358-391](src/exchange/bybit.js:358-391)
- [src/exchange/bitfinex.js:190-210](src/exchange/bitfinex.js:190-210)

## Rate Limiting and Queue Management

To prevent rate limit issues, the bot implements queue systems for API requests:

```javascript
// Queue implementation
constructor() {
  this.queue = new Queue({
    concurrent: 1,
    interval: 1120, // every seconds; include some random ms
    start: true
  });

  this.queue2 = new Queue({
    concurrent: 2,
    interval: 1120,
    start: true
  });

  this.queue3 = new Queue({
    concurrent: 2,
    interval: 1180,
    start: true
  });
}
```

Different exchange implementations use these queues for different purposes:
- Candlestick imports
- Order updates
- Position synchronization
- Balance updates

Sources:
- [src/utils/queue.js:3-35](src/utils/queue.js:3-35)
- [src/exchange/binance.js:100-121](src/exchange/binance.js:100-121)
- [src/exchange/bybit.js:102-122](src/exchange/bybit.js:102-122)

## Adding a New Exchange

To add a new exchange, you need to create a class that implements all the required methods of the exchange interface. The minimum requirements include:

1. **Core Exchange Methods**:
   - `getName()`: Return exchange identifier
   - `start(config, symbols)`: Initialize exchange connection
   - `order(order)`: Place a new order
   - `cancelOrder(id)`: Cancel an existing order
   - `getOrders()`: Get all open orders
   - `getPositions()`: Get all open positions

2. **Price and Amount Calculation**:
   - `calculatePrice(price, symbol)`: Adjust price to exchange tick size
   - `calculateAmount(amount, symbol)`: Adjust amount to exchange lot size

3. **Order Type Conversion**:
   - Convert internal order types to exchange-specific formats
   - Map exchange order status to internal representation

4. **WebSocket Management**:
   - Establish and maintain WebSocket connections
   - Process ticker, trade, and order events

5. **Position and Balance Tracking**:
   - Maintain internal position and balance state
   - Synchronize with exchange periodically

The key to a successful exchange integration is proper order and position state management, as well as reliable event processing from WebSockets with REST API fallbacks.

Sources:
- [src/exchange/binance.js:15-748](src/exchange/binance.js:15-748)
- [src/exchange/bybit.js:19-1162](src/exchange/bybit.js:19-1162)
- [src/exchange/bitfinex.js:16-603](src/exchange/bitfinex.js:16-603)

---

# Page: Binance Integration

# Binance Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dict/exchange_position.js](src/dict/exchange_position.js)
- [src/dict/position.js](src/dict/position.js)
- [src/exchange/binance.js](src/exchange/binance.js)
- [src/exchange/binance_futures.js](src/exchange/binance_futures.js)
- [src/exchange/binance_margin.js](src/exchange/binance_margin.js)
- [src/modules/backfill.js](src/modules/backfill.js)
- [src/utils/queue.js](src/utils/queue.js)
- [src/utils/throttler.js](src/utils/throttler.js)
- [test/exchange/binance.test.js](test/exchange/binance.test.js)
- [test/exchange/binance/account-info.json](test/exchange/binance/account-info.json)
- [test/exchange/binance/orders.json](test/exchange/binance/orders.json)
- [test/exchange/binance_futures.test.js](test/exchange/binance_futures.test.js)
- [test/exchange/binance_futures/positions.json](test/exchange/binance_futures/positions.json)
- [test/exchange/binance_futures/websocket_position_close.json](test/exchange/binance_futures/websocket_position_close.json)
- [test/exchange/binance_futures/websocket_position_open.json](test/exchange/binance_futures/websocket_position_open.json)

</details>



This document details the integration with Binance cryptocurrency exchange in the crypto-trading-bot system. The bot supports three types of Binance trading: Spot, Margin, and Futures, each implemented through different classes. This page focuses on the implementation details, data flow, and key components of these integrations.

For information about other exchange integrations, see [BitMEX Integration](#4.2) or [Bybit Integration](#4.3).

## 1. Overview

The Binance integration consists of three implementation classes:

1. `Binance` - Spot trading (standard buying/selling of cryptocurrencies)
2. `BinanceMargin` - Margin trading (trading with borrowed funds)
3. `BinanceFutures` - Futures trading (trading on leveraged contracts)

Each implementation uses both REST API and WebSocket connections to interact with Binance's servers for market data, order management, and account information.

```mermaid
classDiagram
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
        -eventEmitter
        +order(order)
        +syncOrders()
        +syncBalances()
    }
    
    class BinanceFutures {
        -client
        -tickers
        -positions
        -orders
        -eventEmitter
        +order(order)
        +syncPositionViaRestApi()
    }
    
    ExchangeInterface <|-- Binance
    ExchangeInterface <|-- BinanceMargin
    ExchangeInterface <|-- BinanceFutures
```

Sources: [src/exchange/binance.js](), [src/exchange/binance_margin.js](), [src/exchange/binance_futures.js]()

## 2. Initialization and Authentication

All Binance exchange classes follow a similar initialization pattern but with implementation differences based on the specific trading type.

### 2.1 Authentication Configuration

To enable trading functionality, API credentials must be provided in the configuration. Without credentials, the bot operates in read-only mode.

```mermaid
flowchart TD
    subgraph "Exchange Initialization"
        Start["start(config, symbols)"] --> HasKeys{"API keys provided?"}
        HasKeys -->|Yes| TradingMode["Initialize trading mode"]
        HasKeys -->|No| ReadOnly["Log: Starting as anonymous\nNo trading possible"]
        
        TradingMode --> InitUserWS["Initialize user WebSockets"]
        TradingMode --> ScheduleSync["Schedule periodic syncs:\n- Balances\n- Orders\n- Trade history\n- Pair info"]
        
        ReadOnly --> Subscribe["Subscribe to market data"]
        InitUserWS --> Subscribe
        ScheduleSync --> Subscribe
        
        Subscribe --> Backfill["Backfill historical candles"]
        Backfill --> LiveData["Setup live data streams"]
    end
```

Sources: [src/exchange/binance.js:32-147](), [src/exchange/binance_margin.js:36-158](), [src/exchange/binance_futures.js:81-163]()

## 3. Data Flow Architecture

The Binance integration manages multiple data flows for market data, order status, and account information.

```mermaid
flowchart TD
    subgraph "Data Sources"
        WS["WebSocket Streams"] --> MarketData["Market Data\n(Tickers, Candles)"]
        WS --> AccountUpdates["Account Updates\n(Orders, Balances)"]
        REST["REST API"] --> HistoricalData["Historical Data\n(Candles, Orders)"]
        REST --> AccountSync["Account Synchronization\n(Balances, Positions)"]
    end
    
    subgraph "Data Processing"
        MarketData --> TickerProcessing["Ticker Event Emission"]
        MarketData --> CandleProcessing["Candle Import"]
        AccountUpdates --> OrderProcessing["Order Processing"]
        AccountUpdates --> BalanceProcessing["Balance Processing"]
        HistoricalData --> BackfillProcess["Candle Backfilling"]
        AccountSync --> SyncProcess["Periodic Synchronization"]
    end
    
    subgraph "Bot Integration"
        TickerProcessing --> EventEmitter["Event Emitter"]
        CandleProcessing --> CandleImporter["Candle Importer"]
        OrderProcessing --> OrderBag["Order Bag"]
        BalanceProcessing --> PositionTracking["Position Tracking"]
        BackfillProcess --> CandleImporter
        SyncProcess --> PositionTracking
        SyncProcess --> OrderBag
    end
```

Sources: [src/exchange/binance.js:89-147](), [src/exchange/binance_futures.js:373-470]()

## 4. Binance Spot Trading

The `Binance` class implements spot trading functionality with the standard Binance API.

### 4.1 WebSocket Management

The Binance integration uses WebSockets for real-time data. For spot trading, these include:

1. User data stream - for order updates and balance changes
2. Market ticker streams - for price updates
3. Candle streams - for real-time candlestick data

```mermaid
sequenceDiagram
    participant Bot
    participant Binance
    participant BinanceAPI
    
    Bot->>Binance: start(config, symbols)
    
    alt Has API Keys
        Binance->>BinanceAPI: Connect to user WebSocket
        BinanceAPI-->>Binance: Account updates
    end
    
    loop For each symbol
        Binance->>BinanceAPI: Subscribe to ticker WebSocket
        BinanceAPI-->>Binance: Ticker updates
        Binance->>Bot: Emit ticker events
        
        loop For each timeframe
            Binance->>BinanceAPI: Subscribe to candle WebSocket
            BinanceAPI-->>Binance: Candle updates
            Binance->>Bot: Import candles
        end
    end
```

Sources: [src/exchange/binance.js:85-147]()

### 4.2 Order Management

The Binance spot implementation handles order creation, cancellation, and tracking.

```mermaid
flowchart TD
    subgraph "Order Lifecycle"
        CreateOrder["order(order)"] --> CreateBody["Create order body\nBinance.createOrderBody()"]
        CreateBody --> CallAPI["Call Binance API"]
        CallAPI --> Success{"Success?"}
        Success -->|Yes| ProcessResp["Process response\nBinance.createOrders()"]
        ProcessResp --> TriggerOrder["Add to order tracking\norderbag.triggerOrder()"]
        Success -->|No| ErrorCheck{"Insufficient\nbalance?"}
        ErrorCheck -->|Yes| Rejected["Return rejected order"]
        ErrorCheck -->|No| ReturnUndef["Return undefined"]
        
        CancelOrder["cancelOrder(id)"] --> FindOrder["Find order by ID"]
        FindOrder --> OrderExists{"Order exists?"}
        OrderExists -->|Yes| CallCancel["Call cancel API"]
        OrderExists -->|No| ReturnUndefCancel["Return undefined"]
        CallCancel --> CancelSuccess{"Success?"}
        CancelSuccess -->|Yes| RemoveOrder["Remove from order bag"]
        CancelSuccess -->|No| CheckError{"Unknown order?"}
        CheckError -->|Yes| ForceRemove["Force remove from bag"]
        CheckError -->|No| ReturnUndefError["Return undefined"]
        RemoveOrder --> ReturnCanceled["Return canceled order"]
        ForceRemove --> ReturnCanceled
    end
```

Sources: [src/exchange/binance.js:152-202](), [src/exchange/binance.js:209-238]()

### 4.3 Position Tracking

Since Binance spot doesn't have native position tracking, the bot simulates positions based on account balances and trade history.

```mermaid
flowchart TD
    subgraph "Position Simulation"
        GetPos["getPositions()"] --> GetCap["Get allowed trading symbols\nwith capital"]
        GetCap --> GetBal["Get balances"]
        GetBal --> IterBal["Iterate through balances"]
        IterBal --> CheckSig{"Balance significant?"}
        CheckSig -->|Yes| FindPair["Find matching pairs"]
        CheckSig -->|No| NextBalance["Next balance"]
        FindPair --> PairMatch{"Match found?"}
        PairMatch -->|Yes| CheckTrades["Check trade history\nfor entry price"]
        PairMatch -->|No| NextBalance
        CheckTrades --> CalcProfit["Calculate profit\nbased on entry and current price"]
        CalcProfit --> CreatePos["Create Position object"]
        CreatePos --> AddPos["Add to positions list"]
        NextBalance --> MoreBal{"More balances?"}
        AddPos --> MoreBal
        MoreBal -->|Yes| IterBal
        MoreBal -->|No| ReturnPos["Return positions"]
    end
```

Sources: [src/exchange/binance.js:430-513]()

## 5. Binance Margin Trading

The `BinanceMargin` class extends the functionality of the spot implementation with margin trading capabilities.

### 5.1 Key Differences from Spot Trading

The main differences in the margin implementation include:

1. Uses marginOrder API endpoint instead of standard order endpoints
2. Sets sideEffectType parameter to handle borrowing and repayment
3. Processes marginAccountInfo instead of accountInfo for balances

```mermaid
flowchart TD
    subgraph "Margin Order Creation"
        Order["order(order)"] --> OrderBody["Create order body"]
        OrderBody --> CheckPos["Check for existing position"]
        CheckPos --> PosExists{"Position exists?"}
        PosExists -->|No| Borrow["Set sideEffectType = MARGIN_BUY"]
        PosExists -->|Yes| SameDir{"Same direction\nas position?"}
        SameDir -->|Yes| BorrowMore["Set sideEffectType = MARGIN_BUY"]
        SameDir -->|No| Repay["Set sideEffectType = AUTO_REPAY"]
        Borrow --> CallAPI["Call marginOrder API"]
        BorrowMore --> CallAPI
        Repay --> CallAPI
        CallAPI --> ProcResp["Process response"]
    end
```

Sources: [src/exchange/binance_margin.js:161-207]()

### 5.2 Balance and Position Handling

Margin balances require special processing to determine actual positions:

```mermaid
flowchart TD
    subgraph "Margin Position Tracking"
        SyncBal["syncBalances()"] --> CallAPI["Call marginAccountInfo API"]
        CallAPI --> Success{"Success?"}
        Success -->|Yes| ProcessBal["Process userAssets"]
        Success -->|No| LogError["Log error and return"]
        ProcessBal --> FilterBal["Filter non-zero assets\nExclude stablecoins"]
        FilterBal --> ParseBal["Parse balance values"]
        ParseBal --> StoreBal["Store in balances array"]
        
        GetPos["getPositions()"] --> SimPos["Simulate positions\n(similar to spot)"]
        SimPos --> ReturnPos["Return positions"]
    end
```

Sources: [src/exchange/binance_margin.js:468-486](), [src/exchange/binance_margin.js:615-626]()

## 6. Binance Futures Trading

The `BinanceFutures` class provides integration with Binance's futures trading platform, which differs significantly from spot and margin.

### 6.1 Architecture and Dependencies

Binance Futures uses CCXT (CryptoCurrency eXchange Trading) library as an additional layer for API interactions:

```mermaid
classDiagram
    class BinanceFutures {
        -ccxtClient
        -ccxtExchangeOrder
        -positions
        -orders
        -tickers
        -eventEmitter
        +start(config, symbols)
        +order(order)
        +syncPositionViaRestApi()
        +accountUpdate(message)
        +initUserWebsocket()
        +initPublicWebsocket(symbols)
    }
    
    class CcxtExchangeOrder {
        -ccxtClient
        -symbols
        -logger
        -orders
        +createOrder(order)
        +cancelOrder(id)
        +updateOrder(id, order)
        +syncOrders()
    }
    
    BinanceFutures --> CcxtExchangeOrder : uses
```

Sources: [src/exchange/binance_futures.js:15-96](), [src/exchange/binance_futures.js:565-602]()

### 6.2 WebSocket Management

The futures implementation uses separate WebSocket connections for public and user data:

```mermaid
flowchart TD
    subgraph "Futures WebSocket Management"
        InitPublic["initPublicWebsocket(symbols)"] --> CollectSubs["Collect all subscriptions:\n- Tickers\n- Candles"]
        CollectSubs --> ChunkSubs["Split into chunks of 180\n(Binance limit)"]
        ChunkSubs --> ForEach["For each chunk"]
        ForEach --> CreateWS["Create WebSocket connection"]
        CreateWS --> BatchSend["Send subscription requests\nin batches (rate limit)"]
        
        InitUser["initUserWebsocket()"] --> GetKey["Get listenKey from API"]
        GetKey --> CreateUserWS["Create user WebSocket connection"]
        CreateUserWS --> SetupHandlers["Setup message handlers"]
        SetupHandlers --> SetupHeartbeat["Setup 10-minute heartbeat\nto keep connection alive"]
    end
```

Sources: [src/exchange/binance_futures.js:373-387](), [src/exchange/binance_futures.js:396-490](), [src/exchange/binance_futures.js:493-563]()

### 6.3 Native Position Management

Unlike spot and margin trading, Binance Futures has native position tracking:

```mermaid
flowchart TD
    subgraph "Futures Position Management"
        SyncPos["syncPositionViaRestApi()"] --> CallAPI["Call fapiPrivateGetPositionRisk API"]
        CallAPI --> Success{"Success?"}
        Success -->|Yes| Filter["Filter positions with entry price > 0"]
        Success -->|No| LogError["Log error and return"]
        Filter --> CreatePos["Create Position objects"]
        CreatePos --> UpdatePos["Update positions map"]
        
        WSUpdate["accountUpdate(message)"] --> HasPos{"Contains position data?"}
        HasPos -->|Yes| ForEach["For each position"]
        HasPos -->|No| Return["Return"]
        ForEach --> CheckAmt{"Position amount = 0?"}
        CheckAmt -->|Yes| RemovePos["Remove position"]
        CheckAmt -->|No| CheckNew{"New position?"}
        CheckNew -->|Yes| AddPos["Add new position"]
        CheckNew -->|No| UpdatePos2["Update existing position"]
    end
```

Sources: [src/exchange/binance_futures.js:354-367](), [src/exchange/binance_futures.js:306-347]()

## 7. Common Components and Data Types

All Binance implementations use common data types and helper classes.

### 7.1 Order Manipulation

The classes share similar methods for order creation and processing:

```mermaid
flowchart TD
    subgraph "Order Processing"
        CreateBody["createOrderBody(order)"] --> Validate["Validate order properties"]
        Validate --> SetBase["Set base order properties:\n- symbol\n- side\n- quantity"]
        SetBase --> CheckType{"Order type?"}
        CheckType -->|Limit| SetPrice["Set price"]
        CheckType -->|Stop| SetStop["Set stopPrice"]
        CheckType -->|Market| NoPrice["No price needed"]
        SetPrice --> CreateObj["Return order object"]
        SetStop --> CreateObj
        NoPrice --> CreateObj
        
        CreateOrders["createOrders(apiOrder)"] --> ParseStatus["Parse order status"]
        ParseStatus --> ParseType["Parse order type"]
        ParseType --> CalcAmount["Calculate remaining amount"]
        CalcAmount --> Extract["Extract other properties"]
        Extract --> Return["Return ExchangeOrder object"]
    end
```

Sources: [src/exchange/binance.js:214-247](), [src/exchange/binance.js:250-377]()

### 7.2 Position Representation

The `Position` class is used to represent trading positions across all implementations:

```mermaid
classDiagram
    class Position {
        +symbol
        +side
        +amount
        +profit
        +updatedAt
        +entry
        +createdAt
        +raw
        +getSide()
        +isShort()
        +isLong()
        +getAmount()
        +getSymbol()
        +getProfit()
        +getEntry()
        +static create()
        +static createProfitUpdate()
    }
    
    class ExchangePosition {
        -exchange
        -position
        +getKey()
        +getExchange()
        +getPosition()
        +getSymbol()
    }
    
    ExchangePosition --> Position : contains
```

Sources: [src/dict/position.js](), [src/dict/exchange_position.js]()

## 8. Rate Limiting and Error Handling

The implementations include mechanisms to handle Binance's rate limits and potential errors.

### 8.1 Throttling

Rate limiting is handled using a Throttler class:

```mermaid
flowchart TD
    subgraph "Throttling Mechanism"
        AddTask["throttler.addTask(key, func, timeout)"] --> Check{"Task exists?"}
        Check -->|Yes| Log["Log and return"]
        Check -->|No| Schedule["Schedule task with timeout"]
        Schedule --> Execute["Execute task"]
        Execute --> Error{"Error?"}
        Error -->|Yes| LogError["Log error"]
        Error -->|No| Complete["Task complete"]
    end
```

Sources: [src/utils/throttler.js](), [src/exchange/binance.js:550-577](), [src/exchange/binance_futures.js:102-116]()

### 8.2 Queue Management

Tasks that need to be executed in sequence or with specific rates are managed through queue objects:

```mermaid
flowchart TD
    subgraph "Queue Management"
        Queue1["queue.add(promise)"] --> Execute1["Execute in main queue\n(1 concurrent, 1.12s interval)"]
        Queue2["queue.addQueue2(promise)"] --> Execute2["Execute in queue2\n(2 concurrent, 1.12s interval)"]
        Queue3["queue.addQueue3(promise)"] --> Execute3["Execute in queue3\n(2 concurrent, 1.18s interval)"]
    end
```

Sources: [src/utils/queue.js](), [src/exchange/binance.js:112-120](), [src/exchange/binance_margin.js:578-585](), [src/exchange/binance_futures.js:708-714]()

## 9. Websocket Reconnection

All implementations include WebSocket reconnection logic to handle disconnections:

```mermaid
flowchart TD
    subgraph "WebSocket Reconnection"
        OnClose["ws.onclose event"] --> LogError["Log disconnection error"]
        LogError --> ClearTimeouts["Clear subscription timeouts"]
        ClearTimeouts --> Wait["Wait 30 seconds"]
        Wait --> Reconnect["Call init function again"]
    end
```

Sources: [src/exchange/binance_futures.js:472-490](), [src/exchange/binance_futures.js:552-560]()

## Conclusion

The Binance integration in the crypto-trading-bot provides a comprehensive implementation for interacting with all Binance trading platforms: Spot, Margin, and Futures. Each implementation handles the specific requirements of its respective platform while sharing common patterns and data structures.

The integration uses both WebSocket connections for real-time data and REST API calls for less time-sensitive operations, with careful attention to rate limiting and error handling to ensure reliable operation.

---

# Page: BitMEX Integration

# BitMEX Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/exchange/bitmex.test.js](test/exchange/bitmex.test.js)

</details>



This document details the BitMEX exchange integration within the crypto-trading-bot system. It covers how the bot interacts with BitMEX's API, manages orders and positions, handles specific BitMEX trading features, and processes market data. For general information about exchange integrations, see [Exchange Integrations](#4).

## 1. Overview

The BitMEX integration allows the trading bot to interact with BitMEX's API for cryptocurrency derivatives trading. It provides functionality for position management, order creation/modification, market data access, and handling BitMEX-specific trading features.

**Key Features:**
- Support for all BitMEX order types (market, limit, stop)
- Automatic position tracking and management
- Real-time order status updates
- Error handling with retry mechanisms
- Price and amount calculation with correct precision

Sources: [test/exchange/bitmex.test.js:1-10]()

## 2. Architecture

### 2.1 BitMEX Exchange Integration within System

The BitMEX integration is implemented via the `Bitmex` class, which implements the `ExchangeInterface`. It integrates with the broader exchange management system as shown below:

```mermaid
classDiagram
    class ExchangeManager {
        +getExchangeInstance(name)
        +getPositions()
        +getOrders()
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
    
    class Bitmex {
        -positions
        -orders
        -tickers
        -apiKey
        -apiSecret
        -retryOverloadMs
        +createOrderBody(order)
        +fullPositionsUpdate(positions)
        +deltaPositionsUpdate(positions)
        +calculatePrice(price, symbol)
        +syncOrdersViaRestApi()
        +syncPositionViaRestApi()
        +getPositionForSymbol(symbol)
        +getOrdersForSymbol(symbol)
        +cancelAll(symbol)
    }
    
    ExchangeManager --> ExchangeInterface : uses
    ExchangeInterface <|.. Bitmex : implements
```

Sources: [test/exchange/bitmex.test.js:3-4]()

### 2.2 Data Flow in BitMEX Integration

The following diagram illustrates how data flows through the BitMEX integration:

```mermaid
flowchart TD
    subgraph "BitMEX Exchange"
        API["BitMEX API"]
        WSData["WebSocket Data"]
        RESTData["REST API Data"]
    end

    subgraph "Bitmex Class"
        WSHandler["WebSocket Handler"]
        OrderHandler["Order Handler"]
        PositionHandler["Position Handler"]
        DataTransformer["Data Transformer"]
        ErrorHandler["Error & Retry Handler"]
    end

    subgraph "Trading Bot Core"
        StrategyManager["Strategy Manager"]
        OrderExecutor["Order Executor"]
        PositionManager["Position Manager"]
    end

    WSData --> WSHandler
    RESTData --> OrderHandler
    RESTData --> PositionHandler
    
    WSHandler --> DataTransformer
    OrderHandler --> DataTransformer
    PositionHandler --> DataTransformer
    
    DataTransformer --> |"Orders"| OrderHandler
    DataTransformer --> |"Positions"| PositionHandler
    
    ErrorHandler -.-> OrderHandler
    ErrorHandler -.-> PositionHandler
    
    OrderExecutor --> |"Create/Update/Cancel Orders"| OrderHandler
    OrderHandler --> |"Order Status"| OrderExecutor
    
    PositionManager --> |"Position Queries"| PositionHandler
    PositionHandler --> |"Position Updates"| PositionManager
    
    OrderHandler --> API
    PositionHandler --> API
```

Sources: [test/exchange/bitmex.test.js:7-40](), [test/exchange/bitmex.test.js:138-169]()

## 3. Order Management

### 3.1 Order Types and Creation

The BitMEX integration supports several order types:

| Order Type | Description | BitMEX-specific Parameters |
|------------|-------------|----------------------------|
| Market     | Executed immediately at market price | `ordType: "Market"` |
| Limit      | Executed at specified price or better | `ordType: "Limit"`, `price: <value>` |
| Stop       | Triggered when price reaches stopPx | `ordType: "Stop"`, `stopPx: <value>` |
| Post-Only  | Limit order that only provides liquidity | `execInst: "ParticipateDoNotInitiate"` |
| Close      | Close position | `execInst: "Close"` |

The `createOrderBody` method transforms the bot's internal order representation into BitMEX's API format:

```mermaid
flowchart LR
    subgraph "Bot Order Creation"
        BotOrder["Order Object\n(internal format)"]
    end
    
    subgraph "Bitmex Class"
        Transform["createOrderBody(order)"]
    end
    
    subgraph "BitMEX API Format"
        BitmexOrder["BitMEX Order\n(API format)"]
    end
    
    BotOrder --> Transform
    Transform --> BitmexOrder
```

Sources: [test/exchange/bitmex.test.js:67-136]()

### 3.2 Order Lifecycle

Orders in the BitMEX integration follow this lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Creating
    Creating --> Open: API Success
    Creating --> Failed: API Error
    Failed --> Creating: Retry
    Open --> Canceled: cancelOrder()
    Open --> Updated: updateOrder()
    Open --> Filled: Exchange Match
    Updated --> Filled: Exchange Match
    Updated --> Canceled: cancelOrder()
    Filled --> [*]
    Canceled --> [*]
```

The BitMEX integration tracks orders internally and updates their status based on WebSocket messages or REST API calls.

Sources: [test/exchange/bitmex.test.js:19-40](), [test/exchange/bitmex.test.js:202-245]()

## 4. Position Management

### 4.1 Position Tracking

The BitMEX integration maintains a local cache of positions and provides methods to query and update them:

```mermaid
flowchart TD
    subgraph "Position Sources"
        WS["WebSocket Updates"]
        REST["REST API"]
    end
    
    subgraph "Position Management"
        PosCache["Positions Cache"]
        FullUpdate["fullPositionsUpdate(positions)"]
        DeltaUpdate["deltaPositionsUpdate(positions)"]
        SyncREST["syncPositionViaRestApi()"]
    end
    
    subgraph "Position Access"
        GetPos["getPositions()"]
        GetSymbol["getPositionForSymbol(symbol)"]
    end
    
    WS --> FullUpdate
    WS --> DeltaUpdate
    REST --> SyncREST
    
    FullUpdate --> PosCache
    DeltaUpdate --> PosCache
    SyncREST --> PosCache
    
    PosCache --> GetPos
    PosCache --> GetSymbol
```

The position tracking system filters positions to only include those that are open (`isOpen: true`).

Sources: [test/exchange/bitmex.test.js:138-200](), [test/exchange/bitmex.test.js:551-586]()

### 4.2 Position Data Structure

The BitMEX integration transforms BitMEX position data into a standardized format:

| BitMEX Position Field | Bot Position Field | Description |
|-----------------------|-------------------|-------------|
| symbol | symbol | Trading pair symbol |
| currentQty | amount | Position size (positive for long, negative for short) |
| isOpen | (filtered) | Whether position is open |
| currentTimestamp | createdAt | Position creation timestamp |
| unrealisedRoePcnt | profit | Unrealized profit/loss percentage |
| avgEntryPrice | entry | Average entry price |

Sources: [test/exchange/bitmex.test.js:7-17]()

## 5. Error Handling and Retries

The BitMEX integration includes robust error handling for API issues:

```mermaid
flowchart LR
    Request["API Request"]
    Error["Error Detection"]
    Overload{"System\nOverloaded?"}
    Retry["Retry Mechanism"]
    Failure["Failure Handling"]
    Success["Success Handling"]
    
    Request --> Error
    Error --> Overload
    Overload -->|"Yes"| Retry
    Overload -->|"No"| Failure
    Retry --> Request
    Request --> Success
```

Key error handling features:
- Detection of system overload responses
- Automatic retry with configurable delay (`retryOverloadMs`)
- Status code 503 handling
- Logging of API errors

Sources: [test/exchange/bitmex.test.js:248-308]()

## 6. Price and Amount Calculation

BitMEX requires prices and amounts to conform to the instrument's tick size and lot size. The `calculatePrice` and `calculateAmount` methods ensure that orders use valid values:

```mermaid
flowchart LR
    subgraph "Input Values"
        RawPrice["Raw Price"]
        RawAmount["Raw Amount"]
    end
    
    subgraph "Calculation Methods"
        CalcPrice["calculatePrice(price, symbol)"]
        CalcAmount["calculateAmount(amount, symbol)"]
    end
    
    subgraph "Instrument Settings"
        TickSize["tickSizes[symbol]"]
        LotSize["lotSizes[symbol]"]
    end
    
    subgraph "Output Values"
        ValidPrice["Valid BitMEX Price"]
        ValidAmount["Valid BitMEX Amount"]
    end
    
    RawPrice --> CalcPrice
    TickSize --> CalcPrice
    CalcPrice --> ValidPrice
    
    RawAmount --> CalcAmount
    LotSize --> CalcAmount
    CalcAmount --> ValidAmount
```

Sources: [test/exchange/bitmex.test.js:49-65]()

## 7. Configuration

To configure the BitMEX integration, you'll need to set up API credentials in the bot's configuration:

```javascript
{
  "exchanges": {
    "bitmex": {
      "key": "YOUR_API_KEY",
      "secret": "YOUR_API_SECRET",
      "retryOverloadMs": 1000,
      "name": "bitmex"
    }
  }
}
```

Key configuration parameters:
- `key`: Your BitMEX API key
- `secret`: Your BitMEX API secret
- `retryOverloadMs`: Delay between retries when system is overloaded (milliseconds)

Sources: [test/exchange/bitmex.test.js:219-221](), [test/exchange/bitmex.test.js:267-269]()

## 8. Special BitMEX Features

### 8.1 Order Text

All orders sent to BitMEX include a text signature:
```
"Powered by your awesome crypto-bot watchdog"
```

This helps identify orders created by the bot in the BitMEX interface.

Sources: [test/exchange/bitmex.test.js:72-79]()

### 8.2 Order ClOrdID

The BitMEX integration automatically generates a unique client order ID (clOrdID) for each order, which can be used for order tracking and updating.

Sources: [test/exchange/bitmex.test.js:69](), [test/exchange/bitmex.test.js:426-427]()

---

# Page: Bybit Integration

# Bybit Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exchange/bybit.js](src/exchange/bybit.js)
- [src/utils/common_util.js](src/utils/common_util.js)
- [test/exchange/bybit.test.js](test/exchange/bybit.test.js)
- [test/exchange/bybit/ws-orders.json](test/exchange/bybit/ws-orders.json)

</details>



This document details the integration between the crypto trading bot and the Bybit cryptocurrency exchange. It covers how the bot connects to Bybit's API to receive market data, execute trades, and manage positions. The implementation resides in the `src/exchange/bybit.js` file, which provides the core functionality for interacting with Bybit.

For information about other supported exchanges, see [Binance Integration](#4.1) and [BitMEX Integration](#4.2).

## Architecture

The Bybit integration follows the exchange interface pattern used throughout the crypto trading bot. The main class handles WebSocket connections for real-time data and REST API requests for order execution and account management.

### Bybit Class Structure

```mermaid
classDiagram
    class Bybit {
        -apiKey: String
        -apiSecret: String
        -positions: Object
        -orders: Object
        -tickers: Object
        -symbols: Array
        -intervals: Array
        -tickSizes: Object
        -lotSizes: Object
        +start(config, symbols)
        +getOrders()
        +getPositions()
        +order(order)
        +cancelOrder(id)
        +updateOrder(id, order)
        +calculatePrice(price, symbol)
        +calculateAmount(amount, symbol)
        +syncPositionViaRestApi()
        +syncOrdersViaRestApi(symbols)
        +updateLeverage(symbol)
    }
```

Sources: [src/exchange/bybit.js:19-1199]()

### Data Flow

```mermaid
sequenceDiagram
    participant Bot as "Trading Bot"
    participant Bybit as "Bybit Class"
    participant WS as "WebSocket"
    participant REST as "REST API"
    participant Exchange as "Bybit Exchange"
    
    Bot->>Bybit: start(config, symbols)
    Bybit->>REST: GET /v2/public/symbols
    REST->>Exchange: Request symbol data
    Exchange-->>REST: Symbol data
    REST-->>Bybit: Process tick and lot sizes
    
    Bybit->>WS: new WebSocket('wss://stream.bybit.com/realtime')
    WS->>Exchange: Connect WebSocket
    
    alt API Credentials Provided
        Bybit->>WS: Authentication (op: auth)
        WS->>Exchange: Auth credentials
        Exchange-->>WS: Auth successful
        Bybit->>WS: Subscribe to order and position updates
    end
    
    Bybit->>WS: Subscribe to market data
    
    loop Real-time Data Processing
        Exchange-->>WS: Market data, orders, positions
        WS-->>Bybit: Process events
        Bybit->>Bot: Emit ticker events
    end
    
    loop Every 60 seconds (fallback)
        Bybit->>REST: Sync orders and positions
    end
```

Sources: [src/exchange/bybit.js:40-245]()

## Configuration

### API Authentication

To enable trading functionality, you must provide Bybit API credentials in the configuration:

```json
{
  "exchanges": {
    "bybit": {
      "key": "YOUR_API_KEY",
      "secret": "YOUR_API_SECRET"
    }
  }
}
```

Without these credentials, the bot operates in read-only mode, accessing only public market data.

Sources: [src/exchange/bybit.js:90-125]()

### Symbol Configuration

Each trading symbol requires specific configuration:

```json
{
  "symbols": [
    {
      "exchange": "bybit",
      "symbol": "BTCUSD",
      "periods": ["1m", "15m", "1h"],
      "extra": {
        "bybit_leverage": 5
      }
    }
  ]
}
```

The `bybit_leverage` parameter in the `extra` section specifies the leverage (1-100) for that symbol. If not specified, it defaults to 5.

Sources: [src/exchange/bybit.js:608-617]()

## WebSocket Connection

The Bybit integration establishes a WebSocket connection to receive real-time data:

```mermaid
graph TD
    subgraph "WebSocket Initialization"
        connect["Connect to wss://stream.bybit.com/realtime"]
        onOpen["ws.onopen: Subscribe to channels"]
        onMessage["ws.onmessage: Process incoming data"]
        onClose["ws.onclose: Reconnect on failure"]
    end
    
    subgraph "Subscription Channels"
        kline["klineV2.{period}.{symbol}: Candlestick data"]
        instrument["instrument_info.100ms.{symbol}: Ticker data"]
        orderChannel["order: Order updates"]
        stopOrder["stop_order: Stop order updates"]
        positionChannel["position: Position updates"]
        execution["execution: Trade executions"]
    end
    
    connect --> onOpen
    onOpen --> kline
    onOpen --> instrument
    
    onOpen --> auth{"API credentials provided?"}
    auth -->|"Yes"| orderChannel
    auth -->|"Yes"| stopOrder
    auth -->|"Yes"| positionChannel
    auth -->|"Yes"| execution
    
    onMessage --> dataType{"Event type?"}
    dataType -->|"kline data"| candleProcess["Process candle data"]
    dataType -->|"instrument_info"| tickerProcess["Process ticker data"]
    dataType -->|"order/stop_order"| orderProcess["Process order updates"]
    dataType -->|"position"| positionProcess["Process position updates"]
    
    onClose --> reconnect["Reconnect after delay"]
    reconnect -.-> connect
```

Sources: [src/exchange/bybit.js:74-230]()

## Order Management

### Supported Order Types

The Bybit integration supports these order types:

| Order Type | Description | Internal Type | Bybit API Type |
|------------|-------------|--------------|----------------|
| Limit | Order with specified price | `limit` | `Limit` |
| Market | Order at market price | `market` | `Market` |
| Stop | Stop market order | `stop` | `Stop` with `order_type: Market` |
| Stop-limit | Stop limit order | `stop_limit` | `Stop` with limit price |

Sources: [src/exchange/bybit.js:1130-1190](), [src/exchange/bybit.js:811-936]()

### Order Creation Process

```mermaid
graph TD
    order["order(order)"] --> createBody["createOrderBody(order)"]
    createBody --> addAuth["Add API key and timestamp"]
    addAuth --> isStop{"Is conditional order?"}
    
    isStop -->|"Yes"| stopOrder["Add base_price from ticker"]
    isStop -->|"No"| skipBase["Skip base_price"]
    
    stopOrder --> sign["Generate signature"]
    skipBase --> sign
    
    sign --> endpoint{"Order type?"}
    endpoint -->|"Conditional"| stopAPI["POST /v2/private/stop-order/create"]
    endpoint -->|"Regular"| orderAPI["POST /v2/private/order/create"]
    
    stopAPI --> leverage["updateLeverage(symbol)"]
    orderAPI --> leverage
    
    leverage --> execute["Execute API request"]
    execute --> processResponse["Process API response"]
    processResponse --> returnOrder["Return order object"]
```

Sources: [src/exchange/bybit.js:446-533]()

### Order Tracking

Orders are tracked in the `orders` object and updated through:

1. WebSocket events for real-time updates
2. Periodic REST API calls as a fallback mechanism

The `syncOrdersViaRestApi` method queries multiple endpoints to ensure all order types are captured.

Sources: [src/exchange/bybit.js:941-1077](), [src/exchange/bybit.js:329-336]()

## Position Management

Positions are tracked in the `positions` object and updated through WebSocket events and REST API calls.

```mermaid
graph TD
    wsUpdate["WebSocket position event"] --> createPos["createPositionsWithOpenStateOnly()"]
    createPos --> updateCache["Update positions cache"]
    
    syncRest["syncPositionViaRestApi()"] --> apiRequest["Request position data"]
    apiRequest --> process["Process with fullPositionsUpdate()"]
    
    getPos["getPositions()"] --> iterate["Iterate cached positions"]
    iterate --> hasTicker{"Has ticker data?"}
    hasTicker -->|"Yes"| calcProfit["Calculate profit based on current price"]
    hasTicker -->|"No"| skipProfit["Skip profit calculation"]
    calcProfit --> returnPos["Return position array"]
    skipProfit --> returnPos
```

Position profit is calculated dynamically based on current ticker prices:
- For long positions: `(bid/entry - 1) * 100`
- For short positions: `(entry/ask - 1) * 100`

Sources: [src/exchange/bybit.js:358-381](), [src/exchange/bybit.js:784-808](), [src/exchange/bybit.js:1082-1122]()

## Leverage Management

Bybit requires setting leverage for each symbol before trading. The `updateLeverage` method handles this:

```mermaid
graph TD
    update["updateLeverage(symbol)"] --> config["Get leverage from symbol config"]
    config --> validate["Validate leverage (1-100)"]
    validate --> needsUpdate{"Needs update?"}
    
    needsUpdate -->|"Yes"| request["Send update request"]
    needsUpdate -->|"No"| exit["Exit"]
    
    request --> success{"Request successful?"}
    success -->|"Yes"| updateCache["Mark as updated"]
    success -->|"No"| logError["Log error"]
```

The implementation will only update leverage if:
1. It hasn't been updated in the last 45 minutes
2. There are no open positions for the symbol

Sources: [src/exchange/bybit.js:608-677]()

## Price and Amount Formatting

The Bybit integration handles the exchange's tick size (minimum price movement) and lot size (minimum quantity) requirements:

```mermaid
graph TD
    calcPrice["calculatePrice(price, symbol)"] --> hasTickSize{"Has tick size?"}
    hasTickSize -->|"Yes"| round["Round to nearest tick size"]
    hasTickSize -->|"No"| returnUndef["Return undefined"]
    
    calcAmount["calculateAmount(amount, symbol)"] --> hasLotSize{"Has lot size?"}
    hasLotSize -->|"Yes"| roundLot["Round to nearest lot size"]
    hasLotSize -->|"No"| returnUndefAmt["Return undefined"]
```

These methods ensure that orders meet Bybit's requirements for price and quantity precision.

Sources: [src/exchange/bybit.js:400-406](), [src/exchange/bybit.js:434-440]()

## Data Parsing

The integration includes static methods for parsing raw API data:

| Method | Purpose |
|--------|---------|
| `createPositionsWithOpenStateOnly` | Converts position data to internal `Position` objects |
| `createOrders` | Converts order data to internal `ExchangeOrder` objects |

These methods handle the complexities of Bybit's API format, extracting relevant fields and normalizing data structures.

Sources: [src/exchange/bybit.js:784-808](), [src/exchange/bybit.js:811-936]()

## Error Handling and Resilience

The Bybit integration includes several mechanisms for handling errors and ensuring reliability:

1. WebSocket reconnection on disconnection (with 10-second delay)
2. Request retries for server errors
3. Fallback to REST API when WebSocket data might be incomplete
4. Validation of API responses

```mermaid
graph TD
    ws["WebSocket Connection"] --> disconnect{"Connection closed?"}
    disconnect -->|"Yes"| clearIntervals["Clear existing intervals"]
    clearIntervals --> setupReconnect["Set timeout for reconnection"]
    setupReconnect --> reconnect["Reconnect after 10 seconds"]
    
    wsData["WebSocket Data"] --> fallback["Set periodic REST fallbacks"]
    fallback --> syncOrders["Sync orders every 60s"]
    fallback --> syncPositions["Sync positions every 60s"]
```

Sources: [src/exchange/bybit.js:232-245](), [src/exchange/bybit.js:104-122]()

## Historical Data Loading

On startup, the integration loads historical candlestick data for each configured symbol and period:

```mermaid
graph TD
    start["start(config, symbols)"] --> iterateSymbols["Iterate configured symbols"]
    iterateSymbols --> iteratePeriods["Iterate configured periods"]
    iteratePeriods --> calculateFrom["Calculate from timestamp"]
    calculateFrom --> fetchCandles["Request historical candles"]
    fetchCandles --> processCandles["Convert to ExchangeCandlestick objects"]
    processCandles --> storeCandles["Store via candleImporter"]
```

This data is used for initial technical analysis and strategy execution.

Sources: [src/exchange/bybit.js:247-292]()

## Summary

The Bybit exchange integration provides a robust interface to Bybit's trading API, handling:

1. Real-time market data through WebSocket
2. Order creation and management
3. Position tracking and profit calculation
4. Leverage configuration
5. Historical data loading
6. Error handling and resilience

This module allows the trading bot to seamlessly interact with Bybit while maintaining compatibility with the overall system architecture.

---

# Page: Technical Analysis System

# Technical Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/strategy/dict/indicator_builder.js](src/modules/strategy/dict/indicator_builder.js)
- [src/modules/ta.js](src/modules/ta.js)
- [src/utils/indicators.js](src/utils/indicators.js)
- [src/utils/technical_analysis.js](src/utils/technical_analysis.js)
- [test/utils/fixtures/xbt-usd-5m.json](test/utils/fixtures/xbt-usd-5m.json)
- [test/utils/resample.test.js](test/utils/resample.test.js)
- [test/utils/technical_analysis.test.js](test/utils/technical_analysis.test.js)
- [test/utils/technical_analysis_validator.test.js](test/utils/technical_analysis_validator.test.js)

</details>



This page documents the technical analysis (TA) system used in the crypto trading bot. The system provides various indicators and analysis functions that form the foundation for trading strategies and decision-making processes. For more detailed information about specific indicators, see [Available Indicators](#5.1).

## Core Components and Architecture

The technical analysis system consists of several key components that work together to process candlestick data and calculate technical indicators.

### System Architecture

```mermaid
graph TD
    subgraph "Data Sources"
        ExchangeAPI["Exchange APIs"]
        CandleRepo["Candlestick Repository"]
        ExchangeAPI --> CandleRepo
    end
    
    subgraph "Technical Analysis System"
        TA["TechnicalAnalysis<br>technical_analysis.js"]
        Indicators["Indicators<br>indicators.js"]
        IndBuilder["IndicatorBuilder<br>indicator_builder.js"]
        TAValidator["TechnicalAnalysisValidator"]
        Resample["Resample<br>resample.js"]
        
        CandleRepo --> TAValidator
        CandleRepo --> Resample
        Resample --> TA
        TAValidator --> TA
        TA --> Indicators
        IndBuilder --> TA
    end
    
    subgraph "Consumers"
        StrategyManager["Strategy Manager"]
        TradingStrategies["Trading Strategies"]
        SignalSystem["Signal System"]
        
        TA --> StrategyManager
        StrategyManager --> TradingStrategies
        TradingStrategies --> SignalSystem
    end
```

Sources: 
- [src/utils/technical_analysis.js]()
- [src/utils/indicators.js]()
- [src/modules/strategy/dict/indicator_builder.js]()
- [src/utils/resample.js]()

### Component Description

1. **TechnicalAnalysis Utility**: Core component that provides methods for calculating technical indicators on candlestick data.
2. **Indicators Module**: Contains implementations of various technical indicators using multiple libraries (tulind, talib).
3. **IndicatorBuilder**: Helper class to build and configure indicators with specific parameters.
4. **TechnicalAnalysisValidator**: Validates candlestick data to ensure it's recent and complete.
5. **Resample Utility**: Allows resampling of candlestick data to different timeframes.

## Indicator Processing Flow

```mermaid
sequenceDiagram
    participant Exchange as "Exchange API"
    participant CandleRepo as "Candlestick Repository"
    participant Resample as "Resample Utility"
    participant TAValidator as "TA Validator"
    participant TA as "Technical Analysis"
    participant IndBuilder as "Indicator Builder"
    participant Strategy as "Trading Strategy"

    Exchange->>CandleRepo: Fetch raw candlestick data
    
    alt Timeframe Conversion Needed
        CandleRepo->>Resample: Convert timeframe
        Resample->>TA: Provide resampled candles
    else No Conversion Needed
        CandleRepo->>TA: Provide original candles
    end
    
    CandleRepo->>TAValidator: Validate data recency
    TAValidator-->>TA: Validation result
    
    IndBuilder->>TA: Define indicator configuration
    
    TA->>TA: createIndicatorsLookback()
    TA->>TA: Calculate indicators
    
    TA->>Strategy: Provide calculated indicators
    Strategy->>Strategy: Make trading decisions
```

Sources:
- [src/utils/technical_analysis.js:104-124]()
- [src/utils/technical_analysis_validator.test.js]()

## Key Functions and Methods

### TechnicalAnalysis Core Functions

1. **createIndicatorsLookback**: The main entry point for calculating multiple indicators

```javascript
createIndicatorsLookback(lookbacks, indicators)
```

2. **getPredefinedIndicators**: Calculates a standard set of technical indicators 

```javascript
getPredefinedIndicators(lookbacks)
```

3. **calculateReadyIndicators**: Processes indicators when their source data is available

```javascript
calculateReadyIndicators(indicators, results)
```

4. **Additional Utility Functions**:
   - `getBollingerBandPercent`: Calculates relative position within Bollinger Bands
   - `getPivotPoints` and `getPivotPointsWithWicks`: Identify pivot highs and lows
   - `getTrendingDirection`: Determines the trend direction of an indicator
   - `candles2MarketData`: Transforms candle data to format required by indicators

Sources:
- [src/utils/technical_analysis.js:55-75]()
- [src/utils/technical_analysis.js:111-124]()
- [src/utils/technical_analysis.js:82-104]()

## Available Indicators

The system supports a wide range of technical indicators, which can be categorized as follows:

```mermaid
graph TD
    TA["Technical Analysis System"]
    
    TA --> TrendInd["Trend Indicators"]
    TA --> MomentumInd["Momentum Indicators"]
    TA --> VolatilityInd["Volatility Indicators"]
    TA --> VolumeInd["Volume Indicators"] 
    TA --> PatternInd["Pattern Recognition"]
    
    TrendInd --> MA["Moving Averages"]
    MA --> SMA["SMA - Simple"]
    MA --> EMA["EMA - Exponential"]
    MA --> WMA["WMA - Weighted"]
    MA --> DEMA["DEMA - Double Exponential"]
    MA --> TEMA["TEMA - Triple Exponential"]
    MA --> TRIMA["TRIMA - Triangular"]
    MA --> KAMA["KAMA - Kaufman Adaptive"]
    MA --> HMA["HMA - Hull"]
    MA --> VWMA["VWMA - Volume-Weighted"]
    
    TrendInd --> IC["Ichimoku Cloud"]
    TrendInd --> ADX["ADX - Directional Movement"]
    
    MomentumInd --> MACD["MACD - Moving Average Convergence Divergence"]
    MomentumInd --> RSI["RSI - Relative Strength Index"]
    MomentumInd --> Stoch["Stochastic Oscillator"]
    MomentumInd --> StochRSI["Stochastic RSI"]
    MomentumInd --> AO["AO - Awesome Oscillator"]
    MomentumInd --> CCI["CCI - Commodity Channel Index"]
    MomentumInd --> ROC["ROC - Rate of Change"]
    
    VolatilityInd --> BB["Bollinger Bands"]
    VolatilityInd --> ATR["ATR - Average True Range"]
    
    VolumeInd --> OBV["OBV - On-Balance Volume"]
    VolumeInd --> MFI["MFI - Money Flow Index"]
    VolumeInd --> VP["Volume Profile"]
    VolumeInd --> VBP["Volume by Price"]
    
    PatternInd --> PP["Pivot Points High/Low"]
    PatternInd --> ZZ["ZigZag"]
    PatternInd --> HA["Heikin Ashi"]
    PatternInd --> PSAR["Parabolic SAR"]
    PatternInd --> Wicked["Wicked (Candle Shadows)"]
```

Sources:
- [src/utils/indicators.js:136-155]()
- [test/utils/technical_analysis.test.js:23-187]()

### Indicator Source Requirements

The system categorizes indicators based on their input requirements:

| Source Type | Indicators |
|-------------|------------|
| Candle-based | CCI, Pivot Points, OBV, AO, MFI, Stochastic, VWMA, ATR, ADX, Volume Profile, Volume by Price, Ichimoku Cloud, ZigZag, Wicked, Heikin Ashi, PSAR, HMA, Candles |
| Close price only | SMA, EMA, RSI, WMA, DEMA, TEMA, TRIMA, KAMA, ROC, Bollinger Bands, MACD |
| Special combinations | MACD (close), OBV (close+volume), AO (high+low), MFI (high+low+close+volume), Stochastic (high+low+close) |

Sources:
- [src/utils/indicators.js:136-155]()
- [src/utils/indicators.js:169-175]()

## Using the TA System

### Configuration with IndicatorBuilder

The `IndicatorBuilder` class simplifies the process of configuring and building indicators:

```javascript
// Example of configuring indicators with IndicatorBuilder
const indicators = new IndicatorBuilder();
indicators.add('sma_200', 'sma', undefined, { length: 200 });
indicators.add('ema_55', 'ema', undefined, { length: 55 });
indicators.add('macd', 'macd', undefined, { 
  fast_length: 12, 
  slow_length: 26, 
  signal_length: 9 
});

// Then use them with technical analysis
const results = technicalAnalysis.createIndicatorsLookback(candles, indicators.all());
```

Sources:
- [src/utils/technical_analysis.js:55-75]()
- [src/modules/strategy/dict/indicator_builder.js]()

### Example Indicator Configurations

Here are the parameters for commonly used indicators:

| Indicator | Key | Required Options | Default Values |
|-----------|-----|----------------|---------------|
| Simple Moving Average | sma | length | 14 |
| Exponential Moving Average | ema | length | 14 |
| Bollinger Bands | bb | length, stddev | 20, 2 |
| RSI | rsi | length | 14 |
| MACD | macd | fast_length, slow_length, signal_length | 12, 26, 9 |
| Stochastic | stoch | length, k, d | 14, 3, 3 |
| Stochastic RSI | stoch_rsi | rsi_length, stoch_length, k, d | 14, 14, 3, 3 |
| Hull Moving Average | hma | length, source | 9, 'close' |
| Ichimoku Cloud | ichimoku_cloud | conversionPeriod, basePeriod, spanPeriod, displacement | 9, 26, 52, 26 |
| ZigZag | zigzag | length, deviation | 1000, 5 |
| Parabolic SAR | psar | step, max | 0.02, 0.2 |

Sources:
- [src/utils/indicators.js:177-218]()
- [src/utils/indicators.js:401-402]()
- [src/utils/indicators.js:461-495]()

## Timeframe Handling with Resample

The Resample utility allows conversion between different timeframes (e.g., 5m candles to 1h candles):

```javascript
// Convert 5-minute candles to 1-hour candles
const hourlyCandles = Resample.resampleMinutes(fiveMinuteCandles, 60);

// Convert period string to minutes
const minutes = Resample.convertPeriodToMinute('1h'); // Returns 60
```

Supported period formats:
- Minutes: '15m', '30M'
- Hours: '1h', '2H' 
- Weeks: '1w', '2W'
- Years: '1y'

Sources:
- [test/utils/resample.test.js:6-38]()
- [test/utils/resample.test.js:40-48]()

## Integration with Other Systems

### TA Module and Service Integration

The `Ta` class (`modules/ta.js`) integrates the technical analysis system with the service architecture:

```mermaid
graph TD
    CR["CandlestickRepository"] --> Ta["TA Module<br>modules/ta.js"]
    Ta --> TAUtils["TechnicalAnalysis<br>utils/technical_analysis.js"]
    Ta --> TAValidator["TechnicalAnalysisValidator"]
    Ta --> StratMan["Strategy Manager"]
    
    subgraph "External Components"
        WebInterface["Web Interface"]
        BacktestSystem["Backtesting System"]
        Tickers["Ticker Service"]
    end
    
    Ta --> WebInterface
    Ta --> BacktestSystem
    Tickers --> Ta
```

Sources:
- [src/modules/ta.js:1-170]()

### TA and Trading Strategy Interaction

```mermaid
sequenceDiagram
    participant Strategy as "Trading Strategy"
    participant IndBuilder as "IndicatorBuilder"
    participant TA as "TechnicalAnalysis"
    
    Strategy->>IndBuilder: Define required indicators
    IndBuilder->>IndBuilder: Add indicator configurations
    Strategy->>TA: Request indicators with createIndicatorsLookback()
    TA->>TA: Process indicators
    TA-->>Strategy: Return calculated indicators
    Strategy->>Strategy: Evaluate trading conditions
    Strategy->>Strategy: Generate trading signals
```

Sources:
- [src/utils/technical_analysis.js:104-124]()
- [src/modules/strategy/dict/indicator_builder.js]()

## Extending the System

New indicators can be added to the system by:

1. Adding the indicator function to the `indicators.js` file
2. If it's a candle-based indicator, adding it to the `sourceCandle` array
3. Implementing the calculation logic using one of the supported libraries (tulind, talib) or custom code

For example, implementing a new indicator:

```javascript
// Example of adding a new indicator to indicators.js
myNewIndicator: function(source, indicator) {
    return new Promise(resolve => {
        // Calculation logic here
        const result = calculateMyIndicator(source, indicator.options);
        
        // Return the result with the indicator key
        resolve({ [indicator.key]: result });
    });
}
```

Sources:
- [src/utils/indicators.js:134-156]()
- [src/utils/indicators.js:567-571]()

## Performance Considerations

When working with the technical analysis system, keep in mind:

1. Indicator calculations can be computationally intensive
2. The system calculates indicators iteratively, with up to 5 passes to resolve dependencies
3. Large lookback periods (many candles) will increase calculation time
4. Some indicators require more computation than others (e.g., ZigZag, Ichimoku Cloud)
5. Resampling adds additional computation overhead

Sources:
- [src/utils/technical_analysis.js:111-124]()
- [src/utils/indicators.js:497-508]()

---

# Page: Available Indicators

# Available Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/strategy/dict/indicator_builder.js](src/modules/strategy/dict/indicator_builder.js)
- [src/modules/ta.js](src/modules/ta.js)
- [src/utils/indicators.js](src/utils/indicators.js)
- [src/utils/technical_analysis.js](src/utils/technical_analysis.js)
- [test/utils/technical_analysis.test.js](test/utils/technical_analysis.test.js)

</details>



This page documents all technical indicators available in the crypto-trading-bot system. Technical indicators serve as the foundation for trading strategies, allowing for analysis of price movements, trend identification, and market conditions. For information about implementing strategies using these indicators, see [Trading Strategies](#6).

## Indicator System Overview

The crypto-trading-bot employs a modular indicator system built on top of industry-standard technical analysis libraries. Indicators are primarily implemented using:

1. **Tulind** - A high-performance technical analysis library
2. **TA-Lib** - A widely-used technical analysis library
3. **TechnicalIndicators** - A JavaScript-based technical analysis library
4. **Custom implementations** - Specialized indicators not available in standard libraries

```mermaid
flowchart TD
    subgraph "Indicator System"
        IB["IndicatorBuilder"]
        TA["TechnicalAnalysis"]
        IND["Indicators Module"]
        
        IB -->|"builds"| IndicatorConfig["Indicator Configuration"]
        IndicatorConfig -->|"processed by"| TA
        TA -->|"executes"| IND
        IND -->|"uses"| Libraries["Technical Libraries"]
    end
    
    subgraph "Libraries"
        Tulind["tulind"]
        TALib["talib"]
        TechInd["technicalindicators"]
        Custom["Custom Implementations"]
    end
    
    IND --> Tulind
    IND --> TALib
    IND --> TechInd
    IND --> Custom
    
    subgraph "Usage"
        Strategy["Trading Strategy"]
        StrategyManager["Strategy Manager"]
        Strategy -->|"requests"| IB
    end
    
    subgraph "Results"
        Signals["Trading Signals"]
    end
    
    TA -->|"produces"| Results["Indicator Results"]
    Results -->|"analyzed by"| Strategy
    Strategy -->|"generates"| Signals
```

Sources: [src/utils/technical_analysis.js:5-124](), [src/utils/indicators.js:1-102](), [src/modules/strategy/dict/indicator_builder.js:1-19]()

## Indicator Configuration

Indicators in the crypto-trading-bot are configured using a consistent pattern. Each indicator requires:

- **key**: Unique identifier for the indicator result
- **indicator**: Name of the indicator to use
- **options**: (Optional) Configuration parameters for the indicator

```mermaid
classDiagram
    class IndicatorBuilder {
        +indicators: Object
        +add(key, indicator, period, options, source)
        +all()
    }
    
    class IndicatorConfig {
        +key: String
        +indicator: String
        +period: String
        +options: Object
        +source: String
    }
    
    class TechnicalAnalysis {
        +getPredefinedIndicators(lookbacks)
        +createIndicatorsLookback(lookbacks, indicators)
        +calculateReadyIndicators(indicators, results)
    }
    
    IndicatorBuilder --> IndicatorConfig : creates
    IndicatorConfig --> TechnicalAnalysis : used by
```

Sources: [src/modules/strategy/dict/indicator_builder.js:1-19](), [src/utils/technical_analysis.js:56-124]()

### Example Indicator Configuration

Here's how indicators are configured in the system:

```javascript
// Creating an indicator configuration using IndicatorBuilder
const indicators = new IndicatorBuilder();
indicators.add('ema_55', 'ema', undefined, { length: 55 });
indicators.add('rsi', 'rsi', undefined, { length: 14 });
```

Sources: [src/utils/technical_analysis.js:56-71]()

## Available Indicators by Category

### Trend Indicators

| Indicator | Key | Description | Default Options |
|-----------|-----|-------------|----------------|
| Simple Moving Average | `sma` | Average of prices over a period | `length: 14` |
| Exponential Moving Average | `ema` | Weighted average giving more importance to recent prices | `length: 14` |
| Weighted Moving Average | `wma` | Moving average where each observation is weighted | `length: 9` |
| Double Exponential MA | `dema` | Reduces lag of traditional EMAs | `length: 9` |
| Triple Exponential MA | `tema` | Further reduces lag of DEMAs | `length: 9` |
| Triangular Moving Average | `trima` | Weighted average with more weight to middle of period | `length: 9` |
| Kaufman Adaptive MA | `kama` | Adapts to price volatility | `length: 9` |
| Hull Moving Average | `hma` | Reduces lag while maintaining smoothness | `length: 9, source: 'close'` |
| Volume Weighted MA | `vwma` | Moving average weighted by volume | `length: 20` |

Sources: [src/utils/indicators.js:171-176](), [src/utils/indicators.js:200-246]()

### Momentum Indicators

| Indicator | Key | Description | Default Options |
|-----------|-----|-------------|----------------|
| Relative Strength Index | `rsi` | Measures speed and change of price movements | `length: 14` |
| Money Flow Index | `mfi` | Volume-weighted RSI | `length: 14` |
| Commodity Channel Index | `cci` | Identifies cyclical trends | `length: 20` |
| Stochastic Oscillator | `stoch` | Compares close to price range | `length: 14, k: 3, d: 3` |
| Stochastic RSI | `stoch_rsi` | Applies stochastic to RSI values | `rsi_length: 14, stoch_length: 14, k: 3, d: 3` |
| MACD | `macd` | Trend-following momentum indicator | `fast_length: 12, slow_length: 26, signal_length: 9` |
| MACD Extended | `macd_ext` | MACD with customizable MA types | Various MA types (SMA, EMA, DEMA, etc.) |
| Awesome Oscillator | `ao` | Measures market momentum | None |
| Rate of Change | `roc` | Measures price change as percentage | `length: 14` |
| Average Directional Index | `adx` | Measures trend strength | `length: 14` |

Sources: [src/utils/indicators.js:214-269](), [src/utils/indicators.js:248-317]()

### Volatility Indicators

| Indicator | Key | Description | Default Options |
|-----------|-----|-------------|----------------|
| Bollinger Bands | `bb` | Measures volatility with bands | `length: 20, stddev: 2` |
| Bollinger Bands (TALib) | `bb_talib` | Alternative Bollinger Bands implementation | `length: 20, stddev: 2` |
| Average True Range | `atr` | Measures market volatility | `length: 14` |
| Parabolic SAR | `psar` | Stop and Reverse indicator | `step: 0.02, max: 0.2` |

Sources: [src/utils/indicators.js:157-167](), [src/utils/indicators.js:319-353](), [src/utils/indicators.js:184-190](), [src/utils/indicators.js:383-403]()

### Volume Indicators

| Indicator | Key | Description | Default Options |
|-----------|-----|-------------|----------------|
| On-Balance Volume | `obv` | Relates volume to price change | None |
| Volume Profile | `volume_profile` | Shows trading activity at different price levels | `length: 200, ranges: 14` |
| Volume by Price | `volume_by_price` | Horizontal histogram of volume at price ranges | `length: 200, ranges: 12` |

Sources: [src/utils/indicators.js:169](), [src/utils/indicators.js:449-495]()

### Chart Pattern Indicators

| Indicator | Key | Description | Default Options |
|-----------|-----|-------------|----------------|
| Pivot Points High Low | `pivot_points_high_low` | Identifies significant price levels | `left: 5, right: 5` |
| ZigZag | `zigzag` | Filters small price movements to identify trends | `length: 1000, deviation: 5` |
| Ichimoku Cloud | `ichimoku_cloud` | Comprehensive trend indicator | `conversionPeriod: 9, basePeriod: 26, spanPeriod: 52, displacement: 26` |
| Wicked | `wicked` | Analyzes candle wicks | None |
| Heikin Ashi | `heikin_ashi` | Alternative candlestick chart | None |
| Candles | `candles` | Raw candlestick data | None |

Sources: [src/utils/indicators.js:530-567](), [src/utils/indicators.js:497-509](), [src/utils/indicators.js:511-527](), [src/utils/indicators.js:405-447](), [src/utils/indicators.js:569-571]()

## Indicator Data Flow

The following diagram illustrates how indicator data flows through the system:

```mermaid
flowchart TD
    subgraph "Data Sources"
        Candles["Candlestick Data"]
        Price["Price Data"]
    end
    
    subgraph "Indicator Processing"
        createIndicatorsLookback["createIndicatorsLookback()"]
        calculateReadyIndicators["calculateReadyIndicators()"]
        indicatorFunctions["Indicator Functions"]
    end
    
    subgraph "Technical Libraries"
        Tulind["tulind.js"]
        TALib["talib"]
        TechnicalIndicators["technicalindicators"]
    end
    
    subgraph "Results"
        ResultObject["Results Object"]
        ResultArray["Indicator Arrays/Objects"]
    end
    
    Candles -->|"input"| createIndicatorsLookback
    Price -->|"input"| createIndicatorsLookback
    createIndicatorsLookback -->|"process by layer"| calculateReadyIndicators
    calculateReadyIndicators -->|"execute"| indicatorFunctions
    indicatorFunctions -->|"call"| Tulind
    indicatorFunctions -->|"call"| TALib
    indicatorFunctions -->|"call"| TechnicalIndicators
    Tulind -->|"return values"| ResultArray
    TALib -->|"return values"| ResultArray
    TechnicalIndicators -->|"return values"| ResultArray
    ResultArray -->|"aggregated into"| ResultObject
```

Sources: [src/utils/technical_analysis.js:111-124](), [src/utils/indicators.js:103-132]()

## Detailed Indicator Descriptions

### Moving Averages

#### Simple Moving Average (SMA)
Calculates the average of prices over a specified period. Useful for identifying trend direction.

```javascript
indicators.add('sma_200', 'sma', undefined, { length: 200 });
```

Sources: [src/utils/indicators.js:200-205]()

#### Exponential Moving Average (EMA)
Gives more weight to recent prices, making it more responsive to new information.

```javascript
indicators.add('ema_55', 'ema', undefined, { length: 55 });
```

Sources: [src/utils/indicators.js:207-212]()

#### Hull Moving Average (HMA)
Substantially reduces lag while maintaining smoothness. Can be applied to different price components (high, low, close).

```javascript
indicators.add('hma', 'hma', undefined, { length: 9, source: 'low' });
```

Sources: [src/utils/indicators.js:221-230]()

### Oscillators

#### Relative Strength Index (RSI)
Measures the speed and change of price movements on a scale from 0 to 100.

```javascript
indicators.add('rsi', 'rsi', undefined, { length: 14 });
```

Sources: [src/utils/indicators.js:214-219]()

#### Stochastic RSI
Applies the stochastic oscillator formula to RSI values rather than price data.

```javascript
indicators.add('stoch_rsi', 'stoch_rsi', undefined, { 
  rsi_length: 14, 
  stoch_length: 14, 
  k: 3, 
  d: 3 
});
```

Sources: [src/utils/indicators.js:355-381]()

#### Moving Average Convergence Divergence (MACD)
A trend-following momentum indicator showing the relationship between two moving averages.

```javascript
indicators.add('macd', 'macd', undefined, { 
  fast_length: 12, 
  slow_length: 26, 
  signal_length: 9 
});
```

Sources: [src/utils/indicators.js:255-263]()

#### MACD Extended
MACD with extended options allowing different MA types for components.

```javascript
indicators.add('macd_ext_dema', 'macd_ext', undefined, { default_ma_type: 'DEMA' });
```

Sources: [src/utils/indicators.js:271-317]()

### Volatility Indicators

#### Bollinger Bands
Consists of a middle band (SMA) with upper and lower bands at standard deviation levels.

```javascript
indicators.add('bollinger_bands', 'bb', undefined, { length: 20, stddev: 2 });
```

Sources: [src/utils/indicators.js:157-167]()

#### Average True Range (ATR)
Measures market volatility by decomposing the range of each bar.

```javascript
indicators.add('atr', 'atr', undefined, { length: 14 });
```

Sources: [src/utils/indicators.js:184-190]()

### Volume Indicators

#### On-Balance Volume (OBV)
Cumulative indicator that relates volume to price change.

```javascript
indicators.add('obv', 'obv');
```

Sources: [src/utils/indicators.js:169]()

#### Volume Profile
Shows the trading activity at different price levels within a specified range.

```javascript
indicators.add('volume_profile', 'volume_profile', undefined, { length: 200, ranges: 14 });
```

Sources: [src/utils/indicators.js:449-459]()

### Chart Patterns and Other Indicators

#### ZigZag
Filters out small price movements to identify significant trends.

```javascript
indicators.add('zigzag', 'zigzag', undefined, { length: 1000, deviation: 5 });
```

Sources: [src/utils/indicators.js:15-101](), [src/utils/indicators.js:497-509]()

#### Ichimoku Cloud
A comprehensive indicator showing support, resistance, momentum, and trend direction.

```javascript
indicators.add('ichimoku_cloud', 'ichimoku_cloud');
```

Sources: [src/utils/indicators.js:511-527]()

#### Pivot Points High Low
Identifies significant support and resistance levels based on historical price action.

```javascript
indicators.add('pivot_points_high_low', 'pivot_points_high_low', undefined, { left: 20, right: 20 });
```

Sources: [src/utils/technical_analysis.js:157-187](), [src/utils/indicators.js:530-547]()

## Using Indicators in the System

Indicators can be used in several ways within the crypto-trading-bot:

1. **In Strategies**: Define indicators to be used in trading decision logic
2. **In Technical Analysis**: Generate predefined sets of indicators for market analysis
3. **In Backtesting**: Evaluate indicator performance against historical data

### Creating Indicator Sets

The system provides a predefined set of commonly used indicators:

```javascript
const indicators = new IndicatorBuilder();
indicators.add('sma_200', 'sma', undefined, { length: 200 });
indicators.add('sma_50', 'sma', undefined, { length: 50 });
indicators.add('ema_55', 'ema', undefined, { length: 55 });
indicators.add('ema_200', 'ema', undefined, { length: 200 });
indicators.add('rsi', 'rsi', undefined, { length: 14 });
indicators.add('cci', 'cci', undefined, { length: 20 });
indicators.add('ao', 'ao');
indicators.add('macd', 'macd', undefined, { fast_length: 12, slow_length: 26, signal_length: 9 });
indicators.add('mfi', 'mfi', undefined, { length: 14 });
indicators.add('bollinger_bands', 'bb', undefined, { length: 20, stddev: 2 });
indicators.add('stoch_rsi', 'stoch_rsi', undefined, { rsi_length: 14, stoch_length: 14, k: 3, d: 3 });
```

Sources: [src/utils/technical_analysis.js:56-71]()

### Processing Indicators

The system processes indicators in layers, resolving dependencies between them:

```mermaid
flowchart TD
    subgraph "Indicator Processing Layers"
        L1["Layer 1: Direct Price Indicators"]
        L2["Layer 2: Indicators on Layer 1 Results"]
        L3["Layer 3: Composite Indicators"]
        L4["Layer 4: Advanced Indicators"]
        L5["Layer 5: Final Indicators"]
    end
    
    L1 -->|"feeds"| L2
    L2 -->|"feeds"| L3
    L3 -->|"feeds"| L4
    L4 -->|"feeds"| L5
    
    subgraph "Example Flow"
        Price["Price Data"] -->|"input to"| SMA["SMA Calculation"]
        Price -->|"input to"| EMA["EMA Calculation"]
        SMA -->|"input to"| MACD["MACD (uses SMA/EMA)"]
        EMA -->|"input to"| MACD
        MACD -->|"input to"| Strategy["Strategy Decision"]
    end
```

Sources: [src/utils/technical_analysis.js:111-124]()

## Bollinger Band Percentage

A special utility function is provided to calculate the position of the current price within the Bollinger Bands as a percentage:

```javascript
// Returns a value between 0 and 1, where:
// 0 = at lower band
// 0.5 = at middle band
// 1 = at upper band
const percentB = ta.getBollingerBandPercent(currentPrice, upperBand, lowerBand);
```

Values below 0 indicate price is below the lower band, while values above 1 indicate price is above the upper band.

Sources: [src/utils/technical_analysis.js:14-16]()

## Source Options for Indicators

Most indicators can use different price data as their source:

| Source | Description | Example Usage |
|--------|-------------|--------------|
| `close` | Closing price (default for most indicators) | `ema` uses `close` by default |
| `open` | Opening price | Could be used with `hma` or other MAs |
| `high` | Highest price of the period | Used in `pivot_points_high_low` |
| `low` | Lowest price of the period | Used in `pivot_points_high_low` |
| `candles` | Full candlestick data | Used by indicators like `obv`, `cci`, `mfi` |

Sources: [src/utils/indicators.js:136-155]()

## Indicator Time Periods

Indicators that analyze patterns over time can be configured with different time periods to adapt to various trading strategies:

| Period | Description | Common Indicators |
|--------|-------------|-------------------|
| Fast | Short-term (9-14 periods) | `rsi`, `mfi`, `cci` |
| Medium | Medium-term (20-50 periods) | `bb`, `sma_50` |
| Slow | Long-term (100-200 periods) | `sma_200`, `ema_200` |

The system supports dynamic calculation of indicators across multiple timeframes simultaneously.

Sources: [test/utils/technical_analysis.test.js:22-186]()

---

# Page: Trading Strategies

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/exchange/coinbase_pro.test.js](test/exchange/coinbase_pro.test.js)
- [test/modules/listener/tick_listener.test.js](test/modules/listener/tick_listener.test.js)
- [test/modules/strategy/strategies/awesome_oscillator_cross_zero.test.js](test/modules/strategy/strategies/awesome_oscillator_cross_zero.test.js)
- [test/modules/strategy/strategies/cci.test.js](test/modules/strategy/strategies/cci.test.js)
- [test/utils/technical_analysis.test.js](test/utils/technical_analysis.test.js)

</details>



This page documents the trading strategy system in the crypto-trading-bot, explaining how strategies are structured, implemented, and used within the application. The trading strategies component is responsible for analyzing market data and generating trading signals that can be executed by the order management system. For information on technical indicators that strategies use, see [Technical Analysis System](#5).

## Strategy System Architecture

The trading strategy system is designed with a modular architecture that allows for easy implementation of new strategies while maintaining a consistent interface for integration with other components of the bot.

```mermaid
classDiagram
    class StrategyManager {
        +findStrategy(strategyName)
        +executeStrategy(strategyName, indicatorPeriod)
        +initializeIndicators(strategyName, indicatorPeriod)
    }
    
    class Strategy {
        <<interface>>
        +getName()
        +buildIndicator(indicatorBuilder)
        +period(indicatorPeriod)
    }
    
    class IndicatorBuilder {
        +add(key, indicator, options)
        +all()
    }
    
    class IndicatorPeriod {
        -strategyContext
        -indicators
        +getPrice()
        +getLastSignal()
        +getIndicator(key)
    }
    
    class SignalResult {
        -signal
        -debug
        +getSignal()
        +mergeDebug(debug)
    }
    
    class TechnicalAnalysis {
        +createIndicatorsLookback(lookbacks, indicators)
        +getPredefinedIndicators(lookbacks)
    }
    
    class CCIStrategy {
        +getName()
        +buildIndicator(indicatorBuilder)
        +period(indicatorPeriod)
    }
    
    class MACSStrategy {
        +getName()
        +buildIndicator(indicatorBuilder)
        +period(indicatorPeriod)
    }
    
    class AwesomeOscillatorStrategy {
        +getName()
        +buildIndicator(indicatorBuilder)
        +period(indicatorPeriod)
    }
    
    StrategyManager --> Strategy
    Strategy <|-- CCIStrategy
    Strategy <|-- MACSStrategy
    Strategy <|-- AwesomeOscillatorStrategy
    
    Strategy --> IndicatorBuilder
    Strategy --> IndicatorPeriod
    Strategy --> SignalResult
    
    IndicatorBuilder --> TechnicalAnalysis
    IndicatorPeriod --> SignalResult
```

Sources: [test/modules/strategy/strategies/cci.test.js](), [test/modules/listener/tick_listener.test.js]()

### Key Components

1. **Strategy Manager**: Central component that coordinates strategy execution and indicator initialization.

2. **Strategy Interface**: Common interface implemented by all trading strategies.

3. **Indicator Builder**: Utility for building collections of technical indicators used by strategies.

4. **Indicator Period**: Contains the data and context for a specific period being analyzed by a strategy.

5. **Signal Result**: Object returned by strategies containing trading signals (long, short, close) and debug information.

6. **Technical Analysis**: Module providing calculations for technical indicators.

## Strategy Signal Flow

```mermaid
flowchart LR
    subgraph "Market Data"
        Ticker["Ticker Data"]
        Candles["Candlestick Data"]
    end

    subgraph "Technical Analysis"
        TA["Technical Analysis Service"]
        Indicators["Indicator Calculations"]
    end

    subgraph "Strategy System"
        TickListener["Tick Listener"]
        StrategyManager["Strategy Manager"]
        Strategies["Trading Strategies"]
        SignalResult["Signal Result"]
    end

    subgraph "Signal Processing"
        SignalSystem["Signal System"]
        TradeStatePair["Trade/Pair State"]
        OrderExecution["Order Execution"]
    end

    Ticker --> TickListener
    Candles --> TA
    
    TA --> Indicators
    Indicators --> StrategyManager
    
    TickListener --> StrategyManager
    StrategyManager --> Strategies
    Strategies --> SignalResult
    SignalResult --> SignalSystem
    
    SignalSystem --> TradeStatePair
    TradeStatePair --> OrderExecution
```

Sources: [test/modules/listener/tick_listener.test.js]()

## Available Strategies

The bot comes with several built-in strategies that can be used for trading:

### CCI Strategy

The CCI (Commodity Channel Index) strategy generates signals based on overbought/oversold conditions detected by the CCI indicator.

#### CCI Logic
- **Long Signal**: Generated when CCI is below -200 and crosses upward
- **Short Signal**: Generated when CCI is above 200 and crosses downward
- **Close Signal**: Generated when the CCI crosses back from extreme values

```mermaid
flowchart TD
    Start["New Candle Data"] --> LoadIndicators["Load CCI, SMA200, EMA200"]
    LoadIndicators --> CheckCCIValue["Check CCI Value"]
    
    CheckCCIValue --> CheckExtremeValue["Is CCI Extreme?"]
    CheckExtremeValue -->|"CCI < -200"| LongSignal["Generate LONG Signal"]
    CheckExtremeValue -->|"CCI > 200"| ShortSignal["Generate SHORT Signal"]
    
    CheckExtremeValue -->|"Current Position"| CheckExitSignal["Check Exit Conditions"]
    CheckExitSignal -->|"Exit Criteria Met"| CloseSignal["Generate CLOSE Signal"]
    
    LongSignal --> Return["Return Signal"]
    ShortSignal --> Return
    CloseSignal --> Return
```

Sources: [test/modules/strategy/strategies/cci.test.js:20-75]()

### Awesome Oscillator Cross Zero Strategy

This strategy generates signals based on the Awesome Oscillator (AO) crossing the zero line.

#### Awesome Oscillator Logic
- **Long Signal**: Generated when AO crosses above zero
- **Short Signal**: Generated when AO crosses below zero
- **Close Signal**: Generated when the AO crosses back in the opposite direction

```mermaid
flowchart TD
    Start["New Candle Data"] --> LoadIndicators["Load AO, SMA200"]
    LoadIndicators --> CheckCrossover["Check AO Zero Crossover"]
    
    CheckCrossover -->|"Previous < 0, Current > 0"| LongSignal["Generate LONG Signal"]
    CheckCrossover -->|"Previous > 0, Current < 0"| ShortSignal["Generate SHORT Signal"]
    
    CheckCrossover -->|"Current Position"| CheckExitSignal["Check Exit Conditions"]
    CheckExitSignal -->|"Exit Criteria Met"| CloseSignal["Generate CLOSE Signal"]
    
    LongSignal --> Return["Return Signal"]
    ShortSignal --> Return
    CloseSignal --> Return
```

Sources: [test/modules/strategy/strategies/awesome_oscillator_cross_zero.test.js:17-137]()

### Other Built-in Strategies

Based on the test files and code structure, the bot also includes the following strategies:

1. **MACD Strategy**: Uses Moving Average Convergence Divergence crossovers for signals
2. **Bollinger Bands Strategy**: Uses price interactions with Bollinger Bands
3. **RSI Strategy**: Uses Relative Strength Index for overbought/oversold signals

## Strategy Configuration

Strategies are configured in the bot's configuration file. Each strategy can be customized with different parameters and applied to specific trading pairs.

### Example Strategy Configuration

```json
{
  "strategies": {
    "cci": {
      "intervals": ["15m"],
      "period": "15m",
      "options": {
        "trigger_length": 20,
        "close_threshold": 100
      }
    },
    "awesome_oscillator_cross_zero": {
      "intervals": ["15m", "1h"],
      "period": "15m"
    }
  }
}
```

## Indicator System

Strategies rely on technical indicators to make trading decisions. The bot's technical analysis system supports a wide range of indicators.

### Available Indicators

The following table lists some of the most commonly used indicators in strategies:

| Indicator Name | Description | Common Parameters |
|----------------|-------------|-------------------|
| SMA | Simple Moving Average | length |
| EMA | Exponential Moving Average | length |
| CCI | Commodity Channel Index | length |
| RSI | Relative Strength Index | length |
| MACD | Moving Average Convergence Divergence | fast_period, slow_period, signal_period |
| Bollinger Bands | Volatility bands | length, std_dev |
| Awesome Oscillator | Momentum oscillator | short_length, long_length |
| Stochastic | Overbought/oversold momentum | k_length, k_smoothing, d_smoothing |
| Pivot Points | Support/resistance levels | left, right (bars) |

Sources: [test/utils/technical_analysis.test.js:20-200]()

## Creating Custom Strategies

The bot allows for the creation of custom trading strategies by implementing the Strategy interface.

### Strategy Implementation Steps

1. Create a new file in the `src/modules/strategy/strategies` directory
2. Implement the required methods:
   - `getName()`: Return the unique name of your strategy
   - `buildIndicator(indicatorBuilder)`: Add required indicators
   - `period(indicatorPeriod)`: Analyze indicators and return a signal

### Example Custom Strategy Template

A custom strategy must:
1. Define which indicators it requires
2. Implement the logic to analyze those indicators
3. Return appropriate signals based on the analysis

### Strategy Integration Flow

```mermaid
flowchart TD
    CreateClass["1. Create Strategy Class"] --> ImplementInterface["2. Implement Strategy Interface"]
    ImplementInterface --> DefineIndicators["3. Define Required Indicators"]
    DefineIndicators --> ImplementLogic["4. Implement Signal Logic"]
    ImplementLogic --> RegisterStrategy["5. Register Strategy in System"]
    RegisterStrategy --> Configure["6. Configure Strategy in Config"]
```

## Strategy Execution Process

The execution of strategies is managed by the TickListener and StrategyManager components:

1. New market data (ticker or candle) is received
2. TickListener triggers strategy execution for configured pairs
3. StrategyManager loads the appropriate strategy and indicators
4. Strategy analyzes the indicators and generates a signal
5. Signal is passed to the signal system for potential order execution

Sources: [test/modules/listener/tick_listener.test.js:7-94]()

## Backtesting Strategies

For information on how to backtest trading strategies to evaluate their performance, see the [Backtesting](#9) page.

## Risk Management in Strategies

Some strategies include built-in risk management, but primary risk management is handled separately. For more information on risk management features, see [Risk Management](#7.1).

---

# Page: Order Management

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dict/order.js](src/dict/order.js)
- [src/exchange/bitfinex.js](src/exchange/bitfinex.js)
- [src/exchange/coinbase_pro.js](src/exchange/coinbase_pro.js)
- [src/modules/listener/exchange_order_watchdog_listener.js](src/modules/listener/exchange_order_watchdog_listener.js)
- [src/modules/order/risk_reward_ratio_calculator.js](src/modules/order/risk_reward_ratio_calculator.js)
- [src/utils/order_util.js](src/utils/order_util.js)
- [test/dict/order.test.js](test/dict/order.test.js)
- [test/exchange/bitfinex.test.js](test/exchange/bitfinex.test.js)
- [test/exchange/bitmex.test.js](test/exchange/bitmex.test.js)
- [test/modules/listener/exchange_order_watchdog_listener.test.js](test/modules/listener/exchange_order_watchdog_listener.test.js)
- [test/modules/order/order_executor.test.js](test/modules/order/order_executor.test.js)
- [test/modules/order/risk_reward_ratio_calculator.test.js](test/modules/order/risk_reward_ratio_calculator.test.js)
- [test/modules/order/stop_loss_calculator.test.js](test/modules/order/stop_loss_calculator.test.js)
- [test/utils/order_util.test.js](test/utils/order_util.test.js)

</details>



The Order Management system is responsible for creating, executing, tracking, and managing orders across multiple cryptocurrency exchanges. It serves as the bridge between trading strategies and exchange implementations, handling different order types, implementing risk management features, and ensuring proper order lifecycle management. For information about risk management specifically, see [Risk Management](#7.1).

## Core Components Overview

The Order Management system consists of several key components that work together to handle the complete lifecycle of trading orders:

```mermaid
graph TD
    subgraph "Order Management System"
        OrderExecutor["OrderExecutor<br>Executes and manages orders"]
        OrderModel["Order<br>Order data model"]
        ExchangeOrderModel["ExchangeOrder<br>Exchange-specific order data"]
    end
    
    subgraph "Risk Management"
        StopLoss["StopLossCalculator"]
        RiskReward["RiskRewardRatioCalculator"]
        ExchangeWatchdog["ExchangeOrderWatchdogListener"]
    end
    
    subgraph "Exchange Integration"
        ExchangeManager["ExchangeManager"]
        Exchanges["Exchange Implementations"]
    end
    
    subgraph "Position Management"
        PairState["PairStateManager"]
        Positions["Position data"]
    end
    
    StrategyManager["StrategyManager"] --> OrderExecutor
    OrderExecutor --> OrderModel
    OrderExecutor --> ExchangeManager
    ExchangeManager --> Exchanges
    Exchanges --> ExchangeOrderModel
    ExchangeWatchdog --> OrderExecutor
    ExchangeWatchdog --> StopLoss
    ExchangeWatchdog --> RiskReward
    ExchangeWatchdog --> Positions
    ExchangeWatchdog --> PairState
    OrderExecutor --> PairState
```

Sources: [src/dict/order.js](), [test/modules/order/order_executor.test.js](), [src/modules/listener/exchange_order_watchdog_listener.js]()

## Order Models

The system uses two primary order models to represent orders at different stages of their lifecycle:

### Order

The `Order` class ([src/dict/order.js]()) represents an order that should be placed on an exchange. It provides:

- Order sides: `SIDE_LONG` and `SIDE_SHORT`
- Order types: `TYPE_LIMIT`, `TYPE_MARKET`, `TYPE_STOP`, and `TYPE_TRAILING_STOP`
- Order options like `post_only` and `adjust_price`
- Factory methods for creating different types of orders

Key factory methods include:

```
Order.createMarketOrder()
Order.createLimitPostOnlyOrder()
Order.createStopLossOrder()
Order.createTrailingStopLossOrder()
Order.createCloseOrderWithPriceAdjustment()
```

### ExchangeOrder

The `ExchangeOrder` class represents an order as returned by an exchange, containing exchange-specific details like:

- Order ID from the exchange
- Current status (open, done, canceled, rejected)
- Actual price and amount
- Exchange-specific metadata

Sources: [src/dict/order.js](), [test/dict/order.test.js]()

## Order Execution Process

The `OrderExecutor` is responsible for placing orders on exchanges and handling the order lifecycle:

```mermaid
flowchart TD
    Start["executeOrder(exchange, order)"] --> ValidOrder{"Is order valid?"}
    ValidOrder -->|No| ReturnError["Return error"]
    ValidOrder -->|Yes| GetExchange["Get exchange instance"]
    GetExchange --> PlaceOrder["Call exchange.order()"]
    PlaceOrder --> OrderSuccess{"Order successful?"}
    OrderSuccess -->|Yes| TrackOrder["Track in runningOrders"]
    OrderSuccess -->|No| CheckRetry{"Retry < max?"}
    CheckRetry -->|Yes| Wait["Wait retry_ms"]
    CheckRetry -->|No| ReturnNull["Return null"]
    Wait --> GetExchange
    TrackOrder --> ReturnExchangeOrder["Return ExchangeOrder"]
```

Key features of the order execution process:

1. **Configurable retries**: Automatically retries failed orders based on `order.retry` and `order.retry_ms` settings
2. **Price adjustment**: Periodically adjusts prices of open orders to keep them competitive
3. **Order tracking**: Maintains a record of running orders and their states
4. **Exchange-specific handling**: Routes orders to the appropriate exchange implementation

Sources: [test/modules/order/order_executor.test.js]()

## Order Types

The system supports several order types to handle different trading scenarios:

### Market Orders

Market orders are executed immediately at the current market price:

```javascript
Order.createMarketOrder("BTCUSD", 0.1)  // Buy 0.1 BTC at market price
Order.createMarketOrder("BTCUSD", -0.1) // Sell 0.1 BTC at market price
```

### Limit Orders

Limit orders specify a price at which to buy or sell:

```javascript
// Buy 0.1 BTC at $40,000 or better
Order.createLimitPostOnlyOrder("BTCUSD", "long", 40000, 0.1)

// Sell 0.1 BTC at $45,000 or better
Order.createLimitPostOnlyOrder("BTCUSD", "short", 45000, 0.1)
```

Special limit order variants include:
- Post-only orders (guaranteed to be makers, not takers)
- Auto-side orders (side determined by price sign)
- Price-adjusted orders (price automatically adjusted based on current market)

### Stop Orders

Stop orders are triggered when the price reaches a certain level:

```javascript
// Sell 0.1 BTC when price falls to $38,000
Order.createStopLossOrder("BTCUSD", 38000, 0.1)
```

### Trailing Stop Orders

Trailing stop orders follow the price movement at a specified distance:

```javascript
// Create a trailing stop that follows price up, 
// triggering when price falls $500 from highest point
Order.createTrailingStopLossOrder("BTCUSD", 500, 0.1)
```

Sources: [src/dict/order.js](), [test/dict/order.test.js]()

## Order Lifecycle

Orders go through several states during their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Created: Order factory methods
    Created --> Executing: OrderExecutor.executeOrder()
    Executing --> Rejected: Exchange rejects
    Rejected --> Retrying: If retry < max
    Retrying --> Executing
    Executing --> Open: Exchange accepts
    Open --> PriceAdjusting: adjustOpenOrdersPrice()
    PriceAdjusting --> Open
    Open --> Filled: Order matched
    Open --> Canceling: cancelOrder()
    Canceling --> Canceled
    Filled --> [*]
    Canceled --> [*]
```

Key processes in the order lifecycle:

1. **Creation**: Orders are created using factory methods in the `Order` class
2. **Execution**: `OrderExecutor.executeOrder()` sends the order to the exchange
3. **Monitoring**: The system tracks order status and applies adjustments if needed
4. **Adjustment**: `OrderExecutor.adjustOpenOrdersPrice()` may update prices for open orders
5. **Completion**: Orders are either filled or canceled

Sources: [test/modules/order/order_executor.test.js]()

## Exchange Integration

The Order Management system works with multiple exchange implementations through a common interface:

```mermaid
classDiagram
    class ExchangeInterface {
        <<interface>>
        +order(Order) ExchangeOrder
        +updateOrder(id, Order) ExchangeOrder
        +cancelOrder(id) boolean
        +cancelAll(symbol) boolean
        +getOrdersForSymbol(symbol) ExchangeOrder[]
        +findOrderById(id) ExchangeOrder
    }
    
    class Bitfinex {
        -orders Map
        -positions Map
        +order(Order) ExchangeOrder
        +calculatePrice(price, symbol) number
    }
    
    class Bitmex {
        -orders Map
        -positions Map
        +order(Order) ExchangeOrder
        +calculatePrice(price, symbol) number
    }
    
    class CoinbasePro {
        -orders Map
        -positions Map
        +order(Order) ExchangeOrder
        +calculatePrice(price, symbol) number
    }
    
    ExchangeInterface <|-- Bitfinex
    ExchangeInterface <|-- Bitmex
    ExchangeInterface <|-- CoinbasePro
```

Each exchange implementation handles:

1. **Order format translation**: Converting generic `Order` objects to exchange-specific formats
2. **Price and amount normalization**: Ensuring values match exchange requirements
3. **Order type mapping**: Mapping generic order types to exchange-specific types
4. **Error handling**: Managing exchange-specific errors and retry scenarios

Sources: [src/exchange/bitfinex.js](), [test/exchange/bitmex.test.js](), [src/exchange/coinbase_pro.js]()

## Exchange Order Watchdog

The `ExchangeOrderWatchdogListener` monitors positions and implements risk management strategies:

```mermaid
flowchart TD
    Start["onTick()"] --> GetPositions["Get positions from exchanges"]
    GetPositions --> LoopPositions["For each position"]
    LoopPositions --> CheckWatchdogs["Check configured watchdogs"]
    CheckWatchdogs --> CheckStopLoss{"stoploss?"}
    CheckStopLoss -->|Yes| RunStopLoss["stoplossWatch()"]
    CheckWatchdogs --> CheckRiskReward{"risk_reward_ratio?"}
    CheckRiskReward -->|Yes| RunRiskReward["riskRewardRatioWatchdog()"]
    CheckWatchdogs --> CheckTrailing{"trailing_stop?"}
    CheckTrailing -->|Yes| RunTrailing["trailingStoplossWatch()"]
    
    RunStopLoss --> ComparePrice["Compare current price to entry"]
    ComparePrice --> CheckLossThreshold{"Loss > threshold?"}
    CheckLossThreshold -->|Yes| ClosePosition["Close position"]
    
    RunTrailing --> CalculateProfit["Calculate current profit"]
    CalculateProfit --> CheckTargetReached{"Profit > target?"}
    CheckTargetReached -->|Yes| CreateTrailingStop["Create/update trailing stop"]
    
    RunRiskReward --> CalculateRatios["Calculate stop/target levels"]
    CalculateRatios --> SyncOrders["Create/update stop and target orders"]
```

Key watchdog features:

1. **Stop Loss**: Automatically exits positions when loss exceeds a threshold
2. **Trailing Stop**: Creates stops that follow price movements to lock in profits
3. **Risk/Reward Ratio**: Maintains proper risk/reward ratios by setting stop loss and take profit orders
4. **Position Change Monitoring**: Reacts to position changes to clean up associated orders

Sources: [src/modules/listener/exchange_order_watchdog_listener.js](), [test/modules/listener/exchange_order_watchdog_listener.test.js]()

## Risk Calculation

The system includes specialized calculators for risk management:

### StopLossCalculator

Calculates stop loss levels based on position entry prices and configured percentages.

### RiskRewardRatioCalculator

Calculates both stop loss and take profit levels to maintain a specific risk/reward ratio:

```mermaid
flowchart TD
    Start["calculateForOpenPosition()"] --> GetEntry["Get position entry price"]
    GetEntry --> DetermineSide{"Position side?"}
    DetermineSide -->|Long| CalculateLong["target = entry * (1 + target_percent/100)
stop = entry * (1 - stop_percent/100)"]
    DetermineSide -->|Short| CalculateShort["target = entry * (1 - target_percent/100)
stop = entry * (1 + stop_percent/100)"]
    CalculateLong --> ReturnValues["Return stop and target prices"]
    CalculateShort --> ReturnValues
```

The calculator also handles synchronizing existing orders with current position size and target levels.

Sources: [test/modules/order/stop_loss_calculator.test.js](), [test/modules/order/risk_reward_ratio_calculator.test.js]()

## Error Handling

The Order Management system includes robust error handling:

1. **Order retry**: Failed orders are automatically retried based on configuration
2. **Exchange communication errors**: Timeouts and API errors are handled gracefully
3. **Partial execution**: The system can handle partially filled orders
4. **Invalid parameters**: Parameter validation prevents invalid orders from being submitted

## Order Size and Price Calculation

The system provides utilities for calculating proper order sizes and prices:

- `calculateOrderAmount(price, capital)`: Calculates order amount based on capital
- `calculateNearestSize(num, tickSize)`: Rounds a number to the nearest valid size
- `getPercentDifferent(orderPrice, currentPrice)`: Calculates percent difference between prices

These utilities help ensure orders meet exchange requirements for lot sizes and price increments.

Sources: [src/utils/order_util.js](), [test/utils/order_util.test.js]()

## Integration with Position Management

The Order Management system integrates with the Position Management system through:

1. **PairStateManager**: Updates pair states when risk management triggers are hit
2. **Position monitoring**: Watches positions for changes that require order updates
3. **Order cleanup**: Cancels outstanding orders when positions are closed

This integration ensures that orders are properly managed throughout the lifecycle of trading positions.

Sources: [src/modules/listener/exchange_order_watchdog_listener.js]()

---

# Page: Risk Management

# Risk Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/dict/order.test.js](test/dict/order.test.js)
- [test/modules/order/order_executor.test.js](test/modules/order/order_executor.test.js)
- [test/modules/order/risk_reward_ratio_calculator.test.js](test/modules/order/risk_reward_ratio_calculator.test.js)
- [test/modules/order/stop_loss_calculator.test.js](test/modules/order/stop_loss_calculator.test.js)
- [test/utils/order_util.test.js](test/utils/order_util.test.js)

</details>



Risk management is a critical aspect of the crypto-trading-bot that helps protect capital while maximizing potential profits. This page documents the risk management components and features that allow traders to define stop-loss levels, take-profit targets, and manage overall trading risk. For information about the overall order management system, see [Order Management](#7).

## Overview of Risk Management Components

The risk management system consists of several interconnected components that work together to protect trading positions and manage risk exposure.

```mermaid
flowchart TD
    subgraph "Risk Management System"
        StopLossCalc["StopLossCalculator"]
        RiskRewardCalc["RiskRewardRatioCalculator"]
        OrderUtil["OrderUtil"]
    end
    
    subgraph "Position Management"
        Position["Position"]
        PairState["PairState"]
    end
    
    subgraph "Order Execution"
        OrderExec["OrderExecutor"]
        Order["Order"]
        ExchangeOrder["ExchangeOrder"]
    end
    
    Position --> StopLossCalc
    Position --> RiskRewardCalc
    StopLossCalc --> Order
    RiskRewardCalc --> Order
    OrderUtil --> Order
    Order --> OrderExec
    PairState --> OrderExec
    OrderExec --> ExchangeOrder
```

Sources: 
- [test/modules/order/stop_loss_calculator.test.js]()
- [test/modules/order/risk_reward_ratio_calculator.test.js]()
- [test/utils/order_util.test.js]()
- [test/modules/order/order_executor.test.js]()

## Stop-Loss Management

The StopLossCalculator calculates appropriate stop-loss prices based on the position's entry price and configurable risk parameters.

### Stop-Loss Price Calculation

```mermaid
sequenceDiagram
    participant Trader
    participant Calculator as "StopLossCalculator"
    participant Position as "Position"
    participant Tickers as "Tickers"
    participant Order as "Order"
    
    Trader->>Calculator: calculateForOpenPosition(exchange, position, options)
    Calculator->>Tickers: get current price
    Tickers-->>Calculator: current ticker
    Calculator->>Position: get position details
    Position-->>Calculator: side, entry, amount
    Calculator->>Calculator: calculate stop price based on percentage risk
    Calculator-->>Trader: stop price
    Trader->>Order: createStopLossOrder(symbol, amount, price)
```

For long positions, the stop-loss is set below the entry price:
```
stopPrice = entryPrice * (1 - (percent / 100))
```

For short positions, the stop-loss is set above the entry price:
```
stopPrice = entryPrice * (1 + (percent / 100))
```

The default stop-loss percentage is 3%, but this can be configured.

Sources:
- [test/modules/order/stop_loss_calculator.test.js:9-28]()
- [test/modules/order/stop_loss_calculator.test.js:30-42]()

## Risk/Reward Ratio Management

The RiskRewardRatioCalculator calculates both stop-loss and take-profit (target) orders based on configurable risk/reward ratios.

### Risk/Reward Order Calculation

```mermaid
flowchart TD
    Position["Position(symbol, side, amount, profit, createdAt, entry)"]
    
    subgraph "RiskRewardRatioCalculator"
        Calculate["calculateForOpenPosition(position, options)"]
        Sync["syncRatioRewardOrders(position, orders, options)"]
        Create["createRiskRewardOrdersOrders(position, orders, options)"]
    end
    
    subgraph "Risk Parameters"
        StopPercent["stop_percent (default: 3%)"]
        TargetPercent["target_percent (default: 6%)"]
    end
    
    Position --> Calculate
    StopPercent --> Calculate
    TargetPercent --> Calculate
    Calculate --> |"return {stop, target}"| Sync
    Sync --> |"Create/Update Orders"| Create
    Create --> |"Return executable orders"| OrderExecution
```

For long positions:
- Stop-loss: `entryPrice * (1 - (stopPercent / 100))`
- Take-profit target: `entryPrice * (1 + (targetPercent / 100))`

For short positions:
- Stop-loss: `entryPrice * (1 + (stopPercent / 100))`
- Take-profit target: `entryPrice * (1 - (targetPercent / 100))`

The calculator can both create new orders and update existing ones to match current risk parameters.

Sources:
- [test/modules/order/risk_reward_ratio_calculator.test.js:8-40]()
- [test/modules/order/risk_reward_ratio_calculator.test.js:121-159]()
- [test/modules/order/risk_reward_ratio_calculator.test.js:200-232]()

## Position Sizing and Order Amount Calculation

The system provides utilities to calculate appropriate position sizes based on capital allocation and risk parameters.

```mermaid
flowchart LR
    OrderUtil["OrderUtil"]
    
    subgraph "Position Sizing Functions"
        CalcAmount["calculateOrderAmount(price, capital)"]
        CalcSize["calculateNearestSize(amount, exchangeStepSize)"]
    end
    
    OrderUtil --> CalcAmount
    CalcAmount --> CalcSize
    CalcSize --> |"Final order amount"| Order
```

The position size is calculated using:
```
orderAmount = capital / price
```

This amount is then adjusted to respect the exchange's minimum increment size (step size) using:
```
nearestSize = Math.floor(amount / stepSize) * stepSize
```

Sources:
- [test/utils/order_util.test.js:7-9]()
- [test/utils/order_util.test.js:67-75]()

## Order Execution and Retry Mechanism

The OrderExecutor handles the execution of orders, with built-in retry logic for failed order placements.

### Order Execution Flow

```mermaid
sequenceDiagram
    participant Service as "Trading Service"
    participant Executor as "OrderExecutor"
    participant Exchange as "Exchange API"
    
    Service->>Executor: executeOrder(exchange, order)
    Executor->>Exchange: place order
    alt Order placed successfully
        Exchange-->>Executor: order confirmation
        Executor-->>Service: return order result
    else Order failed
        Exchange-->>Executor: error response
        loop retry < config.retry
            Executor->>Exchange: retry order placement
            Exchange-->>Executor: order confirmation
            Executor-->>Service: return order result
        end
    end
    
    Note over Executor,Exchange: Retry count and delay between retries are configurable
```

The retry mechanism attempts to place a failed order multiple times:
- Configuration parameter: `order.retry` (default: 3)
- Delay between retries: `order.retry_ms` (default: 1000ms)

Sources:
- [test/modules/order/order_executor.test.js:10-57]()
- [test/modules/order/order_executor.test.js:59-136]()
- [test/modules/order/order_executor.test.js:138-226]()

## Order Types and Creation

The Order module provides various order creation methods to support risk management.

### Key Order Types for Risk Management

| Order Type | Function | Purpose |
|------------|----------|---------|
| Stop-Loss | `createStopLossOrder()` | Limit losses on positions |
| Take-Profit | `createLimitPostOnlyOrder()` | Lock in profits at target price |
| Close | `createCloseOrderWithPriceAdjustment()` | Close position with price adjustment |
| Market | `createMarketOrder()` | Immediate execution at current price |
| Retry | `createRetryOrder()` | Retry failed order placement |

Sources:
- [test/dict/order.test.js:5-105]()

## Price Adjustment Mechanism

The system can automatically adjust order prices based on current market conditions to ensure execution.

```mermaid
flowchart TD
    OrderExecutor["OrderExecutor"]
    
    subgraph "Price Adjustment"
        AdjustPrice["adjustOpenOrdersPrice()"]
        GetCurrentPrice["getCurrentPrice()"]
    end
    
    subgraph "Order Management"
        RunningOrders["runningOrders tracking"]
        UpdateOrder["updateOrder()"]
        RecreateOrder["recreate canceled orders"]
    end
    
    OrderExecutor --> AdjustPrice
    AdjustPrice --> GetCurrentPrice
    GetCurrentPrice --> UpdateOrder
    UpdateOrder --> |"If order canceled"| RecreateOrder
    RunningOrders --> AdjustPrice
    AdjustPrice --> RunningOrders
```

The price adjustment mechanism:
1. Checks all open orders for positions
2. Gets current market price
3. Updates order prices to match market conditions
4. Recreates orders if they were canceled during update
5. Cleans up tracking for outdated orders (after 180 minutes)

Sources:
- [test/modules/order/order_executor.test.js:228-276]()
- [test/modules/order/order_executor.test.js:278-330]()
- [test/modules/order/order_executor.test.js:332-464]()

## Order Error Handling

The system provides robust error handling for order execution failures, including:

1. Automatic retries for failed orders
2. Logging of order errors
3. Recreation of canceled orders
4. Clean-up of stale orders

```mermaid
flowchart TD
    OrderExec["OrderExecutor"]
    
    subgraph "Error Handling"
        Retry["Retry failed orders"]
        RecreateOrders["Recreate canceled orders"]
        CleanupStale["Clean up stale orders"]
    end
    
    OrderExec --> Retry
    OrderExec --> RecreateOrders
    OrderExec --> CleanupStale
    
    Retry --> |"Max retries exceeded"| LogError["Log error and abort"]
    RecreateOrders --> |"Recreation failed"| LogError
```

Sources:
- [test/modules/order/order_executor.test.js:332-464]()
- [test/modules/order/order_executor.test.js:138-226]()

## Configuration Options

Risk management can be configured through several parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `order.retry` | 3 | Number of retry attempts for failed orders |
| `order.retry_ms` | 1000 | Delay in milliseconds between retry attempts |
| `stop_percent` | 3 | Default stop-loss percentage from entry |
| `target_percent` | 6 | Default take-profit percentage from entry |

These parameters can be adjusted based on trading strategy and risk tolerance.

Sources:
- [test/modules/order/order_executor.test.js:25-28]()
- [test/modules/order/risk_reward_ratio_calculator.test.js:16-19]()
- [test/modules/order/stop_loss_calculator.test.js:21-27]()

## Summary

The risk management system provides comprehensive tools to protect trading capital through:

1. Automatic stop-loss calculation and placement
2. Risk/reward ratio management for balanced trade outcomes
3. Position sizing appropriate to account size
4. Order execution with retry mechanism
5. Price adjustment to ensure order execution in volatile markets

By properly configuring these risk management parameters, traders can achieve more consistent results while protecting their capital from significant drawdowns.

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/base.html.twig](templates/base.html.twig)
- [templates/candle_stick_export.html.twig](templates/candle_stick_export.html.twig)
- [templates/layout.html.twig](templates/layout.html.twig)
- [templates/logs.html.twig](templates/logs.html.twig)
- [templates/signals.html.twig](templates/signals.html.twig)
- [web/static/favicon.ico](web/static/favicon.ico)

</details>



The Web Interface subsystem provides a browser-based user interface for monitoring and controlling the crypto trading bot. It allows users to view market data, manage trading pairs, track orders and positions, analyze signals, and perform backtesting without requiring command-line interaction. This page documents the architecture, components, and functionality of the web interface.

## Architecture Overview

The web interface is built using a server-side rendering approach with Twig templates. The system uses a simple HTTP server to expose various views that display data from the bot's core components. The interface follows a consistent layout pattern across all views.

### Web Interface Architecture Diagram

```mermaid
graph TD
    subgraph "HTTP Server"
        httpModule["HTTP Module<br>modules/http.js"]
        twig["Twig Template Engine"]
        staticAssets["Static Assets<br>/web/static"]
    end
    
    subgraph "Templates"
        layoutTemplate["Layout Template<br>layout.html.twig"]
        baseTemplate["Dashboard Template<br>base.html.twig"]
        tradesTemplate["Trades Template"]
        pairsTemplate["Pairs Template"]
        ordersTemplate["Orders Template"]
        signalsTemplate["Signals Template<br>signals.html.twig"]
        candlesTemplate["Candles Template<br>candle_stick_export.html.twig"]
        backtestTemplate["Backtest Template"]
        logsTemplate["Logs Template<br>logs.html.twig"]
    end
    
    subgraph "Data Sources"
        tickerRepo["Ticker Repository"]
        candleRepo["Candlestick Repository"]
        signalRepo["Signal Repository"]
        orderRepo["Order Repository"]
        positionRepo["Position Repository"]
        logRepo["Log Repository"]
    end
    
    httpModule --> twig
    twig --> layoutTemplate
    
    layoutTemplate --> baseTemplate
    layoutTemplate --> tradesTemplate
    layoutTemplate --> pairsTemplate
    layoutTemplate --> ordersTemplate
    layoutTemplate --> signalsTemplate
    layoutTemplate --> candlesTemplate
    layoutTemplate --> backtestTemplate
    layoutTemplate --> logsTemplate
    
    tickerRepo --> baseTemplate
    candleRepo --> baseTemplate
    candleRepo --> candlesTemplate
    candleRepo --> backtestTemplate
    
    signalRepo --> signalsTemplate
    orderRepo --> tradesTemplate
    orderRepo --> ordersTemplate
    positionRepo --> tradesTemplate
    logRepo --> logsTemplate
    
    httpModule --> staticAssets
```

Sources: [templates/layout.html.twig:1-133](), [templates/base.html.twig:1-139]()

## Navigation and Layout

All views in the web interface share a common layout defined in the layout.html.twig template. This provides a consistent header with navigation links, a content area, and a footer with version information.

### Main Navigation Structure

```mermaid
graph LR
    subgraph "Top Navigation"
        dashboard["Dashboard"]
        trades["Trades"]
        pairs["Pairs"]
        orders["Orders"]
        signals["Signals"]
        candles["Candles"]
        backtest["Backtest"]
        logs["Logs"]
        desks["Desks▼"]
    end
    
    subgraph "Desks Dropdown"
        desk1["Desk 1"]
        desk2["Desk 2"]
        desk1FS["Desk 1 Fullscreen"]
        desk2FS["Desk 2 Fullscreen"]
    end
    
    desks --> desk1
    desks --> desk2
    desks --> desk1FS
    desks --> desk2FS
```

Sources: [templates/layout.html.twig:33-93]()

## Available Views

The web interface provides several specialized views for different aspects of the trading bot.

### Dashboard View

The dashboard is the main view of the web interface, displaying a comprehensive table of trading pairs with their current prices, 24-hour changes, and various technical indicators across different time periods.

Key features:
- Symbol list with links to TradingView charts
- Current price and 24-hour percentage change
- Technical indicators for multiple time periods including:
  - Trend direction (EMA 55/200)
  - SMA (200/50)
  - EMA (200/55)
  - RSI
  - CCI
  - Stochastic RSI
  - Awesome Oscillator
  - MACD
  - MFI
  - Bollinger Bands percentage

The dashboard provides visual indicators (up/down arrows, color-coded values) to quickly identify market conditions for each pair.

Sources: [templates/base.html.twig:1-139]()

### Signals View

The signals view shows a table of trading signals generated by various strategies, including:
- Exchange
- Symbol (with links to TradingView charts)
- Signal side (long/short/close)
- Strategy name
- Signal timestamp
- Current state
- Additional options

This view allows traders to monitor which strategies are generating signals for particular pairs.

Sources: [templates/signals.html.twig:1-81]()

### Logs View

The logs view displays system logs with filtering capabilities:
- Displays logs with different levels (debug, info, error)
- Provides filters to exclude specific log levels
- Shows timestamp and formatted message content

This view is useful for troubleshooting and monitoring system activity.

Sources: [templates/logs.html.twig:1-92]()

### Candles Tool

The candles tool provides functionality for exporting and importing candlestick data:
- Export form with options for:
  - Pair selection
  - Candle period (1m, 5m, 15m, 1h, 4h)
  - Including/excluding metadata
  - Time range selection
- Import form for JSON data
- Preview of exported candles in both JSON and tabular format

This tool is particularly useful for backtesting and data analysis purposes.

Sources: [templates/candle_stick_export.html.twig:1-168]()

### Other Views

Additional views available in the navigation but not shown in the provided files include:
- Trades view (for monitoring open and historical trades)
- Pairs management (for configuring which pairs to trade)
- Orders view (for tracking current and past orders)
- Backtesting interface (for testing strategies against historical data)
- Desks view (for customized monitoring dashboards)

## Integration with Core Components

The web interface interacts with various core components of the trading bot, as shown in the following diagram:

```mermaid
flowchart TD
    subgraph "Web Interface"
        httpServer["HTTP Server<br>modules/http.js"]
        dashboardView["Dashboard View"]
        tradesView["Trades View"]
        pairsView["Pairs Management"]
        signalsView["Signals View"]
        backtestView["Backtesting"]
    end
    
    subgraph "Core Systems"
        tickerService["Ticker Service"]
        candleService["Candlestick Service"]
        strategyManager["Strategy Manager"]
        orderExecutor["Order Executor"]
        exchangeManager["Exchange Manager"]
        signalRepository["Signal Repository"]
        logRepository["Log Repository"]
    end
    
    tickerService --> dashboardView
    candleService --> dashboardView
    candleService --> backtestView
    
    strategyManager --> signalsView
    signalRepository --> signalsView
    
    orderExecutor --> tradesView
    exchangeManager --> tradesView
    
    dashboardView --> orderExecutor
    pairsView --> strategyManager
    backtestView --> strategyManager
    
    logRepository --> httpServer
```

Sources: [templates/base.html.twig:57-117](), [templates/signals.html.twig:48-67]()

## Technical Implementation

The web interface is implemented using the following technologies:

1. **Server-side**:
   - Node.js HTTP server
   - Twig template engine for server-side rendering
   - Service locator pattern for accessing bot components

2. **Front-end**:
   - AdminLTE Bootstrap-based UI framework
   - jQuery for DOM manipulation
   - Font Awesome icons
   - Various JavaScript libraries (Chosen for select boxes, etc.)

3. **Static Assets**:
   - CSS stylesheets in /web/static/css/
   - JavaScript files in /web/static/js/
   - Images including favicon in /web/static/img/

### HTTP Routes

The interface exposes several routes that map to the different views:

| Route | View | Purpose |
|-------|------|---------|
| / | Dashboard | Main dashboard with technical indicators |
| /trades | Trades | View and manage trades |
| /pairs | Pairs | Configure trading pairs |
| /orders | Orders | Monitor and manage orders |
| /signals | Signals | View trading signals |
| /tools/candles | Candles | Export/import candlestick data |
| /backtest | Backtest | Run strategy backtests |
| /logs | Logs | View system logs |
| /desks/{id} | Desk | Custom monitoring dashboards |
| /desks/{id}/fullscreen | Desk Fullscreen | Fullscreen desk view |
| /tradingview/{exchange}:{symbol} | TradingView | TradingView chart integration |

Sources: [templates/layout.html.twig:44-70]()

## User Interaction Flow

The typical user interaction flow through the web interface is illustrated in the following diagram:

```mermaid
stateDiagram-v2
    [*] --> Dashboard
    Dashboard --> TradingView: View Chart
    Dashboard --> Pairs: Configure Pairs
    Pairs --> Dashboard: After Configuration
    Dashboard --> Signals: View Signals
    Signals --> TradingView: Check Signal on Chart
    Dashboard --> Trades: Monitor Positions
    Trades --> Orders: View Related Orders
    Dashboard --> Backtest: Test Strategy
    Backtest --> Candles: Export/Import Data
    Backtest --> Dashboard: After Testing
    Dashboard --> Logs: Troubleshoot Issues
    Logs --> Dashboard: After Resolution
```

## Customization

The web interface can be customized in several ways:

1. **Desk Views**: Create custom monitoring dashboards for specific use cases
2. **Timeframes**: Change the periods shown in the dashboard (defaults to standard intervals)
3. **Style**: Modify the CSS to customize the appearance

## Technical Notes

- The interface updates data by page refreshes; there is no real-time WebSocket update functionality in the current implementation
- TradingView chart integration provides more detailed technical analysis capabilities
- The system automatically displays Node.js version, memory usage, and uptime in the footer

Sources: [templates/layout.html.twig:105-107]()

## Related Pages

For more information about the backend systems that provide data to the web interface, see:
- [Technical Analysis System](#5)
- [Trading Strategies](#6)
- [Order Management](#7)
- [Exchange Integrations](#4)

---

# Page: Dashboard

# Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/base.html.twig](templates/base.html.twig)
- [web/static/favicon.ico](web/static/favicon.ico)

</details>



The Dashboard is the primary user interface for the crypto-trading-bot, providing real-time monitoring of trading pairs across multiple exchanges and time periods. It offers a comprehensive view of technical indicators to help traders evaluate market conditions and make informed decisions.

For information about managing specific trading pairs, see [Pairs Management](#8.2). For details on monitoring active trades, see [Trades View](#8.3).

## 1. Dashboard Overview

The Dashboard presents a tabular view of trading pairs with their current prices, 24-hour price changes, and a comprehensive set of technical indicators across multiple time periods. This allows traders to analyze market conditions at a glance and identify potential trading opportunities.

```mermaid
flowchart TB
    subgraph "Dashboard Interface"
        dashboard["Dashboard View"]
        symbolCol["Symbol Column"]
        priceCol["Price Column"]
        change24Col["24h Change Column"]
        
        subgraph "Technical Indicators"
            trendDir["Trend Direction\n(EMA 55/200)"]
            smaCol["SMA 200/50"]
            emaCol["EMA 200/55"]
            rsiCol["RSI"]
            cciCol["CCI"]
            srsiCol["Stoch RSI"]
            aoCol["AO"]
            macdCol["MACD"]
            mfiCol["MFI"]
            bbCol["Bollinger Bands"]
        end
        
        dashboard --> symbolCol
        dashboard --> priceCol
        dashboard --> change24Col
        dashboard --> trendDir
        dashboard --> smaCol
        dashboard --> emaCol
        dashboard --> rsiCol
        dashboard --> cciCol
        dashboard --> srsiCol
        dashboard --> aoCol
        dashboard --> macdCol
        dashboard --> mfiCol
        dashboard --> bbCol
    end
```

Sources: [templates/base.html.twig:26-119]()

## 2. Architecture and Data Flow

The Dashboard integrates with multiple components of the crypto-trading-bot to display relevant market data and technical analysis. The following diagram illustrates how data flows from various sources to the Dashboard.

```mermaid
flowchart LR
    subgraph "Data Sources"
        ticker["Ticker Service"]
        candle["Candlestick Service"]
        ta["Technical Analysis\nutils/technical_analysis.js"]
    end
    
    subgraph "Web Server"
        http["HTTP Server\nmodules/http.js"]
        dataFormatter["Data Formatter"]
        templateRenderer["Twig Template Renderer"]
    end
    
    subgraph "Dashboard View"
        baseTemplate["base.html.twig"]
        symbolsDisplay["Symbols Display"]
        indicatorsDisplay["Technical Indicators Display"]
        periodsDisplay["Time Periods Display"]
    end
    
    ticker --> http
    candle --> ta
    ta --> http
    
    http --> dataFormatter
    dataFormatter --> templateRenderer
    templateRenderer --> baseTemplate
    
    baseTemplate --> symbolsDisplay
    baseTemplate --> indicatorsDisplay
    baseTemplate --> periodsDisplay
```

Sources: [templates/base.html.twig:1-139]()

## 3. Key Features

### 3.1 Multi-Period Analysis

The Dashboard allows viewing technical indicators across multiple time periods simultaneously, enabling comparison of short-term and long-term market trends. Time periods are displayed as columns, with each column containing the full set of technical indicators for that period.

```
Periods typically include: 1m, 5m, 15m, 1h, 4h, 1d
```

Sources: [templates/base.html.twig:31-33]()

### 3.2 TradingView Integration

The Dashboard provides direct links to TradingView charts for each trading pair, allowing for more detailed technical analysis.

```
Symbol column includes links to /tradingview/<exchange>:<symbol> for each pair
```

Sources: [templates/base.html.twig:60]()

### 3.3 Visual Indicators and Alerts

The Dashboard uses visual cues (icons and text colors) to quickly highlight important market conditions:

- Trend direction indicators (up/down arrows)
- Overbought/oversold highlighting for oscillators (RSI, CCI, MFI)
- Highlighted crossovers for trend indicators (MACD, AO)
- Blinking indicators for recent signal changes

Sources: [templates/base.html.twig:64-114]()

## 4. Technical Indicators Displayed

The Dashboard provides a comprehensive set of technical indicators for each trading pair. Here's a detailed explanation of each indicator and how it's visualized:

| Indicator | Description | Visual Representation |
|-----------|-------------|------------------------|
| Trend Direction | Shows if price is in uptrend (EMA 55 > EMA 200) or downtrend (EMA 55 < EMA 200) | Up/down arrow icon |
| SMA 200/50 | Simple Moving Averages (200 and 50 periods) | Up/down arrows indicating if price is above/below each SMA |
| EMA 200/55 | Exponential Moving Averages (200 and 55 periods) | Up/down arrows indicating if price is above/below each EMA |
| RSI | Relative Strength Index (measures overbought/oversold conditions) | Numeric value with color coding (0-100) |
| CCI | Commodity Channel Index (identifies cyclical trends) | Numeric value with color coding |
| SRSI | Stochastic RSI (momentum oscillator) | Circle icon with color coding |
| AO | Awesome Oscillator (measures market momentum) | Arrow showing trend with blink effect on recent crossovers |
| MACD | Moving Average Convergence Divergence | Arrow showing trend with blink effect on recent crossovers |
| MFI | Money Flow Index (volume-weighted RSI) | Numeric value with color coding (0-100) |
| BB | Bollinger Bands (% position within bands) | Percentage value with color coding |

Sources: [templates/base.html.twig:42-114]()

## 5. Data Structure and Processing

The Dashboard relies on a specific data structure for rendering. The following diagram illustrates the structure of the data passed to the template:

```mermaid
classDiagram
    class DashboardViewModel {
        +Array periods
        +Array rows
    }
    
    class Row {
        +String symbol
        +String exchange
        +Object ticker
        +Number percentage_change
        +Object ta
    }
    
    class Ticker {
        +Number bid
        +Number ask
        +Number volume
    }
    
    class TechnicalAnalysis {
        +Object periods
    }
    
    class PeriodAnalysis {
        +Object ema_55
        +Object ema_200
        +Object sma_50
        +Object sma_200
        +Object rsi
        +Object cci
        +Object stoch_rsi
        +Object ao
        +Object macd
        +Object mfi
        +Object bollinger_bands
    }
    
    class Indicator {
        +Number/Object value
        +String trend
        +Number crossed
        +Number crossed_index
    }
    
    DashboardViewModel --> "many" Row
    Row --> "1" Ticker
    Row --> "1" TechnicalAnalysis
    TechnicalAnalysis --> "many" PeriodAnalysis
    PeriodAnalysis --> "many" Indicator
```

Sources: [templates/base.html.twig:31-117]()

## 6. Color Coding System

The Dashboard uses a consistent color-coding system to help quickly identify market conditions and indicator values:

| Element | Condition | Representation |
|---------|-----------|----------------|
| 24h Price Change | Positive | Green text |
| 24h Price Change | Negative | Red text |
| Trend Direction | Uptrend | Green up arrow |
| Trend Direction | Downtrend | Red down arrow |
| RSI | >= 70 | Red (potentially overbought) |
| RSI | <= 30 | Green (potentially oversold) |
| RSI | 30-50 | Yellow (neutral to bullish) |
| RSI | 50-70 | Orange (neutral to bearish) |
| CCI | >= 100 | Red (potentially overbought) |
| CCI | <= -100 | Green (potentially oversold) |
| Bollinger Bands | >= 95% | Red (near upper band) |
| Bollinger Bands | <= 5% | Green (near lower band) |
| MFI | >= 80 | Red (potentially overbought) |
| MFI | <= 20 | Green (potentially oversold) |

Sources: [templates/base.html.twig:60-114]()

## 7. User Interaction

The Dashboard enhances user interaction with several features:

### 7.1 Tooltip Information

Many elements on the dashboard include tooltips providing additional information when hovered over, such as:

- Exact SMA/EMA values for moving averages
- Timing information for oscillator crossovers
- Stochastic RSI values

```javascript
// JavaScript for enabling tooltips
$(function () {
    $('[data-toggle="tooltip"]').tooltip()
})
```

Sources: [templates/base.html.twig:134-138]()

### 7.2 TradingView Integration

Clicking on a trading pair symbol opens the TradingView chart for that specific pair, enabling deeper analysis.

Sources: [templates/base.html.twig:60]()

## 8. Integration with Other Components

The Dashboard integrates with several other components of the crypto-trading-bot:

```mermaid
flowchart TB
    subgraph "Data Sources"
        tickerService["Ticker Service"]
        candleService["Candlestick Service"]
        taService["Technical Analysis Service"]
    end
    
    subgraph "Web Interface"
        httpServer["HTTP Server\nmodules/http.js"]
        dashboard["Dashboard\nbase.html.twig"]
        tradesView["Trades View"]
        pairsManagement["Pairs Management"]
        tradingView["TradingView Charts"]
    end
    
    tickerService -->|"Price & Volume Data"| httpServer
    candleService -->|"Historical Candles"| taService
    taService -->|"Indicator Calculations"| httpServer
    
    httpServer -->|"Renders Template"| dashboard
    dashboard -->|"Click Symbol"| tradingView
    dashboard -.->|"Navigate to"| tradesView
    dashboard -.->|"Navigate to"| pairsManagement
```

Sources: [templates/base.html.twig:1-139]()

## 9. Implementation Details

The Dashboard is implemented as a Twig template (`base.html.twig`) that renders HTML with embedded JavaScript for interactive features. The template iterates through periods and trading pairs to generate the tabular view.

Key implementation patterns include:

1. Nested loops for rendering periods and indicators
2. Conditional CSS classes for status visualization
3. FontAwesome icons for visual indicators
4. Bootstrap styling for responsive layout
5. Data-toggle attributes for tooltips

Sources: [templates/base.html.twig:1-139]()

## 10. Summary

The Dashboard provides a comprehensive overview of market conditions across multiple trading pairs and time periods. Its primary purpose is to help traders quickly identify potential trading opportunities by visualizing key technical indicators in an easy-to-scan tabular format.

By utilizing visual indicators, color coding, and interactive features, the Dashboard enables efficient market analysis without requiring users to navigate to multiple screens or manually calculate technical indicators.

---

# Page: Pairs Management

# Pairs Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/pairs/pairs_http.js](src/modules/pairs/pairs_http.js)
- [templates/pairs.html.twig](templates/pairs.html.twig)
- [web/static/js/pairs.js](web/static/js/pairs.js)

</details>



## Overview

The Pairs Management interface is a central component of the crypto trading bot's web interface, allowing users to view and manage all configured trading pairs across exchanges. This page enables monitoring of pair states, capital allocations, applied strategies, and provides the ability to manually execute trades when needed.

For information about the general web interface, see [Web Interface](#8), and for details on monitoring active trades, see [Trades View](#8.3).

Sources: [templates/pairs.html.twig:1-123]()

## Key Features

The Pairs Management interface provides the following key features:

- View all configured trading pairs across multiple exchanges
- See pairs' current state (trading or watching)
- View capital allocation for each trading pair
- Monitor applied trading and watching strategies
- Filter pairs by exchange, state, or strategy
- Manually trigger long/short trades or close positions
- View and cancel active processes

Sources: [templates/pairs.html.twig:39-107]()

## Interface Structure

### Pairs Table

The Pairs Management interface is centered around a table that displays all configured pairs with detailed information:

| Column | Description |
|--------|-------------|
| E | Exchange icon |
| Symbol | Trading pair symbol (clickable to open TradingView chart) |
| State | Trading (cart icon) or Watch only (eye icon) |
| Capital | Allocated capital in quote currency, base currency, and percentage |
| Strategies Watch | Strategies configured for watching this pair |
| Strategies Trade | Strategies configured for trading this pair |
| Options | Configured watchdogs and other options |
| Process | Current process state, if any |
| Action | Buttons for manual trading actions |

Sources: [templates/pairs.html.twig:50-62](), [templates/pairs.html.twig:66-109]()

## System Architecture

The Pairs Management functionality involves several components working together to display and manage trading pairs:

```mermaid
flowchart TD
    subgraph "Web Interface"
        pairsPage["Pairs HTML Page\n(pairs.html.twig)"]
        pairsJS["Pairs JavaScript\n(pairs.js)"]
    end
    
    subgraph "Backend"
        pairsHttp["PairsHttp\n(pairs_http.js)"]
        pairStateManager["PairStateManager"]
        exchangeManager["ExchangeManager"]
        eventEmitter["EventEmitter"]
    end
    
    subgraph "Data Sources"
        instances["Instance Symbols\n(Configuration)"]
        positions["Exchange Positions"]
        pairStates["Pair States"]
    end
    
    pairsPage -->|"Filter Request"| pairsJS
    pairsPage -->|"Action Request\n(long/short/close)"| pairsHttp
    
    pairsHttp -->|"getTradePairs()"| instances
    pairsHttp -->|"getPosition()"| exchangeManager
    exchangeManager -->|"Fetch Positions"| positions
    pairsHttp -->|"get()"| pairStateManager
    pairStateManager -->|"Access States"| pairStates
    
    pairsHttp -->|"update()"| pairStateManager
    pairsHttp -->|"emit('tick_ordering')"| eventEmitter
```

Sources: [src/modules/pairs/pairs_http.js:1-72]()

## Data Flow

When accessing the Pairs Management page, the following data flow occurs:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI"
    participant PairsHttp
    participant ExchangeManager
    participant PairStateManager
    participant EventEmitter
    
    User->>WebUI: Access Pairs Page
    WebUI->>PairsHttp: Request pairs data
    PairsHttp->>ExchangeManager: getPosition() for each symbol
    ExchangeManager-->>PairsHttp: Return position data
    PairsHttp->>PairStateManager: get() state for each pair
    PairStateManager-->>PairsHttp: Return pair states
    PairsHttp-->>WebUI: Return formatted pairs data
    WebUI-->>User: Display pairs table
    
    User->>WebUI: Click trade action (long/short/close)
    WebUI->>PairsHttp: triggerOrder(exchange, symbol, action)
    PairsHttp->>PairStateManager: update(exchange, symbol, side, options)
    PairsHttp->>EventEmitter: emit('tick_ordering')
    EventEmitter-->>WebUI: Order processing started
    WebUI-->>User: Display processing state
```

Sources: [src/modules/pairs/pairs_http.js:11-58](), [src/modules/pairs/pairs_http.js:60-71]()

## Pair Data Structure

The Pairs Management system works with a specific data structure for each trading pair, which integrates information from multiple sources:

```mermaid
classDiagram
    class PairData {
        exchange: string
        symbol: string
        watchdogs: object[]
        is_trading: boolean
        has_position: boolean
        trade_capital: number
        trade_currency_capital: number
        trade_balance_percent: number
        strategies: object[]
        strategies_trade: object[]
        weight: number
        strategy_names: string[]
        process: string
    }
    
    class PairStateManager {
        get(exchange, symbol)
        update(exchange, symbol, side, options)
    }
    
    class ExchangeManager {
        getPosition(exchange, symbol)
    }
    
    PairData ..> PairStateManager: state data
    PairData ..> ExchangeManager: position data
```

Sources: [src/modules/pairs/pairs_http.js:24-37]()

## Using the Pairs Management Interface

### Filtering Pairs

The Pairs Management interface includes a search box that allows filtering the displayed pairs by various criteria:

1. Exchange name
2. Trading state (watch/trade)
3. Strategy names

As you type in the filter box, the table will dynamically update to show only matching pairs.

Sources: [web/static/js/pairs.js:1-32](), [templates/pairs.html.twig:36]()

### Trading Actions

For pairs configured with trading capital, the interface provides buttons to execute manual trades:

1. **Long position**:
   - **Limit Long**: Opens a limit order to go long
   - **Market Long**: Opens a market order to go long (executes immediately)

2. **Short position**:
   - **Limit Short**: Opens a limit order to go short
   - **Market Short**: Opens a market order to go short (executes immediately)

3. **Close position**:
   - **Limit Close**: Places a limit order to close the position
   - **Market Close**: Places a market order to close the position (executes immediately)

4. **Cancel**: If a process is active, allows cancellation of the pending action

These buttons trigger the `triggerOrder` method in the `PairsHttp` class, which updates the pair state and initiates the order processing.

Sources: [templates/pairs.html.twig:86-102](), [src/modules/pairs/pairs_http.js:60-71]()

## Implementation Details

### PairsHttp Class

The `PairsHttp` class is the core backend component that handles pair data retrieval and order processing:

```javascript
// Constructor dependencies
constructor(instances, exchangeManager, pairStateManager, eventEmitter)

// Methods
async getTradePairs()     // Returns formatted pair data for the UI
async triggerOrder(exchangeName, symbol, action)  // Initiates trading actions
```

The `getTradePairs` method aggregates data from multiple sources:
1. Configuration data from `instances.symbols`
2. Current position data from `exchangeManager.getPosition()`
3. Pair state from `pairStateManager.get()`

It then constructs a comprehensive data object for each pair that includes all necessary information for display in the UI.

The `triggerOrder` method handles manual trading actions by:
1. Processing the action type (long, short, close, with market or limit)
2. Updating the pair state through `pairStateManager.update()`
3. Triggering the order execution via `eventEmitter.emit('tick_ordering')`

Sources: [src/modules/pairs/pairs_http.js:3-72]()

## Statistics and Summary Data

The Pairs Management interface provides a summary of key statistics at the top of the page:

- **Trading**: Number of pairs currently configured for trading
- **Positions**: Number of pairs with open positions
- **Total Pairs**: Total number of configured pairs

This allows for a quick overview of your current trading operations.

Sources: [templates/pairs.html.twig:40-42]()

## Troubleshooting

If a pair is not showing the expected state or actions:

1. Check if the pair is properly configured in your configuration file
2. Verify that the exchange connection is working properly
3. Check if the pair has the correct capital allocation for trading
4. Look for any active processes that might be affecting the pair state

For pairs with active processes, the "Process" column will show the current state, and you can use the "Cancel" button to stop the current process if needed.

Sources: [templates/pairs.html.twig:47](), [templates/pairs.html.twig:100-101]()

---

# Page: Trades View

# Trades View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/trades.html.twig](templates/trades.html.twig)
- [web/static/js/trades.js](web/static/js/trades.js)
- [web/static/js/trades.vue](web/static/js/trades.vue)

</details>



## Purpose and Scope

The Trades View provides a real-time interface for monitoring active positions and orders across all configured exchanges. This page displays essential trading data in two primary tables, allowing traders to track their positions' performance and order status while providing quick access to trade management functions.

For information about general dashboard functionality, see [Dashboard](#8.1). For managing trading pairs, see [Pairs Management](#8.2).

## Trades View Architecture

The Trades View is built using a Vue.js single-file component architecture which periodically polls the backend for updated trade information.

### Component Structure

```mermaid
graph TD
    A["HTTP Server"] --> B["trades.html.twig"]
    B --> C["trades.js"]
    C --> D["trades.vue Component"]
    D <--> E["/trades.json API"]
    E <--> F["Trading System Backend"]
```

Sources: [templates/trades.html.twig:1-46](), [web/static/js/trades.js:1-32](), [web/static/js/trades.vue:1-211]()

### Data Flow Sequence

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant Twig as "trades.html.twig"
    participant Vue as "trades.vue Component"
    participant API as "/trades.json API"
    participant System as "Trading System"
    
    User->>Twig: Request Trades View
    Twig->>User: Load page with Vue mount point
    User->>Vue: Initialize Vue component
    Vue->>API: fetchPageAsJson()
    API->>System: Query positions and orders
    System-->>API: Return current data
    API-->>Vue: JSON response
    Vue-->>User: Render positions and orders tables
    
    loop Every 3 seconds
        Vue->>API: fetchPageAsJson()
        API->>System: Query latest positions/orders
        System-->>API: Return updated data
        API-->>Vue: JSON response
        Vue-->>User: Update UI with transitions
    end
```

Sources: [web/static/js/trades.vue:150-163](), [web/static/js/trades.vue:189-192]()

## Positions Table

The Positions Table displays all currently open trading positions across all configured exchanges. Each position entry contains critical trading information and trade management options.

### Available Fields

| Field | Description |
|-------|-------------|
| E | Exchange identifier (displayed as an icon) |
| Symbol | Trading pair symbol with link to TradingView chart |
| Amount | Position size (green for long positions, red for short positions) |
| Currency | Current position value and profit/loss in currency |
| Profit | Percentage profit/loss (green for profit, red for loss) |
| Entry | Entry price of the position |
| Updated | Timestamp of last position update |
| Created | Timestamp when position was opened |
| S | Side indicator (up arrow for long, down arrow for short) |
| A | Action buttons (close position) |

Sources: [web/static/js/trades.vue:9-25](), [web/static/js/trades.vue:26-74]()

### Position Management

The Positions Table allows for direct position management through:
- Symbol links that open TradingView charts for technical analysis
- Close buttons that submit position closing requests to the backend

```mermaid
graph TD
    A["User on Trades View"] --> B["Positions Table"]
    B --> C["Click Symbol Link"]
    C --> D["Open TradingView Chart<br>for Technical Analysis"]
    B --> E["Click Close Button"]
    E --> F["Submit Close Request<br>to /pairs/{exchange}-{symbol}"]
    F --> G["Order Executor"]
    G --> H["Exchange Manager"]
    H --> I["Close Position<br>on Exchange"]
```

Sources: [web/static/js/trades.vue:28-29](), [web/static/js/trades.vue:64-71]()

## Orders Table

The Orders Table displays all active orders across configured exchanges. This includes pending, partially filled, and other non-completed orders.

### Available Fields

| Field | Description |
|-------|-------------|
| E | Exchange identifier (displayed as an icon) |
| Symbol | Trading pair symbol with link to TradingView chart |
| Type | Order type (limit, market, etc.) |
| Id | Exchange-assigned order ID |
| Price | Order price and percentage difference from current price |
| Amount | Order size (green for buy orders, red for sell orders) |
| Retry | Number of retry attempts for order placement |
| OurId | Internal system-assigned order ID |
| Created | Timestamp when order was created |
| Updated | Timestamp of last order update |
| Status | Current order status |
| S | Side indicator (up arrow for buy, down arrow for sell) |
| A | Action button (cancel order) |

Sources: [web/static/js/trades.vue:85-102](), [web/static/js/trades.vue:104-126]()

### Order Management

The Orders Table allows for direct order management through:
- Symbol links that open TradingView charts
- Cancel links that send cancellation requests to the backend

```mermaid
graph TD
    A["User on Trades View"] --> B["Orders Table"]
    B --> C["Click Symbol Link"]
    C --> D["Open TradingView Chart"]
    B --> E["Click Cancel Link"]
    E --> F["Send Cancel Request<br>to /order/{exchange}/{id}"]
    F --> G["Order Executor"]
    G --> H["Exchange Manager"]
    H --> I["Cancel Order<br>on Exchange"]
```

Sources: [web/static/js/trades.vue:106](), [web/static/js/trades.vue:121]()

## Implementation Details

### Technical Stack Components

```mermaid
graph TD
    A["trades.html.twig<br>Twig Template"] --> B["#vue-trades<br>Mount Point"]
    B --> C["trades.js<br>Vue Initializer"]
    C --> D["vue3-sfc-loader"]
    D --> E["trades.vue<br>Single File Component"]
    E --> F["Vue.js 3<br>Reactive Framework"]
    E --> G["REST API Client<br>fetch('/trades.json')"]
```

Sources: [templates/trades.html.twig:6-8](), [templates/trades.html.twig:37](), [web/static/js/trades.js:22-31](), [web/static/js/trades.vue:150-163]()

### Data Refresh Mechanism

The Trades View implements an automatic refresh mechanism with visual transitions to highlight updates:

1. On component mount, initial data is fetched from `/trades.json`
2. A timer is set to fetch updated data every 3 seconds
3. When new data arrives, it replaces the current data with transition effects
4. Timestamp indicators show when the last update occurred

The refresh mechanism ensures traders always see current position and order information without needing to manually refresh the page.

Sources: [web/static/js/trades.vue:189-192](), [web/static/js/trades.vue:150-163](), [web/static/js/trades.vue:197-208]()

### Responsive Design

The Trades View is designed to be responsive:
- The Orders table uses the `.table-responsive` class for horizontal scrolling on smaller screens
- Visual indicators use icons and color coding for quick status assessment
- Timestamps are formatted according to the user's locale

Sources: [web/static/js/trades.vue:83](), [web/static/js/trades.vue:164-187]()

## Integration with Trading System

The Trades View functions as a read-mostly interface to the trading system, with limited write operations for position and order management.

```mermaid
graph TD
    subgraph "Web Interface"
        TV["Trades View<br>trades.vue"]
    end
    
    subgraph "API Layer"
        TJ["/trades.json<br>Data Endpoint"]
        OC["/order/{exchange}/{id}<br>Cancel Endpoint"]
        PC["/pairs/{exchange}-{symbol}<br>Close Endpoint"]
    end
    
    subgraph "Order Management"
        OE["Order Executor"]
        PM["Position Manager"]
    end
    
    subgraph "Exchange Integration"
        EM["Exchange Manager"]
        EI["Exchange Interfaces"]
    end
    
    TV --> TJ
    TV --> OC
    TV --> PC
    
    TJ --> OE
    TJ --> PM
    OC --> OE
    PC --> OE
    
    OE --> EM
    PM --> EM
    EM --> EI
```

Sources: [web/static/js/trades.vue:150-152](), [web/static/js/trades.vue:65-70](), [web/static/js/trades.vue:121]()

## Summary

The Trades View provides real-time monitoring and management of positions and orders across all configured exchanges. Its automatic refresh mechanism ensures traders always have current information, while the integrated management functions allow for quick responses to market movements. The component is built with Vue.js and follows modern frontend architecture principles, separating the presentation layer from data management.

---

# Page: Backtesting

# Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/backtest.js](src/modules/backtest.js)
- [src/modules/strategy/dict/indicator_period.js](src/modules/strategy/dict/indicator_period.js)
- [src/modules/strategy/strategies/noop.js](src/modules/strategy/strategies/noop.js)
- [templates/backtest.html.twig](templates/backtest.html.twig)
- [templates/backtest_submit.html.twig](templates/backtest_submit.html.twig)
- [templates/backtest_submit_multiple.html.twig](templates/backtest_submit_multiple.html.twig)
- [templates/components/backtest_summary.html.twig](templates/components/backtest_summary.html.twig)
- [templates/components/backtest_table.html.twig](templates/components/backtest_table.html.twig)
- [web/static/css/style.css](web/static/css/style.css)

</details>



## Introduction

The Backtesting module provides a way to evaluate trading strategies against historical market data. This allows users to assess the potential performance of a strategy before deploying it with real funds. The system simulates trades based on strategy signals and calculates various performance metrics to help determine strategy efficacy.

Sources: [src/modules/backtest.js:1-14]()

## Backtesting Workflow

```mermaid
flowchart TD
    subgraph "Backtest Configuration"
        A["Web Interface"] --> B["Configuration Form"]
        B --> C["Select Pairs\nStrategy\nTimeframe\nPeriod\nCapital"]
    end
    
    subgraph "Backtest Engine"
        D["Backtest.getBacktestResult()"] --> E["Historical Data Retrieval"]
        E --> F["Strategy Execution"]
        F --> G["Signal Generation"]
        G --> H["Performance Calculation"]
    end
    
    subgraph "Backtest Results"
        I["Performance Metrics"] --> J["ROI\nSharpe Ratio\nWin Rate"]
        K["Trade Analysis"] --> L["Signals\nTick Data"]
        M["Data Visualization"] --> N["Candlestick Chart\nwith Signals"]
    end
    
    C --> D
    H --> I
    H --> K
    H --> M
```

Sources: [src/modules/backtest.js:47-206](), [templates/backtest.html.twig:1-126](), [templates/backtest_submit.html.twig:1-109]()

## Configuring a Backtest

The backtesting interface provides a form with several configuration options that determine how the backtest will be executed:

| Parameter | Description | Default |
|-----------|-------------|---------|
| Pair | Trading pair(s) to backtest | N/A (Required) |
| Strategy | Trading strategy to evaluate | N/A (Required) |
| Candle Period | Timeframe for the chart and analysis | 15m |
| Last Hours | Historical data window to test | 168 hours (1 week) |
| Initial Capital | Starting capital for performance calculation | 10000 |
| Signal Tick Interval | How often the strategy is executed (minutes) | 15 |
| Strategy Options | Strategy-specific configuration | Varies by strategy |

When selecting a strategy, the system automatically populates available options specific to that strategy. For example, the `noop` strategy allows setting the `dice` and `dice_size` parameters.

Sources: [templates/backtest.html.twig:34-104](), [src/modules/strategy/strategies/noop.js:150-156]()

## Backtest Execution Architecture

```mermaid
classDiagram
    class Backtest {
        -instances
        -strategyManager
        -exchangeCandleCombine
        -projectDir
        +getBacktestPairs()
        +getBacktestStrategies()
        +getBacktestResult()
        +getBacktestSummary()
    }
    
    class StrategyManager {
        +executeStrategyBacktest()
        +getStrategies()
        +getBacktestColumns()
    }
    
    class ExchangeCandleCombine {
        +fetchCombinedCandlesSince()
    }
    
    class SignalResult {
        -_signal
        +getSignal()
        +setSignal()
        +addDebug()
    }
    
    class IndicatorPeriod {
        -strategyContext
        -indicators
        +getPrice()
        +getLastSignal()
        +getProfit()
        +getIndicator()
        +getLatestIndicators()
    }
    
    Backtest --> StrategyManager : uses
    Backtest --> ExchangeCandleCombine : fetches historical data
    StrategyManager --> SignalResult : creates signals
    StrategyManager --> IndicatorPeriod : provides to strategy
```

Sources: [src/modules/backtest.js:7-13](), [src/modules/backtest.js:99-105](), [src/modules/strategy/dict/indicator_period.js:1-101]()

## The Backtesting Process

### 1. Data Collection

The backtesting process begins with fetching historical candle data for the selected timeframe:

1. The system determines the start time based on the configured number of hours
2. It fetches historical candle data from the selected time period
3. Additional candles (approximately 200) are pre-loaded to allow technical indicators to properly initialize

Sources: [src/modules/backtest.js:49-81]()

### 2. Strategy Execution

The backtesting engine steps through the historical data at intervals defined by the "Signal Tick Interval" parameter:

1. For each tick, a new instance of the StrategyManager is created
2. The strategy is executed with access to candle data up to the current tick time
3. Signals (long, short, close) are generated based on strategy conditions
4. The engine tracks entry and exit prices for calculating performance

```mermaid
sequenceDiagram
    participant UI as "Web Interface"
    participant BT as "Backtest Module"
    participant SM as "StrategyManager"
    participant EC as "ExchangeCandleCombine"
    participant S as "Strategy"
    
    UI->>BT: getBacktestResult()
    BT->>EC: fetchCombinedCandlesSince()
    EC-->>BT: Historical candles
    
    loop for each tick interval
        BT->>SM: executeStrategyBacktest()
        SM->>S: period()
        S-->>SM: SignalResult
        SM-->>BT: Strategy result with signal
        BT->>BT: Track signals and calculate profits
    end
    
    BT->>BT: getBacktestSummary()
    BT-->>UI: Complete backtest results
```

Sources: [src/modules/backtest.js:97-144]()

### 3. Performance Calculation

After all ticks are processed, the system calculates various performance metrics:

1. Total profit/loss from all trades
2. Sharpe ratio to measure risk-adjusted returns
3. Win rate and average profit per trade
4. Initial and final capital values

These calculations are performed in the `getBacktestSummary` method, which analyzes the generated signals and their outcomes.

Sources: [src/modules/backtest.js:208-326]()

## Backtest Results

The backtest results are displayed in multiple sections:

### Summary Statistics

The summary section provides key performance metrics:

| Metric | Description |
|--------|-------------|
| Initial Capital | Starting capital amount used for the simulation |
| Final Capital | Ending capital after all trades |
| Net Return on Investment | Percentage return over the testing period |
| Sharpe Ratio | Risk-adjusted return metric (higher is better) |
| Average Return Per Trade | Mean percentage return per trade |
| Total Number of Trades | Count of all completed trades |
| Number of Winning Trades | Count of profitable trades |
| Percentage of Winning Trades | Proportion of trades that were profitable |

Sources: [templates/components/backtest_summary.html.twig:1-75]()

### Chart Visualization

The results include an interactive chart showing:
- Candlestick data for the selected pair and timeframe
- Entry and exit signals marked on the chart
- Price movements throughout the testing period

Sources: [templates/backtest_submit.html.twig:49-59]()

### Signal Analysis

A detailed table of all signals generated during the backtest, including:
- Signal type (long, short, close)
- Entry and exit prices
- Profit/loss for each trade
- Technical indicator values at signal points

Sources: [templates/backtest_submit.html.twig:61-77]()

### Tick-by-Tick Analysis

A comprehensive table showing every tick processed during the backtest with:
- Price at each tick
- Running profit/loss
- Current signal status
- Technical indicator values
- Debug information (if enabled)

Sources: [templates/backtest_submit.html.twig:79-93](), [templates/components/backtest_table.html.twig:1-79]()

## Multiple Pair Backtesting

The system supports backtesting across multiple pairs simultaneously to compare strategy performance:

1. Select multiple pairs in the pair selection dropdown
2. The system will run the backtest for each pair
3. Results are displayed in a summary view showing performance metrics for each pair

This is useful for determining which pairs work best with a particular strategy.

Sources: [templates/backtest_submit_multiple.html.twig:1-63]()

## Technical Implementation Details

### Mocked Repository Pattern

When backtesting, the system uses a mocked repository to provide historical data up to the current tick time:

```javascript
const mockedRepository = {
  fetchCombinedCandles: async (mainExchange, symbol, period, exchanges = []) => {
    // Filters candles to only include those before the current time
    // being evaluated in the backtest
  }
};
```

This ensures the strategy doesn't have access to future data, which would create unrealistic results.

Sources: [src/modules/backtest.js:62-82]()

### Signal Tracking

The system maintains state about the last generated signal to determine when positions are opened and closed:

```javascript
// store last triggered signal info
const lastSignal = {
  price: undefined,
  signal: undefined
};
```

When a new signal is generated, it's compared to the last signal to determine if it represents a change that would trigger a trade.

Sources: [src/modules/backtest.js:84-89](), [src/modules/backtest.js:111-133]()

### Performance Metrics Calculation

The detailed process for calculating performance metrics includes:

1. Tracking capital changes after each trade
2. Calculating PNL percentage for each trade
3. Computing statistical measures like Sharpe ratio
4. Determining win/loss ratios

Sources: [src/modules/backtest.js:208-326]()

## Extending the Backtesting System

### Custom Strategy Columns

Strategies can define custom columns for the backtest results table by implementing the `getBacktestColumns` method:

```javascript
getBacktestColumns() {
  return [
    {
      label: 'My Indicator',
      value: 'indicator_value',
      type: 'oscillator' // or 'cross', 'icon', etc.
    }
    // More columns...
  ];
}
```

This allows strategy developers to highlight specific indicators or values important for understanding their strategy's decisions.

Sources: [src/modules/strategy/strategies/noop.js:96-148]()

### Strategy Options

Strategies can expose configuration options that can be set in the backtest interface:

```javascript
getOptions() {
  return {
    period: '15m',
    parameter1: 10,
    parameter2: 20
  };
}
```

These options are automatically loaded in the backtest form when the strategy is selected.

Sources: [src/modules/strategy/strategies/noop.js:150-156]()

## Limitations and Considerations

When using the backtesting system, be aware of these limitations:

1. **Look-ahead bias**: Ensure strategies don't inadvertently use future data
2. **Slippage**: The backtest doesn't account for order execution slippage
3. **Market impact**: Large orders that would move markets in reality are simulated without price impact
4. **Liquidity**: The system doesn't consider whether sufficient liquidity would exist for trades
5. **Transaction costs**: Trading fees and spreads may not be fully accounted for

For more realistic results, consider these factors when evaluating backtest performance.

---

# Page: Development and Customization

# Development and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc](.eslintrc)
- [.prettierrc](.prettierrc)
- [README.md](README.md)
- [conf.json.dist](conf.json.dist)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/dict/ticker.js](src/dict/ticker.js)
- [src/modules/http.js](src/modules/http.js)
- [src/modules/order/order_executor.js](src/modules/order/order_executor.js)
- [src/modules/services.js](src/modules/services.js)
- [src/utils/instance_util.js](src/utils/instance_util.js)

</details>



This guide provides detailed information for developers who want to extend or customize the Crypto Trading Bot. It covers how to set up a development environment, implement custom trading strategies, add new exchange integrations, customize order management, and extend the web interface.

For information about general system architecture, see [Core Architecture](#3). For exchange-specific implementation details, see [Exchange Integrations](#4).

## System Architecture for Developers

Understanding the system architecture is essential for effective customization. The Crypto Trading Bot uses a service locator pattern to manage dependencies and provide access to various services.

```mermaid
graph TD
    subgraph "Core Infrastructure"
        serviceLocator["ServiceLocator<br>(modules/services.js)"]
        config["Configuration<br>(conf.json/instance.js)"]
        db["SQLite Database<br>(bot.db)"]
    end
    
    subgraph "Customizable Components"
        stratManager["StrategyManager<br>(strategy/strategy_manager.js)"]
        strategies["Trading Strategies<br>(var/strategies/*)"]
        exManager["ExchangeManager<br>(exchange/exchange_manager.js)"]
        exchanges["Exchange Adapters<br>(exchange/*)"]
        orderExec["OrderExecutor<br>(order/order_executor.js)"]
        watchdogs["Watchdogs<br>(order/watchdog/*)"]
        http["HTTP Server<br>(http.js)"]
    end
    
    serviceLocator --> stratManager
    serviceLocator --> exManager
    serviceLocator --> orderExec
    serviceLocator --> http
    
    stratManager --> strategies
    exManager --> exchanges
    orderExec --> watchdogs
    
    config --> serviceLocator
    db --> serviceLocator
```

Sources: [src/modules/services.js](). [README.md]()

## Development Environment Setup

### Prerequisites

- Node.js (version 20.0 or higher, as specified in `package.json`)
- npm 
- SQLite3

### Installation for Development

1. Clone the repository:
   ```bash
   git clone https://github.com/Haehnchen/crypto-trading-bot.git
   cd crypto-trading-bot
   ```

2. Install all dependencies (including dev dependencies):
   ```bash
   npm install
   ```
   
3. Create configuration files:
   ```bash
   cp conf.json.dist conf.json
   cp instance.js.dist instance.js
   ```
   
4. Initialize the database:
   ```bash
   sqlite3 bot.db < bot.sql
   ```

5. Start the bot:
   ```bash
   npm start
   ```

### Development Tools

The codebase includes several development tools:

| Tool | Configuration File | Purpose |
|------|-------------------|---------|
| ESLint | `.eslintrc` | Code linting |
| Prettier | `.prettierrc` | Code formatting |
| Mocha | `package.json` | Testing framework |

Sources: [package.json:93-105](), [.eslintrc](), [.prettierrc]()

## Implementing Custom Trading Strategies

Custom strategies are the most common extension point in the Crypto Trading Bot. They analyze market data and generate trading signals.

### Strategy Location and Discovery

Place custom strategies in the `var/strategies` directory:

```
var/strategies/
├── my_strategy.js
├── my_strategy_folder/
│   └── my_strategy.js
└── subfolder/
    └── another_strategy/
        └── another_strategy.js
```

Strategies are automatically discovered and loaded by the `StrategyManager` from `src/modules/strategy/strategy_manager.js`.

### Strategy Interface

A custom strategy class must implement the following methods:

```mermaid
classDiagram
    class TradingStrategy {
        +getName() string
        +buildIndicator(indicatorBuilder, options) void
        +period(symbols, options) string
        +getOptions() object
        +getTaIncludes() array
        +getLookbackSize() number
        +executeStrategy(indicatorPeriod, options) object
    }
```

| Method | Purpose |
|--------|---------|
| `getName()` | Returns the unique strategy name |
| `buildIndicator()` | Configures required technical indicators |
| `period()` | Returns the candle timeframe (e.g., '15m') |
| `getOptions()` | Returns default configuration options |
| `getTaIncludes()` | Lists required technical indicators |
| `getLookbackSize()` | Returns number of candles needed for calculation |
| `executeStrategy()` | Contains the actual trading logic |

Sources: [README.md:210-222]()

### Strategy Example

Here's a simplified example of a custom RSI strategy:

```javascript
// var/strategies/my_rsi_strategy.js
module.exports = class MyRsiStrategy {
  getName() {
    return 'my_rsi_strategy';
  }

  buildIndicator(indicatorBuilder, options) {
    indicatorBuilder.add('rsi', 'rsi', options.period, {
      length: options.rsi_length
    });
  }

  period(symbols, options) {
    return options.period || '15m';
  }

  getOptions() {
    return {
      period: '15m',
      rsi_length: 14,
      oversold: 30,
      overbought: 70
    };
  }

  getTaIncludes() {
    return ['rsi'];
  }

  getLookbackSize() {
    return 20;
  }

  executeStrategy(indicatorPeriod, options) {
    const currentValues = indicatorPeriod.getLatestIndicators();
    
    if (!currentValues.rsi) {
      return;
    }

    const rsiValue = currentValues.rsi.slice(-1)[0];
    const currentPrice = indicatorPeriod.getPrice();

    // Go long when RSI is oversold
    if (rsiValue < options.oversold) {
      return {
        signal: 'long',
        rsi: rsiValue,
        price: currentPrice
      };
    }

    // Go short when RSI is overbought
    if (rsiValue > options.overbought) {
      return {
        signal: 'short',
        rsi: rsiValue,
        price: currentPrice
      };
    }

    return {
      signal: 'none',
      rsi: rsiValue
    };
  }
};
```

### Using Your Strategy

Configure your strategy in `instance.js`:

```javascript
c.symbols.push({
  symbol: 'BTCUSDT',
  exchange: 'binance_futures',
  periods: ['1m', '15m', '1h'],
  trade: {
    currency_capital: 10,
    strategies: [
      {
        strategy: 'my_rsi_strategy', // Your strategy name
        interval: '15m',
        options: {
          period: '15m',
          rsi_length: 14,
          oversold: 30,
          overbought: 70
        }
      }
    ]
  }
});
```

Sources: [README.md:305-322](), [README.md:333-362]()

## Extending Exchange Integrations

The Crypto Trading Bot uses an adapter pattern for exchange integrations. You can add support for new exchanges by implementing the exchange interface.

### Exchange Interface Architecture

```mermaid
classDiagram
    class ExchangeInterface {
        <<interface>>
        +getName() string
        +order(order) ExchangeOrder
        +updateOrder(id, order) ExchangeOrder
        +cancelOrder(id) ExchangeOrder
        +getPositions() array
        +getOrders() array
        +getTickers() array
    }
    
    class ExchangeManager {
        +get(name) ExchangeInterface
        +all() array
        +getPosition(exchange, symbol) Position
    }
    
    ExchangeManager --> ExchangeInterface : manages
    
    ExchangeInterface <|-- Binance
    ExchangeInterface <|-- BinanceMargin
    ExchangeInterface <|-- BinanceFutures
    ExchangeInterface <|-- Bitmex
    ExchangeInterface <|-- Bybit
    ExchangeInterface <|-- BitfinexPro
    ExchangeInterface <|-- CoinbasePro
    ExchangeInterface <|-- CustomExchange
```

Sources: [src/modules/services.js:414-414](), [src/modules/services.js:618-699]()

### Creating a New Exchange Adapter

1. Create a new file in `src/exchange/` (e.g., `my_exchange.js`)
2. Implement the exchange interface
3. Register it in `src/modules/services.js`

Example exchange adapter skeleton:

```javascript
const Ticker = require('../dict/ticker');
const ExchangeOrder = require('../dict/exchange_order');
const Position = require('../dict/position');

module.exports = class MyExchange {
  constructor(eventEmitter, logger, requestClient) {
    this.eventEmitter = eventEmitter;
    this.logger = logger;
    this.requestClient = requestClient;
    this.positions = {};
    this.orders = {};
    this.tickers = {};
  }

  getName() {
    return 'my_exchange';
  }

  async order(order) {
    // Implement order creation
    // Must return an ExchangeOrder object
  }

  async updateOrder(id, order) {
    // Implement order update
  }

  async cancelOrder(id) {
    // Implement order cancellation
  }

  async getPositions() {
    // Return array of Position objects
  }

  async getOrders() {
    // Return array of ExchangeOrder objects
  }

  async getTickers() {
    // Return exchange tickers
  }
}
```

### Adding Your Exchange to the System

Register your new exchange adapter in the `getExchanges` method in `src/modules/services.js`:

```javascript
getExchanges: function() {
  if (exchanges) {
    return exchanges;
  }

  return (exchanges = [
    // ... existing exchanges
    new MyExchange(
      this.getEventEmitter(),
      this.getLogger(),
      this.getRequestClient()
    ),
    new Noop()
  ]);
}
```

Sources: [src/modules/services.js:613-699]()

## Customizing Order Management

The order management system handles order creation, execution, and risk management.

### OrderExecutor Customization

The `OrderExecutor` class (`src/modules/order/order_executor.js`) is responsible for:

```mermaid
graph TD
    subgraph "OrderExecutor Methods"
        execute["executeOrder()"]
        adjust["adjustOpenOrdersPrice()"]
        createAdj["createAdjustmentOrder()"]
        getPrice["getCurrentPrice()"]
        cancel["cancelOrder()"]
    end
    
    execute --> createAdj
    adjust --> getPrice
    createAdj --> getPrice
```

Key methods you might want to customize:

| Method | Purpose |
|--------|---------|
| `executeOrder()` | Executes an order on an exchange |
| `adjustOpenOrdersPrice()` | Keeps orders at optimal prices |
| `createAdjustmentOrder()` | Creates price-adjusted orders |
| `getCurrentPrice()` | Gets current market price |

Sources: [src/modules/order/order_executor.js:178-182](), [src/modules/order/order_executor.js:22-149](), [src/modules/order/order_executor.js:292-300](), [src/modules/order/order_executor.js:310-352]()

### Custom Watchdogs

Watchdogs monitor positions and implement risk management strategies. To create a custom watchdog:

1. Create a new file in `src/modules/order/watchdog/` (e.g., `my_watchdog.js`)
2. Implement the watchdog interface
3. Configure it in `instance.js`

Example watchdog interface:

```javascript
module.exports = class MyWatchdog {
  constructor(exchange, symbol, options, logger) {
    this.exchange = exchange;
    this.symbol = symbol;
    this.options = options;
    this.logger = logger;
  }

  getName() {
    return 'my_watchdog';
  }

  async check(position) {
    // Implement your risk management logic
    // Return order modifications if needed
  }
};
```

Configuration in `instance.js`:

```javascript
c.symbols.push({
  // ... symbol config
  watchdogs: [
    {
      name: 'my_watchdog',
      param1: 0.5,
      param2: 1.5
    }
  ]
});
```

Sources: [README.md:235-254]()

## Web Interface Customization

The web interface is built with Express.js and Twig templates. You can extend it with new routes and views.

### HTTP Server Structure

```mermaid
graph LR
    subgraph "HTTP Module"
        init["start()"]
        routes["Route Handlers"]
        templates["Twig Templates"]
        middleware["Middleware"]
    end
    
    init --> middleware
    init --> routes
    routes --> templates
```

The HTTP server is defined in `src/modules/http.js` and includes:

1. Route handlers for different pages
2. Twig template rendering
3. API endpoints for data access
4. Authentication middleware

Sources: [src/modules/http.js:10-402]()

### Adding a New Route

To add a new page to the web interface:

1. Add a route handler in `src/modules/http.js`
2. Create a Twig template in `templates/`

Example route handler:

```javascript
// In src/modules/http.js
app.get('/my-custom-page', (req, res) => {
  res.render('../templates/my_custom_page.html.twig', {
    title: 'My Custom Page',
    data: myCustomData
  });
});
```

### Creating a Twig Template

Create your template in the `templates` directory:

```html
<!-- templates/my_custom_page.html.twig -->
{% extends './layout.html.twig' %}

{% block content %}
  <h1>{{ title }}</h1>
  
  <div class="card">
    <div class="card-header">
      <h5>Custom Data</h5>
    </div>
    <div class="card-body">
      <table class="table">
        <thead>
          <tr>
            <th>Field 1</th>
            <th>Field 2</th>
          </tr>
        </thead>
        <tbody>
          {% for item in data %}
            <tr>
              <td>{{ item.field1 }}</td>
              <td>{{ item.field2 }}</td>
            </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
{% endblock %}
```

Sources: [src/modules/http.js:93-166]()

## Testing and Debugging

### Unit Testing

The bot uses Mocha for testing. Run tests with:

```bash
npm test
```

Create your tests in the `test` directory following the existing patterns.

### Backtesting Strategies

Test your strategies with historical data:

1. Web interface: Navigate to `/backtest`
2. Command line:
   ```bash
   node index.js backtest --strategy=my_strategy --exchange=binance --symbol=BTCUSDT --period=15m --hours=48
   ```

Sources: [package.json:89-89](), [src/modules/http.js:97-141]()

### Logging

The bot uses Winston for logging. In your custom code, use:

```javascript
this.logger.debug('Debug information');
this.logger.info('Information message');
this.logger.error('Error message', { details: errorObject });
```

Logs are stored in `var/log/log.log` and viewable in the web interface at `/logs`.

Sources: [src/modules/services.js:302-340](), [src/modules/http.js:167-169]()

## Helper Utilities

The codebase includes several helper utilities for common tasks:

### Instance Utilities

The `instance_util.js` file provides helper functions for initializing pairs from exchanges:

```javascript
// Example: Load all USDT pairs from Binance
const instanceUtil = require('./src/utils/instance_util');

module.exports = async () => {
  const pairs = await instanceUtil.binanceInitUsdT(pair => {
    // Customize each pair configuration
    return pair;
  });
  
  return {
    symbols: pairs
  };
};
```

This is useful for automatically loading trading pairs without hardcoding them.

Sources: [src/utils/instance_util.js:1-749]()

### Technical Analysis Utilities

The system includes built-in technical analysis utilities:

1. Use native indicators from `technicalindicators`, `talib`, and `tulind` libraries
2. Access indicators through the `ta` service
3. Create custom technical analysis logic in your strategies

## Best Practices

1. **Follow the Service Locator Pattern**: Access services through `modules/services.js`
2. **Keep Custom Code Separate**: Place custom strategies, exchange adapters, and watchdogs in separate files
3. **Use Configuration over Code**: Prefer configuration in `conf.json` and `instance.js` over hardcoding values
4. **Handle API Errors**: Exchange APIs can fail; always implement proper error handling
5. **Test Thoroughly**: Backtest strategies with different market conditions before live deployment
6. **Monitor Memory Usage**: Watch for memory leaks in long-running instances
7. **Use Dependency Injection**: Pass dependencies to your custom classes via constructor
8. **Document Your Code**: Add comments explaining your custom logic

Sources: [README.md:386-386](), [README.md:201-209]()