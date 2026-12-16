<!-- source: DeepWiki mcp.deepwiki.com · repo bmoscon/cryptofeed · page 2 Core Components · fetched 2026-11-12 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/callback.py](cryptofeed/callback.py)
- [cryptofeed/connection.py](cryptofeed/connection.py)
- [cryptofeed/defines.py](cryptofeed/defines.py)
- [cryptofeed/exchange.py](cryptofeed/exchange.py)
- [cryptofeed/feed.py](cryptofeed/feed.py)
- [cryptofeed/feedhandler.py](cryptofeed/feedhandler.py)
- [examples/demo.py](examples/demo.py)

</details>



This document provides an overview of the core architectural components that form the foundation of Cryptofeed. It explains the main building blocks of the system and how they interact to deliver normalized cryptocurrency market data. For specific information about exchange integrations, see [Exchange Integrations](#3), and for details on the callback system, see [Data Callbacks and Processing](#4).

## System Architecture Overview

Cryptofeed is built around several key components that work together to connect to cryptocurrency exchanges, normalize data, and deliver it to user applications through callbacks. The following diagram illustrates these components and their relationships:

```mermaid
classDiagram
    class FeedHandler {
        +feeds: List[Feed]
        +add_feed()
        +add_nbbo()
        +run()
        +stop()
    }
    
    class Feed {
        +id: string
        +subscription: dict
        +callbacks: dict
        +connect()
        +subscribe()
        +message_handler()
        +book_callback()
    }
    
    class AsyncConnection {
        +connect()
        +read()
        +write()
        +close()
    }
    
    class ConnectionHandler {
        +start()
        +_handler()
        +_watcher()
    }
    
    class Callback {
        +__call__()
    }
    
    class Exchange {
        +symbol_mapping()
        +std_channel_to_exchange()
        +std_symbol_to_exchange_symbol()
    }

    FeedHandler "1" -- "*" Feed : manages
    Feed --|> Exchange : inherits
    Feed -- ConnectionHandler : uses
    ConnectionHandler -- AsyncConnection : manages
    Feed -- "*" Callback : invokes
```

**Diagram: Core Components Relationship**

Sources: [cryptofeed/feedhandler.py:50-219](), [cryptofeed/feed.py:26-306](), [cryptofeed/callback.py:11-24]()

## FeedHandler

The `FeedHandler` is the primary entry point and orchestration component in Cryptofeed. It manages a collection of `Feed` objects (each representing a connection to an exchange) and handles their lifecycle.

### Responsibilities:

- Managing the lifecycle of feeds (start, stop, shutdown)
- Adding feeds to the system
- Configuring feeds with appropriate callbacks
- Creating and managing the event loop for asynchronous operations
- Handling signal interrupts for clean shutdown

### Usage Example:

```python
# Create the FeedHandler
feed_handler = FeedHandler()

# Add feeds for different exchanges
feed_handler.add_feed(Binance(symbols=['BTC-USDT'], 
                             channels=[L2_BOOK, TRADES], 
                             callbacks={L2_BOOK: book_callback, 
                                       TRADES: trade_callback}))

# Run the handler (starts all feeds)
feed_handler.run()
```

```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "FeedHandler" as FH
    participant "Feed" as Feed
    participant "ConnectionHandler" as CH
    participant "AsyncConnection" as Conn
    participant "Exchange" as Exch

    User->>FH: create FeedHandler()
    User->>FH: add_feed(exchange, symbols, channels, callbacks)
    FH->>Feed: initialize
    User->>FH: run()
    FH->>Feed: start(loop)
    Feed->>CH: create ConnectionHandler
    Feed->>CH: start(loop)
    CH->>Conn: connect()
    Conn->>Exch: establish WebSocket connection
    Conn->>Exch: subscribe to channels
    
    loop Data Processing
        Exch->>Conn: send market data
        Conn->>Feed: message_handler(msg)
        Feed->>Feed: process message
        Feed->>User: callback(data, timestamp)
    end
    
    User->>FH: stop()
    FH->>Feed: stop()
    FH->>Feed: shutdown()
    Feed->>Conn: close()
```

**Diagram: FeedHandler Operation Flow**

Sources: [cryptofeed/feedhandler.py:50-219]()

## Feed Class

The `Feed` class is the base class for all exchange implementations. It provides common functionality for connecting to exchanges, subscribing to data feeds, and processing received messages.

### Key Features:

- Standardized interface for all exchanges
- Conversion between exchange-specific and normalized symbols
- Channel subscription management
- Message handling and callback invocation
- Book maintenance and validation
- Connection management

```mermaid
classDiagram
    class Exchange {
        +id: string
        +websocket_endpoints
        +rest_endpoints
        +symbol_mapping()
        +std_channel_to_exchange()
    }
    
    class Feed {
        +subscription: dict
        +callbacks: dict
        +_l2_book: dict
        +_l3_book: dict
        +connect()
        +subscribe()
        +message_handler()
        +book_callback()
        +callback()
    }
    
    class BinanceFeed {
        +id: "BINANCE"
        +message_handler()
        +subscribe()
    }
    
    class CoinbaseFeed {
        +id: "COINBASE"
        +message_handler()
        +subscribe()
    }
    
    class KrakenFeed {
        +id: "KRAKEN"
        +message_handler()
        +subscribe()
    }
    
    Exchange <|-- Feed
    Feed <|-- BinanceFeed
    Feed <|-- CoinbaseFeed
    Feed <|-- KrakenFeed
```

**Diagram: Feed Class Hierarchy**

Sources: [cryptofeed/feed.py:26-306](), [cryptofeed/exchange.py:23-148]()

## Connection Management

Cryptofeed uses a flexible connection management system to handle different types of connections to exchanges. This system abstracts the communication details and provides a consistent interface for feeds.

### Components:

1. **AsyncConnection**: Base abstract class for all asynchronous connections
2. **WSAsyncConn**: WebSocket-based connection for real-time data
3. **HTTPAsyncConn**: HTTP-based connection for REST API calls
4. **ConnectionHandler**: Manages connection lifecycle and reconnection logic

```mermaid
classDiagram
    class Connection {
        +read()
        +write()
    }
    
    class AsyncConnection {
        +id: string
        +connect()
        +read()
        +write()
        +close()
        +is_open
    }
    
    class WSAsyncConn {
        +address: string
        +_open()
        +read()
        +write()
    }
    
    class HTTPAsyncConn {
        +_open()
        +read()
        +write()
        +delete()
    }
    
    class ConnectionHandler {
        +conn: AsyncConnection
        +running: bool
        +start()
        +_handler()
        +_watcher()
    }
    
    Connection <|-- AsyncConnection
    AsyncConnection <|-- WSAsyncConn
    AsyncConnection <|-- HTTPAsyncConn
    ConnectionHandler -- AsyncConnection : manages
```

**Diagram: Connection System**

Sources: [cryptofeed/connection.py:32-392]()

### WebSocket Endpoint Configuration

Cryptofeed uses a flexible configuration system for WebSocket endpoints, allowing exchanges to define multiple endpoints with different subscription options:

```mermaid
classDiagram
    class WebsocketEndpoint {
        +address: string
        +sandbox: string
        +limit: int
        +options: dict
        +authentication: bool
        +subscription_filter()
        +get_address()
    }
    
    class RestEndpoint {
        +address: string
        +sandbox: string
        +routes: Routes
        +route()
    }
    
    class Routes {
        +instruments: string
        +currencies: string
        +funding: string
        +open_interest: string
    }
    
    RestEndpoint -- Routes : contains
```

**Diagram: Endpoint Configuration**

Sources: [cryptofeed/connection.py:354-418]()

## Callback System

Callbacks are the mechanism by which Cryptofeed delivers processed market data to user applications. The callback system supports both synchronous and asynchronous callback functions.

### Features:

- Automatic handling of both async and sync callbacks
- Type-specific callbacks for different data types (trades, order books, etc.)
- Support for multiple callbacks per data type
- Backend callbacks for data storage and forwarding

```mermaid
classDiagram
    class Callback {
        +callback: function
        +is_async: bool
        +__call__()
    }
    
    class TradeCallback {
    }
    
    class BookCallback {
    }
    
    class TickerCallback {
    }
    
    class FundingCallback {
    }
    
    class CandleCallback {
    }
    
    Callback <|-- TradeCallback
    Callback <|-- BookCallback
    Callback <|-- TickerCallback
    Callback <|-- FundingCallback
    Callback <|-- CandleCallback
```

**Diagram: Callback Class Hierarchy**

Sources: [cryptofeed/callback.py:11-76]()

## Data Types and Channels

Cryptofeed standardizes various market data types across exchanges:

### Market Data Channels:

| Channel Name | Description | Constant |
|--------------|-------------|----------|
| Order Book Level 2 | Aggregated price levels | `L2_BOOK` |
| Order Book Level 3 | Individual orders | `L3_BOOK` |
| Trades | Executed trades | `TRADES` |
| Ticker | Latest price information | `TICKER` |
| Funding | Funding rate information for perpetuals | `FUNDING` |
| Open Interest | Total open contract value | `OPEN_INTEREST` |
| Liquidations | Forced position liquidations | `LIQUIDATIONS` |
| Index | Price indices | `INDEX` |
| Candles | OHLCV data | `CANDLES` |

### Authenticated Channels:

| Channel Name | Description | Constant |
|--------------|-------------|----------|
| Order Info | User order updates | `ORDER_INFO` |
| Fills | User trade fills | `FILLS` |
| Balances | Account balances | `BALANCES` |
| Positions | User positions | `POSITIONS` |

Sources: [cryptofeed/defines.py:55-79]()

## Exchange Base Class

The `Exchange` class provides core functionality common to all exchange implementations:

### Key Features:

- Symbol normalization and mapping
- Standard-to-exchange channel mapping
- Configuration handling
- REST endpoint routing
- Authentication support

```mermaid
classDiagram
    class Exchange {
        +id: string
        +websocket_endpoints: list
        +rest_endpoints: list
        +symbol_mapping()
        +std_channel_to_exchange()
        +exchange_channel_to_std()
        +is_authenticated_channel()
        +exchange_symbol_to_std_symbol()
        +std_symbol_to_exchange_symbol()
    }
    
    class RestExchange {
        +api: string
        +sandbox_api: string
        +rest_channels: list
        +order_options: dict
        +ticker()
        +candles()
        +trades()
        +order_status()
        +balances()
    }
```

**Diagram: Exchange Base Classes**

Sources: [cryptofeed/exchange.py:23-315]()

## Integration Points

The core components of Cryptofeed are designed to be extensible. The following diagram shows the main integration points for both users and developers:

```mermaid
flowchart TB
    User["User Application"] --> FH["FeedHandler"]
    
    subgraph "Core Components"
        FH --> Feeds["Feed Instances"]
        Feeds --> Connection["Connection System"]
        Connection --> Data["Data Processing"]
        Data --> Callbacks["Callback System"]
    end
    
    subgraph "Integration Points"
        IP1["1. Add custom feeds"]
        IP2["2. Implement custom callbacks"]
        IP3["3. Create custom data processors"]
        IP4["4. Add new exchange support"]
    end
    
    Feeds -.- IP1
    Callbacks -.- IP2
    Data -.- IP3
    Feeds -.- IP4
```

**Diagram: Integration Points**

Sources: [cryptofeed/feedhandler.py:50-219](), [cryptofeed/feed.py:26-306](), [examples/demo.py:79-127]()

## Summary

The core components of Cryptofeed provide a flexible and extensible architecture for consuming cryptocurrency market data. The `FeedHandler` orchestrates the system, managing `Feed` instances that connect to exchanges and process data. The connection system handles the details of communication, while the callback system delivers processed data to user applications. All of these components work together to provide normalized market data in a consistent format, regardless of the underlying exchange.

---

