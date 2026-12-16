<!-- source: DeepWiki mcp.deepwiki.com · repo chrisleekr/binance-trading-bot · page 3 Core Architecture · fetched 2026-11-12 -->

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

