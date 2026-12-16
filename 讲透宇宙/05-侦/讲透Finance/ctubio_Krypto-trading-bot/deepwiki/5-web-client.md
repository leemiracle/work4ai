<!-- source: DeepWiki mcp.deepwiki.com · repo ctubio/Krypto-trading-bot · page 5 Web Client · fetched 2026-11-12 -->

# Web Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bin/+portfolios/+portfolios.client/Client.ts](src/bin/+portfolios/+portfolios.client/Client.ts)
- [src/bin/+portfolios/+portfolios.client/Markets.ts](src/bin/+portfolios/+portfolios.client/Markets.ts)
- [src/bin/+portfolios/+portfolios.client/Orders.ts](src/bin/+portfolios/+portfolios.client/Orders.ts)
- [src/bin/+portfolios/+portfolios.client/Settings.ts](src/bin/+portfolios/+portfolios.client/Settings.ts)
- [src/bin/+portfolios/+portfolios.client/Wallets.ts](src/bin/+portfolios/+portfolios.client/Wallets.ts)
- [src/bin/+portfolios/+portfolios.data.h](src/bin/+portfolios/+portfolios.data.h)
- [src/bin/trading-bot/trading-bot.client/Client.ts](src/bin/trading-bot/trading-bot.client/Client.ts)
- [src/bin/trading-bot/trading-bot.client/Market.ts](src/bin/trading-bot/trading-bot.client/Market.ts)
- [src/bin/trading-bot/trading-bot.client/Orders.ts](src/bin/trading-bot/trading-bot.client/Orders.ts)
- [src/bin/trading-bot/trading-bot.client/Stats.ts](src/bin/trading-bot/trading-bot.client/Stats.ts)
- [src/bin/trading-bot/trading-bot.client/Takers.ts](src/bin/trading-bot/trading-bot.client/Takers.ts)
- [src/bin/trading-bot/trading-bot.client/Trades.ts](src/bin/trading-bot/trading-bot.client/Trades.ts)
- [src/lib/Krypto.ninja-client/Makefile](src/lib/Krypto.ninja-client/Makefile)
- [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss](src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss)
- [src/lib/Krypto.ninja-client/www/css/bootstrap.scss](src/lib/Krypto.ninja-client/www/css/bootstrap.scss)
- [src/lib/Krypto.ninja-client/www/js/Shared.ts](src/lib/Krypto.ninja-client/www/js/Shared.ts)

</details>



The Web Client in Krypto-trading-bot provides the user interface for monitoring and controlling the trading bots. It is built with Angular and offers real-time visualization of market data, orders, trades, and portfolio positions. This document explains the architecture, components, and functionality of the web interface.

