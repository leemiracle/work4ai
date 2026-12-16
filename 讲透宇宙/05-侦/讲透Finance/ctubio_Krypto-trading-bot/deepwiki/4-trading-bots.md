<!-- source: DeepWiki mcp.deepwiki.com · repo ctubio/Krypto-trading-bot · page 4 Trading Bots · fetched 2026-11-12 -->

# Trading Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/+portfolios/+portfolios.client/Client.ts](src/bin/+portfolios/+portfolios.client/Client.ts)
- [src/bin/+portfolios/+portfolios.client/Orders.ts](src/bin/+portfolios/+portfolios.client/Orders.ts)
- [src/bin/+portfolios/+portfolios.client/Settings.ts](src/bin/+portfolios/+portfolios.client/Settings.ts)
- [src/bin/+portfolios/+portfolios.data.h](src/bin/+portfolios/+portfolios.data.h)
- [src/bin/+portfolios/+portfolios.main.h](src/bin/+portfolios/+portfolios.main.h)
- [src/bin/scaling-bot/scaling-bot.data.h](src/bin/scaling-bot/scaling-bot.data.h)
- [src/bin/scaling-bot/scaling-bot.main.h](src/bin/scaling-bot/scaling-bot.main.h)
- [src/bin/stable--bot/stable--bot.data.h](src/bin/stable--bot/stable--bot.data.h)
- [src/bin/stable--bot/stable--bot.main.h](src/bin/stable--bot/stable--bot.main.h)
- [src/bin/trading-bot/trading-bot.data.h](src/bin/trading-bot/trading-bot.data.h)
- [src/bin/trading-bot/trading-bot.main.h](src/bin/trading-bot/trading-bot.main.h)
- [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss](src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss)
- [src/lib/Krypto.ninja-client/www/css/bootstrap.scss](src/lib/Krypto.ninja-client/www/css/bootstrap.scss)
- [src/lib/Krypto.ninja-client/www/js/Models.ts](src/lib/Krypto.ninja-client/www/js/Models.ts)

</details>



