<!-- source: DeepWiki mcp.deepwiki.com · repo chrisleekr/binance-trading-bot · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-cn.md](README.zh-cn.md)
- [config/custom-environment-variables.json](config/custom-environment-variables.json)
- [config/default.json](config/default.json)

</details>



This document provides a comprehensive introduction to the Binance Trading Bot, its architecture, key features, and operational concepts. The Binance Trading Bot is an automated cryptocurrency trading application that implements trailing buy/sell strategies through grid trading to potentially capitalize on price fluctuations in the Binance exchange.

For installation instructions, see [Installation and Setup](#2). For details on trading strategies, see [Trading Strategies](#4).

## What is Binance Trading Bot?

Binance Trading Bot is an open-source application that automates cryptocurrency trading on the Binance exchange platform. It continuously monitors configured cryptocurrency pairs, places buy and sell orders based on predefined strategies, and manages trades to potentially generate profits through price movements.

The bot implements a trailing stop strategy with grid trading capabilities, allowing it to follow price movements and execute trades at optimized price points. It can monitor multiple cryptocurrency symbols simultaneously and supports various risk management features.

### Key Features

- **Grid Trading**: Supports multiple buy/sell grid levels with configurable parameters
- **Trailing Buy/Sell Strategy**: Follows price movements to optimize entry and exit points
- **Multiple Symbol Monitoring**: Can track and trade multiple cryptocurrencies simultaneously
- **Risk Management**: Implements stop-loss, ATH (All-Time High) restrictions, and other safeguards
- **TradingView Integration**: Uses technical analysis indicators to enhance trading decisions
- **Manual Trading**: Supports manual order execution alongside automated strategies
- **User-Friendly Interface**: Browser-based dashboard for monitoring and configuration
- **Notifications**: Supports Slack notifications for important events and status updates
- **Security**: Password-protected frontend interface
- **Data Persistence**: Stores configuration and trade data in MongoDB
- **Containerization**: Fully dockerized for easy deployment across different platforms

Sources: [README.md:13-14](), [README.md:33-43](), [README.md:248-258]()

## System Architecture

The Binance Trading Bot employs a microservices architecture with containerized components that communicate with each other to provide a complete trading solution.

### High-Level Architecture Diagram

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["React Frontend"]
    end

    subgraph "Core Components"
        BE["Node.js Backend"]
        TView["TradingView Service"]
    end

    subgraph "External Services"
        Binance["Binance Exchange API"]
    end

    subgraph "Data Storage"
        MongoDB[(MongoDB)]
        Redis[(Redis Cache)]
    end

    subgraph "Communication"
        WS["WebSocket"]
        HTTP["HTTP REST API"]
    end

    UI <--> WS
    WS <--> BE
    UI <--> HTTP
    HTTP <--> BE
    BE <--> Redis
    BE <--> MongoDB
    BE <--> Binance
    BE <--> TView
```

Sources: [README.md:35-48](), [config/default.json:1-50]()

### Core Components

1. **Frontend (React)**: Browser-based user interface for monitoring and configuration
2. **Backend (Node.js)**: Core application logic implementing trading strategies
3. **TradingView Service**: Provides technical analysis indicators
4. **MongoDB**: Persistent storage for configuration, trade history, and logs
5. **Redis**: In-memory cache for performance-sensitive data like prices and account information

### Communication Flow

The components communicate using a combination of WebSockets for real-time updates and HTTP REST APIs for configuration and administrative operations. The backend connects to the Binance exchange API to execute trades and monitor market data.

Sources: [README.md:259-271](), [config/default.json:19-33]()

## Trading Strategy Overview

The bot employs a grid trading strategy with trailing buy/sell orders, which allows it to follow price movements and execute trades at optimized price points.

### Grid Trading Concept

```mermaid
flowchart TD
    subgraph "Price Movement"
        Price["Current Price"]
    end

    subgraph "Buy Grid"
        BuyGrid1["Buy Grid #1: -0%"]
        BuyGrid2["Buy Grid #2: -20%"]
        BuyGrid3["Buy Grid #3: -40%"]
    end

    subgraph "Sell Grid"
        SellGrid1["Sell Grid #1: +5%"]
        SellGrid2["Sell Grid #2: +8%"]
        SellGrid3["Sell Grid #3: +10%"]
    end

    Price --> |"Falls to Grid Level"| BuyGrid1
    Price --> |"Falls Further"| BuyGrid2
    Price --> |"Falls Even Further"| BuyGrid3

    Price --> |"Rises to Grid Level"| SellGrid1
    Price --> |"Rises Further"| SellGrid2
    Price --> |"Rises Even Further"| SellGrid3

    BuyGrid1 --> |"Executes Buy Order"| Order1["STOP-LOSS-LIMIT Buy"]
    BuyGrid2 --> |"Executes Buy Order"| Order2["STOP-LOSS-LIMIT Buy"]
    BuyGrid3 --> |"Executes Buy Order"| Order3["STOP-LOSS-LIMIT Buy"]

    SellGrid1 --> |"Executes Sell Order"| Order4["STOP-LOSS-LIMIT Sell"]
    SellGrid2 --> |"Executes Sell Order"| Order5["STOP-LOSS-LIMIT Sell"]
    SellGrid3 --> |"Executes Sell Order"| Order6["STOP-LOSS-LIMIT Sell"]
```

Grid trading divides the price range into multiple levels (grids). The bot places buy orders at lower grid levels and sell orders at higher grid levels. This strategy aims to profit from price volatility by buying low and selling high within each grid range.

Sources: [README.md:51-146](), [README.md:147-246](), [config/default.json:109-159]()

### Trailing Buy Process

1. The bot monitors the current price of a cryptocurrency
2. When the price drops to a configured trigger level, it places a STOP-LOSS-LIMIT buy order
3. If the price continues to fall, the bot cancels the previous order and places a new one at a lower level
4. When a buy order executes, the bot records the "last buy price" for the symbol
5. The bot then begins monitoring for sell opportunities based on the last buy price

### Trailing Sell Process

1. Once a coin has been purchased, the bot monitors its price for sell opportunities
2. When the price rises to a configured trigger percentage above the last buy price, it places a STOP-LOSS-LIMIT sell order
3. If the price continues to rise, the bot cancels the previous order and places a new one at a higher level
4. When a sell order executes, the bot may remove the "last buy price" or prepare for the next grid level

### Risk Management Features

- **Stop-Loss**: Automatically sells coins if price drops below a configurable threshold
- **ATH Restriction**: Prevents buying when current price is too close to the All-Time High
- **Order Limits**: Controls the maximum number of open orders and trades
- **Conservative Sell Mode**: Reduces trigger prices for deeper grid levels to secure profits sooner

Sources: [README.md:212-246](), [config/default.json:148-157]()

## Data Flow and State Management

The bot maintains state across multiple data stores, with different types of data stored in different locations for performance and persistence.

```mermaid
flowchart LR
    subgraph "External Data Sources"
        BinanceAPI["Binance API"]
        TradingViewAPI["TradingView API"]
    end

    subgraph "Cache (Redis)"
        SymbolInfo["Symbol Information"]
        AccountInfo["Account Balance"]
        OpenOrders["Open Orders"]
        Indicators["Technical Indicators"]
    end

    subgraph "Persistent Storage (MongoDB)"
        Config["Configuration"]
        LastBuyPrice["Last Buy Prices"]
        GridTrades["Grid Trade Data"]
        TradeHistory["Trade History"]
        Logs["System Logs"]
    end

    subgraph "Processing Logic"
        TrailingTradeJob["Trailing Trade Job"]
        OrderExecutor["Order Executor"]
        IndicatorProcessor["Indicator Processor"]
    end

    subgraph "Frontend State"
        UIState["UI State"]
        WebSocketUpdates["WebSocket Updates"]
    end

    BinanceAPI --> |"Market Data"| TrailingTradeJob
    TradingViewAPI --> |"Technical Analysis"| IndicatorProcessor
    
    TrailingTradeJob --> |"Processes"| SymbolInfo
    TrailingTradeJob --> |"Updates"| LastBuyPrice
    TrailingTradeJob --> |"Generates"| OrderExecutor
    IndicatorProcessor --> |"Updates"| Indicators
    
    OrderExecutor --> |"Places/Cancels"| BinanceAPI
    OrderExecutor --> |"Updates"| OpenOrders
    OrderExecutor --> |"Records"| TradeHistory
    
    Config --> TrailingTradeJob
    LastBuyPrice --> TrailingTradeJob
    OpenOrders --> TrailingTradeJob
    Indicators --> TrailingTradeJob
    
    SymbolInfo --> |"via WebSocket"| WebSocketUpdates
    AccountInfo --> |"via WebSocket"| WebSocketUpdates
    OpenOrders --> |"via WebSocket"| WebSocketUpdates
    TradeHistory --> |"via WebSocket"| WebSocketUpdates
    
    WebSocketUpdates --> UIState
```

Sources: [config/default.json:19-33](), [README.md:259-269]()

### Cache Data (Redis)

Redis provides fast access to frequently changing data:
- Symbol prices and information
- Technical indicators
- Account balances
- Open orders
- Temporary execution states

### Persistent Data (MongoDB)

MongoDB stores long-term data that needs to persist across restarts:
- Global and symbol-specific configurations
- Last buy prices for each symbol
- Grid trade configurations
- Trade history
- System logs

Sources: [config/default.json:19-29](), [README.md:46-47]()

## User Interface

The Binance Trading Bot provides a web-based user interface built with React.js that communicates with the backend via WebSockets for real-time updates and HTTP for configuration changes.

### Main Interface Components

```mermaid
flowchart TD
    App["App Component"] --> Header["Header Component"]
    App --> AccountWrapper["Account Wrapper"]
    App --> ProfitLoss["Profit/Loss Wrapper"]
    App --> OrderStats["Order Statistics"]
    App --> CoinWrappers["Coin Wrapper Components"]
    App --> Status["Status"]
    App --> Footer["Footer"]
    
    Header --> GlobalSettings["Global Settings"]
    Header --> ManualTrade["Manual Trade"]
    Header --> DustTransfer["Dust Transfer"]
    
    AccountWrapper --> AssetDisplay["Asset Display"]
    
    ProfitLoss --> OpenTrades["Open Trades"]
    ProfitLoss --> ClosedTrades["Closed Trades"]
    
    CoinWrappers --> CoinDetails["Symbol Details"]
    CoinWrappers --> CoinActions["Action Buttons"]
    CoinWrappers --> CoinBalances["Balance Information"]
    CoinWrappers --> BuySellSignals["Buy/Sell Signals"]
    CoinWrappers --> TradingViewSignals["TradingView Signals"]
    
    CoinDetails --> SymbolSettings["Symbol Settings"]
    CoinDetails --> SymbolLogs["Symbol Logs"]
    CoinDetails --> TriggerBuySell["Trigger Buy/Sell"]
    CoinDetails --> GridCalculator["Grid Calculator"]
    
    GlobalSettings --> GridTradeSettings["Grid Trade Settings"]
    GlobalSettings --> BotOptions["Bot Options"]
    GlobalSettings --> TradingViewSettings["TradingView Settings"]
    GlobalSettings --> OrderLimits["Order Limits"]
    GlobalSettings --> BackupRestore["Backup/Restore Settings"]
```

Sources: [README.md:259-269](), [README.md:337-349]()

### Key Interface Features

- **Dashboard**: Displays all monitored coins with current status, signals, and actions
- **Account Information**: Shows balances, estimated values, and profit/loss statistics
- **Symbol Management**: Allows configuring and monitoring individual trading pairs
- **Global Configuration**: Controls bot-wide settings and strategies
- **Manual Trading**: Enables manual buy/sell actions alongside automated trading
- **Grid Calculator**: Helps calculate optimal grid levels and breakeven amounts
- **Security**: Supports password protection with login rate limiting

Sources: [README.md:259-269](), [config/default.json:49-57]()

## Configuration System

The bot provides a flexible configuration system with multiple levels of settings that can be adjusted through environment variables, configuration files, or the frontend interface.

### Configuration Hierarchy

1. **Global Settings**: Apply to all trading pairs (default strategies, risk parameters)
2. **Symbol-Specific Settings**: Override global settings for individual trading pairs
3. **Grid Trade Settings**: Configure buy/sell grid levels for each trading pair
4. **TradingView Integration**: Configure technical indicators and their influence on decisions
5. **Notification Settings**: Configure Slack notifications and other alerts

Sources: [config/default.json:1-176](), [config/custom-environment-variables.json:1-336]()

### Example Configuration Structure

Global configuration controls overall bot behavior, while symbol configurations override specific settings for individual trading pairs. Grid trade configurations define the buying and selling strategies at different price levels.

The configuration can be modified through:
- Environment variables
- Configuration files (.env, JSON)
- Frontend interface
- API endpoints

Sources: [config/default.json:58-175](), [README.md:272-299]()

## Deployment Options

The Binance Trading Bot supports several deployment methods to accommodate different environments and usage scenarios.

```mermaid
flowchart TD
    subgraph "Deployment Methods"
        Docker["Docker Compose"]
        Portainer["Portainer Stack"]
        Manual["Manual Deployment"]
    end
    
    subgraph "Environment Types"
        Dev["Development Environment"]
        Prod["Production Environment"]
        RPi["Raspberry Pi Environment"]
    end
    
    Docker --> |"docker-compose.yml"| Dev
    Docker --> |"docker-compose.server.yml"| Prod
    Docker --> |"docker-compose.rpi.yml"| RPi
    
    Portainer --> |"docker-stack.yml"| Prod
    
    subgraph "Configuration"
        EnvVars[".env File"]
        ConfigFiles["Configuration Files"]
    end
    
    EnvVars --> Docker
    ConfigFiles --> Docker
    EnvVars --> Portainer
    ConfigFiles --> Portainer
    EnvVars --> Manual
    ConfigFiles --> Manual
```

Sources: [README.md:300-336](), [README.md:327-336]()

### Docker Deployment

The recommended deployment method uses Docker and Docker Compose:

1. Create a `.env` file with Binance API keys and other configuration
2. Choose the appropriate docker-compose file for your environment:
   - `docker-compose.yml` for development
   - `docker-compose.server.yml` for production
   - `docker-compose.rpi.yml` for Raspberry Pi
3. Launch the containers with `docker-compose up -d`
4. Access the frontend at `http://localhost:8080`

### Portainer Stack Deployment

For users with Portainer:

1. Create a new Stack in Portainer
2. Upload the `docker-stack.yml` file or copy its contents
3. Configure the environment variables
4. Deploy the stack
5. Access the frontend at the configured port

Sources: [README.md:300-336](), [README.md:327-336]()

## Conclusion

The Binance Trading Bot provides a flexible, configurable platform for automated cryptocurrency trading on the Binance exchange. It implements a trailing buy/sell strategy with grid trading capabilities, supports multiple trading pairs, and includes features for risk management and technical analysis.

For more detailed information on specific aspects of the bot, please refer to the other wiki pages:
- [Installation and Setup](#2) for detailed deployment instructions
- [Core Architecture](#3) for in-depth technical architecture
- [Trading Strategies](#4) for detailed explanations of the trading logic
- [Configuration System](#5) for comprehensive configuration options
- [User Interface Guide](#6) for frontend usage instructions

Sources: [README.md:13-48](), [README.md:248-258]()

---