For information about the Trading Bot implementation, see [Trading Bots](#4), and for Exchange Gateway details, see [Gateway Architecture](#2.2).

## Architecture Overview

The Web Client follows a component-based architecture using Angular. It communicates with the server through WebSockets to receive real-time updates and send commands.

### Component Hierarchy and Data Flow

```mermaid
flowchart TD
    subgraph "Client Entry Point"
        KComponent["KComponent (Main Component)"]
    end
    
    subgraph "Bot Client Components"
        TradingClient["Trading Bot Client"]
        PortfolioClient["Portfolio Client"]
    end
    
    subgraph "Display Components"
        Orders["OrdersComponent"]
        Trades["TradesComponent"]
        Wallets["WalletsComponent"]
        Markets["MarketsComponent"]
        Takers["TakersComponent"]
        Stats["StatsComponent"]
    end
    
    subgraph "Input Components"
        Settings["SettingsComponent"]
        Submit["SubmitOrderComponent"]
    end
    
    subgraph "WebSocket Communication"
        Socket["Socket Client"]
        Subscriber["Socket.Subscriber"]
        Fire["Socket.Fire"]
    end
    
    KComponent --> Socket
    Socket --> Subscriber
    Socket --> Fire
    
    KComponent --> TradingClient
    KComponent --> PortfolioClient
    
    TradingClient --> Orders
    TradingClient --> Trades
    TradingClient --> Stats
    TradingClient --> Markets
    TradingClient --> Takers
    TradingClient --> Settings
    TradingClient --> Submit
    
    PortfolioClient --> Orders
    PortfolioClient --> Wallets
    PortfolioClient --> Markets
    PortfolioClient --> Settings
    PortfolioClient --> Submit
    
    Orders -.-> Fire
    Settings -.-> Fire
    Submit -.-> Fire
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:16-187](), [src/bin/+portfolios/+portfolios.client/Client.ts:1-70](), [src/bin/trading-bot/trading-bot.client/Client.ts:1-398]()

### Client-Server Communication Pattern

```mermaid
sequenceDiagram
    participant User
    participant Client as "Web Client (Angular)"
    participant Socket as "Socket Client"
    participant Server as "Server (Bot Engine)"
    
    User->>Client: Load application
    Client->>Socket: Initialize WebSocket
    Socket->>Server: Connect
    Server->>Socket: Send initial data
    
    Socket->>Client: Register subscribers
    
    loop Continuous Updates
        Server->>Socket: Send market data, orders, trades, etc.
        Socket->>Client: Notify registered components
        Client->>User: Update UI
    end
    
    User->>Client: User action (e.g., submit order)
    Client->>Socket: Fire event (Topic)
    Socket->>Server: Send command
    Server->>Socket: Send confirmation
    Socket->>Client: Update UI with result
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:94-105](), [src/bin/+portfolios/+portfolios.client/Client.ts:54-68](), [src/bin/trading-bot/trading-bot.client/Client.ts:198-237]()

## Core Components

### KComponent

The `KComponent` serves as the main entry point and container for the application. It:

1. Initializes the WebSocket client connection
2. Registers global event subscribers
3. Manages application state (connectivity, product information)
4. Handles theme switching (light/dark)
5. Provides layout for client components

```mermaid
classDiagram
    class KComponent {
        +Socket.Client client
        +Models.ExchangeState state
        +Models.ProductAdvertisement product
        +ngOnInit()
        +onProduct()
        +onAppState()
        +changeTheme()
        +openMatryoshka()
    }
    
    class Shared {
        +bootstrapModule()
        +bytesToSize()
        +playAudio()
        +resetRowData()
    }
    
    KComponent --> Shared
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:16-187](), [src/lib/Krypto.ninja-client/www/js/Shared.ts:189-204]()

### Socket Communication

The Socket module provides the communication mechanism between client and server:

1. `Socket.Client` - Establishes and maintains the WebSocket connection
2. `Socket.Subscriber` - Subscribes to specific topic updates from the server
3. `Socket.Fire` - Sends commands to the server

Components register subscribers for data they're interested in and use the Fire interface to send commands back to the server.

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:94-105](), [src/bin/+portfolios/+portfolios.client/Client.ts:54-68]()

### Client Components

The application has two main client components:

1. **Trading Bot Client** - Used for controlling and monitoring individual trading bots
2. **Portfolio Client** - Used for managing portfolios across multiple currencies

These components load and display different specialized components based on their purpose.

Sources: [src/bin/+portfolios/+portfolios.client/Client.ts:1-70](), [src/bin/trading-bot/trading-bot.client/Client.ts:1-398]()

## Display Components

### OrdersComponent

Displays open orders with key information such as:
- Price and quantity
- Side (bid/ask)
- Order type and time-in-force
- Exchange ID and latency

Provides functionality to:
- Cancel orders
- Edit orders (in Portfolio view)
- Filter orders by symbol

```mermaid
flowchart LR
    subgraph "Orders Component"
        Grid["AG-Grid Table"]
        CancelBtn["Cancel Button"]
        EditBtn["Edit Button (Portfolio only)"]
    end
    
    subgraph "Data Flow"
        Socket["Socket.Subscriber<br>(Models.Topics.OrderStatusReports)"]
        CancelFire["Socket.Fire<br>(Models.Topics.CancelOrder)"]
        EditFire["Socket.Fire<br>(Models.Topics.EditOrder)"]
    end
    
    Socket --> Grid
    Grid --> CancelBtn
    Grid --> EditBtn
    CancelBtn --> CancelFire
    EditBtn --> EditFire
