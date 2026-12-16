<!-- source: DeepWiki mcp.deepwiki.com · repo bmoscon/cryptofeed · page 1 Cryptofeed Overview · fetched 2026-11-12 -->

# Cryptofeed Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [README.md](README.md)
- [cryptofeed/callback.py](cryptofeed/callback.py)
- [cryptofeed/connection_handler.py](cryptofeed/connection_handler.py)
- [cryptofeed/defines.py](cryptofeed/defines.py)
- [cryptofeed/exchanges/okx.py](cryptofeed/exchanges/okx.py)
- [cryptofeed/feed.py](cryptofeed/feed.py)
- [cryptofeed/feedhandler.py](cryptofeed/feedhandler.py)
- [examples/demo.py](examples/demo.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tools/book_depth_test.py](tools/book_depth_test.py)
- [tools/book_test.py](tools/book_test.py)
- [tools/check_raw_dump.py](tools/check_raw_dump.py)
- [tools/websockets_test.py](tools/websockets_test.py)

</details>



Cryptofeed is a cryptocurrency exchange feed handler library written in Python that normalizes data from multiple cryptocurrency exchanges and provides a unified interface for consuming market data. It handles connection management, exchange-specific message formats, and data normalization to deliver standardized data through a callback system.

For installation instructions, see [Installation Guide](#1.1).

Sources: [README.md:1-15](), [setup.py:46-64]()

## Purpose and Key Features

Cryptofeed is designed to:

1. Connect to 30+ cryptocurrency exchanges through websockets and REST APIs
2. Normalize exchange-specific data formats into standardized types
3. Process market data through user-defined callbacks
4. Store data via configurable backend systems
5. Provide a simple, consistent API for all supported exchanges

The library handles complexities such as:
- Connection management and automatic reconnection
- Message parsing and normalization
- Book management (orderbook delta processing)
- Subscription handling
- Checksum validation
- Authentication for private channels

Sources: [README.md:7-15](), [README.md:102-125]()

## System Architecture

### High-Level Architecture

```mermaid
graph TD
    User["User Application"] -->|"creates"| FH["FeedHandler"]
    FH -->|"manages"| Feeds["Feed Instances"]
    Feeds -->|"connect to"| Exchanges["Exchange APIs"]
    Exchanges -->|"provide"| Data["Market Data"]
    Data -->|"processed by"| Callbacks["Callbacks"]
    Callbacks -->|"raw callbacks"| User
    Callbacks -->|"backend callbacks"| Storage["Backend Storage"]
    
    subgraph "Core Components"
        FH["FeedHandler"]
        Feeds["Feed"]
        Callbacks["Callback System"]
    end
    
    subgraph "Exchange Implementations"
        Binance["Binance"]
        Coinbase["Coinbase"]
        OKX["OKX"]
        Others["20+ Others"]
    end
    
    subgraph "Data Types"
        Trades["Trade"]
        Books["OrderBook"]
        Ticker["Ticker"]
        Funding["Funding"]
        OI["OpenInterest"]
        Liquidations["Liquidation"]
        Candles["Candle"]
    end
```

Sources: [cryptofeed/feedhandler.py:50-219](), [cryptofeed/feed.py:26-306](), [cryptofeed/callback.py:11-75]()

### Core Components

```mermaid
classDiagram
    class FeedHandler {
        +feeds: List[Feed]
        +add_feed(feed)
        +add_nbbo(feeds, symbols, callback)
        +run()
        +stop()
    }
    
    class Feed {
        +id: str
        +symbols: list
        +callbacks: dict
        +subscription: dict
        +connect()
        +subscribe()
        +message_handler()
        +book_callback()
    }
    
    class ConnectionHandler {
        +conn: AsyncConnection
        +subscribe: Callable
        +handler: Callable
        +start()
        +_handler()
        +_watcher()
    }
    
    class AsyncConnection {
        +connect()
        +read()
        +write()
        +close()
    }
    
    class Callback {
        +callback: Callable
        +is_async: bool
        +__call__()
    }
    
    FeedHandler "1" -- "*" Feed : manages
    Feed -- ConnectionHandler : uses
    ConnectionHandler -- AsyncConnection : manages
    Feed -- "*" Callback : invokes
```

Sources: [cryptofeed/feedhandler.py:50-219](), [cryptofeed/feed.py:26-306](), [cryptofeed/connection_handler.py:24-111]()

## Core Components

### FeedHandler

The `FeedHandler` is the central orchestration component. It manages feed instances and runs the event loop.

Key methods:
- `add_feed(feed)`: Add an exchange feed
- `add_nbbo(feeds, symbols, callback)`: Create a National Best Bid/Offer feed
- `run()`: Start the event loop and process data
- `stop()`: Stop all feeds and close connections

```python
from cryptofeed import FeedHandler
from cryptofeed.exchanges import Coinbase
from cryptofeed.defines import TRADES

fh = FeedHandler()
fh.add_feed(Coinbase(symbols=['BTC-USD'], channels=[TRADES], callbacks={...}))
fh.run()
```

Sources: [cryptofeed/feedhandler.py:50-219](), [examples/demo.py:79-127]()

### Feed

The `Feed` class is the base class all exchange implementations extend. It handles:
- Connection management
- Subscription logic
- Message processing
- Data normalization
- Callback invocation

Each exchange (Binance, Coinbase, etc.) implements exchange-specific message handling but presents a standardized interface.

Key methods:
- `connect()`: Create connection objects
- `subscribe()`: Send subscription messages
- `message_handler()`: Process and normalize messages
- `book_callback()`: Process orderbook updates

Sources: [cryptofeed/feed.py:26-306]()

### ConnectionHandler

The `ConnectionHandler` manages websocket connections to exchanges, handling:
- Connection establishment
- Automatic reconnection with exponential backoff
- Message routing
- Timeout detection and connection monitoring

Sources: [cryptofeed/connection_handler.py:24-111]()

## Data Flow

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant FH as "FeedHandler"
    participant Feed as "Exchange Feed"
    participant Conn as "AsyncConnection"
    participant Exchange as "Exchange API"
    participant CB as "Callbacks"
    
    User->>FH: create FeedHandler()
    User->>FH: add_feed(Exchange, symbols, channels, callbacks)
    FH->>Feed: initialize
    
    User->>FH: run()
    
    Feed->>Conn: connect()
    Conn->>Exchange: establish WebSocket connection
    Feed->>Conn: subscribe()
    Conn->>Exchange: send subscription message
    
    loop Data Processing
        Exchange->>Conn: send market data
        Conn->>Feed: message_handler(msg)
        Feed->>Feed: normalize data
        Feed->>CB: callback(data_object, receipt_timestamp)
        CB->>User: process data
    end
```

Sources: [cryptofeed/feedhandler.py:122-161](), [cryptofeed/connection_handler.py:41-111]()

## Data Types and Channels

Cryptofeed normalizes exchange data into standardized types:

| Channel | Description | Object Type | Fields |
|---------|-------------|-------------|--------|
| `TRADES` | Trade executions | `Trade` | symbol, side, amount, price, timestamp |
| `L2_BOOK` | Price aggregated orderbook | `OrderBook` | symbol, book (bids/asks), timestamp |
| `L3_BOOK` | Order ID level book | `OrderBook` | symbol, book (bids/asks), timestamp |
| `TICKER` | Best bid/ask updates | `Ticker` | symbol, bid, ask, timestamp |
| `FUNDING` | Funding rate info | `Funding` | symbol, rate, timestamp |
| `OPEN_INTEREST` | Open contract interest | `OpenInterest` | symbol, open_interest, timestamp |
| `LIQUIDATIONS` | Forced liquidations | `Liquidation` | symbol, side, price, quantity, timestamp |
| `CANDLES` | OHLCV data | `Candle` | symbol, start, stop, interval, open, close, high, low, volume |

These data types are defined as optimized Cython objects for performance.

Sources: [cryptofeed/defines.py:55-67](), [cryptofeed/types.pyx]() (compiled from Cython)

## Callbacks and Backends

Callbacks process normalized data from exchanges:

```python
async def trade_callback(trade, receipt_timestamp):
    print(f"Trade: {trade.symbol} {trade.side} {trade.amount} @ {trade.price}")
    
async def book_callback(book, receipt_timestamp):
    print(f"Book for {book.symbol}: {len(book.book)} price levels")
```

Backends are specialized callbacks that store data in external systems:

| Backend | Purpose | Example |
|---------|---------|---------|
| Redis | In-memory data store | `RedisTradeStream()`, `RedisBookStream()` |
| Kafka | Message queue | `KafkaTrade()`, `KafkaBook()` |
| MongoDB | Document database | `MongoTrade()`, `MongoBook()` |
| PostgreSQL | Relational database | `PostgresTrade()`, `PostgresBook()` |
| InfluxDB | Time-series database | `InfluxTrade()`, `InfluxBook()` |
| ZeroMQ | Messaging library | `ZMQTrade()`, `ZMQBook()` |

Sources: [cryptofeed/callback.py:11-75](), [README.md:127-145]()

## Exchange Support

Cryptofeed supports 30+ exchanges through a unified interface:

```python
# Different exchanges, same API pattern
fh.add_feed(Binance(symbols=['BTC-USDT'], channels=[TRADES], callbacks={...}))
fh.add_feed(Coinbase(symbols=['BTC-USD'], channels=[TRADES], callbacks={...}))
fh.add_feed(Kraken(symbols=['BTC-USD'], channels=[TRADES], callbacks={...}))
```

Exchange implementations handle:
- Exchange-specific connection details
- Message format parsing
- Subscription management
- Normalization to standard types
- Authentication for private channels

Example exchange implementation: [cryptofeed/exchanges/okx.py:30-509]()

Sources: [README.md:9-49](), [examples/demo.py:79-125]()

## Configuration Options

Feeds can be configured with various options:

```python
feed = Binance(
    symbols=['BTC-USDT', 'ETH-USDT'],  # Trading pairs
    channels=[L2_BOOK, TRADES],         # Data channels
    callbacks={                         # Callbacks for each channel
        L2_BOOK: book_callback,
        TRADES: trade_callback
    },
    max_depth=10,                       # Max orderbook depth
    timeout=120,                        # Connection timeout
    retries=10,                         # Reconnection attempts
    checksum_validation=True            # Validate exchange checksums
)
```

Common configuration options:
- `symbols`: List of trading pairs to subscribe to
- `channels`: List of data channels to subscribe to
- `callbacks`: Dict mapping channels to callback functions
- `max_depth`: Maximum depth for order books
- `timeout`: Connection timeout in seconds
- `retries`: Number of reconnection attempts
- `checksum_validation`: Enable checksum validation
- `candle_interval`: Interval for candle data (where supported)

Sources: [cryptofeed/feed.py:27-66]()

## Usage Examples

### Basic Usage

```python
from cryptofeed import FeedHandler
from cryptofeed.defines import TRADES, L2_BOOK
from cryptofeed.exchanges import Coinbase

async def trade_callback(trade, timestamp):
    print(f"Trade: {trade}")

async def book_callback(book, timestamp):
    print(f"Book: {book.symbol} - Top: {book.book.asks.index(0)[0]}/{book.book.bids.index(0)[0]}")

fh = FeedHandler()
fh.add_feed(Coinbase(
    symbols=['BTC-USD'],
    channels=[TRADES, L2_BOOK],
    callbacks={
        TRADES: trade_callback,
        L2_BOOK: book_callback
    }
))
fh.run()
```

### NBBO (National Best Bid/Offer)

```python
from cryptofeed import FeedHandler
from cryptofeed.exchanges import Coinbase, Kraken, Binance

def nbbo_callback(symbol, bid, bid_size, ask, ask_size, bid_feed, ask_feed):
    print(f"NBBO: {symbol} - {bid}/{ask} from {bid_feed}/{ask_feed}")

fh = FeedHandler()
fh.add_nbbo([Coinbase, Kraken, Binance], ['BTC-USD'], nbbo_callback)
fh.run()
```

### Using Backends

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.redis import RedisTradeStream, RedisBookStream
from cryptofeed.defines import TRADES, L2_BOOK
from cryptofeed.exchanges import Coinbase

fh = FeedHandler()
fh.add_feed(Coinbase(
    symbols=['BTC-USD'],
    channels=[TRADES, L2_BOOK],
    callbacks={
        TRADES: RedisTradeStream(),
        L2_BOOK: RedisBookStream()
    }
))
fh.run()
```

Sources: [examples/demo.py:33-77](), [README.md:84-100]()

## Summary

Cryptofeed provides a robust framework for consuming cryptocurrency market data with:
- Unified interface across 30+ exchanges
- Standardized data types and callbacks
- Multiple backend storage options
- Support for various data channels (trades, order books, etc.)
- Reconnection and error handling

For more detailed information about specific components, see:
- [Core Components](#2): In-depth documentation of the main system components
- [Exchange Integrations](#3): Details on specific exchange implementations
- [Data Callbacks and Processing](#4): Information on processing market data
- [Backend Systems](#5): Documentation on storage and forwarding options

Sources: [README.md:1-193](), [cryptofeed/feedhandler.py:50-219](), [cryptofeed/feed.py:26-306]()

---

