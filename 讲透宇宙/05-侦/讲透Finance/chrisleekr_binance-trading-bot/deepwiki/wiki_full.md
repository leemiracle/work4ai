# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/push.yml](.github/workflows/push.yml)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-cn.md](README.zh-cn.md)
- [app/helpers/logger.js](app/helpers/logger.js)
- [docker-compose.rpi.yml](docker-compose.rpi.yml)
- [docker-compose.server.yml](docker-compose.server.yml)
- [docker-compose.yml](docker-compose.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [tradingview/main.py](tradingview/main.py)
- [tradingview/requirements.txt](tradingview/requirements.txt)

</details>



This page provides detailed instructions for installing and configuring the Binance Trading Bot on various platforms. The guide covers environment setup, deployment options, and initial configuration steps. For information about the bot's architecture and functionality, see [Core Architecture](#3).

## Prerequisites

Before installing the Binance Trading Bot, ensure you have the following:

1. **Docker and Docker Compose** - The entire application is containerized
2. **Binance API Keys**:
   - For live trading: [Create API keys on Binance](https://binance.zendesk.com/hc/en-us/articles/360002502072-How-to-create-API)
   - For testing: [Obtain test keys from Binance Testnet](https://testnet.binance.vision/)
3. **System Requirements**:
   - Linux, macOS, Windows with Docker support, or Raspberry Pi
   - At least 1GB RAM and 5GB storage space

Sources: [README.md:273-287](), [package.json:3-41]()

## Deployment Architecture

```mermaid
flowchart TD
    subgraph "Docker Environment"
        subgraph "External Access"
            Browser["Web Browser"]
            LocalTunnel["Local Tunnel\n(Optional)"]
        end

        subgraph "Application Containers"
            BinanceBot["binance-bot\n(Node.js Backend + Frontend)"]
            TradingView["tradingview\n(Python Service)"]
        end

        subgraph "Data Containers"
            Redis["binance-redis\n(Cache & Pub/Sub)"]
            MongoDB["binance-mongo\n(Database)"]
            MongoExpress["binance-mongo-express\n(DB Admin - Development Only)"]
        end

        Browser -->|"Port 8080"| BinanceBot
        Browser -->|"Port 8081\n(Dev Only)"| MongoExpress
        LocalTunnel --> BinanceBot
        BinanceBot -->|"WebSocket"| Browser
        BinanceBot <-->|"Internal Network"| Redis
        BinanceBot <-->|"Internal Network"| MongoDB
        BinanceBot <-->|"Internal Network"| TradingView
    end

    subgraph "External Services"
        BinanceAPI["Binance API"]
        SlackNotification["Slack Notifications\n(Optional)"]
    end

    BinanceBot -->|"API Calls"| BinanceAPI
    BinanceBot -->|"Webhook"| SlackNotification
```

This diagram illustrates how the Binance Trading Bot is deployed using Docker. The application consists of several containers that communicate with each other through an internal Docker network. The main container (`binance-bot`) hosts both the backend Node.js application and serves the frontend React application. The bot interfaces with external services including the Binance API and optional Slack notifications.

Sources: [docker-compose.yml:1-101](), [docker-compose.server.yml:1-72](), [README.md:273-288]()

## Environment Configuration

Before deploying the bot, you need to create and configure the environment file:

1. Create a `.env` file based on `.env.dist` in the project root directory
2. Configure the following key parameters:

| Environment Variable | Description | Example |
|----------------------|-------------|---------|
| BINANCE_LIVE_API_KEY | Binance API key for live trading | (from Binance) |
| BINANCE_LIVE_SECRET_KEY | Binance API secret for live trading | (from Binance) |
| BINANCE_TEST_API_KEY | Binance API key for test network | (from Binance Testnet) |
| BINANCE_TEST_SECRET_KEY | Binance API secret for test network | (from Binance Testnet) |
| BINANCE_SLACK_ENABLED | Enable/disable Slack notifications | true |
| BINANCE_SLACK_WEBHOOK_URL | Slack webhook URL | (from Slack) |
| BINANCE_SLACK_CHANNEL | Slack channel name | "#binance" |
| BINANCE_SLACK_USERNAME | Slack display username | TradingBot |
| BINANCE_LOCAL_TUNNEL_ENABLED | Enable/disable public URL access | true |
| BINANCE_LOCAL_TUNNEL_SUBDOMAIN | Local tunnel subdomain | binance-bot-unique-name |
| BINANCE_AUTHENTICATION_ENABLED | Enable frontend password protection | true |
| BINANCE_AUTHENTICATION_PASSWORD | Frontend password | (choose a secure password) |
| BINANCE_LOG_LEVEL | Logging level | INFO |

**Important Security Notes:**
- Choose a unique subdomain for the local tunnel to prevent unauthorized access
- Always change the default authentication password
- Keep your API keys secure and never share them

Sources: [README.md:282-288](), [app/helpers/logger.js:50-58](), [docker-compose.yml:18-29]()

## Installation Methods

The Binance Trading Bot can be installed in several ways, depending on your environment and requirements.

### Standard Development Installation

For development or testing purposes:

```bash
git clone https://github.com/chrisleekr/binance-trading-bot.git
cd binance-trading-bot
cp .env.dist .env
# Edit .env file with appropriate values
docker-compose up -d --build
```

This method builds the containers locally and mounts code directories as volumes, allowing for code changes without rebuilding.

Sources: [docker-compose.yml:1-101](), [README.md:302-303]()

### Production Installation

For production deployment, use the pre-built Docker images:

```bash
git clone https://github.com/chrisleekr/binance-trading-bot.git
cd binance-trading-bot
cp .env.dist .env
# Edit .env file with appropriate values
docker-compose -f docker-compose.server.yml pull
docker-compose -f docker-compose.server.yml up -d
```

This method uses the official pre-built images from Docker Hub, which are optimized for production use.

Sources: [docker-compose.server.yml:1-72](), [README.md:293-296]()

### Raspberry Pi Installation

For deployment on Raspberry Pi:

```bash
git clone https://github.com/chrisleekr/binance-trading-bot.git
cd binance-trading-bot
cp .env.dist .env
# Edit .env file with appropriate values
docker-compose -f docker-compose.rpi.yml up -d
```

This method uses container images compatible with ARM architecture and specifically configured for Raspberry Pi.

Sources: [docker-compose.rpi.yml:1-74](), [README.md:45-48]()

### Portainer Installation via Stackfile

For users with Portainer:

1. In Portainer, create a new Stack
2. Copy content from `docker-stack.yml` or upload the file
3. Set environment variables in the stack configuration
4. Deploy the stack

Sources: [README.md:327-329]()

## Deployment Process

```mermaid
sequenceDiagram
    participant User
    participant Shell
    participant Docker
    participant Binance
    participant Frontend
    
    User->>Shell: Clone repository
    User->>Shell: Create .env file
    User->>Shell: Run docker-compose
    Shell->>Docker: Build/pull images
    Docker->>Docker: Create containers
    Docker->>Docker: Set up internal network
    Docker->>Docker: Mount volumes
    Docker->>Binance: Validate API credentials
    Docker->>Frontend: Start web server
    Frontend->>User: Display login page
    User->>Frontend: Enter authentication password
    Frontend->>User: Show dashboard
```

This diagram illustrates the deployment process from cloning the repository to accessing the trading bot interface.

Sources: [README.md:263-309](), [docker-compose.yml:1-101](), [docker-compose.server.yml:1-72]()

## Component Architecture

The Binance Trading Bot consists of several interconnected components:

```mermaid
flowchart LR
    subgraph "Web Interface"
        WebUI["React Frontend"]
    end
    
    subgraph "Backend Services"
        NodeBackend["Node.js Backend"]
        TrailingTrade["Trailing Trade Job"]
        TradingViewService["TradingView Service\n(Python Flask)"]
    end
    
    subgraph "Data Storage"
        MongoDB[(MongoDB)]
        Redis[(Redis)]
    end
    
    subgraph "External Services"
        BinanceAPI["Binance Exchange API"]
        SlackAPI["Slack Notifications"]
    end
    
    WebUI <-->|"WebSocket"| NodeBackend
    NodeBackend --> TrailingTrade
    NodeBackend <--> TradingViewService
    NodeBackend <--> MongoDB
    NodeBackend <--> Redis
    TrailingTrade <--> BinanceAPI
    TradingViewService -->|"Technical Analysis"| TrailingTrade
    NodeBackend --> SlackAPI
```

The system is built around a Node.js backend that interfaces with various services. The React frontend communicates with the backend via WebSockets. Trading functionality is handled by the Trailing Trade process, which gets technical analysis data from the TradingView service. Redis provides caching and pub/sub capabilities, while MongoDB handles persistent storage.

Sources: [docker-compose.yml:4-90](), [tradingview/main.py:1-79](), [docker-compose.server.yml:4-62]()

## Post-Installation Configuration

### Accessing the Web Interface

After successful deployment, access the web interface at:
- Local access: `http://localhost:8080`
- Remote access (if local tunnel enabled): URL will be displayed in the logs and sent to Slack if configured

Sources: [README.md:322-323]()

### Initial Setup

1. **Authentication**: The first screen requires the password set in the `.env` file
2. **Trading Mode**: Verify whether the bot is running in test or live mode (top menu)
3. **Global Settings**: Configure global parameters for the trading bot:
   - Grid trading settings
   - TradingView integration
   - Stop loss preferences
   - ATH (All-Time High) restrictions
4. **Symbol Configuration**: Set up trading pairs you want to monitor with specific parameters

Sources: [README.md:276-279](), [README.md:305-308]()

### Changing Modes (Test/Live)

To switch between test and live modes:

1. Stop the bot: `docker-compose down`
2. Edit the appropriate docker-compose file (e.g., `docker-compose.yml` or `docker-compose.server.yml`)
3. Uncomment/comment the relevant `BINANCE_MODE` environment variable
4. Restart the bot: `docker-compose up -d`

Sources: [docker-compose.yml:22-23](), [docker-compose.server.yml:13-14]()

## Troubleshooting

### Common Issues

1. **Cannot connect to Binance API**:
   - Verify API keys are correct and have appropriate permissions
   - Check if IP restrictions are enabled on your Binance account

2. **Web interface not accessible**:
   - Ensure Docker containers are running: `docker ps`
   - Check if port 8080 is already in use by another application

3. **TradingView integration not working**:
   - Verify the tradingview container is running
   - Check logs for Python exceptions: `docker logs tradingview`

4. **MongoDB errors**:
   - On Raspberry Pi, ensure you're using the correct image for ARM architecture
   - Check if MongoDB data volume is properly mounted

### Checking Logs

To view container logs:

```bash
# View logs for the main application
docker logs binance-bot

# View logs for TradingView service
docker logs tradingview

# View logs for MongoDB
docker logs binance-mongo

# View logs for Redis
docker logs binance-redis
```

For more detailed troubleshooting, refer to the [Troubleshooting wiki page](#8).

Sources: [README.md:307-308](), [docker-compose.yml:32-36](), [docker-compose.yml:49-54]()

## Updating the Bot

To update to the latest version:

```bash
# Record the last buy price in case of data loss
# Pull the latest code
git pull

# For production mode
docker-compose -f docker-compose.server.yml pull
docker-compose -f docker-compose.server.yml up -d

# For development mode
docker-compose up -d --build
```

**Important**: Always record your last buy prices before updating, as configuration or price records may be lost during updates.

Sources: [README.md:30-30](), [README.md:285-303]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/push.yml](.github/workflows/push.yml)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-cn.md](README.zh-cn.md)
- [app/cronjob/trailingTrade/step/__tests__/place-buy-order.test.js](app/cronjob/trailingTrade/step/__tests__/place-buy-order.test.js)
- [app/cronjob/trailingTrade/step/place-buy-order.js](app/cronjob/trailingTrade/step/place-buy-order.js)
- [app/cronjob/trailingTradeHelper/__tests__/common.test.js](app/cronjob/trailingTradeHelper/__tests__/common.test.js)
- [app/cronjob/trailingTradeHelper/__tests__/fixtures/binance-exchange-info.json](app/cronjob/trailingTradeHelper/__tests__/fixtures/binance-exchange-info.json)
- [app/cronjob/trailingTradeHelper/common.js](app/cronjob/trailingTradeHelper/common.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [tradingview/requirements.txt](tradingview/requirements.txt)

</details>



This document provides a comprehensive overview of the Binance Trading Bot's core architecture, explaining the main system components, their interactions, and data flow. For information about specific trading strategies implementation, see [Trading Strategies](#4), and for deployment instructions, see [Deployment and Operations](#7).

## System Overview

The Binance Trading Bot is a Node.js-based application that automates cryptocurrency trading on the Binance exchange. Its architecture consists of several key components that work together to provide a complete trading solution.

```mermaid
graph TD
    User["User"] --> WebUI["Web UI (React)"]
    WebUI <--> |"WebSocket"| Backend["Node.js Backend"]
    Backend --> BinanceAPI["Binance Exchange API"]
    Backend --> TradingViewAPI["TradingView API"]
    
    subgraph "Storage"
        MongoDB[(MongoDB)]
        Redis[(Redis Cache)]
    end
    
    Backend <--> MongoDB
    Backend <--> Redis
    
    subgraph "Notifications"
        Slack["Slack Notifications"]
        LocalTunnel["Local Tunnel"]
    end
    
    Backend --> Slack
    LocalTunnel --> WebUI
```

Sources:
- [package.json:1-26]()
- [package.json:42-72]()
- [README.md:32-49]()

## Core Components and Data Flow

The system comprises several core components that interact to provide the trading functionality:

### Backend Components

The backend is the heart of the system, handling all trading logic, API communications, and data management.

```mermaid
graph TD
    subgraph "Backend Core Components"
        Server["server.js (Express)"]
        TrailingTrade["Trailing Trade (app/cronjob/trailingTrade)"]
        TrailingTradeHelper["Trailing Trade Helper (app/cronjob/trailingTradeHelper)"]
        Helpers["Helper Functions (app/helpers)"]
    end
    
    Server --> TrailingTrade
    TrailingTrade --> TrailingTradeHelper
    TrailingTrade --> Helpers
    TrailingTradeHelper --> Helpers
    
    subgraph "External Services"
        BinanceClient["Binance Client (binance-api-node)"]
        TradingView["TradingView Service (tradingview/server.js)"]
    end
    
    TrailingTrade --> BinanceClient
    TrailingTrade --> TradingView
    
    subgraph "Data Storage"
        MongoDB[(MongoDB)]
        Redis[(Redis Cache)]
    end
    
    TrailingTrade <--> MongoDB
    TrailingTrade <--> Redis
    TrailingTradeHelper <--> MongoDB
    TrailingTradeHelper <--> Redis
    
    subgraph "Communication"
        WebSocket["WebSocket Server"]
        PubSub["PubSub"]
        Slack["Slack Notifications"]
    end
    
    Server --> WebSocket
    TrailingTrade --> PubSub
    PubSub --> WebSocket
    TrailingTrade --> Slack
```

Sources:
- [app/cronjob/trailingTradeHelper/common.js:1-5]()
- [package.json:42-72]()

### Trailing Trade System

The Trailing Trade system is the core trading engine of the bot. It implements the trading strategy through a series of steps executed in sequence.

```mermaid
graph TD
    subgraph "Trailing Trade Process"
        TT["trailingTrade/index.js"] --> GetSymbols["Get Symbols"]
        GetSymbols --> GetAccountInfo["Get Account Info"]
        GetAccountInfo --> GetOpenOrders["Get Open Orders"]
        GetOpenOrders --> GetIndicators["Get Indicators"]
        GetIndicators --> DetermineAction["Determine Action"]
        DetermineAction --> |"action = buy"| PlaceBuyOrder["Place Buy Order"]
        DetermineAction --> |"action = sell"| PlaceSellOrder["Place Sell Order"]
        DetermineAction --> |"action = not-determined"| HandleOpenOrders["Handle Open Orders"]
    end
    
    subgraph "Common Helper Functions"
        Common["trailingTradeHelper/common.js"]
        CacheExchangeSymbols["cacheExchangeSymbols"]
        GetAccountInfo2["getAccountInfo"]
        GetOpenOrders2["getOpenOrdersFromAPI"]
        GetLastBuyPrice["getLastBuyPrice"]
        SaveLastBuyPrice["saveLastBuyPrice"]
        CalculateLastBuyPrice["calculateLastBuyPrice"]
        IsActionDisabled["isActionDisabled"]
        SaveOverrideAction["saveOverrideAction"]
    end
    
    TT --> Common
    PlaceBuyOrder --> GetLastBuyPrice
    PlaceBuyOrder --> SaveLastBuyPrice
    PlaceSellOrder --> CalculateLastBuyPrice
    DetermineAction --> IsActionDisabled
    PlaceBuyOrder --> SaveOverrideAction
```

Sources:
- [app/cronjob/trailingTrade/step/place-buy-order.js:1-15]()
- [app/cronjob/trailingTradeHelper/common.js:46-96]()
- [app/cronjob/trailingTradeHelper/common.js:159-212]()
- [app/cronjob/trailingTradeHelper/common.js:285-330]()

### Order Processing Flow

Below is a detailed diagram of the buy order processing flow, a critical part of the trading system:

```mermaid
flowchart TD
    Start["place-buy-order.js"] --> CheckAction["Check if action is 'buy'"]
    CheckAction -- "No" --> ReturnNoAction["Return without changes"]
    CheckAction -- "Yes" --> CheckOpenOrders["Check for open orders"]
    
    CheckOpenOrders -- "Has open orders" --> ReturnOpenOrders["Return with open orders message"]
    CheckOpenOrders -- "No open orders" --> CheckGridTrade["Check current grid trade"]
    
    CheckGridTrade -- "Not defined" --> ReturnNoGridTrade["Return with no grid trade message"]
    CheckGridTrade -- "Defined" --> CheckTradingView["Check TradingView recommendations"]
    
    CheckTradingView -- "Not allowed" --> QueueAction["Queue buy action for later"]
    CheckTradingView -- "Allowed" --> CheckMinMax["Check min/max purchase amounts"]
    
    CheckMinMax -- "Invalid config" --> ReturnInvalidConfig["Return with invalid config message"]
    CheckMinMax -- "Valid config" --> CalculateOrderParams["Calculate order parameters"]
    
    CalculateOrderParams --> CheckTradingEnabled["Check if trading is enabled"]
    CheckTradingEnabled -- "Disabled" --> ReturnDisabled["Return with trading disabled message"]
    CheckTradingEnabled -- "Enabled" --> CheckAPILimit["Check Binance API limit"]
    
    CheckAPILimit -- "Exceeded" --> ReturnAPILimit["Return with API limit message"]
    CheckAPILimit -- "OK" --> PlaceOrder["Place STOP_LOSS_LIMIT buy order"]
    
    PlaceOrder --> SaveGridTradeOrder["Save grid trade order"]
    SaveGridTradeOrder --> SaveOrderStats["Save order statistics"]
    SaveOrderStats --> RefreshData["Refresh orders and account info"]
    RefreshData --> ReturnSuccess["Return success message"]
```

Sources:
- [app/cronjob/trailingTrade/step/place-buy-order.js:24-341]()

## Data Management

The system uses two primary data storage mechanisms:

### MongoDB

MongoDB provides persistent storage for:
- Configuration (global and symbol-specific)
- Last buy prices for each symbol
- Grid trade orders
- Trade history
- System logs

Key collections:
- `trailing-trade-symbols`
- `trailing-trade-grid-trade-orders`
- `trailing-trade-configurations`
- `trailing-trade-logs`

### Redis Cache

Redis is used for caching frequently accessed data:
- Exchange information
- Account information
- Symbol information
- Open orders
- Technical indicators

Key cache entries:
- `trailing-trade-common`: General exchange data
- `trailing-trade-symbols`: Symbol-specific data
- `trailing-trade-open-orders`: Open orders by symbol
- `trailing-trade-override`: Override actions for symbols

```mermaid
flowchart TD
    subgraph "Data Flow"
        BinanceAPI["Binance API"] --> |"Market Data"| Backend["Backend"]
        TViewAPI["TradingView API"] --> |"Technical Analysis"| Backend
        
        Backend --> |"Process Data"| Cache[(Redis Cache)]
        Backend --> |"Store Configuration"| DB[(MongoDB)]
        Backend --> |"Store Trade History"| DB
        Backend --> |"WebSocket Updates"| Frontend["Frontend"]
        
        Frontend --> |"User Configuration"| Backend
        Frontend --> |"Manual Trade Actions"| Backend
    end
    
    subgraph "Cache Data Types"
        Cache --> Symbols["Exchange Symbols"]
        Cache --> AccountInfo["Account Info"]
        Cache --> OpenOrders["Open Orders"]
        Cache --> Indicators["Technical Indicators"]
    end
    
    subgraph "Persistent Data Types"
        DB --> Config["Configuration"]
        DB --> LastBuyPrice["Last Buy Prices"]
        DB --> GridTrades["Grid Trade Data"]
        DB --> History["Trade History"]
        DB --> Logs["System Logs"]
    end
```

Sources:
- [app/cronjob/trailingTradeHelper/common.js:17-35]()
- [app/cronjob/trailingTradeHelper/common.js:177-183]()
- [app/cronjob/trailingTradeHelper/common.js:285-330]()

## Communication Mechanisms

### WebSocket

WebSockets provide real-time bidirectional communication between the backend and frontend:
- Pushing market data updates to the frontend
- Sending trading notifications
- Updating UI components when state changes

### PubSub

The PubSub system facilitates internal event-driven communication:
- `frontend-notification`: For sending notifications to the frontend
- Symbol-specific events for trading updates
- System events for configuration changes

```mermaid
sequenceDiagram
    participant TrailingTrade
    participant PubSub
    participant WebSocket
    participant Frontend
    
    TrailingTrade->>PubSub: Publish event (e.g., trade execution)
    PubSub->>WebSocket: Forward event
    WebSocket->>Frontend: Send real-time update
    Frontend->>WebSocket: Send user action
    WebSocket->>TrailingTrade: Process user action
```

Sources:
- [app/cronjob/trailingTradeHelper/common.js:4]()
- [app/cronjob/trailingTradeHelper/common.js:503-524]()

## Authentication

The bot implements a JWT-based authentication system for the frontend:

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant JWTVerifier as "JWT Verifier (verifyAuthenticated)"
    
    User->>Frontend: Access application
    alt Authentication Enabled
        Frontend->>Backend: Request authentication
        Backend->>JWTVerifier: Verify auth token
        JWTVerifier-->>Backend: Token validity result
        alt Token Valid
            Backend-->>Frontend: Authentication successful
            Frontend-->>User: Show dashboard
        else Token Invalid
            Backend-->>Frontend: Authentication failed
            Frontend-->>User: Show login screen
            User->>Frontend: Enter password
            Frontend->>Backend: Authenticate with password
            Backend-->>Frontend: Provide JWT token
            Frontend-->>User: Show dashboard
        end
    else Authentication Disabled
        Backend-->>Frontend: No authentication required
        Frontend-->>User: Show dashboard
    end
```

Sources:
- [app/cronjob/trailingTradeHelper/common.js:609-631]()
- [README.md:293-295]()

## Helper Functions

The Trailing Trade Helper module provides essential utility functions used throughout the system:

| Function | Purpose |
|----------|---------|
| `cacheExchangeSymbols` | Caches exchange symbols information |
| `getAccountInfo` | Retrieves account information |
| `getOpenOrdersFromAPI` | Fetches open orders from Binance |
| `getLastBuyPrice` | Gets the last buy price for a symbol |
| `saveLastBuyPrice` | Saves the last buy price for a symbol |
| `removeLastBuyPrice` | Removes the last buy price record |
| `calculateLastBuyPrice` | Recalculates the last buy price after a buy |
| `disableAction` | Temporarily disables trading actions |
| `isActionDisabled` | Checks if trading action is disabled |
| `saveOverrideAction` | Saves an override action for a symbol |
| `getSymbolInfo` | Gets information for a specific symbol |
| `verifyAuthenticated` | Verifies JWT authentication token |

Sources:
- [app/cronjob/trailingTradeHelper/common.js:46-96]()
- [app/cronjob/trailingTradeHelper/common.js:159-212]()
- [app/cronjob/trailingTradeHelper/common.js:285-330]()
- [app/cronjob/trailingTradeHelper/common.js:342-379]()
- [app/cronjob/trailingTradeHelper/common.js:533-600]()
- [app/cronjob/trailingTradeHelper/common.js:609-631]()

## Deployment Architecture

The application is containerized using Docker for easy deployment across different environments:

```mermaid
graph TD
    subgraph "Docker Compose Environment"
        BinanceBot["binance-trading-bot (Node.js)"]
        TradingView["tradingview (Python Flask)"]
        Redis["binance-redis"]
        MongoDB["binance-mongo"]
        MongoExpress["binance-mongo-express (optional)"]
    end
    
    BinanceBot <--> TradingView
    BinanceBot <--> Redis
    BinanceBot <--> MongoDB
    MongoExpress <--> MongoDB
    
    subgraph "Deployment Options"
        Dev["Development"]
        Prod["Production/Server"]
        RPi["Raspberry Pi"]
    end
    
    Dev --> |"docker-compose.yml"| BinanceBot
    Prod --> |"docker-compose.server.yml"| BinanceBot
    RPi --> |"docker-compose.rpi.yml"| BinanceBot
    
    subgraph "CI/CD Pipeline"
        GitHub["GitHub Repository"]
        GHActions["GitHub Actions"]
        DockerHub["Docker Hub"]
    end
    
    GitHub --> GHActions
    GHActions --> DockerHub
    DockerHub --> Prod
    DockerHub --> RPi
```

Sources:
- [.github/workflows/push.yml:28-83]()
- [README.md:301-320]()

## Conclusion

The Binance Trading Bot's architecture is designed for flexibility, reliability, and ease of use. The separation of concerns between the frontend, backend, and data storage components allows for maintainable code and extensible functionality. The modular Trailing Trade system enables implementing different trading strategies while maintaining a consistent user experience.

The WebSocket communication system provides real-time updates, while the Redis caching layer ensures good performance even with frequent data access. MongoDB's document-oriented storage fits well with the flexible configuration needs of the trading bot.

This core architecture serves as the foundation for the bot's more specialized features, such as grid trading, risk management, and TradingView integration, which are covered in other sections of the documentation.

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/cronjob/trailingTrade/step/__tests__/place-buy-order.test.js](app/cronjob/trailingTrade/step/__tests__/place-buy-order.test.js)
- [app/cronjob/trailingTrade/step/place-buy-order.js](app/cronjob/trailingTrade/step/place-buy-order.js)
- [app/cronjob/trailingTradeHelper/__tests__/common.test.js](app/cronjob/trailingTradeHelper/__tests__/common.test.js)
- [app/cronjob/trailingTradeHelper/__tests__/fixtures/binance-exchange-info.json](app/cronjob/trailingTradeHelper/__tests__/fixtures/binance-exchange-info.json)
- [app/cronjob/trailingTradeHelper/common.js](app/cronjob/trailingTradeHelper/common.js)
- [app/frontend/websocket/handlers/__tests__/fixtures/latest-stats-authenticated.json](app/frontend/websocket/handlers/__tests__/fixtures/latest-stats-authenticated.json)
- [app/frontend/websocket/handlers/__tests__/fixtures/latest-stats-not-authenticated-unlock-list.json](app/frontend/websocket/handlers/__tests__/fixtures/latest-stats-not-authenticated-unlock-list.json)
- [app/frontend/websocket/handlers/__tests__/latest.test.js](app/frontend/websocket/handlers/__tests__/latest.test.js)
- [app/frontend/websocket/handlers/latest.js](app/frontend/websocket/handlers/latest.js)
- [app/helpers/logger.js](app/helpers/logger.js)
- [docker-compose.rpi.yml](docker-compose.rpi.yml)
- [docker-compose.server.yml](docker-compose.server.yml)
- [docker-compose.yml](docker-compose.yml)
- [public/js/Status.js](public/js/Status.js)
- [tradingview/main.py](tradingview/main.py)

</details>



This document provides a detailed overview of the Binance Trading Bot's backend architecture, including core components, data flow, and service interactions. For information about the frontend architecture, see [Frontend Architecture](#3.2).

## 1. Architecture Overview

The Binance Trading Bot backend is built on Node.js and follows a modular architecture pattern. It interacts with external APIs (Binance Exchange and TradingView), stores data in MongoDB, and uses Redis for caching.

```mermaid
flowchart TB
    subgraph "Backend Components"
        NodeBackend["Node.js Backend Server"]
        TrailingTrade["Trailing Trade Logic"]
        OrderManagement["Order Management"]
        HelperModules["Helper Modules"]
        CacheManagement["Cache Management"]
    end

    subgraph "External Services"
        BinanceAPI["Binance Exchange API"]
        TradingViewSvc["TradingView Service<br>(Python Flask)"]
    end

    subgraph "Storage"
        MongoDB[(MongoDB)]
        Redis[(Redis Cache)]
    end

    subgraph "Frontend Communication"
        WebSocket["WebSocket Server"]
    end

    NodeBackend --> TrailingTrade
    NodeBackend --> OrderManagement
    NodeBackend --> HelperModules
    NodeBackend --> CacheManagement
    NodeBackend <--> WebSocket
    
    TrailingTrade <--> BinanceAPI
    TrailingTrade <--> TradingViewSvc
    
    OrderManagement <--> BinanceAPI
    
    NodeBackend <--> MongoDB
    NodeBackend <--> Redis
    
    WebSocket <--> Client["Web UI Client"]
```

Sources:
- `docker-compose.yml`
- `app/cronjob/trailingTradeHelper/common.js`
- `app/frontend/websocket/handlers/latest.js`

## 2. Core Backend Components

### 2.1 Node.js Backend Server

The main application server handles all trading logic, data processing, and communication with external services. It's structured around several key subsystems:

```mermaid
flowchart TB
    subgraph "Node.js Backend"
        Cronjobs["Cronjobs"]
        HelperModules["Helper Modules"]
        WebSocketServer["WebSocket Server"]
        TradingLogic["Trading Logic"]
    end
    
    subgraph "Cronjobs"
        TrailingTrade["Trailing Trade"]
        TradeIndicator["Trade Indicator"]
        RefreshAccount["Refresh Account Info"]
    end
    
    subgraph "Helper Modules"
        BinanceHelper["Binance"]
        CacheHelper["Cache"]
        MongoHelper["MongoDB"]
        LoggerHelper["Logger"]
        SlackHelper["Slack"]
        PubSubHelper["PubSub"]
    end
    
    subgraph "WebSocket Handlers"
        LatestHandler["Latest Data"]
        SettingsHandler["Settings"]
        OrdersHandler["Orders"]
        LogsHandler["Logs"]
    end
    
    Cronjobs --> TrailingTrade
    Cronjobs --> TradeIndicator
    Cronjobs --> RefreshAccount
    
    WebSocketServer --> WebSocketHandlers["WebSocket Handlers"]
    WebSocketHandlers --> LatestHandler
    WebSocketHandlers --> SettingsHandler
    WebSocketHandlers --> OrdersHandler
    WebSocketHandlers --> LogsHandler
    
    TradingLogic --> TradeSteps["Trade Steps"]
    TradeSteps --> GetSymbols["Get Symbols"]
    TradeSteps --> GetOpenOrders["Get Open Orders"]
    TradeSteps --> DetermineAction["Determine Action"]
    TradeSteps --> PlaceBuyOrder["Place Buy Order"]
    TradeSteps --> PlaceSellOrder["Place Sell Order"]
    
    TrailingTrade --> TradingLogic
```

Sources:
- `app/cronjob/trailingTradeHelper/common.js`
- `app/frontend/websocket/handlers/latest.js`
- `app/frontend/websocket/handlers/__tests__/latest.test.js`
- `app/cronjob/trailingTrade/step/place-buy-order.js`

### 2.2 TradingView Service

A separate Python-based service that provides technical analysis indicators. This service processes requests from the main Node.js backend and returns trading indicators.

```mermaid
flowchart LR
    NodeBackend["Node.js Backend"] -- "Requests indicators<br>(symbols, interval, screener)" --> TradingViewService
    TradingViewService -- "Returns analysis<br>(summary, oscillators, moving averages)" --> NodeBackend
    
    subgraph "TradingView Service (Python)"
        TradingViewService["Flask App"]
        TradingViewTA["tradingview_ta library"]
    end
    
    TradingViewService --> TradingViewTA
    TradingViewTA -- "Fetches indicators" --> ExternalTradingView["External TradingView API"]
```

Sources:
- `tradingview/main.py`
- `docker-compose.yml`

### 2.3 Data Storage Components

The backend uses two types of data storage for different purposes:

1. **MongoDB**: For persistent storage of configuration, trade history, and logs
2. **Redis**: For caching real-time data like candles, account information, and active orders

```mermaid
flowchart TB
    subgraph "Node.js Backend"
        TradeLogic["Trading Logic"]
        ConfigManager["Configuration Manager"]
        OrderManager["Order Manager"]
    end
    
    subgraph "MongoDB"
        TradeSymbols["trailing-trade-symbols<br>Collection"]
        GridTradeOrders["trailing-trade-grid-trade-orders<br>Collection"]
        Logs["trailing-trade-logs<br>Collection"]
        Cache["trailing-trade-cache<br>Collection"]
        ClosedTrades["trailing-trade-closed-trades<br>Collection"]
    end
    
    subgraph "Redis"
        CommonCache["trailing-trade-common"]
        SymbolsCache["trailing-trade-symbols"]
        ConfigCache["trailing-trade-configurations"]
        OpenOrdersCache["trailing-trade-open-orders"]
        TradingViewCache["trailing-trade-tradingview"]
        OverrideCache["trailing-trade-override"]
    end
    
    TradeLogic --> TradeSymbols
    TradeLogic --> GridTradeOrders
    TradeLogic --> CommonCache
    TradeLogic --> SymbolsCache
    TradeLogic --> OpenOrdersCache
    TradeLogic --> TradingViewCache
    
    ConfigManager --> ConfigCache
    OrderManager --> GridTradeOrders
    OrderManager --> OpenOrdersCache
    
    LoggingSystem["Logging System"] --> Logs
```

Sources:
- `app/cronjob/trailingTradeHelper/common.js`
- `app/frontend/websocket/handlers/latest.js`
- `app/helpers/logger.js`

## 3. Backend Data Flow

The backend operates with several data flows that process different types of information:

### 3.1 Market Data Flow

```mermaid
flowchart LR
    BinanceAPI["Binance API"] -- "Market Data<br>Account Info<br>Orders" --> NodeBackend["Node.js Backend"]
    NodeBackend -- "Cache Market Data" --> Redis[(Redis)]
    NodeBackend -- "Store Trade History" --> MongoDB[(MongoDB)]
    
    TradingView["TradingView API"] -- "Technical Indicators" --> NodeBackend
    NodeBackend -- "Cache Indicators" --> Redis
    
    NodeBackend -- "Real-time Updates" --> WebSocket["WebSocket Server"]
    WebSocket -- "UI Updates" --> Client["Browser Client"]
    Client -- "User Actions" --> WebSocket
    WebSocket -- "Process Actions" --> NodeBackend
    
    NodeBackend -- "Execute Orders" --> BinanceAPI
```

Sources:
- `app/cronjob/trailingTradeHelper/common.js`
- `app/frontend/websocket/handlers/latest.js`

### 3.2 Order Processing Flow

```mermaid
flowchart TB
    Frontend["Frontend"] -- "Manual Order<br>Configuration Changes" --> WebSocket["WebSocket Server"]
    WebSocket --> Backend["Backend Server"]
    
    subgraph "Backend Processing"
        Backend --> TrailingTrade["Trailing Trade<br>Processing"]
        TrailingTrade --> DetermineAction["Determine Action"]
        DetermineAction --> |"Buy Signal"| PlaceBuyOrder["Place Buy Order"]
        DetermineAction --> |"Sell Signal"| PlaceSellOrder["Place Sell Order"]
        DetermineAction --> |"Wait"| NoAction["No Action"]
        
        PlaceBuyOrder --> CacheBuyOrder["Cache Order"]
        PlaceSellOrder --> CacheSellOrder["Cache Order"]
        
        CacheBuyOrder --> RefreshOrderStatus["Refresh Order Status"]
        CacheSellOrder --> RefreshOrderStatus
    end
    
    RefreshOrderStatus -- "Execute Order" --> BinanceAPI["Binance Exchange API"]
    BinanceAPI -- "Order Status" --> RefreshOrderStatus
    
    RefreshOrderStatus -- "Update Status" --> WebSocket
    WebSocket -- "Status Update" --> Frontend
```

Sources:
- `app/cronjob/trailingTrade/step/place-buy-order.js`
- `app/cronjob/trailingTradeHelper/common.js`

## 4. Key Backend Services

### 4.1 Trading Logic Service

The trading logic is implemented primarily through the Trailing Trade system, which processes market data and determines trading actions:

```mermaid
flowchart TB
    subgraph "Trailing Trade Processing"
        GetGlobalConfiguration["Get Global Configuration"]
        GetSymbolConfiguration["Get Symbol Configuration"]
        GetSymbolInfo["Get Symbol Information"] 
        GetLastCandle["Get Last Candle"]
        GetIndicators["Get Technical Indicators"]
        DetermineAction["Determine Action"]
        
        subgraph "Order Actions"
            PlaceBuyOrder["Place Buy Order"]
            PlaceSellOrder["Place Sell Order"]
            HandleOpenOrders["Handle Open Orders"]
            EnsureGridTradeOrder["Ensure Grid Trade Order Executed"]
        end
    end
    
    GetGlobalConfiguration --> GetSymbolConfiguration
    GetSymbolConfiguration --> GetSymbolInfo
    GetSymbolInfo --> GetLastCandle
    GetLastCandle --> GetIndicators
    GetIndicators --> DetermineAction
    
    DetermineAction --> |"Buy Signal"| PlaceBuyOrder
    DetermineAction --> |"Sell Signal"| PlaceSellOrder
    DetermineAction --> |"Has Open Orders"| HandleOpenOrders
    
    PlaceBuyOrder --> EnsureGridTradeOrder
    PlaceSellOrder --> EnsureGridTradeOrder
    HandleOpenOrders --> EnsureGridTradeOrder
```

Sources:
- `app/cronjob/trailingTradeHelper/common.js`
- `app/cronjob/trailingTrade/step/place-buy-order.js`

### 4.2 Helper Functions

The backend relies on multiple helper functions organized in the `trailingTradeHelper` module:

| Function Group | Key Functions | Purpose |
|---------------|--------------|---------|
| **Exchange Information** | `cacheExchangeSymbols`, `getCachedExchangeInfo` | Cache and retrieve exchange information from Binance |
| **Account Information** | `getAccountInfo`, `getAccountInfoFromAPI` | Get account balance and trading capabilities |
| **Order Management** | `getOpenOrdersFromAPI`, `getAndCacheOpenOrdersForSymbol` | Retrieve and manage open orders |
| **Trading History** | `getLastBuyPrice`, `saveLastBuyPrice` | Track purchase history for symbols |
| **Cache Management** | `getCacheTrailingTradeSymbols`, `getCacheTrailingTradeTotalProfitAndLoss` | Handle cached trading data |
| **Action Management** | `disableAction`, `isActionDisabled` | Control trading actions |
| **API Limiting** | `getAPILimit`, `isExceedAPILimit` | Prevent API rate limit issues |

Sources:
- `app/cronjob/trailingTradeHelper/common.js`
- `app/cronjob/trailingTradeHelper/__tests__/common.test.js`

### 4.3 WebSocket Service

The WebSocket service facilitates real-time communication with the frontend:

```mermaid
flowchart TB
    subgraph "WebSocket Server"
        HandleLatest["handleLatest"]
        HandleAuth["handleAuth"]
        HandleSymbol["handleSymbol"]
        HandleOrder["handleOrder"]
        HandleLogs["handleLogs"]
        HandleSetting["handleSetting"]
    end
    
    HandleLatest -- "Get Data" --> CommonHelper["Common Helper Functions"]
    HandleLatest -- "Fetch Configuration" --> ConfigHelper["Configuration Helper"]
    
    CommonHelper --> |"Get Cache"| Redis[(Redis)]
    CommonHelper --> |"Get Status"| MongoDB[(MongoDB)]
    
    HandleLatest -- "Send Data" --> Client["Frontend Client"]
    Client -- "Request Data" --> HandleLatest
    
    HandleAuth -- "Verify Credentials" --> AuthSystem["Authentication System"]
    HandleSymbol -- "Process Symbol" --> SymbolProcessor["Symbol Processor"]
    HandleOrder -- "Process Order" --> OrderProcessor["Order Processor"]
```

Sources:
- `app/frontend/websocket/handlers/latest.js`
- `app/frontend/websocket/handlers/__tests__/latest.test.js`

## 5. Deployment Architecture

The system is designed to run in containerized environments with different configurations for development, production, and Raspberry Pi deployments:

```mermaid
flowchart TB
    subgraph "Docker Compose Deployment"
        subgraph "Application Containers"
            BinanceBot["binance-bot<br>(Node.js Backend)"]
            TradingView["tradingview<br>(Python Flask Service)"]
        end
        
        subgraph "Data Storage Containers"
            Redis["binance-redis<br>(Redis Cache)"]
            MongoDB["binance-mongo<br>(MongoDB)"]
            MongoExpress["binance-mongo-express<br>(MongoDB Admin)"]
        end
        
        DockerNetwork["Docker Network: internal"]
    end
    
    BinanceBot <--> DockerNetwork
    TradingView <--> DockerNetwork
    Redis <--> DockerNetwork
    MongoDB <--> DockerNetwork
    MongoExpress <--> DockerNetwork
    
    BinanceBot <--> |"Port 8080:80"| ExternalAccess["External Access"]
    MongoExpress <--> |"Port 8081:8081"| ExternalAccess
    TradingView <--> |"Port 8082:8082"| ExternalAccess
    
    VolumeRedis["Volume: redis_data"] <--> Redis
    VolumeMongo["Volume: mongo_data"] <--> MongoDB
```

The deployment architecture uses different Docker Compose configurations:

| Configuration | Purpose | Main Differences |
|---------------|---------|-----------------|
| `docker-compose.yml` | Development | Includes volume mounts for code, debug settings |
| `docker-compose.server.yml` | Production | Uses pre-built images, optimized settings |
| `docker-compose.rpi.yml` | Raspberry Pi | Uses ARM-compatible images, resource optimizations |

Sources:
- `docker-compose.yml`
- `docker-compose.server.yml`
- `docker-compose.rpi.yml`

## 6. Logging System

The backend includes a comprehensive logging system to track operations and enable debugging:

```mermaid
flowchart LR
    subgraph "Logger Module"
        BunyanLogger["Bunyan Logger"]
        InfoStream["InfoStream Processor"]
    end
    
    CodeModules["Backend Code"] -- "Log Events" --> BunyanLogger
    BunyanLogger -- "Console Output" --> Stdout["Standard Output"]
    BunyanLogger -- "Filter INFO+ logs" --> InfoStream
    InfoStream -- "Store Logs" --> MongoDB[(MongoDB)]
    
    MongoDB -- "`trailing-trade-logs` Collection" --> UI["Web UI Logs View"]
```

The logger handles:
- Console output for debugging
- Storing important logs in MongoDB
- Avoiding duplicate logs for the same event
- Structured log output with context data

Sources:
- `app/helpers/logger.js`

## 7. Communication with Frontend

The backend primarily communicates with the frontend through WebSocket connections:

```mermaid
flowchart LR
    subgraph "Frontend"
        ReactComponents["React Components"]
        WebSocketClient["WebSocket Client"]
    end
    
    subgraph "Backend"
        WebSocketServer["WebSocket Server"]
        WebSocketHandlers["WebSocket Handlers"]
        DataProcessors["Data Processors"]
    end
    
    ReactComponents <--> WebSocketClient
    WebSocketClient <--> |"JSON Messages"| WebSocketServer
    WebSocketServer <--> WebSocketHandlers
    WebSocketHandlers <--> DataProcessors
    DataProcessors <--> Redis[(Redis)]
    DataProcessors <--> MongoDB[(MongoDB)]
    
    WebSocketHandlers --> |"latest"| HandleLatest["Latest Data Handler"]
    WebSocketHandlers --> |"setting"| HandleSetting["Setting Handler"]
    WebSocketHandlers --> |"symbol"| HandleSymbol["Symbol Handler"]
    WebSocketHandlers --> |"authentication"| HandleAuth["Authentication Handler"]
```

The WebSocket communication uses a standardized message format with:
- Message type identifier
- Authentication status
- Data payload specific to the message type
- Result status

Sources:
- `app/frontend/websocket/handlers/latest.js`
- `app/frontend/websocket/handlers/__tests__/latest.test.js`
- `public/js/Status.js`

## Summary

The Binance Trading Bot backend is a modular Node.js application that integrates with MongoDB, Redis, Binance API, and a Python-based TradingView service. It handles all trading logic, data storage, and real-time communication with the frontend. The architecture is designed to be containerized for easy deployment in various environments.

The backend processes market data, applies trading strategies, manages orders, and communicates status to the frontend using WebSockets. Its modular design allows for extension and customization of trading strategies while maintaining core functionality.

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Gruntfile.js](Gruntfile.js)
- [app/frontend/websocket/handlers/__tests__/fixtures/latest-stats-invalid-cache.json](app/frontend/websocket/handlers/__tests__/fixtures/latest-stats-invalid-cache.json)
- [public/css/App.css](public/css/App.css)
- [public/index.html](public/index.html)
- [public/index.prod.html](public/index.prod.html)
- [public/js/APIError.js](public/js/APIError.js)
- [public/js/AccountWrapper.js](public/js/AccountWrapper.js)
- [public/js/AccountWrapperAsset.js](public/js/AccountWrapperAsset.js)
- [public/js/App.js](public/js/App.js)
- [public/js/FilterIcon.js](public/js/FilterIcon.js)
- [public/js/OrderStats.js](public/js/OrderStats.js)

</details>



This page documents the frontend architecture of the Binance Trading Bot. It covers the structure, components, data flow, and build process of the web user interface. For information about the backend architecture, see [Backend Architecture](#3.1).

## 1. Overview

The frontend of the Binance Trading Bot is a single-page application built with React that provides a comprehensive interface for monitoring and managing trading activities. It communicates with the backend via WebSockets, enabling real-time updates of trading information, account balances, and order statuses.

```mermaid
flowchart TD
    subgraph "Frontend Architecture"
        UI["Web UI (React)"]
        WS["WebSocket Client"]
        Components["UI Components"]
        State["Application State"]
        
        UI --> Components
        UI --> WS
        WS --> State
        State --> Components
    end
    
    subgraph "Backend"
        BE["Node.js Backend"]
    end
    
    WS <--> BE
```

Sources: 
- [public/js/App.js:164-274]()
- [public/index.html:1-217]()

## 2. Technical Stack

The frontend is built using the following technologies:

| Technology | Purpose |
|------------|---------|
| React | Core UI library |
| React Bootstrap | UI component framework |
| WebSocket | Real-time communication with backend |
| Lodash | Utility functions |
| Notyf | Toast notifications |
| Moment | Date formatting |
| Grunt | Build tool for JS concatenation and minification |
| Babel | JavaScript transpilation |

The application uses a development configuration with unminified scripts for development and a production configuration with optimized, minified files for deployment.

Sources:
- [public/index.html:54-116]()
- [public/index.prod.html:44-75]()
- [Gruntfile.js:1-123]()

## 3. Application Structure

The frontend is organized as a component hierarchy with a central state managed by the main App component.

```mermaid
flowchart TD
    App["App"] --> Header["Header"]
    App --> APIB["App Body"]
    App --> Footer["Footer"]
    
    Header --> FilterIcon["FilterIcon"]
    Header --> SettingIcon["SettingIcon"]
    Header --> ManualTradeIcon["ManualTradeIcon"]
    Header --> DustTransferIcon["DustTransferIcon"]
    
    APIB --> AccountWrapper["AccountWrapper"]
    APIB --> ProfitLossWrapper["ProfitLossWrapper"]
    APIB --> OrderStats["OrderStats"]
    APIB --> CW["CoinWrappers"]
    APIB --> Status["Status"]
    
    CW --> CWs["Multiple CoinWrapper instances (one per trading pair)"]
    
    CWs --> CWSymbol["CoinWrapperSymbol"]
    CWs --> CWAction["CoinWrapperAction"]
    CWs --> CWBalance["CoinWrapperBalance"]
    CWs --> CWBuySignal["CoinWrapperBuySignal"]
    CWs --> CWSellSignal["CoinWrapperSellSignal"]
    CWs --> CWTViews["CoinWrapperTradingViews"]
```

Sources:
- [public/js/App.js:498-559]()
- [public/index.html:120-216]()

### 3.1 Main App Component

The `App` component is the entry point of the application. It:
- Manages the WebSocket connection to the backend
- Maintains the application state
- Handles routing logic based on authentication and API status
- Renders the appropriate child components

The app maintains a comprehensive state object that contains all trading data, configuration, and UI settings. This central state is passed down to child components as props.

Sources:
- [public/js/App.js:4-67]()
- [public/js/App.js:365-392]()

### 3.2 State Management

The application uses React's built-in state management. The main state in the `App` component includes:

```mermaid
classDiagram
    class AppState {
        webSocket: Object
        packageVersion: String
        gitHash: String
        configuration: Object
        orderStats: Object
        exchangeSymbols: Array
        symbols: Array
        apiInfo: Object
        accountInfo: Object
        closedTrades: Array
        publicURL: String
        dustTransfer: Object
        availableSortOptions: Array
        selectedSortOption: Object
        searchKeyword: String
        isLoaded: Boolean
        isAuthenticated: Boolean
        botOptions: Object
        authToken: String
        totalProfitAndLoss: Object
        streamsCount: Number
        page: Number
        totalPages: Number
    }
```

Sources:
- [public/js/App.js:8-66]()

## 4. WebSocket Communication

The frontend establishes a WebSocket connection with the backend to receive real-time updates and send commands.

```mermaid
sequenceDiagram
    participant App as "App Component"
    participant WebSocket as "WebSocket"
    participant Backend as "Backend Server"
    
    App->>WebSocket: connectWebSocket()
    WebSocket->>Backend: Connect
    Backend-->>WebSocket: Connection established
    WebSocket-->>App: onopen event
    
    loop Every second
        App->>WebSocket: requestLatest()
        WebSocket->>Backend: Send "latest" command
        Backend-->>WebSocket: Send latest data
        WebSocket-->>App: onmessage event
        App->>App: Update state
    end
    
    Note over App,Backend: User interactions
    App->>WebSocket: sendWebSocket(command, data)
    WebSocket->>Backend: Send command
    Backend-->>WebSocket: Send response
    WebSocket-->>App: onmessage event (notification)
    App->>App: Display notification toast
```

### 4.1 WebSocket Connection

The `connectWebSocket()` method establishes the connection and sets up event handlers for WebSocket events. It also implements automatic reconnection if the connection is lost.

Sources:
- [public/js/App.js:163-273]()
- [public/js/App.js:292-299]()

### 4.2 Data Handling

The WebSocket `onmessage` event handler processes different message types:
- `latest`: Updates the application state with the latest data
- `notification`: Displays toast notifications
- `dust-transfer-get-result`: Updates the dust transfer state
- `exchange-symbols-get-result`: Updates the exchange symbols list

Sources:
- [public/js/App.js:189-253]()

## 5. UI Components

The frontend is composed of several key UI components:

### 5.1 Header Component

The Header contains application navigation controls, filter options, and provides access to global settings.

Sources:
- [public/js/App.js:499-510]()
- [public/js/FilterIcon.js:1-264]()

### 5.2 Account and Balance Components

The `AccountWrapper` component displays asset balances and account information. It includes:
- Total balance per asset
- Free and locked amounts
- Estimated values in quote currency

Sources:
- [public/js/AccountWrapper.js:1-84]()
- [public/js/AccountWrapperAsset.js:1-69]()

### 5.3 CoinWrapper Components

The `CoinWrapper` component is the core display unit for each trading pair. It shows:
- Current price and trading status
- Buy and sell signals
- Balance information for the pair
- Action buttons for manual trading
- TradingView indicators

Sources:
- [public/js/App.js:414-446]()

### 5.4 Order Statistics

The `OrderStats` component displays summary information about open orders and trades.

Sources:
- [public/js/OrderStats.js:1-67]()

## 6. Styling and Layout

The frontend uses a responsive layout primarily styled with CSS and Bootstrap components. The UI adapts to different screen sizes, with specific breakpoints defined for coin wrappers.

```mermaid
flowchart LR
    subgraph "Responsive Breakpoints"
        direction TB
        XL["X-Large (>3300px)"]
        L["Large (1650-3300px)"]
        M["Medium (1100-1650px)"]
        S["Small (825-1100px)"]
        XS["X-Small (<825px)"]
    end
    
    subgraph "CoinWrapper Columns"
        direction TB
        XL12["12 columns"]
        L6["6 columns"]
        M4["4 columns"]
        S3["3 columns"]
        XS2["2 columns"]
        XXS1["1 column (<550px)"]
    end
    
    XL --> XL12
    L --> L6
    M --> M4
    S --> S3
    XS --> XS2
    XS --> XXS1
```

The application uses a dark theme with consistent color coding:
- Green for buy-related elements and positive changes
- Red for sell-related elements and negative changes
- Blue for informational elements

Sources:
- [public/css/App.css:1-1115]()
- [public/css/App.css:316-349]()

## 7. Build and Deployment Process

The frontend build process involves several stages to prepare the application for production deployment.

```mermaid
flowchart TD
    subgraph "Development"
        JSSrc["JavaScript Source Files"]
        CSSSrc["CSS Source Files"]
        HTML["HTML Templates"]
    end
    
    subgraph "Build Process"
        Babel["Babel Transpilation"]
        Concat["JavaScript Concatenation"]
        CSSMin["CSS Minification"]
        HTMLProd["Production HTML"]
    end
    
    subgraph "Production"
        AppMin["App.min.js"]
        CSSMin2["App.min.css"]
        IndexHTML["index.html"]
    end
    
    JSSrc --> Babel
    Babel --> Concat
    Concat --> AppMin
    
    CSSSrc --> CSSMin
    CSSMin --> CSSMin2
    
    HTML --> HTMLProd
    HTMLProd --> IndexHTML
```

### 7.1 Development and Production Builds

The application has separate configurations for development and production:

- **Development**: Uses unminified files, React development build, and in-browser Babel transpilation
- **Production**: Uses pre-compiled and minified assets with React production build

The Dockerfile defines three stages:
1. Development stage: Sets up the environment for development
2. Build stage: Compiles and optimizes the frontend assets
3. Production stage: Creates the final image with optimized assets

Sources:
- [Dockerfile:1-74]()
- [public/index.html:44-60]()
- [public/index.prod.html:44-53]()
- [Gruntfile.js:8-123]()

## 8. Conclusion

The frontend architecture of the Binance Trading Bot is designed to provide a responsive, real-time interface for trading activities. It leverages React, WebSockets, and Bootstrap to create a feature-rich user experience that communicates efficiently with the backend.

The single-page application approach allows for seamless updates without page reloads, while the component-based structure ensures modularity and maintainability. The WebSocket connection provides real-time data updates, making the frontend an effective tool for monitoring and managing cryptocurrency trading.

---

# Page: Trading Strategies

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-cn.md](README.zh-cn.md)
- [app/cronjob/trailingTrade/step/__tests__/place-buy-order.test.js](app/cronjob/trailingTrade/step/__tests__/place-buy-order.test.js)
- [app/cronjob/trailingTrade/step/place-buy-order.js](app/cronjob/trailingTrade/step/place-buy-order.js)
- [app/cronjob/trailingTradeHelper/__tests__/common.test.js](app/cronjob/trailingTradeHelper/__tests__/common.test.js)
- [app/cronjob/trailingTradeHelper/__tests__/fixtures/binance-exchange-info.json](app/cronjob/trailingTradeHelper/__tests__/fixtures/binance-exchange-info.json)
- [app/cronjob/trailingTradeHelper/common.js](app/cronjob/trailingTradeHelper/common.js)
- [config/custom-environment-variables.json](config/custom-environment-variables.json)
- [config/default.json](config/default.json)

</details>



This document explains the core trading strategies implemented in the Binance Trading Bot. It covers how the bot makes buy and sell decisions, implements grid trading, and integrates with TradingView for technical analysis. For information about the overall system architecture, see [Core Architecture](#3).

## Overview of Trading Strategies

The Binance Trading Bot primarily implements two complementary strategies:

1. **Trailing Trade Strategy** - A dynamic approach that follows price movements to achieve better entry and exit points.
2. **Grid Trading** - A methodology for placing multiple buy and sell orders at different price levels to capitalize on price volatility.

These strategies are combined with risk management features and optional TradingView technical analysis integration to create a comprehensive trading system.

```mermaid
flowchart TD
    subgraph "Trading Strategies"
        TT["Trailing Trade Strategy"] --> BUY["Trailing Buy"]
        TT --> SELL["Trailing Sell"]
        
        GT["Grid Trading"] --> BUYGRID["Buy Grid Levels"]
        GT --> SELLGRID["Sell Grid Levels"]
        
        RM["Risk Management"] --> SL["Stop Loss"]
        RM --> ATH["ATH Restriction"]
        RM --> CSM["Conservative Sell Mode"]
        
        TV["TradingView Integration"] --> TA["Technical Analysis"]
        TA --> SIGNAL["Buy/Sell Signal Validation"]
    end
    
    BUY --> PBO["Place Buy Order"]
    SELL --> PSO["Place Sell Order"]
    BUYGRID --> PBO
    SELLGRID --> PSO
    
    SL --> DECISION["Trading Decision"]
    ATH --> DECISION
    CSM --> DECISION
    SIGNAL --> DECISION
    
    DECISION --> ACTION["Execute Trade Action"]
```

Sources: [README.md:34-59](), [config/default.json:96-158]()

## Trailing Trade Strategy Explained

The trailing trade strategy is designed to follow price movements, allowing the bot to buy at lower prices during downtrends and sell at higher prices during uptrends. This is achieved through the use of STOP-LOSS-LIMIT orders that are continuously adjusted as prices change.

### How Trailing Buy Works

When the price starts falling, the bot places a STOP-LOSS-LIMIT order at a certain percentage above the current price. If the price continues to fall, the bot cancels the previous order and places a new one at the adjusted price. This process continues until the price reverses and triggers the buy order.

```mermaid
sequenceDiagram
    participant Market as "Market Price"
    participant Bot as "Trading Bot"
    participant Binance as "Binance Exchange"
    
    Market->>Bot: Price falls to $100
    Bot->>Bot: Calculate stop price: $100 * 1.05 = $105
    Bot->>Bot: Calculate limit price: $100 * 1.051 = $105.1
    Bot->>Binance: Place STOP-LOSS-LIMIT buy order
    
    Market->>Bot: Price falls further to $95
    Bot->>Binance: Cancel previous order
    Bot->>Bot: Calculate new stop price: $95 * 1.05 = $99.75
    Bot->>Bot: Calculate new limit price: $95 * 1.051 = $99.845
    Bot->>Binance: Place new STOP-LOSS-LIMIT buy order
    
    Market->>Bot: Price rises to $100
    Binance->>Bot: Order executed at $99.845
    Bot->>Bot: Record last buy price as $99.845
```

Sources: [README.md:51-108](), [app/cronjob/trailingTrade/step/place-buy-order.js:39-341]()

### How Trailing Sell Works

Similarly, when the price rises above the sell trigger price (based on the last buy price), the bot places a STOP-LOSS-LIMIT order at a certain percentage below the current price. If the price continues to rise, the bot adjusts the order upward to capture a better selling price.

```mermaid
sequenceDiagram
    participant Market as "Market Price"
    participant Bot as "Trading Bot"
    participant Binance as "Binance Exchange"
    
    Note over Bot: Last buy price: $83.80
    Note over Bot: Sell trigger: 1.05 (5% profit)
    
    Market->>Bot: Price rises to $88
    Bot->>Bot: Check if $88 > $83.80 * 1.05 ($87.99)
    Bot->>Bot: Calculate stop price: $88 * 0.97 = $85.36
    Bot->>Bot: Calculate limit price: $88 * 0.969 = $85.272
    Bot->>Binance: Place STOP-LOSS-LIMIT sell order
    
    Market->>Bot: Price rises further to $90
    Bot->>Binance: Cancel previous order
    Bot->>Bot: Calculate new stop price: $90 * 0.97 = $87.30
    Bot->>Bot: Calculate new limit price: $90 * 0.969 = $87.21
    Bot->>Binance: Place new STOP-LOSS-LIMIT sell order
    
    Market->>Bot: Price falls to $87
    Binance->>Bot: Order executed at $87.21
```

Sources: [README.md:149-197](), [app/cronjob/trailingTradeHelper/common.js:285-318]()

## Grid Trading Implementation

Grid trading enhances the trailing trade strategy by allowing multiple buy and sell levels. This creates a grid of orders that can capture profits at different price points and average down during downtrends.

### Grid Trading Configuration

The bot supports configuring multiple grid levels for both buying and selling. Each grid level has its own trigger percentage, stop percentage, limit percentage, and purchase/sell amount.

```mermaid
graph TD
    subgraph "Buy Grid Configuration"
        B1["Grid 1: Trigger: 1%<br>Stop: 1.02%<br>Limit: 1.021%"]
        B2["Grid 2: Trigger: 0.8%<br>Stop: 1.03%<br>Limit: 1.031%"]
        B3["Grid 3: Trigger: 0.7%<br>Stop: 1.04%<br>Limit: 1.041%"]
        
        CurrentPrice["Current Price"] --> |"Falls to"|TriggerPrice["Trigger Price"]
        TriggerPrice --> |"Activates"|B1
        B1 --> |"Price continues to fall to<br>Last Buy Price * 0.8"|B2
        B2 --> |"Price continues to fall to<br>Last Buy Price * 0.7"|B3
    end
    
    subgraph "Sell Grid Configuration"
        S1["Grid 1: Trigger: 1.05%<br>Stop: 0.97%<br>Limit: 0.969%<br>Quantity: 50%"]
        S2["Grid 2: Trigger: 1.08%<br>Stop: 0.95%<br>Limit: 0.949%<br>Quantity: 100%"]
        
        LastBuyPrice["Last Buy Price"] --> |"Current price is 5% higher"|S1
        S1 --> |"After partial sell, price rises 8%<br>above Last Buy Price"|S2
    end
```

Sources: [README.md:56-70](), [README.md:157-165](), [config/default.json:113-157]()

### Buy Grid Strategy

The buy grid strategy allows for multiple entry points as the price falls, helping to average down the cost basis. Each grid is triggered when the price falls to a specific percentage below the previous entry point.

```mermaid
flowchart TD
    subgraph "Buy Grid Trading Process"
        Start["Monitor Price"] --> FirstBuy{First Grid?}
        
        FirstBuy -->|Yes| FLT["Monitor Lowest Price"]
        FirstBuy -->|No| MLP["Monitor Based on Last Buy Price"]
        
        FLT --> TP1["Current Price Reaches Lowest"]
        TP1 --> CP1{"ATH Restriction<br>Passed?"}
        CP1 -->|Yes| P1["Place STOP-LOSS-LIMIT Order"]
        CP1 -->|No| Start
        
        MLP --> TP2["Price Falls to Trigger Point<br>(e.g., 20% below last buy)"]
        TP2 --> P2["Place STOP-LOSS-LIMIT Order"]
        
        P1 --> EXE1["Order Executed"]
        P2 --> EXE2["Order Executed"]
        
        EXE1 --> CALC1["Record Last Buy Price"]
        EXE2 --> CALC2["Recalculate Last Buy Price<br>Based on Average"]
        
        CALC1 --> Start
        CALC2 --> Start
    end
```

Sources: [README.md:51-123](), [app/cronjob/trailingTrade/step/place-buy-order.js:39-341]()

### Sell Grid Strategy

The sell grid strategy enables partial profit-taking at different price levels. Each grid can be configured to sell a percentage of the total holding, allowing for incremental profit-taking as the price increases.

```mermaid
flowchart TD
    subgraph "Sell Grid Trading Process"
        Start["Monitor Price"] --> Check["Check if Current Price > Trigger Price"]
        
        Check --> Yes{"Above Trigger<br>(e.g., 5% profit)"}
        Yes -->|Yes| Place["Place STOP-LOSS-LIMIT<br>Sell Order"]
        Yes -->|No| Start
        
        Place --> PriceRise{"Price<br>Continues<br>Rising?"}
        PriceRise -->|Yes| Cancel["Cancel Previous Order"]
        PriceRise -->|No| Execute["Order Executed"]
        
        Cancel --> NewOrder["Place New Order<br>at Higher Price"]
        NewOrder --> PriceRise
        
        Execute --> PartialSell{"Partial Sell<br>Completed?"}
        PartialSell -->|Yes| NextGrid["Monitor Next Grid<br>Trigger Price"]
        PartialSell -->|No| RemoveBuy["Remove Last Buy Price"]
        
        NextGrid --> Start
        RemoveBuy --> Start
    end
```

Sources: [README.md:149-197](), [app/cronjob/trailingTradeHelper/common.js:319-330]()

## Detailed Buy Order Process

The buy order process involves several steps from determining the action to placing the actual order on the exchange.

```mermaid
flowchart TD
    Start["Determine Action"] --> BuyAction{"Action = Buy?"}
    BuyAction -->|No| End["Skip Buy Process"]
    BuyAction -->|Yes| OpenOrders{"Open Orders Exist?"}
    
    OpenOrders -->|Yes| End
    OpenOrders -->|No| GridTrade{"Current Grid<br>Trade Defined?"}
    
    GridTrade -->|No| End
    GridTrade -->|Yes| TVCheck{"TradingView<br>Check Passed?"}
    
    TVCheck -->|No| QueueAction["Queue Buy Action<br>Check Later"]
    TVCheck -->|Yes| Params["Get Purchase Params:<br>- Min/Max Amount<br>- Stop/Limit Percentages"]
    
    QueueAction --> End
    
    Params --> Balance{"Sufficient<br>Balance?"}
    Balance -->|No| End
    Balance -->|Yes| Calculate["Calculate:<br>- Stop Price<br>- Limit Price<br>- Order Quantity"]
    
    Calculate --> OrderAmount{"Order Amount ><br>Minimum Notional?"}
    OrderAmount -->|No| End
    OrderAmount -->|Yes| TradingEnabled{"Trading<br>Enabled?"}
    
    TradingEnabled -->|No| End
    TradingEnabled -->|Yes| APILimit{"API Limit<br>Exceeded?"}
    
    APILimit -->|Yes| End
    APILimit -->|No| PlaceOrder["Place STOP-LOSS-LIMIT<br>Buy Order"]
    
    PlaceOrder --> SaveOrder["Save Grid Trade Order<br>Information"]
    SaveOrder --> UpdateStats["Update Order Stats"]
    UpdateStats --> RefreshInfo["Refresh Orders &<br>Account Info"]
    RefreshInfo --> End
```

Sources: [app/cronjob/trailingTrade/step/place-buy-order.js:39-341](), [app/cronjob/trailingTradeHelper/common.js:636-675]()

The calculation of buy orders involves determining the order quantity based on available balance and the configured limit price, while ensuring the order meets exchange requirements:

1. Calculate the stop price: `currentPrice * stopPercentage`
2. Calculate the limit price: `currentPrice * limitPercentage`
3. Calculate order quantity: `availableBalance / limitPrice`
4. Adjust for commission: `orderQuantity - (orderQuantity * 0.1/100)`
5. Verify the order meets the minimum notional value: `orderQuantity * limitPrice >= minNotional`

Sources: [app/cronjob/trailingTrade/step/place-buy-order.js:166-214]()

## Detailed Sell Order Process

The sell process is triggered when the current price exceeds the trigger price calculated from the last buy price. Similar to the buy process, it involves checking several conditions before placing the actual sell order.

### Sell Order Calculation

When placing a sell order, the bot:

1. Calculates the trigger price: `lastBuyPrice * triggerPercentage`
2. Verifies the current price is above the trigger price 
3. Calculates the stop price: `currentPrice * stopPercentage`
4. Calculates the limit price: `currentPrice * limitPercentage`
5. Determines the quantity to sell based on `quantityPercentage` setting

### Conservative Sell Mode

The conservative sell mode is a feature that reduces the sell trigger price as the grid gets deeper. This allows securing smaller profits in bear market conditions rather than waiting for higher gains that may not be reached.

```mermaid
flowchart TD
    subgraph "Conservative Sell Mode"
        Start["Monitor Sell Signal"] --> Check{"Conservative<br>Mode Enabled?"}
        
        Check -->|No| Normal["Use Standard<br>Trigger Percentage"]
        Check -->|Yes| GridCount{"Multiple Buy<br>Grids Executed?"}
        
        GridCount -->|No| Normal
        GridCount -->|Yes| Reduce["Reduce Trigger Percentage<br>Based on Factor"]
        
        Reduce --> NewTrigger["Calculate New<br>Trigger Price"]
        Normal --> StandardTrigger["Use Configured<br>Trigger Price"]
        
        NewTrigger --> PlaceOrder["Place Sell Order<br>at Conservative Price"]
        StandardTrigger --> PlaceStandard["Place Sell Order<br>at Standard Price"]
    end
```

Sources: [config/custom-environment-variables.json:280-290](), [CHANGELOG.md:32-32]()

## Risk Management Features

The bot includes several risk management features to protect against excessive losses and optimize trading performance.

### Stop-Loss Feature

The stop-loss feature allows the bot to automatically sell a position if the price falls below a certain threshold (defined as a percentage of the last buy price).

```mermaid
flowchart TD
    subgraph "Stop-Loss Implementation"
        Start["Monitor Price"] --> Enabled{"Stop-Loss<br>Enabled?"}
        
        Enabled -->|No| Continue["Continue<br>Normal Trading"]
        Enabled -->|Yes| Check["Check Current Price<br>vs Last Buy Price"]
        
        Check --> Threshold{"Price Below<br>Max Loss %?"}
        Threshold -->|No| Continue
        Threshold -->|Yes| Execute["Execute Stop-Loss<br>Order"]
        
        Execute --> OrderType{"Order<br>Type?"}
        OrderType -->|Market| Market["Place Market Order<br>for Immediate Execution"]
        OrderType -->|Limit| Limit["Place Limit Order<br>at Current Price"]
        
        Market --> Disable["Disable Buy for<br>Configured Period"]
        Limit --> Disable
        
        Disable --> Log["Log Stop-Loss<br>Execution"]
        Log --> Continue
    end
```

Sources: [config/default.json:148-153](), [README.md:254-254]()

### ATH (All-Time High) Restriction

The ATH restriction prevents the bot from buying when the current price is too close to the all-time high, reducing the risk of buying at peak prices.

```mermaid
flowchart TD
    subgraph "ATH Restriction"
        Start["Get Candle Data"] --> Enabled{"ATH Restriction<br>Enabled?"}
        
        Enabled -->|No| Allow["Allow Buy Decision"]
        Enabled -->|Yes| Calculate["Calculate ATH from<br>Historical Candles"]
        
        Calculate --> Restrict["Calculate Restriction<br>Price = ATH * restrictionPercentage"]
        Restrict --> Compare{"Current Price ><br>Restriction Price?"}
        
        Compare -->|Yes| Block["Block Buy Decision"]
        Compare -->|No| Allow
    end
```

Sources: [config/default.json:128-135](), [README.md:255-255](), [CHANGELOG.md:213-214]()

## TradingView Integration

The bot can integrate with TradingView technical analysis to validate buy and sell signals, providing an additional layer of decision-making.

```mermaid
flowchart TD
    subgraph "TradingView Integration"
        Start["Trading Decision"] --> Enabled{"TradingView<br>Integration Enabled?"}
        
        Enabled -->|No| Continue["Continue with<br>Standard Decision"]
        Enabled -->|Yes| Request["Request Technical Analysis<br>from TradingView"]
        
        Request --> Received{"Analysis<br>Received?"}
        Received -->|No| CheckExpiry["Check Expiry<br>Configuration"]
        Received -->|Yes| CheckTime{"Analysis within<br>useOnlyWithin Period?"}
        
        CheckExpiry --> ExpAction{"If Expires<br>Action?"}
        ExpAction -->|Ignore| Continue
        ExpAction -->|"Do Not Buy"| Block["Block Buy Decision"]
        
        CheckTime -->|No| CheckExpiry
        CheckTime -->|Yes| Analyze["Analyze TradingView<br>Recommendation"]
        
        Analyze --> BuyAction{"Buy?"}
        BuyAction -->|Yes| CheckConfig{"Configuration<br>Allows Buy?"}
        BuyAction -->|No| SellAction{"Sell?"}
        
        CheckConfig -->|Yes| Continue
        CheckConfig -->|No| Block
        
        SellAction -->|Yes| CheckSellConfig{"Configuration<br>Allows Sell?"}
        SellAction -->|No| Continue
        
        CheckSellConfig -->|Yes| ForceSell["Force Sell if<br>Configured"]
        CheckSellConfig -->|No| Continue
        
        ForceSell --> Continue
    end
```

Sources: [config/default.json:84-104](), [README.md:257-257](), [app/cronjob/trailingTrade/step/place-buy-order.js:86-104]()

### TradingView Configuration Options

The bot allows configuring how TradingView recommendations affect trading decisions:

1. **Multiple Intervals**: Configure different time intervals (e.g., 5m, 15m, 1h)
2. **Buy Conditions**: Configure when to buy based on TradingView recommendations
   - When Strong Buy
   - When Buy
3. **Sell Conditions**: Configure when to sell based on TradingView recommendations
4. **Validity Period**: Define how long TradingView data is considered valid
5. **Expiry Action**: Define what to do when TradingView data expires

Sources: [config/default.json:84-104](), [config/custom-environment-variables.json:181-196](), [CHANGELOG.md:11-11]()

## Summary

The Binance Trading Bot implements a sophisticated combination of trailing trade and grid trading strategies, enhanced with risk management features and optional TradingView integration. This provides a flexible and customizable trading system that can adapt to different market conditions.

Key components of the trading strategy include:

1. **Trailing buy/sell orders**: Dynamically adjusting orders to follow price movements
2. **Grid trading**: Multiple entry and exit points to capitalize on volatility
3. **Risk management**: Stop-loss, ATH restriction, and conservative sell mode
4. **TradingView integration**: Technical analysis validation for trade decisions

These strategies work together to automate trading decisions while allowing for extensive customization to suit individual trading preferences and risk tolerance.

Sources: [README.md:34-248](), [config/default.json:60-167]()

---

# Page: Grid Trading Implementation

# Grid Trading Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/cronjob/trailingTrade/step/__tests__/place-buy-order.test.js](app/cronjob/trailingTrade/step/__tests__/place-buy-order.test.js)
- [app/cronjob/trailingTrade/step/place-buy-order.js](app/cronjob/trailingTrade/step/place-buy-order.js)
- [app/cronjob/trailingTradeHelper/__tests__/common.test.js](app/cronjob/trailingTradeHelper/__tests__/common.test.js)
- [app/cronjob/trailingTradeHelper/__tests__/fixtures/binance-exchange-info.json](app/cronjob/trailingTradeHelper/__tests__/fixtures/binance-exchange-info.json)
- [app/cronjob/trailingTradeHelper/common.js](app/cronjob/trailingTradeHelper/common.js)

</details>



## Overview

This document explains how grid trading is implemented in the Binance Trading Bot. Grid trading is a strategy that places multiple buy and sell orders at regular intervals (grids) across a price range. The bot captures profits from market volatility by buying at lower grid levels and selling at higher grid levels.

For information about order management in general, see [Order Management](#4.2). For risk management aspects of trading strategies, see [Risk Management Features](#4.3).

Sources: `app/cronjob/trailingTrade/step/place-buy-order.js:1-344`

## Grid Trading Concept

Grid trading works by creating a "grid" of orders at set price intervals above and below the current market price. The bot places buy orders below the current price and sell orders above it. As the price moves up and down, these orders get filled, creating opportunities to profit from price oscillations.

Here's how the strategy is implemented in the Binance Trading Bot:

```mermaid
flowchart TD
    subgraph "Grid Trading Basic Concept"
        CurrentPrice["Current Market Price"]
        
        subgraph "Buy Grid Levels"
            Buy1["Buy Level 1 (-1%)"]
            Buy2["Buy Level 2 (-2%)"]
            Buy3["Buy Level 3 (-3%)"]
        end
        
        subgraph "Sell Grid Levels"
            Sell1["Sell Level 1 (+1.5%)"]
            Sell2["Sell Level 2 (+3%)"]
            Sell3["Sell Level 3 (+4.5%)"]
        end
        
        CurrentPrice --> |"Price drops"| Buy1
        CurrentPrice --> |"Price rises"| Sell1
        
        Buy1 -.-> |"If filled"| Sell1
        Buy2 -.-> |"If filled"| Sell2
        Buy3 -.-> |"If filled"| Sell3
    end
```

Sources: `app/cronjob/trailingTrade/step/place-buy-order.js:24-341`

## System Architecture

The grid trading implementation consists of several interconnected components that work together to execute the strategy:

```mermaid
graph TD
    subgraph "Grid Trading Implementation"
        Config["Symbol Configuration"] --> GridParams["Grid Trade Parameters"]
        GridParams --> BuyStrategy["Buy Grid Strategy"]
        GridParams --> SellStrategy["Sell Grid Strategy"]
        
        BuyStrategy --> PlaceBuyOrder["Place Buy Order"]
        SellStrategy --> PlaceSellOrder["Place Sell Order"]
        
        PlaceBuyOrder --> BinanceAPI["Binance API"]
        PlaceSellOrder --> BinanceAPI
        
        BinanceAPI --> OrderManagement["Order Management"]
        OrderManagement --> LastBuyPrice["Last Buy Price"]
        
        LastBuyPrice --> SellStrategy
        OrderManagement -->|"Update"| Config
    end
```

Sources: `app/cronjob/trailingTradeHelper/common.js:228-347`, `app/cronjob/trailingTrade/step/place-buy-order.js:39-341`

## Grid Trading Configuration

The grid trading strategy is configured individually for each trading pair. The configuration includes parameters for both buy and sell sides of the grid.

### Buy Grid Configuration

Buy grid configuration defines multiple levels of buy orders placed at decreasing price points. Each level has its own parameters for triggering orders:

| Parameter | Description |
|-----------|-------------|
| triggerPercentage | Percentage below current price to trigger the buy order |
| stopPercentage | Stop price percentage relative to current price |
| limitPercentage | Limit price percentage relative to current price |
| minPurchaseAmount | Minimum purchase amount in quote currency |
| maxPurchaseAmount | Maximum purchase amount in quote currency |

Sources: `app/cronjob/trailingTrade/step/place-buy-order.js:106-112`

### Sell Grid Configuration

After a buy order is executed, the bot automatically configures a sell order based on the last buy price. The sell grid defines profit targets for exiting positions.

Sources: `app/cronjob/trailingTradeHelper/common.js:285-316`

## Buy Order Process

The buy order process is a critical component of the grid trading implementation. It handles placing buy orders when price conditions are met according to the grid configuration:

```mermaid
sequenceDiagram
    participant Symbol as "Trading Symbol"
    participant Buy as "place-buy-order.js"
    participant Helper as "trailingTradeHelper"
    participant API as "Binance API"
    participant DB as "MongoDB Storage"
    
    Symbol->>Buy: Initiate buy process with configuration
    Buy->>Buy: Validate conditions (action = 'buy', no open orders)
    
    Buy->>Helper: Check if TradingView allows buying
    Helper-->>Buy: Return TradingView status
    
    alt TradingView does not allow buying
        Buy->>Helper: saveOverrideAction for later
        Buy-->>Symbol: Return with message (process aborted)
    else TradingView allows buying
        Buy->>Buy: Calculate order parameters
        Buy->>Buy: Validate balance and purchase amounts
        Buy->>Buy: Calculate stop price and limit price
        Buy->>Buy: Calculate order quantity
        
        alt Trading enabled and minimum requirements met
            Buy->>API: Place STOP_LOSS_LIMIT buy order
            API-->>Buy: Return order result
            Buy->>Helper: Save grid trade order
            Buy->>Helper: Save order statistics
            Buy->>Helper: Refresh open orders and account info
            Buy-->>Symbol: Return with success message
        else Requirements not met
            Buy-->>Symbol: Return with error message
        end
    end
```

The buy order process includes several key steps:

1. **Validation** - Checking if the action is 'buy', if there are no open orders, and if the current grid trade is defined
2. **TradingView Integration** - Checking if TradingView signals allow buying
3. **Order Parameter Calculation** - Computing stop price, limit price, and order quantity based on grid configuration
4. **Order Placement** - Placing a STOP_LOSS_LIMIT buy order via Binance API
5. **Order Tracking** - Saving the order information for subsequent management

Sources: `app/cronjob/trailingTrade/step/place-buy-order.js:39-341`

### Buy Order Type and Parameters

The bot specifically uses STOP_LOSS_LIMIT orders for grid trading buy orders. This order type combines a stop price trigger with a limit price:

```javascript
const orderParams = {
  symbol,
  side: 'buy',
  type: 'STOP_LOSS_LIMIT',
  quantity: orderQuantity,
  stopPrice,
  price: limitPrice,
  timeInForce: 'GTC'
};
```

The parameters are calculated based on the grid configuration:
- `stopPrice = currentPrice * stopPercentage`
- `limitPrice = currentPrice * limitPercentage`
- `orderQuantity` is calculated based on available balance and the order price

Sources: `app/cronjob/trailingTrade/step/place-buy-order.js:243-251`, `app/cronjob/trailingTrade/step/place-buy-order.js:166-170`

## Order Tracking and Management

After a buy order is placed, the bot keeps track of it for future reference and to determine when to place sell orders:

```mermaid
graph LR
    subgraph "Grid Trade Order Management"
        PlacedOrder["Placed Buy Order"] --> SaveGridTradeOrder["Save Grid Trade Order"]
        SaveGridTradeOrder --> GridTradeCollection["Grid Trade DB Collection"]
        
        GridTradeCollection --> CheckOrderExecution["Check Order Execution"]
        CheckOrderExecution --> |"Not Executed"| CheckOrderExecution
        CheckOrderExecution --> |"Executed"| UpdateLastBuyPrice["Update Last Buy Price"]
        
        UpdateLastBuyPrice --> |"Enables"| SellGrid["Sell Grid"]
        UpdateLastBuyPrice --> LastBuyPriceCollection["Last Buy Price DB Collection"]
    end
```

Key functions involved in order tracking:

1. **saveGridTradeOrder** - Saves information about the placed grid trade order
2. **calculateLastBuyPrice** - Updates the last buy price when a buy order is executed
3. **getLastBuyPrice** - Retrieves the last buy price for a symbol
4. **saveLastBuyPrice** - Saves the last buy price to MongoDB

Sources: `app/cronjob/trailingTradeHelper/common.js:285-325`, `app/cronjob/trailingTradeHelper/common.js:470-525`

### Last Buy Price Management

The last buy price is a crucial component for grid trading as it serves as the reference point for calculating sell orders. The bot tracks this information in MongoDB and updates it whenever a buy order is executed:

```javascript
const calculateLastBuyPrice = async (logger, symbol, order) => {
  const { type, executedQty, cummulativeQuoteQty } = order;
  const lastBuyPriceDoc = await getLastBuyPrice(logger, symbol);

  const orgLastBuyPrice = _.get(lastBuyPriceDoc, 'lastBuyPrice', 0);
  const orgQuantity = _.get(lastBuyPriceDoc, 'quantity', 0);
  const orgTotalAmount = orgLastBuyPrice * orgQuantity;

  const filledQuoteQty = parseFloat(cummulativeQuoteQty);
  const filledQuantity = parseFloat(executedQty);

  const newQuantity = orgQuantity + filledQuantity;
  const newTotalAmount = orgTotalAmount + filledQuoteQty;

  const newLastBuyPrice = newTotalAmount / newQuantity;

  // Save the new last buy price
  await saveLastBuyPrice(logger, symbol, {
    lastBuyPrice: newLastBuyPrice,
    quantity: newQuantity
  });
}
```

The bot calculates a weighted average price when multiple buy orders at different prices are executed.

Sources: `app/cronjob/trailingTradeHelper/common.js:470-525`

## Grid Trading Flow

The complete grid trading flow combines both buy and sell sides to create a complete trading strategy:

```mermaid
flowchart TD
    Start["Start Trading"] --> Config["Configure Grid Parameters"]
    Config --> CurrentPrice["Get Current Price"]
    
    CurrentPrice --> BuyCheck["Check if Price Meets Buy Criteria"]
    
    BuyCheck -->|"Yes"| PlaceBuyOrder["Place Buy Order"]
    BuyCheck -->|"No"| CurrentPrice
    
    PlaceBuyOrder --> OrderFilled["Wait for Order to Fill"]
    OrderFilled -->|"Filled"| UpdateLastBuy["Update Last Buy Price"]
    OrderFilled -->|"Not Filled"| OrderFilled
    
    UpdateLastBuy --> PlaceSellOrder["Place Sell Order Based on Last Buy"]
    PlaceSellOrder --> SellOrderFilled["Wait for Sell Order to Fill"]
    
    SellOrderFilled -->|"Filled"| RecordProfit["Record Profit"]
    SellOrderFilled -->|"Not Filled"| SellOrderFilled
    
    RecordProfit --> CurrentPrice
```

This cycle repeats continuously, allowing the bot to capture profits from price movements within the configured grid ranges.

Sources: `app/cronjob/trailingTrade/step/place-buy-order.js:39-341`, `app/cronjob/trailingTradeHelper/common.js:470-525`

## Code Structure

The grid trading implementation is distributed across several files in the codebase:

1. **place-buy-order.js** - Handles placing buy orders according to grid configuration
2. **place-sell-order.js** - Handles placing sell orders after buy orders are executed
3. **common.js** - Contains utility functions used throughout the grid trading implementation
4. **order.js** - Contains functions for managing orders

The main functions and their relationships:

```mermaid
graph TD
    subgraph "Code Structure"
        PlaceBuyOrder["place-buy-order.js: execute()"] --> CommonJS["common.js Utilities"]
        PlaceSellOrder["place-sell-order.js: execute()"] --> CommonJS
        
        CommonJS --> |"Uses"| SaveGridTradeOrder["order.js: saveGridTradeOrder()"]
        CommonJS --> |"Uses"| GetLastBuyPrice["common.js: getLastBuyPrice()"]
        CommonJS --> |"Uses"| SaveLastBuyPrice["common.js: saveLastBuyPrice()"]
        CommonJS --> |"Uses"| CalculateLastBuyPrice["common.js: calculateLastBuyPrice()"]
        
        SaveGridTradeOrder --> MongoDB["MongoDB: Grid Trade Orders"]
        GetLastBuyPrice --> MongoDB["MongoDB: Last Buy Price"]
        SaveLastBuyPrice --> MongoDB
    end
```

Sources: `app/cronjob/trailingTrade/step/place-buy-order.js:1-344`, `app/cronjob/trailingTradeHelper/common.js:285-325`

## Trading View Integration

The grid trading implementation also integrates with TradingView for additional technical analysis signals. Before placing a buy order, the bot checks if TradingView signals allow buying:

```javascript
const { isTradingViewAllowed, tradingViewRejectedReason } =
  isBuyAllowedByTradingView(logger, data);

if (isTradingViewAllowed === false) {
  await saveOverrideAction(
    logger,
    symbol,
    {
      action: 'buy',
      actionAt: moment().add(1, 'minutes').toISOString(),
      triggeredBy: 'buy-order-trading-view',
      notify: false,
      checkTradingView: true
    },
    `The bot queued the action to trigger the grid trade #${humanisedGridTradeIndex} for buying.` +
      ` ${tradingViewRejectedReason}`
  );

  return setMessage(logger, data, tradingViewRejectedReason);
}
```

This integration allows the bot to consider technical indicators from TradingView before executing grid trades.

Sources: `app/cronjob/trailingTrade/step/place-buy-order.js:86-104`

## Conclusion

The grid trading implementation in the Binance Trading Bot provides a sophisticated system for automating buy and sell orders at predetermined price intervals. By placing orders across a price range, the bot aims to profit from price volatility in the cryptocurrency markets.

Key components of the implementation include:
- Grid configuration for buy and sell orders
- Buy order process using STOP_LOSS_LIMIT orders
- Order tracking and management
- Last buy price calculation and storage
- TradingView integration for additional signals

This implementation allows traders to automate their grid trading strategies on Binance, with flexible configuration options and integration with external technical analysis.

---

# Page: Order Management

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/binance/user.js](app/binance/user.js)
- [app/cronjob/trailingTrade/step/__tests__/determine-action.test.js](app/cronjob/trailingTrade/step/__tests__/determine-action.test.js)
- [app/cronjob/trailingTrade/step/__tests__/ensure-grid-trade-order-executed.test.js](app/cronjob/trailingTrade/step/__tests__/ensure-grid-trade-order-executed.test.js)
- [app/cronjob/trailingTrade/step/__tests__/handle-open-orders.test.js](app/cronjob/trailingTrade/step/__tests__/handle-open-orders.test.js)
- [app/cronjob/trailingTrade/step/__tests__/remove-last-buy-price.test.js](app/cronjob/trailingTrade/step/__tests__/remove-last-buy-price.test.js)
- [app/cronjob/trailingTrade/step/determine-action.js](app/cronjob/trailingTrade/step/determine-action.js)
- [app/cronjob/trailingTrade/step/ensure-grid-trade-order-executed.js](app/cronjob/trailingTrade/step/ensure-grid-trade-order-executed.js)
- [app/cronjob/trailingTrade/step/handle-open-orders.js](app/cronjob/trailingTrade/step/handle-open-orders.js)
- [app/cronjob/trailingTrade/step/remove-last-buy-price.js](app/cronjob/trailingTrade/step/remove-last-buy-price.js)

</details>



## Purpose and Scope

This document explains how the Binance Trading Bot manages cryptocurrency orders throughout their lifecycle. It covers how orders are created, tracked, updated, and managed across the system, including the handling of buy and sell orders, decision processes for order actions, verification of order execution, and cleanup processes. For information about the grid trading strategy that determines when to create orders, see [Grid Trading Implementation](#4.1).

## Order Lifecycle Overview

Orders in the Binance Trading Bot go through several stages from creation to completion. The system constantly monitors and manages these orders to ensure they align with the trading strategy.

```mermaid
flowchart TD
    Start(["Start"]) --> Decision["Determine Action"]
    Decision -->|"buy"| CreateBuy["Place Buy Order"]
    Decision -->|"sell"| CreateSell["Place Sell Order"]
    Decision -->|"wait"| Monitor["Monitor Price"]
    
    CreateBuy --> OpenOrder["Open Order"]
    CreateSell --> OpenOrder
    
    OpenOrder --> CheckStatus["Handle Open Orders"]
    CheckStatus -->|"Need to cancel"| CancelOrder["Cancel Order"]
    CheckStatus -->|"Keep waiting"| OpenOrder
    
    CancelOrder --> Decision
    
    OpenOrder --> |"Order filled"| EnsureExecution["Ensure Grid Trade Order Executed"]
    EnsureExecution --> UpdateGridTrade["Update Grid Trade Data"]
    UpdateGridTrade --> |"Buy order filled"| CalculateLastBuyPrice["Calculate Last Buy Price"]
    UpdateGridTrade --> |"Sell order filled"| CheckAllSellsComplete["Check if All Sells Complete"]
    
    CalculateLastBuyPrice --> Decision
    
    CheckAllSellsComplete -->|"All sells complete"| RemoveLastBuyPrice["Remove Last Buy Price"]
    CheckAllSellsComplete -->|"More sells pending"| Decision
    
    RemoveLastBuyPrice --> Decision
    
    Monitor --> Decision
```

Sources:
- [app/cronjob/trailingTrade/step/handle-open-orders.js:16-193]()
- [app/cronjob/trailingTrade/step/determine-action.js:268-481]()
- [app/cronjob/trailingTrade/step/ensure-grid-trade-order-executed.js:190-381]()
- [app/cronjob/trailingTrade/step/remove-last-buy-price.js:128-246]()

## Order Management Components

The order management system consists of several key components that work together to process orders through their lifecycle:

```mermaid
graph TD
    subgraph "Order Processing Components"
        HandleOpenOrders["handle-open-orders.js"]
        DetermineAction["determine-action.js"]
        EnsureExecution["ensure-grid-trade-order-executed.js"]
        RemoveLastBuyPrice["remove-last-buy-price.js"]
    end
    
    subgraph "Order Tracking"
        GridTradeLastOrder["Grid Trade Last Order Cache"]
        SymbolGridTrade["Symbol Grid Trade Database"]
    end
    
    subgraph "External Systems"
        BinanceAPI["Binance API"]
        WebSocket["User WebSocket"]
    end
    
    HandleOpenOrders <--> GridTradeLastOrder
    DetermineAction <--> GridTradeLastOrder
    EnsureExecution <--> GridTradeLastOrder
    EnsureExecution <--> SymbolGridTrade
    RemoveLastBuyPrice <--> SymbolGridTrade
    
    BinanceAPI <--> HandleOpenOrders
    BinanceAPI <--> EnsureExecution
    
    WebSocket --> GridTradeLastOrder
    WebSocket --> EnsureExecution
```

Sources:
- [app/cronjob/trailingTrade/step/handle-open-orders.js:16-193]()
- [app/cronjob/trailingTrade/step/determine-action.js:268-481]()
- [app/cronjob/trailingTrade/step/ensure-grid-trade-order-executed.js:190-381]()
- [app/cronjob/trailingTrade/step/remove-last-buy-price.js:128-246]()
- [app/binance/user.js:27-162]()

## Handling Open Orders

The bot continuously monitors open orders and manages them according to the bot's strategy. This is primarily handled in `handle-open-orders.js`.

### Order Management Process

1. For each open order, the system checks:
   - If the order is a `STOP_LOSS_LIMIT` order
   - If the order side is 'buy' or 'sell'
   - If current market conditions still justify keeping the order open

2. For **buy orders**, the system cancels the order if:
   - The maximum number of open trades has been reached
   - The order stop price is higher than the current buy limit price
   - The current price is higher than the buy order price

3. For **sell orders**, the system cancels the order if:
   - The order stop price is lower than the current sell limit price
   - The current price is lower than the sell order price

### Buy Order Management Flow

```mermaid
flowchart TD
    Start(["Process Buy Order"]) --> CheckMaxTrades{"Exceeding Max\nOpen Trades?"}
    CheckMaxTrades -->|"Yes"| CancelOrder1["Cancel Buy Order"]
    CheckMaxTrades -->|"No"| CheckStopPrice{"Stop Price > \nLimit Price?"}
    
    CheckStopPrice -->|"Yes"| CancelOrder2["Cancel Buy Order"]
    CheckStopPrice -->|"No"| CheckCurrentPrice{"Current Price >\nOrder Price?"}
    
    CheckCurrentPrice -->|"Yes"| CancelOrder3["Cancel Buy Order"]
    CheckCurrentPrice -->|"No"| KeepOrder["Set 'buy-order-wait'"]
    
    CancelOrder1 --> OrderCancelled1{"Cancel\nSuccessful?"}
    CancelOrder2 --> OrderCancelled2{"Cancel\nSuccessful?"}
    CancelOrder3 --> OrderCancelled3{"Cancel\nSuccessful?"}
    
    OrderCancelled1 -->|"Yes"| SetCancel1["Set 'buy-order-cancelled'"]
    OrderCancelled1 -->|"No"| SetCheck1["Set 'buy-order-checking'"]
    
    OrderCancelled2 -->|"Yes"| SetCancel2["Set 'buy-order-cancelled'"]
    OrderCancelled2 -->|"No"| SetCheck2["Set 'buy-order-checking'"]
    
    OrderCancelled3 -->|"Yes"| SetCancel3["Set 'buy-order-cancelled'"]
    OrderCancelled3 -->|"No"| SetCheck3["Set 'buy-order-checking'"]
```

Sources:
- [app/cronjob/trailingTrade/step/handle-open-orders.js:37-129]()

### Sell Order Management Flow

```mermaid
flowchart TD
    Start(["Process Sell Order"]) --> CheckStopPrice{"Stop Price <\nLimit Price?"}
    
    CheckStopPrice -->|"Yes"| CancelOrder1["Cancel Sell Order"]
    CheckStopPrice -->|"No"| CheckCurrentPrice{"Current Price <\nOrder Price?"}
    
    CheckCurrentPrice -->|"Yes"| CancelOrder2["Cancel Sell Order"]
    CheckCurrentPrice -->|"No"| KeepOrder["Set 'sell-order-wait'"]
    
    CancelOrder1 --> OrderCancelled1{"Cancel\nSuccessful?"}
    CancelOrder2 --> OrderCancelled2{"Cancel\nSuccessful?"}
    
    OrderCancelled1 -->|"Yes"| SetSell["Set 'sell'"]
    OrderCancelled1 -->|"No"| SetCheck1["Set 'sell-order-checking'"]
    
    OrderCancelled2 -->|"Yes"| SetSell2["Set 'sell'"]
    OrderCancelled2 -->|"No"| SetCheck2["Set 'sell-order-checking'"]
```

Sources:
- [app/cronjob/trailingTrade/step/handle-open-orders.js:132-187]()

## Determining Order Actions

The `determine-action.js` component is responsible for deciding what action to take: buy, sell, or wait. It evaluates multiple conditions based on the current market state and the bot's configuration.

### Action Decision Flow

```mermaid
flowchart TD
    Start(["Determine Action"]) --> ActionDetermined{"Action already\ndetermined?"}
    ActionDetermined -->|"Yes"| ReturnAction["Return Current Action"]
    ActionDetermined -->|"No"| CheckCanBuy{"Can Buy?"}
    
    CheckCanBuy -->|"Yes"| CheckLastOrder{"Last Grid Trade\nBuy Order Exists?"}
    CheckCanBuy -->|"No"| CheckCanSell{"Can Sell?"}
    
    CheckLastOrder -->|"Yes"| WaitForOrderB["Wait for Buy Order"]
    CheckLastOrder -->|"No"| CheckBalance{"Has Balance\nTo Sell?"}
    
    CheckBalance -->|"Yes"| WaitB["Wait - Has enough to sell"]
    CheckBalance -->|"No"| CheckDisableB{"Action Disabled?"}
    
    CheckDisableB -->|"Yes"| TempDisabledB["Temporary Disabled Buy"]
    CheckDisableB -->|"No"| CheckATH{"ATH Restriction?"}
    
    CheckATH -->|"Yes"| WaitATH["Wait - ATH Restriction"]
    CheckATH -->|"No"| CheckMaxOrders{"Max Buy Orders\nReached?"}
    
    CheckMaxOrders -->|"Yes"| WaitMaxOrders["Wait - Max Orders Reached"]
    CheckMaxOrders -->|"No"| CheckMaxTrades{"Max Open Trades\nReached?"}
    
    CheckMaxTrades -->|"Yes"| WaitMaxTrades["Wait - Max Trades Reached"]
    CheckMaxTrades -->|"No"| SetBuy["Set Action: 'buy'"]
    
    CheckCanSell -->|"Yes"| CheckLastSellOrder{"Last Grid Trade\nSell Order Exists?"}
    CheckCanSell -->|"No"| ReturnNoAction["Return with No Action"]
    
    CheckLastSellOrder -->|"Yes"| WaitForOrderS["Wait for Sell Order"]
    CheckLastSellOrder -->|"No"| CheckTradingView{"Should Force Sell\nby TradingView?"}
    
    CheckTradingView -->|"Yes"| SetSellStopLoss["Set Action: 'sell-stop-loss'"]
    CheckTradingView -->|"No"| CheckTriggerPrice{"Price >= Trigger\nPrice?"}
    
    CheckTriggerPrice -->|"Yes"| CheckDisableS{"Action Disabled?"}
    CheckTriggerPrice -->|"No"| CheckStopLoss{"Price <= Stop Loss\nTrigger Price?"}
    
    CheckDisableS -->|"Yes"| TempDisabledS["Temporary Disabled Sell"]
    CheckDisableS -->|"No"| SetSell["Set Action: 'sell'"]
    
    CheckStopLoss -->|"Yes"| CheckDisableSL{"Action Disabled?"}
    CheckStopLoss -->|"No"| WaitSell["Set Action: 'sell-wait'"]
    
    CheckDisableSL -->|"Yes"| TempDisabledSL["Temporary Disabled Sell"]
    CheckDisableSL -->|"No"| SetSellSL["Set Action: 'sell-stop-loss'"]
```

Sources:
- [app/cronjob/trailingTrade/step/determine-action.js:268-481]()

### Buy Decision Criteria

The system decides to buy when these conditions are met:

| Criterion | Description |
|-----------|-------------|
| Current Price | Must be less than or equal to trigger price |
| Grid Trade Entry | Current grid trade must be defined |
| Stop Loss | Not currently in stop loss condition |
| Balance | Not have enough balance to execute a sell |
| Action Status | Action not disabled by the system |
| ATH Restriction | For first grid trade, price must be below ATH restriction (if enabled) |
| Order Limits | Not exceeding maximum buy open orders |
| Trade Limits | Not exceeding maximum open trades |

Sources:
- [app/cronjob/trailingTrade/step/determine-action.js:49-62]()
- [app/cronjob/trailingTrade/step/determine-action.js:298-366]()

### Sell Decision Criteria

The system decides to sell when these conditions are met:

| Criterion | Description |
|-----------|-------------|
| Last Buy Price | Must be greater than 0 |
| Balance | Current balance * current price > minimum notional value |
| Grid Trade Entry | Current grid trade must be defined |
| Action Status | Action not disabled by the system |
| TradingView Signal | Can force sell based on TradingView recommendation |
| Trigger Price | Current price >= sell trigger price |
| Stop Loss | Can trigger if price <= stop loss trigger price |

Sources:
- [app/cronjob/trailingTrade/step/determine-action.js:186-217]()
- [app/cronjob/trailingTrade/step/determine-action.js:379-466]()

## Ensuring Order Execution

The `ensure-grid-trade-order-executed.js` component monitors orders to confirm they've been executed and updates the system accordingly.

### Order Execution Flow

```mermaid
flowchart TD
    Start(["Ensure Grid Trade Order Executed"]) --> CheckAPILimit{"Exceeding\nAPI Limit?"}
    CheckAPILimit -->|"Yes"| ReturnData["Return Data"]
    CheckAPILimit -->|"No"| GetLastBuyOrder["Get Last Buy Order"]
    
    GetLastBuyOrder --> CheckBuyOrderExists{"Buy Order\nExists?"}
    CheckBuyOrderExists -->|"Yes"| CheckBuyStatus{"Order Status?"}
    CheckBuyOrderExists -->|"No"| GetLastSellOrder["Get Last Sell Order"]
    
    CheckBuyStatus -->|"FILLED/\nPARTIALLY_FILLED"| CalcLastBuyPrice["Calculate Last Buy Price"]
    CheckBuyStatus -->|"CANCELED/\nREJECTED/\nEXPIRED"| DeleteBuyOrder["Delete Order from Cache"]
    CheckBuyStatus -->|"Other"| SkipBuyOrder["Skip Checking"]
    
    CalcLastBuyPrice --> SaveGridTrade1["Save Grid Trade"]
    SaveGridTrade1 --> RefreshOrders1["Refresh Open Orders"]
    
    RefreshOrders1 --> CheckCompletelyFilled1{"Completely\nFilled?"}
    CheckCompletelyFilled1 -->|"Yes"| RemoveLastBuyOrder["Remove Last Buy Order"]
    CheckCompletelyFilled1 -->|"No"| GetLastSellOrder
    
    RemoveLastBuyOrder --> NotifyBuy["Notify Order Filled"]
    NotifyBuy --> DisableAction1["Disable Action Temporarily"]
    DisableAction1 --> CheckOpenOrders["Check All Open Orders"]
    
    DeleteBuyOrder --> RefreshOrders2["Refresh Open Orders"]
    RefreshOrders2 --> NotifyBuyDeleted["Notify Order Deleted"]
    NotifyBuyDeleted --> GetLastSellOrder
    
    GetLastSellOrder --> CheckSellOrderExists{"Sell Order\nExists?"}
    CheckSellOrderExists -->|"Yes"| CheckSellStatus{"Order Status?"}
    CheckSellOrderExists -->|"No"| ReturnData2["Return Data"]
    
    CheckSellStatus -->|"FILLED/\nPARTIALLY_FILLED"| SaveGridTrade2["Save Grid Trade"]
    CheckSellStatus -->|"CANCELED/\nREJECTED/\nEXPIRED"| DeleteSellOrder["Delete Order from Cache"]
    CheckSellStatus -->|"Other"| SkipSellOrder["Skip Checking"]
    
    SaveGridTrade2 --> RefreshOrders3["Refresh Open Orders"]
    RefreshOrders3 --> CheckCompletelyFilled2{"Completely\nFilled?"}
    
    CheckCompletelyFilled2 -->|"Yes"| RemoveLastSellOrder["Remove Last Sell Order"]
    CheckCompletelyFilled2 -->|"No"| ReturnData3["Return Data"]
    
    RemoveLastSellOrder --> NotifySell["Notify Order Filled"]
    NotifySell --> DisableAction2["Disable Action Temporarily"]
    
    DeleteSellOrder --> RefreshOrders4["Refresh Open Orders"]
    RefreshOrders4 --> NotifySellDeleted["Notify Order Deleted"]
    
    DisableAction2 --> ReturnData4["Return Data"]
    NotifySellDeleted --> ReturnData5["Return Data"]
```

Sources:
- [app/cronjob/trailingTrade/step/ensure-grid-trade-order-executed.js:190-381]()

### Order Status Handling

The system handles different order statuses and takes appropriate actions:

| Order Status | Action |
|--------------|--------|
| FILLED | Mark as executed, save to grid trade record, notify, clean up |
| PARTIALLY_FILLED | Update order record, continue monitoring |
| CANCELED | Delete from cache, update status |
| REJECTED | Delete from cache, update status |
| EXPIRED | Delete from cache, update status |
| PENDING_CANCEL | Delete from cache, update status |
| NEW | Continue monitoring |

When a buy order is completely filled:
1. The system calculates and saves the last buy price
2. Updates the grid trade record
3. Temporarily disables actions to prevent immediate follow-up actions
4. Notifies via Slack and frontend
5. Publishes an event to check all open orders

When a sell order is completely filled:
1. Updates the grid trade record
2. Temporarily disables actions
3. Sets flag to allow removing last buy price
4. Notifies via Slack and frontend

Sources:
- [app/cronjob/trailingTrade/step/ensure-grid-trade-order-executed.js:209-377]()

## Last Buy Price Management

The system includes a specialized component `remove-last-buy-price.js` for removing the last buy price, which is a crucial parameter that affects the bot's selling decisions.

### Removal Criteria

The last buy price is removed when:

| Condition | Description |
|-----------|-------------|
| All Sell Orders Executed | All configured sell grid trades have been completed |
| Insufficient Balance | Base asset quantity is less than minimum quantity |
| Low Value Balance | Base asset value is less than configured threshold |

### Removal Process

```mermaid
flowchart TD
    Start(["Remove Last Buy Price"]) --> CheckAction{"Action Eligible\nfor Removal?"}
    CheckAction -->|"No"| ReturnData1["Return Data"]
    CheckAction -->|"Yes"| CheckLastBuyPrice{"Last Buy Price\nExists?"}
    
    CheckLastBuyPrice -->|"No"| ReturnData2["Return Data"]
    CheckLastBuyPrice -->|"Yes"| CheckDisabled{"Action\nDisabled?"}
    
    CheckDisabled -->|"Yes"| ReturnData3["Return Data"]
    CheckDisabled -->|"No"| CheckLastSellOrder{"Grid Trade Last\nSell Order Exists?"}
    
    CheckLastSellOrder -->|"Yes"| ReturnData4["Return Data"]
    CheckLastSellOrder -->|"No"| CheckSellOrderCompleted{"All Sell Orders\nCompleted?"}
    
    CheckSellOrderCompleted -->|"Yes"| ProcessRemoval1["Remove Last Buy Price"]
    CheckSellOrderCompleted -->|"No"| CheckMinQuantity{"Balance < Min\nQuantity?"}
    
    CheckMinQuantity -->|"Yes"| ProcessRemoval2["Remove Last Buy Price"]
    CheckMinQuantity -->|"No"| CheckThreshold{"Balance Value <\nThreshold?"}
    
    CheckThreshold -->|"Yes"| ProcessRemoval3["Remove Last Buy Price"]
    CheckThreshold -->|"No"| ReturnData5["Return Data"]
    
    ProcessRemoval1 --> CancelOpenOrders1["Cancel Open Orders"]
    ProcessRemoval2 --> CancelOpenOrders2["Cancel Open Orders"]
    ProcessRemoval3 --> CancelOpenOrders3["Cancel Open Orders"]
    
    CancelOpenOrders1 --> RemovePrice1["Delete Last Buy Price"]
    CancelOpenOrders2 --> RemovePrice2["Delete Last Buy Price"]
    CancelOpenOrders3 --> RemovePrice3["Delete Last Buy Price"]
    
    RemovePrice1 --> ArchiveGridTrade1["Archive Symbol Grid Trade"]
    RemovePrice2 --> ArchiveGridTrade2["Archive Symbol Grid Trade"]
    RemovePrice3 --> ArchiveGridTrade3["Archive Symbol Grid Trade"]
    
    ArchiveGridTrade1 --> DeleteGridTrade1["Delete Symbol Grid Trade"]
    ArchiveGridTrade2 --> DeleteGridTrade2["Delete Symbol Grid Trade"]
    ArchiveGridTrade3 --> DeleteGridTrade3["Delete Symbol Grid Trade"]
    
    DeleteGridTrade1 --> CheckAutoTrigger1{"Auto Trigger\nBuy Enabled?"}
    DeleteGridTrade2 --> CheckAutoTrigger2{"Auto Trigger\nBuy Enabled?"}
    DeleteGridTrade3 --> CheckAutoTrigger3{"Auto Trigger\nBuy Enabled?"}
    
    CheckAutoTrigger1 -->|"Yes"| QueueBuyAction1["Queue Buy Action"]
    CheckAutoTrigger1 -->|"No"| Return1["Return Data"]
    
    CheckAutoTrigger2 -->|"Yes"| QueueBuyAction2["Queue Buy Action"]
    CheckAutoTrigger2 -->|"No"| Return2["Return Data"]
    
    CheckAutoTrigger3 -->|"Yes"| QueueBuyAction3["Queue Buy Action"]
    CheckAutoTrigger3 -->|"No"| Return3["Return Data"]
```

Sources:
- [app/cronjob/trailingTrade/step/remove-last-buy-price.js:256-383]()
- [app/cronjob/trailingTrade/step/remove-last-buy-price.js:217-246]()

When the last buy price is removed:
1. All open orders for the symbol are cancelled
2. The last buy price is removed from the database
3. The symbol's grid trade record is archived (with profit/loss statistics)
4. The symbol's grid trade configuration is deleted
5. If auto trigger buy is enabled, a buy action is queued for execution after a configured delay

Sources:
- [app/cronjob/trailingTrade/step/remove-last-buy-price.js:217-204]()

## Real-time Order Management via WebSocket

The system uses Binance's WebSocket API to receive real-time updates about orders, allowing for immediate reaction to order status changes.

### WebSocket Event Handling

```mermaid
flowchart TD
    Start(["WebSocket Event"]) --> CheckEventType{"Event Type?"}
    
    CheckEventType -->|"balanceUpdate/\naccount"| GetAccountInfo["Get Account Info\nfrom API"]
    CheckEventType -->|"outboundAccountPosition"| UpdateAccountInfo["Update Account Info"]
    CheckEventType -->|"executionReport"| ProcessExecutionReport["Process Execution Report"]
    
    ProcessExecutionReport --> CheckLastOrder["Check Last Grid Trade Order"]
    ProcessExecutionReport --> CheckManualOrder["Check Manual Order"]
    
    CheckLastOrder --> CompareOrderId{"Same Order ID &\nNewer Transaction?"}
    CompareOrderId -->|"Yes"| UpdateLastOrder["Update Last Order"]
    CompareOrderId -->|"No"| SkipUpdate["Skip Update"]
    
    UpdateLastOrder --> QueueExecution["Queue Trailing Trade Execution"]
    
    CheckManualOrder --> ManualOrderExists{"Manual Order\nExists?"}
    ManualOrderExists -->|"Yes"| UpdateManualOrder["Update Manual Order"]
    ManualOrderExists -->|"No"| SkipManualUpdate["Skip Update"]
    
    UpdateManualOrder --> QueueExecution2["Queue Trailing Trade Execution"]
```

Sources:
- [app/binance/user.js:27-162]()

The WebSocket connection allows the bot to:
1. Receive immediate notification of order status changes
2. Update cached order information in real-time
3. Trigger the trailing trade execution to respond to order changes
4. Keep account balance information synchronized

Key events handled:
- `balanceUpdate` and `account`: Refresh account information
- `outboundAccountPosition`: Update cached account balances
- `executionReport`: Process order status changes

Sources:
- [app/binance/user.js:27-162]()

## Order Type and Status Reference

The system works primarily with `STOP_LOSS_LIMIT` orders and tracks them through various statuses:

| Order Status | Description |
|--------------|-------------|
| NEW | Order has been accepted by the exchange |
| PARTIALLY_FILLED | Order has been partially filled |
| FILLED | Order has been completely filled |
| CANCELED | Order has been canceled by the user |
| REJECTED | Order was not accepted by the exchange |
| EXPIRED | Order was canceled according to the order type's rules |
| PENDING_CANCEL | Currently unused |

Sources:
- [app/cronjob/trailingTrade/step/handle-open-orders.js:37-187]()
- [app/cronjob/trailingTrade/step/ensure-grid-trade-order-executed.js:209-211]()

## Order Data Storage

Order information is stored in multiple places throughout the system:

1. **Redis Cache**:
   - Grid trade last buy order: `{symbol}-grid-trade-last-buy-order`
   - Grid trade last sell order: `{symbol}-grid-trade-last-sell-order`
   - Manual orders: `{symbol}-manual-order-{orderId}`

2. **MongoDB**:
   - Symbol grid trade configurations with executed orders
   - Order history and statistics

Sources:
- [app/cronjob/trailingTrade/step/ensure-grid-trade-order-executed.js:30-35]()
- [app/binance/user.js:69-116]()

## Order Notification System

The bot provides notifications about order events through several channels:

1. **Slack**: For important order events like fillings and cancellations
2. **Frontend Notifications**: Real-time updates to the user interface
3. **Logs**: Detailed logging of all order operations

Notification events include:
- Order filled
- Order cancelled/rejected
- Last buy price removed
- Grid trade profit/loss summaries

Sources:
- [app/cronjob/trailingTrade/step/ensure-grid-trade-order-executed.js:46-82]()
- [app/cronjob/trailingTrade/step/ensure-grid-trade-order-executed.js:94-130]()
- [app/cronjob/trailingTrade/step/remove-last-buy-price.js:153-183]()

---

# Page: Risk Management Features

# Risk Management Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [config/custom-environment-variables.json](config/custom-environment-variables.json)
- [config/default.json](config/default.json)

</details>



This document details the risk management mechanisms implemented in the Binance Trading Bot to protect your capital during automated trading. The bot includes several features designed to mitigate risk, limit losses, and adapt to changing market conditions.

For information about the overall trading strategies, see [Trading Strategies](#4) and for specific order management details, see [Order Management](#4.2).

## 1. Overview of Risk Management Features

The Binance Trading Bot implements several complementary risk management mechanisms that work together to protect your trading capital:

```mermaid
flowchart TD
    subgraph "Risk Management Features"
        SL["Stop Loss Protection"]
        ATH["ATH Buy Restriction"]
        CM["Conservative Sell Mode"]
        OL["Order Limits"]
        LBR["Last Buy Price Removal Threshold"]
    end
    
    subgraph "Price Protection"
        SL --> |"Limits downside losses"| DP["Downside Protection"]
        ATH --> |"Prevents buying at peak prices"| TP["Topside Protection"]
    end
    
    subgraph "Exposure Control"
        OL --> |"Limits concurrent positions"| EC["Exposure Control"]
        LBR --> |"Exits trades when market changes"| EC
    end
    
    subgraph "Market Adaptation"
        CM --> |"Adjusts sell targets in bear markets"| MA["Market Adaptation"]
    end
    
    DP --> |"Protects capital"| RM["Risk Mitigation"]
    TP --> |"Avoids buying high"| RM
    EC --> |"Prevents overexposure"| RM
    MA --> |"Adapts to market conditions"| RM
```

Sources: [config/default.json:127-156]()

## 2. Stop Loss Feature

The stop loss feature provides automatic protection against significant downside price movement by automatically selling a position when its price falls below a configurable threshold.

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `enabled` | Enable/disable stop loss | `false` |
| `maxLossPercentage` | Percentage of buy price at which to trigger stop loss (0.8 = 20% loss) | `0.8` |
| `disableBuyMinutes` | Minutes to disable buying after stop loss triggers | `360` |
| `orderType` | Order type for stop loss ("market" or "limit") | `"market"` |

### How Stop Loss Works

```mermaid
sequenceDiagram
    participant Price as "Current Price"
    participant Bot as "Trading Bot"
    participant Orders as "Order System"
    
    Note over Bot: Monitors price continuously
    Price ->> Bot: Price update
    Bot ->> Bot: Compare with last buy price
    
    alt Price below stop loss threshold
        Note over Bot: CurrentPrice < LastBuyPrice × maxLossPercentage
        Bot ->> Orders: Place sell order (market or limit)
        Orders ->> Bot: Order confirmed
        Bot ->> Bot: Disable buying for this symbol
        Note over Bot: Disabled for disableBuyMinutes
    else Price above stop loss threshold
        Bot ->> Bot: Continue monitoring
    end
```

Sources: [config/default.json:148-153](), [config/custom-environment-variables.json:265-278]()

## 3. ATH (All-Time High) Restriction

The ATH restriction prevents buying when a symbol's price is too close to its recent All-Time High, reducing the risk of buying at local peaks.

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `enabled` | Enable/disable ATH restriction | `true` |
| `candles.interval` | Time interval for calculating ATH | `"1d"` |
| `candles.limit` | Number of candles to analyze for ATH | `30` |
| `restrictionPercentage` | Only buy when price is below this % of ATH | `0.9` |

### How ATH Restriction Works

```mermaid
flowchart TD
    Start["Start Buy Process"] --> FetchCandles["Fetch recent candles (interval: 1d, limit: 30)"]
    FetchCandles --> CalculateATH["Find highest high price in candles = ATH"]
    CalculateATH --> ThresholdCalc["Calculate threshold = ATH × restrictionPercentage"]
    ThresholdCalc --> PriceCompare{"Is current price < threshold?"}
    PriceCompare -->|"Yes"| AllowBuy["Allow buy order"]
    PriceCompare -->|"No"| PreventBuy["Prevent buy order"]
    PreventBuy --> LogATH["Log: Price too close to ATH"]
```

Sources: [config/default.json:128-135](), [config/custom-environment-variables.json:230-246](), [CHANGELOG.md:212-213]()

## 4. Conservative Sell Strategy

The conservative sell strategy adapts to bear markets by reducing sell trigger prices as the grid gets deeper, allowing for smaller profits rather than waiting for larger unrealized gains.

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `enabled` | Enable/disable conservative mode | `false` |
| `factor` | Factor to reduce sell trigger price for each executed buy grid | `0.5` |

### How Conservative Sell Works

When enabled, the conservative sell strategy:
1. Takes effect only when at least 2 buy grid trades have been executed
2. Reduces the sell trigger price by the conservative factor multiplied by (number of executed grids - 1)
3. Allows securing smaller profits in downtrending markets
4. Becomes more conservative as more buy grid levels are filled

```mermaid
flowchart LR
    subgraph "Standard Sell Mode"
        A1["Buy at $100"] --> A2["Sell at $106 (6% gain)"]
    end
    
    subgraph "Conservative Sell Mode (2 buy grids executed)"
        B1["First buy at $100"] --> B2["Second buy at $95"]
        B2 --> B3["Sell at $103 (factor applied)"]
        Note over B3: "Original target: $106\nReduced by factor"
    end
    
    subgraph "Conservative Sell Mode (3 buy grids executed)"
        C1["First buy at $100"] --> C2["Second buy at $95"]
        C2 --> C3["Third buy at $90"] 
        C3 --> C4["Sell at $100 (more factor applied)"]
        Note over C4: "Original target: $106\nFurther reduced by factor"
    end
```

Sources: [config/default.json:154-157](), [config/custom-environment-variables.json:280-290](), [CHANGELOG.md:32-33]()

## 5. Order Limits

Order limits prevent overexposure by restricting the number of concurrent buy orders and open trades.

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `enabled` | Enable/disable order limits | `true` |
| `maxBuyOpenOrders` | Maximum concurrent buy orders allowed | `3` |
| `maxOpenTrades` | Maximum number of symbols with open positions | `5` |

### How Order Limits Work

```mermaid
flowchart TD
    Start["Start buy process"] --> CheckEnabled{"Order limits enabled?"}
    CheckEnabled -->|"No"| SkipChecks["Skip limit checks"]
    CheckEnabled -->|"Yes"| CountOrders["Count current open buy orders"]
    CountOrders --> CheckOrdersLimit{"Open buy orders < maxBuyOpenOrders?"}
    CheckOrdersLimit -->|"No"| PreventBuy1["Prevent buy order"]
    CheckOrdersLimit -->|"Yes"| CountTrades["Count symbols with last buy price"]
    CountTrades --> CheckTradesLimit{"Open trades < maxOpenTrades?"}
    CheckTradesLimit -->|"No"| PreventBuy2["Prevent buy order"]
    CheckTradesLimit -->|"Yes"| AllowBuy["Allow buy order"]
    SkipChecks --> AllowBuy
    PreventBuy1 --> End["End buy process"]
    PreventBuy2 --> End
    AllowBuy --> Continue["Continue buy process"]
```

Sources: [config/default.json:80-84](), [config/custom-environment-variables.json:164-179]()

## 6. Last Buy Price Removal Threshold

This feature automatically removes the last buy price recording when a position's price falls below a certain threshold and all sell orders have been executed.

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `lastBuyPriceRemoveThreshold` | Global threshold (% of last buy price) | `-1` (disabled) |
| `lastBuyPriceRemoveThresholds` | Symbol-specific thresholds | `{}` (empty) |

### How Last Buy Price Removal Works

When configured, this feature:
1. Monitors the current price relative to the last buy price
2. If the price falls below the threshold and all sell orders are executed
3. Removes the last buy price recording, effectively closing the position
4. This can trigger a new buy cycle when conditions are favorable

```mermaid
flowchart TD
    Monitor["Monitor price vs last buy price"] --> CheckThreshold{"Is removal threshold configured?"}
    CheckThreshold -->|"No"| ContinueMonitoring["Continue monitoring"]
    CheckThreshold -->|"Yes"| CheckPrice{"Price < lastBuyPrice × threshold?"}
    CheckPrice -->|"No"| ContinueMonitoring
    CheckPrice -->|"Yes"| CheckSellOrders{"All sell orders executed?"}
    CheckSellOrders -->|"No"| ContinueMonitoring
    CheckSellOrders -->|"Yes"| RemoveLastBuyPrice["Remove last buy price"]
    RemoveLastBuyPrice --> ResetPosition["Reset position for new cycle"]
```

Sources: [config/default.json:126-127](), [CHANGELOG.md:214-215]()

## 7. Auto-Trigger Buy Conditions

This feature controls when automatic buy orders are triggered after the last buy price is removed.

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `enabled` | Enable/disable auto-trigger buy | `false` |
| `triggerAfter` | Minutes to wait before triggering buy | `20` |
| `conditions.whenLessThanATHRestriction` | Only trigger if below ATH restriction | `true` |
| `conditions.afterDisabledPeriod` | Only trigger if not in disabled period | `true` |

### How Auto-Trigger Buy Works

```mermaid
sequenceDiagram
    participant Position as "Position"
    participant Bot as "Trading Bot"
    participant Timer as "Timer"
    
    Position ->> Bot: Last buy price removed
    Bot ->> Bot: Check if auto-trigger enabled
    alt Auto-trigger enabled
        Bot ->> Timer: Schedule buy evaluation
        Note over Timer: Wait triggerAfter minutes
        Timer ->> Bot: Time elapsed
        Bot ->> Bot: Check ATH restriction condition
        Bot ->> Bot: Check disabled period condition
        alt All conditions satisfied
            Bot ->> Bot: Trigger buy process
        else Conditions not satisfied
            Bot ->> Bot: Reschedule or abort
        end
    end
```

Sources: [config/default.json:72-79](), [config/custom-environment-variables.json:140-163](), [CHANGELOG.md:150-151]()

## 8. Integration with Trading Strategy

The risk management features integrate with the bot's grid trading strategy, creating a comprehensive risk management framework:

```mermaid
flowchart TD
    subgraph "Grid Trading Strategy"
        GT["Grid Trading Setup"]
        BuyGrid["Buy Grid Levels"]
        SellGrid["Sell Grid Levels"]
    end
    
    subgraph "Risk Management"
        ATH["ATH Restriction"]
        SL["Stop Loss"]
        CM["Conservative Mode"]
        OL["Order Limits"]
        LBR["Last Buy Price Removal"]
    end
    
    subgraph "Trading Decision Process"
        BuySignal["Buy Signal Generation"]
        SellSignal["Sell Signal Generation"]
        OrderExecution["Order Execution"]
    end
    
    GT --> BuyGrid
    GT --> SellGrid
    
    BuyGrid --> BuySignal
    SellGrid --> SellSignal
    
    ATH --> BuySignal
    OL --> BuySignal
    
    SellSignal --> OrderExecution
    BuySignal --> OrderExecution
    
    SL --> SellSignal
    CM --> SellSignal
    LBR --> BuySignal
```

Sources: [config/default.json:113-158]()

## 9. Best Practices for Risk Management Configuration

### General Guidelines

1. **Start conservative**: Begin with more restrictive settings until you understand how the bot behaves
2. **Enable stop loss**: A reasonable stop loss (e.g., 5-10%) helps protect capital from significant downturns
3. **Use ATH restriction**: Helps prevent buying near local price peaks
4. **Set reasonable order limits**: Limit your exposure based on your total capital

### Example Configurations for Different Market Conditions

#### Bull Market Configuration
- ATH Restriction: Raise restrictionPercentage (e.g., 0.95)
- Conservative Mode: Disable
- Order Limits: Higher maxOpenTrades

#### Bear Market Configuration
- ATH Restriction: Lower restrictionPercentage (e.g., 0.85)
- Conservative Mode: Enable with factor 0.5-0.7
- Tighter stop loss: Set maxLossPercentage higher (e.g., 0.9 for 10% loss)
- Order Limits: Lower maxOpenTrades

Sources: [config/default.json:80-158]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [app/cronjob/trailingTrade/step/__tests__/get-indicators.test.js](app/cronjob/trailingTrade/step/__tests__/get-indicators.test.js)
- [app/cronjob/trailingTrade/step/get-indicators.js](app/cronjob/trailingTrade/step/get-indicators.js)
- [app/cronjob/trailingTradeHelper/__tests__/configuration.test.js](app/cronjob/trailingTradeHelper/__tests__/configuration.test.js)
- [app/cronjob/trailingTradeHelper/configuration.js](app/cronjob/trailingTradeHelper/configuration.js)
- [app/frontend/websocket/handlers/__tests__/setting-update.test.js](app/frontend/websocket/handlers/__tests__/setting-update.test.js)
- [app/frontend/websocket/handlers/setting-update.js](app/frontend/websocket/handlers/setting-update.js)
- [config/custom-environment-variables.json](config/custom-environment-variables.json)
- [config/default.json](config/default.json)
- [public/js/CoinWrapperSetting.js](public/js/CoinWrapperSetting.js)
- [public/js/Header.js](public/js/Header.js)
- [public/js/SettingIcon.js](public/js/SettingIcon.js)
- [public/js/SymbolSettingIcon.js](public/js/SymbolSettingIcon.js)

</details>



## Introduction

The Configuration System is the central component that manages all settings and parameters for the Binance Trading Bot. It provides a hierarchical structure for storing and retrieving settings that control the bot's trading behaviors, risk management, and integration with external services. This page explains the architecture, components, and management of the configuration system.

For information about specific trading strategies and how they use these configurations, see [Trading Strategies](#4).

Sources: [config/default.json:1-176](), [CHANGELOG.md:1-350]()

## Configuration Architecture

The configuration system in Binance Trading Bot follows a layered approach that allows for both global settings and symbol-specific customizations. This hierarchical design ensures flexibility while maintaining a coherent set of defaults.

```mermaid
flowchart TD
    subgraph "Configuration Hierarchy"
        default["Default Configuration\n(config/default.json)"] --> |"Base settings"| global["Global Configuration\n(MongoDB)"]
        global --> |"Override per symbol"| symbol["Symbol Configuration\n(MongoDB)"]
        env["Environment Variables\n(custom-environment-variables.json)"] -.-> |"Override"| global
    end
    
    subgraph "Storage Layer"
        global <--> mongo[(MongoDB)]
        symbol <--> mongo
        
        mongo --> |"Cache for faster access"| redis[(Redis Cache)]
        
        subgraph "Cache Keys"
            rk1["trailing-trade-configurations:*"]
            rk2["trailing-trade-symbols:*-symbol-info"]
        end
    end
    
    subgraph "Usage"
        ts["Trading System"] --> |"Reads"| redis
        ui["Web UI"] --> |"Reads/Updates"| mongo
        ui -.-> |"Invalidates"| redis
    end
```

The configuration is stored in multiple layers:

1. **Default Configuration**: Defined in `config/default.json`, providing baseline settings
2. **Global Configuration**: Stored in MongoDB as a document with key "configuration" in the "trailing-trade-common" collection
3. **Symbol-specific Configuration**: Stored in MongoDB with keys like "[SYMBOL]-configuration" in the "trailing-trade-symbols" collection
4. **Environment Variables**: Can override configuration values via mappings in `custom-environment-variables.json`

Sources: [app/cronjob/trailingTradeHelper/configuration.js:1-150](), [config/default.json:1-176](), [config/custom-environment-variables.json:1-336]()

## Configuration Components

The configuration system manages several key components that control different aspects of the trading bot:

```mermaid
flowchart TD
    config["Configuration System"] --> candles["Candle Settings"]
    config --> buy["Buy Configuration"]
    config --> sell["Sell Configuration"]
    config --> botOptions["Bot Options"]
    config --> system["System Settings"]
    
    candles --> cInterval["Interval (1m, 3m, 5m, etc.)"]
    candles --> cLimit["Limit (Number of candles)"]
    
    buy --> bEnabled["Trading Enabled"]
    buy --> gridTradeBuy["Grid Trade Settings"]
    buy --> lastBuyPriceRemoveThreshold["Last Buy Price Removal Threshold"]
    buy --> athRestriction["ATH Restriction Settings"]
    
    gridTradeBuy --> triggerPercentageBuy["Trigger Percentage"]
    gridTradeBuy --> stopPercentageBuy["Stop Percentage"]
    gridTradeBuy --> limitPercentageBuy["Limit Percentage"]
    gridTradeBuy --> minPurchaseAmount["Min Purchase Amount"]
    gridTradeBuy --> maxPurchaseAmount["Max Purchase Amount"]
    
    sell --> sEnabled["Trading Enabled"]
    sell --> gridTradeSell["Grid Trade Settings"]
    sell --> stopLoss["Stop Loss Settings"]
    sell --> conservativeMode["Conservative Mode"]
    
    gridTradeSell --> triggerPercentageSell["Trigger Percentage"]
    gridTradeSell --> stopPercentageSell["Stop Percentage"]
    gridTradeSell --> limitPercentageSell["Limit Percentage"]
    gridTradeSell --> quantityPercentage["Quantity Percentage"]
    
    stopLoss --> slEnabled["Enabled"]
    stopLoss --> maxLossPercentage["Max Loss Percentage"]
    stopLoss --> disableBuyMinutes["Disable Buy Minutes"]
    stopLoss --> orderType["Order Type"]
    
    conservativeMode --> cmEnabled["Enabled"]
    conservativeMode --> factor["Factor"]
    
    botOptions --> autoTriggerBuy["Auto Trigger Buy"]
    botOptions --> orderLimit["Order Limit"]
    botOptions --> tradingViews["TradingView Settings"]
    botOptions --> logs["Log Settings"]
    
    tradingViews --> tvInterval["Interval"]
    tradingViews --> buyConditions["Buy Conditions"]
    tradingViews --> sellConditions["Sell Conditions"]
    
    system --> temporaryDisableAction["Temporary Disable Action"]
    system --> checkManualOrderPeriod["Check Manual Order Period"]
    system --> refreshAccountInfoPeriod["Refresh Account Info Period"]
```

### Key Configuration Settings

| Configuration Category | Description | Key Settings |
|------------------------|-------------|--------------|
| Candles | Controls the time period and number of candles used for analysis | `interval`, `limit` |
| Buy | Controls when and how to place buy orders | `enabled`, `gridTrade`, `lastBuyPriceRemoveThreshold`, `athRestriction` |
| Sell | Controls when and how to place sell orders | `enabled`, `gridTrade`, `stopLoss`, `conservativeMode` |
| Bot Options | General bot behavior settings | `autoTriggerBuy`, `orderLimit`, `tradingViews`, `logs` |
| System | System-level behavior settings | `temporaryDisableActionAfterConfirmingOrder`, `checkManualOrderPeriod`, `refreshAccountInfoPeriod` |

Sources: [config/default.json:58-166](), [app/cronjob/trailingTrade/step/get-indicators.js:1-100]()

## Configuration Storage and Retrieval

The configuration system uses MongoDB for persistent storage and Redis for caching to improve performance. Here's how the system manages configuration data:

```mermaid
sequenceDiagram
    participant Client as "Web UI/API"
    participant Handler as "WebSocket Handler"
    participant ConfigService as "Configuration Service"
    participant Cache as "Redis Cache"
    participant DB as "MongoDB"
    
    Client->>Handler: sendWebSocket('setting-update', config)
    Handler->>ConfigService: saveGlobalConfiguration(config)
    ConfigService->>DB: Find existing configuration
    DB-->>ConfigService: Return configuration
    ConfigService->>DB: upsertOne(newConfiguration)
    ConfigService->>Cache: hdelall('trailing-trade-configurations:*')
    ConfigService->>Handler: Return result
    Handler->>Client: Send confirmation
    
    Note over ConfigService,DB: When reading configuration
    Client->>Handler: Request configuration
    Handler->>ConfigService: getGlobalConfiguration()
    ConfigService->>Cache: Check cache
    alt Cache hit
        Cache-->>ConfigService: Return cached config
    else Cache miss
        ConfigService->>DB: Find configuration
        DB-->>ConfigService: Return configuration
        ConfigService->>Cache: Cache configuration
    end
    ConfigService-->>Handler: Return configuration
    Handler-->>Client: Send configuration
```

### Key Configuration Functions

The configuration system provides several key functions for managing configurations:

1. **Global Configuration**
   - `getGlobalConfiguration`: Retrieves the global configuration, merging with defaults
   - `saveGlobalConfiguration`: Saves the global configuration and invalidates caches

2. **Symbol-specific Configuration**
   - `getSymbolConfiguration`: Retrieves configuration for a specific symbol
   - `saveSymbolConfiguration`: Saves configuration for a specific symbol

3. **Grid Trade Configuration**
   - `getSymbolGridTrade`: Retrieves grid trade settings for a symbol
   - `saveSymbolGridTrade`: Saves grid trade settings for a symbol
   - `archiveSymbolGridTrade`: Archives completed grid trades

Sources: [app/cronjob/trailingTradeHelper/configuration.js:100-530](), [app/frontend/websocket/handlers/setting-update.js:1-94]()

## Configuration Interface

The bot provides a user-friendly interface for modifying configurations through the web UI. There are separate interfaces for global and symbol-specific settings:

### Global Settings

The global settings interface allows configuration of parameters that apply to all trading symbols unless overridden by symbol-specific configurations.

```mermaid
flowchart TD
    settingIcon["SettingIcon Component"] --> modal["Settings Modal"]
    
    modal --> symbolsSection["Symbols Section\n(Select trading pairs)"]
    modal --> candlesSection["Candles Section\n(Configure intervals)"]
    modal --> buySection["Buy Configuration Section"]
    modal --> sellSection["Sell Configuration Section"]
    modal --> botOptionsSection["Bot Options Section"]
    
    buySection --> buyGridTradeSection["Grid Trade Settings"]
    buySection --> lastBuyPriceSection["Last Buy Price Removal"]
    buySection --> athSection["ATH Restriction Settings"]
    
    sellSection --> sellGridTradeSection["Grid Trade Settings"]
    sellSection --> stopLossSection["Stop Loss Settings"]
    sellSection --> conservativeModeSection["Conservative Mode"]
    
    botOptionsSection --> autoTriggerSection["Auto Trigger Buy Settings"]
    botOptionsSection --> orderLimitSection["Order Limit Settings"]
    botOptionsSection --> tradingViewSection["TradingView Settings"]
    
    modal --> saveButton["Save Configuration"]
    saveButton --> handleFormSubmit["Handle Form Submit"]
    handleFormSubmit --> sendWebSocket["Send WebSocket\n'setting-update'"]
```

### Symbol-Specific Settings

Symbol-specific settings allow overriding global configurations for individual trading pairs.

```mermaid
flowchart TD
    symbolSettingIcon["SymbolSettingIcon Component"] --> modal["Symbol Settings Modal"]
    
    modal --> symbolInfo["Symbol Information\n(Display current symbol)"]
    modal --> candlesSection["Candles Section"]
    modal --> buySection["Buy Configuration Section"]
    modal --> sellSection["Sell Configuration Section"]
    modal --> botOptionsSection["Bot Options Section"]
    
    modal --> handleFormSubmit["Handle Form Submit"]
    handleFormSubmit --> sendWebSocket["Send WebSocket\n'symbol-setting-update'"]
```

The configuration UI provides visual indicators to show whether a symbol is using the global configuration or has customized settings.

Sources: [public/js/SettingIcon.js:1-500](), [public/js/SymbolSettingIcon.js:1-500](), [public/js/CoinWrapperSetting.js:1-500]()

## Configuration Environment Variables

The bot supports configuration through environment variables, which is useful for deployment in different environments. The mapping between environment variables and configuration settings is defined in `custom-environment-variables.json`.

Example environment variable structure:

```
BINANCE_MODE=live
BINANCE_LIVE_API_KEY=your_api_key
BINANCE_LIVE_SECRET_KEY=your_secret_key
BINANCE_JOBS_TRAILING_TRADE_SYMBOLS=["BTCUSDT","ETHUSDT"]
BINANCE_JOBS_TRAILING_TRADE_CANDLES_INTERVAL=1h
```

Sources: [config/custom-environment-variables.json:1-336]()

## Integration with Trading System

The configuration system is tightly integrated with the trading system. Configuration values control all aspects of the trading behavior including:

1. **Trading Decisions**: The buy and sell trigger conditions are determined by configuration
2. **Grid Trading**: The grid trade levels and parameters are configured through the configuration system
3. **Risk Management**: Stop loss, ATH restrictions, and other risk parameters are defined in configuration
4. **TradingView Integration**: Parameters for TradingView indicator usage are configured

When configurations change, related caches are invalidated, and affected subsystems are notified to reset or reload as needed.

Sources: [app/cronjob/trailingTrade/step/get-indicators.js:150-527](), [app/cronjob/trailingTradeHelper/configuration.js:540-740]()

## Configuration Backup and Restore

The system supports backup and restore functionality for configurations, allowing users to save their configurations and restore them later or transfer them to another instance.

This feature was added in version 0.0.91, as noted in the changelog:

> Added backup/restore functions - [#501](https://github.com/chrisleekr/binance-trading-bot/pull/501)

Sources: [CHANGELOG.md:78-79]()

## Demo Mode Restrictions

When the bot is running in demo mode, configuration changes through the UI are disabled to maintain a consistent demonstration environment:

```javascript
// From setting-update.js
if (config.get('demoMode')) {
  PubSub.publish('frontend-notification', {
    type: 'warning',
    title: `You cannot update settings in the demo mode.`
  });
  return;
}
```

Sources: [app/frontend/websocket/handlers/setting-update.js:33-41]()

## Conclusion

The Configuration System is the backbone of the Binance Trading Bot, providing a flexible and powerful way to control all aspects of trading behavior. It supports both global and symbol-specific settings, with persistent storage in MongoDB and cache acceleration through Redis. The web UI provides an intuitive interface for managing these configurations without having to modify files directly.

Understanding how to effectively configure the bot is essential for successful trading, as the configuration directly determines the trading strategies, risk management, and overall behavior of the bot.

---

# Page: Global Bot Configuration

# Global Bot Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [app/cronjob/trailingTrade/step/__tests__/get-indicators.test.js](app/cronjob/trailingTrade/step/__tests__/get-indicators.test.js)
- [app/cronjob/trailingTrade/step/get-indicators.js](app/cronjob/trailingTrade/step/get-indicators.js)
- [config/custom-environment-variables.json](config/custom-environment-variables.json)
- [config/default.json](config/default.json)
- [public/js/SettingIcon.js](public/js/SettingIcon.js)
- [public/js/SymbolSettingIcon.js](public/js/SymbolSettingIcon.js)

</details>



This document describes the global configuration options for the Binance Trading Bot, how they are structured, and how they can be modified. These settings apply to the entire bot system across all trading pairs unless overridden by symbol-specific configurations (for symbol-specific configurations, see [Symbol-Specific Configuration](#5.2)).

## 1. Configuration Overview

The Binance Trading Bot uses a hierarchical configuration system that allows you to control all aspects of the bot's behavior. The global configuration defines default settings that apply to all trading pairs, while symbol-specific configurations can override these settings for individual trading pairs.

```mermaid
flowchart TD
    A["Global Configuration"] --> B["Symbol-Specific Configuration"]
    A --> C["Environment Variables"]
    A --> D["Default Configuration"]
    
    subgraph "Configuration Sources"
        D
        C
    end
    
    subgraph "Applied Configuration"
        A
        B
    end
    
    E["Web UI"] --> A
    E --> B
```

Sources: [config/default.json:1-176](), [config/custom-environment-variables.json:1-336]()

## 2. Configuration Structure

The global configuration is organized into several main sections that control different aspects of the bot's functionality:

```mermaid
flowchart TD
    A["Global Configuration"] --> B["General Settings"]
    A --> C["API Connections"]
    A --> D["Storage"]
    A --> E["Authentication"]
    A --> F["Notifications"]
    A --> G["Trading Settings"]
    A --> H["Job Configuration"]
    
    B --> B1["Mode (live/test)"]
    B --> B2["Timezone"]
    B --> B3["Demo Mode"]
    
    C --> C1["Binance API"]
    C --> C2["TradingView API"]
    
    D --> D1["MongoDB"]
    D --> D2["Redis"]
    
    E --> E1["Password Protection"]
    E --> E2["Login Limiter"]
    
    F --> F1["Slack Integration"]
    F --> F2["Local Tunnel"]
    F --> F3["Feature Toggles"]
    
    G --> G1["Buy Configuration"]
    G --> G2["Sell Configuration"]
    G --> G3["Grid Trading"]
    G --> G4["TradingView Integration"]
    
    H --> H1["Alive Job"]
    H --> H2["TrailingTrade Job"]
    H --> H3["Indicator Jobs"]
```

Sources: [config/default.json:1-176](), [public/js/SettingIcon.js:200-250]()

## 3. Configuration Methods

There are three main ways to configure the Binance Trading Bot:

### 3.1 Default Configuration File

The default configuration is defined in `config/default.json` and provides the base settings for the bot.

### 3.2 Environment Variables

Environment variables can be used to override the default configuration, providing a secure way to set sensitive information like API keys.

```mermaid
flowchart LR
    A["Environment Variables"] --> B["custom-environment-variables.json"]
    B --> C["Configuration System"]
    D["default.json"] --> C
    C --> E["Applied Configuration"]
```

Sources: [config/custom-environment-variables.json:1-336]()

### 3.3 Web UI

The bot provides a web-based user interface that allows you to modify configuration settings during runtime.

## 4. Global Configuration Sections

### 4.1 General Settings

| Setting | Description | Default | Environment Variable |
|---------|-------------|---------|---------------------|
| `mode` | Trading mode (live or test) | `test` | `BINANCE_MODE` |
| `tz` | Timezone for the bot | `Australia/Melbourne` | `BINANCE_TZ` |
| `demoMode` | Enable/disable demo mode | `false` | `BINANCE_DEMO_MODE` |
| `frontend.port` | Port for the web interface | `80` | `BINANCE_FRONTEND_PORT` |

Sources: [config/default.json:2-7](), [config/custom-environment-variables.json:2-14]()

### 4.2 API Connections

#### 4.2.1 Binance API

```
{
  "binance": {
    "live": {
      "apiKey": "",
      "secretKey": ""
    },
    "test": {
      "apiKey": "",
      "secretKey": ""
    }
  }
}
```

Sources: [config/default.json:9-17](), [config/custom-environment-variables.json:15-23]()

#### 4.2.2 TradingView API

```
{
  "tradingview": {
    "host": "tradingview",
    "port": 8080
  }
}
```

Sources: [config/default.json:30-33](), [config/custom-environment-variables.json:42-48]()

### 4.3 Storage Configuration

#### 4.3.1 Redis Configuration

```
{
  "redis": {
    "host": "binance-redis",
    "port": 6379,
    "password": "",
    "db": 0
  }
}
```

Sources: [config/default.json:19-24](), [config/custom-environment-variables.json:25-33]()

#### 4.3.2 MongoDB Configuration

```
{
  "mongo": {
    "host": "binance-mongo",
    "port": 27017,
    "database": "binance-bot"
  }
}
```

Sources: [config/default.json:25-29](), [config/custom-environment-variables.json:34-41]()

### 4.4 Notification Settings

#### 4.4.1 Slack Integration

```
{
  "slack": {
    "enabled": false,
    "webhookUrl": "",
    "channel": "",
    "username": ""
  }
}
```

Sources: [config/default.json:34-39](), [config/custom-environment-variables.json:49-57]()

#### 4.4.2 Local Tunnel

```
{
  "localTunnel": {
    "enabled": true,
    "subdomain": "default"
  }
}
```

Sources: [config/default.json:40-43](), [config/custom-environment-variables.json:58-64]()

#### 4.4.3 Feature Toggles

```
{
  "featureToggle": {
    "notifyOrderConfirm": true,
    "notifyDebug": false,
    "notifyOrderExecute": true
  }
}
```

Sources: [config/default.json:44-48](), [config/custom-environment-variables.json:65-80]()

### 4.5 Authentication Settings

```
{
  "authentication": {
    "enabled": true,
    "password": "123456",
    "loginLimiter": {
      "maxConsecutiveFails": 5,
      "duration": 10800,
      "blockDuration": 900
    }
  }
}
```

Sources: [config/default.json:49-57](), [config/custom-environment-variables.json:81-106]()

### 4.6 Job Settings

The bot operates using several scheduled jobs:

#### 4.6.1 Alive Job

A scheduled health check that runs periodically to verify the bot is operational.

```
{
  "jobs": {
    "alive": {
      "enabled": true,
      "cronTime": "0 0 9 * * *"
    }
  }
}
```

Sources: [config/default.json:59-62](), [config/custom-environment-variables.json:108-116]()

#### 4.6.2 Trailing Trade Job

The main trading job that implements the grid trading strategy.

```
{
  "jobs": {
    "trailingTrade": {
      "enabled": true,
      "cronTime": "* * * * * *",
      "symbols": ["BTCUSDT", "ETHUSDT", "ETHBTC", "XRPBTC"]
    }
  }
}
```

Sources: [config/default.json:63-166](), [config/custom-environment-variables.json:117-320]()

#### 4.6.3 Trailing Trade Indicator Job

Job to calculate and update trading indicators.

```
{
  "jobs": {
    "trailingTradeIndicator": {
      "enabled": true,
      "cronTime": "* * * * * *"
    }
  }
}
```

Sources: [config/default.json:167-170](), [config/custom-environment-variables.json:321-327]()

#### 4.6.4 TradingView Job

Job to process TradingView signals.

```
{
  "jobs": {
    "tradingView": {
      "enabled": true,
      "cronTime": "* * * * * *"
    }
  }
}
```

Sources: [config/default.json:171-175](), [config/custom-environment-variables.json:328-334]()

## 5. Trading Configuration

The heart of the bot's functionality is its trading configuration, which controls how it makes buying and selling decisions.

### 5.1 Bot Options

```mermaid
flowchart TD
    A["Bot Options"] --> B["Authentication"]
    A --> C["Auto Trigger Buy"]
    A --> D["Order Limit"]
    A --> E["TradingView Options"]
    A --> F["Logs"]
    
    B --> B1["Lock List"]
    B --> B2["Lock After"]
    
    C --> C1["Enabled"]
    C --> C2["Trigger After"]
    C --> C3["Conditions"]
    
    D --> D1["Enabled"]
    D --> D2["Max Buy Open Orders"]
    D --> D3["Max Open Trades"]
    
    E --> E1["Use Only Within"]
    E --> E2["If Expires"]
    
    F --> F1["Delete After"]
```

Sources: [config/default.json:68-107](), [config/custom-environment-variables.json:127-205]()

### 5.2 Candle Settings

Configures the candle data used for technical analysis.

```
{
  "candles": {
    "interval": "1h",
    "limit": 100
  }
}
```

Sources: [config/default.json:109-112](), [config/custom-environment-variables.json:206-212](), [public/js/SettingIcon.js:366-452]()

### 5.3 Buy Configuration

The buy configuration controls when and how the bot places buy orders.

```mermaid
flowchart TD
    A["Buy Configuration"] --> B["Enabled"]
    A --> C["Grid Trade"]
    A --> D["Last Buy Price Remove Threshold"]
    A --> E["ATH Restriction"]
    
    C --> C1["Trigger Percentage"]
    C --> C2["Stop Percentage"]
    C --> C3["Limit Percentage"]
    C --> C4["Min Purchase Amount"]
    C --> C5["Max Purchase Amount"]
    
    E --> E1["Enabled"]
    E --> E2["Candles Settings"]
    E --> E3["Restriction Percentage"]
    
    E2 --> E2a["Interval"]
    E2 --> E2b["Limit"]
```

Sources: [config/default.json:113-136](), [config/custom-environment-variables.json:213-246](), [public/js/SettingIcon.js:455-761]()

### 5.4 Sell Configuration

The sell configuration controls when and how the bot places sell orders.

```mermaid
flowchart TD
    A["Sell Configuration"] --> B["Enabled"]
    A --> C["Grid Trade"]
    A --> D["Stop Loss"]
    A --> E["Conservative Mode"]
    
    C --> C1["Trigger Percentage"]
    C --> C2["Stop Percentage"]
    C --> C3["Limit Percentage"]
    C --> C4["Quantity Percentage"]
    
    D --> D1["Enabled"]
    D --> D2["Max Loss Percentage"]
    D --> D3["Disable Buy Minutes"]
    D --> D4["Order Type"]
    
    E --> E1["Enabled"]
    E --> E2["Factor"]
```

Sources: [config/default.json:137-157](), [config/custom-environment-variables.json:247-291](), [public/js/SettingIcon.js:768-1159]()

### 5.5 System Configuration

Settings that control system-level behaviors.

```
{
  "system": {
    "temporaryDisableActionAfterConfirmingOrder": 20,
    "checkManualOrderPeriod": 5,
    "placeManualOrderInterval": 5,
    "refreshAccountInfoPeriod": 1,
    "checkOrderExecutePeriod": 10
  }
}
```

Sources: [config/default.json:159-166](), [config/custom-environment-variables.json:293-319]()

## 6. Configuration UI

The bot provides a web-based user interface for modifying the global configuration. This can be accessed through the Settings icon in the header of the web interface.

```mermaid
flowchart TD
    A["Web UI"] --> B["Settings Icon"]
    B --> C["Global Settings Modal"]
    
    C --> D["Symbols Section"]
    C --> E["Candle Settings"]
    C --> F["Buy Configurations"]
    C --> G["Sell Configurations"]
    
    D --> D1["Symbol Selection"]
    D --> D2["Clear Selection"]
    
    E --> E1["Interval"]
    E --> E2["Limit"]
    
    F --> F1["Trading Enabled"]
    F --> F2["Grid Trade"]
    F --> F3["Last Buy Price Removal"]
    F --> F4["ATH Restriction"]
    
    G --> G1["Trading Enabled"]
    G --> G2["Grid Trade"]
    G --> G3["Stop Loss"]
    G --> G4["Conservative Mode"]
```

Sources: [public/js/SettingIcon.js:200-850]()

## 7. Configuration Data Flow

The following diagram illustrates how configuration data flows through the system:

```mermaid
flowchart LR
    A["default.json"] --> D["Configuration System"]
    B["Environment Variables"] --> C["custom-environment-variables.json"]
    C --> D
    D --> E["Applied Configuration"]
    F["Web UI"] --> G["WebSocket update"]
    G --> H["Update Configuration"]
    H --> E
    E --> I["Trading System"]
    E --> J["MongoDB (Persistence)"]
    E --> K["Redis (Cache)"]
```

Sources: [config/default.json:1-176](), [config/custom-environment-variables.json:1-336](), [public/js/SettingIcon.js:123-130]()

## 8. Configuration Indicators Usage

The configuration impacts how the bot calculates indicators and makes trading decisions:

```mermaid
flowchart TD
    A["Configuration"] --> B["Trailing Trade Job"]
    B --> C["Get Indicators"]
    C --> D["Determine Action"]
    D --> E["Place Orders"]
    
    subgraph "Configuration Impact"
        F["Buy Configuration"] --> G["Buy Indicators"]
        H["Sell Configuration"] --> I["Sell Indicators"]
        J["Candle Settings"] --> K["Technical Analysis"]
        L["ATH Restriction"] --> M["Buy Decision"]
        N["Stop Loss"] --> O["Sell Decision"]
        P["Conservative Mode"] --> Q["Sell Trigger Adjustment"]
    end
```

Sources: [app/cronjob/trailingTrade/step/get-indicators.js:162-527]()

## 9. Environment Variable Configuration

For secure deployment, it's recommended to use environment variables for sensitive configuration values like API keys. The mapping between environment variables and configuration settings is defined in `custom-environment-variables.json`.

The following table shows some key environment variables:

| Environment Variable | Configuration Path | Description |
|----------------------|-------------------|-------------|
| `BINANCE_MODE` | `mode` | Trading mode (live/test) |
| `BINANCE_LIVE_API_KEY` | `binance.live.apiKey` | Binance live API key |
| `BINANCE_LIVE_SECRET_KEY` | `binance.live.secretKey` | Binance live API secret |
| `BINANCE_TEST_API_KEY` | `binance.test.apiKey` | Binance test API key |
| `BINANCE_TEST_SECRET_KEY` | `binance.test.secretKey` | Binance test API secret |
| `BINANCE_AUTHENTICATION_PASSWORD` | `authentication.password` | Web UI password |

Sources: [config/custom-environment-variables.json:1-336]()

---

# Page: Symbol-Specific Configuration

# Symbol-Specific Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/cronjob/trailingTradeHelper/__tests__/configuration.test.js](app/cronjob/trailingTradeHelper/__tests__/configuration.test.js)
- [app/cronjob/trailingTradeHelper/configuration.js](app/cronjob/trailingTradeHelper/configuration.js)
- [app/frontend/websocket/handlers/__tests__/setting-update.test.js](app/frontend/websocket/handlers/__tests__/setting-update.test.js)
- [app/frontend/websocket/handlers/setting-update.js](app/frontend/websocket/handlers/setting-update.js)
- [public/js/CoinWrapperSetting.js](public/js/CoinWrapperSetting.js)
- [public/js/Header.js](public/js/Header.js)

</details>



This document explains how to configure trading parameters for individual cryptocurrency trading pairs (symbols) in the Binance Trading Bot. While the bot provides global settings that apply to all trading pairs by default, symbol-specific configuration allows you to override these settings for specific pairs like BTCUSDT, ETHUSDT, etc. For information about global configuration options, see [Global Bot Configuration](#5.1).

## Configuration Hierarchy and Inheritance

The Binance Trading Bot uses a two-level configuration hierarchy:

```mermaid
graph TD
    GlobalConfig["Global Configuration"] --> SymbolConfig["Symbol-Specific Configuration"]
    
    subgraph "Configuration Inheritance"
        GlobalConfig --> |"Fallback if not overridden"| EffectiveConfig["Effective Symbol Configuration"]
        SymbolConfig --> |"Overrides"| EffectiveConfig
    end
    
    EffectiveConfig --> TradingOperations["Trading Operations"]
```

When the bot operates on a specific trading pair, it first looks for symbol-specific settings. If a particular setting is not defined at the symbol level, it falls back to the global setting. This allows you to customize only the parameters that need customization while inheriting all other settings from the global configuration.

Sources: [app/cronjob/trailingTradeHelper/configuration.js:885-975]()

## Configuration Storage and Retrieval

Symbol-specific configurations are stored in MongoDB and cached in Redis for better performance:

```mermaid
flowchart TD
    UI["Web UI"] --> |"Configuration Update"| WS["WebSocket Handler"]
    WS --> |"Save Configuration"| MongoDB[(MongoDB)]
    WS --> |"Invalidate Cache"| Redis[(Redis Cache)]
    
    Bot["Trading Bot"] --> |"Request Configuration"| Cache["Cache Check"]
    Cache --> |"Cache Hit"| Return["Return Cached Config"]
    Cache --> |"Cache Miss"| GetDB["Get from Database"]
    GetDB --> MongoDB
    GetDB --> |"Cache Result"| Redis
    GetDB --> Return
```

Configuration data for each symbol is stored in separate MongoDB documents with keys like `{SYMBOL}-configuration` (e.g., `BTCUSDT-configuration`). When configuration data is requested, the system first checks Redis cache before querying MongoDB, improving performance for frequent configuration access.

Sources: [app/cronjob/trailingTradeHelper/configuration.js:142-159](), [app/cronjob/trailingTradeHelper/configuration.js:885-975]()

## Symbol Configuration Components

Symbol-specific configuration consists of several major components that can be customized:

```mermaid
graph TD
    SymbolConfig["Symbol-Specific Configuration"]
    SymbolConfig --> Candles["Candles Settings"]
    SymbolConfig --> Buy["Buy Settings"]
    SymbolConfig --> Sell["Sell Settings"]
    SymbolConfig --> BotOptions["Bot Options"]
    
    Candles --> CInterval["Interval"]
    Candles --> CLimit["Limit"]
    
    Buy --> BEnabled["Trading Enabled"]
    Buy --> GridTradeBuy["Grid Trade"]
    Buy --> LastBuyThreshold["Last Buy Price Removal Threshold"]
    Buy --> ATHRestriction["ATH Restriction"]
    
    GridTradeBuy --> GTBuyTrigger["Trigger Percentage"]
    GridTradeBuy --> GTBuyStop["Stop Percentage"]
    GridTradeBuy --> GTBuyLimit["Limit Percentage"]
    GridTradeBuy --> GTBuyMin["Min Purchase Amount"]
    GridTradeBuy --> GTBuyMax["Max Purchase Amount"]
    
    Sell --> SEnabled["Trading Enabled"]
    Sell --> GridTradeSell["Grid Trade"]
    Sell --> StopLoss["Stop Loss"]
    
    GridTradeSell --> GTSellTrigger["Trigger Percentage"]
    GridTradeSell --> GTSellStop["Stop Percentage"]
    GridTradeSell --> GTSellLimit["Limit Percentage"]
    GridTradeSell --> GTSellQuantity["Quantity Percentage"]
    
    StopLoss --> SLEnabled["Enabled"]
    StopLoss --> SLMaxLoss["Max Loss Percentage"]
    StopLoss --> SLDisableBuy["Disable Buy Minutes"]
    StopLoss --> SLOrderType["Order Type"]
    
    BotOptions --> TradingViews["TradingView Indicators"]
    BotOptions --> AutoTrigger["Auto Trigger Buy"]
    
    TradingViews --> TVInterval["Interval"]
    TradingViews --> TVBuyConditions["Buy Conditions"]
    TradingViews --> TVSellConditions["Sell Conditions"]
    
    AutoTrigger --> ATEnabled["Enabled"]
    AutoTrigger --> ATTriggerAfter["Trigger After"]
    AutoTrigger --> ATConditions["Conditions"]
```

Sources: [public/js/CoinWrapperSetting.js:287-568]()

## Configurable Parameters

The following table outlines the main parameters that can be customized for each trading pair:

| Component | Parameter | Description |
|-----------|-----------|-------------|
| **Candles** | Interval | Time interval for candlestick data (e.g., '1h', '15m') |
| | Limit | Number of candles to retrieve |
| **Buy** | Enabled | Enable/disable buy operations |
| | Grid Trade | Multiple buy grid levels with different trigger percentages |
| | Last Buy Price Removal Threshold | Minimum amount in quote asset to keep tracking last buy price |
| | ATH Restriction | Restrictions based on All-Time High price |
| **Sell** | Enabled | Enable/disable sell operations |
| | Grid Trade | Multiple sell grid levels with different trigger percentages |
| | Stop Loss | Emergency sell when price drops below threshold |
| **TradingViews** | Interval | Time interval for TradingView indicator analysis |
| | Buy Conditions | When to buy based on TradingView signals |
| | Sell Conditions | When to force sell based on TradingView signals |
| **Bot Options** | Auto Trigger Buy | Automatically trigger buy action after specified conditions |

Sources: [public/js/CoinWrapperSetting.js:287-568]()

## Buy Grid Trade Configuration

The buy grid trade configuration allows setting up multiple price levels for buying a currency. Each level has its own trigger conditions and purchase amounts.

### Buy Grid Trade Parameters

| Parameter | Description |
|-----------|-------------|
| Trigger Percentage | The price level (relative to lowest price or last buy price) that activates a buy order |
| Stop Percentage | The stop price percentage relative to the current price |
| Limit Percentage | The limit price percentage relative to the current price |
| Min Purchase Amount | Minimum amount to purchase in quote currency (e.g., USDT) |
| Max Purchase Amount | Maximum amount to purchase in quote currency |

For example, a buy grid trade with three levels might be configured as:

1. First level: Buy when price reaches current lowest price (trigger: 1.0)
2. Second level: Buy when price drops 10% below first buy (trigger: 0.9)
3. Third level: Buy when price drops 20% below first buy (trigger: 0.8)

Sources: [public/js/CoinWrapperSetting.js:64-128](), [app/cronjob/trailingTradeHelper/configuration.js:541-615]()

## Sell Grid Trade Configuration

Similar to buy grid trade, sell grid trade allows setting multiple price levels for selling a currency.

### Sell Grid Trade Parameters

| Parameter | Description |
|-----------|-------------|
| Trigger Percentage | The price level (relative to the last buy price) that activates a sell order |
| Stop Percentage | The stop price percentage relative to the current price |
| Limit Percentage | The limit price percentage relative to the current price |
| Quantity Percentage | Percentage of available quantity to sell at this level |

A typical sell grid trade with multiple levels might be configured as:

1. First level: Sell 50% when price is 6% above buy price (trigger: 1.06)
2. Second level: Sell 100% when price is 10% above buy price (trigger: 1.10)

Sources: [public/js/CoinWrapperSetting.js:130-178](), [app/cronjob/trailingTradeHelper/configuration.js:626-689]()

## Stop Loss Configuration

The stop loss feature provides protection against significant price drops by automatically selling holdings when certain conditions are met.

### Stop Loss Parameters

| Parameter | Description |
|-----------|-------------|
| Enabled | Enable/disable stop loss feature |
| Max Loss Percentage | Maximum percentage loss tolerated before selling |
| Disable Buy Minutes | Number of minutes to disable buying after a stop loss trigger |
| Order Type | Type of order to place (market or limit) |

Sources: [public/js/CoinWrapperSetting.js:418-468]()

## TradingView Integration

TradingView integration allows the bot to use TradingView's technical analysis indicators for making trading decisions.

### TradingView Parameters

| Parameter | Description |
|-----------|-------------|
| Interval | Time interval for TradingView analysis |
| Buy when Strong Buy | Trigger buy when TradingView indicates "Strong Buy" |
| Buy when Buy | Trigger buy when TradingView indicates "Buy" |
| Force sell when Neutral | Force sell when TradingView indicates "Neutral" |
| Force sell when Sell | Force sell when TradingView indicates "Sell" |
| Force sell when Strong Sell | Force sell when TradingView indicates "Strong Sell" |
| Use data only updated within | Time limit for considering TradingView data valid |
| If data passed expiry | Action to take when data is expired |

Sources: [public/js/CoinWrapperSetting.js:180-502](), [app/cronjob/trailingTradeHelper/configuration.js:862-877]()

## Viewing Symbol Configuration

The symbol configuration can be viewed through the web interface. The configuration display highlights customized values that differ from the global configuration, making it easy to identify which settings have been overridden.

```mermaid
flowchart TD
    CoinWrapper["Coin Wrapper Component"] --> SettingIcon["Symbol Setting Icon"]
    SettingIcon --> ConfigPanel["Configuration Panel"]
    
    ConfigPanel --> CandlesSection["Candles Section"]
    ConfigPanel --> BuySection["Buy Section"]
    ConfigPanel --> SellSection["Sell Section"]
    ConfigPanel --> TradeViewSection["TradingView Section"]
    ConfigPanel --> BotOptionsSection["Bot Options Section"]
    
    subgraph "Visual Indicators"
        GlobalBadge["Global Badge - Default Settings"]
        CustomBadge["Customised Badge - Overridden Settings"]
        TextWarning["Text Warning Color - Customised Value"]
    end
```

Each configuration value is displayed with a visual indicator showing whether it uses the global default setting or has been customized for this symbol.

Sources: [public/js/CoinWrapperSetting.js:38-46](), [public/js/CoinWrapperSetting.js:257-570]()

## Updating Symbol Configuration

Symbol configuration updates are handled through WebSocket connections from the UI to the backend:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as Web UI
    participant WSHandler as WebSocket Handler
    participant ConfigService as Configuration Service
    participant MongoDB
    participant Redis
    
    User->>WebUI: Modify symbol settings
    WebUI->>WSHandler: Send updated configuration
    WSHandler->>ConfigService: Save configuration
    ConfigService->>MongoDB: Update in database
    ConfigService->>Redis: Invalidate cache
    
    Note over ConfigService: Depending on update type:
    alt Apply to all symbols
        ConfigService->>MongoDB: Delete all symbol configs
    else Apply to global only
        ConfigService-->>MongoDB: Keep symbol configs
    end
    
    WSHandler->>WebUI: Confirm update
    WebUI->>User: Show success message
```

Updating symbol configuration involves:
1. Modifying the settings through the web UI
2. Sending the updated configuration via WebSockets
3. Saving the configuration to MongoDB
4. Invalidating the Redis cache
5. Optionally resetting all symbol configurations if applying global changes to all symbols

Sources: [app/frontend/websocket/handlers/setting-update.js:10-91]()

## Technical Implementation Details

### Configuration Retrieval Process

When the bot needs a symbol's configuration, it follows this process:

1. Check Redis cache for the symbol configuration
2. If not found, retrieve global configuration from MongoDB
3. Retrieve symbol-specific configuration from MongoDB
4. Merge the configurations, with symbol-specific settings overriding global settings
5. Process the merged configuration to apply additional logic (like grid trade calculations)
6. Cache the final configuration in Redis for future use

Sources: [app/cronjob/trailingTradeHelper/configuration.js:885-975]()

### Grid Trade Parameter Calculation

For grid trade settings, the system performs special calculations to determine appropriate values:

1. For buy grid trade, minimum and maximum purchase amounts are determined based on:
   - Symbol-specific configured values (if set)
   - Global configuration for the specific quote asset (if set)
   - Minimum notional value from the exchange (as a fallback)

2. For sell grid trade, quantity percentages are determined based on:
   - Symbol-specific configured values (if set)
   - Global configuration for the specific quote asset (if set)
   - Calculated values based on number of grid levels (as a fallback)

Sources: [app/cronjob/trailingTradeHelper/configuration.js:541-615](), [app/cronjob/trailingTradeHelper/configuration.js:626-689]()

## Best Practices for Symbol-Specific Configuration

1. **Only override necessary parameters**: Let the symbol inherit as much as possible from global configuration to maintain consistency.

2. **Use different strategies for different market conditions**: For example:
   - Volatile coins: Use wider grid spacing and more aggressive stop-loss
   - Stable coins: Use tighter grid spacing and more conservative stop-loss

3. **Account for minimum notional values**: Different symbols have different minimum order sizes. Ensure your grid trade purchase amounts meet these requirements.

4. **Review customized values regularly**: The UI highlights customized values with warning colors to make them easy to identify during review.

5. **Consider exchange fee structures**: Different trading pairs may have different fee structures, which should influence your grid trade percentages.

Sources: [public/js/CoinWrapperSetting.js:38-46](), [app/cronjob/trailingTradeHelper/configuration.js:699-761]()

## Configuration Impact on Trading Behavior

Understanding how symbol-specific configuration affects trading behavior is crucial:

```mermaid
flowchart TD
    Config["Symbol Configuration"] --> TradingLogic["Trading Logic"]
    
    subgraph "Trading Logic"
        Analyze["Analyze Market Data"]
        Decide["Determine Action"]
        Execute["Execute Trade"]
        
        Analyze --> Decide
        Decide --> Execute
    end
    
    Config --> |"Candles Settings"| Analyze
    Config --> |"Buy/Sell Conditions"| Decide
    Config --> |"Grid Trade Parameters"| Execute
    
    Analyze --> |"Price & Indicators"| Decision["Trading Decision"]
    Decide --> |"Buy/Sell/Wait"| Orders["Order Parameters"]
    Execute --> |"Place Orders"| Binance["Binance Exchange"]
    
    subgraph "External Factors"
        Market["Market Conditions"]
        Exchange["Exchange Limitations"]
    end
    
    Market --> Analyze
    Exchange --> Execute
```

The symbol-specific configuration influences all stages of the trading process:
- **Analysis phase**: Determines what candle data to analyze
- **Decision phase**: Sets buy/sell conditions and thresholds
- **Execution phase**: Defines order parameters like purchase amounts and limit prices

Sources: [app/cronjob/trailingTradeHelper/configuration.js:773-860]()

By properly configuring symbol-specific settings, you can optimize the bot's trading strategy for each individual trading pair, potentially improving performance compared to using a one-size-fits-all global configuration.

---

# Page: TradingView Integration

# TradingView Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [app/helpers/logger.js](app/helpers/logger.js)
- [config/custom-environment-variables.json](config/custom-environment-variables.json)
- [config/default.json](config/default.json)
- [docker-compose.rpi.yml](docker-compose.rpi.yml)
- [docker-compose.server.yml](docker-compose.server.yml)
- [docker-compose.yml](docker-compose.yml)
- [tradingview/main.py](tradingview/main.py)

</details>



## Purpose and Scope

This document explains how the Binance Trading Bot integrates with TradingView's technical analysis capabilities. It covers the TradingView service architecture, configuration options, and how trading decisions are influenced by TradingView indicators. For information about overall trading strategies, see [Trading Strategies](#4).

## Architecture Overview

TradingView integration is implemented as a separate microservice that runs alongside the main bot application. This service utilizes the TradingView Technical Analysis (TA) Python library to fetch and analyze market data, which the main bot then uses to make trading decisions.

### TradingView Service Architecture

```mermaid
flowchart TD
    subgraph "TradingView Service"
        TViewAPI["tradingview_ta Library"]
        Flask["Flask Web Server"]
        MainEndpoint["/"]
        StatusEndpoint["/status"]
        
        Flask --> MainEndpoint
        Flask --> StatusEndpoint
        MainEndpoint --> TViewAPI
    end
    
    subgraph "Binance Trading Bot"
        Backend["Node.js Backend"]
        TradingJob["TradingView Job"]
        TrailingTradeJob["Trailing Trade Job"]
    end
    
    subgraph "Storage"
        Redis[(Redis Cache)]
    end
    
    MainEndpoint --> |"Returns Technical Analysis"| TradingJob
    TradingJob --> |"Stores Analysis Data"| Redis
    TrailingTradeJob --> |"Reads Analysis Data"| Redis
    TrailingTradeJob --> |"Uses for Trading Decisions"| Backend
    StatusEndpoint --> |"Health Check"| Backend
```

Sources: [tradingview/main.py](), [config/default.json:30-33](), [docker-compose.yml:37-54]()

## TradingView Service Components

The TradingView service is a Python Flask application that provides two main endpoints:

1. **Main Endpoint (`/`)**: Takes parameters for symbols, screener, and interval to return technical analysis data
2. **Status Endpoint (`/status`)**: Simple health check endpoint that returns status "ok"

The service uses the `tradingview_ta` library to fetch analysis for multiple symbols simultaneously via the `get_multiple_analysis` function.

```mermaid
sequenceDiagram
    participant Bot as "Binance Trading Bot"
    participant TVService as "TradingView Service"
    participant TVLibrary as "tradingview_ta Library"
    
    Bot->>TVService: GET /?symbols=BTCUSDT,ETHUSDT&screener=crypto&interval=1h
    TVService->>TVLibrary: get_multiple_analysis("crypto", "1h", ["BTCUSDT", "ETHUSDT"])
    TVLibrary-->>TVService: Technical Analysis Results
    TVService-->>Bot: JSON Response with analysis data
    
    Bot->>TVService: GET /status
    TVService-->>Bot: {"status": "ok"}
```

Sources: [tradingview/main.py:19-49](), [tradingview/main.py:51-53]()

## Configuration Options

### Basic TradingView Service Configuration

The TradingView service can be configured through environment variables and the default configuration:

| Setting | Configuration Location | Default Value | Description |
|---------|------------------------|---------------|-------------|
| Host | `tradingview.host` | `"tradingview"` | Hostname for the TradingView service |
| Port | `tradingview.port` | `8080` | Port for the TradingView service |
| Log Level | Environment variable | `INFO` | Logging level for the TradingView service |

Sources: [config/default.json:30-33](), [docker-compose.yml:44-48]()

### TradingView Integration Options

The bot's behavior with TradingView analysis is controlled by these settings:

| Setting | Configuration Path | Description |
|---------|-------------------|-------------|
| TradingView Intervals | `jobs.trailingTrade.botOptions.tradingViews` | Array of interval configurations |
| Buy Conditions | `jobs.trailingTrade.botOptions.tradingViews[].buy` | When to buy based on TradingView signals |
| Sell Conditions | `jobs.trailingTrade.botOptions.tradingViews[].sell` | When to sell based on TradingView signals |
| Use Only Within | `jobs.trailingTrade.botOptions.tradingViewOptions.useOnlyWithin` | Maximum age of TradingView data in minutes |
| If Expires Action | `jobs.trailingTrade.botOptions.tradingViewOptions.ifExpires` | Action when data is expired ("ignore" or "do-not-buy") |

Sources: [config/default.json:85-104](), [config/custom-environment-variables.json:181-196]()

### Default TradingView Configuration

The default configuration enables TradingView analysis with the following settings:

```
- Interval: 1h
- Buy when: Strong Buy or Buy signals are present
- Sell when: Various customizable conditions based on signal strength
- Use data only if less than 5 minutes old
- If data expires: ignore (continue with other decision factors)
```

Sources: [config/default.json:85-104]()

## How TradingView Analysis Affects Trading Decisions

The TradingView integration provides technical analysis that is used to enhance the bot's trading decisions. This analysis is combined with other factors like trailing stop/limit prices and grid trading configurations.

### Technical Analysis Data Flow

```mermaid
flowchart TD
    TViewService["TradingView Service"]
    TViewJob["TradingView Job\n(Scheduled Task)"]
    Redis[(Redis Cache)]
    TrailingJob["Trailing Trade Job"]
    
    TViewService -->|"Technical Analysis Data"| TViewJob
    TViewJob -->|"Store Indicators\nand Summary"| Redis
    Redis -->|"Retrieve Analysis"| TrailingJob
    
    subgraph "Decision Process"
        TrailingJob -->|"Use Analysis"| BuyDecision["Buy Decision"]
        TrailingJob -->|"Use Analysis"| SellDecision["Sell Decision"]
        
        BuyDecision -->|"If Strong Buy/Buy\nand conditions met"| PlaceBuyOrder["Place Buy Order"]
        SellDecision -->|"Based on configuration\nand technical analysis"| PlaceSellOrder["Place Sell Order"]
    end
```

Sources: [config/default.json:85-104](), [config/default.json:171-174]()

### Buy Decision Factors

When the TradingView analysis returns a "STRONG_BUY" or "BUY" recommendation (depending on your configuration), the bot may be more likely to place a buy order, subject to other conditions such as:

1. All-Time High (ATH) restrictions
2. Current price relative to trigger percentages
3. Maximum open orders limit
4. Other configured restrictions

### Sell Decision Factors

TradingView analysis can also influence sell decisions. For example, "SELL" or "STRONG_SELL" signals can be configured to force a sell order even if the price hasn't reached the normal trigger percentage.

## Multiple TradingView Indicators

The TradingView service provides a comprehensive set of technical indicators. The bot uses the `get_multiple_analysis` function to fetch and interpret these indicators for multiple symbols simultaneously.

### Available Indicators

The analysis includes three main categories:

1. **Summary**: Overall recommendation (STRONG_BUY, BUY, NEUTRAL, SELL, STRONG_SELL)
2. **Oscillators**: Indicators like RSI, Stochastic, CCI, etc.
3. **Moving Averages**: Various MA-based indicators

This data is used according to your configuration to make trading decisions based on technical analysis.

Sources: [tradingview/main.py:26-38](), [CHANGELOG.md:11]()

## Deployment and Configuration

### Docker Configuration

The TradingView service runs as a separate container in the Docker Compose setup. This provides isolation and allows independent scaling if needed.

```mermaid
flowchart TD
    subgraph "Docker Compose Environment"
        BinanceBot["binance-bot\nContainer"]
        TradingView["tradingview\nContainer"]
        Redis["binance-redis\nContainer"]
        Mongo["binance-mongo\nContainer"]
        
        BinanceBot <-->|"API Requests"| TradingView
        BinanceBot <-->|"Store/Retrieve\nTechnical Data"| Redis
        BinanceBot <-->|"Store Configuration\nand History"| Mongo
    end
    
    Internet((Internet)) <-->|"TradingView API"| TradingView
```

Sources: [docker-compose.yml:37-54](), [docker-compose.server.yml:26-38](), [docker-compose.rpi.yml:26-38]()

### Environment Variables

You can customize the TradingView service using these environment variables:

| Environment Variable | Purpose | Default |
|----------------------|---------|---------|
| BINANCE_TRADINGVIEW_HOST | Hostname for the service | tradingview |
| BINANCE_TRADINGVIEW_PORT | Port for the service | 8080 |
| BINANCE_TRADINGVIEW_LOG_LEVEL | Logging level | INFO |

Sources: [config/custom-environment-variables.json:42-47](), [docker-compose.yml:44-48]()

## Customizing TradingView Integration

### Adding Custom Trading View Configurations

You can add multiple TradingView configurations with different intervals to achieve more sophisticated trading strategies. For example:

```json
"tradingViews": [
  {
    "interval": "1h",
    "buy": {
      "whenStrongBuy": true,
      "whenBuy": true
    },
    "sell": {
      "forceSellOverZeroBelowTriggerPrice": {
        "whenNeutral": false,
        "whenSell": false,
        "whenStrongSell": false
      }
    }
  },
  {
    "interval": "15m",
    "buy": {
      "whenStrongBuy": true,
      "whenBuy": false
    },
    "sell": {
      "forceSellOverZeroBelowTriggerPrice": {
        "whenNeutral": false,
        "whenSell": true,
        "whenStrongSell": true
      }
    }
  }
]
```

This example uses both 1-hour and 15-minute intervals with different buy/sell criteria for each.

Sources: [config/default.json:85-100](), [CHANGELOG.md:11]()

### Override TradingView with Auto Trigger Buy

The bot supports overriding TradingView signals with the auto-trigger buy feature, which can initiate purchases automatically after a configured period:

```json
"autoTriggerBuy": {
  "enabled": true,
  "triggerAfter": 20,
  "conditions": {
    "whenLessThanATHRestriction": true,
    "afterDisabledPeriod": true
  }
}
```

Sources: [config/default.json:72-78](), [CHANGELOG.md:120]()

## Monitoring and Troubleshooting

### Checking TradingView Service Status

You can check if the TradingView service is running properly by accessing the `/status` endpoint:

```
http://localhost:8082/status
```

This should return `{"status":"ok"}` if the service is healthy.

Sources: [tradingview/main.py:51-53](), [CHANGELOG.md:13]()

### Logging and Debugging

The TradingView service supports various logging levels that can be set through the environment variable `BINANCE_TRADINGVIEW_LOG_LEVEL`. Available levels include:

- DEBUG
- INFO
- WARNING
- ERROR
- CRITICAL

Increasing the verbosity can help troubleshoot issues with the TradingView integration.

Sources: [tradingview/main.py:11-16](), [CHANGELOG.md:111]()

### Common Issues

1. **Stale Data**: If TradingView data is older than your `useOnlyWithin` setting, it might be ignored
2. **Connectivity Issues**: Check network connectivity between the bot and TradingView service
3. **High Memory Usage**: The TradingView service may use significant memory when analyzing many symbols simultaneously

## Conclusion

The TradingView integration provides the Binance Trading Bot with powerful technical analysis capabilities. By configuring the various options available, you can create sophisticated trading strategies that combine technical indicators with other factors like grid trading and trailing stops.

---

# Page: User Interface Guide

# User Interface Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/App.css](public/css/App.css)
- [public/js/AccountWrapper.js](public/js/AccountWrapper.js)
- [public/js/AccountWrapperAsset.js](public/js/AccountWrapperAsset.js)
- [public/js/App.js](public/js/App.js)
- [public/js/FilterIcon.js](public/js/FilterIcon.js)
- [public/js/OrderStats.js](public/js/OrderStats.js)

</details>



This document provides a comprehensive overview of the Binance Trading Bot user interface, its components, and how to navigate and interact with them. For information about configuring the bot settings, see [Configuration System](#5) and for details on trading strategies implementation, see [Trading Strategies](#4).

## 1. User Interface Overview

The Binance Trading Bot features a web-based user interface that allows you to monitor and control your trading activities. The interface is designed to be responsive and provides real-time updates through WebSocket connections.

```mermaid
graph TD
    subgraph "Main UI Components"
        App["App"]
        Header["Header"]
        AccountSection["Account Information"]
        ProfitLossSection["Profit/Loss Tracking"]
        OrderStatsSection["Order Statistics"]
        SymbolSection["Symbol Trading Cards"]
        StatusSection["Status Information"]
        FooterSection["Footer"]
        
        App --> Header
        App --> AccountSection
        App --> ProfitLossSection
        App --> OrderStatsSection
        App --> SymbolSection
        App --> StatusSection
        App --> FooterSection
    end
    
    subgraph "Header Components"
        Header --> FilterIcon["Filter Icon"]
        Header --> SettingIcon["Global Settings"]
        Header --> ManualTradeIcon["Manual Trade"]
        Header --> DustTransferIcon["Dust Transfer"]
    end
    
    subgraph "Account Components"
        AccountSection --> AccountBalance["Account Balance"]
        AccountBalance --> AssetDisplay["Asset Display"]
    end
    
    subgraph "Trading Components"
        ProfitLossSection --> OpenTrades["Open Trades"]
        ProfitLossSection --> ClosedTrades["Closed Trades"]
        
        SymbolSection --> CoinCards["Trading Pair Cards"]
        CoinCards --> SymbolActions["Symbol Actions"]
        CoinCards --> BuySellSignals["Buy/Sell Signals"]
        CoinCards --> TradingViewIndicators["TradingView Indicators"]
    end
    
    subgraph "Navigation Components"
        Pagination["Pagination"]
        SearchFilter["Search & Filter"]
        
        App --> Pagination
        FilterIcon --> SearchFilter
    end
    
    WebSocket["WebSocket Connection"] -.-> App
```

The UI is built using React and communicates with the backend through WebSocket connections. The main interface components are organized into sections that display different aspects of your trading activity.

Sources: [public/js/App.js:365-561]()

## 2. WebSocket Communication

The UI maintains a persistent WebSocket connection to the backend, allowing for real-time updates.

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "Web UI"
    participant WS as "WebSocket"
    participant Backend as "Backend"
    
    User->>UI: Load application
    UI->>WS: Connect
    WS->>Backend: Establish connection
    Backend->>WS: Send initial data
    WS->>UI: Update UI with data
    
    loop Every second
        UI->>WS: Request latest data
        WS->>Backend: Forward request
        Backend->>WS: Send updated data
        WS->>UI: Update UI components
    end
    
    User->>UI: Perform action (e.g., change settings)
    UI->>WS: Send command
    WS->>Backend: Forward command
    Backend->>WS: Send notification
    WS->>UI: Display notification
```

The UI sends commands to the backend and receives updates through the WebSocket. It also makes a request for the latest data every second to ensure the information displayed is current.

Sources: [public/js/App.js:163-274](), [public/js/App.js:292-299]()

## 3. Header Section

The header section contains navigation and action icons that allow you to access different features of the bot.

### 3.1 Filter Icon

The Filter Icon opens a modal that allows you to filter and sort the trading pairs displayed in the UI.

![Filter Modal Features](https://raw.githubusercontent.com/chrisleekr/binance-trading-bot/master/docs/images/filter.png)

- **Search symbols**: Filter trading pairs by keyword
- **Sort symbols**: Sort trading pairs by different criteria (e.g., profit, alphabetical)
- **Hide inactive**: Hide trading pairs that are temporarily disabled

Sources: [public/js/FilterIcon.js:1-265]()

### 3.2 Global Settings

The Global Settings icon allows you to configure various aspects of the bot, including:

- Grid Trade settings
- Bot options
- TradingView settings
- Order limits
- Backup and restore functionality

### 3.3 Manual Trade

The Manual Trade icon opens a modal that allows you to manually execute buy or sell orders for specific trading pairs.

### 3.4 Dust Transfer

The Dust Transfer icon opens a modal that allows you to convert small balances (dust) into BNB.

## 4. Account Information Section

The Account Information section displays your Binance account balances and related information.

```mermaid
graph TD
    subgraph "AccountWrapper Component"
        AW["AccountWrapper"]
        AB["Account Balance"]
        AA["Account Assets"]
        DT["Dust Transfer"]
        
        AW --> AB
        AB --> AA
        AW --> DT
    end
    
    subgraph "AccountWrapperAsset Component"
        AA --> Asset["Asset Information"]
        Asset --> Free["Free Balance"]
        Asset --> Locked["Locked Balance"]
        Asset --> Estimate["Value Estimate"]
        Asset --> Filter["Filter Button"]
    end
    
    Filter -.-> SearchKeyword["Search by Asset"]
```

The Account Information section shows:
- Total balance for each asset
- Free and locked balances
- Estimated value in quote currency (if available)
- Ability to filter trading pairs by clicking on an asset

Sources: [public/js/AccountWrapper.js:1-84](), [public/js/AccountWrapperAsset.js:1-69]()

## 5. Profit/Loss Section

The Profit/Loss section displays information about your open trades and closed trades, including:

- Open trades with current profit/loss
- Closed trades with realized profit/loss
- Total profit/loss across all trading pairs
- Period selection for closed trades (1d, 1w, 1m, all)

## 6. Order Statistics Section

The Order Statistics section displays summary information about your orders.

```mermaid
graph LR
    subgraph "OrderStats Component"
        OS["OrderStats"]
        BuyOrders["Open Buy Orders"]
        OpenTrades["Open Trades"]
        Filtering["Filtering Indicator"]
        Hidden["Hidden Symbols Indicator"]
        
        OS --> BuyOrders
        OS --> OpenTrades
        OS --> Filtering
        OS --> Hidden
    end
    
    BuyOrders -.-> FilterByOpenOrders["Filter by 'open orders'"]
    OpenTrades -.-> FilterByOpenTrades["Filter by 'open trades'"]
    Filtering -.-> ClearFilter["Clear Filter"]
```

The Order Statistics section shows:
- Number of open buy orders
- Number of open trades
- Current filtering status (if active)
- Indication if some symbols are hidden

Clicking on the statistics allows you to quickly filter the symbols shown.

Sources: [public/js/OrderStats.js:1-67]()

## 7. Symbol Trading Cards

The Symbol Trading Cards section is the main part of the interface, displaying individual cards for each trading pair.

```mermaid
graph TD
    subgraph "CoinWrapper Component"
        CW["CoinWrapper"]
        SymbolHeader["Symbol Header"]
        PriceInfo["Price Information"]
        BuySignals["Buy Signals"]
        SellSignals["Sell Signals"]
        TVIndicators["TradingView Indicators"]
        OpenOrders["Open Orders"]
        
        CW --> SymbolHeader
        CW --> PriceInfo
        CW --> BuySignals
        CW --> SellSignals
        CW --> TVIndicators
        CW --> OpenOrders
    end
    
    subgraph "Symbol Actions"
        SymbolHeader --> SymbolSettings["Symbol Settings"]
        SymbolHeader --> SymbolLogs["Symbol Logs"]
        SymbolHeader --> TriggerBuy["Trigger Buy"]
        SymbolHeader --> TriggerSell["Trigger Sell"]
        SymbolHeader --> GridCalculator["Grid Calculator"]
    end
    
    PriceInfo --> CurrentPrice["Current Price"]
    PriceInfo --> LowestPrice["Lowest Price"]
    PriceInfo --> BuyATL["Buy at Lowest Price"]
    
    BuySignals --> TriggerPrice["Trigger Price"]
    BuySignals --> DifferenceToBuy["Difference to Buy"]
    
    SellSignals --> LastBuyPrice["Last Buy Price"]
    SellSignals --> ProfitPercentage["Profit Percentage"]
    SellSignals --> StopLoss["Stop Loss"]
```

Each trading pair card displays:
- Symbol header with actions (settings, logs, manual triggers)
- Current price and price movement indicators
- Buy signal information (trigger price, difference to buy)
- Sell signal information (last buy price, profit percentage, stop loss)
- TradingView technical indicators
- Open orders for the symbol

The cards use color coding to indicate price movements and buy/sell signals, making it easy to identify potential trades at a glance.

Sources: [public/js/App.js:414-445]()

## 8. Responsive Design and Layout

The UI is designed to be responsive and adapts to different screen sizes.

```mermaid
graph TD
    subgraph "Responsive Layout"
        Breakpoints["Responsive Breakpoints"]
        Wrappers["Flex Wrappers"]
        Cards["Symbol Cards"]
        
        Breakpoints --> Wrappers
        Wrappers --> Cards
    end
    
    subgraph "Card Layout"
        Cards --> FullWidth["100% (up to 550px)"]
        Cards --> HalfWidth["50% (550px - 825px)"]
        Cards --> ThirdWidth["33.33% (825px - 1100px)"]
        Cards --> QuarterWidth["25% (1100px - 1650px)"]
        Cards --> SixthWidth["16.66% (1650px - 3300px)"]
        Cards --> EighthWidth["8.33% (>3300px)"]
    end
```

The number of symbol cards shown per row changes based on the screen width:
- 1 card per row on small screens (up to 550px)
- 2 cards per row on medium screens (550px - 825px)
- 3 cards per row on larger screens (825px - 1100px)
- 4 cards per row on extra large screens (1100px - 1650px)
- 6 cards per row on very large screens (1650px - 3300px)
- 12 cards per row on extremely large screens (>3300px)

Sources: [public/css/App.css:300-349]()

## 9. Pagination

For accounts with many trading pairs, the UI implements pagination to improve performance and navigation.

```mermaid
graph LR
    subgraph "Pagination Component"
        P["Pagination"]
        First["First Page"]
        Prev["Previous Page"]
        Numbers["Page Numbers"]
        Next["Next Page"]
        Last["Last Page"]
        
        P --> First
        P --> Prev
        P --> Numbers
        P --> Next
        P --> Last
    end
    
    First -.-> "setPage(1)"
    Prev -.-> "setPage(page-1)"
    Numbers -.-> "setPage(pageNum)"
    Next -.-> "setPage(page+1)"
    Last -.-> "setPage(lastPage)"
```

The pagination controls appear at both the top and bottom of the symbol cards section, allowing for easy navigation between pages of trading pairs.

Sources: [public/js/App.js:447-495](), [public/css/App.css:1016-1047]()

## 10. Notifications

The UI provides notifications for important events such as trades, errors, and system messages.

```mermaid
graph TD
    subgraph "Notification System"
        N["Notification Types"]
        Info["Info Messages"]
        Buy["Buy Notifications"]
        Sell["Sell Notifications"]
        Success["Success Messages"]
        Warning["Warning Messages"]
        
        N --> Info
        N --> Buy
        N --> Sell
        N --> Success
        N --> Warning
    end
    
    WebSocket["WebSocket Notification"] --> Toast["Display Toast"]
    Trade["Trade Execution"] --> Toast
    Error["Error Event"] --> Toast
    SystemEvent["System Event"] --> Toast
```

Notifications appear as toast messages in the bottom right corner of the screen, with different colors indicating different types of notifications.

Sources: [public/js/App.js:75-134](), [public/js/App.js:147-161](), [public/js/App.js:235-241]()

## 11. Authentication and Security

The UI implements an authentication system to protect access to the trading bot.

```mermaid
graph TD
    subgraph "Authentication Flow"
        Auth["Authentication Check"]
        Token["Auth Token"]
        Lock["Lock Screen"]
        UI["Main UI"]
        
        Auth --> Token
        Token -->|Valid| UI
        Token -->|Invalid| Lock
    end
    
    LocalStorage["localStorage.authToken"] --> Token
    WebSocket["WebSocket Messages"] -->|"Include authToken"| Backend["Backend Validation"]
```

If authentication is enabled in the bot options, users must enter a password to access the UI. The authentication token is stored in the browser's local storage and included in WebSocket messages to validate requests.

Sources: [public/js/App.js:397-400](), [public/js/App.js:296-298]()

## 12. Error Handling

The UI handles various error conditions gracefully, showing appropriate error screens and messages.

```mermaid
graph TD
    subgraph "Error Handling"
        Check["Error Checks"]
        Loading["Loading Screen"]
        APIError["API Error Screen"]
        Lock["Lock Screen"]
        Reconnect["WebSocket Reconnection"]
        
        Check -->|"isLoaded === false"| Loading
        Check -->|"API Error"| APIError
        Check -->|"Authentication Required"| Lock
        Check -->|"WebSocket Disconnected"| Reconnect
    end
    
    Reconnect -->|"Attempt Reconnection"| Check
```

The UI shows appropriate screens for different error conditions:
- Loading screen while data is being loaded
- API error screen if there are issues connecting to the Binance API
- Lock screen if authentication is required
- Automatic WebSocket reconnection attempts if the connection is lost

Sources: [public/js/App.js:394-404](), [public/js/App.js:256-272]()

## 13. Dark Theme

The UI uses a dark theme by default, which is easier on the eyes for extended trading sessions.

```
Color Scheme:
- Background: #191f2c (dark blue-gray)
- Card backgrounds: #272b38 (slightly lighter blue-gray)
- Text: #cfcfcf (light gray)
- Buy/Positive: #02c076 (green)
- Sell/Negative: #f84960 (red)
- Info/Links: #809fff (blue)
- Warnings: #bf5e0f (orange)
```

The dark theme is implemented through CSS classes and uses consistent color coding throughout the interface.

Sources: [public/css/App.css:1-16](), [public/css/App.css:496-506]()

## 14. Summary

The Binance Trading Bot User Interface provides a comprehensive dashboard for monitoring and controlling your trading activities. The key components are:

| Component | Purpose |
|-----------|---------|
| Header | Provides access to filtering, settings, manual trading, and dust transfer |
| Account Information | Displays account balances and asset information |
| Profit/Loss Section | Shows profit and loss information for open and closed trades |
| Order Statistics | Displays summary information about your orders |
| Symbol Trading Cards | Shows detailed information and controls for each trading pair |
| Pagination | Allows navigation between pages of trading pairs |
| Notifications | Provides real-time notifications of important events |

The UI is designed to be responsive, user-friendly, and provides real-time updates through WebSocket connections. It uses a dark theme by default and consistent color coding to make it easy to identify different types of information at a glance.

For more detailed information about specific aspects of the trading bot, refer to the other wiki pages, such as [Configuration System](#5) for setting up the bot and [Trading Strategies](#4) for understanding how the bot makes trading decisions.

---

# Page: Dashboard and Status

# Dashboard and Status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/App.css](public/css/App.css)
- [public/js/AccountWrapper.js](public/js/AccountWrapper.js)
- [public/js/AccountWrapperAsset.js](public/js/AccountWrapperAsset.js)
- [public/js/App.js](public/js/App.js)
- [public/js/FilterIcon.js](public/js/FilterIcon.js)
- [public/js/OrderStats.js](public/js/OrderStats.js)

</details>



This page documents the Dashboard and Status components of the Binance Trading Bot. The Dashboard is the primary user interface for monitoring and controlling your automated trading operations. The Status component specifically displays system health and resource utilization metrics.

For information about configuring specific trading pairs, see [Trading Pair Management](#6.2). For account information and profit tracking, see [Account and Profit Tracking](#6.3).

## Dashboard Overview

The Dashboard provides a real-time view of your trading activities through a WebSocket connection with the backend. It displays account information, trading pairs, order statistics, and system status in a responsive layout.

```mermaid
graph TD
    subgraph "Dashboard Components"
        A["App"] --> B["Header"]
        A --> C["Account Information"]
        A --> D["Profit/Loss Section"]
        A --> E["Order Statistics"]
        A --> F["Trading Pairs Grid"]
        A --> G["Status Component"]
        A --> H["Footer"]
        
        B --> B1["Filter Options"]
        B --> B2["Global Settings"]
        B --> B3["Manual Trade"]
        B --> B4["Dust Transfer"]
        
        E --> E1["Open Buy Orders Counter"]
        E --> E2["Open Trades Counter"]
        E --> E3["Search/Filter Indicator"]
        
        F --> F1["Multiple Symbol Cards"]
        
        G --> G1["API Information"]
        G --> G2["Monitoring Statistics"]
    end
```

Sources: [public/js/App.js:497-559]()

## Dashboard UI Structure

The Dashboard UI is structured as a single-page application with several key sections:

```mermaid
flowchart TD
    subgraph "App Layout"
        direction TB
        H["Header"]
        AB["App Body"]
        F["Footer"]
        
        H --> AB
        AB --> F
        
        subgraph "App Body Header"
            direction LR
            AW["AccountWrapper"]
            PL["ProfitLossWrapper"]
            OS["OrderStats"]
        end
        
        subgraph "App Body Content"
            direction TB
            P1["Pagination"]
            CW["Coin Wrappers Grid"]
            P2["Pagination"]
        end
        
        subgraph "App Body Footer"
            S["Status Component"]
        end
        
        AB --> "App Body Header"
        "App Body Header" --> "App Body Content"
        "App Body Content" --> "App Body Footer"
    end
```

Sources: [public/js/App.js:512-549]()

The main dashboard content is rendered in `App.js`, which organizes all components into a coherent interface. Each component receives data through props from the parent App component, which maintains the application state.

## WebSocket Data Flow

The dashboard establishes a WebSocket connection to receive real-time updates from the backend:

```mermaid
sequenceDiagram
    participant Dashboard as "Dashboard UI"
    participant WebSocket
    participant Backend
    participant DB as "MongoDB/Redis"
    
    Dashboard->>WebSocket: Connect on component mount
    WebSocket-->>Dashboard: Connection established
    
    loop Every Second
        Dashboard->>WebSocket: requestLatest()
        WebSocket->>Backend: Forward request
        Backend->>DB: Fetch latest data
        DB-->>Backend: Return data
        Backend-->>WebSocket: Send latest data
        WebSocket-->>Dashboard: Update state
    end
    
    Dashboard->>WebSocket: Send commands (filter, sort, etc.)
    WebSocket->>Backend: Process commands
    Backend-->>WebSocket: Send updated data
    WebSocket-->>Dashboard: Update UI
```

Sources: [public/js/App.js:137-145](), [public/js/App.js:163-273](), [public/js/App.js:334-357]()

## Account and Order Information

The Account section displays balance information using the `AccountWrapper` component:

| Component | Purpose |
|-----------|---------|
| `AccountWrapper` | Container for account information |
| `AccountWrapperAsset` | Displays individual asset balances |

The Order Statistics section provides quick metrics about current trading activity:

```mermaid
graph LR
    OrderStats["OrderStats Component"] --> OB["Open Buy Orders Counter"]
    OrderStats --> OT["Open Trades Counter"]
    OrderStats --> FS["Active Filter Indicator"]
    OrderStats --> HI["Hidden Coins Indicator"]
```

Sources: [public/js/AccountWrapper.js:26-84](), [public/js/OrderStats.js:4-67]()

## Filtering and Sorting

The Dashboard includes comprehensive filtering and sorting capabilities through the `FilterIcon` component:

```mermaid
graph TD
    F["FilterIcon Component"]
    
    F --> S["Sort Options"]
    F --> FO["Filter Options"]
    
    S --> S1["Default Order"]
    S --> S2["Buy Difference (asc/desc)"]
    S --> S3["Sell Profit (asc/desc)"]
    S --> S4["Alphabetical (asc/desc)"]
    
    FO --> F1["Search by Keyword"]
    FO --> F2["Hide Inactive Symbols"]
```

The filter settings are preserved in the browser's localStorage for persistence between sessions.

Sources: [public/js/FilterIcon.js:15-263](), [public/js/App.js:47-53](), [public/js/App.js:335-349]()

## Status Component

The Status component at the bottom of the dashboard provides critical system information:

| Metric | Description |
|--------|-------------|
| API Info | Information about the Binance API connection |
| Streams Count | Number of active WebSocket streams |
| Monitoring Symbols Count | Number of trading pairs being monitored |
| Cached Monitoring Symbols Count | Number of symbols cached for quick access |

This information is essential for monitoring the health and performance of the bot.

Sources: [public/js/App.js:542-547]()

## Responsive Design

The Dashboard implements a responsive design that adapts to different screen sizes:

```mermaid
graph LR
    RD["Responsive Design"]
    
    RD --> L["Large Screens"]
    RD --> M["Medium Screens"] 
    RD --> S["Small Screens"]
    RD --> XS["Mobile Devices"]
    
    L --> L1["8 coins per row (12.5% width)"]
    M --> M1["4 coins per row (25% width)"]
    S --> S1["3 coins per row (33.33% width)"]
    XS --> XS1["1 coin per row (100% width)"]
```

The CSS media queries in `App.css` control these layout transitions, ensuring the interface is usable on any device.

Sources: [public/css/App.css:316-349]()

## Data Structures

The main `App` component maintains several key state objects that power the dashboard:

```mermaid
classDiagram
    class AppState {
        webSocket: Object
        configuration: Object
        orderStats: Object
        symbols: Array
        accountInfo: Object
        closedTrades: Array
        selectedSortOption: Object
        searchKeyword: String
        page: Number
        totalPages: Number
        streamsCount: Number
        monitoringSymbolsCount: Number
        cachedMonitoringSymbolsCount: Number
    }
    
    class Symbol {
        symbol: String
        symbolConfiguration: Object
        buy: Object
        sell: Object
        openOrders: Array
        tradingView: Object
    }
    
    class OrderStats {
        numberOfBuyOpenOrders: Number
        numberOfOpenTrades: Number
    }
    
    AppState --> Symbol : contains
    AppState --> OrderStats : contains
```

Sources: [public/js/App.js:8-66]()

## Real-time Updates

The Dashboard updates in real-time through a combination of:

1. A WebSocket connection that pushes updates from the server
2. A polling mechanism that requests the latest data every second
3. User-triggered updates when filtering or navigating

When the WebSocket connection is disrupted, the system automatically attempts to reconnect with a 1-second retry interval.

Sources: [public/js/App.js:256-273](), [public/js/App.js:357]()

## Pagination System

For improved performance with many trading pairs, the Dashboard implements pagination:

```mermaid
graph TD
    P["Pagination System"]
    
    P --> C["Controls"]
    P --> L["Logic"]
    
    C --> C1["First/Previous Buttons"]
    C --> C2["Page Numbers"]
    C --> C3["Next/Last Buttons"]
    
    L --> L1["Current Page Tracking"]
    L --> L2["Total Pages Calculation"]
    L --> L3["Dynamic Button Generation"]
```

The pagination controls are rendered both above and below the trading pairs grid for easy navigation.

Sources: [public/js/App.js:450-495](), [public/js/App.js:538-540]()

## Notifications System

The Dashboard includes a notification system that alerts users to important events:

| Notification Type | Color | Purpose |
|-------------------|-------|---------|
| `info` | Amber | General information |
| `buy` | Green | Buy order executed |
| `sell` | Red | Sell order executed |
| `success` | Blue | Operation successful |
| `warning` | Orange | Warning message |

Notifications appear in the bottom-right corner and automatically dismiss after 8 seconds.

Sources: [public/js/App.js:77-134](), [public/js/App.js:147-161](), [public/js/App.js:236-241]()

## Technical Implementation Notes

- The Dashboard is implemented using React without build tools (using browser-loaded React)
- State management is handled through React's component state
- WebSocket is used for real-time communication with the backend
- Local storage is used for persisting user preferences

The main entry point for the Dashboard is the `App` class in `App.js`, which handles the WebSocket connection, state management, and rendering of all child components.

Sources: [public/js/App.js:4-564]()

---

# Page: Trading Pair Management

# Trading Pair Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/extensions.json](.vscode/extensions.json)
- [public/img/calculator-diagram.png](public/img/calculator-diagram.png)
- [public/js/CoinWrapperBuySignal.js](public/js/CoinWrapperBuySignal.js)
- [public/js/CoinWrapperSellSignal.js](public/js/CoinWrapperSellSignal.js)
- [public/js/SymbolGridCalculator.js](public/js/SymbolGridCalculator.js)

</details>



## Purpose and Scope

This document details how to manage trading pairs from the Binance Trading Bot's user interface. It covers the components for viewing pair information, understanding buy/sell signals, configuring grid trades, and performing manual trading actions. For information about the overall dashboard, see [Dashboard and Status](#6.1), and for details on tracking profits, see [Account and Profit Tracking](#6.3).

## Trading Pair UI Overview

Trading pairs in the Binance Trading Bot UI are managed through the CoinWrapper component, which displays comprehensive information and controls for each symbol (trading pair). The interface provides real-time data on current prices, buy/sell signals, and grid trade configurations.

```mermaid
flowchart TD
    User["User"] --> CoinWrapper["CoinWrapper Component"]
    
    subgraph "Trading Pair UI Components"
        CoinWrapper --> CoinWrapperHeader["CoinWrapperHeader
        (Symbol, Actions)"]
        CoinWrapper --> CoinWrapperBuySignal["CoinWrapperBuySignal
        (Buy information, Grid Trades)"]
        CoinWrapper --> CoinWrapperSellSignal["CoinWrapperSellSignal
        (Sell information, Grid Trades)"]
        CoinWrapper --> CoinWrapperTradingView["CoinWrapperTradingView
        (Technical indicators)"]
        
        CoinWrapperHeader --> SymbolSettings["Symbol Settings"]
        CoinWrapperHeader --> SymbolLogs["Logs"]
        CoinWrapperHeader --> SymbolTriggerBuy["Trigger Buy"]
        CoinWrapperHeader --> SymbolTriggerSell["Trigger Sell"]
        CoinWrapperHeader --> SymbolGridCalculator["Grid Calculator"]
    end
```

Sources: [public/js/CoinWrapperBuySignal.js](), [public/js/CoinWrapperSellSignal.js](), [public/js/SymbolGridCalculator.js]()

## Buy Signal Section

The Buy Signal section displays critical information about buy conditions, prices, and grid trades. It helps users monitor current market conditions and make informed buying decisions.

### Key Components

1. **Buy Signal Header**: Shows the candle interval/limit and whether buying is enabled for the pair
2. **ATH Restriction** (if enabled): Displays the All-Time High price and restricted buy price
3. **Price Information**: Shows highest, current, and lowest prices
4. **Grid Trades**: Displays configured buy grid trades with their status and details
5. **Suggested Breakeven Amount**: Provides a calculated amount for achieving breakeven

```mermaid
flowchart TD
    BuySignal["CoinWrapperBuySignal Component"] --> Header["Buy Signal Header (Enabled/Disabled)"]
    BuySignal --> ATHRestriction["ATH Restriction (Optional)"]
    BuySignal --> PriceInfo["Price Information"]
    BuySignal --> GridTrades["Grid Trades Configuration"]
    BuySignal --> BreakevenAmount["Suggested Breakeven Amount"]
    
    PriceInfo --> HighestPrice["Highest Price"]
    PriceInfo --> CurrentPrice["Current Price"]
    PriceInfo --> LowestPrice["Lowest Price"]
    
    GridTrades --> GridTrade1["Grid Trade #1"]
    GridTrades --> GridTrade2["Grid Trade #2"]
    GridTrades --> GridTradeN["Grid Trade #N"]
    
    GridTrade1 --> TriggerPercentage["Trigger Percentage"]
    GridTrade1 --> StopPercentage["Stop Percentage"]
    GridTrade1 --> LimitPercentage["Limit Percentage"]
    GridTrade1 --> PurchaseAmount["Purchase Amount"]
    GridTrade1 --> ExecutionStatus["Execution Status"]
```

Sources: [public/js/CoinWrapperBuySignal.js:20-510]()

The Buy Signal section calculates various critical values:

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| Trigger Price | Price at which buy order would be placed | [CoinWrapperBuySignal.js:172-229]() |
| Difference to Buy | Percentage difference between current price and trigger price | [CoinWrapperBuySignal.js:232-246]() |
| Grid Trade Status | Shows if a grid trade has been executed or is waiting | [CoinWrapperBuySignal.js:140-155]() |
| Purchased Details | Shows date, price, quantity and amount for executed trades | [CoinWrapperBuySignal.js:252-283]() |

## Sell Signal Section

The Sell Signal section provides information about sell conditions, last buy price, current profit/loss, and configured sell grid trades.

### Key Components

1. **Sell Signal Header**: Shows whether selling and stop-loss are enabled
2. **Current Price**: Displays the current market price
3. **Last Buy Price**: Shows when and at what price the coin was last purchased
4. **Profit/Loss**: Shows current profit or loss in both amount and percentage
5. **Grid Trades**: Displays configured sell grid trades with their status and details
6. **Stop-Loss**: Shows stop-loss price and difference (if enabled)

```mermaid
flowchart TD
    SellSignal["CoinWrapperSellSignal Component"] --> Header["Sell Signal Header (Enabled/Disabled)"]
    SellSignal --> CurrentPrice["Current Price"]
    SellSignal --> LastBuyPrice["Last Buy Price"]
    SellSignal --> ProfitLoss["Profit/Loss Information"]
    SellSignal --> GridTrades["Grid Trades Configuration"]
    SellSignal --> StopLoss["Stop-Loss (if enabled)"]
    
    LastBuyPrice --> LastBuyDate["Last Buy Date"]
    LastBuyPrice --> LastBuyAmount["Last Buy Amount"]
    
    GridTrades --> GridTrade1["Grid Trade #1"]
    GridTrades --> GridTrade2["Grid Trade #2"]
    GridTrades --> GridTradeN["Grid Trade #N"]
    
    GridTrade1 --> TriggerPercentage["Trigger Percentage"]
    GridTrade1 --> StopPercentage["Stop Percentage"]
    GridTrade1 --> LimitPercentage["Limit Percentage"]
    GridTrade1 --> QuantityPercentage["Quantity Percentage"]
    GridTrade1 --> ExecutionStatus["Execution Status"]
    
    StopLoss --> StopLossPrice["Stop-Loss Price"]
    StopLoss --> StopLossDifference["Difference to Stop-Loss"]
```

Sources: [public/js/CoinWrapperSellSignal.js:20-447]()

The Sell Signal section calculates these important values:

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| Trigger Price | Price at which sell order would be placed | [CoinWrapperSellSignal.js:158-177]() |
| Difference to Sell | Percentage difference between current price and trigger price | [CoinWrapperSellSignal.js:180-188]() |
| Current Profit | Profit or loss based on current price vs. last buy price | [CoinWrapperSellSignal.js:330-342]() |
| Stop-Loss Price | Price at which a stop-loss order would be triggered | [CoinWrapperSellSignal.js:347-371]() |

## Grid Trade Management

Grid trading is a core strategy of the Binance Trading Bot, allowing users to set up multiple buy and sell points at different price levels. The UI provides detailed visualization and management of these grid trades.

### Buy Grid Trades

Each buy grid trade can be in one of these states:
- **Waiting**: Waiting for previous grid trades to execute or for price to reach trigger point
- **Ready to Execute**: Current grid trade waiting for price to reach trigger point
- **Executed**: Grid trade has been successfully executed

The UI shows the following information for each grid trade:

```
Grid Trade #N
├── Trigger price percentage
├── Stop price percentage
├── Limit price percentage
├── Min purchase amount (if set)
└── Max purchase amount
```

When a grid trade is executed, additional details are shown:
```
Grid Trade #N (Executed)
├── Purchased date
├── Purchased price
├── Purchased quantity
└── Purchased amount
```

Sources: [public/js/CoinWrapperBuySignal.js:44-339]()

### Sell Grid Trades

Similar to buy grid trades, each sell grid trade can be in one of the following states:
- **Waiting**: Waiting for previous grid trades to execute or for price to reach trigger point
- **Ready to Execute**: Current grid trade waiting for price to reach trigger point
- **Executed**: Grid trade has been successfully executed

The UI shows the following information for each sell grid trade:

```
Grid Trade #N
├── Trigger price percentage
├── Stop price percentage
├── Limit price percentage
└── Sell quantity percentage
```

When a grid trade is executed, additional details are shown:
```
Grid Trade #N (Executed)
├── Sold date
├── Sold price
├── Sold quantity
└── Sold amount
```

Sources: [public/js/CoinWrapperSellSignal.js:47-271]()

## Manual Trading Actions

The Binance Trading Bot UI allows for manual trading actions to complement the automated grid trading system.

```mermaid
flowchart LR
    User["User"] --> |"Interacts with"| UI["Trading Pair UI"]
    
    subgraph "Manual Trading Actions"
        UI --> TriggerBuy["SymbolTriggerBuyIcon
        (Force Buy now)"]
        UI --> TriggerSell["SymbolTriggerSellIcon
        (Force Sell now)"]
        UI --> SetLastBuyPrice["CoinWrapperSellLastBuyPrice
        (Set Last Buy Price)"]
        UI --> GridCalculator["SymbolGridCalculator
        (Calculate optimal buy amount)"]
    end
    
    TriggerBuy --> |"Sends WebSocket"| Backend["Backend"]
    TriggerSell --> |"Sends WebSocket"| Backend
    SetLastBuyPrice --> |"Sends WebSocket"| Backend
    
    Backend --> |"Processes request"| BinanceAPI["Binance Exchange API"]
    Backend --> |"Updates"| DB["MongoDB"]
```

Sources: [public/js/CoinWrapperBuySignal.js:94-97](), [public/js/CoinWrapperSellSignal.js:97-100]()

### Trigger Buy/Sell

The UI provides buttons to manually trigger buy or sell orders for a trading pair:

1. **Trigger Buy**: Forces a buy order at the current market price, bypassing the configured grid trade triggers
2. **Trigger Sell**: Forces a sell order at the current market price, bypassing the configured grid trade triggers

These actions are accessible from the trading pair header and within the grid trade sections when conditions allow for manual intervention.

## Grid Calculator

The Grid Calculator is a utility tool that helps users determine the optimal amount to purchase at a specific buy trigger point to achieve break-even when the market price rebounds to a targeted percentage.

```mermaid
flowchart TD
    GridCalculator["SymbolGridCalculator"] --> InputSection["User Input Section"]
    GridCalculator --> CalculationSection["Calculation Section"]
    GridCalculator --> ResultSection["Result Display"]
    
    InputSection --> TotalSpentAmount["Total Spent Amount"]
    InputSection --> TotalQuantity["Total Quantity Acquired"]
    InputSection --> BuyTrigger["Buy Trigger Percentage"]
    InputSection --> SellTrigger["Expected Price Rebound Percentage"]
    
    CalculationSection --> EquivalentLastBuyPrice["Equivalent Last Buy Price"]
    CalculationSection --> EquivalentMarketPrice["Equivalent Market Price"]
    CalculationSection --> DifferenceFromCurrentPrice["Difference From Current Price"]
    
    ResultSection --> BreakevenAmount["Suggested Breakeven Amount"]
    ResultSection --> ExplanationText["Explanation of Result"]
```

Sources: [public/js/SymbolGridCalculator.js:64-366]()

### Using the Grid Calculator

1. **Access**: Click the calculator icon in the trading pair header or buy signal section
2. **Inputs**:
   - Total spent amount: How much you've spent on the coin
   - Total quantity acquired: How many coins you've purchased
   - Buy trigger percentage: At what percentage decrease from last buy price you want to make a new purchase
   - Expected price rebound percentage: How much you expect the price to rebound after your purchase
3. **Results**:
   - The calculator will display the suggested purchase amount to achieve break-even if the market rebounds to your target

The calculator is particularly useful when:
- You have made manual trades outside the bot
- You want to recover from a losing position
- You need to determine the optimal amount for your next grid trade

Key calculations performed:

| Calculation | Formula | Code Reference |
|-------------|---------|----------------|
| Equivalent Last Buy Price | Total Amount / Total Quantity | [SymbolGridCalculator.js:153-155]() |
| Buy Price Equivalent | Last Buy Price × Buy Trigger | [SymbolGridCalculator.js:140]() |
| Difference from Current Price | ((Buy Trigger × Last Buy Price - Current Price) / Current Price) × 100 | [SymbolGridCalculator.js:162-163]() |
| Breakeven Amount | (Total Amount - Total Quantity × Buy Trigger × Last Buy Price × Sell Trigger) / (Sell Trigger - 1) | [SymbolGridCalculator.js:166-172]() |

Sources: [public/js/SymbolGridCalculator.js:113-172]()

## Data Flow in Trading Pair Management

Understanding how data flows between the UI components and the backend is crucial for effective trading pair management.

```mermaid
sequenceDiagram
    participant User
    participant CoinWrapper as "CoinWrapper Component"
    participant WebSocket as "WebSocket Connection"
    participant Backend as "Node.js Backend"
    participant Binance as "Binance API"
    participant DB as "MongoDB"
    
    Backend->>Binance: Request symbol information
    Binance-->>Backend: Return symbol data
    Backend->>DB: Store symbol configuration
    Backend->>WebSocket: Send initial symbol data
    WebSocket-->>CoinWrapper: Display symbol information
    
    User->>CoinWrapper: View trading pair
    CoinWrapper-->>User: Show buy/sell signals, grid trades
    
    User->>CoinWrapper: Trigger manual buy
    CoinWrapper->>WebSocket: Send buy request
    WebSocket->>Backend: Process buy request
    Backend->>Binance: Place buy order
    Binance-->>Backend: Order confirmation
    Backend->>DB: Update order history
    Backend->>WebSocket: Send updated symbol data
    WebSocket-->>CoinWrapper: Update UI with new order
    CoinWrapper-->>User: Display updated information
```

Sources: [public/js/CoinWrapperBuySignal.js:21-22](), [public/js/CoinWrapperSellSignal.js:21-22]()

## Best Practices for Trading Pair Management

1. **Regular Monitoring**: Check your trading pairs regularly to ensure they are performing as expected
2. **Understanding Signals**: Learn to interpret buy and sell signals to make informed decisions
3. **Grid Trade Configuration**: Configure grid trades based on the volatility of the trading pair
4. **Manual Intervention**: Use manual trading actions when market conditions change rapidly
5. **Use the Grid Calculator**: Leverage the grid calculator to determine optimal buy amounts for recovering positions
6. **Review Executed Trades**: Regularly review executed trades to understand the performance of your grid strategy

By effectively managing your trading pairs through the UI, you can optimize your trading strategy and improve your overall trading performance with the Binance Trading Bot.

---

# Page: Account and Profit Tracking

# Account and Profit Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/js/CoinWrapperAction.js](public/js/CoinWrapperAction.js)
- [public/js/ProfitLossWrapper.js](public/js/ProfitLossWrapper.js)
- [public/js/QuoteAssetGridTradeArchiveIcon.js](public/js/QuoteAssetGridTradeArchiveIcon.js)
- [public/js/SymbolGridTradeArchiveIcon.js](public/js/SymbolGridTradeArchiveIcon.js)

</details>



## Overview and Purpose

The Account and Profit Tracking functionality in the Binance Trading Bot provides users with comprehensive visibility into their trading account balance, active trading positions, realized profits, and historical performance. This system allows traders to monitor their open trades, track closed trade history, and analyze profitability across different time periods and assets.

This page documents the technical implementation of these features, focusing on the UI components, data flow, and calculation methods used for tracking account information and trading performance. For information on managing trading pairs, see [Trading Pair Management](#6.2), and for dashboard information, see [Dashboard and Status](#6.1).

## Architecture Overview

### Component Structure

The account and profit tracking functionality is primarily implemented through several React components that display different aspects of the user's trading activity and performance.

```mermaid
graph TD
    App["App.js"] --> ProfitLoss["ProfitLossWrapper.js"]
    App --> Account["AccountWrapper.js"]
    
    ProfitLoss --> OpenSection["Open Trades Section"]
    ProfitLoss --> ClosedSection["Closed Trades Section"]
    
    OpenSection --> OpenTradeDisplay["Asset P/L Display"]
    ClosedSection --> ClosedTradeDisplay["Quote Asset P/L Display"]
    ClosedSection --> PeriodFilter["Time Period Filter"]
    
    ClosedTradeDisplay --> QuoteArchive["QuoteAssetGridTradeArchiveIcon"]
    
    App --> Coin["CoinWrapper Component"]
    Coin --> SymbolSection["Symbol Section"]
    SymbolSection --> SymbolArchive["SymbolGridTradeArchiveIcon"]
```

Sources: [public/js/ProfitLossWrapper.js:4-436](), [public/js/QuoteAssetGridTradeArchiveIcon.js:5-578](), [public/js/SymbolGridTradeArchiveIcon.js:5-578]()

### Data Flow

The account and profit tracking features rely on data exchange between the frontend components and the backend, which retrieves and processes information from MongoDB.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Frontend as "React Components"
    participant Backend as "Node.js Backend"
    participant Database as "MongoDB"
    
    User->>Frontend: Access dashboard
    Frontend->>Backend: Request account data
    Backend->>Database: Query account balances
    Database->>Backend: Return account data
    Backend->>Frontend: Send processed account data
    Frontend->>User: Display account information
    
    User->>Frontend: Toggle profit/loss sections
    Frontend->>Backend: Request P/L calculations
    Backend->>Database: Query open and closed trades
    Database->>Backend: Return trade data
    Backend->>Frontend: Send processed P/L data
    Frontend->>User: Display P/L information
    
    User->>Frontend: Select time period filter
    Frontend->>Backend: Send period preference
    Backend->>Database: Update user preferences
    Backend->>Database: Query filtered trade data
    Database->>Backend: Return filtered data
    Backend->>Frontend: Send filtered P/L data
    Frontend->>User: Display filtered information
```

Sources: [public/js/ProfitLossWrapper.js:26-84](), [public/js/ProfitLossWrapper.js:110-131]()

## Open Trades Tracking

The Open Trades section displays current trading positions that have not yet been closed. It shows estimated profit or loss for assets currently available for selling with a recorded last buy price.

### Data Structure

The open trades information is processed through the `totalProfitAndLoss` object, which contains details for each quote asset:

```
totalProfitAndLoss: {
  USDT: {
    asset: "USDT",
    estimatedBalance: 123.45,
    profit: 23.45,
    free: 50.00,
    locked: 50.00,
    amount: 100.00
  },
  BUSD: {
    ...
  }
}
```

### Profit Calculation

The profit calculation for open trades follows this logic:

```mermaid
flowchart TD
    Start["Open Trade P/L Calculation"] --> EstBalance["Calculate Estimated Balance"]
    EstBalance --> QuoteAssetTotal["Calculate QuoteAssetTotal = EstimatedBalance - Profit + Free + Locked"]
    EstBalance --> Profit["Calculate Profit = EstimatedBalance - (Free + Locked)"]
    Profit --> Percentage["Calculate Percentage = (Profit / Amount) * 100"]
    QuoteAssetTotal --> OpenTradesRatio["Calculate OpenTradesRatio = ((EstimatedBalance - Profit) / QuoteAssetTotal) * 100"]
```

Sources: [public/js/ProfitLossWrapper.js:148-206]()

### UI Implementation

The Open Trades section is implemented as a collapsible accordion that displays a card for each quote asset. Each card shows:

1. The asset name (e.g., USDT, BUSD)
2. The estimated balance
3. The percentage of total quote asset balance used in open trades
4. The profit/loss amount and percentage

Color coding is applied to indicate positive (green) or negative (red) profit values.

Sources: [public/js/ProfitLossWrapper.js:269-337]()

## Closed Trades Tracking

The Closed Trades section displays historical trading performance for completed trades, organized by quote asset.

### Data Structure

Closed trades information is stored in the `closedTrades` object:

```
closedTrades: {
  USDT: {
    quoteAsset: "USDT",
    trades: 25,
    profit: 134.56,
    profitPercentage: 12.34,
    lastSymbol: "BTCUSDT",
    lastProfit: 23.45,
    lastArchivedAt: "2023-04-01T12:34:56Z"
  },
  BUSD: {
    ...
  }
}
```

### Time Period Filtering

The closed trades section provides filtering capabilities to view performance over different time periods:

- Day (d): Current day's trades
- Week (w): Current week's trades
- Month (m): Current month's trades
- All time (a): All historical trades

The selected period is stored in the component state and synchronized with the backend via the `/closed-trades-set-period` endpoint.

Sources: [public/js/ProfitLossWrapper.js:110-131](), [public/js/ProfitLossWrapper.js:372-408]()

### UI Implementation

The Closed Trades section is implemented as a collapsible accordion that displays:

1. Time period selection buttons (D/W/M/All)
2. A card for each quote asset showing:
   - The asset name
   - Total number of trades
   - Total profit amount and percentage
   - Details of the most recent trade

Each quote asset card also includes an archive icon that opens a detailed trade history modal.

Sources: [public/js/ProfitLossWrapper.js:210-265](), [public/js/ProfitLossWrapper.js:338-432]()

## Detailed Trade History

The bot provides detailed trade history views accessible through archive icons in both the closed trades section and symbol-specific interfaces.

### Quote Asset Trade History

The `QuoteAssetGridTradeArchiveIcon` component displays trade history filtered by quote asset (e.g., USDT, BUSD). It allows users to:

1. View summary statistics (total profit, total buy/sell amount, trade count)
2. Filter by time period (day, week, month, all time)
3. Paginate through trade records
4. Delete individual or all trade records for the quote asset

Sources: [public/js/QuoteAssetGridTradeArchiveIcon.js:5-578]()

### Symbol Trade History

The `SymbolGridTradeArchiveIcon` component provides similar functionality but filtered by trading pair symbol (e.g., BTCUSDT). It allows users to:

1. View symbol-specific performance statistics
2. Filter by time period
3. Paginate through trade records
4. Delete individual or all trade records for the symbol

Sources: [public/js/SymbolGridTradeArchiveIcon.js:5-578]()

### Trade History Data Structure

The trade history data includes detailed information about each closed trade:

| Field | Description |
|-------|-------------|
| key | Unique identifier for the trade |
| symbol | Trading pair symbol (e.g., BTCUSDT) |
| profit | Profit amount in quote asset |
| profitPercentage | Profit as a percentage of investment |
| totalBuyQuoteQty | Total amount used to buy |
| totalSellQuoteQty | Total amount received from selling |
| buyGridTradeQuoteQty | Amount used to buy via grid trading |
| buyManualQuoteQty | Amount used to buy via manual trading |
| sellGridTradeQuoteQty | Amount received from selling via grid trading |
| sellManualQuoteQty | Amount received from selling via manual trading |
| stopLossQuoteQty | Amount received from stop-loss sales |
| archivedAt | Timestamp when the trade was closed |

Sources: [public/js/QuoteAssetGridTradeArchiveIcon.js:170-247](), [public/js/SymbolGridTradeArchiveIcon.js:171-248]()

## User Interaction Flow

The typical user flow for interacting with account and profit tracking features is:

```mermaid
flowchart TD
    Dashboard["Access Dashboard"] --> AccountView["View Account Information"]
    Dashboard --> ProfitView["View Profit/Loss Information"]
    
    ProfitView --> ToggleOpen["Toggle Open Trades Section"]
    ProfitView --> ToggleClosed["Toggle Closed Trades Section"]
    
    ToggleOpen --> ReviewOpen["Review Current P/L by Asset"]
    
    ToggleClosed --> SelectPeriod["Select Time Period"]
    SelectPeriod --> DayView["Day View"]
    SelectPeriod --> WeekView["Week View"]
    SelectPeriod --> MonthView["Month View"]
    SelectPeriod --> AllView["All Time View"]
    
    ToggleClosed --> ViewDetails["View Detailed History"]
    ViewDetails --> QuoteHistory["Quote Asset History"]
    ViewDetails --> SymbolHistory["Symbol History"]
    
    QuoteHistory --> FilterQHistory["Filter History by Period"]
    QuoteHistory --> ReviewQStats["Review Summary Statistics"]
    QuoteHistory --> PaginateQ["Navigate Pages"]
    QuoteHistory --> ManageQHistory["Delete History Records"]
    
    SymbolHistory --> FilterSHistory["Filter History by Period"]
    SymbolHistory --> ReviewSStats["Review Summary Statistics"]
    SymbolHistory --> PaginateS["Navigate Pages"]
    SymbolHistory --> ManageSHistory["Delete History Records"]
```

Sources: [public/js/ProfitLossWrapper.js:86-102](), [public/js/QuoteAssetGridTradeArchiveIcon.js:38-90](), [public/js/SymbolGridTradeArchiveIcon.js:38-90]()

## Technical Implementation Details

### Period Selection and Filtering

The period selection mechanism uses JavaScript's Intl API for localization and Moment.js for date manipulation:

```javascript
// When setting a new period
const newSelectedPeriodTZ = Intl.DateTimeFormat().resolvedOptions().timeZone;
const newSelectedPeriodLC = Intl.DateTimeFormat().resolvedOptions().locale;

// When applying a period filter
const momentLocale = moment().locale(
  Intl.DateTimeFormat().resolvedOptions().locale
);
switch (newPeriod) {
  case 'd':
    start = momentLocale.startOf('day').toISOString();
    end = momentLocale.endOf('day').toISOString();
    break;
  case 'w':
    start = momentLocale.startOf('week').toISOString();
    end = momentLocale.endOf('week').toISOString();
    break;
  // etc.
}
```

Sources: [public/js/ProfitLossWrapper.js:119-130](), [public/js/QuoteAssetGridTradeArchiveIcon.js:63-89](), [public/js/SymbolGridTradeArchiveIcon.js:63-89]()

### Backend Communication

The components communicate with the backend through several endpoints:

| Endpoint | Purpose |
|----------|---------|
| `/closed-trades-set-period` | Set the time period for filtering closed trades |
| `/grid-trade-archive-get` | Retrieve grid trade archive records |
| `/grid-trade-archive-delete` | Delete grid trade archive records |

Data is exchanged using JSON in POST requests with authentication tokens.

Sources: [public/js/ProfitLossWrapper.js:110-117](), [public/js/QuoteAssetGridTradeArchiveIcon.js:103-133](), [public/js/QuoteAssetGridTradeArchiveIcon.js:141-149]()

### Pagination Implementation

The trade history views implement client-side pagination for browsing through large sets of trade records:

1. Trade data is fetched in pages with customizable limits
2. Page navigation is implemented with a `Pagination` component
3. Logic for first/previous/next/last page navigation
4. Current page highlighting
5. Adaptive button display based on total page count

Sources: [public/js/QuoteAssetGridTradeArchiveIcon.js:252-311](), [public/js/SymbolGridTradeArchiveIcon.js:253-310]()

## Summary

The account and profit tracking system in the Binance Trading Bot provides comprehensive tools for monitoring trading performance. The system displays both current positions and historical performance, allowing for detailed analysis of trading results across different time periods and assets.

Key features include:
- Real-time estimated profit/loss for open trades
- Historical profit tracking for closed trades
- Detailed trade history with filtering and pagination
- Performance statistics aggregated by quote asset and trading pair symbol
- Trade history management (viewing and deletion)

These features help traders evaluate their trading strategies and make data-driven decisions for future trades, forming an essential part of the bot's overall functionality.

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/push.yml](.github/workflows/push.yml)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-cn.md](README.zh-cn.md)
- [app/helpers/logger.js](app/helpers/logger.js)
- [docker-compose.rpi.yml](docker-compose.rpi.yml)
- [docker-compose.server.yml](docker-compose.server.yml)
- [docker-compose.yml](docker-compose.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [tradingview/main.py](tradingview/main.py)
- [tradingview/requirements.txt](tradingview/requirements.txt)

</details>



This document describes the deployment options and operational aspects of the Binance Trading Bot. It covers how to deploy the bot in various environments, configure it correctly, and maintain it during operation. For information about the system architecture, see [Core Architecture](#3).

## 1. Deployment Overview

The Binance Trading Bot is designed to be deployed using Docker containers, making it portable across different environments. The system supports three main deployment scenarios:

1. **Development Environment** - For testing and development
2. **Production Server Environment** - For stable production deployment
3. **Raspberry Pi Environment** - Optimized for ARM-based devices

```mermaid
flowchart TB
    subgraph "Deployment Options"
        dev["Development Environment"]
        prod["Production Server Environment"]
        rpi["Raspberry Pi Environment"]
    end

    subgraph "Docker Components"
        botContainer["binance-bot Container"]
        tradingViewContainer["tradingview Container"]
        redisContainer["binance-redis Container"]
        mongoContainer["binance-mongo Container"]
        mongoExpressContainer["binance-mongo-express Container<br>(Development Only)"]
    end

    dev --> |"docker-compose.yml"| botContainer
    prod --> |"docker-compose.server.yml"| botContainer
    rpi --> |"docker-compose.rpi.yml"| botContainer

    botContainer --> redisContainer
    botContainer --> mongoContainer
    botContainer --> tradingViewContainer
    mongoContainer <--> mongoExpressContainer
```

Sources: [docker-compose.yml](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml), [docker-compose.server.yml](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.server.yml), [docker-compose.rpi.yml](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.rpi.yml)

## 2. System Components

The bot consists of several containerized components that work together:

| Component | Image | Purpose |
|-----------|-------|---------|
| binance-bot | chrisleekr/binance-trading-bot:latest | Main application (Node.js backend + React frontend) |
| tradingview | chrisleekr/binance-trading-bot:tradingview | TradingView technical analysis service (Python) |
| binance-redis | redis:6.2.4 | Cache for real-time data |
| binance-mongo | mongo:3.2.20-jessie (or apcheamitru/arm32v7-mongo:3.2.20 for RPi) | Persistent database storage |
| binance-mongo-express | mongo-express:0.54 (dev only) | MongoDB administration interface |

Sources: [docker-compose.yml:4-91](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml), [docker-compose.server.yml:4-62](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.server.yml), [docker-compose.rpi.yml:4-63](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.rpi.yml)

## 3. Deployment Options

### 3.1 Prerequisites

Before deploying the bot, ensure you have:

1. Docker and Docker Compose installed
2. Git installed (for pulling the source code)
3. Binance API keys (either test or live)
4. Minimum system requirements:
   - 1GB RAM
   - 10GB storage space
   - Internet connection

### 3.2 Development Deployment

The development deployment is suitable for testing and modifying the bot's source code.

1. Clone the repository:
   ```bash
   git clone https://github.com/chrisleekr/binance-trading-bot.git
   cd binance-trading-bot
   ```

2. Create environment configuration file:
   ```bash
   cp .env.dist .env
   ```

3. Edit `.env` file to add your API keys and other settings

4. Launch using docker-compose:
   ```bash
   docker-compose up -d
   ```

This configuration mounts source code volumes, enabling hot-reloading for development.

Sources: [README.md:301-303](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md), [docker-compose.yml:4-91](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml)

### 3.3 Production Server Deployment

For production deployment, use the pre-built Docker images from DockerHub:

1. Clone the repository:
   ```bash
   git clone https://github.com/chrisleekr/binance-trading-bot.git
   cd binance-trading-bot
   ```

2. Create environment configuration file:
   ```bash
   cp .env.dist .env
   ```

3. Edit `.env` file to add your API keys and other settings

4. Pull and launch the production containers:
   ```bash
   docker-compose -f docker-compose.server.yml pull
   docker-compose -f docker-compose.server.yml up -d
   ```

The production deployment doesn't mount code volumes and uses pre-built images for better stability.

Sources: [README.md:292-297](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md), [docker-compose.server.yml:4-62](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.server.yml)

### 3.4 Raspberry Pi Deployment

For Raspberry Pi (ARM architecture) deployment:

1. Clone the repository:
   ```bash
   git clone https://github.com/chrisleekr/binance-trading-bot.git
   cd binance-trading-bot
   ```

2. Create environment configuration file:
   ```bash
   cp .env.dist .env
   ```

3. Edit `.env` file to add your API keys and other settings

4. Launch using the Raspberry Pi specific docker-compose file:
   ```bash
   docker-compose -f docker-compose.rpi.yml pull
   docker-compose -f docker-compose.rpi.yml up -d
   ```

This configuration uses ARM-compatible MongoDB container (version 3.2.20) and compatible Redis version.

Sources: [docker-compose.rpi.yml:4-63](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.rpi.yml)

### 3.5 Stackfile Deployment (Portainer)

For deployment using Portainer:

1. In Portainer, create a new Stack
2. Copy content of `docker-stack.yml` or upload the file
3. Set environment variables for `binance-bot` service
4. Launch the stack

Sources: [README.md:320-328](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md)

## 4. Environment Configuration

### 4.1 Essential Environment Variables

The bot is configured through environment variables. The most important ones are:

| Environment Variable | Description | Example Value |
|----------------------|-------------|---------------|
| BINANCE_LIVE_API_KEY | Binance API key (live trading) | (from Binance) |
| BINANCE_LIVE_SECRET_KEY | Binance API secret (live trading) | (from Binance) |
| BINANCE_TEST_API_KEY | Binance test network API key | (from Binance test network) |
| BINANCE_TEST_SECRET_KEY | Binance test network API secret | (from Binance test network) |
| BINANCE_MODE | Trading mode (test or live) | test |
| BINANCE_LOG_LEVEL | Logging verbosity | INFO |
| BINANCE_AUTHENTICATION_ENABLED | Enable frontend password protection | true |
| BINANCE_AUTHENTICATION_PASSWORD | Frontend password | (your secure password) |

Sources: [README.md:282-296](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md), [docker-compose.yml:18-29](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml)

### 4.2 Advanced Configuration

Additional environment variables for advanced configuration:

| Environment Variable | Description | Example Value |
|----------------------|-------------|---------------|
| BINANCE_SLACK_ENABLED | Enable Slack notifications | true |
| BINANCE_SLACK_WEBHOOK_URL | Slack webhook URL | (from Slack) |
| BINANCE_SLACK_CHANNEL | Slack channel name | #binance |
| BINANCE_LOCAL_TUNNEL_ENABLED | Enable local tunnel for external access | true |
| BINANCE_LOCAL_TUNNEL_SUBDOMAIN | Local tunnel subdomain | binance |
| BINANCE_TRADINGVIEW_LOG_LEVEL | TradingView service log level | INFO |

Sources: [README.md:282-296](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md), [docker-compose.yml:18-29](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml), [docker-compose.yml:44-48](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml)

## 5. Continuous Integration and Deployment

The bot uses GitHub Actions for continuous integration and deployment of Docker images.

```mermaid
flowchart TD
    push["Code Push to GitHub"]
    test["Run Tests & Linting"]
    build["Build Docker Images"]
    docker["Push to Docker Hub"]
    deploy["Deploy to Environment"]

    push --> test
    test --> build
    build --> docker
    docker --> deploy

    subgraph "Docker Hub Images"
        mainImage["chrisleekr/binance-trading-bot:latest<br>Main Application"]
        tvImage["chrisleekr/binance-trading-bot:tradingview<br>TradingView Service"]
        devImage["chrisleekr/binance-trading-bot:development<br>Development Image"]
    end

    build --> mainImage
    build --> tvImage
    build --> devImage
```

Sources: [.github/workflows/push.yml:1-83](https://github.com/chrisleekr/binance-trading-bot/blob/master/.github/workflows/push.yml), [package.json:13-22](https://github.com/chrisleekr/binance-trading-bot/blob/master/package.json)

### 5.1 Docker Build Commands

The following scripts are available in `package.json` for building Docker images:

| Command | Description |
|---------|-------------|
| `npm run docker:build` | Build production Docker images |
| `npm run docker:build:dev` | Build development Docker images |
| `npm run docker:build:win` | Build Docker images on Windows |
| `npm run docker:buildx` | Build multi-platform Docker images |

Sources: [package.json:13-22](https://github.com/chrisleekr/binance-trading-bot/blob/master/package.json)

## 6. Operational Tasks

### 6.1 Accessing the Web Interface

After successful deployment, the web interface is accessible at:

- `http://[your-host]:8080` (default port)

If local tunnel is enabled, the application will generate a public URL, which will be sent to your configured Slack channel.

For security, use the authentication password configured in `BINANCE_AUTHENTICATION_PASSWORD`.

Sources: [README.md:322](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md), [docker-compose.yml:30-31](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml)

### 6.2 Logging

#### 6.2.1 Bot Logs

The bot logs are managed using Bunyan and configured by the `BINANCE_LOG_LEVEL` environment variable:

- `ERROR` - Only errors
- `WARN` - Warnings and errors
- `INFO` - Informational messages (default for production)
- `DEBUG` - Detailed information for debugging
- `TRACE` - Very verbose logging (default if not specified)

Logs are stored in MongoDB for persistence and displayed in the web interface.

```mermaid
flowchart LR
    subgraph "Logging System"
        logger["Logger (Bunyan)"]
        stdout["Standard Output"]
        mongodb["MongoDB (trailing-trade-logs)"]
        frontend["Web UI Logs View"]
    end

    appEvent["Application Event"] --> logger
    logger --> stdout
    logger --> mongodb
    mongodb --> frontend
```

Sources: [app/helpers/logger.js:50-65](https://github.com/chrisleekr/binance-trading-bot/blob/master/app/helpers/logger.js), [docker-compose.yml:32-35](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml)

#### 6.2.2 TradingView Service Logs

The TradingView service logs are configured using the `BINANCE_TRADINGVIEW_LOG_LEVEL` environment variable:

- `CRITICAL` - Critical errors only
- `ERROR` - Error messages
- `WARNING` - Warnings and errors
- `INFO` - Informational messages (default)
- `DEBUG` - Detailed debugging information

Sources: [tradingview/main.py:11-16](https://github.com/chrisleekr/binance-trading-bot/blob/master/tradingview/main.py), [docker-compose.yml:47](https://github.com/chrisleekr/binance-trading-bot/blob/master/docker-compose.yml)

### 6.3 Backup and Restore

For backup and restoration of the bot's configuration and data:

#### 6.3.1 Manual Database Backup

The bot stores its configuration in MongoDB. To back up:

1. Use the web interface's Backup/Restore feature (recommended)
2. Or manually extract data from MongoDB container:
   ```bash
   docker exec -it binance-mongo mongodump --out /data/db/backup
   docker cp binance-mongo:/data/db/backup ./backup
   ```

#### 6.3.2 Volume Backup

Docker volumes contain persistent data. Back them up with:

```bash
docker run --rm -v binance-trading-bot_mongo_data:/source:ro -v $(pwd):/backup alpine tar -czf /backup/mongo-data-backup.tar.gz -C /source .
docker run --rm -v binance-trading-bot_redis_data:/source:ro -v $(pwd):/backup alpine tar -czf /backup/redis-data-backup.tar.gz -C /source .
```

#### 6.3.3 Configuration Backup

Save your `.env` file and docker-compose configuration files to back up your environment settings.

Sources: [README.md:30](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md)

### 6.4 Upgrading the Bot

To upgrade the bot to a newer version:

1. Back up your configuration (see above)
2. Pull the latest code:
   ```bash
   git pull
   ```
3. Pull latest Docker images:
   ```bash
   docker-compose -f docker-compose.server.yml pull
   ```
4. Restart containers:
   ```bash
   docker-compose -f docker-compose.server.yml up -d
   ```

**Important**: Record the last buy price in a note before upgrading as it might get lost during the upgrade process.

Sources: [README.md:30](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md), [README.md:306-308](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md)

## 7. Troubleshooting

### 7.1 Common Issues

1. **Container fails to start**:
   - Check logs: `docker logs binance-bot`
   - Verify environment variables in `.env`
   - Ensure MongoDB and Redis are running

2. **Web interface inaccessible**:
   - Verify port mapping in docker-compose file
   - Check if container is running: `docker ps`
   - Ensure no firewall is blocking port 8080

3. **API connection errors**:
   - Verify Binance API keys are correct
   - Check network connectivity to Binance
   - Ensure correct `BINANCE_MODE` (test/live)

4. **TradingView service errors**:
   - Check TradingView container logs: `docker logs tradingview`
   - Verify connectivity between containers

For more detailed troubleshooting, refer to the project's Wiki Troubleshooting page.

### 7.2 Docker Container Management

Some useful Docker commands for managing the bot:

```bash
# View container logs
docker logs binance-bot
docker logs tradingview

# Restart containers
docker-compose -f docker-compose.server.yml restart

# Stop containers
docker-compose -f docker-compose.server.yml stop

# Remove containers (preserving data)
docker-compose -f docker-compose.server.yml down

# Completely remove containers and data (caution!)
docker-compose -f docker-compose.server.yml down -v
```

## 8. Security Considerations

To secure your bot deployment:

1. **Strong authentication password**: Change the default password using `BINANCE_AUTHENTICATION_PASSWORD`
2. **API key restrictions**: Apply IP and function restrictions to your Binance API keys
3. **Local tunnel security**: If using local tunnel, set a unique subdomain using `BINANCE_LOCAL_TUNNEL_SUBDOMAIN`
4. **Firewall configuration**: Restrict access to bot ports (8080, 8081, 8082)
5. **Regular updates**: Keep the bot updated to the latest version
6. **Secure host environment**: Ensure the host system is patched and secured

Sources: [README.md:299](https://github.com/chrisleekr/binance-trading-bot/blob/master/README.md)

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-cn.md](README.zh-cn.md)
- [app/helpers/logger.js](app/helpers/logger.js)
- [docker-compose.rpi.yml](docker-compose.rpi.yml)
- [docker-compose.server.yml](docker-compose.server.yml)
- [docker-compose.yml](docker-compose.yml)
- [tradingview/main.py](tradingview/main.py)

</details>



This document outlines how to deploy the Binance Trading Bot using Docker and Docker Compose. It covers deployment options for different environments, configuration requirements, and best practices for managing your bot deployment.

For information on backup and restore functionality, see [Backup and Restore](#7.3).

## Overview

The Binance Trading Bot supports deployment via Docker Compose with three different configuration options:

1. Development environment - For testing and development
2. Production environment - For live trading
3. Raspberry Pi environment - Optimized for ARM-based devices

Each environment uses a specific Docker Compose configuration file with appropriate container settings.

## Prerequisites

Before deploying the Binance Trading Bot, ensure you have:

1. Docker and Docker Compose installed on your system
2. Adequate system resources (at least 1GB RAM recommended)
3. A `.env` file with your configuration (based on `.env.dist`)
4. Binance API keys (test or live depending on your deployment)

## Container Architecture

Below is a diagram showing the container architecture of the Binance Trading Bot:

```mermaid
graph TD
    subgraph "Docker Containers"
        direction TB
        BinanceBot["binance-bot<br>Node.js Application"] 
        TradingView["tradingview<br>Python Service"]
        Redis["binance-redis<br>Cache"]
        MongoDB["binance-mongo<br>Database"]
        MongoExpress["binance-mongo-express<br>Admin Interface<br>(Development Only)"]
    end
    
    User["User"] --> |"Port 8080"| BinanceBot
    Developer["Developer"] --> |"Port 8081<br>(Dev Only)"| MongoExpress
    
    BinanceBot <--> |"Internal Network"| TradingView
    BinanceBot <--> |"Internal Network"| Redis
    BinanceBot <--> |"Internal Network"| MongoDB
    MongoExpress <--> |"Internal Network"| MongoDB
    
    BinanceBot --> |"External API Calls"| BinanceAPI["Binance Exchange API"]
```

Sources: [docker-compose.yml:1-101](), [docker-compose.server.yml:1-72](), [docker-compose.rpi.yml:1-74]()

## Deployment Options

The Binance Trading Bot provides three Docker Compose configurations for different deployment scenarios:

| Configuration File | Purpose | Target Environment | Image Source |
|-------------------|---------|-------------------|-------------|
| `docker-compose.yml` | Development/Testing | Developer workstation | Built from source |
| `docker-compose.server.yml` | Production/Live | Server | Pre-built images from DockerHub |
| `docker-compose.rpi.yml` | Production on Raspberry Pi | Raspberry Pi | ARM-compatible images |

### Services and Resource Requirements

| Service | Purpose | RAM Usage | Storage | Notes |
|---------|---------|-----------|---------|-------|
| binance-bot | Main application | ~200-500MB | Minimal | Varies based on number of coins monitored |
| tradingview | TradingView integration | ~100-200MB | Minimal | Python service for technical analysis |
| binance-redis | Caching | ~50-100MB | Varies | Stores volatile data |
| binance-mongo | Database | ~200-300MB | Grows over time | Stores configuration and trade history |
| binance-mongo-express | MongoDB admin UI | ~50MB | N/A | Development only |

Sources: [docker-compose.yml:4-91](), [docker-compose.server.yml:4-62](), [docker-compose.rpi.yml:4-63]()

## Deployment Process

Below is a diagram showing the deployment workflow:

```mermaid
flowchart TD
    Start["Start Deployment"] --> EnvFile["Create .env file"]
    EnvFile --> DecideEnv["Decide Environment"]
    
    DecideEnv --> |"Development"| DevEnv["Use docker-compose.yml"]
    DecideEnv --> |"Production"| ProdEnv["Use docker-compose.server.yml"]
    DecideEnv --> |"Raspberry Pi"| RPiEnv["Use docker-compose.rpi.yml"]
    
    DevEnv --> DevCmd["docker-compose up -d --build"]
    ProdEnv --> ProdPull["docker-compose -f docker-compose.server.yml pull"]
    ProdPull --> ProdCmd["docker-compose -f docker-compose.server.yml up -d"]
    RPiEnv --> RPiPull["docker-compose -f docker-compose.rpi.yml pull"]
    RPiPull --> RPiCmd["docker-compose -f docker-compose.rpi.yml up -d"]
    
    DevCmd --> Verify["Verify Deployment"]
    ProdCmd --> Verify
    RPiCmd --> Verify
    
    Verify --> |"Success"| Access["Access at http://host:8080"]
    Verify --> |"Failure"| Logs["Check Container Logs"]
    Logs --> Troubleshoot["Troubleshoot Issues"]
```

Sources: [README.md:279-305]()

### Step 1: Environment Configuration

Create a `.env` file in the root directory based on the provided `.env.dist` template. This file contains all necessary configurations for the bot:

```
BINANCE_LIVE_API_KEY=your_binance_live_api_key
BINANCE_LIVE_SECRET_KEY=your_binance_live_secret_key
BINANCE_TEST_API_KEY=your_binance_test_api_key
BINANCE_TEST_SECRET_KEY=your_binance_test_secret_key
BINANCE_SLACK_ENABLED=true
BINANCE_SLACK_WEBHOOK_URL=your_slack_webhook_url
BINANCE_SLACK_CHANNEL="#binance"
BINANCE_SLACK_USERNAME=BinanceBot
BINANCE_LOCAL_TUNNEL_ENABLED=true
BINANCE_LOCAL_TUNNEL_SUBDOMAIN=your_subdomain
BINANCE_AUTHENTICATION_ENABLED=true
BINANCE_AUTHENTICATION_PASSWORD=your_secure_password
BINANCE_LOG_LEVEL=INFO
```

Important: Always change the authentication password from the default to ensure security.

Sources: [README.md:280-296]()

### Step 2: Development Deployment

For development and testing, use the default Docker Compose file:

```bash
# Build and start containers
docker-compose up -d --build

# View logs
docker-compose logs -f
```

This configuration:
- Builds the application from source code
- Mounts local directories for real-time development
- Includes MongoDB Express for database administration
- Sets the bot to test mode by default

Sources: [README.md:302-303](), [docker-compose.yml:4-91]()

### Step 3: Production Deployment

For production environments, use the server configuration:

```bash
# Get latest source code
git pull

# Pull the latest Docker images
docker-compose -f docker-compose.server.yml pull

# Start the containers
docker-compose -f docker-compose.server.yml up -d
```

This configuration:
- Uses pre-built images from DockerHub
- Sets the bot to live mode by default
- Optimizes for production use

Sources: [README.md:292-314](), [docker-compose.server.yml:4-62]()

### Step 4: Raspberry Pi Deployment

For deployment on Raspberry Pi devices, use the Raspberry Pi configuration:

```bash
# Get latest source code
git pull

# Pull the latest Docker images
docker-compose -f docker-compose.rpi.yml pull

# Start the containers
docker-compose -f docker-compose.rpi.yml up -d
```

This configuration:
- Uses ARM-compatible images
- Includes special MongoDB image for 32-bit ARM
- Has specific Redis version compatibility notes

Sources: [README.md:292-314](), [docker-compose.rpi.yml:4-63]()

## Environment Variables

You can customize the behavior of the containers using environment variables in the Docker Compose files or the `.env` file:

| Variable | Description | Default | Used In |
|----------|-------------|---------|---------|
| BINANCE_MODE | Trading mode (test/live) | test (development), live (production) | binance-bot |
| BINANCE_LOG_LEVEL | Logging level | DEBUG (development), INFO (production) | binance-bot, tradingview |
| BINANCE_REDIS_HOST | Redis hostname | binance-redis | binance-bot |
| BINANCE_REDIS_PORT | Redis port | 6379 | binance-bot |
| BINANCE_REDIS_PASSWORD | Redis password | secretp422 | binance-bot |
| BINANCE_TRADINGVIEW_HOST | TradingView service hostname | tradingview | binance-bot |
| BINANCE_TRADINGVIEW_PORT | TradingView service port | 8082 | binance-bot, tradingview |

Sources: [docker-compose.yml:21-29](), [docker-compose.server.yml:12-18](), [docker-compose.rpi.yml:12-18](), [app/helpers/logger.js:50-64](), [tradingview/main.py:11-16]()

## Volume Management

The Docker Compose configurations include persistent volumes for data storage:

```mermaid
graph TD
    subgraph "Docker Volumes"
        RedisData["redis_data<br>Redis Cache Data"]
        MongoData["mongo_data<br>MongoDB Database"]
    end
    
    subgraph "Local Directories"
        Config["./config<br>Configuration Files"]
        App["./app<br>Application Code"]
        Public["./public<br>Frontend Assets"]
        Migrations["./migrations<br>Database Migrations"]
        Scripts["./scripts<br>Utility Scripts"]
        RedisConf["./redis/redis.conf<br>Redis Configuration"]
    end
    
    subgraph "Containers"
        BinanceBot["binance-bot"]
        Redis["binance-redis"]
        MongoDB["binance-mongo"]
    end
    
    BinanceBot --- Config
    BinanceBot --- App
    BinanceBot --- Public
    BinanceBot --- Migrations
    BinanceBot --- Scripts
    
    Redis --- RedisData
    Redis --- RedisConf
    
    MongoDB --- MongoData
```

Sources: [docker-compose.yml:12-17](), [docker-compose.yml:66-100](), [docker-compose.server.yml:48-71](), [docker-compose.rpi.yml:49-73]()

## Network Configuration

All containers are connected via a Docker internal network bridge:

| Network Name | Driver | Purpose |
|--------------|--------|---------|
| internal | bridge | Container communication |

The following ports are exposed to the host:

| Container | Port Mapping | Purpose |
|-----------|--------------|---------|
| binance-bot | 8080:80 | Web UI access |
| tradingview | 8082:8082 | TradingView service (dev only) |
| binance-mongo-express | 8081:8081 | MongoDB admin (dev only) |
| binance-redis | 6379:6379 | Redis (dev only) |

Sources: [docker-compose.yml:92-96](), [docker-compose.server.yml:63-67](), [docker-compose.rpi.yml:65-69]()

## Verifying Deployment

After deploying the bot, verify the installation:

1. Access the web interface at `http://your-host:8080`
2. Log in with your configured authentication password
3. Check that all services are running with `docker-compose ps`
4. Verify logs with `docker-compose logs -f`

## Troubleshooting

If you encounter issues with your deployment:

1. Check container status: `docker-compose ps`
2. Examine container logs: `docker-compose logs -f [service-name]`
3. Verify network connectivity between containers
4. Ensure volumes are properly mounted
5. Check system resources (memory, disk space)

Common issues:
- Authentication errors with Binance API
- Insufficient system resources
- Network connectivity problems
- MongoDB or Redis data corruption

For more detailed troubleshooting information, refer to the [Troubleshooting](#8) wiki page.

## Maintenance Operations

### Updating the Bot

To update to the latest version:

```bash
# Pull latest code
git pull

# For production environments
docker-compose -f docker-compose.server.yml pull
docker-compose -f docker-compose.server.yml up -d

# For development environments
docker-compose up -d --build
```

### Backing Up Data

The primary data to back up is in the MongoDB volume. For backup procedures, see [Backup and Restore](#7.3).

### Monitoring Logs

Monitor container logs to track the application:

```bash
# All container logs
docker-compose logs -f

# Specific container logs (e.g., binance-bot)
docker-compose logs -f binance-bot
```

The logging level can be controlled via the `BINANCE_LOG_LEVEL` environment variable.

Sources: [app/helpers/logger.js:50-64]()

## Conclusion

Docker deployment provides a consistent and reproducible way to run the Binance Trading Bot across different environments. By selecting the appropriate Docker Compose configuration file for your target environment, you can quickly deploy and manage the bot with minimal setup overhead.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bump-versions.yml](.github/workflows/bump-versions.yml)
- [.github/workflows/push.yml](.github/workflows/push.yml)
- [.github/workflows/release-and-docker.yml](.github/workflows/release-and-docker.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [.vscode/settings.json](.vscode/settings.json)
- [app/__tests__/server-frontend.test.js](app/__tests__/server-frontend.test.js)
- [app/frontend/local-tunnel/__tests__/configure.test.js](app/frontend/local-tunnel/__tests__/configure.test.js)
- [app/frontend/local-tunnel/configure.js](app/frontend/local-tunnel/configure.js)
- [app/server-frontend.js](app/server-frontend.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [tradingview/requirements.txt](tradingview/requirements.txt)

</details>



This document describes the continuous integration and continuous deployment (CI/CD) pipeline used in the Binance Trading Bot project. The pipeline automates the testing, building, and deployment processes, ensuring consistent and reliable releases.

## Overview

The Binance Trading Bot project uses a comprehensive CI/CD pipeline built on both GitHub Actions and GitLab CI. This dual-platform approach provides redundancy and leverages features from both systems to automate testing, build Docker images for multiple architectures, and deploy to Docker Hub.

```mermaid
flowchart TD
    subgraph "Code Changes"
        PR["Pull Request"]
        Push["Git Push"]
        Manual["Manual Trigger"]
    end

    subgraph "CI/CD Systems"
        GHA["GitHub Actions"]
        GLCI["GitLab CI"]
    end

    subgraph "Testing"
        Lint["Linting"]
        UnitTest["Unit Tests"]
        Coverage["Code Coverage"]
    end

    subgraph "Build Stages"
        DevBuild["Development Build"]
        ProdBuild["Production Build"]
    end

    subgraph "Artifacts"
        DevImage["Dev Docker Images"]
        ProdImage["Production Docker Images"]
        TVImage["TradingView Docker Images"]
    end

    subgraph "Deployment"
        DockerHub["Docker Hub Repository"]
    end

    PR --> GHA
    Push --> GHA
    Push --> GLCI
    Manual --> GHA

    GHA --> Lint
    GHA --> UnitTest
    GHA --> Coverage
    GLCI --> Lint
    GLCI --> UnitTest

    Lint --> DevBuild
    UnitTest --> DevBuild
    UnitTest --> ProdBuild

    DevBuild --> DevImage
    ProdBuild --> ProdImage
    DevBuild --> TVImage
    ProdBuild --> TVImage

    DevImage --> DockerHub
    ProdImage --> DockerHub
    TVImage --> DockerHub
```

Sources: [.github/workflows/push.yml](), [.github/workflows/release-and-docker.yml](), [.gitlab-ci.yml]()

## CI/CD Systems

The project uses two CI/CD systems that work in parallel:

1. **GitHub Actions** - Handles testing, version bumping, and Docker image building for both the main bot and TradingView integration.
2. **GitLab CI** - Provides redundancy for testing and building Docker images.

### GitHub Actions Workflows

The project uses three main GitHub Actions workflows:

1. **Push Workflow** - Triggered on every push and handles testing and development builds
2. **Release and Docker Workflow** - Builds and publishes production Docker images
3. **Bump Versions Workflow** - Handles version increments and triggers releases

```mermaid
stateDiagram-v2
    [*] --> Push
    
    state Push {
        [*] --> LintAndTest
        LintAndTest --> DockerImages : master branch only
        DockerImages --> DockerHub 
    }
    
    state "Release & Docker" {
        [*] --> CreateRelease
        [*] --> BuildDockerImages
        BuildDockerImages --> PushToDockerHub
    }
    
    state "Bump Versions" {
        [*] --> BumpVersion
        BumpVersion --> TriggerRelease
        TriggerRelease --> "Release & Docker"
    }
```

Sources: [.github/workflows/push.yml](), [.github/workflows/release-and-docker.yml](), [.github/workflows/bump-versions.yml]()

### GitLab CI/CD Pipeline

The GitLab CI/CD pipeline consists of three stages:

1. **Testing** - Runs linting and unit tests
2. **Build Development** - Builds development Docker images
3. **Build Production** - Builds production Docker images

```mermaid
flowchart TD
    subgraph "GitLab CI/CD Pipeline"
        Test["Stage: Testing\nNode.js 14\nLint & Tests"]
        
        subgraph "Development Builds"
            DevBuild["Build development\nDocker image"]
            TVDevBuild["Build TradingView\ndevelopment image"]
        end
        
        subgraph "Production Builds"
            ProdBuild["Build production\nDocker image"]
            TVProdBuild["Build TradingView\nproduction image"]
        end
    end
    
    Test --> DevBuild
    Test --> TVDevBuild
    Test --> ProdBuild
    Test --> TVProdBuild
    
    DevBuild --> CI_Registry["GitLab Container Registry"]
    TVDevBuild --> CI_Registry
    ProdBuild --> CI_Registry
    TVProdBuild --> CI_Registry
```

Sources: [.gitlab-ci.yml]()

## Docker Image Building Process

The CI/CD pipeline builds several Docker images:

1. **Main Bot Images**
   - Development image - Tagged as `development`
   - Production image - Tagged as `latest` and with version number

2. **TradingView Images**
   - Development image - Tagged as `tradingview-development`
   - Production image - Tagged as `tradingview` and with version number

All images are built for multiple platforms:
- linux/amd64
- linux/arm/v7
- linux/arm64

This ensures the bot can run on various hardware, including Raspberry Pi devices.

```mermaid
flowchart TD
    subgraph "Source Code"
        BotCode["Bot Source Code"]
        TVCode["TradingView Source Code"]
        Version["package.json version"]
        GitHash["Git commit hash"]
    end
    
    subgraph "Build Context"
        Docker["Docker buildx"]
        BuildArgs["Build Arguments\nPACKAGE_VERSION\nGIT_HASH\nNODE_ENV"]
    end
    
    subgraph "Target Architectures"
        AMD64["linux/amd64"]
        ARMv7["linux/arm/v7"]
        ARM64["linux/arm64"]
    end
    
    subgraph "Docker Images"
        DevImage["Development Image\nchrisleekr/binance-trading-bot:development"]
        ProdImage["Production Image\nchrisleekr/binance-trading-bot:latest\nchrisleekr/binance-trading-bot:{version}"]
        TVDevImage["TV Development Image\nchrisleekr/binance-trading-bot:tradingview-development"]
        TVProdImage["TV Production Image\nchrisleekr/binance-trading-bot:tradingview\nchrisleekr/binance-trading-bot:tradingview-{version}"]
    end
    
    BotCode --> Docker
    TVCode --> Docker
    Version --> BuildArgs
    GitHash --> BuildArgs
    BuildArgs --> Docker
    
    Docker --> AMD64
    Docker --> ARMv7
    Docker --> ARM64
    
    AMD64 --> DevImage
    ARMv7 --> DevImage
    ARM64 --> DevImage
    
    AMD64 --> ProdImage
    ARMv7 --> ProdImage
    ARM64 --> ProdImage
    
    AMD64 --> TVDevImage
    ARMv7 --> TVDevImage
    ARM64 --> TVDevImage
    
    AMD64 --> TVProdImage
    ARMv7 --> TVProdImage
    ARM64 --> TVProdImage
```

Sources: [.github/workflows/push.yml:58-83](), [.github/workflows/release-and-docker.yml:54-80](), [.gitlab-ci.yml:46-122]()

## Build Trigger and Workflow

The CI/CD pipeline can be triggered in several ways:

| Trigger Type | Description | GitHub Actions | GitLab CI |
|--------------|-------------|----------------|-----------|
| Push | Code pushed to repository | ✅ | ✅ |
| Manual | Manually triggered workflows | ✅ | ❌ |
| Repository Dispatch | Event dispatched from another workflow | ✅ | ❌ |
| Branch Filter | Only specific branches | `master` for Docker images | `master` and `development` for production builds |

Sources: [.github/workflows/push.yml:3-7](), [.github/workflows/release-and-docker.yml:3-6](), [.gitlab-ci.yml:34-36](), [.gitlab-ci.yml:87-89]()

## Image Versioning Strategy

The bot uses semantic versioning with automated version bumping:

1. **Version Bumping** - The `bump-versions.yml` workflow increments the patch version automatically
2. **Version Extraction** - The version is extracted from `package.json` during build
3. **Image Tagging** - Production images are tagged with both `latest` and the specific version

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Actions
    participant Docker as Docker Hub
    
    Dev->>GH: Trigger bump-versions workflow
    GH->>GH: Extract current version from package.json
    GH->>GH: Increment patch version (0.0.x)
    GH->>GH: Commit new version to repository
    GH->>GH: Create Git tag for version
    GH->>GH: Dispatch "Release & Docker" event
    GH->>GH: Build Docker images
    GH->>Docker: Push images with version tag
    GH->>Docker: Push images with "latest" tag
```

Sources: [.github/workflows/bump-versions.yml](), [.github/workflows/release-and-docker.yml:48-51]()

## NPM Scripts for Docker Building

The project includes several NPM scripts for building Docker images, which are used both for development and by the CI/CD pipeline:

| Script | Description |
|--------|-------------|
| `docker:build` | Build both bot and TradingView production images |
| `docker:build:dev` | Build both bot and TradingView development images |
| `docker:build:bot:prod` | Build only the bot production image |
| `docker:build:tradingview:prod` | Build only the TradingView production image |
| `docker:build:bot:dev` | Build only the bot development image |
| `docker:build:tradingview:dev` | Build only the TradingView development image |
| `docker:buildx` | Build multi-platform images using Docker buildx |

Sources: [package.json:13-22]()

## Build Arguments and Environment Variables

The CI/CD pipeline uses several build arguments to configure the Docker builds:

| Build Argument | Description | Source |
|----------------|-------------|--------|
| `PACKAGE_VERSION` | Version extracted from package.json | `grep -m1 version package.json \| cut -c 15- \| rev \| cut -c 3- \| rev` |
| `GIT_HASH` | Short hash of the Git commit | `git rev-parse --short HEAD` |
| `NODE_ENV` | Environment (production/development) | Hardcoded in workflow file |

Sources: [.github/workflows/push.yml:53-56](), [.github/workflows/release-and-docker.yml:48-51](), [.gitlab-ci.yml:44-46]()

## CI/CD Infrastructure Requirements

The CI/CD pipeline has specific infrastructure requirements:

1. **GitHub Actions**
   - Runs on Ubuntu latest
   - Uses Docker Setup QEMU and Docker Setup Buildx for multi-platform builds
   - Requires Docker Hub credentials as secrets

2. **GitLab CI/CD**
   - Uses Docker-in-Docker (DinD) for building
   - Uses Docker Buildx for multi-platform builds
   - Stores images in GitLab Container Registry

Sources: [.github/workflows/push.yml:13-14](), [.github/workflows/push.yml:39-44](), [.gitlab-ci.yml:24-34]()

## Code Coverage and Quality

The GitHub Actions workflow includes a step to upload test coverage to Codecov:

```mermaid
flowchart TD
    subgraph "Test Process"
        Lint["npm run lint"]
        Test["npm run test"]
        Coverage["Code Coverage Report"]
    end
    
    subgraph "Codecov Integration"
        Upload["Upload to Codecov"]
        Badge["Coverage Badge"]
        Report["Coverage Reports"]
    end
    
    Lint --> Test
    Test --> Coverage
    Coverage --> Upload
    Upload --> Badge
    Upload --> Report
```

Sources: [.github/workflows/push.yml:25-26]()

## Related Pages

For information about Docker deployment configurations, see [Docker Deployment](#7.1).
For information about backups and data persistence, see [Backup and Restore](#7.3).

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-cn.md](README.zh-cn.md)

</details>



This page provides solutions to common issues you might encounter when using the Binance Trading Bot, as well as answers to frequently asked questions. For information about setting up the bot, see [Installation and Setup](#2), and for architecture details, see [Core Architecture](#3).

## Common Troubleshooting Steps

When facing issues with the Binance Trading Bot, follow these basic troubleshooting steps:

1. **Check logs**: Most issues can be diagnosed through logs
2. **Verify configuration**: Ensure your environment variables and settings are correct
3. **Restart the bot**: Many issues can be resolved with a restart
4. **Check Binance status**: Verify that Binance API services are operational

### Log Locations and Access

```mermaid
flowchart TD
    A["Issue Detected"] --> B["Check Logs"]
    B --> C["Docker Logs"]
    B --> D["Application Logs"]
    B --> E["MongoDB Logs"]
    
    C --> F["docker logs binance-bot"]
    D --> G["Via Web UI: Status tab"]
    E --> H["docker logs binance-mongo"]
    
    F --> I["Analyze Error Messages"]
    G --> I
    H --> I
    
    I --> J["Identify Issue Type"]
    J --> K["API Error"]
    J --> L["Configuration Error"]
    J --> M["System Error"]
    J --> N["Trading Logic Error"]
```

Sources: README.md

## Common Installation Issues

### Docker Issues

| Issue | Solution |
|-------|----------|
| Docker containers fail to start | Check if ports are already in use. Run `docker-compose down` then `docker-compose up -d` |
| Cannot connect to MongoDB | Ensure MongoDB container is running with `docker ps`. If not, check MongoDB logs |
| Redis connection issues | Verify Redis container is running and accessible from the bot container |
| Docker permission issues | Run Docker commands with sudo or add your user to the Docker group |

### Environment Configuration Issues

| Issue | Solution |
|-------|----------|
| Bot not starting due to missing environment variables | Ensure you've created `.env` file based on `.env.dist` with all required variables |
| Authentication failing | Verify `BINANCE_AUTHENTICATION_PASSWORD` is set correctly |
| Cannot connect to Binance API | Check that `BINANCE_LIVE_API_KEY` and `BINANCE_LIVE_SECRET_KEY` are valid |
| Local tunnel not working | Ensure `BINANCE_LOCAL_TUNNEL_ENABLED` is set to `true` and `BINANCE_LOCAL_TUNNEL_SUBDOMAIN` is unique |

Sources: README.md:273-296

## API Connectivity Issues

### Binance API Connection Diagram

```mermaid
sequenceDiagram
    participant User
    participant Bot as "Binance Trading Bot"
    participant API as "Binance API"
    
    User->>Bot: Configure API keys
    Bot->>API: Authenticate
    
    alt API Keys Invalid
        API->>Bot: Authentication Failed
        Bot->>User: Display API Error
    else API Keys Valid but Wrong Permissions
        API->>Bot: Missing Required Permissions
        Bot->>User: Display Permission Error
    else Network Issue
        Bot--xAPI: Connection Failed
        Bot->>User: Display Network Error
    else Success
        API->>Bot: Authentication Successful
        Bot->>User: Display Active Status
    end
```

### Binance API Issues

| Issue | Solution |
|-------|----------|
| "Invalid API Key" error | Regenerate API keys on Binance and update in bot configuration |
| "API request weight too high" | Bot is making too many requests. Check if you're monitoring too many coins |
| "Timestamp for this request is outside of the recvWindow" | Ensure your server's time is correctly synchronized with NTP |
| API operation not permitted | Ensure your API keys have trading permissions enabled on Binance |

### TradingView Integration Issues

| Issue | Solution |
|-------|----------|
| TradingView indicators not working | Verify TradingView container is running and accessible |
| Indicators showing incorrect data | Check that TradingView configuration matches your strategy requirements |
| No data from TradingView | Ensure the bot can reach the TradingView service container |

Sources: README.md:257

## Trading and Order Issues

### Trading Logic Flow

```mermaid
flowchart TD
    Start["Bot Startup"] --> MonitorPrice["Monitor Price"]
    MonitorPrice --> DetectSignal["Detect Buy/Sell Signal"]
    DetectSignal --> Decision{"Decision"}
    
    Decision -->|"Buy Signal"| CheckBuyConditions["Check Buy Conditions"]
    Decision -->|"Sell Signal"| CheckSellConditions["Check Sell Conditions"]
    Decision -->|"No Signal"| MonitorPrice
    
    CheckBuyConditions --> BuyConditionsMet{"Conditions Met?"}
    BuyConditionsMet -->|"Yes"| PlaceBuyOrder["Place Buy Order"]
    BuyConditionsMet -->|"No"| BuyFailurePoint["Buy Failure Point"] 
    
    CheckSellConditions --> SellConditionsMet{"Conditions Met?"}
    SellConditionsMet -->|"Yes"| PlaceSellOrder["Place Sell Order"]
    SellConditionsMet -->|"No"| SellFailurePoint["Sell Failure Point"]
    
    PlaceBuyOrder --> MonitorOrder["Monitor Order"]
    PlaceSellOrder --> MonitorOrder
    
    MonitorOrder --> OrderComplete{"Order Complete?"}
    OrderComplete -->|"Yes"| UpdateState["Update State"]
    OrderComplete -->|"No"| OrderFailurePoint["Order Failure Point"]
    
    UpdateState --> MonitorPrice
    
    BuyFailurePoint --> DebugBuy["Debug:\n- Check Balance\n- Check Min Notional\n- Check Order Limits\n- Check ATH Restriction"]
    SellFailurePoint --> DebugSell["Debug:\n- Check Last Buy Price\n- Check Quantity Available\n- Check Min Notional"]
    OrderFailurePoint --> DebugOrder["Debug:\n- Check Binance API Status\n- Check Order Status\n- Check Exchange Rules"]
```

### Bot Not Buying

| Issue | Possible Causes | Solution |
|-------|----------------|----------|
| Bot not placing buy orders | No balance | Ensure you have sufficient USDT/BUSD |
| | Restrictions active | Check if ATH restriction is preventing buying |
| | Price not reaching trigger | Verify your buy configuration is realistic |
| | Minimum order not met | Make sure trigger amount exceeds Binance minimum order size |

### Bot Not Selling

| Issue | Possible Causes | Solution |
|-------|----------------|----------|
| Bot not placing sell orders | No last buy price | Bot needs a recorded buy price to sell |
| | Trigger not reached | Price hasn't reached sell trigger percentage |
| | Balance too small | Value less than minimum notional value |
| | Last buy price removed | Check last buy price removal threshold |

Sources: README.md:148-197

## Database and Cache Issues

```mermaid
flowchart LR
    A["Bot"] --"Stores/Retrieves"--> B["MongoDB"]
    A --"Caches"--> C["Redis"]
    
    subgraph "MongoDB Data"
        B --> B1["Configuration"]
        B --> B2["Last Buy Prices"]
        B --> B3["Trading History"]
        B --> B4["Symbol Info"]
    end
    
    subgraph "Redis Cache"
        C --> C1["Symbol Stats"]
        C --> C2["Account Info"]
        C --> C3["Open Orders"]
        C --> C4["Latest Prices"]
    end
    
    D["Data Issues"] --> D1["MongoDB Connection Failed"]
    D --> D2["Redis Connection Failed"]
    D --> D3["Data Inconsistency"]
    D --> D4["Cache Missing"]
    
    D1 --> S1["Check MongoDB Container"]
    D2 --> S2["Check Redis Container"]
    D3 --> S3["Check Data Integrity"]
    D4 --> S4["Clear & Rebuild Cache"]
```

| Issue | Solution |
|-------|----------|
| MongoDB connection failed | Check if MongoDB container is running. Restart with `docker-compose restart binance-mongo` |
| Data not persisting | Check MongoDB volume mapping in docker-compose.yml |
| Last buy price lost | Last buy prices may be lost on updates. Record them before updating |
| Cache inconsistency | Restart Redis with `docker-compose restart binance-redis` or clear cache via UI |

Sources: README.md:30, README.md:46-47

## User Interface Issues

| Issue | Solution |
|-------|----------|
| Cannot access frontend | Ensure the bot container is running. Check if correct port (8080) is exposed |
| Authentication fails | Verify `BINANCE_AUTHENTICATION_PASSWORD` in your `.env` file |
| UI shows no data | Check WebSocket connection. May require clearing browser cache |
| Local tunnel not working | Verify `BINANCE_LOCAL_TUNNEL_ENABLED` and `BINANCE_LOCAL_TUNNEL_SUBDOMAIN` settings |

Sources: README.md:281-285, README.md:298-299

## Frequently Asked Questions

### General Questions

**Q: Is the bot guaranteed to make profit?**  
A: No, the bot cannot guarantee profits. Cryptocurrency trading involves significant risk, and you should only trade with funds you can afford to lose.

**Q: Can I run the bot on my Raspberry Pi?**  
A: Yes, the bot is tested and working on Raspberry Pi 4 32bit. The bot uses MongoDB 3.2.20 specifically for Raspberry Pi 32bit compatibility.

**Q: How does the trailing buy/sell strategy work?**  
A: The bot places stop-loss-limit orders that follow price movements. For buying, it follows price downward to buy at lower prices. For selling, it follows price upward to sell at higher prices. See [Trading Strategies](#4) for details.

**Q: How many coins can I monitor simultaneously?**  
A: You can monitor multiple coins, but there's a practical limit based on your server resources and Binance API rate limits. Monitoring too many coins may cause rate limit issues.

Sources: README.md:24-26, README.md:48

### Configuration Questions

**Q: What are the most important configuration settings?**  
A: The most important settings are:
- API keys (for Binance access)
- Buy/Sell Grid configurations (for trading strategy)
- Authentication password (for frontend security)
- Stop-loss configuration (for risk management)

**Q: How do I configure the grid trading strategy?**  
A: Grid trading is configured in the bot settings. You set multiple grid levels with different trigger percentages, stop/limit percentages, and purchase amounts. See [Grid Trading Implementation](#4.1) for details.

**Q: What does the "ATH restriction" setting do?**  
A: ATH (All-Time High) restriction prevents the bot from buying when the current price is close to the all-time high price, reducing the risk of buying at peak prices.

**Q: How do I backup my configuration?**  
A: You can use the Backup/Restore function in the Settings menu of the UI. Alternatively, you should back up your MongoDB data. See [Backup and Restore](#7.3) for details.

Sources: README.md:273-296

### Trading Questions

**Q: Why is the bot not buying?**  
A: The bot may not buy because:
1. Price hasn't dropped to your configured trigger point
2. ATH restriction is preventing buying
3. Insufficient balance
4. Minimum notional value requirements not met

**Q: Why is the bot not selling?**  
A: The bot may not sell because:
1. It doesn't have a record of the last buy price
2. The current price hasn't reached your sell trigger point
3. Your coin balance is too small to meet minimum order requirements

**Q: What happens if Binance goes down?**  
A: The bot will continue trying to operate, but operations will fail. When Binance is back online, the bot should resume normal operation without requiring restart.

**Q: How do I manually trade?**  
A: You can use the Manual Trade feature in the UI to place buy or sell orders directly.

Sources: README.md:135-146, README.md:250

### Troubleshooting Questions

**Q: Where do I find logs to troubleshoot issues?**  
A: You can view logs via:
1. Docker: `docker logs binance-bot`
2. UI: Check the Status tab or Symbol logs
3. MongoDB logs: `docker logs binance-mongo`

**Q: The bot stops working after some time. How do I fix this?**  
A: This could be due to:
1. Rate limiting from Binance API
2. Memory issues on your server
3. Network connectivity problems

Try reducing the number of monitored coins or increasing server resources. Restart the bot with `docker-compose restart`.

**Q: I've updated the bot and lost my configuration. What now?**  
A: Always back up your configuration before updates. If you didn't, you'll need to reconfigure the bot. For future updates, use the backup feature or note your settings, especially last buy prices.

**Q: Why am I getting "API request weight too high" errors?**  
A: Binance limits API requests. Try:
1. Reducing the number of monitored coins
2. Increasing the scan interval in advanced settings
3. Using a different API key

Sources: README.md:325-326, README.md:30

## Advanced Troubleshooting

### Log Analysis

When diagnosing complex issues, examine the logs for specific error patterns:

| Error Pattern | Meaning | Solution |
|--------------|---------|----------|
| `Error: API Key restriction` | Your API key doesn't have required permissions | Update API key permissions on Binance |
| `Error: Error: Invalid API-key, IP, or permissions for action` | API key issue or IP restriction | Check API key permissions and IP whitelist |
| `Error: Account has insufficient balance for requested action` | Not enough funds | Add funds to your Binance account |
| `Network error` | Connectivity issue | Check your internet connection and Binance API status |
| `Error: MIN_NOTIONAL` | Order too small | Increase the purchase amount in grid settings |

### Component Verification

```mermaid
flowchart TD
    Start["Start Troubleshooting"] --> CheckDocker["Check Docker Status"]
    CheckDocker --> AllContainersRunning{"All Containers\nRunning?"}
    
    AllContainersRunning -->|"No"| RestartContainers["Restart Failed Containers"]
    AllContainersRunning -->|"Yes"| CheckLogs["Check Application Logs"]
    
    RestartContainers --> CheckLogs
    
    CheckLogs --> IdentifyIssue{"Identify Issue Type"}
    
    IdentifyIssue -->|"API Issue"| CheckAPIKeys["Check API Keys"]
    IdentifyIssue -->|"Database Issue"| CheckDatabase["Verify MongoDB/Redis"]
    IdentifyIssue -->|"Network Issue"| CheckNetwork["Check Network Connectivity"]
    IdentifyIssue -->|"Configuration Issue"| CheckConfig["Review Configuration"]
    
    CheckAPIKeys --> FixedAPI{"Issue Fixed?"}
    CheckDatabase --> FixedDB{"Issue Fixed?"}
    CheckNetwork --> FixedNetwork{"Issue Fixed?"}
    CheckConfig --> FixedConfig{"Issue Fixed?"}
    
    FixedAPI -->|"No"| EscalateIssue["Escalate: Create GitHub Issue"]
    FixedDB -->|"No"| EscalateIssue
    FixedNetwork -->|"No"| EscalateIssue
    FixedConfig -->|"No"| EscalateIssue
    
    FixedAPI -->|"Yes"| IssueResolved["Issue Resolved"]
    FixedDB -->|"Yes"| IssueResolved
    FixedNetwork -->|"Yes"| IssueResolved
    FixedConfig -->|"Yes"| IssueResolved
```

### Contacting Support

If you've tried all troubleshooting steps and still facing issues:

1. Check the [GitHub Issues](https://github.com/chrisleekr/binance-trading-bot/issues) to see if others have reported the same problem
2. Create a new issue with:
   - Detailed description of the problem
   - Steps to reproduce
   - Relevant logs (with sensitive information removed)
   - Bot version and environment details

Sources: README.md:387-388

## System Maintenance

### Keeping the Bot Updated

To update to the latest version:

```bash
git pull
docker-compose -f docker-compose.server.yml pull
docker-compose -f docker-compose.server.yml up -d
```

Important: Before updating, record your last buy prices as they may be lost during updates.

### Clearing Cache

If the bot shows inconsistent data, you can clear the cache:

1. Via UI: Use the "Clear Exchange/Symbol Info Cache" option
2. Via Redis CLI: Connect to Redis and run `FLUSHALL`

Sources: README.md:302-314

## Performance Optimization

| Issue | Solution |
|-------|----------|
| High CPU usage | Reduce number of monitored coins |
| Slow UI response | Check network connection between frontend and backend |
| Frequent API rate limit errors | Increase scan intervals or reduce monitored coins |
| MongoDB performance issues | Consider adding more memory to MongoDB container |

Sources: README.md:46-48

Remember that the Binance Trading Bot is a tool that requires proper configuration and monitoring. Regular maintenance and adjustments to your strategy are necessary for optimal performance.