```

Sources: [src/bin/+portfolios/+portfolios.client/Orders.ts:1-287](), [src/bin/trading-bot/trading-bot.client/Orders.ts:1-156]()

### TradesComponent (Trading Bot only)

Displays executed trades with:
- Time, price, and quantity
- Side (bid/ask)
- Trade value
- Matched trades (pongs)

Also provides audio feedback for executed trades and feeds data to the trade chart.

Sources: [src/bin/trading-bot/trading-bot.client/Trades.ts:1-262]()

### WalletsComponent (Portfolio only)

Displays wallet information across different currencies:
- Available and held amounts
- Total balance
- Current price in the selected currency
- Portfolio percentage

Uses AG-Grid with highlighting for value changes and expandable rows for market details.

Sources: [src/bin/+portfolios/+portfolios.client/Wallets.ts:1-243]()

### MarketComponent (Trading Bot only)

Shows market data including:
- Order book with bids and asks
- Fair value calculation
- Market spread and width
- Position information

Visually highlights:
- Current quotes
- Market dynamics (through color coding)
- Trading safety parameters

Sources: [src/bin/trading-bot/trading-bot.client/Market.ts:1-296]()

### MarketsComponent (Portfolio only)

Displays market data across different trading pairs:
- Price
- Spread
- 24-hour change
- Volume

Allows for filtering and sorting of market data.

Sources: [src/bin/+portfolios/+portfolios.client/Markets.ts:1-161]()

### TakersComponent (Trading Bot only)

Shows recent market trades (taker orders) with:
- Time and price
- Quantity
- Side (bid/ask)

Provides context for market activity outside the bot's own trading.

Sources: [src/bin/trading-bot/trading-bot.client/Takers.ts:1-121]()

### StatsComponent (Trading Bot only)

Provides visual charts for:
- Fair value with EWMA lines
- Market trades
- Wallet balance over time
- Target position

Uses Highcharts for visualization with synchronized time axes.

Sources: [src/bin/trading-bot/trading-bot.client/Stats.ts:1-590]()

## Input Components

### SettingsComponent

Allows configuration of:
- Trading parameters (for Trading Bot)
- Portfolio display parameters (for Portfolio view)

Communicates changes to the server through WebSocket events.

Sources: [src/bin/+portfolios/+portfolios.client/Settings.ts:1-47]()

## Data Visualization

### AG-Grid Integration

The web client uses AG-Grid for tabular data display with features like:
1. Real-time data updates with cell flash highlighting
2. Custom cell rendering for currency values
3. Sorting, filtering, and pagination
4. Dynamic styling based on data values (e.g., bid/ask coloring)

All grid components implement custom cell renderers for specialized data display, particularly for currency amounts and pricing information.

Sources: [src/bin/+portfolios/+portfolios.client/Orders.ts:69-181](), [src/bin/+portfolios/+portfolios.client/Wallets.ts:60-177]()

### Highcharts Integration

For time-series data visualization, the web client uses Highcharts with:
1. Multiple synchronized charts with shared time axes
2. Custom tooltips for detailed information
3. Multiple data series overlay (e.g., fair value, EWMA, trades)
4. Interactive zoom and pan

The StatsComponent demonstrates extensive use of Highcharts for visualizing market data, order execution, and wallet balances over time.

Sources: [src/bin/trading-bot/trading-bot.client/Stats.ts:109-518]()

## UI and Styling

### Responsive Design

The web client uses Bootstrap for responsive layout:
1. Grid system for adapting to different screen sizes
2. Components sized relative to container dimensions
3. Mobile-friendly navigation and interaction patterns

### Theme Support

The application supports both light and dark themes:
1. Theme detection based on time of day or user preference
2. Synchronized theming across all components, including AG-Grid and Highcharts
3. High-contrast color schemes for improved readability

```mermaid
flowchart TD
    ThemeDetection["Theme Detection"]
    UserPreference["User Preference"]
    TimeOfDay["Time of Day<br>(9am-9pm = Light)"]
    
    ThemeDetection --> UserPreference
    ThemeDetection --> TimeOfDay
    
    UserPreference -- "Override" --> ThemeSelection
    TimeOfDay -- "Default" --> ThemeSelection
    
    subgraph "Theme Application"
        ThemeSelection["Theme Selection<br>(Light/Dark)"]
        BodyClass["Document Body Class"]
        GridTheme["AG-Grid Theme"]
        ChartTheme["Highcharts Theme"]
        BackgroundStyle["Background Style"]
    end
    
    ThemeSelection --> BodyClass
    ThemeSelection --> GridTheme
    ThemeSelection --> ChartTheme
    ThemeSelection --> BackgroundStyle
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:132-155](), [src/lib/Krypto.ninja-client/www/css/bootstrap-dark.scss:1-298]()