This page provides a comprehensive overview of the different trading bot implementations available in the Krypto-trading-bot platform. Each bot is designed for a specific trading strategy, from complex market making to simple fixed-price trading. For information about exchange connectivity and API integration, see [Gateway Architecture](#2.2).

## Bot Hierarchy

All trading bots in the system inherit from the `KryptoNinja` base class, which provides common functionality including event handling, display, and argument parsing. Each bot contains an `Engine` class that implements its specific trading logic.

### Bot Class Hierarchy Diagram

```mermaid
classDiagram
    KryptoNinja <|-- TradingBot
    KryptoNinja <|-- ScalingBot
    KryptoNinja <|-- StableBot
    KryptoNinja <|-- Portfolios
    
    TradingBot *-- "tribeca::Engine" : contains
    ScalingBot *-- "analpaper::Engine" : contains
    StableBot *-- "analpaper::Engine" : contains
    Portfolios *-- "analpaper::Engine" : contains
    
    class KryptoNinja {
        +display()
        +events()
        +arguments()
    }
    
    class TradingBot {
        +tribeca::Engine engine
        +terminal()
    }
    
    class ScalingBot {
        +analpaper::Engine engine
        +terminal()
    }
    
    class StableBot {
        +analpaper::Engine engine
    }
    
    class Portfolios {
        +analpaper::Engine engine
        +terminal()
    }
```

Sources: 
- [src/bin/trading-bot/trading-bot.main.h:1-30]()
- [src/bin/scaling-bot/scaling-bot.main.h:1-99]()
- [src/bin/stable--bot/stable--bot.main.h:1-44]()
- [src/bin/+portfolios/+portfolios.main.h:1-17]()

## Common Engine Architecture

Although each bot implements different trading strategies, all bot engines follow a similar architecture with these key components:

### Generic Bot Engine Architecture Diagram

```mermaid
graph TB
    subgraph "Bot Engine"
        Engine["Engine Class"]
        MarketLevels["Market Levels"]
        Orders["Orders Management"]
        Wallet["Wallet Tracking"]
        Broker["Broker"]
        AntonioCalculon["Quote Calculator"]
    end
    
    Exchange["Exchange Gateway"] --> Engine
    Engine --> MarketLevels
    Engine --> Orders
    Engine --> Wallet
    Engine --> Broker
    
    MarketLevels --> AntonioCalculon
    Wallet --> AntonioCalculon
    Broker --> AntonioCalculon
    
    AntonioCalculon --> Broker
    Broker --> Orders
    Orders --> Exchange
```

Sources:
- [src/bin/trading-bot/trading-bot.data.h:374-501]()
- [src/bin/scaling-bot/scaling-bot.data.h:587-632]()
- [src/bin/stable--bot/stable--bot.data.h:327-367]()
- [src/bin/+portfolios/+portfolios.data.h:490-523]()

### Event-Driven Processing

All bot engines implement an event-driven architecture, handling these key events:

| Event Type | Description | Handler |
|------------|-------------|---------|
| `Connectivity` | Exchange connection status | `read(Connectivity)` |
| `Wallet` | Balance updates | `read(Wallet)` |
| `Levels` | Order book updates | `read(Levels)` |
| `Order` | Order status changes | `read(Order)` |
| `Trade` | Market trade updates | `read(Trade)` (TradingBot only) |
| `Timer` | Periodic processing | `timer_1s(tick)` |

The engine processes these events to update its internal state and execute trading decisions.

Sources:
- [src/bin/trading-bot/trading-bot.main.h:8-17]()
- [src/bin/scaling-bot/scaling-bot.main.h:8-16]()
- [src/bin/stable--bot/stable--bot.main.h:8-15]()
- [src/bin/+portfolios/+portfolios.main.h:8-14]()

## TradingBot (Complex Market Making)

The TradingBot is the most sophisticated implementation, providing complex market making with numerous configurable parameters. It operates using fair value calculations, EWMA trends, safety mechanisms, and various quoting modes.

### TradingBot Component Structure Diagram

```mermaid
classDiagram
    class tribeca::Engine {
        +MarketLevels levels
        +Orders orders
        +Wallets wallet
        +Broker broker
        +QuotingParams qp
        +MarketStats stats
        +read(Connectivity)
        +read(Wallet)
        +read(Levels)
        +read(Order)
        +read(Trade)
        +timer_1s()
        +quit()
    }
    
    class QuotingParams {
        +QuotingMode mode
        +QuotingSafety safety
        +FairValueModel fvModel
        +AutoPositionMode autoPositionMode
        +PingAt pingAt
        +PongAt pongAt
        +STDEV quotingStdevProtection
        +... (many other parameters)
    }
    
    class MarketLevels {
        +Price fairValue
        +LevelsDiff diff
        +MarketStats stats
        +calcFairValue()
        +calcQuotesWidth()
    }
    
    class Broker {
        +Semaphore semaphore
        +AntonioCalculon quotes
        +calcQuotes()
        +quote2orders()
    }
    
    class MarketStats {
        +Ewma ewma
        +Stdevs stdev
        +MarketTakers takerTrades
    }
    
    tribeca::Engine *-- MarketLevels
    tribeca::Engine *-- Broker
    tribeca::Engine *-- QuotingParams
    tribeca::Engine *-- MarketStats
    MarketLevels *-- MarketStats
```

Sources:
- [src/bin/trading-bot/trading-bot.data.h:4-44]()
- [src/bin/trading-bot/trading-bot.data.h:45-230]()
- [src/bin/trading-bot/trading-bot.data.h:760-837]()
- [src/bin/trading-bot/trading-bot.data.h:657-682]()

### Quoting Modes

The TradingBot supports multiple quoting modes, each implementing a different market making strategy:

| Mode | Description |
|------|-------------|
| Top | Places orders at the top (most competitive) price level of the order book |
| Mid | Places orders at the mid-point between best bid and best ask |
| Join | Joins existing orders in the book at their price levels |
| InverseJoin | Inverse of Join mode |
| InverseTop | Inverse of Top mode |
| HamelinRat | Advanced custom quoting strategy with special logic |
| Depth | Uses order book depth for price determination |

Sources:
- [src/bin/trading-bot/trading-bot.data.h:5-7]()

### Safety Mechanisms

Multiple safety mechanisms are available to control risk:

| Safety Mode | Description |
|-------------|-------------|
| Off | No safety mechanisms, continuously quotes |
| PingPong | Basic trading strategy, places a pong after a ping is filled |
| PingPoing | Variant of PingPong with different behavior |
| Boomerang | Advanced safety with return to original position logic |
| AK47 | Aggressive safety mechanism with rapid order placement |

Sources:
- [src/bin/trading-bot/trading-bot.data.h:11-13]()

### EWMA Calculations

The TradingBot uses Exponentially Weighted Moving Averages (EWMA) for various calculations:

```mermaid
graph TD
    FairValue["Fair Value Data"] --> EWMA["EWMA Calculation"]
    EWMA --> VeryLong["Very Long EWMA"]
    EWMA --> Long["Long EWMA"]
    EWMA --> Medium["Medium EWMA"]
    EWMA --> Short["Short EWMA"]
    EWMA --> ExtraShort["Extra Short EWMA"]
    EWMA --> UltraShort["Ultra Short EWMA"]
    
    VeryLong --> Trend["Trend Detection"]
    Long --> Trend
    Medium --> Trend
    Short --> Trend
    ExtraShort --> Trend
    UltraShort --> Trend
    
    Trend --> PositionMgmt["Position Management"]
    Trend --> QuoteAdjustment["Quote Adjustment"]
```

Sources:
- [src/bin/trading-bot/trading-bot.data.h:523-647]()

## ScalingBot (Incremental Scaling)

The ScalingBot implements an incremental position scaling strategy, placing "ping" orders at a specified distance from fair value, and when filled, placing "pong" orders to capture profit or exit positions.

### ScalingBot Ping-Pong Strategy Diagram

```mermaid
graph TD
    A["Market Data"] --> B["Calculate Fair Value"]
    B --> C{"Configure Trading Sides"}
    C -->|"bids-size > 0"| D["Place Ping Bid Orders"]
    C -->|"asks-size > 0"| E["Place Ping Ask Orders"]
    D --> F["Wait for Ping Fill"]
    E --> G["Wait for Ping Fill"]
    F -->|"Filled"| H["Place Pong Ask Order"]
    G -->|"Filled"| I["Place Pong Bid Order"]
    H --> J["Wait for Pong Fill"]
    I --> K["Wait for Pong Fill"]
    J -->|"Filled"| L["Profit Realized"]
    K -->|"Filled"| M["Profit Realized"]
    L --> D
    M --> E
```

Sources:
- [src/bin/scaling-bot/scaling-bot.data.h:5-43]()
- [src/bin/scaling-bot/scaling-bot.data.h:80-92]()
- [src/bin/scaling-bot/scaling-bot.data.h:508-523]()

### Key Components

| Component | Description |
|-----------|-------------|
| Pongs | Tracks maximum bid and minimum ask prices for pong orders |
| Orders | Processes order updates and calculates appropriate pong prices |
| Deviation | Monitors price deviation to control trading activity |
| AntonioCalculon | Quote calculator that determines order prices and sizes |
| Broker | Manages order placement, replacement, and cancellation |

Sources:
- [src/bin/scaling-bot/scaling-bot.data.h:5-43]()
- [src/bin/scaling-bot/scaling-bot.data.h:45-93]()
- [src/bin/scaling-bot/scaling-bot.data.h:95-138]()
- [src/bin/scaling-bot/scaling-bot.data.h:229-388]()
- [src/bin/scaling-bot/scaling-bot.data.h:426-585]()

### Configuration Parameters

The ScalingBot has several key configuration parameters:

| Parameter | Description |
|-----------|-------------|
| bids-size | Size of bid (buy) orders to place |
| asks-size | Size of ask (sell) orders to place |
| ping-width | Price distance from fair value for ping orders |
| pong-width | Price distance for pong orders from ping orders |
| pong-scale | When enabled, places new pongs relative to existing pongs |
| wait-width | Minimum price separation between orders |
| wait-price | Required price deviation before trading |
| time-price | Time window for price deviation measurement |

Sources:
- [src/bin/scaling-bot/scaling-bot.main.h:18-30]()
- [src/bin/scaling-bot/scaling-bot.main.h:32-97]()

## StableBot (Fixed Price Trading)

The StableBot is a simpler implementation that places orders at fixed, predefined prices regardless of market movement. It's useful for executing trades at specific price levels.

### StableBot Architecture Diagram

```mermaid
classDiagram
    class Engine {
        +Orders orders
        +MarketLevels levels
        +Wallets wallet
        +Broker broker
        +read(Connectivity)
        +read(Wallet)
        +read(Levels)
        +read(Order)
        +timer_1s()
        +quit()
    }
    
    class AntonioCalculon {
        +Quote bid
        +Quote ask
        +calcQuotes()
        +applyStableSide()
        +applyBestWidth()
        +applyRoundPrice()
        +applyRoundSize()
        +applyDepleted()
    }
    
    class MarketLevels {
        +Price fairValue
        +calcFairValue()
    }
    
    class Broker {
        +Connectivity greenGateway
        +AntonioCalculon quotes
        +calcQuotes()
        +quote2orders()
    }
    
    Engine *-- MarketLevels
    Engine *-- Broker
    Broker *-- AntonioCalculon
```

Sources:
- [src/bin/stable--bot/stable--bot.data.h:327-367]()
- [src/bin/stable--bot/stable--bot.data.h:101-234]()
- [src/bin/stable--bot/stable--bot.data.h:48-99]()
- [src/bin/stable--bot/stable--bot.data.h:236-325]()

### Configuration Parameters

The StableBot has three main configuration parameters:

| Parameter | Description |
|-----------|-------------|
| order-size | Size of orders to place (in base currency) |
| ask-price | Fixed price for ask (sell) orders |
| bid-price | Fixed price for bid (buy) orders |

Sources:
- [src/bin/stable--bot/stable--bot.main.h:16-21]()
- [src/bin/stable--bot/stable--bot.main.h:22-42]()

### Quote Calculation

Unlike other bots, the StableBot's quote calculation is straightforward:

1. Use the configured fixed prices for bid and ask orders
2. Apply best width to avoid crossing the order book
3. Round prices and sizes according to exchange requirements
4. Check for sufficient funds before placing orders

Sources:
- [src/bin/stable--bot/stable--bot.data.h:136-147]()
- [src/bin/stable--bot/stable--bot.data.h:148-155]()

## Portfolios (Portfolio Management)

The Portfolios implementation is not a trading bot per se, but a portfolio management tool that tracks balances across currencies, calculates values, and provides market data visualization.

### Portfolios Architecture Diagram

```mermaid
classDiagram
    class Engine {
        +Portfolios portfolios
        +Tickers ticker
        +Wallets wallet
        +Buttons button
        +Orders orders
        +Broker broker
        +read(Connectivity)
        +read(Ticker)
        +read(Wallet)
        +read(Order)
        +timer_1s()
    }
    
    class Portfolios {
        +Settings settings
        +unordered_map~string_Portfolio~ portfolio
        +calc()
    }
    
    class Portfolio {
        +Wallet wallet
        +unordered_map~string_Price~ prices
        +Price price
    }
    
    class Settings {
        +string currency
        +bool zeroed
    }
    
    class Markets {
        +unordered_map~string_Market~ market
        +add()
        +calc()
    }
    
    Engine *-- Portfolios
    Engine *-- Tickers
    Portfolios *-- Settings
    Portfolios o-- "1..*" Portfolio
    Tickers *-- Markets
```

Sources:
- [src/bin/+portfolios/+portfolios.data.h:490-523]()
- [src/bin/+portfolios/+portfolios.data.h:67-126]()
- [src/bin/+portfolios/+portfolios.data.h:51-57]()
- [src/bin/+portfolios/+portfolios.data.h:4-49]()
- [src/bin/+portfolios/+portfolios.data.h:157-198]()

### Key Features

- **Multi-currency wallet tracking**: Monitors balances across various cryptocurrencies
- **Portfolio valuation**: Calculates total value in a selected base currency
- **Market data visualization**: Displays market data for tracked trading pairs
- **Order management**: View and manage open orders across exchanges

Sources:
- [src/bin/+portfolios/+portfolios.data.h:67-126]()
- [src/bin/+portfolios/+portfolios.data.h:157-198]()
- [src/bin/+portfolios/+portfolios.data.h:266-293]()

### Web Interface

The Portfolios implementation includes a web interface for portfolio monitoring and management:

```mermaid
graph TD
    Client["ClientComponent"] --> Settings["SettingsComponent"]
    Client --> Wallets["WalletsComponent"]
    Client --> Orders["OrdersComponent"]
    Client --> SubmitOrder["SubmitOrderComponent"]
    
    Settings --> PortfolioParams["Portfolio Parameters"]
    Orders --> OrderManagement["Order Management"]
    SubmitOrder --> NewOrders["New Order Placement"]
```

Sources:
- [src/bin/+portfolios/+portfolios.client/Client.ts:1-70]()
- [src/bin/+portfolios/+portfolios.client/Settings.ts:1-47]()
- [src/bin/+portfolios/+portfolios.client/Orders.ts:1-287]()

## Bot Strategy Comparison

Each bot is designed for different market conditions and trading goals:

| Bot | Best Used For | Key Strengths |
|-----|---------------|---------------|
| TradingBot | Active market making in liquid markets | Sophisticated strategies, extensive parameterization, multiple safety mechanisms |
| ScalingBot | Scaling into/out of positions as price moves | Gradual position building, profit capturing via ping-pong strategy |
| StableBot | Fixed price trading, limit orders at specific levels | Simplicity, predictable order placement |
| Portfolios | Portfolio monitoring and management | Multi-currency tracking, valuation in common base currency |

### Strategy Selection Guide

- **For active market making**: Use TradingBot with appropriate quoting mode for market conditions
- **For position building during trends**: Use ScalingBot to gradually scale in/out
- **For specific price targets**: Use StableBot to place orders at predetermined levels
- **For monitoring holdings across exchanges**: Use Portfolios

## Bot Events Flow

All bots follow a similar event flow pattern for processing market data and executing trades:

```mermaid
sequenceDiagram
    participant Exchange
    participant Engine
    participant MarketLevels
    participant QuoteCalculator
    participant Broker
    participant OrderManager
    
    Exchange->>Engine: Market Data
    Engine->>MarketLevels: read(Levels)
    MarketLevels->>MarketLevels: Calculate Fair Value
    Exchange->>Engine: Wallet Updates
    Engine->>Wallet: read(Wallet)
    Engine->>Broker: Trigger Quote Calculation
    Broker->>QuoteCalculator: calcQuotes()
    QuoteCalculator->>QuoteCalculator: Apply Parameters
    QuoteCalculator->>Broker: Return Quotes
    Broker->>OrderManager: Place/Replace/Cancel Orders
    OrderManager->>Exchange: Submit Orders
    Exchange->>Engine: Order Confirmations
    Engine->>OrderManager: read(Order)
```

Sources:
- [src/bin/trading-bot/trading-bot.main.h:9-16]()
- [src/bin/scaling-bot/scaling-bot.main.h:9-15]()
- [src/bin/stable--bot/stable--bot.main.h:9-14]()

## Conclusion

The Krypto-trading-bot platform provides a versatile set of trading bots suitable for different strategies and market conditions. Each bot follows a similar architectural pattern but implements different trading logic. The implementations range from simple fixed-price trading (StableBot) to complex market making (TradingBot) with numerous configuration options.

When selecting a bot, consider your trading goals, market conditions, and desired level of complexity. Each bot can be configured through command-line parameters to fine-tune its behavior for specific trading scenarios.

---

