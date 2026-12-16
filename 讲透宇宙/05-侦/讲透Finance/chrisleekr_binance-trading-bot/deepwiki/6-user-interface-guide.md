<!-- source: DeepWiki mcp.deepwiki.com · repo chrisleekr/binance-trading-bot · page 6 User Interface Guide · fetched 2026-11-12 -->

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