## Bootstrap Process

The application bootstrap sequence follows these steps:

1. Load main JavaScript bundle
2. Initialize `KComponent` as the root component
3. Register all client components and dependencies
4. Establish WebSocket connection
5. Subscribe to initial data feeds (product, connectivity)
6. Render the appropriate client component based on the application type

```mermaid
flowchart TD
    Entry["Entry Point (Main.ts)"]
    Bootstrap["bootstrapModule()"]
    KComponent["KComponent Initialization"]
    SocketClient["Socket.Client Creation"]
    Subscribe["Register Subscribers"]
    
    subgraph "Component Tree"
        ClientComponent["Load Client Component<br>(Trading or Portfolio)"]
        DisplayComponents["Load Display Components"]
        InputComponents["Load Input Components"]
    end
    
    Entry --> Bootstrap
    Bootstrap --> KComponent
    KComponent --> SocketClient
    SocketClient --> Subscribe
    Subscribe --> ClientComponent
    ClientComponent --> DisplayComponents
    ClientComponent --> InputComponents
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:189-204](), [src/lib/Krypto.ninja-client/Makefile:41-47]()

## WebSocket Communication Details

The WebSocket communication follows a publish-subscribe pattern:

1. Components register subscribers for specific topics
2. The server pushes updates for those topics
3. Subscribers notify registered components of updates
4. Components render the updated data
5. User actions trigger events through the Fire interface
6. The server processes these events and sends appropriate responses

```mermaid
classDiagram
    class Socket {
        +Client
        +Subscriber
        +Fire
    }
    
    class Client {
        +constructor()
    }
    
    class Subscriber {
        +constructor(topic)
        +registerSubscriber(handler)
        +registerDisconnectedHandler(handler)
    }
    
    class Fire {
        +constructor(topic)
        +fire(data)
    }
    
    class Topics {
        +OrderStatusReports
        +MarketData
        +FairValue
        +Position
        +Trades
        +QuotingParametersChange
        +SubmitNewOrder
        +CancelOrder
        +Connectivity
        +ProductAdvertisement
        +ApplicationState
    }
    
    Socket *-- Client
    Socket *-- Subscriber
    Socket *-- Fire
    Subscriber --> Topics
    Fire --> Topics
```

Sources: [src/lib/Krypto.ninja-client/www/js/Shared.ts:94-105](), [src/bin/+portfolios/+portfolios.client/Client.ts:54-68]()

## Build and Bundling

The Web Client build process:

1. Uses TypeScript for type-safe development
2. Compiles to JavaScript using the TypeScript compiler
3. Bundles modules using esbuild
4. Minifies the bundle using uglifyjs
5. Compresses CSS using Sass
6. Packages static assets (fonts, images)

This process is managed by Make targets in the Makefile.

Sources: [src/lib/Krypto.ninja-client/Makefile:1-119]()

## Conclusion

The Web Client provides a comprehensive user interface for monitoring and controlling trading bots and managing portfolios. Its component-based architecture using Angular enables modular development and maintenance, while real-time WebSocket communication ensures timely updates of market data and trading activity. The responsive design and theme support make it usable across different devices and user preferences.

---

